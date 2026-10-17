# 医疗/生命科学领域本体标准文档清单（SNOMED / FHIR / OBO Foundry）

> 采集日期：2026-10-16 | 共 3 个条目、4 份文件，全部验证通过

## 1. SNOMED CT（SNOMED CT 临床术语集）

| 文件 | 类型 | 大小 | 页数 | 来源 | 状态 |
|---|---|---|---|---|---|
| `SNOMED/SNOMED CT Starter Guide.pdf` | PDF 1.3 | 2.0 MB | 63 | CTSA One Health Alliance 镜像（SNOMED International 官方导出版）<br>https://ctsaonehealthalliance.org/wp-content/uploads/2023/09/doc_StarterGuide_Current-en-US_INT_20170728.pdf | ✅ 成功（PyPDF2 验证 63 页，官方 2017-07-28 版） |

- 官方现址（Web 版）：https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-starter-guide
- 说明：SNOMED International 文档平台已从 Confluence（confluence.ihtsdotools.org）迁移至 docs.snomed.org，官方不再提供独立 PDF，本文件为官方 PDF 导出版的可信镜像。
- Compositional Grammar Specification：官方现为纯 Web 版（https://docs.snomed.org/snomed-ct-specifications/snomed-ct-compositional-grammar-specification），历史 PDF 直链均已失效，未采集。

## 2. HL7 FHIR（Fast Healthcare Interoperability Resources）

| 文件 | 类型 | 大小 | 内容 | 来源 | 状态 |
|---|---|---|---|---|---|
| `HL7-FHIR/FHIR R5 完整规范包 fhir-spec.zip` | ZIP (store) | 413,835,552 B（394 MB） | 82,916 个文件 / 解压约 2 GB，R5 (v5.0.0) 完整规范（含 index.html、site/ 全部页面、示例） | HL7 官方 R5 downloads 页<br>https://hl7.org/fhir/R5/fhir-spec.zip | ✅ 成功（unzip -t 全量校验无错误；大小与 Content-Length 逐字节一致） |

- 官方 downloads 页：https://hl7.org/fhir/R5/downloads.html
- 说明：任务线索中的 `full-ig.zip` 已 404，官方完整规范包现名为 `fhir-spec.zip`（downloads 页标注 "The whole specification"，用于本地部署完整副本）。

## 3. OBO Foundry（Open Biological and Biomedical Ontologies）

| 文件 | 类型 | 大小 | 页数 | 来源 | 状态 |
|---|---|---|---|---|---|
| `OBO-Foundry/OBO Foundry in 2021 (Database).pdf` | PDF 1.5 | 1.2 MB | 9 | NLM/NIH 官方 AWS 开放数据集 pmc-oa-opendata（PMC8546234.1，CC BY）<br>https://pmc-oa-opendata.s3.amazonaws.com/PMC8546234.1/PMC8546234.1.pdf | ✅ 成功（MD5 与官方元数据完全一致：291bd347b1f4cc5c190c8e5bd28cf311） |
| `OBO-Foundry/OBO Foundry coordinated evolution 2007 (Nat Biotech).pdf` | PDF 1.4 | 216 KB | 5 | 华盛顿大学机构库（EPrints，出版版 NBT 排版）<br>http://sigpubs.si.washington.edu/id/eprint/211/2/nbt1346.pdf | ✅ 成功（PyPDF2 验证 5 页 = NBT 25(11):1251–1255 出版版） |

- Jackson R, et al. "OBO Foundry in 2021: operationalizing open data principles to evaluate ontologies." *Database (Oxford)* 2021;2021:baab069. DOI: 10.1093/database/baab069（注：该文刊于 Database 而非 NAR；PMC 号 PMC8546234）
- Smith B, et al. "The OBO Foundry: coordinated evolution of ontologies to support biomedical data integration." *Nature Biotechnology* 2007;25(11):1251–1255. DOI: 10.1038/nbt1346（PMC2814061）
- 下载备注：PMC 网站 PDF 端点有 reCAPTCHA 反爬；NCBI 已于 2026 年将 PMC 数据集迁移至 AWS（pmc-oa-opendata S3 桶，匿名可读），2021 论文经官方元数据 JSON 定位到 PDF 直链；Smith 2007 为无 CC 许可的 NIHMS 手稿，云数据集不分发其 PDF，改从 UW 机构库取得出版版。

## 采集过程要点（备查）

- OSTI（www.osti.gov）、Wayback Machine（web.archive.org）：本网络环境不可达（连接超时）
- academic.oup.com、europepmc.org：Cloudflare 拦截（"Just a moment..."），curl 无法通过
- nature.com 可达但 nbt1346 为付费墙（旧 .pdf 链接现返回落地页 HTML）
- 可用通道：hl7.org、docs.snomed.org、pmc.ncbi.nlm.nih.gov 落地页（PDF 端点除外）、api.crossref.org、api.semanticscholar.org、pmc-oa-opendata.s3.amazonaws.com、sigpubs.si.washington.edu
