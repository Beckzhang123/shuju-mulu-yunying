# OMG 本体定义元模型规范（ODM）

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
