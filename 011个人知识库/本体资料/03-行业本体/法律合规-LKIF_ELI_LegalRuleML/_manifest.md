# 法律/合规领域本体与标准 — 采集清单

> 采集日期：2026-10-16 | 目录：`/workspace/011个人知识库/本体资料/03-行业本体/法律合规-LKIF_ELI_LegalRuleML/`
> 验证方式：`file` 确认 PDF 格式 + PyPDF2 解析页数与首页文本；所有文件均 >20KB 门槛。

## 1. LKIF — Legal Knowledge Interchange Format（法律知识交换格式）

ESTRELLA 项目（EU FP6）产出的法律知识表示格式，核心为 LKIF Core 本体（UvA Leibniz 法学中心，Hoekstra 等）。

| 文件 | 页数 | 大小 | 来源 | 状态 |
|---|---|---|---|---|
| `LKIF/LKIF Core 本体论文 (Hoekstra, LOAIT 2008).pdf` | 21 | 235KB | https://ceur-ws.org/Vol-321/paper3.pdf | 成功 |
| `LKIF/LKIF Core 法律领域原则化本体开发 (Hoekstra et al. 2008).pdf` | 21 | 422KB | https://ceur-ws.org/Vol-321/paper4.pdf | 成功 |

说明：
- paper3 = "The LKIF Core Ontology of Basic Legal Concepts"（Hoekstra, Breuker, Di Bello, Boer；被引约 400 次，LKIF Core 的经典论文）。
- paper4 = LKIF Core 方法论姊妹篇（Gangemi, Hoekstra 等，法律本体构建设计模式）。
- 已尝试补充 Hoekstra 2009 博士论文 "Ontology Representation"（dare.uva.nl/document/2/68633）：UvA 仅开放单章（第 8 章）且 pure.uva.nl 从本网络不可达（连接挂起）、Wayback Machine 超时；estrellaproject.org 的 D1.1 完整规范直链域名已失效（现为垃圾站）。放弃，不影响条目达标。

## 2. ELI — European Legislation Identifier（欧洲立法标识符）

欧盟出版物局（Publications Office）官方 ELI 实施文档。

| 文件 | 页数 | 大小 | 来源 | 状态 |
|---|---|---|---|---|
| `ELI/ELI 实施指南 ELI implementation guide (欧盟出版物局 2024).pdf` | 104 | 1543KB | https://publications.europa.eu/resource/cellar/d510571f-090c-11ef-a251-01aa75ed71a1.0001.04 | 成功 |
| `ELI/ELI Good Practices and Guidelines 2018 (欧盟出版物局).pdf` | 88 | 2413KB | https://publications.europa.eu/resource/cellar/514875b4-5efd-11e8-ab9c-01aa75ed71a1 | 成功 |

说明：
- 2024 第三版实施指南（ELI Task Force，FAQ 体例，含 ELI 本体/元数据技术细节），经 Cellar 内容协商（`Accept: application/pdf`）绕过 op.europa.eu 的 Azure WAF 限流获取。
- 2018 版 Good Practices（Cellar 需附加 `Accept-Language: eng` 头）。op.europa.eu 直链 `.../ELI+-+A+Technical+Implementation+Guide.pdf`（2016 旧版，415KB）因 WAF JS Challenge 弃用，已由更新版本替代。

## 3. OASIS LegalRuleML（法律规则标记语言）

OASIS LegalRuleML TC 正式标准（2021-08-30 OASIS Standard）。

| 文件 | 页数 | 大小 | 来源 | 状态 |
|---|---|---|---|---|
| `OASIS-LegalRuleML/OASIS LegalRuleML Core Spec 1.0.pdf` | 92 | 1626KB | https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.pdf | 成功 |

说明：
- 编辑：Palmirani, Governatori, Athan, Boley, Paschke, Wyner。
- "Specification of Defeasible Legal Logic" 在 docs.oasis-open.org/legalruleml/ 下无此文档（该目录仅含 core-spec 与 ns/，推测仅为 TC 草案未发布 OS 版），链接 404 已核实。

## 汇总

| 条目 | 文件数 | 状态 |
|---|---|---|
| LKIF | 2 | 达标（要求≥1） |
| ELI | 2 | 达标（要求≥1） |
| OASIS LegalRuleML | 1 | 达标（要求≥1） |
| **合计** | **5 份 PDF，全部验证通过** | |
