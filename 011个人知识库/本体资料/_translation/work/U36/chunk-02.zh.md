===== [原文第 47 页] =====

4.3.4 实现 ELI URI 访问应该用重定向还是转发？

只要可能，最好使用 URL 转发（forwarding），这样 ELI 可以保留在用户的地址栏中可见。使用从 ELI URI 到原始 URL 的重定向（redirect）则无法保持 ELI 可见。

然而，就相对链接而言，使用 URL 转发可能更复杂。由于 ELI URI 具有分层结构的组件，这些组件必然与原门户的 URL 不同，HTML 页面代码中包含的相对链接可能会因此失效。

4.4 传播 SKOS 词汇表

4.4.1 如何发布和宣传我自己定义的取值列表？可以使用哪些工具？

通常，你可以：

- 为每个列表创建一个 HTML 页面。
- 在该页面中以 HTML 表格给出该列表的取值，如各取值附有关联的定义或代码，也一并列出。
- 提供该列表取值的 SKOS 版本供下载。

作为借鉴，可以看看出版物局为其权威表所做的实践 (27)。

未来可能会提供页面模板和 SKOS 文件模板，以简化这些列表的发布。

ELI 标注工具还提供一项功能，可从 SKOS 受控词汇表生成并发布 HTML 页面。

Skosmos (28) 也是一款很好的开源工具，用于传播以 SKOS 表示的受控词汇表，卢森堡已有部署 (29)。

另见：

- 什么是 ELI 标注工具？

（脚注 27：出版物局权威表：https://op.europa.eu/en/web/eu-vocabularies/authority-tables）
（脚注 28：Skosmos：http://skosmos.org）
（脚注 29：Skosmos 在卢森堡的部署：http://data.legilux.public.lu/vocabulaires/fr/）

45

===== [原文第 48 页] =====

ELI 实施指南：技术方面

4.5 ELI 工具

4.5.1 什么是 ELI 校验器？

ELI 校验器 (30) 是一项在线服务，可用于解析某个 HTML 网页（可以是可在线访问的网页，也可以由用户直接输入其 HTML 代码）中的 RDFa 标记或 JSON-LD 头，并校验其与 ELI 本体的一致性。

校验器会生成一份报告，用于评估元数据相对于 ELI 本体的有效性。校验规则分为 3 个级别：

- “信息（Info）”：提示性消息，为改进 ELI 元数据的质量提供线索，严格说来并不是 ELI 本体的硬性约束；典型例子：eli:is_about 可以使用 Eurovoc URI 作为取值，但这仅是建议性的；
- “警告（Warning）”：警告消息是源自 ELI 本体、但不会妨碍数据消费者“理解”数据的约束；典型地，对某些取值的数据类型的约束被编码为警告；
- “违规（Violation）”：违规是源自 ELI 本体、且会妨碍数据消费者正确“理解”数据的约束；典型地，定义域与值域约束属于违规。

更多细节请参阅 ELI 校验器的在线文档。

ELI 校验器基于 SHACL (31)——一种面向 RDF 的约束语言。

4.5.2 什么是 ELI 标注工具？

“ELI 标注工具 (32)”是一款应用程序，供负责法律资源官方发布的组织使用，用于依照 ELI 标准标识和描述这些法律资源，并利用嵌入 HTML 页面的结构化数据，使这些描述能够在网络上获取。

该应用满足官方公报及其他发布法律资源、但其内容没有元数据管理或元数据管理匮乏的组织的需求。

ELI 标注工具有两个主要功能组件：

- 数据模型与受控词汇表的管理。

（脚注 30：ELI 校验器：http://eur-lex.europa.eu/eli-register/resources.html）
（脚注 31：SHACL：https://www.w3.org/TR/shacl/）
（脚注 32：ELI 标注工具：http://eur-lex.europa.eu/eli-register/resources.html）

46

===== [原文第 49 页] =====

- 法律资源元数据的编辑与发布。

数据模型与受控词汇表的管理主要用于按本地需求定制应用：既可定制 ELI URI 命名规范和 ELI 模型，也可管理一些本地受控词汇表。

编辑与发布组件帮助用户用 ELI 元数据描述法律资源，并发布一个 HTML 页面，其中包含：面向人类用户的元数据、供第三方收集的 RDFa 元数据，以及符合 schema.org 的 JSON-LD 元数据，以帮助网页搜索引擎和本地搜索引擎对法律资源进行索引。

更多细节请参阅该应用的文档。

另见：

- 什么是 schema.org？什么是“立法扩展（Legislation extension）”？如何使用？有什么好处？

4.5.3 什么是 ELI/XML？

ELI/XML (33) 是一个用于在 XML 文档中表达 ELI 元数据的 XSD 模式。它不像 ELI 本体那样属于“官方”ELI 规范的组成部分，只是作为一个“辅助工具”提供，用于生成和发布与本体内一致的 ELI 元数据。它有助于将 ELI 元数据集成到基于 XML 的生产系统中，并不用于在网络上发布 ELI 元数据。

ELI/XML 格式隐藏了 RDF 基础概念的（相对）复杂性。在 ELI/XML 中：

- XML 中 ELI 元数据的顺序是强制性的；必须按字母顺序列出（例如从 eli:amended_by 到 eli:version_date）。
- 此外，与法律资源（LegalResource）、法律表达式（LegalExpression）和格式（Format）对应的 XML 元素嵌入在一个 XML 层次结构中，因此无需再陈述 FRBR 结构元数据（如 eli:realized_by、eli:embodied_in 等）。
- 为 eli:in_force 和 eli:legal_value 提供了受控取值。

下面是一个 ELI/XML 文档的简短示例：

（脚注 33：ELI/XML 模式：http://eur-lex.europa.eu/eli-register/resources.html）

47

===== [原文第 50 页] =====

ELI 实施指南：技术方面

```
<eli:LegalResource eli:URI="http://data.europa.eu/
eli/dir/1980/181/oj"
eli:in_force="InForce-inForce"
xsi:schemaLocation="http://data.
europa.eu/eli/ontology# elixml-v1.xsd"
xmlns:xsi="http://www.w3.org/2001/
XMLSchema-instance"
xmlns:eli="http://data.europa.eu/
eli/ontology#">
  <eli:based_on eli:URI="http://publications.europa.
eu/resource/authority/treaty/TEEC_1957"/>
  <eli:date_document>1979-12-20</eli:date_document>
  <eli:date_publication>1980-02-15</eli:date_
publication>
  <eli:first_date_entry_in_force>1979-12-21</eli:first_
date_entry_in_force>
  <eli:id_local>31980L0181</eli:id_local>
  <eli:is_about eli:URI="http://eurovoc.europa.
eu/1896"/>
  <eli:is_about eli:URI="http://eurovoc.europa.
eu/2159"/>
  <eli:is_about eli:URI="http://eurovoc.europa.
eu/2897"/>
  <eli:passed_by eli:URI="http://publications.europa.
eu/resource/authority/corporate-body/CONSIL"/>
  <eli:type_document eli:URI="http://publications.
europa.eu/resource/authority/resource-type/DIR"/>
  <eli:LegalExpression eli:URI="http://data.europa.
eu/eli/dir/1980/181/oj/ell"
  eli:in_force="InForce-inForce"
  eli:language="ELL">
    <eli:title>Οδηγία 80/181/ΕΟΚ του Συμβουλίου της
20ής Δεκεμβρίου 1979 περί προσεγγίσεως των νομοθεσιών
των κρατών μελών των αναφερομένων στις μονάδες μετρήσεως
και καταργήσεως της οδηγίας 71/354/ΕΟΚ</eli:title>
    <eli:Format eli:URI="http://data.europa.eu/eli/
dir/1980/181/oj/ell/html"
    eli:format="text/html">
      <eli:is_exemplified_by eli:URI="http://
publications.europa.eu/resource/celex/31980L0181.ELL.
html.31980L0181el.html"/>
      <eli:publisher>http://publications.europa.eu/
resource/authority/corporate-body/PUBL</eli:publisher>
    </eli:Format>
  </eli:LegalExpression>
</eli:LegalResource>
```

更多细节请参阅 ELI/XML XSD 模式。

4.6 其他语义网相关问题

4.6.1 可以用哪些工具来可视化页面中编码的 RDF 三元组图？

把原始 RDF 图“原样”查看、每个三元组表示为一个箭头，通常效果并不理想（正如直接展示表和列来查看关系数据库的内容也不是最佳的显示方式一样）。

48

===== [原文第 51 页] =====

话虽如此，从 RDF 三元组生成可视化图谱，有助于他人理解网页内部蕴含的信息结构。

- 展示页面内以 RDFa 编码的三元组的简单、不可定制图谱，一种直接的办法是使用 Chrome 浏览器的“Green Turtle”插件。
- 功能更丰富的工具是 Welkin。你可以对图谱稍作定制。你需要用解析器（如 W3C 蒸馏器服务）从 RDFa 标记中提取 RDF，再交给它处理。
- 设计图谱图像最全面的工具恐怕是 Gephi，配上其"SemanticWebImport"插件可读取 RDF 文件，但它的学习曲线陡峭。
- 请注意，ELI 校验器能够解析网页的 RDFa 标记，并提供下载已解析 RDF 三元组的功能，以便集成和显示到其他应用中。
- Sparnatural 是一款可视化 SPARQL 查询构建器，可以为非专业、非技术用户提供访问 SPARQL 三元组库的能力。

另见：

- 什么是 ELI 校验器？

4.6.2 什么是内容协商？

内容协商机制使单一 URI 能够根据客户端偏好返回该 URI 的不同“表示”（即不同的结果页面）。这些偏好通常是客户端偏好的语言（例如“我最想要英文，不过法文也勉强能对付”），或客户端偏好的文件格式（例如“我想要 HTML，如果没有的话，有 RDF/XML 也可以”）。

客户端在其发给服务器的请求中用 HTTP 头表达偏好。请求通常形如：

```
GET /eli/dir/2015/1234 HTTP/1.1
Accept: application/xml; q=0.8, text/html;q=0.9,*/*
Accept-Language: en,fr;q=0.8,fr-FR;q=0.5,en-US;q=0.3
```

对 ELI 而言，实践中这意味着：如果客户端接受 HTML（所有网页浏览器都是如此），单一 ELI URI 可以返回带有 RDFa 标记或加入 JSON-LD 的 HTML 页面；如果客户端表达了对 RDF 文件的偏好，则可返回仅含以 RDF 表示的 ELI 元数据的技术性 RDF 文件。

49

===== [原文第 52 页] =====

ELI 实施指南：技术方面

ELI 并不要求实现内容协商，它只是传播 ELI 元数据的一种替代方式。

4.6.3 在哪里可以检索一般的语义网工具与技术？

万维网联盟（World Wide Web Consortium，W3C）在其语义网活动框架下维护着一个通用语义网开发工具集。

剑桥的专业开发者建立了 Linked Data Tools，为开发者提供使用语义网的工具和专门知识，并附有一系列覆盖语义网开发各个方面的教程。

RDF 数据的校验可以使用万维网联盟托管的 RDF 校验器完成。提交数据的方式可以是提供一个指向 RDF 数据的 URI，也可以把 RDF 数据粘贴到文本框中。

Linked Data Patterns 目录是一个在线资源，列出了在网络上高效发布数据的最佳实践“配方”。

OpenRefine 起初由 Google 以 Google Refine 之名发起，是一款用于清洗、转换和关联数据的开源工具。用于创建 RDF 的扩展 RDF Refine 由数字企业研究所（Digital Enterprise Research Institute）开发，可从该所下载。

4.6.4 什么是 schema.org？什么是“立法扩展（Legislation extension）”？如何使用？有什么好处？

schema.org 是一个用于在网页中发布结构化元数据的词汇表（一种“轻量级本体”），这些元数据能够被搜索引擎理解。如果想确保主流网页搜索引擎能“理解”网页内部的数据，就应使用这个词汇表。用 schema.org 词汇表表达的结构化数据，典型地使搜索引擎能够在搜索结果页面中显示“富摘要”，例如显示一篇博客文章的评分或一份食谱的烹饪时间。

schema.org 是一项协作努力，任何人都可以对该词汇表提出增补建议。

schema.org 词汇表中原本没有任何描述法令的内容。为了实现让立法在整体网络上更加可见的目标，ELI

50

===== [原文第 53 页] =====

工作组决定向 schema.org 词汇表提出一个扩展，用于描述立法文献。经过将 ELI 本体与 schema.org 词汇表比对，schema.org 中原本不存在的属性在该扩展中被提出。该扩展现已公开发布。

如果你想让你的立法元数据既被 ELI 伙伴理解、又被主流网页搜索引擎理解，就需要嵌入两种结构化元数据：以 RDFa 或 JSON-LD 表达的 ELI 本体元数据，以及以 RDFa、JSON-LD 或 Microdata 表达的 schema.org（使用该扩展）元数据。请参阅该扩展中包含的标记示例。

ELI 工作组还编制了一份专门的指南，给出如何用 schema.org 描述立法的详细建议。更多细节请参阅该指南。

请注意，你不会在搜索引擎排名、或你的网页在搜索结果中的展示上看到任何立竿见影的好处。网页搜索引擎如何使用 schema.org 元数据仍不透明，它们完全可以只读取/解释/使用以 schema.org 词汇表所描述内容的一小部分。

另见：

- 什么是 ELI 标注工具？

51

===== [原文第 54 页] =====

ELI 实施指南：技术方面

5. ELI 同步（“支柱 IV”）

5.1 ELI 支柱 IV 概览

5.1.1 什么是 ELI 支柱 IV？它为什么重要？

ELI 让数据发布者能够便捷地传播结构化数据，只需将其包含在网页中。持续抓取网络的主流搜索引擎有能力读取所有这些页面，并消化页面中嵌入的结构化数据。然而，其他客户端不具备这些能力，需要更简单的方式来：1/ 获取完整的 ELI 清单以便遍历；2/ 在新 ELI 发布时获得通知。

这正是支柱 IV 的目的：为客户端提供更简单的方式，收集一个或多个 ELI 发布者发布的完整 ELI 元数据数据集，并通过在 ELI 创建或修改时收到通知来保持同步。

ELI 支柱 IV 是数据传播的重要一层，为未来的 ELI 中央数据集铺平了道路——届时所有 ELI 元数据将集中存放，从而可以在这些数据之上实现增值服务（如检索、质量检查、仪表盘等）。

ELI 支柱 IV 的规范可在 ELI 注册库（ELI registry）获取。

5.1.2 要符合 ELI 支柱 IV，我应当发布什么？

支柱 IV 由 2 个工件构成：

1. 一个站点地图，按站点地图协议（sitemap protocol）的定义。
2. 一个 RSS Atom 订阅源，按 Atom 规范的定义。

站点地图用于向客户端给出 ELI URI 的穷尽清单，而 RSS Atom 订阅源使客户端能够在每次新 ELI 发布时收到通知。

创建这 2 个工件所需的最少信息是：

1. 各法律资源（LegalResource）的 ELI URI 完整清单
2. 及其创建日期

52
===== [原文第 55 页] =====

此外，同时提供立法的标题也是个好主意，尽管这并非必需。

5.2 ELI 支柱 IV 的实施

5.2.1 什么情况下应当发布多个站点地图？

支柱 IV 规范中的站点地图与 RSS 订阅源成对出现：一个 RSS 订阅源对应一个站点地图。站点地图+RSS 对必须对应一个域名。因此，如果立法发布在多个域名上，就必须发布多对站点地图+RSS。

5.2.2 ELI 站点地图与既有传统站点地图是什么关系？

ELI 站点地图专为 ELI 客户端设计，并非面向搜索引擎——不过也没有什么会阻止把这样的站点地图提交给搜索引擎。

ELI 站点地图完全可以与覆盖整个网站的传统完整站点地图并存。

5.2.3 可以在站点地图和/或 Atom 订阅源中加入额外元数据吗？

可以。具体而言，在 Atom RSS 订阅源中加入立法的标题是个好主意，以便与传统 RSS 订阅源客户端兼容。也可以加入其他元数据。更多细节请参阅支柱 IV 规范。

5.2.4 可以用哪些工具生成站点地图和 Atom 订阅源？

ELI 工作组已发布“支柱 IV 辅助工具（Pillar IV helper tool）”，以方便 ELI 发布者实施 ELI 支柱 IV。该工具可以：

- 从包含 URI 和创建日期的 CSV 文件生成站点地图和 RSS 订阅源；
- 或从站点地图文件生成 RSS 订阅源。

53

===== [原文第 56 页] =====

ELI 实施指南：技术方面

5.2.5 生成 Atom 订阅源需要实现消息队列或发布/订阅系统吗？

不需要。Atom 订阅源应包含该订阅源范围内最新创建或更新的 ELI。这通常可以通过对底层数据库的查询来完成。客户端有责任通过与上次获取该订阅源的结果进行比较，判断哪些条目自己已经获取过。无需使用消息队列向客户端“推送”通知消息。

54

===== [原文第 57 页] =====

6. 附录 A：丹麦的 ELI 实施

本节描述 2015 年 4 月研讨会之后丹麦 ELI 的实施状况。

用例背景

2015 年 3 月 23 日至 24 日，在丹麦举行了一场 ELI 研讨会。我们在此概述理解丹麦 ELI 实施背景所需的重要事项。这并不是对丹麦法律发布系统的穷尽或详尽描述。

Lex Dania：立法工作流中既有的编辑器

丹麦司法部民事事务司（Department of Civil Affairs）负责丹麦的法律发布流程。为此，整个法律发布过程使用一个集中式应用，名为 Lex Dania。Lex Dania 负责：

- 法律工作流；
- 基于模式的文档编辑器（Lex Dania XML）；
- 转换/变换；
- 元数据编辑，包括指向其他文档的链接；

55

===== [原文第 58 页] =====

ELI 实施指南：技术方面

Lex Dania XML：既有的枢轴文档格式，司法部与议会共用

Lex Dania XML 是司法部与丹麦议会合作共建的成果，兼顾两家机构的需求。因此，对该格式的演进需要两家机构的共同认可。

承载内容与元数据

Lex Dania 同时包含文档结构和关联的元数据。下面给出一个 Lex Dania XML 的示例，展示了元数据头（位于「Meta」XML 标签中）与文档内容（位于「DokumentIndhold」XML 标签中）。

[图：Lex Dania XML 示例（含 Meta 元数据头与 DokumentIndhold 文档内容），图见原文档]

56

===== [原文第 59 页] =====

所有其他格式（HTML、PDF）都是此 XML 的样式化呈现

文档的其他格式都是从此枢轴 XML 出发、用 XSLT 样式表生成的（译注：原文拼写为“XSTL”，应为 XSLT 之误）。

既有的文档元数据库

文档元数据（包括指向其他文档的链接，如 based on、repeals 等）存储在 Lex Dania 的关系数据库中。这个元数据库可以作为传播 ELI 元数据的起点。

该元数据库是主数据源，XML 内容中的元数据头由 Lex Dania 系统填充。

57

===== [原文第 60 页] =====

ELI 实施指南：技术方面

访问法律的多个公共前端

法律由同一个 Lex Dania 中央生产系统发布到多个前端：

- retsinformation.dk：检索和访问法律的门户
- lovtidende.dk：发布已签署 PDF 的官方公报（另有移动应用）
- ft.dk：议会网站
- offentlighedsportalen.dk（公共信息门户）
- 其他

没有真正的受控词汇表用于法律标引

目前只有一个简单的扁平关键词列表用于为法律标引。这并不足够，可以在 ELI 实施中加以改进（见下文）。

58

===== [原文第 61 页] =====

ELI 对丹麦的目标

初步实施计划

用司法部的表述，初始目标是：

- 为 retsinformation.dk 中的所有文档分配 ELI URI；
- 使文档可通过其 ELI URI 访问；
- 增加使用 ELI 进行检索的能力；
- 参与第 7 领域（Sector 7）用例（在 Eur-Lex 中收集 NIM 元数据）；
- 一旦通过 ELI 建立转化链接，即自动获取 EUR-Lex 元数据（Eurovoc 关键词）；
- 考虑通过招标改造前端；

丹麦 ELI 实施的讨论要点

为元数据部分添加结构，而非内容本身

大多数 ELI 元数据不应标注在内容本身（标题、段落）中，而应标注在右侧栏所示的结构化元数据中：

59

===== [原文第 62 页] =====

ELI 实施指南：技术方面

传播 ELI 元数据的不同方式

与丹麦团队讨论了传播 ELI 元数据的不同方式，各有利弊：

RDFa 标注

ELI 特别建议在现有网页中用 RDFa 标记来传播 ELI 元数据。

其优点如下：

- 易于落地，因为“只”需要修改 HTML 发布模板；
- 没有内容重复（若信息已存在于页面中，则无需再添加额外元信息）；

其缺点如下：

- 必须迁就 HTML 页面结构，这会给正确组织 ELI 元数据带来困难，尤其是就 FRBR 的作品/表达式/表现形式模型而言；
- 仍可能需要一些额外标记来编码日期，或添加不向用户展示的元数据；
- 对丹麦积压文档的旧 HTML 格式而言可能难以使用；

JSON-LD 头

JSON-LD（面向关联数据的 JSON）是一种可包含在 HTML 页面顶部 <head> 部分中的头，用于编码 ELI 元数据。下面的示例（并非 ELI 示例）展示了 JSON-LD 的样子：

[图：JSON-LD 示例，图见原文档]

60
===== [原文第 63 页] =====

其优点如下：

- 使元数据发布与 HTML 页面结构解耦；
- 对开发者更易读，因为所有 ELI 元数据集中在一处；

其缺点如下：

- 比 RDFa 更难实施，因为需要对 HTML 页面做特殊添加；
- 兼容工具可能较少，因为该规范较新（2014 年 1 月 16 日）

61

===== [原文第 64 页] =====

ELI 实施指南：技术方面

内容协商

内容协商意味着服务器能够返回文档的 HTML 页面，或包含 ELI 元数据的 RDF 技术文件，取决于请求该 ELI 的客户端的偏好（基本上就是：客户端是使用浏览器的人，还是处理关联数据的应用程序）。

其优点如下：

- 使 HTML 页面与元数据部分 100% 解耦（没有 RDFa 那样的额外标记，也没有 JSON-LD 那样的额外头）；
- 客户端应用无需解析 HTML 或 JSON 即可处理数据（数据以其自身的文件形式直接返回）；

其缺点如下：

- 需要对 RDF 技术有良好掌握；
- 需要修改服务器才能实施；

没有“抽象法律资源”概念

丹麦目前没有一个独立于法律资源各时间版本来标识法律资源的标识符。对某些特定种类的法律有类似的东西，但并非全部。在 ELI 实施中引入这一点可能很有价值。

用随时间稳定的组件构建 ELI 标识符

需要注意，ELI URI 标识符应当用随时间稳定的组件构建。典型地，应避免用部的名称来构建 ELI URI。

retsinformation.dk 与 lovtidende.dk 之间的“eli:published_in”链接

如果用户指定格式为 PDF，且公布时的该特定格式存在，则 ELI 返回的将是已签署的 PDF。

eli:published_in 元数据可以把 retsinformation.dk 上的立法格式（Format）链接到 lovtidende.dk 上的已签署 PDF。

丹麦 ELI 实施建议的后续步骤

1. 规定 ELI URI

第一步应当是定义标识符的结构，既从建模角度思考（哪些组件唯一地标识该立法？），也从用户交互角度思考（在丹麦用户如何引用法律？）。通常 ELI URI 可分为 3 类：

62

===== [原文第 65 页] =====

1. 规范 URI：某一文本的唯一标识符；每个文本有一个被视为规范标识符的 ELI。
2. 别名 URI：作为规范 URI 的别名/代理的标识符；例如当用户用不同方式引用同一部法律时，就可能出现这种情况；
3. 不完整 URI：不标识单个文本、而是返回一个结果列表的部分 URI；

应针对每种模式规定用户行为。

2. 确定哪些元数据可以生成

规定哪些 ELI 字段可以方便地从数据库中既有的元数据生成，哪些字段将暂不采用。

3. 理解 ELI 本体模型

就法律资源与表达式，决定如何解释 ELI 模型（什么应视为法律资源，什么应视为表达式？）

4. 手工创建原型

通过在示例网页中手工添加 RDFa 或 JSON-LD 标记来创建原型，以熟悉语法，并测试每项设想中的元数据能否/如何插入 HTML 结构。

丹麦用例：提出的问题

关于 ELI 本体的问题

单语环境下为什么还要 FRBR？

ELI 本体目前采取的立场是：在单语环境下，仍需使用 FRBR 结构，仍需区分法律资源层级与法律表达式层级。丹麦即属此种情况，其实并不真正需要这种区分。此时法律资源与法律表达式之间存在 1-1 关系。

63

===== [原文第 66 页] =====

ELI 实施指南：技术方面

即便在单语环境下，FRBR 结构仍然重要吗？为什么？

- 有些法律可能有其他语言的译本，即便不具法律效力（见法国用例）；
- 只能在法律表达式层级表达的属性有：
- 标题（短标题、替代标题）；
- 发布者；
- 语言；
- 指向格式的链接；

ELI 本体指出，可以使用都柏林核心（Dublin Core）的非 ELI 属性在法律资源层级标注标题和语言。我们能否在格式与法律资源之间引入直接链接，从而完全绕过表达式层级？

一个法律资源使另一个法律资源生效

丹麦需要一种关系，表达一个法律资源使另一个法律资源进入生效。例如，第一部法律可以颁布一个新的行政 IT 系统，但不规定固定的生效日期，直至该 IT 系统就绪；当该 IT 系统实际建成时，再发布第二部法律，声明第一部法律现在生效。

在当前版本的本体中，“eli:changes”链接最接近这一需求，但 ELI 本体中不存在能精确表达这一含义的链接。

不断变化的法律引用方式

在丹麦，汇编版本在官方公报（OJ）中发布。这意味着每个新的汇编版本都有一个新编号。而用户通常用最新的汇编版本编号来引用一部法律。这意味着该编号不能作为“抽象法律资源”ELI 的基础。需要找到其他组件来指称“独立于其任一时间版本的这部法律”。

用什么技术方案传播 ELI 元数据？

传播 ELI 元数据有多种技术方案（RDFa、JSON-LD、内容协商）。

64

===== [原文第 67 页] =====

Eur-Lex 能否以任何格式（RDFa、JSON-LD、内容协商）“收集”ELI 元数据？在本报告起草之时，该功能的开发仍在讨论中。

如何发布权威表？

按照 ELI 本体的建议，丹麦将对文档类型、行政区域、行为者/法人团体以及版本状态使用自己的取值集。

这些取值集中的取值需要用 URI 标识，并以某种方式发布。对于如何组织和传播这些取值集，有什么建议吗？是否应使用一些通用的页面模板？

ELI 为对应各可能取值集的 skos:ConceptScheme 定义了 URI：

- eli:AdministrativeAreaTable：用于描述资源相关区域的可能取值集。ELI 未包含该表的取值集。
- eli:ResourceTypeTable：用于描述资源类型的可能取值集。ELI 未包含该表的取值集。
- eli:VersionTable：用于描述资源版本的可能取值集。ELI 未包含该表的取值集。

成员国在这些表中定义的 skos:Concept 实例可以通过 skos:inScheme 属性链接到各表的 URI（eli:ResourceTypeTable、eli:VersionTable、eli:AdministrativeAreaTable），尽管这并非严格要求。

65

===== [原文第 68 页] =====

ELI 实施指南：技术方面

7. 附录 B：法国的 ELI 实施

本节给出 2015 年 9 月在巴黎举行的 ELI 研讨会的报告。

法国 ELI 实施进展报告

法国实施了 ELI 支柱 1：定义可用于访问 Legifrance 网站上立法的 URI (34)。

法国还实施了 ELI 的支柱 2 和支柱 3：为发布于官方公报（OJ）的立法发布结构化元数据，并附上指向欧洲指令的链接。这已于 2015 年 7 月 1 日投入生产。还需要进一步的规范工作，以审查哪些元数据可以/应当在 Legifrance 上发布。

ELI 仅对发布于官方公报的立法实施（“JORF”数据库）。负责法国官方公报发布的 DILA（法国法律与行政信息局）目前正在研究将 ELI 应用于汇编版本（“LEGI”数据库）的最佳方式。这是法国部署 ELI 的下一步。

网站 http://www.eli.fr 记录了已定义的 URI 模式以及在 Legifrance 上发布的 ELI 元数据。

关于 ELI 实施的问题，也是一个契机，可以提出有关法国立法起草、制定与发布长期演变的更根本性问题。

研讨会上提出的一般性问题

指向配套文档的链接（影响评估研究、议会工作文件等）

若能在 Legifrance 中通过 ELI URI 直接访问围绕某项立法的配套文档，将很有意义。这些文档可以是影响评估研究、议会报告或其他文档。

（脚注 34：http://legifrance.gouv.fr）

66

===== [原文第 69 页] =====

从 ELI 的角度看，这些资源可以通过“eli:related_to”属性（“指示某种意义上相关的另一文档，不一定是法律资源”）加以链接。不过，DILA 也可以创建自己对该属性的扩展，赋予其更精确的语义。这些配套资源显然不是 FRBR 意义上同一“作品”的组成部分。

扩展 ELI 本体

DILA 对 ELI 提出的扩展机制很感兴趣，即用自身的子类和子属性来扩展数据模型的语义。研讨会上已讲解了使用 Protégé 软件 (35) 创建此类扩展的流程。

ELI 本体的翻译

DILA 表示希望对 ELI 数据模型中的各取值表（"In Force"、"Legal Value"等）以及更广泛地对整个 ELI 本体（类和属性）提供法语翻译。一种可行做法是提供一个 Excel 文件，列出待翻译的 ELI 标签，发给愿意提供翻译的成员国。随后可将这些标签人工汇总整合进正式的 ELI OWL 模型。

将汇编版本作为不同的法律资源处理

法国的 ELI 实施把汇编文本视为不同的法律资源，而非把它们视为同一法律资源的不同法律表达式。理由是：

- 汇编版本意味着不同的责任归属；
- 它们意味着一项独立的智力工作；
- 它们有自己的版本管理政策；

迁移到 HTTPS URI

Legifrance 网站即将从 HTTP URL 迁移到 HTTPS URL。ELI URI 将随之迁移。这会造成问题吗？大概不会，因为：

- 将全局部署从 http:// URL 到 https:// URL 的 HTTP 重定向，对 ELI URI 同样有效；
- 从本质上说，使用 https:// 的 URI 并无问题；

（脚注 35：Protégé：http://protege.stanford.edu/）

67

===== [原文第 70 页] =====

ELI 实施指南：技术方面

ELI 模型及其在 Legifrance 中应用的评审

属性放在法律资源还是法律表达式上

某些 ELI 属性既可以在法律资源层级表达，也可以在法律表达式层级表达。DILA 已对这些属性作出若干选择，多数情况下选择在法律资源层级表达。这是个好选择，但需要在所有属性上保持一致，例如 eli:description（见下文）。

eli:passed_by

就法国而言，“eli:passed_by”属性的取值总是“République Française”（法兰西共和国），因为法律由共和国总统签署。

该 ELI 属性需要一个受控 URI。由此产生的问题是：为这一法律实体创建一个专用 URI，还是使用来自另一参照表的取值。

研讨会后的进一步分析表明，出版物局已为“République Française”这个国家定义了一个 URI：http://publications.europa.eu/resource/authority/country/FRA。这似乎符合所需的语义，但该 URI 被定义为 skos:Concept，而 ELI 本体要求此属性的取值是 eli:Agent。URI 声明类型与本体期望类型之间的这一差异，还需要进一步分析，以确定是否构成问题。

eli:relevant_for

DILA 没有信息来判断某文本是适用于法国全境（是否包含其海外领地（马约特等））还是存在其他特殊性。这需要在后台应用（SOLON、STILA）中做大量标引工作才能获得该元数据。因此它不会发布在 ELI 元数据中。

eli:responsibility_of

该元数据将包含与立法相关联的部的名称。DILA 希望研究 ISNI (36) 作为为各部分配标识符的潜在方案，用作该属性的取值。

（脚注 36：ISNI：http://www.isni.org/）

68
===== [原文第 71 页] =====

在这一点上，我们注意到各部名称或其层级组织架构随时间演变的问题。从法律角度看，各部组织架构演变的历史对法国国家而言并无价值，但对许多需要此类信息的信息系统而言肯定有价值。

eli:consolidates

该链接将引用自最新汇编版本以来的各修改法令（而非自立法初始版本以来的全部修改法令）。

eli:description

DILA 最初选择在法律表达式层级表达该属性。有人建议改为在法律资源层级表达，以保持一致。

eli:licence

该属性不会在 ELI 中发布。DILA 并不知道是否有特定的许可协议适用于发布在 Legifrance 上的文本。

eli:rights 与 eli:rightsholder

与 eli:licence 类似，DILA 不知道就法律的知识产权（如有）应指明什么取值。该问题将上报法务部门处理。

eli:title_alternative

该属性对 2 个用例很有意义：

- 为某些法律给出一个以牵头部名称命名的广为人知的替代名称（"loi Weil"（韦伊法）、"loi Macron"（马克龙法）、"loi Deferre"（德勒法））。这些名称除被媒体广泛使用外，对行政机构内部也有价值；
- 给出一个由年份、当年官方公报期号、文本在该期公报中的顺序号组成的标识符。我们注意到，可以把这一技术性标识符用于 eli:id_local 属性，而非 eli:title_alternative；

eli:uri_schema

eli:uri_schema 用于记载资源的 ELI URI 模式。期望取值是一个 URI 模式，其中每个组件以英文写在花括号中，例如 http://legifrance.gouv.fr/eli/{type}/{year}/{month}/...

69

===== [原文第 72 页] =====

ELI 实施指南：技术方面

立法与官方公报摘要的 URI 模式各不相同。它将只在法律资源层级自动填写，以避免这个可选元数据把法律表达式层级和格式层级弄得杂乱。

eli:legal_value

我们的结论是，legal_value 表应采用的取值为：

- 已签署的官方公报正本用"Definitive"（最终）；
- 官方公报所发布文本的其他格式用"Authoritative"（权威）；
- 所有其他文本（如汇编版本）用"Official"（官方）；

eli:in_force

该属性不用于官方公报中的文本，只用于 LEGI 数据库的汇编版本。

eli:version 与 eli:version_date

DILA 需要为"eli:version"的可能取值定义一个权威表。这些取值将表明一个文本是初始版本（发布于官方公报），还是汇编版本。

与版本关联的日期将对应由 DILA 定义并记载的业务规则，例如“若 version=consolidated（汇编），则 version_date 对应该版本的生效日期；若 version=abrogated（废止），则 version_date 对应废止日期”。

参照表

Legifrance 实施 ELI 所需的参照表

Legifrance 的 ELI 元数据需要 2 个参照表：

1. 针对 eli:type_document，一个定义立法类型清单的表；
2. 针对 eli:version，一个定义文本在其生命周期中可能状态的表；

必须定义一个唯一的 URI 来标识"République Française"，用作 eli:passed_by 的取值。

70

===== [原文第 73 页] =====

一个与 ELI 平行的项目正在进行，旨在为 eli:is_about 属性所用的关键词/概念定义标识符。这目前不是 DILA 的优先事项。

出版物局语言权威表

出版物局发布的语言权威表包含地区方言（巴斯克语、布列塔尼语等）。

为文档类型表创建 SKOS 文件

研讨会之后，设计了一个 SKOS 文件，用于标识 eli:document_type 属性所需的立法类型。下面给出该表的部分取值摘录：

```
<?xml version="1.0" encoding="UTF-8"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
  xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
  xmlns:skos="http://www.w3.org/2004/02/skos/core#">
  <skos:ConceptScheme rdf:about="http://www.legifrance.gouv.fr/resources/resource-type">
    <rdfs:label xml:lang="fr">Legifrance : table des types de ressources</rdfs:label>
    <skos:hasTopConcept rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type#ARRETE" />
    <skos:hasTopConcept rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type#DECRET" />
    <skos:hasTopConcept rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type#LOI" />
    <!-- ... snip : link to other types described ... -->
  </skos:ConceptScheme>
  <skos:Concept rdf:about="http://www.legifrance.gouv.fr/resources/resource-type#ARRETE">
    <skos:inScheme rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type"/>
    <skos:prefLabel xml:lang="fr">Arrêté</skos:prefLabel>
    <skos:definition xml:lang="fr">Les décisions des ministres, qu'elles soient individuelles ou réglementaires, prennent la forme d'arrêtés. Voir http://www.legifrance.gouv.fr/Droit-francais/Guide-de-legistique/I.-Conception-des-textes/1.3.-Hierarchie-des-normes/1.3.6.-Arretes</skos:definition>
    <skos:notation>5</skos:notation>
  </skos:Concept>
  <skos:Concept rdf:about="http://www.legifrance.gouv.fr/resources/resource-type#DECRET">
    <skos:inScheme rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type"/>
    <skos:prefLabel xml:lang="fr">Décret</skos:prefLabel>
    <skos:definition xml:lang="fr">On distingue trois catégories de décrets réglementaires: les décrets simples, les décrets en Conseil d'État et les décrets en conseil des ministres, étant précisé que ces derniers peuvent également être des décrets en Conseil d'État.
```

71

===== [原文第 74 页] =====

ELI 实施指南：技术方面

```
Les décrets en conseil des ministres sont des décrets du Président de la République, tandis que les autres décrets relèvent de la compétence de droit commun du Premier ministre en application de l'article 21 de la Constitution. Voir http://www.legifrance.gouv.fr/Droit-francais/Guide-de-legistique/I.-Conception-des-textes/1.3.-Hierarchie-des-normes/1.3.3.-Differentes-categories-de-decrets</skos:definition>
    <skos:notation>4</skos:notation>
  </skos:Concept>
  <skos:Concept rdf:about="http://www.legifrance.gouv.fr/resources/resource-type#LOI">
    <skos:inScheme rdf:resource="http://www.legifrance.gouv.fr/resources/resource-type"/>
    <skos:prefLabel xml:lang="fr">Loi</skos:prefLabel>
    <skos:definition xml:lang="fr">En France, la loi désigne les normes juridiques qui, d'une part, émanent du pouvoir législatif, par opposition aux décrets ou aux règlements qui émanent du pouvoir exécutif et des autorités administratives, et d'autre part réglementent certaines matières listées dans la Constitution de la Ve République, comme les libertés publiques ou la détermination des crimes et des délits (d'après http://www.vie-publique.fr/decouverte-institutions/justice/definition/application-lois/qu-est-ce-que-droit-loi.html). Voir aussi http://www.legifrance.gouv.fr/Droit-francais/Guide-de-legistique/I.-Conception-des-textes/1.3.-Hierarchie-des-normes/1.3.2.-Domaine-de-la-loi-et-domaine-du-reglement</skos:definition>
    <skos:notation>2</skos:notation>
  </skos:Concept>
  <!-- snip : other types described ... -->
</rdf:RDF>
```

注意，每个取值都关联了：

- 一个标签；
- 一条出自立法技术指南（legistic guidelines）的定义；
- 一个表示排序概念的代码（skos:notation）；

DILA 使用了 qSkos (37) 和 SKOS Play (38) 工具来校验文件结构并据此生成 HTML 页面。

在汇编文本上应用 ELI（LEGI 数据库）

ELI 在 LEGI 数据库中的范围

ELI 在 LEGI 中的范围将与在 JORF 中的范围相同。汇编版本的 ELI 将用"/lc"（"loi consolidée"，汇编法律）替代"/jo"。

（脚注 37：qSKOS：https://github.com/cmader/qSKOS）
（脚注 38：SKOS Play：http://labs.sparna.fr/skos-play/）

72

===== [原文第 75 页] =====

问题所在

两个主要问题是：

- 处理汇编版本生效的起始日期与终止日期。这尤其涉及：
- 某些文本延期适用的概念（未来的汇编版本）；
- 生效日期未知或不确切、以事件表达的概念：“待宪法委员会下次换届之时”；
- “胎死腹中”立法的概念，即在生效日期之前即被废止的立法；
- 在汇编文本的条文层级应用 ELI；

总体行为

各条文将有自己的 ELI，并通过 eli:is_part_of/eli:has_part 链接关联到所属文本的 ELI。

每个条文都有自己依对该条文的各修改法令而定的版本序列。相继的各个版本都有各自的生效日期和失效日期。

ELI 将以法律资源的生效日期铸成，URL 中的时间点（point-in-time）允许访问任意给定日期的资源（与出版物局定义的行为相同）。生效日期未知的汇编版本（目前存储为 2222-22-22）将没有 ELI。

法典的访问

有些法典以同一名称多次重新发布。例如“code rural”（农村法典）于 1955 年和 1979 年发布，但第二版并未完全废止或取代第一版。为应对这种情况，法典的 ELI 将包含该法典的发布年份："eli/code/rural/1955"与"eli/code/rural/1979"。

不过，为方便使用这些 URI，我们建议为不带年份的 ELI 定义默认行为。不带年份的 ELI 应重定向到该法典的最新版本。"/eli/code/rural"的行为应与"/eli/code/rural/1979"相同。

73

===== [原文第 76 页] =====

ELI 实施指南：技术方面

未来 ELI 本体增强

DILA 希望能在 ELI 中表达以下元数据：

- 从汇编版本的某一条文指向创立该条文的修改法令的链接（eli:introduced_by?）
- “准修改”概念；
- 指向文本中前一条或下一条条文的链接（?），或指向同一条文上一个或下一个时间版本的链接。

74

===== [原文第 77 页] =====

8. 附录 C：爱尔兰的 ELI 实施

本节给出 2015 年 9 月在都柏林举行的 ELI 研讨会的报告。

ELI 元数据实施

肯定会使用的属性

eISB（电子版爱尔兰法令书）将使用 ELI 本体的以下字段标注其页面：

- is_part_of/has_part、is_realized_by/realizes、is_embodied_by/embodies，用于搭建法律资源、法律表达式和格式的“骨架”；
- uri_schema；需要就以下问题作出选择：
- 是否应在所有层级（法律资源、法律表达式、格式）表达。Thomas 建议只在法律资源层级使用；
- 对每个法律资源是否应取相同取值、使用一个非常通用的模式（如 /eli/{year}/{type}/{Natural identifier}/{Level 1...}/{Version}/{Point in Time}/{language}），还是对每类资源使用不同模式（如法令用 /eli/{year}/act/{natural identifier}，宪法用 /eli/cons/{language}，法定文书（SI）用 eli/{year}/si/{natural identifier}/made 等）

与该属性关联的用例目前尚不清楚；这不致命，因为 eISB 已明确记载了其 ELI URI 模式 (39)。

- type_document（使用专门的 resource-type 表）；
- relevant_for：取值永远是引用出版物局国家表中标识爱尔兰的取值，http://publications.europa.eu/resource/authority/country/IRL
- passed_by：法令的取值将是标识"Houses of Oireachtas"（爱尔兰议会两院）的 URI；

（脚注 39：eISB ELI URI 模式文档：http://www.irishstatutebook.ie/pdf/ELI_URI_schema.pdf）

75

===== [原文第 78 页] =====

ELI 实施指南：技术方面

- date_document：法令（Act）取“总统签署日期”，法定文书（SI）取“签署日期”；
- related_to：用于从法令的“目录页”（见下文）链接到法令各部分；
- basis_for / based_on：用于在法令与法定文书（Statutory Instrument）之间建立链接；
- transposes：用于链接到所转化的欧盟指令；
- language：EN 与 GA 两个取值将来自出版物局语言权威表：http://publications.europa.eu/resource/authority/language/ENG 与 http://publications.europa.eu/resource/authority/language/GLE
- title：法令用“短标题”，法定文书用“引用名称”；
- published_in：取值永远是 http://www.irishstatutebook.ie/
- description：法令用“长标题”，法定文书用“解释性说明”；
- publisher：法令的取值为"Houses of the Oireachtas Service"（议会两院服务局），法定文书的取值为"Government Publications"（政府出版物）——自动填写。不适用于 1922 年以前的立法。
- format：两个相关取值是：
- PDF 用 http://www.iana.org/assignments/media-types/application/pdf
- HTML 用 http://www.iana.org/assignments/media-types/text/html
- version：使用专门的版本表；
- version_date：仅用于宪法与修订版法令（Revised Acts）——宪法取“印刷版本日期”，修订版法令取“修订日期”
- rightsholder：以字符串形式取"Houses of the Oireachtas Service"
- legal_value：法令与法定文书按 ELI 定义取"Official"（官方）。修订版法令将为空值。

（未来）可能使用的属性

eISB 未来可能使用以下字段：

- id_local，用于存储法案编号（目前不可得）；
- is_about，可复用 Eurovoc 或自建术语列表；

76
===== [原文第 79 页] =====

- licence：待爱尔兰发布开放数据许可协议之后再使用（待定）；

不会使用的属性及原因

除其他外，eISB 将不使用以下字段：

- is_exemplified_by，因为 ELI 格式 URI 将直接返回物理文件（无需再放一个指向物理文件的额外引用）；
- date_publication：因为 eISB 只是再发布者，且爱尔兰的官方公报只对文本作通告，并不发布它。
- in_force、first_date_entry_into_force、date_no_longer_in_force：管理起来过于复杂，例如单个法令中可能包含尚未生效的条款；
- transposed_by：因为该链接应由出版物局来标注；
- rights：不清楚该属性应声明什么内容；

ELI RDFa 标记示例

法定文书页面中的标记

建议作为第一步，eISB 把 RDFa 标记放在页面顶部的头部（header）中，而不是直接放进页面内容里。以下是研讨会上手工创建的 RDFa“头部”。

```
<html xmlns="http://www.w3.org/1999/xhtml"
  xml:lang="en" lang="en" prefix="eli:http://data.europa.eu/eli/ontology#
  lr: http://www.irishstatutebook.ie/eli/2015/si/81/">
<!-- ELI skeleton -->
<meta about="lr:made" typeof="eli:LegalResource" />
<meta about="lr:made/en" typeof="eli:LegalExpression" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:is_embodied_by"
  resource="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" />
```

77

===== [原文第 80 页] =====

ELI 实施指南：技术方面

```
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:realizes" resource="http://www.irishstatutebook.ie/eli/2015/si/81/made" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:is_realized_by"
  resource="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" />
<!-- URI schema on LegalResource level only -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:uri_schema" content="http://
  www.irishstatutebook.ie/eli/{year}/{type}/{Natural identifier}/{Level 1...}/{Version}/{Point in Time}/
  {language}" xml:lang="" />
<!-- type of document from the reference table -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:type_document"
  resource="http://www.irishstatutebook.ie/resources/resource-type#SI" />
<!-- URI value from the PO authority table -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:relevant_for"
  resource="http://publications.europa.eu/resource/authority/country/IRL" />
<!-- Date of the document -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:date_document"
  content="2015-03-04" datatype="xsd:date" />
<!-- Reference to base act -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:based_on" resource="http://
  www.irishstatutebook.ie/eli/1972/act/27/enacted" />
<!-- Tranposition link to directive -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:transposes" resource="http://data.europa.eu/eli/dir/2014/68/oj" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:description" content="The
  European Union (Pressure Equipment) (Amendment) Regulations 2015 gives effect to the transposition
  requirements of Article 49(1) of Directive 2014/68/EU of the European Parliament and of the Council of the 15
  May 2014 on the harmonisation of the laws of the Member States relating to the making available on the market of
  pressure equipment.
  Article 49(1) of Directive 2014/68/EU requires Member States to adopt the laws, regulations and administrative
  provisions necessary to comply with Article 13 which relates to the Classification of Pressure Equipment.
  The effect of Article 13 is to align the classification of pressure equipment with Regulation (EC) No. 1272/2008
  which implements the Globally Harmonised System of Classification and Labelling of Chemicals that has been
  adopted at international level within the United Nations structure.
```

78

===== [原文第 81 页] =====

```
  These Regulations will amend the European Communities (Pressure Equipment) Regulations 1999 ( S.I. No. 400 of
  1999 ) and come into operation from 1 June 2015.
  The remaining provisions of Directive 2014/68/EU are due to be transposed into national legislation to take effect
  from 19 July 2016." />
<!-- Version : made . On the LegalResource. No version_date for SI -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made" property="eli:version" resource="http://
  www.irishstatutebook.ie/resources/version#MADE" />
<!-- Language -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:language" resource="http://
  publications.europa.eu/resource/authority/language/ENG" />
<!-- Title -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:title" content="European
  Communities (Pressure Equipment) (Amendment) Regulations 2015." xml:lang="en" />
<!-- Publisher : we choose to put this metadata on the expression level -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:publisher"
  content="Government Publications" xml:lang="en" />
<!-- published_in -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:published_in"
  content="http://irishstatutebook.ie/" xml:lang="" />
<!-- Format information to tell this is HTML -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:format"
  resource="http://www.iana.org/assignments/media-types/text/html" />
<!-- rightsholder. lang ? -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:rightsholder"
  content="Houses of the Oireachtas Service" xml:lang="" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:licence"
  resource="http://fill.this.value" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/html" property="eli:legal_value"
  resource="http://data.europa.eu/eli/ontology#LegalValue-official" />
<!-- declaration of the PDF format -->
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en" property="eli:is_embodied_by"
```

79

===== [原文第 82 页] =====

ELI 实施指南：技术方面

```
  resource="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:format"
  resource="http://www.iana.org/assignments/media-types/application/pdf" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:rightsholder"
  content="Houses of the Oireachtas Service" xml:lang="" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:licence"
  resource="http://fill.this.value" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:legal_value"
  resource="http://data.europa.eu/eli/ontology#LegalValue-official" />
<meta about="http://www.irishstatutebook.ie/eli/2015/si/81/made/en/pdf" property="eli:published_in"
  content="http://irishstatutebook.ie/" xml:lang="" />
```

年度列表页中的标记

eISB 提供包含某一年份所发布法令清单的页面。这些页面也可以包含与手工创建的标记类似的 ELI RDFa 标记，其中不含全套 ELI 属性，只含与该页面可用信息对应的属性：标题以及指向 PDF 和 HTML 的链接。

```
<!-- Act -->
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1" typeof="eli:LegalResource" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted" typeof="eli:LegalResource" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted" property="eli:is_part_of"
  resource="http://www.irishstatutebook.ie/eli/2002/act/1" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en" typeof="eli:LegalExpression" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en" property="eli:realizes"
  resource="http://www.irishstatutebook.ie/eli/2002/act/1/enacted" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en" property="eli:title" content="State
  Authorities (Public Private Partnership Arrangements) Act, 2002" xml:lang="en" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en/pdf" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en/pdf" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en" />
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en/html" typeof="eli:Format" />
```

80

===== [原文第 83 页] =====

```
<meta about="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en/html" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/act/1/enacted/en" />
<!-- Constitutional Amendment -->
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26" typeof="eli:LegalResource" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted" typeof="eli:LegalResource" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted" property="eli:is_part_of"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en" typeof="eli:LegalExpression" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en" property="eli:realizes"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en" property="eli:title" content="Twenty-
  Sixth Amendment of the Constitution Act, 2002" xml:lang="en" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga" typeof="eli:LegalExpression" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga" property="eli:realizes"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga" property="eli:title" content="An
  tAcht um anSéú Leasú is Fiche ar an mBunreacht, 2002" xml:lang="ga" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en/pdf" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en/pdf" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en/html" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en/html" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/en" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga/pdf" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga/pdf" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga/html" typeof="eli:Format" />
<meta about="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga/html" property="eli:embodies"
  resource="http://www.irishstatutebook.ie/eli/2002/ca/26/enacted/ga" />
```

81

===== [原文第 84 页] =====

ELI 实施指南：技术方面

ELI 模型的实施

法令采用 ELI 模型的“4 层”变体

eISB 既需要处理法令的语言特定版本（英语和爱尔兰语），也需要处理法令的不同时间版本（颁布版（enacted）或修订版（revised））。研讨会期间的讨论表明，这一结构与 ELI 模型的“4 层”变体非常契合：

1. （抽象）法律资源：顶层表示独立于其时间版本和语言的法令；
2. 法律资源：第二层表示处于特定版本（在某一时间点颁布或修订）的法令，独立于其语言；
3. 法律表达式：第三层表示法令某一特定时间版本的语言特定变体；不过要注意，法令仅以其颁布时所用的语言发布。英语和爱尔兰语版本仅适用于宪法修正法令；
4. 格式：上述某一表达式对应的 PDF 或 HTML 格式；

eISB 的总体 ELI 模式为 /eli/{type}/{natural identifier}/{level 1...}/{version}/{language}。此外，可在 URI 末尾指明多种格式。这遵循上述层次结构，因此并不意味着改变 URI 模式。

法定文书采用 ELI 模型的“3 层”变体

法定文书只有一种版本：“made”（制定版）。它们可以有英语和爱尔兰语的版本。这意味着法定文书可以只用 3 层来表示：

1. 法律资源：第一层表示处于"made"版本的法定文书，独立于其语言；
2. 法律表达式：第二层表示法定文书的语言特定变体；
3. 格式：上述某一表达式对应的 PDF 或 HTML 格式；

“/contents”页面与各部分的结构

URI 行为

在 eISB 中，以下 3 个 URI 给出相同结果：

82

===== [原文第 85 页] =====

- 法令“抽象法律资源”层级的 URI（如 /eli/2012/act/10）
- 其“enacted”（颁布）时间版本的 URI（如 /eli/2012/act/10/enacted），
- 该法令颁布版本的英语变体（如 /eli/2012/act/10/enacted/en）

返回的结果总是“contents”（目录）页。

目录页

“contents page”（目录页）给出法令各部分（section）与附表（schedule）的目录以及长标题。链接可点击，可导航到每个部分的独立页面（每个部分都有自己的页面）。此外，已存在一个显示整部法令的“完整页”（full page），包含全部内容/部分/附表（用于打印）。

经讨论，“contents page”作为法令的天然入口，将承载 RDFa 元数据，以及指向各部分页面和完整页的链接。经讨论确定的目录页、完整页与各部分页面之间的链接结构如下：

83

===== [原文第 86 页] =====

ELI 实施指南：技术方面

- 这是一个典型的 FRBR 结构（抽象法律资源 /eli/2012/act/1、法律资源 /eli/2012/act/1/enacted、法律表达式 /eli/2012/act/1/enacted/en）；
- 图中有 2 种格式（实际更多，包括 XML）：“/print”格式显示法令完整、可打印的内容，“/html”格式即目录页；两者都"eli:embodies"（体现）该法律表达式；
- 整个法律资源的 ELI RDFa 标记实际嵌入在“/html”格式页面中；
- 按照URI 模式 /eli/{type}/{natural identifier}/{level 1...}，为法令的目录、每个部分、每个附表分别创建 URI；这些 URI 都将链接到抽象法律资源：
- 抽象法律资源与每个子单元之间的“eli:has_part”三元组将编码在“/html”格式中；
- 子单元（目录、部分、附表）与抽象法律资源之间的“eli:is_part_of”三元组将编码在每个子单元的 HTML 页面中；
- 目录子单元的 URI 重定向到完整法律资源的“/html”格式，因为该页面已经显示了法令的目录；

各部分（Section）

法令的各部分声明为 eli:LegalResource。但只有标题是有价值的元数据，因此经讨论：

- 各部分页面将不实现完整的法律资源/法律表达式/格式骨架；
- 各部分的标题将直接用都柏林核心的 dc:title 属性，表达在标识该部分的法律资源上。
- 标识该部分的法律资源声明为“eli:is_part_of”整部法令的 ELI。

目前各部分页面只对颁布版本实现，未对修订版本实现。

84
===== [原文第 87 页] =====

法令之间的链接

指向保存在另一网站上的官方译本的链接

如果需要链接到同一法令的译本、而该译本发布在另一个网站上，思路如下：

1. 该译本应被视为同一法令的一个不同的法律表达式；
2. 因此，表示该法令某一特定时间版本（颁布版或修订版）的法律资源，应使用“eli:is_realized_by”属性链接到该法律表达式；
3. 若外部网站未实施 ELI，则该译本不会有 ELI URI；

结果可以是把以下元数据插入该法令页面：

```
<meta about="http://www.irishstatutebook.ie/eli/2012/act/1/enacted" property="eli:is_realized_by"
  resource="http://www.link.to.the.external.translation.file" />
```

指向法令修订版本的链接

同一法令的颁布版本与修订版本将“隐式地”归组在同一个“抽象法律资源”URI 之下，因为它们都会用“eli:is_part_of”属性指向该同一 URI：

在该法令的颁布版本中，我们将有如下元数据：

```
<meta about="http://www.irishstatutebook.ie/eli/2012/act/1/enacted" property="eli:is_part_of" resource="
  http://www.irishstatutebook.ie/eli/2012/act/1" />
```

在该法令的修订版本中，我们将有如下元数据：

```
<meta about="http://www.irishstatutebook.ie/eli/2012/act/1/revised/2013-12-03" property="eli:is_part_of"
  resource=" http://www.irishstatutebook.ie/eli/2012/act/1" />
```

如果需要在另一个 ELI 属性（例如“eli:related_to”）中精确指向某法令的某个修订版本，可以使用该修订版法令的 ELI URI：

```
<meta about="http://www.irishstatutebook.ie/eli/2013/act/45/enacted" property="eli:related_to" resource="
  http://www.irishstatutebook.ie/eli/2012/act/1/revised/2013-12-03" />
```

85

===== [原文第 88 页] =====

ELI 实施指南：技术方面

法令一览表：含颁布版本、修订版本与官方译本

eISB 网站可能需要包含一个列出各法令的表格，逐一给出其颁布版本、修订版本和官方译本。该表（非常粗略地）可能具有如下结构：

| **法令** | **颁布版本** | **修订版本** | **官方译本** |
|---|---|---|---|
| 第 12/2007 号（2007 年碳基金法） | 查看 2007 年 4 月 7 日颁布版 | 查看 2013 年 2 月 22 日修订版；查看 2015 年 12 月 31 日修订版 | 爱尔兰语官方译本 |
| 第 30/2014 号（2014 年信息自由法） | 查看 2015 年 1 月 10 日颁布版 | 查看 2015 年 9 月 2 日修订版 | 无 |
| …… | …… | …… | …… |

下面给出关于如何用 ELI 编码此用例的一般性指导。这并非定论，实际实施前还需进一步分析：

- 从概念上看，该表中的每一行对应一个“抽象法律资源”，即独立于其时间版本的那部法令。
- 每个法令的 /enacted/（颁布）版本与各 /revised/（修订）版本是同一抽象法律资源的各个特定时间版本；
- 官方译本，如前文“指向保存在另一网站上的官方译本的链接”一节所述，是该法令 /enacted/ 版本（若译自修订版本，则为某一 /revised/ 版本）的一个特定法律表达式；

这将导致页面中编码如下 ELI 元数据（为提高可读性，以 Turtle 语法表示）：

这里只给出重要的结构性元数据；标题、日期、版本等其他元数据也可按上文“ELI 元数据实施”一节所述规则加入。

```
@prefix eisb: <http://www.irishstatutebook.ie/>
# this is the abstract LegalResource corresponding to the first row
eisb:eli/2007/act/12 a eli:LegalResource .
# we declare the /enacted/ and /revised/ versions of this act,
```

86

===== [原文第 89 页] =====

```
# and link each of them to the abstract LegalResource header
# using the eli:is_part_of property
eisb:eli/2007/act/12/enacted a eli:LegalResource .
eisb:eli/2007/act/12/enacted eli:is_part_of eisb:eli/2007/act/12 .
eisb:eli/2007/act/12/revised/2013-02-22 a eli:LegalResource .
eisb:eli/2007/act/12/revised/2013-02-22 eli:is_part_of eisb:eli/2007/act/12 .
eisb:eli/2007/act/12/revised/2015-12-31 a eli:LegalResource .
eisb:eli/2007/act/12/revised/2013-12-31 eli:is_part_of eisb:eli/2007/act/12 .
# we declare the translation as a LegalExpression of the /enacted/ version
<http://www.link.to.the.external.translation.file> a eli:LegalExpression .
<http://www.link.to.the.external.translation.file> eli:realizes eisb:eli/2007/act/12/enacted .
<http://www.link.to.the.external.translation.file> eli:language <http://publications.europa.eu/resource/authority/language/GLE>.
# we declare the abstract LegalResource corresponding to the second row
eisb:eli/2014/act/30 a eli:LegalResource .
# we declare the /enacted/ and /revised/ versions of this act,
# and link each of them to the abstract LegalResource header
# using the eli:is_part_of property
eisb:eli/2014/act/30/enacted a eli:LegalResource .
eisb:eli/2014/act/30/enacted eli:is_part_of eisb:eli/2014/act/30 .
eisb:eli/2014/act/30/revised/2015-09-02 a eli:LegalResource .
eisb:eli/2014/act/30/revised/2015-09-02 eli:is_part_of eisb:eli/2014/act/30 .
```

权威列表的创建

所需权威列表

我们确定需要以下权威列表：

- 资源类型列表；
- 版本状态列表；

此外，须为“eli:passed_by”元数据定义一个单一取值，用于标识"Houses of the Oireachtas"（仅用于法令）。

87

===== [原文第 90 页] =====

ELI 实施指南：技术方面

发布权威列表的流程

发布这些权威列表的流程如下：

1. 创建一个 SKOS 文件来声明各取值的 URI（每个列表一个文件）；
   a. SKOS 文件应使用“哈希命名空间”声明其取值（如 http://www.exemple.ie/tables/resource-type#VALUE_1）；
   b. 每个取值应至少有一个英语标签和一个爱尔兰语标签；
   c. 每个取值可包含定义（英语和爱尔兰语）；
   d. 取值列表可按层次组织；
2. 创建一个 HTML 页面，给出各取值的说明（通常以表格形式）。可以借鉴欧盟出版物局（OPEU）的做法，例如其 resource-type 表 (40)；
3. 把两个文件（SKOS 与 RDF）都放到 Web 服务器上供访问，如 resource-type.rdf 与 resource-type.html
4. （可选）在这 2 个文件之上实现内容协商，根据客户端偏好返回 RDF 变体或 HTML 变体。这通常可以借助 Apache 指令、按照《发布 RDF 词汇表的最佳实践配方》(41) 中的配方 3 来完成

资源类型权威列表的 SKOS 形式

为声明资源类型创建了如下 SKOS 文件：

```
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
  xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
  xmlns:skos="http://www.w3.org/2004/02/skos/core#">
  <skos:ConceptScheme rdf:about="http://www.irishstatutebook.ie/resources/resource-type">
    <rdfs:label xml:lang="en">Irish Statute Book Resource Types Table</rdfs:label>
  </skos:ConceptScheme>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/resource-type#ACT">
```

（脚注 40：出版物局 Resource Type 表 HTML 变体：http://publications.europa.eu/mdr/resource/authority/resource-type/html/resourcetypes-eng.html 与 SKOS 变体：http://publications.europa.eu/mdr/resource/authority/resource-type/skos/resourcetypes-skos.rdf）
（脚注 41：《发布 RDF 词汇表的最佳实践配方》：http://www.w3.org/TR/swbp-vocab-pub/#recipe3）

88

===== [原文第 91 页] =====

```
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/resource-type"/>
    <skos:prefLabel xml:lang="en">Act</skos:prefLabel>
    <skos:prefLabel xml:lang="ga"></skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/resource-type#SI">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/resource-type"/>
    <skos:prefLabel xml:lang="en">Statutory Instrument</skos:prefLabel>
    <skos:prefLabel xml:lang="ga"></skos:prefLabel>
    <skos:altLabel xml:lang="en">Statutory Rules Orders</skos:altLabel>
    <skos:definition xml:lang="en">...</skos:definition>
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/resource-type#CA">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/resource-type"/>
    <skos:prefLabel xml:lang="en">Constitutional Amendment</skos:prefLabel>
    <skos:prefLabel xml:lang="ga"></skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
    <skos:broader rdf:resource="http://www.irishstatutebook.ie/resources/resource-type#ACT" />
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/resource-type#PRV">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/resource-type"/>
    <skos:prefLabel xml:lang="en">Private Act</skos:prefLabel>
    <skos:prefLabel xml:lang="ga"></skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
    <skos:broader rdf:resource="http://www.irishstatutebook.ie/resources/resource-type#ACT" />
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/resource-type#CONS">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/resource-type"/>
    <skos:prefLabel xml:lang="en">Constitution</skos:prefLabel>
    <skos:prefLabel xml:lang="ga"></skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
  </skos:Concept>
</rdf:RDF>
```

89

===== [原文第 92 页] =====

ELI 实施指南：技术方面

版本状态权威列表的 SKOS 形式

为声明版本状态创建了如下 SKOS 文件：

```
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
  xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
  xmlns:skos="http://www.w3.org/2004/02/skos/core#">
  <skos:ConceptScheme rdf:about="http://www.irishstatutebook.ie/resources/version">
    <rdfs:label xml:lang="en">Irish Statute Book Version Table</rdfs:label>
  </skos:ConceptScheme>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/version#ENACTED">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/version"/>
    <skos:prefLabel xml:lang="en">Enacted</skos:prefLabel>
    <skos:prefLabel xml:lang="ga">...</skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
    <skos:scopeNote xml:lang="en">Enacted version only applies to Acts and not Statutory Instruments.</skos:scopeNote>
    <skos:related rdf:resource="http://www.irishstatutebook.ie/resources/resource-type#ACT" />
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/version#REVISED">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/version"/>
    <skos:prefLabel xml:lang="en">Revised</skos:prefLabel>
    <skos:prefLabel xml:lang="ga">...</skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
    <skos:scopeNote xml:lang="en">Revised version only applies to Acts and not Statutory Instruments.</skos:scopeNote>
    <skos:related rdf:resource="http://www.irishstatutebook.ie/resources/resource-type#ACT" />
  </skos:Concept>
  <skos:Concept rdf:about="http://www.irishstatutebook.ie/resources/version#MADE">
    <skos:inScheme rdf:resource="http://www.irishstatutebook.ie/resources/version"/>
    <skos:prefLabel xml:lang="en">Made</skos:prefLabel>
    <skos:prefLabel xml:lang="ga">...</skos:prefLabel>
    <skos:definition xml:lang="en">...</skos:definition>
    <skos:scopeNote xml:lang="en">Made version only applies to Statutory Instruments and not to Acts.</skos:scopeNote>
    <skos:related rdf:resource="http://www.irishstatutebook.ie/resources/resource-type#SI" />
  </skos:Concept>
</rdf:RDF>
```

90

===== [原文第 93 页] =====

出版物局 Cellar 查询

目标

目标是从 Cellar（欧盟出版物局内容库）获取关于所转化指令的信息。这些附加信息将呈现在 eISB 网站上，向用户提供关于被转化指令的更多信息。

这些信息将位于网站中一个单独的标签页，仅当用户选择显示时才展示。

所展示的附加信息可类似于 Eur-Lex 在指令检索结果中显示的内容：

其中包括（除其他外）：

- 指令的标题（英文）；
- 直接访问其 PDF 与 HTML 内容；
- 其“生效”状态；
- 文本的形式（指令）——对 eISB 而言可能不需要，因为被转化的只有指令；
- 直接访问其最新汇编版本；
- 作者；
- 文档的日期。

查询示例

作为起点，我们搭建了以下 SPARQL 查询，用于检索指令的英文标题和日期：

```
prefix cdm: <http://publications.europa.eu/ontology/cdm#>
select STR(?title) ?date
where {
```

91

===== [原文第 94 页] =====

ELI 实施指南：技术方面

```
  ?w a cdm:work .
  ?w cdm:resource_legal_eli "http://data.europa.eu/eli/dir/1980/181/oj"^^xsd:anyURI .
  OPTIONAL { ?w cdm:work_date_document ?date . }
  ?e cdm:expression_belongs_to_work ?w .
  ?e cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> .
  ?e cdm:expression_title ?title .
}
```

预先生成还是实时生成

该查询可以：

- 在用户打开相应标签页时动态运行。
- 优点：
  - 与 Cellar 实时集成——Cellar 中若有变化，会直接反映到页面；
- 缺点：
  - 用户需要额外加载时间；
  - 需要在服务器端增加额外的 servlet/脚本来运行对 Cellar 的一次或多次查询，并生成要显示的相应内容；
  - 视 eISB 用户数量而定，这可能向 Cellar 发送大量查询；
- 在从 XML 文件生成 HTML 时运行一次。
- 优点：
  - 最终用户浏览时无额外加载；
  - 不改变网站架构（不增加 servlet 或脚本）；
- 缺点：

若 Cellar 中的数据发生变化，需要重新生成 HTML 页面才能刷新；

要确定最佳方案还需进一步分析。一种混合方案——查询动态执行，但使用缓存来提升性能、避免大量请求使 Cellar 不堪重负——可能是最优选项。

后续行动

1. 法令——利用 HTML 文件中的目录、各部分与各附表，为一个样例法令创建元数据和 RDFa。“目录”页含完整元数据，其他页面含部分元数据。

92
===== [原文第 95 页] =====

2. 法令——需要为法令启用新的 URI 模式 {level...} 中加入“contents”。例如：<http://www.irishstatutebook.ie/eli/2015/act/14/contents/enacted/en/>，它也将解析为 <http://www.irishstatutebook.ie/eli/2015/act/14/enacted/en>。
3. 法定文书——为一个样例法定文书创建元数据和 RDFa。
4. 法定文书——审查要通过 SPARQL 查询从出版物局 Cellar 提取、并显示在相应 eISB 法定文书 HTML 页面某标签页中的元数据。将 SPARQL 查询脚本需求发送给工作组（TF）。
5. eISB ELI 本体——从 ELI 本体中提取供 eISB 使用的属性，并以 Excel 文件形式发布。
6. 资源类型表和版本表将制作成 SKOS 与 HTML 文件，发布到 www.irishstatutebook.ie/resources。为内容协商修改 Apache 服务器配置。

93

===== [原文第 96 页] =====

ELI 实施指南：技术方面

9. 附录 D：意大利的 ELI 实施

本节给出 2015 年 10 月在巴黎举行的 ELI 研讨会的报告。

ELI URI

以下 ELI URI 由 IPZS（意大利国家印刷造币厂）定义：

官方公报（Gazzetta Ufficiale，www.gazzettaufficiale.it）

标识法律资源的 ELI 以 /eli/id 开头：

- /eli/id/{yyyy}/{mm}/{dd}/{codiceRedazionale}
- /eli/id/{yyyy}/{mm}/{dd}/{codiceRedazionale}/{tipoSerie}

其中：

- yyyy：法令的发布年份
- mm：法令的发布月份
- dd：法令的发布日期
- codiceRedazionale：法令的唯一标识符（编辑代码）
- tipoSerie：官方公报的系列
- numeroAtto：法令编号
- artXX：法令的条文编号

示例：

- http://www.gazzettaufficiale.it/eli/id/2015/04/16/15G00055
- http://www.gazzettaufficiale.it/eli/id/2015/04/16/15G00055/SG

此外，还定义了用于返回结果列表的附加 ELI，它们不以 /eli/id 开头：

- /eli/{tipoAtto}/{yyyy}/{numeroAtto}/{artXX}
- /eli/{tipoAtto}/{yyyy}/{numeroAtto}
- /eli/{tipoAtto}/{annoAtto}
- /eli/{tipoAtto}

94

===== [原文第 97 页] =====

示例：

- http://www.gazzettaufficiale.it/eli/DECRETO/2015/41/2
- http://www.gazzettaufficiale.it/eli/DECRETO/2015/41
- http://www.gazzettaufficiale.it/eli/DECRETO/2015
- http://www.gazzettaufficiale.it/eli/DECRETO

Normattiva（www.normattiva.it）

为 Normattiva 建议了一个较长的 ELI URI：

/eli/it/stato/{ente}/{annoProv}/{meseProvv}/{giornoProvv}/{tipoProvv}/{sottoTipoProvv}/{dominio}/{annoPubbl}{numProvv}/art.{art}/{subArt}/{comma}/{dataVigenza}/{versione}/{lingua}

其中：

- yyyy：法令年份
- numProvv：法令编号
- art：法令的条文编号
- dataVigenza：所检索的时间点，以“yyyymmdd”格式的日期表示
- versione：法令在给定时间点的版本取值"CONSOLIDATED"（汇编）；法令的原始版本取值 0。后一种情况下"dataVigenza"字段被忽略

目前只实现了上述红色标注的参数。我们经讨论认为，该 URI 过长、过于复杂，需要重新设计。IPZS 将提出新的 URI 方案。

ELI 元数据

类

尽管意大利立法仅以意大利语发布，ELI 仍要求使用完整的 FRBR 结构。特别是，这要求为法律表达式层级定义 ELI URI，尽管表达式永远只有一个意大利语版本。法律表达式层级的 ELI URI 可以与法律资源层级相同，只在末尾加上“/ita”。

格式的 URI 将在表达式 URI 之后追加格式代码，即“/ita/html”“. /ita/xml”等。

95

===== [原文第 98 页] =====

ELI 实施指南：技术方面

属性

肯定会实施的属性

- eli:uri_schema：将包含字符串“http://www.gazzettaufficiale.it//eli/id/{yyyy}/{mm}/{dd}/{codiceRedazionale}”。只在法律资源层级表达；
- eli:id_local：对应数据库中的“codiceRedazionale”字段；
- eli:type_document：对应数据库中的“tipoAtto”字段；需要用 SKOS 定义一个取值列表；
- eli:passed_by：对应意大利官方公报的“emettitore”（发布者）取值；
- eli:date_document：对应法令日期（data atto）；
- eli:date_publication：对应刊载该法令的官方公报的日期；
- eli:in_force：可能只适用于特定的汇编版本。可以依据首次生效日期和失效日期来确定；
- eli:first_date_entry_in_force：映射到“inizioVigenza”（生效起始）日期；
- eli:date_no_longer_in_force：映射到“fineVig”（生效终止）日期；
- eli:changes：emendamenti（修正案）、errata corrige（勘误）、avvisi di rettifica（更正通告）
- eli:consolidates / eli:consolidated_by：仅适用于 Normattiva。某个汇编版本与整合进该版本的修正之间的链接。对体量很大的法令，可能影响性能；
- eli:transposes：映射到“Recepimenti e direttive UE”（欧盟指令转化）的 ELI URI。
- eli:language：永远是意大利语。使用 URI http://publications.europa.eu/resource/authority/language/ITA
- eli:title：映射到“TITOLO ATTO”（法令标题）。将直接在页面中标注，不在 RDFa 头中重复；
- eli:publisher：所有格式的发布者都是 IPZS（URI http://ipzs.it）
- eli:format：可能的取值是
- http://www.iana.org/assignments/media-types/application/pdf、

96

===== [原文第 99 页] =====

- http://www.iana.org/assignments/media-types/text/html、
- 以及 http://www.iana.org/assignments/media-types/text/xml；
- eli:version：对 www.gazzettaufficiale.it 上的法律资源，取值永远是"Official Journal"（官方公报）；对 www.normattiva.it 上的法律资源，取值为"consolidated"（汇编）或"original"（原始）。需要用 SKOS 定义一个取值表；
- eli:version_date：www.normattiva.it 上法律资源的汇编日期；

可能实施或需要进一步分析的属性

- eli:relevant_for：可能用于官方公报的第三系列。其他系列可能对应全国范围（意大利）。有待评估；
- eli:is_about：已存在一个分类体系：“materia”（主题）数据。在使用该属性之前，需要为每个术语定义 URI；
- eli:published_in：包含该法律资源的意大利官方公报的实际 URI 或 ELI URI。这要求官方公报有自己的 URI（见下文）；
- eli:publishes：这也要求官方公报有自己的 URI（见下文）；

ELI 元数据发布

研讨会期间在一个样例页面上制作了如下 RDFa 头（译注：原文此处代码因 PDF 双栏排版提取而属性错行，以下已按原意图复原）：

```
<!-- FRBR ELI Skeleton -->
<meta about="gu:id/2015/10/08/15A07510/sg" typeof="eli:LegalResource" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:is_realized_by" resource="gu:id/2015/10/08/15A07510/sg/ita"/>
<meta about="gu:id/2015/10/08/15A07510/sg/ita" typeof="eli:LegalExpression" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita" property="eli:is_embodied_by" resource="gu:id/2015/10/08/15A07510/sg/ita/html" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita/html" typeof="eli:Format" />
<!--
Useful when an ELI URI of the Official Gazette will be defined
<meta about="gu:id/2015/10/08/15A07510/sg/ita/pdf" typeof="eli:Format" />
-->
<meta about="gu:id/2015/10/08/15A07510/sg/ita" property="eli:is_embodied_by" resource="gu:id/2015/10/08/15A07510/sg/ita/xml" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita/xml" typeof="eli:Format" />
```

97

===== [原文第 100 页] =====

ELI 实施指南：技术方面

```
<!-- end skeleton -->
<!-- eli:uri_schema -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:uri_schema" content="http://www.gazzettaufficiale.it/eli/id/{yyyy}/{mm}/{dd}/{codiceRedazionale}" />
<!-- eli:id_local -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:id_local" content="15A07510" />
<!-- Need to define URI for type of documents -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:type_document" resource="http://www.gazzettaufficiale.it/eli/tables/resource-type#DECRETO" />
<!-- Need to define URI for issuers -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:passed_by" resource="http://www.gazzettaufficiale.it/eli/tables/issuers#MINISTERO_DELL_INTERNO" />
<!-- Need to define URI for classification list -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:is_about" resource="http://www.gazzettaufficiale.it/eli/tables/classification#123" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:is_about" resource="http://www.gazzettaufficiale.it/eli/tables/classification#456" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:date_document" content="2015-09-29" datatype="xsd:date" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:date_publication" content="2015-10-08" datatype="xsd:date" />
<!-- Need to be dynamically evaluated using the dates. Need to be sure of the information published. Need to evaluate the performances (civil code) -->
<!-- Make sense only for Normattiva portal -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:in_force" resource="http://data.europa.eu/eli/ontology#InForce-inForce" />
<!-- Make sense only for Normattiva portal -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:first_date_entry_in_force" content="2222-12-12" datatype="xsd:date" />
<!-- Make sense only for Normattiva portal -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:date_no_longer_in_force" content="2222-12-12" datatype="xsd:date" />
<!-- eli:changes : makes sense mostly for Normattiva portal
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:changes" resource="gu:id/2015/10/08/99999999/sg" />
-->
<!-- eli:consolidates : makes sense only for Normattiva portal
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:consolidates" resource="gu:id/2015/10/08/99999999/sg" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:consolidates" resource="gu:id/2015/10/08/99999999/sg" />
...
-->
```

98

===== [原文第 101 页] =====

```
<!-- Need to construct automatically the directive URI based on year and number -->
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:transposes" resource="http://data.europa.eu/eli/[typedocument]/[year]/[number]/oj" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita" property="eli:language" resource="http://publications.europa.eu/resource/authority/language/ITA" />
<!-- eli:title : will be marked up directly in the page content. It keeps the line breaks as they are declared in the page code. -->
<!-- eli:published_in relates the Format level. Need to have a URI for the Official Gazette
<meta about="gu:id/2015/10/08/15A07510/sg/ita/html" property="eli:published_in" resource="http://www.gazzettaufficiale.it/eli/uri.of.the.official.gazette" />
-->
<!--
The eli:publishes metadata could have sense only if we mark up the web page containing the list of the LegalResource of the Official Gazette
Need to have a URI for the Official Gazette
-->
<meta about="gu:id/2015/10/08/15A07510/sg/ita" property="eli:publisher" resource="http://www.ipzs.it" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita/html" property="eli:format" resource="http://www.iana.org/assignments/media-types/text/html" />
<meta about="gu:id/2015/10/08/15A07510/sg/ita/xml" property="eli:format" resource="http://www.iana.org/assignments/media-types/text/xml" />
<meta about="gu:id/2015/10/08/15A07510/sg" property="eli:version" resource="http://www.gazzettaufficiale.it/eli/tables/versions#OJ" />
```

意大利官方公报的 URI 标识符

会上讨论了以下方案，为意大利官方公报的每一期分配一个 ELI，思路类似于 legifrance.gouv.fr 的做法：

- /eli/gu/{serie}/{yyyy}/{mm}/{dd} 是意大利官方公报的基础 URI。更短的 URI（不含日、月等）其实没有意义。系列（serie）是层级上的第一判据。
- /eli/gu/{serie}/{yyyy}/{mm}/{dd}/{gu_number} 用于一天内有多期的特殊情况。若使用不带 {gu_number} 的 URI：
- 若只有一期，则返回对应的该期；
- 若存在歧义，则返回当天发布的所有期号的列表；

99

===== [原文第 102 页] =====

ELI 实施指南：技术方面

- 官方公报的附刊也需要标识：
- /eli/gu/{serie}/{yyyy}/{mm}/{dd}/{annexe_type}/{annexe_number}，或在一天内发布多期时用 /eli/gu/{serie}/{yyyy}/{mm}/{dd}/{gu_number}/{annexe_type}/{annexe_number}；
- 官方公报及其附刊有多种格式，因此有：
- /eli/gu/{serie}/{yyyy}/{mm}/{dd}/{gu_number}/{format}
- /eli/gu/{serie}/{yyyy}/{mm}/{dd}/{gu_number}/{annexe_type}/{annexe_number}/{format}
- 格式可以是 html、pdf 或 p7m

所有这些 URI 均非最终方案，还有待验证。

研讨会上提出的其他问题

ELI URI 的自动构建

有人提出，目前无法自动发现如何构建引用某一特定国家立法的 ELI URI。人们必须阅读并理解目标国家发布的文档（这些文档尚未集中到一个注册库中），并据此编写软件。

对 ELI 模式的结构做形式化描述（使用 RDF 描述或其他技术）可能很有价值，这样软件就能根据它所知道的参数自动构建 ELI URI。

100

===== [原文第 103 页] =====

===== [原文第 104 页] =====

ISBN 978-92-78-43991-0

OA-09-24-036-EN-C
