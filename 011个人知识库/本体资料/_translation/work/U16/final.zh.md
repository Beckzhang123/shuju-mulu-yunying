# DCAT 3 数据目录词汇（中文全译）

> 原文：Dcat 3 (W3C).pdf ｜ 来源：W3C（W3C 推荐标准，2024 年 8 月 22 日） ｜ 原文页数：110 页

W3C

# 数据目录词汇（DCAT）——第 3 版

W3C 推荐标准（W3C Recommendation） 2024 年 8 月 22 日

关于本文档的更多细节

本版本：
https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/

最新发布版本：
https://www.w3.org/TR/vocab-dcat-3/

最新编辑草稿：
https://w3c.github.io/dxwg/dcat/

历史：
https://www.w3.org/standards/history/vocab-dcat-3/

提交历史：
https://github.com/w3c/dxwg/commits/

实现报告：
https://w3c.github.io/dxwg/dcat3-implementation-report/

前一推荐标准：
https://www.w3.org/TR/2020/REC-vocab-dcat-2-20200204/

编辑：
Riccardo Albertoni（特邀专家 / 意大利 CNR - Consiglio Nazionale delle Ricerche）

David Browning（特邀专家）（曾就职于 Refinitiv.com）

Simon J D Cox（特邀专家）（曾就职于 CSIRO）

Alejandra Gonzalez Beltran（特邀专家 / 英国科学技术设施委员会科学计算部）（曾就职于牛津大学）

Andrea Perego（特邀专家）

Peter Winstanley（特邀专家）

前任编辑：
Fadi Maali（DERI，数字企业研究所）

John Erickson（Tetherless World Constellation (RPI)）

反馈：
GitHub w3c/dxwg（拉取请求、新议题、开放议题）

public-dxwg-comments@w3.org，主题行标注 \[vocab-dcat-3\] ……消息主题……（存档）

勘误：
存在勘误（见原文档）。

贡献者
Makx Dekkers

另见翻译。

本文档还提供以下非规范性格式：Turtle、RDF/XML 和 JSON-LD。

版权所有 © 2024 万维网联盟（World Wide Web Consortium，W3C）。适用 W3C 责任、商标及宽松文档许可规则。

------------------------------------------------------------------------

（注）

DCAT 3 取代 DCAT 2 \[VOCAB-DCAT-2\]，但并未使其废弃。DCAT 3 维护 DCAT 命名空间，因为其术语保持了与 DCAT 2 的向后兼容性。DCAT 3 放宽了若干约束并新增了类和属性，但这些变更不会破坏先前术语的定义。

任何新实现都应当采用 DCAT 3，而既有实现无需升级到 DCAT 3，除非它们希望使用新特性。特别是，与 DCAT 3 新特性（如版本管理、数据集系列和逆属性）不重叠的现有 DCAT 2 部署无需做任何更改即可保持与 DCAT 3 的一致性。

## 摘要

DCAT 是一种 RDF 词汇表，旨在促进 Web 上发布的数据目录之间的互操作性。本文档定义其模式（schema）并给出使用示例。

DCAT 使发布者能够使用标准模型和词汇表在目录中描述数据集和数据服务，从而便于从多个目录消费和聚合元数据。这可以提高数据集和数据服务的可发现性。它还使得以去中心化的方式发布数据目录成为可能，并使得跨多个站点的目录对数据集进行联邦搜索成为可能——使用相同的查询机制和结构。聚合后的 DCAT 元数据还可以在数字保存过程中充当清单文件。

DCAT 术语的命名空间为 `http://www.w3.org/ns/dcat#`

DCAT 命名空间的建议前缀为 `dcat`

## 本文档的状态

*本节描述本文档发布时的状态。当前 W3C 出版物清单及本技术报告的最新修订版可在 W3C 技术报告索引中查阅：https://www.w3.org/TR/。*

本文档定义对 DCAT 2 词汇表（\[VOCAB-DCAT-2\]）的一次重大修订，以响应在先前词汇表开发期间无法考虑的用例、需求和社区经验。本修订在支持多样化的数据描述与数据集交换方式的同时，按照社区实践扩展了 DCAT 标准。DCAT 词汇表的主要变更包括：

- 新增 `spdx:checksum` 属性和 `spdx:Checksum` 类，用于为 DCAT 分发（distribution）提供校验摘要
- 新增支持版本管理的属性，例如 `dcat:version`、`dcat:previousVersion`、`dcat:hasCurrentVersion`，参见第 11 节"版本管理"
- 新增 `dcat:DatasetSeries` 类及用于表示数据集系列的属性，参见第 12 节"数据集系列"

这一新版本的词汇表更新并扩展了原有词汇表，同时保持向后兼容性。重要变更的完整清单（含相关 GitHub 议题链接）见附录 D"变更历史"。

数据交换工作组（Data eXchange Working Group）已考虑和讨论但因缺乏成熟度或共识而未予处理的问题、需求和特性收集在 GitHub 中。其中被认为对未来版本具有优先级的议题列入里程碑"DCAT Future Priority Work"。

### DCAT 历史

最初的 DCAT 词汇表由数字企业研究所（DERI）开发并托管，随后由电子政务兴趣组（eGov Interest Group）加以完善，最终于 2014 年由政府关联数据（GLD）工作组标准化为 \[VOCAB-DCAT-1\]。

DCAT 的第二个推荐版本，即 DCAT 2 \[VOCAB-DCAT-2\]，由数据交换工作组开发，以响应一组新的用例和需求 \[DCAT-UCR\]——这些来自自最初版本以来人们使用 DCAT 词汇表的经验，以及第一个版本中未予考虑的新应用。

DCAT 的本版本，即 DCAT 3，由数据交换工作组开发，考虑了上一轮标准化中遗留未处理的较为紧迫的用例和请求。相对于 \[VOCAB-DCAT-2\] 的变更摘要见附录 D"变更历史"。

### 外部术语

DCAT 吸收了既有词汇表中能够找到的、含义恰当且稳定的术语，例如 `foaf:homepage` 和 `dcterms:title。为方便使用，DCAT 词汇表中包含了这些外部定义术语的非正式摘要定义，而权威定义可在规范性引用文献中找到。引用文献中定义的变更（如有）将取代本规范中给出的摘要定义。请注意，与 DCAT 的一致性（见第 4 节"一致性"）仅涉及 DCAT 词汇表规范中术语的使用，因此其他外部定义可能发生的变更不会影响 DCAT 实现的一致性。

### 请提交意见

工作组邀请发布者使用本文档所述修订版 DCAT 描述其目录和数据集，并按照"报告 DCAT 修订实现"的说明报告其实现。这些信息及后续分析发布于实现报告中。

本文档由数据交换工作组按"推荐标准轨道"发布为推荐标准（Recommendation）。

W3C 建议广泛部署本规范，作为 Web 的标准。

W3C 推荐标准是经过广泛共识构建后由 W3C 及其成员背书的规范，且工作组成员承诺对实现提供免版税许可。

本文档由依据 W3C 专利政策运作的组别制定。W3C 维护着与该组交付物相关的任何专利披露的公开清单；该页面还包含披露专利的说明。任何实际知悉某项专利并相信其包含必要权利要求（Essential Claim(s)）的个人，必须按照 W3C 专利政策第 6 节披露相关信息。

本文档遵循 2023 年 11 月 3 日的 W3C 流程文档。

## 目录

1.  第 1 节 引言
2.  第 2 节 变更动机
3.  第 3 节 命名空间
    1.  3.1 规范性命名空间
    2.  3.2 非规范性命名空间
4.  第 4 节 一致性
5.  第 5 节 词汇表概述
    1.  5.1 DCAT 范围
    2.  5.2 RDF 相关考量
    3.  5.3 基本示例
    4.  5.4 按主题对数据集分类
    5.  5.5 对数据集类型分类
    6.  5.6 描述目录记录元数据
    7.  5.7 仅可通过某 Web 页面获取的数据集
    8.  5.8 既可下载又可通过某 Web 页面获取的数据集
    9.  5.9 通过服务获取的数据集
6.  第 6 节 词汇表规范
    1.  6.1 RDF 表示
    2.  6.2 来自其他词汇表的元素
        1.  6.2.1 互补词汇表
        2.  6.2.2 元素定义
    3.  6.3 类：Catalog（目录）
        1.  6.3.1 属性：homepage（主页）
        2.  6.3.2 属性：themes（主题）
        3.  6.3.3 属性：resource（资源）
        4.  6.3.4 属性：dataset（数据集）
        5.  6.3.5 属性：service（服务）
        6.  6.3.6 属性：catalog（目录）
        7.  6.3.7 属性：catalog record（目录记录）
    4.  6.4 类：Cataloged Resource（编目资源）
        1.  6.4.1 属性：access rights（访问权限）
        2.  6.4.2 属性：conforms to（遵循）
        3.  6.4.3 属性：contact point（联系点）
        4.  6.4.4 属性：creator（创建者）
        5.  6.4.5 属性：description（描述）
        6.  6.4.6 属性：title（标题）
        7.  6.4.7 属性：release date（发布日期）
        8.  6.4.8 属性：update/modification date（更新/修改日期）
        9.  6.4.9 属性：language（语言）
        10. 6.4.10 属性：publisher（发布者）
        11. 6.4.11 属性：identifier（标识符）
        12. 6.4.12 属性：theme/category（主题/类目）
        13. 6.4.13 属性：type/genre（类型/体裁）
        14. 6.4.14 属性：relation（关系）
        15. 6.4.15 属性：qualified relation（限定关系）
        16. 6.4.16 属性：keyword/tag（关键词/标签）
        17. 6.4.17 属性：landing page（着陆页）
        18. 6.4.18 属性：qualified attribution（限定署名）
        19. 6.4.19 属性：license（许可）
        20. 6.4.20 属性：rights（权利）
        21. 6.4.21 属性：has part（具有部分）
        22. 6.4.22 属性：has policy（具有政策）
        23. 6.4.23 属性：is referenced by（被引用）
        24. 6.4.24 属性：previous version（前一版本）
        25. 6.4.25 属性：has version（具有版本）
        26. 6.4.26 属性：current version（当前版本）
        27. 6.4.27 属性：replaces（取代）
        28. 6.4.28 属性：version（版本）
        29. 6.4.29 属性：version notes（版本说明）
        30. 6.4.30 属性：status（状态）
        31. 6.4.31 属性：first（首成员）
        32. 6.4.32 属性：last（末成员）
        33. 6.4.33 属性：previous（前一成员）
    5.  6.5 类：Catalog Record（目录记录）
        1.  6.5.1 属性：title（标题）
        2.  6.5.2 属性：description（描述）
        3.  6.5.3 属性：listing date（编目日期）
        4.  6.5.4 属性：update/modification date（更新/修改日期）
        5.  6.5.5 属性：primary topic（主题）
        6.  6.5.6 属性：conforms to（遵循）
    6.  6.6 类：Dataset（数据集）
        1.  6.6.1 属性：distribution（分发）
        2.  6.6.2 属性：frequency（频率）
        3.  6.6.3 属性：in series（属于系列）
        4.  6.6.4 属性：spatial/geographical coverage（空间/地理覆盖范围）
        5.  6.6.5 属性：spatial resolution（空间分辨率）
        6.  6.6.6 属性：temporal coverage（时间覆盖范围）
        7.  6.6.7 属性：temporal resolution（时间分辨率）
        8.  6.6.8 属性：was generated by（生成活动）
    7.  6.7 类：Dataset Series（数据集系列）
    8.  6.8 类：Distribution（分发）
        1.  6.8.1 属性：title（标题）
        2.  6.8.2 属性：description（描述）
        3.  6.8.3 属性：release date（发布日期）
        4.  6.8.4 属性：update/modification date（更新/修改日期）
        5.  6.8.5 属性：license（许可）
        6.  6.8.6 属性：access rights（访问权限）
        7.  6.8.7 属性：rights（权利）
        8.  6.8.8 属性：has policy（具有政策）
        9.  6.8.9 属性：access URL（访问 URL）
        10. 6.8.10 属性：access service（访问服务）
        11. 6.8.11 属性：download URL（下载 URL）
        12. 6.8.12 属性：byte size（字节大小）
        13. 6.8.13 属性：spatial resolution（空间分辨率）
        14. 6.8.14 属性：temporal resolution（时间分辨率）
        15. 6.8.15 属性：conforms to（遵循）
        16. 6.8.16 属性：media type（媒体类型）
        17. 6.8.17 属性：format（格式）
        18. 6.8.18 属性：compression format（压缩格式）
        19. 6.8.19 属性：packaging format（打包格式）
        20. 6.8.20 属性：checksum（校验和）
    9.  6.9 类：Data Service（数据服务）
        1.  6.9.1 属性：endpoint URL（端点 URL）
        2.  6.9.2 属性：endpoint description（端点描述）
        3.  6.9.3 属性：serves dataset（提供数据集）
    10. 6.10 类：Concept Scheme（概念方案）
    11. 6.11 类：Concept（概念）
    12. 6.12 类：Organization/Person（组织/个人）
    13. 6.13 类：Relationship（关系）
        1.  6.13.1 属性：relation（关系）
        2.  6.13.2 属性：had role（承担角色）
    14. 6.14 类：Role（角色）
    15. 6.15 类：Period of Time（时间段）
        1.  6.15.1 属性：start date（开始日期）
        2.  6.15.2 属性：end date（结束日期）
        3.  6.15.3 属性：beginning（起点）
        4.  6.15.4 属性：end（终点）
    16. 6.16 类：Location（位置）
        1.  6.16.1 属性：geometry（几何）
        2.  6.16.2 属性：bounding box（包围盒）
        3.  6.16.3 属性：centroid（质心）
    17. 6.17 类：Checksum（校验和）
        1.  6.17.1 属性：algorithm（算法）
        2.  6.17.2 属性：checksum value（校验值）
7.  第 7 节 逆属性的使用
8.  第 8 节 可解引用标识符
    1.  8.1 指明常见标识符类型
9.  第 9 节 许可与权利声明
10. 第 10 节 时间与空间
    1.  10.1 时间属性
    2.  10.2 空间属性
11. 第 11 节 版本管理
    1.  11.1 版本间的关系
        1.  11.1.1 版本链与版本层次
        2.  11.1.2 被其他版本取代的版本
    2.  11.2 版本信息
    3.  11.3 资源生命周期
    4.  11.4 版本管理的互补方法
12. 第 12 节 数据集系列
    1.  12.1 如何指明数据集系列
    2.  12.2 数据集系列元数据
    3.  12.3 既有 DCAT 实现中的数据集系列
13. 第 13 节 数据引用
14. 第 14 节 质量信息
    1.  14.1 提供质量信息
    2.  14.2 记录对标准的一致性
        1.  14.2.1 对某标准的一致性
        2.  14.2.2 一致性程度
        3.  14.2.3 一致性测试结果
15. 第 15 节 限定关系
    1.  15.1 数据集与代理之间的关系
    2.  15.2 数据集与其他资源之间的关系
16. 第 16 节 DCAT 档案（Profile）
17. 第 17 节 安全与隐私考量
18. 第 18 节 无障碍考量
19. 附录 A 致谢
20. 附录 B 与 Schema.org 的对齐
21. 附录 C 示例
    1.  C.1 松散结构的目录
    2.  C.2 数据集溯源
    3.  C.3 关联数据集与出版物
    4.  C.4 数据服务
    5.  C.5 压缩与打包的分发
22. 附录 D 变更历史
23. 附录 E 自 2024 年 1 月 18 日候选推荐标准快照以来的变更
24. 附录 F 自 2022 年 5 月 10 日第四个公开工作草稿以来的变更
25. 附录 G 自 2022 年 1 月 11 日第三个公开工作草稿以来的变更
26. 附录 H 自 2021 年 5 月 4 日第二个公开工作草稿以来的变更
27. 附录 I 自 2020 年 12 月 17 日第一个公开工作草稿以来的变更
28. 附录 J 自 2020 年 2 月 4 日 W3C 推荐标准以来的变更
29. 附录 K 参考文献
    1.  K.1 规范性引用文献
    2.  K.2 说明性引用文献
## 1. 引言

*本节为非规范性内容。*

在不同组织、研究者、政府和公民之间共享数据资源需要提供元数据——无论数据是否开放，均是如此。DCAT 是一种用于在 Web 上发布数据目录的词汇表，最初是在 data.gov 和 data.gov.uk 等政府数据目录的背景下开发的，但它同样适用于其他情境，并已在其他情境中得到应用。

DCAT 3 扩展了前一版本，以支持更多用例和需求 \[DCAT-UCR\]。其中包括对数据集之外的其他资源（如数据集系列）进行编目的可能性。本修订还支持描述资源的版本管理，并提供了关于如何使用逆属性的指引。

DCAT 提供 RDF 类和属性，使数据集和数据服务能够被描述并纳入目录。使用标准模型和词汇表便于从多个目录消费和聚合元数据，这可以：

1.  提高数据集和数据服务的可发现性
2.  支持跨多个站点的目录对数据集进行联邦搜索

目录中描述的数据可以有多种格式，从电子表格，到 XML 和 RDF，再到各种专用格式。DCAT 对数据集的这些序列化格式不做任何假设，但确实区分了抽象的数据集与它的不同表现形式，即分发（distribution）。

数据通常通过某种服务提供，该服务支持对既有数据的抽取、子集选择或组合，或对由某种数据处理功能生成的新数据进行相应操作。DCAT 允许将数据访问服务的描述纳入目录。

互补词汇表可与 DCAT 联合使用，以提供更细致的、特定格式的信息。例如，如果某数据集为 RDF 格式，则可在 DCAT 中使用 VoID 词汇表 \[VOID\] 的属性来表达关于该数据集的各种统计信息。

本文档不规定部署以 DCAT 表达的数据目录的任何特定方法。DCAT 信息可以以多种形式呈现，包括可通过 SPARQL 端点访问的 RDF、以 \[HTML-RDFa\] 嵌入 HTML 页面，或序列化为 RDF/XML \[RDF-SYNTAX-GRAMMAR\]、\[N3\]、\[Turtle\]、\[JSON-LD\] 或其他格式。本文档中的示例使用 \[Turtle\]，因为它具有良好的可读性。

## 2. 变更动机

*本节为非规范性内容。*

2014 年 1 月发布的原始推荐标准 \[VOCAB-DCAT-1\] 提供了描述数据集的基本框架。它对作为抽象概念的*数据集*（dataset）与作为数据集表现形式的*分发*（distribution）做了重要区分。尽管 DCAT 已被广泛采用，但显然原始规范缺少若干关键特性，这些特性或通过档案（profile）机制补充——例如欧盟委员会的 DCAT-AP \[DCAT-AP\]，或通过在不同程度上基于该基础标准构建的更大型词汇表的开发来补充——例如医疗健康与生命科学社区档案 \[HCLS-Dataset\]、数据标签套件 \[DATS\] 等。制定 DCAT 2 \[VOCAB-DCAT-2\] 是为了解决不同社区的经验中暴露出的具体不足，其目标是改善这些更大型词汇表的产出之间的互操作性。例如，DCAT 2 提供了类、属性和指引，以处理标识符、数据集质量信息和数据引用等问题。

本修订版，即 DCAT 3，对规范进行了全面更新。相对于 2014 年推荐标准和 DCAT 2 的重要变更在正文中以"注"（Note）小节标出，并在附录 D"变更历史"中加以描述。

## 3. 命名空间

DCAT 的命名空间为 `http://www.w3.org/ns/dcat#`。DCAT 还大量使用来自其他词汇表的术语，特别是都柏林核心（Dublin Core）\[DCTERMS\]。DCAT 定义了自身的一组最简类和属性。

### 3.1 规范性命名空间

本推荐标准规范性部分中使用的命名空间和前缀如下表所示。

| **前缀**   | **命名空间 IRI**                                 | **来源**                                     |
|-----------|-----------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| `adms`    | `http://www.w3.org/ns/adms#`                  | \[VOCAB-ADMS\]                                                            |
| `dc`      | `http://purl.org/dc/elements/1.1/`            | \[DCTERMS\]                                                                                       |
| `dcat`    | `http://www.w3.org/ns/dcat#`                  | \[VOCAB-DCAT\]                                                                      |
| `dcterms` | `http://purl.org/dc/terms/`                   | \[DCTERMS\]                                                                                       |
| `dctype`  | `http://purl.org/dc/dcmitype/`                | \[DCTERMS\]                                                                                       |
| `foaf`    | `http://xmlns.com/foaf/0.1/`                  | \[FOAF\]                                                                                         |
| `locn`    | `http://www.w3.org/ns/locn#`                  | \[LOCN\]                                                                          |
| `odrl`    | `http://www.w3.org/ns/odrl/2/`                | \[ODRL-VOCAB\]                                                                    |
| `owl`     | `http://www.w3.org/2002/07/owl#`              | \[OWL2-SYNTAX\] |
| `prov`    | `http://www.w3.org/ns/prov#`                  | \[PROV-O\]                                                                                   |
| `rdf`     | `http://www.w3.org/1999/02/22-rdf-syntax-ns#` | \[RDF-SYNTAX-GRAMMAR\]                                                                  |
| `rdfs`    | `http://www.w3.org/2000/01/rdf-schema#`       | \[RDF-SCHEMA\]                                                                                      |
| `skos`    | `http://www.w3.org/2004/02/skos/core#`        | \[SKOS-REFERENCE\]                                                                                                         |
| `spdx`    | `http://spdx.org/rdf/terms#`                  | \[SPDX\]                                                                                                        |
| `time`    | `http://www.w3.org/2006/time#`                | \[OWL-TIME\]                                                                                    |
| `vcard`   | `http://www.w3.org/2006/vcard/ns#`            | \[VCARD-RDF\]                                                                                                              |
| `xsd`     | `http://www.w3.org/2001/XMLSchema#`           | \[XMLSCHEMA11-2\]                                                                                                |

### 3.2 非规范性命名空间

*本节为非规范性内容。*

本文档的示例和指引中使用、但不属于本推荐标准规范性部分的命名空间和前缀如下表所示。

| **前缀**          | **命名空间 IRI**                                      | **来源**                                                                                     |
|------------------|----------------------------------------------------|--------------------------------------------------------------------------------------------|
| `dqv`            | `http://www.w3.org/ns/dqv#`                        | \[VOCAB-DQV\]  |
| `earl`           | `http://www.w3.org/ns/earl#`                       | \[EARL10-Schema\] |
| `geosparql`      | `http://www.opengis.net/ont/geosparql#`            | \[GeoSPARQL\] |
| `oa`             | `http://www.w3.org/ns/oa#`                         | \[ANNOTATION-VOCAB\]                  |
| `pav`            | `http://purl.org/pav/`                             | \[PAV\]            |
| `sdmx-attribute` | `http://purl.org/linked-data/sdmx/2009/attribute#` | \[VOCAB-DATA-CUBE\]                 |
| `sdo`            | `https://schema.org/`                              | \[SCHEMA-ORG\]                                             |
| `xhv`            | `http://www.w3.org/1999/xhtml/vocab#`              | \[XHTML-VOCAB\]                                     |

## 4. 一致性

除标记为非规范性的小节外，本规范中的所有撰写指引、图、示例和注均为非规范性内容。本规范中的其余内容均为规范性内容。

本文档中的关键词*可以*（MAY）、*必须*（MUST）、*不得*（MUST NOT）和*应当*（SHOULD），当且仅当它们如此处所示以全大写形式出现时，应按照 BCP 14 \[RFC2119\] \[RFC8174\] 所述进行解释。

数据目录在满足以下条件时即符合 DCAT：

-   对数据的访问组织为数据集、分发、数据服务和数据集系列。
-   目录本身、相应编目资源及分发的 RDF 描述是可获取的（但 RDF 语法、访问协议和访问策略的选择不由本规范强制规定）。
-   目录中持有的、包含关于目录本身、相应编目资源及分发数据的所有元数据字段的内容均纳入该 RDF 描述，并使用 DCAT 中适当的类和属性来表达——除非不存在这样的类或属性。
-   DCAT 中定义的所有类和属性均以与本规范声明的语义相一致的方式使用。

符合 DCAT 的目录*可以*在其 RDF 描述中包含额外的非 DCAT 元数据字段和额外的 RDF 数据。

**DCAT 档案**（DCAT profile）是为数据目录增加额外约束的一种规范。符合某档案的数据目录同样符合 DCAT。档案中的额外约束*可以*包括：

-   基数约束，包括必需元数据字段的最小集合
-   标准 DCAT 类和属性的子类和子属性
-   DCAT 词汇表规范未涵盖的额外元数据字段的类和属性
-   作为属性可接受取值的受控词汇表或 IRI 集合
-   对目录 RDF 描述的特定访问机制（RDF 语法、协议）的要求

（注）

本文档所使用的*档案*（profile）概念，对应都柏林核心社区所称的*应用档案*（application profile）\[DCAP\]。

## 5. 词汇表概述

*本节为非规范性内容。*

### 5.1 DCAT 范围

DCAT 是一种用于表示数据目录的 RDF 词汇表。DCAT 围绕七个主要类构建（见图 1）：

-   `dcat:Catalog` 表示目录，即这样一种数据集：其中的每个条目都是描述某种资源的元数据记录；`dcat:Catalog` 的范围是关于**数据集**、**数据服务**或其他资源类型的元数据集合。
-   `dcat:Resource` 表示数据集、数据服务，或可由目录中某元数据记录描述的任何其他资源。该类并非设计为直接使用，而是 `dcat:Dataset`、`dcat:DataService` 和 `dcat:Catalog` 的父类。目录中的资源应是这些类之一（或其子类，或在 DCAT 档案或其他 DCAT 应用中定义的 `dcat:Resource` 的子类）的实例。`dcat:Resource` 实际上是定义任意类型资源目录的扩展点。`dcat:Dataset` 和 `dcat:DataService` 可用于未在任何目录中记载的数据集和服务。
-   `dcat:Dataset` 表示由单一代理或可识别社区发布或管理的数据集合。DCAT 中数据集的概念是宽泛而包容的，旨在容纳来自各社区的各类资源类型。数据有多种形式，包括数字、文本、像素、图像、声音及其他多媒体，以及潜在的其他类型，其中任何一种都可以被收集到数据集中。
-   `dcat:Distribution` 表示数据集的一种可访问形式，例如可下载的文件。
-   `dcat:DataService` 表示可通过接口（API）访问的操作集合，这些操作提供对一个或多个数据集或数据处理功能的访问。
-   `dcat:DatasetSeries` 是一种数据集，表示单独发布但共享某些使其归组的特征的数据集集合。
-   `dcat:CatalogRecord` 表示目录中的元数据记录，主要涉及注册信息，例如谁在何时添加了该记录。

[图：DCAT 模型概览，展示可作为 Catalog 成员的资源类及其相互关系。除特别指明外，DCAT 不提供基数约束。图见原文档]

（注）

与第 5 节"词汇表概述"的其余部分一样，该图为**非规范性**内容。此外，虽然该图使用 UML 风格的类表示法，但应当依照 RDF 常规的开世界假设来解释属性、关系及其基数的存在与否。每个类中所示的属性反映了第 6 节"词汇表规范"中类描述所规定的内容。开放式箭头表示 RDFS 的*子类*（sub-class-of）关系（而非面向对象的泛化）。为帮助理解每个类的完整范围，可用属性已从各"::超类"向下复制。

DCAT 中的**数据集**定义为"由单一代理发布或管理，并以一种或多种序列化形式或格式可供访问或下载的数据集合"。数据集是一种概念性实体，可以由一个或多个将该数据集序列化以便传输的**分发**来表示。数据集的分发可通过**数据服务**提供。

数据服务通常对本地托管或远程于该服务的数据集提供选择、抽取、组合、处理或转换操作。对数据服务的任何请求的结果，都是数据集或目录的部分或全部的一个表示。数据服务可能与特定数据集绑定，其源数据也可能在请求时或运行时配置。数据分发服务允许选择并下载某个数据集或其子集的一个分发。数据发现服务允许客户端找到合适的数据集。其他类型的数据服务包括数据转换服务（如坐标转换服务、重采样与插值服务），以及各种数据处理服务（包括仿真与建模服务）。注意，DCAT 中的数据服务是提供数据访问的操作集合或 **API**。通常还会提供交互式用户界面以便捷地访问 API 操作，但其描述不在 DCAT 范围之内。特定数据服务端点的细节通常通过符合某种标准服务类型的描述来说明，这是对 DCAT 词汇表本身范围的补充。

数据集和数据服务的描述可纳入**目录**。目录是一种特殊的数据集，其成员条目是数据集和数据服务的描述。其他类型的资源也可以被编目，但 DCAT 的范围目前限于数据集和数据服务。若要将目录的范围扩展到数据集和数据服务之外，建议在 DCAT 档案或其他 DCAT 应用中定义 `dcat:Resource` 的额外子类。若要将服务描述的范围扩展到数据分发服务之外，建议在 DCAT 档案或其他 DCAT 应用中定义 `dcat:DataService` 的额外子类。

（注）

DCAT 1 \[VOCAB-DCAT-1\] 的范围仅限于数据集目录。修订版 \[DCAT-UCR\] 的若干用例涉及作为目录成员的**数据服务**——参见 DCAT-UCR 第 5.16 节"用 DCAT Distribution 描述 Web 服务"和第 5.18 节"对基于服务的数据访问建模"。自 DCAT 2 \[VOCAB-DCAT-2\] 起，DCAT 同时涵盖数据集和数据服务，使二者都能成为符合 DCAT 的目录的组成部分。规范还为目录由其他目录组成做了规定。见议题 #172。

其他类型事物的目录可以遵循 DCAT 模式设计，例如处理设施、仪器、样品与标本、其他人工制品、事件或活动。这些目前不在 DCAT 范围之内，但可以通过 `dcat:Resource` 的进一步子类来定义，这些子类可在 DCAT 档案或其他 DCAT 应用中规定。

**目录记录**描述目录中的一个条目。请注意，`dcat:Resource` 表示数据集或服务本身，而 `dcat:CatalogRecord` 是描述某资源在目录中注册情况的记录。`dcat:CatalogRecord` 的使用被视为可选的。它用于显式地捕获目录条目的溯源（provenance）信息。如无此必要，可以放心地忽略 `dcat:CatalogRecord`。

### 5.2 RDF 相关考量

DCAT 词汇表是一个 OWL2 本体 \[OWL2-OVERVIEW\]，使用 \[RDF-SCHEMA\] 形式化。DCAT 中的每个类和属性都由一个 IRI \[RFC3987\] 指称。本地定义的元素位于命名空间 `http://www.w3.org/ns/dcat#` 中。元素也采纳自若干外部词汇表，特别是 \[FOAF\]、\[DCTERMS\] 和 \[PROV-O\]。

RDF 允许资源拥有全局标识符（IRI）或为空节点（blank node）。空节点可用于指称未以 IRI 显式命名的资源。它们可以出现在三元组的宾语和主语位置 \[RDF11-PRIMER\]。例如，在许多实际的 DCAT 目录中，分发表示为嵌套在相关数据集描述内部的空节点。虽然空节点可以为某些用例提供灵活性，但在关联数据（Linked Data）情境下，空节点限制了协作式标注数据的能力。空节点资源不能成为链接的目标，也无法被来自新来源的新信息所标注。由于关联数据方法的最大优势之一在于"任何人都可以在任何地方对任何事发表言论"，空节点的使用会削弱我们可从 RDF 模型广泛采用中获得的部分优势。即便在单一应用数据集的封闭世界内部，在集成新数据时空节点的使用也会很快成为限制 \[LinkedDataPatterns\]。出于这些原因，建议 DCAT 主要类的实例拥有全局标识符，并且通常不鼓励在以 RDF 编码 DCAT 时使用空节点。

本文档中的所有 RDF 示例均以 Turtle 语法 \[Turtle\] 撰写，其中许多可从 DXWG 代码仓库获取。

（注）

本文档中的每个 RDF 示例旨在演示 DCAT 的特定能力，因此仅展示完整 DCAT 资源中可能出现的全部潜在属性和链接的一个子集。
### 5.3 基本示例

本示例简要概述如何使用 DCAT 来表示一个政府目录及其数据集。标题、标签和关键词同时以英语和西班牙语提供，以演示语言标签的使用。

首先是目录的描述：

[示例 1]

``` nohighlight
ex:catalog
  a dcat:Catalog ;
  dcterms:title "Imaginary Catalog"@en ;
  dcterms:title "Catálogo imaginario"@es ;
  rdfs:label "Imaginary Catalog"@en ;
  rdfs:label "Catálogo imaginario"@es ;
  foaf:homepage <http://dcat.example.org/catalog> ;
  dcterms:publisher ex:transparency-office ;
  dcterms:language <http://id.loc.gov/vocabulary/iso639-1/en>  ;
  dcat:dataset ex:dataset-001 , ex:dataset-002 , ex:dataset-003 ;
  .
```

目录的发布者使用相对 IRI `ex:transparency-office` 表示。可以按示例 2 的方式提供发布者的进一步描述：

[示例 2]

``` nohighlight
ex:transparency-office
  a foaf:Organization ;
  rdfs:label "Transparency Office"@en ;
  rdfs:label "Oficina de Transparencia"@es ;
  .
```

目录通过 `dcat:dataset` 属性列出其每个数据集。在示例 1 中，提及了一个使用相对 IRI `ex:dataset-001` 的示例数据集。下面给出了使用 DCAT 对其的一种可能描述：

[示例 3]

``` nohighlight
ex:dataset-001
  a dcat:Dataset ;
  dcterms:title "Imaginary dataset"@en ;
  dcterms:title "Conjunto de datos imaginario"@es ;
  dcat:keyword "accountability"@en, "transparency"@en, "payments"@en ;
  dcat:keyword "responsabilidad"@es, "transparencia"@es, "pagos"@es ;
  dcterms:creator ex:finance-employee-001 ;
  dcterms:issued "2011-12-05"^^xsd:date ;
  dcterms:modified "2011-12-15"^^xsd:date ;
  dcat:contactPoint <http://dcat.example.org/transparency-office/contact> ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2011-07-01"^^xsd:date ; 
    dcat:endDate   "2011-09-30"^^xsd:date ;
  ];
  dcat:temporalResolution "P1D"^^xsd:duration ;
  dcterms:spatial <http://sws.geonames.org/6695072/> ;
  dcat:spatialResolutionInMeters "30.0"^^xsd:decimal ;
  dcterms:publisher ex:finance-ministry ;
  dcterms:language <http://id.loc.gov/vocabulary/iso639-1/en> ;
  dcterms:accrualPeriodicity <http://purl.org/linked-data/sdmx/2009/code#freq-W>  ;
  dcat:distribution ex:dataset-001-csv ;
  .
```

该数据集展示了五个不同的时间描述符。数据集的发布日期和修订日期分别由 `dcterms:issued` 和 `dcterms:modified` 给出。对于 `dcterms:accrualPeriodicity` 中数据集的更新频率，我们使用 W3C 数据立方体词汇表 \[VOCAB-DATA-CUBE\] 工作中开发的"面向内容的指南"中的一个实例。时间覆盖范围或跨度由 `dcterms:temporal` 给出，其中定义了一个 `dcterms:PeriodOfTime`，作为由 `dcat:startDate` 和 `dcat:endDate` 指示的闭区间。描述数据集内条目最小间隔的时间分辨率由 `dcat:temporalResolution` 使用标准数据类型 `xsd:duration` 给出。

此外，空间覆盖范围或跨度由 `dcterms:spatial` 使用来自 Geonames 的一个 IRI 给出。描述数据集内条目最小空间间隔的空间分辨率由 `dcat:spatialResolutionInMeters` 使用标准数据类型 `xsd:decimal` 给出。

其中提供了一个联系点，可发送关于数据集的意见和反馈。关于联系点的更多细节（如电子邮件地址或电话号码），可以使用 vCard \[VCARD-RDF\] 提供。

数据集 `ex:dataset-001-csv` 的一种表示形式可作为 5kB 的 CSV 文件下载。它被表示为类型为 `dcat:Distribution` 的 RDF 资源。

[示例 4]

``` nohighlight
ex:dataset-001-csv
  a dcat:Distribution ;
  dcat:downloadURL <http://dcat.example.org/files/001.csv> ;
  dcterms:title "CSV distribution of imaginary dataset 001"@en ;
  dcterms:title "distribución en CSV del conjunto de datos imaginario 001"@es ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  dcat:byteSize "5120"^^xsd:nonNegativeInteger ;
  .
```

### 5.4 按主题对数据集分类

该目录依据一组领域（domain）对其数据集分类，这些领域由相对 IRI `ex:themes` 表示。可以使用 SKOS \[SKOS-REFERENCE\] 来描述所用的领域：

[示例 5]

``` nohighlight
ex:catalog dcat:themeTaxonomy ex:themes .

ex:themes
  a skos:ConceptScheme ;
  skos:prefLabel "A set of domains to classify documents"@en ;
  .

ex:dataset-001 dcat:theme ex:accountability .
```

注意该数据集被归入由相对 IRI `ex:accountability` 表示的领域之下。建议将该概念定义为用于描述目录领域的 IRI `ex:themes` 所标识的概念方案的一部分。一个 SKOS 描述示例：

[示例 6]

``` nohighlight
ex:accountability
  a skos:Concept ;
  skos:inScheme ex:themes ;
  skos:prefLabel "Accountability"@en ;
  .
```

### 5.5 对数据集类型分类

数据集的类型或体裁可使用 `dcterms:type` 属性来指明。建议该属性的取值来自治理良好且被广泛认可的资源类型集合，例如 DCMI 类型词汇表 \[DCTERMS\]、MARC 题材/术语方案（MARC Genre/Terms Scheme）、\[ISO-19115-1\] 的 `MD_Scope codes`、DataCite 资源类型 \[DataCite\]，或 Re3data 的 PARSE.Insight 内容类型 \[RE3DATA-SCHEMA\]。

在以下示例中，一个（虚拟的）数据集分别使用来自不同词汇表的取值进行分类。

[示例 7]

``` nohighlight
ex:dataset-001
  rdf:type  dcat:Dataset ;
  dcterms:type  <http://purl.org/dc/dcmitype/Dataset> ;
  .

ex:dataset-001
  rdf:type  dcat:Dataset ;
  dcterms:type  <http://id.loc.gov/vocabulary/marcgt/dtb> ;
  .
```

单个描述中也可以同时存在多个分类。

[示例 8]

``` nohighlight
ex:dataset-001
  rdf:type  dcat:Dataset ;
  dcterms:type  <http://purl.org/dc/dcmitype/Dataset> ;
  dcterms:type  <http://id.loc.gov/vocabulary/marcgt/dtb> ;
  dcterms:type  <urn:example:datacite/resourceType/Dataset> ;
  dcterms:type  <urn:example:re3data/contentType/database> ;
.

<urn:example:datacite/resourceType/Dataset>
  rdfs:label "Dataset"@en ;
  dcterms:source [ rdfs:label "DataCite resource types"@en ] ;
  .

<urn:example:re3data/contentType/database>
  rdfs:label "Database"@en ;
  dcterms:source [ rdfs:label "Re3data content types"@en ] ;
  .
```

### 5.6 描述目录记录元数据

如果目录发布者决定保留描述其记录（即包含描述各数据集元数据的那些记录）的元数据，可以使用 `dcat:CatalogRecord`。例如，`ex:dataset-001` 于 2011-12-05 发布，而它在 Imaginary Catalog 中的描述则于 2011-12-11 添加。这可以按示例 9 用 DCAT 表示：

[示例 9]

``` nohighlight
ex:catalog dcat:record ex:record-001  .

ex:record-001
  a dcat:CatalogRecord ;
  foaf:primaryTopic ex:dataset-001 ;
  dcterms:issued "2011-12-11"^^xsd:date ;
  .
```

### 5.7 仅可通过某 Web 页面获取的数据集

`ex:dataset-002` 以 CSV 文件形式提供。但 `ex:dataset-002` 只能通过某个 Web 页面获取，用户需要点击若干链接、提供某些信息并勾选若干复选框后才能访问数据。

[示例 10]

``` nohighlight
ex:dataset-002
  a dcat:Dataset ;
  dcat:landingPage <http://dcat.example.org/dataset-002.html> ;
  dcat:distribution ex:dataset-002-csv ;
  .
ex:dataset-002-csv
  a dcat:Distribution ;
  dcat:accessURL <http://dcat.example.org/dataset-002.html> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  .
```

注意 `dcat:landingPage` 的使用以及 `dcat:Distribution` 实例的定义。

### 5.8 既可下载又可通过某 Web 页面获取的数据集

另一方面，`ex:dataset-003` 既可通过某个着陆页获取，也可以从已知的 URL 下载。

[示例 11]

``` nohighlight
ex:dataset-003
  a dcat:Dataset ;
  dcat:landingPage <http://dcat.example.org/dataset-003.html> ;
  dcat:distribution ex:dataset-003-csv ;
  .
ex:dataset-003-csv
  a dcat:Distribution ;
  dcat:downloadURL <http://dcat.example.org/dataset-003.csv> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  .
```

注意我们对可下载的分发使用了 `dcat:downloadURL`，而通过着陆页可访问的另一个分发不必定义为单独的 `dcat:Distribution` 实例。

### 5.9 通过服务获取的数据集

`ex:dataset-004` 以不同的表示形式从不同服务分发。每个 `dcat:Distribution` 的 `dcat:accessURL` 与相应服务的 `dcat:endpointURL` 相对应。每个服务通过 `dcterms:type` 刻画其总体类型（此处使用 INSPIRE 空间数据服务类型词汇表中的取值），通过 `dcterms:conformsTo` 指明其具体 API 定义，并使用 `dcat:endpointDescription` 链接对各个端点参数与选项的详细描述。

[示例 12]

``` nohighlight
ex:dataset-004
  rdf:type dcat:Dataset ;
  dcat:distribution ex:dataset-004-csv ;
  dcat:distribution ex:dataset-004-png ;
  .

ex:dataset-004-csv
  rdf:type dcat:Distribution ;
  dcat:accessService ex:table-service-005 ;
  dcat:accessURL <http://dcat.example.org/api/table-005> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  .

ex:dataset-004-png
  rdf:type dcat:Distribution ;
  dcat:accessService ex:figure-service-006 ;
  dcat:accessURL <http://dcat.example.org/api/figure-006> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/image/png> ;
  .

ex:figure-service-006
  rdf:type dcat:DataService ;
  dcterms:conformsTo <http://dcat.example.org/apidef/figure/v1.0> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/view> ;
  dcat:endpointDescription <http://dcat.example.org/api/figure-006/params> ;
  dcat:endpointURL <http://dcat.example.org/api/figure-006> ;
  dcat:servesDataset ex:dataset-004 ;
  .

ex:table-service-005
  rdf:type dcat:DataService ;
  dcterms:conformsTo <http://dcat.example.org/apidef/table/v2.2> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/download> ;
  dcat:endpointDescription <http://dcat.example.org/api/table-005/capability> ;
  dcat:endpointURL <http://dcat.example.org/api/table-005> ;
  dcat:servesDataset ex:dataset-003, ex:dataset-004 ;
  .
```
## 6. 词汇表规范

### 6.1 RDF 表示

（编辑注）

一旦 DCAT 3 成为推荐标准（REC），新的 RDF 序列化将尽快在官方 URI 上提供。在此之前，DCAT 3 的 RDF 可从 DXWG GitHub 仓库获取：dcat3.ttl、dcat3.rdf 和 dcat3.jsonld。

（修订后的）DCAT 词汇表可 以 RDF 形式获取。主要工件 `dcat.ttl` 是 DCAT 核心词汇表的一个序列化。与之并列的还有一组提供补充信息的其他 RDF 文件，包括：

1.  文件 dcat-external.ttl、dcat-external.rdf 和 dcat-external.jsonld，包含 DCAT 为其提供了补充文档或使用说明的外部定义术语。

2.  文件 dcat2.ttl、dcat2.rdf 和 dcat2.jsonld，对应 DCAT 的第 2 版 \[VOCAB-DCAT-2\]。

3.  文件 dcat2014.ttl 和 dcat2014.rdf，对应 DCAT 的 2014 版本 \[VOCAB-DCAT-1\]。

（注）

在可能的情况下，DCAT 定义的属性没有规定域（domain），以便属性保持开放，可用于任何类型的资源。其意图是使这些属性可以在任何使其有意义的合适情境中被复用。

### 6.2 来自其他词汇表的元素

DCAT 需要使用来自若干其他词汇表的元素。此外，DCAT 可以按照 RDFS \[RDF-SCHEMA\] 和 OWL2 \[OWL2-OVERVIEW\] 的常规规则与模式，用外部词汇表的额外元素加以扩充。

#### 6.2.1 互补词汇表

来自若干互补词汇表的元素*可以*与 DCAT 联合使用，以提供更细致的信息。例如：VoID 词汇表 \[VOID\] 的属性允许在 DCAT 所描述的数据集为 RDF 格式时，描述关于该数据集的各种统计信息；溯源本体 \[PROV-O\] 的属性可用于提供关于生成某数据集或服务的工作流及相关活动和代理的更多信息；组织本体 \[VOCAB-ORG\] 的类和属性可用于说明责任代理的更多细节。

#### 6.2.2 元素定义

此处提供的 DCAT 命名空间之外术语的定义（包括域和值域）仅为方便起见，*不得*被视为规范性内容。这些术语的权威定义位于相应的规范中，即 \[DC11\]、\[DCTERMS\]、\[FOAF\]、\[PROV-O\]、\[RDF-SCHEMA\]、\[SKOS-REFERENCE\]、\[XMLSCHEMA11-2\] 和 \[VCARD-RDF\]。

### 6.3 类：Catalog（目录）

（注）

在 DCAT 1 中，`dcat:Catalog` 的范围是数据集目录 \[VOCAB-DCAT-1\]。自 DCAT 2 \[VOCAB-DCAT-2\] 起，这一范围被泛化，所有编目资源共有的属性被关联到一个超类 `dcat:Resource`。

此外，DCAT 中新增了数据服务的显式类，使数据服务能够成为目录的组成部分。

最后，`dcat:Catalog` 被设为 `dcat:Dataset` 的子类，并且规范也支持目录由其他目录组成。

见议题 #116 和议题 #172。

下列属性是本类特有的：

-   catalog record（目录记录）
-   resource（资源）
-   dataset（数据集）
-   service（服务）
-   catalog（目录）
-   homepage（主页）
-   themes（主题）

超类 `dcat:Dataset` 的下列属性同样可供使用：

-   distribution（分发）
-   frequency（频率）
-   spatial/geographic coverage（空间/地理覆盖范围）
-   spatial resolution（空间分辨率）
-   temporal coverage（时间覆盖范围）
-   temporal resolution（时间分辨率）
-   was generated by（生成活动）

超类 `dcat:Resource` 的下列属性同样可供使用：

-   access rights（访问权限）
-   conforms to（遵循）
-   contact point（联系点）
-   creator（创建者）
-   description（描述）
-   has policy（具有政策）
-   identifier（标识符）
-   is referenced by（被引用）
-   keyword/tag（关键词/标签）
-   landing page（着陆页）
-   license（许可）
-   language（语言）
-   relation（关系）
-   rights（权利）
-   qualified relation（限定关系）
-   publisher（发布者）
-   release date（发布日期）
-   theme/category（主题/类目）
-   title（标题）
-   type/genre（类型/体裁）
-   update/modification date（更新/修改日期）
-   qualified attribution（限定署名）
-   has current version（具有当前版本）
-   has version（具有版本）
-   previous version（前一版本）
-   replaces（取代）
-   status（状态）
-   version（版本）
-   version notes（版本说明）
-   first（首成员）
-   last（末成员）
-   previous（前一成员）

|               |                                                                                          |
|---------------|------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:Catalog`                                     |
| **定义：**   | 关于资源的、经过管理维护的元数据集合。                                        |
| **子类于：** | `dcat:Dataset`                                                         |
| **使用说明：**   | 基于 Web 的数据目录通常表示为该类的单个实例。    |
| **使用说明：**   | 在数据目录情境中，数据集和数据服务是资源的典型例子。   |
| **另见：**     | 6.5 类：Catalog Record（目录记录），6.6 类：Dataset（数据集） |

#### 6.3.1 属性：homepage（主页）

|               |                                                                                                                                                                                                                                                                                                                                    |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `foaf:homepage`                                                                                                                                                                                                                                                                              |
| **定义：**   | 目录的主页（通常以 HTML 提供的公开 Web 文档）。                                                                                                                                                                                                                                                       |
| **值域：**        | `foaf:Document`                                                                                                                                                                                                                                                                              |
| **使用说明：**   | `foaf:homepage` 是一个逆函数属性（IFP），这意味着它*必须*唯一并精确标识该资源的 Web 页面。该属性指明规范的 Web 页面，在关于该资源的 Web 页面不止一个的情况下可能有所帮助。 |

#### 6.3.2 属性：themes（主题）

|               |                                                                                                                                                                                                                                                                                                                                                              |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:themeTaxonomy`                                                                                                                                                                                                                                                                                             |
| **定义：**   | 用于对目录中记载的资源（如数据集和服务）进行分类的知识组织系统（KOS）。                                                                                                                                                                                                                                |
| **域：**       | `dcat:Catalog`                                                                                                                                                                                                                                                                                                                             |
| **值域：**        | `rdfs:Resource`                                                                                                                                                                                                                                                                                            |
| **使用说明：**   | 建议该分类体系组织为 `skos:ConceptScheme`、`skos:Collection`、`owl:Ontology` 或类似形式，从而允许每个成员由一个 IRI 指称并作为关联数据发布。 |

#### 6.3.3 属性：resource（资源）

（注）

该属性是在 DCAT 3 中在此情境下新增的。

|                  |                                                                                                                                                                                        |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:resource`                                                                                                                                 |
| **定义：**      | 目录中列出的一项资源。                                                                                                                                              |
| **子属性于：** | `dcterms:hasPart`                                                                                                                                  |
| **域：**          | `dcat:Catalog`                                                                                                                                                       |
| **值域：**           | `dcat:Resource`                                                                                                                                                     |
| **使用说明：**      | 这是目录成员关系的最一般谓语。若有更具体的子属性可用，建议使用之。                                                     |
| **另见：**        | `dcat:resource` 的子属性，特别是 `dcat:dataset`、`dcat:catalog`、`dcat:service`。 |

#### 6.3.4 属性：dataset（数据集）

|                  |                                                      |
|------------------|------------------------------------------------------|
| **RDF 属性：**    | `dcat:dataset` |
| **定义：**      | 目录中列出的一个数据集。             |
| **子属性于：** | `dcat:resource`        |
| **域：**          | `dcat:Catalog`                     |
| **值域：**           | `dcat:Dataset`                     |

#### 6.3.5 属性：service（服务）

（注）

该属性是在 DCAT 2 中新增的。

|                  |                                                      |
|------------------|------------------------------------------------------|
| **RDF 属性：**    | `dcat:service` |
| **定义：**      | 目录中列出的一个服务。             |
| **子属性于：** | `dcat:resource`        |
| **域：**          | `dcat:Catalog`                     |
| **值域：**           | `dcat:DataService`            |

#### 6.3.6 属性：catalog（目录）

（注）

该属性是在 DCAT 2 中新增的。

|                  |                                                      |
|------------------|------------------------------------------------------|
| **RDF 属性：**    | `dcat:catalog` |
| **定义：**      | 目录中列出的一个目录。             |
| **子属性于：** | `dcat:resource`        |
| **域：**          | `dcat:Catalog`                     |
| **值域：**           | `dcat:Catalog`                     |

#### 6.3.7 属性：catalog record（目录记录）

|               |                                                                                                                          |
|---------------|--------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:record`                                                                       |
| **定义：**   | 描述目录所含单项资源（如数据集、数据服务）注册情况的记录。 |
| **域：**       | `dcat:Catalog`                                                                                         |
| **值域：**        | `dcat:CatalogRecord`                                                                            |
### 6.4 类：Cataloged Resource（编目资源）

（注）

该类是在 DCAT 2 中新增的。

下列属性是本类特有的：

-   access rights（访问权限）
-   conforms to（遵循）
-   contact point（联系点）
-   creator（创建者）
-   description（描述）
-   has part（具有部分）
-   has policy（具有政策）
-   identifier（标识符）
-   is referenced by（被引用）
-   keyword/tag（关键词/标签）
-   landing page（着陆页）
-   license（许可）
-   language（语言）
-   relation（关系）
-   rights（权利）
-   qualified relation（限定关系）
-   publisher（发布者）
-   release date（发布日期）
-   theme/category（主题/类目）
-   title（标题）
-   type/genre（类型/体裁）
-   update/modification date（更新/修改日期）
-   qualified attribution（限定署名）
-   has current version（具有当前版本）
-   has version（具有版本）
-   previous version（前一版本）
-   replaces（取代）
-   status（状态）
-   version（版本）
-   version notes（版本说明）
-   first（首成员）
-   last（末成员）
-   previous（前一成员）

|               |                                                                                          |
|---------------|------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:Resource`                                     |
| **定义：**   | 由单一代理发布或管理的资源。                                        |
| **使用说明：**   | 所有编目资源的类，是 `dcat:Dataset`、`dcat:DataService`、`dcat:Catalog` 及 `dcat:Catalog` 中任何其他成员的超类。该类承载所有编目资源（包括数据集和数据服务）共有的属性。该类的实例*应当*纳入目录中。在描述一个既非 `dcat:Dataset` 也非 `dcat:DataService` 的资源时，建议创建合适的 `dcat:Resource` 子类，或使用 `dcat:Resource` 并以 `dcterms:type` 属性指明具体类型。 |
| **使用说明：**   | `dcat:Resource` 是一个扩展点，支持定义任何类型的目录。可在 DCAT 档案或其他 DCAT 应用中为其他类型资源的目录定义额外的子类。 |
| **另见：**     | 6.5 类：Catalog Record（目录记录） |

#### 6.4.1 属性：access rights（访问权限）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                     |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:accessRights`                                                                                     |
| **定义：**   | 关于谁可以访问该资源的信息，或对其安全状态的指示。                                                              |
| **值域：**        | `dcterms:RightsStatement`                                                                               |
| **使用说明：**   | 可以为资源提供关于许可和权利的信息。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.4.20 属性：rights（权利）                                                                                                |

#### 6.4.2 属性：conforms to（遵循）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                      |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:conformsTo`                                                                                                                                          |
| **定义：**   | 被描述资源所遵循的一项既定标准。                                                                                                                                    |
| **值域：**        | `dcterms:Standard`（"用于比较的依据；用于评估其他事物的参照点。" \[DCTERMS\]） |
| **使用说明：**   | 该属性*应当*用于指明编目资源内容所遵循的模型、模式、本体、视图或档案。                                                             |

关于该属性的使用指引，见 14.2.1"对某标准的一致性"。

（注）

`dcterms:Standard` 在 \[DCTERMS\] 中定义为"用于比较的依据；用于评估其他事物的参照点"。目标资源并不限于 ISO 和 W3C 等机构发布的正式标准。在本情境下，它可以是规定了编目资源内容一个或多个方面的任何资源，例如模式、语义、语法、使用指引、文件格式或特定序列化。一致性的含义由目标标准中的条款确定。

#### 6.4.3 属性：contact point（联系点）

（注）

在 DCAT 1 \[VOCAB-DCAT-1\] 中，`dcat:contactPoint` 的域是 `dcat:Dataset`，这限制了该属性在其他情境中的使用。DCAT 2 放宽了该域。见议题 #95。

|               |                                                                                                                                                                                  |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:contactPoint`                                                                                                                   |
| **定义：**   | 编目资源的相关联系信息。建议使用 vCard \[VCARD-RDF\]。 |
| **值域：**        | `vcard:Kind`                                                                                                                         |

#### 6.4.4 属性：creator（创建者）

（注）

该属性是在 DCAT 2 中新增的，专门用于满足数据引用需求。

|               |                                                                                                                |
|---------------|----------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:creator`                                                                 |
| **定义：**   | 负责产出该资源的实体。                                                                 |
| **值域：**        | `foaf:Agent`                                                                |
| **使用说明：**   | 建议以 `foaf:Agent` 类型的资源作为该属性的取值。 |
| **另见：**     | 6.12 类：Organization/Person（组织/个人）                                                                                 |

（注）

该属性被添加到 `dcat:Resource` 类（作为 `dcat:Dataset` 的超类）。更多细节见第 13 节"数据引用"。

\[PROV-O\] 的限定署名（qualified-attribution）模式的使用在 15.1"数据集与代理之间的关系"中描述。`dcterms:creator` 对应于角色为"creator"（创建者）的一般署名。

#### 6.4.5 属性：description（描述）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:description`   |
| **定义：**   | 对该资源的自由文本描述。                            |
| **值域：**        | `rdfs:Literal` |

#### 6.4.6 属性：title（标题）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:title`              |
| **定义：**   | 赋予该资源的名称。                                   |
| **值域：**        | `rdfs:Literal` |

#### 6.4.7 属性：release date（发布日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:issued`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **定义：**   | 该资源正式发布（如出版）的日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **使用说明：**   | 该属性*应当*使用已知的最早发布日期来设置。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **另见：**     | 6.5.3 属性：listing date（编目日期）和 6.8.3 属性：release date（发布日期）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |

#### 6.4.8 属性：update/modification date（更新/修改日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:modified`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **定义：**   | 该资源被更改、更新或修改的最近日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **使用说明：**   | 该属性的值指示的是实际资源的变更，而非目录记录的变更。值缺失*可以*表示该资源在初次发布后从未更改，或最后修改日期未知，或该资源处于持续更新之中。                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **另见：**     | 6.6.2 属性：frequency（频率）、6.5.4 属性：update/modification date（更新/修改日期）和 6.8.4 属性：update/modification date（更新/修改日期）                                                                                                                                                                                                                                                                                                                                                                                               |

#### 6.4.9 属性：language（语言）

|               |                                                                                                                                    |
|---------------|------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:language`                                                                 |
| **定义：**   | 该资源的一种语言。指编目资源（即数据集或服务）的文本元数据（即标题、描述等）所使用的自然语言，或数据集分发的文本取值所使用的语言。                                                                  |
| **值域：**        | `dcterms:LinguisticSystem`。*应当*使用美国国会图书馆定义的资源（ISO 639-1、ISO 639-2）。若某语言定义了 ISO 639-1（双字母）代码，则*应当*使用其对应 IRI；若未定义 ISO 639-1 代码，则*应当*使用 ISO 639-2（三字母）代码对应的 IRI。 |
| **使用说明：**   | 若资源以多种语言提供，请重复使用该属性。 |
| **使用说明：**   | 为目录成员（即数据集或服务）提供的取值与为目录提供的取值冲突时，前者覆盖后者。 |
| **使用说明：**   | 若数据集的表示形式按语言分别提供，请为每种语言定义一个 `dcat:Distribution` 实例，并使用 `dcterms:language` 描述各分发的具体语言（即该数据集将有多个 `dcterms:language` 取值，而每个分发只有一个 `dcterms:language` 属性取值）。对于多语言分发，各分发将有多个 `dcterms:language` 取值。 |

（注）

关联数据规范中自然语言标识的需求在不断演进。许多应用为此使用 \[BCP47\] 语言标签。ISO 639 还在 ISO 639-3 中提供了额外的代码，某些用途可能需要它们。

#### 6.4.10 属性：publisher（发布者）

（注）

\[PROV-O\] 限定署名模式的使用在 15.1"数据集与代理之间的关系"中描述。`dcterms:publisher` 对应于角色为"publisher"（发布者）的一般署名。

|               |                                                                                                                |
|---------------|----------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:publisher`                                                      |
| **定义：**   | 负责使该资源可用的实体。                                                      |
| **使用说明：**   | 建议以 `foaf:Agent` 类型的资源作为该属性的取值。 |
| **另见：**     | 6.12 类：Organization/Person（组织/个人）                                                                                  |

#### 6.4.11 属性：identifier（标识符）

|               |                                                                                                                                    |
|---------------|------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:identifier`                                                                        |
| **定义：**   | 被描述或编目资源的唯一标识符。                                                                  |
| **值域：**        | `rdfs:Literal`                                                                    |
| **使用说明：**   | 该标识符可以用作资源 IRI 的一部分，但将其显式表示仍然有用。             |
| **使用说明：**   | 标识符是分配给资源的文本字符串，用于在特定情境中提供无歧义的引用。 |

#### 6.4.12 属性：theme/category（主题/类目）

（注）

在 DCAT 1 \[VOCAB-DCAT-1\] 中，`dcat:theme` 的域是 `dcat:Dataset`，这限制了该属性在其他情境中的使用。DCAT 2 放宽了该域。见议题 #123。

DCAT 3 对 `dcat:theme` 属性的使用保持与 DCAT 2 相同的预期。DCAT 3 将 `dcat:theme` 定义为 OWL 对象属性并去掉了其值域，使该属性的形式化与预期用法更加一致。特别是，这一变更旨在避免将每个用作 `dcat:theme` 宾语的实体自动推理为 `skos:Concept`。见议题 #1364。

|                  |                                                                                                                                                                                                                                                                                                                                                                                |
|------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:theme`                                                                                                                                                                                                                                                                                                                               |
| **类型：**            | `owl:ObjectProperty`                                                                                                                                                                                                                                                                                                          |
| **定义：**      | 该资源的一个主要类目。一个资源可以有多个主题。                                                                                                                                                                                                                                                                                                          |
| **子属性于：** | `dcterms:subject`                                                                                                                                                                                                                                                                                                                          |
| **使用说明：**      | 用于对资源分类的主题集合组织为 `skos:ConceptScheme`、`skos:Collection`、`owl:Ontology` 或类似形式，描述目录中所有类目及其关系。 |
| **另见：**        | 6.3.2 属性：themes（主题）                                                                                                                                                                                                                                                                                                                             |

#### 6.4.13 属性：type/genre（类型/体裁）

（注）

该属性是在 DCAT 2 中新增的。见议题 #64。

|                  |                                                                                                                                    |
|------------------|------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcterms:type` |
| **定义：**      | 该资源的性质或体裁。                                                                                                               |
| **子属性于：** | `dc:type`                                                                                                                          |
| **值域：**           | `rdfs:Class`                                                                                                                       |
| **使用说明：**      | 取值*应当*来自治理良好且被广泛认可的受控词汇表，例如：DCMI 类型词汇表 \[DCTERMS\]；\[ISO-19115-1\] 范围代码；DataCite 资源类型 \[DataCite\]；re3data.org 采用的 PARSE.Insight 内容类型 \[RE3DATA-SCHEMA\]（见第 15 项 contentType）；MARC 智力资源类型。其中一些受控词汇表的成员并不严格适用于数据集或数据服务（如 DCMI 类型 Event、PhysicalObject；\[ISO-19115-1\] 的 CollectionHardware、CollectionSession、Initiative、Sample、Repository），但可以在 DCAT 档案或应用所定义的其他类型目录的情境中使用。 |
| **使用说明：**      | 要描述资源的文件格式、物理载体或尺寸，请使用 `dcterms:format` 元素。 |

#### 6.4.14 属性：relation（关系）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:relation`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **定义：**   | 与编目资源关系未指明的一项资源。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **使用说明：**   | 当编目资源与相关资源之间关系的性质未知时，*应当*使用 `dcterms:relation`。若链接关系的性质已知，则*应当*使用更具体的子属性。属性 `dcat:distribution` *应当*用于从 `dcat:Dataset` 链接到该数据集的一种表示形式（描述为 `dcat:Distribution`）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **另见：**     | `dcterms:relation` 的子属性，特别是 `dcat:distribution`、`dcterms:hasPart`（及其子属性 `dcat:resource`、`dcat:catalog`、`dcat:dataset`、`dcat:service`）、`dcterms:isPartOf`、`dcterms:conformsTo`、`dcterms:isFormatOf`、`dcterms:hasFormat`、`dcterms:isVersionOf`、`dcterms:hasVersion`（及其子属性 `dcat:hasVersion`）、`dcterms:replaces`、`dcterms:isReplacedBy`、`dcterms:references`、`dcterms:isReferencedBy`、`dcterms:requires`、`dcterms:isRequiredBy` |

许多既有的和遗留的目录并不区分数据集的组件、表示形式、文档、模式以及其他被归入数据集名下的资源。`dcterms:relation` 是若干表达更精确关系的更具体属性的超属性，因此使用 `dcterms:relation` 与随后以更具体语义重新分类并不矛盾，尽管在可能的情况下，*应当*使用更专门的子属性将数据集链接到组件和补充资源。

#### 6.4.15 属性：qualified relation（限定关系）

（注）

该属性是在 DCAT 2 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
|------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:qualifiedRelation`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **定义：**      | 指向与另一资源关系描述的链接                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **子属性于：** | `prov:qualifiedInfluence`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **域：**          | `dcat:Resource`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **值域：**           | `dcat:Relationship`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **使用说明：**      | 用于链接到另一资源，其间关系的性质已知但不匹配任何标准 \[DCTERMS\] 属性（`dcterms:hasPart`、`dcterms:isPartOf`、`dcterms:conformsTo`、`dcterms:isFormatOf`、`dcterms:hasFormat`、`dcterms:isVersionOf`、`dcterms:hasVersion`、`dcterms:replaces`、`dcterms:isReplacedBy`、`dcterms:references`、`dcterms:isReferencedBy`、`dcterms:requires`、`dcterms:isRequiredBy`）或 \[PROV-O\] 属性（`prov:wasDerivedFrom`、`prov:wasInfluencedBy`、`prov:wasQuotedFrom`、`prov:wasRevisionOf`、`prov:hadPrimarySource`、`prov:alternateOf`、`prov:specializationOf`）。 |

该 DCAT 属性遵循第 15 节"限定关系"所述的通用限定关系模式。

（注）

由于该属性是 `prov:qualifiedInfluence` 的子属性，在某个体上使用该属性将蕴涵上下文资源是 `prov:Entity` 类的成员 \[PROV-O\]。

#### 6.4.16 属性：keyword/tag（关键词/标签）

（注）

在 DCAT 1 \[VOCAB-DCAT-1\] 中，`dcat:keyword` 的域是 `dcat:Dataset`，这限制了该属性在其他情境中的使用。DCAT 2 放宽了该域——见议题 #121。

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcat:keyword`            |
| **定义：**   | 描述该资源的一个关键词或标签。                       |
| **值域：**        | `rdfs:Literal` |

#### 6.4.17 属性：landing page（着陆页）

（注）

在 DCAT 1 \[VOCAB-DCAT-1\] 中，`dcat:landingPage` 的域是 `dcat:Dataset`，这限制了该属性在其他情境中的使用。DCAT 2 放宽了该域——见议题 #122。

|                  |                                                                                                                                                                                                                                                                                       |
|------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:landingPage`                                                                                                                                                                                                                          |
| **定义：**      | 可在 Web 浏览器中导航以访问目录、数据集、其分发和/或附加信息的 Web 页面。                                                                                                                                       |
| **子属性于：** | `foaf:page`                                                                                                                                                                                                                                         |
| **值域：**           | `foaf:Document`                                                                                                                                                                                                                                 |
| **使用说明：**      | 若分发只能通过着陆页访问（即不知道直接下载 URL），则着陆页链接*应当*在某个分发上复制为 `dcat:accessURL`。（见 5.7"仅可通过某 Web 页面获取的数据集"） |

#### 6.4.18 属性：qualified attribution（限定署名）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
|------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `prov:qualifiedAttribution`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **定义：**      | 指向对该资源负有某种形式责任的代理的链接                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **子属性于：** | `prov:qualifiedInfluence`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **域：**          | `prov:Entity`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **值域：**           | `prov:Attribution`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **使用说明：**      | 用于链接到一个代理，其间关系的性质已知但不匹配任何标准 \[DCTERMS\] 属性（`dcterms:creator`、`dcterms:publisher`）。请在 `prov:Attribution` 上使用 `dcat:hadRole` 来刻画该代理相对于该资源的责任。使用示例见 15.1"数据集与代理之间的关系"。 |

该 DCAT 属性遵循第 15 节"限定关系"所述的通用限定关系模式。

（注）

在某个体上使用该属性将蕴涵上下文资源是 `prov:Entity` 类的成员 \[PROV-O\]。

#### 6.4.19 属性：license（许可）

|               |                                                                                                                                                     |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:license`                                                                                               |
| **定义：**   | 使该资源得以提供的法律文件。                                                                                        |
| **值域：**        | `dcterms:LicenseDocument`                                                                               |
| **使用说明：**   | 可以为资源提供关于许可和权利的信息。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.4.20 属性：rights（权利），6.8.5 属性：license（许可）                                     |

#### 6.4.20 属性：rights（权利）

|               |                                                                                                                                                                                                      |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:rights`                                                                                                                                                  |
| **定义：**   | 涉及所有未由 `dcterms:license` 或 `dcterms:accessRights` 处理的权利的声明，例如版权声明。 |
| **值域：**        | `dcterms:RightsStatement`                                                                                                                                |
| **使用说明：**   | 可以为资源提供关于许可和权利的信息。另见第 9 节"许可与权利声明"中的指引。                                                  |
| **另见：**     | 6.4.19 属性：license（许可），6.8.7 属性：rights（权利），6.4.1 属性：access rights（访问权限）                   |

#### 6.4.21 属性：has part（具有部分）

（注）

该属性是在 DCAT 3 中在此情境下新增的。

|               |                                                                                               |
|---------------|-----------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:hasPart`                                         |
| **定义：**   | 以物理或逻辑方式包含在被描述资源之中的相关资源。 |
#### 6.4.22 属性：has policy（具有政策）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                  |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `odrl:hasPolicy`                                                                                                                             |
| **定义：**   | 表达与该资源相关权利的、符合 ODRL 的政策。                                                                                                                    |
| **值域：**        | `odrl:Policy`                                                                                                                                   |
| **使用说明：**   | 可以为资源提供以 ODRL 词汇表 \[ODRL-VOCAB\] 表达、符合 ODRL 信息模型 \[ODRL-MODEL\] 的权利信息。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.4.19 属性：license（许可），6.4.1 属性：access rights（访问权限），6.4.20 属性：rights（权利）                  |

#### 6.4.23 属性：is referenced by（被引用）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                    |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:isReferencedBy`                                                                                                                                |
| **定义：**   | 一项相关资源（如出版物），它引用、援引或以其他方式指向该编目资源。                                                                                                                                                                                                                                                                                  |
| **使用说明：**   | 关于数据引用的用例，当编目资源是数据集时，`dcterms:isReferencedBy` 属性可用于将该数据集与引用或指向它的资源（如学术出版物）关联。可以使用多个 `dcterms:isReferencedBy` 属性表示该数据集被多篇出版物或其他资源引用。 |
| **使用说明：**   | 该属性用于将一项资源与所讨论的（类型为 `dcat:Resource` 的）资源关联。对于该属性未涵盖的与资源的其他关系，可使用更一般的属性 `dcat:qualifiedRelation`。另见第 15 节"限定关系"。                                                             |

关于该属性的使用示例，见 C.3"关联数据集与出版物"。

#### 6.4.24 属性：previous version（前一版本）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                  |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:previousVersion`                                                                                                          |
| **定义：**      | 在某谱系 \[PAV\] 中该资源的前一版本。                                                                                                           |
| **等价属性：** | `pav:previousVersion`                                                                                                                          |
| **子属性于：** | `prov:wasRevisionOf`                                                                                                                          |
| **使用说明：**      | 该属性旨在指定一个版本链，由资源的若干快照组成。该属性所用的版本概念限于作为资源生命周期一部分的修订所产生的版本。此处的典型用例之一是表示某数据集随时间发布的一系列版本的历史。 |
| **另见：**        | 6.4.26 属性：current version（当前版本），6.4.25 属性：has version（具有版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.30 属性：status（状态），6.4.28 属性：version（版本），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.1.1"版本链与版本层次"。

#### 6.4.25 属性：has version（具有版本）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                  |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:hasVersion`                                                                                                              |
| **定义：**      | 该资源具有一个更具体的、带版本号的资源 \[PAV\]。                                                                                               |
| **等价属性：** | `pav:hasVersion`                                                                                                                              |
| **子属性于：** | `dcterms:hasVersion`、`prov:generalizationOf`                                                                                                  |
| **使用说明：**      | 该属性用于将一个非版本化或抽象资源关联到若干带版本号的资源（如快照）\[PAV\]。该属性所用的版本概念限于作为资源生命周期一部分的修订所产生的版本。因此其语义比其超属性 `dcterms:hasVersion` 更具体——后者使用更宽泛的版本概念，包括版本（editions）和改编。 |
| **另见：**        | 6.4.26 属性：current version（当前版本），6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.30 属性：status（状态），6.4.28 属性：version（版本），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.1.1"版本链与版本层次"。

#### 6.4.26 属性：current version（当前版本）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                  |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:hasCurrentVersion`                                                                                                          |
| **定义：**      | 该资源具有一个内容等价且更具体的、带版本号的资源 \[PAV\]。                                                                                       |
| **等价属性：** | `pav:hasCurrentVersion`                                                                                                                        |
| **子属性于：** | `pav:hasVersion`                                                                                                                               |
| **使用说明：**      | 该属性用于将一个非版本化或抽象资源关联到单个快照，该快照可作为永久链接，用以指示内容的当前版本 \[PAV\]。该属性所用的版本概念限于作为资源生命周期一部分的修订所产生的版本。 |
| **另见：**        | 6.4.25 属性：has version（具有版本），6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.30 属性：status（状态），6.4.28 属性：version（版本），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.1.1"版本链与版本层次"。

#### 6.4.27 属性：replaces（取代）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
|------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcterms:replaces`                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **定义：**      | 一项被被描述资源取代、替换或废弃的相关资源 \[DCTERMS\]。                                                                                                                                                                                                                                                                                                                                                                                  |
| **子属性于：** | `dcterms:relation`                                                                                                                                                                                                                                                                                                                                                                                                     |
| **另见：**        | 6.4.26 属性：current version（当前版本），6.4.25 属性：has version（具有版本），第 7 节"逆属性的使用"，6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.30 属性：status（状态），6.4.28 属性：version（版本），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.1.2"被其他版本取代的版本"。

#### 6.4.28 属性：version（版本）

（注）

该属性是在 DCAT 3 中新增的。

|                      |                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
|----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**        | `dcat:version`                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **定义：**          | 资源的版本指示符（名称或标识符）。                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **等价属性：** | `pav:version`                                                                                                                                                                                                                                                                                                                                                                                                                |
| **值域：**               | `rdfs:Literal`                                                                                                                                                                                                                                                                                                                                                                                                             |
| **使用说明：**          | DCAT 不规定如何指定版本名称/标识符，而是参考 \[DWBP\] 的"最佳实践 7：提供版本指示符"作为指引。                                                                                                                                                                                                               |
| **另见：**            | 6.4.26 属性：current version（当前版本），6.4.25 属性：has version（具有版本），6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.30 属性：status（状态），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.2"版本信息"。

#### 6.4.29 属性：version notes（版本说明）

（注）

该属性是在 DCAT 3 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `adms:versionNotes`                                                                                                                                                                                                                                                                                                                                                                                     |
| **定义：**   | 对该版本与该资源前一版本之间变更的描述 \[VOCAB-ADMS\]。                                                                                                                                                                                                                                                                                           |
| **值域：**        | `rdfs:Literal`                                                                                                                                                                                                                                                                                                                                                                                                |
| **使用说明：**   | 若与该资源前一版本存在向后兼容性问题，*应当*使用该属性以文本形式予以说明。                                                                                                                                                                                                                                                                                                |
| **另见：**     | 6.4.26 属性：current version（当前版本），6.4.25 属性：has version（具有版本），6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.30 属性：status（状态），6.4.28 属性：version（版本）。 |

关于该属性的使用指引，见 11.2"版本信息"。

#### 6.4.30 属性：status（状态）

（注）

该属性是在 DCAT 3 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `adms:status`                                                                                                                                                                                                                                                                                                                                                                                                               |
| **定义：**   | 资源在特定工作流过程情境中的状态 \[VOCAB-ADMS\]。                                                                                                                                                                                                                                                                                                                     |
| **值域：**        | `skos:Concept`                                                                                                                                                                                                                                                                                                                                                                                                             |
| **使用说明：**   | DCAT 不规定使用任何特定的一组生命周期状态，而是参考适合相关应用场景的既有标准和社区实践。                                                                                                                                                                                                                                                                                              |
| **另见：**     | 6.4.26 属性：current version（当前版本），6.4.25 属性：has version（具有版本），6.4.24 属性：previous version（前一版本），6.4.7 属性：release date（发布日期），6.4.27 属性：replaces（取代），6.4.28 属性：version（版本），6.4.29 属性：version notes（版本说明）。 |

关于该属性的使用指引，见 11.3"资源生命周期"。

#### 6.4.31 属性：first（首成员）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                  |
|------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:first`                                                                                                                 |
| **定义：**      | 当前资源所属的有序资源集合或系列中的第一个资源。                                                       |
| **子属性于：** | `xhv:first`                                                                                                         |
| **使用说明：**      | 在 DCAT 中，该属性用于属于 `dcat:DatasetSeries` 的资源。                                                        |
| **另见：**        | 6.4.32 属性：last（末成员），第 7 节"逆属性的使用"，6.4.33 属性：previous（前一成员）。 |

关于该属性的使用指引，见第 12 节"数据集系列"。

#### 6.4.32 属性：last（末成员）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                    |
|------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:last`                                                                                                                     |
| **定义：**      | 当前资源所属的有序资源集合或系列中的最后一个资源。                                                          |
| **子属性于：** | `xhv:last`                                                                                                             |
| **使用说明：**      | 在 DCAT 中，该属性用于属于 `dcat:DatasetSeries` 的资源。                                                          |
| **另见：**        | 6.4.31 属性：first（首成员），第 7 节"逆属性的使用"，6.4.33 属性：previous（前一成员）。 |

关于该属性的使用指引，见第 12 节"数据集系列"。

#### 6.4.33 属性：previous（前一成员）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                                                                                                                                                                                                                                                                                                                                                  |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:prev`                                                                                                                                                                                                                                                                                                                                                                      |
| **定义：**      | 有序资源集合或系列中（当前资源之前的）前一资源。                                                                                                                                                                                                                                                                                                                                 |
| **子属性于：** | `xhv:prev`                                                                                                                                                                                                                                                                                                                                                                       |
| **使用说明：**      | 在 DCAT 中，该属性用于属于 `dcat:DatasetSeries` 的资源。需要特别注意，该属性不同于 `dcat:previousVersion`，因为它并不指称同一资源的前一版本，而是指在资源的有序集合中紧邻当前资源之前的另一不同资源。 |
| **另见：**        | 6.4.31 属性：first（首成员），6.4.32 属性：last（末成员），第 7 节"逆属性的使用"。 |

关于该属性的使用指引，见第 12 节"数据集系列"。

### 6.5 类：Catalog Record（目录记录）

下列属性是本类（`dcat:CatalogRecord`）特有的：

-   conforms to（遵循）
-   description（描述）
-   listing date（编目日期）
-   primary topic（主题）
-   title（标题）
-   update/modification date（更新/修改日期）

|             |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `dcat:CatalogRecord`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **定义：** | 目录中描述单个 `dcat:Resource` 注册情况的一条记录。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **使用说明**  | 该类是可选的，并非所有目录都会使用。它适用于需要区分*关于数据集或服务的元数据*与*目录中关于该数据集或服务的条目的元数据*的目录。例如，*数据集*的发布日期反映发布机构最初提供该信息的日期，而*目录记录*的发布日期是该数据集被加入目录的日期。在二者不同、或仅知后者的情况下，*发布日期**应当*仅指定给目录记录。请注意，W3C PROV 本体 \[PROV-O\] 允许描述更多溯源信息，如对数据集或其注册所做的某次变更所涉过程与代理的详情。 |
| **另见**    | 6.6 类：Dataset（数据集）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |

如果目录表示为带有命名图（named graph，定义见 \[SPARQL11-QUERY\]）的 RDF 数据集，那么将每个数据集的描述（由涉及该 `dcat:Dataset`、`dcat:CatalogRecord` 及其任意 `dcat:Distribution` 的所有 RDF 三元组组成）放入单独的命名图是恰当的。该图的名称*应当*是该目录记录的 IRI。

#### 6.5.1 属性：title（标题）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:title`              |
| **定义：**   | 赋予该记录的名称。                                     |
| **值域：**        | `rdfs:Literal` |

#### 6.5.2 属性：description（描述）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:description`   |
| **定义：**   | 对该记录的自由文本描述。                              |
| **值域：**        | `rdfs:Literal` |

#### 6.5.3 属性：listing date（编目日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:issued`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **定义：**   | 相应数据集或服务在目录中被列入（即正式记录）的日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **使用说明：**   | 这指示的是数据集在目录中的列入日期，而非数据集本身的发布日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **另见：**     | 6.4.7 属性：release date（发布日期）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

#### 6.5.4 属性：update/modification date（更新/修改日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:modified`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **定义：**   | 该目录条目被更改、更新或修改的最近日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **使用说明：**   | 这指示的是目录条目（即数据集的目录元数据描述）的最后变更日期，而非数据集本身的日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **另见：**     | 6.4.8 属性：update/modification date（更新/修改日期）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |

#### 6.5.5 属性：primary topic（主题）

|               |                                                                                                                                                                                       |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `foaf:primaryTopic`                                                                                                                         |
| **定义：**   | 该记录所描述的 `dcat:Resource`（数据集或服务）。                                                                                                  |
| **使用说明：**   | `foaf:primaryTopic` 属性是函数式属性：每条目录记录至多有一个主题，即描述一项编目资源。 |

#### 6.5.6 属性：conforms to（遵循）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                  |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:conformsTo`                                                                                      |
| **定义：**   | 被描述资源所遵循的一项既定标准。                                                                                |
| **值域：**        | `dcterms:Standard`（用于比较的依据；用于评估其他事物的参照点。） |
| **使用说明：**   | 该属性*应当*用于指明目录记录元数据所遵循的模型、模式、本体、视图或档案。            |

关于该属性的使用指引，见 14.2.1"对某标准的一致性"。

（注）

`dcterms:Standard` 在 \[DCTERMS\] 中定义为"用于比较的依据；用于评估其他事物的参照点"。目标资源并不限于 ISO 和 W3C 等机构发布的正式标准。在本情境下，它可以是规定了目录记录内容一个或多个方面的任何资源，例如模式、语义、语法、使用指引、文件格式或特定序列化。一致性的含义由目标标准中的条款确定。
### 6.6 类：Dataset（数据集）

（注）

在 DCAT 1 \[VOCAB-DCAT-1\] 中，`dcat:Dataset` 是 `dctype:Dataset` 的子类，后者是 DCMI 类型词汇表 \[DCTERMS\] 的成员。而 `dcat:Dataset` 的范围还包括 DCMI 类型词汇表的其他成员，如各种多媒体（图像、声音、视频）和文本，因此 DCAT 1 \[VOCAB-DCAT-1\] 中定义的子类关系在 DCAT 2 词汇表中被移除——见议题 #98。

注意，DCMI 类型词汇表的成员可作为 `dcterms:type` 属性的取值出现，如 5.5"对数据集类型分类"所示。

下列属性是本类特有的：

-   distribution（分发）
-   frequency（频率）
-   in series（属于系列）
-   spatial/geographic coverage（空间/地理覆盖范围）
-   spatial resolution（空间分辨率）
-   temporal coverage（时间覆盖范围）
-   temporal resolution（时间分辨率）
-   was generated by（生成活动）

超类 `dcat:Resource` 的下列属性同样可供使用：

-   access rights（访问权限）
-   conforms to（遵循）
-   contact point（联系点）
-   creator（创建者）
-   description（描述）
-   has policy（具有政策）
-   identifier（标识符）
-   is referenced by（被引用）
-   keyword/tag（关键词/标签）
-   landing page（着陆页）
-   license（许可）
-   language（语言）
-   relation（关系）
-   rights（权利）
-   qualified relation（限定关系）
-   publisher（发布者）
-   release date（发布日期）
-   theme/category（主题/类目）
-   title（标题）
-   type/genre（类型/体裁）
-   update/modification date（更新/修改日期）
-   qualified attribution（限定署名）
-   has current version（具有当前版本）
-   has version（具有版本）
-   previous version（前一版本）
-   replaces（取代）
-   status（状态）
-   version（版本）
-   version notes（版本说明）
-   first（首成员）
-   last（末成员）
-   previous（前一成员）

关于许可和权利的信息*应当*在分发层级提供。关于许可和权利的信息*可以*为数据集额外提供，但不能替代为该数据集各分发提供的信息。*应当*避免为数据集提供与其分发所提供信息不一致的许可或权利信息，因为这可能造成法律冲突。

|               |                                                                                                                                                                                                                                                                                                                                |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:Dataset`                                                                                                                                                                                                                                                                           |
| **定义：**   | 由单一代理发布或管理的数据集合，以一种或多种表示形式可供访问或下载。                                                                                                                                                                                             |
| **子类于：** | `dcat:Resource`                                                                                                                                                                                                                                                                                             |
| **使用说明：**   | 该类描述概念性的数据集。可以有一种或多种表示形式可用，它们在图式布局、格式或序列化方面各不相同。                                                                                                                                                                   |
| **使用说明：**   | 该类描述数据集提供者实际发布的数据集。在需要区分实际数据集与其在目录中的条目时（因为修改日期等元数据可能不同），后者可使用 `dcat:CatalogRecord` 类。 |
| **使用说明：**   | DCAT 中数据集的概念是宽泛而包容的，旨在容纳来自各社区的各类资源类型。数据有多种形式，包括数字、文本、像素、图像、声音及其他多媒体，以及潜在的其他类型，其中任何一种都可以被收集到数据集中。            |

#### 6.6.1 属性：distribution（分发）

|                  |                                                                |
|------------------|----------------------------------------------------------------|
| **RDF 属性：**    | `dcat:distribution` |
| **定义：**      | 该数据集的一个可用分发。                      |
| **子属性于：** | `dcterms:relation`        |
| **域：**          | `dcat:Dataset`                               |
| **值域：**           | `dcat:Distribution`                     |

#### 6.6.2 属性：frequency（频率）

|               |                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:accrualPeriodicity`                                                                                                                                                                                          |
| **定义：**   | 数据集发布的频率。                                                                                                                                                                                                                       |
| **值域：**        | `dcterms:Frequency`（某事物重复发生的速率）                                                                                                                                                                         |
| **使用说明：**   | `dcterms:accrualPeriodicity` 的取值给出数据集整体更新的速率。可以结合 `dcat:temporalResolution` 来给出时间序列中采集数据点之间的时间间隔。 |

展示 `dcterms:accrualPeriodicity` 与 `dcat:temporalResolution` 如何组合使用的示例见 10.1"时间属性"。

#### 6.6.3 属性：in series（属于系列）

（注）

该属性是在 DCAT 3 中新增的。

|                  |                                                         |
|------------------|---------------------------------------------------------|
| **RDF 属性：**    | `dcat:inSeries`  |
| **定义：**      | 该数据集所属的数据集系列。          |
| **值域：**           | `dcat:DatasetSeries`           |
| **子属性于：** | `dcterms:isPartOf` |
| **另见：**        | 第 7 节"逆属性的使用"     |

关于该属性的使用指引，见第 12 节"数据集系列"。

#### 6.6.4 属性：spatial/geographical coverage（空间/地理覆盖范围）

|               |                                                                                                                                                                                                                                                                                                                                             |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:spatial`                                                                                                                                                                                                                                                                                       |
| **定义：**   | 该数据集所覆盖的地理区域。                                                                                                                                                                                                                                                                                               |
| **值域：**        | `dcterms:Location`（空间区域或具名地点）                                                                                                                                                                                                                                                   |
| **使用说明：**   | 数据集的空间覆盖范围可以编码为 `dcterms:Location` 的一个实例，也可以使用指向描述某位置的资源的 IRI 引用（链接）来指示。建议链接指向维护良好的地名录（gazetteer）中的条目，例如 Geonames。 |

表达 `dcterms:Location` 细节的选项见 6.16"类：Location（位置）"。

#### 6.6.5 属性：spatial resolution（空间分辨率）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                 |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:spatialResolutionInMeters`                                                                                                                        |
| **定义：**   | 数据集中可分辨的最小空间间隔，以米为单位。                                                                                                                                         |
| **值域：**        | `rdfs:Literal`，定型为 `xsd:decimal`                                                                          |
| **使用说明：**   | 若数据集是图像或网格，该属性应对应于条目的间距。对于其他类型的空间数据集，该属性通常指示数据集中条目之间的最小距离。 |

该属性的值域是一个表示以米为单位的长度的数字。这旨在以单个数字概要指示数据的空间分辨率。关于空间精度、准确度、分辨率及其他统计的各个方面的更复杂描述，可以使用数据质量词汇表 \[VOCAB-DQV\] 提供。

（注）

关于数据类型的使用，请注意 \[JSON-LD\] 会将数字转换为 `xsd:double` 或 `xsd:integer`，要正确生成 `xsd:decimal` 需要使用带显式或强制数据类型的字符串。在 \[Turtle\] 中，看似细微的修改也可能改变值的数据类型：`100.0` 是 `xsd:decimal`，而 `1e2` 是 `xsd:double`。

另请注意，不带小数部分的数字常量（如 `42`）在 \[Turtle\] 或 \[JSON-LD\] 中将产生数据类型为 `xsd:integer` 的字面量。由于 \[XMLSCHEMA11-2\] 将 `xsd:integer` 定义为 `xsd:decimal` 的派生类型，此类字面量作为 `dcat:spatialResolutionInMeters` 的取值在语义上是有效的。但 \[SHACL\] 或 \[ShEx\] 等语法验证工具会将它们视为不同的数据类型。因此，这些语言的验证模式作者应考虑将 `xsd:integer` 加入 `dcat:spatialResolutionInMeters` 可接受的数据类型。

#### 6.6.6 属性：temporal coverage（时间覆盖范围）

|               |                                                                                                                                                                                                                                            |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:temporal`                                                                                                                                                                                    |
| **定义：**   | 该数据集所覆盖的时间段。                                                                                                                                                                                               |
| **值域：**        | `dcterms:PeriodOfTime`（由其开始和结束日期命名或定义的时间区间）                                                                                                  |
| **使用说明：**   | 数据集的时间覆盖范围可以编码为 `dcterms:PeriodOfTime` 的一个实例，也可以使用指向描述某时间段或区间资源的 IRI 引用（链接）来指示。 |

表达 `dcterms:PeriodOfTime` 细节的选项见 6.15"类：Period of Time（时间段）"。

#### 6.6.7 属性：temporal resolution（时间分辨率）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                          |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:temporalResolution`                                                                                                                                               |
| **定义：**   | 数据集中可分辨的最小时间段。                                                                                                                                                                           |
| **值域：**        | `rdfs:Literal`，定型为 `xsd:duration`                                                                                 |
| **使用说明：**   | 若数据集是时间序列，该属性应对应于序列中条目的间距。对于其他类型的数据集，该属性通常指示数据集中条目之间的最小时间差。 |

这旨在以单个值概要指示数据分发的时间分辨率。关于时间精度、准确度、分辨率及其他统计的各个方面的更复杂描述，可以使用数据质量词汇表 \[VOCAB-DQV\] 提供。

`dcat:temporalResolution` 与 `dcterms:accrualPeriodicity` 的区分在 10.1"时间属性"中用示例加以说明。

#### 6.6.8 属性：was generated by（生成活动）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                                                                                                 |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `prov:wasGeneratedBy`                                                                                                                                                                                                                           |
| **定义：**   | 生成该数据集或为该数据集的创建提供业务情境的活动。                                                                                                                                                                                                  |
| **域：**       | `prov:Entity`                                                                                                                                                                                                                                           |
| **值域：**        | `prov:Activity`。活动是发生在一段时间内、作用于或借助实体进行的某事物；它可以包括消费、处理、转换、修改、迁移、使用或生成实体。                                  |
| **使用说明：**   | 与数据集生成相关联的活动通常是一项倡议、项目、任务、调查、持续性活动（"例行业务"）等。可以使用多个 `prov:wasGeneratedBy` 属性，以不同的粒度层级指示数据集的生产情境。 |
| **使用说明：**   | 使用 `prov:qualifiedGeneration` 可以附加关于数据集与活动之间关系的更多细节，例如在项目生命周期内数据集被产出的确切时间                               |

（注）

在某个体上使用该属性将蕴涵上下文资源是 `prov:Entity` 类的成员 \[PROV-O\]。

如何描述生成数据集的活动（如项目、倡议、持续性活动、任务或调查）的细节不在本文档范围之内。`prov:Activity` 提供了一些基本属性，如开始和结束时间、相关代理等。更多细节可通过应用中定义的类提供。现有若干可用于描述项目的本体，例如用于学术研究项目的 VIVO \[VIVO-ISF\]、用于软件项目的 DOAP（Description of a Project）\[DOAP\]，以及用于通用项目的 DBPedia \[DBPEDIA-ONT\]，它们可望适用于不同的应用。

### 6.7 类：Dataset Series（数据集系列）

（注）

该类是在 DCAT 3 中新增的，见议题 #1272。

超类 `dcat:Resource` 和 `dcat:Dataset` 的下列属性同样可供使用：

-   access rights（访问权限）
-   conforms to（遵循）
-   contact point（联系点）
-   creator（创建者）
-   distribution（分发）
-   description（描述）
-   has part（具有部分）
-   has policy（具有政策）
-   identifier（标识符）
-   in series（属于系列）
-   is referenced by（被引用）
-   keyword/tag（关键词/标签）
-   landing page（着陆页）
-   license（许可）
-   language（语言）
-   relation（关系）
-   rights（权利）
-   qualified relation（限定关系）
-   publisher（发布者）
-   release date（发布日期）
-   theme/category（主题/类目）
-   title（标题）
-   type/genre（类型/体裁）
-   update/modification date（更新/修改日期）
-   qualified attribution（限定署名）
-   frequency（频率）
-   spatial/geographic coverage（空间/地理覆盖范围）
-   spatial resolution（空间分辨率）
-   temporal coverage（时间覆盖范围）
-   temporal resolution（时间分辨率）
-   was generated by（生成活动）
-   has current version（具有当前版本）
-   has version（具有版本）
-   previous version（前一版本）
-   replaces（取代）
-   status（状态）
-   version（版本）
-   version notes（版本说明）
-   first（首成员）
-   last（末成员）
-   previous（前一成员）

（注）

其中一些继承属性在与 `dcat:DatasetSeries` 一起使用时可能具有特定语义。更多细节见第 12 节"数据集系列"。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                             |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:DatasetSeries`                                                                                                                                                                                                                                                                                                                                                            |
| **定义：**   | 单独发布但共享某些使其归组特征的数据集集合。                                                                                                                                                                                                                                                                                                                     |
| **子类于：** | `dcat:Dataset`                                                                                                                                                                                                                                                                                                                                                                                            |
| **使用说明：**   | 数据集系列也可以像 \[GeoDCAT-AP\] 所用的方法那样通过 `dcterms:type` 属性进行软类型化，该方法已被 \[DCAT-AP-IT\] 和 \[GeoDCAT-AP-IT\] 采纳。 |
| **使用说明：**   | 数据集系列的常见场景包括：由定期发布的子集组成的时间序列；由类型或主题相同但空间覆盖范围不同的条目组成的地图系列。                                                                                                                                                                                                                           |

关于该属性的使用指引，见第 12 节"数据集系列"。

### 6.8 类：Distribution（分发）

下列属性是本类特有的：

-   access rights（访问权限）
-   access URL（访问 URL）
-   access service（访问服务）
-   byte size（字节大小）
-   compression format（压缩格式）
-   conforms to（遵循）
-   description（描述）
-   download URL（下载 URL）
-   format（格式）
-   has policy（具有政策）
-   license（许可）
-   media type（媒体类型）
-   packaging format（打包格式）
-   release date（发布日期）
-   rights（权利）
-   spatial resolution（空间分辨率）
-   temporal resolution（时间分辨率）
-   title（标题）
-   update/modification date（更新/修改日期）

|             |                                                                                                                                                                                                                                                                                                                        |
|-------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `dcat:Distribution`                                                                                                                                                                                                                                                         |
| **定义：** | 数据集的一种特定表示形式。一个数据集可能有多种序列化形式可用，它们可在诸多方面不同，包括自然语言、媒体类型或格式、图式组织、时间和空间分辨率、细节层级或档案（档案可以规定上述任何或全部方面）。 |
| **使用说明：** | 这表示数据集的一般可用性。它不蕴含数据实际访问方法的信息，即究竟是直接下载、API 还是通过 Web 页面。`dcat:downloadURL` 属性的使用指示直接可下载的分发。  |
| **另见：**   | 6.9 类：Data Service（数据服务）                                                                                                                                                                                                                                                                         |

（注）

分发的示例包括 CSV 文件、\[netCDF\] 文件、JSON 文档或数据立方体，以及按不同档案（如 XML 或 JSON 模式，或 \[ShEx\]、\[SHACL\] 表达式）可访问的文件。

在某些情况下，数据集的所有分发在信息上完全等价，即在诸表示形式之间可以进行无损转换。例如，同一 RDF 图使用 RDF/XML \[RDF-SYNTAX-GRAMMAR\]、\[Turtle\]、\[N3\]、\[JSON-LD\] 的不同序列化。但在其他情况下，各分发对底层数据的保真度可能不同。例如，关于 CSV 文件中数据的图形化表示可能不包含该 CSV 文件中记录的全部信息，但由于二者关于相同数据，它们可被视为同一数据集的两个分发。

作为反例，不同年份的预算数据通常应建模为不同的数据集，各自拥有自己的分发，因为一个数据集的所有分发应当大体包含相同的数据。

不过，不同表示形式究竟应理解为同一数据集的分发还是不同数据集的分发，是特定于应用的问题。如何描述它们的判断由提供者负责，并需考量其对用户期望及相关社区实践的理解。

`dcat:Distribution` 与可访问它的服务或 Web 地址之间的链接使用 `dcat:accessURL`、`dcat:accessService`、`dcat:downloadURL` 表达，如图 1 所示，并在下文定义中描述。

#### 6.8.1 属性：title（标题）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:title`              |
| **定义：**   | 赋予该分发的名称。                               |
| **值域：**        | `rdfs:Literal` |

#### 6.8.2 属性：description（描述）

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| **RDF 属性：** | `dcterms:description`   |
| **定义：**   | 对该分发的自由文本描述。                        |
| **值域：**        | `rdfs:Literal` |

#### 6.8.3 属性：release date（发布日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:issued`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **定义：**   | 该分发正式发布（如出版）的日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **使用说明：**   | 该属性*应当*使用已知的最早发布日期来设置。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **另见：**     | 6.4.7 属性：release date（发布日期）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

#### 6.8.4 属性：update/modification date（更新/修改日期）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:modified`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **定义：**   | 该分发被更改、更新或修改的最近日期。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |
| **另见：**     | 6.4.8 属性：update/modification date（更新/修改日期）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
#### 6.8.5 属性：license（许可）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:license`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **定义：**   | 使该分发得以提供的法律文件。                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **值域：**        | `dcterms:LicenseDocument`                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **使用说明：**   | 关于许可和权利的信息*应当*在分发层级提供。关于许可和权利的信息*可以*为数据集额外提供，但不能替代为该数据集各分发提供的信息。*应当*避免为数据集提供与其分发所提供信息不一致的许可或权利信息，因为这可能造成法律冲突。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.8.7 属性：rights（权利），6.4.19 属性：license（许可）                                                                                                                                                                                                                                                                                                                                                                                                                          |

#### 6.8.6 属性：access rights（访问权限）

|               |                                                                                                                                                                                       |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:accessRights`                                                                                                                       |
| **定义：**   | 涉及如何访问该分发的权利声明。                                                                                                                    |
| **值域：**        | `dcterms:RightsStatement`                                                                                                                 |
| **使用说明：**   | 可以为分发提供关于许可和权利的信息。另见第 9 节"许可与权利声明"中的指引。                               |
| **另见：**     | 6.8.5 属性：license（许可），6.8.7 属性：rights（权利），6.4.1 属性：access rights（访问权限） |

#### 6.8.7 属性：rights（权利）

|               |                                                                                                                                                                                       |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:rights`                                                                                                                       |
| **定义：**   | 关于该分发所含及所涉权利的信息。                                                                                                                    |
| **值域：**        | `dcterms:RightsStatement`                                                                                                                 |
| **使用说明：**   | `dcterms:license`（`dcterms:rights` 的子属性）可用于将分发包链接到许可文档。但 `dcterms:rights` 允许链接到一项权利声明，其中除许可信息外还可包含对许可的补充信息（如署名要求）。关于许可和权利的信息*应当*在分发层级提供。关于许可和权利的信息*可以*为数据集额外提供，但不能替代为该数据集各分发提供的信息。*应当*避免为数据集提供与其分发所提供信息不一致的许可或权利信息，因为这可能造成法律冲突。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.8.5 属性：license（许可），6.4.20 属性：rights（权利） |

#### 6.8.8 属性：has policy（具有政策）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                                                                                                                                      |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `odrl:hasPolicy`                                                                                                                                                                                                                                                                                                 |
| **定义：**   | 表达与该分发相关权利的、符合 ODRL 的政策。                                                                                                                                                                                                                                                                                                        |
| **值域：**        | `odrl:Policy`                                                                                                                                                                                                                                                                                                                       |
| **使用说明：**   | 可以为分发改用 ODRL 词汇表 \[ODRL-VOCAB\] 提供、符合 ODRL 信息模型 \[ODRL-MODEL\] 的权利信息。另见第 9 节"许可与权利声明"中的指引。 |
| **另见：**     | 6.4.19 属性：license（许可），6.8.6 属性：access rights（访问权限），6.8.7 属性：rights（权利）                                                                                                                                               |

#### 6.8.9 属性：access URL（访问 URL）

|               |                                                                                              |
|---------------|----------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:accessURL`                                          |
| **定义：**   | 提供对数据集某分发之访问的资源的 URL。例如着陆页、信息源、SPARQL 端点。 |
| **域：**       | `dcat:Distribution`                                        |
| **值域：**        | `rdfs:Resource`                                            |
| **使用说明：**   | `dcat:accessURL` *应当*用于可为该分发提供访问的服务或位置的 URL，通常通过 Web 表单、查询或 API 调用。对于可直接下载的资源，优先使用 `dcat:downloadURL`。若分发只能通过着陆页访问（即不知道直接下载 URL），则与 `dcat:Dataset` 相关联的着陆页 URL *应当*在某个分发上复制为访问 URL（见 5.7"仅可通过某 Web 页面获取的数据集"）。 |
| **另见** | 6.8.11 属性：download URL（下载 URL），6.8.10 属性：access service（访问服务） |

`dcat:accessURL` 与属性链 `dcat:accessService`/`dcat:endpointURL` 相匹配。在 DCAT 的 RDF 表示中，这被公理化为一个 OWL 属性链公理。

#### 6.8.10 属性：access service（访问服务）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                      |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:accessService`                                                                                                                                     |
| **定义：**   | 提供对该数据集之分发访问的数据服务                                                                                                                                  |
| **值域：**        | `dcat:DataService`                                                                                                                                                            |
| **使用说明：**   | *应当*使用 `dcat:accessService` 链接到可提供该分发访问的 `dcat:DataService` 的描述。 |
| **另见**      | 6.8.11 属性：download URL（下载 URL），6.8.9 属性：access URL（访问 URL）                                                                |

#### 6.8.11 属性：download URL（下载 URL）

|               |                                                                                                                                                                                |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:downloadURL`                                                                                                                   |
| **定义：**   | 以给定格式的可下载文件的 URL。例如 CSV 文件或 RDF 文件。格式由该分发的 `dcterms:format` 和/或 `dcat:mediaType` 指示         |
| **域：**       | `dcat:Distribution`                                                                                                                                     |
| **值域：**        | `rdfs:Resource`                                                                                                              |
| **使用说明：**   | *应当*对可直接获取该分发的 URL 使用 `dcat:downloadURL`，通常是通过 HTTP Get 请求。 |
| **另见**      | 6.8.9 属性：access URL（访问 URL），6.8.10 属性：access service（访问服务）                                      |

#### 6.8.12 属性：byte size（字节大小）

|               |                                                                                                                                                                         |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:byteSize`                                                                                                                  |
| **定义：**   | 以字节表示的分发大小。                                                                                                                                    |
| **域：**       | `dcat:Distribution`                                                                                                                              |
| **值域：**        | `rdfs:Literal`，通常定型为 `xsd:nonNegativeInteger`。 |
| **使用说明：**   | 在确切大小未知时，可以（以非负整数）近似给出字节大小。                                                                   |
| **使用说明：**   | 虽然建议以整数给出大小，但有时也使用 '1.5 MB' 之类的替代表述。                                                 |

#### 6.8.13 属性：spatial resolution（空间分辨率）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                 |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:spatialResolutionInMeters`                                                                                                                        |
| **定义：**   | 数据集分发中可分辨的最小空间间隔，以米为单位。                                                                                                                        |
| **值域：**        | `xsd:decimal` 或 `xsd:double`                                                                                    |
| **使用说明：**   | 若数据集是图像或网格，该属性应对应于条目的间距。对于其他类型的空间数据集，该属性通常指示数据集中条目之间的最小距离。 |
| **使用说明：**   | 不同的空间分辨率可以作为不同的数据集分发提供                                                                                                                            |

该属性的值域是一个表示以米为单位的长度的数字。这旨在以单个数字概要指示数据分发的空间分辨率。关于空间精度、准确度、分辨率及其他统计的各个方面的更复杂描述，可以使用数据质量词汇表 \[VOCAB-DQV\] 提供。

#### 6.8.14 属性：temporal resolution（时间分辨率）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                          |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:temporalResolution`                                                                                                                                               |
| **定义：**   | 数据集分发中可分辨的最小时间段。                                                                                                                                                              |
| **值域：**        | `xsd:duration`                                                                                                                                                          |
| **使用说明：**   | 若数据集是时间序列，该属性应对应于序列中条目的间距。对于其他类型的数据集，该属性通常指示数据集中条目之间的最小时间差。 |
| **使用说明：**   | 不同的时间分辨率可以在不同的数据集分发中提供                                                                                                                                    |

这旨在以单个值概要指示数据分发的时间分辨率。关于时间精度、准确度、分辨率及其他统计的各个方面的更复杂描述，可以使用数据质量词汇表 \[VOCAB-DQV\] 提供。

#### 6.8.15 属性：conforms to（遵循）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                     |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:conformsTo`                                                                                                                                                         |
| **定义：**   | 该分发所遵循的一项既定标准。                                                                                                                                                         |
| **值域：**        | `dcterms:Standard`（用于比较的依据；用于评估其他事物的参照点。）                                                                    |
| **使用说明：**   | 该属性*应当*用于指明数据集的这一表示形式所遵循的模型、模式、本体、视图或档案。这（一般来说）与媒体类型或格式是互补的关注点。 |
| **另见：**     | 6.8.17 属性：format（格式），6.8.16 属性：media type（媒体类型）                                                                                          |

关于该属性的使用指引，见 14.2.1"对某标准的一致性"。

（注）

`dcterms:Standard` 在 \[DCTERMS\] 中定义为"用于比较的依据；用于评估其他事物的参照点"。它不限于 ISO 和 W3C 等机构发布的正式标准。在本情境下，它通常用于规定数据集分发结构的模式、本体、数据模型或档案。这不一定与单一编码或序列化绑定。

#### 6.8.16 属性：media type（媒体类型）

（注）

作为 DCAT 2 词汇表工作的一部分，`dcat:mediaType` 的值域从 `dcterms:MediaTypeOrExtent` 收紧为 `dcterms:MediaType`。

|                  |                                                                                                                                                                                                                        |
|------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：**    | `dcat:mediaType`                                                                                                                                                               |
| **定义：**      | 该分发的媒体类型，由 IANA \[IANA-MEDIA-TYPES\] 定义。                                                                                                     |
| **子属性于：** | `dcterms:format`                                                                                                                                                                    |
| **域：**          | `dcat:Distribution`                                                                                                                                                                             |
| **值域：**           | `dcterms:MediaType`                                                                                                                                                              |
| **使用说明：**      | 当该分发的媒体类型在 IANA \[IANA-MEDIA-TYPES\] 中有定义时，*应当*使用该属性，否则*可以*使用带不同取值的 `dcterms:format`。 |
| **另见：**        | 6.8.17 属性：format（格式），6.8.15 属性：conforms to（遵循）                                                                                           |

#### 6.8.17 属性：format（格式）

|               |                                                                                                                                                                                        |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:format`                                                                                                                                    |
| **定义：**   | 该分发的文件格式。                                                                                                                                                   |
| **值域：**        | `dcterms:MediaTypeOrExtent`                                                                                                              |
| **使用说明：**   | 若该分发的类型由 IANA \[IANA-MEDIA-TYPES\] 定义，则*应当*使用 `dcat:mediaType`。 |
| **另见：**     | 6.8.16 属性：media type（媒体类型），6.8.15 属性：conforms to（遵循）                                                   |

#### 6.8.18 属性：compression format（压缩格式）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                    |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:compressFormat`                                                                                                                                                                                 |
| **定义：**   | 该分发的压缩格式，即数据以压缩形式（例如为缩小可下载文件的体积）包含于其中时所用的格式。                                                                                                 |
| **值域：**        | `dcterms:MediaType`                                                                                                                                                                                          |
| **使用说明：**   | 当分发中的文件被压缩（例如打包为 ZIP 文件）时使用该属性。若可用，格式*应当*以 IANA \[IANA-MEDIA-TYPES\] 定义的媒体类型表示。 |
| **另见：**     | 6.8.19 属性：packaging format（打包格式）。                                                                                                                                                                      |

关于该属性的使用示例，见 C.5"压缩与打包的分发"。

#### 6.8.19 属性：packaging format（打包格式）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:packageFormat`                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **定义：**   | 该分发的打包格式，即一个或多个数据文件被归组在一起所用的格式（例如使一组相关文件可一并下载）。                                                                                                                                                                                                                                                                                                                                                                 |
| **值域：**        | `dcterms:MediaType`                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **使用说明：**   | 当分发中的文件被打包时使用该属性，例如打包为 TAR 文件、ZIP 文件、Frictionless Data Package 或 Bagit 文件。若可用，格式*应当*以 IANA \[IANA-MEDIA-TYPES\] 定义的媒体类型表示。 |
| **另见：**     | 6.8.18 属性：compression format（压缩格式）。                                                                                                                                                                                                                                                                                                                                                                                                                                              |

关于该属性的使用示例，见 C.5"压缩与打包的分发"。

#### 6.8.20 属性：checksum（校验和）

（注）

该属性是在 DCAT 3 中新增的。

|               |                                                                                                                                                                 |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `spdx:checksum`                                                                                                |
| **定义：**   | checksum 属性提供一种机制，可用于验证文件或包的内容未被更改 \[SPDX\]。 |
| **值域：**        | `spdx:Checksum`                                                                                                                              |
| **使用说明：**   | 校验和与下载 URL 相关。                                                                                                                    |

### 6.9 类：Data Service（数据服务）

（注）

该类是在 DCAT 2 中新增的。

下列属性是本类特有的：endpoint description（端点描述）、endpoint URL（端点 URL）、serves dataset（提供数据集）。

超类 `dcat:Resource` 的下列属性同样可供使用：

-   access rights（访问权限）
-   conforms to（遵循）
-   contact point（联系点）
-   creator（创建者）
-   description（描述）
-   has policy（具有政策）
-   identifier（标识符）
-   is referenced by（被引用）
-   keyword/tag（关键词/标签）
-   landing page（着陆页）
-   license（许可）
-   language（语言）
-   relation（关系）
-   rights（权利）
-   qualified relation（限定关系）
-   publisher（发布者）
-   release date（发布日期）
-   theme/category（主题/类目）
-   title（标题）
-   type/genre（类型/体裁）
-   update/modification date（更新/修改日期）
-   qualified attribution（限定署名）
-   has current version（具有当前版本）
-   has version（具有版本）
-   previous version（前一版本）
-   replaces（取代）
-   status（状态）
-   version（版本）
-   version notes（版本说明）
-   first（首成员）
-   last（末成员）
-   previous（前一成员）

|               |                                                                                                                                                                                                                                                                                                            |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:DataService`                                                                                                                                                                                                                                               |
| **定义：**   | 提供对一个或多个数据集或数据处理功能之访问的操作集合。                                                                                                                                                                                                      |
| **子类于：** | `dcat:Resource`、`dctype:Service`                                                                                                                                                                                                                                                                         |
| **使用说明：**   | 若某 `dcat:DataService` 绑定到一个或多个指定数据集，则由 `dcat:servesDataset` 属性指示这些数据集。                                                                                                               |
| **使用说明：**   | 服务的种类可使用 `dcterms:type` 属性指示。其取值可来自受控词汇表，例如 INSPIRE 空间数据服务类型代码表 \[INSPIRE-SDST\]。 |

关于该类及相关属性的使用示例，见 C.4"数据服务"。

#### 6.9.1 属性：endpoint URL（端点 URL）

|               |                                                                              |
|---------------|------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:endpointURL`                 |
| **定义：**   | 服务的根位置或主端点（可在 Web 上解引用的 IRI）。 |
| **域：**       | `dcat:DataService`                                    |
| **值域：**        | `rdfs:Resource`            |

#### 6.9.2 属性：endpoint description（端点描述）

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:endpointDescription`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **定义：**   | 对可通过各端点获得之服务的描述，包括其操作、参数等。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **域：**       | `dcat:DataService`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **值域：**        | `rdfs:Resource`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **使用说明：**   | 端点描述给出各实际端点实例的具体细节，而 `dcterms:conformsTo` 用于指示这些端点所实现的总体标准或规范。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **使用说明：**   | 端点描述可以以机器可读形式表达，例如 OpenAPI（Swagger）描述 \[OpenAPI\]、OGC `GetCapabilities` 响应 \[WFS\]、\[ISO-19142\]、\[WMS\]、\[ISO-19128\]、SPARQL 服务描述 \[SPARQL11-SERVICE-DESCRIPTION\]、\[OpenSearch\] 或 \[WSDL20\] 文档、Hydra API 描述 \[HYDRA\]；若无法给出形式化表示，也可以用文本或其他非正式方式表达。 |

#### 6.9.3 属性：serves dataset（提供数据集）

|               |                                                                  |
|---------------|------------------------------------------------------------------|
| **RDF 属性：** | `dcat:servesDataset` |
| **定义：**   | 该数据服务可分发的一个数据集合。      |
| **值域：**        | `dcat:Dataset`                                 |
### 6.10 类：Concept Scheme（概念方案）

|             |                                                                                                                 |
|-------------|-----------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `skos:ConceptScheme`                                      |
| **定义：** | 用于表示目录中数据集主题/类目的知识组织系统（KOS）。           |
| **另见：**   | 6.3.2 属性：themes（主题），6.4.12 属性：theme/category（主题/类目） |

### 6.11 类：Concept（概念）

|             |                                                                                                                                                                                                                                                                   |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `skos:Concept`                                                                                                                                                                                                    |
| **定义：** | 用于描述目录中数据集的类目或主题。                                                                                                                                                                                                   |
| **使用说明：** | 建议在用于对数据集分类的每个 `skos:Concept` 上使用 `skos:inScheme` 或 `skos:topConceptOf`，将其链接到所属的概念方案。该概念方案通常通过 `dcat:themeTaxonomy` 与目录关联。 |
| **另见：**   | 6.3.2 属性：themes（主题），6.4.12 属性：theme/category（主题/类目）                                                                                                                                                   |

### 6.12 类：Organization/Person（组织/个人）

|             |                                                                                                                 |
|-------------|-----------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `foaf:Person`（用于个人）；`foaf:Organization`（用于政府机构或其他实体）                                      |
| **子类于：** | `foaf:Agent`                                                                                                    |
| **使用说明：** | \[FOAF\] 提供若干属性来描述这些实体。           |

### 6.13 类：Relationship（关系）

（注）

该类是在 DCAT 2 中新增的。

下列属性是本类特有的：relation（关系）、had role（承担角色）。

说明该类及其属性使用的示例见第 15 节"限定关系"。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**    | `dcat:Relationship`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **定义：**   | 一种关联类（association class），用于在 DCAT 资源之间的关系上附加更多信息。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **子类于：** | `prov:EntityInfluence`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **使用说明：**   | 用于刻画数据集之间（可能也包括其他资源之间）的关系，其间关系的性质已知但无法由标准 \[DCTERMS\] 属性（`dcterms:hasPart`、`dcterms:isPartOf`、`dcterms:conformsTo`、`dcterms:isFormatOf`、`dcterms:hasFormat`、`dcterms:isVersionOf`、`dcterms:hasVersion`、`dcterms:replaces`、`dcterms:isReplacedBy`、`dcterms:references`、`dcterms:isReferencedBy`、`dcterms:requires`、`dcterms:isRequiredBy`）或 \[PROV-O\] 属性（`prov:wasDerivedFrom`、`prov:wasInfluencedBy`、`prov:wasQuotedFrom`、`prov:wasRevisionOf`、`prov:hadPrimarySource`、`prov:alternateOf`、`prov:specializationOf`）充分刻画。 |

#### 6.13.1 属性：relation（关系）

|               |                                                                                                                          |
|---------------|--------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcterms:relation`                                                                  |
| **定义：**   | 与源资源相关联的资源。                                                                             |
| **使用说明：**   | 在 `dcat:Relationship` 的情境下，该属性预期指向另一个 `dcat:Dataset` 或其他编目资源。 |

#### 6.13.2 属性：had role（承担角色）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                     |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:hadRole`                                                                                                                                                                                                                                                                                                                |
| **定义：**   | 某实体或代理相对于另一实体或资源的功能（角色）。                                                                                                                                                                                                                                                                                      |
| **域：**       | `prov:Attribution` 或 `dcat:Relationship`                                                                                                                                                                                                                                                       |
| **值域：**        | `dcat:Role`                                                                                                                                                                                                                                                                                                                                          |
| **使用说明：**   | 可在限定署名中使用，以指定某代理相对于某实体的角色。建议取值来自代理角色的受控词汇表，例如 \[ISO-19115\] 的 `CI_RoleCode`。 |
| **使用说明：**   | 可在限定关系中使用，以指定某实体相对于另一实体的角色。建议取值来自实体角色的受控词汇表。                                                                                                                                                                        |

该 DCAT 属性是对 `prov:hadRole` 的补充——后者提供某实体或代理相对于某活动的功能。

### 6.14 类：Role（角色）

（注）

该类是在 DCAT 2 中新增的。

说明该类使用的示例见第 15 节"限定关系"。

|             |                                                                                                                                                                                                                                                                                                                    |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `dcat:Role`                                                                                                                                                                                                                                                   |
| **定义：** | 角色是在资源署名或资源关系的情境下，某资源或代理相对于另一资源所承担的功能。 |
| **子类于：** | `skos:Concept`                                                                                                                                                                                                                                               |
| **使用说明：** | 在限定署名中用于指定代理相对于实体的角色。建议将取值作为代理角色的受控词汇表管理，例如 \[ISO-19115\] 的 CI_RoleCode。 |
| **使用说明：** | 在限定关系中用于指定实体相对于另一实体的角色。建议将取值作为实体角色的受控词汇表管理，例如 \[ISO-19115\] 的 DS_AssociationTypeCode、IANA 链接关系注册表 \[IANA-RELATIONS\]、DataCite 元数据模式 \[DataCite\]、MARC 关系人（MARC relators）。 |

该 DCAT 类是对 `prov:Role` 的补充——后者提供某实体或代理相对于某活动的功能。

### 6.15 类：Period of Time（时间段）

（注）

该类是在 DCAT 2 中在此情境下新增的。

下列属性是本类特有的：start date（开始日期）、end date（结束日期）、beginning（起点）、end（终点）。

说明这些选项用于数据集时间覆盖范围的示例见 10.1"时间属性"。

|             |                                                                                                                                                                                                                                                                                                                                                                              |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `dcterms:PeriodOfTime`                                                                                                                                                                                                                                                                                                              |
| **定义：** | 由其开始和结束命名或定义的时间区间。                                                                                                                                                                                                                                                                                                           |
| **使用说明：** | 区间的开始和结束*应当*分别使用 `dcat:startDate` 或 `time:hasBeginning`，以及 `dcat:endDate` 或 `time:hasEnd` 给出。区间也可以是开放的——即可以只有开始或只有结束。 |

#### 6.15.1 属性：start date（开始日期）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:startDate`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **定义：**   | 该时间段的开始。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **域：**       | `dcterms:PeriodOfTime`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\]（`xsd:gYear`、`xsd:gYearMonth`、`xsd:date` 或 `xsd:dateTime`）定型。 |

#### 6.15.2 属性：end date（结束日期）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                     |
|---------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:endDate`                                                                                                                                                                                                                                                                                                                                                |
| **定义：**   | 该时间段的结束。                                                                                                                                                                                                                                                                                                                                                                              |
| **域：**       | `dcterms:PeriodOfTime`                                                                                                                                                                                                                                                                                                                                                     |
| **值域：**        | `rdfs:Literal`，采用符合 ISO 8601 日期与时间格式的相应字符串编码 \[DATETIME\]，并使用适当的 XML 模式数据类型 \[XMLSCHEMA11-2\] |

#### 6.15.3 属性：beginning（起点）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                              |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `time:hasBeginning`                                                                                                                                                                                                                                                                                                                     |
| **定义：**   | 某时间段或区间的开始。                                                                                                                                                                                                                                                                                                                                                           |
| **值域：**        | `time:Instant`                                                                                                                                                                                                                                                                                                                               |
| **使用说明：**   | 使用 `time:hasBeginning` 属性将蕴涵 `dcterms:temporal` 属性的值是 \[OWL-TIME\] 中 `time:TemporalEntity` 类的成员。在本情境下，这可以被认为暗示 `dcterms:PeriodOfTime` 等价于子类 `time:ProperInterval` |

（注）

`time:hasEnd` 的值是一个 `time:Instant`，其位置有若干选项可用。尤其可以表达不使用常规格里高利历的时间，例如地质和考古时期，以及以时间线上的数值位置给出的时间。

#### 6.15.4 属性：end（终点）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                        |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `time:hasEnd`                                                                                                                                                                                                                                                                                                                           |
| **定义：**   | 某时间段或区间的结束。                                                                                                                                                                                                                                                                                                                                                           |
| **值域：**        | `time:Instant`                                                                                                                                                                                                                                                                                                                         |
| **使用说明：**   | 使用 `time:hasEnd` 属性将蕴涵 `dcterms:temporal` 属性的值是 \[OWL-TIME\] 中 `time:TemporalEntity` 类的成员。在本情境下，这可以被认为暗示 `dcterms:PeriodOfTime` 等价于子类 `time:ProperInterval` |

（注）

`time:hasEnd` 的值是一个 `time:Instant`，其位置有若干选项可用。尤其可以表达不使用常规格里高利历的时间，例如地质和考古时期，以及以时间线上的数值位置给出的时间。

### 6.16 类：Location（位置）

（注）

该类是在 DCAT 2 中在此情境下新增的。

下列属性是本类特有的：geometry（几何）、bounding box（包围盒）、centroid（质心）。

说明这些选项用于数据集空间覆盖范围的示例见 10.2"空间属性"。

|             |                                                                                                                                                                                                                                                                                                                    |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `dcterms:Location`                                                                                                                                                                                                                                                   |
| **定义：** | 空间区域或具名地点。 |
| **使用说明：** | 对于详尽的几何（即一组表示相关地理区域顶点坐标），*应当*使用属性 `locn:geometry` \[LOCN\]。对于划定某空间区域范围的地理包围盒，*应当*使用属性 `dcat:bbox`。对于空间区域的地理中心或其他特征点，*应当*使用属性 `dcat:centroid`。 |

#### 6.16.1 属性：geometry（几何）

（注）

该属性是在 DCAT 2 中在此情境下新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `locn:geometry`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **定义：**   | 将一个空间事物 \[SDW-BP\] 与相应的几何关联起来。                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **值域：**        | `locn:Geometry`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **使用说明：**   | 该属性的值域（`locn:Geometry`）允许任何类型的几何规范。例如，几何可以由字面量编码（如 WKT（`geosparql:wktLiteral`）\[GeoSPARQL\]），也可以由类表示（如 `geosparql:Geometry` 或其任意子类）\[GeoSPARQL\]。 |

#### 6.16.2 属性：bounding box（包围盒）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                       |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:bbox`                                                                                                                                                                                                                                                                                                                        |
| **定义：**   | 某空间事物的地理包围盒 \[SDW-BP\]。                                                                                                                                                                                                                                                    |
| **值域：**        | `rdfs:Literal`                                                                                                                                                                                                                                                                                                        |
| **使用说明：**   | 该属性的值域（`rdfs:Literal`）是有意设为通用的，目的是允许不同的几何字面量编码。例如，几何可以编码为 WKT 字面量（`geosparql:wktLiteral` \[GeoSPARQL\]）。 |

（注）

WKT 编码支持以 WGS84 之外的其他坐标参照系表达的地理空间位置。

#### 6.16.3 属性：centroid（质心）

（注）

该属性是在 DCAT 2 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                       |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `dcat:centroid`                                                                                                                                                                                                                                                                                                                |
| **定义：**   | 某空间事物的地理中心（质心）\[SDW-BP\]。                                                                                                                                                                                                                                               |
| **值域：**        | `rdfs:Literal`                                                                                                                                                                                                                                                                                                        |
| **使用说明：**   | 该属性的值域（`rdfs:Literal`）是有意设为通用的，目的是允许不同的几何字面量编码。例如，几何可以编码为 WKT 字面量（`geosparql:wktLiteral` \[GeoSPARQL\]）。 |

（注）

WKT 编码支持以 WGS84 之外的其他坐标参照系表达的地理空间位置。

### 6.17 类：Checksum（校验和）

（注）

该类是在 DCAT 3 中新增的。

下列属性是本类特有的：algorithm（算法）、checksum value（校验值）。

|             |                                                                                                                                                                                                                                                                                                                    |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 类：**  | `spdx:Checksum`                                                                                                                                                                                                                                                   |
| **定义：** | 校验和是一个可用于检查文件内容完整性的值。对文件内容的哪怕很小改动都会改变其校验和。该类允许表示各种校验和与密码学消息摘要算法的结果 \[SPDX\]。 |
| **使用说明：** | 校验和包括算法（`spdx:algorithm`）和值（`spdx:checksumValue`），用于验证文件完整性，以确保在传输或存储中没有发生错误。                                           |

#### 6.17.1 属性：algorithm（算法）

（注）

该属性是在 DCAT 3 中新增的。

|               |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|---------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `spdx:algorithm`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **定义：**   | 标识用于产生所述校验和（subject Checksum）的算法 \[SPDX\]。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **域：**       | `spdx:Checksum`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **值域：**        | `spdx:ChecksumAlgorithm` 类的个体集合。                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **使用说明：**   | \[SPDX\] 2.2 版为以下算法定义了个体：MD2、MD4、MD5、MD6、SHA-1、SHA-224、SHA-256、SHA-384、SHA-512。 |

#### 6.17.2 属性：checksum value（校验值）

（注）

该属性是在 DCAT 3 中新增的。

|               |                                                                                                                                                        |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RDF 属性：** | `spdx:checksumValue`                                                                                  |
| **定义：**   | checksumValue 属性提供使用特定算法产生的小写十六进制编码摘要值 \[SPDX\]。 |
| **域：**       | `spdx:Checksum`                                                                                                                     |
| **值域：**        | `xsd:hexBinary`                                                                                      |
## 7. 逆属性的使用

第 6 节"词汇表规范"中描述的属性有意不包含逆属性（inverse property），目的是确保在不使用 OWL 推理的系统中也能保证互操作性。

然而，考虑到某些用例需要逆属性，DCAT 对其提供支持，但要求它们*可以*仅在第 6 节所述属性之外额外使用，且*不得*用于替代它们。

下表列出 DCAT 支持的逆属性。

| **属性**                                                        | **逆属性**                                                                                                                           |
|-----------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| `dcat:prev`                      | `dcat:next`                                                                                                                       |
| `dcat:previousVersion`   | `dcat:nextVersion`                                                                                                                |
| `dcat:distribution`           | `dcat:isDistributionOf`                                                                                                           |
| `dcterms:hasPart`                | `dcterms:isPartOf`         |
| `dcat:resource`                   | `dcat:inCatalog`                                                                                                                  |
| `dcterms:replaces`               | `dcterms:isReplacedBy` |
| `dcterms:isReferencedBy` | `dcterms:references`     |
| `dcat:hasVersion`             | `dcat:isVersionOf`                                                                                                                |
| `dcat:inSeries`                  | `dcat:seriesMember`                                                                                                               |
| `foaf:primaryTopic`           | `foaf:isPrimaryTopicOf`                                                       |
| `prov:wasGeneratedBy`     | `prov:generated`                                                                       |

## 8. 可解引用标识符

*本节为非规范性内容。*

科学与数据提供者社区对出版物、作者和数据使用多种不同的标识符。DCAT 主要依赖持久的 HTTP IRI 作为使标识符可付诸行动（actionable）的有效方式。值得注意的是，相当多的标识符方案可以编码为可解引用的 HTTP IRI，其中一些还会返回机器可读的元数据（例如 DOI \[ISO-26324\] 和 ORCID）。尽管如此，数据提供者仍可能需要引用遗留标识符、非 HTTP 可解引用标识符、本地铸造或第三方提供的标识符。在这些情况下，\[DCTERMS\] 和 \[VOCAB-ADMS\] 可以派上用场。

属性 `dcterms:identifier` 显式指示 HTTP IRI 以及遗留标识符。在以下示例中，`dcterms:identifier` 标识一个数据集，但它同样可以用于任何类型的资源。

[示例 13]

``` nohighlight
<https://dcat.example.org/id> a dcat:Dataset;
  dcterms:identifier "https://dcat.example.org/id"^^xsd:anyURI ;
  .
```

当资源没有 HTTP 可解引用的 ID 时，可以使用代理可解引用 IRI。例如，在示例 14 中，`dcat.example.org/proxyid` 是 `id` 的代理。

[示例 14]

``` nohighlight
<https://dcat.example.org/proxyid> a dcat:Dataset;
  dcterms:identifier "id"^^xsd:string ;
  .
```

属性 `adms:identifier` \[VOCAB-ADMS\] 可以表达其他本地铸造的标识符或外部标识符，如用于创作作品的 DOI、ELI、arΧiv，以及用于作者、出版者等行为者的 ORCID、VIAF、ISNI，前提是这些标识符全局唯一且稳定。

示例 15 使用 `adms:schemaAgency` 和 `dcterms:creator` 表示定义标识符方案的权威机构（示例中为 DOI 基金会）；当权威机构没有关联的 IRI 时使用 `adms:schemaAgency`。CrossRef 与 DataCite 的显示指南建议将 DOI 以完整 URL 链接形式显示，即 `https://doi.org/10.xxxx/xxxxx/`。

[示例 15]

``` nohighlight
<https://dcat.example.org/id> a dcat:Dataset;
  adms:identifier  <https://dcat.example.org/iddoi> ;
  dcterms:publisher <https://dcat.example.org/PoelenJorritH> ;
  .

<https://dcat.example.org/iddoi> a adms:Identifier ;
  # reading https://www.w3.org/TR/skos-reference/#notations more than one skos:notation can be set
  skos:notation "https://doi.org/10.5281/zenodo.1486279"^^xsd:anyURI;
  # the authority/agency defining the identifier scheme, used if the agency has no IRI
  adms:schemaAgency "International DOI Foundation" ;
  # the authority/agency defining the identifier scheme, used if the agency has IRI
  dcterms:creator  ex:InternationalDOIFundation ;
  .

ex:InternationalDOIFundation a foaf:Organization ;
  rdfs:label "International DOI Foundation" ;
  foaf:homepage <https://www.doi.org/> ;
  .

<https://dcat.example.org/PoelenJorritH> a foaf:Person;
  foaf:name "Jorrit H. Poelen" ;
  adms:identifier <https://dcat.example.org/PoelenJorritHID> ;
  .

<https://dcat.example.org/PoelenJorritHID> a adms:Identifier;
  skos:notation "https://orcid.org/0000-0003-3138-4118"^^xsd:anyURI ;
  # the authority/agency defining the identifier scheme, used if the agency has no IRI
  adms:schemaAgency "ORCID" ;
  .
```

示例 15 并未表示负责分配和维护使用该方案的标识符的权威机构（如 Zenodo），因为指名注册方有悖于 DOI 的哲学：子空间被从注册它的组织中抽象出来，其优势在于当组织变更、或该子空间的责任移交给他人时，DOI 不会改变。示例 15 展示了为数据集创建者本地铸造的标识符（如 `https://dcat.example.org/PoelenJorritHID`）及其对应的 ORCID 标识符（如 `https://orcid.org/0000-0003-3138-4118`）。

当 HTTP 可解引用的 ID 返回该数据集的 RDF/OWL 描述时，可以考虑使用 `owl:sameAs`。例如：

[示例 16]

``` nohighlight
<https://dcat.example.org/id3> a dcat:Dataset;
  ...
  owl:sameAs <https://doi.org/10.5281/zenodo.1486279> ;
  .
```

当以媒体类型 `text/turtle` 解引用时，`https://doi.org/10.5281/zenodo.1486279` 会返回该数据集的一个 \[SCHEMA-ORG\] 描述，从而可以动态地丰富 `https://dcat.example.org/id` 所提供的描述。

（注）

数据集的标识符应遵循 \[DWBP\] 第 8.7 节"数据标识符"中的最佳实践。

在 DCAT 中区分数据集的主标识符与替代（或遗留）标识符的需求曾作为一项要求提出。但这在很大程度上是特定于应用的，更适合在 DCAT 档案中处理，而不是强制规定一种通用方法。

视应用情境而定，可以采用诸如"DCAT-AP：如何管理重复项？"之类的具体指引，来区分权威数据集与由第三方目录采集的数据集。

### 8.1 指明常见标识符类型

如果标识符不是 HTTP 可解引用的，为了互操作性，常见标识符类型可以用作 RDF 数据类型 \[RDF11-CONCEPTS\] 或自定义的 OWL 数据类型 \[OWL2-SYNTAX\]，参见示例 17 中的 `ex:type`。

[示例 17]

``` nohighlight
<https://dcat.example.org/id4> a dcat:Dataset;
  ...
  adms:identifier <https://dcat.example.org/sid> .

<https://dcat.example.org/sid5> rdf:type adms:Identifier ;
  # the actual id
  skos:notation "PA 1-060-815"^^ex:type ;
  # Human readable schema agency
  adms:schemaAgency "US Copyright Office" ;
  dcterms:issued "2001-09-12"^^xsd:date ;
  .
```

如果使用的是已注册的 IRI 类型（按照 \[RFC3986\] 第 3.1 节"方案"），则标识符方案已是 IRI 的一部分；因此在"type"中另行指明标识符方案是冗余的。例如，DOI 已作为 `info` IRI 方案中的一个命名空间注册 \[IANA-URI-SCHEMES\]（见 DOI FAQ 第 11 条），因此按照 \[RFC3986\]，它应按示例 18 编码。

[示例 18]

``` nohighlight
<https://dcat.example.org/sid6> rdf:type adms:Identifier ;
  # the actual id
  skos:notation "info:doi/10.1109/5.771073"^^xsd:anyURI .
```

否则，标识符方案的常见类型示例（arXiv 等）在 DataCite 模式 \[DataCite\] 和 FAIRsharing 注册库中有定义。

## 9. 许可与权利声明

*本节为非规范性内容。*

为资源的访问和再利用条件选择恰当的表达方式可能相当复杂。实现者在决定被描述资源适用何种条件之前，应始终寻求法律意见。

本规范区分三种主要情形：其一，声明与某一显式声明为"许可"的资源相关联；其二，声明与仅表示访问权限的资源相关联；其三，涵盖所有其他情形——即不涉及许可条件和/或访问权限的声明（如版权声明）。

（注）

许可条件与访问权限的规定分别符合 \[DWBP\] 的最佳实践 4（"提供数据许可信息"）和 22（"对不可用数据提供说明"）。

针对这些场景，建议使用属性 `dcterms:rights` 及其子属性 `dcterms:license` 和 `dcterms:accessRights`。更准确地说：

1.  使用 `dcterms:license` 指涉许可；

    （注）

    为保证互操作性，建议使用知名许可的规范 IRI，例如知识共享（Creative Commons）所定义的那些。

2.  使用 `dcterms:accessRights` 表达仅涉及访问权限的声明（例如，数据是任何人都可以访问，还是仅经授权方可访问）；

    （注）

    访问权限也可以用代码表/分类体系表达。示例包括 \[DCAT-AP\] 所用的访问权限代码表 \[EUV-AR\] 以及 Eprints Access Rights Vocabulary Encoding Scheme。

3.  使用 `dcterms:rights` 表达所有其他类型的权利声明——即未被 `dcterms:license` 和 `dcterms:accessRights` 涵盖的声明，例如版权声明。

    （注）

    一种基于并扩展 \[DCTERMS\] 的更精致的权利表达方法由开放数据权利声明词汇表（ODRS）\[ODRS\] 提供，它定义了用于指定版权声明和版权通知等的属性。

[示例 19]：许可、访问权限与版权声明

以下示例关于一个公开可用（无访问限制）的数据集，其分发采用标准许可发布——即知识共享署名（CC-BY）4.0 许可。访问权限使用 \[EUV-AR\] 代码表指定。属性 `dcterms:rights` 用于版权声明，该声明以文本描述给出，使用属性 `rdfs:label`（遵循都柏林核心用户指南）。

```
ex:ds7890 a dcat:Dataset ;
# other dataset properties...
  dcterms:accessRights 
    <http://publications.europa.eu/resource/authority/access-right/PUBLIC> ;
  dcterms:rights [ a dcterms:RightsStatement ;
    rdfs:label "© 2021 ACME Inc."@en
  ] ;
  dcat:distribution [ a dcat:Distribution ;
# other distribution properties...
    dcterms:license <https://creativecommons.org/licenses/by/4.0/>
  ] ;
.
```

最后，在权利以 ODRL 政策表达的特定情形下，建议使用 `odrl:hasPolicy` 属性作为从编目资源或分发的描述到该 ODRL 政策的链接。

（注）

开放数字权利语言（ODRL）是一种政策表达语言，为表示关于内容和服务使用（即许可、禁止和义务）的语句提供灵活且可互操作的信息模型 \[ODRL-MODEL\]、词汇表 \[ODRL-VOCAB\] 和编码机制。

[示例 20]：ODRL 政策

本示例展示如何对一个使用规则非常特定的数据集使用 \[ODRL-VOCAB\]。在此情形下，可以读取数据并可以创建衍生作品，但不允许对该数据集进行商业使用。此外，在获得许可之前必须先注册。

```
ex:ds4242 a dcat:Dataset ;
# other dataset properties...
  dcat:distribution [ a dcat:Distribution ;
# other distribution properties...
    odrl:hasPolicy [ a odrl:Policy ;
      odrl:permission [ a odrl:Permission ;
        odrl:action ( 
          <http://www.w3.org/ns/odrl/2/read>
          <http://www.w3.org/ns/odrl/2/derive> 
        ) 
      ];
      odrl:prohibition [ a odrl:Prohibition ;
        odrl:action <http://creativecommons.org/ns#CommercialUse>
      ] ;
      odrl:obligation [ a odrl:Duty ;
        odrl:action <https://schema.org/RegisterAction> 
      ];
    ] ;
  ] ;
.
```

上面的示例并未显式定义 ODRL 资产（Asset），因此按照 \[ODRL-MODEL\] 第 2.2.3 节"目标政策属性"，假定外层被标识的实体是该政策的主语。此外，上面的示例遵循 \[ODRL-MODEL\] 第 2.7.1 节"紧凑政策"所规定的 ODRL 紧凑政策规则。
## 10. 时间与空间

*本节为非规范性内容。*

### 10.1 时间属性

可以使用 DCAT 描述资源的五个时间属性。

1.  资源的发布时间使用 `dcterms:issued` 给出。取值通常编码为 `xsd:date`。
2.  资源的修订或更新时间使用 `dcterms:modified` 给出。取值通常编码为 `xsd:date`。
3.  资源的更新计划使用 `dcterms:accrualPeriodicity` 指示。取值应来自受控词汇表，例如都柏林核心集合描述频率词汇表。
4.  数据集内条目的最小时间间隔使用 `dcat:temporalResolution` 给出。取值编码为 `xsd:duration`。更新计划与时间分辨率可以组合使用，以支持对不同类型时间序列数据的描述，如下所示。
5.  数据集的时间跨度使用 `dcterms:temporal` 给出。取值是一个 `dcterms:PeriodOfTime`。6.15"类：Period of Time（时间段）"推荐了若干表达 `dcterms:PeriodOfTime` 细节的选项。其示例如下。

[示例 21]：每日发布的 15 分钟时间序列

``` nohighlight
ex:ds913
  a dcat:Dataset ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/daily> ;
  dcat:temporalResolution "PT15M"^^xsd:duration ;
.
```

[示例 22]：每小时数据即时发布

``` nohighlight
ex:ds782
  a dcat:Dataset ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/continuous> ;
  dcat:temporalResolution "PT1H"^^xsd:duration ;
.
```

[示例 23]：以闭区间表示的时间覆盖范围

``` nohighlight
ex:ds257 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2016-03-04"^^xsd:date ;
    dcat:endDate   "2018-08-05"^^xsd:date ;
  ] .
```

[示例 24]：以闭区间表示的时间覆盖范围，使用 time:ProperInterval

以下数据集规范等价于示例 23 中的规范，但使用 \[OWL-TIME\]：

``` nohighlight
ex:ds348 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime , time:ProperInterval ;
    time:hasBeginning [ a time:Instant ;
      time:inXSDDate "2016-03-04"^^xsd:date ;
    ] ;
    time:hasEnd [ a time:Instant ;
      time:inXSDDate "2018-08-05"^^xsd:date ;
    ] ;
  ] .
```

[示例 25]：以使用 gYear 的恰当区间表示的时间覆盖范围

``` nohighlight
ex:ds429 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime , time:ProperInterval ;
    time:hasBeginning [ a time:Instant ;
      time:inXSDgYear "1914"^^xsd:gYear ;
    ] ;
    time:hasEnd [ a time:Instant ;
      time:inXSDgYear "1939"^^xsd:gYear ;
    ] ;
  ] .
```

[示例 26]：地质数据集的时间覆盖范围

``` nohighlight
ex:ds850 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime , time:ProperInterval ;
    time:hasBeginning [ a time:Instant ;
      time:inTimePosition [ a time:TimePosition ;
        time:hasTRS <http://resource.geosciml.org/classifier/cgi/geologicage/ma> ;
        time:numericPosition "541.0"^^xsd:decimal ;
      ] ;
    ] ;
    time:hasEnd [ a time:Instant ;
      time:inTimePosition [ a time:TimePosition ;
        time:hasTRS <http://resource.geosciml.org/classifier/cgi/geologicage/ma> ;
        time:numericPosition "251.902"^^xsd:decimal ;
      ] ;
    ] ;
  ] .
```

[示例 27]：以开区间表示的时间覆盖范围（无结束日期）

``` nohighlight
ex:ds127 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2016-03-04"^^xsd:date ;
  ] .
```

[示例 28]：以开区间表示的时间覆盖范围（无起点）

``` nohighlight
ex:ds586 a dcat:Dataset ;
  dcterms:temporal [ a dcterms:PeriodOfTime , time:ProperInterval ;
    time:hasEnd [ time:inXSDDate "2018-08-05"^^xsd:date ] ;
  ] .
```

### 10.2 空间属性

可以使用 DCAT 描述数据集的两个空间属性。

1.  数据集内条目的最小空间间隔使用 `dcat:spatialResolutionInMeters` 给出。取值为一个十进制数。

    示例 3 中给出了 `dcat:spatialResolutionInMeters` 的使用示例。

2.  数据集的空间跨度使用 `dcterms:spatial` 给出。取值是一个 `dcterms:Location`。6.16"类：Location（位置）"推荐了若干表达 `dcterms:Location` 细节的选项。

    其示例如下。

（注）

以下示例建立在 \[SDW-BP\]（特别是第 12.2.2 节"几何与坐标参照系"）所含相关示例的基础上。

在这些示例中，对于属性 `locn:geometry`、`dcat:bbox` 和 `dcat:centroid`，几何始终以 WKT 指定。按照 \[GeoSPARQL\]，当省略 CRS 规范时，意味着使用默认 CRS——即 CRS84（对应 WGS84，但轴序为经度/纬度）。

关于坐标参照系和几何编码的更多细节，请读者参阅 \[SDW-BP\]，特别是以下各节：

-   第 9 节"坐标参照系（CRS）"
-   第 12.2.2 节"几何与坐标参照系"

[示例 29]：以多边形表示的空间覆盖范围

一个空间覆盖范围对应于阿姆斯特丹安妮·弗兰克之家（Anne Frank's house）的数据集，以多边形指定（坐标参照系为 CRS84）。

``` nohighlight
<AnneFrank_0> a dcat:Dataset ;
  dcterms:spatial [
    a dcterms:Location ;
    locn:geometry """POLYGON ((
      4.8842353 52.375108 , 4.884276 52.375153 ,
      4.8842567 52.375159 , 4.883981 52.375254 ,
      4.8838502 52.375109 , 4.883819 52.375075 ,
      4.8841037 52.374979 , 4.884143 52.374965 ,
      4.8842069 52.375035 , 4.884263 52.375016 ,
      4.8843200 52.374996 , 4.884255 52.374926 ,
      4.8843289 52.374901 , 4.884451 52.375034 ,
      4.8842353 52.375108
    ))"""^^geosparql:wktLiteral ;
  ] .
```

[图：以几何指定的空间覆盖范围的地图预览，图见原文档]

[示例 30]：以多边形表示的空间覆盖范围，使用特定 CRS

与示例 29 相同的数据集，但多边形的坐标使用荷兰国家 CRS——EPSG:28992（"Amersfoort / RD New"）指定。

``` nohighlight
<AnneFrank_1> a dcat:Dataset ;
  dcterms:spatial [
    a dcterms:Location ;
    locn:geometry """<http://www.opengis.net/def/crs/EPSG/0/28992> POLYGON ((
      120749.725 487589.422 , 120752.55 487594.375  ,
      120751.227 487595.129 , 120732.539 487605.788 ,
      120723.505 487589.745 , 120721.387 487585.939 ,
      120740.668 487575.07  , 120743.316 487573.589 ,
      120747.735 487581.337 , 120751.564 487579.154 ,
      120755.411 487576.96  , 120750.935 487569.172 ,
      120755.941 487566.288 , 120764.369 487581.066 ,
      120749.725 487589.422
    ))"""^^geosparql:wktLiteral ;
  ] .
```

[示例 31]：以质心表示的空间覆盖范围

与示例 29 相同的数据集，但空间覆盖范围使用安妮·弗兰克之家的质心/代表点指定。

``` nohighlight
<AnneFrank_2> a dcat:Dataset ;
  dcterms:spatial [
    a dcterms:Location ;
    dcat:centroid "POINT(4.88412 52.37509)"^^geosparql:wktLiteral ;
  ] .
```

[图：以质心指定的空间覆盖范围的地图预览，图见原文档]

[示例 32]：以包围盒表示的空间覆盖范围

荷兰邮政地址数据集，其空间覆盖范围（荷兰）以包围盒指定。

``` nohighlight
ex:Dutch-postal a dcat:Dataset ;
  dcterms:title "Adressen"@nl ;
  dcterms:title "Addresses"@en ;
  dcterms:description """INSPIRE Adressen afkomstig uit de basisregistratie Adressen,
                   beschikbaar voor heel Nederland"""@nl ;
  dcterms:description """INSPIRE addresses derived from the Addresses base registry,
                   available for the Netherlands"""@en ;
  dcat:theme <http://inspire.ec.europa.eu/theme/ad> ;
  dcterms:spatial [
    a dcterms:Location ;
    dcat:bbox """POLYGON((
      3.053 47.975 , 7.24  47.975 ,
      7.24  53.504 , 3.053 53.504 ,
      3.053 47.975
    ))"""^^geosparql:wktLiteral ;
  ] .
```

[图：以包围盒指定的空间覆盖范围的地图预览，图见原文档]

## 11. 版本管理

*本节为非规范性内容。*

*版本*（version）的概念常被用作一个通用术语，表示某资源与其派生资源之间的某种关系。示例包括修订、版本（editions）、改编和翻译。

本节专门聚焦于如何使用 DCAT 来描述由修订——即作为资源生命周期一部分对资源所做的变更——所产生的版本。

为此，DCAT 建立在既有词汇表之上，特别是 \[PAV\] 本体的版本管理组件，以及 \[DCTERMS\]、\[OWL2-OVERVIEW\] 和 \[VOCAB-ADMS\] 的相关术语。

需要注意，版本管理可应用于任何 DCAT 的一等公民（first-class citizen）资源，包括目录、目录记录、数据集、分发。

另请注意，下文所述 DCAT 方法旨在与特定类型资源（例如 \[OWL2-OVERVIEW\] 为本体提供了一组版本管理属性）以及特定领域和社区中已使用的方法互补。关于 DCAT 版本管理方法与其他词汇表方法的比较，见 11.4"版本管理的互补方法"。

（注）

版本的概念与社区实践、数据管理策略和既有工作流密切相关。何时以及为何发布新版本由数据提供者决定。出于这一原因，DCAT 不提供关于资源变更何时应转变为新发布的定义或规则，而是参考 \[DWBP\]（第 8.6 节"数据版本管理"和第 8.7 节"数据标识符"）作为指引。

### 11.1 版本间的关系

DCAT 支持以下几类版本之间的关系：

1.  指示版本链与版本层次（版本历史）的关系。
2.  指示某版本是否被另一版本取代/废弃的关系。

#### 11.1.1 版本链与版本层次

DCAT 定义了描述版本历史的特定属性，与 \[PAV\] 中相应属性对齐：

-   `dcat:previousVersion`（等价于 `pav:previousVersion`）

-   `dcat:hasVersion`（等价于 `pav:hasVersion`）；

-   `dcat:hasCurrentVersion`（等价于 `pav:hasCurrentVersion`，且为 `dcat:hasVersion` 的子属性）。

属性 `dcat:previousVersion` 用于构建一个版本链，可以从给定版本向后导航至第一个版本。这反映了最典型的用例——即在目录中将作为不同资源发布的各版本链接起来。

此外，属性 `dcat:hasVersion` 可用于指定版本层次，将一个抽象资源链接到其各版本。

如有需要，版本层次可以由特定属性进一步描述。更准确地说，属性 `dcat:hasCurrentVersion` 将一个抽象资源链接到对应于内容当前版本的快照，而属性 `dcat:isVersionOf`（`dcat:hasVersion` 的逆属性）则提供从某版本回链到抽象资源的可能（关于该属性的使用，见第 7 节"逆属性的使用"）。

（注）

关于如何使用 DCAT 指定资源状态，见 11.3"资源生命周期"。

注意，分别指定版本链和版本层次所需的属性仅为 `dcat:previousVersion` 和 `dcat:hasVersion`。是否使用其他属性取决于相关用例的需求。

以下示例复用 \[DWBP\] 第 8.6 节"数据版本管理"中的示例，并加以修订，以展示如何使用本节所述属性在公交站点数据集上指定版本链与版本层次。

[示例 33]：MyCity 公交站点数据集的版本历史

MyCity 公交站点数据集在公交站点列表发生变化时更新。各版本被保留，以保存给定时间点上可用公交站点的历史记录。一个抽象数据集用于指向包含最新公交站点列表的版本。

在图 5 中，IRI 为 `mycity-bus:stops` 的资源是抽象资源，始终对应于 MyCity 公交站点数据集的最新版本，而其他资源对应于它的特定版本。当前版本是 IRI 为 `mycity-bus:stops-2015-12-07` 的资源。

[图：MyCity 公交站点数据集的版本链与版本层次，图见原文档]

对应的 \[Turtle\] 表示：

```
mycity-bus:stops a dcat:Dataset ;
  ...
  dcat:hasVersion mycity-bus:stops-2015-01-01 ,
    mycity-bus:stops-2015-05-05 ,
    mycity-bus:stops-2015-12-07 ;
  dcat:hasCurrentVersion mycity-bus:stops-2015-12-07 ;
.

mycity-bus:stops-2015-01-01 a dcat:Dataset ;
  ...
  dcat:isVersionOf mycity-bus:stops ;
.

mycity-bus:stops-2015-05-05 a dcat:Dataset ;
  ...
  dcat:previousVersion mycity-bus:stops-2015-01-01 ;
  dcat:isVersionOf mycity-bus:stops ;
.

mycity-bus:stops-2015-12-07 a dcat:Dataset ;
  ...
  dcat:previousVersion mycity-bus:stops-2015-05-05 ;
  dcat:isVersionOf mycity-bus:stops ;
.
```

#### 11.1.2 被其他版本取代的版本

另一类关系涉及给定版本是否取代/废弃另一版本。为此，DCAT 复用 \[DCTERMS\] 的相关属性，即 `dcterms:replaces`，以及其逆属性 `dcterms:isReplacedBy`（在需要提供回链时使用）。

值得注意，这些属性本身并不表示一个版本链——即一个版本未必取代其紧邻的前一版本。

以下示例复用示例 33 中对 MyCity 公交站点数据集的描述，以展示如何在 DCAT 中指定被取代的版本。

[示例 34]：MyCity 公交站点数据集的被取代版本

```
mycity-bus:stops-2015-01-01 a dcat:Dataset ;
  ...
  dcat:isVersionOf mycity-bus:stops ;
.

mycity-bus:stops-2015-05-05 a dcat:Dataset ;
  ...
  dcat:previousVersion mycity-bus:stops-2015-01-01 ;
  dcat:isVersionOf mycity-bus:stops ;
  dcterms:replaces mycity-bus:stops-2015-01-01 ;
.

mycity-bus:stops-2015-12-07 a dcat:Dataset ;
  ...
  dcat:previousVersion mycity-bus:stops-2015-05-05 ;
  dcat:isVersionOf mycity-bus:stops ;
  dcterms:replaces mycity-bus:stops-2015-05-05 ;
.
```

### 11.2 版本信息

除前一节所示关系外，带版本号的资源还可以关联附加信息，例如描述其与原始资源的差异（版本"增量"）、版本标识符和发布日期。

为此，DCAT 使用以下属性：

-   `dcat:version`（等价于 \[PAV\] 的 `pav:version`），用于版本名称/标识符；

-   \[DCTERMS\] 的 `dcterms:issued`，用于版本发布日期；

-   \[VOCAB-ADMS\] 的 `adms:versionNotes`，用于对变更的文本描述，包括与该资源前一版本的向后兼容性问题。

（注）

DCAT 不规定如何指定版本名称/标识符，而是参考 \[DWBP\] 的"最佳实践 7：提供版本指示符"作为指引。

以下示例复用 \[DWBP\] 的"最佳实践 7：提供版本指示符"中的示例，以展示如何在 DCAT 中指定版本信息。

[示例 35]：MyCity 公交站点数据集的第一个版本

```
mycity-bus:stops-2015-01-01
  a dcat:Dataset ;
  dcterms:title "Bus stops of MyCity" ;
  ...
  dcterms:issued "2015-01-01"^^xsd:date ;
  ...
  dcat:version "1.0" ;
  adms:versionNotes "First version of the bus stop dataset."@en ;
.
```

### 11.3 资源生命周期

资源的生命周期是与版本管理正交、有时又紧密相关的一个方面。资源沿其生命周期的演化（从构思，到创建和发布）可能产生新版本，尽管并非总是如此（例如，在设有审批工作流的情况下，若无需修订，资源可能不会发生任何变更）。类似地，新版本的创建未必导致状态变更（例如，当变更不重大，和/或在仍在开发中的资源上实施时）。此外，当资源因修订（纠正错误、新增内容等）而被取代时，它可能被移至不同的生命周期状态（例如已弃用或已撤回）。

值得注意的是，资源相对于其生命周期的状态本身往往是重要信息，无论从数据提供者还是数据消费者的视角。对数据消费者而言，了解某资源是否仍在开发、是否已弃用或已撤回（在这些情况下，是否有可用的新版本）很重要。对数据提供者而言，用其在生命周期中的状态来标记资源，对于正确管理数据管理工作流是基础性的。例如，资源在发布前可能需要稳定，并可能被标记为已批准和/或已注册。最后，除资源的实际状态外，另一个有用信息是资源*何时*移至不同状态（例如何时被创建、评审、接受、发布）。

与版本管理一样，资源生命周期取决于社区实践、数据管理策略和既有工作流。此外，不同资源类型（如数据集与目录记录）可能有不同的生命周期状态。

对于生命周期状态的指定，DCAT 使用属性 `adms:status` \[VOCAB-ADMS\]，以及适当的 \[DCTERMS\] 时间相关属性（`dcterms:created`、`dcterms:dateSubmitted`、`dcterms:dateAccepted`、`dcterms:dateCopyrighted`、`dcterms:issued`、`dcterms:modified`、`dcterms:valid`）。但 DCAT 不规定使用任何特定的一组生命周期状态，而是参考适合相关应用场景的既有标准和社区实践。

（注）

生命周期状态的示例包括：

-   ISO 条目注册标准 \[ISO-19135\] 中定义的状态（已接受/未接受、已弃用、实验性、已保留、已退役、稳定、已提交、已被取代、有效/无效）。
-   \[ISO-19115\] 中定义的进度代码（已接受、已完成、已弃用、最终、历史档案、未接受、过时、进行中、待定、已计划、已提议、必需、已退役、已被取代、暂定、开发中、有效、已撤回）。
-   \[DCAT-AP\] 所用的 ADMS 状态词汇表 \[ADMS-SKOS\]，包含四种状态：已完成、已弃用、开发中和已撤回。
-   来自欧盟词汇表注册库的数据集状态 \[EUV-DS\] 和概念状态 \[EUV-CS\] 词汇表。

英国政府关联数据注册库项目 \[UKGOVLD-REG\] 提供了一个示例，说明 \[ISO-19135\] 中定义的生命周期状态如何连同状态转换准则一起在注册库中使用。

### 11.4 版本管理的互补方法

DCAT 版本管理方法可与既有版本管理实践共存——例如特定社区、领域和资源类型中所用的实践。

例如，下表展示了 DCAT 版本管理属性与最常用于指定类似概念的词汇表之间的对应关系，即用于本体的 OWL、\[DCTERMS\] 和 \[PROV-O\]。

| **DCAT**                                                               | **OWL**                | **\[DCTERMS\]**                                                                               | **\[PROV-O\]**                        |
|--------------------------------------------------------------------|--------------------|---------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| `dcat:hasVersion`                |                    | `dcterms:hasVersion`   | `prov:generalizationOf` |
| `dcat:isVersionOf`             |                    | `dcterms:isVersionOf` | `prov:specializationOf`    |
| `dcat:hasCurrentVersion` | `owl:versionIRI`   |                                                                                                                                 |                                                                              |
| `dcat:previousVersion`      | `owl:priorVersion` |                                                                                                                                 | `prov:wasRevisionOf`          |
| `dcat:version`                       | `owl:versionInfo`  |                                                                                                                                 |                                                                              |

DCAT、OWL、\[DCTERMS\] 和 \[PROV-O\] 中相似（但不等价）的版本管理属性

注意，对应并不意味着等价。这些属性的范围和语义不同，因此它们可以互补但不能相互替代。特别是，OWL 属性用于可被类型化为 `owl:Ontology` 的资源，而 \[DCTERMS\] 的属性使用非常宽泛的*版本*概念（包括版本和改编）。另一方面，DCAT 版本管理属性用于目录中的任何资源，并使用非常特定的*版本*概念，如第 11 节"版本管理"引言所述。最后，\[PROV-O\] 的属性 `prov:wasRevisionOf` 虽在语义上与 `dcat:previousVersion` 相似，但并未明确用于构建版本链，而 `prov:generalizationOf` 和 `prov:specializationOf` 在语义上分别比其子属性 `dcat:hasVersion` 和 `dcat:isVersionOf` 更宽泛。

以下示例展示如何互补地使用 DCAT 和 OWL 对 \[VOCAB-DCAT-2\] 进行版本管理。

[示例 36]：使用 DCAT 和 OWL 对 DCAT 3 进行版本管理

```
<http://www.w3.org/ns/dcat> a owl:Ontology , dcat:Dataset ;
  owl:versionInfo "3" ;
  dcat:version "3" ;
  owl:versionIRI <http://www.w3.org/ns/dcat3> ;
  dcat:hasCurrentVersion <http://www.w3.org/ns/dcat3> ;
  owl:priorVersion <http://www.w3.org/ns/dcat2> ;
  dcat:previousVersion <http://www.w3.org/ns/dcat2> ;
  dcat:hasVersion <http://www.w3.org/ns/dcat2014> ,
    <http://www.w3.org/ns/dcat2> ,
    <http://www.w3.org/ns/dcat3> ;
.
```
## 12. 数据集系列

*本节为非规范性内容。*

"数据集系列"指以某种方式相互关联、但单独发布的数据。例如按年份和/或国家拆分的预算数据，而不是在单一数据集中提供。

数据集系列在 \[ISO-19115\] 中定义为"共享共同特征的数据集集合……"。但其使用并不限于地理空间数据，尽管在其他领域它们可能有不同名称（如时间序列、数据切片）且定义或严或宽（参见 \[VOCAB-DATA-CUBE\] 中"数据集切片"的概念）。

将数据集归组为系列的原因和标准多种多样，可能与数据特征、发布过程及其典型使用方式等相关。例如，体量庞大的数据（如地理空间数据）通过拆分为较小的数据集更容易处理（无论对数据提供者还是数据消费者）。另一个例子是按年度发布的数据，通常作为单独的数据集发布，而不是将新数据追加到系列中的第一个数据集。

由于各领域没有关于何时应创建数据集系列以及应如何组织它们的通用规则和标准，DCAT 不规定任何特定方法，而是参考指引及领域与社区实践。本节的目的仅限于提供关于如何在 DCAT 中指定数据集系列的指引。

### 12.1 如何指明数据集系列

（注）

关于使用分发还是数据集作为数据集系列成员的讨论见议题 868 和议题 1429。

DCAT 通过铸造新类 `dcat:DatasetSeries`（定义为 `dcat:Dataset` 的子类），使数据集系列成为数据目录的一等公民。数据集通过属性 `dcat:inSeries` 链接到数据集系列。注意，数据集系列也可以是分层的，一个数据集系列可以是另一个数据集系列的成员。

[示例 37]：按年度预算数据集归组为系列

在以下示例中，年度预算数据被归组为一个系列。该系列被类型化为 `dcat:DatasetSeries`，子数据集被类型化为 `dcat:Dataset`。数据集通过 `dcat:inSeries` 链接到该系列。

```
ex:EUCatalogue a dcat:Catalog ;
  dcterms:title "European Data Catalogue"@en ;
  dcat:dataset ex:budget , ex:employment , ex:finance ;
  .

ex:budget a dcat:DatasetSeries ;
  dcterms:title "Budget data"@en ;
  .
  
ex:budget-2018 a dcat:Dataset ;
  dcterms:title "Budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  .
  
ex:budget-2019 a dcat:Dataset ;
  dcterms:title "Budget data for year 2019"@en ;
  dcat:inSeries ex:budget ;
  .
  
ex:budget-2020 a dcat:Dataset ;
  dcterms:title "Budget data for year 2020"@en ;
  dcat:inSeries ex:budget ;
  .
```

数据集系列可随时间演化，不断纳入新的数据集。例如，关于年度预算数据的数据集系列每年都会纳入一个新的子数据集。在这种情况下，用指定首成员、前一成员、下一成员和最新成员的关系将各年度发布链接起来可能很重要。在此场景下，DCAT 分别使用属性 `dcat:first`、`dcat:prev` 和 `dcat:last`。`dcat:next` 见第 7 节"逆属性的使用"。

[示例 38]：链接系列中的数据集

以下示例扩展示例 37，指定每个子数据集的发布日期（`dcterms:issued`），以及系列中前一（`dcat:prev`）和下一（`dcat:next`）数据集。此外，该数据集系列被链接到其首（`dcat:first`）和末（`dcat:last`）子数据集。

```
ex:budget a dcat:DatasetSeries ;
  dcterms:title "Budget data"@en ;
  dcat:first ex:budget-2018 ;
  dcat:last ex:budget-2020 ;
  .
  
ex:budget-2018 a dcat:Dataset ;
  dcterms:title "Budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2019-01-01"^^xsd:date ;
  dcat:next ex:budget-2019 ;
  .
  
ex:budget-2019 a dcat:Dataset ;
  dcterms:title "Budget data for year 2019"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2020-01-01"^^xsd:date ;
  dcat:prev ex:budget-2018 ;
  dcat:next ex:budget-2020 ;
  .
  
ex:budget-2020 a dcat:Dataset ;
  dcterms:title "Budget data for year 2020"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2021-01-01"^^xsd:date ;
  dcat:prev ex:budget-2019 ;
  .
```

系列中的数据集当然也可以有版本。在这种情况下，可以按 11.1.1"版本链与版本层次"所示方法将数据集链接到其各版本，如示例 39 所示。

（注）

该用例来自议题 #1409 的贡献。

[示例 39]：数据集系列与版本的结合

以下示例扩展示例 38，假设数据集 `ex:budget-2019` 有两个不同版本，即 `ex:budget-2019-rev0` 和 `ex:budget-2019-rev1`。数据集 `ex:budget-2019` 通过属性 `dcat:hasVersion` 链接到其各版本，并通过属性 `dcat:hasCurrentVersion` 链接到其当前版本（`ex:budget-2019-rev1`）。

```
ex:budget a dcat:DatasetSeries ;
  dcterms:title "Budget data"@en ;
  dcat:first ex:budget-2018 ;
  dcat:last ex:budget-2020 ;
  .
  
ex:budget-2018 a dcat:Dataset ;
  dcterms:title "Budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2019-01-01"^^xsd:date ;
  dcat:next ex:budget-2019 ;
  .
  
ex:budget-2019 a dcat:Dataset ;
  dcterms:title "Budget data for year 2019"@en ;
  dcat:inSeries ex:budget ;
  dcat:hasVersion ex:budget-2019-rev0 , ex:budget-2019-rev1 ;
  dcat:hasCurrentVersion ex:budget-2019-rev1 ;
  dcterms:issued "2020-01-01"^^xsd:date ;
  dcat:prev ex:budget-2018 ;
  dcat:next ex:budget-2020 ;
  .

ex:budget-2019-rev0 a dcat:Dataset ;
  dcterms:title "Budget data for year 2019"@en ;
  dcat:version "rev0" ;
  dcat:isVersionOf ex:budget-2019 ;
  dcterms:issued "2020-01-01"^^xsd:date ;
  .

ex:budget-2019-rev1 a dcat:Dataset ;
  dcterms:title "Budget data for year 2019"@en ;
  dcat:version "rev1" ;
  dcat:isVersionOf ex:budget-2019 ;
  dcat:previousVersion ex:budget-2019-rev0 ;
  dcterms:issued "2020-05-10"^^xsd:date ;
  .
  
ex:budget-2020 a dcat:Dataset ;
  dcterms:title "Budget data for year 2020"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2021-01-01"^^xsd:date ;
  dcat:prev ex:budget-2019 ;
  .
```

### 12.2 数据集系列元数据

关于数据集系列的属性可分为两组。

第一组是描述数据集系列本身的属性。例如 `dcterms:accrualPeriodicity` 就属于此类，其取值应对应于新增子数据集的频率。

第二组是通过向上继承反映子数据集元数据中所描述维度的属性——即子数据集的属性值被其父（数据集系列）继承。

通常，这意味着对于每个相关属性，数据集系列的取值为各子数据集所指定取值的并集。例如：

-   若各子数据集的时间覆盖范围是不同年份（如 2018、2019、2020），则该系列的时间覆盖范围是 2018 至 2020 年之间的时间段。
-   若各子数据集的空间覆盖范围是不同的地理包围盒，则该系列的空间覆盖范围是这些包围盒的并集（即包含各子数据集包围盒的包围盒）。
-   若各子数据集使用不同的空间参照系，则该数据集系列将具有多个空间参照系。

最后，子数据集的某些注释属性可能也需要在数据集系列层面予以考虑。特别是，与子数据集创建/发布/更新日期相关的属性可能影响系列中的相应属性。对于这些属性，DCAT 建议采用以下方法：

-   数据集系列的创建日期（`dcterms:created`）应对应于各子数据集的最早创建日期。
-   数据集系列的发布日期（`dcterms:issued`）应对应于各子数据集的最早发布日期。
-   数据集系列的更新日期（`dcterms:modified`）应对应于各子数据集的最晚发布或更新日期。

（注）

为确保数据集系列元数据正确且保持更新，可以建立自动实现向上继承的机制。但 DCAT 不建议采用任何特定策略。

[示例 40]：数据集系列元数据

以下示例是示例 38 的一个变体，子数据集对应于特定国家的年度预算数据。数据集系列的时间分辨率（`dcat:temporalResolution`）、时间覆盖范围（`dcat:temporal`）和空间覆盖范围（`dcat:spatial`）对应于各子数据集相应取值的并集。此外，数据集系列将首个发布的子数据集的发布日期指定为发布日期，而最后一个子数据集的发布日期被指定为更新日期（`dcterms:modified`）。最后，由于子数据集按年度发布，数据集系列的更新频率（`dcterms:accrualPeriodicity`）为年度。

```
ex:budget a dcat:DatasetSeries ;
  dcterms:title "Budget data"@en ;
  dcterms:issued "2019-01-01"^^xsd:date ,
  dcterms:modified "2021-01-01"^^xsd:date ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/annual> ;
  dcat:temporalResolution "P1Y"^^xsd:duration ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2018-01-01"^^xsd:date ;
    dcat:endDate   "2020-12-31"^^xsd:date ;
  ] ;  
  dcterms:spatial <http://publications.europa.eu/resource/dataset/country/BEL> ,
    <http://publications.europa.eu/resource/dataset/country/FRA> ,
    <http://publications.europa.eu/resource/dataset/country/ITA> ,
    ...  ;
  .
  
ex:budget-2018-be a dcat:Dataset ;
  dcterms:title "Belgium budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2019-01-01"^^xsd:date ;
  dcat:next ex:budget-2019-be ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/annual> ;
  dcat:temporalResolution "P1Y"^^xsd:duration ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2018-01-01"^^xsd:date ;
    dcat:endDate   "2018-12-31"^^xsd:date ;
  ] ;  
  dcterms:spatial <http://publications.europa.eu/resource/dataset/country/BEL> ;
  .
  
...
  
ex:budget-2018-fr a dcat:Dataset ;
  dcterms:title "France budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2019-01-01"^^xsd:date ;
  dcat:next ex:budget-2019-fr ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/annual> ;
  dcat:temporalResolution "P1Y"^^xsd:duration ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2018-01-01"^^xsd:date ;
    dcat:endDate   "2018-12-31"^^xsd:date ;
  ] ;  
  dcterms:spatial <http://publications.europa.eu/resource/dataset/country/FRA> ;
  .

...
  
ex:budget-2018-it a dcat:Dataset ;
  dcterms:title "Italy budget data for year 2018"@en ;
  dcat:inSeries ex:budget ;
  dcterms:issued "2019-01-01"^^xsd:date ;
  dcat:next ex:budget-2019-it ;
  dcterms:accrualPeriodicity <http://purl.org/cld/freq/annual> ;
  dcat:temporalResolution "P1Y"^^xsd:duration ;
  dcterms:temporal [ a dcterms:PeriodOfTime ;
    dcat:startDate "2018-01-01"^^xsd:date ;
    dcat:endDate   "2018-12-31"^^xsd:date ;
  ] ;  
  dcterms:spatial <http://publications.europa.eu/resource/dataset/country/ITA> ;
  .
  
...
```

### 12.3 既有 DCAT 实现中的数据集系列

既有 DCAT 实现采用两种主要的替代方法来指定数据集系列：

1.  数据集系列被类型化为 `dcat:Dataset`，而其子数据集被类型化为 `dcat:Distribution`。
2.  数据集系列及其子数据集均被类型化为 `dcat:Dataset`，二者通常使用 \[DCTERMS\] 的属性 `dcterms:hasPart` / `dcterms:isPartOf` 链接。

在这两种情况下，数据集系列有时通过 \[DCTERMS\] 的属性 `dcterms:type` 进行软类型化（例如 \[GeoDCAT-AP\] 所用的方法，已被 \[DCAT-AP-IT\] 和 \[GeoDCAT-AP-IT\] 采纳）。

这些选项与 DCAT 并非形式上不兼容，因此在升级到 DCAT 3 期间可以与 `dcat:DatasetSeries` 共存。

## 13. 数据引用

*本节为非规范性内容。*

数据集引用（dataset citation）是已识别的需求之一。数据引用是以类似于提供文献引用的方式引用数据的实践，将数据确认为任何研究过程的一等产出。数据引用带来多重益处，例如支持对数据生产者的恰当署名与致谢、便于数据发现、支持追踪数据的影响与复用、促进数据协作与再利用，以及支持基于数据的结果可复现性。

为支持数据引用，数据集描述至少应包括：数据集标识符、数据集创建者、数据集标题、数据集发布者和数据集发布或发布日期。这些要素正是 DataCite 元数据模式 \[DataCite\] 所要求的，即 \[DataCite\] 为研究数据分配的持久标识符（数字对象标识符，DOI）所关联的元数据。

为支持数据引用，DCAT 2 增加了对可解引用标识符的考量，以及对编目资源创建者的指示支持。数据引用所需的其他属性在 DCAT 1 \[VOCAB-DCAT-1\] 中已经可用。

数据集描述中数据引用所需属性可用性的约束可以表示为一个 DCAT 数据引用档案。

## 14. 质量信息

*本节为非规范性内容。*

（注）

本节为非规范性内容，因为它提供的是关于如何记载 DCAT 一等实体（如数据集、分发）质量的指引，并不定义新的 DCAT 术语。该指引依赖数据质量词汇表（DQV）\[VOCAB-DQV\]，后者是一份 W3C 工作组备忘录（Group Note）。

数据质量词汇表（DQV）\[VOCAB-DQV\] 为数据质量的各个方面提供了通用的建模模式。它可以将 DCAT 数据集和分发与不同类型的质量信息相关联，包括：

-   `dqv:QualityAnnotation`，表示针对某数据集或其分发给出的反馈和质量证书。
-   `dqv:QualityPolicy`，表示主要受数据质量关切治理的政策或协议。
-   `dqv:QualityMeasurement`，表示提供关于某数据集或分发的定量或定性信息的度量值。

每种类型的质量信息都可以涉及一个或多个质量维度，即与消费者相关的质量特征。将质量视为一个多维空间的做法在质量管理领域已经巩固，用于将质量管理拆分为可处理的块。DQV 不定义规范性的质量维度清单。它提供 ISO/IEC 25012 \[ISO-IEC-25012\] 和 \[ZaveriEtAl\] 中提出的质量维度作为两个可能的起点。它还为后者定义的质量维度和类别提供了 RDF 表示。最终，实现者需要自行选择最符合其需求的质量维度集合。下一节展示 DCAT 与 DQV 如何结合以描述数据集和分发的质量。关于全面的介绍和更多使用示例，请参阅 \[VOCAB-DQV\]。

（注）

以下示例不对质量信息存放于何处以及如何管理做任何评论。这不在 DCAT 词汇表的范围之内。所作的假设是这些质量个体可使用所示 IRI 获取。此外，这些示例以及更普遍的 \[VOCAB-DQV\] 对数据门户如何采集质量信息的设计选择保持中立。例如，数据门户可以通过实现特定 UI 来标注数据，或通过从第三方服务获取输入，来采集 \[VOCAB-DQV\] 实例。

### 14.1 提供质量信息

某数据消费者（`ex:consumer1`）描述数据集 `ex:genoaBusStopsDataset` 的质量，该数据集包含热那亚公交站点的地理参考列表。他/她用一条 DQV 质量注记（`ex:genoaBusStopsDatasetCompletenessNote`）就数据完备性（`ldqd:completeness`）标注该数据集，以提醒该数据集在 30000 个站点中仅包含 20500 个。

[示例 41]

``` nohighlight
ex:genoaBusStopsDataset a dcat:Dataset ;
  dqv:hasQualityAnnotation ex:genoaBusStopsDatasetCompletenessNote .

ex:genoaBusStopsDatasetCompletenessNote a dqv:UserQualityFeedback ;
  oa:hasTarget ex:genoaBusStopsDataset ;
  oa:hasBody ex:textBody ;
  oa:motivatedBy dqv:qualityAssessment ;
  prov:wasAttributedTo ex:consumer1 ;
  prov:generatedAtTime "2018-05-27T02:52:02Z"^^xsd:dateTime ;
  dqv:inDimension ldqd:completeness
  .

ex:textBody a oa:TextualBody ;
  rdf:value "Incomplete dataset: it contains only 20500 out of 30000 existing bus stops" ;
  dc:language "en" ;
  dc:format "text/plain"
  .
```

活动 `ex:myQualityChecking` 使用服务 `ex:myQualityChecker` 检查 `ex:genoaBusStopsDataset` 数据集的质量。度量 `ex:completenessWRTExpectedNumberOfEntities` 被应用于测量该数据集的完备性（`ldqd:completeness`），并产生质量度量 `ex:genoaBusStopsDatasetCompletenessMeasurement`。

[示例 42]

``` nohighlight
ex:genoaBusStopsDataset
  dqv:hasQualityMeasurement ex:genoaBusStopsDatasetCompletenessMeasurement .

ex:genoaBusStopsDatasetCompletenessMeasurement a dqv:QualityMeasurement ;
  dqv:computedOn ex:genoaBusStopsDataset ;
  dqv:isMeasurementOf ex:completenessWRTExpectedNumberOfEntities ;
  dqv:value "0.6833333"^^xsd:decimal  ;
  prov:wasAttributedTo ex:myQualityChecker ;
  prov:generatedAtTime "2018-05-27T02:52:02Z"^^xsd:dateTime ;
  prov:wasGeneratedBy ex:myQualityChecking
  .

ex:completenessWRTExpectedNumberOfEntities a dqv:Metric ;
  skos:definition "The degree of completeness as ratio between the actual number of entities included in the dataset and the declared expected number of entities."@en ;
  dqv:expectedDataType xsd:decimal ;
  dqv:inDimension ldqd:completeness .

# ex:myQualityChecker is a service computing some quality metrics
ex:myQualityChecker a prov:SoftwareAgent ;
  rdfs:label "A quality assessment service"@en .
  # Further details about quality service/software can be provided, for example,
  # deploying  vocabularies such as Dataset Usage Vocabulary (DUV), Dublin Core or ADMS.SW

# ex:myQualityChecking is the activity that has generated 
# ex:genoaBusStopsDatasetCompletenessMeasurement from ex:genoaBusStopsDataset
ex:myQualityChecking a prov:Activity ;
  rdfs:label "The checking of genoaBusStopsDataset's quality"@en ;
  prov:wasAssociatedWith ex:myQualityChecker ;
  prov:used ex:genoaBusStopsDataset ;
  prov:generated ex:genoaBusStopsDatasetCompletenessMeasurement ;
  prov:endedAtTime "2018-05-27T02:52:02Z"^^xsd:dateTime ;
  prov:startedAtTime "2018-05-27T00:52:02Z"^^xsd:dateTime .
```

更多质量记载示例见 \[VOCAB-DQV\]，包括关于如何表达数据集准确度与精度的示例。

### 14.2 记录对标准的一致性

本节展示将 \[VOCAB-DQV\] 与 \[PROV-O\] 和 EARL \[EARL10-Schema\] 相结合的不同建模模式，用以表示对所述质量标准的一致性程度以及一致性测试的细节。

#### 14.2.1 对某标准的一致性

使用 `dcterms:conformsTo` 和 `dcterms:Standard` 是表示对某标准一致性的知名模式。示例 43 直接取自 \[SDW-BP\]（其示例 51），声明一个遵循欧盟 INSPIRE"空间数据集与服务互操作"条例的虚拟 `dcat:Dataset`（"欧盟委员会 2010 年 11 月 23 日关于实施欧洲议会和理事会第 2007/2/EC 号指令中空间数据集与服务互操作事项的第 1089/2010 号条例"）。

[示例 43]

``` nohighlight
ex:Dataset-1 a dcat:Dataset;
  dcterms:conformsTo <http://data.europa.eu/eli/reg/2014/1312/oj> .

# Reference standard / specification
<http://data.europa.eu/eli/reg/2014/1312/oj> a dcterms:Standard ;
  dcterms:title "Commission Regulation (EU) No 1089/2010 of 23 November 2010 implementing Directive 2007/2/EC of the European Parliament and of the Council as regards interoperability of spatial data sets and services"@en ;
  dcterms:issued "2010-11-23"^^xsd:date .
```

另一个示例涉及数据集所用坐标参照系（CRS）的指定——这一信息通常包含在地理空间元数据中。示例 44 展示如何在 DCAT 中指定数据集的 CRS：

[示例 44]

``` nohighlight
ex:Dataset-2 a dcat:Dataset;
  dcterms:conformsTo <http://www.opengis.net/def/crs/EPSG/0/28992> .
```

在示例 44 中，`http://www.opengis.net/def/crs/EPSG/0/28992` 是来自 OGC CRS 注册库的 IRI，对应 EPSG:28992（"Amersfoort / RD New"）（另见示例 30）。

（注）

提供资源的 CRS 符合 \[SDW-BP\] 的最佳实践 8（"说明坐标值如何编码"）。

为确保互操作性，一致地使用标识参照标准/规范的 IRI 十分重要。特别地，DCAT 建议遵循以下一般规则：

-   在可用时使用来自参照注册库的 IRI。示例包括 W3C TR 注册库、OGC Definitions Server、ISO OBP。
-   使用标准/规范的 IRI，而非命名空间 IRI。例如，要表达某 `dcat:CatalogRecord` 与 DCAT 的一致性，应使用的 IRI 是 `https://www.w3.org/TR/vocab-dcat/`，而不是 `http://www.w3.org/ns/dcat#`。
-   使用规范的、持久的 IRI。这通常在文档本身中指明。如有疑问，请使用该标准/规范文献引用中所含的 IRI。
-   使用不带版本号的 IRI。若需表达与某标准/规范特定版本的一致性，请同时使用不带版本号和带版本号的 IRI。例如，若需显式声明某 `dcat:CatalogRecord` 与 DCAT 2 的一致性，请同时使用 `https://www.w3.org/TR/vocab-dcat/` 和 `https://www.w3.org/TR/vocab-dcat-2/`。

示例 45 扩展示例 9，按上述规则展示如何指定某目录记录遵循 DCAT。

[示例 45]

``` nohighlight
ex:catalog dcat:record ex:record-001 .

ex:record-001
  a dcat:CatalogRecord ;
  foaf:primaryTopic ex:dataset-001 ;
  dcterms:issued "2011-12-11"^^xsd:date ;
  dcterms:conformsTo <https://www.w3.org/TR/vocab-dcat/> ;
  .
```

[示例 46]：标准的 IRI

下表给出本文档示例中所用某些标准的 IRI。

| **IRI**                                               | **规范**                                                                                            |
|---------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| `https://www.w3.org/TR/owl2-overview/`            | \[OWL2-OVERVIEW\] |
| `https://www.w3.org/TR/rdf-schema/`               | \[RDF-SCHEMA\]                                                       |
| `https://www.w3.org/TR/sparql11-protocol/`        | \[SPARQL11-PROTOCOL\]                                    |
| `http://www.opengis.net/def/serviceType/ogc/csw/` | \[CSW\]                                             |
| `http://www.opengis.net/def/serviceType/ogc/wfs/` | \[WFS\]                                         |
| `http://www.opengis.net/def/serviceType/ogc/wms/` | \[WMS\]                                       |

#### 14.2.2 一致性程度

某些法律情境要求指明一致性程度。例如，INSPIRE 元数据采用特定的受控词汇表 \[INSPIRE-DoC\]，在完全合规之外表达不合规与未评估。类似的受控词汇表可以在其他情境中定义。

示例 47 指定了一些新铸造的、表示一致性程度（即合规、不合规）的概念，并声明 `dcterms:type` 以指示一致性测试的结果。沿用 \[GeoDCAT-AP\] 中的模式，该示例使用 `prov:Entity` 对一致性测试建模（如 `ex:testResult`），用 `prov:Activity` 对测试活动建模（如 `ex:testingActivity`），用派生自《Web 数据最佳实践》\[DWBP\] 的 `prov:Plan`（如 `ex:conformanceTest`）来检查全部最佳实践。一个限定的 PROV 关联将测试活动与一致性测试绑定。

（注）

视数据集类型而定，其他最佳实践和标准（如 FAIR 原则 \[FAIR\] 或《Web 空间数据最佳实践》\[SDW-BP\]）可以取代 \[DWBP\] 或与之组合使用。

[示例 47]

``` nohighlight
ex:Dataset-3 a dcat:Dataset ;
  prov:wasUsedBy ex:testingActivity .

ex:testingActivity a prov:Activity ;
  prov:generated ex:testResult ;
  prov:qualifiedAssociation [
    a prov:Association ;
    # http://validator.example.org/ is the agent who ran the test.
    prov:agent  <http://validator.example.org/>
    # following the plan ex:conformanceTest
    prov:hadPlan ex:conformanceTest
  ] .

# Conformance test result
ex:testResult a prov:Entity ;
  prov:wasGeneratedBy ex:testingActivity;
  # ex:notConformant belongs to a SKOS concept scheme about conformance
  dcterms:type ex:notConformant .

ex:conformanceTest a prov:Plan ;
  # Here one can specify additional information on the test, which in the example is derived by the W3C Data on the Web Best Practices
  prov:wasDerivedFrom <https://www.w3.org/TR/dwbp/> .
```

此外，也可以部署 \[VOCAB-DQV\] 来测量对特定标准的合规性。在示例 48 中，`ex:levelOfComplianceToDWBP` 是一个质量度量，它以通过合规测试的百分比来度量某数据集对 \[DWBP\] 的合规性。示例 48 假设 `iso` 为表示 ISO/IEC 25012 \[ISO-IEC-25012\] 所定义质量维度与类别的命名空间前缀。

[示例 48]

``` nohighlight
ex:levelOfComplianceToDWBP a dqv:Metric ;
  skos:definition "The degree of compliance to DWBP defined as the percentage of passed compliance tests."@en ;
  dqv:expectedDataType xsd:double ;
  dqv:inDimension  iso:compliance .

iso:compliance a dqv:Dimension ;
  skos:prefLabel "Compliance"@en ;
  skos:definition "The degree to which data has attributes that adhere to standards, conventions or regulations in force and similar rules relating to data quality in a specific context of use."@en ;
  dqv:inCategory iso:inherentAndSystemDependentDataQuality .
  
iso:inherentAndSystemDependentDataQuality a dqv:Category ;
  skos:prefLabel "Inherent and System-Dependent Data Quality"@en .
```

质量度量 `ex:measurement_complianceToDWBP` 表示数据集 `ex:Dataset` 的合规水平，即度量 `ex:levelOfComplianceToDWBP` 的一次测量。若只有部分合规测试成功（例如半数合规测试通过），该度量将如示例 49 所示。

[示例 49]

``` nohighlight
ex:measurement_complianceToDWBP a dqv:QualityMeasurement ;
  dqv:computedOn ex:Dataset ;
  dqv:value "50"^^xsd:double ;
  sdmx-attribute:unitMeasure <http://www.wurvoc.org/vocabularies/om-1.8/Percentage> ;
  dcterms:date "2018-01-10"^^xsd:date ;
  dqv:isMeasurementOf ex:levelOfComplianceToDWBP .
```

#### 14.2.3 一致性测试结果

关于测试的更多信息可以使用 EARL \[EARL10-Schema\] 提供。EARL 提供了描述测试活动的特定类，可与 \[PROV-O\] 配合采用。示例 50 将测试活动 `ex:testingActivity` 描述为一个 `earl:Assertion`，而非 `prov:Activity` 上的限定关联。该 `earl:Assertion` 声明数据集 `ex:Dataset` 已经用一致性测试 `ex:conformanceTest` 测试过，并且如 `ex:testResult` 所述通过了测试。

[示例 50]

``` nohighlight
ex:assertion a earl:Assertion ;
  earl:subject ex:Dataset ;
  earl:test ex:conformanceTest ;
  earl:result ex:testResult ;
  # let's indicate if the test was manual, automatic, or what ..
  earl:mode earl:automatic ;
  earl:assertedBy <http://validator.example.org/> ;
  prov:wasAttributedTo  <http://validator.example.org/> .

ex:conformanceTest a earl:TestRequirement, prov:Plan ;
  dcterms:title "Set of conformance test derived from the W3C Data on the Web Best Practices"@en ;
  # it includes different subtests
  dcterms:hasPart ex:testBP1, ex:testBP2, ...,  ex:testBP35 ;
  #It is derived  by the reference standard
  prov:wasDerivedFrom  <https://www.w3.org/TR/dwbp/> .

ex:testResult a earl:TestResult ;
  #  results in conformancy .
  dcterms:type  ex:conformant ;
  prov:wasGeneratedBy ex:testingActivity;
  #the overall set of tests have been passed
  earl:outcome earl:passed .

# the description of the validator
<http://validator.example.org/> a earl:Assertor, prov:Agent ;
  dcterms:description "A test execution service that runs conformance test suites."@en ;
  dcterms:title "Validator"@en .

#the testing activity
ex:testingActivity a prov:Activity ;
  prov:generated ex:assertion, ex:testResult ;
  prov:use ex:Dataset ;
  prov:wasAssociatedWith <http://validator.example.org/> .
```

示例 51 展示若子测试 `ex:testq1` 失败，描述将是什么样子。特别地，`dcterms:description` 和 `earl:info` 以人类可读的形式提供额外的警告或错误消息。

[示例 51]

``` nohighlight
ex:assertion1 a earl:Assertion ;
  earl:subject ex:Dataset ;
  earl:test ex:testq1 ;
  earl:result [
    a earl:TestResult ;
    #  results in no conformancy
    dcterms:type ex:nonConformant ;
    #the overall set of tests have not been passed (!?)
    dcterms:date "2015-09-29T11:50:00+00:00"^^xsd:dateTime ;
    # Some XML encoding of the error
      dcterms:description """
        <ul xmlns="http://www.w3.org/1999/xhtml">
          <li> test 1 has failed. Some description of the errors found</li>
        </ul>"""^^rdf:HTML ;
      earl:info """
        <test-method duration-ms="47" finished-at="2015-09-29T11:50:00Z"
        name="validate" signature="validate()" started-at="2015-09-29T11:50:00Z"
        status="FAIL">
          <exception class="java.lang.AssertionError">
            <message>
              Total validation errors found: 2
            </message>
          </exception>
        </test-method>"""^^rdf:XMLLiteral ;
     earl:outcome earl:fail .
  ];
  # we do not know if the test was manual, automatic, or what ..
  earl:mode earl:automatic.
```

视所需测试细节而定，\[VOCAB-DQV\] 也可以表达测试活动和错误。在示例 52 中，`ex:error` 是表示前述错误的质量注记，而 `ex:testResult` 被定义为 `dqv:QualityMetadata`，用于收集上述注记与合规性度量并提供溯源信息。

[示例 52]

``` nohighlight
ex:errors
  a dqv:QualityAnnotation ;
  #this annotation is derived by the measurement
  prov:wasGeneratedBy  ex:testingActivity;
  oa:hasTarget ex:Dataset ;
  oa:hasBody [
    #errors/failed test description
    a oa:TextualBody ;
    rdf:value  """
      <test-method duration-ms="47" finished-at="2015-09-29T11:50:00Z"
        name="validate" signature="validate()" started-at="2015-09-29T11:50:00Z"
        status="FAIL">
        <exception class="java.lang.AssertionError">
          <message>
            Total validation errors found: 2
          </message>
        </exception>
      </test-method>"""^^rdf:XMLLiteral ;
    #it can be in any format supported by dc
    dc:format  "application/xml" ;
  ] ;
  oa:motivatedBy dqv:qualityAssessment , oa:assessing ;
  dqv:inDimension iso:compliance ;
  .

ex:testResult
  a dqv:QualityMetadata ;
  #  change the the dcterms:type according to the resulted compliance
  dcterms:type <http://inspire.ec.europa.eu/metadata-codelist/DegreeOfConformity/conformant> ;
  prov:wasAttributedTo <http://validator.example.org/> ;
  prov:generatedAtTime "2018-05-27T02:52:02Z"^^xsd:dateTime ;
  prov:wasGeneratedBy ex:testingActivity .

# The graph contains the rest of the statements presented in the previous examples.
# The graph is expressed according to TRIG syntax not TTL (see https://www.w3.org/TR/trig/)
ex:testResult {
  a dcat:Dataset ;
  dqv:hasQualityMeasurement ex:measurement_complianceToDWBP ;
  dqv:hasQualityAnnotation ex:errors .
}

#the testing activity
ex:testingActivity a prov:Activity ;
  prov:generated  ex:testResult ;
  prov:use ex:Dataset ;
  prov:wasAssociatedWith <http://validator.example.org/> ;
  .
```

当然，上述建模模式可以表示任何质量测试，而不仅是对标准的一致性。
## 15. 限定关系

*本节为非规范性内容。*

DCAT 包含支持描述数据集和数据服务诸多方面的元素。然而，要充分表达某些关系的语义，还需要更多信息。例如，\[DCTERMS\] 为将资源归属于责任方或代理提供了**创建者**（creator）、**贡献者**（contributor）和**发布者**（publisher）这些标准角色，但还有许多其他潜在角色，例如 \[ISO-19115-1\] 的 `CI_RoleCode` 取值。类似地，虽然 \[DCTERMS\] 和 \[PROV-O\] 提供了若干捕获资源间关系的属性，包括**派生自**（was derived from）、**引用自**（was quoted from）、**是……的版本**（is version of）、**引用**（references）等，但 \[ISO-19115-1\] 的 `DS_AssociationTypeCodes` 列表、IANA 链接关系注册库 \[IANA-RELATIONS\]、DataCite 元数据模式 \[DataCite\] 和 MARC 关系人（MARC relators）中还有许多额外的关切。虽然这些关系可以通过 `dcterms:relation`、`dcterms:contributor` 等的额外子属性来捕获，但这将导致属性数量的爆炸，而且无论如何，潜在角色和关系的完整集合是未知的。

满足此类需求的一种通用方法是引入一个额外的资源来承载限定该关系的参数。先例包括 \[PROV-O\] 中的限定术语（qualified terms）和语义传感器网络本体 \[VOCAB-SSN\] 中的样本关系（sample relations）。通用的限定关系模式（Qualified Relation pattern）在 \[LinkedDataPatterns\] 中有描述。

\[PROV-O\] 中的许多限定术语与目录中资源的描述相关，但由于 PROV-O 所采取的以活动为中心的视角，它们并不完整。为弥补其中一些空缺，DCAT 词汇表纳入了额外的形式，以满足不涉及显式活动的需求。其概览见图 6：

[图：限定关系支持将资源关联到代理或其他资源的可扩展角色集合，图见原文档]

注意，虽然这些限定形式的焦点是允许在关系上附加额外的*角色*，但当像这样使用特定节点来描述关系时，关系的其他方面（如适用的时间区间）也很容易附加（例如，参见 \[PROV-O\] 中的影响关系图了解一些示例）。

（注）

由于 `prov:qualifiedAttribution` 和 `dcat:qualifiedRelation` 的超属性上的全局域约束，使用这些限定形式将蕴涵上下文资源是 `prov:Entity` 类的成员 \[RDF-SCHEMA\]。

### 15.1 数据集与代理之间的关系

标准 \[DCTERMS\] 属性 `dcterms:contributor`、`dcterms:creator` 和 `dcterms:publisher`，以及 \[PROV-O\] 的通用属性 `prov:wasAttributedTo`，支持责任代理与编目资源的基本关联。但与数据集和服务相关还有许多其他重要角色——例如资助者、分发者、保管者、编辑。其中一些角色列举于 \[ISO-19115-1\] 的 `CI_RoleCode` 取值、\[DataCite\] 元数据模式以及 MARC 关系人中。

将代理以指定角色指派给资源的通用方法由 \[PROV-O\] 的限定形式 `prov:qualifiedAttribution` 提供。示例 53 给出说明：

[示例 53]

``` nohighlight
ex:DS987
  a dcat:Dataset ;
  prov:qualifiedAttribution [
    a prov:Attribution ;
    prov:agent <https://www.ala.org.au/> ;
    dcat:hadRole <urn:example:isotc211/CI_RoleCode/distributor>
  ] ;
  prov:qualifiedAttribution [
    a prov:Attribution ;
    prov:agent <https://www.education.gov.au/> ;
    dcat:hadRole <urn:example:isotc211/CI_RoleCode/funder>
  ] ;
.
```

在示例 53 中，角色由来自 \[ISO-19115-1\] 的 `CI_RoleCode` 代码表之非规范性、不可解引用表示的 IRI 指称（如 `urn:example:isotc211/CI_RoleCode` 这样的 URN）。在可用时应优先使用可解引用且规范的关联数据表示。

（注）

`prov:hadRole` 属性的域是 `prov:Association`，即 \[PROV-O\] 的角色与活动相关而非实体相关。因此，DCAT 使用新属性 `dcat:hadRole` 将特定角色附加到关联类 `prov:Attribution` 上。

### 15.2 数据集与其他资源之间的关系

标准 \[DCTERMS\] 属性 `dcterms:relation` 及其子属性如 `dcterms:hasPart` / `dcterms:isPartOf`、`dcterms:hasVersion` / `dcterms:isVersionOf`、`dcterms:replaces` / `dcterms:isReplacedBy`、`dcterms:requires` / `dcterms:isRequiredBy`，以及 `prov:wasDerivedFrom`、`prov:wasQuotedFrom`，支持数据集与其他编目资源之间关系的描述。但还有许多其他重要关系——例如替代（alternate）、规范（canonical）、原始（original）、预览（preview）、立体配对（stereo-mate）、工作副本（working-copy-of）。其中一些角色列举于 \[ISO-19115-1\] 的 `DS_AssociationTypeCodes` 取值、IANA 链接关系注册库 \[IANA-RELATIONS\]、\[DataCite\] 元数据模式以及 MARC 关系人中。

将一资源以指定角色关联到另一资源的通用方法由限定形式 `dcat:qualifiedRelation` 提供。示例 54 给出说明：

[示例 54]

``` nohighlight
ex:Test987
  a dcat:Dataset ;
  dcat:qualifiedRelation [
    a dcat:Relationship ;
    dcterms:relation <http://dcat.example.org/Original987> ;
    dcat:hadRole <http://www.iana.org/assignments/relation/original>
  ] ;
.

ex:Test543L
  a dcat:Dataset ;
  dcat:qualifiedRelation [
    a dcat:Relationship ;
    dcterms:relation <http://dcat.example.org/Test543R> ;
    dcat:hadRole <urn:example:isotc211/DS_AssociationTypeCode/stereoMate>
  ] ;
.
```

在示例 54 中，角色由来自 \[IANA-RELATIONS\] 的 IRI，以及来自 \[ISO-19115-1\] 的 `DS_AssociationTypeCode` 代码表之（非规范性）关联数据表示的 IRI 指称。

（注）

属性 `dcat:qualifiedRelation` 和关联类 `dcat:Relationship` 遵循 W3C \[PROV-O\] 建立并在其第 3.3 节"限定术语"中描述的模式。但 \[PROV-O\] 以活动为中心，除"派生自"这一特例外不支持实体—实体关系，因此需要此处所示的新元素来支持一般情形。

## 16. DCAT 档案

*本节为非规范性内容。*

DCAT-2014 词汇表 \[VOCAB-DCAT-1\] 和 DCAT 2 \[VOCAB-DCAT-2\] 已被扩展以应用于不同领域的数据目录。这些新规范各自构成一个 DCAT 档案，即基于 DCAT 的一组具名约束（见第 4 节"一致性"）。在某些情况下，某档案通过为参照 DCAT 档案未涵盖的元数据字段增加类和属性，来扩展某个 DCAT 档案本身。

部分 DCAT 档案包括：

-   DCAT-AP \[DCAT-AP\]：欧洲数据门户的 DCAT 应用档案
-   GeoDCAT-AP \[GeoDCAT-AP\]：\[DCAT-AP\] 的地理空间档案
-   StatDCAT-AP \[StatDCAT-AP\]：\[DCAT-AP\] 的统计档案
-   DCAT-AP_IT \[DCAT-AP-IT\]：\[DCAT-AP\] 的意大利档案
-   GeoDCAT-AP_IT \[GeoDCAT-AP-IT\]：\[GeoDCAT-AP\] 的意大利档案
-   DCAT-AP-NO \[DCAT-AP-NO\]：\[DCAT-AP\] 的挪威档案
-   DCAT-AP.de \[DCAT-AP.de\]：\[DCAT-AP\] 的德国档案
-   DCAT-BE \[DCAT-BE\]：\[DCAT-AP\] 的比利时档案
-   DCAT-AP-SE \[DCAT-AP-SE\]：\[DCAT-AP\] 的瑞典档案

## 17. 安全与隐私考量

DCAT 词汇表支持可能包含个人或隐私信息的数据集。此外，以 DCAT 表达的元数据本身也可能包含个人或隐私信息，例如资源的创建者、发布者，以及通过限定关系描述的其他当事方或代理。生产、维护、发布或消费此类词汇术语的实现者必须采取措施确保安全与隐私考量得到处理。敏感数据和元数据必须安全存储，并仅依据所涉数据类型的法律和功能要求向经授权方提供。详述如何保护 Web 内容与鉴别用户不在 DCAT 的范围之内。

某些数据集需要完整性与真实性保证（例如关于软件漏洞的数据）。对此，校验和可作为一种验证手段。DCAT 从 \[SPDX\] 借用 `spdx:Checksum` 类，以确保 DCAT 分发的完整性与真实性。发布者可以为分发中的每个资源提供校验和值（哈希值）及生成该哈希所用的算法。但校验和必须通过与其所求和的数据相分离的途径提供。它可以包含在随数据提供的元数据中（例如一个 tar 文件，其中既包含分发文件，也包含含该分发文件校验和的元数据文件），但即便如此，该校验和（或该元数据的校验和）也必须另行提供，以挫败连同数据一起篡改校验和的攻击者。若 DCAT 元数据自身的完整性与真实性得不到保证，则 DCAT 元数据中提供的校验和将无法提供预期的保证。

DCAT 数据的完整性与真实性最终取决于来源的可信度。DCAT 提供者应在应用层和传输层解决完整性与真实性问题。例如，他们应确保其 API 和下载端点的完整性与真实性，使 DCAT 数据和元数据文件可从权威的 HTTPS 源下载，并通过与其所代表的数据相分离的渠道提供任何校验和。

## 18. 无障碍考量

DCAT 词汇表为描述数据目录提供了模型。目录中数据的性质取决于具体应用领域，可能包含非文本数据。在可能的情况下，重要的是通过 DCAT 档案机制或支持创建与编辑此类数据的系统，为非文本数据资源强制提供替代文本，以改善数据的无障碍性。为任何非文本内容提供可按人们所需转换成其他形式（如大字版、盲文、语音、符号或更简明的语言）的文本替代这一做法，符合 \[UNDERSTANDING-WCAG20\] 所含的无障碍指南。

## 附录 A 致谢

编辑们诚挚感谢工作组全体成员对本文档的贡献，特别是 Annette Greiner、Antoine Isaac、Dan Brickley、Karen Coyle、Lars G. Svensson、Makx Dekkers、Nicholas Car、Rob Atkinson、Tom Baker。

编辑们还感谢以下人士提出的意见：Addison Phillips, Alex Nelson, Andreas Geißner, Andreas Kuckartz, Anna Odgaard Ingram, Aymen Charef, Bart Hanssens, Becky Gibson, Bert van Nuffelen, Bob Coret, Brian Donohue, Chavdar Ivanov, Claus Stadler, Cristiano Longo, Christophe Dzikowski, Dimitris Zeginis, Dominik Schneider, Emidio Stani, Ivo Velitchkov, Jakob Voß, Jakub Klímek, Jan Voskuil, Jim J. Yang, Joep Meindertsma, Joep van Genuchten, Katherine Anderson Aur, Ludger A. Rinsche, Marielle Adam, Martial Honsberger, Mathias Bonduel, Mathias Richter, Matthias Palmér, Nancy Jean, Nuno Freire, Øystein Åsnes, Paul van Genuchten, Pieter J. C. van Everdingen, Renato Iannella, Rajaram Kaliyaperumal, Robin Gower, Sabine Maennel, Sebastian Hellman, Simson L. Garfinkel, Siri Jodha S. Khalsa, Stefan Ollinger, Stephen Richard, Stian Soiland-Reyes, Stig B. Dørmænen, Susheel Varma, Sidney Cox, Thomas Francart, Vittorio Meloni, Wouter Beek, Yves Coene。

编辑们还诚挚感谢本工作组的主席：Caroline Burle 和 Peter Winstanley——以及 W3C 联络人 Philippe Le Hégaret 和 Pierre-Antoine Champin。

## 附录 B 与 Schema.org 的对齐

*本节为非规范性内容。*

（注）

更多讨论见关于"对齐与交叉对照"（Alignments and Crosswalks）的议题。

Schema.org \[SCHEMA-ORG\] 包含若干基于最初 DCAT 工作的类型和属性（参见 sdo:Dataset 作为起点），并且 Google 数据集搜索服务的索引依赖 Web 页面中使用 schema.org 和 DCAT 两者对数据集的结构化描述。将上文图 1 所示的 DCAT 骨架与图 7 中 \[SCHEMA-ORG\] 的相关类进行比较，可以看出二者的相似性，特别是：

-   （抽象的）Dataset 与（具体的）DataDownload 之间的区分对应 dcat:Dataset / dcat:Distribution
-   Dataset 与 DataCatalog 之间的关系

[图：schema.org 对数据集目录的支持，展示与所示类相关的部分 schema.org 属性，图见原文档]

使用元数据的通用 Web 搜索服务主要依赖 \[SCHEMA-ORG\]，因此 DCAT 与 \[SCHEMA-ORG\] 的关系受到希望其数据集和服务通过这些索引曝光的数据提供者和目录发布者的关注。

在最初关于扩展 \[SCHEMA-ORG\] 以描述数据集和数据目录的提案中，讨论过 DCAT 1 与 schema.org 之间的映射。DCAT 1 \[VOCAB-DCAT-1\] 与 \[SCHEMA-ORG\] 之间的部分映射此前由 Web 空间数据工作组基于先前的工作提供。

从修订版 DCAT（本文档）到 \[SCHEMA-ORG\] 3.4 版的推荐映射以 RDF 文件形式提供。该映射使用谓语 `rdfs:subClassOf`、`rdfs:subPropertyOf`、`owl:equivalentClass`、`owl:equivalentProperty`、`skos:closeMatch` 进行公理化，并使用注释属性 `sdo:domainIncludes` 和 `sdo:rangeIncludes` 来匹配 \[SCHEMA-ORG\] 语义。该对齐汇总于下表，其中前缀 `sdo` 即 `http://schema.org/`。

| **DCAT 元素** | **Schema.org 中的目标元素** |
|---|---|
| dcat:Resource | sdo:Thing |
| dcterms:title | sdo:name |
| dcterms:description | sdo:description |
| dcat:keyword（dcat:keyword 为单数形式，sdo:keywords 为复数形式） | sdo:keywords |
| dcat:theme | sdo:about |
| dcterms:identifier | sdo:identifier |
| dcterms:type | sdo:additionalType |
| dcterms:issued | sdo:datePublished |
| dcterms:modified | sdo:dateModified |
| dcterms:language | sdo:inLanguage |
| dcterms:relation | sdo:isRelatedTo |
| dcat:landingPage | sdo:url |
| dcterms:publisher | sdo:publisher |
| dcat:contactPoint | sdo:contactPoint |
| dcat:version | sdo:version |
| dcat:Catalog | sdo:DataCatalog |
| dcterms:hasPart | sdo:hasPart |
| dcat:dataset | sdo:dataset |
| dcat:distribution | sdo:distribution |
| dcat:Dataset | sdo:Dataset |
| dcat:Dataset 且 dcterms:accrualPeriodicity 固定为 <http://purl.org/cld/freq/continuous> | sdo:DataFeed |
| dcterms:spatial | sdo:spatialCoverage |
| dcterms:temporal | sdo:temporalCoverage |
| dcterms:accrualPeriodicity | sdo:repeatFrequency |
| prov:wasGeneratedBy | \[ owl:inverseOf sdo:result \] |
| dcat:inSeries | sdo:isPartOf |
| dcat:DatasetSeries | sdo:CreativeWorkSeries |
| dcat:Distribution | sdo:DataDownload |
| dcterms:format | sdo:encodingFormat |
| dcat:mediaType | sdo:encodingFormat |
| dcat:byteSize | sdo:contentSize |
| dcat:accessURL | sdo:contentUrl |
| dcat:downloadURL | sdo:contentUrl |
| dcterms:license | sdo:license |
| dcat:DataService | sdo:WebAPI |
| dcat:endpointURL | sdo:url |
| dcat:endpointDescription | sdo:documentation, sdo:hasOfferCatalog |
| dcat:DataService 情境下的 dcterms:type | sdo:serviceType |
| dcat:servesDataset | sdo:serviceOutput |
| dcat:Relationship | sdo:Role |

## 附录 C 示例

*本节为非规范性内容。*

### C.1 松散结构的目录

（注）

本示例的背景在议题 #253（"松散结构目录的最佳实践"）中讨论。

在许多遗留目录和存储库（如 CKAN）中，"数据集"只是"一袋文件"。数据集与每个文件之间不区分分发（表示形式）与其他类型的关系（如文档、模式、支持性文件）。

如果数据集与目录、存储库或其他位置中组件资源之间关系的性质未知，可以使用 `dcterms:relation` 或其子属性 `dcterms:hasPart`：

[示例 55]

``` nohighlight
ex:d33937
  dcterms:description "A set of RDF graphs representing the International [Chrono]stratigraphic Chart, ..."@en ;
  dcterms:identifier "https://doi.org/10.25919/5b4d2b83cbf2d"^^xsd:anyURI ;
  dcterms:creator <https://orcid.org/0000-0002-3884-3420> ;
  dcterms:relation ex:ChronostratChart2017-02.pdf  ;
  dcterms:relation ex:ChronostratChart2017-02.jpg ;
  dcterms:hasPart ex:timescale.zip ;
  dcterms:hasPart ex:d33937-jsonld ;
  dcterms:hasPart ex:d33937-nt ;
  dcterms:hasPart ex:d33937-rdf ;
  dcterms:hasPart ex:d33937-ttl ;
.
```

如果关系的性质已知，则应使用 `dcterms:relation` 的其他子属性来传达。特别地，如果明确这些相关资源中任何一个是该数据集的恰当*表示形式*，则应使用 `dcat:distribution`。

[示例 56]

``` nohighlight
ex:d33937
  rdf:type dcat:Dataset ;
  dcterms:description "A set of RDF graphs representing the International [Chrono]stratigraphic Chart, ..."@en ;
  dcterms:identifier "https://doi.org/10.25919/5b4d2b83cbf2d"^^xsd:anyURI ;
  dcterms:hasFormat ex:ChronostratChart2017-02.pdf  ;
  dcterms:hasFormat ex:ChronostratChart2017-02.jpg ;
  dcat:distribution ex:timescale.zip ;
  dcat:distribution ex:d33937-jsonld ;
  dcat:distribution ex:d33937-nt ;
  dcat:distribution ex:d33937-rdf ;
  dcat:distribution ex:d33937-ttl ;
.
ex:d33937-jsonld  rdf:type dcat:Distribution ;
  dcat:downloadURL ex:isc2017.jsonld ;
  dcat:byteSize "698039"^^xsd:nonNegativeInteger ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/application/ld+json> ;
.
ex:d33937-nt  rdf:type dcat:Distribution ;
  dcat:downloadURL ex:isc2017.nt ;
  dcat:byteSize "2047874"^^xsd:nonNegativeInteger ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/application/n-triples> ;
.
ex:d33937-rdf  rdf:type dcat:Distribution ;
  dcat:downloadURL ex:isc2017.rdf ;
  dcat:byteSize "1600569"^^xsd:nonNegativeInteger ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/application/rdf+xml> ;
.
ex:d33937-ttl  rdf:type dcat:Distribution ;
  dcat:downloadURL ex:isc2017.ttl ;
  dcat:byteSize "531703"^^xsd:nonNegativeInteger ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/turtle> ;
.
```

本示例可从 DXWG DCAT 3 代码仓库的 csiro-dap-examples.ttl 和 csiro-stratchart_dcat3.ttl 获取。

可以使用其他 RDF 词汇表中的适当元素，连同 DCAT 的数据集描述符，给出相关资源性质的更多细节。例如，上面的示例可以更完整地表达如下（内嵌注释解释了图中的各个资源）：

[示例 57]

``` nohighlight
dap:d33937
  rdf:type dcat:Dataset ;
  dcterms:title "The data"@en ;
  dcterms:conformsTo <http://resource.geosciml.org/ontology/timescale/gts> ;
  dcterms:description "A set of RDF graphs representing the International [Chrono]stratigraphic Chart [...]"@en ;
  dcterms:identifier "https://doi.org/10.25919/5b4d2b83cbf2d" ;
  dcterms:issued "2018-07-07"^^xsd:date ;
  dcterms:license <https://creativecommons.org/licenses/by/4.0/> ;
  dcterms:publisher <http://www.csiro.au> ;
  dcterms:hasPart <http://stratigraphy.org/ICSchart/ChronostratChart2017-02.jpg> ;
  dcterms:hasPart <http://stratigraphy.org/ICSchart/ChronostratChart2017-02.pdf> ;
  dcterms:hasPart [
    rdf:type dcat:Dataset ;
    dcterms:conformsTo <https://www.w3.org/TR/owl2-overview/> ;
    dcterms:title "The ontology used for the data"@en ;
    dcterms:description "This is an RDF/OWL representation of the GeoSciML Geologic Timescale model ..."@en ;
    dcterms:issued "2011-01-01"^^xsd:date ;
    dcterms:modified "2017-04-28"^^xsd:date ;
    dcterms:title "Geologic Timescale model" ;
    dcterms:type <http://purl.org/adms/assettype/DomainModel> ;
    dcat:distribution [
      rdf:type dcat:Distribution ;
      dcterms:title "RDF/XML representation of the ontology used for the data"@en ;
      dcat:downloadURL <http://resource.geosciml.org/ontology/timescale/gts.rdf> ;
      dcat:mediaType <http://www.iana.org/assignments/media-types/application/rdf+xml> ;
    ] ;
    dcat:distribution [
      rdf:type dcat:Distribution ;
      dcterms:title "TTL representation of the ontology used for the data"@en ;
      dcat:downloadURL <http://resource.geosciml.org/ontology/timescale/gts.ttl> ;
      dcat:mediaType <http://www.iana.org/assignments/media-types/text/turtle> ;
    ] ;
    dcat:distribution [
      rdf:type dcat:Distribution ;
      dcterms:title "Webpage describing the ontology used for the data"@en ;
      dcat:downloadURL <http://resource.geosciml.org/ontology/timescale/gts.html> ;
      dcat:mediaType <http://www.iana.org/assignments/media-types/text/html> ;
    ] ;
    dcat:landingPage <http://resource.geosciml.org/ontology/timescale/gts> ;
  ] ;
  dcat:distribution [
    rdf:type dcat:Distribution ;
    dcterms:conformsTo <https://www.w3.org/TR/rdf-schema/> ;
    dcterms:title "RDF representation of the data"@en ;
    dcat:accessService [
      rdf:type dcat:DataService ;
      dcterms:conformsTo <https://www.w3.org/TR/sparql11-protocol/> ;
      dcterms:title "International Chronostratigraphic Chart hosted at Research Vocabularies Australia"@en ;
      dcterms:description "Service that supports queries to obtain RDF representations of subsets of the data"@en ;
      dcat:endpointURL <http://vocabs.ands.org.au/repository/api/sparql/csiro_international-chronostratigraphic-chart_2017> ;
      dcat:landingPage <https://vocabs.ands.org.au/viewById/196> ;
    ] ;
  ] ;
  dcat:distribution [
    rdf:type dcat:Distribution ;
    dcterms:identifier "isc2017.jsonld" ;
    dcterms:title "JSON-LD serialization of the RDF representation of the entire dataset"@en ;
    dcat:mediaType <http://www.iana.org/assignments/media-types/application/ld+json> ;
  ] ;
  dcat:distribution [
    rdf:type dcat:Distribution ;
    dcterms:identifier "isc2017.nt" ;
    dcterms:title "N-Triples serialization of the RDF representation of the entire dataset"@en ;
    dcat:mediaType <http://www.iana.org/assignments/media-types/application/n-triples> ;
  ] ;
  dcat:distribution [
    rdf:type dcat:Distribution ;
    dcterms:identifier "isc2017.rdf" ;
    dcterms:title "RDF/XML serialization of the RDF representation of the entire dataset"@en ;
    dcat:mediaType <http://www.iana.org/assignments/media-types/application/rdf+xml> ;
  ] ;
  dcat:distribution [
    rdf:type dcat:Distribution ;
    dcterms:identifier "isc2017.ttl" ;
    dcterms:title "TTL serialization of the RDF representation of the entire dataset"@en ;
    dcat:mediaType <http://www.iana.org/assignments/media-types/text/turtle> ;
  ] ;
  dcat:landingPage <https://data.csiro.au/dap/landingpage?pid=csiro:33937> ;
.

<http://stratigraphy.org/ICSchart/ChronostratChart2017-02.jpg>
  rdf:type foaf:Document ;
  dcterms:type <http://purl.org/dc/dcmitype/Image> ;
  dcterms:format  <http://www.iana.org/assignments/media-types/img/jpeg> ;
  dcterms:description "Coloured image representation of the International Chronostratigraphic Chart"@en ;
  dcterms:issued "2017-02-01"^^xsd:date ;
  dcterms:title "International Chronostratigraphic Chart"@en ;
.
<http://stratigraphy.org/ICSchart/ChronostratChart2017-02.pdf>
  rdf:type foaf:Document ;
  dcterms:type <http://purl.org/dc/dcmitype/Image> ;
  dcterms:format <http://www.iana.org/assignments/media-types/application/pdf> ;
  dcterms:description "Coloured image representation of the International Chronostratigraphic Chart"@en ;
  dcterms:issued "2017-02-01"^^xsd:date ;
  dcterms:title "International Chronostratigraphic Chart"@en ;
.
```

本示例可从 DXWG DCAT 3 代码仓库的 csiro-stratchart.ttl 获取。

### C.2 数据集溯源

数据集的溯源或业务情境可以使用 W3C 溯源本体 \[PROV-O\] 的元素来描述。

例如，从数据集描述到生成该数据集的项目的简单链接可以形式化如下（为清晰起见省略其他细节）：

[示例 58]

``` nohighlight
dap:atnf-P366-2003SEPT
  rdf:type dcat:Dataset ;
  dcterms:bibliographicCitation "Burgay, M; McLaughlin, M; Kramer, M; Lyne, A; Joshi, B; Pearce, G; D'Amico, N; Possenti, A; Manchester, R; Camilo, F (2017): Parkes observations for project P366 semester 2003SEPT. v1. CSIRO. Data Collection. https://doi.org/10.4225/08/598dc08d07bb7" ;
  dcterms:title "Parkes observations for project P366 semester 2003SEPT"@en ;
  dcat:landingPage <https://data.csiro.au/dap/landingpage?pid=csiro:P366-2003SEPT> ;
  prov:wasGeneratedBy dap:P366 ;
  .

dap:P366
  rdf:type prov:Activity ;
  dcterms:type <http://dbpedia.org/resource/Observation> ;
  prov:startedAtTime "2000-11-01"^^xsd:date ;
  prov:used dap:Parkes-radio-telescope ;
  prov:wasInformedBy dap:ATNF ;
  rdfs:label "P366 - Parkes multibeam high-latitude pulsar survey"@en ;
  rdfs:seeAlso <https://doi.org/10.1111/j.1365-2966.2006.10100.x> ;
  .
```

本示例可从 DXWG DCAT 3 代码仓库的 csiro-dap-examples.ttl 获取。

若干属性捕获了溯源信息，包括在引用和标题之内，但到该项目形式化描述的主要链接是通过 `prov:wasGeneratedBy`。项目的简略描述显示为一个 `prov:Activity`，尽管它未必是同一目录的一部分。注意由于该项目仍在进行，该活动没有结束日期。

更多溯源信息可以使用 PROV 的其他*起点属性*（starting point properties）提供，特别是 `prov:wasAttributedTo`（链接到与数据集生产相关联的代理）和 `prov:wasDerivedFrom`（链接到前身数据集）。二者都对 DCAT 中已使用的都柏林核心属性构成补充，如下：

-   `prov:wasAttributedTo` 提供到各类相关代理（如项目资助方、管理者、数据集所有者等）的通用链接，这些代理无法用 `dcterms:creator`、`dcterms:contributor` 或 `dcterms:publisher` 恰当刻画。
-   与不一定是前一数据集的 `dcterms:source` 相比，`prov:wasDerivedFrom` 支持与输入或前身数据集之间更具体的关系。

用于资源署名与相互关系的*限定属性*的更多模式见第 15 节"限定关系"。

### C.3 关联数据集与出版物

数据集常与出版物（学术文章、报告等）相关联，DCAT 依赖属性 `dcterms:isReferencedBy` 提供将关于某数据集的出版物链接到该数据集的方式。

以下示例展示发布于 Dryad 存储库的一个数据集如何链接到发表于《Nature Scientific Data》期刊的一篇出版物：

[示例 59]

``` nohighlight
ex:globtherm
  dcterms:title "Data from: GlobTherm, a global database on thermal tolerances for aquatic and terrestrial organisms"@en ;
  dcterms:description "How climate affects species distributions is a longstanding question receiving renewed interest owing to the need to predict the impacts of global warming on biodiversity. Is climate change forcing species to live near their critical thermal limits? Are these limits likely to change through natural selection? These and other important questions can be addressed with models relating geographical distributions of species with climate data, but inferences made with these models are highly contingent on non-climatic factors such as biotic interactions. Improved understanding of climate change effects on species will require extensive analysis of thermal physiological traits, but such data are scarce and scattered. To overcome current limitations, we created the GlobTherm database. The database contains experimentally derived species' thermal tolerance data currently comprising over 2,000 species of terrestrial, freshwater, intertidal and marine multicellular algae, plants, fungi, and animals. The GlobTherm database will be maintained and curated by iDiv with the aim of expanding it, and enable further investigations on the effects of climate on the distribution of life on Earth."@en ;
  dcterms:identifier "https://doi.org/10.5061/dryad.1cv08"^^xsd:anyURI ;
  dcterms:creator <https://orcid.org/0000-0002-7883-3577> ;
  dcterms:relation <https://doi.org/10.5061/dryad.1cv08/6> ;
  dcterms:relation <https://doi.org/10.5061/dryad.1cv08/7> ;
  dcterms:isReferencedBy <https://doi.org/10.1038/sdata.2018.22>.
```

本示例可从 DXWG DCAT 3 代码仓库的 dryad-globtherm-sdata.ttl 获取。

### C.4 数据服务

数据服务可以使用 DCAT 描述。分类器 `dcterms:type`、`dcterms:conformsTo` 和 `dcat:endpointDescription` 的取值逐级提供关于某服务的更多细节，而该服务的实际端点由 `dcat:endpointURL` 给出。

第一个示例描述由欧洲环境署（EEA）托管的数据目录。它被分类为 `dcat:DataService`，且 `dcterms:type` 设为 INSPIRE 空间数据服务类型分类 \[INSPIRE-SDST\] 中的"discovery"（发现）。

本示例可从 DXWG DCAT 3 代码仓库的 eea-csw.ttl 获取。

[示例 60]

``` nohighlight
ex:EEA-CSW-Endpoint
  rdf:type dcat:DataService ;
  dcterms:type <http://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceCategory/infoCatalogueService> ;
  dcterms:accessRights <http://publications.europa.eu/resource/authority/access-right/PUBLIC> ;
  dcterms:conformsTo <http://www.opengis.net/def/serviceType/ogc/csw> ;
  dcterms:description "The EEA public catalogue of spatial datasets references
    the spatial datasets used by the European Environment Agency as well as
    the spatial datasets produced by or for the EEA. In the latter case,
    when datasets are publicly available, a link to the location from where
    they can be downloaded is included in the dataset's metadata. The
    catalogue has been initially populated with the most important spatial
    datasets already available on the data&maps section of the EEA website
    and is currently updated with any newly published spatial dataset."@en ;
  dcterms:identifier "eea-sdi-public-catalogue" ;
  dcterms:issued "2012-01-01"^^xsd:date ;
  dcterms:license <https://creativecommons.org/licenses/by/2.5/dk/> ;
  dcterms:spatial [
    rdf:type dcterms:Location ;
    dcat:bbox "POLYGON((-180 90,180 90,180 -90,-180 -90,-180 90))"^^gsp:wktLiteral ;
  ] ;
  dcterms:title "European Environment Agency's public catalogue of spatial datasets."@en ;
  dcterms:type <http://inspire.ec.europa.eu/metadata-codelist/ResourceType/service> ;
  dcterms:type <http://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/discovery> ;
  dcat:contactPoint ex:EEA ;
  dcat:endpointDescription <https://sdi.eea.europa.eu/catalogue/srv/eng/csw?service=CSW&request=GetCapabilities> ;
  dcat:endpointURL <http://sdi.eea.europa.eu/catalogue/srv/eng/csw> ;
.
```

示例 61 展示由澳大利亚地球科学局托管的一个数据集，可从三个不同的服务获取——由各服务描述的 `dcat:servesDataset` 属性值所指示。这些服务被分类为 `dcat:DataService`，且 `dcterms:type` 设为 INSPIRE 空间数据服务类型分类 \[INSPIRE-SDST\] 中的"download"（下载）和"view"（查看）。

示例 61 可从 DXWG DCAT 3 代码仓库的 ga-courts.ttl 获取。

[示例 61]

``` nohighlight
ga-courts:jc
  rdf:type dcat:Dataset ;
  dcterms:description "The dataset contains spatial locations, in point format, of the Australian High Court, Australian Federal Courts and the Australian Magistrates Courts."@en ;
  dcterms:spatial [
    rdf:type dcterms:Location ;
      dcat:bbox """<http://www.opengis.net/def/crs/EPSG/0/4283> POLYGON((
      -42.885989 115.864566 , -12.460578 115.864566 ,
      -12.460578 153.276835 , -42.885989 153.276835 ,
      -42.885989 115.864566 
    ))"""^^geosparql:wktLiteral ;
  ] ;
  dcterms:title "Judicial Courts"@en ;
  dcterms:type <http://purl.org/dc/dcmitype/Dataset> ;
  dcat:landingPage <https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/cc365600-294a-597d-e044-00144fdd4fa6> ;
.

ga-courts:jc-esri
  rdf:type dcat:DataService ;
  dcterms:conformsTo <https://developers.arcgis.com/rest/> ;
  dcterms:description "This web service provides access to the National Judicial Courts dataset and presents the spatial locations of all the known Australian High Courts, Australian Federal Courts and the Australian Federal Circuit Courts located within Australia, all complemented with feature attribution."@en ;
  dcterms:identifier "2b8540c8-4a43-144d-e053-12a3070a3ff7" ;
  dcterms:title "National Judicial Courts MapServer"@en ;
  dcterms:type <http://purl.org/dc/dcmitype/Service> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/download> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/view> ;
  dcat:endpointURL <http://services.ga.gov.au/gis/rest/services/Judicial_Courts/MapServer> ;
  dcat:landingPage <https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/2b8540c8-4a43-144d-e053-12a3070a3ff7> ;
  dcat:servesDataset ga-courts:jc ;
.

ga-courts:jc-wfs
  rdf:type dcat:DataService ;
  dcterms:conformsTo <http://www.opengis.net/def/serviceType/ogc/wfs/2.0.0> ;
  dcterms:conformsTo <http://www.opengis.net/def/serviceType/ogc/wfs/1.1.0> ;
  dcterms:conformsTo <http://www.opengis.net/def/serviceType/ogc/wfs/1.0.0> ;
  dcterms:description "This web service provides access to the National Judicial Courts dataset and presents the spatial locations of all the known Australian High Courts, Australian Federal Courts and the Australian Federal Circuit Courts located within Australia, all complemented with feature attribution."@en ;
  dcterms:identifier "2b8540c8-4a42-144d-e053-12a3070a3ff7" ;
  dcterms:title "National Judicial Courts WFS"@en ;
  dcterms:type <http://purl.org/dc/dcmitype/Service> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/download> ;
  dcat:endpointDescription <http://services.ga.gov.au/gis/services/Judicial_Courts/MapServer/WFSServer?request=GetCapabilities&service=WFS> ;
  dcat:endpointURL <http://services.ga.gov.au/gis/services/Judicial_Courts/MapServer/WFSServer> ;
  dcat:landingPage <https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/2b8540c8-4a42-144d-e053-12a3070a3ff7> ;
  dcat:servesDataset ga-courts:jc ;
.

ga-courts:jc-wms
  rdf:type dcat:DataService ;
  dcterms:conformsTo <http://www.opengis.net/def/serviceType/ogc/wms/1.3> ;
  dcterms:description "This web service provides access to the National Judicial Courts dataset and presents the spatial locations of all the known Australian High Courts, Australian Federal Courts and the Australian Federal Circuit Courts located within Australia, all complemented with feature attribution."@en ;
  dcterms:identifier "2b8540c8-4a41-144d-e053-12a3070a3ff7" ;
  dcterms:title "National Judicial Courts WMS"@en ;
  dcterms:type <http://purl.org/dc/dcmitype/Service> ;
  dcterms:type <https://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/view> ;
  dcat:endpointDescription <http://services.ga.gov.au/gis/services/Judicial_Courts/MapServer/WMSServer?request=GetCapabilities&service=WMS> ;
  dcat:endpointURL <http://services.ga.gov.au/gis/services/Judicial_Courts/MapServer/WMSServer> ;
  dcat:landingPage <https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/2b8540c8-4a41-144d-e053-12a3070a3ff7> ;
  dcat:servesDataset ga-courts:jc ;
.
```

### C.5 压缩与打包的分发

第一个示例是一个分发包，其可下载文件被压缩为 GZIP 文件。

[示例 62]

``` nohighlight
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dcterms: <http://purl.org/dc/terms/> .

<https://data.gov.cz/zdroj/datová-sada/247025684/22> a dcat:Distribution ;
  dcat:downloadURL <https://mvcr1.opendata.cz/czechpoint/2007.csv.gz> ;
  dcterms:license <https://data.gov.cz/podmínky-užití/volný-přístup/> ;
  dcterms:conformsTo <https://mvcr1.opendata.cz/czechpoint/2007.json> ;
  dcterms:format <http://publications.europa.eu/resource/authority/file-type/CSV> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  dcat:compressFormat <http://www.iana.org/assignments/media-types/application/gzip>
.
```

第二个示例是一个分发，其若干文件被打包成 TAR 文件。

[示例 63]

``` nohighlight
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dcterms: <http://purl.org/dc/terms/> .

<https://data.gov.cz/zdroj/datová-sada/247025684/22> a dcat:Distribution ;
  dcat:downloadURL <https://mvcr1.opendata.cz/czechpoint/data.tar> ;
  dcterms:license <https://data.gov.cz/podmínky-užití/volný-přístup/> ;
  dcterms:conformsTo <https://mvcr1.opendata.cz/czechpoint/2007.json> ;
  dcterms:format <http://publications.europa.eu/resource/authority/file-type/CSV> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  dcat:packageFormat <http://publications.europa.eu/resource/authority/file-type/TAR>
.
```

第三个示例是一个分发，其若干文件被打包成 TAR 文件后又压缩为 GZIP 文件。

[示例 64]

``` nohighlight
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dcterms: <http://purl.org/dc/terms/> .

<https://data.gov.cz/zdroj/datová-sada/247025684/22> a dcat:Distribution ;
  dcat:downloadURL <https://mvcr1.opendata.cz/czechpoint/data.tar.gz> ;
  dcterms:conformsTo <https://mvcr1.opendata.cz/czechpoint/2007.json> ;
  dcterms:license <https://data.gov.cz/podmínky-užití/volný-přístup/> ;
  dcterms:format <http://publications.europa.eu/resource/authority/file-type/CSV> ;
  dcat:mediaType <http://www.iana.org/assignments/media-types/text/csv> ;
  dcat:packageFormat <http://publications.europa.eu/resource/authority/file-type/TAR> ;
  dcat:compressFormat <http://www.iana.org/assignments/media-types/application/gzip>
  .
```

这些示例可从 DXWG DCAT 3 代码仓库的 compress-and-package.ttl 获取。
## 附录 D 变更历史

完整的变更日志可在 GitHub 上获取（https://github.com/w3c/dxwg/commits/gh-pages/dcat）。

## 附录 E 自 2024 年 1 月 18 日候选推荐标准快照以来的变更

本文档自 2024 年 1 月 18 日候选推荐标准快照 \[VOCAB-DCAT-3-20240118\] 以来经历了以下变更：

-   按议题 #1581、#1583、#1591 中的建议所做的编辑性修正。

-   修复了指向 SPDX 2.2 的错误链接——见议题 #1592。

-   移除了状态部分中对其特性"存在风险"（at risk）的说明，因为这些特性的实现已收集于实现报告中。

## 附录 F 自 2022 年 5 月 10 日第四个公开工作草稿以来的变更

本文档自 2022 年 5 月 10 日 DCAT 3 第四个公开工作草稿 \[VOCAB-DCAT-3-20220510\] 以来经历了以下变更：

-   6.6.5 属性：spatial resolution（空间分辨率）与 6.8.13 属性：spatial resolution（空间分辨率）的推荐值域已扩展，在 `xsd:decimal` 之外纳入了 `xsd:double`——见议题 #1536。

-   更新了第 17 节"安全与隐私考量"，纳入了关于完整性与真实性的建议——见议题 #1526。

-   更新了 6.4.9 属性：language（语言）的使用说明，为在多语言分发中使用 `dcterms:language` 提供指引——见议题 #1532。

-   新增了与 BCP 47 相关的提醒——见议题 #959。

-   更新了示例 36（11.4"版本管理的互补方法"），以说明如何用 OWL 和 DCAT 对 DCAT 3 进行版本管理。

-   全文档的编辑性与缺陷修正。

## 附录 G 自 2022 年 1 月 11 日第三个公开工作草稿以来的变更

本文档自 2022 年 1 月 11 日 DCAT 3 第三个公开工作草稿 \[VOCAB-DCAT-3-20220111\] 以来经历了以下变更：

-   编辑性修正：统一全文档中"item"与"resource"的不一致用法，在指称 `dcat:Resource` 的实例时以"resource"替换"item"——见议题 #1490。此次修订影响了 6.4"类：Cataloged Resource（编目资源）"中以下术语的定义和/或使用说明：6.4.5 属性：description（描述）、6.4.6 属性：title（标题）、6.4.7 属性：release date（发布日期）、6.4.8 属性：update/modification date（更新/修改日期）、6.4.9 属性：language（语言）、6.4.10 属性：publisher（发布者）、6.4.11 属性：identifier（标识符）、6.4.14 属性：relation（关系）。

-   新增示例 45（14.2.1"对某标准的一致性"）及引言段落，说明如何在 `dcat:CatalogRecord` 上使用属性 `dcterms:conformsTo`——见议题 #1489。

-   在第 7 节"逆属性的使用"中新增属性 `dcat:inCatalog` 作为 `dcat:resource` 的逆属性——见议题 #1484。

-   更新了图 1 中的类图，使其与规范当前版本对齐。特别是：

    -   新增了新定义的属性——见议题 #1469。
    -   移除了第 7 节"逆属性的使用"中列出的逆属性——见议题 #1410 和 #1413。
    -   移除了 RDF 定义中不存在的基数限制——见 2022 年 3 月 8 日第 3 号决议。

-   在第 7 节"逆属性的使用"中新增属性 `dcat:seriesMember` 作为 `dcat:inSeries` 的逆属性——见议题 #1335。

-   新增示例 39（12.1"如何指明数据集系列"）及引言段落，说明如何结合数据集系列与数据集版本——见议题 #1409。

-   定义了新属性 `dcat:resource` 以将 `dcat:Catalog` 链接到 `dcat:Resource`，从而替代 DCAT 2 中为此目的引入的属性 `dcterms:hasPart`。因此，属性 `dcat:dataset`、`dcat:service` 和 `dcat:catalog` 被修订为 `dcat:resource` 的子属性——见议题 #1469。

-   在 `dcat:Resource` 下新增属性 `dcterms:hasPart`——见议题 #1469。

-   修正了示例 15（第 8 节"可解引用标识符"）中不一致的 URI——见议题 #1459。

-   对齐了属性 `dcat:dataset`、`dcat:service`、`dcat:catalog` 的定义——见议题 #1465。

-   修订了属性 `dcat:version` 的定义，明确版本指示符可以是数字或文本——见议题 #1442。

-   修订了示例 62、63、64（C.5"压缩与打包的分发"），在取值与 `dcat:downloadURL` 相同 URL 时移除属性 `dcat:accessURL` 的所有出现——见议题 #1437。

-   修订了属性 `dcat:packageFormat` 的使用说明，将 ZIP 格式纳入打包格式示例——见议题 #1438。

-   对 5.1"DCAT 范围"的编辑性修正——见议题 #1440。

## 附录 H 自 2021 年 5 月 4 日第二个公开工作草稿以来的变更

本文档自 2021 年 5 月 4 日 DCAT 3 第二个公开工作草稿 \[VOCAB-DCAT-3-20210504\] 以来经历了以下变更：

-   新增第 7 节"逆属性的使用"，并从第 6 节"词汇表规范"中移除了属性 `dcat:isVersionOf`、`dcat:next` 和 `dcterms:isReplacedBy`——见议题 #1336。

-   新增第 18 节"无障碍考量"——见议题 #1358。

-   修订了 UML 图——见议题 #1383、#1294、#1252。

-   修订了 `dcat:Resource` 的使用说明——见议题 #1388。

-   澄清了 `dcterms:identifier` 的范围——见议题 #771。

-   更新了 5.3"基本示例"，使其讲述更连贯的故事（见议题 #1155），并使用 `dcterms:PeriodOfTime`、`dcat:startDate` 和 `dcat:endDate` 表达时间覆盖范围。

-   修订了属性 `dcat:bbox` 和 `dcat:centroid` 的使用说明，更清楚地表明它们只应与几何字面量一起使用——见议题 #1359。

-   属性 `dcat:theme` 被显式定义为 OWL 对象属性并去掉了其值域；改进了 `dcat:themeTaxonomy` 使用说明的一致性——见议题 #1364 和 #1153。

## 附录 I 自 2020 年 12 月 17 日第一个公开工作草稿以来的变更

本文档自 2020 年 12 月 17 日 DCAT 3 第一个公开工作草稿 \[VOCAB-DCAT-3-20201217\] 以来经历了以下变更：

-   扩展了 5.3"基本示例"，纳入两种不同语言（英语和西班牙语）的标题、标签和关键词，以说明语言标签的使用。

-   6.8.12 属性：byte size（字节大小）的推荐值域从 `xsd:decimal` 改为 `xsd:nonNegativeInteger`。

-   修订了第 11 节"版本管理"，专门聚焦于由资源修订产生的版本，并遵循 \[PAV\] 方法来指定版本链与层次——前一版本、下一版本、当前版本、最后版本。特别是：

    -   按照新范围修订了引言文本。
    -   移除了关于"版本类型"的小节（链接到先前版本），并新增一小节描述如何指定版本间的关系。
    -   不再支持使用属性 `owl:backwardCompatibleWith` 和 `owl:incompatibleWith` 指定版本间的向后（不）兼容性（原包含于 11.2"版本信息"）。
    -   在末尾新增一小节，将 DCAT 版本管理方法与 OWL、\[DCTERMS\] 和 \[PROV-O\] 中使用的方法进行比较。

    其余各节仅含编辑性变更。

-   更新了 6.4"类：Cataloged Resource（编目资源）"，纳入第 11 节"版本管理"所示属性的定义。

-   修订了第 12 节"数据集系列"，使数据集系列成为数据目录的一等公民，并引入链接数据集系列与数据集的新属性。特别是：

    -   定义了新类 `dcat:DatasetSeries`（见 6.7"类：Dataset Series（数据集系列）"）——见议题 #1272。
    -   向 6.6"类：Dataset（数据集）"新增属性 `dcat:inSeries`——见议题 #1307。
    -   向 6.4"类：Cataloged Resource（编目资源）"新增属性 `dcat:first`、`dcat:prev`、`dcat:next` 和 `dcat:last`——见议题 #1308。

-   向 6.8"类：Distribution（分发）"新增属性 `spdx:checksum`；新增类 `spdx:Checksum`（见 6.17"类：Checksum（校验和）"）及其属性 `spdx:algorithm` 和 `spdx:checksumValue`——见议题 #1287。

-   修订了属性 `locn:geometry` 的值域，使其与 \[LOCN\] 中的定义对齐。该属性的使用说明也做了修订，明确它既可以与几何字面量一起使用，也可以与类一起使用——见议题 #1293。

-   向第 9 节"许可与权利声明"新增示例——见议题 #676 和 #1333。

-   将全文档中的 \[DCTERMS\] 命名空间前缀 `dct:` 替换为 `dcterms:`——见议题 #1314。

-   修正了全文档中"URI"与"IRI"的不一致使用——见议题 #1341。

-   移除了示例 31 中展示使用 \[W3C-BASIC-GEO\] 指定点几何示例的注记——见议题 #1347。

-   修订了类和属性的文本描述，澄清目录中的资源不限于数据集和数据服务——见议题 #1349。

-   修正了属性标签的不一致使用——见议题 #1350。

-   更新了 `dcat:catalog` 的定义——见议题 #1156。

## 附录 J 自 2020 年 2 月 4 日 W3C 推荐标准以来的变更

本文档自 2020 年 2 月 4 日 DCAT 2 W3C 推荐标准 \[VOCAB-DCAT-2-20200204\] 以来经历了以下变更：

-   更新了关于"松散结构的目录"的示例，以更具体的子关系替换 `dcterms:relation`，并强调 `dcterms:hasPart` 的使用。
-   扩展了第 11 节"版本管理"，纳入处理版本增量（议题 #89）、版本发布日期（议题 #91）、版本标识符（议题 #92）、版本兼容性（议题 #1258）和资源状态（议题 #1238）的草案指引。
-   新增第 12 节"数据集系列"，以起草关于数据集系列的指引（议题 #868）并展示相关示例（议题 #806）。

## 附录 K 参考文献

### K.1 规范性引用文献

\[DC11\]
Dublin Core Metadata Element Set, Version 1.1. DCMI. 14 June 2012. DCMI Recommendation. URL: http://dublincore.org/documents/dces/

\[DCTERMS\]
DCMI Metadata Terms. DCMI Usage Board. DCMI. 20 January 2020. DCMI Recommendation. URL: https://www.dublincore.org/specifications/dublin-core/dcmi-terms/

\[DWBP\]
Data on the Web Best Practices. Bernadette Farias Loscio; Caroline Burle; Newton Calegari. W3C. 31 January 2017. W3C Recommendation. URL: https://www.w3.org/TR/dwbp/

\[FOAF\]
FOAF Vocabulary Specification 0.99 (Paddington Edition). Dan Brickley; Libby Miller. FOAF project. 14 January 2014. URL: http://xmlns.com/foaf/spec

\[GeoSPARQL\]
OGC GeoSPARQL - A Geographic Query Language for RDF Data. Nicholas J. Car; Timo Homburg; Matthew Perry; Frans Knibbe; Simon J.D. Cox; Joseph Abhayaratna; Mathias Bonduel; Paul J. Cripps; Krzysztof Janowicz. OGC. 29 January 2024. OGC Standard. URL: https://docs.ogc.org/is/22-047r1/22-047r1.html

\[IANA-MEDIA-TYPES\]
Media Types. IANA. URL: https://www.iana.org/assignments/media-types/

\[LOCN\]
ISA Programme Location Core Vocabulary. Andrea Perego; Michael Lutz. European Commission. 23 March 2015. Second version in w3.org/ns space. URL: https://www.w3.org/ns/locn

\[ODRL-MODEL\]
ODRL Information Model 2.2. Renato Iannella; Serena Villata. W3C. 15 February 2018. W3C Recommendation. URL: https://www.w3.org/TR/odrl-model/

\[ODRL-VOCAB\]
ODRL Vocabulary & Expression 2.2. Renato Iannella; Michael Steidl; Stuart Myles; Víctor Rodríguez-Doncel. W3C. 15 February 2018. W3C Recommendation. URL: https://www.w3.org/TR/odrl-vocab/

\[OWL-TIME\]
Time Ontology in OWL. Simon Cox; Chris Little. W3C. 15 November 2022. W3C Candidate Recommendation. URL: https://www.w3.org/TR/owl-time/

\[OWL2-OVERVIEW\]
OWL 2 Web Ontology Language Document Overview (Second Edition). W3C OWL Working Group. W3C. 11 December 2012. W3C Recommendation. URL: https://www.w3.org/TR/owl2-overview/

\[OWL2-SYNTAX\]
OWL 2 Web Ontology Language Structural Specification and Functional-Style Syntax (Second Edition). Boris Motik; Peter Patel-Schneider; Bijan Parsia. W3C. 11 December 2012. W3C Recommendation. URL: https://www.w3.org/TR/owl2-syntax/

\[PAV\]
PAV - Provenance, Authoring and Versioning. Version 2.3.1. Paolo Ciccarese; Stian Soiland-Reyes. Mind Informatics. 16 March 2015. URL: https://pav-ontology.github.io/pav/

\[PROV-O\]
PROV-O: The PROV Ontology. Timothy Lebo; Satya Sahoo; Deborah McGuinness. W3C. 30 April 2013. W3C Recommendation. URL: https://www.w3.org/TR/prov-o/

\[RDF-SCHEMA\]
RDF Schema 1.1. Dan Brickley; Ramanathan Guha. W3C. 25 February 2014. W3C Recommendation. URL: https://www.w3.org/TR/rdf-schema/

\[RDF-SYNTAX-GRAMMAR\]
RDF 1.1 XML Syntax. Fabien Gandon; Guus Schreiber. W3C. 25 February 2014. W3C Recommendation. URL: https://www.w3.org/TR/rdf-syntax-grammar/

\[RFC2119\]
Key words for use in RFCs to Indicate Requirement Levels. S. Bradner. IETF. March 1997. Best Current Practice. URL: https://www.rfc-editor.org/rfc/rfc2119

\[RFC8174\]
Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words. B. Leiba. IETF. May 2017. Best Current Practice. URL: https://www.rfc-editor.org/rfc/rfc8174

\[SKOS-REFERENCE\]
SKOS Simple Knowledge Organization System Reference. Alistair Miles; Sean Bechhofer. W3C. 18 August 2009. W3C Recommendation. URL: https://www.w3.org/TR/skos-reference/

\[SPDX\]
SPDX 2.2. SPDX. URL: https://spdx.org/rdf/spdx-terms-v2.2/

\[UNDERSTANDING-WCAG20\]
Understanding WCAG 2.0. Michael Cooper; Andrew Kirkpatrick; Joshue O'Connor et al. W3C. 21 September 2023. W3C Working Group Note. URL: https://www.w3.org/TR/UNDERSTANDING-WCAG20/

\[VCARD-RDF\]
vCard Ontology - for describing People and Organizations. Renato Iannella; James McKinney. W3C. 22 May 2014. W3C Working Group Note. URL: https://www.w3.org/TR/vcard-rdf/

\[VOCAB-ADMS\]
Asset Description Metadata Schema (ADMS). Phil Archer; Gofran Shukair. W3C. 1 August 2013. W3C Working Group Note. URL: https://www.w3.org/TR/vocab-adms/

\[VOCAB-DCAT\]
Data Catalog Vocabulary (DCAT). Fadi Maali; John Erickson. W3C. 4 February 2020. W3C Recommendation. URL: https://www.w3.org/TR/vocab-dcat/

\[XMLSCHEMA11-2\]
W3C XML Schema Definition Language (XSD) 1.1 Part 2: Datatypes. David Peterson; Sandy Gao; Ashok Malhotra; Michael Sperberg-McQueen; Henry Thompson; Paul V. Biron et al. W3C. 5 April 2012. W3C Recommendation. URL: https://www.w3.org/TR/xmlschema11-2/

### K.2 说明性引用文献

\[ADMS-SKOS\]
Joinup. ADMS Controlled Vocabularies. European Commission. URL: https://web.archive.org/web/20210521035614/https://joinup.ec.europa.eu/svn/adms/ADMS_v1.00/ADMS_SKOS_v1.00.html

\[ANNOTATION-VOCAB\]
Web Annotation Vocabulary. Robert Sanderson; Paolo Ciccarese; Benjamin Young. W3C. 23 February 2017. W3C Recommendation. URL: https://www.w3.org/TR/annotation-vocab/

\[BCP47\]
Tags for Identifying Languages. A. Phillips, Ed.; M. Davis, Ed.. IETF. September 2009. Best Current Practice. URL: https://www.rfc-editor.org/rfc/rfc5646

\[CSW\]
Catalogue Services 3.0 - General Model. Douglas Nebert; Uwe Voges; Lorenzo Bigagli. OGC. 10 June 2016. URL: http://www.opengeospatial.org/standards/cat

\[DataCite\]
DataCite Metadata Schema. DataCite Metadata Working Group. DataCite e.V. 22 January 2024. URL: https://schema.datacite.org/

\[DATETIME\]
Date and Time Formats. W3C. 27 August 1998. W3C Working Group Note. URL: https://www.w3.org/TR/NOTE-datetime

\[DATS\]
Data Tag Suite. Alejandra Gonzalez-Beltran; Philippe Rocca-Serra. NIH Big Data 2 Knowledge bioCADDIE and NIH Data Commons projects. 2016. URL: https://datatagsuite.github.io/docs/html/

\[DBPEDIA-ONT\]
DBPedia ontology. URL: http://dbpedia.org/ontology/

\[DCAP\]
Guidelines for Dublin Core Application Profiles. Karen Coyle; Thomas Baker. DCMI. 18 May 2009. DCMI Recommended Resource. URL: http://dublincore.org/documents/profile-guidelines/

\[DCAT-AP\]
DCAT Application Profile for data portals in Europe. Version 2.0.1. European Commission. 8 June 2020. URL: https://joinup.ec.europa.eu/solution/dcat-application-profile-data-portals-europe

\[DCAT-AP-IT\]
Profilo metadatazione DCAT-AP_IT. AgID & Team Digitale. URL: https://docs.italia.it/italia/daf/linee-guida-cataloghi-dati-dcat-ap-it/it/stabile/dcat-ap_it.html

\[DCAT-AP-NO\]
Standard for beskrivelse av datasett, datatjenester og datakataloger (DCAT-AP-NO). URL: https://data.norge.no/specification/dcat-ap-no/

\[DCAT-AP-SE\]
DCAT-AP-SE: Clarifications, translations and explanations of DCAT-AP for Sweden. Matthias Palmér. URL: https://docs.dataportal.se/dcat/en/

\[DCAT-AP.de\]
Vokabulare und Dokumente für DCAT-AP.de. URL: https://dcat-ap.de/def/

\[DCAT-BE\]
Linking data portals across Belgium. URL: http://dcat.be/

\[DCAT-UCR\]
Dataset Exchange Use Cases and Requirements. Jaroslav Pullmann; Rob Atkinson; Antoine Isaac; Ixchel Faniel. W3C. 17 January 2019. W3C Working Group Note. URL: https://www.w3.org/TR/dcat-ucr/

\[DOAP\]
Description of a Project. Edd Wilder-James. URL: https://github.com/ewilderj/doap/wiki

\[EARL10-Schema\]
Evaluation and Report Language (EARL) 1.0 Schema. Shadi Abou-Zahra. W3C. 2 February 2017. W3C Working Group Note. URL: https://www.w3.org/TR/EARL10-Schema/

\[EUV-AR\]
Named Authority List: Access rights. Publications Office of the European Union. URL: https://publications.europa.eu/en/web/eu-vocabularies/at-dataset/-/resource/dataset/access-right

\[EUV-CS\]
Named Authority List: Concept statuses. Publications Office of the European Union. URL: https://publications.europa.eu/en/web/eu-vocabularies/at-dataset/-/resource/dataset/concept-status

\[EUV-DS\]
Named Authority List: Dataset statuses. Publications Office of the European Union. URL: https://publications.europa.eu/en/web/eu-vocabularies/at-dataset/-/resource/dataset/dataset-status

\[FAIR\]
The FAIR Guiding Principles for scientific data management and stewardship. Mark D. Wilkinson et al. Nature. Scientific Data, vol. 3, Article nr. 160018. URL: https://doi.org/10.1038/sdata.2016.18

\[GeoDCAT-AP\]
GeoDCAT-AP: A geospatial extension for the DCAT application profile for data portals in Europe. European Commission. 23 December 2020. URL: https://semiceu.github.io/GeoDCAT-AP/releases/

\[GeoDCAT-AP-IT\]
GeoDCAT-AP in Italy, the national guidelines published. URL: https://web.archive.org/web/20200506120557/https://joinup.ec.europa.eu/collection/semantic-interoperability-community-semic/news/geodcat-apit

\[HCLS-Dataset\]
Dataset Descriptions: HCLS Community Profile. Alasdair Gray; M. Scott Marshall; Michel Dumontier. W3C. 14 May 2015. W3C Working Group Note. URL: https://www.w3.org/TR/hcls-dataset/

\[HTML-RDFa\]
HTML+RDFa 1.1 - Second Edition. Manu Sporny. W3C. 17 March 2015. W3C Recommendation. URL: https://www.w3.org/TR/html-rdfa/

\[HYDRA\]
Hydra Core Vocabulary. Markus Lanthaler. Hydra W3C Community Group. 15 March 2018. Unofficial Draft. URL: https://www.hydra-cg.com/spec/latest/core/

\[IANA-RELATIONS\]
Link Relations. IANA. URL: https://www.iana.org/assignments/link-relations/

\[IANA-URI-SCHEMES\]
Uniform Resource Identifier (URI) Schemes. IANA. URL: https://www.iana.org/assignments/uri-schemes/uri-schemes.xhtml

\[INSPIRE-DoC\]
INSPIRE Registry: Degrees of conformity. European Commission. URL: http://inspire.ec.europa.eu/metadata-codelist/DegreeOfConformity/

\[INSPIRE-SDST\]
INSPIRE Registry: Spatial data service types. European Commission. URL: http://inspire.ec.europa.eu/metadata-codelist/SpatialDataServiceType/

\[ISO-19115\]
Geographic information -- Metadata. ISO/TC 211. ISO. 2003. International Standard. URL: https://www.iso.org/standard/26020.html

\[ISO-19115-1\]
Geographic information -- Metadata -- Part 1: Fundamentals. ISO/TC 211. ISO. 2014. International Standard. URL: https://www.iso.org/standard/53798.html

\[ISO-19128\]
Geographic information -- Web map server interface. ISO/TC 211. ISO. 2005. International Standard. URL: https://www.iso.org/standard/32546.html

\[ISO-19135\]
Geographic information -- Procedures for item registration. ISO/TC 211. ISO. 2005. International Standard. URL: https://www.iso.org/standard/32553.html

\[ISO-19142\]
Geographic information -- Web Feature Service. ISO/TC 211. ISO. 2010. International Standard. URL: https://www.iso.org/standard/42136.html

\[ISO-26324\]
Information and documentation -- Digital object identifier system. ISO/TC 46/SC 9. ISO. 2012. International Standard. URL: https://www.iso.org/standard/43506.html

\[ISO-IEC-25012\]
ISO/IEC 25012 - Data Quality model. URL: http://iso25000.com/index.php/en/iso-25000-standards/iso-25012

\[JSON-LD\]
JSON-LD 1.0. Manu Sporny; Gregg Kellogg; Markus Lanthaler. W3C. 3 November 2020. W3C Recommendation. URL: https://www.w3.org/TR/json-ld/

\[LinkedDataPatterns\]
Linked Data Patterns: A pattern catalogue for modelling, publishing, and consuming Linked Data. Leigh Dodds; Ian Davis. 31 May 2012. URL: http://patterns.dataincubator.org/book/

\[N3\]
Notation3 (N3): A readable RDF syntax. Tim Berners-Lee; Dan Connolly. W3C. 14 January 2008. W3C Team Submission. URL: https://www.w3.org/TeamSubmission/2008/SUBM-n3-20080114/

\[netCDF\]
Network Common Data Form (NetCDF). UNIDATA. URL: https://www.unidata.ucar.edu/software/netcdf/

\[ODRS\]
Open Data Rights Statement Vocabulary. Leigh Dodds. ODI. 29 July 2013. URL: http://schema.theodi.org/odrs

\[OpenAPI\]
OpenAPI Specification. Darrell Miller; Jason Harmon; Jeremy Whitlock; Marsh Gardiner; Mike Ralphson; Ron Ratovsky; Tony Tam; Uri Sarid. OpenAPI Initiative. URL: https://www.openapis.org/

\[OpenSearch\]
OpenSearch 1.1 Draft 6. DeWitt Clinton. OpenSearch. 17 April 2018. URL: https://github.com/dewitt/opensearch/blob/master/opensearch-1-1-draft-6.md

\[RDF11-CONCEPTS\]
RDF 1.1 Concepts and Abstract Syntax. Richard Cyganiak; David Wood; Markus Lanthaler. W3C. 25 February 2014. W3C Recommendation. URL: https://www.w3.org/TR/rdf11-concepts/

\[RDF11-PRIMER\]
RDF 1.1 Primer. Guus Schreiber; Yves Raimond. W3C. 24 June 2014. W3C Working Group Note. URL: https://www.w3.org/TR/rdf11-primer/

\[RE3DATA-SCHEMA\]
Metadata Schema for the Description of Research Data Repositories: version 3. Jessika Rücknagel et al. GFZ Potsdam. 17 December 2015. URL: https://doi.org/10.2312/re3.008

\[RFC3986\]
Uniform Resource Identifier (URI): Generic Syntax. T. Berners-Lee; R. Fielding; L. Masinter. IETF. January 2005. Internet Standard. URL: https://www.rfc-editor.org/rfc/rfc3986

\[RFC3987\]
Internationalized Resource Identifiers (IRIs). M. Duerst; M. Suignard. IETF. January 2005. Proposed Standard. URL: https://www.rfc-editor.org/rfc/rfc3987

\[SCHEMA-ORG\]
Schema.org. URL: https://schema.org/

\[SDW-BP\]
Spatial Data on the Web Best Practices. Payam Barnaghi; Jeremy Tandy; Linda van den Brink; Timo Homburg. W3C. 19 September 2023. W3C Working Group Note. URL: https://www.w3.org/TR/sdw-bp/

\[SHACL\]
Shapes Constraint Language (SHACL). Holger Knublauch; Dimitris Kontokostas. W3C. 20 July 2017. W3C Recommendation. URL: https://www.w3.org/TR/shacl/

\[ShEx\]
Shape Expressions Language 2.1. Shape Expressions W3C Community Group. 17 November 2018. Draft Community Group Report. URL: http://shex.io/shex-semantics/

\[SPARQL11-PROTOCOL\]
SPARQL 1.1 Protocol. Lee Feigenbaum; Gregory Williams; Kendall Clark; Elias Torres. W3C. 21 March 2013. W3C Recommendation. URL: https://www.w3.org/TR/sparql11-protocol/

\[SPARQL11-QUERY\]
SPARQL 1.1 Query Language. Steven Harris; Andy Seaborne. W3C. 21 March 2013. W3C Recommendation. URL: https://www.w3.org/TR/sparql11-query/

\[SPARQL11-SERVICE-DESCRIPTION\]
SPARQL 1.1 Service Description. Gregory Williams. W3C. 21 March 2013. W3C Recommendation. URL: https://www.w3.org/TR/sparql11-service-description/

\[StatDCAT-AP\]
StatDCAT-AP – DCAT Application Profile for description of statistical datasets. Version 1.0.1. European Commission. 28 May 2019. URL: https://joinup.ec.europa.eu/solution/statdcat-application-profile-data-portals-europe

\[Turtle\]
RDF 1.1 Turtle. Eric Prud'hommeaux; Gavin Carothers. W3C. 25 February 2014. W3C Recommendation. URL: https://www.w3.org/TR/turtle/

\[UKGOVLD-REG\]
Linked Data Registry - Principles and Concepts. UK Government Linked Data Working Group. URL: https://github.com/UKGovLD/registry-core/wiki/Principles-and-concepts

\[VIVO-ISF\]
VIVO-ISF Data Standard. URL: https://github.com/vivo-isf/vivo-isf

\[VOCAB-DATA-CUBE\]
The RDF Data Cube Vocabulary. Richard Cyganiak; Dave Reynolds. W3C. 16 January 2014. W3C Recommendation. URL: https://www.w3.org/TR/vocab-data-cube/

\[VOCAB-DCAT-1\]
Data Catalog Vocabulary (DCAT). Fadi Maali; John Erickson. W3C. 4 February 2020. W3C Recommendation. URL: https://www.w3.org/TR/vocab-dcat-1/

\[VOCAB-DCAT-2\]
Data Catalog Vocabulary (DCAT) - Version 2. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 4 February 2020. W3C Recommendation. URL: https://www.w3.org/TR/vocab-dcat-2/

\[VOCAB-DCAT-2-20200204\]
Data Catalog Vocabulary (DCAT) - Version 2. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 4 February 2020. W3C Recommendation. URL: https://www.w3.org/TR/2020/REC-vocab-dcat-2-20200204/

\[VOCAB-DCAT-3-20201217\]
Data Catalog Vocabulary (DCAT) - Version 3. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 17 December 2020. W3C Working Draft. URL: https://www.w3.org/TR/2020/WD-vocab-dcat-3-20201217/

\[VOCAB-DCAT-3-20210504\]
Data Catalog Vocabulary (DCAT) - Version 3. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 4 May 2021. W3C Working Draft. URL: https://www.w3.org/TR/2021/WD-vocab-dcat-3-20210504/

\[VOCAB-DCAT-3-20220111\]
Data Catalog Vocabulary (DCAT) - Version 3. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 11 January 2022. W3C Working Draft. URL: https://www.w3.org/TR/2022/WD-vocab-dcat-3-20220111/

\[VOCAB-DCAT-3-20220510\]
Data Catalog Vocabulary (DCAT) - Version 3. Riccardo Albertoni; David Browning; Simon Cox; Alejandra Gonzalez Beltran; Andrea Perego; Peter Winstanley. W3C. 10 May 2022. W3C Working Draft. URL: https://www.w3.org/TR/2022/WD-vocab-dcat-3-20220510/

\[VOCAB-DCAT-3-20240118\]
Data Catalog Vocabulary (DCAT) - Version 3. Simon Cox; Andrea Perego; Alejandra Gonzalez Beltran; Peter Winstanley; Riccardo Albertoni; David Browning. W3C. 18 January 2024. W3C Candidate Recommendation. URL: https://www.w3.org/TR/2024/CR-vocab-dcat-3-20240118/

\[VOCAB-DQV\]
Data on the Web Best Practices: Data Quality Vocabulary. Riccardo Albertoni; Antoine Isaac. W3C. 15 December 2016. W3C Working Group Note. URL: https://www.w3.org/TR/vocab-dqv/

\[VOCAB-ORG\]
The Organization Ontology. Dave Reynolds. W3C. 16 January 2014. W3C Recommendation. URL: https://www.w3.org/TR/vocab-org/

\[VOCAB-SSN\]
Semantic Sensor Network Ontology. Armin Haller; Krzysztof Janowicz; Simon Cox; Danh Le Phuoc; Kerry Taylor; Maxime Lefrançois. W3C. 19 October 2017. W3C Recommendation. URL: https://www.w3.org/TR/vocab-ssn/

\[VOID\]
Describing Linked Datasets with the VoID Vocabulary. Keith Alexander; Richard Cyganiak; Michael Hausenblas; Jun Zhao. W3C. 3 March 2011. W3C Working Group Note. URL: https://www.w3.org/TR/void/

\[W3C-BASIC-GEO\]
Basic Geo (WGS84 lat/long) Vocabulary. Dan Brickley. W3C Semantic Web Interest Group. 1 February 2006. URL: https://www.w3.org/2003/01/geo/

\[WFS\]
Web Feature Service 2.0 Interface Standard. Panagiotis (Peter) A. Vretanos. OGC. 10 July 2014. OGC Interface Standard. URL: http://www.opengeospatial.org/standards/wfs

\[WMS\]
Web Map Service Implementation Specification. Jeff de la Beaujardiere. OGC. 15 March 2006. OpenGIS Implementation Standard. URL: http://www.opengeospatial.org/standards/wms

\[WSDL20\]
Web Services Description Language (WSDL) Version 2.0 Part 1: Core Language. Roberto Chinnici; Jean-Jacques Moreau; Arthur Ryman; Sanjiva Weerawarana et al. W3C. 26 June 2007. W3C Recommendation. URL: https://www.w3.org/TR/wsdl20/

\[XHTML-VOCAB\]
XHTML Vocabulary. XHTML 2 Working Group. W3C. 27 October 2010. URL: https://www.w3.org/1999/xhtml/vocab

\[ZaveriEtAl\]
Quality assessment for Linked Data: A Survey. Amrapali Zaveri et al. IOS Press. 2015. Semantic Web, vol. 7, no. 1, pp. 63-93. URL: https://doi.org/10.3233/SW-150175

（全文完 · 110 页，覆盖第 1–18 节及附录 A–K）
