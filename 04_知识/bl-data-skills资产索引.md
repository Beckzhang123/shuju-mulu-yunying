# bl-data-skills 资产索引与协作体系接入建议（2026-11-06）

源库：/workspace/000skill沉淀/bl-data-skills/skills/（57 技能五类，持久正本）。

## 对当前协作体系的接入优先级

| 优先 | 资产 | 体系用途（对应痛点） |
|---|---|---|
| P0 | governance/*/scripts/db_service_tool.py | 平台目录实时查询→同名预检/词根词典/四目录时效/锚点核验实时化（治快照陈旧） |
| P0 | bdc-gov-enum-standard-manage-skill | 枚举标准管理→L2/L1 枚举权威维护（治"生产计划排程不在枚举/复合式"类） |
| P1 | development/bdc-dev-dim-modeling / dimension-create / dimension-standard-sync | 维度目录操作三技能→L4 维表侧权威维护与维度目录调阅配套 |
| P1 | governance/bdc-gov-data-security-classify / sensitive-data-identify | 字段级分类分级与敏感识别→两模板（L3/L4L5变更申请）/挂载的敏感标记合规前置 |
| P1 | governance/bdc-gov-indicator-review / indicator-validate（含指标模板3件） | 指标域未来接入（指标目录调阅的操作端） |
| P2 | governance/bdc-gov-asset-map-skill | 资产地图全景盘点 |
| P2 | knowledge/bdc-kbs-files-skill | 平台知识库文件调阅 |
| P2 | platform/bdc-plt-meta-hive-query / datafacts-sql-download | 元数据查询/数据下载→词根训练数据源补充 |
| P2 | application/*（9件 OB/SR→Doris、服务开发族） | 后续数仓开发协同域备用 |

## 五类全量清单
governance 11（asset-map/catalog-lifecycle/data-inventory/data-lifecycle/data-security-classify/enum-standard-manage/indicator-review/indicator-validate/sensitive-data-identify/standard/table-mount-recommend）；development 13（指标配置2/跨层核对/数据质量/数据标准/库变量/DCT/deepexi/维表建模/维度配置/维度创建/维度标准同步等）；application 9；platform 12（DAAS即席/datafacts下载/数湖优化/巡检7件/meta-hive-query/spark诊断）；knowledge 1。

接入纪律：按需蒸馏入 05_技能底稿 并双层同步；引用一律走沉淀正本路径；db_service_tool 只读使用。
