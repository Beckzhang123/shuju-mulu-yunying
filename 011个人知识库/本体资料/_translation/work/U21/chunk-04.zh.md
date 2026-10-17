# OMG 本体定义元模型规范（ODM）——chunk-04 之一

> 原文：OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf ｜ 来源：对象管理组（OMG），www.omg.org ｜ 原文页数：362 页 ｜ 本卷：chunk-04（原文第 207–286 页）

===== [原文第 207 页] =====

14.3.5.8 owl:equivalentClass 类公理

描述

owl:equivalentClass 是一个内建属性，用于把一个类描述链接到另一个类描述。此类公理的含义是：所涉及的两个类描述具有相同的类外延（即两个类外延恰好包含同一个个体集合）。一个类公理可以包含（多条）owl:equivalentClass 语句。

构造型与基类

«equivalentClass»，基类为 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于类之间的约束。

[2] （语义）这些类恰好拥有相同的实例。

图形表示

两个类之间的虚线，附构造型标签。箭头应置于将在 XML 语法中拥有 owl:equivalentClass 的类的对侧。在一个本体内部可以采用省略箭头的简写记法，但此时 XML 生成应产生两个 «equivalentClass» 实例——双向约束的每一"侧"各对应一个。

[图：owl:equivalentClass 使用示例，图见原文档]

图 14.41 - owl:equivalentClass 使用示例

此外，在给定本体内部，如果工具支持这种循环定义（即类 a 泛化类 b，反之亦然），也可以使用两个 UML::Generalization。

当同一个 «equivalentClass» 类公理有多个参与方时，应使用带构造型标签的约束注记并以虚线连向不止一个类，做法类似于 «disjointWith» 所用的示例。

14.3.6 属性

OWL 区分两大类属性：

- 对象属性把个体与个体链接起来。

- 数据属性把个体与数据值链接起来。

本体定义元模型（ODM），v1.1　193

===== [原文第 208 页] =====

注：OWL 还有注释属性（owl:AnnotationProperty）与本体属性（owl:OntologyProperty）的概念。

属性公理定义属性的特征。最简形式的属性公理只定义一个属性的存在。通常，属性公理还会定义属性的附加特征。OWL 为属性公理支持以下构造：

- RDF Schema 构造：rdfs:subPropertyOf、rdfs:domain 与 rdfs:range

- 与其他属性的关系：owl:equivalentProperty 与 owl:inverseOf

- 全局基数限制：owl:FunctionalProperty 与 owl:InverseFunctionalProperty

- 逻辑属性特征：owl:AsymmetricProperty、owl:IrreflexiveProperty、owl:ReflexiveProperty、owl:SymmetricProperty 与 owl:TransitiveProperty

相关的 RDF Schema 概念已在 14.2.7 中定义；全局基数限制与逻辑属性特征表示为 «owlProperty» 或 «objectProperty» 上的 UML 属性，如下所示。

14.3.6.1 owl:DatatypeProperty

描述

数据属性被定义为内建 OWL 类 owl:DatatypeProperty 的实例。内建类 owl:DatatypeProperty 是内建类 rdf:Property 的子类。

注：在 OWL Full 中，对象属性与数据属性并不不相交。由于数据值可以被当作个体，数据属性实际上是对象属性的子类。在 OWL Full 中，owl:ObjectProperty 等价于 rdf:Property。在实践中，这主要对 owl:InverseFunctionalProperty 的使用产生影响。

构造型与基类

«datatypeProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«owlProperty»。

属性

无。

约束

[1] （语义）由 «datatypeProperty» 施加构造型的属性，其取值必须是：能够表示为由 «rdfsLiteral» 施加构造型的 UML::LiteralString 的字符串；对应于由 «dataRange» 施加构造型的 UML::Enumeration 所表示的枚举字面量的取值；或者是由 «rdfsDatatype» 施加构造型的 UML::Class 的实例（即 XML Schema 数据类型之一或某个内建数据类型）。

14.3.6.2 OWL 中的对象属性

描述

对象属性被定义为内建 OWL 类 owl:ObjectProperty 的实例。内建类 owl:ObjectProperty 是内建类 rdf:Property 的子类。

194　本体定义元模型（ODM），v1.1

===== [原文第 209 页] =====

如果一个属性被声明为逆函数性的，那么属性语句的宾语就唯一地确定主语（某个个体）。更形式化地说，如果我们声明 P 是一个 owl:InverseFunctionalProperty，那么这就断言：值 y 只能作为单个实例 x 的 P 的值，即不可能存在两个不同的实例 x₁ 与 x₂，使得 (x₁, y) 与 (x₂, y) 二者都是 P 的实例。更多细节见 [OWL Reference] 的 4.3.2 节，包括对全局基数限制概念的说明，以及在关系数据库语境下使用 owl:InverseFunctionalProperty 表示键的做法。

对称属性是这样一种属性：如果 (x, y) 是 P 的实例，那么 (y, x) 也是 P 的实例。

当把属性 P 定义为传递属性时，其含义是：如果 (x, y) 是 P 的实例，并且 (y, z) 也是 P 的实例，那么我们可以推出 (x, z) 也是 P 的实例。

构造型与基类

«objectProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«owlProperty»。

属性

- isInverseFunctional: Boolean [0..1]——为真时，表示该属性是逆函数性的。

- isSymmetric: Boolean [0..1]——为真时，表示该属性是对称的。

- isTransitive: Boolean [0..1]——为真时，表示该属性是传递的。

- isAsymmetric: Boolean [0..1]——为真时，表示该属性是非对称的。

- isIrreflexive: Boolean [0..1]——为真时，表示该属性是反自反的。

- isReflexive: Boolean [0..1]——为真时，表示该属性是自反的。

约束

[1] 由 «objectProperty» 施加构造型的属性，其类型必须是由 «owlClass» 施加构造型的 UML::Class。

[2] isAsymmetric、isInverseFunctional、isIrreflexive、isReflexive、isSymmetric 与 isTransitive 这些属性仅适用于由 «objectProperty» 施加构造型的属性。

[3] isSymmetric 置为真的属性，其类型必须与定义该属性的类相同。

[4] 在 OWL DL 中，对 isTransitive 置为真的属性，不能声明任何局部或全局基数限制，也不能对其任何超属性、其逆属性或其逆属性的任何超属性声明此类限制。

14.3.6.3 owl:Property

描述

在元模型中定义并在此于档案中重定义的 owl:Property 概念是一个抽象类。

函数性属性是这样一种属性：对每个实例 x，它只能有一个（唯一的）值 y，即不可能存在两个不同的值 y₁ 与 y₂，使得 (x, y₁) 与 (x, y₂) 二者都是该属性的实例。对象属性与数据属性都可以声明为"函数性的"，因此我们在 owl:Property 层引入这一特征。

本体定义元模型（ODM），v1.1　195

===== [原文第 210 页] =====

构造型与基类

«owlProperty»，基类为 UML::Class、UML::AssociationClass、UML::Property 与 UML::Association。

父构造型

«rdfProperty»。

属性

- isDeprecated: Boolean [0..1]——表示某个属性定义已被弃用。

- isFunctional: Boolean [0..1]——为真时，表示该属性是函数性的。

约束

[1] isFunctional 属性仅适用于由 «owlProperty»、«objectProperty» 或 «datatypeProperty» 施加构造型的属性。

14.3.6.4 owl:equivalentProperty 关系

描述

owl:equivalentProperty 可用于陈述两个属性具有相同的属性外延。在语法上，owl:equivalentProperty 是一个内建 OWL 属性，其定义域与值域均为 rdf:Property。

注：属性等价不同于属性相等。等价的属性拥有相同的"值"（即相同的属性外延），但可以具有不同的内涵意义（即指称不同的概念）。属性相等应当用 owl:sameAs 构造来表达。由于这要求把属性当作个体对待，此类公理仅在 OWL Full 中被允许。

构造型与基类

«equivalentProperty» 构造型，作用于由 «rdfProperty»、«owlProperty»、«objectProperty» 或 «datatypeProperty» 施加构造型的类之间的 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于施加了 «rdfGlobal» 的属性之间的约束，或适用于属性在其引入之处所在的类上的约束。

[2] （语义）等价属性的实例（属性外延，即元组的集合）相同。

图形表示

两个关联类之间的虚线，附构造型标签。箭头应置于将在 XML 语法中拥有 «equivalentProperty» 的关联类的对侧。在一个本体内部可以采用省略箭头的简写记法，但 XML 生成应产生两个 «equivalentProperty» 实例——双向约束的每一"侧"各对应一个。

196　本体定义元模型（ODM），v1.1

===== [原文第 211 页] =====

当同一个 «equivalentProperty» 关系有多个参与方时，应使用带构造型标签的约束注记并以虚线连向代表属性的多个关联类，做法类似于 «disjointWith» 的示例。

14.3.6.5 owl:inverseOf 关系

描述

OWL 属性具有方向，从定义域指向值域。实践中，人们常常发现双向定义关系很有用：人拥有汽车，汽车被人拥有。owl:inverseOf 可用来定义属性之间的这种逆关系。

在语法上，owl:inverseOf 是一个内建 OWL 属性，其定义域与值域均为 owl:ObjectProperty。形如 P1 owl:inverseOf P2 的 OWL 公理断言：对 P1 的属性外延中的每一对 (x, y)，在 P2 的属性外延中都存在一对 (y, x)，反之亦然。因此，owl:inverseOf 是一个对称属性。

构造型与基类

«inverseOf»，基类为 UML::Association；或者使用不带构造型的双向关联。

父构造型

无。

属性

无。

约束

[1] 仅适用于施加了 «rdfGlobal» 的关联，或适用于属性在其引入之时所在的类上的关联。

[2] 仅适用于二元单向关联。

[3] （UML）一个属性不能是它自身的逆（此时应使用 isSymmetric 属性）。

图形表示

我们描述在 UML 中建模/表示逆属性的若干选项。

A. 第一种是使用以属性为端点的简单关联，即类之间的连线，属性标注在最靠近其值域的一端，例如图 14.42 所示。

[图：使用 owl:inverseOf 的双向表示，图见原文档]

图 14.42 - 使用 owl:inverseOf 的双向表示

若采用此方法，则需满足附加约束：

[4] （UML）一个属性至多有一个逆。

本体定义元模型（ODM），v1.1　197

===== [原文第 212 页] =====

B. 或者，可以对二元单向关联使用关联类之间的 UML::Constraint 的 «inverseOf» 构造型，如图 14.43 所示。箭头应置于将在 XML 语法中拥有 owl:inverseOf 的关联类的对侧。在一个本体内部可以采用省略箭头的简写记法，但 XML 生成应产生两个 «inverseOf» 实例——双向约束的每一"侧"各对应一个。

[图：关联类之间使用 owl:inverseOf，图见原文档]

图 14.43 - 关联类之间使用 owl:inverseOf

C. 第三种记法选项是对 UML::Property 施加构造型 «inverse»，该构造型带有一个属性：

OF，类型为 UML::Property

采用与 14.3.5.3 中处理 owl:someValuesFrom 与 owl:hasValue 相类似的表示方式，在属性名之前标注："«inverse» {of = <property-name>, <property-name>}"。

若采用此方法，则需满足附加约束：

[5] OF 属性的值必须引用施加了 «rdfGlobal» 的属性，或引用属性在其被引入之时所在的类上的属性。

14.3.6.6 surrogateObjectProperty

描述

替代对象属性是 OWL 对象属性的"替身"，类似于 14.2.7.3 中定义的 RDF 替代。与 RDF 的情形一样，OWL 替代适用于这样的图：人们希望在其中展示属性之间的关系，而不把"所有相关的累赘物"（例如定义域类和值域类）拖到这些图上。替代有用的例子包括属性层次结构、复杂限制与属性链。

构造型与基类

«surrogateObjectProperty»，基类为 UML::Class。

父构造型

«surrogateProperty»。

198　本体定义元模型（ODM），v1.1

===== [原文第 213 页] =====

属性

无。

约束

[1] 替代对象属性只能为代表相应 OWL 基础对象属性的既有 UML 属性、关联或关联类来定义。

[2] 必须存在一个由 «surrogateFor» 施加构造型的依赖，把替代与其基础属性定义链接起来。

图形记法

图 14.44 给出了为 hasCode 属性定义替代的一个示例，它表示术语集开发中常用的一个模式。

[图：替代对象属性定义，图见原文档]

图 14.44 - 替代对象属性定义

该替代属性可用于简化其他属性/限制定义的图，如图 14.45 所示。

本体定义元模型（ODM），v1.1　199

===== [原文第 214 页] =====

[图：替代对象属性使用示例，图见原文档]

图 14.45 - 替代对象属性使用示例

14.3.6.7 surrogateDatatypeProperty

描述

替代数据属性是 OWL 数据属性的"替身"，类似于 RDF 替代与 OWL 对象属性替代。

构造型与基类

«surrogateDatatypeProperty»，基类为 UML::Class。

父构造型

«surrogateProperty»。

属性

无。

约束

[1] 替代数据属性只能为代表相应 OWL 基础数据属性的既有 UML 属性、关联或关联类来定义。

[2] 必须存在一个由 «surrogateFor» 施加构造型的依赖，把替代与其基础属性定义链接起来。

14.3.7 个体

个体用个体公理（也称为"事实"）来定义。其中包括：

- 关于个体类成员关系与属性值的事实

- 关于个体同一性的事实

200　本体定义元模型（ODM），v1.1
===== [原文第 215 页] =====

许多语言都有所谓的"唯一名"假设：不同的名字指称世界中的不同事物。在万维网上，这样的假设不可能成立。例如，同一个人可以用许多不同的方式（即用不同的 IRI）来指称。

OWL 提供三种构造来陈述关于个体同一性的事实：

- owl:sameAs 用于陈述两个 IRI 指称同一个个体。

- owl:differentFrom 用于陈述两个 IRI 指称不同的个体。

- owl:AllDifferent 提供一种惯用法，用于陈述一个个体列表中的所有个体两两不同。

14.3.7.1 个体的类成员关系与属性值

描述

许多事实通常是这样的语句：它们指出个体的类成员关系以及个体的属性值。个体公理未必一定是关于命名个体的：它们也可以涉及匿名个体。

构造型与基类

«owlIndividual»，基类为 UML::InstanceSpecification，并以拥有该个体所需属性的那个类为其类型。该类可以由 «singleton» 施加构造型，以表明它是为某个特定个体而设的（脚注 5）。由 «singleton» 施加构造型的类不会被翻译成 OWL，其属性在 OWL 中表现为该个体的属性。

父构造型

无。

属性

无。

约束

[1] 由 «singleton» 施加构造型的类各自恰好有一个实例。

[2] 由 «owlIndividual» 施加构造型的实例规格只有一个值，即它指定单个个体。

图形表示

实例规格使用与类相同的符号，但其名称带下划线，并以冒号分隔实例名与类名。单例类可以是匿名的、在表示中被省略，并由工具生成。匿名类的实例在冒号之后不显示任何内容。

14.3.7.2 owl:sameAs 关系

描述

owl:sameAs 把一个个体链接到另一个个体，表明两个 IRI 实际上指称同一个事物：这两个个体具有相同的"同一性"。owl:sameAs 语句常用于定义本体之间的映射。此外，在 OWL Full 中（类可以被当作（元）类的实例），owl:sameAs 可用于定义类的相等，从而表明两个概念具有相同的内涵意义。

（脚注 5：UML 支持不带类的个体以及这类个体上的属性，供选择支持这一点的工具使用。）

本体定义元模型（ODM），v1.1　201

===== [原文第 216 页] =====

构造型与基类

«sameAs»，基类为 UML::Constraint。

父构造型

无。

属性

无。

约束

[1] 仅适用于实例规格之间的约束；若建模 OWL Full，则也可用于实例之间或类之间的约束。

图形表示

两个实例（或类）之间的虚线，附构造型标签。可在将在 XML 语法中拥有 «sameAs» 的实例（或类）的对侧使用箭头。

[图：在实例之间使用 owl:sameAs，图见原文档]

图 14.46 - 在实例之间使用 owl:sameAs

使用带构造型标签的约束注记并以虚线连向不止一个实例（或类——翻译为多条 «sameAs» 语句）。

[图：在实例之间使用 owl:sameAs，图见原文档]

图 14.47 - 在实例之间使用 owl:sameAs

14.3.7.3 owl:differentFrom 关系

描述

内建的 owl:differentFrom 属性把一个个体链接到另一个个体，表明两个 IRI 指称不同的个体。

构造型与基类

«differentFrom»，基类为 UML::Constraint。

202　本体定义元模型（ODM），v1.1

===== [原文第 217 页] =====

父构造型

无。

属性

无。

约束

[1] 仅适用于实例规格之间的约束。

图形表示

两个实例之间的虚线，附构造型标签。可在将在 XML 语法中拥有 «differentFrom» 的实例的对侧使用箭头。

[图：在实例之间使用 owl:differentFrom，图见原文档]

图 14.48 - 在实例之间使用 owl:differentFrom

使用带构造型标签的约束注记并以虚线连向不止一个实例（翻译为多条 «differentFrom» 语句）。

[图：在实例之间使用 owl:differentFrom，图见原文档]

图 14.49 - 在实例之间使用 owl:differentFrom

14.3.7.4 owl:AllDifferent 构造

描述

对于唯一名假设成立的那些本体，使用 owl:differentFrom 很可能导致大量语句，因为所有个体都必须被声明为两两不相交。针对这类情形，OWL 以 owl:AllDifferent 的形式提供了一种特殊惯用法。owl:AllDifferent 是一个特殊的内建 OWL 类，为它定义了属性 owl:distinctMembers，该属性把 owl:AllDifferent 的一个实例链接到一个个体列表。这种语句的预期含义是：列表中的所有个体都彼此不同。

构造型与基类

«allDifferent»，基类为 UML::Constraint。

父构造型

无。

本体定义元模型（ODM），v1.1　203

===== [原文第 218 页] =====

属性

无。

约束

[1] 仅适用于实例规格之间的约束。

图形表示

使用带构造型标签的约束注记并以虚线连向不止一个实例。

[图：在实例之间使用 owl:AllDifferent，图见原文档]

图 14.50 - 在实例之间使用 owl:AllDifferent

14.3.7.5 个体属性值

描述

在 RDF、RDF Schema 与 OWL 中，个体的属性实质上是通过三元组（或语句）来访问的，其中个体是三元组的主语。在本档案中，虽然我们可选地提供了对三元组各元素、以标识出主语的方式的显式访问，但我们也提供了一种从 UML 视角看更直观的表示。

构造型与基类

不使用构造型，用 UML::Slot 表示个体上的属性。

父构造型

无。

属性

无。

约束

[1] 值必须符合该属性上的约束，例如类型与多重性。

图形表示

在实例中属性条目的末尾、等号之后给出值。

14.3.8 数据类型与数据范围

OWL 2 本体可以引用诸如字符串或整数之类的数据值。与 UML 中的数据类型类似，这些种类的值都称为数据类型。每个数据类型由一个 IRI 标识，并由以下成分定义：

204　本体定义元模型（ODM），v1.1

===== [原文第 219 页] =====

- 值空间是该数据类型的取值集合。值空间的元素称为数据值。

- 词法空间是可用于指称数据值的字符串集合。词法空间的每个成员称为一个词法形式，它被映射到某个特定的数据值。

- 刻面空间是形如 (F, v) 的对组成的集合，其中 F 是称为约束刻面的 IRI，v 是称为约束值的任意数据值。每个这样的对被映射到该数据类型值空间的一个子集。

诸如 xsd:string 或 xsd:integer 这样的数据类型，以及诸如 "1"^^xsd:integer 这样的字面量，都可用于表达数据范围——即字面量元组的集合，其中仅由一个字面量构成的元组由该字面量本身标识。数据范围可用作数据属性的值域，或用于对数据属性的限制。图 14.51 描绘了 OWL 档案中可用于支持数据类型与数据范围的一组构造型。

本体定义元模型（ODM），v1.1　205

===== [原文第 220 页] =====

[图：数据类型与数据范围，图见原文档]

图 14.51　数据类型与数据范围

206　本体定义元模型（ODM），v1.1

===== [原文第 221 页] =====

OWL 使用 RDF 数据类型化机制，它提供了一种引用 XML Schema 数据类型的方法。数据值是 RDF Schema 类 rdfs:Literal 的实例。数据类型是类 rdfs:Datatype 的实例。

RDF Semantics 文档推荐使用内建 XML Schema 数据类型的一个子集。OWL DL 中允许使用的 XML Schema 数据类型集合在附录 A 提供的模型库中给出。

14.3.8.1 数据类型定义

描述

数据类型定义把一个自定义数据类型与其数据范围关联起来。这提供了一种为自定义数据范围命名的机制，其中该依赖的源是一个 «rdfsDatatype»，目标可以是另一个 «rdfsDatatype» 或 «DataRange»。

构造型与基类

«hasDataRange»，基类为 UML::Dependency。

父构造型

无。

属性

无。

约束

无。

14.3.8.2 数据范围

描述

数据范围可直接用作数据属性的值域，或用于对数据属性的限制。此构造型的一些特化提供了对数据范围的标准集合论运算；在逻辑语言中，它们通常分别称为合取、析取与否定。它们还提供了用于枚举字面量以及通过约束刻面对数据类型的值空间施加限制的设施。

注意，配合数据范围使用所需的一些构造型已在 14.3.5 中定义，为方便起见在图 14.51 中重复给出。

构造型与基类

«DataRange»，基类为 UML::Datatype。

父构造型

无。

属性

无。

本体定义元模型（ODM），v1.1　207

===== [原文第 222 页] =====

约束

无。

14.3.8.3 补数据范围

描述

补数据范围包含未包含在其补集中的所有字面量元组（即它表示逻辑补，用于有效地支持否定）。在 UML 图中，此 «ComplementDatatype» 与其补数据范围之间的关系通过由 «complementOf» 施加构造型的依赖来表示。

构造型与基类

«ComplementDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.4 数据类型刻面

描述

作为使用 «DatatypeRestriction» 上的属性来表示数据类型刻面的一种替代，ODM 提供了一组可选的构造型，可用于把显式建模的刻面值（«literal»）链接到该限制。它们的定义与 14.3.8.5 中在 «DatatypeRestriction» 上定义的等价属性所给出的定义相对应。

构造型与基类

«datatypeFacet»，抽象构造型，基类为 UML::Dependency。

«langRange»、«length»、«maxExclusive»、«maxInclusive»、«maxLength»、«minExclusive»、«minInclusive»、«minLength»、«pattern»，基类均为 UML::Dependency，父构造型均为 «datatypeFacet»。

父构造型

«datatypeFacet» 无父构造型，其余构造型以 «datatypeFacet» 为父。

属性

无。

约束

无。

208　本体定义元模型（ODM），v1.1
===== [原文第 223 页] =====

14.3.8.5 数据类型限制

描述

数据类型限制由一个数据类型和 n 对刻面及相应的刻面值组成。所得到的数据范围是一元的，它是按照所有刻面对的语义（多个刻面对按合取解释）对该数据类型的值空间加以限制而获得的。依照 XML Schema 规范，约束刻面必须与该数据类型相适配。

在本档案中，对限制上的数据类型刻面建模采取两种方法：(1) 使用下文给出的属性；或 (2) 创建指定刻面值的字面量，并按本小节后面的规定通过依赖把这些字面量链接到数据类型限制。图 14.34 给出了如何使用构造型上的属性构造数据类型限制的示例。

构造型与基类

«DatatypeRestriction»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

- langRange: String [0..1]——OWL 2 规范中规定的基本语言范围（作用于字符串数据类型）

- length: String [0..1]——精确字符串长度

- maxExclusive: String [0..1]——最大开区间值（作用于数值数据类型）

- maxInclusive: String [0..1]——最大闭区间值（作用于数值数据类型）

- maxLength: String [0..1]——最大字符串长度

- minExclusive: String [0..1]——最小开区间值（作用于数值数据类型）

- minInclusive: String [0..1]——最小闭区间值（作用于数值数据类型）

- minLength: String [0..1]——最小字符串长度

- pattern: String [0..1]——约束字符串数据类型的模式表达式

约束

无。

14.3.8.6 字面量枚举

描述

字面量枚举恰好包含显式指定的那些字面量。在 UML 中，被枚举的字面量被指定为 UML 实例规格或由 «literal» 施加构造型的字面量字符串，并通过由 «oneOf» 施加构造型的依赖链接到 DataEnumeration。

注意，这里没有使用枚举字面量，原因在于它们在 UML 中的语义与 OWL 中的预期用法不同，部分原因在于难以为它们提供替代的图形记法（即配合 «oneOf» 构造型使用，还是作为枚举使用），也难以在单个枚举的语境下管理大量字面量。

本体定义元模型（ODM），v1.1　209

===== [原文第 224 页] =====

构造型与基类

«DataEnumeration»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.7 交数据范围

描述

交数据范围包含同时包含在交集中各数据范围里的所有字面量对。在 UML 中，这些对本身被指定为数据范围，并通过由 «intersectionOf» 施加构造型的依赖链接到 «IntersectionDatatype»。

构造型与基类

«IntersectionDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

属性

无。

约束

无。

14.3.8.8 并数据范围

描述

并数据范围包含至少包含在并集中某一个数据范围里的所有字面量元组。在 UML 中，这些对被指定为数据范围，并通过由 «unionOf» 施加构造型的依赖链接到 «UnionDatatype»。

构造型与基类

«UnionDatatype»，基类为 UML::Datatype。

父构造型

«DataRange»。

210　本体定义元模型（ODM），v1.1

===== [原文第 225 页] =====

属性

无。

约束

无。

本体定义元模型（ODM），v1.1　211

===== [原文第 226 页] =====

212　本体定义元模型（ODM），v1.1

===== [原文第 227 页] =====

15 主题图档案

15.1 总则

本章定义一个 UML2 档案，以支持在主题图建模中使用 UML 记法。

注意，主题图的结构与 UML 差别很大，这使得该档案在一定程度上会产生误导。UML 规定了一种类结构，其实例由一个通用的实例模型来指定。主题图构造则大多处于个体层级，在有些情形下通过类型关联汇聚成类。

特别地，构造型 Topic 扩展了 UML Class。Class 的实例本身是一个类，而 TM 元模型中 Topic 的实例一般不是类，尽管某些 Topic 的实例充当其他实例的类型。该档案只对作为类型的那些 Topic 实例建模。

此外，构造型 Association 扩展了 UML Association。UML Association 的实例指定一个元组的集合，而 TM Association 的实例指定特定的 Topic 个体实例之间的一条特定链接。不过，TM Association 会链接到一个充当其类型的 Topic 实例。因此该构造型所建模的是作为该 TM Association 之类型的那个 Topic 实例。

15.2 构造型

15.2.1 主题图

主题图（Topic Map）构造型定义为对 UML Package 基元类的扩展，如图 15.1 所示。

[图：主题图构造型，图见原文档]

图 15.1 - 主题图构造型

把此构造型应用于一个包，要求包内所含的 UML 构造按照本档案定义来解释。

标记值

- itemIdentifiers——用于指定主题图的存储位置，它必须是 URI 字符串。

15.2.2 主题

主题（Topic）构造型扩展 UML Class 元类，如图 15.2 所示。应用该构造型表明：该 UML Class 被解释为一个主题，该主题已被声明为一个类型，并以其他主题实例作为其实例。

本体定义元模型（ODM），v1.1　213

===== [原文第 228 页] =====

[图：主题构造型，图见原文档]

图 15.2 - 主题构造型

标记值

- subjectIdentifiers——用于引用该主题的 subjectIdentifier，它必须是 URI 字符串。

- subjectLocators——用于引用该主题的 subjectLocator，它必须是 URI 字符串。

- itemIdentifiers——用于指定主题图的存储位置，它必须是 URI 字符串。

15.2.3 关联

关联（Association）构造型扩展 UML Association 元类，如图 15.3 所示。应用该构造型表明：该 UML Association 被解释为主题图关联。二元关联与 n 元关联均受支持。

注意，主题图关联构造是一个个体层级概念。该构造型表示的是作为一组关联实例之类型的主题。UML 中的一个关联包含一组端点，这些端点是带有相关类型的 Property 实例。因此，主题图关联的每个实例都必须关联到 AssociationRole 实例的相同模式，这些 AssociationRole 实例以相同的对应 Topic 实例为类型，并与 UML 关联端属性相对应。此外，链接到某一 AssociationRole 的每个 Topic 实例，都必须与对应于相应 UML 属性之 UML 类型的那个 Topic 实例处于类型—实例关系之中。

[图：关联构造型，图见原文档]

图 15.3 - 关联构造型

标记值

- itemIdentifiers——用于指定该关联的存储位置，它必须是 URI 字符串。

15.2.4 特征

抽象类特征（Characteristic）既不是来自 [TMDM] 的概念，也没有在 ODM 主题图元模型中使用。它在此用于定义一组共享的构造型，这些构造型扩展 UML Properties 元类，如图 15.4 所示。扩展特征的所有元类都是个体层级概念，因此这些构造型都表示这样的主题：它们或者是实例集合的类型，或者是实例集合的范围。

标记值

- name——用于指定该特征的名称。必须是字符串，可以是 URI。

- datatype——用于指定该特征的数据类型。必须是字符串。

- value——用于指定该特征的值。必须是字符串。

214　本体定义元模型（ODM），v1.1

===== [原文第 229 页] =====

[图：特征构造型，图见原文档]

图 15.4 - 特征构造型

关联角色（AssociationRole）

AssociationRole 构造型用于指明某个 UML 关联的自有端属性是一个主题图关联角色。所属的 UML 关联必须应用关联（Association）构造型。该构造型表示的是作为一组关联角色实例之类型的主题实例。

出现项（Occurrence）

出现项（Occurrence）构造型可应用于 UML 属性或 UML 关联自有端属性。此属性的值被解释为主题图出现项的值。该属性本身表示的是作为出现项实例集合之类型的主题。

主题名（TopicName）

主题名（TopicName）构造型可应用于字符数组或字符串类型的属性，以表明该属性的值表示主题名。该属性本身表示的是作为主题名实例集合之类型的主题。施加了主题名构造型的属性可以带有标记值 'variant' 的多个取值，用以指明与该主题名相关联的一组变体构造型属性。

变体（Variant）

变体（Variant）构造型可应用于任何 UML 属性（包括属性与关联端），以表明这些值表示变体。该属性本身表示的是作为变体实例集合之范围的主题。变体构造型属性必须带有标记值 'parent'，把该变体链接到一个父主题名。

15.3 抽象基类

该档案中定义了若干抽象基元类。其目的是为若干构造型元类定义共享的标记值。

本体定义元模型（ODM），v1.1　215

===== [原文第 230 页] =====

15.3.1 TopicMapElement

档案中的所有构造型都是 TopicMapElement 抽象基类的特化，如图 15.5 所示。该类为所有档案构造型提供 'itemIdentifiers' 标记值。

[图：TopicMapElement 构造型，图见原文档]

图 15.5 - TopicMapElement 构造型

标记值

- itemIdentifiers——用于可选地为施加了构造型的元素提供一个应用特定的唯一标识符；它必须是 URI 字符串。

15.3.2 范围化元素

档案化模型中的某些施加了构造型的元素（如图 15.6 所示）可以带有 'scope' 标记值，用于定义该范围化元素在何时适用。

[图：ScopedElement 构造型，图见原文档]

图 15.6 - ScopedElement 构造型

标记值
- scope——一组指向施加了主题（Topic）构造型的元素的引用，这些元素定义了该元素的范围。

15.3.3 TypedElement

档案化模型中的某些施加了构造型的元素（如图 15.7 所示）可以带有 'type' 标记值。此值引用一个施加了主题构造型的类，该类定义了所属元素的一般性质。

216　本体定义元模型（ODM），v1.1

===== [原文第 231 页] =====

```
TypedElement
type : Topic
<<stereotype>> <<stereotype>> <<stereotype>> <<stereotype>>
Association AssociationRole Occurrence TopicName
```

图 15.7 - TypedElement 构造型

标记值

- type——指向一个施加了主题构造型的元素的引用，该元素是此元素的类型。

15.4 示例

图 15.8 展示了一个应用于如下简单 UML 模型的档案示例：

- 私家车（Personal Car）是一种汽车（Car），汽车可以被人（Person）拥有。

- 汽车是一种车辆（Vehicle），车辆可以有颜色（Color）。

- 卡尔（Carl）是一个人，拥有一辆红色的私家车和一辆蓝色的私家车。

本体定义元模型（ODM），v1.1　217

===== [原文第 232 页] =====

[图：示例档案，图见原文档]

图 15.8 - 示例档案

218　本体定义元模型（ODM），v1.1

===== [原文第 233 页] =====

16 主题图到 OWL 的映射

16.1 概述

本章及 ODM 其余各映射章中的映射都用 QVT [MOF QVT] 的 Relations 语言表达。附录 H（MOF QVT：简明教程）给出了该系统的一个简明教程。

本章中的映射是依据 W3C 语义网最佳实践与部署工作组的工作进展论文 [RDF/TM] 而言的语义映射，并在可能之处遵循该论文的建议。目前已计划发布一份工作组纪要或推荐标准，这可能要求在定稿（Finalization）期间对这些映射进行修订。

注意，[RDF/TM] 中的建议所基于的主题图数据模型版本早于 ODM 所采用的版本。较新的版本有许多变化。此外，[RDF/TM] 中提到的映射都是到 RDF 的映射，而 ODM 中的映射是到 OWL Full 的映射。

主题图与 OWL 之间存在显著的结构失配，ODM 的 OWL 元模型至少部分地调解了这种失配。在主题图中，与 UML 中一样，所有对象都包含在打包结构之中；主题图中的打包结构就是元类 TopicMap。在 OWL 中，所有对象都是元类 RDFSResource 的实例。在 RDFS 中，资源被构想为"世界中"的一个对象，本体可以对其作出陈述。本体是语句的一个集合（图），每条语句都引用资源，但给定一个资源，我们原则上无法导航到引用它的那些语句。这类似于这样的事实：一个网页可以被许多其他网页链接，但不存在反向导航。站点 <omg.org> 是来自许多站点的链接的目标，但 OMG 没有简便的办法知道那些站点都是哪些。

然而，在 OWL 本体中被引用的资源总是 ODM OWL 元类之一的实例。（用 OWL）声明一个资源是某一 OWL 元类的实例，是一个确定的 OWL 本体中的一条语句。从该声明可以导航到断言它的本体。这一情形在 OWL 元模型中由图 11.8 所示的结构建模。

16.2 主题图到 OWL Full 的映射

16.2.1 概述

主题图 MOF 元模型的各元素被映射到 OWL Full MOF 元模型中，如下列 QVT 语句所示。

```
transformation TMapOntoSource (tmap:TopicMapMetamodel, owlont:OWLMetamodel)
{
```

QVT 需要知道如何标识各个构造。如果类的名字在这两个模型内是唯一的，key 语句就能告知该类属于哪个模型。

16.2.1.1 RDFS/OWL 对象

```
key OWLUniverse(uriRef, ontology);
```

OWL（Full）中的所有对象都是 Individual 的实例。但 QVT 不支持重叠子类型，因此标识符由所有 OWL 对象的共同超类型 OWLUniverse（图 11.8）提供。标识符 URI 继承自超类 RDFSResource。如果对象拥有 URI，则该 URI 是唯一标识符。但在 OWL 中，资源的类型取决于本体。

本体定义元模型（ODM），v1.1　219

===== [原文第 234 页] =====

```
key OWLOntology(uriRef);
```

一个 OWL 本体由其基准 URI 标识。

```
key OWLUniverse(nodeID, ontology);
```

空白节点没有 URI。它由 nodeID 标识。OWLUniverse 的子类 BlankNode 由 nodeID 属性的存在来定义。属性 nodeID 在给定的存储库总体内是唯一的。维护这一唯一性是本体服务器的职责。但并不要求 nodeID 的值在对存储库的不同查询之间保持一致。注意，在 OWL 中空白节点只作为限制类等出现，因此总是在声明中使用，而这些声明是特定本体中的语句。

```
key Statement(RDFSsubject, RDFSpredicate, RDFSobject, ontology);
```

16.2.1.2 主题图对象

主题图有一个最一般的构造，即抽象类 TopicMapConstruct。

主题图构造有一套复杂的标识符系统。一个构造有一个可能为空的 itemIdentifiers 集合，其中每一个都是标识性的。主题另有一个可能为空的 subjectIdentifiers 集合和一个可能为空的 subjectLocators 集合，其中每一个也都是标识性的。有一条约束：TopicMapConstruct 的实例至少有一个标识符，因此所有这些属性都为空是无效的。

由于 TopicMapConstruct 的不同子类有不同的标识方案，它们在 key 语句中被逐一列举。但 Topic 有若干备选键。下列键声明具有这样的语义：除非相应属性为空，否则适用第一个键；在属性为空的情况下，适用第二个键，依此类推。

在每种情形下，键都是属性值的集合。

```
key TopicMap(itemidentifiers);
key Topic(itemIdentifiers, parent);
key Association(itemIdentifiers, parent);
key TypeAble(itemIdentifiers, parent); //each subclass has a parent property
key Variant(itemIdentifiers, parent); //belongs to exactly one TopicName
key Topic(subjectIdentifiers); // alternative for Topic only
key Topic(subjectLocators); // alternative for Topic only
```

主题图中的基本打包构造是 TopicMap，而 OWL 中的基本打包构造是 OWLOntology。在两种情形下，包都可以包含其他包。在 TM 中，一个 TopicMap 可以有一个属于另一个主题图的具名化者（reifier），而在 OWL 中，一个 OWLOntology 可以导入另一个 OWLOntology。它们的实例模型见图 16.1。

我们假设待转换的主题图已按如下方式规范化：

- 各主题图嵌套为一棵树。因此存在一个顶层主题图。

- 顶层主题图的标识符中有一个 IRI。若没有，可以添加一个。

每个主题图在其 itemIdentifiers 中都有一个 IRI。（如果某个主题图的标识符中没有 IRI，它可以与其父主题图合并。）

主题图元模型的依存结构包括：

- Topic 与 Association 依存于 TopicMap（parent）

- Association 依存于 Topic（type）与 TopicMap（parent）

220　本体定义元模型（ODM），v1.1

===== [原文第 235 页] =====

- AssociationRole 依存于 Topic（player、type）与 Association（parent）

- Occurrence 依存于 Topic（parent、type）

- TopicName 依存于 Topic（parent、type）

- Variant 依存于 TopicName（parent）与 Topic（scope）

16.2.2 打包构造：TopicMap

[图：TM 与 OWL 中的容器结构，图见原文档]

图 16.1 - TM 与 OWL 中的容器结构

打包构造 TopicMap 转换为 OWLOntology。包含在其他主题图之中的主题图被映射为由其他本体导入的本体。

```
function TMiri(identifier : string) : boolean
// True if the identifier conforms to the syntax of a URI
{
// Details left to concrete implementations
} // TMiri

top relation TMapToOnto // Map topic map to ontology
{
checkonly domain tmap tm:TopicMap{};
enforce domain owlont ont:OWLOntology{};
where{
TopTMapToOnto(tm, ont);
IntTMapToOnto(tm, ont);
}
} //TMapToOnto

function TopTopicMap(tm:TopicMap): Boolean
// true if tm is a top topic map. Either no reifier or reifier is in the same topic map.
{
if ((tm.reifer->IsEmpty) or
(not tm.reifer.parent->exists(tmp | tmp <> tm)) then true
else false
endif;
} //TopTopicMap

relation TopTMapToOnto //Map the top topic map to an ontology
{
tmb : string;
checkonly domain tmap tm:TopicMap {itemIdentifiers = tmb};
```

本体定义元模型（ODM），v1.1　221

===== [原文第 236 页] =====

```
enforce domain owlont ont:OWLOntology {uriRef = :URIReference{uri=:UniformResourceIdentifier{name=tmb}}};
when {
TopTopicMap(tm );
}
} //TopTMapToOnto

relation IntTMapToOnto //Map other than top topic map to an ontology
{
tma : string;
checkonly domain tmap tm:TopicMap {itemIdentifiers = tma,
reifier = top: Topic {parent = tmb : TopicMap}};
enforce domain owlont ont:OWLOntology {uriRef = :URIReference{uri=:UniformResourceIdentifier{name=tma}}
importingOntology = ontb : OWLOntology};
when {
not TopTopicMap(tm);
tm.reifer.parent->exists(tmb:TopicMap | TMapToOnto(tmb, ontb);
}
} //IntTMapToOnto
```

16.2.3 最一般结构：TopicMapConstruct

TopicMapConstruct 的实例都可以映射到 OWLUniverse 的实例。在映射更具体的构造时按需构造映射。

```
relation TMCToOntoObjs
// Map links from topic map constructs in a TM to objects in an ontology.
// Modeled on AttributeToColumn [MOF QVT], p 172.
{
tm : TopicMap;
checkonly domain tmap tmc:TopicMapConstruct {};
enforce domain owlont ind:OWLUniverse {uriRef = ref : URIReference,
RDFtype = c : OWLClass{uriRef = :URIReference{uri = :UniformResourceIdentifier{name = 'owl:Thing'}}},
ontology = ont:Ontology};
when {
// The semantics of QVT provide that there are multiple executions of these relations, each of which generates an
// alternative binding for ref. The OR connector results in the three relations being executed in separate instantiations, each
// generating a binding for ref.
(TMCToOntoURIRef(tmc, ref) OR
TopicSIToOntoRef(tmc, ref) OR // Applies only if tmc is a Topic
TopicSLToOntoRef(tmc, ref)); // Applies only if tmc is a Topic
not OWLUniverse.allInstances-> exists(i | i <> ind and TMCToOntoObjs(tmc, i));
// prevents more than one target object from being constructed. So in this case, the target object is constructed with the
first instantiation of ref, which can come from any of the alternatives. See the key declarations for TopicMapConstruct.
tm = TMCToTM(tmc);
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
where {
MultItemIDsToSameAs(tmc, ind2); // Map the rest of identifiers to resources
}
} // TMCToOntoObjs

function TMCToTM(tmc:TopicMapConstruct) : TopicMap
// Returns the topic map containing the topic map construct.
// Every topic map construct is either a Topic, Association, Occurrence, AssociationRole, TopicName, Variant or TopicMap
// Figure 13.1, Figure 13.2.
```

222　本体定义元模型（ODM），v1.1
===== [原文第 237 页] =====

```
{
if tmc.oclIsTypeOf(Topic) or tmc.oclIsTypeOf(Association) then tmc.parent
else if tmc.oclIsTypeOf(Occurrence) or tmc.oclIsTypeOf(AssociationRole) or
tmc.oclIsTypeOf(TopicName) then tmc.parent.parent
else tmc.oclIsTypeOf(Variant) then tmc.parent.parent.parent
else tmc // tmc is a Topic Map
endif
endif;
} // TMCToTm

relation IDtoURIRef
// if ident is a uri then return ident else make uri reference from base and ident
checkonly domain tmap ident:string, base:string{};
enforce domain owlont uriref: URIReference {};
where {
if TMiri(ident) then URItoURIRef(ident, uriref)
else FragToURIRef(ident, base, uriref);
}
} // IDtoURIRef

relation URItoURIRef
// string is already uri
checkonly domain tmap ident:string{};
enforce domain owlont uriref: UniformResourceIdentifier{name = ident};
} // URItoUIRRef

relation FragToURIRef
// construct uri from base and fragment
checkonly domain tmap ident:string, base:string {};
enforce domain owlont uriref : URIReference{uri = :UniformResourceIdentifier{name = base},
fragmentIdentifier = :LocalName{name = ident}};
} // UFragToURIRef

top relation TMCToOntoURIRef
//Map item identifiers in a topic map construct to a URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap tmc:TopicMapConstruct { }; // Figure 13.1.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(tmc);
TMapToOnto(tm, ont);
}
where {
base = ont.uriRef.uri.name;
IDtoURIRef(tmc.itemIdentifiers, base, ref);
}
} // TMCToOntoURIRef
```

本体定义元模型（ODM），v1.1　223

===== [原文第 238 页] =====

16.2.4 多标识符到 SameAs

一个主题图构造可以拥有多个 itemIdentifiers 实例，它们都是标识性的。主题还拥有 subjectIdentifiers 与 subjectLocators。它们各自被映射到一个不同的个体（Individual）。这些标识符需要用 SameAs 绑结在一起。附属于 TopicMapConstruct。

```
relation MultItemIDsToSameAs
//Tie together distinct instances of itemIdentifers from an instance TopicMapConstruct with SameAs
{
checkonly domain tmap tmc:TopicMapConstruct { }; // Figure 13.1.
enforce domain owlont ind:OWLIndividual {uriRef = ref,
OWLsameAs = ind1: OWLIndividual}; // Figure 11.6
when {
// The semantics of QVT provide that there are multiple executions of these relations, each of which generates an
// alternative binding for ref. The OR connector results in the three relations being executed in separate instantiations, each
// generating a binding for ref.
(TMCToOntoURIRef(tmc, ref) OR
TopicSIToOntoRef(tmc, ref) OR // Applies only if tmc is a Topic
TopicSLToOntoRef(tmc, ref)); // Applies only if tmc is a Topic
TMCToOntoObjs(tmc, ind1);
// The target object is constructed with other than the first instantiation of ref, which can come from any of the
// alternatives. The generated object is identified with the first instantiation. See the key declarations for
// TopicMapConstruction.
}
} // MultItemIDsToSameAs
```

16.2.5 主题到 OWL 类

某些主题被映射为 OWL 中的类。

- 作为某一关联的类型但不是结构类型的主题

- 在类型为 'type-instance' 的关联中扮演类型角色的主题

- 子类型/超类型关系中的任一端的类型

[图：TM 中的类型—实例结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.2　TM 中的类型—实例结构。图 13.2 与图 13.3 的实例

```
function TypeTopic(top: Topic) : Boolean
{
// True if a topic instance is considered a class, as an OCL expression on the TM metamodel.
if ((top.typedConstruct ->exists(assoc: Association) and not StructuralType(top))
```

224　本体定义元模型（ODM），v1.1

===== [原文第 239 页] =====

```
// Topic is a type of an association, but not a structural type
OR
(top.roles->exists(asr | (asr.type.subjectIdentifiers = 'tmcore:type') and
(asr.parent.type.subjectIdentifiers = 'tmcore:type-instance'))) OR
// condition in Figure 16.2
top.roles->exists(asr | asr.parent.type.subjectIdentifiers = 'tmcore:supertype-subtype')
// Topic is either a subtype or a supertype, therefore a type.
) then true
else false
endif;
} // TypeTopic

top relation TopicToClass // Map topic to a class
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oc:OWLClass { };
when {
TypeTopic(inst);
}
where {
TMCToOntoObjs(inst, oc); // Create resource
}
} // TopicToClass
```

16.2.6 子类型到子类

子类型—超类型关系被映射为子类关系。依存于 Topic。

[图：TM 中的子类型—超类型结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.3 - TM 中的子类型—超类型结构。图 13.2 与图 13.3 的实例

本体定义元模型（ODM），v1.1　225

===== [原文第 240 页] =====

```
top relation ClassHierarchy // Map subtype-supertype to subclassOf (Figure 16.3)
{
subID : string;
checkonly domain tmap assoc:Association {};
enforce domain owlont osubc : OWLClass {RDFSsubClassOf = osuperc:OWLClass};
when {
assoc.type.subjectIdentifiers->exists(subID | subID = 'tmcore:superType-subType');
assoc.roles->exists(asr_subt | asr_subt.type.subjectIdentifiers = 'tmcore:subType' and
asr_subt.player->exists(subt : Topic | assoc.roles->exists(asr_supert |
asr_supert.type.subjectIdentifiers = 'tmcore:superType' and
asr_supert.player->exists(supert : Topic |
TopicToClass(subt, subc) and TopicToClass(supert, superc)))));
}
} // ClassHierarchy
```

16.2.7 主题到属性

作为某一出现项（Occurrence）、关联角色（AssociationRole）或主题名（TopicName）之类型的主题被映射为属性。它由那些构造调用，因此不是顶层关系。

```
relation TopicToProperty // Map topic to a property
{
checkonly domain tmap inst:Topic { };
enforce domain owlont op:Property { };
when {
inst.typedConstruct->(exists(occ : Occurrence) or exists(ar : AssociationRole) or
exists(n : TopicName));
}
where {
TMCToOntoObjs(inst, op); // Create resource
}
} // TopicToProperty
```

16.2.8 主题到个体

不是类型的主题是个体层级的对象，因此被映射为个体。如果该主题在类型为 'type-instance' 的关联中扮演 'instance' 角色，则该个体可以属于一个比 owl:Thing 更具体的类。依存于 Topic（即该个体的类型，若存在）。

```
top relation TopicToIndividual // Map topic to an individual.
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oind:Individual { };
when {
not TypeTopic(inst);
}
where {
TopicToTypedIndividual(inst, oind);
TMCToOntoObjs(inst, oind); // Create resource. Topic to untyped individual.
}
} // TopicToIndividual
```

226　本体定义元模型（ODM），v1.1

===== [原文第 241 页] =====

[图：带类型个体的主题结构。图 13.2 与图 13.3 的实例，图见原文档]

图 16.4 - 带类型个体的主题结构。图 13.2 与图 13.3 的实例

```
relation TopicToTypedIndividual // Map topic to a typed individual.
{
checkonly domain tmap inst:Topic { };
enforce domain owlont oind:Individual {RDFtype = topclass : OWLClass};
when {
inst.roles->exists(asr_ii : AssociationRole |
(asr_ii.type.subjectIdentifiers = 'tmcore:instance) and
asr_ii.parent->exists(assn : Association | (assn.type.subjectIdentifiers =
tmcore:type-instance') and
assn.roles->exists(asr_tt : AssociationRole | (asr_tt.type.
subjectIdentifiers = 'tmcore:type') and asr_tt.player->
exists(typetop : Topic | TopicToClass(typetop, topclass)))));
// Diagrammed in Figure 16.4
//type topic is a class
}
} // TopicToTypedIndividual
```

16.2.9 主题主体标识符

主题拥有起标识作用的主体标识符。它们被映射为 URI 引用。

```
top relation TopicSIToOntoRef
//Map a subject identifier in a topic to URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap top:Topic { }; // Figure 13.2.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(top);
TMapToOnto(tm, ont); //Ontology providing base URI
}
where {
```

本体定义元模型（ODM），v1.1　227

===== [原文第 242 页] =====

```
base = ont.uriRef.uri.name;
IDtoURIRef(top.subjectIdentifiers, base, ref);
}
} // TopicSIToOntoRef
```

16.2.10 主题主体定位符

主题拥有被映射为资源的主体定位符。它们被映射为 URI 引用。

```
top relation TopicSLToOntoRef
//Map a subject locator in a topic to URI reference in an ontology.
{
base : string;
tm: TopicMap;
ont : OWLOntology;
checkonly domain tmap top:Topic { }; // Figure 13.3.
enforce domain owlont ref:URIReference { };
when {
tm = TMCToTM(top);
TMapToOnto(tm, ont); //Ontology providing base URI
}
where {
base = ont.uriRef.uri.name;
IDtoURIRef(top.subjectLocators, base, ref);
}
} // TopicSLToOntoRef
```

16.2.11 关联到个体

关联是个体层级的对象，更像是 UML 中某个关联类的实例。因此关联被映射为一个 OWL 个体。所有关联都有类型，因此该类型被映射为一个类，而该个体是这个类的实例。依存于 Topic。

一个 n 元关联链接到 n 个关联角色实例，其中每个都被映射为一个属性。与 UML 关联类的映射类似，此策略不给予二元关联特殊地位。主题图中的二元关联并不提供足以指定 OWL 属性方向性的信息。另一方面，此方法对一元关联与其他任何关联同样适用。

有几种关联类型用于结构目的，因此被排除在此映射之外。

[图：关联。图 13.2 与图 13.3 的实例，图见原文档]

图 16.5 - 关联。图 13.2 与图 13.3 的实例

```
function StructuralType(top:Topic): Boolean
// True if topic is a structural type
{
```

228　本体定义元模型（ODM），v1.1

===== [原文第 243 页] =====

```
if top.subjectIdentifiers->
exists(t | t = 'tmcore:type-instance' or t = 'tmcore:superType-subType')
then true
else false
endif;
} // StructuralType

top relation AssocToTypedInd // Map association to a typed individual. Figure 16.5
{
checkonly domain tmap assoc:Association {type = atype:Topic };
enforce domain owlont op:Individual {RDFtype = aclass:OWLClass};
when {
not StructuralType(atype);
TopicToClass(atype, aclass);
}
where {
TMCToOntoObjs(assoc, op); // Create resource
}
} // AssocToTypedInd
```

16.2.12 关联角色到属性

关联角色也是个体层级的对象，并具有类型。一个关联角色必须既链接到一个主题又链接到一个关联，如图 16.5 所示。因此关联角色映射为 RDF 中的一条语句，其谓语是该关联角色类型之映射的结果。依存于 Association 与 Topic。

被排除的是结构性关联的角色。

```
top relation RoleToStatement // Map Association Roles to OWL statements.
{
ont : Ontology;
tm : TopicMap;
checkonly domain tmap role:AssociationRole {
parent = assoc : Association {type = atype : Topic},
player = top : Topic};
enforce domain owlont ost:Statement
{RDFSPredicate = prop : OWLObjectProperty,
RDFSSubject = assocobj : Individual, RDFSObject = topobj : Individual,
ontology = ont};
when {
not StructuralType(atype);
AssocToTypedInd(assoc, assocobj); // Created typed individual
TopicToIndividual(top, topobj); // Created typed individual
}
where {
TopicToProperty(typetop, prop); // Create Property
tm = TMCToTM(role); // Find ontology corresponding to AssociationRole
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // RoleToStatement
```

本体定义元模型（ODM），v1.1　229

===== [原文第 244 页] =====

16.2.13 出现项到属性

出现项同样被映射为一条语句。出现项链接到一个主题并具有类型，因此谓语是由该类型映射而来的属性。如果出现项的数据类型为 'uri'，则该属性是对象属性，否则是数据属性。语句的主语由该主题映射而来。依存于 Topic。

[图：出现项实例。图 13.2 与图 13.3 的实例，图见原文档]

图 16.6 - 出现项实例。图 13.2 与图 13.3 的实例

```
top relation OccurInstToStatement // Occurrence to OWL statement. Figure 16.6
{
ont : Ontology;
tm : TopicMapl
checkonly domain tmap occ:Occurrence {};
enforce domain owlont ost:Statement {ontology = ont};
where {
OccurInstToObjStatement(occ, ost);
OccurInstToDTStatement(occ, ost);
tm = TMCToTM(occ); // Find ontology corresponding to Occurrence
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // OccurInstToStatement

relation OccurInstToObjStatement //Instance of object property statement
{
turi : string;
checkonly domain tmap occ:Occurrence {parent = top : Topic, type = toptype : Topic,
datatype = 'uri', value = turi};
enforce domain owlont ost:Statement {RDFSPredicate = op : OWLObjectProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : Individual {uriRef = :URIReference{uri = :UniformResourceIdentifier{name = turi}}}};
when {
TopicToIndividual(top, sub); // Created Individual
}
where {
TopicToProperty(toptype, op); // Create Property
}
} // OccurInstToObjStatement

relation OccurInstToDTStatement //Instance of datatype property statement
{
v, dt : string;
checkonly domain tmap occ:Occurrence {parent = top : Topic, type = toptype : Topic };
enforce domain owlont ost:Statement {RDFSPredicate = dtp : OWLDatatypeProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : PlainLiteral {lexicalForm = v}};
when {
occ.datatype->exists(dt | dt <> 'uri') and occ.value->exists(v);
TopicToIndividual(top, sub); // Created Individual
```

230　本体定义元模型（ODM），v1.1
===== [原文第 245 页] =====

```
}
where {
TopicToProperty(toptype, dtp); // Create Property
}
} // OccurInstToDTStatement
```

16.2.14 主题名到对象属性，变体到属性值

主题名是带类型的构造。把主题名映射为标签会很自然，但主题名可以带有变体，因此必须能够充当属性的主语。于是 TopicName 被映射为一个个体，该个体以主题名的值作为其标签。依存于 Topic。

变体名被映射为某个属性取值，该属性的 uri 是主题图已发布主体 'tmcore:variant-name'。有些变体是资源，有些是字面量。但所有变体都有范围，因此变体的宾语被映射为一个个体。数据类型不是 URI 的变体，其值被映射为该宾语个体的标签。在这种情形下，该个体将是一个空白节点。存储库负责为空白节点指派可区分的 nodeID 属性。

[图：主题名与变体名。图 13.2 与图 13.3 的实例，图见原文档]

图 16.7 - 主题名与变体名。图 13.2 与图 13.3 的实例

```
top relation TopicNamesToObjProp // Names go to object property statements. Figure 16.7
{
tn : string;
oind : Statement;
ont : Ontology;
tm : topicMap;
checkonly domain tmap inst:Topic {topicNames = n:TopicName
{value = tn, type = toptype}};
enforce domain owlont ost:Statement {RDFSPredicate = op : OWLObjectProperty,
RDFSSubject = sub : Individual,
RDFSObject = obj : Individual {RDFSlabel = pl : PlainLiteral {lexicalForm = tn}},
ontology = ont};
when {
TopicToIndividual(inst, sub); // Created Individual
}
where {
TopicToProperty(toptype, op); // Create Property
TMCToOntoObjs(n, obj); // Create Individual
tm = TMCToTM(inst); // Find ontology corresponding to Topic
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
VariantToObjProp(n, oind);
VariantToDTProp(n, oind);
}
```

本体定义元模型（ODM），v1.1　231

===== [原文第 246 页] =====

```
} // TopicNamesToDTProp

relation VariantToObjProp
// Variant which is a resource to object property statement. Figure 13.2
{
vname : string;
sst : Statement;
ont : Ontology;
tm : TopicMap;
checkonly domain tmap n:TopicName {
variants = v:Variant {datatype = 'uri', value = vname}};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier
{name= 'tmcore:variant-name'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual{uriRef = :UniformResourceIdentifier{name = vname}},
ontology = ont};
when {
TMCToOntoObjs(n, sub); // Created Individual
}
where {
tm = TMCToTM(n); // Find ontology corresponding to TopicName
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
TMCToOntoObjs(v, obj); // Create Individual
VariantScope(v, sst : Statement);
}
} // VariantToObjProp

relation VariantToDTProp
// Variant which is not a uri to object property statement whose object has the value as a label. Figure 13.2 Object will be
a blank node. Repository is responsible for assigning differentiating values of nodeID to blank nodes.
{
vname : string;
sst : Statement;
ont : Ontology;
tm : TopicMap;
checkonly domain tmap n:TopicName {variants = v:Variant};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier
{name= 'tmcore:variant-name'}),
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual {RDFSlabel = pl : PlainLiteral {lexicalForm = vname}},
ontology = ont};
when {
v.datatype->exists(dt | dt <> 'uri') and
v.value->exists(vname);
TMCToOntoObjs(n, sub); // Created Individual
}
where {
TMCToOntoObjs(v, obj); // Created Individual
tm = TMCToTM(n); // Find ontology corresponding to TopicName
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
VariantScope(v, sst : Statement);
}
} // VariantToDTProp
```

232　本体定义元模型（ODM），v1.1

===== [原文第 247 页] =====

16.2.15 范围到属性值

OWL 中没有与主题图的范围概念相当的概念，但我们可以把范围关系映射为谓语是 uri 'tmcore:scope' 的语句。依存于 ScopeAble 的各子类、Variant 与 Topic。

```
top relation ScopeToStatement
{
tm : TopicMap;
ont : Ontology;
checkonly domain tmap s:ScopeAble {scope = st : Topic};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = 'tmcore:scope'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual,
ontology = ont};
when {
TMCToOntoObjs(s, sub); // Created Individual
TopicToIndividual(st, obj); // Created Individual
}
where {
tm = TMCToTM(s); // Find ontology corresponding to ScopeAble object
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // ScopeToStatement

relation VariantScope
// All variants have a scope. Mapped to a statement. Depends on Variant and Topic (scope).
{
tm : TopicMap;
ont : Ontology;
checkonly domain tmap v:Variant {scope = st : Topic};
enforce domain owlont ost:Statement {
RDFSpredicate = op : OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = 'tmcore:scope'}},
RDFSsubject = sub : Individual,
RDFSobject = obj : Individual,
ontology = ont};
when {
TMCToOntoObjs(v, sub); // Created Individual
TopicToIndividual(st, obj); // Created Individual
}
where {
tm = TMCToTM(v); // Find ontology corresponding to Variant
TMapToOnto (tm, ont); // Assumes ontolory target already exists. OK because relation is a top relation
}
} // VariantScope
} // transformation TMapOntoSource
```

16.3 OWL 到主题图

```
transformation OntoTMapSource (owlont:OWLMetamodel, tmap:TopicMapMetamodel)
{
```

本体定义元模型（ODM），v1.1　233

===== [原文第 248 页] =====

[图：OWL 的包结构，图见原文档]

图 16.8 - OWL 的包结构

```
key OWLUniverse (uriRef, ontology);
// All objects in an OWL model instance are instances of OWLUniverse. Figure 16.8.
key TopicMap(itemidentifiers);
key Topic(itemIdentifiers, parent);
key Association(itemIdentifiers, parent);
key TypeAble(itemIdentifiers, parent); //each subclass has a parent property
key Variant(itemIdentifiers, parent); //belongs to exactly one TopicName
key Topic(subjectIdentifiers); // alternative for Topic only
key Topic(subjectLocators); // alternative for Topic only
```

16.3.1 打包构造：OWLOntology

```
top relation OntoToTMap //Map ontology to a topic map.
{
checkonly domain owlont ont:OWLOntology { };
enforce domain tmap tm:TopicMap { };
where {
TopOntoToTMap(ont, tm);
IntOntoToTMap(ont, tm);
}
} // OntoToTmap

relation TopOntoToTMap //Map top ontology to a topic map. Figure 16.1.
{
tmi : string;
checkonly domain owlont ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = tmi}};
enforce domain tmap tm:TopicMap {itemIdentifiers = tmi};
when {
ont.importingOntology->isEmpty;
}
} //TopOntoToTMap

relation IntOntoToTMap //Map imported ontology to a topic map. Figure 16.1.
{
tmi : string;
checkonly domain owlont ont:OWLOntology {uriRef = :UniformResourceIdentifier{name = tmi},
importingOntology = onta : OWLOntology};
enforce domain tmap tm:TopicMap {itemIdentifiers = tmi,
reifier = t:Topic {subjectLocators = tmi, parent = tma}};
when {
OntoToTmap(onta, tma);
}
} //IntOntoToTMap
```

234　本体定义元模型（ODM），v1.1

===== [原文第 249 页] =====

16.3.2 类到主题

OWL 中的类由 uri 标识，限制类除外——它们是空白节点。主题图中的类是一个在特定关联中扮演特定角色的主题。见图 16.2。

```
top relation ClassToTopic
{
checkonly domain owlont cl:OWLClass { };
enforce domain tmap top:Topic {
roles = asr : AssociationRole {
type = tt : Topic {subjectIdentifiers = 'tmcore:type'}},
parent = assn : Association {
type = tc : Topic {subjectIdentifiers = 'tmcore:type-instance'}}
};
where {
UClassToTopic(cl, top);
RestrictionToTopic(cl, top);
}
} // ClassToTopic
```

16.3.3 由 URI 标识的类

```
relation UClassToTopic
// map an OWL class identified by uri to a topic.
{
identifier : string;
checkonly domain owlont cl:OWLclass {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
// Note that an instance of OWLRestriction fails to have a uri, so is excluded
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // UClassToTopic
```

16.3.4 限制到主题

```
relation RestrictionToTopic
// map an OWL restriction to a topic.
{
ID : string;
checkonly domain owlont res:OWLRestriction {nodeID = ID,
ontology = ont:OWLOntology };
// Note that an instance of OWLRestriction is a blank node
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = ID,
subjectLocators = ID};
when {
OntoToTMap(ont, tm);
}
} // RestrictionToTopic
```

本体定义元模型（ODM），v1.1　235

===== [原文第 250 页] =====

16.3.5 个体到主题

```
top relation IndividualToTopic
// map an OWL individual to a topic. An individual is an instance of at least one class, so the topic is linked to another topic
which is the class. See Figure 13.4.
{
identifier : string;
checkonly domain owlont ind:Individual {uriRef = :UniformResourceIdentifier{name = identifier},
RDFType = cl:OWLClass, ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier
roles = asri : AssociationRole{type = ti : Topic{subjectIdentifiers = 'tmcore:instance'}
parent = assn : Association
{type = ta : Topic {subjectIdentifiers = 'tmcore:type-instance'},
roles = asrt : AssociationRole
{type = ti : Topic{subjectIdentifiers = 'tmcore:type}
player = cltop : Topic}
}
} ;
when {
OntoToTMap(ont, tm);
ClassToTopic(cl,cltop);
}
} // IndividualToTopic
```

16.3.6 层次结构：RDFSsubclassOf

```
top relation SubclassToSubtype
// map the RDFSsubclassOf meta-association to a TM subclass/superclass relationship. See Figure 16.3.
{
identifier : string;
checkonly domain owlont subcl:OWLClass {uriRef = :UniformResourceIdentifier{name = identifier},
RDFSsubClassOf = supercl : OWLClass,
ontology = ont:OWLOntology};
enforce domain tmap subcltop:Topic {
roles = asrsub : AssociationRole{type =
tsub : Topic{subjectIdentifiers = 'tmcore:subType'},
parent = assn : Association
{type = ta : Topic {subjectIdentifiers = 'tmcore:superType-subType'},
roles = asrsuper : AssociationRole
{type = tsuper : Topic{subjectIdentifiers = 'tmcore:superType'},
player = supercltop : Topic}
}
} ;
when {
OntoToTMap(ont, tm);
ClassToTopic(subcl, subcltop);
ClassToTopic(supercl, supercltop);
} // SubclassToSubtype
```

236　本体定义元模型（ODM），v1.1
===== [原文第 251 页] =====

16.3.7 对象属性到关联类型

[图：对象属性语句的主题图目标。图 13.2 与图 13.3 的实例，图见原文档]

图 16.9 - 对象属性语句的主题图目标。图 13.2 与图 13.3 的实例

```
top relation ObjPropToAssocType
// map an OWL object property to a topic intended to be the type of an association to which the property instance
statements are mapped. See Figure 16.9.
{
identifier : string;
checkonly domain owlont op:OWLObjectProperty {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // ObjPropToAssocType
```

16.3.8 对象属性实例语句到关联实例

此映射与"关联到对象属性"的映射大不相同。它给出对象属性的一种好得多的表示，但采用的是非常专门化的关联角色类型。这些类型取自 RDF。

```
top relation ObjPropStateToAssocInst
// Map an OWL statement whose predicate is an object property to an instance of an association. See Figure 16.9.
{
ID, asrsub, asrob : string;
checkonly domain owlont os:Statement {ontology = ont:OWLOntology,
RDFSsubject = sub: Individual, RDFSpredicate = prop: OWLObjectProperty,
RDFSobject = obj : Individual};
enforce domain tmap assoc : Association {parent = tm, itemIdentifiers = ID,
type = proptop : Topic,
roles = : AssociationRole {itemIdentifiers =asrsub, type = : Topic
{subjectIdentifiers = 'rdf:subject'},
player = subtop : Topic}
```

本体定义元模型（ODM），v1.1　237

===== [原文第 252 页] =====

```
roles = : AssociationRole {itemIdentifiers = asrobj, type = : Topic
{subjectIdentifiers = 'rdf:object'},
player = objtop : Topic}
} ;
when {
ObjPropToAssocType(prop, proptop);
IndividualToTopic(sub, subtop);
IndividualToTopic(obj, objtop);
}
where {
ID = genTMCItemidentifier(tm);
asrsub = genTMCItemidentifier(tm);
asrobj = genTMCItemidentifier(tm);
}
} // ObjPropStateToAssocInst

function genTMCItemidentifier(tm : TopicMap) : string
// Generates a string which can be used as itemIndentifiers of a topic map construct, unique to topic map tm
{
} // genTMCItemidentifier
```

16.3.9 数据属性到出现项

```
top relation DTPropToOccurType
// map an OWL datatype property to a topic intended to be the type of an occurrence to which the property instance
statements are mapped. See Figure 16.6.
{
identifier : string;
checkonly domain owlont dtp:OWLDataTypeProperty {uriRef = :UniformResourceIdentifier{name = identifier},
ontology = ont:OWLOntology};
enforce domain tmap top:Topic {parent = tm, itemIdentifiers = identifier,
subjectLocators = identifier};
when {
OntoToTMap(ont, tm);
}
} // DTPropToOccurType
```

16.3.10 数据属性实例语句到出现项

```
top relation DTPropStateToOccurrence
// Map an OWL statement whose predicate is a datatype property to an instance of an occurrence. See Figure 16.6.
{
ID, dt , lexf : string;
checkonly domain owlont os:Statement {ontology = ont:OWLOntology,
RDFSsubject = sub: Individual, RDFSpredicate = prop: OWLDatatypeProperty,
RDFSobject = obj : Literal{ lexicalForm = lexf}};
enforce domain tmap occ : Occurrence {parent = subtop, itemIdentifiers = ID,
type = proptop : Topic, value = lexf, datatype = dt} ;
when {
DTPropToOccurType(prop, proptop);
IndividualToTopic(sub, subtop);
}
where {
dt = datatypeOf(obj);
ID = genTMCItemidentifier(tm);
```

238　本体定义元模型（ODM），v1.1

===== [原文第 253 页] =====

```
}
} // DTPropStateToOccurrence

function datatypeOf(obj : Literal) : string
{
if obj.datatypeURI->exists(dt : string) then dt
else ''
endif;
} // datatypeOf
```

16.3.11 SameAs、EquivalentClass、EquivalentProperty

个体、类与属性都映射到主题。因此 SameAs、equivalentClass 与 equivalentProperty 都映射为"两个主题相同"的断言。主题图有一个用于合并主题的规范性过程。

```
relation mergeTopics
{
// as specified in [TMDM]
} // mergeTopics

top relation SameAsToMerge
{
checkonly domain owlont ind:Individual {OWLsameAs = ind1 : Individual};
when {
IndividualToTopic(ind, top);
IndividualToTopic(ind1, top1);
}
where {
mergeTopics(top, top1);
}
} // SameAsToMerge

top relation EquivClassToMerge
{
checkonly domain owlont cl : OWLClass {OWLequivalentClass = cl1 : OWLClass};
when {
ClassToTopic(cl, top);
ClassToTopic(cl1, top1);
}
where {
mergeTopics(top, top1);
}
} // EquivClassToMerge

top relation EquivPropToMerge
{
checkonly domain owlont prop:Property {OWLequivalentProperty = prop1 : Property};
when {
PropertyToTopic(prop, top);
PropertyToTopic (prop1, top1);
}
where {
mergeTopics(top, top1);
}
} // EquivPropToMerge
```

本体定义元模型（ODM），v1.1　239

===== [原文第 254 页] =====

```
relation PropertyToTopic
// Property is an abstract class, so any instance is an instance of one of its subtypes
{
checkonly domain owlont prop:Property { };
enforce domain tmap top : Topic { };
when {
(ObjPropToAssocType(prop, top) OR
DTPropToOccurType(prop, top));
}
} // PropertyToTopic
} // transformation OntoTMapSource
```

240　本体定义元模型（ODM），v1.1

===== [原文第 255 页] =====

17 将 RDFS 与 OWL 映射到 CL

17.1 概述

从 W3C 语义网语言——资源描述框架 [RDF Primer] [RDF Concepts] 与万维网本体语言 [OWL S&AS]——到公共逻辑（CL）的映射相对直接，正如 Pat Hayes 为并入 ISO 24707 [ISO 24707] 而开发的草案映射 [SCL Translation] 所给出的那样。该映射支持把 RDF 词汇表与 OWL 本体分别从 RDFS 与 OWL 元模型翻译到 CL 元模型，秉承语言映射的宗旨。我们鼓励用户熟悉原始翻译规范，并认识到其首要目标不仅是保留源语言的抽象语法，还要保留其底层语义，使 CL 推理器能够准确地表示并推理那些反映这些模型的知识库中的内容。就现状而言，该映射以 RDFS/OWL 本体为输入，并从三元组格式直接映射到 CL。已计划开展的额外工作包括：(1) 从仅以 UML/MOF 环境（使用此处所含的元模型与档案）表示的 RDFS/OWL 本体的直接映射；(2) 用 MOF QVT 表示这些映射；(3) 使用 MOF QVT 的从 CL 到 RDFS/OWL 的有损反向映射以保留有损信息；(4) 同样使用 MOF QVT 的 CL 与 UML 2 之间的双向映射以保留有损信息。

注意，[SCL Translation] 中提出的关于在嵌入式方法与翻译方法之间如何取舍以决定如何映射语言构造的问题，我们并未试图解决——这类决策留待厂商依据目标应用自行作出。

17.2 RDFS 到 CL 的映射

[SCL Translation] 中给出的 RDF 与 RDF Schema 之间的分离在 ODM 中未予保持，ODM 在设计上就支持 RDF Schema。正如"设计依据"中所讨论的，从 MOF/UML 的视角保持那种分离没有意义，因为：(1) 即便有可能，把 RDF 的抽象语法与 RDF Schema 的抽象语法分离开也非常困难；(2) ODM 的目标是支持在 MOF 与 UML 工具中进行本体定义，而这一工作最常使用 RDF Schema、OWL 或另一种知识表示语言来完成。不过，基本的 RDF 图仍可使用此处描述的映射翻译到 CL。

17.2.1 RDF 三元组

任何简单的 RDF 三元组（表示为"主语 谓语 宾语"）都可以按 `(rdf_triple subject predicate object)`¹ 的形式嵌入 CL，和/或直接翻译为 CL 原子句 `(predicate subject object)`²。这些映射可以用表 17.1 所示的元模型元素来表达。

表 17.1 - RDF 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFStatement | | Relation1 | predicate: rdf_triple |
| | RDFsubject | | arguments [1] |
| | RDFpredicate | | arguments [2] |
| | RDFobject | | arguments [3] |

本体定义元模型（ODM），v1.1　241

===== [原文第 256 页] =====

表 17.1 - RDF 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFStatement | RDFpredicate | Relation2 | predicate |
| | RDFsubject | | arguments [1] |
| | RDFobject | | arguments [2] |

这两种方法完全兼容，它们之间的关系可以用下述公理表达：

```
(forall (x y z)(iff (rdf_triple y x z)(x y z)))
```

该翻译通过进一步的扩展来确保三元组所表达的谓语确实是有效的 RDF 属性，即"谨慎翻译方法"。

RDF 属性公理

```
(forall (x y z)(iff (rdf_triple y x z)(and (rdf:Property x)(x y z))))
```

RDF 混杂公理（RDF Promiscuity Axiom）

```
(forall (x)(rdf:Property x))
```

就本规范而言，任何未被显式映射到 CL 的 RDF 或 RDFS 谓语，都可以直接用此方法翻译。

17.2.2 RDF 字面量

RDF 中的字面量可定义为"普通字面量"或"类型化字面量"，分别对应 RDFS 元模型中的同名类。普通字面量翻译为 CL 的带引号字符串，可能还伴随一个语言标签；在 RDF 与 CL 中，它们都被理解为指称其自身。函数 stringInLang 用于表示由普通字面量与语言标签构成的对。RDFS 与 OWL 中的类型化字面量有两部分：一个表示该字面量词法形式的字符串，和一个指明从词法形式到值的函数的数据类型名。在 RDFS/OWL 中，这两个成分被并入一种特殊的字面量语法；在 CL 中，数据类型表示为一个函数名，作用于作为实参的词法形式。表 17.2 给出相应的元模型映射。

17.2.3 RDF URI 与图

URI 与 URI 引用可直接用作 CL 名字。RDF 图中的空白节点翻译为存在量词约束的变量，该量词的辖域是整张图。图是它所含各三元组的合取。相应元模型元素的基本翻译在表 17.2 中给出。

表 17.2 - 基本 RDF 到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| RDFSResource | URI 引用 "aaa"——或——命名空间与局部名 | LogicalName | string: aaa |
| | 空白节点 ID "_:aaa" | | "aaa"——或—— |
| PlainLiteral | lexicalForm: "aaa" | SpecialName | specialNameKind: quotedString, string: aaa |

242　本体定义元模型（ODM），v1.1

===== [原文第 257 页] =====

表 17.2 - 基本 RDF 到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| PlainLiteral | lexicalForm: "aaa", languageTag: "tag" | Function | operator: stringInLang, arguments [1]: aaa, arguments [2]: tag |
| TypedLiteral | lexicalForm: "aaa", datatypeURI: "ddd" | Function | operator: ddd, arguments [1]: aaa |
| RDFDescription | contains: RDFSResource | CLModule | CLText: Phrase |
| RDF 图（三元组集合） | | Sentence | (exists (bbb₁ … bbbₘ) (and ttt₁ … tttₙ))，其中 _:bbb₁ … _:bbbₘ 是图中全部空白节点 ID |

例如，RDF 图

```
_:x ex:firstName "Jack"^^xsd:string .
_:x rdf:type ex:Human .
_:x Married _:y .
_:y ex:firstName "Jill"^^xsd:string .
```

映射为 CL 语句：

```
(exists (x y)(and
(ex:firstName x (xsd:string 'Jack'))
(rdf:type x ex:Human)
(Married x y)
(ex:firstName y (xsd:string 'Jill'))
))
```

RDF 的具体化、容器与取值词汇表没有特殊的语义条件，因此可以用上述转换方法统一翻译到 CL。

17.2.4 RDF 列表

[SCL Translation] 中包含一段与 RDFS 及 OWL 本体都相关的讨论，讨论如何把表示多个实参之间关系的列表映射到 CL。由于 RDF 三元组语法只能直接表达一元与二元关系，更高元的关系必须经过编码，OWL 尤其使用列表来进行这种编码。翻译此类列表的公理取自 [Fikes & McGuinness]，载于 [SCL Translation]，本文通过引用将其并入。

17.2.5 RDF Schema

如 [SCL Translation] 所讨论的，RDF Schema 通过对 RDFS 词汇表施加额外含义的语义约束来扩展 RDF。特别地，它对 rdf:type 给出了一种特殊解释：把它视为"事物"与"类"之间的关系，这近似于集合论中的集合成员关系。这一关系由若干公理刻画；鉴于其对精简映射的重要性，此处重复给出。

RDFS 类公理

```
(forall (x y)(iff (rdf:type x y) (and (rdfs:Class y)(y x))))
```

本体定义元模型（ODM），v1.1　243

===== [原文第 258 页] =====

RDFS 混杂公理（RDFS Promiscuity Axiom）

```
(forall (x) (rdfs:Class x))
```

RDFS 普遍资源公理

```
(forall (x) (rdfs:Resource x))
```

把这些公理合在一起，就论证了表 17.3 给出的 RDFS 三元组到 CL 的更高效映射，用它取代表 17.1。

表 17.3 - RDFS 三元组到 CL 的映射

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 |
|---|---|---|---|
| (1) RDFStatement | RDFsubject (aaa) | Relation | predicate: bbb |
| | RDFpredicate (rdf:type) | | arguments [1]: aaa |
| | RDFobject (bbb) | | |
| (2) RDFStatement（任意其他三元组） | RDFsubject (aaa) | Relation | predicate: ppp |
| | RDFpredicate (ppp) | | arguments [1]: aaa |

| | RDFobject (bbb) | | arguments [2]: bbb |

这些翻译是按序排列的，只有当第一条不适用时才使用第二条。

上面的例子现在可翻译为更直观的形式：

```
(exists (x y)
(and
(ex:firstName x (xsd:string 'Jack'))
(ex:Human x)
(Married x y)
(ex:firstName y (xsd:string 'Jill'))
))
```

其中 ex:Human 是一个真正的谓词。

与 RDF 的情形类似，这里假设每个一元谓词都对应一个 RDFS 类；若要更谨慎，可省略混杂公理，并在翻译过程中显式插入一条额外的假设：若为情形 (1)，加入公理 (rdfs:Class bbb)；否则，即情形 (2)，加入公理 (rdf:Property ppp)。

17.2.6 RDFS 语义

在 [RDF Semantics] 中，若干约束被表达为 RDFS 断言（"公理三元组"），但另一些约束过于复杂、无法用 RDFS 表示，因此必须作为对 RDFS 解释的外部模型论约束显式陈述。然而，所有这些约束都可以直接表达为 CL 公理。按照翻译规则并添加更大的一组公理，即可得到 RDFS 的 CL 编码。图的 RDFS 解释可与"该图的翻译加上 RDF 与 RDFS 公理之后"的 CL 解释等同视之。

[SCL Translation] 中提供了一系列编码大量公理的表格，它们反映了公理三元组、RDFS"语义条件"与外延公理，以及解释数据类型的公理，本文通过引用将其并入。其中一些汇总在一个 RDFS 外延逻辑形式翻译表中，这可能比从嵌入与公理推导翻译更为高效。

244　本体定义元模型（ODM），v1.1

===== [原文第 259 页] =====

这些翻译在表 17.4 中给出，并映射到相应的元模型元素。

表 17.4 - RDFS 外延逻辑形式翻译

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 | "谨慎"公理 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdf:type)；RDFobject (bbb) | Relation | predicate: bbb；arguments [1]: aaa | (rdfs:Class bbb) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:domain)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y；Implication：antecedent: (aaa u y)³、consequent: (bbb u)；³Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: u | | (rdfs:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:range)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y；Implication：antecedent: (aaa u y)、consequent: (bbb y)；Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: y | | (rdfs:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subClassOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: u；Implication：antecedent: (aaa u)、consequent: (bbb u)；Relation：predicate: aaa、arguments [1]: u；Relation：predicate: bbb、arguments [1]: u | | (rdfs:Class bbb)、(rdfs:Class aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: u、Term: y | | (rdf:Property bbb)、(rdf:Property aaa) |

本体定义元模型（ODM），v1.1　245

===== [原文第 260 页] =====

表 17.4 - RDFS 外延逻辑形式翻译（续）

| RDFS 元模型元素 | RDFS 元模型属性 | CL 元模型元素 | CL 元模型属性 | "谨慎"公理 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Implication：antecedent: (aaa u y)、consequent: (bbb u y)；Relation：predicate: aaa、arguments [1]: u、arguments [2]: y；Relation：predicate: bbb、arguments [1]: u、arguments [2]: y | | |
| RDFStatement（任意其他三元组） | RDFsubject (aaa)；RDFpredicate (ppp)；RDFobject (bbb) | Relation | predicate: ppp；arguments [1]: aaa；arguments [2]: bbb | (rdf:Property ppp) |

在可能之处，语句中所含的子句（例如蕴含式的前件与后件）会被展开以便进一步澄清。这些翻译是按序排列的，只有当前面各条都不适用时才使用最后一条。

17.3 OWL 到 CL 的映射

如相关规范所述，万维网本体语言（OWL）实际上是三个紧密相关的方言，而非单一语言；它们共享一组共同的基本定义，但在范围上以及语法形式受限制的程度上互有差异。本规范第 11 章给出的 OWL 元模型意在表示 OWL Full 的抽象语法，但只要施加支持 OWL DL 更受限语义的那些限制，它也能表示 OWL DL 的抽象语法。

[SCL Translation] 中的讨论对 OWL 各方言之间的差异提供了更多洞见。它随后给出了从 OWL 词汇表到 CL 的一个不受限制的翻译，并在共同起点之上针对每个方言加以细化。该讨论提供了若干重要考量，其中包括一系列公理，适用于任何以 OWL 本体为输入的 CL 推理环境。

表 17.5 提供了从 RDFS/OWL 三元组（以元模型三元组构造表示）到相应高层 CL 元模型语句构造的汇总翻译。我们采取这一方法是为了与该翻译保持一致，但也由于在某些情形下被映射的实际上是包含多条 RDFS/OWL 语句的子图，同时这样做可以提高清晰度。在本规范的定稿阶段，将对某些 CL 语句作进一步细化，并补充示例。该翻译假设 17.1 与 17.2 所陈述的公理，以及下列同一性公理：

```
(forall ((x owl:Thing)(y owl:Thing))(iff (owl:differentFrom x y)(not (= x y)) ))
(forall ((x owl:Thing))(not (owl:Nothing x)))
```

注意，涉及注释属性与本体属性的 OWL 断言未被显式覆盖，应使用为 RDF 三元组描述的相同机制，简单地转录为 CL 中的原子断言。

要使用下表翻译一个 OWL/RDF 图，只需为每一个匹配最左两列所指定模式的子图生成相应的 CL。记法 ALLDIFFERENT 用作 n(n-1) 条"不等式"合取的简写，这些不等式断言各项两两不同：

```
[ALLDIFFERENT x1 ... xn]
```

表示：

```
(and
```

246　本体定义元模型（ODM），v1.1

===== [原文第 261 页] =====

```
(not (= x1 x2)) (not (=x1 x3)) ... (not (= x1 xn))
(not (= x2 x3)) ... (not (= x2 xn))
(not (= x3 xn)) ...
...
(not (= xn-1 xn))
)
```

注意，它的否定是一个等词的析取。owl_Property 应读作 owl:DatatypeProperty 与 owl:ObjectProperty 之并的简写。

与 RDFS 翻译不同，此翻译把整个 RDF 子图翻译为逻辑语句。要得到完整的翻译，必须翻译所有匹配的子图，然后用 RDF 翻译把余下的三元组渲染为逻辑原子。注意，图中的一条三元组可能出现在多个子图中；特别地，当基数限制与取值限制一同使用时，owl:onProperty 三元组常常会出现在若干个子图模式中。

表 17.5 - RDFS/OWL 到 CL 元模型的翻译

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:minCardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (rrr x)、consequent: (exists ((x₁ owl:Thing) ... (xₙ owl:Thing)) (and [ALLDIFFERENT x₁ ... xₙ] (ppp x x₁) ...(ppp x xₙ))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:maxCardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (x₁ owl:Thing)、...、Term: (xₙ₊₁ owl:Thing))；Implication：antecedent: (and (rrr x) (ppp x x₁) ...(ppp x xₙ₊₁))、consequent: (not [ALLDIFFERENT x₁ ... xₙ₊₁]) | | (owl:Restriction rrr)、(rdf:Property ppp) |

本体定义元模型（ODM），v1.1　247

===== [原文第 262 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续一）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:cardinality)；RDFobject (n) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (rrr x)、consequent: (exists ((x₁ owl:Thing) ... (xₙ owl:Thing)) (and [ALLDIFFERENT x₁ ... xₙ] (ppp x x₁) ...(ppp x xₙ) (forall ((z owl:Thing))(implies (ppp x z) (or (= z x₁) ... (= z xₙ)))))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:allValuesFrom)；RDFobject (ccc) | Equivalence：lvalue: (rrr x)、rvalue: (forall (y)(implies (ppp x y)(ccc y))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:someValuesFrom)；RDFobject (ccc) | Equivalence：lvalue: (rrr x)、rvalue: (exists (y)(and (ppp x y)(ccc y))) | | (owl:Restriction rrr)、(rdf:Property ppp) |
| 子图：RDFStatement；RDFStatement | RDFsubject (rrr)；RDFpredicate (owl:onProperty)；RDFobject (ppp)；RDFsubject (rrr)；RDFpredicate (owl:hasValue)；RDFobject (vvv) | Equivalence：lvalue: (rrr x)、rvalue: (ppp x vvv) | | (owl:Restriction rrr)、(rdf:Property ppp) |

248　本体定义元模型（ODM），v1.1

===== [原文第 263 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续二）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:FunctionalProperty) | Conjunction：UniversalQuantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp x y)(ppp x z))、consequent: (= y z)；——或——Universal Quantification：Binding: (Term: (x owl:Thing)——或——Term: (y rdfs:Literal)、Term: (z rdfs:Literal))；Implication：antecedent: (and (ppp x y)(ppp x z))、consequent: (= y z) | | (owl_Property ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:InverseFunctionalProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp y x)(ppp z x))、consequent: (= y z) | | (owl:ObjectProperty ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:SymmetricProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (ppp y x) | | (owl:ObjectProperty ppp) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (rdf:type)；RDFobject (owl:TransitiveProperty) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing)、Term: (z owl:Thing))；Implication：antecedent: (and (ppp x y)(ppp y z))、consequent: (ppp x z) | | (owl:ObjectProperty ppp) |

本体定义元模型（ODM），v1.1　249

===== [原文第 264 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续三）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (ppp)；RDFpredicate (owl:equivalentProperty)；RDFobject (qqq) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (qqq x y) | | (owl_Property ppp)、(owl_Property qqq) |
| RDFStatement | RDFsubject (ppp)；RDFpredicate (owl:inverseOf)；RDFobject (qqq) | Universal Quantification：Binding: (Term: (x owl:Thing)、Term: (y owl:Thing))；Implication：antecedent: (ppp x y)、consequent: (qqq y x) | | (owl_Property ppp)、(owl_Property qqq) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:equivalentClass)；RDFobject (ddd) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (ddd x) | | (owl:Class ccc)、(owl:Class ddd) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:disjointWith)；RDFobject (ddd) | Negation：Sentence: (Conjunction: (Sentence: (ccc x)、Sentence: (ddd x))) | | (owl:Class ccc)、(owl:Class ddd) |
| RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:complementOf)；RDFobject (ddd) | Implication：antecedent: (ccc x)、consequent: (not(ddd x)) | | (owl:Class ccc)、(owl:Class ddd) |

250　本体定义元模型（ODM），v1.1

===== [原文第 265 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续四）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:intersectionOf)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (and (aaa-1 x) ... (aaa-n x)) | | (owl:Class ccc) |
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:unionOf)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (aaa-1 x) ... (aaa-n x)) | | (owl:Class ccc) |

本体定义元模型（ODM），v1.1　251

===== [原文第 266 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续五）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:oneOf)；RDFobject (lll-1)；RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:Class)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x)) | | (owl:Class ccc) |

252　本体定义元模型（ODM），v1.1
===== [原文第 267 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续六）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (owl:oneOf)；RDFobject (lll-1)；RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:DataRange)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x rdfs:Literal))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x)) | | (owl:DataRange ccc) |

本体定义元模型（ODM），v1.1　253

===== [原文第 268 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续七）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| 子图：RDFStatement；RDFStatement；RDFStatement；RDFStatement；…；RDFStatement；RDFStatement | RDFsubject (ccc)；RDFpredicate (rdf:type)；RDFobject (owl:AllDifferent)；RDFsubject (ccc)；RDFpredicate (owl:distinctMembers)；RDFobject (lll-1)；RDFsubject (lll-1)；RDFpredicate (rdf:first)；RDFobject (aaa-1)；RDFsubject (lll-1)；RDFpredicate (rdf:rest)；RDFobject (lll-2)；…；RDFsubject (lll-n)；RDFpredicate (rdf:first)；RDFobject (aaa-n)；RDFsubject (lll-n)；RDFpredicate (rdf:rest)；RDFobject (rdf:nil) | Universal Quantification：Binding: (Term: (x owl:Thing))；Implication：antecedent: (ccc x)、consequent: (or (= aaa-1 x) ... (= aaa-n x))；Sentence: [ALLDIFFERENT aaa-1 ... aaa-n] | | (owl:Class ccc) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdf:type)；RDFobject (bbb) | Relation | predicate: bbb；arguments [1]: aaa | (owl:Class bbb) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:domain)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb u) | | (owl:Class bbb)、(rdf:Property aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:range)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb y) | | (owl:Class bbb)、(rdf:Property aaa) |

254　本体定义元模型（ODM），v1.1

===== [原文第 269 页] =====

表 17.5 - RDFS/OWL 到 CL 元模型的翻译（续八）

| RDFS/OWL 元模型元素 | RDFS/OWL 元模型属性 | CL 元模型元素 | CL 元模型属性 | 假设 |
|---|---|---|---|---|
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subClassOf)；RDFobject (bbb) | Universal Quantification：Binding: Term: (u rdfs:Resource)；Implication：antecedent: (aaa u)、consequent: (bbb u) | | (owl:Class bbb)、(owl:Class aaa) |
| RDFStatement | RDFsubject (aaa)；RDFpredicate (rdfs:subPropertyOf)；RDFobject (bbb) | Universal Quantification：Binding: (Term: (u rdfs:Resource)、Term: (y rdfs:Resource))；Implication：antecedent: (aaa u y)、consequent: (bbb u y) | | (rdf:Property bbb)、(rdf:Property aaa) |
| 任意其他三元组的 RDFStatement | RDFsubject (aaa)；RDFpredicate (ppp)；RDFobject (bbb) | Relation | predicate: ppp；arguments [1]: aaa；arguments [2]: bbb | (rdf:Property ppp) |

此外，依所论 OWL 方言（OWL DL 或 OWL Full）的不同，还要假设某些层次公理，例如它们会强化 owl:ObjectProperty 与 owl:DatatypeProperty 之间的区别。对 OWL DL 而言，这些公理还强化类、属性与个体之间的严格分离。为便于比较，现将它们汇总如下。

OWL 层次公理

```
(forall ((x owl:Thing)(y owl:Thing))(iff (owl:sameAs x y)(= x y) ))
(forall (x) (implies (rdfs:Class x) (rdfs:Resource x))
(forall (x) (implies (rdf:Property x) (rdfs:Resource x))
(forall (x) (implies (rdfs:Datatype x) (rdfs:Class x))
(forall (x) (implies (owl:Thing x) (rdfs:Resource x))
(forall (x) (implies (owl_Property x) (rdf:Property x))
(forall (x) (implies (owl:Class x) (rdfs:Class x))
(forall (x) (implies (owl:DataRange x) (rdfs:Class x))
(forall (x) (implies (owl:Restriction x) (owl:Class x))
(forall (x) (implies (owl:ObjectProperty x) (owl_Property x))
(forall (x) (implies (owl:DatatypeProperty x) (owl_Property x))
(forall (x) (implies (owl:Thing x) (rdfs:Resource x))
(forall (x) (not (and (owl:Thing x)(rdfs:Literal x))))
(forall (x) (not (and (owl:Thing x)(owl:Ontology x))))
(forall (x) (not (and (owl:ObjectProperty x)(owl:DatatypeProperty x))))
```

OWL-DL 特有的层次公理

```
(forall (x) (not (and (owl:Thing x)(owl_Property x))))
(forall (x) (not (and (owl:Thing x)(owl:Class x))))
(forall (x) (not (and (owl:Class x)(owl_Property x))))
(forall (x) (not (and (owl:OntologyProperty x)(owl_Property x))))
(forall (x) (not (and (owl:AnnotationProperty x)(owl_Property x))))
```

本体定义元模型（ODM），v1.1　255

===== [原文第 270 页] =====

17.4 RDFS 到 CL 的 MOF QVT 映射

```
transformation RDFS2CL(in src:RDFS,out dest:CL);
configuration property EMBED_TRIPLES := false; -- default value
------------------------------------------------------------------
------------- Conversion of RDF Triples --------------------------
------------------------------------------------------------------
query RDFRessource::isSchemaType() : Boolean =
if self.RDFpredicate.isTypeOf(TypedLiteral)
and self.lexicalForm='xsd:type' then true
else false
endif;

mapping RDFStatement::convertTriple() : AtomicSentence {
init {
result := if EMBED_TRIPLES=true then
self.convertTripleEmbedded()
else
if not self.RDFpredicate.isSchemaType()
then self.convertTripleDirect()
else self.convertTripleDirectWithSchemaType()
endif
endif;
}

mapping RDFStatement::convertTripleDirect() : AtomicSentence {
predicate := self.RDFpredicate.map convertRessource();
arguments := {
self.RDFsubject.map convertRessource();
self.RDFobject.map convertRessource();
};
}

mapping RDFStatement::convertTripleDirectWithSchemaType() : AtomicSentence {
predicate := self.RDFobject.map convertRessource();
arguments := self.RDFsubject.map convertRessource();
end { -- TODO: Add here the implied axioms
}
}

mapping RDFStatement::convertTripleEmbedded() : AtomicSentence {
predicate := new LogicalName('rdf_triple');
arguments := {
self.RDFpredicate.map convertRessource();
self.RDFsubject.map convertRessource();
self.RDFobject.map convertRessource();
};
end { -- axioms
result.parent().phrase += {
self.map addPropertyAxiom();
self.map addPromiscuityAxiom();
};
}
```

256　本体定义元模型（ODM），v1.1

===== [原文第 271 页] =====

```
}
------------------------------------------------------------------
------------- Conversion of RDF Ressources -----------------------
------------------------------------------------------------------
mapping RDFRessource::convertRessource() : Sentence
disjuncts PlainLiteral::convertLiteral,
TypedLiteral::convertLiteral,
Graph::convertGraph
{}

mapping PlainLiteral::convertLiteral() : FunctionalTerm {
operator := new LogicalName("stringInLang");
arguments := {
new LogicalName(self.lexicalForm);
if self.language then new LogicalName(self.language);
};
}

mapping TypedLiteral::convertLiteral() : FunctionalTerm {
operator := new LogicalName(self.datatypeURI);
-- TODO: is datatypeURI a string?
arguments := new LogicalName(self.lexicalForm);
}

mapping Graph::convertGraph() : Sentence {
init {
result := new ExistentialQuantification(
self.statement[#BlankNode]->nodeID->asOrderedSet(),
new Conjunction(self.statement->map convertTriple())
);
}
}
--------------------------------------------------------------------------
---------------- Axioms when embedding triples ---------------------------
--------------------------------------------------------------------------
mapping RDFStatement::addPropertyAxiom() : Sentence {
-- (forall (x y z)(iff (rdf_triple y x z)(and (rdf:Property x)(x y z))))
init {
result := new UniversalQuantification(
Sequence{'x','y','z'},
new Biconditional(
new AtomicSentence('rdf_triple',Sequence{'y','x','z'}),
new Conjunction(
Sequence {
new AtomicSentence('rdf:Property',Sequence{'x'}),
Sequence{'x','y','z'}
}
)
```

本体定义元模型（ODM），v1.1　257

===== [原文第 272 页] =====

```
)
);
}
}

mapping RDFStatement::addPromiscuityAxiom() : Sentence {
-- (forall (x)(rdf:Property x))
init {
result := new UniversalQuantification(
Sequence{'x'},
new AtomicSentence(new LogicalName('rdf:Property'),Sequence{'x'})
);
}
}
-------------------------------------------------------------------
--- Constructor operations for main CL concepts -------------------
-------------------------------------------------------------------
constructor LogicalName(lname:String) {
name := lname;
}
constructor UniversalQuantification(names:Sequence(String),s:Sentence) {
boundName := names->object(n) LogicalName {name:=n;};
body := s;
}
constructor Biconditional(left:Sentence,right:Sentence) {
lvalue := left;
rvalue := right;
}
constructor AtomicSentence(pName:String,args:Sequence(Any)) {
predicate := new LogicalName(pName);
arguments := args->collect(a |
if a.isKindOf(String) then new LogicalName(name=a)
else a endif);
}
constructor Conjunction(lsentence : Sequence(Sentence)) {
conjunct := lsentence;
}
```

258　本体定义元模型（ODM），v1.1
===== [原文第 273 页] =====

18 参考文献（非规范性）

[BCMNP] F. Baader, D. Calvanese, D.L. McGuinness, D. Nardi, P.F. Patel-Schneider editors; The Description Logic Handbook: Theory, Implementation and Applications; Cambridge University Press, January 2003

[CGS] Sowa, J.F., Conceptual Structures: Information Processing in Mind and Machine. Addison-Wesley, Reading, MA, 1984

[DOLCE] A. Gangemi, N. Guarino, C. Masolo, A. Oltramari and L. Schneider, Sweetening Ontologies with DOLCE, 13th International Conference on Knowledge Engineering and Knowledge Management (EKAW02), 1-4 October 2002, Siguenza, Spain

[Fikes & McGuinness] An Axiomatic Semantics for RDF, RDF Schema and DAML+OIL <http://www.ksl.stanford.edu/people/dlm/daml-semantics/abstract-axiomatic-semantics-august2001.html> Fikes, R., McGuinness, D. L., KSL Technical Report KSL-01-01, August 2001

[GE] J. Paul, S. Withanachchi, R. Mockler, M. Gartenfeld, W. Bistline and D. Dologite, Enabling B2B Marketplaces: the case of GE Global Exchange Services, in Annals Of Cases On Information Technology, Hershey, PA : Idea Group, 2003

[GuarWel] N. Guarino and C. Welty, Identity, Unity and Individuality: Towards a Formal Toolkit for Ontological Analysis, in: W. Horn (ed) Proceedings of ECAI-2000: The European Conference on Artificial Intelligence IOS Press, Amsterdam, 2000

[KIF] M. R. Genesereth & R. E. Fikes, Knowledge Interchange Format, Version 3.0 Reference Manual. KSL Report KSL-92-86, Knowledge Systems Laboratory, Stanford University, June 1992

[MSDW] R. Colomb, A. Gerber and M. Lawley, Issues in Mapping Metamodels in the Ontology Definition Metamodel, 1st International Workshop on the Model-Driven Semantic Web (MSDW 2004) Monterey, California, USA. 20-24 September, 2004

[Nary] W3C Defining N-ary Relations on the Semantic Web: Use with Individuals. Working Draft 21 July 2004. http://www.w3.org/TR/2004/WD-swbp-n-aryRelations-20040721/

[ODM RFP] Ontology Definition Metamodel Request for Proposal, OMG Document ad/2003-03-40

[OntoClean] N. Guarino and C. Welty. Evaluating Ontological Decisions with OntoClean, Communications of the ACM, 45(2) (2002) 61-65

[OWL OV] OWL Web Ontology Language Overview, W3C Recommendation 10 February 2004. Deborah L. McGuinness and Frank van Harmelen eds. Latest version is available at: http://www.w3.org/TR/owl-features/

[OWL Reference] OWL Web Ontology Language Reference. W3C Recommendation 10 February 2004, Mike Dean, Guus Schreiber, eds. Latest version is available at http://www.w3.org/TR/owl-ref/

本体定义元模型（ODM），v1.1　259

===== [原文第 274 页] =====

[OWL XML Syntax] OWL Web Ontology Language XML Presentation Syntax. Masahiro Hori, Jérôme Euzenat, and Peter F. Patel-Schneider, Editors. W3C Note, 11 June 2003. Latest version is available at http://www.w3.org/TR/owl-xmlsyntax/

[PartWhole] W3C Simple part-whole relations in OWL Ontologies. W3C Working Draft 15 January 2005. http://www.cs.man.ac.uk/~rector/swbp/simple-part-whole/simple-part-whole-relations-v0-2.html

[RDF/TM] W3C A survey of RDF/Topic Maps Interoperability Proposals W3C Working Draft 29 March, 2005. Latest version is available at http://www.w3.org/TR/2005/WD-rdftm-survey-20050329

[Rose] IBM Rational Rose, http://www-130.ibm.com/developerworks/rational/products/rose

[SCL Translation] Translating Semantic Web Languages into SCL, Patrick Hayes, IHMC, November 2004. Latest version available at http://www.ihmc.us/users/phayes/CL/SW2SCL.htm

[UML2.1 Infra] Unified Modeling Language: Infrastructure, version 2.1. OMG Specification, ptc/06-04-03. Latest version (convenience document) is available at http://www.omg.org/docs/ptc/06-04-03.pdf

[UML2.1] Unified Modeling Language: Superstructure, version 2.1. OMG Specification, ptc/06-04-02. Latest version (convenience document) is available at http://www.omg.org/docs/ptc/06-04-02.pdf

[WinChafHerr] M. Winston, R. Chaffin, and D. Herrmann, (1987). A taxonomy of part-whole relations. Cognitive Science 11, 417-444

[XSCHD] XML Schema Datatypes in RDF and OWL, W3C Working Group Note 14 March 2006, Jeremy J. Carroll, Jeff Z. Pan, eds. Latest version is available at http://www.w3.org/TR/swbp-xsch-datatypes/

260　本体定义元模型（ODM），v1.1

===== [原文第 275 页] =====

附录 A

RDF 与 OWL 的基础库（M1）

（规范性）

A.1 引言

本附录包含若干库：(1) 配合 RDF 元模型使用的 M1 库；(2) 在 RDF 库之外配合 OWL 元模型使用的 M1 库；(3) 配合 RDF 档案使用的模型库；(4) 在 RDF 档案模型库之外配合 OWL 档案使用的模型库。

A.2 RDF 元模型库元素

RDF 或 OWL 元模型的 M1 实例通常需要将某些内建资源用作若干 M2 类的 M1 实例。表 A.1 给出了一个基础库，其中包含配合 RDF 元模型使用时可能需要的资源。

表 A.1 - 供 RDF 元模型使用的基础库（M1）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| RDF Model Library | UML::Package | 无 | 包含本表所定义的一组 M1 模型元素 |
| nil | RDF::RDFS::RDFList | 无 | RDFfirst 的值为 nil；RDFrest 的值为 nil；RDFList 的特殊实例——空列表 |
| label | RDF::RDFS::RDFProperty | language: String [0..1] | label 是 RDFSResource 的可选属性；label 属性的值必须是 UML::LiteralString；资源的人类可读标签 |
| comment | RDF::RDFS::RDFProperty | language: String [0..1] | comment 是 RDFSResource 的可选属性；comment 属性的值必须是 UML::LiteralString；与资源相关联的人类可读注释 |
| seeAlso | RDF::RDFS::RDFProperty | 无 | seeAlso 是 RDFSResource 的可选属性；其类型也必须是 RDFSResource；一个引用，提供关于对其进行分类的资源的进一步信息 |
| isDefinedBy | RDF::RDFS::RDFProperty | 无 | isDefinedBy 是 seeAlso 的子属性；一个引用，提供关于对其进行分类的资源的定义性信息 |

本体定义元模型（ODM），v1.1　261

===== [原文第 276 页] =====

表 A.1 - 供 RDF 元模型使用的基础库（M1）（续）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| _1, _2, _3, _4, _5, _6, _7, _8, _9, _10 等 | RDF:RDFS::RDFSContainer MembershipProperty | 无 | 有序属性（即这些属性本身按其编号排序，编号实质上是索引），表明其宾语是作为其主语的容器的成员；RDFSContainerMembershipProperty 的每个实例都是 member 的子属性 |
| value | RDF::RDFBase::RDFProperty | 无 | RDFProperty 的一个特出实例，无特定解释。 intended 用于例如指示一组属性中的主值，其余属性提供语境（例如单位）。在 ODM 中已弃用。 |
| XMLLiteral | RDF::RDFS::RDFSDatatype | XMLLiteral 的 datatypeURI 值为 http://www.w3.org/1999/02/22-rdf-syntax-ns#XMLLiteral | 一个特出的 RDF 数据类型，是 TypedLiteral 的子类，用于把 XML 嵌入 RDF |

XML Schema 数据类型的一个子集（在其中规定）也可用于 RDF。我们把它们放在一个单独的 M1 包中提供。其余所有数据类型都被认为不适合与 RDF 一起使用，不应使用。

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| XSD Model Library | UML::Package | 无 | 包含本表所定义的一组 M1 模型元素的包 |
| string | RDF::RDFS::RDFSDatatype | string 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#string | TypedLiteral 的子类 |
| boolean | RDF::RDFS::RDFSDatatype | boolean 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#boolean | TypedLiteral 的子类 |
| decimal | RDF::RDFS::RDFSDatatype | decimal 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#decimal | TypedLiteral 的子类 |
| float | RDF::RDFS::RDFSDatatype | float 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#float | TypedLiteral 的子类 |
===== [原文第 277 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续一）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| dateTime | RDF::RDFS::RDFSDatatype | dateTime 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#dateTime | TypedLiteral 的子类 |
| time | RDF::RDFS::RDFSDatatype | time 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#time | TypedLiteral 的子类 |
| date | RDF::RDFS::RDFSDatatype | date 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#date | RDFSLiteral 的子类 |
| gYearMonth | RDF::RDFS::RDFSDatatype | gYearMonth 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gYearMonth | RDFSLiteral 的子类 |
| gYear | RDF::RDFS::RDFSDatatype | gYear 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gYear | RDFSLiteral 的子类 |
| gMonthDay | RDF::RDFS::RDFSDatatype | gMonthDay 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gMonthDay | RDFSLiteral 的子类 |
| gDay | RDF::RDFS::RDFSDatatype | gDay 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gDay | RDFSLiteral 的子类 |
| gMonth | RDF::RDFS::RDFSDatatype | gMonth 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#gMonth | RDFSLiteral 的子类 |
| hexBinary | RDF::RDFS::RDFSDatatype | hexBinary 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#hexBinary | RDFSLiteral 的子类 |
| base64Binary | RDF::RDFS::RDFSDatatype | base64Binary 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#base64Binary | RDFSLiteral 的子类 |
| anyURI | RDF::RDFS::RDFSDatatype | anyURI 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#anyURI | RDFSLiteral 的子类 |
| normalizedString | RDF::RDFS::RDFSDatatype | normalizedString 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#normalizedString | RDFSLiteral 的子类 |
| token | RDF::RDFS::RDFSDatatype | token 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#token | RDFSLiteral 的子类 |

本体定义元模型（ODM），v1.1　263

===== [原文第 278 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续二）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| language | RDF::RDFS::RDFSDatatype | language 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#language | RDFSLiteral 的子类 |
| NMTOKEN | RDF::RDFS::RDFSDatatype | NMTOKEN 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#NMTOKEN | RDFSLiteral 的子类 |
| Name | RDF::RDFS::RDFSDatatype | Name 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#Name | RDFSLiteral 的子类 |
| NCName | RDF::RDFS::RDFSDatatype | NCName 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#NCName | RDFSLiteral 的子类 |
| integer | RDF::RDFS::RDFSDatatype | integer 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#integer | RDFSLiteral 的子类 |
| nonPositiveInteger | RDF::RDFS::RDFSDatatype | nonPositiveInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#nonPositiveInteger | RDFSLiteral 的子类 |
| negativeInteger | RDF::RDFS::RDFSDatatype | negativeInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#negativeInteger | RDFSLiteral 的子类 |
| long | RDF::RDFS::RDFSDatatype | long 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#long | RDFSLiteral 的子类 |
| int | RDF::RDFS::RDFSDatatype | int 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#int | RDFSLiteral 的子类 |
| short | RDF::RDFS::RDFSDatatype | short 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#short | RDFSLiteral 的子类 |
| byte | RDF::RDFS::RDFSDatatype | byte 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#byte | RDFSLiteral 的子类 |
| nonNegativeInteger | RDF::RDFS::RDFSDatatype | nonNegativeInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#nonNegativeInteger | RDFSLiteral 的子类 |
| unsignedLong | RDF::RDFS::RDFSDatatype | unsignedLong 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedLong | RDFSLiteral 的子类 |

264　本体定义元模型（ODM），v1.1

===== [原文第 279 页] =====

表 A.2 - 供 RDF 使用、定义 XML Schema 数据类型的基础库（M1）（续三）

| **M1 对象** | **元类/分类器** | **属性** | **描述、约束** |
|---|---|---|---|
| unsignedInt | RDF::RDFS::RDFSDatatype | unsignedInt 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedInt | RDFSLiteral 的子类 |
| unsignedShort | RDF::RDFS::RDFSDatatype | unsignedShort 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedShort | RDFSLiteral 的子类 |
| unsignedByte | RDF::RDFS::RDFSDatatype | unsignedByte 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#unsignedByte | RDFSLiteral 的子类 |
| positiveInteger | RDF::RDFS::RDFSDatatype | positiveInteger 的 datatypeURI 值为 http://www.w3.org/TR/xmlschema-2/#positiveInteger | RDFSLiteral 的子类 |

A.3 OWL 元模型库元素

表 A.3 给出了一个基础库，其中包含配合 OWL 元模型使用时可能需要的资源。

表 A.3 - 供 OWL 元模型使用的基础库（M1）

| **M1 对象** | **元类** | **属性** | **描述、约束** |
|---|---|---|---|
| OWL Model Library | UML::Package | | 包含本表所定义的一组 M1 模型元素 |
| Nothing | OWL::OWLBase::OWLClass | [1] Nothing 是每个 OWLClass 实例的 RDFSsubclassOf（子类）；[2] Thing 是 Nothing 的补 | |
| Thing | OWL::OWLBase::OWLClass | [1] 每个 OWLClass 实例都是 Thing 的 RDFSsubclassOf；[2] Thing 是每个 OWLObjectProperty 实例的默认定义域与值域；[3] Thing 是每个 OWLDatatypeProperty 实例的默认定义域 | |
| versionInfo | OWL::OWLBase::OWLAnnotationProperty | | |
| RDF Model Library::label | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 label |
| RDF Model Library::comment | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 comment |
| RDF Model Library::seeAlso | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 seeAlso |
| RDF Model Library::isDefinedBy | OWL::OWLBase::OWLAnnotationProperty | | 重定义表 A.1 中的 isDefinedBy |

本体定义元模型（ODM），v1.1　265

===== [原文第 280 页] =====

A.4 RDF 的 UML 档案库元素

表 A.4 给出了一个基础库，其中包含可在 RDF 档案之外并配合 RDF 档案使用的资源。我们没有为这些元素另建单独的包，而是用它们扩充 14.2 所述的 RDF 档案包。

在下表中：

- 第一列"M1 对象"表示正被描述的模型库中的元素。

- 第二列"基类与构造型"：基类是该 M1 对象作为其实例的 UML 元模型元素，构造型（若有）是施加于该 M1 对象的构造型。

- 第三列"父"：若该 M1 对象本身是分类器，此列表示泛化该 M1 对象的分类器。

- "属性"列给出该 M1 对象（当其为分类器时）的 UML 属性。

- 最后，"描述、约束"列描述该 M1 对象，并标识该对象上的附加约束（若有）。

表 A.4 - 供 RDF 档案使用的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| _1, _2, _3, _4, _5, _6, _7, _8, _9, _10 等 | UML::Property、UML:Association；«rdfsContainerMembershipProperty» | | | 有序属性（即这些属性本身按其编号排序，编号实质上是索引），表明其宾语是作为其主语的容器的成员 |
| nil | UML::InstanceSpecification；无构造型 | | | [1] 该实例规格的分类器必须是 RDFList；[2] first 属性的值必须是 nil；[3] rest 属性的值必须是 nil；RDFList 的特殊实例——空列表 |
| RDFAlt | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"替代"（Alternative）容器的类。按惯例用 «rdfAlt» 向人类读者指明：典型的处理是从容器的成员中选择一个。容器的第一个成员（即 rdf:_1 属性的值）是默认选择 |
| RDFBag | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"包"（Bag）容器的类。按惯例用它表明该容器预期是无序的并允许重复成员 |

266　本体定义元模型（ODM），v1.1

===== [原文第 281 页] =====

表 A.4 - 供 RDF 档案使用的基础库（M1）（续）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| RDFList | UML::Datatype；无构造型 | | uriRef: String [1]——该列表的 URI 引用；first: [0..1]——代表列表中第一个元素的资源；rest: RDFList [0..1]——除去原列表第一个元素后的一个子列表 | 本类表示 RDF 集合（按惯例称为列表）及其他类列表结构的描述，对应 10.6.3（"RDFList"）。[1] uriRef 属性的值必须是由 «uriReference» 施加构造型的 UML::LiteralString；[2] first 属性的值必须是由 «rdfsResource» 施加构造型的某物的实例；[3] rest 属性的值必须是 RDFList 的实例 |
| RDFSContainer | UML::Datatype；无构造型 | | uriRef: String [1]——该容器的 URI 引用 | 这是 RDF 容器各类的超类，对应 10.6.4（"RDFSContainer"）。[1] uriRef 属性的值必须是由 «uriReference» 施加构造型的 UML::LiteralString |
| RDFSeq | UML::Datatype；无构造型 | RDFSContainer | | 这是 RDF"序列"（Sequence）容器的类。按惯例用它表明：容器成员属性的数值排序预期是有意义的 |
| value | UML::Property；无构造型 | | | RDFProperty 的一个特出实例，无特定解释。预期用于例如指示一组属性中的主值，其余属性提供语境（例如单位）。在 ODM 中已弃用 |

表 A.5 给出了一个基础库，定义可供 RDF 与 OWL 档案使用的 XML Schema 数据类型集合。其余所有数据类型都被认为不适合与 RDF 一起使用，不应使用。

本体定义元模型（ODM），v1.1　267
===== [原文第 282 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| XSD Library | UML::Package | | | 包含本表所定义的一组 M1 模型元素的包 |
| string | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#string." |
| boolean | UML::Datatype；«rdfsDatatype» | | | [1] boolean 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#boolean." |
| decimal | UML::Datatype；«rdfsDatatype» | | | [1] decimal 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#decimal." |
| float | UML::Datatype；«rdfsDatatype» | | | [1] float 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#float." |
| double | UML::Datatype；«rdfsDatatype» | | | [1] double 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#double." |
| dateTime | UML::Datatype；«rdfsDatatype» | | | [1] dateTime 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#dateTime." |
| time | UML::Datatype；«rdfsDatatype» | | | [1] time 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#time." |
| date | UML::Datatype；«rdfsDatatype» | | | [1] date 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#date." |
| gYearMonth | UML::Datatype；«rdfsDatatype» | | | [1] gYearMonth 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gYearMonth." |
| gYear | UML::Datatype；«rdfsDatatype» | | | [1] gYear 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gYear." |

268　本体定义元模型（ODM），v1.1

===== [原文第 283 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续一）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| gMonthDay | UML::Datatype；«rdfsDatatype» | | | [1] gMonthDay 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gMonthDay." |
| gDay | UML::Datatype；«rdfsDatatype» | | | [1] gDay 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gDay." |
| gMonth | UML::Datatype；«rdfsDatatype» | | | [1] gMonth 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#gMonth." |
| hexBinary | UML::Datatype；«rdfsDatatype» | | | [1] hexBinary 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#hexBinary." |
| base64Binary | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#base64Binary."（译注：此处原文即为 "for string"，应为 "for base64Binary" 之误） |
| anyURI | UML::Datatype；«rdfsDatatype» | | | [1] anyURI 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#anyURI." |
| normalizedString | UML::Datatype；«rdfsDatatype» | | | [1] normalizedString 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#normalizedString." |
| token | UML::Datatype；«rdfsDatatype» | | | [1] token 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#token." |
| language | UML::Datatype；«rdfsDatatype» | | | [1] language 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#language." |
| NMTOKEN | UML::Datatype；«rdfsDatatype» | | | [1] NMTOKEN 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#NMTOKEN." |
| Name | UML::Datatype；«rdfsDatatype» | | | [1] Name 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#Name." |

本体定义元模型（ODM），v1.1　269

===== [原文第 284 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续二）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| NCName | UML::Datatype；«rdfsDatatype» | | | [1] NCName 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#NCName." |
| integer | UML::Datatype；«rdfsDatatype» | | | [1] integer 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#integer." |
| nonPositiveInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#nonPositiveInteger."（译注：此处原文即为 "for string"，应为该行数据类型名之误） |
| negativeInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#negativeInteger."（译注：同上） |
| long | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#long."（译注：同上） |
| int | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#int."（译注：同上） |
| short | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#short."（译注：同上） |
| byte | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#byte."（译注：同上） |
| nonNegativeInteger | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#nonNegativeInteger."（译注：同上） |
| unsignedLong | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedLong."（译注：同上） |
| unsignedInt | UML::Datatype；«rdfsDatatype» | | | [1] string 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedInt."（译注：同上） |

270　本体定义元模型（ODM），v1.1

===== [原文第 285 页] =====

表 A.5 - 供 RDF 档案使用、定义 XML Schema 数据类型的基础库（M1）（续三）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| unsignedShort | UML::Datatype；«rdfsDatatype» | | | [1] unsignedShort 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedShort." |
| unsignedByte | UML::Datatype；«rdfsDatatype» | | | [1] unsignedByte 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#unsignedByte." |
| positiveInteger | UML::Datatype；«rdfsDatatype» | | | [1] positiveInteger 的 uriRef 值是一个 UML::Datatype 实例，其 value 属性值为 "http://www.w3.org/TR/xmlschema-2/#positiveInteger." |

A.5 OWL 的 UML 档案库元素

表 A.6 给出了一个基础库，其中包含可在 OWL 档案之外并配合 OWL 档案使用的资源。我们没有为这些元素另建单独的包，而是用它们扩充 14.3 所述的 OWL 档案包。

表 A.6 - 供 OWL 档案使用的基础库（M1）

| **M1 对象** | **基类与构造型** | **父** | **属性** | **描述、约束** |
|---|---|---|---|---|
| Nothing | UML::Class；«owlClass» | | | [1] Nothing 被每个由 «owlClass» 施加构造型的 M1 类泛化；[2] Nothing 与 Thing 之间存在 «complementOf» 约束 |
| Thing | UML::Class；«owlClass» | | | [1] Thing 泛化每个由 «owlClass» 施加构造型的 M1 类 |

本体定义元模型（ODM），v1.1　271

===== [原文第 286 页] =====

272　本体定义元模型（ODM），v1.1
