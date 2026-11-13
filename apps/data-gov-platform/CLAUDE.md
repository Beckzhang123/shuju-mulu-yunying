# CLAUDE.md — 数据工作台（data-gov-platform）

单面板 React TSX 应用（零 npm 依赖），Knodo workspace 面板形态。React+CSS Modules，无 package.json/构建配置。

## 构建 / 测试 / 健康检查

```bash
# 纯逻辑 eval（dsl/copilot/engine，不依赖浏览器）——改任何 libs/*.ts 后必跑
node --experimental-strip-types scripts/test_v240.mjs
# 健康样例：末行输出 "🎉 41 通过 / 0 失败"（用例数只增不减；失败=改代码，不是改测试）

# 构建+发布走 javis:app-developer skill 流程（TSX → .build/panels/console.js → dist zip → 发布）
# 发布后必跑防"发布≠绑定"：bash scripts/bind_and_verify.sh <appId>
```

## 铁律

- 大脑只转译不决策：copilot 产 PlanStep，落画布必经 diff 确认；publish/ask 必经决策卡（`st.pending` 随 localStorage 持久化）
- 发布≠绑定：publish() 只落快照；生产指针锁 `st.pub`，继续编辑只动草稿；上线仍走 bind_and_verify 五步防线
- 修代码不修测试（同错二犯即写入本文件）
- localStorage 键前缀 `dgp-`（按 workspaceId 隔离）；网关 key 永不回显完整值
- DSL 只有 emit↔parse 往返恒等才能加字段（scripts/test_v240.mjs D 组用例守门）

## v5.0 结构速查（任务中心=FlowDraw 纯绘图器，ProcessOn能力复刻；推翻令②）

- `src/libs/drawcmd.ts` 画布CLI（NL/CLI行→DrawCmd：加连删改移清空示例；宿主AI代驾提示词/回贴JSON解析）
- `src/views/FlowDraw.tsx` ProcessOn式编辑器+💬AI改图对话框（右栏=属性+聊天；applyCmds一批=一次撤销点）：左形状库(11形状拖/点)｜中工具条(撤销重做/缩放/适应/网格/对齐同宽同高/复制粘贴副本删除/导出SVG·JSON·导入)+画布(拖动/四锚点连线/直线折线/框选Shift多选/右键菜单/双击改字/16px网格吸附)｜右属性面板(文字/形状/填充/边框/字号/宽高/线型/颜色)；独立画板文档 `dgp-diagram-${ws}` 自带undo栈(40步)
- `src/views/Studio.tsx` 薄壳 → FlowDraw；v2.x-v4.x 编排组件(StudioCopilot/FlowCanvas/PackEditor/engine八门等)已不被任务中心引用，留库待后续清理

- `src/libs/registry.ts` 活动注册表（工序/席位/技能/知识/工具/模型/场景/红线/域全数据化；百丽包=默认预装；mutateReg 即改即生效；包JSON导入导出）
- 引擎/大脑/视图一律经 `reg()` 取数，**禁止直接 import elements.ts**（它只是预装包数据）；八门领域规则由工序特征标志驱动（dual/qaGate/needAssert/wantsDomainPack/finalManual/assertAnchor/phase）
- `src/views/PackEditor.tsx` 🧩资源包管理（Studio左列入口；六区CRUD+包导入导出+⟲恢复默认）
- `src/libs/copilot.ts` PlanStep/三大脑(内置/网关/宿主AI代驾)/疫苗/applySteps/diff
- `src/libs/dsl.ts` dgp-workflow/1 YAML 受限子集 + 资产四件套快照
- `src/libs/engine.ts` 八门/沙盘/发布publish/导入importFromDsl/沿袭inheritLedger/待审卡PendingCard/scenarioMap()
- `src/views/Studio.tsx` ChatCanvas：左=StudioCopilot聊天列，右=顶条(状态/八门/参数/场景/沙盘/撤销/资源包)+NodeInspector(选中即出)+FlowCanvas(flex:1)
- `src/views/StudioCopilot.tsx` 聊天列（常驻；输入行置顶防宿主聊天条遮挡）
- `src/views/FlowCanvas.tsx` ProcessOn式自由画布（拖放/锚点连线/缩放平移/便签判断/⤢适应/⟲自动排列；st.flow图形层随DSL固化）

- `src/libs/copilot.ts` PlanStep/双模大脑(RuleBrain+LLMBrain)/疫苗/applySteps/diff
- `src/libs/dsl.ts` dgp-workflow/1 YAML 受限子集 + 资产四件套快照
- `src/libs/engine.ts` 八门/沙盘/发布publish/导入importFromDsl/沿袭inheritLedger/待审卡PendingCard
- `src/views/Studio.tsx` 中列顺序：参数卡→流程编排(上方)→画布(下方)；撤销栈=变更前快照，AI批量落图=一次快照
- `src/views/StudioCopilot.tsx` 共创侧栏（三通道/plan-build/决策卡/台账三通道沉淀）
- `Studio.tsx FlowEditor` 流程编排模块（可编辑节点链×检视器×自建CX节点×重排；st.custom自建工序+st.meta元数据覆盖随DSL固化）
