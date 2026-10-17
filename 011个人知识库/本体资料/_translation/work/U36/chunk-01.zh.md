# ELI 实施指南（2024 第三版·中文全译）

> 原文：ELI 实施指南 ELI implementation guide (欧盟出版物局 2024).pdf ｜ 来源：欧盟出版物局（Publications Office of the European Union） ｜ 原文页数：104 页

===== [原文第 1 页] =====

实施指南

技术方面

作者：ELI 工作组（ELI Task Force）

第三版

I

===== [原文第 2 页] =====

关于欧洲联盟的更多信息可在互联网上获取（http://eu-
ropa.eu）。
本方法指南是在 ISA² 的支持下起草的。ISA² 是欧盟委员会一项
投入 1.31 亿欧元的计划，致力于开发数字化解决方案，以实现跨境、跨
部门的互操作公共服务，造福欧盟各国的公共行政机构、企业和公民。
ISA² 支持范围广泛的行动与解决方案。ISA² 解决方案可免费使用，凡涉
及 IT 的部分均为开源。
ISA² —— 减少官僚程序的 IT 解决方案
您点击，我们链接。
请在 Twitter 上关注我们。
卢森堡：欧盟出版物局，2024 年
印刷版 ISBN 978-92-78-43991-0 doi:10.2830/937300 OA-09-24-036-EN-C
PDF 版 ISBN 978-92-78-43990-3 doi:10.2830/570657 OA-09-24-036-EN-N
© 欧洲联盟，2024 年
在注明出处的前提下允许转载。
由欧盟出版物局于卢森堡印刷
采用 100% 再生纸印刷

===== [原文第 3 页] =====

实施指南

技术方面

作者：ELI 工作组（ELI Task Force）

第三版

1

===== [原文第 4 页] =====

ELI 实施指南：技术方面

2

===== [原文第 5 页] =====

目录

1. 引言与文档范围 .................................9
1.1 预期读者 ........................................................................................9
1.2 ELI 本体版本 .....................................................................................9
1.3 如何阅读本文档 ....................................................................9
1.4 本文档使用的 URI 缩写 ...................................10
2. ELI URI 标识符 ..............................11
2.1 理解 ELI URI 标识符 .....................................................11
2.1.1 什么是 URI？它与 URL 有何区别？ .....11
2.1.2 如何构造 ELI 标识符？ ...................................................12
2.1.3 如何使用"别名 URI"？有何益处？ .....12
2.1.4 什么是"不完整 ELI"？相应行为
应是什么？...........................................................................13
2.1.5 ELI URI 标识符有哪些示例？ .......................13
2.1.6 ELI 标识符方案发布在哪里？ ......14
2.2 构建 URI 标识符.............................................................................15
2.2.1 构造 ELI 标识符可使用哪些组件？ ...15
2.2.2 ELI 标识符中的 {language} 组件应使用
双字母代码还是三字母代码？ .......................16
2.2.3 如何为细分单元（条与款）创建
ELI？ ......................................................................................16
3. ELI 本体（数据模型） ................................................17
3.1 ELI 本体概述 .............................................................................17
3.1.1 什么是 ELI 本体？..........................................................17
3.1.2 ELI 本体的命名空间是什么？ ..............................17
3.1.3 ELI 本体背后的设计理念是什么？ ..........17
3.1.4 什么 _不是_ ELI 本体？ ...........................................18
3.1.5 ELI 本体的范围是什么？它能处理立法
草案（法案、立法项目等）吗？ ..........18
3.1.6 ELI 本体为何基于英文术语？它有
翻译吗？ ..........................................................................................18
3.1.7 ELI 本体的发布历史是怎样的？ .......................19
3.2 ELI 复用的其他本体 ..........................................................20
3.2.1 什么是 FRBR？ELI 为何基于它？........................20
3.2.2 什么是 Dublin Core？ELI 为何基于它？ .......21
3

===== [原文第 6 页] =====

ELI 实施指南：技术方面

3.2.3 什么是 SKOS？ELI 为何基于它？ .......................21
3.3 ELI"骨干"类 ..............................................................................22
3.3.1 什么是 eli:LegalResource？ .........................................22
3.3.2 什么是 eli:LegalExpression？ ......................................23
3.3.3 什么是 eli:Format？ ..................................................................23
3.3.4 ELI 为何包含 eli:Work、eli:Expression、
eli:Manifestation？ ............................................................................24
3.3.5 我应该使用 eli:Work、eli:Expression、eli:Manifestation 吗？ .24
3.3.6 如何将法律资源分组（物理上或
逻辑上）？ ...........................................................................24
3.3.7 什么是"抽象法律资源"？ ...............................25
3.4 ELI 属性 .................................................................................................25
3.4.1 ELI 中的必备属性有哪些？ ...................25
3.4.2 ELI 本体中的重要属性有
哪些？ ........................................................................................................26
3.4.3 使用 ELI 可以断言 LegalResource 或 LegalEx-
pression 之间哪些类型的链接？ ...................................27
3.4.4 ELI 中与一部法令相关的不
同日期有哪些？ .....................................................................28
3.4.5 如何从本国立法链接到欧盟立
法？ .................................................................................................28
3.4.6 eli:LegalResource、eli:LegalExpression 和 eli:Format
三个层级共有的属性有哪些？ ..29
3.4.7 为什么某些属性的定义域/值域定义为
(eli:LegalResource or eli:LegalExpression)？ ...............29
3.4.8 为什么某些属性同时有对象属性和数据属性
两个版本（如 eli:publisher 与 eli:publisher_
agent）？ ..................................................................................................30
3.4.9 ELI 为什么使用自定义注释属性来映射
Dublin Core，而不用 rdfs:subPropertyOf？ .....31
3.5 ELI 受控词汇表 ...................................................................31
3.5.1 eli:in_force 的可能取值有哪些？ ..............31
3.5.2 eli:legal_value 的可能取值有哪些？ .......32
3.5.3 eli:language 的可能取值有哪些？ ...........33
3.5.4 eli:relevant_for 与 eli:jurisdiction 的可能取值有
哪些？ .................................................................................33
3.5.5 eli:format 的可能取值有哪些？ ..................33
3.6 组合与扩展 ELI 本体 ......................................34
4

===== [原文第 7 页] =====

3.6.1 我在 ELI 中找不到需要的属性/类，但我知道它存在于
其他某个本体中。我可以将它与 ELI 组合
使用吗？ ...............................................................................34
3.6.2 我在 ELI 中找不到需要的属性/类，在其
他任何地方也找不到。我可以用自己的属性/
类扩展 ELI 吗？ ......................................................................................................35
3.7 在我的环境中实施 ELI 本体 ........................35
3.7.1 在 ELI 语境下我应识别什么？ ................35
3.7.2 什么应视为 LegalResource，什么
应视为 LegalExpression？ ................................36
3.7.3 我的法律资源都是单语的。是否仍应使用
LegalResource 与 LegalExpression 之间的
FRBR 区分？...............................................................37
3.7.4 我想用 eli:transposes、
eli_ensures_implementation_of 或 eli:applies 链接到某部
欧盟指令。我应指向该欧盟指令的 LegalResource，
还是其某一语言特定的 LegalExpression？ .............37
3.7.5 ELI 本体定义了逆属性（eli:changes/
eli:changed_by、eli:realizes/eli:is_realized_by 等）。
我应当把信息两个方向都表达，还是只表达
一个方向即可？ ......................................................37
3.7.6 在 ELI 中描述法律法令的细分单元（如
节或条）的推荐方式是什么？ .......38
3.7.7 如何描述文档的附件？ ............38
3.7.8 如何描述立法草案（法案、立法项
目等）？ ...........................................................................................38
3.7.9 立法文献库的详细程度不统
一。只对部分法令填写某些 ELI 字段、其他法
令不填，可以吗？ ........................................39
3.8 为 ELI 属性定义自己的受控取值 ........39
3.8.1 我需要定义哪些取值列表？ ...............39
3.8.2 如何定义自己的取值列表？ .......................39
4. ELI 发布 ...................................................................40
4.1 使用 RDFa 传播我的元数据 ....................................40
4.1.1 发布 ELI 元数据的推荐方式有
哪些？ ...................................................................................40
4.1.2 在哪里可以进一步了解 RDFa？ ................................40
4.1.3 我需要 RDFa Lite 还是 RDFa Core？ .................................40
4.1.4 有没有在 HTML 页面中以 RDFa 形式添加
ELI 元数据的简单示例？ ................................................41
5

===== [原文第 8 页] =====

ELI 实施指南：技术方面

4.1.5 如何测试我的 RDFa 标记是否正确？ ..............41
4.1.6 我的 HTML 页面结构复杂，难以方便地
进行 RDFa 标注。有哪些可行的变通
方案？ ..............................................................................................41
4.1.7 文本本身的内容是否应加 RDFa
标记？ .....................................................................................................42
4.1.8 解析 RDFa 元数据可以使用哪个 RDFa 编程
库？ ..............................................................................42
4.1.9 我的页面是 JavaScript 动态生成的（包括
ELI 元数据）。这有问题吗？ .................42
4.2 使用 JSON-LD 传播我的元数据 ...........................43
4.2.1 RDFa 与 JSON-LD 之间有什么区别？ 43
4.2.2 在哪里可以进一步了解 JSON-LD？ ........................43
4.2.3 用什么工具可以校验我的 RDFa 或 JSON-LD 中的 ELI
元数据是否正确？ ....................................................43
4.3 传播流程 ....................................................................44
4.3.1 我的发布流程依赖 XML；能把 ELI
元数据嵌入 XML 文档内吗？ .....................................44
4.3.2 我们的立法文件没有关联的结构化元数据，
能手工创建 ELI 著录吗？ 44
4.3.3 ELI 是 RDF。以 RDF 发布 ELI
元数据需要 RDF 数据库（三元组库）吗？ .................................................44
4.3.4 实现 ELI URI 访问应使用重定向还是
转发？ .........................................................................................45
4.4 传播 SKOS 词汇表 ....................................................45
4.4.1 如何发布和公示我定义的取值列表？可以使用
什么工具？ .................................................45
4.5 ELI 工具 .............................................................................................................46
4.5.1 什么是 ELI 校验器？...........................................................46
4.5.2 什么是 ELI 标注工具？ ...........................................46
4.5.3 什么是 ELI/XML？ ............................................................................47
4.6 其他语义网相关问题 ........................................48
4.6.1 可以用哪些工具可视化页面中编码的 RDF
三元组图？ .......................................................48
4.6.2 什么是内容协商？ .................................................49
4.6.3 在哪里可以搜索语义网方面的通用工具
与技术？ ..............................................................50
4.6.4 什么是 schema.org？什么是"立法扩展"？如何使用它？会有什么
益处？ .....50
6
===== [原文第 9 页] =====

5. ELI 同步（"支柱 IV"） .......................................52
5.1 ELI 支柱 IV 概述 ..................................................................................52
5.1.1 什么是 ELI 支柱 IV？它为什么重要？ .................52
5.1.2 要符合 ELI 支柱 IV 的要求，我应当发布
什么？ ......................................................................................................52
5.2 ELI 支柱 IV 实施 ..................................................................53
5.2.1 什么时候应当发布多个站点地图（sitemap）？....................53
5.2.2 ELI 站点地图与既有的传统站点地图是什么
关系？ ....................................................................53
5.2.3 能否在站点地图和/或 Atom 订阅源中加入
额外元数据？ ................................................................................53
5.2.4 生成站点地图和 Atom 订阅源可以使用
哪些工具？ .......................................................................53
5.2.5 生成 Atom 订阅源是否应当实现消息队列或
发布/订阅系统？ .........................................54
6. 附录 A：丹麦的 ELI 实施 ......................55
7. 附录 B：法国的 ELI 实施...........................66
8. 附录 C：爱尔兰的 ELI 实施 ..........................75
9. 附录 D：意大利的 ELI 实施 ..............................94
7

===== [原文第 10 页] =====

ELI 实施指南：技术方面

本文档是一份技术指南，以常见问题解答（FAQ）的形式编写，面向成员国实施欧洲立法标识符（European Legislation Identifier，ELI）的工作。它涵盖以下方面：

- ELI URI 标识符。
- ELI 本体。
- ELI 元数据发布。
- ELI 支柱 IV 规范。
- 附录中的 ELI 用例。

目标读者是需要在各自的 legal publishing system（法律发布系统）中实施 ELI 的开发人员或项目经理。

修订历史

| 版本 | 日期 | 作者 | 修改内容 |
|---|---|---|---|
| v0.1 | 12/12/2014 | Thomas Francart | 包含本体部分的草稿版本 |
| v0.2 | 12/05/2015 | Thomas Francart | 将丹麦用例收录为附录 |
| v0.3 | 01/06/2015 | Thomas Francart | 应用了正式的样式、页眉和页脚 |
| v0.4 | 23/06/2015 | Thomas Francart | 重构文档结构以供 ELI 工作组审校 |
| v0.5 | 27/08/2015 | Thomas Francart | 所有问答的第一版 |
| V1.0 | 30/10/2015 | Thomas Francart | 整合法国的反馈，并将研讨会报告收录为附录（法国、爱尔兰和意大利） |
| V1.1 | 11/11/2015 | Thomas Francart | 整合来自法国、丹麦及出版物局的反馈 |
| V1.2 | 01/09/2016 | Thomas Francart | 针对 ELI 本体 v1.1 更新指南 |
| V1.3 | 10/10/2017 | Thomas Francart | |
| V1.4 | 21/10/2020 | Thomas Francart | 基于 ELI 1.3 更新 |
| V1.5 | 01/08/2023 | Thomas Francart | 基于 ELI 1.4 与 ELI 支柱 IV 更新 |
8

===== [原文第 11 页] =====

1. 引言与文档范围

1.1 预期读者

ELI（欧洲立法标识符，European Legislation Identifier）是一项旨在改善对欧洲立法及各成员国立法的获取的举措。

本文档面向技术读者编写，旨在帮助开发人员和项目经理在其本国实施 ELI。

1.2 ELI 本体版本

本指南参照 ELI 本体的 1.4 版。

1.3 如何阅读本文档

本文档以常见问题解答（FAQ）的形式编写。它力求尽可能贴近 ELI 实施过程中从技术角度可能引发的真实问题。其素材来自各成员国 ELI 实施中收集到的问题与反馈。

本文档分为 4 个主要部分，对应 ELI 的 4 根支柱：

- ELI URI 标识符。
- ELI 本体（数据模型）。
- ELI 发布。
- ELI 同步（"支柱 IV"）。

文档中的每个小节标题对应一个问题，答案在该节正文中给出。每个答案之后还附有对文档中其他相关问题小节的引用。

本文档还收录了与部分有意实施 ELI 的成员国开展的 ELI 技术研讨会的反馈，作为附录：

- 附录 1：丹麦的 ELI 实施
- 附录 2：法国的 ELI 实施
9

===== [原文第 12 页] =====

ELI 实施指南：技术方面

- 附录 3：爱尔兰的 ELI 实施
- 附录 4：意大利的 ELI 实施

1.4 本文档使用的 URI 缩写

本文档正文中引用完整 URI 时使用等宽字体并以尖括号括起，例如
<http://example.org/ns/example>。

本文档正文中还会以缩写形式引用 URI。缩写 URI 以不带尖括号的等宽字体引用，并应按下表中的缩写对照表还原。

| URI | 缩写 |
|---|---|
| http://data.europa.eu/eli/ontology# | eli: |
| http://data.europa.eu/eli/eli-draft-legislation-ontology# | eli-dl: |
| http://www.w3.org/1999/02/22-rdf-syntax-ns# | rdf: |
| http://www.w3.org/2000/01/rdf-schema# | rdfs: |
| http://www.w3.org/2004/02/skos/core# | skos: |
| http://purl.org/dc/terms/ | dct: |
| https://www.iana.org/assignments/media-types/ | iana: |

因此，例如 eli:LegalResource 就是 <http://data.europa.eu/eli/ontology#LegalResource> 的缩写。

10

===== [原文第 13 页] =====

2. ELI URI 标识符

2.1 理解 ELI URI 标识符

2.1.1 什么是 URI？它与 URL 有何区别？

URI 代表统一资源标识符（Uniform Resource Identifier）。URI 用于在网络上标识事物：文档、人物、概念、地域等。任何（现实世界中的）事物都可以用 URI 来标识。

URL 代表统一资源定位符（Uniform Resource Locator）。URL 用于在网络上定位文档：一个页面、一幅图像、一段视频等。每个文档在网络上都有（至少）一个 URL。

由于 URI 是现实世界事物的唯一标识符，它们不一定对应某个文档的 URL。换句话说，如果你把一个 URI 复制粘贴到浏览器的地址栏中，可能会收到 HTTP 404"文档未找到"错误。不过这并无问题，并不意味着该 URI 有误或系统出了故障。话虽如此，很多 URI 同时也是 URL，解引用（dereference）时确实会返回一个页面。

在 ELI 语境下，URI 用于标识法律资源、这些资源以特定语言和格式呈现的表达、通过或制定法律的主体（agent）、地理区域、语言以及其他概念。表达 ELI 元数据所需的一切事物都用 URI 标识。

在 ELI 语境下，URI 被认为是用"组件（component）"构造的；URI 组件是作为 URI 一部分使用的信息片段，如 {year}、{type_document}、{language} 等。组件通常以"/"分隔，例如 http://exemple.eu/eli/{type_document}/{year}/{language}。

另见：

- 在 ELI 语境下我应识别什么？
- 实现 ELI URI 访问应使用重定向还是转发？

11

===== [原文第 14 页] =====

ELI 实施指南：技术方面

2.1.2 如何构造 ELI 标识符？

在 ELI 语境下创建 URI 时应遵循一些准则：

- 创建贴近用户引用立法方式的标识符；不要使用无人能懂的不透明或晦涩标识符；标识符应当对最终用户"可读"。
- 创建组件随时间保持稳定的标识符。一个典型的反面例子是各部的名称：它们经常变更，标识符不应以其为基础。
- 使用合理且"可裁剪（hackable）"的组件层次结构创建标识符；用户应当能够通过删除组件（通常是删除末尾的组件）来"裁剪"URI。

另见：

- ELI URI 标识符有哪些示例？
- 构造 ELI 标识符可使用哪些组件？

2.1.3 如何使用"别名 URI"？有何益处？

我们可以区分两类 ELI 标识符：

1. 规范 URI（canonical URI）：标识某一资源的官方 URI；通常该 URI 会用作编码数据的 RDF 三元组的主语，并且如果存在元数据库，它就是其中存储的主键。
2. 别名 URI（alias URI）：指向由规范 URI 标识之资源的其他 URI。这些别名 URI 可以作为用户标识或访问相应资源的替代途径，但通常不在内部表达元数据时使用。

以法国为例，它已经为立法使用一种称为"NOR"的标识符。这一技术标识符虽然唯一，但大多数用户并不了解。因此法国定义了 2 个 ELI，一个使用 NOR，另一个使用自然编号；这使不了解 NOR 的用户仍能创建链接或处理与该立法关联的元数据。例如，使用 NOR 的 ELI http://legifrance.gouv.fr/eli/loi/2014/10/13/AGRX1324417L/jo/texte 的别名为 http://legifrance.gouv.fr/eli/loi/2014/10/13/2014-1170/jo/texte。

12

===== [原文第 15 页] =====

另见：

- ELI URI 标识符有哪些示例？

2.1.4 什么是"不完整 ELI"？相应行为应是什么？

完整的 ELI URI（规范的或别名的）用作立法的标识符。此外，理想的做法是：当用户只创建指向 URI 开头部分（即只含前几个 URI 组件）的链接时，这些 URI 也有合理的行为。这能让用户更容易在立法中找到路径。

例如，出版物局将指令和条例的规范 ELI 定义为 /eli/{typedoc}/{year}/{natural_number}/oj。因此，还定义了下列 URI 模式及其相应行为：

- /eli/{typedoc}：应返回给定类型全部文档的（分页）列表。
- /eli/{typedoc}/{year}：应返回给定年份发布的给定类型全部文档的（分页）列表。
- /eli/{typedoc}/{year}/{natural_number}：应重定向到具有给定文档类型、年份和编号的文档的最新汇编版本（consolidated version）或基础法令。

尽管"不完整 ELI"严格说来不是"标识符"——就它们并不标识系统中的某个资源这一意义而言——它们简化了资源发现，并使系统更加一致。

2.1.5 ELI URI 标识符有哪些示例？

下面给出的 ELI 模式不应视为对各机构 ELI 的完整文档，仅用于说明 ELI 可以如何定义。每个给定模式都有其特殊情况。

出版物局：

- http://data.europa.eu/eli/{typedoc}/{year}/{natural_number}/oj：标识指令或条例的规范 ELI。
- http://data.europa.eu/eli/{typedoc}/{year}/{natural_number}/corrigendum/{publication_date}/oj：标识更正件（corrigendum）的规范 ELI。

13

===== [原文第 16 页] =====

ELI 实施指南：技术方面

- http://data.europa.eu/eli/{typedoc}/{year}/{natural_number}/{point-in-time}：标识更正件的规范 ELI。（译注：原文如此，按模式推断应为标识给定时间点的版本）
- （以及其他模式）。

法国：

- /eli/{type}/{year}/{month}/{day}/{natural identifier}/{version}/{level}/{point-in-time}/fr/{format}：法典（codes）之外文本的规范标识符。
- /eli/{type}/{year}/{month}/{day}/{natural identifier}/{version}/texte/{point-in-time}：文本 HTML 版本的快捷方式。
- （以及其他模式）。

{natural identifier} 组件可以是 NOR（唯一的文本标识符），或基于年份与法律编号的标识符。

爱尔兰：

- http://www.irishstatutebook.ie/eli/{year}/{type}/{natural identifier}：在电子版爱尔兰法令书（electronic Irish Statute Book，eISB）上标识一部已通过并公布的法令（Act）。
- http://www.irishstatutebook.ie/eli/cons/{point in time}/{language}：在特定时间点（发布日期）eISB 上公布的给定语言版本的宪法。
- （以及其他模式）。

卢森堡：

- http://eli.legilux.public.lu/eli/etat/leg/{type}/{year}/{month}/{day}/{id}：标识在 Mémorial 公报（Memorial）上公布的一部法律。
- （以及其他模式）。

其他 URI 模式在 Eur-Lex 上的 ELI 注册库（registry）中描述。

2.1.6 ELI 标识符方案发布在哪里？

出版物局维护着一个注册库，收录已实施 ELI 的成员国所使用的 ELI 标识符方案（1）。

（脚注 1：Eur-Lex 上的 ELI 注册库：http://eur-lex.europa.eu/eli-register/about.html）

14
===== [原文第 17 页] =====

2.2 构建 URI 标识符

2.2.1 构造 ELI 标识符可使用哪些组件？

ELI 建议使用下列组件创建 URI。这些组件均为可选，且可按任意顺序使用，取决于法律被引用的方式；推荐格式为取值提供了指导，但不是绝对要求。

| ELI 组件 | 推荐格式 | 补充说明 |
|---|---|---|
| {jurisdiction} | 2 字母国家代码 | |
| {agent} 和 {sub-agent} | 无推荐格式 | 用于行政层级结构和子结构的代码。成员国需自行定义取值。 |
| {year}、{month} 和 {day} | {year}：4 位数字；{month} 和 {day}：2 位数字 | 这些组件不必一起使用（例如可以只用 {year} 而不用 {month} 或 {day}）。 |
| {type} 和 {subtype} | 无推荐格式 | 法令的性质（法律、政令、法案草案等）。成员国需自行定义取值。 |
| {natural identifier} | 无推荐格式 | |
| {domain} | 无推荐格式 | 主题分类。成员国需自行定义取值。 |
| {level 1}、{level 2} 和 {level N} | 无推荐格式，另见 2.2.3 | 对立法某一细分单元或更小细分单元的引用（例如条与款）。 |
| {point-in-time} | YYYYMMDD 或 YYYY-MM-DD | 用于检索在给定日期有效的立法版本。注意，邀请引入欧洲立法标识符的理事会结论仅推荐 YYYYMMDD，但使用 YYYY-MM-DD 的实现仍然有效。 |
| {version} | 无推荐格式 | 用于区分基础法令或汇编版本。 |
| {language} | 3 字母语言代码（ISO-639-1）（译注：原文如此） | 用于区分立法的不同语言变体。注意，邀请引入欧洲立法标识符的理事会结论并未明确列出该组件，但它始终是标识 eli:Format 层级的 URI 的一部分。 |
| {format} | 一种文件格式，如 "pdf" 或 "html" | |

注意，ELI-DL 还为 ELI-DL URI 提出了额外的 URI 组件。这些额外组件在 ELI-DL URI 规范文档（脚注 2）中有记载。

（脚注 2：ELI-DL URI 规范文档：https://joinup.ec.europa.eu/sites/default/files/distribution/access_url/2022-03/425ea67e-2eec-4c07-9af0-a6aee3915919/ELI-DL-v2.zip）

15

===== [原文第 18 页] =====

ELI 实施指南：技术方面

另见：

- 在 ELI 语境下我应识别什么？

2.2.2 ELI 标识符中的 {language} 组件应使用双字母代码还是三字母代码？

ELI 明确建议在构建 ELI URI 时对 {language} 组件使用三字母代码（ISO-639-2）。语言代码列表见代码清单页（脚注 3）。

话虽如此，使用双字母语言代码的实现仍然有效。在这种情况下，预期应实现从一种代码到另一种代码的别名机制。

2.2.3 如何为细分单元（条与款）创建 ELI？

在为细分单元设计 ELI 时，需要把标识细分单元类型（节、条、款等）的代码与细分单元的编号或标识符（1、A、1.5.9 等）组合起来。有两种组合方式：

a. 用斜杠分隔细分单元类型和编号，就像 URI 中的其他组件一样，例如 /eli/law/2015/123/article/3/paragraph/2。

b. 把细分单元类型与其编号连接为单个组件，使用另一种分隔符，通常是下划线"_"；例如 /eli/law/2015/123/article_3/paragraph_2。

上面的方案 b 更受推荐，因为方案 a 会产生没有意义的不完整 ELI，如 /eli/law/2015/123/article/3/paragraph 和 /eli/law/2015/123/article。

另见：

- 什么是"不完整 ELI"？相应行为应是什么？
- 在 ELI 中描述法律法令的细分单元（如节或条）的推荐方式是什么？

（脚注 3：ISO-639-3 代码清单：http://www-01.sil.org/iso639-3/codes.asp）

16

===== [原文第 19 页] =====

3. ELI 本体（数据模型）

3.1 ELI 本体概述

3.1.1 什么是 ELI 本体？

ELI 本体定义了一个用于描述法律资源的核心模型，旨在支持这些法律资源元数据的关联数据发布，尤其是在欧盟范围内。它基于 FRBR 模型，并兼容各国法律体系的差异，以构建法律公报和官方公报的语义网。

另见：

- 什么 _不是_ ELI 本体？
- 什么是 FRBR？ELI 为何基于它？
- ELI 本体的范围是什么？它能处理立法草案（法案、立法项目等）吗？

3.1.2 ELI 本体的命名空间是什么？

http://data.europa.eu/eli/ontology#，通常用前缀 eli: 缩写。该 URI 解析到本体的 OWL 文件。

3.1.3 ELI 本体背后的设计理念是什么？

ELI 本体是一个用于在网上共享法律资源元数据的模型。因此，它力求做到：

- 灵活，以兼容欧洲各法律体系的不同视角。
- 通用，以促进已发布法律元数据之间的互操作性。
- 易于使用且文档完善，以便成员国能够简单部署。
- 开放，构建于标准语义网技术（RDF、OWL）和词汇表（FRBR、SKOS、Dublin Core）之上。

17

===== [原文第 20 页] =====

ELI 实施指南：技术方面

3.1.4 什么 _不是_ ELI 本体？

ELI 本体不是：

- 描述法律资源的终极模型；它是在网上发布法律资源元数据时多方妥协的结果，因此对所用的属性和关系做了简化；其他数据模型——例如编辑系统内部使用的模型——要详细得多。
- 描述法律文档自身结构的文档模型；ELI 只采集文档的元数据。

3.1.5 ELI 本体的范围是什么？它能处理立法草案（法案、立法项目等）吗？

ELI 旨在描述一个国家的法律文献库；因此，它不包含描述立法草案所需的结构，后者在一个名为 ELI-DL（脚注 4）（ELI for Draft Legislation，面向立法草案的 ELI）的独立扩展中描述。如需描述立法草案，应依赖 ELI-DL。

不过，ELI 确实包含几个通用 FRBR 类（eli:Work、eli:Expression、eli:Manifestation），它们并不特别聚焦于立法，可以作为对非立法文档进行分类和描述的基础。

另见：

- ELI 为何包含 eli:Work、eli:Expression、eli:Manifestation？
- 我应该使用 eli:Work、eli:Expression、eli:Manifestation 吗？

3.1.6 ELI 本体为何基于英文术语？它有翻译吗？

ELI URI 是技术性标识符。因此，它们对其所表示的概念应当是唯一的。它们本可以基于完全不透明的字符串（例如 eli:ab09j5），但基于词语构建标识符可使模型和数据更易读；选择英语是因为其他词汇表已经使用英文单词作为其标识符的基础，而且它是 ELI 工作组全体成员共同使用的语言。

（脚注 4：ELI-DL：https://joinup.ec.europa.eu/collection/eli-european-legislation-identifier/solution/eli-ontology-draft-legislation-eli-dl）

18

===== [原文第 21 页] =====

成员国参与了 ELI 本体标签和定义的翻译。这些译文已发布在 Joinup 上（脚注 5），提供葡萄牙语、意大利语、法语、马耳他语和爱尔兰语版本。

3.1.7 ELI 本体的发布历史是怎样的？

ELI 本体的版本历史可在 EU Vocabularies 网站上查阅（脚注 6）。每个版本都附有详细的发布说明。ELI 本体的 OWL 文件本身也提供了一条历史说明。

ELI 1.4（2022 年）：

- 引入 eli:ComplexWork 和 eli:WorkSubdivision。
- 拓宽了某些属性的定义域和值域，使其适用于通用 FRBR 类。

ELI 1.3（2020 年）：

- 引入与 ELI-DL 兼容所需的变更。
- 引入会签（countersignature）、确保实施（ensures implementation of）、细分单元类型（type of subdivision）。

ELI 1.2（2018 年）：

- 在 Format 上引入 media_type。
- 引入 Expression 之间的 is_translation_of 链接。
- 引入 cited_by_case_law 以链接到代表性判例。

ELI 1.1（2016 年）：

- 细化了法律分析链接，提供修正（amendments）、废止（repeals）、生效（commencement）或更正（correction）链接。
- 引入编号（number）、适用日期（date of applicability）和管辖权（jurisdiction）元数据。
- 引入责任方（responsible）、发布者（publisher）和权利持有人（rightholder）属性的字面量变体。

ELI 1.0（2014 年）：

- 提供描述法律资源所需的基于 FRBR 的结构。

（脚注 5：ELI 译文：https://joinup.ec.europa.eu/solution/eli-ontology-translations）

（脚注 6：ELI 版本历史：https://op.europa.eu/en-GB/web/eu-vocabularies/model/-/resource/dataset/eli）

19

===== [原文第 22 页] =====

ELI 实施指南：技术方面

3.2 ELI 复用的其他本体

3.2.1 什么是 FRBR？ELI 为何基于它？

FRBR 代表书目记录功能需求（Functional Requirements for Bibliographic Records）。它是由图书馆专家创建的概念模型，它将附着于一条书目记录的信息划分为 4 个类别：

- 描述单件复本的属性（例如作者在扉页上的题献）。
- 该复本所属版本的属性（例如出版者）。
- 其文本内容的属性（例如文本的语言）。
- 其艺术创作的属性（例如关键词）。

这 4 个类别在 FRBR 中命名为：

- 单件（Item）。
- 表现形式（Manifestation）。
- 表达式（Expression）。
- 作品（Work）。

FRBR 被形式化并细化为一个更具体的模型，称为 FRBRoo（脚注 7），即"面向对象的 FRBR"。FRBRoo 随后被实现为命名空间 http://iflastandards.info/ns/fr/frbr/frbroo/ 下的一个 RDFS 本体。

ELI 包含扩展 FRBRoo 模型的通用 FRBR 类 eli:Work、eli:Expression、eli:Manifestation。单件（Item）层级不属于 ELI。然后，ELI 用专门适用于立法的类细化作品、表达式和表现形式这三个概念：eli:LegalResource 扩展 eli:Work，eli:LegalExpression 扩展 eli:Expression，eli:Format 扩展 eli:Manifestation。

划分为多个概念层级可以：

- 创建指向或来自某一精确描述层级的链接：指向一份经电子签署的官方公报、文本的某个给定汇编版本，或该文本整体。
- 归并部分信息，避免对文档的每一种格式（"PDF"、"印刷"、"HTML"、"XHTML" 等）重复例如文档类型（"指令"）之类的内容：文档类型是在作品（Work）层级表达的属性，不会在每个表现形式（Manifestation）上重复。

（脚注 7：FRBRoo：http://www.cidoc-crm.org/frbroo/）

20

===== [原文第 23 页] =====

另见：

- 什么是 eli:LegalResource？
- 什么是 eli:LegalExpression？
- 什么是 eli:Format？
- 我的法律资源都是单语的。是否仍应使用 LegalResource 与 LegalExpression 之间的 FRBR 区分？

3.2.2 什么是 Dublin Core？ELI 为何基于它？

Dublin Core 元数据术语（Dublin Core Metadata Terms）是一组共 55 个元数据属性，可用于描述网络资源（视频、图像、网页等），以及书籍或 CD 等物理资源和艺术品等对象。它涵盖"创建者（creator）"、"日期（date）"、"权利（rights）"等通用概念。

ELI 属性映射到相应的 Dublin Core 元数据。例如，ELI 属性 eli:title_alternative 和 eli:title_short 映射到 Dublin Core 元数据"alternative (title)"；又如 ELI 属性 eli:transposes / eli:transposed_by、eli:cites / eli:cited_by 以及 ELI 中的所有其他关系，都映射到 Dublin Core 元数据"relation"。

这种映射声明使模型更易于理解。在 ELI 1.1 中，该映射不是用 rdfs:subPropertyOf 声明的，而是使用自定义注释属性 eli:isSpecificPropertyOf。

另见：

- ELI 本体中的重要属性有哪些？
- ELI 为什么使用自定义注释属性来映射 Dublin Core，而不用 rdfs:subPropertyOf？

3.2.3 什么是 SKOS？ELI 为何基于它？

SKOS 代表简单知识组织系统（Simple Knowledge Organization System）。它是一种用于结构化受控词汇表、叙词表、规范表等的数据模型。SKOS 的核心是"概念（Concept）"这一概念，这些概念可以：

- 拥有首选标签或备选标签。
21

===== [原文第 24 页] =====

ELI 实施指南：技术方面

- 通过语义关系组织，包括层级关系或横向关系。
- 由定义、注释、示例等提供文档说明。
- 映射到其他词汇表的概念。

ELI 使用 SKOS 来声明 eli:in_force、eli:format 和 eli:legal_value 等属性的取值列表。

ELI 还使用 SKOS 来声明其他一些属性必须从受控取值集中取值，但保留取值列表的开放性。eli:is_about、eli:type_document、eli:type_subdivision、eli:version、eli:passed_by、eli:relevant_for 和 eli:jurisdiction 就属于这种情况。

另见：

- eli:in_force 的可能取值有哪些？
- eli:legal_value 的可能取值有哪些？
- eli:format 的可能取值有哪些？
- 我需要定义哪些取值列表？

3.3 ELI"骨干"类

3.3.1 什么是 eli:LegalResource？

法律资源（legal resource）是立法文献库中一件独立的智力创作（即其智力内容）。例如，"2005 年第 3 号法令"这一概念——不指明语言（在多语环境中）、也不指明格式——就应视为一个法律资源。

法律资源可以用模型中定义的属性来描述并相互链接。一个法律资源可以表示一部法律法令或法令的任何组成部分，例如某一条。LegalResource 的一个特定子类 LegalResourceSubdivision 已在 ELI 1.1 中引入，可用于给出法律法令组成部分的类型。

22
===== [原文第 25 页] =====

另见：

- 什么应视为 LegalResource，什么应视为 LegalExpression？
- 如何将法律资源分组？
- 在 ELI 中描述法律法令的细分单元（如节或条）的推荐方式是什么？

3.3.2 什么是 eli:LegalExpression？

法律表达（legal expression）是法律资源以"符号序列"（通常是字母数字字符）形式的智力实现。

例如，法律资源因任何原因（语言等）而内容被确定且与其他版本不同的任何版本。

法律表达必须用 eli:realizes 属性链接到它们所表达的法律资源。一个法律表达如果不与且仅与一个法律资源相链接就不能存在，eli:realizes 属性是必备的。

另见：

- 什么应视为 LegalResource，什么应视为 LegalExpression？
- 我的法律资源都是单语的。是否仍应使用 LegalResource 与 LegalExpression 之间的 FRBR 区分？

3.3.3 什么是 eli:Format？

格式（format）是某一法律表达的物理体现，可以是纸质形式或任何电子格式。

例如，该法律表达的任何电子或物理格式（XML、TIFF、PDF 等）；例如"2005 年第 3 号法令"的 PDF 版本应视为一个格式。

格式必须用 eli:embodies 属性链接到它们所体现的法律表达。

格式用 eli:is_exemplified_by 属性指向相应文档的实际文件 URL。

23

===== [原文第 26 页] =====

ELI 实施指南：技术方面

另见：

- eli:legal_value 的可能取值有哪些？
- eli:format 的可能取值有哪些？

3.3.4 ELI 为何包含 eli:Work、eli:Expression、eli:Manifestation？

eli:LegalResource、eli:LegalExpression 和 eli:Format 旨在描述立法或法规文献库中的文档。如果一份文档不是法律法令（或汇编立法），就不应将其类型标注为 eli:LegalResource。

ELI 还包含更通用的类：eli:Work、eli:Expression 和 eli:Manifestation，它们可用于描述不在立法文献库中的文档。典型情形是描述立法起草过程中编制的意见书或报告：它们不属于立法文献库。可以用 eli:Work 来标注它们的类型。

另见：

- 什么是"抽象法律资源"？

3.3.5 我应该使用 eli:Work、eli:Expression、eli:Manifestation 吗？

如果你是一家描述立法的官方公报，或一家描述法规的监管机构，不，你不应使用它们。如果你是一家描述立法起草过程中所产生文档的议会，是的，你应当使用它们。

3.3.6 如何将法律资源分组（物理上或逻辑上）？

法律资源可以用 eli:has_part 和 eli:is_part_of 进行物理/结构性归组，或用 eli:has_member 和 eli:is_member_of 进行逻辑/时间性归组。

当你需要声明一个法律资源被收录在某期官方公报中时，这是一种物理关系，因此应使用 eli:is_part_of。当你需要声明某一法令的汇编版本与基础法令"同属"同一个抽象法令时，这是一种时间/逻辑关系，因此应使用 eli:is_member_of。

24

===== [原文第 27 页] =====

ELI 对可断言的划分层级没有限制：eli:has_part / eli:is_part_of 或 eli:has_member / eli:is_member_of 可用于构建完整的法律资源层次结构。

另见：

- 什么应视为 LegalResource，什么应视为 LegalExpression？
- 什么是"抽象法律资源"？

3.3.7 什么是"抽象法律资源"？

人们常常希望把代表同一部法令在其"生命周期"不同阶段的多个法律资源归组到同一个"题头"之下。例如，基础法令及其全部汇编版本可以归组在一起；又如在普通法系中，一部法令的制定版与修订版可以归组在一起。

这种归组使用 eli:has_member 和 eli:is_member_of 属性完成。法律资源归组于其下的"题头"独立于立法的任一时间版本来代表该立法。当用户无法知道或不需要知道自己所指是该立法的哪个具体版本时，可以用它来指称该立法。

在这种情况下，这个"题头"法律资源通常被称为"抽象法律资源（Abstract Legal Resource）"。它不对应 ELI 本体中的某个特定类，而是用 eli:LegalResource 类来声明。

在其通用 FRBR 类中，ELI 确实包含了 eli:ComplexWork 类，用于描述这些可以以其他作品为成员的作品。在使用通用 FRBR 层级工作时应当使用它。

3.4 ELI 属性

3.4.1 ELI 中的必备属性有哪些？

只有少数 ELI 属性是真正必备的。必须至少断言：

- eli:LegalResource 上的 eli:type_document。
- eli:LegalExpression 的 eli:realizes 属性（以将其链接到一个 eli:LegalResource）。
- eli:LegalExpression 的 eli:title。
25

===== [原文第 28 页] =====

ELI 实施指南：技术方面

- eli:LegalExpression 的 eli:language。
- eli:Format 的 eli:format。
- eli:Format 的 eli:embodies（以将其链接到一个 eli:LegalExpression）。

各成员国可以为自己的用途定义更严格的 ELI 本体（只要它仍是现行本体的一个子集）。

3.4.2 ELI 本体中的重要属性有哪些？

尽管严格说来 ELI 本体中只有少数属性是必备的，但有些描述性元数据对于达到良好的互操作性水平十分重要：

- eli:transposes：链接到某法令或某条所转化（transpose）的某指令的 ELI。这是实现互操作性和链接欧洲各国法律的关键。
- eli:is_about：标示立法的主题，最好用 Eurovoc 欧洲词汇表（Eurovoc Thesaurus）（脚注 8）表示；
- eli:date_document 和 eli:date_publication：分别标示立法通过或签署的日期，以及官方版本公布的日期。
- eli:type_subdivision：在描述细分单元时标示细分单元的类型。

更多信息请参阅 ELI 本体的完整文档。

另见：

- ELI 中与一部法令相关的不同日期有哪些？
- 如何从本国立法链接到欧盟立法？
- 我想用 eli:transposes、eli_ensures_implementation_of 或 eli:applies 链接到某部欧盟指令。我应指向该欧盟指令的 LegalResource，还是其某一语言特定的 LegalExpression？

（脚注 8：Eurovoc 词汇表：http://eurovoc.europa.eu）

26

===== [原文第 29 页] =====

3.4.3 使用 ELI 可以断言 LegalResource 或 LegalExpression 之间哪些类型的链接？

ELI 定义了若干属性来关联 LegalResource 或 LegalExpression。这些链接组织为下面的属性层次结构（为清晰起见未列出逆属性）：

- eli:applies
- eli:transposes
- eli:ensures_implementation_of
- eli:based_on
- eli:changes
- eli:amends
- eli:commences
- eli:repeals
- eli:corrects
- eli:cites
- eli:consolidates
- eli:is_another_publication_of
- eli:is_derivative_of
- eli:is_annex_of
- eli:related_to

注意，eli:changes 的语义涵盖"法律变更"的概念，因此用于描述文本中笔误更正的 eli:corrects 并不是 eli:changes 的子属性。

如果某一断言无法用上述属性精确表达，应使用通用链接 eli:related_to，若属于法律变更则使用 eli:changes，并联系 ELI 工作组描述你的用例。

更多细节请参阅 ELI 本体的完整文档。

另见：

- 如何描述文档的附件？

27

===== [原文第 30 页] =====

ELI 实施指南：技术方面

3.4.4 ELI 中与一部法令相关的不同日期有哪些？

ELI 引入了多种日期属性来描述法律资源的生命周期：

- eli:date_document：法令签署的日期，签署使其成为法律。
- eli:date_publication：法令在官方公报上正式公布的日期。
- eli:first_date_entry_in_force 和 eli:date_no_longer_in_force：法令分别生效和（整体）不再生效的日期。
- eli:date_applicability：法令开始适用的日期。

3.4.5 如何从本国立法链接到欧盟立法？

有 3 个属性用于将本国立法与欧盟立法衔接起来：

- eli:transposes：此链接仅用于在国家立法文献库中对欧盟指令的正式转化（transposition）。
- eli:ensures_implementation_of：涵盖指向欧盟条例和决定的链接，这类法令并未被严格"转化"，但国家立法文献库需要作出调整以避免冲突。
- eli:applies：eli:transposes 和 eli:ensures_implementation_of 具有法律含义，而此属性是非正式的，涵盖以下情形：
- 一部既有法律已经符合近期某项欧盟指令。
- 一个非欧盟成员国确保其立法与欧盟立法相容。

另见：

- 我想用 eli:transposes、eli_ensures_implementation_of 或 eli:applies 链接到某部欧盟指令。我应指向该欧盟指令的 LegalResource，还是其某一语言特定的 LegalExpression？

28

===== [原文第 31 页] =====

3.4.6 eli:LegalResource、eli:LegalExpression 和 eli:Format 三个层级共有的属性有哪些？

ELI 本体中有 2 个全局属性，可以断言在 eli:LegalResource、eli:LegalExpression 和 eli:Format 上：

- eli:id_local：指示某一现有系统中对应的标识符（例如某部法律的现有标识符，如法国的 NOR）。
- eli:uri_schema：指示用于构建法律资源、法律表达或格式之 URI 的 URI 模板；它使用 URI 模板语法表达，组件置于"{"和"}"之间，例如：http://exemple.eu/{typedoc}/{year}/{number}

3.4.7 为什么某些属性的定义域/值域定义为 (eli:LegalResource or eli:LegalExpression)？

以下属性既可以描述 eli:LegalResource，也可以描述 eli:LegalExpression（其中一些适用于 eli:Work 或 eli:Expression）：

- eli:number
- eli:relevant_for
- eli:jurisdiction
- eli:in_force
- eli:date_publication
- eli:first_date_entry_in_force、eli:date_no_longer_in_force 和 eli:in_force
- eli:date_applicability
- eli:description
- eli:version 和 eli:version_date
- 下列链接：
- eli:related_to
- eli:changes 和 eli:changed_by
- eli:basis_for
- eli:cites
- eli:consolidates 和 eli:consolidated_by
- eli:commences 和 eli:commenced_by
29

===== [原文第 32 页] =====

ELI 实施指南：技术方面

- eli:repeals 和 eli:repealed_by
- eli:corrects 和 eli:corrected_by
- eli:amends 和 eli:amended_by
- eli:transposes、eli:ensures_implementation_of 和 eli:applies
- eli:cited_by_case_law 和 eli:cited_by_case_law_reference
- eli:is_derivative_of 和 eli:has_derivative
- eli:is_annex_of 和 eli:has_annex

这是有意为之，因为这使 ELI 模型能够兼容关于"什么应视为法律资源、什么应视为法律表达"的不同视角。

例如，一个汇编版本可以被视为代表该法令的同一法律资源的新法律表达。在这种情况下，汇编版本将是 eli:LegalExpression 类的实例，并在其上断言 eli:consolidates 属性以链接到被汇编的修改法或更正件。但是，根据建模选择的不同，汇编版本也可以被视为一个独立的法律资源，与代表该法令的法律资源相区别。在这种情况下，汇编版本将是 eli:LegalResource 类的实例，eli:consolidates 属性将断言在这一层级。

3.4.8 为什么某些属性同时有对象属性和数据属性两个版本（如 eli:publisher 与 eli:publisher_agent）？

为了允许数据发布者在有 URI 值可用时使用 URI 值，否则使用字符串值，同时保持 ELI 本体是一个对 OWL 友好的本体。

下列属性对即属于这种情况：

| 数据属性 | 对象属性 |
|---|---|
| eli:publisher | eli:publisher_agent |
| eli:rightsholder | eli:rightsholder_agent |
| eli:published_in | eli:published_in_format |
| eli:responsibility_of | eli:responsibility_of_agent |

注意，eli:passed_by 没有数据属性等价物，因此必须使用 URI 值。这是有意为之。

30
===== [原文第 33 页] =====

另见：

- ELI 为什么使用自定义注释属性来映射 Dublin Core，而不用 rdfs:subPropertyOf？

3.4.9 ELI 为什么使用自定义注释属性来映射 Dublin Core，而不用 rdfs:subPropertyOf？

为了允许对象属性和数据属性映射到同一个 Dublin Core 元数据。

ELI 1.0 曾用 rdfs:subPropertyOf 映射到 Dublin Core。这有如下缺点：

- 由于 Dublin Core 没有以 OWL 文件形式提供，它无法从 ELI 本体中导入；因此所需的 Dublin Core 元数据不得不在 ELI 本体内部重新声明。
- 这样做会使 ELI 强制 Dublin Core 元数据要么是数据属性、要么是对象属性（因为在 OWL 中这两组属性是不相交的）。
- 推理器会自动生成大量推理结果，而这些结果未必在所有情形下都有用。

在 ELI 1.1 中，rdfs:subPropertyOf 形式的 Dublin Core 链接已被替换为自定义注释属性 eli:isSpecificPropertyOf。这样做：

- 属性对 eli:rightsholder / eli:rightsholder_agent 和 eli:publisher / eli:publisher_agent 可以映射到它们各自的 Dublin Core 对应项 dct:rightsholder 和 dct:publisher。
- Dublin Core 元数据无需在 ELI 本体内部重新声明，ELI 也不会强制把某个 Dublin Core 元数据解释为数据属性或对象属性；
- 推理器无法从 ELI 自动推断出 Dublin Core 元数据，但有此需要的应用程序可以用一条查询轻易完成；

3.5 ELI 受控词汇表

3.5.1 eli:in_force 的可能取值有哪些？

ELI 本体为 eli:in_force 属性定义了一组取值。这些取值是"in force（生效）"、"partially in force（部分生效）"和"not in force（不生效）"。它们定义为 SKOS 概念。下表为其汇总：

| URI | 标签 |
|---|---|
| eli:InForce-inForce | in force（生效） |
| eli:InForce-notInForce | not in force（不生效） |
| eli:InForce-partiallyInForce | partially in force（部分生效）（译注：提取稿此单元格串行，据本节正文恢复） |

31

===== [原文第 34 页] =====

ELI 实施指南：技术方面

注意，ELI 目前没有包含用于声明某部法令施行状态未知（如其取决于某个外部事件）的取值。在这种情况下，直接省略该元数据即可。

注意，当一部法令被另一部废止时，eli:in_force 的取值将随时间改变。

3.5.2 eli:legal_value 的可能取值有哪些？

ELI 本体为 eli:legal_value 属性定义了一组取值。该属性断言在 eli:Format 上，因为法律效力取决于文档的格式（经签署的 PDF 与同一立法的 HTML 版本不具有同等的法律效力）。可能取值为"unofficial（非官方）"、"official（官方）"、"authoritative（权威）"和"definitive（最终）"。它们定义为 SKOS 概念并按层次组织："definitive"的概念比"authoritative"更精确，而后者本身是"official"的一个特例。下表为其汇总：

| URI | 标签 | 定义 | skos:broader |
|---|---|---|---|
| eli:LegalValue-unofficial | unofficial（非官方） | 文档没有特别的或特殊的地位。 | 无 |
| eli:LegalValue-official | official（官方） | 文档由承担公开信息之公共任务的组织发布。（欧盟出版物局发布的某项欧盟指令的汇编版本。） | 无 |
| eli:LegalValue-authoritative | authoritative（权威） | 发布者赋予该文档的发布某种特殊地位。（英国议会法律的"女王印刷局（The Queens Printer）"版本。）这一地位为英国特有，在那里没有任何文本可被视为"definitive（最终）"。 | eli:LegalValue-official |
| eli:LegalValue-definitive | definitive（最终） | 文本确凿地表达法律内容的一类文档。（官方公报的数字签名版本。） | eli:LegalValue-authoritative |

32

===== [原文第 35 页] =====

3.5.3 eli:language 的可能取值有哪些？

eli:language 属性可以使用欧盟出版物局发布的语言权威表（脚注 9）中定义的取值。ELI 不定义语言标识符集。成员国无需为语言声明自己的标识符。

3.5.4 eli:relevant_for 与 eli:jurisdiction 的可能取值有哪些？

eli:relevant_for 和 eli:jurisdiction 属性可以使用欧盟出版物局发布的行政区划单元表（Administrative Territorial Unit table）（脚注 10）中定义的取值。成员国不必另行创建自己的取值列表。

3.5.5 eli:format 的可能取值有哪些？

ELI 本体为 eli:format 属性定义了一组取值。该属性断言在 eli:Format 上，用于从应用或用户视角（而非纯技术视角，后者由 eli:media_type 捕获）标示资源的格式。

ELI 为 eli:format 建议了下列取值集。成员国可以为自己的用途扩展该取值集。

（脚注 9：出版物局语言权威表：https://op.europa.eu/en/web/eu-vocabularies/at-dataset/-/resource/dataset/language）

（脚注 10：出版物局行政区划单元权威表：http://publications.europa.eu/mdr/authority/atu）

33

===== [原文第 36 页] =====

ELI 实施指南：技术方面

| URI | 描述 |
|---|---|
| iana:application/xml | |
| iana:application/akn+xml | |
| iana:text/html | |
| iana:application/xhtml+xml | |
| iana:text/plain | |
| iana:application/pdf | |
| iana:application/pdf;type=archival | ELI 引入该值来描述旨在长期归档的 PDF 文件。 |
| iana:application/pdf;type=generated | ELI 引入该值来描述从基础 XML 格式即时生成的 PDF 文件。 |
| iana:application/pdf;type=scanned | ELI 引入该值来描述纸质版本扫描副本形式的 PDF 文件。 |
| iana:application/pdf;type=signed | ELI 引入该值来描述经过电子签署的 PDF 文件。 |
| eli:print_format | ELI 引入该值来描述立法的印刷/纸质版本。 |

3.6 组合与扩展 ELI 本体

3.6.1 我在 ELI 中找不到需要的属性/类，但我知道它存在于其他某个本体中。我可以将它与 ELI 组合使用吗？

可以。如果你发布的数据不仅关于法律资源，还关于 ELI 模型范围之外的其他事物，你可以用自己的本体或知名现有本体来发布它们。

要描述立法草案，应使用 ELI-DL 本体。

一个典型的例子是：你想发布对通过或制定法律的主体（person，人或组织）的描述。ELI 没有为此提供类和属性，但你可以使用 FOAF（脚注 11）或 ORG（脚注 12）词汇表来发布它们，并与法律资源的描述并列。

组合 ELI 与另一本体的另一个典型用例，是使用其他词汇表（如 Dublin Core）的属性在法律资源、法律表达或格式上断言 ELI 未覆盖的附加信息。

（脚注 11：FOAF：http://xmlns.com/foaf/spec/）

（脚注 12：ORG：http://www.w3.org/TR/vocab-org/）

34

===== [原文第 37 页] =====

另见：

- 如何描述立法草案（法案、立法项目等）？

3.6.2 我在 ELI 中找不到需要的属性/类，在其他任何地方也找不到。我可以用自己的属性/类扩展 ELI 吗？

ELI 不是描述法律资源的"一刀切"模型。用你自己的、更精确的语义来细化它完全没问题（尽管这是一种高级用例）。

一个典型的例子是细化通用的 eli:related_to 层，创建你自己的法律资源间链接类型。做法是：首先创建你自己的 OWL 本体，并在其中导入 ELI 本体。然后就可以创建自己的属性并将其声明为 eli:related_to 的子属性。

这样既不会丢失数据的精确语义，ELI 兼容系统（如 ELI 校验器）也仍能把这些链接理解为 eli:related_to。

要描述立法草案，应使用 ELI-DL 本体。

另见：

- 什么是 ELI 校验器？
- 如何描述立法草案（法案、立法项目等）？

3.7 在我的环境中实施 ELI 本体

3.7.1 在 ELI 语境下我应识别什么？

为了实施 ELI，你至少应为落入 ELI 范围之内的立法给出标识符（只对部分立法实施 ELI 也是可以的）。这些立法实际上会被分解为 3 个标识符，对应 ELI 本体骨架的 3 个层级：

- 为对应文档智力内容的 LegalResource 给出一个标识符。
- 为文档的 LegalExpression（一个或多个）给出一个或多个标识符。
35

===== [原文第 38 页] =====

ELI 实施指南：技术方面

- 为文档每种表达的 Format（一个或多个）给出一个或多个标识符。

此外，你还可以选择识别"抽象"LegalResource；这类资源代表单项立法，但独立于其任何时间版本。因此这是一个抽象概念，不对应任何现实世界中的物理对象。

另外，在更高级的 ELI 部署中，你还可以识别文档的组成部分，如条和款。

另见：

- 如何将法律资源分组（物理上或逻辑上）？
- 什么是"抽象法律资源"？
- 在 ELI 中描述法律法令的细分单元（如节或条）的推荐方式是什么？
- 立法文献库的详细程度不统一。只对部分法令填写某些 ELI 字段、其他法令不填，可以吗？

3.7.2 什么应视为 LegalResource，什么应视为 LegalExpression？

视情况而定。这个问题主要出现在法律汇编（consolidation）上。"LegalResource"代表文档的智力内容，"LegalExpression"代表该智力内容以符号序列形式的实现。基于这些定义，你可以选择：

a) 认为某部法律的各汇编版本代表同一智力内容，只是符号序列不同。在这一视角下，各汇编版本是同一 LegalResource 的 LegalExpression。

b) 认为某部法律的各汇编版本各有不同的智力内容，将它们视为不同的 LegalResource；在这一视角下，你还可以进一步用 eli:has_member 和 eli:is_member_of 把这些 LegalResource 链接到一个独立于其时间版本、代表该文档的"抽象"LegalResource。

36

===== [原文第 39 页] =====

当立法体系是多语的时候，需要谨慎对待上面的方案 a），因为此时 LegalExpression 既被用来标识文档的各种译本，同时又将被用来标识文档的时间版本。

大多数（如果不是全部）ELI 利益相关方选择了方案 b）。

另见：

- 什么是"抽象法律资源"？
- 如何将法律资源分组（物理上或逻辑上）？

3.7.3 我的法律资源都是单语的。是否仍应使用 LegalResource 与 LegalExpression 之间的 FRBR 区分？

是的。即使是非官方的，你的某些法律也可能有其他语言的译本；其他人也可能提供你的法律的译本，从而为你的 LegalResource 创建新的 LegalExpression。区分法律资源层级与法律表达层级，对于将来创建指向正确概念的链接十分重要。

3.7.4 我想用 eli:transposes、eli_ensures_implementation_of 或 eli:applies 链接到某部欧盟指令。我应指向该欧盟指令的 LegalResource，还是其某一语言特定的 LegalExpression？

被转化的是指令本身，而不是其某一语言变体。因此，当使用 eli:transposes 或 eli:applies 断言某立法转化或实施某指令时，链接必须指向标识该指令 LegalResource 的 ELI，而不是指向标识其某一语言特定 LegalExpression 的 ELI。

3.7.5 ELI 本体定义了逆属性（eli:changes / eli:changed_by、eli:realizes / eli:is_realized_by 等）。我应当把信息两个方向都表达，还是只表达一个方向即可？

如果技术上容易做到，尽量把信息两个方向都表达：这会让数据使用者的工作轻松一些。但这不应成为绝对要求，如果由于任何原因你只能以一个方向表达该关系，这仍然是有效的。

37

===== [原文第 40 页] =====

ELI 实施指南：技术方面

3.7.6 在 ELI 中描述法律法令的细分单元（如节或条）的推荐方式是什么？

- 为需要标识的每个细分单元给出一个 ELI URI。
- 用 eli:LegalResourceSubdivision 类作为这些资源的类型。
- 用 eli:type_subdivision 属性标示细分单元的类型。为此，你还需要定义一个由可能的细分单元类型构成的受控词汇表。
- 可选地，用 eli:number 描述节或条的编号。
- 用 eli:is_part_of 把细分单元链接到整部法令的 URI 和/或其在文本中的父级细分单元。
- 由于 eli:LegalResourceSubdivision 是 eli:LegalResource 的子类，你可以使用任何其他 ELI 元数据来进一步细化对细分单元的描述（标示相关区域、该条的生效日期等）。

另见：

- 如何为细分单元（条与款）创建 ELI？

3.7.7 如何描述文档的附件？

如果你把附件视为主文档的一个细分单元，请参阅描述细分单元的相应小节。

如果你把附件视为一部独立的作品：

- 为附件给出一个 ELI URI。
- 用 eli:LegalResource 类作为该资源的类型，若它不属于立法文献库则用 eli:Work。
- 用 eli:is_annex_of 属性把附件关联到主文档的 URI。
- 用 eli:number 描述附件的编号。

3.7.8 如何描述立法草案（法案、立法项目等）？

要描述立法草案，应使用 ELI-DL（脚注 13），它是 ELI 本体的一个扩展。

（脚注 13：ELI-DL：https://joinup.ec.europa.eu/collection/eli-european-legislation-identifier/）

38
===== [原文第 41 页] =====

3.7.9 立法文献库的详细程度不统一。只对部分法令填写某些 ELI 字段、其他法令不填，可以吗？

可以，只要在你的 ELI 实施范围文档中明确说明即可。这种情况典型地出现在主题标引（eli:is_about）上——往往只对较新的立法进行。

（脚注 13 的 URL 续：solution/eli-ontology-draft-legislation-eli-dl/release/final1）

3.8 为 ELI 属性定义自己的受控取值

3.8.1 我需要定义哪些取值列表？

根据 ELI 本体，成员国需要为下列属性的取值提供自己的标识符：

- eli:type_document：立法体系中可能的文档类型的标识符；
- eli:type_subdivision：立法体系中可能的细分单元类型的标识符（如果你选择描述细分单元）。
- eli:passed_by：通过或制定法律的主体和组织（通常是各部）的标识符；

3.8.2 如何定义自己的取值列表？

你可以用 SKOS 定义你的取值列表。每个取值都应有一个 URI 标识符和一个标签。此外，每个取值还可以有其他语言的翻译、同义词，或与其他取值按层次组织。

入手这些列表最简单的方法，是为每个需要定义的列表创建一个只有两列的 Excel 电子表格：URI 和标签。此外，附录中的研讨会报告给出了 SKOS 文件模板，可用作创建取值列表的起点。

ELI 标注工具也可以帮助你创建并发布这些受控列表。

另见：

- 什么是 SKOS？ELI 为何基于它？
- 什么是 ELI 标注工具？

39

===== [原文第 42 页] =====

ELI 实施指南：技术方面

4. ELI 发布

4.1 使用 RDFa 传播我的元数据

4.1.1 发布 ELI 元数据的推荐方式有哪些？

ELI 建议在法律发布门户现有的 HTML 页面中，使用 RDFa 或 JSON-LD 语法发布 ELI 兼容的元数据。

另见：

- RDFa 与 JSON-LD 之间有什么区别？

4.1.2 在哪里可以进一步了解 RDFa？

开始一般性地学习 RDFa 的推荐读物是 W3C 发布的 RDFa 入门（RDFa primer）（脚注 14）。

当对某一 RDFa 标记的结果有疑问时，可参阅 RDFa 核心规范（脚注 15）。

rdfa.info 门户（脚注 16）也是一个很好的入口，它列出了可接收 RDFa 输入并将其转换为其他 RDF 格式的工具和蒸馏器（distiller），以及 RDFa 标记的校验器。

另见：

- 在哪里可以搜索语义网方面的通用工具与技术？

4.1.3 我需要 RDFa Lite 还是 RDFa Core？

RDFa 有两种形态："RDFa Lite"和"RDFa Core"。RDFa Lite 是 RDFa Core 的一个小而简单的子集，只使用 5 个属性，覆盖简单的数据结构化用例。然而，标记 ELI 元数据很可能超出 RDFa Lite 的能力范围，并需要 RDFa Core 的某些特性。

（脚注 14：RDFa Primer：http://www.w3.org/TR/xhtml-rdfa-primer/）

（脚注 15：RDFa Core 规范：http://www.w3.org/TR/rdfa-core/）

（脚注 16：RDFa info 门户：http://rdfa.info/）

40

===== [原文第 43 页] =====

4.1.4 有没有在 HTML 页面中以 RDFa 形式添加 ELI 元数据的简单示例？

我们在本文档的附录中提供了同一页面的 2 个版本，展示了在立法网页中添加 ELI 元数据标记的 2 种方式。

3. 第一个版本把所有 RDFa 标记加在 <body> 标签之后，页面内容保持不变。
4. 第二个版本尽量在页面中信息实际显示的位置进行标记，从而避免重复。

4.1.5 如何测试我的 RDFa 标记是否正确？

最简单的办法是使用 W3C 的 RDFa 校验器（脚注 17），它会校验标记是否正确并生成校验报告。

你也可以使用"蒸馏器"服务（脚注 18）把你的 RDFa 标记转换为一组 RDF 三元组，并查看内容是否符合 ELI 本体。

这些工具能以通用的方式校验 RDF 语法的一致性，但无法依据 ELI 本体校验标记的实际内容。为此，你应当使用 ELI 校验器服务。

另见：

- 可以用哪些工具可视化页面中编码的 RDF 三元组图？
- 解析 RDFa 元数据可以使用哪个 RDFa 编程库？
- 在哪里可以搜索语义网方面的通用工具与技术？

4.1.6 我的 HTML 页面结构复杂，难以方便地进行 RDFa 标注。有哪些可行的变通方案？

你可以：

1. 把所有 RDFa 标记加在页面的 <head> 部分中，不影响 HTML 页面结构（见所提供示例中该页面的第一个版本）。这一方案要求在发布过程中你能访问构建该 RDFa 部分所需的全部元数据信息；

（脚注 17：W3C RDFa 校验器：http://www.w3.org/2012/pyRdfa/Validator.html）

（脚注 18：W3C RDFa 蒸馏器服务：http://www.w3.org/2012/pyRdfa/）

41

===== [原文第 44 页] =====

ELI 实施指南：技术方面

2. 使用 JSON-LD 来暴露你的元数据；

另见：

- 有没有在 HTML 页面中以 RDFa 形式添加 ELI 元数据的简单示例？
- RDFa 与 JSON-LD 之间有什么区别？

4.1.7 文本本身的内容是否应加 RDFa 标记？

通常不需要。页面中只有元数据部分对传递 ELI 元数据有意义。立法文本本身不需要加标记。

4.1.8 解析 RDFa 元数据可以使用哪个 RDFa 编程库？

rdfa.info 门户列出了一些可用的库。

- 在 Java 中，可以使用 RDF4J（脚注 19）；
- 在 PHP 中，可以使用 EasyRDF（脚注 20）；
- 在 C 中，可看 librdfa（脚注 21）；
- 在 Python 中，可看 PyRDFa（脚注 22），它是 W3C RDFa 校验器所使用的库。

4.1.9 我的页面是 JavaScript 动态生成的（包括 ELI 元数据）。这有问题吗？

简短回答：没有。详细回答：对 Google 等主流网络搜索引擎而言这肯定不是问题；而对其他可能解析 ELI 元数据的客户端来说，这要求它们使用"无头浏览器（headless browser）"来读取由 JavaScript 生成后的页面 DOM，而不是 HTTP 请求最初收到的那个。

（脚注 19：RDF4J：http://rdf4j.org）

（脚注 20：EasyRDF：http://www.easyrdf.org/）

（脚注 21：Librdfa：https://github.com/rdfa/librdfa/）

（脚注 22：PyRDFa：http://www.w3.org/2012/pyRdfa/Overview.html#distribution）

42

===== [原文第 45 页] =====

4.2 使用 JSON-LD 传播我的元数据

4.2.1 RDFa 与 JSON-LD 之间有什么区别？

用 RDFa（RDF in [XML] Attributes，[XML] 属性中的 RDF）可以在 HTML 格式标记之中加入语义标记。这一方案：

- 如果信息已呈现在页面中，则避免了重复该信息（在页头或单独文件中）。
- 把元数据与被注释的内容片段存放在一起。
- 对现有发布系统影响很小，因为只需更新 HTML 生成模板即可实现，无需修改整个发布工作流。

用 JSON-LD 可以在需要注释的网页顶部添加一个元数据头。这一方案：

- 如果信息已在页面中，则会产生重复。
- 把元数据与被注释的内容片段分离。
- 生成一个可读且易于管理的元数据头。

4.2.2 在哪里可以进一步了解 JSON-LD？

开始一般性地学习 JSON-LD 的推荐读物是 W3C 发布的 JSON-LD 入门（JSON-LD primer）（脚注 23）。

当对某一 JSON-LD 结构的解释有疑问时，可参阅 JSON-LD 核心规范（脚注 24）。

JSON-LD 门户（脚注 25）也是一个很好的入口，其中包含一个用于测试解析 JSON-LD 数据结构的"演练场（playground）"。

schema.org（脚注 26）也包含大量 JSON-LD 示例。

4.2.3 用什么工具可以校验我的 RDFa 或 JSON-LD 中的 ELI 元数据是否正确？

使用 ELI 校验器。它同时支持 RDFa 和 JSON-LD。见下文相应小节。

另见：

- 什么是 ELI 校验器？

（脚注 23：JSON-LD Primer：https://json-ld.org/primer/latest/）

（脚注 24：JSON-LD 规范：https://www.w3.org/TR/json-ld/）

（脚注 25：JSON-LD 门户：https://json-ld.org/）

（脚注 26：Schema.org：http://schema.org）

43

===== [原文第 46 页] =====

ELI 实施指南：技术方面

4.3 传播流程

4.3.1 我的发布流程依赖 XML；能把 ELI 元数据嵌入 XML 文档内吗？

可以。ELI/XML 模式正是为此提供的。见下文相应小节。基本做法是：把 ELI 的 XSD 模式导入你自己的 XML 结构，并把相应的 ELI 元数据加入你的 XML。随后可用所提供的 XSLT 样式表，从 ELI XML 元数据生成 ELI RDFa 标记或 RDF/XML 文件。

另见：

- 什么是 ELI/XML？

4.3.2 我们的立法文件没有关联的结构化元数据，能手工创建 ELI 著录吗？

可以。ELI 标注工具就是为手工创建 ELI 元数据著录而提供的。该工具生成基本的 HTML 著录页面，并在其中嵌入正确的 ELI RDFa 元数据。见下文相应小节。

另见：

- 什么是 ELI 标注工具？

4.3.3 ELI 是 RDF。以 RDF 发布 ELI 元数据需要 RDF 数据库（三元组库）吗？

不需要。在网页中加入 RDFa 标记或 JSON-LD 头来编码结构化元数据，并不要求在发布流程中使用 RDF 数据库；这只是修改页面生成模板以加入新标记的问题。

传播 RDF 数据还有其他方式，例如提供可供下载的 RDF 文件，或使用 SPARQL 查询语言提供数据访问，这些方式可能需要使用 RDF 数据库。

要判断 RDF 数据库能否为你的发布系统带来价值，需要对内容发布与数据传播场景进行详细分析。

44
