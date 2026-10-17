# SKOS 参考（中文全译）

> 原文：Skos Reference (W3C).pdf ｜ 来源：W3C ｜ 原文页数：55 页

xml version="1.0" encoding="UTF-8"?

SKOS 简单知识组织系统参考（SKOS Simple Knowledge Organization System Reference）

[图：W3C 标志，图见原文档]

# SKOS 简单知识组织系统参考（SKOS Simple Knowledge Organization System Reference）

## W3C 推荐标准（W3C Recommendation），2009 年 8 月 18 日

- 本版本：http://www.w3.org/TR/2009/REC-skos-reference-20090818/
- 最新版本：http://www.w3.org/TR/skos-reference
- 历史版本：http://www.w3.org/TR/2009/PR-skos-reference-20090615/
- 编辑：Alistair Miles，STFC 卢瑟福·阿普尔顿实验室 / 牛津大学（Rutherford Appleton Laboratory / University of Oxford）；Sean Bechhofer，曼彻斯特大学（University of Manchester）

请参阅本文档的**勘误表**（errata），其中可能包含若干规范性更正。

另见**译本**（translations）。

版权所有 © 2009 W3C®（麻省理工学院 MIT、欧洲信息学与数学研究联合会 ERCIM、庆应义塾大学 Keio），保留所有权利。W3C 的责任、商标及文档使用规则适用。

---

## 摘要

本文档定义简单知识组织系统（Simple Knowledge Organization System，SKOS），这是一个用于在 Web 上共享和链接知识组织系统的通用数据模型。

许多知识组织系统，例如叙词表、分类体系、分类方案和主题标目系统，共享相似的结构，并用于相似的应用。SKOS 捕获了这种相似性中的大部分并将其显式化，从而支持在不同应用之间共享数据和技术。

SKOS 数据模型为把现有的知识组织系统移植到语义网（Semantic Web）提供了一条标准的、低成本的迁移路径。SKOS 还为开发和共享新的知识组织系统提供了一种轻量、直观的语言。它既可以单独使用，也可以与形式化知识表示语言（例如 Web 本体语言（Web Ontology language，OWL））组合使用。

本文档是简单知识组织系统的规范性规范。其目标读者是参与信息系统设计与实现的人员，且他们已经对语义网技术（特别是 RDF 和 OWL）有很好的理解。

关于使用 SKOS 的说明性指南，参见 [SKOS-PRIMER]。

### 概要（Synopsis）

使用 SKOS，**概念**（concepts）可以用 URI 标识，可以用一种或多种自然语言的词法字符串加**标签**（labeled），可以被赋予**标记**（notations，词法代码），可以用各种类型的注释加以**文档化**（documented），可以**链接到其他概念**（linked to other concepts）并组织成非正式的层次结构和关联网络，可以聚合为**概念体系**（concept schemes），可以分组为带标签的和/或有序的**集合**（collections），并且可以**映射**（mapped）到其他体系中的概念。

（显示快速访问面板）

---

## 本文档的状态

（本节描述本文档发布之时的状态。其他文档可能取代本文档。W3C 出版物列表以及本技术报告的最新修订版可在 W3C 技术报告索引中查阅：http://www.w3.org/TR/。）

本文档是由语义网部署工作组（Semantic Web Deployment Working Group）制定的 W3C 推荐标准，该工作组是 W3C 语义网活动（W3C Semantic Web Activity）的一部分。本文档反映了候选推荐标准（Proposed Recommendation）评审期间产生的一项编辑性变更：删除了一个非规范性的示例及其前导文字，该文字建议在标签中以某种方式引用一个标记系统（例如某种符号标记法），而该标记系统并不对应任何自然语言。这一建议被认为与 IETF 最佳现行实践 47（Best Current Practice 47，关于使用标签标识语言）不一致。用户应当考虑使用 SKOS 扩展词汇表（SKOS Extension vocabulary）来支持备选的标记系统。一份实现报告记录了候选推荐标准评审期间已知的 SKOS 使用情况。一份更新版的 SKOS 入门（SKOS Primer）与本推荐标准同步发布。

自 2009 年 6 月 15 日候选推荐标准以来的变更：

- 删除了 6.5.4 节中关于使用私有用途语言子标签（private use language sub-tags）的最后一段和示例。
- 对参考文献部分以及 SKOS Primer 的引用作了编辑性修改。

关于本文档的意见可发送至 public-swd-wg@w3.org（公开存档）。

本文档由一个依照 2004 年 2 月 5 日 W3C 专利政策运作的工作组编制。W3C 维护着与该工作组交付物相关的任何专利披露的公开清单；该页面还包含专利披露的说明。若某人实际知悉某专利包含必要权利要求（Essential Claim(s)），则其必须依照 W3C 专利政策第 6 节披露该信息。

本文档已经过 W3C 会员、软件开发者以及其他 W3C 工作组和相关各方的评审，并由 Director 批准为 W3C 推荐标准。本文档是稳定的文档，可用作参考资料或被其他文档引用。W3C 在制定推荐标准方面的作用是提请对该规范的关注并促进其广泛部署，从而增强 Web 的功能与互操作性。

快速访问面板（隐藏）

完整目录

**类（Classes）**

- skos:Collection
- skos:Concept
- skos:ConceptScheme
- skos:OrderedCollection

**属性（Properties）**

- skos:altLabel
- skos:broadMatch
- skos:broader
- skos:broaderTransitive
- skos:changeNote
- skos:closeMatch
- skos:definition
- skos:editorialNote
- skos:exactMatch
- skos:example
- skos:hasTopConcept
- skos:hiddenLabel
- skos:historyNote
- skos:inScheme
- skos:mappingRelation
- skos:member
- skos:memberList
- skos:narrowMatch
- skos:narrower
- skos:narrowerTransitive
- skos:notation
- skos:note
- skos:prefLabel
- skos:related
- skos:relatedMatch
- skos:scopeNote
- skos:semanticRelation
- skos:topConceptOf

**章节（Sections）**

- 1. 引言
- 2. 命名空间与词汇表
- 3. skos:Concept 类
- 4. 概念体系
- 5. 词法标签
- 6. 标记
- 7. 文档属性
- 8. 语义关系
- 9. 概念集合
- 10. 映射属性
- 11. 参考文献

**附录（Appendices）**

- A. SKOS 属性与类
- B. SKOS 标签扩展（SKOS-XL）
- C. SKOS 与 SKOS-XL 命名空间文档
- D. SKOS 命名空间

## 目录

（显示快速访问面板）

- **1. 引言**
  - 1.1. 背景与动机
  - 1.2. SKOS 概述
  - 1.3. SKOS、RDF 与 OWL
  - 1.4. 一致性与完整性
  - 1.5. 推理、依赖与开放世界假设
  - 1.6. 设计理由
  - 1.7. 如何阅读本文档
    - 1.7.1. 形式化定义
    - 1.7.2. URI 缩写
    - 1.7.3. 示例
  - 1.8. 一致性
- **2. SKOS 命名空间与词汇表**
- **3. skos:Concept 类**
  - 3.1. 导言
  - 3.2. 词汇表
  - 3.3. 类与属性定义
  - 3.4. 示例
  - 3.5. 注记
    - 3.5.1. SKOS 概念、OWL 类与 OWL 属性
- **4. 概念体系**
  - 4.1. 导言
  - 4.2. 词汇表
  - 4.3. 类与属性定义
  - 4.4. 完整性条件
  - 4.5. 示例
  - 4.6. 注记
    - 4.6.1. 封闭系统与开放系统
    - 4.6.2. SKOS 概念体系与 OWL 本体
    - 4.6.3. 顶层概念与语义关系
    - 4.6.4. 体系包含与语义关系
    - 4.6.5. skos:inScheme 的定义域
- **5. 词法标签**
  - 5.1. 导言
  - 5.2. 词汇表
  - 5.3. 类与属性定义
  - 5.4. 完整性条件
  - 5.5. 示例
  - 5.6. 注记
    - 5.6.1. SKOS 词法标签属性的定义域
    - 5.6.2. SKOS 词法标签属性的值域
    - 5.6.3. 定义标签关系
    - 5.6.4. 有备选标签而无首选标签
    - 5.6.5. 标签与语言标签
- **6. 标记**
  - 6.1. 导言
  - 6.2. 词汇表
  - 6.3. 类与属性定义
  - 6.4. 示例
  - 6.5. 注记
    - 6.5.1. 标记、带类型字面量与数据类型
    - 6.5.2. 多个标记
    - 6.5.3. 概念体系中标记的唯一性
    - 6.5.4. 标记与首选标签
    - 6.5.5. skos:notation 的定义域
- **7. 文档属性（注释属性）**
  - 7.1. 导言
  - 7.2. 词汇表
  - 7.3. 类与属性定义
  - 7.4. 示例
  - 7.5. 注记
    - 7.5.1. SKOS 文档属性的定义域
    - 7.5.2. SKOS 文档属性的值域
- **8. 语义关系**
  - 8.1. 导言
  - 8.2. 词汇表
  - 8.3. 类与属性定义
  - 8.4. 完整性条件
  - 8.5. 示例
  - 8.6. 注记
    - 8.6.1. 子属性关系
    - 8.6.2. SKOS 语义关系属性的定义域与值域
    - 8.6.3. skos:related 的对称性
    - 8.6.4. skos:related 与传递性
    - 8.6.5. skos:related 与自反性
    - 8.6.6. skos:broader 与传递性
    - 8.6.7. skos:broader 与自反性
    - 8.6.8. 层次关系中的环（skos:broaderTransitive 与自反性）
    - 8.6.9. 层次关系中的备选路径
    - 8.6.10. skos:related 与 skos:broaderTransitive 的不相交性
- **9. 概念集合**
  - 9.1. 导言
  - 9.2. 词汇表
  - 9.3. 类与属性定义
  - 9.4. 完整性条件
  - 9.5. 示例
  - 9.6. 注记
    - 9.6.1. 从有序集合推断集合
    - 9.6.2. skos:memberList 的完整性
    - 9.6.3. 嵌套集合
    - 9.6.4. SKOS 概念、概念集合与语义关系
- **10. 映射属性**
  - 10.1. 导言
  - 10.2. 词汇表
  - 10.3. 类与属性定义
  - 10.4. 完整性条件
  - 10.5. 示例
  - 10.6. 注记
    - 10.6.1. 映射属性、语义关系属性与概念体系
    - 10.6.2. 层次链接与关联链接之间的冲突
    - 10.6.3. 映射属性与传递性
    - 10.6.4. 映射属性与自反性
    - 10.6.5. 涉及 skos:broadMatch 的环与备选路径
    - 10.6.6. 涉及 skos:exactMatch 与 skos:closeMatch 的环
    - 10.6.7. 涉及 skos:exactMatch 的子属性链
    - 10.6.8. skos:closeMatch、skos:exactMatch、owl:sameAs、owl:equivalentClass、owl:equivalentProperty
- **11. 参考文献**
- **12. 致谢**
- **附录 A. SKOS 属性与类**
  - A.1. SKOS 数据模型中的类
  - A.2. SKOS 数据模型中的属性
- **附录 B. SKOS 标签扩展（SKOS-XL）**
  - B.1. SKOS-XL 命名空间与词汇表
  - B.2. skosxl:Label 类
    - B.2.1. 导言
    - B.2.2. 类与属性定义
    - B.2.3. 示例
    - B.2.4. 注记
      - B.2.4.1. 同一性与蕴涵
      - B.2.4.2. 概念体系的成员关系
  - B.3. 首选、备选与隐藏的 skosxl:Label
    - B.3.1. 导言
    - B.3.2. 类与属性定义
    - B.3.3. 示例
    - B.3.4. 注记
      - B.3.4.1. 降格简并为 SKOS 词法标签
      - B.3.4.2. SKOS+XL 标注完整性
  - B.4. skosxl:Label 之间的链接
    - B.4.1. 导言
    - B.4.2. 类与属性定义
    - B.4.3. 示例
    - B.4.4. 注记
      - B.4.4.1. 此模式的细化
- **附录 C. SKOS 与 SKOS-XL 命名空间文档**
- **附录 D. SKOS 命名空间：一则历史注记**

---

## 1. 引言

### 1.1. 背景与动机

简单知识组织系统是一个数据共享标准，它连接着若干不同的知识、技术与实践领域。

在图书馆与信息科学领域，人们长期以来致力于开发用于组织图书或博物馆藏品等大型对象集合的工具，积累了卓越的传统。这些工具通常被称为"知识组织系统"（knowledge organization systems，KOS），有时也称为"受控的结构化词汇表"。随着时间的推移，形成了若干相似而又有区别的传统，每一种传统都由一个实践共同体和一套公认的标准支撑。不同家族的知识组织系统——包括叙词表（thesauri）、分类方案（classification schemes）、主题标目系统（subject heading systems）和分类体系（taxonomies）——在现代和传统信息系统中都得到广泛认可和应用。在实践中，很难在叙词表与分类方案或分类体系之间划出绝对的界线，尽管可以用某些特征来大致刻画这些不同家族（参见例如 [BS8723-3]）。对 SKOS 而言，重要的一点是：除了各自的独特之处，这些家族还共享许多共性，并且常常可以以相似的方式加以使用 [SKOS-UCR]。然而，目前还没有一个被广泛部署的、把这些知识组织系统表示为数据并在计算机系统之间交换它们的标准。

W3C 的语义网活动（Semantic Web Activity）[SW] 在数据库系统、形式逻辑与万维网的交汇处激发了一个整合性研究与技术发展的新领域。这项工作催生了语义网的基础标准。资源描述框架（Resource Description Framework，RDF）为 Web 提供了通用的数据抽象和语法 [RDF-PRIMER]。RDF 词汇描述语言（RDFS）与 Web 本体语言（OWL）共同为 Web 中的数据提供了通用的数据建模（模式）语言 [RDFS] [OWL-GUIDE]。SPARQL 查询语言与协议为与 Web 中数据的交互提供了标准手段 [SPARQL]。

这些技术正被应用于各种各样的应用，因为许多应用需要一个通用框架来发布、共享、交换和整合（"联通"）来自不同来源的数据。链接来自不同来源的数据的能力正在推动许多项目，因为不同的社群都在寻求挖掘那些此前分散在孤立数据源中的数据的隐藏价值。

语义网愿景的一个方面，是希望更好地组织 Web 上海量的非结构化（即人类可读的）信息，为发现和共享这些信息提供新的途径。RDFS 和 OWL 是经过形式化定义的知识表示语言，提供了可被计算处理的含义表达方式，这种含义是对 Web 中已有信息的补充并赋予其结构 [RDF-PRIMER] [OWL-GUIDE]。然而，要在大规模信息之上实际应用这些技术，既需要构建特定知识领域的详细"地图"，也需要对信息资源进行大规模的准确描述（即注释或编目），而其中大部分工作无法自动完成。图书馆与信息科学领域在信息和知识组织方面积累的经验和最佳实践，显然与这一愿景形成互补并适用于这一愿景；许多已经开发并在用的知识组织系统亦是如此，例如美国国会图书馆主题词表（Library of Congress Subject Headings）[LCSH]，或联合国粮食及农业组织的 AGROVOC 叙词表 [AGROVOC]。

因此，简单知识组织系统旨在为图书馆与信息科学领域内参与知识组织系统的设计与应用的不同实践共同体之间架设一座桥梁。此外，SKOS 还旨在为这些共同体与语义网之间架设一座桥梁：一方面把现有的知识组织模型迁移到语义网技术环境之中，另一方面为把现有的知识组织系统移植为 RDF 提供一条低成本的迁移路径。

展望未来，SKOS 占据了一个介于非结构化信息的利用与分析、大规模的 informal（非正式）且经由社会中介的信息组织、以及知识的形式化表示之间的位置。通过把图书馆与信息科学领域中知识组织方面积累的经验和智慧，以一种与现有语义网技术（特别是诸如 OWL 的形式化知识表示系统）互为补充的方式，使之在语义网的技术环境中可被访问、可用、可迁移，人们希望 SKOS 将催生许多新的、有价值的应用，并将带来技术和实践两方面新的整合性研究与发展路线。

### 1.2. SKOS 概述

简单知识组织系统是面向叙词表、分类方案、主题标目系统和分类体系等知识组织系统的一个通用数据模型。使用 SKOS，知识组织系统可以**以机器可读数据**的形式表达，然后可以在计算机应用之间交换，并以机器可读的格式发布到 Web 上。

SKOS 数据模型在本规范中被形式化地定义为一个 OWL Full 本体 [OWL-SEMANTICS]。SKOS 数据被表达为 RDF 三元组 [RDF-CONCEPTS]，并可以用任何具体的 RDF 语法（例如 RDF/XML [RDF-XML] 或 Turtle [TURTLE]）编码。关于 SKOS、RDF 与 OWL 之间的关系，详见下一小节。

SKOS 数据模型把知识组织系统视为由一组**概念**（concepts）构成的**概念体系**（concept scheme）。这些 SKOS 概念体系与 SKOS 概念用 URI 标识，使任何人都能从任何语境中无歧义地指称它们，并使它们成为万维网的一部分。参见第 3 章 skos:Concept 类，以了解更多关于标识和描述 SKOS 概念的内容；参见第 4 章 概念体系，以了解更多关于概念体系的内容。

SKOS 概念可以用任意数量的词法（UNICODE）字符串加**标签**（labeled），例如英文"romantic love"或日文"れんあい"，且可以使用任何给定的自然语言，例如英语或日语（此处用平假名书写）。在任一给定语言中，这些标签之一可以被指明为该语言的首选标签（preferred label），其余则为备选标签（alternative labels）。标签还可以是"隐藏的"（hidden），这在知识组织系统经由文本索引被查询的场景中很有用。参见第 5 章 词法标签，以了解更多关于 SKOS 词法标签属性的内容。

SKOS 概念可以被赋予一个或多个**标记**（notations），它们是词法代码，用于在给定概念体系的范围内唯一地标识概念。虽然 URI 是在计算机系统中标识 SKOS 概念的首选手段，但标记为连接到已在使用的其他标识体系（例如图书馆目录中使用的分类代码）提供了桥梁。参见第 6 章 标记，以了解更多关于标记的内容。

SKOS 概念可以用各种类型的注释（notes）加以**文档化**（documented）。SKOS 数据模型提供了一组基本的文档属性，支持范围注释（scope note）、定义（definition）、编辑注释（editorial note）等。这组属性并不追求穷尽无遗，而是提供一个可由第三方扩展的框架，以支持更具体的注释类型。参见第 7 章 文档属性，以了解更多关于注释的内容。

SKOS 概念可以通过语义关系属性**链接**（linked）到其他 SKOS 概念。SKOS 数据模型支持 SKOS 概念之间的层次链接和关联链接。同样，与 SKOS 数据模型的任何部分一样，这些属性可以由第三方扩展，以支持更具体的需求。参见第 8 章 语义关系，以了解更多关于链接 SKOS 概念的内容。

SKOS 概念可以分组为**集合**（collections），集合可以带标签和/或有序。SKOS 数据模型的这一特性旨在为叙词表中的节点标签（node label）以及概念的排序有意义或能提供有用信息的情形提供支持。参见第 9 章 概念集合，以了解更多关于集合的内容。

SKOS 概念可以**映射**（mapped）到其他概念体系中的 SKOS 概念。SKOS 数据模型支持四种基本类型的映射链接：层次型、关联型、近似等价和精确等价。参见第 10 章 映射属性，以了解更多关于映射的内容。

最后，附录 B 定义了 SKOS 的一个可选扩展——SKOS 标签扩展（SKOS eXtension for Labels，SKOS-XL）。SKOS-XL 为标识、描述和链接词法实体提供了更多支持。

### 1.3. SKOS、RDF 与 OWL

SKOS 数据模型的元素是类和属性，数据模型的结构与完整性由这些类和属性的逻辑特征及其相互依赖关系来定义。这或许是 SKOS 最强大同时也最可能造成困惑的方面之一，因为在更高级的应用中，SKOS 还可以与 OWL 并肩使用，以表达和交换关于某个领域的知识。然而，SKOS **不是**一种形式化知识表示语言。

要理解这一区别，可以考虑：形式化本体中显式表达的"知识"是被陈述为公理与事实的集合的。叙词表或分类方案则具有完全不同的性质，并不陈述任何公理或事实。确切地说，叙词表或分类方案是通过自然语言和其他非正式手段来标识和描述一组不同的想法或含义，这些想法或含义有时被方便地称为"概念"。这些"概念"还可以被编排和组织成各种结构，最常见的是层次结构和关联网络。然而，这些结构不具有任何形式语义，既不能被可靠地解释为形式公理，也不能被可靠地解释为关于世界的事实。事实上它们本来就不打算如此，因为它们的作用只是为某个主题领域提供一张方便而直观的"地图"，进而用作组织和查找与该领域相关的对象（例如文档）的辅助工具。

若要以任何形式化的方式把嵌藏在叙词表或分类方案中的"知识"显式化，就需要将该叙词表或分类方案重新工程化（re-engineered）为一个形式化本体。换言之，必须由某人来完成把叙词表或分类方案的结构和思想内容转换为一组形式公理与事实的工作。这种转换工作既耗费智力又耗费时间，因而成本高昂。而把叙词表等按原样用作某个主题领域内导航的非正式的、方便的结构，则可以获益良多。按原样使用它们不需要任何重新工程化，因此成本要低得多。此外，有些 KOS 在设计上就不打算表示其领域的逻辑视图。把这样的 KOS 转换为基于形式逻辑的表示，在实践中可能引入种种变更，其结果可能不再符合原本的设计目的。

不过，OWL 确实提供了一种强大的数据建模语言。因此，我们可以用 OWL 构造一个按原样表示叙词表或分类方案的数据模型。这正是 SKOS 所做的。采用这一途径时，叙词表或分类方案的"概念"在 SKOS 数据模型中被建模为个体（individual），而叙词表或分类方案所给出的关于这些"概念"的非正式描述及其间的链接，则被建模为关于这些个体的事实，而绝不建模为类公理或属性公理。注意，这些是*关于*叙词表或分类方案*本身*的事实，例如"概念 X 的首选标签是 'Y'，且它属于叙词表 Z"；它们**不是**关于某个特定主题领域中世界如何安排的事实，而后者正是形式化本体可能表达的内容。

SKOS 数据进而被表达为 RDF 三元组。下面的 RDF 图（采用 [TURTLE]，参见 1.7.3 节的说明）表达了关于一个叙词表的一些事实。

```
<A> rdf:type skos:Concept ;
  skos:prefLabel "love"@en ;
  skos:altLabel "adoration"@en ;
  skos:broader <B> ;
  skos:inScheme <S> .

<B> rdf:type skos:Concept ;
  skos:prefLabel "emotion"@en ;
  skos:altLabel "feeling"@en ;
  skos:topConceptOf <S> .

<S> rdf:type skos:ConceptScheme ;
  dct:title "My First Thesaurus" ;
  skos:hasTopConcept <B> .
```

这一点对于理解 SKOS 数据模型的形式化定义以及如何在软件系统中实现它至关重要。这一点对于 SKOS 的更高级应用也同样至关重要，尤其是在 SKOS 与 OWL 组合使用、构成形式化/半形式化混合设计的情况下。

然而，从用户的视角来看，形式化知识表示系统与非正式或半形式化的知识组织系统之间的区别可能自然而然地变得模糊。换言之，下图中的 `<A>` 和 `<B>` 是个体（`skos:Concept` 的实例），而 `<C>` 和 `<D>` 是类（`owl:Class` 的实例）——这一区别对用户来说可能并不重要。

```
<A> rdf:type skos:Concept ;
  skos:prefLabel "love"@en ;
  skos:broader <B> .

<B> rdf:type skos:Concept ;
  skos:prefLabel "emotion"@en .

<C> rdf:type owl:Class ;
  rdfs:label "mammals"@en ;
  rdfs:subClassOf <D> .

<D> rdf:type owl:Class ;
  rdfs:label "animals"@en .
```

然而，任何对 SKOS 数据模型有所感知的信息系统，都需要领会这一区别。

SKOS 与 SKOS 标签扩展（SKOS-XL）的 RDF 模式在附录 C SKOS 与 SKOS-XL 命名空间文档中描述。注意，由于某些约束无法在模式中完整表达，该 RDF/XML 文档构成本规范的一个规范性子集。

### 1.4. 一致性与完整性

在 RDF 与 OWL Full 语义之下，RDF 图的形式含义（解释（interpretation））是一个真值 [RDF-SEMANTICS] [OWL-SEMANTICS]，即一个 RDF 图要么被解释为真，要么被解释为假。

一般而言，如果一个 RDF 图不可能为真，则称该图是不一致的（inconsistent）。换言之，若一个 RDF 图包含矛盾，则它是不一致的。

仅使用 RDF 与 RDFS 词汇表，几乎不可能做出相互矛盾的陈述。而当同时使用 OWL 词汇表时，就有很多陈述矛盾的方式，例如考察下面的 RDF 图。

```
<Dog> rdf:type owl:Class .
<Cat> rdf:type owl:Class .
<Dog> owl:disjointWith <Cat> .
<dogcat> rdf:type <Dog> , <Cat> .
```

该图陈述了 `<Dog>` 和 `<Cat>` 都是类，且二者不相交（disjoint），即它们没有任何共同的成员。而 `<dogcat>` 的类型既是 `<Dog>` 又是 `<Cat>` 这一陈述与上述内容矛盾。不存在能够满足该图的 OWL Full 解释，因此该图**不是** OWL Full 一致的。

当 OWL Full 用作知识表示语言时，不一致性这一概念是有用的，因为它揭示本体中所陈述的公理与事实内部的矛盾。通过解决这些不一致，我们可以加深对一个知识领域的认识，得到该领域更好的模型，进而从中得出有趣且有效的推理。

当 OWL Full 用作数据建模（即模式）语言时，不一致性这一概念同样有用，但方式不同。此时我们关心的不是人类知识本身的逻辑一致性，而只是希望形式化地定义一个数据模型，以便能够确定地判断某些给定数据是否契合（即符合）该数据模型。如果数据相对于该数据模型是不一致的，那么数据就不契合。

在此，我们不关心给定数据是否与真实世界相对应，即不关心它们在任何绝对意义上是真是假。我们只关心数据是否契合数据模型，因为特定一类应用内部的互操作性依赖于数据符合一个共同的数据模型。

表达这一观点的另一种方式是借助完整性（integrity）的概念。完整性条件（integrity conditions）是数据模型形式化定义中的一些陈述，用于确定给定数据相对于该数据模型是否一致。例如，"`<Dog>` 和 `<Cat>` 是不相交的类"这一陈述可以看作数据模型上的一个完整性条件。给定这一条件，下面的数据就是不一致的。

```
<dogcat> rdf:type <Dog> , <Cat> .
```

本文档给出的 SKOS 数据模型定义中，包含数量有限的、意图作为完整性条件的陈述。纳入这些完整性条件是为了促进互操作性，其途径是定义在何种情形下数据相对于 SKOS 数据模型**不一致**。这样，就可以实现相应的工具，来检查给定数据是否满足这些完整性条件的部分或全部，进而判断数据是否与 SKOS 数据模型一致。

这些完整性条件是 SKOS 数据模型类与属性形式化定义的组成部分。然而，它们与形式化定义的其他部分分开呈现，因为它们的目的不同。完整性条件主要用于确定给定数据是否与 SKOS 数据模型一致，而数据模型定义中的所有其他陈述**仅**用于支持逻辑推理（另见下一小节）。

SKOS 数据模型的完整性条件的定义方式尽可能地独立于其实现策略。这是因为，查找与 SKOS 数据模型不一致之处的程序可以有多种不同的实现方式。不一致可以使用 OWL 推理器来发现；或者，也可以通过在数据中搜索特定模式来发现某些不一致，或者采用混合策略（例如先用 RDFS 或 OWL 推理器得出推理，再在推理得出的图中搜索模式）。

SKOS 数据模型上的完整性条件比人们可能预期的要少，对于习惯于数据库系统封闭世界的人来说尤其如此。另见下一小节以及下文第 3 至 10 章的注记。

### 1.5. 推理、依赖与开放世界假设

本文档将 SKOS 数据模型定义为一个 OWL Full 本体。SKOS 数据模型本可以用其他方式定义，例如实体-关系模型或 UML 类模型。尽管 OWL Full 作为数据建模语言在许多方面与这些其他建模途径直觉上相似，但存在一个重要的根本区别。

RDF 与 OWL Full 是为数据可能广泛分布的系统（例如 Web）而设计的。随着这样的系统变大，知道系统中所有数据位于何处既不现实也几乎不可能。因此，一般不能假定从这样的系统中获得的数据是完备的。如果某些数据似乎缺失，一般必须假定这些数据*可能*存在于系统中的其他地方。粗略地说，这一假定被称为**开放世界假设**（open world assumption）[OWL-GUIDE]。

这在实践中意味着，对于定义为 OWL Full 本体的数据模型，某些定义可能具有反直觉的含义。从缺失的数据中得不出任何结论，删除某些东西也永远不会使剩余数据变得不一致。下文第 8 章中 `skos:semanticRelation` 的定义就是一个例证。属性 `skos:semanticRelation` 被定义为定义域和值域均为 `skos:Concept`。这些定义域和值域定义授权了**推理**（inferences）。考察下面的图。

```
<A> skos:semanticRelation <B>.
```

在这种情况下，上面的图蕴涵（entail）下面的图。

```
<A> rdf:type skos:Concept .
<B> rdf:type skos:Concept .
```

因此，我们不需要在此显式陈述 `<A>` 和 `<B>` 是 `skos:Concept` 的实例，因为这些陈述已被 `skos:semanticRelation` 的定义所蕴涵。

在 SKOS 数据模型中，大多数定义陈述**不是**完整性条件，而是数据模型不同元素之间的逻辑依赖陈述，这些陈述（在开放世界假设之下）授权了若干简单的推理。下文第 7 章中关于 `skos:broader` 与 `skos:narrower` 是互逆属性的陈述就是一个例证。该陈述意味着

```
<A> skos:narrower <B> .
```

蕴涵

```
<B> skos:broader <A> .
```

这两个图单独而言都与 SKOS 数据模型一致。

叙词表和分类方案等知识组织系统被应用于广泛的场景，而一个单独的知识组织系统可以在许多不同的信息系统中使用。通过把 SKOS 数据模型定义为 OWL Full 本体，语义网就可以用作发布、交换、共享和链接涉及这些知识组织系统的数据的媒介。基于这一理由，基于 OWL Full 作为数据建模语言的表达能力，以及把叙词表、分类方案等与形式化本体并肩使用的可能性，SKOS 数据模型采用了 OWL Full 来定义。因此，开放世界假设是 SKOS 数据模型的一个根本前提，阅读本文档时应当时刻牢记。另见 [RDF-PRIMER] 与 [OWL-GUIDE]。

### 1.6. 设计理由

如上所述，知识组织系统的概念涵盖范围极广的各种制品。因此，SKOS 模式存在过度承诺（overcommitment）的风险，而过度承诺可能妨碍 SKOS 在某些应用中的使用。为了缓解这一问题，凡是对是否纳入某个形式化约束存有疑义的场合（例如关于 `skos:hasTopConcept` 的讨论），该约束均未被形式化地陈述。在某些情形下，虽然没有陈述形式化约束，但给出了使用惯例的建议。需要更受控行为的应用可以定义 SKOS 词汇表的扩展。另见 [SKOS-PRIMER]。

### 1.7. 如何阅读本文档

本文档将简单知识组织系统数据模型形式化地定义为一个 OWL Full 本体。SKOS 数据模型的元素是 OWL 类和属性，并为每一个类和属性提供了一个统一资源标识符（URI），使它们可以在 Web 中被无歧义地使用。这一组 URI 就是 SKOS 词汇表。

完整的 SKOS 词汇表在第 2 章给出。第 3 至 10 章随后形式化地定义 SKOS 数据模型。数据模型的定义划分为若干章纯粹是为了方便。第 3 至 10 章的每一章都遵循一个共同的布局：

- **导言（Preamble）**——以非正式的方式引入本章涵盖的主要思想。
- **词汇表（Vocabulary）**——给出本章所定义的 SKOS 词汇表中的 URI。
- **类与属性定义（Class & Property Definitions）**——形式化地定义这些 URI 所指称的类和属性的逻辑特征及相互依赖关系。
- **完整性条件（Integrity Conditions）**——如果存在完整性条件，则在此给出。
- **示例（Examples）**——给出一些典型的示例，既有与 SKOS 数据模型**一致**的数据，也有（在适当之处）与 SKOS 数据模型**不一致**的数据。
- **注记（Notes）**——给出进一步的注记和讨论。

#### 1.7.1. 形式化定义

本文档中陈述的大多数类和属性定义以及完整性条件，都可以用 RDF、RDFS 和 OWL 词汇表表示为 RDF 三元组。然而，有少量定义做不到这一点，其原因要么是 OWL Full 表达能力的限制，要么是某些类缺少标准 URI。为了提高本文档的整体可读性，形式化定义与完整性条件全文采用散文式陈述，而不混合使用 RDF 三元组和其他表示法。

这种散文式陈述的风格大体遵循 [RDFS] 所用的风格，对于具备 RDF 和 OWL 基本工作知识的读者应当是清楚的。

例如，"`ex:Person` 是 `owl:Class` 的一个实例"意味着

```
ex:Person rdf:type owl:Class .
```

"`ex:hasParent` 和 `ex:hasMother` 各自是 `owl:ObjectProperty` 的实例"意味着：

```
ex:hasParent rdf:type owl:ObjectProperty .
ex:hasMother rdf:type owl:ObjectProperty .
```

"`ex:hasMother` 是 `ex:hasParent` 的子属性"意味着

```
ex:hasMother rdfs:subPropertyOf ex:hasParent .
```

"`ex:hasParent` 的 `rdfs:range` 是类 `ex:Person`"意味着：

```
ex:hasParent rdfs:range ex:Person .
```

当 SKOS 数据模型的某些形式化方面无法用 RDF、RDFS 或 OWL 词汇表表示为 RDF 三元组时，对于具备 RDF 与 OWL 语义基本理解的读者而言，这些陈述如何转换为对 RDF 词汇表解释的形式化条件应当是清楚的（例如，取自第 5 章的"一个资源在每个语言标签下具有不多于一个 `skos:prefLabel` 的取值"，意味着对任意资源 x，集合 { y | <x,y> ∈ IEXT(I(`skos:prefLabel`)) } 中没有两个成员共享相同的语言标签，其中 I 和 IEXT 是 [RDF-SEMANTICS] 中定义的函数）。

#### 1.7.2. URI 缩写

本文档正文中引用完整 URI 时使用等宽字体，两端加尖括号，例如 `<http://example.org/ns/example>`。相对 URI 的引用方式相同，并相对于基 URI `<http://example.org/ns/>`，例如 `<example>` 与 `<http://example.org/ns/example>` 是同一个 URI。

本文档正文中还以缩写形式引用 URI。缩写 URI 以等宽字体引用，不加尖括号，并应使用下表的缩写表来展开。

表 1. URI 缩写

| URI | 缩写 |
| --- | --- |
| **http://www.w3.org/2004/02/skos/core#** | **skos:** |
| http://www.w3.org/1999/02/22-rdf-syntax-ns# | rdf: |
| http://www.w3.org/2000/01/rdf-schema# | rdfs: |
| http://www.w3.org/2002/07/owl# | owl: |

因此，例如 `skos:Concept` 是 `<http://www.w3.org/2004/02/skos/core#Concept>` 的缩写。

#### 1.7.3. 示例

RDF 图的示例采用 Terse RDF Triple 语言（Turtle）[TURTLE] 给出。所有示例都假定其前面有以下前缀和 URI 基址指令：

```
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .  
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .  
@base <http://example.org/ns/> .
```

因此，下面给出的示例

| 示例 1 |
| --- |
| <MyConcept> rdf:type skos:Concept . |

等价于下面的 Turtle 文档

```
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .  
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .  
@base <http://example.org/ns/> .
    
<MyConcept> rdf:type skos:Concept .
```

它等价于下面的 RDF/XML 文档 [RDF-XML]

```
<?xml version="1.0" encoding="UTF-8"?>
<rdf:RDF   
     xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"   
    xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"   
    xmlns:skos="http://www.w3.org/2004/02/skos/core#"  
    xmlns:owl="http://www.w3.org/2002/07/owl#"  
    xml:base="http://example.org/ns/">
    
    <skos:Concept rdf:about="MyConcept"/>
    
</rdf:RDF>
```

它等价于下面的 N-TRIPLES 文档 [NTRIPLES]

```
<http://example.org/ns/MyConcept> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://www.w3.org/2004/02/skos/core#Concept> .
```

注意 Turtle 中 ";" 和 "," 字符的用法，用于缩写具有相同主语或谓语的多条三元组。有些示例还使用了 Turtle 语法"(...)"来表示一个 RDF 集合（RDF Collection）。

### 1.8. 一致性

本规范未定义形式化的一致性概念。

然而，如果一个 RDF 图与 SKOS 数据模型（按本文档下文的形式化定义）合在一起会导致逻辑矛盾，则该 RDF 图与 SKOS 数据模型**不一致**。

当使用 URI 来标识 `skos:Concept`、`skos:ConceptScheme`、`skos:Collection` 或 `skosxl:Label` 类型的资源时，本规范**不**要求在 Web 上解引用（dereference）这些 URI 时表现出特定行为 [WEBARCH]。不过，强烈建议 SKOS 数据的发布者遵循 [COOLURIS] 和 [RECIPES] 给出的指南。

---

## 2. SKOS 命名空间与词汇表

SKOS 命名空间 URI 为：

- **http://www.w3.org/2004/02/skos/core#**

SKOS 词汇表是一组 URI，给出在下表的左列。

表 1. SKOS 词汇表

| URI | 定义 |
| --- | --- |
| skos:Concept | 第 3 章 skos:Concept 类 |
| skos:ConceptScheme | 第 4 章 概念体系 |
| skos:inScheme | 第 4 章 概念体系 |
| skos:hasTopConcept | 第 4 章 概念体系 |
| skos:topConceptOf | 第 4 章 概念体系 |
| skos:altLabel | 第 5 章 词法标签 |
| skos:hiddenLabel | 第 5 章 词法标签 |
| skos:prefLabel | 第 5 章 词法标签 |
| skos:notation | 第 6 章 标记 |
| skos:changeNote | 第 7 章 文档属性 |
| skos:definition | 第 7 章 文档属性 |
| skos:editorialNote | 第 7 章 文档属性 |
| skos:example | 第 7 章 文档属性 |
| skos:historyNote | 第 7 章 文档属性 |
| skos:note | 第 7 章 文档属性 |
| skos:scopeNote | 第 7 章 文档属性 |
| skos:broader | 第 8 章 语义关系 |
| skos:broaderTransitive | 第 8 章 语义关系 |
| skos:narrower | 第 8 章 语义关系 |
| skos:narrowerTransitive | 第 8 章 语义关系 |
| skos:related | 第 8 章 语义关系 |
| skos:semanticRelation | 第 8 章 语义关系 |
| skos:Collection | 第 9 章 概念集合 |
| skos:OrderedCollection | 第 9 章 概念集合 |
| skos:member | 第 9 章 概念集合 |
| skos:memberList | 第 9 章 概念集合 |
| skos:broadMatch | 第 10 章 映射属性 |
| skos:closeMatch | 第 10 章 映射属性 |
| skos:exactMatch | 第 10 章 映射属性 |
| skos:mappingRelation | 第 10 章 映射属性 |
| skos:narrowMatch | 第 10 章 映射属性 |
| skos:relatedMatch | 第 10 章 映射属性 |

SKOS 词汇表中的所有 URI 均由一个局部名（例如 "prefLabel"）追加到 SKOS 命名空间 URI 之后构成。

另见附录 B 中的 SKOS 概览以及快速访问面板。

---

## 3. skos:Concept 类

### 3.1. 导言

类 `skos:Concept` 是 SKOS 概念的类。

一个 SKOS 概念可以被视为一个想法或观念，一个思维单元（unit of thought）。然而，什么构成一个思维单元是主观的，此定义只是提示性的，而非限制性的。

SKOS 概念这一概念在描述知识组织系统的概念结构或思想结构时很有用，在指称某个 KOS 中确立的具体想法或含义时也很有用。

注意，由于 SKOS 的设计定位是表示叙词表和分类方案等半形式化 KOS 的载体，因此该类的形式化定义中内置了一定程度的灵活性。

关于标识和描述 SKOS 概念的更多示例，参见 [SKOS-PRIMER]。

### 3.2. 词汇表

|  |
| --- |
| `skos:Concept` |

### 3.3. 类与属性定义

|  |  |
| --- | --- |
| S1 | `skos:Concept` 是 `owl:Class` 的一个实例。 |

### 3.4. 示例

下面的图陈述 `<MyConcept>` 是一个 SKOS 概念（即 `skos:Concept` 的一个实例）。

| 示例 2（一致） |
| --- |
| <MyConcept> rdf:type skos:Concept . |

### 3.5. 注记

#### 3.5.1. SKOS 概念、OWL 类与 OWL 属性

除了断言 `skos:Concept` 是 `owl:Class` 的一个实例之外，本规范**不**就 SKOS 概念的类与 OWL 类的类之间的形式化关系做出任何附加陈述。做出**不**陈述这一决定，是为了让应用可以自由探索将 SKOS 与 OWL 组合使用的不同设计模式。

在下面的示例图中，`<MyConcept>` 既是 `skos:Concept` 的实例，**又**是 `owl:Class` 的实例。

| 示例 3（一致） |
| --- |
| <MyConcept> rdf:type skos:Concept , owl:Class . |

此示例与 SKOS 数据模型**一致**。

类似地，本规范**不**就 SKOS 概念的类与 OWL 属性的类之间的形式化关系做出任何陈述。

在下面的示例图中，`<MyConcept>` 既是 `skos:Concept` 的实例，**又**是 `owl:ObjectProperty` 的实例。

| 示例 4（一致） |
| --- |
| <MyConcept> rdf:type skos:Concept , owl:ObjectProperty . |

此示例与 SKOS 数据模型**一致**。

---

## 4. 概念体系

### 4.1. 导言

一个 SKOS 概念体系可以被视为一个或多个 SKOS 概念的聚合。这些概念之间的语义关系（链接）也可以被视为概念体系的一部分。然而，此定义是提示性的而非限制性的，下文陈述的形式化数据模型具有一定的灵活性。

概念体系这一概念在处理来自未知来源的数据时，以及在处理描述两个或更多不同知识组织系统的数据时，很有用。

关于标识和描述概念体系的更多示例，参见 [SKOS-PRIMER]。

### 4.2. 词汇表

|  |
| --- |
| `skos:ConceptScheme` |
| `skos:inScheme` |
| `skos:hasTopConcept` |
| `skos:topConceptOf` |

### 4.3. 类与属性定义

|  |  |
| --- | --- |
| S2 | `skos:ConceptScheme` 是 `owl:Class` 的一个实例。 |
| S3 | `skos:inScheme`、`skos:hasTopConcept` 和 `skos:topConceptOf` 各自是 `owl:ObjectProperty` 的实例。 |
| S4 | `skos:inScheme` 的 `rdfs:range` 是类 `skos:ConceptScheme`。 |
| S5 | `skos:hasTopConcept` 的 `rdfs:domain` 是类 `skos:ConceptScheme`。 |
| S6 | `skos:hasTopConcept` 的 `rdfs:range` 是类 `skos:Concept`。 |
| S7 | `skos:topConceptOf` 是 `skos:inScheme` 的子属性。 |
| S8 | `skos:topConceptOf` `owl:inverseOf` 属性 `skos:hasTopConcept`。 |

### 4.4. 完整性条件

|  |  |
| --- | --- |
| S9 | `skos:ConceptScheme` 与 `skos:Concept` 不相交。 |

### 4.5. 示例

下面的图描述了一个包含两个 SKOS 概念的概念体系，其中一个概念是该体系中的顶层概念。

| 示例 5（一致） |
| --- |
| <MyScheme> rdf:type skos:ConceptScheme ;     skos:hasTopConcept <MyConcept> .     <MyConcept> skos:topConceptOf <MyScheme> .     <AnotherConcept> skos:inScheme <MyScheme> . |

### 4.6. 注记

#### 4.6.1. 封闭系统与开放系统

单个 SKOS 概念体系这一概念**大致**对应于单部叙词表、单个分类方案、单个主题标目系统或其他单个知识组织系统的概念。

然而，在当前大多数信息系统中，叙词表或分类方案被当作**封闭系统**（closed system）对待——在该系统内定义的概念单位不能参与其他系统（尽管它们可以*映射*到其他系统中的单位）。

虽然 SKOS 也采取类似的取向，但**没有任何**条件阻止一个 SKOS 概念参与零个、一个或多个概念体系。

因此，例如在下面的图中，SKOS 概念 `<MyConcept>` 参与了两个不同的概念体系——这与 SKOS 数据模型**一致**。

| 示例 6（一致） |
| --- |
| <MyScheme> rdf:type skos:ConceptScheme .     <AnotherScheme> rdf:type skos:ConceptScheme ;     owl:differentFrom <MyScheme> .     <MyConcept> skos:inScheme <MyScheme> , <AnotherScheme> . |

这种灵活性是可取的，因为例如它允许通过把两个或更多现有概念体系链接在一起来描述新的概念体系。

另外注意，没有任何办法封闭一个概念体系的边界。也就是说，虽然可以用 `skos:inScheme` 说 SKOS 概念 X、Y 和 Z 参与概念体系 A，但没有办法说**只有** X、Y 和 Z 参与 A。

因此，虽然 SKOS 可以用来**描述**一个概念体系，但 SKOS 不提供任何机制来完全**定义**一个概念体系。

#### 4.6.2. SKOS 概念体系与 OWL 本体

本规范**不**就 SKOS 概念体系的类与 OWL 本体的类之间的形式化关系做出任何陈述。做出**不**陈述这一决定，是为了允许探索把 SKOS 与 OWL 组合使用的不同设计模式 [OWL-GUIDE]。

在下面的示例图中，`<MyScheme>` 既是 SKOS 概念体系，又是 OWL 本体。这与 SKOS 数据模型**一致**。

| 示例 7（一致） |
| --- |
| <MyScheme> rdf:type skos:ConceptScheme , owl:Ontology .     <MyConcept> skos:inScheme <MyScheme> . |

#### 4.6.3. 顶层概念与语义关系

按照惯例，属性 `skos:hasTopConcept` 用于把概念体系链接到在该体系的层次关系中处于最顶端的 SKOS 概念。然而，没有任何完整性条件强制执行这一惯例。因此，下图虽然没有严格遵循 `skos:hasTopConcept` 的使用惯例，但仍然与 SKOS 数据模型**一致**。

| 示例 8（一致） |
| --- |
| <MyScheme> skos:hasTopConcept <MyConcept> .  <MyConcept> skos:broader <AnotherConcept> .  <AnotherConcept> skos:inScheme <MyScheme> . |

应用可以拒绝此类数据，但并不被要求这样做。

#### 4.6.4. 体系包含与语义关系

两个 SKOS 概念之间的链接**并不**蕴涵包含于同一概念体系之中。下面的示例说明了这一点。

| 示例 9（非蕴涵） |
| --- |
| <A> skos:narrower <B> .  <A> skos:inScheme <MyScheme> .  **不蕴涵**  <B> skos:inScheme <MyScheme> . |

另见下文第 8 章。

#### 4.6.5. skos:inScheme 的定义域

注意，属性 `skos:inScheme` **未陈述任何定义域**，即其定义域实际上是全部资源的类（`rdfs:Resource`）。做出不陈述任何定义域的决定是为了提供一定的灵活性，使 SKOS 的扩展能够定义新的资源类，同时仍可使用 `skos:inScheme` 把它们链接到 `skos:ConceptScheme`。另见下文示例 82。

---

## 5. 词法标签

### 5.1. 导言

词法标签（lexical label）是一个 UNICODE 字符串，例如 "romantic love" 或 "れんあい"，并属于某个给定的自然语言，例如英语或日语（此处以平假名书写）。

简单知识组织系统提供了一些基本词汇，用于把词法标签与任意类型的资源相关联。特别地，SKOS 能够区分任意给定资源的首选、备选和"隐藏"词法标签。

首选标签和备选标签在生成或创建知识组织系统的人类可读表示时很有用。这些标签为 SKOS 概念的含义提供了最强的线索。

隐藏标签在用户通过基于文本的检索功能与知识组织系统交互时很有用。例如，用户在试图找到相关概念时可能输入拼写错误的词。如果拼写错误的查询能够与某个隐藏标签匹配，用户就能找到相关概念，而该隐藏标签在其他情况下不会展示给用户（从而不会助长进一步的错误）。

在形式上，词法标签是一个 RDF 简单字面量（plain literal）[RDF-CONCEPTS]。RDF 简单字面量由一个词法形式（lexical form，即一个 UNICODE 字符串）和一个可选的语言标签（language tag，即一个符合 [BCP47] 所定义语法的字符串）组成。

关于为 SKOS 概念加标签的更多示例，参见 [SKOS-PRIMER]。请特别注意：下面的示例仅用于说明 SKOS 数据模型的一般特征，**并不**必然表明提供带不同语言标签的标签的最佳实践。SKOS 参考旨在确立一个适用于多种情形的数据模型，然后可由面向更具体情形的使用惯例加以细化和/或约束。针对具体应用和具体语言、关于标签与语言标签的使用惯例不在 SKOS 参考的范围之内。

### 5.2. 词汇表

|  |
| --- |
| `skos:prefLabel` |
| `skos:altLabel` |
| `skos:hiddenLabel` |

### 5.3. 类与属性定义

|  |  |
| --- | --- |
| S10 | `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 各自是 `owl:AnnotationProperty` 的实例。 |
| S11 | `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 各自是 `rdfs:label` 的子属性。 |
| S12 | `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 各自的 `rdfs:range` 是 RDF 简单字面量的类。 |

### 5.4. 完整性条件

|  |  |
| --- | --- |
| S13 | `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 两两不相交（pairwise disjoint properties）。 |
| S14 | 一个资源在每个语言标签下具有不多于一个 `skos:prefLabel` 的取值。 |

### 5.5. 示例

下面的图是**一致的**，展示了以两种不同语言（法语和英语）提供词法标签的情形。

| 示例 10（一致） |
| --- |
| <MyResource>     skos:prefLabel "animals"@en ;     skos:altLabel "fauna"@en ;     skos:hiddenLabel "aminals"@en ;     skos:prefLabel "animaux"@fr ;     skos:altLabel "faune"@fr . |

下面的图是**一致的**，展示了以四种不同变体提供词法标签的情形（日语以汉字、平假名、片假名或拉丁字母（罗马字）书写）。

| 示例 11（一致） |
| --- |
| <AnotherResource>     skos:prefLabel "東"@ja-Hani ;     skos:prefLabel "ひがし"@ja-Hira ;     skos:altLabel "あずま"@ja-Hira ;     skos:prefLabel "ヒガシ"@ja-Kana ;     skos:altLabel "アズマ"@ja-Kana ;     skos:prefLabel "higashi"@ja-Latn ;     skos:altLabel "azuma"@ja-Latn . |

下面的图与 SKOS 数据模型**不一致**，因为以同一语言标签给出了两个不同的首选词法标签。

| 示例 12（不一致） |
| --- |
| <Love> skos:prefLabel "love"@en ; skos:prefLabel "adoration"@en . |

下面的图与 SKOS 数据模型**不一致**，因为首选词法标签与备选词法标签之间存在冲突（clash）。

| 示例 13（不一致） |
| --- |
| <Love> skos:prefLabel "love"@en ; skos:altLabel "love"@en . |

下面的图与 SKOS 数据模型**不一致**，因为备选词法标签与隐藏词法标签之间存在冲突。

| 示例 14（不一致） |
| --- |
| <Love> skos:altLabel "love"@en ; skos:hiddenLabel "love"@en . |

下面的图与 SKOS 数据模型**不一致**，因为首选词法标签与隐藏词法标签之间存在冲突。

| 示例 15（不一致） |
| --- |
| <Love> skos:prefLabel "love"@en ; skos:hiddenLabel "love"@en . |

### 5.6. 注记

#### 5.6.1. SKOS 词法标签属性的定义域

注意，`skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` **未陈述任何定义域**。因此，这些属性的有效定义域是全部资源的类（`rdfs:Resource`）。

因此，使用属性 `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 为**任意类型的资源**加标签，都与 SKOS 数据模型**一致**。

在下面的示例图中，`skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 被用来为一个类型为 `owl:Class` 的资源加标签——这与 SKOS 数据模型**一致**。

| 示例 16（一致） |
| --- |
| <MyClass> rdf:type owl:Class ;     skos:prefLabel "animals"@en ;     skos:altLabel "fauna"@en ;     skos:hiddenLabel "aminals"@en ;     skos:prefLabel "animaux"@fr ;     skos:altLabel "faune"@fr . |

#### 5.6.2. SKOS 词法标签属性的值域

注意，`skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 的值域是 RDF 简单字面量的类 [RDF-CONCEPTS]。

按照惯例，当谓语为 `skos:prefLabel`、`skos:altLabel` 或 `skos:hiddenLabel` 之一时，RDF 简单字面量总是用于三元组的宾语位置。如果某个图**不**遵循这一使用惯例，应用可以拒绝此类数据，但并不被要求这样做。另见下面的注记。

#### 5.6.3. 定义标签关系

有些应用需要与标签相关的附加功能，例如允许描述这些标签，或在标签之间定义附加的关系（例如首字母缩略词）。这可以通过用 URI 来标识标签而实现。附录 A 中定义的 SKOS 标签扩展为此提供了支持。

#### 5.6.4. 有备选标签而无首选标签

在下面的图中，一个资源有两个备选词法标签，但没有首选词法标签。这与 SKOS 数据模型**一致**，且数据模型不产生任何附加的蕴涵。然而，注意许多应用会要求有首选词法标签，以便生成最优的人类可读显示。

| 示例 17（一致） |
| --- |
| <Love> skos:altLabel "adoration"@en , "desire"@en . |

#### 5.6.5. 标签与语言标签

[BCP47] 定义了用于标识语言的标签。注意，"en"、"en-GB"、"en-US" 是三个不同的语言标签，分别用于英语、英式英语和美式英语。类似地，"ja"、"ja-Hani"、"ja-Hira"、"ja-Kana" 和 "ja-Latn" 是五个不同的语言标签，分别用于日语、以汉字书写的日语、以平假名书写的日语、以片假名书写的日语、以拉丁字母（罗马字）书写的日语。

下面的图与 SKOS 数据模型**一致**，因为 "en"、"en-US" 和 "en-GB" 是不同的语言标签。

| 示例 18（一致） |
| --- |
| <Colour> skos:prefLabel "color"@en , "color"@en-US , "colour"@en-GB . |

在下面的图中，各词法标签属性之间没有冲突，这同样是因为 "en" 与 "en-GB" 是不同的语言标签，因此该图与 SKOS 数据模型**一致**。

| 示例 19（一致） |
| --- |
| <Love> skos:prefLabel "love"@en ; skos:altLabel "love"@en-GB . |

但请注意，正如上文 5.1 节所述，这些示例仅用于说明 SKOS 数据模型的一般特征，**并不**必然表明提供带不同语言标签的标签的最佳实践。针对具体应用和具体语言、关于标签与语言标签的使用惯例不在 SKOS 参考的范围之内。

建议应用在将某一给定语言的标签请求与 SKOS 概念体系所提供的、带相关语言标签的标签进行匹配时，采用某种方式，例如实现 [BCP 47] 定义的 "lookup" 算法。以这种方式执行匹配的应用，既不要求以所有可能的语言变体（其数量可能很多）提供标签，也与那些仅提供在给定语言或语言集合中词法形式互不相同的标签的 SKOS 概念体系相兼容。

---

## 6. 标记

### 6.1. 导言

标记（notation）是一个字符串，例如 "T58.5" 或 "303.4833"，用于在给定概念体系的范围内唯一地标识一个概念。

标记不同于词法标签之处在于：标记通常无法被识别为任何自然语言中的词或词序列。

本节定义 `skos:notation` 属性。此属性用于将一个标记赋值为带类型字面量（typed literal）[RDF-CONCEPTS]。

### 6.2. 词汇表

|  |
| --- |
| `skos:notation` |

### 6.3. 类与属性定义

|  |  |
| --- | --- |
| S15 | `skos:notation` 是 `owl:DatatypeProperty` 的一个实例。 |

### 6.4. 示例

下面的示例展示了一个资源 `<http://example.com/ns/MyConcept>`，其标记的词法形式为 UNICODE 字符串 "303.4833"，数据类型由 URI `<http://example.com/ns/MyNotationDatatype>` 指称。

| 示例 20（一致） |
| --- |
| <MyConcept> skos:notation "303.4833"^^<MyNotationDatatype> . |

### 6.5. 注记

#### 6.5.1. 标记、带类型字面量与数据类型

带类型字面量（typed literal）是一个 UNICODE 字符串加上一个数据类型 URI [RDF-CONCEPTS]。

带类型字面量通常用于表示整数、浮点数和日期等值，XML Schema 规范 [XML-SCHEMA] 预定义了许多数据类型，如 `xs:integer`、`xs:float` 和 `xs:date`。

对于其他情形，可以定义新的数据类型，这通常称为"用户自定义数据类型"（user-defined datatypes）[SWBP-DATATYPES]。

按照惯例，属性 `skos:notation` 仅在三元组的宾语位置上与带类型字面量一起使用，其中数据类型 URI 指称一个对应于特定标记系统或分类代码系统的用户自定义数据类型。

在许多情形下，仅仅为某个特定的标记系统造一个数据类型 URI，并通过一份描述该标记如何构造和/或允许哪些词法形式的文档非正式地定义该数据类型，可能就足够了。然而，注意也可以通过 XML Schema 语言更形式化地至少定义数据类型的词法空间，参见 [SWBP-DATATYPES] 第 2 节。用户应当了解，工具对数据类型的支持可能存在差异。不过，正如 [OWL-REFERENCE] 第 6.3 节所讨论的那样，工具至少应当把词法相同的字面量视为相等。

#### 6.5.2. 多个标记

`skos:notation` 属性的基数没有约束。一个概念可以具有零个、一个或多个标记。

当一个概念具有多于一个标记时，这些标记可能来自同一标记系统或不同的标记系统。在标记来自不同系统的情况下，可以使用不同的数据类型来表明这一点。为来自同一标记系统（即具有同一数据类型 URI）的多个标记赋值并非通常做法。

#### 6.5.3. 概念体系中标记的唯一性

按照惯例，同一概念体系中的任何两个概念都不会被赋予相同的标记。如果出现这种情况，就不可能用标记来唯一地指称一个概念（即该标记将变得有歧义）。

#### 6.5.4. 标记与首选标签

对 `skos:notation` 与 `skos:prefLabel` 的组合使用没有约束。在下面的示例中，同一字符串既被作为标记的词法形式给出，又被作为首选标签的词法形式给出。

| 示例 21（一致） |
| --- |
| <Potassium>     skos:prefLabel "K"@en ;    skos:notation "K"^^<ChemicalSymbolNotation> . |

带类型字面量由一个字符串和一个数据类型 URI 组成。按照惯例，`skos:notation` 仅在三元组的宾语位置上与**带类型字面量**一起使用。

简单字面量由一个字符串和一个语言标签组成。按照惯例，`skos:prefLabel`（以及 `skos:altLabel` 和 `skos:hiddenLabel`）仅在三元组的宾语位置上与**简单字面量**一起使用。

不存在同时具有语言标签和数据类型 URI 的 RDF 字面量，即带类型字面量不具有语言标签，简单字面量不具有数据类型 URI。

#### 6.5.5. skos:notation 的定义域

注意，`skos:notation` **未陈述任何定义域**。因此，其有效定义域是全部资源的类（`rdfs:Resource`）。因此，将 `skos:notation` 用于任意类型的资源都与 SKOS 数据模型一致。

---

## 7. 文档属性（注释属性）

### 7.1. 导言

注释（notes）用于提供与 SKOS 概念相关的信息。对此信息的性质没有任何限制，例如它可以是纯文本、超文本或图像；它可以是定义、关于概念范围的信息、编辑信息或任何其他类型的信息。

SKOS 中有七个用于把注释与概念相关联的属性，在本节中形式化地定义。关于每个 SKOS 文档属性推荐用法的更多信息，参见 [SKOS-PRIMER]。

这七个属性并不打算覆盖每一种情形，而是要在一些最常见的情形中有用，并提供一组扩展点，用于定义更具体的注释类型。关于扩展 SKOS 的推荐最佳实践的更多信息，参见 [SKOS-PRIMER]。

[SKOS-PRIMER] 为 SKOS 文档属性推荐了三种不同的使用模式——"作为 RDF 字面量的文档（documentation as an RDF literal）"、"作为相关资源描述的文档（documentation as a related resource description）"和"作为文档引用的文档（documentation as a document reference）"。本节定义的数据模型旨在兼容这三种设计模式。

### 7.2. 词汇表

|  |
| --- |
| `skos:note` |
| `skos:changeNote` |
| `skos:definition` |
| `skos:editorialNote` |
| `skos:example` |
| `skos:historyNote` |
| `skos:scopeNote` |

### 7.3. 类与属性定义

|  |  |
| --- | --- |
| S16 | `skos:note`、`skos:changeNote`、`skos:definition`、`skos:editorialNote`、`skos:example`、`skos:historyNote` 和 `skos:scopeNote` 各自是 `owl:AnnotationProperty` 的实例。 |
| S17 | `skos:changeNote`、`skos:definition`、`skos:editorialNote`、`skos:example`、`skos:historyNote` 和 `skos:scopeNote` 各自是 `skos:note` 的子属性。 |

### 7.4. 示例

下面的图给出了"作为 RDF 字面量的文档"模式的一个示例。

| 示例 22（一致） |
| --- |
| <MyResource> skos:note "this is a note"@en . |

下面的图给出了"作为文档引用的文档"模式的一个示例。

| 示例 23（一致） |
| --- |
| <MyResource> skos:note <MyNote> . |

### 7.5. 注记

#### 7.5.1. SKOS 文档属性的定义域

注意，SKOS 文档属性**未陈述任何定义域**。因此，这些属性的有效定义域是全部资源的类（`rdfs:Resource`）。因此，使用 SKOS 文档属性为**任意类型的资源**提供信息，都与 SKOS 数据模型一致。

在下面的示例图中，`skos:definition` 被用于为一个类型为 `owl:Class` 的资源提供纯文本定义——这与 SKOS 数据模型一致。

| 示例 24（一致） |
| --- |
| <Protein> rdf:type owl:Class ;    skos:definition """A physical entity consisting of a sequence of amino-acids; a protein monomer; a single polypeptide chain. An example is the EGFR protein."""@en . |

#### 7.5.2. SKOS 文档属性的值域

注意，SKOS 文档属性未陈述任何值域，因此这些属性的值域实际上是全部资源的类（`rdfs:Resource`）。在 RDF 与 OWL Full 语义之下，一切都是资源，包括 RDF 简单字面量。

---

## 8. 语义关系

### 8.1. 导言

SKOS 语义关系（semantic relations）是 SKOS 概念之间的链接，且该链接内在于被链接概念的含义之中。

简单知识组织系统区分两种基本的语义关系类别：**层次型**（hierarchical）和**关联型**（associative）。两个概念之间的层次链接表明其中一个在某种意义上比另一个（"较窄的"，narrower）更宽泛（"更宽的"，broader）。两个概念之间的关联链接表明二者在本质上"相关"，但其中任何一个在任何意义上都**不**比另一个更宽泛。

属性 `skos:broader` 和 `skos:narrower` 用于断言两个 SKOS 概念之间的直接层次链接。三元组 `<A> skos:broader <B>` 断言 `<B>`（三元组的宾语）是比 `<A>`（三元组的主语）更宽的概念。类似地，三元组 `<C> skos:narrower <D>` 断言 `<D>`（三元组的宾语）是比 `<C>`（三元组的主语）更窄的概念。

按照惯例，`skos:broader` 和 `skos:narrower` **仅**用于断言两个 SKOS 概念之间的**直接**（即紧邻的）层次链接。这为应用提供了一种方便且可靠的方式来访问任意给定概念的直接更宽和直接更窄链接。注意，为支持这一使用惯例，属性 `skos:broader` 和 `skos:narrower` **未被**声明为传递属性。

有些应用需要同时使用概念之间的**直接和间接**层次链接，例如通过查询扩展来改善查全率（recall）。为此，提供了属性 `skos:broaderTransitive` 和 `skos:narrowerTransitive`。三元组 `<A> skos:broaderTransitive <B>` 表示一条直接或间接的层次链接，其中 `<B>` 是 `<A>` 的更宽的"祖先"。类似地，三元组 `<C> skos:narrowerTransitive <D>` 表示一条直接或间接的层次链接，其中 `<D>` 是 `<C>` 的更窄的"后代"。

按照惯例，属性 `skos:broaderTransitive` 和 `skos:narrowerTransitive` **不被**用于做出断言。相反，这些属性用于推断层次链接的传递闭包，进而可用于访问概念之间的直接或间接层次链接。

属性 `skos:related` 用于断言两个 SKOS 概念之间的关联链接。

关于陈述层次链接和关联链接的更多示例，参见 [SKOS-PRIMER]。

### 8.2. 词汇表

|  |
| --- |
| `skos:semanticRelation` |
| `skos:broader` |
| `skos:narrower` |
| `skos:related` |
| `skos:broaderTransitive` |
| `skos:narrowerTransitive` |

### 8.3. 类与属性定义

|  |  |
| --- | --- |
| S18 | `skos:semanticRelation`、`skos:broader`、`skos:narrower`、`skos:related`、`skos:broaderTransitive` 和 `skos:narrowerTransitive` 各自是 `owl:ObjectProperty` 的实例。 |
| S19 | `skos:semanticRelation` 的 `rdfs:domain` 是类 `skos:Concept`。 |
| S20 | `skos:semanticRelation` 的 `rdfs:range` 是类 `skos:Concept`。 |
| S21 | `skos:broaderTransitive`、`skos:narrowerTransitive` 和 `skos:related` 各自是 `skos:semanticRelation` 的子属性。 |
| S22 | `skos:broader` 是 `skos:broaderTransitive` 的子属性，`skos:narrower` 是 `skos:narrowerTransitive` 的子属性。 |
| S23 | `skos:related` 是 `owl:SymmetricProperty` 的一个实例。 |
| S24 | `skos:broaderTransitive` 和 `skos:narrowerTransitive` 各自是 `owl:TransitiveProperty` 的实例。 |
| S25 | `skos:narrower` `owl:inverseOf` 属性 `skos:broader`。 |
| S26 | `skos:narrowerTransitive` `owl:inverseOf` 属性 `skos:broaderTransitive`。 |

### 8.4. 完整性条件

|  |  |
| --- | --- |
| S27 | `skos:related` 与属性 `skos:broaderTransitive` 不相交。 |

注意，因为 `skos:related` 是对称属性，且 `skos:broaderTransitive` 与 `skos:narrowerTransitive` 互逆，所以 `skos:related` 因此也与 `skos:narrowerTransitive` 不相交。

### 8.5. 示例

下面的图断言 `<A>` 与 `<B>` 之间的一条直接层次链接（其中 `<B>` 比 `<A>` 更宽），以及 `<A>` 与 `<C>` 之间的一条关联链接，并与 SKOS 数据模型**一致**。

| 示例 25（一致） |
| --- |
| <A> skos:broader <B> ; skos:related <C> . |

下面的图与 SKOS 数据模型**不一致**，因为关联链接与层次链接之间存在冲突。

| 示例 26（不一致） |
| --- |
| <A> skos:broader <B> ; skos:related <B> . |

下面的图与 SKOS 数据模型**不一致**，同样是因为关联链接与层次链接之间存在冲突。

| 示例 27（不一致） |
| --- |
| <A> skos:broader <B> ; skos:related <C> .  <B> skos:broader <C> . |

在上面的示例中，冲突并不显然。当依据上面的类和属性定义得出推理后，冲突才变得明显，得出下图。

| 示例 28（不一致） |
| --- |
| <A> skos:broaderTransitive <C> ; skos:related <C> . |

下面的图与 SKOS 数据模型**不一致**，同样因为关联链接与层次链接之间存在冲突，这可以从上文给出的类和属性定义中推断出来。

| 示例 29（不一致） |
| --- |
| <A> skos:narrower <B> ; skos:related <C> .  <B> skos:narrower <C> . |

### 8.6. 注记

#### 8.6.1. 子属性关系

下图非正式地展示了 SKOS 语义关系属性之间的子属性关系。

```
skos:semanticRelation
 |
 +— skos:related
 |
 +— skos:broaderTransitive
 |    |
 |    +— skos:broader
 |
 +— skos:narrowerTransitive
      |
      +— skos:narrower
```

#### 8.6.2. SKOS 语义关系属性的定义域与值域

注意，`skos:semanticRelation` 的定义域和值域是类 `skos:Concept`。因为 `skos:broader`、`skos:narrower` 和 `skos:related` 各自是 `skos:semanticRelation` 的子属性，所以上面示例 26 中的图蕴涵 `<A>`、`<B>` 和 `<C>` 各自是 `skos:Concept` 的实例。

#### 8.6.3. skos:related 的对称性

`skos:related` 是对称属性。下面的示例展示了由这一条件得出的一条蕴涵。

| 示例 30（蕴涵） |
| --- |
| <A> skos:related <B> .  **蕴涵**  <B> skos:related <A> . |

注意，虽然 `skos:related` 是对称属性，但这一条件**不**对 `skos:related` 的子属性施加任何限制（即 `skos:related` 的子属性可以是对称的、非对称的或反对称的（antisymmetric），且仍然与 SKOS 数据模型一致）。

为说明这一点，在下面的示例中，两个**非**对称的新属性被声明为 `skos:related` 的子属性。该示例与 SKOS 数据模型**一致**，也展示了随之而来的一些蕴涵。

| 示例 31（蕴涵） |
| --- |
| <cause> rdf:type owl:ObjectProperty ;    rdfs:subPropertyOf skos:related .    <effect> rdf:type owl:ObjectProperty ;   rdfs:subPropertyOf skos:related ;    owl:inverseOf <cause> .    <A> <cause> <B> .  **蕴涵**  <A> skos:related <B> .    <B> <effect> <A> ; skos:related <A> . |

关于扩展 SKOS 的最佳实践建议，另见 [SKOS-PRIMER]。

#### 8.6.4. skos:related 与传递性

注意，`skos:related` **不是**传递属性。因此，SKOS 数据模型**不支持**下面示例所示的蕴涵。

| 示例 32（非蕴涵） |
| --- |
| <A> skos:related <B> .  <B> skos:related <C> .  **不蕴涵**  <A> skos:related <C> . |

#### 8.6.5. skos:related 与自反性

注意，本规范既未陈述 `skos:related` 是自反属性，**也未**陈述 `skos:related` 是反自反属性。

因为 `skos:related` **未被**定义为反自反属性，所以下图与 SKOS 数据模型**一致**。

| 示例 33（一致） |
| --- |
| <A> skos:related <A> . |

然而，对于许多使用知识组织系统的应用而言，形如 X `skos:related` X 的陈述是一个潜在问题。在这种情况下，应用可能希望在处理 SKOS 数据之前搜索此类陈述，但本规范并未定义应用应当如何处理此类陈述，且可能因应用而异。

#### 8.6.6. skos:broader 与传递性

注意，`skos:broader` **不是**传递属性。类似地，`skos:narrower` **不是**传递属性。因此，SKOS 数据模型**不支持**下面示例所示的蕴涵。

| 示例 34（非蕴涵） |
| --- |
| <A> skos:broader <B> .  <B> skos:broader <C> .  **不蕴涵**  <A> skos:broader <C> . |

然而，`skos:broader` 是 `skos:broaderTransitive` 的子属性，而后者**是**传递属性。类似地，`skos:narrower` 是 `skos:narrowerTransitive` 的子属性，而后者**是**传递属性。因此，SKOS 数据模型**确实**支持下面所示的蕴涵。

| 示例 35（蕴涵） |
| --- |
| <A> skos:broader <B> .  <B> skos:broader <C> .  **蕴涵**  <A> skos:broaderTransitive <B> .  <B> skos:broaderTransitive <C> .  <A> skos:broaderTransitive <C> . |

特别注意，按照惯例，`skos:broader` 和 `skos:narrower` **仅**用于断言两个 SKOS 概念之间紧邻（即直接）的层次链接。按照惯例，`skos:broaderTransitive` 和 `skos:narrowerTransitive` **不被**用于做出断言，而仅用于得出推理。

这种模式既允许保留关于直接（即紧邻）层次链接的信息（这对于许多任务是必需的，例如构建知识组织系统的各类可视化表示），又提供了一种方便地查询这些层次链接传递闭包（其中既包含直接链接也包含间接链接）的机制，这在其他场景中是有用的（例如查询扩展算法）。

另需注意，传递属性的子属性**不一定**是传递的。

关于下文备选路径的注记，另见相关内容。

#### 8.6.7. skos:broader 与自反性

注意，本规范对 `skos:broader` 关系的自反特征不作任何陈述。它既未陈述 `skos:broader` 是自反属性，**也未**陈述 `skos:broader` 是反自反属性。因此，对于任意图和资源 `<A>`，三元组：

| 示例 36（一致） |
| --- |
| <A> skos:broader <A> . |

可能出现也可能不出现。这种保守立场允许 SKOS 既可以用于对 `skos:broader` 的解释是自反的 KOS 进行建模（例如对推断出的 OWL 子类层次结构的直接转译），也可以用于把 `skos:broader` 视为反自反的 KOS（正如对大多数叙词表或分类方案所适宜的那样）。

类似地，对 `skos:narrower` 的自反性或反自反性也不作任何断言。

然而，对于许多使用知识组织系统的应用而言，形如 X `skos:broader` X 或 Y `skos:narrower` Y 的陈述代表着一个潜在问题。在这种情况下，应用可能希望在处理 SKOS 数据之前搜索此类陈述，但本规范并未定义应用应当如何处理此类陈述，且可能因应用而异。

#### 8.6.8. 层次关系中的环（skos:broaderTransitive 与自反性）

在下面的图中，层次关系中存在一个环。注意，此图与 SKOS 数据模型**一致**，即**没有**任何条件要求 `skos:broaderTransitive` 是反自反的。

| 示例 37（一致） |
| --- |
| <A> skos:broader <B> .  <B> skos:broader <A> . |

然而，对于许多使用知识组织系统的应用而言，层次关系中的环代表着一个潜在问题。对于这些应用，先计算 `skos:broaderTransitive` 的传递闭包，再寻找形如 X `skos:broaderTransitive` X 的陈述，是发现层次关系中环的方便策略。应用应当如何处理此类陈述并未在本规范中定义，且可能因应用而异。

#### 8.6.9. 层次关系中的备选路径

在下面的图中，层次关系中从 A 到 C 有两条备选路径。

| 示例 38（一致） |
| --- |
| <A> skos:broader <B> , <C> .  <B> skos:broader <C> . |

在下面的图中，层次关系中从 A 到 D 有两条备选路径。

| 示例 39（一致） |
| --- |
| <A> skos:broader <B> , <C> .  <B> skos:broader <D> .  <C> skos:broader <D> . |

这是多重层次结构（poly-hierarchical）的知识组织系统中自然出现的模式。

这两个图都与 SKOS 数据模型**一致**，即**没有**任何条件要求层次关系中任意两个节点之间只存在一条路径。

#### 8.6.10. skos:related 与 skos:broaderTransitive 的不相交性

本规范把层次关系与关联关系视为在本质上根本不同。因此，层次链接与关联链接之间的冲突与 SKOS 数据模型**不一致**。上面的示例展示了若干出现冲突的情形。

这一立场遵循叙词表标准 [ISO2788] [BS8723-2] 中对层次关系与关联关系通常给出的定义，并支持许多现有知识组织系统中的常见做法。

注意，本规范采取更强的立场：不仅直接的（即紧邻的）层次链接与关联链接不相交，关联链接与间接层次链接也不相交。这一点形式化地体现在断言 `skos:related` 与 `skos:broaderTransitive` 是不相交属性的完整性条件之中。

---

## 9. 概念集合

### 9.1. 导言

SKOS 概念集合（concept collections）是 SKOS 概念的带标签的和/或有序的分组。

当一组概念具有某种共性，把它们置于一个共同标签之下较为方便时，或者当某些概念可以按有意义的顺序排列时，集合很有用。

### 9.2. 词汇表

|  |
| --- |
| `skos:Collection` |
| `skos:OrderedCollection` |
| `skos:member` |
| `skos:memberList` |

### 9.3. 类与属性定义

|  |  |
| --- | --- |
| S28 | `skos:Collection` 和 `skos:OrderedCollection` 各自是 `owl:Class` 的实例。 |
| S29 | `skos:OrderedCollection` 是 `skos:Collection` 的子类。 |
| S30 | `skos:member` 和 `skos:memberList` 各自是 `owl:ObjectProperty` 的实例。 |
| S31 | `skos:member` 的 `rdfs:domain` 是类 `skos:Collection`。 |
| S32 | `skos:member` 的 `rdfs:range` 是类 `skos:Concept` 与 `skos:Collection` 的并。 |
| S33 | `skos:memberList` 的 `rdfs:domain` 是类 `skos:OrderedCollection`。 |
| S34 | `skos:memberList` 的 `rdfs:range` 是类 `rdf:List`。 |
| S35 | `skos:memberList` 是 `owl:FunctionalProperty` 的一个实例。 |
| S36 | 对任意资源，作为 `skos:memberList` 属性的值给出的列表中的每一项，也都是 `skos:member` 属性的值。 |

### 9.4. 完整性条件

|  |  |
| --- | --- |
| S37 | `skos:Collection` 与 `skos:Concept` 和 `skos:ConceptScheme` 中的每一个都不相交。 |

### 9.5. 示例

下面的图展示了一个具有 3 个成员的 SKOS 集合。

| 示例 40（一致） |
| --- |
| <MyCollection> rdf:type skos:Collection ;     skos:member <X> , <Y> , <Z> . |

下面的图展示了一个具有 3 个成员的有序 SKOS 集合。注意 Turtle 语法 `(...)` 的使用，它表示一个 RDF 集合（列表）。

| 示例 41（一致） |
| --- |
| <MyOrderedCollection> rdf:type skos:OrderedCollection ;     skos:memberList ( <X> <Y> <Z> ) . |

### 9.6. 注记

#### 9.6.1. 从有序集合推断集合

陈述 S36 陈述了 `skos:memberList` 与 `skos:member` 属性之间的逻辑关系。这一关系意味着可以从一个有序集合推断出一个集合。下面的示例说明了这一点。

| 示例 42（蕴涵） |
| --- |
| <MyOrderedCollection> rdf:type skos:OrderedCollection ;     skos:memberList ( <X> <Y> <Z> ) .  **蕴涵**  <MyOrderedCollection> rdf:type skos:Collection ;    skos:member <X> , <Y> , <Z> . |

注意，SKOS 不提供任何办法来显式地陈述一个集合**不是**有序的。

#### 9.6.2. skos:memberList 的完整性

注意，`skos:memberList` 是函数属性（functional property），即它不具有多于一个的取值。这旨在在 SKOS 数据模型中体现这样一个事实：一个有序集合具有多于一个成员列表是没有意义的。遗憾的是，在不显式陈述两个列表是不同对象的情况下，无法将这一条件用作完整性条件。换言之，虽然下面的图与 SKOS 数据模型**一致**，但它蕴涵无意义的内容（一个具有两个首元素和分叉尾部的列表）。

| 示例 43（蕴涵） |
| --- |
| <OrderedCollectionResource>     skos:memberList ( <A> <B> ) , ( <X> <Y> ) .  **蕴涵**  <OrderedCollectionResource>     skos:memberList [ rdf:first <A> , <X> ; rdf:rest [ rdf:first <B> ; rdf:rest rdf:nil ] , [ rdf:first <Y> ; rdf:rest rdf:nil ] ] . |

然而，正如 [RDF-SEMANTICS] 第 3.3.3 节所述，RDF 的语义扩展可以对 RDF 集合词汇表（`rdf:first`、`rdf:rest`、`rdf:nil`）的使用施加额外的语法良构性限制，以排除此类图。

#### 9.6.3. 嵌套集合

在下面的示例中，一个集合嵌套在另一个集合之中。

| 示例 44（一致） |
| --- |
| <MyCollection> rdf:type skos:Collection ;     skos:member <A> , <B> , <MyNestedCollection> .    <MyNestedCollection> rdf:type skos:Collection ;    skos:member <X> , <Y> , <Z> . |

此示例与 SKOS 数据模型**一致**，因为 `skos:member` 的值域是 `skos:Concept` 与 `skos:Collection` 的并。

#### 9.6.4. SKOS 概念、概念集合与语义关系

在 SKOS 数据模型中，`skos:Concept` 与 `skos:Collection` 是不相交的类。SKOS 语义关系属性的定义域和值域是 `skos:Concept`。因此，如果任何 SKOS 语义关系属性（例如 `skos:narrower`）被用于链接到某个集合或从某个集合链接而来，则该图与 SKOS 数据模型**不一致**。

下面的示例说明了这一点，该图与 SKOS 数据模型**不一致**。

| 示例 45（不一致） |
| --- |
| <A> skos:narrower <B> .  <B> rdf:type skos:Collection . |

类似地，下面的图与 SKOS 数据模型**不一致**。

| 示例 46（不一致） |
| --- |
| <A> skos:broader <B> .  <B> rdf:type skos:Collection . |

类似地，下面的图与 SKOS 数据模型**不一致**。

| 示例 47（不一致） |
| --- |
| <A> skos:related <B> .  <B> rdf:type skos:Collection . |

然而，下面的图与 SKOS 数据模型一致。

| 示例 48（一致） |
| --- |
| <A> skos:narrower <B> , <C> , <D> .    <ResourceCollection> rdfs:label "Resource Collection"@en ;     skos:member <B> , <C> , <D> . |

这意味着，对于在系统展示（systematic display）中使用节点标签（node label）的叙词表及其他知识组织系统而言，选择恰当的 SKOS 表示需要仔细考量。此外，在系统展示中使用节点标签时，可能并不总是能够仅凭 SKOS 表示完整地重建系统展示。完整表示叙词表或其他知识组织系统的系统展示中的所有信息（包括版面与呈现的细节）超出了 SKOS 的范围。

---

## 10. 映射属性

### 10.1. 导言

SKOS 映射属性（mapping properties）是 `skos:closeMatch`、`skos:exactMatch`、`skos:broadMatch`、`skos:narrowMatch` 和 `skos:relatedMatch`。这些属性用于陈述不同概念体系中的 SKOS 概念之间的映射（对齐，alignment）链接，且该链接内在于被链接概念的含义之中。

属性 `skos:broadMatch` 和 `skos:narrowMatch` 用于陈述两个概念之间的层次映射链接。

属性 `skos:relatedMatch` 用于陈述两个概念之间的关联映射链接。

属性 `skos:closeMatch` 用于链接两个足够相似、以至于在**某些**信息检索应用中可以互换使用的概念。为了避免在组合跨越两个以上概念体系的映射时出现"复合错误"（compound errors）的可能，`skos:closeMatch` **未被**声明为传递属性。

属性 `skos:exactMatch` 用于链接两个概念，表明有很高的置信度认为这两个概念可以在广泛的信息检索应用中互换使用。`skos:exactMatch` 是传递属性，并且是 `skos:closeMatch` 的子属性。

### 10.2. 词汇表

|  |
| --- |
| `skos:mappingRelation` |
| `skos:closeMatch` |
| `skos:exactMatch` |
| `skos:broadMatch` |
| `skos:narrowMatch` |
| `skos:relatedMatch` |

### 10.3. 类与属性定义

|  |  |
| --- | --- |
| S38 | `skos:mappingRelation`、`skos:closeMatch`、`skos:exactMatch`、`skos:broadMatch`、`skos:narrowMatch` 和 `skos:relatedMatch` 各自是 `owl:ObjectProperty` 的实例。 |
| S39 | `skos:mappingRelation` 是 `skos:semanticRelation` 的子属性。 |
| S40 | `skos:closeMatch`、`skos:broadMatch`、`skos:narrowMatch` 和 `skos:relatedMatch` 各自是 `skos:mappingRelation` 的子属性。 |
| S41 | `skos:broadMatch` 是 `skos:broader` 的子属性，`skos:narrowMatch` 是 `skos:narrower` 的子属性，`skos:relatedMatch` 是 `skos:related` 的子属性。 |
| S42 | `skos:exactMatch` 是 `skos:closeMatch` 的子属性。 |
| S43 | `skos:narrowMatch` `owl:inverseOf` 属性 `skos:broadMatch`。 |
| S44 | `skos:relatedMatch`、`skos:closeMatch` 和 `skos:exactMatch` 各自是 `owl:SymmetricProperty` 的实例。 |
| S45 | `skos:exactMatch` 是 `owl:TransitiveProperty` 的一个实例。 |

### 10.4. 完整性条件

|  |  |
| --- | --- |
| S46 | `skos:exactMatch` 与属性 `skos:broadMatch` 和 `skos:relatedMatch` 中的每一个都不相交。 |

注意，因为 `skos:exactMatch` 是对称属性，且 `skos:broadMatch` 与 `skos:narrowMatch` 互逆，所以 `skos:exactMatch` 因此也与 `skos:narrowMatch` 不相交。

### 10.5. 示例

下面的图断言 `<A>` 与 `<B>` 之间的一条精确等价映射链接。

| 示例 49（一致） |
| --- |
| <A> skos:exactMatch <B> . |

下面的图断言 `<A>` 与 `<B>` 之间的一条近似等价映射链接。

| 示例 50（一致） |
| --- |
| <A> skos:closeMatch <B> . |

下面的图断言 `<A>` 与 `<B>` 之间的一条层次映射链接（其中 `<B>` 比 `<A>` 更宽），以及 `<A>` 与 `<C>` 之间的一条关联映射链接。

| 示例 51（一致） |
| --- |
| <A> skos:broadMatch <B> ; skos:relatedMatch <C> . |

下面的图与 SKOS 数据模型**不一致**，因为精确映射链接与层次映射链接之间存在冲突。

| 示例 52（不一致） |
| --- |
| <A> skos:exactMatch <B> ; skos:broadMatch <B> . |

下面的图与 SKOS 数据模型**不一致**，因为精确映射链接与关联映射链接之间存在冲突。

| 示例 53（不一致） |
| --- |
| <A> skos:exactMatch <B> ; skos:relatedMatch <B> . |

### 10.6. 注记

#### 10.6.1. 映射属性、语义关系属性与概念体系

按照惯例，SKOS 映射属性仅用于链接**不同**概念体系中的概念。然而，注意使用 SKOS 语义关系属性（`skos:broader`、`skos:narrower`、`skos:related`）来链接**不同**概念体系中的概念，同样与 SKOS 数据模型**一致**（见第 8 章）。

提供映射属性 `skos:broadMatch`、`skos:narrowMatch` 和 `skos:relatedMatch` 是为了方便：在数据的溯源（provenance）已知的情形下，能够一目了然地区分概念体系内部的链接与概念体系之间的映射链接是很有用的。

然而，使用 SKOS 映射属性**不能替代**对 RDF 图的精心管理，也不能替代溯源机制的使用。

这一设计背后的理由是：很难在概念体系内部的链接与概念体系之间的映射链接之间划出绝对的界线。在开放环境中尤其如此，因为不同的人可能以不同的方式把概念重新组织进概念体系。某人视为两个概念体系之间带有映射链接的东西，另一个人可能视为仅含内部链接的单个概念体系。本规范允许这两种观点并存，（人们希望）这将促进 Web 上 SKOS 数据再利用的灵活性与创新性。

因此，SKOS 语义关系属性与 SKOS 映射属性之间存在紧密的联系。属性 `skos:broadMatch` 是 `skos:broader` 的子属性，`skos:narrowMatch` 是 `skos:narrower` 的子属性，`skos:relatedMatch` 是 `skos:related` 的子属性。完整的子属性关系集展示如下。

```
skos:semanticRelation
 |
 +- skos:related
 |   |
 |   +- skos:relatedMatch
 |
 +- skos:broaderTransitive
 |   |
 |   +- skos:broader
 |       |
 |       +- skos:broadMatch
 |
 +- skos:narrowerTransitive
 |   |
 |   +- skos:narrower
 |       |
 |       +- skos:narrowMatch
 |
 +- skos:mappingRelation
     |
     +- skos:closeMatch
     |   |
     |   +- skos:exactMatch
     |
     +- skos:relatedMatch
     |
     +- skos:broadMatch
     |
     +- skos:narrowMatch
```

下面的示例展示了由这一子属性树以及 `skos:semanticRelation` 的定义域和值域得出的一些蕴涵。

| 示例 54（蕴涵） |
| --- |
| <A> skos:broadMatch <B> .  **蕴涵**  <A> skos:mappingRelation <B> .  <A> skos:broader <B> .  <A> skos:broaderTransitive <B> .  <A> skos:semanticRelation <B> .  <A> rdf:type skos:Concept .  <B> rdf:type skos:Concept . |

| 示例 55（蕴涵） |
| --- |
| <A> skos:narrowMatch <B> .  **蕴涵**  <A> skos:mappingRelation <B> .  <A> skos:narrower <B> .  <A> skos:narrowerTransitive <B> .  <A> skos:semanticRelation <B> .  <A> rdf:type skos:Concept .  <B> rdf:type skos:Concept . |

| 示例 56（蕴涵） |
| --- |
| <A> skos:relatedMatch <B> .  **蕴涵**  <A> skos:mappingRelation <B> .  <A> skos:related <B> .  <A> skos:semanticRelation <B> .  <A> rdf:type skos:Concept .  <B> rdf:type skos:Concept . |

| 示例 57（蕴涵） |
| --- |
| <A> skos:exactMatch <B> .  **蕴涵**  <A> skos:closeMatch <B> .  <A> skos:mappingRelation <B> .  <A> skos:semanticRelation <B> .  <A> rdf:type skos:Concept .  <B> rdf:type skos:Concept . |

另需注意，由于不同的人可能以不同的方式把概念重新组织进概念体系，一个图可能在**同一**概念体系中的概念之间断言**映射**链接，而 SKOS 数据模型中**没有任何**形式化的完整性条件会使这样的图不一致，例如下图与 SKOS 数据模型**一致**。然而在实践中，预期这样的图只会产生于来自不同来源的两个或更多图的合并。

| 示例 58（一致） |
| --- |
| <A> skos:broadMatch <B> ; skos:relatedMatch <C> .    <A> skos:inScheme <MyScheme> .  <B> skos:inScheme <MyScheme> .  <C> skos:inScheme <MyScheme> . |

#### 10.6.2. 层次链接与关联链接之间的冲突

下面的示例展示了层次映射链接与关联映射链接之间的"冲突"，它们与 SKOS 数据模型**不一致**（原因在于上文展示的子属性关系，以及第 8 章定义的 SKOS 语义关系属性的数据模型）。

| 示例 59（不一致） |
| --- |
| <A> skos:broadMatch <B> ; skos:relatedMatch <B> . |

| 示例 60（不一致） |
| --- |
| <A> skos:narrowMatch <B> ; skos:relatedMatch <B> . |

| 示例 61（不一致） |
| --- |
| <A> skos:broadMatch <B> .  <B> skos:broadMatch <C> .  <A> skos:relatedMatch <C> . |

#### 10.6.3. 映射属性与传递性

唯一被声明为传递属性的 SKOS 映射属性是 `skos:exactMatch`。下面展示了一个蕴涵的示例：

| 示例 62（蕴涵） |
| --- |
| <A> skos:exactMatch <B> .  <B> skos:exactMatch <C> .  **蕴涵**  <A> skos:exactMatch <C> . |

所有其他 SKOS 映射属性都不是传递的。因此，SKOS 数据模型**不支持**下面示例所示的蕴涵。

| 示例 63（非蕴涵） |
| --- |
| <A> skos:broadMatch <B> .  <B> skos:broadMatch <C> .  **不蕴涵**  <A> skos:broadMatch <C> . |

| 示例 64（非蕴涵） |
| --- |
| <A> skos:relatedMatch <B> .  <B> skos:relatedMatch <C> .  **不蕴涵**  <A> skos:relatedMatch <C> . |

| 示例 65（非蕴涵） |
| --- |
| <A> skos:closeMatch <B> .  <B> skos:closeMatch <C> .  **不蕴涵**  <A> skos:closeMatch <C> . |

#### 10.6.4. 映射属性与自反性

所有 SKOS 映射属性都**既不**是自反的，**也**不**是反自反的。

因为 `skos:exactMatch`、`skos:broadMatch` 和 `skos:relatedMatch` **不**是**反自反的**，所以下图与 SKOS 数据模型**一致**。

| 示例 66（一致） |
| --- |
| <A> skos:exactMatch <A> .  <B> skos:broadMatch <B> .  <C> skos:relatedMatch <C> . |

不过，关于 SKOS 语义关系属性的自反性，另见第 8 章。

#### 10.6.5. 涉及 skos:broadMatch 的环与备选路径

没有任何形式化的完整性条件阻止层次映射链接图中出现环或备选路径。

在下面的图中，有两个涉及 `skos:broadMatch` 的环。此图与 SKOS 数据模型**一致**。

| 示例 67（一致） |
| --- |
| <A> skos:broadMatch <B> .  <B> skos:broadMatch <A> .    <X> skos:broadMatch <Y> .  <Y> skos:broadMatch <Z> .  <Z> skos:broadMatch <X> . |

在下面的图中，有两条涉及 `skos:broadMatch` 的备选路径。此图与 SKOS 数据模型**一致**。

| 示例 68（一致） |
| --- |
| <A> skos:broadMatch <B> .  <B> skos:broadMatch <C> .  <A> skos:broadMatch <C> . |

不过，关于涉及 `skos:broader` 的环与备选路径，另见第 8 章。

#### 10.6.6. 涉及 skos:exactMatch 与 skos:closeMatch 的环

| 示例 69（蕴涵） |
| --- |
| <A> skos:exactMatch <B>  **蕴涵**  <A> skos:exactMatch <A> .  <A> skos:closeMatch <A> . |

由于上述蕴涵（它由 S42、S44 与 S45 组合产生），应用必须能够处理 `skos:exactMatch` 和 `skos:closeMatch` 中的环。

#### 10.6.7. 涉及 skos:exactMatch 的子属性链

SKOS 数据模型中没有任何涉及 `skos:exactMatch` 或 `skos:closeMatch` 属性的子属性链（sub-property chain）公理。因此，下面所示的蕴涵**不受**支持。

| 示例 70（非蕴涵） |
| --- |
| <A> skos:exactMatch <B> .  <B> skos:broadMatch <C> .  **不蕴涵**  <A> skos:broadMatch <C> . |

| 示例 71（非蕴涵） |
| --- |
| <A> skos:exactMatch <B> .  <B> skos:relatedMatch <C> .  **不蕴涵**  <A> skos:relatedMatch <C> . |

| 示例 72（非蕴涵） |
| --- |
| <A> skos:closeMatch <B> .  <B> skos:broadMatch <C> .  **不蕴涵**  <A> skos:broadMatch <C> . |

| 示例 73（非蕴涵） |
| --- |
| <A> skos:closeMatch <B> .  <B> skos:relatedMatch <C> .  **不蕴涵**  <A> skos:relatedMatch <C> . |

#### 10.6.8. skos:closeMatch、skos:exactMatch、owl:sameAs、owl:equivalentClass、owl:equivalentProperty

OWL 提供了三个属性，乍看之下似乎与 `skos:closeMatch` 或 `skos:exactMatch` 相似。`owl:sameAs` 用于链接本体中的两个个体，表明它们是同一个体（即同一资源）。`owl:equivalentClass` 用于链接本体中的两个类，表明这两个类具有相同的类外延（class extension）。`owl:equivalentProperty` 用于链接本体中的两个属性，表明这两个属性具有相同的属性外延（property extension）。

`skos:closeMatch` 和 `skos:exactMatch` 用于链接不同体系中的 SKOS 概念。`skos:closeMatch` 链接表明两个概念足够相似，以至于在**某些**信息检索应用中可以互换使用。`skos:exactMatch` 链接表明有很高的置信度认为两个概念可以在广泛的信息检索应用中互换使用。

`owl:sameAs`、`owl:equivalentClass` 或 `owl:equivalentProperty` 通常不适合用于链接不同概念体系中的 SKOS 概念，因为由此产生的形式化后果可能是不可取的。

下面的示例展示了以这种方式使用 `owl:sameAs` 会产生的某些不可取的蕴涵。

| 示例 74（蕴涵） |
| --- |
| <A> rdf:type skos:Concept ;     skos:prefLabel "love"@en ;    skos:inScheme <MyScheme> .    <B> rdf:type skos:Concept ;     skos:prefLabel "adoration"@en ;    skos:inScheme <AnotherScheme> .    <A> owl:sameAs <B> .  **蕴涵**  <A>     skos:prefLabel "love"@en ;    skos:prefLabel "adoration"@en ;    skos:inScheme <MyScheme> ;    skos:inScheme <AnotherScheme> .    <B>       skos:prefLabel "love"@en ;    skos:prefLabel "adoration"@en ;    skos:inScheme <MyScheme> ;    skos:inScheme <AnotherScheme> . |

在此示例中，使用 `owl:sameAs` 链接不同概念体系中的两个 SKOS 概念，确实导致了与 SKOS 数据模型的不一致，因为 `<A>` 和 `<B>` 现在都具有同一语言下的两个首选词法标签。然而，情况并不总是如此。

---

## 11. 参考文献

[AGROVOC]
:   AGROVOC
    Thesaurus, Food and Agriculture Organization of the United Nations
    (FAO). Available at http://www.fao.org/agrovoc

[BCP47]
:   Tags for Identifying Languages, A. Phillips
    and M. Davis, Editors, September 2006. Available at
    http://www.rfc-editor.org/rfc/bcp/bcp47.txt

[BS8723-2]
:   BS8723 Structured Vocabularies for
    Information Retrieval Part 2: Thesauri, British Standards
    Institution (BSI), 2005.

[BS8723-3]
:   BS8723 Structured Vocabularies for
    Information Retrieval Part 3: Vocabularies Other Than Thesauri,
    British Standards Institution (BSI), 2005.

[COOLURIS]
:   Cool URIs for the Semantic Web, Leo
    Sauermann and Richard Cyganiak, Editors, W3C Interest Group Note, 31
    March 2008, http://www.w3.org/TR/2008/NOTE-cooluris-20080331/. Latest version available at
    http://www.w3.org/TR/cooluris/

[ISO2788]
:   ISO 2788:1986 Documentation --
    Guidelines for the establishment and development of monolingual
    thesauri, International Organization for Standardization (ISO),
    1986.

[LCSH]
:   Library of Congress Subject Headings, The
    Library of Congress Cataloging Distribution Service. Available at
    http://www.loc.gov/cds/lcsh.html and at http://id.loc.gov/

[NTRIPLES]
:   RDF Test Cases, Jan Grant and Dave Beckett,
    Editors, W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-rdf-testcases-20040210/. Latest version available
    at http://www.w3.org/TR/rdf-testcases/

[OWL-GUIDE]
:   OWL Web Ontology Language Guide, Michael K.
    Smith, Chris Welty and Deborah L. McGuinness, Editors, W3C
    Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-owl-guide-20040210/. Latest version available at
    http://www.w3.org/TR/owl-guide/

[OWL-REFERENCE]
:   OWL Web Ontology Language Reference, Mike
    Dean and Guus Schreiber, Editors, W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-owl-ref-20040210/. Latest version available at
    http://www.w3.org/TR/owl-ref/

[OWL-SEMANTICS]
:   OWL Web Ontology Language Semantics and
    Abstract Syntax, Peter F. Patel-Schneider, Patrick Hayes and Ian
    Horrocks, Editors, W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-owl-semantics-20040210/. Latest version available at
    http://www.w3.org/TR/owl-semantics/

[RDF-CONCEPTS]
:   Resource Description Framework (RDF): Concepts
    and Abstract Syntax, Graham Klyne and Jeremy J. Carroll, Editors,
    W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-rdf-concepts-20040210/. Latest version available
    at http://www.w3.org/TR/rdf-concepts/

[RDF-PRIMER]
:   RDF Primer, Frank Manola and Eric Miller,
    Editors, W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-rdf-primer-20040210/. Latest version available at
    http://www.w3.org/TR/rdf-primer/

[RDF-SEMANTICS]
:   RDF Semantics, Patrick Hayes, Editor, W3C
    Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-rdf-mt-20040210/. Latest version available at
    http://www.w3.org/TR/rdf-mt/

[RDF-XML]
:   RDF/XML Syntax Specification (Revised),
    Dave Beckett, Editor, W3C Recommendation, 10 February 2004,
    http://www.w3.org/TR/2004/REC-rdf-syntax-grammar-20040210/. Latest version
    available at http://www.w3.org/TR/rdf-syntax-grammar/

[RDFS]
:   RDF Vocabulary Description Language 1.0: RDF
    Schema, Dan Brickley and R. V. Guha, Editors, W3C Recommendation,
    10 February 2004, http://www.w3.org/TR/2004/REC-rdf-schema-20040210/.
    Latest version available
    at http://www.w3.org/TR/rdf-schema/

[RECIPES]
:   Best Practice Recipes for Publishing RDF
    Vocabularies, Diego Berrueta and Jon Phipps, Editors, W3C Working
    Draft, 23 January 2008,
    http://www.w3.org/TR/2008/WD-swbp-vocab-pub-20080123/. Latest version
    available at http://www.w3.org/TR/swbp-vocab-pub/

[SKOS-HTML]
:   SKOS Namespace Document - HTML Variant.
    Latest version
    available at http://www.w3.org/TR/skos-reference/skos.html

[SKOS-PRIMER]
:   SKOS
    Simple Knowledge Organization System Primer, Antoine Isaac and Ed Summers,
    Editors, W3C Working Group Note, 18 August 2009, http://www.w3.org/TR/2009/NOTE-skos-primer-20090818. Latest version
    available at http://www.w3.org/TR/skos-primer

[SKOS-RDF]
:   SKOS Namespace Document - RDF/XML Variant.
    Latest version
    available at http://www.w3.org/TR/skos-reference/skos.rdf

[SKOS-RDF-OWL1-DL]
:   SKOS RDF Schema - OWL 1 DL Sub-set.
    Latest version
    available at http://www.w3.org/TR/skos-reference/skos-owl1-dl.rdf

[SKOS-UCR]
:   SKOS
    Use Cases and Requirements, Antoine Isaac, Jon Phipps and Daniel Rubin,
    Editors, W3C Working Group Note, 18 August 2009, http://www.w3.org/TR/2009/NOTE-skos-ucr-20090818. Latest version
    available at http://www.w3.org/TR/skos-ucr

[SKOS-XL-HTML]
:   SKOS-XL Namespace Document - HTML Variant.
    Latest version
    available at http://www.w3.org/TR/skos-reference/skos-xl.html

[SKOS-XL-RDF]
:   SKOS-XL Namespace Document - RDF/XML Variant.
    Latest version
    available at http://www.w3.org/TR/skos-reference/skos-xl.rdf

[SPARQL]
:   SPARQL Query Language for RDF, Eric
    Prud'hommeaux and Andy Seaborne, Editors, W3C Recommendation, 15
    January 2008, http://www.w3.org/TR/2008/REC-rdf-sparql-query-20080115/.
    Latest version
    available at http://www.w3.org/TR/rdf-sparql-query/

[SW]
:   W3C
    Semantic Web Activity. Available at http://www.w3.org/2001/sw/

[SWBP-DATATYPES]
:   XML Schema Datatypes in RDF and OWL, Jeremy
    J. Carroll and Jeff Z. Pan, Editors, W3C Working Group Note, 14 March
    2006, http://www.w3.org/TR/2006/NOTE-swbp-xsch-datatypes-20060314/. Latest version
    available at http://www.w3.org/TR/swbp-xsch-datatypes/

[TURTLE]
:   Turtle - Terse RDF Triple Language, David
    Beckett and Tim Berners-Lee, W3C Team Submission, 14 January 2008,
    http://www.w3.org/TeamSubmission/2008/SUBM-turtle-20080114/. Latest version
    available at http://www.w3.org/TeamSubmission/turtle/

[WEBARCH]
:   Architecture of the World Wide Web, Volume
    One, Ian Jacobs and Norman Walsh, Editors, W3C Recommendation, 15
    December 2004, http://www.w3.org/TR/2004/REC-webarch-20041215/. Latest version available at
    http://www.w3.org/TR/webarch/

[XML-SCHEMA]
:   XML Schema Part 2: Datatypes Second
    Edition, Paul V. Biron and Ashok Malhotra, Editors, W3C
    Recommendation, 28 October 2004,
    http://www.w3.org/TR/2004/REC-xmlschema-2-20041028/. Latest version available at
    http://www.w3.org/TR/xmlschema-2/

（译注：参考文献条目按翻译风格指南整体保留英文原文。）

---

## 12. 致谢

本文档是 W3C 语义网部署工作组（Semantic Web Deployment Working Group）内广泛讨论的成果。本文档借鉴了先前的工作组和项目的经验，包括 SWAD-Europe 以及 W3C 语义网最佳实践与部署工作组（W3C Semantic Web Best Practices and Deployment Working Group）。W3C 的 public-esw-thes 邮件列表的成员也做出了宝贵贡献。

---

## 附录 A. SKOS 属性与类

### A.1. SKOS 数据模型中的类

| skos:Collection | |
| --- | --- |
| URI： | `http://www.w3.org/2004/02/skos/core#Collection` |
| 定义： | 第 9 章 概念集合 |
| 标签： | Collection（集合） |
| 不相交的类： | `skos:Concept`  `skos:ConceptScheme` |
| skos:Concept | |
| URI： | `http://www.w3.org/2004/02/skos/core#Concept` |
| 定义： | 第 3 章 skos:Concept 类 |
| 标签： | Concept（概念） |
| 不相交的类： | `skos:Collection`  `skos:ConceptScheme` |
| skos:ConceptScheme | |
| URI： | `http://www.w3.org/2004/02/skos/core#ConceptScheme` |
| 定义： | 第 4 章 概念体系 |
| 标签： | Concept Scheme（概念体系） |
| 不相交的类： | `skos:Collection`  `skos:Concept` |
| skos:OrderedCollection | |
| URI： | `http://www.w3.org/2004/02/skos/core#OrderedCollection` |
| 定义： | 第 9 章 概念集合 |
| 标签： | Ordered Collection（有序集合） |
| 超类： | `skos:Collection` |

### A.2. SKOS 数据模型中的属性

| skos:altLabel | |
| --- | --- |
| URI： | `http://www.w3.org/2004/02/skos/core#altLabel` |
| 定义： | 第 5 章 词法标签 |
| 标签： | alternative label（备选标签） |
| 超属性： | `http://www.w3.org/2000/01/rdf-schema#label` |
| skos:broadMatch | |
| URI： | `http://www.w3.org/2004/02/skos/core#broadMatch` |
| 定义： | 第 10 章 映射属性 |
| 标签： | has broader match（有更宽匹配） |
| 超属性： | `skos:broader`  `skos:mappingRelation` |
| 逆属性： | `skos:narrowMatch` |
| skos:broader | |
| URI： | `http://www.w3.org/2004/02/skos/core#broader` |
| 定义： | 第 8 章 语义关系 |
| 标签： | has broader（有更宽概念） |
| 超属性： | `skos:broaderTransitive` |
| 逆属性： | `skos:narrower` |
| skos:broaderTransitive | |
| URI： | `http://www.w3.org/2004/02/skos/core#broaderTransitive` |
| 定义： | 第 8 章 语义关系 |
| 标签： | has broader transitive（有传递更宽概念） |
| 超属性： | `skos:semanticRelation` |
| 逆属性： | `skos:narrowerTransitive` |
| 其他特征： | 传递（Transitive） |
| skos:changeNote | |
| URI： | `http://www.w3.org/2004/02/skos/core#changeNote` |
| 定义： | 第 7 章 文档属性 |
| 标签： | change note（变更注释） |
| 超属性： | `skos:note` |
| skos:closeMatch | |
| URI： | `http://www.w3.org/2004/02/skos/core#closeMatch` |
| 定义： | 第 10 章 映射属性 |
| 标签： | has close match（有近似匹配） |
| 超属性： | `skos:mappingRelation` |
| 其他特征： | 对称（Symmetric） |
| skos:definition | |
| URI： | `http://www.w3.org/2004/02/skos/core#definition` |
| 定义： | 第 7 章 文档属性 |
| 标签： | definition（定义） |
| 超属性： | `skos:note` |
| skos:editorialNote | |
| URI： | `http://www.w3.org/2004/02/skos/core#editorialNote` |
| 定义： | 第 7 章 文档属性 |
| 标签： | editorial note（编辑注释） |
| 超属性： | `skos:note` |
| skos:exactMatch | |
| URI： | `http://www.w3.org/2004/02/skos/core#exactMatch` |
| 定义： | 第 10 章 映射属性 |
| 标签： | has exact match（有精确匹配） |
| 超属性： | `skos:closeMatch` |
| 其他特征： | 传递（Transitive）  对称（Symmetric） |
| skos:example | |
| URI： | `http://www.w3.org/2004/02/skos/core#example` |
| 定义： | 第 7 章 文档属性 |
| 标签： | example（示例） |
| 超属性： | `skos:note` |
| skos:hasTopConcept | |
| URI： | `http://www.w3.org/2004/02/skos/core#hasTopConcept` |
| 定义： | 第 4 章 概念体系 |
| 标签： | label |
| 定义域： | `skos:ConceptScheme` |
| 值域： | `skos:Concept` |
| 逆属性： | `skos:topConceptOf` |
| skos:hiddenLabel | |
| URI： | `http://www.w3.org/2004/02/skos/core#hiddenLabel` |
| 定义： | 第 5 章 词法标签 |
| 标签： | hidden label（隐藏标签） |
| 超属性： | `http://www.w3.org/2000/01/rdf-schema#label` |
| skos:historyNote | |
| URI： | `http://www.w3.org/2004/02/skos/core#historyNote` |
| 定义： | 第 7 章 文档属性 |
| 标签： | history note（历史注释） |
| 超属性： | `skos:note` |
| skos:inScheme | |
| URI： | `http://www.w3.org/2004/02/skos/core#inScheme` |
| 定义： | 第 4 章 概念体系 |
| 标签： | is in scheme（属于体系） |
| 值域： | `skos:ConceptScheme` |
| skos:mappingRelation | |
| URI： | `http://www.w3.org/2004/02/skos/core#mappingRelation` |
| 定义： | 第 10 章 映射属性 |
| 标签： | is in mapping relation with（与……有映射关系） |
| 超属性： | `skos:semanticRelation` |
| skos:member | |
| URI： | `http://www.w3.org/2004/02/skos/core#member` |
| 定义： | 第 9 章 概念集合 |
| 标签： | has member（有成员） |
| 定义域： | `skos:Collection` |
| 值域： | `skos:Concept` 与 `skos:Collection` 的并 |
| skos:memberList | |
| URI： | `http://www.w3.org/2004/02/skos/core#memberList` |
| 定义： | 第 9 章 概念集合 |
| 标签： | has member list（有成员列表） |
| 定义域： | `skos:OrderedCollection` |
| 值域： | `http://www.w3.org/1999/02/22-rdf-syntax-ns#List` |
| 其他特征： | 函数（Functional） |
| skos:narrowMatch | |
| URI： | `http://www.w3.org/2004/02/skos/core#narrowMatch` |
| 定义： | 第 10 章 映射属性 |
| 标签： | has narrower match（有更窄匹配） |
| 超属性： | `skos:mappingRelation`  `skos:narrower` |
| 逆属性： | `skos:broadMatch` |
| skos:narrower | |
| URI： | `http://www.w3.org/2004/02/skos/core#narrower` |
| 定义： | 第 8 章 语义关系 |
| 标签： | has narrower（有更窄概念） |
| 超属性： | `skos:narrowerTransitive` |
| 逆属性： | `skos:broader` |
| skos:narrowerTransitive | |
| URI： | `http://www.w3.org/2004/02/skos/core#narrowerTransitive` |
| 定义： | 第 8 章 语义关系 |
| 标签： | has narrower transitive（有传递更窄概念） |
| 超属性： | `skos:semanticRelation` |
| 逆属性： | `skos:broaderTransitive` |
| 其他特征： | 传递（Transitive） |
| skos:notation | |
| URI： | `http://www.w3.org/2004/02/skos/core#notation` |
| 定义： | 第 6 章 标记 |
| 标签： | notation（标记） |
| skos:note | |
| URI： | `http://www.w3.org/2004/02/skos/core#note` |
| 定义： | 第 7 章 文档属性 |
| 标签： | note（注释） |
| skos:prefLabel | |
| URI： | `http://www.w3.org/2004/02/skos/core#prefLabel` |
| 定义： | 第 5 章 词法标签 |
| 标签： | preferred label（首选标签） |
| 超属性： | `http://www.w3.org/2000/01/rdf-schema#label` |
| skos:related | |
| URI： | `http://www.w3.org/2004/02/skos/core#related` |
| 定义： | 第 8 章 语义关系 |
| 标签： | has related（有关联概念） |
| 超属性： | `skos:semanticRelation` |
| 其他特征： | 对称（Symmetric） |
| skos:relatedMatch | |
| URI： | `http://www.w3.org/2004/02/skos/core#relatedMatch` |
| 定义： | 第 10 章 映射属性 |
| 标签： | has related match（有关联匹配） |
| 超属性： | `skos:mappingRelation`  `skos:related` |
| 其他特征： | 对称（Symmetric） |
| skos:scopeNote | |
| URI： | `http://www.w3.org/2004/02/skos/core#scopeNote` |
| 定义： | 第 7 章 文档属性 |
| 标签： | scope note（范围注释） |
| 超属性： | `skos:note` |
| skos:semanticRelation | |
| URI： | `http://www.w3.org/2004/02/skos/core#semanticRelation` |
| 定义： | 第 8 章 语义关系 |
| 标签： | is in semantic relation with（与……有语义关系） |
| 定义域： | `skos:Concept` |
| 值域： | `skos:Concept` |
| skos:topConceptOf | |
| URI： | `http://www.w3.org/2004/02/skos/core#topConceptOf` |
| 定义： | 第 4 章 概念体系 |
| 标签： | is top concept in scheme（是体系的顶层概念） |
| 超属性： | `skos:inScheme` |
| 逆属性： | `skos:hasTopConcept` |

---

## 附录 B. SKOS 标签扩展（SKOS-XL）

本附录定义简单知识组织系统的一个**可选**扩展，称为 SKOS 标签扩展（SKOS eXtension for Labels，SKOS-XL）。此扩展为标识、描述和链接词法实体（lexical entities）提供附加支持。

本扩展定义了一个特殊的词法实体类，称为 `skosxl:Label`。此类的每个实例都具有一个 RDF 简单字面量形式，但即便两个实例共享同一字面量形式，它们也未必是同一个体。

本扩展定义了三个标注属性：`skosxl:prefLabel`、`skosxl:altLabel` 和 `skosxl:hiddenLabel`。这些属性用于以 `skosxl:Label` 的实例为 SKOS 概念加标签，在其他方面则与 SKOS 中定义的同名（同局部名）属性（分别是 `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel`）类似。

SKOS 数据模型还定义了属性 `skosxl:labelRelation`。此属性可用于断言 `skosxl:Label` 实例之间的直接（二元）链接。它主要意图作为一个扩展点，可被细化为更具体的链接类型。本规范未提供 `skosxl:labelRelation` 的任何内建细化，但给出了若干如何做到这一点的示例。

### B.1. SKOS-XL 命名空间与词汇表

SKOS-XL 命名空间 URI 为：

- **http://www.w3.org/2008/05/skos-xl#**

此处前缀 `skosxl:` 用作 SKOS-XL 命名空间 URI 的缩写。

SKOS-XL 词汇表是下表左列给出的一组 URI。

表 2. SKOS-XL 词汇表

| URI | 定义处（本附录的节） |
| --- | --- |
| `skosxl:Label` | skosxl:Label 类 |
| `skosxl:literalForm` | skosxl:Label 类 |
| `skosxl:prefLabel` | 首选、备选与隐藏的 skosxl:Label |
| `skosxl:altLabel` | 首选、备选与隐藏的 skosxl:Label |
| `skosxl:hiddenLabel` | 首选、备选与隐藏的 skosxl:Label |
| `skosxl:labelRelation` | skosxl:Label 之间的链接 |

本文中"SKOS+XL 词汇表"指 SKOS 词汇表与 SKOS-XL 词汇表的并。

本文中"XL 数据模型"仅指本附录中陈述的类和属性定义。"SKOS+XL 数据模型"指上文第 3 至 10 章定义的数据模型与 XL 数据模型的并。

### B.2. skosxl:Label 类

#### B.2.1. 导言

类 `skosxl:Label` 是一个特殊的词法实体类。

类 `skosxl:Label` 的一个实例是一个资源，并且可以用一个 URI 命名。

类 `skosxl:Label` 的一个实例具有一个字面量形式（literal form）。此字面量形式是一个 RDF 简单字面量（由一个 UNICODE 字符串和一个可选的语言标签组成 [RDF-CONCEPTS]）。属性 `skosxl:literalForm` 用于给出一个 `skosxl:Label` 的字面量形式。

如果类 `skosxl:Label` 的两个实例具有相同的字面量形式，它们**未必**是同一资源。

#### B.2.2. 类与属性定义

|  |  |
| --- | --- |
| S47 | `skosxl:Label` 是 `owl:Class` 的一个实例。 |
| S48 | `skosxl:Label` 与 `skos:Concept`、`skos:ConceptScheme` 和 `skos:Collection` 中的每一个都不相交。 |
| S49 | `skosxl:literalForm` 是 `owl:DatatypeProperty` 的一个实例。 |
| S50 | `skosxl:literalForm` 的 `rdfs:domain` 是类 `skosxl:Label`。 |
| S51 | `skosxl:literalForm` 的 `rdfs:range` 是 RDF 简单字面量的类。 |
| S52 | `skosxl:Label` 是施加于 `skosxl:literalForm` 之上、基数恰好为 1 的一个限定的子类。 |

#### B.2.3. 示例

下面的示例描述了一个以 URI `<http://example.com/ns/A>` 命名的 `skosxl:Label`，其字面量形式是英文的 "love"。

| 示例 75（一致） |
| --- |
| <A> rdf:type skosxl:Label ; skosxl:literalForm "love"@en . |

下面的四个示例都与 XL 数据模型**不一致**，因为一个 `skosxl:Label` 被描述为具有两个不同的字面量形式。

| 示例 76（不一致） |
| --- |
| <B> rdf:type skosxl:Label ; skosxl:literalForm "love" ; skosxl:literalForm "adoration" . |

| 示例 77（不一致） |
| --- |
| <B> rdf:type skosxl:Label ; skosxl:literalForm "love"@en ; skosxl:literalForm "love"@fr . |

| 示例 78（不一致） |
| --- |
| <B> rdf:type skosxl:Label ; skosxl:literalForm "love"@en-GB ; skosxl:literalForm "love"@en-US . |

| 示例 79（不一致） |
| --- |
| <B> rdf:type skosxl:Label ; skosxl:literalForm "東"@ja-Hani ; skosxl:literalForm "ひがし"@ja-Hira . |

#### B.2.4. 注记

##### B.2.4.1. 同一性与蕴涵

如上所述，类 `skosxl:Label` 的每个实例具有**一个且仅一个字面量形式**。换言之，存在一个从 `skosxl:Label` 的类外延到 RDF 简单字面量集合的函数。此函数由 `skosxl:literalForm` 的属性外延定义。请特别注意关于此函数的两个事实。

第一，此函数**不是**单射（injective）。换言之，从 `skosxl:Label` 的实例到 RDF 简单字面量的集合**不存在**一一映射（事实上是多对一）。这意味着具有相同字面量形式的两个 `skosxl:Label` 实例**未必**是同一个体。因此，例如下图所示的蕴涵**不受** XL 数据模型支持。

| 示例 80（非蕴涵） |
| --- |
| <A> skosxl:literalForm "love"@en .  <B> skosxl:literalForm "love"@en .  **不蕴涵**  <A> owl:sameAs <B> . |

第二，此函数**不是**满射（surjective）。换言之，对于一个给定的简单字面量 `l`，可能不存在任何以 `l` 为字面量形式的 `skosxl:Label` 实例。

##### B.2.4.2. 概念体系的成员关系

`skosxl:Label` 的一个实例在某个 SKOS 概念体系中的成员关系，可以用 `skos:inScheme` 属性来断言。

| 示例 81（一致） |
| --- |
| <A> rdf:type skosxl:Label ; skosxl:literalForm "love"@en ; skos:inScheme <MyScheme> . |

### B.3. 首选、备选与隐藏的 skosxl:Label

#### B.3.1. 导言

属性 `skosxl:prefLabel`、`skosxl:altLabel` 和 `skosxl:hiddenLabel` 分别用于给出资源的首选、备选和隐藏标签，其中这些标签是类 `skosxl:Label` 的实例。这些属性与 SKOS 词汇表中定义的同名（同局部名）属性类似，下文定义了这两组属性之间的逻辑依赖关系。

#### B.3.2. 类与属性定义

|  |  |
| --- | --- |
| S53 | `skosxl:prefLabel`、`skosxl:altLabel` 和 `skosxl:hiddenLabel` 各自是 `owl:ObjectProperty` 的实例。 |
| S54 | `skosxl:prefLabel`、`skosxl:altLabel` 和 `skosxl:hiddenLabel` 各自的 `rdfs:range` 是类 `skosxl:Label`。 |
| S55 | 属性链（`skosxl:prefLabel`，`skosxl:literalForm`）是 `skos:prefLabel` 的子属性。 |
| S56 | 属性链（`skosxl:altLabel`，`skosxl:literalForm`）是 `skos:altLabel` 的子属性。 |
| S57 | 属性链（`skosxl:hiddenLabel`，`skosxl:literalForm`）是 `skos:hiddenLabel` 的子属性。 |
| S58 | `skosxl:prefLabel`、`skosxl:altLabel` 和 `skosxl:hiddenLabel` 两两不相交。 |

#### B.3.3. 示例

下面的示例展示了全部三个 XL 标注属性的用法，且与 SKOS+XL 数据模型一致。

| 示例 82（一致） |
| --- |
| <Love>     skosxl:prefLabel <A> ;    skosxl:altLabel <B> ;    skosxl:hiddenLabel <C> .    <A> rdf:type skosxl:Label ;    skosxl:literalForm "love"@en .    <B> rdf:type skosxl:Label ;    skosxl:literalForm "adoration"@en .    <C> rdf:type skosxl:Label ;    skosxl:literalForm "luv"@en . |

#### B.3.4. 注记

##### B.3.4.1. 降格简并为 SKOS 词法标签

子属性链公理 S55、S56 和 S57 支持通过推理将 XL 标签降格简并（dumbing-down）为普通的（vanilla）SKOS 词法标签。下面的示例说明了这一点。

| 示例 83（蕴涵） |
| --- |
| <Love>     skosxl:prefLabel <A> ;    skosxl:altLabel <B> ;    skosxl:hiddenLabel <C> .    <A> rdf:type skosxl:Label ;    skosxl:literalForm "love"@en .    <B> rdf:type skosxl:Label ;    skosxl:literalForm "adoration"@en .    <C> rdf:type skosxl:Label ;    skosxl:literalForm "luv"@en .  **蕴涵**  <Love>     skos:prefLabel "love"@en ;    skos:altLabel "adoration"@en ;    skos:hiddenLabel "luv"@en . |

##### B.3.4.2. SKOS+XL 标注完整性

在第 5 章中，对基本的 SKOS 标注属性定义了两条完整性条件。第一，属性 `skos:prefLabel`、`skos:altLabel` 和 `skos:hiddenLabel` 两两不相交。第二，一个资源在每个语言下具有不多于一个 `skos:prefLabel` 的取值。由于上文定义的子属性链公理，下面四个示例虽然单独相对于 XL 数据模型是一致的，但与 SKOS+XL 数据模型**不一致**。

| 示例 84（不一致） |
| --- |
| # Two different preferred labels in the same language    <Love> skosxl:prefLabel <A> ; skosxl:prefLabel <B> .  <A> skosxl:literalForm "love"@en .  <B> skosxl:literalForm "adoration"@en . |

| 示例 85（不一致） |
| --- |
| # Clash between preferred and alternative labels    <Love> skosxl:prefLabel <A> ; skosxl:altLabel <B> .  <A> skosxl:literalForm "love"@en .  <B> skosxl:literalForm "love"@en . |

| 示例 86（不一致） |
| --- |
| # Clash between alternative and hidden labels    <Love> skosxl:altLabel <A> ; skosxl:hiddenLabel <B> .  <A> skosxl:literalForm "love"@en .  <B> skosxl:literalForm "love"@en . |

| 示例 87（不一致） |
| --- |
| # Clash between preferred and hidden labels    <Love> skosxl:prefLabel <A> ; skosxl:hiddenLabel <B> .  <A> skosxl:literalForm "love"@en .  <B> skosxl:literalForm "love"@en . |

### B.4. skosxl:Label 之间的链接

#### B.4.1. 导言

本节为表示类 `skosxl:Label` 实例之间的二元链接定义一个模式。

注意，本节定义的词汇表并不打算被直接使用，而是作为一个可被细化为更具体标注场景的扩展点。

#### B.4.2. 类与属性定义

|  |  |
| --- | --- |
| S59 | `skosxl:labelRelation` 是 `owl:ObjectProperty` 的一个实例。 |
| S60 | `skosxl:labelRelation` 的 `rdfs:domain` 是类 `skosxl:Label`。 |
| S61 | `skosxl:labelRelation` 的 `rdfs:range` 是类 `skosxl:Label`。 |
| S62 | `skosxl:labelRelation` 是 `owl:SymmetricProperty` 的一个实例。 |

#### B.4.3. 示例

下面的示例展示了类 `skosxl:Label` 的两个实例之间的一条链接。

| 示例 88（一致） |
| --- |
| <A> rdf:type skosxl:Label ; skosxl:literalForm "love" .  <B> rdf:type skosxl:Label ; skosxl:literalForm "adoration" .  <A> skosxl:labelRelation <B> . |

#### B.4.4. 注记

##### B.4.4.1. 此模式的细化

如上所述，`skosxl:labelRelation` 属性充当一个扩展点，可被细化为更具体的标注场景。

在下面的示例中，某第三方细化了属性 `skos:labelRelation` 以表达首字母缩略词关系，并用它来表达 "FAO" 是 "Food and Agriculture Organization" 的首字母缩略词这一事实。

| 示例 89（一致） |
| --- |
| # First define an extension to skosxl:labelRelation  ex:acronym rdfs:subPropertyOf skosxl:labelRelation .    # Now use it  <A> rdf:type skosxl:Label ; skosxl:literalForm "FAO"@en .  <B> rdf:type skosxl:Label ; skosxl:literalForm "Food and Agriculture Organization"@en .  <B> ex:acronym <A> . |

注意，对称属性的子属性不一定是对称的。

### B.5. SKOS-XL 模式概览

下表给出 SKOS-XL 词汇表的概览。

### B.5.1 SKOS-XL 数据模型中的类

| skosxl:Label | |
| --- | --- |
| URI： | `http://www.w3.org/2008/05/skos-xl#Label` |
| 定义： | B.2 节 skosxl:Label 类 |
| 标签： | Label（标签） |
| 超类： | 施加于 `skosxl:literalForm` 之上、基数恰好为 1 的限定 |
| 不相交的类： | `skos:Collection` `skos:Concept` `skos:ConceptScheme` |

### B.5.2. SKOS-XL 数据模型中的属性

| skosxl:altLabel | |
| --- | --- |
| URI： | `http://www.w3.org/2008/05/skos-xl#altLabel` |
| 定义： | B.3 节 首选、备选与隐藏的 skosxl:Label |
| 标签： | alternative label（备选标签） |
| 值域： | `skosxl:Label` |
| skosxl:hiddenLabel | |
| URI： | `http://www.w3.org/2008/05/skos-xl#hiddenLabel` |
| 定义： | B.3 节 首选、备选与隐藏的 skosxl:Label |
| 标签： | hidden label（隐藏标签） |
| 值域： | `skosxl:Label` |
| skosxl:labelRelation | |
| URI： | `http://www.w3.org/2008/05/skos-xl#labelRelation` |
| 定义： | B.4 节 skosxl:Label 之间的链接 |
| 标签： | label relation（标签关系） |
| 定义域： | `skosxl:Label` |
| 值域： | `skosxl:Label` |
| 其他特征： | 对称（Symmetric） |
| skosxl:literalForm | |
| URI： | `http://www.w3.org/2008/05/skos-xl#literalForm` |
| 定义： | B.2 节 skosxl:Label 类 |
| 标签： | literal form（字面量形式） |
| 定义域： | `skosxl:Label` |
| skosxl:prefLabel | |
| URI： | `http://www.w3.org/2008/05/skos-xl#prefLabel` |
| 定义： | B.3 节 首选、备选与隐藏的 skosxl:Label |
| 标签： | preferred label（首选标签） |
| 值域： | `skosxl:Label` |

---

## 附录 C. SKOS 与 SKOS-XL 命名空间文档

依照《Architecture of the World Wide Web, Volume One》[WEBARCH]，"命名空间文档"（namespace document）是"包含关于命名空间中词项的、机器可用和/或人类可用的有用信息的信息资源"。

SKOS 词汇表是一个由命名空间 URI `http://www.w3.org/2004/02/skos/core#` 标识的概念性资源。SKOS 词汇表的规范性定义载于 SKOS 参考（即本文档）。

下列命名空间文档提供 SKOS 词汇表的其他表示形式：

### C.1. SKOS 命名空间文档——HTML 变体（规范性）

SKOS 词汇表被汇总于 SKOS 命名空间文档——HTML 变体（SKOS Namespace Document - HTML Variant）[SKOS-HTML]，该文档从命名空间 URI `http://www.w3.org/2004/02/skos/core#` 出发，采用《Best Practice Recipes for Publishing Vocabularies》[RECIPES] 的配方 3（Recipe 3）经内容协商（content negotiation）提供服务。需要 HTML 或 XHTML 的客户端应在 HTTP 请求中包含适当的 "Accept" 头。或者，也可以直接引用 SKOS 命名空间文档——HTML 变体的 URI 来访问它：`http://www.w3.org/TR/skos-reference/skos.html`。

SKOS 命名空间文档——HTML 变体复制了本文档的附录 A SKOS 属性与类。

### C.2. SKOS 命名空间文档——RDF/XML 变体（规范性）

SKOS 命名空间文档——RDF/XML 变体（SKOS Namespace Document - RDF/XML Variant）[SKOS-RDF]（在可能的范围内）把 SKOS 词汇表和数据模型表达为 RDF 三元组。它采用《Best Practice Recipes for Publishing Vocabularies》[RECIPES] 的配方 3 经内容协商提供服务。需要 RDF/XML 的客户端应在 HTTP 请求中包含适当的 "Accept" 头。或者，也可以直接引用该 RDF 模式的 URI 来访问（并下载）它：`http://www.w3.org/TR/skos-reference/skos.rdf`。

由于 SKOS 数据模型的所有陈述不可能都表达为 RDF 三元组，该模式构成 SKOS 参考的一个规范性子集。该 RDF 模式定义一个 OWL Full 本体 [OWL-SEMANTICS] [OWL-REFERENCE]。SKOS 词汇表可以定义为该本体的实例。

### C.3. SKOS RDF 模式——OWL 1 DL 子集（说明性）

为了便于希望在 OWL DL 约束之内工作的工具和应用，SKOS RDF 模式——OWL 1 DL 子集（SKOS RDF Schema - OWL 1 DL Sub-set）[SKOS-RDF-OWL1-DL] 提供了一个经过修改的、说明性的、符合这些约束的模式。注意，此模式是通过删除表示违反 OWL DL 约束之公理的三元组而获得的。也可以执行其他的裁剪。

SKOS OWL 1 DL 子集可通过引用其 URI 获得：`http://www.w3.org/TR/skos-reference/skos-owl1-dl.rdf`

### C.4. SKOS-XL 命名空间文档——HTML 变体（规范性）

SKOS-XL 词汇表被汇总于 SKOS-XL 命名空间文档——HTML 变体（SKOS-XL Namespace Document - HTML Variant）[SKOS-XL-HTML]，该文档从命名空间 URI `http://www.w3.org/2008/05/skos-xl#` 出发，采用《Best Practice Recipes for Publishing Vocabularies》[RECIPES] 的配方 3 经内容协商提供服务。需要 HTML 或 XHTML 的客户端应在 HTTP 请求中包含适当的 "Accept" 头。或者，也可以直接引用 SKOS-XL 命名空间文档——HTML 变体的 URI 来访问它：`http://www.w3.org/TR/skos-reference/skos-xl.html`。

SKOS-XL 命名空间文档——HTML 变体复制了本文档的附录 B.5 SKOS-XL 模式概览。

### C.5. SKOS-XL 命名空间文档——RDF/XML 变体（规范性）

此 RDF 模式文档（在可能的范围内）把 SKOS 词汇表和数据模型表达为 RDF 三元组。它从命名空间 URI `http://www.w3.org/2008/05/skos-xl#` 出发，采用《Best Practice Recipes for Publishing Vocabularies》[RECIPES] 的配方 3 经内容协商提供服务。需要 RDF/XML 的客户端应在 HTTP 请求中包含适当的 "Accept" 头。或者，也可以直接引用该 RDF 模式的 URI 来访问（并下载）它：`http://www.w3.org/TR/skos-reference/skos-xl.rdf`。

---

## 附录 D. SKOS 命名空间：一则历史注记

SKOS 模式使用命名空间 http://www.w3.org/2004/02/skos/core# 定义词汇表。此命名空间曾用于定义最初的 SKOS 模式，该模式是本推荐标准的起点。由此导致的结果是，机器可读模式先前版本中存在的若干元素已从当前版本中移除。在若干情形下，模式中的元素的定义或语义发生了变化。

保留现有的 SKOS 命名空间，避免了已在使用 SKOS 模式的现有 KOS 的一些问题。然而，用户应当知晓 `skos:broader`（和 `skos:narrower`）语义上的变化，这些变化可能影响 SKOS 应用。

对于被移除的元素，模式中没有表达显式的弃用公理。不过，SKOS 模式的历史版本可从 SKOS 网站"version history"页面获取，且从该词汇表新近版本中移除的元素列出如下：

- `skos:symbol`
- `skos:prefSymbol`
- `skos:altSymbol`
- `skos:CollectableProperty`
- `skos:subject`
- `skos:isSubjectOf`
- `skos:primarySubject`
- `skos:isPrimarySubjectOf`
- `skos:subjectIndicator`

在 `skos:broader` 和 `skos:narrower` 的情形下，词汇表元素的语义已经改变——这些属性不再被声明为传递的。因此，下面的蕴涵不成立。

| 示例 90（非蕴涵） |
| --- |
| <A> skos:broader <B> .  <B> skos:broader <C> .  **不蕴涵**  <A> skos:broader <C> . |

本规范提供了 `skos:broader` 的一个传递超属性——`skos:broaderTransitive`——用于在 `skos:broader` 关系的传递闭包之上进行查询。类似地，还为 `skos:narrower` 的传递闭包之上的查询提供了属性——`skos:narrowerTransitive`。

---

[图：Valid XHTML + RDFa 认证图标，图见原文档]

（全文完 · 55 页）
