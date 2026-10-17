# SUMO 概述：走向标准上层本体（FOIS 2001）

> 原文：SUMO 概述论文 Towards-a-Standard-Upper-Ontology (Niles-Pease FOIS 2001).pdf ｜ 来源：ACM FOIS 2001 ｜ 原文页数：8 页
> （译注：原文章节编号即由第 3 节直接跳至第 5 节，并无第 4 节，译文依原文保留。）

===== [原文第 1 页] =====

走向标准上层本体

Ian Niles, Adam Pease
Teknowledge Corporation
1810 Embarcadero Road, Palo Alto, CA 94303
[iniles,apease]@teknowledge.com

**摘要** —— 建议上层合并本体（Suggested Upper Merged Ontology，SUMO）是一个上层本体（upper level ontology），已被提交作为标准上层本体工作组（The Standard Upper Ontology Working Group）的起始文档；该工作组是 IEEE 批准设立的工作组，由来自工程学、哲学与信息科学领域的研究者共同组成。SUMO 为通用术语提供定义，并作为更具体的领域本体（domain ontology）的基础。本文概述了创建当前版本 SUMO 所采用的策略，讨论了我们在构建该本体过程中面临的一些挑战，并详细描述了其中最一般的概念及这些概念之间的关系。

**分类与描述符** —— I.2.4〔知识表示形式体系与方法〕：人工智能——表示（过程式与基于规则）、语义网络。
**通用术语** —— 文档、语言、标准化、理论。
**关键词** —— 本体（ontologies）、知识交换格式（Knowledge Interchange Format）。

**1. 引言**

前沿软件应用正在催生对一整套精确概念的迫切需求。网络搜索之所以受限，是因为用户必须以关键词的形式表达其概念。自动自然语言理解（无论口语还是书面语）受制于语言本身的歧义。软件集成之所以受阻，是因为工程师往往以临时、非正式的方式定义建模概念。

为了使电子商务与软件集成能够持续进步，我们必须赋予计算机一种丰富程度更接近人类语言的通用语言。遗憾的是，就现状而言，精确性与表达力之间存在一种权衡。一方面，计算机可读的语言颇为贫乏——它们只允许计算机表示非常具体且有限的事物。另一方面，人类语言几乎可以表达任何人想要表达的内容。然而，人类语言中如此多的术语与结构是模糊或歧义的，以至于这些语言在向计算机规定含义时并不十分有用。

计算机科学、人工智能、哲学、图书馆学与语言学等领域的研究，正有助于满足对一套全面、形式化本体的需求。所有这些领域在为构成我们这个世界的实体与

许可声明：在出于个人或课堂使用目的而制作本作品全部或部分的数字或硬拷贝时，无须付费，前提是这些拷贝不得用于营利或商业利益，且每份拷贝须保留本声明并在首页给出完整引文。其他方式的复制、再出版、张贴到服务器或向邮件列表分发，均须事先获得特定许可并（或）支付费用。
FOIS'01，2001 年 10 月 17–19 日，美国缅因州奥甘奎特。
版权所有 2001 ACM 1-58113-377-4/01/0010…$5.00。

===== [原文第 2 页] =====

事件创建标准描述与术语方面具备经验 [18]。然而，这些领域当中没有任何一个能够单独构建出一套标准的上层本体。计算机科学家与哲学家在其各自共同体内部就构建所需的大型、宽覆盖本体缺乏共识，尽管他们拥有必要的形式语言。图书馆员与语言学家拥有创建大型本体的使命，但这些本体通常缺乏推理与决策所需的形式化定义。

认识到既需要大型本体、也需要一个走向免费、公开标准的开放过程之后，一群来自工程学、哲学与信息科学领域的多元化研究者走到一起，致力于使标准上层本体（Standard Upper Ontology，SUO）成为现实。SUO 邮件列表于 2000 年 5 月创建，很快便拥有超过 150 名订阅者。详述 SUO 工作范围与目的的项目授权请求（Project Authorization Request，PAR）于 10 月提交至 IEEE，并于 12 月被批准为第 P1600.1 工作组，由 James Schoening 担任主席。

标准上层本体（SUO）将为通用术语提供定义，并将作为更具体的领域本体的基础。据估计，它最终将包含 1000 至 2500 个术语，且每个术语大约有十条定义性陈述。SUO 将有多种用途，其中一部分可概述如下。

- 新知识库与数据库的设计。开发者可基于一个共同本体来精心构造新知识并定义新数据元素，从而获得与其它合规系统之间某种程度的互操作性（interoperability）。
- 既有数据库的复用/集成。来自现有系统的数据元素只需一次性映射到一个共同本体即可。
- 领域特定本体的集成。此类本体（若与 SUO 合规）将能够凭借共享的术语与定义（在某种程度上）实现互操作。

**2. SUMO 方法论**

SUMO（建议上层合并本体）是在 Teknowledge 公司创建的一个本体，创建过程中广泛吸纳了 SUO 邮件列表的意见，并已被提交作为 SUO 工作组的起始文档。SUMO 的构建方式是将公开可用的本体内容 [12] 合并为一个单一、全面且内聚的结构。这些内容包括 Ontolingua 服务器上可用的本体、John Sowa 的上层本体、ITBM-CNR 开发的本体、各种部分拓扑学（mereotopology）理论以及其他来源。SUMO 的知识表示语言是 KIF（知识交换格式，Knowledge Interchange Format）（Genesereth，1991）的一个版本，称为 SUO-KIF。它是 KIF 的一个略有简化的版本，其本身也是一项独立的拟议标准化工作。当前版本 SUO-KIF 的规范可在 http://suo.ieee.org/suo-kif.html 获取。SUMO 是一项正在进行的工作，并以每周一次的频率持续增长。截至 2001 年 7 月，该本体包含 654 个术语和 2351 条断言。该本体可在线浏览（http://ontology.teknowledge.com:8080/rsigma/SKB.jsp），且所有版本的本体源文件均可下载（http://ontology.teknowledge.com/cgi-bin/cvsweb.cgi/SUO/）。

我们在创建 SUMO 时所遵循的流程可概述如下。第一步是识别所有不带许可限制的高层本体内容。这些内容包括 Ontolingua 服务器与 ITBM-CNR 上可用的本体库、John Sowa 的上层本体 [19]、Russell 与 Norvig 的上层本体 [15]、James Allen 的时间公理 [1]、Casati 与 Varzi 关于"洞"（holes）的形式理论

===== [原文第 3 页] =====

[4]、Barry Smith 关于边界的本体 [17, 18]、Nicola Guarino 的形式部分拓扑学 [2,3]，以及对计划与过程的各种形式表示，包括 CPR [13] 和 PSL [16]。在识别出所有相关内容并将其链接到 SUO 网站（http://suo.ieee.org/refs.html）之后，这些内容被翻译为 SUO-KIF。

在本体内容（即"语法合并"）的翻译完成之后，我们面临了更为困难的"语义合并"任务，即将所有这些不同的本体组合为一个单一、一致且全面的框架。这些本体首先被划分为两类，即定义非常高层概念的本体与定义较低层概念的本体。第一类包含 John Sowa 的上层本体与 Russell 和 Norvig 的上层本体，第二类包含其余所有内容。在完成这一划分之后，两个上层本体被融合为单一的概念结构。由于两个源本体都非常精炼，并包含大量重叠的内容，这一合并没有造成任何严重的实践或理论问题。随后，这一合并后的本体被用作对齐所有其它已转换为 SUO-KIF 内容的基础。

在将较低层内容与基础本体对齐时，我们遇到了四类情形。在第一类情形中，本体的叶端没有任何内容与待映射的概念/公理相对应，而该概念/公理被认为是有用的，且不会违反任何备受珍视的哲学原则。一旦决定将某个概念/公理纳入合并后的本体，剩下的只是为它找到一个合适的位置。在某些情况下，这需要在既有概念与新内容之间建立一些中间层概念。

在第二类情形中，新概念/公理被判定在我们期望获得广泛应用与接受的模式中显得格格不入。此类判断当然带有一定主观性，但这不应削弱本体合并/对齐的重要性，正如主观性不会减损司法判决的意义一样。第二类情形的一个例子是"中介实体"（Mediating Entity）这一概念，它出现在 John Sowa 的上层本体中。该概念源自哲学家 Charles S. Peirce 的工作 [14]，对应于他的"第三性"（Thirdness）观念，即将两个其它事物带入某种关系之中的任何事物。尽管这一观念在哲学上或许是不可或缺的，但很难在一个面向工程的语境中为其存在找到正当理由，因此它被从合并后的本体中移除。

在第三类情形中，合并本体中的某个元素与待映射的概念/公理之间存在完全的重叠——术语可能不同，但新概念与合并本体中已有概念具有相同的语义内容；就公理而言，新公理与某个已有公理之间存在逻辑等价（equivalent）关系。这类情形的一个例子见于各种部分拓扑学理论。一些哲学家以 'part-of'（部分关系）作为基本观念来构造其公理，一些使用 'overlaps'（重叠），还有一些使用某种 'connection'（连接）观念。然而，这些观念是相互可定义的，因此以一个概念构造的公理可以轻易地翻译为以其它概念构造的公理。

我们在将基础本体与较低层内容合并时遇到的最后一类情形，是新内容与合并本体中已有概念或公理之间存在部分重叠。这类情形代表了本体合并/对齐中最大的挑战之一。许多需要纳入的内容块会在不同程度上不相容。在某些情况下，可以通过微调概念的定义或公理的形式化来弥合这些不相容；在另一些情况下，则可能需要大规模的理论修正。例如，考虑 'Class'（类）与 'Set'（集合）这两个概念之间的重叠。'Class' 概念出现在 John Sowa 的本体中，

===== [原文第 4 页] =====

在那里它指的是一组构成某种类似于自然种类（natural kind）的事物。'Set' 概念则出现在 Ontolingua 服务器上可用的集合论（set theory）本体中。在很大程度上，这两个概念的行为方式相同。事物可以是类与集合的元素，子类（subclass）与子集都有良好定义，类与集合都可以被划分、不相交（disjoint）等等。尽管这两个概念之间存在这种高度的相似性，我们仍决定在 SUMO 中同时保留两者。我们将在下一节讨论这些概念的精确定义以及它们之间的关系。

**3. SUMO 顶层**

尽管上一节所概述的流程与示例应有助于理解该本体，但解释 SUMO 结构与内容的最佳方式，是系统地呈现其最高层概念及这些概念之间的关系。图 1 是这些概念的一个快照（snapshot），其中的缩进表示涵盖（subsumption，即上下位包含）关系。SUMO 的根节点与许多本体一样是 'Entity'（实体），该概念涵盖 'Physical'（物理的）与 'Abstract'（抽象的）。前一类别包括在时空中有位置的一切事物，后一类别包括其余一切。

[图：图 1 SUMO 顶层结构，图见原文档]

**图 1：SUMO 顶层**

在 'Physical' 概念之下，我们有不相交的 'Object'（对象）与 'Process'（过程）两个概念。这两个观念之间区别的存在与性质，曾在 SUO 邮件列表上引发激烈争论。据持 3D 取向者（即有时被称为"持存论者" endurantists）的观点，对象与过程之间存在一种基本的、范畴性的区别。而据持 4D 取向者（"续存论者" perdurantists）的观点，则不存在此种区别。3D 取向设定对象不同于过程，对象在其存在的任一时刻都完全在场；而 4D 取向则将一切视为时空虫（space-time worm，或此类虫的一个切片）。在后一种观点下，典型的过程与对象不过是时空现象连续体的两个相反端点。当前版本的 SUMO 体现了一种 3D 取向，即把 'Object' 与 'Process' 设为父节点 'Physical' 之下不相交的兄弟节点。我们采用这一取向的原因是，我们希望纳入来自 PSL 等过程相关本体以及来自形式部分拓扑学（后者预设一种实质性的对象观念）的内容。

===== [原文第 5 页] =====

在 'Object' 概念之下紧接有两个不相交的概念，即 'SelfConnectedObject'（自连接对象）与 'Collection'（集合体）。'SelfConnectedObject' 是其所有部分彼此之间以中介或直接方式相连接的任一 'Object'。这一定义已被以多种方式形式化，我们在 SUMO 中纳入如下公理。

```
(<=> 
(instance-of ?OBJ SelfConnectedObject) 
 (forall (?PART1 ?PART2) 
   (=>  
(and  
(part-of ?PART1 ?OBJ) 
     (part-of ?PART2 ?OBJ)) 
    (connected ?PART1 ?PART2))))  
```

其中 connected 是连接关系的一种广义观念，按 Simons [17] 的方式，它涵盖对一个整体的特定划分之上的中介与直接统合关系，例如：

```
(=> (and  
(instance-of ?P1 ?DIV) 
  (instance-of ?P2 ?DIV) 
  (or  
(immedicately-connected ?P1 ?P2) 
   (exists (?P3) 
     (and  
(instance-of ?P3 ?DIV) 
      (connected ?P1 ?P3) 
      (immediately-connected ?P2 ?P3))))) 
 (connected ?P1 ?P2)) 
```

'SelfConnectedObject' 概念被划分为两个概念：'ContinuousObject'（连续对象）与 'CorpuscularObject'（微粒对象）。这两个概念均借用自 John Sowa 的本体。'ContinuousObject' 是这样一种 'Object'：其每一部分在每一相关方面都与其它每一部分相似。更精确地说，当某事物的所有部分（直至某个未指定的粒度，granularity，层级）都具有整体的属性时，它便是一个 'ContinuousObject'。因此，水、黏土等物质将是 'ContinuousObject' 的子类，表面、地理区域等地形位置也是如此。形式上，'ContinuousObject' 与 'CorpuscularObject' 之间的区别可用 SUMO 中的如下公理来刻画。

```
(=> 
   (and 
      (subclass-of ?OBJECTTYPE ContinuousObject) 
      (instance-of ?OBJECT ?OBJECTTYPE) 
      (part-of ?PART ?OBJECT))    (instance-of ?PART ?OBJECTTYPE)) 

(equal CorpuscularObject (ComplementFn ContinuousObject)) 
```

与 'SelfConnectedObject' 不相交的是 'Collection'。'Collection' 由彼此不相连接的部分构成，这些部分与其相应 'Collection' 之间的关系在 SUMO 中称为 'member'（成员）。SUMO 中的如下公理要求不存在空集合体。

```
(=> 
   (instance-of ?COLL Collection) 
   (exists (?OBJ) 
      (member ?OBJ ?COLL)))
```

===== [原文第 6 页] =====

注意，这一 'member' 谓词不同于 'instance' 与 'element' 谓词，后两者将事物与它们所属的 'Class' 或 'Set' 联系起来。与 'Class' 和 'Set' 不同，'Collection' 在时空中具有位置，且 'member' 可以被增删而不因此改变 'Collection' 的同一性。'Collection' 的一些例子包括工具箱、足球队和羊群。

回到本体的层次结构上方，我们回到 'Physical' 概念及其另一个子节点 'Process'。本文将不讨论 'Process' 所涵盖的任何概念。我们只指出，这一直是、并且将继续是 SUMO 中最具挑战性的部分之一。我们希望获得对各类过程的完整分类体系（taxonomy），但发现此处可资借鉴的资源极为有限。尽管我们已将 PSL（过程规约语言，Process Specification Language）的核心纳入 SUMO，这一形式理论并未试图对过程那令人惊叹的多样性加以细分。我们最终转向一部广受好评的著作，该书（除其它内容外）试图将 3000 多个英语动词划分为"语义上连贯的动词类别"（semantically coherent verb classes）[11]。该著作概述了 48 个主要动词类别。然而，并非所有这些类别都与开发过程分类体系的任务相关。一些动词类别与本体中的静态谓词相关而非与过程相关，而一些类别似乎是语法驱动的，例如带表语补语的动词类别。我们剔除了那些似乎并不指称真正过程的动词类别，对层次结构作了若干调整，并为剩余概念开发了形式公理。我们将在未来的论文中呈现这一过程子本体。

回到 SUMO 中最高的层次区分，即 'Physical' 与 'Abstract' 之间的区分，现在让我们考察 'Abstract'（抽象的）分支。'Abstract' 类涵盖四个不相交的概念：'Set'（集合）、'Proposition'（命题）、'Quantity'（量）与 'Attribute'（属性）。'Set' 是通常的集合论观念，它涵盖 'Class'（类），后者又涵盖 'Relation'（关系）。'Class' 被理解为一个带有属性或属性合取的 'Set'，这些属性构成了成员归属于该 'Class' 的条件；而 'Relation' 是有序元组（ordered tuple）的一个 'Class'。注意，'Relation' 直接被 'Class' 涵盖，而非被 'Set' 涵盖，因为我们把 'Relation' 限定为那些表达内涵（intensional）内容的有序元组。例如，SUMO 中的 'mother' 谓词并非仅仅指称所有其第一元素是母亲、第二元素是该母亲子嗣的有序对的集合。该谓词还表达了构成生物学母性这一观念的属性或属性合取。

'Proposition' 概念对应于语义或信息内容的观念。然而，SUMO 对这一内容不加规模限制。尽管某些 'Proposition' 由单一句子表达，另一些 'Proposition' 则由整本书乃至整座图书馆的藏书来表达。这是一个比许多本体中所使用的更宽泛的观念，但似乎无法在原则上有意义地区分由单一句子所表达的抽象内容与由更大话语单元所表达的抽象内容。'Proposition' 的一些例子是一部小说所传达的故事情节以及一份印刷乐谱所指称的音乐内容。

'Attribute' 类包括所有未作为 'Object' 具体化（reify）的性质、属性等。例如，我们不是将 'Objects' 之下的 'Animal' 类划分为"FemaleAnimal"与"MaleAnimal"，而是将 'Female' 与 'Male' 设为 'BiologicalAttribute'（'Attribute' 的一个子类）的实例。

最后，'Abstract' 之下的 'Quantity' 被划分为 'Number'（数）与 'PhysicalQuantity'（物理量）。前者被理解为独立于隐含或显式测量系统的一个计数，后者被理解为由一个 'Number' 与一个特定度量单位构成的一个复合体。因此，1 米与 39.37 英寸将是 SUMO 中两个不同的 'PhysicalQuantity' 实例，尽管可以通过本体中的两条转换公理证明二者等价。

===== [原文第 7 页] =====

**5. SUMO 面临的挑战**

我们在构建 SUMO 时遇到的主要问题是与工程相关的理论内容块之间存在不一致。这类冲突最清晰的例子，便是前文讨论过的关于 SUO 应采用 3D 取向还是 4D 取向的争论。那么问题在于，鉴于我们的目标是构建一个单一、一致且全面的本体，我们应如何处理此类情形。如果我们无法达成这一目标，那将是令人遗憾的，但也许它是无法达成的。如果它无法达成，那么或许我们所能做的最好便是澄清各种表示选择，将它们打包为一致且独立的包，并在可能之处陈述相应包之间的映射。Chris Menzel 提出了一个精妙的建议：从这些不同模块创建一个格（lattice）。该格的顶节点将是 SUMO，顶节点之下的每一层将代表可与 SUMO 联合使用的不一致的形式理论。因此，从顶节点到某一较低层节点的每一条穿过该格的路径，都将产生一个自洽的形式理论，但与本体的格所提供的各种其它表示选择不一致。

人们不可避免地会问，既然这样一个上层本体已经存在，我们为何还要从事构建上层本体的工作。位于奥斯汀的 Cycorp 公司已投入十五年时间创建一个在广泛应用中被使用的本体。Cyc 本体令人印象深刻，但其作为标准的使用存在一些问题。Cycorp 仅将其本体的一小部分公开发布，该公司对其本体的绝大部分保留专有权利 [10]，且该本体的内容未经过广泛的同行评审。除 Cyc 的这些局限之外，SUMO 还具有一些明显优势。首先，SUMO 是一项由 IEEE 赞助的开源标准化工作的工作论文。这意味着本体的使用者可以更有信心地认为该本体最终将被一大类使用者所采纳。其次，SUMO 是参照非常务实的原则构建的。任何严格来说仅具哲学意义的区分都已从该本体中移除。这造就了一个应比 Cyc 更易于使用的知识库（KB）。

**参考文献**

[1] Allen, J. (1984) "Towards a general theory of action and time," Artificial Intelligence , 23, 123-154. 
[2] Borgo, S., Guarino, N., and Masolo, C. (1997) "An Ontological Theory of Physical Objects," in L. Ironi (ed.), Proceedings of Eleventh International Workshop on Qualitative Reasoning (QR'97) , Cortona (Italia), 3-6 Giugno, 223-231. 
[3] Borgo, S., Guarino, N., and Masolo, C. (1996) "A Pointless Theory of Space Based on Strong Connection and Congruence," in L. C. Aiello and J. Doyle (eds.), Principles of Knowledge Representation and Reasoning (KR96) , Morgan Kaufmann. 
[4] Casati, R. and Varzi, A. (1995) Holes and Other Superficialities , MIT Press, Cambridge, MA. 
[5] Casati, R., Smith, B. and Varzi, A. (1998) "Ontological Tools for Geographic Representation", in N. Guarino (ed.), Formal Ontology in Information Systems , IOS Press (Frontiers in Artificial Intelligence and Applications), Washington DC, 77–85. http://wings.buffalo.edu/philosophy/faculty/smith/articles/fois(csv).html 
[6] DAML (2001). DARPA Agent Markup Language, http://wwww.daml.org/

===== [原文第 8 页] =====

[7] Farquhar, A., Fikes, R., and Rice, J. (1996) "The Ontolingua Server: a Tool for Collaborative Ontology Construction," Proceedings of the 10th Banff Knowledge Acquisition for Knowledge Based System Workshop (KAW95) , Banff, Canada, http://ontolingua.stanford.edu/ 
[8] Fuchs, E. and Schwitter, R. (1996) "Attempto Controlled English (ACE), " Proceedings of The First International Workshop On Controlled Language Applications , Katholieke Universiteit Leuven, Belgium, 124-136. 
[9] Genesereth, M. (1991). "Knowledge Interchange Format," Proceedings of the Second International Conference on the Principles of Knowledge Representation and Reasoning (KR-91) , J. Allen et al., (eds), Morgan Kaufman Publishers, 1991, 238-249. See also http://logic.stanford.edu/kif/kif.html. 
[10] Lenat, D. (1995) "Cyc: A Large-Scale Investment in Knowledge Infrastructure," Communications of the ACM , 38, no. 11 (November). 
[11] Levin, B. (1993) English Verb Classes and Alternations: A Preliminary Investigation , University of Chicago Press. 
[12] Niles, I and Pease, A. (2001) "Origins of the IEEE Standard Upper Ontology," Working Notes of the IJCAI-2001 Workshop on the IEEE Standard Upper Ontology , Seattle, 37-42. 
[13] Pease, A & Carrico, (1997), "JTF-ATD Core Plan Representation: A Progress Report," Proceedings of the AAAI-97 Spring Symposium on Ontological Engineering . 
[14] Peirce, C. S. (1932) Collected Papers of Charles Sanders Peirce , vol.2, C. Hartshorne, et al (eds.), Harvard University Press. 
[15] Russell, S. and Norvig, P. (1995) Artificial Intelligence: A Modern Approach . 
[16] Schlenoff, C., Gruninger M., Tissot, F., Valois, J., Lubell, J., and Lee, J. (2000) The Process Specification Language (PSL): Overview and Version 1.0 Specification , NISTIR 6459, National Institute of Standards and Technology, Gaithersburg, MD. 
[17] Simons, P. (1987) Parts: a Study in Ontology . Clarendon Press, Oxford. 
[18] Smith, B. (1994) "Fiat Objects," N. Guarino, L. Vieu and S. Pribbenow (eds.), Parts and Wholes: Conceptual Part-Whole Relations and Formal Mereology, 11th European Conference on Artificial Intelligence , Amsterdam, 8 August 1994, 15–23. 
[19] Smith, B. (1996) "Mereotopology: A Theory of Parts and Boundaries", Data and Knowledge Engineering , 20, 287–303. 
[20] Sowa, J. (2000) Knowledge Representation , Brooks/Cole, Pacific Grove, CA. 
[21] SUO, (2001), The IEEE Standard Upper Ontology web site, http://suo.ieee.org 
[22] Swartout, B., Patil, R., Knight, K. and Russ, T. (1996) "Ontosaurus: a tool for browsing and editing ontologies," Gaines, B.R. and Musen, M.A. (eds.), Proceedings of Tenth Knowledge Acquisition Workshop. (http://ksi.cpsc.ucalgary.ca/KAW/KAW96/swartout/ontosaurus_demo.html)
