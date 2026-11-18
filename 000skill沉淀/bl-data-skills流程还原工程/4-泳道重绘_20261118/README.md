# bl技能库 32 图泳道化重绘（2026-11-18）

**任务**：按《数据目录挂载流程V0.3.pdf》样式（横向=流程推进、纵向=角色泳道），将流程图导航 HTML 所列 32 张 ProcessOn 图全部重绘更新。chartId 全部不变，导航页链接零损。

## 执行结果

| 分组 | 数量 | 结果 |
|---|---|---|
| D1-D10 / G1-G7 / P1-P5 / S1-S6 / X1 主流程 | 29 | ✅ 泳道化更新（D1 试点 + 28 批量，串行零失败） |
| T0 流程全景地图（mindmap） | 1 | ✅ 更新为五族导航树（含步数/角色/Owner 统计） |
| G2s / G6s 状态机附图 | 2 | ⏸️ 维持现状（无角色维度，经用户确认） |

## 样式契约（每图统一）

- **泳道**：`subgraph` 角色带，按流程首个出场序纵排；灰绿交替底色（#f8fafc / #f0fdf4）
- **形状**：圆端框=start/end，矩形=task（白底绿边），菱形=decision（琥珀），六边=approval（红），圆柱=system/平台（蓝）
- **连线**：activities.next[] 直译；decision 分支不虚构标签
- **异常台账**：exceptions 以 `%%` 注释留痕于 DSL 文件，不入图

## 已验证的关键事实（复用配方）

1. **subgraph → 泳道存活**：ProcessOn DSL 导入器保留 Mermaid subgraph 分组为泳道容器（一次性测试图「泳道测试-可删」chartId 6afd576d6b815f39876ec10c 实证，OCR 读出泳道甲/乙——该测试图留在账户，可在界面删除）
2. **style 指令全通**：`style L0 fill:#xxx` 与节点级 style 均生效（像素级命中验证）
3. **更新语法**：`cli-anything-processon update content --chart-id <id> --title <现标题> --dsl-file <f> --execute`（零 AI 点；mindmap 用 --md-file）
4. **导出通道特性**：MCP export png 对无 style 的 subgraph 图输出暗色渲染；加 style 后正常——批量前先做样式试点可避坑
5. **数据底座**：1-要素卡/*.json（29 张卡 350 步零断链，每步自带 role/type/next）是泳道化的一手真源

## 文件清单

- `gen_swimlane.py` — 要素卡 → 泳道 Mermaid DSL 生成器（V0.3 配色内嵌）
- `batch_update.py` — 批量更新执行器（导航 html 解析 title/chartId 权威映射）
- `dsl/*.md` — 29 张主流程 DSL + T0 导图 markdown（异常台账注释在文件尾部）
- `批量更新日志.md` — 逐张执行回执

## 抽查验证（像素级）

D5（1028×3945）、G1（1946×3266，7 泳道）、P3（735×2830）、S6（417×3294）——四张跨族抽查泳道带色均命中（灰带+绿带像素 >3000）。
