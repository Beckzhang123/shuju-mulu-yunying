# W3C 语义网/本体基础设施标准文档 — 收录清单

采集日期：2026-10-16。共 6 个条目、7 份权威文档（SKOS 收 Reference + Primer 两份），每份均含 PDF 版（pandoc+WeasyPrint 渲染，A4）及原始来源文件（.md 为网页正文 markdown，.html 为官方原始页面）。

| 条目 | 文件 | 页数 | 格式 | 来源 URL | 版本/状态 | 状态 |
|---|---|---|---|---|---|---|
| OWL 2 | OWL2/Owl 2 Primer (W3C).pdf (+ source.md) | 98 | PDF | https://www.w3.org/TR/owl2-primer/ | W3C Recommendation, 2012-12-11（第二版） | 完成 |
| RDF 1.1 | RDF11/Rdf 1.1 Primer (W3C).pdf (+ source.md) | 20 | PDF | https://www.w3.org/TR/rdf11-primer/ | W3C Working Group Note, 2014-06-24 | 完成 |
| SKOS | SKOS/Skos Reference (W3C).pdf (+ source.md) | 55 | PDF | https://www.w3.org/TR/skos-reference/ | W3C Recommendation, 2009-08-18 | 完成 |
| SKOS | SKOS/Skos Primer (W3C).pdf (+ source.md) | 29 | PDF | https://www.w3.org/TR/skos-primer/ | W3C Working Group Note, 2009-08-18 | 完成 |
| PROV-O | PROV-O/Prov-O The PROV Ontology (W3C).pdf (+ source.html) | 99 | PDF | https://www.w3.org/TR/prov-o/ | W3C Recommendation, 2013-04-30 | 完成 |
| DCAT 3 | DCAT3/Dcat 3 (W3C).pdf (+ source.html) | 110 | PDF | https://www.w3.org/TR/vocab-dcat-3/ | W3C Recommendation, 2024-08-22 | 完成 |
| SSN/SOSA | SSN/Ssn Semantic Sensor Network Ontology (W3C).pdf (+ source.html) | 81 | PDF | https://www.w3.org/TR/vocab-ssn/ | W3C Recommendation, 2017-10-19（2017-12-08 链接勘误） | 完成 |

## 验证

全部 PDF 经 `file` 确认为 PDF 1.7、PyPDF2 可读并统计页数、体积均 > 175KB（>20KB 要求）。正文完整性抽验：各文档首尾页文本与官方版本末节（References / Acknowledgments / Appendix）对账一致；中文与数学符号（⊑ 等）经 Noto 字体回退渲染正常。

## 获取渠道说明（w3.org 对本机网络启用了 Cloudflare 人机验证，无法直连下载）

- OWL 2 Primer / RDF 1.1 Primer / SKOS 两篇：Z.ai webReader 服务端抓取官方 /TR/ 页面转 markdown，自会话记录原样落盘。
- PROV-O：W3C 官方 GitHub 仓库 w3c/prov 存档的 REC 正式版快照（ontology/releases/REC-prov-o-20130430/Overview.html），原始 HTML。
- DCAT 3、SSN/SOSA：Common Crawl 抓取存档中的官方 /TR/ 页面原始 HTML（WARC 记录解压），分别含 REC-vocab-dcat-3-20240822 与 REC-vocab-ssn-20171019 标识，非草稿版。
- PDF 均由源文件本机渲染生成；图片/图表因源站防盗链未随文保存（正文文本完整）。


# 02-本体基础设施 — 网页存档清单（2026-10-18 OMBOK 采集）

> 来源：OMBOK《14 大行业本体库全景与简介》80 链接采集项目，总清单见根目录《OMBOK行业本体全景_80链接采集清单.md》

