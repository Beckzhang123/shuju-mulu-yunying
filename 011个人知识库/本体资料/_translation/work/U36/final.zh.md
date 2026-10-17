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
