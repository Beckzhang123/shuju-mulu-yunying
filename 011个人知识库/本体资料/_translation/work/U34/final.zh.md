# 基本法律概念的 LKIF Core 本体

> 原文：LKIF Core 本体论文 (Hoekstra, LOAIT 2008).pdf ｜ 来源：ceur-ws.org ｜ 原文页数：21 页

===== [原文第 1 页] =====

（译注：原文各页页眉为论文题名 "The LKIF Core Ontology of Basic Legal Concepts" 或作者名 "Hoekstra, Breuker, Di Bello, Boer" 及原文页码（43–63），属版式重复元素，译文不再逐页保留。）

基本法律概念的 LKIF Core 本体

Rinke Hoekstra、Joost Breuker、Marcello Di Bello、Alexander Boer

阿姆斯特丹大学莱布尼茨法学中心（Leibniz Center for Law, University of Amsterdam）

breuker@science.uva.nl, hoekstra@uva.nl, mbello@science.uva.nl, aboer@uva.nl

**摘要**：本文描述一个法律核心本体（legal core ontology），它是一个面向法律知识系统的通用架构的组成部分，该架构将使现有法律知识系统之间的知识交换成为可能。这一法律知识交换格式（Legal Knowledge Interchange Format，LKIF）正在 Estrella 项目中开发，具有两大作用：1）翻译以不同表示格式与形式体系书写的法律知识库；2）作为一种知识表示形式体系，构成开发法律知识系统的更大架构的一部分。法律（核心）本体在把现有法律知识库翻译为其他表示格式——特别是翻译为 LKIF、作为清晰知识服务（articulate knowledge serving）的基础——的过程中能够发挥重要作用。我们描述 LKIF 核心本体所依据的方法论，介绍其定义的概念，并讨论其在一份欧盟指令形式化中的使用。

**关键词**：本体、法律本体、法律概念、LKIF、知识表示、框架

## 1. 引言

本文描述一个法律核心本体，它是一个面向法律知识系统的通用架构的组成部分，该架构将使现有法律知识系统之间的知识交换成为可能。这一法律知识交换格式（LKIF）目前正在 Estrella 项目中开发。（脚注 1：Estrella 是欧盟第六框架项目（IST-2004-027665）。另见 http://www.estrellaproject.org。本文所述的观点与工作仅代表作者本人。）LKIF 有两大作用：实现以不同表示格式与形式体系书写的法律知识库之间的翻译；其次，作为一种知识表示形式体系，构成开发法律知识系统的更大架构的一部分。LKIF 的这些用例把我们带到易处理性（tractability）与表达力（expressiveness）之间的经典权衡面前，如同 KIF（Knowledge Interchange Format，（Genesereth and Fikes, 1992））的情形。一个附加要求是 LKIF 应符合当前的语义网（Semantic Web）标准，以便经由网络提供法律信息服务：LKIF 的核心由 OWL-DL 与 SWRL 的组合构成，提供一种经典的混合式解决方案。这两个形式体系究竟应如何结合，仍然是 LKIF 开发中的一个重要问题，详情请读者参阅（Boer et al., 2007）。

===== [原文第 2 页] =====

提出 SWRL 的 OWL-DL 子集作为核心，并不使 LKIF 成为一个面向法律知识与推理而调优的形式体系：我们如何把"L"装进 LKIF？要使 LKIF"法律化"，需要从两个方面加以约束。第一个方面是一个控制推理的元组件（meta-component），以使推理面向典型的法律任务。例如，法律评定（legal assessment）与法律论辩（argumentation）为法律推理提供控制结构，对从法律知识库中获取的知识提出特定要求。第二个约束不是专门针对法律推理，而是针对法律知识。典型的法律概念之间可能存在强关联，从而为计算等价关系（释义）与蕴涵提供基础。例如，通过把义务（obligation）表示为禁止（prohibition）的对立面，一个（法律）知识系统就能做出专门针对这些术语的推理。在我们看来，专门化的法律推理应当基于本体中相关概念的定义。概念定义应当把所有必要且充分的相互关系显式化；推理引擎随之便能生成全部被蕴涵的结论。（脚注 2：对于以 OWL-DL 表述的本体，这些推理引擎是描述逻辑分类器，例如 Pellet，http://pellet.owldl.com/）

法律本体在把现有法律知识库翻译为其他表示格式的过程中能够发挥重要作用，尤其是翻译为 LKIF、作为清晰知识服务的基础。与不同自然语言之间的翻译类似，一种形式化的"句法"翻译可能与原知识表示所隐含的语义相冲突。本体作为术语语义的表示，使我们能够追踪术语在知识库中的使用。此外，且更重要的是，本体能够支持法律领域中知识获取与建模的过程。定义诸如"规范（norm）""法官""责任（liability）""文件""请求权（claim）"之类的概念，有助于使知识获取过程结构化。早期经验（如（Breuker and Hoekstra, 2004b; Breuker and Hoekstra, 2004a））表明，可以为法律本体中主要类别的区分给出一个常识性基础。

以下各节描述 LKIF 核心本体开发所依托的理论与方法论框架（第 2、3 节）。第 4 节描述本体的各个模块，并介绍其中最重要的概念。第 5 节给出本体在一份法规形式化中使用的一个例子。

===== [原文第 3 页] =====

## 2. 框架与本体

我们坚持一种对"本体应包含什么"的相当严格的看法：术语性知识（terminological knowledge），即概念的内包式（intensional）定义，表示为我们借以解释世界的类。术语性知识（T-Box）与断言性知识（A-Box）之间的区分早已存在很长时间。通常，术语性知识是通用知识，而断言性知识描述某个世界的（实际）状态：情境（situations）与事件（events）。然而，这些被断言的状态可以泛化为与特定情境相关的典型模式。诚然，如果经验反复出现并具有可辩护的结构，把这些结构存储为通用描述显然是划算的，因为它们免费提供了一条可预期的事件进程。在餐馆进餐就是一个典型例子，它在七十年代被用来说明以剧本（scripts；（Schank and Abelson, 1977））或"框架"（frames；（Minsky, 1975））表示的知识这一概念。这类通用知识确实植根于术语性知识，但组织结构不同：本体具有分类体系式的结构，而框架由部分学（mereological）关系与依赖关系主导。

最后，把框架（frameworks）与严格意义上的本体区分开来的一个重要理由是：框架往往蕴含认识角色（epistemic roles），需要超越 OWL-DL 推理器所能提供服务的推理架构（例如元级推理）。应当注意，框架是通用的，即它们充当为特定情境而实例化的预先规定的模式。我们区分出以下几类框架：

**情境框架（Situational frameworks）** 情境框架是在反复出现的情境中实现某个目标的计划（plans）的刻板结构。煮咖啡可以是这样一个计划。不过，这些计划也可能涉及有多个行动者参与的交易。例如，"在餐馆进餐"（Eating-in-a-restaurant）的定义把顾客的行动（点单、付款）与服务人员的行动（记录、上菜）之间的依赖关系作为其主要结构。这是该概念的内部结构，但在此类框架式概念之间建立类—子类关系通常并无意义。"在餐馆进餐"并不是"进餐"（Eating）的某个自然子类，它指的是"进餐如何被置于餐馆情境之中"的某个典型模型。我们可以引入进餐情境的无穷增殖，比如"在家进餐""与家人进餐"等，但这些情境并无根本差异，参见（Bodenreider et al., 2004; Breuker and Hoekstra, 2004a）。（脚注 3：下文中所有概念均以大写字母开头，属性与关系则不然。）

===== [原文第 4 页] =====

在法律世界中，此类情境框架可以在程序法（"形式"法）的条文中预先规定。尽管刻板计划（"惯例"）与规定的计划在正当性来源上有所差异——理性 vs. 权威——它们的表示却在很大程度上类似。类似地，法律规范把通用的情境描述与某个特定状态或行动结合在一起，而描述由一个道义词加以限定。例如，"车辆应靠道路右侧行驶"这一规范陈述的是：车辆靠右行驶的情境是受义务约束的。

**部分学框架（Mereological frameworks）** 许多实体——对象与过程皆然——常常拥有部分：它们是复合物。把一种部分学（part-of）视角纳入概念定义颇具诱惑力。例如，把汽车定义为至少有三个、通常有四个轮子，并且至少有一个发动机。然而，对其全部部件与连接的完整结构描述，超出了"汽车本质上是什么"。部分学框架以五花八门的名目出现：结构模型、配置、设计等。可以说，部分学框架与一个术语的定义性描述（本体）之间的区分有时非常微妙。例如，若要把自行车与三轮车区分开来，就必须把轮子的基数用作定义性属性，因为它们对自行车的本性至关重要。另一方面，一棵树可能有多少枝杈，几乎不能提供"树是什么"的任何信息。

**认识论框架（Epistemological frameworks）** 推理结构常被表示为推理步骤之间相互依赖关系的认识论框架。典型例子是问题求解组件库中的问题求解方法（problem solving methods，PSM）（Breuker and Van de Velde, 1994; Motta, 1999; Schreiber et al., 2000）。问题求解方法不仅是对问题的分解，还通过评估达成（子）目标的成败来控制推理的做出。PSM 有两个主要组件：某种用于选择或生成候选解（假设）的方法，以及某种用于检验这些解是否成立的方法。解之成立，可能是因为它们满足了全部规定的要求（约束），也可能是因为它们与经验数据相吻合（"解释"了经验数据）。（脚注 4：尽管术语 "reasoning" 与 "inference" 常被当作大致同义的词使用，我们想把 inference（推理）一词保留用于：在给定推理引擎的条件下，把知识库中隐含的东西显式化。）

===== [原文第 5 页] =====

这种对知识之使用、其认识论地位（如假设 vs. 结论）以及方法中不同步骤之间依赖关系的关注，是认识论框架的特征所在。认识论框架可以比 PSM 更抽象。例如，作为核心本体提出的"法律功能本体"（Functional Ontology of Law）就是一个认识论框架，它把法律描述为社会中的一种控制系统（Valente, 1995; Breuker et al., 2004）。

## 3. 方法论

LKIF 的构建遵循了多种本体工程方法论的组合。早在九十年代中期，人们对一门根基扎实的方法论的需要就已有所认识，最著名的如（Gruber, 1994; Grüninger and Fox, 1995; Uschold and King, 1995; Uschold and Grüninger, 1996），以及后来的（Fernández et al., 1997）。这些方法论承接了知识获取方面的早期经验，如 CommonKADS 方法（Schreiber et al., 2000）等，但也吸收了来自朴素物理学与认知科学的思考，分别如（Hayes, 1985）与（Lakoff, 1987）。

（Hayes, 1985）描述了一条开发大规模朴素物理学知识库的途径。他的途径并非相当形而上学的自顶向下构建，而是从识别相对独立、紧密关联的概念簇入手。这些簇可以在后期加以整合，或以不同的组合方式使用，从而比单体式本体更为灵活。此外，把（初始）开发约束在簇之内，本体的各种——往往相互竞争的——需求也就更易管理。

（Hayes, 1985）提案的领域涉及相对良构的物理学领域，而常识与法律的结合并不能直接为簇的识别提供一个显然的起点。换言之，对于 LKIF core，我们无法从常识与法律术语之间一块预先确立的中间地带切分出簇。此外，该领域也未提供一个相对稳定的顶层可供自顶向下的开发发端。

（Uschold and King, 1995）是第一批在本体开发语境中使用"middle-out"（中间向外）一词的学者，他们强调应先定义每个簇中最"基本"的术语，再继续处理簇内更抽象与更具体的术语。这一基本层次（basic level）的概念取自（Lakoff, 1987），后者描述了人类认知中的范畴化理论。在本体工程语境中（Uschold and King, 1995; Lakoff, 1987, pp. 12–13），最相关的是基本层次范畴化（basic-level categorisation）、基本层次优先性（basic-level primacy）与功能体现（functional embodiment）。范畴的组织方式是：认知上基本的范畴位于分类体系的"中部"，泛化自该基本层次"向上"进行，而特化

===== [原文第 6 页] =====

则"向下"进行。此外，这些范畴在（其中包括）知识组织、认知加工的便利性与语言表达的便利性方面，具有功能上与认识上的首要性。基本层次概念作为正常活动的一部分被自动地、无意识地、不费明显力气地使用。它们所具有的心理地位，不同于、也重要于那些仅被有意识思考的概念。

针对 LKIF 本体的目的，我们对（Hayes, 1985; Uschold and Grüninger, 1996）的方法论做了些许调整。我们基于（Gruber, 1993; Uschold and Grüninger, 1996）为 LKIF 本体的开发确立了设计准则。这些准则贯穿以下各阶段加以落实：确定目的与范围、本体捕获与编码、与既有本体集成、评估。下一节描述这些阶段在 LKIF Core 语境中如何落到实处。此外，第 5 节描述了本体投入实际使用的一个例子。

## 4. 模块与大纲

本节描述上一节所述方法论如何应用于 LKIF Core 的开发。我们首先描述构建与聚类阶段，随后讨论我们曾考虑纳入的既有本体，并描述本体各模块中定义的概念。

### 4.1. 本体捕获

LKIF Core 本体应当包含"法律的基本概念"。至于以何种词汇表为目标，则取决于（潜在的）用户。我们识别出三大用户群体：公民、法律从业者与法律学者。尽管法律从业者对法律词汇表的使用远比外行精确和审慎，但看来就其中大多数术语而言，仍存在足够的共同理解，可以把它们大体上当作相似的术语来对待（Lame, 2006）。尽管如此，若干基本术语具有特定的法律技术含义，例如"责任"（liability）与"法律事实"（legal fact）。我们纳入了这些技术术语，因为它们或许能把握法律中术语的"本质"抽象含义，也因为这些术语可用来组织那些被更普遍理解的法律术语。

Estrella 联盟包括了这三类专家的代表。我们请每个伙伴提供其法律概念的"前 20 名"（top-20）

===== [原文第 7 页] =====

清单。与我们从文献（判例法学与法律教科书）中收集的术语合并后，我们得到了一份约 250 个术语的清单。由于这样的数目作为建模的基础集合是无法管理的，我们请伙伴在五个尺度上评估清单中的每个术语：抽象层次、与法律领域的相关性、术语属于法律而非常识的程度、术语属于通用法律术语（相对于某个法律子领域特有的术语）的程度、以及专家认为该术语应当被纳入本体的程度。所得评分被用来选出由 50 个术语构成的初始集合，外加从其他本体复用的术语（见 4.2 节），并构成簇的识别与 LKIF Core 本体开发的基础。

### 4.2. 其他本体

我们原本期望能够从既有的、包含法律术语的核心本体或上层本体中复用术语与定义，例如（Casanovas et al., 2006）所列的那些。不幸的是，可复用与可借鉴之处的数量相当有限。我们咨询了以下面向法律的核心本体，既着眼于它们对为 LKIF Core 构建一个连贯顶部（top）的潜在贡献，也特别关注其中已经表示的法律术语。

LKIF 本体核心概念的意向（intentional）性质（参见如 4.3.2、4.3.3 节）凸显了它与其他更偏向（元）物理的上层本体（如 SUMO（脚注 5：Suggested Upper Merged Ontology；http://ontology.teknowledge.com）、Sowa 的上层本体（Sowa, 2000）与 DOLCE（脚注 6：Descriptive Ontology for Linguistic and Cognitive Engineering；http://www.loa-cnr.it/DOLCE.html）（Gangemi et al., 2002））之间的区分，但与（Dennett, 1987）所述意向立场（intentional stance）、设计立场（design stance）与物理立场（physical stance）之间的区分显示出相似之处。由于其中一些上层本体（SUMO、Sowa）不具备常识基础——例如心理实体与社会实体表示贫乏——它们既不能用作 LKIF Core 的顶部，也不能充当法律术语描述的来源。CYC（脚注 7：www.cyc.com）本体与 DOLCE 的上部（Gangemi et al., 2003; Massolo et al., 2002）号称具有常识视角，但这一常识视角与其说基于经验证据，不如说基于个人直觉。相反，LRI-Core 在很大程度上以认知科学的经验研究为基础，并被定位为面向法律的核心本体。然而，这个法律核心本体中典型法律概念的数量少得令人失望。尽管如此，其顶部结构对构建 LKIF 具有价值，详见第 4 节。法律论述语言（Language for Legal Discourse；（McCarty, 1989），LLD）是在法律推理语境中用公式与规则定义法律概念的首次尝试。严格说来，LLD 不是本体而是框架，但它是法律术语及其定义的一个相对丰富的来源。核心法律本体（Core Legal Ontology，CLO）被用于支持法律领域本体的构建（Gangemi et al., 2005）。CLO 基于 DOLCE+ 中定义的形式属性来组织法律概念与关系。尽管其目的与层次划分与 LRI-Core 大体相似，二者的顶部结构却差别甚大。
===== [原文第 8 页] =====

```
legal_role
time
role action process mereology top
norm
core legal_action expression place
time_modification
rules
```

[图 1：LKIF Core 模块间的依赖关系，图见原文档]

## 4.3. 本体模块

来自需求阶段的术语清单与洞见产生了一组本体模块，其中每个模块表示一个相对独立的概念簇：表达（expression）、规范（norm）、过程（process）、行动（action）、角色（role）、处所（place）、时间（time）与部分学（mereology）（Breuker et al., 2006; Breuker et al., 2007）。这些簇中的概念以 OWL-DL、按"中间向外"的方式加以形式化：对每个簇，最核心的概念最先被表示出来。（脚注 8：我们同时使用了 TopBraid Composer（http://www.topbraidcomposer.com）与 Protégé 3.2/4.0（http://protege.stanford.edu）。）

讨论、进一步的文献研究以及对既有本体的考量，使最初的簇集合扩展为 14 个模块（见图 1），其中每个模块描述一组来自法律领域与常识领域、彼此密切相关的概念。尽管如此，我们保留了当初用于识别这些簇的各视角，因为其解释与正当性论证对当前版本的本体仍然有效且适用。我们可以在本体中区分出三个层次：顶层（top level，4.3.1 节）、意向层（intentional level，4.3.2 节）与法律层（legal level，4.3.3 节）。

### 4.3.1. 要事优先：顶层

对任何具有法律意义的事实、事件或情境的描述，都需要对它们所处情境的一种基本概念化：即作为背景、作为画布的物理世界。位置、时间、部分与变化等基本概念，在哪怕最简单的法律叙述中也是不可或缺的。本体的顶层簇提供了这些概念的（原始性）定义，这些定义继而被用于在其他模块中定义更具意向性与法律性的概念。LKIF 本体最一般的类借自 LRI Core。我们区分心理概念、物理概念与抽象概念，以及发生体（occurrences）（图 2）。

===== [原文第 9 页] =====

```
owl:Thing
Mental_Concept Occurrence Physical_Concept Abstract_Concept
Mental_Object Spatio_Temporal_Occurrence
```

[图 2：Top 模块中定义的概念，图见原文档]

部分学关系使我们能够定义部分与整体，得以表达面向系统视角的概念视图，例如功能分解与 containment（包含）（图 3）。此外，它们构成处所（places，位置）以及时间中的时刻与区间的定义基础。

LKIF Core 中关于处所的本体基于（Donnelly, 2005）的工作，采用了可上溯至艾萨克·牛顿的相对处所与绝对处所之分。相对处所通过参照某个事物来定义，而绝对处所是绝对空间的组成部分，与其他绝对处所之间具有固定的空间关系。处所模块中所定义概念的概览见图 3。Location_Complex（位置复合体）是共享一个参照位置的一组处所。

在此模块定义的属性中，meet（相接）是最基本的，因为它被用来定义许多其他属性，例如 abut、cover、coincide 等。关于这些及其他关系的更深入讨论，见（Breuker et al., 2007; Donnelly, 2005）。当前版本的处所本体没有定义可用于表达方向与朝向的概念和关系。

与（Donnelly, 2005）的处所理论密切相关的是 Allen 的时间理论（Allen, 1984; Allen and Ferguson, 1994）。我们采用他的理论，并区分区间（Interval）与时刻（Moment）这两个基本概念。区间具有一定的延展（时长），可以包含其他区间与时刻。时刻是时间中的点，它们是原子性的，既没有时长，也不包含其他时间性发生体（见图 4）。

时间性发生体之间的关系正是定义时间的东西。与（Donnelly, 2005）一样，（Allen, 1984）采用 meet 关系来定义两个直接相邻的时间性发生体。我们称这一关系

===== [原文第 10 页] =====

```
owl:Thing
Occurrence
Location_Complex Spatio_Temporal_Occurrence spatial_reference Abstract_Concept
location_complex
Comprehensive_Place Place Whole
part_of disjoint_with
Relative_Place
Part Composition Atom
disjoint_with
Absolute_Place Pair
```

[图 3：处所与部分学相关概念，图见原文档]

为 immediately_before（直接先行），因为时间上的 meet 关系只在单一方向上成立，并且是不对称的。该属性被用来定义其他时间关系，例如 before、after、during 等。

有了这些类与属性，我们引入（非自愿的）变化的概念。过程本体依赖对时间与处所的描述来表示变化的时长与位置。一个变化（Change）本质上是变化前与变化后情境之间的差异。它可以是功能上连贯的一个或多个其他变化的聚合体。更具体地，我们区分启动（Initiation）、持续（Continuation）与终止（Termination）变化。

按照某种配方或规程而发生的变化，即出自因果必然性的变化，是过程（Processes）；它们引入因果传播。与变化不同，过程在时间与空间中是有界的：它们有时长，在特定时间与处所发生。我们进一步区分作用于物理对象（Physical_Objects）的物理过程（Physical_Processes）。此外，在这一层次上我们不承诺任何特定的因果理论或因果传播理论。

### 4.3.2. 意向层

法律推理建立在一个关于智能行为及其预测与解释的常识模型之上。毕竟，唯有理性行动者（rational agents）的行为才能受到法律的有效影响。意向层的各模块包含描述这种行为（即由处于某种角色（Role）之中的行动者（Agents）所实施的行动（Actions））所必需的概念与关系，这些行为正是受法律管辖的对象。此外，该层还引入了描述这些行动者心理状态的概念，例如他们的意图（Intention）或信念（Belief），以及行动者之间借助表达（Expressions）进行的交流。

行动者这个类被定义为可以充当某个意向行动之 actor（实施者）的所有事物的集合：他们实施行动，并且

===== [原文第 11 页] =====

```
...
Physical_Concept
...
... ... Physical_Object
... Spatio_Temporal_Occurrence
disjoint_with
Composition Temporal_Occurrence immediately_afterimmediately_before Temporal_Occurrence Change
resource
Pair component Interval Atom Process Termination Continuation Initiation
disjoint_with
Pair_Of_Periods Moment Physical_Process
```

[图 4：与时间和变化相关的概念，图见原文档]

对该行动所致的任何效果潜在地承担责任（见图 5）。行动是过程，是由某个怀有促成该变化之意图的行动者所实施的变化。因为行动是过程，它们可以成为因果传播的一部分，使我们能够从效果回溯推理到行动者。行动可以是创造性的：它们发起某个事物的产生，或者相反。此外，行动往往是对某个其他行动的直接反应（reaction）（见图 5）。

行动者是行动之某个预期结果的媒介（medium）：行动总是意向性的。行动者所持的意图通常伴随着某种"预期结果将会被促成"的期待：行动者相信这一期待。一个行动者被期望或被允许实施的行动，受该行动者权能（competence）的约束，权能有时表现为指派给行动者的角色。

我们区分人（persons）——诸如"Joost Breuker"与"教皇本笃十六世"这样的个体行动者——与组织（Organisations）——其他组织或人的聚合体，它们"如一体般"行动，例如"荷兰政府"与"怀疑论者协会"。人造物（Artefacts）是为特定目的而设计的物理对象，即在特定一组行动中充当工具以执行某种功能（Function）的对象，例如"锤子"与"投矛器（Atlatl）"（脚注 9：投矛器（atlatl）是一种利用杠杆作用在投掷长矛时获得更大速度的工具，见 http://en.wikipedia.org/wiki/Atlatl）。人也是物理对象，但并非被设计出来的（尽管有人可能持相反意见），因而被归入自然物（Natural_Objects）类之下。注意，自然物同样可以充当工具或武器，典型例子是石头，但它们并非为该特定目的而设计。

角色（roles）这一概念在近来关于本体的讨论中占有重要位置（Steimann, 2000; Masolo et al., 2004; Guarino and

===== [原文第 12 页] =====

```
...
Physical_Object ...
Artifact ... ... Mental_Object
disjoint_with
Natural_Object Agent Process Plan
actor part disjoint_with
Person Action Collaborative_Plan
member disjoint_with
Organisation Creation Reaction Personal_Plan Transaction
```

[图 5：行动、行动者与组织，图见原文档]

Welty, 2002）。角色不仅使我们能够按对象的原型用途与原型行为为其分类，还提供了为其他行动者的行为分类的手段。它们是理解社会世界的必要组成部分，使我们能够描述社会组织、规定行动者在特定情境中的行为，并识别对"正确"行为或正常行为的偏离。的确，角色与行动是密切相关的概念：角色定义了行动者可以实施的某组行动，但反过来又由这些行动所定义。角色规定了标准的或必需的属性与行为（见图 6）。角色模块刻画了可分别由行动者与人造物扮演和持有的角色与功能，并且侧重于社会角色，而非传统的主题性角色或关系性角色。

角色之规定性品格的一个后果是：行动者会把行为上的期待与其他行动者相连接：意图与期待可以被用作智能决策与规划的模型（脚注 10：且不论这是否是一个在心理学上可信的决策说明。Daniel Dennett 的"意向立场"（Intentional Stance）概念在此语境中颇有意趣（参见（Dennett, 1987））。行动者在评估他人的行动时所采用的立场，可能至多只是偶尔应用于他们自身。）。值得注意的是，使用意图与期待有内视角与外视角两种方式。外部观察者只能依据其观察到的行动，把意图与期待归属于某个行动者。外部观察者会对"什么是正常的"做出假设，或者运用某个规范性标准来解释该行动者的行动。

===== [原文第 13 页] =====

```
Mental_Concept
Role
plays
owl:Thing Function Epistemic_Role
disjoint_with
Social_Role
```

[图 6：角色，图见原文档]

表达模块（expression module）涵盖若干处理命题态度（Propositional_Attitudes）所必需的表示原语（参见（Dahllöf, 1995））。法律推理与论辩中的许多概念和过程，只有借助命题态度才能得到解释：命题态度是一种把一个人与一个命题（Proposition）连接起来的关系性心理状态。然而，在 LKIF 的许多应用中，相关行动者对某个命题的态度可能完全无关紧要。例如，欺诈检测应用只会关心与同一命题内容相关的、可能相互矛盾的观测（observations）或期待（expectations）。命题态度的例子有信念（Belief）、意图（Intention）与愿望（Desire）。每一种都是某个行动者所持心理模型的一个组件。被交流的态度（communicated attitudes）指向表达（expressions）：即经由某种媒介而外化的命题。陈述（Statement）、声明（Declaration）与断言（Assertion）是由一个行动者传达给一个或多个其他行动者的表达。这一分类 loosely 地（宽松地）基于 Searle（参见（Searle and Vanderveken, 1985））。法律情境中媒介的一个原型例子是文件（Document），作为具有法律约束力的（规范性的）陈述的载体。

当命题被用于推理时，它们具有某个认识角色（epistemic role），例如假设（Assumption）、原因（Cause）、期待（Expectation）、观测（Observation）、理由（Reason）、事实（Fact）等。一个命题在推理中所扮演的角色，不仅取决于推理的种类，还取决于对命题有效性的信任程度，以及它所处的位置（例如假设 vs. 结论）。在这一方面，表达模块是被有意地留待欠定义的。对命题态度的严格定义会将它们与某种推理理论和某种论辩理论关联起来。论辩理论由一个论辩本体提供。推理理论则取决于使用 LKIF 的推理任务类型（评定、设计、规划、诊断等），应当（在必要时）由 LKIF 的用户自行填充。

评价态度（Evaluative_Attitudes）表达的是就一个命题相对于一个或多个其他命题所作的评价，例如评价、价值陈述、价值判断、评价性概念等。也就是说，只有

===== [原文第 14 页] =====

```
... ...
Mental_Object Qualified qualitatively_comparable ...
qualifies
Proposition Qualification Medium
towards medium
... Evaluative_Proposition evaluatively_comparable Propositional_Attitude Expression Document
evaluates states
Creation Evaluative_Attitude Intention Belief Communicated_Attitude
creates
Speech_Act Declaration Promise Statement_In_Writing Assertion
```

[图 7：命题、态度与表达，图见原文档]

那种"作为指向被评价对象之态度"的限定（qualification）类型，而不是诸如玫瑰之红这类性质，后者可见于（Gangemi et al., 2002）等。特别值得关注的是限定（Qualification），它被用于基于（Boer et al., 2005）定义规范。与评价态度类似，限定表达一种判断（judgement）。然而，这一判断的主体不必是命题，而可以是任何复杂的描述（例如一个情境）。

### 4.3.3. 法律层

具有法律意义的陈述，是由自然人与法人通过公共行为（public acts）创造的。陈述的法律地位，既取决于创造该陈述的行动者种类（即 Natural_Person 还是 Legislative_Body），也取决于通过委任（mandates）、指派（assignments）与委托（delegations）而归属于该行动者的权利与权力。在法律层，LKIF 本体引入了一套完整的法律行动者与法律行动、权利与权力（经修改的（Sartor, 2006; Rubino et al., 2006）版本）、典型法律角色，以及使我们可以表达（Boer et al., 2005; Boer, 2006; Boer et al., 2007）所定义的规范性陈述的概念定义。

规范（Norm）是一种结合了两种施为意义（performative meanings）的陈述：它是道义性的（deontic），意指它是就某事物的（道德或法律上的）可接受性所作的限定；它又是指令性的（directive），意指它使言说者承担义务，去促成受话人促成那个更可接受的事物（参见（Nuyts et al., 2005）），推测是通过制裁（sanction）来实现。这两种意义不必同时出现。把一个道德限定附加于某物而不指挥任何人，是完全可能的；同样，基于道德或法律限定之外的别的理由发出指令（例如一条警告）也是可能的。

一条规范适用于（或限定）某个特定情境（受限定情境，Qualified situation），允许某个特定情境——受义务约束的（Obliged）情境或许可的（Allowed）

===== [原文第 15 页] =====

```
owl:Thing
Mental_Concept Qualified
qualifies Mental_Object Normatively_Qualified
qualifies
Qualification Norm Allowed Disallowed
allows
Permission Right Obliged
disallows
Obligation allows
equivalent_class
Prohibition
```

[图 8：限定与规范，图见原文档]

情境——并禁止某个特定情境——被禁止的（Prohibited）或 Disallowed 的情境，见图 8。受义务约束的情境与被禁止的情境都被归入规范所适用的那个情境之下。除此以外，按照定义，它们共同构成规范所适用情形的一个完整划分，即规范所适用的全部情境要么是受强制（mandated）的情形，要么是被禁止的情境。这一点对义务与禁止皆成立：它们只是用两种不同的话语方式表达同一件事。许可（permission）则不同：它允许某事，但并不禁止任何事。受强制情形的逻辑补集在此是一个反向限定的情境，关于它我们只知道它不可能受义务约束。

## 5. 让本体投入使用：交通领域

LKIF 本体不仅提供对法律领域的理论理解，其在实践中的首要用途是作为一个便于知识获取、交换与表示的工具：即对既有法律条文进行形式化。我们通过形式化关于驾驶执照的欧盟指令 2006/126（脚注 11：文本可在 http://eur-lex.europa.eu/ 在线获取。）来评估本体的使用，这是一部相对简单明了的法规，其中至少可以辨认出两类规范性陈述——定义性陈述与道义性陈述。

该欧盟指令中定义性陈述的一个例子是：

第 4(2) 条 AM 类：最高设计速度不超过 45 km/h 的两轮车辆或三轮车辆。
===== [原文第 16 页] =====

本体的 mereo（部分学）模块加上限定基数限制（qualified cardinality restriction，OWL 1.1 提供），使我们能够表达 AM 车辆有两个或三个轮子：

`AM ⊑ 2composed_of.Wheel⊔3composed_of.Wheel.`

建模"设计速度不超过 45 km/h"则更具挑战性，因为它要求我们表示速度、距离等相当常识性的领域。当然，可以引入数据属性 designSpeed 并要求其值以 km/h 表示。然而这一选择无以体现"设计速度不超过 45 km/h"所涉及的概念复杂性，其中包含对若干概念的指涉：度量单位、数、设计速度以及一个"不大于"关系。事实上，"设计速度不超过 45 km/h"可以通过对不同 DesignSpeed 类的（各类的实例）施加一个线性排序关系 less-than 来表达（脚注 12：该排序是线性的——即自反、反对称、传递且完全的——因为它映照自然数的排序。因为每当 n≤m，就有 DesignSpeed-km-h-n(a) less-than DesignSpeed-km-h-m(b)，其中 a、b 为实例。）。这一排序使我们得以定义"那些取值不超过某个 N45 的 DesignSpeed"的类——即 ∀less-than.DesSpeed-km-h-45。

现在看一个道义性陈述的例子：

第 4(2) 条 AM 类的最低年龄固定为 16 周岁。

第 4(2) 条表达了一条义务，其逻辑形式可以表述为如下蕴涵式：

若 x 正驾驶一辆 AM 车辆，则 x 必须至少 16 周岁。

为固定术语用法：前件（antecedent）是义务所适用于的情境；后件（consequent，去掉道义算子 must）是义务本身的内容（义务规定"应当如此"的是什么）。与这一分析相一致，LKIF 本体把义务定义为类（见 4.3.3 节）。

在我们的例子中，第 4(2) 条允许情境 DriverAM ⊓ DriverOlderThan16，禁止情境 DriverAM ⊓ ¬DriverOlderThan16。假设类 DriverOlderThan16 与 DriverAM 均已定义（脚注 13：类 DriverOlderThan16 可以用一个 more-than（大于）排序关系来定义，大致沿袭与类 ∀less-than.DesSpeed-km-h-45 相同的思路。类 DriverAM 则可以轻易定义。）。为了建模"驾驶 AM 车辆者必须至少满 16 周岁"这一义务，我们如下引入义务类型类 MinAgeAM：

===== [原文第 17 页] =====

`MinAgeAM ⊑ ∀allows.(DriverAM⊓DriverOlderThan16).`

`MinAgeAM ⊑ ∃allows.(DriverAM⊓DriverOlderThan16).`

`MinAgeAM ⊑ ∀disallows.(DriverAM⊓¬DriverOlderThan16).`

`MinAgeAM ⊑ ∃disallows.(DriverAM⊓¬DriverOlderThan16).`

其他道义算子，如许可或禁止，可以按类似方式加以刻画（见（Boer et al., 2007））。尽管这类定义颇为简约，但用 LKIF 本体对规范性陈述建模被证明是相当直接的。当然，一个面向立法起草者的专门建模环境需要为此类标准 OWL 定义提供简写形式（脚注 14：参见例如 SEAL 项目，http://www.leibnizcenter.org/project/current-projects/seal）。

第 4(2) 条的表示提示我们，LKIF 本体宜增补一个负责处理量、度量单位、数、分数、数学运算等的模块。这不仅对欧盟指令 2006/126 至关重要——其中大多数定义性陈述包含车辆的定量特征（如功率、气缸容量）——量与计算在任何立法文本中都居于核心地位。但要注意，LKIF 本体只能提供纯术语性的刻画，而无法进行数学计算。鉴于 OWL 是一种纯逻辑语言，这是不可避免的。我们目前正在研究能否导入一个既有的处理度量的 OWL 本体，例如 PhysSys/SUMO 或来自 Ontolingua 服务器（脚注 15：见 http://www.ksl.stanford.edu/software/ontolingua/）的本体。

## 6. 讨论

由于 LKIF Core 是由一个构成多元的群体开发的，我们规定了若干在表示此前各阶段所识别术语时须予坚持的约定（见（Breuker et al., 2007））。其中之一是：类应当尽可能用必要且充分条件来表示（即借助 equivalentClass 语句）。使用这种"完整的"类定义，才能确保有能力推断个体的类型；这对部分类定义（仅使用必要条件）并不成立。

回头看，这一约定给既有的 OWL-DL 与 OWL 1.1 推理器带来了严重问题，因为其性能显著受到泛化概念包含公理（generic concept inclusion axioms，GCI）的影响（脚注 16：感谢 Taowei David Wang 指出这一点，见 http://lists.owldl.com/pipermail/pellet-users/2007-February/001263.html）：

===== [原文第 18 页] =====

即 subClassOf 语句左侧为复杂类定义的那些公理。当把类定义为等价于例如 someValuesFrom 限制时，此类公理比比皆是；再与大量的逆属性定义相结合，就会为描述逻辑推理器生成一张巨大的完成图（completion graph）。基于这些发现，LKIF 本体自初始发布以来经历了大幅修订。

在实践中使用 LKIF Core（如交通示例中那样），指向传统的知识获取瓶颈：对任何领域的任何形式化表示，人们都需要构建相邻领域的形式化表示。如前所述，这一瓶颈大体上可以通过在基于 LKIF 本体的表示中纳入专门化的基础本体或领域本来克服，前提是这些本体的质量足够高。视可得性而定，我们可以考虑向 LKIF Core 的用户提供一个"兼容"本体库。当本体词汇表被采用来表达将在 ESTRELLA 内开发的 LKIF 供应商模型（vendor models）时，这将格外有用。

就法律领域的覆盖而言，4.1 节所概述研究的目的比"仅为描述法律挑选最基本的术语"更为宏大，但时间与人力所限使我们只能考虑一个小规模的指称项池。术语清单将接受一次更严格的经验研究，届时我们将征询一组法律从业者（正在修读法律起草课程）与法学学生。这些经验研究计划在 ESTRELLA 的边缘时间开展。通过运用统计聚类分析，我们或许能够识别所用诸尺度的性质（例如它们是否相互独立），以及统计聚类与我们基于理论考量识别出的聚类之间是否存在某种相似性。这一分析的结果将用于对照前述各章所识别的需求来评估本体。

LKIF 本体已作为一组相互独立又相互依存的 OWL-DL 文件在线发布，可从 ESTRELLA 网站 http://www.estrellaproject.org/lkif-core 获取。该网站还提供指向在线文档与相关文献的链接。

## 参考文献

Allen, J. (1984). Towards a general theory of action and time. Artificial Intelligence, 23:123–154.

===== [原文第 19 页] =====

Allen, J. F. and Ferguson, G. (1994). Actions and events in interval temporal logic. Journal of Logic and Computation, 4(5):531–579.

Bodenreider, O., Smith, B., and Burgun, A. (2004). The ontology-epistemology divide: a case study in medical terminology. In Varzi, A. and Vieu, L., editors, Formal Ontology in Information Systems, pages 185–198. IOS-Press, Amsterdam.

Boer, A. (2006). Note on production rules and the legal knowledge interchange format. Technical report, Leibniz Center for Law, Faculty of Law, University of Amsterdam.

Boer, A., Gordon, T. F., van den Berg, K., Di Bello, M., Förhécz, A., and Vas, R. (2007). Specification of the legal knowledge interchange format. Deliverable 1.1, Estrella.

Boer, A., van Engers, T., and Winkels, R. (2005). Mixing legal and non-legal norms. In Moens, M.-F. and Spyns, P., editors, Jurix 2005: The Eighteenth Annual Conference., Legal Knowledge and Information Systems, pages 25–36, Amsterdam. IOS Press.

Breuker, J., Boer, A., Hoekstra, R., and van den Berg, K. (2006). Developing content for lkif: Ontologies and frameworks for legal reasoning. In van Engers, T. M., editor, Legal Knowledge and Information Systems. JURIX 2006: The Nineteenth Annual Conference, volume 152 of Frontiers in Artificial Intelligence and Applications.

Breuker, J. and Hoekstra, R. (2004a). Core concepts of law: taking common-sense seriously. In Varzi, A. and Vieu, L., editors, Proceedings of Formal Ontologies in Information Systems (FOIS-2004), pages 210–221. IOS-Press.

Breuker, J. and Hoekstra, R. (2004b). Epistemology and ontology in core ontologies: FOLaw and LRI-Core, two core ontologies for law. In Proceedings of EKAW Workshop on Core ontologies, Http://sunsite.informatik.rwth-aachen.de/Publications/CEUR-WS/. Ceur.

Breuker, J., Hoekstra, R., Boer, A., van den Berg, K., Rubino, R., Sartor, G., Palmirani, M., Wyner, A., and Bench-Capon, T. (2007). OWL ontology of basic legal concepts (LKIF-Core). Deliverable 1.4, Estrella.

Breuker, J., Valente, A., and Winkels, R. (2004). Use and reuse of legal ontologies in knowledge engineering and information management. Artificial Intelligence and Law, (to appear in special issue on Legal Ontologies).

Breuker, J. and Van de Velde, W., editors (1994). CommonKADS Library for Expertise Modelling. IOS Pres.

Casanovas, P., Casellas, N., Vallbé, J.-J., maria Poblet, B., Benjamins, R., Blazquez, M., Pena, R., and Contreras, J. (2006). Semantic web: a legal case study. In Davies, J., Studer, R., and Warren, P., editors, Semantic Web Technologies. Wiley.

Dahllöf, M. (1995). On the semantics of propositional attitude reports.

Dennett, D. (1987). The Intentional Stance. MIT-Press.

Donnelly, M. (2005). Relative places. Applied Ontology, 1(1):55–75.

Fernández, M., Gómez-Pérez, A., and Juristo, N. (1997). Methontology: from ontological art towards ontological engineering. In Proceedings of the AAAI97 Spring Symposium Series on Ontological Engineering, pages 33–40, Stanford, USA.

Gangemi, A., Guarino, N., Masolo, C., and Oltramari, A. (2003). Sweetening WORDNET with DOLCE. AI Magazine, 24:13–24.

Gangemi, A., Guarino, N., Masolo, C., Oltramari, A., and Schneider, L. (2002). Sweetening ontologies with DOLCE. In Gomez-Perez, A. and Benjamins, V., editors, Proceedings of the EKAW-2002, pages 166–181. Springer.

===== [原文第 20 页] =====

Gangemi, A., Sagri, M., and Tiscornia, D. (2005). A constructive framework for legal ontologies. In Benjamins, V., Casanovas, P., Breuker, J., and Gangemi, A., editors, Law and the Semantic Web, pages 97–124. Springer Verlag.

Genesereth, M. and Fikes, R. (1992). Knowledge interchange format, version 3.0 reference manual. Technical Report Logic-92-1, Computer Science Department, Stanford University.

Gruber, T. (1994). Towards principles for the design of ontologies used for knowledge sharing. In Guarino, N. and Poli, R., editors, Formal Ontology in Conceptual Analysis and Knowledge Representation, pages –. Kluwer Academic Publishers. also: Technical Report KSL 93-40, Knowledge Systems Laboratory, Stanford University.

Gruber, T. R. (1993). A translation approach to portable ontology specifications. Knowledge Acquisition, 5:199–220.

Grüninger, M. and Fox, M. S. (1995). Methodology for the design and evaluation of ontologies. In IJCAI'95, Workshop on Basic Ontological Issues in Knowledge Sharing.

Guarino, N. and Welty, C. (2002). Evaluating ontological decisions with OntoClean. Communications of the ACM, 45(2):61–65.

Hayes, P. J. (1985). The second naive physics manifesto. In Hobbs, J. R. and Moore, R. C., editors, Formal Theories of the Common Sense World, pages 1–36. Ablex Publishing Corporation, Norwood.

Lakoff, G. (1987). Women, Fire and Dangerous Things. University of Chicago Press.

Lame, G. (2006). Using NLP techniques to identify legal ontology components: Concepts and relations. Artificial Intelligence and Law. this issue.

Masolo, C., Vieu, L., Bottazzi, E., Catenacci, C., Ferrario, R., Gangemi, A., and Guarino, N. (2004). Social roles and their descriptions. In Proceedings of Knowledge Representation Workshop.

Massolo, C., Borgo, S., Gangemi, A., Guarino, N., Oltramari, A., and Schneider, L. (2002). The WonderWeb foundational ontologies: preliminary report. Technical Report Deliverable D17, version 2, ISTC-CNR (Italy).

McCarty, T. (1989). A language for legal discourse I. basic structures. In Proc. of the Second International Conference on AI and Law, pages 180–189, Vancouver. Acm.

Minsky, M. (1975). A framework for representing knowledge. In Winston, P. H., editor, The Psychology of Computer Vision, pages 211–277, New York. McGraw-Hill.

Motta, E. (1999). Reusable Components for Knowledge Modelling. FAIA-Series. IOS Pres, Amsterdam NL.

Nuyts, J., Byloo, P., and Diepeveen, J. (2005). On deontic modality, directivity, and mood.

Rubino, R., Rotolo, A., and Sartor, G. (2006). An owl ontology of fundamental legal concepts. In van Engers, T. M., editor, Legal Knowledge and Information Systems. JURIX 2006: The Nineteenth Annual Conference, volume 152 of Frontiers in Artificial Intelligence and Applications. IOS Press.

Sartor, G. (2006). Fundamental legal concepts: A formal and teleological characterisation. Technical report, European University Institute, Florence / Cirsfid, University of Bologna.

Schank, R. and Abelson, R. (1977). Scripts, Plans Goals and Understanding. Lawrence Erlbaum, New Jersey.

===== [原文第 21 页] =====

Schreiber, G., Akkermans, H., Anjewierden, A., de Hoog, R., Shadbolt, N., Van de Velde, W., and Wielinga, B. (2000). Knowledge Engineering and Management: The CommonKADS Methodology. MIT Press.

Searle, J. and Vanderveken, D. (1985). Foundations of Illocutionary Logic. Cambridge University Press, Cambridge.

Sowa, J. F. (2000). Knowledge Representation: Logical Philosophical, and Computational Foundations. Brooks Cole Publishing Co, Pacific Grove, CA.

Steimann, F. (2000). On the representation of roles in object-oriented and conceptual modelling. Data and Knowledge Engineering, 35:83–106.

Uschold, M. and Grüninger, M. (1996). Ontologies: principles, methods, and applications. Knowledge Engineering Review, 11(2):93–155.

Uschold, M. and King, M. (1995). Towards a methodology for building ontologies. In Workshop on Basic Ontological Issues in Knowledge Sharing, IJCAI-95, Montreal, Canada.

Valente, A. (1995). A Modelling Approach to Legal Knowledge Engineering. PhD thesis, University of Amsterdam.
