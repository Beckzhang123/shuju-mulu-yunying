【试点：零售域】对零售域物理表（MUL-2 标记的非业务表除外）执行五级级联匹配到L4，输出候选+通道+证据链+置信度三档分sheet（高置信自动/复核/人工）。方法依据 catalog-mount skill。

只出方案不执行写库；margin内与冲突表汇总人工裁决sheet。
对账参考：04_知识/需要挂载表_元数据补全_20261103.xlsx（business_system_name 信号）与 04_知识/业务数据目录_混合20261103.xlsx（L0登记源）。
产物：02_产物/环节8_挂接方案_零售.xlsx。完成后评论 @qc-auditor 质检，PASS 后 @catalog-lead 推进。仓库：/home/knodo/catalog-workspace。
