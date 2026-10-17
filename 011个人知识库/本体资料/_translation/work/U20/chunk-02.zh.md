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
