# bl技能库 32 图 BPMN 化重构（2026-11-18）

**任务**：用升级后的 BPMN 技能将流程图导航所列 32 张 ProcessOn 画布重构——语义层过 BPMN 三闸（layout/validate/lint），再以零点数 DSL 发布回 ProcessOn（chartId 不变，导航链接零损）。

## 交付路径（全部在本目录 `000skill沉淀/bl-data-skills流程还原工程/5-BPMN重构_20261118/`）

| 文件/目录 | 内容 |
|---|---|
| **`bpmn/`** | 29 张标准 BPMN 2.0 文件（泳道+网关+事件，Camunda/bpmn.io 可开）|
| **`mmd/`** | 29 张 ProcessOn 发布版 Mermaid DSL（V0.3 配方配色）|
| `bpmn_export.py` | 双层生成器（要素卡→bpmn+mmd，含四类语义修复）|
| `batch_bpmn.py` | BPMN 化批量器（三闸全绿门槛）|
| `publish_processon.py` | ProcessOn 发布器（chartId 权威映射自导航 html）|
| `质检报告_BPMN化.md` | 29 张逐张闸门回执 |
| `ProcessOn发布日志.md` | 29+1 张发布回执（X1 修复重发）|

ProcessOn 入口：`3-ProcessOn上传记录/流程图导航.html`（32 链接全部有效）

## 结果

- **BPMN 层 29/29 全绿**（validate 零重叠 + lint 零反模式）
- **ProcessOn 层 29/29 发布成功**；T0 导航树与 G2s/G6s 状态机维持现状（非流程体裁，经确认口径沿用上轮）
- **画后复核三道**：①跨族像素抽查 6 张（含全部语义修复图）泳道带色全命中 ②29 张 mmd 泳道数/边数对要素卡全一致 ③复核逮住 X1 分号事故并修复复验通过

## 四类语义修复（生成器内建，质检报告留痕）

| 修复 | 规则 | 涉及 |
|---|---|---|
| 隐式分裂→显式 XOR 网关 | 非网关节点多后继 | D7.A3(4后继)、G2.SY1、S1.S1 |
| 定时入口 | 无入边非 start 任务前置 timerStartEvent | D7、G2 |
| 孤岛挂靠 | 无入无出节点→BPMN 文本注释+关联挂主链任务（不虚构控制流；Mermaid 层保留为普通节点）| D1.A0→A4、D8.A0→A4、S1.R7→R5 |
| 起点降级 | 有入边的 start 降级为 task（循环回流误标）| G6.S1 |

## 本轮新坑（复用必读）

1. **半角分号 `;` = ProcessOn DSL 泳道杀手**：引号标签内的 `;` 被其解析器截断语句，subgraph 分组全失但节点照常渲染（图有内容无泳道带）——像素验证是唯一可靠发现手段；esc_mmd 已全角化，X1 为 29 张中唯一中招者
2. **bpmn 技能合成列**：无 PHASE 声明的泳道图此前单行平铺致 x 相撞重叠（17/29 validate 挂）；现从 auto-layout x 坐标聚类合成伪列复用矩阵堆叠+动态泳道高，零重叠（合成列不生成阶段组带）
3. **XML 属性引号**：节点名含 `"` 必须转 `&quot;`（saxutils escape 默认不转引号，P5 名字带引号炸出 142 条解析警告）
4. **phasesOfModel 无声明返回 null**：合成列代码对 null Map set 直接炸、layout 静默失败留无 DI 文件

## 与 11-18 早间「32 图泳道化重绘」的关系

早间轮：ProcessOn 视觉泳道化（subgraph+style 配方首证）。本轮：**BPMN 语义化重构**（标准文件+网关/事件纪律+lint 体检+四类源数据修复），ProcessOn 图同步升级为修复后语义（显式网关/定时起点等新图元可见）。
