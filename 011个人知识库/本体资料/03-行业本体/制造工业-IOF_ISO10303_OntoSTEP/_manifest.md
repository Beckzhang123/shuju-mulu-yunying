# 制造/工业领域本体资料清单（IOF / ISO 10303 / OntoSTEP）

采集日期：2026-10-16
采集方式：WebSearch 定位直链 + curl 下载，全部经 `file` 与 PyPDF2 验证为有效 PDF（页数 >3、体积 >20KB、首页文本可提取）。

## 1. IOF（Industrial Ontology Foundry，工业本体联盟）— 子目录 IOF/

| 文件 | 页数 | 来源 | 状态 |
|---|---|---|---|
| IOF Core Ontology 论文 (The Industrial Ontologies Foundry Core Ontology).pdf | 13 | https://ceur-ws.org/Vol-3240/paper3.pdf | ✅ 成功 |
| IOF 视角与使命 (The Industrial Ontologies Foundry Perspectives).pdf | 6 | https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=925879 | ✅ 成功 |

- Core Ontology 论文：Drobnjakovic/Kulvatunyou/Bennett/Smith 等 2022，CEUR-WS Vol-3240 开放获取，IOF 核心本体权威文献（被引约 95 次）。
- Perspectives 论文：NIST 发布的 IOF 使命愿景与路线介绍（含 OntoSTEP、PSL 等谱系定位）。
- 备注：IOF 正式规范曾以 GitHub（usnistgov/iof-core-ontology 等）发布，本文档集以论文 PDF 为准。

## 2. ISO 10303（STEP 产品模型数据交换标准）— 子目录 ISO10303/

| 文件 | 页数 | 来源 | 状态 |
|---|---|---|---|
| NASA STEP Application Handbook (ISO 10303 Version 3).pdf | 181 | https://pdesinc.org/wp-content/uploads/2020/04/STEP-application-handbook-63006-BF.pdf | ✅ 成功 |

- STEP Application Handbook ISO 10303 Version 3（2006-06-30，美国陆军合同 DAAE07-03-C-L089，SCRA/PDES Inc. 出品），STEP 标准最权威的免费参考手册，覆盖 AP203/AP214 等应用协议、商用工具与实施指南。
- 备注：正式 ISO 文本付费不可用；ntrs.nasa.gov API 本环境不可达，该手册经多源交叉确认为权威完整版（正文编号至 175 页 + 前置页，结构完整，尾页正常收束于 ISO 14649-11 工具模式章节）。

## 3. OntoSTEP（基于本体的 STEP）— 子目录 OntoSTEP/

| 文件 | 页数 | 来源 | 状态 |
|---|---|---|---|
| OntoSTEP OWL-DL 本体 (NISTIR 7561).pdf | 34 | https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=901544 | ✅ 成功 |
| OntoSTEP 基于本体丰富产品模型数据 (Enriching Product Model Data).pdf | 27 | https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=906151 | ✅ 成功 |

- NISTIR 7561：Krima/Barbau/Fiorentini/Sudarsan/Siram 2009，OntoSTEP 奠基性 NIST 报告（STEP 的 OWL-DL 本体化）。
- Enriching Product Model Data：Barbau 等 2010，Computer-Aided Design 期刊扩展版（被引 370+），OntoSTEP 最常引论文。

## 汇总

| 条目 | 文件数 | 总页数 | 状态 |
|---|---|---|---|
| IOF | 2 | 19 | 全部成功 |
| ISO 10303 | 1 | 181 | 成功 |
| OntoSTEP | 2 | 61 | 全部成功 |
| **合计** | **5** | **261** | **3/3 条目达成** |


# 制造工业-IOF_ISO10303_OntoSTEP — 网页存档清单（2026-10-18 OMBOK 采集）

> 来源：OMBOK《14 大行业本体库全景与简介》80 链接采集项目，总清单见根目录《OMBOK行业本体全景_80链接采集清单.md》

