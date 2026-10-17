# OMG 本体定义元模型规范（ODM）——chunk-05

> 原文：OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf ｜ 来源：对象管理组（OMG），www.omg.org ｜ 原文页数：362 页 ｜ 本卷：chunk-05（原文第 287–362 页，附录 B–G）

===== [原文第 287 页] =====

附录 B

概念级实体关系建模

B.1 概述

从 ODM 的视角看，UML 被视为一种基本的概念建模语言。它经常被用于这一目的，而且对于把既有制品当作本体建模的基础加以利用也至关重要——要么迁移到 ODM 所表示的某种本体专用语言，要么与以这些语言表示的其他组件集成。许多可为本体开发所利用的资源并不是用 UML 建模的，而是用实体-关系（Entity-Relationship）体系的某种方言建模的。ODM 团队曾考虑纳入一个 ER 元模型，但最终出于以下几个原因没有这样做：(1) ER 没有现成的 ISO 或其他标准参照（而本书收录的其余每种概念建模语言都有），(2) 各类工具实现的实体关系建模"方言"众多，却没有哪些判别性特征值得在 ODM 概念 ER 元模型中实现，(3) 我们认为，开发这种元模型的合适场合是即将开展的信息建模工作，该工作最终将取代当前的公共仓库元模型（Common Warehouse Metamodel，CWM）。

即便如此，团队也认为：

- 相当大比例的概念建模是在 ER 框架内完成的。
- 这种情况将无限期地持续下去。
- ER 风格的建模与 UML 中的逻辑建模足够相似，因此提供一个描述从 ER 到 UML 和 ODM 的一般映射策略的附录会很有用。

本说明性附录展示了常见 ER 构造与可比 UML 构造之间的关系。ER 建模中唯一与 UML 没有紧密对应的方面是标识符（identifier）的概念。这里，我们描述一个足以表示 ER 标识符的可选包。

B.2 基本构造：实体、属性、联系

ER 的基本构造直接对应于 UML 构造：

- 实体（entity）或实体类型对应于类。
- 属性（attribute）对应于属性（Attribute，即作为类的 ownedAttribute 的一个 Property）。
- 属性的值集或域对应于该 Property 的类型。
- 复合属性拥有一个域，该域对应于一个自身拥有属性的类型（在 UML 中）。
- 联系（relationship）或联系类型对应于关联（association）。
- 联系中的角色对应于某个 memberEnd 处的属性（Property）。
- 可以拥有属性、或自身参与其他联系的联系，对应于关联类（association class）。

B.3 基数约束

ER 中的许多构造对应于 UML 的多重性约束。

本体定义元模型（ODM），v1.1　273

===== [原文第 288 页] =====

- 多值属性对应于最大多重性大于 1 的属性。
- 可为空的属性对应于最小多重性为 0 的属性。
- 实体扮演某一角色时的全参与（total participation），对应于相应属性上大于 0 的最小多重性。
- 实体扮演某一角色时的部分参与（partial participation），对应于相应属性上最小多重性为 0。
- 基数比为"一"时，对应于相应属性上最大多重性为 1。
- 基数比为"多"时，对应于相应属性上最大多重性为 '*'。
- 基数约束的 min-max 记法与 UML 的多重性记法大致对应，略有差异。在 ER 中，这些约束指的是扮演该角色的实体实例中能够出现在联系集里的实例数目。在 UML 中，多重性指的是该属性类型的类的实例中，能够与其它成员端实例的某个固定集合相关联的实例数目。因此对于二元联系，min-max 基数对应于对面属性的多重性。对于度大于 2 的联系，ER 的 min-max 基数约束与 UML 多重性之间没有简单的对应关系。

B.4 泛化

增强型 ER（EER）体系拥有泛化/特化机制，与 UML 中的相应机制对应。特化的不相交性与完备性约束分别对应于 UML PowerTypes 包中 GeneralizationSet 的 isDisjoint 与 isCovering 属性。

B.5 标识

ER 建模中为 UML 所缺失的一个主要特性是标识（identity）的概念。MOF 有一个基元标识构造，即 Identities 包中 Property 的 isID 属性，但 UML 完全不支持标识。

ER 中以若干方式支持标识：

- 实体实例可以由一个属性（键，key）标识，或由一组属性的复合（复合键，compound key）标识。
- 实体实例可以由与其有联系的另一实体的键来标识。例如，在一种不允许联系拥有属性的 ER 方言中，"学生因选修某课程而获得一个成绩"这一事实可以这样建模：把选课视为一个实体，由它所关联的学生实体与课程实体的键共同标识。
- 在弱实体（weak entity）这一特殊情形中，实体实例由局部属性（部分键，partial key）与它通过标识性联系所关联的另一（标识者或属主）实体的键复合标识。

ER 的标识特性可以由下面这个可纳入 UML 的 MOF 包来支持。Class 与 Property 均来自 UML2 的 Classes 图，而 NamedElement 来自 UML2 Kernel 包的 Namespaces 图。

274　本体定义元模型（ODM），v1.1

===== [原文第 289 页] =====

[图：标识符（键）图，图见原文档]

图 B.1 - 标识符（键）图

B.5.1 标识符（Identifier）

描述

把一个类与构成该类（可能为复合的）键的一个或多个属性连接起来。Identifier 的实例由属性 identifiedClass 连同来自 NamedElement 的 name 共同标识。如果与某个 Class 实例相关联的 Identifier 实例只有一个，则 name 可以缺省。

属性

- 无附加属性。

关联

- identifiedClass [1]：被标识的类。
- identifyingProperty [1..n]：构成该标识符的一个或多个属性的集合。

约束

若 Identifier 的 identifiedClass 拥有多于一个标识符，则 Identifier 必须有名称。

```
context Identifier inv:
(self.identifiedClass.identifier->sizeOf()>1)implies (self.name->
exists(n : string | (self.identifiedClass.identifier.name->
forAll(m: string | m = n implies
(self = self.identifiedClass.identifier))
)
)
)
```

该类的所有标识属性必须与被标识的类或其某个超类相关联，要么作为所属属性，要么作为某个关联另一 memberEnd 处属性的类型。

本体定义元模型（ODM），v1.1　275

===== [原文第 290 页] =====

```
context Identifier inv:
(self.identifyingProperty-> forAll(p:Property |
(self.identifiedClass.ownedAttribute->(exists (pp:Property | pp= p)) or
(self.allparents().ownedAttribute->exists(pp:Property | pp= p)) or
(self.identifiedClass.oclIsKindOf(p.opposite.type))
))
```

B.6 标识档案

UML 的一个可选包若没有某种绘制方法，就不会很有用。获得记法的最容易的途径是定义一个档案。

若把 Class 与 Identifier 固定下来，我们就得到一个 Property 的集合。因此，把 Identifier 档案化为元类 Property 的扩展是有意义的，如图 B.2 所示。

[图：标识档案，图见原文档]

图 B.2 - 标识档案

标记值

- alt : string —— 当给定类存在多于一个标识符时，备选标识符实例的名称。

B.7 示例

我们在图 B.3 中给出一个使用标识符的示例，采用图 B.2 规定的记法。该应用记录类似奥运会这样的体育竞赛的成绩。

Team 与 Event 由单个属性标识：Team 用 country，Event 用 eID。

Competitor 拥有单个复合标识符，即属性 cName 与属性 team。该标识符带有标记 'a' 作为 alt。

CompetesIn 没有标识符。其实例由 OID 标识，这对 UML 类来说是惯例。不过，它也可以由属性 competitor 与 event 的复合来标识。

CompetesIn 的子类 MedalAwarded 确实拥有一个标识符，即属性 medal 与其超类 CompetesIn 的属性 event。该标识符带有标记 'b' 作为 alt。

Competitor 的子类 MedalWinner 有一个附加标识符，带有标记 'c' 作为 alt。除了从其超类 Competitor 继承的标识符之外，MedalWinner 的实例还由属性 wins 标识。因此，奖牌获得者由 MedalAwarded 的标识符标识，即 medal 与 event。

严格说来，MedalAwarded 的标识符并不需要 alt 标记 'b'，因为该类只有一个标识符。使用该标记是为了提高可读性。

276　本体定义元模型（ODM），v1.1

===== [原文第 291 页] =====

[图：标识符用法示例，图见原文档]

图 B.3 - 标识符用法示例

本体定义元模型（ODM），v1.1　277

===== [原文第 292 页] =====

278　本体定义元模型（ODM），v1.1

===== [原文第 293 页] =====

附录 C

描述逻辑元模型

C.1 引言

本附录通过详细阐述一个示例性的描述逻辑元模型来介绍描述逻辑（Description Logics，DL）。

描述逻辑（DL）元模型定义了一种基本的、最小约束的 DL。在使用中，DL 通常出现在知识表示系统的知识库中，如图 C.1 所示。

[图：知识表示系统，图见原文档]

图 C.1 - 知识表示系统

DL 知识库传统上分为三个主要部分：

1. 术语或模式，即应用领域的词汇表，称为"TBox"。
2. 断言，即用该词汇表表达的具名个体，称为"ABox"。
3. 描述语言，定义用于构建表达式的词项与运算符。

注意，TBox 与 ABox 元素在应用领域中代表两个不同的元层级。

本体定义元模型（ODM），v1.1　279

===== [原文第 294 页] =====

C.2 容器

该 DL 元模型的基本包含性构造如图 C.2 所示，通过 TBox 与 ABox 元素提供，它们直接对应于描述逻辑中的 TBox 与 ABox 概念。

[图：基本包含性构造，图见原文档]

图 C.2 - 基本包含性构造

C.2.1 TBox

描述

一个 TBox 包含 DL 模型的全部术语。TBox 可以包含 Term 以及 Term 的任何子类。注意，这包括了 Instance，以便支持把预定义的、明确划定的实例作为 ABox 中的"特殊词项"。OWL Thing 就是一个例子。

关联

- Containment.content[0..n]: Term —— 该 TBox 所包含的术语。
- instances[0..n]: ABox —— 使用本 TBox 中的词项与实例的那个 TBox。
- terminology[1]: TBox —— 包含本 TBox（或 ABox）所用术语的 TBox。

C.2.2 ABox

描述

一个 ABox 包含 DL 模型的全部实例。ABox 扩展 TBox，并将其内容限制为只能是 Instance 的子类。

关联

- Containment.content[0..n]: Instance —— 该 ABox 所包含的实例，重定义了来自 TBox 的包含关系。

280　本体定义元模型（ODM），v1.1
===== [原文第 295 页] =====

语义

ABox 中的所有实例都恰好使用来自某一个 TBox 的术语来表达。

C.3 概念与角色

C.3.1 元素（Element）

描述

Element 是 DL 中所有原子组成部分的抽象基类，如图 C.3 所示。它定义了唯一标识的概念，使得可以用该标识符来引用元素。

[图：元素模型，图见原文档]

图 C.3 - 元素模型

属性

- UniqueIdentifier: String —— 唯一地标识一个 Element，且所有元素都由单个值标识。也就是说，若两个 Element 的 UniqueIdentifier 不同，则这两个 Element 不同。注意这与 URI 不同。UniqueIdentifier 是必需的。

C.3.2 概念（Concept）

描述

概念是一个实例集合，这些实例被定义为具有某些共同之处。

本体定义元模型（ODM），v1.1　281

===== [原文第 296 页] =====

概念是 Element 的特化。

相近术语

类（Class）、实体（Entity）、主题（Topic）、类型（Type）

关联

- isA.member: Individual[0..n] —— 构成该概念外延的个体集合。

C.3.3 实例（Instance）

描述

Instance 为所有 ABox 构造提供抽象基类。Instance 是 Term 的特化。

相近术语

对象（Object）、实例化（Instantiation）

C.3.4 角色（Role）

描述

角色是二元组——具体地说是（subject, object）——的集合，这些二元组断言主语的角色由宾语满足。角色是 Element 的特化。

相近术语

关联（Association）、属性（Attribute）、属性（Property）、槽（Slot）

关联

- isA.member: Assertion[0..n] —— 构成该概念外延的断言集合。

C.3.5 个体（Individual）

描述

个体是概念的一个实例。个体是 Instance 的特化。

相近术语

对象（Object）

关联

- isA.type: Concept[1..n] —— 以该个体为成员的诸概念集合。

282　本体定义元模型（ODM），v1.1

===== [原文第 297 页] =====

C.3.6 断言（Assertion）

描述

断言是作为角色实例的具体二元组。断言是 Instance 的特化。

相近术语

链接（Link）、陈述（Statement）、事实（Fact）

关联

- subject.subject: Instance[1] —— 作为该断言主语的 Instance。
- object.object: Instance[1] —— 作为该断言宾语的 Instance。
- sA.type: Concept[1..n] —— 以该断言为成员的 Role 集合。
- predicate: Instance[1] —— 对该断言所实例化的角色的派生引用。（图中未显示。）

C.4 数据类型

C.4.1 数据类型（Datatype）

描述

数据类型是概念的特化。数据类型是这样一种概念：其成员除其取值外没有别的标识，也就是说，数据类型的成员是字面量，如图 C.4 所示。数据类型可以表示基元类型，例如 integer、string 或 boolean；也可以表示用户定义类型，例如 time-interval 或 length-in-meters。

[图：DataType 模型，图见原文档]

图 C.4 - DataType 模型

关联

- isA.member: Literal[0..n] —— 作为该数据类型成员的字面量集合。

本体定义元模型（ODM），v1.1　283

===== [原文第 298 页] =====

C.4.2 字面量（Literal）

描述

字面量是数据类型实例的规格。从 Element 继承而来的 UniqueIdentifier，对一个字面量而言，由该字面量的值本身唯一定义。

属性

- value: Any —— 该字面量的依赖于实现与数据类型的值。

关联

- type: Datatype[0..n] —— 该字面量作为其成员的数据类型集合（可能为空）。

约束

把 Concept.type 的范围限制为一组数据类型。

语义

Element.UniqueIdentifier 与 Literal.value 之间有函数关系。

Literal.value 与 Element.UniqueIdentifier 之间有函数关系。

C.5 集合

C.5.1 集合（Collection）

描述

集合（Collection）是概念的特化。集合允许把实例聚为一组，并作为单个整体来引用。Collection 的类图如图 C.5 所示。

284　本体定义元模型（ODM），v1.1

===== [原文第 299 页] =====

集合在概念上是一个"袋"（bag），即无序且允许成员重复。

[图：集合模型，图见原文档]

图 C.5 - 集合模型

相近术语

容器（Container）；以及序列（Sequence）、列表（List）、袋（Bag）、集（Set）等具体类型。

关联

- isA.member: Extent[0..n] —— 特定种类集合的实例集合。

C.5.2 列表（List）

描述

列表是集合（Collection）的特化。列表要求集合中的成员实例按用户定义的方式排序。

语义

对列表的所有成员 a_i、a_j，存在比较函数 C()，使得当 i < j 时 C(a_i) < C(a_j)。

C.5.3 集（Set）

描述

集是集合（Collection）的特化。集要求集合中的成员实例是唯一的。

语义

对列表的所有成员 a_i、a_j，存在恒等函数 I()，使得当且仅当 i = j 时 I(a_i) = I(a_j)。

本体定义元模型（ODM），v1.1　285

===== [原文第 300 页] =====

C.5.4 外延（Extent）

描述

外延是 Instance 的特化。外延是某种特定类型集合的全部实例的集合，例如所有字母顺序列表（Alphabetical-List）的集合。

关联

- containment.contains: Instance[0..n] —— 处于该集合实例之中的那些实例。
- isA.type: Collection —— 以该外延为成员的诸集合集合。

C.6 表达式与构造子

表达式提供了为 TBox 元素构建类定义与蕴涵的机制。它们为更具表达力的约束与规则语言提供了挂钩。

许多常见的表达式构造子如图 C.6 所示，作为 Constructor 的特化提供。

[图：Constructor 的特化，图见原文档]

图 C.6 - Constructor 的特化

286　本体定义元模型（ODM），v1.1

===== [原文第 301 页] =====

C.6.1 词项（Term）

描述

词项是用于构建表达式的组成成分。它们是大多数 DL 类的抽象根类，仅排除 ABox、TBox 与构造子。

相近术语

词（Word）、组成成分（Component）

属性

- Identifier: String [0..1] —— 该词项的可选标识符。

C.6.2 表达式（Expression）

描述

表达式是 DL 知识库描述语言（图 C.1 所示）的表示。表达式是 Term 的扩展，同时又由 Term 经构造子构建而成。这样就可以创建任意复杂的表达式。

相近术语

陈述（Statement）、公式（Formula）

关联

- term_1: Term[1] —— 该构造子所需的词项。
- term_2: Term[0..1] —— 该构造子的可选词项。
- constructor: Constructor[1] —— 施加于这些词项的单目或双目运算符。

C.6.3 构造子（Constructor）

描述

构造子是用于构建表达式的运算符。构造子可以是单目的（monadic）或双目的（dyadic）。

注意，各个具体的构造子特化可能具有此处未详述的附加语义与限制。

相近术语

运算符（Operator）

语义

- 单目构造子有 term_2.multiplicity = 0
- 双目构造子有 term_2.multiplicity = 1

本体定义元模型（ODM），v1.1　287

===== [原文第 302 页] =====

C.6.4 交（Intersection）

描述

交构造子是一个双目构造子。其结果是同时属于左词项与右词项成员的实例集合。

C.6.5 否定（Negation）

描述

否定构造子是一个单目构造子。其结果是包含所有不属于右词项的实例的集合。

C.6.6 并（Union）

描述

并构造子是一个双目构造子。其结果是包含属于左词项或右词项任一成员的实例的集合。

C.6.7 量词（Quantifier）

描述

量词是构造子的特化。它是单目构造子。量词是这样一种运算符：通过在逻辑公式中指明数量来绑定角色断言的数目。

C.6.8 全称（ForAll）

描述

ForAll 是 Quantifier 的特化。ForAll 规定 term_1 的所有成员对指定角色都必须具有绑定值。

C.6.9 存在（Existential）

描述

Existential 是 Quantifier 的特化。Existential 规定 term_1 的至少一个成员对指定角色具有绑定值。

C.6.10 数量限制（NumberRestriction）

描述

NumberRestriction 是 Quantifier 的特化。NumberRestriction 规定指定数目的成员对指定角色具有值，类似于基数或多重性。

NumberRestriction 的进一步特化可以包括上界、下界与精确数目的规格。

288　本体定义元模型（ODM），v1.1
===== [原文第 303 页] =====

C.6.11 定义（Definition）

描述

Definition 是 Constructor 的特化。它是双目的。Definition 在公理中用于把左词项定义为恰好等于右词项。

C.6.12 蕴涵（Implication）

描述

Implication 是 Constructor 的特化。它是双目的。Implication 是 term_1 与 term_2 之间的逻辑关系，断言若 term_1 为真则 term_2 为真。

C.6.13 包含（Inclusion）

描述

Inclusion 是 Constructor 的特化。它是双目的。Inclusion 是 term_1 与 term_2 之间的关系，断言第一个词项的所有成员也是第二个词项的成员。Inclusion 类似于子类型，因为子类型的所有成员都包含在超类型之中。

C.7 示例

下面两个示例（图 C.7 与图 C.8）展示了把简单陈述表示为 DL 元模型的实例模型。

本体定义元模型（ODM），v1.1　289

===== [原文第 304 页] =====

C.7.1 示例一

[图：示例一（PersonalCar 是一辆为人所拥有的 Car），图见原文档]

图 C.7 - 示例一

290　本体定义元模型（ODM），v1.1

===== [原文第 305 页] =====

C.7.2 示例二

[图：示例二（Carl 拥有一辆红色小汽车和另一辆蓝色小汽车；其中 owns 更接近关联，color 更接近属性），图见原文档]

图 C.8 - 示例二

本体定义元模型（ODM），v1.1　291

===== [原文第 306 页] =====

C.8 总览图

图 C.9 给出 DL 元模型完整类层次结构及关键关联的概览。

[图：完整 DL 元模型，图见原文档]

图 C.9 - 完整 DL 元模型

292　本体定义元模型（ODM），v1.1

===== [原文第 307 页] =====

附录 D

UML 到 OWL 的映射

D.1 引言

本附录提供 UML 与被确立为本体表示语言的 OWL 之间的说明性比较。它将 OWL Full 的特性（如《OWL Web 本体语言概览》[OWL OV] 所概述）与 UML 2.0 [UML2] 的特性进行比较。它首先考察两者共有的特性（尽管有时表示方式不同），然后评述在其中一方普遍存在而另一方没有的特性。本概览很少试图把 OWL Lite 或 OWL DL 的特性与 OWL Full 的特性区分开来。本概览还忽略头部、注释与版本管理等次要特性。对于共有特性，文中给出了从以 UML 表达的模型到 OWL 表达式的翻译草案。在若干情形下，把 UML 构造翻译为 OWL 构造存在多种备选方式。本附录在每种情形下都选择了一种特定方式，但该翻译并非规范性的。在具体应用中，其他选择可能更为可取。

本附录还包括从 UML 到 OWL 与从 OWL 到 UML 的说明性形式映射，两者均以 QVT [MOF QVT] 表达。

UML 模型定义在由 OMG 标准化的一个更大型元建模框架之内。该框架为 UML 定义了一系列元层级：

- M3 是 MOF，即用来规定建模系统的通用建模语言。
- M2 是特定建模系统的模型。UML 元模型是一个 M2 构造，因为它规定于 M3 层的 MOF 之中。
- M1 是以特定建模系统表示的特定应用的模型。某订单录入系统的 UML 类图模型是一个 M1 构造，以 UML 类图的 M2 元模型来表达。
- M0 是特定应用的实例总体（population）。某订单录入系统在特定时刻的实例总体是一个 M0 构造。

本体定义元模型（ODM），v1.1　293

===== [原文第 308 页] =====

D.2 共有特性（或多或少）

D.2.1 UML 内核

[图：UML 类图的关键方面，图见原文档]

图 D.1 - UML 类图的关键方面

M2 模型定义与 OWL 大不相同。我们需要理解 UML 中 M1/M0 模型与 OWL 中等价模型之间的关系，因此需要理解 M1 模型如何表示于所示的 M2 结构之中。首先，由图 D.1 可得几点观察。

- UML 模型实例的内容大多在 M1 规格之中。M0 模型可以是满足该 M1 模型规格的任何东西。
- Association 与 Class 之间没有直接联系。该联系由 Property 居间促成。
- Property 是一种有类型的结构特征（图中未显示）。M1 模型由结构特征构建。
- Class 与 Association 都是类型。
- 类可以拥有刻画该类实例的属性。
- 属性可以由类拥有，也可以不由类拥有。属性可以可导航，也可以不可导航。关联端是属性。

若用这一结构（图 D.2）来表示一个简单的 M1 模型，会有所帮助。

[图：简单 M1 模型，图见原文档]

图 D.2 - 简单 M1 模型

294　本体定义元模型（ODM），v1.1

===== [原文第 309 页] =====

各属性及其类型列于表 D.1。

表 D.1 - 简单模型中的属性与类型

| **属性** | **类型** |
|---|---|
| code | CourseIdentifier |
| description | string |
| NumEnrolled | integer |
| ID | StudentIdentifier |
| name | string |

这些类是：Course、Student。

类由所属属性的集合表示。

表 D.2 - 简单模型中的类与所属属性

| **类** | **ownedAttribute 属性** |
|---|---|
| Course | code、description、NumEnrolled |
| Student | ID、name |

关联是：enrolled。

该关联可以按多种不同方式建模，取决于类如何实现。若类按表 D.2 实现，一种方式是把它作为两个类所属属性的不相交并。

表 D.3 - 简单模型中关联的实现

| **关联** | **实现** |
|---|---|
| enrolled | code、description、NumEnrolled、ID、name |

但实现类的方式并不止这一种。若已知属性 code 标识 Course 的实例、属性 ID 标识 Student 的实例，则 enrolled 的一种备选实现如下所示：

表 D.4 - 简单模型中关联的备选实现

| **关联** | **实现** |
|---|---|
| enrolled | code、ID |

在这种情形下，属性 code 与 ID 的类型将分别是 Course 与 Student。

本体定义元模型（ODM），v1.1　295

===== [原文第 310 页] =====

D.2.2 类与属性——基础

OWL 与 UML 都以类为基础。OWL 中的类是零个或多个实例的集合。UML 中的类是更一般的构造，但其用途之一是充当实例的集合。在特定时刻与类相关联的实例集合称为该类的外延（extent）。表示集合的 OWL 类与 UML 类之间存在细微差异。

在 UML 中，类的外延是零个或多个 M0 对象实例的集合。（实例可以在 M1 层的模型库中规定，但它们规定的是可能为多个的 M0 对象。）一个实例由一组槽（slot）组成，每个槽包含一个取自该槽属性类型的值。该实例与一个或多个分类器相关联。

Course 类的一个实例可能如表 D.5 所示。

表 D.5 - Course 实例示例

| **分类器** | **code** | **description** | **NumEnrolled** |
|---|---|---|---|
| Course | INFS3101 | Ontology and the Semantic Web | 0 |

在 OWL 中，类的外延是由 URI 标识的个体集合。个体独立于类来定义。存在一个全类 Thing，其外延是给定 OWL 模型中的所有个体，且所有类都是 Thing 的子类。就实例而言，UML 与 OWL 的主要差别在于：在 OWL 中，一个个体可以是 Thing 的实例而不必是任何其他类的实例，因此在 UML 模型中它可能处于系统之外。当然，可以在 M1 模型库中纳入一个全类，但这一概念对 OWL 是核心的。

OWL 类通过为相应类型指派名称来声明。例如：

```
<owl:Class rdf:ID="Course"/>
```

个体归根结底是一个 RDFS 资源，本质上是一个名称，因此个体 INFS3101 将用类似下面的语句声明：

```
<owl:Thing rdf:ID="INFS3101"/>
```

OWL 中类之间的关系称为属性。Course 类与 Student 类之间名为 enrolled 的关系——它在 UML 模型中表示为关联 enrolled——在 OWL 中表示为一个属性。

```
<owl:ObjectProperty rdf:ID = "enrolled"/>
```

属性不一定与类绑定。默认情况下，属性是 Thing 与 Thing 之间的二元关系。

因此，为了把图 D.2 的 M1 模型翻译为 OWL，UML 的 Class 映射为 owl:Class。

表 D.6 - 简单模型中的类翻译为 OWL

| **类** | **OWL 等价物** |
|---|---|
| Course | `<owl:Class rdf:ID="Course"/>` |
| Student | `<owl:Class rdf:ID="Student"/>` |

OWL 中以 owl:ObjectProperty 与 owl:DatatypeProperty 表示的类间关系，在 UML 模型中来自两个不同的来源。一个来源是 Class 与 Property 之间的 M2 关联 ownedAttribute，它生成把类表示为一束所属属性的方式（如表 D.2 所示）。Class 经 ownedAttribute 关联 Property 的一个 M1 实例，将翻译为这样的属性：其定义域为该 Class，其值域为该 Property 的类型。

296　本体定义元模型（ODM），v1.1
===== [原文第 311 页] =====

若 Property 的类型是 UML 的 Class，该 UML ownedAttribute 实例就翻译为 owl:ObjectProperty，否则翻译为 owl:DatatypeProperty。表 D.2 的翻译如表 D.7 所示。注意，UML 的 ownedAttribute M2 关联是彼此不同的，即使不同类所关联的 ownedAttribute 同名也是如此。因此 owl 属性名必须唯一。做到这一点的一种办法是组合使用类名与所属属性名。还需注意，由于 ownedAttribute 的实例总是类型之间的关系，等价的 OWL 属性都指定了定义域与值域。

为 OWL 属性给出定义域与值域的一种备选方式，是在把属性应用于定义域类时，使用针对值域类的 allValuesFrom 限制。这可能是更自然的 OWL 规格。不过，由于由 UML 模型产生的所有 OWL 属性都是不同的，本章所采用的方法已经足够。若把 UML 模型的翻译作为在 OWL 中进一步开发的基础，则可以采用合适的翻译方式（见 D.23）。

表 D.7 - 简单模型中的关联翻译为 OWL

| **类** | **所属属性** | **所属属性的类型** | **OWL 等价物** |
|---|---|---|---|
| Course | code | CourseID | `<owl:ObjectProperty rdf:ID="CourseCode">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="CourseID"/>` `</owl:ObjectProperty>` |
| Course | description | string | `<owl:DatatypeProperty rdf:ID="CourseDescription">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#string"/>` `</owl:DatatypeProperty>` |
| Course | NumEnrolled | integer | `<owl:DatatypeProperty rdf:ID="CourseEnrolled">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#integer"/>` `</owl:DatatypeProperty>` |
| Student | ID | StudentIdent | `<owl:ObjectProperty rdf:ID="StudentID">` `<rdfs:domain rdf:resource="Student"/>` `<rdfs:range rdf:resource="StudentIdent"/>` `</owl:ObjectProperty>` |
| Student | name | string | `<owl:DatatypeProperty rdf:ID="StudentName">` `<rdfs:domain rdf:resource="Student"/>` `<rdfs:range rdf:resource="http://www.w3.org/2001/ XMLSchema#string"/>` `</owl:DatatypeProperty>` |

注意，表 D.7 中的翻译假设单一名称即相应类实例的标识符。这并不总是成立。也就是说，存在这样的情形：关系数据库实现会使用复合键来标识类的实例。在使用复合键时，UML 类的翻译将由个体属性的取值构造出 OWL 个体的单一名称。例如，若把关联 enrolled 当作一个类（UML 关联类）来处理，其表示属性可以是 Course.code 与 Student.id 的串接，使得"学号为 1234 的学生选修课程 INFS3101"这一链接可以翻译为名为 1234.INFS3101 的全局化等价形式的 OWL 个体。也可以指派系统定义的名称，并用系统定义的属性链接复合键中的每个名称。

本体定义元模型（ODM），v1.1　297

===== [原文第 312 页] =====

UML M1 模型中 owl 属性的第二个来源是 M2 类 association 的 M1 实例总体（详见 16.2.3）。

表 D.8 - 关联示例翻译为 OWL

| **关联** | **关联端 1 属性** | **类型** | **关联端 2 属性** | **类型** | **OWL 等价物** |
|---|---|---|---|---|---|
| enrolled | Course | Student | | | `<owl:ObjectProperty rdf:ID="enrolled">` `<rdfs:domain rdf:resource="Course"/>` `<rdfs:range rdf:resource="Student"/>` `</owl:ObjectProperty>` |

（译注：表 D.8 原文如此，"关联端 1 属性/类型"列填 Course、"关联端 2 属性/类型"列填 Student，属性列未单独给出属性名。）

两种语言都支持子类关系（OWL 的 rdfs:subClassOf，UML 的泛化）。两者也都支持子属性（UML 中关联的泛化，或属性间的元关联，如子集化 subsetting 或重定义 redefining）。UML 在超类型分类器处定义泛化，而在 OWL 中，子类型与子属性是分别定义的，但定义方式相同。

从 UML 到 OWL 的翻译是直接的。若 <S, G> 是 UML M2 元类 generalization 的一个 M1 实例（S 是 G 的子分类器），那么当 S 与 G 均为类，且 TS、TG 分别是 S、G 的标识性所属属性的类型时，OWL 等价物是在 OWL 类 TS 的定义中添加子句 `<rdfs:subClassOf rdf:resource="TG"/>`。类似地，若 S 与 G 均为关联，则 owl 等价物是在 OWL 对象属性 S 的定义中添加子句 `<rdfs:subPropertyOf rdf:resource="G"/>`。注意，子关联可以按多种方式定义，包括用 OCL 定义。

[图：含关联类的 M1 模型，图见原文档]

图 D.3 - 含关联类的 M1 模型

UML 中的关联可以是 N 元的。它可以拥有自己的端（ownedEnd）。关联也可以同时是类（关联类），因此可以参与进一步的关联。在 OWL DL 中，类与属性是不相交的，但在 OWL Full 中它们可能重叠。不过，在迄今已发布的文档中，支持这种重叠的句法机制很有限。

298　本体定义元模型（ODM），v1.1

===== [原文第 313 页] =====

把这些更复杂的 UML 关联翻译为 OWL DL 所支持的结构有其优势。无论如何，此处描述的翻译不是规范性的，因此具体应用的负责人可以在有优势时使用 OWL 更强大的特性。

本规范利用了如下事实：类型 T_1 … T_N 之间的 N 元关系与带属性的关联类，在形式上都等价于一个标识符集合 R 连同 N 个投影函数 P_1, …, P_N，其中 P_i: R -> T_i。这样，关联类与 N 元 UML 关联都翻译为带有一束二元函数性属性的 OWL 类。

图 D.3 通过把 enrolled 设为拥有属性 grade 的关联类，扩展了图 D.2 的模型。选修某门课程的某些学生可能被指派给一名教职人员作为教师，另一些学生则归另一名。

图 D.3 的模型以表 D.9 的表格形式表示。

表 D.9 - 关联类示例模型

| **关联** | **组成部分** | **类型** |
|---|---|---|
| enrolled | 端 1 | Course |
| | 端 2 | Student |
| | 属性 | Grade |
| | 具体化（Reification） | enrolledR |
| instructor | 端 1 | enrolledR |
| | 端 2 | Staff |

关联类 enrolled 由其两个端类 Course 与 Student、该关联类的属性 Grade，以及把该关联类实现为类的所属属性 enrolledR 共同表示，方式与表 D.3 和表 D.4 中的相同。

表 D.9 中 enrolled 与 instructor 的实现翻译为 OWL 如下：

```
<owl:Class rdf:ID="enrolled" / >
<owl:FunctionalProperty rdf:ID="enrolledCourse">
<rdfs:domain rdf:resource="enrolled/>
<rdfs: range rdf:resource="Course"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledStudent">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource="Student"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledGrade">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource="http://www.w3.org/2001/XMLSchema#string"/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="enrolledenrolledR">
<rdfs:domain rdf:resource=enrolled/>
<rdfs: range rdf:resource=enrolledR/>
</owl:FunctionalProperty >
<owl:FunctionalProperty rdf:ID="instructor">
<rdfs:domain rdf:resource=enrolledR/>
```

本体定义元模型（ODM），v1.1　299

===== [原文第 314 页] =====

```
<rdfs: range rdf:resource=Staff/>
</owl:FunctionalProperty >
```

D.2.3 更高级的概念

UML 与 OWL 都有许多更高级的概念。在 UML 概念也出现于 OWL 的情形下，翻译往往相当直接，因此本节并不总是展示（完整细节见 D.23 与 D.24）。

两种语言都支持模块结构，UML 中称为包（package），OWL 中称为本体（ontology）。包到本体的翻译是直接的。两种语言也都支持命名空间。

UML 与 OWL 都支持为类规定固定的外延（OWL 的 oneOf，UML 的枚举 enumeration）。注意，在 UML 中枚举是一种数据类型而不是类。

UML 允许关联拥有可区分的端，这些端可以可导航或不可导航。可导航属性是由类或（可选地）关联拥有的属性，而不可导航属性则不是（例如该端的类型可能是 integer 之类）。OWL 属性总是二元的，并拥有称为定义域与值域的可区分端。具有一个可导航端与一个不可导航端的 UML 二元关联，将翻译为其定义域为不可导航端的属性。两个端均可导航的 UML 二元关联，将翻译为一对 OWL 属性，其中一个 inverseOf 另一个。

一个关键差别是：在 OWL 中，属性默认定义为定义域与值域均为 Thing。因此，给定属性原则上可以应用于任何类。所以属性名具有全局作用域，无论出现在哪里都是同一属性。在 UML 中，属性的作用域限于定义它的类的各个子类。UML 关联名在给定图中可以重复出现，每次出现的语义各不相同。在 M1 模型库中纳入一个全超类是可能的，尽管并不合乎惯例。

OWL 个体在 UML 模型中可能难以表示。UML 有动态分类（dynamic classification）设施，允许一个类的实例变为另一个类的实例，这捕捉了个体的一些特性，但对象必须始终是某个类的实例。UML 模型很少包含全类。

两种语言都允许一个类是多个类的子类（多重继承）。两者都允许把一个类的任意子类声明为不相交。UML 允许把一组子类声明为覆盖某个超类，也就是说，超类的每个实例至少是其中一个子类的实例。相应的 OWL 构造是使用 unionOf 构造把该超类声明为这些子类的并。

UML 对元层级有严格的分离，因此 M1 类的实例总体不同于 M0 实例的实例总体，也不同于 M1 模型库。OWL Full 允许类是其他类的实例。UML 只在声明不相交或覆盖的权类型（powertype）的上下文中才对类的类建模。

在 OWL 中，应用于类的属性限制可以施加基数约束，给出可与该类实例发生（指定类型的）关系的实例的最小数目（minCardinality）、最大数目（maxCardinality）或精确数目。此外，OWL 属性可以全局声明为函数性的（functionalProperty）或逆函数性的（inverseFunctional）。函数性属性在其值域上最大基数为 1，而逆函数性属性在其定义域上最大基数为 1。在 UML 中，关联可以在其任意端指定最小与最大基数（多重性）。OWL 允许把个体取值属性（objectProperty）成对声明，一个为另一个的逆。

因此，若二元 UML 关联在一个可导航端有多重性，相应的 OWL 属性将具有相同的多重性。若二元 UML 关联在两个端都有多重性，则相应的 OWL 属性将是一个互逆对，各自带有其中一条多重性声明。

300　本体定义元模型（ODM），v1.1

===== [原文第 315 页] =====

对 N 元 UML 关联而言，多重性映射到 OWL 更成问题。例如，图 D.4 中的多重性表明：

- 给定 event、Olympiad 与 competitor 的实例，至多存在一个 result 实例。
- 给定 event、Olympiad 与 result 的实例，至多存在一个 competitor 实例。
- 给定 Olympiad、competitor 与 result 的实例，可能存在多个 event 实例（一名运动员可以在同一届奥运会上参加多项比赛，并在每项中获得相同名次）。
- 给定 event、competitor 与 result 的实例，可能存在多个 Olympiad 实例（一名运动员可以在多届奥运会上参加同一项比赛，并在每届中获得相同名次）。

对 N 元 UML 关联而言，与其某个端类相关联的任何多重性，将应用于把"从该关联到被翻译端类的相应投影"加以翻译的那个 OWL 属性。

[图：带多重性的 N 元关联示例，图见原文档]

图 D.4 - 带多重性的 N 元关联示例

图 D.4 中的 N 元关联将翻译为一个类 competes，其实例是该关联中链接的实例；另有四个属性，其定义域为 competes，值域为附着于该关联各成员端的类。由于链接的一个实例在每个成员端只包含该类的一个实例，所有属性都是函数性的。UML 图上的多重性无法以直接的方式翻译为 OWL。

```
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE rdf:RDF [
<!ENTITY owl "http://www.w3.org/2002/07/owl#">
<!ENTITY rdf "http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<!ENTITY rdfs "http://www.w3.org/2000/01/rdf-schema#">
<!ENTITY xsd "http://www.w3.org/2001/XMLSchema#">
]>
<rdf:RDF xmlns:rdf="&rdf;"
xmlns:rdfs="&rdfs;"
xmlns:owl="&owl;"
xmlns:xsd="&xsd;"/>
<owl:Class rdf:ID="competes">
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="competesEvent"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
```

本体定义元模型（ODM），v1.1　301

===== [原文第 316 页] =====

```
<owl:Restriction>
<owl:onProperty rdf:resource="competesCompetitor"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesOlympiad"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesResult"/>
<owl:minCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
<owl:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="#competesResult"/>
<owl:maxCardinality
rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</owl:subClassOf>
</owl:Class>
<owl:FunctionalProperty rdf:ID="competesEvent">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Event"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesCompetitor">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Competitor"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesOlympiad">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="#Olympiad"/>
</owl:FunctionalProperty>
<owl:FunctionalProperty rdf:ID="competesResult">
<rdfs:domain rdf:resource="#competes"/>
<rdfs:range rdf:resource="&xsd;string> >
</owl:FunctionalProperty>
</rdf:RDF>
```

（译注：本页为机器可读 OWL/XML 清单，保留原文；原文第 316 页清单中 `competesResult` 的 maxCardinality 结束标签误写为 `</owl:minCardinality>`、range 值误写为 `"&xsd;string> >`，均照录。）

在 UML 中，多重性可以定义在关联的两端。在 OWL 中，一般多重性适用于与给定定义域实例相关联的值域实例。在这两种情形下，当关联/属性应用于子类时，多重性都可以被强化（最小值增大或最大值减小）。

注意，类可能是某个属性的定义域，而个体对该属性可能没有值。这会发生在该属性定义域的 minCardinality 为 0 之时，此时该属性对该类是可选的（或部分的）。UML 中也可能发生同样的情况。类的实例仅被约束为必须参与强制属性，即最小基数 > 0 的属性。因此实例可以缺少可选属性。（多少有些奇怪的结构 maxCardinality < minCardinality 在 OWL 中句法上是正确的，其语义是该属性没有任何实例。例如，它可能出现在多个自治本体被合并之时。）

302　本体定义元模型（ODM），v1.1

===== [原文第 317 页] =====

然而，即使属性是强制的（minCardinality > 0 且 maxCardinality >= minCardinality），该属性也可能没有确定的取值。考虑类 (K)，属性 (P) 对它是强制的。此时，个体 (I) 必须满足谓词

[M]：I 是 K 的实例 -> 存在 X 使得 P(I) = X。

UML 与 OWL 都不要求存在常量 C 使得 X = C，例如，所有马都有颜色，但我们可能不知道某匹特定的马是什么颜色。由于这种可能的不确定性，也许无法跨多个本体计算某属性的传递闭包，即使这些本体共享个体。

在 UML 中，M1 与 M0 层之间有严格分离。若关联是强制的（最小基数大于 0），它就精确匹配谓词 [M]。UML 与 OWL 之间的任何差异必定来自在 M0 层对 M1 理论模型的处理。实践中，由 UML 模型导出的实现往往是地面 Herbrand 模型（ground Herbrand model），由类似 SQL 数据库管理器之类的机制实现。对这些情形而言，如果我们知道某匹马有颜色，那我们就知道它是什么颜色。在 UML 工具与建模把这种期待内建于产品的程度上，与 OWL 本体互操作时就可能发生冲突。

但 UML 并不强制 Herbrand 合规。特定应用可以向类中引入特殊常量 "unknown"，并由程序定义特殊处理。UML 不禁止以这些方式中的任何一种来实现类模型。就对类声明为 minCardinality 大于 0（且 maxCardinality >= minCardinality）的属性而言，UML 与 OWL 之间原则上没有差别。

OWL 属性在应用于特定类时可以限制其值域，使值域受限（若已声明，则限于该属性值域的子类型）（allValuesFrom）。UML 使用子集化（subsets）、特化（specializes）或重定义（redefines）等设施来允许这些及其他限制。具体的限制往往用 OCL 定义。

OWL 允许把属性声明为对称的（SymmetricProperty）或传递的（TransitiveProperty）。在这两种情形下，若定义域与值域类型不兼容，该属性即为空。UML 为此目的使用 OCL。

OWL 允许声明其值对类的所有实例都相同的属性，因此属性值实际上是附着在类上的（声明为对该类的单例集合 allValuesFrom 的 OWL DL 属性）。OWL Full 允许把属性直接指派给类而无需特殊机制。在 OWL 中，若类 A 是类 B 的实例，那么定义域包含 B 的属性 P 将指定一个可应用于类 A 的值 P(A)，从而可为 A 的所有实例推导出来。

UML 中的分类器可以声明为抽象的。抽象分类器通常不能实例化，但可以是具体分类器的超类。OWL 没有与此等价的构造。

在 UML 中建模的两个不同对象可能具有不由 UML 具名（模型）元素表示的依赖，使得当其中一个（供方，supplier）的变化要求另一个（客户方，client）变化时，不会由例如关联链接发出信号。可以声明这两个对象相互依赖。依赖有若干子类，包括抽象（abstraction）、使用（usage）、许可（permission）、实现（realization）与替换（substitution）。OWL 除作为注释外没有可比特性，但 OWL 的母语言 RDF 允许在由 RDFS:Class 分类的非常一般的元素之间建立 RDF:property 关系。因此，供方与客户方 UML 模型元素之间的依赖关系将翻译为一个保留名 RDF:Property 关系，其定义域与值域均为 RDF:Class。该属性的实例总体将包括作为供方与客户方具名元素翻译目标的那些个体。

本体定义元模型（ODM），v1.1　303

===== [原文第 318 页] =====

D.2.4 或多或少共有特性的总结

本子条款描述了 UML 与 OWL 在大多数方面相似的特性。表 D.10 总结了该特性空间中 UML 的特性，并给出等价的 OWL 特性。UML 特性按簇分组，每簇翻译为单个 OWL 特性或一组相关的 OWL 特性。"包"列给出《UML 超结构》文档 [UML2] 中记载相关特性的章节。

表 D.10 - UML 与 OWL 的共有特性

| **UML 元素** | **包** | **OWL 元素** | **注记** |
|---|---|---|---|
| class、property 的 ownedAttribute、type（注 a） | 7.3.7 Classes；7.3.8 Classifiers；7.3.32 Multiplicities | class | |
| instance | 7.3.22 Instances | individual | OWL 个体独立于类 |
| ownedAttribute、二元关联 | 7.3.7 Classes | property | OWL 属性可为全局 |
| subclass、generalization | 7.3.7 Classes；7.3.8 Classifiers | subclass、subproperty | |
| N 元关联、关联类 | 7.3.7 Classes；7.3.4 Association Classes | class、property | |
| enumeration | 7.3.11 Datatypes | oneOf | |
| disjoint、cover | 7.3.21 Generalization sets | disjointWith、unionOf | |
| multiplicity | 7.3.32 Multiplicities | minCardinality、maxCardinality | OWL 基数仅对值域声明 |
| package | 7.3.37 Packages | ontology | |
| dependency | 7.3.12 Dependencies | 保留名 RDF:property | |

注 a：此格概括了由 property、ownedAttribute 与 type 居间促成的 UML 类与 OWL 类之间的关系。它并不表示后三者本身被翻译为 OWL 类。

在 ODM 范围内考虑的所有 UML 特性都有或多或少令人满意的 OWL 等价物。某些 UML 特性没有 OWL 等价物，如表 D.11 所总结。该特性空间中的某些 OWL 特性没有 UML 等价物，因此未列入表 D.10，它们总结于表 D.12。除了 UML 与 OWL 共有特性空间中的这些小差异外，还有一些更一般的差异，见 D.25 与 D.26 的描述。

304　本体定义元模型（ODM），v1.1
===== [原文第 319 页] =====

表 D.11 - 没有 OWL 等价物的 UML 特性

可导航、不可导航

派生

抽象分类器

表 D.12 - 没有 UML 等价物的 OWL 特性

Thing、全局属性、自主个体

someValuesFrom

SymmetricProperty、TransitiveProperty

作为实例的类（在 OWL Full 中）

complementOf

D.3 UML 到 OWL

本子条款描述从 [UML2] 模型到 ODM OWL 模型的映射。UML2 元模型以 ptc/04-10-02 为基础。本映射限于 OWL DL，即映射定义中只使用 OWL-DL 构造。UML2 的 kernel 包中有许多抽象元类，因此只把重要的具体类映射为 OWL 构造。

映射以 QVT [MOF QVT] 表达。附录 H 中给出了简要教程。（译注：原文如此，该教程实为本规范的附录 G。）

除 Instance 外，表 D.10 中所有存在 OWL 等价物的构造均给出映射。Instance 模型不是类模型的一部分，其意图是展示实例的部分规格而非具体实例。

D.3.1 命名问题

在 OWL 中，所有对象要么由统一资源标识符（URI）标识，要么可选地由在本本体内部唯一的任意指派标识符（空白节点）标识。典型方法是：本体内的元素由 URI 引用来标识，URI 引用在标识该本体的基准 URI 上添加局部名。元素也可以拥有独立于本体 URI 的 URI。在映射过程中，空白节点标识符可以当作局部名来处理，尽管它们并不持久。URI 在概念上是全局的：无论出现在哪里，它都标识同一个元素。

在 UML 中，元素可以在一个最小消歧的上下文内按名称标识。若映射涉及多个包，这些包本身必须在映射作用域内拥有唯一名称，并为其所含元素提供作用域。但在别处可能存在同名的其他包。在一个包内部，类、关联及其他元素可以由包内唯一的名称标识。较低层级的元素（如属性）由其父元素内唯一的名称标识。例如，若干不同的类可能拥有同名属性。

OWL 中的本体是可以相互导入的独立自主对象。UML 中的包也可以相互导入，此外还有一种标准程序，可以把若干包合并为一个。

本体定义元模型（ODM），v1.1　305

===== [原文第 320 页] =====

UML 与 OWL 之间映射的一个关键问题是：给定在源模型实例相关模式中找到的相关对象的标识符，如何为目标模型实例中的对象生成合适的标识符。由于映射从打包构造推进到其组成部分，第一个问题就是：给定源打包构造的标识符，如何生成目标打包构造的标识符。若源是 OWL 本体，一种可能性是用与该本体相同的 uri 来标识目标包。然而，这种方法违背了 uri 的精神，因为同一个 uri 现在标识两个可能独立演化的不同对象。若源是包，则必须为目标本体构造一个基准 uri。UML 模型实例中没有足够的信息来生成全局唯一的 uri。

由于这些不兼容性，我们使用了两个仅有部分规定的 relation：PackageNameToUriBase 与 URIRefToName。PackageNameToUriBase 取一个包名，并创建一个适合由片段标识符加以扩展的 uri。URIRefToName 取一个 uri 引用（可能是基准 uri 上的片段），并生成对该 uri 引用唯一的名称。（该 relation 把不同的 uri 引用映射为不同的名称。）

此外，在从 UML 到 OWL 的映射中，名称在包内唯一的对象，其目标由作为相应本体 uri 基准上片段的 uri 引用来标识。名称仅在更窄上下文内唯一的对象，其目标由如下方式生成的片段标识符来标识：把源对象的名称与其各上下文对象的名称（从名称在包内唯一的那个对象开始）串接起来。于是，类 foo 的属性 bar 将映射到片段标识符为 foobar 的对象。

D.3.2 包到本体

源与目标模型实例中的每个对象都必须有标识方案。UML 与 OWL 都支持以打包构造表示的命名空间概念，UML 中称为 Package，OWL 中称为本体。各对象包含于打包构造之中，并相对于其打包构造的标识符来标识。

包是其成员的命名空间，并可以包含其他包。只有可打包元素（packageable element）才能成为包的所属成员。凭借其命名空间身份，包可以导入其他包的单个成员，也可以导入其他包的全部成员。

306　本体定义元模型（ODM），v1.1

===== [原文第 321 页] =====

[图：将 UML 包映射为 OWL 本体，图见原文档]

图 D.5 - 将 UML 包映射为 OWL 本体

```
transformation UMLToOWL (uml:UML, owl:OWL)
// transform UML model to OWL model
{
// Objects in UML have names relative to other constructs, ultimately to Package
key Package(name);
key Class(name, owningPackage);
key Association(name, owningPackage);
key UML::...::Kernel::Property(name, class);
key UML::...::Kernel::Property(name, association);
// All objects in an OWL model instance are instances of OWLUniverse. Figure D.10.
key OWLOntology(uriRef);
key OWLUniverse (uriRef, ontology);
key OWLUniverse (nodeID, ontology); // anonymous classes
top relation PackageToOntology
//map packages in UML to ontologies in OWL
{
pn:String;
checkonly domain uml p: Package {name=pn};
```

本体定义元模型（ODM），v1.1　307

===== [原文第 322 页] =====

```
enforce domain owl o: OWLOntology{uriRef=ref:URIReference};
when {
PackageNameToUriBase (pn, ref)
}
}// PackageToOntology
relation PackageNameToUriBase
{
primitive domain pn: string;
enforce domain owl ref: URIReference{};
// Details of this relation are left to specific mappings
} // PackageNameToUriBase
top relation ImportedPackageToOWLImports
//map imported packages in UML to OWLImports links in OWL
{
checkonly domain uml p: Package{packageImport = :PackageImport
{importedPackage = imp : Package}};
enforce domain owl o: OWLOntology{OWLImports= io:OWLOntology};
when{
PackageToOntology(p, o);
PackageToOntology(imp, io);
}
}//ImportedPackageToOWLImports
```

D.3.3 类到类

从 Class 到 OWLClass 的映射包括类之间泛化关系的变换。

泛化是较泛分类器与较特分类器之间的分类学关系。较特分类器的每个实例也是较泛分类器的间接实例。它与 RDF Schema 中 RDFSsubClassOf 的语义相同，且泛化关系的两端可以通过 DirectedRelationship 中定义的 source 与 target 来访问。

308　本体定义元模型（ODM），v1.1

===== [原文第 323 页] =====

[图：将 UML 类映射为 OWL 类 [1]，图见原文档]

图 D.6 - 将 UML 类映射为 OWL 类 [1]

本体定义元模型（ODM），v1.1　309

===== [原文第 324 页] =====

[图：将 UML 类映射为 OWL 类 [2]，图见原文档]

图 D.7 - 将 UML 类映射为 OWL 类 [2]

```
top relation UClassToOClass
//map UML Class to OWL Class
{
cn:String;
checkonly domain uml uc:Class{name=cn, owningPackage=p:Package};
enforce domain owl oc:OWLClass{uriRef=:URIReference {uri = ref : UniformResourceIdenti-
fier,
fragmentIdentifier=:LocalName{name=cn}}, ontology=o};
// no need to name the larger constructs unless they are used or generated elsewhere
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
}//UClassToOClass
top relation GeneralizationToSubClassOf
//map generalization hierarchy to rdfs:subClassof
{
checkonly domain uml uc:Class{superClass=gen:Class};
enforce domain owl oc:OWLClass{RDFSsubClassOf=super:OWLClass};
when{
UClassToOClass(uc, oc);
UClassToOClass(gen, super);
```

310　本体定义元模型（ODM），v1.1

===== [原文第 325 页] =====

```
}
}// GeneralizationToSubClassOf
```

D.3.4 属性（Attribute）到属性（Property）

ownedAttribute 定义类所拥有的属性。它是一个有序的 Property 集合，可以映射为 OWLDatatypeProperty 或 OWLObjectProperty。若某个属性是某 Association 的 memberEnds 之一，其映射将在关联映射子条款中讨论[在 D.23.5 与 D.23.6 中定义]。

若属性的类型是 PrimitiveType，该属性映射为 OWLDatatypeProperty。若属性的类型是 Enumeration，且该 Enumeration 的 ownedLiteral 以 ValueSpecification 作为 specification，则该属性是 OWLDatatypeProperty。

若属性的类型是 Class，或某 Enumeration 类型的 ownedLiteral 至少有一个分类器（它不映射到 XSD 模型库的成员或某个用户定义类型），则该属性可以映射为 OWLObjectProperty。

```
top relation AttributeToObjectProperty
// maps ownedAttribute where property's type is a class to an object property
// notice that the enforce creates the more specific object OWLObjectProperty, then the more
general structure Property is created in the where clause. The when clause both forces the
relation to wait until the classes have been mapped, and gives the mappings for the
classes.
{
checkonly domain uml prop : Property{class = cl : Class, type = tp : Class};
enforce domain owl op : OWLObjectProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
OWLClass};
when {
UClassToOClass(cl, dom);
UClassToOClass(tp, ran);
}
where {
PropertyToProperty(prop, op);
}
} // AttributeToObjectProperty
relation PropertyToProperty
// not a top relation. Intended to be called in a where clause of the relation mapping one of
the more specific metaclasses. It fills in the structures relevant to the superclass Prop-
erty. Assumes the naming conventions for a property used as an attribute.
{
cn, pn : string;
checkonly domain uml prop : Property{name = pn, class = :Class{
name = cn, owningPackage=p:Package}};
enforce domain owl op : Property{uriRef=:URIReference
{uri = ref : UniformResourceIdentifier, fragmentIdentifier=:LocalName{name=cnpn}},
ontology=o};
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
where {
cnpn = cn + pn; // Follows naming conventions to disambiguate property name
```

本体定义元模型（ODM），v1.1　311

===== [原文第 326 页] =====

```
}
} // PropertyToProperty
top relation AttributeToDatatypeProperty
// maps ownedAttribute where property's type is a primitive type to datatype property
{
checkonly domain uml prop : Property{class = cl : Class, type = tp : PrimitiveType};
enforce domain owl op : OWLDatatypeProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
Literal};
when {
UClassToOClass(cl, dom);
UMLPrimTypeToLiteral(tp, ran};
}
where {
PropertyToProperty(prop, op);
}
} // AttributeToDatatypeProperty
top relation UMLPrimTypeToLiteral
// maps UML primitive type names to OWL literal type names
// To be implemented
{} // UMLPrimTypeToLiteral
```

D.3.5 二元关联到对象属性

二元关联规定可以发生在有类型实例之间的关系。它恰有两个由属性表示的端，每个端连接到该端的类型。AssociationToObjectProperty 关系用于在互逆属性之间设置 OWLinverseOf 关系。

注意，在此策略中 UML 关联名不被映射，因此，即使 OWL 到 UML 的映射能识别互逆对并把它们映射为关联，关联名也无法恢复。

312　本体定义元模型（ODM），v1.1
===== [原文第 327 页] =====

[图：将 UML 关联映射为 OWL 对象属性，图见原文档]

图 D.8 - 将 UML 关联映射为 OWL 对象属性

```
top relation AssociationToPropertyPair
// Association whose ends are of different types goes to pair of inverse properties
{
checkonly domain uml assn : Association{
memberEnd = ps : Sequence(Property){
prop1 : Property {type = tp1:Class},
prop2 : Property{type = tp2 : Class}}};
// Note checkonly clause succeeds only when there are exactly two memberEnds
enforce domain owl oprop1 : OWLObjectProperty{
RDFSdomain = cl2:OWLClass, RDFSrange = cl1 : Class, OWLinverseOf = oprop2 : OWLOb-
jectProperty{
RDFSdomain = cl1:OWLClass, RDFSrange = cl2 : Class}};
when {
not prop1.type = prop2.type; // ends are of different type
UClassToOClass(tp1, cl1);
```

本体定义元模型（ODM），v1.1　313

===== [原文第 328 页] =====

```
UClassToOClass(tp2, cl2);
}
where {
EndPropertyToProperty(prop1, oprop1);
EndPropertyToProperty(prop2, oprop2);
}
} // AssociationToPropertyPair
relation EndPropertyToProperty
// not a top relation. Intended to be called in a where clause of the relation mapping one of
the more specific metaclasses. It fills in the structures relevant to the superclass Prop-
erty. Assumes the naming conventions for a property used as an association end.
{
an, pn : string;
checkonly domain uml prop : Property{name = pn, association = :Association{
name = an, owningPackage=p:Package}};
enforce domain owl op : Property{uriRef=:URIReference
{uri = ref : UniformResourceIdentifier, fragmentIdentifier=:LocalName{name=anpn}},
ontology=o};
when{
PackageToOntology(p, o);
ref = o.uri; // Provides a base uri for the fragment identifier
}
where {
anpn = an + pn; // Follows naming conventions to disambiguate property name
}
} // EndPropertyToProperty
top relation SymAssociationToSymProperty
// Association where both properties are of the same type to symmetric property
{
checkonly domain uml assn : Association{
memberEnd = ps : Sequence(Property) {
prop1 : Property{type = tp :Class},
prop2 : Property{type = tp :Class}}};
// checkonly clause succeeds only if there are exactly two member ends.
enforce domain owl oprop1:SymmetricProperty{RDFSdomain = cl:OWLClass, RDFSrange = cl:OWL-
Class};
when {
UClassToOClass(tp, cl);
}
where {
EndPropertyToProperty(prop1, oprop1);
}
} // SymAssociationToSymProperty
```

D.3.6 关联类与 N 元关联

关联类（AssociationClass）既可以看作同时拥有类属性的关联，也可以看作同时拥有关联属性的类。它不仅连接一组分类器，还定义了一组属于关系本身而不属于任何分类器的特征。

关联类与 N 元关联都映射为一个类，该类是由其各端派生的属性的定义域。

314　本体定义元模型（ODM），v1.1

===== [原文第 329 页] =====

关联类

```
top relation AssociationClassToOWLClass
{
checkonly domain uml asc : AssociationClass{};
enforce domain owl cl : OWLClass{};
where {
UClassToOClass(asc, cl);
}
} // AssociationClassToOWLClass
top relation AssociationClassToOWLProps
// Generates the properties coming from the member ends.
{
checkonly domain uml asc : AssociationClass{memberEnd = uprop : Property{type = tp}};
enforce domain owl oprop : OWLObjectProperty{RDFSdomain = cl : OWLClass,
RDFSrange = rancl : OWLClass};
when {
AssociationClassToOWLClass(asc,cl);
UClassToOClass(tp, rancl);
EndPropertyToProperty(uprop, oprop);
}
} // AssociationClassToOWLProps
top relation OwnedEndAttributeToObjectProperty
// maps ownedEnd property where property's type is a class to an object property
{
checkonly domain uml asc : AssociationClass{ownedEnd = uprop : Property{type = tp}};
enforce domain owl op : OWLObjectProperty{RDFSdomain = dom : OWLClass, RDFSrange = ran :
OWLClass};
when {
AssociationClassToOWLClass(asc,dom);
UClassToOClass(tp, ran);
}
where {
PropertyToProperty(uprop, op);
}
} // OwnedEndAttributeToObjectProperty
top relation OwnedEndAttributeToDatatypeProperty
// maps ownedAttribute where property's type is a primitive type to datatype property
{
checkonly domain uml asc : AssociationClass{ownedEnd = uprop : Property{type = tp : Primi-
tiveType}};
```

本体定义元模型（ODM），v1.1　315

===== [原文第 330 页] =====

N 元关联

```
top relation NaryAssociationToOWLClass
// Maps n-ary association where n > 2 to an OWL class
{
checkonly domain uml asc : Association{};
enforce domain owl cl : OWLClass{};
when {
asc.memberEnd->size() > 2; // only associations with more than two ends
}
where {
UClassToOClass(asc, cl);
}
} // NaryAssociationToOWLClass
top relation NaryAssociationToOWLProps
// Generates the properties coming from the member ends.
{
checkonly domain uml asc : Association{memberEnd = uprop : Property{type = tp}};
enforce domain owl oprop : OWLObjectProperty{RDFSdomain = cl : OWLClass,
RDFSrange = rancl : OWLClass};
when {
NaryAssociationToOWLClass(asc,cl);
UClassToOClass(tp, rancl);
EndPropertyToProperty(uprop, oprop);
}
} // NaryAssociationToOWLProps
```

316　本体定义元模型（ODM），v1.1

===== [原文第 331 页] =====

[图：将 UML AssociationClass 映射为 OWL，图见原文档]

图 D.9 - 将 UML AssociationClass 映射为 OWL

D.3.7 多重性

在 UML 中，属性是一种 MultiplicityElement，定义 upperValue 与 lowerValue 来表达基数。而 OWL 使用限制（Restriction）来表示基数。因此，除了把 Class 映射为 OWLClass 之外，还将基于所属属性的多重性定义生成一些 OWLRestriction，并创建 OWLClass 与 OWLRestriction 之间相应的 RDFSsubClassOf 关系。

映射多重性的关系可以是顶层关系，因为在 when 子句中放置 PropertyToProperty 会延迟其执行，直到 enforce 子句中的 RDFSdomain = 结构已经存在。属性可能有多个定义域。该关系将强制这些定义域全部成为限制类的子类。

```
top relation UpperMultToMaxCard
// Upper multiplicity
{
m, n : string;
checkonly domain uml p : Property{upperValue = :ValueSpecification{value = m}};
```

本体定义元模型（ODM），v1.1　317

===== [原文第 332 页] =====

```
enforce domain owl owlp : Property{propertyRestriction = rest:MaxCardinalityRestriction{
OWLmaxCardinality = :TypedLiteral{lexicalForm = m, datatypeURI = :URIRef{
uri = :UniformResourceIdentifier{name = "xsd:integer"}}},
RDFSdomain = :OWLClass{RDFSSubClassOf = rest}};
when {
not m = '*'; // Excludes infinitity, which is no restriction
PropertyToProperty(p, owlp);
}
where {
BlankNodeID(rest);
}
} // UpperMultToMaxCard
relation BlankNodeID
// Make sure Blank node has a nodeID
{
n : string;
checkonly domain owl rest : OWLRestriction{};
enforce domain owl rest : OWLRestriction{nodeID = n};
where {
if rest.nodeID->isEmpty n = genAnonNodeID();
// Generates a unique blank node identifier
}
} // BlankNodeID
top relation LowerMultToMinCard
// Lower multiplicity
{
m, n : string;
checkonly domain uml p : Property{lowerValue = :ValueSpecification{value = m}};
enforce domain owl owlp : Property{propertyRestriction = rest:MinCardinalityRestriction{
OWLminCardinality = :TypedLiteral{lexicalForm = m, datatypeURI = :URIRef{
uri = :UniformResourceIdentifier{name = "xsd:integer"}}},
RDFSdomain = :OWLClass{RDFSSubClassOf = rest}};
when {
not m = 0; // Excludes zero, which is no restriction
PropertyToProperty(p, owlp);
}
where {
BlankNodeID(rest);
}
} // LowerMultToMinCard
```

D.3.8 关联泛化

UML 中属性与关联的若干种泛化映射为 OWL 中的子属性与子类关系：

- 被子集化的属性（subsetted property）映射为 subPropertyOf
- 泛化关联各成员端处的属性映射为 subPropertyOf
- 泛化的 N 元关联或关联类映射为 subClassOf

```
top relation SubsetsPropertyToSubproperty
```

318　本体定义元模型（ODM），v1.1

===== [原文第 333 页] =====

```
// Map a subsetted property to subPropertyOf
{
checkonly domain uml prop:Property{subsettedProperty = superprop : Property};
enforce domain owl oprop : Property{RDFSsubPropertyOf = osuperprop : OWLProperty};
when {
PropertyToProperty(prop, oprop);
PropertyToProperty(superprop, osuperprop);
}
} // SubsetsPropertyToSubproperty
top relation AssocGeneralToSubProp
// Maps each member end of a generalized association to a subproperty
// Steps through the member ends by successive instantiations of the set comprehension pattern
{
p1, p2 : OWL::...::OWLBase::Property;
checkonly domain uml assn : Association{general = superassn : Association{
memberEnd = supSeq : Sequence(Property){usuper | true}},
memberEnd = subSeq : Sequence(Property){uprop | true}}
{supSeq->indexOf(usuper) = subSeq->indexOf(uprop)}; // steps through both sequences
in tandem
enforce domain owl oprop:Property{RDFSsubPropertyOf = osuper : Property};
when {
(AssociationToPropertyPair(assn, p1); AssociationToPropertyPair(superassn, p2))OR
(SymAssociationToSymProperty(assn, p1); SymAssociationToSymProperty(superassn,
p2))OR
(NaryAssociationToOWLProps(assn, p1); NaryAssociationToOWLProps(superassn, p2))OR
(AssociationClassToOWLProps(assn, p1); AssociationClassToOWLProps(superassn, p2));
// Makes sure associations are both mapped
EndPropertyToProperty(usuper, osuper); // Extracts mapping of end properties
EndPropertyToProperty(uprop, oprop); // Corresponding ends in super and sub
}
} // AssocGeneralToSubProp
top relation GeneralizesNaryToSubclass
// Creates subclass relationship for mapped n-ary associations
{
checkonly domain uml assn : Association{general = superassn : Association};
enforce domain owl oclass : OWLClass{RDFSsubclassOf = osuper : OWLClass};
when {
NaryAssociationToOWLClass(assn, oclass);
NaryAssociationToOWLClass(superassn, osuper);
}
} // GeneralizesNaryToSubclass
top relation GeneralizesAssocClassToSubclass
// Creates subclass relationship for mapped association class generalization
{
checkonly domain uml assn : AssociationClass{general = superassn : AssociationClass};
enforce domain owl oclass : OWLClass{RDFSsubclassOf = osuper : OWLClass};
when {
AssociationClassToOWLClass(assn, oclass);
AssociationClassToOWLClass(superassn, osuper);
}
} // GeneralizesAssocClassToSubclass
```

本体定义元模型（ODM），v1.1　319

===== [原文第 334 页] =====

D.3.9 枚举

UML 中的枚举通常是指定的字面量集合，此时对应于 OWL 中的枚举数据类型。

```
top relation EnumerationToEnumeratedDatatype
//Created an enumerated datatype from an enumeration
(
checkonly domain uml enum:Enumeration{ownedLiteral = ul : EnumerationLiteral};
enforce domain owl edt:OWLDataRange{OWLoneOf = ol:RDFSLiteral};
where {
UMLLiteralToOWLLiteral(ul, ol); // not supplied
UClassToOClass(enum, edt);
}
) // EnumerationToEnumeratedDatatype
```

D.3.10 权类型

若泛化集是覆盖的（covering），则泛化分类器是各特化分类器的并。若泛化集是不相交的（disjoint），则各特化分类器两两不相交。OWL 不支持属性上的等价物，因此涉及关联的泛化集不被映射。

```
top relation IsCoveringToUnion
// Covering generalization set of classes goes to union
{
checkonly domain uml genset : GeneralizationSet{isCovering = true,
powertype = super : Class,
generalization = :Generalization{specific = speccl : Class}};
enforce domain owl ucl: UnionClass{OWLunionOf = osc : OWLClass};
when {
UClassToOClass(super, ucl);
UClassToOClass(speccl, osc);
}
}// IsCoveringToUnion
top relation IsDisjointToDisjoint
// Disjoint generalization to disjoint subclasses. Will generate sufficient pairs to make the
mappings all pairwise disjoint
{
checkonly domain uml genset : GeneralizationSet{isDisjoint = true,
powertype = super : Class,
generalization = :Generalization{specific = scl1 : Class},
generalization = :Generalization{specific = scl2 : Class}};
// Succeeds if there are more than one specific class
enforce domain owl cl1 : OWLClass{OWLdisjointWith = cl2 : OWLClass};
when {
scl1.name < scl2.name;
UClassToOClass(scl1, cl1);
UClassToOClass(scl2, cl2);
}
} // IsDisjointToDisjoint
} // transformation UMLToOWL
```

320　本体定义元模型（ODM），v1.1
===== [原文第 335 页] =====

D.4 OWL 到 UML

D.4.1 OWL 中成问题的特性

D.4.1.1 个体的映射

在档案中，个体表示为单例类。这在档案中运作良好，因为档案是 OWL 本体创建者的工具。只有出于某种特殊理由，本体创建者才会在档案中为个体建模。他们可以、而且很可能选择不以这种方式来表示绝大部分个体。

另一方面，映射必须统一对待所有个体。把个体映射为单例类是可能的，但这样映射就必须处理 RDFtype 关联。若对象被建模为单例类，则子类关系等价于实例关系，因此就必须把 RDFtype 关联映射为 UML 中的子类关系。这大概根本不是人们通常想要的结果。以 Gruber 的本体质量度量来说，这是巨大的编码偏置（encoding bias）。

在这些说明性映射中，未规定个体的映射。

D.4.1.2 枚举类的映射

枚举类在 OWL 中表示为 owl:oneOf 类限制，其中的枚举要么是数据范围（字面量），要么是个体集合。由于个体不被映射，只映射 oneOf 类限制的数据范围版本。

D.4.1.3 complementOf 与 disjointWith 的映射

UML 在 PowerSets 包中拥有与 OWL 的 complementOf 与 disjointWith 构造相对应的构造。它们已在 UML 到 OWL 的映射中被映射。然而，在 OWL 中这些构造是成对的，而非作用于整个泛化集。映射这种成对限制十分复杂，会导致难以阅读的 UML 模型。在这些说明性映射中，未规定 OWLcomplementOf 与 OWLdisjointWith 的映射。

D.4.1.4 属性的多重定义域或值域

属性可能以多个类被指定为其定义域或值域。在这种情形下，OWL 规定定义域或值域是所有这些类的交。这里规定的映射考虑了这一点。一个问题在于，定义域或值域规定的多个实例可能来自多个来源：

- 属性之逆的定义域即该属性的值域，属性之逆的值域即该属性的定义域
- 定义域与值域可以在某属性的超属性上指定
- 定义域与值域可以由其他等价属性派生
- 上述情形的组合

这些映射假设被映射的 OWL 模型实例包含所有定义域与值域规定的演绎闭包。

D.4.2 变换头

```
transformation OntoUMLSource (owl:OWLMetamodel, uml:UMLMetamodel)
{
```

本体定义元模型（ODM），v1.1　321

===== [原文第 336 页] =====

[图：OWL 的包结构，图见原文档]

图 D.10 - OWL 的包结构

```
ontology
OWLOntology owlUniverse Universe
OWLimports importingOntology
Individual Property OWLClass
key OWLOntology(uriRef);
key OWLUniverse (uriRef, ontology);
key OWLUniverse (nodeID, ontology); // anonymous classes
// All objects in an OWL model instance are instances of OWLUniverse. Figure D.10.
// Objects in UML have names relative to other constructs, ultimately to Package
key Package(name);
key Class(name, owningPackage);
key Association(name, owningPackage);
key UML::...::Kernel::Property(name, class);
key UML::...::Kernel::Property(name, association);
```

D.4.3 打包构造：OWLOntology

D.4.3.1 本体到包

```
top relation OntoToPackage //Map ontology to Package.
{
checkonly domain owl ont:OWLOntology { };
enforce domain uml pack:Package { };
where {
TopOntoToPackage(ont, pack);
IntOntoToPackage(ont, pack);
}
} // OntoToPackage
relation TopOntoToPackage //Map top ontology to Package (Figure D.5 ).
{
n, un : string;
checkonly domain owl ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = n}};
enforce domain uml pack:Package {name = un};
when {
ont.importingOntology->isEmpty;
}
where {
URIRefToName(n, un);
}
} //TopOntoToPackage
relation IntOntoToPackage //Map imported ontology to Package (Figure D.5).
{
n, un : string;
checkonly domain owl ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = n},
```

322　本体定义元模型（ODM），v1.1

===== [原文第 337 页] =====

```
importingOntology = onta : OWLOntology};
enforce domain uml pack:Package {name = un,
_packageImport = :PackageImport{importingNamespace = packa:Package}};
when {
OntoToPackage(onta, packa);
}
where {
URIRefToName(n, un);
}
} //IntOntoToPackage
```

D.4.3.2 本体属性到注释

UML 中的 Package 构造不能作为属性的来源。唯一相关的结构是继承自 NamedElement 的附着注释设施。因此，除 importingOntology 与 packageImport 之间的映射之外，本体属性都映射为注释。注意，OWLversionInfo 不是本体属性，而是注释属性。

```
top relation PriorVersionInfoToComment
{
v : string;
checkonly domain owl ont : OWLOntology{OWLpriorVersion = :RDFSLiteral{lexicalForm = v}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Prior Version “ + v)}};
when {
OntoToPackage(ont, pack);
}
} // PriorVersionInfoToComment
top relation IncompatibleWithToComment
{
n : string;
checkonly domain owl ont:OWLOntology {OWLincompatibleWith = :OWLOntology{
uriRef = :UniformResourceIdentifier{name = n}}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Incompatible With “ +
n)}};
when {
OntoToPackage(ont, pack);
}
} // IncompatibleWithToComment
top relation BackwardsCompatibleWithToComment
{
n : string;
checkonly domain owl ont:OWLOntology {OWLbackwardsCompatibleWith = :OWLOntology{
uriRef = :UniformResourceIdentifier{name = n}}};
enforce domain uml pack : Package{ownedComment = :Comment{body = (“Backwards Compatible
With “ + n)}};
when {
OntoToPackage(ont, pack);
}
} // BackwardsCompatibleWithToComment
```

本体定义元模型（ODM），v1.1　323

===== [原文第 338 页] =====

D.4.4 类

D.4.4.1 OWL 类到 UML 类

OWL 中的类由 uri 标识，但作为空白节点的限制类除外。UML 中的类在包内由名称标识。

```
top relation OClassToUClass
{
checkonly domain owl cl:OWLClass {ontology = ont : OWLOntology};
enforce domain uml ucl:Class {owningPackage = pack : Package};
when {
OntoToPackage(ont, pack)
};
where {
UClassToClass(cl, ucl);
AnonClassToClass(cl, ucl);
}
} // OClassToUClass
```

D.4.4.2 由 URI 标识的类

```
relation UClassToClass
// map an OWL class identified by uri to a topic.
{
identifier, un : string;
checkonly domain owl cl:OWLclass {uriRef = :UniformResourceIdentifier{name = identifier}};
// Note that an instance of an anonymous class fails to have a uri, so is excluded
enforce domain uml ucl:Class {name = un};
where {
URIRefToName(identifier, un);
}
} // UClassToClass
```

D.4.4.3 匿名类到类

OWL 中的匿名类是空白节点，由 nodeID 标识。该标识符在本体内唯一，尽管不持久。该标识符将充当相应 UML 类的名称，而在 UML 中名称是持久的。

```
relation AnonClassToClass
// map an anonymous OWL class to a UML class.
{
ID : string;
checkonly domain owl aclass:OWLClass {nodeID = ID};
enforce domain uml ucl : Class {name = ID};
when{
aclass.uriRef->isEmpty; // Some classes have also uri refs. These classes are not
anonymous.
}
} // AnonClassToClass
```

324　本体定义元模型（ODM），v1.1

===== [原文第 339 页] =====

D.4.5 层次结构

D.4.5.1 子类、等价类

```
top relation SubclassToGeneralization
// map the RDFSsubclassOf meta-association to a UML subclass/superclass relationship (Figure
D.6).
{
checkonly domain owl subcl:OWLClass {RDFSsubClassOf = supercl : OWLClass};
enforce domain uml usubcl:Class {superClass = usuper : Class};
when {
OClassToUClass(subcl, usubcl);
OClassToUClass(supercl, usuper);
} // SubclassToGeneralization
top relation EquivalentClassToMutualGeneralization
// map equivalent classes to a pair of UML subclass/superclass relationships (Figure D.6).
{
checkonly domain owl class1:OWLClass {OWLEquivalentClass = class2 : OWLClass};
enforce domain uml uclass1:Class {superClass = class2 : Class{superClass = class1}};
when {
OClassToUClass(class1, uclass1);
OClassToUClass(class2, uclass2);
} // EquivalentClassToMutualGeneralization
```

D.4.5.2 全超类

OWL 有一个称为 owl:Thing 的全超类，充当对象属性的默认定义域与值域。供 UML 使用的可比模型库元素见附录 A 子条款 A.6 表 A.4，它是为在下面 QVT 映射中使用而创建的。

```
top relation UniversalSuperclass
{
owlcl : OWLClass;
checkonly domain owl ont : OWLOntology{};
enforce domain uml thing : Class(name = “Thing”, owningPackage = pack : Package,
_class = ucl : Class}; // _class is opposite metaproperty to superClass
when {
OntoToPackage(ont, pack);
owlcl = ont.owlUniverse; // will instantiate for each OWL object which is an OWL-
Class
ucl = pack.ownedMember; // will instantiate for each ownedMember which is a Class
SubclassToGeneralization(owlcl, ucl); // forces wait until subclasses structure has
been generated
ucl.superClass->isEmpty; // selects only those classes without superclasses
}
} //UniversalSuperclass
```

D.4.6 构造出来的类

OWL 允许通过并、交与差来构造类。OWL 还允许把类声明为不相交。并和交可以映射为子类关系，而不相交与差不被映射。

```
top relation IntersectionToUML
```

本体定义元模型（ODM），v1.1　325

===== [原文第 340 页] =====

```
// OWL intersection to subclass relationships
// Wil generate an instance of superClass for each instance of OWLintersectionOf
{
checkonly domain owl interclass : IntersectionClass{OWLintersectionOf = oclass : OWLClass,
ontology = ont : OWLOntology};
enforce domain uml usub:Class{superClass = uclass : Class, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
OClassToUClass(interclass, usub);
OClassToUClass(oclass, uclass);
}
} // IntersectionToUML
top relation UnionToUML
// OWL union to subclass relationships
// Wil generate an instance of _Class for each instance of OWLunionOf
{
checkonly domain owl unclass : UnionClass{OWLunionOf = oclass : OWLClass,
ontology = ont : OWLOntology};
enforce domain uml usuper:Class{_Class = uclass : Class, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
OClassToUClass(unclass, usuper);
OClassToUClass(oclass, uclass);
}
} // UnionToUML
```

D.4.7 数据范围

OWL 中的数据范围要么是字面量类型，要么是字面量枚举。字面量类型的映射是应用特定的，而枚举对应于 UML 中的枚举。

```
top relation EnumerationToEnumeration
{
checkonly domain owl edt:OWLDataRange{OWLoneOf = ol:RDFSLiteral{lexicalForm = v}};
enforce domain uml enum:Enumeration{ownedLiteral = ul : EnumerationLiteral};
where {
OWLLiteralToUMLLiteral(ol, ul); // Not supplied
OClassToUClass(edt, enum);
}
} // EnumerationToEnumeration
```

D.4.8 值域限制类

限制类 allValuesFrom、someValuesFrom 与 HasValue 定义了定义域的子类，指定属性在这些子类上具有受约束的取值。这里提供的映射使用匿名类，声明为属性定义域（若有）的子类，并在附着的注释中标明限制。hasValue 的映射只包含值为字面量的情形。

```
top relation AllValuesFromToClass
{
cn, pn : string;
up : UML:...:Kernel:Property;
checkonly domain owl avr : AllValuesFromRestriction{OWLallValuesFrom = oc : OWLClass,
```

326　本体定义元模型（ODM），v1.1

===== [原文第 341 页] =====

```
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“AllValuesFrom “ + cn + “ on “ pn)};
when {
OClassToUClass(avr, rcl);
OWLPropToUMLProp(op, up);
}
where {
cn = rcl.name;
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // AllValuesFromToClass
relation SubclassOfPropDomain
// Makes UML mapping of restriction class subclas of mapping of property domain, if any
{
checkonly domain owl op:Property{RDFSdomain = oc : OWLClass};
enforce domain uml uc:Class{superClass = uc};
when {
OClassToUclass(oc, uc);
}
} // SubclassOfPropDomain
top relation SomeValuesFromToClass
{
cn, pn : string;
up : UML::...::Kernel::Property;
checkonly domain owl svr : SomeValuesFromRestriction{OWLsomeValuesFrom = oc : OWLClass,
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“SomeValuesFrom “ + cn + “ on “ pn)};
when {
OClassToUClass(svr, rcl);
OWLPropToUMLProp(op, up);
}
where {
cn = rcl.name;
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // SomeValuesFromToClass
top relation HasValueToClass
// Only applies to case where value is a literal
{
v, pn : string;
up : UML:...:Kernel:Property;
checkonly domain owl hvr : HasValueRestriction{OWLhasValue = olit : RDFSLiteral{lexicalForm
= v},
OWLonProperty = op : RDFProperty};
enforce domain uml rcl : Class{comment = (“HasValue “ + v + “ on “ pn)};
when {
OClassToUClass(hvr, rcl);
OWLPropToUMLProp(op, up);
}
where {
```

本体定义元模型（ODM），v1.1　327

===== [原文第 342 页] =====

```
pn = up.name;
SubclassOfPropDomain(op, rcl);
}
} // HasValueToClass
```

D.4.9 OWL 中的属性

OWL 中的属性在概念上与 UML 中的属性和关联相似，但在细节上大不相同。映射尽可能遵循 14.3.6 给出的档案。

OWL 属性在下列情形下将映射为 UML 属性，即某个 Class 的 ownedAttribute：

- 它是数据属性。
- 它是没有逆且非逆函数性的对象属性。

OWL 属性在下列情形下将映射为 UML 二元关联：

- 它是带有逆的对象属性（包括对称属性）。此时该属性与其逆映射为该关联的两端。
- 它是逆函数性的。逆函数性属性生成其值域的一个划分。即使它没有逆，也必须映射为关联，因为相应的多重性必须施加在与逆函数性属性对应端相对的那一端上。

基数约束将映射为多重性，这包括函数性与逆函数性属性。

属性可以有多个类被声明为其定义域，也可以有多个类被声明为其值域。无论哪种情形，结果都是：

- 未声明类 —— owl:Thing
- 声明了一个类 —— 该类
- 声明了多个类 —— 所声明诸类的交。

D.4.9.1 属性到所属属性

```
top relation DTPropToAttribute
{
identifier, un : string;
checkonly domain owl dtp:OWLDataTypeProperty {uriRef = :UniformResourceIdentifier{name =
identifier},
RDFSrange = :TypedLiteral {datatypeURI = dt},
ontology = ont:OWLOntology};
enforce domain uml prop : Property{name =un, owningPackage = pack : Package, type = tp :
PrimitiveType};
when {
OntoToPackage(ont, pack);
LiteralToPrimitiveType(dt ,tp); // relates RDF literal types to UML primitive types
}
where {
URIRefToName(identifier, un);
}
} //DTPropToAttribute
```

328　本体定义元模型（ODM），v1.1
===== [原文第 343 页] =====

```
top relation ObjPropToAttribute
{
identifier, un : string;
checkonly domain owl op:OWLObjectProperty {uriRef = :UniformResourceIdentifier{name =
identifier},
ontology = ont:OWLOntology};
enforce domain uml prop : Property{name =un, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack);
op.inverseProperty->isEmpty; // no inverse
op.OWLinverseOf->isEmpty;
not op.oclIsTypeOf(SymmetricProperty); // not its own inverse
not op.oclIsTypeOf(InverseFunctional); // not inverse functional
}
where {
URIRefToName(identifier, un);
}
} //ObjPropToAttribute
top relation AddAttributeClass
// Property and domain already mapped. Add Class.
{
checkonly domain owl prop:Property{};
enforce domain uml upr:Property{class = cl : Class};
when {
ObjPropToAttribute(prop, upr) OR DTPropToAttribute(prop, upr);
PropDomain(prop, cl);
}
} //AddAttributeClass
top relation AddAttributeType;
// property and range already mapped. Add type.
{
checkonly domain owl prop:Property{};
enforce domain uml upr:Property{type = cl};
when {
ObjPropToAttribute(prop, upr);
PropRange(prop, cl);
}
} // AddAttributeType
```

D.4.9.2 属性到关联

```
top relation PropertyPairToAssociation
// Property and its inverse go to an association whose name is the concatenation of the prop-
erty names.
{
assocID : string;
pack1 : Package;
checkonly domain owl prop:Property{ontology = ont:OWLOntology,
OWLinverseOf = invp : Property{ontology = invont : OWLOntology}};
enforce domain uml assn : Association(memberEnd = ps : Sequence(Property) {p1, p2},
name = assocID, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack); // association will be in this package
```

本体定义元模型（ODM），v1.1　329

===== [原文第 344 页] =====

```
OntoToPackage(invont, pack1); // even though the inverse might be in another ontol-
ogy
invp.equivalentProperty->isEmpty; // no equivalent properties
invp.OWLEquivalentProperty->isEmpty;
}
where {
PropertyToAProperty(prop, p1);
PropertyToAProperty(invp, p2);
assocID = p1.name + p2.name; // Association name is concatenation of property names
}
} // PropertyPairToAssociation
top relation SymmetricPropToAssociation
// Symmetric property goes to an association both of whose member ends are the same property
{
assocID : string;
checkonly domain owl prop:SymmetricProperty{ontology = ont:OWLOntology};
enforce domain uml assn : Association{memberEnd = ps : Sequence(Property) {p1, p1},
name = assocID, owningPackage = pack : Package};
when {
OntoToPackage(ont, pack); // association will be in this package
}
where {
PropertyToAProperty(prop, p1);
assocID = p1.name;
}
} // SymmetricPropToAssociation
top relation InverseFunctToAssociation
// Inverse functional property with no inverse go to an association
{
checkonly domain owl prop:InverseFunctionalProperty{ontology = ont:OWLOntology};
enforce domain uml assoc:Association{memberEnd = ps : Sequence(Property){p1, p2},
name = assocID, owningPackage = pack : Package};
when {
prop.OWLinverseOf->isEmpty; // The inverse functional property has no inverse
declared
prop.inverseProprety->IsEmpty;
OntoToPackage(ont, pack); // association will be in this package
}
where {
PropertyToAProperty(prop, p1);
PropertyToOppProperty(prop, p2);
assocID = p1.name;
}
} //InverseFunctToAssociation
relation PropertyToAProperty
// OWL property to UML property in context of an association end
{
identifier, un : string;
checkonly domain owl prop:Property{uriRef = :UniformResourceIdentifier{name = identi-
fier}};
enforce domain uml uprop : Property{name = un};
where {
```

330　本体定义元模型（ODM），v1.1

===== [原文第 345 页] =====

```
URIRefToName(identifier, un);
}
} // PropertyToAProperty
relation PropertyToOppProperty
// OWL property to opposite UML property in context of an association end (for inverse func-
tional properties)
// This property has no corresponding OWL property, so can be fully specified.
{
identifier, un, onopp : string;
checkonly domain owl prop:Property{uriRef = :UniformResourceIdentifier{name = identi-
fier}};
enforce domain uml uprop : Property{name = unopp, lowerValue = ‘0’, upperValue = ‘1’};
where {
URIRefToName(identifier, un);
unopp = “opposite_” + un;
}
} // PropertyToAProperty
top relation AddTypeAssocEnd
// association already mapped. Add types to properties at association ends.
// The type of the association end property is the class corresponding to the range of the cor-
responding OWL property
{
checkonly domain owl prop:Property{};
enforce domain uml Assn:Association(memberEnd = upr : Property{type = ran : Class}};
when {
PropertyToAProperty(prop, upr);
PropRange(prop, ran);
}
} // AddTypeAssocEnd
relation OWLPropToUMLProp
// Returns the UML property corresponding to an OWL Property. The UML property has already
been created.
{
checkonly domain owl prop:Property{};
enforce domain uml uprop : Property{};
when {
DTPropToAttribute(prop, uprop) OR
ObjPropToAttribute(prop, uprop) OR
PropertyToAProperty(prop, uprop);
}
} // OWLPropToUMLProp
```

D.4.10 定义域、值域与属性类型

D.4.10.1 定义域

```
top relation PropDomain
{
checkonly domain owl prop:Property {};
enforce domain uml cl : Class{};
where {
DefaultDomain(prop, cl);
```

本体定义元模型（ODM），v1.1　331

===== [原文第 346 页] =====

```
SingleDomain(prop, cl);
MultDomain(prop, cl);
}
} // PropDomain
relation DefaultDomain
// Create default domain for property
{
checkonly domain owl prop:Property{ontology = ont : OWLOntology};
enforce domain uml usuper : Class{};
when {
prop.RDFSdomain->isEmpty; // no domains declared, so default
UniversalSuperclass(ont, usuper); // usuper has already been created for this ontol-
ogy
}
} // DefaultDomain
relation SingleDomain
// Find single domain for property
{
checkonly domain owl prop:Property{RDFSdomain = dom: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml domcl : Class{};
when {
prop.RDFSdomain->size() = 1; // only one domain declared
OClassToUClass(dom, domcl);
}
} // SingleDomain
relation MultDomain
// Find intersection of multiple domains for property as subclass called “DomainIntersection_”
+ name of property
// Assumed that the collection of domains of a property is the deductive closure of all sources
of domains, in particular a range of an inverseOf property
{
din : string;
obj : NamedElement;
checkonly domain owl prop:Property{RDFSdomain = dom: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml domintcl : Class{name = rin, superClass = domcl: Class,
owningPackage = pack :Package};
when {
prop.RDFSdomain->size() > 1; // if more than one domain declared
OClassToUClass(dom, domcl); // will be instantiated once for each class
OWLPropToUMLObj(prop, obj); // Need the property to be created so can get its name
OntoToPackage(ont, pack);
}
where {
din = “DomainIntersection_” + obj.name;
}
} // MultDomain
```

D.4.10.2 值域

```
top relation PropRange
```

332　本体定义元模型（ODM），v1.1

===== [原文第 347 页] =====

```
{
checkonly domain owl prop:Property {};
enforce domain uml cl : Class{};
where {
DefaultRange(prop, cl);
SingleRange(prop, cl);
MultRange(prop, cl);
}
} // PropRange
relation DefaultRange
// Create default range for property
{
checkonly domain owl prop:Property{ontology = ont : OWLOntology};
enforce domain uml usuper : Class{};
when {
prop.RDFSrange->isEmpty; // no ranges declared, so default
UniversalSuperclass(ont, usuper); // usuper has already been created for this ontol-
ogy
}
} // DefaultRange
relation SingleRange
// Find single range for property
{
checkonly domain owl prop:Property{RDFSrange = ran: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml rancl : Class{};
when {
prop.RDFSrange->size() = 1; // only one range declared
OClassToUClass(ran, rancl);
}
} // SingleRange
relation MultRange
// Find intersection of multiple ranges for property as subclass called “RangeIntersection_” +
name of property
// Assumed that the collection of ranges of a property is the deductive closure of all sources
of ranges, in particular a domain of an inverseOf property
{
rin : string;
obj : NamedElement;
checkonly domain owl prop:Property{RDFSrange = ran: OWLClass, ontology = ont : OWLOntol-
ogy};
enforce domain uml ranintcl : Class{name = rin, superClass = rancl: Class,
owningPackage = pack : Package};
when {
prop.RDFSrange->size() > 1; // if more than one range declared
OClassToUClass(ran, rancl); // will be instantiated once for each class
OWLPropToUMLObj(prop, obj); // Need the property to be created so can get its name
OntoToPackage(ont, pack);
}
where {
rin = “RangeIntersection_” + obj.name;
}
```

本体定义元模型（ODM），v1.1　333

===== [原文第 348 页] =====

```
} // MultRange
```

D.4.11 基数与多重性

```
top relation CardinalityToMultiplicitiy
{
checkonly domain owl oprop : Property{};
enforce domain uml uprop : Property{};
when {
OWLPropToUMLProp(oprop, uprop); // Delays until properties have been created
}
where {
if oprop.oclIsTypeOf(FunctionalProperty) {
FunctionalToUMult(oprop, uprop);
FunctionalInverseFunToULMult(oprop, uprop);
} } else if oprop.oclIsTypeOf(InverseFunctionalProperty){
InvFunctionalToUMult(oprop, uprop);
} else {
CardToULMult(oprop, uprop);
MaxCardToUMult(oprop, uprop);
MinCardToLMult(oprop, uprop);
}
AddUnlimitedMax(uprop);
AddZeroMin(uprop);
}
} // CardinalityToMultiplicitiy
relation CardToULMult
// max and min cardinality are the same
{
c : string;
checkonly domain owl oprop : Property{
propertyRestriction = :CardinalityRestriction{OWLCardinality = :TypedLiteral{lexi-
calForm = c}};
enforce domain uml uprop : Property{upperValue = c, lowerValue = c};
} //MaxMinCardToULMult
relation MaxCardToUMult
// max cardinality
{
u : string;
checkonly domain owl oprop : Property{
propertyRestriction = :MaxCardinalityRestriction{OWLmaxCardinality = :TypedLit-
eral{lexicalForm = u}}};
enforce domain uml uprop : Property{upperValue = u};
} //MaxCardToUMult
relation MinCardToLMult
// min cardinality
{
l : string;
checkonly domain owl oprop : Property{
propertyRestriction = :MinCardinalityRestriction{OWLminCardinality = :TypedLit-
eral{lexicalForm = l}}};
enforce domain uml uprop : Property{lowerValue = l};
```

334　本体定义元模型（ODM），v1.1

===== [原文第 349 页] =====

```
} //MinCardToLMult
relation FunctionalToUMult
// Functional property
{
checkonly domain owl oprop : FunctionalProperty{};
enforce domain uml uprop : Property{upperValue = “1”};
} //FunctionalToUMult
relation InvFunctionalToUMult
// If a inverse functional property has an inverse, the multiplicity goes on the inverse
{
checkonly domain owl ifprop : InverseFunctionalProperty{};
enforce domain uml opprop : Property{upperValue = ‘1’};
when {
ifprop.OWLinverseOf->exists(invprop : Property | PropertyToAProperty(invprop,
opprop))
or
ifprop.inverseProperty->exists(invprop : Property | PropertyToAProperty(invprop,
opprop))
}
} // InvFunctionalToUMult
relation AddUnlimitedMax
// Add unlimited max cardinalities to UML properties with no max cardinality
{
enforce domain uml prop:Property{upperValue = “*”};
when {
prop.upperValue->isEmpty;
}
} // AddUnlimitedMax
relation AddZeroMin
// Add zero min cardinalities to UML properties with no min cardinality
{
enforce domain uml prop:Property{lowerValue = “0”};
when {
prop.lowerValue->isEmpty;
}
} // AddZeroMin
```

D.4.12 子属性、等价属性

```
top relation SubpropertyToGeneralization
// a property generalizes by subsetting
{
checkonly domain owl prop: Property{RDFSsubPropertyOf = superprop : Property};
enforce domain uml uprop{subsettedProperty = superuprop : Property};
when {
OWLPropToUMLObj(prop, uprop);
OWLPropToUMLObj(superprop, superuprop);
}
} //SubpropertyToGeneralization
top relation EquivPropertyToGeneralizations
```

本体定义元模型（ODM），v1.1　335

===== [原文第 350 页] =====

```
// a Equivalent properties by mutual subsetting
{
checkonly domain owl prop: Property{OWLequivalentProperty = equivprop : Property};
enforce domain uml uprop : Property{subsettedProperty = equivuprop : Property{
subsettedProperty = uprop}};
when {
OWLPropToUMLObj(prop, uprop);
OWLPropToUMLObj(equivprop, equivuprop);
}
} //EquivPropertyToGeneralizations
```

D.4.13 注释属性到注释

OWL 拥有注释属性设施，包括若干内建注释属性，其定义域为 OWLUniverse，而 UML 只有 NamedElement 上的注释。注意，OWLversionInfo 是注释属性而非本体属性。还应注意，由于该映射不把个体映射到 UML，个体上的注释属性不被映射。

内建注释属性建模为元关联，而用户定义的注释属性是 OWLAnnotationProperty 的实例。

```
top relation VersionInfoToComment
{
v : string;
checkonly domain owl res :OWLUniverse{OWLversionInfo = :RDFSLiteral{lexicalForm = v}};
enforce domain uml ne :NamedElement{ownedComment = :Comment{body = (“Version “ + v)}};
when {
UniverseToNamedElement(res, ne);
}
} // VersionInfoToComment
relation UniverseToNamedElement
{
checkonly domain owl res :OWLUniverse{};
enforce domain uml ne :NamedElement{};
when {
OntoToPackate(res, ne) OR
OClassToUClass(res, ne) OR
OWLPropToUMLProp(res, ne);
}
} // UniverseToNamedElement
function StringFromURIRef(uriref : URIReference) : string
{
uriref.fragmentIdentifier.name->isEmpty then uriref.name
else uriref.name + “#” + uriref.fragmentIdentifier.name;
} // StringFromURIRef
top relation RDFSCommentToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFScomment = :RDFSLiteral{lexicalForm = com}};
enforce domain uml ne:NamedElement(comment = com);
when {
```

336　本体定义元模型（ODM），v1.1
===== [原文第 351 页] =====

```
UniverseToNamedElement(res, ne);
}
} // RDFSCommentToComment
top relation RDFSLabelToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSlabel = :RDFSLiteral{lexicalForm = com}};
enforce domain uml ne:NamedElement(comment = com);
when {
UniverseToNamedElement(res, ne);
}
} // RDFSLabelToComment
top relation SeeAlsoToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSseeAlso = sr : RDFSResource};
enforce domain uml ne:NamedElement(comment = com};
when {
UniverseToNamedElement(res, ne);
}
where {
if sr->oclIsTypeOf(RDFSLiteral) then com = sr.lexicalForm
else com = StringFromURIRef(sr.uriRef);
}
} // SeeAlsoToComment
top relation IsDefinedByToComment
{
com : string;
checkonly domain owl res:OWLUniverse{RDFSisDefinedBy = sr : RDFSResource};
enforce domain uml ne:NamedElement(comment = com};
when {
UniverseToNamedElement(res, ne);
}
where {
if sr->oclIsTypeOf(RDFSLiteral) then com = sr.lexicalForm
else com = StringFromURIRef(sr.uriRef);
}
} // IsDefinedByToComment
top relation AnnotationPropertyToComment
// Map instances of annotation properties to comments. Excludes built-in annotation proper-
ties.
{
propuribase, propfrag, note : string;
checkonly domain owl ap :OWLAnnotationProperty{uriRef = propuri:URIReference,
predicateStatement = :RDFStatement{
RDFsubject = res : OWLUniverse, RDFobject = obj : RDFSResource};
enforce domain uml ne:NamedElement{comment = (propname + “ “ + note)};
when {
UniverseToNamedElement(res, ne);
}
where {
```

本体定义元模型（ODM），v1.1　337

===== [原文第 352 页] =====

```
propname = StringFromURIRef(propuri);
if obj->oclIsTypeOf(RDFSLiteral) then note = obj.lexicalForm
else note = StringFromURIRef(obj.uriRef);
}
} // AnnotationPropertyToComment
} // transformation OWLUMLSource
```

D.5 OWL 有而 UML 没有

D.5.1 谓词定义语言

OWL 允许用 subClassOf 声明子类，或从用其他类给出的类定义中推断子类。它还允许把类定义为满足某限制表达式的个体集合。这些表达式可以是其他类的布尔组合（intersectionOf、unionOf、complementOf），或对属性施加的取值限制（要求给定属性具有特定取值——hasValue）。把 equivalentClass 属性应用于限制表达式，可以基于属性限制来定义类。

例如，类定义：

```
<owl:Class rdf:ID=”TexasThings”>
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource=”#locatedIn” />
<owl:allValuesFrom rdf:resource=”#TexasRegion” />
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

把类 TexasThings 定义为属性 locatedIn 之定义域的子类。这些个体恰好是这样一些个体：其 locatedIn 的值域处于 TexasRegion 类之中。给定我们已知某个体是 TexasThings 的实例，就可以推断它具有属性 locatedIn，且与之关联的 locatedIn 的所有取值都是 TexasRegion 的实例。反过来，若我们有一个体具有属性 locatedIn，且与该个体关联的 locatedIn 的所有取值都在 TexasRegion 中，我们就可以推断该个体是 TexasThings 的实例。

由于可以从个体的性质推断出它是某个给定类的成员，我们可以把复杂类与属性限制看作一种谓词定义语言。

UML 提供但并不强制使用谓词定义语言 OCL。注意，可以为 UML 构建一个涵摄推理器（subsumption reasoner）。但由于 UML 是强类型的，只有当模型库中提供了全超类时——而实践中这很少提供——它才能按 OWL 所要求的方式工作。

OCL 与 CL（公共逻辑）是与 ODM 相关的两种谓词定义语言。两者都比 OWL Full 的复杂类与属性限制表达式更具表达力。还有其他表达力各异的谓词定义语言，特定应用可能希望使用它们。

ODM 不强制任何特定的谓词定义语言，但会为启用应用所选谓词定义语言的包提供一个位置。特别地，ODM 包含一个 CL 的元模型。

（脚注 6：OWL Web 本体语言指南 http://www/w3/org/TR/2003/PR-owl-guide-20031215/ 第 3.4.1 节）

338　本体定义元模型（ODM），v1.1

===== [原文第 353 页] =====

D.5.2 名称

计算应用中一个常见的假设是：在一个命名空间内，同一个名称总是指称同一个对象，而不同名称总是指称不同对象（唯一名假设）。其结果是，给定一个名称集合，就可以数出名称的数目，并推断这些名称指称那样多个对象。

OWL 中的名称默认不满足唯一名假设。同一个名称总是指称同一个对象，但一个给定对象可以由多个不同名称指称。因此，数一个名称集合并不能保证推断出该集合指称那样多个对象。不过，名称在概念上是常量而非变量。

OWL 提供了约束名称的特性。可以声明唯一名假设适用于一组名称（allDifferent）。可以声明一个名称与另一个名称指称同一对象（sameAs）。可以声明一个名称与一组名称中任何名称所指称的对象都不同（differentFrom）。

可以声明两个类等价（equivalentClass），也可以声明两个属性等价（equivalentProperty）。等价的类具有相同的外延，等价的属性链接相同的对子。

尽管 UML 类可以定义为包含一个确定的名称集合，但 M0 层的名称并未被规定。用 UML 建模的应用经常使用默认采用唯一名假设的 SQL 之类的系统来实现，但这并不是强制的。UML 对 M0 层的名称没有任何约束。

特别地，允许用 UML 建模的应用在 M0 层使用存在量化的变量作为名称来实现。注意，UML 约束语言 OCL 使用变量，而 OWL 完全不支持变量。

D.6 UML 有而 OWL 没有

D.6.1 行为及相关特性

UML 允许规定行为特征，用以声明系统的能力与动态方面。OCL 可用于限制派生属性。UML 中可用来描述应用程序的设施包括：

- 操作（operation），描述方法的参数；
- 静态操作，为所有子类提供共享的实现；
- 接口类，为一组属性与操作规定接口，可由一个或多个类实现；
- 主动类，即每个实例都有独立执行控制线程的类。

ODM 略去了 UML 的这些特性。

D.6.2 复杂对象

UML 支持类之间"部分-整体"（part-of）关系的多种形态。一般而言，一个（部分的）类可以与多个（整体的）类建立部分-整体关系。其中一种形态（组合，composition）规定给定（部分）类的每个实例至多是一个整体的部分；另一种（聚合，aggregation）规定部分类的实例可以在整体类的实例之间共享。

本体定义元模型（ODM），v1.1　339

===== [原文第 354 页] =====

类中定义的组合结构规定类在运行时按照连接器进行协作的实例。它们用来展示内部类实例的有效组合，以及这些实例如何结合形成包含类的结构。这些图扩展了类图的能力：类图并不规定内部部分在包含类内部如何组织，也没有直接手段规定内部部分的接口如何与其环境交互。

端口（port）对内部实例如何组织进行建模。端口定义类与其环境之间、或类与其内容之间的交互点。它们允许把所需接口与提供接口分组为组件与外部世界进行的逻辑交互。协作（collaboration）为对连接器所扮演的角色建模提供构造。

尽管并不严格属于复杂对象特性集，特性模板（feature，参数化类）在参数化类为复杂类时最有用。例如，可以为电影定义一个多媒体对象类，并把它用作一组电影题材类的模板；或者用一个复杂对象给出聚变堆仪表测量的结果，作为包含不同目标实验结果的类的模板。

尽管人们认识到本体中需要建模部分拓扑关系的设施，而且 UML 在这一领域提供了某种能力，但就现阶段把具体的部分拓扑建模特性纳入 ODM 而言，对既有模型的范围与语义似乎尚无足够共识。

D.6.3 访问控制

UML 允许把属性指定为只读。它还允许类拥有公共与私有的元素。ODM 略去访问控制特性。

D.6.4 档案

UML 有一种称为档案（Profile）的设施，专业开发者可以通过定义构造型对建模语言做轻量级扩展，构造型定义元类的子类。这使开发者既可以把元类细分为若干种类，也可以重命名元类。

OWL DL 没有类似的设施。在 OWL Full 中，可以通过定义 owl:Class 或 rdf:Property 的子类达到同样效果，因为 OWL 是它自己的元语言。

档案化使得复用 UML 图形渲染约定、并利用 UML 图形编辑器及其他工具成为可能。构造型用于扩展基本符号的功能，从而减少用户必须记住的符号数量。虽然 OWL 没有标准的图形表示，但 ODM 为 RDF 与 OWL 提供的档案提供了这样一种表示。由于 OWL DL 不支持构造型等价物，且 OWL Full 中构造型的功能等价物是用户能力而非 UML 中的元建模者能力，从 UML 到 OWL 与从 OWL 到 UML 的映射均不考虑该特性。

340　本体定义元模型（ODM），v1.1

===== [原文第 355 页] =====

附录 E

映射——说明性、非规范性

在为 ODM 各种语言开发映射的过程中，团队得出结论：我们规定的映射在实践中无法成为规范性的。

例如，在 10.2.3 的讨论中，我们看到有两种不同的方式把 N 元关联从 UML 映射到 OWL，取决于以 OWL Full 还是 OWL DL 为目标。在 10.2.2 中我们注意到，OWL 有一个强制性的全超类（owl:Thing），它可以映射为 UML 中的全超类，但这有悖于 UML 建模的通常做法。一个具体项目可以分析 OWL 源模型中全局属性的用法，并选择在 UML 目标中声明若干更泛但并非全局的超类。

在 W3C 语义网最佳实践与部署工作组关于主题图映射的报告 [RDF/TM] 中，多处指出映射特定结构存在不同方式，且每种方式各有利弊。在任何具体项目中，都会权衡利弊做出设计决策，因此不同项目会以不同方式进行映射。

问题有若干种。第一种我们可以称为结构混同（structure conflation）：一个系统中的两个构造映射为另一个系统中的单一构造。在这种情形下，通用映射无法往返（round trip）。例如，UML 的二元关联与类值属性都映射为 OWL 属性。在主题图中，三种不同的标识符映射为 OWL 中的一种。但没有什么能阻止一个具体项目规定命名约定，从而在目标中留下"源是何种构造"的记录，并在后续开发中维持该约定。

第二种问题我们称之为结构损失（structure loss）：一个复杂构造被映射为一组更简单的构造。目标元模型中没有足够的信息，使通用映射能够把简单构造的集合映射回源元模型中的复杂构造。这里的例子是 UML 的 N 元关联与关联类，它们被映射为一个类和一组属性。在主题图中，Association 构造自身有类型，并拥有 N 个有类型的角色。该关联映射为一个类，有类型的角色映射为属性。一般而言，无法可靠地进行反向映射。但同样，没有什么能阻止一个具体项目使用命名约定或注释来保留对结构的记忆，并在后续维护中保持这些约定，从而能够反向映射。

或者，一个 TM 项目可以决定把自己限制在二元关联上，那样在该特定情形下就能把关联直接映射为属性。

第三种问题我们称之为陷门映射（trapdoor mapping）：源中某一种构造被映射为目标中某种一般结构的一种非常特定的安排。类比于密码学：加密函数把任何明文变成密文，但几乎没有密文能映射回明文。

在主题图中，这出现在把范围（scope）与变体名映射为 OWL 中以 TM URI 标识的特定属性之时。OWL 属性映射为带有以 OWL URI 命名的特定角色的 TM 关联。除非反向映射的源碰巧维持这些约定，否则不可能以合理的方式反转。

第四种问题源自我们所说的特性缺失（feature lack）：目标元模型缺少源中存在的特性。此时没有明显的通用方式来映射该特性。但在具体项目中，该特性可能以某种特定方式使用，从而通过命名约定映射到特定化的目标特性。相对于 UML 或主题图的 OWL 限制类即属此类。

本体定义元模型（ODM），v1.1　341

===== [原文第 356 页] =====

第五种问题我们称之为不相容的结构原则。各元模型的组织方式截然不同。UML 以类为中心组织，实例是从属对象。OWL 既有类又有个体，二者仅由一个全超类分型。在主题图中，Topic 实例既可以有类型也可以没有类型。但一个具体项目可能会在这些结构的使用上遵循特定纪律，从而得到否则不可行的映射。

不过，ODM 提供的映射在实践中是有用的。首先，它们展示了一组映射设计选择的可行性，提供了具体项目可以据以变动的基线。其次，它们把各元模型之间的细节关系清晰地带到前台。这些关系可以帮助理解某一目标语言的人理解其他语言。UML 与 ER 相似，但两者都与 RDFS/OWL 大不相同，而这三者又都与 TM 截然不同。CL 的功能远比其他任何语言强大。

因此，尽管规范性映射不可行，我们认为这里给出的映射具有很强的说明性价值。

342　本体定义元模型（ODM），v1.1
===== [原文第 357 页] =====

附录 F

业务命名法元模型与 ODM 的关系

来自 CWM 标准的业务命名法（Business Nomenclature，BN）元模型如图 F.1 所示。

[图：业务命名法元模型，图见原文档]

图 F.1 - 业务命名法元模型

该元模型经过了重绘并略作修改，以便在不丢失任何本质内容的情况下简化图面：

- 略去了派生属性
- 略去了以 Nomenclature 为源的各关联上的聚合记法
- 略去了基数约束
- 略去了 Model Element 元类
- 略去了由 element/relatedelement 派生的 Concept 与 Term 处的两个关联

在本说明中，我们展示 BN 可以舒适地以 M1 模型（代替其原生的 M2 模型）表示，并表示在三个关键的 ODM 元模型中：UML、OWL 与主题图。

只需重新解释该图，我们就可以把 BN 展示为一个 UML 模型。

- 以矩形表示的词项（当两个矩形相连时指上方的矩形）原生的 MOF 类。要把 BN 看作 UML 模型，我们把这些矩形解释为 UML 的类。
- 以不加修饰的线的端点附着的词项，是成对的 MOF 关联及其反向关联的名称。在 UML 解释中，它们被解释为 UML 关联及其反向关联。
- 在相连的两个矩形中下方矩形里表示的词项，是 MOF 属性的名称。在 UML 解释中，它们被解释为 UML 属性。

本体定义元模型（ODM），v1.1　343

===== [原文第 358 页] =====

以箭头终止的线系表示 MOF 子类关系，无箭头一端的 MOF 类是有箭头一端 MOF 类的子类。在 UML 解释中，该线系表示 UML 子类关系。

类似地，MOF 基数约束（图中未显示）会被解释为 UML 基数约束。

现在我们想把 BN 看作一个 OWL 模型。注意，OWL 没有原生的图形记法。不过，第 16 章给出的从 UML 到 OWL 的映射使我们可以把该 MOF 图解释为一个 OWL 本体的可视化：

- UML 类是 OWL 类。
- UML 关联是成对的 OWL 对象属性及其逆。
- UML 属性是 OWL 数据属性。
- UML 子类是 RDFsubclassOf MOF 关联的 M1 实例。
- UML 基数约束是 OWL 基数限制。

有了这些解释，图 F.1 就是一个 OWL 模型的可视化。

以类似的方式，按照第 17 章"主题图到 OWL 的映射"中的映射，BN 元模型可以解释为一个主题图：

- OWL 类是主题（Topic）。
- OWL 对象属性是作为关联类型主题的 TM 主题。端点的名称被解释为作为关联角色类型主题的 TM 主题。
- OWL 数据属性是作为出现项类型主题的 TM 主题。
- OWL 子类是 TM Association 的 M1 实例，该实例与 Topic 的 M1 实例 'supertype-subtype' 一起参与 TM 的 type 元关联，其中 Topic 的 M1 实例分别扮演超类型与子类型角色。
- OWL 基数约束不被映射，因为 TM 不支持可比特性。

有了这些解释，图 F.1 就是一个主题图的可视化。

BN 在各系统中的一个实例是：

- 图 F.1 中 MOF 元模型的一个 M1 实例大概是 INSPEC 叙词表之类。所有元类都填充有具体字符串，表示该叙词表的词汇元素与组织它的高层构造。
- 该 UML 模型的一个 M0 实例将完全是同一回事，只是使用 UML 实例模型而非 MOF 实例模型。
- INSPEC 叙词表是一个 OWL 本体，即 BN 的 M1 模型实例，其 M0 总体由个体与陈述构成。
- INSPEC 叙词表是一个主题图，即由关联实例链接起来的主题实例的集合。（主题图元模型是 M2 与 M1 层构造的混合体，因此某些主题实例是 M1 的，另一些是 M0 的。）

最后，BN 的 M1 实例与等价 UML 模型的 M0 实例相同这一事实提示：与其在 MOF 的 M2 层，不如在 UML 的 M1 层为 BN 建模更为合适。当不存在其实例模型的 M1 实例时，ODM 各元模型的 M1 实例可以保持为空。BN 没有自己的实例模型，而是依赖 MOF 实例模型，亦即其他元模型的实例模型。

344　本体定义元模型（ODM），v1.1

===== [原文第 359 页] =====

ODM 能为其他系统的建模策略投去光亮，这一事实提示了 ODM 组件的又一种用途。特别地，组件"公共逻辑"拥有可靠的模型论，因此 CL 可用来为其他模型奠基，例如 SBVR（业务词汇与业务规则语义，Semantics of Business Vocabulary and Business Rules）或 PRR（产生式规则表示，Production Rule Representation）。

本体定义元模型（ODM），v1.1　345

===== [原文第 360 页] =====

346　本体定义元模型（ODM），v1.1

===== [原文第 361 页] =====

附录 G

MOF QVT：简要教程

G.1 总则

映射以最终采纳规范版本的 MOF 查询/视图/变换（Query / Views / Transformations）[MOF QVT] 表达。由于该规范非常新，我们在此给出 QVT 关系语言的一些要点，或许对读者有所帮助。更细节的要点以注释形式包含在各个映射条款中出现之处。

G.2 QVT 概要

一个变换表示为一个 Relation 语句，它有四个部分。其中两个部分，checkonly 与 when 子句，描述被变换模型中对象的模式。这些模式的元素由变量命名。如果模型中存在满足该模式的对象集合，则处于由变量命名的位置上的元素就实例化这些变量。如果这样的集合不止一个，变量就被多次实例化，每个集合一次。

另外两个部分，enforce 与 where 子句，执行变换。enforce 子句以与 checkonly 子句相同的方式描述一个模式，但当所描述的模式在模型中不存在时，就向模型添加足够的对象来满足该模式。where 子句通过调用其他 relation 指明必须执行的后续变换。变换对变量的每一组实例化执行一次。

when 子句包含被当作谓词处理的 relation 调用：若被调用 relation 的 checkonly 与 when 子句中的谓词得到满足，且其 where 子句所调用的各 relation 的 enforce 子句发现待构造的模式已经存在，则返回真。when 子句不做任何工作。when 子句还可以包含 OCL 表达式，这些表达式同样可以实例化变量。在 when 子句中，各谓词用分号或 "or" 连接，分号解释为合取，"or" 解释为析取。在求析取的值时，使析取为真的每个变量实例化都被相继生成。

可以使用 OCL 函数。

QVT 中有两种变量：原生 QVT 变量与 OCL 语句迭代器中出现的变量。原生 QVT 变量的作用域是它们出现的 relation。所有变量都必须声明类型，但声明可以出现在 checkonly 或 enforce 子句中，也可以通过专门的声明给出。变量不能在 relation 调用中声明。OCL 迭代器变量的作用域与 OCL 中一样，即限于其出现的子表达式。但包含 OCL 变量的 QVT relation 调用可以出现在迭代器的体内。

relation 以两种不同方式执行。顶层 relation（top relation）由系统执行。非顶层的 relation 通过在 where 子句中被调用而执行。两种 relation 都可以在 when 子句中被调用。checkonly 与 when 子句中的守卫模式控制顶层 relation 的求值次序。

relation 被调用时，其参数像普通过程调用一样传递。在 checkonly 与 where 子句的 domain 中声明的变量被视为形参，与调用序列中的变量按顺序对应。对象一经创建，其类型即固定。对象可以匹配指定其超类型的模式，但不能匹配指定其子类型的模式。因此，对象必须以其适用的最特定类型创建。在超类型中规定的对象属性可以由 where 子句中的 relation 添加，因此 MOF 常见的抽象类模型架构得到支持。注意，子类关系必须在 MOF 模型中直接声明。QVT 不识别相互重叠的子类。

本体定义元模型（ODM），v1.1　347

===== [原文第 362 页] =====

当模型元素 (A) 依赖另一模型元素 (B)（在成员端处有最小多重性大于 0 的关联）时，可以把映射 B 的 relation 放在映射 A 的 relation 的 when 子句中，使 A 的映射推迟到 B 的映射之后。

当模型元素 (B) 从属于另一模型元素 (A) 时，把映射 B 的 relation 放在映射 A 的 relation 的 where 子句中，使 B 在 A 之后映射。从属的模型元素 B 是 A 的一部分，离开 A 便几乎没有意义。B 常常会有一个包含 A 的标识符在内的标识符。但把一个元素视为从属于另一个元素是一项设计抉择，并没有绝对的标准。

G.3 存储库问题

QVT 中的映射涉及寻找模式的实例。因此，重要的是知道：为 QVT 模式匹配引擎服务的存储库必须能访问各 ODM 模型实例的哪些实例总体。同样的考虑也适用于存储库可能被要求执行的任何推理过程。

五个元模型中有四个拥有打包构造。在 UML 中，打包构造称为 Package；在 OWL 中称为 OWLOntology；在主题图中称为主题图；在公共逻辑中称为 Module。在这些元模型中，结构声明与约束的作用域受包含它们的打包构造、以及可能被导入其中的打包构造内容的限定。

而 RDFS 没有有边界的打包构造。RDFS 元素是 Statement 的实例，Statement 被分组为 Graph，Graph 可以有名字也可以没有。但 Graph 的实例并不必然具有任何语义相关性，特别地，它并不必然限定结构声明的作用域。

RDFS 的 Graph 元类与 OWL 的 OWLOntology 元类之间存在某种关系。所有 OWL 声明都等价于 RDF 语句，因此 OWL 声明涉及 RDF Graph。然而，给定的 RDF Graph 实例可以包含可能若干个本体的（部分），而给定的本体其部分可以分布在可能若干个 RDF Graph 中。

因此，在使用 QVT 执行映射或执行任何推理任务时，存储库必须能访问相关的打包结构内容及被导入结构的内容。模式计算与其他推理计算在范围上限于相关打包结构的内容。然而，在 RDFS 的情形下，应用负责使相关 RDF Graph 可被存储库可能被要求执行的任何推理机制访问。指明相关 Graph 的机制在 ODM 的范围之外。

存储库过程可访问的模型实例的实例总体与 MOF 的可导航性概念之间也有关系。存储库中的进程可以经由任何属性从一个对象链接到另一个对象，无论该属性是否被指定为可导航。把属性指定为可导航，是对存储库设计者的指示：要通过例如提供索引使利用该属性查找链接变得容易。使用非可导航属性虽然合法，但不受鼓励，理由是它不一定得到高效支持。

例如，在 UML 中没有规定把 Package 实例链接到可能导入它的包的属性。这反映了如下事实：一个包并不必然知道哪个其他包可能导入它。然而，若已知存储库包含所有相关包的内容，则相对于存储库的内容，可以找到导入给定包的所有包。

348　本体定义元模型（ODM），v1.1
