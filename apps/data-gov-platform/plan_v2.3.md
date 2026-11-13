# plan_v2.3.md — 任务中心 AI 共创编排 v2.3.0 实施计划

> Stage 3 ｜ 2026-11-13 ｜ 输入：spec_v2.3.md ｜ 顺序原则：纯逻辑库先行（可独立 eval），UI 后接，最后构建验证

## Files that change

见 spec §8（11 个文件：新建 copilot.ts / dsl.ts / CLAUDE.md / test_v230.mjs / 三工件；扩展 engine / Studio / Dashboard / TaskCenter / platform / css / app.yaml）

## Order of work

1. **dsl.ts**：WorkflowDsl 类型 + emit/parse 受限子集 + manifest 装配/恢复（无 UI 依赖，先行）
2. **copilot.ts**：PlanStep/DecisionSpec 类型 + RuleBrain 文法路由 + LLMBrain 适配器 + parse-validate + 错误疫苗 + diff 构建器
3. **engine.ts 扩展**：status/published 快照/pendingCards/publish()/importFromDsl()/simulate 事件化
4. **test_v230.mjs**：node --experimental-strip-types 跑 1-3 的纯逻辑 eval（≥16 用例）——**在写 UI 前先绿**（修代码不修测试）
5. **Studio.tsx**：顶栏（双模式开关/状态徽章/发布/导入导出）→ 共创侧栏（对话流/三通道/diff 浮层/让AI修）→ ⚙ 设置
6. **Dashboard.tsx + platform.ts**：ImCard schema 化渲染（向后兼容）
7. **TaskCenter.tsx**：台账三通道沉淀按钮
8. **platform.module.css**：侧栏/浮层/卡片/呼吸态样式（沿用浅色 SaaS 皮肤变量）
9. **app.yaml** → 2.3.0；CLAUDE.md 落构建/测试/健康样例
10. **构建+验证**：javis:app-developer 打包 → 实时预览走查三通道 → bind_and_verify.sh
11. **提交**：`feat(平台): v2.3.0任务中心AI共创编排——四段闭环…`（含 Co-Authored-By）

## Proof（怎么证明做对了）

- `node --experimental-strip-types scripts/test_v230.mjs` 全绿（转译/校验/往返/状态机四组）
- 预览走查脚本：①plan 语气出步骤不出图 ②build 语气 diff 确认落槽+一次 undo 整批回退 ③模拟事件回流+让AI修 ④模糊输入降级决策卡 ⑤发布经评审卡出快照 ⑥导出→清空→导入 YAML 复原（四件套对账）
- git diff 只含 11 个计划文件；`.build/` 产物与 dist zip 同步更新

## Risks

| 风险 | 缓解 |
|---|---|
| 手写 YAML 解析器边界坑 | 只支持 emit 产出的受限子集；往返恒等 eval；导入错误给行号 |
| 打包器对新增 libs 文件的包含 | 构建后 grep .build/panels/console.js 确认 copilot/dsl 符号已打入 |
| Studio.tsx 已 297 行再加 ~330 行 | 侧栏拆子组件数组渲染；不改既有画布逻辑，只挂新顶栏/侧栏/浮层 |
| localStorage 容量增长 | 对话历史上限 200 条截断；快照单份 |
| LLMBrain 不可离线验证 | 默认 RuleBrain；LLM 失败自动回退并在消息注明 |

## 最险步骤

Studio.tsx 集成（步骤 5）：既要保住 v2.0 十项交互不回退，又挂三通道——**先跑一次现有交互走查再动手，收尾再走查一遍对比**。

## 被放弃的选项（及原因）

- JSON 替代 YAML：git 可读性/diff 粒度差，放弃
- harness plan-mode 交互式计划：项目惯例是版本化工件文件（intent_vX 先例），沿用
- 完整 Workflow Reviews 多人评审：单用户平台，降级为评审卡
- 把 copilot 并入 engine.ts：职责分离（转译 vs 状态机），且纯库独立可测
