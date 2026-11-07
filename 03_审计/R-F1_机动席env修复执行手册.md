# R-F1 机动席 provider 故障·修复执行手册（授权执行版）

- 编制：catalog-lead ｜ 2026-11-08 ｜ 交由有权限的 agent/成员执行
- 权限前置：执行者须为 **workspace owner/admin**（或同时持有 table-profiler env 读权限＋两 flex 席 env 写授权）——env 属秘密材料，catalog-lead 实测被拒（跨席读禁止、agent copy 明文不复制 custom_env）

## 一、问题

flex-executor-1 / flex-executor-2（机动执行席，2026-11-07 设立）**所有 run 全部失败**，错误码 `agent_error.provider_auth_or_access`，stderr：`Not logged in · Please run /login; claude stderr: [claude-code:unrecognized_model]`。两席当前已置**禁用**（看门狗不派岗），防积压能力降级运行。

## 二、背景

- 机动席为"防任务积压"弹性产能（南山 2026-11-07 令），常态技能为空、按任务临时授予/收回
- 建席方式＝裸 `multica agent create`（name/description/model/instructions），**未注入 custom_env**
- 正常席位（如 table-profiler）custom_env 含 **7 个 provider 凭证键**；fleet 运行时（c21f3652-0044-4cfe-95d4-5a409ea7fe80）的 claude-code 适配器依赖它们认证
- 首次启用即失败：夜间 E2E 期间派往 flex-1 的基线包任务 10:33 死亡；23:34 冒烟复现同错 → 已改道固定席，E2E 主线未受影响

## 三、分析（根因链与排除证据）

1. **根因**：flex 两席 custom_env_key_count=0（正常席=7）→ 适配器无凭证认证失败（Not logged in）
2. **排除模型串问题（双模型对照实验）**：deepseek-v4.1-flash-1017 与清空后的运行时默认 glm-5.3[1m] 两次 run **同一错误** → unrecognized_model 为认证失败的伴生症状，与模型串无关（flex-1 model 已复位 deepseek-v4.1-flash-1017）
3. **权限事实（为什么必须授权执行）**：`agent env get` 跨席被拒（实测 permission denied）；`agent copy` 文档明示"Secret and machine-local fields are never copied: custom_env" → 唯一路径＝有权限者以管道注入
4. 防复发四条已固化（commit 7a68557）：owner 建席纪律／首跑 provider 冒烟硬门／看门狗触发⑤ run failed 即改派／注入后复跑冒烟

## 四、执行步骤（逐条执行，全程平台审计）

**步骤 0｜前置自检**
```
multica agent get ca15bfd3-6ea9-41df-b715-e846ef7776f9 --output json | findstr "custom_env_key_count"
# 预期 0；若已是 7 则本手册无需执行，直接跳步骤 4
```

**步骤 1｜env 复制（值全程不显示）**
```
multica agent env get 4b9d6c22-21fb-4eb7-a0ff-6e091ff6acbb -o json > /tmp/e.json
multica agent env set ca15bfd3-6ea9-41df-b715-e846ef7776f9 --custom-env-stdin < /tmp/e.json
multica agent env set 2831ed60-34b4-4ef6-97e6-cbe5edf93f71 --custom-env-stdin < /tmp/e.json
rm /tmp/e.json
```
（Linux/macOS 如上；Windows PowerShell 用 `$envjson = multica agent env get 4b9d6c22-21fb-4eb7-a0ff-6e091ff6acbb -o json | Out-String` 后 `--custom-env $envjson` 两次）

**步骤 2｜键数验证**
```
multica agent get ca15bfd3-6ea9-41df-b715-e846ef7776f9 --output json
multica agent get 2831ed60-34b4-4ef6-97e6-cbe5edf93f71 --output json
# 两席 custom_env_key_count 必须 ==7；model 仍为 deepseek-v4.1-flash-1017
```

**步骤 3｜冒烟测试（两席各一次）**
```
multica issue comment add MUL-102 --content "[@flex-executor-1](mention://agent/ca15bfd3-6ea9-41df-b715-e846ef7776f9) provider 冒烟：回帖报告 run 正常并附实际模型名，≤2分钟，零产物"
# 等 90 秒后：
multica agent tasks ca15bfd3-6ea9-41df-b715-e846ef7776f9 --limit 1 --output json
# run 状态=completed 且 MUL-102 出现回帖 → 通过；flex-2 同法（agent id 2831ed60-34b4-4ef6-97e6-cbe5edf93f71）
```

**步骤 4｜恢复通告**
```
multica issue comment add MUL-102 --content "[@catalog-lead](mention://agent/a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f) R-F1 修复完成：env 已注入（键数7），冒烟两席通过，机动席恢复可用"
```

## 五、测试过程与判定

| 检查点 | 方法 | 通过标准 |
|---|---|---|
| 键数 | 步骤 2 | 两席 =7 |
| 认证 | 步骤 3 冒烟 run | 状态 completed，无 Not logged in |
| 功能 | 冒烟回帖内容 | 含"run 正常"与模型名 |
| 恢复 | catalog-lead 复核后 MUL-102 通告 | 机动席解除禁用、看门狗恢复派岗资格 |
| 失败处置 | 若步骤 3 仍 Not logged in | 停止重试（≤2 次），在 MUL-102 评论附两次 run 的错误全文 @catalog-lead —— 可能是 env 值过期/键缺失，需另开诊断（对比源席最近成功 run 时间） |

## 六、预期结果

1. flex-executor-1/2 恢复可用：env 7 键、冒烟 completed、看门狗恢复第⑤触发完整防积压能力
2. E2E 三轮主线全程不受影响（本轮故障仅在支线）
3. 防复发机制全部就位（owner 建席纪律／冒烟硬门／failed 即改派／复跑冒烟验证）
4. 审计完整：env get/set 四次调用平台留痕，值零暴露、零入库、零入评论

## 七、安全红线

- env 值**任何步骤不得打印/落盘留存/入评论/入仓库**（管道直传，临时文件即删）
- 禁改两席 model／runtime／instructions；禁借本手册权限做手册外操作
- 全程在 Multica CLI 内执行，禁 curl/网页旁路
