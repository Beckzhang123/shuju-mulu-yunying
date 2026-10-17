# WordNet 到 SUMO 的映射（2003）

> 原文：WordNet 到 SUMO 的映射 (Niles-Pease 2003).pdf ｜ 来源：Teknowledge Corporation（2003） ｜ 原文页数：5 页
> （译注：原文为双栏排版，文本提取时两栏文字逐行交错；译文已按原文栏目顺序复原为单栏阅读顺序。文中 WordNet 数据库记录为原始数据行，保留原样不译。）

===== [原文第 1 页] =====

连接词典与本体：将 WordNet 映射到建议上层合并本体

Ian Niles and Adam Pease (presenter)
Teknowledge
1800 Embarcadero Rd
Palo Alto CA 94303
650 424 0500
650 493 2645
[iniles | apease]@teknowledge.com

**摘要**：本体（ontology）正成为复杂软件工程中极其有用的工具。参照一个共同本体来设计应用、数据库与知识库，意味着更短的开发周期、与其他软件及内容更容易、更快速的集成，以及更具可伸缩性的产品。

尽管本体是解决软件工程所面临的一些最紧迫问题的一个非常有前景的方案，它们也自身引发了一些议题与困难。例如，考虑下面这些问题：

- 对于缺乏逻辑与数学方面深入训练的使用者，如何才能有效地使用形式本体？
- 对于处理自由文本的应用（如信息检索与自然语言处理应用），如何才能自动地使用本体？
- 我们如何知道一个本体何时是完备的？

本文将首先描述上层本体 SUMO（建议上层合并本体，Suggested Upper Merged Ontology），它已被提议作为最终的标准上层本体（Standard Upper Ontology，SUO）的初始版本。随后我们将描述流行、免费且结构化的 WordNet 词汇数据库。在此初步讨论之后，我们将描述用于将 WordNet 与 SUMO 对齐的方法论。最后，我们讨论 WordNet 与 SUMO 的这一对齐将如何为上述问题提供答案。

关键词：自然语言、本体

**1. SUMO**

SUMO（建议上层合并本体）是在 Teknowledge 公司创建的一个本体，创建过程中广泛吸纳了 SUO 邮件列表的意见，并已被提议作为 IEEE 批准的 SUO 工作组的起始文档 [1]。SUMO 的构建方式是将公开可用的本体内容合并为一个单一、全面且内聚的结构 [2,3]。截至 2003 年 2 月，该本体包含 1000 个术语和 4000 条断言。该本体可在线浏览（http://ontology.teknowledge.com），且所有版本的本体源文件均可自由下载（http://ontology.teknowledge.com/cgi-bin/cvsweb.cgi/SUO/）。

**2. WordNet**

WordNet [4,5,6] 是一个规模极大且可免费获取的在线数据库。该数据库按词性划分为名词、动词、形容词与副词。名词被组织为一个节点层次结构，其中每个节点是一个词义，或按 WordNet 的术语称为一个同义词集（synset）。一个同义词集就是一组在至少一个语境中表达相同含义的英语单词。例如，{accession, addition} 是一个表达"向某物添加"这一含义的同义词集。在 WordNet 1.6 版中，共有 66,054 个名词同义词集、17,944 个形容词同义词集、3,604 个副词同义词集和 12,156 个动词同义词集。

作为 WordNet 数据库中记录的一个示例，考虑下面这条记录。

===== [原文第 2 页] =====

```
00047131 04 n 02 accession 0 addition 0 001 @ 09536731 n 0000 | something added to what you have already; "the librarian shelved the new accessions"; "he was a new addition to the staff"
```

记录的第一部分表明，编号 00047131 是名词同义词集 {accession, addition} 的唯一标识符。记录中位于"@"符号与"|"符号之间的部分表明，该同义词集被标识符为 09536731 的同义词集直接涵盖（subsume）。后一同义词集对应于"获得"（acquisition）这一含义。上面示例记录的最后一个元素（"|"符号之后的文本）由该同义词集的释义（gloss）与若干用法示例构成。

WordNet 之所以受到关注，不仅因为它是庞大的词汇数据宝库，还因为它被如此广泛地使用。它已被用于自动词义消歧、信息检索系统中的术语扩展，以及文档内容的结构化表示构建。事实上，WordNet 如此流行，以至于在自然语言处理（NLP）共同体中几乎被视为事实标准（de facto standard）。WordNet 的众多用途在一部近期的专著（Fellbaum, 1998）中有专门描述。

WordNet 在持续更新，目前有多个版本的数据库被用于信息检索与自然语言处理应用。撰写本文时的最新版本是 1.7。然而，我们决定在本文描述的映射项目中使用 WordNet 1.6 版，因为项目开始时 1.7 版尚未被移植到 Windows。这不应造成任何兼容性问题，因为从 WordNet 1.6 同义词集到 WordNet 1.7 同义词集的映射即将发布。

**3. 映射方法论**

映射项目中我们必须作出的第一个问题性决策，是确定用于将 WordNet 同义词集映射到 SUMO 概念的关系。有三种值得关注的关系：同义（synonymy）、上位（hypernymy）与实例化（instantiation）。一些示例应能说清这三种关系及其在将 SUMO 概念映射到 WordNet 同义词集时的用法。考虑 WordNet 名词数据库中的如下词条。

```
00008864 03 n 03 plant 0 flora 0 plant_life 0 027 @ . . . | a living organism lacking the power of locomotion
```

由于该同义词集与 SUMO 的 'Plant'（植物）概念同义，WordNet 词条增补如下：

```
00008864 03 n 03 plant 0 flora 0 plant_life 0 027 @ . . . | a living organism lacking the power of locomotion &%Plant=
```

"&%"前缀表明该术语取自 SUMO 本体，"="后缀表明映射关系是同义关系。

现在考虑这样一种情形：一个 WordNet 同义词集被映射到含义比该同义词集更宽泛的 SUMO 概念。例如，考虑 WordNet 名词文件中的如下词条。

```
04719796 09 n 01 Christian_Science 0 001 @ 04718274 n 0000 | religious system based on teachings of Mary Baker Eddy emphasizing spiritual healing
```

正如人们所料，SUMO 中没有在含义上等价于 'Christian_Science'（基督教科学派）的术语。然而，该本体确实包含更一般的概念 'Religious Organization'（宗教组织）。因此，我们在 'Christian_Science' 的 WordNet 词条末尾添加注记 '&%ReligiousOrganization+'。注意，后缀"+"表明该概念是相应同义词集的上位词（hypernym）。

本项目使用的最后一类映射关系是实例化。这一关系表明 WordNet 同义词集所指称的事物是 SUMO 概念所指称的类的成员。例如，考虑 WordNet 名词数据库中的如下词条。

```
00034393 04 n 02 Underground_Railroad 0 Underground_Railway 0 001 @ 00032687 n 0000 | abolitionists secret aid to escaping slaves; pre-Civil War in US
```

在此情形下，关系最密切的 SUMO 概念是 'Organization'（组织）。然而，这一关系既非含义上的等价，也非含义上的涵盖。"地下铁路"（Underground Railway）是一个特定的组织。我们通过在 'Underground_Railway' 词条的末尾添加注记 "&%Organization@" 来表明这一事实。

经 SUMO 映射增补的 WordNet 数据库可以多种方式加以利用。例如，已经使用 WordNet 的应用可以重新配置以利用新的 SUMO 映射字段。如果由于某种原因不希望使用全部增补文件，编写一个脚本从增补文件中提取同义词集/SUMO 概念关联并写入一个新的专用文件也是轻而易举的事。最后，如果希望在基于知识的系统中使用这些映射，只需编写一个脚本，利用映射为知识库填充指向 WordNet 的反向指针。

===== [原文第 3 页] =====

在 SUMO 中，这些反向指针将是如下形式的公式：

```
(subsumingExternalConcept <SUMO concept> <WordNet synset ID> WordNet1.6)
(synonymousExternalConcept <SUMO concept> <WordNet synset ID> WordNet1.6)
(instance <WordNet synset ID> <SUMO concept>)
```

**4. 映射示例**

在许多情况下，从 WordNet 到 SUMO 的映射没有带来任何实践或理论问题。事实上，WordNet 数据库中的大多数高层观念都在 SUMO 中找到了现成的对应概念。例如，考虑以下增补后的名词词条：

```
00008019 03 n 06 animal 0 animate_being 0 beast 0 brute 0 creature 0 fauna 0 . . . | a living organism characterized by voluntary movement &%Animal=
00008864 03 n 03 plant 0 flora 0 plant_life 0 . . . | a living organism lacking the power of locomotion &%Plant=
00009457 03 n 02 object 0 physical_object 0 . . . | a physical (tangible and visible) entity; "it was full of rackets, balls and other objects" &%Object=
```

所有这些情形都不成问题，与它们类似的众多其它情形在映射项目的早期阶段给了我们很大鼓励。

尽管如此，也存在着一些值得仔细考察的挑战性情形。例如，考虑 'Space'（空间）的一个 WordNet 同义词集。

```
00015975 03 n 01 space 0 003 @ 00013018 n 0000 %p 00014887 n 0000 %p 06271859 n 0000 | the unlimited 3-dimensional expanse in which everything is located; "they tested his ability to locate objects in space"
```

将这一观念与 SUMO 关联起来是有困难的，因为 SUMO 没有"Space"概念，而且这样一个概念是否以及如何对知识工程与数据建模任务有用，也并非一目了然。当我们考虑与之平行的"Time"（时间）观念——它在 SUMO 中用 'TimeMeasure'（时间度量）概念（及其被涵盖的类）表示——之后，这一问题变得容易处理得多。这一事实促使我们猜想，或许存在某个度量概念可以类似地用来表示"Space"。最终，我们认为 SUMO 的 'LengthMeasure'（长度度量）概念以与 'TimeMeasure' 体现"Time"的数量方面相同的方式，把握了"Space"这一常识观念的数量方面。据此，我们在上面的同义词集词条中添加了注记 "&%LengthMeasure"。

另一类有趣的映射情形涉及具有不可消除的主观成分的 WordNet 同义词集。例如，考虑以下同义词集：

```
00082055 04 n 01 best 0 002 @ 00503611 n 0000 ! 00082178 n 0101 | the supreme effort one can make: "they did their best"
00125560 04 n 01 stunt 0 002 @ 00021392 n 0000 ~ 00277241 n 0000 | a difficult or unusual feat; usually done to gain attention
00025630 04 n 02 going 0 sledding 1 001 @ 00020977 n 0000 | advancing toward a goal; "persuading him was easy going" or "the proposal faces tough sledding"
```

这些术语的归属涉及一个因主体而异、甚至随同一主体在不同时间而变化的标准，因为我们所有人在不同时期对于什么是"最好"、"困难"等都有不同的想法。由于 SUMO 应当是一个精确定义概念的宝库，这些概念必须是客观的。尽管如此，我们认为为上述这类众多的 WordNet 同义词集设置一个一般的 SUMO 概念可能是有用的。因此，我们定义了 'SubjectiveAssessmentAttribute'（主观评估属性）概念，并使之成为 SUMO 中 'NormativeAttribute' 的直接子类。

另一类有趣的情形是 SUMO 中的单个概念映射到 WordNet 中的多个同义词集，或者相反。在某些情况下，WordNet 立足于一种并不对应于逻辑差异的语言学区分。例如，考虑下面两个同义词集：

```
00002086 03 n 04 life_form 0 organism 0 being 0 living_thing . . . | any living entity
00002880 03 n 01 life 0 002 @ 00002086 n 0000 ~ 05988126 n 0000 | living things collectively; "the oceans are teeming with life"
```

这两个同义词集的含义本质上相同，但第一个强调作为生物这一一般类的实例，而第二个直接指称这个类本身。尽管这一区分可能具有语言学上的重要性，它与知识工程的需求并无关联。因此，这两个同义词集都被赋予注记 "&%Organism="。关于一个同义词集映射到多个 SUMO 概念的例子，考虑 WordNet 中的如下词条：

===== [原文第 4 页] =====

```
00128951 04 n 02 substitution 0 exchange 1 004 @ 00125689 n 0000 ~ 00129213 n 0000 ~ 00129804 n 0000 ~ 00129915 n 0000 | the act of putting one thing or person in the place of another: "he sent Smith in for Jones but the substitution came too late to help"
```

显然，这一"替换"观念涉及从某个特定位置移除某物，然后将另一物放入同一位置。然而，为这种替换表述精确的时间与空间约束是非常困难的。因此，我们只是为上面的词条添加了注记 "&%Removing+ &%Putting+"。

**5. 映射的动机**

在本文的引言部分曾指出，与本体相关的有三个重要议题：

- 对于缺乏逻辑与数学方面深入训练的使用者，如何才能有效地使用形式本体？
- 对于处理自由文本的应用（如信息检索与自然语言处理应用），如何才能自动地使用本体？
- 我们如何知道一个本体何时是完备的？

WordNet/SUMO 映射将有助于解决上述每一个议题。具体而言，这些映射可以充当本体中概念的自然语言索引，充当这些结构化概念与越来越多应用所处理的自由文本之间的桥梁，并充当对本体内容的"完备性检查"（completeness check）。

让我们依次讨论这三个议题。首先，WordNet 与 SUMO 之间的映射可被视为 SUMO 的自然语言索引。为此，我们开发了一个工具，允许用户输入英语术语，并返回经由 WordNet 同义词集与输入术语相关联的 SUMO 概念。通过与该工具交互，用户能够看到与感兴趣的自然语言术语相关的所有 SUMO 概念，这使他/她用该本体进行知识工程与数据建模任务变得容易得多。该工具已与 SUMO 浏览器集成，可在线使用：http://ontology.teknowledge.com/。

除便于创建符合 SUMO 的知识与数据元素之外，SUMO 映射本身对自然语言处理应用也可能是一个重要的知识来源。这些应用可以利用映射将 SUMO 的结构化含义赋予自由文本。最简单的做法是直接把每个 SUMO 概念赋予每个经由 WordNet 同义词集与之相关的单词。更复杂的做法可以使用某种词义消歧算法来锁定给定语境中所意指的精确 SUMO 概念。无论哪种方式，由 SUMO 概念构成的文档表示随后都可用于自动生成摘要，或用于辅助语义检索。

除了形成一个应当对自然语言处理应用与本体的人类用户都极为有用的知识来源之外，映射过程还充当了对 SUMO 的完备性检查。在将 SUMO 概念赋予 WordNet 同义词集的过程中，我们遇到一些情形，其中 SUMO 中针对某个同义词集的最具体涵盖者含义过于宽泛。换言之，我们不时在 WordNet 中发现不属于 SUMO、但我们判断应当成为一个上层本体组成部分的内容。例如，考虑 WordNet 数据库中的如下词条。

```
00038917 04 n 01 failing 0 002 @ 00038702 n 0000 ! 00037826 n 0101 | failure to reach a minimum required performance; "his failing the course led to his disqualification"
```

这条词条以及 WordNet 中与竞争情境下的表现水平相关的众多其它词条，使我们确信需要一个 'Attributes' 的子类，用于与竞争相关的性质，例如及格、不及格、获胜、落败等。注意，这个类不是上一节讨论的 'SubjectiveAssessmentAttribute' 概念的子类，因为在某些情况下，关于参与者在特定竞赛中的名次存在客观事实，例如国际象棋中一方将死另一方之时。其它由 WordNet 推动而对 SUMO 进行的增补包括 'EmotionalState' 概念、SUMO 'Process' 分支中的许多概念，以及 'SoundAttribute'（'Attribute' 的一个子类）。在 WordNet 同义词集提示出适合上层本体的概念的范围内，与这些同义词集相应的定义与公理已被精心构造并加入 SUMO。通过这种方式，我们相信已将 SUMO 提炼为一个可用于表达任何人在形式语境中所欲表达的任何事情的本体。

SUMO/WordNet 映射项目已于 2002 年 12 月完成。WordNet 1.6 中的全部同义词集都已被映射到至少一个 SUMO 概念。包含所有 SUMO/WordNet 映射的文件可从 SUMO 本体网页自由下载：http://ontology.teknowledge.com/。

===== [原文第 5 页] =====

**6. 参考文献**

[1] SUO, (2003), The IEEE Standard Upper Ontology web site, http://suo.ieee.org
[2] Niles, I & Pease A. (2001) "Towards A Standard Upper Ontology." In Proceedings of FOIS 2001, October 17-19, Ogunquit, Maine, USA.
[3] Niles, I & Pease A. (2001) "Origins of the IEEE Standard Upper Ontology." In Working Notes of the IJCAI-2001 Workshop on the IEEE Standard Upper Ontology, August 4-10, Seattle, Washington, USA.
[4] Fellbaum, Christiane. (1998) "WordNet: An Electronic Lexical Database." MIT Press.
[5] Miller, G. A. (1993) "Nouns in WordNet: A Lexical Inheritance System."
[6] Miller, G. A., Beckwith, R., Fellbaum, Christiane, Gross, Derek, and Miller, K. (1993) "Introduction to WordNet: An On-line Lexical Database."
