# plan_v3.0.md — 注册表数据化实施顺序

> 顺序原则：注册表先行（engine 前可独立）→ 引擎/大脑换源 → UI 两处（换源+新面板）→ 测试 → 浏览器回归 → 发布

1. **registry.ts**：类型+bellePack 装配（含特征标志注入）+active/CRUD/persist/导出导入
2. **engine.ts** 换源（18 处）＋领域特判标志化（V2/V5/V8/simulate P2-P8/autoRebind/publishCmds 默认席）
3. **copilot.ts** 换源（resolveWfs/resolveAsset/inferAny/sysPrompt 注册表摘要/parseValidate regOf/vaccines qaStations/QUICK）
4. **dsl.ts**：SEAT_MAP→reg()，删死 import
5. **test_v240.mjs +J 组**：先绿（改代码不修测试；35 条基线=默认包行为冻结）
6. **Studio.tsx** 换源（palette/confOf/场景/域/FlowEditor 内 WORKFLOWS→reg）+ 左列顶部「🧩资源包」入口
7. **PackEditor.tsx**：六区 CRUD+导入导出+⟲还原
8. app.yaml 3.0.0 ｜ CLAUDE.md 速查改版
9. 构建→eval→validate→提交→上传绑定→**agent-browser 真浏览器回归**（资源包改动即改即生效 + AI共创全链 + 全屏资源命中）

## Proof
35+J 全绿；浏览器实测：改注册表技能名→三处同步；共创 E2E 通过

## Risks
- 引擎换源面广 → 35 条基线 eval 冻结行为，逐条对账
- localStorage 无 ws 的 node 测试环境 → registry 懒初始化回退 bellePack（不触 storage）
- 并行会话同仓 → 版本号先查 git log（本轮 3.0.0）
