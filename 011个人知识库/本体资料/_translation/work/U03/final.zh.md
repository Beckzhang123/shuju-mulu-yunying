# DOLCE 综述（2022）

> 原文：DOLCE 综述 (Borgo-Masolo 2022).pdf ｜ 来源：arxiv.org ｜ 原文页数：25 页

===== [原文第 1 页] =====

Applied Ontology 0(0) 1–11　IOS Press（期刊信息）

DOLCE：面向语言与认知工程的描述性本体（脚注 1）

Stefano Borgo（∗）、Roberta Ferrario、Aldo Gangemi、Nicola Guarino、Claudio Masolo、Daniele Porello、Emilio M. Sanfilippo、Laure Vieu

（译注：本文为发表于 IOS Press 期刊 Applied Ontology 的 DOLCE 综述文章的 arXiv 预印本；首页页边含有 arXiv 水印“arXiv:2008.30197v1 [cs.AI] 3 Aug 2020”，提取文本中字符次序错乱，特此说明。）

**摘要**：DOLCE 是第一个被公理化的顶层（基础）本体，二十年来保持稳定，如今已在众多领域得到广泛使用。DOLCE 受认知与语言方面的考虑启发，旨在建模一种常识性的实在观，就像人类在日常生活中所运用 的那样——其应用领域横跨社会—技术系统、制造业、金融交易与文化遗产。DOLCE 清晰地列明其所依据的本体论选择，以哲学原理为依托，拥有丰富的形式化，并按照成熟的本体论方法论（如 OntoClean）构建。凭借这些特点，它启发了现存的大多数顶层本体，并被用于开发或改进标准与公共领域资源（如 CIDOC CRM、DBpedia 与 WordNet）。作为基础本体，DOLCE 并不直接关注领域知识。其目的是提供赋予实在以连贯图景、整合领域知识、并在领域之间进行调解所需的一般类别与关系。这二十年来，DOLCE 证明了应用本体可以保持稳定，也证明了参照本体与领域本体之间的互操作性是切实可行的现实。本文简要介绍该本体，并通过若干建模案例展示其使用方法。

**关键词**：DOLCE、基础本体、本体论分析、形式本体、用例

**引言**

作为基础本体，DOLCE（脚注 2）提供可在不同应用场景中复用的一般类别与关系，通过将其特化到待建模的具体领域来加以使用。

为了依托成熟的建模原理与理论基础，基础本体的类别与关系在哲学上有所根据是一种通行做法。这也是为何建模之前的本体论分析至关重要的原因之一。审慎地选择与刻画类别和关系，确实能产出更有希望实现互操作的本体，或者至少能理解互操作性的潜在障碍。特别是，当这一策略应用于基础本体时，在与它们对齐的各个领域本体之间也可以实现互操作。

从哲学视角看，DOLCE 采取一种描述性的（而非指称主义的）形而上学，因为其主要目的是借助其结构受自然语言、人类认知构造与社会实践影响的类别，把已经存在的概念化显明出来。因此，这类类别大多位于中观层次，并且可能随着科学知识或社会共识的演进而变化。此外，DOLCE 的论域由个体（particulars）构成，而属性与关系则被视为共相（universals）。

（脚注 1：本文是对 DOLCE 的一次介绍性论述，基于（Masolo et al., 2003）及其应用中积累的经验。）

（脚注 ∗：通讯作者。E-mail：stefano.borgo@cnr.it。）

（脚注 2：http://www.loa.istc.cnr.it/index.php/dolce/）

1570-5838/$35.00 © 0–IOS Press 及作者。版权所有。

===== [原文第 2 页] =====

一旦表示相关本体类别的术语之预期含义得到分析，就应当以语义上尽可能透明的方式把它表达出来。为此，DOLCE 配备了用一阶模态逻辑写成的丰富公理化。这种丰富性大幅提升了表达力，但另一方面，由于形式表达力与可计算性之间众所周知的权衡，它也使基础本体变得不可计算。因此，人们通常会提供以面向应用的语言表达的近似且部分的翻译，DOLCE 即是如此（脚注 3）。

（脚注 3：鉴于对形式表达力的强调，需要提醒的是：基础本体并不直接用于应用；毋宁说，它们提供概念抓手，用来解决因应用语言表达力的限制而导致的误解 cases。）

**DOLCE 小史**

DOLCE 的第一次全面呈现出现在 2000 年代初 WonderWeb 项目的交付物中，尤其是（Masolo et al., 2003）。在这项工作之后，若干面向应用的“精简（lite）”版本陆续发布，包括 DOLCE-lite、DOLCE-ultralite 与 DOLCE-zero（Paulheim and Gangemi, 2015），综述见（Presutti and Gangemi, 2016），并被广泛使用（另见第 4 节）。本文主要基于（Masolo et al., 2003）的工作，并加入了（Borgo and Masolo, 2009）引入的概念（如角色）。

DOLCE 形式化背后的分析利用了本体工程技术以及 OntoClean 方法论对类之元性质的研究；后者由 Guarino 与 Welty 于 2000 年代初首先提出（Guarino and Welty, 2002），后经（Guarino and Welty, 2009）与（Guarino, 2009）修订。

（Masolo et al., 2004）提出的一项后续工作通过一个具体化（reification）模式在 DOLCE 中引入了社会角色与社会概念，从而能够把它们作为个体引入论域。

2009 年，（Borgo and Masolo, 2009）引入了 DOLCE-CORE。这项工作的主要目的在于简化整个系统，使其在应用中更可用，同时在不同哲学立场下均可接受。这一简化也是为了便于进一步扩展本体。具体而言，DOLCE-CORE 引入的部分改动有：采用“概念（concept）”作为一个本体类别；更好地解释如何区分并形式化属性；形式化“相似（resemblance）”概念以便于性质的使用；以及允许多个性质空间关联到同一个性质。其他改动包括：依据本体论类别定义不同的部分关系、引入时间规整（time regularity）概念，以及对最基本类别的简化——它们在 DOLCE 中称为“持存体（endurant）”与“续存体（perdurant）”，在 DOLCE-CORE 中变为“对象（object）”与“事件（event）”，并可以分别依据其主维度是空间还是时间来区分。

撇开这些理论研究不谈，DOLCE 多年来保持不变，履行了顶层本体的职责——为不同领域的建模提供坚实而稳定的基础，从而保证使用 DOLCE 的参照本体与领域本体之间的互操作性。这些年来，DOLCE 通过模块得到丰富与扩展。这些模块便利了本体的应用与连贯使用。一些扩展处理知识表示的具体问题，如（Masolo et al., 2004）对角色的建模、（Vieu et al., 2008）与（Borgo et al., 2014）对人工物（artifacts）的建模，以及（Ferrario and Porello, 2015）对模块的建模。另一些扩展展示了与机器学习特别是计算机视觉整合的可能（Conigliaro et al., 2017）。针对社会

===== [原文第 3 页] =====

方面（Bottazzi and Ferrario, 2009; Porello et al., 2013, 2014a）与认知方面（Ferrario and Oltramari, 2004; Biccheri et al., 2020）的扩展也有人提出。如今 DOLCE 正在成为制定中的 ISO 21838 标准的一部分，并以 CLIF（Common Logic ISO 24707（2018）的一种语法）形式提供（脚注 4）。

（脚注 4：DOLCE 的 CLIF、OWL 等版本见 http://www.loa.istc.cnr.it/index.php/dolce/，连同其他论文与材料。）

本文其余部分组织如下：第 1 节介绍 DOLCE 最根本的类别与关系，第 2 节对其进行公理化。为增进理解，第 3 节展示 DOLCE 公理在五个建模例子上的应用。在考察本体的结构之前，我们先花些笔墨谈谈它的历史。

## 1. DOLCE 的原理与结构

如图 1 的分类体系所示，DOLCE 的基本类别是：持存体（endurant，又称连续体 continuant）、续存体（perdurant，又称发生体 occurrent）、性质（quality）与抽象（abstract）。

[图：扩展了子类 Concept、Role 与 Artefact 的 DOLCE 分类体系。图见原文档]

**一、连续体对发生体。** 持存体与续存体之分受哲学上关于时间中变化的论辩启发。具体而言，持存体可以在时间中获得和失去属性与部分，而续存体则固定于时间。因此，它们的根本差别在于其在时间中的在场方式：持存体在其实位于的任何时刻都是整体在场的（即连同其所有部分）；不同地，续存体可以只是部分在场，因而在其展开的任何时刻，在场的只是它的一部分。持存体的例子有桌子、人、猫或行星；续存体的例子有一场网球赛、一场会议报告或一个生产某种物品的制造过程。

连接持存体与续存体的关系称为参与（participation）。持存体通过参与一个续存体而存在于时间之中，续存体则以持存体为参与者而在时间中发生。例如，一个人通过参与他自己的生命而存在于时间之中；一场会议报告发生，当且仅当至少一位报告人（或与会者）参与其中。

===== [原文第 4 页] =====

**二、独立实体对依存实体。** 这一区分贯穿 DOLCE 的整个分类体系。例如，特征（features，如棱边、洞、凸起等）是其存在依存于某个物理对象（特征承载者）的持存体，而物理对象则是独立实体（independent entities），即其存在不要求其他持存体存在。注意，若采取一种跨类别的依存概念，则 DOLCE 中只有抽象实体才是独立的。例如，由于物理对象必然参与某个事件（即其生命），每个物理对象都要求至少一个事件存在（反之亦然）。

**三、过程对事件。** 在 DOLCE 中，过程与事件是续存体的特殊类型。从图 1 可以看出，DOLCE 依照哲学与语言学中的分类学区分覆盖了多类续存体。具体而言，一个续存体（类型）是静态的（stative）还是事件性的（eventive），取决于它是否对其实例中任意二者之部分学和成立，即它是否可累积。静态续存体的常见例子是状态：例如，一个坐着的状态是静态的，因为两次坐着之和仍是一次坐着。在静态续存体中，过程是可累积但非同质部分的（not homeomeric），也就是说，它们拥有不同类型的部分；例如，存在（哪怕极短的）跑步的时间部分，它们本身并不是跑步。最后，事件性的发生（事件）不可累积，其中原子的称为成就（achievements），否则称为完成（accomplishments）（脚注 5）。

（脚注 5：如引言所述，在 DOLCE-CORE 中持存体改称“对象”，续存体改称“事件”。这一术语差异源于本体形式化的变化，尽管两个系统在很大程度上重叠。）

**四、属性、性质、量。** DOLCE 通过性质（quality）这一一般概念覆盖这些实体（脚注 6）。粗略地说，性质是能够被知觉与测量的东西；它们是内寓于持存体或续存体的个体。例如，当我们谈论一朵玫瑰的红时，我们谈论的是一个特定的性质（那个特定的红），它内寓于一个特定的持存体（那朵特定的玫瑰）。另见第 3.3.1 节。因此，性质专属其承载者（这正是它们在 DOLCE 中被称为个体性质 individual qualities 的原因），并且在承载者在场的每一时刻都在场。依据它们所内寓的实体（性质确实属于依存实体），DOLCE 区分不同类型的性质，即物理性质、时间性质与抽象性质。此外，由于复合性质本身可以拥有性质，DOLCE 引入直接性质（direct quality）概念，以区分持存体、续存体与抽象物的性质和性质的性质。

为比较同种性质，例如玫瑰的颜色与书皮的颜色，引入了质（quale）这一类别。质是个体性质在某个性质空间中占据的位置（脚注 7）。在我们的例子中，若玫瑰与书皮呈现同一色调的红，则它们的个体颜色在颜色空间中占据同一位置（质）。因此，这两个性质是不同的，却拥有同一个质（在同一个颜色空间之内）。

（脚注 6：提醒读者，“属性（property）”在分析形而上学中通常指可被实例化的东西。本文在更受限的意义上使用属性；非正式地说，作为“特征（characteristic）”或“属性（attribute）”的同义词。）

（脚注 7：DOLCE 中的性质空间基于加登福斯的概念空间（Gärdenfors, 2000）。）

===== [原文第 5 页] =====

**五、功能与角色。** DOLCE 并不形式化功能与角色，尽管它们在 DOLCE 驱动的进路中已被广泛研究和表达（Borgo et al., 2010; Masolo et al., 2004）。角色被表示为（社会）概念，并通过分类（classification）关系与其他实体（如持存体、续存体与抽象物）相连。特别地，角色是反刚性的（anti-rigid）且被奠基的（founded）概念，意思是：(i) 它们拥有动态属性（脚注 8）；(ii) 它们具有关系性本性，即它们依存于其他角色与语境。

（脚注 8：例如，每个角色可以同时或在不同时刻由不同实体承担；同一实体可以在不同时刻或不连续地承担某个角色；它也可以同时或在不同时刻承担不同角色。）

**六、关系。** DOLCE 中一个重要的关系是部分关系（parthood），它在连接持存体时带时间索引，在续存体或抽象物（即在时间中不变化的实体）之间成立时则不带时间。构成（constitution）是 DOLCE 中另一个被时间化的关系，在持存体或续存体之间成立。它常用于分离出那些时空共位但仍可凭其历史、持存条件或关系属性加以区分的实体。构成的一个典型例子是雕像与塑造它的物质量之间的关系：前者开始存在的时刻晚于后者；后者能在前者的毁坏中存续；而且只对前者而言，雕塑家的存在是其存在的一个必要条件。

本体最后一个基本类别是抽象（abstracts）。这些是既无空间性质也无时间性质、且本身不是性质的实体。本文不讨论它们，故给出几个例子即应足够：性质区域（从而也包括性质空间）、集合与事实。此外，尽管 DOLCE 还有其他重要类别与关系，本文将特别聚焦于刚刚介绍的这些，因为下文将结合其公理化讨论它们，并用它们形式化第 3 节中的案例。

## 2. DOLCE 的一阶逻辑形式化

DOLCE 的形式理论写于一阶量化模态逻辑 QS5 之中，包含巴坎公式及其逆公式，参见（Fitting and Mendelsohn, 2012）。这些假设蕴涵对实体的一种可能主义观点：量化论域包含所有可能的实体，无论它们是否实际存在。

这里给出公理化的一个节选，聚焦于后续例子所需的公理，以呈现 DOLCE 进路的一般图景。DOLCE 的详尽陈述见（Masolo et al., 2003），其一致性的证明见（Kutz and Mossakowski, 2011）。在下文各段中，我们在每条公理和定义旁边标注其在主要陈述中的编号，参见（Masolo et al., 2003）。本文的 DOLCE 扩展加入了概念（C）与角色（RL）类别以及分类关系（CF），详见下文；它们的形式化取自（Masolo et al., 2004）（脚注 9）。

### 2.1. 分类体系

如前所述，DOLCE 的分类体系见图 1。下文我们省略分类学公理，它们可在（Masolo et al., 2003）中找到。相对于原始版本，本文加入了作为非施动社会对象之特化的概念与角色类别，以及作为非施动物理对象之特化的人工物（Artefact）类别。这些将用于例子的形式化。

### 2.2. 部分学

DOLCE 假定两个初始部分关系：非时间性的（P(x,y) 表示“x 是 y 的一部分”）与依赖时间的（P(x,y,t) 表示“x 在时刻 t 是 y 的一部分”）部分关系。两个关系使用同一谓词符号 P，

（脚注 9：DOLCE 的 CLIF 版本加上（Masolo et al., 2004）的概念与角色理论已被形式化并借助 Mace4 证明一致。该理论、一致性证明及更多材料可从 http://www.loa.istc.cnr.it/index.php/dolce/ 下载。）

===== [原文第 6 页] =====

两个关系共用同一符号。前者遵循广义外延部分学（GEM）的原理，而临时部分关系则放弃反对称公理，参见（Masolo et al., 2003, p.33）。

这里给出关于临时部分关系的若干公理与定义，我们将在第 3.1 节使用它们（本节其余部分，Ddn 与 Adn 分别是（Masolo et al., 2003）中使用的定义与公理编号）。在公式中，PRE(x,t) 读作“x 在时刻 t 在场”；PP(x,y,t) 读作“x 在 t 时是 y 的真部分”；O(x,y,t) 读作“x 与 y 在 t 时交叠”。表达式 x+te y 读作“x 与 y 的临时和”，σte xϕ(x) 读作“满足 ϕ 的每个 x 的临时融合（fusion）”。公式之后我们给出自然语言描述。

（译注：原文抽取稿中数学符号（下标、大型合取号等）有错乱，以下公式均按原意复原，编号保持原文。）

a1　P(x,y,t) → ED(x)∧ED(y)∧T(t)　（临时部分关系的定型，参见 Ad10）
a2　P(x,y,t) → PRE(x,t)∧PRE(y,t)　（参见 Ad17）
d1　PP(x,y,t) =def P(x,y,t)∧¬P(y,x,t)　（临时真部分，参见 Dd20）
d2　O(x,y,t) =def ∃z(P(z,x,t)∧P(z,y,t))　（临时交叠，参见 Dd21）

d3　x+te y =def ιz∀w,t(O(w,z,t) ↔ (O(w,x,t)∨O(w,y,t)))　（临时二元和，参见 Dd26）
d4　σte xϕ(x) =def ιz∀y,t(O(y,z,t) ↔ ∃w(ϕ(w)∧O(y,w,t)))　（临时和，参见 Dd27）

公理 (a1) 说临时部分关系只在某时刻成立于两个持存体之间；公理 (a2) 说要成立部分关系，部分与整体都必须在场；而 (d1) 说真部分是任何不包含整体自身的部分。(d2) 把交叠定义为在一对实体有公共部分之时成立于这对实体的关系。利用交叠可以定义二元和与不受限制的和，见 (d3) 与 (d4)。这些定义刻画了新实体：两个实体之和，以及满足给定公式 ϕ 的所有实体的融合（可能是无穷多个实体之和），其中 ϕ 不含时间变元。最后，注意在 DOLCE 中和（融合）也定义在事件与抽象物上，从而包括时间之和（融合）。我们不给出后一类定义，因为它们是标准的（参见 Dd18 与 Dd19）。我们对带与不带时间参数的和与融合使用同一记法（+ 与 σ），视其所应用的实体而定。

### 2.3. 性质与质

“是……的性质”关系（qt）在 DOLCE 中是初始的。其完整刻画见（Masolo et al., 2003, p.35）。为了能说“x 是 y 的一个类型为 ϕ 的性质”，我们相对于一个类型把它扩展如下：

d5　qt(ϕ,x,y) =def qt(x,y)∧ϕ(x)∧SBL_X(Q,ϕ)　（类型为 ϕ 的性质，参见 Dd29）

其中 SBL_X(Q,ϕ) 是如下陈述的缩写：ϕ 是 DOLCE 性质层次中的一个叶（即它是图 1 中性质分支的最小类别，参见（Masolo et al., 2003, p.27））。

然后，DOLCE 定义时间质（关系 ql），即个体性质在性质空间中占据的位置，如下（提醒：TL 是时间位置类别，见图 1）：

d6　ql_T,PD(t,x) =def PD(x)∧∃z(qt(TL,z,x)∧ql(t,z))　（续存体的时间质，参见 Dd30）
d7　ql_T,ED(t,x) =def ED(x)∧t = σt′(∃y(PC(x,y,t′)))　（持存体的时间质，参见 Dd31）
d8　ql_T(t,x) =def ql_T,ED(t,x)∨ql_T,PD(t,x)∨ql_T,Q(t,x)　（时间质，参见 Dd35）

由 (d6)，续存体的时间质是关联于该续存体之时间位置性质（TL）的质；由 (d7)，持存体的时间质是该持存体参与

===== [原文第 7 页] =====

（PC）某个续存体的所有时刻之和。（参与关系在下文正式引入。）性质的时间质（ql_T,Q）以类似方式定义（Masolo et al., 2003, p.28）。最后，一个实体的时间质由前述各定义合并给出，即 (d8)。

性质在 DOLCE 中分为物理性质、时间性质与抽象性质，如下列公式所述，其中公式附加了性质内寓于一个且仅一个实体（qt(x,y) 读作“x 是 y 的一个性质”）：

a3　PQ(x) → ∃!y(qt(x,y)∧PED(x))　（物理性质，参见 Ad47）
a4　TQ(x) → ∃!y(qt(x,y)∧PD(x))　（时间性质，参见 Ad46）
a5　AQ(x) → ∃!y(qt(x,y)∧NPED(x))　（抽象性质，参见 Ad48）

### 2.4. 时间与存在

DOLCE 中的实际存在用“在场于”（PRE）关系表示。这里的假设是：事物存在，当且仅当它们拥有时间质。

d9　PRE(x,t) =def ∃t′(ql_T(t′,x)∧P(t,t′))　（在 t 时在场，参见 Dd40）

PRE 的更多性质见（Masolo et al., 2003）第 4.3.8 节。

### 2.5. 参与

参与（PC）关系连接持存体、续存体与时间，即持存体在某个时刻参与续存体 (a6)。这里我们把 PC(x,y,t) 写作“x 在时刻 t 参与 y”。(a7) 说一个续存体至少有一个参与者；(a8) 说一个持存体至少参与一个续存体。公理 (a9) 说：持存体要参与续存体，二者必须在同一时刻在场。我们还引入恒常参与（PC_C）关系，参见 (d10)，即贯穿整个续存体的参与，我们将在第 3.4 与 3.5 节使用它。

a6　PC(x,y,t) → ED(x)∧PD(y)∧T(t)　（参与关系的定型，参见 Ad33）
a7　PD(x)∧PRE(x,t) → ∃y(PC(y,x,t))　（参见 Ad34）
a8　ED(x) → ∃y,t(PC(x,y,t))　（参见 Ad35）
a9　PC(x,y,t) → PRE(x,t)∧PRE(y,t)　（参见 Ad36）
a10　PC_C(x,y) =def ∃t(PRE(y,t))∧∀t(PRE(y,t) → PC(x,y,t))　（恒常参与，参见 Dd63）

### 2.6. 构成

构成关系 K 在此主要用于第 3.1 节的场景建模。我们只报告为该场景建模所需的几条公理（K(x,y,t) 读作“x 在时刻 t 构成 y”）。

a11　K(x,y,t) → ((ED(x)∨PD(x))∧(ED(y)∨PD(y))∧T(t))　（构成关系的定型，参见 Ad20）
a12　K(x,y,t) → (PED(x) ↔ PED(y))　（参见 Ad21）
a13　K(x,y,t) → ¬K(y,x,t)　（参见 Ad24）

(a11) 说 K 适用于一对持存体或一对续存体加上一个时间。(a12) 说只有物理持存体能构成另一个物理持存体。(a13) 说构成是反对称的。

===== [原文第 8 页] =====

### 2.7. 概念、角色与分类

如前所述，分类（CF）关系不在（Masolo et al., 2003）中，因为它应用于概念（C）类别及其子类（包括角色 RL），后者非正式地收集进行分类的个体，如（Masolo et al., 2004）所引入。因此我们从后一项工作中取来下列公理（CF(x,y,t) 表示“在时刻 t，x 被概念 y 分类”）：

a14　CF(x,y,t) → ED(x)∧C(y)∧T(t)　（参见（Masolo et al., 2004）中的 A11（脚注 10））
a15　CF(x,y,t) → PRE(x,t)　（参见（Masolo et al., 2004）中的 A12）
a16　CF(x,y,t) → ¬CF(y,x,t)　（参见（Masolo et al., 2004）中的 A14）
a17　CF(x,y,t)∧CF(y,z,t) → ¬CF(x,z,t)　（参见（Masolo et al., 2004）中的 A15）
d10　AR(x) =def ∀y,t(CF(x,y,t) → ∃t′(PRE(x,t′)∧¬CF(x,y,t′)))　（参见（Masolo et al., 2004）中的 D1）
d11　RL(x) =def AR(x)∧FD(x)　（参见（Masolo et al., 2004）中的 D3）

（脚注 10：注意（Masolo et al., 2004）只对持存体应用分类，尽管也提到过把它应用于续存体与抽象物的可能性。这里我们允许概念也分类续存体，如第 3.4 节所做。）

分类关系 CF 适用于一个持存体、一个概念与一个时间 (a14)，要求被分类的持存体在被分类时在场 (a15)，并且不是对称的 (a16)。一个概念可以分类其他概念，但不能分类后者所分类的东西，这是为避免循环而规定的 (a17)。角色（RL）被定义为反刚性的 (d10) 且被奠基的 (d11) 概念。非正式地说，奠基性（FD）为一个概念所具有，当该概念借助另一个概念定义，使得后者的实例全部在（不属于）前者的实例之外（Masolo et al., 2004）。

## 3. DOLCE 中的分析与形式化：例子

下一节我们展示如何依照 DOLCE 形式化给定的五个案例。由于某些案例的建模需要一个时间上的次序关系，而 DOLCE 并未形式化任何此类关系，我们在此引入如下：“<”是时间原子区域与凸区域（通常分别理解为时间瞬点与时间区间）上的一个次序关系，使得若 t1 < t2 成立，则 t1 与 t2

有序且不交叠，即 ¬O(t1,t2)。我们写 t1 ⩽ t2 表示 t1 与 t2 有序、可能真交叠（即它们交叠但谁也不完全包含于另一个之中），且给定 t1−t2 为其交叠区域，则 t1−t2 < t1−t2 成立。（译注：此处末式按原文照录；按上下文当为交叠区域早于其余部分之意。）

### 3.1. 案例 1：组合/构成

“有一张木头做的四腿桌子。一段时间后，桌子的一条腿被更换。再后来，桌子被拆毁，于是桌子不复存在，尽管木头在拆毁之后仍然存在。”

DOLCE 为这个及类似例子提供了两种建模方式。第一种我们称为基于人工物的（artifact-based）方式，也是我们在此采用的：它把桌子、桌腿这类实体视为其自身即成立的本体论实体，因为它们具有人工物身份，即桌子与桌腿是被有意制造的产品这一事实。第二种称为基于角色的（role-based）方式，把桌子与桌腿视为对象的角色。在这种观点下，某些对象在给定语境中扮演桌子与桌腿的角色，但并非必然如此。因为在那里采用角色视角更为自然。我们

===== [原文第 9 页] =====

不在案例 1 中使用这第二种建模进路，而在案例 2（见下一节）中示例它。注意，DOLCE 对这两种建模进路之间的选择保持中立：这完全取决于人们把什么当作一个实体的本质属性，也就是说，如何回答这个问题：“是一张桌子”对该对象而言是本质属性，还是只是一个偶性条件？这样，使用 DOLCE 时，知识工程师可以自由选择最契合其建模目的与应用考量的选项。

桌子与桌腿是其类型提供了时间中持存判据的对象。我们将假定：一张桌子只要具有合适的形状与正确的功能就仍是同一对象，即便其某些桌腿可以被替换。为简单起见，我们假定一张桌子由其桌面来识别，即无论发生什么，只要桌面没有被替换或毁坏，桌子就保持同一。显然，当一条腿被替换时，构成桌子的木料量就改变了。由此可见，桌子的存在并不意味着它在其整个一生中都由同样的物质构成。允许某些实体在其某些部分变化（甚至不复存在）时继续存在，是 DOLCE 的一个设计特征。更确切地说，该本体允许区分物质 的量（例如桌子由之做成的那种木头）、由该物质构成的对象（由那块木头做成的那个对象）与人工物（桌子，即功能性对象（Mizoguchi et al., 2016））。

DOLCE 中的构成与组合（composition）关系捕获不同形式 的依存：前者是具有不同本质属性的实体之间（跨类别 intercategorical）的依存，如桌子对其所由做成之物质的依存；后者是具有相同本质属性的实体之间（类别内 intracategorical）的依存，如桌子对桌面与桌腿的依存。由此可见，构成连接属于不同类别、并由一种同时期存在的依存相联系的元素。在此，它成立于物质类别（所考虑的那块木头）的元素与物理对象类别（由那块木头做成的对象）的元素之间，因为一个物质对象在时刻 t 存在，仅当在 t 时存在一块构成它的物质。组合关系（在 DOLCE 中由限于相关类别的部分关系表达）则成立于同属一个类别、并结合成更复杂元素的元素之间。这些一般称为组合部分或组件。在此情形，组合蕴涵：组合而成的对象的存在要求其各组件同时期地存在。

我们在基于人工物的建模中为该案例使用的 DOLCE 类别是：物质（M）、物理对象（POB）与时间（T）。我们还将使用（Borgo and Vieu, 2009）引入的人工物（Artefact）类别，以及专门为本场景引入的两个新子类：桌子（Table）与桌腿（TableLeg）（脚注 11）。就关系而言，我们使用：是子类（IS_A）、部分（P）、构成（K）与在场（PRE）。我们还使用求和算子（+）与时间的次序关系（<）。

图 2 描绘了本案例所考虑的 DOLCE 分类体系片段与关系。为简单起见，图中像部分（P）与构成（K）这样的关系被限定在与例子表示相关的类上。此外，在所有图中，三元关系都以简化方式呈现（如 Katt）。

形式上，案例 1 可以表达如下。

（脚注 11：可以避免使用人工物类别而把桌子与桌腿当作单纯的对象。不过，在中间层引入领域驱动的类别（如人工物）被视为应用中的良好实践。）

===== [原文第 10 页] =====

[图：案例 1 的 DOLCE 分类体系片段与相关关系。图见原文档]

分类学断言：

Artefact(x) → POB(x)　(1)
Table(x) → Artefact(x)　(2)
Tabletop(x) → Artefact(x)　(3)
Leg(x) → Artefact(x)　(4)
Wood(x) → M(x)　(5)

以上公式说：人工物是物理对象；桌子、桌面与桌腿是人工物；木头是物质。公式 (6) 表示各元素与时间约束（L1′ 与 W1′ 是替换原有桌子部件的元素）：

Table(T)∧Tabletop(Tp)∧⋀1⩽i⩽4 Leg(Li)∧Leg(L1′)∧⋀1⩽i⩽4 Wood(Wi)∧Wood(Wtop)∧Wood(W4′)∧T(t)∧T(t′)∧T(t′′)∧t < t′∧t′ < t′′　(6)

上面的公式说：T 是一张桌子；Li 是桌腿，L1′ 亦是；Wi 是木头量，Wtop 与 W1′ 亦是（非正式地说，这些分别是桌面、各桌腿与新桌腿由之做成的木头量）；t、t′ 与 t′′ 是时间瞬点或区间，t 早于 t′，t′ 早于 t′′。
===== [原文第 11 页] =====

陈述各元素的存在：

PRE(T,t)∧PRE(T,t′)∧PRE(Tp,t)∧PRE(Tp,t′)∧⋀1⩽i⩽4 PRE(Li,t)∧⋀1⩽i⩽3 PRE(Li,t′)∧PRE(L4′,t′)∧⋀1⩽i⩽4 PRE(Wi,t)∧⋀1⩽i⩽3 PRE(Wi,t′)∧PRE(W4′,t′)∧⋀1⩽i⩽3 PRE(Wi,t′′)∧PRE(W4′,t′′)∧¬PRE(T,t′′)∧⋀1⩽i⩽3 ¬PRE(Li,t′′)∧¬PRE(L4′,t′′)　(7)

公式 (7) 说：桌子 T 在 t 与 t′ 在场；各桌腿 Li 在 t 与 t′ 在场，但 L4 除外，它不在 t′ 在场；L4′ 在 t′ 在场；Wi 与 Wtop 在 t、t′、t′′ 在场，但 W4 除外（对它在 t′ 与 t′′ 的情况未置一词）；W4′ 在 t′ 与 t′′ 在场。

关系断言：

P(Tp,T,t+t′)∧⋀1⩽i⩽4 P(Li,T,t)∧⋀1⩽i⩽3 P(Li,T,t′)∧P(L4′,T,t′)∧¬P(L4,T,t′)∧K(Wtop,Tp,t+t′)∧⋀1⩽i⩽4 K(Wi,Li,t)∧⋀1⩽i⩽3 K(Wi,Li,t′)∧K(W4′,L4′,t′)　(8)

公式 (8) 说：桌面 Tp 在 t 与 t′ 是桌子 T 的组件；各桌腿 Li 在 t 是 T 的组件；桌腿 L1、L2、L3 与 L4′ 在 t′ 是 T 的组件；Wtop 与 W1、W2、W3 分别是桌面与各桌腿的构成物质（在 t 与 t′）；W4 在 t 是 L4 的构成物质；W4′ 在 t′ 是 L4′ 的构成物质。

由于构成是传递的并且对部分关系可分配，由此可得：桌子 T 在 t 由 Wtop、W1、W2、W3 与 W4 之和构成，而在 t′ 由 Wtop、W1、W2、W3 与 W4′ 之和构成。

上面给出的建模主要聚焦于对象：作为整体的桌子以及作为其组件的桌腿与桌面。在这种观点下，桌子发生变化时所在的那些续存体没有被建模。在 DOLCE 中，人们可以显式引入这样的续存体，比如“更换”与“拆毁”这两个完成。第二种方式将把变化如何发生、为何发生显式地纳入建模。这两种观点可以整合进单一模型，因为整体、其组件与它们由之做成的物质之间的本质关系保持不变。其他建模视角，例如功能性建模或基于角色的建模，在 DOLCE 中也是可能的。

### 3.2. 案例 2：角色

“波特先生是 Shapism 学校 2C 班的教师，并在春假开始时辞职。春假结束后，大黄蜂女士接替波特先生担任 2C 班的教师。同时，学生玛丽在假期开始时离开了班级，而一名新生约翰在假期结束时加入。”

这个案例需要为社会角色建模，因此我们遵循讨论案例 1 时简要提及的基于角色的建模进路。角色是实体可以暂时拥有的属性（角色可以随意获得和失去），并且它们依存于一个外在实体，后者常被称为语境，由它（或许是隐含地）定义这些角色。在本例中，学生与教师角色定义于一个学校系统之内，我们将假定该学校系统充当本例的语境。

===== [原文第 12 页] =====

要为案例 2 建模，我们需要四个“人（Person）”的实例，即波特先生、大黄蜂女士、玛丽与约翰，以及两个“对象（Object）”的实例，即 2C 班与 Shapism 学校（脚注 12）。

起初，比如说在时刻 t1，波特先生拥有教师角色（在 Shapism 学校的 2C 班），用技术语言说，该角色属性在 t1 对波特先生成立。与此同时 t1，该属性对大黄蜂女士不成立。在春假期间，比如说在 t2，该属性对两人都不成立，尽管角色属性继续存在，因为定义它的实体（Shapism 学校与 Shapism 学校的 2C 班）在假期中继续存在。春假过后，在 t3，大黄蜂女士拥有（Shapism 学校 2C 班的）教师角色，而波特先生没有。教师角色在 t1 由某个人承担，在 t2 无人承担，在 t3 由另一个人承担。Shapism 学校 2C 班的教师角色在整个期间存在且不发生变化。由于教师角色一次只能由一个人承担，人们通常说大黄蜂女士在那个教师角色上替换了波特先生。

类似地，起初玛丽拥有（Shapism 学校 2C 班的）学生角色而约翰没有。只有那些假期前是学生且未离开班级的人在假期中拥有学生角色。假期后，这些人（此时也包括约翰）拥有 Shapism 学校 2C 班的学生角色。不过在这个情形中，不能说约翰替换了玛丽，因为与教师角色不同——教师角色以个人权利与义务为特征（一位英语教师与一位数学教师必须满足不同的要求，并负有与其受聘学科相称的职责）——2C 班的学生角色不对承担者作区分。

我们为该案例建模所需的 DOLCE 类别是：施动物理对象（APO）、非施动社会对象（NASO）与时间（T）。我们还将使用（Masolo et al., 2004）中角色类别（RL，NASO 的一个子类别）的两个特化：教师（Teacher）与学生（Student）。就关系而言，我们使用：是子类（IS_A）、在场（PRE）、时间次序（<）、部分学和（+），以及同样由（Masolo et al., 2004）引入的分类关系（CF）。图 3 描绘了本案例的一些相关类与关系。

形式上，案例 2 可以表达如下。

分类学断言：

Person(x) → APO(x)　(9)
FunctRL(x) → RL(x)　(10)
RL(x) → NASO(x)　(11)

以上公式说：人是施动物理对象；功能性角色是角色；角色是非施动社会对象。

功能性角色的刻画：

FunctRL(y)∧CF(x,y,t)∧CF(x′,y,t) → x = x′　(12)

（脚注 12：为简单起见，我们忽略学校与班级是复杂对象这一事实，即它们分别是一个组织与一个群体。对象类别的这些特化可以在 DOLCE 中通过引入“组织（Organization）”与“群体（Group）”子类别来建模，遵循（Porello et al., 2014b）的工作。此外，我们不详细建模“春假”，只把它视为一个一般的、但有限且定位于时间的时间区间。）

===== [原文第 13 页] =====

[图：案例 2 的 DOLCE 分类体系片段与相关关系。图见原文档]

公式 (12) 说：一个功能性角色 (y) 在每个时刻只能分类一个实体。

各元素与时间约束：

Person(Potter)∧Person(Bumblebee)∧Person(Mary)∧Person(John)∧RL(2CStudent)∧FunctRL(2CTeacher)∧¬FunctRL(2CStudent)∧T(t1)∧T(t2)∧T(t3)∧t1 < t2 < t3　(13)

公式 (13) 说：波特、大黄蜂、玛丽与约翰是人；2CTeacher 与 2CStudent 是角色，且其中前者是功能性角色。最后，公式说 ti 是时间并给出它们的次序。

陈述各元素的存在：

PRE(Potter,t1)∧PRE(Bumblebee,t2+t3)
PRE(Mary,t1)∧PRE(John,t3)　(14)

公式 (14) 说：波特、大黄蜂、玛丽与约翰至少在所列出的时刻存在。

===== [原文第 14 页] =====

关系断言：

∀x¬CF(x,2CTeacher,t2)∧CF(Potter,2CTeacher,t1)∧CF(Bumblebee,2CTeacher,t3)∧CF(Mary,2CStudent,t1)∧¬CF(John,2CStudent,t1)∧¬CF(Mary,2CStudent,t2)∧¬CF(John,2CStudent,t2)∧¬CF(Mary,2CStudent,t3)∧CF(John,2CStudent,t3)　(15)

公式 (15) 说：2CTeacher 在 t2 对任何人都不成立；波特仅在 t1 满足 2CTeacher；大黄蜂仅在 t3 满足 2CTeacher；玛丽仅在 t1 满足 2CStudent；约翰仅在 t3 满足 2CStudent；玛丽与约翰在 t2 都不满足 2CStudent。

这里给出的模型是 DOLCE 中处理此类场景最自然的方式。

### 3.3. 属性变化

#### 3.3.1. 案例 3.1：颜色变化

“一朵花在夏天是红色的。随着时间推移，颜色发生变化。到秋天，花变成了褐色。”

我们已经看到在案例 1 中如何理解与建模本质属性，在案例 2 中如何理解与建模角色（动态的、语境性的属性）。为案例 3.1 建模，我们使用个体性质（individual qualities），即由对象呈现出来的属性。这些是对象必须拥有的属性，它们对其存在是必要的。例如，就物质对象而言，这些属性包括质量、颜色与速度。拥有性质对对象是必要的，尽管性质的取值可以随时间变化。

为案例 3.1 建模所需的 DOLCE 类别是：物理对象（POB）、物理性质（PQ）、物理（性质）空间（PR）与时间（T）。我们还将使用 Flower 作为 POB 类别的特化、ColorQuality 作为 PQ 类别的特化、ColorSpace 作为 PR 类别的特化。就关系而言，我们使用：是子类（IS_A）、内寓（qt）、在场（PRE）、部分（P）、时间次序（<）与（关系）质（ql）。图 4 描绘了表示案例 3.1 所用的一些相关类与关系。

形式上，案例 3.1 可以表达如下。

分类学断言：

Flower(x) → POB(x)　(16)
ColorQuality(x) → PQ(x)　(17)
ColorSpace(x) → PR(x)　(18)

以上公式说：花是物理对象；颜色性质是物理持存体的性质；颜色空间是物理区域中的一个空间。

我们为该案例建模所需的元素是：

Flower(F)∧ColorQuality(q)∧T(Summer)∧T(Autumn)∧T(t0)∧T(t1)　(19)

===== [原文第 15 页] =====

[图：案例 3.1 的 DOLCE 分类体系片段与相关关系。图见原文档]

公式 (19) 说：F 是一朵花，q 是一个颜色性质，Summer 与 Autumn 是时间（因此在 本例中它们不被建模为季节），t0 与 t1 亦是。下面的公式说：花 F 在 Summer 与 Autumn 期间在场。

陈述各元素的存在：

PRE(F,Summer)∧PRE(F,Autumn)　(20)

关系断言：

qt(q,F)∧ql(l,q,t0)∧P(t0,Summer)∧ql(l′,q,t1)∧P(t1,Autumn)∧P(l,RedRegion)∧P(l′,BrownRegion)∧P(RedRegion,ColorSpace)∧P(BrownRegion,ColorSpace)∧Summer < Autumn　(21)

公式 (21) 说：q 是花 F 的颜色性质；q 在夏天的时刻 t0 取值 l，在秋天的时刻 t1 取值 l′，其中 l 位于红色区域而 l′ 位于褐色区域（两个区域都在颜色空间中）。最后，它说 Summer 早于 Autumn。

可以通过添加下面的公式来建模花取遍从红到褐的所有色调（这里 SC 代表自我连通区域这一属性，该属性由连接关系 C 以标准方式定义，参见（Casati and Varzi, 1996））：

∃p(SC(p)∧P(p,ColorSpace)∧P(l,p)∧P(l′,p)∧∀l∗(P(l∗,p) → ∃t(P(t,Summer+Autumn)∧ql(l∗,q,t))))　(22)

===== [原文第 16 页] =====

公式 (22) 与前面的公式合在一起说：在颜色空间中存在一条路径 (p)，它以花的给定的红颜色与褐颜色为端点，并且花在 Summer 与 Autumn 期间取遍路径上的所有颜色。以类似方式，还可以建模颜色变化没有跳跃这一事实。例如，防止花突然从红色跳到浅褐色、再跳回猩红色等等。

这里给出的模型遵循了最能发挥 DOLCE 性质处理方式之长的进路。

#### 3.3.2. 案例 3.2：速度变化

“一个人正在散步，忽然他开始走得越来越快，继而奔跑起来。”

这个例子聚焦于一个事件之中发生的变化。该事件分为三部分：第一部分中此人在散步，即存在一种基于重复的规律动作的运动，这在 DOLCE 中是一个过程。第二部分中，再次存在一种运动，它以越来越高的频率重复，直到达到期望的速度（脚注 13）。因此，我们把事件的第二部分建模为一个完成（accomplishment），其完成点是达到期望的速度。最后，第三部分是基于重复的规律动作（跑步）的运动，它与第一个运动相似但特征不同。基于这一分析，我们把案例 3.2 建模为由三个有序子事件组成的事件。

（脚注 13：人们可以争论说，区分散步与跑步的性质不是速度，而是双脚触地的方式，或是它与速度性质的组合。在这些情形下，建模进路与本文给出的类似，变化的只是所考虑的性质。）

我们为案例 3.2 建模所需的 DOLCE 类别是：施动物理对象（APO）、过程（PRO）、时间性质（TQ）、完成（ACC）、质（ql）与时间（T）。就关系而言，我们使用：是子类（IS_A）、恒常参与（PC_C）、部分（P）、性质（qt）、在场（PRE）、时间次序（<）、部分学和（+）与（关系）质（ql）。图 5 描绘了表示案例 3.2 所需的（部分）类与关系。

[图：案例 3.2 的 DOLCE 分类体系片段与相关关系。图见原文档]

===== [原文第 17 页] =====

形式上，案例 3.2 可以表达如下。

分类学断言：

Person(x) → APO(x)　(23)
SpeedQuality(x) → TQ(x)　(24)
SpeedSpace(x) → TR(x)　(25)
Walk(x) → PRO(x)　(26)
Run(x) → PRO(x)　(27)
SpeedUp(x) → ACC(x)　(28)

以上公式说：人是施动物理对象；速度是续存体的性质；速度度量空间是一个（时间）区域；散步与跑步是过程；加速是一个完成。

各元素与时间约束：

Person(p)∧PD(e)∧Walk(e1)∧SpeedUp(e2)∧Run(e3)∧SpeedQuality(s)∧SpeedQuality(s1)∧SpeedQuality(s2)∧SpeedQuality(s3)∧T(te)∧T(te1)∧T(te2)∧T(te3)　(29)

该公式说：p 是一个人；存在续存体 e、散步的续存体 e1、加速的续存体 e2、跑步的续存体 e3；s 与 si 是速度性质；te、te1、te2、te3 是时间。

下面的公式说：p 在时间 te 期间存在：

PRE(p,te)　(30)

关系断言（注意 DOLCE 已保证质“l”位于速度空间中）：

P(l,SpeedSpace)∧P(l1,SpeedSpace)∧P(l2,SpeedSpace)∧P(l3,SpeedSpace)∧qt(s,e)∧ql(l,s,te)∧qt(s1,e1)∧ql(l1,s1,te1)∧qt(s2,e2)∧ql(l2,s2,te2)∧qt(s3,e3)∧ql(l3,s3,te3)∧e = e1+e2+e3∧PC_C(p,e)　(31)

该公式说：l、l1、l2 与 l3 是 SpeedSpace 中的位置。它还说：s、s1、s2 与 s3 分别是续存体 e、e1、e2 与 e3 的性质，并各有位置 l、l1、l2 与 l3。最后，它说：p 恒常地参与续存体 e，而 e 是续存体 e1、e2、e3 之和。

现在我们可以刻画散步与跑步的核心属性：它们是参与者的速度在其中定性稳定的事件。公式 (32) 通过强制要求一个散步（或跑步）续存体的速度性质在该续存体期间保持同一位置（比如说
===== [原文第 18 页] =====

落在散步或跑步对应的范围内）来表达这一点（脚注 14）。加速事件是这样的事件：其中一个过程的频率增加。在本具体情形中，变化导致从散步过程过渡到跑步过程。

（脚注 14：在 DOLCE 中，这可以通过在一个定性的速度空间中测量该性质来完成。例如，取一个只有两个值的空间，如“规律速度”与“变化速度”。当一个事件只有有限的速度变化时（例如按照该空间的粒度），其关联的速度质即为“规律速度”。）

为刻画速度规律变化的事件，我们引入公式 (33)：该公式说，事件中至少存在一次速度变化，且事件中的任何速度变化都只能使速度增加（这里 <speed 是速度性质空间中的次序）：

(qt(s,x)∧(Walk(x)∨Run(x))) → ∀li,lj,ti,tj(ql(li,s,ti)∧ql(lj,s,tj)∧P(ti,tx)∧P(tj,tx) → li = lj)　(32)

qt(s,x)∧SpeedUp(x) → ∃li,lj,ti,tj(P(ti,tx)∧P(tj,tx)∧ql(li,s,ti)∧ql(lj,s,tj)∧li≠lj)∧∀li,lj,ti,tj(P(ti,tx)∧P(tj,tx)∧ql(li,s,ti)∧ql(lj,s,tj) → (li ⩽speed lj ↔ ti < tj))　(33)

DOLCE 与这些针对案例 3.2 的特定公式已足以建模本节例子。要建模速度变化中的连续性，可以使用公式 (22) 中所采用的方法。

与前一个案例一样，这里给出的模型展示了 DOLCE 中处理此类场景最自然的建模进路。

### 3.4. 案例 4：事件变化

“一个人正走向车站，但在他到达之前，他转身回了家。”

依照 DOLCE 的观点，这个案例由对应于不同计划之执行的若干（子）事件组成：到达车站与回到家。第一个事件（一个人走向车站）与第三个事件（一个人回家）是过程，它们意在作为某次计划执行的一部分，即分属不同完成的部分。中间事件是一个完成（朝某个方向转身），它是第二个计划即“回到家”的一部分。为该案例建模，需要把（子）事件的目纳入形式化。

我们为案例 4 建模所需的 DOLCE 类别是：物理对象（POB）、施动物理对象（APO）、概念（C）、过程（PRO）、完成（ACC）、时间性质（TQ）与时间（T）。我们还将使用 DirectionQuality 与 SpeedQuality 作为性质类别的特化。就关系而言，我们使用：包摄（IS_A）、恒常参与（PC_C）、在场（PRE）、部分学和（+）、部分（P）、质（ql）、内寓（qt）、分类（CF）、时间次序（<）。此外，我们引入新关系 ExecutesPlan 以连接续存体与计划。该关系用于陈述一个事件符合计划要求。例如，若计划 p 规定某人必须先到点 A 再到点 B，则任何把该人带到点 A 的事件 e 都满足 ExecutesPlan(e,p)，因为它执行了计划，即便它没有完成计划。图 6 描绘了一些相关类与关系。

===== [原文第 19 页] =====

[图：案例 4 的 DOLCE 分类体系片段与相关关系。图见原文档]

形式上，案例 4 可以表达如下。

分类学断言：

Person(x) → APO(x)　(34)
DirectionQuality(x) → TQ(x)　(35)
SpeedQuality(x) → TQ(x)　(36)
Walk(x) → PRO(x)　(37)
Turn(x) → ACC(x)　(38)
Plan(x) → C(x)　(39)

以上公式说：人是施动物理对象；方向性质与速度性质都是续存体的性质。

我们为该案例建模所需的元素是：一个人、一个续存体、两个散步事件与一个转身事件、两个计划与三个时间：

Person(a)∧PD(e)∧Walk(e1)∧Turn(e2)∧Walk(e3)∧Plan(p1)∧Plan(p2)∧T(te1)∧T(te2)∧T(te3)　(40)

陈述时间约束与各元素的存在：

te1 < te2 < te3∧ql_T(te1,e1)∧ql_T(te2,e2)∧ql_T(te3,e3)∧PRE(a,te)∧PRE(p1,te1)∧PRE(p2,te2)∧PRE(p2,te3)∧¬PRE(p1,te2)∧¬PRE(p1,te3)∧¬PRE(p2,te1)　(41)

===== [原文第 20 页] =====

公式 (41) 给出时间的次序：ti 是续存体 ei 的时间；人 a 在所有时刻都在场；计划 p1 在 e1 期间在场，计划 p2 在 e2 与 e3 期间在场。它还说：计划 p1 不在 e2 与 e3 期间在场，而计划 p2 不在 e1 期间在场。

下面的公式把执行关系的使用限定为一个续存体与一个概念组成的对，我们不再进一步刻画它：

ExecutesPlan(x,y) → PD(x)∧C(y)　(42)

我们用 t2i 与 t2f 表示事件 e2 的初始与最终时间：

DirectionQuality(s)∧qt(s,e)∧ql(l1,s,te1)∧ql(l2,s,te2)∧ql(l3,s,te3)∧ql(l1,s,t2i)∧ql(l3,s,t2f)∧l1≠l3∧e = e1+e2+e3∧PC_C(a,e)∧ExecutesPlan(e1,p1)∧ExecutesPlan(e2+e3,p2)　(43)

公式 (43) 说：事件 e 的方向性质 s 在转身子事件 e2 期间发生变化；事件 e1 执行计划 p1，事件 e2+e3 执行计划 p2。最后，它说 e1、e2 与 e3 跨越整个事件 e，且人 a 参与整个事件。

为陈述事件 x 是一个散步事件，我们可以使用与案例 3.2 中类似引入的公式，下面记为 (44)。为刻画转身事件 y 的核心属性，我们使用公式 (45)，其中 l1 与 l3 与公式 (43) 中相同，并用 ty、tyi 与 tyf 分别表示事件 y 的时间区间及其初始与最终瞬点（脚注 15）。

SpeedQuality(s)∧qt(s,x)∧Walk(x) → ∀li,lj,ti,tj(ql(li,s,ti)∧ql(lj,s,tj)∧P(ti,tx)∧P(tj,tx) → li = lj)　(44)

DirectionQuality(s)∧qt(s,y)∧Turn(y)∧ql(l1,s,tyi)∧ql(l3,s,tyf)∧ti<tj∧l1<l3∧P(ti,ty)∧P(tj,ty)∧ql(li,s,ti)∧ql(lj,s,tj)∧li+ri=lj+rj=l3 → 0⩽ri<rj　(45)

（脚注 15：为完备起见，应补充 li > lj 时的对称条件。）

我们在此遵循的建模进路是 DOLCE 中处理此类场景的首选进路。

### 3.5. 案例 5：概念演化

背景：婚姻是存在于大多数社会与文化系统之中、两个人之间的一种契约，它可以在重大方面（如性别限制）与次要方面（如解除婚姻的程序）发生变化。“婚姻是一种受民事与社会约束规范的契约。这些约束可以变化，但婚姻的含义随时间保持延续。”

关于概念的本性存在分歧，包括概念是否可以在保持同一的同时随时间变化。有人主张概念具有稳定本性（其刻画不可随时间变化），另一些人则持相反意见（Masolo et al., 2019）。与第 3.1 节给出的人工物情形相似，DOLCE 并不规定采纳其中哪一种观点，从而允许知识工程师选择更契合其建模需求与世界观的那种。例如，上面提到的例子假定概念可以随时间持存而其刻画部分地变化。具体而言，它指向一个社会场景：刻画某个社会—文化系统的概念因社会的法律与文化演化而在不同时期关联不同的规则。因此，就本案例而言我们采取这一视角。

===== [原文第 21 页] =====

我们为案例 5 建模所需的 DOLCE 类别是：社会对象（SOB）、概念（C）与时间（T）。就关系而言，我们使用：包摄（IS_A）、在场（PRE）与分类（CF）。图 7 描绘了案例 5 所用的 DOLCE 类与关系。

[图：案例 5 的 DOLCE 分类体系片段与相关关系。图见原文档]

形式上，案例 5 可以表达如下。

分类学断言（一种社会关系 SocRelationship 对应人与人之间的各种结合类型；社会婚姻与法律婚姻两个概念意在作为 DOLCE 概念类别中的元素）：

SocMarriage(x) → C(x)　(46)
LegMarriage(x) → C(x)　(47)
SocRelationship(x) → SOB(x)　(48)

我们所需的元素与时间约束是：一个社会关系 M、一个社会婚姻概念 sm、两个法律婚姻概念以及两个时间：

SocRelationship(M)∧SocMarriage(sm)∧LegMarriage(lm)∧LegMarriage(lm′)∧T(t)∧T(t′)　(49)

===== [原文第 22 页] =====

该社会关系在两个时间都成立，社会婚姻亦然，一个法律婚姻概念在 t 存在，另一个在 t′ 存在。然后，各元素的存在如下：

PRE(M,t)∧PRE(M,t′)∧PRE(sm,t)∧PRE(sm,t′)∧PRE(lm,t)∧¬PRE(lm,t′)∧¬PRE(lm′,t)∧PRE(lm′,t′)　(50)

关系断言很简单：首先，两个法律概念是不同的；其次，若社会关系在某时刻被社会婚姻概念分类，则它必须满足该时刻存在的法律概念：

lm≠lm′∧(CF(sm,M,t) → CF(lm,M,t))∧(CF(sm,M,t′) → CF(lm′,M,t′))　(51)

同一个社会婚姻概念 (sm) 跨时间持存，从 t 到 t′，而其法律刻画发生变化（从 lm 到 lm′）。要让 sm 在 t 时刻对一个婚姻关系 M 进行分类，必须让 M 在 t 时刻也被分类为法律婚姻 lm（因此满足概念 lm 在 t 时刻是 sm 的必要条件），而在 t′ 时刻则必须让 M 被 sm 分类，此时 sm 依赖 lm′。

这里给出的模型在 DOLCE 中对此类场景相当自然。通过改变我们在本案例初始讨论中所作的假设，可以提出其他进路，例如把角色理论应用于概念。还应注意，这些建模进路不限于纯社会概念。它们也适用于依赖技术的概念，例如“道路”这一概念，它在历史上具有不同的资格条件（如古罗马时期、19 世纪或今天）。

## 4. 本体使用与社区影响

基础本体在若干社区（横跨概念建模、语义网、自然语言处理等）中享有毁誉参半的名声。大多数数据密集型应用直觉上需要它们，但其精确用途在设计方法学的不同步骤上并未被广泛认同，且当然不是出于同样的原因。因此，DOLCE 的广泛应用涵盖从简单复用其少数类别，到深入采用其完整的公理化版本。我们在此对 DOLCE 的 OWL 版本、应用领域清单与具体复用案例作简要描述，并对基础进路之于本体设计的当前机遇作若干评论。（关于为制定中的 ISO 21838 标准而新近生产的 DOLCE CLIF 与 OWL 版本，见 http://www.loa.istc.cnr.it/index.php/dolce/。）

DOLCE 的“精简（lite）”版本考虑了语义网建模实践的需求，以及自然语言处理词库中对简化语义的需求。它们也回应了对 DOLCE 类别作某些扩展的需求，方法是复用 D&S（Description and Situations，描述与情境）本体设计模式框架；该框架早期设计用于克服 OWL 的表达力限制，后在 OWL2 中得到极大便利——通过双关命名（punning，即把同一常量同时用作类、个体或二元关系的名称）（W3C OWL Working Group, 2012）。

特别是，DOLCE+D&S Ultralite（脚注 16）（DUL）OWL 本体意在向语义网社区普及 DOLCE。DUL 使用 DOLCE、D&S 以及若干其他本体设计模式（Plan（脚注 17）、

（脚注 16：http://www.ontologydesignpatterns.org/ont/DUL/dul.owl）

（脚注 17：http://www.ontologydesignpatterns.org/cp/owl/basicplan.owl）

===== [原文第 23 页] =====

InformationObject（脚注 18）与 Collection，它们扩展了 DOLCE。（Presutti and Gangemi, 2016）把 DUL 描述为由那些整合理论所启发的本体设计模式架构，（Gangemi, 2008）则在 D&S 中给出了计划、信息对象与集合的整合公理化。DUL 是这些理论的 OWL 版本经多次精炼与整合的结果。构想 DUL 的主要动机包括：(i) 直观的术语（例如用 Object 与 Event 取代 Endurant 与 Perdurant）；(ii) 更轻的公理化（例如放弃某些谓词的时间索引）；(iii) 整合其他理论；(iv) 面向语义网的 OWL2 建模风格。

（脚注 18：http://www.ontologydesignpatterns.org/cp/owl/informationrealization.owl）

如（Presutti and Gangemi, 2016）所报告，即便仅作非穷尽搜索，也会让人偶遇 DUL 的大量复用，其中引用了 25 个大型本体项目，涵盖：电子学习系统、水质系统；多媒体中的标注分面、内容标注、音视频形式描述；医学中的颅内动脉瘤建模、医学影像与神经影像标注、生物医学研究建模；法律；事件；地理空间数据；机器人与自动化；工业与智能产品、纺织制造；网络安全；企业集成；流程挖掘；灾害管理；语义传感器网络；客户关系管理。

此外，DUL 还被用作改进现有语义资源的工具。例如在 DBpedia 中识别并修复了数以百万计的不一致，并即时发现了对 DBpedia 本体公理完全不可见的建模反模式（Paulheim and Gangemi, 2015）。另一个例子是 DUL 被用于提升词法资源的质量：从 DOLCE 之初即被用于重组 WordNet 顶层，并促使普林斯顿 WordNet 开发者在其词库中加入个体/类之分（Gangemi et al., 2003）；直到近期大规模的 Framester 知识图谱（Gangemi et al., 2016），它在框架语义学下统一了许多不同的语言学数据库，并把它们映射到广泛使用的本体之上，共同以 DUL 为底座。若 干其他标准或事实标准也基于 DUL 或与之兼容，例如 CIDOC CRM（CIDOC Conceptual Reference Model）（脚注 19）、SSN（Semantic Sensor Network Ontology，语义传感器网络本体）（脚注 20）与 SAREF（Smart REFerence Ontology，智能参照本体）（脚注 21）。

（脚注 19：http://www.cidoc-crm.org/）

（脚注 20：https://w3c.github.io/sdw/ssn）

（脚注 21：https://saref.etsi.org）

一条重要经验是，DOLCE 可用于促成不同的设计进路：

(1) 作为上层本体，以支持就少数区分达成最小共识；
(2) 作为富有表达力的公理化理论，以把本体论承诺与定义良好的判据联系起来，并进行（细致的）意义协商；
(3) 作为连贯性/一致性稳定器，能够揭示概念化相对其领域模式与数据存在的问题；该进路也可用于揭示非预期的推理，即便未出现不一致；
(4) 作为模式之源，通过应用 DOLCE 中编码的良好实践来提升本体质量，并最终改善语义互操作性。

尤其是 (3) 与 (4)，对当前由 Web 利益相关方维护的庞大知识图谱的需求而言是核心；而 (2) 也终于开始作为一种潜在工具出现，用以帮助澄清过去较少倾向于形式化的领域（如社会学）背后的语义。

===== [原文第 24 页] =====

**致谢**

多年来，许多人对 DOLCE 的应用、对最佳建模进路的讨论，以及对 DOLCE 模块化扩展的开发作出了贡献。我们借此机会特别感谢 Emanuele Bottazzi、Francesco Compagno 与 Alessandro Oltramari。DOLCE 是作为欧洲项目 WonderWeb（IST-2001-33052）的一部分被构想与开发的，此后被许多公共与工业项目复用。其中，作者们感谢欧洲项目 OntoCommons（GA 958371）对本论文写作的共同资助。

**参考文献**

（译注：依翻译规范，参考文献条目保留英文原文。）

Biccheri, L., Ferrario, R. & Porello, D. (2020). Needs and Intentionality. In B. Brodaric and F. Neuhaus (Eds.), Formal Ontology in Information Systems - Proceedings of the 11th International Conference, FOIS 2020. Frontiers in Artificial Intelligence and Applications (Vol. 330, pp. 125–139). Amsterdam, The Netherlands: IOS Press.
Borgo, S. & Masolo, C. (2009). Foundational Choices in DOLCE. In S. Staab and R. Studer (Eds.), Handbook on Ontologies (2nd ed.). Springer.
Borgo, S. & Vieu, L. (2009). Artifacts in Formal Ontology. In A. Meijers (Ed.), Handbook of the Philosophy of the Technological Sciences. Technology and Engineering Sciences (Vol. 9, pp. 273–307). Elsevier.
Borgo, S., Carrara, M., Garbacz, P. & Vermaas, P.E. (2010). Formalizations of functions within the DOLCE ontology. In Proceedings of the Eighth International Symposium on Tools and Methods of Competitive Engineering TMCE (Vol. 1, pp. 113–126). Citeseer.
Borgo, S., Franssen, M., Garbacz, P., Kitamura, Y., Mizoguchi, R. & Vermaas, P.E. (2014). Technical artifacts: An integrated perspective. Appl. Ontology, 9(3-4), 217–235.
Bottazzi, E. & Ferrario, R. (2009). Preliminaries to a DOLCE Ontology of Organizations. International Journal of Business Process Integration and Management, Special Issue on Vocabularies, Ontologies and Business Rules for Enterprise Modeling, 4(4), 225–238.
Casati, R. & Varzi, A.C. (Eds.) (1996). Events. Aldershot: Dartmouth.
Conigliaro, D., Ferrario, R., Hudelot, C. & Porello, D. (2017). Integrating Computer Vision Algorithms and Ontologies for Spectator Crowd Behavior Analysis. In V. Murino, M. Cristani, S. Shah and S. Savarese (Eds.), Group and Crowd Behavior for Computer Vision, 1st Edition (pp. 297–319). Academic Press. doi:10.1016/B978-0-12-809276-7.00016-3.
Ferrario, R. & Oltramari, A. (2004). Towards a Computational Ontology of Mind. In A.C. Varzi and L. Vieu (Eds.), Formal Ontology in Information Systems, Proceedings of the Intl. Conf. FOIS 2004 (pp. 287–297). IOS Press.
Ferrario, R. & Porello, D. (2015). Towards a Conceptualization of Sociomaterial Entanglement. In H. Christiansen, I. Stojanovic and G.A. Papadopoulos (Eds.), Modeling and Using Context - 9th International and Interdisciplinary Conference, CONTEXT 2015, Lanarca, Cyprus, November 2-6, 2015. Proceedings. Lecture Notes in Computer Science (Vol. 9405, pp. 32–46). Springer. doi:10.1007/978-3-319-25591-0_3.
Fitting, M. & Mendelsohn, R.L. (2012). First-order modal logic (Vol. 277). Springer Science & Business Media.
Gangemi, A. (2008). Norms and plans as unification criteria for social collectives. Autonomous Agents and Multi-Agent Systems, 17(1), 70–112. doi:10.1007/s10458-008-9038-9.
Gangemi, A., Guarino, N., Masolo, C. & Oltramari, A. (2003). Sweetening WORDNET with DOLCE. AI Mag., 24(3), 13–24. doi:10.1609/aimag.v24i3.1715.
Gangemi, A., Alam, M., Asprino, L., Presutti, V. & Recupero, D.R. (2016). Framester: A Wide Coverage Linguistic Linked Data Hub. In EKAW.
Gärdenfors, P. (2000). Conceptual Spaces: the Geometry of Thought. Cambridge, Massachussetts: MIT Press.
Guarino, N. (2009). The Ontological Level: Revisiting 30 Years of Knowledge Representation. In A. Borgida, V.K. Chaudhri, P. Giorgini and E.S.K. Yu (Eds.), Conceptual Modeling: Foundations and Applications - Essays in Honor of John Mylopoulos. Lecture Notes in Computer Science (Vol. 5600, pp. 52–67). Springer. doi:10.1007/978-3-642-02463-4_4.
Guarino, N. & Welty, C.A. (2002). Evaluating ontological decisions with OntoClean. Commun. ACM, 45(2), 61–65. doi:10.1145/503124.503150.
Guarino, N. & Welty, C. (2009). An Overview of OntoClean. In S. Staab and R. Studer (Eds.), Handbook on Ontologies. International Handbooks on Information Systems (pp. 201–220). Springer Berlin Heidelberg. doi:10.1007/978-3-540-92673-3_9.
ISO 24707 (2018). ISO/IEC-24707:2018 - Information technology — Common Logic (CL): a framework for a family of logic-based languages. International Organization for Standardization.

===== [原文第 25 页] =====

Kutz, O. & Mossakowski, T. (2011). A Modular Consistency Proof for DOLCE. In W. Burgard and D. Roth (Eds.), Proceedings of the Twenty-Fifth AAAI Conference on Artificial Intelligence, AAAI 2011, San Francisco, California, USA, August 7-11, 2011. AAAI Press. http://www.aaai.org/ocs/index.php/AAAI/AAAI11/paper/view/3754.
Masolo, C., Borgo, S., Gangemi, A., Guarino, N. & Oltramari, A. (2003). WonderWeb Deliverable D18. Technical report, CNR.
Masolo, C., Vieu, L., Bottazzi, E., Catenacci, C., Ferrario, R., Gangemi, A. & Guarino, N. (2004). Social Roles and their Descriptions. In Proceedings of the 9th International Conference on the Principles of Knowledge Representation and Reasoning (KR-2004) (pp. 267–277).
Masolo, C., Sanfilippo, E., Lamé, M. & Pittet, P. (2019). Modeling Concept Drift for Historical Research in the Digital Humanities. In 1st International Workshop on Ontologies for Digital Humanities and their Social Analysis (WODHSA).
Mizoguchi, R., Kitamura, Y. & Borgo, S. (2016). A unifying definition for artifact and biological functions. Appl. Ontology, 11(2), 129–154.
Paulheim, H. & Gangemi, A. (2015). Serving DBpedia with DOLCE - More than Just Adding a Cherry on Top. In The Semantic Web - ISWC 2015. ISWC 2015, Part I (pp. 180–196). Springer, Cham. doi:10.1007/978-3-319-25007-6_11.
Porello, D., Bottazzi, E. & Ferrario, R. (2014a). The Ontology of Group Agency. In P. Garbacz and O. Kutz (Eds.), Formal Ontology in Information Systems, Proceedings of the Intl. Conf. FOIS 2014. Frontiers in Artificial Intelligence and its Applications (Vol. 267, pp. 183–196). IOS Press.
Porello, D., Bottazzi, E. & Ferrario, R. (2014b). The Ontology of Group Agency. In FOIS (pp. 183–196).
Porello, D., Setti, F., Ferrario, R. & Cristani, M. (2013). Multiagent Socio-technical Systems. An Ontological Approach. In T. Balke, F. Dignum, M.B. Riemsdijk and A.K. Chopra (Eds.), Coordination, Organisations, Institutions and Norms in Agent Systems IX (COIN 2013). LNAI (Vol. 8368, pp. 42–63). Springer Verlag.
Presutti, V. & Gangemi, A. (2016). Dolce+D&S Ultralite and its main Ontology Design Patterns. Ontology Engineering with Ontology Design Patterns, 25, 81–103.
Vieu, L., Borgo, S. & Masolo, C. (2008). Artefacts and Roles: Modelling Strategies in a Multiplicative Ontology. In C. Eschenbach and M. Grüninger (Eds.), Formal Ontology in Information Systems, Proceedings of the Fifth International Conference, FOIS 2008, Saarbrücken, Germany, October 31st - November 3rd, 2008. Frontiers in Artificial Intelligence and Applications (Vol. 183, pp. 121–134). IOS Press. doi:10.3233/978-1-58603-923-3-121.
W3C OWL Working Group (2012). OWL 2 Web Ontology Language Document Overview (Second Edition) - W3C Recommendation 11 December 2012. World Wide Web Consortium (W3C). http://www.w3.org/TR/owl2-overview/.
