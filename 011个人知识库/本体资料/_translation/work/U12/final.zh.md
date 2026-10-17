# RDF 1.1 Primer（中文全译）

> 原文：Rdf 1.1 Primer (W3C).pdf ｜ 来源：W3C ｜ 原文页数：20 页

**RDF 1.1 Primer**

**W3C 工作组备忘录（W3C Working Group Note），2014 年 6 月 24 日**

- 本版本：http://www.w3.org/TR/2014/NOTE-rdf11-primer-20140624/
- 最新发布版本：http://www.w3.org/TR/rdf11-primer/
- 上一版本：http://www.w3.org/TR/2014/NOTE-rdf11-primer-20140225/
- 最新推荐标准：http://www.w3.org/TR/rdf-primer
- 编辑：Guus Schreiber，阿姆斯特丹自由大学（VU University Amsterdam）；Yves Raimond，BBC
- 前任编辑：Frank Manola；Eric Miller；Brian McBride

请查阅**勘误表**（errata），以了解发布以来报告的错误或问题。

本文档还提供以下非规范性格式的版本：日文翻译。

版权所有 © 2003-2014 W3C®（MIT、ERCIM、Keio、Beihang），保留所有权利。W3C 的责任、商标及文档使用规则适用。

## 摘要

本入门教程旨在为读者提供有效使用 RDF 所需的基础知识。它介绍 RDF 的基本概念，并展示使用 RDF 的具体示例。第 3-5 节可用作对 RDF 关键要素的极简介绍。RDF 1.1 与 RDF 1.0（2004 年版本）之间的变更已汇总于另一份文档《What's New in RDF 1.1》[RDF11-NEW]。

## 关于本文档的状态

（本节描述本文档发布之时的状态。其他文档可能取代本文档。W3C 当前出版物清单及本技术报告的最新修订版可在 W3C 技术报告索引 http://www.w3.org/TR/ 中查到。）

本文档是 RDF 1.1 文档套件的一部分。它是一份关于 RDF 关键概念的说明性备忘录。关于 RDF 1.1 的规范性规格，请读者参阅《RDF 1.1 Concepts and Abstract Syntax》[RDF11-CONCEPTS] 文档。本文档相对 2014 年 2 月版本包含若干处小的编辑性修正。

本文档由 RDF 工作组（RDF Working Group）以工作组备忘录形式发布。若您希望就本文档提出意见，请发送至 public-rdf-comments@w3.org（可订阅、可查存档）。欢迎一切意见。

以工作组备忘录的形式发布并不意味着 W3C 会员的认可。本文档是一份草案，可能随时被其他文档更新、替换或废止。除作为进行中的工作外，不宜以其他方式引用本文档。

本文档由一个依据 2004 年 2 月 5 日 W3C 专利政策（W3C Patent Policy）运作的工作组产出。W3C 维护着与该工作组交付物相关的任何专利披露的公开清单；该页面还包含披露专利的说明。凡实际知悉某项专利并认为其包含必要权利要求（Essential Claim(s)）者，必须依照 W3C 专利政策第 6 节披露该信息。

## 目录

- 1. 引言
- 2. 为什么使用 RDF？
- 3. RDF 数据模型
  - 3.1 三元组
  - 3.2 IRI
  - 3.3 字面量
  - 3.4 空白节点
  - 3.5 多图
- 4. RDF 词汇表
- 5. 书写 RDF 图
  - 5.1 RDF 语言的 Turtle 家族
    - 5.1.1 N-Triples
    - 5.1.2 Turtle
    - 5.1.3 TriG
    - 5.1.4 N-Quads
  - 5.2 JSON-LD
  - 5.3 RDFa
  - 5.4 RDF/XML
- 6. RDF 图的语义
- 7. RDF 数据
- 8. 更多信息
- A. 致谢
- B. 自上一版本发布以来的变更
- C. 参考文献
  - C.1 说明性参考文献

## 1. 引言

资源描述框架（Resource Description Framework，RDF）是一个用于表达关于资源的信息的框架。资源可以是任何东西，包括文档、人、物理对象和抽象概念。

RDF 面向的是这样一些场景：Web 上的信息需要由应用程序来处理，而不仅仅是展示给人看。RDF 为表达这类信息提供了一个通用框架，使其可以在应用程序之间交换而不损失含义。正因为是通用框架，应用程序设计者可以利用现成的通用 RDF 解析器与处理工具。在不同应用程序之间交换信息的能力意味着，这些信息除了供最初为其创建的那些应用程序使用之外，还可以提供给其他应用程序使用。

尤其是，RDF 可用于在 Web 上发布并互连数据。例如，检索 `http://www.example.org/bob#me` 可以获得关于 Bob 的数据，其中包括他认识 Alice 这一事实，Alice 由她的 IRI 标识（IRI 即"国际资源标识符"（International Resource Identifier）；详见 3.2 节）。随后检索 Alice 的 IRI 又可以获得关于她的更多数据，包括指向其朋友、兴趣等的数据集链接。人或自动化流程即可循着这类链接，聚合关于上述种种事物的数据。RDF 的这类用途通常被称为关联数据（Linked Data）[LINKED-DATA]。

本文档是非规范性的，并未完整阐述 RDF 1.1。RDF 的规范性规格见于以下文档：

- 一份描述 RDF 底层基本概念及抽象语法的文档（《RDF Concepts and Abstract Syntax》）[RDF11-CONCEPTS]
- 一份描述 RDF 形式模型论语义的文档（《RDF Semantics》）[RDF11-MT]
- RDF 序列化格式的规格：
  - Turtle [TURTLE] 与 TriG [TRIG]
  - JSON-LD [JSON-LD]（基于 JSON）
  - RDFa [RDFA-PRIMER]（用于 HTML 嵌入）
  - N-Triples [N-TRIPLES] 与 N-Quads [N-QUADS]（基于行的交换格式）
  - RDF/XML [RDF11-XML]（2004 年的原始语法，为 RDF 1.1 作了更新）
- 一份描述 RDF Schema [RDF11-SCHEMA] 的文档，它为 RDF 数据提供了一个数据建模词汇表。

## 2. 为什么使用 RDF？

下面举例说明 RDF 的各种不同用途，它们分别面向不同的实践社区。

- 使用流行的 schema.org 词汇表等为 Web 页面添加机器可读的信息，使这些页面能够在搜索引擎中以增强的格式展示，或被第三方应用程序自动处理。
- 通过将数据集与第三方数据集相链接来丰富它。例如，一个关于绘画的数据集可以通过把这些绘画与 Wikidata 中相应艺术家链接起来而得到丰富，从而使人们得以访问关于这些艺术家及相关资源的大量信息。
- 互连 API 数据源（feed），确保客户端能够轻松发现如何访问更多信息。
- 使用当前以关联数据（Linked Data）[LINKED-DATA] 形式发布的数据集，例如围绕特定主题构建数据聚合。
- 通过跨多个 Web 站点互连对人员的 RDF 描述，构建分布式社交网络。
- 为数据库之间的数据交换提供一种符合标准的方式。
- 互连一个组织内部的多个数据集，使得可以使用 SPARQL [SPARQL11-OVERVIEW] 执行跨数据集查询。

## 3. RDF 数据模型

### 3.1 三元组

RDF 使我们能够作出关于资源的陈述。这些陈述的格式很简单。一条陈述总是具有如下结构：

```
      <subject> <predicate> <object>
```

一条 RDF 陈述表达两个资源之间的关系。**主语**（subject）与**宾语**（object）代表被关联的两个资源；**谓语**（predicate）表示它们之间关系的性质。这种关系以定向的方式（从主语指向宾语）表述，在 RDF 中称为**属性**（property）。由于 RDF 陈述由三个要素组成，它们被称为**三元组**（triple）。

下面是 RDF 三元组的一些示例（以伪代码形式非正式表达）：

示例 1：三元组示例（非正式）

```
<Bob> <is a> <person>.
<Bob> <is a friend of> <Alice>.
<Bob> <is born on> <the 4th of July 1990>. 
<Bob> <is interested in> <the Mona Lisa>.
<the Mona Lisa> <was created by> <Leonardo da Vinci>.
<the video 'La Joconde à Washington'> <is about> <the Mona Lisa>
```

同一资源常常被多条三元组引用。在上面的示例中，Bob 是四条三元组的主语，而蒙娜丽莎既是一条三元组的主语，又是两条三元组的宾语。同一资源既可以处于一条三元组的主语位置，又可以处于另一条三元组的宾语位置，这种能力使得在三元组之间发现关联成为可能，而这是 RDF 威力的重要组成部分。

我们可以把三元组可视化为一张连通的**图**（graph）。图由节点（node）和弧（arc）组成。三元组的主语和宾语构成图中的节点；谓语构成弧。图 1 展示了由上述示例三元组得到的图。

[图：示例三元组的非正式图，图见原文档]

图 1　示例三元组的非正式图

一旦得到了这样一张图，你就可以使用 SPARQL [SPARQL11-OVERVIEW] 进行查询，例如查询对列奥纳多·达·芬奇的画作感兴趣的人。

本节以"抽象语法"（abstract syntax）的形式来描述 RDF 数据模型，即一种独立于特定具体语法（用于表示存储在文本文件中的三元组的语法）的数据模型。从抽象语法的视角看，不同的具体语法可能恰好产生同一张图。RDF 图的语义 [RDF11-MT] 正是基于这种抽象语法来定义的。RDF 的具体语法将在第 5 节中介绍。

在接下来的三个小节中，我们讨论出现在三元组中的三类 RDF 数据：IRI、字面量（literal）和空白节点（blank node）。

### 3.2 IRI

缩写 IRI 是"International Resource Identifier"（国际资源标识符）的简称。IRI 标识一个资源。人们用作 Web 地址的 URL（统一资源定位符，Uniform Resource Locator）是 IRI 的一种形式。其他形式的 IRI 为资源提供标识符，但并不蕴含资源的位置或访问方式。IRI 的概念是 URI（统一资源标识符，Uniform Resource Identifier）的泛化，允许在 IRI 字符串中使用非 ASCII 字符。IRI 由 RFC 3987 [RFC3987] 规定。

IRI 可以出现在三元组的**全部三个位置**。

如前所述，IRI 用于标识诸如文档、人、物理对象和抽象概念之类的资源。例如，DBpedia 中列奥纳多·达·芬奇的 IRI 是：

http://dbpedia.org/resource/Leonardo_da_Vinci

Europeana 中一段关于蒙娜丽莎、题为 'La Joconde à Washington' 的 INA 视频的 IRI 是：

http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619

IRI 是全局性的标识符，因此其他人可以复用这一 IRI 来标识同一事物。例如，下面的 IRI 被许多人用作 RDF 属性，用来陈述人与人之间的相识关系：

http://xmlns.com/foaf/0.1/knows

RDF 对 IRI 代表什么不作预设。不过，特定的词汇表或约定可以赋予 IRI 含义。例如，DBpedia 使用形如 `http://dbpedia.org/resource/Name` 的 IRI 来表示相应维基百科（Wikipedia）条目所描述的事物。

### 3.3 字面量

字面量（literal）是非 IRI 的基本值。字面量的例子包括字符串（如 "La Joconde"）、日期（如 "the 4th of July, 1990"）和数字（如 "3.14159"）。字面量与一个数据类型（datatype）相关联，使这类值能够被正确地解析和解释。字符串字面量还可以选择性地关联一个语言标签（language tag）。例如，"Léonard de Vinci" 可以关联 "fr" 语言标签，而"李奥纳多·达·文西"可以关联 "zh" 语言标签。

字面量只能出现在三元组的**宾语位置**。

RDF Concepts 文档给出了一个（未穷尽的）数据类型清单，其中包括许多由 XML Schema 定义的数据类型，例如 string、boolean、integer、decimal 和 date。

### 3.4 空白节点

IRI 与字面量共同构成了书写 RDF 陈述的基本材料。此外，有时若能不费周折地谈论资源而无须使用全局标识符，会很方便。例如，我们可能想陈述：蒙娜丽莎这幅画的背景中有一棵身份未确认的树，我们只知道它是一棵柏树。像这幅画中的柏树这样没有全局标识符的资源，在 RDF 中可以用空白节点（blank node）来表示。空白节点就像代数中的简单变量；它们代表某个事物，但不说出其取值是什么。

空白节点可以出现在三元组的**主语位置和宾语位置**。它们可以用来表示资源而无须用 IRI 显式地命名。

[图：非正式空白节点示例，图见原文档]

图 2　非正式空白节点示例：蒙娜丽莎的背景描绘了一个属于柏树类的未命名资源。

### 3.5 多图

RDF 提供了一种机制，可以把 RDF 陈述分组到多张图中，并将这样的图与一个 IRI 相关联。多图（multiple graph）是 RDF 数据模型的一项较新的扩展。在实践中，RDF 工具开发者和数据管理者需要一种机制来谈论一个三元组集合的子集。多图最早是在 RDF 查询语言 SPARQL 中引入的。因此，RDF 数据模型被扩展，加入了与 SPARQL 紧密对齐的多图概念。

一份 RDF 文档中的多张图构成一个 RDF 数据集（RDF dataset）。一个 RDF 数据集可以包含多张命名图（named graph）和至多一张未命名的（"默认"）图（default graph）。

例如，示例 1 中的陈述可以分组为两张命名图。第一张图可以由某个社交网络站点提供，并由 `http://example.org/bob` 标识：

示例 2：示例数据集中的第一张图

```
<Bob> <is a> <person>.
<Bob> <is a friend of> <Alice>.
<Bob> <is born on> <the 4th of July 1990>.
<Bob> <is interested in> <the Mona Lisa>.
```

与图相关联的 IRI 称为图名（graph name）。

第二张图可以由 Wikidata 提供，并由 `https://www.wikidata.org/wiki/Special:EntityData/Q12418` 标识：

示例 3：示例数据集中的第二张图

```
<Leonardo da Vinci> <is the creator of> <the Mona Lisa>.
<The video 'La Joconde à Washington'> <is about> <the Mona Lisa>
```

下面是一个未命名图的示例。它包含两条以图名 `<http://example.org/bob>` 为主语的三元组。这些三元组把发布者与许可证信息与该图 IRI 相关联：

示例 4：示例数据集中的未命名图

```
<http://example.org/bob> <is published by> <http://example.org>.
<http://example.org/bob> <has license> <http://creativecommons.org/licenses/by/3.0/>.
```

在这个示例数据集中，我们假定图名表示相应图中所含 RDF 数据的来源，也就是说，通过检索 `<http://example.org/bob>`，我们就能访问该图中的那四条三元组。

注意

RDF 没有提供标准方式来把这一语义假定（即图名表示 RDF 数据的来源）传达给该数据集的其他读者。这些读者需要依赖带外知识（例如既定的社区惯例）来按预期的方式解释该数据集。数据集可能具有的语义在一份单独的备忘录 [RDF11-DATASETS] 中描述。

[图：示例数据集的非正式图，图见原文档]

图 3　示例数据集的非正式图

图 3 描绘了该示例数据集。5.1.3 节给出了该数据集的一种具体语法示例。
## 4. RDF 词汇表

RDF 数据模型提供了一种作出关于资源的陈述的方式。如前所述，该数据模型对资源 IRI 代表什么不作任何假定。在实践中，RDF 通常与为这些资源提供语义信息的词汇表（vocabulary）或其他约定结合使用。

为支持词汇表的定义，RDF 提供了 RDF Schema 语言 [RDF11-SCHEMA]。该语言允许人们定义 RDF 数据的语义特征。例如，可以陈述：IRI `http://www.example.org/friendOf` 可以用作一个属性，并且 `http://www.example.org/friendOf` 三元组的主语和宾语必须是 `http://www.example.org/Person` 类的资源。

RDF Schema 利用**类**（class）的概念来指定可用于对资源进行分类的范畴。实例与其类之间的关系通过 **type** 属性来陈述。借助 RDF Schema，可以创建类与子类的层次结构，以及属性与子属性的层次结构。可以通过**定义域**（domain）与**值域**（range）限制，对特定三元组的主语和宾语施加类型限制。上文给出了定义域限制的一个例子："friendOf" 三元组的主语应是 "Person" 类。

RDF Schema 提供的主要建模构造汇总于下表：

表 1：RDF Schema 构造

| 构造 | 语法形式 | 说明 |
| --- | --- | --- |
| Class（是一个类） | **C** `rdf:type rdfs:Class` | **C**（一个资源）是一个 RDF 类 |
| Property（是一个类） | **P** `rdf:type rdf:Property` | **P**（一个资源）是一个 RDF 属性 |
| type（是一个属性） | **I** `rdf:type` **C** | **I**（一个资源）是 **C**（一个类）的实例 |
| subClassOf（是一个属性） | **C1** `rdfs:subClassOf` **C2** | **C1**（一个类）是 **C2**（一个类）的子类 |
| subPropertyOf（是一个属性） | **P1** `rdfs:subPropertyOf` **P2** | **P1**（一个属性）是 **P2**（一个属性）的子属性 |
| domain（是一个属性） | **P** `rdfs:domain` **C** | **P**（一个属性）的定义域是 **C**（一个类） |
| range（是一个属性） | **P** `rdfs:range` **C** | **P**（一个属性）的值域是 **C**（一个类） |

注意

语法形式（第二列）采用的是前缀表示法，第 5 节将对这种表示法作更详细的讨论。这些构造带有两个不同的前缀（`rdf:` 和 `rdfs:`），这是一件多少令人烦恼的历史遗留问题，为保持向后兼容而予以保留。

借助 RDF Schema，可以为 RDF 数据构建一个模型。一个简单的非正式示例：

示例 5：RDF Schema 三元组（非正式）

```
<Person> <type> <Class>
<is a friend of> <type> <Property>
<is a friend of> <domain> <Person>
<is a friend of> <range> <Person>
<is a good friend of> <subPropertyOf> <is a friend of>
```

请注意，虽然 `<is a friend of>` 是一个通常充当三元组谓语的属性（如示例 1 中那样），但这样的属性本身也是资源，可以被三元组描述，也可以在其他资源的描述中充当值。在本例中，`<is a friend of>` 是若干三元组的主语——这些三元组为它指派类型、定义域和值域；它同时还是一条三元组的宾语——该三元组描述了关于 `<is a good friend of>` 属性的某些信息。

全球最早得到广泛使用的 RDF 词汇表之一是用于描述社交网络的"朋友的朋友"（Friend of a Friend，FOAF）词汇表。RDF 词汇表的其他例子有：

**都柏林核心（Dublin Core）**　都柏林核心元数据倡议（Dublin Core Metadata Initiative）维护着一个用于描述广泛资源的元数据元素集。该词汇表提供了诸如 "creator"（创建者）、"publisher"（发布者）和 "title"（题名）之类的属性。

**schema.org**　schema.org 是由一组主要搜索服务提供商开发的词汇表。其理念是：网站管理员可以使用这些术语来标记 Web 页面，从而使搜索引擎能够理解这些页面的内容。

**SKOS**　SKOS 是一个用于在 Web 上发布分类体系（例如术语集和叙词表）的词汇表。SKOS 自 2009 年起成为 W3C 推荐标准，在图书馆界得到广泛使用。美国国会图书馆（Library of Congress）已将其主题标目以 SKOS 词汇表形式发布。

词汇表的价值来自复用：词汇表 IRI 被他人复用得越多，使用这些 IRI 就变得越有价值（即所谓的网络效应）。这意味着，你应当优先复用别人的 IRI，而不是自己另造一个新的。

关于 RDF Schema 构造语义的形式规格，请读者参阅 RDF Semantics 文档 [RDF11-MT]。希望对 RDF 数据进行更全面语义建模的用户可以考虑使用 OWL [OWL2-OVERVIEW]。OWL 本身是一个 RDF 词汇表，因此可以与 RDF Schema 结合使用。

## 5. 书写 RDF 图

存在多种不同的序列化格式可用于书写 RDF 图。不过，以不同方式书写同一张图会得到完全相同的三元组，因此它们在逻辑上等价。

本节通过带注释的示例简要介绍以下格式：

1. RDF 语言的 Turtle 家族（N-Triples、Turtle、TriG 和 N-Quads）；
2. JSON-LD（基于 JSON 的 RDF 语法）；
3. RDFa（用于 HTML 与 XML 嵌入）；
4. RDF/XML（RDF 的 XML 语法）。

注意

阅读提示：5.1 节（Turtle 等）讨论了序列化 RDF 的全部基本概念。我们建议，仅当你对 RDF 的某种特定用法感兴趣时，再阅读 JSON-LD、RDFa 和 RDF/XML 各节。

### 5.1 RDF 语言的 Turtle 家族

在本小节中，我们介绍四种彼此密切相关的 RDF 语言。我们从 N-Triples 讲起，因为它为书写 RDF 三元组提供了基本语法。Turtle 语法在基本语法之上引入了多种形式的语法糖（syntactic sugar），以改善可读性。随后我们讨论 TriG 与 N-Quads，它们分别是 Turtle 与 N-Triples 面向多图编码的扩展。这四种语言合起来被称为"RDF 语言的 Turtle 家族"。

#### 5.1.1 N-Triples

N-Triples [N-TRIPLES] 提供了一种简单的、基于行的纯文本方式来序列化 RDF 图。图 1 中的非正式图可以用 N-Triples 表示成如下形式：

示例 6：N-Triples

```
01    <http://example.org/bob#me> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://xmlns.com/foaf/0.1/Person> .
02    <http://example.org/bob#me> <http://xmlns.com/foaf/0.1/knows> <http://example.org/alice#me> .
03    <http://example.org/bob#me> <http://schema.org/birthDate> "1990-07-04"^^<http://www.w3.org/2001/XMLSchema#date> .
04    <http://example.org/bob#me> <http://xmlns.com/foaf/0.1/topic_interest> <http://www.wikidata.org/entity/Q12418> .
05    <http://www.wikidata.org/entity/Q12418> <http://purl.org/dc/terms/title> "Mona Lisa" .
06    <http://www.wikidata.org/entity/Q12418> <http://purl.org/dc/terms/creator> <http://dbpedia.org/resource/Leonardo_da_Vinci> .
07    <http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619> <http://purl.org/dc/terms/subject> <http://www.wikidata.org/entity/Q12418> .
```

每一行表示一条三元组。完整的 IRI 放在尖括号（`<>`）内。行末的句点标志着三元组的结束。在第 3 行我们看到一个字面量的例子，本例中是一个日期。数据类型通过 `^^` 分隔符附加到字面量之后。日期的表示遵循 XML Schema 数据类型 date 的约定。

由于字符串字面量极为常见，N-Triples 允许用户在书写字符串字面量时省略数据类型。因此，第 5 行的 `"Mona Lisa"` 等价于 `"Mona Lisa"^^xsd:string`。对于带语言标签的字符串，标签直接出现在字符串之后，用 `@` 符号分隔，例如 `"La Joconde"@fr`（蒙娜丽莎的法语名称）。

注意

由于技术原因，带语言标签的字符串的数据类型不是 `xsd:string`，而是 `rdf:langString`。带语言标签的字符串的数据类型从不会被显式指定。

下图展示了该示例所得到的三元组：

[图：由 N-Triples 示例得到的 RDF 图，图见原文档]

图 4　由 N-Triples 示例得到的 RDF 图

注意，N-Triples 示例中的七行对应于上图中的七条弧。

N-Triples 常用于交换大量 RDF，以及用面向行的文本处理工具处理大型 RDF 图。

#### 5.1.2 Turtle

Turtle [TURTLE] 是 **N-Triples 的扩展**。除基本的 N-Triples 语法外，Turtle 还引入了若干语法捷径，例如对命名空间前缀、列表以及带数据类型的字面量简写的支持。Turtle 在易于书写、易于解析和可读性之间提供了折中。图 4 所示的图可以用 Turtle 表示成如下形式：

示例 7：Turtle

```
01    BASE   <http://example.org/>
02    PREFIX foaf: <http://xmlns.com/foaf/0.1/>
03    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
04    PREFIX schema: <http://schema.org/>
05    PREFIX dcterms: <http://purl.org/dc/terms/>
06    PREFIX wd: <http://www.wikidata.org/entity/>
07 
08    <bob#me>
09        a foaf:Person ;
10        foaf:knows <alice#me> ;
11        schema:birthDate "1990-07-04"^^xsd:date ;
12        foaf:topic_interest wd:Q12418 .
13   
14    wd:Q12418
15        dcterms:title "Mona Lisa" ;
16        dcterms:creator <http://dbpedia.org/resource/Leonardo_da_Vinci> .
17  
18    <http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619>
19        dcterms:subject wd:Q12418 .
```

本 Turtle 示例与 N-Triples 示例在逻辑上等价。第 1-6 行包含若干指令，为书写 IRI 提供了简写手段。相对 IRI（如第 8 行的 `bob#me`）相对于一个基 IRI（base IRI）来解析，本例中的基 IRI 在第 1 行指定。第 2-6 行定义了 IRI 前缀（如 `foaf:`），可用其构成前缀名（如 `foaf:Person`）来代替完整的 IRI。相应的 IRI 通过把前缀替换为其对应的 IRI 来构造（在本例中，`foaf:Person` 代表 `<http://xmlns.com/foaf/0.1/Person>`）。

第 8-12 行展示了 Turtle 如何为共享同一主语的一组三元组提供简写。第 9-12 行指定了以 `<http://example.org/bob#me>` 为主语的三元组的谓语-宾语部分。第 9-11 行末尾的分号指示：紧随其后的谓语-宾语对属于一条新三元组，该三元组使用数据中最近出现的主语——本例中即 `bob#me`。

第 9 行给出了一种特殊语法糖的例子。这条三元组按非正式的读法是"Bob（是）一个 Person"。谓语 `a` 是属性 `rdf:type` 的简写，后者建模实例关系（见表 1）。引入 `a` 这一简写是为了契合人们对 `rdf:type` 的直觉。

#### 空白节点的表示

下面以前文的柏树为例，展示书写空白节点的两种语法变体。

示例 8：空白节点

```
PREFIX lio: <http://purl.org/net/lio#> 

<http://dbpedia.org/resource/Mona_Lisa> lio:shows _:x .
_:x a <http://dbpedia.org/resource/Cypress> .
```

词项 `_:x` 是一个空白节点。它表示蒙娜丽莎画作中所描绘的一个未命名资源；该未命名资源是 `Cypress` 类的一个实例。上例为图 2 中的非正式图提供了具体语法。

Turtle 还有一种书写空白节点的替代表示法，无须使用 `_:x` 之类的语法：

示例 9：空白节点（替代表示法）

```
@prefix foaf: <http://xmlns.com/foaf/0.1/> .

# Some resource (blank node) is interested in some other resource
# entitled "Mona Lisa" and created by Leonardo da Vinci.

[] foaf:topic_interest [
          dcterms:title "Mona Lisa" ;
          dcterms:creator <http://dbpedia.org/resource/Leonardo_da_Vinci> ] .
```

方括号在此表示一个空白节点。方括号之内的谓语-宾语对被解释为以该空白节点为主语的三元组。以 '#' 开头的行表示注释。

关于 Turtle 语法的更多细节，请查阅 Turtle 规范 [TURTLE]。

#### 5.1.3 TriG

Turtle 的语法只支持指定单张图，而没有为图"命名"的手段。TriG [TRIG] 是 **Turtle 的扩展**，能够以 RDF 数据集的形式指定多张图。

注意

在 RDF 1.1 中，任何合法的 Turtle 文档都是合法的 TriG 文档。可以把它看作同一种语言。Turtle 与 TriG 这两个名称的存在只是出于历史原因。

前述示例的多图版本可以用 TriG 指定成如下形式：

示例 10：TriG

```
01    BASE   <http://example.org/> 
02    PREFIX foaf: <http://xmlns.com/foaf/0.1/> 
03    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#> 
04    PREFIX schema: <http://schema.org/> 
05    PREFIX dcterms: <http://purl.org/dc/terms/> 
06    PREFIX wd: <http://www.wikidata.org/entity/> 
07    
08    GRAPH <http://example.org/bob>
09      {
10        <bob#me>
11            a foaf:Person ;
12            foaf:knows <alice#me> ;
13            schema:birthDate "1990-07-04"^^xsd:date ;
14            foaf:topic_interest wd:Q12418 .
15      }
16  
17    GRAPH <https://www.wikidata.org/wiki/Special:EntityData/Q12418>
18      {
19        wd:Q12418
20            dcterms:title "Mona Lisa" ;
21            dcterms:creator <http://dbpedia.org/resource/Leonardo_da_Vinci> .
22    
23        <http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619>
24           dcterms:subject wd:Q12418 .
25      }
26  
27    <http://example.org/bob>
28        dcterms:publisher <http://example.org> ;
29        dcterms:rights <http://creativecommons.org/licenses/by/3.0/> .
```

这个 RDF 数据集包含两张命名图。第 8 行和第 17 行列出了这两张图的名称。命名图中的三元组放在成对的花括号之间（第 9 与 15 行、第 18 与 25 行）。你也可以选择在图名之前加上关键字 `GRAPH`。这样做可以改善可读性，但引入它主要是为了与 SPARQL Update [SPARQL11-UPDATE] 对齐。

三元组的语法以及顶部的指令语法遵循 Turtle 语法。

第 27-29 行指定的两条三元组不属于任何命名图。二者共同构成本 RDF 数据集的未命名（"默认"）图。

下图展示了该示例所得到的三元组。

[图：由 TriG 示例得到的三元组，图见原文档]

图 5　由 TriG 示例得到的三元组

#### 5.1.4 N-Quads

N-Quads [N-QUADS] 是对 N-Triples 的一个简单扩展，用于交换 RDF 数据集。N-Quads 允许在一行中添加第四个元素，用来捕获该行所描述三元组的图 IRI。下面是上节 TriG 示例的 N-Quads 版本：

示例 11：N-Quads

```
01    <http://example.org/bob#me> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://xmlns.com/foaf/0.1/Person> <http://example.org/bob> .
02    <http://example.org/bob#me> <http://xmlns.com/foaf/0.1/knows> <http://example.org/alice#me> <http://example.org/bob> .
03    <http://example.org/bob#me> <http://schema.org/birthDate> "1990-07-04"^^<http://www.w3.org/2001/XMLSchema#date> <http://example.org/bob> .
04    <http://example.org/bob#me> <http://xmlns.com/foaf/0.1/topic_interest> <http://www.wikidata.org/entity/Q12418> <http://example.org/bob> .
05    <http://www.wikidata.org/entity/Q12418> <http://purl.org/dc/terms/title> "Mona Lisa" <https://www.wikidata.org/wiki/Special:EntityData/Q12418> .
06    <http://www.wikidata.org/entity/Q12418> <http://purl.org/dc/terms/creator> <http://dbpedia.org/resource/Leonardo_da_Vinci> <https://www.wikidata.org/wiki/Special:EntityData/Q12418> .
07    <http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619> <http://purl.org/dc/terms/subject> <http://www.wikidata.org/entity/Q12418> <https://www.wikidata.org/wiki/Special:EntityData/Q12418> .
08    <http://example.org/bob> <http://purl.org/dc/terms/publisher> <http://example.org> .
09    <http://example.org/bob> <http://purl.org/dc/terms/rights> <http://creativecommons.org/licenses/by/3.0/> .
```

N-Quads 示例中的九行对应于图 5 中的九条弧。第 1-7 行表示四元组（quad），其中第一个元素构成图 IRI。四元组中位于图 IRI 之后的部分，按照 N-Triples 的语法约定指定该陈述的主语、谓语和宾语。第 8、9 行表示未命名（默认）图中的陈述，它们没有第四个元素，因而构成普通三元组。

与 N-Triples 一样，N-Quads 通常用于交换大型 RDF 数据集，以及用面向行的文本处理工具处理 RDF。
### 5.2 JSON-LD

JSON-LD [JSON-LD] 为 RDF 图与 RDF 数据集提供了一种 JSON 语法。JSON-LD 只需极小的改动即可将 JSON 文档转换为 RDF。JSON-LD 为 JSON 对象提供了通用标识符——一种使一个 JSON 文档能够引用 Web 上别处另一个 JSON 文档所描述对象的机制——并提供了数据类型与语言处理能力。JSON-LD 还提供了一种方式，可通过使用 @graph 关键字来序列化 RDF 数据集。

下面的 JSON-LD 示例编码了图 4 中的图：

示例 12：JSON-LD

```
01    {
02      "@context": "example-context.json",
03      "@id": "http://example.org/bob#me",
04      "@type": "Person",
05      "birthdate": "1990-07-04",
06      "knows": "http://example.org/alice#me",
07      "interest": {
08        "@id": "http://www.wikidata.org/entity/Q12418",
09        "title": "Mona Lisa",
10        "subject_of": "http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619",
11        "creator": "http://dbpedia.org/resource/Leonardo_da_Vinci"
12      }
13    }
```

第 2 行的 `@context` 键指向一个 JSON 文档，该文档描述了本文档如何映射到 RDF 图（见下文）。每个 JSON 对象对应于一个 RDF 资源。在本例中，被描述的主要资源是 `http://example.org/bob#me`，如第 3 行通过 `@id` 关键字所指定的。`@id` 关键字用作 JSON-LD 文档中的键时，指向一个 IRI，该 IRI 标识与当前 JSON 对象相对应的资源。我们在第 4 行描述了这个资源的类型，第 5 行描述其出生日期，第 6 行描述其一位朋友。第 7 至 12 行描述其兴趣之一——蒙娜丽莎这幅画。

为了描述这幅画，我们在第 7 行创建一个新的 JSON 对象，并在第 8 行将其与 Wikidata 中的蒙娜丽莎 IRI 相关联。随后在第 9 至 11 行描述该画的各种属性。

本例所使用的 JSON-LD context 给出如下。

示例 13：JSON-LD context 规范

```
01    {
02      "@context": {
03        "foaf": "http://xmlns.com/foaf/0.1/", 
04        "Person": "foaf:Person",
05        "interest": "foaf:topic_interest",
06        "knows": {
07          "@id": "foaf:knows",
08          "@type": "@id"
09        },
10        "birthdate": {
11          "@id": "http://schema.org/birthDate",
12          "@type": "http://www.w3.org/2001/XMLSchema#date"
13        },
14        "dcterms": "http://purl.org/dc/terms/",
15        "title": "dcterms:title",
16        "creator": {
17          "@id": "dcterms:creator",
18          "@type": "@id"
19        },
20        "subject_of": {
21          "@reverse": "dcterms:subject",
22          "@type": "@id"
23        }
24      }
25    }
```

该 context 描述了 JSON-LD 文档如何映射到 RDF 图。第 4 至 9 行指定了如何将 `Person`、`interest` 和 `knows` 映射到第 3 行定义的 FOAF 命名空间中的类型与属性。我们还在第 8 行通过 `@type` 与 `@id` 关键字指定了 `knows` 键的值将被解释为一个 IRI。

第 10 至 12 行将 `birthdate` 映射到一个 schema.org 属性 IRI，并指定其值可映射为 `xsd:date` 数据类型。

第 14 至 23 行描述了如何将 `title`、`creator` 和 `subject_of` 映射到都柏林核心（Dublin Core）属性 IRI。第 21 行的 `@reverse` 关键字用于指定：每当在使用该 context 的 JSON-LD 文档中遇到 `"subject_of": "x"`，就应将其映射为一条 RDF 三元组，其主语是 `x` 这一 IRI，其属性是 `dcterms:subject`，其宾语是与父 JSON 对象相对应的资源。

### 5.3 RDFa

RDFa [RDFA-PRIMER] 是一种可将 RDF 数据嵌入 HTML 与 XML 文档的 RDF 语法。例如，这使得搜索引擎能够在抓取 Web 时聚合这些数据，并利用它们来丰富搜索结果（参见 schema.org 与 Rich Snippets 等）。

下面的 HTML 示例编码了图 4 所描绘的 RDF 图：

示例 14：RDFa

```
01  <body prefix="foaf: http://xmlns.com/foaf/0.1/
02                   schema: http://schema.org/
03                   dcterms: http://purl.org/dc/terms/">
04    <div resource="http://example.org/bob#me" typeof="foaf:Person">
05      <p>
06        Bob knows <a property="foaf:knows" href="http://example.org/alice#me">Alice</a>
07        and was born on the <time property="schema:birthDate" datatype="xsd:date">1990-07-04</time>.
08      </p>
09      <p>
10        Bob is interested in <span property="foaf:topic_interest"
11        resource="http://www.wikidata.org/entity/Q12418">the Mona Lisa</span>.
12      </p>
13    </div>
14    <div resource="http://www.wikidata.org/entity/Q12418">
15      <p>
16        The <span property="dcterms:title">Mona Lisa</span> was painted by
17        <a property="dcterms:creator" href="http://dbpedia.org/resource/Leonardo_da_Vinci">Leonardo da Vinci</a>
18        and is the subject of the video
19        <a href="http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619">'La Joconde à Washington'</a>.
20      </p>
21    </div>
22    <div resource="http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619">
23        <link property="dcterms:subject" href="http://www.wikidata.org/entity/Q12418"/>
24    </div>
25  </body>
```

上面的示例使用了四个特殊的 RDFa 属性，用于在 HTML 中指定 RDF 三元组：`resource`、`property`、`typeof` 和 `prefix`。

第 1 行的 `prefix` 属性以与 Turtle 前缀类似的方式指定 IRI 简写。严格来说，这几个特定前缀本可以省去，因为 RDFa 维护着一份预定义前缀清单，其中已包含本例使用的这些前缀。

第 4 行和第 14 行的 `div` 元素带有 `resource` 属性，指定了在这个 HTML 元素内部可以围绕哪个 IRI 作出 RDF 陈述。第 4 行 `typeof` 属性的含义类似于 Turtle 中的 `(is) a` 简写：主语 `http://example.org/bob#me` 是 `foaf:Person` 类的一个实例（`rdf:type`）。

第 6 行出现了一个 `property` 属性；该属性的值（`foaf:knows`）被解释为一个 RDF 属性 IRI；`href` 属性的值（`http://example.org/alice#me`）在此被解释为三元组的宾语。于是，由第 6 行产生的 RDF 陈述是：

```
<http://example.org/bob#me> <http://xmlns.com/foaf/0.1/knows> <http://example.org/alice#me> .
```

第 7 行我们看到一条以字面量值为宾语的三元组。这里 `property` 属性指定在 HTML 的 `time` 元素上。HTML 要求 time 元素的内容必须是某个有效的时间值。借助 `time` 元素内建的 HTML 语义，RDFa 无须显式的数据类型声明即可将该值解释为 `xsd:date`。

第 10-11 行我们看到 `resource` 属性同样被用来指定三元组的宾语。当宾语是一个 IRI 且该 IRI 本身并不出现在 HTML 内容中（例如作为 `href` 属性的值）时，就使用这种方式。第 16 行包含字面量的第二个例子（"Mona Lisa"），此处该字面量定义为 `span` 元素的内容。如果 RDFa 无法推断字面量的数据类型，它将假定该数据类型为 `xsd:string`。

并非总能把 RDF 陈述定义为文档 HTML 内容的一部分。在这种情况下，可以使用不渲染内容的 HTML 构造来指定三元组。第 22-23 行给出了一个例子：第 23 行的 HTML `link` 元素在此用于指定 Europeana 视频（第 22 行）的主题是什么。

本例中对 RDFa 的使用仅限于 RDFa Lite [RDFA-LITE]。关于 RDFa 的更多信息，请查阅 RDFa Primer [RDFA-PRIMER]。

### 5.4 RDF/XML

RDF/XML [RDF-SYNTAX-GRAMMAR] 为 RDF 图提供了一种 XML 语法。当 RDF 于 20 世纪 90 年代后期最初开发时，这是它唯一的语法，至今仍有人把这种语法直接称为"RDF"。2001 年，一种称为 "N3" 的 Turtle 前身被提出，此后这里列出的其他语言逐渐被采纳并标准化。

下面的 RDF/XML 示例编码了图 4 所描绘的 RDF 图：

示例 15：RDF/XML

```
01    <?xml version="1.0" encoding="utf-8"?>
02    <rdf:RDF
03             xmlns:dcterms="http://purl.org/dc/terms/"
04             xmlns:foaf="http://xmlns.com/foaf/0.1/"
05             xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
06             xmlns:schema="http://schema.org/">
07       <rdf:Description rdf:about="http://example.org/bob#me">
08          <rdf:type rdf:resource="http://xmlns.com/foaf/0.1/Person"/>
09          <schema:birthDate rdf:datatype="http://www.w3.org/2001/XMLSchema#date">1990-07-04</schema:birthDate>
10          <foaf:knows rdf:resource="http://example.org/alice#me"/>
11          <foaf:topic_interest rdf:resource="http://www.wikidata.org/entity/Q12418"/>
12       </rdf:Description>
13       <rdf:Description rdf:about="http://www.wikidata.org/entity/Q12418">
14          <dcterms:title>Mona Lisa</dcterms:title>
15          <dcterms:creator rdf:resource="http://dbpedia.org/resource/Leonardo_da_Vinci"/>
16       </rdf:Description>
17       <rdf:Description rdf:about="http://data.europeana.eu/item/04802/243FA8618938F4117025F17A8B813C5F9AA4D619">
18          <dcterms:subject rdf:resource="http://www.wikidata.org/entity/Q12418"/>
19       </rdf:Description>
20    </rdf:RDF>
```

在 RDF/XML 中，RDF 三元组指定在 XML 元素 `rdf:RDF`（第 2 行和第 20 行）之内。`rdf:RDF` 起始标签的属性（第 3-6 行）为书写 XML 元素名与属性名提供了简写。XML 元素 `rdf:Description`（`http://www.w3.org/1999/02/22-rdf-syntax-ns#Description` 的简写）用于定义一组三元组，这些三元组以 `about` 属性所指定的 IRI 为主语。第一个描述块（第 7-12 行）有四个子元素。子元素的名称是一个表示 RDF 属性的 IRI，例如 `rdf:type`（第 8 行）。这里每个子元素表示一条三元组。当三元组的宾语也是一个 IRI 时，该属性子元素没有内容，宾语 IRI 通过 `rdf:resource` 属性指定（第 8、10-11、15 和 18 行）。例如，第 10 行对应三元组：

```
<http://example.org/bob#me> <http://xmlns.com/foaf/0.1/knows> <http://example.org/alice#me> .
```

当三元组的宾语是字面量时，字面量的值作为属性元素的内容填入（第 9 和 14 行）。数据类型指定为属性元素的一个属性（第 9 行）。如果省去数据类型（第 14 行）且不存在语言标签，则该字面量被视为具有数据类型 `xsd:string`。

本示例展示的是基线语法；关于该语法的更深入论述，请查阅 RDF/XML 文档 [RDF11-XML]。属性值中包含完整的 IRI 这一点可能显得奇怪，尽管其中部分命名空间前缀已经定义。这是因为这些前缀只能用于 XML 元素名和属性名。

## 6. RDF 图的语义

使用 RDF 的一项总体目标，是能够自动合并来自多个来源的有用信息，形成一个仍然连贯且有用的更大集合。作为这种合并的起点，所有信息都以同一种简单风格传达，即上文所述的主语-谓语-宾语三元组。然而，要保持信息连贯，我们需要的不仅仅是标准语法，还需要就这些三元组的语义达成一致。

读到这里，读者很可能已经对 RDF 的语义有了直观的把握：

1. 用于命名主语、谓语和宾语的 IRI 在作用域上是"全局"的，每次使用都命名同一事物。
2. 每条三元组为"真"，当且仅当主语与宾语之间确实存在谓语所表达的关系。
3. 一张 RDF 图为"真"，当且仅当图中所有三元组都为"真"。

这些概念以及其他概念，在 RDF Semantics 文档 [RDF11-MT] 中以数学的精确性作了规定。

RDF 具有这些声明式语义的好处之一，是系统可以进行逻辑推理。也就是说，给定一组系统接受为真的输入三元组，在某些情况下，系统可以推出其他一些三元组在逻辑上也必定为真。我们说第一组三元组**蕴涵**（entail）那些额外的三元组。这类称为"推理器"（reasoner）的系统有时还能推出给定的输入三元组彼此矛盾。

鉴于 RDF 的灵活性——人们想使用新概念时即可创建新词汇表——人们可能希望进行许多不同类型的推理。当某一特定类型的推理看起来在许多不同应用中都有用时，可以把它记录为一种蕴涵机制（entailment regime）。RDF Semantics 规定了若干种蕴涵机制。关于其他一些蕴涵机制及其与 SPARQL 配合使用的技术性描述，参见 [SPARQL11-ENTAILMENT]。注意，有些蕴涵机制相当容易实现，推理可以快速完成；而另一些则需要复杂的技术才能高效实现。

作为蕴涵的一个示例，考虑以下两条陈述：

```
    ex:bob foaf:knows ex:alice .
    foaf:knows rdfs:domain foaf:Person .
```

RDF Semantics 文档告诉我们，从这张图可以合法地推导出以下三元组：

```
    ex:bob rdf:type foaf:Person .
```

上面的推导是 RDF Schema 蕴涵 [RDF11-MT] 的一个例子。

RDF 的语义还告诉我们，三元组：

```
   ex:bob ex:age "forty"^^xsd:integer .
```

会导致逻辑不一致，因为该字面量不遵守为 XML Schema 数据类型 integer 定义的限制。

注意，RDF 工具未必能识别所有数据类型。工具至少必须支持字符串字面量与带语言标签字面量的数据类型。

与许多其他数据建模语言不同，RDF Schema 允许相当大的建模自由度。例如，同一实体既可以作为类使用，也可以作为属性使用。此外，"类"的世界与"实例"的世界之间也没有严格的分离。因此，RDF 语义认为下面的图是有效的：

```
   ex:Jumbo rdf:type ex:Elephant .
   ex:Elephant rdf:type ex:Species .
```

于是，"大象"（elephant）既可以是一个类（以 Jumbo 为样例实例），也可以是一个实例（即"动物物种"这个类的实例）。

本节的示例只是想让读者对 RDF Semantics 能带来些什么有一些感受。完整描述请查阅 [RDF11-MT]。

## 7. RDF 数据

RDF 允许你把来自任意来源的三元组合并成一张图，并作为合法 RDF 加以处理。大量 RDF 数据以关联数据（Linked Data）[LINKED-DATA] 形式可用。人们正在使用 RDF 在 Web 上发布并互连数据集，其中许多数据集通过 SPARQL [SPARQL11-OVERVIEW] 提供查询功能。上述示例中用过此类数据集的例子包括：

- Wikidata，一个自由、协作、多语言的数据库，由维基媒体基金会（Wikimedia Foundation）运营。
- DBpedia，发布从维基百科信息框（infobox）中抽取的数据。
- WordNet，一个英语词汇数据库，将词条按同义词分组，并带有多种语义互联关系。其他语言也存在类似的数据库。
- Europeana，发布来自大量欧洲机构的文化对象数据。
- VIAF，发布来自若干国家图书馆及其他机构的人物、著作和地理场所数据。

以关联数据形式可用的数据集清单在 datahub.io 上维护。

许多词汇表术语已广泛流行于记录 RDF 数据源之间的链接。一个例子是 OWL 词汇表提供的 `sameAs` 属性。该属性可用来指出两个 IRI 实际上指向同一资源。这很有用，因为不同发布者可能使用不同的标识符来表示同一事物。例如，VIAF（见上文）也有一个表示列奥纳多·达·芬奇的 IRI。借助 `owl:sameAs`，我们可以把这一信息记录下来：

示例 16：数据集之间的链接

```
<http://dbpedia.org/resource/Leonardo_da_Vinci>
    owl:sameAs <http://viaf.org/viaf/24604287/> .
```

此类链接可被 RDF 数据处理软件加以利用，例如对指向同一资源的各 IRI 的 RDF 数据进行合并或比较。

## 8. 更多信息

关于 RDF 的简要介绍到此结束。请查阅参考文献以获取更详细的信息。你可能还想看一看 W3C 的关联数据（Linked Data）页面。

## A. 致谢

Antoine Isaac 提供了许多示例，包括各种不同的语法形式。Pierre-Antoine Champin 提供了其中一个 JSON-LD 示例。Andrew Wood 设计了插图。Sandro Hawke 撰写了 RDF 语义一节的第一部分。

我们感谢（按字母顺序）Gareth Adams、Thomas Baker、Dan Brickley、Pierre-Antoine Champin、Bob DuCharme、Sandro Hawke、Patrick Hayes、Ivan Herman、Kingsley Idehen、Antoine Isaac、Markus Lanthaler 和 David Wood 提出的意见。

本文档的引言包含若干来自 2004 年版 Primer [RDF-PRIMER] 的句子。除此之外，RDF 1.1 Primer 是一份全新的文档。

## B. 自上一版本发布以来的变更

- 修正了小的编辑问题（包括三处已列出的勘误）。
- 增加了指向日文翻译的链接。

## C. 参考文献

### C.1 说明性参考文献

[JSON-LD] Manu Sporny, Gregg Kellogg, Markus Lanthaler, Editors. JSON-LD 1.0. 16 January 2014. W3C Recommendation. URL: http://www.w3.org/TR/json-ld/

[LINKED-DATA] Tim Berners-Lee. Linked Data. Personal View, imperfect but published. URL: http://www.w3.org/DesignIssues/LinkedData.html

[N-QUADS] Gavin Carothers. RDF 1.1 N-Quads. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-n-quads-20140225/. The latest edition is available at http://www.w3.org/TR/n-quads/

[N-TRIPLES] Gavin Carothers, Andy Seabourne. RDF 1.1 N-Triples. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-n-triples-20140225/. The latest edition is available at http://www.w3.org/TR/n-triples/

[OWL2-OVERVIEW] W3C OWL Working Group. OWL 2 Web Ontology Language Document Overview (Second Edition). 11 December 2012. W3C Recommendation. URL: http://www.w3.org/TR/owl2-overview/

[RDF-PRIMER] Frank Manola; Eric Miller. RDF Primer. 10 February 2004. W3C Recommendation. URL: http://www.w3.org/TR/rdf-primer/

[RDF-SYNTAX-GRAMMAR] Fabien Gandon; Guus Schreiber. RDF 1.1 XML Syntax. 25 February 2014. W3C Recommendation. URL: http://www.w3.org/TR/rdf-syntax-grammar/

[RDF11-CONCEPTS] Richard Cyganiak, David Wood, Markus Lanthaler. RDF 1.1 Concepts and Abstract Syntax. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-rdf11-concepts-20140225/. The latest edition is available at http://www.w3.org/TR/rdf11-concepts/

[RDF11-DATASETS] Antoine Zimmermann. RDF 1.1: On Semantics of RDF Datasets. W3C Working Group Note, 25 February 2014. The latest version is available at http://www.w3.org/TR/rdf11-datasets/.

[RDF11-MT] Patrick J. Hayes, Peter F. Patel-Schneider. RDF 1.1 Semantics. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-rdf11-mt-20140225/. The latest edition is available at http://www.w3.org/TR/rdf11-mt/

[RDF11-NEW] David Wood. What's New in RDF 1.1. W3C Working Group Note, 25 February 2014. The latest version is available at http://www.w3.org/TR/rdf11-new/.

[RDF11-SCHEMA] Dan Brickley, R. V. Guha. RDF Schema 1.1. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-rdf-schema-20140225/. The latest published version is available at http://www.w3.org/TR/rdf-schema/.

[RDF11-XML] Fabien Gandon, Guus Schreiber. RDF 1.1 XML Syntax. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-rdf-syntax-grammar-20140225/. The latest published version is available at http://www.w3.org/TR/rdf-syntax-grammar/.

[RDFA-LITE] Manu Sporny. RDFa Lite 1.1. 7 June 2012. W3C Recommendation. URL: http://www.w3.org/TR/rdfa-lite/

[RDFA-PRIMER] Ivan Herman; Ben Adida; Manu Sporny; Mark Birbeck. RDFa 1.1 Primer - Second Edition. 22 August 2013. W3C Note. URL: http://www.w3.org/TR/rdfa-primer/

[RFC3987] M. Dürst; M. Suignard. Internationalized Resource Identifiers (IRIs). January 2005. RFC. URL: http://www.ietf.org/rfc/rfc3987.txt

[SPARQL11-ENTAILMENT] Birte Glimm; Chimezie Ogbuji. SPARQL 1.1 Entailment Regimes. 21 March 2013. W3C Recommendation. URL: http://www.w3.org/TR/sparql11-entailment/

[SPARQL11-OVERVIEW] The W3C SPARQL Working Group. SPARQL 1.1 Overview. 21 March 2013. W3C Recommendation. URL: http://www.w3.org/TR/sparql11-overview/

[SPARQL11-UPDATE] Paula Gearon; Alexandre Passant; Axel Polleres. SPARQL 1.1 Update. 21 March 2013. W3C Recommendation. URL: http://www.w3.org/TR/sparql11-update/

[TRIG] Gavin Carothers, Andy Seaborne. TriG: RDF Dataset Language. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-trig-20140225/. The latest edition is available at http://www.w3.org/TR/trig/

[TURTLE] Eric Prud'hommeaux, Gavin Carothers. RDF 1.1 Turtle: Terse RDF Triple Language. W3C Recommendation, 25 February 2014. URL: http://www.w3.org/TR/2014/REC-turtle-20140225/. The latest edition is available at http://www.w3.org/TR/turtle/

（全文完 · 20 页）
