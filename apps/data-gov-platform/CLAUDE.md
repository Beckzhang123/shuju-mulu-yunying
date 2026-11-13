# CLAUDE.md — 数据工作台（data-gov-platform）

单面板 React TSX 应用（零 npm 依赖），Knodo workspace 面板形态。React+CSS Modules，无 package.json/构建配置。

## 构建 / 测试 / 健康检查

```bash
# 纯逻辑 eval（dsl/copilot/engine，不依赖浏览器）——改任何 libs/*.ts 后必跑
node --experimental-strip-types scripts/test_v240.mjs
# 健康样例：末行输出 "🎉 32 通过 / 0 失败"（用例数只增不减；失败=改代码，不是改测试）

# 构建+发布走 javis:app-developer skill 流程（TSX → .build/panels/console.js → dist zip → 发布）
# 发布后必跑防"发布≠绑定"：bash scripts/bind_and_verify.sh <appId>
```

## 铁律

- 大脑只转译不决策：copilot 产 PlanStep，落画布必经 diff 确认；publish/ask 必经决策卡（`st.pending` 随 localStorage 持久化）
- 发布≠绑定：publish() 只落快照；生产指针锁 `st.pub`，继续编辑只动草稿；上线仍走 bind_and_verify 五步防线
- 修代码不修测试（同错二犯即写入本文件）
- localStorage 键前缀 `dgp-`（按 workspaceId 隔离）；网关 key 永不回显完整值
- DSL 只有 emit↔parse 往返恒等才能加字段（scripts/test_v240.mjs D 组用例守门）

## v2.4 结构速查

- `src/libs/copilot.ts` PlanStep/双模大脑(RuleBrain+LLMBrain)/疫苗/applySteps/diff
- `src/libs/dsl.ts` dgp-workflow/1 YAML 受限子集 + 资产四件套快照
- `src/libs/engine.ts` 八门/沙盘/发布publish/导入importFromDsl/沿袭inheritLedger/待审卡PendingCard
- `src/views/Studio.tsx` 中列顺序：参数卡→流程编排(上方)→画布(下方)；撤销栈=变更前快照，AI批量落图=一次快照
- `src/views/StudioCopilot.tsx` 共创侧栏（三通道/plan-build/决策卡/台账三通道沉淀）
- `Studio.tsx FlowEditor` 流程编排模块（可编辑节点链×检视器×自建CX节点×重排；st.custom自建工序+st.meta元数据覆盖随DSL固化）
