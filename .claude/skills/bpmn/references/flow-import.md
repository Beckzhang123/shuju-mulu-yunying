# import-flow — 流程定义(JSON) → 规范泳道 BPMN + Mermaid

一条命令把结构化流程数据变成规范泳道图（并入自 bl 32 图生产线的全部配方）。

```bash
node scripts/bpmn-tool.mjs import-flow <flow.json> --bpmn <out.bpmn> [--mmd <out.mmd>]
```

## Flow JSON 格式

```json
{
  "code": "D1",
  "name": "流程名",
  "roles": ["角色A", "角色B"],
  "activities": [
    { "id": "S1", "name": "提交申请（附参数清单）", "role": "角色A",
      "type": "start", "next": ["A1"] },
    { "id": "A1", "name": "登录 IAM（取RSA公钥→POST）", "role": "角色B",
      "type": "system", "next": ["D1"] },
    { "id": "D1", "name": "校验是否通过", "role": "角色B",
      "type": "decision", "next": ["A2", "E1"] },
    { "id": "E1", "name": "完成", "role": "角色A", "type": "end" }
  ],
  "exceptions": [{ "id": "E-1", "trigger": "超时", "disposition": "重试" }]
}
```

- `type` ∈ `start | end | task | decision | approval | system`（decision/approval→菱形网关，system→圆柱服务任务；未列 role 的节点归首个角色）
- `attach`: "A4" —— 孤岛节点可显式指定挂靠目标（默认同角色文档序最近活动）
- `exceptions` 可选：不进图，Mermaid 尾部 `%%` 注释留痕

## 自动语义修复（fixes 报告打印在命令输出）

| # | 修复 | 触发 | 产物 |
|---|---|---|---|
| ① | 隐式分裂 | 非网关节点 ≥2 后继 | 插显式 XOR 网关 `GX_<id>` |
| ② | 孤岛挂靠 | 无入无出非 start | 移出主链，转 TextAnnotation+Association（不虚构控制流） |
| ③ | 定时入口 | 无入非 start/timer 任务 | 前置 `TS_<id>` timerStartEvent |
| ④ | 起点降级 | 有入边的 start（回流误标） | 降级为 task |
| ⑤ | 起点保障 | 可达性判定：主链不可达自任何起点 | 合成 `ST_syn` 入口事件 |

度表随修复演进重算（旧表会把新插网关误判孤岛——已修并测试锁定）。

## 规范短名（name 层）

`shortName`：切首个参数/说明段（（）：，→/；) → 去 `Step\d+` 与卡名编号前缀 → 去判定前缀 → ASCII 词边界截断（≤12 字；判定/审批问句 ≤14 字自动补 `？`）。**原文无损**：`FULL:<原文>` 写入第二 documentation（Camunda/bpmn.io 属性面板可查）。

## 阶段自动分箱

无 authored 阶段时：BFS 最短路深度四分位 → K=4（节点<9 取 3），命名
`受理与发起 / 执行与流转 / 判定与复核 / 交付与收尾`。有业务阶段时在 activity 上
写 `"phase": "阶段名"`（或 `PHASE:` documentation）覆盖分箱。

## Mermaid 孪生（ProcessOn 等可导入平台）

泳道=subgraph（灰绿交替带色）+ 形状映射（圆端/矩/菱/圆柱）+ 节点级 style；
标签内半角分号自动全角化（`;` 会被 ProcessOn 解析器截断语句、泳道全失——
已坑并根治）。

## 测试

`test/flow-import.test.mjs`（16 用例）：短名算法/四类修复+幂等/合成起点/分箱/
XML 结构/端到端三闸/Mermaid 约定/真实要素卡回归。
