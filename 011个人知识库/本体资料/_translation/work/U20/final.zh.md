# FIBO 金融业务与商业规范（FBC 中文全译）

> 原文：FIBO Financial Business and Commerce 金融业务与商业规范 (OMG FBC 1.0).pdf ｜ 来源：OMG（对象管理组，www.omg.org）｜ 原文页数：128 页

===== [原文第 1 页] =====

一份 OMG® FIBO® 金融业务与商业（Financial Business and Commerce）出版物

对象管理组（Object Management Group）

金融行业业务本体（Financial Industry Business Ontology®）

——金融业务与商业

版本 1.0

OMG 文档编号：formal/2017-06-01

发布日期：2017 年 7 月

规范性引用：http://www.omg.org/spec/EDMC-FIBO/FBC/1.0/

规范性机器可消费文件：

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FinancialInstruments/FinancialInstruments.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/BusinessRegistries.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/FinancialServicesEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/Markets.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegistrationAuthorities.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegulatoryAgencies.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/ProductsAndServices/ClientsAndAccounts.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/ProductsAndServices/FinancialProductsAndServices.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FinancialInstruments/FinancialInstruments.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/BusinessRegistries.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/FinancialServicesEntities.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/Markets.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegistrationAuthorities.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegulatoryAgencies.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities.xml

===== [原文第 2 页] =====

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/ProductsAndServices/ClientsAndAccounts.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/ProductsAndServices/FinancialProductsAndServices.xml

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FinancialInstruments/FinancialInstruments.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/BusinessRegistries.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/FinancialServicesEntities.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/Markets.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegistrationAuthorities.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegulatoryAgencies.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/ProductsAndServices/ClientsAndAccounts.xmi

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/ProductsAndServices/FinancialProductsAndServices.xml

说明性机器可消费文件：

http://www.omg.org/spec/EDMC-FIBO/FBC/20150501/AboutFBC.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/AboutFBC-1.0.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/AboutFBC-1.0-NorthAmerica.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150501/FinancialInstruments/AboutFinancialInstruments.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/AboutFBCFunctionalEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20150501/FunctionalEntities/AboutProductsAndServices.rdf

http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USExampleIndividuals.rdf

___________________________________

注：上述各机器可读文件（规范性与说明性）的最新版本亦可在相应的无版本号 URL 处获取，即所列 URL 去除其中的“/201xxxxx/”组成部分后的 URL。

金融行业业务本体：金融业务与商业，v1.0　ii

===== [原文第 3 页] =====

版权所有 © 2015-2017，EDM Council（企业数据管理协会）

版权所有 © 2015-2017，Object Management Group, Inc.（对象管理组）

规范的使用——条款、条件与声明

本文档中的材料依据下述条款、条件和声明详述一项对象管理组（OMG）规范。本文档不表示承诺在任何公司的产品中实现本规范的任何部分。本文档所含信息如有变更，恕不另行通知。

许可

上述各公司已授予对象管理组（OMG）一项非独占性、免版税、已付清、世界范围的许可，以复制和分发本文档、修改本文档并分发修改后版本的副本。上述各版权所有人均已同意：任何人因使用本文所载规范或使任何计算机软件符合该规范而使用任何此类版权所有人所含材料的行为，均不应被视为侵犯其版权。

在遵守下述全部条款和条件的前提下，本规范版权的所有人特此授予你一项已付清、非独占性、不可转让、永久、世界范围的许可（无再许可权利），用以：基于本规范创建并分发软件和专用规范，以及依照《版权法》（Copyright Act）的规定使用、复制和分发本规范；但须满足：(1) 本规范的任何副本上均出现上述版权声明及本许可声明；(2) 对本规范的使用仅出于信息目的，不将其复制或张贴到任何联网计算机上、不在任何媒体上广播、亦不将其另行转售或以商业目的转让；(3) 不对本规范作任何修改。若你违反上述任何条款或条件，本有限许可自动终止，无需通知。许可终止时，你应立即销毁你持有或控制的所有规范副本。

专利

请采纳者注意，遵循或采纳 OMG 规范可能需要使用某项受专利权保护的发明。OMG 不承担识别任何 OMG 规范可能需要许可的专利、亦不承担对提请其注意的这些专利的法律有效性或范围进行法律调查的责任。OMG 规范仅具前瞻性和建议性。潜在用户应自行保护自己免于承担专利侵权责任。

一般使用限制

任何对本规范的未经授权使用均可能违反版权法、商标法以及通信法规和成文法。本文档包含受版权保护的信息。保留所有权利。未经版权所有人许可，本文档中受版权保护的任何部分均不得以任何形式或任何手段——图形、电子或机械手段，包括复印、录音、磁带录制或信息存储与检索系统——复制或使用。

金融行业业务本体：金融业务与商业，v1.0　iii

===== [原文第 4 页] =====

免责声明

尽管本出版物被认为是准确的，但它“按原样”提供，并可能含有错误或排印错误。对象管理组及上述各公司对本出版物不作任何明示或默示的保证，包括但不限于任何所有权保证、适销性默示保证或特定目的适用性保证。在任何情况下，对象管理组或上述任何公司均不对本文所含错误、或任何用户或任何第三方在提供、履行或使用本材料过程中发生的直接、间接、附带、特殊、后果性、信赖或补偿损害（包括利润、收入、数据或使用的损失）承担责任，即使已被告知发生此类损害的可能性。

使用本规范开发的软件，其质量和性能的全部风险由你承担。本免责声明构成授予你的本规范使用许可的必要组成部分。

受限权利标识

美国政府对本材料的使用、复制或披露受以下条款限制：《国防联邦采购条例补充》（DFARS）252.227-7013“技术数据和计算机软件权利”条款 (c)(1)(ii) 项，或《联邦条例汇编》（C.F.R.）第 48 编 52.227-19“商业计算机软件——受限权利”条款 (c)(1) 和 (c)(2) 项，或如国防部 F.A.R. 补充条例 48 C.F.R. 227.7202-2 及其后续版本所规定，或如《联邦采购条例》48 C.F.R. 12.212 及其后续版本所适用地规定。本规范版权所有人如上所示，可经对象管理组联系，地址：Object Management Group, 109 Highland Avenue, Needham, MA 02494, U.S.A.。

商标

CORBA®、CORBA logos®、FIBO®、Financial Industry Business Ontology®、FINANCIAL INSTRUMENT GLOBAL IDENTIFIER®、IIOP®、IMM®、Model Driven Architecture®、MDA®、Object Management Group®、OMG®、OMG Logo®、SoaML®、SOAML®、SysML®、UAF®、Unified Modeling Language®、UML®、UML Cube Logo®、VSIPL® 和 XMI® 是对象管理组（Object Management Group, Inc.）的注册商标。

完整商标清单见：http://www.omg.org/legal/tm_list.htm。文中提及的所有其他产品或公司名称仅用于识别目的，且可能是其各自所有者的商标。

合规

上述版权所有人确认，对象管理组（以其自身或其指定人的身份行事）现在是、且将始终是唯一有权授权计算机软件的开发者、供应商和销售者使用认证标志、商标或其他特殊标识以表明与这些材料相符合的实体。

在本许可条款下开发的软件，当且仅当该软件的合规性完全符合本规范所述适用一致性点的性质时，方可声称与本规范合规或一致。

金融行业业务本体：金融业务与商业，v1.0　iv

===== [原文第 5 页] =====

仅部分符合适用一致性点的软件只能声称“基于本规范”，但不得声称与本规范合规或一致。若对象管理组（Object Management Group, Inc.）实施或批准了测试套件，则使用本规范开发的软件只有令人满意地通过该测试套件，方可声称与本规范合规或一致。

OMG 的问题报告程序

所有 OMG 规范均需持续审查与改进。作为该过程的一部分，我们鼓励读者通过主页 http://www.omg.org 上“文档（Documents）”下的“报告缺陷/问题（Report a Bug/Issue）”表单（http://issues.omg.org/issues/create-new-issue）报告他们发现的任何歧义、不一致或不准确之处。

金融行业业务本体：金融业务与商业，v1.0　v

===== [原文第 6 页] =====

本页有意留白。

金融行业业务本体：金融业务与商业，v1.0　vi

===== [原文第 7 页] =====

目录

1 范围........................................................................................................................1

1.1 背景...................................................................................................................1

1.2 概述.......................................................................................................................1

1.3 金融行业业务本体的范围：金融业务与商业.1

1.3.1 本规范在 FIBO 族中的位置.................................1

1.3.2 业务范围......................................................................................................................1

1.3.3 与金融工具分类标准的关系......................2

1.4 定义.....................................................................................................................2

1.4.1 定义政策....................................................................................................................2

2 一致性............................................................................................................3

2.1 存在一致性点的应用..........................................................................................3

2.2 一致性点..............................................................................................................3

2.2.1 一致的技术应用.........................................................................................3

2.2.2 一致的扩展..........................................................................................................3

2.2.3 一致的呈现........................................................................................................4

3 参考文献...............................................................................................................4

3.1 规范性引用文献...................................................................................................4

3.2 非规范性引用文献....................................................................................5

4 术语与定义...............................................................................................6

5 符号与缩写......................................................................................6

5.1 符号........................................................................................................................6

5.2 缩写.................................................................................................................6

6 补充信息.......................................................................................................7

6.1 受众.......................................................................................................................7

6.1.1 标准社群............................................................................................................7

6.1.2 金融行业业务与监管社群.........................................................7

6.1.3 信息技术（IT）架构师、企业架构师与开发者......................7

6.1.4 分类学者与本体学者..................................................................................7

6.2 致谢........................................................................................................................8

6.3 记法.........................................................................................................................8

7 引言.............................................................................................................11

7.1 规范概述................................................................................................11

7.2 使用场景.................................................................................................11

8 架构.............................................................................................................13

8.1 概述.....................................................................................................13

8.2 对其他 FIBO 规范的依赖................................................................13

8.3 FBC 词汇表的“关于”文件...................................................................13

8.4 命名空间定义................................................................................13

金融行业业务本体：金融业务与商业，v1.0　vii

===== [原文第 8 页] =====

9 与司法管辖区无关的本体......................................................................19

9.1 概述.....................................................................................................19

9.2 模块：金融工具.....................................................................................19

9.2.1 本体：金融工具...................................................................................19

9.3 模块：功能实体................................................................................30

9.3.1 本体：业务注册库..............................................................................................30

9.3.2 本体：金融服务实体................................................................37

9.3.3 本体：市场.................................................................................................52

9.3.4 本体：注册管理机构........................................................................60

9.3.5 本体：监管机构....................................................................................69

9.4 模块：产品与服务...........................................................................78

9.4.1 本体：金融产品与服务..............................................................78

9.4.2 本体：客户与账户........................................................................91

10 特定司法管辖区的本体......................................................................99

10.1 概述.....................................................................................................99

10.2 美国特定司法管辖区本体...........................................................................99

10.2.1 本体：美国金融服务实体............................................................99

10.2.2 本体：美国监管机构................................................................112

10.3 加拿大特定司法管辖区本体.................................................................113

10.3.1 本体：加拿大金融服务实体.........................................................113

10.3.2 本体：加拿大监管机构................................................................115

附录 A：交付物.......................................................................................117

金融行业业务本体：金融业务与商业，v1.0　viii
===== [原文第 9 页] =====

前言

OMG

对象管理组（Object Management Group, Inc.，OMG）成立于 1989 年，是一个开放成员资格的非营利计算机行业标准联盟，在分布式异构环境中为可互操作、可移植、可复用的企业应用制定并维护计算机行业规范。其成员包括信息技术供应商、最终用户、政府机构和学术界。

OMG 成员公司遵循一套成熟、开放的流程编写、采纳并维护其规范。OMG 的规范实现了模型驱动架构（Model Driven Architecture®，MDA®），通过覆盖多种操作系统、编程语言、中间件与网络基础设施以及软件开发环境的全生命周期企业集成方法，使投资回报（ROI）最大化。OMG 的规范包括：UML®（统一建模语言，Unified Modeling Language®）；CORBA®（公共对象请求代理体系结构，Common Object Request Broker Architecture）；CWM™（公共仓库元模型，Common Warehouse Metamodel™）；以及数十个垂直市场的行业特定标准。有关 OMG 的更多信息见 http://www.omg.org/。

OMG 规范

如前所述，OMG 规范涉及中间件、建模与垂直领域框架。所有 OMG 规范均可从 OMG 网站获取：

http://www.omg.org/spec

规范按下列类别组织：

业务建模规范

中间件规范

- CORBA/IIOP

- 数据分发服务（Data Distribution Services）

- 专用 CORBA（Specialized CORBA）

IDL/语言映射规范

建模与元数据规范

- UML、MOF、CWM、XMI

- UML 档案（UML Profiles）

现代化规范

平台无关模型（Platform Independent Model，PIM）、平台特定模型（Platform Specific Model，PSM）、接口规范

- CORBA 服务（CORBAServices）

- CORBA 设施（CORBAFacilities）

金融行业业务本体：金融业务与商业，v1.0　ix

===== [原文第 10 页] =====

OMG 领域规范

CORBA 嵌入式智能规范

CORBA 安全规范

信号与图像处理规范

OMG 的所有正式规范均可从我们的网站免费下载。（实现 OMG 规范的产品可向个别供应商获取。）规范副本有 PostScript 和 PDF 两种格式，可从上文提到的规范目录获取，或按以下地址联系对象管理组（Object Management Group, Inc.）获取：

OMG 总部

109 Highland Avenue

Needham, MA 02494

USA

电话：+1-781-444-0404

传真：+1-781-444-0320

电子邮件：pubs@omg.org

部分 OMG 规范还以 ISO 标准的形式提供。请查阅 http://www.iso.org。

排印约定

本文档使用下列字体样式来区分程序语句与普通英文。但在表格或不必要作此区分的章节标题中，不使用这些约定。

Times/Times New Roman/Liberation Serif – 10 磅：标准正文文本。

Helvetica/Arial – 10 磅 粗体：OMG 接口定义语言（OMG IDL）及语法元素。

Courier – 10 磅 粗体：编程语言元素。

Helvetica/Arial – 10 磅：异常。

注：以斜体出现的术语在术语表中有定义。斜体文本还表示文档、规范或其他出版物的名称。

问题

鼓励读者通过下列报告表单报告本规范存在的任何技术或编辑问题：

http://issues.omg.org/issues/create-new-issue

金融行业业务本体：金融业务与商业，v1.0　x

===== [原文第 11 页] =====

## 1 范围

### 1.1 背景

金融业务与商业（Financial Business and Commerce，FBC）规范提供多个纵向、面向主题的 FIBO 规范所需的金融领域特定桥接概念。推动本文所提供内容的需求，产生于 FIBO 证券与权益（Securities & Equities）领域规范和贷款（Loans）领域规范两个工作组之间的讨论。两个团队都需要能够谈论金融工具、金融服务提供方、监管者、关键注册标识符及其他共同概念，并以这些概念作为整合两个相互依赖的规范的基础。

因此，FBC 提供了一个金融行业概念模型，这些概念 (1) 依赖于 FIBO《基础》（Foundations，FND）规范与《业务实体》（Business Entities，BE）规范两者材料的组合，且 (2) 为大多数金融领域子主题所共有，包括但不限于上述两个规范。覆盖范围包括高层金融工具、纵深的功能实体结构（包括金融服务提供方，如银行控股公司、经纪商、存款机构、投资公司）、监管这些服务提供方的实体、注册管理机构与注册库，以及特定司法管辖区的服务提供方、注册管理机构与监管者。这些概念构成支持“了解你的客户”（KYC）、对手方风险敞口、监管报告等问答能力的骨架，并作为扩展的基线。

### 1.2 概述

金融业务与商业（FBC）规范是名为金融行业业务本体（Financial Industry Business Ontology，FIBO）的规范族的一部分。FIBO 是对合同、产品/服务规范与治理、监管合规报告等正式往来文书中所用金融行业术语所代表概念的一个模块化形式模型。金融业的范围涵盖管理金钱的广泛组织群体，包括信用合作社、银行、信用卡公司、保险公司、消费金融公司、证券经纪公司、投资基金以及某些政府支持企业。其中许多实体在本规范的语境中定义。

《基础》（[Foundations]）规范描述了所采用的建模记法，以及向领域专家呈现本材料的要求。

### 1.3 金融行业业务本体的范围：金融业务与商业

#### 1.3.1 本规范在 FIBO 族中的位置

本规范包含在金融行业业务本体（FIBO）框架内定义金融工具、银行与监管者等功能实体、以及金融产品与服务的各本体。这些本体依 FIBO《基础》[Foundations] 规范中给出的方法开发并将依其维护。它依赖并扩展 FIBO《基础》[Foundations] 与《业务实体》[FIBO BE] 规范中规定的概念与关系。

#### 1.3.2 业务范围

本规范的范围包括金融工具（仅顶层概念）、金融服务提供方、注册管理机构、监管机构，以及一组初步的特定司法管辖区监管者与注册库，还有非常高层级的金融产品与服务概念。

金融行业业务本体：金融业务与商业，v1.0　1

===== [原文第 12 页] =====

建立跨越多个金融主题领域的共同概念，对开发可互操作的 FIBO 领域标准至关重要。这些概念包括：

- 金融工具的一般分类；

- 金融服务提供方，包括控股公司、银行与信用合作社等存款机构、投资公司与保险公司等非存款机构；

- 监管者，包括但不限于美国、欧盟和英国的主要监管机构；

- 最常见金融服务标识符的注册管理机构与注册库，例如特许编号（charter number）、支持支票清算以及国际和国内电汇的路由号码（routing number），以及其他有助于对手方识别的标识符。

#### 1.3.3 与金融工具分类标准的关系

金融工具本体中定义的概念与 ISO 金融工具分类（Classification of Financial Instruments，CFI）标准（ISO 10962）相兼容，并部分采用了该标准的定义。

### 1.4 定义

本文每个概念、属性和个体所对应的人类可读定义，均遵循 ISO 704 [ISO 704] 中规定的定义构建指南编写，类似于典型的亚里士多德式（Aristotelian）定义编写风格。它们由一个业务主题专家（subject matter expert，SME）团队从多个标准商业与金融行业参考文献以及相关法规改编而来。这些定义的来源材料在可能的范围内均予注明。自最初的 FIBO《基础》[Foundations] 规范 RFC 提交以来，FIBO 内容团队开发所依循的过程已有显著演进，多数工作组会议的纪要可从 EDM Council wiki 获取。来自多家领先机构及相关咨询公司的不同 IT 与业务背景的贡献者在该过程中对材料进行了内部评审。内容亦酌情取自最初的 EDM Council 语义库（Semantics Repository）。

#### 1.4.1 定义政策

尽管整个 FIBO 规范族中许多 FIBO 术语的出发点是 ISO 20022 FIBIM 模型，但本文所含内容大多是新创建的，用以填补一般业务与商业术语方面的空白。不过，定义的取材与改编政策沿用为其他 FIBO 规范所作的决定。

当 FIBO 行业术语的定义取自第三方来源而非既有标准（如 ISO 10962 CFI 标准）时，确定这些定义的政策如下（对未来的迭代和扩展同样适用）：

1. 在某术语缺乏主题专家认可的定义时，应使用《Barron's 金融与投资术语词典》第 9 版（John Downes 与 Jordan Elliot Goodman 编），以及相关的《银行术语词典》第 6 版（Thomas P. Fitch 编）和《商业与经济术语词典》第 5 版（Jack P. Friedman 编）。

2. 若某术语及其可接受的定义未包含于 Barron's 系列词典之一，则 http://www.investopedia.com/dictionary/ 应为权威来源，但须满足许可要求。

3. 若某术语及其可接受的定义既不在 Barron's 系列词典中也不在 investopedia 中，则 http://www.bankersalmanac.com/addcon/dictionary/ 应为权威来源。

4. 若某术语在这些金融行业来源中没有可接受的定义、或不存在于这些金融行业来源中，则 http://www.merriam-webster.com 应为权威来源。

2　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 13 页] =====

5. 当金融行业术语的定义与另一行业中同一术语的定义发生冲突时，FIBO 中将采用金融行业的定义。

在所有情形下，定义的取材来源或改编来源均记录在该概念的注释元数据中。

## 2 一致性

### 2.1 存在一致性点的应用

本条款为下列类型的制品定义一致性点：

- FIBO 的技术应用，如逻辑数据模型、XML 模式、操作性本体、代码及其他技术制品

- FIBO 的扩展

- 供业务消费的 FIBO 表示

  - 以图的形式

  - 以电子表格或表格的形式

FIBO 技术应用的一致性是最重要的一致性点，因为它针对的核心问题是“与 FIBO 所定义的本体相一致”意味着什么。

注意，除一致的应用之外，还存在若干场景：有人可能将 FIBO 本体用作业务概念模型，同时运用自己的设计来满足其需求。对于一个人合法地开发常规数据库应用或操作性 OWL 本体、使之成为良好应用的每一种可能方式，不可能逐一定义具体的一致性点。

### 2.2 一致性点

这些一致性点由 [Foundations] 中更详细定义的 FIBO 通用一致性点应用于本规范中的各特定本体构成。

本规范具有下列一致性点。

#### 2.2.1 一致的技术应用

- 若某技术应用对于完整的 FIBO FBC 本体集合是 FIBO 模型一致（FIBO Model Conformant）†的，则该应用满足“完整 FIBO FBC 模型一致性”（Full FIBO FBC Model Conformance）。

- 若某技术应用对于某一特定的 FIBO FBC 本体是 FIBO 模型一致的，则该应用满足该特定本体的“FIBO FBC 本体一致性”（FIBO FBC Ontology Conformance）。因此，第 9、10 条款中的每个本体各有一个独立的一致性点。

† “FIBO 模型一致”在 [Foundations] 中定义。

#### 2.2.2 一致的扩展

- 若某本体对于 FBC 中的某本体是 FIBO 扩展一致（FIBO Extension Conformant）†的，且是 FIBO ODM 一致（FIBO ODM Conformant）†的，则它满足该本体的“ODM 中的 FIBO FBC 扩展”（FIBO FBC Extension in ODM）。若这对 FBC 中所有本体均成立，则它满足“ODM 中的 FIBO FBC 完整扩展”（FIBO FBC-Full Extension in ODM）。

金融行业业务本体：金融业务与商业，v1.0　3

===== [原文第 14 页] =====

- 若某本体对于 FBC 中的某本体是 FIBO 扩展一致†的，且是 FIBO OWL 一致（FIBO OWL Conformant）†的，则它满足该本体的“OWL 中的 FIBO FBC 扩展”（FIBO FBC Extension in OWL）。若这对 FBC 中所有本体均成立，则它满足“OWL 中的 FIBO FBC 完整扩展”（FIBO FBC-Full Extension in OWL）。

† “FIBO 扩展一致”“FIBO ODM 一致”和“FIBO OWL 一致”在 [Foundations] 中定义。

#### 2.2.3 一致的呈现

本 FBC 规范第 9、10 条款中各本体的一种呈现：

- 若它覆盖全部本体且是 FIBO 业务图一致（FIBO Business Diagram Conformant）†的，则为“FIBO FBC 业务图一致”（FIBO FBC Business Diagram Conformant）。

- 若它覆盖全部本体且是 FIBO 业务表一致（FIBO Business Table Conformant）†的，则为“FIBO FBC 业务表一致”（FIBO FBC Business Table Conformant）。

† “FIBO 业务图一致”和“FIBO 业务表一致”在 [Foundations] 中定义。

## 3 参考文献

### 3.1 规范性引用文献

下列规范性文献通过本文中的引用而构成本规范的条款。对于注明日期的引用，这些出版物随后的任何修改或修订均不适用。

| **参考文献** | **描述** |
|---|---|
| [Dublin Core] | DCMI 元数据术语（DCMI Metadata Terms），由都柏林核心元数据倡议（Dublin Core Metadata Initiative）于 2013-06-14 发布。见 http://www.dublincore.org/documents/dcmi-terms/。 |
| [DTV] | OMG 日期时间词汇表（Date Time Vocabulary）。见 http://www.omg.org/spec/DTV/。 |
| [FIBO BE] | 金融行业业务本体（FIBO）——业务实体（EDMC-FIBO/BE）。见 http://www.omg.org/spec/EDMC-FIBO/BE/，dtc/15-02-20 |
| [Foundations] | 金融行业业务本体（FIBO）——基础（EDMC-FIBO/FND）。见 http://www.omg.org/spec/EDMC-FIBO/FND/，dtc/14-12-04 |
| [ISO 704] | ISO 704:2000 术语工作——原则与方法（Terminology Work – Principles and Methods） |
| [ISO 1087] | ISO 1087-1:2000 术语——词汇表——第 1 部分：理论与应用（Terminology — Vocabulary — Part 1: Theory and application） |
| [MOF Core] | 元对象设施（Meta Object Facility，MOF™）核心，v2.5。见 http://www.omg.org/spec/MOF/2.5/。 |
| [MOF XMI] | MOF 2/XMI（XML 元数据交换，XML Metadata Interchange）映射规范，v2.5。见 http://www.omg.org/spec/XMI/2.5/。 |
| [ODM] | 本体定义元模型（Ontology Definition Metamodel，ODM），v1.1。见 http://www.omg.org/spec/ODM/1.1/。 |
| [OMG AB Specification Metadata] | OMG 架构委员会关于本体元数据规范的建议。见 http://www.omg.org/techprocess/ab/SpecificationMetadata.rdf |

4　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 15 页] =====

| **参考文献** | **描述** |
|---|---|
| [OWL 2] | OWL 2 Web 本体语言快速参考指南（第二版），W3C 推荐标准，2012 年 12 月 11 日。见 http://www.w3.org/TR/2012/REC-owl2-quick-reference-20121211/。 |
| [RDF Concepts] | RDF 1.1 概念与抽象语法（RDF 1.1 Concepts and Abstract Syntax）。Richard Cyganiak、David Wood、Markus Lanthaler 编。W3C 推荐标准，2014 年 2 月 25 日。最新版本见 http://www.w3.org/TR/rdf11-concepts//。 |
| [RDF Schema] | RDF Schema 1.1。Dan Brickley 与 R.V. Guha 编。W3C 推荐标准，2014 年 2 月 25 日。最新版本见 http:// www.w3.org/TR/rdf-schema/。 |
| [SKOS] | SKOS 简单知识组织系统参考（SKOS Simple Knowledge Organization System Reference），W3C 推荐标准，2009 年 8 月 18 日。见 http://www.w3.org/TR/2009/REC-skos-reference-20090818/。 |
| [UML2] | 统一建模语言（Unified Modeling Language™，UML®），版本 2.5。见 http://www.omg.org/spec/UML/2.5/。 |
| [Unicode] | Unicode 标准（The Unicode Standard），版本 3，Unicode 联盟（The Unicode Consortium），Addison-Wesley，2000 年。ISBN 0-201-61633-5，随新版本的发布不时更新。（最新版本及 Unicode 标准各版本与 Unicode 字符数据库版本的更多信息见 http:// www.unicode.org/unicode/standard/versions/。） |
| [UTF-8] | RFC 3629：UTF-8, a transformation format of ISO 10646。F. Yergeau。IETF，2003 年 11 月，http://www.ietf.org/rfc/rfc3629.txt |
| [W3C Datatypes in RDF and OWL] | RDF 和 OWL 中的 XML 模式数据类型（XML Schema Datatypes in RDF and OWL），W3C 工作组说明（Working Group Note），2006 年 3 月 14 日。见 http://www.w3.org/TR/2006/NOTE-swbp-xsch-datatypes-20060314/。 |
| [XML Schema Datatypes] | XML 模式第 2 部分：数据类型（XML Schema Part 2: Datatypes）。W3C 推荐标准，2004 年 10 月 28 日。最新版本见 http://www.w3.org/TR/xmlschema-2/。 |

### 3.2 非规范性引用文献

下列说明性文献在本文中或附录的部分中被引用。

| **参考文献** | **描述** |
|---|---|
| [ISO 10962] | ISO 10962:2015 证券及相关金融工具——金融工具分类（CFI 代码）（Securities and related financial instruments -- Classification of financial instruments (CFI code)） |
| [DL Handbook] | 描述逻辑手册：理论、实现与应用（THE DESCRIPTION LOGIC HANDBOOK: Theory, implementation, and applications）。Baader、McGuinness、Nardi、Patel-Schneider 编。剑桥大学出版社，英国剑桥，2003 年。 |
| [FIBIM] | ISO TC68/SC4/WG11 文件 N012 版本 3 |

金融行业业务本体：金融业务与商业，v1.0　5

===== [原文第 16 页] =====

## 4 术语与定义

内容（Content）

主题材料或元内容。

业务概念模型（Business conceptual model）

一种只表示业务主题材料、而不涉及任何解决方案设计或数据模型表示的模型。

本体（Ontology）

一种概念化的形式化。就本规范而言，该形式化采用 OWL，并以 ODM 作为其呈现手段；该概念化即业务主题材料的概念化。

操作性本体（Operational Ontology）

预期在某应用中使用的本体。

主题材料（Subject matter）

关于论域中事物的信息；构成口语、书面语或艺术表达或再现之基础的基本事实、数据或观念；尤指（常指）：与形式相对的实质，特别是艺术或文学作品中的实质。

分类体系（Taxonomy）

彼此处于某种分类关系之中的术语集合。

## 5 符号与缩写

### 5.1 符号

本规范未引入任何符号。

### 5.2 缩写

本规范全文使用下列缩写：

- IRI——国际化（统一）资源标识符（Internationalized (Uniform) Resource Identifier）

- LEI——法律实体标识符（Legal Entity Identifier）

- OWL——Web 本体语言（Web Ontology Language）

- ODM——本体定义元模型（Ontology Definition Metamodel）

- RDF——资源定义框架（Resource Definition Framework）

- SME——主题专家（Subject Matter Expert）

- UML——统一建模语言（Unified Modeling Language）

- URI——统一资源标识符（Uniform Resource Identifier）

- URL——统一资源定位符（Uniform Resource Locator）

- XMI——XML 元数据交换（XML Metadata Interchange）

- XML——可扩展标记语言（eXtensible Markup Language）

仅在本规范各附录中使用的其他符号和缩写见相应附录。

6　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 17 页] =====

## 6 补充信息

### 6.1 受众

本规范具有下列受众：

- 标准社群

- 金融行业业务与监管社群

- 信息技术（IT）架构师

- 分类学者与本体学者

#### 6.1.1 标准社群

该受众应能够跟踪并验证本规范记录本文所定义各模型（本体）的方式。

#### 6.1.2 金融行业业务与监管社群

如一致性一节（第 2 条款）所述，本规范定义概念、这些概念之间的关系、细化这些概念含义的逻辑语句，以及将那些概念实例化的知名个体（例如特定的监管机构、中央银行和注册库），供业务主题专家使用。某些图中可能有技术细节，表格中也可能有并非面向该受众的逻辑表达式，但各图附表中的概念与注释（包括定义、示例、解释性注释等）对该受众而言应是可消费且相关的。

#### 6.1.3 信息技术（IT）架构师、企业架构师与开发者

这些受众包括但不限于：

- 工具供应商与开发者

- 应用与内容提供方/增强内容提供方

- 业务分析师——包括银行业界的业务分析师、业务架构师、流程工程师、元数据与数据治理专家等

- IT 与技术管理人员

“架构”一节的主要内容预期供这些受众及“分类学者与本体学者”受众阅读和理解。

#### 6.1.4 分类学者与本体学者

本规范中的大部分材料预期供负责为企业开发分类体系和本体的人员阅读和理解。此类人员必须熟悉一阶逻辑、描述逻辑，以及 RDF [RDF Concepts] 和 OWL [OWL 2] 语言的 W3C 规范族。他们还应熟悉这些语言的本体定义元模型 [ODM] 表示。对本受众而言，整部规范都很重要，包括与一致性相关的细节（第 2 条款）、架构与总体方法（第 8 条款），尤其是本体的内容（第 9 条款）。

金融行业业务本体：金融业务与商业，v1.0　7

===== [原文第 18 页] =====

### 6.2 致谢

提交本规范的组织如下：

- 企业数据管理协会（Enterprise Data Management Council）

下列公司为本规范内容及架构的开发提供了重要的专业知识和资源：

- Adaptive Inc.

- Bloomberg LP（彭博）

- Citigroup Inc.（花旗集团）

- Credit Suisse（瑞士信贷）

- Deutsche Bank（德意志银行）

- Fidelity Investments（富达投资）

- Global LEI Foundation / Tahoe Blue Ltd（全球 LEI 基金会）

- Goldman Sachs（高盛）

- MphasiS

- No Magic

- Nordea Bank AB（北欧联合银行）

- State Street（道富银行）

- Thematix Partners LLC

- Wells Fargo（富国银行）

- Wizdom Systems, Inc.

- Working Ontologist

### 6.3 记法

本文所含各图均为 ODM 一致的 UML 图，换言之，它们符合 OMG 本体定义元模型 [ODM] 规范中规定的 RDF 与 OWL 的 UML 档案（profile）。这包括所提供各图中使用的 UML 构造型（stereotype）集合及图形记法。

这些图所采用的配色方案包括：

- 基本 OWL 类：白色表示在当前（本地）本体中定义的类，琥珀色表示在某个被导入（被引用）本体中定义的类

- OWL 限制类及其他类表达式（并、交、补）：绿色

- OWL 对象属性：蓝色

- OWL 数据属性：深灰色

- OWL 数据类型：粉色

- OWL 个体：浅灰色

在本规范（及其所依赖的各 FIBO 规范）语境中，模块（module）是一组本体，其相对于 FBC 命名空间组织为一个子域，并从文件管理角度组织为一个文件夹。本规范的三个模块各包含一个或多个本体，这三个模块是 FinancialInstruments（金融工具）、FunctionalEntities（功能实体）和 ProductsAndServices（产品与服务）。每个模块有一个“关于”（about）文件，以表格形式提供关于该模块的元数据。给定模块中的每个主要本体均定义为 ODM 一致的 UML 模型，并同时以 OWL 定义（“关于”文件除外，它仅以 RDF/XML 表达）。规范性本体以 ODM XMI（即符合 ODM 的 RDF 与 OWL 元模型的 XMI）、

8　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 19 页] =====

ODM UML XMI（即符合 ODM 规范中 RDF 与 OWL 的 UML 档案的 XMI）以及 RDF/XML 序列化的 OWL 2 表达。

用于表示描述逻辑表达式的记法（即类明细表中包含本体细节的那些表达式所在“父类”列内的表达式）与《描述逻辑手册》[DL Handbook] 中定义的记法一致。表 6.1 描述了其中一些基础内容。注意，这并非详尽无遗，仅包括 FIBO FBC 规范中使用的主要模式，尤其是属性限制方面的模式。

表 6.1 描述逻辑表达式记法

| **构造** | **描述** | **记法** |
|---|---|---|
| **布尔连接词与枚举** | | |
| 交（intersection） | 两个类的交恰由同时是这两个类的实例的那些个体组成。 | C ∩ D |
| 并（union） | 两个类的并包含至少属于这两个类之一的每一个个体。 | C ∪ D |
| 枚举（enumeration） | 枚举通过逐一列举其全部实例来定义一个类。 | oneOf (i₁, i₂, i₃, … iₙ) |
| **属性限制** | | |
| 全称量化（universal quantification） | 全称量化用于描述这样一个类：其所有相关个体都必须是某给定类的实例（即 OWL 中的 allValuesFrom）。 | ∀R.C，其中 R 是关系（属性），C 是约束相关个体全部取值的那个类 |
| 存在量化（existential quantification） | 存在量化用于将一个类定义为所有这样的个体的集合：它们经某特定属性至少与某一个某类的实例相连（即 OWL 中的 someValuesFrom）。 | ∃R.C，其中 R 是关系（属性），C 是约束相关个体部分取值的那个类 |
| 个体值（individual value） | 个体值限制用于描述与某一个特定个体相关联的个体所构成的类（即 OWL 中的 hasValue）。 | ∀R.I，其中 R 是关系（属性），I 是该个体 |
| 精确基数（exact cardinality） | 基数（数目）限制通过限制角色（关系，或 OWL 中的属性）填充子集合的基数来定义类。精确基数限制将可能填充子的基数限定为恰为指定的数目。 | = n R（非受限限制）；= n R.C（受限限制，即含 onClass 或 onDataRange） |
| 最大基数（maximum cardinality） | 最大基数限制将可能填充子的基数限定为至多指定的数目（含）。 | ≤ n R（非受限限制）；≤ n R.C（受限限制） |
| 最小基数（minimum cardinality） | 最小基数限制将可能填充子的基数限定为至少指定的数目（含）。 | ≥ n R（非受限限制）；≥ n R.C（受限限制） |
| **类公理** | | |
| 等价类（equivalent classes） | 若两个类恰含相同的个体，则认为它们等价。 | C ≡ D |

金融行业业务本体：金融业务与商业，v1.0　9

===== [原文第 20 页] =====

| 不相交类（disjoint classes） | 不相交意味着属于一个类即明确排除属于另一个类。 | C ¬ D |

在本文各表针对限制的表格表示中，图所示限制的标识符以括号形式紧跟在逻辑表达式之后。这些标识符不属于逻辑的一部分，纳入它们是为了便于比对。这些标识符依照 FIBO《基础》[Foundations] 规范中确立的先例命名，即本体的命名空间前缀后接一个唯一编号。此外，某些限制是嵌套的，其中嵌入（嵌套）限制的内容也以括号形式包含在内。在这些情况下，所有标识符均以括号形式紧跟在复杂限制的完整规定之后一并给出。还要注意，在存在括号嵌套元素的复杂限制情形中，用作属性与角色填充子之间分隔符的“点记法”被嵌入的括号式填充子定义所取代。从描述逻辑的视角看，“角色”本质上就是 OWL 中的属性，而角色“填充子”（filler）是在给定公理（即某限制或其他逻辑表达式）中为该角色提供取值的类或个体。

对 FIBO 中规定的绝大多数属性限制而言，这些限制被定义为类成员资格的必要条件，而非充分条件。因此，各表默认以必要条件为准，仅当某限制施加的是充分条件时才会予以说明。

10　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 21 页] =====

## 7 引言

### 7.1 规范概述

如范围（第 1 条款）所述，金融业务与商业（FBC）规范覆盖后续众多相互依赖、面向主题的 FIBO 规范进行整合所需的金融领域术语。为反映代表相互依存主题领域的多个并行开发团队而演进的设计方法带来了不少互操作性挑战，从而需要一组既具统领性又具领域特定性的概念，可用作跨越这些主题的桥接术语。最重要的桥接概念之一是“金融工具”。FBC 定义“金融工具”等概念所采取的方法，是提供恰到好处的脚手架以支持各规范之间的桥接，而不对定义作过度约束，从而尽可能限制脆性。

FBC 遵循 1.3 中就定义开发给出的指导。本规范以统一建模语言（UML）作为主要建模语言与记法进行开发和维护，并经由本体定义元模型（ODM）1.1 版中 RDF（资源描述框架）与 OWL（Web 本体语言）的构造型加以特化并保持与其一致。构成本规范的各本体（包括对 FIBO《基础》规范的修订）还体现了 OMG 架构委员会的元数据建议，并为此使用了发布在 OMG 网站上的 SpecificationMetadata 本体。该建议在 FIBO《基础》中通过注释词汇表（AnnotationVocabulary）得到扩展，后者在本文中亦被广泛使用。

机器可读交付物包括：XMI 文件形式的 ODM 一致模型（“ODM XMI”，体现 ODM 的 RDF 与 OWL 元模型）、应用了 ODM 构造型的 XMI 文件形式的序列化 UML（“UML XMI”），以及 RDF/XML 语法序列化的 OWL 本体。这些交付物在附录 A 中进一步描述。

### 7.2 使用场景

若干场景被用于驱动开发过程，并受本规范支持。这些场景包括：

- 提供表示金融工具、金融服务提供方、监管者、注册库以及金融产品与服务的形式化定义，供作为业务词汇表内容参考，并用于规范整合以及金融应用中的集成目的。

- 基于 (1) 注册标识符（例如法律实体设立（公司、有限责任公司或其他业务实体）以及在全局 LEI 注册库中注册的法律实体标识符），或 (2) 功能实体标识符（例如银行特许编号、FDIC 或其他保险提供方证书编号、电汇路由号码等）的对手方识别。

- 依据监管者是谁、依据其提供的服务、或依据其销售的金融工具种类来识别法律实体的应用。

- KYC——“了解你的客户”场景，要求识别参与特定交易的各实体。

- 领域特定的 FIBO 扩展，需要这些共同概念作为进入 FIBO 基础层的“挂钩”。

金融行业业务本体：金融业务与商业，v1.0　11

===== [原文第 22 页] =====

本页有意留白。

12　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 23 页] =====

## 8 架构

### 8.1 概述

模块化本体架构的总体方法在 FIBO《基础》[Foundations] 规范中给出。金融业务与商业（FBC）规范利用了该模块化方法与架构。它在《基础》和《业务实体》规范之上扩展了三个附加模块：(1) 金融工具（Financial Instruments）；(2) 功能实体（Functional Entities），它扩展 [FIBO BE] 中的功能实体模块；(3) 产品与服务（Products and Services），它扩展 [Foundations] 中的产品与服务模块。

### 8.2 对其他 FIBO 规范的依赖

如上所述，FBC 扩展了《基础》[Foundations] 与《业务实体》[FIBO BE] 两规范中定义的概念。《基础》各本体包含诸如合同之类的法律概念、诸如产品与服务提供之类的业务概念、以及分类方案、标识方案、日期与时间等一般概念。FBC 还大量取用 [FIBO BE] 中定义法律实体与功能实体的概念，用以描述金融服务提供方、监管者、注册管理机构等。

### 8.3 FBC 词汇表的“关于”文件

FBC（以及所有 FIBO 规范）的“关于”文件提供描述 FBC 及其各模块的内容，对本文规范中的内容形成补充，并在某些情况下以 RDF/XML 元数据的形式与其重复。设计这些文件的目的：(1) 为直接下载机器可读内容（经由内容协商）、并将其导入能够解释和显示这些文件的工具的人们，描述该规范的机器可读内容；(2) 供在 OMG 网站上为本规范文档打标签之用；(3) 就 AboutFBC-1.0.rdf 而言，提供一个导入其余所有文件（包括全部 FND 和 BE）的高层本体，以便利使用。

### 8.4 命名空间定义

FBC 所需使用的对应于外部元素的命名空间和前缀，包括 FIBO《基础》与《业务实体》规范中列出的全部命名空间和前缀。表 8.1 列出 FBC 所依赖的、FIBO 之外的前缀和命名空间。表 8.2 提供使用《基础》规范所需的前缀和命名空间，表 8.3 提供使用《业务实体》规范所需的前缀和命名空间（为方便起见在此重复给出）。表 8.1、表 8.2、表 8.3 及表 8.4 中给出的前缀被认为是规范性的，任何一致的扩展都必须使用这些前缀。注意，本文给出的《基础》与《业务实体》命名空间不包括这两份规范的“关于”文件，因为它们不在 FBC 各本体的导入闭包之内。

表 8.1 被引用/外部词汇表的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| rdf | http://www.w3.org/1999/02/22-rdf-syntax-ns# |
| rdfs | http://www.w3.org/2000/01/rdf-schema# |
| owl | http://www.w3.org/2002/07/owl# |
| xsd | http://www.w3.org/2001/XMLSchema# |
| dct | http://purl.org/dc/terms/ |
| skos | http://www.w3.org/2004/02/skos/core# |

金融行业业务本体：金融业务与商业，v1.0　13

===== [原文第 24 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| sm | http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| lcc-lr | http://www.omg.org/spec/LCC/Languages/LanguageRepresentation/ |
| lcc-639-1 | http://www.omg.org/spec/LCC/Languages/ISO639-1-LanguageCodes/ |
| lcc-cr | http://www.omg.org/spec/LCC/Countries/CountryRepresentation/ |
| lcc-3166-1 | http://www.omg.org/spec/LCC/Countries/ISO3166-1-CountryCodes/ |

表 8.2 FIBO《基础》的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-fnd-acc-aeq | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AccountingEquity/ |
| fibo-fnd-acc-cur | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |
| fibo-fnd-acc-4217 | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/ISO4217-CurrencyCodes/ |
| fibo-fnd-aap-agt | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |
| fibo-fnd-aap-ppl | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/ |
| fibo-fnd-agr-agr | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |
| fibo-fnd-agr-ctr | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/ |
| fibo-fnd-arr-arr | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/ |
| fibo-fnd-arr-cls | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/ClassificationSchemes/ |
| fibo-fnd-arr-cd | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes/ |
| fibo-fnd-arr-doc | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/ |
| fibo-fnd-arr-id | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/ |
| fibo-fnd-dt-bd | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates/ |
| fibo-fnd-dt-fd | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/ |
| fibo-fnd-dt-oc | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences/ |
| fibo-fnd-gao-gl | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/ |
| fibo-fnd-gao-obj | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Objectives/ |
| fibo-fnd-law-jur | http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/ |
| fibo-fnd-law-lcap | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |
| fibo-fnd-law-cor | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |
| fibo-fnd-org-fm | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |
| fibo-fnd-org-lg | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/LegitimateOrganizations/ |
| fibo-fnd-org-org | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |
| fibo-fnd-oac-ctl | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Control/ |

14　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 25 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-fnd-oac-own | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/ |
| fibo-fnd-oac-oac | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/OwnershipAndControl/ |
| fibo-fnd-pty-pty | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |
| fibo-fnd-pty-rl | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/ |
| fibo-fnd-plc-adr | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/ |
| fibo-fnd-plc-cty | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/ |
| fibo-fnd-plc-fac | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Facilities/ |
| fibo-fnd-plc-loc | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |
| fibo-fnd-plc-vrt | http://www.omg.org/spec/EDMC-FIBO/FND/Places/VirtualPlaces/ |
| fibo-fnd-pas-psch | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/PaymentsAndSchedules/ |
| fibo-fnd-pas-pas | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/ProductsAndServices/ |
| fibo-fnd-qt-qtu | http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |
| fibo-fnd-rel-rel | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/ |
| fibo-fnd-utl-alx | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics/ |
| fibo-fnd-utl-av | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |
| fibo-fnd-utl-bt | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/ |

表 8.3 FIBO《业务实体》的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-be-corp-corp | http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/ |
| fibo-be-fct-fct | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/FunctionalEntities/ |
| fibo-be-fct-pub | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers |
| fibo-be-le-cb | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/ |
| fibo-be-le-fbo | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/ |
| fibo-be-le-lp | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |
| fibo-be-le-lei | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LEIEntities/ |
| fibo-be-oac-cpty | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/ |
| fibo-be-oac-cctl | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl/ |
| fibo-be-oac-cown | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership/ |
| fibo-be-oac-exec | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives/ |

金融行业业务本体：金融业务与商业，v1.0　15

===== [原文第 26 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-be-oac-opty | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/ |
| fibo-be-ptr-ptr | http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships/ |
| fibo-be-tr-tr | http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts/ |

如《基础》[Foundations] 规范所述，FIBO 采用的命名空间方法以 OMG 指南为依据，构造方式如下：

- 标准前缀 http://www.omg.org/spec/

- 族名 EDMC-FIBO

- 规范缩写：本规范为 FBC

- 模块名

- 本体名

注意，FIBO 各本体的 URI/IRI 策略采用“斜杠”而非“井号”方式，以便容纳服务器端应用。命名空间前缀的构造方式如下，各组成部分以“-”分隔：

- 规范族名 fibo

- 规范缩写：fbc

- 模块名的缩写

- 本体名的缩写

对应于 FIBO 金融业务与商业（FBC）各主要本体的命名空间和前缀汇总于表 8.4。该表按模块给出，模块内按字母顺序排列，并不意图展示导入关系。该表包括作为本规范机器可读交付物一部分的各“关于”文件的命名空间定义，但这些文件不在各主要本体的导入闭包之内。

表 8.4 FIBO 金融业务与商业（FBC）的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-fbc | http://www.omg.org/spec/EDMC-FIBO/FBC/AboutFBC/ |
| fibo-fbc-1.0 | http://www.omg.org/spec/EDMC-FIBO/FBC/1.0/AboutFBC-1.0/ |
| fibo-fbc-fi-mod | http://www.omg.org/spec/EDMC-FIBO/FBC/FinancialInstruments/AboutFinancialInstruments/ |
| fibo-fbc-fi-fi | http://www.omg.org/spec/EDMC-FIBO/FBC/FinancialInstruments/FinancialInstruments/（译注：此 URL 在原文中跨第 26、27 两页排版） |

16　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 27 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-fbc-fct-mod | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/AboutFBCFunctionalEntities/ |
| fibo-fbc-fct-breg | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/BusinessRegistries/ |
| fibo-fbc-fct-fse | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities/ |
| fibo-fbc-fct-mkt | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/Markets/ |
| fibo-fbc-fct-ra | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/ |
| fibo-fbc-fct-rga | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/ |
| fibo-fbc-pas-mod | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/AboutProductsAndServices/ |
| fibo-fbc-pas-fpas | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/ |
| fibo-fbc-pas-caa | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/ClientsAndAccounts/ |

对应于第 10 条款规定的特定司法管辖区 FIBO 金融业务与商业（FBC）本体的命名空间和前缀汇总于表 8.5。这些本体包含在功能实体模块的各子文件夹中。

表 8.5 FIBO 金融业务与商业（FBC）特定司法管辖区本体的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-fbc-fct-usfse | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities/ |
| fibo-fbc-fct-usjrga | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies/ |
| fibo-fbc-fct-cafse | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities/ |
| fibo-fbc-fct-cajrga | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies/ |

金融行业业务本体：金融业务与商业，v1.0　17

===== [原文第 28 页] =====

本页有意留白。

18　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 29 页] =====

## 9 与司法管辖区无关的本体

### 9.1 概述

本条款定义构成本金融业务与商业（FBC）规范中与司法管辖区无关内容的各本体所规定的术语、定义、关系及附加逻辑。

### 9.2 模块：金融工具

表 9.1 金融工具模块元数据

| **元数据术语** | **取值** |
|---|---|
| sm:moduleName | FinancialInstruments |
| sm:moduleAbbreviation | FIBO-FBC-FI |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含描述通用金融工具的本体，即描述协议、合同、票据、权益、期权、债务工具等的本体，其中一些可以是可转让的。 |

#### 9.2.1 本体：金融工具

本本体定义与一般金融工具相关的根本概念，并针对受更具体监管的那些金融工具（例如权益类工具、期权、债务工具等）加以定义，其中一些可以是可转让的。

表 9.2 金融工具本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | FinancialInstruments.rdf |
| sm:fileAbbreviation | fibo-fbc-fi-fi |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FinancialInstruments/FinancialInstruments/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FinancialInstruments/FinancialInstruments/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/BusinessRegistries/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/Markets/ |

金融行业业务本体：金融业务与商业，v1.0　19

===== [原文第 30 页] =====

[图] 原文第 30 页为整页插图（图题：图 9.1 —— 金融工具概念层次结构），图见原文档

图 9.1 描绘了本本体中的基本概念，包括主继承层次结构与不相交关系。注意，如 6.3 所述，白色的类是金融工具本体本地的类，琥珀色的类是从 FIBO 其他地方导入的类，其来源本体显示在类框中类名下方的圆括号内。

20　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 31 页] =====

[图] 原文第 31 页为整页插图（图题：图 9.2 —— 金融工具的定义），图见原文档

FinancialInstrument 的主要属性与限制示于图 9.3。图 9.4 给出金融工具标识符的相应定义。

金融行业业务本体：金融业务与商业，v1.0　21

===== [原文第 32 页] =====

[图] 原文第 32 页为整页插图（图题：图 9.3 —— 金融工具标识符的定义），图见原文档

FinancialInstrumentIdentifier 的主要限制——即它标识至少一个金融工具——示于图 9.4。注意，金融工具标识符（financial instrument identifier）依 OMG《金融工具全球标识符》（Financial Instrument Global Identifier，FIGI）规范给出的定义定义，且这两个标识符可依给定应用或用例的需要一同使用或被设为彼此等价。图 9.5 给出证券（security）的定义，证券是金融工具的一种。

22　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 33 页] =====

[图] 原文第 33 页为整页插图（图题：图 9.4 —— 证券的定义），图见原文档

如图 9.4 所示，证券（Security）是恰好在一个司法管辖区（Jurisdiction）内法律登记且可转让的金融工具（FinancialInstrument）。证券亦可在市场（Market）中交易。

金融行业业务本体：金融业务与商业，v1.0　23

===== [原文第 34 页] =====

[图] 原文第 34 页为整页插图（图题：图 9.5 —— 发行人的定义；图 9.6 —— 基本证券交易的定义），图见原文档

图 9.5 给出发行人（Issuer）的定义，发行人是作为某金融工具当事方的一种合同发起方（ContractOriginator）。

如图 9.6 所示，证券交易适用于某一金融工具。表 9.3 提供金融工具本体的定义及其他注释。

24　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 35 页] =====

表 9.3 金融工具本体明细

（译注：提取稿中本表“注释”栏与“类表达式”栏的文字存在跨栏交错，译文已按栏归位；提取稿中佚失的量词符号 ∀/∃ 已按上下文恢复。）

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CashInstrument（现金工具） | 定义：一种其价值由市场直接确定、且能够快速变现而对其所获价格影响极小的金融工具。编辑注释：从 FIBO 的建模视角看，这些是独立实体；与之对应的相对实体应为流动性资产（liquid asset）。因此，依 IASB 国际会计指引，现金工具与衍生工具不相交。范围注释：现金工具可分为两个子组：证券，以及贷款和存款等其他现金工具。改编自：http://www.investopedia.com/terms/l/liquidasset.asp；改编自：http://definitions.uslegal.com | 父类：FinancialInstrument |
| CommodityInstrument（大宗商品工具） | 定义：一种表示对某大宗商品（如煤、石油、贵金属、牲畜、农产品等）所有权的金融工具。定义来源：Citigroup Inc.（花旗集团） | 父类：FinancialInstrument |
| CurrencyInstrument（货币工具） | 定义：用于货币交易目的的金融工具。示例：货币的示例包括英镑、美元、欧元。货币工具的一个示例是即期货币工具。范围注释：货币工具的每个实例与其关联货币具有一对一关系。改编自：Parameswaran, Sunil. Fundamentals of Financial Instruments: An Introduction to Stocks, Bonds, Foreign Exchange, and Derivatives. John Wiley and Sons (Asia) Pte. Lte., Singapore, 2011. | 父类：FinancialInstrument |
| DebtInstrument（债务工具） | 定义：一种证明发行人按所定条款欠持有人钱款的金融工具。改编自：ISO 10962, Securities and related financial instruments - Classification of Financial Instruments (CFI code), Second edition, 2001-05-01. | 父类：FinancialInstrument |

金融行业业务本体：金融业务与商业，v1.0　25

===== [原文第 36 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DerivativeInstrument（衍生工具，又称 derivative contract，衍生合同） | 定义：一种赋予其所有人某些权利或义务、其价值衍生自一项或多项标的资产的金融工具。示例：衍生工具的三大类别是 (1) 远期与期货合同、(2) 期权合同和 (3) 互换。最常见的标的资产包括股票、债券、大宗商品、货币、利率和市场指数。解释性注释：衍生合同之所以可得，有赖于作为此类协议书写基础的单项标的资产或资产组合的市场的存在。衍生工具本身只是两方或多方之间的一份合同。其价值由标的资产的波动决定。大多数衍生工具的特点是高杠杆。范围注释：可依衍生工具是在交易所交易还是场外交易（OTC）对其加以刻画。改编自：Parameswaran, Sunil. Fundamentals of Financial Instruments: An Introduction to Stocks, Bonds, Foreign Exchange, and Derivatives. John Wiley and Sons (Asia) Pte. Lte., Singapore, 2011.；改编自：http://www.investopedia.com/ | 父类：FinancialInstrument；类公理：¬ CashInstrument |
| Entitlement（权利凭证，又称 entitlement、right，权利） | 定义：一种给予持有人按所定条款认购或收取特定资产之特权的金融工具。定义来源：ISO 10962, Securities and related financial instruments - Classification of Financial Instruments (CFI code), Second edition, 2001-05-01. | 父类：DerivativeInstrument |
| EquityInstrument（权益工具） | 定义：一种表示对某实体或资产池所有权的金融工具。定义来源：ISO 10962, Securities and related financial instruments - Classification of Financial Instruments (CFI code), Second edition, 2001-05-01. | 父类：Security |

26　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 37 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FinancialInstrument（金融工具） | 定义：一种书面合同，它既引致一个实体的金融资产、又引致另一个实体的金融负债或权益工具。解释性注释：可以把金融工具视为一个模板，它定义一种编排结构，该结构尚需以条款和参数加以充实，方能确立该合同类型的一个具体实例。示例：金融工具类别的示例包括：现金、对某实体所有权的凭证、或收取（或交付）现金或另一金融工具的合同权利。改编自：http://ec.europa.eu/internal_market/accounting/docs/consolidated/ias32_en.pdf | 父类：WrittenContract；属性限制：∃ isIdentifiedBy.FinancialInstrumentIdentifier（fibo-fbc-fi-fi-01）；属性限制：∀ hasIssuer.Issuer（fibo-fbc-fi-fi-02）；属性限制：≥ 0 isLegallyRecordedIn.Jurisdiction（fibo-fbc-fi-fi-03）；属性限制：= 1 isTransferable.boolean（fibo-fbc-fi-fi-04） |
| FinancialInstrumentIdentifier（金融工具标识符） | 定义：某一金融工具的标识符。范围注释：金融工具的标识符可包括 ISIN、Sedol、CUSIP、BBGID、FIGI，或其他大约在工具本身发行之时、依工具种类及其发行所在司法管辖区而发行的标识符。改编自：OMG Financial Instrument Global Identifier (FIGI) Specification，见 http://www.omg.org/spec/FIGI/。 | 父类：Identifier；属性限制：∃ identifies.FinancialInstrument（fibo-fbc-fi-fi-05） |
| Future（期货） | 定义：一种合同，规定买方有义务在未来收取、卖方有义务在未来交付指定资产，价格为约定价格。定义来源：ISO 10962, Securities and related financial instruments - Classification of Financial Instruments (CFI code), Second edition, 2001-05-01. | 父类：DerivativeInstrument |

金融行业业务本体：金融业务与商业，v1.0　27

===== [原文第 38 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Issuer（发行人） | 定义：发行（或在正式申报中提议发行）任何金融工具的任何参与方，其中参与方可以是自然人、公司、政府或政府的行政区划、机构或工具机构（instrumentality）。解释性注释：就证券存单、表决权信托证书或担保信托证书而言，或就不设董事会或属于固定型、受限管理型或单位型的非公司制投资信托的权益证书或份额而言，“发行人”一语指按照据以发行此类证券的信托或其他协议或文书的条款，履行交存人或管理人的行为并承担其义务的一人或多人；但就连设备信托证书或类似证券而言，“发行人”一语指正在或将要使用该设备或财产的人。改编自：《1934 年证券交易法》（Securities Exchange Act of 1934），2012 年 8 月 12 日修订版 | 父类：ContractOriginator；属性限制：∃ isPlayedBy (∃ isAPartyTo.FinancialInstrument)（fibo-fbc-fi-fi-09、fibo-fbc-fi-fi-10）；属性限制：= 1 hasIdentity.FormallyConstitutedOrganization（fibo-fbc-fi-fi-08） |
| Option（期权） | 定义：一种合同，授予持有人在未来的某一时刻或某段时间之内、按预定价格或公式购买或出售指定资产的特权之一。定义来源：ISO 10962, Securities and related financial instruments - Classification of Financial Instruments (CFI code), Second edition, 2001-05-01. | 父类：DerivativeInstrument |
| SecuritiesTransaction（证券交易） | 定义：表示买入或卖出证券之订单执行情况的交易事件。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：TransactionEvent；属性限制：∃ appliesTo.FinancialInstrument（fibo-fbc-fi-fi-11） |

28　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 39 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Security（证券，又称 negotiable security，可转让证券） | 定义：可买卖的可转让金融工具。解释性注释：证券可以是任何票据、股票、库存股、证券期货、基于证券的互换、债券、信用债券、任何利润分享协议中的或任何石油、天然气或其他矿产特许权使用费或租赁之中的权益证书或参与证书、任何担保信托证书、设立前证书或认股凭证、可转让份额、投资合同、表决权信托证书、证券存单、针对任何证券、存单或证券组或证券指数（包括其中的任何权益或基于其价值的任何权益）的任何看跌期权、看涨期权、跨式组合、期权或特权、在全国性证券交易所订立的与外币有关的任何看跌期权、看涨期权、跨式组合、期权或特权，或一般而言任何通常被称为证券的工具，或对上述任何一项的权益证书或参与证书、其临时或中期证书、其收据、或认购或购买上述任何一项的认股权证或权利；但不包括货币，也不包括发行时到期日不超过九个月（不含宽限日）的任何票据（note）、汇票（draft）、汇票（bill of exchange）或银行承兑（bankers' acceptance），以及到期日同样受限的任何续期。解释性注释：证券可以场外交易，或通过交易所交易，或经由某个其他交易场所（如电子交易平台）交易。改编自：《1934 年证券交易法》（Securities Exchange Act of 1934），2012 年 8 月 12 日修订版 | 父类：FinancialInstrument；属性限制：∀ isTransferable.true（fibo-fbc-fi-fi-07）；属性限制：= 1 isLegallyRecordedIn.Jurisdiction（fibo-fbc-fi-fi-06） |
| StandardizedTermsSet（标准化条款集） | 定义：由某一机构发布的、能够经协议纳入合同的一组标准化条款。 | 父类：ContractTermsSet |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasIssuer（有发行人） | 定义：将某一工具与发行它的参与方相关联。 | 父属性：hasPartyInRole；定义域：FinancialInstrument；值域：Issuer |
| hasPrincipalExecutiveOfficeAddress（有主要执行官办公室地址） | 定义：将某一组织（具体而言是某金融工具的发行人）与其主要执行官地址相关联，此为该工具的发行所必需。 | 定义域：FormallyConstitutedOrganization；值域：RegistrationAddress |
| hasValueExpressedIn（以……货币计值） | 定义：将某一工具与其价值通常以之表示的货币相关联。解释性注释：它应为发行之时申报的同一货币。 | 父属性：has；定义域：FinancialInstrument；值域：Currency |

金融行业业务本体：金融业务与商业，v1.0　29

===== [原文第 40 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isLegallyRecordedIn（法律登记于） | 定义：为监管和/或税务目的而法律登记该金融工具的司法管辖区（国家、县、州、省、市）。 | 父属性：hasGoverningJurisdiction；定义域：FinancialInstrument；值域：Jurisdiction |
| isTransferable（是否可转让） | 定义：指明某一特定金融工具是否可转让。 | 定义域：FinancialInstrument；值域：boolean |
| mayBeTradedIn（可在……交易） | 定义：可选地标识某一证券可在其中交易的一个或多个市场。 | 定义域：Security；值域：Market |

### 9.3 模块：功能实体

表 9.4 功能实体模块元数据

| **元数据术语** | **取值** |
|---|---|
| sm:moduleName | FunctionalEntities |
| sm:moduleAbbreviation | FIBO-FBC-FCT |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含描述依其功能（而非其形式）界定的实体的本体。这些实体包括诸如金融机构（例如银行、投资公司和保险公司）之类的服务提供方、政府监管与注册机构，以及依其在某一过程中的功能描述的实体（如清算所）。 |

#### 9.3.1 本体：业务注册库

本本体扩展注册管理机构本体，定义特定种类的注册库，例如业务实体注册库、各类标识符与代码的注册库，以及基于司法管辖区、监管者及其所提供服务而设的金融机构注册库。

30　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 41 页] =====

表 9.5 业务注册库本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | BusinessRegistries.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-breg |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/BusinessRegistries/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/BusinessRegistries/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/ |

[图：图 9.7 —— 业务注册库类层次结构，图见原文档]

图 9.7 概览本本体中的基本概念，包括主继承层次结构。随后的各图突出展示业务注册库本体的不同方面。美国的业务注册库示例包括美国证券交易委员会（Securities and Exchange Commission，SEC）的 EDGAR 数据库，以及各州为在该州注册设立的活跃企业维护的多种州注册库。据其网站所述，美国 50% 的活跃企业注册设立于特拉华州，该州为所有此类企业维护一个注册库。

金融行业业务本体：金融业务与商业，v1.0　31

===== [原文第 42 页] =====

[图：图 9.8 —— 业务注册管理机构的定义，图见原文档]

图 9.8 展示业务注册管理机构如何通过管理一个业务注册库并受某一给定司法管辖区治理，从而扩展注册管理机构的基本定义。

[图：图 9.9 —— 业务注册库的定义，图见原文档]

如图 9.9 所示，业务注册库扩展注册库的基本定义之处在于：它由业务注册管理机构管理，并受某一给定司法管辖区治理。

32　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 43 页] =====

[图] 原文第 43 页为整页插图（图题：图 9.10 —— 业务注册库条目的定义），图见原文档

图 9.10 提供与业务注册库条目相关的各定义。

金融行业业务本体：金融业务与商业，v1.0　33

===== [原文第 44 页] =====

[图] 原文第 44 页为整页插图（图题：图 9.11 —— 法律注册地址的定义），图见原文档

注册地址（registration address）为众多业务与政府注册库所共有，其定义在图 9.11 中给出。各属性使用了 OMG《语言、国家与代码》（Languages, Countries, and Codes，LCC）规范中对行政区划细分（subdivision，在美国通常为州）与国家的定义，并为多种表示所共有，这导致

34　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 45 页] =====

它们被定义在 owl:Thing 上，而不是具有特定于注册地址的定义域。银行业需要这些属性来表示法律实体信息——以全球法律实体标识符（LEI）各注册库为一例——欧盟、美国以及各州和地方政府的许多业务注册库也需要它们。

表 9.6 业务注册库本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BusinessRegistrationAuthority（业务注册管理机构） | 定义：负责为某一特定司法管辖区维护业务实体注册库的政府注册管理机构。改编自：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 父类：RegistrationAuthority；属性限制：≥ 1 manages.BusinessRegistry（fibo-fbc-fct-breg-01）；属性限制：= 1 isGovernedBy.Jurisdiction（fibo-fbc-fct-breg-02） |
| BusinessRegistry（业务注册库） | 定义：为某一特定司法管辖区注册并维护业务实体信息的注册库。改编自：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 父类：Registry；属性限制：= 1 isManagedBy.BusinessRegistrationAuthority（fibo-fbc-fct-breg-03）；属性限制：= 1 isGovernedBy.Jurisdiction（fibo-fbc-fct-breg-04） |
| BusinessRegistryEntry（业务注册库条目） | 定义：业务注册库中的一个条目。 | 父类：RegistryEntry |
| RegistrationAddress（注册地址） | 定义：某一业务的地址，例如其法定地址、总部地址、为取得执照而注册的地址等。改编自：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 父类：Address |

金融行业业务本体：金融业务与商业，v1.0　35

===== [原文第 46 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCountry（有国家） | 定义：依 ISO 3166-1 标识国家。 | 父属性：has；值域：Country |
| hasHeadquartersAddress（有总部地址） | 定义：标识已注册实体的总部地址。 | 父属性：hasPrimaryAddress；值域：RegistrationAddress |
| hasSubdivision（有行政区划细分） | 定义：依 ISO 3166-2 标识国家行政区划细分（州、省、地区等）。 | 父属性：has；值域：CountrySubdivision |
| HasRegistrationStatusRevisionDate（有注册状态修订日期） | 定义：注册库中某一特定注册的状态被修订的日期。 | 父属性：hasDate；值域：Date |
| hasAddressLine1（有地址行 1） | 定义：街道地址的第一行。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 定义域：RegistrationAddress；值域：text |
| hasAddressLine2（有地址行 2） | 定义：街道地址的第二行。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 定义域：RegistrationAddress；值域：text |
| hasAddressLine3（有地址行 3） | 定义：街道地址的第三行。解释性注释：若省略地址第二行，则必须省略本元素。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 定义域：RegistrationAddress；值域：text |
| hasAddressLine4（有地址行 4） | 定义：街道地址的第四行。解释性注释：若省略地址第三行，则必须省略本元素。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 定义域：RegistrationAddress；值域：text |
| hasCity（有城市） | 定义：城市名称。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 值域：text |
| hasPostalCode（有邮政编码） | 定义：当地邮政部门规定的本地址邮政编码。定义来源：http://www.leiroc.org/publications/gls/lou_20140620.pdf | 定义域：RegistrationAddress；值域：text |
| hasRegistrationStatus（有注册状态） | 定义：某一特定注册（如已注册的标识符或执照）的状态。 | 值域：text |

36　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 47 页] =====

#### 9.3.2 本体：金融服务实体

本本体在相对一般的层面上定义基本的金融服务提供方，例如控股公司、金融机构（存款机构与非存款机构两者）和清算所。特定于位于某一特定国家之机构的细微差异，在各特定司法管辖区的依赖本体中定义。

表 9.7 金融服务实体本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | FinancialServicesEntities.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-fse |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/FinancialServicesEntities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/ |

金融行业业务本体：金融业务与商业，v1.0　37

===== [原文第 48 页] =====

[图] 原文第 48 页为整页插图（图题：图 9.12 —— 金融服务实体顶层类层次结构），图见原文档

图 9.12 概览本本体中最基本的概念，包括顶层继承层次结构以及定义投资银行的并集。随后的各图突出展示金融服务实体本体的不同方面。

38　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 49 页] =====

[图：图 9.13 —— 清算所的定义，图见原文档]

图 9.13 概览清算所（clearing house）、清算银行（clearing bank）、清算公司（clearing corporation）和中央对手清算所（central counterparty clearing house，CCP）的定义。

[图：图 9.14 —— 金融机构的定义，图见原文档]

图 9.14 将金融机构定义为提供至少一项金融服务并受某一监管机构监管的金融服务提供方。

金融行业业务本体：金融业务与商业，v1.0　39

===== [原文第 50 页] =====

[图：图 9.15 —— 银行的定义与类层次结构，图见原文档]

图 9.15 将银行定义为存款机构的一种，并特别将商业银行定义为身份为公司（corporation）的银行。

[图：图 9.16 —— 非存款机构类层次结构，图见原文档]

图 9.16 展示非存款机构的类层次结构。这些种类的组织在其提供的服务、可采取的法律形式以及其监管者方面各不相同。

40　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 51 页] =====

[图] 原文第 51 页为整页插图（图题：图 9.17 —— 货币当局与中央银行），图见原文档

图 9.17 将货币当局定义为在某一司法管辖区监管货币供应的监管机构，并将中央银行定义为既是银行又是货币当局、其身份为某一政府之工具机构（instrumentality）的实体。

金融行业业务本体：金融业务与商业，v1.0　41

===== [原文第 52 页] =====

[图：图 9.18 —— 银行控股公司的定义，图见原文档]

图 9.18 将银行控股公司描绘为既是业务实体又是金融服务提供方、且其身份为公司的实体。

[图：图 9.19 —— 自律组织的定义，图见原文档]

图 9.19 将自律组织描绘为身份为非政府组织（non-governmental organization，NGO）的监管机构。

42　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 53 页] =====

表 9.8 提供金融服务实体本体的详细定义及其他注释。

表 9.8 金融服务实体本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Bank（银行） | 定义：一种存款机构，通常为公司，为公众个人成员、企业或其他组织吸收存款、发放贷款、兑付支票并提供相关服务。改编自：Barron's Dictionary of Banking Terms, Sixth Edition, 2012；改编自：《联邦存款保险法》（Federal Deposit Insurance Act）中的定义，https://www.fdic.gov/regulations/laws/rules/1000-400.html#fdic1000sec.3a；另见：https://www.sec.gov/about/laws/ica40.pdf | 父类：DepositoryInstitution |
| BankForInternationalSettlements（国际清算银行） | 定义：一种国际金融组织，为中央银行追求货币与金融稳定提供服务，帮助促进这些领域的国际合作，并充当中央银行的银行。定义来源：美国金融研究办公室（Office of Financial Research，OFR）年度报告，2012 年，术语表 | 父类：Bank |
| BankHoldingCompany（银行控股公司） | 定义：拥有和/或直接或间接控制一家或多家银行的任何公司；银行控股公司还可拥有非银行子公司，如经纪自营商和资产管理公司。解释性注释：银行控股公司还可拥有另一家银行控股公司，后者转而拥有或控制一家银行；位于所有权链顶端的公司称为顶层持股公司（top holder）。改编自：美国金融研究办公室（OFR）年度报告，2012 年，术语表 | 父类：FinancialServiceProvider、Business；属性限制：= 1 hasIdentity.Corporation（fibo-fbc-fct-fse-09） |
| BrokerageFirm（经纪公司） | 定义：从事证券买卖业务的公司，依交易不同而以经纪商（broker）和自营商（dealer）双重身份运营。解释性注释：在美国证券监管用语中，“经纪自营商”（broker-dealer）一语用于描述证券经纪公司，因为它们中的大多数既以代理人身份又以委托人身份行事。经纪公司在代表客户执行订单时以经纪商（或代理人）身份行事，而在为自营账户交易时以自营商（或委托人）身份行事。定义来源：美国金融研究办公室（OFR）年度报告，2012 年，术语表 | 父类：NonDepositoryInstitution |

金融行业业务本体：金融业务与商业，v1.0　43

===== [原文第 54 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CentralBank（中央银行） | 定义：作为一国（或一组国家）的货币当局和主要监管银行的金融机构。解释性注释：其职能包括发行和管理本国货币、调控货币政策并监督货币市场操作、管理外汇与黄金储备、充当商业银行的最后贷款人、以及向政府提供银行服务。中央银行受国家控制，但正日益被赋予独立地位，以使其免受党派政治的影响。改编自：http://www.investopedia.com/terms/c/centralbank.asp；改编自：http://lexicon.ft.com/Term?term=central-bank | 父类：MonetaryAuthority、Bank；属性限制：= 1 hasIdentity.Instrumentality（fibo-fbc-fct-fse-08） |
| CentralCounterpartyClearingHouse（中央对手清算所，CCP） | 定义：帮助便利衍生工具市场与权益市场交易的清算所。解释性注释：这些清算所常由一国的主要银行运营。清算所的首要职责是为其运营所在的金融市场提供效率与稳定。CCP 执行两个主要过程：市场交易的清算与结算。清算涉及识别交易两侧双方的义务。结算发生在证券与资金最终转移之时。CCP 使交易双方均受益，因为它们承担了大部分信用风险。若两个人直接交易，买方承担卖方的信用风险，反之亦然。使用 CCP 时，针对买卖双方持有的信用风险来自 CCP，这十有八九远小于前一情形。改编自：http://www.investopedia.com/terms/c/ccph.asp；另见：http://www.esma.europa.eu/system/files/EACH2.pdf | 父类：ClearingHouse |
| ClearingBank（清算银行） | 定义：便利金融交易支付与结算的商业银行，例如支票清算，或便利证券或其他金融工具或合同的买卖双方之间的交易。定义来源：美国金融研究办公室（OFR）年度报告，2012 年，术语表 | 父类：CommercialBank、ClearingHouse |

44　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 55 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ClearingCorporation（清算公司） | 定义：以公司形式组建的清算所。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：ClearingHouse；属性限制：= 1 hasIdentity.Corporation（fibo-fbc-fct-fse-03） |
| ClearingHouse（清算所） | 定义：隶属交易所的金融服务提供方，为金融中介提供清算服务，包括金融交易的验证、交付与结算。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinancialServiceProvider；属性限制：∃ provides.ClearingService（fibo-fbc-fct-fse-02） |
| ClearingService（清算服务） | 定义：向金融机构提供的服务，包括金融交易的验证、交付与结算。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinancialService |
| CommercialBank（商业银行） | 定义：提供吸收存款、发放商业贷款和汽车贷款、抵押贷款以及储蓄账户和存单等基础投资产品等服务的银行。解释性注释：商业银行是由股东拥有、以营利为目的运营并从事各类放贷活动的金融机构。解释性注释：传统商业银行是设有柜员、保险箱、金库和自动取款机（ATM）的有形机构。但一些商业银行没有任何实体网点，要求消费者通过电话或互联网完成所有交易。作为交换，它们通常对投资和存款支付更高的利率，并收取更低的费用。定义来源：http://www.investopedia.com/terms/c/commercialbank.asp；另见：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：Bank；属性限制：= 1 hasIdentity.Corporation（fibo-fbc-fct-fse-06） |
| CommercialFinanceCompany（商业金融公司，又称 commercial credit company，商业信贷公司） | 定义：向制造商和批发商发放贷款的金融公司，贷款以应收账款、存货和设备作担保。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinanceCompany |

金融行业业务本体：金融业务与商业，v1.0　45

===== [原文第 56 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CommodityTradingAdvisor（商品交易顾问，CTA） | 定义：就买卖期货合同或期权的价值或可取性直接或间接向他人提出建议的个人或组织。解释性注释：间接建议包括对客户账户行使交易权限。在美国，注册 CTA 在商品期货交易委员会（Commodities Futures Trading Commission，CFTC）注册，且通常须为全国期货协会（National Futures Association，NFA）成员。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：NonDepositoryInstitution |
| ConsumerFinanceCompany（消费金融公司，又称 direct loan company，直接贷款公司、small loan company，小额贷款公司） | 定义：在其运营所在司法管辖区的小额贷款法律下向个人放贷的金融公司。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinanceCompany |
| DepositoryInstitution（存款机构） | 定义：从事吸收公众或其他机构存款（信托资金除外）业务的任何金融机构。改编自：《美国法典》第 12 编第 1813 条（12 U.S. Code Section 1813）定义，例如见 http://www.law.cornell.edu/uscode/text/12/1813；改编自：https://www.fdic.gov/regulations/laws/rules/1000-400.html#fdic1000sec.3a | 父类：FinancialInstitution |
| FaceAmountCertificateCompany（面额证书公司） | 定义：从事或提议从事发行分期付款型面额证书业务的投资公司，或曾从事此类业务且有此类证书尚未清偿的投资公司。解释性注释：投资者可与面额证书的发行人订立合同，约定在未来的某一规定日期收取一笔规定或固定的金额（面额）。为换取这笔未来款项，投资者必须存入一笔约定的整笔金额，或按计划分期支付。如今面额证书已很少发行，因为该投资曾有的大部分税收优势已随税法变更而丧失。改编自：《1940 年投资公司法》（Investment Company Act of 1940）第 4 节投资公司定义，2012 年 1 月 3 日修订核准版，见 https://www.sec.gov/about/laws/ica40.pdf；另见：http://www.investopedia.com/study-guide/series-99/chapters-46/chapter-5-investment-companies/introduction-investment-companies/ | 父类：InvestmentCompany；类公理：¬ ManagementCompany |

46　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 57 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FinancialInstitution（金融机构，又称 financial intermediary，金融中介） | 定义：被认定为政府机构或私人拥有实体的金融服务提供方，它从公众和其他机构收集资金，并将这些资金投资于贷款、证券、银行存款和生利财产等金融资产。解释性注释：金融机构以其获取和投资资金的方式相区别。存款机构吸收公共存款（其损失由政府承保），并将这些存款导入放贷活动。非存款机构（如经纪公司、人寿保险公司、养老基金和投资公司）通过向公众出售证券（就保险公司而言为出售保单）直接从金融市场为其投资活动筹集资金。改编自：Barron's Dictionary of Banking Terms, Sixth Edition, 2012 | 父类：FinancialServiceProvider；属性限制：∃ provides.FinancialService（fibo-fbc-fct-fse-04）；属性限制：∃ isRegulatedBy.RegulatoryAgency（fibo-fbc-fct-fse-05） |
| FinanceCompany（金融公司） | 定义：向个人或企业发放贷款的金融中介，其资金来自银行、机构和其他货币市场来源，而非来自存款。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinancialServiceProvider |

金融行业业务本体：金融业务与商业，v1.0　47

===== [原文第 58 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InsuranceCompany（保险公司） | 定义：一种非存款机构，其主要且占主导地位的业务活动是承保保险或分保保险公司所承保的风险，并根据一项或多项或有事件的发生提供补偿。解释性注释：在美国，保险公司受州保险监督官或该州类似官员或机构的监督，或受该公司的接管人、类似官员或清算代理人以其该等身份的监督。常见保险形式包括人寿保险、财产与意外伤害保险和健康保险。除承保风险外，许多保险公司还销售投资或类投资产品。保险人提供的最普遍的投资产品是兼具投资要素的年金和人寿保险单。一些保险公司经营代表客户交易证券的经纪部门。改编自：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm；改编自：https://www.sec.gov/about/laws/ica40.pdf | 父类：NonDepositoryInstitution |
| InvestmentBank（投资银行） | 定义：提供多种服务的金融服务提供方。投资银行专营大型复杂金融交易，例如承销、在证券发行人与投资公众之间充当中介、促成并购及其他公司重组，以及担任机构客户的经纪商和/或财务顾问。解释性注释：主要投资银行包括巴克莱（Barclays）、美银美林（BofA Merrill Lynch）、华宝（Warburgs）、高盛（Goldman Sachs）、德意志银行（Deutsche Bank）、摩根大通（JP Morgan）、摩根士丹利（Morgan Stanley）、所罗门兄弟（Salomon Brothers）、瑞银（UBS）、瑞信（Credit Suisse）、花旗银行（Citibank）和拉扎德（Lazard）。一些投资银行专营特定行业板块。许多投资银行还设有服务小型个人客户的零售业务。改编自：http://www.investopedia.com/terms/i/investmentbank.asp | 父类：FinancialInstitution、Business；父类：Bank ∪ BrokerageFirm（fibo-fbc-fct-fse-01） |

48　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 59 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InvestmentCompany（投资公司） | 定义：符合下列任一条件的任何发行人：(a) 正在从事或自称主要从事、或提议主要从事投资、再投资或交易证券的业务；(b) 正在从事或提议从事发行分期付款型面额证书的业务，或曾从事此类业务且有此类证书尚未清偿；或 (c) 正在从事或提议从事投资、再投资、拥有、持有或交易证券的业务，且在非合并基础上拥有或提议收购价值超过该发行人总资产价值 40%（不含政府证券和现金项目）的投资证券。解释性注释：投资公司的组建形式为公司或信托。个人投资者的资金随后汇集于单一账户中，用于购买最有可能帮助投资公司达成其目标的证券。所有投资者共同拥有经由这些汇集资金构建的投资组合，且每一投资者对证券享有不可分割的权益。解释性注释：在美国，一切投资公司的发行均受《1933 年证券法》（Securities Act of 1933）约束，该法要求投资公司在证券交易委员会（SEC）注册并向所有购买人提供招股说明书。投资公司还受《1940 年投资公司法》（Investment Company Act of 1940）约束，该法规定了投资公司必须如何运营的指引。定义来源：《1940 年投资公司法》第 3a 节，2012 年 1 月修订版，https://www.sec.gov/about/laws/ica40.pdf；另见：http://www.investopedia.com/study-guide/series-99/chapters-46/chapter-5-investment-companies/introduction-investment-companies/ | 父类：NonDepositoryInstitution |
| ManagementCompany（管理公司） | 定义：除面额证书公司或单位投资信托基金以外的、出售并管理证券投资组合的任何投资公司。解释性注释：管理公司使投资者能够将其资本与其他投资者的资本汇集起来，以购买由专业人员管理的多样化证券组合。定义来源：《1940 年投资公司法》第 4 节投资公司定义，2012 年 1 月 3 日修订核准版，见 https://www.sec.gov/about/laws/ica40.pdf | 父类：InvestmentCompany；类公理：¬ UnitInvestmentTrust |

金融行业业务本体：金融业务与商业，v1.0　49

===== [原文第 60 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| MonetaryAuthority（货币当局） | 定义：在某一国家或一组国家控制货币政策、货币监管和货币供应的监管机构。示例：中央银行、政府的行政部门、多国共设的中央银行、货币局。改编自：http://lexicon.ft.com/Term?term=monetary-authority；改编自：http://www.investordictionary.com/definition/monetary-authority | 父类：RegulatoryAgency；属性限制：∃ regulatesSupplyOf.Currency（fibo-fbc-fct-fse-07） |
| NonDepositoryInstitution（非存款机构） | 定义：在金融交易中充当双方中介且不提供传统存款服务的任何金融机构，例如经纪公司、保险公司、投资公司等。改编自：Barron's Dictionary of Banking Terms, Sixth Edition, 2012 | 父类：FinancialInstitution、Business |
| PrincipalUnderwriter（主承销商） | 定义：就非封闭型公司的任何投资公司、或该等公司发行的任何证券而言，“主承销商”指作为委托人（principal）向该公司购买、或依据合同有权（无论该权利为绝对或附条件）不时向该公司购买任何该等证券以供分销的任何承销商，或作为该公司的代理人向交易商或公众或两者销售、或有权销售任何该等证券的任何承销商，但不包括经由担任该公司代理人的主承销商而向该公司购买的交易商。就封闭型公司或非投资公司的任何发行人、或该等公司或发行人发行的任何证券而言，“主承销商”指在证券的首发分销中：(a) 与发行人或发行人的关联人存在合同关系的；(b) 单独行动或与一个或多个其他人协同、发起或主导组建承销辛迪加的；或 (c) 所获准的总佣金、价差或其他利润率高于参与该分销的另一承销商所获准费率的任何承销商。定义来源：《1940 年投资公司法》第 3a 节，2012 年 1 月修订版，https://www.sec.gov/about/laws/ica40.pdf | 父类：Underwriter |
| SalesFinanceCompany（销售金融公司，又称 acceptance company，承兑公司） | 定义：从汽车及其他消费品与商业产品经销商处购买零售与批发票据的金融公司。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：FinanceCompany |

50　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 61 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| SavingsAssociation（储蓄协会） | 定义：储蓄协会界定如下：(a) 任何联邦储蓄协会，其中联邦储蓄协会指依据《联邦存款保险法》第 1464 条特许设立的任何联邦储蓄协会或联邦储蓄银行；(b) 任何州储蓄协会，其中州储蓄协会指任何建房与贷款协会、储蓄与贷款协会或宅地协会，或依据其特许设立或组建所在州（定义见 (a)(3) 款）的法律组建并运营的任何合作银行（属于《联邦存款保险法》(a)(2) 款所定义州银行的合作银行除外）；以及 (c) 董事会与货币监理官共同认定其运营方式与储蓄协会基本相同的任何公司（银行除外）。定义来源：https://www.fdic.gov/regulations/laws/rules/1000-400.html#fdic1000sec.3a | 父类：DepositoryInstitution |
| SelfRegulatingOrganization（自律组织，SRO） | 定义：在某一国家或一组国家有权对某一行业或职业创设并行使一定程度监管职权的非政府组织。改编自：http://www.investopedia.com/terms/s/sro.asp；另见：https://en.wikipedia.org/wiki/Self-regulatory_organization | 父类：RegulatoryAgency；属性限制：∃ hasIdentity.NonGovernmentalOrganization（fibo-fbc-fct-fse-10） |
| Underwriter（承销商） | 定义：为分销任何证券之目的而向发行人购买证券、或为发行人与销售任何证券相关的、或参与或直接或间接参与任何该等承销事项、或参与或直接或间接参与任何该等事项之承销的任何人；但该术语不包括其权益仅限于从承销商或交易商获得不超过通常与惯常分销商或销售商佣金之人。定义来源：《1940 年投资公司法》第 3a 节，2012 年 1 月修订版，https://www.sec.gov/about/laws/ica40.pdf | 父类：FinancialServiceProvider |

金融行业业务本体：金融业务与商业，v1.0　51
===== [原文第 62 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| UnitInvestmentTrust（单位投资信托） | 定义：符合下列条件的投资公司：(a) 依据信托契约、保管合同或代理合同或类似文书组建；(b) 不设董事会；且 (c) 仅发行可赎回证券，其中每一份证券代表对某一单位之特定证券的不可分割权益；但不包括表决权信托 | 父类：InvestmentCompany |

定义来源：《1940 年投资公司法》第 4 节投资公司定义，2012 年 1 月 3 日修订核准版，见 https://www.sec.gov/about/laws/ica40.pdf

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDateEstablished（设立日期） | 定义：该金融服务提供方设立的日期 | 父属性：hasDate；值域：Date |
| hasDateInsured（投保日期） | 定义：该金融服务提供方为保护客户账户之目的首次投保的日期 | 父属性：hasDate；值域：Date |
| regulatesSupplyOf（监管……的供应） | 定义：将某一监管机构与其通过规则和规章控制或监督其在某一市场中可得性的事物相关联。示例：联邦储备系统（The Federal Reserve System），其辖下各银行共同构成美国的中央银行，监督银行体系并监管美国的货币供应。 | 父属性：governs；定义域：RegulatoryAgency |

#### 9.3.3 本体：市场

本本体定义市场、交易所、受监管市场与多边交易设施的基本概念，供需要这些概念的下游 FIBO 领域本体开发使用。

表 9.9 市场本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | Markets.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-mkt |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/Markets/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/Markets/ |

52　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 63 页] =====

| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/ |

[图] 原文第 63 页为整页插图（图题：图 9.20 —— 市场类层次结构），图见原文档

金融行业业务本体：金融业务与商业，v1.0　53

===== [原文第 64 页] =====

[图] 原文第 64 页为整页插图（图题：图 9.21 —— 市场与市场标识符的定义），图见原文档

图 9.21 给出市场的定义以及市场标识符的定义。

54　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 65 页] =====

[图] 原文第 65 页为整页插图（图题：图 9.22 —— 交易所的定义），图见原文档

如图 9.22 所示，交易所必须具有一个市场标识符，而在更一般的市场定义中，该标识符则是可选的。

金融行业业务本体：金融业务与商业，v1.0　55

===== [原文第 66 页] =====

[图] 原文第 66 页为整页插图（图题：图 9.23 —— 多边交易设施的定义），图见原文档

多边交易设施具有至少一个市场标识符，由某一金融服务提供方管理，并受某一司法管辖区治理。已注册的多边交易设施还在某一注册管理机构注册，如图 9.23 所示。

56　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 67 页] =====

[图] 原文第 67 页为整页插图（图题：图 9.24 —— 受监管市场的定义），图见原文档

如图 9.24 所示，受监管市场具有至少一个市场标识符，受某一监管机构监管，并受某一司法管辖区治理。

金融行业业务本体：金融业务与商业，v1.0　57

===== [原文第 68 页] =====

[图] 原文第 68 页为整页插图（图题：图 9.25 —— 有组织交易设施的定义），图见原文档

如图 9.25 所示，有组织交易设施具有至少一个市场标识符，由某一金融服务提供方管理，并受某一司法管辖区治理。它还与受监管市场以及多边交易设施不相交。

表 9.10 提供市场本体的详细定义及其他注释。

（译注：提取稿中本表量词符号存在佚失与错认，译文已按上下文恢复：∃ 表示存在量化，⊓ / ⊔ 分别表示交与并，≡ 表示等价类公理。）

表 9.10 市场本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Exchange（交易所） | 定义：构成、维持或提供汇聚证券买卖双方的集市或设施、或就证券履行通常所理解的证券交易所之职能的任何组织、协会或团体，无论其是否注册成立，并包括该交易所维持的集市与市场设施。定义来源：《1934 年证券交易法》（Securities Exchange Act of 1934），2012 年 8 月 12 日修订版 | 父类：Market；属性限制：≥ 1 isIdentifiedBy.MarketIdentifier（fibo-fbc-fct-mkt-03） |
| Market（市场） | 定义：市场是允许货物、大宗商品、服务等买卖双方进行交易的场所，包括可交易证券的市场 | 父类：Venue；属性限制：≥ 0 isIdentifiedBy.MarketIdentifier（fibo-fbc-fct-mkt-01） |

58　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 69 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| MarketIdentifier（市场标识符，MIC） | 定义：分配给交易场所的标识符或代码，即证券交易所、受监管市场（如电子交易平台（ECN））以及不受监管市场（如自动交易系统（ATS））。定义来源：ISO 10383，《证券及相关金融工具——交易所与市场识别代码（MIC）》，第三版，2012-10-01。 | 父类：Identifier；属性限制：= 1 identifies.Market（fibo-fbc-fct-mkt-02） |
| MultilateralTradingFacility（多边交易设施，MTF） | 定义：便利多方之间交换金融工具的交易系统。解释性注释：多边交易设施允许合格的合同当事方汇聚并转让多种证券，尤其是可能没有官方市场的工具。这些设施通常是由获准的市场运营方或较大投资银行控制的电子系统。交易者通常以电子方式提交订单，由撮合软件引擎将买卖双方配对。改编自：http://www.investopedia.com/terms/m/multilateral_trading_facility.asp | 父类：Market；属性限制：≥ 1 isIdentifiedBy.MarketIdentifier（fibo-fbc-fct-mkt-04）；属性限制：∃ isManagedBy.FinancialServiceProvider（fibo-fbc-fct-mkt-05）；属性限制：∃ isGovernedBy.Jurisdiction（fibo-fbc-fct-mkt-06） |
| OrganizedTradingFacility（有组织交易设施，OTF） | 定义：既非受监管市场（RM）亦非多边交易设施（MTF）的多边系统，其中债券、结构化金融产品、排放配额或衍生工具的多个第三方买卖利益能够在系统中依 MiFID 第二编的规定以达成合同的方式相互作用。解释性注释：与受监管市场与多边交易设施不同，有组织交易设施的运营者在如何执行订单方面拥有裁量权，但须遵守事前透明度与最佳执行义务。解释性注释：有组织交易设施由欧盟委员会作为 MiFID II 的一部分引入，聚焦于衍生工具与现金债券市场等非权益类产品。有组织交易设施在范围上意在与互换执行设施（SEF）类似——SEF 是美国《多德-弗兰克法案》创设的一类实体。SEF 与 OTF 的目标都是为场外（OTC）衍生工具交易带来透明度与结构性。改编自：http://www.marketswiki.com/mwiki/Organized_Trading_Facility | 父类：Market；属性限制：≥ 1 isIdentifiedBy.MarketIdentifier（fibo-fbc-fct-mkt-11）；属性限制：∃ isManagedBy.FinancialServiceProvider（fibo-fbc-fct-mkt-12）；属性限制：∃ isGovernedBy.Jurisdiction（fibo-fbc-fct-mkt-13） |

金融行业业务本体：金融业务与商业，v1.0　59
===== [原文第 70 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RegisteredMultilateralTradingFacility（已注册多边交易设施） | 定义：由某一投资公司或市场运营方运营的多边系统，它依非裁量性规则将金融工具的多个第三方买卖利益汇聚于系统中，以依 MiFID II 第二编的规定达成合同的方式相互作用。改编自：FpML | 父类：MultilateralTradingFacility；属性限制：∃ isRegisteredBy.RegistrationAuthority（fibo-fbc-fct-mkt-07） |
| RegulatedMarket（受监管市场，RM） | 定义：由某一政府机构施加一定程度控制的货物或服务交换媒介。这种控制可能要求市场参与者遵守环境标准、产品安全规格、信息披露要求等。解释性注释：在欧盟金融界，受监管市场被更具体地定义为由某一市场运营方运营和/或管理、将其规则与系统受理交易的多边系统——它依其非裁量性规则汇聚或便利汇聚金融工具的多个第三方买卖利益，从而就相关金融工具达成合同，且该系统获得授权并正常运转、符合 MiFID II 第三编的规定。改编自：http://www.investopedia.com/terms/r/regulated-market.asp | 父类：Market；属性限制：≥ 1 isIdentifiedBy.MarketIdentifier（fibo-fbc-fct-mkt-08）；属性限制：∃ isRegulatedBy.RegulatoryAgency（fibo-fbc-fct-mkt-09）；属性限制：∃ isGovernedBy.Jurisdiction（fibo-fbc-fct-mkt-10） |

#### 9.3.4 本体：注册管理机构

本本体定义用于表示注册管理机构、注册官（registrar）、注册专用标识符及相关识别方案，以及特定于 ISO 和金融业的注册管理机构的概念。美国金融业注册管理机构的示例包括联邦存款保险公司（FDIC）和证券交易委员会（SEC）。

表 9.11 注册管理机构本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | RegistrationAuthorities.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-ra |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/ |

60　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 71 页] =====

| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegistrationAuthorities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/ |

[图：图 9.26 —— 注册管理机构类层次结构，图见原文档]

图 9.26 概览本本体中的基本概念，包括主继承层次结构。

随后的各图突出展示注册管理机构本体的不同方面。国际注册库的示例包括货币代码的 ISO 注册库。与 FIBO 相关的区域性管理机构包括负责欧盟 MiFID 多边交易设施与中央对手数据库的欧洲证券与市场管理局（ESMA）以及法律实体标识符（LEI）注册库；国家注册库则包括美国由联邦储备系统监管的金融机构国家信息中心（National Information Center）等。

金融行业业务本体：金融业务与商业，v1.0　61

===== [原文第 72 页] =====

[图] 原文第 72 页为整页插图（图题：图 9.27 —— 注册管理机构的定义），图见原文档

如图 9.27 所示，注册管理机构提供注册服务并管理注册库。

62　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 73 页] =====

[图] 原文第 73 页为整页插图（图题：图 9.28 —— 注册服务的定义），图见原文档

注册服务由注册管理机构提供。注册方案（registration scheme）为注册库提供分类与组织方案，并为所注册的相关标识符定义识别方案，如图 9.28 所示。

金融行业业务本体：金融业务与商业，v1.0　63

===== [原文第 74 页] =====

[图] 原文第 74 页为整页插图（图题：图 9.29 —— 注册官的定义），图见原文档

如图 9.29 所示，注册官（registrar）是代表注册管理机构、有能力代表该注册管理机构提供注册服务的人。

64　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 75 页] =====

[图] 原文第 75 页为整页插图（图题：图 9.30 —— 注册库条目的定义），图见原文档

图 9.30 给出某一给定注册库中条目的定义，其中包括注册库标识符。

金融行业业务本体：金融业务与商业，v1.0　65

===== [原文第 76 页] =====

[图] 原文第 76 页为整页插图（图题：图 9.31 —— 注册库的定义），图见原文档

图 9.31 给出注册库本身的定义，注册库由注册库条目构成。表 9.12 提供注册管理机构本体的定义及其他注释。

表 9.12 注册管理机构本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Registrar（注册官） | 定义：有能力充当注册管理机构代表以提供注册服务（包括官方记录保管）的参与方。改编自：Barron's Dictionary of Business and Economic Terms, Fifth Edition, 2012 | 父类：ResponsibleParty；属性限制：= 1 hasIdentity.LegallyCapablePerson（fibo-fbc-fct-ra-08）；属性限制：∃ isPlayedBy ((≥ 1 hasCapacity.RegistrationCapacity) ⊓ (= 1 represents.RegistrationAuthority))（fibo-fbc-fct-ra-09、fibo-fbc-fct-ra-10、fibo-fbc-fct-ra-11、fibo-fbc-fct-ra-12） |

66　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 77 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RegistrationAuthority（注册管理机构，RA） | 定义：负责维护注册库并提供注册服务的正式设立的组织与法律实体。改编自：ISO/IEC 11179-3《信息技术——元数据注册库（MDR）——第 3 部分：注册库元模型与基本属性》，第三版，2013-02-15 | 父类：ServiceProvider；属性限制：= 1 hasIdentity (FormallyConstitutedOrganization ⊓ LegalEntity)（fibo-fbc-fct-ra-01、fibo-fbc-fct-ra-02）；属性限制：≥ 1 manages.Registry（fibo-fbc-fct-ra-03）；属性限制：∃ provides.RegistrationService（fibo-fbc-fct-ra-04） |
| RegistrationCapacity（注册能力） | 定义：某一自然人代表某一注册管理机构在注册库中正式注册信息的能力 | 父类：LegalCapacity |
| RegistrationScheme（注册方案） | 定义：为注册库中的信息组织与条目标识符分配而设的方案。改编自：ISO/IEC 11179-3《信息技术——元数据注册库（MDR）——第 3 部分：注册库元模型与基本属性》，第三版，2013-02-15 | 父类：ClassificationScheme；父类：IdentificationScheme；属性限制：∃ characterizes.Registry（fibo-fbc-fct-ra-06）；属性限制：∃ defines.RegistryIdentifier（fibo-fbc-fct-ra-07） |
| RegistrationService（注册服务） | 定义：向个人和/或组织提供的在注册库中注册条目的服务 | 父类：Service；属性限制：≥ 1 isProvidedBy.RegistrationAuthority（fibo-fbc-fct-ra-05） |

金融行业业务本体：金融业务与商业，v1.0　67
===== [原文第 78 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Registry（注册库） | 定义：记录条目注册情况的系统，通常为信息系统。改编自：ISO/IEC 11179-3《信息技术——元数据注册库（MDR）——第 3 部分：注册库元模型与基本属性》，第三版，2013-02-15 | 父类：Collection；属性限制：∃ hasRegistryEntry.RegistryEntry（fibo-fbc-fct-ra-17）；属性限制：= 1 isCharacterizedBy.RegistrationScheme（fibo-fbc-fct-ra-18）；属性限制：= 1 isManagedBy.RegistrationAuthority（fibo-fbc-fct-ra-19） |
| RegistryEntry（注册库条目） | 定义：注册库中就所注册事物做出规定的条目。改编自：ISO/IEC 11179-3《信息技术——元数据注册库（MDR）——第 3 部分：注册库元模型与基本属性》，第三版，2013-02-15 | 父类：Reference；属性限制：= 1 isCharacterizedBy.RegistrationScheme（fibo-fbc-fct-ra-13）；属性限制：∃ isPartOf.Registry（fibo-fbc-fct-ra-14）；属性限制：∃ comprises.RegistryIdentifier（fibo-fbc-fct-ra-15） |
| RegistryIdentifier（注册库标识符） | 定义：与注册库中某一条目相关联的标识符，即为被标识条目提供该注册库之索引的标识符。改编自：ISO/IEC 11179-3《信息技术——元数据注册库（MDR）——第 3 部分：注册库元模型与基本属性》，第三版，2013-02-15 | 父类：Identifier；属性限制：∃ isIndexTo.Registry（fibo-fbc-fct-ra-16） |

68　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 79 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasRegistrationDate（注册日期） | 定义：（见父属性） | 父属性：hasDate；值域：Date |
| hasRegistryEntry（拥有注册库条目） | 定义：（见父属性） | 父属性：hasPart；定义域：Registry；值域：RegistryEntry |
| isRegisteredBy（由……注册） | 定义：指明注册某一事物的注册管理机构 | 值域：RegistrationAuthority |
| isRegisteredIn（注册于……） | 定义：指明某一事物所注册的注册库 | 值域：Registry |
| registers（注册） | 定义：将某一注册管理机构与其所注册的事物相关联 | 定义域：RegistrationAuthority |
| specifies（规定） | 定义：陈述关于某一事物的事实 | |

#### 9.3.5 本体：监管机构

本本体定义用于表示监管机构（regulatory agency，亦称 regulatory authority 或 regulator）的通用概念。美国金融业监管机构的示例包括证券交易委员会（SEC）、FINRA 和 FDIC 等。SEC 与 FINRA 既是注册管理机构又是监管机构。FDIC 是监管机构和承保机构，并且对于美国某些没有银行控股公司的州特许银行而言也可能是注册管理机构。

表 9.13 监管机构本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | RegulatoryAgencies.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-rga |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/FunctionalEntities/RegulatoryAgencies/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/ |

金融行业业务本体：金融业务与商业，v1.0　69

===== [原文第 80 页] =====

[图：图 9.32 —— 监管机构类层次结构，图见原文档]

图 9.32 概览本本体中的基本概念，包括主继承层次结构。

随后的各图突出展示监管机构本体的不同方面。监管机构的示例包括欧盟的欧洲中央银行（ECB），以及美国财政部下属的货币监理署（OCC）。政府颁发执照的示例包括由 OCC 及美国各州银行业监督机构颁发的银行特许证。

70　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 81 页] =====

[图] 原文第 81 页为整页插图（图题：图 9.33 —— 监管机构的定义），图见原文档

图 9.33 将监管机构定义为兼具正式商业组织与法定机构双重身份的实体。它提供至少一项监管服务，具有至少一个司法管辖区，并可以颁发政府颁发的执照。

金融行业业务本体：金融业务与商业，v1.0　71

===== [原文第 82 页] =====

[图] 原文第 82 页为整页插图（图题：图 9.34 —— 监管服务的定义），图见原文档

如图 9.34 所示，监管服务是由至少一个监管机构提供的服务。

72　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 83 页] =====

[图] 原文第 83 页为整页插图（图题：图 9.35 —— 检查员的定义），图见原文档

如图 9.35 所示，检查员（examiner）是身份为有法律行为能力之人的责任方，由代表某一监管机构且具有监管能力的个体扮演。

金融行业业务本体：金融业务与商业，v1.0　73

===== [原文第 84 页] =====

[图] 原文第 84 页为整页插图（图题：图 9.36 —— 法规的定义），图见原文档

图 9.36 给出法规（regulation）的规格说明：法规由法律定义、由某一监管机构发布、由某一标识符标识，并治理“某一事物”。金融服务领域的示例包括美国各类银行业法规，如由联邦储备系统发布的 E 条例（Regulation E），它规范电子资金转账（EFT）并提供与电子资金转账相关的消费者保护。

74　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 85 页] =====

[图] 原文第 85 页为整页插图（图题：图 9.37 —— 执照相关定义），图见原文档

图 9.37 给出与执照（licensing）相关的定义，包括政府颁发执照的定义。政府颁发执照的示例包括银行特许证等。表 9.14 提供监管机构本体的定义及其他注释。

表 9.14 监管机构本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Examiner（检查员） | 定义：由某一监管机构任命、并有能力充当该监管机构官方代表以提供检查、审查及其他监管服务的参与方。改编自：Black's Law Dictionary，见 http://thelawdictionary.org/examiner | 父类：ResponsibleParty；属性限制：= 1 hasIdentity.LegallyCapablePerson（fibo-fbc-fct-rga-07）；属性限制：∃ isPlayedBy ((≥ 1 hasCapacity.RegulatoryCapacity) ⊓ (= 1 represents.RegulatoryAgency))（fibo-fbc-fct-rga-08、fibo-fbc-fct-rga-09、fibo-fbc-fct-rga-10、fibo-fbc-fct-rga-11） |

金融行业业务本体：金融业务与商业，v1.0　75
===== [原文第 86 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| GovernmentIssuedLicense（政府颁发的执照） | 定义：合法执行某项任务、提供某项服务、行使某种特权或从事某种业务或职业所需的许可授予。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：License；父类：LegalDocument；属性限制：∃ isIssuedBy.RegulatoryAgency（fibo-fbc-fct-rga-17）；属性限制：= 1 isIdentifiedBy.LicenseIdentifier（fibo-fbc-fct-rga-18） |
| Regulation（法规） | 定义：用于执行某项法律的规则。解释性注释：许多政府机构发布法规以管理法律。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：LegalConstruct；属性限制：≥ 1 hasDefinition.Law（fibo-fbc-fct-rga-12）；属性限制：= 1 isIdentifiedBy.RegulationIdentifier（fibo-fbc-fct-rga-13）；属性限制：= 1 isIssuedBy.RegulatoryAgency（fibo-fbc-fct-rga-14）；属性限制：≥ 1 governs（fibo-fbc-fct-rga-15） |
| RegulationIdentifier（法规标识符） | 定义：与某一法规相关联的标识符 | 父类：Identifier；属性限制：= 1 identifies.Regulation（fibo-fbc-fct-rga-16） |

76　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 87 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RegulatoryAgency（监管机构，又称 regulatory authority、regulatory body、regulator） | 定义：以监管或监督身份对人类活动的某一领域行使自主权力的公共机构或政府机构。解释性注释：通常，监管机构的设立宗旨是保护某一群体（如金融业的投资者）、确保某一市场（如证券市场）的公平与诚信，以及该市场中各服务提供方之间公平且安全的业务行为。示例：见 http://www.finra.org/AboutFINRA/，其中给出了描述某一监管机构的示例。改编自：http://www.thefreedictionary.com/regulatory+agency；改编自：http://en.wikipedia.org/wiki/Regulatory_agency | 父类：ServiceProvider；属性限制：≥ 1 provides.RegulatoryService（fibo-fbc-fct-rga-01）；属性限制：≥ 1 hasJurisdiction.Jurisdiction（fibo-fbc-fct-rga-02）；属性限制：= 1 hasIdentity (FormallyConstitutedOrganization ⊓ StatutoryBody)（fibo-fbc-fct-rga-03、fibo-fbc-fct-rga-04）；属性限制：≥ 0 issues.GovernmentIssuedLicense（fibo-fbc-fct-rga-05） |
| RegulatoryCapacity（监管能力） | 定义：某一自然人凭借某一认证项目、代表某一监管机构对某一行业、组织或产品进行监管的能力 | 父类：LegalCapacity |
| RegulatoryService（监管服务） | 定义：由某一监管机构提供的服务，可包括但不限于检查、监测、监督、测试，或为确保某一给定行业、组织或产品的诚信、公平、安全或其他能力所需的其他能力 | 父类：Service；属性限制：≥ 1 isProvidedBy.RegulatoryAgency（fibo-fbc-fct-rga-06） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasJurisdiction（拥有司法管辖区） | 定义：指明该监管机构拥有权限的司法管辖区 | 父属性：has；定义域：RegulatoryAgency；值域：Jurisdiction |
| issues（颁发） | 定义：正式提供某物或将其给予人们使用。改编自：http://www.merriam-webster.com/dictionary/issue | 父属性：provides；定义域：PartyInRole |
| isIssuedBy（由……颁发） | 定义：指明颁发某一事物的参与方 | 父属性：isProvidedBy；值域：PartyInRole；逆属性：issues |
| isRegulatedBy（受……监管） | 定义：指明已向某一其他参与方颁发某一特定执照的参与方 | 父属性：isGovernedBy；值域：RegulatoryAgency |

金融行业业务本体：金融业务与商业，v1.0　77

===== [原文第 88 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| regulates（监管） | 定义：依规则或法律治理或指导，通常针对某一行业、组织或产品。改编自：http://www.merriam-webster.com/dictionary/regulate | 父属性：governs；定义域：RegulatoryAgency |

### 9.4 模块：产品与服务

表 9.15 产品与服务模块元数据

| **元数据术语** | **取值** |
|---|---|
| sm:moduleName | Products and Services |
| sm:moduleAbbreviation | FIBO-FBC-PAS |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块扩展《基础》（FND）规范中的产品与服务模块，包含描述金融产品、金融服务、金融服务提供方、产品目录等的本体，以及客户/客户账户。 |

#### 9.4.1 本体：金融产品与服务

本本体定义专门针对金融行业扩展《基础》（FND）产品与服务概念的概念，包括金融产品、金融服务和金融服务提供方。

表 9.16 金融产品与服务本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | FinancialProductsAndServices.rdf |
| sm:fileAbbreviation | fibo-fbc-pas-fpas |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/ProductsAndServices/FinancialProductsAndServices/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/ |

78　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 89 页] =====

[图] 原文第 89 页为整页插图（图题：图 9.38 —— 金融产品与服务类层次结构），图见原文档

图 9.38 概览本本体中的基本概念，包括主继承层次结构。

随后的各图突出展示金融产品与服务本体的不同方面。

金融行业业务本体：金融业务与商业，v1.0　79

===== [原文第 90 页] =====

[图] 原文第 90 页为整页插图（图题：图 9.39 —— 金融产品与目录），图见原文档

图 9.39 展示目录（catalog）的定义、产品（product）定义的一个扩展，以及金融产品的定义。

80　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 91 页] =====

[图] 原文第 91 页为整页插图（图题：图 9.40 —— 金融服务与服务提供方），图见原文档

图 9.40 展示金融服务与服务提供方的定义。

金融行业业务本体：金融业务与商业，v1.0　81

===== [原文第 92 页] =====

[图] 原文第 92 页为整页插图（图题：图 9.41 —— 受监管大宗商品的定义），图见原文档

图 9.41 展示如何扩展基本大宗商品（commodity）的定义以表示受监管大宗商品。

82　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 93 页] =====

[图] 原文第 93 页为整页插图（图题：图 9.42 —— 风险敞口的定义），图见原文档

图 9.42 将风险敞口（exposure）定义为某个体或组织在多大程度上缺乏保护、暴露于损害、危险、遭受损失的风险或不确定性之下——它可以是任何方面的敞口，如金融敞口、信用敞口、声誉敞口、法律敞口等；并将金融敞口定义为特定于就某一参与方而言的某一投资的敞口。

金融行业业务本体：金融业务与商业，v1.0　83

===== [原文第 94 页] =====

[图] 原文第 94 页为整页插图（图题：图 9.43 —— 持有头寸的定义），图见原文档

图 9.43 将持有（holding）描绘为对某一资产或资产集的所有权权益，并将头寸（position）描绘为对某一特定资产的持有。

84　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 95 页] =====

[图] 原文第 95 页为整页插图（图题：图 9.44 —— 交易的定义），图见原文档

图 9.44 将交易（trade）定义为体现于某一合同之中的交易事件，它可以由交易标识符标识，可以由交易员促成，并涉及一份合同、货物或服务。

金融行业业务本体：金融业务与商业，v1.0　85

===== [原文第 96 页] =====

[图] 原文第 96 页为整页插图（图题：图 9.45 —— 篮子的定义），图见原文档

图 9.45 将篮子（basket）定义为具有至少一个成分的集合，并将篮子成分（basket constituent）定义为扮演某一篮子之成分角色的事物。

金融产品与服务本体中所定义概念的详细信息在表 9.17 中给出。

86　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 97 页] =====

表 9.17 金融产品与服务本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Basket（篮子） | 定义：可在某一市场中买卖的货物、服务或其他事物（如金融合同）的集合。解释性注释：从证券角度看，篮子是被指定用于模拟某一市场表现的一组产品或证券。对投资者而言，市场篮子是指数基金背后的核心理念——指数基金本质上是市场中股票、债券或其他证券的广泛样本；这为投资者提供了一个可据以比较其投资回报的基准。解释性注释：篮子可以与某一特定市场板块相关联，并可以出于统计分析之目的加以划定，例如用于计算 CPI。据美国劳工统计局（BLS），就 CPI 而言，市场篮子是消费者为日常生活而购买的货物与服务的组合。每一项品的权重基于由一组样本家庭报告的支出金额。改编自：http://www.investopedia.com/terms/m/market_basket.asp；改编自：http://www.merriam-webster.com/dictionary/market%20basket | 父类：Collection；属性限制：∃ hasConstituent.BasketConstituent（fibo-fbc-pas-fpas-23） |
| BasketConstituent（篮子成分） | 定义：篮子的一个组成成分 | 父类：ThingInRole；属性限制：∃ isPlayedBy (∃ isConstituentOf.Basket)（fibo-fbc-pas-fpas-24、fibo-fbc-pas-fpas-25） |
| Catalog（目录） | 定义：以纸质或电子文档（电子目录）形式发布的、可供出售的货物和/或服务及其描述、可能还包括价格的清单。改编自：http://www.businessdictionary.com/definition/catalog.html | 父类：Publication；属性限制：∃ isIdentifiedBy.Identifier（fibo-fbc-pas-fpas-01）；属性限制：∃ characterizes.Product（fibo-fbc-pas-fpas-02） |
| Exposure（风险敞口） | 定义：某个体或组织在多大程度上缺乏保护、暴露于损害、危险、遭受损失的风险或不确定性之下。示例：示例包括金融敞口、信用敞口、法律敞口、信用评级敞口、声誉敞口等。改编自：http://www.businessdictionary.com/definition/exposure.html | |

金融行业业务本体：金融业务与商业，v1.0　87

===== [原文第 98 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FinancialExposure（金融敞口） | 定义：某个体或组织在某一交易中、或就某一投资或一组投资（如某一持有）而言，暴露于遭受损失风险的程度；即在该交易或投资中可能损失的金额。示例：银行业中的示例包括无担保贷款总额、向单一借款人、集团、行业或国家发放的贷款金额，以及因贬值、升值或外汇波动造成损失的概率。改编自：http://www.businessdictionary.com/definition/exposure.html；改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Exposure；属性限制：∃ appliesTo.PartyInRole（fibo-fbc-pas-fpas-11） |
| FinancialIntermediationService（金融中介服务） | 定义：由第三方（中介方）将出借人与投资者同需要资本的企业家及其他借款人匹配起来的任何金融服务。解释性注释：投资者与借款人的需求往往并不精确匹配，中介方以自有资本承担风险，以转换负债的信用风险与期限，从而满足投资者的需要。改编自：美国金融研究办公室（OFR）年度报告，2012 年，术语表 | 父类：FinancialService |
| FinancialProduct（金融产品） | 定义：由银行、保险公司、经纪公司、消费金融公司和投资公司等金融机构向消费者和企业提供的产品，这些机构共同构成金融服务业。改编自：http://www.investorwords.com/19080/financial_services.html | 父类：Product；属性限制：∃ isProvidedBy.FinancialServiceProvider（fibo-fbc-pas-fpas-04） |
| FinancialService（金融服务） | 定义：由银行、保险公司、经纪公司、消费金融公司和投资公司等金融机构向消费者和企业提供的服务，这些机构共同构成金融服务业。改编自：http://www.investorwords.com/19080/financial_services.html | 父类：Service；属性限制：∃ isProvidedBy.FinancialServiceProvider（fibo-fbc-pas-fpas-05） |

88　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 99 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FinancialServiceProvider（金融服务提供方） | 定义：获许可向消费者和/或企业提供金融服务的法律实体。改编自：http://www.investorwords.com/19080/financial_services.html | 父类：Business；父类：ServiceProvider；属性限制：∃ provides.FinancialService（fibo-fbc-pas-fpas-06）；属性限制：= 1 hasIdentity (FormalBusinessOrganization ⊓ LegalEntity)（fibo-fbc-pas-fpas-07、fibo-fbc-pas-fpas-08） |
| Holding（持有） | 定义：一人持有产权并实际占有的不动产或动产（资产），包括但不限于金融资产。解释性注释：注意，持有可以指单一资产（如某一处不动产）、某一资产组合、多个资产组合等，并且经常是在多个资产上聚合而成的。改编自：http://legal-dictionary.thefreedictionary.com/Holding；改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Ownership；属性限制：∃ hasOwnedThing.Asset（fibo-fbc-pas-fpas-12） |
| Position（头寸） | 定义：投资者在某一特定资产（如某只单一证券）中的权益，即持有。解释性注释：头寸可以为多头或空头，且可以属于任何资产类别，如股票、债券、期货或期权。头寸可以是未平仓（当前）的或已平仓（过去）的，但在通常用法中，除非明确称某头寸已平仓，否则即假定其指未平仓头寸。改编自：http://www.investorwords.com/3748/position.html；改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Holding；属性限制：= 1 hasOwnedThing.Asset（fibo-fbc-pas-fpas-13） |
| Product（产品，扩展） | about：Product（fibo-fnd-pas-pas） | 属性限制：≥ 0 isCharacterizedBy.Catalog（fibo-fbc-pas-fpas-03） |

金融行业业务本体：金融业务与商业，v1.0　89

===== [原文第 100 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RegulatedCommodity（受监管大宗商品） | 定义：处于监管机构（如商品期货交易委员会（Commodities Futures Trading Commission，CFTF）（译注：原文如此，应为 CFTC））管辖之下的大宗商品，包括在有组织合同市场中交易的任何大宗商品。解释性注释：CFTC 在美国就信息与披露、公平交易行为、公司与个人的注册、客户资金保护、记录保存以及维护有序的期权与期货市场等事项执行监管。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Commodity；属性限制：∃ isGovernedBy.Jurisdiction（fibo-fbc-pas-fpas-09）；属性限制：∃ isRegulatedBy.RegulatoryAgency（fibo-fbc-pas-fpas-10） |
| Trade（交易） | 定义：参与自愿协商的各方之间达成的协议，以及以某种对价（如他人拥有的期望货物和服务）交换货物和/或服务。解释性注释：货币作为交换媒介的出现，使交易得以比早期交易形式（如以物易物）远为简单且有效的方式进行。在金融市场中，交易（trading）也可以指执行一笔涉及证券卖出与买入的交易。解释性注释：卖方必须将所售大宗商品交付买方；买方必须在约定日期支付约定的购买价款，其形式可以为其他货物或服务。解释性注释：交易活动通常包括：(a) 经常性地承销或经营证券，利率、汇率、大宗商品、股权及信用衍生合同，其他金融工具以及其他资产以供转售；(b) 主要为在近期出售之目的、或以从短期价格变动中获利转售为意图，取得或建立此类项目的头寸；以及 (c) 为便利客户或为其他交易目的而取得或建立此类项目的头寸。（来源：《合并状况与收入报告编制指引》（FFIEC 031 与 041），附表 RC-D——交易资产与负债，2013 年。）改编自：http://www.investopedia.com/terms/trade.asp；改编自：Deutsche Bank（德意志银行）关于交易生命周期的演示材料，见 http://www.slideshare.net/ahaline/23512555-tradelifecycle | 父类：TransactionEvent；属性限制：∃ isEmbodiedIn.Contract（fibo-fbc-pas-fpas-14）；≥ 0 isIdentifiedBy.TradeIdentifier（fibo-fbc-pas-fpas-17）；≥ 0 isFacilitatedBy.Trader（fibo-fbc-pas-fpas-19）；∃ involves (Contract ⊔ Good ⊔ Service)（fibo-fbc-pas-fpas-15、fibo-fbc-pas-fpas-16） |

90　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 101 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| TradeIdentifier（交易标识符） | 定义：某一交易的标识符 | 父类：Identifier；属性限制：= 1 identifies.Trade（fibo-fbc-pas-fpas-18） |
| Trader（交易员） | 定义：代表客户或金融服务提供方在任何金融市场从事金融资产转让的个体、组织或其代表。改编自：http://www.investopedia.com/terms/t/trader.asp | 父类：ServiceProvider；属性限制：∃ facilitates.Trade（fibo-fbc-pas-fpas-20）；∃ isPlayedBy (∃ hasCapacity.ContractualCapability)（fibo-fbc-pas-fpas-21、fibo-fbc-pas-fpas-22） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| facilitates（促成） | 定义：提供使某一事件、任务、会话或其他事物得以发生的情境。改编自：http://www.webster-dictionary.org/definition/facilitate | |
| hasConstituent（拥有成分） | 定义：某一集合或集的基本部分、组成成分或元素。改编自：http://www.merriam-webster.com/dictionary/constituent | 父属性：hasPart；定义域：Collection |
| isConstituentOf（是……的成分） | 定义：指明某一事物为其基本部分、组成成分或元素的集合。改编自：http://www.merriam-webster.com/dictionary/constituent | 父属性：isPartOf；值域：Collection；属性公理：hasConstituent 的逆属性 |
| isEmbodiedIn（体现于） | 定义：指明某一事物在某一情境中的表征或有形形式。改编自：http://www.collinsdictionary.com/dictionary/english/embodies | 属性公理：embodies 的逆属性 |
| isFacilitatedBy（由……促成） | 定义：指明在某一情境中加速某一事件、交易、会话或其他事物的人或物。改编自：http://www.webster-dictionary.org/definition/facilitate | 属性公理：facilitates 的逆属性 |

#### 9.4.2 本体：客户与账户

本本体提供账户、账户持有人、账户提供方、客户关系经理等基本概念，它们是金融服务提供方描述客户并确定对手方身份时常用的概念。

金融行业业务本体：金融业务与商业，v1.0　91

===== [原文第 102 页] =====

表 9.18 客户与账户本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | ClientsAndAccounts.rdf |
| sm:fileAbbreviation | fibo-fbc-pas-caa |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/ClientsAndAccounts/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20150801/ProductsAndServices/ClientsAndAccounts/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/ |

[图：图 9.46 —— 客户与账户类层次结构，图见原文档]

图 9.46 概览本本体中的基本概念，包括主继承层次结构。

随后的各图突出展示客户与账户本体的不同方面。

92　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 103 页] =====

[图] 原文第 103 页为整页插图（图题：图 9.47 —— 账户的定义），图见原文档

图 9.47 给出账户的基本定义：账户是一种由账号标识的书面合同，至少有两方与之关联——账户提供方和一个或多个账户持有人。

金融行业业务本体：金融业务与商业，v1.0　93

===== [原文第 104 页] =====

[图] 原文第 104 页为整页插图（图题：图 9.48 —— 账户持有人与账户提供方的定义），图见原文档

图 9.48 给出账户持有人的基本定义——账户持有人既是客户（client）又是顾客（customer），其身份为账户的一方当事参与方；同时给出账户提供方的定义——账户提供方是身份为账户一方当事参与方的服务提供方。

94　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 105 页] =====

[图] 原文第 105 页为整页插图（图题：图 9.49 —— 会计交易事件的定义），图见原文档

图 9.49 给出会计交易事件的定义：会计交易事件是作用于某一账户的交易事件。

金融行业业务本体：金融业务与商业，v1.0　95

===== [原文第 106 页] =====

[图] 原文第 106 页为整页插图（图题：图 9.50 —— 账户专用服务协议的定义），图见原文档

如图 9.50 所示，账户专用服务协议具有至少一个作为账户提供方的合同方和至少一个作为账户持有人的合同方，且该协议适用于某一账户。

96　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 107 页] =====

[图] 原文第 107 页为整页插图（图题：图 9.51 —— 客户关系经理的定义），图见原文档

如图 9.51 所示，客户关系经理是管理某一账户的责任方。客户与账户本体中所定义概念的详细信息在表 9.19 中给出。

表 9.19 客户与账户本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Account（账户） | 定义：买方与卖方之间可在日后付款的合同关系。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：WrittenContract；属性限制：= 1 isIdentifiedBy.AccountNumber（fibo-fbc-pas-caa-01）；属性限制：∃ hasPartyInRole.AccountProvider（fibo-fbc-pas-caa-02）；属性限制：∃ hasPartyInRole.AccountHolder（fibo-fbc-pas-caa-03） |
| AccountHolder（账户持有人） | 定义：持有某一账户的参与方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Client；父类：Customer；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.Account)（fibo-fbc-pas-caa-05、fibo-fbc-pas-caa-06） |

金融行业业务本体：金融业务与商业，v1.0　97

===== [原文第 108 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AccountingTransactionEvent（会计交易事件） | 定义：以账户账簿中的分录确认的事件或状况。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014 | 父类：TransactionEvent；属性限制：∃ appliesTo.Account（fibo-fbc-pas-caa-09） |
| AccountNumber（账号） | 定义：为便于指代每一客户的活动而分配给每一客户账户的标识符。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Identifier；属性限制：= 1 identifies.Account（fibo-fbc-pas-caa-04） |
| AccountProvider（账户提供方） | 定义：提供账户并为其提供服务维护的服务提供方 | 父类：ServiceProvider；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.Account)（fibo-fbc-pas-caa-07、fibo-fbc-pas-caa-08） |
| AccountSpecificServiceAgreement（账户专用服务协议） | 定义：特定于账户的服务协议，适用于客户持有多个条款与条件各不相同账户的情形。解释性注释：金融服务提供方的顾客往往持有多个账户——经纪账户、支票与储蓄账户、信托账户等——这些账户可能各有与之相关的特定条款与条件。 | 父类：ServiceAgreement；属性限制：∃ hasContractParty.AccountProvider（fibo-fbc-pas-caa-10）；属性限制：∃ hasContractParty.AccountHolder（fibo-fbc-pas-caa-11）；属性限制：∃ appliesTo.Account（fibo-fbc-pas-caa-12） |
| RelationshipManager（客户关系经理） | 定义：管理客户账户（或账户组合）并监督其与服务提供方关系的责任方 | 父类：ResponsibleParty；属性限制：∃ manages.Account（fibo-fbc-pas-caa-13） |

98　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 109 页] =====

## 10 特定司法管辖区的本体

### 10.1 概述

本条款定义构成金融业务与商业规范的各特定司法管辖区本体中所规定的术语、定义、关系及附加逻辑。注意，这些内容仅作为起点提供，并不求全面。尽管如此，本条款给出的定义反映了参与贡献的主题专家（SME）所识别的一些较为重要的特定司法管辖区实体。

### 10.2 美国特定司法管辖区本体

此处定义的各本体在 FBC 功能实体模块内的一个名为 NorthAmericanEntities 的子文件夹中管理。

#### 10.2.1 本体：美国金融服务实体

本本体以特定于美国的额外金融服务提供方扩展 FBC 中的主金融服务实体本体。

表 10.1 美国金融服务实体本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | USFinancialServicesEntities.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-usfse |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities/ |

金融行业业务本体：金融业务与商业，v1.0　99

===== [原文第 110 页] =====

[图] 原文第 110 页为整页插图（图题：图 10.1 —— 美国金融服务实体顶层类层次结构），图见原文档

图 10.1 概览本本体中的基本概念，包括主继承层次结构。注意，这些实体之间的主要区别涉及：(1) 它们提供的服务，(2) 谁监管这些服务，以及 (3) 它们的法律形式。随后的各图突出展示美国金融服务实体本体的其他内容，包括更多的存款机构。

100　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 111 页] =====

[图] 原文第 111 页为整页插图（图题：图 10.2 —— 美国特有存款机构类层次结构），图见原文档

图 10.2 给出美国特有存款机构的层次结构。注意，区分其中一些较重要机构的限制条件并未在此处给出，而是在美国特定司法管辖区监管机构本体中提供，以便就“谁监管它们”作出区分。

金融行业业务本体：金融业务与商业，v1.0　101

===== [原文第 112 页] =====

[图] 原文第 112 页为整页插图（图题：图 10.3 —— 协议公司与埃奇公司），图见原文档

如图 10.3 所示，协议公司（Agreement Corporation）与埃奇公司（Edge Corporation）依定义被标识为公司（corporation）。

美国特定司法管辖区金融服务实体本体中所定义概念的详细信息在表 10.2 中给出。

表 10.2 美国金融服务实体本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AgreementCorporation（协议公司） | 定义：由某一州特许设立、从事国际银行业务的公司，因其与美联储（Fed）理事会签订“协议”、承诺将自身活动限于获准范围而得名。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：FinancialServiceProvider；属性限制：= 1 hasIdentity.Corporation（fibo-fbc-fct-usfse-01） |
| CooperativeBank（合作银行） | 定义：位于马萨诸塞州、新罕布什尔州、罗得岛州或佛蒙特州的州特许储蓄协会。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：ThriftInstitution |

102　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 113 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CreditUnion（信用合作社） | 定义：为促进其成员节俭储蓄、并为节俭或生产性目的创设信贷来源而组建的合作性协会。解释性注释：只要将资金存入信用合作社账户，你就成为部分所有者并分享该社的盈利。信用合作社可以由大型公司或组织为其员工和成员设立。定义来源：http://www.ncua.gov/Legal/Documents/fcu_act.pdf；另见：http://www.investopedia.com/terms/c/creditunion.asp | 父类：ThriftInstitution |
| EdgeCorporation（埃奇公司） | 定义：由联邦储备系统特许设立、从事国际银行业务与金融业务的公司。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：FinancialServiceProvider；属性限制：= 1 hasIdentity.Corporation（fibo-fbc-fct-usfse-01） |
| FarmCreditSystemInstitution（农业信贷系统机构） | 定义：受农业信贷管理局（Farm Credit Administration）监督、检查和监管、并依经修订的《1971 年农业信贷法》（Farm Credit Act of 1971，12 U.S.C. 2001 及以下）运营的任何联邦特许金融机构。所有农业信贷系统机构均为联邦特许的美国工具机构。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：FinancialInstitution |

金融行业业务本体：金融业务与商业，v1.0　103

===== [原文第 114 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FinancialHoldingCompany（金融控股公司） | 定义：从事广泛银行相关业务的金融实体，由 1999 年《格雷姆-里奇-比利雷法案》（Gramm-Leach-Bliley Act）创设。解释性注释：这些业务包括：保险承保、证券经营与承销、金融与投资咨询服务、商人银行、发行或销售银行合格资产的证券化权益，以及一般性地从事《银行控股公司法》授权的任何非银行业务。联邦储备委员会负责监督金融控股公司的财务状况与业务活动。类似地，任何主要从事金融活动、其总收入中有 85% 或以上来自金融服务的非银行商业公司，也可选择成为金融控股公司。此类公司须在十年内出售任何非金融（商业）业务。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：USBankHoldingCompany |
| IndustrialBank（产业银行） | 定义：通过销售名为“投资份额”的凭证以及接受存款筹集资金的有限服务金融机构。解释性注释：产业银行常被称为莫里斯计划银行（Morris Plan bank）或产业贷款公司，其与商业贷款公司的区别在于产业银行除发放消费贷款外还接受存款。产业银行与商业银行的不同在于它们不提供活期存款（支票）账户。产业银行不受联邦储备系统监管。 | 父类：Bank |
| MutualSavingsBank（互助储蓄银行） | 定义：主要接受个人存款并将其大部分资金投放于抵押贷款的金融机构。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：SavingsBank |
| NationalBank（国家银行） | 定义：特许由货币监理署（OCC）而非州银行主管部门批准的商业银行。解释性注释：国家银行必须是联邦储备系统的成员，并属于联邦存款保险公司。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：CommercialBank、USBank |

104　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 115 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NonDepositoryTrustCompany（非存款信托公司） | 定义：接受并执行信托但不发行货币的信托公司；非存款信托公司既可为联邦储备成员，也可为联邦储备非成员。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：NonDepositoryInstitution |
| SavingsAndLoanAssociation（储蓄与贷款协会） | 定义：主要接受个人存款并将其资金主要导入住宅抵押贷款的金融机构。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：ThriftInstitution |
| SavingsAndLoanHoldingCompany（储蓄与贷款控股公司） | 定义：直接或间接控制某一储蓄协会或另一家储蓄与贷款控股公司的公司，并明确排除任何同时是银行控股公司的公司。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：FinancialServiceProvider；类公理：¬ BankHoldingCompany |
| SavingsBank（储蓄银行） | 定义：为通过就储蓄支付利息股利以鼓励节俭而组建的银行机构；储蓄银行可兼具州与联邦隶属关系，例如州储蓄银行与联邦储蓄银行。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：ThriftInstitution |
| StateCharteredBank（州特许银行） | 定义：特许由某一州银行主管部门批准的商业银行。解释性注释：州特许银行可以是也可以不是联邦储备系统的成员，但通常属于联邦存款保险公司；对于非联邦储备系统成员的州特许银行，联邦存款保险公司可以是其主要联邦监管者。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：CommercialBank、USBank |
| ThriftInstitution（储蓄机构） | 定义：主要接受储蓄账户存款并将大部分所得投资于抵押贷款的组织；储蓄银行、储蓄与贷款协会以及信用合作社都是储蓄机构的例子。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：SavingsAssociation |

金融行业业务本体：金融业务与商业，v1.0　105

===== [原文第 116 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| USBank（美国银行） | 定义：获许可在美国开展业务的银行。解释性注释：《1956 年银行控股公司法》将银行定义为接受支票账户（支票）或发放商业贷款、且其存款由某一联邦存款保险机构承保的任何存款型金融中介。银行充当资金供给方与资金使用方之间的中间人，以自身的信用判断替代资金最终供给方的信用判断，并从三个来源收集资金：支票账户、储蓄与定期存款；向其他银行的短期借款；以及股权资本。银行通过将这些资金再投资于较长期资产来盈利。解释性注释：按《1940 年投资公司法》的规定，银行是符合下列条件的金融中介：(a) 存款机构（定义见《联邦存款保险法》第 3 条）或外国银行的分行或代理处（该等术语定义见《1978 年国际银行法》第 1(b) 条）；(b) 联邦储备系统的成员银行；(c) 依任何州或美国法律开展业务的任何其他银行机构或信托公司（无论是否注册成立），其业务的相当部分由接受存款或行使与货币监理署授权国家银行行使的权力类似的受托权力构成，且受对银行有监督权的州或联邦当局监督与检查，且其运营并非为规避本编规定之目的；以及 (d) 本项 (a)、(b) 或 (c) 目所列任何机构或商号的接管人、保护人（conservator）或其他清算代理人。改编自：《联邦存款保险法》定义，https://www.fdic.gov/regulations/laws/rules/1000-400.html#fdic1000sec.3a；另见：https://www.sec.gov/about/laws/ica40.pdf | 父类：Bank |

106　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 117 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| USBankHoldingCompany（美国银行控股公司） | 定义：获许可在美国开展业务、并依《1956 年银行控股公司法》受联邦储备系统监管与监督的银行控股公司。解释性注释：据 FFIEC，银行控股公司是拥有和/或控制一家或多家美国银行、或拥有一家或多家银行或对其拥有控制性权益的公司。银行控股公司还可以拥有另一家银行控股公司，后者转而拥有或控制一家银行；位于所有权链顶端的公司称为顶层持股公司（top holder）。理事会负责监管与监督银行控股公司，即使该控股公司所拥有的银行处于另一联邦机构（OCC 或 FDIC）的主要监督之下。定义来源：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：BankHoldingCompany |

#### 10.2.2 本体：美国监管机构

本本体以特定于美国的额外监管者扩展 FBC 中的主监管机构本体，并依据监管者是谁对某些美国金融服务实体加以增强。

鉴于本本体所表示个体数量众多且其间关系复杂，本文不包含与之对应的类图。但表示美国特定监管机构所需的附加类定义于表 10.4。相应的机器可读文件被视为本规范的规范性组成部分。

表 10.3 美国监管机构本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | USRegulatoryAgencies.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-usjrga |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAMericanEntities/USRegulatoryAgencies/ |
| sm:dependsOn | http://www.omg.org/spec/LCC/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/ |

金融行业业务本体：金融业务与商业，v1.0　107

===== [原文第 118 页] =====

| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/BusinessRegistries/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities/ |

美国监管机构本体的详细定义及相关注释在表 10.4 中提供。注意，该表不含本本体所含个体的定义，其中部分个体在上文各图中得到部分建模，其完整内容见机器可读文件。

表 10.4 美国监管机构本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ABAIINRegistryEntry（ABA IIN 注册库条目） | 定义：ABA IIN 注册库中的条目；该注册库是美国银行家协会（ABA）为其签发发卡行识别码（IIN）的机构收集的金融机构特征资料库 | 父类：RegistryEntry；属性限制：∃ comprises.IssuerIdentificationNumber（fibo-fbc-fct-）；属性限制：∃ isPartOf.ABAIINRegistry（fibo-fbc-fct-）；属性限制：∃ appliesTo.FinancialInstitution（fibo-fbc-fct-） |

108　金融行业业务本体：金融业务与商业，v1.0
===== [原文第 119 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ABARTNRegistryEntry（ABA RTN 注册库条目） | 定义：ABA RTN 注册库中的条目；该注册库是由 ABA 注册官（ABA Registrar）代表美国银行家协会（ABA）收集的金融机构特征资料库。定义来源：http://www.accuity.com/aba-registrar/ | 父类：RegistryEntry；属性限制：∃ comprises.RoutingTransitNumber（fibo-fbc-fct-）；属性限制：∃ isPartOf.ABARTNRegistry（fibo-fbc-fct-）；属性限制：∃ appliesTo.FinancialInstitution（fibo-fbc-fct-） |
| ABARTNRegistryEntry（ABA RTN 注册库条目） | 定义：ABA RTN 注册库中的条目；该注册库是由 ABA 注册官代表美国银行家协会（ABA）收集的金融机构特征资料库。定义来源：http://www.accuity.com/aba-registrar/ | 父类：RegistryEntry；属性限制：∃ comprises.RoutingTransitNumber（fibo-fbc-fct-）；属性限制：∃ isPartOf.ABARTNRegistry（fibo-fbc-fct-）；属性限制：∃ appliesTo.FinancialInstitution（fibo-fbc-fct-）（译注：提取稿中本行在原表中重复出现两次，译文照录） |
| FDICCertificateNumber（FDIC 存款保险证书编号） | 定义：FDIC 在批准某一存款机构的保险申请时向该机构签发的标识符。改编自：http://www.fdic.gov/ | 父类：RegistryIdentifier；属性限制：∃ isRegisteredBy.FederalDepositInsurerAndRegulator（fibo-fbc-fct-）；属性限制：∃ isRegisteredIn.FDICInstitutionDirectory（fibo-fbc-fct-）；属性限制：= 1 identifies.DepositoryInstitution（fibo-fbc-fct-） |
| FDICRegistryEntry（FDIC 注册库条目） | 定义：FDIC 机构名录中的条目；该名录是 FDIC 就其承保机构收集的金融机构特征资料库。定义来源：https://www2.fdic.gov/idasp/main.asp | 父类：RegistryEntry；属性限制：∃ comprises.FDICCertificateNumber（fibo-fbc-fct-）；属性限制：∃ isPartOf.FDICInstitutionDirectory（fibo-fbc-fct-）；属性限制：∃ appliesTo.DepositoryInstitution（fibo-fbc-fct-） |

金融行业业务本体：金融业务与商业，v1.0　109

===== [原文第 120 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FederalReserveDistrict（联邦储备区） | 定义：美国的某一区域，标明某一联邦储备银行的管辖范围，以该储备银行所在城市编号并命名。解释性注释：联邦储备系统正式以编号与储备银行城市标识各联邦储备区。在第 12 联邦储备区，西雅图分行服务阿拉斯加州，旧金山储备银行服务夏威夷州。联邦储备系统对各联邦领地与属地的服务如下：纽约储备银行服务波多黎各自由邦和美属维尔京群岛；旧金山储备银行服务美属萨摩亚、关岛和北马里亚纳群岛自由邦。理事会于 1996 年 2 月修订了系统的分行辖界。改编自：http://federalreserve.gov/otherfrb.htm | 父类：Jurisdiction；属性限制：= 1 isIdentifiedBy.FederalReserveDistrictIdentifier（fibo-fbc-fct-） |
| FederalReserveDistrictBank（联邦储备区银行） | 定义：某一联邦储备区及其成员银行，对美国某一特定区域拥有管辖权，以该储备银行所在城市命名。改编自：http://federalreserve.gov/ | 父类：CentralBank、FRSMemberBank；属性限制：= 1 hasJurisdiction.FederalReserveDistrict（fibo-fbc-fct-） |
| FederalReserveDistrictIdentifier（联邦储备区标识符） | 定义：与某一联邦储备区相关联的标识符 | 父类：Identifier；属性限制：= 1 identifies.FederalReserveDistrict（fibo-fbc-fct-） |
| FinancialHoldingCompany（金融控股公司，扩展） | about：FinancialHoldingCompany | 属性限制：∃ hasPrimaryFederalRegulator.FederalReserveBoardAsFunctionalEntity（fibo-fbc-fct-） |
| FRSMemberBank（联邦储备系统（FRS）成员银行） | 定义：联邦储备系统成员银行。改编自：/ http://federalreserve.gov | 父类：FinancialInstitution；属性限制：∃ isPartOf.FederalReserveRegulatoryAgencyAndCentralBank（fibo-fbc-fct-） |
| FRSNonMemberBank（联邦储备系统（FRS）非成员银行） | 定义：非联邦储备系统成员银行的金融机构。改编自：http://federalreserve.gov/ | 父类：FinancialInstitution；类公理：¬ FRSMemberBank |

110　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 121 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FRSStateMemberBank（联邦储备系统（FRS）州成员银行） | 定义：州特许且为联邦储备系统成员的商业银行。改编自：http://www.ffiec.gov/nicpubweb/Content/HELP/Institution%20Type%20Description.htm | 父类：FRSMemberBank；父类：StateCharteredBank |
| InstitutionType（机构类型） | 定义：按国家信息中心（NIC）注册库定义的金融机构分类方案 | 父类：IndustrySectorClassifier；属性限制：∃ classifies.FinancialServiceProvider（fibo-fbc-fct-）；类公理：≡ (AgreementCorporation ⊔ BankHoldingCompany ⊔ BrokerageFirm ⊔ CommercialBank ⊔ CooperativeBank ⊔ CreditUnion ⊔ EdgeCorporation ⊔ FarmCreditSystemInstitution ⊔ FinancialHoldingCompany ⊔ FRSMemberBank ⊔ FRSNonMemberBank ⊔ IndustrialBank ⊔ InsuranceCompany ⊔ NationalBank ⊔ NonDepositoryTrustCompany ⊔ SavingsBank ⊔ SavingsAndLoanAssociation ⊔ SavingsAndLoanHoldingCompany ⊔ StateCharteredBank) |
| IssuerIdentificationNumber（发卡行识别号，IIN） | 定义：使某一信用卡、借记卡或其他卡可被识别为由某一特定金融机构发行的编号系统。解释性注释：在美国，IIN 由美国银行家协会（ABA）直接签发。ABA 是 ISO/IEC 7812 的注册管理机构（RA），换言之，ISO/IEC 7812 正是定义 IIN 的标准。解释性注释：发卡行识别号（IIN）是为单一发卡机构所独有的六位数字。该号码仅用于标识发卡机构，不用以标识与该发卡机构相关的特定产品、服务或地区。改编自：http://www.investopedia.com/terms/i/issuer-identification-number-iin.asp；另见：https://en.wikipedia.org/wiki/ISO/IEC_7812 | 父类：RegistryIdentifier；属性限制：∃ isRegisteredBy.AmericanBankersAssociationRegistrationAuthority（fibo-fbc-fct-）；属性限制：∃ isRegisteredIn.ABAIINRegistry（fibo-fbc-fct-）；属性限制：= 1 identifies.FinancialInstitution（fibo-fbc-fct-） |

金融行业业务本体：金融业务与商业，v1.0　111

===== [原文第 122 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NationalBank（国家银行，扩展） | | 父类：FRSMemberBank；属性限制：∃ hasPrimaryFederalRegulator.NationalBakingRegulator（fibo-fbc-fct-） |
| NICRegistryEntry（国家信息中心（NIC）注册库条目） | 定义：国家信息中心（NIC）资料库中的条目；该资料库是联邦储备系统收集的金融数据与机构特征资料库。定义来源：http://www.ffiec.gov/nicpubweb/nicweb/NicHome.aspx | 父类：RegistryEntry；属性限制：∃ comprises.ResearchStatisticsSupervisionDiscountIdentifier（fibo-fbc-fct-）；属性限制：∃ isPartOf.NationalInformationCenterRepository（fibo-fbc-fct-）；属性限制：∃ appliesTo.FinancialServiceProvider（fibo-fbc-fct-）；属性限制：∃ specifies.InstitutionType（fibo-fbc-fct-） |
| PrimaryFederalRegulator（主要联邦监管者） | 定义：按国家信息中心（NIC）注册库定义的某一机构的主要联邦监管者。定义来源：http://www.ffiec.gov/nicpubweb/nicweb/NicHome.aspx | 父类：RegulatoryAgency；属性限制：∃ isPlayedBy oneOf (FarmCreditAdministration, FederalDepositInsuranceCorporation, FederalHousingFinanceAgency, FederalReserveSystem, NationalCreditUnionAdministration, OfficeOfThriftSupervision) |
| ResearchStatisticsSupervisionDiscountIdentifier（研究、统计、监督与规制以及贴现与信贷标识符，RSSD ID） | 定义：由联邦储备系统分配给金融机构的唯一标识符。改编自：https://cdr.ffiec.gov/CDR/Public/CDRHelp/FAQs1205.htm#FAQ16；另见：http://www.federalreserve.gov/reportforms/mdrm/pdf/RSSD.PDF | 父类：RegistryIdentifier；属性限制：∃ isRegisteredBy.FederalReserveRegulatoryAgencyAndCentralBank（fibo-fbc-fct-）；属性限制：∃ isRegisteredIn.NationalInformationCenterRepository（fibo-fbc-fct-）；属性限制：= 1 identifies.FinancialServiceProvider（fibo-fbc-fct-） |

112　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 123 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RoutingTransitNumber（路由转运号，RTN） | 定义：在美国用于标识某一银行或其他金融机构以清算资金或处理支票的唯一九位标识符；支票上出现的路由转运号特指持有该支票取款账户的银行机构。解释性注释：路由转运号由 Accuity 代表美国银行家协会（ABA）签发。解释性注释：ABA RTN 最初是为便于将纸质支票分拣、成捆并运回出票人（支票开具者）账户而设计的。随着新的支付方式（ACH 与电汇）得到开发，该系统随之扩展以适应这些支付方式。联邦储备银行处理 Fedwire 资金转账需要 ABA RTN，自动清算所处理直接存款、账单支付及其他此类自动化转账同样需要它。改编自：http://www.investopedia.com/terms/r/routing_transit_number.asp；另见：http://www.accuity.com/aba-registrar/ | 父类：RegistryIdentifier；属性限制：∃ isRegisteredBy.AmericanBankersAssociationRTNRegistrationAuthority（fibo-fbc-fct-）；属性限制：∃ isRegisteredIn.ABARTNRegistry（fibo-fbc-fct-）；属性限制：= 1 identifies.FinancialInstitution（fibo-fbc-fct-） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasPrimaryFederalRegulator（拥有主要联邦监管者） | 定义：指明某一机构的主要联邦监管者 | 父属性：has；定义域：FinancialServiceProvider；值域：PrimaryFederalRegulator |

### 10.3 加拿大特定司法管辖区本体

此处定义的各本体在 FBC 功能实体模块内的一个名为 NorthAmericanEntities 的子文件夹中管理。

#### 10.3.1 本体：加拿大金融服务实体

本本体以特定于加拿大的额外金融服务提供方扩展 FBC 中的主金融服务实体本体。

金融行业业务本体：金融业务与商业，v1.0　113

===== [原文第 124 页] =====

注意，本本体并不求详尽无遗，而是为开发更丰富的服务加拿大公众的金融服务实体集提供一个起点。

表 10.5 加拿大金融服务实体本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | CAFinancialServicesEntities.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-cafse |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities/ |

[图] 原文第 124 页为整页插图（图题：图 10.4 —— 加拿大金融服务实体），图见原文档

114　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 125 页] =====

图 10.4 概览本本体，包括继承层次结构。注意，加拿大与美国信用合作社的主要区别在于 SavingsAssociation 与 CreditUnion 之间没有中间层次。

表 10.6 加拿大金融服务实体本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CreditUnion（信用合作社） | 定义：非营利金融机构，通常由某一公司、工会或宗教团体的员工组成，作为为促进其成员节俭储蓄、并为节俭或生产性目的创设信贷来源而组建的合作性协会运营。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；另见：http://www.investopedia.com/terms/c/creditunion.asp | 父类：SavingsAssociation；属性限制：= 1 hasIdentity.NotForProfitCorporation（fibo-fbc-fct-cafse-01） |

#### 10.3.2 本体：加拿大监管机构

本本体以特定于加拿大的额外监管者扩展 FBC 中的主监管机构本体。

注意，本本体并不求详尽无遗，而是为开发更丰富的服务加拿大公众的监管机构集提供一个起点。它仅包含个体，因此下面仅给出相关元数据。但与本本体关联的机器可读文件仍被视为本规范的规范性组成部分。

表 10.7 加拿大监管机构本体元数据

| **元数据术语** | **取值** |
|---|---|
| sm:filename | CARegulatoryAgencies.rdf |
| sm:fileAbbreviation | fibo-fbc-fct-cajrga |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FBC/20160801/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies/ |
| sm:dependsOn | http://www.omg.org/spec/LCC/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities |

金融行业业务本体：金融业务与商业，v1.0　115
===== [原文第 126 页] =====

| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies/；http://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities/ |

116　金融行业业务本体：金融业务与商业，v1.0

===== [原文第 127 页] =====

## 附录 A：交付物（规范性）

FIBO 本体以下列形式交付：(1) RDF/XML 序列化的 OWL（规范且权威）；(2) UML XMI，由 UML 序列化并应用了 RDF 与 OWL 的 ODM 构造型（规范性）；(3) ODM XMI，基于 RDF 与 OWL 的 ODM MOF 元模型序列化（规范性）；以及 (4) 可视本体建模器（Visual Ontology Modeler，VOM）模型文件，基于 MagicDraw 的 VOM 插件（辅助性）。若 OWL 文件、ODM XMI 与 UML XMI 之间存在差异，以 OWL 文件为准，其次为 UML XMI，最后为 ODM XMI。

无论其形式如何，金融业务与商业（FBC）所含的每个本体均规范性引用 DCMI 都柏林核心元数据术语（Dublin Core Metadata Terms）[1]、W3C 简单知识组织系统（SKOS）推荐标准[2]以及 OMG 架构委员会的规范元数据建议（Specification Metadata Recommendation）[3]，上述文献不属于本规范的组成部分。部分特定司法管辖区本体还引用了 OMG 的《语言、国家与代码》（LCC）规范。

各 RDF/XML 文件按模块（目录）组织，并在给定模块内按名称的字母顺序排列，如每个 OWL 文件的 URI 结构所示。这些文件是符合 UTF-8 且同时符合 OWL 2 的 XML Schema 文件，可用任何文本编辑器、XML 编辑器或 RDF/OWL 编辑器查看。它们已通过 W3C RDF 验证器与曼彻斯特大学 OWL 2 验证器验证其语法正确性；并使用来自 Complexible（前身为 Clark & Parsia）的 Pellet OWL 2 推理器以及来自牛津大学的 HermiT OWL 2 推理器检查了其逻辑一致性。预期在本规范获通过后，这些 OWL 本体将可从 OMG 站点连同技术文档（HTML）一起解引。

[1] http://www.dublincore.org/documents/dcmi-terms/

[2] http://www.w3.org/TR/2009/REC-skos-reference-20090818/

[3] http://www.omg.org/techprocess/ab/SpecificationMetadata/

金融行业业务本体：金融业务与商业，v1.0　117

===== [原文第 128 页] =====

本页有意留白。

118　金融行业业务本体：金融业务与商业，v1.0
