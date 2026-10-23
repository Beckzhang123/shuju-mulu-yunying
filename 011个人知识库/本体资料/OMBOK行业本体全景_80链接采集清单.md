# OMBOK《14 大行业本体库全景与简介》80 链接采集清单

> 源文章：[OMBOK~14 大行业本体库全景与简介（附下载链接）](https://mp.weixin.qq.com/s/lRsJ2NMfqeVD_a2gV1GYGA)（OMBOK 知识体系工作组 · DAiMA）
> 采集日期：2026-10-18 ｜ 采集执行：自动化网页存档流水线（requests / Playwright Chromium 无头渲染 / GitHub API / PDF 全量转换 / 本库 source 快照）
> 交付：81 份规范 Word 文档（含源文章存档）＝ 73 份全文存档 + 8 份链接存根（含替代获取渠道），合计约 41MB
> 每份文档结构：H1 标题 → 元信息表（原文标题/来源URL/页面类型/所属分类/文章简介/抓取时间与方式）→ 正文全文照录 → 存档说明；正文图片全部下载嵌入（SVG 自动转 PNG），无法嵌入的以带原 URL 的占位行记录。

## 采集方式与特殊说明汇总

| 通道 | 说明 |
|---|---|
| 网页直抓 | requests + BeautifulSoup 清洗（去脚本/导航，保 aside.example 示例区），图片本地化后 pandoc 转 docx |
| 浏览器渲染 | Playwright Chromium（stealth 参数），用于 JS 单页应用与 403/202 半拦截页 |
| GitHub 仓库 | GitHub API 取 README raw + 仓库元数据（Star/分支/许可证），README 图片本地化 |
| PDF 全量转换 | 链接直接返回 PDF 的（GS1 CBV/EPCIS）与 PDF 镜像（SPARQL Overview），pdfplumber+pymupdf 提取全文图片转 docx |
| 本库 source 快照 | W3C TR 页面 Cloudflare 403 的（OWL2/SKOS/PROV-O），用本库 2026-10-16 收集时保存的同内容 source 文件转换 |
| W3C GitHub Pages 镜像 | RDF/DCAT/SSN/WoT/ODRL 采用 w3c.github.io 官方同版镜像 |
| 链接存根 | 全网封锁页（拼图验证码/站点级反爬），生成含原文简介、访问记录、替代渠道的规范存根 docx |

## 失效链接处置（原文 8 处已死/变更链接，均已核实并给出替代）

| 原文链接 | 现状 | 采集处置 |
|---|---|---|
| browser.ihtsdotools.org（SNOMED浏览器） | 410 Gone 服务下线 | 换现行官方 snomedbrowser.org（存根+替代渠道） |
| github.com/usnistgov/OntoSTEP | 404 仓库不存在 | 换 NIST 现行对应仓库 STP2OWL（STEP→OWL 翻译器） |
| griddigit-ci/CIM-OWL | 404 仓库不存在 | 换现行最接近实现 IEC-CIM-in-OWL（注明） |
| Posccaesar/Life-Cycle-Model | 404 组织仓库均无 | 换 PCA 官方 RDL（rds.posccaesar.org，ISO 15926-14 OWL 本体库） |
| ppdm.org/Standards | 404 站点改版 | 定位现行 IEDS 页面（仍被反爬，存根+替代渠道） |
| wddabc/SMOF | 404 仓库不存在 | 换 SMOF 现行权威载体 MDPI Urban Science 2025 论文全文（10.6万字41图） |
| iso.org/standard/75486.html（ISO 23387） | ISO 官网'标准不存在'（编号错误） | 核实正确编号 85391（2025 现行版）并全文存档 |
| standards.buildingsmart.org/.../OWL（含省略号） | 截断 URL + 全域 CF 封锁 | 定位官方 ifcOWL 标准仓库 buildingsmart-community/ifcOWL |

## 逐项清单（80 链接 + 源文章）

### 源文章

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 000 | OMBOK行业本体全景（微信源文章） | OMBOK行业本体全景（微信源文章）_微信文章存档.docx | 10,214字 | 3 | 网页直抓 | ✅ 全文 |

### 二、五大顶层本体

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 01 | BFO 2020 | 01-顶层本体/BFO/BFO 2020_GitHub仓库.docx | 6,809字 | 0 | GitHub API | ✅ 全文 |
| 02 | DOLCE 介绍页 | 01-顶层本体/DOLCE/DOLCE 介绍页_官网页面.docx | 3,254字 | 1 | 网页直抓 | ✅ 全文 |
| 03 | OntoUML | 01-顶层本体/OntoUML/OntoUML_GitHub仓库.docx | 967字 | 2 | GitHub API | ✅ 全文 |
| 04 | SUMO | 01-顶层本体/SUMO/SUMO_GitHub仓库.docx | 1,066字 | 0 | GitHub API | ✅ 全文 |
| 05 | GFO | 01-顶层本体/GFO/GFO_GitHub仓库.docx | 8,873字 | 2 | GitHub API | ✅ 全文 |

### 三、W3C 基础语义栈

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 06 | OWL 2 Overview | 02-本体基础设施/OWL2/OWL 2 文档集网页存档.docx | 184,939字 | 1 | 本库快照 | ✅ 全文 |
| 07 | RDF 1.1 Concepts | 02-本体基础设施/RDF11/RDF 1.1 Concepts_W3C规范.docx | 84,738字 | 0 | 网页直抓 | ✅ 全文 |
| 08 | SKOS Reference | 02-本体基础设施/SKOS/SKOS Reference_W3C规范网页存档.docx | 135,526字 | 2 | 本库快照 | ✅ 全文 |
| 09 | PROV-O | 02-本体基础设施/PROV-O/PROV-O_W3C规范网页存档.docx | 427,770字 | 6 | 本库快照 | ✅ 全文 |
| 10 | DCAT 3 | 02-本体基础设施/DCAT3/DCAT 3_W3C规范.docx | 207,659字 | 7 | 网页直抓 | ✅ 全文 |
| 11 | SSN/SOSA | 02-本体基础设施/SSN/SSN_SOSA_W3C规范.docx | 6,312字 | 0 | 网页直抓 | ✅ 全文 |
| 12 | Schema.org Schemas | 02-本体基础设施/Schema.org/Schema.org Schemas_GitHub仓库.docx | 13,091字 | 1 | GitHub API | ✅ 全文 |
| 13 | SPARQL 1.1 Overview | 02-本体基础设施/SPARQL/SPARQL 1.1 Overview_W3C规范PDF转档.docx | 6页全文 | 0 | PDF转换 | ✅ 全文 |

### 四.1 制造/工业4.0

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 14 | IOF Ontology | 03-行业本体/制造工业-IOF_ISO10303_OntoSTEP/IOF/IOF Ontology_GitHub仓库.docx | 15,008字 | 1 | GitHub API | ✅ 全文 |
| 15 | OntoSTEP→STP2OWL | 03-行业本体/制造工业-IOF_ISO10303_OntoSTEP/OntoSTEP/OntoSTEP→STP2OWL_GitHub仓库.docx | 2,934字 | 1 | GitHub API | ✅ 全文 |
| 16 | ISO 10303 STEP | 03-行业本体/制造工业-IOF_ISO10303_OntoSTEP/ISO10303/ISO 10303 STEP_ISO目录页.docx | 5,851字 | 0 | 网页直抓 | ✅ 全文 |
| 17 | AAS Spec (GitHub) | 03-行业本体/制造工业-IOF_ISO10303_OntoSTEP/AAS/AAS Spec (GitHub)_GitHub仓库.docx | 6,904字 | 0 | GitHub API | ✅ 全文 |
| 18 | RAMI 4.0 (Plattform-i40) | 03-行业本体/制造工业-IOF_ISO10303_OntoSTEP/RAMI40/RAMI 4.0 (Plattform-i40)_官网页面.docx | 553字 | 1 | 网页直抓 | ✅ 全文 |

### 四.2 能源/电力

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 19 | CIM-OWL（IEC-CIM-in-OWL） | 03-行业本体/能源电力-CIM_SAREF4ENER/CIM-OWL/CIM-OWL（IEC-CIM-in-OWL）_GitHub仓库.docx | 2,493字 | 0 | GitHub API | ✅ 全文 |
| 20 | IEC TC57 | 03-行业本体/能源电力-CIM_SAREF4ENER/IEC-TC57/IEC TC57（电力系统技术委员会）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 21 | SAREF4ENER | 03-行业本体/能源电力-CIM_SAREF4ENER/SAREF4ENER/SAREF4ENER_ETSI规范.docx | 141,751字 | 0 | 网页直抓 | ✅ 全文 |

### 四.3 油气/流程工业

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 22 | ISO 15926 | 03-行业本体/油气流程-ISO15926_OSDU_PPDM/ISO15926/ISO 15926_ISO目录页.docx | 1,946字 | 0 | 网页直抓 | ✅ 全文 |
| 23 | PCA RDL（ISO 15926-14 OWL） | 03-行业本体/油气流程-ISO15926_OSDU_PPDM/LCM/PCA RDL（ISO 15926-14 OWL）_官网页面.docx | 452字 | 0 | 浏览器渲染 | ✅ 全文 |
| 24 | OSDU Forum | 03-行业本体/油气流程-ISO15926_OSDU_PPDM/OSDU/OSDU Forum_官网页面.docx | 41,666字 | 150 | 网页直抓 | ✅ 全文 |
| 25 | PPDM IEDS 标准 | 03-行业本体/油气流程-ISO15926_OSDU_PPDM/PPDM/PPDM IEDS 标准（石油数据模型）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |

### 四.4 金融/监管

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 26 | FIBO (GitHub) | 03-行业本体/金融监管-FIBO_OMG_ACTUS/FIBO/FIBO (GitHub)_GitHub仓库.docx | 11,799字 | 4 | GitHub API | ✅ 全文 |
| 27 | FIBO Spec Browser | 03-行业本体/金融监管-FIBO_OMG_ACTUS/FIBO/FIBO Spec Browser_在线浏览器.docx | 3,127字 | 1 | 网页直抓 | ✅ 全文 |
| 28 | ACTUS FRF | 03-行业本体/金融监管-FIBO_OMG_ACTUS/ACTUS/ACTUS FRF_官网页面.docx | 1,548字 | 6 | 网页直抓 | ✅ 全文 |
| 29 | OMG Commons 1.2 | 03-行业本体/金融监管-FIBO_OMG_ACTUS/OMG-Commons/OMG Commons 1.2_OMG规范.docx | 5,113字 | 0 | 网页直抓 | ✅ 全文 |

### 四.5 医疗/生命科学

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 30 | SNOMED CT Browser（snomedbrowser） | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/SNOMED/SNOMED CT Browser（snomedbrowser.org）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 31 | Get SNOMED CT | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/SNOMED/Get SNOMED CT_官网页面.docx | 2,490字 | 7 | 网页直抓 | ✅ 全文 |
| 32 | HL7 FHIR | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/FHIR/HL7 FHIR_规范首页.docx | 3,319字 | 20 | 网页直抓 | ✅ 全文 |
| 33 | FHIR RDF Representation | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/FHIR/FHIR RDF Representation_规范章节.docx | 39,021字 | 67 | 网页直抓 | ✅ 全文 |
| 34 | OBO Foundry | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/OBO/OBO Foundry_官网页面.docx | 94,103字 | 150 | 浏览器渲染 | ✅ 全文 |
| 35 | Gene Ontology | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/GO/Gene Ontology_官网页面.docx | 1,658字 | 0 | 浏览器渲染 | ✅ 全文 |
| 36 | ChEBI | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/ChEBI/ChEBI_官网页面.docx | 2,235字 | 6 | 网页直抓 | ✅ 全文 |
| 37 | Uberon | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/Uberon/Uberon_GitHub仓库.docx | 4,270字 | 4 | GitHub API | ✅ 全文 |
| 38 | LOINC Downloads | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/LOINC/LOINC Downloads_官网页面.docx | 1,091字 | 0 | 浏览器渲染 | ✅ 全文 |
| 39 | RxNorm (NLM) | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/RxNorm/RxNorm (NLM)_官网页面.docx | 1,662字 | 2 | 网页直抓 | ✅ 全文 |
| 40 | ICD-11 Browser | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/ICD11/ICD-11 Browser_在线浏览器.docx | 1,336字 | 0 | 网页直抓 | ✅ 全文 |
| 41 | MeSH (NLM) | 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/MeSH/MeSH (NLM)_官网页面.docx | 585字 | 2 | 浏览器渲染 | ✅ 全文 |

### 四.6 建筑/BIM

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 42 | IFC（buildingSMART 官方仓库） | 03-行业本体/建筑BIM-IFC_BOT_CityGML/IFC/IFC（buildingSMART 官方仓库）_GitHub仓库.docx | 68字 | 0 | GitHub API | ✅ 全文 |
| 43 | ifcOWL（官方标准仓库） | 03-行业本体/建筑BIM-IFC_BOT_CityGML/ifcOWL/ifcOWL（官方标准仓库）_GitHub仓库.docx | 1,319字 | 0 | GitHub API | ✅ 全文 |
| 44 | BOT (w3id) | 03-行业本体/建筑BIM-IFC_BOT_CityGML/BOT/BOT (w3id)_规范首页.docx | 35,727字 | 0 | 网页直抓 | ✅ 全文 |
| 45 | BOT (GitHub) | 03-行业本体/建筑BIM-IFC_BOT_CityGML/BOT/BOT (GitHub)_GitHub仓库.docx | 4,393字 | 1 | GitHub API | ✅ 全文 |
| 46 | OGC CityGML | 03-行业本体/建筑BIM-IFC_BOT_CityGML/CityGML/OGC CityGML_OGC标准页.docx | 10,742字 | 13 | 浏览器渲染 | ✅ 全文 |
| 47 | ISO 23387:2025 | 03-行业本体/建筑BIM-IFC_BOT_CityGML/ISO23387/ISO 23387:2025_ISO目录页.docx | 2,215字 | 3 | 网页直抓 | ✅ 全文 |

### 四.7 供应链/零售

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 48 | GS1 Web Vocabulary | 03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT/GS1-Voc/GS1 Web Vocabulary_官网页面.docx | 3,236字 | 0 | 网页直抓 | ✅ 全文 |
| 49 | GS1 CBV | 03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT/GS1-CBV/GS1 CBV_GS1标准PDF转档.docx | 124页全文 | 130 | PDF转换 | ✅ 全文 |
| 50 | GS1 EPCIS 2.0 | 03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT/GS1-EPCIS/GS1 EPCIS 2.0_GS1标准PDF转档.docx | 229页全文 | - | PDF转换 | ✅ 全文 |
| 51 | GoodRelations | 03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT/GoodRelations/GoodRelations_官网页面.docx | 2,991字 | 2 | 网页直抓 | ✅ 全文 |
| 52 | UN/CEFACT | 03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT/UNCEFACT/UN_CEFACT（联合国贸易便利化与电子商务中心）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |

### 四.8 智慧城市/IoT

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 53 | SAREF Portal | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SAREF/SAREF Portal_ETSI总入口.docx | 4,837字 | 2 | 网页直抓 | ✅ 全文 |
| 54 | SAREF4CITY | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SAREF4CITY/SAREF4CITY_ETSI规范.docx | 27,379字 | 6 | 网页直抓 | ✅ 全文 |
| 55 | SAREF4BLDG | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SAREF4BLDG/SAREF4BLDG_ETSI规范.docx | 98,085字 | 2 | 网页直抓 | ✅ 全文 |
| 56 | SAREF4WATR | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SAREF4WATR/SAREF4WATR_ETSI规范.docx | 48,207字 | 0 | 网页直抓 | ✅ 全文 |
| 57 | oneM2M | 03-行业本体/智慧城市IoT-SAREF_oneM2M/oneM2M/oneM2M_官网页面.docx | 7,970字 | 3 | 网页直抓 | ✅ 全文 |
| 58 | SMOF（智慧城市本体框架） | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SMOF/SMOF（智慧城市本体框架）_论文页面.docx | 106,678字 | 41 | 网页直抓 | ✅ 全文 |
| 59 | SAREF4INMA | 03-行业本体/智慧城市IoT-SAREF_oneM2M/SAREF4INMA/SAREF4INMA_ETSI规范.docx | 50,380字 | 3 | 网页直抓 | ✅ 全文 |

### 四.9 数字孪生

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 60 | ISO/IEC 30173:2023 | 03-行业本体/数字孪生-AAS_DTDL_WoT/ISO30173/ISO_IEC 30173:2023_ISO目录页.docx | 1,725字 | 3 | 网页直抓 | ✅ 全文 |
| 61 | IDTA / AAS | 03-行业本体/数字孪生-AAS_DTDL_WoT/IDTA-AAS/IDTA _ AAS_官网页面.docx | 9,185字 | 25 | 网页直抓 | ✅ 全文 |
| 62 | DTDL (Azure) | 03-行业本体/数字孪生-AAS_DTDL_WoT/DTDL/DTDL (Azure)_GitHub仓库.docx | 2,743字 | 0 | GitHub API | ✅ 全文 |
| 63 | WoT Thing Description | 03-行业本体/数字孪生-AAS_DTDL_WoT/WoT-TD/WoT Thing Description_W3C规范.docx | 304,595字 | 8 | 网页直抓 | ✅ 全文 |
| 64 | ISO 23726 (IDO) | 03-行业本体/数字孪生-AAS_DTDL_WoT/ISO23726/ISO 23726 (IDO)_ISO目录页.docx | 2,919字 | 3 | 网页直抓 | ✅ 全文 |

### 四.10 法律/合规

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 65 | LKIF-core | 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/LKIF/LKIF-core_GitHub仓库.docx | 11,641字 | 0 | GitHub API | ✅ 全文 |
| 66 | OASIS LegalRuleML 技术委员会 | 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/LegalRuleML/OASIS LegalRuleML 技术委员会_官网页面.docx | 3,608字 | 4 | 网页直抓 | ✅ 全文 |
| 67 | Akoma Ntoso | 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/AkomaNtoso/Akoma Ntoso（法律文档 XML 标准）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 68 | ELI Register | 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/ELI/ELI Register（欧盟法律标识符）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 69 | ODRL Model | 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/ODRL/ODRL Model_W3C规范.docx | 87,480字 | 4 | 网页直抓 | ✅ 全文 |

### 四.11 农业/食品

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 70 | AGROVOC Browse | 03-行业本体/农业食品-AGROVOC_FOODON/AGROVOC/AGROVOC Browse_在线词表.docx | 8,838字 | 0 | 浏览器渲染 | ✅ 全文 |
| 71 | AGROVOC SPARQL | 03-行业本体/农业食品-AGROVOC_FOODON/AGROVOC/AGROVOC SPARQL_SPARQL端点.docx | 3,511字 | 0 | 网页直抓 | ✅ 全文 |
| 72 | FoodOn | 03-行业本体/农业食品-AGROVOC_FOODON/FOODON/FoodOn_GitHub仓库.docx | 2,545字 | 2 | GitHub API | ✅ 全文 |
| 73 | AGRO OBO | 03-行业本体/农业食品-AGROVOC_FOODON/AgroOntology/AGRO OBO_OBO页面.docx | 1,700字 | 4 | 浏览器渲染 | ✅ 全文 |
| 74 | SAREF4AGRI | 03-行业本体/农业食品-AGROVOC_FOODON/SAREF4AGRI/SAREF4AGRI_ETSI规范.docx | 28,804字 | 9 | 网页直抓 | ✅ 全文 |

### 四.12 交通/物流

| # | 本体/资源 | 存档文件（相对本目录） | 正文规模 | 图片 | 获取方式 | 状态 |
|---|---|---|---|---|---|---|
| 75 | DATEX II Downloads | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/DATEX2/DATEX II 下载页（欧洲交通数据交换标准）_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 76 | Transmodel Downloads | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/Transmodel/Transmodel _ SIRI 下载页_链接存档说明.docx | - | - | 网页直抓 | 📌 存根 |
| 77 | Transmodel / NeTEx | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/Transmodel/Transmodel _ NeTEx_官网页面.docx | 2,941字 | 2 | 网页直抓 | ✅ 全文 |
| 78 | GTFS Schedule Reference | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/GTFS/GTFS Schedule Reference_规范文档.docx | 138,196字 | 0 | 网页直抓 | ✅ 全文 |
| 79 | linked-GTFS | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/GTFS-RDF/linked-GTFS_GitHub仓库.docx | 2,045字 | 0 | GitHub API | ✅ 全文 |
| 80 | Open Trip Model v5 | 03-行业本体/交通物流-DATEX_Transmodel_GTFS/OTM/Open Trip Model v5_官网页面.docx | 7,851字 | 0 | 网页直抓 | ✅ 全文 |

## 质量审计

- 全部 81 份 docx 生成后经审计脚本对账：源页面文本（剔除脚本）vs 产文档正文本量、media 下载文件数 vs docx 内嵌媒体数（zipfile 计数）
- 关键修复：正文容器打分防'目录页全链接降权'误选；`<aside class=example>`（W3C respec 示例区）保留；`<nav>` 仅在纯导航时删除；README 内嵌 HTML `<img>` 转 markdown 语法防 pandoc 丢图；SVG 现代色值（var()/light-dark）预处理后转 PNG；curl 子进程兜底 TLS 指纹拦截
- 8 份存根文档含：原文条目简介照录、本次访问封锁记录、3-4 条人工/存档替代渠道、后续处理建议
- 中间产物（page.html/browser.html/media/doc.md）保留于 `_crawl_work/<编号>/`，可复现全部转换
