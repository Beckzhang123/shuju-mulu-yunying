# OWL 2 Primer（中文全译）

> 原文：Owl 2 Primer (W3C).pdf ｜ 来源：W3C ｜ 原文页数：98 页

OWL 2 Web 本体语言 Primer（第二版）

[图] 原文为 W3C 标志图

# OWL 2 Web 本体语言 Primer（第二版）

## W3C 推荐标准 2012 年 12 月 11 日

本版本：
:   http://www.w3.org/TR/2012/REC-owl2-primer-20121211/

最新版本（系列 2）：
:   http://www.w3.org/TR/owl2-primer/

最新推荐标准：
:   http://www.w3.org/TR/owl-primer

上一版本：
:   http://www.w3.org/TR/2012/PER-owl2-primer-20121018/

编者：
:   Pascal Hitzler，莱特州立大学
:   Markus Krötzsch，牛津大学
:   Bijan Parsia，曼彻斯特大学
:   Peter F. Patel-Schneider，Nuance Communications
:   Sebastian Rudolph，FZI 信息技术研究中心

请参阅本文档的__勘误__，其中可能包含一些规范性更正。

还提供了一份以颜色标注的文档版本，显示自上一版本以来的更改。

本文档还提供以下非规范性格式：PDF 版本。

另请参阅其他翻译。

版权所有 © 2012 W3C®（MIT、ERCIM、Keio），保留所有权利。W3C 责任、商标和文档使用规则适用。

---

## 摘要

OWL 2 Web 本体语言（informally OWL 2，非正式地简称 OWL 2）是一种用于语义网（Semantic Web）的本体语言，具有形式化定义的语义。OWL 2 本体（ontology）提供类（class）、属性（property）、个体（individual）和数据值，并作为语义网文档存储。OWL 2 本体可与用 RDF 编写的信息配合使用，而 OWL 2 本体本身主要以 RDF 文档形式交换。《OWL 2 文档概览》描述了 OWL 2 的整体状况，应在阅读其他 OWL 2 文档之前先行阅读。

本 Primer 提供了对 OWL 2 的入门性介绍，包括为来自其他领域的读者提供导引，通过一个贯穿全文的运行示例展示如何用 OWL 2 首先表示简单信息、然后表示更复杂的信息，OWL 2 如何管理本体，以及最后 OWL 2 各子语言之间的区别。

## 本文档的状态

#### 可能被取代

_本节描述了本文档发布时的状态。其他文档可能取代本文档。当前 W3C 出版物列表和本技术报告的最新修订版可在 W3C 技术报告索引 http://www.w3.org/TR/ 中找到。_

#### 变更摘要

自上一版本以来没有实质性变更。有关次要变更的详细信息，请参阅变更日志和颜色标注的差异比较。

#### 请发送评论

请将任何评论发送至 public-owl-comments@w3.org
（公开存档）。尽管 OWL 工作组对本文档的工作已经完成，但评论可能会在勘误或未来版本中予以处理。欢迎开发者在 public-owl-dev@w3.org（公开存档）中进行公开讨论。

#### W3C 认可

_本文档已由 W3C 会员、软件开发者和其他 W3C 工作组及利益相关方审查，并由主任认可为 W3C 推荐标准。这是一份稳定文档，可用作参考材料或被其他文档引用。W3C 在制定推荐标准中的作用是引起对该规范的注意并促进其广泛部署。这增强了 Web 的功能和互操作性。_

#### 专利

_本文档由一个在 2004 年 2 月 5 日 W3C 专利政策下运作的组别制作。本文档仅为说明性（informative）内容。W3C 维护着与本组交付物相关的任何专利披露的公开列表；该页面还包含披露专利的说明。_

---

| 目录   - 1 引言   - 1.1 本文档指南   - 1.2 OWL 语法 - 2 什么是 OWL 2？ - 3 知识建模：基本概念 - 4 类、属性和个体——及基本建模   - 4.1 类与实例   - 4.2 类层次结构   - 4.3 类不相交   - 4.4 对象属性   - 4.5 属性层次结构   - 4.6 定义域和值域限制   - 4.7 个体的相等与不等   - 4.8 数据类型 - 5 高级类关系   - 5.1 复合类   - 5.2 属性限制   - 5.3 属性基数限制   - 5.4 个体枚举 - 6 属性的高级用法   - 6.1 属性特征   - 6.2 属性链   - 6.3 键 - 7 数据类型的高级用法 - 8 文档信息与注释   - 8.1 为公理和实体添加注释   - 8.2 本体管理   - 8.3 实体声明 - 9 OWL 2 DL 与 OWL 2 Full - 10 OWL 2 档案   - 10.1 OWL 2 EL   - 10.2 OWL 2 QL   - 10.3 OWL 2 RL - 11 OWL 工具 - 12 接下来读什么 - 13 附录：完整示例本体 - 14 附录：变更日志（说明性）   - 14.1 推荐标准以来的变更   - 14.2 提议推荐标准以来的变更   - 14.3 上次征求意见稿以来的变更 - 15 致谢 - 16 参考文献 |

## 1 引言

W3C OWL 2 Web 本体语言（OWL）是一种语义网语言，旨在表示关于事物、事物群体以及事物之间关系的丰富而复杂的知识。OWL 是一种基于计算逻辑的语言，使得用 OWL 表达的知识可以由计算机程序进行推理，既可以验证该知识的一致性，也可以使隐含知识显式化。

OWL 文档（即本体）可以发布在万维网上，并可以引用其他 OWL 本体或被其他 OWL 本体引用。OWL 是 W3C 语义网技术栈的一部分，该技术栈还包括 RDF [RDF Concepts] 和 SPARQL [SPARQL]。

本 Primer 的关键目标是帮助读者深入理解 OWL 的优势与不足。
Primer 的核心是通过一个贯穿全文的示例介绍 OWL 的大部分语言特性。Primer 中的大多数示例取自一个示例本体（该本体完整地呈现在附录中）。这个示例本体旨在以可理解的方式触及 OWL 的关键语言特性，其本身并不是一个好本体的范例。

### 1.1 本文档指南

本文档旨在提供对 OWL 2 的初步理解。特别是，它应当对尚未熟悉该主题的人来说是易于理解的。因此，我们首先在第 2 节给出关于 OWL 2 本质的高层介绍，然后第 3 节提供知识表示中一些非常基本的概念，并解释它们如何与 OWL 2 中使用的术语相关联。熟悉知识表示与推理的读者可以仅浏览本节以了解 OWL 2 的术语。

第 4–8 节描述了 OWL 提供的大部分语言特性，从非常基本的特性开始，逐步推进到更复杂的特性。
第 4 节展示并讨论 OWL 2 的基本建模特性，第 5 节介绍复合类。第 6 节讨论属性的高级建模特性。第 7 节聚焦于与数据类型相关的高级建模。第 8 节以主要用于本体管理目的的超逻辑特性作结。

在第 9 节中，我们讨论 OWL 2 DL 与 OWL 2 Full 之间的区别——这是 OWL 的两种语义视图；在第 10 节中，我们描述 OWL 2 的三个可处理子语言，称为档案（profile）。第 11 节讨论 OWL 2 的工具支持，第 12 节给出在完成我们对 OWL 2 的非正式介绍后继续阅读的指引。

最后，第 13 节列出了本文档中使用的完整示例本体。

有关 OWL 2 语言特性的全面列表，请参阅《OWL 2 快速参考指南》[OWL 2 Quick Guide]，其中提供了指向相应文档中关于语法和示例的章节的链接。

对于已经熟悉 OWL 1 的读者，《OWL 2 新特性与理由》[OWL 2 New Features and Rationale] 提供了 OWL 2 变更的全面概述。

### 1.2 OWL 语法

OWL 是一种用于语义网的语言，因此 OWL 中的名称是国际资源标识符（IRI）[RFC 3987]。由于 IRI 很长，我们经常使用缩写机制在 OWL 中书写它们。这种缩写的工作方式因可用于编码 OWL 本体的每种语法格式而异，但本文档中的示例通常无需了解这些细节即可理解。关于命名空间和相关机制的适当声明在第 8.2 节中给出。

OWL 有多种可用的语法，服务于不同目的。函数式语法（Functional-Style syntax）[OWL 2 Specification] 旨在便于规范制定，并为 OWL 2 工具（如 API 和推理器）的实现提供基础。
OWL 的 RDF/XML 语法就是 RDF/XML，对 OWL 构造有特定的转换 [OWL 2 RDF Mapping]。这是所有 OWL 2 工具都必须支持的唯一语法。
曼彻斯特语法（Manchester syntax）[OWL 2 Manchester Syntax] 是一种旨在便于非逻辑学家阅读的 OWL 语法。
OWL XML 语法是由 XML 模式 [OWL 2 XML] 定义的 OWL XML 语法。
有一些工具可以在 OWL 的不同语法之间进行转换。在许多语法形式中，OWL 语言构造也由 IRI 表示，可能需要一些声明才能像示例中那样使用缩写形式。同样，必要的细节见第 8.2 节。

附录中的示例和示例本体可以以四种不同语法中的任何一种查看，我们同时提供基于 RDF 语法的 RDF/XML [RDF Syntax] 和 Turtle [Turtle] 序列化。你可以使用下方的按钮控制全文中显示哪些语法。

下方的按钮可用于显示或隐藏可用的语法。

## 2 什么是 OWL 2？

OWL 2 是一种用于表达_本体_的语言。_本体_一词在计算机科学内外都有复杂的历史，但我们用它来指代一种特定的计算制品——即类似于程序、XML 模式或网页的东西——通常以文档形式呈现。本体是关于世界某个部分（通常称为_关注领域_或本体_主题_）的一组精确描述性陈述。精确描述满足多种目的：最显著的是，它们防止人际交流中的误解，并确保软件以统一、可预期的方式运行且与其他软件良好协作。

为了精确描述一个关注领域，提出一组核心术语（通常称为词汇表）并固定其含义是有帮助的。除了简洁的自然语言定义外，一个术语的含义可以通过陈述该术语如何与其他术语相互关联来刻画。一个_术语集_——提供词汇表连同此类相互关系信息——构成了 OWL 2 文档的一个基本部分。除了这种术语知识外，本体还可能包含所谓断言知识，它处理所考虑领域的具体对象而非一般性概念。

OWL 2 不是一种编程语言：OWL 2 是_声明式_的，即它以逻辑方式描述一种事态。然后可以使用适当的工具（所谓推理器）来推断关于该事态的进一步信息。这些推理如何在算法上实现不属于 OWL 文档的内容，而是取决于具体实现。尽管如此，任何此类问题的正确答案都由形式语义（有两种版本：_直接语义_ [OWL 2 Direct Semantics] 和_基于 RDF 的语义_ [OWL 2 RDF-Based Semantics]）预先确定。只有符合这些语义的实现才被视为 OWL 2 一致性实现（参见 [OWL 2 Conformance]）。通过其声明式本质，创建 OWL 2 文档的活动在概念上不同于编程。尽管如此，由于两种情况下都在创建复杂的形式文档，软件工程中的某些概念可以转移到本体工程中，如方法论和协作方面、模块化、模式等。

OWL 2 不是一种用于语法一致性的模式语言。与 XML 不同，OWL 2 不提供精细的手段来规定文档应在语法上如何结构化。特别是，没有办法强制某条信息（如一个人的社会保障号）必须在语法上存在。这一点应当牢记，因为 OWL 有一些特性可能被用户以这种方式误解。

OWL 2 不是一种数据库框架。诚然，OWL 2 文档存储信息，数据库也是如此。而且可以在断言信息与数据库内容之间、以及术语信息与数据库模式之间进行某种类比。然而，通常在底层假设（技术上：所使用的语义）方面存在关键差异。如果某个事实在数据库中不存在，通常被认为是假的（即所谓_封闭世界假设_），而在 OWL 2 文档的情况下，它可能只是缺失（但可能为真），遵循_开放世界假设_。此外，数据库模式通常带有上述的规范性约束语义。尽管如此，从技术上讲，数据库在许多面向本体的系统中提供了可行的后端。

## 3 知识建模：基本概念

OWL 2 是一种知识表示语言，旨在对关注领域的知识进行表达、交换和推理。要理解 OWL 2 中知识是如何表示的，首先应解释一些基本概念。这些基本概念是：

- __公理（Axioms）：__ OWL 本体所表达的基本陈述
- __实体（Entities）：__ 用于指代现实世界对象的元素
- __表达式（Expressions）：__ 从基本实体组合而成的复杂描述

虽然 OWL 2 旨在捕获知识，但 OWL 所能表示的"知识"类型当然不能反映人类知识的所有方面。OWL 可以被视为一种强大的通用建模语言，适用于人类知识的某些部分。建模过程的结果称为_本体_——这一术语也有助于避免混淆，因为"模型"一词在知识表示中常以相当不同的含义使用。

现在，为了显式地表达知识，假设它由基本片段组成是有用的，这些片段通常被称为_陈述_或_命题_。诸如"天在下雨"或"每个人都有死"之类的陈述是此类基本命题的典型例子。

事实上，每个 OWL 2 本体本质上就是此类基本"知识片段"的集合。在本体中做出的陈述在 OWL 2 中称为_公理_，本体断言其公理为真。一般而言，在给定的事态下，OWL 陈述可能为真或为假。这使它们区别于下文描述的_实体_和_表达式_。

人类在思考时会从已有知识中推导结论。OWL 的一个重要特性是，它为其所能表示的知识形式捕获了人类智能的这一方面。但一般来说，一个陈述是其他陈述的结论意味着什么？本质上意味着每当其他陈述为真时，该陈述也为真。用 OWL 术语来说：我们说一个陈述集合 _A_ _蕴涵_（entail）陈述 _a_，如果在所有 A 中所有陈述都为真的事态中，a 也为真。此外，一个陈述集合可能是_一致的_（即存在一个可能的事态，其中该集合中所有陈述同时为真），也可能是_不一致的_（不存在这样的事态）。OWL 的形式语义本质上规定了对于哪些可能的"事态"，一组特定的 OWL 陈述为真。

存在 OWL 工具——推理器——可以自动计算结论。本体公理之间的交互可能非常微妙且难以被人们理解。这既是 OWL 2 的优势也是其弱点。说是优势，因为 OWL 2 工具可以发现人们未曾注意到的信息。这使得知识工程师可以更直接地建模，系统可以提供有用的反馈和对建模的批评。说是弱点，因为人类相对难以立即预见各种构造在各种组合下的实际效果。工具支持改善了这一状况，但成功的知识工程通常仍需要一定程度的训练和经验。

仔细观察 OWL 中的陈述，我们会发现它们很少是"单块"的，而更常见的是具有一些可以显式表示的内部结构。它们通常引用世界中的对象并描述它们，例如将它们归入类别（如"玛丽是女性"）或说明它们之间的关系（如"约翰和玛丽结婚了"）。陈述的所有原子成分，无论是对象（约翰、玛丽）、类别（女性）还是关系（结婚），都称为_实体_。在 OWL 2 中，我们将对象表示为_个体_，类别表示为_类_，关系表示为_属性_。OWL 2 中的属性进一步细分。_对象属性_（Object property）将对象与对象相关联（如一个人与其配偶），而_数据属性_（Datatype property）将数据值分配给对象（如一个人的年龄）。_注释属性_（Annotation property）用于编码关于本体本身（部分）的信息（如公理的作者和创建日期），而非关于关注领域的信息。

作为 OWL 的一个核心特性，实体名称可以使用所谓_构造子_（constructor）组合成_表达式_。作为一个基本示例，原子类"女性"和"教授"可以合取组合以描述女性教授这个类。后者将由一个 OWL 类表达式描述，该表达式可用于陈述或其他表达式中。在这个意义上，表达式可以被视为由其结构定义的新实体。在 OWL 中，每种实体的构造子差异很大。类的表达式语言非常丰富和精密，而属性的表达式语言则远不如之。这些差异既有历史原因也有技术原因。

## 4 类、属性和个体——及基本建模

在上述一般性讨论之后，我们现在深入 OWL 2 建模的细节。在接下来的各节中，我们介绍 OWL 2 提供的基本建模特性，提供示例并就如何使用它们给出一些一般性评论。我们从基本特性（基本上在任何建模语言中都可获得的特性）出发，逐步推进到更高级的构造。

在此过程中，我们将表示关于一个特定家庭的信息。请注意，我们并不
打算将此示例作为 OWL 适用领域类型的代表，也不打算
作为使用 OWL 进行良好建模的典范示例，或对家庭这个相当
复杂、多变且文化相关的领域的正确表示。
相反，我们打算将其作为对 OWL 各种特性的一个相当简单的展示。

### 4.1 类与实例

我们首先介绍我们讨论的人物。这可以如下完成：

__函数式语法__

```
 ClassAssertion( :Person :Mary )
```

__RDF/XML 语法__

```
 <Person rdf:about="Mary"/>
```

__Turtle 语法__

```
 :Mary rdf:type :Person .
```

__曼彻斯特语法__

```
 Individual: Mary
   Types: Person
```

__OWL/XML 语法__

```
 <ClassAssertion>
    <Class IRI="Person"/>
    <NamedIndividual IRI="Mary"/>
 </ClassAssertion>
```

这条陈述谈论一个名为玛丽的个体，并声明该个体是一个人。更技术性地说，_是人_通过声明玛丽属于（或"是……的成员"或更技术性地说"是……的实例"）所有人的_类_来表达。
一般而言，类用于将具有某些共同点的个体分组以便引用。因此，类本质上表示个体的集合。在建模中，类常用来表示由人类思维中的概念所涵盖的对象集合，如_人_这个概念或_女人_这个概念。
因此，我们可以使用同一类型的陈述来表明玛丽是女人，方法是表达她是女人这个类的实例：

__函数式语法__

```
 ClassAssertion( :Woman :Mary )
```

__RDF/XML 语法__

```
 <Woman rdf:about="Mary"/>
```

__Turtle 语法__

```
 :Mary rdf:type :Woman .
```

__曼彻斯特语法__

```
 Individual: Mary
   Types: Woman
```

__OWL/XML 语法__

```
 <ClassAssertion>
    <Class IRI="Woman"/>
    <NamedIndividual IRI="Mary"/>
 </ClassAssertion>
```

由此也可以清楚地看到，类成员资格并非互斥的：由于可以有多种标准来对个体
分组（如性别、年龄、鞋码等），一个个体完全可能同时属于多个类。

### 4.2 类层次结构

在上一节中，我们讨论了两个类：所有人的类和所有女人的类。对人类读者来说，这两个类处于一种特殊的关系中：Person 比 Woman 更一般，意味着每当我们知道某个个体是女人，该个体就一定是人。然而，这种对应关系无法从"Person"和"Woman"这些标签中推导出来，而是我们关于世界及这些术语用法的人类背景知识的一部分。因此，为了使系统能够得出期望的结论，必须告知系统这种对应关系。在 OWL 2 中，这通过所谓的子类公理来完成：

__函数式语法__

```
 SubClassOf( :Woman :Person )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Woman">
   <rdfs:subClassOf rdf:resource="Person"/>
 </owl:Class>
```

__Turtle 语法__

```
 :Woman rdfs:subClassOf :Person .
```

__曼彻斯特语法__

```
 Class: Woman
   SubClassOf: Person
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Class IRI="Woman"/>
   <Class IRI="Person"/>
 </SubClassOf>
```

本体中存在此公理使推理器能够为每个被指定为 Woman 类实例的个体推断出它也是 Person 类的实例。作为经验法则，如果"每个 A 都是 B"这句话有意义且正确，就可以指定两个类 A 和 B 之间的子类关系。

在本体建模中，子类陈述不仅用于零散地声明此类相互依赖关系，还常用来通过指定关注领域中所有类的泛化关系来建模整个_类层次结构_。假设我们还想声明所有母亲都是女人：

__函数式语法__

```
 SubClassOf( :Mother :Woman )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Mother">
   <rdfs:subClassOf rdf:resource="Woman"/>
 </owl:Class>
```

__Turtle 语法__

```
 :Mother rdfs:subClassOf :Woman .
```

__曼彻斯特语法__

```
 Class: Mother
   SubClassOf: Woman
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Class IRI="Mother"/>
   <Class IRI="Woman"/>
 </SubClassOf>
```

那么推理器不仅能为每个被归类为母亲的个体推导出它也是女人（因而是人），还能推导出 Mother 必须是 Person 的子类——这符合我们的直觉。在技术上，这意味着类之间的子类关系是_传递的_。此外，它还是_自反的_，即每个类都是它自己的子类——这同样直观，因为显然每个人都是人等等。

我们词汇表中的类可能实际上指向相同的集合，
OWL 提供了一种机制，使它们在语义上被视为
等价的。例如，我们交替使用 Person 和 Human
这两个术语，意味着 Person 类的每个实例也是
Human 类的实例，反之亦然。如果两个类包含完全相同的个体，则它们被视为等价。以下示例声明 Person 类与 Human 类等价。

__函数式语法__

```
 EquivalentClasses( :Person :Human )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Person">
   <owl:equivalentClass rdf:resource="Human"/>
 </owl:Class>
```

__Turtle 语法__

```
 :Person owl:equivalentClass :Human .
```

__曼彻斯特语法__

```
 Class: Person
   EquivalentTo: Human
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="Person"/>
   <Class IRI="Human"/>
 </EquivalentClasses>
```

声明 Person 和 Human 等价恰好等同于声明 Person 是 Human 的子类且 Human 是 Person 的子类。
### 4.3 类不相交

在 4.1 节中我们陈述了一个个体可以是多个类的实例。然而，在某些情况下，一个类的成员资格
明确排除另一个类的成员资格。例如，考虑 Man 和 Woman 这两个类，我们知道没有个体能同时是这两个类的实例（为示例起见，我们忽略生物学上的边缘情形）。类之间的这种"不相容关系"称为_（类）不相交_（disjointness）。同样，两个类不相交这一信息是我们的背景知识的一部分，必须显式声明才能让推理系统加以利用。做法如下：

__函数式语法__

```
 DisjointClasses( :Woman :Man )
```

__RDF/XML 语法__

```
 <owl:AllDisjointClasses>
   <owl:members rdf:parseType="Collection">
     <owl:Class rdf:about="Woman"/>
     <owl:Class rdf:about="Man"/>
   </owl:members>
 </owl:AllDisjointClasses>
```

__Turtle 语法__

```
 []  rdf:type     owl:AllDisjointClasses ;
     owl:members  ( :Woman  :Man ) .
```

__曼彻斯特语法__

```
 DisjointClasses: Woman, Man
```

__OWL/XML 语法__

```
 <DisjointClasses>
     <Class IRI="Woman"/>
     <Class IRI="Man"/>
 </DisjointClasses>
```

在实践中，不相交陈述经常被遗忘或忽略。其原因或许在于人们直觉上认为类之间在不另行说明的情况下是不相交的。省略不相交陈述会丢失许多潜在有用的结论。注意在我们的示例中，需要不相交公理才能推导出玛丽不是男人。此外，给定上述公理，推理器可以推断出 Mother 类与 Man 类不相交。

### 4.4 对象属性

在前面的几节中，我们关注的是描述单个个体、它们的类成员资格，以及类之间如何基于其实例相互关联。但本体往往还需要指定个体如何与其他个体相关联。这些关系在描述家庭时是核心。我们首先表明玛丽是约翰的妻子。

__函数式语法__

```
 ObjectPropertyAssertion( :hasWife :John :Mary )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <hasWife rdf:resource="Mary"/>
 </rdf:Description>
```

__Turtle 语法__

```
 :John :hasWife :Mary .
```

__曼彻斯特语法__

```
 Individual: John
   Facts: hasWife Mary
```

__OWL/XML 语法__

```
 <ObjectPropertyAssertion>
   <ObjectProperty IRI="hasWife"/>
   <NamedIndividual IRI="John"/>
   <NamedIndividual IRI="Mary"/>
 </ObjectPropertyAssertion>
```

其中，描述个体以何种方式相关联的实体——如本例中的 hasWife——称为_属性_。

注意个体书写的顺序很重要。"玛丽是约翰的妻子"可能为真，而"约翰是玛丽的妻子"肯定不真。事实上，这是一个常见的建模错误来源，可以通过使用只允许一种直观解读的属性名来避免。
对于名词（如"wife"），这种无歧义的名称可以是带"of"或"has"的构造（wifeOf 或 hasWife）。对于动词（如"to love"），使用其变位形式（loves）或带"by"的被动形式（lovedBy）可以防止非预期的解读。

我们也可以声明两个个体_不_通过某个属性相连。例如，以下声明玛丽不是比尔的妻子。

__函数式语法__

```
 NegativeObjectPropertyAssertion( :hasWife :Bill :Mary )
```

__RDF/XML 语法__

```
 <owl:NegativePropertyAssertion>
   <owl:sourceIndividual rdf:resource="Bill"/>
   <owl:assertionProperty rdf:resource="hasWife"/>
   <owl:targetIndividual rdf:resource="Mary"/>
 </owl:NegativePropertyAssertion>
```

__Turtle 语法__

```
 []  rdf:type               owl:NegativePropertyAssertion ;
     owl:sourceIndividual   :Bill ;
     owl:assertionProperty  :hasWife ;
     owl:targetIndividual   :Mary .
```

__曼彻斯特语法__

```
 Individual: Bill
   Facts: not hasWife Mary
```

__OWL/XML 语法__

```
 <NegativeObjectPropertyAssertion>
   <ObjectProperty IRI="hasWife"/>
   <NamedIndividual IRI="Bill"/>
   <NamedIndividual IRI="Mary"/>
 </NegativeObjectPropertyAssertion>
```

否定属性断言提供了一种独特的方式，用来表达
我们知道某些不真实的事情。这类信息在 OWL 中尤为重要，因为 OWL 的默认立场
是在你另行声明之前一切都是可能的。

### 4.5 属性层次结构

在 4.2 节中我们论证了指定一个类成员资格蕴涵另一个类成员资格是有用的。本质上相同的情形也可能出现在属性上：每当已知 B 是 A 的妻子，也就已知 B 是 A 的配偶（注意，反过来不成立）。OWL 允许如下指定这一陈述：

__函数式语法__

```
 SubObjectPropertyOf( :hasWife :hasSpouse )
```

__RDF/XML 语法__

```
 <owl:ObjectProperty rdf:about="hasWife">
   <rdfs:subPropertyOf rdf:resource="hasSpouse"/>
 </owl:ObjectProperty>
```

__Turtle 语法__

```
 :hasWife rdfs:subPropertyOf :hasSpouse .
```

__曼彻斯特语法__

```
 ObjectProperty: hasWife
   SubPropertyOf: hasSpouse
```

__OWL/XML 语法__

```
 <SubObjectPropertyOf>
   <ObjectProperty IRI="hasWife"/>
   <ObjectProperty IRI="hasSpouse"/>
 </SubObjectPropertyOf>
```

属性等价也有类似的语法快捷方式，与类等价类似。

### 4.6 定义域和值域限制

通常，两个个体通过某个属性相互关联的信息允许对个体本身得出进一步的结论。特别地，可以推断类成员资格。例如，B 是 A 的妻子这一陈述显然蕴涵 B 是女人而 A 是男人。因此，在某种意义上，两个个体通过某个属性相关联的陈述携带了关于这些个体的隐式附加信息。在我们的示例中，这一附加信息可以通过类成员资格来表达。OWL 提供了声明这种对应关系的方式：

__函数式语法__

```
 ObjectPropertyDomain( :hasWife :Man ) 
 ObjectPropertyRange( :hasWife :Woman )
```

__RDF/XML 语法__

```
 <owl:ObjectProperty rdf:about="hasWife">
   <rdfs:domain rdf:resource="Man"/>
   <rdfs:range rdf:resource="Woman"/>
 </owl:ObjectProperty>
```

__Turtle 语法__

```
 :hasWife rdfs:domain :Man ;
          rdfs:range  :Woman .
```

__曼彻斯特语法__

```
 ObjectProperty: hasWife
   Domain: Man
   Range: Woman
```

__OWL/XML 语法__

```
 <ObjectPropertyDomain>
   <ObjectProperty IRI="hasWife"/>
   <Class IRI="Man"/>
 </ObjectPropertyDomain>
 <ObjectPropertyRange>
   <ObjectProperty IRI="hasWife"/>
   <Class IRI="Woman"/>
 </ObjectPropertyRange>
```

有了这两个公理，再给定例如萨莎通过属性 hasWife 与希拉里相关联的信息，推理器就能推断出萨莎是男人而希拉里是女人。

### 4.7 个体的相等与不等

注意，从目前给出的信息可以推导出约翰和玛丽不是同一个个体，因为已知他们分别是不相交的类 Man 和 Woman 的实例。然而，如果我们添加关于另一位家庭成员（比如比尔）的信息并指出他是男人，那么到目前为止没有任何信息蕴涵约翰和比尔不是同一个人。OWL 不假设不同的名称是不同个体的名称。（这种不要求"唯一名称假设"的特性特别适合语义网应用，因为在语义网中，名称可能由不同的组织在不同的时间创建，却在不知情的情况下指向同一个个体。）因此，如果要排除约翰和比尔是同一个体的可能性，必须显式地如下指定：

__函数式语法__

```
 DifferentIndividuals( :John :Bill )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <owl:differentFrom rdf:resource="Bill"/>
 </rdf:Description>
```

__Turtle 语法__

```
 :John owl:differentFrom :Bill .
```

__曼彻斯特语法__

```
 Individual: John 
   DifferentFrom: Bill
```

__OWL/XML 语法__

```
 <DifferentIndividuals>
   <NamedIndividual IRI="John"/>
   <NamedIndividual IRI="Bill"/>
 </DifferentIndividuals>
```

也可以声明两个名称指代（表示）同一个体。例如，我们可以说 James 和 Jim 是同一个体。

__函数式语法__

```
 SameIndividual( :James :Jim )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="James">
   <owl:sameAs rdf:resource="Jim"/>
 </rdf:Description>
```

__Turtle 语法__

```
 :James owl:sameAs :Jim.
```

__曼彻斯特语法__

```
 Individual: James
   SameAs: Jim
```

__OWL/XML 语法__

```
 <SameIndividual>
   <NamedIndividual IRI="James"/>
   <NamedIndividual IRI="Jim"/>
 </SameIndividual>
```

这将使推理器能够推断出：关于个体 James 给出的任何信息同样适用于个体 Jim。

### 4.8 数据类型

到目前为止，我们看到了如何通过类成员资格和通过个体与其他个体的关系来描述个体。然而在许多情况下，个体需要用数据值来描述。想想一个人的出生日期、年龄、电子邮件地址等。
为此，OWL 提供了另一类属性，所谓_数据属性_。这些属性将个体与数据值（而非与其他个体）相关联，并且可以使用许多 XML Schema 数据类型 [XML Schema Datatypes]。以下是使用数据属性的示例。它声明约翰的年龄是 51。

__函数式语法__

```
 DataPropertyAssertion( :hasAge :John "51"^^xsd:integer )
```

__RDF/XML 语法__

```
 <Person rdf:about="John">
   <hasAge rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">51</hasAge>
 </Person>
```

__Turtle 语法__

```
 :John  :hasAge  51 .
```

__曼彻斯特语法__

```
 Individual: John
   Facts: hasAge "51"^^xsd:integer
```

__OWL/XML 语法__

```
 <DataPropertyAssertion>
   <DataProperty IRI="hasAge"/>
   <NamedIndividual IRI="John"/>
   <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">51</Literal>
 </DataPropertyAssertion>
```

类似地，我们可以声明杰克的年龄_不是_ 53。

__函数式语法__

```
 NegativeDataPropertyAssertion( :hasAge :Jack "53"^^xsd:integer )
```

__RDF/XML 语法__

```
 <owl:NegativePropertyAssertion>
   <owl:sourceIndividual rdf:resource="Jack"/>
   <owl:assertionProperty rdf:resource="hasAge"/>
   <owl:targetValue rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">
     53
   </owl:targetValue>
 </owl:NegativePropertyAssertion>
```

__Turtle 语法__

```
 []  rdf:type               owl:NegativePropertyAssertion ;
     owl:sourceIndividual   :Jack ;
     owl:assertionProperty  :hasAge ;
     owl:targetValue        53 .
```

__曼彻斯特语法__

```
 Individual: Jack
   Facts: not hasAge "53"^^xsd:integer
```

__OWL/XML 语法__

```
 <NegativeDataPropertyAssertion>
   <DataProperty IRI="hasAge"/>
   <NamedIndividual IRI="Jack"/>
   <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">53</Literal>
 </NegativeDataPropertyAssertion>
```

数据属性也可以像对象属性那样声明定义域和值域。不过在这种情况下，值域将是数据类型而不是类。以下声明 hasAge 属性仅用于将人与非负整数相关联。

__函数式语法__

```
 DataPropertyDomain( :hasAge :Person ) 
 DataPropertyRange( :hasAge xsd:nonNegativeInteger )
```

__RDF/XML 语法__

```
 <owl:DatatypeProperty rdf:about="hasAge">
   <rdfs:domain rdf:resource="Person"/>
   <rdfs:range rdf:resource="http://www.w3.org/2001/XMLSchema#nonNegativeInteger"/>
 </owl:DatatypeProperty>
```

__Turtle 语法__

```
 :hasAge  rdfs:domain  :Person ;
          rdfs:range   xsd:nonNegativeInteger .
```

__曼彻斯特语法__

```
 DataProperty: hasAge
   Domain: Person
   Range:  xsd:nonNegativeInteger
```

__OWL/XML 语法__

```
 <DataPropertyDomain>
   <DataProperty IRI="hasAge"/>
   <Class IRI="Person"/>
 </DataPropertyDomain>
 <DataPropertyRange>
   <DataProperty IRI="hasAge"/>
   <Datatype IRI="http://www.w3.org/2001/XMLSchema#nonNegativeInteger"/>
 </DataPropertyRange>
```

我们在此阶段想指出一个在使用属性定义域和值域时容易犯的常见错误。在刚才这个声明 hasAge 属性仅用于将人与非负整数相关联的示例中，假设我们还添加了 Felix 属于 Cat 类且 Felix hasAge 9 的信息。从组合信息中就可以推导出 Felix 也属于 Person 类，这大概不是我们的本意。这是一个常见的建模错误：注意定义域（或值域）陈述不是对知识的约束，而是允许推理器推断进一步的知识。如果我们声明——如我们的示例中那样——只有人才有年龄，那么我们为之给出年龄的一切都自动成为人。
## 5 高级类关系

在前面的几节中，我们把类当作携带名称的某种"不透明"东西来处理。我们用它们刻画个体，并通过子类或不相交陈述将它们与其他类关联。

我们现在将展示如何将命名的类、属性和个体用作构建块来定义新类。

### 5.1 复合类

借助到目前为止所描述的语言元素，可以建模简单的本体。为了表达更复杂的知识，OWL 提供了逻辑类构造子。特别地，OWL 为逻辑与、或、非提供了语言元素。相应的 OWL 术语借自集合论：_（类）交_（intersection）、_并_（union）和_补_（complement）。这些构造子将原子类——即有名称的类——组合为复合类。

两个类的_交_恰好由那些同时是两个类实例的个体组成。以下示例声明 Mother 类恰好由那些同时是 Woman 和 Parent 实例的对象组成：

__函数式语法__

```
 EquivalentClasses(
   :Mother 
   ObjectIntersectionOf( :Woman :Parent )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Mother">
   <owl:equivalentClass>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Woman"/>
         <owl:Class rdf:about="Parent"/>
       </owl:intersectionOf>
     </owl:Class>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :Mother  owl:equivalentClass  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Woman :Parent ) 
 ] .
```

__曼彻斯特语法__

```
 Class: Mother
   EquivalentTo: Woman and Parent
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="Mother"/>
   <ObjectIntersectionOf>
     <Class IRI="Woman"/>
     <Class IRI="Parent"/>
   </ObjectIntersectionOf>
 </EquivalentClasses>
```

由此可以得出的一个推理示例是：Mother 类的所有实例也在 Parent 类中。

两个类的_并_包含至少属于这两个类之一的每个个体。因此我们可以将所有父母的类刻画为 Mother 类和 Father 类的并：

__函数式语法__

```
 EquivalentClasses(
   :Parent 
   ObjectUnionOf( :Mother :Father )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Parent">
   <owl:equivalentClass>
     <owl:Class>
       <owl:unionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Mother"/>
         <owl:Class rdf:about="Father"/>
       </owl:unionOf>
     </owl:Class>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :Parent  owl:equivalentClass  [
   rdf:type     owl:Class ;
   owl:unionOf  ( :Mother :Father )
 ] .
```

__曼彻斯特语法__

```
 Class: Parent
   EquivalentTo: Mother or Father
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="Parent"/>
   <ObjectUnionOf>
     <Class IRI="Mother"/>
     <Class IRI="Father"/>
   </ObjectUnionOf>
 </EquivalentClasses>
```

类的_补_对应于逻辑否定：它恰好由那些不是该类本身成员的对象组成。以下对无子女的人的定义使用了类补，同时展示了类构造子可以嵌套：

__函数式语法__

```
 EquivalentClasses(
   :ChildlessPerson 
   ObjectIntersectionOf(
     :Person 
     ObjectComplementOf( :Parent )
   )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="ChildlessPerson">
   <owl:equivalentClass>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Person"/>
         <owl:Class>
           <owl:complementOf rdf:resource="Parent"/>
         </owl:Class>
       </owl:intersectionOf>
     </owl:Class>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :ChildlessPerson  owl:equivalentClass  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Person  
                         [ rdf:type          owl:Class ;
                           owl:complementOf  :Parent ] ) 
 ] .
```

__曼彻斯特语法__

```
 Class: ChildlessPerson
   EquivalentTo: Person and not Parent
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="ChildlessPerson"/>
   <ObjectIntersectionOf>
     <Class IRI="Person"/>
     <ObjectComplementOf>
       <Class IRI="Parent"/>
     </ObjectComplementOf>
   </ObjectIntersectionOf>
 </EquivalentClasses>
```

以上所有示例都展示了类构造子的用法，即将新类_定义_为其他类的组合。当然，也可以将类构造子与子类陈述一起使用，以指出一个类的必要但不充分条件。以下陈述指出每个 Grandfather 既是男人又是父母（而反过来不必然成立）：

__函数式语法__

```
 SubClassOf( 
   :Grandfather 
   ObjectIntersectionOf( :Man :Parent )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Grandfather">
   <rdfs:subClassOf>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Man"/>
         <owl:Class rdf:about="Parent"/>
       </owl:intersectionOf>
     </owl:Class>
   </rdfs:subClassOf>
 </owl:Class>
```

__Turtle 语法__

```
 :Grandfather  rdfs:subClassOf  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Man :Parent )
 ] .
```

__曼彻斯特语法__

```
 Class: Grandfather
   SubClassOf: Man and Parent
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Class IRI="Grandfather"/>
   <ObjectIntersectionOf>
     <Class IRI="Man"/>
     <Class IRI="Parent"/>
   </ObjectIntersectionOf>
 </SubClassOf>
```

一般而言，复合类可以用于命名类可以出现的任何位置，因此也可用于类断言中。以下示例演示了这一点，它断言杰克是人但不是父母。

__函数式语法__

```
 ClassAssertion(
   ObjectIntersectionOf(
     :Person 
     ObjectComplementOf( :Parent )
   ) 
   :Jack
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="Jack">
   <rdf:type>
     <owl:Class>
       <owl:intersectionOf  rdf:parseType="Collection">
         <owl:Class rdf:about="Person"/>
         <owl:Class>
           <owl:complementOf rdf:resource="Parent"/>
         </owl:Class>
       </owl:intersectionOf>
     </owl:Class>
   </rdf:type>
 </rdf:Description>
```

__Turtle 语法__

```
 :Jack  rdf:type  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Person  
                         [ rdf:type          owl:Class ;
                           owl:complementOf  :Parent     ]
                       )
 ] .
```

__曼彻斯特语法__

```
 Individual: Jack
   Types: Person and not Parent
```

__OWL/XML 语法__

```
 <ClassAssertion>
   <ObjectIntersectionOf>
    <Class IRI="Person"/>
    <ObjectComplementOf>
      <Class IRI="Parent"/>
    </ObjectComplementOf>
   </ObjectIntersectionOf>
   <NamedIndividual IRI="Jack"/>
 </ClassAssertion>
```

### 5.2 属性限制

属性限制为复合类提供了另一类基于逻辑的构造子。顾名思义，属性限制使用涉及属性的构造子。

一种称为_存在量化_（existential quantification）的属性限制将一个类定义为所有通过某个特定属性与另一个作为某类实例的个体相连的个体的集合。这最好用一个示例来解释，如下例将父母的类定义为通过 hasChild 属性与某个人相连的个体的类。

__函数式语法__

```
 EquivalentClasses(
   :Parent 
   ObjectSomeValuesFrom( :hasChild :Person )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Parent">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:resource="hasChild"/>
       <owl:someValuesFrom rdf:resource="Person"/>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :Parent  owl:equivalentClass  [
   rdf:type            owl:Restriction ;
   owl:onProperty      :hasChild ;
   owl:someValuesFrom  :Person
 ] .
```

__曼彻斯特语法__

```
 Class: Parent
   EquivalentTo: hasChild some Person
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="Parent"/>
   <ObjectSomeValuesFrom>
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Person"/>
   </ObjectSomeValuesFrom>
 </EquivalentClasses>
```

这意味着存在一种预期：对于 Parent 的每个实例，
都存在至少一个孩子，且该孩子是
Person 类的成员。这对于捕获_不完整的
知识_很有用。例如，萨莉告诉我们鲍勃是一位父母，
因此即使我们不知道
孩子的名字，我们也可以推断他至少有一个孩子。存在量化用法的自然语言标志是"一些""某个"之类的词。

另一种属性限制称为_全称量化_（universal quantification），用于描述一个个体类，其中所有相关联的个体都必须是给定类的实例。我们可以用以下陈述来表明某人是快乐的人恰好当其所有子女都是快乐的人。

__函数式语法__

```
 EquivalentClasses(
   :HappyPerson 
   ObjectAllValuesFrom( :hasChild :HappyPerson )
 )
```

__RDF/XML 语法__

```
 <owl:Class>
   <owl:Class rdf:about="HappyPerson"/>
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:resource="hasChild"/>
       <owl:allValuesFrom rdf:resource="HappyPerson"/>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :HappyPerson  rdf:type    owl:Class ;
     owl:equivalentClass  [
       rdf:type           owl:Restriction ;
       owl:onProperty     :hasChild ;
       owl:allValuesFrom  :Happy
     ] .
```

__曼彻斯特语法__

```
 Class: HappyPerson
   EquivalentTo: hasChild only HappyPerson
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="HappyPerson"/>
   <ObjectAllValuesFrom>
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Happy"/>
   </ObjectAllValuesFrom>
 </EquivalentClasses>
```

这个示例还表明 OWL 陈述允许以某种方式自引用；类 HappyPerson 在等价陈述的两边都被使用。

属性限制的用法可能给"建模初学者"造成一些概念上的困惑。作为经验法则，在将自然语言陈述
翻译为逻辑公理时，存在量化出现的频率远高于全称量化。全称量化用法的自然语言标志是"只""仅""无非是"之类的词。

关于全称角色限制有一个特别的误解。以前面的幸福公理为例。直觉上的解读提示，一个人要快乐，必须至少有一个快乐的子女。然而事实并非如此：任何不是属性 hasChild "起点"的个体，都是任何通过对 hasChild 的全称量化定义的类的成员。因此，按照前面的陈述，每个无子女的人都会被认定为快乐的。要将上述意图中的解读形式化，该陈述必须写成如下形式：

__函数式语法__

```
 EquivalentClasses(
   :HappyPerson 
   ObjectIntersectionOf(
     ObjectAllValuesFrom( :hasChild :HappyPerson )
     ObjectSomeValuesFrom( :hasChild :HappyPerson )
   )
 )
```

__RDF/XML 语法__

```
 <owl:Class>
   <owl:Class rdf:about="HappyPerson"/>
   <owl:equivalentClass>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Restriction>
           <owl:onProperty rdf:resource="hasChild"/>
           <owl:allValuesFrom rdf:resource="HappyPerson"/>
         </owl:Restriction>
         <owl:Restriction>
           <owl:onProperty rdf:resource="hasChild"/>
           <owl:someValuesFrom rdf:resource="HappyPerson"/>
         </owl:Restriction>
        </owl:intersectionOf>
     </owl:Class>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :HappyPerson  rdf:type    owl:Class ;
     owl:equivalentClass  [
       rdf:type            owl:Class ;
       owl:intersectionOf  ( [ rdf:type            owl:Restriction ;
                               owl:onProperty      :hasChild ;
                               owl:allValuesFrom   :Happy            ]
                             [ rdf:type            owl:Restriction ;
                               owl:onProperty      :hasChild ;
                               owl:someValuesFrom  :Happy            ]
                           )
     ] .
```

__曼彻斯特语法__

```
 Class: HappyPerson
   EquivalentTo: hasChild only HappyPerson and hasChild some HappyPerson
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="HappyPerson"/>
   <ObjectIntersectionOf>
     <ObjectAllValuesFrom>
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="HappyPerson"/>
     </ObjectAllValuesFrom>
     <ObjectSomeValuesFrom>
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="HappyPerson"/>
     </ObjectSomeValuesFrom>
   </ObjectIntersectionOf>
 </EquivalentClasses>
```

这个示例还展示了属性限制如何与复合类嵌套使用。

属性限制还可以用来描述与某个特定个体相关联的个体类。例如我们可以定义约翰的子女这个类：

__函数式语法__

```
 EquivalentClasses( 
   :JohnsChildren 
   ObjectHasValue( :hasParent :John )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="JohnsChildren">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:resource="hasParent"/>
       <owl:hasValue rdf:resource="John"/>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :JohnsChildren  owl:equivalentClass  [
   rdf:type        owl:Restriction ;
   owl:onProperty  :hasParent ;
   owl:hasValue    :John
 ] .
```

__曼彻斯特语法__

```
 Class: JohnsChildren
   EquivalentTo: hasParent value John
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="JohnsChildren"/>
   <ObjectHasValue>
     <ObjectProperty IRI="hasParent"/>
     <NamedIndividual IRI="John"/>
   </ObjectHasValue>
 </EquivalentClasses>
```

作为个体通过属性相互关联的一种特殊情形，一个个体可以与自身关联。以下示例展示了如何表示所有自恋者都爱自己这一想法。

__函数式语法__

```
 EquivalentClasses(
   :NarcisticPerson 
   ObjectHasSelf( :loves ) 
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="NarcisticPerson">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:resource="loves"/>
       <owl:hasSelf rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">
         true
       </owl:hasSelf>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :NarcisticPerson owl:equivalentClass  [
   rdf:type        owl:Restriction ;
   owl:onProperty  :loves ;
   owl:hasSelf     "true"^^xsd:boolean .
 ] .
```

__曼彻斯特语法__

```
 Class: NarcisticPerson
   EquivalentTo: loves Self
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="NarcisticPerson"/>
   <ObjectHasSelf>
     <ObjectProperty IRI="loves"/>
   </ObjectHasSelf>
 </EquivalentClasses>
```
### 5.3 属性基数限制

使用全称量化，我们可以对某人的所有子女说些什么，而存在量化允许我们提及（至少）其中一个。然而，我们可能想要指定限制中涉及的个体的数量。事实上，我们可以根据子女的数量来构造类。以下示例声明约翰最多有四个本身也是父母的子女：

__函数式语法__

```
 ClassAssertion(
   ObjectMaxCardinality( 4 :hasChild :Parent ) 
   :John
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <rdf:type>
     <owl:Restriction>
       <owl:maxQualifiedCardinality rdf:datatype="http://www.w3.org/2001/XMLSchema#nonNegativeInteger">
         4
       </owl:maxQualifiedCardinality>
       <owl:onProperty rdf:resource="hasChild"/>
       <owl:onClass rdf:resource="Parent"/>
     </owl:Restriction>
   </rdf:type>
 </rdf:Description>
```

__Turtle 语法__

```
 :John  rdf:type  [
   rdf:type                     owl:Restriction ;
   owl:maxQualifiedCardinality  "4"^^xsd:nonNegativeInteger ;
   owl:onProperty               :hasChild ;
   owl:onClass                  :Parent
 ] .
```

__曼彻斯特语法__

```
 Individual: John
   Types: hasChild max 4 Parent
```

__OWL/XML 语法__

```
 <ClassAssertion>
   <ObjectMaxCardinality cardinality="4">
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Parent"/>
   </ObjectMaxCardinality>
   <NamedIndividual IRI="John"/>
 </ClassAssertion>
```

注意该陈述允许约翰有任意多的其他不是父母的子女。

类似地，也可以声明最小数量，即声明约翰是属于至少有两个身为父母的子女的个体类的实例：

__函数式语法__

```
 ClassAssertion(
   ObjectMinCardinality( 2 :hasChild :Parent ) 
   :John
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <rdf:type>
     <owl:Restriction>
       <owl:minQualifiedCardinality rdf:datatype="http://www.w3.org/2001/XMLSchema#nonNegativeInteger">
         2
       </owl:minQualifiedCardinality>
       <owl:onProperty rdf:resource="hasChild"/>
       <owl:onClass rdf:resource="Parent"/>
     </owl:Restriction>
   </rdf:type>
 </rdf:Description>
```

__Turtle 语法__

```
 :John  rdf:type  [
   rdf:type                     owl:Restriction ;
   owl:minQualifiedCardinality  "2"^^xsd:nonNegativeInteger ;
   owl:onProperty               :hasChild ;
   owl:onClass                  :Parent
 ] .
```

__曼彻斯特语法__

```
 Individual: John
   Types: hasChild min 2 Parent
```

__OWL/XML 语法__

```
 <ClassAssertion>
   <ObjectMinCardinality cardinality="2">
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Parent"/>
   </ObjectMinCardinality>
   <NamedIndividual IRI="John"/>
 </ClassAssertion>
```

如果我们恰好知道约翰身为父母的子女的确切数量，可以如下指定：

__函数式语法__

```
 ClassAssertion( 
   ObjectExactCardinality( 3 :hasChild :Parent ) 
   :John
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <rdf:type>
     <owl:Restriction>
       <owl:qualifiedCardinality rdf:datatype="http://www.w3.org/2001/XMLSchema#nonNegativeInteger">
         3
       </owl:qualifiedCardinality>
       <owl:onProperty rdf:resource="hasChild"/>
       <owl:onClass rdf:resource="Parent"/>
     </owl:Restriction>
   </rdf:type>
 </rdf:Description>
```

__Turtle 语法__

```
 :John  rdf:type  [
   rdf:type                  owl:Restriction ;
   owl:qualifiedCardinality  "3"^^xsd:nonNegativeInteger ;
   owl:onProperty            :hasChild ;
   owl:onClass               :Parent
 ] .
```

__曼彻斯特语法__

```
 Individual: John
   Types: hasChild exactly 3 Parent
```

__OWL/XML 语法__

```
 <ClassAssertion>
   <ObjectExactCardinality cardinality="3">
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Parent"/>
   </ObjectExactCardinality>
   <NamedIndividual IRI="John"/>
 </ClassAssertion>
```

在基数限制中，提供类是可选的；如果我们只想谈论约翰所有子女的数量，可以这样写：

__函数式语法__

```
 ClassAssertion(
   ObjectExactCardinality( 5 :hasChild ) 
   :John
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <rdf:type>
     <owl:Restriction>
       <owl:cardinality rdf:datatype="http://www.w3.org/2001/XMLSchema#nonNegativeInteger">
         5
       </owl:cardinality>
       <owl:onProperty rdf:resource="hasChild"/>
     </owl:Restriction>
   </rdf:type>
 </rdf:Description>
```

__Turtle 语法__

```
 :John  rdf:type  [
   rdf:type         owl:Restriction ;
   owl:cardinality  "5"^^xsd:nonNegativeInteger ;
   owl:onProperty   :hasChild
 ] .
```

__曼彻斯特语法__

```
 Individual: John
   Types: hasChild exactly 5
```

__OWL/XML 语法__

```
 <ClassAssertion>
   <ObjectExactCardinality cardinality="5">
     <ObjectProperty IRI="hasChild"/>
   </ObjectExactCardinality>
   <NamedIndividual IRI="John"/>
 </ClassAssertion>
```

### 5.4 个体枚举

描述一个类的一种非常直接的方式就是枚举它的所有实例。OWL 提供了这种可能性，例如我们可以创建一个生日宾客的类：

__函数式语法__

```
 EquivalentClasses(
   :MyBirthdayGuests
   ObjectOneOf( :Bill :John :Mary)
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="MyBirthdayGuests">
   <owl:equivalentClass>
     <owl:Class>
       <owl:oneOf rdf:parseType="Collection">
         <rdf:Description rdf:about="Bill"/>
         <rdf:Description rdf:about="John"/>
         <rdf:Description rdf:about="Mary"/>
       </owl:oneOf>
     </owl:Class>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :MyBirthdayGuests  owl:equivalentClass  [
   rdf:type   owl:Class ;
   owl:oneOf  ( :Bill  :John  :Mary )
 ] .
```

__曼彻斯特语法__

```
 Class: MyBirthdayGuests
   EquivalentTo: { Bill, John, Mary }
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="MyBirthdayGuests"/>
   <ObjectOneOf>
     <NamedIndividual IRI="Bill"/>
     <NamedIndividual IRI="John"/>
     <NamedIndividual IRI="Mary"/>
   </ObjectOneOf>
 </EquivalentClasses>
```

注意这个公理提供了比 4.1 节中描述的简单断言 Bill、John 和 Mary 的类成员资格更多的信息。除此之外，它还规定 Bill、John 和 Mary 是 MyBirthdayGuests 的_仅有_成员。因此，以这种方式定义的类有时被称为_封闭类_或枚举集。如果我们现在断言 Jeff 是 MyBirthdayGuests 的实例，其结果是 Jeff 必须等于上述三人之一。

## 6 属性的高级用法

到目前为止，我们关注的是仅仅被用作类表达式构建块的类和属性。下面我们将看到 OWL 2 在属性方面还提供哪些其他建模能力。

### 6.1 属性特征

有时一个属性可以通过取另一个属性并改变其方向（即取逆）来获得。例如，属性 hasParent 可以定义为 hasChild 的逆属性：

__函数式语法__

```
 InverseObjectProperties( :hasParent :hasChild )
```

__RDF/XML 语法__

```
 <owl:ObjectProperty rdf:about="hasParent">
   <owl:inverseOf rdf:resource="hasChild"/>
 </owl:ObjectProperty>
```

__Turtle 语法__

```
 :hasParent owl:inverseOf :hasChild .
```

__曼彻斯特语法__

```
 ObjectProperty: hasParent
   InverseOf: hasChild
```

__OWL/XML 语法__

```
 <InverseObjectProperties>
   <ObjectProperty IRI="hasParent"/>
   <ObjectProperty IRI="hasChild"/>
 </InverseObjectProperties>
```

例如，这将允许对任意个体 A 和 B（其中 A 通过 hasChild 属性与 B 相连）推导出 B 和 A 也通过 hasParent 属性相互关联。然而，如果我们只是想在类表达式中使用某个属性的逆，并不需要为它显式地分配一个名称。在定义 Orphan 类时，我们可以不使用新的 hasParent 属性，而是直接将其指称为 hasChild 的逆：

__函数式语法__

```
 EquivalentClasses(
   :Orphan
   ObjectAllValuesFrom(
     ObjectInverseOf( :hasChild )
     :Dead
   )
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Orphan">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty>
         <owl:ObjectProperty>
           <owl:inverseOf rdf:resource="hasChild"/>
         </owl:ObjectProperty>
       </owl:onProperty>
       <owl:allValuesFrom rdf:resource="Dead"/>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
```

__Turtle 语法__

```
 :Orphan  owl:equivalentClass  [
   rdf:type           owl:Restriction ;
   owl:onProperty     [ owl:inverseOf  :hasChild ] ;
   owl:allValuesFrom  :Dead 
 ] .
```

__曼彻斯特语法__

```
 Class: Orphan
   EquivalentTo: inverse hasChild only Dead
```

__OWL/XML 语法__

```
 <EquivalentClasses>
   <Class IRI="Orphan"/>
   <ObjectAllValuesFrom>
     <ObjectInverseOf>
       <ObjectProperty IRI="hasChild"/>
     </ObjectInverseOf>
     <Class IRI="Dead"/>
   </ObjectAllValuesFrom>
 </EquivalentClasses>
```

在某些情况下，一个属性与其逆恰好重合，换言之，属性的方向无关紧要。例如，属性 hasSpouse 将 A 与 B 关联恰好当它将 B 与 A 关联。出于显而易见的原因，具有这种特征的属性称为_对称的_（symmetric），可以如下指定

__函数式语法__

```
 SymmetricObjectProperty( :hasSpouse )
```

__RDF/XML 语法__

```
 <owl:SymmetricProperty rdf:about="hasSpouse"/>
```

__Turtle 语法__

```
 :hasSpouse  rdf:type  owl:SymmetricProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasSpouse
   Characteristics: Symmetric
```

__OWL/XML 语法__

```
 <SymmetricObjectProperty>
   <ObjectProperty IRI="hasSpouse"/>
 </SymmetricObjectProperty>
```

另一方面，属性也可以是_非对称的_（asymmetric），意味着如果它连接 A 与 B，就绝不连接 B 与 A。显然（排除时间旅行导致的悖论场景），属性 hasChild 就是这种情况，表达如下：

__函数式语法__

```
 AsymmetricObjectProperty( :hasChild )
```

__RDF/XML 语法__

```
 <owl:AsymmetricProperty rdf:about="hasChild"/>
```

__Turtle 语法__

```
 :hasChild  rdf:type  owl:AsymmetricProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasChild
   Characteristics: Asymmetric
```

__OWL/XML 语法__

```
 <AsymmetricObjectProperty>
   <ObjectProperty IRI="hasChild"/>
 </AsymmetricObjectProperty>
```

注意非对称是一个比"非对称的否定"强得多的概念。类似地，对称是一个比"非非对称"强得多的概念。（译注：原文为 "being asymmetric is a much stronger notion than being non-symmetric. Likewise, being symmetric is a much stronger notion than being non-asymmetric."，即"非对称"强于"不对称"，"对称"强于"不非对称"。）

之前，我们类比子类考虑了子属性。结果表明，将类不相交的概念转移到属性上也是有意义的：如果没有任何两个个体同时被两个属性相互关联，则这两个属性不相交。遵循普通法，我们可以据此声明亲子婚姻不可能发生：

__函数式语法__

```
 DisjointObjectProperties( :hasParent :hasSpouse )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="hasParent">
   <owl:propertyDisjointWith rdf:resource="hasSpouse"/>
 </rdf:Description>
```

__Turtle 语法__

```
 :hasParent  owl:propertyDisjointWith  :hasSpouse .
```

__曼彻斯特语法__

```
 DisjointProperties: hasParent, hasSpouse
```

__OWL/XML 语法__

```
 <DisjointObjectProperties>
   <ObjectProperty IRI="hasParent"/>
   <ObjectProperty IRI="hasSpouse"/>
 </DisjointObjectProperties>
```

属性还可以是_自反的_（reflexive）：这种属性将一切与自身相关联。对于以下示例，注意每个人都有他/她自己作为亲属。

__函数式语法__

```
 ReflexiveObjectProperty( :hasRelative )
```

__RDF/XML 语法__

```
 <owl:ReflexiveProperty rdf:about="hasRelative"/>
```

__Turtle 语法__

```
 :hasRelative  rdf:type  owl:ReflexiveProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasRelative
   Characteristics: Reflexive
```

__OWL/XML 语法__

```
 <ReflexiveObjectProperty>
   <ObjectProperty IRI="hasRelative"/>
 </ReflexiveObjectProperty>
```

注意这并不必然意味着被自反属性关联的每两个个体是同一的。

属性还可以是_反自反的_（irreflexive），意味着没有个体能通过这样的角色与自身相关联。一个典型示例如下，它简单声明没有人能成为他自己的父母。

__函数式语法__

```
 IrreflexiveObjectProperty( :parentOf )
```

__RDF/XML 语法__

```
 <owl:IrreflexiveProperty rdf:about="parentOf"/>
```

__Turtle 语法__

```
 :parentOf  rdf:type  owl:IrreflexiveProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: parentOf
   Characteristics: Irreflexive
```

__OWL/XML 语法__

```
 <IrreflexiveObjectProperty>
   <ObjectProperty IRI="parentOf"/>
 </IrreflexiveObjectProperty>
```

接下来，考虑 hasHusband 属性。由于每个人只能有一个丈夫（为示例起见我们对此视为理所当然），每个个体最多可以通过 hasHusband 属性与另外一个个体相连。这类属性称为_函数性的_（functional），描述如下：

__函数式语法__

```
 FunctionalObjectProperty( :hasHusband )
```

__RDF/XML 语法__

```
 <owl:FunctionalProperty rdf:about="hasHusband"/>
```

__Turtle 语法__

```
 :hasHusband  rdf:type  owl:FunctionalProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasHusband
   Characteristics: Functional
```

__OWL/XML 语法__

```
 <FunctionalObjectProperty>
   <ObjectProperty IRI="hasHusband"/>
 </FunctionalObjectProperty>
```

注意该陈述并不要求每个个体都有丈夫，它只是声明不能多于一个。此外，如果我们另外有一条陈述说玛丽的丈夫是 James，另一条说玛丽的丈夫是 Jim，就可以推断出 Jim 和 James 必定指同一个体。

也可以指明给定属性的逆是函数性的：

__函数式语法__

```
 InverseFunctionalObjectProperty( :hasHusband )
```

__RDF/XML 语法__

```
 <owl:InverseFunctionalProperty rdf:about="hasHusband"/>
```

__Turtle 语法__

```
 :hasHusband  rdf:type  owl:InverseFunctionalProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasHusband
   Characteristics: InverseFunctional
```

__OWL/XML 语法__

```
 <InverseFunctionalObjectProperty>
   <ObjectProperty IRI="hasHusband"/>
 </InverseFunctionalObjectProperty>
```

这表明一个个体最多只能是另外一个个体的丈夫。该示例也说明了函数性与逆函数性之间的区别：在一夫多妻的情况下，前一公理有效而后者无效。

现在看看属性 hasAncestor，它旨在每当 A 是 B 的直系后代时将个体 A 和 B 相关联。显然，属性 hasParent 是 hasAncestor 的一个"特例"，可以定义为它的子属性。不过，如果能"自动"包含父母的父母（以及父母的父母的父母）就好了。这可以通过将 hasAncestor 定义为_传递的_（transitive）属性来完成。传递属性在将 A 与 B 相连且将 B 与 C 相连（对某个个体 B）时，也将 A 与 C 相连。

__函数式语法__

```
 TransitiveObjectProperty( :hasAncestor )
```

__RDF/XML 语法__

```
 <owl:TransitiveProperty rdf:about="hasAncestor"/>
```

__Turtle 语法__

```
 :hasAncestor  rdf:type  owl:TransitiveProperty .
```

__曼彻斯特语法__

```
 ObjectProperty: hasAncestor
   Characteristics: Transitive
```

__OWL/XML 语法__

```
 <TransitiveObjectProperty>
   <ObjectProperty IRI="hasAncestor"/>
 </TransitiveObjectProperty>
```
### 6.2 属性链

上一节最后一个示例蕴涵：只要存在 hasParent 属性链，就存在 hasAncestor 属性。而我们可能想更具体一些，转而定义例如一个 hasGrandparent 属性。在技术上，这意味着我们希望 hasGrandparent 连接所有由恰好两个 hasParent 属性构成的链所相连的个体。与前面的 hasAncestor 示例不同，我们不希望 hasParent 成为 hasGrandparent 的特例，也不希望 hasGrandparent 指向曾祖父母等。我们可以如下表达每条这样的链都必须由一个 hasGrandparent 属性跨越：

__函数式语法__

```
 SubObjectPropertyOf( 
   ObjectPropertyChain( :hasParent :hasParent ) 
   :hasGrandparent 
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="hasGrandparent">
       <owl:propertyChainAxiom rdf:parseType="Collection">
               <owl:ObjectProperty rdf:about="hasParent"/>
               <owl:ObjectProperty rdf:about="hasParent"/>
       </owl:propertyChainAxiom>
 </rdf:Description>
```

__Turtle 语法__

```
 :hasGrandparent  owl:propertyChainAxiom  ( :hasParent  :hasParent ) .
```

__曼彻斯特语法__

```
 ObjectProperty: hasGrandparent
   SubPropertyChain: hasParent o hasParent
```

__OWL/XML 语法__

```
 <SubObjectPropertyOf>
   <ObjectPropertyChain>
     <ObjectProperty IRI="hasParent"/>
     <ObjectProperty IRI="hasParent"/>
   </ObjectPropertyChain>
   <ObjectProperty IRI="hasGrandparent"/>
 </SubObjectPropertyOf>
```

### 6.3 键

在 OWL 2 中，一组（数据或对象）属性可以被指定为某个类表达式的键（key）。这意味着该类表达式的每个命名实例都由这些属性相对于该实例所取的一组值唯一地标识。

一个简单的例子是通过一个人的社会保障号来标识这个人。

__函数式语法__

```
 HasKey( :Person () ( :hasSSN ) )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Person">
   <owl:hasKey rdf:parseType="Collection">
     <owl:DataProperty rdf:about="hasSSN"/>
   </owl:hasKey>
 </owl:Class>
```

__Turtle 语法__

```
 :Person owl:hasKey ( :hasSSN ) .
```

__曼彻斯特语法__

```
 Class: Person
   HasKey: hasSSN
```

__OWL/XML 语法__

```
 <HasKey>
   <Class IRI="Person"/>
   <DataProperty IRI="hasSSN"/>
 </HasKey>
```

## 7 数据类型的高级用法

在 4.8 节中，我们了解到个体可以被赋予数值信息，本质上是通过数据属性将个体与数据值相连——正如对象属性连接到其他领域个体一样。事实上，这些平行关系还延伸到数据类型用法的更高级特性。

首先，数据值被分组为数据类型，我们在 4.8 节已经看到对数据属性的值域限制如何用来指明该属性可以连接的值的种类。此外，还可以通过约束或组合现有数据类型来表达和定义新的数据类型。

数据类型可以经由所谓_侧面_（facet）来限制，这一机制借自 XML Schema 数据类型 [XML Schema Datatypes]。在以下示例中，我们通过将整数类型约束为（含）0 到 150 之间的值来定义一个新的年龄数据类型。

__函数式语法__

```
 DatatypeDefinition(
   :personAge
   DatatypeRestriction( xsd:integer           
     xsd:minInclusive "0"^^xsd:integer
     xsd:maxInclusive "150"^^xsd:integer
   )
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="personAge">
   <owl:equivalentClass>
     <rdfs:Datatype>
       <owl:onDatatype rdf:resource="http://www.w3.org/2001/XMLSchema#integer"/>
       <owl:withRestrictions rdf:parseType="Collection">
         <rdf:Description>
           <xsd:minInclusive rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">0</xsd:minInclusive>
         </rdf:Description>
         <rdf:Description>
           <xsd:maxInclusive rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">150</xsd:maxInclusive> 
         </rdf:Description>         
       </owl:withRestrictions>
     </rdfs:Datatype>
   </owl:equivalentClass>
 </rdf:Description>
```

__Turtle 语法__

```
 :personAge  owl:equivalentClass
  [ rdf:type  rdfs:Datatype;
    owl:onDatatype  xsd:integer;
    owl:withRestrictions (
       [ xsd:minInclusive  "0"^^xsd:integer ]
       [ xsd:maxInclusive  "150"^^xsd:integer ] 
    )
  ] .
```

__曼彻斯特语法__

```
 Datatype: personAge
   EquivalentTo: integer[<= 0 , >= 150]
```

__OWL/XML 语法__

```
 <DatatypeDefinition>
    <Datatype IRI="personAge"/>
    <DatatypeRestriction>
       <Datatype IRI="http://www.w3.org/2001/XMLSchema#integer"/>
       <FacetRestriction facet="http://www.w3.org/2001/XMLSchema#minInclusive">
         <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">0</Literal>
       </FacetRestriction>
       <FacetRestriction facet="http://www.w3.org/2001/XMLSchema#maxInclusive">
         <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">150</Literal>
       </FacetRestriction>
    </DatatypeRestriction>
  </DatatypeDefinition>
```

类似地，数据类型可以像类一样通过补、交和并来组合。因此，假设我们已经定义了数据类型 minorAge，我们就可以通过从 personAge 中排除 minorAge 的所有数据值来定义数据类型 majorAge：

__函数式语法__

```
 DatatypeDefinition(
   :majorAge
   DataIntersectionOf(
     :personAge 
     DataComplementOf( :minorAge ) 
   ) 
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="majorAge">
   <owl:equivalentClass>
     <rdfs:Datatype>
       <owl:intersectionOf rdf:parseType="Collection">
         <rdf:Description rdf:about="personAge"/>
         <rdfs:Datatype>
           <owl:datatypeComplementOf rdf:resource="minorAge"/> 
         </rdfs:Datatype>
       </owl:intersectionOf>
     </rdfs:Datatype>
   </owl:equivalentClass>
 </rdf:Description>
```

__Turtle 语法__

```
 :majorAge  owl:equivalentClass
   [ rdf:type  rdfs:Datatype;
     owl:intersectionOf (
        :personAge
        [ rdf:type  rdfs:Datatype;
          owl:datatypeComplementOf  :minorAge ] 
     )
   ] .
```

__曼彻斯特语法__

```
 Datatype: majorAge
    EquivalentTo: personAge and not minorAge
```

__OWL/XML 语法__

```
 <DatatypeDefinition>
    <Datatype IRI="majorAge"/>
    <DataIntersectionOf>
       <Datatype IRI="personAge"/>
       <DataComplementOf>
         <Datatype IRI="minorAge"/>
       </DataComplementOf>
    </DataIntersectionOf>
  </DatatypeDefinition>
```

此外，还可以仅通过枚举一个数据类型所包含的数据值来生成新的数据类型。

__函数式语法__

```
 DatatypeDefinition(
   :toddlerAge
   DataOneOf( "1"^^xsd:integer "2"^^xsd:integer ) 
 )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="toddlerAge">
   <owl:equivalentClass>
     <rdfs:Datatype>
       <owl:oneOf>
         <rdf:Description>
           <rdf:first rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">1</rdf:first>
           <rdf:rest>
             <rdf:Description>
               <rdf:first rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">2</rdf:first>
               <rdf:rest rdf:resource="http://www.w3.org/1999/02/22-rdf-syntax-ns#nil"/>
             </rdf:Description>
           </rdf:rest>
         </rdf:Description>
       </owl:oneOf>
     </rdfs:Datatype>
   </owl:equivalentClass>
 </rdf:Description>
```

__Turtle 语法__

```
 :toddlerAge  owl:equivalentClass
   [ rdf:type rdfs:Datatype;
     owl:oneOf (  "1"^^xsd:integer  "2"^^xsd:integer )
   ] .
```

__曼彻斯特语法__

```
 Datatype: toddlerAge
    EquivalentTo: { 1, 2 }
```

__OWL/XML 语法__

```
 <DatatypeDefinition>
    <Datatype IRI="toddlerAge"/>
    <DataOneOf>
      <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">1</Literal> 
      <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">2</Literal>
    </DataOneOf>
</DatatypeDefinition>
```

在 6.1 节中，我们看到了刻画对象属性的一些方式。其中一些也适用于数据属性。例如，我们可以通过将 hasAge 数据属性刻画为函数性的来表达每个人只有一个年龄：

__函数式语法__

```
 FunctionalDataProperty( :hasAge )
```

__RDF/XML 语法__

```
 <owl:FunctionalProperty rdf:about="hasAge"/>
```

__Turtle 语法__

```
 :hasAge  rdf:type  owl:FunctionalProperty .
```

__曼彻斯特语法__

```
 DataProperty: hasAge
   Characteristics: Functional
```

__OWL/XML 语法__

```
<FunctionalDataProperty>
  <DataProperty IRI="hasAge"/>
</FunctionalDataProperty>
```

可以通过对数据属性的限制来定义新类。以下示例将青少年（teenager）类定义为年龄在 13 到 19 岁之间的所有个体。

__函数式语法__

```
 SubClassOf(
   :Teenager
   DataSomeValuesFrom( :hasAge
     DatatypeRestriction( xsd:integer
       xsd:minExclusive "12"^^xsd:integer
       xsd:maxInclusive "19"^^xsd:integer
     )
   )
 )
```

__RDF/XML 语法__

```
<owl:Class rdf:about="Teenager">
  <rdfs:subClassOf>
    <owl:Restriction>
      <owl:onProperty rdf:resource="hasAge"/>
      <owl:someValuesFrom>
        <rdfs:Datatype>
          <owl:onDatatype rdf:resource="http://www.w3.org/2001/XMLSchema#integer"/>
          <owl:withRestrictions rdf:parseType="Collection">
            <rdf:Description>
              <xsd:minExclusive rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">12</xsd:minExclusive>
            </rdf:Description>
            <rdf:Description>
              <xsd:maxInclusive rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">19</xsd:maxInclusive>
            </rdf:Description>
          </owl:withRestrictions>
        </rdfs:Datatype>
      </owl:someValuesFrom>
    </owl:Restriction>
  </rdfs:subClassOf>
</owl:Class>
```

__Turtle 语法__

```
:Teenager  rdfs:subClassOf
       [ rdf:type             owl:Restriction ;
         owl:onProperty       :hasAge ;
         owl:someValuesFrom   
          [ rdf:type             rdfs:Datatype ;
            owl:onDatatype       xsd:integer ;
            owl:withRestrictions (  [ xsd:minExclusive     "12"^^xsd:integer ]
                                    [ xsd:maxInclusive     "19"^^xsd:integer ]
            )
          ]
       ] .
```

__曼彻斯特语法__

```
Class: Teenager
  SubClassOf: hasAge some integer[< 12 , >= 19]
```

__OWL/XML 语法__

```
<SubClassOf>
  <Class IRI="Teenager"/>
  <DataSomeValuesFrom>
    <DataProperty IRI="hasAge"/>
    <DatatypeRestriction>
      <Datatype IRI="http://www.w3.org/2001/XMLSchema#integer"/>
      <FacetRestriction facet="http://www.w3.org/2001/XMLSchema#minExclusive">
        <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">12</Literal>
      </FacetRestriction>
      <FacetRestriction facet="http://www.w3.org/2001/XMLSchema#maxInclusive">
        <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#integer">19</Literal>
      </FacetRestriction>
    </DatatypeRestriction>
  </DataSomeValuesFrom>
</SubClassOf>
```
## 8 文档信息与注释

下面我们描述 OWL 2 中的一些特性，它们实际上并不参与本体中指定的"逻辑"知识，而是用来提供关于本体本身、公理乃至单个实体的附加信息。

### 8.1 为公理和实体添加注释

在许多情况下，我们想为本体的某些部分附加信息，这些信息实际上并不描述领域本身，而是谈论对领域的描述。OWL 为此提供了注释。OWL 注释简单地将属性–值对与本体的一部分或整个本体本身相关联。甚至注释本身也可以被注释。注释信息并不是本体逻辑意义的真正组成部分。

例如，我们可以为本体中的一个类添加信息，给出其含义的自然语言描述。

__函数式语法__

```
 AnnotationAssertion( rdfs:comment :Person "Represents the set of all people." )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Person">
   <rdfs:comment>Represents the set of all people.</rdfs:comment>
 </owl:Class>
```

__Turtle 语法__

```
 :Person  rdfs:comment  "Represents the set of all people."^^xsd:string .
```

__曼彻斯特语法__

```
 Class: Person
   Annotations: rdfs:comment "Represents the set of all people."
```

__OWL/XML 语法__

```
 <AnnotationAssertion>
   <AnnotationProperty IRI="&rdfs;comment"/>
   <IRI>Person</IRI>                       
   <Literal>Represents the set of all people.</Literal>
 </AnnotationAssertion>
```

以下是一个带注释的公理示例。

__函数式语法__

```
 SubClassOf( 
   Annotation( rdfs:comment "States that every man is a person." )
   :Man 
   :Person 
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Man">
   <rdfs:subClassOf rdf:resource="Person"/>
 </owl:Class>
 <owl:Axiom>
   <owl:annotatedSource rdf:resource="Man"/>
   <owl:annotatedProperty rdf:resource="&rdfs;subClassOf"/>
   <owl:annotatedTarget rdf:resource="Person"/>
   <rdfs:comment>States that every man is a person.</rdfs:comment>
 </owl:Axiom>
```

__Turtle 语法__

```
 :Man rdfs:subClassOf :Person .
 []  rdf:type       owl:Axiom ;
     owl:annotatedSource    :Man ;
     owl:annotatedProperty  rdfs:subClassOf ;
     owl:annotatedTarget    :Person ;
     rdfs:comment     "States that every man is a person."^^xsd:string .
```

__曼彻斯特语法__

```
 Class: Man
   SubClassOf: Annotations: rdfs:comment "States that every man is a person." Person
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Annotation>
       <AnnotationProperty IRI="&rdfs;comment"/>
       <Literal datatypeIRI="http://www.w3.org/2001/XMLSchema#string">"States that every man is a person."</Literal>
   </Annotation>
   <Class IRI="Man"/>
   <Class IRI="Person"/>
 </SubClassOf>
```

此类注释常被工具用来提供要在帮助界面中显示的自然语言文本。

### 8.2 本体管理

在 OWL 中，关于某个主题的一般信息几乎总是汇集到一个本体中，然后被各种应用使用。我们也可以为 OWL 本体提供一个名称，通常就是本体文档在 Web 上的位置。关于某个主题的特定信息如果被不同的应用使用，也可以放在一个本体中。

__函数式语法__

```
 Ontology(<http://example.com/owl/families>
   ...
 )
```

__RDF/XML 语法__

```
 <rdf:RDF ...>
   <owl:Ontology rdf:about="http://example.com/owl/families"/>
   ...
 </rdf:RDF>
```

__Turtle 语法__

```
 <http://example.com/owl/families> rdf:type owl:Ontology .
```

__曼彻斯特语法__

```
 Ontology: <http://example.com/owl/families>
```

__OWL/XML 语法__

```
 <Ontology ...
   ontologyIRI="http://example.com/owl/families">
   ...
 </Ontology>
```

我们将 OWL 本体放入 OWL 文档中，文档再被放到本地文件系统或万维网上。除了包含 OWL 本体外，OWL 文档还包含关于如何将本体中通常使用的短名称（如 Person）转换为 IRI 的信息，
方式是提供前缀的展开。IRI 即前缀展开与引用的拼接。

在我们的示例中，到目前为止已经使用了若干前缀，包括 xsd 和空前缀。前一种前缀用于 XML Schema 数据类型的紧凑名称，其 IRI 由 XML Schema 推荐标准固定。因此我们必须使用 xsd 的标准展开，即 http://www.w3.org/2001/XMLSchema#。我们为其他前缀选择的展开将影响本体中类、属性和个体的名称，以及本体本身的名称。如果我们要把本体放到 Web 上，应当选择位于我们控制的 Web 某个部分中的展开，以免在无意中使用他人的名称。（这里我们使用一个虚构的、无人控制的位置。）两种基于 XML 的语法需要为内置名称提供命名空间，还可以对命名空间使用 XML 实体引用。一般而言，应当注意可用的缩写机制及其具体语法在 OWL 的每种序列化中都不同，即使在使用相似关键字的情况下也是如此。

__函数式语法__

```
 Prefix(:=<http://example.com/owl/families/>)
 Prefix(otherOnt:=<http://example.org/otherOntologies/families/>)
 Prefix(xsd:=<http://www.w3.org/2001/XMLSchema#>)
 Prefix(owl:=<http://www.w3.org/2002/07/owl#>)
 
 Ontology(<http://example.com/owl/families>
    ...
 )
```

__RDF/XML 语法__

```
 <!DOCTYPE rdf:RDF [
     <!ENTITY owl "http://www.w3.org/2002/07/owl#" >
     <!ENTITY xsd "http://www.w3.org/2001/XMLSchema#" >
     <!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#" >
     <!ENTITY otherOnt "http://example.org/otherOntologies/families/" >
 ]>
 
 <rdf:RDF xml:base="http://example.com/owl/families/"
     xmlns="http://example.com/owl/families/"
     xmlns:otherOnt="http://example.org/otherOntologies/families/"
     xmlns:owl="http://www.w3.org/2002/07/owl#"
     xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
     xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
     xmlns:xml="http://www.w3.org/2001/XMLSchema#">
 
     <owl:Ontology rdf:about="http://example.com/owl/families"/>
 ...
```

__Turtle 语法__

```
 @prefix : <http://example.com/owl/families/> .
 @prefix otherOnt: <http://example.org/otherOntologies/families/> .
 @prefix owl: <http://www.w3.org/2002/07/owl#> .
 @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
 @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
 @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
```

__曼彻斯特语法__

```
 Prefix: : <http://example.com/owl/families/>
 Prefix: xsd: <http://www.w3.org/2001/XMLSchema#>
 Prefix: owl: <http://www.w3.org/2002/07/owl#>
 Prefix: otherOnt: <http://example.org/otherOntologies/families/>
```

__OWL/XML 语法__

```
 <!DOCTYPE Ontology [
    <!ENTITY xsd "http://www.w3.org/2001/XMLSchema#" >
 ]>
 <Ontology
   xml:base="http://example.com/owl/families/"
   ontologyIRI="http://example.com/owl/families"
   xmlns="http://www.w3.org/2002/07/owl#">
   <Prefix name="owl" IRI="http://www.w3.org/2002/07/owl#"/>
 
  ...
 </Ontology>
```

在 OWL 中，将存储在一个本体中的一般信息在其他本体中重用也很常见。OWL 不要求复制这些信息，而是允许使用导入语句将整个本体的内容导入到其他本体中，如下所示：

__函数式语法__

```
 Import( <http://example.org/otherOntologies/families.owl> )
```

__RDF/XML 语法__

```
 <owl:Ontology rdf:about="http://example.com/owl/families">
   <owl:imports rdf:resource="http://example.org/otherOntologies/families.owl" />
 </owl:Ontology>
```

__Turtle 语法__

```
 <http://example.com/owl/families> owl:imports <http://example.org/otherOntologies/families.owl> .
```

__曼彻斯特语法__

```
 Import: <http://example.org/otherOntologies/families.owl>
```

__OWL/XML 语法__

```
 <Prefix name="otherOnt" IRI="http://example.org/otherOntologies/families/"/>
 <Import>http://example.org/otherOntologies/families.owl</Import>
```

由于语义网和本体构建是分布式的，不同的本体对同一概念、属性或个体使用不同名称的情况很常见。如我们所见，OWL 中的若干构造可以用来声明不同名称指代同一个类、属性或个体，因此，例如我们可以——无需繁琐地重命名实体——将我们本体中使用的名称与导入本体中使用的名称绑定如下：

__函数式语法__

```
 SameIndividual( :John otherOnt:JohnBrown )
 SameIndividual( :Mary otherOnt:MaryBrown )
 EquivalentClasses( :Adult otherOnt:Grownup )
 EquivalentObjectProperties( :hasChild otherOnt:child )
 EquivalentDataProperties( :hasAge otherOnt:age )
```

__RDF/XML 语法__

```
 <rdf:Description rdf:about="John">
   <owl:sameAs rdf:resource="&otherOnt;JohnBrown"/>
 </rdf:Description>

 <rdf:Description rdf:about="Mary">
   <owl:sameAs rdf:resource="&otherOnt;MaryBrown"/>
 </rdf:Description>

 <owl:Class rdf:about="Adult">
   <owl:equivalentClass rdf:resource="&otherOnt;Grownup"/>
 </owl:Class>

 <owl:ObjectProperty rdf:about="hasChild">
   <owl:equivalentProperty rdf:resource="&otherOnt;child"/>
 </owl:ObjectProperty>

 <owl:DatatypeProperty rdf:about="hasAge">
   <owl:equivalentProperty rdf:resource="&otherOnt;age"/>
 </owl:DatatypeProperty>
```

__Turtle 语法__

```
 :Mary      owl:sameAs              otherOnt:MaryBrown .
 :John      owl:sameAs              otherOnt:JohnBrown .
 :Adult     owl:equivalentClass     otherOnt:Grownup .
 :hasChild  owl:equivalentProperty  otherOnt:child .
 :hasAge    owl:equivalentProperty  otherOnt:age .
```

__曼彻斯特语法__

```
 SameIndividual: John, otherOnt:JohnBrown 
 SameIndividual: Mary, otherOnt:MaryBrown
 EquivalentClasses: Adult, otherOnt:Grownup
 EquivalentProperties: hasChild, otherOnt:child
 EquivalentProperties: hasAge,   otherOnt:age
```

__OWL/XML 语法__

```
 <SameIndividual>
   <NamedIndividual IRI="John"/>
   <NamedIndividual abbreviatedIRI="otherOnt:JohnBrown"/>
 </SameIndividual>

 <SameIndividual>
   <NamedIndividual IRI="Mary"/>
   <NamedIndividual abbreviatedIRI="otherOnt:MaryBrown"/>
 </SameIndividual>

 <EquivalentClasses>
   <Class IRI="Adult"/>
   <Class abbreviatedIRI="otherOnt:Grownup"/>
 </EquivalentClasses>

 <EquivalentObjectProperties>
   <ObjectProperty IRI="hasChild"/>
   <ObjectProperty abbreviatedIRI="otherOnt:child"/>
 </EquivalentObjectProperties>

 <EquivalentDataProperties>
   <DataProperty IRI="hasAge"/>
   <DataProperty abbreviatedIRI="otherOnt:age"/>
 </EquivalentDataProperties>
```

### 8.3 实体声明

为帮助管理本体，OWL 引入了声明（declaration）的概念。基本思想是每个类、属性或个体都应当在一个本体中被声明，然后就可以在该本体及导入该本体的本体中使用。

在曼彻斯特语法中，声明是隐式的。提供关于类、属性或个体信息的构造会在需要时隐式声明该类、属性或个体。其他语法有显式声明。

__函数式语法__

```
 Declaration( NamedIndividual( :John ) )
 Declaration( Class( :Person ) )
 Declaration( ObjectProperty( :hasWife ) )
 Declaration( DataProperty( :hasAge ) )
```

__RDF/XML 语法__

```
 <owl:NamedIndividual rdf:about="John"/>
 <owl:Class rdf:about="Person"/>
 <owl:ObjectProperty rdf:about="hasWife"/>
 <owl:DatatypeProperty rdf:about="hasAge"/>
```

__Turtle 语法__

```
 :John    rdf:type owl:NamedIndividual .
 :Person  rdf:type owl:Class .
 :hasWife rdf:type owl:ObjectProperty .
 :hasAge  rdf:type owl:DatatypeProperty .
```

__曼彻斯特语法__

```
 Individual: John
 Class: Person
 ObjectProperty: hasWife
 DataProperty: hasAge
```

__OWL/XML 语法__

```
 <Declaration>
     <NamedIndividual IRI="John"/>
 </Declaration>
 <Declaration>
     <Class IRI="Person"/>
 </Declaration>
 <Declaration>
     <ObjectProperty IRI="hasWife"/>
 </Declaration>
 <Declaration>
     <DataProperty IRI="hasAge"/>
 </Declaration>
```

然而，一个 IRI 可以同时指代不同的实体类型（例如既是个体又是类）。这种称为"双关命名"（punning）的可能性是为了允许一定程度上的元建模而引入的；我们在第 9 节给出一个例子。尽管如此，OWL 2 在名称的使用和重用上仍要求一定的纪律。为了获得更具可读性的语法以及出于其他技术原因，OWL 2 DL 要求一个名称不能用于多于一种属性类型（对象、数据或注释属性），且一个 IRI 也不能同时指代类和数据类型。此外，"内置"名称（如 RDF、RDFS 以及 OWL 各种语法所使用的名称）在 OWL 中不能随意使用。

## 9 OWL 2 DL 与 OWL 2 Full

OWL 2 有两种为本体赋予意义的备选方式，分别称为直接语义 [OWL 2 Direct Semantics] 和基于 RDF 的语义 [OWL 2 RDF-Based Semantics]。直接语义可应用于属于 OWL 2 的 OWL 2 DL 子集的本体，该子集在 OWL 2 函数式语法文档 [OWL 2 Specification] 中定义。不属于 OWL 2 DL 的本体通常被称为属于 _OWL 2 Full_，只能在基于 RDF 的语义下解释。非正式地，_OWL 2 DL_ 一词常用来指用直接语义解释的 OWL 2 本体，但也可以在基于 RDF 的语义下解释 OWL 2 DL 本体。

直接语义 [OWL 2 Direct Semantics] 以描述逻辑 [Description Logics] 的风格为 OWL 2 提供语义。基于 RDF 的语义 [OWL 2 RDF-Based Semantics] 是 RDFS 语义 [RDF Semantics] 的扩展，基于将 OWL 2 本体视为 RDF 图的视角。

在思考本体时，这两种语义之间的差别通常相当细微。事实上，给定一个 OWL 2 DL 本体，使用直接语义得出的许多推理在基于 RDF 的语义下仍然是有效推理——参见基于 RDF 的语义文档 [OWL 2 RDF-Based Semantics] 第 7.2 节的对应定理。两个主要区别是：在直接语义下注释没有形式含义；在基于 RDF 的语义下，存在一些由宇宙的 RDF 视图产生的额外推理。

在概念上，我们可以通过两种方式理解 OWL 2 DL（直接语义下）与 OWL 2 Full（基于 RDF 的语义下）之间的区别：

- 可以把 OWL 2 DL 视为 OWL 2 Full 的一个语法受限版本，其中的限制旨在让实现者的工作更轻松。事实上，由于 OWL 2 Full（在基于 RDF 的语义下）是不可判定的，OWL 2 DL（在直接语义下）使得编写一个原则上能够返回所有"是或否"答案（受资源约束）的推理器成为可能。作为其设计的结果，有若干产品质量级的推理器在直接语义下覆盖整个 OWL 2 DL 语言。而在基于 RDF 的语义下没有此类 OWL 2 Full 推理器。

- 可以把 OWL 2 Full 视为 RDFS 最直接的扩展。因此，OWL 2 Full 的基于 RDF 的语义遵循 RDFS 的语义和一般语法哲学（即一切都是三元组，且语言是完全自反的）。

当然，两种语义是协同设计的，因而相互影响。例如，OWL 2 的一个设计目标是让 OWL 2 DL 在语法上更接近 OWL 2 Full（即允许更多的 RDF 图/OWL 2 Full 本体成为合法的 OWL 2 DL 本体）。这导致了所谓_双关命名_（punning）被纳入 OWL 2，例如将同一 IRI 同时用作类名和个体名。这种用法的一个示例如下，它声明约翰是父亲，且父亲是一种社会角色。

__函数式语法__

```
ClassAssertion( :Father :John ) 
ClassAssertion( :SocialRole :Father )
```

__RDF/XML 语法__

```
<Father rdf:about="John"/>
<SocialRole rdf:about="Father"/>
```

__Turtle 语法__

```
:John rdf:type :Father .
:Father rdf:type :SocialRole .
```

__曼彻斯特语法__

```
Individual: John   
  Types: Father
Individual: Father 
  Types: SocialRole
```

__OWL/XML 语法__

```
<ClassAssertion>
    <Class IRI="Father"/>
    <NamedIndividual IRI="John"/>
</ClassAssertion>
<ClassAssertion>
    <Class IRI="SocialRole"/>
    <NamedIndividual IRI="Father"/>
</ClassAssertion>
```

注意在第一条陈述中，Father 被用作类，而在第二条中它被用作个体。在这个意义上，SocialRole 充当了类 Father 的元类。

在 OWL 1 中，包含这两条陈述的文档是 OWL 1 Full 文档，但不是 OWL 1 DL 文档。然而在 OWL 2 DL 中，这是允许的。不过必须指出，OWL 2 DL 的直接语义通过将类 Father 和个体 Father 理解为同一 IRI 上的两个不同视图来容纳这一点，即它们在语义上被解释为仿佛是不同的。特别地，如果两个个体相等，则它们所指代的类在基于 RDF 的语义下等价，而在直接语义下类之间没有这种关系。这可能是两种语义在实践中最相关的一个区别。

## 10 OWL 2 档案

除 OWL 2 DL 和 OWL 2 Full 之外，OWL 2 还规定了三个档案（profile）。OWL 2 总体上是一种表达能力非常强的语言（无论在计算上还是对用户而言），因此可能难以很好地实现和使用。这些附加档案被设计为 OWL 2 的易于掌握的子集，足以满足多种应用。与 OWL 2 DL 一样，计算方面的考虑是这些档案的主要要求（在现有技术条件下，它们都更容易实现且具有稳健的可扩展性），但 OWL 2 有许多具有良好计算性质的子集。所选定的 OWL 2 档案被认定为已经拥有可观的用户社区，尽管还有若干其他子集未被纳入，而且应当预期还会出现更多。档案文档 [OWL 2 Profiles] 为规定更多档案提供了清晰的模板。

为了保证可扩展的推理，现有档案在表达能力方面共享一些限制。一般而言，它们不允许否定和析取，因为这些构造使推理复杂化且事实证明在建模中很少需要。例如，在任何档案中都无法指定每个人不是男性就是女性。
各档案的具体建模限制将在各档案的小节中处理。

我们讨论每个档案及其设计原理，并为用户选择使用哪个档案提供一些指导。请注意，这一讨论并不全面，也不可能全面。任何决策的一部分必须基于可用的工具以及它们与你的系统或工作流的其余部分的契合程度。关于档案更深入的讨论和比较可见于文献 [OWL 2 Profiles Introduction]。

大体上，不同档案可以在语法上区分，且某些档案包含其他档案。例如，OWL 2 DL 可以被视为 OWL 2 Full 的一个语法片段，OWL 2 QL 是 OWL 2 DL（因而也是 OWL 2 Full）的语法片段。下面这些档案彼此都不是另一个的子集。理想情况下，可以在子档案上使用符合超档案的推理器（或其他工具）而推导结果不变。特别地，每个符合 OWL 2 DL 的推理器同时也是 OWL 2 EL、OWL 2 RL 和 OWL 2 QL 的符合推理器（但性能可能不同，因为 OWL 2 DL 推理器是针对更一般的情形调优的）。OWL 2 的两种语义（见第 9 节）都可用于任何档案，但最常见的做法是对 OWL 2 EL 和 OWL 2 QL 使用直接语义，对 OWL 2 RL 使用基于 RDF 的语义。

### 10.1 OWL 2 EL

使用 OWL 2 EL 与使用 OWL 2 DL 相当类似：可以在 subClassOf 语句的两边使用类表达式，甚至可以推断此类关系。对于许多大型的、面向类表达式的本体，只需稍作简化就可以得到一个 OWL 2 EL 本体，并保留原本体的大部分含义。

OWL 2 EL 的设计考虑的是大型生物健康本体，如 SNOMED-CT、NCI 叙词表和 Galen。此类本体的共同特征包括：复杂的结构描述（例如，根据身体部位包含什么和被包含于什么来定义某些身体部位，或沿部分-子部分关系传播疾病）、数量庞大的类、大量使用分类来管理术语集，以及将所得术语集应用于海量数据。因此，OWL 2 EL 具有相对表达能力强的类表达式语言，且对其在公理中的使用没有任何限制。它还具有相当有表达力的属性表达式，包括属性链但不包括逆属性。

当然，OWL 2 EL 的合理使用并不限于生物健康领域：与其他档案一样，OWL 2 EL 是领域无关的。然而，当你的领域和应用需要识别结构复杂的对象时，OWL 2 EL 大放异彩。此类领域包括系统配置、产品清单以及许多科学领域。

除否定和析取外，OWL 2 EL 还不允许对属性的全称量化。因此诸如"富人的所有子女都是富人"这样的命题无法表达。此外，由于各种角色逆都不可用，没有办法指定比如 parentOf 和 childOf 互为逆。

缩写 EL 反映了该档案以所谓 EL 族描述逻辑 [EL++] 为基础；这类语言主要提供变量的存在量化。

以下是使用 OWL 2 EL 中一些典型建模特性的示例。

__函数式语法__

```
 SubClassOf(
   :Father 
   ObjectIntersectionOf( :Man :Parent )
 )
 
 EquivalentClasses(
   :Parent 
   ObjectSomeValuesFrom(
     :hasChild 
     :Person
   )
 )
 
 EquivalentClasses( 
   :NarcisticPerson 
   ObjectHasSelf( :loves ) 
 )
 
 DisjointClasses( 
   :Mother 
   :Father 
   :YoungChild 
 )
 
 SubObjectPropertyOf( 
   ObjectPropertyChain( :hasFather :hasBrother ) 
   :hasUncle 
 )
 
 NegativeObjectPropertyAssertion( 
   :hasDaughter 
   :Bill 
   :Susan 
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="Father">
   <rdfs:subClassOf>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Man"/>
         <owl:Class rdf:about="Parent"/>
       </owl:intersectionOf>
     </owl:Class>
   </rdfs:subClassOf>
 </owl:Class>
 
 <owl:Class rdf:about="Parent">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:about="hasChild"/>
       <owl:someValuesFrom rdf:resource="Person"/>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
 
 <owl:Class rdf:about="NarcisticPerson">
   <owl:equivalentClass>
     <owl:Restriction>
       <owl:onProperty rdf:resource="loves"/>
       <owl:hasSelf rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">
         true
       </owl:hasSelf>
     </owl:Restriction>
   </owl:equivalentClass>
 </owl:Class>
 
 <owl:AllDisjointClasses>
   <owl:members rdf:parseType="Collection">
     <owl:Class rdf:about="Mother"/>
     <owl:Class rdf:about="Father"/>
     <owl:Class rdf:about="YoungChild"/>
   </owl:members>
 </owl:AllDisjointClasses>

 <rdf:Description rdf:about="hasUncle">
   <owl:propertyChainAxiom rdf:parseType="Collection">
     <owl:ObjectProperty rdf:about="hasFather"/>
     <owl:ObjectProperty rdf:about="hasBrother"/>
   </owl:propertyChainAxiom>
 </rdf:Description>
 
 <owl:NegativePropertyAssertion>
   <owl:sourceIndividual rdf:resource="Bill"/>
   <owl:assertionProperty rdf:resource="hasDaughter"/>
   <owl:targetIndividual rdf:resource="Susan"/>
 </owl:NegativePropertyAssertion>
```

__Turtle 语法__

```
 :Father  rdfs:subClassOf  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Man  :Parent )
 ] .
 
 :Parent  owl:equivalentClass  [
   rdf:type            owl:Restriction ;
   owl:onProperty      :hasChild ;
   owl:someValuesFrom  :Person
 ] .
 
 :NarcisticPerson  owl:equivalentClass  [
   rdf:type        owl:Restriction ;
   owl:onProperty  :loves ;
   owl:hasSelf     true
 ] .
 
 [] rdf:type     owl:AllDisjointClasses ;
    owl:members  ( :Mother  :Father :YoungChild ) .
 
 :hasUncle  owl:propertyChainAxiom  ( :hasFather  :hasBrother ) .
 
 []  rdf:type               owl:NegativePropertyAssertion ;
     owl:sourceIndividual   :Bill ;
     owl:assertionProperty  :hasDaughter ;
     owl:targetIndividual   :Susan .
```

__曼彻斯特语法__

```
 Class: Father
   SubClassOf: Man and Parent
 
 Class: Parent
   EquivalentTo: hasChild some Person
 
 Class: NarcisticPerson
   EquivalentTo: loves Self
 
 DisjointClasses: Mother, Father, YoungChild
 
 ObjectProperty: hasUncle
   SubPropertyChain: hasFather o hasBrother
 
 Individual: Bill
   Facts: not hasDaughter Susan
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Class IRI="Father"/>
   <ObjectIntersectionOf>
     <Class IRI="Man"/>
     <Class IRI="Parent"/>
   </ObjectIntersectionOf>
 </SubClassOf>
 
 <EquivalentClasses>
   <Class IRI="Parent"/>
   <ObjectSomeValuesFrom>
     <ObjectProperty IRI="hasChild"/>
     <Class IRI="Person"/>
   </ObjectSomeValuesFrom>
 </EquivalentClasses>
 
 <EquivalentClasses>
   <Class IRI="NarcisticPerson"/>
   <ObjectHasSelf>
     <ObjectProperty IRI="loves"/>
   </ObjectHasSelf>
 </EquivalentClasses>
 
 <DisjointClasses>
     <Class IRI="Father"/>
     <Class IRI="Mother"/>
     <Class IRI="YoungChild"/>
 </DisjointClasses>
 
 <SubObjectPropertyOf>
   <ObjectPropertyChain>
     <ObjectProperty IRI="hasFather"/>
     <ObjectProperty IRI="hasBrother"/>
   </ObjectPropertyChain>
   <ObjectProperty IRI="hasUncle"/>
 </SubObjectPropertyOf>
 
 <NegativeObjectPropertyAssertion>
   <ObjectProperty IRI="hasDaughter"/>
   <NamedIndividual IRI="Bill"/>
   <NamedIndividual IRI="Susan"/>
 </NegativeObjectPropertyAssertion>
```

### 10.2 OWL 2 QL

OWL 2 QL 可以用标准关系数据库技术（如 SQL）实现，只需根据类公理扩展查询即可。这意味着它可以与关系数据库管理系统紧密集成，并受益于其稳健的实现和多用户特性。此外，它可以在不"触碰数据"的情况下实现，真正作为一个翻译/预处理层。在表达能力上，它可以表示实体-关系图和 UML 图的关键特性（至少是那些带函数式限制的）。因此，它既适合表示数据库模式，也适合通过查询重写集成这些模式。因而它也可以直接用作高层数据库模式语言，尽管用户可能更偏好基于图示的语法。

OWL 2 QL 还捕获了 RDFS 及其小型扩展中许多常用的特性，如逆属性和子属性层次结构。OWL 2 QL 对类公理的限制是不对称的，即可以用作子类的构造不能用作超类。

除其他构造外，OWL 2 QL 不允许角色到类表达式的存在量化，例如可以声明每个人都有父母，但不能声明每个人都有女性父母。此外不支持属性链公理和相等。

缩写 QL 反映了该档案中的查询回答可以通过将查询重写为标准关系查询语言来实现 [DL-Lite]。

以下是使用 OWL 2 QL 中一些典型建模特性的示例。第一条公理声明每个无子女的人是这样一种人：不存在任何以该人为父母的人。

__函数式语法__

```
 SubClassOf( 
   :ChildlessPerson 
   ObjectIntersectionOf(
     :Person 
     ObjectComplementOf(
       ObjectSomeValuesFrom(
         ObjectInverseOf( :hasParent )
         owl:Thing
       )
     )
   )
 ) 
 
 DisjointClasses( 
   :Mother 
   :Father
   :YoungChild 
 )
 
 DisjointObjectProperties( 
   :hasSon 
   :hasDaughter 
 )
 
 SubObjectPropertyOf( 
   :hasFather 
   :hasParent
 )
```

__RDF/XML 语法__

```
 <owl:Class rdf:about="ChildlessPerson">
   <rdfs:subClassOf>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Person"/>
         <owl:Class>
           <owl:complementOf>
             <owl:Restriction>
               <owl:onProperty>
                 <owl:ObjectProperty>
                   <owl:inverseOf rdf:resource="hasParent"/>
                 </owl:ObjectProperty>
               </owl:onProperty>
               <owl:someValuesFrom rdf:resource="Person"/>
             </owl:Restriction>
           </owl:complementOf>
         </owl:Class>
       </owl:intersectionOf>
     </owl:Class>
   </rdfs:subClassOf>
 </owl:Class>
 
 <owl:AllDisjointClasses>
   <owl:members rdf:parseType="Collection">
     <owl:Class rdf:about="Mother"/>
     <owl:Class rdf:about="Father"/>
     <owl:Class rdf:about="YoungChild"/>
   </owl:members>
 </owl:AllDisjointClasses>
 
 <owl:ObjectProperty rdf:about="hasSon">
   <owl:propertyDisjointWith rdf:resource="hasDaughter"/>
 </owl:ObjectProperty>
 
 <owl:ObjectProperty rdf:about="hasFather">
   <rdfs:subPropertyOf rdf:resource="hasParent"/>
 </owl:ObjectProperty>
```

__Turtle 语法__

```
 :ChildlessPerson  owl:subClassOf  [
   rdf:type            owl:Class ;
   owl:intersectionOf  ( :Person 
                         [ owl:complementOf  [
                             rdf:type            owl:Restriction ;
                             owl:onProperty      [ owl:inverseOf  :hasParent ] ;
                             owl:someValuesFrom  owl:Thing
                           ]
                         ]
                       )
 ] .
 
 []  rdf:type    owl:AllDisjointClasses ;
     owl:members ( :Mother  :Father  :YoungChild ) .
 
 :hasSon  owl:propertyDisjointWith  :hasDaughter.
 
 :hasFather  rdfs:subPropertyOf  :hasParent.
```

__曼彻斯特语法__

```
 Class: ChildlessPerson
   SubClassOf: Person and not (inverse hasParent some owl:Thing)
 
 DisjointClasses: Mother, Father, YoungChild
 
 DisjointProperties: hasSon, hasDaughter
 
 ObjectProperty: hasFather
   SubPropertyOf: hasParent
```

__OWL/XML 语法__

```
 <SubClassOf>
   <Class IRI="ChildlessPerson"/>
   <ObjectIntersectionOf>
     <Class IRI="Person"/>
     <ObjectComplementOf>
       <ObjectSomeValuesFrom>
         <ObjectInverseOf>
           <ObjectProperty IRI="hasParent"/>
         </ObjectInverseOf>
         <Class abbreviatedIRI="owl:Thing"/>
       </ObjectSomeValuesFrom>
     </ObjectComplementOf>
   </ObjectIntersectionOf>
 </SubClassOf>
 
 <DisjointClasses>
     <Class IRI="Father"/>
     <Class IRI="Mother"/>
     <Class IRI="YoungChild"/>
 </DisjointClasses>
 
 <DisjointObjectProperties>
   <ObjectProperty IRI="hasSon"/>
   <ObjectProperty IRI="hasDaughter"/>
 </DisjointObjectProperties>
 
 <SubObjectPropertyOf>
   <ObjectProperty IRI="hasFather"/>
   <ObjectProperty IRI="hasParent"/>
 </SubObjectPropertyOf>
```

### 10.3 OWL 2 RL

OWL 2 RL 档案面向需要在不过多牺牲表达能力的前提下获得可扩展推理的应用。它旨在同时服务两类应用：可以用效率换取语言全部表达能力的 OWL 2 应用，以及需要 OWL 2 额外表达能力的 RDF(S) 应用。这是通过定义 OWL 2 的一个语法子集来实现的，该子集适合用基于规则的技术实现，并以一阶蕴涵的形式给出 OWL 2 语义的一个部分公理化，作为此类实现的基础。

在基于 RDF 的语义下，OWL 2 RL 的合适的基于规则的实现可以用于任意 RDF 图。因此，OWL 2 RL 是丰富 RDF 数据的理想选择，尤其是当数据必须由附加规则加工时。然而，从建模角度看，这使我们进一步远离对类表达式的使用：OWL 2 RL 确保我们不能（轻易地）在超类表达式中谈论未知的个体（这一限制源于规则的本质）。与 OWL 2 QL 相比，当你已经把数据加工成 RDF 并将其作为 RDF 处理时，OWL 2 RL 工作得更好。

除其他构造外，OWL 2 RL 不允许一个个体的存在强制另一个个体存在的陈述：例如，"每个人都有父母"这一陈述在 OWL RL 中不可表达。

OWL 2 RL 对类公理的限制是不对称的，即可以用作子类的构造不能用作超类。

缩写 RL 反映了该档案中的推理可以用标准规则语言实现 [DLP]。

以下是使用 OWL 2 RL 中一些典型建模特性的示例。第一条——有点造作的——公理声明：对于 Mary、Bill 和 Meg 中每一个女性而言，以下成立：她是最多有一个子女的父母，且她的所有子女（如果有的话）都是女性。

__函数式语法__

```
 SubClassOf(
   ObjectIntersectionOf(
     ObjectOneOf( :Mary :Bill :Meg )
     :Female
   )
   ObjectIntersectionOf(
     :Parent
     ObjectMaxCardinality( 1 :hasChild )
     ObjectAllValuesFrom( :hasChild :Female )
   )
 )
 
 DisjointClasses( 
   :Mother 
   :Father 
   :YoungChild 
 )
 
 SubObjectPropertyOf( 
   ObjectPropertyChain( :hasFather :hasBrother ) 
   :hasUncle 
 )
```

__RDF/XML 语法__

```
 <owl:Class>
   <owl:intersectionOf rdf:parseType="Collection">
     <owl:Class>
       <owl:oneOf rdf:parseType="Collection">
         <rdf:Description rdf:about="Mary"/>
         <rdf:Description rdf:about="Bill"/>
         <rdf:Description rdf:about="Meg"/>
       </owl:oneOf>
     </owl:Class>
     <owl:Class rdf:about="Female"/>
   </owl:intersectionOf>
   <rdfs:subClassOf>
     <owl:Class>
       <owl:intersectionOf rdf:parseType="Collection">
         <owl:Class rdf:about="Parent"/>
         <owl:Restriction>
           <owl:maxCardinality rdf:datatype="http://www.w3.org/2001/XMLSchema#nonNegativeInteger">
             1
           </owl:maxCardinality>
           <owl:onProperty rdf:resource="hasChild"/>
         </owl:Restriction>
         <owl:Restriction>
           <owl:onProperty rdf:resource="hasChild"/>
           <owl:allValuesFrom rdf:resource="Female"/>
         </owl:Restriction>
       </owl:intersectionOf>
     </owl:Class>
   </rdfs:subClassOf>
 </owl:Class>
 
 <owl:AllDisjointClasses>
   <owl:members rdf:parseType="Collection">
     <owl:Class rdf:about="Mother"/>
     <owl:Class rdf:about="Father"/>
     <owl:Class rdf:about="YoungChild"/>
   </owl:members>
 </owl:AllDisjointClasses>

 <rdf:Description rdf:about="hasUncle">
   <owl:propertyChainAxiom rdf:parseType="Collection">
     <owl:ObjectProperty rdf:about="hasFather"/>
     <owl:ObjectProperty rdf:about="hasBrother"/>
   </owl:propertyChainAxiom>
 </rdf:Description>
```

__Turtle 语法__

```
 []  rdf:type            owl:Class ;
     owl:intersectionOf  ( [ rdf:type   owl:Class ;
                             owl:oneOf  ( :Mary  :Bill  :Meg ) ]
                           :Female 
                         ) ;
     rdfs:subClassOf     [
       rdf:type            owl:Class ;
       owl:intersectionOf  ( :Parent  
                             [ rdf:type            owl:Restriction ;
                               owl:maxCardinality  "1"^^xsd:nonNegativeInteger ;
                               owl:onProperty      :hasChild ]
                             [ rdf:type           owl:Restriction ;
                               owl:onProperty     :hasChild ;
                               owl:allValuesFrom  :Female ]
                           )
     ] .

 []  rdf:type     owl:AllDisjointClasses ;
     owl:members  ( :Mother  :Father  :YoungChild ) .
 
 :hasUncle  owl:propertyChainAxiom  ( :hasFather  :hasBrother ) .
```

__曼彻斯特语法__

```
 Class: X
   SubClassOf: Parent and hasChild max 1 and hasChild only Female
 Class: X
   EquivalentTo: {Mary, Bill, Meg} and Female
 
 DisjointClasses: Mother, Father, YoungChild
 
 ObjectProperty: hasUncle
   SubPropertyChain: hasFather o hasBrother
```

__OWL/XML 语法__

```
 <SubClassOf>
   <ObjectIntersectionOf>
     <ObjectOneOf>
       <NamedIndividual IRI="Mary"/>
       <NamedIndividual IRI="Bill"/>
       <NamedIndividual IRI="Meg"/>
     </ObjectOneOf>
     <Class IRI="Female"/>
   </ObjectIntersectionOf>
   <ObjectIntersectionOf>
     <Class IRI="Parent"/>
     <ObjectMaxCardinality cardinality="1">
       <ObjectProperty IRI="hasChild"/>
     </ObjectMaxCardinality>
     <ObjectAllValuesFrom>
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Female"/>
     </ObjectAllValuesFrom>
   </ObjectIntersectionOf>
 </SubClassOf>
 
 <DisjointClasses>
     <Class IRI="Father"/>
     <Class IRI="Mother"/>
     <Class IRI="YoungChild"/>
 </DisjointClasses>
 
 <SubObjectPropertyOf>
   <ObjectPropertyChain>
     <ObjectProperty IRI="hasFather"/>
     <ObjectProperty IRI="hasBrother"/>
   </ObjectPropertyChain>
   <ObjectProperty IRI="hasUncle"/>
 </SubObjectPropertyOf>
```
## 11 OWL 工具

要使用 OWL 本体，工具支持必不可少。基本上，有两类工具分别对应本体生命周期的两个主要阶段：_本体编辑器_用于创建和编辑本体，而_推理器_用于查询本体中的隐含知识，即它们判定某个所讨论的陈述是否是一个本体的逻辑结论。

目前使用最广泛的 OWL 编辑器是 Protégé，一个由斯坦福大学开发的免费开源编辑框架。凭借其开放的插件结构，它可以轻松集成专用本体编辑组件。其他编辑器包括 TopQuadrant 的商业产品 TopBraid Composer 以及开源系统 SWOOP 和 NeOn-Toolkit。

针对 OWL DL 有若干推理器，它们在所支持的推理特性的覆盖面上略有差异。其中一些正在计划实现 OWL 2 一致性，相应的实现正在进行中。测试套件状态文档列出了下面提到的一些推理器在多大程度上符合测试用例。

对于 OWL DL 内的推理，最著名的系统包括曼彻斯特大学的 Fact++、牛津大学计算实验室的 Hermit、Clark & Parsia LLC 的 Pellet 以及 Racer Systems 的 RacerPro。

除了这些旨在支持全部 OWL DL 的通用推理器之外，还有一些为 OWL 的可处理档案量身定制的推理系统。德累斯顿工业大学的 CEL 支持 OWL EL。
罗马第一大学（Sapienza Università di Roma）的 QuOnto 支持 OWL QL。ORACLE 11g 支持 OWL RL。

开源的 OWL API 作为目前最重要的 OWL 周边开发工具扮演着相当重要的角色。

必须提及的是，在本文档创建之时，若干 OWL 工具仍在开发之中，因此当前的概述应被视为这一发展的快照而非最新概况。OWL 工具的详尽列表可在 semanticweb.org 和 ESW-Wiki 上找到。

## 12 接下来读什么

这篇简短的 Primer 只能触及 OWL 的表面。
网上可以通过搜索找到许多关于 OWL 以及如何使用 OWL 工具的更长、更深入的教程。
阅读其中一份文档并使用工具构建一个 OWL 本体，
可能是获得 OWL 实用知识的最佳途径。要进一步了解
OWL 的基础，我们建议先阅读一本教科书 [FOST]，
然后再阅读其中引用的原始论文。
关于 OWL 2 档案的扩展介绍可见于 [OWL 2 Profiles Introduction]，
该文也发布在 Web 上。

这篇简短的 Primer 也不是 OWL 的规范性定义。
OWL 语法的规范性定义以及对每个 OWL 构造含义的说明性
描述可以在 OWL 2 结构规范与函数式语法文档
[OWL 2 Specification] 中找到。

在查找特定语言特性的信息时，《OWL 2 快速参考指南》[OWL 2 Quick Guide] 作为参考十分便利。

对于对更形式化的文档感兴趣的读者，
OWL 2 的形式含义可在 OWL 2 语义文档
[OWL 2 Direct Semantics] [OWL 2 RDF-Based Semantics] 中找到。

OWL 语法与 RDF 三元组之间的映射可在
OWL 2 到 RDF 图的映射文档
[OWL 2 RDF Mapping] 中找到。
## 13 附录：完整示例本体

这里我们给出完整的示例 OWL 本体。本体公理按其使用的顶层表达特性排序。此外，我们遵循常用的排序方式：首先是本体和声明信息，其次是属性的信息，然后是类和数据类型，最后是个体。

__函数式语法__

```
 Prefix(:=<http://example.com/owl/families/>)
 Prefix(otherOnt:=<http://example.org/otherOntologies/families/>)
 Prefix(xsd:=<http://www.w3.org/2001/XMLSchema#>)
 Prefix(owl:=<http://www.w3.org/2002/07/owl#>)
 Ontology(<http://example.com/owl/families>
   Import( <http://example.org/otherOntologies/families.owl> )
 
   Declaration( NamedIndividual( :John ) )
   Declaration( NamedIndividual( :Mary ) )
   Declaration( NamedIndividual( :Jim ) )
   Declaration( NamedIndividual( :James ) )
   Declaration( NamedIndividual( :Jack ) )
   Declaration( NamedIndividual( :Bill ) )
   Declaration( NamedIndividual( :Susan ) )
   Declaration( Class( :Person ) )
   AnnotationAssertion( rdfs:comment :Person "Represents the set of all people." )
   Declaration( Class( :Woman ) )
   Declaration( Class( :Parent ) )
   Declaration( Class( :Father ) )
   Declaration( Class( :Mother ) )
   Declaration( Class( :SocialRole ) )
   Declaration( Class( :Man ) )
   Declaration( Class( :Teenager ) )
   Declaration( Class( :ChildlessPerson ) )
   Declaration( Class( :Human ) )
   Declaration( Class( :Female ) )
   Declaration( Class( :HappyPerson ) )
   Declaration( Class( :JohnsChildren ) )
   Declaration( Class( :NarcisticPerson ) )
   Declaration( Class( :MyBirthdayGuests ) )
   Declaration( Class( :Dead ) )
   Declaration( Class( :Orphan ) )
   Declaration( Class( :Adult ) )
   Declaration( Class( :YoungChild ) )
   Declaration( ObjectProperty( :hasWife ) )
   Declaration( ObjectProperty( :hasChild ) )
   Declaration( ObjectProperty( :hasDaughter ) )
   Declaration( ObjectProperty( :loves ) )
   Declaration( ObjectProperty( :hasSpouse ) )
   Declaration( ObjectProperty( :hasGrandparent ) )
   Declaration( ObjectProperty( :hasParent ) )
   Declaration( ObjectProperty( :hasBrother ) )
   Declaration( ObjectProperty( :hasUncle ) )
   Declaration( ObjectProperty( :hasSon ) )
   Declaration( ObjectProperty( :hasAncestor ) )
   Declaration( ObjectProperty( :hasHusband ) )
   Declaration( DataProperty( :hasAge ) )
   Declaration( DataProperty( :hasSSN ) )
   Declaration( Datatype( :personAge ) )
   Declaration( Datatype( :minorAge ) )
   Declaration( Datatype( :majorAge ) )
   Declaration( Datatype( :toddlerAge ) )
 
   SubObjectPropertyOf( :hasWife :hasSpouse )
   SubObjectPropertyOf(
     ObjectPropertyChain( :hasParent :hasParent )
     :hasGrandparent
   )
   SubObjectPropertyOf(
     ObjectPropertyChain( :hasFather :hasBrother )
     :hasUncle
   )
   SubObjectPropertyOf(
     :hasFather
     :hasParent
   )
 
   EquivalentObjectProperties( :hasChild otherOnt:child )
   InverseObjectProperties( :hasParent :hasChild )
   EquivalentDataProperties( :hasAge otherOnt:age )
   DisjointObjectProperties( :hasSon :hasDaughter )
   ObjectPropertyDomain( :hasWife :Man )
   ObjectPropertyRange( :hasWife :Woman )
   DataPropertyDomain( :hasAge :Person )
   DataPropertyRange( :hasAge xsd:nonNegativeInteger )
 
   SymmetricObjectProperty( :hasSpouse )
   AsymmetricObjectProperty( :hasChild )
   DisjointObjectProperties( :hasParent :hasSpouse )
   ReflexiveObjectProperty( :hasRelative )
   IrreflexiveObjectProperty( :parentOf )
   FunctionalObjectProperty( :hasHusband )
   InverseFunctionalObjectProperty( :hasHusband )
   TransitiveObjectProperty( :hasAncestor )
   FunctionalDataProperty( :hasAge )
 
   SubClassOf( :Woman :Person )
   SubClassOf( :Mother :Woman )
   SubClassOf(
     :Grandfather
     ObjectIntersectionOf( :Man :Parent )
   )
   SubClassOf(
     :Teenager
     DataSomeValuesFrom( :hasAge
       DatatypeRestriction( xsd:integer
         xsd:minExclusive "12"^^xsd:integer
         xsd:maxInclusive "19"^^xsd:integer
       )
     )
   )
   SubClassOf(
     Annotation( rdfs:comment "States that every man is a person." )
     :Man
     :Person
   )
   SubClassOf(
     :Father
     ObjectIntersectionOf( :Man :Parent )
   )
   SubClassOf(
     :ChildlessPerson
     ObjectIntersectionOf(
       :Person
       ObjectComplementOf(
         ObjectSomeValuesFrom(
           ObjectInverseOf( :hasParent )
           owl:Thing
         )
       )
     )
   )
   SubClassOf(
     ObjectIntersectionOf(
       ObjectOneOf( :Mary :Bill :Meg )
       :Female
     )
     ObjectIntersectionOf(
       :Parent
       ObjectMaxCardinality( 1 :hasChild )
       ObjectAllValuesFrom( :hasChild :Female )
     )
   )
 
   EquivalentClasses( :Person :Human )
   EquivalentClasses(
     :Mother
     ObjectIntersectionOf( :Woman :Parent )
   )
   EquivalentClasses(
     :Parent
     ObjectUnionOf( :Mother :Father )
   )
   EquivalentClasses(
     :ChildlessPerson
     ObjectIntersectionOf(
       :Person
       ObjectComplementOf( :Parent )
     )
   )
   EquivalentClasses(
     :Parent 
     ObjectSomeValuesFrom( :hasChild :Person )
   )
   EquivalentClasses(
     :HappyPerson
     ObjectIntersectionOf(
        ObjectAllValuesFrom( :hasChild :HappyPerson )
        ObjectSomeValuesFrom( :hasChild :HappyPerson )
     )
   )
   EquivalentClasses(
     :JohnsChildren
     ObjectHasValue( :hasParent :John )
   )
   EquivalentClasses(
     :NarcisticPerson
     ObjectHasSelf( :loves )
   )
   EquivalentClasses(
     :MyBirthdayGuests
     ObjectOneOf( :Bill :John :Mary)
   )
   EquivalentClasses(
     :Orphan
     ObjectAllValuesFrom(
       ObjectInverseOf( :hasChild )
       :Dead
     )
   )
   EquivalentClasses( :Adult otherOnt:Grownup )
   EquivalentClasses(
     :Parent
     ObjectSomeValuesFrom(
       :hasChild
       :Person
     )
   )
 
   DisjointClasses( :Woman :Man )
   DisjointClasses(
     :Mother
     :Father
     :YoungChild
   )
   HasKey( :Person () ( :hasSSN ) )
 
   DatatypeDefinition(
     :personAge
     DatatypeRestriction( xsd:integer
       xsd:minInclusive "0"^^xsd:integer
       xsd:maxInclusive "150"^^xsd:integer
     )
   )
   DatatypeDefinition(
     :minorAge
     DatatypeRestriction( xsd:integer
       xsd:minInclusive "0"^^xsd:integer
       xsd:maxInclusive "18"^^xsd:integer
     )
   )
   DatatypeDefinition(
     :majorAge
     DataIntersectionOf(
       :personAge
       DataComplementOf( :minorAge )
     )
   )
   DatatypeDefinition(
     :toddlerAge
     DataOneOf( "1"^^xsd:integer "2"^^xsd:integer ) 
   )
 
   ClassAssertion( :Person :Mary )
   ClassAssertion( :Woman :Mary )
   ClassAssertion(
     ObjectIntersectionOf(
       :Person
       ObjectComplementOf( :Parent )
     )
     :Jack
   )
   ClassAssertion(
     ObjectMaxCardinality( 4 :hasChild :Parent )
     :John
   )
   ClassAssertion(
     ObjectMinCardinality( 2 :hasChild :Parent )
     :John
   )
   ClassAssertion(
     ObjectExactCardinality( 3 :hasChild :Parent ) 
     :John
   )
   ClassAssertion(
     ObjectExactCardinality( 5 :hasChild )
     :John
   )
   ClassAssertion( :Father :John )
   ClassAssertion( :SocialRole :Father )
 
   ObjectPropertyAssertion( :hasWife :John :Mary )
   NegativeObjectPropertyAssertion( :hasWife :Bill :Mary )
   NegativeObjectPropertyAssertion(
     :hasDaughter
     :Bill
     :Susan
   )
   DataPropertyAssertion( :hasAge :John "51"^^xsd:integer )
   NegativeDataPropertyAssertion( :hasAge :Jack "53"^^xsd:integer )
 
   SameIndividual( :James :Jim )
   SameIndividual( :John otherOnt:JohnBrown )
   SameIndividual( :Mary otherOnt:MaryBrown )
   DifferentIndividuals( :John :Bill )
 )
```

__RDF/XML 语法__

```
<!DOCTYPE rdf:RDF [
    <!ENTITY owl "http://www.w3.org/2002/07/owl#" >
    <!ENTITY xsd "http://www.w3.org/2001/XMLSchema#" >
    <!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#" >
    <!ENTITY otherOnt "http://example.org/otherOntologies/families/" >
]>
 
 <rdf:RDF xml:base="http://example.com/owl/families/"
   xmlns="http://example.com/owl/families/"
   xmlns:otherOnt="http://example.org/otherOntologies/families/"
   xmlns:owl="http://www.w3.org/2002/07/owl#"
   xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
   xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
   xmlns:xsd="http://www.w3.org/2001/XMLSchema#">
 
   <owl:Ontology rdf:about="http://example.com/owl/families">
     <owl:imports rdf:resource="http://example.org/otherOntologies/families.owl" />
   </owl:Ontology>
 
 
   <owl:ObjectProperty rdf:about="hasWife">
     <rdfs:subPropertyOf rdf:resource="hasSpouse"/>
     <rdfs:domain rdf:resource="Man"/>
     <rdfs:range rdf:resource="Woman"/>
   </owl:ObjectProperty>
 
   <owl:ObjectProperty rdf:about="hasParent">
     <owl:inverseOf rdf:resource="hasChild"/>
     <owl:propertyDisjointWith rdf:resource="hasSpouse"/>
   </owl:ObjectProperty>
 
   <owl:ObjectProperty rdf:about="hasSon">
     <owl:propertyDisjointWith rdf:resource="hasDaughter"/>
   </owl:ObjectProperty>
 
   <owl:ObjectProperty rdf:about="hasFather">
     <rdfs:subPropertyOf rdf:resource="hasParent"/>
   </owl:ObjectProperty>
 
   <owl:SymmetricProperty rdf:about="hasSpouse"/>
   <owl:AsymmetricProperty rdf:about="hasChild"/>
   <owl:ReflexiveProperty rdf:about="hasRelative"/>
   <owl:IrreflexiveProperty rdf:about="parentOf"/>
   <owl:FunctionalProperty rdf:about="hasHusband"/>
   <owl:InverseFunctionalProperty rdf:about="hasHusband"/>
   <owl:TransitiveProperty rdf:about="hasAncestor"/>
 
   <rdf:Description rdf:about="hasGrandparent">
     <owl:propertyChainAxiom rdf:parseType="Collection">
       <owl:ObjectProperty rdf:about="hasParent"/>
       <owl:ObjectProperty rdf:about="hasParent"/>
     </owl:propertyChainAxiom>
   </rdf:Description>
 
   <rdf:Description rdf:about="hasUncle">
     <owl:propertyChainAxiom rdf:parseType="Collection">
       <owl:ObjectProperty rdf:about="hasFather"/>
       <owl:ObjectProperty rdf:about="hasBrother"/>
     </owl:propertyChainAxiom>
   </rdf:Description>

   <owl:ObjectProperty rdf:about="hasChild">
     <owl:equivalentProperty rdf:resource="&otherOnt;child"/>
   </owl:ObjectProperty>
 
   <owl:DatatypeProperty rdf:about="hasAge">
     <rdfs:domain rdf:resource="Person"/>
     <rdfs:range rdf:resource="&xsd;nonNegativeInteger"/>
     <owl:equivalentProperty rdf:resource="&otherOnt;age"/>
   </owl:DatatypeProperty>
   <owl:FunctionalProperty rdf:about="hasAge"/>
 
   <owl:Class rdf:about="Woman">
     <rdfs:subClassOf rdf:resource="Person"/>
   </owl:Class>
 
   <owl:Class rdf:about="Mother">
     <rdfs:subClassOf rdf:resource="Woman"/>
     <owl:equivalentClass>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Woman"/>
           <owl:Class rdf:about="Parent"/>
         </owl:intersectionOf>
       </owl:Class>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="Person">
     <rdfs:comment>Represents the set of all people.</rdfs:comment>
     <owl:equivalentClass rdf:resource="Human"/>
     <owl:hasKey rdf:parseType="Collection">
       <owl:DataProperty rdf:about="hasSSN"/>
     </owl:hasKey>
   </owl:Class>
 
   <owl:Class rdf:about="Parent">
     <owl:equivalentClass>
       <owl:Class>
         <owl:unionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Mother"/>
           <owl:Class rdf:about="Father"/>
         </owl:unionOf>
       </owl:Class>
     </owl:equivalentClass>
     <owl:equivalentClass>
       <owl:Restriction>
         <owl:onProperty rdf:resource="hasChild"/>
         <owl:someValuesFrom rdf:resource="Person"/>
       </owl:Restriction>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="ChildlessPerson">
     <owl:equivalentClass>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Person"/>
           <owl:Class>
             <owl:complementOf rdf:resource="Parent"/>
           </owl:Class>
         </owl:intersectionOf>
       </owl:Class>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="Grandfather">
     <rdfs:subClassOf>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Man"/>
           <owl:Class rdf:about="Parent"/>
         </owl:intersectionOf>
       </owl:Class>
     </rdfs:subClassOf>
   </owl:Class>
 
   <owl:Class rdf:about="HappyPerson">
     <owl:equivalentClass>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Restriction>
             <owl:onProperty rdf:resource="hasChild"/>
             <owl:allValuesFrom rdf:resource="HappyPerson"/>
           </owl:Restriction>
           <owl:Restriction>
             <owl:onProperty rdf:resource="hasChild"/>
             <owl:someValuesFrom rdf:resource="HappyPerson"/>
           </owl:Restriction>
         </owl:intersectionOf>
       </owl:Class>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="JohnsChildren">
     <owl:equivalentClass>
       <owl:Restriction>
         <owl:onProperty rdf:resource="hasParent"/>
         <owl:hasValue rdf:resource="John"/>
       </owl:Restriction>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="NarcisticPerson">
     <owl:equivalentClass>
       <owl:Restriction>
         <owl:onProperty rdf:resource="loves"/>
         <owl:hasSelf rdf:datatype="&xsd;boolean">
           true
         </owl:hasSelf>
       </owl:Restriction>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="MyBirthdayGuests">
     <owl:equivalentClass>
       <owl:Class>
         <owl:oneOf rdf:parseType="Collection">
           <rdf:Description rdf:about="Bill"/>
           <rdf:Description rdf:about="John"/>
           <rdf:Description rdf:about="Mary"/>
         </owl:oneOf>
       </owl:Class>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="Orphan">
     <owl:equivalentClass>
       <owl:Restriction>
         <owl:onProperty>
           <owl:ObjectProperty>
             <owl:inverseOf rdf:resource="hasChild"/>
           </owl:ObjectProperty>
         </owl:onProperty>
         <owl:allValuesFrom rdf:resource="Dead"/>
       </owl:Restriction>
     </owl:equivalentClass>
   </owl:Class>
 
   <owl:Class rdf:about="Teenager">
     <rdfs:subClassOf>
       <owl:Restriction>
         <owl:onProperty rdf:resource="hasAge"/>
         <owl:someValuesFrom>
           <rdfs:Datatype>
             <owl:onDatatype rdf:resource="&xsd;integer"/>
             <owl:withRestrictions rdf:parseType="Collection">
               <rdf:Description>
                 <xsd:minExclusive rdf:datatype="&xsd;integer">12</xsd:minExclusive>
               </rdf:Description>
               <rdf:Description>
                 <xsd:maxInclusive rdf:datatype="&xsd;integer">19</xsd:maxInclusive>
               </rdf:Description>
             </owl:withRestrictions>
           </rdfs:Datatype>
         </owl:someValuesFrom>
       </owl:Restriction>
     </rdfs:subClassOf>
   </owl:Class>
 
   <owl:Class rdf:about="Man">
     <rdfs:subClassOf rdf:resource="Person"/>
   </owl:Class>
   <owl:Axiom>
     <owl:annotatedSource rdf:resource="Man"/>
     <owl:annotatedProperty rdf:resource="&rdfs;subClassOf"/>
     <owl:annotatedTarget rdf:resource="Person"/>
     <rdfs:comment>States that every man is a person.</rdfs:comment>
   </owl:Axiom>
 
   <owl:Class rdf:about="Adult">
     <owl:equivalentClass rdf:resource="&otherOnt;Grownup"/>
   </owl:Class>
 
   <owl:Class rdf:about="Father">
     <rdfs:subClassOf>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Man"/>
           <owl:Class rdf:about="Parent"/>
         </owl:intersectionOf>
       </owl:Class>
     </rdfs:subClassOf>
   </owl:Class>
 
   <owl:Class rdf:about="ChildlessPerson">
     <rdfs:subClassOf>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Person"/>
           <owl:Class>
             <owl:complementOf>
               <owl:Restriction>
                 <owl:onProperty>
                   <owl:ObjectProperty>
                     <owl:inverseOf rdf:resource="hasParent"/>
                   </owl:ObjectProperty>
                 </owl:onProperty>
                 <owl:someValuesFrom rdf:resource="&owl;Thing"/>
               </owl:Restriction>
             </owl:complementOf>
           </owl:Class>
         </owl:intersectionOf>
       </owl:Class>
     </rdfs:subClassOf>
   </owl:Class>
 
   <owl:Class>
     <owl:intersectionOf rdf:parseType="Collection">
       <owl:Class>
         <owl:oneOf rdf:parseType="Collection">
           <rdf:Description rdf:about="Mary"/>
           <rdf:Description rdf:about="Bill"/>
           <rdf:Description rdf:about="Meg"/>
         </owl:oneOf>
       </owl:Class>
       <owl:Class rdf:about="Female"/>
     </owl:intersectionOf>
     <rdfs:subClassOf>
       <owl:Class>
         <owl:intersectionOf rdf:parseType="Collection">
           <owl:Class rdf:about="Parent"/>
           <owl:Restriction>
             <owl:maxCardinality rdf:datatype="&xsd;nonNegativeInteger">
               1
             </owl:maxCardinality>
             <owl:onProperty rdf:resource="hasChild"/>
           </owl:Restriction>
           <owl:Restriction>
             <owl:onProperty rdf:resource="hasChild"/>
             <owl:allValuesFrom rdf:resource="Female"/>
           </owl:Restriction>
         </owl:intersectionOf>
       </owl:Class>
     </rdfs:subClassOf>
   </owl:Class>
 
   <owl:AllDisjointClasses>
     <owl:members rdf:parseType="Collection">
       <owl:Class rdf:about="Woman"/>
       <owl:Class rdf:about="Man"/>
     </owl:members>
   </owl:AllDisjointClasses>
 
   <owl:AllDisjointClasses>
     <owl:members rdf:parseType="Collection">
       <owl:Class rdf:about="Mother"/>
       <owl:Class rdf:about="Father"/>
       <owl:Class rdf:about="YoungChild"/>
     </owl:members>
   </owl:AllDisjointClasses>
 
 
   <rdf:Description rdf:about="personAge">
     <owl:equivalentClass>
       <rdfs:Datatype>
         <owl:onDatatype rdf:resource="&xsd;integer"/>
         <owl:withRestrictions rdf:parseType="Collection">
           <rdf:Description>
             <xsd:minInclusive rdf:datatype="&xsd;integer">0</xsd:minInclusive>
           </rdf:Description>
           <rdf:Description>
             <xsd:maxInclusive rdf:datatype="&xsd;integer">150</xsd:maxInclusive>
           </rdf:Description>
         </owl:withRestrictions>
       </rdfs:Datatype>
     </owl:equivalentClass>
   </rdf:Description>

   <rdf:Description rdf:about="minorAge">
     <owl:equivalentClass>
       <rdfs:Datatype>
         <owl:onDatatype rdf:resource="&xsd;integer"/>
         <owl:withRestrictions rdf:parseType="Collection">
           <rdf:Description>
             <xsd:minInclusive rdf:datatype="&xsd;integer">0</xsd:minInclusive>
           </rdf:Description>
           <rdf:Description>
             <xsd:maxInclusive rdf:datatype="&xsd;integer">18</xsd:maxInclusive>
           </rdf:Description>
         </owl:withRestrictions>
       </rdfs:Datatype>
     </owl:equivalentClass>
   </rdf:Description>
 
   <rdf:Description rdf:about="majorAge">
     <owl:equivalentClass>
       <rdfs:Datatype>
         <owl:intersectionOf rdf:parseType="Collection">
           <rdf:Description rdf:about="personAge"/>
           <rdfs:Datatype>
             <owl:datatypeComplementOf rdf:resource="minorAge"/>
           </rdfs:Datatype>
         </owl:intersectionOf>
       </rdfs:Datatype>
     </owl:equivalentClass>
   </rdf:Description>
 
   <rdf:Description rdf:about="toddlerAge">
     <owl:equivalentClass>
       <rdfs:Datatype>
         <owl:oneOf>
           <rdf:Description>
             <rdf:first rdf:datatype="&xsd;integer">1</rdf:first>
             <rdf:rest>
               <rdf:Description>
                 <rdf:first rdf:datatype="&xsd;integer">2</rdf:first>
                 <rdf:rest rdf:resource="http://www.w3.org/1999/02/22-rdf-syntax-ns#nil"/>
               </rdf:Description>
             </rdf:rest>
           </rdf:Description>
         </owl:oneOf>
       </rdfs:Datatype>
     </owl:equivalentClass>
   </rdf:Description>
 
 
   <Person rdf:about="Mary">
     <rdf:type rdf:resource="Woman"/>
     <owl:sameAs rdf:resource="&otherOnt;MaryBrown"/>
   </Person>
 
   <owl:NamedIndividual rdf:about="James">
     <owl:sameAs rdf:resource="Jim"/>
   </owl:NamedIndividual>
 
   <rdf:Description rdf:about="Jack">
     <rdf:type>
       <owl:Class>
         <owl:intersectionOf  rdf:parseType="Collection">
           <owl:Class rdf:about="Person"/>
           <owl:Class>
             <owl:complementOf rdf:resource="Parent"/>
           </owl:Class>
         </owl:intersectionOf>
       </owl:Class>
     </rdf:type>
   </rdf:Description>
 
   <owl:NamedIndividual rdf:about="John">
     <hasWife rdf:resource="Mary"/>
     <hasAge rdf:datatype="&xsd;integer">51</hasAge>
     <owl:differentFrom rdf:resource="Bill"/>
     <owl:sameAs rdf:resource="&otherOnt;JohnBrown"/>
     <rdf:type rdf:resource="Father"/>
     <rdf:type>
       <owl:Restriction>
         <owl:maxQualifiedCardinality rdf:datatype="&xsd;nonNegativeInteger">
           4
         </owl:maxQualifiedCardinality>
         <owl:onProperty rdf:resource="hasChild"/>
         <owl:onClass rdf:resource="Parent"/>
       </owl:Restriction>
     </rdf:type>
     <rdf:type>
       <owl:Restriction>
         <owl:minQualifiedCardinality rdf:datatype="&xsd;nonNegativeInteger">
           2
         </owl:minQualifiedCardinality>
         <owl:onProperty rdf:resource="hasChild"/>
         <owl:onClass rdf:resource="Parent"/>
       </owl:Restriction>
     </rdf:type>
     <rdf:type>
       <owl:Restriction>
         <owl:qualifiedCardinality rdf:datatype="&xsd;nonNegativeInteger">
           3
         </owl:qualifiedCardinality>
         <owl:onProperty rdf:resource="hasChild"/>
         <owl:onClass rdf:resource="Parent"/>
       </owl:Restriction>
     </rdf:type>
     <rdf:type>
       <owl:Restriction>
         <owl:cardinality rdf:datatype="&xsd;nonNegativeInteger">
           5
         </owl:cardinality>
         <owl:onProperty rdf:resource="hasChild"/>
       </owl:Restriction>
     </rdf:type>
   </owl:NamedIndividual>
 
   <SocialRole rdf:about="Father"/>
 
   <owl:NegativePropertyAssertion>
     <owl:sourceIndividual rdf:resource="Bill"/>
     <owl:assertionProperty rdf:resource="hasWife"/>
     <owl:targetIndividual rdf:resource="Mary"/>
   </owl:NegativePropertyAssertion>
 
   <owl:NegativePropertyAssertion>
     <owl:sourceIndividual rdf:resource="Jack"/>
     <owl:assertionProperty rdf:resource="hasAge"/>
     <owl:targetValue rdf:datatype="&xsd;integer">53</owl:targetValue>
   </owl:NegativePropertyAssertion>
 
   <owl:NegativePropertyAssertion>
     <owl:sourceIndividual rdf:resource="Bill"/>
     <owl:assertionProperty rdf:resource="hasDaughter"/>
     <owl:targetIndividual rdf:resource="Susan"/>
   </owl:NegativePropertyAssertion>
 </rdf:RDF>
```

__Turtle 语法__

```
@prefix : <http://example.com/owl/families/> .
@prefix otherOnt: <http://example.org/otherOntologies/families/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<http://example.com/owl/families> 
     rdf:type owl:Ontology ;
     owl:imports <http://example.org/otherOntologies/families.owl> .

:hasSpouse    rdf:type  owl:SymmetricProperty .
:hasRelative  rdf:type  owl:ReflexiveProperty .
:parentOf     rdf:type  owl:IrreflexiveProperty .
:hasAncestor  rdf:type  owl:TransitiveProperty .

:hasHusband   rdf:type  owl:FunctionalProperty .
:hasHusband   rdf:type  owl:InverseFunctionalProperty .

:hasWife rdf:type           owl:ObjectProperty .
:hasWife rdfs:domain        :Man ;
         rdfs:range         :Woman .
:hasWife rdfs:subPropertyOf :hasSpouse .

:hasSon     owl:propertyDisjointWith  :hasDaughter.
:hasFather  rdfs:subPropertyOf        :hasParent.
 
:hasParent owl:inverseOf             :hasChild .
:hasParent owl:propertyDisjointWith  :hasSpouse .

:hasGrandparent  owl:propertyChainAxiom  ( :hasParent  :hasParent ) .
:hasUncle        owl:propertyChainAxiom  ( :hasFather  :hasBrother ) .

:hasAge  owl:equivalentProperty  otherOnt:age .
:hasAge  rdf:type                owl:DatatypeProperty .
:hasAge  rdf:type                owl:FunctionalProperty .
:hasAge  rdfs:domain             :Person ;
         rdfs:range              xsd:nonNegativeInteger .

:hasChild  owl:equivalentProperty  otherOnt:child .
:hasChild  rdf:type                owl:AsymmetricProperty .

:Woman   rdfs:subClassOf :Person .

:Mother  rdfs:subClassOf :Woman .
:Mother  owl:equivalentClass  [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Woman :Parent ) 
] .

:Person  rdf:type            owl:Class .
:Person  owl:equivalentClass :Human .
:Person  rdfs:comment        "Represents the set of all people."^^xsd:string .
:Person  owl:hasKey          ( :hasSSN ) .
:hasSSN  rdf:type            owl:DataProperty .
:Parent  owl:equivalentClass [
  rdf:type     owl:Class ;
  owl:unionOf  ( :Mother :Father )
] .

:Parent  owl:equivalentClass  [
  rdf:type            owl:Restriction ;
  owl:onProperty      :hasChild ;
  owl:someValuesFrom  :Person
] .

:Grandfather  rdfs:subClassOf  [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Man  :Parent )
] .

:HappyPerson
    owl:equivalentClass  [
      rdf:type            owl:Class ;
      owl:intersectionOf  ( [ rdf:type            owl:Restriction ;
                              owl:onProperty      :hasChild ;
                              owl:allValuesFrom   :HappyPerson      ]
                            [ rdf:type            owl:Restriction ;
                              owl:onProperty      :hasChild ;
                              owl:someValuesFrom  :HappyPerson      ]
                          )
    ] .

:JohnsChildren  owl:equivalentClass  [
  rdf:type        owl:Restriction ;
  owl:onProperty  :hasParent ;
  owl:hasValue    :John
] .

:NarcisticPerson owl:equivalentClass  [
  rdf:type        owl:Restriction ;
  owl:onProperty  :loves ;
  owl:hasSelf     "true"^^xsd:boolean .
] .

:MyBirthdayGuests  owl:equivalentClass  [
  rdf:type   owl:Class ;
  owl:oneOf  ( :Bill  :John  :Mary )
] .
:Orphan  owl:equivalentClass  [
  rdf:type           owl:Restriction ;
  owl:onProperty     [ owl:inverseOf  :hasChild ] ;
  owl:allValuesFrom  :Dead 
] .

:Teenager  rdfs:subClassOf
      [ rdf:type             owl:Restriction ;
        owl:onProperty       :hasAge ;
        owl:someValuesFrom
         [ rdf:type             rdfs:Datatype ;
           owl:onDatatype       xsd:integer ;
           owl:withRestrictions (  [ xsd:minExclusive     "12"^^xsd:integer ]
                                   [ xsd:maxInclusive     "19"^^xsd:integer ]
           )
         ]
      ] .

:Man rdfs:subClassOf        :Person .
[]   rdf:type               owl:Axiom ;
     owl:annotatedSource    :Man ;
     owl:annotatedProperty  rdfs:subClassOf ;
     owl:annotatedTarget    :Person ;
     rdfs:comment           "States that every man is a person."^^xsd:string .

:Adult owl:equivalentClass otherOnt:Grownup .

:Father rdfs:subClassOf  [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Man  :Parent )
] .

:ChildlessPerson      owl:equivalentClass  [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Person  [ owl:complementOf  :Parent ] ) 
] .
:ChildlessPerson      owl:subClassOf  [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Person
                        [ owl:complementOf  [
                            rdf:type            owl:Restriction ;
                            owl:onProperty      [ owl:inverseOf  :hasParent ] ;
                            owl:someValuesFrom  owl:Thing
                          ]
                        ]
                      )
] .

[]  rdf:type            owl:Class ;
    owl:intersectionOf  ( [ rdf:type   owl:Class ;
                            owl:oneOf  ( :Mary  :Bill  :Meg ) ]
                          :Female 
                        ) ;
    rdfs:subClassOf     [
      rdf:type            owl:Class ;
      owl:intersectionOf  ( :Parent  
                            [ rdf:type            owl:Restriction ;
                              owl:maxCardinality  "1"^^xsd:nonNegativeInteger ;
                              owl:onProperty      :hasChild ]
                            [ rdf:type           owl:Restriction ;
                              owl:onProperty     :hasChild ;
                              owl:allValuesFrom  :Female ]
                          )
    ] .

[] rdf:type     owl:AllDisjointClasses ;
   owl:members  ( :Mother  :Father  :YoungChild ) .

[] rdf:type     owl:AllDisjointClasses ;
   owl:members  ( :Woman  :Man ) .

:personAge  owl:equivalentClass
 [ rdf:type       rdfs:Datatype;
   owl:onDatatype xsd:integer;
   owl:withRestrictions (
      [ xsd:minInclusive "0"^^xsd:integer ]
      [ xsd:maxInclusive "150"^^xsd:integer ] 
   )
 ] .
```

```
:minorAge  owl:equivalentClass
 [ rdf:type       rdfs:Datatype;
   owl:onDatatype xsd:integer;
   owl:withRestrictions (
      [ xsd:minInclusive "0"^^xsd:integer ]
      [ xsd:maxInclusive "18"^^xsd:integer ] 
   )
 ] .
```

```
:majorAge  owl:equivalentClass
  [ rdf:type           rdfs:Datatype;
    owl:intersectionOf (
       :personAge
       [ rdf:type rdfs:Datatype;
         owl:datatypeComplementOf :minorAge ] 
    )
  ] .

:toddlerAge  owl:equivalentClass
  [ rdf:type  rdfs:Datatype;
    owl:oneOf (  "1"^^xsd:integer  "2"^^xsd:integer )
  ] .

:Mary rdf:type   :Person .
:Mary rdf:type   :Woman .
:Mary owl:sameAs otherOnt:MaryBrown .

:James owl:sameAs :Jim .

:Jack  rdf:type          [
  rdf:type            owl:Class ;
  owl:intersectionOf  ( :Person  
                        [ rdf:type          owl:Class ;
                          owl:complementOf  :Parent     ]
                      )
] .

:John  owl:sameAs        otherOnt:JohnBrown .
:John  rdf:type          owl:NamedIndividual .
:John  rdf:type          :Father .
:John  :hasWife          :Mary .
:John  owl:differentFrom :Bill .
:John  :hasAge           51 .
:John  rdf:type  [
  rdf:type                     owl:Restriction ;
  owl:maxQualifiedCardinality  "4"^^xsd:nonNegativeInteger ;
  owl:onProperty               :hasChild ;
  owl:onClass                  :Parent
] .
:John  rdf:type  [
  rdf:type                     owl:Restriction ;
  owl:minQualifiedCardinality  "2"^^xsd:nonNegativeInteger ;
  owl:onProperty               :hasChild ;
  owl:onClass                  :Parent
] .
:John  rdf:type  [
  rdf:type                  owl:Restriction ;
  owl:qualifiedCardinality  "3"^^xsd:nonNegativeInteger ;
  owl:onProperty            :hasChild ;
  owl:onClass               :Parent
] .
:John  rdf:type  [
  rdf:type         owl:Restriction ;
  owl:cardinality  "5"^^xsd:nonNegativeInteger ;
  owl:onProperty   :hasChild
] .

:Father rdf:type :SocialRole .

[]  rdf:type               owl:NegativePropertyAssertion ;
    owl:sourceIndividual   :Bill ;
    owl:assertionProperty  :hasWife ;
    owl:targetIndividual   :Mary .

[]  rdf:type               owl:NegativePropertyAssertion ;
    owl:sourceIndividual   :Bill ;
    owl:assertionProperty  :hasDaughter ;
    owl:targetIndividual   :Susan .

[]  rdf:type               owl:NegativePropertyAssertion ;
    owl:sourceIndividual   :Jack ;
    owl:assertionProperty  :hasAge ;
    owl:targetValue        53 .
```

__曼彻斯特语法__

```
Prefix: : <http://example.com/owl/families/>
Prefix: xsd: <http://www.w3.org/2001/XMLSchema#>
Prefix: owl: <http://www.w3.org/2002/07/owl#>
Prefix: otherOnt: <http://example.org/otherOntologies/families/>
Ontology: <http://example.com/owl/families>
Import: <http://example.org/otherOntologies/families.owl>

ObjectProperty: hasWife
  SubPropertyOf: hasSpouse
  Domain:        Man
  Range:         Woman
ObjectProperty: hasParent
  InverseOf: hasChild
ObjectProperty: hasSpouse
  Characteristics: Symmetric
ObjectProperty: hasChild
  Characteristics: Asymmetric
ObjectProperty: hasRelative
  Characteristics: Reflexive
ObjectProperty: parentOf
  Characteristics: Irreflexive
ObjectProperty: hasHusband
  Characteristics: Functional
  Characteristics: InverseFunctional
ObjectProperty: hasAncestor
  Characteristics: Transitive
ObjectProperty: hasGrandparent
  SubPropertyChain: hasParent o hasParent
ObjectProperty: hasUncle
  SubPropertyChain: hasFather o hasBrother
ObjectProperty: hasFather
  SubPropertyOf: hasParent
ObjectProperty: hasBrother
ObjectProperty: hasDaughter
ObjectProperty: hasSon
ObjectProperty: loves

DisjointProperties: hasParent, hasSpouse
DisjointProperties: hasSon,    hasDaughter
EquivalentProperties: hasChild, otherOnt:child
EquivalentProperties: hasAge,   otherOnt:age

DataProperty: hasAge
  Domain: Person
  Range:  xsd:nonNegativeInteger
  Characteristics: Functional
DataProperty: hasSSN

Datatype: personAge
  EquivalentTo: integer[<= 0 , >= 150]
Datatype: minorAge
  EquivalentTo: integer[<= 0 , >= 18]
Datatype: majorAge
   EquivalentTo: personAge and not minorAge
Datatype: toddlerAge
   EquivalentTo: { 1, 2 }
Datatype: minorAge

Class: Woman
  SubClassOf: Person
Class: Mother
  SubClassOf:   Woman
  EquivalentTo: Woman and Parent
Class: Person
  Annotations:  rdfs:comment "Represents the set of all people."
  EquivalentTo: Human
  HasKey: hasSSN
Class: Parent
  EquivalentTo: hasChild some Person
  EquivalentTo: Mother or Father
Class: ChildlessPerson
  EquivalentTo: Person and not Parent
  SubClassOf:   Person and not (inverse hasParent some owl:Thing)
Class: Grandfather
  SubClassOf: Man and Parent
Class: HappyPerson
  EquivalentTo: hasChild only Happy and hasChild some Happy
Class: JohnsChildren
  EquivalentTo: hasParent value John
Class: NarcisticPerson
  EquivalentTo: loves Self
Class: Orphan
  EquivalentTo: inverse hasChild only Dead
Class: Teenager
 SubClassOf: hasAge some integer[<= 13 , >= 19]
Class: Man
  SubClassOf: Annotations: rdfs:comment "States that every man is a person." Person
Class: MyBirthdayGuests
  EquivalentTo: { Bill, John, Mary }
Class: Father
  SubClassOf: Man and Parent
Class: X
  SubClassOf:   Parent and hasChild max 1 and hasChild only Female
  EquivalentTo: {Mary, Bill, Meg} and Female
Class: Adult
Class: Dead
Class: Father
Class: Female
Class: Happy
Class: Human
Class: SocialRole
Class: YoungChild

DisjointClasses: Mother, Father, YoungChild
DisjointClasses: Woman, Man
EquivalentClasses: Adult, otherOnt:Grownup

Individual: Mary
  Types: Person
  Types: Woman
Individual: Jack
  Types: Person and not Parent
Individual: John
  Types: Father
  Types: hasChild max 4 Parent
  Types: hasChild min 2 Parent
  Types: hasChild exactly 3 Parent
  Types: hasChild exactly 5
  Facts: hasAge "51"^^xsd:integer
  Facts: hasWife Mary
  DifferentFrom: Bill 
Individual: Bill
  Facts: not hasWife     Mary
  Facts: not hasDaughter Susan
Individual: James 
  SameAs: Jim
Individual: Jack
  Facts: not hasAge "53"^^xsd:integer
Individual: Father
 Types: SocialRole
Individual: Meg
Individual: Susan
Individual: Jim
Individual: otherOnt:JohnBrown
Individual: otherOnt:MaryBrown

SameIndividual: John, otherOnt:JohnBrown 
SameIndividual: Mary, otherOnt:MaryBrown
```

__OWL/XML 语法__

```
<!DOCTYPE Ontology [
   <!ENTITY xsd "http://www.w3.org/2001/XMLSchema#" >
   <!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#" >
]>

 <Ontology
   xml:base="http://example.com/owl/families/"
   ontologyIRI="http://example.com/owl/families"
   xmlns="http://www.w3.org/2002/07/owl#">
   <Prefix name="owl" IRI="http://www.w3.org/2002/07/owl#"/>
   <Prefix name="otherOnt" IRI="http://example.org/otherOntologies/families/"/>
   <Import>http://example.org/otherOntologies/families.owl</Import>

   <Declaration>
     <NamedIndividual IRI="John"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Mary"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Jim"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="James"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Jack"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Bill"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Susan"/>
   </Declaration>
   <Declaration>
     <NamedIndividual IRI="Meg"/>
   </Declaration>

   <Declaration>
     <Class IRI="Person"/>
   </Declaration>
   <AnnotationAssertion>
     <AnnotationProperty IRI="&rdfs;comment"/>
     <IRI>Person</IRI>
     <Literal>Represents the set of all people.</Literal>
   </AnnotationAssertion>
   <Declaration>
     <Class IRI="Woman"/>
   </Declaration>
   <Declaration>
     <Class IRI="Parent"/>
   </Declaration>
   <Declaration>
     <Class IRI="Father"/>
   </Declaration>
   <Declaration>
     <Class IRI="Mother"/>
   </Declaration>
   <Declaration>
     <Class IRI="SocialRole"/>
   </Declaration>
   <Declaration>
     <Class IRI="Man"/>
   </Declaration>
   <Declaration>
     <Class IRI="Teenager"/>
   </Declaration>
   <Declaration>
     <Class IRI="ChildlessPerson"/>
   </Declaration>
   <Declaration>
     <Class IRI="Human"/>
   </Declaration>
   <Declaration>
     <Class IRI="Female"/>
   </Declaration>
   <Declaration>
     <Class IRI="HappyPerson"/>
   </Declaration>
   <Declaration>
     <Class IRI="JohnsChildren"/>
   </Declaration>
   <Declaration>
     <Class IRI="NarcisticPerson"/>
   </Declaration>
   <Declaration>
     <Class IRI="MyBirthdayGuests"/>
   </Declaration>
   <Declaration>
     <Class IRI="Dead"/>
   </Declaration>
   <Declaration>
     <Class IRI="Orphan"/>
   </Declaration>
   <Declaration>
     <Class IRI="Adult"/>
   </Declaration>
   <Declaration>
     <Class IRI="YoungChild"/>
   </Declaration>

   <Declaration>
     <ObjectProperty IRI="hasWife"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasChild"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasDaughter"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="loves"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasSpouse"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasGrandparent"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasParent"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasBrother"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasUncle"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasSon"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasAncestor"/>
   </Declaration>
   <Declaration>
     <ObjectProperty IRI="hasHusband"/>
   </Declaration>

   <Declaration>
     <DataProperty IRI="hasAge"/>
   </Declaration>
   <Declaration>
     <DataProperty IRI="hasSSN"/>
   </Declaration>

   <Declaration>
     <Datatype IRI="personAge"/>
   </Declaration>
   <Declaration>
     <Datatype IRI="minorAge"/>
   </Declaration>
   <Declaration>
     <Datatype IRI="majorAge"/>
   </Declaration>
   <Declaration>
     <Datatype IRI="toddlerAge"/>
   </Declaration>

   <DatatypeDefinition>
     <Datatype IRI="personAge"/>
     <DatatypeRestriction>
       <Datatype IRI="&xsd;integer"/>
       <FacetRestriction facet="&xsd;minInclusive">
         <Literal datatypeIRI="&xsd;integer">0</Literal>
       </FacetRestriction>
       <FacetRestriction facet="&xsd;maxInclusive">
         <Literal datatypeIRI="&xsd;integer">150</Literal>
       </FacetRestriction>
     </DatatypeRestriction>
   </DatatypeDefinition>
   <DatatypeDefinition>
     <Datatype IRI="minorAge"/>
     <DatatypeRestriction>
       <Datatype IRI="&xsd;integer"/>
       <FacetRestriction facet="&xsd;minInclusive">
         <Literal datatypeIRI="&xsd;integer">0</Literal>
       </FacetRestriction>
       <FacetRestriction facet="&xsd;maxInclusive">
         <Literal datatypeIRI="&xsd;integer">18</Literal>
       </FacetRestriction>
     </DatatypeRestriction>
   </DatatypeDefinition>
   <DatatypeDefinition>
     <Datatype IRI="majorAge"/>
     <DataIntersectionOf>
       <Datatype IRI="personAge"/>
       <DataComplementOf>
         <Datatype IRI="minorAge"/>
       </DataComplementOf>
     </DataIntersectionOf>
   </DatatypeDefinition>
   <DatatypeDefinition>
     <Datatype IRI="toddlerAge"/>
     <DataOneOf>
       <Literal datatypeIRI="&xsd;integer">1</Literal> 
       <Literal datatypeIRI="&xsd;integer">2</Literal>
     </DataOneOf>
   </DatatypeDefinition>
 
   <SymmetricObjectProperty>
     <ObjectProperty IRI="hasSpouse"/>
   </SymmetricObjectProperty>
   <AsymmetricObjectProperty>
     <ObjectProperty IRI="hasChild"/>
   </AsymmetricObjectProperty>
   <DisjointObjectProperties>
     <ObjectProperty IRI="hasParent"/>
     <ObjectProperty IRI="hasSpouse"/>
   </DisjointObjectProperties>
   <ReflexiveObjectProperty>
     <ObjectProperty IRI="hasRelative"/>
   </ReflexiveObjectProperty>
   <IrreflexiveObjectProperty>
     <ObjectProperty IRI="parentOf"/>
   </IrreflexiveObjectProperty>
   <FunctionalObjectProperty>
     <ObjectProperty IRI="hasHusband"/>
   </FunctionalObjectProperty>
   <InverseFunctionalObjectProperty>
     <ObjectProperty IRI="hasHusband"/>
   </InverseFunctionalObjectProperty>
   <TransitiveObjectProperty>
     <ObjectProperty IRI="hasAncestor"/>
   </TransitiveObjectProperty>

   <ObjectPropertyDomain>
     <ObjectProperty IRI="hasWife"/>
     <Class IRI="Man"/>
   </ObjectPropertyDomain>
   <ObjectPropertyRange>
     <ObjectProperty IRI="hasWife"/>
     <Class IRI="Woman"/>
   </ObjectPropertyRange>

   <InverseObjectProperties>
     <ObjectProperty IRI="hasParent"/>
     <ObjectProperty IRI="hasChild"/>
   </InverseObjectProperties>

   <DisjointObjectProperties>
     <ObjectProperty IRI="hasSon"/>
     <ObjectProperty IRI="hasDaughter"/>
   </DisjointObjectProperties>

   <EquivalentObjectProperties>
     <ObjectProperty IRI="hasChild"/>
     <ObjectProperty abbreviatedIRI="otherOnt:child"/>
   </EquivalentObjectProperties>

   <SubObjectPropertyOf>
     <ObjectProperty IRI="hasWife"/>
     <ObjectProperty IRI="hasSpouse"/>
   </SubObjectPropertyOf>
   <SubObjectPropertyOf>
     <ObjectProperty IRI="hasFather"/>
     <ObjectProperty IRI="hasParent"/>
   </SubObjectPropertyOf>
   <SubObjectPropertyOf>
     <ObjectPropertyChain>
       <ObjectProperty IRI="hasParent"/>
       <ObjectProperty IRI="hasParent"/>
     </ObjectPropertyChain>
     <ObjectProperty IRI="hasGrandparent"/>
   </SubObjectPropertyOf>
   <SubObjectPropertyOf>
     <ObjectPropertyChain>
       <ObjectProperty IRI="hasFather"/>
       <ObjectProperty IRI="hasBrother"/>
     </ObjectPropertyChain>
     <ObjectProperty IRI="hasUncle"/>
   </SubObjectPropertyOf>
   <SubObjectPropertyOf>
     <ObjectPropertyChain>
       <ObjectProperty IRI="hasFather"/>
       <ObjectProperty IRI="hasBrother"/>
     </ObjectPropertyChain>
     <ObjectProperty IRI="hasUncle"/>
   </SubObjectPropertyOf>

   <HasKey>
     <Class IRI="Person"/>
     <DataProperty IRI="hasSSN"/>
   </HasKey>

   <DataPropertyDomain>
     <DataProperty IRI="hasAge"/>
     <Class IRI="Person"/>
   </DataPropertyDomain>
   <DataPropertyRange>
     <DataProperty IRI="hasAge"/>
     <Datatype IRI="&xsd;nonNegativeInteger"/>
   </DataPropertyRange>
   <FunctionalDataProperty>
     <DataProperty IRI="hasAge"/>
   </FunctionalDataProperty>
   <EquivalentDataProperties>
     <DataProperty IRI="hasAge"/>
     <DataProperty abbreviatedIRI="otherOnt:age"/>
   </EquivalentDataProperties>

   <SubClassOf>
     <Class IRI="Woman"/>
     <Class IRI="Person"/>
   </SubClassOf>
   <SubClassOf>
     <Class IRI="Mother"/>
     <Class IRI="Woman"/>
   </SubClassOf>
   <SubClassOf>
     <Class IRI="Grandfather"/>
     <ObjectIntersectionOf>
       <Class IRI="Man"/>
       <Class IRI="Parent"/>
     </ObjectIntersectionOf>
   </SubClassOf>
   <SubClassOf>
     <Class IRI="Father"/>
     <ObjectIntersectionOf>
       <Class IRI="Man"/>
       <Class IRI="Parent"/>
     </ObjectIntersectionOf>
   </SubClassOf>
   <SubClassOf>
     <Class IRI="ChildlessPerson"/>
     <ObjectIntersectionOf>
       <Class IRI="Person"/>
       <ObjectComplementOf>
         <ObjectSomeValuesFrom>
           <ObjectInverseOf>
             <ObjectProperty IRI="hasParent"/>
           </ObjectInverseOf>
           <Class abbreviatedIRI="owl:Thing"/>
         </ObjectSomeValuesFrom>
       </ObjectComplementOf>
     </ObjectIntersectionOf>
   </SubClassOf>
   <SubClassOf>
     <ObjectIntersectionOf>
       <ObjectOneOf>
         <NamedIndividual IRI="Mary"/>
         <NamedIndividual IRI="Bill"/>
         <NamedIndividual IRI="Meg"/>
       </ObjectOneOf>
       <Class IRI="Female"/>
     </ObjectIntersectionOf>
     <ObjectIntersectionOf>
       <Class IRI="Parent"/>
       <ObjectMaxCardinality cardinality="1">
         <ObjectProperty IRI="hasChild"/>
       </ObjectMaxCardinality>
       <ObjectAllValuesFrom>
         <ObjectProperty IRI="hasChild"/>
         <Class IRI="Female"/>
       </ObjectAllValuesFrom>
     </ObjectIntersectionOf>
   </SubClassOf>
   <SubClassOf>
     <Class IRI="Teenager"/>
     <DataSomeValuesFrom>
       <DataProperty IRI="hasAge"/>
       <DatatypeRestriction>
         <Datatype IRI="&xsd;integer"/>
         <FacetRestriction facet="&xsd;minExclusive">
           <Literal datatypeIRI="&xsd;integer">12</Literal>
         </FacetRestriction>
         <FacetRestriction facet="&xsd;maxInclusive">
           <Literal datatypeIRI="&xsd;integer">19</Literal>
         </FacetRestriction>
       </DatatypeRestriction>
     </DataSomeValuesFrom>
   </SubClassOf>
   <SubClassOf>
     <Annotation>
       <AnnotationProperty IRI="&rdfs;comment"/>
       <Literal datatypeIRI="&xsd;string">"States that every man is a person."</Literal>
     </Annotation>
     <Class IRI="Man"/>
     <Class IRI="Person"/>
   </SubClassOf>

   <EquivalentClasses>
     <Class IRI="HappyPerson"/>
     <ObjectIntersectionOf>
       <ObjectAllValuesFrom>
         <ObjectProperty IRI="hasChild"/>
         <Class IRI="HappyPerson"/>
       </ObjectAllValuesFrom>
       <ObjectSomeValuesFrom>
         <ObjectProperty IRI="hasChild"/>
         <Class IRI="HappyPerson"/>
       </ObjectSomeValuesFrom>
     </ObjectIntersectionOf>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="JohnsChildren"/>
     <ObjectHasValue>
       <ObjectProperty IRI="hasParent"/>
       <NamedIndividual IRI="John"/>
     </ObjectHasValue>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="NarcisticPerson"/>
     <ObjectHasSelf>
       <ObjectProperty IRI="loves"/>
     </ObjectHasSelf>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Orphan"/>
     <ObjectAllValuesFrom>
       <ObjectInverseOf>
         <ObjectProperty IRI="hasChild"/>
       </ObjectInverseOf>
       <Class IRI="Dead"/>
     </ObjectAllValuesFrom>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="MyBirthdayGuests"/>
     <ObjectOneOf>
       <NamedIndividual IRI="Bill"/>
       <NamedIndividual IRI="John"/>
       <NamedIndividual IRI="Mary"/>
     </ObjectOneOf>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Adult"/>
     <Class abbreviatedIRI="otherOnt:Grownup"/>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Parent"/>
     <ObjectSomeValuesFrom>
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Person"/>
     </ObjectSomeValuesFrom>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Parent"/>
     <ObjectSomeValuesFrom>
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Person"/>
     </ObjectSomeValuesFrom>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Person"/>
     <Class IRI="Human"/>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Mother"/>
     <ObjectIntersectionOf>
       <Class IRI="Woman"/>
       <Class IRI="Parent"/>
     </ObjectIntersectionOf>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="Parent"/>
     <ObjectUnionOf>
       <Class IRI="Mother"/>
       <Class IRI="Father"/>
     </ObjectUnionOf>
   </EquivalentClasses>
   <EquivalentClasses>
     <Class IRI="ChildlessPerson"/>
     <ObjectIntersectionOf>
       <Class IRI="Person"/>
       <ObjectComplementOf>
         <Class IRI="Parent"/>
       </ObjectComplementOf>
     </ObjectIntersectionOf>
   </EquivalentClasses>

   <DisjointClasses>
       <Class IRI="Woman"/>
       <Class IRI="Man"/>
   </DisjointClasses>
   <DisjointClasses>
     <Class IRI="Father"/>
     <Class IRI="Mother"/>
     <Class IRI="YoungChild"/>
   </DisjointClasses>

   <DifferentIndividuals>
     <NamedIndividual IRI="John"/>
     <NamedIndividual IRI="Bill"/>
   </DifferentIndividuals>

   <SameIndividual>
     <NamedIndividual IRI="James"/>
     <NamedIndividual IRI="Jim"/>
   </SameIndividual>
   <SameIndividual>
     <NamedIndividual IRI="John"/>
     <NamedIndividual abbreviatedIRI="otherOnt:JohnBrown"/>
   </SameIndividual>
   <SameIndividual>
     <NamedIndividual IRI="Mary"/>
     <NamedIndividual abbreviatedIRI="otherOnt:MaryBrown"/>
   </SameIndividual>

   <ObjectPropertyAssertion>
     <ObjectProperty IRI="hasWife"/>
     <NamedIndividual IRI="John"/>
     <NamedIndividual IRI="Mary"/>
   </ObjectPropertyAssertion>

   <DataPropertyAssertion>
     <DataProperty IRI="hasAge"/>
     <NamedIndividual IRI="John"/>
     <Literal datatypeIRI="&xsd;integer">51</Literal>
   </DataPropertyAssertion>

   <ClassAssertion>
       <Class IRI="Person"/>
       <NamedIndividual IRI="Mary"/>
   </ClassAssertion>
   <ClassAssertion>
       <Class IRI="Woman"/>
       <NamedIndividual IRI="Mary"/>
   </ClassAssertion>
   <ClassAssertion>
     <ObjectIntersectionOf>
       <Class IRI="Person"/>
       <ObjectComplementOf>
         <Class IRI="Parent"/>
       </ObjectComplementOf>
     </ObjectIntersectionOf>
     <NamedIndividual IRI="Jack"/>
   </ClassAssertion>

   <ClassAssertion>
     <ObjectMaxCardinality cardinality="4">
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Parent"/>
     </ObjectMaxCardinality>
     <NamedIndividual IRI="John"/>
   </ClassAssertion>
   <ClassAssertion>
     <ObjectMinCardinality cardinality="2">
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Parent"/>
     </ObjectMinCardinality>
     <NamedIndividual IRI="John"/>
   </ClassAssertion>
   <ClassAssertion>
     <ObjectExactCardinality cardinality="3">
       <ObjectProperty IRI="hasChild"/>
       <Class IRI="Parent"/>
     </ObjectExactCardinality>
     <NamedIndividual IRI="John"/>
   </ClassAssertion>
   <ClassAssertion>
     <ObjectExactCardinality cardinality="5">
       <ObjectProperty IRI="hasChild"/>
     </ObjectExactCardinality>
     <NamedIndividual IRI="John"/>
   </ClassAssertion>
   <ClassAssertion>
     <Class IRI="Father"/>
     <NamedIndividual IRI="John"/>
   </ClassAssertion>

   <ClassAssertion>
     <Class IRI="SocialRole"/>
     <NamedIndividual IRI="Father"/>
   </ClassAssertion>

   <NegativeObjectPropertyAssertion>
     <ObjectProperty IRI="hasWife"/>
     <NamedIndividual IRI="Bill"/>
     <NamedIndividual IRI="Mary"/>
   </NegativeObjectPropertyAssertion>
   <NegativeDataPropertyAssertion>
     <DataProperty IRI="hasAge"/>
     <NamedIndividual IRI="Jack"/>
     <Literal datatypeIRI="&xsd;integer">53</Literal>
   </NegativeDataPropertyAssertion>
   <NegativeObjectPropertyAssertion>
     <ObjectProperty IRI="hasDaughter"/>
     <NamedIndividual IRI="Bill"/>
     <NamedIndividual IRI="Susan"/>
   </NegativeObjectPropertyAssertion>
 
 </Ontology>
```
## 14 附录：变更日志（说明性）

### 14.1 推荐标准以来的变更

本节总结本文档自 2009 年 10 月 27 日推荐标准以来的变更。

- 随着 XML Schema 定义语言（XSD）1.1 第 2 部分：数据类型推荐标准于 2012 年 4 月 5 日发布，OWL 2 中基于 XSD 1.1 的元素现在被视为必需的，详述对 2009 年 4 月 30 日 XSD 1.1 候选推荐标准的可选依赖的注记已从"本文档的状态"一节中移除。
- 按 OWL 2 勘误页所详述修正了若干小的排版错误。

### 14.2 提议推荐标准以来的变更

本节总结本文档自 2009 年 9 月 22 日提议推荐标准以来的变更。

- 作了若干编辑上的澄清和改进。

### 14.3 上次征求意见稿以来的变更

本节总结本文档自 2009 年 6 月 11 日上次征求意见工作草案以来的变更。

- 修正了某些示例中的错误。
- 修正了示例本体，使其一致且语法正确。
- 增加了关于 OWL 2 工具的一节。
- 增加了指向其他 OWL 2 文档的若干链接。
- 增加了一条注记，指出属性的非对称是一个比不对称强得多的概念，而对称是一个比不非对称强得多的概念。
- 增加了关于档案名称由来的注记，并指出没有任何一个档案是另一个的子集。
- 纳入了上次征求意见之后对 OWL 2 语法的变更。
- 作了若干编辑上的澄清和改进、小的更正和修复以及外观上的调整。

## 15 致谢

OWL 2 开发的起点是 OWL1.1 会员提案，该提案本身是用户和开发者反馈的结果，特别是 OWL 经验与方向（OWLED）系列研讨会期间收集的信息。工作组还考虑了 WebOnt 工作组遗留的问题。

本文档由 OWL 工作组（见下文）制作，其内容反映了工作组整体内部的广泛讨论。
编者特别感谢
Jie Bao（伦斯勒理工学院 RPI）、
Michel Dumontier（卡尔顿大学）、
Christine Goldbreich（凡尔赛圣康坦大学与 LIRMM）、
Henson Graves（洛克希德·马丁）、
Ivan Herman（W3C/ERCIM）、
Rinke Hoekstra（阿姆斯特丹大学）、
Doug Lenat（Cycorp）、
Deborah L. McGuinness（RPI）、
Alan Rector（曼彻斯特大学）、
Alan Ruttenberg（Science Commons）、
Uli Sattler（曼彻斯特大学）、
Michael Schneider（FZI）和
Mike Smith（Clark & Parsia）
的细致评审和有益评论。

本文档发布时 OWL 工作组会议的常任与会者包括：
Jie Bao（RPI）、
Diego Calvanese（博尔扎诺自由大学）、
Bernardo Cuenca Grau（牛津大学计算实验室）、
Martin Dzbor（开放大学）、
Achille Fokoue（IBM 公司）、
Christine Golbreich（凡尔赛圣康坦大学与 LIRMM）、
Sandro Hawke（W3C/MIT）、
Ivan Herman（W3C/ERCIM）、
Rinke Hoekstra（阿姆斯特丹大学）、
Ian Horrocks（牛津大学计算实验室）、
Elisa Kendall（Sandpiper Software）、
Markus Krötzsch（FZI）、
Carsten Lutz（不来梅大学）、
Deborah L. McGuinness（RPI）、
Boris Motik（牛津大学计算实验室）、
Jeff Pan（阿伯丁大学）、
Bijan Parsia（曼彻斯特大学）、
Peter F. Patel-Schneider（贝尔实验室研究院，阿尔卡特朗讯）、
Sebastian Rudolph（FZI）、
Alan Ruttenberg（Science Commons）、
Uli Sattler（曼彻斯特大学）、
Michael Schneider（FZI）、
Mike Smith（Clark & Parsia）、
Evan Wallace（NIST）、
Zhe Wu（Oracle 公司）和
Antoine Zimmermann（DERI Galway）。
我们还要感谢工作组的往届成员：
Jeremy Carroll、
Jim Hendler 和
Vipul Kashyap。

## 16 参考文献

[Description Logics]
:   The Description Logic Handbook: Theory, Implementation, and Applications, second edition. Franz Baader, Diego Calvanese, Deborah L. McGuinness, Daniele Nardi, and Peter F. Patel-Schneider, eds. Cambridge University Press, 2007. Also see the Description Logics Home Page.

[DLP]
:   Description Logic Programs: Combining Logic Programs with Description Logic. Benjamin N. Grosof, Ian Horrocks, Raphael Volz, and Stefan Decker. in Proc. of the 12th Int. World Wide Web Conference (WWW 2003), Budapest, Hungary, 2003. pp.: 48–57

[DL-Lite]
:   Tractable Reasoning and Efficient Query Answering in Description Logics: The DL-Lite Family. Diego Calvanese, Giuseppe de Giacomo, Domenico Lembo, Maurizio Lenzerini, Riccardo Rosati. J. of Automated Reasoning 39(3):385–429, 2007

[EL++]
:   Pushing the EL Envelope. Franz Baader, Sebastian Brandt, and Carsten Lutz. In Proc. of the 19th Joint Int. Conf. on Artificial Intelligence (IJCAI 2005), 2005

[FOST]
:   Foundations of Semantic Web Technologies. Pascal Hitzler, Markus Krötzsch, and Sebastian Rudolph. Chapman & Hall/CRC, 2009, ISBN: 9781420090505.

[OWL 2 Conformance]
:   OWL 2 Web Ontology Language: Conformance (Second Edition) Michael Smith, Ian Horrocks, Markus Krötzsch, Birte Glimm, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-conformance-20121211/. Latest version available at http://www.w3.org/TR/owl2-conformance/.

[OWL 2 Manchester Syntax]
:   OWL 2 Web Ontology Language: Manchester Syntax (Second Edition) Matthew Horridge, Peter F. Patel-Schneider. W3C Working Group Note, 11 December 2012, http://www.w3.org/TR/2012/NOTE-owl2-manchester-syntax-20121211/. Latest version available at http://www.w3.org/TR/owl2-manchester-syntax/.

[OWL 2 New Features and Rationale]
:   OWL 2 Web Ontology Language: New Features and Rationale (Second Edition) Christine Golbreich, Evan K. Wallace, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-new-features-20121211/. Latest version available at http://www.w3.org/TR/owl2-new-features/.

[OWL 2 Profiles]
:   OWL 2 Web Ontology Language: Profiles (Second Edition) Boris Motik, Bernardo Cuenca Grau, Ian Horrocks, Zhe Wu, Achille Fokoue, Carsten Lutz, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-profiles-20121211/. Latest version available at http://www.w3.org/TR/owl2-profiles/.

[OWL 2 Profiles Introduction]
:   OWL 2 Profiles: An Introduction to Lightweight Ontology Languages. Markus Krötzsch. Reasoning Web 2012. Lecture Notes in Computer Science, vol. 7487, pp. 112–183, Springer 2012. To appear. Preprint available at http://korrekt.org/page/OWL_2_Profiles

[OWL 2 Quick Reference Guide]
:   OWL 2 Web Ontology Language: Quick Reference Guide (Second Edition) Jie Bao, Elisa F. Kendall, Deborah L. McGuinness, Peter F. Patel-Schneider, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-quick-reference-20121211/. Latest version available at http://www.w3.org/TR/owl2-quick-reference/.

[OWL 2 RDF-Based Semantics]
:   OWL 2 Web Ontology Language: RDF-Based Semantics (Second Edition) Michael Schneider, editor. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-rdf-based-semantics-20121211/. Latest version available at http://www.w3.org/TR/owl2-rdf-based-semantics/.

[OWL 2 RDF Mapping]
:   OWL 2 Web Ontology Language: Mapping to RDF Graphs (Second Edition) Peter F. Patel-Schneider, Boris Motik, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-mapping-to-rdf-20121211/. Latest version available at http://www.w3.org/TR/owl2-mapping-to-rdf/.

[OWL 2 Direct Semantics]
:   OWL 2 Web Ontology Language: Direct Semantics (Second Edition) Boris Motik, Peter F. Patel-Schneider, Bernardo Cuenca Grau, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-direct-semantics-20121211/. Latest version available at http://www.w3.org/TR/owl2-direct-semantics/.

[OWL 2 Specification]
:   OWL 2 Web Ontology Language: Structural Specification and Functional-Style Syntax (Second Edition) Boris Motik, Peter F. Patel-Schneider, Bijan Parsia, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-syntax-20121211/. Latest version available at http://www.w3.org/TR/owl2-syntax/.

[OWL 2 XML Serialization]
:   OWL 2 Web Ontology Language: XML Serialization (Second Edition) Boris Motik, Bijan Parsia, Peter F. Patel-Schneider, eds. W3C Recommendation, 11 December 2012, http://www.w3.org/TR/2012/REC-owl2-xml-serialization-20121211/. Latest version available at http://www.w3.org/TR/owl2-xml-serialization/.

[pD*]
:   Completeness, decidability and complexity of entailment for RDF Schema and a semantic extension involving the OWL vocabulary. Herman J. ter Horst. J. of Web Semantics 3(2–3):79–115, 2005

[RDF Concepts]
:   Resource Description Framework (RDF): Concepts and Abstract Syntax. Graham Klyne and Jeremy J. Carroll, eds. W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-rdf-concepts-20040210/. Latest version available as http://www.w3.org/TR/rdf-concepts/.

[RDF Semantics]
:   RDF Semantics. Patrick Hayes, ed., W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-rdf-mt-20040210/. Latest version available as http://www.w3.org/TR/rdf-mt/.

[RDF Syntax]
:   RDF/XML Syntax Specification (Revised). Dave Beckett, ed. W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-rdf-syntax-grammar-20040210/. Latest version available as http://www.w3.org/TR/rdf-syntax-grammar/.

[RFC 3987]
:   RFC 3987: Internationalized Resource Identifiers (IRIs). M. Duerst and M. Suignard. IETF, January 2005, http://www.ietf.org/rfc/rfc3987.txt

[SPARQL]
:   SPARQL Query Language for RDF. Eric Prud'hommeaux and Andy Seaborne, eds. W3C Recommendation, 15 January 2008, http://www.w3.org/TR/2008/REC-rdf-sparql-query-20080115/. Latest version available as http://www.w3.org/TR/rdf-sparql-query/.

[Turtle]
:   Turtle: Terse RDF Triple Language. Eric Prud'hommeaux and Gavin Carothers. W3C Last Call Working Draft, 10 July 2012, http://www.w3.org/TR/2012/WD-turtle-20120710/. Latest version available at http://www.w3.org/TR/turtle/.

[XML Schema Datatypes]
:   W3C XML Schema Definition Language (XSD) 1.1 Part 2: Datatypes. David Peterson, Shudi (Sandy) Gao, Ashok Malhotra, C. M. Sperberg-McQueen, and Henry S. Thompson, eds. (Version 1.1) and Paul V. Biron, and Ashok Malhotra, eds. (Version 1.0). W3C Recommendation, 5 April 2012, http://www.w3.org/TR/2012/REC-xmlschema11-2-20120405/. Latest version available at http://www.w3.org/TR/xmlschema11-2/.

（全文完 · 98 页）
