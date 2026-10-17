# OntoSTEP：基于本体的产品模型数据丰富（中文全译）

> 原文：OntoSTEP 基于本体丰富产品模型数据 (Enriching Product Model Data).pdf ｜ 来源：NIST ｜ 原文页数：27 页

===== [原文第 1 页] =====

**OntoSTEP：基于本体丰富产品模型数据**

Raphael Barbau¹、Sylvere Krima、Xenia Fiorentini、Sudarsan Rachuri、Anantha Narayanan、Sebti Foufou、Ram D Sriram

制造系统集成分部（Manufacturing System Integration Division），
制造工程实验室（Manufacturing Engineering Laboratory），
美国国家标准与技术研究院（National Institute of Standards and Technology）
Gaithersburg, MD 20899, USA
{raphael.barbau, sylvere.krima, rachuri.sudarsan, anantha.narayanan, ram.sriram}@nist.gov，xenia.fiorentini@gmail.com，sebti.foufou@u-bourgogne.fr

（脚注 1：通讯作者）

**摘要**：产品生命周期信息的表示与管理对任何制造组织的成功都至关重要。不同的建模语言被用于表示不同的产品信息，例如用 EXPRESS 表示几何信息（如产品模型数据交换标准（STandard for the Exchange of Product model data，STEP）中所示），用统一建模语言（Unified Modeling Language，UML）表示几何之外信息（如核心产品模型（Core Product Model，CPM）中所定义）。有必要将以这些不同语言创建的产品信息汇集成一个连贯的知识库。本文提出一种将 STEP 模式及其实例转换为本体网络语言（Ontology Web Language，OWL）的方法（译注：OWL 现通称 Web Ontology Language，即网络本体语言）。由此得到一个语义丰富的模型，我们称之为 OntoSTEP，它可以很容易地与 OWL 本体集成。我们开发了一个 Protégé 插件，用于自动完成转换的各个步骤以及几何之外信息的集成。作为额外收益，还可以对丰富后的既有遗留 CAD 模型执行推理、推理过程与查询。我们描述了从 EXPRESS 到 OWL 转换的映射规则，并通过一个示例说明 OWL 转换的益处。我们还将说明如何通过基于元模型的模型变换来实现这些映射规则。

## 1 引言

产品生命周期管理（Product Lifecycle Management，PLM）方法使组织能够以集成的方式管理从概念到报废的产品组合 [1]。制造组织投入大量资源来理解和应用 PLM 方法。PLM 理念之所以日益被接受，主要源于网络化企业和网络化经济的兴起，这与通常以交易成本模型作为组织结构选择基石的基于市场或基于层级制的组织形成对照 [2]。PLM 支持涉及对所有产品生命周期决策过程中信息的建模、获取、操纵、交换与使用，且跨越所有应用领域。恰当的产品信息表示与管理是 PLM 成功实施的关键。

为了实现产品数据在产品整个生命周期中的交换，国际标准化组织（International Organization for Standardization，ISO）制定了产品模型数据交换标准（STEP）[3]（ISO 10303），该标准仍在不断演进，以满足现代计算机辅助设计（Computer-Aided Design，CAD）、计算机辅助工程（Computer-Aided Engineering，CAE）和产品数据管理（Product Data Management，PDM）系统的需求。应用协议（Application Protocols，AP）表示 STEP 中可实现的

===== [原文第 2 页] =====

数据规约。最广泛使用的 AP 示例包括 AP203（机械零件与装配体的配置控制三维设计）[4]、AP214（汽车机械设计过程核心数据）[5] 和 AP239（产品生命周期支持）[6]。这些 AP 主要关注产品数据管理和几何信息。遗憾的是，几何之外信息（如产品的功能与行为）的表示通常不属于这些 AP 所含信息的一部分。

STEP 各 AP 使用 EXPRESS（ISO 10303-11）[7] 语言建模。EXPRESS 的开发是为了表示产品模型，并为描述设计、建造和维护产品所需的信息提供支持 [8]。数据模型（即模式）在 EXPRESS 中表示为概念（实体）的网络以及概念之间的关系（属性）。因此，实体和属性是 EXPRESS 的基本构造。STEP Part 21 [9] 定义了按照特定 EXPRESS 模式表示实例数据的语法。目前已经开发出许多工具来检查 EXPRESS 信息模型的语法以及实例相对于信息模型的有效性。遗憾的是，这些工具是专为 STEP 的实现者和使用者开发的，因此其用途仅限于 EXPRESS 产品建模领域。在需要跨 PLM 应用共享的信息内容中缺乏显式语义和情境，这是一个重大问题。使数据语义显式化、具备情境感知并可在产品生命周期应用之间共享，是一项重大挑战。对于一个持续演进的组织而言，要正常运转，拥有一个支持参与者之间良定义信息交换的信息基础设施至关重要。

开发高层可互操作模型面临许多挑战，例如：i) 产品建模中交互的复杂本质；ii) 信息内容与所用抽象原则的表示。表示机械装配体（产品）的模型本身就非常复杂，原因在于：

- 所要表示的信息要素种类繁多：功能、行为、结构、几何与材料、装配特征、公差，以及这些概念之间各个层面的交互；
- 表示信息模型所需的抽象原则：泛化、分组、分类和聚合。

最近的一篇论文 [10] 概述了一种评估恰当表达能力水平的方法，以同时捕获信息内容和抽象原则，其讨论旨在为产品装配体开发一个一致的形式模型。该报告还从表达能力的角度评估了 OWL [11]（Ontology Web Language）在制造产品本体开发中的应用，以及语义网规则语言（Semantic Web Rule Language，SWRL）[12] 在表示领域特定规则方面的应用。

基于我们先前的工作 [10,11]，本文描述如何将 STEP 模型从 EXPRESS 转换为 OWL，以对模型进行语义丰富。这一转换允许应用

===== [原文第 3 页] =====

逻辑机制来检查模型和数据的有效性、检查实例的一致性，并推断出新知识。这些逻辑机制由称为推理器（reasoner）的软件工具执行 [10]。在本文的后续部分，我们将转换后的 STEP 称为 OntoSTEP。OntoSTEP [13] 可用于表示并语义丰富 STEP 文件中可获得的产品信息。本文描述 STEP AP 203 数据模型和 Part 21 CAD 文件到 OWL 的转换。所遵循的方法完全适用于任何其他 STEP AP 及相应的 Part 21 文件。

OntoSTEP 是迈向开发语义丰富产品模型的一步。语义模型同时支持产品几何概念和几何之外概念的表示。图 1 展示了构建语义产品模型所涉及的各个步骤。我们概括出三个重要步骤：1) 将以 EXPRESS 编写的 STEP AP（本文中为 AP203）转换为 OWL 模式；2) 从 Part 21 文件（由 CAD 系统导出）中提取数据实例并转换为 OWL 个体；3) 将该本体与另一个产品模型（本文中为 CPM-OAM）结合，以加入几何之外信息，从而得到一个新的语义丰富的产品模型。如图所示，语义产品模型还允许我们执行推理、推断和查询（这将在 2.3 节中描述）。

===== [原文第 4 页] =====

[图：构建语义产品模型（Building semantic product model），图见原文档]

在我们早期的工作 [14] 中，我们创建了一个语义模型，用于纳入来自 NIST（美国国家标准与技术研究院）开发的核心产品模型（Core Product Model，CPM）[15] 和开放装配模型（Open Assembly Model，OAM）[16] 的几何之外概念（如功能、行为、需求和可持续性因素）。该模型用 OWL-DL 1.0 [11] 开发，并用 SWRL 规则 [12] 加以丰富。第三方推理器可以对输入的个体重新分类，SWRL 规则则允许对模型进行细化和改进。

本文中，我们将 OntoSTEP 与 CPM 和 OAM 的语义模型相结合。一个 Protégé [17] 插件将使所设计产品的几何之外信息能够纳入 OntoSTEP 表示之中。这样，传统几何信息与几何之外信息就可以在一个统一、一致的 OWL 模型中表示。

本文组织如下：第 2 节介绍 OntoSTEP 的概念与益处；第 3 节给出我们实现（Protégé 插件）的细节以及实现它所用的工具；第 4 节通过一个用例说明几何之外信息的集成；第 5 节介绍 OntoSTEP 转换的一个高层模型变换规约；最后，第 6 节给出结论与未来工作。

===== [原文第 5 页] =====

## 2 OntoSTEP：将 STEP 数据模型转换为 OWL

本节描述如何将 STEP 数据模型（模式）转换为 OWL。术语"STEP 数据"既指以 EXPRESS 编写的模型，也指这些模型的实例。例如，数据模型可以是 AP203 模式，而实例则可以是包含产品三维表示的 Part 21 CAD 文件。我们使用 Courier New 字体表示 EXPRESS 代码，使用 Arial Narrow 字体表示 OWL 代码。

### 2.1 模式映射（TBox）

在我们的转换中，EXPRESS 实体和实例分别映射为 OWL 的类和个体。属性映射为 OWL 属性。OWL 语言定义了两类属性：对象属性（object property）和数据属性（data property）。对象属性将类与类联系起来，而数据属性将类与数据类型联系起来。属性的域（domain）定义了哪些类具有该属性。在没有限制的情况下，OWL 属性是聚合性的，因此一个个体可以通过同一属性多次链接到其他个体。不过，可以限制属性的基数和取值范围。我们使用 "ObjectExactCardinality" 和 "ObjectAllValuesFrom" 构造来表示这些限制。ObjectExactCardinality 断言一个对象属性对给定个体必须使用多少次；ObjectAllValuesFrom 定义属性的值域是什么。对于可选属性的情形，使用 "ObjectAllValuesFrom" 构造将拥有该属性的实体链接到该属性类型与 owl:Nothing 类的并集。采用这一解决方案是为了显式表达 EXPRESS 中 `OPTIONAL` 关键字的语义，该关键字的含义是：该属性的值不是必需的。

一个本体可以包含与类（TBox——术语箱，terminological box）和个体（ABox——断言箱，assertion box）相关的陈述。在我们的转换中，模式被转换为一个主要包含类和属性定义的本体 [10]。下表概述了我们将 EXPRESS 基本概念转换为 OWL 的方案。

| **EXPRESS** | **OWL** |
|---|---|
| 模式（Schema） | 本体（Ontology） |
| 实体（Entity） | 类（Class） |
| ……的子类型（Subtype of） | ……的子类（Subclass of） |
| 实体类型的属性 | 对象属性（ObjectProperty）。该属性的域是与包含该属性的实体相对应的类。该类被限制为对该属性具有等于 1 的 ObjectExactCardinality，以及等于该实体类型的 ObjectAllValuesFrom。 |

===== [原文第 6 页] =====

| **EXPRESS** | **OWL** |
|---|---|
| 简单数据类型的属性 | 数据属性（DataProperty）。该属性的域是与包含该属性的实体相对应的类。该类被限制为对该属性具有等于 1 的 ObjectExactCardinality，以及等于该数据类型的 ObjectAllValuesFrom。 |
| 可选属性（Optional attribute） | 该属性的值域被限制为 ObjectAllValuesFrom 等于该属性类型与 owl:Nothing 类的并集。 |

表 1：EXPRESS 到 OWL 基本概念的转换

我们还需要重新定义属性的命名约定。在 EXPRESS 中，属性定义在实体的作用域之内；而在 OWL 中，属性具有全局作用域。我们在属性名前加上实体名作为前缀，以区分那些同名但属于不同实体的属性。

### 2.2 实例映射（ABox）

EXPRESS 模式的实例化是通过创建一个按"交换结构的明文编码——10303-21"（即 Part 21）所定义的文件来完成的。CAD 软件包可以按符合 AP203 模式及 STEP Part 21 约束的 STEP 格式导出数据。本文中，我们将这些文件称为"Part 21 文件"。

到 OWL 的转换通过解析 Part 21 文件中声明的所有实例，然后创建个体和属性断言来完成。在 STEP 中，模式和实例声明在不同的文件中：相关模式在 Part 21 文件的 FILE_SCHEMA 节中指定。类似地，我们在转换过程中生成两个不同的本体：一个是对应 EXPRESS 模式的模式本体，一个是对应 Part 21 文件的实例本体。OWL 提供了一种导入在外部 OWL 本体中声明的语句的机制。我们在实例本体中使用该特性来导入模式本体，这样在保持模式本体与实例本体分离的同时又能同时访问二者。通过让最终的本体同时包含 TBox 和 ABox，我们能够检查实例相对于模式的一致性。

Part 21 文件中包含的所有 EXPRESS 实例都是相异的（distinct），也就是说，任意两个 EXPRESS 实例代表两个不同的现实世界对象。相反，OWL 个体天生并不相异。除非显式声明为相异，否则两个 OWL 个体可能代表同一现实世界对象。因此，为了正确转换 EXPRESS 实例，必须使用 OWL 构造将同一文件中包含的所有 OWL 个体显式声明为彼此相异。

对未知事实的处理是 EXPRESS 与 OWL 之间的另一项重大差异。在 EXPRESS 中，任何未知事实都被视为假。例如，考虑名为 `product` 和 `product_category` 的两个 EXPRESS 实体。如果 `product`

===== [原文第 7 页] =====

的一个实例没有被声明为 `product_category` 的实例，系统就假定它不是。这种行为称为封闭世界假设（Closed World Assumption，CWA），因为它假定世界仅限于所陈述的内容。OWL 采用开放世界假设（Open World Assumption，OWA）：除非推理器证明某事实为假，否则该事实是未知的。因此，转换有时需要额外的信息才能在 OWL 中捕获 EXPRESS 的语义。当实例被约束为必须具有某一属性时，CWA 与 OWA 的差异会导致转换问题。实体 `product` 的属性 `id` 未声明为 `optional`，因此 `product` 的所有实例都必须实例化该属性。在 EXPRESS 中，缺少数据会引发错误；而在 OWL 中，即使未为 `product` 的某个实例指定 `id`，推理器也不会检测到不一致：该实例仍被认为具有一个未知的 `id`。为了让推理器在 `id` 缺失的情况下检测到不一致，就需要显式声明该 `product` 实例没有 `id`。

在完成 STEP 各 AP 的转换之前，还需要转换一些附加概念，例如派生数据类型。我们转换这些概念的方法将在下一节介绍。

#### 2.2.1 附加概念的映射

某些 EXPRESS 构造（例如函数）无法自动转换：这些构造通常定义实体约束和属性计算，并可能依赖复杂算法。OWL 由于基于描述逻辑，不包含任何过程性内容。本节关注那些可以自动转换为 OWL 概念的 EXPRESS 语言内容。关于某些 EXPRESS 概念（如 `SELECT`、`ENUMERATION` 和 `UNIQUE`）转换的更多细节，可参见我们更早的报告 [13]。

#### 2.2.2 数据类型

EXPRESS 包含捕获产品信息所需的全部数据类型。OWL 继承了 XML 模式定义（XML Schema Definition，XSD）语言中定义的数据类型。某些 EXPRESS 类型（如 `Boolean` 和 `String`）在 OWL 中有精确的等价物，而其他类型（如 `Number` 和 `Real`）在 OWL 中的表示方式略有不同。例如，我们将 EXPRESS 类型 `Real` 转换为 OWL 中的 double，尽管这两种数据类型的精度并不相同。`Logical` 和 `Binary` 数据类型的转换不在本文范围之内，因为这些数据类型不包含在 AP203 中。

EXPRESS 允许从简单类型派生数据类型。为了在 OWL 中处理这些派生类型，我们构建了一个类型层次结构，并应用数据包装（data wrapping）的概念。

===== [原文第 8 页] =====

[图：属性（Attributes），图见原文档]

在图 2 的示例中，我们定义了一个类 `String`，它与 string 数据类型之间有一个数据属性关系。这样，只需将 `String` 类子类化，即可转换所有由 string 派生的用户自定义数据类型（本例中为 `Label`）。由于可能会用到函数，我们无法保证数据类型限制的自动转换。采用逐案手工转换，AP203 中定义的大多数类型都可以转换。

#### 2.2.3 聚合类型

EXPRESS 提供四种不同的聚合类型：`SET`（集合）、`BAG`（包）、`LIST`（列表）和 `ARRAY`（数组）。每种聚合类型都有各自的排序策略和重复策略。当模式中实际使用某一聚合时，会定义其内容的类型以及它应包含元素的数目。聚合的详细映射见 [13]。这里作为示例，我们给出 `BAG`（包）的详细映射。

包（bag）是无序的元素集合。集合（set）与包的唯一区别在于重复策略：同一元素可以在包中重复出现多次。由于 OWL 中的对象属性不允许重复，我们创建了图 3 所示的概念结构，以便将 EXPRESS 的包正确映射到 OWL。考虑一个名为 `Container` 的 EXPRESS 包，它可以包含 `Content` 类型的元素。为了将此聚合正确映射到 OWL，我们执行以下步骤。

===== [原文第 9 页] =====

[图：包（类层面）（Bag (Class level)），图见原文档]

我们在 OWL 中创建一个 `Container` 类。在 `Container` 类与 `Content` 类之间插入一个名为 `Bag` 的新类。`Bag` 类用于通过属性 `hasContent` 表示 `Content` 的一次出现。属性 `hasContent` 被声明为函数性的（functional），这意味着一个 `Bag` 的实例通过 `hasContent` 属性只能链接到一个 `Content` 实例。图 4 表示图 3 所示模式的实例化，说明如何将一个包含重复元素的 EXPRESS 包转换为 OWL。`Container` 的一个实例（cont）链接到 `Bag` 类的两个不同实例（b1 和 b2）。这两个实例又各自链接到 `Content` 类的同一实例（elem1）。由于 b1 与 b2 不同，本体中就包含了 elem1 元素在该聚合中出现两次这一事实。

[图：包（个体层面）（Bag (Individual level)），图见原文档]
===== [原文第 10 页] =====

#### 2.2.4 抽象实体与抽象类

EXPRESS 中的实体可以被声明为抽象的。其含义与面向对象编程中相同：抽象实体不能被直接实例化，但可以被子类化。作为例子，考虑下面两个实体：

```
ENTITY document_reference
ABSTRACT SUPERTYPE;
assigned_document : document;
source : label;
END_ENTITY; -- document_reference
ENTITY cc_design_specification_reference
SUBTYPE OF (document_reference);
items : SET [1:?] OF specified_item;
END_ENTITY; -- cc_design_specification_reference
```

在这个取自 AP203 的例子中，实体 `document_reference` 被声明为抽象的，实体 `cc_design_specification_reference` 被定义为其子类型。这意味着实体 `document_reference` 不能被直接实例化，而 `cc_design_specification_reference` 可以被实例化。

OWL 没有提供任何可用于转换 `ABSTRACT` 关键字的特性，也就是说，OWL 类不能被声明为抽象的。用一个 OWL 类来表示抽象实体会带来一个问题：由于开放世界假设，我们不能假定该 OWL 类永远不会被实例化。为克服这一问题，我们可以将各子类型类声明为超类型的划分（partition）。划分强制超类型的实例至少属于某一个子类型。这是通过声明超类型的实例集合等价于其所有子类型的实例集合来实现的。在这种情况下，如果某个体被声明为 `document_reference` 的实例而不是 `cc_design_specification_reference` 的实例，推理器就会检测到不一致。然而，这一方案只有在超类型和所有子类型都声明在同一模式之中时才有效。出于这些原因，我们选择忽略 `ABSTRACT` 关键字。

#### 2.2.5 继承

为了规定实体所允许的子类型组合，EXPRESS 提供了三个关键字：`ONEOF`、`ANDOR` 和 `AND`。它们与 `ABSTRACT` 关键字一起，限制实例化机制的使用。

`ONEOF`：`ONEOF` 关键字以一个实体列表作为参数，它规定这些实体中只能有一个被实例化。在 OWL 中，通过将各子类定义为不相交可获得等价的行为：当某个体同时是其中两个子类的实例时，就会检测到不一致。我们将 `ONEOF` 列表所包含的类集合标记为不相交。另一种解决方案是

===== [原文第 11 页] =====

使用 XOR 的逻辑定义。我们也可以使用 OWL 的交、并、补运算来转换 `AND`、`OR` 和 `NOT`，但这会增加本体的复杂度，因为公式长度会随所涉元素数量的增加而急剧增长。因此，我们选择第一种方案。

`ANDOR`：当未定义具体约束时，实例化的默认关键字是 `ANDOR`。这意味着实例可以属于多个子类。在 OWL 中，由 `ANDOR` 连接的一组实体通过 OWL 中相应类的并集来转换。我们首先使用 ObjectUnionOf 构造表示各子类的并集，然后声明该并集与父类等价。

`AND`：`AND` 运算符要求对象必须是所有子类的实例。为了在 OWL 中表示这一约束，我们使用 ObjectIntersectionOf 构造来连接各子类。

### 2.3 OWL 本体对 STEP 的益处

OWL 2 RL（规则语言，Rule Language）[18] 建立在描述逻辑（Description Logic，DL）之上，后者是一族知识表示语言。这些语言可用于按照一种预定义且得到充分理解的形式体系来定义领域概念。概念用于表示领域的对象，而角色用于表示这些概念之间的关系。OWL 表示所带来的益处取决于 OWL 表达能力的级别。OWL 的表达能力用不同的字符来表示，例如 OWL 2 RL 是 SROIQ(D)。这种表达能力记法的解释见 [10]。在 [10] 中，作者给出了产品建模中 DL 语义公理的示例，并强调 DL 语义可以在推理器引擎中实现，以便：

- 检查其一致性；
- 对类层次结构执行推理；
- 对个体到类的隶属关系执行推理；
- 对模型进行查询和搜索。

#### 2.3.1 一致性检查

一致性检查过程可以在两个不同的层面应用，即模式层面和实例层面。在模式层面，一致性检查将判定某一概念的实例化是否会在模型中造成不一致。在实例层面，一致性检查过程检查被声明为实例的个体是否满足它所实例化的类的定义。

目前已有一些可用于检查 EXPRESS 模式和 Part 21 文件一致性的程序库。而在 OntoSTEP 中，一个 DL 推理器同时执行这两类一致性检查。检查转换所得 OWL 类与个体的逻辑一致性，是使用推理过程的必要条件。正如第 4 节后文将看到的，几何之外信息的集成

===== [原文第 12 页] =====

使我们能够执行 EXPRESS 中不具备的高级一致性检查。

#### 2.3.2 推理过程

推理过程是 EXPRESS 社区所不具备的一种机制。推理过程利用情境中的数据证据，并使用某些问题求解策略得出结论 [19]。推理过程就是得出这些结论的过程，由推理器执行。推理器以知识库作为数据来源（例如概念、角色和公理）来得出结论。公理与概念定义的表达能力取决于所使用的逻辑语言。

一旦推理器在我们的本体上应用了所有推理过程，新的知识和数据就变为可用。这些新的数据和知识可以同时出现在模式层面和实例层面。这些动态修改在 EXPRESS 中是无法做到的。随后可以使用查询机制来查询这些新数据，它们代表了原始本体的一个丰富版本。

#### 2.3.3 查询

执行查询是为了从大量信息中检索特定数据。这一机制在 STEP 中并不现成存在，尽管已经开发出一些此类机制 [20]。在我们的案例中，我们执行查询以从 OntoSTEP 文件中检索某些特定的产品信息。CAD 文件中包含的信息先被转换为 OWL 表示，然后进行一致性检查、推理，最后被查询。

目前实践中有两种在 OWL 本体上执行查询的方法。第一种方法使用一种称为 SPARQL 查询语言（SPARQL Query Language，SPARQL）[21] 的语言，第二种方法使用语义查询增强网络规则语言（Semantic Query-Enhanced Web Rule Language，SQWRL）[22]。OntoSTEP 让用户可以自由选择任何查询语言。

SPARQL 是专门为资源描述框架（Resource Description Framework，RDF）模型开发的，因此我们需要先将 OWL 本体转换为 RDF，再执行 SPARQL 查询。SPARQL 有两大缺点。第一，从 OWL 到 RDF 的转换会增加计算时间。第二，Pellet [23] 推理器不支持若干 SPARQL 内置函数，例如 DESCRIBE、OPTIONAL 或 FILTER。SPARQL 为 RDF 而开发，而 SQWRL 则是专为 OWL 开发的。与 SPARQL 不同，SQWRL 基于 SWRL [12]，不需要任何 RDF 桥接。SQWRL 不仅提供许多内置函数，还提供一些经典的聚合函数，如最大值、最小值、求和或平均值 [24]，这些都是 SPARQL 所缺少的。虽然 SQWRL 更适合 OWL，但我们发现了它的两个问题。第一，它基于专有引擎 Jess [25]，这是目前处理 SQWRL 查询的唯一可用选项。第二，由于基于 SWRL，SQWRL 不允许将函数组合使用，例如无法查询"平均值中的最大值"。

===== [原文第 13 页] =====

## 3 OntoSTEP 的实现

上一节讨论了从 EXPRESS 模式和实例文件生成本体所需的变换规则与映射。我们现在给出这些规则和映射的一种实现。这里的主要目标是创建从 STEP 数据生成本体的工具。这些工具同时转换模式文件和实例文件（Part 21）。

我们使用 Protégé [17] 编辑器来实现 OntoSTEP。Protégé 是一个免费、开源的本体编辑器和知识库框架，是编辑和管理知识库时使用最广泛的工具之一。Protégé 架构允许第三方开发者用 Java 编写自己的扩展。

本实现包括以下步骤：从 EXPRESS 模式生成 OWL 模式（用于创建 TBox 的模式转换）、从 Part 21 文件生成 OWL 个体（用于创建 ABox 的模式实例化），以及开发一个在 Protégé 环境中集成 TBox 与 ABox 的插件。我们还将把 OntoSTEP 与 CPM-OAM 结合（图 5 中的步骤 3），以创建一个表示几何之外信息的本体。

### 3.1 用于创建 TBox 的模式转换

EXPRESS 模式文件的转换分两个阶段进行。首先，我们获取该模式的语法树。其次，我们通过应用第 3 节所述的规则来转换这些信息（译注：原文此处写的是"第 3 节"，但按上下文，所述映射规则实际位于第 2 节，此处按原文直译）。以下段落解释这两个阶段。

为了获得 EXPRESS 模式的语法树，我们使用一个开源的 EXPRESS 解析器 [26]。该解析器使用 ANTLR（ANother Tool for Language Recognition，另一种语言识别工具）[27] 解析器生成器实现。ANTLR 根据 EXPRESS 文法规则创建一个解析器，用于获取任何 EXPRESS 模式的结构，其结果就是表示模式中所含信息的一棵语法树。

ANTLR 还提供了扫描语法树并根据所遇元素触发特定动作的设施。例如，在我们的实现中，检测到 `ENTITY` 关键字就会在 OWL 中创建一个类。

我们使用开源的 OWL 应用编程接口（OWL Application Programming Interface，OWL API）[28] 来为 OWL2 创建本体。该 API 被 Protégé 4 [17] 所使用。

### 3.2 用于创建 ABox 的模式实例化

为了将 Part 21 文件中所含的 EXPRESS 实例映射为 OWL 个体，我们首先从 Part 21 文件中获取 EXPRESS 实例信息，然后处理这些信息，将其转换为 OWL 个体。

===== [原文第 14 页] =====

在 STEP 中，有一种称为标准数据访问接口（Standard Data Access Interface，SDAI）[29] 的机制，用于管理以 EXPRESS 模式定义的数据。SDAI 规定了对若干流行语言（C、C++ 和 Java）的绑定。我们使用了来自 Java SDAI（JSDAI）[30] 的开源 SDAI 实现，将 EXPRESS 实例和属性转换为 OWL 个体及其属性（ABox）。对每个实例都创建一个个体，并获取和转换其属性。结果是一个包含所有个体及这些个体上断言（ABox）的文件。同时还导入了 EXPRESS 模式的 TBox 转换结果，因为它包含 OWL 类的定义。

[图：OntoSTEP 的实现（Implementation of OntoSTEP），图见原文档]

### 3.3 OntoSTEP 的 Protégé 插件

本实现的第三步也是最后一步，是在 Protégé 编辑器中集成模式转换与 Part 21 转换。这一集成通过编辑器提供的插件平台

===== [原文第 15 页] =====

来完成。该平台允许开发者通过开发自己的插件来扩展 Protégé 的能力。我们开发的 OntoSTEP 插件在 Protégé 中提供了两个新的菜单选项：一个选项用于转换模式，另一个选项用于实例化模式。生成的本体通过 Protégé 显示，用户随后可以自由操作该本体。OntoSTEP 的这一实现总结于图 5。

## 4 使用 OntoSTEP 扩展 STEP 以纳入几何之外信息

OntoSTEP 是可以扩展的，因为 OWL 模式和个体可以通过纳入其他包含几何之外信息的扩展来加以丰富。在 [14] 中，作者解释了 CPM 从 UML 到 OWL 的转换。以 UML 等其他语言编写的扩展也可以转换为 OWL，但这超出了本文的范围。我们使用该字体来表示 CPM 术语。

### 4.1 纳入几何之外信息的动机

NIST 开发了核心产品模型（CPM）[15]，提供了一个开放、通用且可扩展的产品模型。CPM 旨在捕获整个产品生命周期中共享的全部产品信息。CPM 的关键概念是制品（`Artifact`）和特征（`Feature`）。`Artifact` 表示一个产品；子制品（sub-artifact）关系允许进行产品分解。`Feature` 定义为制品形态中具有特定功能的那一部分。CPM 中还描述了 `Artifact` 的不同特性：功能（`Function`）描述制品应当做什么；形态（`Form`）描述针对 `Function` 所规定问题的一个设计解，CPM 中的 `Form` 由几何（`Geometry`）和材料（`Material`）组成；行为（`Behavior`）描述 `Artifact` 如何实现 `Function`。CPM 还定义了不同种类的关系，例如约束（`Constraint`）或使用（`Usage`），用来链接上述所有概念。

由于 CPM 是一个通用产品模型，因此创建了一个称为开放装配模型（OAM）[31] 的扩展，以便纳入装配表示。CPM 中定义的一些通用概念被特化为装配特定的概念。例如，`Artifact` 被特化为装配（`Assembly`）和零件（`Part`）。其中特别关注制品之间的连接（`MoveableConnection` 可动连接、`FixedConnection` 固定连接、`IntermittentConnection` 间歇连接等）。这些连接还可以描述参数化的装配约束，并且可以包含公差信息。

我们同时使用 CPM/OAM 和 STEP AP203 来捕获产品设计信息。CPM 与 AP203 共享若干概念，例如 CPM 的 `Artifact` 类与 AP203 的 `Product` 实体指的是

===== [原文第 16 页] =====

同一概念。此外，这两个模型都能规定制品之间的关系。集成的目标在于确保表示同一知识的信息确实被识别为同一知识。

为了使集成成为可能，数据必须以同一种语言表达。为了得到 OWL 中的集成表示，我们使用了前文介绍的从 EXPRESS 到 OWL 的转换工具，以及 [14] 中说明的 CPM/OAM 的 OWL 版本。

### 4.2 一个 OntoSTEP 示例

本节展示如何通过一个时钟设计将 AP203 与 CPM 相结合。AP203 用于创建产品的三维 CAD 模型，而 CPM 和 OAM 用于表示该产品的功能分解以及零件之间的关系。

#### 4.2.1 功能分解

第一步是对时钟装配体执行功能分解。识别出装配体的各个零件，并给出它们的功能。这一设计阶段的结果是一个由六个子装配体组成的装配体。在 CPM 中，为该装配体和每个子装配体各创建一个 `Artifact`，并用 `subArtifacts` 关系将它们关联起来。然后，为每个 `Artifact` 创建一个功能，并通过 `functionOfArtifact` 关系与之链接。表 2 列出了这些子装配体及其相应的功能。

| **子装配体** | **功能** |
|---|---|
| 减速器（Speed-reduction） | 改变角速度 |
| 擒纵机构（Escapement） | 传递运动 |
| 重锤（Weight） | 提供能量 |
| 钟摆（Pendulum） | 产生运动 |
| 表盘（Face） | 显示读数 |
| 框架（Frame） | 支撑 |

表 2：时钟的功能分解

#### 4.2.2 时钟的几何定义

下一步是用 CAD 系统进行产品设计。这些装配体使用 Pro/ENGINEER [32] 创建，并以符合 AP203 的 Part 21 文件保存。零件在 CAD 文件和 CPM 模型中被设置为同名，以便于映射。图 6 展示了减速器子装配体。

===== [原文第 17 页] =====

[图：减速器子装配体的三维表示（3D representation of the Speed-reduction subassembly），图见原文档]

#### 4.2.3 几何信息与几何之外信息的数据集成

前面的步骤使设计者能够使用两种不同的数据模型创建两个不同的装配体：AP203 模型和 OAM 模型。使用语义技术的好处在于能够引入外部知识以创建更丰富的模型。例如，在本例中，我们可以断言：在 AP203 模型中具有几何表示的时钟，与在 CPM 中具有功能的时钟是同一个时钟。于是，两个模型中关于该产品的全部知识都将被共享。

为了集成几何数据，我们遵循前一节定义的步骤。首先必须生成 AP203 的 OWL 表示，也就是 CAD 文件用来表示产品的那个 EXPRESS 模式。这通过在 Protégé 中使用 OntoSTEP 插件转换该 EXPRESS 模式来实现。模式的转换结果保存在一个文件中，以便所有相关的 Part 21 转换复用。第二步是使用 OntoSTEP 插件将我们的 CAD 文件转换为 OWL。这一转换要求模式已经被转换，因此需要选择并导入先前创建的那个本体。转换完成后，CAD 文件中描述的所有信息都可在 Protégé 中使用。接下来，需要识别 CPM 与 AP203 中哪些概念是等价的。主要的等价关系存在于 CPM 的 `Artifact` 类与 AP203 的 `Product` 实体之间。我们的目标将是匹配这两个概念的个体，以获得产品的单一视图。就集成应如何执行而言，我们考虑了三个复杂度层次。最容易的是一个能够根据可用信息"猜出"两个模型中哪些零件等价的算法，例如它可以比较两个模型中的装配树。最难的是手工执行集成，因为那样将无法"猜测"，设计者每次在 CAD 中创建零件时都得在 CPM 中断言其等价性。一个简单的折中办法是让等价的零件在两个模型中同名，在这种情况下，一条基于名称建立等价关系的简单规则就足够了。我们使用语义网规则语言（SWRL）来实现这条规则：

===== [原文第 18 页] =====

```
cpm:Artifact(?art) ^ cpm:hasName(?art, ?artName) ^ ap203:product(?prod) ^
ap203:product_has_name(?prod, ?prodName) ^ ap203:toString(?prodName,
?prodNameVal) ^ swrlb:equal(?prodNameVal, ?artName) => sameAs(?art, ?prod)
```

[图：Protégé 中的 16 齿齿轮（16-teeth gear in Protégé），图见原文档]

### 4.3 OWL 的益处

2.3 节所述的益处在本例中尤为有用。一致性检查确保每个类——无论是某个实体的转换结果还是某个类型的转换结果——都确实可实例化（它们是可以使用的）。此外，还检查 Part 21 的转换结果，以判定实例是否按预期方式使用。

一旦本体通过验证，推理机制便使用逻辑来确定每个被转换个体的类型。SWRL 规则也由推理器执行。随后生成产品的单一集成视图，因为该本体合并了几何信息与几何之外信息。图 7 展示了 Protégé 中 16 齿齿轮（名为 "Art_23"）的结果，该齿轮是减速器子装配体的一部分。图中做了标注，以指明各个体（Part 21 与 CPM 实例）及其类（AP203 与 CPM）的不同来源。
===== [原文第 19 页] =====

该图中的窗口垂直分割为三个部分。左侧部分包含本体中所有 OWL 个体的列表。这里选中的是 16 齿齿轮，因此名为 "Art_23" 的个体被高亮显示。中间部分显示所选个体作为实例隶属的所有类。以粗体文本书写的陈述是显式断言的，而以常规文本书写的陈述是推断得到的。在本例中，个体 Art_23 被显式声明为 `Artifact`。由于 Art_23 与 i53363 也是同一个体，因此为 Art_23 推断出了 `product` 类型。窗口右侧部分包含所选个体的所有对象属性断言和所有数据属性断言。作为对象属性断言的例子，该齿轮通过 CPM 对象属性 `artifactHasAspect` 链接到功能 Fn_07（Transmit_motion）；该齿轮还通过 AP203 对象属性 `product_has_id` 链接到标识符 `i53363_id`。在数据属性断言方面，该齿轮具有一个属性 `hasName`，其值为 "Art_23"。

现在可以利用这一集成系统来查询本体了。我们给出两个查询，它们同时使用 CPM 和 STEP 信息来回答设计者可能提出的简单问题。

第一个查询是检索 CAD 系统中定义的某个零件的功能。该查询的输入是 CAD 系统中定义的该零件的标识符，预期输出是表示该零件功能的一个字符串。下面的 SQWRL 查询检索产品 i53363 的功能：

```
cpm:Artifact(i53363) ^ cpm:Function(?func) ^ cpm:artifactHasAspect(i53363,
?func) ^ cpm:hasName(?func, ?name) => sqwrl:select(?name)
```

由于此前执行的集成，产品 i53363 被识别为 `Artifact` Art_23。因此，i53363 获得了 Art_23 的属性，包括功能 Fn_07（Transmit_motion）和 Fn_12（Change_angular_speed）（见图 7）。由此，我们能够推断出 16 齿齿轮执行传递运动和改变角速度的功能，而仅凭 CAD 模型是无法做到这一点的。

第二个查询是检索通过固定连接与某一特定零件相连的零件。CPM 类 `FixedConnection` 是一种 `ArtifactAssociation`，用于陈述两个零件物理连接且具有固定接头。关系 `artifactAssociation2Artifact` 将该连接与所涉及的两个零件链接起来。与前一查询一样，输入将是 CAD 系统中定义的某一零件：16 齿齿轮。下面的 SQWRL 查询给出了预期结果：

```
cpm:Artifact(i53363) ^ cpm:FixedConnection(?fc) ^
cpm:artifactAssociation2Artifact(?fc, i53363) ^
cpm:artifactAssociation2Artifact(?fc, ?art)=> sqwrl:select(?art)
```

===== [原文第 20 页] =====

该查询返回在 CPM 和 CAD 系统中表示一根轴的个体。由于 `FixedConnection` 类仅在 CPM 中定义，这一知识无法仅凭 CAD 来表示。

## 5 基于元模型的模型变换

到目前为止，我们描述了从 EXPRESS 到 OWL 的映射规则及其 Java 实现。表 1 所示的转换方案是一种易于理解的高层描述。然而，具体实现需要处理诸如语言文法和程序库之类的底层细节。实现该转换的一种更直接的途径是使用高层模型变换，它使领域专家能够专注于高层的映射规则，而不必担心底层的语言细节。

模型变换是一组良定义的规则序列，它接受一个输入模型（例如 EXPRESS 模型）并产生一个输出模型（例如 OWL 模型）。虽然这些变换通常如本文所述被构思为高层映射，但它们往往是用 Java 之类的过程式编程语言实现的。然而，模型变换领域的最新进展使我们能够以更形式化、更高层、更可视化的表示来规约这些映射。借助这些技术，变换本身可以被规约为模型。将变换自身规约为模型，使我们能够更好地理解、分析和归档变换。在考虑这些规约的长期保留时，这一点尤其重要。

系统工程中的元模型是捕获一个领域的显著概念和关系以及定义该领域的规则的模型。基于元模型的变换提供了两个领域（称为源领域和目标领域）之间映射的一种高层规约（例如从 EXPRESS 到 OWL），更易于理解和分析。当源领域和目标领域发生变化时，这些高层规约也更易于演进。

第 2 节描述了我们用来将 STEP 模型转换为 OWL 的映射规则。在本节中，我们根据这些映射规则创建一个模型变换。作为示例，我们为 EXPRESS 和 OWL 创建了元模型（分别派生自 [33] 和 [34] 中先前发布的这两种语言的元对象设施（Meta-Object Facility，MOF）元模型的一个子集）。我们基于先前的映射描述规约了模型变换规则，并使用一个自动模型变换工具执行该变换。该示例将在下文描述。

### 5.1 使用 GME/GReAT 的示例

作为一项原型研究，我们使用了通用建模环境（Generic Modeling Environment，GME）[35]——一个由范德比尔特大学（Vanderbilt University）开发的领域建模工具——为 EXPRESS 和 OWL 的子集创建元模型。这些元模型用带构造型（stereotyped）的统一建模语言（UML）类图定义，如图 8 和图 9 所示。这些元模型中使用的记法

===== [原文第 21 页] =====

属于 GME 工具的原生元语言，该元语言派生自 UML 类图。关于该元语言的更多细节见 [36]。本例中使用的 EXPRESS 和 OWL 元模型是通过提取 [33] 和 [34] 中定义的 MOF 元模型的一个小子集创建的。我们使用 Arial Unicode MS 字体来表示 GME 中定义的概念。例如，图 8 展示了 EXPRESS 元模型的一个子集，其中定义了称为 `EntityType` 和 `Attribute` 的概念。`Attribute` 有一个称为 `attributetype` 的关系，将它连接到 `ParameterType`（`ParameterType` 以斜体显示，表示它是一个抽象类型）。连接被建模为 UML 关联类，连接上的角色名（'srcattributetype' 和 'dstattributetype'）由 GME 工具集用来跟踪实例模型中的源对象和目标对象。`ParameterType` 有三个子类型，即 `SimpleType`、`DefinedType` 和 `EntityType`。

图 9 展示了 OWL 元模型的一个子集。它定义了 `OWLClass` 和 `Property` 等概念。`OWLRestriction` 是 `OWLClass` 的一个子类型。`OWLClass` 与 `Property` 之间有一个称为 `DomainForProperty` 的关系。该连接的角色名 'srcDomainForProperty' 和 'dstDomainForProperty' 由 GME 用来跟踪该连接的源对象和目标对象。

[图：EXPRESS 元模型的代表性子集（Representative Subset of Express Meta-model），图见原文档]

===== [原文第 22 页] =====

[图：OWL 元模型的代表性子集（Representative Subset of OWL Meta-model），图见原文档]

接下来，我们将本文所述的映射规则规约为高层的模型变换规则。我们使用图重写与变换（Graph Rewriting And Transformation，GReAT）工具套件 [37] 来规约并执行该模型变换。GReAT 允许我们将变换规则规约为图变换，做法是把输入和输出模型中的概念和关系当作图的节点和边。这些规则规约了输入中必须匹配的部分，以及输出中需要新建的部分。图 10 展示了在 GReAT 中规约的变换，其中两条规则被展开以显示细节。第一条规则 CreateOWLClass 规定为 EXPRESS 模式中的实体创建相应的 OWL 类。该规则表示必须在输入 EXPRESS 模式中匹配 `EntityType` 的实例，并且对于每个匹配到的实体，必须在输出 OWL 模式中创建一个 `OWLClass`。规则 AssignDomains 为输出模型中先前创建的 OWL 属性指派域，它对应于输入模型中的属性类型。

===== [原文第 23 页] =====

[图：从 EXPRESS 到 OWL 的模型变换（Model transformation from EXPRESS to OWL），图见原文档]

GReAT 工具套件允许我们既按顺序也并行地组织变换规则，并将其分层封装，从而便于分析和管理这些规则。变换规则中的每个元素都必须来自两个元模型之一。变换规则中规约的模式不得违反元模型。这确保了输出模型与 OWL 元模型一致，降低了产生错误输出模型的可能性。还有其他一些验证方法和技术可用于做进一步的分析，以确保变换产生了正确的结果。

## 6 结论与未来工作

本文提出了一种将 EXPRESS 定义的 STEP 模式和 Part 21 文件转换为 OWL 的方法。我们描述了从

===== [原文第 24 页] =====

EXPRESS 到 OWL 转换的映射规则，并通过一个示例概述了 OWL 转换的益处。这一映射给出了一个语义丰富的产品模型——我们称之为 OntoSTEP——它可以很容易地与 OWL 本体集成。当今的制造系统必须处理超出基本三维几何的产品生命周期信息。本文将 OntoSTEP 与另一个本体相结合以加入几何之外信息，从而得到一个新的语义丰富的产品模型。我们还解释了可以在丰富后的模型上执行的额外益处——推理、推理过程和查询。我们开发了一个 Protégé 插件，使所设计产品的几何之外信息能够纳入 OntoSTEP 表示。该 Protégé 插件可从 http://www.nist.gov/mel/msid/ontostep.cfm 下载。我们还说明了这些映射规则如何通过基于元模型的模型变换来实现。

这种方法生成的 OWL 本体在本文所述示例之外还有若干应用。其中一项应用——工程数据的长期保留——在下文描述。

### 6.1 长期知识保留

NIST 长期知识保留（Long Term Knowledge Retention，LTKR）项目的目标是定义指南和信息模型，以实现数字项目模型数据及其他工程相关文档的有效归档与检索。长期知识保留的核心挑战之一，是对以已经过时的格式存储的数据的解释。OWL 之类的技术使我们能够以适合长期保留的、计算机可解释的形式来表示知识。OWL 表示是通用且开放的，这与专有格式形成对照。这使得工具支持能够在专有格式的通常生命周期之后仍广泛可用。OWL 的通用性允许我们把从其他文档（例如需求规约）中提取的非几何信息，并入从 CAD 文件中提取的信息。这满足了一项重大需求，有助于以连贯的方式管理多个工程文档的归档。它还允许从归档文档中提取描述性信息，以及对归档文档进行搜索和检索。

**免责声明**

NIST 不打算也不暗示对任何商业产品的批准或认可。本报告中提及某些商业软件是为了便于更好地理解。此类提及既不意味着 NIST 的推荐或认可，也不意味着所提及的软件必然是可用于该目的的最佳选择。

## 7 参考文献

1. Subrahmanian, E., Rachuri, S., Fenves, S., Foufou, S., and Sriram, R. D., "Product lifecycle management support: A Challenge in supporting product design and

===== [原文第 25 页] =====

manufacturing in a networked economy," Int.J.Product Lifecycle Management, Vol. 1, No. 1, 2005, pp. 4-25.
2. Sudarsan, R., Subrahmanian, E., Bouras, A., Fenves, S., Foufou, S., and Sriram, R. D., "Information sharing and exchange in the context of product lifecycle management: Role of standards," Computer-Aided Design, 2008.
3. International Organization for Standardization. ISO 10303-1: 1994, Industrial automation systems and integration -- Product data representation and exchange -- Part 1: Overview and fundamental principles.
4. International Organization for Standardization. ISO 10303-203: 1994, Industrial automation systems and integration -- Product data representation and exchange -- Part 203: Application Protocol: Configuration controlled 3D design of mechanical parts and assemblies.
5. International Organization for Standardization.ISO 10303-214: 2003, Industrial automation systems and integration -- Product data representation and exchange -- Part 214: Application protocol: Core data for automotive mechanical design processes. 2003.
6. International Organization for Standardization. ISO 10303-239: 2005, Industrial automation systems and integration -- Product data representation and exchange -- Part 239: Application protocol: Product life cycle support. 2005.
7. International Organization for Standardization. ISO 10303-11: 1994, Industrial automation systems and integration - Product data representation andexchange - Part 11: Description methods: The EXPRESS language reference manual.
8. Schenck, D., and Wilson, P. R., Information Modeling: The EXPRESS way, Oxford University Press, New York,1994.
9. International Organization for Standardization. ISO 10303-21: 2002, Industrial automation systems and integration -- Product data representation and exchange -- Part 21: Implementation methods: Clear text encoding of the exchange structure.
10. Fiorentini, X., Rachuri, S., Mahesh, M., Fenves, S., and Sriram, R. D., "Description logic for product information models," Proceedings of the ASME International Design Engineering Technical Conferences & Computers and Information in Engineering Conference,2008.
11. OWL Web Ontology Language Overview. http://www.w3.org/TR/owl-features/ . 2004.
12. SWRL, W3C Member Submission. http://www.w3.org/Submission/SWRL/ . 2004.
13. Krima, S., Barbau, R., Fiorentini, X., Rachuri, S., and Sriram, R., "OntoSTEP: OWL-DL Ontology for STEP," National Institue of Standards and Technology, NISTIR 7561, Gaithersburg, MD 20899, USA, 2009.

===== [原文第 26 页] =====

14. Fiorentini, X., Gambino, I., Liang, V., Rachuri, S., Mahesh, M., and Bock, C., "An ontology for assembly representation," National Institute of Standards and Technology, NISTIR 7436, Gaithersburg, MD 20899, USA, 2007.
15. Fenves, S., Foufou, S., Bock, C., Bouillon, N., and Sriram, R. D., "CPM2: A Revised Core Product Model for Representing Design Information ," National Institute of Standards and Technology, NISTIR 7185, Gaithersburg, MD 20899, USA, 2004.
16. Baysal, M. M., Roy, U., Sudarsan, R., Sriram, R. D., and Lyons, K. W., "The Open Assembly Model for the Exchange of assembly and tolerance information: overview and example," Proceedings of the ASME DETC/CIE'04 Conference,2004.
17. Protégé. http://protege.stanford.edu/ . 2008.
18. OWL 2 Web Ontology Language Profiles. http://www.w3.org/TR/owl2-profiles/ . 10-27-2009.
19. Sriram, R. D., Intelligent Systems for Engineering: A Knowledge-Based Approach, Springer 1997.
20. David Koonce, Lizhong Huang, and Robert Judd, "EQL an EXPRESS Query Language," Computers & Industrial Engineering, Vol. 35, No. 1-2, 1998, pp. 271-274.
21. SPARQL Query Language for RDF. http://www.w3.org/TR/rdf-sparql-query/ . 2008.
22. SQWRL. http://protege.cim3.net/cgi-bin/wiki.pl?SQWRL . 2009.
23. LLC. Pellet. http://clarkparsia.com/pellet/ . 2008.
24. SQWRL - Aggregation functions. http://protege.cim3.net/cgi-bin/wiki.pl?SQWRL#nidA20 . 2009.
25. Sandia National Laboratories. Jess Engine. http://herzberg.ca.sandia.gov/ . 2008.
26. Joshua Lubell, and Stephane Lardet. Open Source EXPRESS Parser. http://sourceforge.net/projects/osexpress/ . 2001.
27. ANTLR Parser generator. http://www.antlr.org/ . 2008.
28. University of Manchester. OWL API. http://owlapi.sourceforge.net/index.html . 2008.
29. International Organization for Standardization. ISO 10303-22: Industrial automation systems and integration -- Product data representation and exchange -- Part 22: Implementation methods: Standard data access interface. 1998.
30. LKSoft. JSDAI. http://www.jsdai.net/ . 1-14-2009.

===== [原文第 27 页] =====

31. Sudarsan, R., Young-Hyun, H., Foufou, S., Feng, S. C., Roy, U., Fujun W., Sriram, R. D., and Lyons, K. W., "A Model for Capturing Product Assembly Information ," Journal of Computing and Information Science in Engineering, 2005.
32. PTC. Pro/ENGINEER. http://www.ptc.com/ . 2010.
33. Object Management Group. Ontology definition metamodel. 2008.
34. Object Management Group. Reference Metamodel for the EXPRESS Information Modeling Language RFC. 2008.
35. Ledeczi A, Bakay A, Maroti M, Volgyesi P, Nordstrom G, Sprinkle J, and Karsai G, "Composing domain-specific design environments," Computer, Vol. 34, No. 11, 2001, pp. 44-51.
36. The GME User's Manual. http://www.isis.vanderbilt.edu/projects/GME . 2010.
37. Balasubramanian D, Narayanan A, vanBuskirk C, and Karsai G, "The Graph Rewriting and Transformation Language: GReAT," Electronic Communications of the EASST, Vol. 1, 2006.
