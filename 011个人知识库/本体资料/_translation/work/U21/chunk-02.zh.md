# OMG 本体定义元模型规范（ODM）

> 原文：OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf ｜ 来源：对象管理组（OMG），www.omg.org ｜ 原文页数：362 页 ｜ 本卷：chunk-02（原文第 72–144 页）

===== [原文第 72 页] =====

58　本体定义元模型（ODM），v1.1

===== [原文第 73 页] =====

11 OWL 元模型
11.1 概述
万维网本体语言（Web Ontology Language，OWL）是一种用于在万维网上发布和共享本体的语义标记语言。早期的知识表示语言虽然已被用于为特定用户社区（尤其是在科学领域以及公司专属的电子商务应用中）开发工具和本体，但它们在定义时并未考虑与万维网的总体体系结构以及语义网（Semantic Web）的体系结构相兼容。
OWL 同时使用 URI 进行命名，并使用 RDF 提供的 Web 描述框架，为本体增添以下能力：
- 跨多个系统分布的能力
- 对 Web 需求的可伸缩性
- 与可访问性和国际化方面的 Web 标准相兼容
- 开放性与可扩展性
OWL 构建在 RDF 与 RDF Schema 之上，扩充了用于描述属性和类的 RDFS 词汇表：其中包括类之间的关系（如不相交性）、基数（如"恰好一个"）、相等性、更丰富的属性类型刻画、属性特性（如对称性）以及枚举类等。
OWL 元模型是一个符合 MOF2 的元模型，允许用户使用 OWL 的术语集及其底层模型论语义来规约本体 [OWL S&AS]。OWL 元模型扩展了本文为 RDFBase、RDFS（RDF Schema）和 RDFWeb 定义的元模型集合。
OWL 提供了三种表达力递增的子语言，面向特定的用户社区与实现者社区：
- OWL Lite——主要支持那些只需要分类层次结构和简单约束的用户。
- OWL DL——支持那些希望在保持推理系统的计算完备性与可判定性的同时获得最大表达能力的用户。
- OWL Full——面向那些希望获得最大表达能力与 RDF 语法自由、且不需要计算保证的用户。
基于第 7 章"使用场景与目标"中所述使用场景导出的需求，ODM 被设计为既支持使用 OWL DL、也支持使用 OWL Full 进行本体开发，这二者基本上共享相同的抽象语法构造，主要在约束方面有所差异。我们没有明确覆盖 OWL Lite，但基础 OWL 包与 OWL DL 包中提供了全部构造以及许多相关约束。有意支持 OWL Lite 的厂商只需按需使用基础包中的相关构造，并收紧 OWL DL 包中的约束即可。
11.1.1 OWL 元模型的组织结构
主包 OWLBase 包含 OWL DL 与 OWL Full 共有的元模型构造——对应于万维网本体语言的抽象语法元素。两个额外的子包包含区分这两种方言（OWLDL 与 OWLFull）所需的约束。从合规性

本体定义元模型（ODM），v1.1　59

===== [原文第 74 页] =====

的角度来看，厂商可以选择支持主包以及两个下级包中的任意一个或两者，从而完整覆盖 OWL 的任意一种或两种方言。OWL 元模型的包结构及其对 RDF 元模型的依赖关系如图 11.1 所示。
[图：OWL 元模型包结构，图见原文档]
图 11.1 - OWL 元模型包结构
60　本体定义元模型（ODM），v1.1

===== [原文第 75 页] =====

11.1.2 设计考量
11.1.2.1 命名
与 RDF 元模型中的做法一致，前缀被用于命名分别直接表示 OWL 类和 OWL 属性的 MOF 类与 MOF 属性。例如，OWLClass 表示 owl:Class，OWLimports 表示 owl:imports。Individual（个体）没有前缀，它表示在 OWL 的 RDF/XML 序列化中未被显式定义的事物。这一约定的例外包括 OWLUniverse 与 OWLStatement，它们是为厂商将 RDF 图和/或 RDF 语句映射到 OWL、映射到其他元模型等用途而引入的。
11.2 OWLBase 包——OWL 本体
如图 11.2 所示，一个 OWL 本体由以 RDF 图和三元组来定义的事实、公理与注释的集合构成。ontologyID（即本体凭借其资源身份所具有的 URI 引用形式）使我们能够就某一特定本体作出陈述——包括诸如该特定本体与其他本体之间的关系、版本信息等注释。
[图：本体图，图见原文档]
图 11.2 - 本体图
11.2.1 OWLOntology
描述
一个 OWL 本体包含一个由注释、公理和事实构成的序列。OWL 本体上的注释可用于记录作者身份以及与本体相关联的其他信息，包括对其他本体的导入（imports）引用。OWLOntology 的主要内容承载于其公理与事实之中，它们提供关于本体中类、属性和个体的信息。

本体定义元模型（ODM），v1.1　61

===== [原文第 76 页] =====

在抽象语法中，本体名称用于承载与在 Web 上发布本体相关联的含义。其意图是：抽象语法中本体的名称就是可以找到该本体的 URI，尽管这并不属于 OWL 形式含义的一部分。导入注释实际上是指示检索某个 Web 文档并将其视为一个 OWL 本体的指令。
属性
无。
关联
- currentOntology: OWLOntology [0..*]，位于关联 BackwardCompatibleWith 中——将一个本体链接到零个或多个与其具有向后兼容关系的其他本体。
- OWLbackwardCompatibleWith: OWLOntology [0..*]，位于关联 BackwardCompatibleWith 中——将一个本体链接到零个或多个与其具有向后兼容关系的其他本体。
- importingOntology: OWLOntology [0..*]，位于关联 Imports 中——将一个本体链接到它导入的零个或多个其他本体。
- OWLimports: OWLOntology [0..*]，位于关联 Imports 中——将一个本体链接到它导入的零个或多个其他本体。
- incompatibleOntology: OWLOntology [0..*]，位于关联 IncompatibleWith 中——将一个本体链接到零个或多个与其不兼容的其他本体（通常用于表明某一本体的较新版本相对于先前版本引入了破坏性变更）。
- OWLincompatibleWith: OWLOntology [0..*]，位于关联 IncompatibleWith 中——将一个本体链接到零个或多个与其不兼容的其他本体。
- newerOntology: OWLOntology [0..*]，位于关联 PriorVersion 中——将一个本体链接到零个或多个作为当前本体较早版本的其他本体。
- OWLpriorVersion: OWLOntology [0..*]，位于关联 PriorVersion 中——将一个本体链接到零个或多个作为当前本体较早版本的其他本体。
- OWLversionInfo: RDFSLiteral [0..*]，位于关联 VersionInfo 中——将一个本体链接到一个提供版本信息的注释。
- triple: Triple [1..*]，位于关联 TripleForOntology 中——将一个本体链接到它包含的一个或多个三元组。
- Specialize Class RDFSResource
约束
无。
语义
OWL 本体的语义在 [OWL S&AS] 中描述。
一个 owl:imports 语句引用另一个包含定义的 OWL 本体，该本体的含义被视为导入方本体含义的一部分。每个引用由一个 URI 构成，指明从何处导入该本体。在语法上，owl:imports 是一个以类 owl:Ontology 作为其定义域和值域的属性。

62　本体定义元模型（ODM），v1.1

===== [原文第 77 页] =====

owl:imports 语句是传递的，即：如果本体 A 导入 B，而 B 又导入 C，则 A 同时导入 B 和 C。将一个本体导入其自身被视为空操作，因此，如果本体 A 导入 B 且 B 导入 A，则二者被视为等价。
一个 owl:versionInfo 语句通常以一个给出本版本相关信息的字符串作为其宾语，例如 RCS/CVS 关键字。除 RDF(S) 模型论所赋予的含义之外，该语句对本体的逻辑含义没有其他贡献。尽管这一属性通常用于对本体作出陈述，但它可以应用于任何 OWL 构造。
一个 owl:priorVersion 语句包含对另一个本体的引用。它将所指定的本体标识为包含它的本体的一个先前版本。除 RDF(S) 模型论所赋予的含义之外，这在模型论语义中没有含义。不过，软件可以利用它按版本组织本体。
一个 owl:backwardCompatibleWith 语句包含对另一个本体的引用。它将所指定的本体标识为包含它的本体的一个先前版本，并进一步表明二者向后兼容。特别地，这表明先前版本中的所有标识符在新版本中具有相同的预期解释。因此，这是向文档作者发出的一个提示：他们可以放心地修改其文档以转而采用新版本（只需更新命名空间声明和 owl:imports 语句，使其指向新版本的 URL）。如果两个版本之间未声明 owl:backwardCompatibleWith，则不应假定二者兼容。
一个 owl:incompatibleWith 语句包含对另一个本体的引用。它表明包含它的本体是所引用本体的一个较新版本，但与后者不向后兼容。本质上，它是供那些希望明确声明"文档若不先检查是否需要相应变更，就不能升级使用新版本"的本体作者使用的。
11.2.2 RDFSLiteral（增补定义）
关联
- dataRange: OWLDataRange [0..*]，位于关联 ElementsForDataRange 中——将枚举清单中的一个或多个字面量链接到零个或多个 OWL DataRange。
- ontology: OWLOntology [1]，位于关联 VersionInfo 中——将一个 owl:versionInfo 注释链接到它所描述的本体。
- restrictionClass: HasValueRestriction [0..*]，位于关联 HasLiteralValue 中——可选地将一个字面量链接到一个取值（has value）属性限制。
11.3 OWLBase 包——类表达式
正如 [OWL Reference] 所述，类提供了一种将具有相似特征的资源编组的抽象机制。与 RDF 类一样，每个 OWL 类都可以与一个个体集合相关联，该集合称为类外延（class extension）。类外延中的个体称为该类的实例。类具有一个内涵意义（即其底层概念），它与类外延相关联但并不等同。因此，两个类可能具有相同的类外延，却仍是不同的类。OWL 类通过"类表达式"（class expression）来描述，类表达式可以组合成"类公理"（class axiom）。
如图 11.3 所示，类表达式描述一个 OWL 类：或者通过类名，或者通过规约一个未命名匿名类的类外延。OWL 区分六种类表达式：
1. 类标识符（一个 IRI）
2. 个体的穷举枚举

本体定义元模型（ODM），v1.1　63

===== [原文第 78 页] =====

3. 属性限制
4. 类表达式的交
5. 类表达式的并
6. 类表达式的补
第一种类型较为特殊，它通过类名（在语法上表示为一个 URI 引用）来描述一个类。其余五种类表达式则通过对类外延施加约束来描述一个匿名类。
[图：OWL 类表达式图，图见原文档]
图 11.3 - OWL 类表达式图
如图 11.4 所示，OWL 属性限制描述的是一类特殊的类表达式，它们可能是、也可能不是匿名类，由所有满足该限制的个体构成。
OWL 区分两种属性限制：取值约束（value constraint）与基数约束（cardinality constraint）。OWL 取值约束用于在某属性应用于特定类表达式时约束该属性的值域，这不同于 rdfs:range 属性的概念（后者本质上是全局性的，适用于该属性被使用的所有情形）。OWL 基数约束类似于 UML 的多重性，用于约束一个属性可拥有的值的个数，同样是在其所应用的特定类表达式的语境之下。
描述逻辑中使用的三种高级类构造子可以视为表示作用于类上的 AND、OR 与 NOT 运算符。相应的运算符具有标准的集合运算符名称：交（intersection）、并（union）与补（complement）。这些语言构造还具有一个共同特征：它们可以包含嵌套的类表达式，数量为一个（补）或多个（并、交）。

64　本体定义元模型（ODM），v1.1

===== [原文第 79 页] =====

11.3.1 ClassExpression
描述
类表达式描述一个 OWL 类：或者通过类名，或者通过规约一个未命名匿名类的类外延。
属性
无。
关联
- complementClass: ComplementClass [0..*]，位于关联 ComplementClassForComplement 中——将一个类链接到另一个被定义为其集合补的类。
- disjointClass: OWLClass [0..*]，位于关联 DisjointWith 中——将一个类链接到零个或多个与之不相交的类。
- OWLdisjointWith: OWLClass [0..*]，位于关联 DisjointWith 中——将一个类链接到零个或多个与之不相交的类。
- equivalentClass: OWLClass [0..*]，位于关联 EquivalentClass 中——将一个类链接到零个或多个被认为与其等价的类。
- OWLequivalentClass: OWLClass [0..*]，位于关联 EquivalentClass 中——将一个类链接到零个或多个被认为与其等价的类。
- intersectionClass: IntersectionClass [0..*]，位于关联 IntersectionClassForIntersection 中——将一个类链接到它所参与的零个或多个交。
- restrictionClass: AllValuesFromRestriction [0..*]，位于关联 AllValuesFromClass 中——将一个类链接到一个 owl:allValuesFrom 限制，该类为这个限制提供值域（即取值集合）。
- restrictionClass: SomeValuesFromRestriction [0..*]，位于关联 SomeValuesFromClass 中——将一个类链接到一个 owl:someValuesFrom 限制，该类为这个限制提供值域（即取值集合）。
- unionClass: UnionClass [0..*]，位于关联 UnionClassForUnion 中——将一个类链接到它所参与的零个或多个并。
- Specialize Class RDFSClass
约束
除 OWLClass 之外，ClassExpression 必须是匿名的：具体而言，属性 IRIForResource 必须为空。
语义
更多语义见形式化的 [OWL S&AS]。

本体定义元模型（ODM），v1.1　65

===== [原文第 80 页] =====

11.3.2 ComplementClass
描述
一个 owl:complementOf 语句描述这样一个类：其类外延恰好包含那些不属于作为该语句宾语的类表达式的类外延的个体。它类似于逻辑否定：该类外延由那些不是补类的类外延成员的个体构成。
属性
无。
关联
- OWLcomplementOf: ClassExpression [1]，位于关联 ComplementClassForComplement 中——将一个类链接到它的集合补。
- Specialize Class ClassExpression
约束
无。
语义
更多语义见形式化的 [OWL S&AS]。
11.3.3 EnumeratedClass
描述
"枚举"类型的类表达式用 owl:oneOf 属性定义。这一 OWL 内置属性的值必须是一个由作为该类实例的个体构成的清单。这使我们能够通过穷举一个类的实例来描述该类。用 owl:oneOf 描述的类的类外延恰好包含所枚举的个体，不多也不少。个体清单通常借助 RDF 构造 rdf:parseType="Collection" 来表示，该构造为写下一组清单元素提供了便利的简写形式。
属性
无。
关联
- OWLoneOf: Individual [0..*]，位于关联 EnumeratedClassForIndividual 中——将一个类链接到由其实例个体构成的清单。
- Specialize Class ClassExpression
约束
[1] 所指定的个体集合构成类外延的完整定义。

66　本体定义元模型（ODM），v1.1

===== [原文第 81 页] =====

语义
请注意，使用枚举即预设类外延是完整的。此外，枚举类的元素未必唯一，且不适用唯一名假设（unique names assumption）。
11.3.4 Individual
描述
个体用个体公理（也称"事实"）定义。OWL 支持两种类型的事实：(1) 关于个体类成员资格和属性值的事实；(2) 关于个体同一性的事实。许多事实是定义个体的类成员资格和个体的属性值的语句；它们也可以引用匿名个体。
属性
无。
关联
- allDifferent: OWLAllDifferent [0..*]，位于关联 DistinctIndividuals 中——将一个个体链接到它作为其成员的一个惯用类 OWLAllDifferent，表明它与该类的其他成员两两不相交（彼此不同）。
- enumeratedClass: EnumeratedClass [0..*]，位于关联 IndividualForEnumeratedClass 中——将一个个体链接到零个或多个以其为成员的枚举类。
- differentIndividual: Individual [0..*]，位于关联 DifferentIndividual 中——将一个个体链接到另一个与之不同（两两不相交）的个体。
- OWLdifferentFrom: Individual [0..*]，位于关联 DifferentIndividual 中——将一个个体链接到另一个与之不同（两两不相交）的个体。
- sameIndividual: Individual [0..*]，位于关联 SameIndividual 中——将一个个体链接到另一个与之相等（相同）的个体。
- OWLsameAs: Individual [0..*]，位于关联 SameIndividual 中——将一个个体链接到另一个与之相等（相同）的个体。
- restrictionClass: HasValueRestriction [0..*]，位于关联 HasIndividualValue 中——将一个个体链接到一个以它作为取值的限制类。
- Specialize Class RDFSResource
约束
无附加约束。
语义
请注意，OWL 中的个体具有一个"默认类型"（即 owl:Thing），并且可以有零个或多个显式"类型"（即除 owl:Thing 之外，还可以是零个或多个类的成员）。这意味着，人们可以在 OWL 本体中断言一个个体存在，而不必对其类成员资格、它可能具有的其他属性或这些属性的取值作任何陈述。这与更为传统的 UML 建模不同，这种做法在本体开发中很常见。OWL 还支持多重继承。更多语义见形式化的 [OWL S&AS]。

本体定义元模型（ODM），v1.1　67
===== [原文第 82 页] =====

11.3.5 OWLClass
描述
OWLClass 是一个作为命名资源的类。
属性
- isDeprecated: Boolean [0..1]——表明该类表达式的使用已被弃用。
关联
- Specialize Class ClassExpression
约束
无附加约束。
语义
无附加语义。
11.3.6 IntersectionClass
描述
owl:intersectionOf 属性将一个类链接到一个类表达式清单。一个 owl:intersectionOf 语句描述这样一个类：其类外延恰好包含那些是清单中所有类表达式的类外延成员的个体。
属性
无。
关联
- OWLintersectionOf: ClassExpression [2..*]，位于关联 IntersectionClassForIntersection 中——将一个交类链接到参与该交的各个类。
- Specialize Class ClassExpression
约束
无附加约束。
语义
owl:intersectionOf 可视为类似于逻辑合取。
11.3.7 UnionClass
描述
owl:unionOf 属性将一个类链接到一个类表达式清单。一个 owl:unionOf 语句描述一个匿名类：其类外延包含那些至少出现在清单中某一个类表达式的类外延中的个体。

68　本体定义元模型（ODM），v1.1

===== [原文第 83 页] =====

属性
无。
关联
- OWLunionOf: ClassExpression [2..*]，位于关联 UnionClassForUnion 中——将一个并类链接到参与该并的各个类表达式。
- Specialize class ClassExpression
约束
无附加约束。
语义
owl:unionOf 类似于逻辑析取。
11.3.8 限制
OWL 限制图如下所示。

本体定义元模型（ODM），v1.1　69

===== [原文第 84 页] =====

[图：OWL 限制图，图见原文档]
图 11.4 - OWL 限制图
70　本体定义元模型（ODM），v1.1

===== [原文第 85 页] =====

11.3.8.1 OWLRestriction
描述
类 owl:Restriction 被定义为 owl:Class 的一个子类。一个限制类应当恰好有一个使用 owl:onProperty 属性将该限制链接到某一特定属性的三元组。该限制类还应当恰好有一个三元组，表示对所讨论属性的取值约束或基数约束，例如该属性的基数恰好为 1。该限制还可以可选地拥有一个三元组，将受限属性的取值限定为具有某一指定类的个体。
属性限制既可应用于数据属性（其值为数据字面量的属性），也可应用于对象属性（其值为个体的属性）。
属性
无。
关联
- OWLonProperty: RDFProperty [1]，位于关联 RestrictionOnProperty 中——将一个 OWL 限制类链接到约束它的属性。
- Specialize Class ClassExpression
约束
[1] 一个限制类必须恰好有一个数目约束或取值约束。
语义
更多语义见形式化的 [OWL S&AS]。
11.3.8.2 CardinalityRestriction
描述
该抽象类表示所有基数限制共有的性质。
属性
- cardinality: UnlimitedNatural [1]——表示用于该限制的基数。其解释因具体基数限制种类的不同而由各子类分别给出。
关联
- qualifiedByClass: ClassExpression [0..1]——表示按类成员资格对该限制所作的可选限定——若不为空，则该属性不仅必须满足基数要求，还必须满足类成员资格要求。
- Specialize Class OWLRestriction
约束
无附加约束。
语义
无附加语义。

本体定义元模型（ODM），v1.1　71

===== [原文第 86 页] =====

11.3.8.3 ExactCardinalityRestriction
描述
基数约束 owl:cardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值域的数据值。包含 owl:cardinality 约束的限制描述了一个由所有就所讨论属性而言恰好拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。
11.3.8.4 MaxCardinalityRestriction
描述
基数约束 owl:maxCardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值空间的数值。包含 owl:maxCardinality 约束的限制描述了一个由所有就所讨论属性而言至多拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。

72　本体定义元模型（ODM），v1.1

===== [原文第 87 页] =====

11.3.8.5 MinCardinalityRestriction
描述
基数约束 owl:minCardinality 是一个 OWL 内置属性，它将一个限制类链接到一个属于 XML Schema 数据类型 xsd:nonNegativeInteger 的值空间的数值。包含 owl:minCardinality 约束的限制描述了一个由所有就所讨论属性而言至少拥有 N 个语义上不同的值（个体或数据值）的个体构成的类，其中 N 即该基数约束的值。在语法上，该基数约束表示为一个带有相应 rdf:datatype 属性的 RDF 属性元素。
属性
无。
关联
- Specialize Class CardinalityRestriction
约束
无附加约束。
语义
无附加语义。
11.3.8.6 AllValuesFromRestriction
描述
AllValuesFromRestriction（全称取值限制）描述这样一个类：对该类而言，所讨论属性的所有取值要么是类表达式的类外延的成员，要么是指定数据范围内的数据值。换言之，它定义了一个由这样的个体 x 组成的类：若二元组 (x, y) 是 P（所讨论的属性）的一个实例，则 y 相应地应是该类表达式的实例或该数据范围内的一个值。
属性
无。
关联
- OWLallValuesFromClass: ClassExpression [0..1]，位于关联 AllValuesFromClass 中——将限制类链接到包含其值域中全部个体的类表达式。
- OWLallValuesFromDataRange: DataRange [0..1]，位于关联 AllValuesFromDataRange 中——将限制类链接到包含其值域中全部数据值的数据范围。
- Specialize Class OWLRestriction
约束
[1] 一个 AllValuesFromRestriction 分别通过 AllValuesFromClass 关联或 AllValuesFromDataRange 关联标识恰好一个 ClassExpression 或一个 DataRange。

本体定义元模型（ODM），v1.1　73

===== [原文第 88 页] =====

语义
owl:allValuesFrom 约束类似于谓词逻辑中的全称（for-all）量词——对于正被描述的类的每一个实例，P 的每一个值都必须满足该约束。
11.3.8.7 HasValueRestriction
描述
HasValueRestriction（取值限制）描述一个由所有这样的个体构成的类：就这些个体而言，所讨论属性至少有一个在语义上等于 V 的值（它也可以有其他值）。
属性
无。
关联
- OWLhasIndividualValue: Individual [0..1]，位于关联 HasIndividualValue 中——将限制类链接到包含充当其取值角色的个体的类表达式。
- OWLhasLiteralValue: RDFSLiteral [0..1]，位于关联 HasLiteralValue 中——将限制类链接到充当其取值角色的字面量。
- Specialize Class OWLRestriction
约束
[1] 一个 HasValueRestriction 只链接到一个值：或者通过 OWLhasIndividualValue 链接的个体，或者通过 OWLhasLiteralValue 链接的字面量。
语义
无附加语义。
11.3.8.8 SomeValuesFromRestriction
描述
SomeValuesFromRestriction（存在取值限制）描述这样一个类：对该类而言，所讨论属性至少有一个取值要么是类表达式的类外延的成员，要么是指定数据范围内的数据值。换言之，它定义了一个由这样的个体 x 组成的类：至少存在一个 y（为该类表达式的实例或该数据范围内的值），使得二元组 (x, y) 是 P（所讨论的属性）的一个实例。这并不排除 P 还存在其他实例 (x, y')，其中 y' 不属于该类表达式或数据范围。
属性
无。
关联
- OWLsomeValuesFromClass: ClassExpression [0..1]，位于关联 SomeValuesFromClass 中——将限制类链接到包含其值域中至少一个值的类表达式。
- OWLsomeValuesFromDataRange: DataRange [0..1]，位于关联 SomeValuesFromDataRange 中——将限制类链接到包含其值域中至少一个数据值的数据范围。

74　本体定义元模型（ODM），v1.1

===== [原文第 89 页] =====

- Specialize Class OWLRestriction
约束
[1] 一个 SomeValuesFromRestriction 分别通过 SomeValuesFromClass 关联或 SomeValuesFromDataRange 关联标识恰好一个 ClassExpression 或一个 DataRange。
语义
owl:someValuesFrom 约束类似于谓词逻辑中的存在（there-exists）量词——对于正被描述的类的每一个实例，P 至少有一个值必须满足该约束。
11.3.8.9 HasSelfRestriction
描述
HasSelfRestriction（自身取值限制）描述一个由所有这样的个体构成的类：就这些个体而言，所讨论属性有一个在语义上等于其主语的值（它也可以有其他值）。
属性
无。
关联
无。
约束
onProperty 的定义域和值域必须相同。
语义
无附加语义。
11.4 OWLBase 包——属性
如图 11.5 所示，OWL 细化了 RDF 属性的概念，以支持两大类属性以及可能对本体文档化有用的注释属性：
- 对象属性（object property）——将个体与其他个体相关联。
- 数据属性（datatype property）——将个体与数据值相关联。
- 注释属性（annotation property）——允许我们对本体中的各种构造加注。
- 本体属性（ontology property）——允许我们就本体自身作出陈述。
对注释属性各种类别（即注释属性与本体属性）所作的区分是为支持 OWL DL 语义所必需的。此外，还提供了若干用于属性刻画的属性公理。
注：关于 OWL 属性继承的某些信息（例如某一特定对象属性或数据属性是否同时也是函数性的）可能无法被某些应用访问，原因在于 MOF 中关于多重分类的第 9466 号问题。在 MOF 问题得到充分解决、且 MOF 工具提供多重分类支持之前，绕过该问题的方法详见附录 F。

本体定义元模型（ODM），v1.1　75

===== [原文第 90 页] =====

[图：OWL 属性图，图见原文档]
图 11.5 - OWL 属性图
11.4.1 OWLAnnotationProperty
描述
OWL Full 不对本体中的注释施加任何约束。OWL DL 允许对类、属性、个体和本体头加注，如 11.8.1 所述。
OWL 预定义了五个注释属性，即：
- owl:versionInfo
- rdfs:label
- rdfs:comment
- rdfs:seeAlso
- rdfs:isDefinedBy
除元模型中给出的表示这些属性的关联之外，它们还定义于附录 A 提供的模型库中。
属性
无。
关联
- Specialize Class RDFProperty
76　本体定义元模型（ODM），v1.1

===== [原文第 91 页] =====

约束
[1] 一个注释属性的宾语必须是 RDFSLiteral、Individual 或 URIReference。
语义
无附加语义。
11.4.2 OWLDatatypeProperty
描述
数据属性用于将个体链接到数据值。数据属性被定义为 OWL 内置类 owl:DatatypeProperty 的一个实例。
属性
无。
关联
- Specialize Class Property
约束
[1] OWLDatatypeProperty 的值域被限定为数据值的集合，即 RDFSLiteral 的类外延的成员或 OWLDataRange 的实例。

```
context OWLDatatypeProperty RangeIsLiteral inv:
self.RDFSrange.oclIsKindOf (RDFSLiteral) or self.RDFSrange.oclIsKindOf (OWLDataRange)
```

语义
更多语义见形式化的 [OWL S&AS]。
11.4.3 OWLObjectProperty
描述
对象属性将一个个体与其他个体相关联。对象属性被定义为 OWL 内置类 owl:ObjectProperty 的一个实例。
属性
- isInverseFunctional: Boolean [0..1]——如果一个属性被声明为逆函数性的（inverse-functional），那么属性语句的宾语唯一地确定其主语（某个个体）。更形式化地说，如果我们对属性 P 声明 isInverseFunctional = true，且断言了 (x1, P, y) 与 (x2, P, y)，那么 x1 与 x2 相同（它们不能是不同的）。逆函数性属性类似于数据库中键（key）的概念。
请注意，isInverseFunctional 规定的是全局基数约束。也就是说，无论该属性应用于哪个类，该基数约束都必须成立。这不同于属性限制中所包含的基数约束。后者本身是类表达式，仅当属性应用于该类时才对该属性强制生效。

本体定义元模型（ODM），v1.1　77
===== [原文第 92 页] =====

- isTransitive: Boolean [0..1]——传递属性是指这样的属性：三元组 (x, P, y) 与 (y, P, z) 蕴涵 (x, P, z)。
- isSymmetric: Boolean [0..1]——对称属性是指这样的属性：三元组 (x, P, y) 蕴涵 (y, P, x)。
- isAsymmetric: Boolean [0..1]——非对称属性是指这样的属性：三元组 (x, P, y) 蕴涵 NOT(y, P, x)。
- isReflexive: Boolean [0..1]——自反属性是指三元组 (x, P, x) 恒为真的属性。
- isIrreflexive: Boolean [0..1]——反自反属性是指三元组 (x, P, x) 恒为假的属性。
关联
- inverseProperty: OWLObjectProperty [0..*]，位于关联 InverseProperty 中。
- OWLinverseOf: OWLObjectProperty [0..*]，位于关联 InverseProperty 中。
- Specialize Class Property
约束
[1] OWLObjectProperty 的值域被限定为个体的集合，即 OWLClass 的类外延的成员。

```
context OWLObjectPropertyRangeIsOWLClass inv:
(self.RDFSrange.oclIsKindOf (OWLClass))
```

[2] 若 isSymmetric = true 或 isTransitive = true，则定义域必须与值域相同。
[3] 若 isReflexive = true，则定义域必须与值域相同。
[4] isSymmetric 与 isAsymmetric 不得同时为真。
[5] isReflexive 与 isIrreflexive 不得同时为真。
语义
更多语义见形式化的 [OWL S&AS]。
11.4.4 OWLOntologyProperty
描述
描述本体的文档通常包含关于该本体自身的信息。本体是一种资源，因此可以使用来自 OWL 及其他命名空间的属性来描述它。本体属性本质上是一种注释属性，允许我们就当前本体和其他本体作出陈述，例如指明某一特定本体是当前本体的一个先前版本。
OWL 预定义了若干本体属性，即：
- owl:imports
- owl:priorVersion
- owl:backwardCompatibleWith
- owl:incompatibleWith

78　本体定义元模型（ODM），v1.1

===== [原文第 93 页] =====

属性
无。
关联
- Specialize Class RDFProperty
约束
[1] owl:OntologyProperty 的实例必须以类 owl:Ontology 作为其定义域和值域。

```
context OWLOntologyPropertyDomainRangeIsOWLOntology inv:
(self.RDFSdomain.oclIsKindOf(OWLOntology) and
self.RDFSrange.oclIsKindOf(OWLOntology))
```

语义
无附加语义。
11.4.5 Property
描述
Property 是一个抽象类，用于简化属性等价与弃用的表示，简化 OWL DL 与 OWL Full 的约束，并便于与其他元模型的映射。
属性
- isDeprecated: Boolean [0..1]——表明该属性的使用已被弃用。
- isFunctional: Boolean [0..1]——函数性属性是指对每个实例 x 只能有一个（唯一的）值 y 的属性，即：若断言了三元组 (x, P, y1) 与 (x, P, y2)，则 y1 必须与 y2 相同（它们不能是不同的）。
关联
- equivalentProperty: Property [0..*]，位于关联 EquivalentProperty 中——将一个属性链接到零个或多个被认为与其等价的属性。
- OWLequivalentProperty: Property [0..*]，位于关联 EquivalentProperty 中——将一个属性链接到零个或多个被认为与其等价的属性。
- Specialize Class RDFProperty
约束
无附加约束。请注意，与 RDF 中一样，在 OWL 中属性必须拥有 IRI，此处这些 IRI 继承自 RDFProperty。
语义
无附加语义。

本体定义元模型（ODM），v1.1　79

===== [原文第 94 页] =====

11.5 OWLBase 包——个体
OWL 中的个体通过个体公理（也称"事实"）定义。本体开发中可使用两种类型的事实：
- 关于个体类成员资格和属性值的事实。
- 关于个体同一性的事实。
许多语言采用所谓的"唯一名"假设：不同的名称指称世界中的不同事物。而在 Web 上，这样的假设并不成立。例如，同一个人可能以许多不同的方式（即用不同的 URI 引用）被指称。因此，OWL 不作这一假设。除非作出显式陈述表明两个 URI 引用指称的是同一个体还是不同个体，否则 OWL 工具原则上应假定两种情形都有可能。图 11.6 描绘了 OWL 中可用于就个体同一性陈述事实的一组构造。

```
RDFSResource OWLClass
(from RDFBase)
+OWLdifferentFrom
00....**
DifferentIndividual
+differentIndividual
Individual
00....** DistinctIndividuals OWLAllDifferent
22....** 00....**
00....**
+OWLdistinctMembers +allDifferent
+sameIndividual
SameIndividual
00....**
+OWLsameAs
```

图 11.6 - OWL 个体图
11.5.1 OWLAllDifferent
描述
在唯一名假设成立的本体中，使用 owl:differentFrom 很可能导致大量语句，因为所有个体都必须被声明为两两不相交。针对这类情形，OWL 以 owl:AllDifferent 构造的形式提供了一种特殊惯用法。owl:AllDifferent 是一个特殊的 OWL 内置类，为它定义了属性 owl:distinctMembers，该属性将 owl:AllDifferent 的一个实例链接到一个个体清单。这种语句的预期含义是：清单中的所有个体彼此互不相同。
请注意，owl:AllDifferent 的实例是空白节点（blank node）。
属性
无附加属性。
关联
- OWLdistinctMembers: Individual [2..*]，位于关联 DistinctIndividuals 中——规定某一特定个体集合中的个体彼此不同。

80　本体定义元模型（ODM），v1.1

===== [原文第 95 页] =====

- Specialize Class OWLClass
约束
[1] owl:AllDifferent 类的某一特定实例的全部成员彼此两两不相交。
语义
无附加语义。
11.6 OWLBase 包——数据类型与数据范围
OWL 使用 RDF 数据类型机制，该机制提供了一种引用 XML Schema 数据类型的方式 [XML Schema Datatypes]。请注意，如第 10 章所述，只建议在 RDF 和 OWL 中使用 XML Schema 数据类型的一个子集。
除 RDF 数据类型之外，OWL 还提供了若干用于定义数据值范围的构造：(1) 从 RDF 数据类型中标识一个特定的数据类型类（如 xsd:integer），数据范围中的值必须符合该类型；(2) 对某一 RDF 数据类型的一条限制，它利用 XML Schema 与 RDF 刻面（facet）；(3) 枚举数据类型，即由字面量构成的枚举清单；(4) 应用于其他数据类型的逻辑表达式。
数据类型图见图 11.7。

本体定义元模型（ODM），v1.1　81

===== [原文第 96 页] =====

[图：OWL 数据类型图，图见原文档]
图 11.7 - OWL 数据类型图
82　本体定义元模型（ODM），v1.1

===== [原文第 97 页] =====

11.6.1 DataRange
描述
DataRange 是一个用于构建数据类型表达式结构的抽象类。它表示一个匿名类型，但也可用于定义作为命名资源的 OWLDatatype。但请注意，这些数据类型自身不能带有 DatatypeRestriction，也不能用于对字面量分类。
属性
无。
关联
- Specialize Class RDFSClass
约束
[1] 除 OWLDatatype 之外，类表达式必须是匿名的：具体而言，属性 IRIForResource 必须为空。
语义
无附加语义。
11.6.2 OWLDatatype
描述
它表示一个命名的数据类型，该数据类型是一种资源，并使用 DataRange 定义。
属性
无。
关联
- dataRange: DataRange [1]——定义该数据类型的 DataRange。
约束
无附加约束。
语义
无附加语义。
11.6.3 OWLDataEnumeration
描述
它表示一个通过列出其完整取值集合来定义的 DataRange。
属性
无。

本体定义元模型（ODM），v1.1　83

===== [原文第 98 页] =====

关联
- dataOneOf: Literal [1..*]——将一个数据范围链接到由构成其取值的字面量组成的枚举清单。
约束
无附加约束。
语义
无附加语义。
11.6.4 DatatypeRestriction
描述
它表示作为对另一个数据类型（该类型必须是一个 RDFSDatatype）的限制的 DataRange。
属性
- minInclusive: String [0..1]——最小值（含）（用于数值型数据类型）。
- minExclusive: String [0..1]——最小值（不含）（用于数值型数据类型）。
- maxInclusive: String [0..1]——最大值（含）（用于数值型数据类型）。
- maxExclusive: String [0..1]——最大值（不含）（用于数值型数据类型）。
- minLength: UnlimitedNatural [0..1]——最小字符串长度（用于字符串数据类型）。
- maxLength: UnlimitedNatural [0..1]——最大字符串长度（用于字符串数据类型）。
- exactLength: UnlimitedNatural [0..1]——精确字符串长度（用于字符串数据类型）。
- pattern: String [0..1]——约束字符串数据类型的模式表达式。其语法与用法定义于 [XML Schema Datatypes] 的 4.3.4 节。
- langRange: String [0..1]——限制字符串数据类型所允许的自然语言。这是一个基本语言范围（Basic Language Range），如 OWL 2 规范第 4.3 节所规定。
关联
- datatypeRestricted: RDFSDataType [1]——该限制所应用于的源数据类型。
约束
[1] 下列属性中至多一个可以有值：minInclusive、minExclusive。
[2] 下列属性中至多一个可以有值：maxInclusive、maxExclusive。
[3] 下列属性中至多一个可以有值：minLength、exactLength。
[4] 下列属性中至多一个可以有值：maxLength、exactLength。
[5] 所使用的属性必须与 datatypeRestricted 所引用的类型相兼容，具体以各属性的描述为准。

84　本体定义元模型（ODM），v1.1

===== [原文第 99 页] =====

语义
无附加语义。
11.6.5 UnionDatatype
描述
一个 owl:unionOf 语句描述这样一个数据类型：其外延恰好包含那些属于作为该语句宾语的至少一个数据范围的外延的值。它类似于逻辑析取。
属性
无。
关联
- OWLunionOf: DataRange [2..*]——经并运算构成该数据类型的各个 DataRange。
约束
无附加约束。
语义
无附加语义。
11.6.6 IntersectionDatatype
描述
一个 owl:intersectionOf 语句描述这样一个数据类型：其外延恰好包含那些属于作为该语句宾语的每一个数据范围的外延的值。它类似于逻辑合取。
属性
无。
关联
- OWLintersectionOf: DataRange [2..*]——经交运算构成该数据类型的各个 DataRange。
约束
无附加约束。
语义
无附加语义。

本体定义元模型（ODM），v1.1　85

===== [原文第 100 页] =====

11.6.7 ComplementDatatype
描述
一个 owl:complementOf 语句描述这样一个数据类型：其外延恰好包含那些不属于作为该语句宾语的数据范围的外延的值。它类似于逻辑否定：该数据类型外延由那些不是补数据范围外延成员的值构成。
属性
无。
关联
- OWLcomplementOf: DataRange [1]——经补运算定义该数据类型的 DataRange。
约束
无附加约束。
语义
无附加语义。
11.7 OWLBase 包——OWL 全域
对 UML 用户而言，OWL 中较难理解的概念之一是：一个本体可以是一张跨越多个文档的巨大图，还有更多的定义分布在"广袤 Web 上的某些地方"的更多文档之中。然而，我们希望能够用 UML 工具表示这类概念，并希望将其他类型的模型映射到该元模型，作为本体开发的起点。虽然确实可以通过"遍历图"来确定某一特定本体所包含的语句集合、进而确定其内容，但这种方式——尤其从映射的角度看——可能相当笨拙。
此外，我们还希望能够定义一组约束，使我们得以区分遵循 OWL DL 的本体与符合 OWL Full 的本体。在图 11.8 中，我们给出了抽象 OWLUniverse 类的概念，它便于为映射目的而遍历本体，也有助于定义区分这两种 OWL 方言的约束。

86　本体定义元模型（ODM），v1.1

===== [原文第 101 页] =====

[图：OWL 全域图，图见原文档]
图 11.8 - OWL 全域图
11.7.1 OWLUniverse
描述
该类旨在简化如下情形中的打包/映射需求：需要能够确定共同构成某一特定 OWL 本体的类、个体和属性的集合。
属性
无。
关联
- ontology: OWLOntology [1..*]，位于关联 UniverseForOntology 中——规定该全域的成员所关联/描述的一个或多个 OWLOntology。
- Specialize Class RDFSResource
约束
无附加约束。
语义
无附加语义。
11.7.2 OWLOntology（增补定义）
关联
- owlUniverse: OWLUniverse [*]，位于关联 UniverseForOntology 中——规定该本体的一个或多个 OWL 全域。

本体定义元模型（ODM），v1.1　87
===== [原文第 102 页] =====

11.8 OWLDL 包——OWL DL 一致性约束
OWL 的 RDF 兼容模型论语义 [OWL S&AS] 将 OWL DL 全域定义为 RDF 全域的一个子集，该子集包含 OWL 类、个体和属性的集合，如图 11.8 所示。在这一语境下，类、数据类型、数据属性、对象属性、注释属性、本体属性、个体、数据值以及其他内置词汇表的集合两两不相交。

```
context OWLUniverse inv OWLDLDisjointPartition:
-- subclasses exhaust OWLUniverse
(self.oclIsKindOf(OWLClass) or self.oclIsKindOf(Individual) or self.oclIsKindOf(Property) or
self.oclIsKindOf(OWLDataRange) or self.oclIsKindOf(OWLAnnotationProperty) or
self.oclIsKindOf(OWLOntologyProperty)) and
-- subclasses are pairwise disjoint
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(Individual)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(Property)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(OWLClass) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(Property)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(Individual) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLDataRange)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(Property) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLDataRange) and self.oclIsKindOf(OWLAnnotationProperty)) and
not (self.oclIsKindOf(OWLDataRange) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLOntologyProperty))
```

在 OWL DL 中，一般还必须应用若干附加约束：
- 所有类和属性都必须被显式定型。

88　本体定义元模型（ODM），v1.1

===== [原文第 103 页] =====

- 关于个体相等与不同的公理只能涉及命名个体（这是范畴分离的一个结果）。
- 在 OWL DL 中，RDF 词汇表的使用受到严格限制 [OWL S&AS]。
- OWL、RDF 和 RDFS 词汇表不能被 OWL DL 中的语句修改。
11.8.1 OWL DL 中的类
在 OWL DL 中，OWLClass 被定义为 RDFSClass 的真子集。
11.8.2 OWL DL 限制
OWL DL 的取值限制还需满足以下附加限制。
11.8.2.1 AllValuesFromRestriction
约束
[1] 若链接到该 AllValuesFromRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 OWLDataRange 和 0 个 OWLClass。
[2] 若链接到该 AllValuesFromRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 OWLClass 和 0 个 OWLDataRange。
11.8.2.2 HasValueRestriction
约束
[1] 若链接到该 HasValueRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 RDFSLiteral 和 0 个 Individual。
[2] 若链接到该 HasValueRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 Individual 和 0 个 RDFSLiteral。
11.8.2.3 SomeValuesFromRestriction
约束
[1] 若链接到该 SomeValuesFromRestriction 的属性是一个 OWLDatatypeProperty，则该限制必须恰好链接到 1 个 DataRange 和 0 个 Class。
[2] 若链接到该 SomeValuesFromRestriction 的属性是一个 OWLObjectProperty，则该限制必须恰好链接到 1 个 Class 和 0 个 DataRange。
11.8.3 OWL DL 属性约束
在 OWL DL 中，必须严格保持数据属性、对象属性、注释属性与本体属性之间的两两分离。

```
context RDFProperty inv OWLDLDisjointPartition:
-- subclasses exhaust RDFProperty
(self.oclIsKindOf(OWLAnnotationProperty) or self.oclIsKindOf(OWLDatatypeProperty) or
self.oclIsKindOf(OWLObjectProperty) or self.oclIsKindOf(OWLOntologyProperty)) and
```

本体定义元模型（ODM），v1.1　89

===== [原文第 104 页] =====

```
-- subclasses are pairwise disjoint
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLDatatypeProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLObjectProperty)) and
not (self.oclIsKindOf(OWLAnnotationProperty) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLDatatypeProperty) and self.oclIsKindOf(OWLObjectProperty)) and
not (self.oclIsKindOf(OWLDatatypeProperty) and self.oclIsKindOf(OWLOntologyProperty)) and
not (self.oclIsKindOf(OWLObjectProperty) and self.oclIsKindOf(OWLOntologyProperty))
```

11.8.3.1 OWLAnnotationProperty
描述
对注释属性的使用还需满足以下附加限制：
- 注释属性必须有一个如下形式的显式定型三元组：AnnotationPropertyID rdf:type owl:AnnotationProperty。
- 注释属性不得用于属性公理。因此，在 OWL DL 中不能为注释属性定义子属性或定义域/值域约束。
- 注释属性的宾语必须是数据字面量、URI 引用或个体。
约束
[1] 关联 RDFSrange 不能与 OWLAnnotationProperty 一起使用。
[2] 关联 RDFSdomain 不能与 OWLAnnotationProperty 一起使用。
[3] 不允许注释属性层次结构：关联 RDFSsubPropertyOf 不能与 OWLAnnotationProperty 一起使用。
11.8.3.2 OWLDatatypeProperty
描述
在 OWL DL 中使用数据属性还需满足以下附加限制：
- 数据属性的值域必须是数据范围或字面量。
- 属性等价仅在数据属性之间成立。
- 包括逆（inverse）、逆函数性、对称性与传递性在内的属性特性不能应用于数据属性。
约束
[1] 若在 OWLDatatypeProperty 上定义了关联 OWLequivalentProperty，则该等价关系另一端的 Property 也必须是 OWLDatatypeProperty 类型。
[2] 若在 OWLDatatypeProperty 上定义了关联 RDFSsubPropertyOf，则该泛化关系另一端的 RDFProperty 也必须是 OWLDatatypeProperty 类型。

90　本体定义元模型（ODM），v1.1

===== [原文第 105 页] =====

[3] OWLDatatypeProperty 的值域（超类 RDFProperty 上的关联 RDFSrange）被限定为 OWLDataRange。
11.8.3.3 OWLObjectProperty
描述
在 OWL DL 中使用对象属性还需满足以下附加限制：
- 对象属性、数据属性、注释属性与本体属性的集合必须互不相交。
- 基数约束（局部的或全局的）不能应用于传递属性、其逆属性或其任何超属性。
- 逆函数性属性、对称属性和传递属性必须是对象属性。
- 作为 inverseOf 的主语或宾语的属性必须是对象属性。
约束
[1] 若在 OWLObjectProperty 上定义了关联 OWLEquivalentProperty，则该等价关系另一端的 Property 也必须是 OWLObjectProperty 类型。
[2] 若在 OWLObjectProperty 上定义了关联 RDFSsubPropertyOf，则该泛化关系另一端的 RDFProperty 也必须是 OWLObjectProperty 类型。
[3] OWLObjectProperty 的值域（超类 RDFProperty 上的关联 RDFSrange）被限定为 OWLClass。
11.8.3.4 OWLOntologyProperty
描述
本体属性的使用适用与注释属性类似的限制：
- 本体属性必须有一个如下形式的显式定型三元组：OntologyPropertyID rdf:type owl:OntologyProperty。
- 本体属性不得用于属性公理。因此，在 OWL DL 中不能为本体属性定义子属性或定义域/值域约束。
- 本体属性的主语和宾语必须是本体。
约束
[1] 关联 RDFSrange 不能与 OWLOntologyProperty 一起使用。
[2] 关联 RDFSdomain 不能与 OWLOntologyProperty 一起使用。
[3] 不允许本体属性层次结构：RDFSsubPropertyOf 不能与 OWLOntologyProperty 一起使用。
11.8.3.5 TransitiveProperty
约束
[1] 不能在传递属性或其任何超属性上声明局部或全局基数约束，也不能在该属性的逆属性或该逆属性的任何超属性上声明。

本体定义元模型（ODM），v1.1　91

===== [原文第 106 页] =====

11.9 OWLFull 包——OWL Full 一致性约束
OWL DL 与 OWL Full 之间有若干关键区别，包括：
- RDF 词汇表的使用不受约束。
- 类与个体之间不存在不相交性，这使同一概念在同一本体或一组本体中的不同视角下所扮演的角色可以有所变化。
- 在 OWL Full 中 rdfs:class 与 owl:class 等价（而在 OWL DL 中，OWLClass 是 RDFSClass 的真子集，这意味着并非所有 RDF 类都是 OWL DL 类）。
- 在 OWL Full 中，数据值与个体不相分离，因此数据属性与对象属性之间的区分被放宽：(1) owl:Thing 等价于 rdfs:Resource；(2) owl:ObjectProperty 等价于 rdf:Property；(3) 因此实际上，owl:DatatypeProperty 是 owl:ObjectProperty 的子类。

92　本体定义元模型（ODM），v1.1

===== [原文第 107 页] =====

12 Common Logic 元模型
12.1 概述
公共逻辑（Common Logic，CL）是一种一阶逻辑语言，用于在开放网络上交换和传输信息 [ISO 24707]。它允许多种不同的语法形式，称为方言（dialect），所有方言都可以用一种共同的基于 XML 的语法来表达，并共享同一套语义。该语言具有声明式语义，这意味着无需解释器操纵表达式即可理解用 CL 写成的表达式的含义。CL 在逻辑上是全面的——在其最一般的形式下，它可以表达任意逻辑表达式。CL 具有纯一阶语义，并满足一阶语言的所有常见语义准则，例如紧致性与向下 Skolem-Löwenheim 性质。
将其视为本体定义元模型（ODM）不可分割的组成部分的动机包括：
- 使用 ODM 的本体学者可能需要表示表达力超出描述逻辑支持范围的约束与规则（例如用于语义网服务的组合），如第 7 章"使用场景与目标"所强调的。
- [ISO 24707] 中定义了从 CL 到若干常用知识表示标准之语法形式的规范性映射，包括知识交换格式（Knowledge Interchange Format，KIF）[KIF] 与概念图（Conceptual Graphs）[CGS]。
- CL 拥有一种规范性的基于 XML 的表层语法，称为 XCL（同样定义于 [ISO 24707]），这极大地提升了它在基于 Web 的应用中使用的潜力。
- 存在从万维网本体语言（OWL）[OWL S&AS] 到 CL 的直接映射，使 CL 推理器既能利用以 OWL 表达的本体、又能利用以 CL 书写的约束，从而求解仅靠 OWL 无法处理的更广泛的问题（见第 18 章"将 RDFS 与 OWL 映射到 CL"）。
总体而言，一阶逻辑为大多数常用知识表示语言（包括关系数据库）提供了基础；用一阶逻辑形式化的应用领域多于任何其他形式体系——其元数学性质已得到透彻理解。尤其是，CL 提供了一种现代形态的一阶逻辑，利用了其中一些应用领域（包括语义网）的最新研究成果。
一阶逻辑还可以为业务语义提供形式奠基。尽管 OMG 的《业务规则的业务语义》（Business Semantics For Business Rules，BSBR）RFP 的工作最初与 ODM 并行开展，但人们已作出大量努力，将 CL 用作《业务词汇与业务规则语义》（Semantics of Business Vocabulary and Business Rules，SBVR）规范的一阶逻辑基础。例如，Common Logic（因而也包括 ODM）如今支持不规则句（irregular sentence）——这是为满足 SBVR 的模态表示而新近加入 CL 抽象语法的成分。两项规范的后续版本都将尽可能修订以容纳额外的互操作性需求。
12.1.1 设计考量
CL 元模型依据 [ISO 24707] 定义，并在 CL 语言作者的帮助下开发，是对 CL 抽象语法的全面而准确的表示。如第 8 章"设计原理"所述，我们决定不依赖于 OCL 2.0 元模型，原因正在于这种依赖会引入不必要的复杂性和语义，而它们可能与 CL 的简洁性、高效性和形式语义不一致。语义上的不一致可能对下游推理产生非预期后果，限制利用 CL 元模型的基于 ODM 的应用的效用。CL 与 OCL 之间的映射可在 ODM 的一个附加部分（通过 OMG 的 RFC 过程）中加以考虑。这样的映射需要借助基于 CL 与 OCL 的推理引擎进行验证，而这在本规范定稿之前很可能无法具备。

本体定义元模型（ODM），v1.1　93

===== [原文第 108 页] =====

迄今为止，尽管已有多项关于 OWL 规则语言的提案提交给 W3C，但 W3C 目前尚未发布正式推荐标准。此类标准可考虑通过后续的 RFP/RFC 与 CL 元模型集成，或作为映射到 CL 元模型的额外候选对象。
CL 的完整语法与形式语义记录于 [ISO 24707]，它们对于理解任何遵循 ODM/CL 的工具所导入、管理、操纵或生成的表达式而言至关重要。
12.1.2 建模说明
下文记录的所有 OCL 约束均已使用 OCL 工具验证。
12.2 短语图
短语（Phrase）为以公共逻辑或其任何语法变体书写的、构成本体（或与某一 OWL 本体相关联的约束集合）的元素提供了编组与划定作用域的机制。CL 元模型顶层元素的概览见图 12.1。

```
+namedText +commentedText
NameForText 00....** 00....11
Text
11
+body 00....**
+text
Name
PhraseForText
name : String +phrase
00....**
00....**
+excludedName ModuleBody Phrase CommentedText
ExcludedName
+exclusionSet +moduleForBody +commentForText
00....** 00....** 00....**
ExclusionSet ExcludedSet Module Importation Sentence Comment
00....11 00....** comment : String
+exclusionSet +module 11 00....**
+module +context
ModuleName
+localDomain NameForImportation
11
Identifier
00....11 11
+assertedContent
+identifierForText
```

图 12.1 - 短语
12.2.1 Comment
描述
Comment（注释）是一种"数据片段"，为对某一特定短语或句子集合加注提供了手段。公共逻辑对注释的性质不作任何限制。

94　本体定义元模型（ODM），v1.1

===== [原文第 109 页] =====

属性
- comment: String [1]——作为对该短语的注释的字符串。
关联
- commentedText: Text [0..1]，位于关联 CommentedText 中——该注释所应用于的文本。
- Specialize Class Phrase
约束
无。
语义
无。
12.2.2 ExclusionSet
描述
模块可以可选地拥有一个名字的排除清单，这些名字的指称对象可被排除在局部论域之外。这些名字称为非论域名字（non-discourse name）。
属性
无。
关联
- excludedName: Name [0..*]，位于关联 ExcludedName 中——作为该 ExclusionSet 成员的名字。
- module: Module [0..*]，位于关联 ExcludedSet 中——排除这组名字的一个或多个模块。
约束
无。
语义
ExclusionSet 本质上表示与某一特定论域相关的某个非论域名字集合。更多细节见 [ISO 24707]。
12.2.3 Identifier
描述
标识符是显式用于标识一个模块或一段公共逻辑文本的名字。
属性
无。
关联
- context: Importation [0..*]，位于关联 NameForImportation 中——将一个标识符链接到引用它的导入。

本体定义元模型（ODM），v1.1　95

===== [原文第 110 页] =====

- module: Module [1]，位于关联 ModuleName 中——将一个标识符链接到它所命名的模块。
- namedText: Text [0..1]，位于关联 NameForText 中——将一个标识符链接到它所命名的文本。
- Specialize Class Name
约束
无。
语义
用于在网络上为文本命名的名字被理解为刚性的且作用域是全局的，从而该名字可在整个通信网络中用于标识被命名之物——此处即公共逻辑文本或模块。（进一步讨论见 [RFC2396]。）以这种方式全局地附着于其指称对象的名字就是一个标识符，它通常伴随有一套约定与协议体系，这些约定与协议规定了如何使用此类名字在使用该方言的网络上识别、定位与传输信息片段。虽然这些约定的细节超出了本规范的范围，但我们可以这样概括其效果：发布一个命名的公共逻辑文本（或模块）的行为，意图将该名字确立为该文本的刚性标识符；而公共逻辑通过要求所有解释在适用于发布所处的网络情形时必须遵循此类约定，来承认这一点。
请注意，就导入而言，名字用于标识模块，这在语义中通过双重解释来实现。"import"条件是：(import x) 在 I 中为真，当且仅当 I(I(x)) 为真。换言之，对标识符作解释即得到其所指称之物。若该名字恰是一个 CL 本体（I(x) 是一个本体），则再对它作一次解释 I(I(x)) 会返回一个真值；因此，(import x) 表明 x 是一个被*本*本体（执行导入的那一方）断言为真的本体。
12.2.4 Importation
描述
导入包含一个名字。其意图是：该名字是文本之外表示的一段公共逻辑内容的标识符，而导入在文本中重新断言该内容。
属性
无。
关联
- assertedContent: Identifier [1]，位于关联 NameForImportation 中——被导入模块的名字；导入的名字实参通常是一个 URI。
- Specialize Class Phrase
约束
无。
语义
导入构造要求我们假定存在一种全局的模块命名约定，并且模块名字在形式解释中指称实体。公共逻辑使用与 RDF 和 OWL 相同的语义网约定，该约定基于 W3C 关于在 XML 中表示命名空间的推荐标准（见第 4 页"[XMLNS]"）。

96　本体定义元模型（ODM），v1.1

===== [原文第 111 页] =====

导入短语的含义是：应将其所包含的名字理解为标识某段公共逻辑内容，且该导入为真当且仅当该内容为真。因此，导入相当于将某段公共逻辑内容从一个"位置"虚拟地"复制"到另一个"位置"。这种"位置"与"复制"的概念只有在通信网络上部署逻辑内容的语境中才能理解。通信网络（或简称网络）是一个由主体构成的系统，这些主体能够存储、发布或处理公共逻辑文本，并能借助与该网络相关联的信息传输协议彼此传送公共逻辑文本。
12.2.5 Module
描述
模块由一个名字、一个可选的称为排除集的名字集合以及一个称为正文文本的文本构成。模块名指示理解该文本的"局部论域"；排除清单指出文本中任何被排除在局部论域之外的名字（即作用域在局部论域之外的变量）。
属性
无。
关联
- body: Text [1]，位于关联 ModuleBody 中——该模块所包含的正文，即短语的集合。
- exclusionSet: ExclusionSet [0..1]，位于关联 ExcludedSet 中——与给定模块相关联的可选名字集合，即排除清单。
- localDomain: Identifier [1]，位于关联 ModuleName 中——与模块相关联的逻辑名（对大多数应用、尤其是基于 Web 的应用而言，模块名必须唯一）。
- Specialize Class Phrase
约束
在用 CL 为 Web 定义本体的情形下，模块名采用统一资源标识符 [RDF Syntax] 或 URI 引用的形式，并且是全局的（因而必须唯一）。
语义
模块为 CL 本体提供作用域划定机制，对应于 RDF 图 [RDF Primer] 或文档，或对应于 OWL 本体。在 CL 约束与某一 RDFS/OWL 本体相关联的情形下，模块名应当是相应 RDF 文档的名字，并具有相同的 URI 或 URI 引用（即该 RDFS/OWL 本体的 URI 或 URI 引用）。
CL 语法允许模块陈述预期的论域、将模块与其他论域显式关联，以及表达对符号语法角色的预期限制。这一特性对基于组件的本体（或微理论）构建至关重要，因而与任何基于 MDA 的创作环境都相关。

本体定义元模型（ODM），v1.1　97
===== [原文第 112 页] =====

12.2.6 Name
描述
名字是任何被理解为指称全域中某事物的词法记号或字符串。CL 设计哲学的一部分就是避免在各名字类型之间作语法区分，使本体可以自由使用名字而无需语法对齐机制。名字是 CL 中的初始指称元素，指称特定本体的元素，例如模块名、角色名、关系或数。
面向 Web 使用的方言应允许将统一资源标识符与 URI 引用 [RDF Syntax] 用作名字。公共逻辑方言应依据 Unicode [ISO 10646] 约定来定义名字。
属性
- name: String [1]——象征该名字的字符串。
关联
- exclusionSet: ExclusionSet [0..*]，位于关联 ExcludedName 中——涉及该名字的可选排除清单。
- binding: Binding [1]，位于关联 BoundName 中——在量化句中将一个名字（变量）与相应的绑定相关联（即该名字成为一个绑定）。
- Specialize Class Term
约束
[1] 若干 CL 方言的词法语法给出了若干指定有效名字的规则，这些规则无法用 OCL 表达，因而被交给 CL 解析器处理（例如识别不能嵌入名字中的特殊字符、要求遵循 Unicode 约定、对作为 URI 或 URI 引用的逻辑名字的附加约束等）。
[2] 名字与序列标记是不相交的语法范畴，且各自与所有其他语法范畴不相交。
语义
CL 抽象语法中仅有的未定义词项是名字与序列标记。对它们唯一必需的约束是二者必须互斥。公共逻辑不要求将名字与变量区分开，不要求将名字划分为关系名、函数名或个体名等不同的类，也不对名字施加分种类（sortal）限制。特定的公共逻辑方言可以在名字的子类之间作出这些或其他区分，并对各类型名字或词项在表达式中的出现施加额外限制——例如，要求绑定以特殊的变量前缀书写（如 KIF 中那样）或以特定风格书写（如 Prolog 中那样）；或要求运算符处于一个特定的关系名范畴（如传统一阶语法中那样）。
方言可以对某些类别的名字施加特定的语义条件，并应用语法约束来限制此类名字在表达式中的出现位置。例如，核心语法将数视为具有固定指称，并禁止将其用作标识符。方言可以要求某些名字为非论域名字。这一要求可以通过例如对词汇表进行划分、或要求出现在某些语法位置上的名字不指称任何对象来施加。具有非论域名字的方言称为分离式（segregated）方言。

98　本体定义元模型（ODM），v1.1

===== [原文第 113 页] =====

12.2.7 Phrase
描述
短语是文本的语法单位。一个短语或者是注释、或者是模块、或者是句子、或者是导入、或者是附带注释的短语。
属性
无。
关联
- text: Text [0..*]，位于关联 PhraseForText 中——该短语出现于其中的一个或多个文本。
约束
[1] Module、Importation、Sentence 与 Comment 是 Phrase 的特化，并构成一个不相交划分，如下所示：

```
context Phrase inv XOR:
(self.oclIsKindOf(Module) xor self.oclIsKindOf(Importation) xor
self.oclIsKindOf(Sentence) xor self.oclIsKindOf(Comment))
```

语义
无附加语义。
12.2.8 Sentence
描述
CL 提供了表达多种句子的手段，包括原子句以及由原子句或词项经由一组逻辑构造子构建而成的复合句。一个句子或者是量化句、或者是布尔句、或者是原子（atom）、或者是附带注释的句子、或者是不规则句。如上文所述并如图 12.1 所示，CL 句子可以被归类（或使用）为短语。
CL 用于表达句子的约定不同于说明性 DL 元模型所采取的方式。在 DL 的情形中，构造子是被唯一定义的；而在 CL 中，构造子是句子的一个组成部分，以句中所用的构造种类命名。
属性
无。
关联
- biconditional: Biconditional [0..1]，位于关联 LvalueForBiconditional 中——将一个句子关联为某个双条件（biconditional）关系的"左值"（或左侧）。
- biconditional: Biconditional [0..1]，位于关联 RvalueForBiconditional 中——将一个句子关联为某个双条件关系的"右值"（或右侧）。
- comment: CommentedSentence [0..1]，位于关联 CommentForSentence 中——为任何给定的 CL 句子提供加注手段。

本体定义元模型（ODM），v1.1　99

===== [原文第 114 页] =====

- conjunction: Conjunction [0..1]，位于关联 Conjunction 中——将一个句子与其在合取式中的各合取支相关联。
- disjunction: Disjunction [0..1]，位于关联 Disjunction 中——将一个句子与其在析取式中的各析取支相关联。
- implication: Implication [0..1]，位于关联 AntecedentForImplication 中——将一个句子关联为某个蕴涵式的前件。
- implication: Implication [0..1]，位于关联 ConsequentForImplication 中——将一个句子关联为某个蕴涵式的后件。
- negation: Negation [0..1]，位于关联 NegatedSentence 中——将一个句子与一个否定式相关联。
- quantification: QuantifiedSentence [0..1]，位于关联 QuantificationForSentence 中——将一个句子（主体）与量词及可选的绑定相关联。
- Specialize Class Phrase
约束
Sentence 的各子类所构成的划分是不相交的：

```
context Sentence inv DisjointPartition:
(self.oclIsKindOf(Conjunction) xor self.oclIsKindOf(Disjunction) xor
self.oclIsKindOf(Negation) xor self.oclIsKindOf(Implication) xor
self.oclIsKindOf(Biconditional) xor self.oclIsKindOf(UniversalQuantification) xor
self.oclIsKindOf(ExistentialQuantification) xor self.oclIsKindOf(Atom) xor
self.oclIsKindOf(CommentedSentence))
```

语义
无附加语义。
12.2.9 Text
描述
文本是短语的一个汇集（集合、序列或袋集，可由 CL 方言指定），可以可选地由一个名字标识。模块是一段命名的文本，带有一个可选的排除集，其中包含被认为处于该模块论域之外的名字。
属性
无。
关联
- commentForText: Comment [0..*]，位于关联 CommentedText 中——与该文本相关联的可选注释。
- identifierForText: Identifier [0..1]，位于关联 NameForText 中——在命名的文本中将文本与标识符相链接。
- phrase: Phrase [0..*]，位于关联 PhraseForText 中——构成该文本的短语或句子。
- moduleForBody: Module [0..*]，位于关联 ModuleBody 中——拥有该文本的模块。
约束
无。

100　本体定义元模型（ODM），v1.1

===== [原文第 115 页] =====

语义
公共逻辑的语义是通过 CL 文本与称为解释的结构之间的满足关系来定义的。所有方言都必须将这些语义条件应用于所有公共逻辑表达式，即应用于抽象语法中给出的任何形式。此外，它们还可以将更多语义条件应用于公共逻辑表达式的子类或其他表达式。
词汇表是名字与序列标记的集合。一个公共逻辑文本的词汇表是该文本中出现的名字与序列标记的集合。在分离式方言中，词汇表被划分为指称名与非论域名字。
词汇表 V 的一个解释 I 是一个集合 U（即全域），带有一个特定的非空子集 D（即论域，或简称域），以及四个映射：rel_I 从 U 到 D_I* 的子集；fun_I 从 U 到函数词项 D_I*→D_I（我们也将把它视为集合 D_I* × D_I）；int_I 从 V 中的名字到 U；seq_I 从 V 中的序列标记到 D_I*。若该方言是分离式的，则 int_I(x) 属于 D_I 当且仅当 x 是指称名。若该方言承认不规则句，则它们被当作命题的名字，且 int_I 还包括一个从文本的不规则句到真值 {true, false} 的映射。
直观地说，D_I 是论域，包含该解释所"关于"的所有个体事物，量词也在其上取值。U 是一个可能更大的事物集合，其中还可能包含不属于论域的实体。所有名字都以相同的方式被解释，无论它们是否被理解为指称论域中的某物；正因如此，只有单一的解释映射应用于所有名字，而不问其语法角色。特别地，即使 x 不在 D_I 中，rel_I(x) 仍在 D_I* 中。当只考虑分离式方言时，域之外的全域部分可被视为仅包含名字而可忽略；当只考虑非分离式方言时，全域与域之间的区分是不必要的。作此区分是为了对所有方言给出统一的处理。不规则句被当作任意的命题变元来对待。
关于文本解释语义的讨论见第 4 页"[ISO 24707]"，包括量词作用域的区分、支持模块间结构化关系的特性、封闭世界与唯一命名问题等。
12.3 词项图
图 12.2 所示的词项图进一步展示了公共逻辑的核心语法元素，包括名字、带注释的词项以及词项序列（FunctionalTerm）。

```
CommentedTerm Name FunctionalTerm ArgumentSequenceForFunctionalTerm Argument
comment : String 00....** 00....**
00....11 00....** +functionalTerm +argument
+commentedTerm +functionalTerm {ordered}
CommentForTerm OperatorForFunctionalTerm
+term +operator
11 11
Term SequenceMarker
```

图 12.2 - CL 中的有效词项

本体定义元模型（ODM），v1.1　101

===== [原文第 116 页] =====

12.3.1 Argument
描述
实参序列是绑定的一个有限有序序列，这些绑定是词项或序列标记。序列可以为空，也可以仅由单个序列标记构成。
属性
无。
关联
- atomicSentence: AtomicSentence [0..*]，位于关联 ArgumentSequenceForAtomicSentence 中——将一个实参序列链接到原子句。
- functionalTerm: FunctionalTerm [0..*]，位于关联 ArgumentSequenceForFunctionalTerm 中——将一个实参序列链接到函数词项。
约束
[1] 实参序列中的词项是有序的。
语义
实参序列表示实参词项的一个序列。序列标记代表一个词项序列，该序列被视为在标记所在处插入序列之中。
12.3.2 CommentedTerm
描述
词项可以附带注释。
属性
- comment: String [1]——支持对单个词项（或名字）加注。
关联
- term: Term [1]，位于关联 CommentForTerm 中——将该注释链接到词项。
- Specialize Class Term
约束
无。
语义
无。

102　本体定义元模型（ODM），v1.1

===== [原文第 117 页] =====

12.3.3 FunctionalTerm
描述
FunctionalTerm（函数词项）由一个称为运算符的词项和一个称为实参序列的词项序列构成，后者包含称为实参的词项。
属性
无。
关联
- argument: Argument [0..*]，位于关联 ArgumentSequenceForFunctionalTerm 中——将零个或多个附加词项（即实参）链接到函数词项。
- operator: Term [1]，位于关联 OperatorForTerm 中——将运算符链接到函数词项。
- Specialize Class Term
约束
[1] 函数词项的实参序列是有序的。
语义
CL 中函数词项语义的更多讨论见 [ISO 24707]。
12.3.4 SequenceMarker
描述
实参序列是绑定的一个有限有序序列，这些绑定是词项或序列标记。序列可以为空，也可以仅由单个序列标记构成。原子句由一个表示关系的词项应用于其他词项的有限序列构成。这样的实参序列可以为空，但必须在语法中显式出现，因为将关系词项应用于空序列与关系词项单独出现并不具有相同的含义。
属性
无。
关联
- binding: Binding [1]，位于关联 BoundSequenceMarker 中——在量化句中将序列标记与相应的绑定相关联。
- Specialize Class Argument
约束
[1] 名字与序列标记是不相交的语法范畴，且各自与所有其他语法范畴不相交。

本体定义元模型（ODM），v1.1　103

===== [原文第 118 页] =====

语义
序列标记使公共逻辑的表达力超出一阶逻辑。序列标记代表任意的实参序列。序列标记可以被全称量化，包含此类量词的句子与如下的无穷合取具有相同的语义效力：将序列标记替换为有限的名字序列（全部全称量化）所得到的全部表达式的合取。
不提供序列标记但在其他方面完全一致的方言是紧凑方言；若它提供抽象语法中所有其他构造，则可称为完全一致的紧凑方言。
关于 CL 中序列标记的语义与使用的更多讨论见 [ISO 24707] 公共逻辑规范。
12.3.5 Term
描述
词项或者是名字、或者是函数词项、或者是附带注释的词项。
属性
无。
关联
- atomicSentence: AtomicSentence [0..*]，位于关联 PredicateForAtomicSentence 中——将谓词（词项）链接到它所参与的关系。
- commentedTerm: CommentedTerm [0..1]，位于关联 CommentForTerm 中——为任何 CL 词项提供加注手段。
- function: FunctionalTerm [0..*]，位于关联 OperatorForFunction 中——将运算符链接到它作为其一部分的 FunctionalTerm。
- equation: Equation [0..*]，位于关联 LvalueForIdentity 中——将表示"左值"的词项链接到等式。
- equation: Equation [0..*]，位于关联 RvalueForIdentity 中——将表示"右值"的词项链接到等式。
约束
Name / CommentedTerm / FunctionalTerm 的划分是不相交的。

```
context Term inv DisjointPartion:
(self.oclIsKindOf(Name) xor self.oclIsKindOf(CommentedTerm) xor
self.oclIsKindOf(FunctionalTerm))
```

语义
CL 中词项语义的更多讨论见 [ISO 24707]。
12.4 原子图
如图 12.3 所示，原子句在结构上与词项类似。等式被视为原子句。将等式单列为一个特殊类别，是因为其特殊的语义角色以及许多应用对它的特殊处理。

104　本体定义元模型（ODM），v1.1

===== [原文第 119 页] =====

```
Argument Term
00....** 11 11 11
+argument +predicate +lvalue +rvalue
{ordered} PredicateForAtomicSentence LvalueForEquation RvalueForEquation
+atomicSentence +equation +equation
00....** 00....** 00....**
SequenceMarker ArgumentSequenceForAtomicSentence AtomicSentence Equation
00....**
+atomicSentence
Atom
```

图 12.3 - 原子句
12.4.1 Atom
描述
原子（atom）或者是一个包含两个作为词项的实参的等式，或者由一个称为谓词的词项和一个称为实参序列的词项序列构成，后者包含称为该原子之实参的词项。
属性
无。
关联
- Specialize Class Sentence
约束
[1] AtomicSentence 与 Equation 的划分是不相交的。

```
context Atom inv DisjointPartition:
(self.oclIsKindOf(AtomicSentence) xor self.oclIsKindOf(Equation))
```

语义
原子（或原子句）断言各实参之间存在某一关系。其一般语法形式是一个关系词项应用于一个实参序列。
12.4.2 AtomicSentence
描述
原子句由应用于一个实参序列的关系词项（谓词）构成。
属性
无。

本体定义元模型（ODM），v1.1　105

===== [原文第 120 页] =====

关联
- argument: Argument [0..*]，位于关联 ArgumentSequenceForAtomicSentence 中——将实参序列链接到实参所参与的关系。
- predicate: Term [1]，位于关联 PredicateForAtomicSentence 中——将谓词链接到它所参与的关系（原子句）。
- Specialize Class Atom
约束
无。
语义
CL 中关系语义的更多讨论见 [ISO 24707]。
12.4.3 Equation
描述
等式断言其实参相等，且恰好由两个词项构成。
属性
无。
关联
- lvalue: Term [1]，位于关联 LvalueForIdentity 中——将一个词项关联为该等式（同一性关系）的"左值"。
- rvalue: Term [1]，位于关联 RvalueForIdentity 中——将一个词项关联为该等式（同一性关系）的"右值"。
- Specialize Class Atom
约束
无。
语义
将等式单列为一个特殊类别，是因为其特殊的语义角色以及许多应用对它的特殊处理。CL 中等式语义的更多讨论见 [ISO 24707]。
12.5 句子图
如图 12.4 所示，一个句子或者是原子、或者是布尔句或量化句、或者是不规则句、或者是附带注释的句子、或者是不规则句。本规范目前不承认任何不规则句形式。将其纳入抽象语法是为了容纳公共逻辑未来的扩展，例如 SBVR 的模态。

106　本体定义元模型（ODM），v1.1

===== [原文第 121 页] =====

```
Sentence
11
+sentence
CommentForSentence
+comment
00....11
Atom BooleanSentence CommentedSentence IrregularSentence QuantifiedSentence
comment : String
Conjunction Disjunction Negation Implication Biconditional ExistentialQuantification UniversalQuantification
```

图 12.4 - 句子
12.5.1 Biconditional
描述
双条件（或等价式）由 (iff s1 s2) 构成，断言：若 I(s1) = I(s2) 则为真，否则为假。
属性
无。
关联
- lvalue: Sentence [1]，位于关联 LvalueForBiconditional 中——将恰好一个句子关联为该表达式的"左值"。
- rvalue: Sentence [1]，位于关联 RvalueForBiconditional 中——将恰好一个句子关联为该表达式的"右值"。
- Specialize Class BooleanSentence
约束
无。
语义
它断言两个句子具有相同的真值。CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　107
===== [原文第 122 页] =====

12.5.2 BooleanSentence
描述
BooleanSentence 是表示布尔句的抽象类。布尔句有一个类型，称为联结词（connective），以及若干句子，称为该布尔句的组件。组件的数量取决于具体类型。每个公共逻辑方言都应区分合取、析取、否定、蕴涵与双条件类型，其组件数分别为任意个、任意个、一个、两个和两个。
属性
无。
关联
- Specialize Class Sentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.3 CommentedSentence
描述
该特性支持为句子加注。
属性
- comment: String [1]——表示关于该句子的注释。
关联
- sentence: Sentence [1]，位于关联 CommentForSentence 中——将恰好一个句子关联为该表达式的实参。
- Specialize Class Sentence
约束
无。
语义
无附加句子。
12.5.4 Conjunction
描述
合取式由一组合取支构成，形如 (and s1 ... sn)，断言：

108　本体定义元模型（ODM），v1.1

===== [原文第 123 页] =====

若存在 i ∈ 1…n 使 I(si) = false，则为假，否则为真。
本质上，合取式意味着其所有组件均为真。请注意，true 被定义为合取式的空情形——CL 中没有对 true 和 false 的显式定义。这些定义是形式逻辑与知识表示工作中的惯例。
属性
无。
关联
- conjunct: Sentence [0..*]，位于关联 Conjunction 中——将零个或多个句子关联为该表达式的合取支。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.5 Disjunction
描述
析取式由一组析取支构成，形如 (or s1 ... sn)，断言：若存在 i ∈ 1…n 使 I(si) = true，则为真，否则为假。
本质上，析取式意味着至少有一个组件为真。请注意，false 被定义为析取式的空情形。
属性
无。
关联
- disjunct: Sentence [0..*]，位于关联 Disjunction 中——将零个或多个句子关联为该表达式的析取支。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　109

===== [原文第 124 页] =====

12.5.6 ExistentialQuantification
描述
存在量化句形如 (exists (var) body)，断言论域中存在某些满足主体所描述的事物。存在量化句意味着：对其绑定的某一重新解释而言，其主体为真。绑定可以是名字或序列标记，二者分别在论域中被重新解释为指称事物或事物的序列。
属性
无。
关联
- Specialize Class QuantifiedSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.7 Implication
描述
蕴涵式形如 (implies s1 s2)，断言：若 I(s1) = true 且 I(s2) = false，则为假，否则为真。
本质上，这意味着前件蕴涵后件。
属性
无。
关联
- antecedent: Sentence [1]，位于关联 AntecedentForImplication 中——将恰好一个句子关联为该表达式的前件。
- consequent: Sentence [1]，位于关联 ConsequentForImplication 中——将恰好一个句子关联为该表达式的后件。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

110　本体定义元模型（ODM），v1.1

===== [原文第 125 页] =====

12.5.8 IrregularSentence
描述
在元模型中为不规则句提供占位，潜在用于《业务词汇与规则语义》（Semantics for Business Vocabularies and Rules，SBVR）规范的模态句需求。
属性
无。
关联
- Specialize Class Sentence
约束
无。
语义
无。
12.5.9 Negation
描述
否定式形如 (not s)，断言：若 I(s) = false，则为真，否则为假。本质上，否定式意味着其内部句子为假。
属性
无。
关联
- sentence: Sentence [1]，位于关联 NegatedSentence 中——将恰好一个句子关联为该表达式的实参。
- Specialize Class BooleanSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

本体定义元模型（ODM），v1.1　111

===== [原文第 126 页] =====

12.5.10 QuantifiedSentence
描述
QuantifiedSentence 是表示量化句的抽象类。量化句有一个类型，称为量词；有一个由名字或序列标记构成的有限序列，称为绑定；还有一个句子，称为该量化句的主体。每个公共逻辑方言都应区分全称与存在这两种量化句类型。
量词可以绑定任意数量的变量；绑定可以被限定于某一命名的范畴。
属性
无。
关联
- body: Sentence [1]，位于关联 QuantificationForSentence 中——将恰好一个句子（主体）与该表达式相关联。
- binding: Binding [0..*]，位于关联 BindingSequenceForQuantifiedSentence 中——将零个或多个有序绑定与该表达式相关联。
- Specialize Class Sentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。
12.5.11 UniversalQuantification
描述
全称量化句形如 (forall (var) body)，断言论域中存在的一切事物都满足主体所描述。全称量化句意味着：对其绑定的任何解释，其主体均为真。它由一个绑定序列和一个作为主体的句子构成。
属性
无。
关联
- Specialize Class QuantifiedSentence
约束
无。
语义
CL 中句子语义的更多讨论见 [ISO 24707]。

112　本体定义元模型（ODM），v1.1

===== [原文第 127 页] =====

12.6 布尔句图
如图 12.5 所示，布尔句有一个类型，称为联结词，以及若干句子，称为该布尔句的组件。组件的数量取决于具体类型。每个公共逻辑方言都必须区分合取、析取、否定、蕴涵与双条件类型，其组件数分别为任意个、任意个、一个、两个和两个。

```
BooleanSentence
Conjunction Disjunction Negation Implication Biconditional
00....11 00....11 00....11 00....11 00....11 00....11 00....11
+conjunction +disjunction +negation +implication +implication +biconditional +biconditional
AntecedentForImplication LvalueForBiconditional
Conjunction Disjunction NegatedSentence ConsequentForImplication RvalueForBiconditional
+conjunct +disjunct +sentence +antecedent +consequent +lvalue +rvalue
00....** 00....** 11 11 11 11 11
Sentence
```

元模型中没有显式的"true"与"false"元素。它们分别是 Conjunction（true）与 Disjunction（false）的空情形。这就是为什么允许由零个句子构成的 Disjunction 或 Conjunction。
图 12.5 - 布尔句
12.7 量化句图
如图 12.6 所示，量化句有一个类型，称为量词；有一个名字集合，称为绑定；还有一个句子，称为该量化句的主体。每个公共逻辑方言都必须区分全称与存在这两种量化句类型。

本体定义元模型（ODM），v1.1　113

===== [原文第 128 页] =====

```
Sentence
11
+body
QuantificationForSentence
+quantification {ordered}
00....11 +quantifiedSentence +binding
QuantifiedSentence 00....11 00....** Binding
BindingSequenceForQuantifiedSentence
11 11
+binding +binding
BoundName BoundSequenceMarker
UniversalQuantification ExistentialQuantification
+boundName +boundSequenceMarker
00....11 00....11
Name SequenceMarker
```

图 12.6 - 量化句
12.7.1 Binding
描述
量化句具有：(i) 一个类型，称为量词；(ii) 一个由名字与序列标记构成的有限、不重复的序列，称为绑定序列，其每个元素称为该量化句的一个绑定；(iii) 一个句子，称为该量化句的主体。出现在绑定序列中的名字或序列标记称为在主体中被绑定。任何未在主体中被绑定的名字或序列标记称为在主体中是自由的。
属性
无。
关联
- quantifiedSentence: QuantifiedSentence [0..1]，位于关联 BindingSequenceForQuantifiedSentence 中——将一个可选的句子与一个绑定相关联。
- boundName: Name [0..1]，位于关联 BoundName 中——将一个可选的名字与某一特定绑定相关联。
- boundSequenceMarker: SequenceMarker [0..1]，位于关联 BoundSequenceMarker 中——将一个可选的序列标记与某一特定绑定相关联。
约束
[1] Name 与 SequenceMarker 构成 Binding 的一个完全覆盖。

```
context Binding inv DisjointPartition:
(self.oclIsTypeOf(Name) xor self.oclIsTypeOf(SequenceMarker))
```

114　本体定义元模型（ODM），v1.1

===== [原文第 129 页] =====

语义
无附加语义。
12.8 CL 元模型元素及其解释汇总
表 12.1 汇总了元模型中的元素（并非穷尽），给出其对应的核心抽象语法元素及解释，取自 [ISO 24707] 公共逻辑规范 6.5 节给出的汇总。
表 12.1 - CL 元模型汇总及解释（若 E 是"核心语法"列形式的表达式，则 I(E) = "解释"列的值）

| **CL 元模型元素** | **CL 核心语法** | **解释** |
|---|---|---|
| Name | name N | int_I(N) |
| SequenceMarker | sequence marker s | seq_I(s) |
| Argument | 词项序列 t1...tn：[t1]...[tn] | <I(t1)...I(tn)> |
| Argument | 带序列标记 s 的词项序列 t1...tn：[t1]...[tn][s] | <I(t1)...I(tn)>;I(s) |
| FunctionalTerm | 带运算符 o 与词项序列 s 的词项：([o][s]) | fun_I(I(o))(I(s))，即使得 <(I(s),x)> 属于 (I(o)) 的那个 x |
| Equation | 由词项 t1、t2 构成的等式原子 | 若 I[t1] = I[t2] 则为 true，否则为 false |
| Atom, AtomicSentence | 带谓词 p 与词项序列 s 的原子句 | 若 I(s) ∈ rel_I(I(p)) 则为 true，否则为 false |
| BooleanSentence, Negation | 否定类型、组件为 c 的布尔句 | 若 I(c) = false 则为 true，否则为 false |
| BooleanSentence, Conjunction | 合取类型、组件为 c1...cn 的布尔句 | 若 I(c1) = ... = I(cn) = true 则为 true，否则为 false |
| BooleanSentence, Disjunction | 析取类型、组件为 c1...cn 的布尔句 | 若 I(c1) = ... = I(cn) = false 则为 false，否则为 true |
| BooleanSentence, Implication | 蕴涵类型、组件为 c1、c2 的布尔句 | 若 I(c1) = true 且 I(c2) = false 则为 false，否则为 true |
| BooleanSentence, Biconditional | 双条件类型、组件为 c1、c2 的布尔句 | 若 I(c1) = I(c2) 则为 true，否则为 false |
| QuantifiedSentence, UniversalQuantification | 全称类型、绑定为 N、主体为 B 的量化句 | 若对 I 的每一个 N 变体 J 都有 J(B) 为 true 则为 true，否则为 false |

本体定义元模型（ODM），v1.1　115

===== [原文第 130 页] =====

表 12.1 - CL 元模型汇总及解释（续）

| **CL 元模型元素** | **CL 核心语法** | **解释** |
|---|---|---|
| QuantifiedSentence, ExistentialQuantification | 存在类型、绑定为 N、主体为 B 的量化句 | 若对 I 的某个 N 变体 J 有 J(B) 为 true 则为 true，否则为 false |
| Sentence, IrregularSentence | 不规则句 [S] | int_I(S) |
| Phrase, Sentence | 作为句子的短语：[S] | I(S) |
| Phrase, Importation | 含名字 N 的导入短语 | 若 I(text(I(N))) = true 则为 true，否则为 false |
| Module, ExclusionSet, Text | 名字为 N、排除集为 L、正文文本为 B 的模块 | 若 [I<L](B) = true 且 rel_I(I(N)) = UD_[I<L]* 则为 true，否则为 false |
| Text | 含短语 S1...Sn 的文本 | 若 I(S1) = … = I(Sn) = true 则为 true，否则为 false |
| Text | 名字为 N 的文本 T | UR_I 包含一个具名文本值 t，且 text(t) = T、name(t) = N |

116　本体定义元模型（ODM），v1.1

===== [原文第 131 页] =====

13 主题图元模型
13.1 总则
主题图（Topic Maps）元模型的定义主要依据 ISO 13250-2 数据模型 [TMDM]，其次在较小程度上依据 ISO 13250-3 XML 语法。TMDM 提供了主题图抽象语法最权威的定义。以下讨论假定读者对主题图有基本了解。
TMDM 包含展示其数据结构及结构间关系的 UML 图。然而，规范性的规约是文本形式的，UML 图仅具说明性。ODM 纳入了一个面向主题图的 MOF 2 元模型，以提供这样一个规范性元模型；同时，使用需求分析得出的目标之一就是实现 UML、RDF、OWL CL 与主题图之间的互操作性，而后者又要求 TM 元模型支持映射、XMI、Java API 生成以及与其他符合 MOF 的工具的互操作。
ODM 的主题图元模型与 [TMDM] 中所规定的类似，采用了命名的元关联、符合 UML/MOF 的命名约定，并添加了少量抽象类。
13.2 主题图构造
TM 元模型的部分主要元素如图 13.1 所示。主题图由一组主题（Topic）和一组定义这些主题之间多方关系的关联（Association）构成。

```
TopicMapConstruct
itemIdentifier : String[0..*]
Topic
ReifiableConstruct Reification TopicMapTopic
subjectLocator : String[0..1]
00....11 00....11 subjectItentifier : String[0..*] 00....**
+reifier +reified +topic
+parent
11
AssociationRole Occurrence TopicName Variant Association TopicMap
TopicMapAssociation
value : String value : String value : String
datatype : String datatype : String 00 + .. a ..** ssociation 11
+parent
```

图 13.1 - 主题图元模型中的主要元素
每个主题关于（about）一个单一的主体（Subject）。TM 中的主体可以是任何物理或概念性事物。机器可寻址的主体会有一个定位符（例如 URL），而非机器可寻址的主体则有一个标识符（例如关于该主体的某个页面的 URL 或一个 URN）。主题大致等价于 RDF 资源（Resource），描述论域世界中的元素。请注意，这种相似性不包含 RDF 字面量——在 TM 中，字面量通常不被视为主题。

本体定义元模型（ODM），v1.1　117
===== [原文第 132 页] =====

13.2.1 TopicMapConstruct
描述
TopicMapConstruct 是任何主题图都包含的各类元素的抽象汇集。所有一等元素都是 TopicMapConstruct 的子类型，并可以可选地拥有一个来源定位符（Source Locator）。
属性
- itemIdentifier [0..*]: String——每个实例都起标识作用。
关联
无。
约束
[1] 两个不同的 TopicMapConstruct 拥有相等的来源定位符是一种错误，用以下 OCL 表达：

```
context TopicMapConstruct inv:
TopicMapConstruct.allInstances()->
forAll(v_tmc1, v_tmc2 | v_tmc1.itemIdentifier->
forAll(v_sl1 | not(v_tmc2.itemIdentifier-> includes(v_sl1)))
)
```

语义
赋予 TopicMapConstruct 的 itemIdentifier 允许对它的引用。ItemIdentifier 可以基于来源语法或其他由实现定义的方法自由地赋予 TopicMapConstruct。
13.2.2 ReifiableConstruct
描述
ReifiableConstruct 定义了一个抽象类，将各类可通过与一个主题相关联而被具体化（reify）的主题图构造归拢在一起。除 Topic 之外的所有构造都可以被具体化。
属性
无。
关联
- reified [0..1]: Topic，位于关联 Reification 中——将该可具体化构造与它所具体化的主题相关联。
- Specialize class TopicMapConstruct
约束
无。
语义
具体化是这样一种行为：使一个主题表示同一主题图中另一个主题图构造的主体。例如，创建一个表示某 Association 所表示关系的主题，就是具体化。

118　本体定义元模型（ODM），v1.1

===== [原文第 133 页] =====

13.2.3 TopicMap
描述
主题图表示对一组主体的一个特定视图。它是 MapItem 的一个汇集。
相似术语
RDF 图、本体。
属性
无。
关联
- topic [0..*]: Topic，位于关联 TopicMapTopic 中——该主题图所包含的主题的集合。
- association [0..*]: Association，位于关联 TopicMapAssociation 中——该主题图所包含的关联的集合。
- Specialize class ReifiableConstruct
约束
无。
语义
TopicMap 本身不表示任何事物，特别是不与任何主体相关联。除了作为主题与关联及其所表示主体信息的容器之外，它没有别的意义。
13.2.4 Topic
描述
Topic 是主题图中基础的 MapItem。Topic 的类图如图 13.2 所示。每个主题表示论域中的一个主体。

本体定义元模型（ODM），v1.1　119

===== [原文第 134 页] =====

```
Variant
00....**
+variant
TopicNameVariantName
Topic +parent
11
TopicTopicName TopicName
11 00....**
+parent +topicName
TopicOccurrence Occurrence
11 00....**
+parent +occurrence
AssociationRole
TopicRole
11 00....**
+player +role 11....**
+role
RoleForAssociation
+parent
11
Association
```

图 13.2 - Topic 类
相似术语
节点、资源、实体。
属性
- subjectLocator [0..1]: String——一个可选的资源引用，定位一个机器可寻址的主体。
- subjectIdentifier [0..*]: String——由零个或多个资源引用构成的集合，这些引用标识非机器可寻址主体的一个机器可寻址指示符。
关联
- occurrence [0..*]: Occurrence，位于关联 TopicOccurrence 中——该主题的零个或多个出现项的集合。
- parent [1]: TopicMap，位于关联 TopicMapTopic 中——该主题所属的那个必需的 TopicMap。
- reifier [0..1]: TopicMapConstruct，位于关联 Reification 中——一个 TopicMapConstruct 可以可选地被具体化，成为某个 Topic 的主体。若一个 TopicMapConstruct 是另一个主题的 subjectIdentifier，则它已被具体化。
- role [0..*]: AssociationRole，位于关联 TopicRole 中——该主题在各 Association 中所扮演角色的那些 AssociationRole 的汇集。
- scopedConstruct [0..*]: ScopeAble，位于关联 ScopeTopic 中——以该主题为范围的零个或多个 ScopeAble 实例的集合。

120　本体定义元模型（ODM），v1.1

===== [原文第 135 页] =====

- scopedVariant [0..*]: Variant，位于关联 VscopeTopic 中——以该主题为范围的零个或多个 Variant 实例的集合。
- topicName [0..*]: TopicName，位于关联 TopicTopicName 中——该主题的零个或多个主题名的集合。
- typedConstruct [0..*]: TypeAble，位于关联 TypeTopic 中——以该主题为类型的零个或多个 TypeAble 实例的集合。
- Specialize class TopicMapConstruct
约束
[1] 所有主题都必须拥有至少一个既非空集也非 null 的主体标识符或主体定位符的值，用以下 OCL 表达。

```
context Topic inv:
self.subjectIdentifier->notEmpty() or
self.subjectLocator->notEmpty()
```

语义
Topic 的每个实例恰好与一个主体相关联。主体指示符、主体标识符或主体定位符标识该主体。主题图数据模型对这些术语的部分定义如下：
- 主体指示符（subject indicator）是一种信息资源，主题图引用它以力图向人明确无误地标识某个主题的主体。
- 主体标识符（subject identifier）是引用主体指示符的定位符。
- 主体定位符（subject locator）是引用作为主题主体的那个信息资源的定位符。
主题图只包含主体标识符与主体定位符，二者都引用主体指示符。
Topic 是一个非常灵活的概念。一个主题可以是一个类型，其实例是其他主题、关联、关联角色、出现项或主题名。但一个主题也可以处于任何类型系统之外，而一个作为实例的类型本身又可以是类型。
13.2.5 Association
描述
Association 是一个或多个主题之间的多方关系。Association 必须拥有类型，并可为指定的范围而定义。
相似术语
关系、属性。
属性
无。
关联
- parent[1]: TopicMap，位于关联 TopicMapAssociation 中——该 Association 所属的那个必需的 TopicMap。

本体定义元模型（ODM），v1.1　121

===== [原文第 136 页] =====

- role[1..*]: AssociationRole，位于关联 RoleForAssociation 中——一个 Association 实例必须链接到至少一个 AssociationRole 实例。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
由 Association 定义的关系是所含各主题的主体之间的关系，而非主题本身之间的关系。
关联是个体层面的概念。尽管关联必须拥有类型，但没有约束阻止同一类型的不同实例拥有不同的关联角色，也没有约束阻止不同实例的关联角色链接到不同类型的主题或根本没有类型的主题。
13.3 范围与类型
这些"Able"抽象类旨在作为一种简洁机制，使 TM 元模型中一组特定的元类具备可类型化与可划定范围的能力；这些元类如图 13.3 所示。
13.3.1 ScopeAble
描述
ScopeAble 定义了一个提供 TM 范围机制的抽象类。ScopeAble 的子类可以拥有一个已定义的适用范围。
相似术语
情境（context）、溯源（provenance）、限定（qualification）。
属性
无。
关联
- scope[0..*]: Topic，位于关联 ScopeTopic 中——定义范围的各主题。
约束
无。
语义
若 scope 关联为空，则 ScopeAble 条目具有默认范围。

122　本体定义元模型（ODM），v1.1

===== [原文第 137 页] =====

13.3.2 TypeAble
描述
TypeAble 定义了一个提供类型机制的抽象类。TypeAble 的子类必须定义类型。TM 中的元素是单类型的。一个被类型化的构造是其类型的一个实例。类型描述被表示构造的性质。
相似术语
类型（type）、isA、kindOf。
属性
无。
关联
- type [1..1]: Topic，位于关联 TypeTopic 中——所要求的主题，至多定义单一类型。
约束
无。
语义
类型化不是传递的。另见 13.4 节关于已发布主体的讨论。
13.3.3 AssociationRole
描述
Association 由一组角色构成，这些角色由主题扮演。AssociationRole 捕获这一关系。Association 中的一个主题在该 Association 中扮演特定的部分或角色，这在关联角色中规定。Association 与 Association Role 构造类似于 UML 关联或 RDF 属性。
相似术语
角色、UML 关联端（Association End）、UML 属性。
属性
无。
关联
- parent[1]: Association，位于关联 RoleForAssociation 中——该 AssociationRole 所属的那个必需的 Association。
- player[1]: Topic，位于关联 TopicRole 中——在父 Association 中扮演该角色的那个必需的 Topic。
- Specialize class ReifiableConstruct
- Specialize class TypeAble

本体定义元模型（ODM），v1.1　123

===== [原文第 138 页] =====

约束
无。
语义
AssociationRole 表示主体在关联中的参与。关联角色有一个扮演该角色的主题和一个类型，后者定义扮演者在关联中参与的性质。角色与关联表示的是参与主题的主体之间的关系，而非主题本身之间的关系。
AssociationRole 是个体层面的概念。AssociationRole 的一个实例将 Topic 的一个实例与 Association 的一个实例链接起来。
13.3.4 Occurrence
描述
Occurrence（出现项）与属性非常相似。
相似术语
属性、槽（slot）。
属性
- value[1]: String——若数据类型为 IRI，则为该出现项使主体与之相连的那个信息资源的一个定位符；否则该字符串本身就是信息资源。
- datatype[1]: String——标识该出现项值之数据类型的定位符。
关联
- parent[1]: Topic，位于关联 TopicOccurrence 中——拥有该 Occurrence 的那个必需的 Topic。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
从"Occurrence"这个名字可能会误以为该构造仅指主题的实例。事实并非如此。Occurrence 可以是关于主题的任何描述性信息（包括实例），并且可以表示主题的任何特征，包括主体的"出现"或实例。Occurrence 在语义上类似于 UML 属性。

124　本体定义元模型（ODM），v1.1

===== [原文第 139 页] =====

```
.
Variant
00....**
+scopedVariant
VscopeTopic
+scope
11....**
TypeAble TypeTopic Topic ScopeTopic ScopeAble
00....** 11 00....** 00....**
+typedConstruct +type +scope +scopedConstruct
AssociationRole Occurrence Association TopicName
```

图 13.3 - 类型与范围
13.3.5 TopicName
描述
TopicName 旨在为主题提供人类可读的文本名称。
相似术语
标签、注释、（简短）描述。
属性
- value: String [1]——该主题的基名（Base Name）；该字符串为 Unicode。
关联
- variant [0..*]: VariantName，位于关联 TopicNameVariantName 中——该 TopicName 的零个或多个变体。
- Specialize class ReifiableConstruct
- Specialize class ScopeAble
- Specialize class TypeAble
约束
无。
语义
"名称"一词不应被误解为蕴含唯一性。主题名及其变体都不起标识作用；它们仅用作人类可读的标签。

本体定义元模型（ODM），v1.1　125

===== [原文第 140 页] =====

13.3.6 Variant
描述
Variant 允许为一个主题指定备选名称。这些名称可以是任何格式，包括文本、文档、图像或图标。Variant 必须拥有范围。
相似术语
标签、注释、（简短）描述、图标。
属性
- value[1]: String——若数据类型为 IRI，则为该出现项使主体与之相连的那个信息资源的一个定位符；否则该字符串本身就是信息资源。
- datatype[1]: String——标识该出现项值之数据类型的定位符。
关联
- scope[1..*]: Topic，位于关联 VscopeTopic 中——定义范围的一个或多个主题。
- Specialize class ReifiableConstruct
约束
[1] Variant 被限定为 TopicName 的一个组成部分。它不能作为独立构造存在，这受 TopicNameVariantName 关联多重性的约束。
语义
与 TopicName 一样，变体不起标识作用。
13.4 已发布主体
一组核心的 Topic 实例，称为已发布主体（Published Subject），已作为 TM 标准的一部分被定义。这些主题表示 TM 元模型的特殊实例，TM 元模型的任何实现都应将这些条目作为特殊的、保留的主题处理，其含义如《主题图数据模型》[TMDM] 第 7 章所定义。
概括而言，它们表示五个关键方面：
1. 类型与实例——类型及其实例通过三个主体相关联：表示"类型—实例"关联的主体，以及"类型"与"实例"这两个关联角色。类型是捕获一组实例共有特征的抽象。类型本身可以是另一类型的实例，且类型—实例关系不是传递的。
2. 超类型与子类型——类型可以借助"超类型—子类型"关联以及"超类型"与"子类型"这两个关联角色排列成类型层次结构。超类型—子类型关系是一个更一般的类型（超类型）与该类型的一个特化（子类型）之间的关系。超类型—子类型关系是传递的。
3. 特殊变体名——Display（显示）与 Sort（排序）是两种特殊的变体名类型，分别适用于人类显示与排序。
4. 唯一性——一个唯一的主题特征可用来明确地标识一个主题。

126　本体定义元模型（ODM），v1.1

===== [原文第 141 页] =====

5. 主题图构造——表示主题图构造（如关联、关联角色或出现项）之具体化的主体。
这些已发布主体由基址为 http://psi.topicmaps.com/iso13250/ 的 URI 标识，在 ODM 中以限定名前缀"tmcore:"称之。
13.4.1 主题间的类型—实例关系
除了作为其实例是 Association、AssociationRole、Occurrence 或 TopicName 的类型之外，Topic 还可以是其实例为其他主题的类型。这一关系被构建为一个拥有两个角色的 Association 实例，该 Association 及每个角色的类型均取自已发布主体，如图 13.4 的实例图所示。标为"inst"的 Topic 实例被声明为标为"type"的 Topic 实例的一个实例。

```
:Topic
subjectIdentifier = 'tmcore:type'
inst:Topic
type
player
:AssociationRole :Association
role role parent
parent
:Topic
subjectIdentifier = 'tmcore:type-instance' type
:Topic
subjectIdentifier = 'tmcore:instance'
type:Topic
type
player
:AssociationRole
role role
```

图 13.4 - 主题类型—实例关系的实例图

本体定义元模型（ODM），v1.1　127
===== [原文第 142 页] =====

13.4.2 主题间的子类型—超类型关系

```
:Topic
subjectIdentifier = 'tmcore:subType'
type
role
player
subt:Topic :AssociationRole :Association
role parent
parent
supert:Topic :AssociationRole
player role role
type
:Topic
subjectIdentifier = 'tmcore:superType'
type
:Topic
subjectIdentifier = 'tmcore:superType-subType'
```

图 13.5 - 主题子类型—超类型关系的实例图
以类似的方式，两个主题处于子类型—超类型关系这一事实，由一个带两个角色的关联来声明，该关联及两个角色的类型均取自已发布主体，如图 13.5 所示。标为"subt"的 Topic 实例被声明为标为"supert"的 Topic 实例的子类型。
13.5 示例
图 13.6 描绘了 TM 元模型的一个简单实例模型。所描绘的模型表示以下陈述：
- 私家车（Personal Car）是一种车（Car）（可为人所拥有）。
- 车是一种交通工具（Vehicle）（可以有颜色）。
- Carl 是一个人，拥有一辆红色的私家车。
括号中的陈述在主题图中不被直接表示。

128　本体定义元模型（ODM），v1.1

===== [原文第 143 页] =====

```
hasColor:Topic Vehicle:Topic Ownership:Topic
type type type
CarColorRed:Association Car:Topic CarlOwnsCar:Association
type
ColorOf:Topic isColor:Topic Owned:Topic Owner:Topic
type type type type
role role role role
_anon_1:AssociationRole _anon_2:AssociationRole PersonalCar:Topic _anon_3:AssociationRole _anon_4:AssociationRol
player player type player player
Color:Topic Person:Topic
type type
Red:Topic CarlsRedCar:Topic Carl:Topic
```

图 13.6 - 主题图元模型的实例

本体定义元模型（ODM），v1.1　129

===== [原文第 144 页] =====

130　本体定义元模型（ODM），v1.1
