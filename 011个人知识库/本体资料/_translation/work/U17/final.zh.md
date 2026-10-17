# SSN 语义传感器网络本体（中文全译）

> 原文：Ssn Semantic Sensor Network Ontology (W3C).pdf ｜ 来源：W3C ｜ 原文页数：81 页

[图：W3C 与 OGC 标志，图见原文档]

## 语义传感器网络本体（Semantic Sensor Network Ontology）

## W3C 推荐标准，2017 年 10 月 19 日（链接错误于 2017 年 12 月 8 日更正）

本版本：  
https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/

最新发布版本：  
https://www.w3.org/TR/vocab-ssn/

最新编辑草案：  
https://w3c.github.io/sdw/ssn/

实现报告：  
https://w3c.github.io/sdw/ssn-usage/

上一版本：  
https://www.w3.org/TR/2017/PR-vocab-ssn-20170907/

编辑：  
Armin Haller，澳大利亚国立大学（Australian National University）

Krzysztof Janowicz，加州大学圣塔芭芭拉分校（University of California, Santa Barbara）

Simon Cox，联邦科学与工业研究组织（CSIRO）

Danh Le Phuoc，柏林工业大学（Technical University of Berlin）

Kerry Taylor，澳大利亚国立大学（Australian National University）

Maxime Lefrançois，圣艾蒂安国立高等矿业学校（École Nationale Supérieure des Mines de Saint-Étienne）

贡献者（按字母顺序排列）：  
Rob Atkinson，Metalinkage

Raúl García-Castro，马德里理工大学（Universidad Politécnica de Madrid）

Joshua Lieberman，Tumbling Walls

Claus Stadler，莱比锡大学（Universität Leipzig）

代码仓库：  
GitHub（https://github.com/w3c/sdw）

议题列表（Issues）：  
https://github.com/w3c/sdw/issues

OGC 文档编号：  
OGC 16-079

请查阅勘误表（errata，https://www.w3.org/2017/10/vocab-ssn-errata.html）以了解发布以来报告的错误或问题。

另请参阅本文件的已有译文（translations，https://www.w3.org/2003/03/Translations/byTechnology?technology=vocab-ssn）。

版权所有 © 2017 OGC 与 W3C（MIT、ERCIM、Keio、北京航空航天大学 Beihang），W3C 责任限制（liability）、商标（trademark）及文档使用（document use）规则适用。

------------------------------------------------------------------------

## 摘要

语义传感器网络（Semantic Sensor Network，SSN）本体是一个用于描述传感器及其观测（observation）、所涉及的规程（procedure）、被研究的关注要素（feature of interest）、为此所使用的样本（sample）、被观测的属性（property），以及执行器（actuator）的本体。SSN 采用水平与垂直双向的模块化体系结构，通过纳入一个轻量但自包含的核心本体——SOSA（Sensor, Observation, Sample, and Actuator，传感器、观测、样本与执行器）——来提供其基本类与属性。凭借不同的作用范围和不同程度的公理化（axiomatization），SSN 与 SOSA 能够支持广泛的应用与用例，包括卫星影像、大规模科学监测、工业与家庭基础设施、社会感知、公民科学（citizen science）、观测驱动的本体工程以及 Web of Things（物联网 Web）。下文将描述这两个本体，并给出其使用示例。

SSN 术语的命名空间为 http://www.w3.org/ns/ssn/。  
SOSA 术语的命名空间为 http://www.w3.org/ns/sosa/。

SSN 命名空间的建议前缀为 ssn。  
SOSA 命名空间的建议前缀为 sosa。

SSN 本体的获取地址为 http://www.w3.org/ns/ssn/。  
SOSA 本体的获取地址为 http://www.w3.org/ns/sosa/。

## 本文档的状态

状态更新（2017 年 12 月）：以下链接原先指向了错误的资源，现已在原处修正：5.1 节中指向本体图的链接、6.1.1 节中指向 DUL 命名空间的链接、6.5.1 节中指向 SOSA 与 PROV 对齐（alignment）的链接，以及附录 B.11 中指向示例相应图的链接。勘误文档（https://www.w3.org/2017/10/vocab-ssn-errata.html）中记载了其他已注意到的编辑性错误。

本节描述本文档发布时的状态。其他文档可能取代本文档。W3C 当前出版物列表及本技术报告的最新修订版可在 W3C 技术报告索引（https://www.w3.org/TR/）中查阅，网址为 https://www.w3.org/TR/。

对于 OGC——本文档由空间数据网络工作组（Spatial Data on the Web Working Group，SDWWG）编制，该工作组是 W3C 与 OGC 的联合项目（见章程 charter，https://www.w3.org/2015/spatial/charter）。本文档按照 W3C 惯例编制。在发布之时，本文档正处于 OGC 完整标准轨道（OGC Full standards track）的审批流程之中，因此其在 OGC 中的状态将在 OGC 网站上的讨论文稿（Discussion Papers）或 OGC 标准（OGC Standards）页面中标明。欢迎本文档的接受者在提出意见的同时，通知其所知悉的任何相关专利权利，并提供支持性文件。

本文档由空间数据网络工作组（https://www.w3.org/2015/spatial/）作为推荐标准（Recommendation）发布。欢迎就本文档提出意见，请发送至 GitHub 代码仓库（https://github.com/w3c/sdw/issues）。此外还提供有邮件列表存档（https://lists.w3.org/Archives/Public/public-sdw-comments/）。

请参阅工作组的实现报告（https://w3c.github.io/sdw/ssn-usage/）。

本文档已经 W3C 会员、软件开发者以及其他 W3C 工作组和相关方评审，并由主任（Director）认可为 W3C 推荐标准。本文档是稳定的文档，可用作参考资料或被其他文档引用。W3C 在制定推荐标准过程中的作用是引起对该规范的注意并促进其广泛部署，从而增强 Web 的功能与互操作性。

本文档由一个依据 W3C 专利政策（W3C Patent Policy，https://www.w3.org/Consortium/Patent-Policy/）运作的工作组编制。W3C 维护着一份与该工作组交付物相关的任何专利披露的公开清单（https://www.w3.org/2004/01/pp-impl/75471/status），该页面还包含披露专利的说明。知晓某项专利包含必要权利要求（Essential Claim(s)）的个人必须按照 W3C 专利政策第 6 节（https://www.w3.org/Consortium/Patent-Policy/#sec-Disclosure）披露相关信息。

本文档受《2017 年 3 月 1 日 W3C 流程文档》（https://www.w3.org/2017/Process-20170301/）约束。

## 目录

1. 1. 引言
2. 2. 模块化
3. 3. SSN 与 SOSA 的起源
4. 4. 公理化
    1. 4.1 命名空间
    2. 4.2 类与属性总览
    3. 4.3 观测
        1. 4.3.1 概述与示例
        2. 4.3.2 规范
            1. 4.3.2.1 sosa:ObservableProperty
            2. 4.3.2.2 sosa:Observation
            3. 4.3.2.3 sosa:observedProperty
            4. 4.3.2.4 sosa:phenomenonTime
            5. 4.3.2.5 sosa:Sensor
            6. 4.3.2.6 sosa:observes
            7. 4.3.2.7 sosa:isObservedBy
            8. 4.3.2.8 sosa:madeObservation
            9. 4.3.2.9 sosa:madeBySensor
            10. 4.3.2.10 ssn:Stimulus
            11. 4.3.2.11 ssn:isProxyFor
            12. 4.3.2.12 ssn:wasOriginatedBy
            13. 4.3.2.13 ssn:detects
    4. 4.4 执行
        1. 4.4.1 概述与示例
        2. 4.4.2 规范
            1. 4.4.2.1 sosa:ActuatableProperty
            2. 4.4.2.2 sosa:Actuation
            3. 4.4.2.3 sosa:actsOnProperty
            4. 4.4.2.4 sosa:isActedOnBy
            5. 4.4.2.5 sosa:Actuator
            6. 4.4.2.6 sosa:madeActuation
            7. 4.4.2.7 sosa:madeByActuator
    5. 4.5 采样
        1. 4.5.1 概述与示例
        2. 4.5.2 规范
            1. 4.5.2.1 sosa:Sample
            2. 4.5.2.2 sosa:hasSample
            3. 4.5.2.3 sosa:isSampleOf
            4. 4.5.2.4 sosa:Sampling
            5. 4.5.2.5 sosa:Sampler
            6. 4.5.2.6 sosa:madeSampling
            7. 4.5.2.7 sosa:madeBySampler
    6. 4.6 关注要素与属性
        1. 4.6.1 概述与示例
        2. 4.6.2 规范
            1. 4.6.2.1 sosa:FeatureOfInterest
            2. 4.6.2.2 sosa:hasFeatureOfInterest
            3. 4.6.2.3 sosa:isFeatureOfInterestOf
            4. 4.6.2.4 ssn:Property
            5. 4.6.2.5 ssn:hasProperty
            6. 4.6.2.6 ssn:isPropertyOf
            7. 4.6.2.7 ssn:forProperty
    7. 4.7 结果
        1. 4.7.1 概述与示例
        2. 4.7.2 规范
            1. 4.7.2.1 sosa:Result
            2. 4.7.2.2 sosa:hasResult
            3. 4.7.2.3 sosa:isResultOf
            4. 4.7.2.4 sosa:hasSimpleResult
            5. 4.7.2.5 sosa:resultTime
    8. 4.8 规程
        1. 4.8.1 概述与示例
        2. 4.8.2 规范
            1. 4.8.2.1 sosa:Procedure
            2. 4.8.2.2 sosa:usedProcedure
            3. 4.8.2.3 ssn:implements
            4. 4.8.2.4 ssn:implementedBy
            5. 4.8.2.5 ssn:hasInput
            6. 4.8.2.6 ssn:Input
            7. 4.8.2.7 ssn:hasOutput
            8. 4.8.2.8 ssn:Output
    9. 4.9 系统及其部署
        1. 4.9.1 概述与示例
        2. 4.9.2 规范
            1. 4.9.2.1 sosa:Platform
            2. 4.9.2.2 sosa:hosts
            3. 4.9.2.3 sosa:isHostedBy
            4. 4.9.2.4 ssn:System
            5. 4.9.2.5 ssn:hasSubSystem
            6. 4.9.2.6 ssn:Deployment
            7. 4.9.2.7 ssn:deployedSystem
            8. 4.9.2.8 ssn:hasDeployment
            9. 4.9.2.9 ssn:deployedOnPlatform
            10. 4.9.2.10 ssn:inDeployment
5. 5. 水平切分
    1. 5.1 系统能力模块
        1. 5.1.1 概述与示例
        2. 5.1.2 规范
            1. 5.1.2.1 ssn:System
            2. 5.1.2.2 ssn-system:inCondition
            3. 5.1.2.3 ssn-system:Condition
            4. 5.1.2.4 ssn-system:hasSystemCapability
            5. 5.1.2.5 ssn-system:SystemCapability
            6. 5.1.2.6 ssn-system:hasSystemProperty
            7. 5.1.2.7 ssn-system:SystemProperty
            8. 5.1.2.8 ssn-system:MeasurementRange
            9. 5.1.2.9 ssn-system:ActuationRange
            10. 5.1.2.10 ssn-system:Accuracy
            11. 5.1.2.11 ssn-system:DetectionLimit
            12. 5.1.2.12 ssn-system:Drift
            13. 5.1.2.13 ssn-system:Frequency
            14. 5.1.2.14 ssn-system:Latency
            15. 5.1.2.15 ssn-system:Precision
            16. 5.1.2.16 ssn-system:Resolution
            17. 5.1.2.17 ssn-system:ResponseTime
            18. 5.1.2.18 ssn-system:Selectivity
            19. 5.1.2.19 ssn-system:Sensitivity
            20. 5.1.2.20 ssn-system:hasOperatingRange
            21. 5.1.2.21 ssn-system:OperatingRange
            22. 5.1.2.22 ssn-system:hasOperatingProperty
            23. 5.1.2.23 ssn-system:OperatingProperty
            24. 5.1.2.24 ssn-system:MaintenanceSchedule
            25. 5.1.2.25 ssn-system:OperatingPowerRange
            26. 5.1.2.26 ssn-system:hasSurvivalRange
            27. 5.1.2.27 ssn-system:SurvivalRange
            28. 5.1.2.28 ssn-system:hasSurvivalProperty
            29. 5.1.2.29 ssn-system:SurvivalProperty
            30. 5.1.2.30 ssn-system:SystemLifetime
            31. 5.1.2.31 ssn-system:BatteryLifetime
            32. 5.1.2.32 ssn-system:qualityOfObservation
    2. 5.2 样本关系模块
        1. 5.2.1 样本关系规范
            1. 5.2.1.1 sampling:RelationshipNature
            2. 5.2.1.2 sampling:SampleRelationship
            3. 5.2.1.3 sampling:hasSampleRelationship
            4. 5.2.1.4 sampling:natureOfRelationship
            5. 5.2.1.5 sampling:relatedSample
6. 6. 垂直切分
    1. 6.1 Dolce-Ultralite 对齐模块
        1. 6.1.1 命名空间
        2. 6.1.2 类对齐
        3. 6.1.3 属性对齐
    2. 6.2 SSNX 对齐模块
        1. 6.2.1 命名空间
        2. 6.2.2 类对齐
        3. 6.2.3 属性对齐
    3. 6.3 O&M 对齐模块
        1. 6.3.1 标识 UML 元素
        2. 6.3.2 命名空间
        3. 6.3.3 工具类
        4. 6.3.4 类对齐
        5. 6.3.5 属性对齐
    4. 6.4 OBOE 对齐模块
        1. 6.4.1 命名空间
        2. 6.4.2 类对齐
        3. 6.4.3 属性对齐
    5. 6.5 PROV 对齐模块
        1. 6.5.1 命名空间
        2. 6.5.2 类对齐
        3. 6.5.3 属性对齐
7. 7. 常见建模问题
    1. 7.1 位置
    2. 7.2 预报
    3. 7.3 量值与计量单位
    4. 7.4 ssn:Property 的泛型实例或具体实例
    5. 7.5 ssn:System 的泛型实例或具体实例
8. A. 广泛评审
9. B. 完整示例
    1. B.1 iPhone 气压计
    2. B.2 Coal Oil Point 保护区
    3. B.3 134 号公寓
    4. B.4 树高测量
    5. B.5 地震仪
    6. B.6 太阳黑子数
    7. B.7 风杯式风速传感器
    8. B.8 冰芯
    9. B.9 DHT22 描述
    10. B.10 DHT22 部署
    11. B.11 IP68 智能传感器
    12. B.12 来自 O&M 的示例
10. C. 致谢
11. D. 变更历史
12. E. 参考文献
    1. E.1 规范性参考文献
    2. E.2 说明性参考文献

## 1. 引言

本节为非规范性内容。

传感器是当今 Web 上可用数据的主要来源。虽然传感器数据可以仅作为数值发布，但搜索、复用、集成与解释这些数据所需的不仅仅是观测结果。对正确解释这些数值同样重要的，是关于被研究的关注要素（如一条河流）、被观测的属性（如流速）、所采用的采样策略（如测量流速的具体位置与时间）等各种其他信息。OGC 的传感器网络使能（Sensor Web Enablement）标准 [OandM]、[SensorML] 提供了一种标注传感器及其观测的手段。然而，这些标准并未与 W3C 语义网（Semantic Web）技术（尤其是关联数据 Linked Data）集成和对齐，而后者是创建与维护全球性密集互联数据图的关键驱动力量。随着 Web of Things 以及更广义的智慧城市与智能家居的兴起，执行器及其产生的数据也成为 Web 上的一等公民。鉴于执行器与传感器、观测、规程及关注要素之间的密切关系，有必要提供一个同时涵盖执行器与执行（actuation）的公共本体。最后，随着数据与数据提供者日益多样化，传感器的定义等也需要拓宽，例如纳入社会感知（social sensing）。以下规范引入了新的语义传感器网络（SSN）本体与传感器、观测、样本及执行器（SOSA）本体，旨在为表示感知、采样与执行中所涉及的实体、关系和活动提供灵活而连贯的视角。SOSA 为 SSN 提供轻量核心，旨在拓宽能够利用语义网本体的目标受众与应用领域。与此同时，SOSA 还充当最低互操作性回退层面（minimal interoperability fall-back level），即它定义了那些公共的类与属性，使得数据能够在 SSN、其各模块以及 SOSA 的所有用途之间安全交换。

## 2. 模块化

本节为非规范性内容。

使用 W3C 语义传感器网络孵化器小组（W3C Semantic Sensor Network Incubator Group）[SSNO] 所定义的原语义传感器网络本体的从业者已指出，其复杂性是一个主要问题，这部分源于其底层叠加的 Dolce-UltraLite（DUL）上层本体。作为回应，新的语义传感器网络（SSN）本体提供了若干本体子集，它们主要通过各自的本体承诺（ontological commitment）相区别。本节解释对 SSN 进行模块化（即提供若干在论域上相似、但具有不同本体承诺、适用于多种用例与目标受众的不同本体）的理由与方法。例如，SOSA 旨在为超出典型本体工程师范围的更广泛受众所管理的数据仓库提供 Schema.org 风格的语义增强能力，同时仍确保与基于 SSN 的数据仓库之间的互操作性。

本体模块化是本体工程中用于将本体切分为更小部分的常用方法。一般而言，本体模块化旨在为本体用户提供所需的知识，并尽可能将范围缩减至给定用例中严格必要的部分。本体模块化可区分为两大类别。

第一类别包括那些关注通过集成与映射（mapping）本体来组合既有本体的方法，最常见的是通过 `owl:import` 语句。OWL 导入具有从依赖本体指向被依赖本体的方向。尽管导入是传递性的，但知识只沿单一方向传播。导入方本体通过纳入与这些术语意义相关的全部公理，来承接所用被导入术语的全部含义；然而，被导入本体并不捕获导入方本体的任何语义。

第二类别由映射方法组成，其目标是对本体进行划分并将其部分抽取为模块。这些映射方法不一定是方向性的，但大多数本体抽取方法依赖于被导入模块的方向性。第二类别下本体模块的主要特征是自包含（self-contained），即模块通过纳入与所用术语意义相关的全部公理来捕获被导入术语的含义。这意味着，诸如分类（subsumption）判定或查询应答等某些推理任务应当可以在单个模块内完成，并在无需访问本体其他模块的情况下得到相同的答案。

我们的模块化采用第一种方法，将本体组合为使用 `owl:import` 语句的若干模块，并依据切分的方向性区分两种方式：垂直切分（vertical segmentation）与水平切分（horizontal segmentation）。

## 垂直切分

垂直模块相互叠加构建，即它们按方向性地 `owl:import` 较低层的模块。较低层模块独立于其较高层模块，且自身在逻辑上是一致的。

例如，Dolce-UltraLite 对齐模块导入 SSN 本体，而 SSN 本体本身又导入 SOSA 本体。但反过来，SOSA 与 SSN 均不导入 Dolce-UltraLite 对齐模块。事实上，SOSA 作为核心不导入任何其他本体，这使其真正独立于那些为 SOSA 的轻量语义增添更多表达力和进一步本体承诺的垂直模块。

注意，此处的"较高层"不应与上层本体（upper level ontology）混淆。上层本体是可以在许多领域中按方向导入的通用知识本体，而我们此处对较高层本体的定义指的是扩展一个或多个本体模块、以捕获更大范围知识领域和/或组合多个知识领域的本体。

## 水平切分

水平分层的模块之间可能相互依赖，即它们可能依赖对另一水平模块的方向性导入。本规范只给出一个依赖于 SSN 本体的水平模块，即样本关系模块（Sample Relations Module）。其他为 SSN 增添领域特定术语但需要导入 SSN 的本体，均可视为水平模块。

## 3. SSN 与 SOSA 的起源

本节为非规范性内容。

这里我们简要回顾 SSN 与 SOSA 的起源，即 W3C 语义传感器网络孵化器小组 [SSNO] 发布的最初版 SSN，以及 OGC 在传感器网络使能方面的工作。我们还将着重说明自 SSN 本体首次发布以来所作的最重要变更。

自 2002 年起，OGC 的传感器网络使能（SWE）倡议发展了一个交付传感器数据的通用框架，处理遥感、移动平台以及原位监测与感知等情形。传感器观测服务（Sensor Observation Service）遵循 OGC 为其 Web 服务确立的模式，为传感器与观测数据定义了标准的查询接口。返回的 XML 数据符合传感器建模语言（Sensor Model Language）[SensorML] 与 OMXML [OMXML]，后者实现了观测与测量（Observations and Measurements，O&M）[OandM]。

SensorML 与 O&M 是互补的两种视角。SensorML 是"以提供者为中心"的，将传感器细节与原始观测数据一同编码。SensorML 自包含且高度灵活，这让数据生产者的工作轻松，却对数据消费者要求苛刻。SensorML 对数值数组的序列化提供了广泛支持，并特别针对包含多条必须同时处理的并行流的数据做了优化。例如，机载相机所采集的数据必须依据平台的瞬时位置与相机的朝向进行地理配准。相比之下，O&M 的设计更"以用户为中心"，将观测目标与被观测属性作为一等对象。O&M 工作在比 SensorML 更高的语义层次上，但只为传感器、关注要素与可观测属性提供抽象类，期望细节由具体应用与领域提供。O&M 还提供了采样模型，因为几乎所有科学观测都是针对最终关注要素的某个子集或其代理（proxy）进行的。

最初的 W3C 语义传感器网络孵化器小组本体（SSN）围绕一个称为刺激—传感器—观测（Stimulus Sensor Observation，SSO）模式 [SSO-Pattern] 的本体设计模式构建。SSO 是为语义传感器网（Semantic Sensor Web）上的重量级本体开发的极小公共基础，同时也明确回应了关联数据社区对轻量语义的需求。SSN 还与 Dolce-Ultralite（DUL）上层本体对齐。

本文档所述的新 SSN 基于该模式的一个修订扩展版本，即传感器、观测、样本与执行器（SOSA）本体。与原有的 SSO 相似，SOSA 充当 SSN 的核心构件，但更加强调轻量使用与独立使用的能力。其公理化也发生了变化，以提供更接近 Schema.org 的使用体验。显著的差异包括使用了 Schema.org 的 `domainIncludes` 与 `rangeIncludes` 注释属性——与 OWL 2 中对应物的推理语义相比，它们提供的是非正式语义。与新版 SSN 的各项改动相一致，SOSA 也放弃了与 DUL 的直接对齐，不过可以通过 6.1 节给出的 SSN 与 DUL 的对齐实现可选对齐。在支持虚拟传感器与人类传感器方面，SOSA 也比 SSO 更为明确。最后，也最为显著的是，SOSA 通过纳入执行器与采样相关的类和属性，将 SSO 原本局限于传感器及其观测的范围予以扩展。SOSA 还区分了 `phenomenonTime` 与 `resultTime`。

基于在 SSN 以及更广义的传感器与观测本体方面的大量实现与应用经验，本文给出的新版 SSN 与 SOSA 本体旨在应对作用范围与受众的变化、初始工作的不足以及新的技术进展。下面的列表着重列出最重要（但绝非全部）的更新。

- **应对作用范围与受众的变化**
    - 最初的 SSN 在开发时以本体工程师为主要受众。由于 SSN 的广泛采用、公民科学日益增长的作用、关联数据社区对轻量词汇表的强烈关注，以及 Schema.org 等词汇表的出现，本体得到了精简。SOSA 作为核心被加入，同时它也可作为独立本体使用，面向 Web 开发者、公民科学、轻量关联数据发布、资源受限的物联网设备、数据密集型应用（可选用轻量推理）等场景。新 SSN 在 SOSA 之上引入了额外的类和关系，用于建模传感器与执行器的能力、系统的可组合性等，以适应更复杂的需求或需要更多溯源（provenance）数据的场景，例如为改善可重复性。
    - 几乎所有科学观测都大量使用采样策略，因此采样（Sampling）、采样器（Sampler）与样本（Sample）类及其相应属性被加入 SOSA 与 SSN。
    - 鉴于 Web of Things 以及更广义的智能仪表与环境日益重要，执行器（Actuator）与执行（Actuation）类被加入 SOSA 与 SSN。
- **弥补初始 SSN 的不足**
    - 新 SSN 精简了旧的 Device（设备）、Platform（平台）与 System（系统）类之间的关系（及必要性）。
    - 一些用户认为旧 SSN 过于重量级（就其公理化而言）且过于依赖 OWL 推理。为求得平衡，新的轻量 SOSA 本体的 DL 表达力为 ALI(D)，可被现代三元组存储（triple store）高效支持，而新 SSN 为 ALRIN(D)；相形之下，旧 SSN 为 SRIQ。
    - SSN 此前导入了 DUL，许多 SSN 术语继承自 DUL 术语。应广大用户的请求，这一设计已被重新调整，使得 SSN（与 SOSA）可以在需要时完全独立于 DUL 使用。与 DUL 的部分对齐被重新考虑。SSN 中使用 DUL 术语的那些部分已被分离到 SSN 与 DUL 本体的对齐（alignment，https://www.w3.org/ns/ssn/dul）中。该对齐以及 DUL 在 SSN 中的作用已被声明为非规范性。
    - 许多类和属性的定义略有修改，以改进解释或更正小错误。示例已与主定义分离。
    - 初始 SSN 曾因对虚拟传感器（包括软件与仿真）及相关类和属性的处理部分不一致而受到批评。新 SSN 与 SOSA 通过允许所有主要类为虚拟的，并更好地支持人类及其他动物作为代理（agent），解决了这一问题。
    - 规程（Procedure，旧称计划 Plan）的概念已得到澄清，用于描述规定如何进行观测、创建样本或通过执行器改变世界状态的工作流、协议、计划、算法或计算方法。
    - 初始 SSN 中的观测（Observation）类被概念化为 DUL 情境（Situation）类的子类。为改进与 O&M 的对齐及用户预期，并遵循观测、采样与执行一致的建模策略，SOSA 与新 SSN 中定义的观测类现在被概念化为活动（activity）。
- **应对技术进展**
    - 初始 SSN 使用了局部/受守卫的（local/guarded）定义域与值域限制。轻量的 SOSA 本体采用了更为克制的公理化，以促进不必然熟悉 OWL 的受众的广泛复用与改编。SOSA 使用了 Schema.org 定义的 `domainIncludes` 与 `rangeIncludes` 注释属性，而这些在先前并不可用。
    - 鉴于在单个传感器、执行器或平台层面直接使用语义网技术的兴趣日增，SOSA 的公理化没有使用 SSN 引入的许多较复杂的语言要素。

## 4. 公理化

本节介绍 SOSA 与 SSN 的规范。

### 4.1 命名空间

SSN 术语的命名空间为 http://www.w3.org/ns/ssn/。  
SOSA 术语的命名空间为 http://www.w3.org/ns/sosa/。

SSN 命名空间的建议前缀为 ssn。  
SOSA 命名空间的建议前缀为 sosa。

SSN 本体的获取地址为 http://www.w3.org/ns/ssn/。  
SOSA 本体的获取地址为 http://www.w3.org/ns/sosa/。

### 4.2 类与属性总览

本节为非规范性内容。

类：sosa:ActuatableProperty、sosa:Actuation、sosa:Actuator、ssn:Deployment、sosa:FeatureOfInterest、ssn:Input、sosa:ObservableProperty、sosa:Observation、ssn:Output、sosa:Platform、ssn:Property、sosa:Procedure、sosa:Result、sosa:Sample、sosa:Sampler、sosa:Sampling、sosa:Sensor、ssn:Stimulus、ssn:System

（译注：原文此处为交互按钮［显示全部 SOSA 与 SSN 术语］［仅显示 SOSA 核心术语］，交互功能见原文档。）

对象属性：sosa:actsOnProperty、sosa:madeByActuator、ssn:deployedOnPlatform、ssn:deployedSystem、ssn:detects、ssn:forProperty、ssn:hasDeployment、sosa:hasFeatureOfInterest、ssn:hasInput、ssn:hasOutput、ssn:hasProperty、sosa:hasResult、sosa:hasSample、ssn:hasSubSystem、sosa:hosts、ssn:implementedBy、ssn:implements、ssn:inDeployment、sosa:isActedOnBy、sosa:isFeatureOfInterestOf、sosa:isHostedBy、sosa:isObservedBy、ssn:isPropertyOf、ssn:isProxyFor、sosa:isResultOf、sosa:isSampleOf、sosa:madeActuation、sosa:madeBySampler、sosa:madeBySensor、sosa:madeObservation、sosa:madeSampling、sosa:observedProperty、sosa:observes、sosa:phenomenonTime、sosa:usedProcedure、ssn:wasOriginatedBy

（译注：原文此处为交互按钮［显示全部 SOSA 与 SSN 术语］［仅显示 SOSA 核心术语］，交互功能见原文档。）

数据属性：sosa:hasSimpleResult、sosa:resultTime

为覆盖关键的传感器、执行与采样概念，已定义若干概念模块。SOSA/SSN 的各概念模块见下图。

[图：SOSA/SSN 概念模块总览，图见原文档]

本体模块内部主要类与属性的总览可从观测、执行与采样三个视角在下述各图中看到。在这些图中，以及在本文档其余部分，与 SOSA 相关的组件和限制以绿色显示，仅属于 SSN 的组件以蓝色显示。

[图：观测视角的类与属性总览，图见原文档]

[图：执行视角的类与属性总览，图见原文档]

[图：采样视角的类与属性总览，图见原文档]
### 4.3 观测

#### 4.3.1 概述与示例

本节为非规范性内容。

下图给出了专门与观测（Observation）建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：观测相关核心类与属性总览，图见原文档]

以下示例说明与观测相关的术语如何使用：

- iPhone 气压计（iPhone Barometer）
- Coal Oil Point 保护区（Coal Oil Point Reserve）
- 134 号公寓（Apartment 134）
- 树高测量（Tree height measurement）
- 太阳黑子数（Number of sunspots）
- 地震仪（Seismographs）
- 风杯式风速传感器（Wind sensor spinning cups）
- IP68 智能传感器（IP68 Smart Sensor）

#### 4.3.2 规范

本节介绍以下类与属性：

sosa:ObservableProperty、sosa:Observation、sosa:observedProperty、sosa:phenomenonTime、sosa:Sensor、sosa:observes、sosa:isObservedBy、sosa:madeObservation、sosa:madeBySensor、ssn:Stimulus、ssn:isProxyFor、ssn:wasOriginatedBy、ssn:detects

##### 4.3.2.1 sosa:ObservableProperty

**IRI：** http://www.w3.org/ns/sosa/ObservableProperty

**一个 OWL 类**

**可观测属性（Observable Property）**——关注要素（FeatureOfInterest）的可观测质（属性、特征）。

| **示例** | 树的高度、水体的深度或某个表面的温度是可观测属性的例子，而一辆经典老爷车的价值则不是（直接）可观测的，而是被断言的。 |
| --- | --- |
| **子类** | ssn:Property |
| **限制** | sosa:isObservedBy ONLY sosa:Sensor；inverse Of sosa:observedProperty ONLY sosa:Observation；inverse Of ssn:isProxyFor ONLY ssn:Stimulus |
| **定义于** | http://www.w3.org/ns/sosa/ |

##### 4.3.2.2 sosa:Observation

**IRI：** http://www.w3.org/ns/sosa/Observation

**一个 OWL 类**

**观测（Observation）**——为估计或计算关注要素某属性的值而执行（观测）规程（Procedure）的行为。链接到传感器（Sensor），以描述是什么以及如何做出该观测；链接到可观测属性（ObservableProperty），以描述结果是对什么的估计；并链接到关注要素（FeatureOfInterest），以详述该属性所关联的对象。

| **示例** | 使用麦卡利烈度表估计地震烈度的活动是一次观测，测量矩震级（即该次地震释放的能量）同样是一次观测。 |
| --- | --- |
| **限制** | sosa:madeBySensor EXACTLY 1；sosa:madeBySensor ONLY sosa:Sensor；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:observedProperty EXACTLY 1；sosa:observedProperty ONLY sosa:ObservableProperty；ssn:wasOriginatedBy EXACTLY 1；ssn:wasOriginatedBy ONLY ssn:Stimulus；sosa:phenomenonTime EXACTLY 1；sosa:hasResult MIN 1；sosa:hasResult ONLY sosa:Result；sosa:resultTime EXACTLY 1 |

##### 4.3.2.3 sosa:observedProperty

**IRI：** http://www.w3.org/ns/sosa/observedProperty

**一个 OWL 对象属性**

**被观测属性（observed property）**——将观测链接到被观测的属性的关系。该 ObservableProperty 应当是该观测（通过 hasFeatureOfInterest 链接的）关注要素的属性。

| **定义域包括** | sosa:Observation |
| --- | --- |
| **值域包括** | sosa:ObservableProperty |

##### 4.3.2.4 sosa:phenomenonTime

**IRI：** http://www.w3.org/ns/sosa/phenomenonTime

**一个 OWL 对象属性**

**现象时间（phenomenon time）**——观测、执行或采样的结果适用于关注要素的时间。不一定与结果时间（resultTime）相同。可以是时间区间或时刻，或某种其他复合时间实体 [owl-time]。

| **定义域包括** | sosa:Actuation、sosa:Observation、sosa:Sampling |
| --- | --- |
| **值域包括** | time:TemporalEntity |

##### 4.3.2.5 sosa:Sensor

**IRI：** http://www.w3.org/ns/sosa/Sensor

**一个 OWL 类**

**传感器（Sensor）**——参与或实现某规程的设备、代理（agent，包括人类）或软件（仿真）。传感器对刺激（Stimulus）——例如环境的变化，或由先前观测的结果构成的输入（Input）数据——作出响应，并生成结果（Result）。传感器可以由平台（Platform）承载。

| **示例** | 加速度计、陀螺仪、气压计、磁力计等是现代智能手机（其充当平台）上典型装载的传感器。传感器的其他例子还有人眼。 |
| --- | --- |
| **子类** | ssn:System |
| **限制** | ssn:implements MIN 1；sosa:observes ONLY sosa:ObservableProperty；ssn:detects ONLY ssn:Stimulus；sosa:madeObservation ONLY sosa:Observation |

##### 4.3.2.6 sosa:observes

**IRI：** http://www.w3.org/ns/sosa/observes

**一个 OWL 对象属性**

**观测（observes）**——传感器与其有能力感知的可观测属性之间的关系。

| **定义域包括** | sosa:Sensor |
| --- | --- |
| **值域包括** | sosa:ObservableProperty |
| **逆属性** | sosa:isObservedBy |
| **子属性** | ssn:forProperty |

##### 4.3.2.7 sosa:isObservedBy

**IRI：** http://www.w3.org/ns/sosa/isObservedBy

**一个 OWL 对象属性**

**被……观测（is observed by）**——可观测属性与能够观测它的传感器之间的关系。

| **定义域包括** | sosa:ObservableProperty |
| --- | --- |
| **值域包括** | sosa:Sensor |
| **逆属性** | sosa:observes |

##### 4.3.2.8 sosa:madeObservation

**IRI：** http://www.w3.org/ns/sosa/madeObservation

**一个 OWL 对象属性**

**做出观测（made observation）**——传感器与该传感器所做观测之间的关系。

| **定义域包括** | sosa:Sensor |
| --- | --- |
| **值域包括** | sosa:Observation |
| **逆属性** | sosa:madeBySensor |

##### 4.3.2.9 sosa:madeBySensor

**IRI：** http://www.w3.org/ns/sosa/madeBySensor

**一个 OWL 对象属性**

**由传感器做出（made by Sensor）**——观测与做出该观测的传感器之间的关系。

| **定义域包括** | sosa:Observation |
| --- | --- |
| **值域包括** | sosa:Sensor |
| **逆属性** | sosa:madeObservation |

##### 4.3.2.10 ssn:Stimulus

**IRI：** http://www.w3.org/ns/ssn/Stimulus

**一个 OWL 类**

**刺激（Stimulus）**——现实世界中"触发"传感器的事件。与刺激相关联的属性可能与最终被观测的可观测属性不同。触发传感器的是事件，而非对象。

| **限制** | ssn:isProxyFor ONLY sosa:ObservableProperty；inverse Of ssn:wasOriginatedBy ONLY sosa:Observation；inverse Of ssn:detects ONLY sosa:Sensor |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.3.2.11 ssn:isProxyFor

**IRI：** http://www.w3.org/ns/ssn/isProxyFor

**一个 OWL 对象属性**

**充当……的代理（isProxyFor）**——从刺激到该刺激所代理的属性的关系。

| **示例** | 例如，水银的膨胀是充当某个温度属性代理的刺激；风速传感器上风杯转速的增加或减少充当风速的代理。 |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.3.2.12 ssn:wasOriginatedBy

**IRI：** http://www.w3.org/ns/ssn/wasOriginatedBy

**一个 OWL 对象属性**

**源自（was originated by）**——观测与引发该观测的刺激之间的关系。

| **定义于** | http://www.w3.org/ns/ssn/ |
| --- | --- |

##### 4.3.2.13 ssn:detects

**IRI：** http://www.w3.org/ns/ssn/detects

**一个 OWL 对象属性**

**检测（detects）**——从传感器到该传感器所检测的刺激的关系。该刺激本身充当某个可观测属性的代理（isProxyFor）。

| **定义于** | http://www.w3.org/ns/ssn/ |
| --- | --- |
### 4.4 执行

#### 4.4.1 概述与示例

本节为非规范性内容。

下图给出了专门与执行（Actuation）建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：执行相关核心类与属性总览，图见原文档]

以下示例说明与执行相关的术语如何使用：

- 134 号公寓（apartment 134）

#### 4.4.2 规范

本节介绍以下类与属性：

sosa:ActuatableProperty、sosa:Actuation、sosa:actsOnProperty、sosa:isActedOnBy、sosa:Actuator、sosa:madeActuation、sosa:madeByActuator

##### 4.4.2.1 sosa:ActuatableProperty

**IRI：** http://www.w3.org/ns/sosa/ActuatableProperty

**一个 OWL 类**

**可执行属性（Actuatable Property）**——关注要素的可执行质（属性、特征）。

| **示例** | 窗户执行器通过改变窗框与窗扇之间的状态来起作用。窗户能够被打开和关闭就是它的 ActuatableProperty。 |
| --- | --- |
| **子类** | ssn:Property |
| **限制** | sosa:isActedOnBy ONLY sosa:Actuation |
| **定义于** | http://www.w3.org/ns/sosa/ |

##### 4.4.2.2 sosa:Actuation

**IRI：** http://www.w3.org/ns/sosa/Actuation

**一个 OWL 类**

**执行（Actuation）**——执行活动使用执行器（Actuator）实施（执行）规程以改变世界的状态。

| **示例** | 当房间温度降至 20 摄氏度以下时自动关闭窗户的活动。该活动即执行，关闭窗户的设备即执行器。规程则是定义触发执行之条件的规则、计划或规范，此处即温度的下降。 |
| --- | --- |
| **限制** | sosa:madeByActuator EXACTLY 1；sosa:madeByActuator ONLY sosa:Actuator；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:actsOnProperty MIN 1；sosa:actsOnProperty ONLY sosa:ActuatableProperty；sosa:hasResult MIN 1；sosa:hasResult ONLY sosa:Result；sosa:resultTime EXACTLY 1 |

##### 4.4.2.3 sosa:actsOnProperty

**IRI：** http://www.w3.org/ns/sosa/actsOnProperty

**一个 OWL 对象属性**

**作用于属性（acts on property）**——执行与它所作用的关注要素属性之间的关系。

| **示例** | 在房间温度降至 20 摄氏度以下时自动关闭窗户的执行活动中，执行器所作用的属性是窗户由开到闭变化时的状态。 |
| --- | --- |
| **定义域包括** | sosa:Actuation |
| **值域包括** | sosa:ActuatableProperty |
| **逆属性** | sosa:isActedOnBy |

##### 4.4.2.4 sosa:isActedOnBy

**IRI：** http://www.w3.org/ns/sosa/isActedOnBy

**一个 OWL 对象属性**

**被……作用（is acted on by）**——关注要素的可执行属性与改变其状态的执行之间的关系。

| **示例** | 在房间温度降至 20 摄氏度以下时自动关闭窗户的执行活动中，执行器所作用的属性是窗户由开到闭变化时的状态。 |
| --- | --- |
| **定义域包括** | sosa:ActuatableProperty |
| **值域包括** | sosa:Actuation |
| **逆属性** | sosa:actsOnProperty |

##### 4.4.2.5 sosa:Actuator

**IRI：** http://www.w3.org/ns/sosa/Actuator

**一个 OWL 类**

**执行器（Actuator）**——被改变世界状态的（执行）规程所使用或实现该规程的设备。

| **示例** | 用于窗户自动控制（即打开或关闭窗户）的窗户执行器。 |
| --- | --- |
| **子类** | ssn:System |
| **限制** | ssn:implements MIN 1；ssn:forProperty ONLY sosa:ActuatableProperty；sosa:madeActuation ONLY sosa:Actuation |

##### 4.4.2.6 sosa:madeActuation

**IRI：** http://www.w3.org/ns/sosa/madeActuation

**一个 OWL 对象属性**

**做出执行（made actuation）**——执行器与该执行器所做执行之间的关系。

| **定义域包括** | sosa:Actuator |
| --- | --- |
| **值域包括** | sosa:Actuation |
| **逆属性** | sosa:madeByActuator |

##### 4.4.2.7 sosa:madeByActuator

**IRI：** http://www.w3.org/ns/sosa/madeByActuator

**一个 OWL 对象属性**

**由执行器做出（made by actuator）**——将执行链接到做出该执行的执行器的关系。

| **定义域包括** | sosa:Actuation |
| --- | --- |
| **值域包括** | sosa:Actuator |
| **逆属性** | sosa:madeActuation |

### 4.5 采样

#### 4.5.1 概述与示例

本节为非规范性内容。

下图给出了专门与采样（Sampling）建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：采样相关核心类与属性总览，图见原文档]

以下示例说明与采样相关的术语如何使用：

- iPhone 气压计（iPhone Barometer）
- Coal Oil Point 保护区（Coal Oil Point Reserve）
- 地震仪（Seismographs）
- 冰芯（Ice Core）
- DHT22 部署（DHT22 Deployment）
- IP68 智能传感器（IP68 Smart Sensor）

#### 4.5.2 规范

本节介绍以下类与属性：

sosa:Sample、sosa:hasSample、sosa:isSampleOf、sosa:Sampling、sosa:Sampler、sosa:madeSampling、sosa:madeBySampler

##### 4.5.2.1 sosa:Sample

**IRI：** http://www.w3.org/ns/sosa/Sample

**一个 OWL 类**

**样本（Sample）**——旨在代表某一关注要素、且可在其上进行观测的要素。

| **注释** | 样本通常是观测关注要素的子集或抽取物。在无法直接对最终关注要素进行观测的情况下使用样本——或因整个要素无法被观测，或因使用代理更为便利。因此，样本是观测策略的人工产物，通常在观测过程之外没有显著的功能。样本自身的特征一般而言鲜有人关心，采样活动的管理者或样本保管者除外。；样本旨在代表某个关注要素，因此期望至少有一个 isSampleOf 属性。但在某些情况下，当使用采样要素进行观测时，被采样要素的身份、甚至其确切类型都可能未知。；物理样本有时被称为"标本（specimen）"。 |
| --- | --- |
| **示例** | "站位（station）"本质上是一个可识别的地点，传感器系统或规程可在其上部署并进行观测。在观测模型的语境下，它意指"站位附近的世界"，因此被观测的属性与站位处的物理介质相关，而与任何物理人工物（如系泊装置、浮标、基准标志、标石、井等）无关。；统计样本通常被设计为能表征整个总体，从而可以针对样本进行观测，进而对总体性质给出良好的估计。 |
| **子类** | sosa:FeatureOfInterest、sosa:Result |
| **限制** | sosa:isResultOf ONLY sosa:Sampling；sosa:isResultOf MIN 1 sosa:Sampling；sosa:isSampleOf ONLY sosa:FeatureOfInterest；sosa:isSampleOf MIN 1 |
| **定义于** | http://www.w3.org/ns/sosa/ |

##### 4.5.2.2 sosa:hasSample

**IRI：** http://www.w3.org/ns/sosa/hasSample

**一个 OWL 对象属性**

**拥有样本（has sample）**——关注要素与用于代表它的样本之间的关系。

| **定义域包括** | sosa:FeatureOfInterest |
| --- | --- |
| **值域包括** | sosa:Sample |
| **逆属性** | sosa:isSampleOf |
| **是逆函数属性（Inverse-Functional）** |  |

##### 4.5.2.3 sosa:isSampleOf

**IRI：** http://www.w3.org/ns/sosa/isSampleOf

**一个 OWL 对象属性**

**是……的样本（is sample of）**——从样本到它旨在代表的关注要素的关系。

| **定义域包括** | sosa:Sample |
| --- | --- |
| **值域包括** | sosa:FeatureOfInterest |
| **逆属性** | sosa:hasSample |
| **是函数属性（Functional）** |  |

##### 4.5.2.4 sosa:Sampling

**IRI：** http://www.w3.org/ns/sosa/Sampling

**一个 OWL 类**

**采样（Sampling）**——采样活动实施（采样）规程以创建或转换一个或多个样本。

| **示例** | 在球磨机中粉碎岩石样品。；沿土壤序列挖一探坑。；将野外场地划分为象限。；从病人身上抽血。；钻一口观测井。；为环境监测建立一个站位。；记录（registering）一幅景观图像。；筛分粉末以分离出细于 100 目的子集。；从总体中选取一个子集。；劈分一段钻孔岩芯以产生两个新样本。；从岩石露头取金刚石钻探岩芯。 |
| --- | --- |
| **限制** | sosa:madeBySampler EXACTLY 1；sosa:madeBySampler ONLY sosa:Sampler；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:hasResult MIN 1 sosa:Sample；sosa:hasResult ONLY sosa:Sample；sosa:resultTime EXACTLY 1 |

##### 4.5.2.5 sosa:Sampler

**IRI：** http://www.w3.org/ns/sosa/Sampler

**一个 OWL 类**

**采样器（Sampler）**——被（采样）规程所使用或实现该规程、用以创建或转换一个或多个样本的设备。

| **示例** | 球磨机、金刚石钻、锤子、皮下注射器与针头、图像传感器或土壤螺旋钻都可以充当采样设备（即采样器）。但有时采样器与传感器之间的区别并不明显，因为它们被封装为一个整体。采样器不必是物理设备。 |
| --- | --- |
| **子类** | ssn:System |
| **限制** | ssn:implements MIN 1；sosa:madeSampling ONLY sosa:Sampling |

##### 4.5.2.6 sosa:madeSampling

**IRI：** http://www.w3.org/ns/sosa/madeSampling

**一个 OWL 对象属性**

**做出采样（made sampling）**——采样器（采样设备或实体）与其所执行的采样活动之间的关系。

| **定义域包括** | sosa:Sampler |
| --- | --- |
| **值域包括** | sosa:Sampling |
| **逆属性** | sosa:madeBySampler |

##### 4.5.2.7 sosa:madeBySampler

**IRI：** http://www.w3.org/ns/sosa/madeBySampler

**一个 OWL 对象属性**

**由采样器做出（made by sampler）**——将采样活动链接到做出该活动的采样器（采样设备或实体）的关系。

| **定义域包括** | sosa:Sampling |
| --- | --- |
| **值域包括** | sosa:Sampler |
| **逆属性** | sosa:madeSampling |

### 4.6 关注要素与属性

#### 4.6.1 概述与示例

本节为非规范性内容。

下图给出了专门与关注要素及属性建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：关注要素与属性相关核心类总览，图见原文档]

以下示例说明与关注要素及属性相关的术语如何使用：

- iPhone 气压计（iPhone Barometer）
- Coal Oil Point 保护区（Coal Oil Point Reserve）
- 134 号公寓（apartment 134）
- 树高测量（Tree height measurement）
- 地震仪（Seismographs）
- 太阳黑子数（Number of sunspots）
- 风杯式风速传感器（Wind sensor spinning cups）
- 冰芯（Ice Core）
- DHT22 部署（DHT22 Deployment）
- IP68 智能传感器（IP68 Smart Sensor）

#### 4.6.2 规范

本节介绍以下类与属性：

sosa:FeatureOfInterest、sosa:hasFeatureOfInterest、sosa:isFeatureOfInterestOf、ssn:Property、ssn:hasProperty、ssn:isPropertyOf、ssn:forProperty

##### 4.6.2.1 sosa:FeatureOfInterest

**IRI：** http://www.w3.org/ns/sosa/FeatureOfInterest

**一个 OWL 类**

**关注要素（Feature Of Interest）**——在观测过程中其属性被估计或计算以得出结果的那个事物；或其属性被执行器操纵的事物；或在采样活动中被采样或转换的事物。

| **示例** | 在测量一棵树的高度时，高度是被观测的可观测属性，20m 可以是该观测的结果，而这棵树就是关注要素。窗户是自动窗户控制执行器的关注要素。 |
| --- | --- |
| **限制** | ssn:hasProperty ONLY ssn:Property；ssn:hasProperty MIN 1；sosa:hasSample ONLY sosa:Sample |
| **定义于** | http://www.w3.org/ns/sosa/ |

##### 4.6.2.2 sosa:hasFeatureOfInterest

**IRI：** http://www.w3.org/ns/sosa/hasFeatureOfInterest

**一个 OWL 对象属性**

**具有关注要素（has feature of interest）**——观测与其质被观测的实体之间、执行与其属性被修改的实体之间、或采样活动与其被采样的实体之间的关系。

| **示例** | 例如，在对某人体重的观测中，关注要素是这个人，属性是其体重。 |
| --- | --- |
| **定义域包括** | sosa:Observation、sosa:Actuation、sosa:Sampling |
| **值域包括** | sosa:FeatureOfInterest、sosa:Sample |
| **逆属性** | sosa:isFeatureOfInterestOf |

##### 4.6.2.3 sosa:isFeatureOfInterestOf

**IRI：** http://www.w3.org/ns/sosa/isFeatureOfInterestOf

**一个 OWL 对象属性**

**是……的关注要素（is feature of interest of）**——关注要素与关于它的观测、作用于它的执行、或对它进行采样的采样活动之间的关系。

| **定义域包括** | sosa:FeatureOfInterest、sosa:Sample |
| --- | --- |
| **值域包括** | sosa:Observation、sosa:Actuation、sosa:Sampling |
| **逆属性** | sosa:hasFeatureOfInterest |

##### 4.6.2.4 ssn:Property

**IRI：** http://www.w3.org/ns/ssn/Property

**一个 OWL 类**

**属性（Property）**——实体的质。实体内在的、离开该实体便无法存在的一个方面。

| **限制** | ssn:isPropertyOf ONLY sosa:FeatureOfInterest |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.6.2.5 ssn:hasProperty

**IRI：** http://www.w3.org/ns/ssn/hasProperty

**一个 OWL 对象属性**

**具有属性（has property）**——实体与该实体属性之间的关系。

| **逆属性** | ssn:isPropertyOf |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.6.2.6 ssn:isPropertyOf

**IRI：** http://www.w3.org/ns/ssn/isPropertyOf

**一个 OWL 对象属性**

**是……的属性（is property of）**——属性与其所属实体之间的关系。

| **逆属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.6.2.7 ssn:forProperty

**IRI：** http://www.w3.org/ns/ssn/forProperty

**一个 OWL 对象属性**

**面向属性（for property）**——实体某方面与属性之间的关系。

| **示例** | 例如，从传感器到它能观测的属性；从执行器到它能作用的属性；从部署到其为观测或作用而安装时所针对的属性；从系统能力（SystemCapability）到该能力所描述的属性。 |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |
### 4.7 结果

#### 4.7.1 概述与示例

本节为非规范性内容。

下图给出了专门与结果（Result）建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：结果相关核心类与属性总览，图见原文档]

以下示例说明与结果相关的术语如何使用：

- iPhone 气压计（iPhone Barometer）
- Coal Oil Point 保护区（Coal Oil Point Reserve）
- 134 号公寓（apartment 134）
- 树高测量（Tree height measurement）
- 地震仪（Seismographs）
- 太阳黑子数（Number of sunspots）
- 风杯式风速传感器（Wind sensor spinning cups）
- 冰芯（Ice Core）
- IP68 智能传感器（IP68 Smart Sensor）

#### 4.7.2 规范

本节介绍以下类与属性：

sosa:Result、sosa:hasResult、sosa:isResultOf、sosa:hasSimpleResult、sosa:resultTime

##### 4.7.2.1 sosa:Result

**IRI：** http://www.w3.org/ns/sosa/Result

**一个 OWL 类**

**结果（Result）**——观测、执行或采样活动的结果。欲存储观测的简单结果值，可以使用 hasSimpleResult 属性。

| **示例** | 值 20 连同单位（如米）一起作为某棵树的高度。 |
| --- | --- |
| **限制** | sosa:isResultOf MIN 1 |

##### 4.7.2.2 sosa:hasResult

**IRI：** http://www.w3.org/ns/sosa/hasResult

**一个 OWL 对象属性**

**具有结果（has result）**——将观测与传感器、或将执行器与结果相链接的关系，结果包含一个表示与被观测属性相关联的值的值。

| **定义域包括** | sosa:Actuation、sosa:Observation、sosa:Sampling |
| --- | --- |
| **值域包括** | sosa:Result、sosa:Sample |
| **逆属性** | sosa:isResultOf |

##### 4.7.2.3 sosa:isResultOf

**IRI：** http://www.w3.org/ns/sosa/isResultOf

**一个 OWL 对象属性**

**是……的结果（is result of）**——将结果链接到创建或引发它的观测或执行的关系。

| **定义域包括** | sosa:Result、sosa:Sample |
| --- | --- |
| **值域包括** | sosa:Actuation、sosa:Observation、sosa:Sampling |
| **逆属性** | sosa:hasResult |

##### 4.7.2.4 sosa:hasSimpleResult

**IRI：** http://www.w3.org/ns/sosa/hasSimpleResult

**一个 OWL 数据属性**

**具有简单结果（has simple result）**——观测或执行的简单值。

| **示例** | 例如值 23 或 true。 |
| --- | --- |
| **定义域包括** | sosa:Observation、sosa:Actuation |

##### 4.7.2.5 sosa:resultTime

**IRI：** http://www.w3.org/ns/sosa/resultTime

**一个 OWL 数据属性**

**结果时间（result time）**——结果时间是观测、执行或采样活动完成的时刻。

| **定义域包括** | sosa:Actuation、sosa:Observation、sosa:Sampling |
| --- | --- |
| **值域** | xsd:dateTime |

### 4.8 规程

#### 4.8.1 概述与示例

本节为非规范性内容。

下图给出了专门与规程（Procedure）建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：规程相关核心类与属性总览，图见原文档]

以下示例说明与规程相关的术语如何使用：

- DHT22 描述（DHT22 Description）
- IP68 智能传感器（IP68 Smart Sensor）

#### 4.8.2 规范

本节介绍以下类与属性：

sosa:Procedure、sosa:usedProcedure、ssn:implements、ssn:implementedBy、ssn:hasInput、ssn:hasOutput、ssn:Input、ssn:Output

##### 4.8.2.1 sosa:Procedure

**IRI：** http://www.w3.org/ns/sosa/Procedure

**一个 OWL 类**

**规程（Procedure）**——规定如何进行观测、创建样本或（经由执行器）改变世界状态的工作流、协议、计划、算法或计算方法。规程是可复用的，并可参与多个观测、采样或执行。它说明了为得到可复现的结果所要执行的步骤。

| **示例** | 被测风速因传感器距地面的高度不同而异，例如由于摩擦的缘故。因此，测量风速的规程为风速计规定了离地标准高度，气象测量通常为 10 米，农业气象学中为 2 米。这一高度定义、传感器安放方式等都由规程定义。 |
| --- | --- |
| **注** | 许多观测可以经由同一规程创建，就像许多桌子按照同一份说明书组装一样（作为信息对象而言，而非其具体实现）。 |
| **限制** | ssn:hasInput ONLY ssn:Input；ssn:hasOutput ONLY ssn:Output；ssn:implementedBy ONLY ssn:System |

##### 4.8.2.2 sosa:usedProcedure

**IRI：** http://www.w3.org/ns/sosa/usedProcedure

**一个 OWL 对象属性**

**使用规程（used procedure）**——链接到在做观测、执行或采样时所使用的可复用规程的关系，典型地通过传感器、执行器或采样器来实现。

| **定义域包括** | sosa:Actuation、sosa:Observation、sosa:Sampling |
| --- | --- |
| **值域包括** | sosa:Procedure |
| **子属性链（Sub property of Chain）** | sosa:madeBySensor o ssn:implements；sosa:madeByActuator o ssn:implements；sosa:madeBySampler o ssn:implements |

##### 4.8.2.3 ssn:implements

**IRI：** http://www.w3.org/ns/ssn/implements

**一个 OWL 对象属性**

**实现（implements）**——以某种可执行方式实现规程的实体与该规程（算法、规程或方法）之间的关系。

| **逆属性** | ssn:implementedBy |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.8.2.4 ssn:implementedBy

**IRI：** http://www.w3.org/ns/ssn/implementedBy

**一个 OWL 对象属性**

**由……实现（implemented by）**——规程（算法、规程或方法）与以某种可执行方式实现该规程的实体之间的关系。

| **逆属性** | ssn:implements |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.8.2.5 ssn:hasInput

**IRI：** http://www.w3.org/ns/ssn/hasInput

**一个 OWL 对象属性**

**具有输入（has Input）**——规程与其输入之间的关系。

| **定义于** | http://www.w3.org/ns/ssn/ |
| --- | --- |

##### 4.8.2.6 ssn:Input

**IRI：** http://www.w3.org/ns/ssn/Input

**一个 OWL 类**

**输入（Input）**——提供给规程供其使用的任何信息。

| **限制** | inverse Of ssn:hasInput ONLY sosa:Procedure；inverse Of ssn:hasInput MIN 1 |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.8.2.7 ssn:hasOutput

**IRI：** http://www.w3.org/ns/ssn/hasOutput

**一个 OWL 对象属性**

**具有输出（has Output）**——规程与其输出之间的关系。

| **定义于** | http://www.w3.org/ns/ssn/ |
| --- | --- |

##### 4.8.2.8 ssn:Output

**IRI：** http://www.w3.org/ns/ssn/Output

**一个 OWL 类**

**输出（Output）**——从规程报告出来的任何信息。

| **限制** | inverse Of ssn:hasOutput ONLY sosa:Procedure；inverse Of ssn:hasOutput MIN 1 |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

### 4.9 系统及其部署

#### 4.9.1 概述与示例

本节为非规范性内容。

下图给出了专门与系统及其部署建模相关的核心类与属性的总览。SOSA 公理以绿色显示，仅属于 SSN 的公理以蓝色显示。

[图：系统及其部署相关核心类与属性总览，图见原文档]

以下示例说明与系统及其部署相关的术语如何使用：

- DHT22 描述（DHT22 Description）
- DHT22 部署（DHT22 Deployment）

#### 4.9.2 规范

本节介绍以下类与属性：

sosa:Platform、sosa:hosts、sosa:isHostedBy、ssn:System、ssn:hasSubSystem、ssn:Deployment、ssn:deployedSystem、ssn:hasDeployment、ssn:deployedOnPlatform、ssn:inDeployment

##### 4.9.2.1 sosa:Platform

**IRI：** http://www.w3.org/ns/sosa/Platform

**一个 OWL 类**

**平台（Platform）**——平台是承载（hosts）其他实体的实体，特别是传感器、执行器、采样器以及其他平台。

| **示例** | 立柱、浮标、车辆、船舶、飞行器、卫星、手机、人或动物都可以充当（技术的或生物的）传感器或执行器的平台。 |
| --- | --- |
| **限制** | sosa:hosts ONLY ssn:System；ssn:inDeployment ONLY ssn:Deployment |

##### 4.9.2.2 sosa:hosts

**IRI：** http://www.w3.org/ns/sosa/hosts

**一个 OWL 对象属性**

**承载（hosts）**——平台与被其承载或安装其上的传感器、执行器、采样器或平台之间的关系。

| **定义域包括** | sosa:Platform |
| --- | --- |
| **值域包括** | sosa:Actuator、sosa:Sensor、sosa:Sampler、sosa:Platform |
| **逆属性** | sosa:isHostedBy |
| **子属性链** | ssn:inDeployment o ssn:deployedSystem |

##### 4.9.2.3 sosa:isHostedBy

**IRI：** http://www.w3.org/ns/sosa/isHostedBy

**一个 OWL 对象属性**

**由……承载（is hosted by）**——传感器、执行器、采样器或平台与其安装于其上或受其承载的平台之间的关系。

| **定义域包括** | sosa:Actuator、sosa:Sensor、sosa:Sampler、sosa:Platform |
| --- | --- |
| **值域包括** | sosa:Platform |
| **逆属性** | sosa:hosts |

##### 4.9.2.4 ssn:System

**IRI：** http://www.w3.org/ns/ssn/System

**一个 OWL 类**

**系统（System）**——系统是对实现规程的基础设施部件的抽象单元。一个系统可以有组件，即其子系统，它们也是系统。

| **限制** | sosa:isHostedBy ONLY sosa:Platform；ssn:implements ONLY sosa:Procedure；ssn:hasSubSystem ONLY ssn:System；inverse Of ssn:hasSubSystem ONLY ssn:System；ssn:hasDeployment ONLY ssn:Deployment |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.9.2.5 ssn:hasSubSystem

**IRI：** http://www.w3.org/ns/ssn/hasSubSystem

**一个 OWL 对象属性**

**具有子系统（has subsystem）**——系统与其组成部分之间的关系。

| **定义于** | http://www.w3.org/ns/ssn/ |
| --- | --- |

##### 4.9.2.6 ssn:Deployment

**IRI：** http://www.w3.org/ns/ssn/Deployment

**一个 OWL 类**

**部署（Deployment）**——描述为特定目的而部署的一个或多个系统。部署可以在平台上进行。

| **示例** | 例如，安装在墙上的温度传感器，或为某次观测活动部署的整个传感器网络。 |
| --- | --- |
| **限制** | ssn:deployedSystem ONLY ssn:System；ssn:deployedOnPlatform ONLY sosa:Platform；ssn:forProperty ONLY ssn:Property |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.9.2.7 ssn:deployedSystem

**IRI：** http://www.w3.org/ns/ssn/deployedSystem

**一个 OWL 对象属性**

**被部署系统（deployed system）**——部署与被部署系统之间的关系。

| **逆属性** | ssn:hasDeployment |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.9.2.8 ssn:hasDeployment

**IRI：** http://www.w3.org/ns/ssn/hasDeployment

**一个 OWL 对象属性**

**具有部署（has deployment）**——系统与部署之间的关系，记录该系统部署于该部署之中。

| **逆属性** | ssn:deployedSystem |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.9.2.9 ssn:deployedOnPlatform

**IRI：** http://www.w3.org/ns/ssn/deployedOnPlatform

**一个 OWL 对象属性**

**部署于平台（deployed on platform）**——部署与系统们被部署于其上的平台之间的关系。

| **逆属性** | ssn:inDeployment |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 4.9.2.10 ssn:inDeployment

**IRI：** http://www.w3.org/ns/ssn/inDeployment

**一个 OWL 对象属性**

**处于部署中（in deployment）**——平台与部署之间的关系，意指该部署的 deployedSystems 被承载于该平台上。

| **示例** | 例如，浮标与多个传感器的部署之间的关系。 |
| --- | --- |
| **逆属性** | ssn:deployedOnPlatform |
| **定义于** | http://www.w3.org/ns/ssn/ |
## 5. 水平切分

本节为非规范性内容。

本节提供目前可用水平切分模块的详细信息。

### 5.1 系统能力模块

系统能力、工作范围与存活范围术语的命名空间为 http://www.w3.org/ns/ssn/systems/

系统能力、工作范围与存活范围术语的建议前缀为 ssn-system

本体图可在线获取（https://www.w3.org/ns/ssn/System）。

#### 5.1.1 概述与示例

本节为非规范性内容。

下图给出了专门与在给定条件下建模系统能力、工作范围与存活范围相关的核心类与属性的总览。

[图：系统能力、工作范围与存活范围相关核心类与属性总览，图见原文档]

以下示例说明与系统能力、工作范围与存活范围相关的术语如何使用：

- DHT22 描述（DHT22 Description）
- IP68 智能传感器（IP68 Smart Sensor）

#### 5.1.2 规范

本节介绍以下类与属性：

ssn-system:inCondition、ssn-system:Condition、ssn-system:hasSystemCapability、ssn-system:SystemCapability、ssn-system:hasSystemProperty、ssn-system:SystemProperty、ssn-system:MeasurementRange、ssn-system:ActuationRange、ssn-system:Accuracy、ssn-system:DetectionLimit、ssn-system:Drift、ssn-system:Frequency、ssn-system:Latency、ssn-system:Precision、ssn-system:Resolution、ssn-system:ResponseTime、ssn-system:Selectivity、ssn-system:Sensitivity、ssn-system:hasOperatingRange、ssn-system:OperatingRange、ssn-system:hasOperatingProperty、ssn-system:OperatingProperty、ssn-system:MaintenanceSchedule、ssn-system:OperatingPowerRange、ssn-system:hasSurvivalRange、ssn-system:SurvivalRange、ssn-system:hasSurvivalProperty、ssn-system:SurvivalProperty、ssn-system:SystemLifetime、ssn-system:BatteryLifetime、ssn-system:qualityOfObservation

##### 5.1.2.1 ssn:System

**IRI：** http://www.w3.org/ns/ssn/System

**一个 OWL 类**

**系统（System）**——系统是对实现规程的基础设施部件的抽象单元。一个系统可以有组件，即其子系统，它们也是系统。

| **附加限制** | ssn-system:hasSystemCapability ONLY ssn-system:SystemCapability；ssn-system:hasOperatingRange ONLY ssn-system:OperatingRange；ssn-system:hasSurvivalRange ONLY ssn-system:SurvivalRange |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/ |

##### 5.1.2.2 ssn-system:inCondition

**IRI：** http://www.w3.org/ns/ssn/systems/inCondition

**一个 OWL 对象属性**

**处于……条件下（in condition）**——描述系统能力（SystemCapability）、工作范围（OperatingRange）与存活范围（SurvivalRange）所处的环境条件（Condition）。

| **示例** | 例如用于说明一个传感器在特定条件下具有特定准确度。 |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.3 ssn-system:Condition

**IRI：** http://www.w3.org/ns/ssn/systems/Condition

**一个 OWL 类**

**条件（Condition）**——用于指定作为系统运行条件的那种质的取值范围。

| **示例** | 例如，10-60m/s 的风速可用作系统属性（SystemProperty）的 Condition，例如用于说明某传感器在该 Condition 下具有特定的准确度（Accuracy）。 |
| --- | --- |
| **子类** | ssn:Property |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.4 ssn-system:hasSystemCapability

**IRI：** http://www.w3.org/ns/ssn/systems/hasSystemCapability

**一个 OWL 对象属性**

**具有系统能力（has system capability）**——从系统到描述该系统在特定条件下能力的系统能力（SystemCapability）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.5 ssn-system:SystemCapability

**IRI：** http://www.w3.org/ns/ssn/systems/SystemCapability

**一个 OWL 类**

**系统能力（System Capability）**——描述系统在某个指定条件（如温度范围）下的正常测量、执行、采样属性，如准确度、量程、精密度等。
此处指定的能力是影响系统主要目的的那些能力，而工作范围（OperatingRange）中的能力表示系统的正常工作环境，包括不影响观测或执行的条件（Condition）。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | ssn:forProperty ONLY ssn:Property；ssn-system:hasSystemProperty ONLY ssn-system:SystemProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasSystemCapability ONLY ssn:System |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.6 ssn-system:hasSystemProperty

**IRI：** http://www.w3.org/ns/ssn/systems/hasSystemProperty

**一个 OWL 对象属性**

**具有系统属性（has system property）**——从系统的某系统能力（SystemCapability）到描述该系统能力的系统属性（SystemProperty）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.7 ssn-system:SystemProperty

**IRI：** http://www.w3.org/ns/ssn/systems/SystemProperty

**一个 OWL 类**

**系统属性（System Property）**——一个可标识、可观测的特征，表示系统行使其主要目的的能力：传感器进行观测、执行器进行执行、或采样器进行采样。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | inverse Of ssn-system:hasSystemProperty ONLY ssn-system:SystemCapability；inverse Of ssn-system:hasSystemProperty MIN 1 |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.8 ssn-system:MeasurementRange

**IRI：** http://www.w3.org/ns/ssn/systems/MeasurementRange

**一个 OWL 类**

**测量范围（Measurement Range）**——在既定条件下、以既定系统属性，传感器能够作为观测结果返回的值的集合。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **限制** | inverse Of ssn-system:hasSystemProperty ONLY inverse Of ssn-system:hasSystemCapability ONLY sosa:Sensor |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.9 ssn-system:ActuationRange

**IRI：** http://www.w3.org/ns/ssn/systems/ActuationRange

**一个 OWL 类**

**执行范围（Actuation Range）**——在既定条件下可以作为执行结果的属性值范围。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **限制** | inverse Of ssn-system:hasSystemProperty ONLY inverse Of ssn-system:hasSystemCapability ONLY sosa:Actuator |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.10 ssn-system:Accuracy

**IRI：** http://www.w3.org/ns/ssn/systems/Accuracy

**一个 OWL 类**

**准确度（Accuracy）**——在既定条件下，观测的结果（相应地，执行的指令）与被观测可观测属性（相应地，被作用的可执行属性）的真值之间的一致程度。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.11 ssn-system:DetectionLimit

**IRI：** http://www.w3.org/ns/ssn/systems/DetectionLimit

**一个 OWL 类**

**检出限（Detection Limit）**——在错误地声称某组分存在的概率为 alpha 的前提下，错误地声称其不存在的概率为 beta 时所对应的观测值。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **限制** | inverse Of ssn-system:hasSystemProperty ONLY inverse Of ssn-system:hasSystemCapability ONLY sosa:Sensor |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.12 ssn-system:Drift

**IRI：** http://www.w3.org/ns/ssn/systems/Drift

**一个 OWL 类**

**漂移（Drift）**——作为传感器属性：在既定条件下，对于不变的属性，观测的报告值随时间发生的连续或渐进变化。
作为执行器属性：在既定条件下，对于不变的指令，被作用可执行属性的真值随时间发生的连续或渐进变化。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.13 ssn-system:Frequency

**IRI：** http://www.w3.org/ns/ssn/systems/Frequency

**一个 OWL 类**

**频率（Frequency）**——在既定条件下，一次观测、执行或采样与下一次之间可能的最小时间间隔。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.14 ssn-system:Latency

**IRI：** http://www.w3.org/ns/ssn/systems/Latency

**一个 OWL 类**

**延迟（Latency）**——在既定条件下，从发出观测（相应地，执行）指令到传感器给出结果（相应地，执行器完成执行）之间的时间。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.15 ssn-system:Precision

**IRI：** http://www.w3.org/ns/ssn/systems/Precision

**一个 OWL 类**

**精密度（Precision）**——作为传感器能力：在既定条件下，对未改变的或相似的质值进行重复观测之间的一致程度，即传感器一致地再现一次观测的能力的度量。
作为执行器能力：在既定条件下，对未改变的或相似的指令进行重复执行之间的一致程度，即执行器一致地再现一次执行的能力的度量。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.16 ssn-system:Resolution

**IRI：** http://www.w3.org/ns/ssn/systems/Resolution

**一个 OWL 类**

**分辨力（Resolution）**——作为传感器属性：在既定条件下，被观测可观测属性的值所产生的、能够引起观测结果值可感知差异的最小差值。
作为执行器属性：在既定条件下，能够引起被作用可执行属性的值发生变化的最小执行指令差值。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.17 ssn-system:ResponseTime

**IRI：** http://www.w3.org/ns/ssn/systems/ResponseTime

**一个 OWL 类**

**响应时间（Response time）**——作为传感器属性：在既定条件下，被观测可观测属性的值发生（阶跃）变化与传感器"稳定"在一个观测值（可能有指定的误差）之间的时间。
作为执行器属性：在既定条件下，执行器指令发生（阶跃）变化与被作用可执行属性的值"稳定"下来之间的时间。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.18 ssn-system:Selectivity

**IRI：** http://www.w3.org/ns/ssn/systems/Selectivity

**一个 OWL 类**

**选择性（Selectivity）**——作为传感器属性：选择性是传感器的一种属性，凭借它对一个或多个可观测属性提供观测值，使得每个可观测属性的结果都独立于所考察关注要素中的其他属性，此为既定条件下。
作为执行器属性：选择性是执行器的一种属性，凭借它作用于一个或多个可执行属性，使得每个可执行属性的结果都独立于被作用关注要素中的其他属性，此为既定条件下。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.19 ssn-system:Sensitivity

**IRI：** http://www.w3.org/ns/ssn/systems/Sensitivity

**一个 OWL 类**

**灵敏度（Sensitivity）**——作为传感器属性：灵敏度是观测结果的变化与被观测可观测属性值的相应变化之商，此为既定条件下。
作为执行器属性：灵敏度是执行指令的变化与被作用可执行属性值的相应变化之商，此为既定条件下。

| **子类** | ssn-system:SystemProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.20 ssn-system:hasOperatingRange

**IRI：** http://www.w3.org/ns/ssn/systems/hasOperatingRange

**一个 OWL 对象属性**

**具有工作范围（has operating range）**——从系统到描述该系统正常工作环境的工作范围（OperatingRange）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |
##### 5.1.2.21 ssn-system:OperatingRange

**IRI：** http://www.w3.org/ns/ssn/systems/OperatingRange

**一个 OWL 类**

**工作范围（Operating Range）**——描述系统在某些指定条件下的正常工作属性（OperatingProperty）。例如，某系统在指定温度范围内的功率要求或维护计划。
在没有工作属性的情况下，它简单地描述系统预期在其中工作的条件。
系统继续按系统能力（SystemCapability）所定义的那样运行。但若工作属性被违反，则系统处于"超出工作范围"运行状态，系统能力规范可能不再成立。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | ssn-system:hasOperatingProperty ONLY ssn-system:OperatingProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasOperatingRange ONLY ssn:System |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.22 ssn-system:hasOperatingProperty

**IRI：** http://www.w3.org/ns/ssn/systems/hasOperatingProperty

**一个 OWL 对象属性**

**具有工作属性（has operating property）**——从系统的某工作范围（OperatingRange）到描述该系统工作范围的工作属性（OperatingProperty）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.23 ssn-system:OperatingProperty

**IRI：** http://www.w3.org/ns/ssn/systems/OperatingProperty

**一个 OWL 类**

**工作属性（Operating Property）**——表示系统在指定条件下如何运行的可标识特征。可以描述功率范围、电源、标准配置、附件等。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | inverse Of ssn-system:hasOperatingProperty ONLY ssn-system:OperatingRange；inverse Of ssn-system:hasOperatingProperty MIN 1 |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.24 ssn-system:MaintenanceSchedule

**IRI：** http://www.w3.org/ns/ssn/systems/MaintenanceSchedule

**一个 OWL 类**

**维护计划（Maintenance Schedule）**——系统在指定条件下的维护计划。

| **子类** | ssn-system:OperatingProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.25 ssn-system:OperatingPowerRange

**IRI：** http://www.w3.org/ns/ssn/systems/OperatingPowerRange

**一个 OWL 类**

**工作功率范围（Operating Power Range）**——系统在指定条件下预期运行于其中的功率范围。

| **子类** | ssn-system:OperatingProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.26 ssn-system:hasSurvivalRange

**IRI：** http://www.w3.org/ns/ssn/systems/hasSurvivalRange

**一个 OWL 对象属性**

**具有存活范围（has survival range）**——从系统到存活范围（SurvivalRange）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.27 ssn-system:SurvivalRange

**IRI：** http://www.w3.org/ns/ssn/systems/SurvivalRange

**一个 OWL 类**

**存活范围（Survival Range）**——描述系统在某些指定条件下的存活属性（SurvivalProperty）。例如，某系统在指定温度范围内的寿命。
在没有存活属性的情况下，它只是简单地描述系统可以暴露于其中而不受损坏的条件。例如，系统在被认定为损坏之前能够承受的温度范围。
系统继续按系统能力（SystemCapability）所定义的那样运行。但若存活范围被违反，则系统"已损坏"，系统能力规范可能不再成立。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | ssn-system:hasSurvivalProperty ONLY ssn-system:SurvivalProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasSurvivalRange ONLY ssn:System |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.28 ssn-system:hasSurvivalProperty

**IRI：** http://www.w3.org/ns/ssn/systems/hasSurvivalProperty

**一个 OWL 对象属性**

**具有存活属性（has survival property）**——从系统的某存活范围（SurvivalRange）到描述该系统存活范围的存活属性（SurvivalProperty）的关系。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.29 ssn-system:SurvivalProperty

**IRI：** http://www.w3.org/ns/ssn/systems/SurvivalProperty

**一个 OWL 类**

**存活属性（Survival Property）**——表示系统在指定条件下有用寿命之长短的可标识特征。例如可以描述总电池寿命或再充电次数，或者，对于仅使用固定次数的传感器，则描述感知能力耗尽之前可进行的观测次数。

| **子类** | ssn:Property |
| --- | --- |
| **限制** | inverse Of ssn-system:hasSurvivalProperty ONLY ssn-system:SurvivalRange；inverse Of ssn-system:hasSurvivalProperty MIN 1 |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.30 ssn-system:SystemLifetime

**IRI：** http://www.w3.org/ns/ssn/systems/SystemLifetime

**一个 OWL 类**

**系统寿命（System Lifetime）**——系统在指定条件下的总有用寿命（表示为自制造起的总寿命、使用时长、操作次数等）。

| **子类** | ssn-system:SurvivalProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.31 ssn-system:BatteryLifetime

**IRI：** http://www.w3.org/ns/ssn/systems/BatteryLifetime

**一个 OWL 类**

**电池寿命（Battery Lifetime）**——系统的电池在指定条件下的总有用寿命。

| **子类** | ssn-system:SurvivalProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

##### 5.1.2.32 ssn-system:qualityOfObservation

**IRI：** http://www.w3.org/ns/ssn/systems/qualityOfObservation

**一个 OWL 对象属性**

**观测质量（quality of observation）**——将观测链接到对结果之判定质量的关系。这与为做出该观测的传感器所记录的系统能力（SystemCapability）信息互为补充。

| **子属性** | ssn:hasProperty |
| --- | --- |
| **定义于** | http://www.w3.org/ns/ssn/systems/ |

### 5.2 样本关系模块

本节为非规范性内容。

样本常常与其他样本相关联：通过再采样（sub-sampling）、拓扑关系（沿测线的站位、图像内的像素、光片上的探针点、钻孔内取出的标本），或作为样本处理链的组成部分（破碎、劈分、解剖、溶解）。样本之间的关系本质上无穷无尽，因此关系的性质（nature）拥有自己的类。本节描述一个灵活的模型来描述样本之间的此类关系。该模型基于限定关系模式（QualifiedRelation pattern，http://patterns.dataincubator.org/book/qualified-relation.html）。

样本关系术语的命名空间为 http://www.w3.org/ns/sosa/sampling/

样本关系命名空间的建议前缀为 sampling

本体图可在线获取（https://www.w3.org/ns/sosa/sampling/）。

下图给出了专门与样本关系建模相关的类与属性的总览。

[图：样本关系相关类与属性总览，图见原文档]

#### 5.2.1 样本关系规范

本节介绍以下类与属性：

sampling:RelationshipNature、sampling:hasSampleRelationship、sampling:natureOfRelationship、sampling:relatedSample

##### 5.2.1.1 sampling:RelationshipNature

**IRI：** http://www.w3.org/ns/sosa/sampling/RelationshipNature

**一个 OWL 类**

**（样本间）关系的性质（Nature of relationship）**——本类的成员表示两个样本之间关系的性质。

| **子类** | skos:Concept |
| --- | --- |
| **示例** | 相邻航线；雌性个体；幼龄个体；雄性个体；图像或场景内的像素；光片标本上的探针点；取自钻孔的标本；岩芯样品的劈分；沿测线的站位；粒度小于指定筛目的再采样 |
| **定义于** | http://www.w3.org/ns/sosa/sampling/ |

##### 5.2.1.2 sampling:SampleRelationship

**IRI：** http://www.w3.org/ns/sosa/sampling/SampleRelationship

**一个 OWL 类**

**样本关系（Sample relationship）**——本类的成员表示一个样本与另一个样本之间的关系。

| **定义于** | http://www.w3.org/ns/sosa/sampling/ |
| --- | --- |

##### 5.2.1.3 sampling:hasSampleRelationship

**IRI：** http://www.w3.org/ns/sosa/sampling/hasSampleRelationship

**一个 OWL 对象属性**

**具有样本关系（has sample relationship）**——将样本链接到样本关系（Sample Relationship）（后者再链接到相关样本）。

| **定义域包括** | sosa:Sample |
| --- | --- |
| **值域包括** | sampling:SampleRelationship |
| **定义于** | http://www.w3.org/ns/sosa/sampling/ |

##### 5.2.1.4 sampling:natureOfRelationship

**IRI：** http://www.w3.org/ns/sosa/sampling/natureOfRelationship

**一个 OWL 对象属性**

**（样本）关系的性质（nature of (sample) relationship）**——将样本关系（Sample Relationship）链接到对其关系性质的表示。

| **定义域包括** | sampling:SampleRelationship |
| --- | --- |
| **值域包括** | sampling:SampleRelationship（译注：原文如此，值域应为 RelationshipNature） |
| **定义于** | http://www.w3.org/ns/sosa/sampling/ |

##### 5.2.1.5 sampling:relatedSample

**IRI：** http://www.w3.org/ns/sosa/sampling/relatedSample

**一个 OWL 对象属性**

**相关样本（related sample）**——将样本关系（Sample Relationship）链接到相关样本。

| **定义域包括** | sampling:SampleRelationship |
| --- | --- |
| **值域包括** | sosa:Sample |
| **定义于** | http://www.w3.org/ns/sosa/sampling/ |
## 6. 垂直切分

本节介绍垂直切分模块的规范，这些模块将 SOSA 与 SSN 对齐到多种相关本体与规范。

### 6.1 Dolce-Ultralite 对齐模块

本节为非规范性内容。

本节介绍 SSN 与 DOLCE UltraLite 上层本体（DUL）的对齐，DUL 是上一版本 SSN 的核心依赖。这一对齐有助于以公理方式阐明 SSN 术语的预期含义，并将帮助希望与其他 DUL 对齐本体互操作的 SSN 用户。它也被 SSNX 对齐模块（将 SSN 对齐到上一版本 SSN）所导入。但请注意，DUL 对齐可以独立使用，以将 SSN 与 DUL 的更通用概念/属性对齐。

DUL 对齐称为"ssn-dul"，获取地址为 http://www.w3.org/ns/ssn/dul。

#### 6.1.1 命名空间

本节为非规范性内容。

该对齐中使用以下命名空间前缀来对齐 SOSA 与 SSN。

| **前缀** | **命名空间** |
| --- | --- |
| sosa: | http://www.w3.org/ns/sosa/ |
| ssn: | http://www.w3.org/ns/ssn/ |
| dul: | http://www.ontologydesignpatterns.org/ont/dul/DUL.owl# |

#### 6.1.2 类对齐

本节为非规范性内容。

SOSA 与 SSN 中的以下类可以通过子类关系对齐如下。

| **类** | **关系** | **对齐目标** |
| --- | --- | --- |
| sosa:Procedure | 子类 | dul:Method |
| sosa:Sensor | 子类 | dul:Object |
| sosa:Observation | 子类 | dul:Event |
| ssn:Property | 子类 | dul:Quality |
| ssn:Stimulus | 子类 | dul:Event |
| ssn:System | 子类 | dul:Object |
| sosa:Platform | 子类 | dul:Object |
| ssn:Deployment | 子类 | dul:Event |

对于更复杂的对齐，公理化对齐定义如下。

| **类** | **关系** | **对齐目标** |
| --- | --- | --- |
| sosa:FeatureOfInterest | 子类 | owl:unionOf ( dul:Event dul:Object dul:InformationEntity) |
| sosa:Result | 子类 | owl:unionOf ( dul:Region dul:Object ) |
| (not (oldssn:Observation)) and (old-ssn:observationResult some owl:Thing) | 子类 | sosa:Observation |

#### 6.1.3 属性对齐

本节为非规范性内容。

从 SOSA/SSN 到 DUL 属性的附加对齐定义如下。

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| ssn:hasProperty | 子属性 | dul:hasQuality |
| ssn:isPropertyOf | 子属性 | dul:isQualityOf |
| sosa:hosts | 子属性 | dul:isLocationOf |
| sosa:isHostedBy | 子属性 | dul:hasLocation |
| ssn:implementedBy | 子属性 | dul:describes |
| ssn:implements | 子属性 | dul:isDescribedBy |
| sosa:usedProcedure | 子属性 | dul:hasParticipant |
| sosa:madeObservation | 子属性 | dul:associatedWith |
| sosa:madeBySensor | 子属性 | dul:associatedWith |
| sosa:observedProperty | 子属性 | dul:associatedWith |
| sosa:hasResult | 子属性 | dul:associatedWith |
| sosa:phenomenonTime | 子属性 | dul:hasRegion |
| ssn:hasSubSystem | 子属性 | dul:hasPart |
| ssn:deployedOnPlatform | 子属性 | dul:associatedWith |
| ssn:deployedSystem | 子属性 | dul:associatedWith |
| ssn:hasDeployment | 子属性 | dul:associatedWith |
| ssn:inDeployment | 子属性 | dul:associatedWith |

### 6.2 SSNX 对齐模块

本节为非规范性内容。

本节将 SSN 本体与 SSN-XG 发布的上一版本 SSN（"旧 SSN"）正式关联。这对于向后兼容与迁移目的可能有用。虽然自 SSN-XG 首次发布旧 SSN 以来，SSN 与 DUL 的命名空间已经变更，SSN 对齐（称为"SSN-SSNX"）的获取地址为 http://www.w3.org/2017/01/ssn-ssnx/。注意 SSN-SSNX 导入了 SSN-DUL。

#### 6.2.1 命名空间

本节为非规范性内容。

该对齐中使用以下命名空间前缀来对齐 SOSA 与 SSN。

| **前缀** | **命名空间** |
| --- | --- |
| sosa: | http://www.w3.org/ns/sosa/ |
| ssn: | http://www.w3.org/ns/ssn/ |
| oldssn: | http://purl.oclc.org/NET/ssnx/ssn# |

#### 6.2.2 类对齐

本节为非规范性内容。

SSN-XG 的主要类在 SOSA 与 SSN 中有直接的等价类，如下所示。

| **类** | **关系** | **等价类** |
| --- | --- | --- |
| oldssn:FeatureOfInterest | 等价类 | sosa:FeatureOfInterest |
| oldssn:Property | 等价类 | ssn:Property |
| oldssn:System | 等价类 | ssn:System |
| oldssn:Platform | 等价类 | sosa:Platform |
| oldssn:Input | 等价类 | ssn:Input |
| oldssn:Output | 等价类 | ssn:Output |
| oldssn:Stimulus | 等价类 | ssn:Stimulus |
| oldssn:MeasurementRange | 等价类 | ssn-system:MeasurementRange |
| oldssn:Sensor | 等价类 | sosa:Sensor |
| oldssn:Condition | 等价类 | ssn-system:Condition |
| oldssn:Precision | 等价类 | ssn-system:Precision |
| oldssn:Sensitivity | 等价类 | ssn-system:Sensitivity |
| oldssn:OperatingProperty | 等价类 | ssn-system:OperatingProperty |
| oldssn:MaintenanceSchedule | 等价类 | ssn-system:MaintenanceSchedule |
| oldssn:OperatingPowerRange | 等价类 | ssn-system:OperatingPowerRange |
| oldssn:SurvivalProperty | 等价类 | ssn-system:SurvivalProperty |
| oldssn:BatteryLifetime | 等价类 | ssn-system:BatteryLifetime |
| oldssn:SystemLifetime | 等价类 | ssn-system:SystemLifetime |

SOSA 与 SSN 中的以下类被解释为 SSN-XG 中对应类的超类。

| **类** | **关系** | **超类** |
| --- | --- | --- |
| oldssn:Device | 子类 | sosa:Platform；ssn:System |
| oldssn:Sensing | 子类 | sosa:Procedure |
| oldssn:ObservationValue | 子类 | sosa:Result |
| oldssn:MeasurementProperty | 子类 | ssn-system:SystemProperty |
| oldssn:Accuracy | 子类 | ssn-system:Accuracy |
| oldssn:DetectionLimit | 子类 | ssn-system:DetectionLimit |
| oldssn:Drift | 子类 | ssn-system:Drift |
| oldssn:Frequency | 子类 | ssn-system:Frequency |
| oldssn:Latency | 子类 | ssn-system:Latency |
| oldssn:Resolution | 子类 | ssn-system:Resolution |
| oldssn:ResponseTime | 子类 | ssn-system:ResponseTime |
| oldssn:Selectivity | 子类 | ssn-system:Selectivity |

SSN-XG 类的更复杂对齐表示为如下公理语句的组合。

| **类** | **关系** | **公理** |
| --- | --- | --- |
| oldssn:Process | 等价类 | sosa:Procedure |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasOutput ; owl:someValuesFrom oldssn:Output ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasInput ; owl:allValuesFrom oldssn:Input ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasOutput ; owl:allValuesFrom oldssn:Output ] |
| oldssn:Observation | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:featureOfInterest ; owl:allValuesFrom oldssn:FeatureOfInterest ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observationResult ; owl:allValuesFrom oldssn:SensorOutput ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observedBy ; owl:allValuesFrom oldssn:Sensor ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observedProperty ; owl:allValuesFrom oldssn:Property ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:sensingMethodUsed ; owl:allValuesFrom oldssn:Sensing ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observationResultTime ; owl:minCardinality "0"^^xsd:nonNegativeInteger ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observationSamplingTime ; owl:minCardinality "0"^^xsd:nonNegativeInteger ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:qualityOfObservation ; owl:minCardinality "0"^^xsd:nonNegativeInteger ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:featureOfInterest ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:FeatureOfInterest ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observedBy ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Sensor ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:observedProperty ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Property ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:sensingMethodUsed ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Sensing ] |
| oldssn:SensorOutput | 子类 | sosa:Result |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasValue ; owl:someValuesFrom oldssn:ObservationValue ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:isProducedBy ; owl:someValuesFrom oldssn:Sensor ] |
| oldssn:ObservationValue | 子类 | sosa:Result |
|  | 子类 | [ a owl:Restriction ; owl:onProperty dul:isRegionFor ; owl:someValuesFrom oldssn:SensorOutput ] |
| oldssn:Deployment | 等价类 | ssn:Deployment |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:deployedOnPlatform ; owl:allValuesFrom oldssn:Platform ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:deployedSystem ; owl:allValuesFrom oldssn:System ] |
| oldssn:MeasurementCapability | 子类 | ssn-system:SystemCapability |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:forProperty ; owl:allValuesFrom oldssn:Property ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasMeasurementProperty ; owl:allValuesFrom oldssn:MeasurementProperty ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition ] |
| oldssn:OperatingRange | 等价类 | ssn-system:OperatingRange |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasOperatingProperty ; owl:allValuesFrom oldssn:OperatingProperty ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition ] |
| oldssn:SurvivalRange | 等价类 | ssn-system:SurvivalRange |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:hasSurvivalProperty ; owl:allValuesFrom oldssn:SurvivalProperty ] |
|  | 子类 | [ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition ] |

#### 6.2.3 属性对齐

本节为非规范性内容。

SSN-XG 的以下属性在 SOSA 与 SSN 中有直接等价属性。

| **属性** | **关系** | **等价属性** |
| --- | --- | --- |
| oldssn:hasProperty | 等价属性 | ssn:hasProperty |
| oldssn:isPropertyOf | 等价属性 | ssn:isPropertyOf |
| oldssn:attachedSystem | 等价属性 | sosa:hosts |
| oldssn:onPlatform | 等价属性 | sosa:isHostedBy |
| oldssn:hasInput | 等价属性 | ssn:hasInput |
| oldssn:hasOutput | 等价属性 | ssn:hasOutput |
| oldssn:implements | 等价属性 | ssn:implements |
| oldssn:implementedBy | 等价属性 | ssn:implementedBy |
| oldssn:sensingMethodUsed | 等价属性 | sosa:usedProcedure |
| oldssn:featureOfInterest | 等价属性 | sosa:hasFeatureOfInterest |
| oldssn:madeObservation | 等价属性 | sosa:madeObservation |
| oldssn:observedBy | 等价属性 | sosa:madeBySensor |
| oldssn:observedProperty | 等价属性 | sosa:observedProperty |
| oldssn:detects | 等价属性 | ssn:detects |
| oldssn:isProxyFor | 等价属性 | ssn:isProxyFor |
| oldssn:hasValue | 等价属性 | sosa:hasResult |
| oldssn:isProducedBy | 等价属性 | sosa:isResultOf |
| oldssn:observationResult | 等价属性 | sosa:hasResult |
| oldssn:observationSamplingTime | 等价属性 | sosa:phenomenonTime |
| oldssn:qualityOfObservation | 等价属性 | ssn-system:qualityOfObservation |
| oldssn:hasSubSystem | 等价属性 | ssn:hasSubSystem |
| oldssn:deployedOnPlatform | 等价属性 | ssn:deployedOnPlatform |
| oldssn:deployedSystem | 等价属性 | ssn:deployedSystem |
| oldssn:hasDeployment | 等价属性 | ssn:hasDeployment |
| oldssn:inDeployment | 等价属性 | ssn:inDeployment |
| oldssn:forProperty | 等价属性 | ssn:forProperty |
| oldssn:inCondition | 等价属性 | ssn-system:inCondition |
| oldssn:hasSurvivalRange | 等价属性 | ssn-system:hasSurvivalRange |
| oldssn:hasSurvivalProperty | 等价属性 | ssn-system:hasSurvivalProperty |
| oldssn:hasOperatingRange | 等价属性 | ssn-system:hasOperatingRange |
| oldssn:hasOperatingProperty | 等价属性 | ssn-system:hasOperatingProperty |

从 SSN-XG 属性到 SOSA 与 SSN 的附加对齐定义如下。

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| oldssn:hasMeasurementCapability | 子属性 | ssn-system:hasSystemCapability |
| oldssn:hasMeasurementProperty | 子属性 | ssn-system:hasSystemProperty |
| oldssn:hasSurvivalRange | 子属性 | sosa:hasResult |

更复杂的对齐结合属性链公理表述如下。

| **属性** | **关系** | **公理** |
| --- | --- | --- |
| oldssn:observes | 等价属性 | sosa:observes |
|  | 属性链公理 | ( oldssn:hasMeasurementCapability oldssn:forProperty ) |
|  | 属性链公理 | ( oldssn:madeObservation oldssn:observedProperty ) |

### 6.3 O&M 对齐模块

本节介绍 SOSA/SSN 与 OGC 观测与测量 [OandM]（也称 ISO 19156:2011）的对齐。

O&M 的 XML 实现 [OMXML] 用作传感器观测服务（Sensor Observation Services）的载荷，此类服务已有大量运行中的部署。将这些服务与用 SOSA 和 SSN 形式化的观测数据集成是非常可取的，并可望显著丰富以 SOSA/SSN 表示的资源集合。这里给出的对齐为将 OM-XML 数据转换为符合 SOSA/SSN 本体的 RDF 资源或 OWL 个体提供了基础。

#### 6.3.1 标识 UML 元素

O&M 以 UML 模型规定，遵循 ISO 19109《地理信息——应用模式规则》[ISO-19109] 中指定的模式。这意味着其中的类表示应用领域的概念，因而可以近似等同于本体中的类。

O&M 的 OWL 实现可以按照 [ISO-19150-2] 规定的规则对 UML 进行显式翻译来生成——参见 [OM-Heavy]。该翻译为原 O&M UML 模型中的每个类、类属性和关联角色生成一个由 URI 指称的 RDF 实体。URI 的形式也在 [ISO-19150-2] 中规定，并显式出现于 ISO/TC 211 本体管理组维护的 ISO 19156（O&M）官方 OWL 实现中（https://github.com/ISO-TC211/GOM/tree/master/isotc211_GOM_harmonizedOntology/19156/2011）。因此在形式对齐中，这些 URI 是 O&M 元素的便利标识符。

从 UML 模型的显式翻译所带来的代价是：大量依赖于 ISO 19100 系列标准的其他 UML 模型的类似 OWL 翻译。此外，该本体结构反映了 UML 风格建模的人工痕迹。这一实现可能（may）引入与 SOSA/SSN 不一致的蕴涵（entailment）（尽管尚未发现不一致之处），因此必须理解，此处使用这些 URI 主要意在指称原始 UML 类与属性，而非该 OWL 实现。

注：为应对显式翻译的复杂性，另有一个无依赖、以更地道的 OWL 手工编写的版本可用 [OM-Lite]。

注：截至撰写之时，ISO 规定的 URI 尚不可解引用。但 ISO/TC 211 正在开发发布系统以启用此功能，从而将这些 URI 用作关联数据。

#### 6.3.2 命名空间

该对齐中使用以下命名空间前缀来对齐 SOSA。

| **前缀** | **命名空间** |
| --- | --- |
| sosa: | http://www.w3.org/ns/sosa/ |
| sosa-om: | http://www.w3.org/ns/sosa/om# |
| iso19156-gfi: | http://def.isotc211.org/iso19156/2011/GeneralFeatureInstance# |
| iso19156-om: | http://def.isotc211.org/iso19156/2011/Observation# |
| iso19156-sf: | http://def.isotc211.org/iso19156/2011/SamplingFeature# |
| iso19156-sfs: | http://def.isotc211.org/iso19156/2011/SpatialSamplingFeature# |
| iso19156-sp: | http://def.isotc211.org/iso19156/2011/Specimen# |

#### 6.3.3 工具类

为支持该对齐的形式化，在本地定义了三个工具类。

| **类** | **说明** |
| --- | --- |
| sosa-om:ActuationProcedure | 执行规程或配方 |
| sosa-om:ObservationProcedure | 观测规程或配方 |
| sosa-om:SamplingProcedure | 采样、样品制备或处理规程或配方 |

#### 6.3.4 类对齐

来自 [OandM] 的主要类与 SOSA 类（辅以上述工具类）有直接等价物，如下所示。

| **类** | **关系** | **等价类** |
| --- | --- | --- |
| iso19156-om:OM_Observation | 等价类 | sosa:Observation |
| iso19156-om:OM_Process | 等价类 | Union of ( sosa:Sensor or sosa-om:ObservationProcedure ) |
| iso19156-sf:SF_SamplingFeature | 等价类 | sosa:Sample |
| iso19156-sf:SF_Process | 等价类 | Union of ( sosa:Sampler or sosa-om:SamplingProcedure ) |

从 SOSA/SSN 类到 O&M 类的附加对齐如下。

| **类** | **关系** | **超类** |
| --- | --- | --- |
| iso19156_sp:PreparationStep | 子类 | sosa:Sampling |

之所以说 iso19156_sp:PreparationStep 是子类，是因为采样活动适用于所有样本类型，而不仅是物理标本。

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:FeatureOfInterest | 子类 | iso19156_gfi:GFI_DomainFeature |

其中 iso19156_gfi:GFI_DomainFeature 的定义为：

GFI_DomainFeature 类表示"现实世界"要素，它们是一次观测活动的最终对象，即来自应用领域、并非观测过程人工产物（采样要素）的要素。

sosa:FeatureOfInterest 是 iso19156_gfi:GFI_DomainFeature 的子类，因为并非所有领域要素都是观测对象。

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:Actuator | 子类 | iso19156_gfi:GFI_Feature |
| sosa:Platform | 子类 | iso19156_gfi:GFI_Feature |

其中 iso19156_gfi:GFI_Feature 的定义为：

GFI_Feature 类表示所有作为要素类型的类的集合。在实现中，这一抽象类应被表示来自与某个论域相关联的应用模式的要素类型的具体类所替代（ISO 19109、ISO 19101）。

#### 6.3.5 属性对齐

来自 [OandM] 的以下属性与 SOSA 属性有直接等价物。

| **属性** | **关系** | **等价属性** |
| --- | --- | --- |
| iso19156-om:OM_Observation.featureOfInterest | 等价属性 | sosa:hasFeatureOfInterest |
| iso19156-om:OM_Observation.observedProperty | 等价属性 | sosa:observedProperty |
| iso19156-om:OM_Observation.phenomenonTime | 等价属性 | sosa:phenomenonTime |
| iso19156-sf:SF_SamplingFeature.sampledFeature | 等价属性 | sosa:isSampleOf |

从 O&M 属性到 SOSA 的附加对齐如下。

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| iso19156-om:OM_Observation.procedure | 子属性 | sosa:usedProcedure |
| iso19156-sp:SF_Specimen.samplingMethod | 子属性 | sosa:usedProcedure |
| iso19156-om:OM_Observation.result | 子属性 | sosa:hasResult |
| iso19156-om:OM_Observation.resultTime | 子属性 | sosa:resultTime |
| iso19156-sp:SF_Specimen.samplingTime | 子属性 | sosa:resultTime |
| iso19156-sp:PreparationStep.time | 子属性 | sosa:resultTime |
| iso19156-sp:SF_Specimen.processingDetails | 子属性 | sosa:isResultOf |

这些被建模为子属性，是因为 sosa:usedProcedure、sosa:hasResult、sosa:isResultOf 与 sosa:resultTime 适用于执行、观测或采样活动。

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| iso19156-sfs:SF_SpatialSamplingFeature.hostedProcedure | 子属性 | sosa:hosts |

之所以建模为子属性，是因为 iso19156-sfs:SF_SpatialSamplingFeature.hostedProcedure 的定义域是空间采样要素（如站位），而非更一般的平台。

包含与该对齐相应图的 RDF 文件可在线获取（https://www.w3.org/ns/sosa/om）。

### 6.4 OBOE 对齐模块

本节为非规范性内容。

本节介绍 SOSA 与 OBOE（https://github.com/NCEAS/oboe/）的对齐。

OBOE（可扩展观测本体，Extensible Observation Ontology）在生物多样性社区中用于观测数据的语义表示。该本体由多个模块组成。核心观测元素位于 OBOE-core 模块中。

#### 6.4.1 命名空间

该对齐中使用以下命名空间前缀来对齐 SOSA。

| **前缀** | **命名空间** |
| --- | --- |
| sosa: | http://www.w3.org/ns/sosa/ |
| oboe: | http://ecoinformatics.org/oboe/oboe.1.0/oboe-core.owl# |

#### 6.4.2 类对齐

本节为非规范性内容。

一个 oboe:Observation 由一组具有相同关注要素的 oboe:Measurement 组成。每个 oboe:Measurement 涉及一个不同的被观测属性（"特征 characteristic"）并使用一个不同的规程（"协议 protocol"）。因此我们选择将 sosa:Observation 与 oboe:Measurement 对齐。

来自 [OBOE] 的主要类与 SOSA 类对齐如下。

| **类** | **关系** | **对齐目标** |
| --- | --- | --- |
| oboe:Measurement | 子类 | sosa:Observation |
| oboe:Characteristic | 等价类 | sosa:ObservableProperty |
| oboe:Protocol | 等价类 | sosa:Procedure |

oboe:Entity 类在 OBOE 中作为 oboe:ofEntity 与 oboe:hasValue 属性的值域出现，因此我们将其解释为一个一般性的超类。

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:FeatureOfInterest | 子类 | oboe:Entity |
| sosa:Result | 子类 | oboe:Entity |

#### 6.4.3 属性对齐

本节为非规范性内容。

来自 [OBOE] 的以下属性可以直接与 SOSA 属性对齐。

| **属性** | **关系** | **等价属性** |
| --- | --- | --- |
| oboe:ofCharacteristic | 等价属性 | sosa:observedProperty |
| oboe:hasValue | 等价属性 | sosa:hasResult |
| oboe:usesProtocol | 等价属性 | sosa:usedProcedure |
| oboe:usesMethod | 等价属性 | sosa:usedProcedure |

oboe:hasValue、oboe:usesProtocol 与 oboe:usesMethod 是相应 SOSA 属性的子属性，后者同时适用于执行与采样以及观测。

关注要素链接到包含 oboe:Measurement 的 oboe:Observation，而非直接链接到 oboe:Measurement，因此需要一个属性链公理来表达该对齐。

| **属性** | **关系** | **公理** |
| --- | --- | --- |
| sosa:hasFeatureOfInterest | 属性链公理 | [oboe:measurementFor, oboe:ofEntity] |

oboe:hasMeasurement 属性及其逆属性 oboe:measurementFor 将一个 oboe:Observation 与其成员 oboe:Measurement 相链接。它们可以建模为与 rdfs:member 及其逆相关的子属性，如下所示。

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| oboe:hasMeasurement | 子属性 | rdfs:member |
| oboe:measurementFor | 子属性 | [ owl:inverseOf rdfs:member ] |

包含与该对齐相应图的 RDF 文件可在线获取（https://www.w3.org/ns/sosa/oboe）。

### 6.5 PROV 对齐模块

本节为非规范性内容。

本节介绍 SOSA 与 W3C PROV（[prov-overview]、[prov-dm]、[prov-o]）的对齐。

PROV 的底层结构基于过程流模型，有三个基本类：实体（Entity）——具有某些固定方面的物理、数字、概念或其他种类事物的类；活动（Activity）——在一段时间内发生、并对实体起作用或与实体共同起作用的事物的类，可包括消费、处理、转换、修改、迁移、使用或生成实体；以及代理（Agent）——对某活动的发生、某实体的存在或另一代理的活动承担某种形式责任的事物的类。

SOSA/SSN 本体将观测、执行与采样活动设想为活动或事件，其结果是产生信息、引起世界的变化、或产生或转换样本。因此，SOSA 与 PROV 的对齐是自然而然的。Compton 等 [SSN-PROV] 与 Cox [OM-Lite] 此前已描述过 SSNX 与 O&M 模型与 [prov-o] 的对齐。这里的对齐即基于该项工作，并扩展到考虑执行。

#### 6.5.1 命名空间

本节为非规范性内容。

该对齐中使用以下命名空间前缀将 SOSA 对齐到 PROV。

| **前缀** | **命名空间** |
| --- | --- |
| sosa: | http://www.w3.org/ns/sosa/ |
| prov: | http://www.w3.org/ns/prov# |
| sp: | http://www.w3.org/ns/sosa/prov/ |

#### 6.5.2 类对齐

本节为非规范性内容。

SOSA 的主要类与 PROV 类对齐如下。

1\. 观测、执行与采样活动各是一种活动（Activity），因此：

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:Observation | 子类 | prov:Activity |
| sosa:Actuation |  |  |
| sosa:Sampling |  |  |

2\. 传感器、执行器与采样器是对相应活动负责的实体，因此：

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:Sensor | 子类 | prov:Agent、prov:Entity |
| sosa:Actuator |  |  |
| sosa:Sampler |  |  |

3\. 用于观测、执行或采样的规程是一种 prov:Plan，因此：

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:Procedure | 子类 | prov:Plan |

4\. SOSA 核心本体的其他类表示真实资源或信息资源，因此被解释为 prov:Entity 的种类，于是：

| **类** | **关系** | **超类** |
| --- | --- | --- |
| sosa:FeatureOfInterest | 子类 | prov:Entity |
| sosa:ObservableProperty | 子类 | prov:Entity |
| sosa:Platform | 子类 | prov:Entity |
| sosa:Result | 子类 | prov:Entity |
| sosa:Sample | 子类 | prov:Entity |

#### 6.5.3 属性对齐

本节为非规范性内容。

SOSA 的以下属性与 PROV 属性有简单对齐：

| **属性** | **关系** | **对齐目标** |
| --- | --- | --- |
| sosa:madeByActuator | 子属性 | prov:wasAssociatedWith |
| sosa:hasFeatureOfInterest | 子属性 | prov:used |
| sosa:hasResult | 子属性 | prov:generated |
| sosa:invokedBy | 子属性 | prov:wasAssociatedWith |
| sosa:isResultOf | 子属性 | prov:wasGeneratedBy |
| sosa:isSampleOf | 子属性 | prov:wasDerivedFrom |
| sosa:madeBySampler | 子属性 | prov:wasAssociatedWith |
| sosa:madeBySensor | 子属性 | prov:wasAssociatedWith |
| sosa:resultTime | 子属性 | prov:endedAtTime |

最后一个属性对齐首先需要定义 PROV 属性的一些子属性：

| **属性** | **关系** | **说明** |
| --- | --- | --- |
| sp:eventAssociation | 子属性 | prov:qualifiedAssociation |
|  | 定义域 | Union of ( sosa:Observation or sosa:Actuation or sosa:Sampling ) |
| sp:hadProcedure | 子属性 | prov:hadPlan |
|  | 值域 | sosa:Procedure |

然后 sosa:usedProcedure 由一个属性链公理给出：

| **属性** | **关系** | **公理** |
| --- | --- | --- |
| sosa:usedProcedure | 属性链公理 | [ sp:eventAssociation , sp:hadProcedure ] |

包含与该对齐相应图的 RDF 文件可在线获取（https://www.w3.org/ns/sosa/prov/）。
## 7. 常见建模问题

本节为非规范性内容。

本节以非正式方式讨论如何处理常见的建模问题，例如位置、预报以及带计量单位的量值。

### 7.1 位置

SOSA 与 SSN 提供的许多关键类表示的是可定位于空间中的实体，例如传感器、关注要素、执行器、样本等；或是可以通过其参与实体（例如平台）来定位的活动。这些实体通常会使用为应用领域（包括技术学科、社会与商业情境）定义的模型与本体来描述。在这些情境中，已有若干支持表达空间属性（包括位置）的实现。空间数据网络最佳实践笔记 [SDW-BP] 对此有进一步讨论。

特别地，GeoSPARQL [GeoSPARQL] 为地理空间对象提供了一个灵活且相对完整的平台，促进地理数据集之间的互操作性。为此，可以将这些实体声明为 geo:Feature 的实例，并可通过 geo:hasGeometry 属性为其指派几何形状。对于类（例如河流这类具体的关注要素），可以将其定义为 geo:Feature 的子类。

### 7.2 预报

如果 `sosa:phenomenonTime` 的值在时间上晚于 `sosa:resultTime`，也可以把预报表示为观测。根据这些术语的定义，这意味着：观测活动完成的时刻早于观测结果适用于关注要素的时刻。

注：此外也有其他表示预报的方法见诸报道，但不在本规范的范围内。例如 [Lefrancois-et-al-2017] 由 SSN 的 `Sensing/Sensor/Observation` 模式派生出 `Forecasting/Forecaster/Forecast` 类。

注：描述未来某次执行或观测的计划不在本规范的覆盖范围内。

### 7.3 量值与计量单位

本节为非规范性内容。

`sosa:Observation` 或 `sosa:Actuation` 的结果可以是带有数值与计量单位的量值。

注：就如何将结果建模为量值推荐任何特定方式，不在本规范的范围之内。存在专门为把量值建模为 OWL 个体而设计的外部词汇表，例如量、单位、维度与数据类型本体（QUDT）[QUDT] 与计量单位本体（OM）[Rijgersberg-et-al-2013]。
使用 QUDT 1.1 时，`sosa:Result` 将是 `qudt:QuantityValue`。
使用 OM 2 时，`sosa:Result` 将是 `om:Measure` 或 `om:Point`。

示例 1

```
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#>.
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .

<Observation/234534> a sosa:Observation ;
   rdfs:comment "Observation of the difference between 
                    the outside temperature and the inside temperature."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a qudt-1-1:QuantityValue ;
      qudt-1-1:unit qudt-unit-1-1:DegreeCelsius ;
      qudt-1-1:numericValue "-29.9"^^xsd:double ] .

<Observation/83985> a sosa:Observation ;
   rdfs:comment "Observation of the temperature inside apartment #134."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a qudt-1-1:QuantityValue ;
      qudt-1-1:unit qudt-unit-1-1:DegreeCelsius ;
      qudt-1-1:numericValue "22.4"^^xsd:double ] .
```

示例 2

```
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#>.
@prefix om: <http://www.ontology-of-units-of-measure.org/resource/om-2/> .

<Observation/234534> a sosa:Observation ;
   rdfs:comment "Observation of the difference between
                    the outside temperature and the inside temperature."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a om:Measure ;
      om:hasUnit om:degreeCelsius ;
      om:hasNumericalValue "-29.9"^^xsd:double ] .

<Observation/83985> a sosa:Observation ;
   rdfs:comment "Observation of the temperature inside apartment #134."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a om:Point ;
      om:hasScale om:CelsiusScale ;
      om:hasNumericalValue "22.4"^^xsd:double ] .
```

注：此外也有将量值表示为字面量的其他方法见诸报道，但不在本规范的范围内。这种解决方案需要使用某种自定义数据类型，其值空间是某个量值集合。这样的数据类型应当被 RDF 与 SPARQL 引擎支持，以支持量值的比较。另一方面，这一途径与 OWL 规范不兼容，因为后者限制了可用的数据类型集合。详见 [owl2-syntax] 第 5.2 节。

示例 3

```
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .

<observation/123> a sosa:Observation ;
  sosa:hasSimpleResult "12.4 m"^^cdt:length .
```

### 7.4 ssn:Property 的泛型实例或具体实例

本节为非规范性内容。

本规范不规定 `ssn:Property` 的实例应当是对所有关注要素泛型的（例如 `ex:Temperature`、`ex:OnOffStatus`），还是特定于单个关注要素的（例如 `<myBodyTemperature>`、`<LightStatus>`）。实现者可以自由选择其中一种建模方式。

另一方面，不应当（SHOULD NOT）使用 OWL 双关命名（punning）让 `ex:Temperature` 既指称 `ssn:Property` 的子类又指称 `ssn:Property` 的实例。事实上，若把下面两个示例合并到同一个 RDF 图中，OWL 推理器会推断出 `ex:Temperature`、`<office/1/temperature>` 与 `<office/2/temperature>` 指称同一个体。

这同样适用于 `ssn:Property` 的子类：`sosa:ObservableProperty` 与 `sosa:ActuatableProperty`。

第一个示例将 `ssn:Property` 的实例建模为对所有关注要素泛型：

示例 4

```
ex:Temperature a ssn:Property .

<office/1> a sosa:FeatureOfInterest;
  ssn:hasProperty ex:Temperature . 

<Observation/1> a sosa:Observation ;
  sosa:observedProperty ex:Temperature ;
  sosa:hasFeatureOfInterest <office/1> .

<office/2> a sosa:FeatureOfInterest;
  ssn:hasProperty ex:Temperature . 

<Observation/2> a sosa:Observation ;
  sosa:observedProperty ex:Temperature ;
  sosa:hasFeatureOfInterest <office/2> .
```

第二个示例将 `ssn:Property` 的实例建模为特定于各关注要素：

示例 5

```
ex:Temperature a owl:Class ;
  rdfs:subClassOf ssn:Property .

<office/1> a sosa:FeatureOfInterest;
  ssn:hasProperty <office/1/temperature> . 

<office/1/temperature> a ex:Temperature , ssn:Property .

<Observation/1> a sosa:Observation ;
  sosa:observedProperty <office/1/temperature> ;
  sosa:hasFeatureOfInterest <office/1> .

<office/2> a sosa:FeatureOfInterest;
  ssn:hasProperty <office/2/temperature> . 

<office/2/temperature> a ex:Temperature , ssn:Property .

<Observation/2> a sosa:Observation ;
  sosa:observedProperty <office/2/temperature> ;
  sosa:hasFeatureOfInterest <office/2> .
```

### 7.5 ssn:System 的泛型实例或具体实例

本节为非规范性内容。

本规范不规定 `ssn:System` 的实例应当是泛型的（例如 `ex:TemperatureSensor`、`ex:LightActuator`），还是特定于单个关注要素的（例如 `<temperatureSensor/84>`、`<light/112>`）。实现者可以自由选择其中一种建模方式。

另一方面，不应当（SHOULD NOT）使用 OWL 双关命名（punning）让 `ex:Temperature` 既指称 `ssn:Property` 的子类又指称 ssn:Property 的实例。事实上，若把下面两个示例合并到同一个 RDF 图中，OWL 推理器会推断出 `ex:TemperatureSensor`、`<TemperatureSensor/1>` 与 `<TemperatureSensor/2>` 指称同一个体。

这同样适用于 `ssn:System` 的子类：`sosa:Sensor`、`sosa:Actuator` 与 `sosa:Sampler`。

第一个示例将 `ssn:System` 的实例建模为泛型：

示例 6

```
ex:TemperatureSensor a ssn:System .

<Observation/1> a sosa:Observation ;
  sosa:madeBySensor ex:TemperatureSensor .

<Observation/2> a sosa:Observation ;
  sosa:madeBySensor ex:TemperatureSensor .

# describing the system capabilities and operating/survival range can be done generically 
# with this modeling choice:

ex:TemperatureSensor ssn-system:hasOperatingRange ex:TemperatureSensorOperatingRange .

ex:TemperatureSensorOperatingRange a ssn-system:OperatingRange ;
  ssn-system:inCondition ex:NormalTemperatureCondition , ex:NormalHumidityCondition .
```

第二个示例将 `ssn:System` 的实例建模为具体：

示例 7

```
ex:TemperatureSensor a owl:Class ;
  rdfs:subClassOf ssn:System .

<TemperatureSensor/1> a ex:TemperatureSensor , ssn:System .

<Observation/1> a sosa:Observation ;
  sosa:madeBySensor <TemperatureSensor/1> .

<TemperatureSensor/2> a ex:TemperatureSensor , ssn:System .

<Observation/2> a sosa:Observation ;
  sosa:madeBySensor <TemperatureSensor/2> .

# describing the system capabilities and operating/survival range can be done at the level of 
# the class or at the level of each instance with this modeling choice:

ex:TemperatureSensor  rdfs:subClassOf [
    owl:onProperty ssn-system:hasOperatingRange ;
    owl:hasValue ex:TemperatureSensorOperatingRange ] .

<TemperatureSensor/1> 
  ssn-system:hasOperatingRange ex:TemperatureSensorOperatingRange ; # this axiom can be inferred
  ssn-system:hasOperatingRange <moreSpecificTemperatureSensorOperatingRange> .

<moreSpecificTemperatureSensorOperatingRange> a ssn-system:OperatingRange ;
  ssn-system:inCondition <modeSpecificTemperatureCondition> , <modeSpecificHumidityCondition> .
```
## A. 广泛评审

SOSA 与 SSN 广泛评审的结果总结见 https://www.w3.org/2015/spatial/wiki/Wide_Review。

## B. 完整示例

### B.1 iPhone 气压计

与该示例相应的图的 RDF 文件可在线获取（iphone_barometer-sosa.ttl）。

示例 8

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#> .
@base <http://example.org/data/> .

# The barometric readings from a Bosch Sensortec BMP282 sensor in an Apple IPhone 7
# observed on June 6 2017 using only the SOSA core for modelling.

<earthAtmosphere> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "Atmosphere of Earth"@en .


# An iPhone 7 as the Platform that hosts several sensors,
# among others the Bosch Sensortec BMP282 atmospheric pressure sensor.

<iphone7/35-207306-844818-0> a sosa:Platform ;
  rdfs:label "IPhone 7 - IMEI 35-207306-844818-0"@en ;
  rdfs:comment "IPhone 7 - IMEI 35-207306-844818-0 - John Doe"@en ;
  sosa:hosts <sensor/35-207306-844818-0/BMP282> .

<sensor/35-207306-844818-0/BMP282> rdf:type sosa:Sensor ;
  rdfs:label "Bosch Sensortec BMP282"@en ;
  sosa:observes <sensor/35-207306-844818-0/BMP282/atmosphericPressure> .


# An observation made by the BMP282 atmospheric pressure sensor.

<Observation/346344> rdf:type sosa:Observation ;
  sosa:observedProperty <sensor/35-207306-844818-0/BMP282/atmosphericPressure> ;
  sosa:hasFeatureOfInterest  <earthAtmosphere> ;
  sosa:madeBySensor <sensor/35-207306-844818-0/BMP282> ;
  sosa:hasSimpleResult "1021.45 hPa"^^cdt:ucum ;
  sosa:resultTime "2017-06-06T12:36:12Z"^^xsd:dateTime .


# Another observation made a second later by the BMP282 atmospheric pressure sensor
# using the QUDT Ontology for the Units of Measurement
# and the Time Ontology for the instant.

<Observation/346345> rdf:type sosa:Observation ;
  sosa:observedProperty <sensor/35-207306-844818-0/BMP282/atmosphericPressure> ;
  sosa:hasFeatureOfInterest  <earthAtmosphere> ;
  sosa:madeBySensor <sensor/35-207306-844818-0/BMP282> ;
  sosa:hasResult [
    rdf:type qudt-1-1:QuantityValue ;
    qudt-1-1:numericValue "101936"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Pascal ] ;
  sosa:resultTime [
    rdf:type time:Instant ;
    time:inXSDDateTimeStamp "2017-06-06T12:36:13+00:00"^^xsd:dateTimeStamp ] .
```

### B.2 Coal Oil Point 保护区

与该示例相应的图的 RDF 文件可在线获取（IDEAS.ttl）。

示例 9

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
 @prefix owl: <http://www.w3.org/2002/07/owl#> .
 @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
 @prefix sosa: <http://www.w3.org/ns/sosa#> .
 @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
 @prefix cdt: <http://w3id.org/lindt/custom_datatypes#>.

@base <http://example.org/data/> .

<IDEA> a owl:Ontology ;
   owl:imports <http://www.w3.org/ns/sosa> .
 
 <COPR> a sosa:FeatureOfInterest ;
   sosa:hasSample <COPR_SL> ;
   rdfs:comment "Coal Oil Point Reserve: UC Santa Barbara Natural Reserve System"@en ;
   rdfs:label "Coal Oil Point Reserve"@en .

 <COPR_Station_Location> a sosa:Sample ;
   rdfs:comment "."@en ;
   rdfs:label "Air around COPR Station"@en ;
   sosa:isSampleOf <COPR> .
 
 <COPR_Station> a sosa:Platform ;
   rdfs:comment "Station at Coal Oil Point Reserve, CA (see http://www.geog.ucsb.edu/ideas/COPR.html for details)"@en ;
   rdfs:label "Coal Oil Point Reserve Wx Station"@en ;
   rdfs:seeAlso <http://www.geog.ucsb.edu/ideas/COPR.html> ;
   sosa:hosts <COPR-HMP45C-L> .
 
 <COPR-HMP45C-L> a sosa:Platform ;
   rdfs:label "HMP45C-L Temperature and Relative Humidity Probe at Coal Oil Point, UCSB, CA"@en ;
   sosa:hosts <HUMICAP-H> ;
   sosa:isHostedBy <COPR_Station> .

 <HUMICAP-H> a sosa:Sensor ;
   rdfs:label "Vaisala HUMICAP H-chip"@en ;
   sosa:isHostedBy <COPR-HMP45C-L> .

 <RelativeHumidity> a sosa:ObservableProperty ;
   rdfs:comment "Humidity is a measure of the moisture content of air."@en ;
   rdfs:label "Relative Humidity"@en .

 <MeasuringRelativeHumidity> a sosa:Procedure ;
   rdfs:comment "Instructions for measuring relative humidity"@en .
  
 <RH_avg_1_COPR_15min_201706020300PM> a sosa:Observation ;
   rdfs:comment "Relative humidity as averaged over 15min at COPR."@en ;
   rdfs:label "Relative humidity, AVG, 15min, COPR, 06.02.2017, 3:00 PM"@en ;
   sosa:madeBySensor <HUMICAP-H> ;
   sosa:hasFeatureOfInterest <COPR_Station_Location> ;
   sosa:hasSimpleResult "92.5 %"^^cdt:ucum ;
   sosa:resultTime "2017-06-02-T03:00:00-7:00"^^xsd:dateTime ;
   sosa:observedProperty <RelativeHumidity> ;
   sosa:usedProcedure <MeasuringRelativeHumidity> .
```

### B.3 134 号公寓

与该示例相应的图的 RDF 文件可在线获取（apartment-134.ttl）。

示例 10

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# The electric consumption of apartment #134 on April 15 2017 was 22.4 kWh as 
# observed by sensor #926. The result was available 12 seconds later.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:observedProperty  <apartment/134/electricConsumption> ;
  sosa:madeBySensor <sensor/926> ; 
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "22.4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:Kilowatthour ] ;
  sosa:phenomenonTime [
    rdf:type time:Interval ;
    time:hasBeginning [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-15T00:00:00+00:00"^^xsd:dateTimeStamp ] ;
    time:hasEnd [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-16T00:00:00+00:00"^^xsd:dateTimeStamp ] ] ;
  sosa:resultTime "2017-04-16T00:00:12+00:00"^^xsd:dateTimeStamp .


# Sensor #926 observes the electric consumption of apartment #134, and we know that 
# it made some observations.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> ;
  sosa:madeObservation <Observation/235714>, <Observation/235715>, <Observation/235716> .

# mobile sensor tempSensor #23 observes the temperature in its surroundings, and we know 
# that it made some observations. 

<tempSensor/23> rdf:type sosa:Sensor ;
  sosa:observes  <tempSensor/23#temperature> ;
  sosa:madeObservation <tempSensor/23/4572>, <tempSensor/23/4573>, <tempSensor/23/4574> .


# Sensor #926 observes the electric consumption of apartment #134

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> .

# This is equivalent to saying that the electric consumption of apartment #134 is 
# observed by Sensor #926

<apartment/134/electricConsumption> rdf:type sosa:ObservableProperty ;
  sosa:isObservedBy <sensor/926>  .


# Sensor #926 made observations identified by <Observation/235714> and <Observation/235715>.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:madeObservation <Observation/235714>, <Observation/235715> .

# This is equivalent to saying that these observations have been made by sensor #926.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .

<Observation/235754> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .


# the window opening state is an ActuatableProperty.
# SSN allows to explicitly say that <window/104#state> is a property of <window>

<window> rdf:type sosa:FeatureOfInterest ;
  ssn:hasProperty <window/104#state> .

<window/104#state> rdf:type sosa:ActuatableProperty ;
  sosa:isActedOnBy <actuation/188> .


# WindowCloser #987 made actuation #188
# SSN allows to explicitly say that <windowCloser/987> is designed to automatically open and close window #104.

<windowCloser/987> rdf:type sosa:Actuator ;
  sosa:madeActuation <actuation/188> ;
  ssn:forProperty <window/104#state> .


# Actuation #188 acted on the state of window #104 and returned 'true'.

<actuation/188> rdf:type sosa:Actuation ;
  sosa:actsOnProperty  <window/104#state> ;
  sosa:actuationMadeBy <windowCloser/987> ; 
  sosa:hasSimplResult true ;
  sosa:resultTime "2017-04-18T17:24:00+02:00"^^xsd:dateTimeStamp .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 apartment-134-sosa.ttl，内容如下。）

示例 11

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# The electric consumption of apartment #134 on April 15 2017 was 22.4 kWh as 
# observed by sensor #926. The result was available 12 seconds later.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:observedProperty  <apartment/134/electricConsumption> ;
  sosa:madeBySensor <sensor/926> ; 
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "22.4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:Kilowatthour ] ;
  sosa:phenomenonTime [
    rdf:type time:Interval ;
    time:hasBeginning [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-15T00:00:00+00:00"^^xsd:dateTimeStamp ] ;
    time:hasEnd [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-16T00:00:00+00:00"^^xsd:dateTimeStamp ] ] ;
  sosa:resultTime "2017-04-16T00:00:12+00:00"^^xsd:dateTimeStamp .


# Sensor #926 observes the electric consumption of apartment #134, and we know that 
# it made some observations.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> ;
  sosa:madeObservation <Observation/235714>, <Observation/235715>, <Observation/235716> .

# mobile sensor tempSensor #23 observes the temperature in its surroundings, and we know 
# that it made some observations. 

<tempSensor/23> rdf:type sosa:Sensor ;
  sosa:observes  <tempSensor/23#temperature> ;
  sosa:madeObservation <tempSensor/23/4572>, <tempSensor/23/4573>, <tempSensor/23/4574> .


# Sensor #926 observes the electric consumption of apartment #134

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> .

# This is equivalent to saying that the electric consumption of apartment #134 is 
# observed by Sensor #926

<apartment/134/electricConsumption> rdf:type sosa:ObservableProperty ;
  sosa:isObservedBy <sensor/926>  .


# Sensor #926 made observations identified by <Observation/235714> and <Observation/235715>.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:madeObservation <Observation/235714>, <Observation/235715> .

# This is equivalent to saying that these observations have been made by sensor #926.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .

<Observation/235754> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .


# the window opening state is an ActuatableProperty.

<window> rdf:type sosa:FeatureOfInterest .

<window/104#state> rdf:type sosa:ActuatableProperty ;
  sosa:isActedOnBy <actuation/188> .


# WindowCloser #987 made actuation #188

<windowCloser/987> rdf:type sosa:Actuator ;
  sosa:madeActuation <actuation/188> .


# Actuation #188 acted on the state of window #104 and returned 'true'.

<actuation/188> rdf:type sosa:Actuation ;
  sosa:actsOnProperty  <window/104#state> ;
  sosa:actuationMadeBy <windowCloser/987> ; 
  sosa:hasSimplResult true ;
  sosa:resultTime "2017-04-18T17:24:00+02:00"^^xsd:dateTimeStamp .
```

### B.4 树高测量

与该示例相应的图的 RDF 文件可在线获取（tree-height.ttl）。

示例 12

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# rangefinder #30 is a laser range finder sensor that was used 
# to observe the height of tree #124 and #125.

<rangefinder/30>        rdf:type           sosa:Sensor ;
  rdfs:label "rangefinder #30"@en ;
  rdfs:comment "rangefinder #30 is a laser range finder sensor."@en .

# rangefinder #30 made observation #1087 of the height of tree #124.

<observation/1087>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1087"@en ;
  sosa:hasFeatureOfInterest  <tree/124> ;
  sosa:observedProperty  <tree/124/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:unit qudt-unit-1-1:Meter ; 
    qudt-1-1:numericalValue "15.3"^^xsd:double ] .

# using SSN, one can explicitly link a property and its feature of interest.
 
<tree/124>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #124"@en ;
  ssn:hasProperty <tree/124#height> .

<tree/124#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #124"@en ;
  ssn:isPropertyOf <tree/124> .

# rangefinder #30 made observation #1088 of the height of tree #125.

<observation/1088>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1088"@en ;
  sosa:hasFeatureOfInterest  <tree/125> ;
  sosa:observedProperty  <tree/125/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:numericValue "23.0"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Meter ] .

# using SSN, one can explicitly link a property and its feature of interest.
 
<tree/125>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #125"@en ;
  ssn:hasProperty <tree/125#height> .

<tree/125#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #125"@en ;
  ssn:isPropertyOf <tree/124> .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 tree-height-sosa.ttl，内容如下。）

示例 13

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# rangefinder #30 is a laser range finder sensor that was used 
# to observe the height of tree #124 and #125.

<rangefinder/30>        rdf:type           sosa:Sensor ;
  rdfs:label "rangefinder #30"@en ;
  rdfs:comment "rangefinder #30 is a laser range finder sensor."@en .

# rangefinder #30 made observation #1087 of the height of tree #124.

<observation/1087>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1087"@en ;
  sosa:hasFeatureOfInterest  <tree/124> ;
  sosa:observedProperty  <tree/124/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:unit qudt-unit-1-1:Meter ; 
    qudt-1-1:numericalValue "15.3"^^xsd:double ] .

<tree/124>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #124"@en .

<tree/124#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #124"@en .

# rangefinder #30 made observation #1088 of the height of tree #125.

<observation/1088>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1088"@en ;
  sosa:hasFeatureOfInterest  <tree/125> ;
  sosa:observedProperty  <tree/125/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:numericValue "23.0"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Meter ] .

<tree/125>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #125"@en .

<tree/125#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #125"@en .
```

### B.5 地震仪

与该示例相应的图的 RDF 文件可在线获取（seismograph.ttl）。

示例 14

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# Observation #358 of seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca) measured
# a earth displacement speed of 0.000500 cm/sec at 8:23 am on April 18, 2017, Pacific
# Daylight Time.

<earth>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "earth"@en .

<VCAB-DP1-BP-40> rdf:type sosa:Sensor ;
  rdfs:label "seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca)"@en ;
  rdfs:seeAlso <https://earthquake.usgs.gov/monitoring/seismograms/153> ;
  sosa:observes <VCAB-DP1-BP-40#groundDisplacementSpeed> .

<VCAB-DP1-BP-40#location> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "location of VCAB-DP1-BP-40"@en ;
  geo:lat 35.8648067 ;
  geo:long -120.6195831 ;
  geo:alt 12.75 ;
  sosa:isSampleOf <earth> .

<VCAB-DP1-BP-40#groundDisplacementSpeed>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the ground displacement speed at location of VCAB-DP1-BP-40"@en ;
  sosa:isObservedBy <VCAB-DP1-BP-40> .

<VCAB-DP1-BP-40?t=2017-04-18T08%3A23%3A00-07%3A00> rdf:type sosa:Observation ;
  sosa:madeBySensor <VCAB-DP1-BP-40> ; 
  sosa:hasFeatureOfInterest  <VCAB-DP1-BP-40#location> ;
  sosa:observedProperty  <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "5e-4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:CentimeterPerSecond ] ;
  sosa:resultTime "2017-04-18T08:23:00-07:00"^^xsd:dateTimeStamp .

# using SSN one can explicitly state that <VCAB-DP1-BP-40#groundDisplacementSpeed> is the property of <VCAB-DP1-BP-40#location> .

<VCAB-DP1-BP-40#location> ssn:hasProperty <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 seismograph-sosa.ttl，内容如下。）

示例 15

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# Observation #358 of seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca) measured
# a earth displacement speed of 0.000500 cm/sec at 8:23 am on April 18, 2017, Pacific
# Daylight Time.

<earth>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "earth"@en .

<VCAB-DP1-BP-40> rdf:type sosa:Sensor ;
  rdfs:label "seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca)"@en ;
  rdfs:seeAlso <https://earthquake.usgs.gov/monitoring/seismograms/153> ;
  sosa:observes <VCAB-DP1-BP-40#groundDisplacementSpeed> .

<VCAB-DP1-BP-40#location> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "location of VCAB-DP1-BP-40"@en ;
  geo:lat 35.8648067 ;
  geo:long -120.6195831 ;
  geo:alt 12.75 ;
  sosa:isSampleOf <earth> .

<VCAB-DP1-BP-40#groundDisplacementSpeed>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the ground displacement speed at location of VCAB-DP1-BP-40"@en ;
  sosa:isObservedBy <VCAB-DP1-BP-40> .

<VCAB-DP1-BP-40?t=2017-04-18T08%3A23%3A00-07%3A00> rdf:type sosa:Observation ;
  sosa:madeBySensor <VCAB-DP1-BP-40> ; 
  sosa:hasFeatureOfInterest  <VCAB-DP1-BP-40#location> ;
  sosa:observedProperty  <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "5e-4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:CentimeterPerSecond ] ;
  sosa:resultTime "2017-04-18T08:23:00-07:00"^^xsd:dateTimeStamp .
```
### B.6 太阳黑子数

与该示例相应的图的 RDF 文件可在线获取（sunspots.ttl）。

示例 16

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# The result of an observation of the sunspot number is available a few minutes 
# after the phenomenon time, due to the light travel duration.

<Observation/7536> rdf:type sosa:Observation ;
  sosa:observedProperty  <Sun#sunspotNumber> ;
  sosa:hasSimpleResult 66 ;
  sosa:phenomenonTime [
    rdf:type time:Instant ;
    time:inXSDDateTimeStamp "2017-03-31T11:51:42+00:00"^^xsd:dateTimeStamp ] ;
  sosa:resultTime "2017-03-31T12:00:00+00:00"^^xsd:dateTimeStamp .
```

### B.7 风杯式风速传感器

与该示例相应的图的 RDF 文件可在线获取（spinning-cups.ttl）。

示例 17

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# movements of spinning cups on wind sensor #14 serves as proxies for the wind speed
# at the location of the wind sensor.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:observes <location/4687#windSpeed> .

# wind sensor #14 detected some movement of spinning cups, from which originated the
# observations #147 and #148.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:madeObservation <observation/147> , <observation/148> ; 
  ssn:detects <observation/147#spinningCupsMovement> , <observation/148#spinningCupsMovement> .

# observation #147 was originated by the movement of the spinning cups of sensor #14.
# the result of observations #147 and #148 is using some custom datatype that encodes the unit of measure.

<observation/147> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  ssn:wasOriginatedBy <observation/147#spinningCupsMovement> ;
  sosa:resultTime "2017-04-12T12:00:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "47 km/h"^^<speed> .

<observation/147#spinningCupsMovement> rdf:type ssn:Stimulus ;
  ssn:isProxyFor <location/4687#windSpeed> .

<observation/148> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  ssn:wasOriginatedBy <observation/148#spinningCupsMovement> ;
  sosa:resultTime "2017-04-12T12:01:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "43 km/h"^^<speed> .

<observation/148#spinningCupsMovement> rdf:type ssn:Stimulus ;
  ssn:isProxyFor <location/4687#windSpeed> .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 spinning-cups-sosa.ttl，内容如下。）

示例 18

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# movements of spinning cups on wind sensor #14 serves as proxies for the wind speed
# at the location of the wind sensor.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:observes <location/4687#windSpeed> .

# wind sensor #14 made observations #147 and #148.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:madeObservation <observation/147> , <observation/148> .

# the result of observations #147 and #148 is using some custom datatype that encodes the unit of measure.

<observation/147> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  sosa:resultTime "2017-04-12T12:00:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "47 km/h"^^<speed> .

<observation/148> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  sosa:resultTime "2017-04-12T12:01:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "43 km/h"^^<speed> .
```

### B.8 冰芯

为了刻画一个范围巨大或无法直接接触的事物，通常的观测策略是获取一个或多个样本，然后在样本上进行更便利的观测，以刻画那个更大的事物。这种意图通过 `sosa:isSampleOf` 属性来捕获。

在下面的示例中，冰芯是南极冰盖的样本，观测在冰芯上进行。

这一特性带来的一个便利副作用是：可以找到与更大事物（冰盖）相关的全部观测，进而可以在元分析中将它们汇聚起来，以刻画该事物。

与该示例相应的图的 RDF 文件可在线获取（ice-core.ttl）。

示例 19

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#>.
@base <http://example.org/data/> .


# The CO2 level observed in an ice core is 240 parts per million.
# the ice core is a sample of the polar ice sheet of Antarctica. 

<http://dbpedia.org/resource/Antarctic_ice_sheet> a sosa:FeatureOfInterest ;
  sosa:hasSample <iceCore/12>, <iceCore/13>, <iceCore/14> .

<iceCore/12> rdf:type sosa:Sample ;
  sosa:isSampleOf <http://dbpedia.org/resource/Antarctic_ice_sheet> ;
  sosa:isResultOf <WellDrilling/4578> ;
  sosa:madeBySampler <thermalDrill/2> .

  <WellDrilling/4578> a sosa:Sampling ;
    geo:lat -73.35 ; 
    geo:long 9.32 ;
    sosa:hasResult <iceCore/12> ;
    sosa:madeBySampler <thermalDrill/2> ;
    sosa:resultTime "2017-04-03T11:12:00Z"^^xsd:dateTime ;
    sosa:hasFeatureOfInterest <http://dbpedia.org/resource/Antarctic_ice_sheet> .

<iceCore/12#observation> a sosa:Observation ;
  sosa:observedProperty <iceCore/12#CO2> ;
  sosa:hasSimpleResult 240 .

# using SSN one can explicitly state that <iceCore/12#CO2> is the property of <iceCore/12> .

<iceCore/12#CO2> ssn:isPropertyOf <iceCore/12> .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 ice-core-sosa.ttl，内容如下。）

示例 20

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#>.
@base <http://example.org/data/> .


# The CO2 level observed in an ice core is 240 parts per million.
# the ice core is a sample of the polar ice sheet of Antarctica. 

<http://dbpedia.org/resource/Antarctic_ice_sheet> a sosa:FeatureOfInterest ;
  sosa:hasSample <iceCore/12>, <iceCore/13>, <iceCore/14> .

<iceCore/12> rdf:type sosa:Sample ;
  sosa:isSampleOf <http://dbpedia.org/resource/Antarctic_ice_sheet> ;
  sosa:isResultOf <WellDrilling/4578> ;
  sosa:madeBySampler <thermalDrill/2> .

  <WellDrilling/4578> a sosa:Sampling ;
    geo:lat -73.35 ; 
    geo:long 9.32 ;
    sosa:hasResult <iceCore/12> ;
    sosa:madeBySampler <thermalDrill/2> ;
    sosa:resultTime "2017-04-03T11:12:00Z"^^xsd:dateTime ;
    sosa:hasFeatureOfInterest <http://dbpedia.org/resource/Antarctic_ice_sheet> .

<iceCore/12#observation> a sosa:Observation ;
  sosa:observedProperty <iceCore/12#CO2> ;
  sosa:hasSimpleResult 240 .
```

### B.9 DHT22 描述

与该示例相应的图的 RDF 文件可在线获取（dht22.ttl）。

示例 21

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@prefix rdfp: <https://w3id.org/rdfp/>.

@base <http://example.org/data/> .


<DHT22#Procedure> a sosa:Procedure ;
  ssn:hasOutput <DHT22#output> .

<DHT22#output> a ssn:Output , rdfp:GraphDescription ;
  rdfs:comment "The output is a RDF Graph that describes both the temperature and the humidity. It can be validated by a SHACL shapes graph."@en ;
  rdfp:presentedBy [
    a rdfp:GraphDescription ;
    rdfp:validationRule <shacl_shapes_graph> ;
  ] .


<DHT22/4578> a ssn:System ;
  rdfs:comment "DHT22 sensor #4578 contains a humidity and a temperature sensor."@en ;
  rdfs:seeAlso <https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf> ;
  ssn:hasSubSystem <DHT22/4578#TemperatureSensor>, <DHT22/4578#HumiditySensor> .



<DHT22/4578#TemperatureSensor> a sosa:Sensor , ssn:System ;
  rdfs:comment "The embedded temperature sensor, a specific instance of temperature sensor."@en ;
  ssn-system:hasOperatingRange <DHT22/4578#TemperatureSensorOperatingRange> ; 
  ssn-system:hasSystemCapability <DHT22/4578#TemperatureSensorCapability> ;
  ssn:implements <DHT22#Procedure> .

<DHT22/4578#HumiditySensor> a sosa:Sensor , ssn:System ;
  rdfs:comment "The embedded humidity sensor, a specific instance of humidity sensor."@en ;
  ssn-system:hasOperatingRange <DHT22/4578#HumiditySensorOperatingRange> ;
  ssn:implements <DHT22#Procedure> .



<DHT22/4578#TemperatureSensorOperatingRange> a ssn-system:OperatingRange ;
  rdfs:comment "The conditions in which the DHT22 temperature sensor is expected to operate."@en ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> .

<DHT22/4578#HumiditySensorOperatingRange> a ssn-system:OperatingRange ;
  rdfs:comment "The conditions in which the DHT22 humidity sensor is expected to operate."@en ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> .



<NormalOperatingCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A temperature range of -40 to 80 Celsius."@en ;
  schema:minValue -40.0 ;
  schema:maxValue 80.0 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<NormalHumidityCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A relative humidity range of 5 to 85 %."@en ;
  schema:minValue 5.0 ;
  schema:maxValue 85.0 ;
  schema:unitCode qudt-unit-1-1:Percent .



<DHT22/4578#TemperatureSensorCapability> a ssn:Property , ssn-system:SystemCapability , schema:PropertyValue ;
  rdfs:comment "The capabilities of the temperature sensor in normal temperature and humidity conditions." ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> ;
  ssn-system:hasSystemProperty <DHT22/4578#TemperatureSensorAccuracy> , <DHT22/4578#TemperatureSensorSensitivity> , <DHT22/4578#TemperatureSensorRepeatability> , <DHT22/4578#TemperatureSensorFrequency> .

<DHT22/4578#TemperatureSensorAccuracy> a ssn:Property , ssn-system:Accuracy , schema:PropertyValue ;
  rdfs:comment "The accuracy of the temperature sensor is +-0.5 °C in normal temperature and humidity conditions."@en ;
  schema:minValue -0.5 ;
  schema:maxValue 0.5 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorSensitivity> a ssn:Property , ssn-system:Sensitivity , ssn-system:Resolution , schema:PropertyValue ;
  rdfs:comment "The sensitivity and resolution of the temperature sensor is 0.1 °C in normal temperature and humidity conditions."@en ;
  schema:value 0.1 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorPrecision> a ssn:Property , ssn-system:Precision , schema:PropertyValue ;
  rdfs:comment "The precision (= repeatability) of the temperature sensor is +-0.2 °C in normal temperature and humidity conditions."@en ;
  schema:minValue 0.2 ;
  schema:maxValue 0.2 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorFrequency> a ssn:Property , ssn-system:Frequency , schema:PropertyValue ;
  rdfs:comment "The smallest possible time between one observation and the next is 2 s on average."@en ;
  schema:value 2 ;
  schema:unitCode qudt-unit-1-1:Second .


<observation/1087> rdf:type sosa:Observation ;
  sosa:madeBySensor <DHT22/4578#TemperatureSensor> ;
  sosa:usedProcedure <DHT22#Procedure> ;
  ssn-system:qualityOfObservation <observation/1087#quality> ;


# one may classify the quality of observation using some class:

<observation/1087#quality> rdf:type ex:FairQuality .

# one may use some other ontology to further qualify this quality.

<observation/1087#quality>
  ex:evaluatedBy <Tom> ;
  ex:confidenceValue "6"^^xsd:integer;
  rdfs:comment """Tom gave a confidence value of 6 out of 10 on this observation."""@en .

# one may use some quantity ontology.

@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .

<observation/1087#quality> rdf:type qudt-1-1:Quantity ;
  qudt-1-1:quantityValue [
    rdf:type qudt-1-1:QuantityValue ;
    qudt-1-1:numericValue "98.4"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Percent ] .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 dht22-sosa.ttl，内容如下。）

示例 22

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@prefix rdfp: <https://w3id.org/rdfp/>.

@base <http://example.org/data/> .


<DHT22#Procedure> a sosa:Procedure .

<DHT22/4578> a sosa:Platform ;
  rdfs:comment "DHT22 sensor #4578 contains a humidity and a temperature sensor."@en ;
  rdfs:seeAlso <https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf> .


<DHT22/4578#TemperatureSensor> a sosa:Sensor ;
  sosa:isHostedBy <DHT22/4578> .
  rdfs:comment "The embedded temperature sensor, a specific instance of temperature sensor."@en .


<observation/1087> a sosa:Observation ;
  sosa:madeBySensor <DHT22/4578#TemperatureSensor> ;
  sosa:usedProcedure <DHT22#Procedure> .
```

### B.10 DHT22 部署

本示例展示如何使用一个或多个传感器测量房间内的条件（温度与湿度）。每个传感器观测其紧邻周围的条件，其数值随后被用来刻画整个房间。

在 145 号房间中，有一面墙是建筑的外墙，因此预期房间内存在温度梯度，故在不同的墙上装有两个传感器。在 245 号房间中，南墙上装有一个传感器。每个这样的位置都对应于整个房间的一个 `sosa:Sample`。墙面同时充当安装传感器的 `sosa:Platform`。

与该示例相应的图的 RDF 文件可在线获取（dht22-deployment.ttl）。

示例 23

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@base <http://example.org/data/> .


<Room145> a sosa:FeatureOfInterest ;
  rdfs:label "Room #145"@en ;
  sosa:hasSample <Room145/east> ;
  sosa:hasSample <Room145/south> .

  <Room145/east> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "East wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 1 with DHT22 temperature and humidity sensor #4578."@en ;
    sosa:hosts <PCBBoard1> .

  <Room145/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 2 with DHT22 temperature and humidity sensor #4579."@en ;
    sosa:hosts <PCBBoard2> .



<Room245> a sosa:FeatureOfInterest ;
  rdfs:label "Room #245"@en ;
  sosa:hasProperty <Room245#temperature> , <Room245#humidity> ;
  sosa:hasSample <Room245/south> .

  <Room245/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #245."@en ;
    sosa:hosts <PCBBoard3> .




<PCBBoard1> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 1"@en ;
  rdfs:comment "PCB Board 1 hosts DHT22 temperature and humidity sensor #4578 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4578> a ssn:System ;
    rdfs:label "DHT22 sensor #4578"@en ;
    sosa:isHostedBy <PCBBoard1> .


<PCBBoard2> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 2"@en ;
  rdfs:comment "PCB Board 2 hosts DHT22 temperature and humidity sensor #4579 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4579> a ssn:System ;
    rdfs:label "DHT22 sensor #4579."@en ;
    sosa:isHostedBy <PCBBoard2> .


<PCBBoard3> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 3"@en ;
  rdfs:comment "PCB Board 3 hosts DHT22 temperature and humidity sensor #4580 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4580> a ssn:System ;
    rdfs:label "DHT22 sensor #4580."@en ;
    sosa:isHostedBy <PCBBoard3> .




<Room245Deployment> a ssn:Deployment ;
  rdfs:comment "Deployment of PCB Board 3 on the south wall of room #245 for the purpose of observing the temperature and humidity of room #245."@en ;
  ssn:deployedOnPlatform <Room245/south> ;
  ssn:deployedSystem <PCBBoard3> ;
  ssn:forProperty <Room245#temperature> , <Room245#humidity> .


<Room145Deployment> a ssn:Deployment ;
  rdfs:comment "Deployment of PCB Board 1 and 2 on the east and south wall of room #145, respectively, for the purpose of observing the temperature and humidity of room #145."@en ;
  ssn:deployedOnPlatform <Room245/east> , <Room245/south> ;
  ssn:deployedSystem <PCBBoard1> , <PCBBoard2> ;
  ssn:forProperty <Room145#temperature> , <Room145#humidity> .
```

（译注：原文此处另提供了仅使用 SOSA 核心的同题示例，默认隐藏，对应的图为 dht22-deployment-sosa.ttl，内容如下。）

示例 24

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .

@base <http://example.org/data/> .


<Room145> a sosa:FeatureOfInterest ;
  rdfs:label "Room #145"@en ;
  sosa:hasSample <Room145/east> ;
  sosa:hasSample <Room145/south> .

  <Room145/east> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "East wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 1 with DHT22 temperature and humidity sensor #4578."@en ;
    sosa:hosts <PCBBoard1> .

  <Room145/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 2 with DHT22 temperature and humidity sensor #4579."@en ;
    sosa:hosts <PCBBoard2> .


<Room245> a sosa:FeatureOfInterest ;
  rdfs:label "Room #245"@en ;
  sosa:hasProperty <Room245#temperature> , <Room245#humidity> ;
  sosa:hasSample <Room245/south> .

  <Room245/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #245."@en ;
    sosa:hosts <PCBBoard3> .


<PCBBoard1> a sosa:Platform ;
  rdfs:label "PCB Board 1"@en ;
  rdfs:comment "PCB Board 1 hosts DHT22 temperature and humidity sensor #4578 permanently."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4578> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4578"@en ;
    sosa:isHostedBy <PCBBoard1> .


<PCBBoard2> a sosa:Platform ;
  rdfs:label "PCB Board 2"@en ;
  rdfs:comment "PCB Board 2 hosts DHT22 temperature and humidity sensor #4579 permanentlys."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4579> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4579."@en ;
    sosa:isHostedBy <PCBBoard2> .


<PCBBoard3> a sosa:Platform ;
  rdfs:label "PCB Board 3"@en ;
  rdfs:comment "PCB Board 3 hosts DHT22 temperature and humidity sensor #4580 permanently."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4580> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4580."@en ;
    sosa:isHostedBy <PCBBoard3> .
```

### B.11 IP68 智能传感器

本示例描述 IP68 智能传感器及其部分能力与工作范围。一个具体的 IP68 智能传感器观测空气温度及其自身电池状态。

与该示例相应的图的 RDF 文件可在线获取（dht22-deployment-sosa.ttl）。

示例 25

```
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix gr: <http://purl.org/goodrelations/v1#> .
@prefix org: <http://www.w3.org/ns/org#> .
@prefix schema: <http://schema.org/> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .
@prefix qudt-unit-1-1: <http://qudt.org/vocab/unit#> .
@prefix prov: <http://www.w3.org/ns/prov#>.
@prefix owl: <http://www.w3.org/2002/07/owl#>.
@prefix seas: <https://w3id.org/seas/>.
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#>.

@base <https://data.grandlyon.com/> .

<Organization/1> a org:Organization ;
    owl:sameAs <http://dbpedia.org/page/Metropolis_of_Lyon> .

<Air> a sosa:FeatureOfInterest ;
  rdfs:label "The air."@en .

<IP68_Outdoor_Temperature_Sensor> a owl:Class , gr:ProductOrServiceModel ;
  gr:name "IP68 Outdoor Temperature Sensor"@en ;
  rdfs:label "IP68 Outdoor Temperature Sensor"@en ;
  rdfs:subClassOf [
    owl:onProperty ssn-system:hasOperatingRange ;
    owl:hasValue <IP68_Outdoor_Temperature_Sensor#operatingRange> ] ;
  rdfs:subClassOf [
    owl:onProperty ssn-system:hasSystemCapability ;
    owl:hasValue <IP68_Outdoor_Temperature_Sensor#systemCapability> ] .

<IP68_Outdoor_Temperature_Sensor#operatingRange> a ssn-system:OperatingRange , ssn:Property ;
  ssn-system:inCondition <IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> .

<IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A temperature range of -20 to 70 Celsius."@en ;
  schema:minValue -20.0 ;
  schema:maxValue 70.0 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#systemCapability> a ssn:Property , ssn-system:SystemCapability ;
  rdfs:comment "The sensor capability in normal operating conditions."@en ;
  ssn-system:hasSystemProperty <IP68_Outdoor_Temperature_Sensor#RFSensitivity> , <IP68_Outdoor_Temperature_Sensor#TemperatureAccuracy> , <IP68_Outdoor_Temperature_Sensor#TemperatureResolution> , <IP68_Outdoor_Temperature_Sensor#BatteryAccuracy> , <IP68_Outdoor_Temperature_Sensor#BatteryResolution> ;
  ssn-system:inCondition <IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> .

<IP68_Outdoor_Temperature_Sensor#RFSensitivity> a ssn:Property , ssn-system:Sensitivity , schema:PropertyValue ;
  schema:value -137 ;
  schema:unitCode qudt-unit-1-1:DecibelReferredToOneMilliwatt .

<IP68_Outdoor_Temperature_Sensor#TemperatureAccuracy> a ssn:Property , ssn-system:Accuracy , schema:PropertyValue ;
  ssn:forProperty <Air?lat=45.75&long=4.85#temperature> ;
  schema:minValue -0.2 ;
  schema:maxValue 0.2 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#TemperatureResolution> a ssn:Property , ssn-system:Resolution , schema:PropertyValue ;
  ssn:forProperty <Air?lat=45.75&long=4.85#temperature> ;
  schema:value 0.0625 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#BatteryResolution> a ssn:Property , ssn-system:Resolution , schema:PropertyValue ;
  ssn:forProperty <Sensor/SL-T-P1#battery> ;
  schema:value 3.937e-3 ;
  schema:unitCode qudt-unit-1-1:Percent .

<Air?lat=45.75&long=4.85> a sosa:Sample ;
  rdfs:label "The air at lat 45.75 and long 4.85."@en ;
  sosa:isSampleOf <Air> ;
  ssn:hasProperty <Air?lat=45.75&long=4.85#temperature> .

<Air?lat=45.75&long=4.85#temperature> a ssn:Property , sosa:ObservableProperty ;
  ssn:isPropertyOf <Air?lat=45.75&long=4.85> .

<Sensor/SL-T-P1> a gr:ProductOrService, sosa:Sensor , seas:LoRaCommunicationDevice , <IP68_Outdoor_Temperature_Sensor> ;
    gr:hasBrand [ a gr:Brand ; gr:name "Sensing Labs"@en ] ;
    geo:alt 100.0 ;
    geo:lat 45.75 ;
    geo:lon 4.85 ;
    ssn:implements <IP68_Outdoor_Temperature_Sensor#temperatureSensingProcedure> ;
    ssn:implements <IP68_Outdoor_Temperature_Sensor#batterySensingProcedure> ;
    ssn:observes <Sensor/SL-T-P1#battery> ;
    ssn:observes <Air?lat=45.75&long=4.85#temperature> .

<Deployment/SL-T-P1/2017-06-06> a ssn:Deployment ;
  ssn:deployedSystem <Sensor/SL-T-P1> ;
  prov:startedAtTime "2017-06-06"^^xsd:date ;
  prov:wasAssociatedWith <Organization/1> ;
  ssn:deployedOnPlatform <Tree/1> .

<Observation/5872357#temperature> a sosa:Observation ;
    sosa:hasSimpleResult "64.5244681928429 Cel"^^cdt:ucum ;
    sosa:madeBySensor <Sensor/SL-T-P1> ;
    sosa:hasFeatureOfInterest <Air?lat=45.75&long=4.85> ;
    sosa:observedProperty <Air?lat=45.75&long=4.85#temperature> ;
    sosa:resultTime "2017-06-20T21:49:18+00:00"^^xsd:dateTime .

<Observation/5872357#battery> a sosa:Observation ;
    sosa:hasSimpleResult "73.2 %"^^cdt:ucum ;
    sosa:madeBySensor <Sensor/SL-T-P1> ;
    sosa:hasFeatureOfInterest <Sensor/SL-T-P1> ;
    sosa:observedProperty <Sensor/SL-T-P1#battery> ;
    sosa:resultTime "2017-06-20T21:49:18+00:00"^^xsd:dateTime .
```

### B.12 来自 O&M 的示例

观测与测量规范的 XML 实现可从 OGC [OandM] 获取，即 [OMXML]。该文档附录 C 包含大量示例。为帮助 O&M 的用户理解 SOSA/SSN，并潜在地将基于 OMXML 的服务迁移到 SOSA/SSN，提供了与 OMXML 示例相应的图的 RDF 文件（om-20.ttl）。

注意，在某些情况下，OMXML 示例所含的信息超出了 SOSA/SSN 直接支持的范围，因此这些示例使用了其他一些知名 RDF 词汇表的术语，例如 [GeoSPARQL]、[QUDT]、[owl-time] 与 [prov-o]，以及样本关系模块（见 5.2 节）。在某些情况下，它们只是近似表达 OMXML 示例的语义。这一点在 RDF 文件中内嵌的编辑性注释中标明。在少数没有知名 RDF 实现满足要求的地方，细节被省略。

## C. 致谢

编辑们认可原 W3C 语义传感器网络孵化器小组成员的重大贡献。编辑们还衷心感谢空间数据网络工作组 SSN 子组的全体成员对本文档所作的贡献。

## D. 变更历史

完整的变更日志可在 GitHub 上获取（https://github.com/w3c/sdw/commits/gh-pages/ssn）。

## 相对原始版的变更（https://www.w3.org/2005/Incubator/ssn/XGR-ssn-20110628/）

1. 原先被 SSN 导入的 DUL 本体不再导入，所有使用 DUL 术语的公理已从 SSN 中移除并归集到 DUL-SSN 对齐模块中。
2. 命名空间已改为与本次出版计划的命名空间一致。
3. 此处给出的模块化（包括核心）完全是全新的。

## 相对第一份公开工作草案的变更（http://www.w3.org/TR/2016/WD-vocab-ssn-20160531/）

1. 更正以纳入一些在 FPWD 中被无意遗漏的 SSN 术语；更正以移除 FPWD 中引入的一个被断言的 owl:Thing 子类（这两者都是移除 DUL 的副产品）。
2. 更正 FPWD 中渗入的部分 https 命名空间用法。
3. 迁移到 DUL 模块使用的新命名空间。
4. 纳入 DUL 对齐与旧 SSN（SSN-XG 的 SSN）对齐。
5. ssn:Sensor 已改为 dul:Object 的子类，而非 dul:PhysicalObject 的子类。
6. 改进了注释属性中若干排版、拼写错误与表达一致性。这些不会引起术语预期含义的任何变化。
7. 使用 Specgen 6 生成本体文档。删除了流行的 SSN 结构示意图。
8. 对象属性 ssn:isValueOf、ssn:produces 与 ssn:featureInObservation，以及 produces 的一个属性链子属性和 hasProperty 的另一个属性链子属性，都是在 FPWD 中被无意引入的。

### 相对第二份公开工作草案的变更（https://www.w3.org/TR/2017/WD-vocab-ssn-20170105/）

1. 将 meta 前缀声明改为 schema
2. 为本体实例添加 voaf:Vocabulary 类
3. 添加 dcterms:license 声明
4. 添加 vann:preferredNamespacePrefix 与 vann:preferredNamespaceUri 声明
5. 添加 SOSA 与 SSN 对齐
6. 添加 SSN/SOSA 与 O&M 的对齐
7. 在所有 rdfs:comment 中统一对所有本体术语做首字母大写
8. 解决命名不一致：将名称改为 isObservedBy/observes、madeBySensor/madeObservation
9. 使用 skos:examples 描述类/属性的示例
10. 移除历史 skos:historyNote
11. SOSA 特定变更：
    - 改进了注释属性中若干排版、拼写错误与表达一致性
    - 添加"sosa:hasResult meta:domainIncludes sosa:Actuation"与"sosa:isResultOf meta:rangeIncludes sosa:Actuation"
    - 修改 FeatureOfInterest 的定义以兼顾执行器
    - 引入 sosa:actsOnProperty 及其逆属性 sosa:isActedOnBy
    - 添加 madeBySensor 属性
    - 将 invokes 与 invokedBy 更名为 madeActuation 与 madeByActuator
    - 将 hostedBy 改为 isHostedBy
    - 向 SOSA 添加 Sampler（设备）与 Sampling（行为）
    - 添加 madeSampling 与 madeBySampler 属性
    - 将 Sample 添加到 hasResult 的值域以及 isResultOf 的定义域
    - 添加 hasSimpleResult 与 hasResult 以取代 hasValue
    - 添加 ObservableProperty 与 ActuatableProperty
    - 修改 sosa:Platform 的 rdfs:comment 与 skos:definition
    - 细化 sosa:Result
    - 将 sosa:madeByActuator 改为 sosa:actuationMadeBy
    - 为 sosa:observedProperty 添加 schema:domainIncludes sosa:Sampling
    - 为 sosa:phenomenonTime 添加 schema:rangeIncludes time:TemporalEntity 与 schema:domainIncludes sosa:Sampling
    - 将 sosa:actuationMadeBy 改为 sosa:madeByActuator
12. SSN 特定变更：
    - 改变与 SSN-XG 之 SSN 对齐的语法与排版
    - 细化 ssn:Property：sosa 中为 ObservableProperty，ssn 中为 Property，旧 SSN 的 Property 与 ssn:Property 等价
    - 导入 sosa："ssn: a owl:Ontology ; owl:imports sosa:."
    - 更新 ssn:Observation 与 ssn:Property 定义中 featureOfInterest 的前缀
    - 为若干 rdfs:comment 添加 skos:examples
    - 将 Accuracy 的子类关系从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 将 ssn:Deployment 的子类从 DeploymentRelatedProcess 改为 DeploymentRelatedProcedure
    - 将 DeploymentRelatedProcess 类改为 DeploymentRelatedProcedure
    - 将 ssn:DetectionLimit 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 弃用 ssn:Device 类
    - 将 ssn:Drift 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 修改 ssn:Drift 的 rdfs:comment 以纳入执行器
    - 将 ssn:Frequency 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 将 ssn:Latency 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 修改 ssn:Latency 的 rdfs:comment 以纳入执行器
    - 修改 ssn:MaintenanceSchedule 的 rdfs:comment 使其仅引用 System 类
    - 将 MeasurementCapability 改为 SystemCapability，并将其公理从 hasMeasurementProperty 改为 hasSystemProperty
    - 将 MeasurementProperty 改为 SystemProperty
    - 将 ssn:MeasurementRange 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty 并修改其 rdfs:comment
    - 将 Observation 类的限定属性限制从 ssn:featureOfInterest 改为 sosa:hasFeatureOfInterest，从 ssn:FeatureOfInterest 改为 sosa:FeatureOfInterest
    - 将 Observation 类的全称属性限制从 ssn:observationResult 改为 sosa:hasResult，从 ssn:SensorOutput 改为 sosa:Result
    - 将 Observation 类的全称属性限制从 ssn:observedProperty 改为 sosa:observedProperty，从 ssn:ObservedProperty 改为 sosa:ObservableProperty
    - 将 Observation 类的限定属性限制从 ssn:observedProperty 改为 sosa:observedProperty，从 ssn:ObservedProperty 改为 sosa:ObservableProperty
    - 将 Observation 类的限定属性限制从 ssn:observedBy 改为 sosa:madeBySensor，从 ssn:Sensor 改为 sosa:Sensor
    - 将 Observation 类的全称属性限制从 ssn:sensingMethodUsed 改为 sosa:usedProcedure
    - 将 Observation 类的限定属性限制从 ssn:sensingMethodUsed 改为 sosa:usedProcedure
    - 将 Observation 类的最小基数限制从 ssn:observationSamplingTime 改为 sosa:resultTime
    - 移除 ssn:ObservationValue 类
    - 修改 ssn:OperatingPowerRange 的 rdfs:comment
    - 修改 ssn:OperatingProperty 的 rdfs:comment
    - 修改 ssn:OperatingRange 的 rdfs:comment
    - 修改 ssn:Output 的 rdfs:comment
    - 修改 Platform 类的全称属性限制，移除 ssn:attachedSystem
    - 将 ssn:Precision 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 将 ssn:Process 改为 sosa:Procedure
    - 修改 ssn:Property 的 rdfs:comment
    - 将 Property 类的存在属性限制的类值域从 ssn:FeatureOfInterest 改为 sosa:FeatureOfInterest
    - 修改 ssn:Resolution 的 rdfs:comment
    - 将 ssn:Resolution 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 修改 ssn:ResponseTime 的 rdfs:comment
    - 将 ssn:ResponseTime 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 修改 ssn:Selectivity 的 rdfs:comment
    - 将 ssn:Selectivity 的子类从 ssn:MeasurementProperty 改为 ssn:SystemProperty
    - 移除 ssn:Sensing 类
    - 移除 ssn:SensingDevice 类
    - 将 Sensor 类的存在属性限制从 ssn:hasMeasurementCapability 改为 ssn:SystemCapability，从 ssn:MeasurementCapability 改为 ssn:SystemCapability
    - 将 Sensor 类关于 ssn:observes 的全称属性限制改为 sosa:observes
    - 将 Sensor 类的存在属性限制的值域类从 ssn:Sensing 改为 sosa:Procedure
    - 移除 ssn:SensorDataSheet 类
    - 移除 ssn:SensorInput 类
    - 移除 ssn:SensorOutput 类
    - 修改 ssn:Stimulus 的 rdfs:comment
    - 修改 ssn:SurvivalProperty 的 rdfs:comment
    - 修改 ssn:SurvivalRange 的 rdfs:comment
    - 修改 ssn:System 的 rdfs:comment
    - 将 System 类的全称属性限制从 ssn:onPlatform 改为 sosa:isHostedBy，从 ssn:Platform 改为 sosa:Platform
    - 为 System 类添加关于 hasSystemCapability 属性、值域为 SystemCapability 的全称属性限制
    - 修改 ssn:SystemLifetime 的 rdfs:comment
    - 为 SOSA:ActuatableProperty 添加关于 sosa:isActedOnBy 的属性限制
    - 为 sosa:Actuation 添加关于 sosa:hasFeatureOfInterest、sosa:hasResult、sosa:resultTime、sosa:usedProcedure、sosa:hasFeatureOfInterest 与 sosa:actuationMadeBy 的属性限制
    - 添加 ssn:ActuationRange 类
    - 为 sosa:Actuator 添加关于 ssn:implements、ssn:forProperty、sosa:MadeActuation 与 sosa:hasResult 的属性限制
    - 移除 ssn:DeploymentRelatedProcess
    - 为 ssn:Input 添加关于 ssn:hasInput 的属性限制
    - 为 ssn:MeasurementRange 添加属性限制
    - 为 sosa:ObservableProperty 添加关于 isObservedBy、inverseOf sosa:observedProperty 与 inverseOf ssn:isProxyFor 的属性限制
    - 为 ssn:OperatingProperty 添加属性限制
    - 为 ssn:Precision 添加属性限制
    - 为 sosa:Result 添加属性限制
    - 为 sosa:Sample 添加属性限制
    - 为 sosa:Sampler 添加属性限制
    - 为 sosa:Sampling 添加属性限制
    - 为 ssn:SystemProperty 添加属性限制
    - 为 sosa:Sensor 添加 System 子类关系
    - 为 ssn:Stimulus 添加属性限制
    - 为 ssn:SurvivalProperty 添加属性限制
    - 为 ssn:SurvivalRange 添加属性限制
    - 为 ssn:System 添加属性限制
    - 移除 attachedSystem 属性
    - 修改 ssn:deployedOnPlatform 的 rdfs:comment
    - 移除 ssn:deploymentProcessPart
    - 修改 ssn:detects 的 rdfs:comment
    - 移除 ssn:featureOfInterest 属性
    - 修改 ssn:forProperty 的 rdfs:comment 并添加 skos:example 属性
    - 修改 ssn:hasDeployment 的 rdfs:comment
    - 将 ssn:hasMeasurementCapability 更名为 ssn:hasSystemCapability 并修改其 rdf:comment
    - 将 ssn:hasMeasurementProperty 更名为 ssn:hasSystemProperty 并修改其 rdf:comment
    - 修改 ssn:hasOperatingProperty 的 rdfs:comment
    - 修改 ssn:hasSurvivalProperty 的 rdfs:comment
    - 修改 ssn:hasSurvivalRange 的 rdfs:comment
    - 修改 ssn:implementedBy 的 rdfs:comment
    - 修改 ssn:implements 的 rdfs:comment
    - 修改 ssn:inCondition 的 rdfs:comment 并添加 skos:example 属性
    - 修改 ssn:inDeployment 的 rdfs:comment 并添加 skos:example 属性
    - 移除 ssn:isProducedBy 属性
    - 修改 ssn:isPropertyOf 的 rdfs:comment
    - 修改 ssn:isProxyFor 的 rdfs:comment 并添加 skos:example 属性
    - 移除 ssn:madeObservation 属性
    - 移除 ssn:observationResult 属性
    - 移除 ssn:observationResultTime 属性
    - 移除 ssn:observationSamplingTime 属性
    - 移除 ssn:observedProperty 属性
    - 将 ssn:observes 改为 sosa:observes，移除 sosa:observes 的子属性链并将其定义为 ssn:forProperty 的子属性
    - 移除 ssn:ofFeature 属性
    - 移除 ssn:onPlatform 属性
    - 修改 ssn:qualityOfObservation 的 rdfs:comment
    - 移除 ssn:sensingMethodUsed 属性
    - 为 ssn:hasInput 添加 rdfs:comment
    - 将 sosa:Platform 的子类改为 dul:PhysicalObject
    - 移除公理 FunctionalProperty(ssn:isPropertyOf)，以兼顾 ssn:Property 的泛型建模（如 ex:Temperature）

### 相对第三份公开工作草案的变更（https://www.w3.org/TR/2017/WD-vocab-ssn-20170504/）

1. 修正图 1 中 O&M 模块的着色为规范性
2. 更新公理化一节中的各图
3. 向附录添加示例
4. 在"本文档的状态"一节添加"风险特性（at risk）"小节
5. 重组规范各节，使其包含：
    - 一个非规范性概述节，并链接到展示该节术语的示例
    - 规范性规范节
    - 将 ssn:qualityOfObservation 及与系统能力、工作范围、存活范围相关的属性移至标记为风险特性的水平本体模块 http://www.w3.org/ns/ssn/systems/
6. 在图 1 中添加新的系统能力水平模块
7. 修正 Dolce-Ultralite 对齐模块中类对齐的错误：ssn:Sensor 对 sosa:Sensor、ssn:FeatureOfInterest 对 sosa:FeatureOfInterest、sosa:Deployment 对 ssn:Deployment
8. 修正 Dolce-Ultralite 对齐模块中属性对齐的错误：ssn:usedProcedure 对 sosa:usedProcedure
9. 在 SSN/SOSA 的所有公理中统一使用 Manchester OWL 语法
10. 修正 sosa:Actuation 的 sosa:actsOnProperty 公理中的错误，即将限定基数改为最小基数
11. 修正系统能力模块中 Hash URI 与 Slash URI 用法错误
12. 将"位置"与"预报"合并为一节，并添加如何建模量值与计量单位的示例
13. 添加广泛评审节与退出准则节
14. 对调水平切分与垂直切分两节的顺序
15. 请求修正 SSN/SOSA 与 DUL 对齐的缺陷

### 相对 W3C 候选推荐标准（2017 年 7 月 11 日）的变更（https://www.w3.org/TR/2017/CR-vocab-ssn-20170711/）

1. 依据退出准则，将系统能力模块改为说明性
2. 修正"SSN 与 SOSA 的起源"一节中指向 6.1 节的错误链接
3. 添加 Coal Oil Point 保护区与 IP68 智能传感器示例
4. 修正图 6 与图 7 中的不一致，即将属性 sosa:isActedOnBy 的值域定义为 sosa:Actuation
5. 移除"风险特性"节
6. 移除"候选推荐标准退出准则"节

## E. 参考文献

### E.1 规范性参考文献

[owl-time]  
Time Ontology in OWL. Simon Cox; Chris Little. W3C. 19 October 2017. W3C Recommendation. URL: https://www.w3.org/TR/owl-time/

### E.2 说明性参考文献

[GeoSPARQL]  
GeoSPARQL - A Geographic Query Language for RDF Data. Matthew Perry; John Herring. 10 September 2012. URL: http://www.opengeospatial.org/standards/geosparql

[ISO-19109]  
Geographic information -- Rules for application schema. ISO. December 2015. URL: https://www.iso.org/standard/59193.html

[ISO-19150-2]  
Geographic information -- Ontology -- Part 2: Rules for developing ontologies in the Web Ontology Language (OWL). ISO. July 2015. URL: https://www.iso.org/standard/57466.html

[Lefrancois-et-al-2017]  
The SEAS Knowledge Model. Maxime Lefrançois; Jarmo Kalaoja; Takoua Ghariani; Antoine Zimmermann. ITEA2 12004 Smart Energy Aware Systems. 2017. Deliverable 2.2. URL: https://w3id.org/seas/SEAS-D2_2-SEAS-Knowledge-Model.pdf

[OBOE]  
OBOE: the Extensible Observation Ontology, version 1.1. Mark Schildhauer; Matthew B. Jones; Shawn Bowers; Joshua Madin; Sergeui Krivov; Deana Pennington; Ferdinando Villa; Benjamin Leinfelder; Christopher Jones; Margaret O'Brien. 2016. URL: http://dx.doi.org/10.5063/F11C1TTM

[OM-Heavy]  
An explicit OWL representation of ISO/OGC Observations and Measurements . S.J.D. Cox. CEUR: 6th International Conference on Semantic Sensor Networks. 2013. URL: http://ceur-ws.org/Vol-1063/paper1.pdf

[OM-Lite]  
Ontology for observations and sampling features, with alignments to existing models. S.J.D. Cox. Semantic Web. 2017. URL: https://content.iospress.com/articles/semantic-web/sw214

[OMXML]  
Observations and Measurements - XML Implementation. S.J.D. Cox. Open Geospatial Consortium. 2010. URL: http://portal.opengeospatial.org/files/41510

[OandM]  
Observations and Measurements (O&M). Simon Cox. Open Geospatial Consortium. 2011. URL: http://www.opengeospatial.org/standards/om

[QUDT]  
QUDT - Quantities, Units, Dimensions and Data Types Ontologies. Ralph Hodgson; Paul J. Keller; Jack Hodges; Jack Spivak. 18 March 2014. URL: http://www.qudt.org/

[Rijgersberg-et-al-2013]  
Ontology of Units of Measure and Related Concepts. Hajo Rijgersberg; Mark van Assem; Jan Top. Semantic Web journal, IOS Press. 2013. URL: http://www.semantic-web-journal.net/content/ontology-units-measure-and-related-concepts

[SDW-BP]  
Spatial Data on the Web Best Practices. Jeremy Tandy; Linda van den Brink; Payam Barnaghi. W3C. 11 May 2017. W3C Note. URL: https://www.w3.org/TR/sdw-bp/

[SSN-PROV]  
Sensor Data Provenance: SSNO and PROV-O Together at Last. Michael Compton; David Corsar; Kerry Taylor. CEUR: 7th International Conference on Semantic Sensor Networks. 2014. URL: http://ceur-ws.org/Vol-1401/paper-05.pdf

[SSNO]  
The SSN ontology of the W3C semantic sensor network incubator group. Michael Compton; Payam Barnaghi; Luis Bermudez; Raúl García-Castro; Oscar Corcho; Simon Cox; John Graybeal; Manfred Hauswirth; Cory Henson; Arthur Herzog; Vincent Huang; Krzysztof Janowicz; W. David Kelsey; Danh Le Phuoc; Laurent Lefort; Myriam Leggieri; Holger Neuhaus; Andriy Nikolov; Kevin Page; Alexandre Passant; Amit Sheth; Kerry Taylor. Web Semantics: Science, Services and Agents on the World Wide Web, 17:25-32 . December 2012. URL: http://www.sciencedirect.com/science/article/pii/S1570826812000571

[SSO-Pattern]  
The Stimulus-Sensor-Observation Ontology Design Pattern and its Integration into the Semantic Sensor Network Ontology. Krzysztof Janowicz; Michael Compton. CEUR: Proceedings of the 3rd International Workshop on Semantic Sensor Networks (SSN10). 2010. URL: http://ceur-ws.org/Vol-668/paper12.pdf

[SensorML]  
SensorML: Model and XML Encoding Standard 2.0. Mike Botts; Alex Robin. OGC. 2014. Encoding Standard, OGC 12-000. URL: http://portal.opengeospatial.org/files/55939

[owl2-syntax]  
OWL 2 Web Ontology Language Structural Specification and Functional-Style Syntax (Second Edition). Boris Motik; Peter Patel-Schneider; Bijan Parsia. W3C. 11 December 2012. W3C Recommendation. URL: https://www.w3.org/TR/owl2-syntax/

[prov-dm]  
PROV-DM: The PROV Data Model. Luc Moreau; Paolo Missier. W3C. 30 April 2013. W3C Recommendation. URL: https://www.w3.org/TR/prov-dm/

[prov-o]  
PROV-O: The PROV Ontology. Timothy Lebo; Satya Sahoo; Deborah McGuinness. W3C. 30 April 2013. W3C Recommendation. URL: https://www.w3.org/TR/prov-o/

[prov-overview]  
PROV-Overview. Paul Groth; Luc Moreau. W3C. 30 April 2013. W3C Note. URL: https://www.w3.org/TR/prov-overview/

（全文完 · 81 页）
