# OMG ODM 本体定义元模型规范（中文全译）

> 原文：OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf ｜ 来源：对象管理组（OMG），www.omg.org ｜ 原文页数：362 页 ｜ 本卷：chunk-01（原文第 1–71 页）

===== [原文第 1 页] =====

日期：2014 年 9 月
本体定义元模型（Ontology Definition Metamodel）
版本 1.1
OMG 文档编号：formal/2014-09-02
标准文档 URL：http://www.omg.org/spec/ODM/1.1/
规范性机器可读文件：
http://www.omg.org/spec/ODM/20131101/ODM-metamodels.xmi
http://www.omg.org/spec/ODM/20131101/RDFProfile.xmi
http://www.omg.org/spec/ODM/20131101/OWLProfile.xmi
http://www.omg.org/spec/ODM/20131101/RDFLibrary.xmi
http://www.omg.org/spec/ODM/20131101/XSDLibrary.xmi
http://www.omg.org/spec/ODM/20131101/OWLLibrary.xmi

===== [原文第 2 页] =====

Copyright © 2009-2014, 88Solutions
Copyright © 2013-2014, ACORD
Copyright © 2009-2014, Adaptive, Inc.
Copyright © 2009-2014, California Institute of Technology. United States Government sponsorship acknowledged.
Copyright © 2005-2012, Computer Sciences Corporation
Copyright © 2009-2014, Deere & Company
Copyright © 2005-2014, International Business Machines Corporation
Copyright © 2013-2014, Institute for Defense Analyses
Copyright © 2009-2014, Object Management Group, Inc.
Copyright © 2011-2014, No Magic, Inc.
Copyright © 2005-2012, Raytheon Company
Copyright © 2005-2011, Sandpiper Software, Inc.
Copyright © 2009-2014, Sparx Systems Pty Ltd
Copyright © 2011-2014, Thematix Partners LLC

规范的使用——条款、条件与声明
本文档中的材料按下列条款、条件和声明详细说明了一项对象管理组（Object Management Group，OMG）规范。本文档不表示承诺在任何公司的产品中实现本规范的任何部分。本文档所含信息随时可能变更，恕不另行通知。

许可
上述公司已授予对象管理组（OMG）一项非独占、免版税、已付清、全球范围的许可，允许其复制和分发本文档，并修改本文档和分发修改后版本的副本。上述各版权持有者均已同意：任何人仅因使用了本文所载规范或使计算机软件遵循该规范，不应被视为侵犯了任一此类版权持有者在所含材料中的版权。
在遵守下述全部条款和条件的前提下，本规范版权所有者在此授予您一项已付清、非独占、不可转让、永久、全球范围的许可（不含再许可授予权），允许您使用本规范来创建和分发基于本规范的软件和专用规范，并按照《版权法》（Copyright Act）的规定使用、复制和分发本规范；但须满足：(1) 上述版权声明与本许可声明均出现在本规范的任何副本上；(2) 对规范的使用仅出于信息目的，不得将其复制或张贴到任何联网计算机上、不得在任何媒体上广播，亦不得以商业目的转售或转让；(3) 不得对本规范进行任何修改。若您违反上述任何条款或条件，本有限许可将自动终止，恕不另行通知。许可终止后，您应立即销毁您持有或控制的全部规范副本。

专利
特此提请采用者注意：遵循或采用 OMG 规范可能需要使用某项受专利权保护的发明。OMG 不负责识别任何 OMG 规范可能需要获得许可的专利，也不负责对提请其注意的这些专利的法律有效性或范围进行法律调查。OMG 规范仅具前瞻性和建议性。潜在使用者应自行保护自己免受专利侵权的责任。

===== [原文第 3 页] =====

一般使用限制
未经授权使用本规范可能违反版权法、商标法以及通信法规和条例。本文档包含受版权保护的信息。版权所有，保留所有权利。未经版权所有者许可，本文档中受版权保护的任何部分不得以任何形式或任何手段——图形、电子或机械手段，包括复印、录音、磁带录制或信息存储与检索系统——复制或使用。

免责声明
虽然本出版物被认为准确，但按"现状"（AS IS）提供，并可能包含错误或印刷错误。对象管理组与上述公司对本出版物不作任何明示或默示的保证，包括但不限于任何关于所有权或权益的保证、关于适销性的默示保证或关于特定目的或用途适用性的保证。对于本文所含错误，或任何用户或任何第三方在与本材料的提供、性能或使用相关的过程中遭受的直接的、间接的、附带性的、特殊的、后果性的、信赖性的或补偿性的损害（包括利润、收入、数据或使用的损失），即使已被告知发生此类损害的可能性，对象管理组或上述任何公司概不承担责任。
使用本规范开发的软件，其质量和性能的全部风险由您自行承担。本免责声明构成授予您的本规范使用许可的必要组成部分。

受限权利说明
美国政府对本材料的使用、复制或披露受以下条款限制：《国防部联邦采购条例补充》DFARS 252.227-7013《技术数据和计算机软件权利》条款第 (c)(1)(ii) 项，或 48 C.F.R. 52.227-19《商业计算机软件——受限权利》条款第 (c)(1) 和 (c)(2) 项，或 48 C.F.R. 227.7202-2 及其后续版本，或《联邦采购条例》48 C.F.R. 12.212 及其后续版本（以适用者为准）。本规范的版权所有者如上文所列，可通过对象管理组联系，地址：Object Management Group, 109 Highland Avenue, Needham, MA 02494, U.S.A.

商标
IMM®、MDA®、Model Driven Architecture®、UML®、UML Cube logo®、OMG Logo®、CORBA® 和 XMI® 是对象管理组（Object Management Group, Inc.）的注册商标；Object Management Group™、OMG™、Unified Modeling Language™、Model Driven Architecture Logo™、Model Driven Architecture Diagram™、CORBA logos™、XMI Logo™、CWM™、CWM Logo™、IIOP™、MOF™ 和 OMG Interface Definition Language (IDL)™ 是对象管理组的商标。文中提及的所有其他产品或公司名称仅用于标识目的，且可能分别是其各自所有者的商标。

合规性
上述版权持有者确认，对象管理组（自行或通过其指定方）过去是、并且将来始终是唯一有权授权计算机软件的开发者、供应商和销售商使用认证标志、商标或其他特殊标志来表明与本材料合规的实体。
在本许可条款下开发的软件，当且仅当其合规性质与本规范中所述的适用合规点完全匹配时，方可声称与本规范合规或一致。仅部分匹配适用合规点的软件只能声称"基于本规范"，不得声称与本规范合规或一致。若对象管理组制定或批准了测试套件，则使用本规范开发的软件只有顺利通过该测试套件，方可声称与本规范合规或一致。

===== [原文第 4 页] =====

OMG 问题报告程序
所有 OMG 规范都接受持续评审与改进。作为该过程的一部分，我们鼓励读者通过主页 http://www.omg.org 上"Documents（文档）— Report a Bug/Issue（报告缺陷/问题）"（http://www.omg.org/report_issue.htm）中列出的问题报告表单，报告他们发现的任何歧义、不一致或不准确之处。

===== [原文第 5 页] =====

目录
前言 ………… ix
1 范围 ………… 1
2 一致性 ………… 2
3 规范性引用文件 ………… 3
4 术语和定义 ………… 5
5 符号 ………… 8
6 补充信息 ………… 9
6.1 对已采纳 OMG 规范的变更 ………… 9
6.2 如何阅读本规范 ………… 10
6.3 概念验证 ………… 10
6.4 致谢 ………… 11
7 使用场景与目标 ………… 13
7.1 引言 ………… 13
7.2 视角 ………… 13
7.2.1 以模型为中心的视角 ………… 14
7.2.2 以应用为中心的视角 ………… 15
7.3 使用场景 ………… 16
7.4 业务应用 ………… 17
7.4.1 运行时互操作 ………… 17
7.4.2 应用生成 ………… 18
7.4.3 本体生命周期 ………… 19
7.5 分析型应用 ………… 20
7.5.1 涌现性质发现 ………… 20
7.5.2 复杂数据集交换 ………… 20
7.6 工程应用 ………… 21
7.6.1 信息系统开发 ………… 21
7.6.2 本体工程 ………… 21
7.7 通用本体与工具的目标 ………… 22
8 设计原则 ………… 25

本体定义元模型（ODM），v1.1　i

===== [原文第 6 页] =====

8.1 设计原则 ………… 25
8.2 为什么不直接使用或扩展 UML 2.0 元模型？ ………… 25
8.3 组件元模型选择 ………… 26
8.4 元模型间的关系 ………… 27
8.4.1 翻译的必要性 ………… 27
8.4.2 UML 档案（Profile） ………… 27
8.4.3 映射 ………… 28
8.4.4 映射是说明性的，而非规范性的 ………… 28
8.5 为什么选择 Common Logic 而不是 OCL？ ………… 28
8.6 为什么选择 EMOF？ ………… 29
8.7 M1 层问题 ………… 29
9 ODM 概述 ………… 31
10 RDF 元模型 ………… 33
10.1 概述 ………… 33
10.1.1 组织结构 ………… 33
10.1.2 设计考量 ………… 33
10.2 RDF 三元组 ………… 34
10.2.1 BlankNode ………… 35
10.2.2 Node ………… 36
10.2.3 RDFProperty ………… 36
10.2.4 RDFSResource ………… 37
10.2.5 RDF Triple（RDF 三元组） ………… 37
10.2.6 IRI ………… 38
10.2.7 ReferenceNode ………… 39
10.3 RDF 字面量 ………… 39
10.3.1 RDFSResource（扩充定义） ………… 40
10.3.2 Literal（字面量） ………… 40
10.4 RDF 语句 ………… 41
10.4.1 RDFProperty（扩充定义） ………… 41
10.4.2 RDFSResource（扩充定义） ………… 41
10.4.3 RDFStatement ………… 42
10.4.4 Triple（扩充定义） ………… 42
10.5 类与实用元素 ………… 42
10.5.1 RDFSClass ………… 43
10.5.2 RDFSDatatype ………… 44
10.5.3 RDFSResource（扩充定义） ………… 45
10.6 RDF 属性 ………… 45
10.6.1 RDFProperty（扩充定义） ………… 46
10.6.2 RDFSClass（扩充定义） ………… 46

ii　本体定义元模型（ODM），v1.1

===== [原文第 7 页] =====

10.7 容器与集合 ………… 47
10.7.1 RDFAlt ………… 47
10.7.2 RDFBag ………… 48
10.7.3 RDFList ………… 48
10.7.4 RDFSContainer ………… 49
10.7.5 RDFSContainerMembershipProperty ………… 49
10.7.6 RDFSeq ………… 49
10.7.7 RDFSResource（扩充定义） ………… 50
10.8 RDF 源、数据集、文档与命名空间 ………… 50
10.8.1 Document ………… 53
10.8.2 Namespace ………… 53
10.8.3 NamespaceDefinition ………… 54
10.8.4 Triple ………… 54
10.8.5 NamedGraph ………… 55
10.8.6 Graph ………… 55
10.8.7 Dataset ………… 56
10.8.8 Source ………… 56
11 OWL 元模型 ………… 59
11.1 概述 ………… 59
11.1.1 OWL 元模型的组织结构 ………… 59
11.1.2 设计考量 ………… 61
11.2 OWLBase 包——OWL 本体 ………… 61
11.2.1 OWLOntology ………… 61
11.2.2 RDFSLiteral（扩充定义） ………… 63
11.3 OWLBase 包——类表达式 ………… 63
11.3.1 ClassExpression ………… 65
11.3.2 ComplementClass ………… 66
11.3.3 EnumeratedClass ………… 66
11.3.4 Individual ………… 67
11.3.5 OWLClass ………… 68
11.3.6 IntersectionClass ………… 68
11.3.7 UnionClass ………… 68
11.3.8 限制（Restrictions） ………… 69
11.4 OWLBase 包——属性 ………… 75
11.4.1 OWLAnnotationProperty ………… 76
11.4.2 OWLDatatypeProperty ………… 77
11.4.3 OWLObjectProperty ………… 77
11.4.4 OWLOntologyProperty ………… 78
11.4.5 Property ………… 79
11.5 OWLBase 包——个体 ………… 79
11.5.1 OWLAllDifferent ………… 80
11.6 OWLBase 包——数据类型与数据范围 ………… 81
11.6.1 DataRange ………… 83

本体定义元模型（ODM），v1.1　iii

===== [原文第 8 页] =====

11.6.2 OWLDatatype ………… 83
11.6.3 OWLDataEnumeration ………… 83
11.6.4 DatatypeRestriction ………… 84
11.6.5 UnionDatatype ………… 85
11.6.6 IntersectionDatatype ………… 85
11.6.7 ComplementDatatype ………… 86
11.7 OWLBase 包——OWL 全域 ………… 86
11.7.1 OWLUniverse ………… 87
11.7.2 OWLOntology（扩充定义） ………… 87
11.8 OWLDL 包——OWL DL 一致性约束 ………… 88
11.8.1 OWL DL 中的类 ………… 88
11.8.2 OWL DL 限制 ………… 89
11.8.3 OWL DL 属性约束 ………… 89
11.9 OWLFull 包——OWL Full 一致性约束 ………… 91
12 Common Logic 元模型 ………… 93
12.1 概述 ………… 93
12.1.1 设计考量 ………… 93
12.1.2 建模说明 ………… 94
12.2 短语图 ………… 94
12.2.1 Comment ………… 94
12.2.2 ExclusionSet ………… 95
12.2.3 Identifier ………… 95
12.2.4 Importation ………… 96
12.2.5 Module ………… 97
12.2.6 Name ………… 98
12.2.7 Phrase ………… 99
12.2.8 Sentence ………… 99
12.2.9 Text ………… 100
12.3 项图 ………… 101
12.3.1 Argument ………… 102
12.3.2 CommentedTerm ………… 102
12.3.3 FunctionalTerm ………… 103
12.3.4 SequenceMarker ………… 103
12.3.5 Term ………… 104
12.4 原子图 ………… 104
12.4.1 Atom ………… 105
12.4.2 AtomicSentence ………… 105
12.4.3 Equation ………… 106
12.5 句子图 ………… 106
12.5.1 Biconditional ………… 107
12.5.2 BooleanSentence ………… 108
12.5.3 CommentedSentence ………… 108
12.5.4 Conjunction ………… 108

iv　本体定义元模型（ODM），v1.1

===== [原文第 9 页] =====

12.5.5 Disjunction ………… 109
12.5.6 ExistentialQuantification ………… 110
12.5.7 Implication ………… 110
12.5.8 IrregularSentence ………… 111
12.5.9 Negation ………… 111
12.5.10 QuantifiedSentence ………… 112
12.5.11 UniversalQuantification ………… 112
12.6 布尔句子图 ………… 113
12.7 量化句子图 ………… 113
12.7.1 Binding ………… 114
12.8 CL 元模型元素及其解释汇总 ………… 115
13 主题图元模型 ………… 117
13.1 总则 ………… 117
13.2 主题图构造 ………… 117
13.2.1 TopicMapConstruct ………… 118
13.2.2 ReifiableConstruct ………… 118
13.2.3 TopicMap ………… 119
13.2.4 Topic ………… 119
13.2.5 Association ………… 121
13.3 范围与类型 ………… 122
13.3.1 ScopeAble ………… 122
13.3.2 TypeAble ………… 123
13.3.3 AssociationRole ………… 123
13.3.4 Occurrence ………… 124
13.3.5 TopicName ………… 125
13.3.6 Variant ………… 126
13.4 已发布主体 ………… 126
13.4.1 主题间的类型—实例关系 ………… 127
13.4.2 主题间的子类型—超类型关系 ………… 128
13.5 示例 ………… 128
14 RDF 与 OWL 的 UML 档案 ………… 131
14.1 总则 ………… 131
14.2 RDF 的 UML 档案 ………… 131
14.2.1 RDF 档案包 ………… 131
14.2.2 RDF 数据集、文档与源 ………… 132
14.2.3 RDF 语句 ………… 137
14.2.4 ReificationKind ………… 144
14.2.5 字面量 ………… 145
14.2.6 类与数据类型 ………… 149
14.2.7 RDF 中的属性 ………… 153
14.2.8 容器与集合 ………… 161

本体定义元模型（ODM），v1.1　v

===== [原文第 10 页] =====

14.2.9 带标签与命名的资源 ………… 162
14.3 OWL 的 UML 档案 ………… 165
14.3.1 OWL 档案包 ………… 165
14.3.2 OWL 本体 ………… 165
14.3.3 OWL 注释属性 ………… 166
14.3.4 OWL 本体属性 ………… 167
14.3.5 类表达式 ………… 171
14.3.6 属性 ………… 193
14.3.7 个体 ………… 200
14.3.8 数据类型与数据范围 ………… 204
15 主题图档案 ………… 213
15.1 总则 ………… 213
15.2 构造型 ………… 213
15.2.1 Topic Map（主题图） ………… 213
15.2.2 Topic（主题） ………… 213
15.2.3 Association（关联） ………… 214
15.2.4 Characteristics（特征） ………… 214
15.3 抽象基类 ………… 215
15.3.1 TopicMapElement ………… 216
15.3.2 Scoped Element（带范围的元素） ………… 216
15.3.3 TypedElement（带类型的元素） ………… 216
15.4 示例 ………… 217
16 主题图到 OWL 的映射 ………… 219
16.1 概述 ………… 219
16.2 主题图到 OWL Full 的映射 ………… 219
16.2.1 概述 ………… 219
16.2.2 封装构造：TopicMap ………… 221
16.2.3 最一般结构：TopicMapConstruct ………… 222
16.2.4 多个标识符到 SameAs 的映射 ………… 224
16.2.5 Topic 到 OWL Class ………… 224
16.2.6 Subtype 到 Subclass ………… 225
16.2.7 Topic 到 Property ………… 226
16.2.8 Topic 到 Individual ………… 226
16.2.9 主题的主体标识符 ………… 227
16.2.10 主题的主体定位器 ………… 228
16.2.11 Association 到 Individual ………… 228
16.2.12 Association Role 到 Property ………… 229
16.2.13 Occurrence 到 Property ………… 230
16.2.14 Topic Name 到对象属性，Variant 到属性值 ………… 231
16.2.15 Scope 到属性值 ………… 233
16.3 OWL 到主题图的映射 ………… 233
16.3.1 封装构造：OWLOntology ………… 234

vi　本体定义元模型（ODM），v1.1
===== [原文第 11 页] =====

16.3.2 Class 到 Topic ………… 235
16.3.3 由 URI 标识的 Class ………… 235
16.3.4 Restriction 到 Topic ………… 235
16.3.5 Individual 到 Topic ………… 236
16.3.6 层次结构：RDFSsubclassOf ………… 236
16.3.7 对象属性到关联类型 ………… 237
16.3.8 对象属性实例语句到关联实例 ………… 237
16.3.9 数据属性到 Occurrence ………… 238
16.3.10 数据属性实例语句到 Occurrence ………… 238
16.3.11 SameAs、EquivalentClass、EquivalentProperty ………… 239
17 RDFS 与 OWL 到 CL 的映射 ………… 241
17.1 概述 ………… 241
17.2 RDFS 到 CL 的映射 ………… 241
17.2.1 RDF 三元组 ………… 241
17.2.2 RDF 字面量 ………… 242
17.2.3 RDF URI 与图 ………… 242
17.2.4 RDF 列表 ………… 243
17.2.5 RDF Schema ………… 243
17.2.6 RDFS 语义 ………… 244
17.3 OWL 到 CL 的映射 ………… 246
17.4 用 MOF QVT 表达的 RDFS 到 CL 映射 ………… 256
18 参考文献（非规范性） ………… 259
附录 A——RDF 与 OWL 的基础库（M1） ………… 261
附录 B——概念实体关系建模 ………… 273
附录 C——一个描述逻辑元模型 ………… 279
附录 D——UML 到 OWL 的映射 ………… 293
附录 E——映射：说明性而非规范性 ………… 341
附录 F——业务命名元模型与 ODM 的关系 ………… 343
附录 G——MOF QVT：简要教程 ………… 347

本体定义元模型（ODM），v1.1　vii

===== [原文第 12 页] =====

viii　本体定义元模型（ODM），v1.1

===== [原文第 13 页] =====

前言
关于对象管理组（OMG）
OMG
对象管理组（Object Management Group, Inc.，OMG）成立于 1989 年，是一个开放成员资格的非营利计算机行业标准联盟，负责制定和维护计算机行业规范，以支持在分布式异构环境中运行的可互操作、可移植、可复用的企业应用。其成员包括信息技术供应商、最终用户、政府机构和学术界。
OMG 成员公司遵循一套成熟的开放过程来编写、采纳和维护其规范。OMG 规范实现模型驱动体系结构（Model Driven Architecture®，MDA®），通过覆盖多种操作系统、编程语言、中间件与网络基础设施以及软件开发环境的全生命周期企业集成方法，使投资回报率（ROI）最大化。OMG 的规范包括：UML®（统一建模语言，Unified Modeling Language™）、CORBA®（公共对象请求代理体系结构，Common Object Request Broker Architecture）、CWM™（公共仓库元模型，Common Warehouse Metamodel），以及面向数十个垂直市场的行业特定标准。
有关 OMG 的更多信息见 http://www.omg.org/。
OMG 规范
如前所述，OMG 规范涵盖中间件、建模和垂直领域框架。所有 OMG 正式规范均可从以下 URL 获取：
http://www.omg.org/spec
规范按以下类别组织：
业务建模规范
中间件规范
- CORBA/IIOP
- 数据分发服务（Data Distribution Services）
- 专用 CORBA（Specialized CORBA）
IDL/语言映射规范
建模与元数据规范
- UML、MOF、CWM、XMI
- UML 档案（UML Profile）
现代化（Modernization）规范

本体定义元模型（ODM），v1.1　ix

===== [原文第 14 页] =====

平台无关模型（Platform Independent Model，PIM）、平台特定模型（Platform Specific Model，PSM）、接口规范
- CORBAServices（CORBA 服务）
- CORBAFacilities（CORBA 公共设施）
OMG 领域规范
CORBA 嵌入式智能规范
CORBA 安全规范
OMG 的全部正式规范均可从我们的网站免费下载。（实现 OMG 规范的产品可向各供应商获取。）规范副本有 PostScript 和 PDF 两种格式，可从上文所述的规范目录获取，或联系对象管理集团（Object Management Group, Inc.）：
OMG 总部
109 Highland Avenue
Needham, MA 02494
USA
电话：+1-781-444-0404
传真：+1-781-444-0320
电子邮件：pubs@omg.org
部分 OMG 规范同时也是 ISO 标准。请查询 http://www.iso.org。
问题
鼓励读者将本规范的任何技术问题或编辑问题/缺陷报告至 http://www.omg.org/report_issue.htm。

x　本体定义元模型（ODM），v1.1

===== [原文第 15 页] =====

1 范围
本规范的作者相信，本规范为一组极其重要的能力奠定了基础，这些能力支撑基于模型驱动体系结构（MDA）的软件工程，即业务语义的表示、管理、互操作与应用的形式化奠基。
ODM 规范为潜在用户提供了诸多益处，包括：
- 在设计并实现概念模型时，表达力、复杂性与形式上有多种可选层次：从熟悉的 UML 与 ER 方法，到以描述逻辑或一阶逻辑表示的形式化本体。
- 以形式逻辑为基础，为所支持的知识表示语言提供基于标准的模型论语义，足以使推理引擎理解、验证并应用使用 ODM 开发的本体。
- 提供档案与映射，不仅足以支持以各种形式化方法独立开发的模型之间的交换，还能够以迄今不可行的方式进行一致性检查与验证。
- 为一系列将 MDA 与语义网技术相结合的规范奠定基础，以支持语义网服务、基于本体与策略的通信及互操作，以及一般的声明式、基于策略的应用。
本规范定义了一组相互独立的元模型、相关的档案以及这些元模型之间的映射，它们对应若干本体与主题图定义的国际标准，同时也支持捕获概念性知识的传统建模范式，例如实体—关系建模。
ODM 适用于知识表示、概念建模、形式化分类体系开发与本体定义，并通过与 UML 和 MOF 的映射，使各种企业模型能够作为本体开发的起点。基于 ODM 的本体可用于支持：
- 异构计算机系统之间的知识交换，
- 以本体和知识库进行知识表示，
- 规定作为推理引擎输入或输出的表达式。
ODM 并不旨在涵盖：
- 证明论或推理规则的规范，
- 异构计算机系统所用语种之间翻译与变换的规范，
- 自由逻辑（free logic），
- 条件逻辑（conditional logic），
- 在逻辑"论域"中的符号与"现实世界"中的个体之间建立关系的方法，
- 与使用 ODM 所载知识表示形式体系相关的可计算性问题（例如优化、效率、可处理性等）。

本体定义元模型（ODM），v1.1　1

===== [原文第 16 页] =====

2 一致性
本体定义元模型区分了若干合规点（compliance point）。它们包括：
1. 不合规（None 或 Not Compliant），指所论应用不遵循某个特定元模型——该元模型由为特定包或包集合规定的抽象语法、良构性规则、语义和表示法所定义。
2. 合规（Compliant），指实现完全遵循特定包或包集合的抽象语法、良构性规则、语义和表示法。
3. 交换（Interchange），指实现提供 [2] 中规定的合规性，并能够使用符合 ODM 包的 XMI 交换元模型实例。
希望提供/声明与 ODM 最低程度合规的实现有若干可能的切入点。这些切入点要求遵循以下基础元模型包之一：
- RDFBase 元模型包（RDFBase 是资源描述框架（RDF）元模型包的一个子包）。
- 主题图（TM）元模型包。
- 公共逻辑（CL）元模型包。
某一实现要声称 ODM 合规，必须按上文第 2 条的定义合规地实现这三个包之一。
对 RDF 元模型包，供应商有若干合规选项。这些选项包括：
- 仅 RDFBase（RDFBase Only）——如上所述，该包包含核心 RDF 支持所需的元素集合，例如支持三元组存储（triple store）实现所必需的元素；其重点是 RDF 概念与抽象语法 [RDF Concepts] 文档中定义的构造集合。
- RDFBase + RDFWeb——提供核心 RDF 支持，并将这些概念适配到万维网。
- RDFBase + RDFS——将实现重点从核心 RDF 转移到 RDF Schema（RDFS），如 [RDF Schema] 所规定。
- RDF（完整）——指实现支持这三个子包中定义的全部概念，即适配到 Web 的 RDF Schema。
OWL 元模型包有两个可能的合规点。二者都要求对整个 RDF 包（包括 RDFWeb 组件）的支持。它们包括：
- OWLBase + OWLDL——重点在于描述逻辑应用，对本体施加约束以换取 DL 可判定性。
- OWLBase + OWLFull——重点在于更具表达力的应用，而非蕴涵的可判定性。
ODM 合规选项的完整集合汇总于表 2.1。
注：本规范的映射条款是说明性的。

2　本体定义元模型（ODM），v1.1

===== [原文第 17 页] =====

表 2.1 - 合规点汇总
| **合规点** | **有效选项** |
|---|---|
| 仅 RDFBase | 不合规、合规、交换 |
| RDFBase + RDFWeb | 不合规、合规、交换 |
| RDFBase + RDFS | 不合规、合规、交换 |
| RDF（完整） | 不合规、合规、交换 |
| 面向语义网的 OWLBase + OWLDL（需要 RDF） | 不合规、合规、交换 |
| OWLBase + OWLFull（需要 RDF） | 不合规、合规、交换 |
| CL 元模型 | 不合规、合规、交换 |
| 主题图元模型 | 不合规、合规、交换 |
| RDF 的 UML 档案 | 不合规、合规、交换 |
| OWL 的 UML 档案（需要 RDF 的 UML 档案） | 不合规、合规、交换 |
| 主题图的 UML 档案 | 不合规、合规、交换 |
| 从 UML 到 OWL 的映射 | 不合规、合规（单向、双向） |
| 从主题图到 OWL 的映射 | 不合规、合规（单向、双向） |
| 从 RDFS 和 OWL 到 CL 的映射 | 不合规、合规 |

3 规范性引用文件
下列规范性文件通过本文中的引用而成为本规范的条款。对于注明日期的引用文件，其后来的任何修改单或修订版均不适用。
[ISO 646] ISO/IEC 646:1991, Information technology -- ISO 7-bit coded character set for information interchange.
[ISO 2382] ISO/IEC 2382-15:1999, Information technology -- Vocabulary -- Part 15: Programming languages.
[ISO 10646] ISO/IEC 10646:2003, Information technology -- Universal Multiple-Octet Coded Character Set (UCS).
[ISO 14977] ISO/IEC 14977, Information technology -- Syntactic metalanguage -- Extended BNF.
[ISO 24707] ISO/IEC FDIS 24707:2007(E) Information technology – Common Logic (Common Logic) – A framework for a family of logic-based languages. Available at http://cl.tamu.edu/.
[MOF] Meta Object Facility (MOF) Core Specification, Version 2.4.1. OMG Specification, formal/2013-06-01. Latest version is available at http://www.omg.org/spec/MOF/2.4.1/.

本体定义元模型（ODM），v1.1　3

===== [原文第 18 页] =====

[MOF QVT] Meta Object Facility (MOF) 2.0 Query/View/Transformation Specification, Version 1.0, formal/08-04-03. Available at http://www.omg.org/spec/QVT/1.0/.
[MOF XMI] MOF 2.0/XMI (XML Metadata Interchange) Mapping Specification, v2.1.1. OMG Available Specification, formal/07-12-01. Available at http://www.omg.org/docs/formal/07-12-01.pdf.
[OCL] Object Constraint Language. OMG Available Specification Version 2.0, formal/2006-05-01. Available at http://www.omg.org/docs/formal/06-05-01.pdf
[OWL S&AS] OWL Web Ontology Language Semantics and Abstract Syntax. W3C Recommendation 10 February 2004, Peter F. Patel-Schneider, Patrick Hayes, Ian Horrocks, eds. Latest version is available at http://www.w3.org/TR/owl-semantics/.
[RDF Concepts] Resource Description Framework (RDF): Concepts and Abstract Syntax. Graham Klyne and Jeremy J. Carroll, Editors. W3C Recommendation, 10 February 2004. Latest version is available at http://www.w3.org/TR/rdf-concepts/.
[RDF MIME Type] MIME Media Types, The Internet Assigned Numbers Authority (IANA). This document is http://www.iana.org/assignments/media-types/. The registration for application/rdf+xml is archived at http://www.w3.org/2001/sw/RDFCore/mediatype-registration.
[RDF Primer] RDF Primer. Frank Manola and Eric Miller, Editors. W3C Recommendation, 10 February 2004. Latest version is available at http://www.w3.org/TR/rdf-primer/.
[RDF Schema] RDF Vocabulary Description Language 1.0: RDF Schema. Dan Brickley and R.V. Guha, Editors. W3C Recommendation, 10 February 2004. Latest version is available at http://www.w3.org/TR/rdf-schema/.
[RDF Semantics] RDF Semantics. Patrick Hayes, Editor, W3C Recommendation, 10 February 2004. Latest version available at http://www.w3.org/TR/rdf-mt/.
[RDF Syntax] RDF/XML Syntax Specification (Revised). Dave Beckett, Editor, W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-rdf-syntax-grammar-20040210/. Latest version available at http://www.w3.org/TR/rdf-syntax-grammar/.
[RFC2396] IETF (Internet Engineering Task Force) RFC 2396: Uniform Resource Identifiers (URI): Generic Syntax, eds. T. Berners-Lee, R. Fielding, L. Masinter. August 1998.
[RFC2732] RFC 2732 - Format for Literal IPv6 Addresses in URL's, R. Hinden, B. Carpenter and L. Masinter, IETF, December 1999. This document is http://www.isi.edu/in-notes/rfc2732.txt.
[RFC3066] RFC 3066 - Tags for the Identification of Languages, H. Alvestrand, The Internet Society, January 2001. This document is http://www.isi.edu/in-notes/rfc3066.txt.
[TMDM] ISO/IEC 13250-2: Topic Maps – Data Model, 2005-12-16. Latest version is available at http://www.isotopicmaps.org/sam/sam-model/.
[UML2] [UML2] Unified Modeling Language: Superstructure, version 2.4.1. OMG Specification, formal/2011-08-06. Available at http://www.omg.org/spec/UML/2.4.1/.
[Unicode] The Unicode Standard, Version 3, The Unicode Consortium, Addison-Wesley, 2000. ISBN 0-201-61633-5, as updated from time to time by the publication of new versions. (See http://www.unicode.org/unicode/standard/versions/ for the latest version and additional information on versions of the standard and of the Unicode Character Database).
[XLINK] XML Linking Language (XLink) Version 1.0, W3C Recommendation 27 June 2001, http://www.w3.org/TR/xlink/.

4　本体定义元模型（ODM），v1.1

===== [原文第 19 页] =====

[XML Schema Datatypes] XML Schema Part 2: Datatypes. W3C Recommendation 02 May 2000. Latest version is available at http://www.w3.org/TR/xmlschema-2/.
[XMLNS] Namespaces in XML; W3C Recommendation, 14 January 1999. Latest version is available at http://www.w3.org/TR/1999/REC-xml-names-19990114/.
[XTM] ISO/IEC FCD 13250-3: Topic Maps – XML Syntax, 2006-05-02. Latest version is available at http://www.isotopicmaps.org/sam/sam-xtm/.

4 术语和定义
Complete MOF（CMOF，完整 MOF）
CMOF 即完整 MOF 模型，是用来规定其他元模型（如 UML2）的模型。它由 EMOF 与 UML 的 Core::Constructs 构建而成。CMOF 包不定义任何自己的类，而是将各包与其扩展合并在一起，共同定义基本的元建模能力。
Common Logic（CL，公共逻辑）
公共逻辑是面向信息交换与传输的一阶逻辑框架。该框架允许有多种不同的语法形式，称为方言（dialect），它们都能以一个共同的基于 XML 的语法表达，并共享单一的语义。
Computation Independent Model（CIM，计算无关模型）
计算无关模型是从计算无关视点对系统的一种视图。CIM 不展示系统结构的细节。CIM 有时被称为领域模型（domain model），其规定中使用相关领域从业者所熟悉的词汇表。从软件工程的视角看，某些本体本质上就是 CIM。
Description Logics（DL，描述逻辑）
描述逻辑是量身定制的知识表示语言，用于表达关于概念与概念层次的知识，通常表示传统一阶逻辑的一个可判定子集。描述逻辑系统已被用于构建多种应用，包括概念建模、信息集成、查询机制、视图维护、软件管理系统、规划系统、配置系统以及自然语言理解。Web 本体语言（OWL）是描述逻辑族知识表示语言的一员。
Entity-Relationship（ER，实体—关系）
ER（实体—关系）图是一种图形化建模表示法，用于说明一个领域中实体之间的相互关系。ER 图通常使用符号表示三类不同的信息：框通常用于表示实体，菱形通常用于表示关系，椭圆用于表示属性。
Essential MOF（EMOF，本质 MOF）
本质 MOF 是 MOF 的子集，与面向对象编程语言和 XML 中的设施最为对应。它为将 MOF 模型映射到诸如 JMI 和 XMI 等实现提供了一个直接的框架，适用于简单元模型。EMOF 的一个主要目标是允许用简单的概念定义简单的元模型，同时（通过 MOF 中通常的类扩展机制）支持使用 CMOF 进行更复杂的元建模的扩展。

本体定义元模型（ODM），v1.1　5

===== [原文第 20 页] =====

interpretation（解释）
论域中的个体与模型中的符号及关系之间的一种关系，使得该模型表达关于这些个体的真理。
Knowledge Interchange Format（KIF，知识交换格式）
知识交换格式（KIF）是一种面向计算机的语言，用于在不同系统之间交换知识。它具有声明式语义（即该表示中表达式的含义无需借助操作这些表达式的解释器即可理解）；它在逻辑上是全面的（即它提供对一阶谓词演算中任意句子的表达）；它提供对"关于知识表示的知识"的表示；它提供对非单调推理规则的表示；它还提供对象、函数和关系的定义。KIF 于 20 世纪 80 年代末和 90 年代初在 DARPA 知识共享计划（Knowledge Sharing Effort）的支持下开发。今天在使用中的 KIF 有若干"变体"，最著名的版本包括：ANSI KIF（即 Knowledge Interchange Format dpANS, NCITS.T2/98-004, http://logic.stanford.edu/kif/dpans.html）和 KIF Reference（即 KIF 参考手册 3.0 版，http://www-ksl.stanford.edu/knowledge-sharing/papers/kif.ps）。就本 ODM 规范而言，对 KIF 的引用应视为对本规范"非规范性引用"子条款中所引 KIF 3.0 参考手册的引用。
Meta-Object Facility（MOF，元对象设施）
元对象设施（MOF）是一项已被采纳的 OMG 标准，提供元数据管理框架以及一组元数据服务，以支持模型与元数据驱动系统的开发和互操作。使用 MOF 的此类系统的例子包括建模与开发工具、数据仓库系统、元数据存储库等。就本 ODM 规范而言，对 MOF 的引用应视为对上文"规范性引用文件"中所引 Meta-Object Facility 2.0 Core 规范的引用。
Object Constraint Language（OCL，对象约束语言）
对象约束语言（OCL）是一项已被采纳的 OMG 标准，是用于描述 UML 模型上表达式的形式语言。这些表达式通常规定被建模系统必须满足的不变条件，或对模型中所描述对象的查询。注意，OCL 表达式求值时不产生副作用，即其求值不能改变相应执行系统的状态。就本 ODM 规范而言，对 OCL 的引用应视为对上文"规范性引用文件"中所引 UML 2.0 对象约束语言规范的引用。
Ontology Definition Metamodel（ODM，本体定义元模型）
本规范所定义的本体定义元模型（ODM）是一族 MOF 元模型、这些元模型之间以及与 UML 之间往来的映射，再加上一组档案（profile），使得能够借助基于 UML 的工具进行本体建模。构成 ODM 的各元模型反映了若干标准知识表示与概念建模语言的抽象语法，这些语言中，有的最近已被其他国际标准组织采纳（例如 W3C 的 RDF 和 OWL），有的正在被采纳过程中（例如 ISO 的 Common Logic 和主题图），有的被视为行业事实标准（非规范性的 ER 与 DL 附录）。
Platform Independent Model（PIM，平台无关模型）
平台无关模型是从平台无关视点对系统的一种视图。PIM 表现出指定程度的平台无关性，从而适合与若干同类平台配合使用。平台的例子涵盖虚拟机、编程语言、部署平台直到应用，具体取决于建模者和被建模应用的视角。
Platform Specific Model（PSM，平台特定模型）
平台特定模型是从平台特定视点对系统的一种视图。PSM 将 PIM 中的规定与规定该系统如何使用某一特定类型平台的细节相结合。

6　本体定义元模型（ODM），v1.1
===== [原文第 21 页] =====

Resource Description Framework（RDF，资源描述框架）
资源描述框架（RDF）是万维网联盟标准化的用于在 Web 上表示信息的框架。RDF 具有反映简单图数据模型的抽象语法，以及具有严格定义的蕴涵（entailment）概念的形式语义，为 RDF 数据中严谨的演绎推理奠定了基础。其词汇表完全可扩展，以带有可选片段标识符的 URI（URI 引用，或 URIrefs）为基础。就本 ODM 规范而言，对 RDF 的引用应视为对万维网联盟提供的一组 RDF 建议的引用，尤其是上文"规范性引用文件"中所引的 RDF 概念与抽象语法建议。
RDF Schema（RDFS）
RDF 的词汇描述语言 RDF Schema 是 RDF 的一种语义扩展。它提供了描述相关资源组以及这些资源之间关系的机制。这些资源被用来确定其他资源的特征，例如属性的域和值域。RDF 词汇描述语言的类与属性系统类似于 Java 等面向对象编程语言的类型系统。RDF 与许多此类系统的不同之处在于：RDF 词汇描述语言不是以类的实例可能具有哪些属性来定义类，而是以属性所适用的资源类来描述属性。就本 ODM 规范而言，对 RDF Schema 的引用应视为对万维网联盟提供的一组 RDF 建议的引用，尤其是上文"规范性引用文件"中所引的《RDF Vocabulary Description Language 1.0: RDF Schema》建议。
Topic Maps（TM，主题图）
主题图提供了一个模型和文法，用于表示用来定义主题的信息资源的结构，以及主题之间的关联（关系）。名称、资源和关系被称为抽象主体（subject）的特征，这些抽象主体称为主题（topic）。主题在其特征所处的范围（scope）内拥有这些特征：即名称和资源被视为其名称、资源与关系特征的受限上下文。采用这种文法的一个或多个相互关联的文档称为"主题图（topic map）"。就本 ODM 规范而言，对主题图的引用应视为对上文"规范性引用文件"中所引 ISO 标准草案的引用。
traditional first order logic（传统一阶逻辑）
通常由罗素（Russell）、怀特海（Whitehead）、皮亚诺（Peano）和皮尔士（Pierce）描述的传统代数（或数学）形式的逻辑，处理量化、否定以及严格为真或为假的命题中所表达的逻辑关系。它明确排除对关系的推理，并排除将同一名称既用作个体名义用作关系名。
Unified Modeling Language（UML，统一建模语言）
统一建模语言是一项已被采纳的 OMG 标准，是用于对系统制品进行规约、构造和文档化的可视化语言。它是一种通用建模语言，可与所有主要的对象和构件方法配合使用，并可应用于所有应用领域（如卫生、金融、电信、航空航天）和实现平台（如 J2EE、.NET）。就本 ODM 规范而言，对 UML 的引用应视为对上文"规范性引用文件"中所引 UML 2.0 Infrastructure 与 Superstructure 规范的引用。
universe of discourse（论域）
逻辑语言的量词被理解为在其上取值的一个非空集合。有时称为"domain of discourse（讨论域）"。
Web Ontology Language（OWL）
OWL Web 本体语言面向需要处理信息内容而非仅仅向人呈现信息的应用。OWL 可用来显式表示词汇表中术语的含义以及这些术语之间的关系。这种术语及其相互关系的表示称为本体。OWL 在表达含义和语义方面比 XML、RDF 和 RDF-S 拥有更多设施，因此 OWL 在 Web 上表示机器可解读内容的能力超越了这些

本体定义元模型（ODM），v1.1　7

===== [原文第 22 页] =====

语言。OWL 有三个表达力递增的子语言：OWL Lite、OWL DL 和 OWL Full。就本 ODM 规范而言，对 OWL 的引用应视为对万维网联盟提供的一组 OWL 建议的引用，尤其是上文"规范性引用文件"中所引的 OWL Web 本体语言语义与抽象语法建议。
XML Metadata Interchange（XMI，XML 元数据交换）
XMI 是一种广泛使用的交换格式，用于以 XML 共享对象。以 XML 共享对象是建立在以 XML 共享数据之上的综合解决方案。XMI 适用于多种多样的对象：分析（UML）、软件（Java、C++）、构件（EJB、IDL、CORBA 构件模型）和数据库（CWM）。就本 ODM 规范而言，对 XMI 的引用应视为对上文"规范性引用文件"中所引 XML 元数据交换（XMI）2.0 规范的引用。
eXtended Markup Language（XML，可扩展标记语言）
可扩展标记语言（XML）是一种简单、非常灵活的文本格式，衍生自 SGML（ISO 8879）。XML 最初设计用于应对大规模电子出版的挑战，如今在 Web 及其他场合上种类繁多的数据交换中发挥着日益重要的作用。RDF 和 OWL 以 XML 为基础在 Web 上表示业务语义。相关 W3C 建议在 RDF 和 OWL 文档中以及上文"规范性引用文件"之下被引用。
5 符号
CIM 计算无关模型（Computation Independent Model）
CL 公共逻辑（Common Logic）
DL 描述逻辑（Description Logics）
ER 实体—关系（Entity-Relationship）
FOL 一阶逻辑（First Order Logic）
IRI 国际化资源标识符（Internationalized Resource Identifier）
ISO/IEC 国际标准化组织/国际电工委员会（International Organization for Standardization / International Electrotechnical Commission）
KIF 知识交换格式（Knowledge Interchange Format）
MDA 模型驱动体系结构（Model Driven Architecture）
MOF 元对象设施 2.0（Meta-Object Facility 2.0）
OCL UML 2.0 对象约束语言（UML 2.0 Object Constraint Language）
ODM 本体定义元模型（Ontology Definition Metamodel）
OMG 对象管理组（Object Management Group）
OWL Web 本体语言（Web Ontology Language）
OWL DL OWL 的描述逻辑方言（The Description Logics dialect of OWL）
OWL Full 表达力最强的 OWL 方言（The most expressive dialect of OWL）
PIM 平台无关模型（Platform Independent Model）
PSM 平台特定模型（Platform Specific Model）
QVT 查询/视图/变换（Query / View / Transformation）
RDF 资源描述框架（Resource Description Framework）

8　本体定义元模型（ODM），v1.1

===== [原文第 23 页] =====

RDFS RDF Schema（RDF 模式）
RFP 征求建议书（Request for Proposal）
SW 语义网（Semantic Web）
TFOL 传统一阶逻辑（Traditional First Order Logic）
TM 主题图（Topic Maps）
UML 统一建模语言 2.0（Unified Modeling Language 2.0）
URI 统一资源标识符（Uniform Resource Identifier）
XMI XML 元数据交换（XML Metadata Interchange）
XML 可扩展标记语言（eXtended Markup Language）
6 补充信息
6.1 对已采纳 OMG 规范的变更
在 UML 2.0 规范 [UML2] 子条款 9.10.1 中，实例规约（instance specification）被显式定义为具有一个或多个分类器："如果指定了多个分类器，则该实例被所有这些分类器所分类。"
MOF 2.0 [MOF] 复用并扩展了 UML 基础设施库中的某些核心包，其中包括定义了实例规约的 Core::Abstractions 包。本质 MOF（EMOF）合并了 Core::Basic 包——包括 UML Infrastructure 中 Core::Abstractions 包关于实例规约的定义——并加入若干新能力，包括 MOF 反射（MOF Reflection）。MOF 2.0 规范的第 12.1 节通过以下陈述显式复用了该定义："EMOF 原样复用 UML 2.0 基础设施库中的 Basic 包作为元模型结构，不作任何扩展，尽管它确实引入了一些约束。"第 12.2 节则指出"模型元素的描述与 UML 2.0 Infrastructure 中的完全相同，此处不再重复。"第 12.4 节引入的约束集合未提及实例或实例规约，因此，从 UML 复用的元模型结构就实例而言、特别是就多重分类（multiple classification）的定义而言未作改变。
MOF 规范中至少有三处不支持如上所述由实例规约建模的运行时实例，其中：
- MOF 规范中 Constructs 的语义域模型（图 15.1）遗漏了 InstanceSpecification 与其分类器之间的关系。
- 在同一图中，从 ClassInstance 到 Class 的 classifier 关联端的多重性为 1 而非 1..*。
- 操作 Reflection::Element::getMetaClass() : Class 是单值的。
这对于本规范所定义的这组元模型、尤其是 RDF 与 OWL 元模型而言是一个问题。具体细节在第 10 章"RDF 元模型"和第 11 章"OWL 元模型"的正文中注明。
作者认为这是 MOF 规范中的一个已知问题（见问题单 #9466 的记录），并期望它在 MOF 的未来修订中得到解决，特别是通过正在编制的"SMOF"（语义 MOF）RFP。因此，本文所含规范性元模型假定 MOF（SMOF）支持多重分类。附录 F 针对那些选择在 MOF 规范的后续版本充分解决此问题之前就实现 ODM 的供应商，提供了与我们所发现的与此问题相关的变通方案。

本体定义元模型（ODM），v1.1　9

===== [原文第 24 页] =====

6.2 如何阅读本规范
本规范开头的九章是说明性的，提供了本规范如何满足 RFP 要求的讨论（本章）、使用场景与目标的高层摘要（第 7 章）、设计原理（第 8 章），以及构成本体定义元模型的这组元模型的总体结构（第 9 章）。
第 10 章描述一组用于开发资源描述框架（RDF）词汇表的 MOF 元模型（规范性）。
第 11 章描述一组用于开发 Web 本体语言（OWL）本体的 MOF 元模型（规范性）。
第 12 章描述一个用于以公共逻辑（CL）语言族开发更具表达力的一阶逻辑（FOL）本体的 MOF 元模型（规范性）。
第 13 章描述一个用于开发主题图的 MOF 元模型（规范性）。
第 14 章描述 RDF 与 OWL 的 UML 档案（规范性）。
第 15 章描述主题图的 UML 档案（规范性）。
第 16 章使用 MOF QVT 提供主题图与 OWL 之间的映射（说明性）。
第 17 章提供 RDF 与 OWL 到 CL 中的嵌入（说明性）。
第 18 章包含对其他工作的非规范性引用。
附录 A 描述使用 RDF 与 OWL 元模型所必需的模型库元素（M1），以及供 RDF 与 OWL 档案使用的相关但独立的库元素（规范性）。
附录 B 描述支持概念 ER 建模的 UML 扩展（说明性）。
附录 C 描述一个面向一般描述逻辑的 MOF 元模型（说明性）。
附录 D 使用 MOF QVT 提供 UML 与 OWL 之间的映射（说明性）。
附录 E 讨论与将映射作为本规范的说明性而非规范性组件相关的问题（说明性）。
附录 F 讨论 ODM 与业务命名（Business Nomenclature）之间的关系（说明性）。
附录 G 提供 MOF QVT 的使用及其在本规范中应用的简短教程（说明性）。
6.3 概念验证
DSTC Pty Ltd. 开展了一项为期七年的企业分布式系统技术研究计划，其中的重大项目专注于知识表示。DSTC Pty Ltd. 在 MOF、XMI 和 UML 的标准化、实现与使用方面拥有丰富经验。DSTC 自 1996 年至 2005 年 6 月开发基于 MOF 的工具。
DSTC 开发了以下原型来验证本规范的部分内容：
- Web-KB 是对本规范所表示的许多概念的非 MOF 实现。它可在互联网上在线演示：www.webkb.org。
- 本规范所呈模型的部分内容使用 DSTC 的 dMOF 产品（MOF 1.3）和 DSTC 的 TokTok 产品（HUTN 1.0）实现，以验证该模型的表达能力。

10　本体定义元模型（ODM），v1.1

===== [原文第 25 页] =====

IBM 开发了以下工具，它们在一定程度上验证了本规范的部分内容：
- IBM Semantics Toolkit 是一个用于本体及相应实例的存储、操作、查询与推理的工具包。可从 http://alphaworks.ibm.com/tech/semanticstk 下载。
- EODM 是一个用于操作和推理 OWL 本体与 RDF 词汇表的工具，使用从 OWL 与 RDFS 元模型生成的基于 EMF 的 Java API。可从 http://alphaworks.ibm.com/tech/semanticstk 下载。EODM 已作为开源 Eclipse Modeling Framework 子项目发布（联系方：xieguot@cn.ibm.com），并可能在今年晚些时候被 Eclipse 项目 MDT 族中的新 ODM 项目取代。
Sandpiper Software 自 1999 年以来一直在开发支持基于 UML 的知识表示的技术与工具。Sandpiper 开发了以下验证本规范部分内容的产品：
- Visual Ontology Modeler（VOM）v1.5 是符合 UML 1.x/MOF 1.x 的 IBM Rational Rose 插件，支持以 UML 进行基于构件的本体建模，并支持 OWL 本体的正向与逆向工程。
- 针对 UML2、MOF2 的下一代支持，以及面向 RDFS/OWL 和 CL 本体的 ODM 合规支持与 CL 约束编辑器正在开发中，包括向 Eclipse/EMF、IBM Rational Software Architect（RSA）的迁移，以及与 No Magic 的 MagicDraw 等其他符合 UML2 的建模环境的集成。
- 本 ODM 1.0 规范所反映的 ODM 元模型与档案，将于今年晚些时候（2008 年）作为开源开发的基础提供给新的 Eclipse MDT ODM 项目。
6.4 致谢
最初向 OMG 提交本规范的公司如下：
- IBM
- Sandpiper Software, Inc.
以下其他公司与组织为本规范的修订作出了重要贡献：
- 88Solutions
- ACORD
- Adaptive, Inc.
- California Institute of Technology (NASA/JPL)
- Computer Sciences Corporation
- Deere & Company
- Institute for Defense Analyses
- No Magic, Inc.
- Raytheon Company
- Sparx Systems Pty Ltd
- Thematix Partners LLC
- U.S. National Institute of Standards and Technology (NIST)
以下其他公司与组织支持本规范：
- AT&T Government Solutions
- Commissariat a l'Energie Atomique (CEA)

本体定义元模型（ODM），v1.1　11

===== [原文第 26 页] =====

- 空间数据系统咨询委员会（Consultative Committee for Space Data systems，CCSDS）
- Data Access Technologies / Model Driven Solutions
- DSTC Pty. Ltd.
- 佛罗里达人类与机器认知研究所（Florida Institute for Human and Machine Cognition，IHMC）
- France Telecom（法国电信）
- Freie Universitat Berlin（柏林自由大学）
- Gentleware AG
- Hewlett-Packard Company（惠普公司）
- Honeywell International Inc.（霍尼韦尔国际公司）
- Hyperion
- IKAN Group
- Institut AIFB, Universität Karlsruhe (TH)（卡尔斯鲁厄大学 AIFB 研究所）
- Mercury Computer Systems
- MetaMatrix
- MetLife（大都会人寿）
- Stanford University, Knowledge Systems Laboratory (KSL)（斯坦福大学知识系统实验室）
- Tokyo Electric Power Company（东京电力公司）
- UMTP
- University of Aberdeen（阿伯丁大学）

12　本体定义元模型（ODM），v1.1

===== [原文第 27 页] =====

7 使用场景与目标
7.1 引言
本章给出的使用场景突出了本体中那些对基于本体的应用而言代表重要设计考量的特性。它们还说明了 ODM 若干特性与功能的动机，并深入说明了用户何时可以将其本体的表达力限制在基于描述逻辑的方法上，以及何时可能需要额外的表达力（例如来自一阶逻辑的表达力）。这组例子并不追求穷尽。其目标是足够广泛地覆盖 ODM 打算支持的各种应用，使 ODM 用户在选择 ODM 的哪些部分满足其开发需求与目标时能够作出明智决策。
这一分析可与 W3C Web 本体工作组（W3C 2003）所做的类似分析相比较。我们认为 W3C（2003）考虑的六个用例和八个目标为本规范（ODM）提供了补充性的、在某些情形下相互重叠的例子、使用场景与目标。
7.2 视角
为了确保对使用场景及其相关示例应用有相对完整的刻画，我们使用一组刻画该领域的视角来评估覆盖面。表 7.1 给出这些视角的概览。
表 7.1 - 本分析所考虑的使用本体的应用的视角
| **视角** | **一个极端** | **另一个极端** |
|---|---|---|
| 权威性水平（Level of Authoritativeness） | 权威性最低——较宽泛、定义较浅的本体 | 权威性最高——较窄、定义较深的本体 |
| 结构来源（Source of Structure） | 被动（超然，Transcendent）——结构起源于系统之外 | 主动（内在，Immanent）——结构从数据或应用中涌现 |
| 形式化程度（Degree of Formality） | 非形式化，或以分类体系为主 | 形式化，具有严格定义的类型、关系以及理论或公理 |
| 模型动态性（Model Dynamics） | 只读，本体是静态的 | 易变，本体是流动且不断变化的 |
| 实例动态性（Instance Dynamics） | 只读，资源实例是静态的 | 易变，资源实例持续变化 |
| 控制/可管理程度（Control / Degree of Manageability） | 面向外部，公开（很少或没有控制权） | 面向内部，私有（完全控制） |
| 应用可变性（Application Changeability） | 静态（周期性更新） | 动态 |
| 耦合度（Coupling） | 松耦合 | 紧耦合 |
| 集成焦点（Integration Focus） | 信息集成 | 应用集成 |
| 生命周期用法（Lifecycle Usage） | 设计时 | 运行时 |

本体定义元模型（ODM），v1.1　13

===== [原文第 28 页] =====

本体（ontology）是对某一领域的概念化（conceptualization）的规约；对同一领域可能存在代表不同概念化的多个不同本体。本体之间还可能因与不同规约相关的成本—收益权衡而互不相同。与概念化相关的视角称为以模型为中心（model centric）的视角。
本体还可以在软件开发过程中以不同方式使用。反映本体如何参与软件开发过程的视角称为以应用为中心（application centric）的视角。
7.2.1 以模型为中心的视角
以模型为中心的视角刻画本体本身，关注本体的结构、形式体系与动态性；它们是：
- 权威性水平
- 结构来源
- 形式化程度
- 模型动态性
- 实例动态性
权威性水平
开发本体所依据的概念化总是由某人所产出。如果本体由负责规定该概念化的组织开发，那么它可能是权威性的（definitive），因而具有高度权威。如果本体的开发远离定义该概念化的组织，其权威性可能不高。
高度权威的本体通常是将要使用它们的组织的制度性结构的组成部分。如果概念化很复杂，深入开发其规约往往物有所值。但如果主管机构的权限有限，其规约通常边界清晰且可能相对狭窄。
不具权威性的本体往往是宽泛的，因为创建者可以从许多概念化中挑选最易获得的概念，且通常深度不足。这类本体从用户视角看可能不可靠，因此可能无法吸引足够资源来对其进行详细开发。
SNOMED（脚注 1：http://www.snomed.org）是一个非常庞大且具有权威性的本体。元素周期表非常权威，但规模很小。不过，它可以安全地用作物理学或化学中更大本体的组成部分。用于演示或教学目的的本体，如 Wine Ontology（脚注 2：http://www.w3.org/2001/sw/WebOnt/guide-src/wine.owl），权威性不高。表 7.1 本身可被视为一个目前不太权威的本体。如果其中的分类在本体社区获得广泛使用，表 7.1 中的本体将变得更具权威性。
结构来源
本体描述的是可以在某种软件中实现的结构。在某些情形下，该结构代表为互操作所需的、已发布的交战规则（rules of engagement），只能由被授权者以广而告之的方式修订。换言之，本体是在使用它的应用之外开发的；变更通过已发布的修订过程系统地进行。这样的本体称为超然（transcendent）本体。SNOMED 是由医学界各管理机构定义的超然本体。电子商务交换通常由超然本体支撑。
（脚注 1：http://www.snomed.org）
（脚注 2：http://www.w3.org/2001/sw/WebOnt/guide-src/wine.owl）

14　本体定义元模型（ODM），v1.1

===== [原文第 29 页] =====

另一种情形是，结构可以由源自内容知识的模式来定义，由应用实例化或推断。从内容中涌现出来的本体称为内在（immanent）本体。例子包括数据挖掘与分析类应用所使用的本体，例如处理新闻源（news feeds）的金融或市场分析工具。从这类新闻源中提取的主题集合可能定义该本体的结构，虽然特定主题的结构变化可能不大，但新主题可能引发剧烈的结构变化。例如，公司可能聘用一位新高管，但其管理结构保持不变；而战争的爆发会带来剧烈变化，万维网或移动电话等新技术的引入也是如此。使用类似能力的其他应用包括客户关系管理应用（如 Amazon 所使用的），以及搜索和安全应用（例如用于检测可能指示信用卡欺诈使用的异常活动模式的应用）。
形式化程度
形式化程度指概念化规约的形式化水平，其范围从高度非形式化或以分类体系为主，到可能包含复杂子类/超类关系但没有形式公理表达的语义网络，再到包含高度形式化公理以显式定义概念的本体。SNOMED 是分类体系型的，美国劳工统计局使用的标准产业分类系统（SIC）亦然；而 Gruber 和 Olsen（1994）等工程本体则是高度形式化的。
模型动态性
所有本体都有结构，而结构很可能随时间演化。如果本体是超然的，其维护组织可能决定作出变更；对于内在本体，新的模式可能从数据中涌现。问题是：结构多长时间变化一次？模型动态性维度的一个极端是结构很少变化的稳定或只读本体。元素周期表在结构上是稳定的，交战规则一般也是如此。SNOMED 相对稳定，SIC 也是（由于美国经济在此期间的变化，SIC 在 60 年后正被北美产业分类系统（NAICS）缓慢取代）。
模型动态性的另一个极端是结构易变、经常变化的本体。支撑澳大利亚税务会计的本体在模型层面将是易变的，因为税收制度性事实体系可能随任何一次预算案而变化，有时相当剧烈。
实例动态性
本体通常包含一个由类和属性构成的系统（即结构），由实例（即外延）填充。与模型动态性一样，实例知识可以是稳定的（只读）或易变的。元素周期表在实例层面（即特定元素）与模型层面（如稀有气体或稀土元素）都是稳定的。新元素是可能的，但很少被发现。另一方面，支撑电子商务交换的本体在实例层面是易变的，但在模型层面则未必。基于 Z39.50 的应用在模型动态性方面非常稳定，但实例动态性方面易变。图书馆的馆藏不断更新轮换。
7.2.2 以应用为中心的视角
以应用为中心的视角关注应用如何使用和操控本体，它们是：
- 控制/可管理程度
- 应用可变性
- 耦合度
- 集成焦点
- 生命周期用法

本体定义元模型（ODM），v1.1　15

===== [原文第 30 页] =====

控制/可管理程度
这一维度考虑的是由谁决定何时以及对本体作出多大改变。一个极端是负责本体的机构对变更拥有唯一决定权（面向内部）。SIC 是面向内部的。之所以需要变更，是因为美国经济的结构多年来发生了变化，但由劳工统计局决定如何以及何时引入变更。
另一个极端是本体的变更由外部机构强制要求（面向外部）。在美国，金融行业的本体被 2002 年《萨班斯—奥克斯利法案》（Sarbanes-Oxley Act）要求变更，而许多领域的本体变更由 2001 年世贸中心袭击后不久通过的《爱国者法案》（Patriot Act）强制规定。由会计师行业协会管理的税务本体，会随着相关税收法规被政府修改而须变更。
应用可变性
本体可以在应用中使用。应用可以一次性开发（静态），如电子商务交易所，并作周期性更新。另一个极端是应用可以被动态构建（动态），例如在运行时组合 Web 服务的应用。
耦合度
这一维度描述承诺遵守共享本体的各应用之间耦合的紧密程度。电子商务交换中的应用是紧耦合的，因为它们必须在运行时互操作。在另一个极端，使用元素周期表或工程数学本体的各应用在运行时可能毫无共同之处。它们是松耦合的，仅仅因为共享一个组件。
集成焦点
某些本体规定的是互操作的结构而非内容。不含使用属性集（use attribute sets）的 Z39.50 是一个很好的例子。MPEG-21 多媒体框架是另一个例子。它规定多媒体对象的结构而不涉及其内容。这一极端称为应用集成（application integration），因为它们可用于把程序连接起来，使一个程序的输出成为另一个程序的有效输入。
另一些本体规定内容结构。例如，本体可以规定共享知识库的结构，供交换共享对象信息的主体（agent）使用。这一极端称为信息集成（information integration）。用于集成的本体既可以面向应用，也可以面向信息。
生命周期用法
本体可以在软件生命周期的规约或设计阶段被应用使用，而不一定在运行时显式使用。在工程或科学应用的规约中使用元素周期表或工程数学本体是设计时使用的例子。在大型电子商务交换中，交换机构可以检查每条消息以确认其是否符合本体、若符合则是哪个版本，然后将消息连同证书发送给接收方，从而免去各参与方自行做这些检查。在这种情形下，本体是在运行时使用的。
7.3 使用场景
正如可以预料的，某些视角倾向于相互关联，形成具有相似特征的应用领域。我们的分析（汇总于表 7.2）识别出三个主要的应用类型聚类，它们共享视角取值：
- 业务应用（Business Applications）具有超然的结构来源、高度的形式化，以及相对于几乎所有用户的外部控制。

16　本体定义元模型（ODM），v1.1
===== [原文第 31 页] =====

- 分析型应用（Analytic Applications）具有高度可变且灵活的本体，使用大量以只读为主的大规模实例数据。
- 工程应用（Engineering Applications）具有超然的结构来源，但用户主要从内部对其进行控制，且被认为更具权威性。
表 7.2 - 使用场景的视角取值
| **用例** | **权威性** | **结构** | **形式化** | **模型动态性** | **实例动态性** | **控制** | **变更** | **耦合** | **焦点** | **生命周期** |
|---|---|---|---|---|---|---|---|---|---|---|
| 7.4 业务应用 |  | 超然 | 形式化 |  |  | 外部 |  |  |  |  |
| 7.4.1 运行时互操作 | 最弱/宽泛 | 超然 | 形式化 | 只读 | 易变 | 外部 | 静态 | 紧 | 信息 | 运行时 |
| 7.4.2 应用生成 | 最强/深入 | 超然 | 形式化 | 只读 | 只读 | 外部 | 静态 | 松 | 应用 | 全部 |
| 7.4.3 本体生命周期 | 中等/宽泛且深入 | 超然 | 半形式化/形式化 | 只读 | 只读 | 外部 | 静态 | 紧 | 信息 | 运行时 |
| 7.5 分析型应用 |  |  |  | 易变 | 只读 |  | 动态 | 灵活 |  |  |
| 7.5.1 涌现性质发现 | 宽泛且深入 | 内在 | 非形式化 | 易变 | 只读 | 内部与外部 | 动态 | 灵活 | 信息 | 运行时 |
| 7.5.2 复杂数据集交换 | 宽泛且深入 | 内在 | 非形式化 | 易变 | 只读/易变 | 内部与外部 | 动态 | 灵活 | 信息 | 运行时 |
| 7.6 工程应用 | 宽泛且深入 | 超然 |  |  |  | 内部 |  |  |  |  |
| 7.6.1 信息系统开发 | 宽泛且深入 | 超然 | 半形式化/形式化 | 只读 | 易变 | 内部 | 演化中 | 紧 | 信息 | 设计时 |
| 7.6.2 本体工程 | 宽泛且深入 | 超然 | 半形式化/形式化 | 易变 | 易变 | 内部 | 演化中 | 灵活 | ???（原文如此） | 设计时 |

7.4 业务应用
7.4.1 运行时互操作
面向外部的信息互操作应用的典型特征是实现这些应用的各组件之间强解耦。它们专门聚焦于信息而非应用集成（此处我们把某些语义网服务应用也归入此类，它们可能涉及词汇表、服务和过程的组合，但不一定涉及 API 或数据库模式）。由于使用它们的社区必须事先就本体达成一致，其应用往往是静态的而非动态的。

本体定义元模型（ODM），v1.1　17

===== [原文第 32 页] =====

驱动这些场景刻画的视角包括：
- 本体必须足够权威以支撑相应投资。
- 控制权是否在社区成员之外。
- 本体开发与使用是否存在设计时组成部分。
- 实现本体的知识库与信息资源是否在运行时被修改（由于在这些情形下结构来源保持相对不变，或本体仅以高度受控、有限的方式被改动）。
这些应用可能需要利用实现本体的本体与知识库的中间件中介，可能位于防火墙两侧——在下一代 Web 服务与电子商务体系结构以及其他跨组织应用中，例如：
- 用于语义奠基的信息互操作，支持高度分布、组织内与组织间、且潜在社区成员动态参与的环境（如多个应急服务组织为应对特定危机而临时协同），各组织目标多样且常常相互冲突。
- 用于语义奠基的信息与计算资源的发现与组合，包括 Web 服务（适用于业务过程集成与网格计算）。
在基于 EDI 或 Z39.50 等有状态协议的电子商务交换应用中，存在多个参与者扮演角色、通过发送和接收内容指向一个共同世界的消息来执行动作。
在这些情形下，我们设想若干主体和/或应用使用完全规约好的本体彼此互操作。对跨多个异构数据库的查询互操作的支持被视为本场景的一部分。
虽然支撑这类应用的本体需求十分广泛，但关键特性包括：
- 表示情境性概念的能力，如 参与者/角色—行动—对象—状态（player/actor – role – action – object – state）。
- 同一概念和关系需要多种表示和/或视图的必要性。
- 关注点分离，例如将与特定接口、协议、过程和服务相关的词汇表和语义与领域语义相分离。
- 服务在运行时检查消息对本体的承诺（commitment）。这些社区可能有数千个自主的参与者，因此任何参与者都无法信任其他参与者会发送正确承诺于本体的消息。
7.4.2 应用生成
一个共同的世界观、论域或领域由一组本体描述，为某些主体、服务和/或应用的使用提供所需的上下文或情境环境。这些应用可能在很大型的组织内部聚焦，例如在某家拥有多个松耦合诊所的特定医院内，但更可能是多组织或跨组织的应用。特征包括：
- 权威性环境，资源与应用之间的耦合比权威性较低或涉及更宽泛领域的情形更紧，尽管在整体连续谱上可能处于"较松"的一侧。
- 在各组织间共享的本体从标准视角受到高度控制，但可由使用它们的各组织在约定参数内特化。

18　本体定义元模型（ODM），v1.1

===== [原文第 33 页] =====

- 实现本体的知识库很可能在运行时被动态修改、被应用使用或推断所得的新元数据扩充。
- 本体本身可能更深入而狭窄，定义中形式化程度高，聚焦于所关注的具体领域或与该领域相关的概念和视角。
例如：
- 面向安全、物流、制造、金融服务或其他行业的动态合规与策略管理应用。
- 跨临床环境共享临床观察、检验结果、医学影像、处方与非处方药物信息（带相互作用解析支持）、相关保险覆盖信息等的应用，使真正的连续性患者照护成为可能。
需求：
- 应用所使用的本体在与外部组织和构件互操作处可能被完全规约，但在交互为内部之处未必完全规约。
- 可能需要表示优先级与先后次序操作、时间与时态相关性、个体无意义的广域（bulk）领域、丰富的制造过程等概念知识，以及其他复杂概念，具体取决于领域和应用需求。
7.4.3 本体生命周期
在本场景中，我们关注的活动以概念知识分析、捕获、表示与维护为主要目标。本体库应能支持适用于知识型应用、智能主体和语义网服务的丰富本体。例子包括：
- 为法律、行政和历史目的对本体进行维护、存储和归档，
- 测试套件生成，以及
- 审计与可控性分析。
本体信息将被纳入标准库进行管理、存储和归档。这可能是为了满足维护版本历史的法律或运营要求。
这类应用要求知识工程师与领域专家协作以收集待捕获的知识。UML 模型提供本体的可视化表示，便于交互。XMI 和 ODM 等元数据标准的出现将支持专为质量保证工程师和库管理员开发的工具。
需求影响：
- 需要全生命周期支持，以提供从分析、设计、实现、测试到部署、并延续到所支持系统维护期的受管与受控演进。
- 本体生命周期的一部分必须包括与开发团队及其工具的协作，具体而言即配置与需求管理工具。理想情况下，任何本体管理工具本身也应具备本体感知能力。
- 它将通过提供一致性检查与验证来提供固有的质量保证能力。

本体定义元模型（ODM），v1.1　19

===== [原文第 34 页] =====

- 它还将提供映射与相似性分析支持，以将多个内部和外部本体集成到联邦式网络中。
7.5 分析型应用
7.5.1 涌现性质发现
此处指分析、观察、从中学习并因而演化、或管理其他应用与环境的应用。支撑这类应用的本体包括表达这些外部应用或其使用资源之性质的本体。环境可能权威也可能不权威；它们使用的本体可能专用于该应用，也可能是更广泛社区使用的标准本体或通用本体。实现本体的知识库很可能被这些应用工作中收集的元数据动态扩充。外部信息资源与应用以只读模式访问。
- 语义奠基的知识发现与分析（例如金融、市场研究、情报行动）。
- 对存储在数据库中的数据或存储在 Web 上的内容的语义辅助搜索（例如使用领域本体辅助数据库搜索，使用语言本体辅助 Web 内容搜索）。
- 语义辅助的系统、网络和/或应用管理。
- 面向自助与有人值守支持运营（例如技术呼叫中心运营、临床响应中心、药物相互作用）的信息资源中的冲突发现与预测。
这些应用的共同之处在于：本体通常并不直接表达在所关注数据中，而是关于生成数据的过程或数据的涌现性质的理论。需求包括把本体中的对象表示为基础数据中的规则、谓词、查询或模式。
7.5.2 复杂数据集交换
这一类应用主要关注在科学、工程或其他协作工作中对复杂（多媒体）数据的交换。本体通常用于描述常为复杂的多媒体数据容器，但通常不描述数据的内容或解释，后者往往正是争议所在或专属于特定参与者。（OMG 的标准开发过程即此类应用的一个例子。）
此处本体功能更像一个丰富的类型系统。它常与其他种类的本体结合（例如，放射影像的本体可能与 SNOMED 关联，用于病历和保险报销目的）。
需求包括
- 表示复杂对象（部分的聚合）。
- 多重继承，其中每个语义维度或侧面可能具有复杂结构。
- 组装与拆解复杂科学与多媒体数据集合的工具。
- 把本体映射以创建交叉引用的设施。这些不必处于同一粒度层级。为信息交换目的，两个本体的较低层级可被映射到第三个本体的更高层级公共抽象，从而创建一种索引。

20　本体定义元模型（ODM），v1.1

===== [原文第 35 页] =====

7.6 工程应用
本体开发环境的需求需要同时考虑面向外部与面向内部的应用，因为面向外部但权威的环境可能需要协作式本体开发。
7.6.1 信息系统开发
此处考虑的应用类型是那些使用本体与知识库来支持企业系统设计与互操作的应用。它们可能包括：
- 方法与工具，其中应用实际组合各种构件和/或创建软件，以实现由一个或多个构件本体所描述的世界。
- 异构数据源与应用的语义集成（涉及多种类型的数据模式格式与结构，适用于信息集成、数据仓库与企业应用集成）。
- 面向知识型系统的应用开发，一般情形。
在基于模型的应用情形下，需要外延描述谓词来提供足够的元信息，以在生成的软件中行使设计选项（例如描述类的规模、可选类被实现的可能性）。一种示例范式可反映 SQL 查询优化器如何使用系统目录信息生成查询计划，以满足一条 SQL 查询所提供的规约。在语义网类应用中，需要类似的谓词来表示质量型元属性（全面性、权威性、时效性）。
7.6.2 本体工程
这一类应用面向信息系统开发团队，用于开发与利用使隐式设计制品显式化的本体，例如表示与某些构件集合相关的过程或服务词汇表的本体。例子包括：
- 本体分析、可视化和界面生成工具。
- 逆向工程与设计恢复应用。
本体在整个企业系统开发生命周期过程中被使用，以增强并扩充目标系统，并支持验证与维护。这类本体应与作为企业软件开发过程一部分的其他 UML 建模制品互补并相互增强。知识工程需求可能包括为传统领域、过程或服务本体进行某些本体开发，但也可能包括：
- 从 UML 模型生成标准本体描述（如 OWL）。
- 从标准本体描述（如 OWL）生成 UML 模型。
- 将标准本体描述（如 OWL）与 UML 模型集成。
支撑此类活动的本体开发环境的关键需求包括：
- 协作式开发。
- 并发访问与本体共享能力，包括与其他软件模型和制品一起对本体内的原子级元素（包括已弃用和已删除的本体元素）进行配置管理与版本控制。
- 在软件开发生命周期全阶段的本体正向与逆向工程。

本体定义元模型（ODM），v1.1　21

===== [原文第 36 页] =====

- 易用性，从用户视角对知识工程细节尽可能透明。
- 与软件开发环境中其他工具的互操作；集成开发环境。
- 本地化支持。
- 跨语言支持（此处指本体语言而非自然语言或软件语言，例如在 RDF(S)/OWL 描述逻辑语言族中生成本体，或在需要一阶或高阶逻辑时使用知识交换格式（KIF））。
- 本体分析支持，包括演绎闭包；本体比较、合并、对齐与变换。
- 支持对 RDBMS 模式、XML 模式及其他半结构化资源的导入/逆向工程，作为本体开发的基础。
7.7 通用本体与工具的目标
使用场景的多样性说明了本体在许多领域内的广泛适用性。表 7.3 把这些需求汇总在一起。要解决所有这些需求是一项浩大工程，超出 ODM 开发团队的能力。因此团队聚焦于最广泛适用且最易达成的目标。由此产生的 ODM 将不是对该问题的最终解答，而是旨在作为一个扎实的起点，并随经验积累而改进。
表 7.3 - 需求汇总
| **需求** | **子条款** |
|---|---|
| **结构特性** |  |
| 支持以现有描述逻辑（如 OWL/DL）和高阶逻辑语言（如 OWL Full 和 KIF）以及新兴和新的形式体系表示的本体。 | 7.4.2 / 7.5.1 / 7.6.2 |
| 将复杂对象表示为部分的聚合。 | 7.5.2 |
| 复杂类型的多重继承。 | 7.5.2 |
| 关注点分离。 | 7.4.1 |
| 完整或部分规约。 | 7.4.2 |
| 基于模型的体系结构需要外延描述谓词，以提供本体中某资源的描述，然后生成该资源的特定实例化。 | 7.6.1 |
| 将需要高效的机制来表示大量相似的类或实例。 | 7.4.1 |
| **通用内容** |  |
| 支持物理世界概念，包括时间、空间、如"水"之类的广延或质量名词，以及没有可识别实例的事物。 | 7.4.2 |

22　本体定义元模型（ODM），v1.1

===== [原文第 37 页] =====

表 7.3 - 需求汇总
| **需求** | **子条款** |
|---|---|
| 支持具有多重表示侧面的对象概念，例如概念性类与表示性类。 | 7.4.1 |
| 为描述有状态表示提供基础，如有限状态自动机，以支持自主主体的世界表示。 | 7.4.1 |
| 为信息系统过程描述提供基础以支持互操作，包括参与者、角色、动作和对象等概念。 | 7.4.1 |
| 支持特定类型领域的其他通用概念。 | 7.4.2 |
| **运行时工具** |  |
| 组装与拆解复杂科学与多媒体数据集合的工具。 | 7.5.2 |
| 检查消息对本体的承诺的服务。 | 7.4.1 |
| **设计时工具** |  |
| 全生命周期支持 | 7.4.3 / 7.6.2 |
| 支持协作团队 | 7.4.3 / 7.6.2 |
| 易用性、对细节的透明性 | 7.6.2 |
| 支持模块与版本管理。 | 7.4.3 |
| 一致性检查与验证、演绎闭包 | 7.4.3 / 7.6.2 |
| 映射与相似性分析 | 7.4.3 / 7.5.2 / 7.6.2 |
| 与其他工具的互操作，正向与逆向工程 | 7.6.2 |
| 本地化支持 | 7.6.2 |

该表将需求分类为
- 结构特性——知识表示需求
- 通用内容——许多应用共有的世界方面
- 运行时工具——在互操作期间对本体的使用
- 设计时工具——本体设计所需
每项需求都关联到其主要由之产生的使用场景。

本体定义元模型（ODM），v1.1　23

===== [原文第 38 页] =====

24　本体定义元模型（ODM），v1.1

===== [原文第 39 页] =====

8 设计原则
8.1 设计原则
ODM 使用 UML 规范 [UML2] 中阐述的设计原则，如模块化、分层、划分、可扩展性与复用。
8.2 为什么不直接使用或扩展 UML 2.0 元模型？
本体是一种概念模型，与传统数据模型共享某些特征。UML 类图是一种丰富的表示系统，被广泛使用并有良好的软件工具支持。为什么不直接使用 UML 来表示本体？
OWL 概念，尤其是 OWL DL 的概念，代表传统一阶逻辑的一个子集——即描述逻辑（Description Logics，DL）——的实现，主要聚焦于集合以及集合之间的映射，以支持高效的自动推理。UML 类图也基于集合语义，但这些语义并不完整；此外，UML 中并未像描述逻辑那样谨慎地确保语义足以支持自动推理。这原则上可以用 UML 2.0 的组成部分 OCL 来纠正。这些问题可按 UML 过度限制、限制不足或根本未提供必要显式构造等情形来分类。例如：
- UML 的不相交性（disjointedness）要求不相交的类具有公共超类型，而 OWL 并非如此（尽管所有 OWL 类最终都是 owl:Thing 的子类，RDF Schema 中所有类都是资源这一事实也类似）。
- 要在 UML 中建模集合交集，人们可能考虑使用多重继承，但这仍允许某子类中省略其所有超类的某个实例。
- UML 没有集合补的构造。
UML 缺乏可靠的集合语义与模型论，使得无法对 UML 模型使用自动推理器。这种能力对于将模型驱动体系结构应用于系统集成十分重要。推理器可以自动判断两个模型是否兼容，前提是它们具有严格的语义并定义了关联各系统概念的公理。
另一个区别在于能否完全独立于类来规定个体，以及在 OWL 中个体可以独立于其实例所属的任何类而拥有属性。在这方面，UML 体现了其软件血统——没有定义其结构的类，实例就无法存在，这一特征源于把类用作内存布局的抽象。在档案中所提议的 singleton 类方式并不难绕过此限制，但对于以实例为起点再派生类的方法而言，这显然是从相反实践中引入的杂乱。
在 OWL Full 中，把个体具体化（reify）为类也很常见。OWL Full 允许类拥有本身就是类或属性的实例；类和属性可以是其他属性的域。本体中的元素常常跨越元层级，并可能根据领域、应用、用法模型等而代表多个元层级的等价物。本体学者常常希望在同一张图上同时看到这些类与个体的组合，若不能这样做会觉得不自然。许多软件语言把类具体化，但 UML 对这种机制只给予了半心半意的支持。不过，如档案中所示，这也可以变通。

本体定义元模型（ODM），v1.1　25

===== [原文第 40 页] =====

UML 所处的四层元级体系结构并不限制类的具体化，尽管后者常与具体化（reification）相混淆。类和实例可以处于该体系结构的单一层级上，至少在用 UML 描述那一层时如此。
有人声称 UML 若要支持 OWL 风格的使用，就需要独立于类地支持属性，但事实并非如此。实际上，OWL 中独立于类的属性在语义上等价于 owl:Thing 上的属性，这可以直接通过模型库翻译到 UML，对应于附录 A 中给出的基础本体所提议的那个模型库。对于没有定义域的属性，OWL 不要求使用 owl:Thing，但这其实只是语法糖。注意，当在不使用任何 OWL 构造的情况下开发 RDF 词汇表时，情况同样如此；就本规范而言，这两种情形都应使用模型库。
上述问题原则上可在 UML 的某次修订中解决。然而，本规范所回应的 RFP 并未要求如此。
8.3 组件元模型选择
促成 ODM 开发召唤的一个触发因素是万维网联盟开发了一组构成语义网基础的语言，包括资源描述框架（RDF）、RDF Schema 和 Web 本体语言（OWL）。此外，还有许多其他本体语言开发工作，包括国际标准化组织（ISO）的主题图（Topic Maps）和公共逻辑（Common Logic，CL）项目。主题图是一种元语言，旨在表达一个信息结构的"关于性（aboutness）"，关键模型元素为主题（topic）与关联（association）。公共逻辑代表一族知识表示语言。公共逻辑（CL）是一阶逻辑，类似于谓词演算，是 KIF（知识交换格式）的继任者。主题图与 CL 都有 XML 序列化，旨在为在万维网上交换的知识表达语义。这些语言如所预料的那样与 OWL 的某些部分重叠，但用途不同，且对自动推理的要求不同或没有。CL 比 OWL 更具表达力，更适合涉及规则与过程声明式表示的应用等情形。
作为 ODM 开发过程的初始部分，团队确定：理解使用 ODM 元模型进行本体开发的需求对确立 ODM 体系结构以及选择纳入本规范的合适语言集合至关重要。此需求分析的结果汇总于第 7 章。所表示的语言集合、体系结构以及作为此工作直接后果而构想的潜在扩展，正是由此而来。这包括这样一种观念：开发本体的组织可能需要利用以 UML、实体—关系（ER）或其他建模语言表示的既有数据和过程模型，即便开发工作本身是使用 ODM 元模型进行的。关于为更好支持某些类型的词汇表或本体而可能的扩展，参见附录 D。
一个显著的例外是内在本体（immanent ontology），其结构源自被交换的信息，而超然本体（transcendent ontology）的结构由模式等先验地提供。新闻源、数据挖掘结果和情报应用是内在本体的例子，而电子商务交换、工程应用和受控词汇表一般是超然的。内在本体至少由术语集合表示，但也常由术语间关系的某种数值表示：共现矩阵、共现的条件概率、共现矩阵的特征向量等。这类应用并未像超然本体那样吸引标准化表示结构的开发。ODM 团队认为，在尚无现有标准表示的领域（如内在本体开发）中进行创新，超出了本规范的范围。

26　本体定义元模型（ODM），v1.1
===== [原文第 41 页] =====

8.4 元模型间的关系
8.4.1 翻译的必要性
ODM 中的各个元模型被平等对待，即它们彼此独立。理解其中任何一个都无需理解或知晓其他元模型。唯一的例外是 OWL 的元模型扩展 RDF 的元模型，正如 OWL 语言本身扩展 RDF 语言一样。
然而，在一个本体开发项目中，可能需要使用多个元模型，并在多个元模型中表示某个给定的本体构件片段。例如，考虑一个大型电子商务交换项目。开发者可能选择用 OWL 表示规定该交换所支配共享世界的本体。但该交换可能是从某家大型公司的电子采购系统演化而来（如通用电气全球交换服务 [GE] 的情形）。最初的采购系统可能是用 UML 设计的，因此，若能将 UML 规约翻译为 OWL 作为本体开发的起点，将显著节约开发成本。
这样的交换一旦投入运营，可能有数千个成员，每个成员都拥有自己的信息系统，除通过交换互操作外还执行各种任务。这些系统都是自主的，只要它们承诺遵守本体，交换机构对其如何生成和解释互操作所用的消息并无兴趣。我们假设各成员的系统使用 UML 或 ER 模型方言的数据模型。某给定成员将需要订阅本体的至少一个片段，并确保其内部数据模型与该片段一致。因此，若能将该本体片段翻译为 UML 或 ER，将有助于该成员为承诺遵守本体而对其内部运营作出必要变更。或者，某成员可能在 UML 上投入巨大，希望开发过程利用 UML 经验和 UML 工具，至少完成与 OWL 模型对齐的第一步近似。
对于利用既有制品进行本体开发的人而言，极其重要的是理解"好的面向对象软件构件模型的要素"未必构成好的本体。例如，一旦某个特定模型被翻译为 OWL，就需要谨慎确保所得模型能够支撑知识库中期望的断言。换言之，往往需要大幅重构。
因此，ODM 需要提供在其元模型（包括 UML）实例之间建立关系的设施。实现这一点的途径有两种：UML 档案与映射。
8.4.2 UML 档案
从 ODM 视角看，UML 档案的目标是在有充分根据的语义基础上，在 UML 社区与知识表示社区之间架起桥梁，其更宏大的目标是将软件方法与逻辑方法在表示信息方面关联起来。档案便于在既有 UML 工具上以常用表示法实现。它们支持以一致的方式重命名并特化 UML 模型元素，使 UML 模型的实例可被视为一种扩展的元模型。档案使开发者能够在转向与以其他元模型表示的本体集成的同时，利用 UML 经验与工具。
我们为主题图、RDFS 和 OWL 元模型提供了这样的档案，因为用例开发工作中凸显的主要目标之一就是支持使用既有 UML 工具进行本体建模。第 14、15 章提供的档案专为 UML 2.0 工具设计。公共逻辑的档案正在考虑作为本规范通过 OMG 的 RFC 过程进行的扩展，因为在本规范开发过程的后期才识别出其在业务语义与产生式规则应用方面的潜在用途。

本体定义元模型（ODM），v1.1　27

===== [原文第 42 页] =====

8.4.3 映射
使用多个元模型可能需要将模型实例从一个元模型逐模型元素地翻译到另一个元模型。UML 档案为用户提供了以某种特定知识表示语言（如 RDF 或 OWL）为基础进行本体开发的部分能力，但不一定能完成 ODM 各元模型所含表示范式之间的完整变换。因此我们需要规定从一个元模型到另一个元模型的映射。
在 ODM 开发期间，一项名为 MOF QVT（查询/视图/变换）的平行 RFP 工作也达到了最终定稿，为在不同元模型之间映射 MOF 元模型实例提供了一个标准化的基于 MOF 的平台 [MOF QVT]。尽管 QVT 规范当时尚未最终定稿，但已足够成熟，可用于定义 ODM 中的说明性映射。
元模型之间的翻译存在一个根本问题：源中每个模型元素在目标中未必有单一且独立的对应模型元素（事实上，如果两个元模型不只是语法变体，这将是常态）。我们将这种情形称为结构损失（structure loss）。[MSDW] 讨论了结构损失涉及的一些问题以及用早期 QVT 提案之一应对的方法。
ODM 所用映射策略的概览见图 9。注意，除公共逻辑（CL）只有从 OWL Full 出发的映射外，每个元模型都有到 OWL Full 和从 OWL Full 出发的映射。从 CL 到 OWL 的有损反向映射（以 QVT 定义）以及 UML 与 CL 之间的双向映射已在计划中，可通过 RFP/RFC 过程加入。
8.4.4 映射是说明性的，而非规范性的
在第 9 章中，ODM 被展示为拥有若干语言的元模型（RDFS/OWL、主题图和公共逻辑），通过到 OWL 和从 OWL 出发的映射（包括 UML 到 OWL 和从 OWL 到 UML）连接在一起。公共逻辑是例外，只有从 OWL 到 CL 的映射。
附录 E 给出了关于规范性映射不可行的论证。简而言之，ODM 提供的映射非常通用。由于被建模系统的范围与结构差异巨大，仅基于语言一般结构的映射往往导致对某些结构的映射选择并不理想。任何特定映射项目都会有来自被映射各模型的特定结构和项目目的的额外约束，因此极可能作出与 ODM 所提供者不同的映射选择。一个咨询行业很可能恰恰通过这项活动创造价值而兴起。他们可以把 ODM 映射作为起点，并作为理解各模型结构的比较辅助，因此 ODM 映射作为说明性内容有价值，但作为规范性内容则不然。
8.5 为什么选择 Common Logic 而不是 OCL？
公共逻辑（CL）在性质上有别于其他一些元模型：它代表一种传统一阶逻辑的方言，而非建模语言。UML 已经支持一种包含类似逻辑特性的约束（规则）语言，即 OCL [OCL]，那么为什么不使用它呢？
这个问题的简短回答是：ODM 确实以与纳入 UML 相同的方式纳入了 OCL。遗憾的是，正如 UML 缺乏形式模型论语义，OCL 也既无形式模型论又无形式证明论，因此（今天）无法用于自动推理。而公共逻辑二者兼备，因此既可用作本体定义的表达语言，也可用作一种独立自主的本体开发语言。

28　本体定义元模型（ODM），v1.1

===== [原文第 43 页] =====

CL 代表知识表示与逻辑界多年来持续进行的工作。它是一种第二代语言，力求拥有极度精简的内核以支持高效推理，具有面向语义网应用使用的表层语法，并植根于知识交换格式（KIF 参考手册 v3.0 于 1992 年发布）以及其他知识表示形式体系。它已在 ISO/IEC 标准社区的 JTC 1 / SC32 中达到最终委员会草案阶段（24707），并应于 2006 年底定稿。
我们在元模型方面的最初工作有 CL 语言作者的积极参与，并力求在可能范围内忠实于 CL 语言的抽象语法。我们的意图是使使用 ODM 开发的本体能够在下游被 DL 与 CL 推理器处理。今天已有若干这样的推理器，包括 DL 社区的 Cerebra、FaCT、Pellet、Racer 等，以及基于 KIF 的推理器如斯坦福的 Java Theorem Prover（JTP）和 OntologyWorks、基于 CLIPS（类似 KIF）的推理器如 Jess 等，ODM 用户可将其用于模型一致性检查、模型验证和应用开发。
最后，既然 ODM 包含各建模语言元模型之间的映射，为什么不包含 OCL 与 CL 之间的映射？这样的映射原则上是可能的，但两种语言都非常丰富。二者之间的映射必须处理与意外语义相关的问题、编写保持量词作用域的涉及多个变量的复杂表达式的能力等问题。这些问题从推理视角看非常重要，因此，如果我们要走这条路，我们的方法需要用 OCL 与 CL 推理器充分开发并测试。这是一项较长期的活动，若有足够的商业兴趣，可在本体 PSIG（本体领域特别兴趣组）中开展。
8.6 为什么选择 EMOF？
MOF 2 有两种形态：EMOF（本质 MOF）与 CMOF（完整 MOF），EMOF 等价于 CMOF 的一个子集。我们为 ODM 采用 EMOF 有两个原因：
1. 使用 EMOF 的优势在于，ODM 开发期间可用的建模工具（如 IBM Rational Rose）支持 EMOF（或接近 EMOF）但不支持 CMOF。因此可以用这类工具定义 ODM 元模型。目前，CMOF 较新，多数工具不支持 CMOF 设施。因此，使用 CMOF 设施会带来沉重负担。
2. ODM 元模型可以在不牺牲主要语法或语义考量的情况下以 EMOF 表示。
另一方面，附录 D 中讨论的某些可能扩展确实需要 CMOF 设施。在 ODM 开发中使用 EMOF 并不排除在有优势且工具演进支持之时向 CMOF 扩展。
8.7 M1 层问题
ODM 团队在为 W3C 语言 RDF、RDFS 和 OWL 以及较轻程度上的 ISO 语言主题图开发基于 MOF 的元模型时遇到了一些问题。基于 MOF 的元模型有严格的元层级分离。元层级的数量与名称在 MOF2 中相对于 MOF 1.4 有所改变，但该问题可用 MOF 1.4 的名称来描述：
- M3——MOF 本身。
- M2——一个 MOF 类模型，规定被建模系统的类与关联，例如 OWL 的结构。

本体定义元模型（ODM），v1.1　29

===== [原文第 44 页] =====

- M1——一个 M2 模型的实例，描述被建模系统的一个特定实例，例如某个特定的 OWL 本体。
- M0——地面个体（ground individual）。例如某个特定 OWL 本体中各类的实例的总体。
RDFS 与 OWL 被定义为 RDF 的特化。RDF 天生具有一个非常简单的模型：有资源与属性。RDF、RDFS 与 OWL 的整个结构是用资源实例、属性及类等其他结构来定义的，而这些又用内建资源与属性定义。事实上，甚至属性（property）也被形式地定义为资源（resource）的实例，而资源（资源的集合）本身也是资源的实例。这些语言的自指性质是原生 MOF 元模型永远无法具备的。
主题图在较轻程度上也是如此。尽管 ISO 标准提供了主题图数据模型，某些重要构造（如类与子类）被定义为已发布主体（published subject），即主题的实例。主题在 M2 层定义，因此已发布主体是 M1 层对象。
ODM 中的主题图元模型通过让 M2 结构遵循已发布的主题图数据模型来处理 M1 问题，并以注记详述内建的 M1 已发布主体，但这一方法不适合 W3C 语言。在 ODM 中，我们在 M2 层对 RDF、RDF Schema 和 OWL 建模，遵循为它们发布的抽象语法。某些内建 RDF/S 与 OWL 构造在多个 MOF 元层级都有意义。其中一些（如包含 rdfs:seeAlso 的注释属性）作为 M2 元素纳入 RDFS 元模型；另一些（如包含 owl:priorVersion 的本体属性）作为 M2 元素纳入 OWL 元模型。
然而，某些重要构造根本不适合在 M2 层建模。它们以 M1 模型库的形式（见附录 A）提供，包括：
- 两个内建类——owl:Thing 与 owl:Nothing
- 内建空列表——rdf:Nil
- 内建 rdf:value 属性，建议用于结构化值，但 ODM 团队成员不推荐使用
- rdfs:ContainerMembershipProperty 的实例（如 rdf:_1、rdf:_2 等）
- RDF/S 与 OWL 支持的 XML Schema 数据类型集合——xsd:string、xsd:boolean、xsd:decimal、xsd:float、xsd:double、xsd:dateTime、xsd:time、xsd:date、xsd:gYearMonth、xsd:gYear、xsd:gMonthDay、xsd:gDay、xsd:gMonth、xsd:hexBinary、xsd:base64Binary、xsd:anyURI、xsd:normalizedString、xsd:token、xsd:language、xsd:NMTOKEN、xsd:Name、xsd:NCName、xsd:integer、xsd:nonPositiveInteger、xsd:negativeInteger、xsd:long、xsd:int、xsd:short、xsd:byte、xsd:nonNegativeInteger、xsd:unsignedLong、xsd:unsignedInt、xsd:unsignedShort、xsd:unsignedByte 与 xsd:positiveInteger
- 其他在 M2 元模型中可能有对应物的 RDF/S 与 OWL 构造（例如注释属性 rdfs:label 与 rdfs:comment）。

30　本体定义元模型（ODM），v1.1

===== [原文第 45 页] =====

9 ODM 概述
正如 RFP [ODM RFP] 中简要介绍的，本体（ontology）是一门植根于哲学与形式逻辑的学科，由人工智能界于 20 世纪 80 年代引入，用来描述独立于具体应用的现实世界概念。在过去二十年中，知识表示方法与技术随后被用于计算的其他分支，以应对独立于应用来表示与共享情境知识的需求。
以下定义采纳自 RFP：
本体定义了用于描述和表示某一知识领域的公共术语与概念（含义）。本体的表达力可以覆盖一个范围：从分类体系（taxonomy，具有最少的层次或父/子结构的知识），到叙词表（thesaurus，词语及同义词），到概念模型（具有更复杂的知识），再到逻辑理论（具有非常丰富、复杂、一致且有意义的知识）。
该定义以及第 7 章给出的分析，导致如下判断：ODM 最终将包括六个元模型（四个规范性、两个说明性）。它们按各自所代表的表示形式体系的性质逻辑地分组：形式的一阶与描述逻辑，结构化与包含/描述性表示，以及传统的概念建模或面向对象软件建模。
核心是两个代表形式逻辑语言的元模型：DL（描述逻辑，虽然它是非规范性的，但作为说明性内容收入，以照顾不熟悉描述逻辑的读者，[BCMNP]）与 CL（公共逻辑，一种声明式一阶谓词语言）。虽然这些语言的血统各不相同，但它们共同覆盖了广泛的表示范围——从高阶的、模态的、概率的与意向性的表示，到非常简单的分类体系式表达。
有三个元模型代表更具结构性或描述性的表示，在性质上其表达力略低于 CL 和某些 DL。它们包括 RDFS [RDF Schema]、OWL [OWL Reference]; [OWL S&AS] 与 TM（主题图，[TMDM]）抽象语法的元模型。RDFS、OWL 与 TM 在语义网社区中分别常用于描述词汇表、本体与主题。
另外两个被认为对 ODM 必不可少的元模型代表更传统的、软件工程式的概念建模方法：UML2 [UML2] 与 ER（实体—关系）图。UML 与 ER 方法可谓当今软件工程中应用最广的两种建模语言，尤其适用于概念建模或逻辑建模。与以这些语言开发的智力资本互操作并将其作为本体开发与进一步精化的基础，是 ODM 的一个关键目标。由于 UML2 是已被采纳的 OMG 标准，我们在 ODM 中直接引用它，并在附录 B 中提供一种额外的非规范性机制，用于从 ER 视角处理键。我们预期完整的 ER 图元模型将在即将出台的信息建模与管理规范（现行公共仓库元模型 CWM 的后续规范）中提供，并预期在该 ER 元模型可用之时制定从 ODM 到它的映射。
已确定三个用于 ODM 的 UML 档案，分别面向 RDF、OWL 与主题图。它们使得能够使用 UML 表示法（与工具）进行本体建模，并便于分别生成 RDF、OWL 与 TM 的相应本体描述。
此外，为支持以既有模型为起点进行本体开发，并使 ODM 用户能够基于应用需求在表达力上作出设计权衡，提供了若干元模型之间的映射。如 8.4.3 所讨论，这些映射以 MOF QVT 关系语言表达。为避免 n 平方规模的映射集合，ODM 为 UML 与主题图提供了到 OWL 和从 OWL 出发的直接映射。

本体定义元模型（ODM），v1.1　31

===== [原文第 46 页] =====

CL 是这一策略的例外。CL 比其他元模型表达力强得多，因此也难以映射到其他元模型中。CL 可用来定义无法（或难以）在其他元模型中表达的约束与谓词。某些谓词可以在某一主要元模型（例如 OWL）中规定，再在 CL 中精化或进一步约束。以主要元模型表达的 M1 模型的相关元素将被映射到 CL 中。因此，目前只包含或只计划了单向映射（到 CL）。
图 9.1 展示了元模型的组织以及 RDF 与 OWL 各包之间的关系。
[图：ODM 元模型：包结构，图见原文档]

```
<<metamodel>> <<metamodel>> <<metamodel>>
CL RDF DL
(from org.omg.odm) (from org.omg.odm) (from org.omg.odm)
(non-normative)
<<metamodel>>
RDFS
<<metamodel>>
TM (from RDF)
(from org.omg.odm) <<merge>>
<<metamodel>> <<metamodel>>
RDFBase <<merge>> RDFWeb
(from RDF) (from RDF)
<<merge>> <<merge>>
<<metamodel>>
OWL
(from org.omg.odm)
<<metamodel>>
OWLBase
(from OWL)
<<merge>> <<merge>>
<<metamodel>> <<metamodel>>
OWLDL OWLFull
(from OWL) (from OWL)
```

图 9.1 - ODM 元模型：包结构

32　本体定义元模型（ODM），v1.1

===== [原文第 47 页] =====

10 RDF 元模型
10.1 概述
资源描述框架（RDF）是万维网联盟标准化的语言，用于表示关于万维网资源的信息（元知识）。它建立在若干既有 W3C 标准（包括 XML、URI 及相关规范）之上，并提供了一种标准化方式来定义具有底层形式模型论语义的 Web 词汇表，足以在需要时支持自动推理。
10.1.1 组织结构
定义 RDF 的规范集合分为若干组件：基本概念与抽象语法；在 RDF 之上提供更多词汇开发能力的 RDF Schema；以及若干具体语法变体，尤其是 N3 与 RDF/XML。
本文定义的 RDF Concepts 与 RDF Schema（RDFS）元模型是符合 MOF2 的元模型，允许用户使用 RDF 规范中定义的术语与概念来定义 RDF 词汇表。
在核心层面，RDF Concepts 包反映几乎所有 RDF 应用都需要的核心概念，大致即 RDF 概念与抽象语法规范 [RDF Concepts] 中定义的概念集合。
RDFS 元模型包含 RDF Concepts 包中定义的概念，并扩展它们以支持 RDF Schema 规范 [RDF Schema] 所定义的词汇语言。图 10.1 给出包结构概览。
[图：RDF 元模型的结构，图见原文档]
图 10.1 - RDF 元模型的结构
10.1.2 设计考量
10.1.2.1 元模型构造
RDF 类由 MOF 类表示。RDF 属性视情况由 MOF 类或关联表示。

本体定义元模型（ODM），v1.1　33

===== [原文第 48 页] =====

RDF 属性是具有唯一标识符的一等实体。此外，一个 RDF 属性可以是另一个 RDF 属性的子属性（subproperty）。而 MOF 关联不是一等实体。它们在两个 MOF 类之间定义，其角色名是局部作用域的。此外，在 EMOF 中，MOF 关联不能是另一个 MOF 关联的子关联，这体现了 RDF Schema 与 EMOF 之间固有的阻抗失配。我们使用命名约定、OCL 约束与文字描述来克服这一阻抗失配。
10.1.2.2 命名
RDF 各元模型中定义的类与属性带有前缀名，这些前缀名源自 RDF 与 RDFS 命名空间的划分方式。一个显著的例外是 RDFGraph，它在 RDF 规范中没有显式对应物，但为了与 OWL 元模型相区分而单独命名。
几位 RDF 语言共同作者表示，RDF 与 RDFS 命名空间之间的区分随时间推移已变得不那么重要且日益模糊，这在语义网社区造成了混淆，也给元建模带来挑战。由于诸多原因，在 UML 视角下沿命名空间边界区分 RDF Concepts 与 RDFS 包是不可能的。例如 rdfs:Container 泛化 rdf:Alt、rdf:Bag 与 rdf:Seq，还有其他类似情形。为了在一组未按命名空间分隔的包中保留原有的命名空间命名约定，我们为那些与 RDF/S 对应概念直接相关的概念相应地加了前缀。
此外，MOF 类的名称是包限定而非全局作用域的，而传统 XML 统一资源标识符（URI）则是全局作用域的。事实上，rdfs:Class、rdf:Property 以及 RDF 规范中规定的其他名称，实际上都是使用传统命名空间前缀与拼接构成的 URI 的缩写。更麻烦的是，MOF 关联角色的名称在定义它们的 MOF 类中是局部的。我们采用的前缀约定有助于克服这一阻抗失配。例如，RDFSClass 表示 rdfs:Class，RDFProperty 表示 rdf:Property。不属于 RDF/S 具体词汇表的概念不以此方式加前缀。
10.2 RDF 三元组
图 10.2 描绘了 RDF 基础图数据模型。对那些需要使用 [RDF Concepts] 所规定 RDF 图模型的应用而言，可能需要支持对空白节点（blank node）的显式操控。本文给出的定义有助于解决空白节点语义问题，并在操控 RDF 图中的节点时提供更细的粒度。
RDF 提供了一个用于对三元组作出陈述的具体化（reification）词汇表。这将在 10.4 中描述。

34　本体定义元模型（ODM），v1.1

===== [原文第 49 页] =====

[图：RDF Concepts 包——图数据模型，图见原文档]
图 10.2 - RDF Concepts 包：图数据模型
10.2.1 BlankNode
描述
空白节点是这样一种节点：它既不是对资源的引用，也不是字面量。在 RDF 抽象语法中，空白节点只是一个可用在一个或多个 RDF 语句中的唯一节点，但没有内在名称。
某些 RDF 图的线性表示用来指称空白节点的一种约定是使用空白节点标识符（blank node identifier），它是一个可与 IRI 和字面量相区分的局部标识符。当图被合并时，若要保留含义，必须保持它们的空白节点互不相同。空白节点标识符不属于 RDF 抽象语法，含空白节点的三元组的表示取决于所用的具体语法，因此此处不对空白节点标识符规定任何约束。它们是可选的，严格作为占位符提供给那些应用需要它们的工具供应商，尤其是为了此类工具之间的互操作。
属性
- nodeID: String [0..1]——可选的空白节点标识符。
关联
- 特化（Specialize）类 Node。
约束
无。
语义
RDF 不涉及空白节点的内部结构。如何作出这种判定的方法留给使用它们的应用，例如通过对它们进行推理。

本体定义元模型（ODM），v1.1　35

===== [原文第 50 页] =====

空白节点被简单地视为指示某一事物的存在，而不使用或陈述该事物的名称。（这不同于假定空白节点指示某个"未知的" IRI；例如，它并不假定存在任何指称该事物的 IRI 引用。）因此，它们在本质上被视为其出现于其中的图里存在量化的变量，其作用域为整个图。关于空白节点语义的更多信息见 [RDF Semantics]。
10.2.2 Node
描述
Triple 的主语与宾语的类型为 Node。ReferenceNode、BlankNode 与 Literal 构成 Node 的一个完全且不相交的覆盖。
属性
无。
关联
- tripleWithSubject: Triple [0..*]，位于关联 SubjectForTriple 中——以此节点为主语的三元组。
- tripleWithObject: Triple [0..*]，位于关联 ObjectForTriple 中——以此节点为宾语的三元组。
约束
[1] 空白节点集合、所有 RDF IRI 引用（即 ReferenceNode）的集合与所有字面量的集合两两不相交。
[2] ReferenceNode、BlankNode 与 Literal 构成 Node 的完全覆盖。

```
context Node inv DisjointPartition:
(self.resource->notEmpty implies self.oclIsTypeOf(ReferenceNode)) and
(self.oclIsTypeOf(ReferenceNode) or self.oclIsTypeOf(BlankNode) or
self.oclIsTypeOf(Literal)) and
not (self.oclIsTypeOf(ReferenceNode) and self.oclIsTypeOf(BlankNode)) and
not (self.oclIsTypeOf(BlankNode) and self.isTypeOf(Literal)) and
not (self.oclIsTypeOf(ReferenceNode) and self.oclIsTypeOf(Literal))
```

语义
此类型表示 RDF 图中的节点。
10.2.3 RDFProperty
描述
RDF 概念与抽象语法规范 [RDF Concepts] 将 RDF 属性的概念描述为主语资源与宾语资源之间的一种关系。每个属性都关联一个实例集合，称为属性外延（property extension）。属性的实例是 RDF 资源对。
属性
无。

36　本体定义元模型（ODM），v1.1
===== [原文第 51 页] =====

关联
- tripleWithPredicate: Triple [0..*]，位于关联 PredicateForTriple 中——把三元组链接到其谓语。
- iri: IRI [0..1]，位于派生关联 IRIForResource 中——与资源相关联的 IRI。
- 特化（Specialize）类 RDFSResource
约束
[1] RDF 三元组的谓语是 URI 引用（因此，一个作为 RDF 属性的资源在被用作三元组的谓语时，必须拥有 URI 引用）。

```
context RDFProperty HasURI inv:
self.uriRef->notEmpty
```

语义
属性把资源关联到资源或字面量。声明一个属性时，可以指定也可以不指定其域（domain，即该属性可适用的类）或值域（range，即该属性的值可来自的类或数据类型）。此类型表示 RDF 图中的弧。
10.2.4 RDFSResource
描述
所有由 RDF 描述的事物都称为资源（resource）。这是"万物之类"。所有其他类都是该类的子类。
属性
无。
关联
- iri: IRI [0..*]，位于关联 IRIForResource 中——与资源相关联的 IRI。
约束
无。
语义
iri 属性用于全局唯一地标识一个 RDF 资源。注意，该属性的多重性为 [0..*]，为标识符缺失的情形（如空白节点与字面量）留出了可能。一个特定资源可以由多个 IRI 标识。
10.2.5 RDF Triple
描述
一个 RDF 三元组（triple）包含三个成分：
- 主语（subject），是资源引用或空白节点。
- 谓语（predicate），是资源引用，表示一种关系。
- 宾语（object），是资源引用、字面量或空白节点。

本体定义元模型（ODM），v1.1　37

===== [原文第 52 页] =====

RDF 三元组习惯上按主语、谓语、宾语的顺序书写。谓语所表示的关系也称为三元组的属性。弧的方向是有意义的：它总是指向宾语。
属性
无。
关联
- RDFsubject: Node [1]，位于关联 SubjectForTriple 中——把三元组链接到作为其主语的节点。
- RDFpredicate: RDFProperty [1]，位于关联 PredicateForTriple 中——把三元组链接到作为其谓语的属性。
- RDFobject: Node [1]，位于关联 ObjectForTriple 中——把三元组链接到作为其宾语的节点。
约束
[1] 表示 RDFsubject 的资源（节点）可以是 IRI 或空白节点，但不能是字面量。

```
context Triple SubjectNotALiteral inv:
not self.RDFsubject.oclIsKindOf(Literal)
```

[2] RDFpredicate 必须是 IRI（即不得为字面量或空白节点）。

```
context Triple PredicateNotALiteral inv:
not self.RDFpredicate.oclIsKindOf(Literal)

context RDFStatement PredicateNotABlankNode inv:
not self.RDFpredicate.oclIsKindOf(BlankNode)
```

注：这两条约束都可能根据语义网社区的用户经验而变更（可能放宽）。但无论如何，谓语不得为字面量这一约束可能会保留。
语义
每个三元组表示其链接的各节点所指示的事物之间的一种关系陈述。对一个 RDF 三元组的断言表明：由谓语指示的某种关系在该三元组的主语与宾语所指示的事物之间成立。
10.2.6 IRI
描述
IRI（国际化资源标识符）是符合 RFC 3987 定义的语法的 Unicode 字符串。IRI 是 URI（RFC3986 定义的统一资源标识符）的泛化，可以包含更广范围的 Unicode 字符。
RDF 抽象语法中的 IRI 必须是绝对 IRI，并可以含片段标识符。某些具体 RDF 语法允许使用相对 IRI 作为简写表示法，使文档的开发可以独立于其最终发布位置。相对 IRI 必须相对于某个基 IRI 解析为绝对 IRI。因此，以此类语法序列化的 RDF 图只有在能够按 RFC3986 确立基 IRI 时才是良定义的。
属性
- iriString: String [1]——表示该 IRI 的字符串。

38　本体定义元模型（ODM），v1.1

===== [原文第 53 页] =====

关联
无。
约束
IRI 必须符合 [RDF Syntax] 中定义的字符编码（包括转义序列等），并且是全局定义的。这与 UML2 中的命名与命名空间约定形成对比，后者可以限定在包级别或一组嵌套命名空间。虽然可能无法用 OCL 对字符串定义约束来强制执行这一点，但实现本元模型的工具有望在这方面支持 W3C 标准与相关 RFC。
语义
无。
10.2.7 ReferenceNode
描述
作为三元组主语或宾语的资源引用被捕获为一种独特的节点类型：ReferenceNode。
属性
无。
关联
- resource: RDFSResource [1]，位于关联 ResourceForReference 中——该节点引用的资源。
- 特化（Specialize）类 Node
约束
无。
语义
无附加语义。
10.3 RDF 字面量
图 10.3 给出 RDF 基础包所含其余定义，即专用于 RDF 字面量的定义。

本体定义元模型（ODM），v1.1　39

===== [原文第 54 页] =====

[图：RDF Concepts 包——字面量图，图见原文档]
图 10.3 - RDF Concepts 包：字面量图
10.3.1 RDFSResource（扩充定义）
关联
- RDFScomment: PlainLiteral [0..*]，位于关联 CommentForResource 中——把资源链接到关于该资源的注释（人类可读的描述）。
- RDFSlabel: PlainLiteral [0..*]，位于关联 LabelForResource 中——把资源链接到其人类可读的名称。
10.3.2 Literal
描述
字面量（literal）用于通过词法表示来标识诸如数字和日期等值。任何由字面量表示的事物都可以由 URI 表示，但使用字面量往往更方便或更直观。字面量有一个词法形式（Unicode 字符串）和一个作为 RDF URI 引用的数据类型 URI。如果表示的是字符串，则还可以有语言。
属性
- lexicalForm: String [1]——表示一个 Unicode 规范形式 C（Normal Form C）字符串。
- language: String [0..1]——可选的语言标签。
关联
- datatype: RDFSDatatype [1]——类型化字面量与定义其类型（即它是其实例）的 RDFSDatatype 之间的链接。
- 特化（Specialize）类 Node

40　本体定义元模型（ODM），v1.1

===== [原文第 55 页] =====

约束
[1] language 属性仅当数据类型表示 http://www.w3.org/1999/02/22-rdf-syntax-ns#langString 时才可有值。
[2] language 属性的值必须按 [BCP47] 第 2.2.9 节是良构的。
语义
datatype 关联指向一个数据类型。对 XML Schema 内建数据类型而言，这可以是一个对应于诸如 http://www.w3.org/2001/XMLSchema#int 等 URI 的代理。也可以使用数据类型 rdf:XMLLiteral 的 URI。还可以有其他依赖实现的机制使代理指向数据类型。
与类型化字面量相关联的值，是通过把与数据类型 URI 相关联的"词法到值映射"应用于该词法形式而得到的。如果该词法形式不在数据类型 URI 所关联数据类型的词法空间中，则没有字面量值可与该类型化字面量相关联。这种情形虽属错误，但并非语法上的不良构。
10.4 RDF 语句
RDF 提供了一个没有形式语义的具体化词汇表 [RDF Schema]。
[图：RDF Concepts 包——具体化图，图见原文档]
图 10.4 - RDF Concepts 包：具体化图
10.4.1 RDFProperty（扩充定义）
关联
- statementWithPredicate: RDFStatement [0..*]，位于关联 RDFPredicate 中——把语句链接到其谓语。
10.4.2 RDFSResource（扩充定义）
关联
- statementWithObject: RDFStatement [0..*]，位于关联 RDFObject 中——一个资源作为零个或多个 RDF 语句的宾语。

本体定义元模型（ODM），v1.1　41

===== [原文第 56 页] =====

- StatementWithSubject: RDFStatement [0..*]，位于关联 RDFSubject 中——一个资源作为零个或多个 RDF 语句的主语。
10.4.3 RDFStatement
描述
RDF 语句（statement）提供了一种对三元组作出陈述、或在不作出断言的情况下描述语句的方式。
属性
无。
关联
- RDFobject: RDFSResource [1]，位于关联 RDFObject 中——把语句链接到作为其宾语的资源。
- RDFpredicate: RDFSProperty [1]，位于关联 RDFPredicate 中——把语句链接到作为其谓语的属性。
- RDFsubject: RDFSResource [1]，位于关联 RDFSubject 中——把语句链接到作为其主语的资源。
- triple: Triple [0..1]，位于关联 ReificationForTriple 中——把语句链接到其具体化的三元组（若存在这样的三元组）。
- 特化（Specialize）类 RDFSResource。
约束
无。
语义
无。
10.4.4 Triple（扩充定义）
关联
- statement: RDFStatement [0..1]，位于关联 ReificationForTriple 中——具体化该三元组的语句（若存在这样的语句）。
10.5 类与实用元素
如图 10.5 所示，资源可以被划分为称为类（class）的组。类的成员称为该类的实例。类本身也是资源。它们常由 IRI 标识，并可用 RDF 属性描述。rdf:type 属性可用于陈述某资源是某类的实例。
RDFS 区分类本身与其实例集合。与每个类相关联的是一个集合，称为该类的类外延（class extension），即该类实例的集合。两个类可以有相同的实例集合却是不同的类。一个类可以是其自身类外延的成员，也可以是它自身的实例。RDF Schema（以及随之 OWL）的这一特性对传统 UML 用户而言可能不直观，并使得在本体中区分元层级颇具挑战。

42　本体定义元模型（ODM），v1.1

===== [原文第 57 页] =====

[图：RDFS 包——类与实用元素图，图见原文档]

```
+RDFSseeAlso
SeeAlsoForResource 0..* +RDFSisDefinedBy
RDFSResource 0..*
0..* (from RDFBase)
+referringResource
0..* 0..* DefinedByResource
+typedResource +definedResource
TypeForResource
+RDFtype
+RDFSsubClassOf 1..*
0..* RDFSClass RDFSDatatype
ClassGeneralization
0..*
+superClassOf
```

图 10.5 - RDFS 包：类与实用元素图
10.5.1 RDFSClass
描述
作为 RDF Schema 类的资源群体本身是一个类，称为 rdfs:Class。类为把具有相似特征的资源分组提供了抽象机制。
如果类 C 是类 C' 的子类，则 C 的所有实例也将是 C' 的实例。rdfs:subClassOf 属性可用于陈述一个类是另一个类的子类。术语 superClassOf 用作 rdfs:subClassOf 的逆。如果类 C' 是类 C 的超类，则 C 的所有实例也都是 C' 的实例。
属性
无。
关联
- RDFSsubClassOf: RDFSClass [0..*]，位于关联 ClassGeneralization 中——把一个类链接到泛化它的另一个类。
- superClassOf: RDFSClass [0..*]，位于关联 ClassGeneralization 中——把一个类链接到特化它的另一个类（注意 superClassOf 不是 RDF 概念）。
- typedResource: RDFSResource [0..*]，位于关联 TypeForResource 中——把一个类链接到作为该类实例的资源。
- 特化（Specialize）类 RDFSResource。
约束
无。
语义
在 RDF Schema 中，一个资源可以是多个类的成员。

本体定义元模型（ODM），v1.1　43

===== [原文第 58 页] =====

10.5.2 RDFSDatatype
描述
数据类型被 RDF 用来表示诸如整数、浮点数和日期等值。一个数据类型由一个词法空间（lexical space）、一个值空间（value space）和一个"词法到值映射"组成。
RDF 只预定义了一个数据类型 rdf:XMLLiteral，用于在 RDF 中嵌入 XML。对于数字、日期或其他常见值没有内建概念。相反，RDF 把这些交给单独定义并以 URI 引用标识的数据类型。预期将使用预定义的 XML Schema 数据类型 [XML Schema Datatypes] 来达到此目的。此外，RDF 不提供定义新数据类型的机制。XML Schema 提供了适合为 RDF 定义新数据类型的框架。
rdfs:Datatype 是数据类型的类。rdfs:Datatype 的所有实例对应 RDF 概念规范 [RDF Concepts] 中描述的数据类型的 RDF 模型。rdfs:Datatype 既是 rdfs:Class 的实例又是其子类。rdfs:Datatype 的每个实例都是 rdfs:Literal 的子类。
属性
无。
关联
- resource: RDFSResource [1]，位于关联 ResourceForReference 中——该节点引用的资源。
- 特化（Specialize）类 RDFSClass。
约束
[1] RDFSDatatype 类必须从 RDFSResource 继承 IRI。

```
context RDFSDatatype HasIRI inv:
self.iri->notEmpty
```

[2] RDFSDatatype 的每个实例都是 TypedLiteral 的子类：

```
context RDFSDatatype InstancesAreLiterals inv:
self.instance->forall (instance | instance.oclIsKindOf(TypedLiteral ))
```

语义
RDF 支持使用由特定 URI 引用标识的外部定义数据类型，但对数据类型定义只施加最少的条件。它包含单一内建数据类型 rdf:XMLLiteral。
为数据类型定义给出的语义是最小限度的。RDF 未提供把数据类型与属性相关联使其适用于该属性所有值的规定，也未提供任何显式断言空白节点指称特定数据类型值的方式。此类特性未来可能提供，例如更精细的数据类型化条件。语义扩展还可以指称与数据类型有关的其他信息，例如值空间上的次序。
一个数据类型是由一组称为词法形式的字符串和从该字符串集合到一个值集合的映射所刻画的实体。这些集合与映射如何定义被认为在 RDF 之外。
形式上，一个数据类型 d 由三项定义：
- 一个非空字符串集合，称为 d 的词法空间；
- 一个非空集合，称为 d 的值空间；

44　本体定义元模型（ODM），v1.1

===== [原文第 59 页] =====

- 一个从 d 的词法空间到 d 的值空间的映射，称为 d 的"词法到值映射"。
[XML Schema Datatypes] 中可供 RDF 使用的数据类型集合限于：语义定义明确者、不依赖外围 XML 文档者（例如排除 xsd:QName）、不用于 XML 文档交叉引用目的者等等。允许的数据类型集合见附录 A。
10.5.3 RDFSResource（扩充定义）
描述
注意 RDFtype 上的多重性为 [1..*]，意味着每个资源都必须有类型。然而，RDF 中的许多资源并未显式给出类型，因此从 RDF 视角看这似乎不直观。实质上，这表示每个资源至少是 rdfs:Resource 类型（这是从元建模与映射视角所要求的，以便在无需添加其他人造构造的情况下表示 RDF 和 OWL 个体）。但这并不必然意味着供应商在从模型实例生成 RDF/S 和/或 OWL 时应自动添加这些被推断的三元组。这只能视应用而定、审慎进行。
关联
- definedResource: RDFSResource [0..*]，位于关联 DefinedByResource 中——把一个特定资源与它所定义的其他资源相关联。
- RDFSisDefinedBy: RDFSResource [0..*]，位于关联 DefinedByResource 中——把一个资源与定义它的另一个资源相关联；rdfs:isDefinedBy 是 rdfs:seeAlso 的 subPropertyOf。
- RDFSseeAlso: RDFSResource [0..*]，位于关联 SeeAlsoForResource 中——把一个资源与可能提供其额外信息的另一个资源相关联。
- referringResource: RDFSResource [0..*]，位于关联 SeeAlsoForResource 中——把一个特定资源与它可能有助于定义的其他资源相关联。
- RDFtype: RDFSClass [1..*]，位于关联 TypeForResource 中——把资源与其类型相关联（即陈述该资源是其类型所指类的实例）。
约束
[1] RDFSseeAlso 与 RDFSisDefinedBy 必须有非空 IRI。
[2] RDFSisDefinedBy 是 RDFSseeAlso 的 subPropertyOf。
10.6 RDF 属性
RDF 概念与抽象语法规范 [RDF Concepts] 将 RDF 属性的概念描述为资源对之间的一种关系。
RDF Schema 定义了子属性（subproperty）概念。rdfs:subPropertyOf 属性可用于陈述一个属性是另一个属性的子属性。如果属性 P 是属性 P' 的子属性，则由 P 关联的所有资源对也由 P' 关联。术语超属性（super-property）常用作子属性的逆。如果属性 P' 是属性 P 的超属性，则由 P 关联的所有资源对也由 P' 关联。
RDF/RDFS 未定义一个作为所有属性之超属性的顶层属性。若供应商愿意，可在模型库中包含这样一个定义。属性图见图 10.6。

本体定义元模型（ODM），v1.1　45

===== [原文第 60 页] =====

[图：RDFS 包——属性图，图见原文档]

```
RDFSResource
(from RDFBase)
0..* DomainForProperty 0..*
+superPropertyOf RDFProperty +propertyForDomain +RDFSdomain RDFSClass
0..* (from RDFBase)
0..* RangeForProperty 0..*
PropertyGeneralization +propertyForRange +RDFSrange
0..*
+RDFSsubPropertyOf
```

图 10.6 - RDFS 包：属性图
10.6.1 RDFProperty（扩充定义）
关联
- RDFSdomain: RDFSClass [0..*]，位于关联 DomainForProperty 中——把属性链接到表示该属性域的零个或多个类。形如 P rdfs:domain C . 的三元组陈述：P 是类 rdf:Property 的实例，C 是类 rdfs:Class 的实例，并且以 P 为谓语的三元组的主语所指示的资源是类 C 的实例。当属性 P 有不止一个 rdfs:domain 属性时，以 P 为谓语的三元组的主语所指示的资源是所有这些 rdfs:domain 属性所述类的实例。
- RDFSrange: RDFSClass [0..*]，位于关联 RangeForProperty 中——把属性链接到表示该属性值域的零个或多个类。形如 P rdfs:range C . 的三元组陈述：P 是类 rdf:Property 的实例，C 是类 rdfs:Class 的实例，并且以 P 为谓语的三元组的宾语所指示的资源是类 C 的实例。当 P 有不止一个 rdfs:range 属性时，以 P 为谓语的三元组的宾语所指示的资源是所有这些 rdfs:range 属性所述类的实例。
- RDFSsubPropertyOf: RDFProperty [0..*]，位于关联 PropertyGeneralization 中——把属性链接到泛化它的另一个属性。属性 rdfs:subPropertyOf 用于陈述由一个属性关联的所有资源也由另一个属性关联。形如 P1 rdfs:subPropertyOf P2. 的三元组陈述：P1 是 rdf:Property 的实例，P2 是 rdf:Property 的实例，且 P1 是 P2 的子属性。rdfs:subPropertyOf 属性是传递的。
- superPropertyOf: RDFProperty [0..*]，位于关联 PropertyGeneralization 中——把属性链接到特化它的另一个属性（注意 superPropertyOf 不是 RDFS 概念）。
语义
属性可被特化。一个特化属性实例的存在，蕴含着关联同一组资源的被特化属性实例的存在。
10.6.2 RDFSClass（扩充定义）
关联
- propertyForDomain: RDFProperty [0..*]，位于关联 DomainForProperty 中——把类链接到以它为域的属性。

46　本体定义元模型（ODM），v1.1
===== [原文第 61 页] =====

- propertyForRange: RDFProperty [0..*]，位于关联 RangeForProperty 中——把类链接到以它为值域的属性。
10.7 容器与集合
RDF 容器（container）是用来表示分组的资源。同一资源可以在一个容器中出现不止一次。与物理世界中的包含不同，容器可以被包含在它自身之中。
图 10.7 给出为支持 RDF 容器与集合而定义的元模型元素。
[图：RDFS 包——容器与集合图，图见原文档]

```
+container +RDFfirst +list +originalList
0..* RDFSResource 0..1 0..* RDFList 0..*
(from RDFBase)
FirstElementInList
MemberOfResource 0..1 RestOfList
0..*
+RDFSmember +RDFrest
RDFSContainer RDFProperty
(from RDFBase)
RDFAlt RDFBag RDFSeq RDFSContainerMembershipProperty
```

图 10.7 - RDFS 包：容器与集合图
为不同的预期用途定义了三种不同的容器。rdf:Bag 用于指明该容器是无序的。rdf:Seq 用于指明容器各容器成员属性的数值次序是预期有意义的。rdf:Alt 容器用于指明对该容器的典型处理是从成员中选择其一。
10.7.1 RDFAlt
描述
这是 RDF"备选（Alternative）"容器构成的类。rdf:Alt 类习惯上用于向人类读者指明：典型处理将是选择容器的成员之一。容器的第一个成员（即 rdf:_1 属性的值）是默认选择。
属性
无。
关联
- 特化（Specialize）类 RDFSContainer
约束
无。

本体定义元模型（ODM），v1.1　47

===== [原文第 62 页] =====

语义
关于容器成员语义的讨论见 [RDF Concepts]。（注意，空白节点旨在被解释为存在量化变量，表示 rdf:Property 中 URI 的实例。）
10.7.2 RDFBag
描述
这是 RDF"袋（Bag）"容器构成的类。它习惯上用于指明该容器是无序的。
属性
无。
关联
- 特化（Specialize）类 RDFSContainer
约束
无。
语义
关于容器成员语义的讨论见 [RDF Concepts]。
10.7.3 RDFList
描述
该类表示对 RDF 集合（习惯上称为列表，list）以及其他列表式结构的描述。
属性
无。
关联
- originalList: RDFList [0..*]，位于关联 RestOfList 中——rdf:rest 的原列表。
- RDFfirst: RDFSResource [0..1]，位于关联 FirstElementInList 中——把列表链接到其第一个元素。
- RDFrest: RDFList [0..1]，位于关联 RestOfList 中——把列表链接到其去掉第一个元素后的子列表。
- 特化（Specialize）类 RDFSResource。
约束
无。
语义
rdf:Nil 是 rdf:List 的预定义实例，显式表示一个 rdf:List 的终结。由于 rdf:Nil 处于模型层，除附录 A 提供的模型库外，它不被显式表示。

48　本体定义元模型（ODM），v1.1

===== [原文第 63 页] =====

10.7.4 RDFSContainer
描述
这是 RDF 各容器类的超类。
属性
无。
关联
- 特化（Specialize）类 RDFSResource
约束
无。
语义
同一资源可以在一个容器中出现不止一次。容器的属性不一定就是其所有成员的属性。
10.7.5 RDFSContainerMembershipProperty
描述
rdfs:ContainerMembershipProperty 类的实例是 rdf:_1、rdf:_2、rdf:_3 ……等属性，用于陈述某资源是某容器的成员。该类的每个实例都是 rdfs:memberOf 属性的 rdfs:subPropertyOf。
属性
无。
关联
- 特化（Specialize）类 RDFProperty
约束
无。
语义
容器成员属性可应用于容器之外的资源。（注意，空白节点旨在被解释为存在量化变量，表示 rdf:Property 中 URI 的实例。）组成该类的实例见附录 A 给出的模型库。
10.7.6 RDFSeq
描述
这是 RDF"序列（Sequence）"容器构成的类。它习惯上用于指明容器各容器成员属性的数值排序是预期有意义的。

本体定义元模型（ODM），v1.1　49

===== [原文第 64 页] =====

属性
无。
关联
- 特化（Specialize）类 RDFSContainer
约束
无。
语义
关于容器成员语义的讨论见 [RDF Concepts]。
10.7.7 RDFSResource（扩充定义）
关联
- container: RDFSResource [0..*]，位于关联 MemberOfResource 中——把一个特定资源与作为其成员的其他资源相关联。
- list: RDFList [0..*]，位于关联 FirstElementInList 中——把一个特定资源与以它为首元素的列表相关联。
- RDFSmember: RDFSResource [0..*]，位于关联 MemberOfResource 中——把一个资源与它是其成员的另一资源（即包含它的资源）相关联。
10.8 RDF 源、数据集、文档与命名空间
图 10.8 规定了若干把 RDF 文档与其所含名称和语句链接起来的概念。虽然文档和图都可以关联语句集合，但命名空间定义以及命名空间前缀与 URI 之间的映射是关联到 RDF 文档的（在此对 XML Schema 的简化视角下——实际上它们关联到 XML 元素），而不是关联到 RDF 图。
注意，该模型支持一个文档内的多个图，也支持某个特定图覆盖多个文档。虽然实践中文档与图之间可以一一对应，但这两类例外情形的示例都收录在定义该语言的 RDF 规范集合及相关 W3C 文档中。
单图覆盖多文档。引用特定文档之外的定义（例如 XML Schema 数据类型）的能力，以及在 OWL 中直接导入此类定义的能力，自然会把图扩展到单一文档的边界之外。此外，[RDF Primer] 中讨论了 XML Base 的使用，使得相对 URI 可以基于不同于其出现文档的基 URI 来定义。这在例如存在镜像站点共享公共定义并在镜像站点处加以扩展、而无需在每个站点重复全部定义的情形下可能是合适的。在这类情形中，一个图可以跨多个文档，并且镜像站点文档的 URI 不同于其基 URI。因此，元模型提供了对不同于文档 URI 的 xml:base 的可选定义。
同一文档中的多个图。本体开发中的常见做法是在同一文档中有多个"主节点"——例如父类只是 owl:Thing 的多个概念，或 RDF 中没有定义"父类"的类。命名图（Named Graphs）的讨论中给出了一些显式例子（见 http://www.w3.org/2004/03/trix/，特别是 TriG 主页 http://www.wiwiss.fu-berlin.de/suhl/bizer/

50　本体定义元模型（ODM），v1.1

===== [原文第 65 页] =====

TriG/ 上给出的例子）。还可以设想其他情形，例如定义基于 SKOS 的概念方案或叙词表，以及管理此类方案的多个版本时（更多信息见 SKOS Core Guide，http://www.w3.org/TR/swbp-skos-core-guide，以及 http://www.w3.org/TR/swbp-thesaurus-pubguide）。为图命名提供了一种手段，使同一文档中定义的多个组件图可以作为单元被外部引用，例如支持图的映射与对齐。因此，NamedGraph 类可用于为需要此特性的应用支持图的命名。
界定 RDF 词汇表的范围。在共同定义 RDF 及其词汇语言 RDF Schema 的现行建议集中，作用域的概念多少有些不透明。这部分是由于 URI 在 RDF 中具有全局作用域。然而，我们需要一种谈论并建模"描述特定词汇表的资源集合"的方式。每个文档都与一个资源关联，其 URI 引用是该文档发布的主 URL。在 RDF XML 文档的序列化形式中，将其作为根元素上 xml:base 的值包含进去是一种良好实践。特定 RDF 词汇表的边界是共享某一基 URI 的语句（三元组）集合；在缺失该 URI 时，是以默认包含它的那个文档的基 URI 为基 URI 的图。
限定名与变换。关于 QName 与 rdf:ID 属性值如何被变换为 RDF URI 引用的指令在 [RDF Syntax] 中定义。此外，RDF/XML 还允许通过 XML Infoset 机制进一步缩写 RDF URI 引用：设置用于解析相对 RDF URI 引用的基 URI（xml:base），或者把基 URI 视为该文档的 URI。基 URI 适用于处理 RDF URI 引用的所有 RDF/XML 属性，包括 rdf:about、rdf:resource、rdf:ID 与 rdf:datatype。（关于 XML Base 的更多信息见 http://www.w3.org/TR/xmlbase/。）
其次，节点元素（而非属性元素）上的 rdf:ID 属性可替代 rdf:about 使用，并给出等价于 # 与 rdf:ID 属性值拼接的相对 RDF URI 引用。例如，若 rdf:ID="name"，则等价于 rdf:about="#name"。rdf:ID 提供了一项额外检查：同一名称在某一 xml:base 值（若未给出则为文档）的作用域内只能出现一次，因此有助于相对于同一 RDF URI 引用定义一组彼此不同的相关术语。
两种形式都要求已知基 URI：或者来自作用域内的 xml:base，或者（在引用当前文档之外的定义时）来自规定目标定义的 RDF/XML 文档的 URI。
注意，无论序列化文档中使用何种 XML 技术使 RDF/XML 更简洁可读，本元模型只表示最终得到的完整 IRI，而不管它在序列化文档中是如何表示的。

本体定义元模型（ODM），v1.1　51

===== [原文第 66 页] =====

[图] 原文第 66 页为整页插图（图题：图 10.8 - RDF 源、数据集、文档与命名空间图），图见原文档

52　本体定义元模型（ODM），v1.1

===== [原文第 67 页] =====

10.8.1 Document
描述
RDF 的概念模型是图。RDF 还提供了一种用于写下并交换 RDF 图的 XML 语法，称为 RDF/XML。一个 RDF 文档是 RDF 图到某一具体语法的序列化，如 [RDF Syntax] 所规定，该文档为图提供容器，并且习惯上还包含对文档中各语句所引用 XML 命名空间的声明。
RDF 把一组旨在用于 RDF 图的 IRI 称为词汇表（vocabulary）。此类词汇表中的 IRI 常被组织成可以用公共前缀表示的 QName 集合。词汇表所含的 IRI 通过把各自的局部名称追加到相关前缀而构成。这一做法在 OWL 本体开发中也常被用来提高可读性。虽然本元模型并不显式支持 QName，但提供了使供应商实现能够支持 QName 所需的元素。
属性
无。
关联
- triple: Triple [1..*]，位于关联 TripleForDocument 中——把文档链接到它所包含的三元组集合。
- xmlBase: Namespace [0..*]，位于关联 DefaultNamespaceForDocument 中——把文档链接到与该文档中语句相关联的一个或多个默认命名空间（xml:base 命名空间）。
- resourceDefined: RDFSResource [0..*]——该文档中定义的资源。
- 特化（Specialize）类 Source。
约束
无。
语义
RDF/XML 文档只要求是良构的 XML；并不意图针对 XML DTD（或 XML Schema）进行验证。
10.8.2 Namespace
描述
XML 命名空间（namespace）是一个名称集合，由一个 IRI 标识，在 XML 文档中用作元素类型和属性名。
属性
无。
关联
- namespaceDefinition: NamespaceDefinition [0..*]，位于关联 NamespaceForNamespaceDefinition 中——把一个命名空间定义链接到它所描述（解析到）的命名空间。
- namespaceIRI: IRI [1]，位于关联 IRINamespace 中——把命名空间链接到相应的 IRI。

本体定义元模型（ODM），v1.1　53

===== [原文第 68 页] =====

- resourcesGrouped: RDFSResource [0..*]——由该命名空间分组的资源，即基于其 IRI 的资源。
约束
[1] 命名空间应符合"[XMLNS]"第 4 页给出的规范。虽然可能无法用 OCL 对字符串定义约束来强制执行这一点（并且命名空间建议可能也未明确要求强制执行），但实现本元模型的工具有望在可能范围内支持 W3C 标准与相关 RFC。
语义
无。
10.8.3 NamespaceDefinition
描述
命名空间用一族保留属性来声明。这些属性与其他任何 XML 属性一样，可以直接给出，也可以默认给出。XML 文档中的某些名称（对应于非终结符 Name 的构造）可以作为限定名（qualified name）给出。前缀提供限定名的命名空间前缀部分，并且必须在命名空间声明中与某个命名空间 IRI 相关联。
命名空间定义在 RDF 与 OWL 中用于引用和/或导入外部规定的术语、词汇表或本体。
属性
- namespacePrefix: String [1]——表示命名空间前缀的字符串。
关联
- vocabulary: Source [1]——包含该命名空间定义的文档或其他源。
- namespace: Namespace [1]，位于关联 NamespaceDefinitionForNamespace 中——指明一个命名空间定义（若存在）恰好解析到一个命名空间。
约束
[1] 命名空间定义应符合 [XMLNS] 中给出的规范。
语义
无。
10.8.4 Triple
关联
- document: Document [1..*]，位于关联 TripleForDocument 中——包含该三元组的一个或多个文档。
- graph: Graph [0..1]——包含该三元组的逻辑图。

54　本体定义元模型（ODM），v1.1

===== [原文第 69 页] =====

10.8.5 NamedGraph
描述
命名图（named graph）是一个 IRI 与 RDF 图构成的偶对。它实际上提供了一种为 RDF 图命名、从而指称该图的方式。
属性
无。
关联
- graphForNG: Graph [1]——被命名的图。
- graphname: Namespace [1]——该图的名称（以 Namespace 表示）。
- 特化（Specialize）类 RDFResource。
约束
[1] 对 NamedGraph 而言，iri 角色上派生的 ResourceForReference 关联的多重性必须为 1。
语义
命名图是表示 RDF 图的一等对象。它以 IRI 命名。为命名图之间的关系预定义了两种关系类型（EquivalentGraph 与 SubGraphOf）。它们分别在被这些关系链接的各命名图所对应（处于 graphForNG 角色中）的 RDF 图之间断言等价关系与子集关系。
10.8.6 Graph
描述
RDF 图（graph）是 RDF 三元组的一个集合。RDF 图的节点集合是该图中各三元组的主语与宾语的集合。
元模型中的若干类，包括 Graph、RDFStatement、Document 等，(1) 是为完整性而收录的，(2) 是提供给供应商按应用的视角按需使用的。它们并非对所有工具都必要，也不一定对最终用户可见，这同样取决于应用需求。
属性
无。
关联
- namedGraph: NamedGraph [0..*]，位于关联 GraphForNamedGraph 中——把一个 RDF 图与可以表示它的各命名图相链接。
- triple: Triple [0..*]，位于关联 TripleForGraph 中——把图链接到它所包含的三元组。
约束
无。

本体定义元模型（ODM），v1.1　55

===== [原文第 70 页] =====

语义
如 [RDF Semantics] 所述，RDF 是一种断言式语言（assertional language），旨在用于定义形式词汇表并用它们陈述关于某领域的事实与公理。
RDF 图被定义为 RDF 三元组的一个集合。
对一个 RDF 三元组的断言表明：由谓语指示的某种关系在该三元组的主语与宾语所指示的事物之间成立。对一个 RDF 图的断言等于断言其中所有三元组，因此 RDF 图的含义是其包含的所有三元组对应语句的合取（逻辑与）。
10.8.7 Dataset
描述
RDF 数据集（dataset）是 RDF 图的一个汇集。RDF 数据集中的各图之间可以共享空白节点。
属性
无。
关联
- defaultGraph: Graph [1]——该数据集的默认图，没有名称，可以为空。
- namedGraph: namedGraph [0..*]——零个或多个命名图；每个命名图是由图名与 RDF 图组成的一个偶对。
约束
无。
10.8.8 Source
描述
RDF 源（source）是 RDF 图的一个持久而可变的源或容器。它是一种可以说拥有可随时间变化的状态的资源。该状态的一个快照（snapshot）可以表达为一个 RDF 图。例如，任何具有 RDF 承载表示的 Web 文档都可视为一个 RDF 源。与所有资源一样，RDF 源可以用 IRI 命名，因而可以在其他 RDF 图中被描述。
属性
- namespaceSuffixDelimiter: String [0..1]——默认为"/"，应无需指定；用于指明何时偏好使用"#"。
关联
- defaultNamespace: NameSpace [0..1]——该源的可选默认命名空间。
- namespaceDefinition: NamespaceDefinition [0..*]——该源的零个或多个命名空间定义，把命名空间与首选命名空间前缀相关联，包括该源自身的可选命名空间前缀以及在该源上下文中使用的其他前缀。
- xmlBase: IRI [0..1]——可选的 xmlbase，允许简洁地标识该源中的元素，并在非正式意义上把它们在一个词汇表中链接起来。

56　本体定义元模型（ODM），v1.1

===== [原文第 71 页] =====

- graph: graph [1..*]——与该源相关联的一个或多个图。
约束
[1] 必须指定 defaultNamespace 或至少一个 xmlBase。
[2] 任何 defaultNamespace 属性的字符串值必须符合 RFC 3986 定义的字符编码。
[3] 任何 xmlBase 属性的字符串值必须符合 RFC 3986 定义的字符编码。

本体定义元模型（ODM），v1.1　57

===== [原文第 72 页] =====

58　本体定义元模型（ODM），v1.1

===== [原文第 73 页] =====

11 OWL 元模型
11.1 概述
万维网本体语言（Web Ontology Language，OWL）是一种用于在万维网上发布和共享本体的语义标记语言。早期的知识表示语言虽然已被用于为特定用户社区（尤其是在科学领域以及公司专属的电子商务应用中）开发工具和本体，但它们在定义时并未考虑与万维网的总体体系结构以及语义网（Semantic Web）的体系结构相兼容。
OWL 同时使用 URI 进行命名，并使用 RDF 提供的 Web 描述框架，为本体增添以下能力：
- 跨多个系统分布的能力
- 对 Web 需求的可伸缩性
- 与可访问性和国际化方面的 Web 标准相兼容
- 开放性与可扩展性
OWL 构建在 RDF 与 RDF Schema 之上，扩充了用于描述属性和类的 RDFS 词汇表：其中包括类之间的关系（如不相交性）、基数（如"恰好一个"）、相等性、更丰富的属性类型刻画、属性特性（如对称性）以及枚举类等。
OWL 元模型是一个符合 MOF2 的元模型，允许用户使用 OWL 的术语集及其底层模型论语义来规约本体 [OWL S&AS]。OWL 元模型扩展了本文为 RDFBase、RDFS（RDF Schema）和 RDFWeb 定义的元模型集合。
OWL 提供了三种表达力递增的子语言，面向特定的用户社区与实现者社区：
- OWL Lite——主要支持那些只需要分类层次结构和简单约束的用户。
- OWL DL——支持那些希望在保持推理系统的计算完备性与可判定性的同时获得最大表达能力的用户。
- OWL Full——面向那些希望获得最大表达能力与 RDF 语法自由、且不需要计算保证的用户。
基于第 7 章"使用场景与目标"中所述使用场景导出的需求，ODM 被设计为既支持使用 OWL DL、也支持使用 OWL Full 进行本体开发，这二者基本上共享相同的抽象语法构造，主要在约束方面有所差异。我们没有明确覆盖 OWL Lite，但基础 OWL 包与 OWL DL 包中提供了全部构造以及许多相关约束。有意支持 OWL Lite 的厂商只需按需使用基础包中的相关构造，并收紧 OWL DL 包中的约束即可。
11.1.1 OWL 元模型的组织结构
主包 OWLBase 包含 OWL DL 与 OWL Full 共有的元模型构造——对应于万维网本体语言的抽象语法元素。两个额外的子包包含区分这两种方言（OWLDL 与 OWLFull）所需的约束。从合规性

本体定义元模型（ODM），v1.1　59

===== [原文第 74 页] =====

的角度来看，厂商可以选择支持主包以及两个下级包中的任意一个或两者，从而完整覆盖 OWL 的任意一种或两种方言。OWL 元模型的包结构及其对 RDF 元模型的依赖关系如图 11.1 所示。
[图：OWL 元模型包结构，图见原文档]
图 11.1 - OWL 元模型包结构
60　本体定义元模型（ODM），v1.1

===== [原文第 75 页] =====

11.1.2 设计考量
11.1.2.1 命名
与 RDF 元模型中的做法一致，前缀被用于命名分别直接表示 OWL 类和 OWL 属性的 MOF 类与 MOF 属性。例如，OWLClass 表示 owl:Class，OWLimports 表示 owl:imports。Individual（个体）没有前缀，它表示在 OWL 的 RDF/XML 序列化中未被显式定义的事物。这一约定的例外包括 OWLUniverse 与 OWLStatement，它们是为厂商将 RDF 图和/或 RDF 语句映射到 OWL、映射到其他元模型等用途而引入的。
11.2 OWLBase 包——OWL 本体
如图 11.2 所示，一个 OWL 本体由以 RDF 图和三元组来定义的事实、公理与注释的集合构成。ontologyID（即本体凭借其资源身份所具有的 URI 引用形式）使我们能够就某一特定本体作出陈述——包括诸如该特定本体与其他本体之间的关系、版本信息等注释。
[图：本体图，图见原文档]
图 11.2 - 本体图
11.2.1 OWLOntology
描述
一个 OWL 本体包含一个由注释、公理和事实构成的序列。OWL 本体上的注释可用于记录作者身份以及与本体相关联的其他信息，包括对其他本体的导入（imports）引用。OWLOntology 的主要内容承载于其公理与事实之中，它们提供关于本体中类、属性和个体的信息。

本体定义元模型（ODM），v1.1　61

===== [原文第 76 页] =====

在抽象语法中，本体名称用于承载与在 Web 上发布本体相关联的含义。其意图是：抽象语法中本体的名称就是可以找到该本体的 URI，尽管这并不属于 OWL 形式含义的一部分。导入注释实际上是指示检索某个 Web 文档并将其视为一个 OWL 本体的指令。
属性
无。
关联
- currentOntology: OWLOntology [0..*]，位于关联 BackwardCompatibleWith 中——将一个本体链接到零个或多个与其具有向后兼容关系的其他本体。
- OWLbackwardCompatibleWith: OWLOntology [0..*]，位于关联 BackwardCompatibleWith 中——将一个本体链接到零个或多个与其具有向后兼容关系的其他本体。
- importingOntology: OWLOntology [0..*]，位于关联 Imports 中——将一个本体链接到它导入的零个或多个其他本体。
- OWLimports: OWLOntology [0..*]，位于关联 Imports 中——将一个本体链接到它导入的零个或多个其他本体。
- incompatibleOntology: OWLOntology [0..*]，位于关联 IncompatibleWith 中——将一个本体链接到零个或多个与其不兼容的其他本体（通常用于表明某一本体的较新版本相对于先前版本引入了破坏性变更）。
- OWLincompatibleWith: OWLOntology [0..*]，位于关联 IncompatibleWith 中——将一个本体链接到零个或多个与其不兼容的其他本体。
- newerOntology: OWLOntology [0..*]，位于关联 PriorVersion 中——将一个本体链接到零个或多个作为当前本体较早版本的其他本体。
- OWLpriorVersion: OWLOntology [0..*]，位于关联 PriorVersion 中——将一个本体链接到零个或多个作为当前本体较早版本的其他本体。
- OWLversionInfo: RDFSLiteral [0..*]，位于关联 VersionInfo 中——将一个本体链接到一个提供版本信息的注释。
- triple: Triple [1..*]，位于关联 TripleForOntology 中——将一个本体链接到它包含的一个或多个三元组。
- Specialize Class RDFSResource
约束
无。
语义
OWL 本体的语义在 [OWL S&AS] 中描述。
一个 owl:imports 语句引用另一个包含定义的 OWL 本体，该本体的含义被视为导入方本体含义的一部分。每个引用由一个 URI 构成，指明从何处导入该本体。在语法上，owl:imports 是一个以类 owl:Ontology 作为其定义域和值域的属性。

62　本体定义元模型（ODM），v1.1

===== [原文第 77 页] =====

owl:imports 语句是传递的，即：如果本体 A 导入 B，而 B 又导入 C，则 A 同时导入 B 和 C。将一个本体导入其自身被视为空操作，因此，如果本体 A 导入 B 且 B 导入 A，则二者被视为等价。
一个 owl:versionInfo 语句通常以一个给出本版本相关信息的字符串作为其宾语，例如 RCS/CVS 关键字。除 RDF(S) 模型论所赋予的含义之外，该语句对本体的逻辑含义没有其他贡献。尽管这一属性通常用于对本体作出陈述，但它可以应用于任何 OWL 构造。
一个 owl:priorVersion 语句包含对另一个本体的引用。它将所指定的本体标识为包含它的本体的一个先前版本。除 RDF(S) 模型论所赋予的含义之外，这在模型论语义中没有含义。不过，软件可以利用它按版本组织本体。
一个 owl:backwardCompatibleWith 语句包含对另一个本体的引用。它将所指定的本体标识为包含它的本体的一个先前版本，并进一步表明二者向后兼容。特别地，这表明先前版本中的所有标识符在新版本中具有相同的预期解释。因此，这是向文档作者发出的一个提示：他们可以放心地修改其文档以转而采用新版本（只需更新命名空间声明和 owl:imports 语句，使其指向新版本的 URL）。如果两个版本之间未声明 owl:backwardCompatibleWith，则不应假定二者兼容。
一个 owl:incompatibleWith 语句包含对另一个本体的引用。它表明包含它的本体是所引用本体的一个较新版本，但与后者不向后兼容。本质上，它是供那些希望明确声明"文档若不先检查是否需要相应变更，就不能升级使用新版本"的本体作者使用的。
11.2.2 RDFSLiteral（增补定义）
关联
- dataRange: OWLDataRange [0..*]，位于关联 ElementsForDataRange 中——将枚举清单中的一个或多个字面量链接到零个或多个 OWL DataRange。
- ontology: OWLOntology [1]，位于关联 VersionInfo 中——将一个 owl:versionInfo 注释链接到它所描述的本体。
- restrictionClass: HasValueRestriction [0..*]，位于关联 HasLiteralValue 中——可选地将一个字面量链接到一个取值（has value）属性限制。
11.3 OWLBase 包——类表达式
正如 [OWL Reference] 所述，类提供了一种将具有相似特征的资源编组的抽象机制。与 RDF 类一样，每个 OWL 类都可以与一个个体集合相关联，该集合称为类外延（class extension）。类外延中的个体称为该类的实例。类具有一个内涵意义（即其底层概念），它与类外延相关联但并不等同。因此，两个类可能具有相同的类外延，却仍是不同的类。OWL 类通过"类表达式"（class expression）来描述，类表达式可以组合成"类公理"（class axiom）。
如图 11.3 所示，类表达式描述一个 OWL 类：或者通过类名，或者通过规约一个未命名匿名类的类外延。OWL 区分六种类表达式：
1. 类标识符（一个 IRI）
2. 个体的穷举枚举

本体定义元模型（ODM），v1.1　63

===== [原文第 78 页] =====

3. 属性限制
4. 类表达式的交
5. 类表达式的并
6. 类表达式的补
第一种类型较为特殊，它通过类名（在语法上表示为一个 URI 引用）来描述一个类。其余五种类表达式则通过对类外延施加约束来描述一个匿名类。
[图：OWL 类表达式图，图见原文档]
图 11.3 - OWL 类表达式图
如图 11.4 所示，OWL 属性限制描述的是一类特殊的类表达式，它们可能是、也可能不是匿名类，由所有满足该限制的个体构成。
OWL 区分两种属性限制：取值约束（value constraint）与基数约束（cardinality constraint）。OWL 取值约束用于在某属性应用于特定类表达式时约束该属性的值域，这不同于 rdfs:range 属性的概念（后者本质上是全局性的，适用于该属性被使用的所有情形）。OWL 基数约束类似于 UML 的多重性，用于约束一个属性可拥有的值的个数，同样是在其所应用的特定类表达式的语境之下。
描述逻辑中使用的三种高级类构造子可以视为表示作用于类上的 AND、OR 与 NOT 运算符。相应的运算符具有标准的集合运算符名称：交（intersection）、并（union）与补（complement）。这些语言构造还具有一个共同特征：它们可以包含嵌套的类表达式，数量为一个（补）或多个（并、交）。

64　本体定义元模型（ODM），v1.1

===== [原文第 79 页] =====

11.3.1 ClassExpression
描述
类表达式描述一个 OWL 类：或者通过类名，或者通过规约一个未命名匿名类的类外延。
属性
无。
关联
- complementClass: ComplementClass [0..*]，位于关联 ComplementClassForComplement 中——将一个类链接到另一个被定义为其集合补的类。
- disjointClass: OWLClass [0..*]，位于关联 DisjointWith 中——将一个类链接到零个或多个与之不相交的类。
- OWLdisjointWith: OWLClass [0..*]，位于关联 DisjointWith 中——将一个类链接到零个或多个与之不相交的类。
- equivalentClass: OWLClass [0..*]，位于关联 EquivalentClass 中——将一个类链接到零个或多个被认为与其等价的类。
- OWLequivalentClass: OWLClass [0..*]，位于关联 EquivalentClass 中——将一个类链接到零个或多个被认为与其等价的类。
- intersectionClass: IntersectionClass [0..*]，位于关联 IntersectionClassForIntersection 中——将一个类链接到它所参与的零个或多个交。
- restrictionClass: AllValuesFromRestriction [0..*]，位于关联 AllValuesFromClass 中——将一个类链接到一个 owl:allValuesFrom 限制，该类为这个限制提供值域（即取值集合）。
- restrictionClass: SomeValuesFromRestriction [0..*]，位于关联 SomeValuesFromClass 中——将一个类链接到一个 owl:someValuesFrom 限制，该类为这个限制提供值域（即取值集合）。
- unionClass: UnionClass [0..*]，位于关联 UnionClassForUnion 中——将一个类链接到它所参与的零个或多个并。
- Specialize Class RDFSClass
约束
除 OWLClass 之外，ClassExpression 必须是匿名的：具体而言，属性 IRIForResource 必须为空。
语义
更多语义见形式化的 [OWL S&AS]。

本体定义元模型（ODM），v1.1　65

===== [原文第 80 页] =====

11.3.2 ComplementClass
描述
一个 owl:complementOf 语句描述这样一个类：其类外延恰好包含那些不属于作为该语句宾语的类表达式的类外延的个体。它类似于逻辑否定：该类外延由那些不是补类的类外延成员的个体构成。
属性
无。
关联
- OWLcomplementOf: ClassExpression [1]，位于关联 ComplementClassForComplement 中——将一个类链接到它的集合补。
- Specialize Class ClassExpression
约束
无。
语义
更多语义见形式化的 [OWL S&AS]。
11.3.3 EnumeratedClass
描述
"枚举"类型的类表达式用 owl:oneOf 属性定义。这一 OWL 内置属性的值必须是一个由作为该类实例的个体构成的清单。这使我们能够通过穷举一个类的实例来描述该类。用 owl:oneOf 描述的类的类外延恰好包含所枚举的个体，不多也不少。个体清单通常借助 RDF 构造 rdf:parseType="Collection" 来表示，该构造为写下一组清单元素提供了便利的简写形式。
属性
无。
关联
- OWLoneOf: Individual [0..*]，位于关联 EnumeratedClassForIndividual 中——将一个类链接到由其实例个体构成的清单。
- Specialize Class ClassExpression
约束
[1] 所指定的个体集合构成类外延的完整定义。

66　本体定义元模型（ODM），v1.1

===== [原文第 81 页] =====

语义
请注意，使用枚举即预设类外延是完整的。此外，枚举类的元素未必唯一，且不适用唯一名假设（unique names assumption）。
11.3.4 Individual
描述
个体用个体公理（也称"事实"）定义。OWL 支持两种类型的事实：(1) 关于个体类成员资格和属性值的事实；(2) 关于个体同一性的事实。许多事实是定义个体的类成员资格和个体的属性值的语句；它们也可以引用匿名个体。
属性
无。
关联
- allDifferent: OWLAllDifferent [0..*]，位于关联 DistinctIndividuals 中——将一个个体链接到它作为其成员的一个惯用类 OWLAllDifferent，表明它与该类的其他成员两两不相交（彼此不同）。
- enumeratedClass: EnumeratedClass [0..*]，位于关联 IndividualForEnumeratedClass 中——将一个个体链接到零个或多个以其为成员的枚举类。
- differentIndividual: Individual [0..*]，位于关联 DifferentIndividual 中——将一个个体链接到另一个与之不同（两两不相交）的个体。
- OWLdifferentFrom: Individual [0..*]，位于关联 DifferentIndividual 中——将一个个体链接到另一个与之不同（两两不相交）的个体。
- sameIndividual: Individual [0..*]，位于关联 SameIndividual 中——将一个个体链接到另一个与之相等（相同）的个体。
- OWLsameAs: Individual [0..*]，位于关联 SameIndividual 中——将一个个体链接到另一个与之相等（相同）的个体。
- restrictionClass: HasValueRestriction [0..*]，位于关联 HasIndividualValue 中——将一个个体链接到一个以它作为取值的限制类。
- Specialize Class RDFSResource
约束
无附加约束。
语义
请注意，OWL 中的个体具有一个"默认类型"（即 owl:Thing），并且可以有零个或多个显式"类型"（即除 owl:Thing 之外，还可以是零个或多个类的成员）。这意味着，人们可以在 OWL 本体中断言一个个体存在，而不必对其类成员资格、它可能具有的其他属性或这些属性的取值作任何陈述。这与更为传统的 UML 建模不同，这种做法在本体开发中很常见。OWL 还支持多重继承。更多语义见形式化的 [OWL S&AS]。

本体定义元模型（ODM），v1.1　67
===== [原文第 82 页] =====

11.3.5 OWLClass
描述
OWLClass 是一个作为命名资源的类。
属性
- isDeprecated: Boolean [0..1]——表明该类表达式的使用已被弃用。
关联
- Specialize Class ClassExpression
约束
无附加约束。
语义
无附加语义。
11.3.6 IntersectionClass
描述
owl:intersectionOf 属性将一个类链接到一个类表达式清单。一个 owl:intersectionOf 语句描述这样一个类：其类外延恰好包含那些是清单中所有类表达式的类外延成员的个体。
属性
无。
关联
- OWLintersectionOf: ClassExpression [2..*]，位于关联 IntersectionClassForIntersection 中——将一个交类链接到参与该交的各个类。
- Specialize Class ClassExpression
约束
无附加约束。
语义
owl:intersectionOf 可视为类似于逻辑合取。
11.3.7 UnionClass
描述
owl:unionOf 属性将一个类链接到一个类表达式清单。一个 owl:unionOf 语句描述一个匿名类：其类外延包含那些至少出现在清单中某一个类表达式的类外延中的个体。

68　本体定义元模型（ODM），v1.1

===== [原文第 83 页] =====

属性
无。
关联
- OWLunionOf: ClassExpression [2..*]，位于关联 UnionClassForUnion 中——将一个并类链接到参与该并的各个类表达式。
- Specialize class ClassExpression
约束
无附加约束。
语义
owl:unionOf 类似于逻辑析取。
11.3.8 限制
OWL 限制图如下所示。

本体定义元模型（ODM），v1.1　69

===== [原文第 84 页] =====

[图：OWL 限制图，图见原文档]
图 11.4 - OWL 限制图
70　本体定义元模型（ODM），v1.1

===== [原文第 85 页] =====

11.3.8.1 OWLRestriction
描述
类 owl:Restriction 被定义为 owl:Class 的一个子类。一个限制类应当恰好有一个使用 owl:onProperty 属性将该限制链接到某一特定属性的三元组。该限制类还应当恰好有一个三元组，表示对所讨论属性的取值约束或基数约束，例如该属性的基数恰好为 1。该限制还可以可选地拥有一个三元组，将受限属性的取值限定为具有某一指定类的个体。
属性限制既可应用于数据属性（其值为数据字面量的属性），也可应用于对象属性（其值为个体的属性）。
属性
无。
关联
- OWLonProperty: RDFProperty [1]，位于关联 RestrictionOnProperty 中——将一个 OWL 限制类链接到约束它的属性。
- Specialize Class ClassExpression
约束
[1] 一个限制类必须恰好有一个数目约束或取值约束。
语义
更多语义见形式化的 [OWL S&AS]。
11.3.8.2 CardinalityRestriction
描述
该抽象类表示所有基数限制共有的性质。
属性
- cardinality: UnlimitedNatural [1]——表示用于该限制的基数。其解释因具体基数限制种类的不同而由各子类分别给出。
关联
- qualifiedByClass: ClassExpression [0..1]——表示按类成员资格对该限制所作的可选限定——若不为空，则该属性不仅必须满足基数要求，还必须满足类成员资格要求。
- Specialize Class OWLRestriction
约束
无附加约束。
语义
无附加语义。

本体定义元模型（ODM），v1.1　71

===== [原文第 86 页] =====

11.3.8.3 ExactCardinalityRestriction
描述
基数约束 owl:cardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值域的数据值。包含 owl:cardinality 约束的限制描述了一个由所有就所讨论属性而言恰好拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。
11.3.8.4 MaxCardinalityRestriction
描述
基数约束 owl:maxCardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值空间的数值。包含 owl:maxCardinality 约束的限制描述了一个由所有就所讨论属性而言至多拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。

72　本体定义元模型（ODM），v1.1

===== [原文第 87 页] =====

11.3.8.5 MinCardinalityRestriction
描述
基数约束 owl:minCardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值空间的数值。包含 owl:minCardinality 约束的限制描述了一个由所有就所讨论属性而言至少拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。
11.3.8.6 AllValuesFromRestriction
描述
AllValuesFromRestriction（全称取值限制）描述这样一个类：对该类而言，所讨论属性的所有取值要么是类表达式的类外延的成员，要么是指定数据范围内的数据值。换言之，它定义了一个由这样的个体 x 组成的类：若二元组 (x, y) 是 P（所讨论的属性）的一个实例，则 y 相应地应是该类表达式的实例或该数据范围内的一个值。
属性
无。
关联
- OWLallValuesFromClass: ClassExpression [0..1]，位于关联 AllValuesFromClass 中——将限制类链接到包含其值域中全部个体的类表达式。
- OWLallValuesFromDataRange: DataRange [0..1]，位于关联 AllValuesFromDataRange 中——将限制类链接到包含其值域中全部数据值的数据范围。
- Specialize Class OWLRestriction
约束
[1] 一个 AllValuesFromRestriction 分别通过 AllValuesFromClass 关联或 AllValuesFromDataRange 关联标识恰好一个 ClassExpression 或一个 DataRange。

本体定义元模型（ODM），v1.1　73

===== [原文第 88 页] =====

语义
owl:allValuesFrom 约束类似于谓词逻辑中的全称（for-all）量词——对于正被描述的类的每一个实例，P 的每一个值都必须满足该约束。
11.3.8.7 HasValueRestriction
描述
HasValueRestriction（取值限制）描述一个由所有这样的个体构成的类：就这些个体而言，所讨论属性至少有一个在语义上等于 V 的值（它也可以有其他值）。
属性
无。
关联
- OWLhasIndividualValue: Individual [0..1]，位于关联 HasIndividualValue 中——将限制类链接到包含充当其取值角色的个体的类表达式。
- OWLhasLiteralValue: RDFSLiteral [0..1]，位于关联 HasLiteralValue 中——将限制类链接到充当其取值角色的字面量。
- Specialize Class OWLRestriction
约束
[1] 一个 HasValueRestriction 只链接到一个值：或者通过 OWLhasIndividualValue 链接的个体，或者通过 OWLhasLiteralValue 链接的字面量。
语义
无附加语义。
11.3.8.8 SomeValuesFromRestriction
描述
SomeValuesFromRestriction（存在取值限制）描述这样一个类：对该类而言，所讨论属性至少有一个取值要么是类表达式的类外延的成员，要么是指定数据范围内的数据值。换言之，它定义了一个由这样的个体 x 组成的类：至少存在一个 y（为该类表达式的实例或该数据范围内的值），使得二元组 (x, y) 是 P（所讨论的属性）的一个实例。这并不排除 P 还存在其他实例 (x, y')，其中 y' 不属于该类表达式或数据范围。
属性
无。
关联
- OWLsomeValuesFromClass: ClassExpression [0..1]，位于关联 SomeValuesFromClass 中——将限制类链接到包含其值域中至少一个值的类表达式。
- OWLsomeValuesFromDataRange: DataRange [0..1]，位于关联 SomeValuesFromDataRange 中——将限制类链接到包含其值域中至少一个数据值的数据范围。

74　本体定义元模型（ODM），v1.1

===== [原文第 89 页] =====

- Specialize Class OWLRestriction
约束
[1] 一个 SomeValuesFromRestriction 分别通过 SomeValuesFromClass 关联或 SomeValuesFromDataRange 关联标识恰好一个 ClassExpression 或一个 DataRange。
语义
owl:someValuesFrom 约束类似于谓词逻辑中的存在（there-exists）量词——对于正被描述的类的每一个实例，P 至少有一个值必须满足该约束。
11.3.8.9 HasSelfRestriction
描述
HasSelfRestriction（自身取值限制）描述一个由所有这样的个体构成的类：就这些个体而言，所讨论属性有一个在语义上等于其主语的值（它也可以有其他值）。
属性
无。
关联
无。
约束
onProperty 的定义域和值域必须相同。
语义
无附加语义。
11.4 OWLBase 包——属性
如图 11.5 所示，OWL 细化了 RDF 属性的概念，以支持两大类属性以及可能对本体文档化有用的注释属性：
- 对象属性（object property）——将个体与其他个体相关联。
- 数据属性（datatype property）——将个体与数据值相关联。
- 注释属性（annotation property）——允许我们对本体中的各种构造加注。
- 本体属性（ontology property）——允许我们就本体自身作出陈述。
对注释属性各种类别（即注释属性与本体属性）所作的区分是为支持 OWL DL 语义所必需的。此外，还提供了若干用于属性刻画的属性公理。
注：关于 OWL 属性继承的某些信息（例如某一特定对象属性或数据属性是否同时也是函数性的）可能无法被某些应用访问，原因在于 MOF 中关于多重分类的第 9466 号问题。在 MOF 问题得到充分解决、且 MOF 工具提供多重分类支持之前，绕过该问题的方法详见附录 F。

本体定义元模型（ODM），v1.1　75

===== [原文第 90 页] =====

[图：OWL 属性图，图见原文档]
图 11.5 - OWL 属性图
11.4.1 OWLAnnotationProperty
描述
OWL Full 不对本体中的注释施加任何约束。OWL DL 允许对类、属性、个体和本体头加注，如 11.8.1 所述。
OWL 预定义了五个注释属性，即：
- owl:versionInfo
- rdfs:label
- rdfs:comment
- rdfs:seeAlso
- rdfs:isDefinedBy
除元模型中给出的表示这些属性的关联之外，它们还定义于附录 A 提供的模型库中。
属性
无。
关联
- Specialize Class RDFProperty
76　本体定义元模型（ODM），v1.1

===== [原文第 91 页] =====

约束
[1] 一个注释属性的宾语必须是 RDFSLiteral、Individual 或 URIReference。
语义
无附加语义。
11.4.2 OWLDatatypeProperty
描述
数据属性用于将个体链接到数据值。数据属性被定义为 OWL 内置类 owl:DatatypeProperty 的一个实例。
属性
无。
关联
- Specialize Class Property
约束
[1] OWLDatatypeProperty 的值域被限定为数据值的集合，即 RDFSLiteral 的类外延的成员或 OWLDataRange 的实例。

```
context OWLDatatypeProperty RangeIsLiteral inv:
self.RDFSrange.oclIsKindOf (RDFSLiteral) or self.RDFSrange.oclIsKindOf (OWLDataRange)
```

语义
更多语义见形式化的 [OWL S&AS]。
11.4.3 OWLObjectProperty
描述
对象属性将一个个体与其他个体相关联。对象属性被定义为 OWL 内置类 owl:ObjectProperty 的一个实例。
属性
- isInverseFunctional: Boolean [0..1]——如果一个属性被声明为逆函数性的（inverse-functional），那么属性语句的宾语唯一地确定其主语（某个个体）。更形式化地说，如果我们对属性 P 声明 isInverseFunctional = true，且断言了 (x1, P, y) 与 (x2, P, y)，那么 x1 与 x2 相同（它们不能是不同的）。逆函数性属性类似于数据库中键（key）的概念。
请注意，isInverseFunctional 规定的是全局基数约束。也就是说，无论该属性应用于哪个类，该基数约束都必须成立。这不同于属性限制中所包含的基数约束。后者本身是类表达式，仅当属性应用于该类时才对该属性强制生效。

本体定义元模型（ODM），v1.1　77
===== [原文第 92 页] =====

- isTransitive: Boolean [0..1]——传递属性是指这样的属性：三元组 (x, P, y) 与 (y, P, z) 蕴涵 (x, P, z)。
- isSymmetric: Boolean [0..1]——对称属性是指这样的属性：三元组 (x, P, y) 蕴涵 (y, P, x)。
- isAsymmetric: Boolean [0..1]——非对称属性是指这样的属性：三元组 (x, P, y) 蕴涵 NOT(y, P, x)。
- isReflexive: Boolean [0..1]——自反属性是指三元组 (x, P, x) 恒为真的属性。
- isIrreflexive: Boolean [0..1]——反自反属性是指三元组 (x, P, x) 恒为假的属性。
关联
- inverseProperty: OWLObjectProperty [0..*]，位于关联 InverseProperty 中。
- OWLinverseOf: OWLObjectProperty [0..*]，位于关联 InverseProperty 中。
- Specialize Class Property
约束
[1] OWLObjectProperty 的值域被限定为个体的集合，即 OWLClass 的类外延的成员。

```
context OWLObjectPropertyRangeIsOWLClass inv:
(self.RDFSrange.oclIsKindOf (OWLClass))
```

[2] 若 isSymmetric = true 或 isTransitive = true，则定义域必须与值域相同。
[3] 若 isReflexive = true，则定义域必须与值域相同。
[4] isSymmetric 与 isAsymmetric 不得同时为真。
[5] isReflexive 与 isIrreflexive 不得同时为真。
语义
更多语义见形式化的 [OWL S&AS]。
11.4.4 OWLOntologyProperty
描述
描述本体的文档通常包含关于该本体自身的信息。本体是一种资源，因此可以使用来自 OWL 及其他命名空间的属性来描述它。本体属性本质上是一种注释属性，允许我们就当前本体和其他本体作出陈述，例如指明某一特定本体是当前本体的一个先前版本。
OWL 预定义了若干本体属性，即：
- owl:imports
- owl:priorVersion
- owl:backwardCompatibleWith
- owl:incompatibleWith

78　本体定义元模型（ODM），v1.1

===== [原文第 93 页] =====

属性
无。
关联
- Specialize Class RDFProperty
约束
[1] owl:OntologyProperty 的实例必须以类 owl:Ontology 作为其定义域和值域。

```
context OWLOntologyPropertyDomainRangeIsOWLOntology inv:
(self.RDFSdomain.oclIsKindOf(OWLOntology) and
self.RDFSrange.oclIsKindOf(OWLOntology))
```

语义
无附加语义。
11.4.5 Property
描述
Property 是一个抽象类，用于简化属性等价与弃用的表示，简化 OWL DL 与 OWL Full 的约束，并便于与其他元模型的映射。
属性
- isDeprecated: Boolean [0..1]——表明该属性的使用已被弃用。
- isFunctional: Boolean [0..1]——函数性属性是指对每个实例 x 只能有一个（唯一的）值 y 的属性，即：若断言了三元组 (x, P, y1) 与 (x, P, y2)，则 y1 必须与 y2 相同（它们不能是不同的）。
关联
- equivalentProperty: Property [0..*]，位于关联 EquivalentProperty 中——将一个属性链接到零个或多个被认为与其等价的属性。
- OWLequivalentProperty: Property [0..*]，位于关联 EquivalentProperty 中——将一个属性链接到零个或多个被认为与其等价的属性。
- Specialize Class RDFProperty
约束
无附加约束。请注意，与 RDF 中一样，在 OWL 中属性必须拥有 IRI，此处这些 IRI 继承自 RDFProperty。
语义
无附加语义。

本体定义元模型（ODM），v1.1　79

===== [原文第 94 页] =====

11.5 OWLBase 包——个体
OWL 中的个体通过个体公理（也称"事实"）定义。本体开发中可使用两种类型的事实：
- 关于个体类成员资格和属性值的事实。
- 关于个体同一性的事实。
许多语言采用所谓的"唯一名"假设：不同的名称指称世界中的不同事物。而在 Web 上，这样的假设并不成立。例如，同一个人可能以许多不同的方式（即用不同的 URI 引用）被指称。因此，OWL 不作这一假设。除非作出显式陈述表明两个 URI 引用指称的是同一个体还是不同个体，否则 OWL 工具原则上应假定两种情形都有可能。图 11.6 描绘了 OWL 中可用于就个体同一性陈述事实的一组构造。

```
RDFSResource OWLClass
(from RDFBase)
+OWLdifferentFrom
00....**
DifferentIndividual
+differentIndividual
Individual
00....** DistinctIndividuals OWLAllDifferent
22....** 00....**
00....**
+OWLdistinctMembers +allDifferent
+sameIndividual
SameIndividual
00....**
+OWLsameAs
```

图 11.6 - OWL 个体图
11.5.1 OWLAllDifferent
描述
在唯一名假设成立的本体中，使用 owl:differentFrom 很可能导致大量语句，因为所有个体都必须被声明为两两不相交。针对这类情形，OWL 以 owl:AllDifferent 构造的形式提供了一种特殊惯用法。owl:AllDifferent 是一个特殊的 OWL 内置类，为它定义了属性 owl:distinctMembers，该属性将 owl:AllDifferent 的一个实例链接到一个个体清单。这种语句的预期含义是：清单中的所有个体彼此互不相同。
请注意，owl:AllDifferent 的实例是空白节点（blank node）。
属性
无附加属性。
关联
- OWLdistinctMembers: Individual [2..*]，位于关联 DistinctIndividuals 中——规定某一特定个体集合中的个体彼此不同。

80　本体定义元模型（ODM），v1.1

===== [原文第 95 页] =====

- Specialize Class OWLClass
约束
[1] owl:AllDifferent 类的某一特定实例的全部成员彼此两两不相交。
语义
无附加语义。
11.6 OWLBase 包——数据类型与数据范围
OWL 使用 RDF 数据类型机制，该机制提供了一种引用 XML Schema 数据类型的方式 [XML Schema Datatypes]。请注意，如第 10 章所述，只建议在 RDF 和 OWL 中使用 XML Schema 数据类型的一个子集。
除 RDF 数据类型之外，OWL 还提供了若干用于定义数据值范围的构造：(1) 从 RDF 数据类型中标识一个特定的数据类型类（如 xsd:integer），数据范围中的值必须符合该类型；(2) 对某一 RDF 数据类型的一条限制，它利用 XML Schema 与 RDF 刻面（facet）；(3) 枚举数据类型，即由字面量构成的枚举清单；(4) 应用于其他数据类型的逻辑表达式。
数据类型图见图 11.7。

本体定义元模型（ODM），v1.1　81

===== [原文第 96 页] =====

[图：OWL 数据类型图，图见原文档]
图 11.7 - OWL 数据类型图
82　本体定义元模型（ODM），v1.1

===== [原文第 97 页] =====

11.6.1 DataRange
描述
DataRange 是一个用于构建数据类型表达式结构的抽象类。它表示一个匿名类型，但也可用于定义作为命名资源的 OWLDatatype。但请注意，这些数据类型自身不能带有 DatatypeRestriction，也不能用于对字面量分类。
属性
无。
关联
- Specialize Class RDFSClass
约束
[1] 除 OWLDatatype 之外，类表达式必须是匿名的：具体而言，属性 IRIForResource 必须为空。
语义
无附加语义。
11.6.2 OWLDatatype
描述
它表示一个命名的数据类型，该数据类型是一种资源，并使用 DataRange 定义。
属性
无。
关联
- dataRange: DataRange [1]——定义该数据类型的 DataRange。
约束
无附加约束。
语义
无附加语义。
11.6.3 OWLDataEnumeration
描述
它表示一个通过列出其完整取值集合来定义的 DataRange。
属性
无。

本体定义元模型（ODM），v1.1　83

===== [原文第 98 页] =====

关联
- dataOneOf: Literal [1..*]——将一个数据范围链接到由构成其取值的字面量组成的枚举清单。
约束
无附加约束。
语义
无附加语义。
11.6.4 DatatypeRestriction
描述
它表示作为对另一个数据类型（该类型必须是一个 RDFSDatatype）的限制的 DataRange。
属性
- minInclusive: String [0..1]——最小值（含）（用于数值型数据类型）。
- minExclusive: String [0..1]——最小值（不含）（用于数值型数据类型）。
- maxInclusive: String [0..1]——最大值（含）（用于数值型数据类型）。
- maxExclusive: String [0..1]——最大值（不含）（用于数值型数据类型）。
- minLength: UnlimitedNatural [0..1]——最小字符串长度（用于字符串数据类型）。
- maxLength: UnlimitedNatural [0..1]——最大字符串长度（用于字符串数据类型）。
- exactLength: UnlimitedNatural [0..1]——精确字符串长度（用于字符串数据类型）。
- pattern: String [0..1]——约束字符串数据类型的模式表达式。其语法与用法定义于 [XML Schema Datatypes] 的 4.3.4 节。
- langRange: String [0..1]——限制字符串数据类型所允许的自然语言。这是一个基本语言范围（Basic Language Range），如 OWL 2 规范第 4.3 节所规定。
关联
- datatypeRestricted: RDFSDataType [1]——该限制所应用于的源数据类型。
约束
[1] 下列属性中至多一个可以有值：minInclusive、minExclusive。
[2] 下列属性中至多一个可以有值：maxInclusive、maxExclusive。
[3] 下列属性中至多一个可以有值：minLength、exactLength。
[4] 下列属性中至多一个可以有值：maxLength、exactLength。
[5] 所使用的属性必须与 datatypeRestricted 所引用的类型相兼容，具体以各属性的描述为准。

84　本体定义元模型（ODM），v1.1

===== [原文第 99 页] =====

语义
无附加语义。
11.6.5 UnionDatatype
描述
一个 owl:unionOf 语句描述这样一个数据类型：其外延恰好包含那些属于作为该语句宾语的至少一个数据范围的外延的值。它类似于逻辑析取。
属性
无。
关联
- OWLunionOf: DataRange [2..*]——经并运算构成该数据类型的各个 DataRange。
约束
无附加约束。
语义
无附加语义。
11.6.6 IntersectionDatatype
描述
一个 owl:intersectionOf 语句描述这样一个数据类型：其外延恰好包含那些属于作为该语句宾语的每一个数据范围的外延的值。它类似于逻辑合取。
属性
无。
关联
- OWLintersectionOf: DataRange [2..*]——经交运算构成该数据类型的各个 DataRange。
约束
无附加约束。
语义
无附加语义。

本体定义元模型（ODM），v1.1　85

===== [原文第 100 页] =====

11.6.7 ComplementDatatype
描述
一个 owl:complementOf 语句描述这样一个数据类型：其外延恰好包含那些不属于作为该语句宾语的数据范围的外延的值。它类似于逻辑否定：该数据类型外延由那些不是补数据范围外延成员的值构成。
属性
无。
关联
- OWLcomplementOf: DataRange [1]——经补运算定义该数据类型的 DataRange。
约束
无附加约束。
语义
无附加语义。
11.7 OWLBase 包——OWL 全域
对 UML 用户而言，OWL 中较难理解的概念之一是：一个本体可以是一张跨越多个文档的巨大图，还有更多的定义分布在"广袤 Web 上的某些地方"的更多文档之中。然而，我们希望能够用 UML 工具表示这类概念，并希望将其他类型的模型映射到该元模型，作为本体开发的起点。虽然确实可以通过"遍历图"来确定某一特定本体所包含的语句集合、进而确定其内容，但这种方式——尤其从映射的角度看——可能相当笨拙。
此外，我们还希望能够定义一组约束，使我们得以区分遵循 OWL DL 的本体与符合 OWL Full 的本体。在图 11.8 中，我们给出了抽象 OWLUniverse 类的概念，它便于为映射目的而遍历本体，也有助于定义区分这两种 OWL 方言的约束。

86　本体定义元模型（ODM），v1.1

===== [原文第 101 页] =====

[图：OWL 全域图，图见原文档]
图 11.8 - OWL 全域图
11.7.1 OWLUniverse
描述
该类旨在简化如下情形中的打包/映射需求：需要能够确定共同构成某一特定 OWL 本体的类、个体和属性的集合。
属性
无。
关联
- ontology: OWLOntology [1..*]，位于关联 UniverseForOntology 中——规定该全域的成员所关联/描述的一个或多个 OWLOntology。
- Specialize Class RDFSResource
约束
无附加约束。
语义
无附加语义。
11.7.2 OWLOntology（增补定义）
关联
- owlUniverse: OWLUniverse [*]，位于关联 UniverseForOntology 中——规定该本体的一个或多个 OWL 全域。

本体定义元模型（ODM），v1.1　87
===== [原文第 102 页] =====

11.8 OWLDL 包——OWL DL 一致性约束
OWL 的 RDF 兼容模型论语义 [OWL S&AS] 将 OWL DL 全域定义为 RDF 全域的一个子集，该子集包含 OWL 类、个体和属性的集合，如图 11.8 所示。在这一语境下，类、数据类型、数据属性、对象属性、注释属性、本体属性、个体、数据值以及其他内置词汇表的集合两两不相交。

```
context OWLUniverse inv OWLDLDisjointPartition:
-- subclasses exhaust OWLUniverse
(self.oclIsKindOf(OWLClass) or self.oclIsKindOf(Individual) or self.oclIsKindOf(Property) or
self.oclIsKindOf(OWLDataRange) or self.oclIsKindOf(OWLAnnotationProperty) or
self.oclIsKindOf(OWLOntologyProperty)) and
-- subclasses are pairwise disjoint
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(Individual)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(Property)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(Property)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLDataRange) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(OWLDataRange) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLOntologyProperty))
```

在 OWL DL 中，一般还必须应用若干附加约束：
- 所有类和属性都必须被显式定型。

88　本体定义元模型（ODM），v1.1

===== [原文第 103 页] =====

- 关于个体相等与不同的公理只能涉及命名个体（这是范畴分离的一个结果）。
- 在 OWL DL 中，RDF 词汇表的使用受到严格限制 [OWL S&AS]。
- OWL、RDF 和 RDFS 词汇表不能被 OWL DL 中的语句修改。
11.8.1 OWL DL 中的类
在 OWL DL 中，OWLClass 被定义为 RDFSClass 的真子集。
11.8.2 OWL DL 限制
OWL DL 的取值限制还需满足以下附加限制。
11.8.2.1 AllValuesFromRestriction
约束
[1] 若链接到该 AllValuesFromRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 OWLDataRange 和 0 个 OWLClass。
[2] 若链接到该 AllValuesFromRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 OWLClass 和 0 个 OWLDataRange。
11.8.2.2 HasValueRestriction
约束
[1] 若链接到该 HasValueRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 RDFSLiteral 和 0 个 Individual。
[2] 若链接到该 HasValueRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 Individual 和 0 个 RDFSLiteral。
11.8.2.3 SomeValuesFromRestriction
约束
[1] 若链接到该 SomeValuesFromRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 DataRange 和 0 个 Class。
[2] 若链接到该 SomeValuesFromRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 Class 和 0 个 DataRange。
11.8.3 OWL DL 属性约束
在 OWL DL 中，必须严格保持数据属性、对象属性、注释属性与本体属性之间的两两分离。

```
context RDFProperty inv OWLDLDisjointPartition:
-- subclasses exhaust RDFProperty
(self.oclIsKindOf(OWLAnnotationProperty) or self.oclIsKindOf(OWLDatatypeProperty) or
self.oclIsKindOf(OWLObjectProperty) or self.oclIsKindOf(OWLOntologyProperty)) and
```

本体定义元模型（ODM），v1.1　89

===== [原文第 104 页] =====

```
-- subclasses are pairwise disjoint
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLDatatypeProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLObjectProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLDatatypeProperty) and self.oclIsKindOf(OWLObjectProperty)) and
not (self.oclIsKindOf(OWLDatatypeProperty) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLObjectProperty) and self.oclIsKindOf(OWLOntologyProperty))
```

11.8.3.1 OWLAnnotationProperty
描述
对注释属性的使用还需满足以下附加限制：
- 注释属性必须有一个如下形式的显式定型三元组：AnnotationPropertyID rdf:type owl:AnnotationProperty。
- 注释属性不得用于属性公理。因此，在 OWL DL 中不能为注释属性定义子属性或定义域/值域约束。
- 注释属性的宾语必须是数据字面量、URI 引用或个体。
约束
[1] 关联 RDFSrange 不能与 OWLAnnotationProperty 一起使用。
[2] 关联 RDFSdomain 不能与 OWLAnnotationProperty 一起使用。
[3] 不允许注释属性层次结构：关联 RDFSsubPropertyOf 不能与 OWLAnnotationProperty 一起使用。
11.8.3.2 OWLDatatypeProperty
描述
在 OWL DL 中使用数据属性还需满足以下附加限制：
- 数据属性的值域必须是数据范围或字面量。
- 属性等价仅在数据属性之间成立。
- 包括逆（inverse）、逆函数性、对称性与传递性在内的属性特性不能应用于数据属性。
约束
[1] 若在 OWLDatatypeProperty 上定义了关联 OWLequivalentProperty，则该等价关系另一端的 Property 也必须是 OWLDatatypeProperty 类型。
[2] 若在 OWLDatatypeProperty 上定义了关联 RDFSsubPropertyOf，则该泛化关系另一端的 RDFProperty 也必须是 OWLDatatypeProperty 类型。

90　本体定义元模型（ODM），v1.1

===== [原文第 105 页] =====

[3] OWLDatatypeProperty 的值域（超类 RDFProperty 上的关联 RDFSrange）被限定为 OWLDataRange。
11.8.3.3 OWLObjectProperty
描述
在 OWL DL 中使用对象属性还需满足以下附加限制：
- 对象属性、数据属性、注释属性与本体属性的集合必须互不相交。
- 基数约束（局部的或全局的）不能应用于传递属性、其逆属性或其任何超属性。
- 逆函数性属性、对称属性和传递属性必须是对象属性。
- 作为 inverseOf 的主语或宾语的属性必须是对象属性。
约束
[1] 若在 OWLObjectProperty 上定义了关联 OWLEquivalentProperty，则该等价关系另一端的 Property 也必须是 OWLObjectProperty 类型。
[2] 若在 OWLObjectProperty 上定义了关联 RDFSsubPropertyOf，则该泛化关系另一端的 RDFProperty 也必须是 OWLObjectProperty 类型。
[3] OWLObjectProperty 的值域（超类 RDFProperty 上的关联 RDFSrange）被限定为 OWLClass。
11.8.3.4 OWLOntologyProperty
描述
本体属性的使用适用与注释属性类似的限制：
- 本体属性必须有一个如下形式的显式定型三元组：OntologyPropertyID rdf:type owl:OntologyProperty。
- 本体属性不得用于属性公理。因此，在 OWL DL 中不能为本体属性定义子属性或定义域/值域约束。
- 本体属性的主语和宾语必须是本体。
约束
[1] 关联 RDFSrange 不能与 OWLOntologyProperty 一起使用。
[2] 关联 RDFSdomain 不能与 OWLOntologyProperty 一起使用。
[3] 不允许本体属性层次结构：RDFSsubPropertyOf 不能与 OWLOntologyProperty 一起使用。
11.8.3.5 TransitiveProperty
约束
[1] 不能在传递属性或其任何超属性上声明局部或全局基数约束，也不能在该属性的逆属性或该逆属性的任何超属性上声明。

本体定义元模型（ODM），v1.1　91

===== [原文第 106 页] =====

11.9 OWLFull 包——OWL Full 一致性约束
OWL DL 与 OWL Full 之间有若干关键区别，包括：
- RDF 词汇表的使用不受约束。
- 类与个体之间不存在不相交性，这使同一概念在同一本体或一组本体中的不同视角下所扮演的角色可以有所变化。
- 在 OWL Full 中 rdfs:class 与 owl:class 等价（而在 OWL DL 中，OWLClass 是 RDFSClass 的真子集，这意味着并非所有 RDF 类都是 OWL DL 类）。
- 在 OWL Full 中，数据值与个体不相分离，因此数据属性与对象属性之间的区分被放宽：(1) owl:Thing 等价于 rdfs:Resource；(2) owl:ObjectProperty 等价于 rdf:Property；(3) 因此实际上，owl:DatatypeProperty 是 owl:ObjectProperty 的子类。

92　本体定义元模型（ODM），v1.1

===== [原文第 107 页] =====

12 Common Logic 元模型
12.1 概述
公共逻辑（Common Logic，CL）是一种一阶逻辑语言，用于在开放网络上交换和传输信息 [ISO 24707]。它允许多种不同的语法形式，称为方言（dialect），所有方言都可以用一种共同的基于 XML 的语法来表达，并共享同一套语义。该语言具有声明式语义，这意味着无需解释器操纵表达式即可理解用 CL 写成的表达式的含义。CL 在逻辑上是全面的——在其最一般的形式下，它可以表达任意逻辑表达式。CL 具有纯一阶语义，并满足一阶语言的所有常见语义准则，例如紧致性与向下 Skolem-Löwenheim 性质。
将其视为本体定义元模型（ODM）不可分割的组成部分的动机包括：
- 使用 ODM 的本体学者可能需要表示表达力超出描述逻辑支持范围的约束与规则（例如用于语义网服务的组合），如第 7 章"使用场景与目标"所强调的。
- [ISO 24707] 中定义了从 CL 到若干常用知识表示标准之语法形式的规范性映射，包括知识交换格式（Knowledge Interchange Format，KIF）[KIF] 与概念图（Conceptual Graphs）[CGS]。
- CL 拥有一种规范性的基于 XML 的表层语法，称为 XCL（同样定义于 [ISO 24707]），这极大地提升了它在基于 Web 的应用中使用的潜力。
- 存在从万维网本体语言（OWL）[OWL S&AS] 到 CL 的直接映射，使 CL 推理器既能利用以 OWL 表达的本体、又能利用以 CL 书写的约束，从而求解仅靠 OWL 无法处理的更广泛的问题（见第 18 章"将 RDFS 与 OWL 映射到 CL"）。
总体而言，一阶逻辑为大多数常用知识表示语言（包括关系数据库）提供了基础；用一阶逻辑形式化的应用领域多于任何其他形式体系——其元数学性质已得到透彻理解。尤其是，CL 提供了一种现代形态的一阶逻辑，利用了其中一些应用领域（包括语义网）的最新研究成果。
一阶逻辑还可以为业务语义提供形式奠基。尽管 OMG 的《业务规则的业务语义》（Business Semantics For Business Rules，BSBR）RFP 的工作最初与 ODM 并行开展，但人们已作出大量努力，将 CL 用作《业务词汇与业务规则语义》（Semantics of Business Vocabulary and Business Rules，SBVR）规范的一阶逻辑基础。例如，Common Logic（因而也包括 ODM）如今支持不规则句（irregular sentence）——这是为满足 SBVR 的模态表示而新近加入 CL 抽象语法的成分。两项规范的后续版本都将尽可能修订以容纳额外的互操作性需求。
12.1.1 设计考量
CL 元模型依据 [ISO 24707] 定义，并在 CL 语言作者的帮助下开发，是对 CL 抽象语法的全面而准确的表示。如第 8 章"设计原理"所述，我们决定不依赖于 OCL 2.0 元模型，原因正在于这种依赖会引入不必要的复杂性和语义，而它们可能与 CL 的简洁性、高效性和形式语义不一致。语义上的不一致可能对下游推理产生非预期后果，限制利用 CL 元模型的基于 ODM 的应用的效用。CL 与 OCL 之间的映射可在 ODM 的一个附加部分（通过 OMG 的 RFC 过程）中加以考虑。这样的映射需要借助基于 CL 与 OCL 的推理引擎进行验证，而这在本规范定稿之前很可能无法具备。

本体定义元模型（ODM），v1.1　93

===== [原文第 108 页] =====

迄今为止，尽管已有多项关于 OWL 规则语言的提案提交给 W3C，但 W3C 目前尚未发布正式推荐标准。此类标准可考虑通过后续的 RFP/RFC 与 CL 元模型集成，或作为映射到 CL 元模型的额外候选对象。
CL 的完整语法与形式语义记录于 [ISO 24707]，它们对于理解任何遵循 ODM/CL 的工具所导入、管理、操纵或生成的表达式而言至关重要。
12.1.2 建模说明
下文记录的所有 OCL 约束均已使用 OCL 工具验证。
12.2 短语图
短语（Phrase）为以公共逻辑或其任何语法变体书写的、构成本体（或与某一 OWL 本体相关联的约束集合）的元素提供了编组与划定作用域的机制。CL 元模型顶层元素的概览见图 12.1。

```
+namedText +commentedText
NameForText 00....** 00....11
Text
11
+body 00....**
+text
Name
PhraseForText
name : String +phrase
00....**
00....**
+excludedName ModuleBody Phrase CommentedText
ExcludedName
+exclusionSet +moduleForBody +commentForText
00....** 00....** 00....**
ExclusionSet ExcludedSet Module Importation Sentence Comment
00....11 00....** comment : String
+exclusionSet +module 11 00....**
+module +context
ModuleName
+localDomain NameForImportation
11
Identifier
00....11 11
+assertedContent
+identifierForText
```

图 12.1 - 短语
12.2.1 Comment
描述
Comment（注释）是一种"数据片段"，为对某一特定短语或句子集合加注提供了手段。公共逻辑对注释的性质不作任何限制。

94　本体定义元模型（ODM），v1.1

===== [原文第 109 页] =====

属性
- comment: String [1]——作为对该短语的注释的字符串。
关联
- commentedText: Text [0..1]，位于关联 CommentedText 中——该注释所应用于的文本。
- Specialize Class Phrase
约束
无。
语义
无。
12.2.2 ExclusionSet
描述
模块可以可选地拥有一个名字的排除清单，这些名字的指称对象可被排除在局部论域之外。这些名字称为非论域名字（non-discourse name）。
属性
无。
关联
- excludedName: Name [0..*]，位于关联 ExcludedName 中——作为该 ExclusionSet 成员的名字。
- module: Module [0..*]，位于关联 ExcludedSet 中——排除这组名字的一个或多个模块。
约束
无。
语义
ExclusionSet 本质上表示与某一特定论域相关的某个非论域名字集合。更多细节见 [ISO 24707]。
12.2.3 Identifier
描述
标识符是显式用于标识一个模块或一段公共逻辑文本的名字。
属性
无。
关联
- context: Importation [0..*]，位于关联 NameForImportation 中——将一个标识符链接到引用它的导入。

本体定义元模型（ODM），v1.1　95

===== [原文第 110 页] =====

- module: Module [1]，位于关联 ModuleName 中——将一个标识符链接到它所命名的模块。
- namedText: Text [0..1]，位于关联 NameForText 中——将一个标识符链接到它所命名的文本。
- Specialize Class Name
约束
无。
语义
用于在网络上为文本命名的名字被理解为刚性的且作用域是全局的，从而该名字可在整个通信网络中用于标识被命名之物——此处即公共逻辑文本或模块。（进一步讨论见 [RFC2396]。）以这种方式全局地附着于其指称对象的名字就是一个标识符，它通常伴随有一套约定与协议体系，这些约定与协议规定了如何使用此类名字在使用该方言的网络上识别、定位与传输信息片段。虽然这些约定的细节超出了本规范的范围，但我们可以这样概括其效果：发布一个命名的公共逻辑文本（或模块）的行为，意图将该名字确立为该文本的刚性标识符；而公共逻辑通过要求所有解释在适用于发布所处的网络情形时必须遵循此类约定，来承认这一点。
请注意，就导入而言，名字用于标识模块，这在语义中通过双重解释来实现。"import"条件是：(import x) 在 I 中为真，当且仅当 I(I(x)) 为真。换言之，对标识符作解释即得到其所指称之物。若该名字恰是一个 CL 本体（I(x) 是一个本体），则再对它作一次解释 I(I(x)) 会返回一个真值；因此，(import x) 表明 x 是一个被*本*本体（执行导入的那一方）断言为真的本体。
12.2.4 Importation
描述
导入包含一个名字。其意图是：该名字是文本之外表示的一段公共逻辑内容的标识符，而导入在文本中重新断言该内容。
属性
无。
关联
- assertedContent: Identifier [1]，位于关联 NameForImportation 中——被导入模块的名字；导入的名字实参通常是一个 URI。
- Specialize Class Phrase
约束
无。
语义
导入构造要求我们假定存在一种全局的模块命名约定，并且模块名字在形式解释中指称实体。公共逻辑使用与 RDF 和 OWL 相同的语义网约定，该约定基于 W3C 关于在 XML 中表示命名空间的推荐标准（见第 4 页"[XMLNS]"）。

96　本体定义元模型（ODM），v1.1

===== [原文第 111 页] =====

导入短语的含义是：应将其所包含的名字理解为标识某段公共逻辑内容，且该导入为真当且仅当该内容为真。因此，导入相当于将某段公共逻辑内容从一个"位置"虚拟地"复制"到另一个"位置"。这种"位置"与"复制"的概念只有在通信网络上部署逻辑内容的语境中才能理解。通信网络（或简称网络）是一个由主体构成的系统，这些主体能够存储、发布或处理公共逻辑文本，并能借助与该网络相关联的信息传输协议彼此传送公共逻辑文本。
12.2.5 Module
描述
模块由一个名字、一个可选的称为排除集的名字集合以及一个称为正文文本的文本构成。模块名指示理解该文本的"局部论域"；排除清单指出文本中任何被排除在局部论域之外的名字（即作用域在局部论域之外的变量）。
属性
无。
关联
- body: Text [1]，位于关联 ModuleBody 中——该模块所包含的正文，即短语的集合。
- exclusionSet: ExclusionSet [0..1]，位于关联 ExcludedSet 中——与给定模块相关联的可选名字集合，即排除清单。
- localDomain: Identifier [1]，位于关联 ModuleName 中——与模块相关联的逻辑名（对大多数应用、尤其是基于 Web 的应用而言，模块名必须唯一）。
- Specialize Class Phrase
约束
在用 CL 为 Web 定义本体的情形下，模块名采用统一资源标识符 [RDF Syntax] 或 URI 引用的形式，并且是全局的（因而必须唯一）。
语义
模块为 CL 本体提供作用域划定机制，对应于 RDF 图 [RDF Primer] 或文档，或对应于 OWL 本体。在 CL 约束与某一 RDFS/OWL 本体相关联的情形下，模块名应当是相应 RDF 文档的名字，并具有相同的 URI 或 URI 引用（即该 RDFS/OWL 本体的 URI 或 URI 引用）。
CL 语法允许模块陈述预期的论域、将模块与其他论域显式关联，以及表达对符号语法角色的预期限制。这一特性对基于组件的本体（或微理论）构建至关重要，因而与任何基于 MDA 的创作环境都相关。

本体定义元模型（ODM），v1.1　97
===== [原文第 112 页] =====

12.2.6 Name
描述
名字是任何被理解为指称全域中某事物的词法记号或字符串。CL 设计哲学的一部分就是避免在各名字类型之间作语法区分，使本体可以自由使用名字而无需语法对齐机制。名字是 CL 中的初始指称元素，指称特定本体的元素，例如模块名、角色名、关系或数。
面向 Web 使用的方言应允许将统一资源标识符与 URI 引用 [RDF Syntax] 用作名字。公共逻辑方言应依据 Unicode [ISO 10646] 约定来定义名字。
属性
- name: String [1]——象征该名字的字符串。
关联
- exclusionSet: ExclusionSet [0..*]，位于关联 ExcludedName 中——涉及该名字的可选排除清单。
- binding: Binding [1]，位于关联 BoundName 中——在量化句中将一个名字（变量）与相应的绑定相关联（即该名字成为一个绑定）。
- Specialize Class Term
约束
[1] 若干 CL 方言的词法语法给出了若干指定有效名字的规则，这些规则无法用 OCL 表达，因而被交给 CL 解析器处理（例如识别不能嵌入名字中的特殊字符、要求遵循 Unicode 约定、对作为 URI 或 URI 引用的逻辑名字的附加约束等）。
[2] 名字与序列标记是不相交的语法范畴，且各自与所有其他语法范畴不相交。
语义
CL 抽象语法中仅有的未定义词项是名字与序列标记。对它们唯一必需的约束是二者必须互斥。公共逻辑不要求将名字与变量区分开，不要求将名字划分为关系名、函数名或个体名等不同的类，也不对名字施加分种类（sortal）限制。特定的公共逻辑方言可以在名字的子类之间作出这些或其他区分，并对各类型名字或词项在表达式中的出现施加额外限制——例如，要求绑定以特殊的变量前缀书写（如 KIF 中那样）或以特定风格书写（如 Prolog 中那样）；或要求运算符处于一个特定的关系名范畴（如传统一阶语法中那样）。
方言可以对某些类别的名字施加特定的语义条件，并应用语法约束来限制此类名字在表达式中的出现位置。例如，核心语法将数视为具有固定指称，并禁止将其用作标识符。方言可以要求某些名字为非论域名字。这一要求可以通过例如对词汇表进行划分、或要求出现在某些语法位置上的名字不指称任何对象来施加。具有非论域名字的方言称为分离式（segregated）方言。

98　本体定义元模型（ODM），v1.1

===== [原文第 113 页] =====

12.2.7 Phrase
描述
短语是文本的语法单位。一个短语或者是注释、或者是模块、或者是句子、或者是导入、或者是附带注释的短语。
属性
无。
关联
- text: Text [0..*]，位于关联 PhraseForText 中——该短语出现于其中的一个或多个文本。
约束
[1] Module、Importation、Sentence 与 Comment 是 Phrase 的特化，并构成一个不相交划分，如下所示：

```
context Phrase inv XOR:
(self.oclIsKindOf(Module) xor self.oclIsKindOf(Importation) xor
self.oclIsKindOf(Sentence) xor self.oclIsKindOf(Comment))
```

语义
无附加语义。
12.2.8 Sentence
描述
CL 提供了表达多种句子的手段，包括原子句以及由原子句或词项经由一组逻辑构造子构建而成的复合句。一个句子或者是量化句、或者是布尔句、或者是原子（atom）、或者是附带注释的句子、或者是不规则句。如上文所述并如图 12.1 所示，CL 句子可以被归类（或使用）为短语。
CL 用于表达句子的约定不同于说明性 DL 元模型所采取的方式。在 DL 的情形中，构造子是被唯一定义的；而在 CL 中，构造子是句子的一个组成部分，以句中所用的构造种类命名。
属性
无。
关联
- biconditional: Biconditional [0..1]，位于关联 LvalueForBiconditional 中——将一个句子关联为某个双条件（biconditional）关系的"左值"（或左侧）。
- biconditional: Biconditional [0..1]，位于关联 RvalueForBiconditional 中——将一个句子关联为某个双条件关系的"右值"（或右侧）。
- comment: CommentedSentence [0..1]，位于关联 CommentForSentence 中——为任何给定的 CL 句子提供加注手段。

本体定义元模型（ODM），v1.1　99

===== [原文第 114 页] =====

- conjunction: Conjunction [0..1]，位于关联 Conjunction 中——将一个句子与其在合取式中的各合取支相关联。
- disjunction: Disjunction [0..1]，位于关联 Disjunction 中——将一个句子与其在析取式中的各析取支相关联。
- implication: Implication [0..1]，位于关联 AntecedentForImplication 中——将一个句子关联为某个蕴涵式的前件。
- implication: Implication [0..1]，位于关联 ConsequentForImplication 中——将一个句子关联为某个蕴涵式的后件。
- negation: Negation [0..1]，位于关联 NegatedSentence 中——将一个句子与一个否定式相关联。
- quantification: QuantifiedSentence [0..1]，位于关联 QuantificationForSentence 中——将一个句子（主体）与量词及可选的绑定相关联。
- Specialize Class Phrase
约束
Sentence 的各子类所构成的划分是不相交的：

```
context Sentence inv DisjointPartition:
(self.oclIsKindOf(Conjunction) xor self.oclIsKindOf(Disjunction) xor
self.oclIsKindOf(Negation) xor self.oclIsKindOf(Implication) xor
self.oclIsKindOf(Biconditional) xor self.oclIsKindOf(UniversalQuantification) xor
self.oclIsKindOf(ExistentialQuantification) xor self.oclIsKindOf(Atom) xor
self.oclIsKindOf(CommentedSentence))
```

语义
无附加语义。
12.2.9 Text
描述
文本是短语的一个汇集（集合、序列或袋集，可由 CL 方言指定），可以可选地由一个名字标识。模块是一段命名的文本，带有一个可选的排除集，其中包含被认为处于该模块论域之外的名字。
属性
无。
关联
- commentForText: Comment [0..*]，位于关联 CommentedText 中——与该文本相关联的可选注释。
- identifierForText: Identifier [0..1]，位于关联 NameForText 中——在命名的文本中将文本与标识符相链接。
- phrase: Phrase [0..*]，位于关联 PhraseForText 中——构成该文本的短语或句子。
- moduleForBody: Module [0..*]，位于关联 ModuleBody 中——拥有该文本的模块。
约束
无。

100　本体定义元模型（ODM），v1.1

===== [原文第 115 页] =====

语义
公共逻辑的语义是通过 CL 文本与称为解释的结构之间的满足关系来定义的。所有方言都必须将这些语义条件应用于所有公共逻辑表达式，即应用于抽象语法中给出的任何形式。此外，它们还可以将更多语义条件应用于公共逻辑表达式的子类或其他表达式。
词汇表是名字与序列标记的集合。一个公共逻辑文本的词汇表是该文本中出现的名字与序列标记的集合。在分离式方言中，词汇表被划分为指称名与非论域名字。
词汇表 V 的一个解释 I 是一个集合 U（即全域），带有一个特定的非空子集 D（即论域，或简称域），以及四个映射：rel_I 从 U 到 D_I* 的子集；fun_I 从 U 到函数词项 D_I*→D_I（我们也将把它视为集合 D_I* × D_I）；int_I 从 V 中的名字到 U；seq_I 从 V 中的序列标记到 D_I*。若该方言是分离式的，则 int_I(x) 属于 D_I 当且仅当 x 是指称名。若该方言承认不规则句，则它们被当作命题的名字，且 int_I 还包括一个从文本的不规则句到真值 {true, false} 的映射。
直观地说，D_I 是论域，包含该解释所"关于"的所有个体事物，量词也在其上取值。U 是一个可能更大的事物集合，其中还可能包含不属于论域的实体。所有名字都以相同的方式被解释，无论它们是否被理解为指称论域中的某物；正因如此，只有单一的解释映射应用于所有名字，而不问其语法角色。特别地，即使 x 不在 D_I 中，rel_I(x) 仍在 D_I* 中。当只考虑分离式方言时，域之外的全域部分可被视为仅包含名字而可忽略；当只考虑非分离式方言时，全域与域之间的区分是不必要的。作此区分是为了对所有方言给出统一的处理。不规则句被当作任意的命题变元来对待。
关于文本解释语义的讨论见第 4 页"[ISO 24707]"，包括量词作用域的区分、支持模块间结构化关系的特性、封闭世界与唯一命名问题等。
12.3 词项图
图 12.2 所示的词项图进一步展示了公共逻辑的核心语法元素，包括名字、带注释的词项以及词项序列（FunctionalTerm）。

```
CommentedTerm Name FunctionalTerm ArgumentSequenceForFunctionalTerm Argument
comment : String 00....** 00....**
00....11 00....** +functionalTerm +argument
+commentedTerm +functionalTerm {ordered}
CommentForTerm OperatorForFunctionalTerm
+term +operator
11 11
Term SequenceMarker
```

图 12.2 - CL 中的有效词项

本体定义元模型（ODM），v1.1　101

===== [原文第 116 页] =====

12.3.1 Argument
描述
实参序列是绑定的一个有限有序序列，这些绑定是词项或序列标记。序列可以为空，也可以仅由单个序列标记构成。
属性
无。
关联
- atomicSentence: AtomicSentence [0..*]，位于关联 ArgumentSequenceForAtomicSentence 中——将一个实参序列链接到原子句。
- functionalTerm: FunctionalTerm [0..*]，位于关联 ArgumentSequenceForFunctionalTerm 中——将一个实参序列链接到函数词项。
约束
[1] 实参序列中的词项是有序的。
语义
实参序列表示实参词项的一个序列。序列标记代表一个词项序列，该序列被视为在标记所在处插入序列之中。
12.3.2 CommentedTerm
描述
词项可以附带注释。
属性
- comment: String [1]——支持对单个词项（或名字）加注。
关联
- term: Term [1]，位于关联 CommentForTerm 中——将该注释链接到词项。
- Specialize Class Term
约束
无。
语义
无。

102　本体定义元模型（ODM），v1.1

===== [原文第 117 页] =====

12.3.3 FunctionalTerm
描述
FunctionalTerm（函数词项）由一个称为运算符的词项和一个称为实参序列的词项序列构成，后者包含称为实参的词项。
属性
无。
关联
- argument: Argument [0..*]，位于关联 ArgumentSequenceForFunctionalTerm 中——将零个或多个附加词项（即实参）链接到函数词项。
- operator: Term [1]，位于关联 OperatorForTerm 中——将运算符链接到函数词项。
- Specialize Class Term
约束
[1] 函数词项的实参序列是有序的。
语义
CL 中函数词项语义的更多讨论见 [ISO 24707]。
12.3.4 SequenceMarker
描述
实参序列是绑定的一个有限有序序列，这些绑定是词项或序列标记。序列可以为空，也可以仅由单个序列标记构成。原子句由一个表示关系的词项应用于其他词项的有限序列构成。这样的实参序列可以为空，但必须在语法中显式出现，因为将关系词项应用于空序列与关系词项单独出现并不具有相同的含义。
属性
无。
关联
- binding: Binding [1]，位于关联 BoundSequenceMarker 中——在量化句中将序列标记与相应的绑定相关联。
- Specialize Class Argument
约束
[1] 名字与序列标记是不相交的语法范畴，且各自与所有其他语法范畴不相交。

本体定义元模型（ODM），v1.1　103

===== [原文第 118 页] =====

语义
序列标记使公共逻辑的表达力超出一阶逻辑。序列标记代表任意的实参序列。序列标记可以被全称量化，包含此类量词的句子与如下的无穷合取具有相同的语义效力：将序列标记替换为有限的名字序列（全部全称量化）所得到的全部表达式的合取。
不提供序列标记但在其他方面完全一致的方言是紧凑方言；若它提供抽象语法中所有其他构造，则可称为完全一致的紧凑方言。
关于 CL 中序列标记的语义与使用的更多讨论见 [ISO 24707] 公共逻辑规范。
12.3.5 Term
描述
词项或者是名字、或者是函数词项、或者是附带注释的词项。
属性
无。
关联
- atomicSentence: AtomicSentence [0..*]，位于关联 PredicateForAtomicSentence 中——将谓词（词项）链接到它所参与的关系。
- commentedTerm: CommentedTerm [0..1]，位于关联 CommentForTerm 中——为任何 CL 词项提供加注手段。
- function: FunctionalTerm [0..*]，位于关联 OperatorForFunction 中——将运算符链接到它作为其一部分的 FunctionalTerm。
- equation: Equation [0..*]，位于关联 LvalueForIdentity 中——将表示"左值"的词项链接到等式。
- equation: Equation [0..*]，位于关联 RvalueForIdentity 中——将表示"右值"的词项链接到等式。
约束
Name / CommentedTerm / FunctionalTerm 的划分是不相交的。

```
context Term inv DisjointPartion:
(self.oclIsKindOf(Name) xor self.oclIsKindOf(CommentedTerm) xor
self.oclIsKindOf(FunctionalTerm))
```

语义
CL 中词项语义的更多讨论见 [ISO 24707]。
12.4 原子图
如图 12.3 所示，原子句在结构上与词项类似。等式被视为原子句。将等式单列为一个特殊类别，是因为其特殊的语义角色以及许多应用对它的特殊处理。

104　本体定义元模型（ODM），v1.1

===== [原文第 119 页] =====

```
Argument Term
00....** 11 11 11
+argument +predicate +lvalue +rvalue
{ordered} PredicateForAtomicSentence LvalueForEquation RvalueForEquation
+atomicSentence +equation +equation
00....** 00....** 00....**
SequenceMarker ArgumentSequenceForAtomicSentence AtomicSentence Equation
00....**
+atomicSentence
Atom
```

图 12.3 - 原子句
12.4.1 Atom
描述
原子（atom）或者是一个包含两个作为词项的实参的等式，或者由一个称为谓词的词项和一个称为实参序列的词项序列构成，后者包含称为该原子之实参的词项。
属性
无。
关联
- Specialize Class Sentence
约束
[1] AtomicSentence 与 Equation 的划分是不相交的。

```
context Atom inv DisjointPartition:
(self.oclIsKindOf(AtomicSentence) xor self.oclIsKindOf(Equation))
```

语义
原子（或原子句）断言各实参之间存在某一关系。其一般语法形式是一个关系词项应用于一个实参序列。
12.4.2 AtomicSentence
描述
原子句由应用于一个实参序列的关系词项（谓词）构成。
属性
无。

本体定义元模型（ODM），v1.1　105

===== [原文第 120 页] =====

关联
- argument: Argument [0..*]，位于关联 ArgumentSequenceForAtomicSentence 中——将实参序列链接到实参所参与的关系。
- predicate: Term [1]，位于关联 PredicateForAtomicSentence 中——将谓词链接到它所参与的关系（原子句）。
- Specialize Class Atom
约束
无。
语义
CL 中关系语义的更多讨论见 [ISO 24707]。
12.4.3 Equation
描述
等式断言其实参相等，且恰好由两个词项构成。
属性
无。
关联
- lvalue: Term [1]，位于关联 LvalueForIdentity 中——将一个词项关联为该等式（同一性关系）的"左值"。
- rvalue: Term [1]，位于关联 RvalueForIdentity 中——将一个词项关联为该等式（同一性关系）的"右值"。
- Specialize Class Atom
约束
无。
语义
将等式单列为一个特殊类别，是因为其特殊的语义角色以及许多应用对它的特殊处理。CL 中等式语义的更多讨论见 [ISO 24707]。
12.5 句子图
如图 12.4 所示，一个句子或者是原子、或者是布尔句或量化句、或者是不规则句、或者是附带注释的句子、或者是不规则句。本规范目前不承认任何不规则句形式。将其纳入抽象语法是为了容纳公共逻辑未来的扩展，例如 SBVR 的模态。

106　本体定义元模型（ODM），v1.1

===== [原文第 121 页] =====

```
Sentence
11
+sentence
CommentForSentence
+comment
00....11
Atom BooleanSentence CommentedSentence IrregularSentence QuantifiedSentence
comment : String
Conjunction Disjunction Negation Implication Biconditional ExistentialQuantification UniversalQuantification
```

图 12.4 - 句子
12.5.1 Biconditional
描述
双条件（或等价式）由 (iff s1 s2) 构成，断言：若 I(s1) = I(s2) 则为真，否则为假。
属性
无。
关联
- lvalue: Sentence [1]，位于关联 LvalueForBiconditional 中——将恰好一个句子关联为该表达式的"左值"。
- rvalue: Sentence [1]，位于关联 RvalueForBiconditional 中——将恰好一个句子关联为该表达式的"右值"。
- Specialize Class BooleanSentence
约束
无。
语义
它断言两个句子具有相同的真值。CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　107
===== [原文第 122 页] =====

12.5.2 BooleanSentence
描述
BooleanSentence 是表示布尔句的抽象类。布尔句有一个类型，称为联结词（connective），以及若干句子，称为该布尔句的组件。组件的数量取决于具体类型。每个公共逻辑方言都应区分合取、析取、否定、蕴涵与双条件类型，其组件数分别为任意个、任意个、一个、两个和两个。
属性
无。
关联
- Specialize Class Sentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.3 CommentedSentence
描述
该特性支持为句子加注。
属性
- comment: String [1]——表示关于该句子的注释。
关联
- sentence: Sentence [1]，位于关联 CommentForSentence 中——将恰好一个句子关联为该表达式的实参。
- Specialize Class Sentence
约束
无。
语义
无附加句子。
12.5.4 Conjunction
描述
合取式由一组合取支构成，形如 (and s1 ... sn)，断言：

108　本体定义元模型（ODM），v1.1

===== [原文第 123 页] =====

若存在 i ∈ 1…n 使 I(si) = false，则为假，否则为真。
本质上，合取式意味着其所有组件均为真。请注意，true 被定义为合取式的空情形——CL 中没有对 true 和 false 的显式定义。这些定义是形式逻辑与知识表示工作中的惯例。
属性
无。
关联
- conjunct: Sentence [0..*]，位于关联 Conjunction 中——将零个或多个句子关联为该表达式的合取支。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.5 Disjunction
描述
析取式由一组析取支构成，形如 (or s1 ... sn)，断言：若存在 i ∈ 1…n 使 I(si) = true，则为真，否则为假。
本质上，析取式意味着至少有一个组件为真。请注意，false 被定义为析取式的空情形。
属性
无。
关联
- disjunct: Sentence [0..*]，位于关联 Disjunction 中——将零个或多个句子关联为该表达式的析取支。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　109

===== [原文第 124 页] =====

12.5.6 ExistentialQuantification
描述
存在量化句形如 (exists (var) body)，断言论域中存在某些满足主体所描述的事物。存在量化句意味着：对其绑定的某一重新解释而言，其主体为真。绑定可以是名字或序列标记，二者分别在论域中被重新解释为指称事物或事物的序列。
属性
无。
关联
- Specialize Class QuantifiedSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.7 Implication
描述
蕴涵式形如 (implies s1 s2)，断言：若 I(s1) = true 且 I(s2) = false，则为假，否则为真。
本质上，这意味着前件蕴涵后件。
属性
无。
关联
- antecedent: Sentence [1]，位于关联 AntecedentForImplication 中——将恰好一个句子关联为该表达式的前件。
- consequent: Sentence [1]，位于关联 ConsequentForImplication 中——将恰好一个句子关联为该表达式的后件。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

110　本体定义元模型（ODM），v1.1

===== [原文第 125 页] =====

12.5.8 IrregularSentence
描述
在元模型中为不规则句提供占位，潜在用于《业务词汇与规则语义》（Semantics for Business Vocabularies and Rules，SBVR）规范的模态句需求。
属性
无。
关联
- Specialize Class Sentence
约束
无。
语义
无。
12.5.9 Negation
描述
否定式形如 (not s)，断言：若 I(s) = false，则为真，否则为假。本质上，否定式意味着其内部句子为假。
属性
无。
关联
- sentence: Sentence [1]，位于关联 NegatedSentence 中——将恰好一个句子关联为该表达式的实参。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　111

===== [原文第 126 页] =====

12.5.10 QuantifiedSentence
描述
QuantifiedSentence 是表示量化句的抽象类。量化句有一个类型，称为量词；有一个由名字或序列标记构成的有限序列，称为绑定；还有一个句子，称为该量化句的主体。每个公共逻辑方言都应区分全称与存在这两种量化句类型。
量词可以绑定任意数量的变量；绑定可以被限定于某一命名的范畴。
属性
无。
关联
- body: Sentence [1]，位于关联 QuantificationForSentence 中——将恰好一个句子（主体）与该表达式相关联。
- binding: Binding [0..*]，位于关联 BindingSequenceForQuantifiedSentence 中——将零个或多个有序绑定与该表达式相关联。
- Specialize Class Sentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.11 UniversalQuantification
描述
全称量化句形如 (forall (var) body)，断言论域中存在的一切事物都满足主体所描述。全称量化句意味着：对其绑定的任何解释，其主体均为真。它由一个绑定序列和一个作为主体的句子构成。
属性
无。
关联
- Specialize Class QuantifiedSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

112　本体定义元模型（ODM），v1.1

===== [原文第 127 页] =====

12.6 布尔句图
如图 12.5 所示，布尔句有一个类型，称为联结词，以及若干句子，称为该布尔句的组件。组件的数量取决于具体类型。每个公共逻辑方言都必须区分合取、析取、否定、蕴涵与双条件类型，其组件数分别为任意个、任意个、一个、两个和两个。

```
BooleanSentence
Conjunction Disjunction Negation Implication Biconditional
00....11 00....11 00....11 00....11 00....11 00....11 00....11
+conjunction +disjunction +negation +implication +implication +biconditional +biconditional
AntecedentForImplication LvalueForBiconditional
Conjunction Disjunction NegatedSentence ConsequentForImplication RvalueForBiconditional
+conjunct +disjunct +sentence +antecedent +consequent +lvalue +rvalue
00....** 00....** 11 11 11 11 11
Sentence
```

元模型中没有显式的"true"与"false"元素。它们分别是 Conjunction（true）与 Disjunction（false）的空情形。这就是为什么允许由零个句子构成的 Disjunction 或 Conjunction。
图 12.5 - 布尔句
12.7 量化句图
如图 12.6 所示，量化句有一个类型，称为量词；有一个名字集合，称为绑定；还有一个句子，称为该量化句的主体。每个公共逻辑方言都必须区分全称与存在这两种量化句类型。

本体定义元模型（ODM），v1.1　113

===== [原文第 128 页] =====

```
Sentence
11
+body
QuantificationForSentence
+quantification {ordered}
00....11 +quantifiedSentence +binding
QuantifiedSentence 00....11 00....** Binding
BindingSequenceForQuantifiedSentence
11 11
+binding +binding
BoundName BoundSequenceMarker
UniversalQuantification ExistentialQuantification
+boundName +boundSequenceMarker
00....11 00....11
Name SequenceMarker
```

图 12.6 - 量化句
12.7.1 Binding
描述
量化句具有：(i) 一个类型，称为量词；(ii) 一个由名字与序列标记构成的有限、不重复的序列，称为绑定序列，其每个元素称为该量化句的一个绑定；(iii) 一个句子，称为该量化句的主体。出现在绑定序列中的名字或序列标记称为在主体中被绑定。任何未在主体中被绑定的名字或序列标记称为在主体中是自由的。
属性
无。
关联
- quantifiedSentence: QuantifiedSentence [0..1]，位于关联 BindingSequenceForQuantifiedSentence 中——将一个可选的句子与一个绑定相关联。
- boundName: Name [0..1]，位于关联 BoundName 中——将一个可选的名字与某一特定绑定相关联。
- boundSequenceMarker: SequenceMarker [0..1]，位于关联 BoundSequenceMarker 中——将一个可选的序列标记与某一特定绑定相关联。
约束
[1] Name 与 SequenceMarker 构成 Binding 的一个完全覆盖。

```
context Binding inv DisjointPartition:
(self.oclIsTypeOf(Name) xor self.oclIsTypeOf(SequenceMarker))
```

114　本体定义元模型（ODM），v1.1

===== [原文第 129 页] =====

语义
无附加语义。
12.8 CL 元模型元素及其解释汇总
表 12.1 汇总了元模型中的元素（并非穷尽），给出其对应的核心抽象语法元素及解释，取自 [ISO 24707] 公共逻辑规范 6.5 节给出的汇总。
表 12.1 - CL 元模型汇总及解释（若 E 是"核心语法"列形式的表达式，则 I(E) = "解释"列的值）

| **CL 元模型元素** | **CL 核心语法** | **解释** |
|---|---|---|
| Name | name N | int_I(N) |
| SequenceMarker | sequence marker s | seq_I(s) |
| Argument | 词项序列 t1...tn：[t1]...[tn] | <I(t1)...I(tn)> |
| Argument | 带序列标记 s 的词项序列 t1...tn：[t1]...[tn][s] | <I(t1)...I(tn)>;I(s) |
| FunctionalTerm | 带运算符 o 与词项序列 s 的词项：([o][s]) | fun_I(I(o))(I(s))，即使得 <(I(s),x)> 属于 (I(o)) 的那个 x |
| Equation | 由词项 t1、t2 构成的等式原子 | 若 I[t1] = I[t2] 则为 true，否则为 false |
| Atom, AtomicSentence | 带谓词 p 与词项序列 s 的原子句 | 若 I(s) ∈ rel_I(I(p)) 则为 true，否则为 false |
| BooleanSentence, Negation | 否定类型、组件为 c 的布尔句 | 若 I(c) = false 则为 true，否则为 false |
| BooleanSentence, Conjunction | 合取类型、组件为 c1...cn 的布尔句 | 若 I(c1) = ... = I(cn) = true 则为 true，否则为 false |
| BooleanSentence, Disjunction | 析取类型、组件为 c1...cn 的布尔句 | 若 I(c1) = ... = I(cn) = false 则为 false，否则为 true |
| BooleanSentence, Implication | 蕴涵类型、组件为 c1、c2 的布尔句 | 若 I(c1) = true 且 I(c2) = false 则为 false，否则为 true |
| BooleanSentence, Biconditional | 双条件类型、组件为 c1、c2 的布尔句 | 若 I(c1) = I(c2) 则为 true，否则为 false |
| QuantifiedSentence, UniversalQuantification | 全称类型、绑定为 N、主体为 B 的量化句 | 若对 I 的每一个 N 变体 J 都有 J(B) 为 true 则为 true，否则为 false |

本体定义元模型（ODM），v1.1　115

===== [原文第 130 页] =====

表 12.1 - CL 元模型汇总及解释（续）

| **CL 元模型元素** | **CL 核心语法** | **解释** |
|---|---|---|
| QuantifiedSentence, ExistentialQuantification | 存在类型、绑定为 N、主体为 B 的量化句 | 若对 I 的某个 N 变体 J 有 J(B) 为 true 则为 true，否则为 false |
| Sentence, IrregularSentence | 不规则句 [S] | int_I(S) |
| Phrase, Sentence | 作为句子的短语：[S] | I(S) |
| Phrase, Importation | 含名字 N 的导入短语 | 若 I(text(I(N))) = true 则为 true，否则为 false |
| Module, ExclusionSet, Text | 名字为 N、排除集为 L、正文文本为 B 的模块 | 若 [I<L](B) = true 且 rel_I(I(N)) = UD_[I<L]* 则为 true，否则为 false |
| Text | 含短语 S1...Sn 的文本 | 若 I(S1) = … = I(Sn) = true 则为 true，否则为 false |
| Text | 名字为 N 的文本 T | UR_I 包含一个具名文本值 t，且 text(t) = T、name(t) = N |

116　本体定义元模型（ODM），v1.1

===== [原文第 131 页] =====

13 主题图元模型
13.1 总则
主题图（Topic Maps）元模型的定义主要依据 ISO 13250-2 数据模型 [TMDM]，其次在较小程度上依据 ISO 13250-3 XML 语法。TMDM 提供了主题图抽象语法最权威的定义。以下讨论假定读者对主题图有基本了解。
TMDM 包含展示其数据结构及结构间关系的 UML 图。然而，规范性的规约是文本形式的，UML 图仅具说明性。ODM 纳入了一个面向主题图的 MOF 2 元模型，以提供这样一个规范性元模型；同时，使用需求分析得出的目标之一就是实现 UML、RDF、OWL CL 与主题图之间的互操作性，而后者又要求 TM 元模型支持映射、XMI、Java API 生成以及与其他符合 MOF 的工具的互操作。
ODM 的主题图元模型与 [TMDM] 中所规定的类似，采用了命名的元关联、符合 UML/MOF 的命名约定，并添加了少量抽象类。
13.2 主题图构造
TM 元模型的部分主要元素如图 13.1 所示。主题图由一组主题（Topic）和一组定义这些主题之间多方关系的关联（Association）构成。

```
TopicMapConstruct
itemIdentifier : String[0..*]
Topic
ReifiableConstruct Reification TopicMapTopic
subjectLocator : String[0..1]
00....11 00....11 subjectItentifier : String[0..*] 00....**
+reifier +reified +topic
+parent
11
AssociationRole Occurrence TopicName Variant Association TopicMap
TopicMapAssociation
value : String value : String value : String
datatype : String datatype : String 00 + .. a ..** ssociation 11
+parent
```

图 13.1 - 主题图元模型中的主要元素
每个主题关于（about）一个单一的主体（Subject）。TM 中的主体可以是任何物理或概念性事物。机器可寻址的主体会有一个定位符（例如 URL），而非机器可寻址的主体则有一个标识符（例如关于该主体的某个页面的 URL 或一个 URN）。主题大致等价于 RDF 资源（Resource），描述论域世界中的元素。请注意，这种相似性不包含 RDF 字面量——在 TM 中，字面量通常不被视为主题。

本体定义元模型（ODM），v1.1　117
===== [原文第 132 页] =====

13.2.1 TopicMapConstruct
描述
TopicMapConstruct 是任何主题图都包含的各类元素的抽象汇集。所有一等元素都是 TopicMapConstruct 的子类型，并可以可选地拥有一个来源定位符（Source Locator）。
属性
- itemIdentifier [0..*]: String——每个实例都起标识作用。
关联
无。
约束
[1] 两个不同的 TopicMapConstruct 拥有相等的来源定位符是一种错误，用以下 OCL 表达：

```
context TopicMapConstruct inv:
TopicMapConstruct.allInstances()->
forAll(v_tmc1, v_tmc2 | v_tmc1.itemIdentifier->
forAll(v_sl1 | not(v_tmc2.itemIdentifier-> includes(v_sl1)))
)
```

语义
赋予 TopicMapConstruct 的 itemIdentifier 允许对它的引用。ItemIdentifier 可以基于来源语法或其他由实现定义的方法自由地赋予 TopicMapConstruct。
13.2.2 ReifiableConstruct
描述
ReifiableConstruct 定义了一个抽象类，将各类可通过与一个主题相关联而被具体化（reify）的主题图构造归拢在一起。除 Topic 之外的所有构造都可以被具体化。
属性
无。
关联
- reified [0..1]: Topic，位于关联 Reification 中——将该可具体化构造与它所具体化的主题相关联。
- Specialize class TopicMapConstruct
约束
无。
语义
具体化是这样一种行为：使一个主题表示同一主题图中另一个主题图构造的主体。例如，创建一个表示某 Association 所表示关系的主题，就是具体化。

118　本体定义元模型（ODM），v1.1

===== [原文第 133 页] =====

13.2.3 TopicMap
描述
主题图表示对一组主体的一个特定视图。它是 MapItem 的一个汇集。
相似术语
RDF 图、本体。
属性
无。
关联
- topic [0..*]: Topic，位于关联 TopicMapTopic 中——该主题图所包含的主题的集合。
- association [0..*]: Association，位于关联 TopicMapAssociation 中——该主题图所包含的关联的集合。
- Specialize class ReifiableConstruct
约束
无。
语义
TopicMap 本身不表示任何事物，特别是不与任何主体相关联。除了作为主题与关联及其所表示主体信息的容器之外，它没有别的意义。
13.2.4 Topic
描述
Topic 是主题图中基础的 MapItem。Topic 的类图如图 13.2 所示。每个主题表示论域中的一个主体。

本体定义元模型（ODM），v1.1　119

===== [原文第 134 页] =====

```
Variant
00....**
+variant
TopicNameVariantName
Topic +parent
11
TopicTopicName TopicName
11 00....**
+parent +topicName
TopicOccurrence Occurrence
11 00....**
+parent +occurrence
AssociationRole
TopicRole
11 00....**
+player +role 11....**
+role
RoleForAssociation
+parent
11
Association
```

图 13.2 - Topic 类
相似术语
节点、资源、实体。
属性
- subjectLocator [0..1]: String——一个可选的资源引用，定位一个机器可寻址的主体。
- subjectIdentifier [0..*]: String——由零个或多个资源引用构成的集合，这些引用标识非机器可寻址主体的一个机器可寻址指示符。
关联
- occurrence [0..*]: Occurrence，位于关联 TopicOccurrence 中——该主题的零个或多个出现项的集合。
- parent [1]: TopicMap，位于关联 TopicMapTopic 中——该主题所属的那个必需的 TopicMap。
- reifier [0..1]: TopicMapConstruct，位于关联 Reification 中——一个 TopicMapConstruct 可以可选地被具体化，成为某个 Topic 的主体。若一个 TopicMapConstruct 是另一个主题的 subjectIdentifier，则它已被具体化。
- role [0..*]: AssociationRole，位于关联 TopicRole 中——该主题在各 Association 中所扮演角色的那些 AssociationRole 的汇集。
- scopedConstruct [0..*]: ScopeAble，位于关联 ScopeTopic 中——以该主题为范围的零个或多个 ScopeAble 实例的集合。

120　本体定义元模型（ODM），v1.1

===== [原文第 135 页] =====

- scopedVariant [0..*]: Variant，位于关联 VscopeTopic 中——以该主题为范围的零个或多个 Variant 实例的集合。
- topicName [0..*]: TopicName，位于关联 TopicTopicName 中——该主题的零个或多个主题名的集合。
- typedConstruct [0..*]: TypeAble，位于关联 TypeTopic 中——以该主题为类型的零个或多个 TypeAble 实例的集合。
- Specialize class TopicMapConstruct
约束
[1] 所有主题都必须拥有至少一个既非空集也非 null 的主体标识符或主体定位符的值，用以下 OCL 表达。

```
context Topic inv:
self.subjectIdentifier->notEmpty() or
self.subjectLocator->notEmpty()
```

语义
Topic 的每个实例恰好与一个主体相关联。主体指示符、主体标识符或主体定位符标识该主体。主题图数据模型对这些术语的部分定义如下：
- 主体指示符（subject indicator）是一种信息资源，主题图引用它以力图向人明确无误地标识某个主题的主体。
- 主体标识符（subject identifier）是引用主体指示符的定位符。
- 主体定位符（subject locator）是引用作为主题主体的那个信息资源的定位符。
主题图只包含主体标识符与主体定位符，二者都引用主体指示符。
Topic 是一个非常灵活的概念。一个主题可以是一个类型，其实例是其他主题、关联、关联角色、出现项或主题名。但一个主题也可以处于任何类型系统之外，而一个作为实例的类型本身又可以是类型。
13.2.5 Association
描述
Association 是一个或多个主题之间的多方关系。Association 必须拥有类型，并可为指定的范围而定义。
相似术语
关系、属性。
属性
无。
关联
- parent[1]: TopicMap，位于关联 TopicMapAssociation 中——该 Association 所属的那个必需的 TopicMap。

本体定义元模型（ODM），v1.1　121

===== [原文第 136 页] =====

- role[1..*]: AssociationRole，位于关联 RoleForAssociation 中——一个 Association 实例必须链接到至少一个 AssociationRole 实例。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
由 Association 定义的关系是所含各主题的主体之间的关系，而非主题本身之间的关系。
关联是个体层面的概念。尽管关联必须拥有类型，但没有约束阻止同一类型的不同实例拥有不同的关联角色，也没有约束阻止不同实例的关联角色链接到不同类型的主题或根本没有类型的主题。
13.3 范围与类型
这些"Able"抽象类旨在作为一种简洁机制，使 TM 元模型中一组特定的元类具备可类型化与可划定范围的能力；这些元类如图 13.3 所示。
13.3.1 ScopeAble
描述
ScopeAble 定义了一个提供 TM 范围机制的抽象类。ScopeAble 的子类可以拥有一个已定义的适用范围。
相似术语
情境（context）、溯源（provenance）、限定（qualification）。
属性
无。
关联
- scope[0..*]: Topic，位于关联 ScopeTopic 中——定义范围的各主题。
约束
无。
语义
若 scope 关联为空，则 ScopeAble 条目具有默认范围。

122　本体定义元模型（ODM），v1.1

===== [原文第 137 页] =====

13.3.2 TypeAble
描述
TypeAble 定义了一个提供类型机制的抽象类。TypeAble 的子类必须定义类型。TM 中的元素是单类型的。一个被类型化的构造是其类型的一个实例。类型描述被表示构造的性质。
相似术语
类型（type）、isA、kindOf。
属性
无。
关联
- type [1..1]: Topic，位于关联 TypeTopic 中——所要求的主题，至多定义单一类型。
约束
无。
语义
类型化不是传递的。另见 13.4 节关于已发布主体的讨论。
13.3.3 AssociationRole
描述
Association 由一组角色构成，这些角色由主题扮演。AssociationRole 捕获这一关系。Association 中的一个主题在该 Association 中扮演特定的部分或角色，这在关联角色中规定。Association 与 Association Role 构造类似于 UML 关联或 RDF 属性。
相似术语
角色、UML 关联端（Association End）、UML 属性。
属性
无。
关联
- parent[1]: Association，位于关联 RoleForAssociation 中——该 AssociationRole 所属的那个必需的 Association。
- player[1]: Topic，位于关联 TopicRole 中——在父 Association 中扮演该角色的那个必需的 Topic。
- Specialize class ReifiableConstruct
- Specialize class TypeAble

本体定义元模型（ODM），v1.1　123

===== [原文第 138 页] =====

约束
无。
语义
AssociationRole 表示主体在关联中的参与。关联角色有一个扮演该角色的主题和一个类型，后者定义扮演者在关联中参与的性质。角色与关联表示的是参与主题的主体之间的关系，而非主题本身之间的关系。
AssociationRole 是个体层面的概念。AssociationRole 的一个实例将 Topic 的一个实例与 Association 的一个实例链接起来。
13.3.4 Occurrence
描述
Occurrence（出现项）与属性非常相似。
相似术语
属性、槽（slot）。
属性
- value[1]: String——若数据类型为 IRI，则为该出现项使主体与之相连的那个信息资源的一个定位符；否则该字符串本身就是信息资源。
- datatype[1]: String——标识该出现项值之数据类型的定位符。
关联
- parent[1]: Topic，位于关联 TopicOccurrence 中——拥有该 Occurrence 的那个必需的 Topic。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
从"Occurrence"这个名字可能会误以为该构造仅指主题的实例。事实并非如此。Occurrence 可以是关于主题的任何描述性信息（包括实例），并且可以表示主题的任何特征，包括主体的"出现"或实例。Occurrence 在语义上类似于 UML 属性。

124　本体定义元模型（ODM），v1.1

===== [原文第 139 页] =====

```
.
Variant
00....**
+scopedVariant
VscopeTopic
+scope
11....**
TypeAble TypeTopic Topic ScopeTopic ScopeAble
00....** 11 00....** 00....**
+typedConstruct +type +scope +scopedConstruct
AssociationRole Occurrence Association TopicName
```

图 13.3 - 类型与范围
13.3.5 TopicName
描述
TopicName 旨在为主题提供人类可读的文本名称。
相似术语
标签、注释、（简短）描述。
属性
- value: String [1]——该主题的基名（Base Name）；该字符串为 Unicode。
关联
- variant [0..*]: VariantName，位于关联 TopicNameVariantName 中——该 TopicName 的零个或多个变体。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
"名称"一词不应被误解为蕴含唯一性。主题名及其变体都不起标识作用；它们仅用作人类可读的标签。

本体定义元模型（ODM），v1.1　125

===== [原文第 140 页] =====

13.3.6 Variant
描述
Variant 允许为一个主题指定备选名称。这些名称可以是任何格式，包括文本、文档、图像或图标。Variant 必须拥有范围。
相似术语
标签、注释、（简短）描述、图标。
属性
- value[1]: String——若数据类型为 IRI，则为该出现项使主体与之相连的那个信息资源的一个定位符；否则该字符串本身就是信息资源。
- datatype[1]: String——标识该出现项值之数据类型的定位符。
关联
- scope[1..*]: Topic，位于关联 VscopeTopic 中——定义范围的一个或多个主题。
- Specialize class ReifiableConstruct
约束
[1] Variant 被限定为 TopicName 的一个组成部分。它不能作为独立构造存在，这受 TopicNameVariantName 关联多重性的约束。
语义
与 TopicName 一样，变体不起标识作用。
13.4 已发布主体
一组核心的 Topic 实例，称为已发布主体（Published Subject），已作为 TM 标准的一部分被定义。这些主题表示 TM 元模型的特殊实例，TM 元模型的任何实现都应将这些条目作为特殊的、保留的主题处理，其含义如《主题图数据模型》[TMDM] 第 7 章所定义。
概括而言，它们表示五个关键方面：
1. 类型与实例——类型及其实例通过三个主体相关联：表示"类型—实例"关联的主体，以及"类型"与"实例"这两个关联角色。类型是捕获一组实例共有特征的抽象。类型本身可以是另一类型的实例，且类型—实例关系不是传递的。
2. 超类型与子类型——类型可以借助"超类型—子类型"关联以及"超类型"与"子类型"这两个关联角色排列成类型层次结构。超类型—子类型关系是一个更一般的类型（超类型）与该类型的一个特化（子类型）之间的关系。超类型—子类型关系是传递的。
3. 特殊变体名——Display（显示）与 Sort（排序）是两种特殊的变体名类型，分别适用于人类显示与排序。
4. 唯一性——一个唯一的主题特征可用来明确地标识一个主题。

126　本体定义元模型（ODM），v1.1

===== [原文第 141 页] =====

5. 主题图构造——表示主题图构造（如关联、关联角色或出现项）之具体化的主体。
这些已发布主体由基址为 http://psi.topicmaps.com/iso13250/ 的 URI 标识，在 ODM 中以限定名前缀"tmcore:"称之。
13.4.1 主题间的类型—实例关系
除了作为其实例是 Association、AssociationRole、Occurrence 或 TopicName 的类型之外，Topic 还可以是其实例为其他主题的类型。这一关系被构建为一个拥有两个角色的 Association 实例，该 Association 及每个角色的类型均取自已发布主体，如图 13.4 的实例图所示。标为"inst"的 Topic 实例被声明为标为"type"的 Topic 实例的一个实例。

```
:Topic
subjectIdentifier = 'tmcore:type'
inst:Topic
type
player
:AssociationRole :Association
role role parent
parent
:Topic
subjectIdentifier = 'tmcore:type-instance' type
:Topic
subjectIdentifier = 'tmcore:instance'
type:Topic
type
player
:AssociationRole
role role
```

图 13.4 - 主题类型—实例关系的实例图

本体定义元模型（ODM），v1.1　127
===== [原文第 142 页] =====

13.4.2 主题间的子类型—超类型关系

```
:Topic
subjectIdentifier = 'tmcore:subType'
type
role
player
subt:Topic :AssociationRole :Association
role parent
parent
supert:Topic :AssociationRole
player role role
type
:Topic
subjectIdentifier = 'tmcore:superType'
type
:Topic
subjectIdentifier = 'tmcore:superType-subType'
```

图 13.5 - 主题子类型—超类型关系的实例图
以类似的方式，两个主题处于子类型—超类型关系这一事实，由一个带两个角色的关联来声明，该关联及两个角色的类型均取自已发布主体，如图 13.5 所示。标为"subt"的 Topic 实例被声明为标为"supert"的 Topic 实例的子类型。
13.5 示例
图 13.6 描绘了 TM 元模型的一个简单实例模型。所描绘的模型表示以下陈述：
- 私家车（Personal Car）是一种车（Car）（可为人所拥有）。
- 车是一种交通工具（Vehicle）（可以有颜色）。
- Carl 是一个人，拥有一辆红色的私家车。
括号中的陈述在主题图中不被直接表示。

128　本体定义元模型（ODM），v1.1

===== [原文第 143 页] =====

```
hasColor:Topic Vehicle:Topic Ownership:Topic
type type type
CarColorRed:Association Car:Topic CarlOwnsCar:Association
type
ColorOf:Topic isColor:Topic Owned:Topic Owner:Topic
type type type type
role role role role
_anon_1:AssociationRole _anon_2:AssociationRole PersonalCar:Topic _anon_3:AssociationRole _anon_4:AssociationRol
player player type player player
Color:Topic Person:Topic
type type
Red:Topic CarlsRedCar:Topic Carl:Topic
```

图 13.6 - 主题图元模型的实例

本体定义元模型（ODM），v1.1　129

===== [原文第 144 页] =====

130　本体定义元模型（ODM），v1.1

===== [原文第 145 页] =====

14 RDF 与 OWL 的 UML 档案
14.1 总则
本档案基于《Unified Modeling Language: Superstructure》第 2 版 [UML2] 中定义的 UML Kernel（内核）包，以及同一文档中的 Profiles（档案）部分。其设计目的是：让建模者通过复用 UML 记法、借助支持 UML2 扩展机制的工具，来开发 RDF 词汇表以及用万维网本体语言（OWL）表达的更丰富本体。该档案：
- 在 UML 构造与 OWL 语义相同的情况下复用 UML 构造；无法做到这一点时，则对与 OWL 语义一致且尽可能接近的 UML 构造施加构造型。
- 使用标准 UML 2 记法；在少数无法做到的情况下，遵循 UML 2.1（见 [UML2.1]，Profiles 章）中对构造型记法所作的澄清与细化。
- 利用附录 A 提供的模型库。
该档案做了划分，既支持希望将其词汇表限定于 RDF/S 的用户，也反映 RDF 与 OWL 元模型（以及这两种语言本身）的结构。它大量使用构造型，并按传统方式使用构造型属性。在整体结构、语义和语言映射方面，它分别对第 10 章和第 11 章定义的元模型构成补充。它还依赖附录 A 所包含的模型元素来提供某些基本定义，例如第 8 章"设计依据"中讨论的 M1 层元素。
14.2 RDF 的 UML 档案
14.2.1 RDF 档案包
描述
以下各小节规定了构成该 UML2 档案的一组构造型，此档案用于以 UML 表示 RDF/S 词汇表。其设计旨在支持完整的 RDF（如第 10 章给出的 RDF 元模型所反映的，仅有少量限制），其前提假设是：厂商（和用户）有兴趣在 Web 环境下开发使用该语言模式元素的 RDF 词汇表。与文档相关的元素被推荐作为交换命名空间信息的基础——至少应当如此——即使在不需要文档表示的情况下亦然。
[图：RDF 档案包，图见原文档]
图 14.1 - RDF 档案包
约束
[1] 由 «rdfSource»、«dataset» 或 «rdfDocument» 施加了构造型的包中，所有类都必须由 «rdfsClass»（或适当的子类，如 «owlClass»）施加构造型。

本体定义元模型（ODM），v1.1　131

===== [原文第 146 页] =====

14.2.2 RDF 数据集、文档与源
与"RDF 1.1 概念与抽象语法"（RDF 1.1 Concepts and Abstract Syntax，脚注 3）中定义的数据集、文档和源的定义相对应的构造型及其他档案元素在本小节中定义，如图 14.2 所示。
[图：RDF 数据集、文档与源，图见原文档]
图 14.2 RDF 数据集、文档与源
（脚注 3：http://www.w3.org/TR/2013/CR-rdf11-concepts-20131105/）
132　本体定义元模型（ODM），v1.1

===== [原文第 147 页] =====

RDF 图与命名图的定义在 14.2.3 中给出，同时给出的还有 RDF 资源的基本定义；带标签资源与命名资源在下文 14.2.9 中定义。
14.2.2.1 RDF 中的数据集
描述
RDF 数据集是 RDF 图的一个集合。RDF 数据集中的各图之间可以共享空白节点。
构造型与基类
«dataset»，基类为 UML::Package。
父构造型
«namedResource»。
属性
- defaultGraph: graph [1]——数据集的默认图，它没有名字，可以为空。
- namedGraph: namedGraph [0..*]——零个或多个命名图；每个命名图是由图名与一个 RDF 图组成的对。
约束
无。
14.2.2.2 国际化资源标识符（IRI）
描述
IRI（Internationalized Resource Identifier，国际化资源标识符）是符合 RFC 3987 所定义语法的 Unicode 字符串。IRI 是 URI（Uniform Resource Identifier，统一资源标识符，按 RFC 3986 中的定义）的推广，可以包含更广范围的 Unicode 字符。
RDF 抽象语法中的 IRI 必须是绝对 IRI，并且可以包含一个片段标识符。某些具体的 RDF 语法允许使用相对 IRI 作为简写记法，使文档的开发更容易独立于其最终发布位置。相对 IRI 必须相对于某个基准 IRI 进行解析以成为绝对 IRI。因此，以这类语法序列化的 RDF 图，只有在能够按 RFC 3986 确立基准 IRI 的情况下，才是良定义的。
构造型与基类
«IRI»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
无。
属性
IRI 应直接编码在应用该构造型的元素的 specification 属性（对 InstanceSpecification 而言）或 value 属性（对 LiteralString 而言）之中。
- denotes: resource [0..1]——提供指向该 IRI 所指称对象的链接，即指向它所标识的资源。

本体定义元模型（ODM），v1.1　133

===== [原文第 148 页] =====

约束
[1] «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言）必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。
[2] «IRI» 的 specification 或 value 必须存在（即必需）。
14.2.2.3 命名空间定义
描述
命名空间使用一族保留属性来声明。这些属性与任何其他 XML 属性一样，可以直接提供，也可以默认提供。XML 文档中的某些名字（与非终结符 Name 相对应的构造）可以给成限定名。前缀提供限定名的命名空间前缀部分，并且必须在命名空间声明中与一个命名空间 URI 相关联。
构造型与基类
«namespaceDefinition»，基类为 UML::InstanceSpecification。
父构造型
无。
属性
- namespacePrefix: String [1]——表示命名空间前缀的字符串。
- namespaceIRI: IRI [1]——表示命名空间 IRI 的实例规格或文字字符串。
约束
[1] namespacePrefix 的字符串值必须符合 [XMLNS] 给出的规范。
[2] 命名空间 IRI 的字符串值必须是符合 RFC 3987 所定义语法的 Unicode 字符串，并在可能时按 RFC 3987 第 5 章予以归一化。
14.2.2.4 RDF 中的文档
描述
RDF 文档表示 RDF/S 词汇表的一种常见实现形式。构成 RDF 词汇表的各语句在文档上下文中可以被视为有序的。这组语句也可以对应于文档所包含的一个或多个图。
构造型与基类
«rdfDocument»，基类为 UML::Package。
父构造型
«rdfSource»。
属性
- statementForDocument: triple [1..*] {ordered}——文档中有序语句的集合。

134　本体定义元模型（ODM），v1.1

===== [原文第 149 页] =====

约束
无。
14.2.2.5 RDF 图的源
描述
RDF 源是 RDF 图的一个持久但可变的源或容器。它是一种资源，可以说具有一个可随时间变化的状态。该状态的一个快照可以表示为一个 RDF 图。例如，任何具有 RDF 承载表示的 Web 文档都可视为一个 RDF 源。与所有资源一样，RDF 源可以用 IRI 命名，并因此可在其他 RDF 图中被描述。
构造型与基类
«rdfSource»，基类为 UML::Package。
父构造型
«namedResource»。
属性
- defaultNamespace: IRI [0..1]——该源的可选默认命名空间。
- namespaceDefinition: namespaceDefinition [0..*]——该源的零个或多个命名空间定义，将命名空间与首选命名空间前缀相关联，包括该源自身可选的命名空间前缀以及在该源上下文中使用的其他前缀。
- namespaceSuffixDelimiter: String [0..1]——默认为 '/'，通常无需指定；用于指示何时首选 "#"。
- xmlBase: IRI [0..*]——与该源相关联的零个或多个 XML base 命名空间定义。
- graph: graph [1..*]——与该源相关联的一个或多个图。
约束
[1] 必须指定 defaultNamespace 或至少一个 xmlBase。
[2] 任何 defaultNamespace 属性的字符串值必须符合 RFC 3986 中定义的字符编码。
[3] 任何 xmlBase 属性的字符串值必须符合 RFC 3986 中定义的字符编码。
14.2.2.6 引用外部词汇表
描述
许多 RDF 词汇表和 OWL 本体会引用或导入其他词汇表/本体。在 UML 环境中，这通常通过包导入来完成。然而，尤其是在 OWL 中，引用并复用外部本体的术语与导入该本体之间存在重要区别——后者意味着承诺接受被导入本体中的所有语句和公理。«references» 构造型提供了在不正式导入的情况下引用外部词汇表或本体的手段。

本体定义元模型（ODM），v1.1　135

===== [原文第 150 页] =====

构造型与基类
«references»，基类为 UML::PackageImport。
父构造型
无。
属性
- nsPrefix: String [0..1]——被导入文档、数据集或源的可选命名空间前缀。
约束
[1] «references» 构造型的目标必须是一个由 «dataset» 或 «rdfSource»（或二者的子类型之一）施加构造型的 UML::Package。
14.2.2.7 统一资源标识符（URI）
描述
RDF 1.1 抽象语法主要关注国际化资源标识符（IRI），并将 IRI 这一术语与 RDF 1.0 中所称的 URI 或 URI 引用同义使用。URI 实际上被定义为仅允许 IRI 所允许字符的一个子集；若有要求，实现应谨慎确保符合 RFC 3986。纳入 URI 的这一定义和构造型是为了向后兼容，并支持那些要求使用比 IRI 受更多约束的 URI 的实现。
请注意，使用本 RDF 档案指定的 URI 与 IRI/URI 引用是在全局范围内定义的，这与 UML2 中的命名和命名空间约定形成对照——后者可以限定在包级别或一组嵌套命名空间的范围内。
构造型与基类
«URI»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«IRI»。
属性
无。
约束
[1] «URI» 的 specification 或 value 必须符合 RFC 3986 中定义的字符编码（必要时包括转义序列）。
[2] «URI» 的 specification 或 value 必须存在（即必需）。
136　本体定义元模型（ODM），v1.1

===== [原文第 151 页] =====

14.2.3 RDF 语句
[图：图与语句，图见原文档]
图 14.3 图与语句
与 10.2 给出的 RDF 基础定义相对应的构造型及其他档案元素在本小节中定义。

本体定义元模型（ODM），v1.1　137

===== [原文第 152 页] =====

14.2.3.1 空白节点
描述
空白节点是既非 IRI 也非字面量的节点。在 RDF 抽象语法中，空白节点只是一个可用于一个或多个 RDF 语句、但没有内在名字的唯一节点。空白节点是 RDF 语言的组成部分，并在 OWL 类描述中得到广泛使用。在 UML 工具环境的实践中，对 RDF 词汇表和 OWL 本体进行逆向工程时很可能需要它们，而最重要的是，在跨本体映射时用于共指消解。
构造型与基类
«blankNode»，基类为 UML::Comment、UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«node»。
属性
- nodeID: String [0..1]——提供一个可选的空白节点标识符。
约束
[1] 一个 Comment、InstanceSpecification 或 LiteralString 在同一时刻不能被 «blankNode»、«literal»、«referenceNode» 中的多个构造型施加构造型。换言之，«blankNode» 与 «literal» 和 «referenceNode» 不相交。
14.2.3.2 图
描述
RDF 图是 RDF/S 词汇表中语句集合（主语、谓语、宾语子图）的容器。在 UML 中，该容器是包。档案中纳入图的这一定义，是为了支持通过命名图对 RDF 词汇表进行标识/组件化，并用于词汇表映射。
构造型与基类
«graph»，基类为 UML::Package。
父构造型
无。
属性
- equivalentGraph: graph [0..*]——将一个图链接到零个或多个等价图。
- subGraphOf: graph [0..*]——将一个图链接到零个或多个它是其子图的图。
- triple: triple [0..*]——将一个图链接到它所包含的各三元组。
约束
[1] 表示 equivalentGraph 或 subGraphOf 属性取值的包必须由 «graph» 或 «namedGraph» 施加构造型。

138　本体定义元模型（ODM），v1.1

===== [原文第 153 页] =====

[2] 表示 triple 属性取值的元素必须由 «triple» 施加构造型。
14.2.3.3 字面量
描述
字面量用于通过词法表示来标识诸如数字和日期之类的值。凡是用字面量表示的事物都可以用 IRI 来表示，但使用字面量往往更方便或更直观。
字面量可以作为 RDF 语句的宾语，但不能作为主语或谓语。
构造型与基类
«literal»，基类为 UML::Comment、UML::InstanceSpecification、UML::LiteralString。
父构造型
«node»。
属性
- langTag: String [0..1]——可选的语言标签。
- datatype: rdfsDatatype [1]——将一个数据类型与该字面量相关联。
- datatypeIRI: IRI [0..1]——将该字面量与其对应的数据类型 IRI 相关联。
约束
[1] 与 «literal» 相关联的字符串值必须是规范形式 C（Normal Form C）[Unicode] 的 Unicode 字符串。
[2] 只有当目标字面量的数据类型 IRI 为 http://www.w3.org/1999/02/22-rdf-syntax-ns#langString 时，才可以使用语言标签。
[3] 语言标签必须按 BCP47 第 2.2.9 节的规定良构。
[4] 若 «literal» 构造型应用于某个文字字符串，则该字面量的值即该文字字符串的值。
[5] 若 «literal» 构造型应用于某个实例规格，则该字面量的值即其 specification 属性的值。
[6] 若 «literal» 构造型应用于某个注释，则该字面量的值即该注释正文（body）的值。
14.2.3.4 命名图
描述
每个命名图是由一个 IRI 或一个经 Skolem 化的空白节点（即图名）与一个 RDF 图组成的对。
构造型与基类
«namedGraph»，基类为 UML::Package。
父构造型
无。

本体定义元模型（ODM），v1.1　139

===== [原文第 154 页] =====

属性
- graph: graph [1]——将命名图链接到它所命名的那个图。
- graphName: IRI [1]——将命名图链接到一个 IRI 或经 Skolem 化的空白节点。
约束
[1] «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言），若存在，必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。
[2] «IRI» 或经 Skolem 化空白节点的 specification 或 value 必须存在（即必需）。
14.2.3.5 节点
描述
RDF 图的节点集合是该图中各三元组的主语与宾语的集合。谓语 IRI 也有可能作为同一图中的一个节点出现。
构造型与基类
«node»，这是一个抽象构造型，基类为 UML::Comment、UML::InstanceSpecification 与 UML::LiteralString。
父构造型
无。
属性
无。
约束
无。
14.2.3.6 三元组的宾语
描述
该构造型提供了指称一个三元组（语句）宾语的两种机制之一。
构造型与基类
«object»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
140　本体定义元模型（ODM），v1.1
===== [原文第 155 页] =====

约束
无。
14.2.3.7 三元组的谓语
描述
该构造型提供了指称一个三元组（语句）谓语的两种机制之一。
构造型与基类
«predicate»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
14.2.3.8 资源
描述
任何 IRI 或字面量都指称世界（论域）中的某个事物。这些事物称为资源。任何事物都可以是资源，包括物理事物、文档、抽象概念、数字和字符串；在 RDF 中，该术语与其他表示范式中的"实体"（entity）同义。
构造型与基类
«resource»，基类为 UML::Element。
父构造型
无。
属性
- memberOf: IRI [0..*]——零个或多个 IRI，按成员关系（即如同在类或容器中那样）将该资源链接到其他资源。
约束
[1] 若 memberOf 属性存在，其取值必须由 «IRI» 施加构造型，且 «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言）必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。

本体定义元模型（ODM），v1.1　141

===== [原文第 156 页] =====

14.2.3.9 RDF 语句
描述
RDF 语句是 rdfs:Class 的一个实例，用于谈论某个特定三元组或三元组的元素。它提供指向该三元组各元素的链接，进而允许就这些元素作出陈述。
请注意，«statement» 的属性是可选的，因为存在两种机制可用 «statement» 构造型将三元组的元素与人们想就该三元组说的事情连接起来。它们是：(1) 定义在构造型自身之上的属性；(2) 本节中定义的那组依赖，它们允许用户链接到正在具体化的节点与弧，而不是将它们编码为构造型属性。这样，建模者既可以通过属性链接到作出该陈述的那个特定三元组，也可以使用例如注释来作出这类陈述。
构造型与基类
«statement»，基类为 UML::InstanceSpecification。
父构造型
无。
属性
- subject: node [0..1]——作为语句主语的资源。
- predicate: rdfProperty [0..1]——该语句的谓语。
- object: node [0..1]——作为语句宾语的资源。
- triple: triple [0..1]——表示我们想就该被具体化三元组所说之"事"的三元组（即关于该被具体化三元组的陈述）。
- reified: ReificationKind [1]——指示某个特定语句（三元组）是"被具体化但未被断言"、"被具体化"还是"二者皆非"；默认值为"none"。
约束
[1] subject 属性的取值必须是由 «node» 或其子类型之一施加构造型的 UML::InstanceSpecification。
[2] predicate 属性的取值必须由 «rdfProperty» 或其子类型之一施加构造型。
[3] object 属性的取值必须是由 «node» 或其子类型之一施加构造型的 UML::InstanceSpecification。
[4] 若 reified 属性的取值为"reified"，则 subject、predicate 与 object 必须填充。
14.2.3.10 引用节点
描述
RDF 图中的节点集合包括 IRI、字面量和空白节点。谓语 IRI 也可以表示图中的一个节点。IRI、字面量与空白节点的汇集也称 RDF 项（term）。«referenceNode» 构造型表示作为 IRI 以及谓语 IRI 节点的那些项。
142　本体定义元模型（ODM），v1.1

===== [原文第 157 页] =====

构造型与基类
«referenceNode»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«node»。
属性
- hasReferent: namedResource [1]——该引用节点所指涉的模型元素。
约束
无。
14.2.3.11 具体化
描述
一个特定资源可以由多个 URI/IRI 引用来标识，并且可以被另一个资源具体化，后者由施加了 «reifies» 构造型的实例规格（资源）之间的依赖来表示。
构造型与基类
«reifies»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
[1] «reifies» 构造型只能应用于连接两个由 «resource»（或其任一子类型）施加构造型的模型元素的 UML::Dependency。该依赖必须从实施具体化的资源可导航到被它具体化的资源。
14.2.3.12 三元组的主语
描述
该构造型提供了指称一个三元组（语句）主语的两种机制之一。
构造型与基类
«subject»，基类为 UML::Dependency。
父构造型
无。

本体定义元模型（ODM），v1.1　143

===== [原文第 158 页] =====

属性
无。
约束
无。
14.2.3.13 三元组
描述
三元组是人们在 RDF 中说出事情（即陈述事实）的手段。一个 RDF 三元组由三个成分构成：
- 主语，是一个 IRI 或一个空白节点。
- 谓语，是一个 IRI。
- 宾语，是一个 IRI、一个字面量或一个空白节点。
按惯例，RDF 三元组按主语、谓语、宾语的顺序书写。
请注意，在 RDF 档案中有多种表示三元组的方式，它们通常（但并非总是）表示为 UML::InstanceSpecification。这里提供了灵活性，以便根据词汇表及相关建模用例按需采用其他模式。
构造型与基类
«triple»，基类为 UML::Comment、UML::Dependency、UML::InstanceSpecification 与 UML::Slot。
父构造型
无。
属性
- subject: node [0..1]——三元组的主语。
- predicate: rdfProperty [0..1]——三元组的谓语。
- object: node [0..1]——三元组的宾语。
约束
无。
14.2.4 ReificationKind
描述
ReificationKind 是一个枚举类型，供 RDFStatement 上的 reification 属性使用。它有三个可能的取值：none（即默认值）、reified（表示该语句既被断言又被具体化）与 reifiedOnly（表示一个语句被具体化但未被断言——在表示 RDF 词汇表的 UML 模型中为此类语句提供一个占位符；当我们想就某些出现在外部词汇表中、而该模型无法获得的语句说些什么时候，这是必需的）。
144　本体定义元模型（ODM），v1.1

===== [原文第 159 页] =====

构造型与基类
未为该枚举定义构造型。
父构造型
无。
属性
无。
约束
[1] ReificationKind 有三个可能的取值：'none'、'reified' 与 'reifiedOnly'。
[2] ReificationKind 的默认值为 'none'。
14.2.5 字面量
用于规约字面量的构造型包括 14.2.3.3 给出的 «literal» 定义以及本节中定义的那些构造型，如图 14.4 所示。其中包括基本字面量，以及 rdfs:label 与 rdfs:comment 等内建 RDF 模式属性。
[图：RDF/S 中的字面量与内建词汇表，图见原文档]
图 14.4 RDF/S 中的字面量与内建词汇表
本体定义元模型（ODM），v1.1　145

===== [原文第 160 页] =====

14.2.5.1 内建词汇表元素
描述
RDF Schema 包括四个内建属性，其取值为字面量或资源。它们是 rdfs:comment、rdfs:isDefinedBy、rdfs:label 与 rdfs:seeAlso。为了恰当地将这些属性表示为内建属性，RDF 档案纳入了一个表示这些属性的抽象构造型，上述各属性均扩展该构造型。
通常，rdfs:label 与 rdfs:comment 的取值为字符串（带或不带语言标签），而 rdfs:isDefinedBy 与 rdfs:seeAlso 主要用于引用 IRI 或其他资源（包括文献引证）。这些内建属性的实例可以具有以 «literal» 施加构造型的 UML 文字字符串来表示的字符串取值，并用一个冠以内建属性名称的 UML 依赖，将被修饰元素（例如类或个体）链接到该文字字符串。不过，对于冗长的定义或注释，将其直接表示为 UML 注释可能更方便。在少数情况下，也可以倾向于为目标字面量使用 UML 实例规格，例如用于表示 IRI，此时字面量的值编码在该 InstanceSpecification 的 specification 之中。在这种情况下，内建属性依赖将指向该 InstanceSpecification 而非 LiteralString。当该属性的目标是引证或其他引用时，这种方式同样是合适的。使用这个同时扩展 UML::Comment 与 UML::Dependency 的公共抽象构造型"builtInVocabularyElement"，为这些内建属性的建模提供了最大限度的灵活性。
构造型与基类
«builtInVocabularyElement»，基类为 UML::Comment 与 UML::Dependency。
父构造型
无。
属性
- langTag: String [0..1]——可选的语言标签。
约束
[1] 只有当目标字面量的数据类型 IRI 为 http://www.w3.org/1999/02/22-rdf-syntax-ns#langString 时，才可以使用语言标签。
[2] 语言标签必须按 BCP47 第 2.2.9 节的规定良构。
[3] 只有当该构造型应用于基类 UML::Comment 时，才可以使用语言标签。
14.2.5.2 注释属性
描述
注释是一种字面量，由它所描述的资源包含，并且可应用于任何资源。通常，rdfs:comment 属性将表示为一个以字符串取值为目标的 UML 依赖，该字符串被规约为 «literal»（带或不带语言标签），或者表示为一个 UML 注释。
构造型与基类
«comment»，基类为 UML::Comment 与 UML::Dependency。
146　本体定义元模型（ODM），v1.1

===== [原文第 161 页] =====

父构造型
«builtInVocabularyElement»
属性
无。
约束
无附加约束。
14.2.5.3 数据类型
描述
当使用 LiteralString 或 InstanceSpecification 表示 RDF 字面量时，建模者可以用 «literal» 上的 datatype 标签将与之关联的数据类型表示为属性取值，或者通过一个施加了 «datatype» 构造型的 UML 依赖来表示，其目标是施加了 «rdfsDatatype» 构造型的 UML::Datatype。例如，在将字面量取值连接到通过数据限制定义的自定义数据类型时，这尤其有用。该 datatype 构造型是可选的，它并不表示 rdfs:Datatype（定义见下文 14.2.6.3），而是对为该字面量定型的那个数据类型的一个引用，只是为建模灵活性提供了一种将数据类型与字面量相关联的替代机制。
构造型与基类
«datatype»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无附加约束。
14.2.5.4 IsDefinedBy 属性
描述
rdfs:isDefinedBy 提供了一种手段，用于指明一个特定资源（源，即拥有它的分类器）由另一个资源（目标资源）定义。请注意，RDF 并不约束 rdfs:isDefinedBy 的用法，但在实践中，使用这一构造的词汇表（如都柏林核心 Dublin Core）会对其加以约束。
构造型与基类
«isDefinedBy»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«seeAlso»。

本体定义元模型（ODM），v1.1　147

===== [原文第 162 页] =====

属性
无。
约束
无。
14.2.5.5 Label 属性
描述
标签是一种字面量，由它所描述的资源包含，提供一个人类可读的标签，即"美称"（pretty name），可应用于任何资源。通常，rdfs:label 属性将表示为一个以字符串取值为目标的 UML 依赖，该字符串被规约为 «literal»（带或不带语言标签），或者表示为一个 UML 注释。
构造型与基类
«label»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«builtInVocabularyElement»。
属性
无。
约束
无附加约束。
14.2.5.6 语言标签
描述
与 14.2.5.3 中定义的 «datatype» 构造型类似，当使用文字字符串或实例规格表示 RDF 字面量时，建模者可以选择用 «literal» 上的 langTag 标签来表示语言标签，或者通过一个施加了 «langTag» 构造型的 UML 依赖来表示，其目标是另一个同样施加了 «literal» 构造型的字面量，其 specification 或 value 含有实际的语言标签，并符合上文就 «literal» 所述为语言标签定义的各条约束。«langTag» 构造型是可选的，只是为建模灵活性提供一种替代机制。请注意，以这种方式定义的语言标签可以被共享，即可以有多个 «langTag» 依赖指向表示该标签的同一 «literal»。
构造型与基类
«langTag»，基类为 UML::Dependency。
父构造型
无。
属性
无。
148　本体定义元模型（ODM），v1.1

===== [原文第 163 页] =====

约束
无。
14.2.5.7 SeeAlso 属性
描述
rdfs:seeAlso 指示关于某个特定资源（源，即拥有它的分类器）的更多信息可在目标资源处找到。
构造型与基类
«seeAlso»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«builtInVocabularyElement»。
属性
无。
约束
无附加约束。
14.2.6 类与数据类型
与 10.5 给出的定义相关联的构造型，除上文已给出的之外，在本小节中定义。

本体定义元模型（ODM），v1.1　149

===== [原文第 164 页] =====

[图：类与数据类型，图见原文档]
图 14.5 类与数据类型
14.2.6.1 引用节点元素
描述
语义网与关联数据的首要目标之一，是能够链接或复用任何词汇表中的各类节点。我们能链接到的其他定义越多，我们自身（或我们的内容）的连通程度就越高。RDF/XML 规范中有一个用于引用当前图或外部图中节点元素的语法元素，称为 rdf:about；在 UML 中我们出于类似目的实际上也需要它。它使我们能够以系统化的方式，就被引用的元素（特别是那些从其他词汇表或本体导入的元素）说出附加的事情。
构造型与基类
«about»，基类为 UML::Dependency、UML::Generalization 与 UML::PackageImport。
父构造型
无。
属性
无。
约束
无。
150　本体定义元模型（ODM），v1.1
===== [原文第 165 页] =====

14.2.6.2 RDF Schema 中的类
描述
表示 RDF Schema 类的资源汇集本身是一个类，称为 rdfs:Class。类提供了一种抽象机制，用于将具有相似特征的资源分组。类的成员称为该类的实例。类是资源。它们通常由 RDF URI 引用标识，并可用 RDF 属性来描述。
RDFS 类与 UML 的类定义紧密对应；一个显著的例外是 RDFS 类可以有一个 URI 引用。«rdfsClass» 构造型的定义对应于 10.5.1。
构造型与基类
«rdfsClass»，基类为 UML::Class。
父构造型
«namedResource»。
属性
无。
约束
无。
14.2.6.3 RDF Schema 中的数据类型
描述
rdfs:Datatype 表示 RDF 中数据类型构成的类。rdfs:Datatype 的实例对应于 RDF Concepts 规范 [RDF Concepts] 中所描述的数据类型的 RDF 模型。请注意，rdfs:Datatype 的内建实例对应于 [RDF Concepts] 所规定的、在 RDF 中允许使用的数据类型（定义于 [XML Schema Datatypes]）的那个子集。这些实例在附录 A（"RDF 与 OWL 的基础库（M1）"）给出的模型库中提供，供各元模型与档案使用。是否使用用户自定义的数据类型，应当对照对 RDF 词汇表、OWL 本体或知识库进行推理的意愿慎重考量。
构造型与基类
«rdfsDatatype»，基类为 UML::Datatype。
父构造型
«namedResource»。
属性
- umlPrimitiveType: PrimitiveType [0..1]——与该数据类型相对应的 UML 基本类型。
约束
无。

本体定义元模型（ODM），v1.1　151

===== [原文第 166 页] =====

14.2.6.4 RDF subClassOf 属性
描述
rdfs:subClassOf 表示该资源是一般类的子类；它具有 UML 泛化的语义。但是，若与 OWL 档案一起使用，泛化两端的类都必须施加 «rdfsClass» 或 «owlClass» 构造型。
请注意，在 OWL DL 中，只要保持正确的子类化语义，允许在 RDFS 类与 OWL 类之间混合继承。为使模型良构，一个 OWL 类可以是某个 RDFS 类的子类，但反之不然。换言之，对 OWL DL 而言，一旦进入 OWL，就须留在 OWL 之内。
构造型与基类
«subClassOf»，基类为 UML::Generalization。
父构造型
无。
属性
无。
约束
[1] 若与 OWL 档案一起使用，泛化两端的类必须施加 «rdfsClass» 或 «owlClass» 构造型。
[2] 在 OWL DL 中，施加了 «owlClass» 构造型的类可以特化施加了 «rdfsClass» 构造型的类，但反之不然。
14.2.6.5 RDF 类型
描述
rdf:type 对应于 UML 中实例与分类器之间的关系。这可以在 UML 模型中用实例规格与其各分类器之间的关系来表示。在某些情况下，直接在图中展示这一关系可能更为便利，因此我们提供了这个可选构造型，作为从资源（在 OWL 中则为个体或字面量）到其分类器的依赖。
构造型与基类
«rdfType»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
152　本体定义元模型（ODM），v1.1

===== [原文第 167 页] =====

14.2.7 RDF 中的属性
[图：RDF 中的属性，图见原文档]
图 14.6 RDF 中的属性
14.2.7.1 RDF 属性
描述
UML 中的属性既可以作为关联的一部分来定义，也可以不作为关联的一部分。当它不是关联的一部分时，该属性由定义其定义域的类拥有，该属性的类型则是定义其值域的类。当属性是关联的一部分时，该关联是二元的，由定义该属性定义域的类拥有该属性。
RDF 与 OWL 中的属性是在全局定义的，也就是说，它们对所有词汇表和本体中的所有类可用——不仅对定义它们的词汇表或本体中的类可用，也对其他词汇表和本体（包括被导入的那些）中的类可用。对于未指定定义域或值域的 RDF 属性，该档案允许用户

本体定义元模型（ODM），v1.1　153

===== [原文第 168 页] =====

- 使用一个施加了 «rdfsClass» 构造型的匿名 UML::Class——它或者是表示 rdfs:Resource（类似于 OWL 本体中的 owl:Thing）的 RDFS 库类，或者是表示 rdfs:Class 的 RDFS 库类——来充当"缺失"的定义域端类；以及
- 视情况选用上述二者之一，或使用施加了 «rdfsDatatype» 构造型、表示 rdfs:Literal 的库元素 UML::Datatype，来充当"缺失"的值域端类。
构造型与基类
«rdfProperty»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«namedResource»。
属性
无。
约束
[1] HasIRI: self.identifier->notEmpty()——该属性的 IRI（标识符）是必需的。
[2] 属性不能两次取同一值（即在 UML 中 isUnique=true）。
[3] 属性取值不是有序的（即在 UML 中 isOrdered=false）。
图形表示
在 UML 中表示 RDF 属性的各个方面有若干种备选方式，如下所述。
A. 在 UML 中表示 RDF 属性有三种方式：
1. 作为 UML::Property，其中属性（属性符号）包含在作为其定义域的类之中；该属性的取值类型是其值域。对子属性关系，使用关键字记法"subsets x"，其中 x 是被子集化的属性名（可子集化多个属性）。在这种情况下，属性自身之上的 «rdfProperty» 构造型是可选的，但如果该属性要在 OWL Full 本体中使用，则它是必需的。以这种方式定义的属性可能不可复用，因为每当该属性包含在另一个类中时，它的每次出现都会有一个不同的 UML 标识符，从而成为一个不同的（唯一的）属性定义。
2. 作为 UML::Association，其中属性由一个从定义域到值域单向导航的二元关联表示。必须对该关联应用 «rdfProperty» 构造型；属性名是关联目标端（值域）memberEnd 上角色的名称，并可选地用作该关联的名称。对子属性关系，使用关键字记法"subsets x"（其中 x 是被子集化的属性名，可子集化多个属性），或在两个关联之间使用泛化箭头，并在该泛化上施加 «subPropertyOf» 构造型。泛化方式更受推荐。以这种方式定义的属性可能不可复用，原因同上：每当该属性定义在另一个类上时，它在 UML 中都会有一个不同的标识符。缓解策略见下文。
3. 作为 UML::AssociationClass，其中属性由一个从定义域到值域单向导航的二元关联表示。必须对该关联类应用 «rdfProperty» 构造型，并可选地应用于该关联（若该类未在图中省略）。属性名是关联类的名称以及关联目标端（值域）memberEnd 上角色的名称，并可选地
154　本体定义元模型（ODM），v1.1

===== [原文第 169 页] =====

用作该关联的名称。对子属性关系，使用关键字记法"subsets x"（其中 x 是被子集化的属性名，可子集化多个属性），或在两个关联之间使用泛化箭头，并在该泛化上施加 «subPropertyOf» 构造型。泛化方式更受推荐。
为确保属性复用（RDF 中若有此要求，OWL 中也常被如此期望），属性必须定义在匿名类上，并通过子类与子属性关系等机制彼此关联，且与使用它们的各个类相关联。取自都柏林核心词汇表的一个例子见图 14.9。
B. 未指定定义域的属性被视为定义在某个匿名类上，例如图 14.7 所示。

```
<<rdfsClass>>
hasColor : Color
```

图 14.7 - 未指定定义域的属性 hasColor
从 UML 的视角看，属性在语义上等价于带单向导航的二元关联（"单向"关联）。

```
<<rdfsClass>>          <<rdfsClass>>
+hasColor
Color
<<rdfProperty>>
```

图 14.8 - 未指定定义域的属性 hasColor，替代表示
图 14.8 表明，从匿名类的实例到 Color 的实例之间，经 hasColor 端存在高效的导航，这与 UML 属性完全一样。与匿名类上的属性的唯一区别在于：底层存储库中会有一个以 hasColor 属性为一端的关联；另一端将由该关联自身拥有，并标记为不可导航。
RDF 属性也可以表示为关联类，如图 14.9 所示：
[图：未指定定义域的属性 date——关联类表示，图见原文档]
图 14.9 - 未指定定义域的属性 date——关联类表示
本体定义元模型（ODM），v1.1　155

===== [原文第 170 页] =====

关联类与任何其他类一样，可以拥有属性、关联，并参与泛化。引入 «rdfProperty» 构造型是为了突出这类二元、单向的关联类。图 14.9 所示的例子给出了都柏林核心 date 属性的一个基本定义。Resource 是 RDF Schema 中的顶层类，类似于 owl:Thing；从这样的模型渲染出的 RDF/XML、Turtle、N3 或其他语法不应指定定义域。另外，采用图 14.8 所示的一个空白的、完全未命名的类，也会得到同样的结果。
在本档案其余部分给出的示例中，通常使用以关联类显示属性的记法，但也可以改用其他记法选项。
C. 带定义域的属性定义在对应于该定义域的 UML 类上，且该属性不是从超类型继承而来的。

```
<<rdfsClass>>   <<rdfProperty>>   <<rdfsClass>>
Dog
+chases
<<rdfProperty>>
Chases
```

图 14.10 - 有定义域、未定义值域的属性
通常，UML 模型在同一个类中引入属性并用多重性对其进行限定。这转换为 RDF/OWL 后，就是某个匿名类的全局属性（在 OWL 中也可能转换为 owl:Thing，以及 owl:Thing 各子类上的限制）。为突出显示属性在其上被引入的类中的这些属性（它们将转换为 OWL 中的全局属性），引入了可选构造型 «rdfGlobal»。继承而来的属性在 UML 中通过子集化或重定义加以区分，讨论见下文。
D. 带已定义值域的属性在 UML 中以值域类作为其类型。无值域的属性在 UML 中可以以一个匿名类作为其类型，如图 14.10 所示。
E. 带值域的属性在 UML 中以值域类作为其类型。属性类型显示在属性名后冒号的右侧，如图 14.7 所示。
F. RDF/S 与 OWL 属性子类型化（即 rdfs:subPropertyOf）的记法使用 UML 属性/单向关联子集化、关联类子类型化或泛化/特化。
在 UML 中，属性子集化的一种做法是在类中属性条目的末尾使用"{subsets <超属性名>}"，如图 14.11 所示。

```
<<rdfsClass>>
Dog
follows
chases { subsets follows }
```

图 14.11 - 属性子集化，类属性条目上的记法
或者，对单向关联子集化，可采用图 14.12 给出的表示。
156　本体定义元模型（ODM），v1.1

===== [原文第 171 页] =====

[图：属性子集化，单向关联表示，图见原文档]
图 14.12 - 属性子集化，单向关联表示
对关联类的使用而言，首选图 14.13 所示的表示，它使用带 «rdfsSubPropertyOf» 构造型的 UML 泛化。请注意，«rdfsSubPropertyOf» 可能并非必需——它不改变语义，只是为其自身用法添加约束。
[图：属性子集化，关联类表示，图见原文档]
图 14.13 - 属性子集化，关联类表示
14.2.7.2 替代属性（surrogateProperty）
描述
替代属性（surrogate property）是以 14.2.7.1 所述三种方式之一定义的 RDF 属性的"替身"。替代属性用于这样的图：人们希望在其中展示属性之间的关系，而不想把"所有相关的累赘"（例如定义域类和值域类）拖到这些图上。替代属性有用的例子包括 RDF 或 OWL 中的属性层次结构，以及 OWL 中的复杂限制。
构造型与基类
«surrogateProperty»，基类为 UML::Class。
父构造型
«namedResource»。
属性
无。
约束
[1] 替代属性只能为表示 RDF（或 OWL）基础属性的现有 UML 属性、关联或关联类来定义（这意味着，该替代属性必须在本地或在某个被导入的模型中有一个对应的"真实"属性，才能被视为良构）。

本体定义元模型（ODM），v1.1　157

===== [原文第 172 页] =====

[2] 必须有一个施加了 «surrogateFor» 构造型的依赖，将该替代属性链接到其基础属性定义。
图形记法
图 14.14 给出了为都柏林核心元数据术语（Dublin Core Metadata Terms）date 属性定义替代属性的一个例子，它扩展了图 14.9 给出的定义。
[图：替代属性定义，图见原文档]
图 14.14 - 替代属性定义
替代属性可用于子属性定义之中，如图 14.15 所示。
[图：替代属性使用示例——属性层次结构，图见原文档]
图 14.15 - 替代属性使用示例——属性层次结构
14.2.7.3 surrogateFor
描述
该依赖将替代属性链接到定义了它所替代的那个属性的 UML 元素。
构造型与基类
«surrogateFor»，基类为 UML::Dependency。
158　本体定义元模型（ODM），v1.1

===== [原文第 173 页] =====

父构造型
无。
属性
无。
约束
[1] «surrogateFor» 构造型只能应用于这样的 UML::Dependency：它连接一个由 «surrogateProperty»（或 «surrogateObjectProperty»、«surrogateDatatypeProperty» 或二者在 OWL 中的子类型）施加构造型的 UML::Class，与一个由 «rdfProperty»（或等价的 OWL 属性构造型）施加构造型的 UML::Property、UML::Association 或 UML::AssociationClass。该依赖必须从替代属性可导航到它所代表的基础属性。
14.2.7.4 RDF 全局属性
描述
这是一个可选构造型，应用于施加了 «rdfProperty» 的单向关联类、关联或属性之上，表示该属性是全局定义的，即：拥有该属性或该关联不可导航端的那个类，是引入该类属性的类，也就是说，该属性不是从超类继承而来的。
构造型与基类
«rdfGlobal»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
[1] 被施加构造型的属性必须位于某个匿名类上（在 OWL 中也可能位于 owl:Thing 的实例上），或位于某个单向关联的关联类上，且该关联的不可导航端是一个匿名类。
14.2.7.5 Domain 属性（定义域属性）
描述
rdfs:domain 表示：以给定属性 P 为谓语的那些三元组，其主语所指称的 RDF 资源是该 domain（定义域）所指称的类的实例。当一个属性有多个定义域时，以 P 为谓语的三元组的主语所指称的资源，是由这些 rdfs:domain 属性所陈述的全部类的实例（在 OWL 中，这通常被视为一个匿名类，表示所有被称为处于该属性定义域之中的类的交）。
构造型与基类
«domain»，基类为 UML::Dependency。

本体定义元模型（ODM），v1.1　159

===== [原文第 174 页] =====

父构造型
无。
属性
无。
约束
[1] 仅适用于由 «rdfsClass»（或其任一子类型，如 «owlClass»）施加构造型的类与由 «surrogateProperty»（或等价的 OWL 构造型）施加构造型的类之间的依赖。
[2] 施加了 «domain» 的依赖，其客户端（client）是由 «surrogateProperty» 施加构造型的类，其供应端（supplier）是由 «rdfsClass» 施加构造型的类。
图形记法
[图：«domain» 构造型使用示例，图见原文档]
图 14.16 - «domain» 构造型使用示例
14.2.7.6 Range 属性（值域属性）
描述
rdfs:range 表示给定属性 P 的取值是该 range（值域）所指称的类的实例。当一个属性有多个 rdfs:range 属性时，以 P 为谓语的三元组的宾语所指称的资源，是由这些 rdfs:range 属性所陈述的全部类的实例。（在 OWL 中，这通常被视为一个匿名类，表示所有值域类的交。）
构造型与基类
«range»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «rdfsClass» 或 «rdfsDatatype»（或其任一子类型，如 «owlClass»）施加构造型的类与由 «surrogateProperty»（或等价的 OWL 构造型）施加构造型的类之间的依赖。
[2] 施加了 «range» 的依赖，其客户端（client）是由 «surrogateProperty» 施加构造型的类，其供应端（supplier）是由 «rdfsClass» 或 «rdfsDatatype» 施加构造型的类。
160　本体定义元模型（ODM），v1.1
===== [原文第 175 页] =====

图形记法
[图：«range» 构造型记法，图见原文档]
图 14.17 - «range» 构造型记法
14.2.7.7 RDF subPropertyOf 属性
描述
rdfs:subPropertyOf 用于特化 RDF 属性，与类的泛化/特化类似，它表示子属性外延的所有实例都是超属性外延的实例。若使用该构造，进一步的讨论与表示选项见上文。
构造型与基类
«subPropertyOf»，基类为 UML::Generalization。
父构造型
无。
属性
无。
约束
[1] 若与 OWL 档案一起使用，泛化两端的关联类必须施加 «rdfProperty» 或 «surrogateProperty»，或 «objectProperty»、«datatypeProperty»、«surrogateObjectProperty» 或 «surrogateDatatypeProperty» 构造型。
[2] 在 OWL DL 中，施加了 «objectProperty» 或 «datatypeProperty»（或其替代构造型）构造型的关联类可以特化施加了 «rdfProperty»（或其替代构造型）构造型的类，但反之不然。
14.2.8 容器与集合
与 10.7 给出的定义相关联的构造型，大多数定义在附录 A（"RDF 与 OWL 的基础库（M1）"）之中，包括清单（list）相关构造型。
14.2.8.1 容器成员属性
描述
rdfs:ContainerMembershipProperty 提供了一种在 RDF 中定义有序属性并将其链接到指定容器的机制。该属性的实例包括 rdf:_1、rdf:_2、rdf:_3……，用于陈述该属性的宾语是被指定为主语的那个容器的成员（见 10.7.5）。

本体定义元模型（ODM），v1.1　161

===== [原文第 176 页] =====

构造型与基类
«containerMembershipProperty»，基类为 UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
无。
14.2.9 带标签与命名的资源
RDF 中的若干一等元素可以带标签，并可通过 IRI 来标识。与元素上的 UML"name"属性不同，同一个模型元素可以关联任意语言的多个标签，包括含有空格或特殊字符的标签——这些可能不被允许用作 UML 元素名。RDF 与 OWL 中的任何一等元素也都可以（而且往往必须）有一个 IRI（标识符），它可能与文档（或 RDF 源）处于同一命名空间，也可能不处于同一命名空间。这些一等元素包括可从图中某个非空白节点、非字面量的节点引用的任何元素。为确保表示此类资源的所有构造型对标签与名字（标识符）使用相同的属性，另外引入了两个抽象构造型：«labeledResource» 与 «namedResource»。这些构造型及其子类型如图 14.18 所示。
162　本体定义元模型（ODM），v1.1

===== [原文第 177 页] =====

[图：带标签与命名的资源，图见原文档]
图 14.18 带标签与命名的资源
14.2.9.1 带标签资源
描述
RDF 图中的任何资源都可以用 rdfs:label 加标签。该构造型提供了这样的能力：使用同一个唯一的属性，为使用 RDF 档案的任何适当元素可选地添加标签。这个可选的 label 构造型是达成同一目的的另一途径，可替代"使用施加了 «label» 构造型的依赖，连同施加了 «literal» 构造型的文字字符串或实例规格"的做法。请注意，这种"快捷"的标签标签值（tagged value）选项不支持多语言标签（使用 «label» 依赖加 «literal» 的方式则提供这种支持），除非把语言编码为标签自身的一部分。

本体定义元模型（ODM），v1.1　163

===== [原文第 178 页] =====

注释属性（例如 skos:prefLabel）可用于为模型中的任何资源创建多个更复杂的多语言标签。
构造型与基类
«labeledResource»，这是一个抽象构造型，基类为 UML::Element。
父构造型
«resource»。
属性
- label: String [0..*]——表示标签的零个或多个字符串。
约束
无。
14.2.9.2 命名资源
描述
RDF 图中的任何节点都可以经由 IRI 标识。该构造型提供了这样的能力：使用同一个属性，为使用 RDF 档案的任何适当元素可选地添加 IRI。
当被引用节点属于某个外部本体时，这一能力尤其重要，例如在 OWL 中引用（而非导入）其他本体中的元素作为某个属性的值域时，或在扩展被导入或被引用词汇表与本体中的类而不创建这些类的本地副本时。换言之，在任何无法从词汇表或本体的上下文自动计算出该元素 IRI 的场景中，都需要这一能力。如果该元素是当前词汇表或本体的一部分，或者是 UML 模型上下文中可获得的被导入或被引用模型的一部分，则该标识符是可选的；否则并非可选。
构造型与基类
«namedResource»，这是一个抽象构造型，基类为 UML::Element。
父构造型
«labeledResource»。
属性
- identifier: IRI [0..1]——该资源的可选标识符。
约束
[1] 表示 identifier 取值的元素必须由 «IRI» 施加构造型。
[2] IRI 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言），若存在，必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列），并须由 «IRI» 施加构造型。
164　本体定义元模型（ODM），v1.1

===== [原文第 179 页] =====

14.3 OWL 的 UML 档案
本小节规定了 OWL 的 UML 档案。它松散地按 OWL 元模型的结构来组织，并对各节做了重新排序，以便于理解和使用。
14.3.1 OWL 档案包
以下各小节规定了构成 OWL 的 UML2 档案的构造型集合、构造型属性及其他元素。如图 14.19 所示，OWL 档案包为该档案提供容器，并导入 «rdf» 档案。

```
<<profile>>
RDF
(from org.omg.odm)
Imports
<<profile>>
OWL
(from org.omg.odm)
```

图 14.19 - 万维网本体语言（OWL）档案包
14.3.2 OWL 本体
描述
一个 OWL 本体由零个或多个可选的本体头（通常至多一个）构成，本体头可以包括一组本体属性（如 owl:Imports 语句），此外还有任意数量的类公理、属性公理以及关于个体的事实。
在 UML 表示中，我们通过特化 «rdfDocument» 来捕获部分头部构造。其余的则规约为本体属性与注释属性，定义见下文。
构造型与基类
«owlOntology»，基类为 UML::Package。
父构造型
«rdfDocument»。
属性
无。
约束
[1] 由 «owlOntology» 施加了构造型的包中，所有类（关联类除外）都必须由 «rdfsClass» 或 «owlClass»（或适当的子类）施加构造型。

本体定义元模型（ODM），v1.1　165

===== [原文第 180 页] =====

[2] 对打算支持 OWL DL 的应用而言，由 «owlOntology» 施加了构造型的包中，所有类（关联类除外）都必须由 «owlClass»（或其某个子类）施加构造型。
14.3.3 OWL 注释属性
OWL 注释属性在很大程度上对应于 RDF 或本档案中定义的其他构造型属性，不过用户也可以定义自己的注释属性。
14.3.3.1 注释属性
描述
«annotationProperty» 表示 OWL 中用户自定义注释属性构成的类（大致对应于 11.4.1）。OWL 注释可应用于任何本体元素（例如本体、类、属性、个体）。
构造型与基类
«annotationProperty»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
无。
14.3.3.2 owl:versionInfo
描述
owl:versionInfo 属性通常取一个字符串，提供关于它所应用于的元素版本的信息，例如 RCS/CVS 关键字。除 RDF(S) 模型论所赋予的含义之外，它不对本体的逻辑含义作出任何贡献。
虽然它通常用于就本体作出陈述，但也可应用于任何 OWL 构造的实例。例如，可以把 owl:versionInfo 属性应用于由 «owlClass» 施加构造型的类，或应用于 RDFStatement 类的实例。
构造型与基类
无构造型；实现为它所描述的构造型或模型库类的 UML 属性。
- versionInfo: String [0..*]——含版本信息的字符串。
父构造型
无。
属性
无。
166　本体定义元模型（ODM），v1.1

===== [原文第 181 页] =====

约束
无。
图形表示
就本体而言，对由 «owlOntology» 或 «rdfDocument» 施加了构造型的包，可使用常规的构造型记法，属性值以花括号指定在构造型标签之下（脚注 4），如图 14.20 所示。

```
<<rdfDocument>>
{ versionInfo = "1.1" }
MyOntology
```

图 14.20 - 应用于本体或 RDF 文档的 versionInfo 的表示
（脚注 4：构造型属性遵循《Unified Modeling Language: (UML) Superstructure》Profiles 章中定义的构造型记法的澄清与细化，http://www.omg.org/spec/UML。）
14.3.4 OWL 本体属性
OWL 本体属性与注释属性类似，都支持对 OWL 本体的注释。«owlOntologyProperty» 构造型可应用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包上的属性，并且应以另一个同样施加了构造型的包作为其类型。
OWL 提供了若干内建本体属性，也允许用户定义此类属性。用户在定义本体属性时可自行斟酌，视情况选用 UML::Property 或 UML::Constraint 作为基类。
14.3.4.1 owl:OntologyProperty
描述
owl:OntologyProperty 表示 OWL 中本体属性构成的类，包括内建的和用户定义的，对应于 11.4.4。
用户定义的本体属性是定义在 «owlOntology» 或 «rdfDocument» 构造型之上的属性，只能应用于具有这些构造型的包之间。
构造型与基类
«owlOntologyProperty»，基类为 UML::Property 与 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于 «owlOntology» 或 «rdfDocument» 的属性。

本体定义元模型（ODM），v1.1　167

===== [原文第 182 页] =====

[2] 施加了 «owlOntologyProperty» 的属性，其类型必须由 «owlOntology» 或 «rdfDocument» 施加构造型。
14.3.4.2 owl:backwardCompatibleWith
描述
owl:backwardCompatibleWith 引用另一个本体，将指定本体标识为先前版本，并进一步表明当前本体与之向后兼容。
构造型与基类
«backwardCompatibleWith»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。
[2] 新版本中与先前版本中的类和属性同名的类和属性，必须等价于或扩展先前版本中的那些类和属性。
[3] 较晚的版本必须在逻辑上与较早的版本一致。
[4]（语义）较晚版本中的标识符在较早版本中具有相同的解释。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.21 所示。

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.2" }            { versionInfo = "1.1" }
<<backwardCompatibleWith>>
MyNewOntology                      MyOntology
```

图 14.21 - owl:backwardCompatibleWith 的构造型表示
14.3.4.3 owl:imports
描述
owl:imports 引用另一个包含定义的 OWL 本体，该本体的含义被视为导入方本体含义的一部分。每个引用由一个 IRI 构成，指明从何处导入该本体。
168　本体定义元模型（ODM），v1.1

===== [原文第 183 页] =====

构造型与基类
«owlImports»，基类为 UML::PackageImports。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的导入。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向被导入的本体，如图 14.22 所示。

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.1" }            AnotherOntology
<<owlImports>>
MyOntology
```

图 14.22 - owl:imports 的构造型表示
14.3.4.4 owl:incompatibleWith
描述
owl:incompatibleWith 表示包含它的本体是被引用本体的较晚版本，但不一定与之向后兼容。本质上，这使本体作者能够规定：若不验证与指定本体的一致性，文档就不能升级。
构造型与基类
«incompatibleWith»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。

本体定义元模型（ODM），v1.1　169

===== [原文第 184 页] =====

图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.23 所示。

```
<<rdfDocument>>   <<incompatibleWith>>   <<rdfDocument>>
{ versionInfo = "1.2" }                  { versionInfo = "1.1" }
MyNewOntology                            MyOntology
```

图 14.23 - owl:incompatibleWith 的构造型表示
注：虽然在这种情形下去掉箭头、使关系成为双向的似乎有道理，但在 RDF、RDF Schema 与 OWL 中，所有 RDF 图因而所有这类关系都是单向的。利用这一表示的应用可以自行决定是否允许用户指明希望某个特定的 «incompatibleWith» 实例是双向的：去掉箭头并使用单条虚线；但对这种记法的解释仍应是两个 «incompatibleWith» 实例。
14.3.4.5 owl:priorVersion
描述
owl:priorVersion 将指定本体标识为包含它的本体的先前版本。除 RDF(S) 模型论所赋予的含义外，这在模型论语义中没有含义。不过，软件可以用它按版本组织本体。
由于缺乏语义，对这个特定的 OWL 属性没有明显可复用或可施加构造型的 UML 元素。不过，鉴于该属性的用意与 «backwardCompatibleWith» 相似但强度稍弱，故采用相同的基类。
构造型与基类
«priorVersion»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.24 所示。
170　本体定义元模型（ODM），v1.1
===== [原文第 185 页] =====

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.2" }            { versionInfo = "1.1" }
<<priorVersion>>
MyNewOntology                      MyOntology
```

图 14.24 - owl:priorVersion 的构造型表示
14.3.5 类表达式
类提供了一种抽象机制，用于识别一组资源之间的共同特征。与 RDF 类一样，每个 OWL 类都与一个个体集合相关联，该集合称为类外延。类外延中的个体称为该类的实例。类具有一个内涵意义（即底层概念），它与类外延相关但不相等。因此，两个类可以有相同的类外延，却仍是不同的类（例如表示"晨星"与"暮星"的类）。
类描述（class description）是 [OWL S&AS] 中对类公理基本构件所用的术语。一个类描述或通过类名、或通过规定某个未命名匿名类的类外延来描述一个 OWL 类。OWL 区分六种类描述：
1. 类标识符（一个 IRI）
2. 对个体的穷举枚举，这些个体共同构成一个类的实例
3. 属性限制
4. 两个或更多类描述的交
5. 两个或更多类描述的并
6. 一个类描述的补
第一类型特殊之处在于，它通过类名（语法上表示为一个 IRI）来描述类。其余五种类描述通常通过在类外延上施加约束来描述一个匿名类。它们由一组 RDF 三元组构成，其中一个空白节点表示被描述的类。该空白节点有一个 type 属性，其取值为 «owlClass»。但请注意，多个类描述可以应用于同一个类，因此这些匿名类最终也可以被命名。
第 2 至第 6 类型的类描述分别描述：恰好包含所枚举个体的类（第 2 类型）、由满足某个特定属性限制的全部个体构成的类（第 3 类型）、或满足类描述布尔组合的类（第 4、5、6 类型）。交、并、补可分别视为逻辑运算符 AND、OR 与 NOT。后四种类型的类描述会导致嵌套的类描述，因而理论上可以导致任意复杂的类描述。实践中，嵌套层级通常是有限的。
OWL 类描述的构造型在下文给出。
14.3.5.1 OWLClass
描述
owl:Class 通过类名描述一个类，对应于 11.3.1。

本体定义元模型（ODM），v1.1　171

===== [原文第 186 页] =====

注：owl:Class 被定义为 rdfs:Class 的子类。设立单独的 OWL 类构造的理由在于 OWL DL（因而也包括 OWL Lite）上的限制，这些限制意味着并非所有 RDFS 类都是合法的 OWL DL 类。在 OWL Full 中这些限制不存在，因此在 OWL Full 中 owl:Class 与 rdfs:Class 等价。
构造型与基类
«owlClass»，基类为 UML::Class
父构造型
«rdfsClass»
属性
- isDeprecated: Boolean [0..1]——提供一个附加注释，表明某个类定义已被弃用。
约束
无。
14.3.5.2 EnumeratedClass（枚举类）
描述
«enumeratedClass» 通过枚举作为该类成员的个体集合（或 UML 实例规格）来描述一个类，对应于 11.3.3。
构造型与基类
«enumeratedClass»，基类为 UML::Class。
父构造型
«owlClass»
属性
- isComplete: Boolean [0..1]——表明所枚举的个体集合是否完整，即它是否为该类提供了一个完整的规约。
约束
无。
14.3.5.3 属性限制
描述
在 OWL 中，可以通过限制对象属性或数据属性的可能取值来构成类表达式。这类类表达式分为两大类：(1) 数量限制或基数限制，限制某个特定属性可能的取值个数；(2) 取值限制，提供对属性表达式表达全称量化与存在量化、陈述特定取值约束以及定义自反属性表达式的手段。
172　本体定义元模型（ODM），v1.1

===== [原文第 187 页] =====

本小节给出 OWL 2 中可用限制表达式所需的一组构造型。如上所述，其中包括一个表示限制类表达式的施加构造型的 UML 类，以及若干为进一步限定该限制而施加构造型的依赖。文中提供了大量示例以阐明其预期用法，包括相应的 RDF/XML 序列化的 OWL。虽然某些限制在本质上可以相当简单，类似于 UML 的多重性表达式，但大多数在实践中通常更为复杂。在很多情况下，模式是使用限制连同其他种类的类表达式共同构建的。我们提供了复杂度递增的示例，以帮助实现者理解如何也能用 ODM 构造型构建此类表达式。
构造型与基类
«owlRestriction»，基类为 UML::Class
«allValuesFrom»、«hasValue»、«onClass»、«onDataRange»、«onDatatype»、«onProperties»、«onProperty» 与 «someValuesFrom»，基类为 UML::Dependency。
父构造型
«owlClass» 是 «owlRestriction» 的父构造型
属性
以下是 «owlRestriction» 上的属性：
- cardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定精确基数。
- hasSelf: Boolean [0..1]——以某个特定属性的限制类的形式规定局部自反性，例如一个自调节过程（self-regulating process）的类，将类表达式的成员与该类表达式自身关联起来。
- maxCardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定基数的上限（即至多 n）。
- minCardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定基数的下限（即至少 n）。
约束
[1]（语义）在给定类表达式中，限制类的实例恰好是满足该限制的全部实例。
基数限制的图形记法
与 RDF 中一样，在 OWL 中假定一个类的任何实例对某个特定属性都可以有任意数量（零个或更多）的取值。若要将某属性设为必需（至少一个）、只允许该属性取特定数量的值、或要求某属性必须不出现，可以使用基数限制。OWL 提供了若干构造，用于在类上下文中局部地限制属性的基数。
这些构造可用于创建由符合该限制的属性取值构成的类表达式，即该属性至少、至多或恰好有某个数量的个体或字面量取值。
图 14.25 给出了一个简单的例子，创建一个由恰好有一种颜色的个体构成的限制类，以及另一个由具有不止一种颜色的个体构成的限制类。请注意，命名类 SingleColoredThing 与该限制类之间的关系被建模为等价关系，这意味着属于该限制类是成为 SingleColoredThing 的充分必要条件。

本体定义元模型（ODM），v1.1　173

===== [原文第 188 页] =====

[图：使用属性关联记法的带等价关系的基数限制，图见原文档]
图 14.25 - 使用属性关联（Association）记法的带等价关系的基数限制
与图 14.25 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;ColoredThing"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColoredThing"/>
<owl:Class rdf:about="&re;MultiColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">2</owl:minCardinality>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
<owl:Class rdf:about="&re;SingleColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:cardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:cardinality>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

图 14.26 描绘了 OWL 中的一个常见模式，用于表示：为使一个个体被视为某个特定类的成员，它必须对该类的某些属性至少有一个取值。
174　本体定义元模型（ODM），v1.1

===== [原文第 189 页] =====

[图：使用属性关联类记法的带子类关系的 owl:minCardinality 属性限制，图见原文档]
图 14.26 - 使用属性关联类（AssociationClass）记法的带子类关系的 owl:minCardinality 属性限制
与图 14.26 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasFlowerForm">
<rdfs:range rdf:resource="&re;FlowerForm"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasPetalForm">
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
<rdfs:range rdf:resource="&re;PetalForm"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FlowerForm"/>
<owl:Class rdf:about="&re;PetalForm"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

除基本基数限制外，OWL 2 还提供了进一步用特定类与数据范围来限定基数的能力，分别用于对象属性与数据属性上的限制。例如，假设不为对本体的用例

本体定义元模型（ODM），v1.1　175

===== [原文第 190 页] =====

重要的每一种开花植物特征都显式创建一个"has<Characteristic>"属性，而是创建一个可多次复用的更高层的"has characteristic"属性。若要规定每个开花植物类型必须至少有一种花色，所需的替代建模模式如图 14.27 所示。
[图：使用属性关联类记法的带子类关系的 owl:minQualifiedCardinality 属性限制，图见原文档]
图 14.27 - 使用属性关联类记法的带子类关系的 owl:minQualifiedCardinality 属性限制
与图 14.27 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasCharacteristic">
<rdfs:range rdf:resource="&re;Characteristic"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;BloomColor">
<rdfs:subClassOf rdf:resource="&re;Characteristic"/>
<rdfs:subClassOf rdf:resource="&re;Color"/>
</owl:Class>
<owl:Class rdf:about="&re;Characteristic"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasCharacteristic"/>
<owl:onClass rdf:resource="&re;BloomColor"/>
<owl:minQualifiedCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minQualified-
Cardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

176　本体定义元模型（ODM），v1.1

===== [原文第 191 页] =====

全称量化（所有取值）限制的图形表示
owl:allValuesFrom 类表达式是支持全称量化的 OWL 内建构造。换言之，包含 owl:allValuesFrom 的限制规定了一个类或数据范围：所考察属性的所有取值要么是被描述类的成员，要么是指定数据范围内的数据值。
与 RDF/S 档案中属性所用表示保持一致，这里提供了几种表示方法。首先，我们可以用单向关联风格的属性来展示同样的内容，如图 14.28 所示。
[图：使用属性单向关联记法的带等价关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.28 - 使用属性单向关联记法的带等价关系的 owl:allValuesFrom 属性限制
与图 14.28 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;ColoredThing"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;BrightColor"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColoredThing"/>
<owl:Class rdf:about="&re;BrightColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:allValuesFrom rdf:resource="&re;BrightColor"/>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

在图 14.28 中，该限制被显式定义为与命名类 BrightColoredThing 逻辑等价。
图 14.29 描绘了一个类似的模式，这里用它来定义这样一个开花植物集合：其颜色必须是英国皇家园艺学会（Royal Horticultural Society）分类方案所规定的红色颜色集合的成员。

本体定义元模型（ODM），v1.1　177

===== [原文第 192 页] =====

[图：使用属性关联类记法的带子类关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.29 - 使用属性关联类记法的带子类关系的 owl:allValuesFrom 属性限制
与图 14.29 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSRedColor">
<rdfs:subClassOf rdf:resource="&re;Color"/>
</owl:Class>
<owl:Class rdf:about="&re;FloweringPlantTypeWithRedBlooms">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom rdf:resource="&re;RHSRedColor"/>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

178　本体定义元模型（ODM），v1.1

===== [原文第 193 页] =====

迄今给出的示例展示的都是由简单命名类指定取值的单一限制。实践中，本体经常包含使用多个限制连同其他构造定义的复杂类表达式。例如，我们可以用一个更宽的集合替换单一的颜色定义来源，如图 14.30 所示。
[图：使用类表达式作为限制目标的带子类关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.30 使用类表达式作为限制目标的带子类关系的 owl:allValuesFrom 属性限制
与图 14.30 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasBloomColorPattern">
<rdfs:range rdf:resource="&re;ColorPattern"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType "/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;ASAColor"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColorPattern"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSColor"/>
```

本体定义元模型（ODM），v1.1　179

===== [原文第 194 页] =====

```
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

在这种情况下，可用来描述杜鹃花花色的颜色只能来自英国皇家园艺学会定义的颜色，或美国杜鹃花学会（Azalea Society of America）定义的颜色。
图 14.31 展示了另一个典型的 OWL 模式，它把等价关系与类表达式及限制结合使用来定义给定的类。该示例比图 14.30 中的示例更精确地规定了 RHSFloweringPlantType 类的定义，在需要精确分类的场合可能很有用。
[图：带等价关系的 owl:allValuesFrom 属性限制，展示一个典型的复杂类表达式，图见原文档]
图 14.31 - 带等价关系的 owl:allValuesFrom 属性限制，展示一个典型的复杂类表达式
与图 14.31 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType"/>
<owl:Class rdf:about="&re;RHSColor"/>
<owl:Class rdf:about="&re;RHSFloweringPlantType">
```

180　本体定义元模型（ODM），v1.1
===== [原文第 195 页] =====

```
<owl:equivalentClass>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;FloweringPlantType"/>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom rdf:resource="&re;RHSColor"/>
</owl:Restriction>
</owl:intersectionOf>
</owl:Class>
</owl:equivalentClass>
</owl:Class>
```

存在量化（某些取值）与特定取值（has value）限制的图形表示
与 owl:allValuesFrom 类似，owl:someValuesFrom 是一个内建 OWL 属性，将限制类链接到一个类描述或一个数据范围。包含 owl:someValuesFrom 约束的限制用于描述这样一个类或数据范围：所考察属性至少有一个取值是该类描述之类外延的成员，或是指定数据范围内的数据值。换言之，它定义了一个由个体 x 构成的类：存在至少一个 y（或是该类描述的实例，或是该数据范围的取值），使得对 (x,y) 是 P 的实例。这并不排除 P 还存在其他实例 (x,y')，其中 y' 不属于该类描述或数据范围。
取值约束 owl:hasValue 是一个内建 OWL 属性，将限制类链接到取值 V，V 可以是个体或数据值（在 OWL Full 中还可以是类）。包含 owl:hasValue 约束的限制描述了一个由所有这样的个体构成的类：所考察属性对这些个体至少有一个在语义上等于 V 的取值（也可以有其他取值）。
owl:someValuesFrom 与 owl:hasValue 的图形记法类似于上文为 owl:allValuesFrom 所示的记法。图 14.32 包含每种限制的示例，用于另一个常见模式。这里，Azalea（杜鹃花）被定义为对 hasBloomColorPattern 至少有一个由 ASAColorPattern 类指定的取值。SingleColoredAzalea 必须具有纯色（solid）颜色模式且恰好有一种花色。

本体定义元模型（ODM），v1.1　181

===== [原文第 196 页] =====

[图：owl:someValuesFrom 与 owl:hasValue 的属性限制，图见原文档]
图 14.32 - owl:someValuesFrom 与 owl:hasValue 的属性限制
与图 14.32 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasBloomColorPattern">
<rdfs:range rdf:resource="&re;ColorPattern"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;ASAColor"/>
<owl:Class rdf:about="&re;ASAColorPattern">
<rdfs:subClassOf rdf:resource="&re;ColorPattern"/>
</owl:Class>
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
```

182　本体定义元模型（ODM），v1.1

===== [原文第 197 页] =====

```
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColorPattern"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSColor"/>
<owl:Class rdf:about="&re;SingleColoredAzalea">
<owl:equivalentClass>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:hasValue rdf:resource="&re;solid"/>
</owl:Restriction>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:cardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:cardinality>
</owl:Restriction>
</owl:intersectionOf>
</owl:Class>
</owl:equivalentClass>
<rdfs:subClassOf rdf:resource="&re;Azalea"/>
</owl:Class>
<owl:NamedIndividual rdf:about="&re;solid">
<rdfs:label>solid colored, also called self</rdfs:label>
<rdf:type rdf:resource="&re;ColorPattern"/>
</owl:NamedIndividual>
```

OWL 本体中数据属性常用的图形记法与模式类似于上文为对象属性给出的那些。图 14.33 包含使用典型模式的示例数据限制，并在若干元素上显示了标签细节。这里的示例表明，杜鹃花偏好温和气候与全荫环境。

本体定义元模型（ODM），v1.1　183

===== [原文第 198 页] =====

[图：owl:allValuesFrom 与 owl:hasValue 的数据属性限制，图见原文档]
图 14.33 - owl:allValuesFrom 与 owl:hasValue 的数据属性限制
与图 14.33 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:DatatypeProperty rdf:about="&re;prefersAmountOfLight">
<rdfs:label>prefers amount of light</rdfs:label>
<rdfs:range rdf:resource="&re;LightRequirement"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:DatatypeProperty>
<owl:DatatypeProperty rdf:about="&re;prefersTemperatureRange">
<rdfs:label>prefers temperature range</rdfs:label>
<rdfs:range rdf:resource="&re;ClimateZone"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:DatatypeProperty>
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersTemperatureRange"/>
<owl:allValuesFrom rdf:resource="&re;USDAModeratePlantHardinessZone"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersAmountOfLight"/>
<owl:hasValue rdf:datatype="&xsd;string">full shade</owl:hasValue>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
```

184　本体定义元模型（ODM），v1.1

===== [原文第 199 页] =====

```
</owl:Class>
<owl:Class rdf:about="&re;PlantType">
<rdfs:label>plant type</rdfs:label>
</owl:Class>
<rdfs:Datatype rdf:about="&re;ClimateZone">
<rdfs:label>climate zone</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;SunsetGardenZone"/>
<rdf:Description rdf:about="&re;USDAPlantHardinessZone"/>
</owl:unionOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;LightRequirement">
<rdfs:label>light need or requirement</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:oneOf>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">filtered sun</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">full shade</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">full sun</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">partial shade</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">partial sun</rdf:first>
<rdf:rest rdf:resource="&rdf;nil"/>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</owl:oneOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;SunsetGardenZone">
<rdfs:label>Sunset Garden Zone</rdfs:label>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;USDAModeratePlantHardinessZone">
<rdfs:label>USDA moderate plant hardiness zone</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:oneOf>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 6a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 6b</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
```

本体定义元模型（ODM），v1.1　185

===== [原文第 200 页] =====

```
<rdf:first rdf:datatype="&xsd;string">Zone 7a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 7b</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 8a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 8b</rdf:first>
<rdf:rest rdf:resource="&rdf;nil"/>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</owl:oneOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
```

OWL 2 提供了对数据范围作进一步细化的设施，如图 14.34 所示。该图包含使用常见模式的数据限制示例，并在若干元素上显示了标签细节。这里的示例表明，杜鹃花偏好温和气候与全荫环境。
[图：对 owl:someValuesFrom 使用细化数据范围的数据属性限制，图见原文档]
图 14.34 - 对 owl:someValuesFrom 使用细化数据范围的数据属性限制
与图 14.34 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasAverageLandscapeSize">
<rdfs:label>has average landscape size</rdfs:label>
<rdfs:range rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:ObjectProperty>
<owl:DatatypeProperty rdf:about="&re;growsToAverageHeight">
```

186　本体定义元模型（ODM），v1.1

===== [原文第 201 页] =====

```
<rdf:type rdf:resource="&owl;FunctionalProperty"/>
<rdfs:label>grows to an average height in feet</rdfs:label>
<rdfs:domain rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:range rdf:resource="&xsd;integer"/>
</owl:DatatypeProperty>
<owl:DatatypeProperty rdf:about="&re;growsToAverageWidth">
<rdf:type rdf:resource="&owl;FunctionalProperty"/>
<rdfs:label>grows to an average width in feet</rdfs:label>
<rdfs:domain rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:range rdf:resource="&xsd;integer"/>
</owl:DatatypeProperty>
<owl:Class rdf:about="&re;AverageAzaleaLandscapeSize">
<rdfs:label>average azalea landscape size</rdfs:label>
<rdfs:subClassOf rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:subClassOf>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<owl:Restriction>
<owl:onProperty rdf:resource="&re;growsToAverageHeight"/>
<owl:someValuesFrom>
<rdfs:Datatype>
<owl:onDatatype rdf:resource="&xsd;integer"/>
<owl:withRestrictions rdf:parseType="Collection">
<rdf:Description>
<xsd:minInclusive rdf:datatype="&xsd;integer">3</xsd:min-
Inclusive>
</rdf:Description>
<rdf:Description>
<xsd:maxInclusive rdf:datatype="&xsd;integer">5</xsd:max-
Inclusive>
</rdf:Description>
</owl:withRestrictions>
</rdfs:Datatype>
</owl:someValuesFrom>
</owl:Restriction>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;growsToAverageWidth"/>
<owl:someValuesFrom>
<rdfs:Datatype>
<owl:onDatatype rdf:resource="&xsd;integer"/>
<owl:withRestrictions rdf:parseType="Collection">
<rdf:Description>
<xsd:minInclusive rdf:datatype="&xsd;integer">4</xsd:min-
Inclusive>
</rdf:Description>
<rdf:Description>
<xsd:maxInclusive rdf:datatype="&xsd;integer">6</xsd:max-
Inclusive>
</rdf:Description>
</owl:withRestrictions>
</rdfs:Datatype>
</owl:someValuesFrom>
</owl:Restriction>
```

本体定义元模型（ODM），v1.1　187

===== [原文第 202 页] =====

```
</owl:intersectionOf>
</owl:Class>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;AverageLandscapeSize">
<rdfs:label>average landscape size</rdfs:label>
</owl:Class>
<owl:Class rdf:about="&re;Azalea">
<rdfs:label>azalea</rdfs:label>
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersTemperatureRange"/>
<owl:allValuesFrom rdf:resource="&re;USDAModeratePlantHardinessZone"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersAmountOfLight"/>
<owl:hasValue rdf:datatype="&xsd;string">full shade</owl:hasValue>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasAverageLandscapeSize"/>
<owl:allValuesFrom rdf:resource="&re;AverageAzaleaLandscapeSize"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;PlantType">
<rdfs:label>plant type</rdfs:label>
</owl:Class>
```

188　本体定义元模型（ODM），v1.1

===== [原文第 203 页] =====

请注意，"DatatypeRestriction" 的图形记法及其与 XML Schema 刻面（facet）配合表达数值数据范围的用法在 14.3.8 中规定。
14.3.5.4 owl:intersectionOf 类描述
描述
owl:intersectionOf 将一个类链接到一个类描述清单，所描述的是一个匿名类，其类外延恰好包含那些是清单中所有类描述之类外延成员的个体。«intersectionOf» 类似于逻辑合取。
构造型与基类
«intersectionOf»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 适用于具有共同子类型的各泛化。
[2] 凡是沿着施加了 «intersectionOf» 构造型的各泛化而成为每一个超类型实例的那些实例，都是该子类型的实例。
[3]（语义）该子类型的全部实例都是所有这些超类型的实例。
图形表示
在各泛化线之间画带构造型标签的虚线，如图 14.35 所示。

```
<<owlClass>>               <<owlClass>>
Person                     Tall Thing
<<intersectionOf>> - - - - - - - - - - - - - - - - - - -
<<owlClass>>
Tall Person
```

图 14.35 - 使用 owl:intersectionOf 的示例
该构造型基于 UML::Generalization 而非 UML::Class，因此可以存在并非由该交所要求的其他超类型。此处禁止使用 UML::GeneralizationSet，因为它要求单一超类型——其语义指向的是各子类型的实例，而非各超类型。

本体定义元模型（ODM），v1.1　189

===== [原文第 204 页] =====

14.3.5.5 owl:unionOf 类描述
描述
owl:unionOf 将一个类链接到一个类描述清单，所描述的是一个匿名类，其类外延包含至少出现在清单中某一个类描述之类外延中的那些个体。owl:unionOf 类似于逻辑析取。
构造型与基类
无需构造型。使用 isCovering = true 的 UML::GeneralizationSet，如图 14.36 所示。为与其他类描述保持一致，厂商也可以选择定义一个 UML::Constraint 的 «unionOf» 构造型，应用于 UML::Generalization（类似于上文的交）。
父构造型
无。
属性
无。
约束
[1]（语义）该超类型的全部实例都是至少某一个子类型的实例。
图形表示
在各泛化线之间画以"{complete}"标注的虚线。

```
<<owlClass>>
Gender
{ complete } - - - - - - - - - - - - - - - - - - - - - - - - -
<<owlClass>>               <<owlClass>>
Male                       Female
```

图 14.36 - 使用 owl:unionOf 的示例
14.3.5.6 owl:complementOf 类描述
描述
owl:complementOf 将一个类链接到恰好的另一个类，并描述这样一个类：其外延恰好包含那些不属于另一个类外延的个体。owl:complementOf 类似于逻辑否定：其类外延由那些并非补类外延成员的个体构成。
190　本体定义元模型（ODM），v1.1

===== [原文第 205 页] =====

构造型与基类
«complementOf»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 适用于恰好在两个类之间的约束。
[2]（语义）所有实例（owl:Thing 的实例）恰好是这两个类之一的实例。
图形表示
在两个类之间画带构造型标签的虚线。箭头应当用在将于 XML 语法中承载 owl:complementOf 的那个类的对侧（因为按定义，所有 RDF、RDF Schema 与 OWL 图都是单向的）。在本体内部可以使用去掉箭头的简写表示，但此时生成的 XML 应当产生两个 owl:complementOf 实例——对应这一双向约束的每一"侧"各一个。

```
<<owlClass>>   <<complementOf>>   <<owlClass>>
Human Being    NonHuman
```

图 14.37 - 使用 owl:complementOf 的示例
14.3.5.7 owl:disjointWith 类公理
描述
owl:disjointWith 是一个内建 OWL 属性，以类描述为定义域和值域。每个 owl:disjointWith 语句断言：所涉及的两个类描述的类外延没有共同的个体。一个类公理也可以包含（多个）owl:disjointWith 语句。与带 rdfs:subClassOf 的公理一样，声明两个类不相交是一种部分定义：它对该类施加的是一个必要但非充分的条件。
构造型与基类
«disjointWith»，基类为 UML::Constraint；或者使用不加构造型的、不相交的 UML 泛化。
父构造型
无。
属性
无。
约束
[1] 仅适用于类之间的约束。

本体定义元模型（ODM），v1.1　191

===== [原文第 206 页] =====

[2]（语义）一个个体只能是参与某个特定不相交类集合的某一个类的成员。
图形表示
在两个类之间画带构造型标签的虚线。箭头应当用在将于 XML 语法中承载 «disjointWith» 的那个类的对侧（因为按定义，所有 RDF、RDF Schema 与 OWL 图都是单向的）。在本体内部可以使用去掉箭头的简写表示，但此时生成的 XML 应当产生两个 «disjointWith» 实例——对应这一双向约束的每一"侧"各一个。

```
<<owlClass>>               <<owlClass>>
        <<disjointWith>>
Male                       Female
```

图 14.38 - 使用 owl:disjointWith 的示例
当同一个 «disjointWith» 类公理有多个参与者时，应使用带构造型标签及指向多个类的虚线的约束注记，如图 14.39 所示。

```
        <<disjointWith>>
<<owlClass>>   <<owlClass>>   <<owlClass>>
Star           Planet         Comet
```

图 14.39 - 有多个参与者时使用 owl:disjointWith 的示例
另一种做法是：当这些类具有共同的超类型时，使用 isDisjoint = true 的 UML::GeneralizationSet。其表示为在各泛化线之间画以"{disjoint}"标注的虚线。

```
<<owlClass>>
CelestialBody
{ disjoint } - - - - - - - - - - - - - - - - - - - - - - - -
<<owlClass>>   <<owlClass>>   <<owlClass>>
Star           Planet         Comet
```

图 14.40 - 有共同超类型时使用 owl:disjointWith 的示例
192　本体定义元模型（ODM），v1.1

===== [原文第 207 页] =====

14.3.5.8 owl:equivalentClass 类公理

描述

owl:equivalentClass 是一个内建属性，用于把一个类描述链接到另一个类描述。此类公理的含义是：所涉及的两个类描述具有相同的类外延（即两个类外延恰好包含同一个个体集合）。一个类公理可以包含（多条）owl:equivalentClass 语句。

构造型与基类

«equivalentClass»，基类为 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于类之间的约束。

[2] （语义）这些类恰好拥有相同的实例。

图形表示

两个类之间的虚线，附构造型标签。箭头应置于将在 XML 语法中拥有 owl:equivalentClass 的类的对侧。在一个本体内部可以采用省略箭头的简写记法，但此时 XML 生成应产生两个 «equivalentClass» 实例——双向约束的每一"侧"各对应一个。

[图：owl:equivalentClass 使用示例，图见原文档]

图 14.41 - owl:equivalentClass 使用示例

此外，在给定本体内部，如果工具支持这种循环定义（即类 a 泛化类 b，反之亦然），也可以使用两个 UML::Generalization。

当同一个 «equivalentClass» 类公理有多个参与方时，应使用带构造型标签的约束注记并以虚线连向不止一个类，做法类似于 «disjointWith» 所用的示例。

14.3.6 属性

OWL 区分两大类属性：

- 对象属性把个体与个体链接起来。

- 数据属性把个体与数据值链接起来。

本体定义元模型（ODM），v1.1　193

===== [原文第 208 页] =====

注：OWL 还有注释属性（owl:AnnotationProperty）与本体属性（owl:OntologyProperty）的概念。

属性公理定义属性的特征。最简形式的属性公理只定义一个属性的存在。通常，属性公理还会定义属性的附加特征。OWL 为属性公理支持以下构造：

- RDF Schema 构造：rdfs:subPropertyOf、rdfs:domain 与 rdfs:range

- 与其他属性的关系：owl:equivalentProperty 与 owl:inverseOf

- 全局基数限制：owl:FunctionalProperty 与 owl:InverseFunctionalProperty

- 逻辑属性特征：owl:AsymmetricProperty、owl:IrreflexiveProperty、owl:ReflexiveProperty、owl:SymmetricProperty 与 owl:TransitiveProperty

相关的 RDF Schema 概念已在 14.2.7 中定义；全局基数限制与逻辑属性特征表示为 «owlProperty» 或 «objectProperty» 上的 UML 属性，如下所示。

14.3.6.1 owl:DatatypeProperty

描述

数据属性被定义为内建 OWL 类 owl:DatatypeProperty 的实例。内建类 owl:DatatypeProperty 是内建类 rdf:Property 的子类。

注：在 OWL Full 中，对象属性与数据属性并不不相交。由于数据值可以被当作个体，数据属性实际上是对象属性的子类。在 OWL Full 中，owl:ObjectProperty 等价于 rdf:Property。在实践中，这主要对 owl:InverseFunctionalProperty 的使用产生影响。

构造型与基类

«datatypeProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«owlProperty»。

属性

无。

约束

[1] （语义）由 «datatypeProperty» 施加构造型的属性，其取值必须是：能够表示为由 «rdfsLiteral» 施加构造型的 UML::LiteralString 的字符串；对应于由 «dataRange» 施加构造型的 UML::Enumeration 所表示的枚举字面量的取值；或者是由 «rdfsDatatype» 施加构造型的 UML::Class 的实例（即 XML Schema 数据类型之一或某个内建数据类型）。

14.3.6.2 OWL 中的对象属性

描述

对象属性被定义为内建 OWL 类 owl:ObjectProperty 的实例。内建类 owl:ObjectProperty 是内建类 rdf:Property 的子类。

194　本体定义元模型（ODM），v1.1

===== [原文第 209 页] =====

如果一个属性被声明为逆函数性的，那么属性语句的宾语就唯一地确定主语（某个个体）。更形式化地说，如果我们声明 P 是一个 owl:InverseFunctionalProperty，那么这就断言：值 y 只能作为单个实例 x 的 P 的值，即不可能存在两个不同的实例 x₁ 与 x₂，使得 (x₁, y) 与 (x₂, y) 二者都是 P 的实例。更多细节见 [OWL Reference] 的 4.3.2 节，包括对全局基数限制概念的说明，以及在关系数据库语境下使用 owl:InverseFunctionalProperty 表示键的做法。

对称属性是这样一种属性：如果 (x, y) 是 P 的实例，那么 (y, x) 也是 P 的实例。

当把属性 P 定义为传递属性时，其含义是：如果 (x, y) 是 P 的实例，并且 (y, z) 也是 P 的实例，那么我们可以推出 (x, z) 也是 P 的实例。

构造型与基类

«objectProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«owlProperty»。

属性

- isInverseFunctional: Boolean [0..1]——为真时，表示该属性是逆函数性的。

- isSymmetric: Boolean [0..1]——为真时，表示该属性是对称的。

- isTransitive: Boolean [0..1]——为真时，表示该属性是传递的。

- isAsymmetric: Boolean [0..1]——为真时，表示该属性是非对称的。

- isIrreflexive: Boolean [0..1]——为真时，表示该属性是反自反的。

- isReflexive: Boolean [0..1]——为真时，表示该属性是自反的。

约束

[1] 由 «objectProperty» 施加构造型的属性，其类型必须是由 «owlClass» 施加构造型的 UML::Class。

[2] isAsymmetric、isInverseFunctional、isIrreflexive、isReflexive、isSymmetric 与 isTransitive 这些属性仅适用于由 «objectProperty» 施加构造型的属性。

[3] isSymmetric 置为真的属性，其类型必须与定义该属性的类相同。

[4] 在 OWL DL 中，对 isTransitive 置为真的属性，不能声明任何局部或全局基数限制，也不能对其任何超属性、其逆属性或其逆属性的任何超属性声明此类限制。

14.3.6.3 owl:Property

描述

在元模型中定义并在此于档案中重定义的 owl:Property 概念是一个抽象类。

函数性属性是这样一种属性：对每个实例 x，它只能有一个（唯一的）值 y，即不可能存在两个不同的值 y₁ 与 y₂，使得 (x, y₁) 与 (x, y₂) 二者都是该属性的实例。对象属性与数据属性都可以声明为"函数性的"，因此我们在 owl:Property 层引入这一特征。

本体定义元模型（ODM），v1.1　195

===== [原文第 210 页] =====

构造型与基类

«owlProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«rdfProperty»。

属性

- isDeprecated: Boolean [0..1]——表示某个属性定义已被弃用。

- isFunctional: Boolean [0..1]——为真时，表示该属性是函数性的。

约束

[1] isFunctional 属性仅适用于由 «owlProperty»、«objectProperty» 或 «datatypeProperty» 施加构造型的属性。

14.3.6.4 owl:equivalentProperty 关系

描述

owl:equivalentProperty 可用于陈述两个属性具有相同的属性外延。在语法上，owl:equivalentProperty 是一个内建 OWL 属性，其定义域与值域均为 rdf:Property。

注：属性等价不同于属性相等。等价的属性拥有相同的"值"（即相同的属性外延），但可以具有不同的内涵意义（即指称不同的概念）。属性相等应当用 owl:sameAs 构造来表达。由于这要求把属性当作个体对待，此类公理仅在 OWL Full 中被允许。

构造型与基类

«equivalentProperty» 构造型，作用于由 «rdfProperty»、«owlProperty»、«objectProperty» 或 «datatypeProperty» 施加构造型的类之间的 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于施加了 «rdfGlobal» 的属性之间的约束，或适用于属性在其引入之处所在的类上的约束。

[2] （语义）等价属性的实例（属性外延，即元组的集合）相同。

图形表示

两个关联类之间的虚线，附构造型标签。箭头应置于将在 XML 语法中拥有 «equivalentProperty» 的关联类的对侧。在一个本体内部可以采用省略箭头的简写记法，但 XML 生成应产生两个 «equivalentProperty» 实例——双向约束的每一"侧"各对应一个。

196　本体定义元模型（ODM），v1.1

===== [原文第 211 页] =====

当同一个 «equivalentProperty» 关系有多个参与方时，应使用带构造型标签的约束注记并以虚线连向代表属性的多个关联类，做法类似于 «disjointWith» 的示例。

14.3.6.5 owl:inverseOf 关系

描述

OWL 属性具有方向，从定义域指向值域。实践中，人们常常发现双向定义关系很有用：人拥有汽车，汽车被人拥有。owl:inverseOf 可用来定义属性之间的这种逆关系。

在语法上，owl:inverseOf 是一个内建 OWL 属性，其定义域与值域均为 owl:ObjectProperty。形如 P1 owl:inverseOf P2 的 OWL 公理断言：对 P1 的属性外延中的每一对 (x, y)，在 P2 的属性外延中都存在一对 (y, x)，反之亦然。因此，owl:inverseOf 是一个对称属性。

构造型与基类

«inverseOf»，基类为 UML::Association；或者使用不带构造型的双向关联。

父构造型

无。

属性

无。

约束

[1] 仅适用于施加了 «rdfGlobal» 的关联，或适用于属性在其引入之时所在的类上的关联。

[2] 仅适用于二元单向关联。

[3] （UML）一个属性不能是它自身的逆（此时应使用 isSymmetric 属性）。

图形表示

我们描述在 UML 中建模/表示逆属性的若干选项。

A. 第一种是使用以属性为端点的简单关联，即类之间的连线，属性标注在最靠近其值域的一端，例如图 14.42 所示。

[图：使用 owl:inverseOf 的双向表示，图见原文档]

图 14.42 - 使用 owl:inverseOf 的双向表示

若采用此方法，则需满足附加约束：

[4] （UML）一个属性至多有一个逆。

本体定义元模型（ODM），v1.1　197

===== [原文第 212 页] =====

B. 或者，可以对二元单向关联使用关联类之间的 UML::Constraint 的 «inverseOf» 构造型，如图 14.43 所示。箭头应置于将在 XML 语法中拥有 owl:inverseOf 的关联类的对侧。在一个本体内部可以采用省略箭头的简写记法，但 XML 生成应产生两个 «inverseOf» 实例——双向约束的每一"侧"各对应一个。

[图：关联类之间使用 owl:inverseOf，图见原文档]

图 14.43 - 关联类之间使用 owl:inverseOf

C. 第三种记法选项是对 UML::Property 施加构造型 «inverse»，该构造型带有一个属性：

OF，类型为 UML::Property

采用与 14.3.5.3 中处理 owl:someValuesFrom 与 owl:hasValue 相类似的表示方式，在属性名之前标注："«inverse» {of = <property-name>, <property-name>}"。

若采用此方法，则需满足附加约束：

[5] OF 属性的值必须引用施加了 «rdfGlobal» 的属性，或引用属性在其被引入之时所在的类上的属性。

14.3.6.6 surrogateObjectProperty

描述

替代对象属性是 OWL 对象属性的"替身"，类似于 14.2.7.3 中定义的 RDF 替代。与 RDF 的情形一样，OWL 替代适用于这样的图：人们希望在其中展示属性之间的关系，而不把"所有相关的累赘物"（例如定义域类和值域类）拖到这些图上。替代有用的例子包括属性层次结构、复杂限制与属性链。

构造型与基类

«surrogateObjectProperty»，基类为 UML::Class。

父构造型

«surrogateProperty»。

198　本体定义元模型（ODM），v1.1

===== [原文第 213 页] =====

属性

无。

约束

[1] 替代对象属性只能为代表相应 OWL 基础对象属性的既有 UML 属性、关联或关联类来定义。

[2] 必须存在一个由 «surrogateFor» 施加构造型的依赖，把替代与其基础属性定义链接起来。

图形记法

图 14.44 给出了为 hasCode 属性定义替代的一个示例，它表示术语集开发中常用的一个模式。

[图：替代对象属性定义，图见原文档]

图 14.44 - 替代对象属性定义

该替代属性可用于简化其他属性/限制定义的图，如图 14.45 所示。

本体定义元模型（ODM），v1.1　199

===== [原文第 214 页] =====

[图：替代对象属性使用示例，图见原文档]

图 14.45 - 替代对象属性使用示例

14.3.6.7 surrogateDatatypeProperty

描述

替代数据属性是 OWL 数据属性的"替身"，类似于 RDF 替代与 OWL 对象属性替代。

构造型与基类

«surrogateDatatypeProperty»，基类为 UML::Class。

父构造型

«surrogateProperty»。

属性

无。

约束

[1] 替代数据属性只能为代表相应 OWL 基础数据属性的既有 UML 属性、关联或关联类来定义。

[2] 必须存在一个由 «surrogateFor» 施加构造型的依赖，把替代与其基础属性定义链接起来。

14.3.7 个体

个体用个体公理（也称为"事实"）来定义。其中包括：

- 关于个体类成员关系与属性值的事实

- 关于个体同一性的事实

200　本体定义元模型（ODM），v1.1
===== [原文第 215 页] =====

许多语言都有所谓的"唯一名"假设：不同的名字指称世界中的不同事物。在万维网上，这样的假设不可能成立。例如，同一个人可以用许多不同的方式（即用不同的 IRI）来指称。

OWL 提供三种构造来陈述关于个体同一性的事实：

- owl:sameAs 用于陈述两个 IRI 指称同一个个体。

- owl:differentFrom 用于陈述两个 IRI 指称不同的个体。

- owl:AllDifferent 提供一种惯用法，用于陈述一个个体列表中的所有个体两两不同。

14.3.7.1 个体的类成员关系与属性值

描述

许多事实通常是这样的语句：它们指出个体的类成员关系以及个体的属性值。个体公理未必一定是关于命名个体的：它们也可以涉及匿名个体。

构造型与基类

«owlIndividual»，基类为 UML::InstanceSpecification，并以拥有该个体所需属性的那个类为其类型。该类可以由 «singleton» 施加构造型，以表明它是为某个特定个体而设的（脚注 5）。由 «singleton» 施加构造型的类不会被翻译成 OWL，其属性在 OWL 中表现为该个体的属性。

父构造型

无。

属性

无。

约束

[1] 由 «singleton» 施加构造型的类各自恰好有一个实例。

[2] 由 «owlIndividual» 施加构造型的实例规格只有一个值，即它指定单个个体。

图形表示

实例规格使用与类相同的符号，但其名称带下划线，并以冒号分隔实例名与类名。单例类可以是匿名的、在表示中被省略，并由工具生成。匿名类的实例在冒号之后不显示任何内容。

14.3.7.2 owl:sameAs 关系

描述

owl:sameAs 把一个个体链接到另一个个体，表明两个 IRI 实际上指称同一个事物：这两个个体具有相同的"同一性"。owl:sameAs 语句常用于定义本体之间的映射。此外，在 OWL Full 中（类可以被当作（元）类的实例），owl:sameAs 可用于定义类的相等，从而表明两个概念具有相同的内涵意义。

（脚注 5：UML 支持不带类的个体以及这类个体上的属性，供选择支持这一点的工具使用。）

本体定义元模型（ODM），v1.1　201

===== [原文第 216 页] =====

构造型与基类

«sameAs»，基类为 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于实例规格之间的约束；若建模 OWL Full，则也可用于实例之间或类之间的约束。

图形表示

两个实例（或类）之间的虚线，附构造型标签。可在将在 XML 语法中拥有 «sameAs» 的实例（或类）的对侧使用箭头。

[图：在实例之间使用 owl:sameAs，图见原文档]

图 14.46 - 在实例之间使用 owl:sameAs

使用带构造型标签的约束注记并以虚线连向不止一个实例（或类——翻译为多条 «sameAs» 语句）。

[图：在实例之间使用 owl:sameAs，图见原文档]

图 14.47 - 在实例之间使用 owl:sameAs

14.3.7.3 owl:differentFrom 关系

描述

内建的 owl:differentFrom 属性把一个个体链接到另一个个体，表明两个 IRI 指称不同的个体。

构造型与基类

«differentFrom»，基类为 UML::Constraint。

202　本体定义元模型（ODM），v1.1

===== [原文第 217 页] =====

父构造型

无。

属性

无。

约束

[1] 仅适用于实例规格之间的约束。

图形表示

两个实例之间的虚线，附构造型标签。可在将在 XML 语法中拥有 «differentFrom» 的实例的对侧使用箭头。

[图：在实例之间使用 owl:differentFrom，图见原文档]

图 14.48 - 在实例之间使用 owl:differentFrom

使用带构造型标签的约束注记并以虚线连向不止一个实例（翻译为多条 «differentFrom» 语句）。

[图：在实例之间使用 owl:differentFrom，图见原文档]

图 14.49 - 在实例之间使用 owl:differentFrom

14.3.7.4 owl:AllDifferent 构造

描述

对于唯一名假设成立的那些本体，使用 owl:differentFrom 很可能导致大量语句，因为所有个体都必须被声明为两两不相交。针对这类情形，OWL 以 owl:AllDifferent 的形式提供了一种特殊惯用法。owl:AllDifferent 是一个特殊的内建 OWL 类，为它定义了属性 owl:distinctMembers，该属性把 owl:AllDifferent 的一个实例链接到一个个体列表。这种语句的预期含义是：列表中的所有个体都彼此不同。

构造型与基类

«allDifferent»，基类为 UML::Constraint。

父构造型

无。

本体定义元模型（ODM），v1.1　203

===== [原文第 218 页] =====

属性

无。

约束

[1] 仅适用于实例规格之间的约束。

图形表示

使用带构造型标签的约束注记并以虚线连向不止一个实例。

[图：在实例之间使用 owl:AllDifferent，图见原文档]

图 14.50 - 在实例之间使用 owl:AllDifferent

14.3.7.5 个体属性值

描述

在 RDF、RDF Schema 与 OWL 中，个体的属性实质上是通过三元组（或语句）来访问的，其中个体是三元组的主语。在本档案中，虽然我们可选地提供了对三元组各元素、以标识出主语的方式的显式访问，但我们也提供了一种从 UML 视角看更直观的表示。

构造型与基类

不使用构造型，用 UML::Slot 表示个体上的属性。

父构造型

无。

属性

无。

约束

[1] 值必须符合该属性上的约束，例如类型与多重性。

图形表示

在实例中属性条目的末尾、等号之后给出值。

14.3.8 数据类型与数据范围

OWL 2 本体可以引用诸如字符串或整数之类的数据值。与 UML 中的数据类型类似，这些种类的值都称为数据类型。每个数据类型由一个 IRI 标识，并由以下成分定义：

204　本体定义元模型（ODM），v1.1

===== [原文第 219 页] =====

- 值空间是该数据类型的取值集合。值空间的元素称为数据值。

- 词法空间是可用于指称数据值的字符串集合。词法空间的每个成员称为一个词法形式，它被映射到某个特定的数据值。

- 刻面空间是形如 (F, v) 的对组成的集合，其中 F 是称为约束刻面的 IRI，v 是称为约束值的任意数据值。每个这样的对被映射到该数据类型值空间的一个子集。

诸如 xsd:string 或 xsd:integer 这样的数据类型，以及诸如 "1"^^xsd:integer 这样的字面量，都可用于表达数据范围——即字面量元组的集合，其中仅由一个字面量构成的元组由该字面量本身标识。数据范围可用作数据属性的值域，或用于对数据属性的限制。图 14.51 描绘了 OWL 档案中可用于支持数据类型与数据范围的一组构造型。

本体定义元模型（ODM），v1.1　205

===== [原文第 220 页] =====

[图：数据类型与数据范围，图见原文档]

图 14.51　数据类型与数据范围

206　本体定义元模型（ODM），v1.1

===== [原文第 221 页] =====

OWL 使用 RDF 数据类型化机制，它提供了一种引用 XML Schema 数据类型的方法。数据值是 RDF Schema 类 rdfs:Literal 的实例。数据类型是类 rdfs:Datatype 的实例。

RDF Semantics 文档推荐使用内建 XML Schema 数据类型的一个子集。OWL DL 中允许使用的 XML Schema 数据类型集合在附录 A 提供的模型库中给出。

14.3.8.1 数据类型定义

描述

数据类型定义把一个自定义数据类型与其数据范围关联起来。这提供了一种为自定义数据范围命名的机制，其中该依赖的源是一个 «rdfsDatatype»，目标可以是另一个 «rdfsDatatype» 或 «DataRange»。

构造型与基类

«hasDataRange»，基类为 UML::Dependency。

父构造型

无。

属性

无。

约束

无。

14.3.8.2 数据范围

描述

数据范围可直接用作数据属性的值域，或用于对数据属性的限制。此构造型的一些特化提供了对数据范围的标准集合论运算；在逻辑语言中，它们通常分别称为合取、析取与否定。它们还提供了用于枚举字面量以及通过约束刻面对数据类型的值空间施加限制的设施。

注意，配合数据范围使用所需的一些构造型已在 14.3.5 中定义，为方便起见在图 14.51 中重复给出。

构造型与基类

«DataRange»，基类为 UML::Datatype。

父构造型

无。

属性

无。

本体定义元模型（ODM），v1.1　207

===== [原文第 222 页] =====

约束

无。

14.3.8.3 补数据范围

描述

补数据范围包含未包含在其补集中的所有字面量元组（即它表示逻辑补，用于有效地支持否定）。在 UML 图中，此 «ComplementDatatype» 与其补数据范围之间的关系通过由 «complementOf» 施加构造型的依赖来表示。

构造型与基类

«ComplementDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.4 数据类型刻面

描述

作为使用 «DatatypeRestriction» 上的属性来表示数据类型刻面的一种替代，ODM 提供了一组可选的构造型，可用于把显式建模的刻面值（«literal»）链接到该限制。它们的定义与 14.3.8.5 中在 «DatatypeRestriction» 上定义的等价属性所给出的定义相对应。

构造型与基类

«datatypeFacet»，抽象构造型，基类为 UML::Dependency。

«langRange»、«length»、«maxExclusive»、«maxInclusive»、«maxLength»、«minExclusive»、«minInclusive»、«minLength»、«pattern»，基类均为 UML::Dependency，父构造型均为 «datatypeFacet»。

父构造型

«datatypeFacet» 无父构造型，其余构造型以 «datatypeFacet» 为父。

属性

无。

约束

无。

208　本体定义元模型（ODM），v1.1
===== [原文第 223 页] =====

14.3.8.5 数据类型限制

描述

数据类型限制由一个数据类型和 n 对刻面及相应的刻面值组成。所得到的数据范围是一元的，它是按照所有刻面对的语义（多个刻面对按合取解释）对该数据类型的值空间加以限制而获得的。依照 XML Schema 规范，约束刻面必须与该数据类型相适配。

在本档案中，对限制上的数据类型刻面建模采取两种方法：(1) 使用下文给出的属性；或 (2) 创建指定刻面值的字面量，并按本小节后面的规定通过依赖把这些字面量链接到数据类型限制。图 14.34 给出了如何使用构造型上的属性构造数据类型限制的示例。

构造型与基类

«DatatypeRestriction»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

- langRange: String [0..1]——OWL 2 规范中规定的基本语言范围（作用于字符串数据类型）

- length: String [0..1]——精确字符串长度

- maxExclusive: String [0..1]——最大开区间值（作用于数值数据类型）

- maxInclusive: String [0..1]——最大闭区间值（作用于数值数据类型）

- maxLength: String [0..1]——最大字符串长度

- minExclusive: String [0..1]——最小开区间值（作用于数值数据类型）

- minInclusive: String [0..1]——最小闭区间值（作用于数值数据类型）

- minLength: String [0..1]——最小字符串长度

- pattern: String [0..1]——约束字符串数据类型的模式表达式

约束

无。

14.3.8.6 字面量枚举

描述

字面量枚举恰好包含显式指定的那些字面量。在 UML 中，被枚举的字面量被指定为 UML 实例规格或由 «literal» 施加构造型的字面量字符串，并通过由 «oneOf» 施加构造型的依赖链接到 DataEnumeration。

注意，这里没有使用枚举字面量，原因在于它们在 UML 中的语义与 OWL 中的预期用法不同，部分原因在于难以为它们提供替代的图形记法（即配合 «oneOf» 构造型使用，还是作为枚举使用），也难以在单个枚举的语境下管理大量字面量。

本体定义元模型（ODM），v1.1　209

===== [原文第 224 页] =====

构造型与基类

«DataEnumeration»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.7 交数据范围

描述

交数据范围包含同时包含在交集中各数据范围里的所有字面量对。在 UML 中，这些对本身被指定为数据范围，并通过由 «intersectionOf» 施加构造型的依赖链接到 «IntersectionDatatype»。

构造型与基类

«IntersectionDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.8 并数据范围

描述

并数据范围包含至少包含在并集中某一个数据范围里的所有字面量元组。在 UML 中，这些对被指定为数据范围，并通过由 «unionOf» 施加构造型的依赖链接到 «UnionDatatype»。

构造型与基类

«UnionDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

210　本体定义元模型（ODM），v1.1

===== [原文第 225 页] =====

属性

无。

约束

无。

本体定义元模型（ODM），v1.1　211

===== [原文第 226 页] =====

212　本体定义元模型（ODM），v1.1

===== [原文第 227 页] =====

15 主题图档案

15.1 总则

本章定义一个 UML2 档案，以支持在主题图建模中使用 UML 记法。

注意，主题图的结构与 UML 差别很大，这使得该档案在一定程度上会产生误导。UML 规定了一种类结构，其实例由一个通用的实例模型来指定。主题图构造则大多处于个体层级，在有些情形下通过类型关联汇聚成类。

特别地，构造型 Topic 扩展了 UML Class。Class 的实例本身是一个类，而 TM 元模型中 Topic 的实例一般不是类，尽管某些 Topic 的实例充当其他实例的类型。该档案只对作为类型的那些 Topic 实例建模。

此外，构造型 Association 扩展了 UML Association。UML Association 的实例指定一个元组的集合，而 TM Association 的实例指定特定的 Topic 个体实例之间的一条特定链接。不过，TM Association 会链接到一个充当其类型的 Topic 实例。因此该构造型所建模的是作为该 TM Association 之类型的那个 Topic 实例。

15.2 构造型

15.2.1 主题图

主题图（Topic Map）构造型定义为对 UML Package 基元类的扩展，如图 15.1 所示。

[图：主题图构造型，图见原文档]

图 15.1 - 主题图构造型

把此构造型应用于一个包，要求包内所含的 UML 构造按照本档案定义来解释。

标记值

- itemIdentifiers——用于指定主题图的存储位置，它必须是 URI 字符串。

15.2.2 主题

主题（Topic）构造型扩展 UML Class 元类，如图 15.2 所示。应用该构造型表明：该 UML Class 被解释为一个主题，该主题已被声明为一个类型，并以其他主题实例作为其实例。

本体定义元模型（ODM），v1.1　213

===== [原文第 228 页] =====

[图：主题构造型，图见原文档]

图 15.2 - 主题构造型

标记值

- subjectIdentifiers——用于引用该主题的 subjectIdentifier，它必须是 URI 字符串。

- subjectLocators——用于引用该主题的 subjectLocator，它必须是 URI 字符串。

- itemIdentifiers——用于指定主题图的存储位置，它必须是 URI 字符串。

15.2.3 关联

关联（Association）构造型扩展 UML Association 元类，如图 15.3 所示。应用该构造型表明：该 UML Association 被解释为主题图关联。二元关联与 n 元关联均受支持。

注意，主题图关联构造是一个个体层级概念。该构造型表示的是作为一组关联实例之类型的主题。UML 中的一个关联包含一组端点，这些端点是带有相关类型的 Property 实例。因此，主题图关联的每个实例都必须关联到 AssociationRole 实例的相同模式，这些 AssociationRole 实例以相同的对应 Topic 实例为类型，并与 UML 关联端属性相对应。此外，链接到某一 AssociationRole 的每个 Topic 实例，都必须与对应于相应 UML 属性之 UML 类型的那个 Topic 实例处于类型—实例关系之中。

[图：关联构造型，图见原文档]

图 15.3 - 关联构造型

标记值

- itemIdentifiers——用于指定该关联的存储位置，它必须是 URI 字符串。

15.2.4 特征

抽象类特征（Characteristic）既不是来自 [TMDM] 的概念，也没有在 ODM 主题图元模型中使用。它在此用于定义一组共享的构造型，这些构造型扩展 UML Properties 元类，如图 15.4 所示。扩展特征的所有元类都是个体层级概念，因此这些构造型都表示这样的主题：它们或者是实例集合的类型，或者是实例集合的范围。

标记值

- name——用于指定该特征的名称。必须是字符串，可以是 URI。

- datatype——用于指定该特征的数据类型。必须是字符串。

- value——用于指定该特征的值。必须是字符串。

214　本体定义元模型（ODM），v1.1

===== [原文第 229 页] =====

[图：特征构造型，图见原文档]

图 15.4 - 特征构造型

关联角色（AssociationRole）

AssociationRole 构造型用于指明某个 UML 关联的自有端属性是一个主题图关联角色。所属的 UML 关联必须应用关联（Association）构造型。该构造型表示的是作为一组关联角色实例之类型的主题实例。

出现项（Occurrence）

出现项（Occurrence）构造型可应用于 UML 属性或 UML 关联自有端属性。此属性的值被解释为主题图出现项的值。该属性本身表示的是作为出现项实例集合之类型的主题。

主题名（TopicName）

主题名（TopicName）构造型可应用于字符数组或字符串类型的属性，以表明该属性的值表示主题名。该属性本身表示的是作为主题名实例集合之类型的主题。施加了主题名构造型的属性可以带有标记值 'variant' 的多个取值，用以指明与该主题名相关联的一组变体构造型属性。

变体（Variant）

变体（Variant）构造型可应用于任何 UML 属性（包括属性与关联端），以表明这些值表示变体。该属性本身表示的是作为变体实例集合之范围的主题。变体构造型属性必须带有标记值 'parent'，把该变体链接到一个父主题名。

15.3 抽象基类

该档案中定义了若干抽象基元类。其目的是为若干构造型元类定义共享的标记值。

本体定义元模型（ODM），v1.1　215

===== [原文第 230 页] =====

15.3.1 TopicMapElement

档案中的所有构造型都是 TopicMapElement 抽象基类的特化，如图 15.5 所示。该类为所有档案构造型提供 'itemIdentifiers' 标记值。

[图：TopicMapElement 构造型，图见原文档]

图 15.5 - TopicMapElement 构造型

标记值

- itemIdentifiers——用于可选地为施加了构造型的元素提供一个应用特定的唯一标识符；它必须是 URI 字符串。

15.3.2 范围化元素

档案化模型中的某些施加了构造型的元素（如图 15.6 所示）可以带有 'scope' 标记值，用于定义该范围化元素在何时适用。

[图：ScopedElement 构造型，图见原文档]

图 15.6 - ScopedElement 构造型

标记值
- scope——一组指向施加了主题（Topic）构造型的元素的引用，这些元素定义了该元素的范围。

15.3.3 TypedElement

档案化模型中的某些施加了构造型的元素（如图 15.7 所示）可以带有 'type' 标记值。此值引用一个施加了主题构造型的类，该类定义了所属元素的一般性质。

216　本体定义元模型（ODM），v1.1

===== [原文第 231 页] =====

```
TypedElement
type : Topic
<<stereotype>> <<stereotype>> <<stereotype>> <<stereotype>>
Association AssociationRole Occurrence TopicName
```

图 15.7 - TypedElement 构造型

标记值

- type——指向一个施加了主题构造型的元素的引用，该元素是此元素的类型。

15.4 示例

图 15.8 展示了一个应用于如下简单 UML 模型的档案示例：

- 私家车（Personal Car）是一种汽车（Car），汽车可以被人（Person）拥有。

- 汽车是一种车辆（Vehicle），车辆可以有颜色（Color）。

- 卡尔（Carl）是一个人，拥有一辆红色的私家车和一辆蓝色的私家车。

本体定义元模型（ODM），v1.1　217

===== [原文第 232 页] =====

[图：示例档案，图见原文档]

图 15.8 - 示例档案

218　本体定义元模型（ODM），v1.1

===== [原文第 233 页] =====

16 主题图到 OWL 的映射

16.1 概述

本章及 ODM 其余各映射章中的映射都用 QVT [MOF QVT] 的 Relations 语言表达。附录 H（MOF QVT：简明教程）给出了该系统的一个简明教程。

本章中的映射是依据 W3C 语义网最佳实践与部署工作组的工作进展论文 [RDF/TM] 而言的语义映射，并在可能之处遵循该论文的建议。目前已计划发布一份工作组纪要或推荐标准，这可能要求在定稿（Finalization）期间对这些映射进行修订。

注意，[RDF/TM] 中的建议所基于的主题图数据模型版本早于 ODM 所采用的版本。较新的版本有许多变化。此外，[RDF/TM] 中提到的映射都是到 RDF 的映射，而 ODM 中的映射是到 OWL Full 的映射。

主题图与 OWL 之间存在显著的结构失配，ODM 的 OWL 元模型至少部分地调解了这种失配。在主题图中，与 UML 中一样，所有对象都包含在打包结构之中；主题图中的打包结构就是元类 TopicMap。在 OWL 中，所有对象都是元类 RDFSResource 的实例。在 RDFS 中，资源被构想为"世界中"的一个对象，本体可以对其作出陈述。本体是语句的一个集合（图），每条语句都引用资源，但给定一个资源，我们原则上无法导航到引用它的那些语句。这类似于这样的事实：一个网页可以被许多其他网页链接，但不存在反向导航。站点 <omg.org> 是来自许多站点的链接的目标，但 OMG 没有简便的办法知道那些站点都是哪些。

然而，在 OWL 本体中被引用的资源总是 ODM OWL 元类之一的实例。（用 OWL）声明一个资源是某一 OWL 元类的实例，是一个确定的 OWL 本体中的一条语句。从该声明可以导航到断言它的本体。这一情形在 OWL 元模型中由图 11.8 所示的结构建模。

16.2 主题图到 OWL Full 的映射

16.2.1 概述

主题图 MOF 元模型的各元素被映射到 OWL Full MOF 元模型中，如下列 QVT 语句所示。

```
transformation TMapOntoSource (tmap:TopicMapMetamodel, owlont:OWLMetamodel)
{
```

QVT 需要知道如何标识各个构造。如果类的名字在这两个模型内是唯一的，key 语句就能告知该类属于哪个模型。

16.2.1.1 RDFS/OWL 对象

```
key OWLUniverse(uriRef, ontology);
```

OWL（Full）中的所有对象都是 Individual 的实例。但 QVT 不支持重叠子类型，因此标识符由所有 OWL 对象的共同超类型 OWLUniverse（图 11.8）提供。标识符 URI 继承自超类 RDFSResource。如果对象拥有 URI，则该 URI 是唯一标识符。但在 OWL 中，资源的类型取决于本体。

本体定义元模型（ODM），v1.1　219

===== [原文第 234 页] =====

```
key OWLOntology(uriRef);
```

一个 OWL 本体由其基准 URI 标识。

```
key OWLUniverse(nodeID, ontology);
```

空白节点没有 URI。它由 nodeID 标识。OWLUniverse 的子类 BlankNode 由 nodeID 属性的存在来定义。属性 nodeID 在给定的存储库总体内是唯一的。维护这一唯一性是本体服务器的职责。但并不要求 nodeID 的值在对存储库的不同查询之间保持一致。注意，在 OWL 中空白节点只作为限制类等出现，因此总是在声明中使用，而这些声明是特定本体中的语句。

```
key Statement(RDFSsubject, RDFSpredicate, RDFSobject, ontology);
```

16.2.1.2 主题图对象

主题图有一个最一般的构造，即抽象类 TopicMapConstruct。

主题图构造有一套复杂的标识符系统。一个构造有一个可能为空的 itemIdentifiers 集合，其中每一个都是标识性的。主题另有一个可能为空的 subjectIdentifiers 集合和一个可能为空的 subjectLocators 集合，其中每一个也都是标识性的。有一条约束：TopicMapConstruct 的实例至少有一个标识符，因此所有这些属性都为空是无效的。

由于 TopicMapConstruct 的不同子类有不同的标识方案，它们在 key 语句中被逐一列举。但 Topic 有若干备选键。下列键声明具有这样的语义：除非相应属性为空，否则适用第一个键；在属性为空的情况下，适用第二个键，依此类推。

在每种情形下，键都是属性值的集合。

```
key TopicMap(itemidentifiers);
key Topic(itemIdentifiers, parent);
key Association(itemIdentifiers, parent);
key TypeAble(itemIdentifiers, parent); //each subclass has a parent property
key Variant(itemIdentifiers, parent); //belongs to exactly one TopicName
key Topic(subjectIdentifiers); // alternative for Topic only
key Topic(subjectLocators); // alternative for Topic only
```

主题图中的基本打包构造是 TopicMap，而 OWL 中的基本打包构造是 OWLOntology。在两种情形下，包都可以包含其他包。在 TM 中，一个 TopicMap 可以有一个属于另一个主题图的具名化者（reifier），而在 OWL 中，一个 OWLOntology 可以导入另一个 OWLOntology。它们的实例模型见图 16.1。

我们假设待转换的主题图已按如下方式规范化：

- 各主题图嵌套为一棵树。因此存在一个顶层主题图。

- 顶层主题图的标识符中有一个 IRI。若没有，可以添加一个。

每个主题图在其 itemIdentifiers 中都有一个 IRI。（如果某个主题图的标识符中没有 IRI，它可以与其父主题图合并。）

主题图元模型的依存结构包括：

- Topic 与 Association 依存于 TopicMap（parent）

- Association 依存于 Topic（type）与 TopicMap（parent）

220　本体定义元模型（ODM），v1.1

===== [原文第 235 页] =====

- AssociationRole 依存于 Topic（player、type）与 Association（parent）

- Occurrence 依存于 Topic（parent、type）

- TopicName 依存于 Topic（parent、type）

- Variant 依存于 TopicName（parent）与 Topic（scope）

16.2.2 打包构造：TopicMap

[图：TM 与 OWL 中的容器结构，图见原文档]

图 16.1 - TM 与 OWL 中的容器结构

打包构造 TopicMap 转换为 OWLOntology。包含在其他主题图之中的主题图被映射为由其他本体导入的本体。

```
function TMiri(identifier : string) : boolean
// True if the identifier conforms to the syntax of a URI
{
// Details left to concrete implementations
} // TMiri

top relation TMapToOnto // Map topic map to ontology
{
checkonly domain tmap tm:TopicMap{};
enforce domain owlont ont:OWLOntology{};
where{
TopTMapToOnto(tm, ont);
IntTMapToOnto(tm, ont);
}
} //TMapToOnto

function TopTopicMap(tm:TopicMap): Boolean
// true if tm is a top topic map. Either no reifier or reifier is in the same topic map.
{
if ((tm.reifer->IsEmpty) or
(not tm.reifer.parent->exists(tmp | tmp <> tm)) then true
else false
endif;
} //TopTopicMap

relation TopTMapToOnto //Map the top topic map to an ontology
{
tmb : string;
checkonly domain tmap tm:TopicMap {itemIdentifiers = tmb};
```

本体定义元模型（ODM），v1.1　221

===== [原文第 236 页] =====

```
enforce domain owlont ont:OWLOntology {uriRef = :URIReference{uri=:UniformResourceIdentifier{name=tmb}}};
when {
TopTopicMap(tm );
}
} //TopTMapToOnto

relation IntTMapToOnto //Map other than top topic map to an ontology
{
tma : string;
checkonly domain tmap tm:TopicMap {itemIdentifiers = tma,
reifier = top: Topic {parent = tmb : TopicMap}};
enforce domain owlont ont:OWLOntology {uriRef = :URIReference{uri=:UniformResourceIdentifier{name=tma}}
importingOntology = ontb : OWLOntology};
when {
not TopTopicMap(tm);
tm.reifer.parent->exists(tmb:TopicMap | TMapToOnto(tmb, ontb);
}
} //IntTMapToOnto
```

16.2.3 最一般结构：TopicMapConstruct

TopicMapConstruct 的实例都可以映射到 OWLUniverse 的实例。在映射更具体的构造时按需构造映射。

```
relation TMCToOntoObjs
// Map links from topic map constructs in a TM to objects in an ontology.
// Modeled on AttributeToColumn [MOF QVT], p 172.
{
tm : TopicMap;
checkonly domain tmap tmc:TopicMapConstruct {};
enforce domain owlont ind:OWLUniverse {uriRef = ref : URIReference,
RDFtype = c : OWLClass{uriRef = :URIReference{uri = :UniformResourceIdentifier{name = 'owl:Thing'}}},
ontology = ont:Ontology};
when {
// The semantics of QVT provide that there are multiple executions of these relations, each of which generates an
// alternative binding for ref. The OR connector results in the three relations being executed in separate instantiations, each
// generating a binding for ref.
(TMCToOntoURIRef(tmc, ref) OR
TopicSIToOntoRef(tmc, ref) OR // Applies only if tmc is a Topic
TopicSLToOntoRef(tmc, ref)); // Applies only if tmc is a Topic
not OWLUniverse.allInstances-> exists(i | i <> ind and TMCToOntoObjs(tmc, i));
// prevents more than one target object from being constructed. So in this case, the target object is constructed with the
first instantiation of ref, which can come from any of the alternatives. See the key declarations for TopicMapConstruct.
tm = TMCToTM(tmc);
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
where {
MultItemIDsToSameAs(tmc, ind2); // Map the rest of identifiers to resources
}
} // TMCToOntoObjs

function TMCToTM(tmc:TopicMapConstruct) : TopicMap
// Returns the topic map containing the topic map construct.
// Every topic map construct is either a Topic, Association, Occurrence, AssociationRole, TopicName, Variant or TopicMap
// Figure 13.1, Figure 13.2.
```

222　本体定义元模型（ODM），v1.1
===== [原文第 237 页] =====

```
{
if tmc.oclIsTypeOf(Topic) or tmc.oclIsTypeOf(Association) then tmc.parent
else if tmc.oclIsTypeOf(Occurrence) or tmc.oclIsTypeOf(AssociationRole) or
tmc.oclIsTypeOf(TopicName) then tmc.parent.parent
else tmc.oclIsTypeOf(Variant) then tmc.parent.parent.parent
else tmc // tmc is a Topic Map
endif
endif;
} // TMCToTm

relation IDtoURIRef
// if ident is a uri then return ident else make uri reference from base and ident
checkonly domain tmap ident:string, base:string{};
enforce domain owlont uriref: URIReference {};
where {
if TMiri(ident) then URItoURIRef(ident, uriref)
else FragToURIRef(ident, base, uriref);
}
} // IDtoURIRef

relation URItoURIRef
// string is already uri
checkonly domain tmap ident:string{};
enforce domain owlont uriref: UniformResourceIdentifier{name = ident};
} // URItoUIRRef

relation FragToURIRef
// construct uri from base and fragment
checkonly domain tmap ident:string, base:string {};
enforce domain owlont uriref : URIReference{uri = :UniformResourceIdentifier{name = base},
fragmentIdentifier = :LocalName{name = ident}};
} // UFragToURIRef

top relation TMCToOntoURIRef
//Map item identifiers in a topic map construct to a URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap tmc:TopicMapConstruct { }; // Figure 13.1.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(tmc);
TMapToOnto(tm, ont);
}
where {
base = ont.uriRef.uri.name;
IDtoURIRef(tmc.itemIdentifiers, base, ref);
}
} // TMCToOntoURIRef
```

本体定义元模型（ODM），v1.1　223

===== [原文第 238 页] =====

16.2.4 多标识符到 SameAs

一个主题图构造可以拥有多个 itemIdentifiers 实例，它们都是标识性的。主题还拥有 subjectIdentifiers 与 subjectLocators。它们各自被映射到一个不同的个体（Individual）。这些标识符需要用 SameAs 绑结在一起。附属于 TopicMapConstruct。

```
relation MultItemIDsToSameAs
//Tie together distinct instances of itemIdentifers from an instance TopicMapConstruct with SameAs
{
checkonly domain tmap tmc:TopicMapConstruct { }; // Figure 13.1.
enforce domain owlont ind:OWLIndividual {uriRef = ref,
OWLsameAs = ind1: OWLIndividual}; // Figure 11.6
when {
// The semantics of QVT provide that there are multiple executions of these relations, each of which generates an
// alternative binding for ref. The OR connector results in the three relations being executed in separate instantiations, each
// generating a binding for ref.
(TMCToOntoURIRef(tmc, ref) OR
TopicSIToOntoRef(tmc, ref) OR // Applies only if tmc is a Topic
TopicSLToOntoRef(tmc, ref)); // Applies only if tmc is a Topic
TMCToOntoObjs(tmc, ind1);
// The target object is constructed with other than the first instantiation of ref, which can come from any of the
// alternatives. The generated object is identified with the first instantiation. See the key declarations for
// TopicMapConstruction.
}
} // MultItemIDsToSameAs
```

16.2.5 主题到 OWL 类

某些主题被映射为 OWL 中的类。

- 作为某一关联的类型但不是结构类型的主题

- 在类型为 'type-instance' 的关联中扮演类型角色的主题

- 子类型/超类型关系中的任一端的类型

[图：TM 中的类型—实例结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.2　TM 中的类型—实例结构。图 13.2 与图 13.3 的实例

```
function TypeTopic(top: Topic) : Boolean
{
// True if a topic instance is considered a class, as an OCL expression on the TM metamodel.
if ((top.typedConstruct ->exists(assoc: Association) and not StructuralType(top))
```

224　本体定义元模型（ODM），v1.1

===== [原文第 239 页] =====

```
// Topic is a type of an association, but not a structural type
OR
(top.roles->exists(asr | (asr.type.subjectIdentifiers = 'tmcore:type') and
(asr.parent.type.subjectIdentifiers = 'tmcore:type-instance'))) OR
// condition in Figure 16.2
top.roles->exists(asr | asr.parent.type.subjectIdentifiers = 'tmcore:supertype-subtype')
// Topic is either a subtype or a supertype, therefore a type.
) then true
else false
endif;
} // TypeTopic

top relation TopicToClass // Map topic to a class
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oc:OWLClass { };
when {
TypeTopic(inst);
}
where {
TMCToOntoObjs(inst, oc); // Create resource
}
} // TopicToClass
```

16.2.6 子类型到子类

子类型—超类型关系被映射为子类关系。依存于 Topic。

[图：TM 中的子类型—超类型结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.3 - TM 中的子类型—超类型结构。图 13.2 与图 13.3 的实例

本体定义元模型（ODM），v1.1　225

===== [原文第 240 页] =====

```
top relation ClassHierarchy // Map subtype-supertype to subclassOf (Figure 16.3)
{
subID : string;
checkonly domain tmap assoc:Association {};
enforce domain owlont osubc : OWLClass {RDFSsubClassOf = osuperc:OWLClass};
when {
assoc.type.subjectIdentifiers->exists(subID | subID = 'tmcore:superType-subType');
assoc.roles->exists(asr_subt | asr_subt.type.subjectIdentifiers = 'tmcore:subType' and
asr_subt.player->exists(subt : Topic | assoc.roles->exists(asr_supert |
asr_supert.type.subjectIdentifiers = 'tmcore:superType' and
asr_supert.player->exists(supert : Topic |
TopicToClass(subt, subc) and TopicToClass(supert, superc)))));
}
} // ClassHierarchy
```

16.2.7 主题到属性

作为某一出现项（Occurrence）、关联角色（AssociationRole）或主题名（TopicName）之类型的主题被映射为属性。它由那些构造调用，因此不是顶层关系。

```
relation TopicToProperty // Map topic to a property
{
checkonly domain tmap inst:Topic { };
enforce domain owlont op:Property { };
when {
inst.typedConstruct->(exists(occ : Occurrence) or exists(ar : AssociationRole) or
exists(n : TopicName));
}
where {
TMCToOntoObjs(inst, op); // Create resource
}
} // TopicToProperty
```

16.2.8 主题到个体

不是类型的主题是个体层级的对象，因此被映射为个体。如果该主题在类型为 'type-instance' 的关联中扮演 'instance' 角色，则该个体可以属于一个比 owl:Thing 更具体的类。依存于 Topic（即该个体的类型，若存在）。

```
top relation TopicToIndividual // Map topic to an individual.
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oind:Individual { };
when {
not TypeTopic(inst);
}
where {
TopicToTypedIndividual(inst, oind);
TMCToOntoObjs(inst, oind); // Create resource. Topic to untyped individual.
}
} // TopicToIndividual
```

226　本体定义元模型（ODM），v1.1

===== [原文第 241 页] =====

[图：带类型个体的主题结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.4 - 带类型个体的主题结构。图 13.2 与图 13.3 的实例

```
relation TopicToTypedIndividual // Map topic to a typed individual.
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oind:Individual {RDFtype = topclass : OWLClass};
when {
inst.roles->exists(asr_ii : AssociationRole |
(asr_ii.type.subjectIdentifiers = 'tmcore:instance) and
asr_ii.parent->exists(assn : Association | (assn.type.subjectIdentifiers =
tmcore:type-instance') and
assn.roles->exists(asr_tt : AssociationRole | (asr_tt.type.
subjectIdentifiers = 'tmcore:type') and asr_tt.player->
exists(typetop : Topic | TopicToClass(typetop, topclass)))));
// Diagrammed in Figure 16.4
//type topic is a class
}
} // TopicToTypedIndividual
```

16.2.9 主题主体标识符

主题拥有起标识作用的主体标识符。它们被映射为 URI 引用。

```
top relation TopicSIToOntoRef
//Map a subject identifier in a topic to URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap top:Topic { }; // Figure 13.2.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(top);
TMapToOnto(tm, ont); //Ontology providing base URI
}
where {
```

本体定义元模型（ODM），v1.1　227

===== [原文第 242 页] =====

```
base = ont.uriRef.uri.name;
IDtoURIRef(top.subjectIdentifiers, base, ref);
}
} // TopicSIToOntoRef
```

16.2.10 主题主体定位符

主题拥有被映射为资源的主体定位符。它们被映射为 URI 引用。

```
top relation TopicSLToOntoRef
//Map a subject locator in a topic to URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap top:Topic { }; // Figure 13.3.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(top);
TMapToOnto(tm, ont); //Ontology providing base URI
}
where {
base = ont.uriRef.uri.name;
IDtoURIRef(top.subjectLocators, base, ref);
}
} // TopicSLToOntoRef
```

16.2.11 关联到个体

关联是个体层级的对象，更像是 UML 中某个关联类的实例。因此关联被映射为一个 OWL 个体。所有关联都有类型，因此该类型被映射为一个类，而该个体是这个类的实例。依存于 Topic。

一个 n 元关联链接到 n 个关联角色实例，其中每个都被映射为一个属性。与 UML 关联类的映射类似，此策略不给予二元关联特殊地位。主题图中的二元关联并不提供足以指定 OWL 属性方向性的信息。另一方面，此方法对一元关联与其他任何关联同样适用。

有几种关联类型用于结构目的，因此被排除在此映射之外。

[图：关联。图 13.2 与图 13.3 的实例，图见原文档]

图 16.5 - 关联。图 13.2 与图 13.3 的实例

```
function StructuralType(top:Topic): Boolean
// True if topic is a structural type
{
```

228　本体定义元模型（ODM），v1.1

===== [原文第 243 页] =====

```
if top.subjectIdentifiers->
exists(t | t = 'tmcore:type-instance' or t = 'tmcore:superType-subType')
then true
else false
endif;
} // StructuralType

top relation AssocToTypedInd // Map association to a typed individual. Figure 16.5
{
checkonly domain tmap assoc:Association {type = atype:Topic };
enforce domain owlont op:Individual {RDFtype = aclass:OWLClass};
when {
not StructuralType(atype);
TopicToClass(atype, aclass);
}
where {
TMCToOntoObjs(assoc, op); // Create resource
}
} // AssocToTypedInd
```

16.2.12 关联角色到属性

关联角色也是个体层级的对象，并具有类型。一个关联角色必须既链接到一个主题又链接到一个关联，如图 16.5 所示。因此关联角色映射为 RDF 中的一条语句，其谓语是该关联角色类型之映射的结果。依存于 Association 与 Topic。

被排除的是结构性关联的角色。

```
top relation RoleToStatement // Map Association Roles to OWL statements.
{
ont : Ontology;
tm : TopicMap;
checkonly domain tmap role:AssociationRole {
parent = assoc : Association {type = atype : Topic},
player = top : Topic};
enforce domain owlont ost:Statement
{RDFSPredicate = prop : OWLObjectProperty,
RDFSSubject = assocobj : Individual, RDFSObject = topobj : Individual,
ontology = ont};
when {
not StructuralType(atype);
AssocToTypedInd(assoc, assocobj); // Created typed individual
TopicToIndividual(top, topobj); // Created typed individual
}
where {
TopicToProperty(typetop, prop); // Create Property
tm = TMCToTM(role); // Find ontology corresponding to AssociationRole
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // RoleToStatement
```

本体定义元模型（ODM），v1.1　229

===== [原文第 244 页] =====

16.2.13 出现项到属性

出现项同样被映射为一条语句。出现项链接到一个主题并具有类型，因此谓语是由该类型映射而来的属性。如果出现项的数据类型为 'uri'，则该属性是对象属性，否则是数据属性。语句的主语由该主题映射而来。依存于 Topic。

[图：出现项实例。图 13.2 与图 13.3 的实例，图见原文档]

图 16.6 - 出现项实例。图 13.2 与图 13.3 的实例

```
top relation OccurInstToStatement // Occurrence to OWL statement. Figure 16.6
{
ont : Ontology;
tm : TopicMapl
checkonly domain tmap occ:Occurrence {};
enforce domain owlont ost:Statement {ontology = ont};
where {
OccurInstToObjStatement(occ, ost);
OccurInstToDTStatement(occ, ost);
tm = TMCToTM(occ); // Find ontology corresponding to Occurrence
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // OccurInstToStatement

relation OccurInstToObjStatement //Instance of object property statement
{
turi : string;
checkonly domain tmap occ:Occurrence {parent = top : Topic, type = toptype : Topic,
datatype = 'uri', value = turi};
enforce domain owlont ost:Statement {RDFSPredicate = op : OWLObjectProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : Individual {uriRef = :URIReference{uri = :UniformResourceIdentifier{name = turi}}}};
when {
TopicToIndividual(top, sub); // Created Individual
}
where {
TopicToProperty(toptype, op); // Create Property
}
} // OccurInstToObjStatement

relation OccurInstToDTStatement //Instance of datatype property statement
{
v, dt : string;
checkonly domain tmap occ:Occurrence {parent = top : Topic, type = toptype : Topic };
enforce domain owlont ost:Statement {RDFSPredicate = dtp : OWLDatatypeProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : PlainLiteral {lexicalForm = v}};
when {
occ.datatype->exists(dt | dt <> 'uri') and occ.value->exists(v);
TopicToIndividual(top, sub); // Created Individual
```

230　本体定义元模型（ODM），v1.1
===== [原文第 245 页] =====

```
}
where {
TopicToProperty(toptype, dtp); // Create Property
}
} // OccurInstToDTStatement
```

16.2.14 主题名到对象属性，变体到属性值

主题名是带类型的构造。把主题名映射为标签会很自然，但主题名可以带有变体，因此必须能够充当属性的主语。于是 TopicName 被映射为一个个体，该个体以主题名的值作为其标签。依存于 Topic。

变体名被映射为某个属性取值，该属性的 uri 是主题图已发布主体 'tmcore:variant-name'。有些变体是资源，有些是字面量。但所有变体都有范围，因此变体的宾语被映射为一个个体。数据类型不是 URI 的变体，其值被映射为该宾语个体的标签。在这种情形下，该个体将是一个空白节点。存储库负责为空白节点指派可区分的 nodeID 属性。

[图：主题名与变体名。图 13.2 与图 13.3 的实例，图见原文档]

图 16.7 - 主题名与变体名。图 13.2 与图 13.3 的实例

```
top relation TopicNamesToObjProp // Names go to object property statements. Figure 16.7
{
tn : string;
oind : Statement;
ont : Ontology;
tm : topicMap;
checkonly domain tmap inst:Topic {topicNames = n:TopicName
{value = tn, type = toptype}};
enforce domain owlont ost:Statement {RDFSPredicate = op : OWLObjectProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : Individual {RDFSlabel = pl : PlainLiteral {lexicalForm = tn}},
ontology = ont};
when {
TopicToIndividual(inst, sub); // Created Individual
}
where {
TopicToProperty(toptype, op); // Create Property
TMCToOntoObjs(n, obj); // Create Individual
tm = TMCToTM(inst); // Find ontology corresponding to Topic
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
VariantToObjProp(n, oind);
VariantToDTProp(n, oind);
}
```

本体定义元模型（ODM），v1.1　231

===== [原文第 246 页] =====

```
} // TopicNamesToDTProp

relation VariantToObjProp
// Variant which is a resource to object property statement. Figure 13.2
{
vname : string;
sst : Statement;
ont : Ontology;
tm : TopicMap;
checkonly domain tmap n:TopicName {
variants = v:Variant {datatype = 'uri', value = vname}};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier
{name= 'tmcore:variant-name'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual{uriRef = :UniformResourceIdentifier{name = vname}},
ontology = ont};
when {
TMCToOntoObjs(n, sub); // Created Individual
}
where {
tm = TMCToTM(n); // Find ontology corresponding to TopicName
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
TMCToOntoObjs(v, obj); // Create Individual
VariantScope(v, sst : Statement);
}
} // VariantToObjProp

relation VariantToDTProp
// Variant which is not a uri to object property statement whose object has the value as a label. Figure 13.2 Object will be
a blank node. Repository is responsible for assigning differentiating values of nodeID to blank nodes.
{
vname : string;
sst : Statement;
ont : Ontology;
tm : TopicMap;
checkonly domain tmap n:TopicName {variants = v:Variant};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier
{name= 'tmcore:variant-name'}),
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual {RDFSlabel = pl : PlainLiteral {lexicalForm = vname}},
ontology = ont};
when {
v.datatype->exists(dt | dt <> 'uri') and
v.value->exists(vname);
TMCToOntoObjs(n, sub); // Created Individual
}
where {
TMCToOntoObjs(v, obj); // Created Individual
tm = TMCToTM(n); // Find ontology corresponding to TopicName
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
VariantScope(v, sst : Statement);
}
} // VariantToDTProp
```

232　本体定义元模型（ODM），v1.1

===== [原文第 247 页] =====

16.2.15 范围到属性值

OWL 中没有与主题图的范围概念相当的概念，但我们可以把范围关系映射为谓语是 uri 'tmcore:scope' 的语句。依存于 ScopeAble 的各子类、Variant 与 Topic。

```
top relation ScopeToStatement
{
tm : TopicMap;
ont : Ontology;
checkonly domain tmap s:ScopeAble {scope = st : Topic};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = 'tmcore:scope'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual,
ontology = ont};
when {
TMCToOntoObjs(s, sub); // Created Individual
TopicToIndividual(st, obj); // Created Individual
}
where {
tm = TMCToTM(s); // Find ontology corresponding to ScopeAble object
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // ScopeToStatement

relation VariantScope
// All variants have a scope. Mapped to a statement. Depends on Variant and Topic (scope).
{
tm : TopicMap;
ont : Ontology;
checkonly domain tmap v:Variant {scope = st : Topic};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = 'tmcore:scope'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual,
ontology = ont};
when {
TMCToOntoObjs(v, sub); // Created Individual
TopicToIndividual(st, obj); // Created Individual
}
where {
tm = TMCToTM(v); // Find ontology corresponding to Variant
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // VariantScope
} // transformation TMapOntoSource
```

16.3 OWL 到主题图

```
transformation OntoTMapSource (owlont:OWLMetamodel, tmap:TopicMapMetamodel)
{
```

本体定义元模型（ODM），v1.1　233

===== [原文第 248 页] =====

[图：OWL 的包结构，图见原文档]

图 16.8 - OWL 的包结构

```
key OWLUniverse (uriRef, ontology);
// All objects in an OWL model instance are instances of OWLUniverse. Figure 16.8.
key TopicMap(itemidentifiers);
key Topic(itemIdentifiers, parent);
key Association(itemIdentifiers, parent);
key TypeAble(itemIdentifiers, parent); //each subclass has a parent property
key Variant(itemIdentifiers, parent); //belongs to exactly one TopicName
key Topic(subjectIdentifiers); // alternative for Topic only
key Topic(subjectLocators); // alternative for Topic only
```

16.3.1 打包构造：OWLOntology

```
top relation OntoToTMap //Map ontology to a topic map.
{
checkonly domain owlont ont:OWLOntology { };
enforce domain tmap tm:TopicMap { };
where {
TopOntoToTMap(ont, tm);
IntOntoToTMap(ont, tm);
}
} // OntoToTmap

relation TopOntoToTMap //Map top ontology to a topic map. Figure 16.1.
{
tmi : string;
checkonly domain owlont ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = tmi}};
enforce domain tmap tm:TopicMap {itemIdentifiers = tmi};
when {
ont.importingOntology->isEmpty;
}
} //TopOntoToTMap

relation IntOntoToTMap //Map imported ontology to a topic map. Figure 16.1.
{
tmi : string;
checkonly domain owlont ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = tmi},
importingOntology = onta : OWLOntology};
enforce domain tmap tm:TopicMap {itemIdentifiers = tmi,
reifier = t:Topic {subjectLocators = tmi, parent = tma}};
when {
OntoToTmap(onta, tma);
}
} //IntOntoToTMap
```

234　本体定义元模型（ODM），v1.1

===== [原文第 249 页] =====

16.3.2 类到主题

OWL 中的类由 uri 标识，限制类除外——它们是空白节点。主题图中的类是一个在特定关联中扮演特定角色的主题。见图 16.2。

```
top relation ClassToTopic
{
checkonly domain owlont cl:OWLClass { };
enforce domain tmap top:Topic {
roles = asr : AssociationRole {
type = tt : Topic {subjectIdentifiers = 'tmcore:type'}},
parent = assn : Association {
type = tc : Topic {subjectIdentifiers = 'tmcore:type-instance'}}
};
where {
UClassToTopic(cl, top);
RestrictionToTopic(cl, top);
}
} // ClassToTopic
```

16.3.3 由 URI 标识的类

```
relation UClassToTopic
// map an OWL class identified by uri to a topic.
{
identifier : string;
checkonly domain owlont cl:OWLclass {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
// Note that an instance of OWLRestriction fails to have a uri, so is excluded
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // UClassToTopic
```

16.3.4 限制到主题

```
relation RestrictionToTopic
// map an OWL restriction to a topic.
{
ID : string;
checkonly domain owlont res:OWLRestriction {nodeID = ID,
ontology = ont:OWLOntology };
// Note that an instance of OWLRestriction is a blank node
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = ID,
subjectLocators = ID};
when {
OntoToTMap(ont, tm);
}
} // RestrictionToTopic
```

本体定义元模型（ODM），v1.1　235

===== [原文第 250 页] =====

16.3.5 个体到主题

```
top relation IndividualToTopic
// map an OWL individual to a topic. An individual is an instance of at least one class, so the topic is linked to another topic
which is the class. See Figure 13.4.
{
identifier : string;
checkonly domain owlont ind:Individual {uriRef = :UniformResourceIdentifier{name = identifier},
RDFType = cl:OWLClass, ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier
roles = asri : AssociationRole{type = ti : Topic{subjectIdentifiers = 'tmcore:instance'}
parent = assn : Association
{type = ta : Topic {subjectIdentifiers = 'tmcore:type-instance'},
roles = asrt : AssociationRole
{type = ti : Topic{subjectIdentifiers = 'tmcore:type}
player = cltop : Topic}
}
} ;
when {
OntoToTMap(ont, tm);
ClassToTopic(cl,cltop);
}
} // IndividualToTopic
```

16.3.6 层次结构：RDFSsubclassOf

```
top relation SubclassToSubtype
// map the RDFSsubclassOf meta-association to a TM subclass/superclass relationship. See Figure 16.3.
{
identifier : string;
checkonly domain owlont subcl:OWLClass {uriRef = :UniformResourceIdentifier{name = identifier},
RDFSsubClassOf = supercl : OWLClass,
ontology = ont:OWLOntology};
enforce domain tmap subcltop:Topic {
roles = asrsub : AssociationRole{type =
tsub : Topic{subjectIdentifiers = 'tmcore:subType'},
parent = assn : Association
{type = ta : Topic {subjectIdentifiers = 'tmcore:superType-subType'},
roles = asrsuper : AssociationRole
{type = tsuper : Topic{subjectIdentifiers = 'tmcore:superType'},
player = supercltop : Topic}
}
} ;
when {
OntoToTMap(ont, tm);
ClassToTopic(subcl, subcltop);
ClassToTopic(supercl, supercltop);
} // SubclassToSubtype
```

236　本体定义元模型（ODM），v1.1
===== [原文第 251 页] =====

16.3.7 对象属性到关联类型

[图：对象属性语句的主题图目标。图 13.2 与图 13.3 的实例，图见原文档]

图 16.9 - 对象属性语句的主题图目标。图 13.2 与图 13.3 的实例

```
top relation ObjPropToAssocType
// map an OWL object property to a topic intended to be the type of an association to which the property instance
statements are mapped. See Figure 16.9.
{
identifier : string;
checkonly domain owlont op:OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // ObjPropToAssocType
```

16.3.8 对象属性实例语句到关联实例

此映射与"关联到对象属性"的映射大不相同。它给出对象属性的一种好得多的表示，但采用的是非常专门化的关联角色类型。这些类型取自 RDF。

```
top relation ObjPropStateToAssocInst
// Map an OWL statement whose predicate is an object property to an instance of an association. See Figure 16.9.
{
ID, asrsub, asrob : string;
checkonly domain owlont os:Statement {ontology = ont:OWLOntology,
RDFSsubject = sub: Individual, RDFSpredicate = prop: OWLObjectProperty,
RDFSobject = obj : Individual};
enforce domain tmap assoc : Association {parent = tm, itemIdentifiers = ID,
type = proptop : Topic,
roles = : AssociationRole {itemIdentifiers =asrsub, type = : Topic
{subjectIdentifiers = 'rdf:subject'},
player = subtop : Topic}
```

本体定义元模型（ODM），v1.1　237

===== [原文第 252 页] =====

```
roles = : AssociationRole {itemIdentifiers = asrobj, type = : Topic
{subjectIdentifiers = 'rdf:object'},
player = objtop : Topic}
} ;
when {
ObjPropToAssocType(prop, proptop);
IndividualToTopic(sub, subtop);
IndividualToTopic(obj, objtop);
}
where {
ID = genTMCItemidentifier(tm);
asrsub = genTMCItemidentifier(tm);
asrobj = genTMCItemidentifier(tm);
}
} // ObjPropStateToAssocInst

function genTMCItemidentifier(tm : TopicMap) : string
// Generates a string which can be used as itemIndentifiers of a topic map construct, unique to topic map tm
{
} // genTMCItemidentifier
```

16.3.9 数据属性到出现项

```
top relation DTPropToOccurType
// map an OWL datatype property to a topic intended to be the type of an occurrence to which the property instance
statements are mapped. See Figure 16.6.
{
identifier : string;
checkonly domain owlont dtp:OWLDataTypeProperty {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // DTPropToOccurType
```

16.3.10 数据属性实例语句到出现项

```
top relation DTPropStateToOccurrence
// Map an OWL statement whose predicate is a datatype property to an instance of an occurrence. See Figure 16.6.
{
ID, dt , lexf : string;
checkonly domain owlont os:Statement {ontology = ont:OWLOntology,
RDFSsubject = sub: Individual, RDFSpredicate = prop: OWLDatatypeProperty,
RDFSobject = obj : Literal{ lexicalForm = lexf}};
enforce domain tmap occ : Occurrence {parent = subtop, itemIdentifiers = ID,
type = proptop : Topic, value = lexf, datatype = dt} ;
when {
DTPropToOccurType(prop, proptop);
IndividualToTopic(sub, subtop);
}
where {
dt = datatypeOf(obj);
ID = genTMCItemidentifier(tm);
```

238　本体定义元模型（ODM），v1.1

===== [原文第 253 页] =====

```
}
} // DTPropStateToOccurrence

function datatypeOf(obj : Literal) : string
{
if obj.datatypeURI->exists(dt : string) then dt
else ''
endif;
} // datatypeOf
```

16.3.11 SameAs、EquivalentClass、EquivalentProperty

个体、类与属性都映射到主题。因此 SameAs、equivalentClass 与 equivalentProperty 都映射为"两个主题相同"的断言。主题图有一个用于合并主题的规范性过程。

```
relation mergeTopics
{
// as specified in [TMDM]
} // mergeTopics

top relation SameAsToMerge
{
checkonly domain owlont ind:Individual {OWLsameAs = ind1 : Individual};
when {
IndividualToTopic(ind, top);
IndividualToTopic(ind1, top1);
}
where {
mergeTopics(top, top1);
}
} // SameAsToMerge

top relation EquivClassToMerge
{
checkonly domain owlont cl : OWLClass {OWLequivalentClass = cl1 : OWLClass};
when {
ClassToTopic(cl, top);
ClassToTopic(cl1, top1);
}
where {
mergeTopics(top, top1);
}
} // EquivClassToMerge

top relation EquivPropToMerge
{
checkonly domain owlont prop:Property {OWLequivalentProperty = prop1 : Property};
when {
PropertyToTopic(prop, top);
PropertyToTopic (prop1, top1);
}
where {
mergeTopics(top, top1);
}
} // EquivPropToMerge
```

本体定义元模型（ODM），v1.1　239

===== [原文第 254 页] =====

```
relation PropertyToTopic
// Property is an abstract class, so any instance is an instance of one of its subtypes
{
checkonly domain owlont prop:Property { };
enforce domain tmap top : Topic { };
when {
(ObjPropToAssocType(prop, top) OR
DTPropToOccurType(prop, top));
}
} // PropertyToTopic
} // transformation OntoTMapSource
```

240　本体定义元模型（ODM），v1.1

===== [原文第 255 页] =====

17 将 RDFS 与 OWL 映射到 CL

17.1 概述

从 W3C 语义网语言——资源描述框架 [RDF Primer] [RDF Concepts] 与万维网本体语言 [OWL S&AS]——到公共逻辑（CL）的映射相对直接，正如 Pat Hayes 为并入 ISO 24707 [ISO 24707] 而开发的草案映射 [SCL Translation] 所给出的那样。该映射支持把 RDF 词汇表与 OWL 本体分别从 RDFS 与 OWL 元模型翻译到 CL 元模型，秉承语言映射的宗旨。我们鼓励用户熟悉原始翻译规范，并认识到其首要目标不仅是保留源语言的抽象语法，还要保留其底层语义，使 CL 推理器能够准确地表示并推理那些反映这些模型的知识库中的内容。就现状而言，该映射以 RDFS/OWL 本体为输入，并从三元组格式直接映射到 CL。已计划开展的额外工作包括：(1) 从仅以 UML/MOF 环境（使用此处所含的元模型与档案）表示的 RDFS/OWL 本体的直接映射；(2) 用 MOF QVT 表示这些映射；(3) 使用 MOF QVT 的从 CL 到 RDFS/OWL 的有损反向映射以保留有损信息；(4) 同样使用 MOF QVT 的 CL 与 UML 2 之间的双向映射以保留有损信息。

注意，[SCL Translation] 中提出的关于在嵌入式方法与翻译方法之间如何取舍以决定如何映射语言构造的问题，我们并未试图解决——这类决策留待厂商依据目标应用自行作出。

17.2 RDFS 到 CL 的映射

[SCL Translation] 中给出的 RDF 与 RDF Schema 之间的分离在 ODM 中未予保持，ODM 在设计上就支持 RDF Schema。正如"设计依据"中所讨论的，从 MOF/UML 的视角保持那种分离没有意义，因为：(1) 即便有可能，把 RDF 的抽象语法与 RDF Schema 的抽象语法分离开也非常困难；(2) ODM 的目标是支持在 MOF 与 UML 工具中进行本体定义，而这一工作最常使用 RDF Schema、OWL 或另一种知识表示语言来完成。不过，基本的 RDF 图仍可使用此处描述的映射翻译到 CL。

17.2.1 RDF 三元组

任何简单的 RDF 三元组（表示为"主语 谓语 宾语"）都可以按 `(rdf_triple subject predicate object)`¹ 的形式嵌入 CL，和/或直接翻译为 CL 原子句 `(predicate subject object)`²。这些映射可以用表 17.1 所示的元模型元素来表达。

表 17.1 - RDF 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFStatement | | Relation1 | predicate: rdf_triple |
| | RDFsubject | | arguments [1] |
| | RDFpredicate | | arguments [2] |
| | RDFobject | | arguments [3] |

本体定义元模型（ODM），v1.1　241

===== [原文第 256 页] =====

表 17.1 - RDF 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFStatement | RDFpredicate | Relation2 | predicate |
| | RDFsubject | | arguments [1] |
| | RDFobject | | arguments [2] |

这两种方法完全兼容，它们之间的关系可以用下述公理表达：

```
(forall (x y z)(iff (rdf_triple y x z)(x y z)))
```

该翻译通过进一步的扩展来确保三元组所表达的谓语确实是有效的 RDF 属性，即"谨慎翻译方法"。

RDF 属性公理

```
(forall (x y z)(iff (rdf_triple y x z)(and (rdf:Property x)(x y z))))
```

RDF 混杂公理（RDF Promiscuity Axiom）

```
(forall (x)(rdf:Property x))
```

就本规范而言，任何未被显式映射到 CL 的 RDF 或 RDFS 谓语，都可以直接用此方法翻译。

17.2.2 RDF 字面量

RDF 中的字面量可定义为"普通字面量"或"类型化字面量"，分别对应 RDFS 元模型中的同名类。普通字面量翻译为 CL 的带引号字符串，可能还伴随一个语言标签；在 RDF 与 CL 中，它们都被理解为指称其自身。函数 stringInLang 用于表示由普通字面量与语言标签构成的对。RDFS 与 OWL 中的类型化字面量有两部分：一个表示该字面量词法形式的字符串，和一个指明从词法形式到值的函数的数据类型名。在 RDFS/OWL 中，这两个成分被并入一种特殊的字面量语法；在 CL 中，数据类型表示为一个函数名，作用于作为实参的词法形式。表 17.2 给出相应的元模型映射。

17.2.3 RDF URI 与图

URI 与 URI 引用可直接用作 CL 名字。RDF 图中的空白节点翻译为存在量词约束的变量，该量词的辖域是整张图。图是它所含各三元组的合取。相应元模型元素的基本翻译在表 17.2 中给出。

表 17.2 - 基本 RDF 到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFSResource | URI 引用 "aaa"——或——命名空间与局部名 | LogicalName | string: aaa |
| | 空白节点 ID "_:aaa" | | "aaa"——或—— |
| PlainLiteral | lexicalForm: "aaa" | SpecialName | specialNameKind: quotedString, string: aaa |

242　本体定义元模型（ODM），v1.1

===== [原文第 257 页] =====

表 17.2 - 基本 RDF 到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| PlainLiteral | lexicalForm: "aaa", languageTag: "tag" | Function | operator: stringInLang, arguments [1]: aaa, arguments [2]: tag |
| TypedLiteral | lexicalForm: "aaa", datatypeURI: "ddd" | Function | operator: ddd, arguments [1]: aaa |
| RDFDescription | contains: RDFSResource | CLModule | CLText: Phrase |
| RDF 图（三元组集合） | | Sentence | (exists (bbb₁ … bbbₘ) (and ttt₁ … tttₙ))，其中 _:bbb₁ … _:bbbₘ 是图中全部空白节点 ID |

例如，RDF 图

```
_:x ex:firstName "Jack"^^xsd:string .
_:x rdf:type ex:Human .
_:x Married _:y .
_:y ex:firstName "Jill"^^xsd:string .
```

映射为 CL 语句：

```
(exists (x y)(and
(ex:firstName x (xsd:string 'Jack'))
(rdf:type x ex:Human)
(Married x y)
(ex:firstName y (xsd:string 'Jill'))
))
```

RDF 的具体化、容器与取值词汇表没有特殊的语义条件，因此可以用上述转换方法统一翻译到 CL。

17.2.4 RDF 列表

[SCL Translation] 中包含一段与 RDFS 及 OWL 本体都相关的讨论，讨论如何把表示多个实参之间关系的列表映射到 CL。由于 RDF 三元组语法只能直接表达一元与二元关系，更高元的关系必须经过编码，OWL 尤其使用列表来进行这种编码。翻译此类列表的公理取自 [Fikes & McGuinness]，载于 [SCL Translation]，本文通过引用将其并入。

17.2.5 RDF Schema

如 [SCL Translation] 所讨论的，RDF Schema 通过对 RDFS 词汇表施加额外含义的语义约束来扩展 RDF。特别地，它对 rdf:type 给出了一种特殊解释：把它视为"事物"与"类"之间的关系，这近似于集合论中的集合成员关系。这一关系由若干公理刻画；鉴于其对精简映射的重要性，此处重复给出。

RDFS 类公理

```
(forall (x y)(iff (rdf:type x y) (and (rdfs:Class y)(y x))))
```

本体定义元模型（ODM），v1.1　243

===== [原文第 258 页] =====

RDFS 混杂公理（RDFS Promiscuity Axiom）

```
(forall (x) (rdfs:Class x))
```

RDFS 普遍资源公理

```
(forall (x) (rdfs:Resource x))
```

把这些公理合在一起，就论证了表 17.3 给出的 RDFS 三元组到 CL 的更高效映射，用它取代表 17.1。

表 17.3 - RDFS 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| (1) RDFStatement | RDFsubject (aaa) | Relation | predicate: bbb |
| | RDFpredicate (rdf:type) | | arguments [1]: aaa |
| | RDFobject (bbb) | | |
| (2) RDFStatement（任意其他三元组） | RDFsubject (aaa) | Relation | predicate: ppp |
| | RDFpredicate (ppp) | | arguments [1]: aaa |

| | RDFobject (bbb) | | arguments [2]: bbb |

这些翻译是按序排列的，只有当第一条不适用时才使用第二条。

上面的例子现在可翻译为更直观的形式：

```
(exists (x y)
(and
(ex:firstName x (xsd:string 'Jack'))
(ex:Human x)
(Married x y)
(ex:firstName y (xsd:string 'Jill'))
))
```

其中 ex:Human 是一个真正的谓词。

与 RDF 的情形类似，这里假设每个一元谓词都对应一个 RDFS 类；若要更谨慎，可省略混杂公理，并在翻译过程中显式插入一条额外的假设：若为情形 (1)，加入公理 (rdfs:Class bbb)；否则，即情形 (2)，加入公理 (rdf:Property ppp)。

17.2.6 RDFS 语义

在 [RDF Semantics] 中，若干约束被表达为 RDFS 断言（"公理三元组"），但另一些约束过于复杂、无法用 RDFS 表示，因此必须作为对 RDFS 解释的外部模型论约束显式陈述。然而，所有这些约束都可以直接表达为 CL 公理。按照翻译规则并添加更大的一组公理，即可得到 RDFS 的 CL 编码。图的 RDFS 解释可与"该图的翻译加上 RDF 与 RDFS 公理之后"的 CL 解释等同视之。

[SCL Translation] 中提供了一系列编码大量公理的表格，它们反映了公理三元组、RDFS"语义条件"与外延公理，以及解释数据类型的公理，本文通过引用将其并入。其中一些汇总在一个 RDFS 外延逻辑形式翻译表中，这可能比从嵌入与公理推导翻译更为高效。

244　本体定义元模型（ODM），v1.1

===== [原文第 259 页] =====

这些翻译在表 17.4 中给出，并映射到相应的元模型元素。

表 17.4 - RDFS 外延逻辑形式翻译

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 | "谨慎"公理 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdf:type)；RDFobject (bbb) | Relation | predicate: bbb；arguments [1]: aaa | (rdfs:Class bbb) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:domain)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y；Implication：antecedent: (aaa u y)³、consequent: (bbb u)；³Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: u | | (rdfs:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:range)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y；Implication：antecedent: (aaa u y)、consequent: (bbb y)；Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: y | | (rdfs:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subClassOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: u；Implication：antecedent: (aaa u)、consequent: (bbb u)；Relation：predicate: aaa、arguments [1]: u；Relation：predicate: bbb、arguments [1]: u | | (rdfs:Class bbb)、(rdfs:Class aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y | | (rdf:Property bbb)、(rdf:Property aaa) |

本体定义元模型（ODM），v1.1　245

===== [原文第 260 页] =====

表 17.4 - RDFS 外延逻辑形式翻译（续）

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 | "谨慎"公理 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Implication：antecedent: (aaa u y)、consequent: (bbb u y)；Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: u、arguments [2]: y | | |
| RDFStatement（任意其他三元组） | RDFsubject (aaa)；RDFpredicate (ppp)；RDFobject (bbb) | Relation | predicate: ppp；arguments [1]: aaa；arguments [2]: bbb | (rdf:Property ppp) |

在可能之处，语句中所含的子句（例如蕴含式的前件与后件）会被展开以便进一步澄清。这些翻译是按序排列的，只有当前面各条都不适用时才使用最后一条。

17.3 OWL 到 CL 的映射

如相关规范所述，万维网本体语言（OWL）实际上是三个紧密相关的方言，而非单一语言；它们共享一组共同的基本定义，但在范围上以及语法形式受限制的程度上互有差异。本规范第 11 章给出的 OWL 元模型意在表示 OWL Full 的抽象语法，但只要施加支持 OWL DL 更受限语义的那些限制，它也能表示 OWL DL 的抽象语法。

[SCL Translation] 中的讨论对 OWL 各方言之间的差异提供了更多洞见。它随后给出了从 OWL 词汇表到 CL 的一个不受限制的翻译，并在共同起点之上针对每个方言加以细化。该讨论提供了若干重要考量，其中包括一系列公理，适用于任何以 OWL 本体为输入的 CL 推理环境。

表 17.5 提供了从 RDFS/OWL 三元组（以元模型三元组构造表示）到相应高层 CL 元模型语句构造的汇总翻译。我们采取这一方法是为了与该翻译保持一致，但也由于在某些情形下被映射的实际上是包含多条 RDFS/OWL 语句的子图，同时这样做可以提高清晰度。在本规范的定稿阶段，将对某些 CL 语句作进一步细化，并补充示例。该翻译假设 17.1 与 17.2 所陈述的公理，以及下列同一性公理：

```
(forall ((x owl:Thing)(y owl:Thing))(iff (owl:differentFrom x y)(not (= x y)) ))
(forall ((x owl:Thing))(not (owl:Nothing x)))
```

注意，涉及注释属性与本体属性的 OWL 断言未被显式覆盖，应使用为 RDF 三元组描述的相同机制，简单地转录为 CL 中的原子断言。

要使用下表翻译一个 OWL/RDF 图，只需为每一个匹配最左两列所指定模式的子图生成相应的 CL。记法 ALLDIFFERENT 用作 n(n-1) 条"不等式"合取的简写，这些不等式断言各项两两不同：

```
[ALLDIFFERENT x1 ... xn]
```

表示：

```
(and
```

246　本体定义元模型（ODM），v1.1

===== [原文第 261 页] =====

```
(not (= x1 x2)) (not (=x1 x3)) ... (not (= x1 xn))
(not (= x2 x3)) ... (not (= x2 xn))
(not (= x3 xn)) ...
...
(not (= xn-1 xn))
)
```

注意，它的否定是一个等词的析取。owl_Property 应读作 owl:DatatypeProperty 与 owl:ObjectProperty 之并的简写。

与 RDFS 翻译不同，此翻译把整个 RDF 子图翻译为逻辑语句。要得到完整的翻译，必须翻译所有匹配的子图，然后用 RDF 翻译把余下的三元组渲染为逻辑原子。注意，图中的一条三元组可能出现在多个子图中；特别地，当基数限制与取值限制一同使用时，owl:onProperty 三元组常常会出现在若干个子图模式中。

表 17.5 - RDFS/OWL 到 CL 元模型的翻译

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:minCardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (rrr x)、consequent: (exists ((x₁ owl:Thing) ... (xₙ owl:Thing)) (and [ALLDIFFERENT x₁ ... xₙ] (ppp x x₁) ...(ppp x xₙ))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:maxCardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (x₁ owl:Thing)、...、Term: (xₙ₊₁ owl:Thing))；Implication：antecedent: (and (rrr x) (ppp x x₁) ...(ppp x xₙ₊₁))、consequent: (not [ALLDIFFERENT x₁ ... xₙ₊₁]) | | (owl:Restriction rrr)、(rdf:Property ppp) |

本体定义元模型（ODM），v1.1　247

===== [原文第 262 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续一）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:cardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (rrr x)、consequent: (exists ((x₁ owl:Thing) ... (xₙ owl:Thing)) (and [ALLDIFFERENT x₁ ... xₙ] (ppp x x₁) ...(ppp x xₙ) (forall ((z owl:Thing))(implies (ppp x z) (or (= z x₁) ... (= z xₙ)))))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:allValuesFrom)；RDFobject (ccc) | Equivalence：lvalue: (rrr x)、rvalue: (forall (y)(implies (ppp x y)(ccc y))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:someValuesFrom)；RDFobject (ccc) | Equivalence：lvalue: (rrr x)、rvalue: (exists (y)(and (ppp x y)(ccc y))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:hasValue)；RDFobject (vvv) | Equivalence：lvalue: (rrr x)、rvalue: (ppp x vvv) | | (owl:Restriction rrr)、(rdf:Property ppp) |

248　本体定义元模型（ODM），v1.1

===== [原文第 263 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续二）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:FunctionalProperty) | Conjunction：UniversalQuantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp x y)(ppp x z))、consequent: (= y z)；——或——Universal Quantification：Binding: (Term: (x owl:Thing)——或——Term: (y rdfs:Literal)、Term: (z rdfs:Literal))；Implication：antecedent: (and (ppp x y)(ppp x z))、consequent: (= y z) | | (owl_Property ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:InverseFunctionalProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp y x)(ppp z x))、consequent: (= y z) | | (owl:ObjectProperty ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:SymmetricProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (ppp y x) | | (owl:ObjectProperty ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:TransitiveProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp x y)(ppp y z))、consequent: (ppp x z) | | (owl:ObjectProperty ppp) |

本体定义元模型（ODM），v1.1　249

===== [原文第 264 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续三）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (ppp)；RDFpredicate (owl:equivalentProperty)；RDFobject (qqq) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (qqq x y) | | (owl_Property ppp)、(owl_Property qqq) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (owl:inverseOf)；RDFobject (qqq) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (qqq y x) | | (owl_Property ppp)、(owl_Property qqq) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:equivalentClass)；RDFobject (ddd) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (ddd x) | | (owl:Class ccc)、(owl:Class ddd) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:disjointWith)；RDFobject (ddd) | Negation：Sentence: (Conjunction: (Sentence: (ccc x)、Sentence: (ddd x))) | | (owl:Class ccc)、(owl:Class ddd) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:complementOf)；RDFobject (ddd) | Implication：antecedent: (ccc x)、consequent: (not(ddd x)) | | (owl:Class ccc)、(owl:Class ddd) |

250　本体定义元模型（ODM），v1.1

===== [原文第 265 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续四）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:intersectionOf)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (and (aaa-1 x) ... (aaa-n x)) | | (owl:Class ccc) |
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:unionOf)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (aaa-1 x) ... (aaa-n x)) | | (owl:Class ccc) |

本体定义元模型（ODM），v1.1　251

===== [原文第 266 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续五）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:oneOf)；RDFobject (lll-1)；RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:Class)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x)) | | (owl:Class ccc) |

252　本体定义元模型（ODM），v1.1
===== [原文第 267 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续六）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:oneOf)；RDFobject (lll-1)；RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:DataRange)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x rdfs:Literal))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x)) | | (owl:DataRange ccc) |

本体定义元模型（ODM），v1.1　253

===== [原文第 268 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续七）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:AllDifferent)；RDFsubject (ccc)；RDFpredicate (owl:distinctMembers)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x))；Sentence: [ALLDIFFERENT aaa-1 ... aaa-n] | | (owl:Class ccc) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdf:type)；RDFobject (bbb) | Relation | predicate: bbb；arguments [1]: aaa | (owl:Class bbb) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:domain)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb u) | | (owl:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:range)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb y) | | (owl:Class bbb)、(rdf:Property aaa) |

254　本体定义元模型（ODM），v1.1

===== [原文第 269 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续八）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subClassOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: (u rdfs:Resource)；Implication：antecedent: (aaa u)、consequent: (bbb u) | | (owl:Class bbb)、(owl:Class aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb u y) | | (rdf:Property bbb)、(rdf:Property aaa) |
| 任意其他三元组的 RDFStatement | RDFsubject (aaa)；RDFpredicate (ppp)；RDFobject (bbb) | Relation | predicate: ppp；arguments [1]: aaa；arguments [2]: bbb | (rdf:Property ppp) |

此外，依所论 OWL 方言（OWL DL 或 OWL Full）的不同，还要假设某些层次公理，例如它们会强化 owl:ObjectProperty 与 owl:DatatypeProperty 之间的区别。对 OWL DL 而言，这些公理还强化类、属性与个体之间的严格分离。为便于比较，现将它们汇总如下。

OWL 层次公理

```
(forall ((x owl:Thing)(y owl:Thing))(iff (owl:sameAs x y)(= x y) ))
(forall (x) (implies (rdfs:Class x) (rdfs:Resource x))
(forall (x) (implies (rdf:Property x) (rdfs:Resource x))
(forall (x) (implies (rdfs:Datatype x) (rdfs:Class x))
(forall (x) (implies (owl:Thing x) (rdfs:Resource x))
(forall (x) (implies (owl_Property x) (rdf:Property x))
(forall (x) (implies (owl:Class x) (rdfs:Class x))
(forall (x) (implies (owl:DataRange x) (rdfs:Class x))
(forall (x) (implies (owl:Restriction x) (owl:Class x))
(forall (x) (implies (owl:ObjectProperty x) (owl_Property x))
(forall (x) (implies (owl:DatatypeProperty x) (owl_Property x))
(forall (x) (implies (owl:Thing x) (rdfs:Resource x))
(forall (x) (not (and (owl:Thing x)(rdfs:Literal x))))
(forall (x) (not (and (owl:Thing x)(owl:Ontology x))))
(forall (x) (not (and (owl:ObjectProperty x)(owl:DatatypeProperty x))))
```

OWL-DL 特有的层次公理

```
(forall (x) (not (and (owl:Thing x)(owl_Property x))))
(forall (x) (not (and (owl:Thing x)(owl:Class x))))
(forall (x) (not (and (owl:Class x)(owl_Property x))))
(forall (x) (not (and (owl:OntologyProperty x)(owl_Property x))))
(forall (x) (not (and (owl:AnnotationProperty x)(owl_Property x))))
```

本体定义元模型（ODM），v1.1　255

===== [原文第 270 页] =====

17.4 RDFS 到 CL 的 MOF QVT 映射

```
transformation RDFS2CL(in src:RDFS,out dest:CL);
configuration property EMBED_TRIPLES := false; -- default value
------------------------------------------------------------------
------------- Conversion of RDF Triples --------------------------
------------------------------------------------------------------
query RDFRessource::isSchemaType() : Boolean =
if self.RDFpredicate.isTypeOf(TypedLiteral)
and self.lexicalForm='xsd:type' then true
else false
endif;

mapping RDFStatement::convertTriple() : AtomicSentence {
init {
result := if EMBED_TRIPLES=true then
self.convertTripleEmbedded()
else
if not self.RDFpredicate.isSchemaType()
then self.convertTripleDirect()
else self.convertTripleDirectWithSchemaType()
endif
endif;
}

mapping RDFStatement::convertTripleDirect() : AtomicSentence {
predicate := self.RDFpredicate.map convertRessource();
arguments := {
self.RDFsubject.map convertRessource();
self.RDFobject.map convertRessource();
};
}

mapping RDFStatement::convertTripleDirectWithSchemaType() : AtomicSentence {
predicate := self.RDFobject.map convertRessource();
arguments := self.RDFsubject.map convertRessource();
end { -- TODO: Add here the implied axioms
}
}

mapping RDFStatement::convertTripleEmbedded() : AtomicSentence {
predicate := new LogicalName('rdf_triple');
arguments := {
self.RDFpredicate.map convertRessource();
self.RDFsubject.map convertRessource();
self.RDFobject.map convertRessource();
};
end { -- axioms
result.parent().phrase += {
self.map addPropertyAxiom();
self.map addPromiscuityAxiom();
};
}
```

256　本体定义元模型（ODM），v1.1

===== [原文第 271 页] =====

```
}
------------------------------------------------------------------
------------- Conversion of RDF Ressources -----------------------
------------------------------------------------------------------
mapping RDFRessource::convertRessource() : Sentence
disjuncts PlainLiteral::convertLiteral,
TypedLiteral::convertLiteral,
Graph::convertGraph
{}

mapping PlainLiteral::convertLiteral() : FunctionalTerm {
operator := new LogicalName("stringInLang");
arguments := {
new LogicalName(self.lexicalForm);
if self.language then new LogicalName(self.language);
};
}

mapping TypedLiteral::convertLiteral() : FunctionalTerm {
operator := new LogicalName(self.datatypeURI);
-- TODO: is datatypeURI a string?
arguments := new LogicalName(self.lexicalForm);
}

mapping Graph::convertGraph() : Sentence {
init {
result := new ExistentialQuantification(
self.statement[#BlankNode]->nodeID->asOrderedSet(),
new Conjunction(self.statement->map convertTriple())
);
}
}
--------------------------------------------------------------------------
---------------- Axioms when embedding triples ---------------------------
--------------------------------------------------------------------------
mapping RDFStatement::addPropertyAxiom() : Sentence {
-- (forall (x y z)(iff (rdf_triple y x z)(and (rdf:Property x)(x y z))))
init {
result := new UniversalQuantification(
Sequence{'x','y','z'},
new Biconditional(
new AtomicSentence('rdf_triple',Sequence{'y','x','z'}),
new Conjunction(
Sequence {
new AtomicSentence('rdf:Property',Sequence{'x'}),
Sequence{'x','y','z'}
}
)
```

本体定义元模型（ODM），v1.1　257

===== [原文第 272 页] =====

```
)
);
}
}

mapping RDFStatement::addPromiscuityAxiom() : Sentence {
-- (forall (x)(rdf:Property x))
init {
result := new UniversalQuantification(
Sequence{'x'},
new AtomicSentence(new LogicalName('rdf:Property'),Sequence{'x'})
);
}
}
-------------------------------------------------------------------
--- Constructor operations for main CL concepts -------------------
-------------------------------------------------------------------
constructor LogicalName(lname:String) {
name := lname;
}
constructor UniversalQuantification(names:Sequence(String),s:Sentence) {
boundName := names->object(n) LogicalName {name:=n;};
body := s;
}
constructor Biconditional(left:Sentence,right:Sentence) {
lvalue := left;
rvalue := right;
}
constructor AtomicSentence(pName:String,args:Sequence(Any)) {
predicate := new LogicalName(pName);
arguments := args->collect(a |
if a.isKindOf(String) then new LogicalName(name=a)
else a endif);
}
constructor Conjunction(lsentence : Sequence(Sentence)) {
conjunct := lsentence;
}
```

258　本体定义元模型（ODM），v1.1
===== [原文第 273 页] =====

18 参考文献（非规范性）

[BCMNP] F. Baader, D. Calvanese, D.L. McGuinness, D. Nardi, P.F. Patel-Schneider editors; The Description Logic Handbook: Theory, Implementation and Applications; Cambridge University Press, January 2003

[CGS] Sowa, J.F., Conceptual Structures: Information Processing in Mind and Machine. Addison-Wesley, Reading, MA, 1984

[DOLCE] A. Gangemi, N. Guarino, C. Masolo, A. Oltramari and L. Schneider, Sweetening Ontologies with DOLCE, 13th International Conference on Knowledge Engineering and Knowledge Management (EKAW02), 1-4 October 2002, Siguenza, Spain

[Fikes & McGuinness] An Axiomatic Semantics for RDF, RDF Schema and DAML+OIL <http://www.ksl.stanford.edu/people/dlm/daml-semantics/abstract-axiomatic-semantics-august2001.html> Fikes, R., McGuinness, D. L., KSL Technical Report KSL-01-01, August 2001

[GE] J. Paul, S. Withanachchi, R. Mockler, M. Gartenfeld, W. Bistline and D. Dologite, Enabling B2B Marketplaces: the case of GE Global Exchange Services, in Annals Of Cases On Information Technology, Hershey, PA : Idea Group, 2003

[GuarWel] N. Guarino and C. Welty, Identity, Unity and Individuality: Towards a Formal Toolkit for Ontological Analysis, in: W. Horn (ed) Proceedings of ECAI-2000: The European Conference on Artificial Intelligence IOS Press, Amsterdam, 2000

[KIF] M. R. Genesereth & R. E. Fikes, Knowledge Interchange Format, Version 3.0 Reference Manual. KSL Report KSL-92-86, Knowledge Systems Laboratory, Stanford University, June 1992

[MSDW] R. Colomb, A. Gerber and M. Lawley, Issues in Mapping Metamodels in the Ontology Definition Metamodel, 1st International Workshop on the Model-Driven Semantic Web (MSDW 2004) Monterey, California, USA. 20-24 September, 2004

[Nary] W3C Defining N-ary Relations on the Semantic Web: Use with Individuals. Working Draft 21 July 2004. http://www.w3.org/TR/2004/WD-swbp-n-aryRelations-20040721/

[ODM RFP] Ontology Definition Metamodel Request for Proposal, OMG Document ad/2003-03-40

[OntoClean] N. Guarino and C. Welty. Evaluating Ontological Decisions with OntoClean, Communications of the ACM, 45(2) (2002) 61-65

[OWL OV] OWL Web Ontology Language Overview, W3C Recommendation 10 February 2004. Deborah L. McGuinness and Frank van Harmelen eds. Latest version is available at: http://www.w3.org/TR/owl-features/

[OWL Reference] OWL Web Ontology Language Reference. W3C Recommendation 10 February 2004, Mike Dean, Guus Schreiber, eds. Latest version is available at http://www.w3.org/TR/owl-ref/

本体定义元模型（ODM），v1.1　259

===== [原文第 274 页] =====

[OWL XML Syntax] OWL Web Ontology Language XML Presentation Syntax. Masahiro Hori, Jérôme Euzenat, and Peter F. Patel-Schneider, Editors. W3C Note, 11 June 2003. Latest version is available at http://www.w3.org/TR/owl-xmlsyntax/

[PartWhole] W3C Simple part-whole relations in OWL Ontologies. W3C Working Draft 15 January 2005. http://www.cs.man.ac.uk/~rector/swbp/simple-part-whole/simple-part-whole-relations-v0-2.html

[RDF/TM] W3C A survey of RDF/Topic Maps Interoperability Proposals W3C Working Draft 29 March, 2005. Latest version is available at http://www.w3.org/TR/2005/WD-rdftm-survey-20050329

[Rose] IBM Rational Rose, http://www-130.ibm.com/developerworks/rational/products/rose

[SCL Translation] Translating Semantic Web Languages into SCL, Patrick Hayes, IHMC, November 2004. Latest version available at http://www.ihmc.us/users/phayes/CL/SW2SCL.htm

[UML2.1 Infra] Unified Modeling Language: Infrastructure, version 2.1. OMG Specification, ptc/06-04-03. Latest version (convenience document) is available at http://www.omg.org/docs/ptc/06-04-03.pdf

[UML2.1] Unified Modeling Language: Superstructure, version 2.1. OMG Specification, ptc/06-04-02. Latest version (convenience document) is available at http://www.omg.org/docs/ptc/06-04-02.pdf

[WinChafHerr] M. Winston, R. Chaffin, and D. Herrmann, (1987). A taxonomy of part-whole relations. Cognitive Science 11, 417-444

[XSCHD] XML Schema Datatypes in RDF and OWL, W3C Working Group Note 14 March 2006, Jeremy J. Carroll, Jeff Z. Pan, eds. Latest version is available at http://www.w3.org/TR/swbp-xsch-datatypes/

260　本体定义元模型（ODM），v1.1

===== [原文第 275 页] =====

附录 A

RDF 与 OWL 的基础库（M1）

（规范性）

A.1 引言

本附录包含若干库：(1) 配合 RDF 元模型使用的 M1 库；(2) 在 RDF 库之外配合 OWL 元模型使用的 M1 库；(3) 配合 RDF 档案使用的模型库；(4) 在 RDF 档案模型库之外配合 OWL 档案使用的模型库。

A.2 RDF 元模型库元素

RDF 或 OWL 元模型的 M1 实例通常需要将某些内建资源用作若干 M2 类的 M1 实例。表 A.1 给出了一个基础库，其中包含配合 RDF 元模型使用时可能需要的资源。

表 A.1 - 供 RDF 元模型使用的基础库（M1）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| RDF Model Library | UML::Package | 无 | 包含本表所定义的一组 M1 模型元素 |
| nil | RDF::RDFS::RDFList | 无 | RDFfirst 的值为 nil；RDFrest 的值为 nil；RDFList 的特殊实例——空列表 |
| label | RDF::RDFS::RDFProperty | language: String [0..1] | label 是 RDFSResource 的可选属性；label 属性的值必须是 UML::LiteralString；资源的人类可读标签 |
| comment | RDF::RDFS::RDFProperty | language: String [0..1] | comment 是 RDFSResource 的可选属性；comment 属性的值必须是 UML::LiteralString；与资源相关联的人类可读注释 |
| seeAlso | RDF::RDFS::RDFProperty | 无 | seeAlso 是 RDFSResource 的可选属性；其类型也必须是 RDFSResource；一个引用，提供关于对其进行分类的资源的进一步信息 |
| isDefinedBy | RDF::RDFS::RDFProperty | 无 | isDefinedBy 是 seeAlso 的子属性；一个引用，提供关于对其进行分类的资源的定义性信息 |

本体定义元模型（ODM），v1.1　261

===== [原文第 276 页] =====

表 A.1 - 供 RDF 元模型使用的基础库（M1）（续）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| _1, _2, _3, _4, _5, _6, _7, _8, _9, _10 等 | RDF:RDFS::RDFSContainer MembershipProperty | 无 | 有序属性（即这些属性本身按其编号排序，编号实质上是索引），表明其宾语是作为其主语的容器的成员；RDFSContainerMembershipProperty 的每个实例都是 member 的子属性 |
| value | RDF::RDFBase::RDFProperty | 无 | RDFProperty 的一个特出实例，无特定解释。 intended 用于例如指示一组属性中的主值，其余属性提供语境（例如单位）。在 ODM 中已弃用。 |
| XMLLiteral | RDF::RDFS::RDFSDatatype | XMLLiteral 的 datatypeURI 值为 http://www.w3.org/1999/02/22-rdf-syntax-ns#XMLLiteral | 一个特出的 RDF 数据类型，是 TypedLiteral 的子类，用于把 XML 嵌入 RDF |

XML Schema 数据类型的一个子集（在其中规定）也可用于 RDF。我们把它们放在一个单独的 M1 包中提供。其余所有数据类型都被认为不适合与 RDF 一起使用，不应使用。

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| XSD Model Library | UML::Package | 无 | 包含本表所定义的一组 M1 模型元素的包 |
| string | RDF::RDFS::RDFSDatatype | string 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#string | TypedLiteral 的子类 |
| boolean | RDF::RDFS::RDFSDatatype | boolean 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#boolean | TypedLiteral 的子类 |
| decimal | RDF::RDFS::RDFSDatatype | decimal 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#decimal | TypedLiteral 的子类 |
| float | RDF::RDFS::RDFSDatatype | float 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#float | TypedLiteral 的子类 |
===== [原文第 277 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续一）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| dateTime | RDF::RDFS::RDFSDatatype | dateTime 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#dateTime | TypedLiteral 的子类 |
| time | RDF::RDFS::RDFSDatatype | time 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#time | TypedLiteral 的子类 |
| date | RDF::RDFS::RDFSDatatype | date 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#date | RDFSLiteral 的子类 |
| gYearMonth | RDF::RDFS::RDFSDatatype | gYearMonth 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gYearMonth | RDFSLiteral 的子类 |
| gYear | RDF::RDFS::RDFSDatatype | gYear 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gYear | RDFSLiteral 的子类 |
| gMonthDay | RDF::RDFS::RDFSDatatype | gMonthDay 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gMonthDay | RDFSLiteral 的子类 |
| gDay | RDF::RDFS::RDFSDatatype | gDay 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gDay | RDFSLiteral 的子类 |
| gMonth | RDF::RDFS::RDFSDatatype | gMonth 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gMonth | RDFSLiteral 的子类 |
| hexBinary | RDF::RDFS::RDFSDatatype | hexBinary 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#hexBinary | RDFSLiteral 的子类 |
| base64Binary | RDF::RDFS::RDFSDatatype | base64Binary 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#base64Binary | RDFSLiteral 的子类 |
| anyURI | RDF::RDFS::RDFSDatatype | anyURI 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#anyURI | RDFSLiteral 的子类 |
| normalizedString | RDF::RDFS::RDFSDatatype | normalizedString 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#normalizedString | RDFSLiteral 的子类 |
| token | RDF::RDFS::RDFSDatatype | token 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#token | RDFSLiteral 的子类 |

本体定义元模型（ODM），v1.1　263

===== [原文第 278 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续二）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| language | RDF::RDFS::RDFSDatatype | language 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#language | RDFSLiteral 的子类 |
| NMTOKEN | RDF::RDFS::RDFSDatatype | NMTOKEN 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#NMTOKEN | RDFSLiteral 的子类 |
| Name | RDF::RDFS::RDFSDatatype | Name 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#Name | RDFSLiteral 的子类 |
| NCName | RDF::RDFS::RDFSDatatype | NCName 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#NCName | RDFSLiteral 的子类 |
| integer | RDF::RDFS::RDFSDatatype | integer 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#integer | RDFSLiteral 的子类 |
| nonPositiveInteger | RDF::RDFS::RDFSDatatype | nonPositiveInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#nonPositiveInteger | RDFSLiteral 的子类 |
| negativeInteger | RDF::RDFS::RDFSDatatype | negativeInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#negativeInteger | RDFSLiteral 的子类 |
| long | RDF::RDFS::RDFSDatatype | long 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#long | RDFSLiteral 的子类 |
| int | RDF::RDFS::RDFSDatatype | int 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#int | RDFSLiteral 的子类 |
| short | RDF::RDFS::RDFSDatatype | short 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#short | RDFSLiteral 的子类 |
| byte | RDF::RDFS::RDFSDatatype | byte 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#byte | RDFSLiteral 的子类 |
| nonNegativeInteger | RDF::RDFS::RDFSDatatype | nonNegativeInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#nonNegativeInteger | RDFSLiteral 的子类 |
| unsignedLong | RDF::RDFS::RDFSDatatype | unsignedLong 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedLong | RDFSLiteral 的子类 |

264　本体定义元模型（ODM），v1.1

===== [原文第 279 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续三）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| unsignedInt | RDF::RDFS::RDFSDatatype | unsignedInt 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedInt | RDFSLiteral 的子类 |
| unsignedShort | RDF::RDFS::RDFSDatatype | unsignedShort 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedShort | RDFSLiteral 的子类 |
| unsignedByte | RDF::RDFS::RDFSDatatype | unsignedByte 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedByte | RDFSLiteral 的子类 |
| positiveInteger | RDF::RDFS::RDFSDatatype | positiveInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#positiveInteger | RDFSLiteral 的子类 |

A.3 OWL 元模型库元素

表 A.3 给出了一个基础库，其中包含配合 OWL 元模型使用时可能需要的资源。

表 A.3 - 供 OWL 元模型使用的基础库（M1）

| **M1 对象** | **元类** | **属性** | **描述、约束** |
|---|---|---|---|
| OWL Model Library | UML::Package | | 包含本表所定义的一组 M1 模型元素 |
| Nothing | OWL::OWLBase::OWLClass | [1] Nothing 是每个 OWLClass 实例的 RDFSsubclassOf（子类）；[2] Thing 是 Nothing 的补 | |
| Thing | OWL::OWLBase::OWLClass | [1] 每个 OWLClass 实例都是 Thing 的 RDFSsubclassOf；[2] Thing 是每个 OWLObjectProperty 实例的默认定义域与值域；[3] Thing 是每个 OWLDatatypeProperty 实例的默认定义域 | |
| versionInfo | OWL::OWLBase::OWLAnnotationProperty | | |
| RDF Model Library::label | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 label |
| RDF Model Library::comment | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 comment |
| RDF Model Library::seeAlso | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 seeAlso |
| RDF Model Library::isDefinedBy | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 isDefinedBy |

本体定义元模型（ODM），v1.1　265

===== [原文第 280 页] =====

A.4 RDF 的 UML 档案库元素

表 A.4 给出了一个基础库，其中包含可在 RDF 档案之外并配合 RDF 档案使用的资源。我们没有为这些元素另建单独的包，而是用它们扩充 14.2 所述的 RDF 档案包。

在下表中：

- 第一列"M1 对象"表示正被描述的模型库中的元素。

- 第二列"基类与构造型"：基类是该 M1 对象作为其实例的 UML 元模型元素，构造型（若有）是施加于该 M1 对象的构造型。

- 第三列"父"：若该 M1 对象本身是分类器，此列表示泛化该 M1 对象的分类器。

- "属性"列给出该 M1 对象（当其为分类器时）的 UML 属性。

- 最后，"描述、约束"列描述该 M1 对象，并标识该对象上的附加约束（若有）。

表 A.4 - 供 RDF 档案使用的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| _1, _2, _3, _4, _5, _6, _7, _8, _9, _10 等 | UML::Property、UML:Association；«rdfsContainerMembershipProperty» | | | 有序属性（即这些属性本身按其编号排序，编号实质上是索引），表明其宾语是作为其主语的容器的成员 |
| nil | UML::InstanceSpecification；无构造型 | | | [1] 该实例规格的分类器必须是 RDFList；[2] first 属性的值必须是 nil；[3] rest 属性的值必须是 nil；RDFList 的特殊实例——空列表 |
| RDFAlt | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"替代"（Alternative）容器的类。按惯例用 «rdfAlt» 向人类读者指明：典型的处理是从容器的成员中选择一个。容器的第一个成员（即 rdf:_1 属性的值）是默认选择 |
| RDFBag | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"包"（Bag）容器的类。按惯例用它表明该容器预期是无序的并允许重复成员 |

266　本体定义元模型（ODM），v1.1

===== [原文第 281 页] =====

表 A.4 - 供 RDF 档案使用的基础库（M1）（续）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| RDFList | UML::Datatype；无构造型 | | uriRef: String [1]——该列表的 URI 引用；first: [0..1]——代表列表中第一个元素的资源；rest: RDFList [0..1]——除去原列表第一个元素后的一个子列表 | 本类表示 RDF 集合（按惯例称为列表）及其他类列表结构的描述，对应 10.6.3（"RDFList"）。[1] uriRef 属性的值必须是由 «uriReference» 施加构造型的 UML::LiteralString；[2] first 属性的值必须是由 «rdfsResource» 施加构造型的某物的实例；[3] rest 属性的值必须是 RDFList 的实例 |
| RDFSContainer | UML::Datatype；无构造型 | | uriRef: String [1]——该容器的 URI 引用 | 这是 RDF 容器各类的超类，对应 10.6.4（"RDFSContainer"）。[1] uriRef 属性的值必须是由 «uriReference» 施加构造型的 UML::LiteralString |
| RDFSeq | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"序列"（Sequence）容器的类。按惯例用它表明：容器成员属性的数值排序预期是有意义的 |
| value | UML::Property；无构造型 | | | RDFProperty 的一个特出实例，无特定解释。预期用于例如指示一组属性中的主值，其余属性提供语境（例如单位）。在 ODM 中已弃用 |

表 A.5 给出了一个基础库，定义可供 RDF 与 OWL 档案使用的 XML Schema 数据类型集合。其余所有数据类型都被认为不适合与 RDF 一起使用，不应使用。

本体定义元模型（ODM），v1.1　267
===== [原文第 282 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| XSD Library | UML::Package | | | 包含本表所定义的一组 M1 模型元素的包 |
| string | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#string." |
| boolean | UML::Datatype；«rdfsDatatype» | | | [1] boolean 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#boolean." |
| decimal | UML::Datatype；«rdfsDatatype» | | | [1] decimal 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#decimal." |
| float | UML::Datatype；«rdfsDatatype» | | | [1] float 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#float." |
| double | UML::Datatype；«rdfsDatatype» | | | [1] double 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#double." |
| dateTime | UML::Datatype；«rdfsDatatype» | | | [1] dateTime 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#dateTime." |
| time | UML::Datatype；«rdfsDatatype» | | | [1] time 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#time." |
| date | UML::Datatype；«rdfsDatatype» | | | [1] date 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#date." |
| gYearMonth | UML::Datatype；«rdfsDatatype» | | | [1] gYearMonth 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gYearMonth." |
| gYear | UML::Datatype；«rdfsDatatype» | | | [1] gYear 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gYear." |

268　本体定义元模型（ODM），v1.1

===== [原文第 283 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续一）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| gMonthDay | UML::Datatype；«rdfsDatatype» | | | [1] gMonthDay 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gMonthDay." |
| gDay | UML::Datatype；«rdfsDatatype» | | | [1] gDay 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gDay." |
| gMonth | UML::Datatype；«rdfsDatatype» | | | [1] gMonth 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gMonth." |
| hexBinary | UML::Datatype；«rdfsDatatype» | | | [1] hexBinary 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#hexBinary." |
| base64Binary | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#base64Binary."（译注：此处原文即为 "for string"，应为 "for base64Binary" 之误） |
| anyURI | UML::Datatype；«rdfsDatatype» | | | [1] anyURI 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#anyURI." |
| normalizedString | UML::Datatype；«rdfsDatatype» | | | [1] normalizedString 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#normalizedString." |
| token | UML::Datatype；«rdfsDatatype» | | | [1] token 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#token." |
| language | UML::Datatype；«rdfsDatatype» | | | [1] language 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#language." |
| NMTOKEN | UML::Datatype；«rdfsDatatype» | | | [1] NMTOKEN 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#NMTOKEN." |
| Name | UML::Datatype；«rdfsDatatype» | | | [1] Name 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#Name." |

本体定义元模型（ODM），v1.1　269

===== [原文第 284 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续二）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| NCName | UML::Datatype；«rdfsDatatype» | | | [1] NCName 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#NCName." |
| integer | UML::Datatype；«rdfsDatatype» | | | [1] integer 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#integer." |
| nonPositiveInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#nonPositiveInteger."（译注：此处原文即为 "for string"，应为该行数据类型名之误） |
| negativeInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#negativeInteger."（译注：同上） |
| long | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#long."（译注：同上） |
| int | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#int."（译注：同上） |
| short | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#short."（译注：同上） |
| byte | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#byte."（译注：同上） |
| nonNegativeInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#nonNegativeInteger."（译注：同上） |
| unsignedLong | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedLong."（译注：同上） |
| unsignedInt | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedInt."（译注：同上） |

270　本体定义元模型（ODM），v1.1

===== [原文第 285 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续三）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| unsignedShort | UML::Datatype；«rdfsDatatype» | | | [1] unsignedShort 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedShort." |
| unsignedByte | UML::Datatype；«rdfsDatatype» | | | [1] unsignedByte 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedByte." |
| positiveInteger | UML::Datatype；«rdfsDatatype» | | | [1] positiveInteger 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#positiveInteger." |

A.5 OWL 的 UML 档案库元素

表 A.6 给出了一个基础库，其中包含可在 OWL 档案之外并配合 OWL 档案使用的资源。我们没有为这些元素另建单独的包，而是用它们扩充 14.3 所述的 OWL 档案包。

表 A.6 - 供 OWL 档案使用的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| Nothing | UML::Class；«owlClass» | | | [1] Nothing 被每个由 «owlClass» 施加构造型的 M1 类泛化；[2] Nothing 与 Thing 之间存在 «complementOf» 约束 |
| Thing | UML::Class；«owlClass» | | | [1] Thing 泛化每个由 «owlClass» 施加构造型的 M1 类 |

本体定义元模型（ODM），v1.1　271

===== [原文第 286 页] =====

272　本体定义元模型（ODM），v1.1

===== [原文第 287 页] =====

附录 B

概念级实体关系建模

B.1 概述

从 ODM 的视角看，UML 被视为一种基本的概念建模语言。它经常被用于这一目的，而且对于把既有制品当作本体建模的基础加以利用也至关重要——要么迁移到 ODM 所表示的某种本体专用语言，要么与以这些语言表示的其他组件集成。许多可为本体开发所利用的资源并不是用 UML 建模的，而是用实体-关系（Entity-Relationship）体系的某种方言建模的。ODM 团队曾考虑纳入一个 ER 元模型，但最终出于以下几个原因没有这样做：(1) ER 没有现成的 ISO 或其他标准参照（而本书收录的其余每种概念建模语言都有），(2) 各类工具实现的实体关系建模"方言"众多，却没有哪些判别性特征值得在 ODM 概念 ER 元模型中实现，(3) 我们认为，开发这种元模型的合适场合是即将开展的信息建模工作，该工作最终将取代当前的公共仓库元模型（Common Warehouse Metamodel，CWM）。

即便如此，团队也认为：

- 相当大比例的概念建模是在 ER 框架内完成的。
- 这种情况将无限期地持续下去。
- ER 风格的建模与 UML 中的逻辑建模足够相似，因此提供一个描述从 ER 到 UML 和 ODM 的一般映射策略的附录会很有用。

本说明性附录展示了常见 ER 构造与可比 UML 构造之间的关系。ER 建模中唯一与 UML 没有紧密对应的方面是标识符（identifier）的概念。这里，我们描述一个足以表示 ER 标识符的可选包。

B.2 基本构造：实体、属性、联系

ER 的基本构造直接对应于 UML 构造：

- 实体（entity）或实体类型对应于类。
- 属性（attribute）对应于属性（Attribute，即作为类的 ownedAttribute 的一个 Property）。
- 属性的值集或域对应于该 Property 的类型。
- 复合属性拥有一个域，该域对应于一个自身拥有属性的类型（在 UML 中）。
- 联系（relationship）或联系类型对应于关联（association）。
- 联系中的角色对应于某个 memberEnd 处的属性（Property）。
- 可以拥有属性、或自身参与其他联系的联系，对应于关联类（association class）。

B.3 基数约束

ER 中的许多构造对应于 UML 的多重性约束。

本体定义元模型（ODM），v1.1　273

===== [原文第 288 页] =====

- 多值属性对应于最大多重性大于 1 的属性。
- 可为空的属性对应于最小多重性为 0 的属性。
- 实体扮演某一角色时的全参与（total participation），对应于相应属性上大于 0 的最小多重性。
- 实体扮演某一角色时的部分参与（partial participation），对应于相应属性上最小多重性为 0。
- 基数比为"一"时，对应于相应属性上最大多重性为 1。
- 基数比为"多"时，对应于相应属性上最大多重性为 '*'。
- 基数约束的 min-max 记法与 UML 的多重性记法大致对应，略有差异。在 ER 中，这些约束指的是扮演该角色的实体实例中能够出现在联系集里的实例数目。在 UML 中，多重性指的是该属性类型的类的实例中，能够与其它成员端实例的某个固定集合相关联的实例数目。因此对于二元联系，min-max 基数对应于对面属性的多重性。对于度大于 2 的联系，ER 的 min-max 基数约束与 UML 多重性之间没有简单的对应关系。

B.4 泛化

增强型 ER（EER）体系拥有泛化/特化机制，与 UML 中的相应机制对应。特化的不相交性与完备性约束分别对应于 UML PowerTypes 包中 GeneralizationSet 的 isDisjoint 与 isCovering 属性。

B.5 标识

ER 建模中为 UML 所缺失的一个主要特性是标识（identity）的概念。MOF 有一个基元标识构造，即 Identities 包中 Property 的 isID 属性，但 UML 完全不支持标识。

ER 中以若干方式支持标识：

- 实体实例可以由一个属性（键，key）标识，或由一组属性的复合（复合键，compound key）标识。
- 实体实例可以由与其有联系的另一实体的键来标识。例如，在一种不允许联系拥有属性的 ER 方言中，"学生因选修某课程而获得一个成绩"这一事实可以这样建模：把选课视为一个实体，由它所关联的学生实体与课程实体的键共同标识。
- 在弱实体（weak entity）这一特殊情形中，实体实例由局部属性（部分键，partial key）与它通过标识性联系所关联的另一（标识者或属主）实体的键复合标识。

ER 的标识特性可以由下面这个可纳入 UML 的 MOF 包来支持。Class 与 Property 均来自 UML2 的 Classes 图，而 NamedElement 来自 UML2 Kernel 包的 Namespaces 图。

274　本体定义元模型（ODM），v1.1

===== [原文第 289 页] =====

[图：标识符（键）图，图见原文档]

图 B.1 - 标识符（键）图

B.5.1 标识符（Identifier）

描述

把一个类与构成该类（可能为复合的）键的一个或多个属性连接起来。Identifier 的实例由属性 identifiedClass 连同来自 NamedElement 的 name 共同标识。如果与某个 Class 实例相关联的 Identifier 实例只有一个，则 name 可以缺省。

属性

- 无附加属性。

关联

- identifiedClass [1]：被标识的类。
- identifyingProperty [1..n]：构成该标识符的一个或多个属性的集合。

约束

若 Identifier 的 identifiedClass 拥有多于一个标识符，则 Identifier 必须有名称。

```
context Identifier inv:
(self.identifiedClass.identifier->sizeOf()>1)implies (self.name->
exists(n : string | (self.identifiedClass.identifier.name->
forAll(m: string | m = n implies
(self = self.identifiedClass.identifier))
)
)
)
```

该类的所有标识属性必须与被标识的类或其某个超类相关联，要么作为所属属性，要么作为某个关联另一 memberEnd 处属性的类型。

本体定义元模型（ODM），v1.1　275

===== [原文第 290 页] =====

```
context Identifier inv:
(self.identifyingProperty-> forAll(p:Property |
(self.identifiedClass.ownedAttribute->(exists (pp:Property | pp= p)) or
(self.allparents().ownedAttribute->exists(pp:Property | pp= p)) or
(self.identifiedClass.oclIsKindOf(p.opposite.type))
))
```

B.6 标识档案

UML 的一个可选包若没有某种绘制方法，就不会很有用。获得记法的最容易的途径是定义一个档案。

若把 Class 与 Identifier 固定下来，我们就得到一个 Property 的集合。因此，把 Identifier 档案化为元类 Property 的扩展是有意义的，如图 B.2 所示。

[图：标识档案，图见原文档]

图 B.2 - 标识档案

标记值

- alt : string —— 当给定类存在多于一个标识符时，备选标识符实例的名称。

B.7 示例

我们在图 B.3 中给出一个使用标识符的示例，采用图 B.2 规定的记法。该应用记录类似奥运会这样的体育竞赛的成绩。

Team 与 Event 由单个属性标识：Team 用 country，Event 用 eID。

Competitor 拥有单个复合标识符，即属性 cName 与属性 team。该标识符带有标记 'a' 作为 alt。

CompetesIn 没有标识符。其实例由 OID 标识，这对 UML 类来说是惯例。不过，它也可以由属性 competitor 与 event 的复合来标识。

CompetesIn 的子类 MedalAwarded 确实拥有一个标识符，即属性 medal 与其超类 CompetesIn 的属性 event。该标识符带有标记 'b' 作为 alt。

Competitor 的子类 MedalWinner 有一个附加标识符，带有标记 'c' 作为 alt。除了从其超类 Competitor 继承的标识符之外，MedalWinner 的实例还由属性 wins 标识。因此，奖牌获得者由 MedalAwarded 的标识符标识，即 medal 与 event。

严格说来，MedalAwarded 的标识符并不需要 alt 标记 'b'，因为该类只有一个标识符。使用该标记是为了提高可读性。

276　本体定义元模型（ODM），v1.1

===== [原文第 291 页] =====

[图：标识符用法示例，图见原文档]

图 B.3 - 标识符用法示例

本体定义元模型（ODM），v1.1　277

===== [原文第 292 页] =====

278　本体定义元模型（ODM），v1.1

===== [原文第 293 页] =====

附录 C

描述逻辑元模型

C.1 引言

本附录通过详细阐述一个示例性的描述逻辑元模型来介绍描述逻辑（Description Logics，DL）。

描述逻辑（DL）元模型定义了一种基本的、最小约束的 DL。在使用中，DL 通常出现在知识表示系统的知识库中，如图 C.1 所示。

[图：知识表示系统，图见原文档]

图 C.1 - 知识表示系统

DL 知识库传统上分为三个主要部分：

1. 术语或模式，即应用领域的词汇表，称为"TBox"。
2. 断言，即用该词汇表表达的具名个体，称为"ABox"。
3. 描述语言，定义用于构建表达式的词项与运算符。

注意，TBox 与 ABox 元素在应用领域中代表两个不同的元层级。

本体定义元模型（ODM），v1.1　279

===== [原文第 294 页] =====

C.2 容器

该 DL 元模型的基本包含性构造如图 C.2 所示，通过 TBox 与 ABox 元素提供，它们直接对应于描述逻辑中的 TBox 与 ABox 概念。

[图：基本包含性构造，图见原文档]

图 C.2 - 基本包含性构造

C.2.1 TBox

描述

一个 TBox 包含 DL 模型的全部术语。TBox 可以包含 Term 以及 Term 的任何子类。注意，这包括了 Instance，以便支持把预定义的、明确划定的实例作为 ABox 中的"特殊词项"。OWL Thing 就是一个例子。

关联

- Containment.content[0..n]: Term —— 该 TBox 所包含的术语。
- instances[0..n]: ABox —— 使用本 TBox 中的词项与实例的那个 TBox。
- terminology[1]: TBox —— 包含本 TBox（或 ABox）所用术语的 TBox。

C.2.2 ABox

描述

一个 ABox 包含 DL 模型的全部实例。ABox 扩展 TBox，并将其内容限制为只能是 Instance 的子类。

关联

- Containment.content[0..n]: Instance —— 该 ABox 所包含的实例，重定义了来自 TBox 的包含关系。

280　本体定义元模型（ODM），v1.1
===== [原文第 295 页] =====

语义

ABox 中的所有实例都恰好使用来自某一个 TBox 的术语来表达。

C.3 概念与角色

C.3.1 元素（Element）

描述

Element 是 DL 中所有原子组成部分的抽象基类，如图 C.3 所示。它定义了唯一标识的概念，使得可以用该标识符来引用元素。

[图：元素模型，图见原文档]

图 C.3 - 元素模型

属性

- UniqueIdentifier: String —— 唯一地标识一个 Element，且所有元素都由单个值标识。也就是说，若两个 Element 的 UniqueIdentifier 不同，则这两个 Element 不同。注意这与 URI 不同。UniqueIdentifier 是必需的。

C.3.2 概念（Concept）

描述

概念是一个实例集合，这些实例被定义为具有某些共同之处。

本体定义元模型（ODM），v1.1　281

===== [原文第 296 页] =====

概念是 Element 的特化。

相近术语

类（Class）、实体（Entity）、主题（Topic）、类型（Type）

关联

- isA.member: Individual[0..n] —— 构成该概念外延的个体集合。

C.3.3 实例（Instance）

描述

Instance 为所有 ABox 构造提供抽象基类。Instance 是 Term 的特化。

相近术语

对象（Object）、实例化（Instantiation）

C.3.4 角色（Role）

描述

角色是二元组——具体地说是（subject, object）——的集合，这些二元组断言主语的角色由宾语满足。角色是 Element 的特化。

相近术语

关联（Association）、属性（Attribute）、属性（Property）、槽（Slot）

关联

- isA.member: Assertion[0..n] —— 构成该概念外延的断言集合。

C.3.5 个体（Individual）

描述

个体是概念的一个实例。个体是 Instance 的特化。

相近术语

对象（Object）

关联

- isA.type: Concept[1..n] —— 以该个体为成员的诸概念集合。

282　本体定义元模型（ODM），v1.1

===== [原文第 297 页] =====

C.3.6 断言（Assertion）

描述

断言是作为角色实例的具体二元组。断言是 Instance 的特化。

相近术语

链接（Link）、陈述（Statement）、事实（Fact）

关联

- subject.subject: Instance[1] —— 作为该断言主语的 Instance。
- object.object: Instance[1] —— 作为该断言宾语的 Instance。
- sA.type: Concept[1..n] —— 以该断言为成员的 Role 集合。
- predicate: Instance[1] —— 对该断言所实例化的角色的派生引用。（图中未显示。）

C.4 数据类型

C.4.1 数据类型（Datatype）

描述

数据类型是概念的特化。数据类型是这样一种概念：其成员除其取值外没有别的标识，也就是说，数据类型的成员是字面量，如图 C.4 所示。数据类型可以表示基元类型，例如 integer、string 或 boolean；也可以表示用户定义类型，例如 time-interval 或 length-in-meters。

[图：DataType 模型，图见原文档]

图 C.4 - DataType 模型

关联

- isA.member: Literal[0..n] —— 作为该数据类型成员的字面量集合。

本体定义元模型（ODM），v1.1　283

===== [原文第 298 页] =====

C.4.2 字面量（Literal）

描述

字面量是数据类型实例的规格。从 Element 继承而来的 UniqueIdentifier，对一个字面量而言，由该字面量的值本身唯一定义。

属性

- value: Any —— 该字面量的依赖于实现与数据类型的值。

关联

- type: Datatype[0..n] —— 该字面量作为其成员的数据类型集合（可能为空）。

约束

把 Concept.type 的范围限制为一组数据类型。

语义

Element.UniqueIdentifier 与 Literal.value 之间有函数关系。

Literal.value 与 Element.UniqueIdentifier 之间有函数关系。

C.5 集合

C.5.1 集合（Collection）

描述

集合（Collection）是概念的特化。集合允许把实例聚为一组，并作为单个整体来引用。Collection 的类图如图 C.5 所示。

284　本体定义元模型（ODM），v1.1

===== [原文第 299 页] =====

集合在概念上是一个"袋"（bag），即无序且允许成员重复。

[图：集合模型，图见原文档]

图 C.5 - 集合模型

相近术语

容器（Container）；以及序列（Sequence）、列表（List）、袋（Bag）、集（Set）等具体类型。

关联

- isA.member: Extent[0..n] —— 特定种类集合的实例集合。

C.5.2 列表（List）

描述

列表是集合（Collection）的特化。列表要求集合中的成员实例按用户定义的方式排序。

语义

对列表的所有成员 a_i、a_j，存在比较函数 C()，使得当 i < j 时 C(a_i) < C(a_j)。

C.5.3 集（Set）

描述

集是集合（Collection）的特化。集要求集合中的成员实例是唯一的。

语义

对列表的所有成员 a_i、a_j，存在恒等函数 I()，使得当且仅当 i = j 时 I(a_i) = I(a_j)。

本体定义元模型（ODM），v1.1　285

===== [原文第 300 页] =====

C.5.4 外延（Extent）

描述

外延是 Instance 的特化。外延是某种特定类型集合的全部实例的集合，例如所有字母顺序列表（Alphabetical-List）的集合。

关联

- containment.contains: Instance[0..n] —— 处于该集合实例之中的那些实例。
- isA.type: Collection —— 以该外延为成员的诸集合集合。

C.6 表达式与构造子

表达式提供了为 TBox 元素构建类定义与蕴涵的机制。它们为更具表达力的约束与规则语言提供了挂钩。

许多常见的表达式构造子如图 C.6 所示，作为 Constructor 的特化提供。

[图：Constructor 的特化，图见原文档]

图 C.6 - Constructor 的特化

286　本体定义元模型（ODM），v1.1

===== [原文第 301 页] =====

C.6.1 词项（Term）

描述

词项是用于构建表达式的组成成分。它们是大多数 DL 类的抽象根类，仅排除 ABox、TBox 与构造子。

相近术语

词（Word）、组成成分（Component）

属性

- Identifier: String [0..1] —— 该词项的可选标识符。

C.6.2 表达式（Expression）

描述

表达式是 DL 知识库描述语言（图 C.1 所示）的表示。表达式是 Term 的扩展，同时又由 Term 经构造子构建而成。这样就可以创建任意复杂的表达式。

相近术语

陈述（Statement）、公式（Formula）

关联

- term_1: Term[1] —— 该构造子所需的词项。
- term_2: Term[0..1] —— 该构造子的可选词项。
- constructor: Constructor[1] —— 施加于这些词项的单目或双目运算符。

C.6.3 构造子（Constructor）

描述

构造子是用于构建表达式的运算符。构造子可以是单目的（monadic）或双目的（dyadic）。

注意，各个具体的构造子特化可能具有此处未详述的附加语义与限制。

相近术语

运算符（Operator）

语义

- 单目构造子有 term_2.multiplicity = 0
- 双目构造子有 term_2.multiplicity = 1

本体定义元模型（ODM），v1.1　287

===== [原文第 302 页] =====

C.6.4 交（Intersection）

描述

交构造子是一个双目构造子。其结果是同时属于左词项与右词项成员的实例集合。

C.6.5 否定（Negation）

描述

否定构造子是一个单目构造子。其结果是包含所有不属于右词项的实例的集合。

C.6.6 并（Union）

描述

并构造子是一个双目构造子。其结果是包含属于左词项或右词项任一成员的实例的集合。

C.6.7 量词（Quantifier）

描述

量词是构造子的特化。它是单目构造子。量词是这样一种运算符：通过在逻辑公式中指明数量来绑定角色断言的数目。

C.6.8 全称（ForAll）

描述

ForAll 是 Quantifier 的特化。ForAll 规定 term_1 的所有成员对指定角色都必须具有绑定值。

C.6.9 存在（Existential）

描述

Existential 是 Quantifier 的特化。Existential 规定 term_1 的至少一个成员对指定角色具有绑定值。

C.6.10 数量限制（NumberRestriction）

描述

NumberRestriction 是 Quantifier 的特化。NumberRestriction 规定指定数目的成员对指定角色具有值，类似于基数或多重性。

NumberRestriction 的进一步特化可以包括上界、下界与精确数目的规格。

288　本体定义元模型（ODM），v1.1
===== [原文第 303 页] =====

C.6.11 定义（Definition）

描述

Definition 是 Constructor 的特化。它是双目的。Definition 在公理中用于把左词项定义为恰好等于右词项。

C.6.12 蕴涵（Implication）

描述

Implication 是 Constructor 的特化。它是双目的。Implication 是 term_1 与 term_2 之间的逻辑关系，断言若 term_1 为真则 term_2 为真。

C.6.13 包含（Inclusion）

描述

Inclusion 是 Constructor 的特化。它是双目的。Inclusion 是 term_1 与 term_2 之间的关系，断言第一个词项的所有成员也是第二个词项的成员。Inclusion 类似于子类型，因为子类型的所有成员都包含在超类型之中。

C.7 示例

下面两个示例（图 C.7 与图 C.8）展示了把简单陈述表示为 DL 元模型的实例模型。

本体定义元模型（ODM），v1.1　289

===== [原文第 304 页] =====

C.7.1 示例一

[图：示例一（PersonalCar 是一辆为人所拥有的 Car），图见原文档]

图 C.7 - 示例一

290　本体定义元模型（ODM），v1.1

===== [原文第 305 页] =====

C.7.2 示例二

[图：示例二（Carl 拥有一辆红色小汽车和另一辆蓝色小汽车；其中 owns 更接近关联，color 更接近属性），图见原文档]

图 C.8 - 示例二

本体定义元模型（ODM），v1.1　291

===== [原文第 306 页] =====

C.8 总览图

图 C.9 给出 DL 元模型完整类层次结构及关键关联的概览。

[图：完整 DL 元模型，图见原文档]

图 C.9 - 完整 DL 元模型

292　本体定义元模型（ODM），v1.1

===== [原文第 307 页] =====

附录 D

UML 到 OWL 的映射

D.1 引言

本附录提供 UML 与被确立为本体表示语言的 OWL 之间的说明性比较。它将 OWL Full 的特性（如《OWL Web 本体语言概览》[OWL OV] 所概述）与 UML 2.0 [UML2] 的特性进行比较。它首先考察两者共有的特性（尽管有时表示方式不同），然后评述在其中一方普遍存在而另一方没有的特性。本概览很少试图把 OWL Lite 或 OWL DL 的特性与 OWL Full 的特性区分开来。本概览还忽略头部、注释与版本管理等次要特性。对于共有特性，文中给出了从以 UML 表达的模型到 OWL 表达式的翻译草案。在若干情形下，把 UML 构造翻译为 OWL 构造存在多种备选方式。本附录在每种情形下都选择了一种特定方式，但该翻译并非规范性的。在具体应用中，其他选择可能更为可取。

本附录还包括从 UML 到 OWL 与从 OWL 到 UML 的说明性形式映射，两者均以 QVT [MOF QVT] 表达。

UML 模型定义在由 OMG 标准化的一个更大型元建模框架之内。该框架为 UML 定义了一系列元层级：

- M3 是 MOF，即用来规定建模系统的通用建模语言。
- M2 是特定建模系统的模型。UML 元模型是一个 M2 构造，因为它规定于 M3 层的 MOF 之中。
- M1 是以特定建模系统表示的特定应用的模型。某订单录入系统的 UML 类图模型是一个 M1 构造，以 UML 类图的 M2 元模型来表达。
- M0 是特定应用的实例总体（population）。某订单录入系统在特定时刻的实例总体是一个 M0 构造。

本体定义元模型（ODM），v1.1　293

===== [原文第 308 页] =====

D.2 共有特性（或多或少）

D.2.1 UML 内核

[图：UML 类图的关键方面，图见原文档]

图 D.1 - UML 类图的关键方面

M2 模型定义与 OWL 大不相同。我们需要理解 UML 中 M1/M0 模型与 OWL 中等价模型之间的关系，因此需要理解 M1 模型如何表示于所示的 M2 结构之中。首先，由图 D.1 可得几点观察。

- UML 模型实例的内容大多在 M1 规格之中。M0 模型可以是满足该 M1 模型规格的任何东西。
- Association 与 Class 之间没有直接联系。该联系由 Property 居间促成。
- Property 是一种有类型的结构特征（图中未显示）。M1 模型由结构特征构建。
- Class 与 Association 都是类型。
- 类可以拥有刻画该类实例的属性。
- 属性可以由类拥有，也可以不由类拥有。属性可以可导航，也可以不可导航。关联端是属性。

若用这一结构（图 D.2）来表示一个简单的 M1 模型，会有所帮助。

[图：简单 M1 模型，图见原文档]

图 D.2 - 简单 M1 模型

294　本体定义元模型（ODM），v1.1

===== [原文第 309 页] =====

各属性及其类型列于表 D.1。

表 D.1 - 简单模型中的属性与类型

| **属性** | **类型** |
|---|---|
| code | CourseIdentifier |
| description | string |
| NumEnrolled | integer |
| ID | StudentIdentifier |
| name | string |

这些类是：Course、Student。

类由所属属性的集合表示。

表 D.2 - 简单模型中的类与所属属性

| **类** | **ownedAttribute 属性** |
|---|---|
| Course | code、description、NumEnrolled |
| Student | ID、name |

关联是：enrolled。

该关联可以按多种不同方式建模，取决于类如何实现。若类按表 D.2 实现，一种方式是把它作为两个类所属属性的不相交并。

表 D.3 - 简单模型中关联的实现

| **关联** | **实现** |
|---|---|
| enrolled | code、description、NumEnrolled、ID、name |

但实现类的方式并不止这一种。若已知属性 code 标识 Course 的实例、属性 ID 标识 Student 的实例，则 enrolled 的一种备选实现如下所示：

表 D.4 - 简单模型中关联的备选实现

| **关联** | **实现** |
|---|---|
| enrolled | code、ID |

在这种情形下，属性 code 与 ID 的类型将分别是 Course 与 Student。

本体定义元模型（ODM），v1.1　295

===== [原文第 310 页] =====

D.2.2 类与属性——基础

OWL 与 UML 都以类为基础。OWL 中的类是零个或多个实例的集合。UML 中的类是更一般的构造，但其用途之一是充当实例的集合。在特定时刻与类相关联的实例集合称为该类的外延（extent）。表示集合的 OWL 类与 UML 类之间存在细微差异。

在 UML 中，类的外延是零个或多个 M0 对象实例的集合。（实例可以在 M1 层的模型库中规定，但它们规定的是可能为多个的 M0 对象。）一个实例由一组槽（slot）组成，每个槽包含一个取自该槽属性类型的值。该实例与一个或多个分类器相关联。

Course 类的一个实例可能如表 D.5 所示。

表 D.5 - Course 实例示例

| **分类器** | **code** | **description** | **NumEnrolled** |
|---|---|---|---|
| Course | INFS3101 | Ontology and the Semantic Web | 0 |

在 OWL 中，类的外延是由 URI 标识的个体集合。个体独立于类来定义。存在一个全类 Thing，其外延是给定 OWL 模型中的所有个体，且所有类都是 Thing 的子类。就实例而言，UML 与 OWL 的主要差别在于：在 OWL 中，一个个体可以是 Thing 的实例而不必是任何其他类的实例，因此在 UML 模型中它可能处于系统之外。当然，可以在 M1 模型库中纳入一个全类，但这一概念对 OWL 是核心的。

OWL 类通过为相应类型指派名称来声明。例如：

```
<owl:Class rdf:ID="Course"/>
```

个体归根结底是一个 RDFS 资源，本质上是一个名称，因此个体 INFS3101 将用类似下面的语句声明：

```
<owl:Thing rdf:ID="INFS3101"/>
```

OWL 中类之间的关系称为属性。Course 类与 Student 类之间名为 enrolled 的关系——它在 UML 模型中表示为关联 enrolled——在 OWL 中表示为一个属性。

```
<owl:ObjectProperty rdf:ID = "enrolled"/>
```

属性不一定与类绑定。默认情况下，属性是 Thing 与 Thing 之间的二元关系。

因此，为了把图 D.2 的 M1 模型翻译为 OWL，UML 的 Class 映射为 owl:Class。

表 D.6 - 简单模型中的类翻译为 OWL

| **类** | **OWL 等价物** |
|---|---|
| Course | `<owl:Class rdf:ID="Course"/>` |
| Student | `<owl:Class rdf:ID="Student"/>` |

OWL 中以 owl:ObjectProperty 与 owl:DatatypeProperty 表示的类间关系，在 UML 模型中来自两个不同的来源。一个来源是 Class 与 Property 之间的 M2 关联 ownedAttribute，它生成把类表示为一束所属属性的方式（如表 D.2 所示）。Class 经 ownedAttribute 关联 Property 的一个 M1 实例，将翻译为这样的属性：其定义域为该 Class，其值域为该 Property 的类型。

296　本体定义元模型（ODM），v1.1
===== [原文第 311 页] =====

若 Property 的类型是 UML 的 Class，该 UML ownedAttribute 实例就翻译为 owl:ObjectProperty，否则翻译为 owl:DatatypeProperty。表 D.2 的翻译如表 D.7 所示。注意，UML 的 ownedAttribute M2 关联是彼此不同的，即使不同类所关联的 ownedAttribute 同名也是如此。因此 owl 属性名必须唯一。做到这一点的一种办法是组合使用类名与所属属性名。还需注意，由于 ownedAttribute 的实例总是类型之间的关系，等价的 OWL 属性都指定了定义域与值域。

为 OWL 属性给出定义域与值域的一种备选方式，是在把属性应用于定义域类时，使用针对值域类的 allValuesFrom 限制。这可能是更自然的 OWL 规格。不过，由于由 UML 模型产生的所有 OWL 属性都是不同的，本章所采用的方法已经足够。若把 UML 模型的翻译作为在 OWL 中进一步开发的基础，则可以采用合适的翻译方式（见 D.23）。

表 D.7 - 简单模型中的关联翻译为 OWL

| **类** | **所属属性** | **所属属性的类型** | **OWL 等价物** |
|---|---|---|---|
| Course | code | CourseID | `<owl:ObjectProperty rdf:ID="CourseCode">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="CourseID"/>` `</owl:ObjectProperty>` |
| Course | description | string | `<owl:DatatypeProperty rdf:ID="CourseDescription">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#string"/>` `</owl:DatatypeProperty>` |
| Course | NumEnrolled | integer | `<owl:DatatypeProperty rdf:ID="CourseEnrolled">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#integer"/>` `</owl:DatatypeProperty>` |
| Student | ID | StudentIdent | `<owl:ObjectProperty rdf:ID="StudentID">` `<rdfs:domain rdf:resource="Student"/>` `<rdfs:range rdf:resource="StudentIdent"/>` `</owl:ObjectProperty>` |
| Student | name | string | `<owl:DatatypeProperty rdf:ID="StudentName">` `<rdfs:domain rdf:resource="Student"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#string"/>` `</owl:DatatypeProperty>` |

注意，表 D.7 中的翻译假设单一名称即相应类实例的标识符。这并不总是成立。也就是说，存在这样的情形：关系数据库实现会使用复合键来标识类的实例。在使用复合键时，UML 类的翻译将由个体属性的取值构造出 OWL 个体的单一名称。例如，若把关联 enrolled 当作一个类（UML 关联类）来处理，其表示属性可以是 Course.code 与 Student.id 的串接，使得"学号为 1234 的学生选修课程 INFS3101"这一链接可以翻译为名为 1234.INFS3101 的全局化等价形式的 OWL 个体。也可以指派系统定义的名称，并用系统定义的属性链接复合键中的每个名称。

本体定义元模型（ODM），v1.1　297

===== [原文第 312 页] =====

UML M1 模型中 owl 属性的第二个来源是 M2 类 association 的 M1 实例总体（详见 16.2.3）。

表 D.8 - 关联示例翻译为 OWL

| **关联** | **关联端 1 属性** | **类型** | **关联端 2 属性** | **类型** | **OWL 等价物** |
|---|---|---|---|---|---|
| enrolled | Course | Student | | | `<owl:ObjectProperty rdf:ID="enrolled">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="Student"/>` `</owl:ObjectProperty>` |

（译注：表 D.8 原文如此，"关联端 1 属性/类型"列填 Course、"关联端 2 属性/类型"列填 Student，属性列未单独给出属性名。）

两种语言都支持子类关系（OWL 的 rdfs:subClassOf，UML 的泛化）。两者也都支持子属性（UML 中关联的泛化，或属性间的元关联，如子集化 subsetting 或重定义 redefining）。UML 在超类型分类器处定义泛化，而在 OWL 中，子类型与子属性是分别定义的，但定义方式相同。

从 UML 到 OWL 的翻译是直接的。若 <S, G> 是 UML M2 元类 generalization 的一个 M1 实例（S 是 G 的子分类器），那么当 S 与 G 均为类，且 TS、TG 分别是 S、G 的标识性所属属性的类型时，OWL 等价物是在 OWL 类 TS 的定义中添加子句 `<rdfs:subClassOf rdf:resource="TG"/>`。类似地，若 S 与 G 均为关联，则 owl 等价物是在 OWL 对象属性 S 的定义中添加子句 `<rdfs:subPropertyOf rdf:resource="G"/>`。注意，子关联可以按多种方式定义，包括用 OCL 定义。

[图：含关联类的 M1 模型，图见原文档]

图 D.3 - 含关联类的 M1 模型

UML 中的关联可以是 N 元的。它可以拥有自己的端（ownedEnd）。关联也可以同时是类（关联类），因此可以参与进一步的关联。在 OWL DL 中，类与属性是不相交的，但在 OWL Full 中它们可能重叠。不过，在迄今已发布的文档中，支持这种重叠的句法机制很有限。

298　本体定义元模型（ODM），v1.1

===== [原文第 313 页] =====

把这些更复杂的 UML 关联翻译为 OWL DL 所支持的结构有其优势。无论如何，此处描述的翻译不是规范性的，因此具体应用的负责人可以在有优势时使用 OWL 更强大的特性。

本规范利用了如下事实：类型 T_1 … T_N 之间的 N 元关系与带属性的关联类，在形式上都等价于一个标识符集合 R 连同 N 个投影函数 P_1, …, P_N，其中 P_i: R -> T_i。这样，关联类与 N 元 UML 关联都翻译为带有一束二元函数性属性的 OWL 类。

图 D.3 通过把 enrolled 设为拥有属性 grade 的关联类，扩展了图 D.2 的模型。选修某门课程的某些学生可能被指派给一名教职人员作为教师，另一些学生则归另一名。

图 D.3 的模型以表 D.9 的表格形式表示。

表 D.9 - 关联类示例模型

| **关联** | **组成部分** | **类型** |
|---|---|---|
| enrolled | 端 1 | Course |
| | 端 2 | Student |
| | 属性 | Grade |
| | 具体化（Reification） | enrolledR |
| instructor | 端 1 | enrolledR |
| | 端 2 | Staff |

关联类 enrolled 由其两个端类 Course 与 Student、该关联类的属性 Grade，以及把该关联类实现为类的所属属性 enrolledR 共同表示，方式与表 D.3 和表 D.4 中的相同。

表 D.9 中 enrolled 与 instructor 的实现翻译为 OWL 如下：

```
<owl:Class rdf:ID="enrolled" / >
<owl:FunctionalProperty rdf:ID="enrolledCourse">
<rdfs:domain rdf:resource="enrolled/>
<rdfs: range rdf:resource="Course"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledStudent">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource="Student"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledGrade">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource="http://www.w3.org/2001/XMLSchema#string"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledenrolledR">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource=enrolledR/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="instructor">
<rdfs:domain rdf:resource=enrolledR/>
```

本体定义元模型（ODM），v1.1　299

===== [原文第 314 页] =====

```
<rdfs: range rdf:resource=Staff/>
</owl:FunctionalProperty >
```

D.2.3 更高级的概念

UML 与 OWL 都有许多更高级的概念。在 UML 概念也出现于 OWL 的情形下，翻译往往相当直接，因此本节并不总是展示（完整细节见 D.23 与 D.24）。

两种语言都支持模块结构，UML 中称为包（package），OWL 中称为本体（ontology）。包到本体的翻译是直接的。两种语言也都支持命名空间。

UML 与 OWL 都支持为类规定固定的外延（OWL 的 oneOf，UML 的枚举 enumeration）。注意，在 UML 中枚举是一种数据类型而不是类。

UML 允许关联拥有可区分的端，这些端可以可导航或不可导航。可导航属性是由类或（可选地）关联拥有的属性，而不可导航属性则不是（例如该端的类型可能是 integer 之类）。OWL 属性总是二元的，并拥有称为定义域与值域的可区分端。具有一个可导航端与一个不可导航端的 UML 二元关联，将翻译为其定义域为不可导航端的属性。两个端均可导航的 UML 二元关联，将翻译为一对 OWL 属性，其中一个 inverseOf 另一个。

一个关键差别是：在 OWL 中，属性默认定义为定义域与值域均为 Thing。因此，给定属性原则上可以应用于任何类。所以属性名具有全局作用域，无论出现在哪里都是同一属性。在 UML 中，属性的作用域限于定义它的类的各个子类。UML 关联名在给定图中可以重复出现，每次出现的语义各不相同。在 M1 模型库中纳入一个全超类是可能的，尽管并不合乎惯例。

OWL 个体在 UML 模型中可能难以表示。UML 有动态分类（dynamic classification）设施，允许一个类的实例变为另一个类的实例，这捕捉了个体的一些特性，但对象必须始终是某个类的实例。UML 模型很少包含全类。

两种语言都允许一个类是多个类的子类（多重继承）。两者都允许把一个类的任意子类声明为不相交。UML 允许把一组子类声明为覆盖某个超类，也就是说，超类的每个实例至少是其中一个子类的实例。相应的 OWL 构造是使用 unionOf 构造把该超类声明为这些子类的并。

UML 对元层级有严格的分离，因此 M1 类的实例总体不同于 M0 实例的实例总体，也不同于 M1 模型库。OWL Full 允许类是其他类的实例。UML 只在声明不相交或覆盖的权类型（powertype）的上下文中才对类的类建模。

在 OWL 中，应用于类的属性限制可以施加基数约束，给出可与该类实例发生（指定类型的）关系的实例的最小数目（minCardinality）、最大数目（maxCardinality）或精确数目。此外，OWL 属性可以全局声明为函数性的（functionalProperty）或逆函数性的（inverseFunctional）。函数性属性在其值域上最大基数为 1，而逆函数性属性在其定义域上最大基数为 1。在 UML 中，关联可以在其任意端指定最小与最大基数（多重性）。OWL 允许把个体取值属性（objectProperty）成对声明，一个为另一个的逆。

因此，若二元 UML 关联在一个可导航端有多重性，相应的 OWL 属性将具有相同的多重性。若二元 UML 关联在两个端都有多重性，则相应的 OWL 属性将是一个互逆对，各自带有其中一条多重性声明。

300　本体定义元模型（ODM），v1.1

===== [原文第 315 页] =====

对 N 元 UML 关联而言，多重性映射到 OWL 更成问题。例如，图 D.4 中的多重性表明：

- 给定 event、Olympiad 与 competitor 的实例，至多存在一个 result 实例。
- 给定 event、Olympiad 与 result 的实例，至多存在一个 competitor 实例。
- 给定 Olympiad、competitor 与 result 的实例，可能存在多个 event 实例（一名运动员可以在同一届奥运会上参加多项比赛，并在每项中获得相同名次）。
- 给定 event、competitor 与 result 的实例，可能存在多个 Olympiad 实例（一名运动员可以在多届奥运会上参加同一项比赛，并在每届中获得相同名次）。

对 N 元 UML 关联而言，与其某个端类相关联的任何多重性，将应用于把"从该关联到被翻译端类的相应投影"加以翻译的那个 OWL 属性。

[图：带多重性的 N 元关联示例，图见原文档]

图 D.4 - 带多重性的 N 元关联示例

图 D.4 中的 N 元关联将翻译为一个类 competes，其实例是该关联中链接的实例；另有四个属性，其定义域为 competes，值域为附着于该关联各成员端的类。由于链接的一个实例在每个成员端只包含该类的一个实例，所有属性都是函数性的。UML 图上的多重性无法以直接的方式翻译为 OWL。

```
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE rdf:RDF [
<!ENTITY owl "http://www.w3.org/2002/07/owl#">
<!ENTITY rdf "http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#">
<!ENTITY xsd "http://www.w3.org/2001/XMLSchema#">
]>
<rdf:RDF xmlns:rdf="&rdf;"
xmlns:rdfs="&rdfs;"
xmlns:owl="&owl;"
xmlns:xsd="&xsd;"/>
<owl:Class rdf:ID="competes">
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="competesEvent"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
```

本体定义元模型（ODM），v1.1　301

===== [原文第 316 页] =====

```
<owl:Restriction>
<owl:onProperty rdf:resource="competesCompetitor"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesOlympiad"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesResult"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesResult"/>
<owl:maxCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
</owl:Class>
<owl:FunctionalProperty rdf:ID="competesEvent">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Event"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesCompetitor">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Competitor"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesOlympiad">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Olympiad"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesResult">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="&xsd;string> >
</owl:FunctionalProperty>
</rdf:RDF>
```

（译注：本页为机器可读 OWL/XML 清单，保留原文；原文第 316 页清单中 `competesResult` 的 maxCardinality 结束标签误写为 `</owl:minCardinality>`、range 值误写为 `"&xsd;string> >`，均照录。）

在 UML 中，多重性可以定义在关联的两端。在 OWL 中，一般多重性适用于与给定定义域实例相关联的值域实例。在这两种情形下，当关联/属性应用于子类时，多重性都可以被强化（最小值增大或最大值减小）。

注意，类可能是某个属性的定义域，而个体对该属性可能没有值。这会发生在该属性定义域的 minCardinality 为 0 之时，此时该属性对该类是可选的（或部分的）。UML 中也可能发生同样的情况。类的实例仅被约束为必须参与强制属性，即最小基数 > 0 的属性。因此实例可以缺少可选属性。（多少有些奇怪的结构 maxCardinality < minCardinality 在 OWL 中句法上是正确的，其语义是该属性没有任何实例。例如，它可能出现在多个自治本体被合并之时。）

302　本体定义元模型（ODM），v1.1

===== [原文第 317 页] =====

然而，即使属性是强制的（minCardinality > 0 且 maxCardinality >= minCardinality），该属性也可能没有确定的取值。考虑类 (K)，属性 (P) 对它是强制的。此时，个体 (I) 必须满足谓词

[M]：I 是 K 的实例 -> 存在 X 使得 P(I) = X。

UML 与 OWL 都不要求存在常量 C 使得 X = C，例如，所有马都有颜色，但我们可能不知道某匹特定的马是什么颜色。由于这种可能的不确定性，也许无法跨多个本体计算某属性的传递闭包，即使这些本体共享个体。

在 UML 中，M1 与 M0 层之间有严格分离。若关联是强制的（最小基数大于 0），它就精确匹配谓词 [M]。UML 与 OWL 之间的任何差异必定来自在 M0 层对 M1 理论模型的处理。实践中，由 UML 模型导出的实现往往是地面 Herbrand 模型（ground Herbrand model），由类似 SQL 数据库管理器之类的机制实现。对这些情形而言，如果我们知道某匹马有颜色，那我们就知道它是什么颜色。在 UML 工具与建模把这种期待内建于产品的程度上，与 OWL 本体互操作时就可能发生冲突。

但 UML 并不强制 Herbrand 合规。特定应用可以向类中引入特殊常量 "unknown"，并由程序定义特殊处理。UML 不禁止以这些方式中的任何一种来实现类模型。就对类声明为 minCardinality 大于 0（且 maxCardinality >= minCardinality）的属性而言，UML 与 OWL 之间原则上没有差别。

OWL 属性在应用于特定类时可以限制其值域，使值域受限（若已声明，则限于该属性值域的子类型）（allValuesFrom）。UML 使用子集化（subsets）、特化（specializes）或重定义（redefines）等设施来允许这些及其他限制。具体的限制往往用 OCL 定义。

OWL 允许把属性声明为对称的（SymmetricProperty）或传递的（TransitiveProperty）。在这两种情形下，若定义域与值域类型不兼容，该属性即为空。UML 为此目的使用 OCL。

OWL 允许声明其值对类的所有实例都相同的属性，因此属性值实际上是附着在类上的（声明为对该类的单例集合 allValuesFrom 的 OWL DL 属性）。OWL Full 允许把属性直接指派给类而无需特殊机制。在 OWL 中，若类 A 是类 B 的实例，那么定义域包含 B 的属性 P 将指定一个可应用于类 A 的值 P(A)，从而可为 A 的所有实例推导出来。

UML 中的分类器可以声明为抽象的。抽象分类器通常不能实例化，但可以是具体分类器的超类。OWL 没有与此等价的构造。

在 UML 中建模的两个不同对象可能具有不由 UML 具名（模型）元素表示的依赖，使得当其中一个（供方，supplier）的变化要求另一个（客户方，client）变化时，不会由例如关联链接发出信号。可以声明这两个对象相互依赖。依赖有若干子类，包括抽象（abstraction）、使用（usage）、许可（permission）、实现（realization）与替换（substitution）。OWL 除作为注释外没有可比特性，但 OWL 的母语言 RDF 允许在由 RDFS:Class 分类的非常一般的元素之间建立 RDF:property 关系。因此，供方与客户方 UML 模型元素之间的依赖关系将翻译为一个保留名 RDF:Property 关系，其定义域与值域均为 RDF:Class。该属性的实例总体将包括作为供方与客户方具名元素翻译目标的那些个体。

本体定义元模型（ODM），v1.1　303

===== [原文第 318 页] =====

D.2.4 或多或少共有特性的总结

本子条款描述了 UML 与 OWL 在大多数方面相似的特性。表 D.10 总结了该特性空间中 UML 的特性，并给出等价的 OWL 特性。UML 特性按簇分组，每簇翻译为单个 OWL 特性或一组相关的 OWL 特性。"包"列给出《UML 超结构》文档 [UML2] 中记载相关特性的章节。

表 D.10 - UML 与 OWL 的共有特性

| **UML 元素** | **包** | **OWL 元素** | **注记** |
|---|---|---|---|
| class、property 的 ownedAttribute、type（注 a） | 7.3.7 Classes；7.3.8 Classifiers；7.3.32 Multiplicities | class | |
| instance | 7.3.22 Instances | individual | OWL 个体独立于类 |
| ownedAttribute、二元关联 | 7.3.7 Classes | property | OWL 属性可为全局 |
| subclass、generalization | 7.3.7 Classes；7.3.8 Classifiers | subclass、subproperty | |
| N 元关联、关联类 | 7.3.7 Classes；7.3.4 Association Classes | class、property | |
| enumeration | 7.3.11 Datatypes | oneOf | |
| disjoint、cover | 7.3.21 Generalization sets | disjointWith、unionOf | |
| multiplicity | 7.3.32 Multiplicities | minCardinality、maxCardinality | OWL 基数仅对值域声明 |
| package | 7.3.37 Packages | ontology | |
| dependency | 7.3.12 Dependencies | 保留名 RDF:property | |

注 a：此格概括了由 property、ownedAttribute 与 type 居间促成的 UML 类与 OWL 类之间的关系。它并不表示后三者本身被翻译为 OWL 类。

在 ODM 范围内考虑的所有 UML 特性都有或多或少令人满意的 OWL 等价物。某些 UML 特性没有 OWL 等价物，如表 D.11 所总结。该特性空间中的某些 OWL 特性没有 UML 等价物，因此未列入表 D.10，它们总结于表 D.12。除了 UML 与 OWL 共有特性空间中的这些小差异外，还有一些更一般的差异，见 D.25 与 D.26 的描述。

304　本体定义元模型（ODM），v1.1
===== [原文第 319 页] =====

表 D.11 - 没有 OWL 等价物的 UML 特性

可导航、不可导航

派生

抽象分类器

表 D.12 - 没有 UML 等价物的 OWL 特性

Thing、全局属性、自主个体

someValuesFrom

SymmetricProperty、TransitiveProperty

作为实例的类（在 OWL Full 中）

complementOf

D.3 UML 到 OWL

本子条款描述从 [UML2] 模型到 ODM OWL 模型的映射。UML2 元模型以 ptc/04-10-02 为基础。本映射限于 OWL DL，即映射定义中只使用 OWL-DL 构造。UML2 的 kernel 包中有许多抽象元类，因此只把重要的具体类映射为 OWL 构造。

映射以 QVT [MOF QVT] 表达。附录 H 中给出了简要教程。（译注：原文如此，该教程实为本规范的附录 G。）

除 Instance 外，表 D.10 中所有存在 OWL 等价物的构造均给出映射。Instance 模型不是类模型的一部分，其意图是展示实例的部分规格而非具体实例。

D.3.1 命名问题

在 OWL 中，所有对象要么由统一资源标识符（URI）标识，要么可选地由在本本体内部唯一的任意指派标识符（空白节点）标识。典型方法是：本体内的元素由 URI 引用来标识，URI 引用在标识该本体的基准 URI 上添加局部名。元素也可以拥有独立于本体 URI 的 URI。在映射过程中，空白节点标识符可以当作局部名来处理，尽管它们并不持久。URI 在概念上是全局的：无论出现在哪里，它都标识同一个元素。

在 UML 中，元素可以在一个最小消歧的上下文内按名称标识。若映射涉及多个包，这些包本身必须在映射作用域内拥有唯一名称，并为其所含元素提供作用域。但在别处可能存在同名的其他包。在一个包内部，类、关联及其他元素可以由包内唯一的名称标识。较低层级的元素（如属性）由其父元素内唯一的名称标识。例如，若干不同的类可能拥有同名属性。

OWL 中的本体是可以相互导入的独立自主对象。UML 中的包也可以相互导入，此外还有一种标准程序，可以把若干包合并为一个。

本体定义元模型（ODM），v1.1　305

===== [原文第 320 页] =====

UML 与 OWL 之间映射的一个关键问题是：给定在源模型实例相关模式中找到的相关对象的标识符，如何为目标模型实例中的对象生成合适的标识符。由于映射从打包构造推进到其组成部分，第一个问题就是：给定源打包构造的标识符，如何生成目标打包构造的标识符。若源是 OWL 本体，一种可能性是用与该本体相同的 uri 来标识目标包。然而，这种方法违背了 uri 的精神，因为同一个 uri 现在标识两个可能独立演化的不同对象。若源是包，则必须为目标本体构造一个基准 uri。UML 模型实例中没有足够的信息来生成全局唯一的 uri。

由于这些不兼容性，我们使用了两个仅有部分规定的 relation：PackageNameToUriBase 与 URIRefToName。PackageNameToUriBase 取一个包名，并创建一个适合由片段标识符加以扩展的 uri。URIRefToName 取一个 uri 引用（可能是基准 uri 上的片段），并生成对该 uri 引用唯一的名称。（该 relation 把不同的 uri 引用映射为不同的名称。）

此外，在从 UML 到 OWL 的映射中，名称在包内唯一的对象，其目标由作为相应本体 uri 基准上片段的 uri 引用来标识。名称仅在更窄上下文内唯一的对象，其目标由如下方式生成的片段标识符来标识：把源对象的名称与其各上下文对象的名称（从名称在包内唯一的那个对象开始）串接起来。于是，类 foo 的属性 bar 将映射到片段标识符为 foobar 的对象。

D.3.2 包到本体

源与目标模型实例中的每个对象都必须有标识方案。UML 与 OWL 都支持以打包构造表示的命名空间概念，UML 中称为 Package，OWL 中称为本体。各对象包含于打包构造之中，并相对于其打包构造的标识符来标识。

包是其成员的命名空间，并可以包含其他包。只有可打包元素（packageable element）才能成为包的所属成员。凭借其命名空间身份，包可以导入其他包的单个成员，也可以导入其他包的全部成员。

306　本体定义元模型（ODM），v1.1

===== [原文第 321 页] =====

[图：将 UML 包映射为 OWL 本体，图见原文档]

图 D.5 - 将 UML 包映射为 OWL 本体

```
transformation UMLToOWL (uml:UML, owl:OWL)
// transform UML model to OWL model
{
// Objects in UML have names relative to other constructs, ultimately to Package
key Package(name);
key Class(name, owningPackage);
key Association(name, owningPackage);
key UML::...::Kernel::Property(name, class);
key UML::...::Kernel::Property(name, association);
// All objects in an OWL model instance are instances of OWLUniverse. Figure D.10.
key OWLOntology(uriRef);
key OWLUniverse (uriRef, ontology);
key OWLUniverse (nodeID, ontology); // anonymous classes
top relation PackageToOntology
//map packages in UML to ontologies in OWL
{
pn:String;
checkonly domain uml p: Package {name=pn};
```

本体定义元模型（ODM），v1.1　307

===== [原文第 322 页] =====

```
enforce domain owl o: OWLOntology{uriRef=ref:URIReference};
when {
PackageNameToUriBase (pn, ref)
}
}// PackageToOntology
relation PackageNameToUriBase
{
primitive domain pn: string;
enforce domain owl ref: URIReference{};
// Details of this relation are left to specific mappings
} // PackageNameToUriBase
top relation ImportedPackageToOWLImports
//map imported packages in UML to OWLImports links in OWL
{
checkonly domain uml p: Package{packageImport = :PackageImport
{importedPackage = imp : Package}};
enforce domain owl o: OWLOntology{OWLImports= io:OWLOntology};
when{
PackageToOntology(p, o);
PackageToOntology(imp, io);
}
}//ImportedPackageToOWLImports
```

D.3.3 类到类

从 Class 到 OWLClass 的映射包括类之间泛化关系的变换。

泛化是较泛分类器与较特分类器之间的分类学关系。较特分类器的每个实例也是较泛分类器的间接实例。它与 RDF Schema 中 RDFSsubClassOf 的语义相同，且泛化关系的两端可以通过 DirectedRelationship 中定义的 source 与 target 来访问。

308　本体定义元模型（ODM），v1.1

===== [原文第 323 页] =====

[图：将 UML 类映射为 OWL 类 [1]，图见原文档]

图 D.6 - 将 UML 类映射为 OWL 类 [1]

本体定义元模型（ODM），v1.1　309

===== [原文第 324 页] =====

[图：将 UML 类映射为 OWL 类 [2]，图见原文档]

图 D.7 - 将 UML 类映射为 OWL 类 [2]

```
top relation UClassToOClass
//map UML Class to OWL Class
{
cn:String;
checkonly domain uml uc:Class{name=cn, owningPackage=p:Package};
enforce domain owl oc:OWLClass{uriRef=:URIReference {uri = ref : UniformResourceIdenti-
fier,
fragmentIdentifier=:LocalName{name=cn}}, ontology=o};
// no need to name the larger constructs unless they are used or generated elsewhere
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
}//UClassToOClass
top relation GeneralizationToSubClassOf
//map generalization hierarchy to rdfs:subClassof
{
checkonly domain uml uc:Class{superClass=gen:Class};
enforce domain owl oc:OWLClass{RDFSsubClassOf=super:OWLClass};
when{
UClassToOClass(uc, oc);
UClassToOClass(gen, super);
```

310　本体定义元模型（ODM），v1.1

===== [原文第 325 页] =====

```
}
}// GeneralizationToSubClassOf
```

D.3.4 属性（Attribute）到属性（Property）

ownedAttribute 定义类所拥有的属性。它是一个有序的 Property 集合，可以映射为 OWLDatatypeProperty 或 OWLObjectProperty。若某个属性是某 Association 的 memberEnds 之一，其映射将在关联映射子条款中讨论[在 D.23.5 与 D.23.6 中定义]。

若属性的类型是 PrimitiveType，该属性映射为 OWLDatatypeProperty。若属性的类型是 Enumeration，且该 Enumeration 的 ownedLiteral 以 ValueSpecification 作为 specification，则该属性是 OWLDatatypeProperty。

若属性的类型是 Class，或某 Enumeration 类型的 ownedLiteral 至少有一个分类器（它不映射到 XSD 模型库的成员或某个用户定义类型），则该属性可以映射为 OWLObjectProperty。

```
top relation AttributeToObjectProperty
// maps ownedAttribute where property's type is a class to an object property
// notice that the enforce creates the more specific object OWLObjectProperty, then the more
general structure Property is created in the where clause. The when clause both forces the
relation to wait until the classes have been mapped, and gives the mappings for the
classes.
{
checkonly domain uml prop : Property{class = cl : Class, type = tp : Class};
enforce domain owl op : OWLObjectProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
OWLClass};
when {
UClassToOClass(cl, dom);
UClassToOClass(tp, ran);
}
where {
PropertyToProperty(prop, op);
}
} // AttributeToObjectProperty
relation PropertyToProperty
// not a top relation. Intended to be called in a where clause of the relation mapping one of
the more specific metaclasses. It fills in the structures relevant to the superclass Prop-
erty. Assumes the naming conventions for a property used as an attribute.
{
cn, pn : string;
checkonly domain uml prop : Property{name = pn, class = :Class{
name = cn, owningPackage=p:Package}};
enforce domain owl op : Property{uriRef=:URIReference
{uri = ref : UniformResourceIdentifier, fragmentIdentifier=:LocalName{name=cnpn}},
ontology=o};
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
where {
cnpn = cn + pn; // Follows naming conventions to disambiguate property name
```

本体定义元模型（ODM），v1.1　311

===== [原文第 326 页] =====

```
}
} // PropertyToProperty
top relation AttributeToDatatypeProperty
// maps ownedAttribute where property's type is a primitive type to datatype property
{
checkonly domain uml prop : Property{class = cl : Class, type = tp : PrimitiveType};
enforce domain owl op : OWLDatatypeProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
Literal};
when {
UClassToOClass(cl, dom);
UMLPrimTypeToLiteral(tp, ran};
}
where {
PropertyToProperty(prop, op);
}
} // AttributeToDatatypeProperty
top relation UMLPrimTypeToLiteral
// maps UML primitive type names to OWL literal type names
// To be implemented
{} // UMLPrimTypeToLiteral
```

D.3.5 二元关联到对象属性

二元关联规定可以发生在有类型实例之间的关系。它恰有两个由属性表示的端，每个端连接到该端的类型。AssociationToObjectProperty 关系用于在互逆属性之间设置 OWLinverseOf 关系。

注意，在此策略中 UML 关联名不被映射，因此，即使 OWL 到 UML 的映射能识别互逆对并把它们映射为关联，关联名也无法恢复。

312　本体定义元模型（ODM），v1.1
===== [原文第 327 页] =====

[图：将 UML 关联映射为 OWL 对象属性，图见原文档]

图 D.8 - 将 UML 关联映射为 OWL 对象属性

```
top relation AssociationToPropertyPair
// Association whose ends are of different types goes to pair of inverse properties
{
checkonly domain uml assn : Association{
memberEnd = ps : Sequence(Property){
prop1 : Property {type = tp1:Class},
prop2 : Property{type = tp2 : Class}}};
// Note checkonly clause succeeds only when there are exactly two memberEnds
enforce domain owl oprop1 : OWLObjectProperty{
RDFSdomain = cl2:OWLClass, RDFSrange = cl1 : Class, OWLinverseOf = oprop2 : OWLOb-
jectProperty{
RDFSdomain = cl1:OWLClass, RDFSrange = cl2 : Class}};
when {
not prop1.type = prop2.type; // ends are of different type
UClassToOClass(tp1, cl1);
```

本体定义元模型（ODM），v1.1　313

===== [原文第 328 页] =====

```
UClassToOClass(tp2, cl2);
}
where {
EndPropertyToProperty(prop1, oprop1);
EndPropertyToProperty(prop2, oprop2);
}
} // AssociationToPropertyPair
relation EndPropertyToProperty
// not a top relation. Intended to be called in a where clause of the relation mapping one of
the more specific metaclasses. It fills in the structures relevant to the superclass Prop-
erty. Assumes the naming conventions for a property used as an association end.
{
an, pn : string;
checkonly domain uml prop : Property{name = pn, association = :Association{
name = an, owningPackage=p:Package}};
enforce domain owl op : Property{uriRef=:URIReference
{uri = ref : UniformResourceIdentifier, fragmentIdentifier=:LocalName{name=anpn}},
ontology=o};
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
where {
anpn = an + pn; // Follows naming conventions to disambiguate property name
}
} // EndPropertyToProperty
top relation SymAssociationToSymProperty
// Association where both properties are of the same type to symmetric property
{
checkonly domain uml assn : Association{
memberEnd = ps : Sequence(Property) {
prop1 : Property{type = tp :Class},
prop2 : Property{type = tp :Class}}};
// checkonly clause succeeds only if there are exactly two member ends.
enforce domain owl oprop1:SymmetricProperty{RDFSdomain = cl:OWLClass, RDFSrange = cl:OWL-
Class};
when {
UClassToOClass(tp, cl);
}
where {
EndPropertyToProperty(prop1, oprop1);
}
} // SymAssociationToSymProperty
```

D.3.6 关联类与 N 元关联

关联类（AssociationClass）既可以看作同时拥有类属性的关联，也可以看作同时拥有关联属性的类。它不仅连接一组分类器，还定义了一组属于关系本身而不属于任何分类器的特征。

关联类与 N 元关联都映射为一个类，该类是由其各端派生的属性的定义域。

314　本体定义元模型（ODM），v1.1

===== [原文第 329 页] =====

关联类

```
top relation AssociationClassToOWLClass
{
checkonly domain uml asc : AssociationClass{};
enforce domain owl cl : OWLClass{};
where {
UClassToOClass(asc, cl);
}
} // AssociationClassToOWLClass
top relation AssociationClassToOWLProps
// Generates the properties coming from the member ends.
{
checkonly domain uml asc : AssociationClass{memberEnd = uprop : Property{type = tp}};
enforce domain owl oprop : OWLObjectProperty{RDFSdomain = cl : OWLClass,
RDFSrange = rancl : OWLClass};
when {
AssociationClassToOWLClass(asc,cl);
UClassToOClass(tp, rancl);
EndPropertyToProperty(uprop, oprop);
}
} // AssociationClassToOWLProps
top relation OwnedEndAttributeToObjectProperty
// maps ownedEnd property where property's type is a class to an object property
{
checkonly domain uml asc : AssociationClass{ownedEnd = uprop : Property{type = tp}};
enforce domain owl op : OWLObjectProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
OWLClass};
when {
AssociationClassToOWLClass(asc,dom);
UClassToOClass(tp, ran);
}
where {
PropertyToProperty(uprop, op);
}
} // OwnedEndAttributeToObjectProperty
top relation OwnedEndAttributeToDatatypeProperty
// maps ownedAttribute where property's type is a primitive type to datatype property
{
checkonly domain uml asc : AssociationClass{ownedEnd = uprop : Property{type = tp : Primi-
tiveType}};
```

本体定义元模型（ODM），v1.1　315

===== [原文第 330 页] =====

N 元关联

```
top relation NaryAssociationToOWLClass
// Maps n-ary association where n > 2 to an OWL class
{
checkonly domain uml asc : Association{};
enforce domain owl cl : OWLClass{};
when {
asc.memberEnd->size() > 2; // only associations with more than two ends
}
where {
UClassToOClass(asc, cl);
}
} // NaryAssociationToOWLClass
top relation NaryAssociationToOWLProps
// Generates the properties coming from the member ends.
{
checkonly domain uml asc : Association{memberEnd = uprop : Property{type = tp}};
enforce domain owl oprop : OWLObjectProperty{RDFSdomain = cl : OWLClass,
RDFSrange = rancl : OWLClass};
when {
NaryAssociationToOWLClass(asc,cl);
UClassToOClass(tp, rancl);
EndPropertyToProperty(uprop, oprop);
}
} // NaryAssociationToOWLProps
```

316　本体定义元模型（ODM），v1.1

===== [原文第 331 页] =====

[图：将 UML AssociationClass 映射为 OWL，图见原文档]

图 D.9 - 将 UML AssociationClass 映射为 OWL

D.3.7 多重性

在 UML 中，属性是一种 MultiplicityElement，定义 upperValue 与 lowerValue 来表达基数。而 OWL 使用限制（Restriction）来表示基数。因此，除了把 Class 映射为 OWLClass 之外，还将基于所属属性的多重性定义生成一些 OWLRestriction，并创建 OWLClass 与 OWLRestriction 之间相应的 RDFSsubClassOf 关系。

映射多重性的关系可以是顶层关系，因为在 when 子句中放置 PropertyToProperty 会延迟其执行，直到 enforce 子句中的 RDFSdomain = 结构已经存在。属性可能有多个定义域。该关系将强制这些定义域全部成为限制类的子类。

```
top relation UpperMultToMaxCard
// Upper multiplicity
{
m, n : string;
checkonly domain uml p : Property{upperValue = :ValueSpecification{value = m}};
```

本体定义元模型（ODM），v1.1　317

===== [原文第 332 页] =====

```
enforce domain owl owlp : Property{propertyRestriction = rest:MaxCardinalityRestriction{
OWLmaxCardinality = :TypedLiteral{lexicalForm = m, datatypeURI = :URIRef{
uri = :UniformResourceIdentifier{name = "xsd:integer"}}},
RDFSdomain = :OWLClass{RDFSSubClassOf = rest}};
when {
not m = '*'; // Excludes infinitity, which is no restriction
PropertyToProperty(p, owlp);
}
where {
BlankNodeID(rest);
}
} // UpperMultToMaxCard
relation BlankNodeID
// Make sure Blank node has a nodeID
{
n : string;
checkonly domain owl rest : OWLRestriction{};
enforce domain owl rest : OWLRestriction{nodeID = n};
where {
if rest.nodeID->isEmpty n = genAnonNodeID();
// Generates a unique blank node identifier
}
} // BlankNodeID
top relation LowerMultToMinCard
// Lower multiplicity
{
m, n : string;
checkonly domain uml p : Property{lowerValue = :ValueSpecification{value = m}};
enforce domain owl owlp : Property{propertyRestriction = rest:MinCardinalityRestriction{
OWLminCardinality = :TypedLiteral{lexicalForm = m, datatypeURI = :URIRef{
uri = :UniformResourceIdentifier{name = "xsd:integer"}}},
RDFSdomain = :OWLClass{RDFSSubClassOf = rest}};
when {
not m = 0; // Excludes zero, which is no restriction
PropertyToProperty(p, owlp);
}
where {
BlankNodeID(rest);
}
} // LowerMultToMinCard
```

D.3.8 关联泛化

UML 中属性与关联的若干种泛化映射为 OWL 中的子属性与子类关系：

- 被子集化的属性（subsetted property）映射为 subPropertyOf
- 泛化关联各成员端处的属性映射为 subPropertyOf
- 泛化的 N 元关联或关联类映射为 subClassOf

```
top relation SubsetsPropertyToSubproperty
```

318　本体定义元模型（ODM），v1.1

===== [原文第 333 页] =====

```
// Map a subsetted property to subPropertyOf
{
checkonly domain uml prop:Property{subsettedProperty = superprop : Property};
enforce domain owl oprop : Property{RDFSsubPropertyOf = osuperprop : OWLProperty};
when {
PropertyToProperty(prop, oprop);
PropertyToProperty(superprop, osuperprop);
}
} // SubsetsPropertyToSubproperty
top relation AssocGeneralToSubProp
// Maps each member end of a generalized association to a subproperty
// Steps through the member ends by successive instantiations of the set comprehension pattern
{
p1, p2 : OWL::...::OWLBase::Property;
checkonly domain uml assn : Association{general = superassn : Association{
memberEnd = supSeq : Sequence(Property){usuper | true}},
memberEnd = subSeq : Sequence(Property){uprop | true}}
{supSeq->indexOf(usuper) = subSeq->indexOf(uprop)}; // steps through both sequences
in tandem
enforce domain owl oprop:Property{RDFSsubPropertyOf = osuper : Property};
when {
(AssociationToPropertyPair(assn, p1); AssociationToPropertyPair(superassn, p2))OR
(SymAssociationToSymProperty(assn, p1); SymAssociationToSymProperty(superassn,
p2))OR
(NaryAssociationToOWLProps(assn, p1); NaryAssociationToOWLProps(superassn, p2))OR
(AssociationClassToOWLProps(assn, p1); AssociationClassToOWLProps(superassn, p2));
// Makes sure associations are both mapped
EndPropertyToProperty(usuper, osuper); // Extracts mapping of end properties
EndPropertyToProperty(uprop, oprop); // Corresponding ends in super and sub
}
} // AssocGeneralToSubProp
top relation GeneralizesNaryToSubclass
// Creates subclass relationship for mapped n-ary associations
{
checkonly domain uml assn : Association{general = superassn : Association};
enforce domain owl oclass : OWLClass{RDFSsubclassOf = osuper : OWLClass};
when {
NaryAssociationToOWLClass(assn, oclass);
NaryAssociationToOWLClass(superassn, osuper);
}
} // GeneralizesNaryToSubclass
top relation GeneralizesAssocClassToSubclass
// Creates subclass relationship for mapped association class generalization
{
checkonly domain uml assn : AssociationClass{general = superassn : AssociationClass};
enforce domain owl oclass : OWLClass{RDFSsubclassOf = osuper : OWLClass};
when {
AssociationClassToOWLClass(assn, oclass);
AssociationClassToOWLClass(superassn, osuper);
}
} // GeneralizesAssocClassToSubclass
```

本体定义元模型（ODM），v1.1　319

===== [原文第 334 页] =====

D.3.9 枚举

UML 中的枚举通常是指定的字面量集合，此时对应于 OWL 中的枚举数据类型。

```
top relation EnumerationToEnumeratedDatatype
//Created an enumerated datatype from an enumeration
(
checkonly domain uml enum:Enumeration{ownedLiteral = ul : EnumerationLiteral};
enforce domain owl edt:OWLDataRange{OWLoneOf = ol:RDFSLiteral};
where {
UMLLiteralToOWLLiteral(ul, ol); // not supplied
UClassToOClass(enum, edt);
}
) // EnumerationToEnumeratedDatatype
```

D.3.10 权类型

若泛化集是覆盖的（covering），则泛化分类器是各特化分类器的并。若泛化集是不相交的（disjoint），则各特化分类器两两不相交。OWL 不支持属性上的等价物，因此涉及关联的泛化集不被映射。

```
top relation IsCoveringToUnion
// Covering generalization set of classes goes to union
{
checkonly domain uml genset : GeneralizationSet{isCovering = true,
powertype = super : Class,
generalization = :Generalization{specific = speccl : Class}};
enforce domain owl ucl: UnionClass{OWLunionOf = osc : OWLClass};
when {
UClassToOClass(super, ucl);
UClassToOClass(speccl, osc);
}
}// IsCoveringToUnion
top relation IsDisjointToDisjoint
// Disjoint generalization to disjoint subclasses. Will generate sufficient pairs to make the
mappings all pairwise disjoint
{
checkonly domain uml genset : GeneralizationSet{isDisjoint = true,
powertype = super : Class,
generalization = :Generalization{specific = scl1 : Class},
generalization = :Generalization{specific = scl2 : Class}};
// Succeeds if there are more than one specific class
enforce domain owl cl1 : OWLClass{OWLdisjointWith = cl2 : OWLClass};
when {
scl1.name < scl2.name;
UClassToOClass(scl1, cl1);
UClassToOClass(scl2, cl2);
}
} // IsDisjointToDisjoint
} // transformation UMLToOWL
```

320　本体定义元模型（ODM），v1.1
===== [原文第 335 页] =====

D.4 OWL 到 UML

D.4.1 OWL 中成问题的特性

D.4.1.1 个体的映射

在档案中，个体表示为单例类。这在档案中运作良好，因为档案是 OWL 本体创建者的工具。只有出于某种特殊理由，本体创建者才会在档案中为个体建模。他们可以、而且很可能选择不以这种方式来表示绝大部分个体。

另一方面，映射必须统一对待所有个体。把个体映射为单例类是可能的，但这样映射就必须处理 RDFtype 关联。若对象被建模为单例类，则子类关系等价于实例关系，因此就必须把 RDFtype 关联映射为 UML 中的子类关系。这大概根本不是人们通常想要的结果。以 Gruber 的本体质量度量来说，这是巨大的编码偏置（encoding bias）。

在这些说明性映射中，未规定个体的映射。

D.4.1.2 枚举类的映射

枚举类在 OWL 中表示为 owl:oneOf 类限制，其中的枚举要么是数据范围（字面量），要么是个体集合。由于个体不被映射，只映射 oneOf 类限制的数据范围版本。

D.4.1.3 complementOf 与 disjointWith 的映射

UML 在 PowerSets 包中拥有与 OWL 的 complementOf 与 disjointWith 构造相对应的构造。它们已在 UML 到 OWL 的映射中被映射。然而，在 OWL 中这些构造是成对的，而非作用于整个泛化集。映射这种成对限制十分复杂，会导致难以阅读的 UML 模型。在这些说明性映射中，未规定 OWLcomplementOf 与 OWLdisjointWith 的映射。

D.4.1.4 属性的多重定义域或值域

属性可能以多个类被指定为其定义域或值域。在这种情形下，OWL 规定定义域或值域是所有这些类的交。这里规定的映射考虑了这一点。一个问题在于，定义域或值域规定的多个实例可能来自多个来源：

- 属性之逆的定义域即该属性的值域，属性之逆的值域即该属性的定义域
- 定义域与值域可以在某属性的超属性上指定
- 定义域与值域可以由其他等价属性派生
- 上述情形的组合

这些映射假设被映射的 OWL 模型实例包含所有定义域与值域规定的演绎闭包。

D.4.2 变换头

```
transformation OntoUMLSource (owl:OWLMetamodel, uml:UMLMetamodel)
{
```

本体定义元模型（ODM），v1.1　321

===== [原文第 336 页] =====

[图：OWL 的包结构，图见原文档]

图 D.10 - OWL 的包结构

```
ontology
OWLOntology owlUniverse Universe
OWLimports importingOntology
Individual Property OWLClass
key OWLOntology(uriRef);
key OWLUniverse (uriRef, ontology);
key OWLUniverse (nodeID, ontology); // anonymous classes
// All objects in an OWL model instance are instances of OWLUniverse. Figure D.10.
// Objects in UML have names relative to other constructs, ultimately to Package
key Package(name);
key Class(name, owningPackage);
key Association(name, owningPackage);
key UML::...::Kernel::Property(name, class);
key UML::...::Kernel::Property(name, association);
```

D.4.3 打包构造：OWLOntology

D.4.3.1 本体到包

```
top relation OntoToPackage //Map ontology to Package.
{
checkonly domain owl ont:OWLOntology { };
enforce domain uml pack:Package { };
where {
TopOntoToPackage(ont, pack);
IntOntoToPackage(ont, pack);
}
} // OntoToPackage
relation TopOntoToPackage //Map top ontology to Package (Figure D.5 ).
{
n, un : string;
checkonly domain owl ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = n}};
enforce domain uml pack:Package {name = un};
when {
ont.importingOntology->isEmpty;
}
where {
URIRefToName(n, un);
}
} //TopOntoToPackage
relation IntOntoToPackage //Map imported ontology to Package (Figure D.5).
{
n, un : string;
checkonly domain owl ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = n},
```

322　本体定义元模型（ODM），v1.1

===== [原文第 337 页] =====

```
importingOntology = onta : OWLOntology};
enforce domain uml pack:Package {name = un,
_packageImport = :PackageImport{importingNamespace = packa:Package}};
when {
OntoToPackage(onta, packa);
}
where {
URIRefToName(n, un);
}
} //IntOntoToPackage
```

D.4.3.2 本体属性到注释

UML 中的 Package 构造不能作为属性的来源。唯一相关的结构是继承自 NamedElement 的附着注释设施。因此，除 importingOntology 与 packageImport 之间的映射之外，本体属性都映射为注释。注意，OWLversionInfo 不是本体属性，而是注释属性。

```
top relation PriorVersionInfoToComment
{
v : string;
checkonly domain owl ont : OWLOntology{OWLpriorVersion = :RDFSLiteral{lexicalForm = v}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Prior Version “ + v)}};
when {
OntoToPackage(ont, pack);
}
} // PriorVersionInfoToComment
top relation IncompatibleWithToComment
{
n : string;
checkonly domain owl ont:OWLOntology {OWLincompatibleWith = :OWLOntology{
uriRef = :UniformResourceIdentifier{name = n}}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Incompatible With “ +
n)}};
when {
OntoToPackage(ont, pack);
}
} // IncompatibleWithToComment
top relation BackwardsCompatibleWithToComment
{
n : string;
checkonly domain owl ont:OWLOntology {OWLbackwardsCompatibleWith = :OWLOntology{
uriRef = :UniformResourceIdentifier{name = n}}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Backwards Compatible
With “ + n)}};
when {
OntoToPackage(ont, pack);
}
} // BackwardsCompatibleWithToComment
```

本体定义元模型（ODM），v1.1　323

===== [原文第 338 页] =====

D.4.4 类

D.4.4.1 OWL 类到 UML 类

OWL 中的类由 uri 标识，但作为空白节点的限制类除外。UML 中的类在包内由名称标识。

```
top relation OClassToUClass
{
checkonly domain owl cl:OWLClass {ontology = ont : OWLOntology};
enforce domain uml ucl:Class {owningPackage = pack : Package};
when {
OntoToPackage(ont, pack)
};
where {
UClassToClass(cl, ucl);
AnonClassToClass(cl, ucl);
}
} // OClassToUClass
```

D.4.4.2 由 URI 标识的类

```
relation UClassToClass
// map an OWL class identified by uri to a topic.
{
identifier, un : string;
checkonly domain owl cl:OWLclass {uriRef = :UniformResourceIdentifier{name = identifier}};
// Note that an instance of an anonymous class fails to have a uri, so is excluded
enforce domain uml ucl:Class {name = un};
where {
URIRefToName(identifier, un);
}
} // UClassToClass
```

D.4.4.3 匿名类到类

OWL 中的匿名类是空白节点，由 nodeID 标识。该标识符在本体内唯一，尽管不持久。该标识符将充当相应 UML 类的名称，而在 UML 中名称是持久的。

```
relation AnonClassToClass
// map an anonymous OWL class to a UML class.
{
ID : string;
checkonly domain owl aclass:OWLClass {nodeID = ID};
enforce domain uml ucl : Class {name = ID};
when{
aclass.uriRef->isEmpty; // Some classes have also uri refs. These classes are not
anonymous.
}
} // AnonClassToClass
```

324　本体定义元模型（ODM），v1.1

===== [原文第 339 页] =====

D.4.5 层次结构

D.4.5.1 子类、等价类

```
top relation SubclassToGeneralization
// map the RDFSsubclassOf meta-association to a UML subclass/superclass relationship (Figure
D.6).
{
checkonly domain owl subcl:OWLClass {RDFSsubClassOf = supercl : OWLClass};
enforce domain uml usubcl:Class {superClass = usuper : Class};
when {
OClassToUClass(subcl, usubcl);
OClassToUClass(supercl, usuper);
} // SubclassToGeneralization
top relation EquivalentClassToMutualGeneralization
// map equivalent classes to a pair of UML subclass/superclass relationships (Figure D.6).
{
checkonly domain owl class1:OWLClass {OWLEquivalentClass = class2 : OWLClass};
enforce domain uml uclass1:Class {superClass = class2 : Class{superClass = class1}};
when {
OClassToUClass(class1, uclass1);
OClassToUClass(class2, uclass2);
} // EquivalentClassToMutualGeneralization
```

D.4.5.2 全超类

OWL 有一个称为 owl:Thing 的全超类，充当对象属性的默认定义域与值域。供 UML 使用的可比模型库元素见附录 A 子条款 A.6 表 A.4，它是为在下面 QVT 映射中使用而创建的。

```
top relation UniversalSuperclass
{
owlcl : OWLClass;
checkonly domain owl ont : OWLOntology{};
enforce domain uml thing : Class(name = “Thing”, owningPackage = pack : Package,
_class = ucl : Class}; // _class is opposite metaproperty to superClass
when {
OntoToPackage(ont, pack);
owlcl = ont.owlUniverse; // will instantiate for each OWL object which is an OWL-
Class
ucl = pack.ownedMember; // will instantiate for each ownedMember which is a Class
SubclassToGeneralization(owlcl, ucl); // forces wait until subclasses structure has
been generated
ucl.superClass->isEmpty; // selects only those classes without superclasses
}
} //UniversalSuperclass
```

D.4.6 构造出来的类

OWL 允许通过并、交与差来构造类。OWL 还允许把类声明为不相交。并和交可以映射为子类关系，而不相交与差不被映射。

```
top relation IntersectionToUML
```

本体定义元模型（ODM），v1.1　325

===== [原文第 340 页] =====

```
// OWL intersection to subclass relationships
// Wil generate an instance of superClass for each instance of OWLintersectionOf
{
checkonly domain owl interclass : IntersectionClass{OWLintersectionOf = oclass : OWLClass,
ontology = ont : OWLOntology};
enforce domain uml usub:Class{superClass = uclass : Class, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
OClassToUClass(interclass, usub);
OClassToUClass(oclass, uclass);
}
} // IntersectionToUML
top relation UnionToUML
// OWL union to subclass relationships
// Wil generate an instance of _Class for each instance of OWLunionOf
{
checkonly domain owl unclass : UnionClass{OWLunionOf = oclass : OWLClass,
ontology = ont : OWLOntology};
enforce domain uml usuper:Class{_Class = uclass : Class, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
OClassToUClass(unclass, usuper);
OClassToUClass(oclass, uclass);
}
} // UnionToUML
```

D.4.7 数据范围

OWL 中的数据范围要么是字面量类型，要么是字面量枚举。字面量类型的映射是应用特定的，而枚举对应于 UML 中的枚举。

```
top relation EnumerationToEnumeration
{
checkonly domain owl edt:OWLDataRange{OWLoneOf = ol:RDFSLiteral{lexicalForm = v}};
enforce domain uml enum:Enumeration{ownedLiteral = ul : EnumerationLiteral};
where {
OWLLiteralToUMLLiteral(ol, ul); // Not supplied
OClassToUClass(edt, enum);
}
} // EnumerationToEnumeration
```

D.4.8 值域限制类

限制类 allValuesFrom、someValuesFrom 与 HasValue 定义了定义域的子类，指定属性在这些子类上具有受约束的取值。这里提供的映射使用匿名类，声明为属性定义域（若有）的子类，并在附着的注释中标明限制。hasValue 的映射只包含值为字面量的情形。

```
top relation AllValuesFromToClass
{
cn, pn : string;
up : UML:...:Kernel:Property;
checkonly domain owl avr : AllValuesFromRestriction{OWLallValuesFrom = oc : OWLClass,
```

326　本体定义元模型（ODM），v1.1

===== [原文第 341 页] =====

```
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“AllValuesFrom “ + cn + “ on “ pn)};
when {
OClassToUClass(avr, rcl);
OWLPropToUMLProp(op, up);
}
where {
cn = rcl.name;
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // AllValuesFromToClass
relation SubclassOfPropDomain
// Makes UML mapping of restriction class subclas of mapping of property domain, if any
{
checkonly domain owl op:Property{RDFSdomain = oc : OWLClass};
enforce domain uml uc:Class{superClass = uc};
when {
OClassToUclass(oc, uc);
}
} // SubclassOfPropDomain
top relation SomeValuesFromToClass
{
cn, pn : string;
up : UML::...::Kernel::Property;
checkonly domain owl svr : SomeValuesFromRestriction{OWLsomeValuesFrom = oc : OWLClass,
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“SomeValuesFrom “ + cn + “ on “ pn)};
when {
OClassToUClass(svr, rcl);
OWLPropToUMLProp(op, up);
}
where {
cn = rcl.name;
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // SomeValuesFromToClass
top relation HasValueToClass
// Only applies to case where value is a literal
{
v, pn : string;
up : UML:...:Kernel:Property;
checkonly domain owl hvr : HasValueRestriction{OWLhasValue = olit : RDFSLiteral{lexicalForm
= v},
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“HasValue “ + v + “ on “ pn)};
when {
OClassToUClass(hvr, rcl);
OWLPropToUMLProp(op, up);
}
where {
```

本体定义元模型（ODM），v1.1　327

===== [原文第 342 页] =====

```
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // HasValueToClass
```

D.4.9 OWL 中的属性

OWL 中的属性在概念上与 UML 中的属性和关联相似，但在细节上大不相同。映射尽可能遵循 14.3.6 给出的档案。

OWL 属性在下列情形下将映射为 UML 属性，即某个 Class 的 ownedAttribute：

- 它是数据属性。
- 它是没有逆且非逆函数性的对象属性。

OWL 属性在下列情形下将映射为 UML 二元关联：

- 它是带有逆的对象属性（包括对称属性）。此时该属性与其逆映射为该关联的两端。
- 它是逆函数性的。逆函数性属性生成其值域的一个划分。即使它没有逆，也必须映射为关联，因为相应的多重性必须施加在与逆函数性属性对应端相对的那一端上。

基数约束将映射为多重性，这包括函数性与逆函数性属性。

属性可以有多个类被声明为其定义域，也可以有多个类被声明为其值域。无论哪种情形，结果都是：

- 未声明类 —— owl:Thing
- 声明了一个类 —— 该类
- 声明了多个类 —— 所声明诸类的交。

D.4.9.1 属性到所属属性

```
top relation DTPropToAttribute
{
identifier, un : string;
checkonly domain owl dtp:OWLDataTypeProperty {uriRef = :UniformResourceIdentifier{name =
identifier},
RDFSrange = :TypedLiteral {datatypeURI = dt},
ontology = ont:OWLOntology};
enforce domain uml prop : Property{name =un, owningPackage = pack : Package, type = tp :
PrimitiveType};
when {
OntoToPackage(ont, pack);
LiteralToPrimitiveType(dt ,tp); // relates RDF literal types to UML primitive types
}
where {
URIRefToName(identifier, un);
}
} //DTPropToAttribute
```

328　本体定义元模型（ODM），v1.1
===== [原文第 343 页] =====

```
top relation ObjPropToAttribute
{
identifier, un : string;
checkonly domain owl op:OWLObjectProperty {uriRef = :UniformResourceIdentifier{name =
identifier},
ontology = ont:OWLOntology};
enforce domain uml prop : Property{name =un, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
op.inverseProperty->isEmpty; // no inverse
op.OWLinverseOf->isEmpty;
not op.oclIsTypeOf(SymmetricProperty); // not its own inverse
not op.oclIsTypeOf(InverseFunctional); // not inverse functional
}
where {
URIRefToName(identifier, un);
}
} //ObjPropToAttribute
top relation AddAttributeClass
// Property and domain already mapped. Add Class.
{
checkonly domain owl prop:Property{};
enforce domain uml upr:Property{class = cl : Class};
when {
ObjPropToAttribute(prop, upr) OR DTPropToAttribute(prop, upr);
PropDomain(prop, cl);
}
} //AddAttributeClass
top relation AddAttributeType;
// property and range already mapped. Add type.
{
checkonly domain owl prop:Property{};
enforce domain uml upr:Property{type = cl};
when {
ObjPropToAttribute(prop, upr);
PropRange(prop, cl);
}
} // AddAttributeType
```

D.4.9.2 属性到关联

```
top relation PropertyPairToAssociation
// Property and its inverse go to an association whose name is the concatenation of the prop-
erty names.
{
assocID : string;
pack1 : Package;
checkonly domain owl prop:Property{ontology = ont:OWLOntology,
OWLinverseOf = invp : Property{ontology = invont : OWLOntology}};
enforce domain uml assn : Association(memberEnd = ps : Sequence(Property) {p1, p2},
name = assocID, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack); // association will be in this package
```

本体定义元模型（ODM），v1.1　329

===== [原文第 344 页] =====

```
OntoToPackage(invont, pack1); // even though the inverse might be in another ontol-
ogy
invp.equivalentProperty->isEmpty; // no equivalent properties
invp.OWLEquivalentProperty->isEmpty;
}
where {
PropertyToAProperty(prop, p1);
PropertyToAProperty(invp, p2);
assocID = p1.name + p2.name; // Association name is concatenation of property names
}
} // PropertyPairToAssociation
top relation SymmetricPropToAssociation
// Symmetric property goes to an association both of whose member ends are the same property
{
assocID : string;
checkonly domain owl prop:SymmetricProperty{ontology = ont:OWLOntology};
enforce domain uml assn : Association{memberEnd = ps : Sequence(Property) {p1, p1},
name = assocID, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack); // association will be in this package
}
where {
PropertyToAProperty(prop, p1);
assocID = p1.name;
}
} // SymmetricPropToAssociation
top relation InverseFunctToAssociation
// Inverse functional property with no inverse go to an association
{
checkonly domain owl prop:InverseFunctionalProperty{ontology = ont:OWLOntology};
enforce domain uml assoc:Association{memberEnd = ps : Sequence(Property){p1, p2},
name = assocID, owningPackage = pack : Package};
when {
prop.OWLinverseOf->isEmpty; // The inverse functional property has no inverse
declared
prop.inverseProprety->IsEmpty;
OntoToPackage(ont, pack); // association will be in this package
}
where {
PropertyToAProperty(prop, p1);
PropertyToOppProperty(prop, p2);
assocID = p1.name;
}
} //InverseFunctToAssociation
relation PropertyToAProperty
// OWL property to UML property in context of an association end
{
identifier, un : string;
checkonly domain owl prop:Property{uriRef = :UniformResourceIdentifier{name = identi-
fier}};
enforce domain uml uprop : Property{name = un};
where {
```

330　本体定义元模型（ODM），v1.1

===== [原文第 345 页] =====

```
URIRefToName(identifier, un);
}
} // PropertyToAProperty
relation PropertyToOppProperty
// OWL property to opposite UML property in context of an association end (for inverse func-
tional properties)
// This property has no corresponding OWL property, so can be fully specified.
{
identifier, un, onopp : string;
checkonly domain owl prop:Property{uriRef = :UniformResourceIdentifier{name = identi-
fier}};
enforce domain uml uprop : Property{name = unopp, lowerValue = ‘0’, upperValue = ‘1’};
where {
URIRefToName(identifier, un);
unopp = “opposite_” + un;
}
} // PropertyToAProperty
top relation AddTypeAssocEnd
// association already mapped. Add types to properties at association ends.
// The type of the association end property is the class corresponding to the range of the cor-
responding OWL property
{
checkonly domain owl prop:Property{};
enforce domain uml Assn:Association(memberEnd = upr : Property{type = ran : Class}};
when {
PropertyToAProperty(prop, upr);
PropRange(prop, ran);
}
} // AddTypeAssocEnd
relation OWLPropToUMLProp
// Returns the UML property corresponding to an OWL Property. The UML property has already
been created.
{
checkonly domain owl prop:Property{};
enforce domain uml uprop : Property{};
when {
DTPropToAttribute(prop, uprop) OR
ObjPropToAttribute(prop, uprop) OR
PropertyToAProperty(prop, uprop);
}
} // OWLPropToUMLProp
```

D.4.10 定义域、值域与属性类型

D.4.10.1 定义域

```
top relation PropDomain
{
checkonly domain owl prop:Property {};
enforce domain uml cl : Class{};
where {
DefaultDomain(prop, cl);
```

本体定义元模型（ODM），v1.1　331

===== [原文第 346 页] =====

```
SingleDomain(prop, cl);
MultDomain(prop, cl);
}
} // PropDomain
relation DefaultDomain
// Create default domain for property
{
checkonly domain owl prop:Property{ontology = ont : OWLOntology};
enforce domain uml usuper : Class{};
when {
prop.RDFSdomain->isEmpty; // no domains declared, so default
UniversalSuperclass(ont, usuper); // usuper has already been created for this ontol-
ogy
}
} // DefaultDomain
relation SingleDomain
// Find single domain for property
{
checkonly domain owl prop:Property{RDFSdomain = dom: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml domcl : Class{};
when {
prop.RDFSdomain->size() = 1; // only one domain declared
OClassToUClass(dom, domcl);
}
} // SingleDomain
relation MultDomain
// Find intersection of multiple domains for property as subclass called “DomainIntersection_”
+ name of property
// Assumed that the collection of domains of a property is the deductive closure of all sources
of domains, in particular a range of an inverseOf property
{
din : string;
obj : NamedElement;
checkonly domain owl prop:Property{RDFSdomain = dom: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml domintcl : Class{name = rin, superClass = domcl: Class,
owningPackage = pack :Package};
when {
prop.RDFSdomain->size() > 1; // if more than one domain declared
OClassToUClass(dom, domcl); // will be instantiated once for each class
OWLPropToUMLObj(prop, obj); // Need the property to be created so can get its name
OntoToPackage(ont, pack);
}
where {
din = “DomainIntersection_” + obj.name;
}
} // MultDomain
```

D.4.10.2 值域

```
top relation PropRange
```

332　本体定义元模型（ODM），v1.1

===== [原文第 347 页] =====

```
{
checkonly domain owl prop:Property {};
enforce domain uml cl : Class{};
where {
DefaultRange(prop, cl);
SingleRange(prop, cl);
MultRange(prop, cl);
}
} // PropRange
relation DefaultRange
// Create default range for property
{
checkonly domain owl prop:Property{ontology = ont : OWLOntology};
enforce domain uml usuper : Class{};
when {
prop.RDFSrange->isEmpty; // no ranges declared, so default
UniversalSuperclass(ont, usuper); // usuper has already been created for this ontol-
ogy
}
} // DefaultRange
relation SingleRange
// Find single range for property
{
checkonly domain owl prop:Property{RDFSrange = ran: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml rancl : Class{};
when {
prop.RDFSrange->size() = 1; // only one range declared
OClassToUClass(ran, rancl);
}
} // SingleRange
relation MultRange
// Find intersection of multiple ranges for property as subclass called “RangeIntersection_” +
name of property
// Assumed that the collection of ranges of a property is the deductive closure of all sources
of ranges, in particular a domain of an inverseOf property
{
rin : string;
obj : NamedElement;
checkonly domain owl prop:Property{RDFSrange = ran: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml ranintcl : Class{name = rin, superClass = rancl: Class,
owningPackage = pack : Package};
when {
prop.RDFSrange->size() > 1; // if more than one range declared
OClassToUClass(ran, rancl); // will be instantiated once for each class
OWLPropToUMLObj(prop, obj); // Need the property to be created so can get its name
OntoToPackage(ont, pack);
}
where {
rin = “RangeIntersection_” + obj.name;
}
```

本体定义元模型（ODM），v1.1　333

===== [原文第 348 页] =====

```
} // MultRange
```

D.4.11 基数与多重性

```
top relation CardinalityToMultiplicitiy
{
checkonly domain owl oprop : Property{};
enforce domain uml uprop : Property{};
when {
OWLPropToUMLProp(oprop, uprop); // Delays until properties have been created
}
where {
if oprop.oclIsTypeOf(FunctionalProperty) {
FunctionalToUMult(oprop, uprop);
FunctionalInverseFunToULMult(oprop, uprop);
} } else if oprop.oclIsTypeOf(InverseFunctionalProperty){
InvFunctionalToUMult(oprop, uprop);
} else {
CardToULMult(oprop, uprop);
MaxCardToUMult(oprop, uprop);
MinCardToLMult(oprop, uprop);
}
AddUnlimitedMax(uprop);
AddZeroMin(uprop);
}
} // CardinalityToMultiplicitiy
relation CardToULMult
// max and min cardinality are the same
{
c : string;
checkonly domain owl oprop : Property{
propertyRestriction = :CardinalityRestriction{OWLCardinality = :TypedLiteral{lexi-
calForm = c}};
enforce domain uml uprop : Property{upperValue = c, lowerValue = c};
} //MaxMinCardToULMult
relation MaxCardToUMult
// max cardinality
{
u : string;
checkonly domain owl oprop : Property{
propertyRestriction = :MaxCardinalityRestriction{OWLmaxCardinality = :TypedLit-
eral{lexicalForm = u}}};
enforce domain uml uprop : Property{upperValue = u};
} //MaxCardToUMult
relation MinCardToLMult
// min cardinality
{
l : string;
checkonly domain owl oprop : Property{
propertyRestriction = :MinCardinalityRestriction{OWLminCardinality = :TypedLit-
eral{lexicalForm = l}}};
enforce domain uml uprop : Property{lowerValue = l};
```

334　本体定义元模型（ODM），v1.1

===== [原文第 349 页] =====

```
} //MinCardToLMult
relation FunctionalToUMult
// Functional property
{
checkonly domain owl oprop : FunctionalProperty{};
enforce domain uml uprop : Property{upperValue = “1”};
} //FunctionalToUMult
relation InvFunctionalToUMult
// If a inverse functional property has an inverse, the multiplicity goes on the inverse
{
checkonly domain owl ifprop : InverseFunctionalProperty{};
enforce domain uml opprop : Property{upperValue = ‘1’};
when {
ifprop.OWLinverseOf->exists(invprop : Property | PropertyToAProperty(invprop,
opprop))
or
ifprop.inverseProperty->exists(invprop : Property | PropertyToAProperty(invprop,
opprop))
}
} // InvFunctionalToUMult
relation AddUnlimitedMax
// Add unlimited max cardinalities to UML properties with no max cardinality
{
enforce domain uml prop:Property{upperValue = “*”};
when {
prop.upperValue->isEmpty;
}
} // AddUnlimitedMax
relation AddZeroMin
// Add zero min cardinalities to UML properties with no min cardinality
{
enforce domain uml prop:Property{lowerValue = “0”};
when {
prop.lowerValue->isEmpty;
}
} // AddZeroMin
```

D.4.12 子属性、等价属性

```
top relation SubpropertyToGeneralization
// a property generalizes by subsetting
{
checkonly domain owl prop: Property{RDFSsubPropertyOf = superprop : Property};
enforce domain uml uprop{subsettedProperty = superuprop : Property};
when {
OWLPropToUMLObj(prop, uprop);
OWLPropToUMLObj(superprop, superuprop);
}
} //SubpropertyToGeneralization
top relation EquivPropertyToGeneralizations
```

本体定义元模型（ODM），v1.1　335

===== [原文第 350 页] =====

```
// a Equivalent properties by mutual subsetting
{
checkonly domain owl prop: Property{OWLequivalentProperty = equivprop : Property};
enforce domain uml uprop : Property{subsettedProperty = equivuprop : Property{
subsettedProperty = uprop}};
when {
OWLPropToUMLObj(prop, uprop);
OWLPropToUMLObj(equivprop, equivuprop);
}
} //EquivPropertyToGeneralizations
```

D.4.13 注释属性到注释

OWL 拥有注释属性设施，包括若干内建注释属性，其定义域为 OWLUniverse，而 UML 只有 NamedElement 上的注释。注意，OWLversionInfo 是注释属性而非本体属性。还应注意，由于该映射不把个体映射到 UML，个体上的注释属性不被映射。

内建注释属性建模为元关联，而用户定义的注释属性是 OWLAnnotationProperty 的实例。

```
top relation VersionInfoToComment
{
v : string;
checkonly domain owl res :OWLUniverse{OWLversionInfo = :RDFSLiteral{lexicalForm = v}};
enforce domain uml ne :NamedElement{ownedComment = :Comment{body = (“Version “ + v)}};
when {
UniverseToNamedElement(res, ne);
}
} // VersionInfoToComment
relation UniverseToNamedElement
{
checkonly domain owl res :OWLUniverse{};
enforce domain uml ne :NamedElement{};
when {
OntoToPackate(res, ne) OR
OClassToUClass(res, ne) OR
OWLPropToUMLProp(res, ne);
}
} // UniverseToNamedElement
function StringFromURIRef(uriref : URIReference) : string
{
uriref.fragmentIdentifier.name->isEmpty then uriref.name
else uriref.name + “#” + uriref.fragmentIdentifier.name;
} // StringFromURIRef
top relation RDFSCommentToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFScomment = :RDFSLiteral{lexicalForm = com}};
enforce domain uml ne:NamedElement(comment = com);
when {
```

336　本体定义元模型（ODM），v1.1
===== [原文第 351 页] =====

```
UniverseToNamedElement(res, ne);
}
} // RDFSCommentToComment
top relation RDFSLabelToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSlabel = :RDFSLiteral{lexicalForm = com}};
enforce domain uml ne:NamedElement(comment = com);
when {
UniverseToNamedElement(res, ne);
}
} // RDFSLabelToComment
top relation SeeAlsoToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSseeAlso = sr : RDFSResource};
enforce domain uml ne:NamedElement(comment = com};
when {
UniverseToNamedElement(res, ne);
}
where {
if sr->oclIsTypeOf(RDFSLiteral) then com = sr.lexicalForm
else com = StringFromURIRef(sr.uriRef);
}
} // SeeAlsoToComment
top relation IsDefinedByToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSisDefinedBy = sr : RDFSResource};
enforce domain uml ne:NamedElement(comment = com};
when {
UniverseToNamedElement(res, ne);
}
where {
if sr->oclIsTypeOf(RDFSLiteral) then com = sr.lexicalForm
else com = StringFromURIRef(sr.uriRef);
}
} // IsDefinedByToComment
top relation AnnotationPropertyToComment
// Map instances of annotation properties to comments. Excludes built-in annotation proper-
ties.
{
propuribase, propfrag, note : string;
checkonly domain owl ap :OWLAnnotationProperty{uriRef = propuri:URIReference,
predicateStatement = :RDFStatement{
RDFsubject = res : OWLUniverse, RDFobject = obj : RDFSResource};
enforce domain uml ne:NamedElement{comment = (propname + “ “ + note)};
when {
UniverseToNamedElement(res, ne);
}
where {
```

本体定义元模型（ODM），v1.1　337

===== [原文第 352 页] =====

```
propname = StringFromURIRef(propuri);
if obj->oclIsTypeOf(RDFSLiteral) then note = obj.lexicalForm
else note = StringFromURIRef(obj.uriRef);
}
} // AnnotationPropertyToComment
} // transformation OWLUMLSource
```

D.5 OWL 有而 UML 没有

D.5.1 谓词定义语言

OWL 允许用 subClassOf 声明子类，或从用其他类给出的类定义中推断子类。它还允许把类定义为满足某限制表达式的个体集合。这些表达式可以是其他类的布尔组合（intersectionOf、unionOf、complementOf），或对属性施加的取值限制（要求给定属性具有特定取值——hasValue）。把 equivalentClass 属性应用于限制表达式，可以基于属性限制来定义类。

例如，类定义：

```
<owl:Class rdf:ID=”TexasThings”>
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource=”#locatedIn” />
<owl:allValuesFrom rdf:resource=”#TexasRegion” />
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

把类 TexasThings 定义为属性 locatedIn 之定义域的子类。这些个体恰好是这样一些个体：其 locatedIn 的值域处于 TexasRegion 类之中。给定我们已知某个体是 TexasThings 的实例，就可以推断它具有属性 locatedIn，且与之关联的 locatedIn 的所有取值都是 TexasRegion 的实例。反过来，若我们有一个体具有属性 locatedIn，且与该个体关联的 locatedIn 的所有取值都在 TexasRegion 中，我们就可以推断该个体是 TexasThings 的实例。

由于可以从个体的性质推断出它是某个给定类的成员，我们可以把复杂类与属性限制看作一种谓词定义语言。

UML 提供但并不强制使用谓词定义语言 OCL。注意，可以为 UML 构建一个涵摄推理器（subsumption reasoner）。但由于 UML 是强类型的，只有当模型库中提供了全超类时——而实践中这很少提供——它才能按 OWL 所要求的方式工作。

OCL 与 CL（公共逻辑）是与 ODM 相关的两种谓词定义语言。两者都比 OWL Full 的复杂类与属性限制表达式更具表达力。还有其他表达力各异的谓词定义语言，特定应用可能希望使用它们。

ODM 不强制任何特定的谓词定义语言，但会为启用应用所选谓词定义语言的包提供一个位置。特别地，ODM 包含一个 CL 的元模型。

（脚注 6：OWL Web 本体语言指南 http://www/w3/org/TR/2003/PR-owl-guide-20031215/ 第 3.4.1 节）

338　本体定义元模型（ODM），v1.1

===== [原文第 353 页] =====

D.5.2 名称

计算应用中一个常见的假设是：在一个命名空间内，同一个名称总是指称同一个对象，而不同名称总是指称不同对象（唯一名假设）。其结果是，给定一个名称集合，就可以数出名称的数目，并推断这些名称指称那样多个对象。

OWL 中的名称默认不满足唯一名假设。同一个名称总是指称同一个对象，但一个给定对象可以由多个不同名称指称。因此，数一个名称集合并不能保证推断出该集合指称那样多个对象。不过，名称在概念上是常量而非变量。

OWL 提供了约束名称的特性。可以声明唯一名假设适用于一组名称（allDifferent）。可以声明一个名称与另一个名称指称同一对象（sameAs）。可以声明一个名称与一组名称中任何名称所指称的对象都不同（differentFrom）。

可以声明两个类等价（equivalentClass），也可以声明两个属性等价（equivalentProperty）。等价的类具有相同的外延，等价的属性链接相同的对子。

尽管 UML 类可以定义为包含一个确定的名称集合，但 M0 层的名称并未被规定。用 UML 建模的应用经常使用默认采用唯一名假设的 SQL 之类的系统来实现，但这并不是强制的。UML 对 M0 层的名称没有任何约束。

特别地，允许用 UML 建模的应用在 M0 层使用存在量化的变量作为名称来实现。注意，UML 约束语言 OCL 使用变量，而 OWL 完全不支持变量。

D.6 UML 有而 OWL 没有

D.6.1 行为及相关特性

UML 允许规定行为特征，用以声明系统的能力与动态方面。OCL 可用于限制派生属性。UML 中可用来描述应用程序的设施包括：

- 操作（operation），描述方法的参数；
- 静态操作，为所有子类提供共享的实现；
- 接口类，为一组属性与操作规定接口，可由一个或多个类实现；
- 主动类，即每个实例都有独立执行控制线程的类。

ODM 略去了 UML 的这些特性。

D.6.2 复杂对象

UML 支持类之间"部分-整体"（part-of）关系的多种形态。一般而言，一个（部分的）类可以与多个（整体的）类建立部分-整体关系。其中一种形态（组合，composition）规定给定（部分）类的每个实例至多是一个整体的部分；另一种（聚合，aggregation）规定部分类的实例可以在整体类的实例之间共享。

本体定义元模型（ODM），v1.1　339

===== [原文第 354 页] =====

类中定义的组合结构规定类在运行时按照连接器进行协作的实例。它们用来展示内部类实例的有效组合，以及这些实例如何结合形成包含类的结构。这些图扩展了类图的能力：类图并不规定内部部分在包含类内部如何组织，也没有直接手段规定内部部分的接口如何与其环境交互。

端口（port）对内部实例如何组织进行建模。端口定义类与其环境之间、或类与其内容之间的交互点。它们允许把所需接口与提供接口分组为组件与外部世界进行的逻辑交互。协作（collaboration）为对连接器所扮演的角色建模提供构造。

尽管并不严格属于复杂对象特性集，特性模板（feature，参数化类）在参数化类为复杂类时最有用。例如，可以为电影定义一个多媒体对象类，并把它用作一组电影题材类的模板；或者用一个复杂对象给出聚变堆仪表测量的结果，作为包含不同目标实验结果的类的模板。

尽管人们认识到本体中需要建模部分拓扑关系的设施，而且 UML 在这一领域提供了某种能力，但就现阶段把具体的部分拓扑建模特性纳入 ODM 而言，对既有模型的范围与语义似乎尚无足够共识。

D.6.3 访问控制

UML 允许把属性指定为只读。它还允许类拥有公共与私有的元素。ODM 略去访问控制特性。

D.6.4 档案

UML 有一种称为档案（Profile）的设施，专业开发者可以通过定义构造型对建模语言做轻量级扩展，构造型定义元类的子类。这使开发者既可以把元类细分为若干种类，也可以重命名元类。

OWL DL 没有类似的设施。在 OWL Full 中，可以通过定义 owl:Class 或 rdf:Property 的子类达到同样效果，因为 OWL 是它自己的元语言。

档案化使得复用 UML 图形渲染约定、并利用 UML 图形编辑器及其他工具成为可能。构造型用于扩展基本符号的功能，从而减少用户必须记住的符号数量。虽然 OWL 没有标准的图形表示，但 ODM 为 RDF 与 OWL 提供的档案提供了这样一种表示。由于 OWL DL 不支持构造型等价物，且 OWL Full 中构造型的功能等价物是用户能力而非 UML 中的元建模者能力，从 UML 到 OWL 与从 OWL 到 UML 的映射均不考虑该特性。

340　本体定义元模型（ODM），v1.1

===== [原文第 355 页] =====

附录 E

映射——说明性、非规范性

在为 ODM 各种语言开发映射的过程中，团队得出结论：我们规定的映射在实践中无法成为规范性的。

例如，在 10.2.3 的讨论中，我们看到有两种不同的方式把 N 元关联从 UML 映射到 OWL，取决于以 OWL Full 还是 OWL DL 为目标。在 10.2.2 中我们注意到，OWL 有一个强制性的全超类（owl:Thing），它可以映射为 UML 中的全超类，但这有悖于 UML 建模的通常做法。一个具体项目可以分析 OWL 源模型中全局属性的用法，并选择在 UML 目标中声明若干更泛但并非全局的超类。

在 W3C 语义网最佳实践与部署工作组关于主题图映射的报告 [RDF/TM] 中，多处指出映射特定结构存在不同方式，且每种方式各有利弊。在任何具体项目中，都会权衡利弊做出设计决策，因此不同项目会以不同方式进行映射。

问题有若干种。第一种我们可以称为结构混同（structure conflation）：一个系统中的两个构造映射为另一个系统中的单一构造。在这种情形下，通用映射无法往返（round trip）。例如，UML 的二元关联与类值属性都映射为 OWL 属性。在主题图中，三种不同的标识符映射为 OWL 中的一种。但没有什么能阻止一个具体项目规定命名约定，从而在目标中留下"源是何种构造"的记录，并在后续开发中维持该约定。

第二种问题我们称之为结构损失（structure loss）：一个复杂构造被映射为一组更简单的构造。目标元模型中没有足够的信息，使通用映射能够把简单构造的集合映射回源元模型中的复杂构造。这里的例子是 UML 的 N 元关联与关联类，它们被映射为一个类和一组属性。在主题图中，Association 构造自身有类型，并拥有 N 个有类型的角色。该关联映射为一个类，有类型的角色映射为属性。一般而言，无法可靠地进行反向映射。但同样，没有什么能阻止一个具体项目使用命名约定或注释来保留对结构的记忆，并在后续维护中保持这些约定，从而能够反向映射。

或者，一个 TM 项目可以决定把自己限制在二元关联上，那样在该特定情形下就能把关联直接映射为属性。

第三种问题我们称之为陷门映射（trapdoor mapping）：源中某一种构造被映射为目标中某种一般结构的一种非常特定的安排。类比于密码学：加密函数把任何明文变成密文，但几乎没有密文能映射回明文。

在主题图中，这出现在把范围（scope）与变体名映射为 OWL 中以 TM URI 标识的特定属性之时。OWL 属性映射为带有以 OWL URI 命名的特定角色的 TM 关联。除非反向映射的源碰巧维持这些约定，否则不可能以合理的方式反转。

第四种问题源自我们所说的特性缺失（feature lack）：目标元模型缺少源中存在的特性。此时没有明显的通用方式来映射该特性。但在具体项目中，该特性可能以某种特定方式使用，从而通过命名约定映射到特定化的目标特性。相对于 UML 或主题图的 OWL 限制类即属此类。

本体定义元模型（ODM），v1.1　341

===== [原文第 356 页] =====

第五种问题我们称之为不相容的结构原则。各元模型的组织方式截然不同。UML 以类为中心组织，实例是从属对象。OWL 既有类又有个体，二者仅由一个全超类分型。在主题图中，Topic 实例既可以有类型也可以没有类型。但一个具体项目可能会在这些结构的使用上遵循特定纪律，从而得到否则不可行的映射。

不过，ODM 提供的映射在实践中是有用的。首先，它们展示了一组映射设计选择的可行性，提供了具体项目可以据以变动的基线。其次，它们把各元模型之间的细节关系清晰地带到前台。这些关系可以帮助理解某一目标语言的人理解其他语言。UML 与 ER 相似，但两者都与 RDFS/OWL 大不相同，而这三者又都与 TM 截然不同。CL 的功能远比其他任何语言强大。

因此，尽管规范性映射不可行，我们认为这里给出的映射具有很强的说明性价值。

342　本体定义元模型（ODM），v1.1
===== [原文第 357 页] =====

附录 F

业务命名法元模型与 ODM 的关系

来自 CWM 标准的业务命名法（Business Nomenclature，BN）元模型如图 F.1 所示。

[图：业务命名法元模型，图见原文档]

图 F.1 - 业务命名法元模型

该元模型经过了重绘并略作修改，以便在不丢失任何本质内容的情况下简化图面：

- 略去了派生属性
- 略去了以 Nomenclature 为源的各关联上的聚合记法
- 略去了基数约束
- 略去了 Model Element 元类
- 略去了由 element/relatedelement 派生的 Concept 与 Term 处的两个关联

在本说明中，我们展示 BN 可以舒适地以 M1 模型（代替其原生的 M2 模型）表示，并表示在三个关键的 ODM 元模型中：UML、OWL 与主题图。

只需重新解释该图，我们就可以把 BN 展示为一个 UML 模型。

- 以矩形表示的词项（当两个矩形相连时指上方的矩形）原生的 MOF 类。要把 BN 看作 UML 模型，我们把这些矩形解释为 UML 的类。
- 以不加修饰的线的端点附着的词项，是成对的 MOF 关联及其反向关联的名称。在 UML 解释中，它们被解释为 UML 关联及其反向关联。
- 在相连的两个矩形中下方矩形里表示的词项，是 MOF 属性的名称。在 UML 解释中，它们被解释为 UML 属性。

本体定义元模型（ODM），v1.1　343

===== [原文第 358 页] =====

以箭头终止的线系表示 MOF 子类关系，无箭头一端的 MOF 类是有箭头一端 MOF 类的子类。在 UML 解释中，该线系表示 UML 子类关系。

类似地，MOF 基数约束（图中未显示）会被解释为 UML 基数约束。

现在我们想把 BN 看作一个 OWL 模型。注意，OWL 没有原生的图形记法。不过，第 16 章给出的从 UML 到 OWL 的映射使我们可以把该 MOF 图解释为一个 OWL 本体的可视化：

- UML 类是 OWL 类。
- UML 关联是成对的 OWL 对象属性及其逆。
- UML 属性是 OWL 数据属性。
- UML 子类是 RDFsubclassOf MOF 关联的 M1 实例。
- UML 基数约束是 OWL 基数限制。

有了这些解释，图 F.1 就是一个 OWL 模型的可视化。

以类似的方式，按照第 17 章"主题图到 OWL 的映射"中的映射，BN 元模型可以解释为一个主题图：

- OWL 类是主题（Topic）。
- OWL 对象属性是作为关联类型主题的 TM 主题。端点的名称被解释为作为关联角色类型主题的 TM 主题。
- OWL 数据属性是作为出现项类型主题的 TM 主题。
- OWL 子类是 TM Association 的 M1 实例，该实例与 Topic 的 M1 实例 'supertype-subtype' 一起参与 TM 的 type 元关联，其中 Topic 的 M1 实例分别扮演超类型与子类型角色。
- OWL 基数约束不被映射，因为 TM 不支持可比特性。

有了这些解释，图 F.1 就是一个主题图的可视化。

BN 在各系统中的一个实例是：

- 图 F.1 中 MOF 元模型的一个 M1 实例大概是 INSPEC 叙词表之类。所有元类都填充有具体字符串，表示该叙词表的词汇元素与组织它的高层构造。
- 该 UML 模型的一个 M0 实例将完全是同一回事，只是使用 UML 实例模型而非 MOF 实例模型。
- INSPEC 叙词表是一个 OWL 本体，即 BN 的 M1 模型实例，其 M0 总体由个体与陈述构成。
- INSPEC 叙词表是一个主题图，即由关联实例链接起来的主题实例的集合。（主题图元模型是 M2 与 M1 层构造的混合体，因此某些主题实例是 M1 的，另一些是 M0 的。）

最后，BN 的 M1 实例与等价 UML 模型的 M0 实例相同这一事实提示：与其在 MOF 的 M2 层，不如在 UML 的 M1 层为 BN 建模更为合适。当不存在其实例模型的 M1 实例时，ODM 各元模型的 M1 实例可以保持为空。BN 没有自己的实例模型，而是依赖 MOF 实例模型，亦即其他元模型的实例模型。

344　本体定义元模型（ODM），v1.1

===== [原文第 359 页] =====

ODM 能为其他系统的建模策略投去光亮，这一事实提示了 ODM 组件的又一种用途。特别地，组件"公共逻辑"拥有可靠的模型论，因此 CL 可用来为其他模型奠基，例如 SBVR（业务词汇与业务规则语义，Semantics of Business Vocabulary and Business Rules）或 PRR（产生式规则表示，Production Rule Representation）。

本体定义元模型（ODM），v1.1　345

===== [原文第 360 页] =====

346　本体定义元模型（ODM），v1.1

===== [原文第 361 页] =====

附录 G

MOF QVT：简要教程

G.1 总则

映射以最终采纳规范版本的 MOF 查询/视图/变换（Query / Views / Transformations）[MOF QVT] 表达。由于该规范非常新，我们在此给出 QVT 关系语言的一些要点，或许对读者有所帮助。更细节的要点以注释形式包含在各个映射条款中出现之处。

G.2 QVT 概要

一个变换表示为一个 Relation 语句，它有四个部分。其中两个部分，checkonly 与 when 子句，描述被变换模型中对象的模式。这些模式的元素由变量命名。如果模型中存在满足该模式的对象集合，则处于由变量命名的位置上的元素就实例化这些变量。如果这样的集合不止一个，变量就被多次实例化，每个集合一次。

另外两个部分，enforce 与 where 子句，执行变换。enforce 子句以与 checkonly 子句相同的方式描述一个模式，但当所描述的模式在模型中不存在时，就向模型添加足够的对象来满足该模式。where 子句通过调用其他 relation 指明必须执行的后续变换。变换对变量的每一组实例化执行一次。

when 子句包含被当作谓词处理的 relation 调用：若被调用 relation 的 checkonly 与 when 子句中的谓词得到满足，且其 where 子句所调用的各 relation 的 enforce 子句发现待构造的模式已经存在，则返回真。when 子句不做任何工作。when 子句还可以包含 OCL 表达式，这些表达式同样可以实例化变量。在 when 子句中，各谓词用分号或 "or" 连接，分号解释为合取，"or" 解释为析取。在求析取的值时，使析取为真的每个变量实例化都被相继生成。

可以使用 OCL 函数。

QVT 中有两种变量：原生 QVT 变量与 OCL 语句迭代器中出现的变量。原生 QVT 变量的作用域是它们出现的 relation。所有变量都必须声明类型，但声明可以出现在 checkonly 或 enforce 子句中，也可以通过专门的声明给出。变量不能在 relation 调用中声明。OCL 迭代器变量的作用域与 OCL 中一样，即限于其出现的子表达式。但包含 OCL 变量的 QVT relation 调用可以出现在迭代器的体内。

relation 以两种不同方式执行。顶层 relation（top relation）由系统执行。非顶层的 relation 通过在 where 子句中被调用而执行。两种 relation 都可以在 when 子句中被调用。checkonly 与 when 子句中的守卫模式控制顶层 relation 的求值次序。

relation 被调用时，其参数像普通过程调用一样传递。在 checkonly 与 where 子句的 domain 中声明的变量被视为形参，与调用序列中的变量按顺序对应。对象一经创建，其类型即固定。对象可以匹配指定其超类型的模式，但不能匹配指定其子类型的模式。因此，对象必须以其适用的最特定类型创建。在超类型中规定的对象属性可以由 where 子句中的 relation 添加，因此 MOF 常见的抽象类模型架构得到支持。注意，子类关系必须在 MOF 模型中直接声明。QVT 不识别相互重叠的子类。

本体定义元模型（ODM），v1.1　347

===== [原文第 362 页] =====

当模型元素 (A) 依赖另一模型元素 (B)（在成员端处有最小多重性大于 0 的关联）时，可以把映射 B 的 relation 放在映射 A 的 relation 的 when 子句中，使 A 的映射推迟到 B 的映射之后。

当模型元素 (B) 从属于另一模型元素 (A) 时，把映射 B 的 relation 放在映射 A 的 relation 的 where 子句中，使 B 在 A 之后映射。从属的模型元素 B 是 A 的一部分，离开 A 便几乎没有意义。B 常常会有一个包含 A 的标识符在内的标识符。但把一个元素视为从属于另一个元素是一项设计抉择，并没有绝对的标准。

G.3 存储库问题

QVT 中的映射涉及寻找模式的实例。因此，重要的是知道：为 QVT 模式匹配引擎服务的存储库必须能访问各 ODM 模型实例的哪些实例总体。同样的考虑也适用于存储库可能被要求执行的任何推理过程。

五个元模型中有四个拥有打包构造。在 UML 中，打包构造称为 Package；在 OWL 中称为 OWLOntology；在主题图中称为主题图；在公共逻辑中称为 Module。在这些元模型中，结构声明与约束的作用域受包含它们的打包构造、以及可能被导入其中的打包构造内容的限定。

而 RDFS 没有有边界的打包构造。RDFS 元素是 Statement 的实例，Statement 被分组为 Graph，Graph 可以有名字也可以没有。但 Graph 的实例并不必然具有任何语义相关性，特别地，它并不必然限定结构声明的作用域。

RDFS 的 Graph 元类与 OWL 的 OWLOntology 元类之间存在某种关系。所有 OWL 声明都等价于 RDF 语句，因此 OWL 声明涉及 RDF Graph。然而，给定的 RDF Graph 实例可以包含可能若干个本体的（部分），而给定的本体其部分可以分布在可能若干个 RDF Graph 中。

因此，在使用 QVT 执行映射或执行任何推理任务时，存储库必须能访问相关的打包结构内容及被导入结构的内容。模式计算与其他推理计算在范围上限于相关打包结构的内容。然而，在 RDFS 的情形下，应用负责使相关 RDF Graph 可被存储库可能被要求执行的任何推理机制访问。指明相关 Graph 的机制在 ODM 的范围之外。

存储库过程可访问的模型实例的实例总体与 MOF 的可导航性概念之间也有关系。存储库中的进程可以经由任何属性从一个对象链接到另一个对象，无论该属性是否被指定为可导航。把属性指定为可导航，是对存储库设计者的指示：要通过例如提供索引使利用该属性查找链接变得容易。使用非可导航属性虽然合法，但不受鼓励，理由是它不一定得到高效支持。

例如，在 UML 中没有规定把 Package 实例链接到可能导入它的包的属性。这反映了如下事实：一个包并不必然知道哪个其他包可能导入它。然而，若已知存储库包含所有相关包的内容，则相对于存储库的内容，可以找到导入给定包的所有包。

348　本体定义元模型（ODM），v1.1
