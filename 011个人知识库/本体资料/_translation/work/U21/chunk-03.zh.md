# OMG 本体定义元模型规范（ODM）

> 原文：OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf ｜ 来源：对象管理组（OMG），www.omg.org ｜ 原文页数：362 页 ｜ 本卷：chunk-03（原文第 145–206 页）

===== [原文第 145 页] =====

14 RDF 与 OWL 的 UML 档案
14.1 总则
本档案基于《Unified Modeling Language: Superstructure》第 2 版 [UML2] 中定义的 UML Kernel（内核）包，以及同一文档中的 Profiles（档案）部分。其设计目的是：让建模者通过复用 UML 记法、借助支持 UML2 扩展机制的工具，来开发 RDF 词汇表以及用万维网本体语言（OWL）表达的更丰富本体。该档案：
- 在 UML 构造与 OWL 语义相同的情况下复用 UML 构造；无法做到这一点时，则对与 OWL 语义一致且尽可能接近的 UML 构造施加构造型。
- 使用标准 UML 2 记法；在少数无法做到的情况下，遵循 UML 2.1（见 [UML2.1]，Profiles 章）中对构造型记法所作的澄清与细化。
- 利用附录 A 提供的模型库。
该档案做了划分，既支持希望将其词汇表限定于 RDF/S 的用户，也反映 RDF 与 OWL 元模型（以及这两种语言本身）的结构。它大量使用构造型，并按传统方式使用构造型属性。在整体结构、语义和语言映射方面，它分别对第 10 章和第 11 章定义的元模型构成补充。它还依赖附录 A 所包含的模型元素来提供某些基本定义，例如第 8 章"设计依据"中讨论的 M1 层元素。
14.2 RDF 的 UML 档案
14.2.1 RDF 档案包
描述
以下各小节规定了构成该 UML2 档案的一组构造型，此档案用于以 UML 表示 RDF/S 词汇表。其设计旨在支持完整的 RDF（如第 10 章给出的 RDF 元模型所反映的，仅有少量限制），其前提假设是：厂商（和用户）有兴趣在 Web 环境下开发使用该语言模式元素的 RDF 词汇表。与文档相关的元素被推荐作为交换命名空间信息的基础——至少应当如此——即使在不需要文档表示的情况下亦然。
[图：RDF 档案包，图见原文档]
图 14.1 - RDF 档案包
约束
[1] 由 «rdfSource»、«dataset» 或 «rdfDocument» 施加了构造型的包中，所有类都必须由 «rdfsClass»（或适当的子类，如 «owlClass»）施加构造型。

本体定义元模型（ODM），v1.1　131

===== [原文第 146 页] =====

14.2.2 RDF 数据集、文档与源
与"RDF 1.1 概念与抽象语法"（RDF 1.1 Concepts and Abstract Syntax，脚注 3）中定义的数据集、文档和源的定义相对应的构造型及其他档案元素在本小节中定义，如图 14.2 所示。
[图：RDF 数据集、文档与源，图见原文档]
图 14.2 RDF 数据集、文档与源
（脚注 3：http://www.w3.org/TR/2013/CR-rdf11-concepts-20131105/）
132　本体定义元模型（ODM），v1.1

===== [原文第 147 页] =====

RDF 图与命名图的定义在 14.2.3 中给出，同时给出的还有 RDF 资源的基本定义；带标签资源与命名资源在下文 14.2.9 中定义。
14.2.2.1 RDF 中的数据集
描述
RDF 数据集是 RDF 图的一个集合。RDF 数据集中的各图之间可以共享空白节点。
构造型与基类
«dataset»，基类为 UML::Package。
父构造型
«namedResource»。
属性
- defaultGraph: graph [1]——数据集的默认图，它没有名字，可以为空。
- namedGraph: namedGraph [0..*]——零个或多个命名图；每个命名图是由图名与一个 RDF 图组成的对。
约束
无。
14.2.2.2 国际化资源标识符（IRI）
描述
IRI（Internationalized Resource Identifier，国际化资源标识符）是符合 RFC 3987 所定义语法的 Unicode 字符串。IRI 是 URI（Uniform Resource Identifier，统一资源标识符，按 RFC 3986 中的定义）的推广，可以包含更广范围的 Unicode 字符。
RDF 抽象语法中的 IRI 必须是绝对 IRI，并且可以包含一个片段标识符。某些具体的 RDF 语法允许使用相对 IRI 作为简写记法，使文档的开发更容易独立于其最终发布位置。相对 IRI 必须相对于某个基准 IRI 进行解析以成为绝对 IRI。因此，以这类语法序列化的 RDF 图，只有在能够按 RFC 3986 确立基准 IRI 的情况下，才是良定义的。
构造型与基类
«IRI»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
无。
属性
IRI 应直接编码在应用该构造型的元素的 specification 属性（对 InstanceSpecification 而言）或 value 属性（对 LiteralString 而言）之中。
- denotes: resource [0..1]——提供指向该 IRI 所指称对象的链接，即指向它所标识的资源。

本体定义元模型（ODM），v1.1　133

===== [原文第 148 页] =====

约束
[1] «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言）必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。
[2] «IRI» 的 specification 或 value 必须存在（即必需）。
14.2.2.3 命名空间定义
描述
命名空间使用一族保留属性来声明。这些属性与任何其他 XML 属性一样，可以直接提供，也可以默认提供。XML 文档中的某些名字（与非终结符 Name 相对应的构造）可以给成限定名。前缀提供限定名的命名空间前缀部分，并且必须在命名空间声明中与一个命名空间 URI 相关联。
构造型与基类
«namespaceDefinition»，基类为 UML::InstanceSpecification。
父构造型
无。
属性
- namespacePrefix: String [1]——表示命名空间前缀的字符串。
- namespaceIRI: IRI [1]——表示命名空间 IRI 的实例规格或文字字符串。
约束
[1] namespacePrefix 的字符串值必须符合 [XMLNS] 给出的规范。
[2] 命名空间 IRI 的字符串值必须是符合 RFC 3987 所定义语法的 Unicode 字符串，并在可能时按 RFC 3987 第 5 章予以归一化。
14.2.2.4 RDF 中的文档
描述
RDF 文档表示 RDF/S 词汇表的一种常见实现形式。构成 RDF 词汇表的各语句在文档上下文中可以被视为有序的。这组语句也可以对应于文档所包含的一个或多个图。
构造型与基类
«rdfDocument»，基类为 UML::Package。
父构造型
«rdfSource»。
属性
- statementForDocument: triple [1..*] {ordered}——文档中有序语句的集合。

134　本体定义元模型（ODM），v1.1

===== [原文第 149 页] =====

约束
无。
14.2.2.5 RDF 图的源
描述
RDF 源是 RDF 图的一个持久但可变的源或容器。它是一种资源，可以说具有一个可随时间变化的状态。该状态的一个快照可以表示为一个 RDF 图。例如，任何具有 RDF 承载表示的 Web 文档都可视为一个 RDF 源。与所有资源一样，RDF 源可以用 IRI 命名，并因此可在其他 RDF 图中被描述。
构造型与基类
«rdfSource»，基类为 UML::Package。
父构造型
«namedResource»。
属性
- defaultNamespace: IRI [0..1]——该源的可选默认命名空间。
- namespaceDefinition: namespaceDefinition [0..*]——该源的零个或多个命名空间定义，将命名空间与首选命名空间前缀相关联，包括该源自身可选的命名空间前缀以及在该源上下文中使用的其他前缀。
- namespaceSuffixDelimiter: String [0..1]——默认为 '/'，通常无需指定；用于指示何时首选 "#"。
- xmlBase: IRI [0..*]——与该源相关联的零个或多个 XML base 命名空间定义。
- graph: graph [1..*]——与该源相关联的一个或多个图。
约束
[1] 必须指定 defaultNamespace 或至少一个 xmlBase。
[2] 任何 defaultNamespace 属性的字符串值必须符合 RFC 3986 中定义的字符编码。
[3] 任何 xmlBase 属性的字符串值必须符合 RFC 3986 中定义的字符编码。
14.2.2.6 引用外部词汇表
描述
许多 RDF 词汇表和 OWL 本体会引用或导入其他词汇表/本体。在 UML 环境中，这通常通过包导入来完成。然而，尤其是在 OWL 中，引用并复用外部本体的术语与导入该本体之间存在重要区别——后者意味着承诺接受被导入本体中的所有语句和公理。«references» 构造型提供了在不正式导入的情况下引用外部词汇表或本体的手段。

本体定义元模型（ODM），v1.1　135

===== [原文第 150 页] =====

构造型与基类
«references»，基类为 UML::PackageImport。
父构造型
无。
属性
- nsPrefix: String [0..1]——被导入文档、数据集或源的可选命名空间前缀。
约束
[1] «references» 构造型的目标必须是一个由 «dataset» 或 «rdfSource»（或二者的子类型之一）施加构造型的 UML::Package。
14.2.2.7 统一资源标识符（URI）
描述
RDF 1.1 抽象语法主要关注国际化资源标识符（IRI），并将 IRI 这一术语与 RDF 1.0 中所称的 URI 或 URI 引用同义使用。URI 实际上被定义为仅允许 IRI 所允许字符的一个子集；若有要求，实现应谨慎确保符合 RFC 3986。纳入 URI 的这一定义和构造型是为了向后兼容，并支持那些要求使用比 IRI 受更多约束的 URI 的实现。
请注意，使用本 RDF 档案指定的 URI 与 IRI/URI 引用是在全局范围内定义的，这与 UML2 中的命名和命名空间约定形成对照——后者可以限定在包级别或一组嵌套命名空间的范围内。
构造型与基类
«URI»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«IRI»。
属性
无。
约束
[1] «URI» 的 specification 或 value 必须符合 RFC 3986 中定义的字符编码（必要时包括转义序列）。
[2] «URI» 的 specification 或 value 必须存在（即必需）。
136　本体定义元模型（ODM），v1.1

===== [原文第 151 页] =====

14.2.3 RDF 语句
[图：图与语句，图见原文档]
图 14.3 图与语句
与 10.2 给出的 RDF 基础定义相对应的构造型及其他档案元素在本小节中定义。

本体定义元模型（ODM），v1.1　137

===== [原文第 152 页] =====

14.2.3.1 空白节点
描述
空白节点是既非 IRI 也非字面量的节点。在 RDF 抽象语法中，空白节点只是一个可用于一个或多个 RDF 语句、但没有内在名字的唯一节点。空白节点是 RDF 语言的组成部分，并在 OWL 类描述中得到广泛使用。在 UML 工具环境的实践中，对 RDF 词汇表和 OWL 本体进行逆向工程时很可能需要它们，而最重要的是，在跨本体映射时用于共指消解。
构造型与基类
«blankNode»，基类为 UML::Comment、UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«node»。
属性
- nodeID: String [0..1]——提供一个可选的空白节点标识符。
约束
[1] 一个 Comment、InstanceSpecification 或 LiteralString 在同一时刻不能被 «blankNode»、«literal»、«referenceNode» 中的多个构造型施加构造型。换言之，«blankNode» 与 «literal» 和 «referenceNode» 不相交。
14.2.3.2 图
描述
RDF 图是 RDF/S 词汇表中语句集合（主语、谓语、宾语子图）的容器。在 UML 中，该容器是包。档案中纳入图的这一定义，是为了支持通过命名图对 RDF 词汇表进行标识/组件化，并用于词汇表映射。
构造型与基类
«graph»，基类为 UML::Package。
父构造型
无。
属性
- equivalentGraph: graph [0..*]——将一个图链接到零个或多个等价图。
- subGraphOf: graph [0..*]——将一个图链接到零个或多个它是其子图的图。
- triple: triple [0..*]——将一个图链接到它所包含的各三元组。
约束
[1] 表示 equivalentGraph 或 subGraphOf 属性取值的包必须由 «graph» 或 «namedGraph» 施加构造型。

138　本体定义元模型（ODM），v1.1

===== [原文第 153 页] =====

[2] 表示 triple 属性取值的元素必须由 «triple» 施加构造型。
14.2.3.3 字面量
描述
字面量用于通过词法表示来标识诸如数字和日期之类的值。凡是用字面量表示的事物都可以用 IRI 来表示，但使用字面量往往更方便或更直观。
字面量可以作为 RDF 语句的宾语，但不能作为主语或谓语。
构造型与基类
«literal»，基类为 UML::Comment、UML::InstanceSpecification、UML::LiteralString。
父构造型
«node»。
属性
- langTag: String [0..1]——可选的语言标签。
- datatype: rdfsDatatype [1]——将一个数据类型与该字面量相关联。
- datatypeIRI: IRI [0..1]——将该字面量与其对应的数据类型 IRI 相关联。
约束
[1] 与 «literal» 相关联的字符串值必须是规范形式 C（Normal Form C）[Unicode] 的 Unicode 字符串。
[2] 只有当目标字面量的数据类型 IRI 为 http://www.w3.org/1999/02/22-rdf-syntax-ns#langString 时，才可以使用语言标签。
[3] 语言标签必须按 BCP47 第 2.2.9 节的规定良构。
[4] 若 «literal» 构造型应用于某个文字字符串，则该字面量的值即该文字字符串的值。
[5] 若 «literal» 构造型应用于某个实例规格，则该字面量的值即其 specification 属性的值。
[6] 若 «literal» 构造型应用于某个注释，则该字面量的值即该注释正文（body）的值。
14.2.3.4 命名图
描述
每个命名图是由一个 IRI 或一个经 Skolem 化的空白节点（即图名）与一个 RDF 图组成的对。
构造型与基类
«namedGraph»，基类为 UML::Package。
父构造型
无。

本体定义元模型（ODM），v1.1　139

===== [原文第 154 页] =====

属性
- graph: graph [1]——将命名图链接到它所命名的那个图。
- graphName: IRI [1]——将命名图链接到一个 IRI 或经 Skolem 化的空白节点。
约束
[1] «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言），若存在，必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。
[2] «IRI» 或经 Skolem 化空白节点的 specification 或 value 必须存在（即必需）。
14.2.3.5 节点
描述
RDF 图的节点集合是该图中各三元组的主语与宾语的集合。谓语 IRI 也有可能作为同一图中的一个节点出现。
构造型与基类
«node»，这是一个抽象构造型，基类为 UML::Comment、UML::InstanceSpecification 与 UML::LiteralString。
父构造型
无。
属性
无。
约束
无。
14.2.3.6 三元组的宾语
描述
该构造型提供了指称一个三元组（语句）宾语的两种机制之一。
构造型与基类
«object»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
140　本体定义元模型（ODM），v1.1
===== [原文第 155 页] =====

约束
无。
14.2.3.7 三元组的谓语
描述
该构造型提供了指称一个三元组（语句）谓语的两种机制之一。
构造型与基类
«predicate»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
14.2.3.8 资源
描述
任何 IRI 或字面量都指称世界（论域）中的某个事物。这些事物称为资源。任何事物都可以是资源，包括物理事物、文档、抽象概念、数字和字符串；在 RDF 中，该术语与其他表示范式中的"实体"（entity）同义。
构造型与基类
«resource»，基类为 UML::Element。
父构造型
无。
属性
- memberOf: IRI [0..*]——零个或多个 IRI，按成员关系（即如同在类或容器中那样）将该资源链接到其他资源。
约束
[1] 若 memberOf 属性存在，其取值必须由 «IRI» 施加构造型，且 «IRI» 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言）必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列）。

本体定义元模型（ODM），v1.1　141

===== [原文第 156 页] =====

14.2.3.9 RDF 语句
描述
RDF 语句是 rdfs:Class 的一个实例，用于谈论某个特定三元组或三元组的元素。它提供指向该三元组各元素的链接，进而允许就这些元素作出陈述。
请注意，«statement» 的属性是可选的，因为存在两种机制可用 «statement» 构造型将三元组的元素与人们想就该三元组说的事情连接起来。它们是：(1) 定义在构造型自身之上的属性；(2) 本节中定义的那组依赖，它们允许用户链接到正在具体化的节点与弧，而不是将它们编码为构造型属性。这样，建模者既可以通过属性链接到作出该陈述的那个特定三元组，也可以使用例如注释来作出这类陈述。
构造型与基类
«statement»，基类为 UML::InstanceSpecification。
父构造型
无。
属性
- subject: node [0..1]——作为语句主语的资源。
- predicate: rdfProperty [0..1]——该语句的谓语。
- object: node [0..1]——作为语句宾语的资源。
- triple: triple [0..1]——表示我们想就该被具体化三元组所说之"事"的三元组（即关于该被具体化三元组的陈述）。
- reified: ReificationKind [1]——指示某个特定语句（三元组）是"被具体化但未被断言"、"被具体化"还是"二者皆非"；默认值为"none"。
约束
[1] subject 属性的取值必须是由 «node» 或其子类型之一施加构造型的 UML::InstanceSpecification。
[2] predicate 属性的取值必须由 «rdfProperty» 或其子类型之一施加构造型。
[3] object 属性的取值必须是由 «node» 或其子类型之一施加构造型的 UML::InstanceSpecification。
[4] 若 reified 属性的取值为"reified"，则 subject、predicate 与 object 必须填充。
14.2.3.10 引用节点
描述
RDF 图中的节点集合包括 IRI、字面量和空白节点。谓语 IRI 也可以表示图中的一个节点。IRI、字面量与空白节点的汇集也称 RDF 项（term）。«referenceNode» 构造型表示作为 IRI 以及谓语 IRI 节点的那些项。
142　本体定义元模型（ODM），v1.1

===== [原文第 157 页] =====

构造型与基类
«referenceNode»，基类为 UML::InstanceSpecification 与 UML::LiteralString。
父构造型
«node»。
属性
- hasReferent: namedResource [1]——该引用节点所指涉的模型元素。
约束
无。
14.2.3.11 具体化
描述
一个特定资源可以由多个 URI/IRI 引用来标识，并且可以被另一个资源具体化，后者由施加了 «reifies» 构造型的实例规格（资源）之间的依赖来表示。
构造型与基类
«reifies»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
[1] «reifies» 构造型只能应用于连接两个由 «resource»（或其任一子类型）施加构造型的模型元素的 UML::Dependency。该依赖必须从实施具体化的资源可导航到被它具体化的资源。
14.2.3.12 三元组的主语
描述
该构造型提供了指称一个三元组（语句）主语的两种机制之一。
构造型与基类
«subject»，基类为 UML::Dependency。
父构造型
无。

本体定义元模型（ODM），v1.1　143

===== [原文第 158 页] =====

属性
无。
约束
无。
14.2.3.13 三元组
描述
三元组是人们在 RDF 中说出事情（即陈述事实）的手段。一个 RDF 三元组由三个成分构成：
- 主语，是一个 IRI 或一个空白节点。
- 谓语，是一个 IRI。
- 宾语，是一个 IRI、一个字面量或一个空白节点。
按惯例，RDF 三元组按主语、谓语、宾语的顺序书写。
请注意，在 RDF 档案中有多种表示三元组的方式，它们通常（但并非总是）表示为 UML::InstanceSpecification。这里提供了灵活性，以便根据词汇表及相关建模用例按需采用其他模式。
构造型与基类
«triple»，基类为 UML::Comment、UML::Dependency、UML::InstanceSpecification 与 UML::Slot。
父构造型
无。
属性
- subject: node [0..1]——三元组的主语。
- predicate: rdfProperty [0..1]——三元组的谓语。
- object: node [0..1]——三元组的宾语。
约束
无。
14.2.4 ReificationKind
描述
ReificationKind 是一个枚举类型，供 RDFStatement 上的 reification 属性使用。它有三个可能的取值：none（即默认值）、reified（表示该语句既被断言又被具体化）与 reifiedOnly（表示一个语句被具体化但未被断言——在表示 RDF 词汇表的 UML 模型中为此类语句提供一个占位符；当我们想就某些出现在外部词汇表中、而该模型无法获得的语句说些什么时候，这是必需的）。
144　本体定义元模型（ODM），v1.1

===== [原文第 159 页] =====

构造型与基类
未为该枚举定义构造型。
父构造型
无。
属性
无。
约束
[1] ReificationKind 有三个可能的取值：'none'、'reified' 与 'reifiedOnly'。
[2] ReificationKind 的默认值为 'none'。
14.2.5 字面量
用于规约字面量的构造型包括 14.2.3.3 给出的 «literal» 定义以及本节中定义的那些构造型，如图 14.4 所示。其中包括基本字面量，以及 rdfs:label 与 rdfs:comment 等内建 RDF 模式属性。
[图：RDF/S 中的字面量与内建词汇表，图见原文档]
图 14.4 RDF/S 中的字面量与内建词汇表
本体定义元模型（ODM），v1.1　145

===== [原文第 160 页] =====

14.2.5.1 内建词汇表元素
描述
RDF Schema 包括四个内建属性，其取值为字面量或资源。它们是 rdfs:comment、rdfs:isDefinedBy、rdfs:label 与 rdfs:seeAlso。为了恰当地将这些属性表示为内建属性，RDF 档案纳入了一个表示这些属性的抽象构造型，上述各属性均扩展该构造型。
通常，rdfs:label 与 rdfs:comment 的取值为字符串（带或不带语言标签），而 rdfs:isDefinedBy 与 rdfs:seeAlso 主要用于引用 IRI 或其他资源（包括文献引证）。这些内建属性的实例可以具有以 «literal» 施加构造型的 UML 文字字符串来表示的字符串取值，并用一个冠以内建属性名称的 UML 依赖，将被修饰元素（例如类或个体）链接到该文字字符串。不过，对于冗长的定义或注释，将其直接表示为 UML 注释可能更方便。在少数情况下，也可以倾向于为目标字面量使用 UML 实例规格，例如用于表示 IRI，此时字面量的值编码在该 InstanceSpecification 的 specification 之中。在这种情况下，内建属性依赖将指向该 InstanceSpecification 而非 LiteralString。当该属性的目标是引证或其他引用时，这种方式同样是合适的。使用这个同时扩展 UML::Comment 与 UML::Dependency 的公共抽象构造型"builtInVocabularyElement"，为这些内建属性的建模提供了最大限度的灵活性。
构造型与基类
«builtInVocabularyElement»，基类为 UML::Comment 与 UML::Dependency。
父构造型
无。
属性
- langTag: String [0..1]——可选的语言标签。
约束
[1] 只有当目标字面量的数据类型 IRI 为 http://www.w3.org/1999/02/22-rdf-syntax-ns#langString 时，才可以使用语言标签。
[2] 语言标签必须按 BCP47 第 2.2.9 节的规定良构。
[3] 只有当该构造型应用于基类 UML::Comment 时，才可以使用语言标签。
14.2.5.2 注释属性
描述
注释是一种字面量，由它所描述的资源包含，并且可应用于任何资源。通常，rdfs:comment 属性将表示为一个以字符串取值为目标的 UML 依赖，该字符串被规约为 «literal»（带或不带语言标签），或者表示为一个 UML 注释。
构造型与基类
«comment»，基类为 UML::Comment 与 UML::Dependency。
146　本体定义元模型（ODM），v1.1

===== [原文第 161 页] =====

父构造型
«builtInVocabularyElement»
属性
无。
约束
无附加约束。
14.2.5.3 数据类型
描述
当使用 LiteralString 或 InstanceSpecification 表示 RDF 字面量时，建模者可以用 «literal» 上的 datatype 标签将与之关联的数据类型表示为属性取值，或者通过一个施加了 «datatype» 构造型的 UML 依赖来表示，其目标是施加了 «rdfsDatatype» 构造型的 UML::Datatype。例如，在将字面量取值连接到通过数据限制定义的自定义数据类型时，这尤其有用。该 datatype 构造型是可选的，它并不表示 rdfs:Datatype（定义见下文 14.2.6.3），而是对为该字面量定型的那个数据类型的一个引用，只是为建模灵活性提供了一种将数据类型与字面量相关联的替代机制。
构造型与基类
«datatype»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无附加约束。
14.2.5.4 IsDefinedBy 属性
描述
rdfs:isDefinedBy 提供了一种手段，用于指明一个特定资源（源，即拥有它的分类器）由另一个资源（目标资源）定义。请注意，RDF 并不约束 rdfs:isDefinedBy 的用法，但在实践中，使用这一构造的词汇表（如都柏林核心 Dublin Core）会对其加以约束。
构造型与基类
«isDefinedBy»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«seeAlso»。

本体定义元模型（ODM），v1.1　147

===== [原文第 162 页] =====

属性
无。
约束
无。
14.2.5.5 Label 属性
描述
标签是一种字面量，由它所描述的资源包含，提供一个人类可读的标签，即"美称"（pretty name），可应用于任何资源。通常，rdfs:label 属性将表示为一个以字符串取值为目标的 UML 依赖，该字符串被规约为 «literal»（带或不带语言标签），或者表示为一个 UML 注释。
构造型与基类
«label»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«builtInVocabularyElement»。
属性
无。
约束
无附加约束。
14.2.5.6 语言标签
描述
与 14.2.5.3 中定义的 «datatype» 构造型类似，当使用文字字符串或实例规格表示 RDF 字面量时，建模者可以选择用 «literal» 上的 langTag 标签来表示语言标签，或者通过一个施加了 «langTag» 构造型的 UML 依赖来表示，其目标是另一个同样施加了 «literal» 构造型的字面量，其 specification 或 value 含有实际的语言标签，并符合上文就 «literal» 所述为语言标签定义的各条约束。«langTag» 构造型是可选的，只是为建模灵活性提供一种替代机制。请注意，以这种方式定义的语言标签可以被共享，即可以有多个 «langTag» 依赖指向表示该标签的同一 «literal»。
构造型与基类
«langTag»，基类为 UML::Dependency。
父构造型
无。
属性
无。
148　本体定义元模型（ODM），v1.1

===== [原文第 163 页] =====

约束
无。
14.2.5.7 SeeAlso 属性
描述
rdfs:seeAlso 指示关于某个特定资源（源，即拥有它的分类器）的更多信息可在目标资源处找到。
构造型与基类
«seeAlso»，基类为 UML::Comment 与 UML::Dependency。
父构造型
«builtInVocabularyElement»。
属性
无。
约束
无附加约束。
14.2.6 类与数据类型
与 10.5 给出的定义相关联的构造型，除上文已给出的之外，在本小节中定义。

本体定义元模型（ODM），v1.1　149

===== [原文第 164 页] =====

[图：类与数据类型，图见原文档]
图 14.5 类与数据类型
14.2.6.1 引用节点元素
描述
语义网与关联数据的首要目标之一，是能够链接或复用任何词汇表中的各类节点。我们能链接到的其他定义越多，我们自身（或我们的内容）的连通程度就越高。RDF/XML 规范中有一个用于引用当前图或外部图中节点元素的语法元素，称为 rdf:about；在 UML 中我们出于类似目的实际上也需要它。它使我们能够以系统化的方式，就被引用的元素（特别是那些从其他词汇表或本体导入的元素）说出附加的事情。
构造型与基类
«about»，基类为 UML::Dependency、UML::Generalization 与 UML::PackageImport。
父构造型
无。
属性
无。
约束
无。
150　本体定义元模型（ODM），v1.1
===== [原文第 165 页] =====

14.2.6.2 RDF Schema 中的类
描述
表示 RDF Schema 类的资源汇集本身是一个类，称为 rdfs:Class。类提供了一种抽象机制，用于将具有相似特征的资源分组。类的成员称为该类的实例。类是资源。它们通常由 RDF URI 引用标识，并可用 RDF 属性来描述。
RDFS 类与 UML 的类定义紧密对应；一个显著的例外是 RDFS 类可以有一个 URI 引用。«rdfsClass» 构造型的定义对应于 10.5.1。
构造型与基类
«rdfsClass»，基类为 UML::Class。
父构造型
«namedResource»。
属性
无。
约束
无。
14.2.6.3 RDF Schema 中的数据类型
描述
rdfs:Datatype 表示 RDF 中数据类型构成的类。rdfs:Datatype 的实例对应于 RDF Concepts 规范 [RDF Concepts] 中所描述的数据类型的 RDF 模型。请注意，rdfs:Datatype 的内建实例对应于 [RDF Concepts] 所规定的、在 RDF 中允许使用的数据类型（定义于 [XML Schema Datatypes]）的那个子集。这些实例在附录 A（"RDF 与 OWL 的基础库（M1）"）给出的模型库中提供，供各元模型与档案使用。是否使用用户自定义的数据类型，应当对照对 RDF 词汇表、OWL 本体或知识库进行推理的意愿慎重考量。
构造型与基类
«rdfsDatatype»，基类为 UML::Datatype。
父构造型
«namedResource»。
属性
- umlPrimitiveType: PrimitiveType [0..1]——与该数据类型相对应的 UML 基本类型。
约束
无。

本体定义元模型（ODM），v1.1　151

===== [原文第 166 页] =====

14.2.6.4 RDF subClassOf 属性
描述
rdfs:subClassOf 表示该资源是一般类的子类；它具有 UML 泛化的语义。但是，若与 OWL 档案一起使用，泛化两端的类都必须施加 «rdfsClass» 或 «owlClass» 构造型。
请注意，在 OWL DL 中，只要保持正确的子类化语义，允许在 RDFS 类与 OWL 类之间混合继承。为使模型良构，一个 OWL 类可以是某个 RDFS 类的子类，但反之不然。换言之，对 OWL DL 而言，一旦进入 OWL，就须留在 OWL 之内。
构造型与基类
«subClassOf»，基类为 UML::Generalization。
父构造型
无。
属性
无。
约束
[1] 若与 OWL 档案一起使用，泛化两端的类必须施加 «rdfsClass» 或 «owlClass» 构造型。
[2] 在 OWL DL 中，施加了 «owlClass» 构造型的类可以特化施加了 «rdfsClass» 构造型的类，但反之不然。
14.2.6.5 RDF 类型
描述
rdf:type 对应于 UML 中实例与分类器之间的关系。这可以在 UML 模型中用实例规格与其各分类器之间的关系来表示。在某些情况下，直接在图中展示这一关系可能更为便利，因此我们提供了这个可选构造型，作为从资源（在 OWL 中则为个体或字面量）到其分类器的依赖。
构造型与基类
«rdfType»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
无。
152　本体定义元模型（ODM），v1.1

===== [原文第 167 页] =====

14.2.7 RDF 中的属性
[图：RDF 中的属性，图见原文档]
图 14.6 RDF 中的属性
14.2.7.1 RDF 属性
描述
UML 中的属性既可以作为关联的一部分来定义，也可以不作为关联的一部分。当它不是关联的一部分时，该属性由定义其定义域的类拥有，该属性的类型则是定义其值域的类。当属性是关联的一部分时，该关联是二元的，由定义该属性定义域的类拥有该属性。
RDF 与 OWL 中的属性是在全局定义的，也就是说，它们对所有词汇表和本体中的所有类可用——不仅对定义它们的词汇表或本体中的类可用，也对其他词汇表和本体（包括被导入的那些）中的类可用。对于未指定定义域或值域的 RDF 属性，该档案允许用户

本体定义元模型（ODM），v1.1　153

===== [原文第 168 页] =====

- 使用一个施加了 «rdfsClass» 构造型的匿名 UML::Class——它或者是表示 rdfs:Resource（类似于 OWL 本体中的 owl:Thing）的 RDFS 库类，或者是表示 rdfs:Class 的 RDFS 库类——来充当"缺失"的定义域端类；以及
- 视情况选用上述二者之一，或使用施加了 «rdfsDatatype» 构造型、表示 rdfs:Literal 的库元素 UML::Datatype，来充当"缺失"的值域端类。
构造型与基类
«rdfProperty»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«namedResource»。
属性
无。
约束
[1] HasIRI: self.identifier->notEmpty()——该属性的 IRI（标识符）是必需的。
[2] 属性不能两次取同一值（即在 UML 中 isUnique=true）。
[3] 属性取值不是有序的（即在 UML 中 isOrdered=false）。
图形表示
在 UML 中表示 RDF 属性的各个方面有若干种备选方式，如下所述。
A. 在 UML 中表示 RDF 属性有三种方式：
1. 作为 UML::Property，其中属性（属性符号）包含在作为其定义域的类之中；该属性的取值类型是其值域。对子属性关系，使用关键字记法"subsets x"，其中 x 是被子集化的属性名（可子集化多个属性）。在这种情况下，属性自身之上的 «rdfProperty» 构造型是可选的，但如果该属性要在 OWL Full 本体中使用，则它是必需的。以这种方式定义的属性可能不可复用，因为每当该属性包含在另一个类中时，它的每次出现都会有一个不同的 UML 标识符，从而成为一个不同的（唯一的）属性定义。
2. 作为 UML::Association，其中属性由一个从定义域到值域单向导航的二元关联表示。必须对该关联应用 «rdfProperty» 构造型；属性名是关联目标端（值域）memberEnd 上角色的名称，并可选地用作该关联的名称。对子属性关系，使用关键字记法"subsets x"（其中 x 是被子集化的属性名，可子集化多个属性），或在两个关联之间使用泛化箭头，并在该泛化上施加 «subPropertyOf» 构造型。泛化方式更受推荐。以这种方式定义的属性可能不可复用，原因同上：每当该属性定义在另一个类上时，它在 UML 中都会有一个不同的标识符。缓解策略见下文。
3. 作为 UML::AssociationClass，其中属性由一个从定义域到值域单向导航的二元关联表示。必须对该关联类应用 «rdfProperty» 构造型，并可选地应用于该关联（若该类未在图中省略）。属性名是关联类的名称以及关联目标端（值域）memberEnd 上角色的名称，并可选地
154　本体定义元模型（ODM），v1.1

===== [原文第 169 页] =====

用作该关联的名称。对子属性关系，使用关键字记法"subsets x"（其中 x 是被子集化的属性名，可子集化多个属性），或在两个关联之间使用泛化箭头，并在该泛化上施加 «subPropertyOf» 构造型。泛化方式更受推荐。
为确保属性复用（RDF 中若有此要求，OWL 中也常被如此期望），属性必须定义在匿名类上，并通过子类与子属性关系等机制彼此关联，且与使用它们的各个类相关联。取自都柏林核心词汇表的一个例子见图 14.9。
B. 未指定定义域的属性被视为定义在某个匿名类上，例如图 14.7 所示。

```
<<rdfsClass>>
hasColor : Color
```

图 14.7 - 未指定定义域的属性 hasColor
从 UML 的视角看，属性在语义上等价于带单向导航的二元关联（"单向"关联）。

```
<<rdfsClass>>          <<rdfsClass>>
+hasColor
Color
<<rdfProperty>>
```

图 14.8 - 未指定定义域的属性 hasColor，替代表示
图 14.8 表明，从匿名类的实例到 Color 的实例之间，经 hasColor 端存在高效的导航，这与 UML 属性完全一样。与匿名类上的属性的唯一区别在于：底层存储库中会有一个以 hasColor 属性为一端的关联；另一端将由该关联自身拥有，并标记为不可导航。
RDF 属性也可以表示为关联类，如图 14.9 所示：
[图：未指定定义域的属性 date——关联类表示，图见原文档]
图 14.9 - 未指定定义域的属性 date——关联类表示
本体定义元模型（ODM），v1.1　155

===== [原文第 170 页] =====

关联类与任何其他类一样，可以拥有属性、关联，并参与泛化。引入 «rdfProperty» 构造型是为了突出这类二元、单向的关联类。图 14.9 所示的例子给出了都柏林核心 date 属性的一个基本定义。Resource 是 RDF Schema 中的顶层类，类似于 owl:Thing；从这样的模型渲染出的 RDF/XML、Turtle、N3 或其他语法不应指定定义域。另外，采用图 14.8 所示的一个空白的、完全未命名的类，也会得到同样的结果。
在本档案其余部分给出的示例中，通常使用以关联类显示属性的记法，但也可以改用其他记法选项。
C. 带定义域的属性定义在对应于该定义域的 UML 类上，且该属性不是从超类型继承而来的。

```
<<rdfsClass>>   <<rdfProperty>>   <<rdfsClass>>
Dog
+chases
<<rdfProperty>>
Chases
```

图 14.10 - 有定义域、未定义值域的属性
通常，UML 模型在同一个类中引入属性并用多重性对其进行限定。这转换为 RDF/OWL 后，就是某个匿名类的全局属性（在 OWL 中也可能转换为 owl:Thing，以及 owl:Thing 各子类上的限制）。为突出显示属性在其上被引入的类中的这些属性（它们将转换为 OWL 中的全局属性），引入了可选构造型 «rdfGlobal»。继承而来的属性在 UML 中通过子集化或重定义加以区分，讨论见下文。
D. 带已定义值域的属性在 UML 中以值域类作为其类型。无值域的属性在 UML 中可以以一个匿名类作为其类型，如图 14.10 所示。
E. 带值域的属性在 UML 中以值域类作为其类型。属性类型显示在属性名后冒号的右侧，如图 14.7 所示。
F. RDF/S 与 OWL 属性子类型化（即 rdfs:subPropertyOf）的记法使用 UML 属性/单向关联子集化、关联类子类型化或泛化/特化。
在 UML 中，属性子集化的一种做法是在类中属性条目的末尾使用"{subsets <超属性名>}"，如图 14.11 所示。

```
<<rdfsClass>>
Dog
follows
chases { subsets follows }
```

图 14.11 - 属性子集化，类属性条目上的记法
或者，对单向关联子集化，可采用图 14.12 给出的表示。
156　本体定义元模型（ODM），v1.1

===== [原文第 171 页] =====

[图：属性子集化，单向关联表示，图见原文档]
图 14.12 - 属性子集化，单向关联表示
对关联类的使用而言，首选图 14.13 所示的表示，它使用带 «rdfsSubPropertyOf» 构造型的 UML 泛化。请注意，«rdfsSubPropertyOf» 可能并非必需——它不改变语义，只是为其自身用法添加约束。
[图：属性子集化，关联类表示，图见原文档]
图 14.13 - 属性子集化，关联类表示
14.2.7.2 替代属性（surrogateProperty）
描述
替代属性（surrogate property）是以 14.2.7.1 所述三种方式之一定义的 RDF 属性的"替身"。替代属性用于这样的图：人们希望在其中展示属性之间的关系，而不想把"所有相关的累赘"（例如定义域类和值域类）拖到这些图上。替代属性有用的例子包括 RDF 或 OWL 中的属性层次结构，以及 OWL 中的复杂限制。
构造型与基类
«surrogateProperty»，基类为 UML::Class。
父构造型
«namedResource»。
属性
无。
约束
[1] 替代属性只能为表示 RDF（或 OWL）基础属性的现有 UML 属性、关联或关联类来定义（这意味着，该替代属性必须在本地或在某个被导入的模型中有一个对应的"真实"属性，才能被视为良构）。

本体定义元模型（ODM），v1.1　157

===== [原文第 172 页] =====

[2] 必须有一个施加了 «surrogateFor» 构造型的依赖，将该替代属性链接到其基础属性定义。
图形记法
图 14.14 给出了为都柏林核心元数据术语（Dublin Core Metadata Terms）date 属性定义替代属性的一个例子，它扩展了图 14.9 给出的定义。
[图：替代属性定义，图见原文档]
图 14.14 - 替代属性定义
替代属性可用于子属性定义之中，如图 14.15 所示。
[图：替代属性使用示例——属性层次结构，图见原文档]
图 14.15 - 替代属性使用示例——属性层次结构
14.2.7.3 surrogateFor
描述
该依赖将替代属性链接到定义了它所替代的那个属性的 UML 元素。
构造型与基类
«surrogateFor»，基类为 UML::Dependency。
158　本体定义元模型（ODM），v1.1

===== [原文第 173 页] =====

父构造型
无。
属性
无。
约束
[1] «surrogateFor» 构造型只能应用于这样的 UML::Dependency：它连接一个由 «surrogateProperty»（或 «surrogateObjectProperty»、«surrogateDatatypeProperty» 或二者在 OWL 中的子类型）施加构造型的 UML::Class，与一个由 «rdfProperty»（或等价的 OWL 属性构造型）施加构造型的 UML::Property、UML::Association 或 UML::AssociationClass。该依赖必须从替代属性可导航到它所代表的基础属性。
14.2.7.4 RDF 全局属性
描述
这是一个可选构造型，应用于施加了 «rdfProperty» 的单向关联类、关联或属性之上，表示该属性是全局定义的，即：拥有该属性或该关联不可导航端的那个类，是引入该类属性的类，也就是说，该属性不是从超类继承而来的。
构造型与基类
«rdfGlobal»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
[1] 被施加构造型的属性必须位于某个匿名类上（在 OWL 中也可能位于 owl:Thing 的实例上），或位于某个单向关联的关联类上，且该关联的不可导航端是一个匿名类。
14.2.7.5 Domain 属性（定义域属性）
描述
rdfs:domain 表示：以给定属性 P 为谓语的那些三元组，其主语所指称的 RDF 资源是该 domain（定义域）所指称的类的实例。当一个属性有多个定义域时，以 P 为谓语的三元组的主语所指称的资源，是由这些 rdfs:domain 属性所陈述的全部类的实例（在 OWL 中，这通常被视为一个匿名类，表示所有被称为处于该属性定义域之中的类的交）。
构造型与基类
«domain»，基类为 UML::Dependency。

本体定义元模型（ODM），v1.1　159

===== [原文第 174 页] =====

父构造型
无。
属性
无。
约束
[1] 仅适用于由 «rdfsClass»（或其任一子类型，如 «owlClass»）施加构造型的类与由 «surrogateProperty»（或等价的 OWL 构造型）施加构造型的类之间的依赖。
[2] 施加了 «domain» 的依赖，其客户端（client）是由 «surrogateProperty» 施加构造型的类，其供应端（supplier）是由 «rdfsClass» 施加构造型的类。
图形记法
[图：«domain» 构造型使用示例，图见原文档]
图 14.16 - «domain» 构造型使用示例
14.2.7.6 Range 属性（值域属性）
描述
rdfs:range 表示给定属性 P 的取值是该 range（值域）所指称的类的实例。当一个属性有多个 rdfs:range 属性时，以 P 为谓语的三元组的宾语所指称的资源，是由这些 rdfs:range 属性所陈述的全部类的实例。（在 OWL 中，这通常被视为一个匿名类，表示所有值域类的交。）
构造型与基类
«range»，基类为 UML::Dependency。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «rdfsClass» 或 «rdfsDatatype»（或其任一子类型，如 «owlClass»）施加构造型的类与由 «surrogateProperty»（或等价的 OWL 构造型）施加构造型的类之间的依赖。
[2] 施加了 «range» 的依赖，其客户端（client）是由 «surrogateProperty» 施加构造型的类，其供应端（supplier）是由 «rdfsClass» 或 «rdfsDatatype» 施加构造型的类。
160　本体定义元模型（ODM），v1.1
===== [原文第 175 页] =====

图形记法
[图：«range» 构造型记法，图见原文档]
图 14.17 - «range» 构造型记法
14.2.7.7 RDF subPropertyOf 属性
描述
rdfs:subPropertyOf 用于特化 RDF 属性，与类的泛化/特化类似，它表示子属性外延的所有实例都是超属性外延的实例。若使用该构造，进一步的讨论与表示选项见上文。
构造型与基类
«subPropertyOf»，基类为 UML::Generalization。
父构造型
无。
属性
无。
约束
[1] 若与 OWL 档案一起使用，泛化两端的关联类必须施加 «rdfProperty» 或 «surrogateProperty»，或 «objectProperty»、«datatypeProperty»、«surrogateObjectProperty» 或 «surrogateDatatypeProperty» 构造型。
[2] 在 OWL DL 中，施加了 «objectProperty» 或 «datatypeProperty»（或其替代构造型）构造型的关联类可以特化施加了 «rdfProperty»（或其替代构造型）构造型的类，但反之不然。
14.2.8 容器与集合
与 10.7 给出的定义相关联的构造型，大多数定义在附录 A（"RDF 与 OWL 的基础库（M1）"）之中，包括清单（list）相关构造型。
14.2.8.1 容器成员属性
描述
rdfs:ContainerMembershipProperty 提供了一种在 RDF 中定义有序属性并将其链接到指定容器的机制。该属性的实例包括 rdf:_1、rdf:_2、rdf:_3……，用于陈述该属性的宾语是被指定为主语的那个容器的成员（见 10.7.5）。

本体定义元模型（ODM），v1.1　161

===== [原文第 176 页] =====

构造型与基类
«containerMembershipProperty»，基类为 UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
无。
14.2.9 带标签与命名的资源
RDF 中的若干一等元素可以带标签，并可通过 IRI 来标识。与元素上的 UML"name"属性不同，同一个模型元素可以关联任意语言的多个标签，包括含有空格或特殊字符的标签——这些可能不被允许用作 UML 元素名。RDF 与 OWL 中的任何一等元素也都可以（而且往往必须）有一个 IRI（标识符），它可能与文档（或 RDF 源）处于同一命名空间，也可能不处于同一命名空间。这些一等元素包括可从图中某个非空白节点、非字面量的节点引用的任何元素。为确保表示此类资源的所有构造型对标签与名字（标识符）使用相同的属性，另外引入了两个抽象构造型：«labeledResource» 与 «namedResource»。这些构造型及其子类型如图 14.18 所示。
162　本体定义元模型（ODM），v1.1

===== [原文第 177 页] =====

[图：带标签与命名的资源，图见原文档]
图 14.18 带标签与命名的资源
14.2.9.1 带标签资源
描述
RDF 图中的任何资源都可以用 rdfs:label 加标签。该构造型提供了这样的能力：使用同一个唯一的属性，为使用 RDF 档案的任何适当元素可选地添加标签。这个可选的 label 构造型是达成同一目的的另一途径，可替代"使用施加了 «label» 构造型的依赖，连同施加了 «literal» 构造型的文字字符串或实例规格"的做法。请注意，这种"快捷"的标签标签值（tagged value）选项不支持多语言标签（使用 «label» 依赖加 «literal» 的方式则提供这种支持），除非把语言编码为标签自身的一部分。

本体定义元模型（ODM），v1.1　163

===== [原文第 178 页] =====

注释属性（例如 skos:prefLabel）可用于为模型中的任何资源创建多个更复杂的多语言标签。
构造型与基类
«labeledResource»，这是一个抽象构造型，基类为 UML::Element。
父构造型
«resource»。
属性
- label: String [0..*]——表示标签的零个或多个字符串。
约束
无。
14.2.9.2 命名资源
描述
RDF 图中的任何节点都可以经由 IRI 标识。该构造型提供了这样的能力：使用同一个属性，为使用 RDF 档案的任何适当元素可选地添加 IRI。
当被引用节点属于某个外部本体时，这一能力尤其重要，例如在 OWL 中引用（而非导入）其他本体中的元素作为某个属性的值域时，或在扩展被导入或被引用词汇表与本体中的类而不创建这些类的本地副本时。换言之，在任何无法从词汇表或本体的上下文自动计算出该元素 IRI 的场景中，都需要这一能力。如果该元素是当前词汇表或本体的一部分，或者是 UML 模型上下文中可获得的被导入或被引用模型的一部分，则该标识符是可选的；否则并非可选。
构造型与基类
«namedResource»，这是一个抽象构造型，基类为 UML::Element。
父构造型
«labeledResource»。
属性
- identifier: IRI [0..1]——该资源的可选标识符。
约束
[1] 表示 identifier 取值的元素必须由 «IRI» 施加构造型。
[2] IRI 的 specification（对 InstanceSpecification 而言）或 value（对 LiteralString 而言），若存在，必须符合 RFC 3987 中定义的字符编码（必要时包括转义序列），并须由 «IRI» 施加构造型。
164　本体定义元模型（ODM），v1.1

===== [原文第 179 页] =====

14.3 OWL 的 UML 档案
本小节规定了 OWL 的 UML 档案。它松散地按 OWL 元模型的结构来组织，并对各节做了重新排序，以便于理解和使用。
14.3.1 OWL 档案包
以下各小节规定了构成 OWL 的 UML2 档案的构造型集合、构造型属性及其他元素。如图 14.19 所示，OWL 档案包为该档案提供容器，并导入 «rdf» 档案。

```
<<profile>>
RDF
(from org.omg.odm)
Imports
<<profile>>
OWL
(from org.omg.odm)
```

图 14.19 - 万维网本体语言（OWL）档案包
14.3.2 OWL 本体
描述
一个 OWL 本体由零个或多个可选的本体头（通常至多一个）构成，本体头可以包括一组本体属性（如 owl:Imports 语句），此外还有任意数量的类公理、属性公理以及关于个体的事实。
在 UML 表示中，我们通过特化 «rdfDocument» 来捕获部分头部构造。其余的则规约为本体属性与注释属性，定义见下文。
构造型与基类
«owlOntology»，基类为 UML::Package。
父构造型
«rdfDocument»。
属性
无。
约束
[1] 由 «owlOntology» 施加了构造型的包中，所有类（关联类除外）都必须由 «rdfsClass» 或 «owlClass»（或适当的子类）施加构造型。

本体定义元模型（ODM），v1.1　165

===== [原文第 180 页] =====

[2] 对打算支持 OWL DL 的应用而言，由 «owlOntology» 施加了构造型的包中，所有类（关联类除外）都必须由 «owlClass»（或其某个子类）施加构造型。
14.3.3 OWL 注释属性
OWL 注释属性在很大程度上对应于 RDF 或本档案中定义的其他构造型属性，不过用户也可以定义自己的注释属性。
14.3.3.1 注释属性
描述
«annotationProperty» 表示 OWL 中用户自定义注释属性构成的类（大致对应于 11.4.1）。OWL 注释可应用于任何本体元素（例如本体、类、属性、个体）。
构造型与基类
«annotationProperty»，基类为 UML::AssociationClass、UML::Property 与 UML::Association。
父构造型
«rdfProperty»。
属性
无。
约束
无。
14.3.3.2 owl:versionInfo
描述
owl:versionInfo 属性通常取一个字符串，提供关于它所应用于的元素版本的信息，例如 RCS/CVS 关键字。除 RDF(S) 模型论所赋予的含义之外，它不对本体的逻辑含义作出任何贡献。
虽然它通常用于就本体作出陈述，但也可应用于任何 OWL 构造的实例。例如，可以把 owl:versionInfo 属性应用于由 «owlClass» 施加构造型的类，或应用于 RDFStatement 类的实例。
构造型与基类
无构造型；实现为它所描述的构造型或模型库类的 UML 属性。
- versionInfo: String [0..*]——含版本信息的字符串。
父构造型
无。
属性
无。
166　本体定义元模型（ODM），v1.1

===== [原文第 181 页] =====

约束
无。
图形表示
就本体而言，对由 «owlOntology» 或 «rdfDocument» 施加了构造型的包，可使用常规的构造型记法，属性值以花括号指定在构造型标签之下（脚注 4），如图 14.20 所示。

```
<<rdfDocument>>
{ versionInfo = "1.1" }
MyOntology
```

图 14.20 - 应用于本体或 RDF 文档的 versionInfo 的表示
（脚注 4：构造型属性遵循《Unified Modeling Language: (UML) Superstructure》Profiles 章中定义的构造型记法的澄清与细化，http://www.omg.org/spec/UML。）
14.3.4 OWL 本体属性
OWL 本体属性与注释属性类似，都支持对 OWL 本体的注释。«owlOntologyProperty» 构造型可应用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包上的属性，并且应以另一个同样施加了构造型的包作为其类型。
OWL 提供了若干内建本体属性，也允许用户定义此类属性。用户在定义本体属性时可自行斟酌，视情况选用 UML::Property 或 UML::Constraint 作为基类。
14.3.4.1 owl:OntologyProperty
描述
owl:OntologyProperty 表示 OWL 中本体属性构成的类，包括内建的和用户定义的，对应于 11.4.4。
用户定义的本体属性是定义在 «owlOntology» 或 «rdfDocument» 构造型之上的属性，只能应用于具有这些构造型的包之间。
构造型与基类
«owlOntologyProperty»，基类为 UML::Property 与 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于 «owlOntology» 或 «rdfDocument» 的属性。

本体定义元模型（ODM），v1.1　167

===== [原文第 182 页] =====

[2] 施加了 «owlOntologyProperty» 的属性，其类型必须由 «owlOntology» 或 «rdfDocument» 施加构造型。
14.3.4.2 owl:backwardCompatibleWith
描述
owl:backwardCompatibleWith 引用另一个本体，将指定本体标识为先前版本，并进一步表明当前本体与之向后兼容。
构造型与基类
«backwardCompatibleWith»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。
[2] 新版本中与先前版本中的类和属性同名的类和属性，必须等价于或扩展先前版本中的那些类和属性。
[3] 较晚的版本必须在逻辑上与较早的版本一致。
[4]（语义）较晚版本中的标识符在较早版本中具有相同的解释。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.21 所示。

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.2" }            { versionInfo = "1.1" }
<<backwardCompatibleWith>>
MyNewOntology                      MyOntology
```

图 14.21 - owl:backwardCompatibleWith 的构造型表示
14.3.4.3 owl:imports
描述
owl:imports 引用另一个包含定义的 OWL 本体，该本体的含义被视为导入方本体含义的一部分。每个引用由一个 IRI 构成，指明从何处导入该本体。
168　本体定义元模型（ODM），v1.1

===== [原文第 183 页] =====

构造型与基类
«owlImports»，基类为 UML::PackageImports。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的导入。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向被导入的本体，如图 14.22 所示。

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.1" }            AnotherOntology
<<owlImports>>
MyOntology
```

图 14.22 - owl:imports 的构造型表示
14.3.4.4 owl:incompatibleWith
描述
owl:incompatibleWith 表示包含它的本体是被引用本体的较晚版本，但不一定与之向后兼容。本质上，这使本体作者能够规定：若不验证与指定本体的一致性，文档就不能升级。
构造型与基类
«incompatibleWith»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。

本体定义元模型（ODM），v1.1　169

===== [原文第 184 页] =====

图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.23 所示。

```
<<rdfDocument>>   <<incompatibleWith>>   <<rdfDocument>>
{ versionInfo = "1.2" }                  { versionInfo = "1.1" }
MyNewOntology                            MyOntology
```

图 14.23 - owl:incompatibleWith 的构造型表示
注：虽然在这种情形下去掉箭头、使关系成为双向的似乎有道理，但在 RDF、RDF Schema 与 OWL 中，所有 RDF 图因而所有这类关系都是单向的。利用这一表示的应用可以自行决定是否允许用户指明希望某个特定的 «incompatibleWith» 实例是双向的：去掉箭头并使用单条虚线；但对这种记法的解释仍应是两个 «incompatibleWith» 实例。
14.3.4.5 owl:priorVersion
描述
owl:priorVersion 将指定本体标识为包含它的本体的先前版本。除 RDF(S) 模型论所赋予的含义外，这在模型论语义中没有含义。不过，软件可以用它按版本组织本体。
由于缺乏语义，对这个特定的 OWL 属性没有明显可复用或可施加构造型的 UML 元素。不过，鉴于该属性的用意与 «backwardCompatibleWith» 相似但强度稍弱，故采用相同的基类。
构造型与基类
«priorVersion»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 仅适用于由 «owlOntology» 或 «rdfDocument» 施加了构造型的包之间的约束。
图形表示
在两个实例之间画带构造型标签的虚线，箭头指向较早的版本，如图 14.24 所示。
170　本体定义元模型（ODM），v1.1
===== [原文第 185 页] =====

```
<<rdfDocument>>                    <<rdfDocument>>
{ versionInfo = "1.2" }            { versionInfo = "1.1" }
<<priorVersion>>
MyNewOntology                      MyOntology
```

图 14.24 - owl:priorVersion 的构造型表示
14.3.5 类表达式
类提供了一种抽象机制，用于识别一组资源之间的共同特征。与 RDF 类一样，每个 OWL 类都与一个个体集合相关联，该集合称为类外延。类外延中的个体称为该类的实例。类具有一个内涵意义（即底层概念），它与类外延相关但不相等。因此，两个类可以有相同的类外延，却仍是不同的类（例如表示"晨星"与"暮星"的类）。
类描述（class description）是 [OWL S&AS] 中对类公理基本构件所用的术语。一个类描述或通过类名、或通过规定某个未命名匿名类的类外延来描述一个 OWL 类。OWL 区分六种类描述：
1. 类标识符（一个 IRI）
2. 对个体的穷举枚举，这些个体共同构成一个类的实例
3. 属性限制
4. 两个或更多类描述的交
5. 两个或更多类描述的并
6. 一个类描述的补
第一类型特殊之处在于，它通过类名（语法上表示为一个 IRI）来描述类。其余五种类描述通常通过在类外延上施加约束来描述一个匿名类。它们由一组 RDF 三元组构成，其中一个空白节点表示被描述的类。该空白节点有一个 type 属性，其取值为 «owlClass»。但请注意，多个类描述可以应用于同一个类，因此这些匿名类最终也可以被命名。
第 2 至第 6 类型的类描述分别描述：恰好包含所枚举个体的类（第 2 类型）、由满足某个特定属性限制的全部个体构成的类（第 3 类型）、或满足类描述布尔组合的类（第 4、5、6 类型）。交、并、补可分别视为逻辑运算符 AND、OR 与 NOT。后四种类型的类描述会导致嵌套的类描述，因而理论上可以导致任意复杂的类描述。实践中，嵌套层级通常是有限的。
OWL 类描述的构造型在下文给出。
14.3.5.1 OWLClass
描述
owl:Class 通过类名描述一个类，对应于 11.3.1。

本体定义元模型（ODM），v1.1　171

===== [原文第 186 页] =====

注：owl:Class 被定义为 rdfs:Class 的子类。设立单独的 OWL 类构造的理由在于 OWL DL（因而也包括 OWL Lite）上的限制，这些限制意味着并非所有 RDFS 类都是合法的 OWL DL 类。在 OWL Full 中这些限制不存在，因此在 OWL Full 中 owl:Class 与 rdfs:Class 等价。
构造型与基类
«owlClass»，基类为 UML::Class
父构造型
«rdfsClass»
属性
- isDeprecated: Boolean [0..1]——提供一个附加注释，表明某个类定义已被弃用。
约束
无。
14.3.5.2 EnumeratedClass（枚举类）
描述
«enumeratedClass» 通过枚举作为该类成员的个体集合（或 UML 实例规格）来描述一个类，对应于 11.3.3。
构造型与基类
«enumeratedClass»，基类为 UML::Class。
父构造型
«owlClass»
属性
- isComplete: Boolean [0..1]——表明所枚举的个体集合是否完整，即它是否为该类提供了一个完整的规约。
约束
无。
14.3.5.3 属性限制
描述
在 OWL 中，可以通过限制对象属性或数据属性的可能取值来构成类表达式。这类类表达式分为两大类：(1) 数量限制或基数限制，限制某个特定属性可能的取值个数；(2) 取值限制，提供对属性表达式表达全称量化与存在量化、陈述特定取值约束以及定义自反属性表达式的手段。
172　本体定义元模型（ODM），v1.1

===== [原文第 187 页] =====

本小节给出 OWL 2 中可用限制表达式所需的一组构造型。如上所述，其中包括一个表示限制类表达式的施加构造型的 UML 类，以及若干为进一步限定该限制而施加构造型的依赖。文中提供了大量示例以阐明其预期用法，包括相应的 RDF/XML 序列化的 OWL。虽然某些限制在本质上可以相当简单，类似于 UML 的多重性表达式，但大多数在实践中通常更为复杂。在很多情况下，模式是使用限制连同其他种类的类表达式共同构建的。我们提供了复杂度递增的示例，以帮助实现者理解如何也能用 ODM 构造型构建此类表达式。
构造型与基类
«owlRestriction»，基类为 UML::Class
«allValuesFrom»、«hasValue»、«onClass»、«onDataRange»、«onDatatype»、«onProperties»、«onProperty» 与 «someValuesFrom»，基类为 UML::Dependency。
父构造型
«owlClass» 是 «owlRestriction» 的父构造型
属性
以下是 «owlRestriction» 上的属性：
- cardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定精确基数。
- hasSelf: Boolean [0..1]——以某个特定属性的限制类的形式规定局部自反性，例如一个自调节过程（self-regulating process）的类，将类表达式的成员与该类表达式自身关联起来。
- maxCardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定基数的上限（即至多 n）。
- minCardinality: UnlimitedNatural [0..1]——为该限制所适用的属性规定基数的下限（即至少 n）。
约束
[1]（语义）在给定类表达式中，限制类的实例恰好是满足该限制的全部实例。
基数限制的图形记法
与 RDF 中一样，在 OWL 中假定一个类的任何实例对某个特定属性都可以有任意数量（零个或更多）的取值。若要将某属性设为必需（至少一个）、只允许该属性取特定数量的值、或要求某属性必须不出现，可以使用基数限制。OWL 提供了若干构造，用于在类上下文中局部地限制属性的基数。
这些构造可用于创建由符合该限制的属性取值构成的类表达式，即该属性至少、至多或恰好有某个数量的个体或字面量取值。
图 14.25 给出了一个简单的例子，创建一个由恰好有一种颜色的个体构成的限制类，以及另一个由具有不止一种颜色的个体构成的限制类。请注意，命名类 SingleColoredThing 与该限制类之间的关系被建模为等价关系，这意味着属于该限制类是成为 SingleColoredThing 的充分必要条件。

本体定义元模型（ODM），v1.1　173

===== [原文第 188 页] =====

[图：使用属性关联记法的带等价关系的基数限制，图见原文档]
图 14.25 - 使用属性关联（Association）记法的带等价关系的基数限制
与图 14.25 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;ColoredThing"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColoredThing"/>
<owl:Class rdf:about="&re;MultiColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">2</owl:minCardinality>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
<owl:Class rdf:about="&re;SingleColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:cardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:cardinality>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

图 14.26 描绘了 OWL 中的一个常见模式，用于表示：为使一个个体被视为某个特定类的成员，它必须对该类的某些属性至少有一个取值。
174　本体定义元模型（ODM），v1.1

===== [原文第 189 页] =====

[图：使用属性关联类记法的带子类关系的 owl:minCardinality 属性限制，图见原文档]
图 14.26 - 使用属性关联类（AssociationClass）记法的带子类关系的 owl:minCardinality 属性限制
与图 14.26 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasFlowerForm">
<rdfs:range rdf:resource="&re;FlowerForm"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasPetalForm">
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
<rdfs:range rdf:resource="&re;PetalForm"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FlowerForm"/>
<owl:Class rdf:about="&re;PetalForm"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

除基本基数限制外，OWL 2 还提供了进一步用特定类与数据范围来限定基数的能力，分别用于对象属性与数据属性上的限制。例如，假设不为对本体的用例

本体定义元模型（ODM），v1.1　175

===== [原文第 190 页] =====

重要的每一种开花植物特征都显式创建一个"has<Characteristic>"属性，而是创建一个可多次复用的更高层的"has characteristic"属性。若要规定每个开花植物类型必须至少有一种花色，所需的替代建模模式如图 14.27 所示。
[图：使用属性关联类记法的带子类关系的 owl:minQualifiedCardinality 属性限制，图见原文档]
图 14.27 - 使用属性关联类记法的带子类关系的 owl:minQualifiedCardinality 属性限制
与图 14.27 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasCharacteristic">
<rdfs:range rdf:resource="&re;Characteristic"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;BloomColor">
<rdfs:subClassOf rdf:resource="&re;Characteristic"/>
<rdfs:subClassOf rdf:resource="&re;Color"/>
</owl:Class>
<owl:Class rdf:about="&re;Characteristic"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasCharacteristic"/>
<owl:onClass rdf:resource="&re;BloomColor"/>
<owl:minQualifiedCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minQualified-
Cardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

176　本体定义元模型（ODM），v1.1

===== [原文第 191 页] =====

全称量化（所有取值）限制的图形表示
owl:allValuesFrom 类表达式是支持全称量化的 OWL 内建构造。换言之，包含 owl:allValuesFrom 的限制规定了一个类或数据范围：所考察属性的所有取值要么是被描述类的成员，要么是指定数据范围内的数据值。
与 RDF/S 档案中属性所用表示保持一致，这里提供了几种表示方法。首先，我们可以用单向关联风格的属性来展示同样的内容，如图 14.28 所示。
[图：使用属性单向关联记法的带等价关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.28 - 使用属性单向关联记法的带等价关系的 owl:allValuesFrom 属性限制
与图 14.28 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;ColoredThing"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;BrightColor"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColoredThing"/>
<owl:Class rdf:about="&re;BrightColoredThing">
<owl:equivalentClass>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasColor"/>
<owl:allValuesFrom rdf:resource="&re;BrightColor"/>
</owl:Restriction>
</owl:equivalentClass>
</owl:Class>
```

在图 14.28 中，该限制被显式定义为与命名类 BrightColoredThing 逻辑等价。
图 14.29 描绘了一个类似的模式，这里用它来定义这样一个开花植物集合：其颜色必须是英国皇家园艺学会（Royal Horticultural Society）分类方案所规定的红色颜色集合的成员。

本体定义元模型（ODM），v1.1　177

===== [原文第 192 页] =====

[图：使用属性关联类记法的带子类关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.29 - 使用属性关联类记法的带子类关系的 owl:allValuesFrom 属性限制
与图 14.29 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSRedColor">
<rdfs:subClassOf rdf:resource="&re;Color"/>
</owl:Class>
<owl:Class rdf:about="&re;FloweringPlantTypeWithRedBlooms">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom rdf:resource="&re;RHSRedColor"/>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

178　本体定义元模型（ODM），v1.1

===== [原文第 193 页] =====

迄今给出的示例展示的都是由简单命名类指定取值的单一限制。实践中，本体经常包含使用多个限制连同其他构造定义的复杂类表达式。例如，我们可以用一个更宽的集合替换单一的颜色定义来源，如图 14.30 所示。
[图：使用类表达式作为限制目标的带子类关系的 owl:allValuesFrom 属性限制，图见原文档]
图 14.30 使用类表达式作为限制目标的带子类关系的 owl:allValuesFrom 属性限制
与图 14.30 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasBloomColorPattern">
<rdfs:range rdf:resource="&re;ColorPattern"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType "/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;ASAColor"/>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColorPattern"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSColor"/>
```

本体定义元模型（ODM），v1.1　179

===== [原文第 194 页] =====

```
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
```

在这种情况下，可用来描述杜鹃花花色的颜色只能来自英国皇家园艺学会定义的颜色，或美国杜鹃花学会（Azalea Society of America）定义的颜色。
图 14.31 展示了另一个典型的 OWL 模式，它把等价关系与类表达式及限制结合使用来定义给定的类。该示例比图 14.30 中的示例更精确地规定了 RHSFloweringPlantType 类的定义，在需要精确分类的场合可能很有用。
[图：带等价关系的 owl:allValuesFrom 属性限制，展示一个典型的复杂类表达式，图见原文档]
图 14.31 - 带等价关系的 owl:allValuesFrom 属性限制，展示一个典型的复杂类表达式
与图 14.31 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;FloweringPlantType"/>
<owl:Class rdf:about="&re;RHSColor"/>
<owl:Class rdf:about="&re;RHSFloweringPlantType">
```

180　本体定义元模型（ODM），v1.1
===== [原文第 195 页] =====

```
<owl:equivalentClass>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;FloweringPlantType"/>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom rdf:resource="&re;RHSColor"/>
</owl:Restriction>
</owl:intersectionOf>
</owl:Class>
</owl:equivalentClass>
</owl:Class>
```

存在量化（某些取值）与特定取值（has value）限制的图形表示
与 owl:allValuesFrom 类似，owl:someValuesFrom 是一个内建 OWL 属性，将限制类链接到一个类描述或一个数据范围。包含 owl:someValuesFrom 约束的限制用于描述这样一个类或数据范围：所考察属性至少有一个取值是该类描述之类外延的成员，或是指定数据范围内的数据值。换言之，它定义了一个由个体 x 构成的类：存在至少一个 y（或是该类描述的实例，或是该数据范围的取值），使得对 (x,y) 是 P 的实例。这并不排除 P 还存在其他实例 (x,y')，其中 y' 不属于该类描述或数据范围。
取值约束 owl:hasValue 是一个内建 OWL 属性，将限制类链接到取值 V，V 可以是个体或数据值（在 OWL Full 中还可以是类）。包含 owl:hasValue 约束的限制描述了一个由所有这样的个体构成的类：所考察属性对这些个体至少有一个在语义上等于 V 的取值（也可以有其他取值）。
owl:someValuesFrom 与 owl:hasValue 的图形记法类似于上文为 owl:allValuesFrom 所示的记法。图 14.32 包含每种限制的示例，用于另一个常见模式。这里，Azalea（杜鹃花）被定义为对 hasBloomColorPattern 至少有一个由 ASAColorPattern 类指定的取值。SingleColoredAzalea 必须具有纯色（solid）颜色模式且恰好有一种花色。

本体定义元模型（ODM），v1.1　181

===== [原文第 196 页] =====

[图：owl:someValuesFrom 与 owl:hasValue 的属性限制，图见原文档]
图 14.32 - owl:someValuesFrom 与 owl:hasValue 的属性限制
与图 14.32 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasBloomColor">
<rdfs:range rdf:resource="&re;Color"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:ObjectProperty rdf:about="&re;hasBloomColorPattern">
<rdfs:range rdf:resource="&re;ColorPattern"/>
<rdfs:domain rdf:resource="&re;FloweringPlantType"/>
</owl:ObjectProperty>
<owl:Class rdf:about="&re;ASAColor"/>
<owl:Class rdf:about="&re;ASAColorPattern">
<rdfs:subClassOf rdf:resource="&re;ColorPattern"/>
</owl:Class>
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
```

182　本体定义元模型（ODM），v1.1

===== [原文第 197 页] =====

```
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;Color"/>
<owl:Class rdf:about="&re;ColorPattern"/>
<owl:Class rdf:about="&re;FloweringPlantType">
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:minCardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:minCardinality>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;RHSColor"/>
<owl:Class rdf:about="&re;SingleColoredAzalea">
<owl:equivalentClass>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:hasValue rdf:resource="&re;solid"/>
</owl:Restriction>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:cardinality rdf:datatype="&xsd;nonNegativeInteger">1</owl:cardinality>
</owl:Restriction>
</owl:intersectionOf>
</owl:Class>
</owl:equivalentClass>
<rdfs:subClassOf rdf:resource="&re;Azalea"/>
</owl:Class>
<owl:NamedIndividual rdf:about="&re;solid">
<rdfs:label>solid colored, also called self</rdfs:label>
<rdf:type rdf:resource="&re;ColorPattern"/>
</owl:NamedIndividual>
```

OWL 本体中数据属性常用的图形记法与模式类似于上文为对象属性给出的那些。图 14.33 包含使用典型模式的示例数据限制，并在若干元素上显示了标签细节。这里的示例表明，杜鹃花偏好温和气候与全荫环境。

本体定义元模型（ODM），v1.1　183

===== [原文第 198 页] =====

[图：owl:allValuesFrom 与 owl:hasValue 的数据属性限制，图见原文档]
图 14.33 - owl:allValuesFrom 与 owl:hasValue 的数据属性限制
与图 14.33 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:DatatypeProperty rdf:about="&re;prefersAmountOfLight">
<rdfs:label>prefers amount of light</rdfs:label>
<rdfs:range rdf:resource="&re;LightRequirement"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:DatatypeProperty>
<owl:DatatypeProperty rdf:about="&re;prefersTemperatureRange">
<rdfs:label>prefers temperature range</rdfs:label>
<rdfs:range rdf:resource="&re;ClimateZone"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:DatatypeProperty>
<owl:Class rdf:about="&re;Azalea">
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersTemperatureRange"/>
<owl:allValuesFrom rdf:resource="&re;USDAModeratePlantHardinessZone"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersAmountOfLight"/>
<owl:hasValue rdf:datatype="&xsd;string">full shade</owl:hasValue>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
```

184　本体定义元模型（ODM），v1.1

===== [原文第 199 页] =====

```
</owl:Class>
<owl:Class rdf:about="&re;PlantType">
<rdfs:label>plant type</rdfs:label>
</owl:Class>
<rdfs:Datatype rdf:about="&re;ClimateZone">
<rdfs:label>climate zone</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;SunsetGardenZone"/>
<rdf:Description rdf:about="&re;USDAPlantHardinessZone"/>
</owl:unionOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;LightRequirement">
<rdfs:label>light need or requirement</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:oneOf>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">filtered sun</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">full shade</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">full sun</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">partial shade</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">partial sun</rdf:first>
<rdf:rest rdf:resource="&rdf;nil"/>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</owl:oneOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;SunsetGardenZone">
<rdfs:label>Sunset Garden Zone</rdfs:label>
</rdfs:Datatype>
<rdfs:Datatype rdf:about="&re;USDAModeratePlantHardinessZone">
<rdfs:label>USDA moderate plant hardiness zone</rdfs:label>
<owl:equivalentClass>
<rdfs:Datatype>
<owl:oneOf>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 6a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 6b</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
```

本体定义元模型（ODM），v1.1　185

===== [原文第 200 页] =====

```
<rdf:first rdf:datatype="&xsd;string">Zone 7a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 7b</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 8a</rdf:first>
<rdf:rest>
<rdf:Description>
<rdf:type rdf:resource="&rdf;List"/>
<rdf:first rdf:datatype="&xsd;string">Zone 8b</rdf:first>
<rdf:rest rdf:resource="&rdf;nil"/>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</rdf:rest>
</rdf:Description>
</owl:oneOf>
</rdfs:Datatype>
</owl:equivalentClass>
</rdfs:Datatype>
```

OWL 2 提供了对数据范围作进一步细化的设施，如图 14.34 所示。该图包含使用常见模式的数据限制示例，并在若干元素上显示了标签细节。这里的示例表明，杜鹃花偏好温和气候与全荫环境。
[图：对 owl:someValuesFrom 使用细化数据范围的数据属性限制，图见原文档]
图 14.34 - 对 owl:someValuesFrom 使用细化数据范围的数据属性限制
与图 14.34 相对应的 RDF/XML 序列化 OWL 为：

```
<owl:ObjectProperty rdf:about="&re;hasAverageLandscapeSize">
<rdfs:label>has average landscape size</rdfs:label>
<rdfs:range rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:domain rdf:resource="&re;PlantType"/>
</owl:ObjectProperty>
<owl:DatatypeProperty rdf:about="&re;growsToAverageHeight">
```

186　本体定义元模型（ODM），v1.1

===== [原文第 201 页] =====

```
<rdf:type rdf:resource="&owl;FunctionalProperty"/>
<rdfs:label>grows to an average height in feet</rdfs:label>
<rdfs:domain rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:range rdf:resource="&xsd;integer"/>
</owl:DatatypeProperty>
<owl:DatatypeProperty rdf:about="&re;growsToAverageWidth">
<rdf:type rdf:resource="&owl;FunctionalProperty"/>
<rdfs:label>grows to an average width in feet</rdfs:label>
<rdfs:domain rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:range rdf:resource="&xsd;integer"/>
</owl:DatatypeProperty>
<owl:Class rdf:about="&re;AverageAzaleaLandscapeSize">
<rdfs:label>average azalea landscape size</rdfs:label>
<rdfs:subClassOf rdf:resource="&re;AverageLandscapeSize"/>
<rdfs:subClassOf>
<owl:Class>
<owl:intersectionOf rdf:parseType="Collection">
<owl:Restriction>
<owl:onProperty rdf:resource="&re;growsToAverageHeight"/>
<owl:someValuesFrom>
<rdfs:Datatype>
<owl:onDatatype rdf:resource="&xsd;integer"/>
<owl:withRestrictions rdf:parseType="Collection">
<rdf:Description>
<xsd:minInclusive rdf:datatype="&xsd;integer">3</xsd:min-
Inclusive>
</rdf:Description>
<rdf:Description>
<xsd:maxInclusive rdf:datatype="&xsd;integer">5</xsd:max-
Inclusive>
</rdf:Description>
</owl:withRestrictions>
</rdfs:Datatype>
</owl:someValuesFrom>
</owl:Restriction>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;growsToAverageWidth"/>
<owl:someValuesFrom>
<rdfs:Datatype>
<owl:onDatatype rdf:resource="&xsd;integer"/>
<owl:withRestrictions rdf:parseType="Collection">
<rdf:Description>
<xsd:minInclusive rdf:datatype="&xsd;integer">4</xsd:min-
Inclusive>
</rdf:Description>
<rdf:Description>
<xsd:maxInclusive rdf:datatype="&xsd;integer">6</xsd:max-
Inclusive>
</rdf:Description>
</owl:withRestrictions>
</rdfs:Datatype>
</owl:someValuesFrom>
</owl:Restriction>
```

本体定义元模型（ODM），v1.1　187

===== [原文第 202 页] =====

```
</owl:intersectionOf>
</owl:Class>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;AverageLandscapeSize">
<rdfs:label>average landscape size</rdfs:label>
</owl:Class>
<owl:Class rdf:about="&re;Azalea">
<rdfs:label>azalea</rdfs:label>
<rdfs:subClassOf rdf:resource="&re;FloweringPlantType"/>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersTemperatureRange"/>
<owl:allValuesFrom rdf:resource="&re;USDAModeratePlantHardinessZone"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;prefersAmountOfLight"/>
<owl:hasValue rdf:datatype="&xsd;string">full shade</owl:hasValue>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasAverageLandscapeSize"/>
<owl:allValuesFrom rdf:resource="&re;AverageAzaleaLandscapeSize"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColorPattern"/>
<owl:someValuesFrom rdf:resource="&re;ASAColorPattern"/>
</owl:Restriction>
</rdfs:subClassOf>
<rdfs:subClassOf>
<owl:Restriction>
<owl:onProperty rdf:resource="&re;hasBloomColor"/>
<owl:allValuesFrom>
<owl:Class>
<owl:unionOf rdf:parseType="Collection">
<rdf:Description rdf:about="&re;ASAColor"/>
<rdf:Description rdf:about="&re;RHSColor"/>
</owl:unionOf>
</owl:Class>
</owl:allValuesFrom>
</owl:Restriction>
</rdfs:subClassOf>
</owl:Class>
<owl:Class rdf:about="&re;PlantType">
<rdfs:label>plant type</rdfs:label>
</owl:Class>
```

188　本体定义元模型（ODM），v1.1

===== [原文第 203 页] =====

请注意，"DatatypeRestriction" 的图形记法及其与 XML Schema 刻面（facet）配合表达数值数据范围的用法在 14.3.8 中规定。
14.3.5.4 owl:intersectionOf 类描述
描述
owl:intersectionOf 将一个类链接到一个类描述清单，所描述的是一个匿名类，其类外延恰好包含那些是清单中所有类描述之类外延成员的个体。«intersectionOf» 类似于逻辑合取。
构造型与基类
«intersectionOf»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 适用于具有共同子类型的各泛化。
[2] 凡是沿着施加了 «intersectionOf» 构造型的各泛化而成为每一个超类型实例的那些实例，都是该子类型的实例。
[3]（语义）该子类型的全部实例都是所有这些超类型的实例。
图形表示
在各泛化线之间画带构造型标签的虚线，如图 14.35 所示。

```
<<owlClass>>               <<owlClass>>
Person                     Tall Thing
<<intersectionOf>> - - - - - - - - - - - - - - - - - - -
<<owlClass>>
Tall Person
```

图 14.35 - 使用 owl:intersectionOf 的示例
该构造型基于 UML::Generalization 而非 UML::Class，因此可以存在并非由该交所要求的其他超类型。此处禁止使用 UML::GeneralizationSet，因为它要求单一超类型——其语义指向的是各子类型的实例，而非各超类型。

本体定义元模型（ODM），v1.1　189

===== [原文第 204 页] =====

14.3.5.5 owl:unionOf 类描述
描述
owl:unionOf 将一个类链接到一个类描述清单，所描述的是一个匿名类，其类外延包含至少出现在清单中某一个类描述之类外延中的那些个体。owl:unionOf 类似于逻辑析取。
构造型与基类
无需构造型。使用 isCovering = true 的 UML::GeneralizationSet，如图 14.36 所示。为与其他类描述保持一致，厂商也可以选择定义一个 UML::Constraint 的 «unionOf» 构造型，应用于 UML::Generalization（类似于上文的交）。
父构造型
无。
属性
无。
约束
[1]（语义）该超类型的全部实例都是至少某一个子类型的实例。
图形表示
在各泛化线之间画以"{complete}"标注的虚线。

```
<<owlClass>>
Gender
{ complete } - - - - - - - - - - - - - - - - - - - - - - - - -
<<owlClass>>               <<owlClass>>
Male                       Female
```

图 14.36 - 使用 owl:unionOf 的示例
14.3.5.6 owl:complementOf 类描述
描述
owl:complementOf 将一个类链接到恰好的另一个类，并描述这样一个类：其外延恰好包含那些不属于另一个类外延的个体。owl:complementOf 类似于逻辑否定：其类外延由那些并非补类外延成员的个体构成。
190　本体定义元模型（ODM），v1.1

===== [原文第 205 页] =====

构造型与基类
«complementOf»，基类为 UML::Constraint。
父构造型
无。
属性
无。
约束
[1] 适用于恰好在两个类之间的约束。
[2]（语义）所有实例（owl:Thing 的实例）恰好是这两个类之一的实例。
图形表示
在两个类之间画带构造型标签的虚线。箭头应当用在将于 XML 语法中承载 owl:complementOf 的那个类的对侧（因为按定义，所有 RDF、RDF Schema 与 OWL 图都是单向的）。在本体内部可以使用去掉箭头的简写表示，但此时生成的 XML 应当产生两个 owl:complementOf 实例——对应这一双向约束的每一"侧"各一个。

```
<<owlClass>>   <<complementOf>>   <<owlClass>>
Human Being    NonHuman
```

图 14.37 - 使用 owl:complementOf 的示例
14.3.5.7 owl:disjointWith 类公理
描述
owl:disjointWith 是一个内建 OWL 属性，以类描述为定义域和值域。每个 owl:disjointWith 语句断言：所涉及的两个类描述的类外延没有共同的个体。一个类公理也可以包含（多个）owl:disjointWith 语句。与带 rdfs:subClassOf 的公理一样，声明两个类不相交是一种部分定义：它对该类施加的是一个必要但非充分的条件。
构造型与基类
«disjointWith»，基类为 UML::Constraint；或者使用不加构造型的、不相交的 UML 泛化。
父构造型
无。
属性
无。
约束
[1] 仅适用于类之间的约束。

本体定义元模型（ODM），v1.1　191

===== [原文第 206 页] =====

[2]（语义）一个个体只能是参与某个特定不相交类集合的某一个类的成员。
图形表示
在两个类之间画带构造型标签的虚线。箭头应当用在将于 XML 语法中承载 «disjointWith» 的那个类的对侧（因为按定义，所有 RDF、RDF Schema 与 OWL 图都是单向的）。在本体内部可以使用去掉箭头的简写表示，但此时生成的 XML 应当产生两个 «disjointWith» 实例——对应这一双向约束的每一"侧"各一个。

```
<<owlClass>>               <<owlClass>>
        <<disjointWith>>
Male                       Female
```

图 14.38 - 使用 owl:disjointWith 的示例
当同一个 «disjointWith» 类公理有多个参与者时，应使用带构造型标签及指向多个类的虚线的约束注记，如图 14.39 所示。

```
        <<disjointWith>>
<<owlClass>>   <<owlClass>>   <<owlClass>>
Star           Planet         Comet
```

图 14.39 - 有多个参与者时使用 owl:disjointWith 的示例
另一种做法是：当这些类具有共同的超类型时，使用 isDisjoint = true 的 UML::GeneralizationSet。其表示为在各泛化线之间画以"{disjoint}"标注的虚线。

```
<<owlClass>>
CelestialBody
{ disjoint } - - - - - - - - - - - - - - - - - - - - - - - -
<<owlClass>>   <<owlClass>>   <<owlClass>>
Star           Planet         Comet
```

图 14.40 - 有共同超类型时使用 owl:disjointWith 的示例
192　本体定义元模型（ODM），v1.1
