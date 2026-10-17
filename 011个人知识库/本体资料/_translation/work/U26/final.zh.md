# 工业本体铸造厂（IOF）的视角

> 原文：IOF 视角与使命 (The Industrial Ontologies Foundry Perspectives).pdf ｜ 来源：CEUR-WS.org / NIST ｜ 原文页数：6 页

===== [原文第 1 页] =====

Mohamed Hedi Karrayª、Neil Otteᵇ、Dimitris Kiritsisᶜ、Farhad Ameriᵈ、Boonserm Kulvatunyouᵉ、Chris Willᶠ、Rebeca Aristaᵍ、Rahul Raiʰ、Barry Smithⁱ

ª 图卢兹大学（University of Toulouse），INP-ENIT，法国塔尔布（Tarbes）
ᵇ 约翰斯·霍普金斯大学应用物理实验室（Johns Hopkins University Applied Physics Laboratory），美国
ᶜ 洛桑联邦理工学院（École Federale Polytechnique de Lausanne），瑞士
ᵈ 德克萨斯州立大学（State University of Texas），奥斯汀，美国
ᵉ 美国国家标准与技术研究院（National Institute of Standards and Technology, NIST），盖瑟斯堡，美国
ᶠ 达索系统（Dassaults Systemes），拉斯维加斯，美国
ᵍ 空客公司（AIRBUS），图卢兹，法国
ʰ 克莱姆森大学（Clemson University），克莱姆森，美国
ⁱ 纽约州立大学布法罗分校（University at Buffalo），布法罗，美国

摘要

近年来，围绕本体在工业中的应用，出现了一批令人鼓舞的技术与制度性进展。然而与此同时，大多数工业本体开发工作仍停留在学术研究范畴，未在商业应用中获得实质性采纳。相比之下，在生物医学领域，本体作为实现数据系统间互操作的有价值工具已取得显著进展——这些数据系统的内容来源广泛而异质。在这篇立场论文（position paper）中，我们给出一组从成功的开放生物医学本体（OBO）铸造厂（OBO Foundry）计划中学到的原则，用以指导工业本体铸造厂（IOF）的设计与开发；IOF 是 OBO Foundry 计划在制造业中的对应物。我们还通过勾勒一个可持续 IOF 发展框架的概念设计，来说明这些原则的潜在效用。（译注：Industrial Ontologies Foundry 直译为"工业本体铸造厂"，文献中亦译作"工业本体联合会"，本文统一简称为 IOF。）

关键词

本体；工业工程；语义互操作性；协同制造；生产工程。

## 1. 引言

本体一直被推崇为解决互操作性问题、并在不断演化的协同工业领域中进行形式化知识表示的方案。然而，即便本体在工业中得到了使用，它们也常常作为组件嵌入在更大的专有系统之中，以致外界并不知道它们的存在。此外，这类本体几乎都是在完全不顾本体复用问题、不顾早期本体计划经验教训的情况下开发出来的 [1]。然而，生物信息学或国防与情报等其他领域的经验表明，本体技术最显著的收益来自在多个独立计划中激进地复用同一本体内容。目前还看不到复用以往项目所开发本体的前景，因为我们在此讨论的大多数现有本体并不互操作，各本体之间的类频繁冗余或以多种不同方式使用。而且，尽管本体益处众多，工业企业对使用本体仍犹豫不决。弥合工业界与学术界之间的本体研究至关重要。因此，本工作的重点在于定义一个框架，以

会议论文集名称，XXXX 年 XX 月 XX–XX 日，城市，国家（译注：原文为模板占位信息）

电子邮箱：mkarray@enit.fr

ORCID：XXXX-XXXX-XXXX-XXXX（A. 1）；XXXX-XXXX-XXXX-XXXX（A. 2）；XXXX-XXXX-XXXX-XXXX（A. 3）

© 2020 本文版权归其作者所有。依据知识共享署名 4.0 国际许可（CC BY 4.0）允许使用。

CEUR Workshop Proceedings（CEUR-WS.org）

===== [原文第 2 页] =====

（承上页）创建 IOF，使其有助于弥合隔开工业界与学术界本体研究的鸿沟。下文中，我们将勾勒一个应对这一问题的策略：借助成功的开放生物医学本体（OBO）铸造厂计划，指导一个面向工业的铸造厂——工业本体铸造厂（IOF）——的设计与开发。我们假设，这一策略将以渐进的方式带来一套完整的可互操作软件工具，为跨产品生命周期的一致数据访问与推理提供支持。

## 2. 工业中的本体及应用概览

本体是一个受控词汇表（controlled vocabulary），提供一组基于共识的通用术语，用于描述给定领域中实体的类型及其之间的关系。它提供了一个公共的标准化平台，使机器与人之间都能进行信息处理和数据交换。

高质量的领域本体对于本体在任何领域的成功采纳都至关重要。然而，本体领域尚处初创阶段，因而并不稳定。实践中，许多新入门的本体学者一开始像软件开发者那样思考——习惯于从信息与概念的角度看待事物，而不是从事物自身及其本性出发。我们认为这种取向需要改变，因为我们还观察到，这种不当取向已在许多本体开发项目中引发问题，并常常败坏了本体自身的声誉。应当承认，创建新本体与集成既有本体都是耗时的工作，且二者都缺乏文档完善、行之有效的解决方案 [2]。人工识别相关的实体类型总是费时费力，甚至令人恼火 [3]。扩展或集成既有本体也相当困难且成本高昂 [4]。此外，通过扩展或集成本体而创建的本体往往非常薄弱 [5]。虽然存在自动与半自动本体构建的技术与方法学 [6, 7]，但这些自动化和半自动化方法的范围有限。多数情况下，用户对自动本体学习技术的结果并不完全满意 [8]，对所生成本体进行验证与调整的人工工作总是必不可少。另一种促进本体构建的可能解决方案，是复用并集成既有本体。

在制造与工业研究中，已启动了许多由工业界与学术界共同参与的协作项目，为不同工业子领域之间的语义互操作问题提供基于本体的解决方案。在一项调研中，我们提供了一张表格（脚注 2：https://industrialontologies.org），记录了其中一些同时涉及学术界与工业界利益相关方的项目。然而，采用本体并将其引入工作环境的工业企业寥寥无几，表中列出的大多数项目仍停留在研究层面，尚未作为现实世界的解决方案被采纳。产学协作的例子包括 OntoSTEP（基于 ISO 10303）、过程规范语言本体（Process Specification Language ontology，基于 ISO 18629）、油气本体（Gas and Oil ontology，基于 ISO 15926）以及 ONTO-PDM（基于 ISO 10303 与 IEC 62264）。在工业 4.0 参考架构模型（Reference Architecture Model for Industry 4.0，RAMI 4.0）项目范围内也汇集了相关的本体内容，包括标准本体（Standards Ontology，STO）（脚注 3：https://github.com/i40-Tools/StandardOntology）与 RAMI 词汇表本体（RAMI Vocabulary Ontology）（脚注 4：http://i40.semantic-interoperability.org/rami/Documentation/index.html）。然而，在所有这些案例中，都看不到上述本体被工业复用的前景：它们几乎在所有情况下彼此不能互操作；同一术语在不同本体中常以不同方式使用，或不同术语以同一方式使用。以 product 类为例：这个类在不同本体中的呈现各不相同，因为它们采用了不同的视角或概念化（conceptualization）（源自设计、制造、维护、销售等不同环节）。然而它们所指的现实事物却大体相同。在 PSL 中，product 被定义为：满足某设计规范的对象（An object that satisfies a design specification）。在 PRONTO 产品本体 [9] 中，它被定义为：表示具有物理存在的个体的抽象（An abstraction representing individual items having physical existence）。在事件本体（Event Ontology）中：由事件产生的一切（Everything produced by an event）。在 schema.org 中：任何被提供的产品或服务（Any offered product or service）（

===== [原文第 3 页] =====

（承上页）例子：一双鞋、一张音乐会门票、一次租车、一次理发，或一集在线流媒体播放的电视剧）。而在 Onto-PDM 中，它被定义为等同于 IEC 62264 中的 MaterialDefinitionType。

## 3. 走向工业中本体的复用与共享

目标是创建一套遵循轴辐式（hub-and-spokes）模型的基于原则的本体。轮辐中心的轮毂（hub）将包含数量不多的参照本体（reference ontology），它们在互不冗余的意义上不声明任何共同术语。围绕轮毂、在逐层外扩的圈层上连接的，将是数量大得多且不断增长的应用本体；所有这些应用本体在定义自己的术语时，都依托于更靠近轮毂的应用本体，并最终依托于处于中心的参照本体。凭借对共同原则集的遵循，所得套件全部本体都将在一种精确定义的意义上互操作。该套件随即构成工业本体铸造厂（IOF）（脚注 5：https://www.industrialontologies.org）——一个仿照 OBO（开放生物医学本体）铸造厂路线建立的面向工业的铸造厂。其理念是：多方同意彼此使用对方的本体，共享一组共同原则，并共同承担修订本体与原则的工作——随着这些本体和原则在不断膨胀的数据体上经受使用检验——从而确保成果达到所需的互操作程度。然而，只有当这些本体的开发方式使之形成一个开放的本体模块套件、并以确保互操作的方式协同开发时，才能获得上述收益。

### 3.1. 工业本体铸造厂（IOF）的提案

IOF 将提供一个框架，把协作力量集中于工业本体的开发、标准化、共享、维护、更新与文档化。这一铸造厂的主要目标是通过提供可靠的交钥匙（turnkey）解决方案，并给出将本体集成到其业务中的最佳实践，来满足工业利益相关方的需求。

换言之，这样的解决方案将提供：

- 完全开源且稳定的本体。
- 清晰且文档完善的本体。
- 使工业界发现复用经过检验的本体、术语集与编码系统更为有利的各种场景。
- 以一个连贯的顶层本体构建、内容由领域专家贡献并监督的前瞻性标准化成果。

铸造厂中的每个本体都将由一个工作组（working group）管理，工作组将确保该本体按照铸造厂原则进行协作式开发与集成。工作组还将编撰关于该本体的文档，定义其用例与使用场景，并负责该本体的更新与维护。如前所述，铸造厂的目标是每个领域有一个标准本体，因此任何修改或更新本体的建议都必须提交给相应的工作组，由其讨论该更新的效用。工作组将由领域专家与所采用顶层本体的用户组成。技术委员会（technical board）将同时吸纳资深本体学者与资深领域专家。这些委员会的职责是对铸造厂实施同行评审流程，依据 IOF 原则检查各工作组编写的本体。工作组的创建将遵循特定的流程应用。
===== [原文第 4 页] =====

[图：图 1 所提议的 IOF 核心本体分类，图见原文档]

**图 1**：所提议的 IOF 核心本体分类。

IOF 本体可以按照四个层次来组织，分别称为"上层（Upper level）""中层（mid-level）""领域上层（domain-upper level）"与"领域特定层（domain-specific level）"（见图 1）。这一分离的目的是在允许领域本体开发的同时，确保更大的互操作性与复用性。如 [10] 所示，利用这样一套本体，工业从业者可以开发他们定制的应用本体。这些本体可以相互连接、相互复用。"上层本体"或"顶层本体"被定义为高层次的、领域无关的本体，提供一个可由之派生出更多领域特定本体的框架 [11]。它们有时也被称为"基础本体（foundational ontology）"，可以类比概念模式的元模型（meta-model）[12]。中层本体为上层本体中定义的抽象实体提供更具体的表示，它充当上层本体中定义的抽象实体与领域本体之间的桥梁 [12]。领域上层本体规定特定于感兴趣领域的类，并从领域特定的视角表示这些概念及其关系 [12]。

如图 1 所示，IOF 维护的领域本体可以有两个层次。领域本体的专门化（领域特定层）称为"应用本体"或"局部本体（local ontology）"，见图 2。这类本体按照用户或开发者的单一视角来表示一个领域 [13]。

基本形式本体（BFO）[14] 是工业本体铸造厂选定的候选顶层本体。BFO 是一个小型本体，约含 35 个术语，其作用主要在幕后发挥，对从它扩展出的类施加一种视角。相反，在低层本体中，我们才会找到在本体实际使用中占主导地位的术语 [15]。BFO 现已被批准为 ISO 标准（ISO 21838-2）。

[图：图 2 通过复用 IOF 本体获得的应用互操作性，图见原文档]

**图 2**：通过复用 IOF 本体获得的应用互操作性。

===== [原文第 5 页] =====

从运营角度看，如图 2 所示，工业用户可以采用 IOF 本体，通过从铸造厂的不同本体中导入术语（连同其定义）来构建自己的本体网络（译注：原文 "by important terms" 应为 "by importing terms" 之笔误）。在某些情况下，他们会从 IOF 注册库导入整个模块，再将其连接起来，得到面向自身业务场景的应用本体。IOF 则将促进该网络中各模块的互操作性。

### 3.2. IOF 路线图

为管理范围与预期，IOF 社群以一个概念验证（proof-of-concept，POC）项目启动了其工作 [16]。该项目旨在检验 IOF 目标的可行性。因此，POC 的目标不仅是产出一个较小的初始本体，还包括测试（前述）组织结构，以及起草并测试原则与指南草案。为确定范围，POC 首先向社群征集最受关注的制造相关术语。收集全部提交材料后，依据各提交材料中术语匹配的频次确定了 20 个术语。每个术语都带有一个（同义的）近似术语集合；因此这一步的输出称为 top-20 集合。依据 POC 的目标，创建了五个工作组。自顶向下工作组（Top-down WG）负责为其他工作组所用的高层实体提供一致的术语与定义；它从 POC 项目的第一步结果入手，对 top-20 集合进行形式化。供应链（SC）工作组（Supply Chain WG）的动因是用例，如供应商发现（即供应商能力与制造需求的匹配）、供应物料追溯。维护工作组（Maintenance WG）的动因包括维护策略保障、资产运营方故障模式与影响分析（FMEA）以及预测性维护等用例 [17]。工艺规划与生产调度工作组（Process Planning and Production Scheduling WG，PPS）的动因包括工艺规划、可制造性分析、车间设计与生产调度等用例。产品服务系统工作组（Product Service System WG，PSS）旨在为增强制造中 PSS 的工程创建一个基础本体，方法是建模所有影响或可能影响 PSS 的方面。除每周在线会议外，各工作组还使用一组团队协作工具来共享模型、讨论术语与定义。还编制了一份技术原则文档（脚注 6：https://www.industrialontologies.org/technical-principles/），以指导各工作组的设计合规。

## 4. 结论

本工作提出了 IOF，作为协调本体开发、解决工业领域互操作问题、并克服"不愿把本体当作可靠交钥匙解决方案"这一迟疑态度的策略。这种迟疑源于本体工程（ontology engineering）中持续存在的问题，如构建方法论、可复用性、集成性，以及成本与可靠性。现有研究清楚地得出结论：既有本体深受缺乏互操作性之苦。在几乎所有情况下，这些本体都是独立开发的，既不复用外部的本体成果，也不设法借鉴早期计划的经验教训。因此，它们无法在大工业规模上被用作参照。本文中，我们提出了一项提供开放本体框架的策略，称为工业本体铸造厂（IOF），包含一套基于原则的本体，大体上呈现为轴辐式模型。所提议的 IOF 将为工业利益相关方提供可靠的交钥匙解决方案，并提供将本体集成到其业务中的最佳实践。

## 参考文献（保留英文原文）

[1] S. Borgo, L. Lesmo. "The attractiveness of foundational ontologies in industry." Frontiers in Artificial Intelligence and Applications. 174 (1). 2008.

===== [原文第 6 页] =====

[2] T. Wächter, G. Fabian, M. Schroeder, "DOG4DAG: semi-automated ontology generation in obo-edit and protégé". 4th International Workshop on Semantic Web Applications and Tools for the Life Sciences, ACM,: 119-120. December 2011.

[3] K. Xiangping, D. Li, S. Wang. "Research on domain ontology in different granulations based on concept lattice." Knowledge-Based Systems 27: 152-161. 2012.

[4] L. Obrst, , M. Grüninger, et al. "Semantic web and big data meets applied ontology." Applied Ontology. 9; 2; 8-; 155-170. 2014.

[5] L. Zhao, I. Ryutaro Ichise. "Ontology integration for linked data." Journal on Data Semantics 3, no. 4: 237-254. 2014.

[6] O. Medelyan, I.H. Witten, A. Divoli, J. Broekstra, "Automatic construction of lexicons, taxonomies, ontologies, and other knowledge structures." Wiley Interdisciplinary Reviews: Data Mining and Knowledge Discovery, 3 (4): 257-279. 2013.

[7] D. Küçük, Y. Arslan, "Semi-automatic construction of a domain ontology for wind energy using Wikipedia articles." Renewable Energy, 62, 484-489. 2014.

[8] S. Mittal, N. Mittal. "Tools for ontology building from texts: Analysis and improvement of the results of text2onto". IOSR Journal of Computer Engineering (IOSR-JCE), pp 2278–0661, 2013.

[9] M. Vegetti, H. Leone, G. Henning , "PRONTO: An ontology for comprehensive and consistent representation of product information." Engineering Applications of Artificial Intelligence, 24 (8), 1305-1327. 2011.

[10] C. Palmer, Z. Usman, O. Canciglieri Junior, A. Malucelli and R. I. M. Young. "Interoperable manufacturing knowledge systems". International Journal of Production Research, 56(8), 2733-2752. 2018.

[11] C. Phytila. "An Analysis of the SUMO and Description in Unified Modeling Language". HTM. April 2002

[12] R. Poli, M. Healy and A. Kameas. "Theory and applications of ontology". Computer applications, Dordrecht: Springer, pp. 1-26. 2010.

[13] C. Roussey, F. Pinet, M.A. Kang, O. Corcho. "An introduction to ontologies and ontology engineering." Ontologies in Urban Development Projects, pp. 9-38. 2011.

[14] R. Arp, B. Smith and A.D. Spear. "Building Ontologies with Basic Formal Ontology", MIT Press. 2015.

[15] B. Smith and M. Brochhausen. "Putting biomedical ontologies to work." Methods of information in medicine, 49 (2), 135. 140. 2010.

[16] B. Kulvatunyou, E.K. Wallace, D. Kiritsis, B. Smith, and C. Will. "The Industrial Ontologies Foundry Proof-of-Concept Project". International Conference Advances in Production Management Systems (APMS 2018). 2018.

[17] M. H. Karray, F. Ameri, M. Hodkiewicz, T. Louge. "ROMAIN: Towards a BFO compliant Reference Ontology for Industrial Maintenance". Applied Ontology, 14 (2) (2019): 155-157. 2019.
