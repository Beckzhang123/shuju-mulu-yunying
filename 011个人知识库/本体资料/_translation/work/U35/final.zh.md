# 法律本体构建的设计模式

> 原文：LKIF Core 法律领域原则化本体开发 (Hoekstra et al. 2008).pdf ｜ 来源：ceur-ws.org ｜ 原文页数：21 页

（译注：经与原 PDF 核对，本文实际内容为 Aldo Gangemi 所著 "Design patterns for legal ontology construction"（LOAIT 2008，第 65–85 页），PDF 文件名所标注的作者与主题有误，特此说明。原文各页页眉为论文题名 "Design patterns for legal ontology construction" 或作者名 "Aldo Gangemi" 及原文页码（65–85），属版式重复元素，译文不再逐页保留。）

===== [原文第 1 页] =====

法律本体构建的设计模式

Aldo Gangemi

意大利罗马，意大利国家研究委员会认知科学与技术研究所应用本体实验室（Laboratory for Applied Ontology, ISTC-CNR, Roma, Italy）

aldo.gangemi@istc.cnr.it

**摘要**：本体设计众所周知是一项困难的任务，所需要的远不止某个领域的专门知识；而法律本体设计，由于其领域的复杂性，使这些困难更甚。这或许部分归因于既有工具中糟糕的需求分析，但在预期使用的纯逻辑构造与方法，同领域专家的实际能力和思维习惯之间，也存在一条固有的鸿沟。本文提出一些基于内容本体设计模式（content ontology design patterns）的解决方案，旨在让法律本体设计者的日子好过一些。文中给出法律知识的典型任务与服务概览，引入本体设计模式的概念，并收入一个参照本体（CLO）及其相关模式的若干节选，在一个简单的法律建模案例中展示它们的效用。

**关键词**：法律知识工程、本体设计、设计模式

## 1. 引言

一批新的语义显式应用（semantically-explicit applications）正通过语义网（Semantic Web）计划及其后的努力获得发展势头。法律实践可以从中受益，例如以动态集成的语义网服务（Semantic Web Services，SWS）（Motta et al., 2003）的形式，面向公民、机构与公司。

语义显式应用的核心由所谓本体（ontologies）构成，本体是强类型的逻辑理论，将各类知识——包括物理对象与社会对象，以及法律程序、规范、角色、合同等——背后的假设形式化。本体通常用一阶语言或其片段表达，尽管通常还会加入一些典型的模态原语与元级原语，例如在 OWL(DL) 这样的描述逻辑中（McGuinness and van Harmelen (editors), 2004）。

本体可以借助多种方法论来设计（如（Grüninger et al., 1994）（Gangemi et al., 2004）），涵盖自顶向下的人工专家知识引出、自底向上的从文档中学习，以及"中间向外"的内容模式应用（这些模式从领域无关的本体中特化而来：或以自顶向下的方式引出，或从专家文档中发现的模式中习得），可称之为内容本体设计模式（Content Ontology Design Patterns，CODeP，也被称为"概念"本体

===== [原文第 2 页] =====

设计模式）（Gangemi et al., 2005）。在大规模的现实应用中，CODeP 是本体设计的核心组件。

与其他领域相比，法律领域非常复杂，因为它既涉及物理世界与社会世界的知识，又涉及典型的法律知识——后者实际上在社会世界之上创造了一个崭新的层次（Moore, 2002）。

由于法律知识对物理知识与社会知识既（一方面）自主、又（另一方面）依存，法律推理任务以一种独特的方式演化，其中包括例如基于如下 CODeP 的规范结构：要件→后果（Requirement→Consequence，若事实知识为 P，则法律知识为 Q）、义务→权利（Obligation→Right，若 A 对 B 负有义务，则 B 对 A 享有权利）、规范↔案例（Norm↔Case，若某个情境满足违反一条规范的条件，它就成为一宗法律案例）、犯罪情节（CrimeScenario，犯罪由作案人实施，并进入追诉刑事程序的司法机关的视野）等。法律专家所假定的这些 CODeP，可以通过对社会世界的其他既有模式进行特化或组合来形式化。

本文介绍法律本体的一些用例，以及一些可以特化用来支持面向这些用例的本体驱动解决方案的 CODeP。这些 CODeP 定义在 DOLCE 基础本体库（Masolo et al., 2004）（DOLCE,-）、核心法律本体（Core Legal Ontology，CLO）（Gangemi, Sagri and Tiscornia, 2004）（CLO,-）以及 JurWordNet（Sagri, 2003）之上。

第 1 节介绍法律领域中的一些本体设计/工程用例。第 2 节给出 CODeP 思想。第 3 节简要综述核心法律本体，并结合一个用例的示例勾勒出另外一些法律 CODeP。

## 2. 法律本体工程：功能与技术

在信息与通信技术（ICT）之内，本体设计依赖于（本体）工程应用，后者涉及功能的陈述及其以技术与工具的形式的实现。关于本体设计及其与内容、相关数据、形式语言、设计模式、社会实践、组织、团队及功能之间关系的综合框架，见（Gangemi et al., 2007）。一个用于描述协作式本体设计活动与数据的元模型的本体编码可在以下地址找到：http://www.loa-cnr.it/ontologies/OD/codolib.owl。

===== [原文第 3 页] =====

本体工程处理信息系统内本体的设计、管理与利用（本体应理解为强类型的逻辑理论）。本体通常与其他组件混合（hybridated）使用，以构建语义显式的应用；例如，当与下列组件联合使用时：

- 定理证明器（theorem provers），可以对本体中编码的假设集执行一致性检查，以进行逻辑验证；
- 包含推理（subsumption）与实例分类器，配合一种复杂度已知且可管理的逻辑语言（如 OWL 的 Lite 与 DL 子语言），可从分类体系推理中、并为实例与事实的分类导出自动推理（Gangemi et al., 2001；Gangemi, Sagri and Tiscornia, 2004）；
- 计算词汇表、NLP 工具与机器学习算法，法律本体能够增强从半结构化与非结构化数据中进行的信息抽取，为法学中的知识管理与发现增添一个新维度（Gilardoni et al., 2005）；
- 规划算法，本体可以辅助或自动化例如合同、规制、服务等的协商或执行（Gil et al., 2005）；
- 基于案例的推理器（case-based reasoners），本体可以在更一般的框架内形式化案例抽象，或者按照预先设计的描述对案例进行分类（Forbus et al., 2002）；
- 基于规则的引擎，可以推断事实，例如用于因果责任评估、合规性检查、冲突检测，以及一般地用于事实组合（Gangemi et al., 2001）。

本体工程技术是在为某个应用领域定义的"通用用例"（generic use cases）语境中加以运用的。在法律领域中可以借助语义显式应用来实施或辅助的主要用例类型（图 1）概述如下。

**主体间共识与意义协商（Intersubjective agreement and meaning negotiation）**

定义：就某个法律术语、法律文本单元等的预期意义达成共识（或发现分歧）的任务。

途径：把参与各方各自假定的（部分）预期意义形式化地编码。

问题：鉴于法学中达成共识的传统实践，这一任务通常被视为侵扰性的（intrusive），且可能需要一种思维方式的转变才能获得些许重视。尽管如此，对法律文本预期意义的编码是此处所列所有其他任务的前提。这一观察看似悖谬，因为倘若我们不能把法律意义的形式编码视为一种具有法律效力的解释，那么所有其他任务便都建立在一套任意的（最坏情形）或脆弱的（最好情形）假设之上。鉴于法律本体的现状，大多数任务的开展都假定该形式编码具有法律效力，因而所提供的结果只能被视为供法律从业者或公民使用的启发式手段。

===== [原文第 4 页] =====

**知识抽取（Knowledge extraction）**

定义：从数据库、文档或语料库中抽取概念、关系、命名实体与复杂知识模式的过程。

途径：数据挖掘与文本挖掘、机器学习以及能够从语料库中抽取语言对象的 NLP 算法，外加将这些语言对象匹配到语义对象的半自动化方法。

问题：这一任务高度渐进（incremental），因为各种途径需要一个训练阶段或大规模的数据录入过程，这样抽取出的知识才能用来构建一个模式库，进而改进后续的抽取过程。在超大语料库上（出于统计原因），或在界定良好、可能半结构化的语料库与任务上，可以取得最佳结果；例如，法律起草中发现的典型表达可用来在由同质文本构成的语料库中形式化期待模式（expectation patterns）（Basili et al., 2005）。

**合规性检查（Conformity checking）**

定义：旨在核验某个社会情境（以某种方式已知其符合法律规制）是否满足某个法律描述（规范、原则、法规等）的任务。在推广情形下，已经因某种原因而具有法律意义的情境（例如一宗犯罪情境）也可以对照更进一步的法律描述（例如上诉审判决程序）进行合规性检查。

途径：对社会情境或法律情境以及法律规制的表示；用于对情境进行聚类/分类/抽象的推理器。

问题：推理方面：目前支持 OWL 的语义网引擎所提供的典型推理（McGuinness and van Harmelen (editors), 2004）（例如 FaCT++（Horrocks,））仅包括概念包含与实例分类。表达力同样受限，以至于例如事实分类（也称物化，materialization）只由部分引擎执行（例如 Pellet（Sirin et al., 2007））。此外，

===== [原文第 5 页] =====

除非添加额外的规则引擎，事实之间的组合无法被推断（支持事实组合的规则语言扩展由另外一些语言提供：SWRL（Horrocks et al., 2005）、SPARQL（Prud'hommeaux et al., 2005）、F-Logic（Hustadt et al., 2004），以及它们的相关实现，例如 KAON2（Hustadt et al., 2004））。再者，情境的聚类与抽象需要不同的推理器，例如归纳引擎（Basili et al., 2005）与基于案例的推理器（Forbus et al., 2002）。最后，在对情境仅有部分知识的推广情形下，还应当支持近似推理（Domingos and Richardson, 2004）。

表示方面：一种既能表示情境、又能表示来自某个法律描述的约束的同质语言是极其可取的，否则将需要某种高阶逻辑来表达"情境之上的约束的约束再约束"等等。（Gangemi, Sagri and Tiscornia, 2004）中的提案（在随后几节中简要综述）展示了一条可行途径：在同一个经过划分的一阶量化域中表示约束与实例数据。

**法律咨询（Legal advice）**

定义：考察法律案例与常识情境之间关系的活动。

途径：包含/实例化分类，或基于案例的推理。

问题：在大规模应用中，法律咨询涉及因果性与责任评估、开放结构概念（open-textured concepts）、解释学方面等关键难题，这些难题仍在从本体论视角加以研究。法律本体设计的一个典型范围是仅编码用于术语澄清的弱约束。法律咨询需要的远不止于此。

**规范比较（Norm comparison）**

定义：不同规范之间的匹配。规范比较包括如下任务：(i) 关于同一情境类型的诸规范之间规范冲突的检查与处理；(ii) 从已知语料库中发现某条规范与其他规范之间的隐含关系。

途径：近似分类算法（i–ii），包括在大规模语料库上的法律文本标注与分类（ii）。（Gangemi, Sagri and Tiscornia, 2004）与（Gangemi et al., 2001）给出了在对有限规范集进行一阶编码后，对规范动态与冲突进行分类的更简单途径。

问题：在大陆法系（Civil Law）语料库中，任务 (ii) 有时与在普通法系（Common Law）语料库中同样重要，原因在于法律条文的层积——新的法律并不显式废除、甚至不提及旧的法律（例如

===== [原文第 6 页] =====

意大利的情形）。在普通法系中，隐含关系更容易被发现，因为案例抽象总是明确参照某个案例；而在大陆法系中，隐含关系显现在纯粹的规范性层面上。

**规范改述（Norm rephrasing）**

定义：以不同措辞表达规范内容，可以是译入另一种自然语言，也可以是在同一种自然语言内换用另一种形式，例如出于普及化之目的。

途径：不同语言之间的翻译需要预先进行术语间的映射，如 LOIS 项目中面向 EuroWordNet 的工作（Peters et al., 2006），基于统计 NLP 技术的分类，以及为使内容模式与语言模式紧密匹配而进行的包含分类。

**合同管理与执行（Contract management and execution）**

定义：在管理合同协商与订立、以及跟踪合同执行等任务中为各方提供协助的服务。

途径：合同内容的语义规约，用于管理各方约束与偏好匹配的算法，以及用于生成各方可以承担的最优义务的规划算法（Gil et al., 2005）。

**（信息）服务匹配与组合（(Information) service matchmaking and composition）**

定义：对服务描述施行的操作，例如核验所提供的服务是否与所请求的服务相匹配，或者编排两个服务以获得一个更复杂的服务。

途径：在法律领域，这些任务需要参照服务执行中所涉及的法律知识来给出服务的语义规约，并且需要适当的推理器与规划器。

===== [原文第 7 页] =====

[图 1：面向法律信息的本体驱动任务及相关技术的分类体系，图见原文档]

## 3. 内容本体设计模式

法律领域中的语义显式应用向我们提出概念分析与集成问题，这些问题的解决需要经过适当设计的法律形式本体。部分设计问题可以通过为某个应用领域创建或抽取"概念本体设计模式"（Conceptual Ontology Design Patterns，CODeP）来简化（Gangemi, Sagri and Tiscornia, 2004）（Gangemi et al., 2004）。此处给出 CODeP 的一个直观刻画：

- CODeP 是一个用来表示——并可能解决——某个建模问题的模板。例如，一个 Norm↔Case CODeP（图 3）便于在那些要求对约束进行具体化（reification）的逻辑语言中建模法律规范与案例（以及它们的组件与依赖关系）。例如在 OWL(DL) 中，元数（arity）=2 的关系是不允许的，因此 OWL(DL) 建模要求对这类关系进行具体

===== [原文第 8 页] =====

化。一个用于具体化的词汇表已在"描述与情境"（Descriptions and Situations）本体中设计（图 4 中的"ExtendedDnS"，见下文），该词汇表在 Norm↔Case 模式中得到特化。

- CODeP 从某个参照本体中"抽取"出一个连通片段，该片段构成它的"背景"（background）。例如，一条由两个关系和三个类组成的连通路径（A(x) ∋ B(y) ∋ C(z) ∋ R(x,y) ∋ S(y,z)）可以因其在一个领域中的相关性而作为某个本体 O 的一个子理论被抽取出来。因此，CODeP 活在某个参照本体之中，后者为它提供分类体系的与公理的语境。例如，在 Norm↔Case CODeP 中，一条基础性的区分复用自 DOLCE（Masolo et al., 2004），而诸关系的基数则由核心法律本体（CLO，（Gangemi, Sagri and Tiscornia, 2004）（CLO,-））提供。DOLCE 与 CLO 共同构成该 CODeP 的参照本体。

- 模式的映射与组合需要参照本体，以便核验组合的一致性，或比较待映射的公理集。对 CODeP 的操作依赖于对参照本体的操作。不过，对模式使用者而言，这些操作应当（几乎）是不可见的。

- 一个 CODeP 可以用任何一种本体表示语言来表示（取决于其参照本体），但其直观且紧凑的可视化是一项本质要求。它需要一个关键规模（critical size），使其图示在美学上可以接受、且易于记忆。例如，Norm↔Case CODeP 只包含八个类，类之间有若干系统化的关系：这使它致密而可驾驭。

- 一个 CODeP 可以成为某个偏序（partial order）中的一个元素，该偏序关系要求模式中至少有一个类或关系被特化。通过特化或泛化部分元素（类或关系），可以构造出 CODeP 的层次结构。例如，（某个对象在某个事件中的）参与模式可以被特化为（某个行动者在某项具有公共重要性的社会活动中的）"参与公共事业"模式。

- 一个 CODeP 应当配有直观的示例，并且应当把握住一个领域中相关的、"核心"的概念。无论一个 CODeP 是在何种一般性层面上被提炼出来的，它都必须包含那些核心概念与最佳实践——它们"使理性思考运转起来"，针对一位给定领域中的专家面对一项给定任务而言。
===== [原文第 9 页] =====

- 一个 CODeP 常常可以从领域专家使用的非正式或简化了的图式（schemata）出发来构建，辅以其他可复用的 CODeP 或参照本体的支持，以及一套领域本体分析方法论。通常，专家会自发地开发图式来改进其业务、存储相关诀窍（know-how）。这些图式可以用适当的方法加以再工程化（如（Gangemi et al., 2004））。

- 一个 CODeP 可以与数据库模式（database schema）相似，但模式是相对于某个参照本体而定义的，并且具有一种与系统设计无关的一般品格。在这个意义上，它更接近所谓数据建模模式（data modelling patterns）（Hay, 1996），但 CODeP 应当被语境化于一个参照本体之中，这使它——至少在原则上——比数据建模模式更具互操作性。

[图 2：CODeP 注释模式，图见原文档]

概念本体设计模式（CODeP）是在语义网上工程化本体内容的一种资源与设计方法。一个模板（图 2，OWL 版本亦见（CODeP,））可用来把 CODeP 作为参照本体的子理论加以注释，以便在预格式化的文档中共享它们，并对它们进行适当的描述、可视化与操作。

CODeP 模板由以下槽（slot）组成：

- 两个槽用于通用用例与局部用例，其中包括对情境、问题以及约束/需求的描述。

===== [原文第 10 页] =====

- 两个槽用于所涉逻辑，以及作为模式背景使用的参照本体。

- 两个槽用于——若有——特化自的模式与组合所用的模式（通过继承与逆向继承，可以得到特化模式与扩展模式的闭包）。

- 两个槽用于编码案例空间的极大关系（maximal relation）及其预期公理化：此处假定一种带元级的完整一阶逻辑，但该槽可以为空，而不影响 CODeP 框架的功能。

- 两个槽用于途径的解释及其在所选逻辑中的编码。

- 最后一个槽用于以视觉方式重现该途径的类图（class diagram）。

该模板可以轻易地编码为 XSD，或编码入更丰富的框架，例如语义网服务（如 Motta et al. 2003）或知识内容对象（Behrendt et al. 2005），以便在语义网技术之内获得最优利用。

CODeP 还可以用来生成直观而友好的用户界面（UI），后者可以只向用户呈现相关的模式图示，避免当前对中等至大型本体进行可视化时所呈现的那种笨拙纠缠的图。

CODeP 对语义网之上本体生命周期（ontology lifecycle）的优势是直接的：首先，模式使本体设计对知识工程师与领域专家都变得更容易（想象一下有一份预构建的、形式上一致的组件菜单，并主动向建模者推荐）；其次，模式化的设计使本体映射（ontology mapping）——本体工程中或许最困难的问题——变得更加容易。例如，本文给出的"时间索引参与"若要被最优地表示并适配到某个用例，需要不凡的知识工程能力：一个置于适当本体管理工具之中的 CODeP 可以极大地便利此类表示。

本文引入的 CODeP 示例及相关框架与方法，已经在若干行政、商业与工业项目中应用了两年（其中一些甚至更早），例如渔业信息系统（Gangemi et al., 2004）、保险业 CRM、生物医学

===== [原文第 11 页] =====

本体集成（Gangemi et al., 2004）、银行反洗钱系统（Gangemi et al., 2001）、信息系统的服务级别协议、生物分子本体学习（Ciaramita et al 2005）、法律规范形式化（Gangemi, Sagri and Tiscornia, 2004）（Sagri et al., 2004）。

当前工作聚焦于构建一个在语义网上辅助 CODeP 的开发、讨论、检索与交换的工具，并为 CODeP 的操作与推理建立模型论与操作性基础。特别是，要让 CODeP 真正成为本体生命周期中的优势，下列功能应当可用：

- CODeP 的归类（categorization），或依据它们所支持的用例，或依据它们所编码的概念。

- 模式匹配算法，用于检索最契合一组需求的 CODeP，例如来自一份自然语言规约或一份本体草稿。

- 对 CODeP 特化与组合的支持。当 CODeP p2 中至少有一个类或属性分别是 p1 中某个类或属性的子类或子属性，而 CODeP 的其余部分保持同一时，称 p2 特化（specializes）p1。当 p2 包含 p1 并额外加入某些别的类、属性或公理时，称 CODeP p2 扩展（expands）p1。当 p3 同时包含 p1 与 p2 时，称 CODeP p3 组合（composes）p1 与 p2。这些操作的形式语义由诸模式底层的（参照）本体保证。注意，CODeP 与（Clark et al., 2000）中的"知识模式"不同——后者被刻画为在签名变换（signature transformation）下不变——CODeP 被预期在签名变换下向下保守（downward conservative），意思是：当模式被特化、扩展或组合时，模式语义是保持结构的，但这种保守性只在向下的分类体系方向上成立。相反，逻辑的本体设计模式在签名变换下向上与向下都是保守的。

- CODeP 的接口化，用于可视化、讨论与知识库创建。

- 一组丰富的元数据，用于应用之内 CODeP 的操作与利用。

===== [原文第 12 页] =====

## 4. 核心法律本体及其相关模式

对一种扩展的法律实体类型学的需要正变得紧迫，甚至来自传统的"自底向上"进路。例如，应当研究把基于案例的推理与一个"第一性原理"本体相配对，以便表示推理所使用的两类结构：从案例中的抽象，与对约束集（如规范）的满足（Forbus et al., 2002）。

粒度（granularity）层次也是开发形式本体的一个核心问题，特别是因为一种去中心化的本体架构同样正在浮现：如何比较/集成/变换两个关于相近领域、但词汇表与公理中编码的细节不同的本体？

核心法律本体（Core Legal Ontology，CLO）（Gangemi, Sagri and Tiscornia, 2004）（CLO,-）开发于 DOLCE（Masolo et al., 2004）与"描述与情境"（Descriptions and Situations）（Gangemi and Mika, 2003）（Masolo et al., 2004）本体之上、处于 DOLCE+ 库（DOLCE,-）之内（图 3）。CLO 使得在法律领域中表示第一性原理（借助丰富的公理化）与粒度（借助其具体化词汇表与公理）成为可能。

[图 3：CLO 依赖于其他本体：DOLCE、ExtendedDnS、InformationObjects、时间与空间关系等。Norm↔Case CODeP 是 CoreLegal（CLO）模块内的一个组件，图见原文档]

CLO 作为 DOLCE+ 之插件的两大支柱是：分层（stratification）与具体化（reification）。

基于分层原理，CLO 为法律领域中异质的实体提供类型与关系，无论它们关乎物理世界、认知世界、社会世界，还是严格意义上的法律世界（参见（Moore,

===== [原文第 13 页] =====

2002）（Gangemi, Sagri and Tiscornia, 2004））。按照分层，来自不同层次的实体可以在时空上同位，却彼此完全不同并且（相互地或单向地）依存。例如，一个物理的人作为生物有机体属于物理世界，但该有机体的属性不足以刻画其为一个社会的人；而一个社会的人的属性又不足以刻画其为一个法律上的人。显然，这些属性之间存在依赖，但若把每一层的属性简单地加总到同一个实体之上，本体设计者可能得到不合意的结果，例如：由于一个人的法律存在（法律层）在其法律效果消失之前一直延续，将可能推断出该有机体（物理层）在死后还能"行动"。

在 DOLCE 中，解决方案包括一个非常一般的模式，表达为物理对象类与社会对象类之间的不相交公理，而具有法律意义的实体大多处于社会领域（见图 5、6、7、8、9，其中还包含 JurWordNet 词汇本体（Sagri, 2003）（Gangemi, Sagri and Tiscornia, 2004）对 CLO 的某些使用）。在社会对象之中，有行动力的（agentive）与无行动力的（non-agentive）不相交；在无行动力的对象之中，法律描述、概念、事实、集合体、人与信息对象也互不相交。在法律描述之中，构成性（constitutive）与规制性（regulative）描述有别于原则、理据、模态描述（如义务、权力、责任等），也有别于诸如合同与规范束之类的混合规制。在法律事实之中，自然事实、人类事实、认知事实与严格法律案例相互区分。具有法律意义的情节（circumstances）进一步与法律事实相区分，被视为对主要事实起辅助作用。在法律上的人之中，组织、自然人与法律主体也被相互区分。

基于具体化原理，CLO 使本体工程师既可以对法律规则或关系进行量化（类型具体化，type reification）（Masolo et al., 2004）（Galton, 1991），也可以对法律事实进行量化（个例具体化，token reification）（Gangemi and Mika, 2003）（Galton, 1991）。CLO 扩展了"描述与情境"的具体化词汇表。例如，规范、合同、主体、规范性文本等内涵规定（intensional specifications），可以与其外延实现（extensional realizations）——如案例、合同执行、行动者、物理文件——表示在同一个域之中。

一个基于具体化的模式把一个内涵规定的结构——在（Masolo et al., 2004）中称为描述（Description）——建模为由其诸概念及概念间的内部依赖所组成。例如，一条规范（一种法律描述）的结构即采用该模式。另一个模式对一个描述与其外延实现之间的匹配建模——在（Gangemi and Mika, 2003）中称为情境（Situation）——该匹配可以

===== [原文第 14 页] =====

被描述为一组实体按某个描述之结构的配置。该模式的一个法律应用可见于合同中各规则之间的依赖：当这些规则可以与一宗法律案例（一个法律情境或事实）或一次合同执行相匹配时。这种匹配的典型执行时机是核验法律事实中的每个实体是否合规于法律描述中的某个概念。

CLO 目前被用于支持法律领域本体的定义（Sagri et al., 2004）、一个法学词网（juridical wordnet）的定义（Sagri, 2003），以及法律语义网服务的设计。

为了描述 CLO 的部分本体论表达力，这里引入一个以 CLO 为参照本体的复杂 CODeP。这就是 Norm↔Case CODeP（图 4）：它被用作表示法律案例的模式，被特化用于多种类型的规范与案例（例如用于犯罪侦查），并与其他模式组合（例如用于规范冲突检查）。

[图 4：Norm↔Case CODeP：规范使用任务、角色与参数；当行动、对象与取值分别被任务、角色与参数所分类时，法律案例即符合规范。此外，法律角色、任务与参数之间的关系对应于对象、行动与取值之间的关系。例如，某个角色相对于某项任务的义务，应当对应于某个行动者（对象）在某个行动中的参与；对某个对象而言为必需项（requisite）的某个空间参数，应当对应于该对象在被该参数分类的某个空间取值区域中的确切位置。图见原文档]

在下述模板中（表 I，其数据模型见图 2），Limit↔ViolationCase CODeP 作为通用 Norm↔Case CODeP 的一个特化被紧凑地引入：

===== [原文第 15 页] =====

**表 I.**

| **槽（Slot）** | **值（Value）** |
|---|---|
| 通用用例 | 待检查其是否（不）合规于既有"确立限度之规范"的法律情境。 |
| 局部用例 | 存在法律上定义的角色、功能与参数化取值，用以规约一国的社会生活。在谈论行动者与社会行动时，存在一个意味之网，蕴含着对角色、功能（或任务）以及某个规范性描述之内参数化取值区间的依赖。预期含义包括：某些对象与行动者可以扮演的可能角色、社会生活期间实际发生的行动，以及诸取值类型之上的参数化限度，例如年龄限度、限速值等。因此，该模式的极大关系中既出现类变量，也出现实例变量。 |
| 所涉逻辑 | OWL，DL 子语言 |
| 参照本体 | DOLCE-Lite-Plus、核心法律本体（Core Legal Ontology） |
| 特化自的 CODeP | Norm↔Case |
| 组合所用的 CODeP | Time-Indexed-Participation（时间索引参与）、Concept↔Description（概念↔描述）、Description↔Situation（描述↔情境） |
| 形式关系 | `CaseConformsToLimitViolation(ϕ,ψ,χ,x,y,z,t,c1,c2,c3,d,s)`，其中 φ(x) 是一个行动者类，ψ(y) 是一个过程类，χ(z) 是某个取值区域之内的一个取值类，t 是一个时间区间，c1、c2 与 c3 是三个具体化的内涵概念，d 是一个具体化的内涵关系，s 是一个具体化的外延关系。 |
| 敏感公理 | `CaseConformsToLimitViolation(s,d) =df ∀x,y,z(ϕ(x) ∧ ψ(y) ∧ χ(z) ∧ participantIn(x,y,t) ∧ locationOf(z,y,t) ∧ (Object(x) ∨ Agent(x)) ∧ Action(y) ∧ Speed(z) ∧ TimeInterval(t)) ↔ ∃c1,c2,c3(CF(x,c1,t) ∧ MT(c1,c2) ∧ CF(y,c2,t) ∧ ¬CF(z,c3,t) ∧ REQ(c3,c2) ∧ (DF(d,c1) ∧ DF(d,c2) ∧ DF(d,c3) ∧ ∀s(SAT(s,d) ↔ (SETF(s,x) ∧ SETF(s,y) ∧ SETF(s,t))))` |
| 解释 | 由于 OWL(DL) 不支持元数大于 2 的关系，需要具体化。"描述↔情境"模式为这种具体化提供类型；由于 OWL(DL) 不支持处于变量位置的类，我们需要对类变量进行具体化，"概念↔描述"模式为此提供类型。类似地，由于参与是带时间索引的，我们需要"时间索引参与"模式，它在此与前两个模式相融合（时间索引出现在一般规范性情境的情景设定（setting）之中）。 |
| OWL(DL) 编码语法 | 见下方代码清单。 |
| 类图 | （见原文档图示） |

```
Class(CaseConformsToLimitViolation complete
    restriction(defines someValuesFrom(Object))
    restriction(defines someValuesFrom(Action))
    restriction(defines someValuesFrom(TimeInterval)))

Class(LegalAgent complete
    Role
    restriction(used-by someValuesFrom(CaseConformsToLimitViolation))
    restriction(classifies allValuesFrom(Object))
    restriction(attitude-towards someValuesFrom(LegalTask)))

Class(LegalTask complete
    Task
    restriction(used-by someValuesFrom(CaseConformsToLimitViolation))
    restriction(classifies allValuesFrom(Action))
    restriction(attitude-target-of someValuesFrom(LegalAgent)))

Class(LimitViolation complete
    Parameter
    restriction(used-by someValuesFrom(CaseConformsToLimitViolation))
    restriction(classifies allValuesFrom(complementOf LimitValueRegion))
    restriction(requisite-for someValuesFrom(unionOf(LegalTask LegalAgent))))

Class(ViolationCase complete
    Situation
    restriction(satisfies someValuesFrom(CaseConformsToLimitViolation))
    restriction(setting-for someValuesFrom(Object))
    restriction(setting-for someValuesFrom(Action))
    restriction(setting-for someValuesFrom(Limit))
    restriction(setting-for someValuesFrom(Time-Interval)))
```
===== [原文第 16 页] =====

## 5. 结论

本文概述了本体模式之于法律知识工程（legal knowledge engineering，LKE）的意义。

针对一些通用的 LKE 用例（冲突检查、信息抽取等），文中提到了推理与（内容）建模两个方面的一些解决方案与问题。LKE 的推理方面是一个快速演进的目标，混合使用不同推理引擎与分类器等有趣的解决方案层出不穷；而建模方面则远不成熟，尽管聚焦法律与法理学内容的文献已汗牛充栋，更遑论形式本体及其以远的工作。这并不奇怪：目前，相对于语义组件可复用性领域已经生长出来的巨大期望，实际被复用的本体寥寥无几。

过去，对"赋予内容建模以系统性"的结构的需要，主要聚焦于所谓的顶层本体，但一小组范畴的能力，对诸如 LKE 所面对的那些现实本体项目而言并不足够。当顶层本体的范畴相对于领域任务显得脆弱时，顶层本体甚至可能成为一个问题。

一条更精致的进路——它确保高得多的认知互操作性层次——由诸如 DOLCE 这样的基础本体构成。尽管如此，虽然基础本体丰富的公理化使其理想地适合构建参照本体的偏序，但要访问它们并进而成功地复用，需要付出可观的认知负荷。

本体工程中已经引入了可复用性的一个新维度（本文将其扩展到 LKE），它重新审视了来自人工智能（知识模式）与数据库（数据模型模式）的一些良好实践，做法是提供一个元模型、若干操作，以及对概念本体设计模式（CODeP）的推广刻画。为 CODeP 奠定根基，应能促进本体设计工具的构建（如 NeOn 项目（NeOn,）所设想的），并便于在同一个共同体内或足够相近的共同体的成员之间，开展协作式与分布式的意义协商。

对 LKE 而言，CODeP 显得比在其他领域中略为复杂，主要因为 LKE 的用例涉及意义的分层（从物理层到社会层、认知层，最终到法律层），这还要求对规范、合同、案例、法律文本语料库等实体进行扩展的具体化。角色与任务之间、行动者、规范地位、有效性参数、预设目标、认知态度等之间的复杂依赖网络，使 LKE 中的建模任务比别处更为艰难。迈向建立

===== [原文第 17 页] =====

法律 CODeP 库的几个步骤已经勾勒，连同进一步发展的一些可能方向。

## 参考文献

Gangemi, A., Sagri M.T., Tiscornia D.: A Constructive Framework for Legal Ontologies. In R. Benjamins, P. Casanovas, J. Breuker, A. Gangemi (eds.): Law and the Semantic Web, Springer, Berlin (2004).

Gangemi, A., Borgo, S. (eds.): Proceedings of the EKAW*04 Workshop on Core Ontologies in Ontology Engineering. http://sunsite.informatik.rwth-aachen.de/Publications/CEUR-WS//Vol-118/ ((2004)).

Gangemi, A., F. Fisseha, J. Keizer, J. Lehmann, A. Liang, I. Pettman, M. Sini, M. Taconet: A Core Ontology of Fishery and its Use in the FOS Project, in (Gangemi and Borgo, 2004) (2004).

Masolo, C., A. Gangemi, N. Guarino, A. Oltramari and L. Schneider: WonderWeb Deliverable D18: The WonderWeb Library of Foundational Ontologies (2004).

Sagri M.T., Tiscornia D., Gangemi A., An Ontology-based Approach for Representing "Bundle-of-rights", M. Jarrar & A. Gangemi (eds.), 2nd International Workshop on Regulatory Ontologies, in OTM Workshops, Springer, 2004.

Sagri M.T.: Progetto per lo sviluppo di una rete lessicale giuridica online attraverso la specializzazione di ItalWordnet, in Informatica e Diritto, ESI, Napoli, 2003.

Motta, E., Domingue, J., Cabral, L., Gaspari, M. (2003) IRS-II: A Framework and Infrastructure for Semantic Web Services. 2nd International Semantic Web Conference (ISWC2003) 20-23 October 2003, Florida, USA (2003).

Gruninger, M., and Fox, M.S.: The Role of Competency Questions in Enterprise Engineering. Proceedings of the IFIP WG5.7 Workshop on Benchmarking- Theory and Practice, Trondheim, Norway (1994).

Masolo, C., L. Vieu, E. Bottazzi, C. Catenacci, R. Ferrario, A. Gangemi and N. Guarino: Social Roles and their Descriptions. In C. Welty (ed.): Proceedings of the Ninth International Conference on the Principles of Knowledge Representation and Reasoning, Whistler (2004).

Gangemi, A., Catenacci, C., Battaglia, M.: Inflammation Ontology Design Pattern: an Exercise in Building a Core Biomedical Ontology with Descriptions and Situations. D.M. Pisanelli (ed.) Ontologies in Medicine, IOS Press, Amsterdam (2004).

Galton, A.: Reified Temporal Theories and How To Unreify Them. Proceedings of the International Joint Conference on Artificial Intelligence (IJCAI), 1991.

Clark, P., Thompson, J., Porter, B.: Knowledge Patterns. Proceedings of KR00 (2000)

Gangemi, A., Ontology Design Patterns for Semantic Web Content. Y. Gil, E. Motta, R. Banjamins, M. Musen, Proceedings of 4th International Semantic Web Conference, ISWC05 (2005).

McGuinness D.L. and van Harmelen F. (editors), OWL Web Ontology Language Overview, W3C Recommendation, 10 February 2004, http://www.w3.org/TR/2004/REC-owl-features-20040210/ (2004).

Moore M.S. Legal Reality: A Naturalist Approach to Legal Ontology. Law and Philosophy 21: 619–705, 2002.

Forbus, K., Mostek. T., Ferguson, R., An analogy ontology for integrating analogical processing and first principles reasoning, in Proceedings of AAAI02, 2002.

===== [原文第 18 页] =====

DOLCE + library, available in OWL from: http://dolce.semanticweb.org

Directly loadable from: http://www.loa-cnr.it/ontologies/DLP.owl.

Core Legal Ontology, loadable from: http://www.loa-cnr.it/ontologies/CLO/CoreLegal.owl

Gangemi, A., Pisanelli, D.M., Steve G. A Formal Ontology Framework to represent Norm Dynamics. Proc. Of Second International Workshop on Legal Ontologies, Amsterdam, 2001.

Gil, R., Garcia, R., Delgado, J. An interoperable framework for IPR using web ontologies, J. Lehmann, E. Biasiotti, E. Francesconi, M.T. Sagri (eds.), Proceedings of the First LOAIT Workshop, Bologna, Italy (2005).

Evren Sirin and Bijan Parsia and Bernardo Cuenca Grau and Aditya Kalyanpur and Yarden Katz Pellet: a practical owl-dl reasoner, Available at http://www.mindswap.org/papers/PelletJWS.pdf

Gilardoni, L., Biasiuzzi C., Ferraro, M, Fonti, R., Slavazza, P. LKMS – A Legal Knowledge Management System Exploiting Semantic Web Technologies. Y. Gil, E. Motta, R. Banjamins, M. Musen (eds.), Proceedings of 4th International Semantic Web Conference, ISWC05 (2005).

Prud'hommeaux E., Seaborne A. SPARQL Query Language for RDF, http://www.w3.org/TR/rdf-sparql-query/

Ian Horrocks, Peter F. Patel-Schneider, Harold Boley, Said Tabet, Benjamin Grosof, Mike Dean SWRL: A semantic web rule language combining owl and ruleml, W3C Member Submission, 21 May 2004. Available at http://www.w3.org/Submission/SWRL/.

Basili, R., Pennacchiotti, M., Zanzotto, F.M. Language Learning and Ontology Engineering: an integrated model for the Semantic Web. B. Magnini (ed.), Proceedings of Meaning Workshop (2005).

Horrocks, I. Fact++ web site. http://owl.man.ac.uk/factplusplus/

Hustadt, U., Motik, B., Sattler, U. Reducing SHIQ Description Logic to Disjunctive Datalog Programs. Proc. of the 9th International Conference on Knowledge Representation and Reasoning (KR2004), June 2004, Whistler, Canada, pp. 152-162.

Domingos, P., Richardson, M. Markov Logic: A Unifying Framework for Statistical Relational Learning. Proceedings of the ICML-2004 Workshop on Statistical Relational Learning and its Connections to Other Fields (pp.49-54), 2004. Banff, Canada: IMLS.

Peters W., Sagri M.T., Tiscornia D. and Castagnoli S. The LOIS Project. LREC 2006, Genova, 2006.

Hay, D.C. Data Model Patterns. Conventions of Thought. Dorset House, NY (1996).

CODeP Repository, available from http://www.loa-cnr.it/codeps/index.html

Gangemi A., Mika P. Understanding the Semantic Web through Descriptions and Situation, Meersman R, et al. (eds.), Proceedings of ODBASE03, Springer, Berlin, 2003.

NeOn Project EU-IST 27595. http://www.neon-project.org.

A. Gangemi, V. Presutti, C. Catenacci, J. Lehmann, M. Nissim, C-ODO: an OWL meta-model for collaborative ontology design. Noy et al. (eds.): Proceeding of First CKC workshop, WWW2007 Conference, Banff, 2007.

===== [原文第 19 页] =====

## 附录：核心法律本体的若干节选

[图 5：CLO 分类体系节选：法律规范类型。"ili" 类来自 JurWordNet 本体（Sagri, 2003）（Peters et al., 2006）。Norm↔Case CODeP 是面向法律描述的泛关联 CODeP，图见原文档]

[图 6：CLO 分类体系节选：作为情境的法律事实与法律情节类型。Norm↔Case CODeP 是面向法律事实的泛关联 CODeP，图见原文档]

[图 7：CLO 分类体系节选：法律角色。Norm↔Case CODeP 是面向法律角色的泛关联 CODeP，图见原文档]

===== [原文第 20 页] =====

[图 8：CLO 分类体系节选：法律主体（或人）。图 9 给出一个面向社会建构之人的相关 CODeP，图见原文档]

[图 9：SociallyConstructedPerson CODeP。人可以成为法律主体（无论是否自然人），包括组织或受命执法的法律实体。例如，组织是通过一部构成性规范来定义的，该规范还使用既可对该组织分类、也可对其他法律主体分类的概念。组织指定至少一个可以对行动者进行分类的角色。对于被分类的行动者，我们可以说：当他们处于某个定义该组织角色的合同执行的情景设定之中时，他们即为该组织而行动（actFor），图见原文档]

[图 10：CLO 分类体系节选：法律信息与汇集。图 11 给出一个面向信息实现与汇集的相关 CODeP，图见原文档]

===== [原文第 21 页] =====

[图 11：LegalInformationRealization&Collection CODeP。规范性文本是一个信息对象，是某个法律语料库的成员，并由至少一份法律文件（其载体）所实现。文本表达一个法律描述（一部法律的公共意义）。对于任何符合该描述的法律案例，该文本所关乎的是该法律案例情景设定中的法律主体，图见原文档]
