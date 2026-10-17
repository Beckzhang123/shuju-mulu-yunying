# OASIS LegalRuleML 核心规范 1.0

> 原文：OASIS LegalRuleML Core Spec 1.0.pdf ｜ 来源：OASIS（docs.oasis-open.org） ｜ 原文页数：92 页

===== [原文第 1 页] =====

LegalRuleML 核心规范 版本 1.0
OASIS 标准（OASIS Standard）
2021 年 8 月 30 日
本阶段（This stage）：
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html
（权威版本，Authoritative）
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.docx
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.pdf
前一阶段（Previous stage）：
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/cs02/legalruleml-core-spec-v1.0-
cs02.html（权威版本，Authoritative）
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/cs02/legalruleml-core-spec-v1.0-
cs02.docx
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/cs02/legalruleml-core-spec-v1.0-
cs02.pdf
最新阶段（Latest stage）：
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html
（权威版本，Authoritative）
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.docx
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.pdf
技术委员会（Technical Committee）：
OASIS LegalRuleML TC
主席（Chairs）：
Monica Palmirani（monica.palmirani@unibo.it），博洛尼亚大学 CIRSFID
Guido Governatori（Guido.Governatori@data61.csiro.au），联邦科学与工业研究组织（Commonwealth Scientific and Industrial Research Organisation），Data61
编辑（Editors）：
Monica Palmirani（monica.palmirani@unibo.it），博洛尼亚大学 CIRSFID
Guido Governatori（Guido.Governatori@data61.csiro.au），联邦科学与工业研究组织（Commonwealth Scientific and Industrial Research Organisation），Data61
Tara Athan（taraathan@gmail.com），个人（Individual）
Harold Boley（harold.boley@unb.ca），RuleML, Inc.
Adrian Paschke（paschke@inf.fu-berlin.de），RuleML, Inc.
Adam Wyner（a.z.wyner@swansea.ac.uk），个人（Individual）
附加产物（Additional artifacts）：
本文档是某工作产品（Work Product）的一个组成部分，该工作产品还包括：
- XSD 模式（schemas）：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/xsd-schema/
- RelaxNG 模式：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/relaxng/
- XSLT 转换：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/xslt/
- XSD 转换驱动程序：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/generation/
- RDFS 元模型：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/rdfs/
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品（Standards Track Work Product）版权 © OASIS Open 2021。保留所有权利。第 1 页，共 92 页

===== [原文第 2 页] =====

- 元模型图（Metamodel diagrams）：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/diagrams/
- 示例（Examples）：https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/examples/
声明的 XML 命名空间（Declared XML namespaces）：
- http://docs.oasis-open.org/legalruleml/ns/v1.0/
- http://docs.oasis-open.org/legalruleml/ns/mm/v1.0/
摘要（Abstract）：
本文档的目标是以法律规范（legal norms）、指南（guidelines）、政策（policies）与推理（reasoning）特有的形式化特征来扩展 RuleML。它定义了一个规范（以 XML-schema 与 Relax NG 表达），能够用一种丰富、清晰且富有含义的标记语言来表示法律规范性规则的种种特殊性。
状态（Status）：
本文档最近一次由 OASIS 会员在上述日期修订或批准。批准级别亦如上所列。请查看上文注明的"最新阶段"（Latest stage）位置，以获取本文档可能的后续修订版本。技术委员会（TC）产生的任何其他编号版本及其他技术工作列于 https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=legalruleml#technical。
TC 成员应将对本规范的意见发送至 TC 的邮件列表。其他人士在按 TC 网页（https://www.oasis-open.org/committees/legalruleml/）上"提交评论"（Send A Comment）按钮的说明完成订阅后，将意见发送至 TC 的公开评论列表。
本规范依据 OASIS 知识产权政策（OASIS IPR Policy）的"有限条款 RF 模式"（RF on Limited Terms Mode）提供，该模式是在技术委员会成立时选定的。关于是否已披露任何可能对本规范的实施必不可少的专利、以及任何专利许可条款的要约的信息，请参阅 TC 网页（https://www.oasis-open.org/committees/legalruleml/ipr.php）的知识产权（Intellectual Property Rights）部分。
注意，为本工作产品声明为规范性（Normative）的任何机器可读内容（计算机语言定义，Computer Language Definitions）均在单独的纯文本文件中提供。若此类纯文本文件与本工作产品的叙述性文档中的显示内容之间存在不一致，以单独纯文本文件中的内容为准。
引用格式（Citation format）：
引用本规范时，应使用以下引用格式：
[LegalRuleML-Core-v1.0]
LegalRuleML Core Specification Version 1.0. Edited by Monica Palmirani, Guido Governatori, Tara Athan, Harold Boley, Adrian Paschke, and Adam Wyner. 30 August 2021. OASIS Standard.
https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html.
Latest stage: https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html.
（译注：引用条目按风格指南保留英文原文。）
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 2 页，共 92 页

===== [原文第 3 页] =====

声明（Notices）
版权 © OASIS Open 2021。保留所有权利。
下文中所有首字母大写的术语均具有 OASIS 知识产权政策（"OASIS IPR Policy"）中赋予它们的含义。完整政策可在 OASIS 网站上找到。
本文档及其译文可以复制并提供给他人，对其加以评论、解释或协助其实施的衍生作品可以全部或部分地编制、复制、出版和分发，不受任何形式的限制，前提是上述版权声明和本节内容包含在所有此类副本和衍生作品中。但是，本文档本身不得以任何方式修改，包括移除版权声明或对 OASIS 的引用，除非是为了制定 OASIS 技术委员会产生的任何文档或交付物（在此情况下必须遵循 OASIS IPR Policy 中规定的适用于版权的规则），或将其翻译成英语以外语言之所需。
上文授予的有限许可是永久性的，OASIS 或其继承者或受让人不会撤销。
本文档及其包含的信息按"原样"（"AS IS"）基础提供，OASIS 不作任何明示或默示的保证，包括但不限于以下任何保证：使用本文信息不会侵犯任何所有权，或对适销性或特定用途适用性的任何默示保证。
OASIS 要求，任何认为其专利权利要求必然会被本 OASIS 委员会规范（OASIS Committee Specification）或 OASIS 标准的实施所侵犯的 OASIS 方或其他方，通知 OASIS TC 管理员（OASIS TC Administrator），并表明其是否愿意以与制定本规范的 OASIS 技术委员会的 IPR 模式相一致的方式授予此类专利权利要求的许可。
如果任何方知晓有专利持有人声称拥有必然会被本规范的实施所侵犯的专利权利要求，而该专利持有人不愿以与制定本规范的 OASIS 技术委员会的 IPR 模式相一致的方式提供此类专利权利要求的许可，OASIS 邀请该方与 OASIS TC 管理员联系。OASIS 可在其网站上列入此类权利要求，但声明不承担任何这样做的义务。
对于可能被声称与本文所述技术的实施或使用相关的任何知识产权或其他权利的有效性或范围，以及任何此类权利下的许可是否可能获得，OASIS 不采取任何立场；OASIS 也不表示其已作出任何努力来识别任何此类权利。有关 OASIS 针对 OASIS 技术委员会产生的任何文档或交付物中权利的程序的信息，可在 OASIS 网站上获得。可供发布的权利权利要求副本、将提供的许可的任何保证、或为本 OASIS 委员会规范或 OASIS 标准的实施者或使用者获取此类专有权利的一般许可或使用许可所作尝试的结果，均可从 OASIS TC 管理员处获取。OASIS 不表示任何信息或知识产权列表在任何时候都将是完整的，也不表示此类列表中的任何权利要求实际上是必要权利要求（Essential Claims）。
"OASIS"名称是 OASIS（本规范的所有者和开发者）的商标，应仅用于指代该组织及其官方产出。OASIS 欢迎对本规范的引用、实施和使用，同时保留对误导性使用执行其商标权的权利。请参阅 https://www.oasis-open.org/policies-guidelines/trademark 了解上述指引。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 3 页，共 92 页

===== [原文第 4 页] =====

目录（Table of Contents）
1 引言（Introduction） ........................................................................................................................................... 7
1.0 IPR 政策（IPR Policy） ........................................................................................................................................... 7
1.1 术语（Terminology） ........................................................................................................................................ 7
1.2 规范性引用文献（Normative References） ........................................................................................................................ 7
1.3 非规范性引用文献（Non-Normative References） ................................................................................................................ 8
1.4 排版约定（Typographical Conventions） ................................................................................................................ 8
2 背景、动机与原则（Background, Motivation, Principles，非规范性） .......................................................................... 10
2.1 动机（Motivation）.......................................................................................................................................... 10
2.2 目标（Objective）........................................................................................................................................... 10
2.3 主要原则（Main Principles） ......................................................................................................................... 11
2.4 良好语言设计的准则（Criteria of Good Language Design） ................................................................................................... 11
3 词汇表（Vocabulary） .......................................................................................................................................... 13
3.1 词汇表的范围（Scope of the vocabulary，非规范性） ......................................................................................... 13
3.2 一般概念（General Concepts，非规范性） .................................................................................................. 13
3.3 命名空间（Namespaces） ..................................................................................................................................... 13
3.4 节点元素（Node Elements） ................................................................................................................................. 14
3.5 RuleML 节点元素（RuleML Node Elements） .................................................................................................................... 15
3.6 边元素（Edge elements） .................................................................................................................................. 15
3.7 LegalRuleML 元素上的非限定属性（Attributes on LegalRuleML elements, unqualified） ............................................................................ 17
3.8 不可跳过的边（Non-skippable Edges） ........................................................................................................................ 17
3.9 LegalRuleML 元模型（LegalRuleML Metamodel） .................................................................................................................. 18
4 LegalRuleML 功能需求（LegalRuleML Functional Requirements，非规范性）................................................................... 19
4.1 功能（Functionalities） ................................................................................................................................... 19
4.2 法律规范建模（Modeling Legal Norms） ...................................................................................................................... 19
4.2.1 可反驳性（Defeasibility） ............................................................................................................................... 20
4.2.2 构成性规范与规定性规范（Constitutive and Prescriptive Norms） ......................................................................................... 23
4.2.3 道义（Deontic） ...................................................................................................................................... 24
4.2.3.1 模态算子与道义算子（Modal and Deontic Operators） ............................................................................................................ 25
4.2.3.2 违反、次序、惩罚与补救（Violation, Suborder, Penalty and Reparation） ..................................................................................... 27
4.2.4 备选（Alternatives） ................................................................................................................................ 29
4.3 LegalRuleML 规范的元数据（Metadata of the LegalRuleML Specifications） ................................................................................... 32
4.3.1 来源与同构（Sources and Isomorphism） ......................................................................................................... 32
4.3.2 行动者、形象与角色（Agent, Figure, Role） ................................................................................................................... 35
4.3.3 管辖权（Jurisdiction） ................................................................................................................................. 36
4.3.4 权威（Authority） .................................................................................................................................... 37
4.3.5 时间与事件（Time and Events） ............................................................................................................................... 37
4.4 关联与情境（Associations and Context） ................................................................................................................. 39
4.4.1 关联（Associations） .............................................................................................................................. 39
4.4.2 情境（Context） ...................................................................................................................................... 41
5 LegalRuleML XML 设计原则（LegalRuleML XML Design Principles，非规范性） ...................................................................... 43
5.1 设计原则（Design Principles） .............................................................................................................................. 43
5.2 XML 元素对比属性（XML Elements vs. Attributes）............................................................................................................. 43
5.3 LegalRuleML 语法要求（LegalRuleML Syntactic Requirements） ............................................................................................. 43
5.4 语法目标（Syntactic Objectives） ................................................................................................................. 43
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 4 页，共 92 页

===== [原文第 5 页] =====

5.5 节点元素与边元素的二分（Node and Edge Element Dichotomy） ................................................................................................ 44
5.5.1 节点元素（Node Elements） .......................................................................................................................... 44
5.5.1.1 节点元素的分类（Classification of Node Elements） ........................................................................................................ 45
5.5.2 边元素（Edge Elements） .......................................................................................................................... 46
5.5.2.1 边元素的分类（Classifications of Edge Elements） ....................................................................................................... 46
5.6 泛型节点元素（Generic Node elements） .................................................................................................................... 48
5.7 序列化（Serializations） .................................................................................................................................... 48
5.7.1 规范化序列化（Normalized Serialization） ............................................................................................................ 48
5.7.2 紧凑序列化（Compact Serialization） ............................................................................................................... 48
5.8 基本方言（Basic Dialect） ..................................................................................................................................... 49
5.9 通用设计模式（General Design Patterns） .................................................................................................................. 49
5.9.1 收集设计模式（Collection Design Pattern） .......................................................................................................... 49
5.9.2 递归元素模式（Recursive Element Pattern） ........................................................................................................ 49
5.9.3 标记接口模式（Marker Interface Pattern） ............................................................................................................ 50
5.10 专用设计模式（Specialized Design Patterns） ........................................................................................................... 50
5.10.1 有序子元素设计模式（Ordered-Children Design Pattern） ............................................................................................ 50
5.10.2 叶边（Leaf Edges） .............................................................................................................................. 50
5.10.3 分支边（Branch Edges） .................................................................................................................. 51
5.10.4 叶边/分支边（Leaf/Branch Edges） .................................................................................................................. 51
5.10.5 槽设计模式（Slot Design Pattern） ................................................................................................................. 51
5.11 CURIE、相对 IRI 与 xsd:ID 数据类型（CURIES, Relative IRIs and the xsd:ID Datatype） ............................................................................ 51
5.12 分布式语法（Distributed Syntax） ........................................................................................................................... 51
5.13 元模型精化（Metamodel Refinement） ................................................................................................................... 52
5.14 注释——评论与释义（Annotations - Comment and Paraphrase） ....................................................................................... 52
5.15 标识符——@xml:id 与 @iri（Identifiers - @xml:id and @iri） ................................................................................................. 52
5.16 LegalRuleML 文档内元素的顺序（Order of Elements within a LegalRuleML Document） ..................................................................... 52
5.17 Relax NG 模式设计（Relax NG Schema Design） .............................................................................................................. 53
5.17.1 模块（Modules） ................................................................................................................................... 53
5.17.2 套件与驱动程序（Suites and Drivers） ........................................................................................................... 53
5.17.2.1 核心套件（Core Suites） ...................................................................................................................................... 53
5.17.2.2 基本套件、紧凑套件与规范套件（Basic, Compact, and Normal Suites） ................................................................................................ 53
5.17.2.3 LegalRuleML 驱动程序（LegalRuleML Drivers） ............................................................................................................... 53
5.18 XSD 模式推导（XSD Schema Derivation） ................................................................................................................. 54
5.18.1 XSD 转换驱动程序（XSD-Conversion Drivers） ......................................................................................................... 54
5.18.2 使用 Trang 转换（Conversion using Trang） .......................................................................................................... 54
5.18.3 使用 XSLT 的后处理（Post-processing with XSLT） ..................................................................................................... 54
5.19 Relax NG 与 XSD 模式之间的差异（Differences between Relax NG and XSD Schemas） ....................................................................... 55
5.19.1 @xsi:type ................................................................................................................................. 55
5.19.2 @xsi:schemaLocation ..................................................................................................................... 55
5.19.3 @xsi:nil 与 @xsi:noNamespaceSchemaLocation ................................................................ 56
5.19.4 @xml:base .............................................................................................................................. 56
5.19.5 @xml:id.................................................................................................................................... 56
5.19.6 @key/@keyref ......................................................................................................................... 56
5.19.7 文档根元素（Document Root Element） ......................................................................................................... 57
5.19.8 叶/分支类型边（Leaf/Branch Type Edges） ......................................................................................................... 57
5.20 前缀映射 XSLT 转换（Prefix Mapping XSLT Transformation） ............................................................................................ 57
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 5 页，共 92 页

===== [原文第 6 页] =====

5.21 校验 XSLT 转换（Validating XSLT Transformations） ................................................................................................... 57
6 综合示例（Comprehensive Examples，非规范性） ....................................................................................... 59
6.1 澳大利亚《2009 年国家消费者信贷保护法》（"National Consumer Credit Protection Act 2009"，2009 年第 134 号法令）第 29 条
................................................................................................................................................................ 59
6.2 案件 18/96，博洛尼亚法院（Bologna Tribunal），伊莫拉分庭（Imola Section） .................................................................................. 61
6.3 美国法典第 504 条（US Code section 504） ........................................................................................................................ 66
7 一致性（Conformance） ...................................................................................................................................... 69
8 参考书目（Bibliography） ........................................................................................................................................ 70
附录 1 - 致谢（Appendix 1 - Acknowledgments） .................................................................................................................. 72
附录 A - RelaxNG 模式（Annex A - RelaxNG schema） ....................................................................................................................... 73
附录 B - XML 模式（Annex B - XML-schema） .............................................................................................................................. 74
附录 C - RDFS 与 XSLT（Annex C - RDFS and XSLT） ........................................................................................................................ 75
附录 D - 元模型图（Annex D – Metamodel Graph，非规范性） ........................................................................................ 76
附录 E - 示例（Annex E – Examples，非规范性） ............................................................................................................. 77
附录 F - 规范形式的示例片段（Annex F – Example Fragments in Normal Form，非规范性） ............................................................ 78
附录 G - 生成（Annex G – Generation，非规范性） ........................................................................................................... 89
附录 2 - 修订历史（Appendix 2 - Revision History） ..................................................................................................................... 90
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 6 页，共 92 页

===== [原文第 7 页] =====

1 引言（Introduction）
1.0 IPR 政策（IPR Policy）
本规范依据 OASIS 知识产权政策（OASIS IPR Policy）的"有限条款 RF 模式"（RF on Limited Terms Mode）提供，该模式是在技术委员会成立时选定的。
关于是否已披露任何可能对本规范的实施必不可少的专利、以及任何专利许可条款的要约的信息，请参阅 TC 网页（https://www.oasis-open.org/committees/legalruleml/ipr.php）的知识产权部分。
1.1 术语（Terminology）
本文档中的关键词"必须"（"MUST"）、"禁止"（"MUST NOT"）、"要求"（"REQUIRED"）、"应当"（"SHALL"）、"不应"（"SHALL NOT"）、"应该"（"SHOULD"）、"不应该"（"SHOULD NOT"）、"推荐"（"RECOMMENDED"）、"可以"（"MAY"）和"可选"（"OPTIONAL"）应按 [RFC2119] 中的描述进行解释。
1.2 规范性引用文献（Normative References）
[RFC2119] S. Bradner, Key words for use in RFCs to Indicate Requirement Levels, http://www.ietf.org/rfc/rfc2119.txt, IETF RFC 2119, March 1997.
[RDF] RDF 1.1 Primer, G. Schreiber, Y. Raimond, Editors, W3C Working Group Note, 17 March 2015, http://www.w3.org/TR/2015/NOTE-rdfa-primer-20150317/. Latest version available at http://www.w3.org/TR/rdfa-primer/
[RDFS] RDF Vocabulary Description Language 1.0: RDF Schema , D. Brickley, R. V. Guha, Editors, W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-rdf-schema-20040210/ . Latest version available at http://www.w3.org/TR/rdf-schema/
[RNG] [RNG] ISO/IEC 19757-2 Document Schema Definition Language (DSDL) -- Part 2: Regular-grammar-based validation -- RELAX NG, International Organization for Standardization and International Electrotechnical Commission, 2003
[XSD] XML Schema Part 0: Primer Second Edition, W3C Recommendation 28 October 2004 http://www.w3.org/TR/xmlschema-0/
[XML] Extensible Markup Language (XML) 1.0 (Fifth Edition) , T. Bray, J. Paoli, M. , E. Maler, F. Yergeau, Editors, W3C Recommendation, 26 November 2008, http://www.w3.org/TR/2008/REC-xml-20081126/ . Latest version available at http://www.w3.org/TR/xml
[XML namespace] http://www.w3.org/XML/1998/namespace
[RFC3987] Duerst, M. and M. Suignard, "Internationalized Resource Identifiers (IRIs)", RFC 3987, DOI 10.17487/RFC3987, January 2005, http://www.rfc-editor.org/info/rfc3987
[CURI] RDFa in XHTML: Syntax and Processing , B. Adida, M. Birbeck, S. McCarron, S. Pemberton, Editors, W3C Recommendation, 14 October 2008, http://www.w3.org/TR/2008/REC-rdfa-syntax-20081014 . Latest version available at http://www.w3.org/TR/rdfa-syntax . (6. CURIE Syntax Definition)
[FRBR] IFLA Study Group on the Functional Requirements for Bibliographic Records (Ed.) and Standing Committee of the IFLA Section on Cataloguing. 2013. Functional Requirements for Bibliographic Records. Final Report. Berlin, Boston: K. G. Saur. Retrieved 11 Mar. 2017, from http://www.degruyter.com/view/product/53101
[ConsumerRuleML] Consumer RuleML Specification 1.02. http://wiki.ruleml.org/index.php/Specification_of_Consumer_RuleML_1.02
[RuleML] RuleML Specification 1.02
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 7 页，共 92 页

===== [原文第 8 页] =====

http://wiki.ruleml.org/index.php/Specification_of_RuleML_1.02
1.3 非规范性引用文献（Non-Normative References）
[Reaction RuleML] Reaction RuleML Specification 1.02 http://wiki.ruleml.org/index.php/Specification_of_Reaction_RuleML_1.02
1.4 排版约定（Typographical Conventions）
预格式化字体（preformatted type，例如 Agent）用于 XML 组件（元素和属性）的名称以及 IRI。
本文档对 XML 中的限定名称使用如下命名空间：
- xmlns 对应 http://www.w3.org/XML/1998/namespace。
- xmlns:lrml 对应 http://docs.oasis-open.org/legalruleml/ns/v1.0/
- xmlns:lmrlmm 对应 http://docs.oasis-open.org/legalruleml/ns/mm/v1.0/
- xmlns:ruleml 对应 http://ruleml.org/spec
- xmlns:xsi 对应 http://www.w3.org/2001/XMLSchema-instance
- xmlns:xs 对应 http://www.w3.org/2001/XMLSchema
相应的前缀（例如 lrml、lmrlmm、ruleml、xsi、xs）用于缩写 IRI。
以下格式约定用于区分 LegalRuleML 术语在本文档中的出现：
1. 当某一术语的一次出现指涉一个元素或属性时，该术语以预格式化字体显示，不带空格并带 XML 标记（例如 <lrml:LegalSource> 和 @hasMemberType）。
2. 当它指涉一个概念时，以带空格（如适用）且无预格式化字体的形式出现（例如 Constitutive Statement、Deontic Specification）。
3. 当两种读法都可能时，它以不带空格、不带预格式化字体、不带 XML 标记的形式出现（例如 ConstitutiveStatement）。
大写用于区分某些术语和名称。大驼峰式（UpperCamelCase）用于：
a) 节点元素，例如 <lrml:ConstitutiveStatement>、<lrml:LegalSource>；
b) 其相关联的概念，例如 Constitutive Statement；以及
c) 其类型（作为元模型 IRI），例如 lrmlmm:ConstitutiveStatement。
类似地，小驼峰式（lowerCamelCase）用于：
d) 边元素和属性，例如 <lrml:hasStatement>、@memberType；
e) 及其相关联的角色（作为元模型 IRI），例如 lrmlmm:hasStatement、lrmlmm:memberType。
斜体用于尖括号中，以便在需要强调存在泛型 XML 元素时区分对 XML 语法的注记。
在采用表示语法的示例中，我们使用一种特定的标注：
- 变量以 $ 为前缀（例如 $income）；
- 常量以 % 为前缀（例如 %employer）。
在本文档中，我们使用与给定引用文献相关联的以下首字母缩略词。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 8 页，共 92 页
===== [原文第 9 页] =====

RDF：资源描述框架（Resource Description Framework），如 [RDF] 所定义。
RDFS：RDF 模式（RDF Schema），如 [RDFS] 所定义。
XML：可扩展标记语言（eXtensible Markup Language），如 [XML] 所定义。
FRBR：书目记录功能需求（Functional Requirements for Bibliographic Records），如 [FRBR] 所定义。
除标注为非规范性者外，所有文本均为规范性内容。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 9 页，共 92 页

===== [原文第 10 页] =====

2 背景、动机与原则（非规范性）
2.1 动机
法律文本（例如立法、法规、合同与判例法）是规范、指南与规则的来源。作为文本，很难在各方之间交换文本中所包含的特定信息内容，也很难从文本中搜索并抽取结构化的内容，或对其作进一步的自动化处理。因此，立法者、法律从业者和业务管理者无法比较、对照、整合和复用这些文本的内容，因为任何此类活动都是人工进行的。在当前网络化的环境下，随着创新的电子政务（eGovernment）与电子商务（eCommerce）应用日益普及，以机器可读的形式（通常为 XML）提供文本内容已变得至关重要。在提供此类形式后，立法文件中的一般规范与具体程序性规则、合同中的服务条件与业务规则、以及判例判决中关于论证与规范解释的信息，都将能够为这类应用所用。
对规范、指南与一般法律知识的多种多样侧面拥有恰当且富有表达力的、概念性的机器可读模型，是成功应用的开发与部署的关键因素。设立于 OASIS（www.oasis-open.org）之内的 LegalRuleML 技术委员会旨在为法律领域制定一种规则交换语言。借助这些表示工具，法律文本的内容可以被结构化为机器可读的格式，进而供给后续的交换、比较、评估与推理过程。人工智能（AI）与法律学界在过去二十年间已就使用逻辑及其他形式化技术对法律规范与指南进行建模达成了汇聚 [6]。现有方法由法律知识工程师（Legal Knowledge Engineer）对法律文本进行分析开始：由其界定分析范围、抽取规范与指南、在某个逻辑框架内应用模型与理论，最后用某种特定的形式体系来表示这些规范。在过去十年中，已有多种法律 XML 标准被提出用于表示法律文本 [30]，包括基于 XML 的规则语言（RuleML、SWRL、RIF、LKIF 等）[16, 18]。与此同时，语义网（Semantic Web）——尤其是法律本体研究与基于自然语言处理（Natural Language Processing，NLP）[15] 的语义规范抽取相结合——为法律概念的建模提供了强大动力 [8, 10, 11]。在此基础上，LegalRuleML 技术委员会的工作将聚焦于三项具体需求：
1 弥合以自然语言表达的法律文本与语义规范建模之间的鸿沟。这有必要为法律资源提供集成且自包含的表示，使其能以 XML 表示 [32] 的形式在 Web 上提供，从而推动语义网技术，诸如：NLP、信息检索与抽取（IR/IE）、图形化表示，以及 Web 本体与规则。
2 提供一种富有表达力的 XML 标准，用于对满足法律领域需求的规范性规则进行建模。这将使得在本体层之上使用法律推理层成为可能，并与 W3C 所设想的语义网技术栈保持一致。
3 应用关联开放数据（Linked Open Data）[9] 方法对法律中的原始数据（法令、合同、法院案卷、判决等）进行建模，并将其扩展到法律概念与规则及其功能与用法。若没有适用于法律概念的规则，法律概念就仅仅构成一个分类体系 [36]。
2.2 目标
LegalRuleML TC 的目标是以法律规范、指南、政策与推理特有的形式化特征来扩展 RuleML；也就是说，TC 定义一个标准（以 XML-schema 与 Relax NG 表达），能够用一种丰富、清晰且富有含义的标记语言来表示法律规范性规则的种种特殊性。
LegalRuleML 对以下内容建模：
- 规则的可反驳性（defeasibility）与可反驳逻辑（defeasible logic）；
- 道义算子（deontic operators，例如义务、许可、禁止、权利）；
- 否定的语义管理；
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 10 页，共 92 页

===== [原文第 11 页] =====

- 规则的时序管理与规则中的时序性；
- 规范的分类（即构成性规范与规定性规范）；
- 规范的管辖区域；
- 规则与自然语言规范性条款之间的同构；
- 规范各部分的识别（例如承担者、条件）；
- 规则的作者追踪。
某些事项不在本 TC 及 LegalRuleML 的范围之内，例如核心或领域法律本体的规范。
2.3 主要原则
LegalRuleML 的主要原则如下。
多重语义注记（Multiple Semantic Annotations）：一条法律规则可以拥有多重语义注记，这些注记表示不同的法律解释。每一此类注记作为一个单独的注记块出现，作为内部或外部元数据。各解释均配有参数，指明溯源（provenance）、适用的管辖区域、规则的逻辑解释等。
追踪 LegalRuleML 创建者（Tracking the LegalRuleML Creators）：作为溯源信息的一部分，一个 LegalRuleML 文档或其任何片段都可以与其创建者相关联。这对于确立知识库与注记的权威性与可信度很重要。文档的创建者可以是文本、知识库与注记的作者，以及文档的发布者。
链接规则与条款（Linking Rules and Provisions）：LegalRuleML 包含一种基于 IRI 的机制，允许规则与文本条款之间多对多（N:M）的关系：多条规则嵌入同一条款，多条条款共同构成同一条规则。该机制可在元数据块中管理，从而支持可扩展的管理，避免 IRI 定义中的冗余，并避免关联中的错误。
时序管理（Temporal Management）：LegalRuleML 的论域包含多种实体：条款、规则、规则的应用、对文本的引用以及对物理实体的引用。所有这些实体都随时间存在并变化；它们的历史以复杂的方式相互作用。LegalRuleML 以无歧义的方式表示这些时序问题。特别地，一条规则具有可随时间变化的参数，例如其强度状态（如严格 strict、可反驳 defeasible、击败者 defeater）、其效力状况（如已废止 repealed、已撤销 annulled、已中止 suspended）以及其管辖区域（如仅在欧盟、仅在美国）。此外，规则还具有诸如行动的内在构成、规则的断言时间、生效（efficacy）、施行（enforcement）等时序方面。
形式化本体参照（Formal Ontology Reference）：LegalRuleML 独立于任何法律本体与逻辑框架。但是，它包含一种基于 IRI 的机制，用于指向某个指定的外部本体或框架的可复用类。
LegalRuleML 基于 RuleML（LegalRuleML is based on RuleML）：LegalRuleML 尽可能复用并扩展 RuleML 的概念与语法，同时也增加了新颖的注记。RuleML 包括 Reaction RuleML。
映射（Mapping）：LegalRuleML 可映射到 RDF 三元组，以便复用于关联数据。
2.4 良好语言设计的准则
语法设计应遵循来自主题领域语义直觉——对实体、属性与关系进行标注，以及它们之间的某些类型约束，这些约束指导标签如何组合与使用。
良好语言设计的准则是：
- 最小性（Minimality），要求该语言只提供一小组所需的语言构词，即同一含义不能由不同的语言构词来表达。
- 引用透明性（Referential transparency），指同一语言构词无论在何种上下文中使用都始终表达相同的语义。
- 正交性（Orthogonality），指各语言构词彼此独立，从而允许对其进行系统化的组合。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 11 页，共 92 页

===== [原文第 12 页] =====

LegalRuleML 遵循基于模式的设计，其中设计模式是对组织一门语言的结构部分、文法与约束的常见智慧的提炼。其中一些列举于 [11] 以及 XML 模式网站1。（脚注 1：http://www.xmlpatterns.com/）在 LegalRuleML 内部，我们引入五种设计模式。
LegalRuleML 基于上述原则设计。特别地，其词汇表借鉴了法律领域的术语，从而便于熟悉该领域的用户使用。此外，LegalRuleML 元模型捕获此类术语在法律领域中被理解的共同含义。
在下文中，我们将说明各概念之间的联系及其在语言中的表示。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 12 页，共 92 页

===== [原文第 13 页] =====

3 词汇表
3.1 词汇表的范围（非规范性）
本章定义 LegalRuleML XML-schema 及相关模块内部文档的术语，以及关于 LegalRuleML 的叙述中所使用的一般概念。那些嵌入 XML-schema 之中的术语出现在"节点元素"（Node Elements）之下，而那些同样在叙述中使用的术语以 + 标示。正在被定义的术语出现在左侧，而在别处已被定义的术语以首字母大写出现。
这些定义在 Relax NG 与 XSD 模式以及 RDFS 元模型中重复出现。如有不一致，以"词汇表"章节中的定义为准。
词汇表本身是非规范性的，但它由模式中的规范性部分所决定。
3.2 一般概念（非规范性）
行动者（Actor）：一个代理者（Agent）或一个形象（Figure）。
道义规定（Deontic Specification）：关于哪些状态合法或非法的指示。道义规定包括义务（Obligation）、许可（Permission）、禁止（Prohibition）、次序列表（SuborderList）等，或是除次序列表之外（任意深度上）的道义规定的布尔组合。
内部标识符（Internal Identifier）：LegalRuleML 文档中某个节点的局部唯一标识符。
同构（Isomorphism）：一组法律规则与一组法律来源之间的关系，使得法律规则的出处与法律来源相绑定。
法律规范（Legal Norm）：来自某一法律权威（Legal Authority）、指向受话人（即承担者 Bearer 或辅助方 Auxiliary Party）的具有约束力的指令。
法律规则（Legal Rule）：法律规范的形式化表示。
LegalRuleML 规范（LegalRuleML Specification）：XML 模式、Relax NG 模式、元模型、词汇表、许可证，或本 OASIS TC 批准产出的任何其他技术规范性规范。
LegalRuleML 模式（LegalRuleML Schema）：以下之一
- 基本方言 XSD 模式（Basic Dialect XSD schema）：xsd-schema/basic/lrml-basic.xsd）。
- 紧凑 LegalRuleML XSD 模式（Compact LegalRuleML XSD schema）：xsd-schema/compact/lrml-compact.xsd）或
- 紧凑 LegalRuleML RelaxNG 模式（Compact LegalRuleML RelaxNG schema）：relaxng/lrml-compact.rnc
- 规范化 LegalRuleML XSD 模式（Normalized LegalRuleML XSD）：xsd-schema/normal/lrml-normal.xsd
- 规范化 LegalRuleML RelaxNG 模式（Normalized LegalRuleML RelaxNG schema）：relaxng/lrml-normal.rnc
法律陈述（Legal Statement）：一条法律规则或其一部分的 LegalRuleML 表达。
法律状态（Legal Status）：在某一时间可适用于某一法律规范的身份地位，例如"可适用"（is applicable）、"有效力"（is in force）、"有实效"（has efficacy）、"有效"（is valid）。状态发展（Status Development）：一类改变法律规范之法律状态的事件（例如开始、结束），例如使某一法律规范生效。
LegalRuleML 版 Consumer RuleML 1.02 档案（LegalRuleML Profile of Consumer RuleML 1.02）：指为 LegalRuleML 规范之目的而基于 Consumer RuleML 1.02 制作的衍生作品。
3.3 命名空间
LegalRuleML 命名空间为 http://docs.oasis-open.org/legalruleml/ns/v1.0/。
LegalRuleML 元模型命名空间为 http://docs.oasis-open.org/legalruleml/ns/mm/v1.0/。
LegalRuleML 文档中使用的其他命名空间有：
- RuleML 命名空间 http://ruleml.org/spec
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 13 页，共 92 页

===== [原文第 14 页] =====

- XML 命名空间 http://www.w3.org/XML/1998/namespace
- XML 模式命名空间 http://www.w3.org/2001/XMLSchema-instance 与 http://www.w3.org/2001/XMLSchema
3.4 节点元素
Agent(s)+：实施行动或具有实施行动之能力的实体。
Alternatives +：一个互斥的收集，其中每一成员都是一个或多个法律规范的 LegalRuleML 呈现。
Association(s)：对某些关系的外延的部分描述，其中每个非目标实体与每个目标实体配对。
Authority(ies) +：有权创设、认可或执行法律规范的个人或组织。
AuxiliaryParty +：道义规定中与该道义规定相关联的角色。
Bearer +：道义规定中该道义规定主要指向的角色。
Comment：不具有语义效果的评论。
Compliance +：某义务已被履行或某禁止未被违反的指示。
ConstitutiveStatement +：定义概念而不规定行为的法律陈述。
Context +：在某一范围内将各关联应用于其目标实体。
DefeasibleStrength +：这样的一种指示：在没有相反信息且某一法律规则的前件成立时，该法律规则的结论成立。
Defeater +：这样的一种指示：在没有相反信息且某一法律规则的前件成立时，该法律规则结论的相反面不成立。
FactualStatement +：事实的表达。
Figure(s) +：某一职能由某一行动者实例化。
Jurisdiction(s) +：某一权威机构对其行使法律权力的地理区域或事项领域。
LegalRuleML：使用 LegalRuleML 规范对一个或多个 LegalSources 的形式化表示。
LegalSource(s) +：以任何格式表述、并经某一权威机构认可的一个或多个法律规范的来源。
Obligation +：针对某一状态、行为或行为过程的道义规定，某一承担者受其法律约束，若该状态未实现或该行为未履行，则导致一次违反（Violation）。
Override +：某一法律规则优先于另一法律规则的指示。该法律规则的有序对是可反驳优先关系中的一个实例。
OverrideStatement +：关于某一优先关系的法律陈述。
Paraphrase +：某一法律规则或其片段的自然语言呈现，是其法律来源之外的另一种呈现。
PenaltyStatement +：关于制裁（例如惩罚或纠正）的法律陈述。
Permission（另见 Right）+：针对某一状态、行为或行为过程的道义规定，其中承担者没有与之相反的义务或禁止。弱许可（weak Permission）是不存在与之相反的义务或禁止；强许可（strong Permission）是对与之相反的义务或禁止的例外或减损。
Prefix +：LegalRuleML 文档中的前缀声明。
PrescriptiveStatement +：规定行为的法律陈述，例如对状态、行动或行为过程给出许可、义务或禁止。
Prohibition +：针对某一状态、行为或行为过程的道义规定，某一承担者受其法律约束，若该状态被实现或该行为被履行，则导致一次违反。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 14 页，共 92 页

===== [原文第 15 页] =====

Reference(s) +：由一个内部 ID 与一个经充实的非 IRI 标识符组成的对，其中该非 IRI 与某些附加信息配对，这些信息足以将该非 IRI 消歧到唯一的 LegalSource。
Reparation +：某一惩罚陈述与某一规定性陈述相关联的指示。它表明：当该规定性陈述蕴涵某一道义规定、且该道义规定被违反时，可适用某一制裁。
ReparationStatement：关于某一补救的法律陈述。
Right（另见 Permission）+：给予某一方（承担者）一项许可的道义规定，并蕴涵对其他方（辅助方）存在义务或禁止，使得承担者可以（最终）行使该权利。
Role(s) +：某一行动者相对于某一 LegalRuleML 表达所起的功能或所扮演的部分。
Source(s)+：以任何格式表述的信息来源。
Statements +：其中每一成员均为一个法律陈述或一个事实陈述的收集。
Strength：某一法律规则抵抗或不抵抗反驳的性质。
StrictStrength +：这样的一种指示：当某一法律规则的前件无可争议时，该法律规则的结论亦无可争议。
SuborderList：由一个道义规定序列（不含任意深度上的次序列表）构成的道义规定。当一个次序列表成立时，若次序列表中位于某一道义规定之前的所有道义规定均已被违反，则该道义规定成立。
TemporalCharacteristic(s) +：一个时间与一个限定的配对，该限定由一个法律状态与一个状态发展构成，使得该限定在该时间成立。
Time(s) +：其中每一成员均为一个时间的收集。
Violation +：某一义务或禁止已被违反的指示。
3.5 RuleML 节点元素
ruleml:Rule：
a) 编码一个构成性陈述的 RuleML 规则。
b) 编码一个规定性陈述的 RuleML 规则。
ruleml:Time +：一个中立的时序实体。
对于带复数形式的节点，即 <Node>(s)，节点 <Nodes> 被定义为其中每一成员均为一个 <Node> 的收集。复数形式不是一般概念。
3.6 边元素
applies<Node>：由情境或关联所应用的一个 <Node>（例如 appliesAuthority——由情境或关联所应用的一个权威机构）。
appliesAlternatives：由情境所应用的备选的收集。
appliesAssociations：由情境所应用的关联的收集。
appliesAssociation：由情境所应用的一个关联。
appliesAuthority：由情境或关联所应用的一个权威机构。
appliesJurisdiction：由情境或关联所应用的一个管辖区。
appliesStrength：由情境或关联所应用的一个强度。
appliesTemporalCharacteristics：由情境或关联所应用的时间特性的收集。
appliesTemporalCharacteristic：由情境或关联所应用的一个时间特性。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 15 页，共 92 页

===== [原文第 16 页] =====

appliesModality：在某一情境或关联中适用于某一道义规定的道义模式。
appliesPenalty：在某一补救中与某一 LegalRule 相链接的惩罚陈述。
appliesSource：由情境或关联所应用的一个 LegalSource 或 Reference。
atTime：某一时间特性的限定的时间。
filledBy：填充该角色的某一行动者。
forExpression：该角色对其负责的 LegalRuleML 表达（例如，该表达由该角色创建或认可）。
forStatus：某一时间特性中限定的法律状态。
fromLegalSources：备选所派生自的各 LegalSource。
has<Node>：收集中的某一个 <Node>（例如 hasAgent——收集中的一个代理者）。
hasAlternative：收集中的一个备选。
hasAgent：收集中的一个代理者。
hasAssociation：收集中的一个关联。
hasAuthority：收集中的一个权威机构。
hasFigure：收集中的一个形象。
hasJurisdiction：收集中的一个管辖区。
hasLegalSource：收集中的一个 LegalSource。
hasReference：收集中的一个 Reference。
hasRole：收集中的一个角色。
hasStatement：收集中的一个法律陈述。
hasTemporalCharacteristic：收集中的一个时间特性。
hasTime：收集中的一个时间。
has<Node>s：一个 <node> 的收集（例如 hasAgents——代理者的收集）。
hasAgents：代理者的收集。
hasAlternatives：备选的收集。
hasAssociations：关联的收集。
hasAuthorities：权威机构的收集。
hasFigures：形象的收集。
hasJurisdictions：管辖区的收集。
hasLegalSources：LegalSource 的收集。
hasReferences：Reference 的收集。
hasRoles：角色的收集。
hasStatements：法律陈述的收集。
hasTemporalCharacteristics：时间特性的收集。
hasTimes：时间的收集。
hasActor：负有履行某一形象之职能的责任的行动者。
hasContext：LegalRuleML 文档中描述的情境。
hasComment：对父节点元素的评论。
hasFunction：某一形象的职能。
hasParaphrase：父节点元素（例如某一法律规则）的释义。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 16 页，共 92 页

===== [原文第 17 页] =====

hasPrefix：LegalRuleML 文档中声明的前缀。
hasQualification：各陈述的限定（例如某一优先关系）。
hasStatusDevelopment：某一时间特性中限定的状态发展。
hasStrength：法律规则的强度。
hasTemplate：某一法律陈述的模板。
inScope：情境所应用到的陈述或陈述（收集）。
hasMemberType：收集中成员的类型或类。
toPrescriptiveStatement：在某一补救中与某一惩罚陈述相链接的规定性陈述。
toTarget：关联所应用属性的目标。
hasType：父节点元素的类型或类。
3.7 LegalRuleML 元素上的非限定属性
@hasCreationDate：情境或 LegalRuleML 文档的创建日期。
@iri：提供关于父节点元素详细信息的 IRI。
@key：节点元素标签。
@keyref：节点元素引用。
@memberType：收集中成员的类型或类。
@over：优先级较高的法律规则。
@pre：前缀声明中的前缀，遵循 CURIE 约定。
@refersTo：Reference 的内部 ID。
@refID：Reference 的外部 ID。
@refIDSystemName：Reference（或 Reference 收集所含各 Reference）的 ID 系统的名称。
@refIDSystemSource：Reference（或 Reference 收集所含各 Reference）的 ID 系统的 IRI 来源。
@refType：Reference（或 Reference 收集所含各 reference）的概念类型。
@sameAs：表示与父节点元素相同事物的 IRI。
@strength：法律规则的（可反驳）强度。
@type：父节点元素的类型或类。
@under：优先级较低的法律规则。
3.8 不可跳过的边
在 LegalRuleML 规范化序列化中，节点元素的子元素只能是边元素。一个边元素可以为空（称为叶元素，leaf element），也可以包含一个节点元素。这些要求合起来形成一种"条纹式"（striped）语法。
在 LegalRuleML 紧凑序列化中，LegalRuleML 命名空间中唯一允许的边元素是叶边元素。要从某一 LegalRuleML 文档的规范化序列化得到紧凑序列化，首先删除任何带有子元素的 LegalRuleML 边元素的标签。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 17 页，共 92 页
===== [原文第 18 页] =====

此外，在 LegalRuleML 紧凑序列化中，RuleML 命名空间中的元素也必须（MUST）被"紧凑化"。为此，删除 RuleML 命名空间中下列可跳过边元素的标签：
ruleml:arg
ruleml:op
ruleml:torso
ruleml:left
ruleml:right
ruleml:formula
ruleml:declare
ruleml:weak
ruleml:strong
3.9 LegalRuleML 元模型
LegalRuleML 元模型捕获法律领域术语在法律领域中被理解的共同含义，将各概念之间的联系及其在语言中的表示形式化，并提供一种基于 RDF 的抽象语法。RDFS（见附录 C）用于定义 LegalRuleML 元模型，RDFS 模式的图伴随下文关于领域概念的讨论。http://wiki.ruleml.org/index.php/Metamodel
LegalRuleML 元模型使用占位符 IRI 来代表 RuleML 元模型 [RuleMLMetamodel] 的各组件，后者在本文档发布之时仍在开发中。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 18 页，共 92 页

===== [原文第 19 页] =====

4 LegalRuleML 功能需求（非规范性）
4.1 功能
具体而言，LegalRuleML 促成以下功能。
- R1）支持对不同类型规则建模。有构成性规则（constitutive rules），它们定义凭借这些定义性规则本身而被如此认可的概念或制度性行动（例如"转移财产所有权"的法律定义）；还有规定性规则（prescriptive rules），它们通过使行动或行动结果成为义务的、许可的或禁止的来对其进行规制。
- R2）表示规范性效果。适用规则会产生许多规范性效果，例如义务、许可、禁止以及更为复杂精细的效果。还需要规则来规制检测违法行为的方法，并确定由规范违反触发的规范性效果，例如旨在修复或补偿违反行为的补救性义务。这些构造可能产生非常复杂的规则依赖，因为对单条规则的违反可以激活其他（补救性）规则，而这些规则在被违反时又指向其他规则，如此等等。
- R3）实现可反驳性（defeasibility）[17, 33, 37]。在法律中，当规则的前件被案件事实（或经由其他规则）满足时，规则的结论据推测成立、但并非必然成立。法律规则的可反驳性由识别例外与冲突的手段以及解决冲突的机制构成。
- R4）实现同构（isomorphism）[7]。为便于验证与维护，形式模型中的规则收集与原始法律来源（例如立法的各条节）中表达这些规则的（受控）自然语言文本单元之间应当存在一一对应。
- R5）表示备选。法律文件往往被有意留有歧义，以涵盖其意在规制的领域的开放性侧面。与此同时，法律文件是要由最终用户来解释的。这意味着存在这样的情况：对同一文本来源可能有多种（且互不兼容的）解释。LegalRuleML 提供指定此类解释、并基于相关情境在其中选择其一的机制。
- R6）管理规则的具体化（reification）[17]。规则是带有属性的对象，例如管辖区、权威机构、时序属性 [26, 32]。这些元素是进行有效法律推理所必需的。
4.2 法律规范建模
按照法律理论学者的观点 [36]，规范可以由形如
if A_1, ... , A_n then C
的规则表示，其中 A_1,...,A_n 是规范的前置条件（pre-condition），C 是规范的效果（effect），而 if ... then ... 是一个规范性条件句（normative conditional），此类条件句一般是可反驳的，并不对应于命题逻辑的 if-then 实质蕴涵。规范旨在提供一般原则，但与此同时它们也可以表达对原则的例外。法律理论 [18, 37] 中的一个共识是："规范性条件句"通常有不同的类型，但一般而言规范性条件句是可反驳的。可反驳性是这样的性质：一旦提供了更多相反的证据，结论原则上仍可被修正。可反驳推理与命题逻辑的单调推理形成对照，后者不可能进行修正。此外，可反驳推理允许在矛盾面前进行推理——在命题逻辑中这会导致 ex false quodlibet（从假推出任意命题）。（译注：即"爆炸原理"。）可反驳推理的一个应用是能够以简单而自然的方式对例外建模。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 19 页，共 92 页

===== [原文第 20 页] =====

4.2.1 可反驳性
可反驳规则的第一种用途是捕获相互冲突的规则/规范，同时不使所得的规则集不一致。给定 -expression 表示 expression 的否定，以下两条规则的结论互为否定
body_1 => head
body_2 => -head
如果没有可反驳规则，结论互为否定的规则在 body 1 与 body 2 同时成立时会产生矛盾，即 head 与 -head，进而导致 ex falso quodlibet。而可反驳推理是怀疑性的（sceptical）；也就是说，在出现如上冲突时，它克制地不采纳两个结论中的任何一个，除非存在解决冲突的机制（见下文关于优先关系的讨论）。我们可以将此用于对例外建模。例外限制基本规范/规则的适用性，例如：
body => head
body, exception_condition => -head
在此情形下，第二条规则比第一条更特定（specific），因而构成对第一条的例外，即规则带有编码该例外的额外条件、从而阻断第一条规则结论的情形。在可反驳推理中，例外常常可以简单地编码为
body => head
exception_condition => -head
在将规则视为由前置条件与效果构成的规范性条件句的定义下，我们可以把规则看作规则的（诸）前置条件（body 或前件）与规则的（法律）效果（head 或结论）这两个集合之间的二元关系。形式上，规则可由以下签名定义：
body x head
进而我们可以考察这一关系的性质。给定两个集合，下列七种可能的关系描述规则 body 与 head 之间连接的"强度"：
body always head
body sometimes head
body not complement head
body no relationship head
body always complement head
body sometimes complement head
body not head
在可反驳逻辑中，我们可以用下列规则的形式化（规则类型）来表示这些关系：
body -> head
body => head
body ~> head
body -> -head
body => -head
body ~> -head
第七种情形是 body 与 head 之间没有规则。下表概述了这些关系、用于它们的记法以及关系的强度。（脚注 2：此处给出的语法基于可反驳逻辑（Defeasible Logic），见 [3, 30]。）
| 关系 | 记法 | 规则类型 |
|---|---|---|
| body always head | body -> head | 严格规则（Strict rule） |
| body sometimes head | body => head | 可反驳规则（Defeasible rule） |
| body not complement head | body ~> head | 击败者（Defeater） |
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 20 页，共 92 页

===== [原文第 21 页] =====

body no relationship head
| 关系 | 记法 | 规则类型 |
|---|---|---|
| body always complement head | body -> -head | 严格规则（Strict rule） |
| body sometimes complement head | body => -head | 可反驳规则（Defeasible rule） |
| body not head | body ~> -head | 击败者（Defeater） |
不同类型规则的含义如下：
对于严格规则 body -> head，其解释是：每当 body 成立时 head 都成立。
对于可反驳规则 body => head，其读法是：当 body 成立时，"典型地"head 成立。换一种说法，除非有理由断言 head 不成立，否则当 body 成立时 head 成立。这捕获了规则/规范可能有例外、并且可能存在得出相反结论之规定的可能性。
对于击败者 body ~> head，直觉如下：击败者是不能确立 head 成立的规则。它们可以被用来指明相反的结论不成立。在论辩（argumentation）中区分了两类击败者：一类用于一个论证攻击另一论证（或规则）的前置条件时；另一类用于一个论证的前提（规则的前置条件或 body）与该论证的结论（规则的效果或 head）之间没有关系时。
可能出现相互冲突的规则，即带有相反或矛盾 head 的规则，例如
body1 => head
body2 => -head
可反驳推理系统包含解决此类冲突的机制。已有多种解决冲突的方法被提出：特定性（specificity）、显著性（salience）与偏好关系（preference relation）。按照特定性，当两条规则冲突时，最特定的规则胜过不那么特定的规则；若一条规则的 body 包含（subsume）另一规则的 body，则它更特定。按照显著性，每条规则都带有一个显著性或权重；当两条规则冲突时，显著性或权重最大的那条胜过另一条。最后，偏好关系（也称优先关系，superiority relation）在规则之上定义一个二元关系，关系的一个元素陈述两条规则之间的相对强度。于是，当两条规则冲突时，若偏好关系有定义并对这两条规则排了序，则两者中较强的一条胜过另一条。
不同研究者对这些方法持不同观点。特定性对应著名的法律原则 lex specialis（特别法优于一般法）。Prakken 与 Sartor [34] 论证说，特定性并非总适用于法律推理，且有其他公认的法律原则（如 lex superior 上位法优于下位法、lex posterior 后法优于前法）可以代之适用。Prakken 与 Sartor [34] 引用了 lex specialis 原则可能不被用于解决冲突的案例，例如，来自地方议会法规的一条更特定的条文可能并不凌驾于一条不那么特定的宪法规范之上。Prakken 与 Sartor [34] 提出用动态偏好关系来处理冲突规则。说该偏好关系是动态的，是指可以就该关系的哪些实例成立、以及在何种情形下成立进行论辩。Antoniou [2] 提出让优先关系的实例出现在规则的 head 中，即：
body => superiority
其中 superiority 是形如
r1 > r2
的陈述，其中 r1 与 r2 是规则标识符。
Gordon 等人 [19] 提出 Carneades 作为适合法律推理的基于规则的论辩系统，其中他们使用附于论证（规则）上的权重来解决冲突并定义证明标准（proof standards）。Governatori [21] 展示了如何用这些权重生成等价的偏好关系，从而捕获所提出的证明标准。此外，Governatori [21] 还表明存在无法通过对规则赋予权重来捕获偏好关系的情形。
为处理可反驳性，LegalRuleML 必须捕获优先关系与规则的强度。对于优先关系，LegalRuleML 提供 <lrml:Override> 元素，它定义 cs2 凌驾于 cs1 之上的优先关系，其中 cs2 与 cs1 是法律陈述（见词汇表定义）的标识符。这些元素在规范形式中包含于 <lrml:hasTemplate> 元素内
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 21 页，共 92 页

===== [原文第 22 页] =====

（所有规范形式的示例收录于附录 F），在紧凑形式中包含于 <lrml:OverrideStatement> 元素内。示例 1（紧凑形式）（脚注 3：examples/compactified/ex8-defeasible-compact.lrml）：
```
<lrml:OverrideStatement>
<lrml:Override over="#cs2" under="#cs1"/>
</lrml:OverrideStatement>
```
对于规则强度的表示，LegalRuleML 提供两种选项。第一种是将其包含在 <lrml:Context> 块中，<lrml:Context> 指定规则被应用的情境。示例 2（紧凑形式）（脚注 4：examples/compactified/ex8-defeasible-compact.lrml）：
```
<lrml:Prefix pre="defvo" refID="http://example.org/defeasible/vocab#"/>
<lrml:Context key="ruleInfo2">
<lrml:appliesStrength iri="defvo:defeasibleType2"/>
<lrml:inScopekey ref="#cs1"/>
</lrml:Context>
```
表达规则限定的第二种（且可选的）方式是直接在规则内部用 <lrml:hasStrength> 块。区别在于 <lrml:Context> 将规则的强度局部化，而 <lrml:hasStrength> 块实际上将该强度与规则在所有情境中关联。示例 3（紧凑形式）（脚注 5：examples/compactified/ex8-defeasible-compact.lrml）：
```
<ruleml:Rule key=":ruletemplate3" keyref=":ruletemplate2">
<lrml:hasStrength>
<lrml:Defeater key="str4"/>
</lrml:hasStrength>
</ruleml:Rule>
```
图 1. 可反驳概念的部分元模型。LegalRuleML 类以蓝色填充显示，
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 22 页，共 92 页

===== [原文第 23 页] =====

LegalRuleML 属性以粉色填充显示，RuleML 类以橙色填充显示。
[图：可反驳概念的部分元模型，图见原文档]
4.2.2 构成性规范与规定性规范
如前所述，法律规则可被视为其前件（编码规范前置条件的公式集合，在 LegalRuleML 中由一个公式表示，其中多个前置条件由某个逻辑连接词连接）与其结论（规范的效果，由一个公式表示）之间的二元关系。这一关系可以有不同的类型。在上一节中我们考察了其中一个侧面：前件与结论之间连接的强度。类似地，我们可以考察第二个侧面，即规范的前置条件导出何种类型的效果。在法律理论中，规范大多被划分为两大类：构成性规范（constitutive norms）与规定性规范（prescriptive norms），它们随后分别表示为构成性规则（也称 counts-as 规则，即"算作"规则）与规定性规则。（脚注 6：Gordon 等人 [18] 辨识出更多类型的规范/规则。然而，其中大多数可以归约为这里描述的两种类型，因为其区分不在于规则的结构，而取决于规则内容（特定效果）的含义，同时保持相同的逻辑格式。）
构成性规范的功能是定义并创建所谓制度性事实（institutional facts）[39]，制度性事实即某一特定概念在某一特定制度中被理解的方式。因此，构成性规则为某一管辖区内使用的术语与概念提供定义。另一方面，规定性规则规定法律系统的义务、禁止、许可等，以及这些义务、禁止、许可等成立所需的条件。LegalRuleML 使用道义算子来捕获此类概念（见 4.2.3 节）。道义算子旨在限定（qualify）公式。一个道义算子以一个公式为参数并返回一个公式。例如，给定（原子）公式 PayInvoice(guido)（意为"Guido 支付发票"）与道义算子 [OBL]（表示义务，Obligation），将该道义算子应用于该公式即生成新公式 [OBL]PayInvoice(guido)，意为"Guido 支付发票是义务性的"。
以下是规定性规则的 LegalRuleML 格式。注意，在 LegalRuleML 中，法律规则由更宽的"陈述"类来捕获。示例 4（紧凑形式）（脚注 7：examples/compactified/ex8-defeasible-compact.lrml）：
```
<lrml:Statements>
<lrml:PrescriptiveStatement key="ps1">
<ruleml:Rule key="ex:key1">
<lrml:hasStrength>
<lrml:StrictStrength key="str3"
iri="http://www.w3.org/2001/XMLSchema#strict1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
set of deontic formulas and formulas
</ruleml:if>
<ruleml:then>
<lrml:SuborderList>
list of deontic formulas
</lrml:SuborderList>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>
</lrml:Statements>
```
（译注：示例中以普通文字呈现的"set of deontic formulas and formulas"与"list of deontic formulas"为示例的占位说明文字，意为"道义公式与公式的集合"与"道义公式的列表"。）
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 23 页，共 92 页

===== [原文第 24 页] =====

构成性规则与规定性规则的差异在于 head 的内容：规定性规则的 head 是道义算子的列表，即 [D1]formula1,...,[Dn]formulan，它被称为次序列表（suborder list，见下文 4.2.3.2 节），在 LegalRuleML 中由 <lrml:SuborderList> 块表示。规定性规则与构成性规则都可以有道义公式作为其前置条件（body）。构成性规则的结论（head）不能是道义公式。示例 5（紧凑形式）（脚注 8：examples/compactified/ex8-defeasible-compact.lrml）：
```
<lrml:Statements>
<lrml:ConstitutiveStatement key="ps1">
<ruleml:Rule key="ruleml:key1">
<lrml:hasStrength>
<lrml:DefeasibleStrength key="str1"
iri="http://www.w3.org/2001/XMLSchema#defeasible1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
set of deontic formulas and formulas
</ruleml:if>
<ruleml:then>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
set of deontic formulas and formulas
</ruleml:then>
</ruleml:Rule>
</lrml:ConstitutiveStatement>
</lrml:Statements>
```
图 2. 陈述子类的部分元模型。
[图：陈述子类的部分元模型，图见原文档]
陈述子类的部分元模型示于图 2。
4.2.3 道义
规范的功能之一是规制其主体的行为：对主体能做或不能做什么施加约束，判定哪些情境被视为合法、哪些被视为非法。规范所施加的约束与其他类型的约束之间有一个重要差别。典型地，一个约束意味着该约束所描述的情形不可能发生。例如，
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 24 页，共 92 页

===== [原文第 25 页] =====

约束 A 意味着若 -A（A 的否定，即 A 的相反面）出现，则我们得到一个矛盾，换言之，我们面临一个不可能的情境。而规范则可以被违反。也就是说，给定一个施加约束 A 的规范，而我们所处的情境为 -A，此时我们得到的不是矛盾，而是一次违反（Violation，另见词汇表），换言之，我们得到一个被归类为"非法"的情境。从逻辑的观点看，我们不能仅用 A 来表示规范所施加的约束，因为 A 与 -A 的合取是矛盾。因此我们需要一种机制来标识规范所施加的约束。这一机制由模态（道义）算子提供。
4.2.3.1 模态算子与道义算子
模态逻辑是经典逻辑加上模态算子的扩展。模态算子作用于一个命题以生成新的命题。模态算子的含义在于"限定"（qualify）该算子所适用命题的真。基本的模态算子是必然性与可能性算子。于是，给定一个表达例如"雪是白的"的命题 p 与必然性模态算子 [NEC]，[NEC]p 是表达"必然地雪是白的"的命题。典型地，必然性与可能性算子互为对偶，即：
[NEC]p equiv -[POS]-p
[POS]p equiv -[NEC]-p
模态算子获得了不同的解释：例如，必然性可以被理解为逻辑必然性、物理必然性、认识论必然性（知识）、信念必然性（belief）、时序必然性（例如在将来的所有时刻）、道义必然性（义务性的）等等。
在规范性推理与规范表示的语境中，焦点在道义必然性与道义可能性这两个概念上。二者分别对应义务（Obligation，另见词汇表）与许可（Permission，另见词汇表）这两个概念。此外，我们还考虑禁止（Prohibition，另见词汇表）的概念，它对应道义不可能性算子。某事物"道义上必然"意味着它在所有被视为合法的情境中都成立；类似地，某事物"道义上可能"是指存在至少一个它成立的合法状态。最后，"道义上不可能"表示某事物在任何合法状态中都不成立。
我们将用 [OBL] 表示义务的模态/道义算子，[PER] 表示许可，[FOR] 表示禁止（Forbidden）。
标准道义逻辑假定算子之间有以下关系：
[OBL]p equiv -[PER]-p
若 p 是义务性的，则其相反面 -p 不是许可的。
[FOR]p equiv [OBL]-p
若 p 是被禁止的，则其相反面是义务性的。换一种说法，禁止可以被理解为否定的义务。
据此，以下是一条规定性规则（Prescriptive Rule，另见词汇表）的数学陈述示例：
p_1_, ..., p_n_, [DEON_1_]p_n+1_, ..., [DEON_m_]p_n+m_ =>[DEON] q
前件 p_1_, ..., p_n_, [DEON_1_]p_n+1_, ..., [DEON_m_]p_n+m_ 限定后件 [DEON] q 中规范的可适用性；也就是说，当前件条件得到满足时，后件即是它们的道义效果。于是，给定前件，该规则蕴涵 [DEON] q。
义务、禁止与许可这些算子通常被视为基本算子，但进一步的细化是可能的，例如，道义逻辑文献中讨论了两类许可：弱许可（weak permission，或称消极许可，negative permission）与强许可（strong permission，或称积极许可，positive permission）。弱许可对应这样的观念：某事物 A 之所以是许可的，是因为 -A 不能被证明为强制性的。换言之，某事物仅当未被某一法典禁止时，才被该法典所允许。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 25 页，共 92 页
===== [原文第 26 页] =====

[41]。强许可的概念更为复杂，它相当于这样的观念：某事物 A 得到某一法典许可，当且仅当该法典明确陈述 A 是许可的，典型地是作为对 A 的禁止或对其相反面（即 -A）之义务的例外。由此可得，强许可不是从禁止的不存在中推导出来的，而是在一个许可性（规定性）规范中被明确表述的 [1]。例如，一个明确的许可性规范是交通信号灯处的"允许掉头"标志，它减损了交通信号灯处（一般性的）掉头禁止。
义务概念也有细化方案被提出。例如，可以区分达成义务（achievement obligation）与维持义务（maintenance obligation）：达成义务是在义务存续期间、其所规定的内容至少有一次成立即告履行的义务；而维持义务则必须在其存续的所有时刻都被遵守（义务的分类参见 [19]）。
LegalRuleML 对道义算子的不同子类保持中立；为此，LegalRuleML 配备了两种机制来指向文档中各种道义规定（Deontic Specification，另见词汇表）的语义。第一种机制由道义规定的 iri 属性提供，例如：
示例 6（紧凑形式）：
```
<lrml:Obligation
key="oblig1"
iri="ex:achievementObligation">
...
</lrml:Obligation>
```
第二种机制是使用一个关联（Association），借助 <lrml:applyModality> 元素将道义规定与其含义相链接，即：
示例 7（紧凑形式）（脚注 9：examples/compactified/ex3-deontic-compact.lrml）：
```
<lrml:Association>
<lrml:appliesModality
iri="ex:maintenanaceObligation"/>
<lrml:toTarget keyref="#obl101"/>
</lrml:Association>
```
此外，LegalRuleML 中的义务、禁止与许可是有向算子（directed operators）[28]，因此它们具有诸方（例如承担者 Bearer，另见词汇表），指明例如谁是某一义务的主体、或谁是某一许可的受益人。
示例 8（紧凑形式）（脚注 10：examples/compactified/ex3-deontic-compact.lrml）：
```
<lrml:Obligation iri="ex:obl1">
<ruleml:slot>
<lrml:Bearer iri="ex:oblBearer"/>
<ruleml:Ind>Y</ruleml:Ind>
</ruleml:slot>
<ruleml:Atom key="ex:atom2">
<ruleml:Rel iri="ex:rel2"/>
```
（译注：原文此处引号使用了全角字符"ex:obl1"，系原文排版之误，保留原样。）
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 26 页，共 92 页

===== [原文第 27 页] =====

```
<ruleml:Ind>X</ruleml:Ind>
</ruleml:Atom>
</lrml:Obligation>
```
4.2.3.2 违反、次序、惩罚与补救
义务可以被违反；按照一些法律学者的看法，"可被违反"这一可能性本身可以用来定义义务。违反意味着义务的内容未被满足。重要的是要注意，违反并不导致不一致。违反基本上是这样一种情境：我们有
([OBL]p) and -p：
规范的特征之一是：在规范被违反后，可以引入一项惩罚（penalty）来补偿该违反，惩罚本身也被理解为一种道义公式。为对规范与法律推理的这一特征建模，Governatori 与 Rotolo [25] 引入了这里所谓的次序列表（suborder list），Governatori [22] 进一步展示了如何将它们与可反驳推理相结合以对（商业）合同建模。如上所见，次序列表（词汇表中的 SuborderList）是道义公式的列表，即形如 [D]A 的公式，其中 [D] 是 [OBL]（义务）、[FOR]（禁止）、[PER]（许可）与 [RIGHT]（权利）之一。为说明次序列表的含义，考虑下面的例子：
[OBL]A, [OBL]B, [FOR]C, [PER]D
该表达式意味着 A 是义务性的，而若它被违反、即我们得到其相反面 -A，则以 [OBL]B 来补偿对 [OBL]A 的违反的义务即告生效。若关于 B 的义务被违反，则我们得到 [FOR]C，即对 C 的禁止。到了这一步，若我们有一次对该禁止的违反、即我们得到 C，则对 D 的许可随即启动。在次序列表中，义务与禁止之前不应出现许可与权利，因为次序列表的语义是：列表中一个元素成立，当且仅当列表中位于其之前的所有元素都已被违反。许可不可能被违反，因此它在次序列表中不具作用。相应地，次序列表中跟随在许可之后的元素永远不会成立。关于许可与次序列表问题的完整讨论，见 [24]。
Governatori 与 Rotolo [25]、Governatori [22] 还讨论了合并来自不同规则的次序列表的机制。例如，给定规则
body => [OBL]A
-A => [OBL]B
这里第二条规则的 body 是第一条规则 head 中义务内容的否定。可以将上述两条规则合并为下面的规则
body => [OBL]A, [OBL]B
陈述的是：以 B 的义务补偿 A 之义务的违反。这表明次序列表为惩罚建模提供了一种简单而便利的机制。
法律文本（例如合同）中含有关于惩罚的条款并不少见，其中一个惩罚（Penalty，另见词汇表）被规定为对多条规范的补偿。为对此建模并维持来源与其形式化之间的同构，LegalRuleML 包含 <lrml:Penalty> 元素，其作用是将惩罚表示为一个次序列表（包括仅含单个元素的平凡非空列表）。
示例 9（紧凑形式）（脚注 11：examples/compactified/ex3-deontic-compact.lrml）：
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 27 页，共 92 页

===== [原文第 28 页] =====

```
<lrml:Statements>
<lrml:PenaltyStatement key="pen1">
<lrml:SuborderList> list of deontic formulas
</lrml:SuborderList>
</lrml:PenaltyStatement>
</lrml:Statements>
```
注意，在仅含单个元素的平凡非空列表情形下，<lrml:SuborderList> 节点可以被省略。
LegalRuleML 不仅对惩罚建模，还旨在把惩罚与相应的补救（Reparation，另见词汇表）相连接。
示例 10（紧凑形式）（脚注 12：examples/compactified/ex3-deontic-compact.lrml）：
```
<lrml:Statements>
<lrml:ReparationStatement>
<lrml:Reparation key="rep1">
<lrml:appliesPenalty keyref="#pen1"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>
</lrml:Statements>
```
借助 LegalRuleML 的时序模型（见 4.3.5 节），我们可以对唯一的道义规则（例如某项禁止）以及随法律修改而随时间更新的多项惩罚建模。动态地，法律推理器可以根据犯罪时间指出正确的惩罚（例如法定赔偿金 2000 年为 500 美元、2006 年为 750 美元、2010 年为 1000 美元）。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 28 页，共 92 页

===== [原文第 29 页] =====

图 3. 道义概念的部分元模型。
[图：道义概念的部分元模型，图见原文档]
道义概念的部分元模型示于图 3。
4.2.4 备选
法官解释规范，以便将其适用于具体案件 [40]。然而，对法律的解释可能多种多样，其中一些相互冲突、彼此分歧 [14, 27, 35]。此外，解释可能因不同理由而变化，例如地理管辖区（如国家层面与地区层面）或法律管辖区（如民事法院或刑事法院）。长年的法律实践发展出了它自己的解释学原则目录，即一系列解释法律的技术，如 [38] 中所编目并讨论的。此外，在语言学中，解释问题长期以来一直是核心关切（参见 [13, 29] 等）：鉴于"语言符号"（如词语、句子与话语）的（广义理解的）含义会随参与者、语境、目的及其他参数而变化，因而产生了解释的需要。解释，就是在一组给定参数下给出语言符号的含义。
LegalRuleML 力图不去解释不同的解释如何产生，而是提供一种机制来把它们记录并表示为包含规则（以 Rs 指示）的备选（Alternatives，以 A 指示）。我们有四种不同的模板：
[图：四种解释模板（备选 A 与规则 R 的组合关系），图见原文档]
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 29 页，共 92 页

===== [原文第 30 页] =====

借助 <lrml:Alternatives> 元素，我们可以表达所有这些解释模板。下面的 LegalRuleML 片段说明如何表示上述四种情形（第一种情形展示规范化序列化，其余展示紧凑序列化）。
示例 11（紧凑形式）（脚注 13：examples/compactified/ex9-alternatives-compact.lrml）：
```
<lrml:Alternatives key="alt1">
<lrml:fromLegalSources keyref="#t1"/>
<lrml:hasAlternative keyref="#rule1"/>
<lrml:hasAlternative keyref="#rule2"/>
</lrml:Alternatives>
```
- CURIE 注记 http://www.w3.org/TR/2009/CR-curie-20090116/
示例 12（紧凑形式）（脚注 14：examples/compactified/ex11-maternity_alternatives-compact.lrml）：
```
<lrml:Associations key="s1">
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
</lrml:Associations>
<lrml:Associations key="s2">
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 30 页，共 92 页

===== [原文第 31 页] =====

```
<lrml:Association>
<lrml:appliesSource keyref="#ref3"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:Associations>
<lrml:Alternatives key="alt1">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
```
示例 13（紧凑形式）（脚注 15：examples/compactified/ex9-alternatives-compact.lrml）：
```
<lrml:Alternatives key="alt3">
<lrml:fromLegalSources keyref="#ref1"/>
<lrml:hasAlternative keyref="#ss1"/>
<lrml:hasAlternative keyref="#ss2"/>
</lrml:Alternatives>
<lrml:Statements key="ss1">
<lrml:ConstitutiveStatement keyref="#ps1"/>
<lrml:ConstitutiveStatement keyref="#ps2"/>
</lrml:Statements>
<lrml:Statements key="ss2">
<lrml:ConstitutiveStatement keyref="#ps3"/>
</lrml:Statements>
```
示例 14（紧凑形式）（脚注 16：examples/compactified/ex11-maternity_alternatives-compact.lrml）：
```
<lrml:Associations key="s1">
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:Associations>
<lrml:Associations key="s2">
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
<lrml:toTarget keyref="#rule3"/>
</lrml:Association>
</lrml:Associations>
<lrml:Alternatives key="alt4">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 31 页，共 92 页

===== [原文第 32 页] =====

LegalRuleML 的备选机制可用来对争议各方就某项立法所持的（不同的、有争议的）解释建模；一个全面的例证见 [5]。
图 4. 备选概念的部分元模型。
[图：备选概念的部分元模型，图见原文档]
备选概念的部分元模型示于图 4。
4.3 LegalRuleML 规范的元数据
4.3.1 来源与同构
对法律规则建模而言，出于多种原因，维持形式化规范与表达这些规范的、具有法律约束力的文本陈述之间的连接是很重要的。法律知识工程师与最终用户应当知道并能够追踪形式化表示的文本来源。此外，由于法律文本是唯一具有法律约束力的元素，文本与规则（或规则片段）之间的连接保证了由法律知识工程师所建模规则的溯源、权威性与真实性。再者，法律专家（法官、律师、法律从业者）要求一种连接文本与规则的机制，以便于规则的阅读与验证。最后，由于规则的法律来源会随时间变化，形式化规则需要根据文本变化来更新；由于通常没有自动机制来关联并追踪规则的修改，文本与规则之间的连接有助于做到这一点。出于这些原因，LegalRuleML 包含一个管理这种连接的机制，它在人工智能与法律学界被称为"同构"（isomorphism）。
该机制必须支持细粒度（规则、规则片段、原子、与条款相连的原子片段、条款片段、字母、数字、段落、句子与词），并能表示时序修改。
LegalRuleML 设置了两个元素（<lrml:References>、<lrml:LegalSources>）来标注原始法律来源并将其连接到规则，从而允许 N:M 关系（例如多条规则对应一个文本条款；多条文本条款对应一条规则）。既有用于来源的块，也有把来源与规则相关联的块（假定对规则的引用形如 rule1）。
<lrml:References> 是专用于记录基于非 IRI 标识符的来源的元素，属性 refIDSystemName 能够标注所使用的命名约定。在下面的例子中，标识符 /au/2012-05-30/C628:2012/eng@/main#sec2.2 使用命名约定"AkomaNtoso2.0-2011-10"表示澳大利亚法规 C628 的第 2.2 节，这是一个例子。
示例 15（紧凑形式）（脚注 17：examples/compactified/ex2-references-compact.lrml）：
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 32 页，共 92 页

===== [原文第 33 页] =====

```
<lrml:LegalReferences xmlns:appex="http://docs.oasis-open.org/legalruleml/examples/compactified/"
refType="http://example.legalruleml.org/lrml#LegalSource">
<lrml:LegalReference refersTo="ref1" refID="/au/2012-05-30/C628:2012/eng@/main#sec2.2" refIDSystemName="AkomaNtoso3.0-2016-03"/>
<lrml:LegalReference refersTo="ref6" refID="ECLI:EU:C:2015:650" refIDSystemName="European Case Law Identifier" refIDSystemSource="OJ:C:2011:127:0001:0007:EN:PDF"/>
</lrml:LegalReferences>
```
<lrml:LegalSources> 是专用于记录基于 IRI 标识符的来源的元素。下面的例子定义了发布于康奈尔大学门户 https://www.law.cornell.edu/ 的《美国法典》第 17 编第 504 条第 1 款的来源。
示例 16（紧凑形式）（脚注 18：examples/compactified/ex2-references-compact.lrml）：
```
<lrml:LegalSources>
<lrml:LegalSource key="ref2"
sameAs="http://www.law.cornell.edu/uscode/text/17/504#psection-1"/>
</lrml:LegalSources>
```
除这两个块之外，还有另一个元素 <lrml:Sources>，可用于把法律信息的来源连接到其他外部的非法律来源，这些来源对于在 LegalRuleML 中为法律建模很重要。通常该元素用来为在另一知识库（例如另一 XML 文件）中建模的外部 LegalRuleML 规则记录其 IRI。
<lrml:Sources> 是专用于记录基于 IRI 标识符、但并非法律文本、且对 LegalRuleML 建模很重要的来源的元素。下面的例子说明一个外部来源的定义。
示例 17（紧凑形式）（脚注 19：examples/compactified/ex2-references-compact.lrml）：
```
<lrml:Sources>
<lrml:Source key="ex-rule_1b" sameAs="http://example.com/ex2.1.1-references-b#rule_1b"/>
<lrml:Source key="oasis-rule_1b" sameAs="http://docs.oasis-open.org/legalruleml/examples/approved/ex2.1.1-references-b#rule_1b"/>
</lrml:Sources>
```
与 LegalRuleML 文档中所建模法律规则相连的各资源列表在 XML 文件的第一部分一次性定义。这使资源的冗余定义降到最低，并避免错误。
如后文所见，使用 @key 中指定的属性值，可以将规则（或规则片段）连接到 Reference 或 Legal Source。
元素 <lrml:Association> 将法律来源与 Reference 同规则（或规则片段）相链接，从而实现 N:M 关系。对于一个来源（ref1）对应多条规则（rule1 与 rule2）的情形，我们有：
示例 18（紧凑形式）：
```
<lrml:Association>
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 33 页，共 92 页
===== [原文第 34 页] =====

```
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
```
对于一条规则对应多个来源的情形，我们有下面的例子，其中 rule1 连接到 ref1（上文）与 ref2（下文）。
示例 19（紧凑形式）：
```
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
```
组合 <lrml:References>/<lrml:LegalSources>/<lrml:Sources> 与 <lrml:Association>，我们就能实现同构原则。
图 5. LegalSource 概念的元模型。
[图：LegalSource 概念的元模型，图见原文档]
LegalSource 概念的部分元模型示于图 5。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 34 页，共 92 页

===== [原文第 35 页] =====

4.3.2 代理者、形象与角色（Agent, Figure, Role）
代理者（Agent）是实施行动或具有实施行动之能力的实体。代理者可以是自然人、数据库或机器人；为此我们设有子元素 <lrml:hasType> 来表达代理者的类别。
示例 20（紧凑形式）（脚注 20：examples/compactified/ex4-meta-compact.lrml）：
```
<lrml:Agents>
<lrml:Agent key="mp" sameAs="http:example.org/agents#MonicaPalmirani">
<lrml:hasType iri="http://example.org/types#Person"/>
</lrml:Agent>
<lrml:Agent key="ta" sameAs="http://example.org/agents#TaraAthan"/>
</lrml:Agents>
```
代理者通常是规则模型的作者，并且他/她/它可以以某一特定职能行事（例如作为参议员）。LegalRuleML 中的形象（Figure）是某一职能由某一行动者（Actor）的实例化，其中行动者可以是代理者，也可以是形象。
示例 21（紧凑形式）（脚注 21：examples/compactified/ex4-meta-compact.lrml）：
```
<lrml:Figures>
<lrml:hasMemberType iri="http://example.org/figure-types#LegislativeFigure"/>
<lrml:Figure key="fs">
<lrml:hasFunction iri="http://example.org/functions#Senator"/>
<lrml:hasActor keyref="#ta"/>
</lrml:Figure>
</lrml:Figures>
```
最后，我们用 <lrml:filledBy> 将填充某一角色（Role）的行动者与某一特定规则相关联。
示例 22（紧凑形式）（脚注 22：examples/compactified/ex4-meta-compact.lrml）：
```
<lrml:Roles>
<lrml:Role key="role1" iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:filledBy keyref="#ta"/>
<lrml:forExpression keyref="#rule1a"/>
</lrml:Role>
<lrml:Role key="role2" iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:forExpression keyref="#atom2a"/>
<lrml:forExpression keyref="#atom2b"/>
</lrml:Role>
</lrml:Roles>
```
利用这一机制，我们可以筛选出某一行动者以某一特定形象行事时所建模的全部规则；例如，我们可以筛选奥巴马总统以行政首长身份、而非以美国武装部队总司令身份行事时所建模的全部规则。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 35 页，共 92 页

===== [原文第 36 页] =====

图 6. 代理者、形象与角色元数据概念的部分元模型。
[图：代理者、形象与角色元数据概念的部分元模型，图见原文档]
代理者、形象与角色元数据概念的部分元模型示于图 6。
4.3.3 管辖区（Jurisdiction）
Jurisdiction（管辖区）元素是某一权威机构对其行使法律权力的地理区域或事项领域。它标注适用于某一给定区域或事项领域的法律规则（例如仅适用于苏格兰的规则相对于全英国的法律规则）。
示例 23（紧凑形式）（脚注 23：examples/compactified/ex4-meta-compact.lrml）：
```
<lrml:Jurisdictions>
<lrml:Jurisdiction key="us"
sameAs="http://example.org/jurisdiction#unitedStatesOfAmerica"/>
</lrml:Jurisdictions>
```
我们还可以用 <lrml:Jurisdiction> 来指定有限的事项领域，例如仅适用于行政部门的法律规则（例如在美国，行政命令仅面向行政部门或机构）。
示例 24（紧凑形式）：
```
<lrml:Jurisdictions>
<lrml:Jurisdiction key="exd"
sameAs="http://example.org/jurisdiction#executiveDepartments"/>
</lrml:Jurisdictions>
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 36 页，共 92 页

===== [原文第 37 页] =====

4.3.4 权威机构（Authority）
与管辖区类似，权威机构就形式化模型溯源的真实性来限定规则。权威机构是有权创设、认可或执行法律规范的个人或组织。
示例 25（紧凑形式）（脚注 24：examples/compactified/ex4-meta-compact.lrml）：
```
<lrml:Authorities>
<lrml:Authority key="house"
sameAs="http://example.org/authority#house-of-representatives"/>
</lrml:Authorities>
```
图 7. 权威机构与管辖区元数据概念的元模型。
[图：权威机构与管辖区元数据概念的部分元模型，图见原文档]
权威机构与管辖区元数据概念的部分元模型示于图 7。
4.3.5 时间与事件（Time and Events）
随着社会或司法系统的演进，法律文本经常被修订。规范与规则在特定的时间区间内、并沿三条主要法律轴线有效：它们何时生效（entry，进入效力）、何时产生预期或期望的结果（efficacy，实效）、以及何时适用（applicability，可适用性）。在本节中，我们对规范的外部时序维度（例如规范何时有效）建模，而不对构成文本条款内容的复杂事件的时序维度（例如某人应在何时提交纳税申请）建模。因此，我们只对定义规则有效期的区间与时序参数建模。此外，为与来源保持一致，重要的是以非常细的粒度将时序参数链接到规则的任何部分（例如 atom、rel、ind、if、then 等）。
下面的片段展示用被 <lrml:Time> 元素包裹的 <ruleml:time> 元素定义时刻时间：
示例 26（紧凑形式）（脚注 25：examples/compactified/ex6-temporal-compact.lrml）：
```
<lrml:Times>
<ruleml:Time key=":t1">
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 37 页，共 92 页

===== [原文第 38 页] =====

```
<ruleml:Data xsi:type="xs:dateTime">1978-01-01T00:00:00</ruleml:Data>
</ruleml:Time>
</lrml:Times>
```
具有法律意义的时间按照所建模的法律时序情形来划定区间，例如可施行性（enforceability）、实效（efficacy）、可适用性（applicability）（见词汇表中的 Temporal Characteristic）。
示例 27（紧凑形式）（脚注 26：examples/compactified/ex6-temporal-compact.lrml）：
```
<lrml:TemporalCharacteristics key="tblock1">
<lrml:TemporalCharacteristic key="nev1">
<lrml:forStatus iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Efficacious"/>
<lrml:hasStatusDevelopment iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t1"/>
</lrml:TemporalCharacteristic>
<lrml:TemporalCharacteristic key="nev2">
<lrml:forStatus iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#InForce"/>
<lrml:hasStatusDevelopment iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t2"/>
</lrml:TemporalCharacteristic>
</lrml:TemporalCharacteristics>
```
在下面的片段中，我们将作为法律来源的 ref1 与分别用 TemporalCharacteristic nev1 和 nev2 定义的适当时序参数相关联。
示例 28（紧凑形式）（脚注 27：examples/compactified/ex6-temporal-compact.lrml）：
```
<lrml:Associations>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#nev1"/>
<lrml:toTarget keyref="#nev2"/>
</lrml:Association>
</lrml:Associations>
```
在 <lrml:Context> 块中（见下一节），块 tblock1 使用 <lrml:Associations> 机制将时间特性（Temporal Characteristics）与规则形式化的任何部分相关联，避免在法律情形定义中的冗余。
示例 29（紧凑形式）（脚注 28：examples/compactified/ex7-temporal-data-compact.lrml）：
```
<lrml:Associations key="ascs1">
<lrml:Association>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#atom1"/>
<lrml:toTarget keyref="#body1"/>
</lrml:Association>
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 38 页，共 92 页

===== [原文第 39 页] =====

```
</lrml:Associations>
<lrml:Context key="ruleContext1">
<lrml:appliesAssociations keyref="#ascs1"/>
<lrml:inScope keyref="#stmt1"/>
</lrml:Context>
```
本节所呈现的时序元数据概念的（部分）元模型示于图 8。
图 8. 时序元数据概念的部分元模型。
[图：时序元数据概念的部分元模型，图见原文档]
4.4 关联与情境（Associations and Context）
4.4.1 关联（Associations）
为避免冗余，我们设有 <lrml:Association> 元素，可用于将涉及多条规则或其各部分的元信息分组。在下面的例子中，<lrml:Associations> 元素内有两个关联。第一个 <lrml:Association> 将 tblock1 的时序参数应用于规定性陈述 ps1 与 ps2。第二个则将权威机构与管辖区属性应用于规定性陈述 ps1 与 ps3：
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 39 页，共 92 页

===== [原文第 40 页] =====

示例 30（紧凑形式）（脚注 29：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:Associations key="sourceBlock1">
<lrml:Association>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps2"/>
</lrml:Association>
<lrml:Association>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps3"/>
</lrml:Association>
</lrml:Associations>
```
这一 LegalRuleML 语言构词灵活且无冗余地引入信息，保持 XML 表示整洁、干净、紧凑，并减少出错的机会。
我们可以关联的参数有：
示例 31（紧凑形式）（脚注 30：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:appliesModality iri="/ontology/deontic/"/>
```
用于表达模态。
示例 32（紧凑形式）（脚注 31：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:appliesSource keyref="#sec504-clsc-pnt1"/>
```
用于连接 LegalSource 或 Reference。
示例 33（紧凑形式）（脚注 32：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
```
用于连接时序参数。
示例 34（紧凑形式）（脚注 33：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:appliesStrength iri="/ontology/defeasible"/>
```
用于按照可反驳性分类来限定规则的强度。
示例 35（紧凑形式）（脚注 34：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 40 页，共 92 页

===== [原文第 41 页] =====

```
<lrml:appliesAuthority keyref="#congress"/>
```
用于指派规则制定者的权威机构。
示例 36（紧凑形式）（脚注 35：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:appliesJurisdiction keyref="#us"/>
```
用于为规则指派管辖区。
4.4.2 情境（Context）
一条规则可能依据与某一特定情形相关联的多种参数而得到不同的解释。例如，有时一条规则的文本来源（及其相应的形式化）的某一备选解释会与某一管辖区（如地区、国家或国际层面）相关联，意思是说，在某一管辖区该规则被解释为一种方式，而在另一管辖区则被解释为另一种方式。类似地，时序参数（如实效、可施行性）会因规范性修改而随时间变化，这些变化也会影响规范的强度。
为表示此类参数，我们引入 <lrml:Context> 元素，它允许用算子 <lrml:applies*>（以不同的关系替换 *）来描述链接到某一特定规则（例如 rule1）的所有特征。除前述关系外，我们还有以下关系。
示例 37（紧凑形式）（脚注 36：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:Context key="Context1">
…
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#ps1"/>
</lrml:Context>
```
该机制把各关系与目标规则组合起来，充当元数据与规则或规则片段之间的桥梁。下面的例子展示了规则 rule1 与 rule3 相连接的情形：与法律来源第 504 条第 2 款相连接，处于国会权威之下，在美国管辖区内有效，与块 #assoc1 相关联，并连接到 #alt2 所表示的备选。
示例 38（紧凑形式）（脚注 37：examples/compactified/ex12-USC_17_504_context-compact.lrml）：
```
<lrml:Context key="ruleInfo4" hasCreationDate="#t1">
<lrml:appliesSource keyref="#sec504-clsc-pnt2"/>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:appliesStrength iri="/ontology/defeater"/>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#rule1"/>
```
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 41 页，共 92 页
===== [原文第 42 页] =====

```
<lrml:inScope keyref="#rule4"/>
</lrml:Context>
```
图 9. 情境概念的部分元模型。
[图：情境概念的部分元模型，图见原文档]
情境概念的部分元模型示于图 9。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 42 页，共 92 页

===== [原文第 43 页] =====

5 LegalRuleML XML 设计原则（非规范性）
5.1 设计原则
LegalRuleML 的基于 XML 的具体语法是依据 2.3 节中的原则、以及某些专用于基于 XML 语法的设计原则（见 5.2 节）和额外的领域特定设计原则（见 5.3-5.9 节）设计的。特别地，RuleML 中发展出的许多 XML 约定被 LegalRuleML 采纳，为合并后的语言层次结构提供了共同原则。本文中所有关于 RuleML 语法的陈述均针对 RuleML 命名空间中被允许嵌入 LegalRuleML 文档之内的元素而言；因此，这些既是对更一般的 RuleML 语法的限制，也是对 RuleML 元素内容模型的扩展——因为在某些 RuleML 元素中可以允许 LegalRuleML 命名空间中的特定子元素。
5.2 XML 元素对比属性
基于 XML 的语言的一个常见设计决策是：用一个 XML 元素还是用一个属性来表示某一特定的抽象语法特征。一般性准则是：
- 若所讨论的信息本身可能用元素来标记，则将其放入元素中，因为属性无法容纳此类复杂内容；
- 若该信息适合属性形式（即不复杂），但可能在同一元素上出现多个同名的属性，则改用子元素，避免属性使用列表数据类型；
- 若该信息需要采用标准的 XML 模式属性类型（如 xsd:ID、xsd:IDREF、xsd:ENTITY、xsd:KEYREF），则使用属性；
- 若该信息不应对空白字符（white space）做规范化，则使用元素（XML 处理器会以可能改变属性值原始文本的方式对属性进行规范化）。
5.3 LegalRuleML 语法要求
以下语法特征被视为 LegalRuleML 语法的强制性要求：
1. LegalRuleML 的抽象语法必须由一个 RDFS 元模型来描述。
2. 必须为该抽象语法规定两种等价的、基于 XML 的具体序列化：规范化序列化与紧凑序列化。规范的每一条约束必须采用以下格式之一：Relax NG 文法、XSD 1.0 模式或自然语言陈述。
3. 从任一 LegalRuleML 具体序列化到 RDF/XML 格式的 LegalRuleML 抽象语法的语法分析，必须由 XSLT 转换的复合来规定。
4. 一对保持抽象语法的 XSLT 转换——称为紧凑化器（compactifier）与规范化器（normalizer）——必须在紧凑与规范化序列化之间转换 LegalRuleML 文档。
5. 文档的一致性级别必须经紧凑化与规范化转换而保持不变。即，符合 XSD 的文档在转换后必须仍然符合 XSD，符合 Relax NG 者亦然。
5.4 语法目标
以下语法特征被认为对 LegalRuleML 语法是合乎需要的，尽管它们无法被同时全部满足。LegalRuleML 语法的设计在可能的范围内对这些特征进行优化：
1. 在规范化序列化中最大化与基于 RDF 的抽象语法表示的对应。
2. 最小化冗长性，尤其是在紧凑序列化中。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 43 页，共 92 页

===== [原文第 44 页] =====

3. 最小化表达的冗余，避免以多种方式表达同一事物。
4. 最小化 Relax NG 与 XSD 模式所定义语法之间的差异。
5. 最小化无法在 Relax NG 或 XSD 模式中表达的附加约束。
6. 最小化（来自第 5 条的）无法通过保持抽象语法的校验性 XSLT 转换表达的附加约束。
7. （与第 5、6 条相关）最小化在针对通过 Relax NG 与 XSD 模式校验的实例进行紧凑与规范化序列化之间的往返转换后出现的差异。
8. 最小化对所导入 RuleML 模式的修改。
9. 最小化在经保持抽象语法的校验性转换投影之后、不满足序列化间往返法则的模式一致实例集合。
10. 最小化（如第 9 条所述的）投影中对满足往返法则的实例所需的修改。
5.5 节点元素与边元素的二分
为满足目标 5.3.1，LegalRuleML 为其规范化序列化（见 5.7.1 节"规范化序列化"）采用了一种条纹语法（striped syntax）形式，其中节点元素与边元素交替出现，构成一个二部图模式，类似于 RDF/XML 的条纹语法。规范化 LegalRuleML 的条纹语法也与 RuleML 的规范化条纹语法兼容，尽管在若干细节上有所不同。
LegalRuleML 模式规定了两组元素：节点（Node，在 RuleML 中也称类型 type）元素与边（edge，在 RuleML 中也称角色 role）元素，前者的元素名以大写字母开头，后者以小写字母开头。RuleML 中这一模式的一个例外是 <ruleml:slot> 元素，它既不是节点元素也不是边元素。
节点元素对应元模型中的类，而边元素表示这些类的成员之间的关系。边元素在大多数情况下对应元模型中的属性（property）。在少数情形下，边元素对应此类属性的复合。
在某些情形下，元模型具有足够的限定性，使得边元素不提供额外信息，从而允许从规范化序列化到一种较不冗长的 XML 表示的无损转换——只需简单地删除边的开始与结束标签。LegalRuleML 紧凑序列化即以此方式定义（见 5.7.2 节"紧凑序列化"）。
在 LegalRuleML 文档的 XML 文档树中，没有子元素的元素称为分支元素（branch elements），否则称为叶元素（leaf elements）。（译注：此句系原文如此；其表述与本文 3.8 节"边元素可以为空（称为叶元素）"恰好相反，原文两处定义不一致，请读者留意。）元素类型可以按其实例是否全为叶元素（叶类型 Leaf type）、全为分支元素（分支类型 Branch type）或兼而有之（叶/分支类型 Leaf/Branch type）来分类。
5.5.1 节点元素
节点元素的命名约定是 UpperCamelCase（大驼峰式）局部名。
节点元素的限定名对应于该节点元素所定义语法构造的类型，即基于 RDF 的抽象语法表示中的 rdf:type 关系（http://wiki.ruleml.org/index.php/Metamodel）。元模型类的 IRI 由节点元素的局部名与适当的 IRI 前缀连接构成：
- http://docs.oasis-open.org/legalruleml/ns/v1.0/metamodel# 用于 LegalRuleML 命名空间中的节点元素
- http://docs.oasis-open.org/legalruleml/ns/v1.0/rule-metamodel# 用于 RuleML 命名空间中的节点元素
我们分别使用前缀 lrmlmm 与 rulemm 来缩写元模型 IRI。在本文档发布之时，RuleML 规范尚未提供元模型，但 RuleML 元模型正在开发之中 [http://wiki.ruleml.org/index.php/Metamodel]。
legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 44 页，共 92 页
