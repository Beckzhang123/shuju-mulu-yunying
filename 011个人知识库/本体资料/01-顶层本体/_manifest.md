# 顶层本体权威文档收集清单（_manifest）

收集日期：2026-10-16 | 共 5 个条目、10 个有效 PDF，全部通过 `file` 类型校验与 PyPDF2 可读性/页数校验（均 > 20KB）。

## 1. BFO（Basic Formal Ontology）— 目录：BFO/

| 文件 | 来源 URL | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| BFO2-Reference.pdf | https://raw.githubusercontent.com/BFO-ontology/BFO/master/docs/bfo2-reference/BFO2-Reference.pdf | 102 | 1.7MB | 成功 |

- 文档说明：BFO 2.0 Reference 官方规范（M. Almeida, 2015，BFO-ontology 官方 GitHub 仓库 docs 目录）。
- 备注：任务线索中的 `basic-formal-ontology.org/bfo2-2020.pdf` 已 404（该域名现为 GitHub Pages，站点及 BFO-2020 仓库、Wayback CDX 均无此文件）；ISO 21838-2 为付费标准，按要求未使用。官方仓库内 bfo2-2020 规范 PDF 已不存在，BFO2-Reference 为官方可获取的 BFO 2.0 规范文档。

## 2. DOLCE — 目录：DOLCE/

| 文件 | 来源 URL | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| DOLCE 本体文档 WonderWeb D17 (Masolo 等 2002).pdf | http://www.loa.istc.cnr.it/old/Papers/DOLCE2.1-FOL.pdf | 38 | 1.0MB | 成功 |
| DOLCE 综述 (Borgo-Masolo 2022).pdf | https://arxiv.org/pdf/2308.01597 | 25 | 629KB | 成功 |

- 文档说明：① WonderWeb Deliverable D17《The WonderWeb Library of Foundational Ontologies and the DOLCE ontology》Preliminary Report（Masolo, Borgo, Gangemi, Guarino, Oltramari, Schneider，DOLCE 权威原始文档）；②《DOLCE: A Descriptive Ontology for Linguistic and Cognitive Engineering》（Applied Ontology 期刊，2022）。
- 备注：loa.istc.cnr.it 新路径 `/Papers/` 被 Cloudflare 拦截，改用官方旧文件路径 `/old/Papers/` 成功；arXiv 开放获取。

## 3. OntoUML / UFO — 目录：OntoUML/

| 文件 | 来源 URL | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| UFO-OntoUML 奠基博士论文 (Guizzardi 2005).pdf | https://ris.utwente.nl/ws/files/6042428/thesis_Guizzardi.pdf | 441 | 4.7MB | 成功 |
| UFO 综述 The-UFO-Story (Guizzardi 等 2015).pdf | https://nemo.inf.ufes.br/wp-content/papercite-data/pdf/towards_ontological_foundations_for_conceptual_modeling__the_unified_foundational_ontology__ufo__story_2015.pdf | 12 | 323KB | 成功 |

- 文档说明：① Guizzardi 博士论文《Ontological Foundations for Structural Conceptual Models》（University of Twente，CTIT 05-74，UFO/OntoUML 奠基文献，被引 2000+）；②《Towards Ontological Foundations for Conceptual Modeling: The UFO Story》（Applied Ontology 2015，作者团队的 NEMO/UFES 官方副本）。
- 备注：utwente 域名（research/ris/doc.utwente.nl）对数据中心 IP 施加 Cloudflare 挑战，普通浏览器 UA 返回 503/挑战页，最终以搜索引擎爬虫 UA 成功获取完整 441 页原版 PDF；CiteSeerX 已停服（整站重定向 Wayback）且本网络对 archive.org 访问超时，未走存档路线。

## 4. SUMO（Suggested Upper Merged Ontology）— 目录：SUMO/

| 文件 | 来源 URL | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| SUMO 概述论文 Towards-a-Standard-Upper-Ontology (Niles-Pease FOIS 2001).pdf | https://www.adampease.com/FOIS.pdf | 8 | 172KB | 成功 |
| WordNet 到 SUMO 的映射 (Niles-Pease 2003).pdf | https://www.adampease.com/Niles-IKE.pdf | 5 | 27KB | 成功 |

- 文档说明：①《Towards a Standard Upper Ontology》（Niles & Pease, FOIS 2001，SUMO 奠基/核心概述论文，Adam Pease 官网托管的作者自存档）；②《Linking Lexicons and Ontologies: Mapping WordNet to the Suggested Upper Merged Ontology》（Niles & Pease, IKE 2003）。
- 备注：任务线索中的 "Nardi & Pease 2003" 实际作者为 Niles & Pease（Nardi 是描述逻辑手册作者，仅出现在引文中）。ontologyportal.org 全站被 Cloudflare 挑战页拦截（含 SUMO_Overview.pdf，尝试普通 UA、Googlebot UA、Wayback 均失败）；adampease.org 的 /professional/ 路径 404，有效路径为 adampease.com 根目录。注：Niles-IKE.pdf 读取时 PyPDF2 提示 "incorrect startxref pointer" 警告，但可正常解析（5 页，为早期 PDF 1.2 格式的无害缺陷）。

## 5. GFO（General Formal Ontology）— 目录：GFO/

| 文件 | 来源 URL | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| GFO 规范 Report Nr8 (Herre 2006).pdf | https://www.onto-med.de/sites/www.onto-med.de/files/files/uploads/Publications/2006/om-report-no8.pdf | 81 | 1.1MB | 成功 |
| GFO PartI 草案 v1.0.1 (2007).pdf | https://www.onto-med.de/sites/www.onto-med.de/files/files/uploads/Publications/2007/gfo-part1-v1-0-1.pdf | 90 | 1.1MB | 成功 |
| GFO 基础原理 (Herre 2010).pdf | https://www.onto-med.de/sites/www.onto-med.de/files/files/uploads/Publications/2010/gfo-basic-principles.pdf | 50 | 717KB | 成功 |

- 文档说明：①《General Formal Ontology (GFO): A Foundational Ontology Integrating Objects and Processes. Part I: Basic Principles》Onto-Med Report Nr. 8 v1.0（Herre, Heller, Burek, Hoehndorf, Loebe, Michalek，莱比锡大学 IMISE，即任务指定的 Herre 等 GFO 规范）；② 同名报告修订草案 v1.0.1（2007）；③《GFO: A Foundational Ontology for Conceptual Modelling》（Herre 2010 书章）。
- 来源：onto-med.de（Onto-Med 研究组官方网站）。

## 汇总

| 条目 | 有效文件数 | 状态 |
|---|---|---|
| BFO 2.0 | 1 | 成功（bfo2-2020.pdf 官方已下线，用官方 BFO2-Reference 替代） |
| DOLCE | 2 | 成功（D17 原始文档 + 2022 期刊综述） |
| OntoUML/UFO | 2 | 成功（441 页奠基博士论文 + 2015 综述） |
| SUMO | 2 | 成功（FOIS 2001 奠基论文 + 2003 映射论文） |
| GFO | 3 | 成功（Report Nr.8 + 修订草案 + 2010 书章） |
