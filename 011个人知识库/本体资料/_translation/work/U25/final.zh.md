# 工业本体铸造厂（IOF）核心本体

> 原文：IOF Core Ontology 论文 (The Industrial Ontologies Foundry Core Ontology).pdf ｜ 来源：CEUR-WS.org（FOMI 2022，第 12 届"形式本体遇见工业"国际研讨会）｜ 原文页数：13 页

===== [原文第 1 页] =====

Milos Drobnjakovic¹,∗、Boonserm (Serm) Kulvatunyou¹、Farhad Ameri²、Chris Will³、Barry Smith⁴、Albert Jones¹

¹ 美国国家标准与技术研究院（National Institute of Standards and Technology, NIST），100 Bureau Drive, Gaithersburg, MD 20899, USA
² 德克萨斯州立大学（Texas State University），601 University Dr, San Marcos, TX 78666, USA
³ 达索系统（Dassault Systèmes），7135 S Decatur Blvd, Las Vegas, Nevada 89118, USA
⁴ 纽约州立大学布法罗分校（University at Buffalo），Buffalo, NY 14260, USA

摘要

工业本体铸造厂（Industrial Ontologies Foundry，IOF）成立的目的是创建一套可互操作的本体，用以作为制造各领域数据与信息互操作的基础。为确保每个本体都以结构化且相互连贯的方式开发，IOF 已承诺采用以基本形式本体（Basic Formal Ontology，BFO）为顶层的本体构建分层架构。分层架构构建成功的关键要素之一是领域中层本体。然而，迄今为止一直不存在基于 BFO 的制造中层本体。IOF 最近发布了 IOF Core 1.0 beta 版（IOF Core version 1 beta）以填补这一空白。本文记录了其开发过程，并概述 IOF Core 的当前内容。最后，本文说明 IOF Core 如何可以作为更具体的领域本体——供应链本体——的基础。（译注：Industrial Ontologies Foundry 直译为"工业本体铸造厂"，文献中亦译作"工业本体联合会"，本文统一简称为 IOF。）

关键词

本体；语义互操作性；工业本体铸造厂（IOF）；制造；工业 4.0

## 1. 引言

随着将数字数据作为输入用于基于制造的、企业智能的软件工具的重要性日益增长，无论身处何种制造领域，都需要以一致且可互操作的方式表示这些数据 [1, 2]。为满足这一需要，历史上"接口"标准一直是关键的使能手段。近来，本体已被认作满足同一需要的更现代、技术上也更可靠的方式。本体可以被看作是"智能制造"标准的下一代 [3]。

虽然制造相关的本体确实存在，但它们是彼此独立开发的，因而建立在未必相互连贯、相互一致的视角与原则之上。结果是，这些本体用于连接各制造领域的数据时既困难又成本高昂。工业本体铸造厂（IOF）倡议正是为克服此类障碍而成立的 [3, 4]。

FOMI 2022：第 12 届"形式本体遇见工业"国际研讨会（12th International Workshop on Formal Ontologies meet Industry），2022 年 9 月 12–15 日，法国塔尔布（Tarbes）。

∗ 通讯作者。

邮箱：milos.drobnjakovic@nist.gov（M. Drobnjakovic）；boonserm.kulvatunyou@nist.gov（B.(S.) Kulvatunyou）；ameri@txstate.edu（F. Ameri）；chris.will@outlook.com（C. Will）；phismith@buffalo.edu（B. Smith）；albert.jones@nist.gov（A. Jones）

© 2022 本文版权归其作者所有。依据知识共享署名 4.0 国际许可（CC BY 4.0）允许使用。

CEUR Workshop Proceedings（CEUR-WS.org）ISSN 1613-0073

（译注：本行原文为页脚的 CEUR 会议信息，OCR 提取存在乱码，已按 CEUR 官方格式复原。）

===== [原文第 2 页] =====

IOF 倡议由一个由学术界、工业界和研究机构组成的国际社群构成。其成立旨在创建一组相互一致的开源本体，为制造各方面的数据与知识表示提供基础。要成为这样的基础，IOF 本体套件必须提供一个模块化且简单的奠基点（grounding point），使依赖领域的（domain-dependent）或面向特定应用的（application-specific）本体能够在其上开发 [4]。IOF 当前的工作受到开放生物医学本体（Open Biomedical Ontology，OBO）铸造厂（OBO Foundry）成功且有益的实践的启发。OBO 已在生物学领域带来了诸多益处 [5]。

IOF 采用分层架构（tiered architecture）方法 [2] 来构建其本体套件。该方法首先承诺采用一个领域无关的（顶层）本体，作为枢纽（hub）或最顶层。接着，利用顶层本体定义作为起点，开发一个或多个中层本体。所得的中层本体仍然相当通用，但在每种情况下各自建模特定的、一般性的感兴趣领域（此处即制造领域）。在中层本体之上，可以开发更专门化的领域特定本体（例如供应链本体）。最后，从领域本体可以派生出应用本体，后者建模给定本体应用的狭窄领域，例如与供应链产品相关的领域 [4]。

上述方法确保各本体的开发是结构化且相互连贯的。虽然顶层本体和领域特定本体目前已存在，但还缺乏覆盖面足够广、能够作为所有制造领域之基础的中层制造本体 [3]。也就是说，目前可用的中层制造本体——如制造语义本体（Manufacturing Semantics Ontology，MASON）[6] 或制造参照本体（Manufacturing Reference ontology，MRO）[7]——仅覆盖整个制造领域的一个子集 [8]（例如产品制造与设计），且它们之间的互操作性有限 [2]。因此，IOF 开发了自己的中层制造本体：IOF 核心本体（IOF Core ontology）。我们创建 IOF 核心本体的工作成果将在下文呈现；IOF 生态系统内更多领域特定本体将与该核心本体对齐。

本文其余部分讨论最近发布的 IOF Core 1.0 beta 版。首先，我们讨论我们的开发过程，并给出术语选择背后的理据。接着，将概述各类（class）及其相应定义。最后，为展示该核心本体作为领域本体基础的适用性，将概述 IOF Core 作为供应链参照本体（Supply Chain Reference Ontology，SCRO）基础的一个用例。

## 2. IOF Core 开发方法论

IOF Core 五年前作为一个概念验证（proof-of-concept）项目启动，并一直采用自顶向下的方法构建 [9]：从制造领域专家提交的大约 30 份材料中遴选高层术语。按照所提供的自然语言定义，对这 30 份材料中的术语进行了映射，并选出约 20 个被引用最多的术语进行形式化。随后，选定的术语得到进一步精炼——通常在领域专家的协助下、以协作的方式进行，从而确保构成特定领域基础的那些术语得以呈现，并以与领域一致的方式建模。映射过程的细节以及术语选择的进一步理据见 [3]。

===== [原文第 3 页] =====

在这 20 个术语的集合形式化之后，IOF Core 又新增了一些术语。增加这些术语出于两个原因。其一，使我们能够为 20 个术语集合中的每个术语提供公理（axiom）；其二，使 IOF 其他工作组能够以 IOF Core 为基础构建更专门化的领域本体。

为了遵循分层方法，IOF Core 从一个领域无关（有时称为领域中立，domain neutral）本体出发进行开发并与之对齐。与这类领域中立本体对齐有两个优点。第一，它提供并促成了领域无关的起点。第二，它对中层本体施加了进一步的结构——一种使每个术语都促进高层次一致性的结构，甚至在感兴趣领域之外的关系得以建立之前即是如此。

为此，IOF Core 与一个称为基本形式本体（Basic Formal Ontology，BFO）[10] 的领域中立本体对齐。选择这一对齐有若干理由。BFO 已经证明了其价值，能够以可互操作的方式整合生物学及其他领域中彼此迥异的本体或数据模型 [11]。BFO 拥有庞大的用户群体。而且，BFO 已被视为下列本体的顶层本体之选：1) 中层本体，如通用核心本体（Common Core）[12]；2) 更领域特定的本体，如基于物理的仿真本体（Physics-Based Simulation Ontology）[13]，以及更多 [14]。BFO 已经是多个领域与应用制造本体的顶层本体选择，例如 ROMAIN [15]（一个工业维护参照本体）和增材制造产品生命周期（Product Lifecycle，PLC）本体 [16]。此外，BFO 相当紧凑，仅有 35 个类，这使其应用比某些更庞大的顶层本体更为直接 [17]。最后，BFO 文档完善，并以确保长期支持与稳定性的方式维护 [10]，并已作为顶层本体被收录为 ISO/IEC 21838-2 标准。

## 3. IOF Core 1.0 Beta 版概览与层次结构

在发布之前，IOF Core beta 版经历了两轮内部评审。在评审中，IOF 成员审查了该核心本体，并通过 Jira 提交了关于类与属性改进的建议，或指出任何不一致之处。总共产生了约 60 条不同意见，随后均由 IOF Core 开发团队处理。此后，IOF 各工作组（working group，WG）主席对 IOF Core 进行了评估并投票决定是否发布。WG 主席考虑的发布标准包括：1) 术语在一个或多个制造领域的适用性；2) 注释（annotation）的完备性以及与既定 IOF 注释指南的符合程度；3) 术语对主题专家（subject-matter experts，SME）的可理解性；4) 公理层面与自然语言层面与术语的领域共识理解之间的连贯性；5) 术语集内部无冗余。作为附加测试，IOF Core 还用 HermiT 推理器（reasoner）[18] 进行了分类，未显示任何逻辑不一致。

已发布的 IOF Core 本体 beta 版可在 https://github.com/iofoundry/Core 公开获取。它由 57 个 OWL 类和 38 个 OWL 属性（property）组成。类有两种类型：原始类（primitive class）与定义类（defined class）。一个类被设为原始类，或是由于 1) 它对我们的理解而言过于基础，以致无法在不循环的情况下定义它；或是由于 2) 我们目前无法找出一组有用的必要充分条件；或是由于 3) 我们当前范围内没有足够的术语来表述这样的条件；或是由于 4) 领域专家之间对此类条件应为什么仍缺乏足够共识；

===== [原文第 4 页] =====

（承上页）此类条件应是什么。在大多数情况下，原始类会附带必要条件（necessary conditions）以及帮助用户理解其预期含义的示例。

另一方面，定义类则给出术语的真正定义。所谓"真正"，是指我们既能表述一组必要条件，又能表述一组充分条件。在 IOF Core 当前的 57 个类中，37 个为原始类，20 个为定义类。应当指出，通过引入新的属性作为原始要素，可以减少原始类的数量。尽管如此，IOF Core 开发团队仍尽可能寻求复用既有属性。IOF Core 类层次结构及其与 BFO 对齐的概览见图 1。

[图：图 1 与 IOF Core 类对齐的 BFO 类层次结构片段，图见原文档]

**图 1**：与 IOF Core 类对齐的 BFO 类层次结构片段。[a] 展示与 BFO 中发生体（occurrent）分支与类属依存连续体（generically dependent continuant）分支的对齐情况；[b] 展示与独立连续体（independent continuant）分支和特定依存连续体（specifically dependent continuant）分支的对齐情况。
===== [原文第 5 页] =====

IOF Core 与 BFO 一样，将所有实体划分为两个不相交的范畴：连续体（continuant）与发生体（occurrent）[19]。连续体被定义为"在时间中持续存在同时保持其同一性的实体"。连续体可进一步分为独立连续体与依存连续体。独立连续体的存在不依赖其他实体（即其承载者，bearer），例如人、机器、产品。依存连续体若没有独立连续体作为承载者便无法存在。依存连续体的例子有产品的性质（quality）或人在某个组织中的角色（role）。依存连续体可进一步分为类属依存连续体与特定依存连续体。类属依存连续体在其存在期间可以在多个承载者之间迁移；特定依存连续体则不能。类属依存连续体（GDC）的例子是信息内容实体，如一封电子邮件、一幅图像或一份规范。

另一方面，发生体是"在时间中出现、发生或展开的实体"。因此，发生体可以是这样的实体：1) 是时间的一部分，如时间瞬间或时间段；2) 通过发生或出现而存在于时间之中，如一个制造过程；3) 表示某个发生之事的边界，如一个过程的开始。

IOF Core 还承诺维护所谓的类单一层次结构（mono-hierarchy）。换言之，每个类都被显式断言为至多一个直接父类的子类。然而，基于必要充分条件，每个类都可能经推理被判定为其他类的子类。因此，IOF Core 区分类之间的断言关系与推断关系，前者构成单一层次结构。

BFO 提供的术语代表了建模许多不同领域的领域中立基础。因此，要对感兴趣的领域进行恰当建模，需要用一组相互一致且领域特定的术语来扩展 BFO 提供的框架。下一节将说明 IOF Core 如何扩展 BFO 以在高层表示任何工业领域。下文其余部分将主要聚焦于作为 BFO 类直接子类的那些类。

### 3.1. 信息内容实体

信息内容实体（information content entity）可定义为"关于（is about）某个实体的 GDC"。is about（关于）关系是一种泛化关系，把信息内容实体与它所指称的实体连接起来。选择这一定义有两个重要后果。第一，通过把信息内容实体设为 GDC 的子类，且不对承载者的性质施加进一步要求，信息尚未被绑定到表达它的介质上。因此，若同样的信息出现在多个承载者之上，它将被识别为单一的信息内容实体 [12]。第二，is about 关系使我们能够在一条信息与它所指称的实体之间划出清晰的界线 [20]。

is about 关系对一条信息如何指涉特定实体没有施加进一步的限制。然而，在许多工业用例中，关键是要知道一条信息究竟是在规定（如目标或指标）、刻画，还是唯一地标识某个实体。因此，IOF Core 从通用核心本体借鉴了 is about 的三个子关系：指称（designates）、规定（prescribes）与描述（describes）。这些关系是定义 IOF Core 大多数信息内容实体子类的主要构件。

===== [原文第 6 页] =====

例如，指称关系把信息内容实体与它唯一标识的实体相关联。它被用于位置标识与业务标识二者的定义。规定关系则被用于定义许多对工业实践至关重要的规范（见表 1）。规定关系把信息内容实体与某实体关联：当该实体是发生体时，信息内容实体充当其规则或指南；当该实体是连续体时，信息内容实体充当其模型——即"模式（pattern）"意义上的模型。

**表 1**：代表对标准行业实践至关重要的规范的类的自然语言定义（原文以斜体标示本体术语，译稿以粗体标示）

| **类** | **自然语言定义** |
|---|---|
| 行为规范（action specification） | 规定过程的**参与者**在过程中应做什么的**信息内容实体** |
| 目标规范（objective specification） | 规定某个**过程**的结果（输出）应是什么的**信息内容实体** |
| 计划规范（plan specification） | 以**行为规范**和**目标规范**为其**部分**的**信息内容实体** |
| 设计规范（design specification） | 规定某人造之物的**信息内容实体** |
| 需求规范（requirement specification） | 规定一组**需求**的**信息内容实体** |

表 1 中最重要的类之一是计划规范，它包含关于一个过程应如何展开的信息。换言之，计划规范由两部分构成：1) 关于某个特定过程之目标的信息；2) 参与者为实现这些目标而应采取的相应行动。该定义与过程设计和实验规程的典型理解相一致。因此，它可以作为定义面向任何制造过程类型的专业化信息内容实体的基础，例如离散制造、连续制造或批量制造。

除定义过程之外，工业活动还涉及对许多人造实体进行设计并进而规定它们，这些实体从非常简单的工具直到复杂的真实系统与数字系统。设计规范类正是为此目的而被纳入 IOF Core。虽然设计的概念既适用于过程也适用于连续体，但设计规范的公理化（axiomatization）明确将其约束为只规定 BFO 的连续体分支。这样做是有意为之，以便在计划规范与设计规范之间划出清晰界线，其理由是确保每个术语的用法及其进一步子类化都不产生歧义。

### 3.2. 物质实体

物质实体（material entity）在 BFO 中被定义为"以某些物质为其部分的独立连续体"。鉴于这一定义之宽泛，物质实体可用作定义工业领域多种类型实体的基础——这些实体在复杂度、尺寸和粒度（granularity）上各不相同。BFO 中物质实体的一个重要子类是对象（object），其定义为"具有因果统一性（causal unity）的物质实体"。相关的因果统一性类型包括：1) 保护性覆盖层（例如人的皮肤）；2) 内部物理力（例如水分子内的共价键）；3) 部件的工程化组装（例如把机器各部分连接在一起的螺钉与接头）[21]。

===== [原文第 7 页] =====

（承上页）（例如把机器各部分连接在一起的螺钉与接头）[21]。

工业过程涉及许多人造对象的使用，例如机器、螺丝刀或螺钉。这类对象之所以能与其他类型的对象相区别，是因为它们是被有目的地设计出来以实现某种功能的。为此，IOF Core 决定采用通用核心本体中的人工物（artifact）类，但将其更名为物质人工物（material artifact）。物质人工物被定义为"为具有某种功能而被有意创建的对象"。"为具有某种功能而被有意创建"这一概念在公理层面通过如下条件加以刻画：物质人工物的功能由相应的设计规范所规定。除对象之外，BFO 还定义了一个表示对象群组的类，即对象聚合体（object aggregate）。对该类施加的唯一约束是它至少要有一个对象作为其成员部分。这确保了该术语的宽泛性，并把定义分组准则的灵活性留给用户。

IOF 确定了 BFO:ObjectAggregate 的两个重要子类：系统（system）与行动者组（group of agents）。系统是这样一种对象聚合体：有两个或更多相互作用的元素作为其成员部分。这一定义相当通用，允许在不同的制造语境下对系统类作进一步专门化。其中一种在工业领域很重要的专门化是工程系统（engineered system），其区别于其他系统之处在于：它是被设计（由设计规范所规定）用来提供某些能力的。

行动者组被定义为"仅由行动者（agent）作为其成员部分构成的对象聚合体"。这是一个宽泛的类，对把特定行动者纳入群组所用的遴选准则不施加任何进一步限制。例如，有组织的行动者组是基于对一组共同计划与目标的追求而纳入行动者的。换言之，行动者处于有组织群组之中，是为了集体地实现由某个信息内容实体（例如目标规范）所规定的功能。因此，该类足够宽泛，可作为定义各种功能单元的基础——这些单元由多个行动者组成，如业务组织和自动化制造单元。

在工业中，刻画某个物质实体的不同生命周期阶段至关重要；这些阶段取决于该实体当前的情境集合。例如，作为制造商 A 最终产品的物质实体，在另一时间点可能被制造商 B 用作原材料。虽然物质实体在两个阶段中的一般属性（因而其同一性）并未改变，其角色却发生了相当剧烈的变化。为此，IOF Core 定义了若干与物质实体角色相关的行业相关术语，如表 2 所示。

表 2 中的所有类都是定义类，遵循如下模式：具有某个角色 x 的物质实体（或物质实体的某个子类集合）。所涉及的具体角色将在下一节更详细地描述。使用定义类是为了确保物质实体的阶段（例如作为物质产品的阶段）可以通过检视其角色而推断出来，同时其同一性（例如它是一台机器）仍得以保持并被显式表达。

### 3.3. 角色

在 BFO 中，角色被定义为"外部奠基（externally grounded）的可实现实体（realizable entity）"。"外部奠基"意味着角色之所以存在，是因为其承载者处于某种特殊的物理、社会或制度性

===== [原文第 8 页] =====

**表 2**：代表实体生命周期中特定阶段的类的自然语言定义（原文以斜体标示本体术语，译稿以粗体标示）

| **类** | **自然语言定义** |
|---|---|
| 行动者（agent） | 具有**行动者角色**的人、人群组或**工程系统** |
| 可维护物料项（maintainable material item） | 具有**可维护物料项角色**的**物质人工物**或**工程系统** |
| 物质组件（material component） | 具有**物质组件角色**的**物质实体** |
| 物质产品（material product） | 具有**物质产品角色**的**物质实体** |
| 物质资源（material resource） | 具有**物质资源角色**的**物质实体** |
| 原材料（raw material） | 具有**原材料角色**的**物质实体** |

（承上页）情境之中。这进而意味着，即使承载者未发生物理改变，角色也可能不复存在。说角色是一种可实现实体，则意味着只有当其承载者参与某些过程时，角色才得以展现 [19]。

IOF Core 所含的各角色子类描述如下。它们主要用于识别物质实体通过参与特定过程而展现角色的语境。物质产品角色（material product role）被定义为"物质实体在被提供出售、被用于供应或被购买时所持有的角色"。因此，该角色表明物质实体处于能够参与这些过程的位置。同一物质实体自其对客户可用之时起即可注册为物质产品。因此需要注意，这一"角色"概念足够灵活，如有需要，它允许物质实体在交易发生后仍在数据库中保持为物质产品。

物质组件角色（material component role）被定义为"物质实体作为另一物质实体的真部分（proper part）、或被计划成为另一物质实体的真部分时所持有的角色"。引入这一角色带来两点益处。第一，它使我们能够识别哪些物质实体当前是其他物质实体的真部分。第二，它使我们能够识别哪些物质实体将来应成为其他物质实体的部分。

可维护物料项角色（maintainable material item role）被定义为"当存在规定其维护过程的维护策略时，某项资产（物质人工物或工程系统）所扮演的角色"。换言之，可维护物料项角色可以 1) 识别哪些物质人工物或工程系统需要维护，2) 用于把这些人工物与其相关联的维护策略（maintenance strategy）连接起来。维护策略提供关于维护应如何、何时、由谁执行的信息。

物质资源角色（material resource role）被定义为"物质实体对某个人、某个行动者组或某个工程系统可用时所扮演的角色"。使用这一角色使我们能够精确定位那些在特定时间区间内随时可用于特定过程（如制造过程、维护过程）的物质实体。例如，当一把螺丝刀可供维修工人在机器修理过程中使用时，它就具有物质资源角色。

原材料角色（raw material role）被定义为"当物质实体被某业务组织收购、并计划在产品生产过程中被转化或修改时所持有的角色"。这一定义的选择设定了两个重要约束。第一，它要求由业务

===== [原文第 9 页] =====

（承上页）组织收购该物质实体。第二，它把原材料限定为仅那些来自外部来源的物质实体。两项约束合并起来，排除了由业务组织内部产生的物质实体（例如在制品）。通过与产品生产过程相关联，原材料角色还排除了那些可能用于其他目的（如维护）的外购实体。因此，原材料角色可用于精确识别那些对生产计划与执行至关重要的外部来源物质实体。例如，当制造商购买一卷铝材以在铝罐生产过程中消耗时，该卷铝材就具有原材料角色。

行动者角色（agent role）被定义为"某人或某物在代表一个人、一个工程系统或一个行动者组行动时所具有的角色"。代表……行动（acting on behalf of）意味着某人或某物（某个 x）正在参与一个过程，以完成 x 所代表的那个人或那群人所设定的目标。行动者角色的例子包括客户角色、制造商角色、买方角色和供应商角色。目前，IOF 中的行动者可以是人、行动者组或工程系统。（至于被称为"化学行动者"或"生物行动者"的实体，将在后续阶段加以考虑。）

上述定义的所有类都是连续体的子类。此外，制造领域还涉及许多随时间展开的实体。因此它们属于发生体的子类，将在下一节描述。

### 3.4. 发生体

发生体是其存在严格在时间中展开的实体。过程（process）是发生体的子类，至少有一个物质实体作为其参与者。过程既占据空间也占据时间 [19]。因此，过程类能够表示大量现实世界的发生体，包括细胞分裂、零件加工、组件装配以及收购一家企业。

鉴于大多数工业过程都是经过计划的（由规程驱动），IOF Core 引入了计划过程（planned process）类。计划过程是由计划规范所规定的过程。这一定义意味着，计划过程涵盖了所有具有相应既定目标集合的过程，以及为达成这些目标而涉及的全部计划行动。注意，IOF Core 对达成这些目标所取得的成功程度没有施加任何进一步约束。鉴于过程规划的重要性，该类涵盖了广泛的行业相关过程，如物料运输、商业服务、贸易以及制造过程。

IOF 引入的另一个重要的过程子类是状态（state）。状态是这样一种过程：过程中某个参与者的一项或多项属性保持恒定，或处于指定的范围之内。这里的属性代表特定依存连续体（如 BFO 性质）或物理位置。把状态设为过程的子类施加了两个关键要求：状态不能是瞬时的，且被刻画状态的实体必须是实际存在的物理对象。最后，通过在定义中纳入"指定范围"，本体对属性在某段时间内的变化须小到何种程度才被登记为状态没有施加进一步约束。

对于建模许多制造相关活动（如生产计划与排程）而言，考虑可识别的"发生之事"同样必不可少。这些发生之事仅仅是
===== [原文第 10 页] =====

（承上页）在特定条件下发生，因而既可能是计划内的也可能是计划外的。为此，IOF Core 引入了事件（event）类。事件是被某个行动者识别且通常会被记录的发生体。通过把事件归类为发生体，IOF Core 不对其时长施加任何约束，这为实现提供了灵活性。因此，IOF Core 既能刻画瞬时事件，也能刻画随时间展开的事件。此外，"每个事件都被某个行动者识别"这一要求意味着每个事件都可以被登记或检测。然而，对事件与事件识别在时间上的重合并未施加任何限制。例子包括机器故障事件和生物反应器收获事件。

最后，为了充分描述一个过程的特征，需要一个与特定依存连续体相对应的东西——其存在依赖于该过程。为此，IOF Core 引入了过程特征（process characteristic）类，它是作为过程之属性的发生体。这里的"属性（attribute）"是一个非技术性用语，界定其完整范围的工作仍在进行之中。尽管如此，当前定义的该类已适合表示过程的速率，例如产品生产过程的生产速率，以及加热过程导致的温度变化速率。

## 4. 讨论

IOF Core 开发团队的一个主要目标是超越单纯的分类体系（taxonomy）和术语词典。为此，团队相当强调为其收录的类提供属差（differentia）及相关的形式公理。这些与由主题专家审定的定义相结合，使 IOF Core 能够提供许多高层的类与关系，二者可用于每一个专门的工业领域，且对这些领域至关重要。此外，IOF Core 确保制造特定的物质实体和物理过程与它们相应的信息内容实体相连接。最后，IOF Core 通过 1) 角色的运用和 2) 相关联的定义类，为表示实体的各种生命周期阶段奠定了坚实基础。

该本体的当前版本主要聚焦于制造的物理方面。鉴于对行业专用软件应用的依赖日增，IOF Core 将需要为以下方面建立连贯的模式：1) 数字人工物的表示；2) 它们与硬件的连接；3) 它们与各自生命周期阶段的关联。作为起点，IOF Core 已引入算法（algorithm）类与计算过程（computing process）类。如何处理算法的输入与输出、算法规范与算法实现之间的区分，以及软件版本管理、硬件需求等问题，都是留待未来的问题。

数字孪生（digital twin）也被公认为关键的工业使能技术。数字孪生是物理实体与物理过程的高保真虚拟模型。两者结合后，能够预测二者在现实世界中的行为。这些预测可以为例如物理过程的软件控制器提供有用的数字反馈 [22]。因此，物理实体的数字孪生与物理过程的数字孪生之间的双向连接，需要由未来的 IOF 本体套件来启用和支持。在未来的版本中，IOF Core 将包含一组类、属性和本体模式，既支持这些连接，也支持对每种模型类型的恰当表示。IOF Core 将确保

===== [原文第 11 页] =====

（承上页）该方法符合基于模型的系统工程（model-based system engineering，MBSE）的最佳实践，因为它将支持对复杂工业系统层次结构的充分形式化，并在这些系统不同阶段或不同部分的数字模型之间适当建立关系 [23]。

IOF Core 需要处理的另一个重要话题是各种物理测量的数字表示。目前，本体包含测量信息内容实体（measurement information content entity）类与测量过程（measurement process）类。然而，仍有三件事未解决。第一，BFO 框架内可测实体的范围。第二，如何恰当表示测量与被测实体之间的连接。第三，需要创建表示各种测量单位（包括时间单位）的模式。作为潜在的第一步，IOF Core 可以探索如何在当前 IOF Core 框架内利用量、单位、维度与类型本体（Quantities, Units, Dimensions, and Types，QUDT）[24]。

最后，过程特征需要进一步定义。"属性"的范围与限度需要澄清，表示过程特征对相应过程参与者之依赖关系的模式也需要建立。

## 5. 将 BFO 与 IOF 扩展到供应链

大多数大型制造商都有一条延伸的、往往遍布全球的供应链。供应链既有结构（成员及其角色、功能、能力、关系与资源），又有运营（过程以及物料流与信息流）。供应链参照本体（Supply Chain Reference Ontology，SCRO）提供了表示两者所需的基本本体构造。SCRO 是一个试点本体，通过扩展 BFO 与 IOF Core 来将结构与运营形式化。

IOF Core 的连续体类为 SCRO 大多数与结构相关的类提供了充分的中层支持。例如，行动者类与行动者角色类在 SCRO 中被广泛用于表示供应链成员可能具有的各种角色（如发货人角色、批发商角色和零售商角色）。关系的具体化（reification）对于表示这些成员之间的 N 元关系尤其有用。因此，SCRO 引入了供应链关系（supply chain relationship）类，其定义为：当供应链中一个行动者以协议或合同规定的方式向另一个行动者供应产品或服务时，存在于两个或多个行动者之间的关联性质（relational quality）。供应链关系的例子包括供应原材料、组件或物流服务。

IOF Core 尚未扩展 BFO:Function 类。在供应链领域，功能可以依据组织的主要功能来唯一地表示各种类型的组织。为填补这一空缺，SCRO 引入了术语业务功能（business function），指内在于某个业务组织之中的功能。鉴于业务功能类的通用性质，预计该类未来将被重构为 IOF Core 的类。

IOF Core 的发生体一侧为 SCRO 中当前出现的所有发生体提供了必要的中层类。在这里，SCRO 无需直接对任何 BFO 类建立子类。计划过程与业务过程（business process）以充分的领域无关语义进行了形式化，它们可被便捷地专门化，以表示诸如物流服务与收货过程之类的供应链过程（运营）。

BFO 与 IOF Core 共同提供的关系为

===== [原文第 12 页] =====

（承上页）许多核心 SCRO 类的公理化奠定了坚实基础。然而，它们仍不足以表示时间区间之间的先序关系（precedence relation）。这类关系有益于表示供应链中货件的各种状态，例如"在途"状态——承运人已提取货件且仍对货件保持实际控制（占有）；或"已交付"状态——收货人（接收方）已收到货件并对其拥有实际控制。

## 6. 总结

工业本体铸造厂（IOF）的创立目的，是创建一套覆盖整个工业领域的可互操作本体。为达成这一目标，IOF 已承诺在本体开发中采用分层架构方法。本文描述了作为顶层的 BFO，并论证了为扩展该顶层，制造领域将需要与制造相关的中层本体。目前尚不存在基于 BFO 的此类本体。IOF 最近发布了 IOF Core 1.0 beta 版以填补这一空白。本文记录了其开发过程，并概述了 IOF Core 的当前内容。最后，本文说明了 IOF Core 如何可作为供应链本体的基础。

## 参考文献（保留英文原文）

[1] A. de Ben Machado et al., "Knowledge management and digital transformation for Industry 4.0: a structured literature review", Knowledge Management Research & Practice, vol. 20, no. 2, pp. 320-338, 2021.

[2] C. Palmer et al., "Interoperable manufacturing knowledge systems", International Journal of Production Research, vol. 56, no. 8, pp. 2733-2752, 2017.

[3] B. Kulvatunyou et al., "The Industrial Ontologies Foundry Proof-of-Concept Project", Advances in Production Management Systems. Smart Manufacturing for Industry 4.0, pp. 402-409, 2018.

[4] M. Karray et al., "The Industrial Ontologies Foundry (IOF) perspectives", Industrial Ontology Foundry (IOF)-achieving data interoperability Workshop, International Conference on Interoperability for Enterprise Systems and Applications, Tarbes, 2021.

[5] R. Jackson et al., "OBO Foundry in 2021: operationalizing open data principles to evaluate ontologies", Database, vol. 2021, 2021.

[6] S. Lemaignan et al., "MASON: A Proposal For An Ontology Of Manufacturing Domain", IEEE Workshop on Distributed Intelligent Systems: Collective Intelligence and Its Applications (DIS'06).

[7] Z. Usman et al., "Towards a formal manufacturing reference ontology", International Journal of Production Research, vol. 51, no. 22, pp. 6553-6572, 2013.

[8] E. Sanfilippo et al., "Formal ontologies in manufacturing", Applied Ontology, vol. 14, no. 2, pp. 119-125, 2019.

[9] E. Francesconi et al., "Integrating a Bottom–Up and Top–Down Methodology for Building

===== [原文第 13 页] =====

（承上页）Semantic Resources for the Multilingual Legal Domain", Semantic Processing of Legal Texts, pp. 95-121, 2010.

[10] J. Otte et al., "BFO: Basic Formal Ontology 1", Applied Ontology, vol. 17, no. 1, pp. 17-43, 2022.

[11] R. Hoehndorf et al., "The role of ontologies in biological and biomedical research: a functional perspective", Briefings in Bioinformatics, vol. 16, no. 6, pp. 1069-1080, 2015.

[12] "An Overview of the Common Core Ontologies.", 2019.

[13] H. Cheong and A. Butscher, "Physics-based simulation ontology: an ontology to support modelling and reuse of data for physics-based simulation", Journal of Engineering Design, vol. 30, no. 10-12, pp. 655-687, 2019.

[14] http://basic-formal-ontology.org/users.html

[15] M. Karray et al., "ROMAIN: Towards a BFO compliant reference ontology for industrial maintenance", Applied Ontology, vol. 14, no. 2, pp. 155-177, 2019.

[16] M. Mohd Ali et al., "A product lifecycle ontology for additive manufacturing", Computers in Industry, vol. 105, pp. 191-203, 2019.

[17] C Partridge, "A survey of Top-Level Ontologies.", 2020.

[18] B. Glimm et al., "HermiT: An OWL 2 Reasoner", Journal of Automated Reasoning, vol. 53, no. 3, pp. 245-269, 2014.

[19] R. Arp et al., Building ontologies with basic formal ontology. Cambridge, Massachusetts [etc.]: MIT Press, 2015.

[20] W. Ceusters, and B. Smith, "Aboutness: Towards foundations for the information artifact ontology", 2015.

[21] B. Smith, "On Classifying Material Entities in Basic Formal Ontology", 2012.

[22] F. Tao et al., "Digital Twins and Cyber–Physical Systems toward Smart Manufacturing and Industry 4.0: Correlation and Comparison", Engineering, vol. 5, no. 4, pp. 653-661, 2019.

[23] X. Zheng et al., "The emergence of cognitive digital twin: vision, challenges and opportunities", International Journal of Production Research, pp. 1-23, 2021.

[24] R. Haas et al., "Quantities, units, Dimensions and types (QUDT) schema-version 2.1.11," technical report, topquadrant and NASA, 2014.
