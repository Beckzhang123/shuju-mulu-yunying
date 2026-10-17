# UFO 综述：The UFO Story（中文全译）

> 原文：UFO 综述 The-UFO-Story (Guizzardi 等 2015).pdf ｜ 来源：nemo.inf.ufes.br ｜ 原文页数：12 页

===== [原文第 1 页] =====

走向概念建模的本体论基础：统一基础本体（UFO）的故事
（Towards Ontological Foundations for Conceptual Modeling: The Unified Foundational Ontology (UFO) Story）

Giancarlo Guizzardi（1,2）、Gerd Wagner（3）、João Paulo Andrade Almeida（1）、Renata S.S. Guizzardi（1）

1 本体与概念建模研究组（NEMO），圣埃斯皮里图联邦大学（Federal University of Espírito Santo），巴西，维托里亚（Vitória）；`{gguizzardi, jpalmeida, rguizzardi}@inf.ufes.br`
2 应用本体学实验室（Laboratory for Applied Ontology，LOA），认知科学与技术研究所（Institute for Cognitive Science and Technology，ISTC），意大利国家研究委员会（Italian National Research Council，CNR），意大利，特伦托（Trento）
3 信息学研究所（Institute of Informatics），勃兰登堡工业大学（Brandenburg University of Technology），德国；`G.Wagner@tu-cottbus.de`

**摘要**：本文描述一项以发展概念建模之本体论基础为目标的长期研究计划。该计划以基础本体 UFO（统一基础本体，Unified Foundational Ontology）的理论背景为依托，旨在发展理论、方法论与工程工具，其目标是既将概念建模推进为一门理论上健全的学科，又使之产生具体且可度量的实践影响。本文叙述 UFO 孕育其中的历史语境，简述其分层组织，并报告这一基础本体十余年来的诸多应用；其中特别讨论了 UFO 最成功的应用，即概念建模语言 OntoUML 的开发。本文还讨论多年来为支持 OntoUML 社区而开发的若干方法论工具与计算工具：方法论工具的例子包括本体论模式与反模式；计算工具的例子包括基于模式的模型构造自动化支持、形式模型验证、经由可视化仿真的形式模型确认、模型言语化、代码生成以及反模式的检测与修正。此外，本文报告在多种机构情境与领域中运用该语言及其配套工具开展模型工程化的种种应用。最后，本文通过观察 OntoUML 社区在实践中的真实使用方式，反思由此获得的部分经验教训，以及这些教训如何既影响了语言的演化，也影响了 UFO 若干核心本体论观念的发展。

## 1. 引言

本文描述一项旨在发展概念建模之本体论基础的长期研究计划。该研究计划致力于发展理论、方法论与工程工具（包括建模语言、模式、反模式以及各类计算工具），目标是把概念建模推进为一门理论上健全、且具有具体而可度量的实践影响的学科。十余年来，我们的研究计划一直围绕名为 UFO（统一基础本体）的基础本体的理论背景来组织，并常常通过发展与之相关的一系列成果而落地，这些成果关联着一个本体论上根基健全的 UML 概念建模版本，即 OntoUML。

在第 2 节中，我们首先简要叙述 UFO 孕育其中的历史语境，其目的在于凸显该项目的研究目标，并为 UFO 设计中作出的根本性本体论选择提供背景理据。在第 3 节中，我们简述构成 UFO 的各层（或称层带，strata）以及构成每一层的本体论微理论。该节还报告这一基础本体十余年来的若干应用，主要涉及对不同建模语言、参照模型与标准的本体论分析、（重新）设计与集成。在第 4 节中，我们讨论 UFO 最成功的应用，即 OntoUML 语言的开发。该节简述这一语言的设计，并报告在多种机构情境与领域中运用该语言及其配套方法论工具与计算工具开展模型工程化的若干应用。此外，该节详细阐述一个基于模型的计算环境的开发，该环境用以在如下方面支持 OntoUML 社区：基于模式的模型构造、代码生成、形式验证、经由可视化仿真的形式确认、模型言语化以及反模式检测与修正。鉴于该语言的广泛传播，多年来我们得以收集到一个模型仓库，其中收录了

===== [原文第 2 页] =====

不同领域的 OntoUML 模型。对这些模型构造过程中语言实际使用方式的观察，被证明是一个极为丰硕的经验知识来源，使我们得以了解一门本体驱动的结构概念建模语言究竟需要考虑哪些真实观念。第 5 节通过反思其中部分经验教训——它们如何既影响了语言的演化，又影响了 UFO 中若干核心本体论观念——对全文加以总结。

## 2. 简要历史背景

2002 年，本文前两位作者启动了一项研究计划，对概念建模语言与标准开展本体论分析，目标是为概念建模语言发展健全的本体论基础（Guizzardi et al., 2002a, 2002b）。该计划的动机源于一个坚定的信念：任何严肃的科学学科都应当具备确立良好且明确定义的形而上学基础（Bunge, 1977）；或者如（Collier, 1994）的妙语所言："本体论的反面不是非本体论，而是糟糕的本体论。"换言之，任何具有某种现实世界语义（而非单纯形式语义）的表示系统，都在作出某种本体论承诺（ontological commitment）（Guizzardi & Halpin, 2008）。这项研究计划的动机在于相信：掌控并辩护某一特定的本体论承诺，对于一门科学学科的进步至关重要。

在概念建模领域，"数据是现实世界理论的碎片，而数据处理就是操纵这种理论的模型"这一观念，早在 Mealy 题为《另眼看数据》（Another Look on Data）的开创性论文（Mealy, 1967）中即已出现。事实上，Mealy 的论文似乎包含了计算机与信息科学文献中对"本体"（ontology）一词的首次提及。若干具有本体论性质的根本性概念建模议题，也在比尔·肯特（Bill Kent）的著作《数据与现实》（Data and Reality）（Kent, 1978）中得到了讨论。该书唤起了对同一性、统一性与分类等议题的关注，并开始揭示诸如"关系"这类根本性概念建模构造的微妙之处。

然而，Mealy 的论文与 Kent 的著作都未曾尝试真正为概念建模发展全面的本体论基础。为实现这一目标，最早的工作体系或许是 Yair Wand、Ron Weber 及其同事于 20 世纪 80 年代末开始发表的系列出版物（Wand & Weber, 1989, 1990；Weber, 1997）。Wand 与 Weber 并未自行创建新的本体，而是提出对阿根廷物理学家、科学哲学家马里奥·邦格（Mario Bunge）提出的本体论理论加以改造。这一努力的成果即后来所称的 BWW（Bunge-Wand-Weber，邦格—万德—韦伯）本体。随后，两位作者运用这一理论评估了多种概念建模语言，包括 NIAM（Weber & Zhang, 1991）、ER（Wand et al., 1999）、UML（Evermann & Weber, 2001）与 OWL（Bera & Wand, 2004）。

尽管我们受到 BWW 进路之目标的启发，却并不认同其研究方向。邦格的目标是做科学哲学，而作为物理学家，他主要做的是硬科学的哲学。相比之下，概念建模关乎"为了理解与交流的目的而表示物理与社会世界的各个方面［因而］概念建模记法的贡献，正在于其促进人类用户对所刻画现实的理解的能力"（Mylopoulos, 1992）。因此，任何为概念建模发展本体论基础的尝试，都应当严肃对待人类认知与人类语言能力；它应当是一项描述性形而上学的工程，而非修正性本体论的工程（Guarino & Guizzardi, 2006；Guizzardi, 2007b）。邦格本体的构建目的与概念建模本体论基础的需求之间的这种错位，在文献中已然显现：BWW 进路作出的预测，与建模者的直觉和实践知识、以及与各替代进路一致公认的某些预测形成了强烈的反差。例如，2003 年前后，若干作者指出，BWW 的断言——"互属性（mutual property，即关系）绝不应被建模为类，因为不应允许它们拥有属性"——与其他基础理论（如 Jackendoff 的语义结构理论 Semantic Structures（Veres & Hitchman, 2002；Veres & Mansson, 2005））所作的建模预测相冲突，也与建模者的直觉相冲突。就后者而言，正如（Hitchman, 2003）所示，在对从业者建模过程的录像研究中，明显可见具体化的关系（reified relationship）常常是这些从业者本体的一部分。

从一开始我们就清楚，我们需要一种同时容纳个体（individual）与共相（universal）的本体论理论，而且它不仅包含实体性个体与实体共相，还包含偶性（accident）与偶性共相——偶性亦被称作个体化属性（particularized property）、殊型（moment）、性质（quality）、样态（mode）、殊型（trope）、抽象殊相、方面（aspect）、方式（way）等。换言之，我们需要一种四范畴本体（Four-Category Ontology）（Lowe, 2006）。我们之所以需要个体化属性，不仅因为它们对于理解语言与认知极为重要（Davison, 2001；Parsons, 1990；Masolo et al., 2003），也因为它们

===== [原文第 3 页] =====

会反复出现在概念建模者的话语之中。如前所述，在概念建模实践中，个体化关系（即关系 relationship）与个体化内在属性（例如常以所谓弱实体表示者）常常被建模为其他个体化属性的承载者（bearer）。事实上，正如（Guizzardi, 2005；Guizzardi et al., 2006；Guizzardi & Wagner, 2008；Guarino & Guizzardi, 2015）所证明的，许多概念建模问题若不考虑个体化属性便几乎无法解决。

在本项目的最初几篇论文中，我们曾尝试采用德国莱比锡当时正在开发的 GFO（通用形式化本体，General Formalized Ontology）/GOL（通用本体语言，General Ontology Language）作为我们的参照理论（Heller & Herre, 2004；Heller et al., 2004）。大约同一时期，我们与位于意大利特伦托的应用本体学实验室（LOA）建立了密切合作，该实验室当时正在开发面向语言与认知工程的描述性本体 DOLCE（Descriptive Ontology for Linguistic and Cognitive Engineering）（Masolo et al., 2003）。在此背景下，我们的第一次尝试是将 DOLCE 与 GFO 统一起来，为概念建模打造一个参照基础本体（"统一基础本体"之名即由此而来）（Guizzardi & Wagner, 2004）。这两种理论在哲学上都是健全的，且都有形式化刻画。此外，二者都建立在所谓"亚里士多德方形"（Aristotelian Square），即"四范畴本体"的基础之上。

然而人们很快便明白，还需要以概念建模学科的需求为焦点开展进一步研究。具体而言，概念建模的本体论基础需要若干微理论（micro-theory）来处理概念建模最根本的构造物——即"实体类型"与"关系类型"（所谓实体—关系方法之名即由此而来，概念建模领域最重要的会议也以此命名！）。因此，任何概念建模的参照理论都需要一个丰富的实体（对象）类型理论和一个丰富的领域关系（domain relation，亦称质料关系 material relation）理论。就前者而言，我们需要某种与 OntoClean 方法论（Guarino & Welty, 2009）底层的共相本体论精神相通的理论，以便系统化概念建模文献中俯拾皆是、却缺乏精确定义或共识的若干观念（如类型、角色、阶段或状态、混成）（Guizzardi et al., 2004a）。就此而言，GFO 的共相理论至今不承认这些观念，而 DOLCE 并未把共相作为一个范畴（DOLCE 被设计为一种关于殊相的本体）。就后者而言，DOLCE 至今不含个体化关系属性（关系性质）理论，而 GFO 的关系理论则受所谓"布拉德利回归"（Bradley Regress）（Bradley, 1893）之累，因而只能由无穷的（逻辑）模型来实例化；这一特性使它不适合概念建模应用。最后，面向概念建模的通用本体还需要许多现有进路未曾处理的额外具体方面（例如属性与数据类型、关系之间不同类型的特化关系、一个丰富的以认知/语言为动机的部分—整体关系理论）。我们需要发展一个成熟的、专为满足这些概念建模需求而打造的基础本体。

## 3. 统一基础本体及其应用

UFO 本体是把来自哲学中的形式本体论、认知科学、语言学与哲学逻辑等领域的若干理论一致地整合起来而建成的。它包含若干微理论，处理根本性的概念建模观念。该本体划分为三个层带（strata），分别处理现实的不同方面，即：

- **UFO-A**：一个关于持存体（Endurant）的本体，处理结构概念建模的各个方面。它被组织为一个四范畴本体，包含如下诸理论：类型与分类结构理论（Guizzardi et al., 2004a；Guizzardi, 2012），该理论与一个对象标识符理论（包括在种类量化模态逻辑中的形式语义（Guizzardi, 2015））相连接；部分—整体关系理论（Guizzardi, 2007a, 2009, 2010a, 2011）；个体化内在属性、属性与属性取值空间理论（Guizzardi et al., 2004b, 2006；Guizzardi & Zamborlini, 2014）（其中包括一个把数据类型视为度量结构的理论（Albuquerque & Guizzardi, 2013））；个体化关系属性与关系理论（Guizzardi & Wagner, 2008；Costal et al., 2011；Guarino & Guizzardi, 2015）；以及角色理论（Guizzardi, 2006；Masolo et al., 2005）；
- **UFO-B**：一个关于续存体（Perdurant，即事件、过程）的本体，处理诸如续存体部分学、续存体的时间排序、对象对续存体的参与、因果、变化，以及经由倾向（Disposition）建立续存体与持存体之间联系等方面（Guizzardi et al., 2013a）；

===== [原文第 4 页] =====

- **UFO-C**：一个关于意向实体与社会实体的本体，构建于 UFO-A 与 UFO-B 之上，处理诸如信念、欲望、意图、目标、行动、承诺与权利主张、社会角色以及社会性个体化关系复合体（社会关系体）等观念（Guizzardi et al., 2008；Guizzardi & Guizzardi, 2010）。

多年来，UFO 一直被用作对众多不同领域的建模语言与标准进行分析、再工程化与集成的基础（如 UML、TOGAF、ArchiMate、RM-ODP、TROPOS/i*、AORML、ARIS、BPMN），也被用于开发不同领域的核心本体与领域本体。例如，它已被成功地用于在如下复杂领域提供概念澄清：服务（Nardi et al., 2015）、能力（Azevedo et al., 2015）、组织结构（Santos Junior et al., 2013）、共同体（Almeida & Guizzardi, 2013）、目标与动机（Guizzardi et al., 2012, 2013b；Azevedo et al., 2011）、宪法（Griffo et al., 2015）、业务过程（Guizzardi & Wagner, 2011b；Santos Junior et al., 2010）、离散事件仿真（Guizzardi & Wagner, 2010, 2011a, 2012, 2013）、土地覆盖与利用仿真（Grueau, 2013）、软件质量（Shekhovtsov & Mayr, 2014）、软件度量（Moretto & Barcellos, 2013）、软件工程基础（Henderson-Sellers, 2012；Henderson-Sellers et al., 2014）、软件需求（Guizzardi et al., 2014）等，不胜枚举。在 UFO 的所有应用中，有一项值得特别关注，即将 UFO-A 用于一种本体驱动的概念建模语言的设计——这门语言后来被称为 OntoUML。下一节将讨论该语言。

## 4. OntoUML：语言、工程支持及其应用

OntoUML（Guizzardi, 2005）被构想为 UML 2.0 类图片段的一个本体论上根基健全的版本。想法是运用（Guizzardi et al., 2005）提出（后又经（Guizzardi, 2013）精化）的基于本体的语言工程方法，来设计一门用于结构概念建模（即建模与持存体相关的方面）的语言，该语言应具备两个主要特征。第一，语言通过其概念原语（一些作者称之为语言背后的本体（Guizzardi, 2007b））所嵌入的世界观，应当与 UFO-A 提出的本体论区分同构。第二，语言元模型应当纳入一些形式语法约束，把该语言在语法上合法的模型集合限定为那些表示底层本体所容许的预期事态的模型。借此，我们建成了一门形式语义与现实世界语义均有明确定义的建模语言。这门语言可作为一种工程工具，使形式本体论理论得以运用于概念模型与领域本体的构造。

多年来，OntoUML 已被世界各地众多研究机构、工业企业与政府机构采用。特别地，在美国国防部一个分支机构报告其多年成功使用（U.S. Department of Defense, 2011）之后，OntoUML 曾被视为满足对象管理组（OMG）SIMF（语义信息模型联邦，Semantic Information Model Federation）征求建议书（Request for Proposal，RFP）的候选方案（脚注 1：`http://www.omgwiki.org/architecture-ecosystem/`）。此外，OntoUML 所依托的部分基础理论也被其他概念建模语言采纳，例如 ORM 2.0（Halpin & Morgan, 2008；Halpin, 2010）。它已被用于多个国家的许多项目，涉及学术、政府与工业机构，领域包括：地质学（Carbonera et al., 2015；Abel et al., 2015）、生物多样性管理（Albuquerque et al., 2015）、器官捐献（Pereira et al., 2015）、石油油藏建模（Werlang, 2015）、灾害管理（Moreira et al., 2015）、情境建模（Brandt et al., 2014）、数据仓库（Moreira et al., 2014）、大学校园管理（Carolla & Spitta, 2014）、企业架构（Buckl et al., 2011）、元建模（Nijenhuis, 2011）、数据溯源（Serra, 2012）、度量（Nunes et al., 2015）、物流（Andreeva et al., 2015）、分析工具集成（Blackburn & Denno, 2015）、复杂媒体管理（Carolo & Burlamaqui, 2011）、电信（Barcelos et al., 2011）、石油与天然气（Guizzardi et al., 2010）、心脏电生理学（Gonçalves et al., 2011）等，不胜枚举。

把这门语言构建为 UML 的一个版本（技术上是一个 UML 档案 profile），这一决定主要出于如下事实：UML（不同于许多其他概念建模语言）拥有标准化的、显式定义的元模型，以及一批可用于操纵和扩展该元模型的元建模工具。因此，我们得以真正提出一门具体的建模语言，可在多种现有 UML 工具中用于创建本体驱动的概念模型与领域

===== [原文第 5 页] =====

本体。例如，据（Guerson et al., 2015）报告，已有人为专业工具 Enterprise Architect 实现了 OntoUML 插件（脚注 2：`http://www.sparxsystems.com.au/`）。此外，由于 UML 事实上是一项建模标准，我们也得以借助该语言既有的知识存量与接受度（至少在计算机科学家中间是如此）。

这一改造后的 UML 元模型的第一版由（Guizzardi, 2005）提出，由（Carraretto, 2010）完整实现为一个具体的 UML 档案，并由（Benevides & Guizzardi, 2009）实现为一个基于模型的工具。在最初的那个 OntoUML 编辑器中，我们已支持模型构造与形式验证（依据的是反映 UFO-A 部分公理化的形式元模型约束）。多年来，一系列成果汇聚成一个新编辑器的方案：除模型构造与形式验证外，它还纳入了对若干额外方法论特性的支持（Guerson et al., 2015）：

**(i) 基于模式的模型构造方法**：正如（Guizzardi et al., 2011；Guizzardi, 2014）所论证的，OntoUML 实际上是一门基于模式的语言，意即其建模原语就是模式（pattern）——粒度更高的建模元素簇，它们只能以特定的固定配置出现在模型之中。而且，这些模式具有本体论性质，因为它们直接反映了语言底层的本体论微理论。例子包括：由（Guizzardi et al., 2004a）提出的"具有不相交容许类型的角色"建模模式、关系体—质料关系模式（Guizzardi & Wagner, 2008）、"具有备选性质空间的性质"模式（Guizzardi et al., 2006）等。此外，编辑器还实现了若干拓扑模式，用于隔离部分—整体关系的传递性范围（Guizzardi, 2009）。最后，编辑器支持从核心本体中提取领域相关模式（例如（Ruy et al., 2015）所示例的雇佣、组织结构与项目参与模式），使这些模式可复用于领域本体的构造；

**(ii) 模型言语化**：模型言语化（model verbalization）指以（受控）自然语言生成模型之渲染文本的活动。这一过程非常有用，例如可让不熟悉建模语言记法的领域专家得以了解概念模型所表示内容的部分视图。编辑器纳入了一项功能，可按照略加修改的 OMG SBVR（业务词汇表与规则语义，Semantics for Business Vocabularies and Rules）提案版本（脚注 3：`http://www.omg.org/spec/SBVR/1.2/`），自动生成结构化英语的模型言语化文本；

**(iii) 对领域专属形式约束表示的支持**：为覆盖无法用语言图示记法表示的领域约束，当前编辑器支持 OCL（Guerson et al., 2014）与时序 OCL 形式约束的规约（Guerson & Almeida, 2015）。对于文本约束，编辑器提供语法高亮、代码补全与语法验证（解析）支持；

**(iv) 模型确认**：该方法通过可视化仿真处理概念模型的确认（validation）问题。具体而言，在（Benevides et al., 2010；Braga et al., 2010）提出并实现于该后续版本编辑器中的策略里，系统自动生成给定概念模型的可视实例（范例），使建模者得以直面其模型实际表示的内容。换言之，该策略是将给定概念模型的形式合法实例集（由可视化仿真器自动生成）与该模型的预期实例集（即表示现实中可容许事态的实例，仅存在于建模者心中）系统地加以对照。一旦建模者发现合法实例与预期实例之间存在偏差（无论源于模型的过度约束还是约束不足），便对模型加以修正，例如通过纳入领域专属的形式约束；

===== [原文第 6 页] =====

**(v) 本体编码**：在（Guizzardi, 2007b；Guizzardi & Halpin, 2008；Guizzardi, 2010b）所倡导的本体工程过程中，我们主张把本体工程之概念建模阶段应采用的建模方法，与可用于实现给定本体（作为概念模型）之各种替代实现的表示方法分离开来。例如，给定一个以 OntoUML 表示领域本体的概念模型，我们可以有不同的映射，指向不同的编码语言（如 OWL DL、RDFS、F-Logic、Haskell、关系数据库语言、CASL 等）。每种语言的选择都应有利于特定的非功能性需求集合。此外，在这些编码语言所界定的解空间内，我们还有大量的选择余地，涉及诸如可判定性、完备性、计算复杂度、推理范式（如封闭世界对开放世界、是否采用唯一名假设）、表达力（例如关于表示模态约束、高阶类型、更高元数关系之需要）、有限可满足性验证等诸多方面。在当前版本的编辑器中，我们实现了六种从 OntoUML 到 OWL 的不同自动映射，涵盖为满足不同非功能性需求集合而设计的不同变换风格（Guizzardi & Zamborlini, 2014；Zamborlini & Guizzardi, 2010）。值得强调的是，其他作者也实现了从 OntoUML 到其他语言的替代映射，如 XML（Baumann, 2009）、Smalltalk（Pergl et al., 2013）、OWL（Barcelos et al., 2013）以及一个模态 Prolog 版本（Araujo, 2015）；

**(vi) 反模式检测与修正**：鉴于该语言的广泛传播，我们得以收集到一个模型仓库，收录不同领域（如电信、政府、生物多样性、生物信息学）、不同规模（从数十个概念到数千个概念不等）、不同情境类型（从新手的学术练习到工业或政府环境中实践者团队制作的模型）下产生的 OntoUML 模型（Sales & Guizzardi, 2015）。以该模型仓库为基准，（Guizzardi & Sales, 2014；Sales & Guizzardi, 2015）在三项不同的实证研究中表明：这种经由可视化仿真进行模型确认的方法，不仅能检测形式合法模型实例与预期模型实例之间的偏差，还能检测往往导致这些偏差的复发性结构，即本体论反模式。在这些反模式被编目之后，他们得以设计出解模式（solution pattern），即消除合法实例与预期实例之间偏差的解决方案（Guizzardi & Sales, 2014；Sales & Guizzardi, 2015）。当前版本的编辑器既实现了反模式检测机制，也实现了这些拟议修正方案。Sales 与 Guizzardi（2015）展示了一项基于一个大型工业模型开展的确认研究，并就绝大多数已识别的反模式经验性地证明：这些反模式的存在，与我们拟议的本体驱动模型改进方案的采用之间存在很高的相关性。

## 5. 从"系统性语言颠覆"中学习，以演化 UFO 与 OntoUML

多年来，对各类群体在各种领域应用 OntoUML 的观察，对我们而言也构成了关于该语言及其基础的极为丰硕的经验知识来源。尤其是，我们观察到人们以多种不同的方式对语言语法稍加"颠覆"，最终形成了我们可称之为该语言之"系统性颠覆"（systematic subversion）的东西。这些"颠覆"（有意地）产生语法上不正确的模型，但为了表达其底层概念化的预期刻画、且别无他法表达时，这些模型又是必需的。宽泛地说，按照符号工程学把表示看作设计者与用户之间对话的原则（de Souza, 2005），我们感觉语言的用户正通过这些"系统性颠覆"向我们"说话"。

一个例子是在 OntoUML 模型中表示事件。如前所述，这门语言是为表示结构概念模型、表达现实的持存体方面而创建的。然而，不同机构、不同领域的许多作者（如 Moretto & Barcellos, 2013；U.S. Department of Defense, 2011）开始系统地产出以续存体（及续存体关系）为建模原语的 OntoUML 模型。这些
===== [原文第 7 页] =====

例子具体地表明，结构概念模型同样有表示续存体的需要（Olivé, 2007）。为回应这些建模需求，我们打算再次运用前述基于本体的语言工程过程，扩展该语言的元模型，以纳入 UFO-B 所规定的本体论区分与公理化（Guizzardi et al., 2013a）。然而，这样做需要解决一系列新的研究问题。举其中一个挑战为例：鉴于这一新视角的引入会显著增加所得图模型的复杂度，需要为 OntoUML 图发展新的复杂度管理理论与工具（例如处理模型过滤、模块化、视点选择）。

第二类系统性"语言颠覆"案例促使我们重新审视该语言所依托的一些理论基础，也就是说，促使我们重新思考并演化 UFO 中的一个核心理论。如前所述，在 UFO 的最初版本（因而也在 OntoUML）中，我们有一系列本体论区分，表示不同种类的共相，包括实体种类共相（substance sortal，即 kind/种类）、阶段种类共相（phased-sortal，涵盖角色 role 与阶段 phase）与非种类共相（non-sortal，涵盖范畴 category、混成 mixin 与角色混成 role mixin）之间的区分。然而，这些区分原本被视为对象共相之间的区分。可是，语言的用户们有意无视这条规则，在对其实例为存在依存的持存体（即诸如样态与关系体之类的殊型/方面/个体化属性）的共相进行刻画时，也开始系统性地沿用这些区分。这些"颠覆"让我们注意到一个事实：与成熟的持存体一样，样态与关系体也拥有由实体种类共相（即样态种类与关系体种类）供给的同一性，也同样是本质属性与偶发属性的载体。如果这些持存体可以成为模态属性的载体，那么它们也可以偶然地实例化反刚性类型。换言之，阶段、角色、角色混成、混成、范畴等（作为由形式本体论元性质刻画的各种类型）同样可用于刻画样态共相与关系体共相。这一认识触发了一个过程，使 UFO 中关于质料关系与个体化关系属性的理论大为丰富，而这又反过来引发了 OntoUML 模型的演化，对概念建模实践产生了直接而有趣的推论（Guarino & Guizzardi, 2015）。事实上，在即将推出的一个 UFO 版本中，这些不同种类的共相将适用于所有类别的持存体共相，包括所谓的幂类型（powertype）。幂类型可以宽泛地定义为"其实例是其他类型的类型"（例如"组织职位"（Organization Position）类型可由"主管"（Director）、"经理"（Manager）与"秘书"（Secretary）等类型实例化；"鸟类物种"（Bird Species）类型可由"金雕"（Golden Eagle）与"帝企鹅"（Emperor Penguin）等类型实例化）。（Guizzardi et al., 2015）主张，幂类型不应被解释为高阶共相，而应被解释为本身即持存体的具体相似性结构（resemblance structure）（Armstrong, 1990）。

随着 OntoUML 及其配套工具的日益普及，与语言用户的这场对话将持续下去，从其在各领域的实践应用中还能为 OntoUML 与 UFO 汲取更多推论。如此，该语言及其概念基础的演化便能始终锚定于概念建模学科：不仅认真对待概念建模原语的现实世界语义，而且以形式本体论的坚实背景为凭依，处理反复出现的概念建模问题。我们相信，这种理论与实践洞见的结合运用，对应用本体论而言总体上至关重要，而对本体驱动的概念建模而言更是必不可少。

致谢：作者感谢 Ricardo Falbo、Monalessa Barcellos、Nicola Guarino、John Mylopoulos、Heinrich Herre 以及 NEMO 的成员们多年来的富有成效的合作。最后，我们要向 Terry Hapin（译注：原文如此，当为 Terry Halpin）、Alex Borgida 与 Yair Wand 表示感谢，感谢他们对本文前一版本提出的宝贵意见。

参考文献（保留英文原文）

1. Abel, M., Perrin, M., Carbonera, J.L. (2015): Ontological analysis for information integration in geomodeling, Earth Science Informatics, 8(1).
2. Albuquerque, A., Guizzardi, G. (2013): An ontological foundation for conceptual modeling datatypes based on semantic reference spaces, in: 7th IEEE International Conference on Research, Challenges in Information Science (RCIS 2013), Paris, ISBN 978-1-4673-2912-5, pp. 1–12.
3. Albuquerque, A.C.F., Campos dos Santos, J.L., De Castro, A.N., OntoBio (2015): A Biodiversity Domain Ontology for Amazonian Biological Collected Objects, 48th Hawaii International Conference on System Sciences (HICSS).
4. Almeida, J.P.A., Guizzardi, G. (2013): An Ontological Analysis of the Notion of Community in the RM-ODP Enterprise Language, Standards & Interfaces, doi: 10.1016/j.csi.2012.01.007.
5. Andreeva, E., et al. (2015): One Solution for Semantic Data Integration in Logistics, Enterprise and Organizational Modeling and Simulation, Volume 231 of the series Lecture Notes in Business

===== [原文第 8 页] =====

Information Processing, pp 75-86.

6. Araujo, L.C. (2015): An Ontology-Based Language to Formalize Discourses, PhD Thesis, University of Brasilia, Brazil, 2015.
7. Armstrong, D.M., A Theory of Universals, Vol. 2: Universals and Scientific Realism, Cambridge University Press, 1990.
8. Azevedo, C., Iacob, M.E., Almeida, J.P., Pires, L.F., Guizzardi, G. (2015): Modeling Resources and Capabilities in Enterprise Architecture: A Well-Founded Ontology-Based Proposal for ArchiMate, Information Systems, Oxford University Press.
9. Azevedo, C., Almeida, J.P.A., van Sinderen, M.J., Quartel, D., Guizzardi, G. (2011): An Ontology-Based Semantics for the Motivation Extension to ArchiMate, 15th IEEE International Conference on Enterprise Computing (EDOC 2011), Helsinki, Finland.
10. B. Henderson-Sellers (2012): On the Mathematics of Modelling, Metamodelling, Ontologies and Modelling Languages, Springer Briefs in Computer Science, Springer-Verlag, Heidelberg, 106 pp.
11. Barcelos, P.P.F., Santos, V.A. dos, Silva, F.B., Monteiro, M.E., Garcia, A.S. (2013): "An Automated Transformation from OntoUML to OWL and SWRL", Ontobras, pp. 130-141.
12. Barcelos, P.P.F., Guizzardi, G., Garcia, A.S., Monteiro, M.E. (2011): Ontological Evaluation of the ITU-T Recommendation G.805, 18th International Conference on Telecommunications (ICT 2011), IEEE Press, Cyprus.
13. Bauman, B.T. (2009): Prying apart semantics and implementation: generating XML schemata directly from ontologically sound conceptual models, in: Balisage Markup Conference.
14. Benevides, A.B. et al. (2010): Validating Modal Aspects of OntoUML Conceptual Models Using Automatically Generated Visual World Structures, Journal of Universal Computer Science, 16, 2904–2933.
15. Benevides, A.B., Guizzardi, G. (2009): A Model-Based Tool for Conceptual Modeling and Domain Ontology Engineering in OntoUML, 11th International Conf. on Enterprise Information Systems (ICEIS), Milan.
16. Bera, P. & Wand, Y. (2004): Analyzing OWL using a philosophy-based ontology. In Formal Ontology in Information Systems. Amsterdam: IOS Press.
17. Blackburn, M.A., Denno, P.O. (2015): Using Semantic Web Technologies for Integrating Domain Specific Modeling and Analytical Tools, Complex Adaptive Systems, San Jose, CA, November 2-4, Elsevier.
18. Bradley, F.H. (1893): Appereance and Reality, George Allen & Unwin Ltd., London.
19. Braga, B., Almeida, J.P.A., Guizzardi, G., Benevides, A.B. (2010): Transforming OntoUML into Alloy: Towards Conceptual Model Validation using a Lightweight Formal Method, Innovations in System and Software Engineering (ISSE), Springer-Verlag.
20. Brandt, P., Basten, T., Stuijk, S. (2014): ContoExam: an ontology on context-aware examinations, 8th International Conference on Formal Ontology in Information Systems (FOIS 2014), Rio de Janeiro, Brazil.
21. Buckl, S., Matthes, F., Schweda, C.M. (2011): A method to develop EA modeling languages using practice-proven solutions, ADVANCES IN ENTERPRISE ENGINEERING V, Lecture Notes in Business Information Processing, Volume 79.
22. Bunge, M. (1977): Treatise on Basic Philosophy. Vol. 3. Ontology I. The Furniture of the World. D. Reidel Publishing, New York.
23. Carbonera, J., Abel, M., Scherer, C.M.S. (2015): Visual interpretation of events in petroleum exploration: An approach supported by well-founded ontologies, Expert Systems with Applications, Volume 42, Issue 5, Pages 2749–2763.
24. Carolla, M., Spitta, T. (2014): Methodological Aspects of a Data Reference Model for Campus Management Systems, Fakultät für Wirtschaftswissenschaften, Technical Report, University of Bielefeld.
25. Carolo, F., Burlamaqui, L. (2011): Improving Web Content Management with Semantic Technologies, Semantic Technology Conference (SemTech), San Francisco.
26. Carraretto, R. (2010): A Modeling Infrastructure for OntoUML, Technical Report, Ontology and Conceptual Modeling Research Group (NEMO), Federal University of Espírito Santo, Brazil.
27. Collier, A. (1994): Critical Realism: An Introduction to Roy Bhaskar's Philosophy. London, England: Verso.
28. Costal, D., Goméz, C., Guizzardi, G. (2011): Formal Semantics and Ontological Analysis for Understanding Subsetting, Specialization and Redefinition of Associations in UML, 30th International Conference on Conceptual Modeling (ER 2011), Brussels, Belgium.
29. D. Davidson (2001): The logical form of action sentences, in: Essays on Actions and Events, Oxford University Press, ISBN 9780199246274.
30. De Souza, C.S. (2005): The Semiotic Engineering of Human-Computer Interaction, MIT Press, 2005.
31. E.J. Lowe (2006): The Four Category Ontology, Oxford University Press.
32. Evermann, J. and Wand, Y. (2001): Towards ontologically based semantics for UML constructs. In H. Kunii, S. Jajodia, and A. Solvberg, editors, Proceedings of the 20th International Conference on Conceptual Modeling (ER), Japan.
33. Gonçalves, B.N., Guizzardi, G., Pereira Filho, J.G. (2011): Using an ECG reference ontology for semantic interoperability of ECG data, Journal of Biomedical Informatics, Special Issue on Ontologies for Clinical

===== [原文第 9 页] =====

and Translational Research, Editors: Barry Smith, Werner Ceusters and Richard H. Scheuermann, Elsevier.

34. Griffo, C., Almeida, J.P.A., Guizzardi, G. (2015): Towards A Legal Core Ontology Based on Alexy's Theory of Fundamental Rights, IAIL Multi-Lingual Workshop on AI & Law (MWAIL 2015), 15th International Conference on Artificial Intelligence and Law (ICAIL 2015), San Diego.
35. Grueau, C. (2013): Towards a Domain Specific Modeling Language for Agent-Based Modeling of Land Use/Cover Change, Advances in Conceptual Modeling, Lecture Notes in Computer Science Volume 8697, 2014, pp 267-276.
36. Guarino, N., Guizzardi, G. (2015): "We Need to Discuss the Relationship": Revisiting Relationships as Modeling Constructs, 27th International Conference on Advanced Information Systems Engineering (CAISE 2015), Stockholm.
37. Guarino, N., Guizzardi, G. (2006): In the Defense of Ontological Foundations for Conceptual Modeling, Scandinavian Journal of Information Systems, Vol. 18, No. 1, ISSN 0905-0167, 2006.
38. Guarino, N., Welty, C. (2009): An Overview of OntoClean, in S. Staab, R. Studer (eds.), Handbook on Ontologies, Springer-Verlag, 2nd Edition, pp. 201-220.
39. Guerson, J., Almeida, J.P.A. (2015): Representing Dynamic Invariants in Ontologically Well-Founded Conceptual Models, In 20th International Conference, EMMSAD.
40. Guerson, J., Almeida, J.P.A., Guizzardi, G. (2014): Support for Domain Constraints in Ontologically Well-Founded Conceptual Models, 19th International Conference on Exploring Modeling Methods for Systems Analysis and Design (EMMSAD 2014), Thessaloniki, Greece.
41. Guerson, J., Sales, T.P., Guizzardi, G., Almeida, J.P.A. (2015): OntoUML Lightweight Editor: A Model-Based Environment to Build, Evaluate and Implement Reference Ontologies, 19th IEEE Enterprise Computing Conference (EDOC 2015), Demo Track, Adelaide, Australia.
42. Guizzardi, G. (2005): Ontological Foundations for Structural Conceptual Models, Telematics Instituut Fundamental Research Series, No. 015, ISSN 1388-1795, The Netherlands.
43. Guizzardi, G. (2006): Agent Roles, Qua Individuals and The Counting Problem, Invited Chapter in Software Engineering of Multi-Agent Systems, vol. IV, P. Giorgini, A. Garcia, C. Lucena, R. Choren (eds.), Springer-Verlag, 2006.
44. Guizzardi, G. (2007a): Modal aspects of object types and part–whole relations and the de re/de dicto distinction. In 19th International Conference on Advanced Information Systems Engineering (CAISE'07), Trondheim. Lecture Notes in Computer Science, Vol. 4495. Springer-Verlag.
45. Guizzardi, G. (2007b): On Ontology, ontologies, Conceptualizations, Modeling Languages, and (Meta)Models, Frontiers in Artificial Intelligence and Applications, Databases and Information Systems IV, IOS Press, Amsterdam.
46. Guizzardi, G. (2009): The Problem of Transitivity of Part-Whole Relations in Conceptual Modeling Revisited, 21st Intl. Conf. on Advanced Information Systems Engineering (CAISE'09), The Netherlands.
47. Guizzardi, G. (2010a): On the Representation of Quantities and their Parts in Conceptual Modeling, 6th International Conf. on Formal Ontology and Information Systems (FOIS'10), Toronto, Canada.
48. Guizzardi, G. (2010b): Theoretical Foundations and Engineering Tools for Building Ontologies as Reference Conceptual Models, Semantic Web Journal, Editors-in-Chief: Pascal Hitzler and Krzysztof Janowicz, IOS Press, Amsterdam.
49. Guizzardi, G. (2011): Ontological Foundations for Conceptual Part-Whole Relations: The Case of Collectives and their Parts, 23rd International Conference on Advanced Information System Engineering (CAiSE'11), London, UK.
50. Guizzardi, G. (2012): Ontological Meta-Properties of Derived Object Types, 24th International Conference on Advanced Information System Engineering (CAiSE'12), Gdansk, Poland.
51. Guizzardi, G. (2013): Ontology-Based Evaluation and Design of Visual Conceptual Modeling Languages. In: Reinhartz-Berger, I., Sturm, A., Clark, T., Cohen, S., Bettin, J. (eds.) Domain Engineering. Product Lines, Languages and Conceptual Models, p. 345. Springer, New York (2013).
52. Guizzardi, G. (2014): Ontological Patterns, Anti-Patterns and Pattern Languages for Next-Generation Conceptual Modeling, Conceptual Modeling (ER 2014), Atlanta, USA.
53. Guizzardi, G. (2015): Logical, Ontological and Cognitive Aspects of Objects Types and Cross-World Identity with applications to the theory of Conceptual Spaces, Applications of Conceptual Space: The Case for Geometric Knowledge Representation, Peter Gardenfors and Frank Zenker (Editors), Synthese Library, Dordrecht, Springer.
54. Guizzardi, G. et al. (2006): In the Defense of a Trope-Based Ontology for Conceptual Modeling: An Example with the Foundations of Attributes, Weak Entities and Datatypes, 25th International Conference on Conceptual Modeling (ER'2006), Tucson.
55. Guizzardi, G. et al. (2011): Design Patterns and Inductive Modeling Rules to Support the Construction of Ontologically Well-Founded Conceptual Models in OntoUML, 3rd International Workshop on Ontology-Driven Information Systems (ODISE 2011), London, UK.
56. Guizzardi, G. et al. (2013a): Towards Ontological Foundations for the Conceptual Modeling of Events, 32nd International Conf. on Conceptual Modeling (ER 2013), Hong Kong, 2013.
57. Guizzardi, G., Almeida, J.P.A., Guarino, N., Carvalho, V.A. (2015): Towards an Ontological Analysis of Powertypes, International Workshop on Formal Ontologies for Artificial Intelligence (FOFAI 2015), 24th International Joint Conference on Artificial Intelligence (IJCAI 2015), Buenos Aires.

===== [原文第 10 页] =====

58. Guizzardi, G., Falbo, R.A., Guizzardi, R.S.S. (2008): Grounding Software Domain Ontologies in the Unified Foundational Ontology (UFO): The case of the ODE Software Process Ontology, 11th Iberoamerican Conference on Software Engineering (CIbSE 2008), Recife.
59. Guizzardi, G., Halpin, T. (2008): Ontological Foundations for Conceptual Modeling. Applied Ontology, v. 3, p. 91-110.
60. Guizzardi, G., Herre, H., Wagner, G. (2002a): On the General Ontological Foundations of Conceptual Modeling, 21st International Conf. on Conceptual Modeling (ER 2002), Tampere.
61. Guizzardi, G., Herre, H., Wagner, G. (2002b): Towards Ontological Foundations for UML Conceptual Models. 1st International Conference on Ontologies Databases and Applications of Semantics (ODBASE), USA.
62. Guizzardi, G., Lopes, M., Baião, F., Falbo, R. (2010): The role of foundational ontologies for domain ontology engineering: an industrial case study in the domain of oil and gas exploration and production, International Journal of Information Systems Modeling and Design, ISSN 1947-8186.
63. Guizzardi, G., Sales, T.P. (2014): Detection, Simulation and Elimination of Semantic Anti-Patterns in Ontology-Driven Conceptual Models. Proc. of 33rd International Conf. on Conceptual Modeling (ER 2014), Atlanta.
64. Guizzardi, G., Wagner, G., Guarino, N., van Sinderen, M. (2004a): An Ontologically well-Founded Profile for UML Conceptual Models, 16th International Conference on Advanced Information Systems Engineering (CAiSE), Latvia.
65. Guizzardi, G., Wagner, G., Herre, H. (2004b): On the Foundations of UML as an Ontology Representation Language. In Proceedings of 14th International Conference on Knowledge Engineering and Knowledge Management (EKAW), Springer-Verlag, Berlin, Lecture Notes in Computer Science.
66. Guizzardi, G., Wagner, G. (2008): What's in a relationship: an ontological analysis, Conceptual Modeling (ER 2008), Barcelona, Spain, in: LNCS 5231, 2008, pp. 83–97.
67. Guizzardi, G., Wagner, G. (2010): Towards and Ontological Foundation of Discrete Event Simulation, 16th International Winter Simulation Conference, Baltimore, USA, 2010.
68. Guizzardi, G., Wagner, G. (2011a): Towards and Ontological Foundation of Agent-Based Simulation, 17th International Winter Simulation Conference (WSC 2011), Phoenix, USA.
69. Guizzardi, G., Wagner, G. (2011b): Can BPMN be used for Simulation Models?, 7th International Workshop on Enterprise & Organizational Modeling and Simulation (EOMAS 2011), together with the 23rd International Conference on Advanced Information System Engineering (CAiSE'11), London, UK.
70. Guizzardi, G., Wagner, G. (2012): Conceptual Simulation Modeling with OntoUML, Proceedings of the 2012 Winter Simulation Conference, Berlin, Germany.
71. Guizzardi, G., Wagner, G. (2013): Disposition and Causal Laws as the Ontological Foundation of Transition Rules in Simulation Models, Proceedings of the 2013 Winter Simulation Conference, Washington DC, USA.
72. Guizzardi, G., Zamborlini, V. (2014): Using a Trope-Based Foundational Ontology for Bridging different areas of concern in Ontology-Driven Conceptual Modeling, Science of Computer Programming.
73. Guizzardi, G., Ferreira Pires, L., van Sinderen, M. (2005): An Ontology-Based Approach for Evaluating the Domain Appropriateness and Comprehensibility Appropriateness of Modeling Languages, ACM/IEEE 8th International Conference on Model Driven Engineering Languages and Systems, Montego Bay, Jamaica, Lecture Notes in Computer Science LNCS 3713, Springer-Verlag.
74. Guizzardi, G., Wagner, G. (2004): On A Unified Foundational Ontology and some Applications of it in Business Modeling, Open INTEROP Workshop on Enterprise Modelling and Ontologies for Interoperability, 16th International Conference on Advances in Information Systems Engineering (CAiSE), Latvia.
75. Guizzardi, R., Li, F-L, Borgida, A., Guizzardi, G., Horkoff, J., Mylopoulos, J. (2014): An Ontological Interpretation of Non-Functional Requirements, 8th International Conference on Formal Ontology in Information Systems (FOIS 2014), Rio de Janeiro, Brazil.
76. Guizzardi, R.S.S., Franch, X., Guizzardi, G. (2012): Applying a Foundational Ontology to Analyze the i* Framework, 6th International Conference on Research Challenges in Information Systems (RCIS 2012), Valencia, Spain.
77. Guizzardi, R.S.S., Franch, X., Guizzardi, G., Wieringa, R. (2013b): Ontological Distinctions between Means-End and Contribution Links in the i* Framework, 32nd International Conference on Conceptual Modeling (ER 2013), Hong Kong.
78. Guizzardi, R.S.S., Guizzardi, G. (2010): Ontology-based transformation framework from tropos to AORML, in: Social Modeling for Requirements Engineering, in: Cooperative Information Systems Series, MIT Press, Boston.
79. Halpin, T. (2010): Object-Role Modeling: Principles and Benefits, International Journal of Information Systems Modeling and Design, Vol. 1, No. 1, IGI Global, pp. 32-54.
80. Halpin, T. & Morgan, T. (2008): Information Modeling and Relational Databases, 2nd edition, Morgan Kaufmann.
81. Heller, B., Herre, H. (2004): Ontological Categories in GOL. Axiomathes 14: 71-90, Kluwer Academic Publishers.
82. Heller, B., Herre, H., Burek, P., Loebe, F., Michalek, H. (2004): General Ontology Langauge (GOL) – A Formal Framework for Building and Representing Ontologies, Onto-Med Report, Nr. 7. Research Group

===== [原文第 11 页] =====

Ontologies in Medicine, University of Leipzig.

83. Henderson-Sellers, B. et al. (2014): An ontology for ISO software engineering standards: 1) Creating the infrastructure. Computer Standards & Interfaces 36(3): 563-576.
84. Hitchman, S. (2003): An interpretive study of how practitioners use entity-relationship modeling in a ternary relationship situation, Comm. Assoc. for Inf. Systems, 11, 451-485.
85. Kent, W. (1978): Data and Reality, Elsevier Science.
86. Masolo, C., Borgo, S., Gangemi, A., Guarino, N., Oltramari, A. (2003): Ontology Library, WonderWeb Deliverable D18.
87. Masolo, C., Guizzardi, G., Vieu, L., Bottazzi, E., Ferrario, R. (2005): Relational Roles and Qua Individuals, AAAI Fall Symposium on Roles, an Interdisciplinary Perspective, Virginia, USA.
88. Mealy, G.H. (1967): Another Look at Data, AFIPS Conference Proceedings, Volume 31, Washington, DC: Thompson Books, London: Academic Press, 525-534.
89. Moreira, J. et al. (2014): OntoWarehousing – Multidimensional Design Supported by a Foundational Ontology: A Temporal Perspective, Data Warehousing and Knowledge Discovery, Lecture Notes in Computer Science Volume 8646, pp 35-44.
90. Moreira, J. et al. (2015): Developing Situation-Aware Applications for Disaster Management with a Distributed Rule-Based Platform, Proceedings of the RuleML 2015 Doctoral Consortium, 9th International Web Rule Symposium (RuleML 2015), Berlin.
91. Moretto, C., Barcellos, M.P. (2014): A Levels-based Approach for Defining Software Measurement Architectures, CLEI Eletronic Journal, vol. 17, no. 3, Montevideo.
92. Mylopoulos, J., Conceptual modeling and Telos (1992): In P. Loucopoulos & R. Zicari (eds.), Conceptual Modeling, Databases, and CASE (Chapter 2, pp. 49–68). Wiley.
93. Nardi, J.C., de Almeida Falbo, R., Almeida, J.P.A., Guizzardi, G., Pires, L.F., van Sinderen, M.J., Guarino, N., Fonseca, C.M. (2015): A Commitment-based Reference Ontology for Services, Information Systems, Elsevier.
94. Nijenhuis, C.F. (2011): Automatic generation of graphical domain ontology editors, University of Twente.
95. Nunes, R.P., et al. (2015): Measurement Ontology Pattern Language Applied to Network Performance Measurement, Brazilian Seminar on Ontological Research (Ontobras 2015), São Paulo, Brazil, 2015.
96. Olivé, A. (2007): Conceptual Modeling of Information Systems. Springer.
97. Parsons, T. (1990): Events in the Semantics of English: A Study in Subatomic Semantics, MIT Press, Cambridge, MA.
98. Pereira, L.D., Calhau, R.F., Santos Junior, P.S., Costa, M.B. (2015): Ontologia de Domínio de Doação de Órgãos e Tecidos para apoio a Integração Semântica de Sistemas (A Domain Ontology for Organ and Tissue Donation and its Support for Semantic System Integration), 18th Ibero-American Conference on Software Engineering (CIbSE 2015).
99. Pergl, R., Sales, T.P., Rybola, Z. (2013): Towards OntoUML for Software Engineering: from Domain Ontology to Implementation Model, Model and Data Engineering, Volume 8216 of the series Lecture Notes in Computer Science, pp 249-263.
100. Ruy, F.B., Reginato, C.C., Santos, V.A., Falbo, R. de A., Guizzardi, G. (2015): Ontology Engineering by Combining Ontology Patterns. 34th International Conference on Conceptual Modeling (ER'2015), Stockholm, Sweden.
101. Salles, T.P., Guizzardi, G. (2015): Ontological Anti-Patterns: Empirically Uncovered Error-Prone Structures in Ontology-Driven Conceptual Models, Data & Knowledge Engineering (DKE) Journal, Elsevier.
102. Santos Junior, P.S., Almeida, J.P.A., Guizzardi, G. (2013): An Ontology-Based Analysis and Semantics for Organizational Structure Modeling in the ARIS Method. Information Systems (Oxford).
103. Santos, Jr., P.S., Almeida, J.P.A., Guizzardi, G. (2010): An Ontology-Based Semantic Foundation for ARIS EPCs, 25th ACM Symposium On Applied Computing (ACM SAC 2010), Sierre, Switerland.
104. Serra, S.M.S.C., et al. (2012): A Foundational Ontology to Support Scientific Experiments, Proceedings of Joint V Seminar on Ontology Research in Brazil and VII International Workshop on Metamodels, Ontologies and Semantic Technologies.
105. Shekhovtsov, V.A., Mayr, H.C. (2014): Managing Quality Related Information in Software Development Processes, Proceedings of the CAiSE 2014 Forum, 26th International Conference on Advanced Information Systems Engineering (CAiSE 2014), Thessaloniki, Greece, June 18-20.
106. U.S. Department of Defense (2011): Data Modeling Guide (DMG) for an Enterprise Logical Data Model (ELDM), available online: http://www.omgwiki.org/architecture-ecosystem/lib/exe/fetch.php?media=dmg_for_enterprise_ldm_v2_3.pdf.
107. Veres, C., Hitchman, S. (2002): Using Psychology to Understand Conceptual Modeling, 10th European Conference on Information Systems (ECIS 2002), Poland.
108. Veres, C., Mansson, G. (2005): Cognition and Modeling: Foundations for Research and Practice, Journal of Information Technology Theory and Application, v. 7, n. 1, 93-10.
109. Wand, Y., Storey, V.C., Weber, R. (1999): An ontological analysis of the relationship construct in conceptual modeling. ACM Trans. on Database Systems, 24(4): 494–528. Dec.
110. Wand, Y. & Weber, R. (1989): An ontological evaluation of systems analysis and design methods. In Falkenberg, E.D. & Lindgreen, P. (eds.), Information System Concepts: An In-depth Analysis, North-

===== [原文第 12 页] =====

Holland.

111. Wand, Y., Weber, R. (1990): An Ontological Model of an Information System. IEEE Trans. Software Eng. 16(11): 1282-1292.
112. Weber, R. (1997): Ontological Foundations of Information Systems, Coopers & Lybrand, Melbourne.
113. Weber, R., Zhang, Y. (1991): An Ontological Evaluation of NIAM's Grammar for Conceptual Schema Diagrams (1991). ICIS 1991 Proceedings. Paper 48.
114. Werlang, R. (2015): Ontology-based approach for standard formats integration in reservoir modeling, M.Sc. Thesis, Federal University of Rio Grande do Sul.
115. Zamborlini, Guizzardi, G. (2010): On the representation of temporally changing information in OWL, in: 15th IEEE International Enterprise Computing Conference (EDOC 2010) Workshop Proceedings, Vitória, Brazil.
