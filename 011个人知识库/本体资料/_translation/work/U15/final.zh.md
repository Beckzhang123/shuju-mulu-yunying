# PROV-O：W3C 溯源本体（中文全译）

> 原文：Prov-O The PROV Ontology (W3C).pdf ｜ 来源：W3C ｜ 原文页数：99 页

W3C 推荐标准（W3C Recommendation）2013 年 4 月 30 日

本版本：  
http://www.w3.org/TR/2013/REC-prov-o-20130430/

最新发布版本：  
http://www.w3.org/TR/prov-o/

实现报告：  
http://www.w3.org/TR/2013/NOTE-prov-implementations-20130430/

上一版本：  
http://www.w3.org/TR/2013/PR-prov-o-20130312/

编辑：  
Timothy Lebo，伦斯勒理工学院（Rensselaer Polytechnic Institute），美国

Satya Sahoo，凯斯西储大学（Case Western Reserve University），美国

Deborah McGuinness，伦斯勒理工学院（Rensselaer Polytechnic Institute），美国

贡献者：  
（按字母顺序排列）

Khalid Belhajjame，曼彻斯特大学（University of Manchester），英国

James Cheney，爱丁堡大学（University of Edinburgh），英国

David Corsar，阿伯丁大学（University of Aberdeen），英国

Daniel Garijo，马德里理工大学（Universidad Politécnica de Madrid）本体工程组（Ontology Engineering Group），西班牙

Stian Soiland-Reyes，曼彻斯特大学（University of Manchester），英国

Stephan Zednik，伦斯勒理工学院（Rensselaer Polytechnic Institute），美国

Jun Zhao，牛津大学（University of Oxford），英国

请查阅本文档的勘误表（errata），其中可能包含若干规范性更正。

本规范的英文版本是唯一的规范性版本。也可能存在非规范性的翻译版本。

版权所有 © 2011-2013 W3C（MIT、ERCIM、Keio、Beihang），保留所有权利。W3C 的责任、商标及文档使用规则适用。

## 摘要

PROV 本体（PROV-O）使用 OWL2 Web 本体语言（OWL2）表达 PROV 数据模型（PROV Data Model）[PROV-DM]。它提供了一组类、属性和限制，可用于表示并交换在不同系统、不同情境下产生的溯源（provenance）信息。它还可以被特化（specialized）以创建新的类和属性，从而为不同应用和领域建模溯源信息。《PROV 文档概览》（PROV Document Overview）描述了 PROV 的整体状况，应在阅读其他 PROV 文档之前先行阅读。

所有 PROV-O 术语的命名空间是 http://www.w3.org/ns/prov#。

PROV 本体的 OWL 编码可在此处获取：http://www.w3.org/ns/prov-o。

## 本文档的状态

本节描述本文档发布时的状态。其他文档可能取代本文档。W3C 当前出版物列表及本技术报告的最新修订版可在 W3C 技术报告索引（http://www.w3.org/TR/）中查阅，网址为 http://www.w3.org/TR/。

#### PROV 系列文档

本文档是 PROV 系列文档（PROV family of documents）的一部分。该系列文档定义了在诸如 Web 这样的异构环境中实现溯源信息互操作交换这一愿景所必需的各个方面。这些文档列举如下。阅读这些文档的指南请参阅 [PROV-OVERVIEW]。

-   PROV-OVERVIEW（工作组备忘录 Note），PROV 系列文档的概览 [PROV-OVERVIEW]；
-   PROV-PRIMER（Note），PROV 数据模型的入门教程 [PROV-PRIMER]；
-   PROV-O（推荐标准 Recommendation），PROV 本体，一个将 PROV 数据模型映射到 RDF 的 OWL2 本体（即本文档）；
-   PROV-DM（Recommendation），面向溯源的 PROV 数据模型 [PROV-DM]；
-   PROV-N（Recommendation），面向人工阅读的溯源表示法 [PROV-N]；
-   PROV-CONSTRAINTS（Recommendation），应用于 PROV 数据模型的一组约束 [PROV-CONSTRAINTS]；
-   PROV-XML（Note），PROV 数据模型的 XML 模式 [PROV-XML]；
-   PROV-AQ（Note），访问与查询溯源的机制 [PROV-AQ]；
-   PROV-DICTIONARY（Note）引入一种由"键—实体"对组成的特定集合类型 [PROV-DICTIONARY]；
-   PROV-DC（Note）提供 PROV-O 与都柏林核心词表（Dublin Core Terms）之间的映射 [PROV-DC]；
-   PROV-SEM（Note），以一阶逻辑表述的 PROV 数据模型的声明式规范 [PROV-SEM]；
-   PROV-LINKS（Note）引入一种跨包（bundle）建立链接的机制 [PROV-LINKS]。

#### 由 W3C 批准

本文档已经过 W3C 会员、软件开发者以及其他 W3C 工作组和相关方的评审，并由 W3C 总监批准为 W3C 推荐标准（W3C Recommendation）。它是一份稳定的文档，可用作参考资料或被其他文档引用。W3C 在制定该推荐标准过程中的作用是引起对该规范的关注并促进其广泛部署，从而增强 Web 的功能与互操作性。

#### 欢迎提交意见

本文档由溯源工作组（Provenance Working Group）作为推荐标准发布。若您希望就本文档发表意见，请发送至 public-prov-comments@w3.org（可订阅，可查阅存档）。欢迎一切意见。

本文档由一个依据《2004 年 2 月 5 日 W3C 专利政策》运作的工作组制作。W3C 维护着一份与该工作组交付物相关的公开专利披露清单；该页面还包含披露专利的说明。若某人实际知晓某项专利包含必要权利要求（Essential Claim(s)），则必须按照《W3C 专利政策》第 6 节披露该信息。

## 目录

-   1. 引言
    -   1.1 与本文档的一致性
    -   1.2 记法约定
    -   1.3 命名空间
-   2. PROV-O 一览
-   3. PROV-O 本体描述
    -   3.1 起点术语
    -   3.2 扩展术语
    -   3.3 限定术语
-   4. PROV-O 类与属性交叉参考
    -   4.1 起点术语
    -   4.2 扩展术语
    -   4.3 限定术语
    -   4.4 术语索引
-   A. PROV-O 的 OWL 子集
-   B. 逆属性的命名
-   C. 自 WD-prov-o-20120724 以来的变更
-   D. 自 CR-prov-o-20121211 以来的变更
-   E. 自 PR-prov-o-20130312 以来的变更
-   F. 致谢
-   G. 参考文献
    -   G.1 规范性参考文献
    -   G.2 说明性参考文献

## 1. 引言

PROV 本体（PROV-O）定义了 PROV 数据模型（PROV Data Model）[PROV-DM] 的 OWL2 Web 本体语言编码。本文档描述构成 PROV 本体的一组类、属性和限制。本本体规范为在不同领域实现溯源应用提供了基础，这些应用能够表示、交换并整合在不同系统、不同情境下产生的溯源信息。本文档与 PROV 访问与查询（PROV Access and Query）[PROV-AQ] 以及 PROV 数据模型 [PROV-DM] 一起，构成面向领域专用 Web 应用中溯源信息交换的框架。

PROV-O 是一个轻量级本体，可被广泛的应用采纳。除五条公理外，PROV-O 遵循 OWL-RL 子集（profile）[OWL2-PRIMER]。PROV 本体的类和属性的定义方式使得它们不仅能够直接用于表示溯源信息，还能够被特化，以便在众多领域中建模特定于应用的溯源细节。因此，PROV 本体既预期可在应用中直接使用，也预期可作为创建领域专用溯源本体的参照模型（reference model），从而促进可互操作的溯源建模。为了演示 PROV-O 类和属性的用法，本文档使用了一个与 PROV-Primer [PROV-PRIMER] 中引入的场景类似的溯源示例场景。

PROV 数据模型 [PROV-DM] 引入了一组概念，用于在多种应用领域中表示溯源信息。本文档使用 OWL2 本体语言 [OWL2-OVERVIEW] 将 PROV 数据模型映射为 PROV 本体。

我们简要介绍一些将用于描述 PROV 本体的 OWL2 建模术语。OWL2 实例（instance）是论域（domain of discourse）中的一个个体对象，例如一个名叫 Alice 的人或一辆名叫 KITT 的汽车。共享共同特征的一组个体构成一个类（class）。Person 和 Car 是类的例子，分别表示全体个人和全体汽车。OWL2 对象属性（object property）用于连接个体、类，或创建属性层次结构。例如，对象属性"hasOwner"可用于将汽车与人相连。OWL2 数据属性（datatype property）用于将个体或类连接到数据值，包括 XML 模式数据类型（XML Schema datatypes）[XMLSCHEMA11-2]。

### 1.1 与本文档的一致性

就一致性而言，本文档的规范性章节为第 1.1 节、第 1.2 节、第 3 节、第 4 节以及附录 B。

-   表格中的信息若出现在规范性章节中则为规范性的。
-   所有插图和图解均为说明性的。
-   所有示例均为说明性的。

### 1.2 记法约定

本文档中的关键词"必须"（must）、"禁止"（must not）、"需要"（required）、"应当"（shall）、"不应当"（shall not）、"应该"（should）、"不应该"（should not）、"推荐"（recommended）、"可以"（may）和"可选"（optional）应按照 [RFC2119] 中的描述进行解释。

### 1.3 命名空间

本节为非规范性内容。

本文档全文使用以下命名空间前缀。

| **前缀** | **命名空间 IRI** | **定义** |
|---|---|---|
| rdf | http://www.w3.org/1999/02/22-rdf-syntax-ns# | RDF 命名空间 [RDF-CONCEPTS] |
| xsd | http://www.w3.org/2000/10/XMLSchema# | XML 模式命名空间 [XMLSCHEMA11-2] |
| owl | http://www.w3.org/2002/07/owl# | OWL 命名空间 [OWL2-OVERVIEW] |
| prov | http://www.w3.org/ns/prov# | PROV 命名空间 [PROV-DM] |
| （其他） | （多样） | 所有其他命名空间前缀仅用于示例。特别地，以 "http://example.com" 开头的 IRI 表示某个依赖于应用的 IRI [IRI] |

表 1：本规范中使用的前缀与命名空间

## 2. PROV-O 一览

本节为非规范性内容。

PROV-O 用户可能只需使用整个本体中的一部分，这取决于他们的需求以及他们希望在溯源信息中纳入多少细节。为此，PROV-O 术语（类和属性）被划分为三类，以便渐进式地介绍本本体：起点术语（Starting Point terms）、扩展术语（Expanded terms）以及用于限定关系的术语（terms for Qualifying relationships）。

**起点类与属性**（Starting Point classes and properties）为 PROV 本体的其余部分提供基础，因此建议读者在继续学习其余类别之前先熟练掌握这些术语的用法。这些术语用于创建简单的溯源描述，并可用其他类别的术语加以细化。该类别中的类和属性列举如下，并在第 3.1 节中详细讨论。

-   prov:Entity
-   prov:Activity
-   prov:Agent

-   prov:wasGeneratedBy
-   prov:wasDerivedFrom
-   prov:wasAttributedTo
-   prov:startedAtTime
-   prov:used
-   prov:wasInformedBy
-   prov:endedAtTime
-   prov:wasAssociatedWith
-   prov:actedOnBehalfOf

**扩展类与属性**（Expanded classes and properties）提供了可用于关联起点类别中各类的补充术语。该类别中的术语的应用方式与起点类别中的术语相同。该类别中的许多术语是起点类别中术语的子类或子属性。该类别中的类和属性列举如下，并在第 3.2 节中详细讨论。

-   prov:Collection
-   prov:EmptyCollection
-   prov:Bundle
-   prov:Person
-   prov:SoftwareAgent
-   prov:Organization
-   prov:Location

-   prov:alternateOf
-   prov:specializationOf
-   prov:generatedAtTime
-   prov:hadPrimarySource
-   prov:value
-   prov:wasQuotedFrom
-   prov:wasRevisionOf
-   prov:invalidatedAtTime
-   prov:wasInvalidatedBy
-   prov:hadMember
-   prov:wasStartedBy
-   prov:wasEndedBy
-   prov:invalidated
-   prov:influenced
-   prov:atLocation
-   prov:generated

**限定类与属性**（Qualified classes and properties）为使用起点属性和扩展属性断言的二元关系提供细化的信息。该类别中术语的应用采用一种不同于起点类别和扩展类别的模式。前两个类别中的关系是以直接的二元断言形式应用的，而该类别中的术语则用于提供这些二元关系的附加属性。该类别所采用的模式允许用户提供仅凭起点术语和扩展术语无法获得的精细细节。该类别中的类和属性列举如下，并在第 3.3 节中详细讨论。

-   prov:Influence
-   prov:EntityInfluence
-   prov:Usage
-   prov:Start
-   prov:End
-   prov:Derivation
-   prov:PrimarySource
-   prov:Quotation
-   prov:Revision
-   prov:ActivityInfluence
-   prov:Generation
-   prov:Communication
-   prov:Invalidation
-   prov:AgentInfluence
-   prov:Attribution
-   prov:Association
-   prov:Plan
-   prov:Delegation
-   prov:InstantaneousEvent
-   prov:Role

-   prov:wasInfluencedBy
-   prov:qualifiedInfluence
-   prov:qualifiedGeneration
-   prov:qualifiedDerivation
-   prov:qualifiedPrimarySource
-   prov:qualifiedQuotation
-   prov:qualifiedRevision
-   prov:qualifiedAttribution
-   prov:qualifiedInvalidation
-   prov:qualifiedStart
-   prov:qualifiedUsage
-   prov:qualifiedCommunication
-   prov:qualifiedAssociation
-   prov:qualifiedEnd
-   prov:qualifiedDelegation
-   prov:influencer
-   prov:entity
-   prov:hadUsage
-   prov:hadGeneration
-   prov:activity
-   prov:agent
-   prov:hadPlan
-   prov:hadActivity
-   prov:atTime
-   prov:hadRole

## 3. PROV-O 本体描述

本节介绍下列各类别中的术语：

-   起点术语
-   扩展术语
-   限定术语

### 3.1 起点术语

起点类别是一小组类和属性，可用于创建简单的初始溯源描述。三个类为 PROV-O 的其余部分提供基础：

-   prov:Entity（实体）是具有某些固定方面的物理、数字、概念或其他种类的事物；实体可以是真实的，也可以是虚构的。
-   prov:Activity（活动）是在一段时间内发生并作用于实体或与实体共同发挥作用的事物；它可以包括消耗、处理、转换、修改、迁移、使用或生成实体。
-   prov:Agent（代理）是对某活动的发生、某实体的存在或另一代理的活动承担某种形式责任的事物。

这三个主要类通过下图所示的属性彼此关联，也与自身相关联。

活动在特定的时间点开始（start）和结束（end）（分别用属性 prov:startedAtTime 和 prov:endedAtTime 描述），并在其生命周期内可以使用（use）和生成（generate）多种实体（分别用 prov:used 和 prov:wasGeneratedBy 描述）。例如，一个撰写博客的活动可以使用某个特定的数据集并生成一张条形图。通过表达使用与生成关系，可以构造出既包含活动又包含实体的溯源链。

此外，我们可以说一个活动 prov:wasInformedBy（被……告知）另一个活动，从而在不显式给出两个活动起止时间的情况下提供某种依赖信息。活动之间的 prov:wasInformedBy 关系暗示：被告知的活动使用了由告知活动所生成的某个实体，但该实体本身未知或不被关注。因此，prov:wasInformedBy 属性允许构造仅由活动组成的溯源链。

仅由实体组成的溯源链可以用 prov:wasDerivedFrom 属性构成。派生（derivation）是一个实体到另一个实体的转换。例如，如果创建条形图的活动未知或不被关注，那么我们可以说条形图 prov:wasDerivedFrom（派生自）该数据集。任意 RDF 属性都可用来描述实体在特定应用中令人关注的固定方面（例如数据集的文件大小和格式，或条形图的宽高比）。

虽然 prov:used、prov:wasGeneratedBy、prov:wasInformedBy 和 prov:wasDerivedFrom 等属性可用于在活动与实体之间构造溯源链，但代理也可以被指派对溯源链中任何活动或实体的责任。代理对活动或实体的责任分别用属性 prov:wasAssociatedWith 和 prov:wasAttributedTo 描述。代理还可以对其他代理的行为负责。在这种委托（delegation）情形下，施加影响的代理 prov:actedOnBehalfOf（代表……行事）另一个同样对受影响活动或实体承担责任的代理。

属性 rdf:type 与 rdfs:label 分别用来表达 PROV-DM 中的 prov:type 与 prov:label。

[图：图 1——三个起点类及关联它们的属性。本文档中的图解将实体画为黄色椭圆、活动画为蓝色矩形、代理画为橙色五边形；责任属性以粉色显示，图见原文档]

例 1：以下 PROV-O 描述了创建一张犯罪统计图表时所涉及的资源。该示例仅使用起点术语，并作为后续章节将描述的细化基础。在示例中，Derek 对一些政府犯罪数据执行聚合，按全国区域分组，而这些区域由一个公民行动团体在另一个数据集中描述。

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:bar_chart
   a prov:Entity;
   prov:wasGeneratedBy  :illustrationActivity;
   prov:wasDerivedFrom  :aggregatedByRegions;
   prov:wasAttributedTo :derek;
.

:derek
   a foaf:Person, prov:Agent;
   foaf:givenName       "Derek";
   foaf:mbox            <mailto:derek@example.org>;
   prov:actedOnBehalfOf :natonal_newspaper_inc;
.

:national_newspaper_inc 
   a foaf:Organization, prov:Agent;
   foaf:name "National Newspaper, Inc.";
.

:illustrationActivity 
   a prov:Activity; 
   prov:used              :aggregatedByRegions;
   prov:wasAssociatedWith :derek;
   prov:wasInformedBy     :aggregationActivity;
.

:aggregatedByRegions
   a prov:Entity;
   prov:wasGeneratedBy  :aggregationActivity;
   prov:wasAttributedTo :derek;
.

:aggregationActivity
   a prov:Activity;
   prov:startedAtTime    "2011-07-14T01:01:01Z"^^xsd:dateTime;
   prov:wasAssociatedWith :derek;
   prov:used              :crimeData;
   prov:used              :nationalRegionsList;
   prov:endedAtTime      "2011-07-14T02:02:02Z"^^xsd:dateTime;
.

:crimeData
   a prov:Entity;
   prov:wasAttributedTo :government;
.
:government a foaf:Organization, prov:Agent .

:nationalRegionsList 
   a prov:Entity;
   prov:wasAttributedTo :civil_action_group;
.
:civil_action_group a foaf:Organization, prov:Agent .
```

该示例陈述了代理 `:derek` 与两个活动相关联：`:aggregationActivity` 和 `:illustrationActivity`。活动 `:aggregationActivity` 使用了实体 `:crimeData`（一个犯罪统计数据集）和 `:nationalRegionsList`（全国区域列表），并生成了一个新实体 `:aggregatedByRegions`，它按照 `:nationalRegionsList` 中的区域对 `:crimeData` 中的统计数据进行聚合。随后 `:aggregatedByRegions` 实体被 `:illustrationActivity` 活动使用，以生成一个描绘聚合统计结果的新实体 `:bar_chart`。

该示例还陈述了活动 `:illustrationActivity` 被活动 `:aggregationActivity` 告知（wasInformedBy）。事实上，前者使用了实体 `:aggregatedByRegions`，而该实体正是由后者生成的。

由于代理 `:derek` 与活动 `:aggregationActivity` 和 `:illustrationActivity` 相关联，这些活动所生成的实体，即 `:aggregatedByRegions` 和 `:bar_chart`，也被归属于他。

最后，该示例陈述了代理 `:derek` 代表组织 `:national_newspaper_inc` 行事。

[图：图 2——例 1 中 PROV-O 的图形化示意，展示三个起点类如何关联。本文档中的图解将实体画为黄色椭圆、活动画为蓝色矩形、代理画为橙色五边形；责任属性以粉色显示，图见原文档]
### 3.2 扩展术语

本节引入的术语提供了描述实体、活动和代理之间溯源的补充方式。这些补充术语如下图所示，可分为五个不同的类别。

[图：图 3——扩展术语构建于起点一节中术语之上。本文档中的图解将实体画为黄色椭圆、活动画为蓝色矩形、代理画为橙色五边形；prov:atLocation 的定义域（prov:Activity 或 prov:Entity 或 prov:Agent 或 prov:InstantaneousEvent）未在图中画出，图见原文档]

**第一**类扩展术语通过子类、子属性和一个超属性对起点术语进行扩展。

本本体提供了 Agent 的三个子类（prov:Person、prov:Organization 和 prov:SoftwareAgent）以及 Entity 的三个子类（prov:Collection、prov:Bundle 和 prov:Plan）。

prov:Collection（集合）是这样的实体：它为若干组成成分（它们本身也是实体）提供某种结构（如集合、列表等）。prov:Collection 类可用于表达集合自身的溯源：例如由谁维护该集合、它在演化过程中包含过哪些成员，以及它是如何组装起来的。prov:hadMember 属性用于断言集合中的成员关系。

prov:Bundle（包）是一个具名的溯源描述集合，它自身也可以拥有溯源。这一具名的溯源描述集合可以用 PROV-O 或任何其他形式表达。为 PROV-O 断言集合命名的 Bundle 子类并未由 PROV-O 提供，因为使用其他推荐标准、标准或技术来做这件事更为合适。无论如何，PROV-O 断言的包都是一个抽象的 RDF 三元组集合，增加或删除一个三元组都会生成一个新的、不同的 PROV-O 断言包。

prov:Plan（计划）是这样的实体：它表示由一个或多个代理为达成某些目标而打算采取的一组行动或步骤。

扩展术语还提供了更一般和更特殊的属性。更一般地，属性 prov:wasInfluencedBy 是一个超属性，它将任何受影响的实体、活动或代理与任何对其特征产生了影响的影响性实体、活动或代理关联起来。针对实体之间某些种类的派生，还为 prov:wasDerivedFrom 提供了三个子属性：prov:wasQuotedFrom 引用一个可能更大的实体（如一本书、一篇博客或一幅图像），新实体通过重复其中部分或全部内容而创建；prov:wasRevisionOf 表示派生实体包含来自原实体的实质性内容（例如一本书的两个版本）；prov:hadPrimarySource 引用一个由某个对该主题有直接经验和知识的代理所产生的在先实体（例如传感器的读数，或某个历史事件期间写下的日志）。

**第二**类扩展术语根据抽象层次关联实体，其中某些实体可能比其更一般的对应物呈现出更具体的方面。prov:specializationOf 将更具体的实体链接到更一般的实体（例如，今天的 BBC 新闻主页与任意一天的 BBC 新闻主页），而 prov:alternateOf 链接呈现同一事物不同方面的实体，但这些方面不必相同、也不必同时存在（例如以不同格式序列化的同一文档，或某个计算机文件的备份副本）。

**第三**类扩展术语允许对实体作进一步描述。属性 prov:value 提供一个作为实体直接表示的字面值。例如，一条引文的 prov:value 可以是所述语句的字符串，数值计算所涉实体的 prov:value 可以是 xsd:integer 四。属性 prov:atLocation 可用于描述任何实体、活动、代理或 prov:InstantaneousEvent（即活动的开始或结束，或实体的生成、使用或失效）的 prov:Location（位置）。用于描述 prov:Location 实例的属性不在 PROV-O 的范围之内；鼓励复用其他现有词汇表。

**第四**类扩展术语描述实体在由活动**生成**（generated）并被其他活动**使用**（used）之外的生命周期。例如，一幅油画在绘制之前不可能被展出，在被烧毁之后也不可能被出售。与活动拥有起止时间类似，实体也可以被其生成时刻或不再可用时刻所界定。属性 prov:generatedAtTime 和 prov:invalidatedAtTime 可用于界定实体存在的起始时刻与终结时刻。导致实体生成或失效的活动可分别用 prov:wasGeneratedBy 和 prov:wasInvalidatedBy 给出。prov:generated 和 prov:invalidated 分别是 prov:wasGeneratedBy 和 prov:wasInvalidatedBy 的逆属性，定义它们是为了便于以活动为主语和以实体为主语的两种描述方式。关于逆属性的更多信息，参见附录 B。

**第五**类扩展术语描述活动在其起止时间和前驱活动之外的生命周期。活动也可以由实体来启动或结束，分别用属性 prov:wasStartedBy 和 prov:wasEndedBy 描述。由于实体可以启动或结束活动，而代理可以是实体，因此代理也可以启动或结束活动。

下面的例子通过细化上一节的犯罪图表示例来展示扩展术语。在对数据集聚合并创建图表之后，Derek 发布了一篇帖子来展示他的成果。

例 2：

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix my:   <http://www.example.org/vocab#> .
@prefix :     <http://www.example.org#> .
@base         <http://www.example.com/derek-bundle.ttl> .

<> 
   a prov:Bundle, prov:Entity;
   prov:wasAttributedTo :postEditor;
   prov:generatedAtTime "2011-07-16T02:52:02Z"^^xsd:dateTime;
.

:derek
   a prov:Person, prov:Agent; ## prov:Agent is inferred from prov:Person
   foaf:givenName       "Derek";
   foaf:mbox            <mailto:derek@example.org>;
   prov:actedOnBehalfOf :national_newspaper_inc;
.

:national_newspaper_inc 
   a prov:Organization, prov:Agent;        ## prov:Agent is inferred from prov:Organization
   foaf:name "National Newspaper, Inc.";
.

:postEditor 
   a prov:SoftwareAgent, prov:Agent;       ## prov:Agent is inferred from prov:SoftwareAgent
   foaf:name "Post Editor 3000";
.   

:more-crime-happens-in-cities
   a sioc:Post, prov:Entity;
   sioc:latest_version   :post9821v2;
   sioc:previous_version :post9821v1;
.

## Version 1 of the post

:post9821v1
   a sioc:Post, prov:Entity;   
   prov:specializationOf  :more-crime-happens-in-cities; ## PERMALINK to the latest revision.
   sioc:title             "More crime happens in cities";
   prov:value             "I was currius...";            ## The text of this version (with a typo).
   prov:generatedAtTime   "2011-07-16T01:52:02Z"^^xsd:dateTime;
   prov:wasGeneratedBy    :publicationActivity1123;
   prov:wasInfluencedBy   :aggregatedByRegions; ## This blog was influenced by Derek's data analysis.
   prov:hadPrimarySource  :crimeData;           ## Derek's blog derives from the crime data originally
                                                ## gathered by the government.
   prov:invalidatedAtTime "2011-07-16T02:02:02Z"^^xsd:dateTime;
.

:publicationActivity1123 
   a prov:Activity;
   prov:startedAtTime     "2011-07-16T01:01:01Z"^^xsd:dateTime;
   prov:wasStartedBy      :derek;
   prov:wasAssociatedWith :postEditor;
   prov:generated         :post9821v1;
   prov:endedAtTime       "2011-07-16T01:52:02Z"^^xsd:dateTime;
   prov:wasEndedBy        :derek;
.

:aggregatedByRegions
   a prov:Entity;
   prov:atLocation <file://Users/aggr.txt>;
.
<file://Users/aggr.txt> a prov:Location .

:crimeData
   a prov:Entity;
   prov:wasAttributedTo :government;
.
:government 
   a prov:Organization, prov:Agent;
.

## Version 2 of the post

:post9821v2
   a sioc:Post, prov:Entity;
   prov:specializationOf :more-crime-happens-in-cities; ## PERMALINK to the latest revision.
   prov:value            "I was curious...";            ## The text of this version (with fixed typo).
   prov:generatedAtTime  "2011-07-16T02:02:02Z"^^xsd:dateTime;
   prov:wasRevisionOf    :post9821v1;
   prov:alternateOf      :post9821v1;
.
```

代理 `:derek` 再次代表 `:national_newspaper_inc` 组织行事，使用 `:postEditor` 工具发布了一篇关于他近期数据分析 `:aggregatedByRegions` 的帖子。博客编辑工具将 Derek 的操作记录为 PROV-O 断言，并将其作为一个包（即当前文件 `<>`）发布。该工具记录了 `:derek` 启动并结束了生成帖子 `:post9821v1` 的发布活动（`:publicationActivity1123`）。除当前版本的文本快照（使用 prov:value）之外，该帖子还包含一个持久链接，通过它可以获取最新版本的内容（`:more-crime-happens-in-cities`）。Derek 还为该帖子添加了其他领域专用的描述，例如其标题。

在发布帖子后不久，Derek 注意到叙述中有一个拼写错误。由于修正很小，他没有记录导致新版本的活动，而是将新版本（`:post9821v2`）表述为前一版本（`:post9821v1`）的一次修订（revision）。由于该博客的两个版本都是长期存在的博客固定链接 `:more-crime-happens-in-cities` 的不同形式，这两个修订互为备选（alternate），且每一个都是 `:more-crime-happens-in-cities` 的 prov:specializationOf。

[图：图 4——例 2 中 PROV-O 断言的示意，图中 Derek 为 National Newspaper, Inc. 发布了两个版本的博客。本文档中的图解将实体画为黄色椭圆、活动画为蓝色矩形、代理画为橙色五边形；责任属性以粉色显示，图见原文档]

在 Derek 发布他的博客帖子后不久，Monica 在一篇新帖子（`:post9822`）中为更广泛的读者改写了该文本。这次改写是 Derek 所写同一主题的一个备选的、缩略的视角，并且是根据他的原文创建的。由于 Derek 和 Monica 的活动产生的溯源对应于不同的用户视图，系统自动将其发布到一个不同的 prov:Bundle 中。该工具还对其所产生的包断言了溯源（例如创建日期、创建者，以及使用了 Derek 的包这一事实）。因为包是一种实体，所有能对实体作出的溯源断言也都能对包作出。包的使用使得"溯源的溯源"的创建成为可能。

例 3：

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://www.example.org#> .
@base         <http://www.example.com/monica-bundle.ttl> .

<>
   a prov:Bundle, prov:Entity;
   prov:wasAttributedTo :postEditor;
   prov:wasDerivedFrom  <http://www.example.com/derek-bundle.ttl> .
   prov:generatedAtTime "2011-07-16T03:03:03Z"^^xsd:dateTime;
.

:monica
   a prov:Person, prov:Agent;
   foaf:givenName "Monica";
   foaf:mbox      <mailto:monica@example.org>;
.

## Revised post for a different audience is a new resource.

:post9822
   a sioc:Post, prov:Entity;
   sioc:title "More crime happens in cities (for dummies)";
   prov:wasAttributedTo  :monica,
                         :postEditor;
   prov:alternateOf      :more-crime-happens-in-cities;    ## This post is an alternate of Derek's blog.
   prov:value            "A quick overview of Derek's..."; ## Snapshot with the content of this version
   prov:wasRevisionOf    :post9821v2;                      ## Monica rewrote Derek's version 2 to create hers.
.
```

一段时间后，John 在自己的帖子（`:post19201`）中引用前两篇帖子写下了他自己的结论。John 所做的每一条引文（`:quote_from_monica` 和 `:quote_from_derek`）都是从之前的博客派生出的新实体，并标注了摘引时间。John 博客的溯源指出，他的帖子是他从 Derek 和 Monica 处摘引内容的结果。该博客帖子还派生自 Derek 的 `:aggregatedByRegions` 数据集，因为 John 检查过该数据集并发现了他在博客中讨论的一个问题。与 John 帖子相关的所有溯源陈述都归组在一个新的 prov:Bundle 中。

例 4：

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://www.example.org#> .
@base         <http://www.example.com/john-bundle.ttl> .

<> 
   a prov:Bundle, prov:Entity;
   prov:wasAttributedTo :postEditor;
   prov:wasDerivedFrom <http://www.example.com/derek-bundle.ttl>,
                       <http://www.example.com/monica-bundle.ttl>;
   prov:generatedAtTime "2012-08-08T08:08:08Z"^^xsd:dateTime;
.

:publicationActivity1124
   a prov:Activity;
   prov:wasAttributedTo :postEditor,
                        :john;
   prov:generated :post19201;
.

:post19201
   a sioc:Post, prov:Entity;
   prov:wasAttributedTo :john;
   prov:value "I'm not so sure that...";
   prov:wasDerivedFrom :quote_from_derek,
                       :quote_from_monica,
                       :aggregatedByRegions;
   prov:wasGeneratedBy :publicationActivity1124;
.

:john 
   a prov:Person, prov:Agent;
   foaf:name "John";
.

:quote_from_derek
   a prov:Entity;
   prov:value "Analysis of the datasets demonstrates that there is more crime.";
   prov:wasQuotedFrom   :more-crime-happens-in-cities;
   prov:generatedAtTime "2012-08-08T01:01:01Z"^^xsd:dateTime;
.
   
:quote_from_monica
   a prov:Entity;
   prov:value "In summary, there are clearly more crimes in the country.";
   prov:wasQuotedFrom   :post9822;
   prov:generatedAtTime "2012-08-08T02:02:02Z"^^xsd:dateTime;
.
```

不幸的是，存放 `:post19201` 的服务器出了问题，与该帖子相关的所有数据都永久丢失了。于是，系统自动将该实体置为失效（invalidate），并将错误通知了 John。

例 5：

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:post19201
   a sioc:Post, prov:Entity;
   prov:invalidatedAtTime "2012-09-02T01:31:00Z"^^xsd:dateTime;
   prov:wasInvalidatedBy :hard_disk_failure;
.

:hard_disk_failure
   a prov:Activity;
   prov:endedAtTime "2012-09-02T01:31:00Z"^^xsd:dateTime;
.
```

### 3.3 限定术语

限定术语类别是将**限定模式**（Qualification Pattern）[LD-Patterns-QR] 应用于起点类别和扩展类别中可用的简单（非限定）关系的结果。该类别中的术语面向希望就实体、活动和代理之间与溯源相关的影响提供更多细节的用户。

限定模式通过一个表示两个资源之间影响的中间类，来重新表述一条非限定的影响关系。这个新实例转而可以用关于一个资源对另一个资源所产生影响的补充描述加以注释。下面两张表列出了可以用限定模式加以限定的影影关系，以及用于限定它们的属性。例如，第一表的第二行表明，要细化一个 prov:Activity prov:used 某个特定 prov:Entity 的方式，可以创建一个 prov:Usage 实例，并用 prov:entity 属性指明施加影响的实体；与此同时，受影响的 prov:Activity 用属性 prov:qualifiedUsage 指明该 prov:Usage。由此得到的、限定活动使用实体的结构如下图 4a 所示。

起点类别中的七条关系可以用限定模式作进一步描述。它们列于下面的规范性表格中。

| **受影响类** | **非限定影响** | **影响类** | **限定属性** | **限定影响** | **影响者属性** |
|---|---|---|---|---|---|
| prov:Entity | prov:wasGeneratedBy | prov:Activity | prov:qualifiedGeneration | prov:Generation | prov:activity |
| prov:Entity | prov:wasDerivedFrom | prov:Entity | prov:qualifiedDerivation | prov:Derivation | prov:entity |
| prov:Entity | prov:wasAttributedTo | prov:Agent | prov:qualifiedAttribution | prov:Attribution | prov:agent |
| prov:Activity | prov:used | prov:Entity | prov:qualifiedUsage | prov:Usage | prov:entity |
| prov:Activity | prov:wasInformedBy | prov:Activity | prov:qualifiedCommunication | prov:Communication | prov:activity |
| prov:Activity | prov:wasAssociatedWith | prov:Agent | prov:qualifiedAssociation | prov:Association | prov:agent |
| prov:Agent | prov:actedOnBehalfOf | prov:Agent | prov:qualifiedDelegation | prov:Delegation | prov:agent |

表 2：用于限定起点属性的限定属性与限定影响类。

扩展类别中的七条关系可以用限定模式作进一步描述。它们列于下面的规范性表格中。

| **受影响类** | **非限定影响** | **影响类** | **限定属性** | **限定影响** | **影响者属性** |
|---|---|---|---|---|---|
| prov:Entity 或 prov:Activity 或 prov:Agent | prov:wasInfluencedBy | prov:Entity 或 prov:Activity 或 prov:Agent | prov:qualifiedInfluence | prov:Influence | prov:influencer |
| prov:Entity | prov:hadPrimarySource | prov:Entity | prov:qualifiedPrimarySource | prov:PrimarySource | prov:entity |
| prov:Entity | prov:wasQuotedFrom | prov:Entity | prov:qualifiedQuotation | prov:Quotation | prov:entity |
| prov:Entity | prov:wasRevisionOf | prov:Entity | prov:qualifiedRevision | prov:Revision | prov:entity |
| prov:Entity | prov:wasInvalidatedBy | prov:Activity | prov:qualifiedInvalidation | prov:Invalidation | prov:activity |
| prov:Activity | prov:wasStartedBy | prov:Entity | prov:qualifiedStart | prov:Start | prov:entity |
| prov:Activity | prov:wasEndedBy | prov:Entity | prov:qualifiedEnd | prov:End | prov:entity |

表 3：用于限定扩展属性的限定属性与限定影响类。

前两张表中展示的限定类与限定属性也可以在本文档下一节的规范性交叉参考中找到。所有影响类（如 prov:Association、prov:Usage）都是 prov:Influence 与 prov:EntityInfluence、prov:ActivityInfluence 或 prov:AgentInfluence 之一的扩展，后者决定了用于引用影响性资源的属性（分别对应 prov:entity、prov:activity 或 prov:agent）。由于 prov:Influence 是一个宽泛的关系，在适用时应当使用其最特化的子类（如 prov:Communication、prov:Delegation、prov:End、prov:Revision 等）。

例 6：

例如，给定非限定陈述：

``` example
:e1 
   a prov:Entity;
   prov:wasGeneratedBy :a1;
.

:a1 a prov:Activity .
```

可以发现 prov:wasGeneratedBy 可以用限定属性 prov:qualifiedGeneration、类 prov:Generation（prov:ActivityInfluence 的一个子类）以及属性 prov:activity 来限定。据此，上述影响关系可以用限定模式重新表述为：

例 7：

``` example
:e1 
   a prov:Entity;
   prov:wasGeneratedBy      :a1;
   prov:qualifiedGeneration :e1Gen; # Add the qualification.
.

:e1Gen 
   a prov:Generation;
   prov:activity            :a1;    # Cite the influencing Activity.
   ex:foo                   :bar;   # Describe the Activity :a1's influence upon the Entity :e1.
.

:a1 a prov:Activity .
```

这样，断言者就可以为 `:e1Gen` 附加更多属性，来描述 `:a1` 对 `:e1` 的生成。

如本例所示，限定一条影响关系提供了表达等价影响关系的第二种形式（例如 `:e1 prov:qualifiedGeneration :e1Gen` 对应 `:e1 prov:wasGeneratedBy :a1`）。实现者可以按其意愿使用限定形式或非限定形式（或两者兼用），这都是正确且可接受的；消费应用则应当准备好识别两种形式中的任一种。消费应用应该同时识别限定与非限定形式，并将限定形式视为蕴涵非限定形式。由于限定形式更为冗长，在不提供附加属性的情况下应优先使用非限定形式。当表达限定形式时，一并给出等价的非限定形式可以便利 PROV-O 的消费，因此值得鼓励。

除前两张表之外，图 4 展示了将限定模式应用于十四条可限定影响关系中的十条所需的类和属性。例如，prov:qualifiedUsage、prov:Usage 和 prov:entity 用于限定 prov:used 关系，而 prov:qualifiedAssociation、prov:Association 和 prov:agent 用于限定 prov:wasAssociatedWith 关系。该模式同样适用于其余十二条可限定的影响关系。

在子图 a 中，prov:qualifiedUsage 属性与 prov:used 属性并行，引用一个 prov:Usage 实例，后者进而提供活动与实体之间 prov:used 关系的属性。prov:entity 属性用于引用被活动使用的实体。在此例中，活动使用实体的时间用 prov:atTime 属性和一个 xsd:dateTime 字面值给出。prov:atTime 属性可用于描述任何 prov:InstantaneousEvent（包括 prov:Start、prov:Generation、prov:Usage、prov:Invalidation 和 prov:End）。

类似地，在子图 j 中，prov:qualifiedAssociation 属性与 prov:wasAssociatedWith 属性并行，引用一个 prov:Association 实例，后者进而提供活动与代理之间 prov:wasAssociatedWith 关系的属性。prov:agent 属性用于引用影响该活动的代理。在此例中，代理为达成其目标所使用的行动与步骤计划用 prov:hadPlan 属性和一个 prov:Plan 实例给出。此外，prov:hadRole 属性和 prov:Role 类可用于描述代理在该活动中所承担的职能。prov:Plan 和 prov:Role 都留待应用去扩展。

[图：图 4——限定起点影响关系与扩展影响关系（黑色虚线）时应使用的属性与类（蓝色）示意。本文档中的图解将实体画为椭圆、活动画为矩形、代理画为五边形。Quotation、Revision 和 PrimarySource 被省略，因为它们是 Derivation 的特殊形式并遵循与子图 g 相同的模式，图见原文档]

下面两个例子展示了将使用模式和关联模式应用于第 3.1 节图表制作示例的结果。

例 8：

**限定使用**

prov:qualifiedUsage 属性与 prov:used 属性并行，为 `:illustrationActivity` 提供附加描述。prov:Usage 实例引用了所使用的数据（`:aggregatedByRegions`）以及活动使用它的时间（`2011-07-14T03:03:03Z`）。

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:illustrationActivity 
   a prov:Activity;                ## Using Starting Point terms,
   prov:used :aggregatedByRegions; ##   the illustration activity used the aggregated data (to create the bar chart).
.

:aggregatedByRegions a prov:Entity .

:illustrationActivity      
   prov:qualifiedUsage [                                ## Qualify how the :illustrationActivity
      a prov:Usage;                                     ##   used
      prov:entity :aggregatedByRegions;                 ##     the Entity :aggregatedByRegions

      prov:atTime "2011-07-14T03:03:03Z"^^xsd:dateTime; ## Qualification: The aggregated data was used 
                                                        ##   at a particular time to create the bar chart..
   ];
.
```

例 9：

**限定关联**

prov:qualifiedAssociation 属性与 prov:wasAssociatedWith 属性并行，为受 Derek 影响的 `:illustrationActivity` 提供附加描述。prov:Association 实例引用了施加影响的代理（`:derek`），该代理遵循了操作指南（`:tutorial_blog`）。此外，Derek 在该活动中承担了 `:illustrationist` 的角色。

``` example
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:illustrationActivity
   a prov:Activity;                ## Using Starting Point terms,
   prov:wasAssociatedWith :derek;  ##   the illustration activity was associated with Derek in some way.
.

:derek a prov:Agent .

:illustrationActivity
   prov:qualifiedAssociation [       ## Qualify how the :illustrationActivity
      a prov:Association;            ##   was associated with
      prov:agent   :derek            ##     the Agent Derek.

      prov:hadRole :illustrationist; ## Qualification: The role that Derek served.
      prov:hadPlan :tutorial_blog;   ## Qualification: The plan (or recipe, instructions)
                                     ##   that Derek followed when creating the graphical chart.
   ];
.

:tutorial_blog   a prov:Plan, prov:Entity .
:illustrationist a prov:Role .
```

本节最后再给出两个将限定应用于第 3.1 节图表制作示例的例子。

例 10：

**限定生成**

prov:qualifiedGeneration 属性与 prov:wasGeneratedBy 属性并行，为 `:bar_chart` 提供附加描述。prov:Generation 实例引用了活动（`:illustrationActivity`）生成图表（`:bar_chart`）的时间（2011-07-14T15:52:14Z）。

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:bar_chart
   a prov:Entity;                              ## Using Starting Point terms,
   prov:wasGeneratedBy :illustrationActivity;  ##   the chart was generated in an illustration activity.
.

:illustrationActivity a prov:Activity .

:bar_chart
   prov:qualifiedGeneration [                           ## Qualify how the :bar_chart
      a prov:Generation;                                ##   was generated by
      prov:activity :illustrationActivity;              ##     the Activity :illustrationActivity.

      prov:atTime "2011-07-14T15:52:14Z"^^xsd:dateTime; ## Qualification: The Activity generated
                                                        ##   the bar_chart at a particular time.
   ];
.
```

例 11：

**限定派生**

prov:qualifiedDerivation 属性与 prov:wasDerivedFrom 属性并行，为 `:bar_chart` 提供附加描述。prov:Derivation 实例引用了活动（`:illustrationActivity`），以及该活动为创建 `:bar_chart` 所促成的使用与生成。

``` example
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org#> .

:bar_chart
   a prov:Entity;                             ## Using Starting Point terms,
   prov:wasDerivedFrom :aggregatedByRegions;  ##   the chart was derived from the aggregated dataset.
.

:aggregatedByRegions a prov:Entity .

:bar_chart
   prov:qualifiedDerivation [                      ## Qualify
      a prov:Derivation;                           ##   how :bar_chart was derived from
      prov:entity        :aggregatedByRegions;     ##     the dataset Entity :aggregatedByRegions.

      prov:hadActivity   :aggregating_activity;    ## Qualification: The activity that derived the :bar_chart.
      prov:hadUsage      :use_of_aggregatedData;   ## Qualification: How the activity used :aggregatedByRegions.
      prov:hadGeneration :generation_of_bar_chart; ## Qualification: How the activity generated the :bar_chart.
   ];
.
```
## 4. PROV-O 类与属性交叉参考

本节给出 PROV 本体定义的每个类和属性的细节，按上文所述类别分组：

-   起点术语
-   扩展术语
-   限定术语

上标 ^(op) 与 ^(dp) 分别表示该属性是 OWL 对象属性（object property）还是数据属性（data property）。

本交叉参考中的每个 PROV-O 术语都链接到对应的 PROV-DM 概念。PROV-DM 的"与 PROV-O 及 PROV-N 的交叉参考"表给出了 PROV-O 与 PROV-DM 之间对应关系的总览。

上一节表 2 和表 3 所示的限定类与限定属性也可以在本交叉参考的每个词条中找到。若某属性可被限定，则**可由……限定**（can be qualified with）标题会指明应使用的限定属性和影响类。反过来，限定术语词条中的**限定**（qualifies）标题则指明其所限定的非限定属性。在 OWL 文件本身中，注释属性 prov:qualifiedForm 与 prov:unqualifiedForm 在非限定属性与其限定术语之间提供相同的关联。

本交叉参考中的大多数示例采用 Turtle RDF 序列化编码。在方便时（例如示例描述 prov:Bundle 时），也可使用 [TRIG] 语法。虽然本文档并未规定如何在 RDF 中编码包，但 TriG 的命名图构造仅用于说明创建具名 PROV 断言集合这一概念。注意，所有示例均为非规范性的。

### 4.1 起点术语

为所有其他 PROV-O 术语提供基础的类和属性已在第 3.1 节中讨论。

-   prov:Entity
-   prov:Activity
-   prov:Agent

-   prov:wasGeneratedBy
-   prov:wasDerivedFrom
-   prov:wasAttributedTo
-   prov:startedAtTime
-   prov:used
-   prov:wasInformedBy
-   prov:endedAtTime
-   prov:wasAssociatedWith
-   prov:actedOnBehalfOf

### (1) 类：prov:Entity  返回起点类

**IRI：** http://www.w3.org/ns/prov#Entity

**定义**

实体是具有某些固定方面的物理、数字、概念或其他种类的事物；实体可以是真实的，也可以是虚构的。

**示例**

```
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix :        <http://example.com/> .

:bar_chart 
   a prov:Entity;
   dcterms:title "Aggregated statistics from the crime file"^^xsd:string;
   prov:wasAttributedTo :derek;
.

:derek a prov:Agent .
```

描述时可用属性：

prov:invalidatedAtTime ^(dp)，prov:wasAttributedTo ^(op)，prov:qualifiedGeneration ^(op)，prov:wasGeneratedBy ^(op)，prov:wasDerivedFrom ^(op)，prov:specializationOf ^(op)，prov:qualifiedDerivation ^(op)，prov:qualifiedInvalidation ^(op)，prov:generatedAtTime ^(dp)，prov:qualifiedQuotation ^(op)，prov:hadPrimarySource ^(op)，prov:qualifiedPrimarySource ^(op)，prov:alternateOf ^(op)，prov:value ^(dp)，prov:wasInvalidatedBy ^(op)，prov:qualifiedAttribution ^(op)，prov:wasQuotedFrom ^(op)，prov:qualifiedRevision ^(op)，prov:wasRevisionOf ^(op)

prov:wasInfluencedBy ^(op)，prov:qualifiedInfluence ^(op)，prov:atLocation ^(op)

作为值域出现于  
prov:hadPrimarySource ^(op)　prov:generated ^(op)　prov:wasDerivedFrom ^(op)　prov:entity ^(op)　prov:specializationOf ^(op)　prov:invalidated ^(op)　prov:used ^(op)　prov:hadMember ^(op)　prov:alternateOf ^(op)　prov:wasStartedBy ^(op)　prov:wasQuotedFrom ^(op)　prov:wasEndedBy ^(op)　prov:wasRevisionOf ^(op)

有子类  
prov:Collection，prov:Plan，prov:Bundle

PROV-DM 术语  
entity

### (2) 类：prov:Activity  返回起点类

**IRI：** http://www.w3.org/ns/prov#Activity

**定义**

活动是在一段时间内发生并作用于实体或与实体共同发挥作用的事物；它可以包括消耗、处理、转换、修改、迁移、使用或生成实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:graduation
   a prov:Activity, :Graduation;
   prov:startedAtTime "2012-04-15T13:00:00-04:00"^^xsd:dateTime;
   prov:used          :ms_smith;
   prov:generated     :doctor_smith;
   prov:endedAtTime   "2012-04-15T14:30:00-04:00"^^xsd:dateTime;
.
:ms_smith     a prov:Entity .
:doctor_smith a prov:Entity .
```

描述时可用属性：

prov:generated ^(op)，prov:qualifiedAssociation ^(op)，prov:wasAssociatedWith ^(op)，prov:qualifiedEnd ^(op)，prov:wasEndedBy ^(op)，prov:qualifiedUsage ^(op)，prov:used ^(op)，prov:invalidated ^(op)，prov:endedAtTime ^(dp)，prov:qualifiedStart ^(op)，prov:wasInformedBy ^(op)，prov:wasStartedBy ^(op)，prov:startedAtTime ^(dp)，prov:qualifiedCommunication ^(op)

prov:wasInfluencedBy ^(op)，prov:qualifiedInfluence ^(op)，prov:atLocation ^(op)

作为值域出现于  
prov:activity ^(op)　prov:wasInformedBy ^(op)　prov:wasGeneratedBy ^(op)　prov:hadActivity ^(op)　prov:wasInvalidatedBy ^(op)

PROV-DM 术语  
Activity

### (3) 类：prov:Agent  返回起点类

**IRI：** http://www.w3.org/ns/prov#Agent

**定义**

代理是对某活动的发生、某实体的存在或另一代理的活动承担某种形式责任的事物。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix :     <http://example.com#> .

:derek
   a prov:Agent, prov:Person;
   foaf:givenName      "Derek"^^xsd:string;
   foaf:mbox           <mailto:derek@example.org>;
   foaf:homePage       <http://derek.example.com>;
   prov:actedOnBehalfOf :national_newspaper_inc;
.

:national_newspaper_inc
   a prov:Agent, prov:Organization;
   foaf:name "National Newspaper, Inc.";
. 
```

描述时可用属性：

prov:actedOnBehalfOf ^(op)，prov:qualifiedDelegation ^(op)

prov:wasInfluencedBy ^(op)，prov:qualifiedInfluence ^(op)，prov:atLocation ^(op)

作为值域出现于  
prov:actedOnBehalfOf ^(op)　prov:agent ^(op)　prov:wasAssociatedWith ^(op)　prov:wasAttributedTo ^(op)

有子类  
prov:Organization，prov:Person，prov:SoftwareAgent

PROV-DM 术语  
agent

### (4) 属性：prov:wasGeneratedBy ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#wasGeneratedBy

**定义**

生成（generation）是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bar_chart
   a prov:Entity;
   prov:wasGeneratedBy :illustrating;
.

:illustrating a prov:Activity .
```

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Activity

可由……限定  
-   prov:Generation
-   prov:qualifiedGeneration ^(op)

PROV-DM 术语  
Generation

### (5) 属性：prov:wasDerivedFrom ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#wasDerivedFrom

**定义**

派生（derivation）是一个实体到另一个实体的转换、对某实体的更新并产生新实体，或基于某个在先实体构造新实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:bar_chart 
   a prov:Entity, ex:Barchart;
   prov:wasDerivedFrom :aggregatedByRegions;
.

:aggregatedByRegions
   a prov:Entity, ex:Dataset;
.
```

注释：prov:wasDerivedFrom 更特化的子属性（即 prov:wasQuotedFrom、prov:wasRevisionOf、prov:hadPrimarySource）在适用时应当优先使用。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

有子属性  
-   prov:hadPrimarySource
-   prov:wasQuotedFrom
-   prov:wasRevisionOf

可由……限定  
-   prov:Derivation
-   prov:qualifiedDerivation ^(op)

PROV-DM 术语  
Derivation

### (6) 属性：prov:wasAttributedTo ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#wasAttributedTo

**定义**

归属（attribution）是把实体归属于某个代理。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:geneSequencing
   a prov:Activity;
   prov:startedAtTime "2012-04-25T01:30:00Z"^^xsd:dateTime;
   prov:used              :drosophilaSample-84;
   prov:wasAssociatedWith :lab-technician-GH-32;
   prov:endedAtTime   "2012-04-25T03:40:00Z"^^xsd:dateTime;
.

:drosophilaSample-84  
   a prov:Entity;
   prov:wasAttributedTo :lab-technician-FE-56;
.

:lab-technician-GH-32 a prov:Agent .
:lab-technician-FE-56 a prov:Agent .
```

注释：归属是把实体归属于某个代理。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Agent

可由……限定  
-   prov:qualifiedAttribution ^(op)
-   prov:Attribution

PROV-DM 术语  
attribution

### (7) 属性：prov:startedAtTime ^(dp)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#startedAtTime

**定义**

开始（start）是活动被视为由某个实体（称为触发器，trigger）启动的时刻。活动在其开始之前不存在。涉及某活动的任何使用、生成或失效都发生在该活动的开始之后。一个开始可以引用触发该活动的触发器实体，也可以引用生成该触发器的活动（称为启动者，starter）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:geneSequencing
   a prov:Activity;
   prov:startedAtTime "2012-04-25T01:30:00Z"^^xsd:dateTime;
   prov:used              :drosophilaSample-84;
   prov:wasAssociatedWith :lab-technician-GH-32;
   prov:endedAtTime   "2012-04-25T03:40:00Z"^^xsd:dateTime;
.

:drosophilaSample-84  a prov:Entity .
:lab-technician-GH-32 a prov:Agent .
```

注释：活动开始的时刻。另见 prov:endedAtTime。

有定义域  
-   prov:Activity

有值域  
-   http://www.w3.org/2001/XMLSchema#dateTime

可由……限定  
-   prov:Start
-   prov:atTime ^(dp)

PROV-DM 术语  
Start

### (8) 属性：prov:used ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#used

**定义**

使用（usage）是一项活动开始利用某实体。在使用之前，该活动尚未开始利用此实体，也不可能受到该实体的影响。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:sortActivity
   a prov:Activity;
   prov:atTime     "2011-07-16T01:52:02Z"^^xsd:dateTime;
   prov:used       :datasetA;
   prov:generated  :datasetB;
.

:datasetA a prov:Entity.
:datasetB a prov:Entity.

# See qualified Usage for example on how the role of :datasetA can be described for this Activity
```

注释：被该 prov:Activity 使用的 prov:Entity。例如，:baking prov:used :spoon, :egg, :oven。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Entity

可由……限定  
-   prov:Usage
-   prov:qualifiedUsage ^(op)

PROV-DM 术语  
Usage

### (9) 属性：prov:wasInformedBy ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#wasInformedBy

**定义**

通信（communication）是两个活动之间通过某个实体进行的交换，其中一个活动使用另一个活动生成的实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:writing-celebrity-gossip 
   a prov:Activity;
   prov:wasInformedBy :voicemail-interception;
.

:voicemail-interception a prov:Activity .
```

注释：活动 a2 依赖或被告知于另一个活动 a1，其方式是经由某个未指明的实体，该实体由 a1 生成并被 a2 使用。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Activity

可由……限定  
-   prov:Communication
-   prov:qualifiedCommunication ^(op)

PROV-DM 术语  
Communication

### (10) 属性：prov:endedAtTime ^(dp)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#endedAtTime

**定义**

结束（end）是活动被视为由某个实体（称为触发器，trigger）终止的时刻。活动在其结束之后不复存在。涉及某活动的任何使用、生成或失效都发生在该活动的结束之前。一个结束可以引用终止该活动的触发器实体，也可以引用生成该触发器的活动（称为结束者，ender）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:geneSequencing
   a prov:Activity;
   prov:startedAtTime "2012-04-25T01:30:00Z"^^xsd:dateTime;
   prov:used              :drosophilaSample-84;
   prov:wasAssociatedWith :lab-technician-GH-32;
   prov:endedAtTime   "2012-04-25T03:40:00Z"^^xsd:dateTime;
.

:drosophilaSample-84  a prov:Entity .
:lab-technician-GH-32 a prov:Agent .
```

注释：活动结束的时刻。另见 prov:startedAtTime。

有定义域  
-   prov:Activity

有值域  
-   http://www.w3.org/2001/XMLSchema#dateTime

可由……限定  
-   prov:End
-   prov:atTime ^(dp)

PROV-DM 术语  
End

### (11) 属性：prov:wasAssociatedWith ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#wasAssociatedWith

**定义**

活动关联（activity association）是把某活动的责任指派给一个代理，表明该代理在该活动中扮演了角色。它还允许指定一个计划，即代理在此活动情境中为达成某些目标所打算采用的计划。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating
   a prov:Activity; 
   prov:wasAssociatedWith :derek;
.

:derek a prov:Person, prov:Agent, prov:Entity .
```

注释：对该 prov:Activity 的发生负有一定（未指明的）责任的 prov:Agent。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Agent

可由……限定  
-   prov:Association
-   prov:qualifiedAssociation ^(op)

PROV-DM 术语  
Association

### (12) 属性：prov:actedOnBehalfOf ^(op)  返回起点属性

**IRI：** http://www.w3.org/ns/prov#actedOnBehalfOf

**定义**

委托（delegation）是向一个代理（由其自身或另一代理）指派权限和责任，令其作为受托人或代表执行某项特定活动，而被其代表行事的代理仍对委托工作的结果保留部分责任。例如，一个学生代表其导师行事，导师代表系主任行事，系主任代表大学行事；所有这些代理都以某种方式对所发生的活动负有责任，但我们并不明确指出谁承担责任以及承担到何种程度。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:derek
   a prov:Agent;
   foaf:givenName "Derek"^^xsd:string;
   foaf:mbox      <mailto:derek@example.org>;
   prov:actedOnBehalfOf :national_newspaper_inc; 
.

:national_newspaper_inc 
   a prov:Agent, prov:Organization;
   foaf:name "National Newspaper, Inc.";
.
```

注释：一个用于表达代理对另一代理之责任关系（accountability）的对象属性。从属代理在实际活动中代表负责的代理行事。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Agent

有值域  
-   prov:Agent

可由……限定  
-   prov:Delegation
-   prov:qualifiedDelegation ^(op)

PROV-DM 术语  
delegation
### 4.2 扩展术语

用于描述起点类之间关系的补充术语已在第 3.2 节中讨论。

-   prov:Collection
-   prov:EmptyCollection
-   prov:Bundle
-   prov:Person
-   prov:SoftwareAgent
-   prov:Organization
-   prov:Location

-   prov:alternateOf
-   prov:specializationOf
-   prov:generatedAtTime
-   prov:hadPrimarySource
-   prov:value
-   prov:wasQuotedFrom
-   prov:wasRevisionOf
-   prov:invalidatedAtTime
-   prov:wasInvalidatedBy
-   prov:hadMember
-   prov:wasStartedBy
-   prov:wasEndedBy
-   prov:invalidated
-   prov:influenced
-   prov:atLocation
-   prov:generated

### (13) 类：prov:Collection  返回扩展类

**IRI：** http://www.w3.org/ns/prov#Collection

**定义**

集合（collection）是这样的实体：它为若干组成成分提供某种结构，而这些组成成分本身也是实体。这些组成成分被称为集合的成员。

**示例**

```
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix ex:      <http://example.com/ontology#> .
@prefix :        <http://example.com/> .

:todays-us-supreme-court
   a prov:Collection, :RobertsCourt;

   prov:qualifiedGeneration [
      a prov:Generation;
      
      # The generation is being qualified to be imprecise;
      # prov:generatedAtTime and prov:atTime specify exact instants in time.
      dcterms:date "2012"^^xsd:gYear; 
   ];                                 

   prov:hadMember
      <http://dbpedia.org/resource/John_Glover_Roberts,_Jr.>,
      <http://dbpedia.org/resource/Antonin_Scalia>, 
      <http://dbpedia.org/resource/Anthony_Kennedy>, 
      <http://dbpedia.org/resource/Clarence_Thomas>, 
      <http://dbpedia.org/resource/Ruth_Bader_Ginsburg>,
      <http://dbpedia.org/resource/Stephen_Breyer>,     
      <http://dbpedia.org/resource/Samuel_Alito>,      
      <http://dbpedia.org/resource/Sonia_Sotomayor>,  
      <http://dbpedia.org/resource/Elena_Kagan>;   

   prov:wasDerivedFrom :the-first-us-supreme-court;

   dcterms:description :copied-string;
.

:copied-string
   a prov:Entity;
   prov:value """2010–present: A. Scalia A. Kennedy C. Thomas R.B. Ginsburg 
                 S. Breyer S. Alito S. Sotomayor E. Kagan""";
   prov:wasQuotedFrom :page-by-composition;
.

:page-by-seat
   a prov:Entity, ex:WikipediaPage;
   prov:specializationOf <http://purl.org/twc/page/wikipedia/us-supreme-court-by-seat>;
   prov:generatedAtTime "2011-08-31T12:51:00"^^xsd:dateTime;
.

:page-by-composition
   a prov:Entity, ex:WikipediaPage;
   prov:specializationOf <http://purl.org/twc/page/wikipedia/us-supreme-court-by-composition>;
   prov:generatedAtTime "2012-05-16T14:33:00"^^xsd:dateTime;
.
```

是……的子类  
prov:Entity

描述时可用属性：

prov:hadMember ^(op)

有子类  
prov:EmptyCollection

PROV-DM 术语  
collection

### (14) 类：prov:EmptyCollection  返回扩展类

**IRI：** http://www.w3.org/ns/prov#EmptyCollection

**定义**

空集合（empty collection）是没有成员的集合。

**示例**

```
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.org/> .

:c a prov:EmptyCollection . # The collection is believed to not contain members.
```

是……的子类  
prov:Collection

描述时可用属性：

prov:hadMember ^(op)

### (15) 类：prov:Bundle  返回扩展类

**IRI：** http://www.w3.org/ns/prov#Bundle

**定义**

包（bundle）是一个具名的溯源描述集合，它本身也是实体，因而允许表达溯源的溯源。

**示例**

```
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix my:      <http://example.com/my#> .
@prefix :        <http://example.com/#> .
@base <http://www.example.com/example.ttl> .

<> # A provenance file located at http://www.example.com/example.ttl
   a prov:Bundle;
   prov:generatedAtTime "2012-05-24T09:30:00"^^xsd:dateTime;
   prov:wasAttributedTo :bob;
.

:report1
   a my:Report, prov:Entity;
   my:version "1";
   prov:generatedAtTime "2012-05-24T01:00:00"^^xsd:dateTime;
   prov:wasAttributedTo :bob;
.
```

注意，存在一些种类的包（例如手写信件、录音等）不用 PROV-O 表达，但仍然可以被 PROV-O 描述。

是……的子类  
prov:Entity

PROV-DM 术语  
bundle-entity

### (16) 类：prov:Person  返回扩展类

**IRI：** http://www.w3.org/ns/prov#Person

**定义**

人（Person）类代理即自然人。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix :     <http://example.com/> .

<http://dbpedia.org/resource/Pablo_Picasso>
   a prov:Person, prov:Agent;
   foaf:depiction <http://upload.wikimedia.org/wikipedia/commons/9/98/Pablo_picasso_1.jpg>;
.
```

是……的子类  
prov:Agent

描述时可用属性：

prov:qualifiedDelegation ^(op)，prov:actedOnBehalfOf ^(op)

PROV-DM 术语  
agent

### (17) 类：prov:SoftwareAgent  返回扩展类

**IRI：** http://www.w3.org/ns/prov#SoftwareAgent

**定义**

软件代理（software agent）是正在运行的软件。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# Googlebot is Google's web crawling bot; 
# it can initiate and participate in web-crawling activities.

:googlebot
   a prov:SoftwareAgent;
   rdfs:label "Googlebot"^^xsd:string;
.
```

是……的子类  
prov:Agent

描述时可用属性：

prov:qualifiedDelegation ^(op)，prov:actedOnBehalfOf ^(op)

PROV-DM 术语  
agent

### (18) 类：prov:Organization  返回扩展类

**IRI：** http://www.w3.org/ns/prov#Organization

**定义**

组织（organization）是诸如公司、社团等社会性或法律性机构。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix :     <http://example.com/> .

:W3C 
   a prov:Agent, prov:Organization;
   foaf:name "World Wide Web Consortium";
. 
```

是……的子类  
prov:Agent

描述时可用属性：

prov:qualifiedDelegation ^(op)，prov:actedOnBehalfOf ^(op)

PROV-DM 术语  
agent

### (19) 类：prov:Location  返回扩展类

**IRI：** http://www.w3.org/ns/prov#Location

**定义**

位置（location）可以是可标识的地理位置（ISO 19112），但也可以是非地理位置，例如目录、行或列。因此，位置有多种表达方式，例如通过坐标、地址、地标等。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix :     <http://example.com/> .

# A Location can be a path or a geographical location.

:post9821 
   a prov:Entity, sioc:Post;   
   prov:wasGeneratedBy :publicationActivity1123;
   prov:atLocation     :more-crime-happens-in-cities;
   prov:qualifiedGeneration [
      a prov:Generation;
      prov:activity    :publicationActivity1123;
      prov:atTime     "2011-07-16T01:52:02Z"^^xsd:dateTime; 
      prov:atLocation <http://dbpedia.org/resource/Madrid>;
   ];
.

:publicationActivity1123      a prov:Activity.
:more-crime-happens-in-cities a prov:Location.
<http://dbpedia.org/resource/Madrid> a prov:Location. 
```

作为值域出现于  
prov:atLocation ^(op)

PROV-DM 术语  
attribute-location

### (20) 属性：prov:alternateOf ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#alternateOf

**定义**

两个备选（alternate）实体呈现同一事物的不同方面。这些方面可以相同也可以不同，备选实体在时间上可以重叠也可以不重叠。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bbc a prov:Agent .

:london_forecast_0412 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
   prov:wasGeneratedBy [
      a prov:Activity;
      prov:endedAtTime "2012-04-12T00:00:00-04:00"^^xsd:dateTime;
   ];
   prov:alternateOf :london_forecast_0413;
.

:london_forecast_0413 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
   prov:wasGeneratedBy [
      a prov:Activity;
      prov:endedAtTime "2012-04-13T00:00:00-04:00"^^xsd:dateTime;
   ];
   prov:alternateOf :london_forecast_0412;
.

## :london_forecast_0412 and :london_forecast_0413 are both 
## specialization of the more general entity :london_forecast

:london_forecast 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
.

:london_forecast_0412
   prov:specializationOf :london_forecast;
.
:london_forecast_0413
   prov:specializationOf :london_forecast;
.
```

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

有子属性  
-   prov:specializationOf

PROV-DM 术语  
alternate

### (21) 属性：prov:specializationOf ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#specializationOf

**定义**

作为另一实体之特化（specialization）的实体共享后者的全部方面，并额外呈现与后者相同的那个事物的更具体方面。特别地，被特化实体的生命周期包含其任何特化实体的生命周期。方面的例子包括时间段、抽象层次以及与实体相关联的情境。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:london_forecast_0412 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
   prov:wasGeneratedBy [
      a prov:Activity;
      prov:endedAtTime "2012-04-12T00:00:00-04:00"^^xsd:dateTime;
   ];
.

:london_forecast_0413 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
   prov:wasGeneratedBy [
      a prov:Activity;
      prov:endedAtTime "2012-04-13T00:00:00-04:00"^^xsd:dateTime;
   ];
.

:london_forecast 
   a prov:Entity;
   prov:wasAttributedTo :bbc;
.

## :london_forecast_0412 and :london_forecast_0413 are both 
## specialization of the more general entity :london_forecast

:london_forecast_0412  
   prov:alternateOf      :london_forecast_0413;
   prov:specializationOf :london_forecast;
.
```

有超属性  
-   prov:alternateOf ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

PROV-DM 术语  
specialization

### (22) 属性：prov:generatedAtTime ^(dp)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#generatedAtTime

**定义**

生成是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# A widget was generated 1:35:23 PM on April 3, 2012 UTC

:widget-789532
   a prov:Entity;
   prov:generatedAtTime "2012-04-03T13:35:23Z"^^xsd:dateTime;
.

# The above statement is equivalent to:
# :widget-789532 prov:qualifiedGeneration [ prov:atTime "2012-04-03T13:35:23Z"^^xsd:dateTime ] .
```

注释：实体被完全创建并可使用的时刻。

有定义域  
-   prov:Entity

有值域  
-   http://www.w3.org/2001/XMLSchema#dateTime

可由……限定  
-   prov:Generation
-   prov:atTime ^(dp)

PROV-DM 术语  
Generation

### (23) 属性：prov:hadPrimarySource ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#hadPrimarySource

**定义**

某主题的一手来源（primary source）指在研究该主题之时，由对该主题有直接经验和知识的代理所生产的某物，且未受益于事后认识。由于一手来源的直接性，它们以无法通过二手来源之过滤的方式"为自己发声"。因此，二手来源引用其所派生自的一手来源十分重要，这样才能考察其可靠性。一手来源关系是二级材料派生自其一级来源这一派生关系的特例。人们认识到，一手来源的判定可能取决于解释，应当按照应用领域内公认的行业惯例来进行。

**示例**

```
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix foaf:    <http://xmlns.com/foaf/0.1/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix lang:    <http://lexvo.org/id/iso639-3/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix frbr:    <http://purl.org/vocab/frbr/core#> .
@prefix :        <http://example.com/> .

## Having an primary source is a particular case of derivation.

<http://www.gutenberg.org/ebooks/996>
   a prov:Entity, frbr:Work;
   dcterms:title          "Don Quixote";
   prov:wasAttributedTo   :ormsby;
   dcterms:language       lang:eng;
   prov:hadPrimarySource <http://cultura.linkeddata.es/BNE/resource/C1001/XX2197892>;
.

#### The English version book is a translation that is based on the original Spanish book

<http://cultura.linkeddata.es/BNE/resource/C1001/XX2197892>
    a prov:Entity, frbr:Work;
    prov:wasAttributedTo :cervantes;
    dcterms:language     lang:spa;
.

:cervantes
   a prov:Person;
   foaf:name "Miguel de Cervantes";
.

:ormsby
   a prov:Person;
   foaf:name "John Ormsby";
.
```

有超属性  
-   prov:wasDerivedFrom ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

可由……限定  
-   prov:qualifiedPrimarySource ^(op)
-   prov:PrimarySource

PROV-DM 术语  
primary-source

### (24) 属性：prov:value ^(dp)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#value

**定义**

提供一个作为实体直接表示的值。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:copied-string
   a prov:Entity;
   prov:value 
      """2010–present: A. Scalia A. Kennedy C. Thomas R.B. Ginsburg 
         S. Breyer S. Alito S. Sotomayor E. Kagan""";
   prov:wasQuotedFrom 
      <http://purl.org/twc/page/wikipedia/us-supreme-court-by-composition>;
.
```

有定义域  
-   prov:Entity

PROV-DM 术语  
attribute-value

### (25) 属性：prov:wasQuotedFrom ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#wasQuotedFrom

**定义**

引文（quotation）是某人（可能是也可能不是原作者）对某一实体（如文本或图像）的部分或全部的重复。引文是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bl-dagstuhl
   a prov:Entity;

   prov:value """During the workshop, it became clear to me that the consensus
   based models (which are often graphical in nature) can not only be
   formalized but also be directly connected to these database focused
   formalizations. I just needed to get over the differences in syntax.
   This could imply that we could have nice way to trace provenance across
   systems and through databases and be able to understand the
   mathematical properties of this interconnection.""";

   prov:wasQuotedFrom <http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>;
.

<http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>
   a prov:Entity;
.
```

注释：一个实体通过复制或"引用"某一原实体的部分或全部而派生自该原实体。

有超属性  
-   prov:wasDerivedFrom ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

可由……限定  
-   prov:qualifiedQuotation ^(op)
-   prov:Quotation

PROV-DM 术语  
quotation

### (26) 属性：prov:wasRevisionOf ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#wasRevisionOf

**定义**

修订（revision）是这样一种派生：其结果实体是某个原始实体的修订版本。这里的含义是，结果实体包含来自原始实体的实质性内容。修订是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix :     <http://example.com/> .

:post9821v1
   a prov:Entity, sioc:Post;
   prov:wasRevisionOf :post9821;
   rdfs:comment ":post9821v1 is a post, which is a revision of the original post :post9821.";
.    
```

注释：修订是把一个实体修改为一个修订版本的派生。

有超属性  
-   prov:wasDerivedFrom ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Entity

可由……限定  
-   prov:Revision
-   prov:qualifiedRevision ^(op)

PROV-DM 术语  
revision

### (27) 属性：prov:invalidatedAtTime ^(dp)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#invalidatedAtTime

**定义**

失效（invalidation）是一项活动开始破坏、终止或使某个既有实体到期。该实体在失效之后不再可用（也不能进一步失效）。实体的任何生成或使用都先于其失效。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/ontology#> .
@prefix :     <http://example.com/> .

:the-Painter 
   a prov:Entity, ex:Painting;
   rdfs:label "Le Peintre"@fr, "The Painter"@en;
   prov:wasAttributedTo <http://dbpedia.org/resource/Pablo_Picasso>;
   prov:invalidatedAtTime "1998-09-02T01:31:00Z"^^xsd:dateTime;
.
```

注释：实体失效（即不再可用）的时刻。

有定义域  
-   prov:Entity

有值域  
-   http://www.w3.org/2001/XMLSchema#dateTime

可由……限定  
-   prov:Invalidation
-   prov:atTime ^(dp)

PROV-DM 术语  
Invalidation

### (28) 属性：prov:wasInvalidatedBy ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#wasInvalidatedBy

**定义**

失效是一项活动开始破坏、终止或使某个既有实体到期。该实体在失效之后不再可用（也不能进一步失效）。实体的任何生成或使用都先于其失效。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix :     <http://example.com/> .

:the-Painter 
   a prov:Entity, :Painting;
   rdfs:label "Le Peintre"@fr, "The Painter"@en;
   prov:wasAttributedTo <http://dbpedia.org/resource/Pablo_Picasso>;
   prov:wasInvalidatedBy :Swissair_Flight_111_crash; #The painting was destroyed in an airplane crash
.

<http://dbpedia.org/resource/Pablo_Picasso> 
   a prov:Agent;
   foaf:depiction <http://upload.wikimedia.org/wikipedia/commons/9/98/Pablo_picasso_1.jpg>;
.

:Swissair_Flight_111_crash 
   a prov:Activity;
   prov:used <http://dbpedia.org/resource/Swissair_Flight_111>;
.
```

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Activity

可由……限定  
-   prov:Invalidation
-   prov:qualifiedInvalidation ^(op)

PROV-DM 术语  
Invalidation

### (29) 属性：prov:hadMember ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#hadMember

**定义**

集合是这样的实体：它为若干组成成分提供某种结构，而这些组成成分本身也是实体。这些组成成分被称为集合的成员。

**示例**

```
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix ex:      <http://example.com/ontology#> .
@prefix :        <http://example.com/> .

:todays-us-supreme-court
   a prov:Collection, ex:RobertsCourt;
   dcterms:description [
      a prov:Entity;
      prov:value """2010–present: A. Scalia A. Kennedy C. Thomas R.B. Ginsburg S. 
                  Breyer S. Alito S. Sotomayor E. Kagan""";
      prov:wasQuotedFrom :page-by-composition;
   ];
   prov:qualifiedGeneration [
      a prov:Generation;
      
      # Since we need to be imprecise, we can't use prov:generatedAtTime or prov:atTime
      dcterms:date "2012"^^xsd:gYear;
   ];

   prov:wasDerivedFrom :the-first-us-supreme-court;

   prov:hadMember
      <http://dbpedia.org/resource/John_Glover_Roberts,_Jr.>,
      <http://dbpedia.org/resource/Antonin_Scalia>, 
      <http://dbpedia.org/resource/Anthony_Kennedy>, 
      <http://dbpedia.org/resource/Clarence_Thomas>, 
      <http://dbpedia.org/resource/Ruth_Bader_Ginsburg>,
      <http://dbpedia.org/resource/Stephen_Breyer>,     
      <http://dbpedia.org/resource/Samuel_Alito>,      
      <http://dbpedia.org/resource/Sonia_Sotomayor>,  
      <http://dbpedia.org/resource/Elena_Kagan>;   
.

:page-by-seat
   a prov:Entity, ex:WikipediaPage;
   prov:specializationOf <http://purl.org/twc/page/wikipedia/us-supreme-court-by-seat>;
   prov:generatedAtTime "2011-08-31T12:51:00"^^xsd:dateTime;
.

:page-by-composition
   a prov:Entity, ex:WikipediaPage;
   prov:specializationOf <http://purl.org/twc/page/wikipedia/us-supreme-court-by-composition>;
   prov:generatedAtTime "2012-05-16T14:33:00"^^xsd:dateTime;
.
```

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Collection

有值域  
-   prov:Entity

PROV-DM 术语  
collection

### (30) 属性：prov:wasStartedBy ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#wasStartedBy

**定义**

开始是活动被视为由某个实体（称为触发器）启动的时刻。活动在其开始之前不存在。涉及某活动的任何使用、生成或失效都发生在该活动的开始之后。一个开始可以引用触发该活动的触发器实体，也可以引用生成该触发器的活动（称为启动者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# Use prov:qualifiedStart to see when and where the activity was started

:experiment
   a prov:Activity;
   prov:wasStartedBy :researcher;
.

:researcher a prov:Agent .
```

注释：开始是活动被视为已经启动的时刻。一个开始可以引用引发该活动的实体（称为触发器）。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Entity

可由……限定  
-   prov:Start
-   prov:qualifiedStart ^(op)

PROV-DM 术语  
Start

### (31) 属性：prov:wasEndedBy ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#wasEndedBy

**定义**

结束是活动被视为由某个实体（称为触发器）终止的时刻。活动在其结束之后不复存在。涉及某活动的任何使用、生成或失效都发生在该活动的结束之前。一个结束可以引用终止该活动的触发器实体，也可以引用生成该触发器的活动（称为结束者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:experiment 
   a prov:Activity;
   prov:wasEndedBy :inconsistentResult;
   prov:qualifiedEnd [
      a prov:End;
      prov:entity     :inconsistentResult;
      prov:atTime    "2011-07-16T01:52:02Z"^^xsd:dateTime;
      prov:atLocation :scienceLab_003;
   ];
.

:inconsistentResult a prov:Entity .
:scienceLab_003     a prov:Location .
```

注释：结束是活动被视为已经结束的时刻。一个结束可以引用终止该活动的实体（称为触发器）。

有超属性  
-   prov:wasInfluencedBy ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Entity

可由……限定  
-   prov:End
-   prov:qualifiedEnd ^(op)

PROV-DM 术语  
End

### (32) 属性：prov:invalidated ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#invalidated

**定义**

失效是一项活动开始破坏、终止或使某个既有实体到期。该实体在失效之后不再可用（也不能进一步失效）。实体的任何生成或使用都先于其失效。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix ex:   <http://example.com/ontology#> .
@prefix :     <http://example.com/> .

:swissair_Flight_111_crash 
   a prov:Activity;
   prov:used        <http://dbpedia.org/resource/Swissair_Flight_111>;
   prov:invalidated :the-Painter;
.

:the-Painter 
   a prov:Entity, ex:Painting;
   rdfs:label "Le Peintre"@fr, "The Painter"@en;
   prov:wasAttributedTo <http://dbpedia.org/resource/Pablo_Picasso>;
   
   # Inferred from prov:invalidated
   prov:wasInvalidatedBy :swissair_Flight_111_crash;   
.

<http://dbpedia.org/resource/Pablo_Picasso> 
   a prov:Agent;
   foaf:depiction <http://upload.wikimedia.org/wikipedia/commons/9/98/Pablo_picasso_1.jpg>;
.
```

有超属性  
-   prov:influenced ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Entity

有逆属性  
-   prov:wasInvalidatedBy

PROV-DM 术语  
Invalidation

### (33) 属性：prov:influenced ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#influenced

**定义**

影响（influence）是实体、活动或代理借助使用、开始、结束、生成、失效、通信、派生、归属、关联或委托，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix w3:   <http://example.com/w3/> .
@prefix tr:   <http://example.com/tech-report/> .
@prefix :     <http://example.com/> .

# prov:influenced is a top-level property that links any
# Entity, Activity, or Agent to any other 
# Entity, Activity, or Agent that it had an effect upon.

w3:Consortium 
   a prov:Agent;
   prov:influenced tr:WD-prov-dm-20111215;
.
```

有逆属性  
-   prov:wasInfluencedBy

有子属性  
-   prov:generated
-   prov:invalidated

PROV-DM 术语  
influence

### (34) 属性：prov:atLocation ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#atLocation

**定义**

位置可以是可标识的地理位置（ISO 19112），但也可以是非地理位置，例如目录、行或列。因此，位置有多种表达方式，例如通过坐标、地址、地标等。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix sioc: <http://rdfs.org/sioc/ns#> .
@prefix :     <http://example.com/> .

# A Location can be a path or a geographical location.

:post9821 
   a prov:Entity, sioc:Post;   
   prov:wasGeneratedBy :publicationActivity1123;
   prov:atLocation     :more-crime-happens-in-cities;
   prov:qualifiedGeneration [
      a prov:Generation;
      prov:activity    :publicationActivity1123;
      prov:atTime     "2011-07-16T01:52:02Z"^^xsd:dateTime; 
      prov:atLocation <http://dbpedia.org/resource/Madrid>;
   ];
.

:publicationActivity1123      a prov:Activity .
:more-crime-happens-in-cities        a prov:Location .
<http://dbpedia.org/resource/Madrid> a prov:Location .
```

注释：任何资源的位置。

注释：该属性具有多个 RDFS 定义域，以适配多个 OWL 子集。参见 PROV-O 的 OWL 子集（附录 A）。

有定义域  
-   prov:Activity 或 prov:Agent 或 prov:Entity 或 prov:InstantaneousEvent

有值域  
-   prov:Location

PROV-DM 术语  
attribute-location

### (35) 属性：prov:generated ^(op)  返回扩展属性

**IRI：** http://www.w3.org/ns/prov#generated

**定义**

生成是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:proteinDigestion
   a prov:Activity;
   prov:generated :peptideSample1;
.

:peptideSample1 a prov:Entity .
```

有超属性  
-   prov:influenced ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Entity

有逆属性  
-   prov:wasGeneratedBy

PROV-DM 术语  
Generation
### 4.3 限定术语

用于限定起点属性和扩展属性的术语已在第 3.3 节中讨论。

-   prov:Influence
-   prov:EntityInfluence
-   prov:Usage
-   prov:Start
-   prov:End
-   prov:Derivation
-   prov:PrimarySource
-   prov:Quotation
-   prov:Revision
-   prov:ActivityInfluence
-   prov:Generation
-   prov:Communication
-   prov:Invalidation
-   prov:AgentInfluence
-   prov:Attribution
-   prov:Association
-   prov:Plan
-   prov:Delegation
-   prov:InstantaneousEvent
-   prov:Role

-   prov:wasInfluencedBy
-   prov:qualifiedInfluence
-   prov:qualifiedGeneration
-   prov:qualifiedDerivation
-   prov:qualifiedPrimarySource
-   prov:qualifiedQuotation
-   prov:qualifiedRevision
-   prov:qualifiedAttribution
-   prov:qualifiedInvalidation
-   prov:qualifiedStart
-   prov:qualifiedUsage
-   prov:qualifiedCommunication
-   prov:qualifiedAssociation
-   prov:qualifiedEnd
-   prov:qualifiedDelegation
-   prov:influencer
-   prov:entity
-   prov:hadUsage
-   prov:hadGeneration
-   prov:activity
-   prov:agent
-   prov:hadPlan
-   prov:hadActivity
-   prov:atTime
-   prov:hadRole

### (36) 类：prov:Influence  返回限定类

**IRI：** http://www.w3.org/ns/prov#Influence

**定义**

影响是实体、活动或代理借助使用、开始、结束、生成、失效、通信、派生、归属、关联或委托，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix my:   <http://example.com/ontology#> .
@prefix :     <http://example.com/> .

# Although a domain extension (e.g. ':wasConductedBy') is not defined by PROV-O,
# the relation between a surgery and an agent can still be qualified
# by reusing prov:Influence and one of its three subclasses 
# (depending on the type of influencer):
# AgentInfluence, EntityInfluence, and ActivityInfluence.

my:wasConductedBy rdfs:subPropertyOf prov:wasAssociatedWith .

:conductingSurgery_1
   a prov:Activity;
   
   # This unqualified influence is unknown in PROV, 
   # but would be a subproperty of wasAssociatedWith.
   my:wasConductedBy :bob;     
   
   # Even though PROV systems do not understand my:wasConductedBy, 
   prov:qualifiedAssociation [ 
      # they can recognize that the unknown relation 
      # is being qualified with a prov:hadRole.
      a prov:Association,     
        prov:AgentInfluence,   # Inferred
        prov:Influence;        # Inferred
      prov:agent   :bob;       # The object of my:wasConductedBy
      prov:hadRole my:surgeon;
   ];
.

:bob       a prov:Agent .
my:surgeon a prov:Role .
```

由于 prov:Influence 是一个宽泛的关系，在适用时应当使用其最特化的子类（如 prov:Communication、prov:Delegation、prov:End、prov:Revision 等）。

prov:Influence 的一个实例为从某个受影响的活动、实体或代理到施加影响的活动、实体或代理的二元 prov:wasInfluencedBy 关系提供附加描述。例如：:stomach_ache prov:wasInfluencedBy :spoon; prov:qualifiedInfluence [ a prov:Influence; prov:entity :spoon; :foo :bar ]。由于 prov:Influence 是宽泛关系，在适用时应使用更具体的关系（Communication、Delegation、End 等）。

描述时可用属性：

prov:influencer ^(op)，prov:hadRole ^(op)，prov:hadActivity ^(op)

作为值域出现于

prov:qualifiedInfluence ^(op)

有子类

prov:ActivityInfluence，prov:AgentInfluence，prov:EntityInfluence

限定

prov:wasInfluencedBy ^(op)

PROV-DM 术语

influence

### (37) 类：prov:EntityInfluence  返回限定类

**IRI：** http://www.w3.org/ns/prov#EntityInfluence

**定义（编辑性）**

EntityInfluence（实体影响）是实体借助使用、开始、结束、派生或其他方式，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:sortActivity
   a prov:Activity;
   prov:used :rawData;
   prov:qualifiedUsage [
      a prov:Usage, 
        prov:EntityInfluence; ## Instances of Start, End, Usage, Derivation, and Invalidation
      prov:entity  :datasetA; ## qualify the influenced of an Entity (cited by prov:entity).
      prov:hadRole :inputToBeSorted;
   ];
   prov:generated :sortedData;
.

:rawData    a prov:Entity .
:sortedData a prov:Entity .
```

EntityInfluence 为实体对任何其他种类资源的二元影响关系提供附加描述。EntityInfluence 的实例使用 prov:entity 属性引用施加影响的实体。

不建议在不进一步断言其更特化子类之一的情况下断言 EntityInfluence 这一类型。

是……的子类

prov:Influence

描述时可用属性：

prov:entity ^(op)

prov:hadRole ^(op)，prov:influencer ^(op)，prov:hadActivity ^(op)

有子类

prov:End，prov:Start，prov:Usage，prov:Derivation

### (38) 类：prov:Usage  返回限定类

**IRI：** http://www.w3.org/ns/prov#Usage

**定义**

使用是一项活动开始利用某实体。在使用之前，该活动尚未开始利用此实体，也不可能受到该实体的影响。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:sortActivity 
   a prov:Activity;
   prov:startedAtTime  "2011-07-16T01:52:02Z"^^xsd:dateTime; 
   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity    :datasetA;         ## The entity used by the prov:Usage
      prov:hadRole   :inputToBeSorted;  ## the role of the entity in this prov:Usage        
   ];
   prov:generated :datasetB;
.

:datasetA        a prov:Entity .
:datasetB        a prov:Entity .
:inputToBeSorted a prov:Role .

## The role of :datasetA cannot be expressed using only starting-point terms:

:sortActivity
   a prov:Activity;
   prov:startedAtTime     "2011-07-16T01:52:02Z"^^xsd:dateTime;
   prov:used       :datasetA;
   prov:generated  :datasetB;
.
```

prov:Usage 的一个实例为从某个 prov:Activity 到它所使用的 prov:Entity 的二元 prov:used 关系提供附加描述。例如：:keynote prov:used :podium; prov:qualifiedUsage [ a prov:Usage; prov:entity :podium; :foo :bar ]。

是……的子类

prov:InstantaneousEvent，prov:EntityInfluence

描述时可用属性：

prov:atTime ^(dp)，prov:entity ^(op)

作为值域出现于

prov:hadUsage ^(op)　prov:qualifiedUsage ^(op)

限定

prov:used ^(op)

PROV-DM 术语

Usage

### (39) 类：prov:Start  返回限定类

**IRI：** http://www.w3.org/ns/prov#Start

**定义**

开始是活动被视为由某个实体（称为触发器）启动的时刻。活动在其开始之前不存在。涉及某活动的任何使用、生成或失效都发生在该活动的开始之后。一个开始可以引用触发该活动的触发器实体，也可以引用生成该触发器的活动（称为启动者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

### Start can be used to qualify wasStartedBy with time and location information.
### In this example, a consistency checking activity is started by the update of a data record.

:consistency_checking
   a prov:Activity;
   prov:wasStartedBy :updated_data_record;
   prov:qualifiedStart [
      a prov:Start;
      prov:entity       :updated_data_record;
      prov:atTime       "2011-07-06T01:48:36Z"^^xsd:dateTime;
      prov:atLocation   :scienceLab_003;
      prov:hadActivity  :syntax_checking;
   ];
.

:updated_data_record a prov:Entity .

### There is an explicit process of checking the syntax of the updated data record

:syntax_checking
   a   prov:Activity ;
   prov:startedAtTime      "2011-07-06T01:48:36Z"^^xsd:dateTime;
   prov:endedAtTime        "2011-07-06T02:12:36Z"^^xsd:dateTime;
   prov:wasAssociatedWith  :syntax_checker ;
.

:syntax_checker   a   prov:SoftwareAgent .
```

prov:Start 的一个实例为从某个被启动的 prov:Activity 到启动它的 prov:Entity 的二元 prov:wasStartedBy 关系提供附加描述。例如：:foot_race prov:wasStartedBy :bang; prov:qualifiedStart [ a prov:Start; prov:entity :bang; :foo :bar; prov:atTime '2012-03-09T08:05:08-05:00'^^xsd:dateTime ]。

是……的子类

prov:InstantaneousEvent，prov:EntityInfluence

描述时可用属性：

prov:hadActivity ^(op)

prov:atTime ^(dp)，prov:entity ^(op)

作为值域出现于

prov:qualifiedStart ^(op)

限定

prov:wasStartedBy ^(op)

PROV-DM 术语

Start

### (40) 类：prov:End  返回限定类

**IRI：** http://www.w3.org/ns/prov#End

**定义**

结束是活动被视为由某个实体（称为触发器）终止的时刻。活动在其结束之后不复存在。涉及某活动的任何使用、生成或失效都发生在该活动的结束之前。一个结束可以引用终止该活动的触发器实体，也可以引用生成该触发器的活动（称为结束者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

### End can be used to qualify wasEndedBy with time and location information.
### In this example, an experiment is stopped because an intermediate inconsitent resul.

:experiment 
   a prov:Activity;
   prov:wasEndedBy :inconsistentResult;
   prov:qualifiedEnd [
      a prov:End;
      prov:entity       :inconsistentResult;
      prov:atTime       "2011-07-16T01:52:02Z"^^xsd:dateTime;
      prov:atLocation   :scienceLab_003;
      prov:hadActivity  :analyse_intermediate_result ; 
   ];
.
    
:inconsistentResult a prov:Entity .

### An implicit process analyzes the intermediate result to confirm its expected consistency

analyse_intermediate_result
   a   prov:Activity ;
   prov:startedAtTime   "2011-07-15T12:52:02Z"^^xsd:dateTime;
   prov:endedAtTime     "2011-07-16T01:52:02Z"^^xsd:dateTime;
.
```

prov:End 的一个实例为从某个被结束的 prov:Activity 到结束它的 prov:Entity 的二元 prov:wasEndedBy 关系提供附加描述。例如：:ball_game prov:wasEndedBy :buzzer; prov:qualifiedEnd [ a prov:End; prov:entity :buzzer; :foo :bar; prov:atTime '2012-03-09T08:05:08-05:00'^^xsd:dateTime ]。

是……的子类

prov:InstantaneousEvent，prov:EntityInfluence

描述时可用属性：

prov:hadActivity ^(op)

prov:atTime ^(dp)，prov:entity ^(op)

作为值域出现于

prov:qualifiedEnd ^(op)

限定

prov:wasEndedBy ^(op)

PROV-DM 术语

End

### (41) 类：prov:Derivation  返回限定类

**IRI：** http://www.w3.org/ns/prov#Derivation

**定义**

派生是一个实体到另一个实体的转换、对某实体的更新并产生新实体，或基于某个在先实体构造新实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# The simplest (and least detailed) form of derivation.
:bar_chart 
   a prov:Entity;
   prov:wasDerivedFrom :aggregatedByRegions;  
.

# The simple form can be accompanied by a qualified form:
# which provides more details about how :bar_chart was 
# derived from :aggregatedRegions.

:bar_chart
   a prov:Entity;
   
   prov:wasDerivedFrom :aggregatedByRegions;  
   prov:qualifiedDerivation [                  
      a prov:Derivation;                      
      prov:entity      :aggregatedByRegions;  
                              
      # Derivations can cite the influencing Activity in doing the derivation.
      prov:hadActivity   :create_the_chart;

      # They can also cite the Usage and Generation that the Activity 
      # performed to generate :bar_chart.
      prov:hadUsage      :data_loading;
      prov:hadGeneration :plot_the_chart;
   ];
.

### The process during which the chart was created, from loading the data to the software, to process the data and plot the chart.
### Additional metadata was recorded, like when it started (before the usage), ended (after the generation of the chart) and who was associated with it.

:create_the_chart 
   a prov:Activity;
   prov:wasAssociatedWith :derek;
   prov:startedAtTime "2012-04-03T00:00:00Z"^^xsd:dateTime;
   prov:endedAtTime "2012-04-03T00:00:10Z"^^xsd:dateTime;
.

### The final chart was plotted

:plot_the_chart
   a prov:Generation, prov:InstantaneousEvent;
   prov:atTime "2012-04-03T00:00:01Z"^^xsd:dateTime;
.

### The data was getting used to create the chart

:data_loading
   a prov:Usage;
   prov:atTime "2012-04-03T00:00:00Z"^^xsd:dateTime;
.
```

如果适用，应当断言 prov:Derivation 更具体的形式（即 prov:Revision、prov:Quotation、prov:PrimarySource）。

prov:Derivation 的一个实例为从某个派生的 prov:Entity 到它所派生自的另一 prov:Entity 的二元 prov:wasDerivedFrom 关系提供附加描述。例如：:chewed_bubble_gum prov:wasDerivedFrom :unwrapped_bubble_gum; prov:qualifiedDerivation [ a prov:Derivation; prov:entity :unwrapped_bubble_gum; :foo :bar ]。

是……的子类

prov:EntityInfluence

描述时可用属性：

prov:hadUsage ^(op)，prov:hadGeneration ^(op)

prov:hadActivity ^(op)

prov:entity ^(op)

作为值域出现于

prov:qualifiedDerivation ^(op)

有子类

prov:Revision，prov:PrimarySource，prov:Quotation

限定

prov:wasDerivedFrom ^(op)

PROV-DM 术语

Derivation

### (42) 类：prov:PrimarySource  返回限定类

**IRI：** http://www.w3.org/ns/prov#PrimarySource

**定义**

某主题的一手来源指在研究该主题之时，由对该主题有直接经验和知识的代理所生产的某物，且未受益于事后认识。由于一手来源的直接性，它们以无法通过二手来源之过滤的方式"为自己发声"。因此，二手来源引用其所派生自的一手来源十分重要，这样才能考察其可靠性。一手来源关系是二级材料派生自其一级来源这一派生关系的特例。人们认识到，一手来源的判定可能取决于解释，应当按照应用领域内公认的行业惯例来进行。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:myPost 
   a prov:Entity;
   prov:hadPrimarySource :donQuixote;
   prov:qualifiedPrimarySource [
      a prov:PrimarySource;
      prov:entity :donQuixote;
      :confidenceValue "6"^^xsd:integer;
      rdfs:comment """Not sure if Don Quixote was the original source, 
                      so asserting a confidence value of 6 out of 10.""";
   ];
.

:donQuixote a prov:Entity.
```

prov:PrimarySource 的一个实例为从某个二级 prov:Entity 到更早的一级 prov:Entity 的二元 prov:hadPrimarySource 关系提供附加描述。例如：:blog prov:hadPrimarySource :newsArticle; prov:qualifiedPrimarySource [ a prov:PrimarySource; prov:entity :newsArticle; :foo :bar ]。

是……的子类

prov:Derivation

描述时可用属性：

prov:hadGeneration ^(op)，prov:hadUsage ^(op)

作为值域出现于

prov:qualifiedPrimarySource ^(op)

限定

prov:hadPrimarySource ^(op)

PROV-DM 术语

primary-source

### (43) 类：prov:Quotation  返回限定类

**IRI：** http://www.w3.org/ns/prov#Quotation

**定义**

引文是某人（可能是也可能不是原作者）对某一实体（如文本或图像）的部分或全部的重复。引文是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:dagstuhl-quote
   a prov:Entity;
   prov:value   "why would people record and share provenance in the first place?";
   prov:wasQuotedFrom <http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>;
   prov:qualifiedQuotation [
      a prov:Quotation;
      prov:entity     <http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>;
      ex:fromSection 2;
   ];
   prov:wasAttributedTo <http://data.semanticweb.org/person/luc-moreau>;
.

<http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop> 
   a prov:Entity;
   prov:wasAttributedTo <http://data.semanticweb.org/person/paul-groth>;
.

<http://data.semanticweb.org/person/luc-moreau> a prov:Person, prov:Agent .
<http://data.semanticweb.org/person/paul-groth> a prov:Person, prov:Agent .
```

prov:Quotation 的一个实例为从某个摘取的 prov:Entity 到更早、更大的 prov:Entity 的二元 prov:wasQuotedFrom 关系提供附加描述。例如：:here_is_looking_at_you_kid prov:wasQuotedFrom :casablanca_script; prov:qualifiedQuotation [ a prov:Quotation; prov:entity :casablanca_script; :foo :bar ]。

是……的子类

prov:Derivation

描述时可用属性：

prov:hadGeneration ^(op)，prov:hadUsage ^(op)

作为值域出现于

prov:qualifiedQuotation ^(op)

限定

prov:wasQuotedFrom ^(op)

PROV-DM 术语

quotation

### (44) 类：prov:Revision  返回限定类

**IRI：** http://www.w3.org/ns/prov#Revision

**定义**

修订是这样一种派生：其结果实体是某个原始实体的修订版本。这里的含义是，结果实体包含来自原始实体的实质性内容。修订是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:draft2 
   a prov:Entity;
   prov:wasRevisionOf    :draft1;
   prov:qualifiedRevision [
      a prov:Revision;
      prov:entity        :draft1;
      ex:peerReviewed     false;
   ];

   prov:wasAssociatedWith :edward;
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent          :edward;
      prov:hadRole        :editor;
   ];
.

:draft1 a prov:Entity .

:edward 
   a prov:Person, prov:Agent;
.
```

prov:Revision 的一个实例为从某个较新的 prov:Entity 到更早的 prov:Entity 的二元 prov:wasRevisionOf 关系提供附加描述。例如：:draft_2 prov:wasRevisionOf :draft_1; prov:qualifiedRevision [ a prov:Revision; prov:entity :draft_1; :foo :bar ]。

是……的子类

prov:Derivation

描述时可用属性：

prov:hadGeneration ^(op)，prov:hadUsage ^(op)

作为值域出现于

prov:qualifiedRevision ^(op)

限定

prov:wasRevisionOf ^(op)

PROV-DM 术语

revision

### (45) 类：prov:ActivityInfluence  返回限定类

**IRI：** http://www.w3.org/ns/prov#ActivityInfluence

**定义（编辑性）**

ActivityInfluence（活动影响）是活动借助生成、失效、通信或其他方式，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bar_chart 
   a prov:Entity;
   prov:wasGeneratedBy      :illustrating;
   prov:qualifiedGeneration :making-bar-chart;
. 

:making-bar-chart
   a prov:Generation, 
     prov:ActivityInfluence;  ## Instances of Generation, Invalidation and Communication qualify
   prov:activity :illustrating; ## the influence of an Activity (cited by prov:activity)
   rdfs:comment "Ended up with bar chart as line chart looked ugly."@en;
.

:illustrating a prov:Activity .
```

不建议在不进一步断言其更特化子类之一的情况下断言 ActivityInfluence 这一类型。

ActivityInfluence 为活动对任何其他种类资源的二元影响关系提供附加描述。ActivityInfluence 的实例使用 prov:activity 属性引用施加影响的活动。

是……的子类

prov:Influence

描述时可用属性：

prov:activity ^(op)

prov:hadRole ^(op)，prov:influencer ^(op)，prov:hadActivity ^(op)

有子类

prov:Generation，prov:Invalidation，prov:Communication

### (46) 类：prov:Generation  返回限定类

**IRI：** http://www.w3.org/ns/prov#Generation

**定义**

生成是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix bbc:  <http://www.bbc.co.uk/> .
@prefix eg:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:bbcNews2012-04-03 
   a prov:Entity, eg:DailyNews;
   rdfs:comment """The BBC news home page on 2012-04-03 contained a reference 
                   to a given news item, but the BBC news home page on 
                   the next day did not.""";

   prov:wasGeneratedBy :publishingActivity;
   prov:qualifiedGeneration [
      a prov:Generation, prov:InstantaneousEvent;
      prov:atTime "2012-04-03T00:00:01Z"^^xsd:dateTime;
      prov:activity :publishingActivity;
   ];
   prov:qualifiedInvalidation [
      a prov:Invalidation, prov:InstantaneousEvent;
      prov:atTime "2012-04-03T23:59:59Z"^^xsd:dateTime;
   ];
.

:publishingActivity 
   a prov:Activity;
.
```

prov:Generation 的一个实例为从一个被生成的 prov:Entity 到生成它的 prov:Activity 的二元 prov:wasGeneratedBy 关系提供附加描述。例如：:cake prov:wasGeneratedBy :baking; prov:qualifiedGeneration [ a prov:Generation; prov:activity :baking; :foo :bar ]。

是……的子类

prov:InstantaneousEvent，prov:ActivityInfluence

描述时可用属性：

prov:activity ^(op)，prov:atTime ^(dp)

作为值域出现于

prov:hadGeneration ^(op)　prov:qualifiedGeneration ^(op)

限定

prov:wasGeneratedBy ^(op)

PROV-DM 术语

Generation

### (47) 类：prov:Communication  返回限定类

**IRI：** http://www.w3.org/ns/prov#Communication

**定义**

通信是两个活动之间通过某个实体进行的交换，其中一个活动使用另一个活动生成的实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:writing-celebrity-gossip 
   a prov:Activity;
   prov:wasInformedBy          :voicemail-interception;
   prov:qualifiedCommunication :informing-the-journalist;
.

:informing-the-journalist 
   a prov:Communication;
   prov:activity   :voicemail-interception;
   ex:mediaType "email";
.

:voicemail-interception a prov:Activity .
```

prov:Communication 的一个实例为从某个被告知的 prov:Activity 到告知它的 prov:Activity 的二元 prov:wasInformedBy 关系提供附加描述。例如：:you_jumping_off_bridge prov:wasInformedBy :everyone_else_jumping_off_bridge; prov:qualifiedCommunication [ a prov:Communication; prov:activity :everyone_else_jumping_off_bridge; :foo :bar ]。

是……的子类

prov:ActivityInfluence

描述时可用属性：

prov:activity ^(op)

作为值域出现于

prov:qualifiedCommunication ^(op)

限定

prov:wasInformedBy ^(op)

PROV-DM 术语

Communication

### (48) 类：prov:Invalidation  返回限定类

**IRI：** http://www.w3.org/ns/prov#Invalidation

**定义**

失效是一项活动开始破坏、终止或使某个既有实体到期。该实体在失效之后不再可用（也不能进一步失效）。实体的任何生成或使用都先于其失效。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix wgs:  <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix :     <http://example.com/> .

:the-Painter 
   a prov:Entity, :Painting;
   rdfs:label "Le Peintre"@fr, "The Painter"@en;
   prov:wasAttributedTo <http://dbpedia.org/resource/Pablo_Picasso>;

   prov:wasInvalidatedBy :swissair_Flight_111_crash;
   prov:qualifiedInvalidation [
      a prov:Invalidation;
      prov:activity    :swissair_Flight_111_crash;
      prov:atTime      "1998-09-02T01:31:00Z"^^xsd:dateTime;
      prov:atLocation  <http://purl.org/twc/location/Swissair-Flight-111-crash>;
   ];
. 

<http://purl.org/twc/location/Swissair-Flight-111-crash>
   a prov:Location;
   wgs:lat   44.409167;
   wgs:long -63.973611;
.

<http://dbpedia.org/resource/Pablo_Picasso> 
   a prov:Agent;
   foaf:depiction <http://upload.wikimedia.org/wikipedia/commons/9/98/Pablo_picasso_1.jpg>;
.

:swissair_Flight_111_crash 
   a prov:Activity;
   prov:used          <http://dbpedia.org/resource/Swissair_Flight_111>;
   prov:startedAtTime "1998-09-02T01:31:00Z"^^xsd:dateTime;
   prov:atLocation    <http://dbpedia.org/resource/Atlantic_ocean>;
.
```

prov:Invalidation 的一个实例为从一个被失效的 prov:Entity 到使其失效的 prov:Activity 的二元 prov:wasInvalidatedBy 关系提供附加描述。例如：:uncracked_egg prov:wasInvalidatedBy :baking; prov:qualifiedInvalidation [ a prov:Invalidation; prov:activity :baking; :foo :bar ]。

是……的子类

prov:InstantaneousEvent，prov:ActivityInfluence

描述时可用属性：

prov:activity ^(op)，prov:atTime ^(dp)

作为值域出现于

prov:qualifiedInvalidation ^(op)

限定

prov:wasInvalidatedBy ^(op)

PROV-DM 术语

Invalidation

### (49) 类：prov:AgentInfluence  返回限定类

**IRI：** http://www.w3.org/ns/prov#AgentInfluence

**定义（编辑性）**

AgentInfluence（代理影响）是代理借助归属、关联、委托或其他方式，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating
    a prov:Activity; 
    prov:wasAssociatedWith :derek;
    prov:qualifiedAssociation [
       a prov:Association, 
         prov:AgentInfluence; ## Instances of Generation, Invalidation and Communication qualify
       prov:agent   :derek;   ## the influence of an Agent (cited by prov:agent)
       prov:hadRole :illustrationist
    ];
.

:derek a prov:Person, prov:Agent, prov:Entity .

:illustratonist a prov:Role .
```

AgentInfluence 为代理对任何其他种类资源的二元影响关系提供附加描述。AgentInfluence 的实例使用 prov:agent 属性引用施加影响的代理。

不建议在不进一步断言其更特化子类之一的情况下断言 AgentInfluence 这一类型。

是……的子类

prov:Influence

描述时可用属性：

prov:agent ^(op)

prov:hadRole ^(op)，prov:influencer ^(op)，prov:hadActivity ^(op)

有子类

prov:Delegation，prov:Association，prov:Attribution

### (50) 类：prov:Attribution  返回限定类

**IRI：** http://www.w3.org/ns/prov#Attribution

**定义**

归属是把实体归属于某个代理。当实体 e 被归属于代理 ag 时，实体 e 是由某个未指明的活动生成的，而该活动又与代理 ag 相关联。因此，当活动未知或无关紧要时，这一关系很有用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

<http://dbpedia.org/resource/Fallingwater>
   a prov:Entity;
   prov:wasAttributedTo <http://dbpedia.org/resource/Edgar_J._Kaufmann>,
                        <http://dbpedia.org/resource/Frank_Lloyd_Wright>,
                        :western-Pennsylvania-Conservancy;
   prov:qualifiedAttribution [
      a prov:Attribution;
      prov:agent <http://dbpedia.org/resource/Edgar_J._Kaufmann>;
      ex:hadRole :owner;
   ];
   prov:qualifiedAttribution [
      a prov:Attribution;
      prov:agent <http://dbpedia.org/resource/Frank_Lloyd_Wright>;
      ex:hadRole :architect;
   ];
   prov:qualifiedAttribution [
      a prov:Attribution;
      prov:agent :western-Pennsylvania-Conservancy;
      ex:hadRole :conserver;
   ];
.

<http://dbpedia.org/resource/Edgar_J._Kaufmann>  a prov:Person, prov:Agent .
<http://dbpedia.org/resource/Frank_Lloyd_Wright> a prov:Person, prov:Agent .
:western-Pennsylvania-Conservancy a prov:Organization, prov:Agent . 
```

prov:Attribution 的一个实例为从一个 prov:Entity 到某个对其负有某种责任的 prov:Agent 的二元 prov:wasAttributedTo 关系提供附加描述。例如：:cake prov:wasAttributedTo :baker; prov:qualifiedAttribution [ a prov:Attribution; prov:entity :baker; :foo :bar ]。

是……的子类

prov:AgentInfluence

描述时可用属性：

prov:agent ^(op)

作为值域出现于

prov:qualifiedAttribution ^(op)

限定

prov:wasAttributedTo ^(op)

PROV-DM 术语

attribution

### (51) 类：prov:Association  返回限定类

**IRI：** http://www.w3.org/ns/prov#Association

**定义**

活动关联是把某活动的责任指派给一个代理，表明该代理在该活动中扮演了角色。它还允许指定一个计划，即代理在此活动情境中为达成某些目标所打算采用的计划。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating
    a prov:Activity; 
    prov:wasAssociatedWith :derek, 
                           :steve;
    prov:qualifiedAssociation [
        a prov:Association;
        prov:agent   :derek;
        prov:hadRole :illustrationist;
    ];
    prov:qualifiedAssociation [
        a prov:Association;
        prov:agent   :steve;
        prov:hadRole :stylist;
        prov:hadPlan :style-guide;
        rdfs:comment "Steve helped Derek conform with the publisher's style guide."@en;
    ];
.

:derek a prov:Person, prov:Agent, prov:Entity .
:steve a prov:Person, prov:Agent, prov:Entity .

:illustratonist a prov:Role .
:stylist        a prov:Role .

:style-guide a prov:Plan, prov:Entity .
```

prov:Association 的一个实例为从一个 prov:Activity 到某个对其负有某种责任的 prov:Agent 的二元 prov:wasAssociatedWith 关系提供附加描述。例如：:baking prov:wasAssociatedWith :baker; prov:qualifiedAssociation [ a prov:Association; prov:agent :baker; :foo :bar ]。

是……的子类

prov:AgentInfluence

描述时可用属性：

prov:hadPlan ^(op)

prov:hadRole ^(op)

prov:agent ^(op)

作为值域出现于

prov:qualifiedAssociation ^(op)

限定

prov:wasAssociatedWith ^(op)

PROV-DM 术语

Association

### (52) 类：prov:Plan  返回限定类

**IRI：** http://www.w3.org/ns/prov#Plan

**定义**

计划是这样的实体：它表示由一个或多个代理为达成某些目标而打算采取的一组行动或步骤。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating 
   a prov:Activity;
   prov:qualifiedAssociation :steve-checking-style-guide;
.

:steve-checking-style-guide
   a prov:Association;
   prov:agent   :steve;
   prov:hadPlan :style-guide;
   rdfs:comment "Steve followed the publisher's style guide"@en;
. 

:style-guide
   a prov:Plan, prov:Entity;
   rdfs:comment "Use blue graphs for positive spin, red for negative"@en;
.
```

对于计划的性质、其表示形式、所包含的行动或步骤，以及其预期目标，本规范并不规定任何规范性要求。由于计划可能随时间演化，可能有必要追踪其溯源，因此计划本身也是实体。在溯源中显式地表示计划对于多种任务很有用：例如用于验证溯源记录中所表示的执行情况、用于管理预期失败，或用于提供解释。

是……的子类

prov:Entity

作为值域出现于

prov:hadPlan ^(op)

PROV-DM 术语

Association

### (53) 类：prov:Delegation  返回限定类

**IRI：** http://www.w3.org/ns/prov#Delegation

**定义**

委托是向一个代理（由其自身或另一代理）指派权限和责任，令其作为受托人或代表执行某项特定活动，而被其代表行事的代理仍对委托工作的结果保留部分责任。例如，一个学生代表其导师行事，导师代表系主任行事，系主任代表大学行事；所有这些代理都以某种方式对所发生的活动负有责任，但我们并不明确指出谁承担责任以及承担到何种程度。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

### In this example, Frank (an insurance agent) acts on behalf of his company for performing
### a policy sale
  
:policySale
   a prov:Activity;
   prov:wasAssociatedWith :insuranceAgent_Frank;
.

:insuranceAgent_Frank
   a prov:Person;
   prov:actedOnBehalfOf :insuranceCompany_A;
   prov:qualifiedDelegation [
      a prov:Delegation;
      prov:agent        :insuranceCompany_A;
      ex:rewardScheme   "commission";
      prov:hadActivity  :policySale ;
   ];
.
```

prov:Delegation 的一个实例为从一个执行的 prov:Agent 到某个其为之行事的 prov:Agent 的二元 prov:actedOnBehalfOf 关系提供附加描述。例如：:mixing prov:wasAssociatedWith :toddler . :toddler prov:actedOnBehalfOf :mother; prov:qualifiedDelegation [ a prov:Delegation; prov:entity :mother; :foo :bar ]。

是……的子类

prov:AgentInfluence

描述时可用属性：

prov:hadActivity ^(op)

prov:agent ^(op)

作为值域出现于

prov:qualifiedDelegation ^(op)

限定

prov:actedOnBehalfOf ^(op)

PROV-DM 术语

delegation

### (54) 类：prov:InstantaneousEvent  返回限定类

**IRI：** http://www.w3.org/ns/prov#InstantaneousEvent

**定义**

PROV 数据模型隐含地基于瞬时事件（instantaneous event，或简称事件）这一概念，用以标记世界中的转换。事件包括实体的生成、使用或失效，以及活动的开始或结束。这一事件概念在数据模型中并非一等公民，但它对解释数据模型的其他概念及其语义很有用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix bbc:  <http://www.bbc.co.uk/> .
@prefix :     <http://example.com/> .

:bbcNews2012-04-03 
   a prov:Entity, :DailyNews;
   rdfs:comment """The BBC news home page on 2012-04-03 contained 
                   a reference to a given news item, but the BBC news 
                   home page on the next day did not.""";

   prov:qualifiedGeneration [
      a prov:Generation, prov:InstantaneousEvent;
      prov:atTime "2012-04-03T00:00:01Z"^^xsd:dateTime;
   ];
   prov:qualifiedInvalidation [
      a prov:Invalidation, prov:InstantaneousEvent;
      prov:atTime "2012-04-03T23:59:59Z"^^xsd:dateTime;
   ];
.
```

瞬时事件（简称事件）发生在世界之中，并标记世界及其活动与实体中的一次变化。术语"事件"在进程代数（process algebra）中也以相似含义被广泛使用。事件表示通信或交互；它们被假定为原子的、瞬时的。

描述时可用属性：

prov:atTime ^(dp)

prov:hadRole ^(op)，prov:atLocation ^(op)

有子类

prov:Generation，prov:Start，prov:Invalidation，prov:End，prov:Usage

### (55) 类：prov:Role  返回限定类

**IRI：** http://www.w3.org/ns/prov#Role

**定义**

角色是在使用、生成、失效、关联、开始和结束的情境中，实体或代理相对于某活动所承担的职能。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:divideActivity 
   a prov:Activity;   
   prov:used :variableA, :variableB;

   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity  :variableA;
      prov:hadRole :dividend;          
   ];
   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity  :variableB;
      prov:hadRole :divisor;          
   ];

   prov:generated :result_112234;
.

:variableA 
   a prov:Entity;
   prov:value 10;
.
:variableB 
   a prov:Entity;
   prov:value 2;
.

:dividend a prov:Role.
:divisor  a prov:Role.

:result_112234 
   a prov:Entity;
   prov:value 5;
   prov:wasGeneratedBy :divideActivity;
.
```

作为值域出现于  
prov:hadRole ^(op)

PROV-DM 术语  
attribute-role
### (56) 属性：prov:wasInfluencedBy ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#wasInfluencedBy

**定义**

影响是实体、活动或代理借助使用、开始、结束、生成、失效、通信、派生、归属、关联或委托，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrationActivity 
   a prov:Activity;
   prov:used              :aggregatedByRegions;
   prov:wasAssociatedWith :derek;
   prov:wasInformedBy     :aggregationActivity;
.

:illustrationActivity 
   a prov:Activity;
   prov:wasInfluencedBy :aggregatedByRegions, # prov:wasInfluencedBy is a superproperty of
                        :derek,               # many of the direct binary
                        :aggregationActivity; # PROV-O properties.
.

:aggregationActivity a prov:Activity .  
:derek               a prov:Agent .
:aggregatedByRegions a prov:Entity .
```

注释：由于 prov:wasInfluencedBy 是一个宽泛的关系，在适用时应当使用其更具体的子属性（如 prov:wasInformedBy、prov:actedOnBehalfOf、prov:wasEndedBy 等）。

注释：该属性具有多个 RDFS 定义域，以适配多个 OWL 子集。参见 PROV-O 的 OWL 子集（附录 A）。

有定义域  
-   prov:Activity 或 prov:Agent 或 prov:Entity

有值域  
-   prov:Activity 或 prov:Agent 或 prov:Entity

有子属性  
-   prov:hadMember
-   prov:wasAttributedTo
-   prov:wasAssociatedWith
-   prov:wasGeneratedBy
-   prov:wasDerivedFrom
-   prov:wasInvalidatedBy
-   prov:used
-   prov:actedOnBehalfOf
-   prov:wasInformedBy
-   prov:wasStartedBy
-   prov:wasEndedBy

可由……限定  
-   prov:qualifiedInfluence ^(op)
-   prov:Influence

PROV-DM 术语  
influence

### (57) 属性：prov:qualifiedInfluence ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedInfluence

**定义**

影响是实体、活动或代理借助使用、开始、结束、生成、失效、通信、派生、归属、关联或委托，对另一方的性质、发展或行为产生作用的能力。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix my:   <http://example.com/ontology#> .
@prefix :     <http://example.com/> .

# Although domain extension 'my:wasConductedBy' is not defined by PROV-O,
# the relation between a surgery and an agent can still be qualified
# by reusing prov:Influence and one of its three subclasses:
# AgentInfluence, EntityInfluence, and ActivityInfluence
# (depending on the type of the influencing object).

:conductingSurgery_1
   a prov:Activity;

   # This unqualified influence is unknown in PROV;
   # it would be a subproperty of prov:wasAssociatedWith.
   my:wasConductedBy    :bob;
   prov:wasInfluencedBy :bob;  
   prov:qualifiedInfluence [   
      # Even though PROV systems do not understand my:wasConductedBy, 
      # they will at least understand that :bob influenced the 
      # surgery in some way.
      a prov:Influence;      # Inferred
      prov:agent   :bob;     # The object of my:wasConductedBy

      # Domain extension properties may be used to describe the
      # influences that an Entity, Activity, or Agent
      # have upon another Entity, Activity, or Agent.
      my:degree .72;
   ];
.

:bob a prov:Agent .
```

注释：由于 prov:qualifiedInfluence 是一个宽泛的关系，在适用时应当使用更具体的关系（qualifiedCommunication、qualifiedDelegation、qualifiedEnd 等）。

有定义域  
-   prov:Activity 或 prov:Agent 或 prov:Entity

有值域  
-   prov:Influence

有子属性  
-   prov:qualifiedAssociation
-   prov:qualifiedRevision
-   prov:qualifiedInvalidation
-   prov:qualifiedPrimarySource
-   prov:qualifiedDerivation
-   prov:qualifiedGeneration
-   prov:qualifiedUsage
-   prov:qualifiedQuotation
-   prov:qualifiedStart
-   prov:qualifiedAttribution
-   prov:qualifiedEnd
-   prov:qualifiedCommunication
-   prov:qualifiedDelegation

限定  
prov:wasInfluencedBy ^(op)

PROV-DM 术语  
influence

### (58) 属性：prov:qualifiedGeneration ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedGeneration

**定义**

生成是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bar_chart
   a prov:Entity;
   prov:wasGeneratedBy :illustrating;
   prov:qualifiedGeneration [
      a prov:Generation;
      prov:activity :illustrating;
      rdfs:comment "Ended up with bar chart as line chart looked ugly."@en;
   ];
.

:illustrating a prov:Activity .
```

注释：若此活动 prov:generated 实体 :e，则它可以用 prov:qualifiedGeneration [ a prov:Generation; prov:entity :e; :foo :bar ] 来限定它如何执行该生成。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Generation

限定  
prov:wasGeneratedBy ^(op)

PROV-DM 术语  
Generation

### (59) 属性：prov:qualifiedDerivation ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedDerivation

**定义**

派生是一个实体到另一个实体的转换、对某实体的更新并产生新实体，或基于某个在先实体构造新实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:bar_chart
   a prov:Entity;
   prov:wasDerivedFrom :aggregatedByRegions;
   prov:qualifiedDerivation [
      a prov:Derivation;
      prov:entity :aggregatedByRegions; 
      
      ## More details about the activity underpinning the derivation        
      prov:hadGeneration :chat_plotting; 
      prov:hadActivity   :chart_creation ;
   ];
.

### The process of creating the chart, from loading the data, to process it, and plot it to end users

:chart_creation
    a    prov:Activity ;
    prov:wasAssociatedWith :derek;
    prov:startedAtTime  "2011-07-16T01:52:02Z"^^xsd:dateTime;
    prov:endedAtTime "2011-07-16T03:00:02Z"^^xsd:dateTime;
.

#### Now the chart is plotted

:chat_plotting
    a    prov:Generation ;
    prov:atTime    "2011-07-16T03:00:02Z"^^xsd:dateTime;
.
```

注释：若此实体 prov:wasDerivedFrom 实体 :e，则它可以用 prov:qualifiedDerivation [ a prov:Derivation; prov:entity :e; :foo :bar ] 来限定它是如何派生的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Derivation

限定  
prov:wasDerivedFrom ^(op)

PROV-DM 术语  
Derivation

### (60) 属性：prov:qualifiedPrimarySource ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedPrimarySource

**定义**

某主题的一手来源指在研究该主题之时，由对该主题有直接经验和知识的代理所生产的某物，且未受益于事后认识。由于一手来源的直接性，它们以无法通过二手来源之过滤的方式"为自己发声"。因此，二手来源引用其所派生自的一手来源十分重要，这样才能考察其可靠性。一手来源关系是二级材料派生自其一级来源这一派生关系的特例。人们认识到，一手来源的判定可能取决于解释，应当按照应用领域内公认的行业惯例来进行。

**示例**

```
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:     <http://www.w3.org/2002/07/owl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix ex:      <http://example.com/vocab#> .
@prefix :        <http://example.com/> .

:temperatureDisplay
   a prov:Entity;
   prov:hadPrimarySource :sensorReading20120510;
   prov:qualifiedPrimarySource [
      a prov:PrimarySource;
      prov:entity        :sensorReading20120510;
      ex:precisionLoss true;
      rdfs:comment """The displayed temperature does not show the full precision 
                      available in the reading.""";
   ];
.

:sensorReading20120510 
   a prov:Entity;
   prov:wasGeneratedBy :temperatureSensor;
.
```

注释：若此实体 prov:hadPrimarySource 实体 :e，则它可以用 prov:qualifiedPrimarySource [ a prov:PrimarySource; prov:entity :e; :foo :bar ] 来限定。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:PrimarySource

限定  
prov:hadPrimarySource ^(op)

PROV-DM 术语  
primary-source

### (61) 属性：prov:qualifiedQuotation ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedQuotation

**定义**

引文是某人（可能是也可能不是原作者）对某一实体（如文本或图像）的部分或全部的重复。引文是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix my:   <http://example.com/vocab/my#> .
@prefix :     <http://example.com/> .

:bl-dagstuhl
   a prov:Entity;
   prov:value """During the workshop, it became clear to me that the consensus
   based models (which are often graphical in nature) can not only be
   formalized but also be directly connected to these database focused
   formalizations. I just needed to get over the differences in syntax.
   This could imply that we could have nice way to trace provenance across
   systems and through databases and be able to understand the
   mathematical properties of this interconnection.""";
   prov:wasQuotedFrom <http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>;
   prov:qualifiedQuotation [
      a prov:Quotation;
      prov:entity <http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>;
      my:fromSection 1;
   ];
.

<http://purl.org/twc/page/thoughts-from-the-dagstuhl-workshop>
   a prov:Entity;
   prov:wasAttributedTo <http://data.semanticweb.org/person/paul-groth>;
.

<http://data.semanticweb.org/person/luc-moreau> a prov:Person, prov:Agent .
<http://data.semanticweb.org/person/paul-groth> a prov:Person, prov:Agent .
```

注释：若此实体 prov:wasQuotedFrom 实体 :e，则它可以用 prov:qualifiedQuotation [ a prov:Quotation; prov:entity :e; :foo :bar ] 来限定。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Quotation

限定  
prov:wasQuotedFrom ^(op)

PROV-DM 术语  
quotation

### (62) 属性：prov:qualifiedRevision ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedRevision

**定义**

修订是这样一种派生：其结果实体是某个原始实体的修订版本。这里的含义是，结果实体包含来自原始实体的实质性内容。修订是派生的一个特例。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:draft2 
   a prov:Entity;
   prov:wasRevisionOf :draft1;
   prov:qualifiedRevision [
      a prov:Revision;
      prov:entity :draft1
   ];
   prov:wasAttributedTo :eddie;
.

:draft1 a prov:Entity .
:eddie  a prov:Person, prov:Agent, prov:Entity .
```

注释：若此实体 prov:wasRevisionOf 实体 :e，则它可以用 prov:qualifiedRevision [ a prov:Revision; prov:entity :e; :foo :bar ] 来限定它是如何被修订的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Revision

限定  
prov:wasRevisionOf ^(op)

PROV-DM 术语  
revision

### (63) 属性：prov:qualifiedAttribution ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedAttribution

**定义**

归属是把实体归属于某个代理。当实体 e 被归属于代理 ag 时，实体 e 是由某个未指明的活动生成的，而该活动又与代理 ag 相关联。因此，当活动未知或无关紧要时，这一关系很有用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

## When the role of the agent is not known or does not matter:

:nationalRegionsList 
   a prov:Entity;
   prov:wasAttributedTo :civil_action_group;
.

:civil_action_group a prov:Agent .

## If we want to express the role of the agent:

:nationalRegionsList 
   a prov:Entity;
   prov:qualifiedAttribution [
      a prov:Attribution;
      prov:agent :civil_action_group;
      ex:hadRole :owner;
   ]
.
```

注释：若此实体 prov:wasAttributedTo 代理 :ag，则它可以用 prov:qualifiedAttribution [ a prov:Attribution; prov:agent :ag; :foo :bar ] 来限定它是如何受影响的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Attribution

限定  
prov:wasAttributedTo ^(op)

PROV-DM 术语  
attribution

### (64) 属性：prov:qualifiedInvalidation ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedInvalidation

**定义**

失效是一项活动开始破坏、终止或使某个既有实体到期。该实体在失效之后不再可用（也不能进一步失效）。实体的任何生成或使用都先于其失效。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/ontology#> .
@prefix :     <http://example.com/> .

:the-Painter 
   a prov:Entity, ex:Painting;
   rdfs:label "Le Peintre"@fr, "The Painter"@en;
   prov:wasAttributedTo <http://dbpedia.org/resource/Pablo_Picasso>;

   prov:wasInvalidatedBy :swissair_Flight_111_crash;
   prov:qualifiedInvalidation [
      a prov:Invalidation;
      prov:activity    :swissair_Flight_111_crash;
      prov:atTime      "1998-09-02T01:31:00Z"^^xsd:dateTime;
      prov:atLocation  <http://purl.org/twc/location/Swissair-Flight-111-crash>;
   ];
. 

:swissair_Flight_111_crash a prov:Activity .
<http://purl.org/twc/location/Swissair-Flight-111-crash> a prov:Location .
```

注释：若此实体 prov:wasInvalidatedBy 活动 :a，则它可以用 prov:qualifiedInvalidation [ a prov:Invalidation; prov:activity :a; :foo :bar ] 来限定它是如何失效的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Entity

有值域  
-   prov:Invalidation

限定  
prov:wasInvalidatedBy ^(op)

PROV-DM 术语  
Invalidation

### (65) 属性：prov:qualifiedStart ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedStart

**定义**

开始是活动被视为由某个实体（称为触发器）启动的时刻。活动在其开始之前不存在。涉及某活动的任何使用、生成或失效都发生在该活动的开始之后。一个开始可以引用触发该活动的触发器实体，也可以引用生成该触发器的活动（称为启动者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# Start can be used to qualify wasStartedBy with time and location information.

:consistency_checking
   a prov:Activity;
   prov:wasStartedBy :updated_data_record;
   prov:qualifiedStart [
      a prov:Start;
      prov:entity       :updated_data_record;
      prov:atTime       "2011-07-06T01:48:36Z"^^xsd:dateTime;
      prov:atLocation   :scienceLab_003;
      prov:hadActivity  :syntax_checking;
   ];
.

:updated_data_record a prov:Entity .

### There is an explicit process of checking the syntax of the updated data record

:syntax_checking
   a   prov:Activity ;
   prov:startedAtTime      "2011-07-06T01:48:36Z"^^xsd:dateTime;
   prov:endedAtTime        "2011-07-06T02:12:36Z"^^xsd:dateTime;
   prov:wasAssociatedWith  :syntax_checker ;
.

:syntax_checker   a   prov:SoftwareAgent .
```

注释：若此活动 prov:wasStartedBy 实体 :e1，则它可以用 prov:qualifiedStart [ a prov:Start; prov:entity :e1; :foo :bar ] 来限定它是如何被启动的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Start

限定  
prov:wasStartedBy ^(op)

PROV-DM 术语  
Start

### (66) 属性：prov:qualifiedUsage ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedUsage

**定义**

使用是一项活动开始利用某实体。在使用之前，该活动尚未开始利用此实体，也不可能受到该实体的影响。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:newsPublication
   a prov:Activity;
   prov:used                    :tsunami_image;
   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity               :tsunami_image;
      ex:hasCopyrightPermission :licensedUse;  
      ex:hasOwner               :reuters;
   ];
.

:tsunami_image a prov:Entity .
:reuters       a prov:Agent .
```

注释：若此活动 prov:used 实体 :e，则它可以用 prov:qualifiedUsage [ a prov:Usage; prov:entity :e; :foo :bar ] 来限定它是如何使用该实体的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Usage

限定  
prov:used ^(op)

PROV-DM 术语  
Usage

### (67) 属性：prov:qualifiedCommunication ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedCommunication

**定义**

通信是两个活动之间通过某个实体进行的交换，其中一个活动使用另一个活动生成的实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:writing-celebrity-gossip 
   a prov:Activity;
   prov:wasAssociatedWith :journalist;
   prov:wasInformedBy     :voicemail-interception;
   prov:qualifiedCommunication [
      a prov:Communication;
      prov:activity :voicemail-interception;
      rdfs:comment """The journalist was informed by the private 
                      investigator, but we don't know how or what he was told."""@en;
   ];
.

:voicemail-interception 
   a prov:Activity;
   prov:wasAssociatedWith :private-investigator;
.

:private-investigator a prov:Agent .
:journalist           a prov:Agent .
```

注释：若此活动 prov:wasInformedBy 活动 :a，则它可以用 prov:qualifiedCommunication [ a prov:Communication; prov:activity :a; :foo :bar ] 来限定它是如何受影响的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Communication

可由……限定  
-   prov:Communication

PROV-DM 术语  
Communication

### (68) 属性：prov:qualifiedAssociation ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedAssociation

**定义**

活动关联是把某活动的责任指派给一个代理，表明该代理在该活动中扮演了角色。它还允许指定一个计划，即代理在此活动情境中为达成某些目标所打算采用的计划。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating
    a prov:Activity; 
    prov:wasAssociatedWith :derek, 
                           :steve;
    prov:qualifiedAssociation [
        a prov:Association;
        prov:agent   :derek;
        prov:hadRole :illustrationist;
        rdfs:comment "Derek made the illustration"@en
    ];
    prov:qualifiedAssociation [
        a prov:Association;
        prov:agent   :steve;
        prov:hadRole :stylist;
        prov:hadPlan :style-guide;
        rdfs:comment "Steve helped Derek conform with the publisher's style guide."@en 
    ];
    prov:qualifiedAssociation [
        a prov:Association;
        prov:agent   :derek;
        prov:hadRole :stylist;
        rdfs:comment "But Derek also did some styling of his own."@en 
    ] .

:derek a prov:Person, prov:Agent .
:steve a prov:Person, prov:Agent .

:illustratonist a prov:Role .
:stylist        a prov:Role .

:style-guide a prov:Plan, prov:Entity .
```

注释：若此活动 prov:wasAssociatedWith 代理 :ag，则它可以用 prov:qualifiedAssociation [ a prov:Association; prov:agent :ag; :foo :bar ] 来限定该关联。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:Association

限定  
prov:wasAssociatedWith ^(op)

PROV-DM 术语  
Association
### (69) 属性：prov:qualifiedEnd ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedEnd

**定义**

结束是活动被视为由某个实体（称为触发器）终止的时刻。活动在其结束之后不复存在。涉及某活动的任何使用、生成或失效都发生在该活动的结束之前。一个结束可以引用终止该活动的触发器实体，也可以引用生成该触发器的活动（称为结束者）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

### End can be used to qualify wasEndedBy with time and location information

:experiment 
   a prov:Activity;
   prov:wasEndedBy :inconsistentResult;
   prov:qualifiedEnd [
      a prov:End;
      prov:entity       :inconsistentResult;
      prov:atTime       "2011-07-16T01:52:02Z"^^xsd:dateTime;
      prov:atLocation   :scienceLab_003;
      prov:hadActivity  :analyse_intermediate_result ; 
   ];
.
    
:inconsistentResult a prov:Entity .

### An implicit process of analysing the intermediate result to confirm its expected consistency

analyse_intermediate_result
   a   prov:Activity ;
   prov:startedAtTime   "2011-07-15T12:52:02Z"^^xsd:dateTime;
   prov:endedAtTime     "2011-07-16T01:52:02Z"^^xsd:dateTime;
.
```

注释：若此活动 prov:wasEndedBy 实体 :e1，则它可以用 prov:qualifiedEnd [ a prov:End; prov:entity :e1; :foo :bar ] 来限定它是如何被结束的。

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Activity

有值域  
-   prov:End

限定  
prov:wasEndedBy ^(op)

PROV-DM 术语  
End

### (70) 属性：prov:qualifiedDelegation ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#qualifiedDelegation

**定义**

委托是向一个代理（由其自身或另一代理）指派权限和责任，令其作为受托人或代表执行某项特定活动，而被其代表行事的代理仍对委托工作的结果保留部分责任。例如，一个学生代表其导师行事，导师代表系主任行事，系主任代表大学行事；所有这些代理都以某种方式对所发生的活动负有责任，但我们并不明确指出谁承担责任以及承担到何种程度。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:traffic-stop
   a prov:Activity;
   prov:wasAssociatedWith :chauffeur, 
                          :traffic-officer-34;
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent :chauffeur;
      
      # The chauffeur was the one violating traffic rules.
      prov:hadRole :violator; 
   ];
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent :traffic-officer-34;
      
      # The officer was the one enforcing the traffic rules.
      prov:hadRole :enforcer; 
   ];
.

:chauffeur       
   a prov:Person;
   prov:actedOnBehalfOf :celebrity-in-car;
   prov:qualifiedDelegation [
      a prov:Delegation;
      prov:agent :celebrity-in-car;
      
      # The celebrity employed the chauffeur during the enforcement.
      prov:hadRole :employer; 
      prov:hadActivity  :driving-during-the-year ;
   ];
.

#The chaffeur was employed for a whole year as a driver
:driving-during-the-year   a   prov:Activity ;
   prov:wasAssociatedWith :chaffeur;
   prov:qualifiedAssociation [
      a prov:Association;
      prov:hadRole :driver;
   ];
   prov:startedAtTime "2011-07-16T01:52:02Z"^^xsd:dateTime;
   prov:endedAtTime "2012-07-16T01:52:02Z"^^xsd:dateTime;;
.

:traffic_officer_34 
   a prov:Person;
   prov:actedOnBehalfOf :city-of-Paris;
   prov:qualifiedDelegation [
      a prov:Delegation;
      prov:agent :city-of-Paris;
      
      # The city of Paris employed the officer during the enforcement.
      prov:hadRole :employer; 
      prov:hadActivity      :control-city-traffic ;
   ];
.

:control-city-traffic   a   prov:Activity .
```

注释：若此代理 prov:actedOnBehalfOf 代理 :ag，则它可以用 prov:qualifiedResponsibility [ a prov:Responsibility; prov:agent :ag; :foo :bar ] 来限定。（译注：原文如此，此处属性名以本词条标题 prov:qualifiedDelegation 为准。）

有超属性  
-   prov:qualifiedInfluence ^(op)

有定义域  
-   prov:Agent

有值域  
-   prov:Delegation

限定  
prov:actedOnBehalfOf ^(op)

PROV-DM 术语  
delegation

### (71) 属性：prov:influencer ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#influencer

**定义**

该属性用作限定影响模式的一部分。prov:Influence 的子类使用这些子属性来引用其影响正被限定的资源（实体、代理或活动）。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrationActivity 
   a prov:Activity;
   prov:qualifiedUsage         :illustration_usage;
   prov:qualifiedAssociation   :illustration_association;
   prov:qualifiedCommunication :illustration_communication;
.

:illustration_usage
   a prov:Usage;
   prov:entity     :aggregatedByRegions;
   prov:influencer :aggregatedByRegions; # Inferred
.

:illustration_association
   a prov:Association;
   prov:agent      :derek;
   prov:influencer :derek; # - - - - - - - Inferred
.

:illustration_communication
   a prov:Communication;
   prov:activity   :aggregationActivity;
   prov:influencer :aggregationActivity; # Inferred
.

:aggregationActivity a prov:Activity .  
:derek               a prov:Agent .
:aggregatedByRegions a prov:Entity .
```

注释：prov:influencer 的子属性用于引用某个非限定 PROV-O 三元组的宾语，该三元组的谓语是 prov:wasInfluencedBy 的子属性（如 prov:used、prov:wasGeneratedBy）。prov:influencer 的用法与 rdf:object 的用法十分相似。

有定义域  
-   prov:Influence

有值域  
-   （未限定）

有子属性  
-   prov:agent
-   prov:entity
-   prov:activity

PROV-DM 术语  
influence

### (72) 属性：prov:entity ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#entity

**定义**

prov:entity 属性引用影响了某个资源的 prov:Entity。该属性适用于 prov:EntityInfluence，后者由受影响的 prov:Entity、prov:Activity 或 prov:Agent 经由 prov:qualifiedInfluence 的某一子属性给出。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:world-literature-homework-submission-32 
   a prov:Entity;
   prov:hadPrimarySource :donQuixote;
   prov:qualifiedPrimarySource [
      a prov:PrimarySource;
      prov:entity :donQuixote;
      # Other attributes of the relationship
   ];
.

:donQuixote a prov:Entity .
```

有超属性  
-   prov:influencer ^(op)

有定义域  
-   prov:EntityInfluence

有值域  
-   prov:Entity

### (73) 属性：prov:hadUsage ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#hadUsage

**定义**

使用是一项活动开始利用某实体。在使用之前，该活动尚未开始利用此实体，也不可能受到该实体的影响。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .
:digestedProteinSample1
   a prov:Entity;
   prov:wasDerivedFrom :proteinSample;
   prov:qualifiedDerivation [
      a prov:Derivation;
      prov:hadUsage [
         a prov:Usage;
         prov:entity :Trypsin;
        prov:hadRole :treatmentEnzyme;
      ];
   ];
   prov:entity :proteinSample;
.
:proteinSample a prov:Entity .
```

注释：实体派生中涉及的（可选的）Usage。

有定义域  
-   prov:Derivation

有值域  
-   prov:Usage

PROV-DM 术语  
Usage

### (74) 属性：prov:hadGeneration ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#hadGeneration

**定义**

生成是一项活动完成对新实体的生产。该实体在生成之前不存在，并在此次生成之后可被使用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix ex:   <http://example.com/vocab#> .
@prefix :     <http://example.com/> .

:bar_chart
   a prov:Entity, ex:Chart;
   prov:wasDerivedFrom   :aggregatedByRegions;
   prov:qualifiedDerivation [
      a prov:Derivation;
      prov:entity        :aggregatedByRegions;
      prov:hadGeneration :illustration;
   ];
.

:aggregatedByRegions a ex:Dataset .

:illustration
   a prov:Generation,
     prov:InstantaneousEvent;
   prov:activity :illustrationActivity;
   prov:atTime   "2012-04-03T00:00:11Z"^^xsd:dateTime;
.

:illustrationActivity
   a prov:Activity;
   prov:startedAtTime "2012-04-03T00:00:00Z"^^xsd:dateTime;
   prov:endedAtTime   "2012-04-03T00:00:25Z"^^xsd:dateTime;
.
```

注释：实体派生中涉及的（可选的）Generation。

有定义域  
-   prov:Derivation

有值域  
-   prov:Generation

PROV-DM 术语  
Generation

### (75) 属性：prov:activity ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#activity

**定义**

prov:activity 属性引用影响了某个资源的 prov:Activity。该属性适用于 prov:ActivityInfluence，后者由受影响的 prov:Entity、prov:Activity 或 prov:Agent 经由 prov:qualifiedInfluence 的某一子属性给出。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:making-bar-chart
   a prov:Generation, 
     prov:ActivityInfluence;
   prov:activity :illustrating;
   rdfs:comment "Ended up with bar chart as line chart looked ugly."@en;
.

:illustrating a prov:Activity .

:bar_chart 
   a prov:Entity;
   prov:wasGeneratedBy :illustrating;
   prov:qualifiedGeneration :making-bar-chart;
.
```

有超属性  
-   prov:influencer ^(op)

有定义域  
-   prov:ActivityInfluence

有值域  
-   prov:Activity

### (76) 属性：prov:agent ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#agent

**定义**

prov:agent 属性引用影响了某个资源的 prov:Agent。该属性适用于 prov:AgentInfluence，后者由受影响的 prov:Entity、prov:Activity 或 prov:Agent 经由 prov:qualifiedInfluence 的某一子属性给出。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:world_flight_1937
   a prov:Activity;

   prov:wasAssociatedWith <http://dbpedia.org/resource/Amelia_Earhart>,
                          <http://dbpedia.org/resource/Purdue_University>,
                          <http://dbpedia.org/resource/Lockheed_Aircraft_Company>;
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent   <http://dbpedia.org/resource/Amelia_Earhart>;
      prov:hadRole :pilot;
   ];
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent   <http://dbpedia.org/resource/Purdue_University>;
      prov:hadRole :financer;
   ];
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent   <http://dbpedia.org/resource/Lockheed_Aircraft_Company>;
      prov:hadRole :plane_builder;
   ];

   rdfs:seeAlso <http://en.wikipedia.org/wiki/Amelia_Earhart#1937_world_flight>;
.

<http://dbpedia.org/resource/Amelia_Earhart>            a prov:Person,       prov:Agent .
<http://dbpedia.org/resource/Purdue_University>         a prov:Organization, prov:Agent .
<http://dbpedia.org/resource/Lockheed_Aircraft_Company> a prov:Organization, prov:Agent .
```

有超属性  
-   prov:influencer ^(op)

有定义域  
-   prov:AgentInfluence

有值域  
-   prov:Agent

### (77) 属性：prov:hadPlan ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#hadPlan

**定义**

计划是这样的实体：它表示由一个或多个代理为达成某些目标而打算采取的一组行动或步骤。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:illustrating
   a prov:Activity; 
   prov:wasAssociatedWith :derek, 
                          :steve;
   prov:qualifiedAssociation [
      a prov:Association;
      prov:agent   :steve;
      prov:hadRole :stylist;
      prov:hadPlan :style-guide;
      rdfs:comment "Steve followed the style guide"@en;
   ];
.

:style-guide
   a prov:Plan, prov:Entity;
   rdfs:comment "Use blue graphs for positive spin, red for negative"@en;
.
```

注释：代理在与某活动关联时所采用的（可选的）Plan。计划规范不在本规范的范围之内。

有定义域  
-   prov:Association

有值域  
-   prov:Plan

PROV-DM 术语  
Association

### (78) 属性：prov:hadActivity ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#hadActivity

**定义**

活动是在一段时间内发生并作用于实体或与实体共同发挥作用的事物；它可以包括消耗、处理、转换、修改、迁移、使用或生成实体。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

# The activity that which used, generated, invalidated 
# or was responsible for the entity. In this qualified Derivation 
# prov:hadActivity references the activity that generated the bar chart.

:bar_chart
   a prov:Entity;
   prov:wasDerivedFrom :aggregatedByRegions;
   prov:wasGeneratedBy :make_bar_chart;
   prov:qualifiedDerivation [
      a prov:Derivation;
      prov:entity      :aggregatedByRegions;
      prov:hadActivity :make_bar_chart; # references same activity as prov:wasGeneratedBy
   ];
.

:aggregatedByRegions a prov:Entity .
:make_bar_chart      a prov:Activity .
```

注释：某一 Influence 的（可选的）Activity，该活动使用、生成、失效了某实体，或对某实体负有责任。ActivityInfluence 不使用该属性（应改用 prov:activity）。

注释：该属性具有多个 RDFS 定义域，以适配多个 OWL 子集。参见 PROV-O 的 OWL 子集（附录 A）。

有定义域  
-   prov:Delegation 或 prov:Derivation 或 prov:End 或 prov:Start
-   prov:Influence

有值域  
-   prov:Activity

PROV-DM 术语  
Activity

### (79) 属性：prov:atTime ^(dp)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#atTime

**定义**

PROV 数据模型隐含地基于瞬时事件（或简称事件）这一概念，用以标记世界中的转换。事件包括实体的生成、使用或失效，以及活动的开始或结束。这一事件概念在数据模型中并非一等公民，但它对解释数据模型的其他概念及其语义很有用。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:Timearticle20120430_publication
   a prov:InstantaneousEvent;
   prov:atTime "2012-04-30T20:40:40"^^xsd:dateTime;
. 
```

注释：InstantaneousEvent 发生的时刻，以 xsd:dateTime 形式表示。

有定义域  
-   prov:InstantaneousEvent

有值域  
-   http://www.w3.org/2001/XMLSchema#dateTime

限定  
prov:invalidatedAtTime ^(dp)

### (80) 属性：prov:hadRole ^(op)  返回限定属性

**IRI：** http://www.w3.org/ns/prov#hadRole

**定义**

角色是在使用、生成、失效、关联、开始和结束的情境中，实体或代理相对于某活动所承担的职能。

**示例**

```
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix :     <http://example.com/> .

:divideActivity 
   a prov:Activity;   

   prov:used         :variableA;
   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity    :variableA;
      prov:hadRole   :dividend;          
   ];
   
   prov:used         :variableB;
   prov:qualifiedUsage [
      a prov:Usage;
      prov:entity    :variableB;
      prov:hadRole   :divisor;          
   ];
.
    
:variableA a prov:Entity .
:variableB a prov:Entity .

:dividend a prov:Role .
:divisor  a prov:Role .
```

注释：实体在某活动情境中所承担的（可选的）Role。例如：:baking prov:used :spoon; prov:qualified [ a prov:Usage; prov:entity :spoon; prov:hadRole roles:mixing_implement ]。

注释：该属性具有多个 RDFS 定义域，以适配多个 OWL 子集。参见 PROV-O 的 OWL 子集（附录 A）。

有定义域  
-   prov:Association 或 prov:InstantaneousEvent
-   prov:Influence

有值域  
-   prov:Role

PROV-DM 术语  
attribute-role
### 4.4 术语索引

本交叉参考中的 PROV-O 术语按字母顺序列于下表，并附其词条编号。

| **PROV-O 术语** | **在交叉参考中的位置** |
|---|---|
| actedOnBehalfOf | 词条 12 |
| Activity | 词条 2 |
| activity | 词条 75 |
| ActivityInfluence | 词条 45 |
| Agent | 词条 3 |
| agent | 词条 76 |
| AgentInfluence | 词条 49 |
| alternateOf | 词条 20 |
| Association | 词条 51 |
| atLocation | 词条 34 |
| atTime | 词条 79 |
| Attribution | 词条 50 |
| Bundle | 词条 15 |
| Collection | 词条 13 |
| Communication | 词条 47 |
| Delegation | 词条 53 |
| Derivation | 词条 41 |
| EmptyCollection | 词条 14 |
| End | 词条 40 |
| endedAtTime | 词条 10 |
| Entity | 词条 1 |
| entity | 词条 72 |
| EntityInfluence | 词条 37 |
| generated | 词条 35 |
| generatedAtTime | 词条 22 |
| Generation | 词条 46 |
| hadActivity | 词条 78 |
| hadGeneration | 词条 74 |
| hadMember | 词条 29 |
| hadPlan | 词条 77 |
| hadPrimarySource | 词条 23 |
| hadRole | 词条 80 |
| hadUsage | 词条 73 |
| Influence | 词条 36 |
| influenced | 词条 33 |
| influencer | 词条 71 |
| InstantaneousEvent | 词条 54 |
| invalidated | 词条 32 |
| invalidatedAtTime | 词条 27 |
| Invalidation | 词条 48 |
| Location | 词条 19 |
| Organization | 词条 18 |
| Person | 词条 16 |
| Plan | 词条 52 |
| PrimarySource | 词条 42 |
| qualifiedAssociation | 词条 68 |
| qualifiedAttribution | 词条 63 |
| qualifiedCommunication | 词条 67 |
| qualifiedDelegation | 词条 70 |
| qualifiedDerivation | 词条 59 |
| qualifiedEnd | 词条 69 |
| qualifiedGeneration | 词条 58 |
| qualifiedInfluence | 词条 57 |
| qualifiedInvalidation | 词条 64 |
| qualifiedPrimarySource | 词条 60 |
| qualifiedQuotation | 词条 61 |
| qualifiedRevision | 词条 62 |
| qualifiedStart | 词条 65 |
| qualifiedUsage | 词条 66 |
| Quotation | 词条 43 |
| Revision | 词条 44 |
| Role | 词条 55 |
| SoftwareAgent | 词条 17 |
| specializationOf | 词条 21 |
| Start | 词条 39 |
| startedAtTime | 词条 7 |
| Usage | 词条 38 |
| used | 词条 8 |
| value | 词条 24 |
| wasAssociatedWith | 词条 11 |
| wasAttributedTo | 词条 6 |
| wasDerivedFrom | 词条 5 |
| wasEndedBy | 词条 31 |
| wasGeneratedBy | 词条 4 |
| wasInfluencedBy | 词条 56 |
| wasInformedBy | 词条 9 |
| wasInvalidatedBy | 词条 28 |
| wasQuotedFrom | 词条 25 |
| wasRevisionOf | 词条 26 |
| wasStartedBy | 词条 30 |

表 4：术语索引。

## A. PROV-O 的 OWL 子集

本附录为非规范性内容。

为了促进广泛采纳，PROV-O 的设计刻意保持极简与轻量。由于 OWL 2 RL 子集面向那些需要在不过多牺牲表达能力的前提下进行可扩展推理的 RDF 应用 [OWL2-PRIMER]，它成为 PROV-O 中所有公理的基线。不符合 OWL 2 RL 子集的 PROV-O 公理列于表 5。这五条公理全都对属性的定义域或值域使用了匿名类并（class union），而 OWL 2 RL 要求这些类必须是显式命名的。虽然引入"占位"类本可符合 OWL 2 RL 子集，但这些额外的"抽象"类与溯源信息的建模无关，会不必要地增大 PROV-O 的规模，并带来使用户困惑的潜在可能。下表所列的五条公理全部在需要超类表达式的位置上使用了非超类表达式，因此不符合 OWL 2 RL 子集。

| **非 OWL-RL 的 PROV-O 公理** |
|---|
| prov:atLocation rdfs:domain [ owl:unionOf (prov:Activity prov:Agent prov:Entity prov:InstantaneousEvent) ] |
| prov:wasInfluencedBy rdfs:domain [ owl:unionOf (prov:Activity prov:Agent prov:Entity) ] |
| prov:wasInfluencedBy rdfs:range [ owl:unionOf (prov:Activity prov:Agent prov:Entity) ] |
| prov:hadActivity rdfs:domain [ owl:unionOf (prov:Delegation prov:Derivation prov:Start prov:End) ] |
| prov:hadRole rdfs:domain [ owl:unionOf (prov:Association prov:InstantaneousEvent) ] |

表 5：PROV-O 中所有不符合 OWL-RL 子集的 OWL 公理。

为了给忽略并集定义域公理的 OWL 2 RL 环境提供指引，某些属性的定义域或值域还用并集中各类最接近的公共超类做了补充定义，如下表所示。

| **属性** | **方向** | **定义域/值域** |
|---|---|---|
| prov:atLocation | rdfs:domain | （蕴涵：owl:Thing） |
| prov:wasInfluencedBy | rdfs:domain / rdfs:range | （蕴涵：owl:Thing） |
| prov:hadActivity | rdfs:domain | prov:Influence |
| prov:hadRole | rdfs:domain | prov:Influence |

表 6：与 OWL2 RL 兼容的相交定义域/值域。

一个属性的多个 RDFS 定义域与值域 [RDF-SCHEMA] 被解释为交集，因此在同样理解并集的 OWL 2 DL 或 OWL 2 Full 子集中，上述补充定义并不提供任何额外信息。不应把更一般的定义域解释为例如"prov:hadActivity 可用于任何 prov:Influence"，而应解释为"任何使用 prov:hadRole 的事物（至少）是一个 prov:Influence"。（译注：此处按原文直译，原文如此；所举属性名以本附录表 6 中的 prov:hadActivity 为准。）

## B. 逆属性的命名

为了最大化互操作性，PROV-O 刻意避免定义过多的属性逆属性。实际上，它只定义了两个（prov:generated 和 prov:invalidated）。当为所有属性都定义逆属性时，建模者在做每条断言时都可以从两个逻辑等价的属性中选择。尽管这两个选项在逻辑上等价，消费这些断言的开发者却可能需要付出额外的努力来同时处理两者（例如添加 OWL 推理器，或编写代码和查询来处理两种情形）。通过优先使用其中一个而非另一个，可以减少这种额外努力。

例如，下面的第一条 PROV-O 语句（如下）可以同样容易地断言为第二条语句。但如果断言中使用的是 :hadDerivation，而客户端用 prov:wasDerivedFrom 进行查询，那么除非应用 OWL 推理（或将查询规模扩大一倍），否则不会返回任何结果。

``` example
<http://www.w3.org/TR/prov-o/>  prov:wasDerivedFrom <http://www.w3.org/TR/prov-dm/> .

   # These two statements are equivalent if prov:wasDerivedFrom is an inverse of :hadDerivation.
   # But extra effort is required to handle both cases (if one is not already using OWL reasoning).
   # We cannot assume that everybody is using OWL reasoning.
   # We do not want people to write more code and query than necessary.

<http://www.w3.org/TR/prov-dm/>     :hadDerivation  <http://www.w3.org/TR/prov-o/>  .
```

因此，PROV-O 通过鼓励建模者使用某一属性而非其逆属性来避免这种局面；优先使用的属性是 PROV-O 本体中定义的那个。断言并查询该优先属性的人无需 OWL 推理、额外代码和更大查询，即可保持同等水平的互操作性。

然而，逆属性定义的缺失会带来另一种互操作性风险。由于建模者可以自由创建适合自身需要的属性，他们可能倾向于断言本文定义的任一 PROV-O 属性的逆。

例如，由于 PROV-O 没有定义 prov:wasDerivedFrom 的逆属性，如果三位开发者更愿意按相反方向建模其断言，那么未来的溯源之网上就可能出现下面这组断言。若不使用 OWL 推理器、额外代码或更大的查询，这些断言不处于可互操作的形式。

``` example
# If PROV-O's properties' inverses are not defined, modelers may be motivated to introduce their own inverse property name.
# The following three statements are equivalent if their predicates are all inverses of prov:wasDerivedFrom.

<http://www.w3.org/TR/prov-dm/>    my:hadDerivation  <http://www.w3.org/TR/prov-o/>  .
<http://www.w3.org/TR/prov-dm/>  your:ledTo          <http://www.w3.org/TR/prov-o/>  .
<http://www.w3.org/TR/prov-dm/> their:derivedTo      <http://www.w3.org/TR/prov-o/>  .
```

为了在这两种互操作性风险之间取得平衡，本文档保留了 PROV-O 逆属性的名称。某属性逆属性的名称由其 http://www.w3.org/ns/prov#inverse 注释的值追加到 PROV 命名空间（http://www.w3.org/ns/prov#）之后确定。希望使用 PROV-O 所定义属性之逆属性的建模者应当使用本文档保留的那些名称。

例如，上面定义了 `my:hadDerivation`、`your:ledTo` 和 `their:derivedTo` 的那三位建模者，应当转而查看 prov:wasDerivedFrom 上的 http://www.w3.org/ns/prov#inverse 注释，从而确定他们应当使用属性 http://www.w3.org/ns/prov#hadDerivation。

``` example
@prefix prov: <http://www.w3.org/ns/prov#> .

# Each PROV-O property is annotated with the local name of its inverse.

prov:wasDerivedFrom
   a owl:ObjectProperty;
   rdfs:isDefinedBy <http://www.w3.org/ns/prov#>;
   prov:inverse     "hadDerivation";
   rdfs:domain  prov:Entity;
   rdfs:range   prov:Entity;
.

# Instead of defining their own, modelers should use the
# recommended inverse local name within the PROV namespace:

<http://www.w3.org/TR/prov-dm/> prov:hadDerivation <http://www.w3.org/TR/prov-o/>  .

# Following this recommendation avoids a proliferation of inverse definitions, 
# while encouraging the use of one inverse over another.
# This increases interoperability.
```

下表列出了当建模者不想使用推荐的 PROV-O 属性时应当使用的推荐逆属性名。为方便起见，此文件（http://www.w3.org/ns/prov-o-inverses）列出了最终的逆属性。

| **定义域** | **PROV-O 属性** | **推荐逆属性名** | **值域** |
|---|---|---|---|
| prov:Agent | prov:actedOnBehalfOf | prov:hadDelegate | prov:Agent |
| prov:ActivityInfluence | prov:activity | prov:activityOfInfluence | prov:Activity |
| prov:AgentInfluence | prov:agent | prov:agentOfInfluence | prov:Agent |
| prov:Entity | prov:alternateOf | prov:alternateOf | prov:Entity |
| 并集 | prov:atLocation | prov:locationOf | prov:Location |
| prov:EntityInfluence | prov:entity | prov:entityOfInfluence | prov:Entity |
| prov:Activity | prov:generated | prov:wasGeneratedBy | prov:Entity |
| 并集 | prov:hadActivity | prov:wasActivityOfInfluence | prov:Activity |
| prov:Derivation | prov:hadGeneration | prov:generatedAsDerivation | prov:Generation |
| prov:Collection | prov:hadMember | prov:wasMemberOf | prov:Entity |
| prov:Association | prov:hadPlan | prov:wasPlanOf | prov:Plan |
| prov:Entity | prov:hadPrimarySource | prov:wasPrimarySourceOf | prov:Entity |
| 并集 | prov:hadRole | prov:wasRoleIn | prov:Role |
| prov:Derivation | prov:hadUsage | prov:wasUsedInDerivation | prov:Usage |
| （未限定） | prov:influenced | prov:wasInfluencedBy | （未限定） |
| prov:Influence | prov:influencer | prov:hadInfluence | 并集 |
| prov:Activity | prov:invalidated | prov:wasInvalidatedBy | prov:Entity |
| prov:Activity | prov:qualifiedAssociation | prov:qualifiedAssociationOf | prov:Association |
| prov:Entity | prov:qualifiedAttribution | prov:qualifiedAttributionOf | prov:Attribution |
| prov:Activity | prov:qualifiedCommunication | prov:qualifiedCommunicationOf | prov:Communication |
| prov:Agent | prov:qualifiedDelegation | prov:qualifiedDelegationOf | prov:Delegation |
| prov:Entity | prov:qualifiedDerivation | prov:qualifiedDerivationOf | prov:Derivation |
| prov:Activity | prov:qualifiedEnd | prov:qualifiedEndOf | prov:End |
| prov:Entity | prov:qualifiedGeneration | prov:qualifiedGenerationOf | prov:Generation |
| 并集 | prov:qualifiedInfluence | prov:qualifiedInfluenceOf | prov:Influence |
| prov:Entity | prov:qualifiedInvalidation | prov:qualifiedInvalidationOf | prov:Invalidation |
| prov:Entity | prov:qualifiedPrimarySource | prov:qualifiedSourceOf | prov:PrimarySource |
| prov:Entity | prov:qualifiedQuotation | prov:qualifiedQuotationOf | prov:Quotation |
| prov:Entity | prov:qualifiedRevision | prov:revisedEntity | prov:Revision |
| prov:Activity | prov:qualifiedStart | prov:qualifiedStartOf | prov:Start |
| prov:Activity | prov:qualifiedUsage | prov:qualifiedUsingActivity | prov:Usage |
| prov:Entity | prov:specializationOf | prov:generalizationOf | prov:Entity |
| prov:Activity | prov:used | prov:wasUsedBy | prov:Entity |
| prov:Activity | prov:wasAssociatedWith | prov:wasAssociateFor | prov:Agent |
| prov:Entity | prov:wasAttributedTo | prov:contributed | prov:Agent |
| prov:Entity | prov:wasDerivedFrom | prov:hadDerivation | prov:Entity |
| prov:Activity | prov:wasEndedBy | prov:ended | prov:Entity |
| prov:Entity | prov:wasGeneratedBy | prov:generated | prov:Activity |
| 并集 | prov:wasInfluencedBy | prov:influenced | 并集 |
| prov:Activity | prov:wasInformedBy | prov:informed | prov:Activity |
| prov:Entity | prov:wasInvalidatedBy | prov:invalidated | prov:Activity |
| prov:Entity | prov:wasQuotedFrom | prov:quotedAs | prov:Entity |
| prov:Entity | prov:wasRevisionOf | prov:hadRevision | prov:Entity |
| prov:Activity | prov:wasStartedBy | prov:started | prov:Entity |

表 5（原文编号如此，即"逆属性命名表"）：逆属性的名称。

## C. 自 WD-prov-o-20120724 以来的变更

本附录为非规范性内容。

-   将 prov:hadRole 的定义域改述为"Association 或 InstantaneousEvent"，以取代原先逐一枚举 InstantaneousEvent 子类（"Association 或 End 或 Generation 或 Invalidation 或 Start 或 Usage"）的写法。
-   将 prov:Source 更名为 prov:PrimarySource，将 prov:qualifiedSource 更名为 prov:qualifiedPrimarySource。
-   重写了示例，除展示 prov:asInBundle 与 prov:mentionOf（后被移至单独的 Note）中的包之外，避免使用 TriG 命名图语法。并添加了对 TriG 的引用。
-   细化了部分示例，使用诸如 `:illustration_usage` 这样更具描述性的资源名，而非 `:usage_1`。
-   修正命名不一致：将 prov:hadOriginalSource 改为 prov:hadPrimarySource。
-   重新表述了 prov:EntityInfluence、prov:ActivityInfluence 和 prov:AgentInfluence 的定义，使其与超类 prov:Influence 的定义对齐。
-   根据 PROV-DM 更新了 prov:Start 和 prov:End 的定义。
-   将 prov:wasInformedBy 的属性链从"qualifiedCommunication o entity 为 wasInformedBy 的子属性"修正为"prov:qualifiedCommunication o prov:activity 为 wasInformedBy 的子属性"。
-   移除了 prov:mentionOf 和 prov:asInBundle，它们已被迁移至单独的 Note。
-   添加了鼓励使用 prov:Influence 更具体形式的注释。
-   添加了对其他"带日期"PROV 文档的统一引用。
-   添加了前缀命名空间表（表 1）。
-   添加了"与本文档的一致性"一节。
-   修正了 PROV-O 的 OWL 子集一节中违反 RL 的 Turtle 语法（此前缺少 owl:unionOf）。
-   更新了致谢一节中用于制作本文档的工具的署名。
-   重写了扩展术语一节的叙述与示例，以更好地突显每个术语。

## D. 自 CR-prov-o-20121211 以来的变更

本附录为非规范性内容。

-   更新了交叉参考词条 prov:hadGeneration 中的示例，加入 prov:activity 属性。
-   将类与谓词词条从字母顺序重排为更自然的叙述顺序。
-   添加了术语索引，以便利印刷版本文档的阅读。
-   修正拼写错误：'iteself' 改为 'itself'。
-   移除了附录 B 第三个示例中不准确的属性特征（AsymmetricProperty、IrreflexiveProperty）。
-   在起点术语一节添加注释，说明 rdf:type 和 rdfs:label 用于表达 PROV-DM 的 prov:type 与 prov:label。
-   将 prov:value 过时的定义更新为与 PROV-DM 一致（即"提供一个作为实体直接表示的值"）。
-   将 prov:wasDerivedFrom 过时的定义更新为与 PROV-DM 一致（即"派生是一个实体到另一个实体的转换、对某实体的更新并产生新实体，或基于某个在先实体构造新实体"）。
-   在 Invalidation 与 invalidatedAtTime 的示例中添加了 xsd:dateType 数据类型。
-   修正了交叉参考示例中一些错误的 wasAttributedTo/wasAssociatedWith。
-   更改了本文档状态一节：向 PROV 系列文档添加了新文档，并移除了"如何阅读"一节，改为指向 PROV-OVERVIEW。
-   将所有 URL 更改为 PROV 文档的地址。

## E. 自 PR-prov-o-20130312 以来的变更

本附录为非规范性内容。

-   修正了 alternateOf 示例中的拼写错误：:london_forecast_043 改为 :london_forecast_0413。
-   更改了 Organization（新）与 Person（新）定义中的大小写。

## F. 致谢

本附录为非规范性内容。

本文档由 PROV 工作组（PROV Working Group）制作，其内容反映了工作组全体成员的广泛讨论。编辑特别感谢 PROV 工作组的 W3C 联络人 Sandro Hawke（W3C/MIT）和 Ivan Herman（W3C/ERCIM）。

编辑感谢以下人士的宝贵贡献：Tom Baker、David Booth、Robert Freimuth、Satrajit Ghosh、Ralph Hodgson、Renato Iannella、Jacek Kopecky、James Leigh、Jacco van Ossenbruggen、Alan Ruttenberg、Reza Samavi 和 Antoine Zimmermann。

本文档发布时 PROV 工作组的成员包括：Ilkay Altintas（特邀专家）、Reza B'Far（Oracle Corporation）、Khalid Belhajjame（曼彻斯特大学）、James Cheney（爱丁堡大学信息学院）、Sam Coppens（iMinds－根特大学）、David Corsar（阿伯丁大学计算机科学系）、Stephen Cresswell（英国国家档案馆）、Tom De Nies（iMinds－根特大学）、Helena Deus（爱尔兰国立大学高威 DERI Galway）、Simon Dobson（特邀专家）、Martin Doerr（研究与技术基金会－希腊 FORTH）、Kai Eckert（特邀专家）、Jean-Pierre EVAIN（欧洲广播联盟 EBU-UER）、James Frew（特邀专家）、Irini Fundulaki（研究与技术基金会－希腊 FORTH）、Daniel Garijo（马德里理工大学本体工程组，西班牙）、Yolanda Gil（特邀专家）、Ryan Golden（Oracle Corporation）、Paul Groth（阿姆斯特丹自由大学）、Olaf Hartig（特邀专家）、David Hau（美国国家癌症研究所 NCI）、Sandro Hawke（W3C/MIT）、Jörn Hees（德国人工智能研究中心 DFKI Gmbh）、Ivan Herman（W3C/ERCIM）、Ralph Hodgson（TopQuadrant）、Hook Hua（特邀专家）、Trung Dong Huynh（南安普顿大学）、Graham Klyne（牛津大学）、Michael Lang（Revelytix, Inc.）、Timothy Lebo（伦斯勒理工学院）、James McCusker（伦斯勒理工学院）、Deborah McGuinness（伦斯勒理工学院）、Simon Miles（特邀专家）、Paolo Missier（纽卡斯尔大学计算科学学院）、Luc Moreau（南安普顿大学）、James Myers（伦斯勒理工学院）、Vinh Nguyen（莱特州立大学）、Edoardo Pignotti（阿伯丁大学计算机科学系）、Paulo da Silva Pinheiro（伦斯勒理工学院）、Carl Reed（开放地理空间联盟 OGC）、Adam Retter（特邀专家）、Christine Runnegar（特邀专家）、Satya Sahoo（特邀专家）、David Schaengold（Revelytix, Inc.）、Daniel Schutzer（FSTC，金融服务技术联合会）、Yogesh Simmhan（特邀专家）、Stian Soiland-Reyes（曼彻斯特大学）、Eric Stephan（美国西北太平洋国家实验室）、Linda Stewart（英国国家档案馆）、Ed Summers（美国国会图书馆）、Maria Theodoridou（研究与技术基金会－希腊 FORTH）、Ted Thibodeau（OpenLink Software Inc.）、Curt Tilmes（美国国家航空航天局）、Craig Trim（IBM Corporation）、Stephan Zednik（伦斯勒理工学院）、Jun Zhao（牛津大学）、Yuting Zhao（阿伯丁大学计算机科学系）。

编辑还感谢协助创建 PROV-O 本体及本文档部分内容的工具的开发者们。没有这些出色的工具，开发 PROV-O 的乐趣将大打折扣。

-   斯坦福的 Protege，用于编辑本体。
-   Dave Beckett 的 rapper，用于对如此多示例进行反复的序列化检查。
-   Cosmin Basca 的 SuRF，用于简化本页交叉参考部分的构建。
-   rdflib 的创建者、贡献者和维护者，用于简化本页交叉参考部分的构建。
-   Alvaro Graves 的 LODSpeaKr，用于通过对 PROV-O 的 SPARQL 查询构建本页的部分内容。
-   Silvio Peroni 的 LODE，用于本页交叉参考部分的 CSS 样式。
-   Robin Berjon 的 respec，用于处理 W3C 样式。

## G. 参考文献

### G.1 规范性参考文献

\[IRI\]  
M. Duerst, M. Suignard. Internationalized Resource Identifiers (IRI). January 2005. Internet RFC 3987. URL: http://www.ietf.org/rfc/rfc3987.txt

\[OWL2-OVERVIEW\]  
W3C OWL Working Group. OWL 2 Web Ontology Language: Overview. 27 October 2009. W3C Recommendation. URL: http://www.w3.org/TR/2009/REC-owl2-overview-20091027/

\[PROV-CONSTRAINTS\]  
James Cheney; Paolo Missier; Luc Moreau; eds. Constraints of the PROV Data Model. 30 April 2013, W3C Recommendation. URL: http://www.w3.org/TR/2013/REC-prov-constraints-20130430/

\[PROV-DM\]  
Luc Moreau; Paolo Missier; eds. PROV-DM: The PROV Data Model. 30 April 2013, W3C Recommendation. URL: http://www.w3.org/TR/2013/REC-prov-dm-20130430/

\[PROV-N\]  
Luc Moreau; Paolo Missier; eds. PROV-N: The Provenance Notation. 30 April 2013, W3C Recommendation. URL: http://www.w3.org/TR/2013/REC-prov-n-20130430/

\[RDF-CONCEPTS\]  
Graham Klyne; Jeremy J. Carroll. Resource Description Framework (RDF): Concepts and Abstract Syntax. 10 February 2004. W3C Recommendation. URL: http://www.w3.org/TR/2004/REC-rdf-concepts-20040210/

\[RFC2119\]  
S. Bradner. Key words for use in RFCs to Indicate Requirement Levels. March 1997. Internet RFC 2119. URL: http://www.ietf.org/rfc/rfc2119.txt

\[XMLSCHEMA11-2\]  
Henry S. Thompson; et al. W3C XML Schema Definition Language (XSD) 1.1 Part 2: Datatypes. 5 April 2012. W3C Recommendation URL: http://www.w3.org/TR/2012/REC-xmlschema11-2-20120405/

### G.2 说明性参考文献

\[LD-Patterns-QR\]  
Leigh Dodds; Ian Davis. Qualified Relation. modified 31 May 2012, accessed 01 June 2012 URL: http://patterns.dataincubator.org/book/qualified-relation.html

\[OWL2-PRIMER\]  
Pascal Hitzler; Markus Krötzsch; Bijan Parsia; Peter F. Patel-Schneider; Sebastian Rudolph. OWL 2 Web Ontology Language:Primer. 27 October 2009. W3C Recommendation. URL: http://www.w3.org/TR/2009/REC-owl2-primer-20091027/

\[PROV-AQ\]  
Graham Klyne; Paul Groth; eds. Provenance Access and Query. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-aq-20130430/

\[PROV-DC\]  
Daniel Garijo; Kai Eckert; eds. Dublin Core to PROV Mapping. 30 April 2013, W3C Note. URL : http://www.w3.org/TR/2013/NOTE-prov-dc-20130430/

\[PROV-DICTIONARY\]  
Tom De Nies; Sam Coppens; eds. PROV-Dictionary: Modeling Provenance for Dictionary Data Structures. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-dictionary-20130430/

\[PROV-LINKS\]  
Luc Moreau; Timothy Lebo; eds. Linking Across Provenance Bundles. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-links-20130430/

\[PROV-OVERVIEW\]  
Paul Groth; Luc Moreau; eds. PROV-OVERVIEW: An Overview of the PROV Family of Documents. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-overview-20130430/

\[PROV-PRIMER\]  
Yolanda Gil; Simon Miles; eds. PROV Model Primer. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-primer-20130430/

\[PROV-SEM\]  
James Cheney; ed. Semantics of the PROV Data Model. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-sem-20130430.

\[PROV-XML\]  
Hook Hua; Curt Tilmes; Stephan Zednik; eds. PROV-XML: The PROV XML Schema. 30 April 2013, W3C Note. URL: http://www.w3.org/TR/2013/NOTE-prov-xml-20130430/

\[RDF-SCHEMA\]  
Dan Brickley; Ramanathan V. Guha. RDF Vocabulary Description Language 1.0: RDF Schema. 10 February 2004. W3C Recommendation. URL: http://www.w3.org/TR/2004/REC-rdf-schema-20040210/

\[TRIG\]  
Chris Bizer; Richard Cyganiak. The TriG Syntax. modified 30 July 2007, accessed 05 November 2012 URL: http://wifo5-03.informatik.uni-mannheim.de/bizer/trig/

（全文完 · 99 页）
