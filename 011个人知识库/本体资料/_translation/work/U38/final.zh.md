# OASIS LegalRuleML 核心规范 1.0（中文全译）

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

===== [原文第 45 页] =====

5.5.1.1 节点元素的分类

收集节点元素（Collection Node element）：一般而言，收集节点元素是定义"收集"这一语法构造的节点元素。在 LegalRuleML 基于 RDF 的元模型中，这些构造的类型为 rdf:List，并具有由该收集成员的类型派生的元模型类型。LegalRuleML 中收集节点的命名约定使用收集成员类型的复数形式。例如，由 lrmlmm:Authority 类型的构造所构成的收集用 <lrml:Authorities> 元素指定。收集节点元素的专门化元模型类型使用后缀 Collection，例如 lrmlmm:AuthorityCollection。RuleML 没有收集节点。

文档节点元素（Document Node element）：一般而言，文档节点元素是可以充当实例文档根节点的节点元素。在 LegalRuleML 中，元素 <lrml:LegalRuleML> 是唯一的文档节点元素，其类型为 lrmlmm:LegalRuleMLDocument。

注释节点元素（Annotation Node element）：一般而言，注释节点元素包含混合内容，用于容纳带标记的文本。在 LegalRuleML 中，注释节点是节点元素 <lrml:Comment> 与 <lrml:Paraphrase>。RuleML 没有注释节点。

一般而言，节点元素可具有叶类型（见 5.10.2 节）、分支类型（见 5.10.3 节）或叶/分支类型（见 5.10.4 节）。在 LegalRuleML 命名空间中，所有节点类型均为叶/分支类型；而在 RuleML 命名空间中，节点类型大多为叶类型或分支类型，仅有少数例外为叶/分支类型。

可注释节点元素（Commentable Node element）：可以包含注释的节点元素（位于 LegalRuleML 与 RuleML 命名空间中）构成可注释节点元素类，该类是 LegalRuleML 节点元素与 RuleML 分支或叶/分支节点元素之并集。

表达式节点元素（Expression Node element）：LegalRuleML 表达式节点元素是 LegalRuleML 与 RuleML 命名空间中呈现一个或多个法律规范或法律规范片段的节点元素。该节点类是 RuleML 分支或叶/分支节点元素与 LegalRuleML 的 Override 与 Reparation 节点之并集。LegalRuleML 表达式类中的节点元素可包含释义。RuleML 分支或叶/分支节点元素的类型已在 LegalRuleML 语法中得到扩展，使 LegalRuleML 文档内的 RuleML 元素可以选择性地拥有一个子元素，以便把附着于其上的释义以 <lrml:Paraphrase> 元素来指定（见 5.14 节 注释——Comment 与 Paraphraser）。

其余节点类还有 Associator（关联者）、Associable（可关联者）、Alternative（备选者）、Actor（行动者）与 Collector（收集者）：

- 关联者节点是能够定义关联的节点元素——即 <lrml:Context> 与 <lrml:Association>。
- 可关联节点是能够参与关联的节点元素——即 <lrml:Association>、<lrml:Strength>、<lrml:TemporalCharacteristic(s)>、<lrml:Authority>、<lrml:Jurisdiction>、<lrml:Source>、<lrml:LegalSource>。
- 备选者节点是可以属于某个备选（Alternatives）收集的节点元素——即 <lrml:Statement> 或 <lrml:Statements>。
- 行动者节点是可以填充角色的节点元素——即 <lrml:Agent> 与 <lrml:Figure>。
- 收集者节点是可以包含收集的节点元素——即根元素 <lrml:LegalRuleML>、<lrml:(Legal)Sources> 与 <lrml:Statements>。

多数 LegalRuleML 节点元素的节点元素属性（在模式中称为 commonLRMLNodeInit.attlist）为以下属性：

- @key
- @keyref
- @type

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 45 页，共 92 页

===== [原文第 46 页] =====

其中 <lrml:Reference> 与 <lrml:LegalReference> 例外，不允许具有这些属性。@key 与 @keyref 属性用法的细节见 5.11 节与 5.12 节，@type 用法的细节见 5.13 节。

LegalRuleML 文档中多数 RuleML 节点元素的公共可选属性为：

- @key
- @keyref
- @xml:id

RuleML 元素中的 @key 与 @keyref 属性与 LegalRuleML 元素中的相应属性具有不同的内容模型（见 5.11 节）。@xml:id 属性的用法在 5.15 节中说明。

每个 LegalRuleML 文档的根元素都是文档节点元素（具体而言即 <lrml:LegalRuleML>）。除公共可选节点属性外，该根元素还可以选择性地具有以下属性：

- @xml:base
- @hasCreationDate
- @xsi:schemaLocation

@xml:base 与 @xsi:schemaLocation 的语义分别由 https://www.w3.org/TR/xmlschema-1/ 定义。@hasCreationDate 属性的语义与都柏林核心（Dublin Core）的 http://dublincore.org/documents/dcmi-terms/#terms-created 相关，区别在于 Dublin Core 属性取字面值，而 @hasCreationDate 取对 <ruleml:Time> 实体的本地标识符引用。

对节点元素的某个子集而言，专门化属性可以是可选的或必需的，如下所列：

- @pre，用于 <lrml:Prefix>
- @refID，用于 <lrml:Prefix>、<lrml:Reference> 或 <lrml:LegalReference>
- @sameAs，用于 <lrml:Source>、<lrml:LegalSource>、<lrml:Agent>、<lrml:Authority>、<lrml:Jurisdiction>
- @iri，用于注释节点、角色节点、LegalRuleML 道义节点与道义键节点（见 5.15 节）
- @refersTo（用于 <lrml:Reference> 与 <lrml:LegalReference>）
- @refType、@refIDSystemName、@refIDSystemSource（用于 <lrml:Reference>、<lrml:References>、<lrml:LegalReference>、<lrml:LegalReferences>）
- @memberType（用于收集节点元素）
- @hasCreationDate（用于 <lrml:LegalRuleML> 与 <lrml:Context>）
- @strength（用于 <ruleml:Rule>）
- @over、@under（用于 <lrml:Override>）

此外，当 <ruleml:Data> 元素具有显式数据类型 xsd:anyURI 时，允许该元素使用 @xml:base。

5.5.2 边元素

边元素的命名约定是 lowerCamelCase（小驼峰式）局部名。

5.5.2.1 边元素的分类

收集成员边（Collection Membership Edge）：在 LegalRuleML 命名空间中，收集成员边是收集节点（即类型为 lrmlmm:Collection 的元素）的子元素，用于定义收集的成员关系。这些边的局部名以 "has" 开头，后接收集成员类型的名称。例如，<lrml:Authorities> 收集的收集成员边是

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 46 页，共 92 页

===== [原文第 47 页] =====

<lrml:hasAuthority>——<lrml:hasAuthority> 元素的父元素总是 <lrml:Authorities>，其子元素总是 <lrml:Authority>。在将收集名称中的复数形式与收集边中的单数形式相关联时，遵循英语语法约定。注意，并非所有局部名以 "has" 开头的边都是收集边。在 RuleML 命名空间中，一条边是收集边当且仅当它具有 @index 属性。RuleML 收集边的局部名为 <ruleml:arg>、<ruleml:content> 与 <ruleml:formula>。前两者总是收集边，而 <ruleml:formula> 仅当其父元素为 <ruleml:And>、<ruleml:Or>、<ruleml:Operation> 或 <lrml:SuborderList> 时才是收集边。

文档边（Document Edge）：在 LegalRuleML 中，文档边是其父节点元素为文档节点元素（即 XML 文档根）的边。这些边的局部名以 "has" 开头，后接（唯一的）子元素名称；例如 <lrml:hasReferences>。

注释边（Annotation Edge）：在 LegalRuleML 中，注释边包含注释节点元素。这些边的局部名以 "has" 开头，后接（唯一的）子元素名称；例如 <lrml:hasComment>。

边元素按语法类型可分为叶类型（见 5.10.2 节）、分支类型（见 5.10.3 节）或叶/分支类型（见 5.10.4 节）。RuleML 边元素只有分支类型，而 LegalRuleML 边元素大多为叶类型或分支类型，仅有少数例外为叶/分支类型。

边元素的限定名在多数情况下对应于其父节点元素所定义语法构造的一个属性，即基于 RDF 的抽象语法表示中三元组的属性（见 3.9 节）。元模型属性的 IRI 由边元素的局部名与适当的 IRI 前缀连接构成：

- http://docs.oasis-open.org/legalruleml/ns/v1.0/metamodel# 用于 LegalRuleML 命名空间中的节点元素
- http://docs.oasis-open.org/legalruleml/ns/v1.0/rule-metamodel# 用于 RuleML 命名空间中的节点元素

收集边除外。收集中的顺序由 LegalRuleML 文档中兄弟收集边的顺序指定。（译注：原文此处附有一条未删除的编辑批注，意为"来自 Tara 的新句子，同样是关于用 index 属性在收集边上指定顺序——新版本"。）

边元素相对于语法可分为可跳过与不可跳过两类。在 LegalRuleML 命名空间中，恰好是分支类型的边元素可跳过，而叶类型与叶/分支类型的元素不可跳过。分支类型的边包括：

- 收集边
- 文档边
- 注释边
- 边 <lrml:hasTemplate>，但在 <lrml:FactualStatement> 之内时除外

在 LegalRuleML 文档中被视为可跳过的 RuleML 边元素如下：

- <ruleml:arg>
- <ruleml:op>
- <ruleml:formula>
- <ruleml:declare>
- <ruleml:strong>
- <ruleml:weak>
- <ruleml:left>
- <ruleml:right>
- <ruleml:torso>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 47 页，共 92 页

===== [原文第 48 页] =====

不可跳过的 LegalRuleML 边元素的边元素属性（在模式中称为 commonLRMLEdgeInit.attlist）已定义，且仅包含以下属性：

- @xml:id

该属性的值为基于 RDF 的抽象语法表示中的相应三元组提供标识符。

叶类型边元素有一个必需的属性，指向其所定义关系的宾语。如果宾语被要求具有本地标识符，则必需属性为 @keyref，否则为 @iri。注意，提供 Source、LegalSource、Reference 与 LegalReference 这些构造的目的，是让外部资源可以用本地标识符建立别名，随后该标识符可用作 @keyref 属性的值。

5.6 泛型节点元素

泛型元素是其语法和/或语义未被完全指定的主元素，除非附着的属性或头元素提供预定义的值或指向用户自定义规范的 IRI 指针。

例如，<ruleml:Operation> 表示泛型算子的应用，可用于模态算子或诸如异或（exclusive disjunction）之类的逻辑联结词。泛型元素为用户自定义的语法与语义变体提供了扩展点。下表列出了泛型节点元素以及可用于专门化它们的属性或头元素。

| **元素** | **属性 / 头元素** |
|---|---|
| `<ruleml:Operation>` | @type @style |
| `<ruleml:Negation>` | @type @style |
| `<ruleml:Rule>` | @strength @style @hasStrength |

5.7 序列化

Relax NG 与 XSD 模式定义了两种等价的规范性序列化——规范化序列化与紧凑序列化。

5.7.1 规范化序列化

在很多情况下，边元素是冗余的，因为它们可以基于父、子节点元素的类型或位置加以重建。在 RuleML 语法中，这样的边是可跳过的。LegalRuleML 语法允许两个极端情形——要么文档中不跳过任何边标签（规范化序列化），要么省略文档中所有可跳过边的标签（紧凑序列化）。通过应用规范化器 XSLT 转换（xslt/lrml-xml/normalizer/lrml_normalizer.xslt）可从紧凑序列化的文档重建规范化序列化，该转换会重建被跳过的边标签。

5.7.2 紧凑序列化

LegalRuleML 的紧凑序列化在不损失信息的前提下降低冗长度。

紧凑序列化可以通过去除可跳过边元素的开始标签与结束标签，从规范化序列化派生而来。

通过对规范化序列化的文档应用紧凑化器 XSLT 转换（xslt/lrml-xml/compactifier/lrml_compactifier.xslt），可得到紧凑序列化。

注意，RuleML 有一种宽松序列化，允许有选择地跳过边，并允许（大体上）任意顺序的子元素。宽松序列化的 RuleML 不允许嵌入在 LegalRuleML 之中——嵌入的 RuleML 必须采用规范化或紧凑序列化之一，并与父 LegalRuleML 的序列化保持一致。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 48 页，共 92 页

===== [原文第 49 页] =====

5.8 基本方言

为了提供一条检查一致性的简单途径，引入了紧凑序列化的一个基本方言。基本方言是紧凑序列化的一个真子语言，它不允许：

- 对 IRI 使用 CURIE 缩写
- 使用 <ruleml:content> 边

有了这些限制，就可以仅通过 XSD 校验来确认一个文件作为基本方言 XML 文件的一致性。

5.9 通用设计模式

5.8.1 LegalRuleML 设计模式概览

在 LegalRuleML 内部，我们采用四种广为人知的设计模式：

1. 容器（container），即由具有独立存在的元素构成的结构（例如 <lrml:Context> 可以包含若干 <lrml:Association> 子元素）；
2. 收集（collection），容器的子模式，形式为同类型元素的列表（例如 <lrml:Roles> 是一系列 <lrml:Role> 元素）；
3. 递归元素（recursive element）（例如 <lrml:Obligation> 可以拥有其他 <lrml:Obligation> 元素作为后代）；
4. 标记（marker），使用属性 @sameAs 标识某个来源的元素，例如 <lrml:LegalSource key="sec504-clsa-pnt1" sameAs="&UScode;#title17-chp5-sec504-clsa-lst1-pnt1"/>。

5.9.1 收集设计模式

LegalRuleML 使用收集设计模式来高效地组织、表示和引用元数据，例如元模型类 lrmlmm:AuthorityCollection 及相应的节点 <lrml:Authorities>。LegalRuleML 元模型中的 lrmlmm:Collection 类是各收集语法构造的超类，而它自身又是 rdf:List 的子类。lrmlmm:hasMember 属性是由 <hasAuthority> 等边所指示的各收集属性的超属性。收集元素的名称指示其成员的类型。可以使用收集元素之上的属性或头子元素为所有成员统一指派属性。例如，特定收集的成员类型可以用属性 @memberType 或子元素 <lrml:hasMemberType> 加以专门化。元数据收集在 LegalRuleML 文档中必须按规定顺序出现（见 5.16 节）。

与其他节点元素一样，收集可用 @key 属性标注，并通过 @keyref 加以引用，以实现收集的分布式定义。LegalRuleML 收集的语义是集合的语义，即无序且无重复。

5.9.2 递归元素模式

RuleML 语法使用递归元素，即可拥有同名后代的元素，来表示逻辑联结词与函数表达式固有的递归性质。LegalRuleML 引入了一些同样具有递归性的专门化逻辑联结词，如下：

- <lrml:Obligation>
- <lrml:Permission>
- <lrml:Prohibition>
- <lrml:Right>

为了通过模块化降低冗余，某些收集元素是递归的，如下：

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 49 页，共 92 页

===== [原文第 50 页] =====

- <lrml:Sources>
- <lrml:LegalSources>

类似地，用于高效构建情境关系的元素也是递归的，以便于模块化：

- <lrml:Association>

5.9.3 标记接口模式

标记接口模式在程序设计中用于标注实体。在 LegalRuleML 中，外部实体在许多情况下需要用本地标识符建立别名，随后该标识符可作为注释的主语或宾语被引用。在 LegalRuleML 中实现标记接口模式的语法由以下属性构成：

- @key
- @keyref
- @sameAs
- @refersTo
- @refID

5.10 专门化设计模式

5.10.1 有序子元素设计模式

在 RuleML 与 LegalRuleML 文档中，处理子 XML 元素的顺序（或无顺序）有三种不同情形：

1. 子元素的顺序具有语义意义。
在规范化序列化中，当某些子元素的顺序对父节点元素的语义有意义时，这些边上必须带有 index 属性，使顺序显式化。在紧凑序列化中，本会带有 index 属性的边元素被跳过，因此子元素在 XML 文档中的出现顺序即具有意义，因为它是顺序的唯一指示。该设计模式的例子包括 <lrml:SuborderList>，以及 <ruleml:Atom> 与 <ruleml:Expr> 的位置参数（<ruleml:arg>）子元素。
2. 子元素的顺序没有语义意义，但模式规定了元素类型的规范顺序。
这种情形适用于多数 LegalRuleML 元素，例如文档根 <lrml:LegalRuleML>，也适用于 RuleML 的规范化与紧凑序列化。
3. 子元素的顺序没有语义意义，且模式未规定规范顺序。
这种情形适用于 RuleML 的宽松或混合序列化，以及某些 LegalRuleML 元素内部，例如 <lrml:Sources>（它既允许嵌套的 <lrml:Sources> 收集，也允许收集成员 <lrml:Source>）与 <lrml:Association>。

5.10.2 叶边

LegalRuleML 引入了一种 RuleML 中不存在的语法模式——叶边元素。该模式的目的是降低 XML 文档的冗长度。叶边元素是必然为空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型不允许有内容，只允许有属性。这些元素必须至少具有一个属性，通常是 @keyref。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 50 页，共 92 页

===== [原文第 51 页] =====

5.10.3 分支边

在上一节中我们定义了叶边元素。分支边元素的定义与之类似：它是必然非空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型不允许缺少内容。

5.10.4 叶/分支边

叶/分支边元素是既不必为空、也不必非空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型具有可选内容。与叶边一样，该模式未在 RuleML 中使用。

5.10.5 槽设计模式

在 RuleML 中，槽设计模式用于原子公式与函数表达式中的带标签参数。标签称为"槽键"（slot key），参数称为"槽填充者"（slot filler）。允许在同一个原子或函数表达式中多次出现同一槽键。LegalRuleML 采纳 RuleML 中实现的槽设计模式来表达道义公式的性质。该设计模式源自框架语言，用于以"属性-值"对的形式存储关于某个框架的信息（例如 <lrml:Bearer>）。

5.11 CURIE、相对 IRI 与 xsd:ID 数据类型

LegalRuleML 采用多种语法形式为组件标注标识符以及引用这些或其他标识符。本节讨论基于 IRI 体系的语法形式，并与 RuleML 中采用的相应形式进行比较。在 RuleML 1.02 元素中，意在作为 IRI 的属性值可以不加缩写地表示，也可以使用 CURIE 语法（https://www.w3.org/TR/rdfa-syntax/）加以缩写。LegalRuleML 采纳了 RuleML 1.02 表达 IRI 的方式，并对其在 LegalRuleML 命名空间中的元素上作如下修改：

- CURIE 前缀（仅）由 <lrml:Prefix> 元素定义
- LegalRuleML 命名空间中元素上的 @key 值以数据类型 xsd:ID 表示，与 @xml:id 的值类型相同
- @keyref 值（仅）以 "#" 开头的"同文档"相对 IRI 表示

5.12 分布式语法

@key 与 @keyref 属性用于在 RuleML 与 LegalRuleML 两个命名空间中实现语法构造的分布式定义。@key 属性为语法构造提供本地标识符。具体而言，@key 属性（数据类型为 xs:ID）的值与 LegalRuleML 文档的基础 IRI（若根元素上存在 xml:base 属性则由其指定，否则依据 https://www.ietf.org/rfc/rfc3986.txt 确定）相连接，构成由 @key 属性的父节点元素所定义语法构造的 IRI。

@keyref 属性用于引用由 @key 属性定义的本地标识符。若 @keyref 属性的值不对应同一文档中的某个本地标识符，则构成语法错误。

当 @keyref 出现在一个既无属性也无内容的元素上时，它是对具有该本地标识符的语法构造的引用。当 @keyref 出现在一个拥有属性和/或内容的父元素上时，它引用一个新的语法构造，该构造以被引用的构造为基础，并由该父元素的属性和/或内容加以修改。这类元素在翻译为抽象语法时使用 lrmlmm:mergerOf 属性。

考虑到 @key 与 @keyref 属性同时出现在同一元素上的情形，这些引用构成一个有向图，该图必须无环；若该图有环，则构成语法错误。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 51 页，共 92 页
===== [原文第 52 页] =====

5.13 元模型精化

@type 属性用于通过引用外部资源来精化 LegalRuleML 元素的语义。任意元素上的 @type 属性在翻译为抽象语法时，成为一条以 rdf:type 为属性的 RDF 三元组。由此可以推断：该资源是一个 rdf:Class，而出现该属性的元素所定义的语法构造既是该类的一个实例，也是与该元素名称相对应的 LegalRuleML 元模型类的一个实例。注意，@type 属性在 RuleML 元素上具有相当不同的语义（见 http://wiki.ruleml.org/index.php/Glossary_of_Consumer_RuleML_1.02#.40type）。

5.14 注释——Comment 与 Paraphrase

注释节点元素 <lrml:Comment> 与 <lrml:Paraphrase> 可以包含任意良构的 XML。二者在语义上都是中性的——它们的存在与否及其内容对其父元素都没有语义影响。LegalRuleML 与 RuleML 命名空间中的所有分支节点元素，都可以选择性地拥有一个 <lrml:Comment> 子元素（紧凑序列化）或 <lrml:hasComment> 子元素（规范化序列化）。<lrml:Paraphrase> 元素仅限于 LegalRuleML 表达式的内容中使用。

5.15 标识符——@xml:id 与 @iri

@xml:id 属性在 LegalRuleML 命名空间中多数不可跳过的边元素上以及 RuleML 命名空间的所有元素上都是可选允许的。该属性的值提供一个不具有语义效果的语法标签。因此，在翻译为抽象语法时它会被忽略。

LegalRuleML 与 RuleML 命名空间中的若干元素可以包含 @iri 属性，其值可以是一个 IRI（而非相对 IRI 引用），或是一个在应用前缀映射后可展开为 IRI 的 CURIE。节点元素上的 @iri 属性对应于抽象语法中的 owl:sameAs 关系。

5.16 LegalRuleML 文档内元素的顺序

LegalRuleML XML 序列化的顶层元素大多分为四类，并遵循一个明确的规定性顺序，但某一特定类别内部各元素之间的顺序是任意的。下表展示了这一顺序。该列表使用 Relax NG 所采用的类正则表达式语法约定，其中星号（*）表示"零个或多个"元素，? 表示"零个或一个"元素，"," 表示有序序列，"&" 表示交错序列：

Comment*
& (Prefix*,
(LegalReferences
| LegalSources
| References
| Sources
| Times
| TemporalCharacteristics
| Agents
| Figures
| Roles
| Authorities
| Jurisdictions)*,
Associations*,
(Alternatives | Context | Statements)*)

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 52 页，共 92 页

===== [原文第 53 页] =====

第一类元素是 Prefix。
第二类元素是元数据元素（LegalReferences、LegalSources、References、Sources、Times、TemporalCharacteristics、Agents、Figures、Roles、Authorities 与 Jurisdictions）。
第三类元素是关联（Associations）。
第四类元素是与陈述相关的（Alternatives、Context、Statements）。
多个 Comment 元素可以出现在该序列中的任意位置。

5.17 Relax NG 模式设计

5.17.1 模块

LegalRuleML 语法的规范性定义由以 Relax NG 紧凑（RNC）语法书写的模块化 Relax NG 模式提供。

这些 Relax NG 模式模块采用"变色龙"（chameleon）风格书写（见 http://books.xmlschemata.org/relaxng/relax-CHP-11-SECT-5.html），不指定目标命名空间，以最大化重用的潜力。

LegalRuleML 模块遵循为 RuleML 1.0 Relax NG 模式开发、并再次运用于 RuleML 1.01 与 1.02 版本的单调设计模式 [4]，以便与被包含的 RuleML 模块获得最佳兼容性。

该设计模式的基础是以某种方式限制 Relax NG 语法，从而在模式模块混合在一起时保证单调性。也就是说，由另一语言的模块子集所定义的语言将是该语言的子语言。

5.17.2 套件与驱动模式

细粒度的 Relax NG 模块通过可重用的模块"套件"被组装成驱动模式，如下所述。

5.17.2.1 核心套件

LegalRuleML 核心套件定义 LegalRuleML 模式（RuleML 模块之外）的本质特性。被认为处于"核心"层级的模块套件有两个，如下：

- "relaxng/suites/core.rnc"，主核心套件；
- "relaxng/suites/core-basic.rnc"，基本核心套件。

基本核心套件是主核心套件中模块的一个子集，仅排除了前缀（prefix）模块。

5.17.2.2 基本套件、紧凑套件与规范套件

有三个模块套件在核心套件的基础上进行扩展，以纳入序列化方面的内容：

- "relaxng/suites/basic.rnc"，基本套件，扩展基本核心套件以纳入条纹跳过（stripe-skipping）模块。
- "relaxng/suites/compact.rnc"，紧凑序列化套件，扩展主核心套件以纳入 "stripe_skipping" 模块。
- "relaxng/suites/normal.rnc"，规范化序列化套件，扩展主核心套件以纳入 "stripe_optional" 模块。

5.17.2.3 LegalRuleML 驱动模式

被直接用于校验或生成其他制品的 Relax NG 模式称为"驱动模式"（drivers）。按用途分为三组，如下：

- 校验驱动模式旨在被直接用于校验 LegalRuleML 实例。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 53 页，共 92 页

===== [原文第 54 页] =====

- "relaxng/lrml-basic.rnc" 可用于校验基本方言的 LegalRuleML 实例。该驱动模式用序列化模块以及 RuleML 语法基本版本的 Relax NG 模式模块来扩展基本套件。
- "relaxng/lrml-compact.rnc" 可用于校验紧凑序列化的 LegalRuleML 实例。
- "relaxng/lrml-normal.rnc" 可用于校验规范化序列化的 LegalRuleML 实例。
- XSD 转换驱动模式仅旨在用于生成相应的 XSD 模式，如 5.18 节"XSD 模式推导"所述。
- "generation/lrml4xsd-basic.rnc" 是用于生成 XSD 基本方言模式 "xsd-schema/basic/lrml-basic.xsd" 及其 RuleML 命名空间伴随模式 "xsd-schema/basic/ruleml.xsd" 的源。
- "generation/lrml4xsd-compact.rnc" 是用于生成 XSD 紧凑序列化模式 "xsd-schema/compact/lrml-compact.xsd" 及其 RuleML 命名空间伴随模式 "xsd-schema/compact/ruleml.xsd" 的源。
- "generation/lrml4xsd-normal.rnc" 是用于生成 XSD 规范化序列化模式 lrml-normal.xsd 及其 RuleML 命名空间伴随模式 "xsd-schema/normal/ruleml.xsd" 的源。
- "generation/lrml4xsd-normal.rnc" 是用于生成基本方言简化模式 "simplified/lrml-basic4simp.rnc" 的源。
- "generation/drivers4simp/lrml-compact4simp.rnc" 是用于生成紧凑序列化简化模式 "simplified/lrml-compact4simp.rnc" 的源。
- "generation/drivers4simp/lrml-normal4simp.rnc" 是用于生成规范化序列化简化模式 "simplified/lrml-normal4simp.rnc" 的源。

5.18 XSD 模式推导

5.18.1 XSD 转换驱动模式

为了完成从 Relax NG 到 XSD 的自动转换，构造了 XSD 转换驱动模式（generation/lrml4xsd-basic.rnc、generation/lrml4xsd-compact.rnc 与 generation/lrml4xsd-normal.rnc）。这些模式与规范性 Relax NG 模式仅在以下几个方面不同：

- 纳入了另一个不同的模块（generation/modules/time4xsd_module.rnc），把 <ruleml:Time> 之内 <ruleml:Data> 的内容类型定义为 xsd:dateTime、xsd:date 或 xsd:duration，并省略了 @xsi:type 属性的显式实现，因为该属性在 XSD 模式中已得到固有实现。
- 纳入了另一个不同的模块（generation/modules/stripe_required_4xsd_module.rnc），用一种恰好可在 XSD 中表达的宽松模式来定义叶/分支类型的边元素。
- 纳入了经修改、适合转换为 XSD 的 RuleML 模式。

5.18.2 使用 Trang 进行转换

使用 Trang 软件（https://code.google.com/p/jing-trang/downloads/detail?name=trang-20091111.zip）将 Relax NG 模式转换为 XSD，并选择了禁用抽象元素以及对 xs:anyType 类型元素进行宽松处理的选项。

5.18.3 用 XSLT 进行后处理

由于 Relax NG 与 XSD 模式语言在表达力上的差异，以及用于完成转换的 Trang 软件的特殊性，需要对生成的 XSD 做一些后处理，才能得到能够适当逼近原 Relax NG 模式的有效 XSD 模式。后处理视情况分别通过 XSLT 转换 generation/xslt-xsd/basic-rnc2xsd.xslt、generation/xslt-xsd/compact-rnc2xsd.xslt 与 generation/xslt-xsd/normal-rnc2xsd.xslt 完成。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 54 页，共 92 页

===== [原文第 55 页] =====

这些 XSLT 转换会消除重复的 include 语句与未使用的定义，把具有通配符内容的元素定义修正为在 XSD 中取 xs:anyType（<ruleml:Data>、<lrml:Comment>、<lrml:Paraphrase>），修正带有必需 @index 属性的元素的定义，并把 @key 与 @refersTo 属性的数据类型设置为 xs:ID。

5.19 Relax NG 模式与 XSD 模式之间的差异

5.19.1 @xsi:type

XSD 模式不具备约束 @xsi:type 属性出现的能力（如 http://www.w3.org/TR/xmlschema-1/#no-xsi 所述），也不能更改 XSD 模式内建的该属性定义（https://www.w3.org/2001/XMLSchema.xsd）。因此，若要 XSD 有效，任何 @xsi:type 属性的值都必须对应某个预定义类型（例如 xsd:string）或模式中的某个用户自定义类型，例如 RuleML 的复杂类型 ruleml:integer——它允许在 <ruleml:Data> 元素上带有属性（例如 @key），同时仍把内容约束为 xsd:integer 类型。此外，XSD 校验要求出现 @xsi:type 属性的元素，其属性与内容必须符合该指定类型定义。

Relax NG 有意将 @xsi:type 属性当作与其他任何属性一样对待，因此必须显式实现。无法在 Relax NG 中以与其在 XSD 模式中的本性等价的方式实现 @xsi:type 属性。

RuleML 在 <ruleml:Data> 元素上使用 @xsi:type 属性来管理数据类型。RuleML 的 Relax NG 模式在 <ruleml:Data> 上实现了受限形式的 @xsi:type 属性，即只允许某些类型。具体而言，允许 XSD 数据类型，并且实现了 RuleML 命名空间中的用户自定义数据类型，这些类型允许在 <ruleml:Data> 元素上除了按某个特定 XSD 数据类型的简单内容之外还带有属性。除此之外，RuleML 不允许在 RuleML 命名空间的元素上使用 @xsi:type，这一约束由规范性 Relax NG 模式强制执行。

LegalRuleML 没有引入任何适合使用 @xsi:type 的额外元素，并且确实允许带有 @xsi:type 属性的嵌入 <ruleML:Data> 通过导入相应的 Relax NG 模式模块而由 LegalRuleML Relax NG 模式校验。此外，LegalRuleML 为在时间特性中使用而派生了一个受限的 <ruleml:Data> 元素。XSD 模式默认完全支持这种 @xsi:type 的用法，但 XSD 模式无法表达针对 @xsi:type 属性其他用法的约束，因此在这一点上相对 Relax NG 模式较为宽松。

5.19.2 @xsi:schemaLocation

与 xsi 命名空间中的其他属性一样，XSD 模式既不能约束 @xsi:schemaLocation 属性的出现，也不能更改 XSD 模式（https://www.w3.org/2001/XMLSchema.xsd）内建的该属性定义。

Relax NG 将 @xsi:schemaLocation 当作与其他任何属性一样对待。RuleML 在 Relax NG 模式中实现了 @xsi:schemaLocation 属性，并允许它出现在任何元素上。

对 LegalRuleML 而言，可跳过边上 @xsi:schemaLocation 属性的出现会在目标 #7 方面造成问题，因为在紧凑化过程中该属性会随边标签一同被删除，导致无法重建。由于除了 LegalRuleML 文档的根元素之外，@xsi:schemaLocation 属性在任何其他元素上似乎都没有任何用例，因此 LegalRuleML Relax NG 模式以这种受限方式实现 @xsi:schemaLocation 属性，并且在 RuleML 命名空间元素上实现 @xsi:schemaLocation 属性的 RuleML 模块未被纳入 LegalRuleML Relax NG 驱动模式。这是牺牲目标 #4 以成全目标 #7。

因此，在这一点上 Relax NG 模式比 XSD 模式更严格。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 55 页，共 92 页

===== [原文第 56 页] =====

5.19.3 @xsi:nil 与 @xsi:noNamespaceSchemaLocation

同样，XSD 模式允许 @xsi:nil 与 @xsi:noNamespaceSchemaLocation 属性出现在任何地方。在 LegalRuleML 与 RuleML 中，这些属性都未在 Relax NG 模式中定义，因此在满足 Relax NG 一致性准则的实例中的任何地方都不被允许。再一次，在这一点上 Relax NG 模式比 XSD 模式更严格。

5.19.4 @xml:base

xml 命名空间中的属性在 XSD 与 Relax NG 模式中都没有内建定义，因此若要使用就必须显式定义。

在 RuleML 中，@xml:base 属性只能出现在 <ruleml:Data> 元素上，在那里它可用于解析作为相对 IRI 的数据值。

在 LegalRuleML 中，@xml:base 属性还被允许出现在文档根元素 <lrml:LegalRuleML> 上。

Relax NG 与 XSD 模式对此的表述是等价的。

5.19.5 @xml:id

在原始 RuleML 语法中，@xml:id 属性被允许出现在任何元素上，尽管当它与 @xsi:type 属性同时出现在 <ruleml:Data> 元素上时存在一项兼容性要求。

如果 @xml:id 出现在可跳过边上，这会在目标 #7 方面造成问题，因为该信息在紧凑化时会丢失。

在 LegalRuleML 中，通过 LegalRuleML Relax NG 模式，不允许在 lrml 命名空间的可跳过边上出现 @xml:id 或任何其他属性。

为了尽可能充分地满足目标 #7，同时在一定程度上牺牲目标 #8，嵌入在 LegalRuleML 文档中的可跳过 RuleML 边上不允许使用 @xml:id 属性。这一点在 Relax NG 与 XSD 模式中都通过在转换为 XSD 之前重定义被导入的 RuleML Relax NG 模块来实现。

另一个单独的问题涉及在一个文档内强制 @xml:id 值的唯一性。XSD 模式部分地实现了这一点。由于通配符模式带来的一些干扰，在 RELAX NG 模式中完全无法强制这一点，这是一个已知问题（https://github.com/relaxng/jing-trang/issues/178）。这意味着在这一点上 XSD 模式必然比 RELAX NG 模式更严格。

5.19.6 @key/@keyref

在原始 RuleML 语法中，key 与 keyref 属性被允许出现在所有元素上，包括可跳过边。由于 @key 采用 IRI（或 CURIE）数据类型而非 xsd:ID 数据类型，它与 @xml:id 属性并不互斥，因此二者被允许出现在同一元素上。与上面讨论的 @xml:id 一样，这会在目标 #7 方面造成问题。这仅仅是 RuleML 命名空间中可跳过边上的问题。在 RuleML 中，什么算"可跳过"在一定程度上随表达力而变。在某些语言中 <ruleml:if> 与 <ruleml:then> 边是可跳过的，在另一些语言中则不然。在 LegalRuleML 中，<ruleml:Rule> 或 <ruleml:Implies> 元素之内的 <ruleml:if> 与 <ruleml:then> 边是不可跳过的。

为了尽可能充分地满足目标 #7，同时在一定程度上牺牲目标 #8，嵌入在 LegalRuleML 文档中的可跳过 RuleML 边上不允许使用 @key 属性。这一点在 RELAX NG 与 XSD 模式中都通过在转换为 XSD 之前重定义被导入的 RuleML RELAX NG 模块来实现。

如第 5.16.5 项所述，LegalRuleML 元素上 @key 的 xsd:ID 数据类型由 XSD 而非 RELAX NG 模式强制执行。这对 @key 属性施加了唯一性要求，但仅仅是相对于其他具有 xsd:ID 数据类型的属性而言，这不包括 RuleML 元素上的 @key，但确实包括 @xml:id 属性。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 56 页，共 92 页

===== [原文第 57 页] =====

5.19.7 文档根元素

LegalRuleML RELAX NG 模式强制要求根元素为 lrml:LegalRuleML。这一要求未在 XSD 模式中强制执行，尽管通过对定义进行重构可以做到。困难在于：在 XSD 模式中任何在全局层级定义的元素都被允许作为根元素。要把 XSD 模式限制为只有 LegalRuleML 元素可作为根，所有元素定义都必须被包含在 LegalRuleML 元素的定义之内。为了增强 XSD 模式的可读性，该要求因此仅由 RELAX NG 模式强制执行。

5.19.8 叶/分支类型的边

这种类型的边仅出现在 LegalRuleML 命名空间中，可以选择性地拥有一个子元素，也可以选择性地拥有属性。当存在子元素时，边上的属性通常没有意义，唯一的例外是 @xml:id，它仅仅用于为边加标签。当转换为抽象语法的基于 RDF 的表示时，@key 与 @keyref 属性会被忽略，而 @xml:id 属性会被保留。因此，如果一个文档先经 XSLT 解析为抽象语法，再序列化回 XML 语法，那么（无意义的）@key 与 @keyref 属性就会丢失。理想的解决方案是禁止在这种类型的边元素上使用 @key 与 @keyref 属性。

遗憾的是，无法构造一个 XSD 1.0 模式，使得元素仅在无子元素时才允许有属性。但用 RELAX NG、Schematron 或 XSD 1.1 可以做到。另外，删除这类（无意义的）属性用 XSLT 很容易完成，因此可以为这一约束构造一个校验性 XSLT 转换。

RELAX NG 模式主驱动模式（relaxng/lrml-compact.rnc 与 relaxng/lrml-normal.rnc）在叶/分支类型的边上实现属性与内容之间的选择（异或）。这有利于目标 #3 以及清晰性，代价是 Relax NG 与 XSD 模式之间多出一处偏差。用于转换为 XSD 的 Relax NG 驱动模式（generation/lrml4xsd-compact.rnc 与 generation/lrml4xsd-normal.rnc）将叶/分支类型边的属性与内容实现为" inclusive or"（相容或），这样转换器就不需要做近似处理。

有一个校验器 XSLT（xslt/lrml-xml/validator/lrml_validator-leaf-branch.xslt），它会从 LegalRuleML 文档中剥除这些属性，并利用 xsl:message 能力在输入中存在这类属性时告知用户。

5.20 前缀映射 XSLT 转换

许多 RuleML 与 LegalRuleML 属性的值应当被当作 CURIE 处理。也就是说，它们应当根据由 <lrml:Prefix> 元素定义的前缀映射求值为 IRI。

位于 xslt/lrml-xml/normalizer/lrml_normal_canonicalizer.xslt 的 XSLT 除完成其他一些修改外，还执行 CURIE 求值，作为应用生成 RDF 的解析 XSLT（xslt/lrml-rdf/triplifyMerger-ids.xsl）之前的准备工作。

这一求值也适用于 <lrml:Reference> 与 <lrml:LegalReference> 之内 @refID 的值，后者未被约束为 IRI 或 CURIE。前缀映射（也称为 @refID）的数据类型选择 xs:string 使这种用法成为可能，从而允许在 <lrml:Reference> 与 <lrml:LegalReference> 中使用类 CURIE 缩写，如 examples/compactified/ex1-curies-compact.lrml 中对 Akoma Ntoso 标识符的示例所示。

5.21 校验性 XSLT 转换

对第 5.18 节第 1 点附加约束的一致性，可以通过应用 XSLT 转换 xslt/lrml-xml/normalizer/lrml_prefix_evaluation.xslt 并校验其输出来检查。该转换保持抽象语法不变。对第 5.18 节第 2 点附加约束的一致性，可以通过 XSLT 转换 xslt/lrml-xml/validator/lrml_validator-sequential-indexing.xslt 来检查。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 57 页，共 92 页

===== [原文第 58 页] =====

当该转换在 xslt/lrml-xml/validator/lrml_validator-sequential-indexing.xslt 转换之后应用时，它保持抽象语法不变。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 58 页，共 92 页
===== [原文第 59 页] =====

6 综合示例（非规范性）

6.1 澳大利亚《2009 年国家消费者信贷保护法》（2009 年第 134 号法案）第 29 条

本节通过建模澳大利亚《2009 年国家消费者信贷保护法》（"National Consumer Credit Protection Act 2009"，2009 年第 134 号法案）第 29 条的一个片段来示例 LegalRuleML 的用法。该片段题为"禁止在没有许可证的情况下从事信贷活动"，其内容为：

一个人如果未持有授权其从事该信贷活动的许可证，则不得从事信贷活动。民事处罚：2,000 个处罚单位。[……] 刑事处罚：200 个处罚单位，或 2 年监禁，或二者并处。

在这条规范中，我们看到各项处罚被表述为单独的陈述。因此，刻画这一结构的最佳方式是为它们使用 <Penalty> 元素。其中既有以"……不得……"（'...must not...'）表述的禁止性一般陈述，也有在某些情形下被蕴涵的许可陈述。这里蕴涵了一个偏好顺序：一般陈述优先于特定情形。我们将这些陈述释义如下：

一个人被禁止从事信贷活动。
一个人如果持有许可证，则被允许从事信贷活动。

基于上述观察与释义，我们可以用下列规则（及辅助陈述）为该规范建模：

ps1: Person(x) => [FORB]EngageCreditActivity(x)
ps2: HasLicence(x) => [PERM]EngageCreditActivity(x)
ps2 > ps1
pen1: [OBL] PayCivilUnits(x,2000)
pen2:
[OBL] PayCriminalUnits(x,200)
[OBL] Imprisonment(x,2y),
[OBL] PayPenaltyUnitsPlusImprisonment(x,200,2y)
rep1: [Violation]ps1, pen1
rep2: [Violation]ps1, pen2

该规范可以表示为如下 LegalRuleML（脚注 38：examples/compactified/ex5-section29new-compact.lrml）：

<lrml:LegalSources>
<lrml:LegalSource key="ls1"
sameAs="http://www.comlaw.gov.au/Details/C2009A00134/Html/Text#param43"/>
</lrml:LegalSources>

上面的块用于声明法律条款的来源，并为其指定一个可供引用的键。一个 Associations 块将法律条款与为它们建模的规则（及其他陈述）关联起来：

<lrml:Context key="psInfo1">
<lrml:appliesAssociations>
<lrml:Associations>
<lrml:Association>
<lrml:appliesSource keyref="#ls1/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps2"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 59 页，共 92 页

===== [原文第 60 页] =====

<lrml:toTarget keyref="#pen1"/>
<lrml:toTarget keyref="#pen2"/>
</lrml:Association>
</lrml:Associations>
</lrml:appliesAssociations>
</lrml:Context>

在本例中，键 ls1 所指的规范由一组陈述建模，即 ps1、ps2、pen1、pen2、rep1 与 rep2。表示陈述 ps1、pen2、rep1 与 rep2 的 LegalRuleML 陈述由下面代码给出：

<lrml:Statements key="textblock1">
<lrml:hasQualification>
<lrml:Override over="#ps2" under="#ps1"/>
</lrml:hasQualification>
<lrml:PrescriptiveStatement key="ps1">
<ruleml:Rule key=":rule1" closure="universal">
<lrml:hasStrength>
<lrml:DefeasibleStrength key="str1" iri="&defeasible-
ontology;#defeasible1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":person"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<lrml:SuborderList>
<lrml:Prohibition>
<ruleml:Atom>
<ruleml:Rel iri=":engageCreditActivity"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:Atom>
</lrml:Prohibition>
</lrml:SuborderList>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>
<lrml:PenaltyStatement key="pen2">
<lrml:SuborderList>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":payPenalUnits"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>200</ruleml:Ind>
</ruleml:Atom>
</lrml:Obligation>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":imprisonment"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>2 years</ruleml:Ind>
</ruleml:Atom>
</lrml:Obligation>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":payPenalUnitPlusImprisonment"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>200</ruleml:Ind>
<ruleml:Ind>2 years</ruleml:Ind>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 60 页，共 92 页

===== [原文第 61 页] =====

</ruleml:Atom>
</lrml:Obligation>
</lrml:SuborderList>
</lrml:PenaltyStatement>
<lrml:ReparationStatement key="rep1">
<lrml:Reparation key="assoc1">
<lrml:appliesPenalty keyref="#pen1"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>
<lrml:ReparationStatement key="rep2">
<lrml:Reparation keyref="#assoc1">
<lrml:appliesPenalty keyref="#pen2"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>
</lrml:Statements>

6.2 博洛尼亚法院伊莫拉分庭 18/96 号判决

本节考察一个案例（取自意大利法律体系与判例法，最初在 [23] 中讨论），其中对一条规范存在多种（备选的）解释。我们展示用 LegalRuleML 对该案例及各解释的可能形式化。该案例基于对第 379/1990 号法律第 1 条第 2 款的争议。该条款的内容是：

第 1 款所述的津贴，应按自由职业者在申请年度之前第二年中赚取并申报纳税的收入的十二分之五的 80% 支付。

博洛尼亚法院伊莫拉分庭 18/96 号判决涉及对短语"……赚取并申报纳税的收入……"中连词的解释。

法律的一个根本且无可争议的事实是它与自然语言的紧密联系；具体而言，对文本条款的解释应当是该条款文本所传达的通常意义，同时考虑该条款所在法案中的语境以及该法案背后的目的或对象。例如，在意大利法律体系中，这一联系由《意大利民法典》前言（Preleggi）第 12 条规定，其内容是：

在适用法律时，解释者不得赋予法律不同于由词语的恰当含义及其联系、以及立法者意图所昭示之意义的含义。

据此，第 379/1990 号法律第 1 条第 2 款上述规范的字面解释由以下规则给出：

(earned ($income, $year-2)  reported ($income, $year-2))=>[OBL
auxiliary=%freelancer, bearer=%employer] paybenefit (f($income),$year) (1)

谓词 earned 与 reported 的论元是自由职业者在第二个论元所指示年份（year-2）赚取/申报的收入 $income。paybenefit 与此类似，其中函数 f 依据收入的值编码津贴值的计算。

然而，按照争议发生时有效的意大利税收立法，某一年获得的收入在其赚取年份的下一年申报纳税。因此，例如 1995 年赚取的收入在 1996 年申报。这一原理可表述为：

earned($income, $year) -> reported($income, $year + 1) (2)
reported($income, $year) -> earned($income, $year - 1) (3)

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 61 页，共 92 页

===== [原文第 62 页] =====

现在考虑对 (1) 式左侧的合取式应用罗素的确定性描述算子（⍳）所得到的常元 Amount。

Amount = ⍳x(earned($income, $year)  reported($income, $year)) (4)

问题在于，常元 Amount 没有所指（denotation），尽管 Amount 的解释有；也就是说，不存在在某同一年份既被赚取又被申报的收入"实体"。于是，(1) 中规则的左侧永远不成立，该规则永不触发，这与立法者的意图相悖。

基于该文本条款，可能有两种解释：在第一种解释中，时间表达式"申请年度之前第二年"指申请之前第二年赚取的收入；在第二种解释中，该时间表达式指申请之前第二年申报纳税的收入。例如，对于 1998 年的申请，第一种解释基于 1996 年赚取（并于 1997 年申报）的收入进行计算，而按第二种解释，津贴的值从 1996 年申报（并于 1995 年赚取）的收入出发计算。

因此，第一种解释，即本案中自由职业者提出的解释，可以形式化为规则

earned($income, $year -2) =>[OBL auxiliary=%freelancer, bearer=%employer]
paybenefit (f($income),$year) (5)

相反，第二种解释，即雇主提出的解释，可以表示为规则

法官的任务是裁定在适用该规范时应采用两种解释中的哪一种。在本案中，法官支持自由职业者提出的解释。我们已给出该规范的三种可能解释：字面解释（示例 1）、自由职业者的解释（示例 5）与雇主的解释（示例 6）。每种解释都被形式化为 LegalRuleML 片段。这三种陈述的形式化可以表示为规定性规则，在 LegalRuleML 中由 <lrml:PrescriptiveStatement> 块编码，每块包含一个 <ruleml:Rule> 模板。由于 LegalRuleML 构建在 RuleML 之上，我们可以重用 RuleML 的全部设施，特别是可以用 <ruleml:Expr> 与 <ruleml:Fun> 来编码应支付给自由职业者的津贴的计算。

reported($income, $year -2) )=>[OBL auxiliary=%freelancer, bearer=%employer]
paybenefit (f($income),$year) (6)

以下片段对应字面解释，即 (1)：

<lrml:PrescriptiveStatement key="literal">
<ruleml:Rule closure="universal" key=":literal-template">
<ruleml:if>
<ruleml:And>
<ruleml:Atom key=":atom-earned">
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr>
<ruleml:Fun iri=":subtract"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">2</ruleml:Data>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 62 页，共 92 页

===== [原文第 63 页] =====

</ruleml:Expr>
</ruleml:Atom>
<ruleml:Atom key=":atom-reported">
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr>
<ruleml:Fun iri=":subtract"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">2</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:And>
</ruleml:if>
<ruleml:then>
<lrml:Obligation key="obl-paybenefit">
<ruleml:slot>
<lrml:Bearer/>
<ruleml:Var>Employer</ruleml:Var>
</ruleml:slot>
<ruleml:slot>
<lrml:AuxiliaryParty/>
<ruleml:Var>Freelancer</ruleml:Var>
</ruleml:slot>
<ruleml:Atom>
<ruleml:Rel iri=":paybenefit"/>
<ruleml:Expr>
<ruleml:Fun iri=":80_percent_of_five-twelfths_of"/>
<ruleml:Var>income</ruleml:Var>
</ruleml:Expr>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</lrml:Obligation>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

下一个代码片段刻画自由职业者的解释，即 (5)。注意，在这个陈述内部，我们可以用 keyref 引用字面解释对应块中已定义的元素：

<lrml:PrescriptiveStatement key="freelancer">
<ruleml:Rule closure="universal" key=":freelancer-template">
<ruleml:if>
<ruleml:Atom keyref=":atom-earned"/>
</ruleml:if>
<ruleml:then>
<lrml:Obligation keyref="#obl-paybenefit"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

类似的考虑适用于下面刻画 (6)（即雇主解释）的块：

<lrml:PrescriptiveStatement key="employer">
<ruleml:Rule closure="universal" key=":employer-template">
<ruleml:if>
<ruleml:Atom keyref=":atom-reported"/>
</ruleml:if>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 63 页，共 92 页

===== [原文第 64 页] =====

<ruleml:then>
<lrml:Obligation keyref="#obl-paybenefit"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

下面的 LegalRuleML 构成性陈述表示 (2) 所表达的原理，即赚取的收入将在下一年申报。由于构成性陈述定义概念而不规定行为，其 <ruleml:Rule> 模板的结论不含道义算子：

<lrml:ConstitutiveStatement key="tax1">
<ruleml:Rule closure="universal">
<lrml:Paraphrase>If income is earned in some year, then it is reported
in the following year.
</lrml:Paraphrase>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom>
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr key=":year+1">
<ruleml:Fun iri=":add"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">1</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:ConstitutiveStatement>

类似地，下面的片段表示 (3) 所表达的原理，即申报的收入是在上一年赚取的：

<lrml:ConstitutiveStatement key="tax2">
<ruleml:Rule closure="universal">
<lrml:Paraphrase>If income is reported in some year, then it was
earned in the previous year.
</lrml:Paraphrase>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom>
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr key=":year-1">
<ruleml:Fun iri=":subtract"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 64 页，共 92 页

===== [原文第 65 页] =====

<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">1</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:ConstitutiveStatement>

在给出备选解释的诸种渲染以及三条构成性规则给出的谓词 earned 与 reported 之间的关系之后，我们必须指明它们是同一规范的形式化中互斥的方案。这可以通过下面的 Alternatives 块来实现，该块表示来自法律来源 #ls1 的各法律规范渲染的一个互斥收集。文本中未展示的、键为 #ls1 的 <lrml:LegalSource> 含有对规范实际文本的引用：

<lrml:Alternatives key="maternity-alts">
<lrml:Comment>
These alternatives are mutually incompatible formalizations of the same
legal source: keyref="#ls1".
</lrml:Comment>
<lrml:hasAlternative keyref="#literal"/>
<lrml:hasAlternative keyref="#freelancer"/>
<lrml:hasAlternative keyref="#employer"/>
</lrml:Alternatives>

一个 <lrml:Context> 块用于渲染一个关联的收集，例如把法律来源与其某个 LegalRuleML 陈述形式的渲染相关联，或者就备选方案对其他 Context 施加约束。下面的 Context 建立了一个约束：对于收集 #maternity-alts 中的各备选方案，每个 Context 至多可以选择其一。<Context> 的元数据，例如作者、来源、权威机构、时间与管辖属性，在一个位于 <Context> 之外、标识符为 asn-alts 的 <Association> 块中指定（文中未展示），并通过 @keyref 引用。类似地，其他 <Context> 块（文中同样未展示）给出了关于各陈述作者的元数据。这使我们能够确立各解释的溯源。

<lrml:Context key="maternity-alts-ctxt">
<lrml:appliesAssociations keyref="#asn-alts"/>
<lrml:appliesAlternatives keyref="#maternity-alts"/>
</lrml:Context>

在下面的片段中，选定了一个特定的备选方案——自由职业者提出的那个——从而由规则模板 :freelancer-template 生成相应的 <ruleml:Rule>：

<lrml:Context key="adjudication">
<lrml:appliesAssociation keyref="#asn-adjudication"/>
<lrml:inScope keyref="#freelancer"/>
</lrml:Context>

与第一个 <Context> 块不同，这个块包含一个 <lrml:inScope> 元素。这类 Context 渲染的是选取一个或多个陈述作为其解释范围的解释。当一个 Context 为呈现或推理而被处理时，法律规则由在范围内的陈述的 <ruleml:Rule> 模板生成，并被该 Context 的各关联加以注释并（可选地）在语义上修改。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 65 页，共 92 页

===== [原文第 66 页] =====

在本例中，外部关联 asn-adjudication 将该案裁决的元数据与规范的一个特定渲染，即渲染 freelancer——对应自由职业者提出并获法官确认的解释——链接起来（脚注 39：完整示例可从 examples/compactified/ex5-section29new-compact.lrml 获取）。

6.3 美国法典第 504 条

我们使用美国法典第 17 编第 504 条第 (c) 点关于版权侵权的一个片段，来展示 LegalRuleML 如何以优雅的方式对复杂法律规范建模。第 504 条在若干年间被修改过七次，但在我们的场景中只有三个版本相关：i) 1976 年 10 月 19 日生效的版本；ii) 1988 年 10 月 31 日生效的版本；iii) 1999 年 12 月 9 日生效并沿用至今的版本。原始版本为：

17 USC Sec. 504
(c) Statutory Damages（法定损害赔偿）。
(1) 除本款第 (2) 项规定外，版权所有者可在最终判决作出之前的任何时间，选择就诉讼所涉的全部侵权行为、就任何一件作品，收取法定损害赔偿金以代替实际损害赔偿与利润：就任何一件作品而言，任何一名侵权者可被单独追究责任，或任何两名及以上侵权者可被连带与个别追究责任，赔偿总额为法院认为公正的不低于 250 美元、不超过 10,000 美元的数额。就本款而言，汇编作品或演绎作品的各个部分构成一件作品。
(2) 在版权所有者履行了证明责任且法院认定侵权系故意实施的案件中，法院可酌情将法定损害赔偿金提高到不超过 50,000 美元的数额。在侵权者履行了证明责任且法院认定该侵权者并不知道、也没有理由知道其行为构成版权侵权的案件中，法院可酌情将法定损害赔偿金降低到不低于 100 美元的数额。

版权法通过一般性地禁止在无许可的情况下使用此类作品，并为一般性规定提供例外，来确立保护各类知识产权或作品的条件。这些条件可以用下面的规定性规则释义：

R1: if a piece of work is covered by copyright, then it is forbidden to use
it. (1)

（R1：如果一件作品受版权保护，则禁止使用它。(1)）

及其配套的构成性规则：

C1: an infringer is defined as somebody who used a piece of work when it was
forbidden to use it. (2)

（C1：侵权者被定义为在禁止使用一件作品时使用了该作品的人。(2)）

第 504 条的各条款现在可以释义如下：

- R2：如果版权所有者主张法定损害赔偿，则对侵权者的处罚是支付 250 美元至 10,000 美元之间的法定损害赔偿。
- R3：如果版权所有者履行了证明责任且侵权者故意侵犯版权，则对侵权者的处罚是支付 250 美元至 50,000 美元之间的法定损害赔偿。
- R4：如果侵权者履行了证明责任且侵权者并非故意侵权，则对侵权者的处罚是支付 100 美元至 10,000 美元之间的法定损害赔偿。
- 可反驳性：R4 > R3 > R2

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 66 页，共 92 页
===== [原文第 67 页] =====

随时间推移，处罚变化如下：

| **法定损害赔偿** | | | | |
|---|---|---|---|---|
| **规范实效区间** | **最低** | **最高** | **故意** | **非故意** |
| [1976-10-19, 1995-03-01[ | USD250 | USD10,000 | USD50,000 | USD100 |
| [1995-03-01, 2001-02-01[ | USD500 | USD20,000 | USD100,000 | USD200 |
| [2001-02-01, today[ | USD750 | USD30,000 | USD150,000 | USD200 |

表示第一种情形的规定性规则如下：

<lrml:PrescriptiveStatement key="ps2-tblock1">
<ruleml:Rule key=":rule2-tblock1" closure="universal">
<ruleml:if>
<ruleml:And>
<ruleml:Atom keyref=":rule0-ruleml-Atom1"/>
<ruleml:Atom key=":rule2-tblock1-ruleml-Atom1">
<ruleml:Rel
iri="glevo:claimStatutoryDamages"> claims statutory damages
</ruleml:Rel>
<ruleml:Var
type="lovo:copyrightOwner">X</ruleml:Var>
</ruleml:Atom>
</ruleml:And>
</ruleml:if>
<ruleml:then>
<lrml:Reparation keyref="#rep1-tblock1"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

<lrml:Reparation keyref="#rep1-tblock1"/> 是对下面代码片段的引用，该片段把与时间 tblock1 相关的 penalty1（keyref="#penalty1-tblock1"）与被违反的规定性规则 #ps1 连接起来：

<lrml:ReparationStatement>
<lrml:Reparation key="rep1-tblock1">
<lrml:appliesPenalty keyref="#penalty1-tblock1"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>

最后，处罚以下面的方式建模，用以表示制裁的区间：

<lrml:PenaltyStatement key="penalty1-tblock1">
<lrml:Obligation key="penalty1-tblock1-obl1">
<ruleml:slot>
<lrml:Bearer iri="deovo:oblBearer"/>
<ruleml:Var>Y</ruleml:Var>
</ruleml:slot>
<ruleml:slot>
<lrml:AuxiliaryParty
iri="deovo:auxParty"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:slot>
<ruleml:Atom key=":penalty1-tblock1-obl1-axm1">

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 67 页，共 92 页

===== [原文第 68 页] =====

<ruleml:Rel
iri="lovo:payStatutoryDamages"/>
<ruleml:slot>
<ruleml:Ind iri="lovo:payMin"/>
<ruleml:Ind>$250</ruleml:Ind>
</ruleml:slot>
<ruleml:slot>
<ruleml:Ind iri="lovo:payMax"/>
<ruleml:Ind>$10,000</ruleml:Ind>
</ruleml:slot>
</ruleml:Atom>
</lrml:Obligation>
</lrml:PenaltyStatement>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 68 页，共 92 页

===== [原文第 69 页] =====

7 一致性

#1 一个 XML 文件，若是一个根为 <lrml:LegalRuleML> 的良构 XML 文件，且相对于至少一个 LegalRuleML XML 模式有效，则它作为 LegalRuleML-XML 文件与 LegalRuleML 规范相符合：

1. 作为基本方言 XML 文件，它必须（MUST）相对于紧凑序列化基本方言的 LegalRuleML XSD 模式（xsd-schema/basic/lrml-basic.xsd）有效。
2. 作为紧凑 XML 文件
2.1. 该紧凑 XML 文件必须（MUST）相对于紧凑序列化的 LegalRuleML XSD 模式（xsd-schema/compact/lrml-compact.xsd）有效，或
2.2. 该紧凑 XML 文件必须（MUST）相对于紧凑序列化的 LegalRuleML RelaxNG 模式（relaxng/lrml-compact.rnc）有效，或
2.3. 该紧凑 XML 文件必须（MUST）相对于两个模式（xsd-schema/compact/lrml-compact.xsd 与 relaxng/lrml-compact.rnc）均有效。
3. 作为规范化 XML 文件
3.1. 该规范化 XML 文件必须（MUST）相对于规范化序列化的 LegalRuleML XSD 模式（xsd-schema/normal/lrml-normal.xsd）有效，或
3.2. 该规范化 XML 文件必须（MUST）相对于规范化序列化的 LegalRuleML RelaxNG 模式（relaxng/lrml-normal.rnc）有效，或
3.3. 该规范化 XML 文件必须（MUST）相对于两个模式（xsd-schema/normal/lrml-normal.xsd 与 relaxng/lrml-normal.rnc）均有效。

#2 以下针对 LegalRuleML-XML 文件的合规性条件既不由 Relax NG 也不由 XSD 模式强制执行：

1. 本节之下的每项一致性断言，必须（MUST）在原始文档与应用前缀映射之后的修改文档上都成立。
2. RuleML 收集边，即那些带 @index 属性的边，其 @index 的取值必须（MUST）与它们在兄弟收集边节点集中的位置一致。
3. 作为属性值出现的 IRI，无论最初以 IRI 还是以 CURIE 表达，都要求（REQUIRED）完全符合 [RFC 3987]。就 CURIE 而言，本限制适用于按前缀展开为 IRI 之后。
4. 在任一 LegalRuleML 文档中，LegalRuleML 与 RuleML 元素上 @key 的每次出现，其取值（删除 RuleML 元素上 @key 值的前导冒号之后）必须（MUST）在该文档内唯一。
5. 在 LegalRuleML RDF 抽象语法表示中，其属性对应于具体语法中可跳过边的那些三元组，不得（MUST NOT）以 @rdf:id 进行具体化。

#3. RDF 图必须（MUST）被这样一个图 RDFS-蕴涵 [1]：该图是把规范性……XSLT 应用于规范性 LegalRuleML XSLT（xslt/lrml-rdf/triplifyMerger-ids.xsl）、再应用于作为该 LegalRuleML 文档之 manifested 实例的某个 LegalRuleML-XML 文件所将得到的图。（译注：本条原文表述即含省略号与语病，此处按原文直译。）

#4 一个实现若能处理分别满足条件 #1.1 或 #1.2 或 #1.3 以及 #2 的基本方言或规范化或紧凑 LegalRuleML-XML 文件，并可选地处理满足条件 #3 的 RDF 文件，则该实现与 LegalRuleML 规范相符合。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 69 页，共 92 页

===== [原文第 70 页] =====

8 参考书目

（译注：以下参考文献条目按翻译风格指南整体保留英文原文。）

1. Alchourrón, C.E., Bulygin, E.: Permission and permissive norms. In: Krawietz, W., Scheskey, H.,
Winkler, G., and Schramm, A. (eds.) Theorie der Normen. pp. 349–371. Duncker & Humblot, Berlin 1984.
2. Antoniou, G.: Defeasible logic with dynamic priorities. International Journal of Intelligent Systems.
19, 5, 463–472 (2004). {http://onlinelibrary.wiley.com/doi/10.1002/int.20008/full}
3. Antoniou, G., Billington, D., Governatori, G., Maher, M.J.: Representation Results for Defeasible
Logic. ACM Transactions on Computational Logic. 2, 2, 255–287 (2001).
{http://dx.doi.org/10.1145/371316.371517}
4. Athan, Tara, and Harold Boley. 2011. "Design and Implementation of Highly Modular Schemas for
XML: Customization of RuleML in Relax NG." In Rule - Based Modeling and Computing on the Semantic
Web, edited by Frank Olken, Monica Palmirani, and Davide Sottara, 7018:17–32. Lecture Notes in
Computer Science. Springer Berlin Heidelberg. {http://dx.doi.org/10.1007/978-3-642-24908-2_9}.
5. Athan, T., Governatori, G., Palmirani, M., Paschke, A., Wyner, A.Z.: Legal Interpretations in
LegalRuleML. In: Villata, S., Peroni, S., and Palmirani, M. (eds.) SW4LAW 2014. CEUR 1296. CEUR-
WS.org 2014. {http://ceur-ws.org/Vol-1296/paper2.pdf}
6. Bench-Capon, T.J.M. et al.: A history of AI and Law in 50 papers: 25 years of the international
conference on AI and Law. Artificial Intelligence and Law. 20, 3, 215–319 (2012).
{http://doi.org/10.1007/s10506-012-9131-x}
7. Bench-Capon, T.J.M., Coenen, F.P.: Isomorphism and Legal Knowledge Based Systems. Artificial
Intelligence and Law. 1, 1, 65–86 (1992). {http://doi.org/10.1007/BF00118479}
8. Benjamins, V.R., Casanovas, P., Breuker, J., Gangemi, A.: Law and the Semantic Web. an
Introduction in Law and the Semantic Web: Legal Ontologies, Methodologies, Legal Information Retrieval
and Applications. Springer (2005). {http://doi.org/10.1007/978-3-540-32253-5_1}
9. Berners-Lee, T.: Long Live the Web: A Call for Continued Open Standards and Neutrality.
Scientific American. 22 November, 1–6 (2010). {https://www.scientificamerican.com/article/long-live-the-
web/}
10. Boer, A., Winkels, R., Vitali, F.: MetaLex XML and the Legal Knowledge Interchange Format. In:
Casanovas, P., Sartor, G., Casellas, N., and Rubino, R. (eds.) Computable Models of the Law,
Languages, Dialogues, Games, Ontologies. LNCS 4884. pp. 21–41. Springer 2008.
{http://doi.org/10.1007/978-3-540-85569-9_2}
11. Breuker, J., Boer, A., Hoekstra, R., van den Berg, K.: Developing Content for LKIF: Ontologies and
Frameworks for Legal Reasoning. In: van Engers, T.M. (ed.) JURIX 2006. pp. 169–174. IOS Press 2006.
12. Dattolo, A., Di Iorio, A., Duca, S., Feliziani, A.A., Vitali, F.: Structural Patterns for Descriptive
Documents. In: Baresi, L., Fraternali, P., and Houben, G.-J. (eds.) ICWE 2007. LNCS 4607. pp. 421–426.
Springer 2007. {http://doi.org/10.1007/978-3-540-73597-7_35}
13. de Saussure, F.: Cours de Linguistique Générale. Payot (1916).
14. Dworkin, R.: The Model of Rules I. Taking Rights Seriously. Harvard University Presss 1977.
15. Francesconi, E., Montemagni, S., Peters, W., Tiscornia, D.: Semantic processing of legal texts:
Where the language of law meets the law of language. Springer (2010). {http://doi.org/10.1007/978-3-
642-12837-0}
16. Gordon, T.F.: Constructing Legal Arguments with Rules in the Legal Knowledge Interchange
Format (LKIF). In: Casanovas, P., Casellas, N., Rubino, R., and Sartor, G. (eds.) Computable Models of
the Law, Languages, Dialogues, Games, Ontologies. LNCS 4884. pp. 162–184. Springer 2008.
{http://doi.org/10.1007/978-3-540-85569-9_11}
17. Gordon, T.F.: The Pleadings Game; An Artificial Intelligence Model of Procedural Justice. Springer
(1995).
18. Gordon, T.F., Governatori, G., Rotolo, A.: Rules and Norms: Requirements for Rule Interchange
Languages in the Legal Domain. In: Governatori, G., Hall, J., and Paschke, A. (eds.) RuleML 2009. LNCS
58. pp. 282–296. Springer 2009. {http://doi.org/10.1007/978-3-642-04985-9_26}
19. Gordon, T.F., Prakken, H., Walton, D.N.: The Carneades model of argument and burden of proof.
Artificial Intelligence. 171, 875–896 (2007). {https://doi.org/10.1016/j.artint.2007.04.010}
20. Governatori, G.: Business Process Compliance: An Abstract Normative Framework. IT -
Information Technology. 55, 6, 231–238 (2013). {https://doi.org/10.1515/itit.2013.2003}
21. Governatori, G.: On the Relationship between Carneades and Defeasible Logic. In: van Engers,
T.M. (ed.) ICAIL 2011. ACM Press 2011.

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 70 页，共 92 页

===== [原文第 71 页] =====

22. Governatori, G.: Representing business contracts in RuleML. International Journal of Cooperative
Information Systems. 14, 2-3, 181–216 (2005). {http://dx.doi.org/10.1142/S0218843005001092}
23. Governatori, G.: Un modello formale per il ragionamento giuridico. University of Bologna (1997).
24. Governatori, G., Olivieri, F., Rotolo, A., Scannapieco, S.: Computing Strong and Weak
Permissions in Defeasible Logic. Journal of Philosophical Logic. 42, 6, 799–829 (2013).
{http://www.jstor.org/stable/42001261}
25. Governatori, G., Rotolo, A.: Logic of Violations: A Gentzen System for Reasoning with Contrary-
To-Duty Obligations. Australasian Journal of Logic. 4, 193–215 (2006).
{https://ojs.victoria.ac.nz/ajl/article/download/1780/1631}
26. Governatori, G., Rotolo, A., Sartor, G.: Temporalised Normative Positions in Defeasible Logic. In:
Sartor, G. (ed.) ICAIL 2005. 2. pp. 25–34. ACM Press 2005.
27. Hart, H.L.A.: The Concept of Law, 2nd ed. Clarendon Press (1994).
28. Herrestad, H., Krogh, C.: Obligations Directed from Bearers to Counterparts. In: McCarty, L.T.
(ed.) ICAIL 1995. pp. 210–218. ACM Press 1995.
29. Lappin, S. ed: The Handbook of Contemporary Semantic Theory. Blackwell Publishers (1997).
30. Lupo, C. et al.: General XML format(s) for legal sources - Estrella European Project IST-2004-
027655. (2007).
31. Nute, D.: Handbook of Logic in Artificial Intelligence and Logic Programming. 3. pp. 353–395.
Oxford University Press 1994.
32. Palmirani, M., Contissa, G., Rubino, R.: Fill the Gap in the Legal Knowledge Modelling. In:
Governatori, G., Hall, J., and Paschke, A. (eds.) RuleML 2009. LNCS 5858. pp. 305–314. Springer 2009.
{https://doi.org/10.1007/978-3-642-04985-9_28}
33. Prakken, H., Sartor, G.: A Dialectical Model of Assessing Conflicting Argument in Legal
Reasoning. Artificial Intelligence and Law. 4, 3-4, 331–368 (1996).
34. Prakken, H., Sartor, G.: Argument-Based Extended Logic Programming with Defeasible Priorities.
Journal of Applied Non-Classical Logics. 7, 1, (1997).
35. Raz, J.: Between authority and interpretation: on the theory of law and practical reason. Oxford
University Press (2009). {https://doi.org/10.1093/acprof:oso/9780199562688.001.0001}
36. Sartor, G.: Legal concepts as inferential nodes and ontological categories. Artificial Intelligence
and Law. 17, 3, 217–251 (2009). {https://doi.org/10.10071/s10506-009-9079-7}
37. Sartor, G.: Legal Reasoning: A Cognitive Approach to the Law. Springer (2005).
38. Scalia, A., Garner, B.A.: Reading Law: The Interpretation of Legal Texts. West (2012).
39. Searle, J.R.: The Construction of Social Reality. The Free Press (1996).
40. Stavropoulos, N.: Legal Interpretivism. In: Zalta, E.N. (ed.) The Stanford Encyclopedia of
Philosophy. {https://plato.stanford.edu/archives/sum2014/entries/law-interpretivist/} 2014.
41. Wright, von, G.H.: Norm and action: A logical inquiry. Routledge and Kegan Paul (1963).

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 71 页，共 92 页

===== [原文第 72 页] =====

附录 1——致谢

以下个人参与了本规范的制定，谨致谢忱。

参与者：
Tara Athan，个人
Harold Boley，RuleML, Inc.
Guido Governatori，联邦科学与工业研究组织（CSIRO）Data61
Monica Palmirani，博洛尼亚大学 CIRSFID
Adrian Paschke，RuleML, Inc.
Adam Wyner，阿伯丁大学

以下组织参与了本规范的制定，谨致谢忱。

组织：
RuleML Inc.，提供 Consumer RuleML 1.02 软件包。
NICTA，提供用于测试 LegalRuleML 的 SPINdle 引擎。NICTA 由澳大利亚政府通过通信部以及澳大利亚研究理事会通过 ICT 卓越中心计划资助。
"InnoProfile-Corporate Smart Content" 项目，为 LegalRuleML 在专利法中的应用提供概念验证。柏林自由大学 AG Corporate Semantic Web 小组的 "InnoProfile-Corporate Smart Content" 项目由德国联邦教育与研究部（BMBF）及 BMBF 面向新德国联邦州的创新倡议——"企业家区域"（Entrepreneurial Regions）资助。
由博洛尼亚大学 CIRSFID 创立的 LIME 开发组，提供与 Akoma Ntoso 联合测试 LegalRuleML 的 Web 编辑器与原型工具。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 72 页，共 92 页

===== [原文第 73 页] =====

附件 A——RelaxNG 模式

以超链接指向该文件夹的 Zip 压缩包：
relaxng

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 73 页，共 92 页

===== [原文第 74 页] =====

附件 B——XML 模式

以超链接指向该文件夹的 Zip 压缩包：
xsd-schema
xsd-schema/basic
xsd-schema/compact
xsd-schema/datatypes
xsd-schema/normal

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 74 页，共 92 页
===== [原文第 75 页] =====

附件 C——RDFS 与 XSLT

以超链接指向该文件夹的 Zip 压缩包：
rdfs
xslt/lrml-rdf
xslt/lrml-xml

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 75 页，共 92 页

===== [原文第 76 页] =====

附件 D——元模型图（非规范性）

以超链接指向该文件夹的 Zip 压缩包：
diagrams

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 76 页，共 92 页

===== [原文第 77 页] =====

附件 E——示例（非规范性）

以超链接指向该文件夹的 Zip 压缩包：
examples/normalized
examples/compactified

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 77 页，共 92 页

===== [原文第 78 页] =====

附件 F——规范形示例片段（非规范性）

示例 1（规范形）（脚注 40：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatement>
<lrml:OverrideStatement>
<lrml:hasTemplate>
<lrml:Override over="#cs2" under="#cs1"/>
</lrml:hasTemplate>
</lrml:OverrideStatement>
</lrml:hasStatement>

示例 2（规范形）（脚注 41：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="ruleInfo1">
<lrml:appliesStrength
iri="http://www.w3.org/2001/XMLSchema#defeasible2"/>
<lrml:inScope keyref="#cs1"/>
</lrml:Context>
</lrml:hasContext>

示例 3（规范形）（脚注 42：examples/normalized/ex8-defeasible-normal.lrml）：

<ruleml:Rule key=":ruletemplate3" keyref=":ruletemplate2">
<lrml:hasStrength>
<lrml:Defeater key="str4"/>
</lrml:hasStrength>
</ruleml:Rule>

示例 4（规范形）（脚注 43：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements key="textblock2">
<lrml:hasStatement>
<lrml:PrescriptiveStatement key="ps1">
<lrml:hasTemplate>
<ruleml:Rule key="ex:key1">
<lrml:hasStrength>
<lrml:StrictStrength
key="str3" iri="http://www.w3.org/2001/XMLSchema#strict1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom
key=":atom1"></ruleml:Atom>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 78 页，共 92 页

===== [原文第 79 页] =====

</ruleml:if>
<ruleml:then>
<lrml:SuborderList></lrml:SuborderList>
</ruleml:then>
</ruleml:Rule>
</lrml:hasTemplate>
</lrml:PrescriptiveStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 5（规范形）（脚注 44：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements key="textblock2">
<lrml:hasStatement>
<lrml:ConstitutiveStatement key="ps1">
<lrml:hasTemplate>
<ruleml:Rule key="ruleml:key1">
<lrml:hasStrength>
<lrml:DefeasibleStrength
key="str1" iri="http://www.w3.org/2001/XMLSchema#defeasible1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:hasTemplate>
</lrml:ConstitutiveStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 6（规范形）：

<lrml:Obligation
key="oblig1"
iri="ex:achievementObligation">
...
</lrml:Obligation>

示例 7（规范形）（脚注 45：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesModality
iri="ex:maintenanaceObligation"/>
<lrml:toTarget keyref="#obl101"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 79 页，共 92 页

===== [原文第 80 页] =====

</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 8（规范形）（脚注 46：examples/normalized/ex3-deontic-normal.lrml）：

<ruleml:formula index="1">
lrml:Obligation key="oblig1" iri="ex:obl1">
<ruleml:formula>
<ruleml:Atom/>
</ruleml:formula>
</lrml:Obligation>
</ruleml:formula>
<ruleml:formula index="1">
<lrml:Obligation key="oblig2" iri="ex:obl1">
<ruleml:slot>
<lrml:Bearer iri="ex:oblBearer"/>
<ruleml:Ind>Y</ruleml:Ind>
</ruleml:slot>
<ruleml:formula>
<ruleml:Atom key="ex:atom2">
<ruleml:op>
<ruleml:Rel iri="ex:rel2"/>
</ruleml:op>
<ruleml:arg index="1">
<ruleml:Ind>X</ruleml:Ind>
</ruleml:arg>
</ruleml:Atom>
</ruleml:formula>
</lrml:Obligation>
</ruleml:formula>

示例 9（规范形）（脚注 47：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements>
<lrml:hasStatement>
<lrml:PenaltyStatement key="pen1">
<lrml:hasTemplate>
<lrml:SuborderList> </lrml:SuborderList>
</lrml:hasTemplate>
</lrml:PenaltyStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 10（规范形）（脚注 48：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements>
<lrml:hasStatement>
<lrml:ReparationStatement key="reps1">
<lrml:hasTemplate>
<lrml:Reparation key="rep1">

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 80 页，共 92 页

===== [原文第 81 页] =====

<lrml:appliesPenalty
keyref="#pen1"/>
<lrml:toPrescriptiveStatement
keyref="#ps1"/>
</lrml:Reparation>
</lrml:hasTemplate>
</lrml:ReparationStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 11（规范形）（脚注 49：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAlternatives>
<lrml:Alternatives key="alt1">
<lrml:fromLegalSources keyref="#ls5"/>
<lrml:hasAlternative keyref="#ps1"/>
<lrml:hasAlternative keyref="#cs2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

示例 12（规范形）（脚注 50：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="s1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAssociations>
<lrml:Associations key="s2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref3"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAlternatives>
<lrml:Alternatives key="alt1">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 81 页，共 92 页

===== [原文第 82 页] =====

示例 13（规范形）（脚注 51：examples/normalized/ex9-alternatives-normal.lrml）：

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

示例 14（规范形）（脚注 52：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="s1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAssociations>
<lrml:Associations key="s2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
<lrml:toTarget keyref="#rule3"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAlternatives>
<lrml:Alternatives key="alt4">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

示例 15（规范形）（脚注 53：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasLegalReferences>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 82 页，共 92 页

===== [原文第 83 页] =====

<lrml:LegalReferences xmlns:appex="http://docs.oasis-
open.org/legalruleml/examples/approved/"
refType="http://example.legalruleml.org/lrml#LegalSource">
<lrml:hasLegalReference>
<lrml:LegalReference refersTo="ref1" refID="/au/2012-
05-30/C628:2012/eng@/main#sec2.2" refIDSystemName="AkomaNtoso3.0-2016-03"/>
</lrml:hasLegalReference>
<lrml:hasLegalReference>
<lrml:LegalReference refersTo="ref6"
refID="ECLI:country:court:year:number" refIDSystemName="European Case Law
Identifier" refIDSystemSource="OJ:C:2011:127:0001:0007:EN:PDF"/>
</lrml:hasLegalReference>
</lrml:LegalReferences>
</lrml:hasLegalReferences>

示例 16（规范形）（脚注 54：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasLegalSources>
<lrml:LegalSources>
<lrml:hasLegalSource>
<lrml:LegalSource key="ref2"
sameAs="http://www.law.cornell.edu/uscode/text/17/504#psection-1"/>
</lrml:hasLegalSource>
</lrml:LegalSources>
</lrml:hasLegalSources>

示例 17（规范形）（脚注 55：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasSources>
<lrml:Sources>
<lrml:hasSource>
<lrml:Source key="ex-rule_1b"
sameAs="http://example.com/ex2.1.1-references-b#rule_1b"/>
</lrml:hasSource>
<lrml:hasSource>
<lrml:Source key="oasis-rule_1b"
sameAs="http://docs.oasis-open.org/legalruleml/examples/approved/ex2.1.1-
references-b#rule_1b"/>
</lrml:hasSource>
</lrml:Sources>
</lrml:hasSources>

示例 18（规范形）（脚注 56：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 83 页，共 92 页
===== [原文第 84 页] =====

示例 19（规范形）（脚注 57：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock3">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 20（规范形）（脚注 58：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasAgents>
<lrml:Agents>
<lrml:hasAgent>
<lrml:Agent key="mp"
sameAs="http:example.org/agents#MonicaPalmirani">
<lrml:hasType
iri="http://example.org/types#Person"/>
</lrml:Agent>
</lrml:hasAgent>
<lrml:hasAgent>
<lrml:Agent key="ta"
sameAs="http://example.org/agents#TaraAthan"/>
</lrml:Agent>
</lrml:Agents>
</lrml:hasAgents>

示例 21（规范形）（脚注 59：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasFigures>
<lrml:Figures>
<lrml:hasMemberType iri="http://example.org/figure-
types#LegislativeFigure"/>
<lrml:hasFigure>
<lrml:Figure key="fs">
<lrml:hasFunction
iri="http://example.org/functions#Senator"/>
<lrml:hasActor keyref="#ta"/>
</lrml:Figure>
</lrml:hasFigure>
</lrml:Figures>
</lrml:hasFigures>

示例 22（规范形）（脚注 60：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasRoles>
<lrml:Roles>
<lrml:hasRole>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 84 页，共 92 页

===== [原文第 85 页] =====

<lrml:Role key="role1"
iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:filledBy keyref="#ta"/>
<lrml:forExpression keyref="#rule1a"/>
</lrml:Role>
</lrml:hasRole>
<lrml:hasRole>
<lrml:Role key="role2"
iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:forExpression keyref="#atom2a"/>
<lrml:forExpression keyref="#atom2b"/>
</lrml:Role>
</lrml:hasRole>
</lrml:Roles>
</lrml:hasRoles>

示例 23（规范形）（脚注 61：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasJurisdictions>
<lrml:Jurisdictions>
<lrml:hasJurisdiction>
<lrml:Jurisdiction key="us"
sameAs="http://example.org/jurisdiction#unitedStatesOfAmerica"/>
</lrml:hasJurisdiction>
</lrml:Jurisdictions>
</lrml:hasJurisdictions>

示例 24（紧凑形）（脚注 62：examples/normalized /ex4-meta-normal.lrml）：

<lrml:hasJurisdictions>
<lrml:Jurisdictions>
<lrml:hasJurisdiction>
<lrml:Jurisdiction key="exd"
sameAs="http://example.org/jurisdiction#executiveDepartments"/>
</lrml:hasJurisdiction>
</lrml:Jurisdictions>
</lrml:hasJurisdictions>

示例 25（规范形）（脚注 63：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasAuthorities>
<lrml:Authorities>
<lrml:hasAuthority>
<lrml:Authority key="house"
sameAs="http://example.org/authority#house-of-representatives"/>
</lrml:hasAuthority>
</lrml:Authorities>
</lrml:hasAuthorities>

示例 26（规范形）（脚注 64：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasTimes>
<lrml:Times>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 85 页，共 92 页

===== [原文第 86 页] =====

<lrml:hasTime>
<ruleml:Time key=":t1">
<ruleml:arg index="1">
<ruleml:Data xsi:type="xs:dateTime">1978-
01-01T00:00:00</ruleml:Data>
</ruleml:arg>
</ruleml:Time>
</lrml:hasTime>
</lrml:Times>
</lrml:hasTimes>

示例 27（规范形）（脚注 65：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasTemporalCharacteristics>
<lrml:TemporalCharacteristics key="tblock1">
<lrml:hasTemporalCharacteristic>
<lrml:TemporalCharacteristic key="nev1">
<lrml:forStatus iri="http://docs.oasis-
open.org/legalruleml/ns/v1.0/vocab#Efficacious"/>
<lrml:hasStatusDevelopment
iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t1"/>
</lrml:TemporalCharacteristic>
</lrml:hasTemporalCharacteristic>
<lrml:hasTemporalCharacteristic>
<lrml:TemporalCharacteristic key="nev2">
<lrml:forStatus iri="http://docs.oasis-
open.org/legalruleml/ns/v1.0/vocab#InForce"/>
<lrml:hasStatusDevelopment
iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t2"/>
</lrml:TemporalCharacteristic>
</lrml:hasTemporalCharacteristic>
</lrml:TemporalCharacteristics>
</lrml:hasTemporalCharacteristics>

示例 28（紧凑形）（脚注 66：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations>
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#nev1"/>
<lrml:toTarget keyref="#nev2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 29（规范形）（脚注 67：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="ascs1">
<lrml:hasAssociation>
<lrml:Association>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 86 页，共 92 页

===== [原文第 87 页] =====

<lrml:appliesTemporalCharacteristics
keyref="#tblock1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#atom1"/>
<lrml:toTarget keyref="#body1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasContext>
<lrml:Context key="ruleContext1">
<lrml:appliesAssociations keyref="#ascs1"/>
<lrml:inScope keyref="#stmt1"/>
</lrml:Context>
</lrml:hasContext>

示例 30（规范形）（脚注 68：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesTemporalCharacteristics
keyref="#tblock1"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps2"/>
</lrml:Association>
</lrml:hasAssociation>
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps3"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 31（规范形）（脚注 69：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesModality iri="/ontology/deontic/"/>

示例 32（规范形）（脚注 70：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesSource keyref="#sec504-clsc-pnt1"/>

示例 33（规范形）（脚注 71：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>

示例 34（规范形）（脚注 72：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesStrength iri="/ontology/defeasible"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 87 页，共 92 页

===== [原文第 88 页] =====

示例 35（规范形）（脚注 73：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesAuthority keyref="#congress"/>

示例 36（规范形）（脚注 74：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesJurisdiction keyref="#us"/>

示例 37（规范形）（脚注 75：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="Context1">
<lrml:appliesSource keyref="#sec504-clsc-pnt1"/>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:appliesModality iri="/ontology/deontic/"/>
<lrml:appliesStrength iri="/ontology/defeasible"/>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#s1"/>
</lrml:Context>
</lrml:hasContext>

示例 38（规范形）（脚注 76：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="ruleInfo4" hasCreationDate="#t1">
<lrml:appliesSource keyref="#sec504-clsc-pnt2"/>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:appliesStrength iri="/ontology/defeater"/>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#rule1"/>
<lrml:inScope keyref="#rule4"/>
</lrml:Context>
</lrml:hasContext>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 88 页，共 92 页

===== [原文第 89 页] =====

附件 G——生成（非规范性）

本材料旨在提供从 relaxng 模式自动生成 xsd-schema 的工具。更多细节见 5.18 节"XSD 模式推导"。

generation

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 89 页，共 92 页

===== [原文第 90 页] =====

附录 2——修订历史

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [01] | [09 May 2014] | [Monica Palmirani] | [创建] |
| [02] | [1 July 2014] | [Monica Palmirani] | [纳入文本片段] |
| [03] | [17 July 2014] | [Monica Palmirani] | [纳入文本片段] |
| [04] | [05 August 2014] | [Monica Palmirani] | [更新第 4.2.1、4.2.3、4.2.4、4.2.5 节] |
| [05] | [12 August 2014] | [Tara Athan] | [更新第 5.2、5.3、5.4 节] |
| [06] | [2 October 2013] | [Guido Governatori] | [更新第 4.1、4.1.1 节，调换道义部分（4.1.2）与构成性/规定性部分（4.1.3）之间的顺序，更新新的 4.1.2] |
| [07] | [2 October 2013] | [Monica Palmirani] | [接受全部修订] |
| [08] | [2 October 2013] | [Monica Palmirani] | [接受全部修订。修订 4.2.6 与 4.2.7] |
| [09] | [7 January 2015] | [Guido Governatori] | [5.1 部分：法律规范建模] |
| [10] | [7 January 2015] | [Adam Wyner, Tara Athan] | [修订与评论] |
| [11] | [12 January 2015] | [Monica Palmirani] | [整合与编辑] |
| [12] | [12 January 2015] | [Guido Governatori] | [细化若干小节] |
| [13] | [12 January 2015] | [Guido Governatori, Adam Wyner, Tara Athan, Monica Palmirani] | [细化若干小节] |
| [14] | [09 March 2015] | [Guido Governatori, Adam Wyner, Tara Athan, Monica Palmirani] | [细化有关元数据的部分] |
| [15] | [2 July 2015] | Monica Palmirani | [纳入若干部分] |
| [16] | [9 July 2015] | Monica Palmirani, Tara Athan | [纳入若干部分] |
| [17] | [15 July 2015] | Adam Wyner | [细化] |
| [18] | [17 July 2015] | Monica Palmirani, Tara Athan | [纳入若干部分]] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 90 页，共 92 页

===== [原文第 91 页] =====

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [19] | [24 July 2015] | Monica Palmirani, Adam Wyner | [纳入若干部分并细化] |
| [20] | [26 August 2015] | All | [细化] |
| [21] | [3 Spet. 2015] | All | [细化] |
| [22] | [25 Sept 2015] | Guido Governatori, Tara Athan | [参考书目与 3.7 节] |
| [24] | [3 Nov. 2015] | Tara Athan | [第 5 章] |
| [25] | [3 Nov. 2015] | Tara Athan, Guido Governatori | [Suborderlist 定义与道义规定] |
| [26] | [3 Nov. 2015] | Tara Athan | [第 5 章修订] |
| [27] | [5 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [28] | [12 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [29] | [12 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [30] | [21 Jan 2016] | Guido Governatori | [更新文中引用，清理若干排版问题，改正 <overrides> 上的笔误、代码片段与正文的不一致处] |
| [31] | [10 March 2016] | Monica Palmirani | [修订规范形与紧凑形的全部示例] |
| [32] | [4 April 2016] | Monica Palmirani | [修订规范形与紧凑形的全部示例] |
| [33] | [11 April 2016] | Adam Wyner | [修订] |
| [34] | [12 April 2016] | All | [共同修订正文] |
| [35] | [24 May 2016] | All | [共同修订正文] |
| [36] | [2 June 2016] | All | [共同修订正文] |
| [37] | [8 June 2016] | All | [共同修订正文] |
| [38] | [21 June 2016] | All | [共同修订正文] |
| [39] | [23 June 2016] | All | [Tara 修订 1.4 节与一致性段落] |
| [40] | [12 July 2016] | Guido Governatori | [对第 4 章（含）之前应用排版约定] |
| [41] | [19 August 2016] | Monica Palmirani | [对第 6 章（含）之前应用排版约定并作若干编辑性修改] |
| [42] | [20 August 2016] | Monica Palmirani | [一致性规则细化] |
| [43] | [21 September 2016] | Monica Palmirani, Guido Governatori | [一致性规则细化] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 91 页，共 92 页

===== [原文第 92 页] =====

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [44] | [5 October 2016] | Monica Palmirani, Guido Governatori, Tara Athan | [一致性规则细化] |
| [45] | [19 October 2016] | Monica Palmirani, Guido Governatori, Tara Athan | [一致性规则细化] |
| [46] | [26 October 2016] | Monica Palmirani | [插入 HTTP 链接，改正 <Overrides> 笔误，将参考文献插入正文] |
| [46] | [26 October 2016] | All | [编辑] |
| [47] | [28 October 2016] | Monica Palmirani | [材料文件夹、链接检查] |
| [48] | [24 April 2017] | All | [落实公开评审意见] |
| [49] | [10 March 2020] | All | [改正 5.11 与 5.16 节及相关 XML 模式中的若干笔误] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 92 页，共 92 页
