# spec_v3.0.md — 任务中心注册表数据化（通用编排平台）

> Stage 2 ｜ 输入：intent_v3.0.md ｜ 竣工判据：35 条既有 eval 全绿 + 新增 J 组（自定义资源包）全绿 + 真浏览器回归

## 1. 架构变化（唯一大改：elements.ts 从"平台骨骼"变"预装包数据"）

```
registry.ts (新)
├── 类型：SeatDef/SkillDef/KnowDef/ToolDef/ModelDef/WFDef/ScenarioDef/RedlineDef/Heuristics/Registry
│   WFDef = 现 WF 字段 + 特征标志：needAssert?/qaGate?/wantsDomainPack?/assertAnchor?{id,version}/phase?('produce'|'qa')
├── bellePack(): Registry —— 由 elements.ts 现有数据装配（S8/S9 needAssert、S9 qaGate、S0 wantsDomainPack、
│   S8/S9 assertAnchor=K18、S0-S8 phase='produce'、S4 rules 含T5终审即现状、heuristics=K19四点+qaStations[S9]）
├── 活动注册表：initRegistry(ws)（localStorage 读，无则 bellePack）；reg() 同步取（懒初始化兜底 node/无storage 环境）
├── 派生映射：reg().wfMap/seatMap/skillMap/knowMap/toolIds/knownKnows（加载时一次计算）
├── CRUD：upsertX/removeX/restorePack/exportPack/importPack(json)
└── 持久化：键 dgp-registry-${ws}（无 ws 时 dgp-registry-default）

engine.ts/copilot.ts/dsl.ts/Studio.tsx/FlowEditor/侧栏 —— 全部改读 reg()；S编号特判改为特征标志判定：
- V2 断言：wf.needAssert（原 S8/S9 写死）
- V5 双签互证：wf.dual（S6/S9 原有 flag）；质检异源：wf.qaGate vs phase='produce' 席位并集（原 S9 vs S0-S8）
- simulate P2/P3/P4/P5/P8：dual/qaGate/finalManual(S4 规则含 T5 现状不变)/needAssert+assertAnchor/wantsDomainPack 驱动
- V8 红线数：reg().redlines.length（默认 5）
- autoRebind：dual 复位/域包挂载(assertAnchor/wantsDomainPack)/K18 统一锚(assertAnchor) 全标志化
- buildPublishCmds 默认受理人：heuristics.defaultSeat（=catalog-lead）
```

## 2. 🧩资源包管理面板（Studio 左列顶部页签「资源包」，Modal）

- 六区：工序模板 / 席位 / 技能 / 知识 / 工具 / 场景+红线+域（合"包配置"区）
- 行内 CRUD：关键字段表单（工序：id/名称/产物/时长min/档/dual/qaGate/needAssert/wantsDomainPack；席位：id/名称/角色/档/模型；技能：id/名称/适用站/产出；知识：id/名称/版本；工具：id/名称/用途；场景：名称=id串）＋ 高级 JSON 行编辑（任意字段补全）
- 顶部操作：⟲恢复百丽默认包（二次确认）｜ ⇩导出包JSON ｜ ⇧导入包JSON ｜ 资源计数徽章（与顶栏一致）
- 资源库左列/＋节点面板/检视器下拉/@联想/copilot 提示词 —— 全部即改即生效（同一 reg 实例）

## 3. 非目标（本版不做）
- 服务端/多人共享注册表、包市场、字段级数据映射、DSL schema 升版（包走 JSON 导入导出，dgp-workflow/1 不动）
- Dashboard 驾驶舱种子数据仍为百丽演示口径（属预装包叙事，不动）

## 4. 文件清单
| 文件 | 动作 |
|---|---|
| src/libs/registry.ts | 新建 ~260 行 |
| src/libs/engine.ts | 改造：import 换 reg()，~18 处取数点标志化 |
| src/libs/copilot.ts | 改造：resolveWfs/resolveAsset/infer/sysPrompt/parseValidate/vaccines/QUICK → reg() |
| src/libs/dsl.ts | SEAT_MAP→reg()（manifest models）；删 WF_MAP 残留 import |
| src/views/Studio.tsx | 资源库/场景按钮/域下拉/confOf/FlowEditor 面板 → reg()；新增「🧩资源包」页签 |
| src/views/PackEditor.tsx | 新建 ~240 行（六区 CRUD Modal + 导入导出/还原） |
| scripts/test_v240.mjs | +J 组 6 条（自定义包：CRUD 生效/双签互证泛化/导出导入往返/eval 基线不动） |
| app.yaml → 3.0.0；CLAUDE.md 结构速查更新；intent/spec/plan_v3.0 | 工件 |

## 5. 验收
- 既有 35 用例全绿（默认包=行为零回归）
- J 组：①改注册表后 resolveWfs 命中新工序 ②自建工序带 dual 标志触发 V5 ③qaGate 泛化（自定义质检站 vs 生产席重叠拦截）④exportPack→importPack 往返恒等 ⑤恢复默认包回归 ⑥八门在空特征包下不误报
- 真浏览器：资源包改技能名 → 左列/检视器/@联想 同步；AI 共创全链（fill→发送→diff→应用）复测
