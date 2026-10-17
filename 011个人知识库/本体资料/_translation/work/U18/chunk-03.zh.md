===== [原文第 125 页] =====

### 10.8 模块：组织（Organizations）

表 10.49 组织模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Organizations |
| sm:moduleAbbreviation | FIBO-FND-ORG |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干定义组织、组织的特征以及不同组织类型的本体。其中包括正式组织与非正式组织、合法组织与非法组织等等。这些概念有意保持欠规范化（underspecified），以便于映射到具体的组织本体，例如正在制定中的 W3C 组织本体和正式组织本体、从 BMM 或 BPMN 视角看的组织、从记录管理（RMS）视角看的组织等。 |

#### 10.8.1 本体：组织（Organizations）

该本体定义组织及相关术语的高层概念，供其他 FIBO 本体元素使用。该本体有意保持欠规范化，以便于映射到具体的组织本体，例如正在制定中的 W3C 组织本体、从 BMM 或 BPMN 视角看的组织、从记录管理（RMS）视角看的组织等。

金融行业业务本体：基础，v1.2　117

===== [原文第 126 页] =====

[图：图 10.43 —— 组织概念，图见原文档]

表 10.50 组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Organizations Ontology |
| sm:fileAbbreviation | fibo-fnd-org-org |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/Organizations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/ |

表 10.51 组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Organization（组织） | 定义：一个由人组成的社会单位，经过系统化的结构设计和管理，以持续满足某种需要或追求集体目标。示例：可以是企业实体或政府、国际组织或非营利组织。定义来源：http://www.BusinessDictionary.com/ | 父类：AutonomousAgent |

118　金融行业业务本体：基础，v1.2

===== [原文第 127 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Organization（组织，续） | | 属性限制：∀ hasMember.AutonomousAgent（fibo-fnd-org-org-01）；属性限制：∀ hasPart.Organization（fibo-fnd-org-org-02）；属性限制：∃ has.Goal（fibo-fnd-org-org-03）；属性限制：≥ 0 hasAddress.PhysicalAddress（fibo-fnd-org-org-04） |

#### 10.8.2 本体：正式组织（Formal Organizations）

该本体定义正式组织的高层概念，供其他 FIBO 本体元素使用。该本体有意保持欠规范化，以便于映射到其他正式组织本体，例如正在制定中的 W3C 正式组织本体，或为特定业务与金融服务标准定义的其他本体。本本体中的概念扩展组织本体中的概念。

[图：图 10.44 —— 正式组织概念，图见原文档]

表 10.52 正式组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Formal Organizations Ontology |

金融行业业务本体：基础，v1.2　119

===== [原文第 128 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:fileAbbreviation | fibo-fnd-org-fm |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/FormalOrganizations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |

表 10.53 正式组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FormalOrganization（正式组织） | 定义：在某个法律司法管辖区得到承认、并具有相应权利和责任的组织。示例：例子包括公司、慈善机构、政府或教会。改编自：W3C Organization Ontology | 父类：Organization；类公理：¬ InformalOrganization；属性限制：∀ isDomiciledIn.GeopoliticalEntity（fibo-fnd-org-fm-02） |
| Group（群体） | 定义：自主实体的一个集合 | 父类：Collection；属性限制：∀ hasMember.AutonomousAgent（fibo-fnd-org-fm-01） |
| InformalOrganization（非正式组织） | 定义：未以某种方式正式设立的组织 | 父类：Organization |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isDomiciledIn（住所位于） | 定义：标识个人或组织的永久住所或主营业所。解释性注释：注意居住地（residence）不同于住所（domicile），因为个人或组织可以有许多临时居住地，但只能有一个法律住所。正式组织的住所是维持该营业机构的地址（位置），或是行使该组织治理权力之地。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012.；改编自：http://thelawdictionary.org/domicile/ | 定义域：AutonomousAgent |

120　金融行业业务本体：基础，v1.2

===== [原文第 129 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isDomiciledIn（住所位于，续） | | 值域：GeopoliticalEntity |

#### 10.8.3 本体：合法组织（Legitimate Organizations）

该本体定义合法组织与非法组织的概念，供其他 FIBO 本体元素使用。提供这些区分是为了便于对与洗钱相关的概念建模。其中定义了俱乐部等合法组织。这些概念连同正式组织与非正式组织之分，共同构成可能扮演特定角色（如持有股份、控制公司资产等）的各类组织的全域。

[图：图 10.45 —— 合法与非法组织概念，图见原文档]

表 10.54 合法组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legitimate Organizations Ontology |
| sm:fileAbbreviation | fibo-fnd-org-lg |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/LegitimateOrganizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Organizations/LegitimateOrganizations/ |

金融行业业务本体：基础，v1.2　121

===== [原文第 130 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

表 10.55 合法与非法组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Club（俱乐部） | 定义：为在其成员之间追求某种共同兴趣而组成的非正式组织 | 父类：LegitimateOrganization |
| CrimeSyndicate（犯罪集团） | 定义：为从事有组织犯罪活动之目的而组成的非正式团体 | 父类：IllegalOrganization |
| IllegalCartel（非法卡特尔） | 定义：为以某种方式操纵市场（例如串通定价）而聚集在一起的一批公司 | 父类：IllegalOrganization；属性限制：∀ hasMember.FormalOrganization（fibo-fnd-org-lg-01） |
| IllegalOrganization（非法组织） | 定义：一类专门为从事非法行为而设立、或已演变为如此的组织。解释性注释：这与是否实施非法行为无关。我们可以收窄非法组织的定义——即专门为从事非法行为而设立、或已演变为如此的组织。这涉及该组织的目的、控制该实体的各实体的目的，以及该实体可能实施的行为。（定义采纳自上述注释，为清晰起见将 Illicit 改为 Illegal。）典型情况下，洗钱实体可能实施（将会实施）合法行为，且明确为此而设立，但同时也会实施非法行为。"非法"的界定完全以法律为准，而与道德无关。 | 父类：Organization；类公理：¬ LegitimateOrganization |
| LegitimateOrganization（合法组织） | 定义：为服务于某种合法目的而存在的组织 | 父类：Organization；类公理：¬ IllegalOrganization |

122　金融行业业务本体：基础，v1.2

===== [原文第 131 页] =====

### 10.9 模块：协议（Agreements）

表 10.56 协议模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Agreements |
| sm:moduleAbbreviation | FIBO-FND-AGR |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含描述参与方之间的协议以及将这些协议形式化的合同的本体。其内容涵盖书面合同和口头合同，包括可从一方转让给另一方的合同。后者构成金融证券合同的基础。合同本体还描述合同的基本属性，如合同条款、合同当事方等，其中许多构成更专门的金融行业概念（如利息支付条款、债券发行方等）的基础。 |

#### 10.9.1 本体：协议（Agreements）

该本体定义协议的概念，供其他本体元素使用。此处定义的协议是参与方之间实际达成的协议，本本体旨在与合同本体配合参照，后者定义将这些协议形式化的实际合同。在 FIBO 各本体中，协议与合同这两个概念有意保持区分，即二者均不打算被视为对方的子类型。

金融行业业务本体：基础，v1.2　123

===== [原文第 132 页] =====

[图：图 10.46 —— 协议概念，图见原文档]

表 10.57 协议本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Agreements Ontology |
| sm:fileAbbreviation | fibo-fnd-agr-agr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Agreements/Agreements/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

124　金融行业业务本体：基础，v1.2

===== [原文第 133 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |

表 10.58 协议明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Agreement（协议） | 定义：两个或两个以上具有法律行为能力的当事方之间经协商达成且通常可依法强制执行的一致理解。解释性注释：尽管具有约束力的合同可以（而且常常）由协议产生，但协议通常记载经协商和解的相互让步，而合同则规定可接受的最低履约标准。解释性注释：协议提供界定各指名当事方之间具有法律约束力的合同之条款与条件的语言，通常进而形成合同。解释性注释：协议可以以合同或其他正式文书的形式形式化，也可以不形式化。无论哪种情形，协议都是可被称为各当事方之间的协议者，而合同则被表述为界定（且通常排他性地界定）两方之间协议者。定义来源：http://www.businessdictionary.com/definition/agreement.html | 属性限制：∃ confers.Commitment（fibo-fnd-agr-agr-02）；属性限制：= 2 hasPartyInRole.PartyInRole（fibo-fnd-agr-agr-04） |
| Commitment（承诺） | 定义：一种法律构造，表示某当事方以某种方式行事或不行事的许诺。编辑注释：某当事方行事或不行事的许诺在该当事方方面产生一项义务，并且在该承诺是向某一其他当事方做出的情形下，通常还导致该其他当事方方面存在某种相应权利。因此，义务与权利被视为该承诺（Commitment）概念的两个互逆方面。 | |
| CommitmentAtLarge（不特定承诺） | 定义：某当事方在不直接牵涉该承诺潜在受益人的情况下做出的承诺。范围注释：构成可转让证券的基础，包括可转让合同以及可能的其他协议类型，如软件许可。 | 父类：UnilateralCommitment |
| IndividualUnilateralCommitment（特定对象单方承诺） | 定义：某当事方向另一特定当事方单方面做出的承诺 | 父类：UnilateralCommitment |

金融行业业务本体：基础，v1.2　125

===== [原文第 134 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| MutualAgreement（相互协议） | 定义：两个或两个以上特定指名当事方之间的协议。任何一方的权利和义务未经事先同意不得转让给另一方。范围注释：这可能是也可能不是合同性协议——它还构成 REA 交易模型的基础，后者可能涉及也可能不涉及合同性协议，因为 REA 也用于刻画单个组织内部的交易。 | 父类：Agreement；属性限制：∃ confers.MutualCommitment（fibo-fnd-agr-agr-05） |
| MutualCommitment（相互承诺） | 定义：两个或两个以上当事方之间的承诺 | 父类：Commitment |
| UnilateralCommitment（单方承诺） | 定义：由一方做出的、不指明该承诺所指向对象的承诺 | 父类：Commitment |

#### 10.9.2 本体：合同（Contracts）

该本体定义与合同相关的概念，供其他 FIBO 本体元素使用。这些概念包括作为参与方之间协议之具体证据的书面合同，以及口头合同。合同进一步细分为双边合同和可转让合同，后者是大多数金融工具的基础。本本体还定义合同的属性，特别是合同条款和合同当事方。这些概念均构成金融服务行业中诸多概念的基础，例如利息支付条款是一种合同条款集，证券持有人是一种合同对手方。

126　金融行业业务本体：基础，v1.2
===== [原文第 135 页] =====

[图] 原文第 135 页为整页插图（图题：图 10.47 —— 合同基本概念），图见原文档

金融行业业务本体：基础，v1.2　127

===== [原文第 136 页] =====

[图：图 10.48 —— 合同当事方，图见原文档]

[图：图 10.49 —— 合同类型，图见原文档]

128　金融行业业务本体：基础，v1.2

===== [原文第 137 页] =====

[图：图 10.50 —— 合同承诺，图见原文档]

[图：图 10.51 —— 已弃用的合同条款与要素，图见原文档]

金融行业业务本体：基础，v1.2　129

===== [原文第 138 页] =====

表 10.59 合同本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Contracts Ontology |
| sm:fileAbbreviation | fibo-fnd-agr-ctr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/201760201/Agreements/Contracts/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |

表 10.60 合同明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ConditionsPrecedent（先决条件） | 定义：某项义务的先决条件。这些条件会改变该义务在另行表述状态下的内容。 | 父类：ContractualElement |
| Contract（合同） | 定义：两个或两个以上有行为能力当事方之间自愿、经审慎作出且具有法律约束力的协议。解释性注释：合同通常为书面形式，但也可以是口头的或默示的，且一般涉及雇佣、买卖或租赁。定义来源：http://www.businessdictionary.com/definition/contract.html | 父类：Agreement；属性限制：≥ 2 hasContractParty.ContractParty（fibo-fnd-agr-ctr-02）；属性限制：= 1 isAssignable.yesOrNo（fibo-fnd-agr-ctr-04）；属性限制：= 1 hasEffectiveDate.Date（fibo-fnd-agr-ctr-03）；属性限制：∃ hasContractualElement.ContractualElement（fibo-fnd-agr-ctr-12） |
| ContractCounterparty（合同对手方） | 定义：在合同将其中任一方标识为主事方的情况下，该合同的另一方。解释性注释：若合同未将任何一方标识为主事方，则全部当事方均仅被标识为合同当事方。也就是说，此处定义的对手方概念专门与主事方（principal）相对；"对手方"一词另有其他用法。 | 父类：ContractParty |

130　金融行业业务本体：基础，v1.2

===== [原文第 139 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractDocument（合同文档） | 定义：载明某书面合同正式条款与条件的书面文档，无论其为纸质或电子形式。范围注释：此处的"书面"并不一定指纸质文档，还包括合同以电子方式表达的情形，无论是正式文档的电子表示（如 PDF 形式），还是电子消息，在后一情形下，该消息须被明确赋予正式合同效力，例如由当事方之间的单独覆盖性协议予以表明。 | 父类：LegalDocument |
| ContractOriginator（合同发起方） | 定义：发起合同并在该合同中担任主事方的当事方，不论所有人或对手方为何 | 父类：ContractPrincipal |
| ContractParty（合同当事方） | 定义：合同的一方，即具有订约能力、作为合同签署方的个人或组织，并授予或让渡合同中界定的某些权利和义务 | 父类：PartyInRole |
| ContractPrincipal（合同主事方） | 定义：在合同将某一方区分为主事方的情况下，被标识为该合同主事方或第一当事方的一方。解释性注释：在法律上，主事方（principal）是在某项责任或义务中承担主要责任的一方，与背书人、保证人或担保人相对。定义来源：http://www.businessdictionary.com/definition/principal.html | 父类：ContractParty |
| ContractTermsSet（合同条款集，已弃用） | 定义：合同授予或订立时确定缔约各方权利与义务的条款与条件。范围注释：其中包括各类合同共有的通用条件，如构成协议或合同组成部分的一般与特别安排、规定、要求、规则、规范和标准，以及特定合同特有的特 | 父类：ContractualElement、Commitment；属性限制：∀ hasPart.ContractTermsSet（fibo-fnd-agr-ctr-01） |
| ContractThirdParty（合同第三方） | 定义：可能间接参与某项安排、合同、交易、诉讼或事务，但并非其主事方的人。定义来源：http://www.businessdictionary.com/definition/third-party.html | 父类：PartyInRole |
| ContractualCommitment（合同承诺） | 定义：界定缔约各方所作承诺的条款与条件，例如合同授予或订立时的权利与义务。范围注释：其中包括各类合同共有的通用条件，如构成协议或合同组成部分的一般与特别安排、规定、要求、规则、规范和标准，以及特 | 父类：Commitment、ContractualElement；属性限制：∀ hasPart.ContractualElement（fibo-fnd-agr-ctr-11） |

金融行业业务本体：基础，v1.2　131

===== [原文第 140 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractualCommitment（合同承诺，续） | 殊条件（如合同变更条件、支付条件、价格变动条款、违约金）。改编自：http://www.businessdictionary.com/definition/conditions-of-contract.html | （同上） |
| ContractualDefinition（合同定义） | 定义：在合同或其他法律文书中界定某事物的合同要素 | 父类：ContractualElement |
| ContractualElement（合同要素） | 定义：构成协议或合同之组成部分的一般与特别安排、规定、要求、规则、规范和标准。改编自：http://www.businessdictionary.com/definition/terms-and-conditions.html | |
| MutualContractualAgreement（相互合同协议，双边合同） | 定义：两个或两个以上特定指名当事方之间的合同；任何一方的权利和义务未经事先书面许可或变更合同本身，不得转让给另一方 | 父类：MutualAgreement、Contract；属性限制：≥ 2 hasContractParty.ContractParty（fibo-fnd-agr-ctr-05）；类公理：¬ UnilateralContract |
| NonBindingTerms（非约束性条款） | 定义：对发行方或持有人不具有法律约束力的合同承诺 | 父类：ContractualCommitment |
| NonBindingTermsSet（非约束性条款集，已弃用） | 定义：对发行方或持有人不具有法律约束力的条款 | 父类：ContractTermsSet |
| PromissoryNote（本票） | 定义：本票是由一方（出票人或承诺人）向另一方（收款人或被承诺人）作出的书面、经签署、无条件的无担保承诺，承诺出票人在见票时或在固定或可确定的日期支付指定款项。解释性注释：本票（如银行券或货币券）是可流通票据。定义来源：http://www.businessdictionary.com/definition/promissory-note.html | 父类：UnilateralContract、WrittenContract |
| TransferableContract（可转让合同） | 定义：一方（持有人）的权利和义务可转让给另一方的合同，受让方由此就该合同的另一方承担同样的权利和义务。解释性注释：注意，转让合同一方所有权的能力与可转让性（assignability）概念是有区别的。前一情形下合同可以自由交易；后一情形下，发生的是向第三方进行的某种法律上的权利转移，而（通常为双边的）合同的签署人并不改变。定义来源：http://www.edmcouncil.org/ | 类公理：≡ (WrittenContract ∪ (∃ confers.CommitmentAtLarge) ∪ (∃ hasCounterparty.TransferableContractHolder) ∪ (∃ hasPrincipal.ContractOriginator))（fibo-fnd-agr-ctr-13、fibo-fnd-agr-ctr-06、fibo-fnd-agr-ctr-07、fibo-fnd-agr-ctr-08） |
| TransferableContractHolder（可转让合同持有人） | 定义：持有可转让合同并在持有期间享有该合同所定权益的当事方 | 父类：ContractCounterparty |

132　金融行业业务本体：基础，v1.2

===== [原文第 141 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| UnilateralContract（单方合同） | 定义：仅一方作出明示承诺、或未经事先取得对方对等协议即承担某项履行的合同。解释性注释：在单方（单侧）合同中，一方（称为要约人，offeror）作出承诺，以换取另一方（称为受要约人，offeree）的某种行为（或不作为）。若受要约人依要约人的承诺行事，要约人即有法律义务履行合同，但受要约人不能被强制行事（或不行事），因为未曾向要约人作出任何回报承诺。受要约人履行之后，仅存在一项可强制执行的承诺，即要约人的承诺。单方合同不同于双方相互交换承诺的双边合同（Bilateral Contract）。双边合同常用于商业交易；货物买卖即是一种双边合同。定义来源：http://legal-dictionary.thefreedictionary.com/Unilateral+contract | 父类：Contract；属性限制：∀ confers.UnilateralCommitment（fibo-fnd-agr-ctr-09） |
| VerbalContract（口头合同） | 定义：因某种口头交流而存在的合同 | 父类：Contract；类公理：¬ WrittenContract |
| WrittenContract（书面合同） | 定义：由合同各方书面签署的正式合同 | 父类：Contract；属性限制：∃ isEvidencedBy.ContractDocument（fibo-fnd-agr-ctr-10） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| definesTermsFor（为……界定条款） | 定义：该合同为某事物界定条款 | 定义域：Contract |
| hasContractParty（有合同当事方） | 定义：拥有作为合同签署方的一方，该方被授予合同中界定的某些权利和义务，并按合同向对方让渡某些权利、施加某些义务 | 父属性：hasPartyInRole；定义域：Contract；值域：ContractParty |
| hasContractualElement（有合同要素） | 定义：指示构成合同之一部分的要素，如合同定义、描述承诺的条款等 | 父属性：comprises；定义域：Contract；值域：ContractualElement |
| hasCounterparty（有对手方） | 定义：标识合同的对手方 | 父属性：hasContractParty；定义域：Contract；值域：ContractCounterparty |
| hasEffectiveDate（有生效日期） | 定义：合同、关系或保单生效的日期 | 父属性：hasDate；值域：Date |
| hasGoverningJurisdiction（有管辖司法管辖区） | 定义：经所有当事方同意的、治理该合同的司法管辖区。解释性注释：在书面合同中，这一点通常会得到明确标识，例如作为"管辖法律"（Governing Law），即因合同产生的任何争议应予解决的司法管辖区。 | 父属性：isGovernedBy；定义域：Contract；值域：Jurisdiction |

金融行业业务本体：基础，v1.2　133

===== [原文第 142 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasNonBindingTerms（有非约束性条款） | 定义：指合同所包含但不被视为具有约束力的条款。解释性注释：换言之，将来违反此类条款不视为违反合同。 | 父属性：hasContractualElement；定义域：Contract；值域：NonBindingTerms |
| hasPrincipal（有主事方） | 定义：标识合同的主要或主事方 | 父属性：hasContractParty；定义域：Contract；值域：ContractPrincipal |
| hasTerms（有条款，已弃用） | 定义：标识界定和描述合同各方承诺、权利与义务的书面条款，这些条款载明共同商定的定义、计算等，并构成合同的一部分。解释性注释：这些条款通常为方便起见按定义分组（如债务偿还条款），可能等同于、也可能不等同于合同中正式的条款、节、段或其他文本构造。 | 父属性：has；定义域：Contract；值域：ContractTermsSet |
| hasThirdParty（有第三方） | 定义：标识并非合同签署方、但在合同所界定整体语境中具有某种角色的一方 | 父属性：hasPartyInRole；定义域：Contract；值域：ContractThirdParty |
| isEvidenceFor（是……的证据） | 定义：合同文档为某书面合同提供正式书证并载明其细节 | 定义域：ContractDocument；值域：WrittenContract；反向属性：isEvidencedBy |
| isEvidencedBy（由……证明） | 定义：书面合同拥有某种正式书面文档（无论纸质或电子形式），该文档证明并形式化该合同的条款与条件 | 定义域：WrittenContract；值域：ContractDocument |
| isQualifiedBy（受……限定） | 定义：指示对某项合同承诺的约束或其他细化 | 定义域：ContractualCommitment |
| supersedes（取代） | 定义：本合同所取代的一份或任何较早的合同 | 定义域：Contract；值域：Contract |
| isAssignable（可让与） | 定义：指示该合同及其项下权利能否由某一签署方让与某一其他方。解释性注释：让与（assignment，拉丁语 cessio）是在合同法和不动产法中具有相近含义的术语。两种情形下，它都涵盖一方（让与人，assignor）向另一方（受让人，assignee）转移其持有的权利。让与的具体内容确定某些附加权利和责任（或义务）。典型情形是第三方与让与人之间存在合同，而该合同实际转移给受让人。历史注释：概念和注释源自 SMER——场外衍生品（OTC Derivatives）。 | 定义域：Contract；值域：yesOrNo |

134　金融行业业务本体：基础，v1.2

===== [原文第 143 页] =====

### 10.10 模块：法律（Law）

表 10.61 法律模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Law |
| sm:moduleAbbreviation | FIBO-FND-LAW |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干定义法律概念的本体，包括宪法／章程、法律和司法管辖区。它还包括法律能力的定义，如签署能力、订约能力等。 |

#### 10.10.1 本体：法律核心（Legal Core）

该本体定义高层法律概念，供其他 FIBO 本体元素使用。这些概念包括法律和宪章，二者的表述层次均比国家或州的法律与宪法更为抽象，从而使法律既构成成文法的基础，也构成公司规章的基础；宪章既构成国家或州宪法的基础，也构成设立法人实体的组成性文书的基础。该本体还定义其中某些变体，如政府宪章和条例。其他法律类型在司法管辖区本体中作为本本体概念的扩展提供。法院（Court of Law）亦在此定义。

金融行业业务本体：基础，v1.2　135

===== [原文第 144 页] =====

[图：图 10.52 —— 法律核心概念，图见原文档]

表 10.62 法律核心本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legal Core Ontology |
| sm:fileAbbreviation | fibo-fnd-law-cor |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/LegalCore/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

136　金融行业业务本体：基础，v1.2
===== [原文第 145 页] =====

表 10.63 法律核心明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Constitution（宪法／章程） | 定义：宪章界定某个国家、州或社会团体的基本原则和法律，确定政府的权力与职责，并保障其中人民的某些权利。编辑注释：它界定了制定法律（就国家宪法而言）、规则与条例（就参与方或组织章程而言）或合同承诺的框架，以及它们具有效力的框架。定义来源：Merriam-Webster Online Dictionary | 属性限制：∀ governs.Law（fibo-fnd-law-cor-01） |
| CourtOfLaw（法院） | 定义：法院是依据成文法或普通法审理案件并作出裁决的法院。定义来源：Merriam-Webster Online Dictionary | 父类：FormalOrganization |
| GovernmentalConstitution（政府宪章） | 定义：界定政府之性质与权限范围的一组规则和原则。编辑注释：它界定了制定法律的框架以及法律具有效力的框架。解释性注释：大多数宪章试图规制国家机构之间的关系，基本上是行政、立法与司法三者之间的关系，但也规制这些分支内部各机构之间的关系。例如，行政部门可分为政府首脑、政府部门／各部、执行机构和文职／行政体系。大多数宪章还试图界定个人与国家的关系，并确立公民的基本权利。因此它是一个地区最根本的法律，其他一切法律和规则均由其层级派生；在某些地区，它实际上被称为基本法。定义来源：http://en.wikipedia.org/wiki/Constitution#Governmental_constitutions | 父类：Constitution |
| Law（法律） | 定义：由社会机构强制执行以治理行为的一套规则和准则。编辑注释：任何可能在某种语境中具有效力的法律或法律体系，包括国家法律、公司规章等。解释性注释：法律是一个没有普遍公认定义的术语。某些法律由政府制定，特别是由其立法机关制定。法律本身的形成可能受宪章（成文或不成文）及其所载权利的影响。法律以无数方式塑造政治、经济和社会，并充当人与人之间关系的社会调解者。定义来源：http://en.wikipedia.org/wiki/Law | |
| Ordinance（条例） | 定义：权威性的规则或法律；法令或命令；公共禁令或规定，如禁止过度鸣笛的市政法令。（来源：Dictionary.com） | 父类：Law |

金融行业业务本体：基础，v1.2　137

===== [原文第 146 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| constrains（约束） | 定义：强制、迫使或责成。定义来源：http://dictionary.reference.com/browse/constrains | 定义域：Law；值域：AutonomousAgent；反向属性：isConstrainedBy |
| hasInForce（有效施行有） | 定义：将某司法管辖区或情境与当前在该情境或该管辖区内有效施行的规则、条例或法律（统称"法律"）相关联 | 值域：Law；反向属性：isInForceIn |
| isConstrainedBy（受……约束） | 定义：标识迫使或责成某人以某种方式行事的政策、规则、条例、合同或其他事物 | 定义域：AutonomousAgent；值域：Law；反向属性：constrains |
| isInforceIn（在……有效） | 定义：标识某法律（包括地方法规、公司规章和国家法律）在其中具有效力的司法管辖区或类似语境 | 定义域：Law；反向属性：hasInForce |

#### 10.10.2 本体：司法管辖区（Jurisdiction）

该本体定义与司法管辖区相关的高层概念，供其他 FIBO 本体元素使用。其中包括司法管辖区的一般定义及若干基本类型，以及区分一类管辖区与另一类管辖区的各项因素。该本体还定义法律体系的基本类型，并扩展法律核心本体中的基本法律概念。

138　金融行业业务本体：基础，v1.2

===== [原文第 147 页] =====

[图] 原文第 147 页为整页插图（图题：图 10.53 —— 司法管辖区基本概念），图见原文档

金融行业业务本体：基础，v1.2　139

===== [原文第 148 页] =====

[图] 原文第 148 页为整页插图（图题：图 10.54 —— 大陆法系司法管辖区），图见原文档

140　金融行业业务本体：基础，v1.2

===== [原文第 149 页] =====

[图] 原文第 149 页为整页插图（图题：图 10.55 —— 普通法系司法管辖区），图见原文档

金融行业业务本体：基础，v1.2　141

===== [原文第 150 页] =====

[图：图 10.56 —— 成文法，图见原文档]

表 10.64 司法管辖区本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Jurisdiction Ontology |
| sm:fileAbbreviation | fibo-fnd-law-jur |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/Jurisdiction/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |

表 10.65 司法管辖区明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CivilLawJurisdiction（大陆法系司法管辖区） | 定义：大陆法系司法管辖区 | 父类：Jurisdiction；属性限制：∀ isGovernedBy.CivilLawSystem |

142　金融行业业务本体：基础，v1.2

===== [原文第 151 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CivilLawJurisdiction（大陆法系司法管辖区，续） | | 属性限制（续）：∀ isGovernedBy.CivilLawSystem（fibo-fnd-law-jur-07） |
| CivilLawSystem（大陆法系） | 定义：起源于欧洲、在晚期罗马法框架内经学理化发展的法律体系，其最显著的特征是核心原则被编纂成可援引的体系，作为法律的首要渊源。解释性注释：可与普通法系对照，后者的思想框架来自法官创立的判决法，基于"在不同场合对相似事实不同对待是不公平的"这一原则赋予先前法院裁决以先例权威（司法先例原则）。定义来源：http://en.wikipedia.org/wiki/Civil_law_(legal_system) | 父类：LegalSystem；属性限制：∃ appliesIn.CivilLawJurisdiction（fibo-fnd-law-jur-05） |
| CommonLawJurisdiction（普通法系司法管辖区） | 定义：基于普通法的司法管辖区 | 父类：Jurisdiction；属性限制：∀ isGovernedBy.CommonLawSystem（fibo-fnd-law-jur-08） |
| CommonLawSystem（普通法系） | 定义：普通法（亦称判例法或先例法）是法官通过法院及类似裁判机构的裁决发展出来的法律。解释性注释：基于普通法的管辖区同时也会设有通过成文法的立法机关。解释性注释：相比之下，大陆法（成文化／大陆性法律）立足于经立法／议会程序通过的成文法，以及／或者行政机关在议会成文法基础上颁布的条例。普通法系是一种赋予普通法以很大潜在先例效力的法律体系，其原则是：在不同场合对相似事实不同对待是不公平的。先例的总和称为普通法，它约束今后的裁决。在当事方对法律为何产生分歧的案件中，普通法法院会考察相关法院先前的先例裁决。若类似争议在过去已获解决，法院必须遵循先前裁决所用的推理（这一原则称为"遵循先例"，stare decisis）。但若法院认定当前争议与既往所有案件根本不同（称为"首例案件"，matter of first impression），法官便有权威也有义务通过创设先例来造法。此后，新裁决即成为先例，并将约束今后的法院。定义来源：http://en.wikipedia.org/wiki/Common_law | 父类：LegalSystem；属性限制：∃ appliesIn.CommonLawJurisdiction（fibo-fnd-law-jur-06） |
| Jurisdiction（司法管辖区） | 定义：可行使权力的界限或地域；解释和适用法律的权力、权利或权威。定义来源：Merriam-Webster Online Dictionary | 属性限制：∀ isGovernedBy.LegalSystem（fibo-fnd-law-jur-02）；属性限制：∃ hasReach.Location（fibo-fnd-law-jur-01） |
| LegalSystem（法律体系） | 定义：一国的法律体制，由以下要素构成：(1) 成文或口头宪章；(2) 由宪章设立的立法机关颁布的主要立法（成文法）；(3) 由主要立法授权的个人或机构制定的附属立法（规章）；(4) 法院基于传统惯例适用的习惯；(5) 民事法、普通法、罗马法或其他法典的原则或惯例。编辑注释：这是一种中介性事物（Mediating Thing），即某事物在其中具有其意义和存在的某种语境——此处即 | 属性限制：∀ appliesIn.Jurisdiction（fibo-fnd-law-jur-03）；属性限制：∀ isGovernedBy.GovernmentalConstitution（fibo-fnd-law-jur-04） |

金融行业业务本体：基础，v1.2　143

===== [原文第 152 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| LegalSystem（法律体系，续） | 法律以及法院对法律的解释。解释性注释：当代世界各法律体系一般基于三种基本体系之一：大陆法、普通法和宗教法，或其组合。但每个国家的法律体系都由其独特的历史塑造，因而包含各自的变体。定义来源：http://www.businessdictionary.com/definition/legal-system.html | （同上） |
| StatuteLaw（成文法） | 定义：由立法机关（或在绝对君主制下由立法者个人）制定的成文法律（与口头法或习惯法相对）。解释性注释：成文法可源于国家、州立法机关或地方市政当局。成文法从属于该地区更高的宪法性法律。定义来源：http://en.wikipedia.org/wiki/Statute_law | 父类：Law；属性限制：∀ isInForceIn.Jurisdiction（fibo-fnd-law-jur-09） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| appliesIn（适用于） | 定义：指示某一特定法律体系所适用的司法管辖区 | 父属性：governs；定义域：LegalSystem；值域：Jurisdiction |
| hasReach（有辐射范围） | 定义：指示司法管辖区在其中具有效力的地缘政治单位（国家、联邦省或市政区）或地理物理范围 | 定义域：Jurisdiction；值域：Location |

#### 10.10.3 本体：法律能力（Legal Capacity）

该本体定义高层法律概念，特别是与法律责任相关的概念，供其他 FIBO 本体元素使用。该本体定义由某种法律文书授予某实体的那些东西，并将其细化为若干具体的能力、责任和权力，其中每一项都构成 FIBO 在别处用于定义法律人格、行政权力等的诸多概念的基础。

144　金融行业业务本体：基础，v1.2

===== [原文第 153 页] =====

[图：图 10.57 —— 法律能力类层次结构，图见原文档]

图 10.57 给出法律能力本体中各概念的概览。后续各图就其中若干概念提供更详细的视图，重点是进一步定义这些概念的逻辑限制。

[图：图 10.58 —— 法律能力的定义，图见原文档]

图 10.58 从该能力可授予谁、谁拥有该能力以及该能力的法律依据三个方面定义法律能力。

金融行业业务本体：基础，v1.2　145

===== [原文第 154 页] =====

[图：图 10.59 —— 法定责任的定义，图见原文档]

图 10.59 将法定责任（statutory responsibility）定义为至少由一项成文法（statute law）所强制要求的事物。

146　金融行业业务本体：基础，v1.2
===== [原文第 155 页] =====

[图：图 10.60 —— 许可的定义，图见原文档]

图 10.60 给出基本许可（licensing）的概念与关系的定义。

金融行业业务本体：基础，v1.2　147

===== [原文第 156 页] =====

表 10.66 法律能力本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legal Capacity Ontology |
| sm:fileAbbreviation | fibo-fnd-law-lcap |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Law/LegalCapacity/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/ |

表 10.67 法律能力明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractualCapability（订约能力） | 定义：订立具有法律约束力的合同的能力 | 父类：LegalCapacity |
| DelegatedLegalAuthority（受授法定职权） | 定义：特定工作、职能或职位所固有的制度化法定权力，旨在使其担任者得以成功履行其职责，且该权力系通过某种正式方式授予。编辑注释：这总是伴随有对其行为或不行为的同等责任。范围注释：这具体指作出具有法律约束力之承诺的 | 父类：LegalCapacity |

148　金融行业业务本体：基础，v1.2

===== [原文第 157 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DelegatedLegalAuthority（受授法定职权，续） | 权力。 | （同上） |
| Duty（义务） | 定义：存在并被施加于某个体的某种义务 | 父类：LegalConstruct |
| LegalCapacity（法律能力） | 定义：实施某些行为或拥有某些权利的能力 | 父类：LegalConstruct |
| LegalConstruct（法律构造） | 定义：通过法律或合同的方式授予的某种东西，如权利 | 属性限制：≥ 0 isConferredOn.AutonomousAgent（fibo-fnd-law-lcap-03）；属性限制：≥ 0 isConferredBy (Contract ∪ Constitution ∪ Law)（fibo-fnd-law-lcap-01、fibo-fnd-law-lcap-04） |
| LiabilityCapacity（责任能力） | 定义：在法律上被起诉的能力 | 父类：LegalCapacity |
| LitigationCapacity（诉讼能力） | 定义：在法律上提起诉讼的法律能力 | 父类：LegalCapacity |
| License（许可） | 定义：做某事所需许可的授予。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Agreement；属性限制：∃ confers.LegalCapacity（fibo-fnd-law-lcap-05） |
| Licensee（被许可方） | 定义：被授予许可的当事方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.License)（fibo-fnd-law-lcap-07、fibo-fnd-law-lcap-08） |
| LicenseIdentifier（许可标识符） | 定义：与许可相关联的标识符 | 父类：Identifier；属性限制：= 1 identifies.License（fibo-fnd-law-lcap-06） |
| Licensor（许可方） | 定义：授予许可的当事方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.License)（fibo-fnd-law-lcap-09、fibo-fnd-law-lcap-10）；属性限制：≥ 1 licenses（fibo-fnd-law-lcap-11） |
| SignatoryCapacity（签署能力） | 定义：某自然人代表某组织或法律人签署协议的能力 | 父类：LegalCapacity |
| StatutoryResponsibility（法定责任） | 定义：某一法律体系（成文法）之下界定的义务 | 父类：Duty；属性限制：≥ 1 isMandatedBy.StatuteLaw（fibo-fnd-law-lcap-02） |

属性

金融行业业务本体：基础，v1.2　149

===== [原文第 158 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCapacity（有能力） | 定义：标识拥有实施某些行为之能力、或拥有某些权利或义务的某个体或组织 | 父属性：has；定义域：AutonomousAgent；值域：LegalCapacity；反向属性：isCapacityOf |
| isCapacityOf（是……的能力） | 定义：标识被授予某项给定法律能力的个体或组织。范围注释：这包括法律上职务特有的能力（如公司高管的能力），以及承担责任的才能或能力。 | 父属性：isConferredOn；定义域：LegalCapacity；值域：AutonomousAgent |
| isLicensedBy（受……许可监管） | 定义：指示监管某事物的监管机构 | 父属性：isGovernedBy；值域：PartyInRole；反向属性：licenses |
| licenses（向……颁发许可） | 定义：向某当事方颁发为执行某任务、提供某服务、行使某特权或从事某类业务或职业所需的许可。改编自：http://www.merriam-webster.com/dictionary/regulate | 父属性：governs；定义域：PartyInRole |

### 10.11 模块：所有权与控制（Ownership and Control）

表 10.68 所有权与控制模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Ownership and Control |
| sm:moduleAbbreviation | FIBO-FND-OAC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含定义所有权、资产与所有人之含义，以及法律上的控制（de jure）与事实上的控制（de facto）等控制类型的本体。这些概念构成所有权与控制关系层次结构，以及拥有或控制某物之含义的基础。 |

#### 10.11.1 本体：控制（Control）

该本体定义高层控制相关概念，供其他 FIBO 本体元素使用。该本体涵盖围绕控制的基本概念，并区分法律上的控制与事实上的控制，前者参照法律能力本体中的术语导出。

150　金融行业业务本体：基础，v1.2

===== [原文第 159 页] =====

[图] 原文第 159 页为整页插图（图题：图 10.61 —— 控制能力定义），图见原文档

金融行业业务本体：基础，v1.2　151

===== [原文第 160 页] =====

[图：图 10.62 —— 控制属性定义，图见原文档]

表 10.69 控制本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Control Ontology |
| sm:fileAbbreviation | fibo-fnd-oac-ctl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Control/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Control/ |

152　金融行业业务本体：基础，v1.2

===== [原文第 161 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |

表 10.70 控制明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Control（控制） | 定义：某参与方直接或间接拥有指导或主导某事物之管理与政策的权力，无论是通过持有有表决权股份、通过合同还是以其他方式 | 属性限制：≥ 1 hasPartyInControl.PartyInRole（fibo-fnd-oac-ctl-07）；属性限制：≥ 1 isInControlOfThing.ThingInRole（fibo-fnd-oac-ctl-08）；属性限制：∀ holdsDuring.DatePeriod（fibo-fnd-oac-ctl-09） |
| ControlledThing（受控事物） | 定义：在某语境中受某参与方行使某种形式控制的事物 | 父类：ThingInRole；属性限制：∃ isPlayedBy (≥ 1 isControlledBy)（fibo-fnd-oac-ctl-05、fibo-fnd-oac-ctl-06） |
| ControllingCapacity（控制能力） | 定义：直接或间接拥有指导或主导受控事物的权力 | |
| ControllingParty（控制方） | 定义：在某语境中行使某种形式控制的参与方。编辑注释：在此抽象层次上，并未定义该控制是某种程度的控制权益，还是对某实体某种程度的实际控制（声称的或计算得出的）。 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 controls)（fibo-fnd-oac-ctl-02、fibo-fnd-oac-ctl-01） |
| DeFactoControl（事实控制） | 定义：因被当作标准或官方的情形或状况而被认为成立的控制，即使其未被明确表述（或实际上未被标准化） | 父类：ControllingCapacity；类公理：¬ DeJureControl |
| DeJureControl（法律控制） | 定义：在法律中形式化、或在某种法律文书中成文化的控制 | 父类：LegalConstruct；父类：ControllingCapacity |

金融行业业务本体：基础，v1.2　153

===== [原文第 162 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DeJureControl（法律控制，续） | | 类公理：¬ DeFactoControl |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasPartyInControl（有控制方） | 定义：指示一方控制某事物的控制关系中的该参与方 | 定义域：Control；值域：ControllingParty；反向属性：isControllingPartyInRole |
| isInControlOfThing（控制某事物） | 定义：指示一方控制某事物的控制关系中的该事物 | 定义域：Control；值域：ControlledThing；反向属性：isControlledThingInRole |
| isControlledThingInRole（是角色中的受控事物） | 定义：指示该事物在其中扮演受控角色的控制语境 | 定义域：ControlledThing；值域：Control；反向属性：isInControlOfThing |
| isControllingPartyInRole（是角色中的控制方） | 定义：指示该参与方在其中扮演控制某事物之角色的控制语境 | 定义域：ControllingParty；值域：Control；反向属性：hasPartyInControl |

#### 10.11.2 本体：所有权（Ownership）

该本体定义高层所有权相关概念，供其他 FIBO 本体元素使用。其中包括所有人、资产和所有权的概念，以及它们之间的关系——据此，资产是由某个所有人拥有的某事物。

154　金融行业业务本体：基础，v1.2

===== [原文第 163 页] =====

[图：图 10.63 —— 所有权的定义，图见原文档]

[图：图 10.64 —— 所有人的定义，图见原文档]

金融行业业务本体：基础，v1.2　155

===== [原文第 164 页] =====

[图] 原文第 164 页为整页插图（图题：图 10.65 —— 资产的定义），图见原文档

156　金融行业业务本体：基础，v1.2
===== [原文第 165 页] =====

[图：图 10.66 —— 相对所有权关系，图见原文档]

表 10.71 所有权本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Ownership Ontology |
| sm:fileAbbreviation | fibo-fnd-oac-own |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Ownership/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

金融行业业务本体：基础，v1.2　157

===== [原文第 166 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |

表 10.72 所有权明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Asset（资产） | 由某参与方持有并具有某种价值的事物。 | 属性限制：= 1 hasAcquisitionDate.dateTime（fibo-fnd-oac-own-01）；属性限制：= 1 isPlayedBy（fibo-fnd-oac-own-02）；属性限制：≥ 1 isOwnedBy.Owner（fibo-fnd-oac-own-03） |
| Owner（所有人） | 处于所有权角色中的参与方；拥有某物者。被拥有之物是该参与方的资产。 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 owns)（fibo-fnd-oac-own-06、fibo-fnd-oac-own-04） |
| Ownership（所有权） | 所有权是某参与方被称为拥有某一独立事物的语境。该参与方正是由于是该事物的所有权方而被如此定义。 | 属性限制：≥ 1 hasOwningParty.PartyInRole（fibo-fnd-oac-own-05）；属性限制：∀ holdsDuring.DatePeriod（fibo-fnd-oac-own-07）；属性限制：≥ 1 hasOwnedThing.ThingInRole（fibo-fnd-oac-own-08） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasOwnedThing（有被拥有事物） | 定义：指示所有权关系中某参与方拥有某事物时的该方 | 定义域：Ownership；值域：Asset；反向属性：isOwnedThingInRole |
| hasOwningParty（有所有权方） | 定义：指示所有权关系中某参与方拥有某事物时的该事物 | 定义域：Ownership；值域：Owner；反向属性：isOwningPartyInRole |
| isOwnedBy（是……的资产） | 定义：标识拥有该资产的参与方 | 定义域：Asset；值域：Owner |
| isOwnedThingInRole（是角色中的被拥有事物） | 定义：指示该事物在其中扮演资产角色的所有权语境 | 定义域：Asset |

158　金融行业业务本体：基础，v1.2

===== [原文第 167 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isOwnedThingInRole（是角色中的被拥有事物，续） | | 值域：Ownership；反向属性：hasOwnedThing |
| isOwningPartyInRole（是角色中的所有权方） | 定义：指示该参与方在其中扮演所有人角色的所有权语境 | 定义域：Owner；值域：Ownership；反向属性：hasOwningParty |
| owns（拥有） | 定义：将（某物）作为自己所有，占有 | 定义域：IndependentParty；反向属性：isOwnedBy |

#### 10.11.3 本体：所有权与控制（OwnershipAndControl）

该本体定义高层所有权相关概念，供其他 FIBO 本体元素使用。其中包括所有人、资产和所有权的概念，以及它们之间的关系——据此，资产是由某个所有人拥有的某事物。

[图：图 10.67 —— 所有权与控制，图见原文档]

金融行业业务本体：基础，v1.2　159

===== [原文第 168 页] =====

表 10.73 所有权与控制本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | OwnershipAndControl |
| sm:fileAbbreviation | fibo-fnd-oac-oac |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/OwnershipAndControl/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/OwnershipAndControl/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.74 所有权与控制明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IndependentParty（独立参与方） | 定义：IndependentParty 的代理（Proxy） | 类公理：≡ IndependentParty |
| OwnershipAndControl（所有权与控制） | 定义：所有权与控制的交集反映某独立参与方既拥有又控制另一独立事物的独特情形。 | 类公理：≡ (Ownership ∩ Control)（fibo-fnd-oac-oac-01） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isOwnedAndControlledBy（由……拥有并控制） | 定义：某事物与拥有、影响、管理并指导它的参与方之间的关系 | 值域：IndependentParty |
| ownsAndControls（拥有并控制） | 定义：对同时被拥有之某事物进行指导和行使权威性或支配性影响。编辑注释：基本规则：若 x 控制 y 且 x 拥有 y，则 x 拥有并控制 y。SWRL 规则：`controls(?x, ?y), owns(?x, ?y) -> ownsAndControls(?x, ?y)` | 值域：IndependentParty；反向属性：isOwnedAndControlledBy |

160　金融行业业务本体：基础，v1.2

===== [原文第 169 页] =====

### 10.12 模块：会计（Accounting）

表 10.75 会计模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Accounting |
| sm:moduleAbbreviation | FIBO-FND-ACC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含通用会计概念的本体，包括债务、权益、利息等，以及货币金额。 |

#### 10.12.1 本体：会计权益（Accounting Equity）

该本体定义与权益相关的概念，供定义其他 FIBO 本体元素使用。这些概念基于与公司的权益、债务、资产和负债相关的基本会计原则。权益构成某些公司体形式之所有权的基础。

金融行业业务本体：基础，v1.2　161

===== [原文第 170 页] =====

[图] 原文第 170 页为整页插图（图题：图 10.68 —— 权益概念），图见原文档

162　金融行业业务本体：基础，v1.2

===== [原文第 171 页] =====

[图：图 10.69 —— 资本与资产，图见原文档]

表 10.76 会计权益本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Accounting Equity Ontology |
| sm:fileAbbreviation | fibo-fnd-acc-aeq |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AccountingEquity/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/AccountingEquity/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

金融行业业务本体：基础，v1.2　163

===== [原文第 172 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/；http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |

AccountingEquity 本体的内容在下文表 10.77 中定义。

表 10.77 会计权益明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Capital（资本） | 定义：金融资本，代表债务，以货币清算用于交易，由法律实体拥有。解释性注释：金融资本采取资本资产的形式，在金融市场上交易。其市场价值并非基于所投资金的历史积累，而是基于市场对其预期收入及所涉风险的看法。定义来源：http://en.wikipedia.org/wiki/Capital_(economics) | 属性限制：∀ takesForm.MonetaryAmount（fibo-fnd-acc-aeq-03） |
| CapitalSurplus（资本公积，额外实缴资本） | 定义：资本公积是公司发行股份（普通股）时超出面值（名义价值）筹集的金额。解释性注释：资本公积是经常作为资产负债表项目出现的术语，是股东权益的一个组成部分。定义来源：http://en.wikipedia.org/wiki/Additional_paid_in_capital | 父类：Equity |
| Equity（权益） | 定义：财产中所有权权益的价值，包括企业中的股东权益。定义来源：http://en.wikipedia.org/wiki/Equity | 属性限制：= 1 representsAnInterestIn.FormalOrganization（fibo-fnd-acc-aeq-02）；属性限制：∀ takesForm.MonetaryAmount（fibo-fnd-acc-aeq-01） |
| FinancialAsset（金融资产） | 定义：由一种或多种金融工具构成、被当作资产的资产 | 父类：Asset |
| IssuedEquity（已发行权益） | 定义：可从一方转让给另一方的外部持有股东权益 | 父类：StockholdersEquity |
| OwnersEquity（所有者权益） | 定义：某企业账簿上记载的在该企业中被拥有的权益 | 父类：Equity；属性限制：∃ hasPart.StockholdersEquity（fibo-fnd-acc-aeq-04）；属性限制：∃ hasPart.CapitalSurplus（fibo-fnd-acc-aeq-05） |
| RetainedEarnings（留存收益） | 定义：公司留存而非以股利分配给其所有者的那部分净收益 | 父类：Equity |

164　金融行业业务本体：基础，v1.2

===== [原文第 173 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RetainedEarnings（留存收益，续） | 解释性注释：若公司发生亏损，则该亏损被留存，并分别称为留存亏损、累计亏损或累计赤字。留存收益与留存亏损逐年累计，亏损抵减收益。定义来源：http://en.wikipedia.org/wiki/Retained_earnings | （同上） |
| StockholdersEquity（股东权益） | 定义：股东在某企业中持有的权益。解释性注释：当总资产大于总负债时，股东拥有正权益（正账面价值）。反之，当总负债大于总资产时，股东拥有负的股东权益（负账面价值，有时也称为股东亏损）。定义来源：http://en.wikipedia.org/wiki/Retained_earnings | 父类：Equity |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| representsAnInterestIn（代表在……中的权益） | 定义：权益总是代表某个企业组织中的权益。该组织、公司或企业是权益持有人凭借持有该权益而在其中拥有份额者 | 定义域：Equity |
| takesForm（采取……形式） | 定义：某笔资金依据其目的而采取的形式，如资本或权益 | |

#### 10.12.2 本体：货币金额（Currency Amount）

该本体定义与货币和金额相关的概念，供定义其他 FIBO 本体元素使用。这里有两种不同的概念与货币和金额相对应：具体的实际款项，以及以某种货币计价的某事物的货币测度。二者在量纲上相同，但"钱款金额"（money amount）定义为一笔钱，而"货币金额"（monetary amount）是一种抽象的货币测度。

此处给出的货币定义与 ISO 4217 所给的定义一致。ISO 4217 提供货币和资金名称的普遍适用的编码表示，国际上用于支持金融交易。该本体划分为两部分：(1) 描述该标准的核心概念体系（本模块）；(2) ISO4217-1-CurrencyCodes，其中包含 ISO 4217 规定的全部个体。

金融行业业务本体：基础，v1.2　165

===== [原文第 174 页] =====

[图：图 10.70 —— 货币与货币标识符的定义，图见原文档]

图 10.70 给出 ISO 4217 标准所规定的 Currency 和 CurrencyIdentifier 的完整定义。它还将 MoneyAmount 描绘为一种 QuantityValue，其基本货币单位为 Currency。

166　金融行业业务本体：基础，v1.2
===== [原文第 175 页] =====

[图：图 10.71 —— 汇率与利率的定义，图见原文档]

图 10.71 描绘利率和汇率的定义，供 FIBO 中其他领域专用概念扩展，包括但不限于各类参考利率（如美联储利率、LIBOR、EURIBOR 等）。

金融行业业务本体：基础，v1.2　167

===== [原文第 176 页] =====

[图：图 10.72 —— 价格的定义，图见原文档]

图 10.72 给出价格、货币价格和计算价格的定义，供 FIBO 中其他领域专用概念扩展，包括与证券市场估值相关的价格、金融服务的价格、与金融产品（包括但不限于证券）相关的价格等。

168　金融行业业务本体：基础，v1.2

===== [原文第 177 页] =====

[图：图 10.73 —— 货币金额与测度，图见原文档]

[图：图 10.74 —— MoneyAmount 的已弃用类定义，图见原文档]

上图 10.74 所示的名为 MoneyAmount 的概念已被弃用，由 AmountOfMoney 取代。实现者应注意，MoneyAmount 类很可能在未来的发布版本中从 FIBO 基础规范中删除。

CurrencyAmount 本体的主要元数据元素由下文表 10.78 给出。

金融行业业务本体：基础，v1.2　169

===== [原文第 178 页] =====

表 10.78 货币金额本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | CurrencyAmount.rdf |
| sm:fileAbbreviation | fibo-fnd-acc-cur |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/CurrencyAmount/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics；http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |

CurrencyAmount 本体的内容在下文表 10.79 中定义。

表 10.79 货币金额明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AmountOfMoney（钱款金额，现金） | 定义：一笔钱。解释性注释：这是实际的一笔钱，而非以货币单位计的某笔钱的测度，尽管它具有相同的基本属性（带货币单位的十进制数）。 | 父类：QuantityValue；属性限制：≥ 1 hasBaseMoneyUnit.Currency（fibo-fnd-acc-cur-03） |
| CalculatedPrice（计算价格） | 定义：由公式确定的货币价格。改编自：http://www.businessdictionary.com/definition/price.html | 父类：MonetaryPrice；属性限制：= 1 hasFormula.CalculationFormula（fibo-fnd-acc-cur-19） |
| Currency（货币） | 定义：交易价值的媒介，通过参照负责该货币的当局的地理位置来定义。定义来源：Codes for the representation of currencies and funds, ISO 4217, Seventh edition, 2008-07-15, section 3.1. | 属性限制：= 1 hasCurrencyName.string（fibo-fnd-acc-cur-06）；属性限制：= 1 hasNumericCode.string（fibo-fnd-acc-cur-07） |

170　金融行业业务本体：基础，v1.2

===== [原文第 179 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Currency（货币，续） | | 属性限制：≤ 1 hasMinorUnit.string（fibo-fnd-acc-cur-08）；属性限制：≤ 1 representsRedenomination.boolean（fibo-fnd-acc-cur-09）；属性限制：∀ isUsedBy.GeopoliticalEntity（fibo-fnd-acc-cur-05） |
| CurrencyIdentifier（货币标识符） | 定义：表示货币或资金的三字符码（trigraph）。解释性注释：货币标识符的前（最左）两个字符提供分配给该货币当局的唯一代码。只要可行，该代码源自货币当局的地理位置，如 ISO 3166 所述。标识符（字母码）的第三（最右）字符是一个指示符，最好为助记符，源自主要货币单位或资金的名称。若该货币未如 ISO 3166-1 所述与单一地理实体相关联，则使用专门分配的标识符（alpha-2 代码）来描述该货币当局。该代码由维护机构从 ISO 3166-1:1997 第 8.1.3 节规定的用户分配代码范围 XA 至 XZ 中分配。X 之后的字符在可能情况下应为源自相关地理区域名称的助记符。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：CodeElement；父类：Identifier；属性限制：= 1 hasCurrencyTag.string（fibo-fnd-acc-cur-12）；属性限制：∀ denotes.Currency（fibo-fnd-acc-cur-10）；属性限制：∀ identifies.Currency（fibo-fnd-acc-cur-11） |
| ExchangeRate（汇率） | 定义：一种货币可兑换为另一种货币的比率。示例：美元与英镑之间的汇率不同于美元与欧元之间的汇率。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014. | 父类：MonetaryMeasure、Rate；属性限制：∀ hasRateValue.decimal（fibo-fnd-acc-cur-12）；属性限制：∀ hasQuantityKind.MonetaryMeasure（fibo-fnd-acc-cur-13）；属性限制：= 1 hasBaseCurrency.Currency（fibo-fnd-acc-cur-14）；属性限制：= 1 hasDealtCurrency.Currency（fibo-fnd-acc-cur-15） |
| InterestRate（利率） | 定义：出借人就资产的使用向借款人收取的、以本金百分比表示的金额。解释性注释：利率通常按年标注，称为年百分率（APR）。借入的资产可包括现金、消费品以及车辆或建筑等大型资产。该利率由利息金额除以所借本金金额得出。利率在汇票、票据、债 | 父类：MonetaryMeasure、Rate；属性限制：∀ hasRateValue.decimal（fibo-fnd-acc-cur-17）；属性限制：∀ hasQuantityKind.MonetaryMeasure（fibo-fnd-acc-cur-16）；属性限制：∀ hasCurrency.Currency（fibo-fnd-acc-cur-18） |

金融行业业务本体：基础，v1.2　171

===== [原文第 180 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InterestRate（利率，续） | 券、信用卡以及多种消费和商业贷款上报价。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014. | （同上） |
| MonetaryAmount（货币金额） | 定义：以货币单位计的金额的测度。解释性注释：这是抽象概念，勿与一笔钱（Money Amount）相混淆。 | 父类：MonetaryMeasure；属性限制：∀ hasAmount.decimal（fibo-fnd-acc-cur-02）；属性限制：∀ hasCurrency.Currency（fibo-fnd-acc-cur-04） |
| MonetaryPrice（货币价格） | 定义：以货币金额表示的价格。解释性注释：作为转让所有权所给出的对价，价格构成商业交易的根本基础。价格可由合同固定，可留待未来日期按商定公式确定，也可在相关各方交易过程中被发现或协商确定。在商业中，价格取决于：(1) 买方愿意支付什么，(2) 卖方愿意接受什么，(3) 竞争允许收取什么。改编自：http://www.businessdictionary.com/definition/price.html；改编自：http://www.oxforddictionaries.com/definition/english/price | 父类：MonetaryAmount、Price |
| MonetaryMeasure（货币测度） | 定义：某笔钱的某种测度。解释性注释：这可以是以十进制数加货币表示的测度，也可以是参照某一其他货币金额或某笔钱（实际款项）以百分比金额表示的测度。 | 父类：Measure |
| MoneyAmount（钱款金额，已弃用） | 定义：一笔钱。已弃用：true | 父类：QuantityValue；类公理：≡ AmountOfMoney |
| PercentageMonetaryAmount（百分比货币金额） | 定义：以占某一其他金额、某名义金额或某笔具体钱款金额的百分比表示的某笔钱的测度。解释性注释：它将与其所占百分比的对象相关联。或者，在该术语的某些应用中，可能存在其所占百分比对象的枚举清单。 | 父类：MonetaryMeasure；属性限制：∀ isPercentageOf.MonetaryAmount（fibo-fnd-acc-cur-01） |
| Price（价格） | 定义：为交换其他事物而请求、预期、要求或给出的钱款、货物或服务的金额。改编自：http://www.businessdictionary.com/definition/price.html；改编自：http://www.oxforddictionaries.com/definition/english/price | 父类：QuantityValue |

172　金融行业业务本体：基础，v1.2

===== [原文第 181 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasBaseCurrency（有基准货币） | 定义：指示汇率中基准货币的谓词；该货币的一个单位代表 R 个单位的交易货币，其中 R 为汇率值 | 父属性：hasCurrency；对象属性公理（类型）：InverseFunctionalProperty；值域：Currency |
| hasBaseMoneyUnit（有基本货币单位） | 定义：钱款金额以之计价的货币 | 父属性：has；定义域：AmountOfMoney；值域：Currency |
| hasCurrency（有货币） | 定义：货币金额以之定义的货币 | 父属性：has；定义域：AmountOfMoney；值域：Currency |
| hasDealtCurrency（有交易货币） | 定义：指示汇率中交易货币的谓词；该货币的 R 个单位代表基准货币的一个单位 | 父属性：hasCurrency；值域：Currency |
| hasNotionalAmount（有名义金额） | 定义：具有以某货币金额表示的名义价值，即一个数以及该数以之计价的货币 | 父属性：has；值域：MonetaryAmount |
| hasPrice（有价格） | 定义：指示以钱款或货物金额表示的某物价值 | 父属性：has；值域：Price |
| isTenderIn（是……的流通通货） | 定义：该货币可在其中兑换货物和服务的地区或国家。解释性注释：通常也称为法定通货（legal tender），但这一定义在某些国家（如苏格兰）并不严格成立。 | 定义域：Currency；值域：GeopoliticalEntity |
| hasAmount（有金额） | 定义：总数或总量 | 父属性：hasNumericValue；值域：decimal |
| hasCurrencyName（有货币名称） | 定义：提供完整货币名称，包括变音符号 | 父属性：hasName；定义域：Currency；值域：string |
| hasCurrencyTag（有货币标记） | 定义：将一个唯一的三字符字符串与货币的标识符相关联 | 父属性：hasUniqueIdentifier；定义域：CurrencyIdentifier；值域：string |
| hasMinorUnit（有最小单位） | 定义：将货币或资金的最小单位代码与该货币或资金相关联。范围注释：有时会出现以货币最小单位表示数值的要求。此时需要了解相关货币与其最小单位之间存在的十进制关系。-0 表示该货币没有最小单位；-1、-2、-3 分别表示 10 比 1、100 比 1 和 1000 比 1 的比率。 | 定义域：Currency；值域：string |
| hasNumericCode（有数字代码） | 定义：将数字代码与货币或资金相关联 | 定义域：Currency |

金融行业业务本体：基础，v1.2　173

===== [原文第 182 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasNumericCode（有数字代码，续） | 范围注释：货币数字代码在可能情况下源自联合国国家或地区标准代码。为满足特殊要求（如 5.1.3 所述）以及就资金而言所需的额外代码，将视需要从用户分配代码范围 950 至 998 中分配。资金代码自 998 起按降序分配。 | 值域：string |
| hasRateValue（有比率值） | 定义：具有以数字表示的某比率的值（可为百分比或原始数字） | 值域：decimal |
| representsRedenomination（表示面额重定） | 定义：指示某货币已经过面额重定。范围注释：若某货币经面额重定，维护机构应为重定面额后的货币分配一个字母码和一个数字码，使其得以与该货币的原面额相区分。 | 定义域：Currency；值域：boolean |

174　金融行业业务本体：基础，v1.2
