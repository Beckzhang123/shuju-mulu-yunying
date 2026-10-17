# OntoSTEP：OWL-DL 本体（NISTIR 7561 中文全译）

> 原文：OntoSTEP OWL-DL 本体 (NISTIR 7561).pdf ｜ 来源：NIST ｜ 原文页数：34 页

===== [原文第 1 页] =====

NISTIR 7561

OntoSTEP：面向 STEP 的 OWL-DL 本体
（OntoSTEP: OWL-DL Ontology for STEP）

Sylvere Krima

Raphael Barbau

Xenia Fiorentini

Rachuri Sudarsan

Ram D. Sriram

1

===== [原文第 2 页] =====

NISTIR 7561

OntoSTEP：面向 STEP 的 OWL-DL 本体
（OntoSTEP: OWL-DL Ontology for STEP）

Sylvere Krima

Raphael Barbau

Xenia Fiorentini

Rachuri Sudarsan

Ram D. Sriram

制造系统集成部（Manufacturing Systems Integration Division）

制造工程实验室（Manufacturing Engineering Laboratory）

2009 年 5 月

美国商务部

部长 骆家辉（Gary Locke）

美国国家标准与技术研究院（National Institute of Standards and Technology，NIST）

副院长 帕特里克·D·加拉格尔（Patrick D. Gallagher）

2

===== [原文第 3 页] =====

## 摘要

产品模型数据交换标准（STandard for the Exchange of Product model data，STEP）[1] 所含的产品信息主要与几何相关。用于开发该标准的建模语言 EXPRESS 不具备能够实现严格语义的逻辑形式体系。本文提出 STEP 的一个 OWL-DL（Web 本体语言——描述逻辑，Web Ontology Language - Description Logic）[2] 版本（OntoSTEP），它将支持逻辑推理与推理机制，从而增强语义互操作性。OntoSTEP 的开发需要把 EXPRESS 模式转换为 OWL-DL，并把 EXPRESS 实例分类为 OWL 个体。目前我们考虑了 AP203 [3]——交换计算机辅助设计（Computer-Aided Design，CAD）文件时使用最广泛的应用协议（Application Protocol，AP）——以及 STEP Part 21 [4] CAD 文件（即符合 Part 21 所定义数据交换格式的 CAD 文件），并分别将其用于模式级转换与实例级分类。我们将描述一个用以演示 OntoSTEP 的 Web 应用程序。我们目前正在扩展 OntoSTEP，以纳入诸如功能、行为与装配要求等信息。

===== [原文第 4 页] =====

## 目录

- 1 引言 ……… 1
- 2 相关工作 ……… 2
- 3 ONTOSTEP ……… 3
- 3.1 主要概念的映射 ……… 4
- 3.2 实例的映射 ……… 6
- 3.3 附加概念的映射 ……… 8
- 3.3.1 数据类型 ……… 8
- 3.3.2 聚合 ……… 10
- 3.3.3 选择 ……… 15
- 3.3.4 枚举 ……… 15
- 3.3.5 抽象 ……… 16
- 3.3.6 继承 ……… 16
- 3.3.7 唯一性 ……… 18
- 3.4 益处 ……… 18
- 3.4.1 一致性检查 ……… 19
- 3.4.2 推理过程 ……… 20
- 3.4.3 查询 ……… 20
- 4 实现 ……… 21
- 4.1 模式 ……… 21
- 4.2 实例 ……… 22
- 4.3 Web 应用程序 ……… 22
- 5 用例 ……… 22
- 6 结论与未来工作 ……… 26
- 免责声明 ……… 26

===== [原文第 5 页] =====

## 图目录

- 图 1：OntoSTEP 项目概览 ……… 2
- 图 2：属性 ……… 9
- 图 3：Bag（类级） ……… 10
- 图 4：Bag（个体级） ……… 11
- 图 5：List（类级） ……… 12
- 图 6：List（个体级） ……… 13
- 图 7：List（个体级） ……… 13
- 图 8：List（个体级） ……… 14
- 图 9：List（个体级） ……… 14
- 图 10：模式翻译过程 ……… 21
- 图 11：Web 应用程序 ……… 23
- 图 12：Protégé 编辑器中的本体：推理前后 ……… 24
- 图 13：产品与装配体可视化 ……… 25

## 表目录

- 表 1：EXPRESS 到 OWL 基本概念的翻译 ……… 5
- 表 2：EXPRESS 到 OWL 简单数据类型的翻译 ……… 8
- 表 3：短形式与长形式名称之间的映射 ……… 11

===== [原文第 6 页] =====

## 1 引言

制造类组织花费大量资源来理解并应用产品生命周期管理（Product Lifecycle Management，PLM）方法。PLM 方法使组织能够以集成的方式管理从概念到报废处置的产品组合 [5]。产品信息的表示与管理是 PLM 成功实施的关键。

为支持产品数据在产品全生命周期中的交换，国际标准化组织（International Organization for Standardization，ISO）制定了产品模型数据交换标准（STEP）[1]（ISO 10303），该标准仍在不断演进，以满足现代计算机辅助设计（CAD）与计算机辅助工程（Computer-Aided Engineering，CAE）系统的需求。STEP 中可实施的数据规范由各应用协议（AP）表示。使用最广泛的 AP 包括用于交换 CAD 文件的 AP203 [3] 与 AP214 [6]，以及面向产品生命周期支持（Product Life Cycle Support，PLCS）的 AP239 [7]。这些 AP 主要关注产品管理数据与几何信息。遗憾的是，功能（function）与行为（behavior）的表示不在其范围之内。我们将功能与行为这类概念称为"超越几何的信息"（beyond geometry information），因为它们大多与产品的几何相关。

STEP 的各 AP 使用 EXPRESS 语言定义。EXPRESS（ISO 10303-11）[8] 是 ISO 为建模 STEP 实体而设计的一种数据建模语言。开发 EXPRESS 旨在增强产品建模，并为描述"设计、制造和维护产品所需的信息"提供支持。数据模型（即模式，schema）在 EXPRESS 中表示为一个由概念构成的网络。概念被称为实体（entity），概念之间的关系被称为属性（attribute）。因此，实体与属性是 EXPRESS 的基本构造。STEP Part 21 [4] 定义了按给定 EXPRESS 模式表示数据的语法。

目前已开发出许多工具，用于检查 EXPRESS 信息模型的语法以及实例相对于信息模型的有效性。遗憾的是，这些工具是专门为 STEP 实施者和使用者开发的，因此其用途局限于 EXPRESS 产品建模领域。此外，由于 EXPRESS 并非建立在形式语义之上，这些工具的质量难以检验。

我们的目标是通过将 STEP 翻译为 OWL-DL [2]（Web 本体语言——描述逻辑）来解决这些问题。OWL-DL 允许应用相应机制来检查模型与数据的有效性、检查实例的一致性并推断新知识。这些机制由称为推理器（reasoner）的软件工具执行。由于这些机制建立在形式语义之上，模型质量的度量也更为容易。在本文后续部分，我们将翻译后的 STEP 称为 OntoSTEP。OntoSTEP 可用来表达 STEP 文件中的产品信息并对其进行语义丰富化。在我们的用例中，我们将 STEP AP 203 数据模型与 Part 21 CAD 文件翻译为 OWL。该用例所遵循的方法论完全适用于任何其他 STEP AP 与任何 Part 21 文件。

两个 CAD 系统之间的语义互操作性需要一个如图 1 所示的框架。OntoSTEP 是迈向构建此类框架的第一大步。语义模型不仅支持产品几何概念的表示，也支持"超越几何"概念的表示。图 1 的上半部分展示了我们此前的工作，下半部分则代表我们当前的关注点以及 OntoSTEP 的定位。

1

===== [原文第 7 页] =====

[图：图 1——OntoSTEP 项目概览，图见原文档]

（译注：图 1 中的主要标签自上而下为：超越几何数据（Beyond geometry data）、语义 CPM/OAM（Semantic CPM/OAM）、高层信息（High level information）、按领域特定属性分类（Classified according to domain specific properties）、添加领域本体（Adding domain ontology）、扁平分类 CPM/OAM（Flat Classification CPM/OAM）、分类（Classification）、推理器（Reasoner）、重分类（Reclassification）、SWRL 引擎精化（SWRL Engine Refinement）、CAD 模型（CAD model）、CAD 模型翻译（CAD model translation）、本体组合（ontologies combination）、翻译（translation）、几何数据（Geometry data）、Part 21 文件（Part 21 file）、OntoSTEP、AP203、EXPRESS 模式（EXPRESS Schema）、详细信息（Detailed information）、本项目的焦点（Focus of this project）。）

在我们此前的工作 [9] 中，我们创建了一个语义模型，其中包含来自美国国家标准与技术研究院（NIST）核心产品模型（Core Product Model，CPM）[10] 与开放装配模型（Open Assembly Model，OAM）[11] 的超越几何概念（即图 1 中的"语义 CPM/OAM"）。该模型采用 OWL-DL 1.0 [2] 开发，并用语义网规则语言（Semantic Web Rule Language，SWRL）规则 [12] 加以丰富。第三方推理器可对输入的实例重新分类，而 SWRL 规则允许对模型进行精化与改进。

未来，我们计划将 OntoSTEP 与 CPM、OAM 的语义模型相结合：这种组合模型的实例化可以部分地从 Part 21 CAD 输出文件自动完成。一个面向 CAD 应用的插件将使设计产品的超越几何信息得以纳入 CAD 模型之中。这样，超越几何信息与几何信息就将表示在同一个一致的模型中。

本文的组织结构如下。第 2 节回顾与 OntoSTEP 相关的工作。第 3 节介绍 OntoSTEP 的映射规则。第 4 节给出我们实现的具体细节以及实现它所用的工具。第 5 节讨论 OntoSTEP 的一个用例。最后，第 6 节给出我们的结论与未来计划。

## 2 相关工作

本节讨论两项旨在开发从 EXPRESS 到 OWL 翻译的相关工作。下面说明这些工作的作者所采用的方法及其主要贡献。

智能自描述技术与环境网络（Intelligent Self-describing Technical and Environmental Networks，S-TEN）[13] 是一个由欧洲共同体资助的项目。其目标之一是"为科学与工程应用开发语义网的潜力"。该项目描述了 EXPRESS 与 OWL 之间的双向翻译。

2

===== [原文第 8 页] =====

要理解 S-TEN 项目采用的方法，需要简要回顾 STEP 各 AP 的发展历程。不同的 AP 可能需要共同的组成部分。在首批 AP 创建之时，这些部分被复制并按各 AP 的目标加以改造。目前，各 AP 正在从旧版本迁移到模块化版本。模块化保证了来自某个 AP 的信息可与其他 AP 共享。S-TEN 专注于翻译模块，因此被翻译的部分可在多个 AP 中使用。所以，S-TEN 项目中没有完整覆盖任何一个 AP。STEP 模块也被修改，或为了利用 OWL 的优势，或作为一种改进。例如，一些用于表达关系的实体被直接翻译为关系。此外还添加了新能力，例如对产品标识符更好的管理。EXPRESS 模式翻译完成后会进行人工检查，以确保数据模型在 EXPRESS 与 OWL 中的含义一致。最终的本体存储在数据库中。

S-TEN 项目的交付物包括对 EXPRESS 到 OWL 双向翻译的描述，以及一份尚未翻译的 EXPRESS 特性清单（如可选/强制属性、聚合的界、列表与数组）。作为 S-TEN 项目的组成部分，已开发出若干工具，用于管理和访问基于网络的数据库、将 EXPRESS 模式与实例转换为 OWL、以及将 OWL 数据转换为 EXPRESS [14]。

中国中山大学的 Zhao 与 Liu 提出了一种用 OWL 与 SWRL [15]（OWL 的一种基于规则的语言）表示 EXPRESS 模型的方法论。他们的报告分两部分描述了该方法。第一部分讨论 EXPRESS 模式与 OWL、SWRL 之间的映射。SWRL 通过允许在本体上进行基于规则的推理，为 OWL 增加了更多能力。第二部分将 OWL 本体与 SWRL 规则的组合集成到 Jess [16]（一个 Java 规则引擎）之中。由于 OWL、SWRL 与 Jess 规则均可用可扩展标记语言（EXtensible Markup Language，XML）[17] 描述，因此通过可扩展样式表语言（EXtensible Stylesheet Language，XSL）[18] 变换来实现这一集成。文中描述了该过程涉及的各个步骤。作者还给出了一组可用于在本体上进行查询与推理的工具。

Zhao 与 Liu 还翻译了 EXPRESS 模式中包含的过程式代码。过程式代码指定了可用于计算派生属性或检查数据有效性的算法。由于 OWL 不是过程式语言，作者选择用 Jess 规则来表示 EXPRESS 的过程与函数。然而，这种从过程到 Jess 规则的映射是否适用于所有过程（尤其是 AP 203 中的过程）并不清楚。此外，EXPRESS 语言的某些方面未得到妥善处理。例如，没有提出 EXPRESS 中有序列表的翻译。完成整个翻译的自动化工具已在计划之中，但我们尚未见到任何发布的软件。

## 3 OntoSTEP

我们工作的目标是通过以形式逻辑定义 STEP 模型的语义来提高产品数据的互操作性。本文中，我们将 EXPRESS 模型翻译为 OWL 2 [19]。OWL-DL 是 OWL 的一个基于描述逻辑的子语言，它提供了我们添加语义所需的若干特性：

- 一致性检查（consistency checking）：该机制确保模型内部不存在矛盾；
- 推理（inference）：该能力允许通过逻辑推理提取新知识；
- 可判定性（decidability）：该特性确保推理在有限时间内完成。

3

===== [原文第 9 页] =====

本节介绍将 EXPRESS 翻译为 OWL 的规则，同时介绍对 EXPRESS 模式所产生的实例数据的翻译。

在我们的示例中，我们使用 STEP AP 203 数据模型，因为它是 CAD 系统交换产品几何信息时迄今为止最常用的 EXPRESS 模式。针对该 AP 的方法论完全适用于任何其他 STEP AP。

### 3.1 主要概念的映射

我们通过下面取自 AP203 的例子来说明我们对 EXPRESS 主要概念的翻译。

```
ENTITY product_category;
  name : label;
  description : OPTIONAL text;
END_ENTITY; -- product_category
 
ENTITY product_related_product_category
  SUBTYPE OF (product_category);
  products : SET [1:?] OF product;
END_ENTITY; -- product_related_product_category
 
ENTITY product;
  id : identifier;
  name : label;
  description : text;
  …
END_ENTITY; -- product
```

此例描述了三个实体：`product`、`product_category` 与 `product_related_product_category`。一个产品（`product`）具有标识符、名称和描述。一个产品类别（`product_category`）包含名称，且可以有描述。`product_related_product_category`（产品相关产品类别）是一种 `product_category`，它标识满足该类别所指类型的产品。为简化该例，实际 AP203 实体定义的一些部分已被删去。

EXPRESS 中实体的概念类似于面向对象建模中类的概念：实体可视为现实世界对象（实例）的抽象，并可组织成层次结构。这些层次结构遵循如下继承原则：子实体（本例中的 `product_related_product_category`）继承其超实体（本例中的 `product_category`）的属性，且前者的实例也是后者的实例。属性刻画实体之间或实体与数据之间的关系。属性由名称和类型构成：本例中，实体 `product` 的第一个属性名为 `id`，其类型为 `identifier`。属性可以是可选的，如 `product_category` 中的 `description`；其类型也可以是数据的集合（聚合），如 `product_related_product_category` 中的 `products`。

在我们的翻译中，EXPRESS 的实体与实例分别映射为 OWL 的类与个体。属性对应于 OWL 属性——对象属性（ObjectProperty）把类与类联结起来，而数据属性（DataProperty）把类与数据类型联结起来。属性的定义域（domain）规定了哪些类可以拥有该属性。若不加限制，OWL 中的属性是聚合性的，因此同一个属性可以把一个个体与其他个体联结多次。为规定属性的用法，可以通过 `ObjectExactCardinality` 构造来限制其基数，并通过 `ObjectAllValuesFrom` 构造来限制其取值。对于可选属性，用 `ObjectAllValuesFrom` 构造把实体联结到属性类型与 `owl:Nothing` 类的并集。采用该解决方案是为了显式表达 `OPTIONAL` 关键字的语义：该属性不要求有值。

4

===== [原文第 10 页] =====

本体既可以包含关于类的陈述（TBox），也可以包含关于个体的陈述（ABox）。在我们的翻译中，模式被翻译为一个主要包含类定义与属性定义的本体 [20]。下表概述了我们提出的 EXPRESS 到 OWL 基本概念翻译方案。

**表 1：EXPRESS 到 OWL 基本概念的翻译**

| EXPRESS | OWL |
|---|---|
| 模式（Schema） | 本体（Ontology） |
| 实体（Entity） | 类（Class） |
| ……的子类型（Subtype of） | ……的子类（Subclass of） |
| 取实体类型的属性 | 对象属性（ObjectProperty）。该属性的定义域是与包含该属性的实体相对应的类。该类被限制为具有等于 1 的 `ObjectExactCardinality`，以及对该属性而言等于其实体类型的 `ObjectAllValuesFrom`。 |
| 取简单数据类型的属性 | 数据属性（DataProperty）。该属性的定义域是与包含该属性的实体相对应的类。该类被限制为具有等于 1 的 `ObjectExactCardinality`，以及对该属性而言等于其数据类型的 `ObjectAllValuesFrom`。 |
| 可选属性 | 该属性的值域被限制为具有 `ObjectAllValuesFrom`，等于属性类型与 `Nothing` 类的并集。 |
| 取聚合类型的属性 | 该属性的值域被限制为：对该属性而言，具有与聚合规模相对应的最小基数与最大基数。 |

我们还需要重新定义属性的命名约定。以实体 `product` 与 `product_category` 为例，二者都有 `name` 属性。在 EXPRESS 中，属性定义在实体的作用域之内。而在 OWL 中，属性具有全局作用域，因此 `product` 与 `product_category` 的 name 属性将是同一个。为区分属性，我们选择用实体名作为属性名的前缀。于是，实体 `product` 与 `product_category` 将分别含有属性 `product_has_name` 与 `product_category_has_name`。以下以函数式语法表示的 OWL 语句即是前面实体定义的翻译：

```
SubClassOf(product ObjectAllValuesFrom(product_has_description text))
SubClassOf(product ObjectExactCardinality(1 product_has_description))
SubClassOf(product ObjectAllValuesFrom(product_has_name label))
SubClassOf(product ObjectExactCardinality(1 product_has_name))
SubClassOf(product ObjectAllValuesFrom(product_has_id identifier))
SubClassOf(product ObjectExactCardinality(1 product_has_id))
SubClassOf(product_related_product_category
ObjectAllValuesFrom(product_related_product_category_has_products product))
SubClassOf(product_related_product_category product_category)
SubClassOf(product_related_product_category ObjectMinCardinality(1
product_related_product_category_has_products))
SubClassOf(product_category ObjectAllValuesFrom(product_category_has_name label))
```

5
===== [原文第 11 页] =====

```
SubClassOf(product_category ObjectExactCardinality(1 product_category_has_name))
SubClassOf(product_category ObjectAllValuesFrom(product_category_has_description
ObjectUnionOf(owl:Nothing text)))
SubClassOf(product_category ObjectExactCardinality(1 product_category_has_description))
```

### 3.2 实例的映射

EXPRESS 模式的实例化，是通过创建一个按"交换结构的明文编码——10303-21"（即 Part 21）所定义的文件来完成的。CAD 软件包可以按 STEP 格式导出符合 AP203 模式并符合 STEP Part 21 各项约束的数据。本文将这些导出文件称为"Part 21 文件"。下面给出一个 Part 21 文件，其中包含此前所引示例的实例。

```
ISO-10303-21;
HEADER;
FILE_DESCRIPTION(
/* description */ ('example'),
/* implementation_level */ '2;1');
FILE_NAME(
/* name */ 'gear',
/* time_stamp */ '2008-01-01T00:00:00-05:00',
/* author */ ('Sylvere Krima'),
/* organization */ ('NIST'),
/* preprocessor_version */ ' ',
/* originating_system */ ' ',
/* authorisation */ ' ');
FILE_SCHEMA (('CONFIG_CONTROL_DESIGN'));
ENDSEC;
DATA;
#1=PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#2));
#2=PRODUCT('Gear','Gear','This is a gear');
...
ENDSEC;
END-ISO-10303-21;
```

Part 21 文件包括头部（header）与数据节（data section）。头部包含元数据，例如文件作者与模式引用。本例中的模式是 AP203：Configuration Controlled Design（配置控制设计）。数据节包含作为模式中所定义实体之实例的对象。上面的 Part 21 文件定义了两个对象，每个对象都由一个编号标识。实例的类型与其属性值一并给出。例如，第一个对象的标识号为 1，是 `PRODUCT_RELATED_PRODUCT_CATEGORY` 的一个实例。其前两个属性与超实体 `PRODUCT` 相关，而第三个属性为 `PRODUCT_RELATED_PRODUCT_CATEGORY` 实体所特有。字符串 'part' 是属性 `name` 的值，而属性 `description` 在模式中声明为可选，不含任何数据（`$` 符号）。第三个属性的类型是一个聚合（由圆括号包围），且仅包含对象 2。对象 2 的声明方式类似：它是一个产品，包含名称、id 与描述。

到 OWL 的翻译类似于前一节所述并汇总于前表的过程。在 STEP 中，模式与实例声明在不同的文件中：相关模式在 Part 21 文件的 FILE_SCHEMA 节中指定。OWL 提供了类似的导入机制。实例文件包含一条把实例与模式本体相关联的导入语句。这一导入机制使我们能够把模式本体与实例本体分开维护。由于最终本体同时包含 TBox 与 ABox，我们能够对照模式检查实例的一致性。模式本体中所声明元素的命名空间指示了模式的简称：本例中为 ap203。

6

===== [原文第 12 页] =====

STEP 认为所有实例互不相同，而 OWL 没有唯一名假设（unique name assumption），即在 OWL 中同一个对象可以用两个不同的名称来标识。捕捉 EXPRESS 这一语义的解决方案，是把所有创建的个体声明为互不相同。前述 Part 21 文件所对应的 OWL 版本如下：

```
ClassAssertion(example:1 ap203:product_related_product_category)
ObjectPropertyAssertion(ap203:product_category_has_name example:1 example:_label_Name_1)
ObjectPropertyAssertion(ap203:product_related_product_category_has_products example:1
example:2)
ClassAssertion(example:_label_Name_1 ap203:label)
DataPropertyAssertion(ap203:to_string example:_label_Name_1 "part"^^xsd:string)
ClassAssertion(example:2 ap203:product)
ObjectPropertyAssertion(ap203:product_has_id example:2 example:_identifier_Id_2)
ObjectPropertyAssertion(ap203:product_has_description example:2
example:_text_Description_2)
ObjectPropertyAssertion(ap203:product_has_name example:2 example:_label_Name_2)
ClassAssertion(example:_identifier_Id_2 ap203:identifier)
DataPropertyAssertion(ap203:to_string example:_identifier_Id_2 "Gear"^^xsd:string)
ClassAssertion(example:_text_Description_2 ap203:text)
DataPropertyAssertion(ap203:to_string example:_text_Description_2 "This is a
gear"^^xsd:string)
ClassAssertion(example:_label_Name_2 ap203:label)
DataPropertyAssertion(ap203:to_string example:_label_Name_2 "Gear"^^xsd:string)
```

对未知事实的处理是 EXPRESS 与 OWL 之间的另一重大差异。在 EXPRESS 中，任何未知事实都被视为假。例如，若 `product` 的某个实例未被知悉为 `product_category` 的实例，系统便假定它不是。这一行为称为封闭世界假设（Close World Assumption，CWA），因为它假定世界仅限于所陈述的内容。OWL 采用开放世界假设（Open World Assumption，OWA）：除非推理器证明某事实为假，该事实就是未知的。因此，翻译有时需要额外的信息才能在 OWL 中捕捉 EXPRESS 的语义。CWA 与 OWA 之间的差异，在实例被约束为必须具有某个属性时会引发翻译问题。实体 `product` 的属性 `id` 未声明为可选，因此 `product` 的所有实例都应实例化该属性。按 EXPRESS 的逻辑，数据缺失将引发错误。而在 OWL 中，即使我们没有为 `product` 的某个实例定义 id，推理器也检测不到不一致：该实例仍被认为具有一个未知的 id。为了让推理器在 id 缺失时能够检测到不一致，就需要显式声明该 `product` 实例没有 id。

为完整翻译 STEP 各 AP，还需要引入对一些附加概念（如派生数据类型）的翻译。下一节给出我们为这些附加概念提出的从 EXPRESS 到 OWL 的翻译。

7

===== [原文第 13 页] =====

### 3.3 附加概念的映射

现在考虑 EXPRESS 的一些附加概念，并在可能时给出其 OWL 翻译。遗憾的是，EXPRESS 的某些构造（如函数）无法自动翻译：这些构造通常定义实体约束与属性计算，并可能依赖复杂的算法（见第 2 节）。OWL 基于描述逻辑，不含任何过程性成分。本节聚焦那些可以自动翻译为 OWL 概念的 EXPRESS 语言成分。

#### 3.3.1 数据类型

在前面的模式示例中，类型 `label`、`identifier` 与 `text` 派生自简单类型 `string`。EXPRESS 还定义了其他简单数据类型以覆盖广泛的信息。下面介绍这些简单类型，并解释派生类型的定义。

**3.3.1.1 简单数据类型**

EXPRESS 囊括了捕捉常见产品信息所需的全部数据类型。OWL 继承了 XML 模式定义（XML Schema Definition，XSD）语言中定义的数据类型。表 2 给出了 EXPRESS 类型与 XSD 类型之间的等价关系。

**表 2：EXPRESS 到 OWL 简单数据类型的翻译**

| EXPRESS 类型 | 示例或可能的取值 | 等价的 XSD 类型 |
|---|---|---|
| number | 2.33 | decimal |
| real | 2.33 | double |
| integer | 2 | integer |
| logical | true、false 或 unknown | --- |
| boolean | true 或 false | boolean |
| string | “Hello world” | string |
| binary | 101011 | --- |

在 EXPRESS 中，`boolean` 与 `string` 等类型在 OWL 中有完全的等价物，而 `number` 与 `real` 等类型在 OWL 中的表示方式略有不同。例如，我们把 EXPRESS 的 `real` 数据类型翻译为 OWL 的 `double`，尽管这两种数据类型的精度并不相同。由于 32 位的实数近似在产品领域中通常已经足够，这一解决方案不会导致重大问题。

翻译 `logical` 与 `binary` 数据类型时会遇到一些问题。在 EXPRESS 中，`logical` 类型允许断言 true、false 或 unknown 值。XSD 没有提供任何类似的数据类型。`binary` 类型用于存储 0 与 1 的序列。利用 XSD 可以把数据值限制为仅允许 0 和 1，但无法指明该序列是一个基数为 2 的数。一种可能的解决方案是仅用无符号整数来存储二进制数。所幸这两个数据类型在 AP203 中并不出现，因此其翻译的缺失对我们的工作没有影响。

**3.3.1.2 构造数据类型**

EXPRESS 允许创建派生自前述简单类型的数据类型。

8

===== [原文第 14 页] =====

首先，用户定义数据类型用于区分所存储信息的种类。在前面的例子中，`text` 与 `label` 都指向 `string` 类型，但用于不同的语境。下例给出了类型 `label` 的定义，它指向一个字符串：

```
TYPE label = STRING;
END_TYPE;
```

其次，用户定义数据类型可用于对简单类型施加限制。例如，AP203 中的类型 `day_in_week_number` 定义为 1 到 7 之间的整数：

```
TYPE day_in_week_number = INTEGER;
  WHERE
    wr1: ((1 <= SELF) AND (SELF <= 7));
END_TYPE;
```

[图：图 2——属性，图见原文档]

为了在 OWL 中处理这些派生类型，我们构建一个类型层次结构，并应用数据包装（data wrapping）概念（见图 2）。本例中，我们定义一个类 `String`，它有一个指向 `string` 数据类型的 DataProperty。之后只需对 `String` 类子类化，即可翻译所有与 string 相关的用户定义数据类型（本例中的 `Label`）。这种概念组织方式使我们只需对 `String` 类子类化，就能翻译所有与 string 相关的用户定义数据类型。

由于可能用到函数，我们无法保证数据类型限制自动翻译的正确性。采用逐例的人工翻译，AP203 中定义的大多数类型都能得以翻译。例如，以下 OWL 语句展示了类型 `day_in_week_number` 的翻译方式：

```
SubClassOf(integer attribute)
DataPropertyDomain(to_integer integer)
DataPropertyRange(to_integer xsd:integer)
SubClassOf(day_in_week_number integer)
DatatypeRestriction(dataRange minInclusive “1”^^xsd:integer)
DatatypeRestriction(dataRange maxInclusive “7”^^xsd:integer)
SubClassOf( day_in_week_number DataSomeValuesFrom(to_integer
DatatypeRestriction(xsd:integer maxInclusive "7"^^xsd:integer minInclusive
"1"^^xsd:integer)))
```

9

===== [原文第 15 页] =====

### 3.3.2 聚合

EXPRESS 提供四种不同的聚合类型，每一种对内容的管理方式不同：集合（SET）、包（BAG）、列表（LIST）与数组（ARRAY）。每种聚合类型各有其排序策略与重复策略。在属性声明中，需要定义内容的类型与聚合的元素个数。

**3.3.2.1 集合（Set）**

当聚合元素不允许重复时，选用 Set 进行无序聚合。（译注：原文此处写作 "ordered aggregation"（有序聚合），但结合上下文——OWL 的 ObjectProperty 亦是"无序且取值唯一的集合"——应为 "unordered" 之笔误。）这正是我们第一个例子中的情形：`product_related_product_category` 包含一组产品。OWL 中的 ObjectProperty 同样是无序且取值唯一的集合。

然而，由于 OWA，基数限制很少能得到检查。例如，若某个 `product_related_product_category` 与两个产品相联结，OWA 会假定这两个产品可能是同一个。通过显式声明所有个体互不相同，可解决该问题。此外，OWA 假定本体是不完整的，因此未来可能再加入新的产品。要在 OWL-DL 中获得与 EXPRESS 相同的行为，就需要断言该关系恰好涉及两个个体。这样，未来便无法再加入新的个体，基数也能被正确检查。

**3.3.2.2 包（Bag）**

Bag 是元素的无序集合。Set 与 Bag 的唯一差别在于重复策略：同一个元素可以在 Bag 中重复出现多次。由于 OWL 中的对象属性不允许重复，我们创建如下的概念结构（图 3）。

[图：图 3——Bag（类级），图见原文档]

在 `Container` 类与 `Content` 类之间插入一个名为 `Bag` 的新类。属性 `hasContent` 被声明为函数性的（functional），以便为 `Bag` 的每个实例只关联一个元素。

图 4 给出了图 3 所示模式的实例化。容器的一个实例（`cont`）与新类的两个不同实例（`b1` 与 `b2`）相联结。这两个实例又各自联结到内容类的同一个实例（`elem1`）。由于 `b1` 与 `b2` 不同，该本体包含了元素 `elem1` 在聚合中出现两次这一事实。

10

===== [原文第 16 页] =====

[图：图 4——Bag（个体级），图见原文档]

**3.3.2.3 列表与数组（List and Array）**

列表与数组都是有序元素的集合，列表的元素数目不限，而数组的大小固定。列表的界（bounds）定义元素数目的最小值与最大值，而数组的界定义对其元素寻址的索引范围。由于列表与数组都指有序集合，我们选择用同一数据结构来翻译二者。

以笛卡儿点（cartesian point）的定义为例，它是依维度不同而由一至三个坐标构成的列表。坐标序号的顺序对于标识该点至关重要。

```
ENTITY cartesian_point
  SUBTYPE OF (point);
  coordinates : LIST [1:3] OF length_measure;
END_ENTITY; -- cartesian_point
```

我们在本体中表示有序聚合的解决方案受 [21] 启发。其思想是构建一个元素链表。为此，我们创建一个 `List` 类，它与其内容以及下一个 `List` 相联结。链的末端由 `EmptyList`（`List` 的子类）定义。

图 5 给出了该方案所涉及的类与属性。由于我们的翻译中名称很长，我们在解释中使用短形式（见表 3）。

**表 3：短形式与长形式名称之间的映射**

| 短形式 | 长形式 |
|---|---|
| Point | cartesian_point |
| List | list_of_length_measure |
| Coordinate | length_measure |
| isFollowedBy | list_of_length_measure_is_followed_by |
| EmptyList | emptylist_of_length_measure |
| hasContent | list_of_length_measure_has_content |
| hasNext | list_of_length_measure_has_next |
| hasElement | list_of_length_measure_has_element |
| hasCoordinate | cartesian_point_has_coordinates |
| hasCoordinate2 | cartesian_point_has_coordinates2 |

11

===== [原文第 17 页] =====

[图：图 5——List（类级），图见原文档]

本例中，类 `Point` 通过对象属性 `hasCoordinate` 与类 `List` 相联结。`List` 具有指向下一个 `List` 的联结（`hasNext`），也有指向内容的联结（`hasContent`）。`hasNext` 是 `isFollowedBy` 的子属性，因此若 `hasNext` 出现，`isFollowedBy` 亦随之出现。此外，后一属性是传递性的，故对一个给定的列表，`hasNext` 把该 `List` 联结到紧随其后的 `List`，而 `isFollowedBy` 联结到其后所有的 `List`。`EmptyList` 被定义为没有后继元素且没有内容的 `List`。

以下语句用于在 OWL 中创建列表结构：

```
SubClassOf(cartesian_pointObjectAllValuesFrom(cartesian_point_has_coordinates
list_of_length_measure))
SubClassOf(list_of_length_measure
ObjectAllValuesFrom(list_of_length_measure_is_followed_by list_of_length_measure))
EquivalentClasses(emptylist_of_length_measure
ObjectIntersectionOf(ObjectComplementOf(ObjectSomeValuesFrom(list_of_length_measure_is_foll
owed_by owl:Thing)) list_of_length_measure))
SubClassOf(emptylist_of_length_measure list_of_length_measure)
SubClassOf(emptylist_of_length_measure ObjectMaxCardinality(0
list_of_length_measure_has_content))
SubObjectPropertyOf(list_of_length_measure_has_next
list_of_length_measure_is_followed_by)
ObjectPropertyDomain(cartesian_point_has_coordinates cartesian_point)
ObjectPropertyDomain(list_of_length_measure_has_content list_of_length_measure)
FunctionalObjectProperty(list_of_length_measure_has_content)
ObjectPropertyRange(list_of_length_measure_has_content length_measure)
ObjectPropertyDomain(list_of_length_measure_is_followed_by list_of_length_measure)
TransitiveObjectProperty(list_of_length_measure_is_followed_by)
ObjectPropertyRange(list_of_length_measure_is_followed_by list_of_length_measure)
```

在此模式之上，我们添加新的公理，把 `List` 的内容直接与 `Point` 相联结。从图 6 所描述的具体点的例子开始，我们添加若干达成此目标的链式属性。

12

===== [原文第 18 页] =====

[图：图 6——List（个体级），图见原文档]

`point` 是 `cartesian_point` 的一个实例，包含坐标列表：0 与 2。它联结到 `list1`，后者以值 0 为内容。`list1` 还包含下一个列表 `list2`。类似地，`list2` 以值 2 为内容，并联结到 `EmptyList` 的 `list3`。

[图：图 7——List（个体级），图见原文档]

由于 `isFollowedBy` 是 `hasNext` 的超属性且具有传递性，`list1` 通过 `isFollowedBy` 联结到 `list2` 与 `list3`（见图 7）。

第一条属性链称为 `hasElement`，被创建为 `isFollowedBy` 与 `hasContent` 的复合：

```
SubObjectPropertyOf(SubObjectPropertyChain(list_of_length_measure_is_followed_by
list_of_length_measure_has_content) list_of_length_measure_has_element)
```

13

===== [原文第 19 页] =====

[图：图 8——List（个体级），图见原文档]

其结果是 `list1` 与所有的坐标值相联结（见图 8）。

最后，第二条属性链被创建为 `hasList` 与 `hasElement` 的复合：

```
SubObjectPropertyOf(SubObjectPropertyChain(cartesian_point_has_coordinates
list_of_length_measure_has_element) cartesian_point_has_coordinates2)
```

[图：图 9——List（个体级），图见原文档]

至此，两个坐标值就直接与该点相联结了（见图 9）。

若正确使用该模式，便可以检查元素的个数。其思想是断言该结构的各种可能情形。一个点视其处于 2 维还是 3 维空间，可含两到三个坐标。因此，前两个元素是必需的，第三个是可选的，且应由一个 `EmptyList` 终结该列表。含有一个元素的 `List` 与 `EmptyList` 的差别在于：前者具有 `has_next` 属性而后者没有。目标是强制为前 n 个元素（n 为下界）使用容器；然后，若 `List` 有上界，则在该限度内强制在容器与 `Empty_list` 之间作出选择。这需要两个表达式：一个关于存在性，一个关于普遍性。

```
SubClassOf(cartesian_point ObjectAllValuesFrom( cartesian_point_has_coordinates
ObjectAllValuesFrom(list_of_length_measure_has_next
```

14
===== [原文第 20 页] =====

```
ObjectAllValuesFrom(list_of_length_measure_has_next
ObjectUnionOf(ObjectAllValuesFrom(list_of_length_measure_has_next
emptylist_of_length_measure) emptylist_of_length_measure)))))
SubClassOf(cartesian_point ObjectSomeValuesFrom( cartesian_point_has_coordinates
ObjectSomeValuesFrom(list_of_length_measure_has_next
ObjectSomeValuesFrom(list_of_length_measure_has_next
ObjectUnionOf(ObjectSomeValuesFrom(list_of_length_measure_has_next
emptylist_of_length_measure) emptylist_of_length_measure)))))
```

该模式有一些局限：在 OWL 中，界是在实体层次上规定的，而在 EXPRESS 中，界是在聚合类型层次上定义的。此外，若界很大，公式会变得非常长。

### 3.3.3 选择（Select）

`SELECT` 是 EXPRESS 中的一个关键字，用于从一组不同的类型中进行选择：

```
ENTITY placement
  SUPERTYPE OF (ONEOF (axis1_placement,axis2_placement_2d,
    axis2_placement_3d))
  SUBTYPE OF (geometric_representation_item);
...
END_ENTITY;
 
TYPE axis2_placement = SELECT
  (axis2_placement_2d,
   axis2_placement_3d);
END_TYPE;
```

本例中，模式里有三种不同类型的放置（placement），而 `axis2_placement` 这个 SELECT 类型在 `axis2_placement_2d` 与 `axis2_placement_3d` 之间进行选择。为把关键字 `SELECT` 翻译到 OWL，我们创建一个与该 SELECT 类型对应的新类（`axis2_placement`），然后将该类定义为这些"被选"实体的等价类：

```
EquivalentClasses(axis2_placement ObjectUnionOf(axis2_placement_2d axis2_placement_3d))
```

这一等价关系断言：将来不能再向该类型中加入其他类。

### 3.3.4 枚举（Enumeration）

EXPRESS 中的枚举定义为有限的取值集合。以下面的枚举为例：

```
TYPE ahead_or_behind = ENUMERATION OF
  (ahead,
   behind);
END_TYPE; -- ahead_or_behind
```

本例中，类型为 `ahead_or_behind` 的属性只会含 `ahead` 或 `behind`。OWL 中的等价翻译通过 `OneOf` 构造获得：它使我们能够通过穷举个体的方式来定义一个类：

```
EquivalentClasses(ahead_or_behind ObjectOneOf(behind ahead))
```

15

===== [原文第 21 页] =====

这些值由个体 `ahead` 与 `behind` 表示，而类 `ahead_or_behind` 恰由这些个体组成。

### 3.3.5 抽象（Abstraction）

EXPRESS 中的超类型可以声明为抽象的（abstract）。其含义与面向对象编程中相同：抽象实体不能被直接实例化。以下面的实体为例：

```
ENTITY document_reference
  ABSTRACT SUPERTYPE;
    assigned_document : document;
    source : label;
END_ENTITY;
 
ENTITY cc_design_specification_reference
  SUBTYPE OF (document_reference);
    items : SET [1:?] OF specified_item;
END_ENTITY; -- cc_design_specification_reference
```

实体 `document_reference` 及其子类型 `cc_design_specification_reference` 定义于 AP203：该子类型不仅包含 `assigned_document` 与 `source`，还包含一组 `items`。

OWL 未提供任何用于翻译 `ABSTRACT` 关键字的特性，即便提供，也无法按预期方式工作。由于 OWA，本体被假定为不完整，因此具体实体未被实例化并不会导致不一致。为克服该问题，本可以将各子类型类声明为超类型的一个划分（partition）。划分强制超类型的实例至少属于某一个子类型。这通过声明"超类型的实例集合被子类型的各实例集合所覆盖"来实现。这样，若某个体被声明为 `document_reference` 的实例而不是 `cc_design_specification_reference` 的实例，推理器就会检测到不一致。然而，该方案只在超类型与全部子类型都声明于同一模式之内时才有效。基于这些原因，我们选择忽略 `ABSTRACT` 关键字。于是，推理器便无法检查"抽象实体未被直接实例化"这一点。

### 3.3.6 继承（Inheritance）

由于旨在满足产品数据建模的需求，EXPRESS 能够表示复杂的继承关系。为节省篇幅，本文不详述 EXPRESS 语言的高级特性，读者可参阅 [8]。

为规定某实体所允许的子类型组合，EXPRESS 提供三个关键字：`ONEOF`、`ANDOR` 与 `AND`。它们与 `ABSTRACT` 关键字一起，限制实例化机制的使用。在 EXPRESS 中出现子类型定义时，所涉及的子类型被显式枚举，且不能再声明其他子类型。在 OWL 中，把超实体定义为等价于其子实体的某个特定组合，即可尊重这一含义。

**3.3.6.1 ONEOF**

`ONEOF` 关键字以一组实体为参数，规定这些实体中只能有一个被实例化。以 `conic`（圆锥曲线）实体的定义为例：

```
ENTITY conic
```

16

===== [原文第 22 页] =====

```
  SUPERTYPE OF (ONEOF (circle,ellipse,hyperbola,parabola))
  SUBTYPE OF (curve);
  position : axis2_placement;
END_ENTITY; -- conic
```

本例中，`conic` 的一个对象实例必须同时是 `circle`、`ellipse`、`hyperbola` 或 `parabola` 之一的实例。不允许任何组合，例如该对象不能同时既是 `circle` 又是 `ellipse`。

在 OWL 中，通过把这些子类声明为不相交，可获得等价的行为：当某个个体是这些子类中多个类的实例时，即可检测到不一致。我们把一个 `ONEOF` 所含的类集合标记为两两不相交：

```
EquivalentClasses(conic ObjectUnionOf(circle ellipse hyperbola parabola))
DisjointClasses(circle ellipse hyperbola parabola)
```

另一种解决方案是使用 XOR（异或）的逻辑定义。下例展示了元素个数为二与三时公式的获得方式：

```
(Circle or ellipse) and not (circle and ellipse)
((Circle or ellipse) and not (circle and ellipse) or hyperbola) and not ((Circle or
ellipse) and not (circle and ellipse) and hyperbola)
```

这类模式在 OWL 中可用交集、并集与补集分别翻译 and、or 与 not。然而，这会增加本体的复杂性，因为公式长度随所涉元素个数的增加而急剧增长。因此，我们选择第一种方案。

**3.3.6.2 ANDOR**

当未定义特定约束时，实例化的默认关键字是 `ANDOR`：实例可以属于多于一个子类。以实体 `address`（`organizational_address` 与 `personal_address` 二者的超类型）的声明为例：

```
ENTITY address;
...
END_ENTITY;
 
ENTITY organizational_address
  SUBTYPE OF (address);
    organizations : SET [1:?] OF organization;
    description : text;
END_ENTITY;
 
ENTITY personal_address
  SUBTYPE OF (address);
    people : SET [1:?] OF person;
    description : text;
END_ENTITY;
```

本例中，实体 `address` 本也可以按如下方式声明：

```
ENTITY address
  SUPERTYPE OF (organizational_address ANDOR personal_address);
...
END_ENTITY;
```

17

===== [原文第 23 页] =====

`address` 的实例可以是 `organizational_address` 的实例、`personal_address` 的实例，或二者兼有。在 OWL 中，由 `ANDOR` 联结的一组实体翻译为 OWL 中相应各类的并集：

```
EquivalentClasses(address ObjectUnionOf(organizational_address personal_address))
```

本例中，我们首先用 `ObjectUnionOf` 构造表示各子类的并集，然后声明该并集与父类等价。

**3.3.6.3 AND**

`AND` 算子要求对象是所有子类的实例。考虑前例的一个不同版本：

```
ENTITY address;
  SUPERTYPE OF (organizational_address AND personal_address);
...
END_ENTITY;
```

在这个新例子中，一个地址必须既是组织地址又是个人地址。

为了在 OWL 中尊重该约束，我们用 `ObjectIntersectionOf` 来联结各子类：

```
EquivalentClasses(address ObjectIntersectionOf(organizational_address personal_address))
```

`ObjectIntersectionOf` 构造把 `address` 的个体限定为既是组织地址又是个人地址。

### 3.3.7 唯一性（Uniqueness）

实体可以包含 `UNIQUE` 子句：它们由构成键（key）的一个或多个属性组成。不允许两个不同的实例具有相同的键。产品的 `id` 属性是 `UNIQUE` 属性的一例：两个具有相同 id 的 `product` 实例代表同一个产品。

在 Part 21 文件中，所有实例都被假定互不相同。如前所述，我们把具有相同特定属性值的 OWL 个体声明为同一个体。若两个个体的全部属性都相同，将导致不协调（incoherence）。实现该目标的两种可能途径是：使用 SWRL 规则，或使用将纳入 OWL2 最终版本的 "key" 构造 [22]。唯一键目前尚未翻译。

### 3.4 益处

OWL-DL 的语义基于描述逻辑（Description Logic，DL）——一族知识表示语言。这些语言用于按照预定义且被充分理解的形式体系来定义领域概念。概念用来表示领域的对象，而角色（role）用来表示这些概念之间的关系。概念与角色是知识库的主要组成部分（脚注 1：为本文之目的，"知识库"与"本体"两术语互换使用。）。

OWL DL 提供"最大表达能力，同时保持计算完备性（所有结论都保证可计算）与可判定性（所有计算都将在有限时间内完成）" [2]。表达能力、计算完备性与可判定性支撑了推理机制，例如一致性检查。推理器应用这些机制，基于知识库中显式提供的信息发现隐含的

18

===== [原文第 24 页] =====

结论。

目前已开发出许多推理器。出于本项目之目的，我们选择 Pellet [23]。

#### 3.4.1 一致性检查

一致性检查过程可以在两个不同层面应用：模式层面与实例层面。在模式层面，一致性检查过程检查某个概念是否至少可被实例化一次。在实例层面，一致性检查过程检查被声明为某概念实例的个体是否确为该概念的实例。

在模式层面，推理器利用概念定义来确定模式是否一致。这里给出一个不一致模式的例子：

- `Product`、`Gear`、`Category` 与 `MechanicalProduct` 是类；
- `Gear` 是 `Product` 的子类；
- `hasCategory` 是一个对象属性（ObjectProperty）；
- `Category` 与 `MechanicalProduct` 不相交；
- `Gear` 的所有实例通过 `hasCategory` 只与 `MechanicalProduct` 的一个实例相联结；
- `Product` 的所有实例通过 `hasCategory` 只与 `Category` 的一个实例相联结。

由于 `Category` 与 `MechanicalProduct` 不相交，与 `MechanicalProduct` 的实例相联结的 `Gear` 实例就不能是 `Product` 的实例（`Product` 本应与 `Category` 的实例相联结）。在这种特定情形下，推理器发现关于类 `Gear` 的不一致。

在实例层面，推理器利用个体的取值来确定被声明为某类实例的个体是否与该类的定义一致。下面给出一个包含不一致实例的例子：

- `Product` 是一个类；
- `hasCategory` 是一个数据属性（DataProperty），把产品与其以整数表示的类别 id 相联结；
- `product#1` 是 `Product` 的实例，通过 `hasCategory` 联结到值 'vehicle'。

本例中，由于属性 `hasCategory` 被错误地用来把产品与一个字符串相联结，推理器判定 `product#1` 不一致。

目前已有一些程序库可用来检查 EXPRESS 模式与 Part 21 文件的一致性，而借助 OntoSTEP，这两类一致性检查都由 DL 推理器执行。检查翻译所得 OWL 类与个体的逻辑一致性，是使用推理过程的必要条件。

19

===== [原文第 25 页] =====

#### 3.4.2 推理过程

推理过程利用语境中的数据证据，并运用某些问题求解策略得出结论 [24]。推理过程就是达成这些结论的过程，由推理器执行。推理器以知识库为数据来源：推理器对概念、角色与公理进行加工以得出结论。公理与概念定义的表达能力取决于所使用的逻辑语言。

OWL2 基于 SROIQ(D) [19] 表达能力。SROIQ(D) 表达能力所包含的所有算子（如传递性）都可使用并可组合起来表达公理。这些公理只能由支持 SROIQ(D) 表达能力的推理器（如 Pellet）来计算。

例如，在我们的工作中，我们用推理过程来表示实例的有序列表，即构建函数性属性、传递性属性、属性层次与属性链（见 3.3.2.3 节）。该表示中使用的所有公理都由 SROIQ(D) 表达能力提供。

一旦推理器在我们的本体上应用了所有推理过程，新的知识与数据便成为可用。随后便可使用查询机制来查询这些新数据，它们构成了原始本体的一个丰富版本。

#### 3.4.3 查询

执行查询是为了从大量信息中检索特定的数据：在我们的情形中，我们执行查询以从 CAD 文件中检索某些特定的产品信息。CAD 文件所含的信息先被翻译为 OWL 表示，然后进行一致性检查与推理，最后被查询。

当今对 OWL 本体执行查询有两种流行途径：第一种使用称为 SPARQL 协议与 RDF 查询语言（SPARQL Protocol and RDF Query Language，SPARQL）[25] 的语言；第二种使用语义查询增强 Web 规则语言（Semantic Query-Enhanced Web Rule Language，SQWRL）[26]。由于下面解释的原因，二者均未在 OntoSTEP 中使用。

SPARQL 是专门为资源描述框架（Resource Description Framework，RDF）模型开发的，因此我们需要先把 OWL 本体翻译为 RDF，才能执行 SPARQL 查询。我们不采用该方案，原因有二。其一，从 OWL 到 RDF 的翻译会增加计算时间。其二，Pellet 推理器不支持某些 SPARQL 内置函数，如 `DESCRIBE`、`OPTIONAL` 或 `FILTER` [27]，也不支持一些经典的聚合函数，如最大值、最小值、求和或平均值。

SPARQL 为 RDF 而开发，SQWRL 则是专为 OWL 开发的。与 SPARQL 不同，SQWRL 基于 SWRL [12]，不需要任何 RDF 桥接，因此 SQWRL 查询的计算速度更快。SQWRL 不仅提供许多内置函数，还提供一些经典的聚合函数，如最大值、最小值、求和或平均值 [28]，这些正是 SPARQL 所缺少的。我们不采用该方案也有两个原因。其一，目前只有一个专有引擎（即 Jess）可处理 SQWRL 查询。其二，SQWRL 不允许把函数组合在一起使用。

为克服这些缺点，我们选择使用 OWL 应用程序编程接口（Application Programming Interface，API）[29]（一个 Java API）来执行查询。该 API 使我们能够操控本体并对其进行查询。下一节提供关于该 API 及其用法的更多细节。

20

===== [原文第 26 页] =====

## 4 实现

上一节讨论了如何从 EXPRESS 模式与实例文件生成本体。本部分给出前述翻译规则的一种实现。目标是创建自动完成这一生成的工具，然后用这些工具翻译 AP203 与 Part 21 CAD 文件。实现上述目标使用三类技术：1) 与 EXPRESS 模式翻译相关的技术，2) 与实例翻译相关的技术，3) 与方便使用我们工具的 Web 应用程序相关的技术。我们的实现使用 Java 语言。

### 4.1 模式

翻译 EXPRESS 模式文件的过程分两个阶段。第一阶段获取文件中所含的信息，第二阶段应用前述规则翻译这些信息。

为获得 EXPRESS 模式的结构，我们使用一个开源的 EXPRESS 解析器（EXPRESS Parser）[30]。该解析器用 ANTLR [31] 解析器生成器实现：ANTLR 依据 EXPRESS 文法规则创建一个解析器，用以获取任意 EXPRESS 模式的结构。其结果是一棵表示模式中所含信息的语法树。

ANTLR 还提供便利机制来遍历语法树，并根据所遇到的元素触发特定的动作。例如，在我们的实现中，检测到关键字 `ENTITY` 便会在 OWL 中创建一个类。

面向 OWL2 的 OWL API 是用于创建本体的开放程序库。

下图概括了该过程：

[图：图 10——模式翻译过程，图见原文档]

21

===== [原文第 27 页] =====

### 4.2 实例

我们工作的第二部分是把 Part 21 文件映射到 OWL。STEP 中有一个称为标准数据访问接口（Standard Data Access Interface，SDAI）[32] 的机制，用于管理 EXPRESS 模式中定义的数据。已为多种流行语言（C、C++ 与 Java）规定了绑定。我们使用 STEPTools [33] 的 SDAI 实现，把实例翻译为 OWL 个体与属性（ABox）。对每个实例创建一个个体，并对该实例的每种类型获取其属性并加以翻译。

其结果是一个文件，包含对个体的全部断言（ABox）。EXPRESS 模式的 TBox 翻译也被导入，因为它包含 OWL 类的定义。

### 4.3 Web 应用程序

我们工作的最后一步是为前述工具创建一个界面。我们构建了一个 Web 应用程序，让用户查看并操控其 CAD 文件的翻译。该应用程序可视为一个产品库（product repository），因为用户可以管理此前会话中上传的所有文件。提供给用户的各项服务使用 Google Web Toolkit 框架 [34] 实现。我们用该框架创建 Java Web 应用程序，并将其编译为优化的 JavaScript [35] 代码。该 JavaScript 代码与常见浏览器兼容。

该 Web 应用程序包含基本的登录功能并可上传 CAD 文件。文件一经取得，即启动翻译过程，并创建包含 ABox 的结果文件。用户可以查看此前上传的所有文件，并加载它们以查看其内容。可以访问与某个产品相关的类与实例。查询引擎按用户输入的准则选出相应的产品与部件。

## 5 用例

在前几节中，我们描述了为创建从 STEP 到 OWL-DL 的映射所使用的概念与技术。本体中所用语言与构造的表达能力，使我们能够对 STEP 模型及其实例化执行推理与查询。

在本节展示的用例中，我们描述一次用户交互，以获得并处理由 CAD 系统生成的三个 STEP 输出文件的 OWL 翻译：4pinplug.stp、test_step.stp 与 test_step2.stp。通过该 Web 应用程序，用户可以翻译并可视化其文件，创建并管理自己的产品库，以及查询其文件。图 11 展示该 Web 应用程序的主视图。它由位于顶部的两个标签页构成，提供不同的能力。第一个标签页（Ontology）用于显示本体信息、登录系统与管理文件；第二个标签页（Visualization）提供在第一个标签页中所选文件的特定信息。

22
===== [原文第 28 页] =====

[图：图 11——Web 应用程序，图见原文档]

用户首先从 CAD 系统中提取 Part 21 文件，然后运行该 Web 应用程序。交互过程描述如下（见图 11，其中项目编号对应图中带圈的数字）：

1) 用户登录系统：登录机制使我们能够跟踪每个用户所上传的文件。

2) 用户上传文件，应用程序将其翻译。"upload file" 按钮打开一个文件对话框，用户可以借此同时上传多个文件。上传并翻译完成后，这些文件显示在 "List of files" 文件夹下的树中。当用户选择某个文件时，所显示的全部信息都与该文件相关，唯独查询结果除外——查询结果基于所有已上传的文件。一旦对某个文件翻译后的版本应用了推理器，便会同时执行一致性检查与推理。为展示输入与输出文件之间的差异，我们将它们载入 Protégé [36]（见图 12）。Protégé 的两幅截图突出显示了对一个列表结构执行的推理机制的结果：`List` 的一个实例（`1000_Direction_ratios_0`）在推理过程之后拥有更多的属性（这些属性显示在截图的下部）。关于列表结构的更多信息，请参见 3.3.2.3 节。

23

===== [原文第 29 页] =====

[图：图 12——Protégé 编辑器中的本体：推理前后，图见原文档]

3) 为在该 Web 应用程序中可视化本体，主标签页中显示一棵层次树。该树同时显示实例与类。树节点以灰色或黑色显示：灰色用于既没有子类也没有实例的类，黑色用于有子类的类。括号中的数字对应每个类所含实例的数目。点击一个黑色的类会把它变为一个文件夹，用户可以展开和折叠它来浏览该树。

4) 为获取关于所选文件的更多信息，用户可以浏览第二个标签页（名为 "Visualization" 的标签页，见图 11）。在该标签页的底部，本体以两种不同的方式显示（图 13 中的 4A 与 4B）。该标签页的顶部目前为空白：我们计划将来在此区域填入一幅表示该本体的图。

4A) 在第一种显示中，用一棵树表示所选文件中包含的装配分解，其中产品由其标识符表示。

4B) 在第二种显示中，用一张表显示装配中各组成部分配置管理相关的信息。这些信息包括标识符、名称、版本、类别等。

24

===== [原文第 30 页] =====

[图：图 13——产品与装配体可视化，图见原文档]

5) 系统提供一个查询表单，允许用户选择构成查询的准则。准则按类别分组，每个类别由一个标签页表示。"Configuration management"（配置管理）标签页是目前唯一可用的。其他类别（如几何与装配结构）将在以后添加。当前类别允许用户基于 12 个与产品相关的准则定义查询：产品名称、版本名称、类别、设计所有者（人员与组织）、创建者（人员与组织）、供应商（人员与组织）、批准状态、批准者（人员与组织）、批准日期、密级、定密官（人员与组织）以及定密日期。要选择某个准则，用户需要勾选相应的复选框、将该准则标记为 "used"，并在相应的文本框中输入其值。在这个简单的例子中，用户想要检索类别为 "detail" 的产品。

6) 查询的结果显示在一张表中。用于呈现结果的表与 "Visualization" 标签页中的表组织方式相同：各行包含匹配查询的产品，各列包含产品的配置管理信息。查询结果显示在 Web 应用程序屏幕的中央。有九个产品匹配该查询：一个来自 test_step.stp 文件，一个来自 test_step2.stp 文件，七个来自 4pinplug.stp 文件。

25

===== [原文第 31 页] =====

我们的 Web 应用程序允许用户获得其 CAD 文件的 OWL-DL 翻译。这些版本具有更丰富的表达能力，可用来检查文件的一致性并推断新知识（图 12 给出了一个例子）。这些本体展示了切实的益处：推理后的本体比直接转换的本体包含更多的信息，并且可以被查询。目前实现的查询仅展示了 OntoSTEP 能力的一个概貌。我们计划将来丰富这组查询，并实现一个以图的形式表示本体的交互式可视化系统。

## 6 结论与未来工作

要实现交换产品信息的各应用程序之间的系统集成，就需要语义互操作性。STEP 是交换产品几何信息方面最知名、最被广泛接受的标准：其目标是使工程应用程序之间实现互操作。

本文所述语义丰富化 STEP 信息的主要益处在于：能够检查 EXPRESS 模式的一致性、能够检查 Part 21 文件相对于其模式的有效性，以及对这些文件执行查询的能力。本文给出了从 STEP AP203 与 Part 21 CAD 文件到 OWL-DL 的映射，并展示了我们创建该映射所遵循的原则。同样的原则可用来创建其他 STEP AP 的 OWL 映射。

我们还展示了一个 Web 应用程序，允许用户上传其 CAD 文件、翻译它们、并管理和查询其产品本体。

未来，我们计划把 OntoSTEP 与 CPM/OAM 的 OWL-DL 版本相结合——CPM/OAM 是支持超越几何信息的信息模型。我们还计划开发面向 CAD 应用程序的插件，以便插入这类信息，随后这些信息将与几何信息一起接受一致性检查。

我们还计划在元对象设施（MetaObject Facility，MOF）[37] 层次上形式化 EXPRESS 与 OWL 之间的翻译，以强化 OntoSTEP。这两种语言都已开发了符合 MOF 的元模型 [38] [39]。这些元模型之间的翻译将支持 EXPRESS 与 OWL 之间稳健的双向变换。

## 免责声明（Disclamer）

NIST 不意图亦不暗示对任何商业产品的批准或认可。本报告中提及某些商业软件是为了便于更好地理解。此类提及并不意味着 NIST 的推荐或认可，也不意味着所提及的软件必然是可用于该目的的最佳软件。

26

===== [原文第 32 页] =====

## 参考文献（References）

以下参考文献条目保留英文原文：

1. International Organization for Standardization. ISO 10303-11: Industrial automation systems and integration -- Product data representation and exchange -- Part 1: Overview and fundamental principles, 1994.

2. W3C. OWL Web Ontology Language Overview. http://www.w3.org/TR/owl-features/ . 2004.

3. International Organization for Standardization. ISO 10303-203: Industrial automation systems and integration -- Product data representation and exchange -- Part 203: Application Protocol: Configuration controlled 3D design of mechanical parts and assemblies, 1994.

4. International Organization for Standardization. ISO 10303-21: Industrial automation systems and integration -- Product data representation and exchange -- Part 21: Implementation methods: Clear text encoding of the exchange structure, 2002.

5. Subrahmanian, E., Rachuri, S., Fenves, S., Foufou, S., and Sriram, R. D., "Product lifecycle management support: A Challenge in supporting product design and manufacturing in a networked economy," Int.J.Product Lifecycle Management, Vol. 1, No. 1, pp. 4-25, 2005.

6. International Organization for Standardization. ISO 10303-214: Industrial automation systems and integration -- Product data representation and exchange -- Part 214: Application protocol: Core data for automotive mechanical design processes, 2003.

7. International Organization for Standardization. ISO 10303-239: Industrial automation systems and integration -- Product data representation and exchange -- Part 239: Application protocol: Product life cycle support, 2005.

8. International Organization for Standardization. ISO 10303-11: Industrial automation systems and integration - Product data representation andexchange - Part 11: Description methods: The EXPRESS language reference manual, 1994..

9. Fiorentini, X., Gambino, I., Liang, V., Rachuri, S., Mahesh, M., and Bock, C., "An ontology for assembly representation," National Institute of Standards and Technology, NISTIR 7436, Gaithersburg, MD 20899, USA, 2007.

10. Fenves, S., Foufou, S., Bock, C., Bouillon, N., and Sriram, R. D., "CPM2: A Revised Core Product Model for Representing Design Information ," National Institute of Standards and Technology, NISTIR 7185, Gaithersburg, MD 20899, USA, 2004.

11. Baysal, M. M., Roy, U., Sudarsan, R., Sriram, R. D., and Lyons, K. W., "The Open Assembly Model for the Exchange of assembly and tolerance information: overview and example," Proceedings of the ASME DETC/CIE'04 Conference, 2004.

12. SWRL, W3C Member Submission. http://www.w3.org/Submission/SWRL/ . 2004.

13. Klein, L., Liutkus, G., Nargelas, V., Sileikis, P., Baltramaitis, T., Schowe-von der Brelie, B., Alfter, A., and Wesbuer, C., "Ontologies derived from STEP data models," S-TEN, Deliverable D3.3, 2008.

14. S-Ten SemanticSTEP. http://www.s-ten.net/ . 2009.

27

===== [原文第 33 页] =====

15. Zhao, W. and Liu, J. K., "OWL/SWRL representation methodology for EXPRESS-driven product information model," Computers in Industry, Vol. 59, pp. 580-600, 2008.

16. Sandia National Laboratories. Jess Engine. http://herzberg.ca.sandia.gov/ . 2008.

17. W3C. Extensible Markup Language (XML). http://www.w3.org/XML/ . 2005.

18. W3C. eXtensible Stylesheet Language. http://www.w3.org/TR/xslt . 1999.

19. W3C. OWL 2 Web Ontology Language: Model-Theoretic Semantics. http://www.w3.org/TR/2008/WD-owl2-semantics-20080411/ . 2008.

20. Fiorentini, X., Rachuri, S., Mahesh, M., Fenves, S., and Sriram, R. D., "Description logic for product information models," Proceedings of the ASME International Design Engineering Technical Conferences & Computers and Information in Engineering Conference, 2008.

21. Drummond, N., Rector, A., Stevens, R., Moulton, G., Horridge, M., Wang, H., and Seidenberg, J., "Putting OWL in order: Patterns for Sequences in OWL," Proceedings of the OWLED '06 OWL: Experiences and Directions, 2006.

22. W3C. OWL 2 Web Ontology Language: Structural Specification and Functional-Style Syntax. http://www.w3.org/TR/2008/WD-owl2-syntax-20081202/ . 2008.

23. LLC. Pellet. http://clarkparsia.com/pellet/ . 2008.

24. Sriram, R. D., Intelligent Systems for Engineering: A Knowledge-Based Approach, Springer, 1997.

25. W3C. SPARQL Query Language for RDF. http://www.w3.org/TR/rdf-sparql-query/ . 2008.

26. SQWRL. http://protege.cim3.net/cgi-bin/wiki.pl?SQWRL . 2009.

27. LLC. Pellet Features. http://clarkparsia.com/pellet/features/ . 2008.

28. SQWRL - Aggregation functions. http://protege.cim3.net/cgi-bin/wiki.pl?SQWRL#nidA20 . 2009.

29. University of Manchester. OWL API. http://owlapi.sourceforge.net/index.html . 2008.

30. Open Source EXPRESS Parser. http://sourceforge.net/projects/osexpress/ . 2001.

31. ANTLR Parser generator. http://www.antlr.org/ . 2008.

32. International Organization for Standardization. ISO 10303-22: 1998. Industrial automation systems and integration -- Product data representation and exchange -- Part 22: Implementation methods: Standard data access interface.

33. STEP Tool, Inc. STEP and STEP-NC Software for e-manufacturing. http://www.steptools.com/ . 2009.

34. Google. Google Web Toolkit. http://code.google.com/webtoolkit/ . 2008.

28

===== [原文第 34 页] =====

35. ECMA international. ECMA 262 - ECMAScript Language Specification. http://www.ecma-international.org/publications/standards/Ecma-262.htm . 1999.

36. Standford Center for Biomedical Informatics Research. Protégé-Owl. http://protege.stanford.edu/overview/protege-owl.html . 2009.

37. Object Management Group. Meta Object Facility (MOF) Specification, 2002.

38. Object Management Group. Reference Metamodel for the EXPRESS Information Modeling Language RFC, 2008.

39. Object Management Group. Ontology definition metamodel (ODM), 2008.

29
