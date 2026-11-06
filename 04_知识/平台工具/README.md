# 平台实时查询工具（自 bl-data-skills 提取 2026-11-06）

**db_service_tool.py**：bdc 平台 HTTP 查询客户端（DBServiceTool 类；DB_SERVICE_URL 默认 http://10.252.12.66:8000，经 env/.env 配置）。
⚠ 坑（实战档案）：技能内置 SQL 的中文列名已过时会 500——按"bdc盘点挂载适配配方"monkey-patch（挂载判定权威口径=ml_base_business_data_table 表级）。
用途：同名预检/词根词典构建/四目录时效核验/锚点核验的**实时数据源**（替代陈旧快照）；只读查询。
源正本：/workspace/000skill沉淀/bl-data-skills/skills/governance/*/scripts/db_service_tool.py（持久）；/home/knodo/.claude/skills/bl-data-skills/ 为 live 副本（容器重建会丢）。
