===== [原文第 45 页] =====

5.5.1.1 节点元素的分类

收集节点元素（Collection Node element）：一般而言，收集节点元素是定义"收集"这一语法构造的节点元素。在 LegalRuleML 基于 RDF 的元模型中，这些构造的类型为 rdf:List，并具有由该收集成员的类型派生的元模型类型。LegalRuleML 中收集节点的命名约定使用收集成员类型的复数形式。例如，由 lrmlmm:Authority 类型的构造所构成的收集用 <lrml:Authorities> 元素指定。收集节点元素的专门化元模型类型使用后缀 Collection，例如 lrmlmm:AuthorityCollection。RuleML 没有收集节点。

文档节点元素（Document Node element）：一般而言，文档节点元素是可以充当实例文档根节点的节点元素。在 LegalRuleML 中，元素 <lrml:LegalRuleML> 是唯一的文档节点元素，其类型为 lrmlmm:LegalRuleMLDocument。

注释节点元素（Annotation Node element）：一般而言，注释节点元素包含混合内容，用于容纳带标记的文本。在 LegalRuleML 中，注释节点是节点元素 <lrml:Comment> 与 <lrml:Paraphrase>。RuleML 没有注释节点。

一般而言，节点元素可具有叶类型（见 5.10.2 节）、分支类型（见 5.10.3 节）或叶/分支类型（见 5.10.4 节）。在 LegalRuleML 命名空间中，所有节点类型均为叶/分支类型；而在 RuleML 命名空间中，节点类型大多为叶类型或分支类型，仅有少数例外为叶/分支类型。

可注释节点元素（Commentable Node element）：可以包含注释的节点元素（位于 LegalRuleML 与 RuleML 命名空间中）构成可注释节点元素类，该类是 LegalRuleML 节点元素与 RuleML 分支或叶/分支节点元素之并集。

表达式节点元素（Expression Node element）：LegalRuleML 表达式节点元素是 LegalRuleML 与 RuleML 命名空间中呈现一个或多个法律规范或法律规范片段的节点元素。该节点类是 RuleML 分支或叶/分支节点元素与 LegalRuleML 的 Override 与 Reparation 节点之并集。LegalRuleML 表达式类中的节点元素可包含释义。RuleML 分支或叶/分支节点元素的类型已在 LegalRuleML 语法中得到扩展，使 LegalRuleML 文档内的 RuleML 元素可以选择性地拥有一个子元素，以便把附着于其上的释义以 <lrml:Paraphrase> 元素来指定（见 5.14 节 注释——Comment 与 Paraphraser）。

其余节点类还有 Associator（关联者）、Associable（可关联者）、Alternative（备选者）、Actor（行动者）与 Collector（收集者）：

- 关联者节点是能够定义关联的节点元素——即 <lrml:Context> 与 <lrml:Association>。
- 可关联节点是能够参与关联的节点元素——即 <lrml:Association>、<lrml:Strength>、<lrml:TemporalCharacteristic(s)>、<lrml:Authority>、<lrml:Jurisdiction>、<lrml:Source>、<lrml:LegalSource>。
- 备选者节点是可以属于某个备选（Alternatives）收集的节点元素——即 <lrml:Statement> 或 <lrml:Statements>。
- 行动者节点是可以填充角色的节点元素——即 <lrml:Agent> 与 <lrml:Figure>。
- 收集者节点是可以包含收集的节点元素——即根元素 <lrml:LegalRuleML>、<lrml:(Legal)Sources> 与 <lrml:Statements>。

多数 LegalRuleML 节点元素的节点元素属性（在模式中称为 commonLRMLNodeInit.attlist）为以下属性：

- @key
- @keyref
- @type

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 45 页，共 92 页

===== [原文第 46 页] =====

其中 <lrml:Reference> 与 <lrml:LegalReference> 例外，不允许具有这些属性。@key 与 @keyref 属性用法的细节见 5.11 节与 5.12 节，@type 用法的细节见 5.13 节。

LegalRuleML 文档中多数 RuleML 节点元素的公共可选属性为：

- @key
- @keyref
- @xml:id

RuleML 元素中的 @key 与 @keyref 属性与 LegalRuleML 元素中的相应属性具有不同的内容模型（见 5.11 节）。@xml:id 属性的用法在 5.15 节中说明。

每个 LegalRuleML 文档的根元素都是文档节点元素（具体而言即 <lrml:LegalRuleML>）。除公共可选节点属性外，该根元素还可以选择性地具有以下属性：

- @xml:base
- @hasCreationDate
- @xsi:schemaLocation

@xml:base 与 @xsi:schemaLocation 的语义分别由 https://www.w3.org/TR/xmlschema-1/ 定义。@hasCreationDate 属性的语义与都柏林核心（Dublin Core）的 http://dublincore.org/documents/dcmi-terms/#terms-created 相关，区别在于 Dublin Core 属性取字面值，而 @hasCreationDate 取对 <ruleml:Time> 实体的本地标识符引用。

对节点元素的某个子集而言，专门化属性可以是可选的或必需的，如下所列：

- @pre，用于 <lrml:Prefix>
- @refID，用于 <lrml:Prefix>、<lrml:Reference> 或 <lrml:LegalReference>
- @sameAs，用于 <lrml:Source>、<lrml:LegalSource>、<lrml:Agent>、<lrml:Authority>、<lrml:Jurisdiction>
- @iri，用于注释节点、角色节点、LegalRuleML 道义节点与道义键节点（见 5.15 节）
- @refersTo（用于 <lrml:Reference> 与 <lrml:LegalReference>）
- @refType、@refIDSystemName、@refIDSystemSource（用于 <lrml:Reference>、<lrml:References>、<lrml:LegalReference>、<lrml:LegalReferences>）
- @memberType（用于收集节点元素）
- @hasCreationDate（用于 <lrml:LegalRuleML> 与 <lrml:Context>）
- @strength（用于 <ruleml:Rule>）
- @over、@under（用于 <lrml:Override>）

此外，当 <ruleml:Data> 元素具有显式数据类型 xsd:anyURI 时，允许该元素使用 @xml:base。

5.5.2 边元素

边元素的命名约定是 lowerCamelCase（小驼峰式）局部名。

5.5.2.1 边元素的分类

收集成员边（Collection Membership Edge）：在 LegalRuleML 命名空间中，收集成员边是收集节点（即类型为 lrmlmm:Collection 的元素）的子元素，用于定义收集的成员关系。这些边的局部名以 "has" 开头，后接收集成员类型的名称。例如，<lrml:Authorities> 收集的收集成员边是

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 46 页，共 92 页

===== [原文第 47 页] =====

<lrml:hasAuthority>——<lrml:hasAuthority> 元素的父元素总是 <lrml:Authorities>，其子元素总是 <lrml:Authority>。在将收集名称中的复数形式与收集边中的单数形式相关联时，遵循英语语法约定。注意，并非所有局部名以 "has" 开头的边都是收集边。在 RuleML 命名空间中，一条边是收集边当且仅当它具有 @index 属性。RuleML 收集边的局部名为 <ruleml:arg>、<ruleml:content> 与 <ruleml:formula>。前两者总是收集边，而 <ruleml:formula> 仅当其父元素为 <ruleml:And>、<ruleml:Or>、<ruleml:Operation> 或 <lrml:SuborderList> 时才是收集边。

文档边（Document Edge）：在 LegalRuleML 中，文档边是其父节点元素为文档节点元素（即 XML 文档根）的边。这些边的局部名以 "has" 开头，后接（唯一的）子元素名称；例如 <lrml:hasReferences>。

注释边（Annotation Edge）：在 LegalRuleML 中，注释边包含注释节点元素。这些边的局部名以 "has" 开头，后接（唯一的）子元素名称；例如 <lrml:hasComment>。

边元素按语法类型可分为叶类型（见 5.10.2 节）、分支类型（见 5.10.3 节）或叶/分支类型（见 5.10.4 节）。RuleML 边元素只有分支类型，而 LegalRuleML 边元素大多为叶类型或分支类型，仅有少数例外为叶/分支类型。

边元素的限定名在多数情况下对应于其父节点元素所定义语法构造的一个属性，即基于 RDF 的抽象语法表示中三元组的属性（见 3.9 节）。元模型属性的 IRI 由边元素的局部名与适当的 IRI 前缀连接构成：

- http://docs.oasis-open.org/legalruleml/ns/v1.0/metamodel# 用于 LegalRuleML 命名空间中的节点元素
- http://docs.oasis-open.org/legalruleml/ns/v1.0/rule-metamodel# 用于 RuleML 命名空间中的节点元素

收集边除外。收集中的顺序由 LegalRuleML 文档中兄弟收集边的顺序指定。（译注：原文此处附有一条未删除的编辑批注，意为"来自 Tara 的新句子，同样是关于用 index 属性在收集边上指定顺序——新版本"。）

边元素相对于语法可分为可跳过与不可跳过两类。在 LegalRuleML 命名空间中，恰好是分支类型的边元素可跳过，而叶类型与叶/分支类型的元素不可跳过。分支类型的边包括：

- 收集边
- 文档边
- 注释边
- 边 <lrml:hasTemplate>，但在 <lrml:FactualStatement> 之内时除外

在 LegalRuleML 文档中被视为可跳过的 RuleML 边元素如下：

- <ruleml:arg>
- <ruleml:op>
- <ruleml:formula>
- <ruleml:declare>
- <ruleml:strong>
- <ruleml:weak>
- <ruleml:left>
- <ruleml:right>
- <ruleml:torso>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 47 页，共 92 页

===== [原文第 48 页] =====

不可跳过的 LegalRuleML 边元素的边元素属性（在模式中称为 commonLRMLEdgeInit.attlist）已定义，且仅包含以下属性：

- @xml:id

该属性的值为基于 RDF 的抽象语法表示中的相应三元组提供标识符。

叶类型边元素有一个必需的属性，指向其所定义关系的宾语。如果宾语被要求具有本地标识符，则必需属性为 @keyref，否则为 @iri。注意，提供 Source、LegalSource、Reference 与 LegalReference 这些构造的目的，是让外部资源可以用本地标识符建立别名，随后该标识符可用作 @keyref 属性的值。

5.6 泛型节点元素

泛型元素是其语法和/或语义未被完全指定的主元素，除非附着的属性或头元素提供预定义的值或指向用户自定义规范的 IRI 指针。

例如，<ruleml:Operation> 表示泛型算子的应用，可用于模态算子或诸如异或（exclusive disjunction）之类的逻辑联结词。泛型元素为用户自定义的语法与语义变体提供了扩展点。下表列出了泛型节点元素以及可用于专门化它们的属性或头元素。

| **元素** | **属性 / 头元素** |
|---|---|
| `<ruleml:Operation>` | @type @style |
| `<ruleml:Negation>` | @type @style |
| `<ruleml:Rule>` | @strength @style @hasStrength |

5.7 序列化

Relax NG 与 XSD 模式定义了两种等价的规范性序列化——规范化序列化与紧凑序列化。

5.7.1 规范化序列化

在很多情况下，边元素是冗余的，因为它们可以基于父、子节点元素的类型或位置加以重建。在 RuleML 语法中，这样的边是可跳过的。LegalRuleML 语法允许两个极端情形——要么文档中不跳过任何边标签（规范化序列化），要么省略文档中所有可跳过边的标签（紧凑序列化）。通过应用规范化器 XSLT 转换（xslt/lrml-xml/normalizer/lrml_normalizer.xslt）可从紧凑序列化的文档重建规范化序列化，该转换会重建被跳过的边标签。

5.7.2 紧凑序列化

LegalRuleML 的紧凑序列化在不损失信息的前提下降低冗长度。

紧凑序列化可以通过去除可跳过边元素的开始标签与结束标签，从规范化序列化派生而来。

通过对规范化序列化的文档应用紧凑化器 XSLT 转换（xslt/lrml-xml/compactifier/lrml_compactifier.xslt），可得到紧凑序列化。

注意，RuleML 有一种宽松序列化，允许有选择地跳过边，并允许（大体上）任意顺序的子元素。宽松序列化的 RuleML 不允许嵌入在 LegalRuleML 之中——嵌入的 RuleML 必须采用规范化或紧凑序列化之一，并与父 LegalRuleML 的序列化保持一致。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 48 页，共 92 页

===== [原文第 49 页] =====

5.8 基本方言

为了提供一条检查一致性的简单途径，引入了紧凑序列化的一个基本方言。基本方言是紧凑序列化的一个真子语言，它不允许：

- 对 IRI 使用 CURIE 缩写
- 使用 <ruleml:content> 边

有了这些限制，就可以仅通过 XSD 校验来确认一个文件作为基本方言 XML 文件的一致性。

5.9 通用设计模式

5.8.1 LegalRuleML 设计模式概览

在 LegalRuleML 内部，我们采用四种广为人知的设计模式：

1. 容器（container），即由具有独立存在的元素构成的结构（例如 <lrml:Context> 可以包含若干 <lrml:Association> 子元素）；
2. 收集（collection），容器的子模式，形式为同类型元素的列表（例如 <lrml:Roles> 是一系列 <lrml:Role> 元素）；
3. 递归元素（recursive element）（例如 <lrml:Obligation> 可以拥有其他 <lrml:Obligation> 元素作为后代）；
4. 标记（marker），使用属性 @sameAs 标识某个来源的元素，例如 <lrml:LegalSource key="sec504-clsa-pnt1" sameAs="&UScode;#title17-chp5-sec504-clsa-lst1-pnt1"/>。

5.9.1 收集设计模式

LegalRuleML 使用收集设计模式来高效地组织、表示和引用元数据，例如元模型类 lrmlmm:AuthorityCollection 及相应的节点 <lrml:Authorities>。LegalRuleML 元模型中的 lrmlmm:Collection 类是各收集语法构造的超类，而它自身又是 rdf:List 的子类。lrmlmm:hasMember 属性是由 <hasAuthority> 等边所指示的各收集属性的超属性。收集元素的名称指示其成员的类型。可以使用收集元素之上的属性或头子元素为所有成员统一指派属性。例如，特定收集的成员类型可以用属性 @memberType 或子元素 <lrml:hasMemberType> 加以专门化。元数据收集在 LegalRuleML 文档中必须按规定顺序出现（见 5.16 节）。

与其他节点元素一样，收集可用 @key 属性标注，并通过 @keyref 加以引用，以实现收集的分布式定义。LegalRuleML 收集的语义是集合的语义，即无序且无重复。

5.9.2 递归元素模式

RuleML 语法使用递归元素，即可拥有同名后代的元素，来表示逻辑联结词与函数表达式固有的递归性质。LegalRuleML 引入了一些同样具有递归性的专门化逻辑联结词，如下：

- <lrml:Obligation>
- <lrml:Permission>
- <lrml:Prohibition>
- <lrml:Right>

为了通过模块化降低冗余，某些收集元素是递归的，如下：

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 49 页，共 92 页

===== [原文第 50 页] =====

- <lrml:Sources>
- <lrml:LegalSources>

类似地，用于高效构建情境关系的元素也是递归的，以便于模块化：

- <lrml:Association>

5.9.3 标记接口模式

标记接口模式在程序设计中用于标注实体。在 LegalRuleML 中，外部实体在许多情况下需要用本地标识符建立别名，随后该标识符可作为注释的主语或宾语被引用。在 LegalRuleML 中实现标记接口模式的语法由以下属性构成：

- @key
- @keyref
- @sameAs
- @refersTo
- @refID

5.10 专门化设计模式

5.10.1 有序子元素设计模式

在 RuleML 与 LegalRuleML 文档中，处理子 XML 元素的顺序（或无顺序）有三种不同情形：

1. 子元素的顺序具有语义意义。
在规范化序列化中，当某些子元素的顺序对父节点元素的语义有意义时，这些边上必须带有 index 属性，使顺序显式化。在紧凑序列化中，本会带有 index 属性的边元素被跳过，因此子元素在 XML 文档中的出现顺序即具有意义，因为它是顺序的唯一指示。该设计模式的例子包括 <lrml:SuborderList>，以及 <ruleml:Atom> 与 <ruleml:Expr> 的位置参数（<ruleml:arg>）子元素。
2. 子元素的顺序没有语义意义，但模式规定了元素类型的规范顺序。
这种情形适用于多数 LegalRuleML 元素，例如文档根 <lrml:LegalRuleML>，也适用于 RuleML 的规范化与紧凑序列化。
3. 子元素的顺序没有语义意义，且模式未规定规范顺序。
这种情形适用于 RuleML 的宽松或混合序列化，以及某些 LegalRuleML 元素内部，例如 <lrml:Sources>（它既允许嵌套的 <lrml:Sources> 收集，也允许收集成员 <lrml:Source>）与 <lrml:Association>。

5.10.2 叶边

LegalRuleML 引入了一种 RuleML 中不存在的语法模式——叶边元素。该模式的目的是降低 XML 文档的冗长度。叶边元素是必然为空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型不允许有内容，只允许有属性。这些元素必须至少具有一个属性，通常是 @keyref。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 50 页，共 92 页

===== [原文第 51 页] =====

5.10.3 分支边

在上一节中我们定义了叶边元素。分支边元素的定义与之类似：它是必然非空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型不允许缺少内容。

5.10.4 叶/分支边

叶/分支边元素是既不必为空、也不必非空的边元素，即其在 Relax NG 或 XSD 模式中定义的类型具有可选内容。与叶边一样，该模式未在 RuleML 中使用。

5.10.5 槽设计模式

在 RuleML 中，槽设计模式用于原子公式与函数表达式中的带标签参数。标签称为"槽键"（slot key），参数称为"槽填充者"（slot filler）。允许在同一个原子或函数表达式中多次出现同一槽键。LegalRuleML 采纳 RuleML 中实现的槽设计模式来表达道义公式的性质。该设计模式源自框架语言，用于以"属性-值"对的形式存储关于某个框架的信息（例如 <lrml:Bearer>）。

5.11 CURIE、相对 IRI 与 xsd:ID 数据类型

LegalRuleML 采用多种语法形式为组件标注标识符以及引用这些或其他标识符。本节讨论基于 IRI 体系的语法形式，并与 RuleML 中采用的相应形式进行比较。在 RuleML 1.02 元素中，意在作为 IRI 的属性值可以不加缩写地表示，也可以使用 CURIE 语法（https://www.w3.org/TR/rdfa-syntax/）加以缩写。LegalRuleML 采纳了 RuleML 1.02 表达 IRI 的方式，并对其在 LegalRuleML 命名空间中的元素上作如下修改：

- CURIE 前缀（仅）由 <lrml:Prefix> 元素定义
- LegalRuleML 命名空间中元素上的 @key 值以数据类型 xsd:ID 表示，与 @xml:id 的值类型相同
- @keyref 值（仅）以 "#" 开头的"同文档"相对 IRI 表示

5.12 分布式语法

@key 与 @keyref 属性用于在 RuleML 与 LegalRuleML 两个命名空间中实现语法构造的分布式定义。@key 属性为语法构造提供本地标识符。具体而言，@key 属性（数据类型为 xs:ID）的值与 LegalRuleML 文档的基础 IRI（若根元素上存在 xml:base 属性则由其指定，否则依据 https://www.ietf.org/rfc/rfc3986.txt 确定）相连接，构成由 @key 属性的父节点元素所定义语法构造的 IRI。

@keyref 属性用于引用由 @key 属性定义的本地标识符。若 @keyref 属性的值不对应同一文档中的某个本地标识符，则构成语法错误。

当 @keyref 出现在一个既无属性也无内容的元素上时，它是对具有该本地标识符的语法构造的引用。当 @keyref 出现在一个拥有属性和/或内容的父元素上时，它引用一个新的语法构造，该构造以被引用的构造为基础，并由该父元素的属性和/或内容加以修改。这类元素在翻译为抽象语法时使用 lrmlmm:mergerOf 属性。

考虑到 @key 与 @keyref 属性同时出现在同一元素上的情形，这些引用构成一个有向图，该图必须无环；若该图有环，则构成语法错误。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 51 页，共 92 页
===== [原文第 52 页] =====

5.13 元模型精化

@type 属性用于通过引用外部资源来精化 LegalRuleML 元素的语义。任意元素上的 @type 属性在翻译为抽象语法时，成为一条以 rdf:type 为属性的 RDF 三元组。由此可以推断：该资源是一个 rdf:Class，而出现该属性的元素所定义的语法构造既是该类的一个实例，也是与该元素名称相对应的 LegalRuleML 元模型类的一个实例。注意，@type 属性在 RuleML 元素上具有相当不同的语义（见 http://wiki.ruleml.org/index.php/Glossary_of_Consumer_RuleML_1.02#.40type）。

5.14 注释——Comment 与 Paraphrase

注释节点元素 <lrml:Comment> 与 <lrml:Paraphrase> 可以包含任意良构的 XML。二者在语义上都是中性的——它们的存在与否及其内容对其父元素都没有语义影响。LegalRuleML 与 RuleML 命名空间中的所有分支节点元素，都可以选择性地拥有一个 <lrml:Comment> 子元素（紧凑序列化）或 <lrml:hasComment> 子元素（规范化序列化）。<lrml:Paraphrase> 元素仅限于 LegalRuleML 表达式的内容中使用。

5.15 标识符——@xml:id 与 @iri

@xml:id 属性在 LegalRuleML 命名空间中多数不可跳过的边元素上以及 RuleML 命名空间的所有元素上都是可选允许的。该属性的值提供一个不具有语义效果的语法标签。因此，在翻译为抽象语法时它会被忽略。

LegalRuleML 与 RuleML 命名空间中的若干元素可以包含 @iri 属性，其值可以是一个 IRI（而非相对 IRI 引用），或是一个在应用前缀映射后可展开为 IRI 的 CURIE。节点元素上的 @iri 属性对应于抽象语法中的 owl:sameAs 关系。

5.16 LegalRuleML 文档内元素的顺序

LegalRuleML XML 序列化的顶层元素大多分为四类，并遵循一个明确的规定性顺序，但某一特定类别内部各元素之间的顺序是任意的。下表展示了这一顺序。该列表使用 Relax NG 所采用的类正则表达式语法约定，其中星号（*）表示"零个或多个"元素，? 表示"零个或一个"元素，"," 表示有序序列，"&" 表示交错序列：

Comment*
& (Prefix*,
(LegalReferences
| LegalSources
| References
| Sources
| Times
| TemporalCharacteristics
| Agents
| Figures
| Roles
| Authorities
| Jurisdictions)*,
Associations*,
(Alternatives | Context | Statements)*)

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 52 页，共 92 页

===== [原文第 53 页] =====

第一类元素是 Prefix。
第二类元素是元数据元素（LegalReferences、LegalSources、References、Sources、Times、TemporalCharacteristics、Agents、Figures、Roles、Authorities 与 Jurisdictions）。
第三类元素是关联（Associations）。
第四类元素是与陈述相关的（Alternatives、Context、Statements）。
多个 Comment 元素可以出现在该序列中的任意位置。

5.17 Relax NG 模式设计

5.17.1 模块

LegalRuleML 语法的规范性定义由以 Relax NG 紧凑（RNC）语法书写的模块化 Relax NG 模式提供。

这些 Relax NG 模式模块采用"变色龙"（chameleon）风格书写（见 http://books.xmlschemata.org/relaxng/relax-CHP-11-SECT-5.html），不指定目标命名空间，以最大化重用的潜力。

LegalRuleML 模块遵循为 RuleML 1.0 Relax NG 模式开发、并再次运用于 RuleML 1.01 与 1.02 版本的单调设计模式 [4]，以便与被包含的 RuleML 模块获得最佳兼容性。

该设计模式的基础是以某种方式限制 Relax NG 语法，从而在模式模块混合在一起时保证单调性。也就是说，由另一语言的模块子集所定义的语言将是该语言的子语言。

5.17.2 套件与驱动模式

细粒度的 Relax NG 模块通过可重用的模块"套件"被组装成驱动模式，如下所述。

5.17.2.1 核心套件

LegalRuleML 核心套件定义 LegalRuleML 模式（RuleML 模块之外）的本质特性。被认为处于"核心"层级的模块套件有两个，如下：

- "relaxng/suites/core.rnc"，主核心套件；
- "relaxng/suites/core-basic.rnc"，基本核心套件。

基本核心套件是主核心套件中模块的一个子集，仅排除了前缀（prefix）模块。

5.17.2.2 基本套件、紧凑套件与规范套件

有三个模块套件在核心套件的基础上进行扩展，以纳入序列化方面的内容：

- "relaxng/suites/basic.rnc"，基本套件，扩展基本核心套件以纳入条纹跳过（stripe-skipping）模块。
- "relaxng/suites/compact.rnc"，紧凑序列化套件，扩展主核心套件以纳入 "stripe_skipping" 模块。
- "relaxng/suites/normal.rnc"，规范化序列化套件，扩展主核心套件以纳入 "stripe_optional" 模块。

5.17.2.3 LegalRuleML 驱动模式

被直接用于校验或生成其他制品的 Relax NG 模式称为"驱动模式"（drivers）。按用途分为三组，如下：

- 校验驱动模式旨在被直接用于校验 LegalRuleML 实例。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 53 页，共 92 页

===== [原文第 54 页] =====

- "relaxng/lrml-basic.rnc" 可用于校验基本方言的 LegalRuleML 实例。该驱动模式用序列化模块以及 RuleML 语法基本版本的 Relax NG 模式模块来扩展基本套件。
- "relaxng/lrml-compact.rnc" 可用于校验紧凑序列化的 LegalRuleML 实例。
- "relaxng/lrml-normal.rnc" 可用于校验规范化序列化的 LegalRuleML 实例。
- XSD 转换驱动模式仅旨在用于生成相应的 XSD 模式，如 5.18 节"XSD 模式推导"所述。
- "generation/lrml4xsd-basic.rnc" 是用于生成 XSD 基本方言模式 "xsd-schema/basic/lrml-basic.xsd" 及其 RuleML 命名空间伴随模式 "xsd-schema/basic/ruleml.xsd" 的源。
- "generation/lrml4xsd-compact.rnc" 是用于生成 XSD 紧凑序列化模式 "xsd-schema/compact/lrml-compact.xsd" 及其 RuleML 命名空间伴随模式 "xsd-schema/compact/ruleml.xsd" 的源。
- "generation/lrml4xsd-normal.rnc" 是用于生成 XSD 规范化序列化模式 lrml-normal.xsd 及其 RuleML 命名空间伴随模式 "xsd-schema/normal/ruleml.xsd" 的源。
- "generation/lrml4xsd-normal.rnc" 是用于生成基本方言简化模式 "simplified/lrml-basic4simp.rnc" 的源。
- "generation/drivers4simp/lrml-compact4simp.rnc" 是用于生成紧凑序列化简化模式 "simplified/lrml-compact4simp.rnc" 的源。
- "generation/drivers4simp/lrml-normal4simp.rnc" 是用于生成规范化序列化简化模式 "simplified/lrml-normal4simp.rnc" 的源。

5.18 XSD 模式推导

5.18.1 XSD 转换驱动模式

为了完成从 Relax NG 到 XSD 的自动转换，构造了 XSD 转换驱动模式（generation/lrml4xsd-basic.rnc、generation/lrml4xsd-compact.rnc 与 generation/lrml4xsd-normal.rnc）。这些模式与规范性 Relax NG 模式仅在以下几个方面不同：

- 纳入了另一个不同的模块（generation/modules/time4xsd_module.rnc），把 <ruleml:Time> 之内 <ruleml:Data> 的内容类型定义为 xsd:dateTime、xsd:date 或 xsd:duration，并省略了 @xsi:type 属性的显式实现，因为该属性在 XSD 模式中已得到固有实现。
- 纳入了另一个不同的模块（generation/modules/stripe_required_4xsd_module.rnc），用一种恰好可在 XSD 中表达的宽松模式来定义叶/分支类型的边元素。
- 纳入了经修改、适合转换为 XSD 的 RuleML 模式。

5.18.2 使用 Trang 进行转换

使用 Trang 软件（https://code.google.com/p/jing-trang/downloads/detail?name=trang-20091111.zip）将 Relax NG 模式转换为 XSD，并选择了禁用抽象元素以及对 xs:anyType 类型元素进行宽松处理的选项。

5.18.3 用 XSLT 进行后处理

由于 Relax NG 与 XSD 模式语言在表达力上的差异，以及用于完成转换的 Trang 软件的特殊性，需要对生成的 XSD 做一些后处理，才能得到能够适当逼近原 Relax NG 模式的有效 XSD 模式。后处理视情况分别通过 XSLT 转换 generation/xslt-xsd/basic-rnc2xsd.xslt、generation/xslt-xsd/compact-rnc2xsd.xslt 与 generation/xslt-xsd/normal-rnc2xsd.xslt 完成。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 54 页，共 92 页

===== [原文第 55 页] =====

这些 XSLT 转换会消除重复的 include 语句与未使用的定义，把具有通配符内容的元素定义修正为在 XSD 中取 xs:anyType（<ruleml:Data>、<lrml:Comment>、<lrml:Paraphrase>），修正带有必需 @index 属性的元素的定义，并把 @key 与 @refersTo 属性的数据类型设置为 xs:ID。

5.19 Relax NG 模式与 XSD 模式之间的差异

5.19.1 @xsi:type

XSD 模式不具备约束 @xsi:type 属性出现的能力（如 http://www.w3.org/TR/xmlschema-1/#no-xsi 所述），也不能更改 XSD 模式内建的该属性定义（https://www.w3.org/2001/XMLSchema.xsd）。因此，若要 XSD 有效，任何 @xsi:type 属性的值都必须对应某个预定义类型（例如 xsd:string）或模式中的某个用户自定义类型，例如 RuleML 的复杂类型 ruleml:integer——它允许在 <ruleml:Data> 元素上带有属性（例如 @key），同时仍把内容约束为 xsd:integer 类型。此外，XSD 校验要求出现 @xsi:type 属性的元素，其属性与内容必须符合该指定类型定义。

Relax NG 有意将 @xsi:type 属性当作与其他任何属性一样对待，因此必须显式实现。无法在 Relax NG 中以与其在 XSD 模式中的本性等价的方式实现 @xsi:type 属性。

RuleML 在 <ruleml:Data> 元素上使用 @xsi:type 属性来管理数据类型。RuleML 的 Relax NG 模式在 <ruleml:Data> 上实现了受限形式的 @xsi:type 属性，即只允许某些类型。具体而言，允许 XSD 数据类型，并且实现了 RuleML 命名空间中的用户自定义数据类型，这些类型允许在 <ruleml:Data> 元素上除了按某个特定 XSD 数据类型的简单内容之外还带有属性。除此之外，RuleML 不允许在 RuleML 命名空间的元素上使用 @xsi:type，这一约束由规范性 Relax NG 模式强制执行。

LegalRuleML 没有引入任何适合使用 @xsi:type 的额外元素，并且确实允许带有 @xsi:type 属性的嵌入 <ruleML:Data> 通过导入相应的 Relax NG 模式模块而由 LegalRuleML Relax NG 模式校验。此外，LegalRuleML 为在时间特性中使用而派生了一个受限的 <ruleml:Data> 元素。XSD 模式默认完全支持这种 @xsi:type 的用法，但 XSD 模式无法表达针对 @xsi:type 属性其他用法的约束，因此在这一点上相对 Relax NG 模式较为宽松。

5.19.2 @xsi:schemaLocation

与 xsi 命名空间中的其他属性一样，XSD 模式既不能约束 @xsi:schemaLocation 属性的出现，也不能更改 XSD 模式（https://www.w3.org/2001/XMLSchema.xsd）内建的该属性定义。

Relax NG 将 @xsi:schemaLocation 当作与其他任何属性一样对待。RuleML 在 Relax NG 模式中实现了 @xsi:schemaLocation 属性，并允许它出现在任何元素上。

对 LegalRuleML 而言，可跳过边上 @xsi:schemaLocation 属性的出现会在目标 #7 方面造成问题，因为在紧凑化过程中该属性会随边标签一同被删除，导致无法重建。由于除了 LegalRuleML 文档的根元素之外，@xsi:schemaLocation 属性在任何其他元素上似乎都没有任何用例，因此 LegalRuleML Relax NG 模式以这种受限方式实现 @xsi:schemaLocation 属性，并且在 RuleML 命名空间元素上实现 @xsi:schemaLocation 属性的 RuleML 模块未被纳入 LegalRuleML Relax NG 驱动模式。这是牺牲目标 #4 以成全目标 #7。

因此，在这一点上 Relax NG 模式比 XSD 模式更严格。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 55 页，共 92 页

===== [原文第 56 页] =====

5.19.3 @xsi:nil 与 @xsi:noNamespaceSchemaLocation

同样，XSD 模式允许 @xsi:nil 与 @xsi:noNamespaceSchemaLocation 属性出现在任何地方。在 LegalRuleML 与 RuleML 中，这些属性都未在 Relax NG 模式中定义，因此在满足 Relax NG 一致性准则的实例中的任何地方都不被允许。再一次，在这一点上 Relax NG 模式比 XSD 模式更严格。

5.19.4 @xml:base

xml 命名空间中的属性在 XSD 与 Relax NG 模式中都没有内建定义，因此若要使用就必须显式定义。

在 RuleML 中，@xml:base 属性只能出现在 <ruleml:Data> 元素上，在那里它可用于解析作为相对 IRI 的数据值。

在 LegalRuleML 中，@xml:base 属性还被允许出现在文档根元素 <lrml:LegalRuleML> 上。

Relax NG 与 XSD 模式对此的表述是等价的。

5.19.5 @xml:id

在原始 RuleML 语法中，@xml:id 属性被允许出现在任何元素上，尽管当它与 @xsi:type 属性同时出现在 <ruleml:Data> 元素上时存在一项兼容性要求。

如果 @xml:id 出现在可跳过边上，这会在目标 #7 方面造成问题，因为该信息在紧凑化时会丢失。

在 LegalRuleML 中，通过 LegalRuleML Relax NG 模式，不允许在 lrml 命名空间的可跳过边上出现 @xml:id 或任何其他属性。

为了尽可能充分地满足目标 #7，同时在一定程度上牺牲目标 #8，嵌入在 LegalRuleML 文档中的可跳过 RuleML 边上不允许使用 @xml:id 属性。这一点在 Relax NG 与 XSD 模式中都通过在转换为 XSD 之前重定义被导入的 RuleML Relax NG 模块来实现。

另一个单独的问题涉及在一个文档内强制 @xml:id 值的唯一性。XSD 模式部分地实现了这一点。由于通配符模式带来的一些干扰，在 RELAX NG 模式中完全无法强制这一点，这是一个已知问题（https://github.com/relaxng/jing-trang/issues/178）。这意味着在这一点上 XSD 模式必然比 RELAX NG 模式更严格。

5.19.6 @key/@keyref

在原始 RuleML 语法中，key 与 keyref 属性被允许出现在所有元素上，包括可跳过边。由于 @key 采用 IRI（或 CURIE）数据类型而非 xsd:ID 数据类型，它与 @xml:id 属性并不互斥，因此二者被允许出现在同一元素上。与上面讨论的 @xml:id 一样，这会在目标 #7 方面造成问题。这仅仅是 RuleML 命名空间中可跳过边上的问题。在 RuleML 中，什么算"可跳过"在一定程度上随表达力而变。在某些语言中 <ruleml:if> 与 <ruleml:then> 边是可跳过的，在另一些语言中则不然。在 LegalRuleML 中，<ruleml:Rule> 或 <ruleml:Implies> 元素之内的 <ruleml:if> 与 <ruleml:then> 边是不可跳过的。

为了尽可能充分地满足目标 #7，同时在一定程度上牺牲目标 #8，嵌入在 LegalRuleML 文档中的可跳过 RuleML 边上不允许使用 @key 属性。这一点在 RELAX NG 与 XSD 模式中都通过在转换为 XSD 之前重定义被导入的 RuleML RELAX NG 模块来实现。

如第 5.16.5 项所述，LegalRuleML 元素上 @key 的 xsd:ID 数据类型由 XSD 而非 RELAX NG 模式强制执行。这对 @key 属性施加了唯一性要求，但仅仅是相对于其他具有 xsd:ID 数据类型的属性而言，这不包括 RuleML 元素上的 @key，但确实包括 @xml:id 属性。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 56 页，共 92 页

===== [原文第 57 页] =====

5.19.7 文档根元素

LegalRuleML RELAX NG 模式强制要求根元素为 lrml:LegalRuleML。这一要求未在 XSD 模式中强制执行，尽管通过对定义进行重构可以做到。困难在于：在 XSD 模式中任何在全局层级定义的元素都被允许作为根元素。要把 XSD 模式限制为只有 LegalRuleML 元素可作为根，所有元素定义都必须被包含在 LegalRuleML 元素的定义之内。为了增强 XSD 模式的可读性，该要求因此仅由 RELAX NG 模式强制执行。

5.19.8 叶/分支类型的边

这种类型的边仅出现在 LegalRuleML 命名空间中，可以选择性地拥有一个子元素，也可以选择性地拥有属性。当存在子元素时，边上的属性通常没有意义，唯一的例外是 @xml:id，它仅仅用于为边加标签。当转换为抽象语法的基于 RDF 的表示时，@key 与 @keyref 属性会被忽略，而 @xml:id 属性会被保留。因此，如果一个文档先经 XSLT 解析为抽象语法，再序列化回 XML 语法，那么（无意义的）@key 与 @keyref 属性就会丢失。理想的解决方案是禁止在这种类型的边元素上使用 @key 与 @keyref 属性。

遗憾的是，无法构造一个 XSD 1.0 模式，使得元素仅在无子元素时才允许有属性。但用 RELAX NG、Schematron 或 XSD 1.1 可以做到。另外，删除这类（无意义的）属性用 XSLT 很容易完成，因此可以为这一约束构造一个校验性 XSLT 转换。

RELAX NG 模式主驱动模式（relaxng/lrml-compact.rnc 与 relaxng/lrml-normal.rnc）在叶/分支类型的边上实现属性与内容之间的选择（异或）。这有利于目标 #3 以及清晰性，代价是 Relax NG 与 XSD 模式之间多出一处偏差。用于转换为 XSD 的 Relax NG 驱动模式（generation/lrml4xsd-compact.rnc 与 generation/lrml4xsd-normal.rnc）将叶/分支类型边的属性与内容实现为" inclusive or"（相容或），这样转换器就不需要做近似处理。

有一个校验器 XSLT（xslt/lrml-xml/validator/lrml_validator-leaf-branch.xslt），它会从 LegalRuleML 文档中剥除这些属性，并利用 xsl:message 能力在输入中存在这类属性时告知用户。

5.20 前缀映射 XSLT 转换

许多 RuleML 与 LegalRuleML 属性的值应当被当作 CURIE 处理。也就是说，它们应当根据由 <lrml:Prefix> 元素定义的前缀映射求值为 IRI。

位于 xslt/lrml-xml/normalizer/lrml_normal_canonicalizer.xslt 的 XSLT 除完成其他一些修改外，还执行 CURIE 求值，作为应用生成 RDF 的解析 XSLT（xslt/lrml-rdf/triplifyMerger-ids.xsl）之前的准备工作。

这一求值也适用于 <lrml:Reference> 与 <lrml:LegalReference> 之内 @refID 的值，后者未被约束为 IRI 或 CURIE。前缀映射（也称为 @refID）的数据类型选择 xs:string 使这种用法成为可能，从而允许在 <lrml:Reference> 与 <lrml:LegalReference> 中使用类 CURIE 缩写，如 examples/compactified/ex1-curies-compact.lrml 中对 Akoma Ntoso 标识符的示例所示。

5.21 校验性 XSLT 转换

对第 5.18 节第 1 点附加约束的一致性，可以通过应用 XSLT 转换 xslt/lrml-xml/normalizer/lrml_prefix_evaluation.xslt 并校验其输出来检查。该转换保持抽象语法不变。对第 5.18 节第 2 点附加约束的一致性，可以通过 XSLT 转换 xslt/lrml-xml/validator/lrml_validator-sequential-indexing.xslt 来检查。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 57 页，共 92 页

===== [原文第 58 页] =====

当该转换在 xslt/lrml-xml/validator/lrml_validator-sequential-indexing.xslt 转换之后应用时，它保持抽象语法不变。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 58 页，共 92 页
===== [原文第 59 页] =====

6 综合示例（非规范性）

6.1 澳大利亚《2009 年国家消费者信贷保护法》（2009 年第 134 号法案）第 29 条

本节通过建模澳大利亚《2009 年国家消费者信贷保护法》（"National Consumer Credit Protection Act 2009"，2009 年第 134 号法案）第 29 条的一个片段来示例 LegalRuleML 的用法。该片段题为"禁止在没有许可证的情况下从事信贷活动"，其内容为：

一个人如果未持有授权其从事该信贷活动的许可证，则不得从事信贷活动。民事处罚：2,000 个处罚单位。[……] 刑事处罚：200 个处罚单位，或 2 年监禁，或二者并处。

在这条规范中，我们看到各项处罚被表述为单独的陈述。因此，刻画这一结构的最佳方式是为它们使用 <Penalty> 元素。其中既有以"……不得……"（'...must not...'）表述的禁止性一般陈述，也有在某些情形下被蕴涵的许可陈述。这里蕴涵了一个偏好顺序：一般陈述优先于特定情形。我们将这些陈述释义如下：

一个人被禁止从事信贷活动。
一个人如果持有许可证，则被允许从事信贷活动。

基于上述观察与释义，我们可以用下列规则（及辅助陈述）为该规范建模：

ps1: Person(x) => [FORB]EngageCreditActivity(x)
ps2: HasLicence(x) => [PERM]EngageCreditActivity(x)
ps2 > ps1
pen1: [OBL] PayCivilUnits(x,2000)
pen2:
[OBL] PayCriminalUnits(x,200)
[OBL] Imprisonment(x,2y),
[OBL] PayPenaltyUnitsPlusImprisonment(x,200,2y)
rep1: [Violation]ps1, pen1
rep2: [Violation]ps1, pen2

该规范可以表示为如下 LegalRuleML（脚注 38：examples/compactified/ex5-section29new-compact.lrml）：

<lrml:LegalSources>
<lrml:LegalSource key="ls1"
sameAs="http://www.comlaw.gov.au/Details/C2009A00134/Html/Text#param43"/>
</lrml:LegalSources>

上面的块用于声明法律条款的来源，并为其指定一个可供引用的键。一个 Associations 块将法律条款与为它们建模的规则（及其他陈述）关联起来：

<lrml:Context key="psInfo1">
<lrml:appliesAssociations>
<lrml:Associations>
<lrml:Association>
<lrml:appliesSource keyref="#ls1/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps2"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 59 页，共 92 页

===== [原文第 60 页] =====

<lrml:toTarget keyref="#pen1"/>
<lrml:toTarget keyref="#pen2"/>
</lrml:Association>
</lrml:Associations>
</lrml:appliesAssociations>
</lrml:Context>

在本例中，键 ls1 所指的规范由一组陈述建模，即 ps1、ps2、pen1、pen2、rep1 与 rep2。表示陈述 ps1、pen2、rep1 与 rep2 的 LegalRuleML 陈述由下面代码给出：

<lrml:Statements key="textblock1">
<lrml:hasQualification>
<lrml:Override over="#ps2" under="#ps1"/>
</lrml:hasQualification>
<lrml:PrescriptiveStatement key="ps1">
<ruleml:Rule key=":rule1" closure="universal">
<lrml:hasStrength>
<lrml:DefeasibleStrength key="str1" iri="&defeasible-
ontology;#defeasible1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":person"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<lrml:SuborderList>
<lrml:Prohibition>
<ruleml:Atom>
<ruleml:Rel iri=":engageCreditActivity"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:Atom>
</lrml:Prohibition>
</lrml:SuborderList>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>
<lrml:PenaltyStatement key="pen2">
<lrml:SuborderList>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":payPenalUnits"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>200</ruleml:Ind>
</ruleml:Atom>
</lrml:Obligation>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":imprisonment"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>2 years</ruleml:Ind>
</ruleml:Atom>
</lrml:Obligation>
<lrml:Obligation>
<ruleml:Atom>
<ruleml:Rel iri=":payPenalUnitPlusImprisonment"/>
<ruleml:Var>X</ruleml:Var>
<ruleml:Ind>200</ruleml:Ind>
<ruleml:Ind>2 years</ruleml:Ind>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 60 页，共 92 页

===== [原文第 61 页] =====

</ruleml:Atom>
</lrml:Obligation>
</lrml:SuborderList>
</lrml:PenaltyStatement>
<lrml:ReparationStatement key="rep1">
<lrml:Reparation key="assoc1">
<lrml:appliesPenalty keyref="#pen1"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>
<lrml:ReparationStatement key="rep2">
<lrml:Reparation keyref="#assoc1">
<lrml:appliesPenalty keyref="#pen2"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>
</lrml:Statements>

6.2 博洛尼亚法院伊莫拉分庭 18/96 号判决

本节考察一个案例（取自意大利法律体系与判例法，最初在 [23] 中讨论），其中对一条规范存在多种（备选的）解释。我们展示用 LegalRuleML 对该案例及各解释的可能形式化。该案例基于对第 379/1990 号法律第 1 条第 2 款的争议。该条款的内容是：

第 1 款所述的津贴，应按自由职业者在申请年度之前第二年中赚取并申报纳税的收入的十二分之五的 80% 支付。

博洛尼亚法院伊莫拉分庭 18/96 号判决涉及对短语"……赚取并申报纳税的收入……"中连词的解释。

法律的一个根本且无可争议的事实是它与自然语言的紧密联系；具体而言，对文本条款的解释应当是该条款文本所传达的通常意义，同时考虑该条款所在法案中的语境以及该法案背后的目的或对象。例如，在意大利法律体系中，这一联系由《意大利民法典》前言（Preleggi）第 12 条规定，其内容是：

在适用法律时，解释者不得赋予法律不同于由词语的恰当含义及其联系、以及立法者意图所昭示之意义的含义。

据此，第 379/1990 号法律第 1 条第 2 款上述规范的字面解释由以下规则给出：

(earned ($income, $year-2)  reported ($income, $year-2))=>[OBL
auxiliary=%freelancer, bearer=%employer] paybenefit (f($income),$year) (1)

谓词 earned 与 reported 的论元是自由职业者在第二个论元所指示年份（year-2）赚取/申报的收入 $income。paybenefit 与此类似，其中函数 f 依据收入的值编码津贴值的计算。

然而，按照争议发生时有效的意大利税收立法，某一年获得的收入在其赚取年份的下一年申报纳税。因此，例如 1995 年赚取的收入在 1996 年申报。这一原理可表述为：

earned($income, $year) -> reported($income, $year + 1) (2)
reported($income, $year) -> earned($income, $year - 1) (3)

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 61 页，共 92 页

===== [原文第 62 页] =====

现在考虑对 (1) 式左侧的合取式应用罗素的确定性描述算子（⍳）所得到的常元 Amount。

Amount = ⍳x(earned($income, $year)  reported($income, $year)) (4)

问题在于，常元 Amount 没有所指（denotation），尽管 Amount 的解释有；也就是说，不存在在某同一年份既被赚取又被申报的收入"实体"。于是，(1) 中规则的左侧永远不成立，该规则永不触发，这与立法者的意图相悖。

基于该文本条款，可能有两种解释：在第一种解释中，时间表达式"申请年度之前第二年"指申请之前第二年赚取的收入；在第二种解释中，该时间表达式指申请之前第二年申报纳税的收入。例如，对于 1998 年的申请，第一种解释基于 1996 年赚取（并于 1997 年申报）的收入进行计算，而按第二种解释，津贴的值从 1996 年申报（并于 1995 年赚取）的收入出发计算。

因此，第一种解释，即本案中自由职业者提出的解释，可以形式化为规则

earned($income, $year -2) =>[OBL auxiliary=%freelancer, bearer=%employer]
paybenefit (f($income),$year) (5)

相反，第二种解释，即雇主提出的解释，可以表示为规则

法官的任务是裁定在适用该规范时应采用两种解释中的哪一种。在本案中，法官支持自由职业者提出的解释。我们已给出该规范的三种可能解释：字面解释（示例 1）、自由职业者的解释（示例 5）与雇主的解释（示例 6）。每种解释都被形式化为 LegalRuleML 片段。这三种陈述的形式化可以表示为规定性规则，在 LegalRuleML 中由 <lrml:PrescriptiveStatement> 块编码，每块包含一个 <ruleml:Rule> 模板。由于 LegalRuleML 构建在 RuleML 之上，我们可以重用 RuleML 的全部设施，特别是可以用 <ruleml:Expr> 与 <ruleml:Fun> 来编码应支付给自由职业者的津贴的计算。

reported($income, $year -2) )=>[OBL auxiliary=%freelancer, bearer=%employer]
paybenefit (f($income),$year) (6)

以下片段对应字面解释，即 (1)：

<lrml:PrescriptiveStatement key="literal">
<ruleml:Rule closure="universal" key=":literal-template">
<ruleml:if>
<ruleml:And>
<ruleml:Atom key=":atom-earned">
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr>
<ruleml:Fun iri=":subtract"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">2</ruleml:Data>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 62 页，共 92 页

===== [原文第 63 页] =====

</ruleml:Expr>
</ruleml:Atom>
<ruleml:Atom key=":atom-reported">
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr>
<ruleml:Fun iri=":subtract"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">2</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:And>
</ruleml:if>
<ruleml:then>
<lrml:Obligation key="obl-paybenefit">
<ruleml:slot>
<lrml:Bearer/>
<ruleml:Var>Employer</ruleml:Var>
</ruleml:slot>
<ruleml:slot>
<lrml:AuxiliaryParty/>
<ruleml:Var>Freelancer</ruleml:Var>
</ruleml:slot>
<ruleml:Atom>
<ruleml:Rel iri=":paybenefit"/>
<ruleml:Expr>
<ruleml:Fun iri=":80_percent_of_five-twelfths_of"/>
<ruleml:Var>income</ruleml:Var>
</ruleml:Expr>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</lrml:Obligation>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

下一个代码片段刻画自由职业者的解释，即 (5)。注意，在这个陈述内部，我们可以用 keyref 引用字面解释对应块中已定义的元素：

<lrml:PrescriptiveStatement key="freelancer">
<ruleml:Rule closure="universal" key=":freelancer-template">
<ruleml:if>
<ruleml:Atom keyref=":atom-earned"/>
</ruleml:if>
<ruleml:then>
<lrml:Obligation keyref="#obl-paybenefit"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

类似的考虑适用于下面刻画 (6)（即雇主解释）的块：

<lrml:PrescriptiveStatement key="employer">
<ruleml:Rule closure="universal" key=":employer-template">
<ruleml:if>
<ruleml:Atom keyref=":atom-reported"/>
</ruleml:if>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 63 页，共 92 页

===== [原文第 64 页] =====

<ruleml:then>
<lrml:Obligation keyref="#obl-paybenefit"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

下面的 LegalRuleML 构成性陈述表示 (2) 所表达的原理，即赚取的收入将在下一年申报。由于构成性陈述定义概念而不规定行为，其 <ruleml:Rule> 模板的结论不含道义算子：

<lrml:ConstitutiveStatement key="tax1">
<ruleml:Rule closure="universal">
<lrml:Paraphrase>If income is earned in some year, then it is reported
in the following year.
</lrml:Paraphrase>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom>
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr key=":year+1">
<ruleml:Fun iri=":add"/>
<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">1</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:ConstitutiveStatement>

类似地，下面的片段表示 (3) 所表达的原理，即申报的收入是在上一年赚取的：

<lrml:ConstitutiveStatement key="tax2">
<ruleml:Rule closure="universal">
<lrml:Paraphrase>If income is reported in some year, then it was
earned in the previous year.
</lrml:Paraphrase>
<ruleml:if>
<ruleml:Atom>
<ruleml:Rel iri=":reported"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Var>year</ruleml:Var>
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom>
<ruleml:Rel iri=":earned"/>
<ruleml:Var>income</ruleml:Var>
<ruleml:Expr key=":year-1">
<ruleml:Fun iri=":subtract"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 64 页，共 92 页

===== [原文第 65 页] =====

<ruleml:Var>year</ruleml:Var>
<ruleml:Data xsi:type="xs:integer">1</ruleml:Data>
</ruleml:Expr>
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:ConstitutiveStatement>

在给出备选解释的诸种渲染以及三条构成性规则给出的谓词 earned 与 reported 之间的关系之后，我们必须指明它们是同一规范的形式化中互斥的方案。这可以通过下面的 Alternatives 块来实现，该块表示来自法律来源 #ls1 的各法律规范渲染的一个互斥收集。文本中未展示的、键为 #ls1 的 <lrml:LegalSource> 含有对规范实际文本的引用：

<lrml:Alternatives key="maternity-alts">
<lrml:Comment>
These alternatives are mutually incompatible formalizations of the same
legal source: keyref="#ls1".
</lrml:Comment>
<lrml:hasAlternative keyref="#literal"/>
<lrml:hasAlternative keyref="#freelancer"/>
<lrml:hasAlternative keyref="#employer"/>
</lrml:Alternatives>

一个 <lrml:Context> 块用于渲染一个关联的收集，例如把法律来源与其某个 LegalRuleML 陈述形式的渲染相关联，或者就备选方案对其他 Context 施加约束。下面的 Context 建立了一个约束：对于收集 #maternity-alts 中的各备选方案，每个 Context 至多可以选择其一。<Context> 的元数据，例如作者、来源、权威机构、时间与管辖属性，在一个位于 <Context> 之外、标识符为 asn-alts 的 <Association> 块中指定（文中未展示），并通过 @keyref 引用。类似地，其他 <Context> 块（文中同样未展示）给出了关于各陈述作者的元数据。这使我们能够确立各解释的溯源。

<lrml:Context key="maternity-alts-ctxt">
<lrml:appliesAssociations keyref="#asn-alts"/>
<lrml:appliesAlternatives keyref="#maternity-alts"/>
</lrml:Context>

在下面的片段中，选定了一个特定的备选方案——自由职业者提出的那个——从而由规则模板 :freelancer-template 生成相应的 <ruleml:Rule>：

<lrml:Context key="adjudication">
<lrml:appliesAssociation keyref="#asn-adjudication"/>
<lrml:inScope keyref="#freelancer"/>
</lrml:Context>

与第一个 <Context> 块不同，这个块包含一个 <lrml:inScope> 元素。这类 Context 渲染的是选取一个或多个陈述作为其解释范围的解释。当一个 Context 为呈现或推理而被处理时，法律规则由在范围内的陈述的 <ruleml:Rule> 模板生成，并被该 Context 的各关联加以注释并（可选地）在语义上修改。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 65 页，共 92 页

===== [原文第 66 页] =====

在本例中，外部关联 asn-adjudication 将该案裁决的元数据与规范的一个特定渲染，即渲染 freelancer——对应自由职业者提出并获法官确认的解释——链接起来（脚注 39：完整示例可从 examples/compactified/ex5-section29new-compact.lrml 获取）。

6.3 美国法典第 504 条

我们使用美国法典第 17 编第 504 条第 (c) 点关于版权侵权的一个片段，来展示 LegalRuleML 如何以优雅的方式对复杂法律规范建模。第 504 条在若干年间被修改过七次，但在我们的场景中只有三个版本相关：i) 1976 年 10 月 19 日生效的版本；ii) 1988 年 10 月 31 日生效的版本；iii) 1999 年 12 月 9 日生效并沿用至今的版本。原始版本为：

17 USC Sec. 504
(c) Statutory Damages（法定损害赔偿）。
(1) 除本款第 (2) 项规定外，版权所有者可在最终判决作出之前的任何时间，选择就诉讼所涉的全部侵权行为、就任何一件作品，收取法定损害赔偿金以代替实际损害赔偿与利润：就任何一件作品而言，任何一名侵权者可被单独追究责任，或任何两名及以上侵权者可被连带与个别追究责任，赔偿总额为法院认为公正的不低于 250 美元、不超过 10,000 美元的数额。就本款而言，汇编作品或演绎作品的各个部分构成一件作品。
(2) 在版权所有者履行了证明责任且法院认定侵权系故意实施的案件中，法院可酌情将法定损害赔偿金提高到不超过 50,000 美元的数额。在侵权者履行了证明责任且法院认定该侵权者并不知道、也没有理由知道其行为构成版权侵权的案件中，法院可酌情将法定损害赔偿金降低到不低于 100 美元的数额。

版权法通过一般性地禁止在无许可的情况下使用此类作品，并为一般性规定提供例外，来确立保护各类知识产权或作品的条件。这些条件可以用下面的规定性规则释义：

R1: if a piece of work is covered by copyright, then it is forbidden to use
it. (1)

（R1：如果一件作品受版权保护，则禁止使用它。(1)）

及其配套的构成性规则：

C1: an infringer is defined as somebody who used a piece of work when it was
forbidden to use it. (2)

（C1：侵权者被定义为在禁止使用一件作品时使用了该作品的人。(2)）

第 504 条的各条款现在可以释义如下：

- R2：如果版权所有者主张法定损害赔偿，则对侵权者的处罚是支付 250 美元至 10,000 美元之间的法定损害赔偿。
- R3：如果版权所有者履行了证明责任且侵权者故意侵犯版权，则对侵权者的处罚是支付 250 美元至 50,000 美元之间的法定损害赔偿。
- R4：如果侵权者履行了证明责任且侵权者并非故意侵权，则对侵权者的处罚是支付 100 美元至 10,000 美元之间的法定损害赔偿。
- 可反驳性：R4 > R3 > R2

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 66 页，共 92 页
===== [原文第 67 页] =====

随时间推移，处罚变化如下：

| **法定损害赔偿** | | | | |
|---|---|---|---|---|
| **规范实效区间** | **最低** | **最高** | **故意** | **非故意** |
| [1976-10-19, 1995-03-01[ | USD250 | USD10,000 | USD50,000 | USD100 |
| [1995-03-01, 2001-02-01[ | USD500 | USD20,000 | USD100,000 | USD200 |
| [2001-02-01, today[ | USD750 | USD30,000 | USD150,000 | USD200 |

表示第一种情形的规定性规则如下：

<lrml:PrescriptiveStatement key="ps2-tblock1">
<ruleml:Rule key=":rule2-tblock1" closure="universal">
<ruleml:if>
<ruleml:And>
<ruleml:Atom keyref=":rule0-ruleml-Atom1"/>
<ruleml:Atom key=":rule2-tblock1-ruleml-Atom1">
<ruleml:Rel
iri="glevo:claimStatutoryDamages"> claims statutory damages
</ruleml:Rel>
<ruleml:Var
type="lovo:copyrightOwner">X</ruleml:Var>
</ruleml:Atom>
</ruleml:And>
</ruleml:if>
<ruleml:then>
<lrml:Reparation keyref="#rep1-tblock1"/>
</ruleml:then>
</ruleml:Rule>
</lrml:PrescriptiveStatement>

<lrml:Reparation keyref="#rep1-tblock1"/> 是对下面代码片段的引用，该片段把与时间 tblock1 相关的 penalty1（keyref="#penalty1-tblock1"）与被违反的规定性规则 #ps1 连接起来：

<lrml:ReparationStatement>
<lrml:Reparation key="rep1-tblock1">
<lrml:appliesPenalty keyref="#penalty1-tblock1"/>
<lrml:toPrescriptiveStatement keyref="#ps1"/>
</lrml:Reparation>
</lrml:ReparationStatement>

最后，处罚以下面的方式建模，用以表示制裁的区间：

<lrml:PenaltyStatement key="penalty1-tblock1">
<lrml:Obligation key="penalty1-tblock1-obl1">
<ruleml:slot>
<lrml:Bearer iri="deovo:oblBearer"/>
<ruleml:Var>Y</ruleml:Var>
</ruleml:slot>
<ruleml:slot>
<lrml:AuxiliaryParty
iri="deovo:auxParty"/>
<ruleml:Var>X</ruleml:Var>
</ruleml:slot>
<ruleml:Atom key=":penalty1-tblock1-obl1-axm1">

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 67 页，共 92 页

===== [原文第 68 页] =====

<ruleml:Rel
iri="lovo:payStatutoryDamages"/>
<ruleml:slot>
<ruleml:Ind iri="lovo:payMin"/>
<ruleml:Ind>$250</ruleml:Ind>
</ruleml:slot>
<ruleml:slot>
<ruleml:Ind iri="lovo:payMax"/>
<ruleml:Ind>$10,000</ruleml:Ind>
</ruleml:slot>
</ruleml:Atom>
</lrml:Obligation>
</lrml:PenaltyStatement>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 68 页，共 92 页

===== [原文第 69 页] =====

7 一致性

#1 一个 XML 文件，若是一个根为 <lrml:LegalRuleML> 的良构 XML 文件，且相对于至少一个 LegalRuleML XML 模式有效，则它作为 LegalRuleML-XML 文件与 LegalRuleML 规范相符合：

1. 作为基本方言 XML 文件，它必须（MUST）相对于紧凑序列化基本方言的 LegalRuleML XSD 模式（xsd-schema/basic/lrml-basic.xsd）有效。
2. 作为紧凑 XML 文件
2.1. 该紧凑 XML 文件必须（MUST）相对于紧凑序列化的 LegalRuleML XSD 模式（xsd-schema/compact/lrml-compact.xsd）有效，或
2.2. 该紧凑 XML 文件必须（MUST）相对于紧凑序列化的 LegalRuleML RelaxNG 模式（relaxng/lrml-compact.rnc）有效，或
2.3. 该紧凑 XML 文件必须（MUST）相对于两个模式（xsd-schema/compact/lrml-compact.xsd 与 relaxng/lrml-compact.rnc）均有效。
3. 作为规范化 XML 文件
3.1. 该规范化 XML 文件必须（MUST）相对于规范化序列化的 LegalRuleML XSD 模式（xsd-schema/normal/lrml-normal.xsd）有效，或
3.2. 该规范化 XML 文件必须（MUST）相对于规范化序列化的 LegalRuleML RelaxNG 模式（relaxng/lrml-normal.rnc）有效，或
3.3. 该规范化 XML 文件必须（MUST）相对于两个模式（xsd-schema/normal/lrml-normal.xsd 与 relaxng/lrml-normal.rnc）均有效。

#2 以下针对 LegalRuleML-XML 文件的合规性条件既不由 Relax NG 也不由 XSD 模式强制执行：

1. 本节之下的每项一致性断言，必须（MUST）在原始文档与应用前缀映射之后的修改文档上都成立。
2. RuleML 收集边，即那些带 @index 属性的边，其 @index 的取值必须（MUST）与它们在兄弟收集边节点集中的位置一致。
3. 作为属性值出现的 IRI，无论最初以 IRI 还是以 CURIE 表达，都要求（REQUIRED）完全符合 [RFC 3987]。就 CURIE 而言，本限制适用于按前缀展开为 IRI 之后。
4. 在任一 LegalRuleML 文档中，LegalRuleML 与 RuleML 元素上 @key 的每次出现，其取值（删除 RuleML 元素上 @key 值的前导冒号之后）必须（MUST）在该文档内唯一。
5. 在 LegalRuleML RDF 抽象语法表示中，其属性对应于具体语法中可跳过边的那些三元组，不得（MUST NOT）以 @rdf:id 进行具体化。

#3. RDF 图必须（MUST）被这样一个图 RDFS-蕴涵 [1]：该图是把规范性……XSLT 应用于规范性 LegalRuleML XSLT（xslt/lrml-rdf/triplifyMerger-ids.xsl）、再应用于作为该 LegalRuleML 文档之 manifested 实例的某个 LegalRuleML-XML 文件所将得到的图。（译注：本条原文表述即含省略号与语病，此处按原文直译。）

#4 一个实现若能处理分别满足条件 #1.1 或 #1.2 或 #1.3 以及 #2 的基本方言或规范化或紧凑 LegalRuleML-XML 文件，并可选地处理满足条件 #3 的 RDF 文件，则该实现与 LegalRuleML 规范相符合。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 69 页，共 92 页

===== [原文第 70 页] =====

8 参考书目

（译注：以下参考文献条目按翻译风格指南整体保留英文原文。）

1. Alchourrón, C.E., Bulygin, E.: Permission and permissive norms. In: Krawietz, W., Scheskey, H.,
Winkler, G., and Schramm, A. (eds.) Theorie der Normen. pp. 349–371. Duncker & Humblot, Berlin 1984.
2. Antoniou, G.: Defeasible logic with dynamic priorities. International Journal of Intelligent Systems.
19, 5, 463–472 (2004). {http://onlinelibrary.wiley.com/doi/10.1002/int.20008/full}
3. Antoniou, G., Billington, D., Governatori, G., Maher, M.J.: Representation Results for Defeasible
Logic. ACM Transactions on Computational Logic. 2, 2, 255–287 (2001).
{http://dx.doi.org/10.1145/371316.371517}
4. Athan, Tara, and Harold Boley. 2011. "Design and Implementation of Highly Modular Schemas for
XML: Customization of RuleML in Relax NG." In Rule - Based Modeling and Computing on the Semantic
Web, edited by Frank Olken, Monica Palmirani, and Davide Sottara, 7018:17–32. Lecture Notes in
Computer Science. Springer Berlin Heidelberg. {http://dx.doi.org/10.1007/978-3-642-24908-2_9}.
5. Athan, T., Governatori, G., Palmirani, M., Paschke, A., Wyner, A.Z.: Legal Interpretations in
LegalRuleML. In: Villata, S., Peroni, S., and Palmirani, M. (eds.) SW4LAW 2014. CEUR 1296. CEUR-
WS.org 2014. {http://ceur-ws.org/Vol-1296/paper2.pdf}
6. Bench-Capon, T.J.M. et al.: A history of AI and Law in 50 papers: 25 years of the international
conference on AI and Law. Artificial Intelligence and Law. 20, 3, 215–319 (2012).
{http://doi.org/10.1007/s10506-012-9131-x}
7. Bench-Capon, T.J.M., Coenen, F.P.: Isomorphism and Legal Knowledge Based Systems. Artificial
Intelligence and Law. 1, 1, 65–86 (1992). {http://doi.org/10.1007/BF00118479}
8. Benjamins, V.R., Casanovas, P., Breuker, J., Gangemi, A.: Law and the Semantic Web. an
Introduction in Law and the Semantic Web: Legal Ontologies, Methodologies, Legal Information Retrieval
and Applications. Springer (2005). {http://doi.org/10.1007/978-3-540-32253-5_1}
9. Berners-Lee, T.: Long Live the Web: A Call for Continued Open Standards and Neutrality.
Scientific American. 22 November, 1–6 (2010). {https://www.scientificamerican.com/article/long-live-the-
web/}
10. Boer, A., Winkels, R., Vitali, F.: MetaLex XML and the Legal Knowledge Interchange Format. In:
Casanovas, P., Sartor, G., Casellas, N., and Rubino, R. (eds.) Computable Models of the Law,
Languages, Dialogues, Games, Ontologies. LNCS 4884. pp. 21–41. Springer 2008.
{http://doi.org/10.1007/978-3-540-85569-9_2}
11. Breuker, J., Boer, A., Hoekstra, R., van den Berg, K.: Developing Content for LKIF: Ontologies and
Frameworks for Legal Reasoning. In: van Engers, T.M. (ed.) JURIX 2006. pp. 169–174. IOS Press 2006.
12. Dattolo, A., Di Iorio, A., Duca, S., Feliziani, A.A., Vitali, F.: Structural Patterns for Descriptive
Documents. In: Baresi, L., Fraternali, P., and Houben, G.-J. (eds.) ICWE 2007. LNCS 4607. pp. 421–426.
Springer 2007. {http://doi.org/10.1007/978-3-540-73597-7_35}
13. de Saussure, F.: Cours de Linguistique Générale. Payot (1916).
14. Dworkin, R.: The Model of Rules I. Taking Rights Seriously. Harvard University Presss 1977.
15. Francesconi, E., Montemagni, S., Peters, W., Tiscornia, D.: Semantic processing of legal texts:
Where the language of law meets the law of language. Springer (2010). {http://doi.org/10.1007/978-3-
642-12837-0}
16. Gordon, T.F.: Constructing Legal Arguments with Rules in the Legal Knowledge Interchange
Format (LKIF). In: Casanovas, P., Casellas, N., Rubino, R., and Sartor, G. (eds.) Computable Models of
the Law, Languages, Dialogues, Games, Ontologies. LNCS 4884. pp. 162–184. Springer 2008.
{http://doi.org/10.1007/978-3-540-85569-9_11}
17. Gordon, T.F.: The Pleadings Game; An Artificial Intelligence Model of Procedural Justice. Springer
(1995).
18. Gordon, T.F., Governatori, G., Rotolo, A.: Rules and Norms: Requirements for Rule Interchange
Languages in the Legal Domain. In: Governatori, G., Hall, J., and Paschke, A. (eds.) RuleML 2009. LNCS
58. pp. 282–296. Springer 2009. {http://doi.org/10.1007/978-3-642-04985-9_26}
19. Gordon, T.F., Prakken, H., Walton, D.N.: The Carneades model of argument and burden of proof.
Artificial Intelligence. 171, 875–896 (2007). {https://doi.org/10.1016/j.artint.2007.04.010}
20. Governatori, G.: Business Process Compliance: An Abstract Normative Framework. IT -
Information Technology. 55, 6, 231–238 (2013). {https://doi.org/10.1515/itit.2013.2003}
21. Governatori, G.: On the Relationship between Carneades and Defeasible Logic. In: van Engers,
T.M. (ed.) ICAIL 2011. ACM Press 2011.

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 70 页，共 92 页

===== [原文第 71 页] =====

22. Governatori, G.: Representing business contracts in RuleML. International Journal of Cooperative
Information Systems. 14, 2-3, 181–216 (2005). {http://dx.doi.org/10.1142/S0218843005001092}
23. Governatori, G.: Un modello formale per il ragionamento giuridico. University of Bologna (1997).
24. Governatori, G., Olivieri, F., Rotolo, A., Scannapieco, S.: Computing Strong and Weak
Permissions in Defeasible Logic. Journal of Philosophical Logic. 42, 6, 799–829 (2013).
{http://www.jstor.org/stable/42001261}
25. Governatori, G., Rotolo, A.: Logic of Violations: A Gentzen System for Reasoning with Contrary-
To-Duty Obligations. Australasian Journal of Logic. 4, 193–215 (2006).
{https://ojs.victoria.ac.nz/ajl/article/download/1780/1631}
26. Governatori, G., Rotolo, A., Sartor, G.: Temporalised Normative Positions in Defeasible Logic. In:
Sartor, G. (ed.) ICAIL 2005. 2. pp. 25–34. ACM Press 2005.
27. Hart, H.L.A.: The Concept of Law, 2nd ed. Clarendon Press (1994).
28. Herrestad, H., Krogh, C.: Obligations Directed from Bearers to Counterparts. In: McCarty, L.T.
(ed.) ICAIL 1995. pp. 210–218. ACM Press 1995.
29. Lappin, S. ed: The Handbook of Contemporary Semantic Theory. Blackwell Publishers (1997).
30. Lupo, C. et al.: General XML format(s) for legal sources - Estrella European Project IST-2004-
027655. (2007).
31. Nute, D.: Handbook of Logic in Artificial Intelligence and Logic Programming. 3. pp. 353–395.
Oxford University Press 1994.
32. Palmirani, M., Contissa, G., Rubino, R.: Fill the Gap in the Legal Knowledge Modelling. In:
Governatori, G., Hall, J., and Paschke, A. (eds.) RuleML 2009. LNCS 5858. pp. 305–314. Springer 2009.
{https://doi.org/10.1007/978-3-642-04985-9_28}
33. Prakken, H., Sartor, G.: A Dialectical Model of Assessing Conflicting Argument in Legal
Reasoning. Artificial Intelligence and Law. 4, 3-4, 331–368 (1996).
34. Prakken, H., Sartor, G.: Argument-Based Extended Logic Programming with Defeasible Priorities.
Journal of Applied Non-Classical Logics. 7, 1, (1997).
35. Raz, J.: Between authority and interpretation: on the theory of law and practical reason. Oxford
University Press (2009). {https://doi.org/10.1093/acprof:oso/9780199562688.001.0001}
36. Sartor, G.: Legal concepts as inferential nodes and ontological categories. Artificial Intelligence
and Law. 17, 3, 217–251 (2009). {https://doi.org/10.10071/s10506-009-9079-7}
37. Sartor, G.: Legal Reasoning: A Cognitive Approach to the Law. Springer (2005).
38. Scalia, A., Garner, B.A.: Reading Law: The Interpretation of Legal Texts. West (2012).
39. Searle, J.R.: The Construction of Social Reality. The Free Press (1996).
40. Stavropoulos, N.: Legal Interpretivism. In: Zalta, E.N. (ed.) The Stanford Encyclopedia of
Philosophy. {https://plato.stanford.edu/archives/sum2014/entries/law-interpretivist/} 2014.
41. Wright, von, G.H.: Norm and action: A logical inquiry. Routledge and Kegan Paul (1963).

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 71 页，共 92 页

===== [原文第 72 页] =====

附录 1——致谢

以下个人参与了本规范的制定，谨致谢忱。

参与者：
Tara Athan，个人
Harold Boley，RuleML, Inc.
Guido Governatori，联邦科学与工业研究组织（CSIRO）Data61
Monica Palmirani，博洛尼亚大学 CIRSFID
Adrian Paschke，RuleML, Inc.
Adam Wyner，阿伯丁大学

以下组织参与了本规范的制定，谨致谢忱。

组织：
RuleML Inc.，提供 Consumer RuleML 1.02 软件包。
NICTA，提供用于测试 LegalRuleML 的 SPINdle 引擎。NICTA 由澳大利亚政府通过通信部以及澳大利亚研究理事会通过 ICT 卓越中心计划资助。
"InnoProfile-Corporate Smart Content" 项目，为 LegalRuleML 在专利法中的应用提供概念验证。柏林自由大学 AG Corporate Semantic Web 小组的 "InnoProfile-Corporate Smart Content" 项目由德国联邦教育与研究部（BMBF）及 BMBF 面向新德国联邦州的创新倡议——"企业家区域"（Entrepreneurial Regions）资助。
由博洛尼亚大学 CIRSFID 创立的 LIME 开发组，提供与 Akoma Ntoso 联合测试 LegalRuleML 的 Web 编辑器与原型工具。

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 72 页，共 92 页

===== [原文第 73 页] =====

附件 A——RelaxNG 模式

以超链接指向该文件夹的 Zip 压缩包：
relaxng

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 73 页，共 92 页

===== [原文第 74 页] =====

附件 B——XML 模式

以超链接指向该文件夹的 Zip 压缩包：
xsd-schema
xsd-schema/basic
xsd-schema/compact
xsd-schema/datatypes
xsd-schema/normal

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 74 页，共 92 页
===== [原文第 75 页] =====

附件 C——RDFS 与 XSLT

以超链接指向该文件夹的 Zip 压缩包：
rdfs
xslt/lrml-rdf
xslt/lrml-xml

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 75 页，共 92 页

===== [原文第 76 页] =====

附件 D——元模型图（非规范性）

以超链接指向该文件夹的 Zip 压缩包：
diagrams

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 76 页，共 92 页

===== [原文第 77 页] =====

附件 E——示例（非规范性）

以超链接指向该文件夹的 Zip 压缩包：
examples/normalized
examples/compactified

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 77 页，共 92 页

===== [原文第 78 页] =====

附件 F——规范形示例片段（非规范性）

示例 1（规范形）（脚注 40：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatement>
<lrml:OverrideStatement>
<lrml:hasTemplate>
<lrml:Override over="#cs2" under="#cs1"/>
</lrml:hasTemplate>
</lrml:OverrideStatement>
</lrml:hasStatement>

示例 2（规范形）（脚注 41：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="ruleInfo1">
<lrml:appliesStrength
iri="http://www.w3.org/2001/XMLSchema#defeasible2"/>
<lrml:inScope keyref="#cs1"/>
</lrml:Context>
</lrml:hasContext>

示例 3（规范形）（脚注 42：examples/normalized/ex8-defeasible-normal.lrml）：

<ruleml:Rule key=":ruletemplate3" keyref=":ruletemplate2">
<lrml:hasStrength>
<lrml:Defeater key="str4"/>
</lrml:hasStrength>
</ruleml:Rule>

示例 4（规范形）（脚注 43：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements key="textblock2">
<lrml:hasStatement>
<lrml:PrescriptiveStatement key="ps1">
<lrml:hasTemplate>
<ruleml:Rule key="ex:key1">
<lrml:hasStrength>
<lrml:StrictStrength
key="str3" iri="http://www.w3.org/2001/XMLSchema#strict1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom
key=":atom1"></ruleml:Atom>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 78 页，共 92 页

===== [原文第 79 页] =====

</ruleml:if>
<ruleml:then>
<lrml:SuborderList></lrml:SuborderList>
</ruleml:then>
</ruleml:Rule>
</lrml:hasTemplate>
</lrml:PrescriptiveStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 5（规范形）（脚注 44：examples/normalized/ex8-defeasible-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements key="textblock2">
<lrml:hasStatement>
<lrml:ConstitutiveStatement key="ps1">
<lrml:hasTemplate>
<ruleml:Rule key="ruleml:key1">
<lrml:hasStrength>
<lrml:DefeasibleStrength
key="str1" iri="http://www.w3.org/2001/XMLSchema#defeasible1"/>
</lrml:hasStrength>
<ruleml:if>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
</ruleml:if>
<ruleml:then>
<ruleml:Atom key=":atom1">
</ruleml:Atom>
</ruleml:then>
</ruleml:Rule>
</lrml:hasTemplate>
</lrml:ConstitutiveStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 6（规范形）：

<lrml:Obligation
key="oblig1"
iri="ex:achievementObligation">
...
</lrml:Obligation>

示例 7（规范形）（脚注 45：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesModality
iri="ex:maintenanaceObligation"/>
<lrml:toTarget keyref="#obl101"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 79 页，共 92 页

===== [原文第 80 页] =====

</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 8（规范形）（脚注 46：examples/normalized/ex3-deontic-normal.lrml）：

<ruleml:formula index="1">
lrml:Obligation key="oblig1" iri="ex:obl1">
<ruleml:formula>
<ruleml:Atom/>
</ruleml:formula>
</lrml:Obligation>
</ruleml:formula>
<ruleml:formula index="1">
<lrml:Obligation key="oblig2" iri="ex:obl1">
<ruleml:slot>
<lrml:Bearer iri="ex:oblBearer"/>
<ruleml:Ind>Y</ruleml:Ind>
</ruleml:slot>
<ruleml:formula>
<ruleml:Atom key="ex:atom2">
<ruleml:op>
<ruleml:Rel iri="ex:rel2"/>
</ruleml:op>
<ruleml:arg index="1">
<ruleml:Ind>X</ruleml:Ind>
</ruleml:arg>
</ruleml:Atom>
</ruleml:formula>
</lrml:Obligation>
</ruleml:formula>

示例 9（规范形）（脚注 47：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements>
<lrml:hasStatement>
<lrml:PenaltyStatement key="pen1">
<lrml:hasTemplate>
<lrml:SuborderList> </lrml:SuborderList>
</lrml:hasTemplate>
</lrml:PenaltyStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 10（规范形）（脚注 48：examples/normalized/ex3-deontic-normal.lrml）：

<lrml:hasStatements>
<lrml:Statements>
<lrml:hasStatement>
<lrml:ReparationStatement key="reps1">
<lrml:hasTemplate>
<lrml:Reparation key="rep1">

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 80 页，共 92 页

===== [原文第 81 页] =====

<lrml:appliesPenalty
keyref="#pen1"/>
<lrml:toPrescriptiveStatement
keyref="#ps1"/>
</lrml:Reparation>
</lrml:hasTemplate>
</lrml:ReparationStatement>
</lrml:hasStatement>
</lrml:Statements>
</lrml:hasStatements>

示例 11（规范形）（脚注 49：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAlternatives>
<lrml:Alternatives key="alt1">
<lrml:fromLegalSources keyref="#ls5"/>
<lrml:hasAlternative keyref="#ps1"/>
<lrml:hasAlternative keyref="#cs2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

示例 12（规范形）（脚注 50：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="s1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAssociations>
<lrml:Associations key="s2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref3"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAlternatives>
<lrml:Alternatives key="alt1">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 81 页，共 92 页

===== [原文第 82 页] =====

示例 13（规范形）（脚注 51：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:Alternatives key="alt3">
<lrml:fromLegalSources keyref="#ref1"/>
<lrml:hasAlternative keyref="#ss1"/>
<lrml:hasAlternative keyref="#ss2"/>
</lrml:Alternatives>
<lrml:Statements key="ss1">
<lrml:ConstitutiveStatement keyref="#ps1"/>
<lrml:ConstitutiveStatement keyref="#ps2"/>
</lrml:Statements>
<lrml:Statements key="ss2">
<lrml:ConstitutiveStatement keyref="#ps3"/>
</lrml:Statements>

示例 14（规范形）（脚注 52：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="s1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAssociations>
<lrml:Associations key="s2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule2"/>
<lrml:toTarget keyref="#rule3"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasAlternatives>
<lrml:Alternatives key="alt4">
<lrml:hasAlternative keyref="#s1"/>
<lrml:hasAlternative keyref="#s2"/>
</lrml:Alternatives>
</lrml:hasAlternatives>

示例 15（规范形）（脚注 53：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasLegalReferences>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 82 页，共 92 页

===== [原文第 83 页] =====

<lrml:LegalReferences xmlns:appex="http://docs.oasis-
open.org/legalruleml/examples/approved/"
refType="http://example.legalruleml.org/lrml#LegalSource">
<lrml:hasLegalReference>
<lrml:LegalReference refersTo="ref1" refID="/au/2012-
05-30/C628:2012/eng@/main#sec2.2" refIDSystemName="AkomaNtoso3.0-2016-03"/>
</lrml:hasLegalReference>
<lrml:hasLegalReference>
<lrml:LegalReference refersTo="ref6"
refID="ECLI:country:court:year:number" refIDSystemName="European Case Law
Identifier" refIDSystemSource="OJ:C:2011:127:0001:0007:EN:PDF"/>
</lrml:hasLegalReference>
</lrml:LegalReferences>
</lrml:hasLegalReferences>

示例 16（规范形）（脚注 54：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasLegalSources>
<lrml:LegalSources>
<lrml:hasLegalSource>
<lrml:LegalSource key="ref2"
sameAs="http://www.law.cornell.edu/uscode/text/17/504#psection-1"/>
</lrml:hasLegalSource>
</lrml:LegalSources>
</lrml:hasLegalSources>

示例 17（规范形）（脚注 55：examples/normalized/ex2-references-normal.lrml）：

<lrml:hasSources>
<lrml:Sources>
<lrml:hasSource>
<lrml:Source key="ex-rule_1b"
sameAs="http://example.com/ex2.1.1-references-b#rule_1b"/>
</lrml:hasSource>
<lrml:hasSource>
<lrml:Source key="oasis-rule_1b"
sameAs="http://docs.oasis-open.org/legalruleml/examples/approved/ex2.1.1-
references-b#rule_1b"/>
</lrml:hasSource>
</lrml:Sources>
</lrml:hasSources>

示例 18（规范形）（脚注 56：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock2">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#rule2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 83 页，共 92 页
===== [原文第 84 页] =====

示例 19（规范形）（脚注 57：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock3">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:appliesSource keyref="#ref2"/>
<lrml:toTarget keyref="#rule1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 20（规范形）（脚注 58：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasAgents>
<lrml:Agents>
<lrml:hasAgent>
<lrml:Agent key="mp"
sameAs="http:example.org/agents#MonicaPalmirani">
<lrml:hasType
iri="http://example.org/types#Person"/>
</lrml:Agent>
</lrml:hasAgent>
<lrml:hasAgent>
<lrml:Agent key="ta"
sameAs="http://example.org/agents#TaraAthan"/>
</lrml:Agent>
</lrml:Agents>
</lrml:hasAgents>

示例 21（规范形）（脚注 59：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasFigures>
<lrml:Figures>
<lrml:hasMemberType iri="http://example.org/figure-
types#LegislativeFigure"/>
<lrml:hasFigure>
<lrml:Figure key="fs">
<lrml:hasFunction
iri="http://example.org/functions#Senator"/>
<lrml:hasActor keyref="#ta"/>
</lrml:Figure>
</lrml:hasFigure>
</lrml:Figures>
</lrml:hasFigures>

示例 22（规范形）（脚注 60：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasRoles>
<lrml:Roles>
<lrml:hasRole>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 84 页，共 92 页

===== [原文第 85 页] =====

<lrml:Role key="role1"
iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:filledBy keyref="#ta"/>
<lrml:forExpression keyref="#rule1a"/>
</lrml:Role>
</lrml:hasRole>
<lrml:hasRole>
<lrml:Role key="role2"
iri="http://example.org/roles#author">
<lrml:filledBy keyref="#mp"/>
<lrml:forExpression keyref="#atom2a"/>
<lrml:forExpression keyref="#atom2b"/>
</lrml:Role>
</lrml:hasRole>
</lrml:Roles>
</lrml:hasRoles>

示例 23（规范形）（脚注 61：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasJurisdictions>
<lrml:Jurisdictions>
<lrml:hasJurisdiction>
<lrml:Jurisdiction key="us"
sameAs="http://example.org/jurisdiction#unitedStatesOfAmerica"/>
</lrml:hasJurisdiction>
</lrml:Jurisdictions>
</lrml:hasJurisdictions>

示例 24（紧凑形）（脚注 62：examples/normalized /ex4-meta-normal.lrml）：

<lrml:hasJurisdictions>
<lrml:Jurisdictions>
<lrml:hasJurisdiction>
<lrml:Jurisdiction key="exd"
sameAs="http://example.org/jurisdiction#executiveDepartments"/>
</lrml:hasJurisdiction>
</lrml:Jurisdictions>
</lrml:hasJurisdictions>

示例 25（规范形）（脚注 63：examples/normalized/ex4-meta-normal.lrml）：

<lrml:hasAuthorities>
<lrml:Authorities>
<lrml:hasAuthority>
<lrml:Authority key="house"
sameAs="http://example.org/authority#house-of-representatives"/>
</lrml:hasAuthority>
</lrml:Authorities>
</lrml:hasAuthorities>

示例 26（规范形）（脚注 64：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasTimes>
<lrml:Times>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 85 页，共 92 页

===== [原文第 86 页] =====

<lrml:hasTime>
<ruleml:Time key=":t1">
<ruleml:arg index="1">
<ruleml:Data xsi:type="xs:dateTime">1978-
01-01T00:00:00</ruleml:Data>
</ruleml:arg>
</ruleml:Time>
</lrml:hasTime>
</lrml:Times>
</lrml:hasTimes>

示例 27（规范形）（脚注 65：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasTemporalCharacteristics>
<lrml:TemporalCharacteristics key="tblock1">
<lrml:hasTemporalCharacteristic>
<lrml:TemporalCharacteristic key="nev1">
<lrml:forStatus iri="http://docs.oasis-
open.org/legalruleml/ns/v1.0/vocab#Efficacious"/>
<lrml:hasStatusDevelopment
iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t1"/>
</lrml:TemporalCharacteristic>
</lrml:hasTemporalCharacteristic>
<lrml:hasTemporalCharacteristic>
<lrml:TemporalCharacteristic key="nev2">
<lrml:forStatus iri="http://docs.oasis-
open.org/legalruleml/ns/v1.0/vocab#InForce"/>
<lrml:hasStatusDevelopment
iri="http://docs.oasis-open.org/legalruleml/ns/v1.0/vocab#Starts"/>
<lrml:atTime keyref="#t2"/>
</lrml:TemporalCharacteristic>
</lrml:hasTemporalCharacteristic>
</lrml:TemporalCharacteristics>
</lrml:hasTemporalCharacteristics>

示例 28（紧凑形）（脚注 66：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations>
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesSource keyref="#ref1"/>
<lrml:toTarget keyref="#nev1"/>
<lrml:toTarget keyref="#nev2"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 29（规范形）（脚注 67：examples/normalized/ex6-temporal-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="ascs1">
<lrml:hasAssociation>
<lrml:Association>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 86 页，共 92 页

===== [原文第 87 页] =====

<lrml:appliesTemporalCharacteristics
keyref="#tblock1"/>
<lrml:toTarget keyref="#rule1"/>
<lrml:toTarget keyref="#atom1"/>
<lrml:toTarget keyref="#body1"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>
<lrml:hasContext>
<lrml:Context key="ruleContext1">
<lrml:appliesAssociations keyref="#ascs1"/>
<lrml:inScope keyref="#stmt1"/>
</lrml:Context>
</lrml:hasContext>

示例 30（规范形）（脚注 68：examples/normalized/ex9-alternatives-normal.lrml）：

<lrml:hasAssociations>
<lrml:Associations key="sourceBlock1">
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesTemporalCharacteristics
keyref="#tblock1"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps2"/>
</lrml:Association>
</lrml:hasAssociation>
<lrml:hasAssociation>
<lrml:Association>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:toTarget keyref="#ps1"/>
<lrml:toTarget keyref="#ps3"/>
</lrml:Association>
</lrml:hasAssociation>
</lrml:Associations>
</lrml:hasAssociations>

示例 31（规范形）（脚注 69：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesModality iri="/ontology/deontic/"/>

示例 32（规范形）（脚注 70：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesSource keyref="#sec504-clsc-pnt1"/>

示例 33（规范形）（脚注 71：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>

示例 34（规范形）（脚注 72：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesStrength iri="/ontology/defeasible"/>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 87 页，共 92 页

===== [原文第 88 页] =====

示例 35（规范形）（脚注 73：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesAuthority keyref="#congress"/>

示例 36（规范形）（脚注 74：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:appliesJurisdiction keyref="#us"/>

示例 37（规范形）（脚注 75：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="Context1">
<lrml:appliesSource keyref="#sec504-clsc-pnt1"/>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:appliesModality iri="/ontology/deontic/"/>
<lrml:appliesStrength iri="/ontology/defeasible"/>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#s1"/>
</lrml:Context>
</lrml:hasContext>

示例 38（规范形）（脚注 76：examples/normalized/ex12-USC_17_504_context-normal.lrml）：

<lrml:hasContext>
<lrml:Context key="ruleInfo4" hasCreationDate="#t1">
<lrml:appliesSource keyref="#sec504-clsc-pnt2"/>
<lrml:appliesTemporalCharacteristics keyref="#tblock1"/>
<lrml:appliesStrength iri="/ontology/defeater"/>
<lrml:appliesAuthority keyref="#congress"/>
<lrml:appliesJurisdiction keyref="#us"/>
<lrml:appliesAssociations keyref="#assoc1"/>
<lrml:appliesAlternatives keyref="#alt2"/>
<lrml:inScope keyref="#rule1"/>
<lrml:inScope keyref="#rule4"/>
</lrml:Context>
</lrml:hasContext>

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 88 页，共 92 页

===== [原文第 89 页] =====

附件 G——生成（非规范性）

本材料旨在提供从 relaxng 模式自动生成 xsd-schema 的工具。更多细节见 5.18 节"XSD 模式推导"。

generation

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 89 页，共 92 页

===== [原文第 90 页] =====

附录 2——修订历史

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [01] | [09 May 2014] | [Monica Palmirani] | [创建] |
| [02] | [1 July 2014] | [Monica Palmirani] | [纳入文本片段] |
| [03] | [17 July 2014] | [Monica Palmirani] | [纳入文本片段] |
| [04] | [05 August 2014] | [Monica Palmirani] | [更新第 4.2.1、4.2.3、4.2.4、4.2.5 节] |
| [05] | [12 August 2014] | [Tara Athan] | [更新第 5.2、5.3、5.4 节] |
| [06] | [2 October 2013] | [Guido Governatori] | [更新第 4.1、4.1.1 节，调换道义部分（4.1.2）与构成性/规定性部分（4.1.3）之间的顺序，更新新的 4.1.2] |
| [07] | [2 October 2013] | [Monica Palmirani] | [接受全部修订] |
| [08] | [2 October 2013] | [Monica Palmirani] | [接受全部修订。修订 4.2.6 与 4.2.7] |
| [09] | [7 January 2015] | [Guido Governatori] | [5.1 部分：法律规范建模] |
| [10] | [7 January 2015] | [Adam Wyner, Tara Athan] | [修订与评论] |
| [11] | [12 January 2015] | [Monica Palmirani] | [整合与编辑] |
| [12] | [12 January 2015] | [Guido Governatori] | [细化若干小节] |
| [13] | [12 January 2015] | [Guido Governatori, Adam Wyner, Tara Athan, Monica Palmirani] | [细化若干小节] |
| [14] | [09 March 2015] | [Guido Governatori, Adam Wyner, Tara Athan, Monica Palmirani] | [细化有关元数据的部分] |
| [15] | [2 July 2015] | Monica Palmirani | [纳入若干部分] |
| [16] | [9 July 2015] | Monica Palmirani, Tara Athan | [纳入若干部分] |
| [17] | [15 July 2015] | Adam Wyner | [细化] |
| [18] | [17 July 2015] | Monica Palmirani, Tara Athan | [纳入若干部分]] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 90 页，共 92 页

===== [原文第 91 页] =====

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [19] | [24 July 2015] | Monica Palmirani, Adam Wyner | [纳入若干部分并细化] |
| [20] | [26 August 2015] | All | [细化] |
| [21] | [3 Spet. 2015] | All | [细化] |
| [22] | [25 Sept 2015] | Guido Governatori, Tara Athan | [参考书目与 3.7 节] |
| [24] | [3 Nov. 2015] | Tara Athan | [第 5 章] |
| [25] | [3 Nov. 2015] | Tara Athan, Guido Governatori | [Suborderlist 定义与道义规定] |
| [26] | [3 Nov. 2015] | Tara Athan | [第 5 章修订] |
| [27] | [5 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [28] | [12 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [29] | [12 Jan. 2016] | Tara Athan | [第 5 章修订] |
| [30] | [21 Jan 2016] | Guido Governatori | [更新文中引用，清理若干排版问题，改正 <overrides> 上的笔误、代码片段与正文的不一致处] |
| [31] | [10 March 2016] | Monica Palmirani | [修订规范形与紧凑形的全部示例] |
| [32] | [4 April 2016] | Monica Palmirani | [修订规范形与紧凑形的全部示例] |
| [33] | [11 April 2016] | Adam Wyner | [修订] |
| [34] | [12 April 2016] | All | [共同修订正文] |
| [35] | [24 May 2016] | All | [共同修订正文] |
| [36] | [2 June 2016] | All | [共同修订正文] |
| [37] | [8 June 2016] | All | [共同修订正文] |
| [38] | [21 June 2016] | All | [共同修订正文] |
| [39] | [23 June 2016] | All | [Tara 修订 1.4 节与一致性段落] |
| [40] | [12 July 2016] | Guido Governatori | [对第 4 章（含）之前应用排版约定] |
| [41] | [19 August 2016] | Monica Palmirani | [对第 6 章（含）之前应用排版约定并作若干编辑性修改] |
| [42] | [20 August 2016] | Monica Palmirani | [一致性规则细化] |
| [43] | [21 September 2016] | Monica Palmirani, Guido Governatori | [一致性规则细化] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 91 页，共 92 页

===== [原文第 92 页] =====

| **修订版** | **日期** | **编辑** | **所作修改** |
|---|---|---|---|
| [44] | [5 October 2016] | Monica Palmirani, Guido Governatori, Tara Athan | [一致性规则细化] |
| [45] | [19 October 2016] | Monica Palmirani, Guido Governatori, Tara Athan | [一致性规则细化] |
| [46] | [26 October 2016] | Monica Palmirani | [插入 HTTP 链接，改正 <Overrides> 笔误，将参考文献插入正文] |
| [46] | [26 October 2016] | All | [编辑] |
| [47] | [28 October 2016] | Monica Palmirani | [材料文件夹、链接检查] |
| [48] | [24 April 2017] | All | [落实公开评审意见] |
| [49] | [10 March 2020] | All | [改正 5.11 与 5.16 节及相关 XML 模式中的若干笔误] |

legalruleml-core-spec-v1.0-os 2021 年 8 月 30 日
标准轨迹工作产品版权 © OASIS Open 2021。保留所有权利。第 92 页，共 92 页
