# SKOS Primer（中文全译）

> 原文：Skos Primer (W3C).pdf ｜ 来源：W3C ｜ 原文页数：29 页

## 摘要

SKOS——简单知识组织系统（Simple Knowledge Organization System）——提供了一种模型，用于表达概念体系的基本结构与内容，例如叙词表、分类方案、主题标目表、分类体系、大众分类（folksonomy）以及其他类似类型的受控词汇表。作为资源描述框架（Resource Description Framework，RDF）的一种应用，SKOS 使概念可以在万维网上组合与发布、与 Web 上的数据相链接，并与其他概念体系集成。

本文档面向希望使用 SKOS 来表示其概念体系的用户，是一本使用指南。

在基本 SKOS 中，概念性资源（概念）用 URI 标识，以一种或多种自然语言的字符串作标签，用各种类型的注释加以文档化，在非正式的层次结构和关联网络中彼此建立语义关系，并聚合成概念体系。

在高级 SKOS 中，概念性资源可以跨概念体系建立映射，并可分组成有标签的或有序的集合。可以在概念的标签之间指定关系。最后，SKOS 词汇表本身也可以被扩展以适应特定实践共同体的需要，或与其他建模词汇表结合使用。

本文档是《SKOS 参考》的配套读物，后者提供关于 SKOS 的规范性参考。

## 本文档的状态

（本节描述本文档发布时的状态。其他文档可能取代本文档。W3C 出版物列表以及本技术报告的最新修订版可在 W3C 技术报告索引 http://www.w3.org/TR/ 中找到。）

本文档是由语义网部署工作组（Semantic Web Deployment Working Group）发布的工作组备忘录（Working Group Note），该工作组是 W3C 语义网活动（Semantic Web Activity）的一部分。本版本是对 2009 年 6 月 15 日前一版工作草案的更新。本版本包含若干微小的编辑性修改，并删除了一个示例，该示例曾建议在标签中通过某种方式引用一种标记系统（例如符号式标记），而这种标记系统并不对应任何自然语言。这一建议被认为与 IETF 最佳现行实践 47（Best Current Practice 47，关于使用标签标识语言）不一致。用户可以考虑使用 SKOS 扩展词汇表（SKOS Extension vocabulary）来支持其他标记系统。

本文档是 2009 年 8 月 18 日的《SKOS 简单知识组织系统参考》（SKOS Simple Knowledge Organization System Reference）W3C 推荐标准的配套文档。

关于本文档的意见可发送至 public-swd-wg@w3.org；请在主题行中包含文字"SKOS comment"。所有发送到该地址的邮件均可在公共存档中查看。

本文档由一个依照 2004 年 2 月 5 日 W3C 专利政策（W3C Patent Policy）运作的工作组编写。W3C 维护着与该工作组交付物相关的任何专利披露的公开清单；该页面还包含披露专利的说明。若某人确知某项专利包含必要权利要求（Essential Claim(s)），则必须依照 W3C 专利政策第 6 节披露该信息。

以工作组备忘录的形式发布并不意味着获得 W3C 会员的认可。本文档是一份草案，可能随时被其他文档更新、取代或废止。将本文档引用为"进行中的工作"（work in progress）以外的任何东西都是不恰当的。

## 目录

- 1 引言
- 2 SKOS 要素
  - 2.1 概念
  - 2.2 标签
    - 2.2.1 首选词法标签
    - 2.2.2 备选词法标签
    - 2.2.3 隐藏词法标签
  - 2.3 语义关系
    - 2.3.1 上位/下位关系
    - 2.3.2 关联关系
  - 2.4 文档注释
  - 2.5 概念体系
- 3 在语义网上联结知识组织系统
  - 3.1 概念体系映射
  - 3.2 概念体系的复用与扩展
  - 3.3 主题标引与 SKOS
- 4 高级 SKOS：当知识组织系统不再"简单"时
  - 4.1 概念的集合
  - 4.2 高级文档特性
  - 4.3 标签之间的关系
  - 4.4 概念的组配
  - 4.5 传递性层次结构
  - 4.6 标记
  - 4.7 关于特化 SKOS 模型
- 5 将 SKOS 与其他建模方法相结合
  - 5.1 在 SKOS 之外使用标签
  - 5.2 SKOS 概念与 OWL 类
  - 5.3 SKOS、RDF 数据集与信息包含
- 参考文献
- 致谢
- 附录：ISO-2788/5964 与 SKOS 构件之间的对应关系

## 1 引言

简单知识组织系统（Simple Knowledge Organization System，SKOS）是一个 RDF 词汇表，用于表示半形式化的**知识组织系统**（knowledge organization systems，KOS），例如叙词表、分类体系、分类方案和主题标目表。由于 SKOS 建立在资源描述框架（RDF）[RDF-PRIMER] 之上，这些表示是机器可读的，可以在软件应用之间交换，并发布在万维网上。

SKOS 的设计目标是为把既有的组织系统移植到语义网提供一条低成本的迁移路径。SKOS 还提供一种轻量、直观的概念建模语言，用于开发和共享新的知识组织系统。它可以单独使用，也可以与更形式化的语言（如 Web 本体语言 OWL [OWL]）结合使用。SKOS 还可以被视为一种桥接技术：它填补了 OWL 等本体语言严格的逻辑形式体系，与以社交标签应用为代表的 Web 协作工具那种混乱、非正式、弱结构化的世界之间所缺失的一环。

SKOS 的目标并不是取代原有概念词汇表在其初始使用场景中的地位，而是允许它们被移植到一个基于简化模型的共享空间中，从而实现更广泛的复用和更好的互操作性。

### 1.1 关于本 Primer

本文档旨在帮助对 RDF 有基本了解的用户将其概念体系表示并发布为 SKOS 数据。本 Primer 力图通过入门性示例来指导 SKOS 词汇表的使用。

关于 SKOS 词汇表全部要素（包括其参考语义）的系统性论述，读者应查阅规范性的《SKOS 参考》[SKOS-REFERENCE]。在类和属性的层次上，可以通过点击文中出现的相应词汇（例如 skos:Concept）来查阅。关于 SKOS 的用例以及指导其设计的需求概览，读者应查阅《SKOS 用例与需求》[SKOS-UCR]。

本 Primer 与《SKOS 参考》[SKOS-REFERENCE] 一起，取代了早先的《SKOS Core 指南》[SWBP-SKOS-CORE-GUIDE] 和《SKOS Core 词汇表规范》[SWBP-SKOS-CORE-SPEC]，这两份文档现已弃用。

第 2 章讲解 SKOS 模型的基本特性。在这一章中，读者将看到表示知识组织系统时最常用的一组词汇要素。第 3 章向读者展示如何为这些表示增值：或者将它们彼此链接，或者将它们与其他类型的语义网资源相关联。预计许多 SKOS 应用会采用第 3 章介绍的某些特性。第 4 章聚焦于更高级的表示需求，这类需求可能只有少数 SKOS 应用需要。第 5 章讨论 SKOS 与其他建模方法（具体而言是 OWL）的结合使用。

#### 关于本 Primer 中的示例

本指南中的大多数示例都以 Turtle 这一 RDF 语法 [TURTLE] 给出，即 RDF 图的一种序列化。以 Turtle 序列化的示例如下面的代码行所示：

```
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>.
@prefix ex: <http://www.example.com/>.

ex:aResource ex:aProperty ex:anotherResource;
  ex:anotherProperty "An RDF Literal"@en.
```

上面的代码等价于以下用 RDF/XML 参考语法 [RDF/XML-SYNTAX] 表示的表达式：

```
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" 
         xmlns:ex="http://www.example.com/">
<rdf:Description rdf:about="http://www.example.com/aResource">
  <ex:aProperty rdf:resource="http://www.example.com/anotherResource"/>
  <ex:anotherProperty xml:lang="en">An RDF Literal</ex:anotherProperty>
</rdf:Description>
</rdf:RDF>
```

为简洁起见，示例中省略了若干命名空间声明。这既适用于标准命名空间（SKOS、RDF/RDFS [RDF-PRIMER]、OWL [OWL] 和都柏林核心 Dublin Core [DC]），也适用于为示例自造的命名空间。一般而言，这些命名空间可以按如下代码声明：

```
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix ex: <http://www.example.com/> .
@prefix ex1: <http://www.example.com/1/> .
@prefix ex2: <http://www.example.com/2/> .
```

## 2 SKOS 要素

本章介绍 SKOS 模型的核心，即表示大多数知识组织系统所需的特性，正如多数用例中所观察到的那样 [SKOS-UCR]。

在基本 SKOS 中，概念性资源（概念）可以用 URI 标识，以一种或多种自然语言的词法字符串作标签，用各种类型的注释加以文档化，在非正式的层次结构和关联网络中彼此建立语义关系，并聚合成概念体系。

### 2.1 概念

SKOS 词汇表的基本要素是**概念**（concept）。概念是**思维单元**（units of thought）[WillpowerGlossary]——观念、含义，或（某些类别的）事物与事件——它们是许多知识组织系统的基础 [SKOS-UCR]。因此，概念作为抽象实体存在于头脑中，独立于用来标注它们的语词。

SKOS 引入了 `skos:Concept` 类，使实现者可以断言某个给定资源是一个概念。这通过两步完成：

1. 创建（或复用）一个统一资源标识符（URI [URI]）来唯一标识该概念。
2. 在 RDF 中使用属性 `rdf:type` 断言由该 URI 标识的资源属于 `skos:Concept` 类型。

例如：

```
<http://www.example.com/animals> rdf:type skos:Concept.
```

使用上文定义的命名空间前缀 `ex`，这也可以在 Turtle 中更紧凑地表示为：

```
ex:animals rdf:type skos:Concept.
```

用 SKOS 发布概念体系，可以方便地在语义网上的资源描述中引用这些概念。我们鼓励实现者在铸造概念 URI 时使用 HTTP URI，因为这类 URI 可解析为能用标准 Web 技术访问的表示。关于语义网上 URI 的更多信息，参见《语义网的 Cool URI》[COOLURIS] 和《发布 RDF 词汇表的最佳实践配方》[RECIPES]。

### 2.2 标签

对概念最初的刻画，就是在自然语言中用来指称它们的表达式：它们的**标签**（labels）。SKOS 提供三个属性把标签附加到概念性资源上：`skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel`。每个属性都为其引入的标签赋予特定的地位，从强式的、单义的指称关系，一直到仅用于辅助检索的字符串。这些属性被形式化地定义为两两不相交。这意味着，例如，如果一个概念将同一字面量既作为其首选标签又作为其备选标签，即为错误。

正如《SKOS 参考》第 5 章所规定的，`skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 提供的是简单标签。它们都是 `rdfs:label` 的子属性，用于把一个 `skos:Concept` 链接到一个 RDF 简单字面量（plain literal），后者即一个字符串（例如 `"love"`）加上一个可选的语言标签（例如 `"en-US"`）[RDF-CONCEPTS]。

#### 2.2.1 首选词法标签

`skos:prefLabel` 属性使我们可以为资源指派一个首选词法标签。在标引系统中用作**叙词**（descriptor）的语词 [WillpowerGlossary] 就可以用这个属性来表示，如下例所示：

```
ex:animals rdf:type skos:Concept;
  skos:prefLabel "animals".
```

RDF 简单字面量在形式上被定义为带可选语言标签的字符串。SKOS 由此支持一种简单形式的多语标签：通过词法标签的语言标签将其适用范围限定于某一特定语言。下面的示例展示了一个概念如何获得一个英语首选标签和一个法语首选标签：

```
ex:animals rdf:type skos:Concept;
  skos:prefLabel "animals"@en;
  skos:prefLabel "animaux"@fr.
```

注意，**首选**（preferred）标签的涵义意味着：正如《SKOS 参考》[SKOS-REFERENCE] 第 5 章所解释的，每个语言标签下一个资源只能有一个此类标签。

遵循知识组织系统设计的惯例，概念的首选标签也可以用来在一个知识组织系统及其应用中无歧义地表示该概念。因此，尽管 SKOS 数据模型并未在形式上强制，我们仍建议：在任何给定语言标签下，同一知识组织系统中的任何两个概念都不应被赋予相同的首选词法标签。

#### 2.2.2 备选词法标签

`skos:altLabel` 属性使我们可以为概念指派一个备选词法标签。当需要在概念的首选标签之外再附加标签时，例如需要表示同义词时，这一属性尤其有用：

```
ex:animals rdf:type skos:Concept;
  skos:prefLabel "animals"@en;
  skos:altLabel "creatures"@en;
  skos:prefLabel "animaux"@fr;
  skos:altLabel "créatures"@fr.
```

注意，表示首选标签的同义词并不是 `skos:altLabel` 的唯一用途。**近义词**（near-synonyms）、缩写和首字母缩略词也可以用同样的方式表示：

```
ex:fao rdf:type skos:Concept;
  skos:prefLabel "Food and Agriculture Organization"@en;
  skos:altLabel "FAO"@en.
```

**关于上移登录（upward posting）的说明：** 也可以用 `skos:altLabel` 来表示**上移登录** [ISO-2788] 的情形。也就是说，当一个概念聚合了若干更专门的概念，而这些专门概念并未在所考察的知识组织系统中被明确引入为概念时：

```
ex:rocks rdf:type skos:Concept;
  skos:prefLabel "rocks"@en;
  skos:altLabel "basalt"@en;
  skos:altLabel "granite"@en;
  skos:altLabel "slate"@en.
```

然而，尽管 SKOS 并不打算取代既有的知识组织系统设计指南 [ISO-2788, BS8723-2]，读者仍应知道，并不推荐使用上移登录。针对这一领域，一个更恰当的知识组织系统会为所考虑的每一种岩石（玄武岩、花岗岩和板岩）各引入一个 `skos:Concept`，并将其断言为 `ex:rock` 的下位概念。

#### 2.2.3 隐藏词法标签

**隐藏词法标签**（hidden lexical label）通过 `skos:hiddenLabel` 属性表示，是资源的一个词法标签：知识组织系统设计者希望该字符串能被执行基于文本的标引和检索操作的应用所访问，但**不**希望该标签在其他场合显示。例如，隐藏标签可以用来收录其他词法标签的误拼变体。例如：

```
ex:animals rdf:type skos:Concept;
  skos:prefLabel "animaux"@fr;
  skos:altLabel "bêtes"@fr;
  skos:hiddenLabel "betes"@fr.
```

### 2.3 语义关系

在知识组织系统中，**语义关系**（semantic relations）对于定义概念起着关键作用。一个概念的含义不仅由其标签中的自然语言语词定义，还由它与词汇表中其他概念的链接定义。参照叙词表等词汇表所使用的关系的基本范畴 [ISO2788]，SKOS 提供三个标准属性：

- `skos:broader` 和 `skos:narrower` 支持表示层次性链接，例如一个**属**（genus）与其更具体的**种**（species）之间的关系，或者（依解释而定）一个**整体**（whole）与其**部分**（parts）之间的关系；
- `skos:related` 支持表示关联性（非层次性）链接，例如某一类型的**事件**与通常**参与**该事件的一类实体之间的关系。`skos:related` 的另一种用法是在两个范畴之间使用——二者之中没有一个比另一个更一般或更具体。注意，`skos:related` 支持表示关联性（非层次性）链接，因此也可用来表示那些不打算作为层次关系的部分—整体链接。

#### 2.3.1 上位/下位关系

要断言一个概念在含义上比另一个概念更宽（即更一般），使用 `skos:broader` 属性。`skos:narrower` 属性用于断言相反的情形，即一个概念在含义上比另一个概念更窄（即更具体）。例如：

```
ex:animals rdf:type skos:Concept;
  skos:prefLabel "animals"@en;
  skos:narrower ex:mammals.
ex:mammals rdf:type skos:Concept;
  skos:prefLabel "mammals"@en;
  skos:broader ex:animals.
```

与知识组织系统中的常见情形一样，一个 SKOS 概念可以同时挂接多个上位概念。例如，概念 `ex:dog` 可以同时以 `ex:mammals` 和 `ex:domesticatedAnimals` 作为上位概念。

**关于 `skos:broader` 方向的说明：** 出于历史原因，`skos:broader` 属性的名称（"broader" 一词）并未明确指示其方向。"broader" 在此应读作"有更宽泛的概念"（has broader concept）；一条 `skos:broader` 陈述的主语是断言中涉及的那个更具体的概念，其宾语是更一般的概念。

**关于隐式 `skos:broader`/`skos:narrower` 陈述的说明：** 属性 `skos:broader` 与 `skos:narrower` 互为逆属性。只要概念 X 比概念 Y 更宽，那么依照 SKOS 数据模型 [SKOS-REFERENCE]，Y 就是 X 的一个下位概念。这可以用来精简 SKOS 表示所包含的信息，使之更高效。例如，在上面的例子中，如果在使用该概念体系数据之前，先用 OWL 推理器从陈述 `ex:animals skos:narrower ex:mammals` 推出该陈述，那么 `ex:mammals skos:broader ex:animals` 这条陈述就可以省略。

在许多情况下，概念体系中的层次关系可以被视为传递性的 [OWL]。如果 `ex:animals` 比 `ex:mammals` 更宽，而后者又比 `ex:cats` 更宽，那么断言 `ex:animals` 比 `ex:cats` 更宽是合理的。然而，也存在更"脏"的层次结构——尤其是在不同于那些精心设计的标准叙词表的知识组织系统中——在那里这种特性会被认为并不恰当。试考虑这样一个例子：`ex2:vehicles` 被认为比 `ex2:cars` 更宽，而 `ex2:cars` 又被断言比 `ex2:wheels` 更宽。如果"wheels"被自动推断为"vehicles"的下位概念，就可能产生问题。SKOS 通过**不**把 `skos:broader` 和 `skos:narrower` 定义为一般意义上的传递属性，预见了此类问题。有意表示"传递性层次结构"的读者，请阅读第 4.5 节，其中给出了一种在保持与本章定义的 `skos:broader` 语义相兼容的同时实现这一目标的方法。

**关于"非传递"与"反传递"之别的说明：** SKOS 模型并未声明 `skos:broader` 和 `skos:narrower` 是传递性的。但这并不意味着这些属性是**反传递的**（intransitive）。设概念 `cats` 比概念 `mammals` 更窄，后者又比 `animals` 更窄：人们既可以断言 `cats` 也比 `animals` 更窄，同时仍与 SKOS 模型相容。不把 `skos:broader` 指定为传递属性，其含义只是：不能通过应用 SKOS 公理在 `cats` 与 `animals` 之间**推断**出任何新的 `skos:broader` 陈述。这并**不**阻止 SKOS 概念体系的发布者去**断言**反映局部传递行为的层次陈述。

类似地，SKOS 也不假设层次关系默认是非自反的。在许多叙词表指南中，概念比自身更宽是被禁止的。然而，在经典叙词表之外的一些特殊情形中，可能出现自反的 `skos:broader` 陈述。试考虑把一个既有的 RDFS/OWL 本体转换为 SKOS 概念体系的做法。在这种情况下，把每一条 `rdfs:subClassOf` 陈述重新解释为一条 `skos:broader` 陈述是合理的。然而，`rdfs:subClassOf` 是一个自反属性，也就是说，对每个类 `C`，陈述 `C rdfs:subClassOf C` 为真 [OWL]。在这种情形下，每个概念都会把自身包含在它的上位概念之中。

基本 SKOS 未覆盖层次关系类型之间的区分：例如，实例—类关系与部分—整体关系。有兴趣的读者可以参阅第 4.7 节，其中描述了如何创建语义关系的特化来处理这一问题。

#### 2.3.2 关联关系

要断言两个概念之间的关联关系，可以使用 `skos:related`：

```
ex:birds rdf:type skos:Concept;
  skos:prefLabel "birds"@en;
  skos:related ex:ornithology.
ex:ornithology rdf:type skos:Concept;
  skos:prefLabel "ornithology"@en.
```

如《SKOS 参考》[SKOS-REFERENCE] 所述，`skos:related` 属性是对称的 [OWL]。例如，由上面的 RDF 图可以得出：`ex:ornithology` 是一条以 `ex:birds` 为宾语的 `skos:related` 陈述的主语。

**关于 `skos:related`（非）传递性的说明：** 读者应当知道，在 SKOS 数据模型中，`skos:related` 并未被定义为传递属性。传递的 `skos:related` 可能带来不希望的后果，如下例所示：

```
ex:renaissance skos:related ex:humanism.
ex:humanism skos:related ex:philosophicalAnthropology.
ex:philosophicalAnthropology skos:related ex:philosophyOfMind.
ex:philosophyOfMind skos:related ex:cognitiveScience.
```

如果 `skos:related` 是传递的，那么 `ex:renaissance` 将与 `ex:cognitiveScence` **直接**相关。虽然每一条单独的陈述都说得通，但推断出的那条陈述可能并不符合知识组织系统设计者的本意。

**关于层次与关联混用的说明：** `skos:broader` 的传递闭包与 `skos:related` 不相交。如果资源 A 与 B 通过 `skos:related` 相关联，那么从 A 到 B 就绝不应存在一条由 `skos:broader` 关系构成的链。对 `skos:narrower` 同样如此。

### 2.4 文档注释

正如许多知识组织系统指南所强调的，语义关系对于定义概念至关重要。然而，除了这些结构化的刻画之外，概念有时还需要借助人类可读的（"非正式的"）文档来进一步定义，例如**范围注释**（scope notes）或**定义**（definitions）。

SKOS 提供 `skos:note` 属性用于一般性文档目的。受 [ISO2788]、[BS8723-2] 等既有知识组织系统指南的启发，该属性被进一步特化为 `skos:scopeNote`、`skos:definition`、`skos:example` 和 `skos:historyNote`，以适应更具体的文档类型。

`skos:scopeNote` 提供关于概念预期含义的某些（可能是部分的）信息，尤其是标明在标引实践中该概念的使用如何受到限定。下面的示例改编自 [ISO2788]：

```
ex:microwaveFrequencies skos:scopeNote 
    "Used for frequencies between 1GHz to 300Ghz"@en.
```

`skos:definition` 提供对概念预期含义的完整解释。下面的示例改编自 [ISO2788]：

```
ex:documentation skos:definition 
    "the process of storing and retrieving information 
    in all fields of knowledge"@en.
```

`skos:example` 提供概念使用的一个示例：

```
ex:organizationsOfScienceAndCulture skos:example 
    "academies of science, general museums, world fairs"@en.
```

`skos:historyNote` 描述概念含义或形式上的重大变化：

```
ex:childAbuse skos:historyNote 
    "estab. 1975; heading was: Cruelty to children [1952-1975]"@en.
```

除了这些面向概念体系用户的注释之外，SKOS 还包括两个对知识组织系统管理者或编辑者有用的 `skos:note` 特化：`skos:editorialNote` 和 `skos:changeNote`。

`skos:editorialNote` 提供有助于行政性内务管理的信息，例如对尚待完成的编辑工作的提醒，或对未来可能进行的编辑变更的警示：

```
ex:doubleclick skos:editorialNote "Review this term after company merger 
                                  complete"@en.
ex:folksonomy skos:editorialNote "Check spelling with Thomas Vander Wal"@en.
```

`skos:changeNote` 记录对概念的细粒度变更，用于管理与维护的目的：

```
ex:tomato skos:changeNote 
  "Moved from under 'fruits' to under 'vegetables' by Horace Gray"@en.
```

值得注意的是，`skos:note` 与其各个特化之间的层次链接，使得与某个概念相关联的全部文档都能以一种直接的方式检索到。每一条 `skos:definition` 都是一条 `skos:note`，每一条 `skos:scopeNote` 都是一条 `skos:note`，依此类推。

如上所示，SKOS 文档属性可以简单地与 RDF 简单字面量一起使用。第 4.2 节将说明还存在其他可用模式，因为这些属性的值域并不限于字面量。不过，简单字面量的一个重要特性是可以像标签属性那样使用语言标签。因此文档可以多种语言提供：

```
ex:pineapples rdf:type skos:Concept;
  skos:prefLabel "pineapples"@en;
  skos:prefLabel "ananas"@fr;
  skos:definition "The fruit of plants of the family Bromeliaceae"@en;
  skos:definition
        "Le fruit d'une plante herbacée de la famille des broméliacées"@fr.
```

在结束本章之前，还需要指出：也可以使用其他非 SKOS 属性来为概念建立文档。例如，可以用都柏林核心（Dublin Core）[DC] 的 `dct:creator` 属性指向创建该概念的人：

```
ex:madagascarFishEagle dct:creator [ foaf:name "John Smith" ].
```

### 2.5 概念体系

概念可以作为独立实体创建和使用。然而，尤其是在标引实践中，概念通常出现在精心编制的词汇表中，例如叙词表或分类方案。SKOS 借助 `skos:ConceptScheme` 类提供了表示此类知识组织系统的手段。

下面的示例展示如何定义一个概念体系资源（表示一部叙词表），并用都柏林核心 [DC] 的 `dct:title` 和 `dct:creator` 属性描述该资源：

```
ex:animalThesaurus rdf:type skos:ConceptScheme;
  dct:title "Simple animal thesaurus";
  dct:creator ex:antoineIsaac.
```

概念体系资源一经创建，就可以用 `skos:inScheme` 属性将其与所含概念链接起来：

```
ex:mammals rdf:type skos:Concept;
  skos:inScheme ex:animalThesaurus.
ex:cows rdf:type skos:Concept;
  skos:broader ex:mammals;
  skos:inScheme ex:animalThesaurus.
ex:fish rdf:type skos:Concept;
  skos:inScheme ex:animalThesaurus.
```

为了提供对上位/下位概念层次结构入口的高效访问，SKOS 定义了 `skos:hasTopConcept` 属性。该属性允许把概念体系与其所包含的（可能为数众多的）最一般的概念链接起来，如（续写的）动物叙词表示例所示：

```
ex:animalThesaurus rdf:type skos:ConceptScheme;
  skos:hasTopConcept ex:mammals;
  skos:hasTopConcept ex:fish.
```

概念体系是为表示传统词汇表而设计的，我们鼓励设计者在编制 SKOS 概念体系时遵循既有的知识组织系统指南（例如 [ISO2788] 或 [BS8723-2]）。例如，如第 2.2 节所述，同一概念体系中的概念在同一语言下不宜有相同的首选词法标签。

不过读者应当知道，SKOS 概念体系与"传统"知识组织系统之间存在一些细微差异，这主要源于 SKOS 的语义网背景。《SKOS 参考》[SKOS-REFERENCE] 第 4.6 章对这些差异作了说明。SKOS 的一个重要特性是：同一个概念可以通过 `skos:inScheme` 属性链接到多个概念体系。这将在下一节讨论。

最后，值得注意的是，SKOS 词汇表对概念体系中的知识组织系统信息包含只提供有限的支持。`skos:inScheme` 与 `skos:hasTopConcept` 在概念体系与概念之间建立链接。然而，SKOS 中没有任何机制能记录"关于这些概念的某条具体陈述（例如一条 `skos:broader` 断言）从属于某个特定概念体系"这一事实，而一个知识组织系统通常被认为既由其概念、也由定义这些概念的链接共同构成。有兴趣的读者可参阅第 5.3 节关于这一主题的讨论。
## 3 在语义网上联结知识组织系统

用 SKOS 表示一个知识组织系统，不仅提供了一种发布机制，还使其得以加入一个概念体系的网络。在语义网上，数据的真正潜力是在彼此互联时释放出来的。当来自不同概念体系的概念连接到一起时，它们便开始形成一个分布式的、异构的全球概念体系。概念体系之网可以作为新应用的基础，使人们能够在知识组织系统之间进行有意义的导航。本章介绍支持概念体系互联的 SKOS 特性，并说明如何将概念性资源与语义网上的其他资源相关联。

### 3.1 概念体系映射

每个 SKOS 概念都被指派一个 URI [COOLURIS]，这使得在任何 SKOS 应用中都能无歧义地引用该概念。这对于在既有概念之间建立语义关系尤其有用。此类**映射**（mappings）对于同时使用多个知识组织系统的应用（例如信息检索工具）至关重要——这些知识组织系统的范围彼此重叠，需要在语义上进行协调；相关示例可参见《SKOS 用例与需求》文档 [SKOS-UCR]。

映射的一项关键特性，是可以声明来自不同体系的两个概念具有可比的含义，并具体说明这些含义如何比较——即使它们来自不同的背景，甚至遵循不同的建模原则 [BS8723-4]。概念映射被预期为用 SKOS 将知识组织系统发布到语义网的一项关键优势。

SKOS 提供若干属性在不同概念体系之间映射概念。这可以通过使用 `skos:exactMatch` 和 `skos:closeMatch` 属性断言两个概念含义相似来实现。来自不同概念体系的两个概念也可以用与第 2.3 节引入的语义关系相对应的属性来映射：`skos:broadMatch`、`skos:narrowMatch` 和 `skos:relatedMatch`。

考虑下面的示例，其中两个概念体系表示了对动物的不同视角：

```
ex1:referenceAnimalScheme rdf:type skos:ConceptScheme;
   dct:title "Extensive list of animals"@en. 
ex1:animal rdf:type skos:Concept;
   skos:prefLabel "animal"@en;
   skos:inScheme ex1:referenceAnimalScheme.
ex1:platypus rdf:type skos:Concept;
   skos:prefLabel "platypus"@en;
   skos:inScheme ex1:referenceAnimalScheme.

ex2:eggSellerScheme rdf:type skos:ConceptScheme;
   dct:title "Obsessed egg-seller's vocabulary"@en. 
ex2:eggLayingAnimals rdf:type skos:Concept;
   skos:prefLabel "animals that lay eggs"@en;
   skos:inScheme ex2:eggSellerScheme.
ex2:animals rdf:type skos:Concept;
   skos:prefLabel "animals"@en;
   skos:inScheme ex2:eggSellerScheme.
ex2:eggs rdf:type skos:Concept;
   skos:prefLabel "eggs"@en;
   skos:inScheme ex2:eggSellerScheme.
```

使用下面的映射断言，可以把 `ex1:referenceAnimalScheme` 中的概念映射到 `ex2:eggSellerScheme` 中的概念：

```
 ex1:platypus skos:broadMatch ex2:eggLayingAnimals.
 ex1:platypus skos:relatedMatch ex2:eggs.
 ex1:animal skos:exactMatch ex2:animals.
```

一条 `skos:closeMatch` 断言表明两个概念足够相似，以至于在同时考虑二者所属概念体系的应用中可以互换使用。然而，`skos:closeMatch` 并未定义为传递属性，这就阻止了这种相似性判定扩散到这两个体系之外。如果概念 `ex1:A` 是概念 `ex2:B` 的接近匹配，而 `ex2:B` 又是 `ex3:C` 的接近匹配，那么由 SKOS 数据模型并**不**能得出 `ex1:A` 是 `ex3:C` 的接近匹配。

`skos:exactMatch` 同样表明语义相似性——它是 `skos:closeMatch` 的子属性。不过它表示更高程度的接近：两个概念含义等价，且这一链接可以在更广泛的应用和体系中加以利用。`skos:exactMatch` 确实是传递性的：如果概念 `ex1:A` 是概念 `ex2:B` 的精确匹配，而 `ex2:B` 又是 `ex3:C` 的精确匹配，那么由 SKOS 数据模型确实可以得出 `ex1:A` 是 `ex3:C` 的精确匹配。

**关于 `skos:exactMatch` 与 `owl:sameAs` 之别的说明：** SKOS 提供 `skos:exactMatch` 来映射含义等价的概念，并且有意不使用 OWL 本体语言 [OWL] 中的 `owl:sameAs`。当两个资源以 `owl:sameAs` 链接时，它们会被视为同一个资源，涉及这些资源的三元组会被合并。这不满足大多数 SKOS 应用的需要。在上面的例子中，`ex1:animal` 被断言与 `ex2:animals` 等价。如果这一等价关系用 `owl:sameAs` 来表示，那么下面的陈述将同时对 `ex:animal` 成立：

```
ex1:animal rdf:type skos:Concept;
   skos:prefLabel "animal"@en;
   skos:inScheme ex1:referenceAnimalScheme.
   skos:prefLabel "animals"@en;
   skos:inScheme ex2:eggSellerScheme.
```

这将使 `ex:animal` 不一致，因为一个概念在同一语言下不能拥有两个不同的首选标签。如果这些概念还被指派了其他信息（例如与其他概念的语义关系或注释），这些信息也会被合并，从而导致这些概念获得新的含义。

按照惯例，映射属性用来表示与"标准"语义属性具有相同预期含义、但应用范围不同的链接。可以说，映射关系对于其所涉及概念的含义而言，不那么**内在**。从被映射知识组织系统原设计者的角度看，它们有时甚至可能是错误的。

映射属性预期在同时使用多个、概念上相互重叠的知识组织系统的**特定**应用中发挥作用。按照惯例，映射关系应断言在属于不同概念体系的概念之间。

读者应当知道，依照 SKOS 数据模型，"镜像"某一语义关系属性的映射属性在 RDFS 意义上同时也是该语义关系属性的子属性。例如，`skos:broadMatch` 是 `skos:broader` 的子属性。因此，在两个概念之间每断言一条 `skos:broadMatch`，经推理都会在这两个概念之间断言一条 `skos:broader`。

### 3.2 概念体系的复用与扩展

通过映射链接概念并不是互联概念体系的唯一方式。语义网上 URI 的使用允许资源以分布式方式共享和复用。因此，一个 SKOS 概念可以同时参与多个概念体系。例如，SKOS 发布者可以选择在本地扩展现有概念体系：声明所需的任何新概念，并简单地**链接**到既有体系中已经定义的概念。

当知识组织系统的设计者（或第三方知识组织系统发布者）希望在遵循引导既有知识组织系统设计原则的前提下——例如通过复用其部分概念——实现对某个领域或子领域更好的覆盖时，扩展知识组织系统尤其有用。显式的知识组织系统扩展与复用还可以充当模块化机制：当一族相互衔接的知识组织系统（例如隶属某总词汇表的多个微型叙词表）被设计来覆盖多个领域、而其设计者希望允许特定应用只在概念的给定子集上运作时，便是如此。

新的概念体系可以用 `skos:inScheme` 属性复用既有概念。看下面的例子，其中一个关于动物的概念体系定义了一个表示"猫（cats）"的概念：

```
ex1:referenceAnimalScheme rdf:type skos:ConceptScheme;
   dct:title "Reference list of animals"@en. 
ex1:cats rdf:type skos:Concept;
   skos:prefLabel "cats"@en;
   skos:inScheme ex1:referenceAnimalScheme.
```

另一个专门描述猫的概念体系的创建者可以自由地把参照概念 `ex1:cats` 纳入她的体系，并按如下方式引用它：

```
ex2:catScheme rdf:type skos:ConceptScheme;
   dct:title "The Complete Cat Thesaurus"@en. 

ex1:cats skos:inScheme ex2:catScheme.

ex2:abyssinian rdf:type skos:Concept;
   skos:prefLabel "Abyssinian Cats"@en;
   skos:broader ex1:cats;
   skos:inScheme ex2:catScheme.

ex2:siamese rdf:type skos:Concept;
   skos:prefLabel "Siamese Cats"@en;
   skos:broader ex1:cats;
   skos:inScheme ex2:catScheme.
```

注意，定义新概念体系的信息源并没有复制关于 `ex1:cats` 概念的信息（例如其首选标签）。假设 `ex1:cats` 已经发布，语义网应用只需解析该概念的 URI（`http://www.example.com/1/cats`）即可检索到该概念的信息。

**关于 `owl:imports` 与知识组织系统复用的说明：** `owl:imports` 属性提供了一种把一个 OWL 本体的断言导入另一个本体的机制。`owl:imports` 可以与 SKOS 词汇表一起使用，以构成复用/扩展的一种特例：一个概念体系把另一个概念体系整体"导入"。延续上面的例子，只需在定义 `ex2:catScheme` 的源中加入如下陈述即可：

```
ex2:catScheme owl:imports ex1:referenceAnimalScheme.
```

以这种方式使用 `owl:imports` 有一些影响。首先，`owl:imports` 的定义域和值域都是 `owl:Ontology`，而 `skos:ConceptScheme` 被定义为一个 `owl:Class`。因此，断言一个概念体系经由 `owl:imports` 导入另一个概念体系，会导致如下后果：参与该导入的 `skos:conceptScheme` 的实例也会被推断为 `owl:Ontology` 的实例。这又会导致一个 OWL Full 本体（因为同一 URI 被兼用作类和本体，参见《OWL 语义》文档 [OWL-SEMANTICS] 第 4.2 节）。

其次，在 OWL Full 语义下（参见《OWL 语义》[OWL-SEMANTICS] 第 5.3 节），`owl:imports` 的预期解释是：从被导入 URI 检索到的 RDF 图被加入执行导入的图。用户应当清楚这一点，并应避免任何其他解释。特别地，`skos:inScheme` 与 `owl:imports` 之间不存在任何逻辑依赖：使用 `owl:imports` 并不会带来任何额外的 `skos:inScheme` 陈述，被导入图中已断言的除外。就上面的例子而言，`owl:imports` 被用来声明一个概念体系在逻辑上导入另一个概念体系。但尽管 `ex1:referenceAnimalScheme` 包含三元组

```
ex1:Elephant skos:inScheme ex1:referenceAnimalsScheme.
```

三元组

```
ex1:Elephant skos:inScheme ex2:catScheme.
```

**不**应被推断为存在于定义 `ex2:catScheme` 的图中。

如果应用关注实际的溯源或权属信息，就可能需要采取额外步骤来维护被导入三元组的溯源或断言其权威性，如第 5.3 节所述。

### 3.3 主题标引与 SKOS

虽然概念与"关于该概念"的资源之间的链接在形式上并不属于定义知识组织系统的特性，但它在许多知识组织系统应用（例如文档标引和文档检索）中是根本性的。在语义网背景下这一点更加重要：那里迫切需要用定义文档主题的概念单元来标注文档。

虽然 SKOS 词汇表本身并不包含把任意资源与 `skos:Concept` 相关联的机制，实现者可以求助于其他词汇表。例如，都柏林核心提供了 `dct:subject` 属性 [DC]：

```
ex1:platypus rdf:type skos:Concept;
   skos:prefLabel "platypus"@en.

<http://en.wikipedia.org/wiki/Platypus> rdf:type foaf:Document;
   dct:subject ex1:platypus.
```

注意，一个资源可以有多个主题，因而可以参与多条 `dct:subject` 陈述。这些主题显然可以来自不同的概念体系，例如来自一个分布式的标注过程。

## 4 高级 SKOS：当知识组织系统不再"简单"时

除上述特性之外，SKOS 还提供了若干词汇要素或指南，以应对更高级的表示需求，使 SKOS 与广泛的知识组织系统建模方法相容。这些内容专为满足《SKOS 用例与需求》[SKOS-UCR] 中提出、但只出现在较少数用例中的需求而设计：

- 基于特定准则对概念分组，
- 借助复杂资源实现的高级文档化，
- 在概念的标签之间建立关系，
- 从简单概念创建复杂概念（组配），
- 访问传递性的层次关系，
- 表示概念的标记。

本章最后给出一个关于 SKOS 模型可扩展性的总体说明，为进一步特化本 Primer 所介绍的词汇表铺平道路。

### 4.1 概念的集合

SKOS 使得定义有意义的分组或概念"集合"成为可能。此类分组在叙词表中通常按如下示例的方式呈现：

```
milk
  <milk by source animal>
    cow milk
    goat milk
    buffalo milk
```

这些集合可以用来表示叙词表术语中的"词列"（array），其中术语"milk by source animal"（按来源动物划分的奶）是一个"节点标签"（node label）[WillpowerGlossary]。人们已经达成共识：节点标签并**不**表示一个独立概念自己的标签。因此，必须引入特定的实体来表示它们。

#### 有标签的概念集合

为了正确地对这种概念集合结构建模，SKOS 引入了 `skos:Collection` 类。该类的实例借助 `skos:member` 属性对特定概念分组，如下例所示：

```
ex:milk rdf:type skos:Concept;
  skos:prefLabel "milk"@en.
ex:cowMilk rdf:type skos:Concept; 
  skos:prefLabel "cow milk"@en;
  skos:broader ex:milk.
ex:goatMilk rdf:type skos:Concept; 
  skos:prefLabel "goat milk"@en;
  skos:broader ex:milk.
ex:buffaloMilk rdf:type skos:Concept; 
  skos:prefLabel "buffalo milk"@en;
  skos:broader ex:milk.

_:b0 rdf:type skos:Collection;
   skos:prefLabel "milk by source animal"@en;
   skos:member ex:cowMilk;
   skos:member ex:goatMilk;
   skos:member ex:buffaloMilk.
```

注意，在上面的例子中，集合被定义为一个空白节点（blank node），即没有分配确定的 URI。也可以为集合分配 URI，但这通常并非必要。此外，这里使用了 `skos:prefLabel` 为集合指派词法标签，因为该属性（与其他 SKOS 标签属性一样）可以用于非概念性资源。

#### 有序概念集合

有时捕捉集合中概念的先后顺序也很重要，例如概念按字母顺序或年代顺序排列的情形。要定义有序的概念集合，需使用 `skos:OrderedCollection` 类以及 `skos:memberList` 属性。该属性把一个 `skos:OrderedCollection` 的实例链接到一个（可能是空白的）`rdf:List` 类型节点，遵循的是支持定义 RDF 集合（RDF collections）的模式 [RDF-PRIMER]。例如：

```
ex:infants rdf:type skos:Concept; 
  skos:prefLabel "infants"@en.
ex:children rdf:type skos:Concept; 
  skos:prefLabel "children"@en.
ex:adults rdf:type skos:Concept; 
  skos:prefLabel "adults"@en.

_:b0 rdf:type skos:OrderedCollection;
   skos:prefLabel "people by age"@en;
   skos:memberList _:b1.
_:b1 rdf:first ex:infants;
   rdf:rest _:b2.
_:b2 rdf:first ex:children;
   rdf:rest _:b3.
_:b3 rdf:first ex:adults;
   rdf:rest rdf:nil.
```

#### SKOS 概念集合、语义关系与系统展示

注意，依照 SKOS 数据模型，概念集合与概念不相交。因此，不可能用 SKOS 语义关系（见第 2.3 节）让一个集合直接嵌入 SKOS 语义网络。换言之，把概念分组到集合中，并不能取代关于概念在概念体系中所处位置的断言。例如，在上面的"奶"示例中，所有按来源定义的奶都必须用 `skos:broader` 属性显式地挂接到更一般的 `ex:milk` 上：

```
ex:cowMilk skos:broader ex:milk.
ex:goatMilk skos:broader ex:milk.
ex:buffaloMilk skos:broader ex:milk.
```

随后可以生成包含概念分组"milk by source animal"的系统（层次）展示，如引入本小节的示例所呈现的那样。为此可以综合利用 `skos:broader` 层次结构与集合成员信息，但该过程仍需要一个专门的算法，其实现留待具体应用完成。

有人可能会问，使用集合是否可取，因为它们增加了应用必须处理的表示的复杂性。事实上，在某些情形下——例如当知识组织系统主要用作导航层次结构时——把"节点标签"或"导引词"表示为 `skos:Concept` 的实例、并用普通的语义关系把它们链接到其他概念，似乎更直观。试看"奶"示例的如下变体：

```
ex3:milkBySourceAnimal rdf:type skos:Concept;
   skos:prefLabel "milk by source animal"@en;
   skos:broader ex3:milk;
   skos:narrower ex3:cowMilk;
   skos:narrower ex3:goatMilk;
   skos:narrower ex3:buffaloMilk.
```

在两种表示方案之间如何选择仍是开放的，取决于具体应用。但读者应当知道，不使用集合即便更直观，也可能造成有害的语义精度损失。例如，对许多描述性应用而言，"节点标签"是一种性质十分特殊的实体，不得与"普通"概念一起用作标引对象。因此，把它们表示成单纯的概念显然不是最佳实践。

### 4.2 高级文档特性

如第 2.4 节所示，SKOS 允许通过为概念附加各种注释来标注概念。值得注意的是，《SKOS 参考》并未限制断言在宾语位置可以使用的资源的值域。由此产生了不同的使用模式，本文介绍并推荐其中三种。

**作为 RDF 字面量的文档**

在这种模式下，文档陈述以简单的 RDF 字面量为宾语，第 2.4 节的**全部**示例都是这样做的。这是为概念建立文档最简单的方式，预期可满足最常见的应用。

**作为相关资源描述的文档**

在第二种模式中，文档陈述的宾语是一个一般的非字面 RDF 节点——即一个（可能是空白的）资源节点，可以作为进一步 RDF 陈述的主语 [RDF-PRIMER]。这对于用 RDF 表示关于文档本身的更多信息（例如其创建者或创建日期）尤其有用。这通常借助 RDF 的 rdf:value 工具属性来完成，如下例所示，其中使用了一个空白节点：

```
ex:tomato skos:changeNote [
  rdf:value "Moved from under 'fruits' to under 'vegetables'"@en;
  dct:creator ex:HoraceGray; 
  dct:date "1999-01-23" 
].
ex:HoraceGray rdf:type foaf:Person; foaf:name "Horace Gray".
```

**作为文档引用的文档**

第三种选择是把某个**文档**（例如一个网页）的 URI 作为文档陈述的宾语引入。注意，这一模式与上一模式密切相关，同样允许用 RDF 为该文档定义进一步的元数据：

```
ex:zoology skos:definition ex:zoology.txt.
ex:zoology.txt dct:creator ex:JohnSmith.
```

### 4.3 标签之间的关系

一些应用需要在与概念相关联的标签之间建立显式链接。例如，考虑概念"Corporation"的首选标签与其作为备选标签创造的缩写"Corp."之间的关系，或两个不同语言的标签之间的翻译链接：`"Cow"@en` 与 `"Vache"@fr`。SKOS 词法标签属性（例如 `skos:prefLabel`）的使用仅限于 RDF 字面量。因此这些标签不能作为 RDF 陈述的主语，也就无法在它们之间直接断言关系。

为解决这一表示问题，SKOS 词汇表增加了一个可选的标签扩展：SKOS-XL [SKOS-REFERENCE]。该扩展引入了 `skosxl:Label` 类，使标签可以被当作一等的 RDF 资源处理。该类的每个实例都应首先通过 `skosxl:literalForm` 属性挂接到恰好一个 RDF 字面量上。考虑概念"Food and Agriculture Organization"（粮农组织）同时以机构全称和首字母缩略词作为标签的例子。这两个标签可以按如下方式表示：

```
ex:FAOlabel1 rdf:type skosxl:Label;
  skosxl:literalForm "Food and Agriculture Organization"@en.
ex:FAOlabel2 rdf:type skosxl:Label;
  skosxl:literalForm "FAO"@en.
```

随后可以用与基于字面量的标准标签构造相对应的属性（`skosxl:prefLabel`、`skosxl:altLabel`、`skosxl:hiddenLabel`）把 `skosxl:Label` 实例与概念关联起来。最后，这些实例之间可以用 `skosxl:labelRelation` 陈述链接：

```
ex:FAO rdf:type skos:Concept;
  skosxl:prefLabel ex:FAOlabel1; 
  skosxl:altLabel ex:FAOlabel2.
ex:FAOlabel2 skosxl:labelRelation ex:FAOlabel1.
```

然而这样的解决方案并不完整：一个"缩写敏感"的应用会漏掉"这两个标签确实处于**缩略**关系之中"这一实际信息。这样的应用还会漏掉链接的**方向**。因此，我们鼓励 SKOS-XL 用户特化 `skosxl:labelRelation` 以满足其应用特定需求，如下所示：

```
ex:isAcronymOf rdfs:subPropertyOf skosxl:labelRelation.
ex:FAOlabel2 ex:isAcronymOf ex:FAOlabel1.
```

注意，SKOS-XL 数据模型确保使用这一模式仍与标准 SKOS 标签实践相容。如果一个 `skosxl:Label` 实例通过（比如）一条 `skosxl:altLabel` 陈述挂接到某个概念，那么由 SKOS-XL 数据模型可以得出：该 `skosxl:Label` 实例的字面量形式经由一条标准的 `skos:altLabel` 陈述与该概念相关联。因此在上面的例子中，`ex:FAO` 拥有 `"FAO"@en` 这个备选（字面量）标签。

### 4.4 概念的组配

涉及叙词表和其他知识组织系统的标引实践常常包含**组配**（coordination）的概念。组配是把来自某个知识组织系统的概念组合起来的活动。一般而言，组配有两类：先组配（pre-coordination）与后组配（post-coordination）[WillpowerGlossary]。二者的关键区别在于：实际的组配发生在相对于一次信息检索事件之前还是之后。

先组配发生在信息检索之前，由知识组织系统维护者或使用知识组织系统的标引员完成——例如，标引员从概念体系中取出两个既有概念（如"Bicycles"和"Repairing"），并用给定语法（如"Bicycles--Repairing"）显式地加以组合来标引某篇特定文档。

后组配则作为信息检索任务的一部分来执行——例如，某篇文档用"Bicycles"和"Repairing"两个不同的概念标引，而用户决定检索所有同时以"Bicycles"和"Repairing"标引的文档。

作为信息检索活动的后组配适合**间接**表示为访问 RDF 数据的 SPARQL 查询 [SPARQL]。例如，给定两个不同的概念：

```
ex:bicycles skos:prefLabel "Bicycles"@en.
ex:repairing skos:prefLabel "Repairing"@en.
```

可以构造如下的 SPARQL 查询，只返回同时以这两个概念标引的文档：

```
SELECT ?document
WHERE {
  ?document dct:subject ex:bicycles.
  ?document dct:subject ex:repairing.
}
```

然而 SKOS 词汇表本身并未提供任何机制来表达"一个给定的概念由其他概念先组配而成"。当然，完全可以在 SKOS 的基础上加以扩展，建立一个表示组配概念的模式。例如，有人建议可以确立如下新属性 `ex:coordinationOf`：

```
ex:coordinationOf a rdf:Property;
  rdfs:domain skos:Concept;
  rdfs:range rdf:List.
```

随后可以在如下断言中使用它：

```
ex:bicyclesRepairing a skos:Concept;
  ex:coordinationOf (ex:bicycles ex:repairing);
  skos:prefLabel "Bicycles--Repairing"@en.
```

还有人建议可以用 OWL 本身来组配概念：

```
ex:bicyclesRepairing a skos:Concept;
  owl:intersectionOf (ex:bicycles ex:repairing);
  skos:prefLabel "Bicycles--Repairing"@en.
```

然而，此类先组配的成熟模式尚未在 SKOS 社区中出现。`ex:coordinationOf`（或某种等价扩展）以及 SKOS 与 OWL 联用的种种影响，都还没有被充分探索到可以纳入 SKOS 词汇表的程度。与其押注一个尚未被证明有用的设计模式，语义网部署工作组（Semantic Web Deployment Group）决定推迟组配问题，让扩展模式随着 SKOS 的部署有机地涌现。人们希望，随着成功模式的确立，它们可以作为 SKOS 的扩展词汇表发布到 Web 上，并以 W3C 备忘录或同等形式形成文档。
### 4.5 传递性层次结构

如第 2.3.1 节所述，用于表示知识组织系统层次结构的属性 `skos:broader` 和 `skos:narrower` 未被定义为传递属性。如图 4.5.1 (i) 与 (ii) 所示，这意味着其语义**不**支持如下类型的推理：**若"animals"比"mammals"更宽，且"mammals"比"cats"更宽，则"animals"比"cats"更宽**。

图 4.5.1：`skos:broader` 不具传递性

[图：skos:broader 不具传递性，图见原文档]

虚线箭头表示由 SKOS 数据模型推断得到的陈述。
实线箭头表示被断言的陈述。

对于需要这种语义的应用——例如执行查询扩展——SKOS 提供了两个专用属性：`skos:broaderTransitive` 和 `skos:narrowerTransitive`。它们被定义为 `skos:broader` 和 `skos:narrower` 的传递性超属性 [SKOS-REFERENCE]。借助这一模式，可以使用语义网推理工具访问以 `skos:broader` 和 `skos:narrower` 表达的层次结构的"传递闭包"。

考虑图 4.5.1 (i) 的例子：

```
ex:animals skos:prefLabel "animals"@en.
ex:mammals skos:prefLabel "mammals"@en;
  skos:broader ex:animals.
ex:cats skos:prefLabel "cats"@en;
  skos:broader ex:mammals.
```

在读取上述三元组时，推理器利用"`skos:broaderTransitive` 是 `skos:broader` 的超属性"这一定义，推断出以下陈述：

```
ex:cats skos:broaderTransitive ex:mammals.
ex:mammals skos:broaderTransitive ex:animals.
```

`skos:broaderTransitive` 的传递性随后导致期望的陈述被推断出来：

```
ex:cats skos:broaderTransitive ex:animals.
```

这两个步骤如下图所示：

图 4.5.2：从被断言的 `skos:broader` 陈述推断传递性层次结构

[图：从被断言的 skos:broader 陈述推断传递性层次结构，图见原文档]

虚线箭头表示由 SKOS 数据模型推断得到的陈述。
实线箭头表示被断言的陈述。

使用 `skos:broaderTransitive` 超属性，允许各实践共同体按其认为合适的方式利用层次网络的传递性解释，同时不干扰无法强制这种传递性的 `skos:broader` 的语义。直观地说，可以把 `skos:broader` 陈述解释为显式断言的**直接父级**链接，而 `skos:broaderTransitive` 则用于反映更一般的（可能是间接的）**祖先**关系。

**关于所谓"传递性继承"的说明：** `skos:broader` 与 `skos:broaderTransitive` 之间的超属性链接乍看可能违反直觉。这里，一个非传递属性被定义为某个传递属性的子属性，却不继承其传递性。但这完全符合 `rdfs:subPropertyOf` 的 RDFS/OWL 语义 [OWL]：属性 P 是 Q 的子属性，当且仅当每当 P 在两个资源之间成立时，Q 也在它们之间成立。这并不强制任何传递性的继承：恰恰相反，由 P 所关联的全部资源对构成的集合（其**图**）作为 Q 之图的子集，很可能缺失使 Q 具有传递性的某些资源对。

### 4.6 标记

某些知识组织系统——例如《国际十进分类法》（Universal Decimal Classification，UDC）[UDC] 这类分类系统——使用**标记**（notation，或称**类目名称** caption）作为访问其所含概念的首要手段。标记是通常无法被辨认为任何自然语言中的词或词序的符号，因此可以独立于自然语言环境使用。它们通常由数字构成，辅以标点符号和其他字符，如下面的 UDC 示例所示：

```
512 Algebra
512.6 Special branches of algebra
```

SKOS 允许以两种方式表示标记，取决于概念体系发布者的优先考量。第一种、也是更受推荐的技术是使用 `skos:notation` 属性。该属性允许把概念挂接到一个 RDF 带类型字面量（typed literal）——即带有显式数据类型的字面量 [RDF-PRIMER]。字面量的数据类型指明一个语法编码方案，与所涉知识组织系统中标记的用法相吻合。字面量的值就是标记本身（此例中即分类代码本身）：

```
ex:udc512 skos:prefLabel "Algebra"@en ;
  skos:notation "512"^^ex:UDCNotation .
```

《SKOS 参考》[SKOS-REFERENCE] 第 6.5.1 节更详细地说明了如何处理数据类型。如果知识组织系统发布者想向用户提供针对该系统标记方案的处理规则，这一方法尤其有用。例如，许多分类系统有特定的语法规则，允许分解复杂标记，进而把相应概念链接到其他更简单的概念。此外，这一模式对希望以专门方式显示标记的 SKOS 工具创建者和知识组织系统发布者也有帮助。

然而，此类数据类型的管理可能相当繁琐。而且，当发布者把标记本身视为简单的、与语言无关的标签时，也确实不需要前一种模式。在这种情况下，可以使用某个 SKOS 标签属性（例如 `skos:prefLabel`）而不带任何语言标签，如下所示：

```
ex:udc512 skos:prefLabel "Algebra"@en ;
  skos:notation "512"^^ex:UDCNotation ;
  skos:prefLabel "512" .
```

注意，以这种方式表示的标记不太可能从 SKOS 工具中获益于针对标记的专门机制（如显示程序）。默认情况下，用户应预期这些标记依照 SKOS 模型被当作普通标签处理。

### 4.7 关于特化 SKOS 模型

SKOS 力图充当不同建模方法之间的共同基础。照此定位，当前的词汇表规范将使许多既有知识组织系统得以移植到语义网。然而，知识组织系统模型的极大多样性，使得我们不可能在保住"SKOS"中第一个字母"S"（"simple"，简单）的同时，捕捉这些模型的每一个细节。

需要更细粒度的应用将从"SKOS 是一个语义网词汇表"这一事实中大大获益。SKOS 确实可以被无缝**扩展**，以适应特定知识组织系统共同体的具体需要，同时保持与基于核心 SKOS 特性的应用的兼容性。

这主要通过把既有的 SKOS 构件**特化**为更具体的构件来实现。用户可以创建自己的属性和类，并用 RDF 模式词汇表 [RDF-PRIMER] 中的 `rdfs:subPropertyOf` 和 `rdfs:subClassOf` 属性把它们挂接到标准 SKOS 词汇要素上。

第 4.3 节的例子说明了如何把 `skosxl:labelRelation` 特化为一个语义更丰富、专用于表示缩略链接的属性。其他用法也是可能的，例如创建 `skos:broader` 和 `skos:narrower` 属性的不同"变体"。叙词表标准确实区分了少数几类层次关系，例如属种关系、部分—整体关系或实例—类关系 [ISO2788]。SKOS 方法允许应用设计者创建新属性来捕捉这一区分，并将其声明为 `skos:broader` 的子属性：

```
ex:broaderGeneric rdfs:subPropertyOf skos:broader.
ex:broaderPartitive rdfs:subPropertyOf skos:broader.
ex:broaderInstantive rdfs:subPropertyOf skos:broader.
```

例如，两个概念之间的每一条 `ex:broaderPartitive` 陈述都可以被适当的语义网推理引擎形式化地解释。这一解释将产出这两个概念之间一条 `skos:broader` 陈述的推断——这条信息随后可被基本 SKOS 工具加以利用。

**关于篡改 SKOS 词汇表本身的说明：** 一般而言，最好避免陈述以 SKOS 词汇表中的 URI 为**主语**的三元组。这样做可能改变 SKOS 数据模型并引入不希望的副作用，进而损害词汇表之间的互操作性。如果想让"内置"词汇表的行为适应特定情形，应当首先考虑把自己的构件作为子类或子属性引入。

当然，我们鼓励 SKOS 扩展的创建者发布其扩展，例如使用 SKOS 公共邮件列表（public-esw-thes@w3.org）。此类扩展可能对应于共同关注的问题，从而可跨不同应用复用。反过来，复用也很可能带来社区反馈，帮助提升已发布扩展的质量。

## 5 将 SKOS 与其他建模方法相结合

如上所见，SKOS 是一个可无缝扩展以满足特定需求的 RDF/OWL 词汇表。同样，SKOS 的特性也可以在语义网上作为其他建模词汇表的补充使用。本章给出复用 SKOS 标签属性来描述未必是 SKOS 概念的资源的示例，然后处理把 SKOS 概念与本体语言 OWL 所定义的**类**（class）相衔接这一具体问题。

**说明：** 本章处理当应用需要将 SKOS 特性与其它建模方法协同使用时出现的问题。没有这一需求的读者可以跳过。

### 5.1 在 SKOS 之外使用标签

可以用 SKOS 标签属性为非 `skos:Concept` 类型的资源作标签。考虑下面这段描述 Tim Berners-Lee 的三元组：

```
<http://www.w3.org/People/Berners-Lee/card#i> rdf:type foaf:Person;
  foaf:name "Timothy Berners-Lee";
  rdfs:label "TBL";
  skos:prefLabel "Tim Berners-Lee"@en.
```

希望为该资源显示标签的应用，能够把"Tim Berners-Lee"识别为首选标签，而不必在同样可行的标签 `rdfs:label` "TBL" 与 `foaf:name` "Timothy Berners-Lee" 之间做选择——这两个标签之所以同样可行，是因为 `foaf:name` 是 `rdfs:label` 的子属性。

另一个例子是 OWL 本体中类、属性和个体上人类可读的标签，它们通常只用 `rdfs:label` 表示。考虑下面描述"人类"的三元组：

```
ex:Human rdf:type owl:Class;
  rdfs:label "human"@en;
  rdfs:label "man"@en.
```

应用将难以确定向用户显示哪个正确的标签，因为两个标签同等重要。`skos:prefLabel` 的语义使实现者可以为给定资源显式定义首选标签。一般而言，能够按需复用 SKOS 及其他 RDF 词汇表中的词汇要素，正是 RDF 表达能力的重要来源。

### 5.2 SKOS 概念与 OWL 类

《SKOS 参考》把 `skos:Concept` 定义为一个 OWL 类 [SKOS-REFERENCE]：

```
skos:Concept rdf:type owl:Class.
```

因此，`skos:Concept` 的实例（例如艺术词汇表中的 `ex:Painting`）用 OWL 的术语来说是**个体**（individual）。

```
ex:Painting rdf:type skos:Concept.
```

这就引出了一个问题：像 `ex:Painting` 这样的 SKOS 概念实例能否被当作一个独立自主的类来处理。例如，用户能否定义 `ex:Painting` 的属性，比如 `ex:support`：

```
ex:support rdf:type owl:DatatypeProperty.
ex:support rdfs:domain ex:Painting.
```

人们可能会问：为什么会有人想这样做？从概念上讲，`skos:Concept` 这样的类可以被视为一个**元类**（metaclass）：它的实例是词汇表中出现的那些概念。因此可以想见，SKOS 用户希望指定 SKOS 概念的类层面特征，例如"画作有载体（support）"或"奶酪有原产国"。

应当指出，SKOS 并不对与 SKOS 搭配使用的 OWL 风格——OWL Full 还是 OWL-DL [OWL-REFERENCE]——采取立场。OWL Full 用户可以通过把 SKOS 概念的实例显式地视为类来处理上述情形，例如加入如下形式的陈述：

```
ex:Painting rdf:type owl:Class.
```

这是可行的，因为 OWL Full 并不要求类的集合与个体的集合不相交。希望使用 OWL 的 DL 风格的用户则不能使用这一元建模机制，因为对任何 OWL-DL 本体而言，类与个体之间的不相交条件都必须成立。希望把 OWL 类链接到 SKOS 概念的 OWL-DL 用户必须使二者保持形式上的分离。不过，只要他们能够为 SKOS 创建并使用自己的扩展，就可以借助专门的 **OWL 注释属性**在二者之间架桥，如下所示：

```
ex:PaintingClass rdf:type owl:Class.
ex:PaintingConcept rdf:type skos:Concept.
ex:PaintingClass ex:correspondingConcept ex:PaintingConcept.
```

注意，在撰写本文时，新成立的 OWL 工作组 [OWL-WG] 已获得章程授权，在描述逻辑框架内处理（某些形式的）元建模。这可能使 OWL-DL 用户得以采用更易于利用的模式。

概括而言，SKOS 概念与 OWL 类/个体之间的关系如下：

- SKOS 概念是 OWL 个体；
- SKOS 并不表态"是否还必须可以把 SKOS 概念当作 OWL 类来处理"；
- OWL-DL 的限制使得不能把 SKOS 概念当作 OWL 类来处理；
- 人们期望正在进行的 OWL 修订能通过提供某种形式的元建模来缓解后一问题。

### 5.3 SKOS、RDF 数据集与信息包含

在网络化知识组织系统的背景下，某些应用可能需要追踪 SKOS 陈述的溯源或权属，例如出于信任的目的。一个具体问题是：如何在概念体系与其所表示的原始知识组织系统中陈述的每一条信息（包括概念之间的语义关系）之间建立显式链接。

此类功能虽被列为候选需求 [SKOS-UCR]，但目前超出了 SKOS 的范围。在 RDF 中，陈述以无上下文的三元组形式出现，这使得表示包含与溯源颇为困难。

不过，针对此类问题已有解决方案提出，例如命名图（named graphs）[NAMED-GRAPHS]，以及在 SPARQL [SPARQL] 中使用 RDF 数据集（RDF Dataset）。一个 SKOS 概念体系可以与某个 RDF 数据集相关联，甚至可以被断言为这样一个数据集，从而支持创建处理某种形式的溯源或包含的 SPARQL 查询。延续第 3.2 节的例子，并假设 `ex1:referenceAnimalScheme` 与 `ex2:catScheme` 已作为适当的 RDF 数据集（此处即命名图）加以管理，则查询

```
SELECT  ?x ?y
WHERE   {
  GRAPH ex2:catScheme { ?x skos:broader ?y }
}
```

可能返回 `(ex2:abyssinian, ex1:cat)` 作为结果，而该元组不会出现在如下查询的结果之中：

```
SELECT  ?x ?
WHERE   {
   GRAPH ex1:referenceAnimalScheme { ?x skos:broader ?y }
}
```

尽管如此，读者仍应知道，在撰写本文时这些机制尚未得到广泛使用，未来可能出现不同的标准实践。

## 参考文献

（译注：参考文献条目按翻译风格指南整体保留英文原文。）

[BS8723-2]
:   BS 8723-2:2005 Structured vocabularies for information retrieval.
    Guide. Thesauri, British Standards Institution, London, 2005.

[BS8723-4]
:   BS 8723-4:2007 Structured vocabularies for information retrieval.
    Guide. Interoperability between vocabularies, British Standards
    Institution, London, 2007.

[COOLURIS]
:   Cool URIs for
    the Semantic Web, Leo Sauermann, Richard Cyganiak, Editors,
    W3C Interest Group Note, 3 December 2008. Latest version available at
    http://www.w3.org/TR/cooluris/ .

[DC]
:   DCMI
    Metadata Terms, 14 January 2008. Latest version
    available at http://dublincore.org/documents/dcmi-terms/ .

[ISO2788]
:   ISO
    2788:1986 Documentation - Guidelines for the establishment
    and development of monolingual thesauri. Second edition. ISO TC 46/SC
    9, 1986.

[ISO5964]
:   ISO
    5964:1985 Documentation - Guidelines for the establishment
    and development of multilingual thesauri. First edition. ISO TC 46/SC
    9, 1985.

[NAMED-GRAPHS]
:   Named graphs, provenance and trust, Jeremy Carroll,
    Christian Bizer, Patrick Hayes, Patrick Stickler, WWW 2005.

[RDF/XML-SYNTAX]
:   RDF/XML
    Syntax Specification (Revised), Dave Beckett, Editor. W3C
    Recommendation, 10 February 2004. Latest version available
    at http://www.w3.org/TR/rdf-syntax-grammar/ .

[RECIPES]
:   Best
    Practice Recipes for Publishing RDF Vocabularies. Diego
    Berrueta, Jon Phipps. W3C Working Draft, 23 January 2008. Latest
    version available at http://www.w3.org/TR/swbp-vocab-pub/ .

[OWL-WG]
:   OWL Working
    Group, http://www.w3.org/2007/OWL/.

[OWL]
:   OWL
    Web Ontology Language Reference, Mike Dean, Guus Schreiber,
    Editors, W3C Recommendation, 10 February 2004. Latest version available at
    http://www.w3.org/TR/owl-ref/ .

[OWL-SEMANTICS]
:   OWL Web
    Ontology Language Semantics and Abstract Syntax, Peter F.
    Patel-Schneider, Patrick Hayes, Ian Horrocks, Editors, W3C
    Recommendation, 10 February 2004. Latest version available at
    http://www.w3.org/TR/owl-semantics/ .

[RDF-PRIMER]
:   RDF
    Primer, Frank Manola, Eric Miller, Editors, W3C
    Recommendation, 10 February 2004. Latest version available at
    http://www.w3.org/TR/rdf-primer/ .

[RDF-CONCEPTS]
:   Resource
    Description Framework (RDF): Concepts and Abstract Syntax ,
    Graham Klyne, Jeremy Carroll, Editors, W3C Recommendation, 10 February
    2004. Latest version available at http://www.w3.org/TR/rdf-concepts/ .

[RFC4646]
:   Tags for Identifying Languages, A.
    Phillips , M. Davis, Editors, September 2006. Available at
    http://www.ietf.org/rfc/rfc4646.txt .

[SWBP-SKOS-CORE-GUIDE]
:   SKOS
    Core Guide, Alistair Miles, Dan Brickley, Editors, W3C
    Working Draft, 2 November 2005. Latest version available
    at http://www.w3.org/TR/2005/WD-swbp-skos-core-guide-20051102/ .

[SKOS-REFERENCE]
:   SKOS
    Reference, Alistair Miles, Sean Bechhofer, Editors, W3C
    Recommendation, 18 August 2009. Latest version available at
    http://www.w3.org/TR/skos-reference .

[SKOS-UCR]
:   SKOS Use Cases and
    Requirements, Antoine Isaac, Jon Phipps, Daniel Rubin,
    Editors, W3C Working Group Note, 18 August 2009. Latest
    version available at
    http://www.w3.org/TR/skos-ucr .

[SPARQL]
:   SPARQL
    Query Language for RDF, Eric Prud'hommeaux, Andy Seaborne,
    Editors, W3C Working Draft, 15 January 2008. Latest version available
    at http://www.w3.org/TR/rdf-sparql-query/ .

[SWBP-SKOS-CORE-SPEC]
:   SKOS
    Core Vocabulary Specification, Alistair Miles, Dan Brickley,
    Editors, W3C Working Draft, 2 November 2005. Available
    at http://www.w3.org/TR/2005/WD-swbp-skos-core-spec-20051102/ .

[SWD]
:   The Semantic Web
    Deployment Working Group, http://www.w3.org/2006/07/SWD/
    .

[TURTLE]
:   Turtle
    - Terse RDF Triple Language , David Beckett, Tim
    Berners-Lee. W3C Team Submission, 14 January 2008. Latest version
    available at http://www.w3.org/TeamSubmission/turtle/ .

[UDC]
:   UDC - Universal Decimal
    Classification, UDC Consortium, http://www.udcc.org/ .

[URI]
:   RFC 3986 - Uniform
    Resource Identifiers (URI): Generic Syntax, Tim Berners-Lee,
    Roy Fielding, Larry Masinter, IETF, January 2005. Available at
    http://tools.ietf.org/html/rfc3986 .

[WillpowerGlossary]
:   Glossary
    of terms relating to thesauri and other forms of structured vocabulary
    for information retrieval, Stella Dextre Clarke, Alan
    Gilchrist, Ron Davies and Leonard Will,Willpower Information. Available
    at https://www.iskouk.org/resources/Documents/Willarchives/Will2021/glossary.html .

## 致谢

作者谨向 Alistair Miles 与 Dan Brickley 致谢，他们编辑了《SKOS Core 指南》（本 Primer 在很大程度上以此为基础）；同时感谢 Tom Baker、Guus Schreiber 和 Sean Bechhofer，他们贡献了本文稿的若干重要部分。语义网部署工作组成员 Tom Baker、Margherita Sini、Quentin Reul 也在发布过程中提供了广泛的评审。

本文档是语义网部署工作组整体长期讨论的结果。尚未提及的工作组成员包括（按字母顺序）：Ben Adida、Diego Berrueta、Jeremy Carroll、Michael Hausenblas、Elisa Kendall、Vit Novacek、Jon Phipps、Clay Redding、Daniel Rubin、Manu Sporny 和 Ralph Swick。

来自以下人士的公开意见（尤其通过 public-esw-thes@w3.org 邮件列表）提供了宝贵的指导、建议和更正：Mark van Assem、Stephen Bounds、Dan Brickley、Johan De Smedt、Stella Dextre-Clarke、Alasdair Gray、Andrew Houghton、Simon Jupp、Carl Mattocks、Emma McCulloch、Mikael Nilsson、Alan Ruttenberg、Aida Slavic、Simon Spero、Doug Tudhope、Bernard Vatant、Jakob Voss、Leonard Will、Sue Ellen Wright。

## 附录：ISO-2788/5964 与 SKOS 构件之间的对应关系

SKOS 在很大程度上受益于知识组织系统社区数十年的努力，其形式包括应用、指南和标准格式。SKOS 模型与其中两项成果——单语叙词表规范 ISO 2788 [ISO-2788] 和多语叙词表规范 ISO 5964 [ISO-5964]——之间的兼容性，曾被作为一项候选需求明确列入《SKOS 用例与需求》[SKOS-UCR]。

SKOS 本身并不规定如何创建概念体系的规则；但其数据模型反映了某些知识组织系统的构建原则。其词汇表的设计还特别受到标准叙词表指南的影响，因为它们属于知识组织系统领域最成熟的成果。尤其是，SKOS 与 ISO 2788/5964 之间存在许多共同点。下表概述了这些对应关系，并着重指出 SKOS 的设计在哪些方面有别于 ISO 的建议。希望这有助于未来把遵循 ISO 指南的叙词表移植到 SKOS 的工作。

读者应当知道，绝不可把这一比较理解为将 SKOS 的范围局限于标准叙词表。如本文档前文所述，SKOS 也可用于其他类型的知识组织系统，或不遵循 ISO 指南的叙词表——必要时可配合适当的扩展。

| **知识组织系统设计方面** | **ISO 2788/5964** | **SKOS** |
| --- | --- | --- |
| **概念与术语** | 在 ISO 标准中，叙词表是由**术语**（term）构成的标引语言。ISO 2788 用大量篇幅讨论术语的锤炼，例如聚焦于术语的形式。例如，使用显式的限定词来区分同形异义词，如 `Crane (bird)` 与 `Crane (lifting equipment)`。 | **概念**（concept）是 SKOS 的核心建模原语。ISO 标准中的术语对应于 SKOS 概念的**标签**（label）。SKOS 作为一个简单的发布载体，不对标签设计提出规则。此外，由于 SKOS 使用简单字面量表示标签，无法形式化且显式地表达限定等术语构造机制。为此，也为把信息附加在标签**而非**其所表达概念之上的其他情形，必须使用 SKOS-XL 扩展（见第 4.3 节）。 |
| **知识组织系统内部语义关系——等价** | 术语可以在语义上等价。它们进而被区分为**首选的**（preferred）与**非首选的**（non-preferred），使用 `USE` 和 `UF`（used for，用于）关系。ISO 假定一个非首选术语只能指向一个等价的首选术语，后者是二者共同表达的概念的主入口。 | 等价术语表示为挂接在单个概念上的标签。默认情况下，这些标签之间没有直接关系。与 ISO 2788 一样，**首选**标签有别于非首选（**备选**）标签。此外，SKOS 还允许进一步区分**隐藏标签**。一个概念（每种语言下）只能有一个首选标签。在同一个概念体系内，不同的概念却可以共用一个首选标签，尽管不建议这样做。 |
| **知识组织系统内部语义关系——其他链接** | 除等价关系 `USE` 与 `UF` 之外，还使用三类链接在语义上关联术语。`BT`（broader term，上位术语）与 `NT`（narrower term，下位术语）表示一个术语的含义比另一个更一般。当两个含义之间存在（非层次性的）关联链接时使用 `RT`（related term，相关术语），这对利用叙词表的应用很有用。ISO 2788 借助逻辑检验把 `BT`/`NT` 区分为三种：属种（类—种）、整体—部分和类—实例。必要时可用缩写 `BTG`、`BTP` 和 `BTI` 来表示它们。在良构的叙词表中，逻辑检验的有效性导致了层次结构的传递性解释，据此一个术语可以合理地把其所有祖先视为上位词。 | `skos:broader`、`skos:narrower` 与 `skos:related` 在概念层面镜像对应 `BT`、`NT` 与 `RT`。然而，由于 SKOS 在知识组织系统类型上范围更广，它不像 ISO 2788 那样对"什么是有效层次"给出同样精确的建议。确保其体系中的链接不与一般知识组织系统实践（叙词表只是其中的一部分）相冲突，这主要取决于知识组织系统发布者自身。SKOS 转而专注于把显式断言的"父—子"链接（`skos:broader`）与可以从中自动推断出的更一般的"祖先—后代"链接（`skos:broaderTransitive`）分离开来。SKOS 也允许特化语义关系（见第 4.7 节），但并不提出此类特化的标准集合，而是预期它们将来自其他标准和指南，例如 ISO 2788 本身。 |
| **术语的句法组合** | ISO 2788 具有把术语链接到其他术语组合的等价关系（`USE +`、`UF +`），如 `coal mining USE coal + mining`。 | 默认情况下，SKOS 不具备一对多的概念对概念或概念对标签链接。但可以设计扩展来弥补这一不足，例如通过特化 `skos:Concept` 或 `skosxl:Label`。 |
| **节点标签** | 叙词表**词列**（array）在以**系统**展示形式呈现术语层次方面起着重要作用。例如，它们是叙词表分面组织的主要载体。 | SKOS 支持表示概念的分组。但它聚焦于概念层面，没有提供任何偏向特定展示策略的构件。因此，SKOS 中的集合并不显式关联到某个"父"概念。这一链接必须通过专门的展示算法或使用临时扩展来（重新）建立。 |
| **文档注释** | ISO 2788 建议使用缩写 `SN` 为术语附加范围注释和定义。 | SKOS 为概念提供了更多类型的注释：范围注释、定义、历史注释等。这些属性还可进一步扩展以匹配具体需求。 |
| **标记** | ISO 指南以标准叙词表为对象，因此不涉及其他类型知识组织系统中所使用的标记问题。 | 有两种表示标记的方式：要么通过 `skos:notation` 属性，要么使用简单的标签属性（见第 4.6 节）。 |
| **概念体系** | 在 ISO 2788 中，没有对叙词表本身的显式呈现，因为术语只在单一标引词汇表的语境下被考虑。 | SKOS 受"多个知识组织系统并存"这一可能性的影响。它提出了 `ConceptScheme` 类来显式表示知识组织系统并附加描述性元数据，尽管 SKOS 自身并未为此提供专门的构件。知识组织系统与其概念之间的链接是显式的，且同一概念可以属于多个知识组织系统。 |
| **顶层概念** | 在叙词表展示中，缩写 `TT` 可用来指称所展示术语所属层次结构的最顶端术语。 | `skos:hasTopConcept` 用于把概念体系与其层次结构中构成入口的那些概念相关联。 |
| **语言管理** | 在 ISO 2788 中，术语应来自同一种语言。ISO 5964 提出让多种语言在同一个叙词表中并存。但每种语言的术语构成叙词表中相当独立的部分，彼此仅通过**翻译**链接相关联。 | 从模型的角度看，概念是独立于语言的：一个概念可以拥有不同语言的标签。借助 RDF 字面量语言标签，标签确实可以被声明为特定于语言的。因此，多种语言可以紧密地集成在同一个概念体系中。 |
| **知识组织系统间映射关系** | 语义映射关系只在多语叙词表的语境下由 ISO 5964 考虑，作为对翻译的进一步刻画。所讨论的类型有：精确等价（exact equivalence）；不精确等价（inexact equivalence）——术语表达同一大致概念但含义不完全相同；部分等价（partial equivalence）——一个术语的含义比另一个更宽；单一对多重（single-to-multiple）——源语言中由一个术语表达的概念，在目标语言中由多个术语的组合来表达。注意，ISO 5964 讨论的许多问题超出了 SKOS 的范围，例如把层次关系和关联关系从一种语言转移到另一种语言，或在找不到语义等价词时用某种语言新造术语。 | SKOS 映射关系与 ISO 5964 类型对应得相当好。例如，`skos:exactMatch` 与 `skos:closeMatch` 把"从语义角度看完全有效的等价"与"语义等价并不精确但就给定应用而言可以接受"的情形区分开来。然而，对于单个多语知识组织系统，ISO 5964 中的等价链接在 SKOS 中可以通过把等价术语作为同一概念的标签附加来表示。这契合 ISO 5964 的方法——它只需链接首选术语：此类链接可以转移到这些术语所表达概念的层面。但 ISO 5964 也允许关联非首选术语（例如 `"DNA"@en` 与 `"ADN"@fr`）。在 SKOS 中，此类链接只能使用 SKOS-XL 扩展来表示。单一对多重的翻译无法在 SKOS 中表示。至于叙词表内部的术语句法组合，需要对标准模型进行扩展。最后请注意，ISO 5964 广泛讨论了多语叙词表的展示问题，SKOS 则不涉及这一点。但与简单叙词表一样，ISO 5964 式的展示可以在 SKOS 数据之上实现——上文提到的单一对多重映射的情形除外。 |

[图：Valid XHTML 1.0 与 Valid CSS 校验徽标，图见原文档]

（全文完 · 29 页）
