===== [原文第 57 页] =====

## 10 模型内容报告

预期受众：业务分析师及其他业务利益相关方

本条款从业务视角展示模型内容。模型内容以图和表两种形式呈现。读者无需熟悉 Web 本体语言（Web Ontology Language）或其他建模语言即可解读此处呈现的内容。但是，需要对模型内容有某种“集合论”解读方面的熟悉程度。

本条款针对每个本体各设一个子条款，这些子条款由该本体的 ODM 表示自动生成，其设计比原始 OWL 文件更便于人工阅读。

### 10.1 模块：实用工具（Utilities）

表 10.1 实用工具模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Utilities |
| sm:moduleAbbreviation | FIBO-FND-UTL |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 提供注释和面向业务的数据类型，供其他本体使用。这些本体不预期由业务利益相关方直接使用，而是用于定义由基础模块及其他 FIBO 本体中的语义建模人员使用的材料。 |

#### 10.1.1 本体：注释词汇表（Annotation Vocabulary）

该词汇表提供一组元数据注释，用于描述 FIBO 本体元素。这些注释扩展了 OMG 的《规范元数据建议规范》（Specification Metadata Recommendation）、都柏林核心元数据术语词汇表（Dublin Core Metadata Terms Vocabulary）以及 W3C 简单知识组织系统（SKOS）词汇表中所定义的属性，并已按 FIBO 规范开发过程加以定制。

注意，除本文给出的术语外，亦可使用都柏林核心（Dublin Core）和 SKOS 中原有的任何属性。但是，凡未在本本体或其任一导入本体中显式声明为 OWL 注释属性的都柏林核心术语，都必须在使用它们的本体中如此声明。

金融行业业务本体：基础，v1.2　49

===== [原文第 58 页] =====

[图] 原文第 58 页为整页插图（图题：图 10.1 —— 术语与定义注释），图见原文档

50　金融行业业务本体：基础，v1.2

===== [原文第 59 页] =====

[图] 原文第 59 页为整页插图（图题：图 10.2 —— 解释性注释），图见原文档

金融行业业务本体：基础，v1.2　51

===== [原文第 60 页] =====

[图] 原文第 60 页为整页插图（图题：图 10.3 —— 备选标签注释），图见原文档

52　金融行业业务本体：基础，v1.2

===== [原文第 61 页] =====

[图：图 10.4 —— 元素变更管理注释，图见原文档]

表 10.2 注释词汇表元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Annotation Vocabulary |
| sm:fileAbbreviation | fibo-fnd-utl-av |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/AnnotationVocabulary/ |

表 10.3 注释词汇表明细

注释属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| termOrigin（术语来源） | 定义：直接取得某给定术语的文档；该注释的值域可以是字符串（xsd:string 或 fibo-fnd-utl-bt:text）、URI（xsd:anyURI 或 fibo-fnd-utl-bt:uri）或 BibliographicCitation | 父属性：sm:directSource |

金融行业业务本体：基础，v1.2　53

===== [原文第 62 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| nameOrigin（名称来源） | 定义：提供记录经由 termOrigin 引用的原始术语名称的手段；该注释的值域可以是字符串（xsd:string 或 fibo-fnd-utl-bt:text）、URI（xsd:anyURI 或 fibo-fnd-utl-bt:uri）或 BibliographicCitation | 父属性：sm:directSource |
| definitionOrigin（定义来源） | 定义：直接取得某给定定义的文档；该注释的值域可以是字符串（xsd:string 或 fibo-fnd-utl-bt:text）、URI（xsd:anyURI 或 fibo-fnd-utl-bt:uri）或 BibliographicCitation | 父属性：sm:directSource |
| adaptedFrom（改编自） | 定义：某给定术语（或其定义）所改编自的文档；该注释的值域可以是字符串（xsd:string 或 fibo-fnd-utl-bt:text）、URI（xsd:anyURI 或 fibo-fnd-utl-bt:uri）或 BibliographicCitation | 父属性：sm:directSource |
| modifiedOn（修改于） | 定义：标识某本体正文中某模型元素发生变更的日期 | 父属性：terms:modified |
| modifiedBy（修改者） | 定义：标识负责对本本体正文中某模型元素进行变更的组织或人员 | 父属性：sm:contributor |
| abbreviation（缩写） | 定义：缩写是某一特定指称的短形式，可替代主表示使用。改编自：ISO 1087-1 Terminology work – Vocabulary | 父属性：core:altLabel |
| synonym（同义词） | 定义：同义词是可替代主表示的另一种指称。它是同一概念的指称。改编自：ISO 1087-1 Terminology work - Vocabulary | 父属性：core:altLabel |
| explanatoryNote（解释性注释） | 定义：就给定概念提供补充解释信息的注释 | 父属性：core:note |
| usageNote（用法注释） | 定义：就给定概念在 FIBO 语境下如何使用提供信息的注释 | 父属性：core:note |

#### 10.1.2 本体：面向业务的类型（Business Facing Types）

该本体提供面向业务的数据类型的高层定义，供其他 FIBO 本体元素使用。这些类型本质上是既有 RDF 数据类型的别名，提供它们的目的是能以非技术性名称向业务受众呈现数据类型属性，例如以“是”或“否”代替布尔值，以“文本”代替字符串。FIBO 本体中所有数据类型属性均以这些面向业务的类型表述，而非以底层的技术命名数据类型表述。

54　金融行业业务本体：基础，v1.2

===== [原文第 63 页] =====

[图：图 10.5 —— 通用业务类型，图见原文档]

如图 10.5 所示，为在 FIBO 其他定义中使用而定义了若干业务类型。提供这些类型是为了便于业务主题专家理解，使用通用语言而非技术性命名体系。注意，非负数通过一个数据类型限制 fibo-fnd-utl-bt-01 定义，可解读为：非负数声明为 xsd:decimal 类型，其取值必须大于或等于零。

金融行业业务本体：基础，v1.2　55

===== [原文第 64 页] =====

[图：图 10.6 —— 百分比定义，图见原文档]

图 10.6 描绘了两个数据类型的定义，可在其他 FIBO 定义中用于指定百分比值。它们包括：(1) 百分比，声明为 xsd:decimal（可为负）；(2) 受限百分比，须为 xsd:decimal，其取值在 fibo-fnd-utl-bt-02 中被限制为 0 到 1 之间。

[图：图 10.7 —— 基点定义，图见原文档]

图 10.7 将基点定义为 xsd:integer，其取值必须大于或等于零（fibo-fnd-utl-bt-03）。

56　金融行业业务本体：基础，v1.2

===== [原文第 65 页] =====

表 10.4 面向业务的类型本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Business Facing Types Ontology |
| sm:fileAbbreviation | fibo-fnd-utl-bt |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/BusinessFacingTypes/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.5 面向业务的类型定义

| **数据类型** | **定义** | **等价数据类型** | **概念类型** | **定义来源** |
|---|---|---|---|---|
| basisPoints | 基点是一个单位，等于一个百分点的百分之一，即万分之一，1/10000。 | fibo-fnd-utl-bt-03 | 数据类型 | |
| negativeWholeNumber | | negativeInteger | 数据类型 | |
| nonNegativeNumber | | fibo-fnd-utl-bt-01 | 数据类型 | |
| nonNegativeWholeNumber | | nonNegativeInteger | 数据类型 | |
| number | 数是用于计数、标注和度量的数学对象。 | decimal | 数据类型 | |
| percentageValue | 以小数表示的百分比值，或以 100 的分数表示的比率 | decimal | 数据类型 | |
| positiveWholeNumber | | positiveInteger | 数据类型 | |
| restrictedPercentageValue | 一种类型，定义以 0 到 1 之间的小数指定的百分比。5% 的百分比应表示为 0.05。最大值为 100%，即 1。 | fibo-fnd-utl-bt-02 | 数据类型 | |
| text | 一种普通顺序文件的内容，可作为文本材料读取，无需过多处理 | String | 数据类型 | |
| URI | 统一资源标识符（URI）是一串字符，用于标识某个名称或网络资源。 | anyURI | 数据类型 | |
| wholeNumber | | integer | 数据类型 | |
| yesOrNo | 具有两种状态的事物，在使用它的语境中解读为“是”和“否” | boolean | 数据类型 | |

金融行业业务本体：基础，v1.2　57

===== [原文第 66 页] =====

表 10.6 面向业务的类型明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Percentage（百分比） | 定义：以百分比数量表示的某物的比例 | |
| RestrictedPercentage（受限百分比） | 定义：以百分比数量表示的某物的比例，且不超过其所占那件事物的 100% | 父类：Percentage；属性限制：∀ hasPercentageValue.RestrictedPercentageValue（fibo-fnd-utl-bt-04） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasPercentageValue（有百分比值） | 定义：指示以百分比表达的值 | 定义域：Percentage；值域：PercentageValue |
| isPercentageOf（是……的百分比） | 定义：百分比所对应的那件事物，表示为 100 的分数，其中 100 代表该事物或数量的整体 | 定义域：Percentage |

#### 10.1.3 本体：分析（Analytics）

该本体提供数学抽象，供其他本体使用，包括公式的各基本组成、参数和取值等。

58　金融行业业务本体：基础，v1.2
===== [原文第 67 页] =====

[图：图 10.8 —— 测度与统计测度的定义，图见原文档]

图 10.8 提供了测度（measure）和统计测度（statistical measure）等概念的核心定义，供 FIBO 中大量特定领域概念进行扩展，包括但不限于利率和汇率等各种比率，以及指定指数和指标、市场估值相关概念、大宗商品、各金融工具业绩比较等等。

金融行业业务本体：基础，v1.2　59

===== [原文第 68 页] =====

[图：图 10.9 —— 表达式与公式，图见原文档]

图 10.9 给出了表达各种公式、计算及其他表达式所需概念的视图。与测度和统计测度的情形一样，这些属性在多个 FIBO 领域中需要用于扩展，以记录估值公式、利率计算、若干概念取值之间的比较等。

表 10.7 分析本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Analytics |
| sm:fileAbbreviation | fibo-fnd-utl-alx |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Utilities/Analytics/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/ |

表 10.8 分析明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CalculationFormula（计算公式） | 定义：将一个或多个输入变换为某事物的数量或数值的数学公式。改编自：http://www.oxforddictionaries.com/definition/english/calculation；改编自：https://en.wikipedia.org/wiki/Calculation | 父类：Formula |

60　金融行业业务本体：基础，v1.2

===== [原文第 69 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Constant（常量） | 定义：在公式或表达式中代表常量的符号 | 父类：Reference |
| Expression（表达式） | 定义：按适用规则构成的合式符号的有限组合 | 父类：Reference；属性限制：≥ 0 hasArgument.Constant（fibo-fnd-utl-alx-03）；属性限制：≥ 0 hasArgument.Variable（fibo-fnd-utl-alx-01） |
| Formula（公式） | 定义：以字母和符号表达的一般事实或规则；可由一个或多个表达式组成。改编自：http://www.merriam-webster.com/dictionary/formula | 父类：Reference；属性限制：∃ hasExpression.Expression（fibo-fnd-utl-alx-02） |
| Measure（测度） | 定义：某事物的数量或程度；通过测量确定的某事物的尺寸、容量或数量。改编自：http://www.merriam-webster.com/dictionary/measure | 父类：Reference |
| StatisticalMeasure（统计测度） | 定义：特定群体（研究域）中各统计单元的个体数量变量取值的汇总（均值、众数、总量、指数等）。定义来源：http://stats.oecd.org/glossary/detail.asp?ID=5068 | 父类：Measure |
| Variable（变量） | 定义：在公式或表达式中代表参数的符号 | 父类：Measure |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| forYear（针对年份） | 定义：一个谓词，指示统计测度适用的日历年份 | 定义域：StatisticalMeasure；值域：ExplicitDatePeriod |
| hasApplicableDatePeriod（有适用日期区间） | 定义：一个谓词，指示统计测度适用的日期区间 | 父属性：hasDatePeriod；定义域：StatisticalMeasure；值域：DatePeriod |
| hasArgument（有论元） | 定义：指示函数、公式或表达式的某个特定输入，亦称自变量 | 父属性：has；定义域：Reference；值域：Reference |
| hasExpression（有表达式） | 定义：指示一个数学或其他形式化表达式，它可以是公式的一部分 | 父属性：has；定义域：Reference；值域：Expression |
| hasFormula（有公式） | 定义：指示以符号表达信息的简洁方式，如数学公式或化学公式 | 父属性：has；值域：Formula |

金融行业业务本体：基础，v1.2　61

===== [原文第 70 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasOperand（有操作数） | 定义：指示某个数学论证、参数或其他类似概念的操作数 | 父属性：has；定义域：Reference；值域：Referent |
| isMeasureOf（是……的测度） | 定义：一个谓词，指示被测量的概念 | 父属性：appliesTo；定义域：Measure |
| hasApplicablePeriodEnd（有适用期末） | 定义：一个谓词，指示统计测度适用期间的结束 | 父属性：hasDateTimeValue；定义域：StatisticalMeasure；值域：dateTime |
| hasApplicablePeriodStart（有适用期初） | 定义：一个谓词，指示统计测度适用期间的开始 | 父属性：hasDateTimeValue；定义域：StatisticalMeasure；值域：dateTime |
| hasMeasurementDate（有测量日期） | 定义：一个谓词，指示进行测量的日期 | 父属性：hasDateValue；定义域：Measure；值域：dateValue |
| hasMeasurementPeriodInMonths（有以月计的测量期间） | 定义：一个谓词，指示测度适用的时间覆盖范围，以月表示 | 定义域：Measure；值域：integer |

62　金融行业业务本体：基础，v1.2

===== [原文第 71 页] =====

### 10.2 模块：关系（Relations）

表 10.9 关系模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Relations |
| sm:moduleAbbreviation | FIBO-FND-REL |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含一个定义大量可复用关系的本体。这些关系经使用、细化或限制，用于在其他 FIBO 本体中定义更具体概念之间的关系。其中一些关系是外部标准本体中定义的关系的替身。 |

（译注：本表元数据术语 sm:moduleN6me 在提取稿中带 OCR 讹误，应为 sm:moduleName。）

#### 10.2.1 本体：关系（Relations）

该本体定义一组通用关系，供其他 FIBO 本体元素使用。其中包括基础模块和业务实体模型跨领域复用所需的若干属性。

[图：图 10.10 —— 数据属性（文本类），图见原文档]

金融行业业务本体：基础，v1.2　63

===== [原文第 72 页] =====

[图：图 10.11 —— 数据属性（数值类），图见原文档]

[图：图 10.12 —— 单一关系，图见原文档]

64　金融行业业务本体：基础，v1.2

===== [原文第 73 页] =====

[图：图 10.13 —— 简单物理关系，图见原文档]

[图：图 10.14 —— 构造关系，图见原文档]

金融行业业务本体：基础，v1.2　65

===== [原文第 74 页] =====

[图：图 10.15 —— “有”（has）关系，图见原文档]

66　金融行业业务本体：基础，v1.2

===== [原文第 75 页] =====

[图：图 10.16 —— 指称与被指称对象概念及关系，图见原文档]

[图：图 10.17 —— 指派与任命，图见原文档]

金融行业业务本体：基础，v1.2　67

===== [原文第 76 页] =====

表 10.10 关系本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Relations Ontology |
| sm:fileAbbreviation | fibo-fnd-rel-rel |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Relations/Relations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

表 10.11 关系明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AutonomousAgent（自主代理） | 定义：AutonomousAgent 的代理（概念） | |
| Reference（指称） | 定义：指代（或代表）另一概念的概念。改编自：http://grammar.about.com/od/rs/g/referenceterm.htm | |
| Referent（被指称对象） | 定义：另一概念所代表或指代的概念。改编自：http://grammar.about.com/od/rs/g/referentterm.htm | |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| appliesTo（适用于） | 定义：指示与该概念密切相关或相关联的某事物的关系 | 父属性：refersTo；定义域：Reference |
| causes（导致） | 定义：一个事件（原因）与第二个事件（结果）之间的关系，其中第二个事件被理解为第一个事件的后果；亦即一组因素（原因）与某现象（结果）之间的关系 | 反向属性：isCausedBy |
| characterizes（刻画） | 定义：描述某事物的性质或品质 | 父属性：refersTo；定义域：Reference |
| classifies（分类） | 定义：按类排列；分配到某个类别。改编自：Merriam-Webster Dictionary | 父属性：refersTo；定义域：Reference；反向属性：isClassifiedBy |

68　金融行业业务本体：基础，v1.2
===== [原文第 77 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| comprises（包含） | 定义：包括，特别是在特定范围内包括；由……组成。用法注释：注意，某事物所包含的东西可以是被理解为可分离或不可分离的部分，因此该属性未被显式定义为传递属性。改编自：https://www.merriam-webster.com/dictionary/comprise | |
| confers（授予） | 定义：凭借某种权威给予或授予。解释性注释：该属性应解读为描述某种法律权力或义务、某种承诺或某种社会建构的授予，并且是某种社会建构（如协议或某种法律权威）的属性。这些本可描述该属性所属事物种类及其表述所用事物种类 的概念，不在本模型范围之内，故未予显示。改编自：Merriam-Webster Online Dictionary | 反向属性：isConferredBy |
| defines（定义） | 定义：确定或识别……的本质性质或意义，发现并阐明……的意义，固定或标定……的界限，划定边界 | 父属性：represents；定义域：Reference；反向属性：hasDefinition |
| denotes（指谓） | 定义：以独特的标题、术语或表达式表示或称呼 | 父属性：represents；定义域：Reference；反向属性：hasDenotation |
| designates（指定） | 定义：正式命名某事物或正式任命某人担任某职位。改编自：http://www.dictionarycentral.com/definition/designate.html | 定义域：AutonomousAgent |
| embodies（体现） | 定义：是……的表达，或使（某种想法、品质或情感）具有有形或可见的形式，使具体化且可感知。解释性注释：该属性应解读为具体事物与信息构造之并集的属性，并指称某抽象事物、或某中介事物、或二者，均属概念抽象的说明性本体。改编自：http://www.merriam-webster.com/dictionary/govern | |
| governs（治理） | 定义：占上风或对……具有决定性影响；行使权威。解释性注释：该属性应解读为社会建构（属说明性抽象本体）与法律人格之逻辑并集的属性，并指称“事物”。改编自：http://www.merriam-webster.com/dictionary/govern | 反向属性：isGovernedBy |
| has（有） | 定义：指示某人（或某物）拥有某事物，如特征、属性、特色、能力等。编辑注释：在 FIBO 中，此处的 has 定义明确排除所有权意义上的占有。改编自：Encarta Webster's Dictionary of the English Language (2004) | |
| hasAcquisitionDate（有取得日期） | 定义：将资产或其所有者/控制者/被控制者链接到取得日期 | 值域：xsd:dateTime |

金融行业业务本体：基础，v1.2　69

===== [原文第 78 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasAlias（有别名） | 定义：某个体或组织为人所知的任何其他名称。编辑注释：于主题专家评审时添加，以满足反洗钱（AML）要求 | 父属性：hasName；值域：text |
| hasCommonName（有俗名） | 定义：某事物被频繁指称的名称，不涉及任何正式用法或结构 | 父属性：hasName；值域：text |
| hasContext（有语境） | 定义：提供某事物被定义、表达或表示时所处的一个语境。解释性注释：该属性应解读为指称说明性上层本体中的某个语境（称作“中介事物”），该语境未包含在本模型中。该属性还应解读为某个依语境定义的事物（在说明性上层本体中称作“相对事物”）的属性 | 父属性：has |
| hasDefinition（有定义） | 定义：以某种文字形式给出与某事物相关联的意义 | 父属性：hasRepresentation；值域：Reference；反向属性：defines |
| hasDenotation（有指谓） | 定义：将某概念（或其他事物，但通常是概念）与该概念的表示或指谓联系起来 | 父属性：hasRepresentation；值域：Reference；反向属性：denotes |
| hasDesignation（有职务任命） | 定义：将个体或组织与某职位、角色或其他任命联系起来 | 定义域：AutonomousAgent |
| hasDispositionDate（有处置日期） | 定义：将某事物（如资产或其所有者/控制者/被控制者）链接到该事物被出售、转让、销毁等的日期 | 值域：xsd:dateTime |
| hasFormalName（有正式名称） | 定义：某事物在某种正式用途或语境下为人所知的名称，或以某种方式结构化、从而无论用法如何始终遵循相同格式的名称 | 父属性：hasName；值域：text |
| hasIdentity（有身份） | 定义：提供识别填充某一特定角色之事物的手段。解释性注释：该属性应解读为本体之外定义的某种“相对事物”的属性。该属性通常（但不限于）参照某个“独立事物”表述，但可采取其他形式，因此应视为以“事物”为目标 | 父属性：has |
| hasLegalName（有法定名称） | 定义：在法律往来中指称某人或组织所用的名称 | 父属性：hasFormalName；值域：text |

70　金融行业业务本体：基础，v1.2

===== [原文第 79 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasMember（有成员） | 定义：将某事物（通常是团体或组织）与被认定为其组成部分（成员）的某个离散事物联系起来。解释性注释：该属性应解读为团体与组织（未显示）之逻辑并集的属性 | 反向属性：isMemberOf |
| hasRepresentation（有表示） | 定义：将某概念与某个意在传达该概念含义的文字或其他符号联系起来，或与某种阐明该概念意义的文字形式联系起来 | 父属性：has；值域：Reference；反向属性：represents |
| hasUniqueIdentifier（有唯一标识符） | 定义：具有某种文本或数值信息，当与某种相关联的方案结合时，对该事物唯一，可用来将其与同类型或不同类型的其他事物区分开来。解释性注释：相对于某个给定（可能是隐含的）对象集合而言，唯一标识符（UID）是在用于这些对象和某一特定目的的所有标识符中保证唯一的任何标识符。这种唯一性需要并得益于与该标识符相关联的某个方案的存在 | 值域：text |
| holds（持有） | 定义：个体或组织与其拥有的事物之间的关系，或其对其行使某种所有权或控制权、或有权酌情按其认为合适的方式处置的事物 | 定义域：AutonomousAgent；反向属性：isHeldBy |
| involves（涉及） | 定义：（指情境或事件）将（某事物）作为必要部分或结果包括在内 | |
| isAppointedBy（被……任命） | 定义：指示将某人任命到某职位或位置的个体或团体 | 定义域：AutonomousAgent；值域：AutonomousAgent；反向属性：appoints |
| isCausedBy（由……导致） | 定义：一个事件（结果）与第二个事件（原因）之间的关系，其中第一个事件被理解为第二个事件的后果；亦即一组因素（原因）与某现象（结果）之间的关系 | 反向属性：causes |
| isClassifiedBy（被……分类） | 定义：指示用于对某事物进行分类的分类方案 | 值域：Reference；反向属性：classifies |
| isConferredBy（由……授予） | 定义：某权利或义务与授予（或赋予）该权利或义务的载体（如协议或合同）之间的关系。解释性注释：该属性应解读为描述某种法律权力或义务、某种承诺或某种社会建构，作为某种社会建构（如协议）或某种法律权威的结果而被授予。这些本可描述该属性所属事物种类及其表述所用事物种类的概念，不在本模型范围之内，故未予显示 | 反向属性：confers |

金融行业业务本体：基础，v1.2　71

===== [原文第 80 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isConferredOn（被授予于） | 定义：被授予的事物所授予的对象 | 值域：AutonomousAgent |
| isControlledBy（由……控制） | 定义：受……影响、管理或指导 | 反向属性：controls |
| isGovernedBy（受……治理） | 定义：合同、协议、司法管辖或其他法律构造与对其进行规制或监督（治理）的法规、政策、程序或法律人格之间的关系。解释性注释：该属性应解读为某事物的属性，并指称社会建构（属说明性抽象本体）与法律人格的逻辑并集 | 反向属性：governs |
| isHeldBy（由……持有） | 定义：被某事物拥有并至少部分处于其控制之下、持有者可加以使用或对其采取行动的事物，不论所有权归属 | 值域：AutonomousAgent；反向属性：holds |
| isIncludedIn（被包括在） | 定义：将某事物与包含它的事物联系起来 | 反向属性：comprises |
| isIssuedBy（由……颁布） | 定义：标识负责传布、分发或发布某事物的机构或组织。改编自：http://www.thefreedictionary.com/issue | 值域：AutonomousAgent |
| isManagedBy（由……管理） | 定义：将某事物与在其事务指导中发挥某种作用的另一事物联系起来。解释性注释：该属性的目标或值域应解读为始终是某种“相对事物”，即在某个语境中定义的事物。通常这将是“角色中的参与方”。该属性无意用于将某事物与其由之管理的某个独立事物联系起来，而只与扮演该事物管理者角色的事物相联系 | 反向属性：manages |
| isMandatedBy（由……强制要求） | 定义：将某项职责、能力或行动与要求它的事物联系起来。解释性注释：该属性应解读为概念抽象说明性本体中定义的某种社会建构与另一种社会建构（如法律文书或协议）之间的关系。（译注：提取稿中本定义注释的“prooerty”为“property”之 OCR 讹误。） | 父属性：isConferredBy |
| isMemberOf（是……的成员） | 定义：单独或集体地归属于某个团体。解释性注释：该属性应解读为以团体与组织（未显示）的逻辑并集表述 | 反向属性：hasMember |
| isProvidedBy（由……提供） | 定义：由……使其可用。解释性注释：该属性的目标或值域应解读为始终是某种“相对事物”，即在某个语境中定义的事物。通常这将是“角色中的参与方”。该属性无意用于将某事物与其由之提供的某个独立事物联系起来，而只与扮演该事物提供者角色的事物相联系 | 反向属性：provides |
| isUsedBy（被……使用） | 定义：将某事物与有能力酌情使用或部署它的事物联系起来 | 反向属性：uses |

72　金融行业业务本体：基础，v1.2

===== [原文第 81 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| manages（管理） | 定义：将自主代理与其以某种方式指导的事物联系起来。解释性注释：该属性应解读为始终是某种“相对事物”（即在某个语境中定义的事物）的属性。通常这将是“角色中的参与方”。该属性无意用于将某个独立事物与其所管理的事物联系起来，而只能是扮演某事物管理者角色的事物的属性 | 反向属性：isManagedBy |
| provides（提供） | 定义：使某事物可用。解释性注释：该属性应解读为始终是某种“相对事物”（即在某个语境中定义的事物）的属性。通常这将是“角色中的参与方”。该属性无意用于将某个独立事物与其所提供的事物联系起来，而只能是扮演某事物提供者角色的事物的属性 | 反向属性：isProvidedBy |
| refersTo（指代） | 定义：某个指称与其所代表或指代的概念（即该指称的被指称对象）之间的关系 | 定义域：Reference |
| represents（表示） | 定义：将某个文字或其他符号或某组文字与某个概念联系起来，该概念具有该表示意在传达的含义或意义 | 父属性：refersTo；定义域：Reference；反向属性：hasRepresentation |
| uses（使用） | 定义：将某事物与其有能力以某种方式使用的另一事物联系起来 | 反向属性：isUsedBy |
| wasFormerlyKnownAs（曾名为） | 定义：某事物过去为人所知的名称 | 父属性：hasName；值域：text |
| appoints（任命） | 定义：为某人分派工作或角色，选择或指定某人填补某职位或位置，凭借权威或经双方同意而确定或设定。改编自：Free Online Dictionary | 父属性：designates；定义域：AutonomousAgent；值域：AutonomousAgent；反向属性：isAppointedBy |
| hasPart（有部分） | 定义：指示某事物的任何一部分，不论该部分本身与余部相连还是分离；认知上显著还是任意划定；自连通还是非连通；同质还是拼凑；物质还是非物质；有广延还是无广延；空间性还是时间性。解释性注释：该属性将某事物与构成其真正部分的任何事物联系起来。这不是可由可互换事物（如车轮）扮演的“部分”角色意义上的部分关系；该属性是将独立事物与其组成部分之一联系起来。改编自：斯坦福哲学百科全书（Stanford Encyclopedia of Philosophy），http://plato.stanford.edu/entries/mereology/ | 反向属性：isPartOf |

金融行业业务本体：基础，v1.2　73

===== [原文第 82 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isPartOf（是……的部分） | 定义：将某事物与它是其组件或部分的那件事物联系起来，不论该整体—部分关系如何呈现，即：与余部相连还是分离；认知上显著还是任意划定；自连通还是非连通；同质还是拼凑；物质还是非物质；有广延还是无广延；空间性还是时间性；最泛化的部分关系，自反、不对称且传递。解释性注释：该属性表示文献中亦称“真部分”（proper parthood）的关系，即事物拥有部分、部分又拥有部分以此类推的递归（传递）关系。这不同于“有部分”的另一层含义，后者指扮演特定部分角色（如左前轮）的物件。为免疑义，此处并非那种关系，该属性适用于独立事物与可构成其部分的其他独立事物之间。改编自：斯坦福哲学百科全书（Stanford Encyclopedia of Philosophy），http://plato.stanford.edu/entries/mereology/ | 反向属性：hasPart |
| controls（控制） | 定义：对……行使权威性或支配性的影响；指导。改编自：《美国传统英语词典》（The American Heritage(R) Dictionary of the English Language，第四版） | 反向属性：isControlledBy |

74　金融行业业务本体：基础，v1.2

===== [原文第 83 页] =====

### 10.3 模块：目标与目的（Goals and Objectives）

表 10.12 目标与目的模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Goals and Objectives |
| sm:moduleAbbreviation | FIBO-FND-GAO |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包括关于人或组织可追求的目标与目的的本体。目标构成组织定义的基础，而目的及相关概念是描述业务计划所必需的。 |

#### 10.3.1 本体：目标（Goals）

该本体定义目标（goal）概念，供其他 FIBO 本体元素使用。目标以一般性术语定义，构成组织的基本属性之一。

[图：图 10.18 —— 目标概念，图见原文档]

表 10.13 目标本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Goals Ontology |
| sm:fileAbbreviation | fibo-fnd-gao-gl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/ |

金融行业业务本体：基础，v1.2　75

===== [原文第 84 页] =====

| 元数据术语 | 取值 |
|---|---|
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Goals/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.14 目标明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Goal（目标） | 定义：目标是个人、组织或系统为达到期望状态而设想、规划或承诺实现的期望结果。解释性注释：许多人通过设定截止期限，力图在有限时间内达成目标。改编自：http://en.wikipedia.org/wiki/Goal | |

#### 10.3.2 本体：目的（Objectives）

该本体定义目的（objective）概念，供其他 FIBO 本体元素使用。目的的定义有别于目标：它们构成有时间限制且可度量的标的，某实体在追求其目标的过程中可力求达成这些标的。

[图：图 10.19 —— 目的概念，图见原文档]

表 10.15 目的本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Objectives Ontology |

76　金融行业业务本体：基础，v1.2

===== [原文第 85 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:fileAbbreviation | fibo-fnd-gao-obj |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Objectives/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Objectives/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.16 目的明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Objective（目的） | 定义：个人、组织或系统为达成其目标而力求取得的定量、可度量结果的陈述。解释性注释：它给出一个可达成、有时限且可度量的结果，用以界定战略，是个人、组织或系统为达成其目标而力求满足的结果。定义来源：Forrester Research | |

金融行业业务本体：基础，v1.2　77

===== [原文第 86 页] =====

### 10.4 模块：参与方（Parties）

表 10.17 参与方模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Parties |
| sm:moduleAbbreviation | FIBO-FND-PTY |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包括定义高度依赖语境的概念的本体，如角色中的参与方、扮演角色的代理等的含义。还涵盖各种独立角色本身。角色中的参与方与代理的定义提供了通用、可复用的模式，用于谈论在特定语境中执行角色的代理。例如，同一个人在航空语境中可以是飞行员，在家庭语境中可以是母亲。这些模式将在其他 FIBO 本体中细化，以定义发行方、交易对手、承销商等概念。 |

#### 10.4.1 本体：参与方（Parties）

该本体定义角色中的参与方这一高层概念，供其他 FIBO 本体元素使用。角色中的参与方概念描述的是专门依据其在某种正式合同性或交易性关系中所扮演的某个角色来定义的某实体。该本体包含一个或多个基本的角色中参与方概念。该本体还包含自主实体类型的一个或多个逻辑组合，这些自主实体可执行本本体中其他地方定义的某些参与方角色，如所有权角色。

78　金融行业业务本体：基础，v1.2
===== [原文第 87 页] =====

[图：图 10.20 —— 独立参与方，图见原文档]

[图：图 10.21 —— 角色中参与方的定义，图见原文档]

金融行业业务本体：基础，v1.2　79

===== [原文第 88 页] =====

[图：图 10.22 —— 组织成员，图见原文档]

表 10.18 参与方本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Parties Ontology |
| sm:fileAbbreviation | fibo-fnd-pty-pty |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Parties/Parties/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/ |

80　金融行业业务本体：基础，v1.2

===== [原文第 89 页] =====

表 10.19 参与方明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IndependentParty（独立参与方） | 定义：能够扮演任何业务参与方角色的任何个人或组织，如个人、公司、合伙企业、协会、股份公司、商业信托或非法人组织。改编自：www.ecfr.gov | 父类：(Person ∪ Organization)（fibo-fnd-pty-pty-05） |
| OrganizationMember（组织成员） | 定义：标识在某个组织中拥有成员角色的实体 | 父类：PartyInRole；属性限制：∃ isPlayedBy (∀ isMemberOf.Organization)（fibo-fnd-pty-pty-03、fibo-fnd-pty-pty-04） |
| PartyInRole（角色中的参与方） | 定义：一种相对概念，将独立参与方与其所处的特定角色联系起来，即其在其中扮演某种角色的身份——亦即为其一方。示例：示例包括组织成员、发行方、所有人、合伙企业中的合伙人、股东等。范围注释：角色中的参与方概念仅指在自然英语中会把某人称为“一方”（party）的那些语境，例如作为合同或交易的一方；它不涵盖在某种活动或过程中扮演某种角色的实体（那由另一个概念 Actor 涵盖）。一个不错的检验是，看定义为 PartyInRole 的相对事物能否被合理地描述为在某事物中“有一份”或“扮演一部分”。对应英语（而非数据建模）意义上的“Party”一词。改编自：OMG Property and Casualty Information Models，dtc/12-01-04，附录 A“数据模型术语与定义词汇表” | 父类：AgentInRole；属性限制：= 1 hasIdentity.IndependentParty（fibo-fnd-pty-pty-01）；属性限制：= 1 hasCommencementDate.Date（fibo-fnd-pty-pty-02） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCommencementDate（有生效日期） | 定义：参与方关系生效的日期 | 父属性：hasStartDate；定义域：PartyInRole；值域：Date |
| hasParty（有参与方） | 定义：标识与协议、合同、保单、法规或其他业务安排相关联的独立参与方 | 父属性：has；值域：IndependentParty |
| hasPartyInRole（有角色中的参与方） | 定义：标识在与特定协议、合同、保单、法规或其他业务关系相关联的特定角色中行事的参与方 | 父属性：has；值域：PartyInRole |
| isAPartyTo（是……的一方） | 定义：标识独立参与方所关联的协议、合同、保单、法规或其他业务交易 | 定义域：IndependentParty；属性公理：hasParty 的反向属性 |

#### 10.4.2 本体：角色（Roles）

该本体定义若干角色（role）的高层概念，供其他 FIBO 本体元素使用。这些概念包括某事物具有某种角色的基本属性，以及角色中的代理这一高层概念。

金融行业业务本体：基础，v1.2　81

===== [原文第 90 页] =====

角色中的代理概念为参与方角色（PartyRoles）本体中的角色中参与方概念提供基础，其表述为专门依据其在某个语境中所扮演的某个角色来定义的某实体。

[图：图 10.23 —— 角色定义，图见原文档]

表 10.20 角色本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Roles Ontology |
| sm:fileAbbreviation | fibo-fnd-pty-rl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Parties/Roles/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

82　金融行业业务本体：基础，v1.2

===== [原文第 91 页] =====

表 10.21 角色明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Role（角色） | 定义：角色是行动者在某个情境的语境中所概念化的一组相互关联的行为、权利、义务、信念和规范。 | |
| AgentInRole（角色中的代理） | 定义：角色中的代理是一种相对概念，将自主代理与其在给定情境语境中所扮演的角色联系起来。 | 父类：ThingInRole；属性限制：= 1 hasIdentity.AutonomousAgent（fibo-fnd-pty-rl-03） |
| ThingInRole（角色中的事物） | 定义：角色中的事物是一种相对概念，将某事物与其在给定情境语境中所扮演的角色联系起来。 | 属性限制：= 1 hasIdentity（fibo-fnd-pty-rl-01）；属性限制：= 1 hasRole.Role（fibo-fnd-pty-rl-02） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasRole（有角色） | 定义：提供将个人、组织、团体或其他实体与该实体在某种关系和语境中所扮演角色联系起来的手段 | 父属性：has；定义域：ThingInRole；值域：Role |
| isPlayedBy（由……扮演） | 定义：指示执行某角色的行动者（独立事物）。 | 父属性：hasIdentity；定义域：ThingInRole；反向属性：playsRole |
| playsRole（扮演角色） | 定义：指示某行动者（独立事物）所执行的角色。 | 值域：ThingInRole；反向属性：isPlayedBy |

金融行业业务本体：基础，v1.2　83

===== [原文第 92 页] =====

### 10.5 模块：编排（Arrangements）

表 10.22 编排模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Arrangements |
| sm:moduleAbbreviation | FIBO-FND-ARR |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含定义抽象概念、结构和模式的本体，如标识符与标识方案、指数与指数方案、代码与编码方案、分类策略以及量。 |

#### 10.5.1 本体：编排（Arrangements）

该本体定义抽象结构性概念，包括编排（arrangement）和集合（collection），供其他 FIBO 本体元素使用。这些抽象概念经进一步细化，以支持定义标识符、代码、量，以及组织和分类这些标识符与代码的各类模式。

[图：图 10.24 —— 编排概念，图见原文档]

表 10.23 编排本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Arrangements.rdf |
| sm:fileAbbreviation | fibo-fnd-arr-arr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/ |

84　金融行业业务本体：基础，v1.2

===== [原文第 93 页] =====

| 元数据术语 | 取值 |
|---|---|
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Arrangements/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.24 编排明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Arrangement（编排） | 定义：组织信息的一种结构或手段，如模式、编号体系、组织方案、测量体系、分类体系或用于组织信息的语言 | |
| Collection（集合） | 定义：对数目可变（可为零）、具有某种共同意义的事物的归组 | |
| StructuredCollection（结构化集合） | 定义：具有明确定义的结构或组织的集合 | 父类：Collection |

#### 10.5.2 本体：分类方案（Classification Schemes）

该本体定义表示分类方案的抽象概念，这些分类方案本身旨在允许将任意概念分类为层次结构（或偏序），供其他 FIBO 本体元素使用。

定义分类方案本体的主要元数据元素载于表 10.25。

表 10.25 分类方案本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | ClassificationSchemes.rdf |
| sm:fileAbbreviation | fibo-fnd-arr-cls |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/ClassificationSchemes/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Arrangements/ClassificationSchemes/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/ |

图 10.25 给出分类方案本体中所定义概念的概览。

金融行业业务本体：基础，v1.2　85

===== [原文第 94 页] =====

[图：图 10.25 —— 分类方案概念，图见原文档]

分类方案本体的详细内容载于表 10.26。

表 10.26 分类方案明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ClassificationScheme（分类方案） | 定义：将分类器（分类方案中的元素）分配给对象的系统，在某些情形下类似标识符；此类分类方案旨在允许将任意对象分类为层次结构（或偏序）。解释性注释：分类方案可以是分类体系、网络、本体或任何其他术语系统。分类也可以只是受控词汇表的属性词（或术语）列表。该列表可以取自某个分类体系的“叶层级”。改编自：ISO/IEC 11179-3 Information technology - Metadata registries (MDR) - Part 3: Registry metamodel and basic attributes，第三版，2013-02-15 | 父类：Arrangement；属性限制：∀ defines.Classifier（fibo-fnd-arr-cls-01） |
| Classifier（分类器） | 定义：在指定语境下，按照某种划定方案对某事物的标准化分类或界定。改编自：ISO/IEC 11179-3 Information technology - Metadata registries (MDR) - Part 3: Registry metamodel and basic attributes，第三版，2013-02-15 | 父类：Reference；属性限制：= 1 isMemberOf.ClassificationScheme（fibo-fnd-arr-cls-04）；属性限制：= 1 hasDefinition.ClassificationScheme（fibo-fnd-arr-cls-02）；限制：≥ 1 classifies（fibo-fnd-arr-cls-03） |

86　金融行业业务本体：基础，v1.2

===== [原文第 95 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IndustrySectorClassificationScheme（行业板块分类方案） | 定义：按行业板块将分类器分配给组织的系统。示例：示例包括北美行业分类系统（NAICS）及较早的标准化行业分类（SIC——后者至今仍被美国证券交易委员会（SEC）使用），二者由政府制定用于划分行业；还包括商业分类方案，如由摩根士丹利资本国际（MSCI）与标准普尔联合制定的全球行业标准分类（GICS），以及相互竞争的方案，包括由道琼斯和伦敦富时集团等维护的行业分类基准（ICB）系统。改编自：Barron's Dictionary of Business and Economics Terms，2012；参见：http://www.investopedia.com/terms/g/gics.asp | 父类：ClassificationScheme |
| IndustrySectorClassifier（行业板块分类器） | 定义：按行业对某个组织（或可能对代表在某给定组织中权益的证券）做出的标准化分类或界定，按照某种划定方案进行。改编自：Barron's Dictionary of Business and Economics Terms，2012 | 父类：Classifier |

#### 10.5.3 本体：代码（Codes）

该本体定义表示代码与编码方案的抽象概念，供其他 FIBO 本体元素使用。

金融行业业务本体：基础，v1.2　87

===== [原文第 96 页] =====

[图：图 10.26 —— 代码，图见原文档]

表 10.27 代码本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Codes |
| sm:fileAbbreviation | fibo-fnd-arr-cd |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/Codes/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/ |

表 10.28 代码明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CodeElement（代码元素） | 定义：一串字符，能够在指定语境内依预先确立的规则集识别其与之相关联的事物，即代码集 | 属性限制：= 1 denotes（fibo-fnd-arr-cd-01）；属性限制：= 1 isMemberOf.CodeSet（fibo-fnd-arr-cd-04） |

88　金融行业业务本体：基础，v1.2
===== [原文第 97 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CodeSet（代码集） | 有效符号的系统，这些符号替代指定的取值，例如字母、数字、符号和/或其组合 | 属性限制：∀ defines.CodeElement（fibo-fnd-arr-cd-02）；属性限制：∀ comprises.CodeElement（fibo-fnd-arr-cd-03） |

#### 10.5.4 本体：标识符与指数（IdentifiersAndIndices）

该本体定义表示标识符、标识方案、指数和指数方案的抽象概念，供其他 FIBO 本体元素使用。

[图：图 10.27 —— 指数与指数方案，图见原文档]

金融行业业务本体：基础，v1.2　89

===== [原文第 98 页] =====

[图：图 10.28 —— 标识符与标识方案，图见原文档]

表 10.29 标识符与指数本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | IdentifiersAndIndices.rdf |
| sm:fileAbbreviation | fibo-fnd-arr-id |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/IdentifiersAndIndices/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

90　金融行业业务本体：基础，v1.2

===== [原文第 99 页] =====

表 10.30 标识符与指数明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IdentificationScheme（标识方案） | 定义：将标识符分配给对象的系统。改编自：ISO/IEC 11179-3 Information technology - Metadata registries (MDR) - Part 3: Registry metamodel and basic attributes，第三版，2013-02-15 | 父类：Arrangement；属性限制：∀ defines.Identifier（fibo-fnd-arr-id-04） |
| Identifier（标识符） | 定义：一串字符，能够在指定语境内唯一地识别其与之相关联的事物 | 父类：Reference；属性限制：≥ 1 isMemberOf.IdentificationScheme（fibo-fnd-arr-id-03）；属性限制：= 1 identifies（fibo-fnd-arr-id-02）；属性限制：= 1 hasUniqueIdentifier.text（fibo-fnd-arr-id-01） |
| Index（指数） | 定义：一种间接捷径，衍生自更大体量的取值、数据、信息或知识并指向其中 | 父类：Arrangement；属性限制：= 1 isIndexTo（fibo-fnd-arr-id-05）；属性限制：= 1 isMemberOf.IndexingScheme（fibo-fnd-arr-id-06） |
| IndexingScheme（指数方案） | 定义：对取值、数据、信息或知识编制指数的系统 | 父类：Reference；属性限制：∀ Defines.Index（fibo-fnd-arr-id-07） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isIndexTo（是……的指数） | 定义：指数所指的对象 | 父属性：refersTo；定义域：Index |

#### 10.5.5 本体：文档（Documents）

该本体定义表示文档的抽象概念，供其他 FIBO 本体元素使用。

金融行业业务本体：基础，v1.2　91

===== [原文第 100 页] =====

[图：图 10.29 —— 文档概念，图见原文档]

表 10.31 文档本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Documents |
| sm:fileAbbreviation | fibo-fnd-arr-doc |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Documents/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/ |

表 10.32 文档明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Document（文档） | 定义：记录某事物的有形物，如录音或照片，或可用于提供证据或信息的书面材料。解释性注释：文档用于确立一个或若干事实，并可被信赖为其证明。改编自：https://en.oxforddictionaries.com/definition/document；改编自：http://www.businessdictionary.com/definition/document.html | |

92　金融行业业务本体：基础，v1.2

===== [原文第 101 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| LegalDocument（法律文档） | 定义：载有某事物原始、官方或法律形式的书面或印刷文件，可用于提供决定性证据或信息 | 父类：Document |
| Record（记录） | 定义：对已执行活动、已发生事件、已取得结果或所作陈述的记载及客观证据，无论其特征、媒体、物理形式或其记录或存储方式如何。示例：记录包括账册、协议、账簿、图纸、信函、磁/光盘、备忘录、缩微品等。解释性注释：记录由组织在例行业务往来中或为履行法律义务而创建或接收。改编自：http://www.businessdictionary.com/definition/record.html | 父类：Collection |
| ReferenceDocument（参考文档） | 定义：就某主题提供相关细节以供查阅的文档。改编自：ISO/IEC 11179-3 Information technology - Metadata registries (MDR) - Part 3: Registry metamodel and basic attributes，第三版，2013-02-15 | 父类：Document |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDateOfIssuance（有颁布日期） | 定义：将某事物（通常是协议、合同或文档）与其颁布日期相链接 | 父属性：hasDate；类型：FunctionalProperty；定义域：Document；值域：Date |
| hasExpirationDate（有到期日期） | 定义：将某事物（通常是协议、合同、文档或易腐物品）与到期日期相链接 | 父属性：hasDate；定义域：Document；值域：Date |

金融行业业务本体：基础，v1.2　93

===== [原文第 102 页] =====

### 10.6 模块：代理与人（Agents and People）

表 10.33 代理与人模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Agents and People |
| sm:moduleAbbreviation | FIBO-FND-AAP |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含与自主实体类型（即世界上能够决定自身行为的事物）相关的概念的本体。包括关于人的本体以及关于一般自主实体的本体。 |

#### 10.6.1 本体：代理（Agents）

该本体定义自主代理（autonomous agent）概念，供其他 FIBO 本体元素使用。按此处的定义，自主代理对应于软件及其他系统中通常所说的“代理”（agent）。它被定义为能够代表自身行事的任何实体，涵盖所有此类事物，包括人、动物、软件代理、组织及各种形式的法律人格，尽管并非所有这些概念都在 FIBO 中得到详尽阐述，因为并非全部与金融服务相关。

94　金融行业业务本体：基础，v1.2

===== [原文第 103 页] =====

[图：图 10.30 —— 代理概念，图见原文档]

表 10.34 代理本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Agents Ontology |
| sm:fileAbbreviation | fibo-fnd-aap-agt |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/AgentsAndPeople/Agents/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/ |

金融行业业务本体：基础，v1.2　95

===== [原文第 104 页] =====

表 10.35 代理明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AutonomousAgent（自主代理） | 定义：代理是能够适应环境并与环境交互的自主个体。 | 属性限制：≥ 0 isIdentifiedBy（fibo-fnd-aap-agt-01）；属性限制：≥ 0 hasName.text（fibo-fnd-aap-agt-02） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasName（有名称） | 定义：某事物借以为人所知的名称；可适用于任何事物 | 值域：text |
| identifies（识别） | 定义：某事物与为其提供唯一参照的事物之间的关系 | 反向属性：isIdentifiedBy |
| isIdentifiedBy（由……识别） | 定义：为某事物提供唯一标识符 | 反向属性：identifies |

#### 10.6.2 本体：人员（People）

该本体定义与人及人类相关术语的概念，供其他 FIBO 本体元素使用。此处定义的人（people）仅指自然人。该本体列出由人持有的若干基本属性，或少数几类特定类型的人（如未成年人或成年人）所特有的属性。确定收录哪些个人信息定义的主要用例是以下常见要素所需：(1) 开立银行账户；(2) 识别成熟投资者（sophisticated investor）；(3) 出于反洗钱目的确立外国账户所有权。

[图：图 10.31 —— 人的基本要素，图见原文档]

96　金融行业业务本体：基础，v1.2

===== [原文第 105 页] =====

[图：图 10.32 —— 人的类型，图见原文档]

[图：图 10.33 —— 人的姓名，图见原文档]

金融行业业务本体：基础，v1.2　97

===== [原文第 106 页] =====

[图：图 10.34 —— 人的识别基础，图见原文档]

98　金融行业业务本体：基础，v1.2
===== [原文第 107 页] =====

[图：图 10.35 —— 身份证件，图见原文档]

表 10.36 人员本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | People Ontology |
| sm:fileAbbreviation | fibo-fnd-aap-ppl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/AgentsAndPeople/People/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/ |

金融行业业务本体：基础，v1.2　99

===== [原文第 108 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

表 10.37 人员明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Adult（成年人） | 定义：已达到给定司法管辖区所定成年年龄的人。改编自：https://en.wikipedia.org/wiki/Adult | 父类：Person |
| BirthCertificate（出生证明） | 定义：证明出生情形的原始文档，或该出生登记的经核证副本或表征。解释性注释：出生证明是记录儿童出生的生命记录。视司法管辖区不同，出生记录可能包含也可能不包含诸如助产士或医生等对此事件的核实。改编自：https://en.wikipedia.org/wiki/Birth_certificate | 父类：IdentityDocument |
| DriversLicense（驾驶执照） | 定义：声明某人可以在公共道路上驾驶机动车辆（如摩托车、小汽车、卡车或公共汽车）的官方文档。改编自：https://en.wikipedia.org/wiki/Non-driver_identification_card | 父类：IdentityDocument |
| EmancipatedMinor（获准独立的未成年人） | 定义：获准在脱离父母或监护人管束的情况下，以自己名义或为自己的利益经营业务或从事任何其他职业的未成年人。解释性注释：该未成年人随后将拥有就该业务订立合同的完全合同行为能力。是否需要父母同意才能取得获准独立地位，视具体情况而定。某些情形下需要法院许可。各地规程因司法管辖区而异。改编自：https://en.wikipedia.org/wiki/Emancipated_minor | 父类：Minor |
| IdentityDocument（身份证件） | 定义：可用于核实个人身份各方面情况的任何法律文档。解释性注释：若以多为标准尺寸的小卡片形式签发，通常称为身份证（IC）。没有正式身份证件的国家可能要求非正式文档。在没有正式身份证件的情况下，许多国家可将驾驶执照用作身份证明的方法，尽管一些国家不接受以驾驶执照进行身份识别，通常是因为在这些国家驾驶执照作为文档不过期，可能陈旧且易于伪造。大多数国家接受护照作为身份识别的一种形式。大多数国家规定，外国公民若无所在国居留许可，须随时携带护照，偶尔可以是本国的国民身份 | 父类：LegalDocument |

100　金融行业业务本体：基础，v1.2

===== [原文第 109 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IdentityDocument（身份证件，续） | 证可供查验。改编自：https://en.wikipedia.org/wiki/Identification_card | 属性限制：= 1 hasDateOfIssuance.Date（fibo-fnd-aap-ppl-12）；属性限制：= 1 isIssuedBy.FormalOrganization（fibo-fnd-aap-ppl-09）；属性限制：= 1 verifiesPlaceOfBirth.string（fibo-fnd-aap-ppl-04）；属性限制：= 1 verifiesDateOfBirth.string（fibo-fnd-aap-ppl-19）；属性限制：≤ 1 verifiesAddress.PhysicalPlace（fibo-fnd-aap-ppl-16）；属性限制：= 1 hasExpirationDate.Date（fibo-fnd-aap-ppl-10）；属性限制：= 1 hasUniqueIdentifier（fibo-fnd-aap-ppl-11）；属性限制：∃ identifies.Person（fibo-fnd-aap-ppl-08） |
| IncapacitatedAdult（无行为能力的成年人） | 定义：在法律上被认定为不具有法律行为能力的成年人，通常缘于某种固有的身体或精神无能力，或因罹患某种暂时剥夺其该能力的疾病。解释性注释：个人可能存在妨碍其达到同龄人应有正常表现水平的固有身体状况，或其无法达到当前表现水平可能由罹患疾病引起。无论成因如何，若由此导致的状况使个人无法照顾自己，或可能采取违背自身利益的行为，则这些人因依赖性而处于弱势，需要国家保护其免受虐待或剥削之风险。因此，所订立的任何协议均可撤销，法院可宣告该人为受国家监护之人，并向指定的法定监护人授予代理权。改编自：https://en.wikipedia.org/wiki/Capacity_(law) | 父类：Adult；类公理：¬ LegallyCapablePerson |
| LegallyCapableAdult（有法律行为能力的成年人） | 定义：已达到给定司法管辖区所定成年年龄，且获准以自己名义或为自己的利益经营业务或从事任何其他职业的人 | 父类：Adult |
| LegallyCapablePerson（有法律行为能力的人） | 定义：获准以自己名义或为自己的利益经营业务或从事任何其他职业的人 | 类公理：≡ (EmancipatedMinor ∪ LegallyCapableAdult)（fibo-fnd-aap-ppl-18） |

金融行业业务本体：基础，v1.2　101

===== [原文第 110 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Minor（未成年人） | 定义：低于某个年龄（通常是给定司法管辖区所定成年年龄，该年龄在法律上划分童年与成年）的人。解释性注释：该年龄视司法管辖区和应用而定，但一般为 18 岁。改编自：https://en.wikipedia.org/wiki/Minor_(law) | 父类：Person |
| NationalIdentificationNumber（国家身份识别号） | 定义：出现在由国家或司法管辖区签发的身份证件上的编号或文本。解释性注释：国家身份识别号、国民身份号码或国民保险号被许多国家政府用来追踪其公民、永久居民和临时居民，以服务于工作、税收、政府福利、医疗保健及其他政府相关职能。该号码将出现在国家签发的身份证件上。此类系统的实施方式因国而异，但在大多数情形下，公民在出生时或达到法定年龄（通常为 18 岁）时被授予一个识别号。非公民可在入境时或在被授予临时或永久居留许可时获得此类号码。许多国家起初是名义上为单一目的签发此类号码，但随着时间推移，它们变成了事实上的国家身份识别号。例如，美国最初建立其社会保障号系统是作为发放社会保障福利的手段。然而，由于功能蔓延，该号码已被用于其他目的，以至于开立银行账户、获取信用卡或驾驶汽车等几乎必须持有该号码。改编自：http://en.wikipedia.org/wiki/National_identification_number | 父类：LegalDocument；属性限制：= 1 isIssuedBy.FormalOrganization（fibo-fnd-aap-ppl-14）；属性限制：= 1 hasUniqueIdentifier（fibo-fnd-aap-ppl-15）；属性限制：= 1 identifies.Person（fibo-fnd-aap-ppl-13） |
| Passport（护照） | 定义：由一国政府签发的文档，证明持有人的身份与国籍，用于国际旅行。解释性注释：所有标准化护照所载身份要素均包括关于持有人的信息，包括姓名、出生日期、性别和出生地。改编自：https://en.wikipedia.org/wiki/Passport | 父类：IdentityDocument |
| Person（人，自然人） | 定义：人；智人（homo sapiens）物种的任何成员。 | 父类：AutonomousAgent；属性限制：= 1 hasDateOfBirth.Date（fibo-fnd-aap-ppl-01）；属性限制：= 1 hasPlaceOfBirth.PhysicalLocation（fibo-fnd-aap-ppl-17）；属性限制：= 1 hasGender.text（fibo-fnd-aap-ppl-02）；属性限制：≥ 0 isIdentifiedBy.NationalIdentificationNumber（fibo-fnd-aap-ppl-07）；属性限制：≥ 0 isIdentifiedBy.IdentityDocument（fibo-fnd-aap-ppl-06）；属性限制：≥ 0 hasAddress.PhysicalAddress（fibo-fnd-aap-ppl-03）；属性限制：≥ 0 hasCitizenship.Country（fibo-fnd-aap-ppl-05） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCitizenship（有公民身份） | 定义：将人与其公民身份所属国联系起来 | 父属性：has；定义域：Person |

102　金融行业业务本体：基础，v1.2

===== [原文第 111 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCitizenship（有公民身份，续） | | 值域：Country |
| hasDateOfBirth（有出生日期） | 定义：将人与其出生日期联系起来 | 父属性：hasDate；类型：FunctionalProperty；定义域：Person；值域：Date |
| hasPlaceOfBirth（有出生地） | 定义：将人与其出生地联系起来 | 父属性：has；定义域：Person；值域：PhysicalLocation |
| verifiesAddress（核实地址） | 定义：核实身份证件中记录的某人地址 | 父属性：hasAddress；定义域：Person；值域：PhysicalAddress |
| hasFamilyName（有家族姓氏） | 定义：某人的父名或家族姓氏 | 父属性：hasPersonName；属性公理：≡ hasLastName；属性公理：≡ hasSurname；定义域：Person；值域：text |
| hasFirstName（有名字） | 定义：某人的教名或名字，即出生时为其选定的名称，或其随后由出生名称更改而来的名称 | 父属性：hasPersonName；属性公理：≡ hasGivenName；定义域：Person；值域：text |
| hasFullLegalName（有完整法定姓名） | 定义：某人在法律或合同性质的正式往来中使用的法律上完整的姓名 | 父属性：hasPersonName；定义域：Person；值域：text |
| hasGender（有性别） | 定义：将某个特定性别取值与某人联系起来 | 类型：FunctionalProperty；定义域：Person；值域：text |
| hasGivenName（有教名） | 定义：某人的教名或名字，即出生时为其选定的名称，或其随后由出生名称更改而来的名称 | 父属性：hasPersonName；定义域：Person；值域：text |
| hasLastName（有姓氏） | 定义：某人的父名或家族姓氏 | 父属性：hasPersonName；属性公理：≡ hasSurname；定义域：Person；值域：text |
| hasMaidenName（有婚前姓氏） | 定义：某人出生时所用的父名或家族姓氏，早于因婚姻而进行的任何改名 | 父属性：hasPersonName；定义域：Person；值域：text |
| hasMiddleNameOrInitial（有中间名或首字母） | | 父属性：hasPersonName |

金融行业业务本体：基础，v1.2　103

===== [原文第 112 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasMiddleNameOrInitial（有中间名或首字母，续） | | 定义域：Person；值域：text |
| hasPersonName（有人名） | 定义：将任何种类的姓名与某个个人联系起来 | 父属性：hasName；定义域：Person；值域：text |
| hasSurname（有姓） | 定义：某人的父名或家族姓氏 | 父属性：hasPersonName；定义域：Person；值域：text |
| verifiesDateOfBirth（核实出生日期） | 定义：核实该人的出生日期 | 定义域：IdentityDocument；值域：string |
| verifiesPlaceOfBirth（核实出生地） | 定义：核实该人的出生地 | 定义域：IdentityDocument；值域：string |

104　金融行业业务本体：基础，v1.2

===== [原文第 113 页] =====

### 10.7 模块：地点（Places）

表 10.38 地点模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Places |
| sm:moduleAbbreviation | FIBO-FND-PLC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包括定义与真实或虚拟地点及此类地点的地址相关概念的本体。注意，这些术语大多是既有或预期未来将在相应正式本体（如地球物理、地缘政治本体，以及 VCard 等物理标准中的地址组成部分）中发布的术语的代理。 |

#### 10.7.1 本体：位置（Locations）

该本体提供一个占位符，用于将地理方位导向的概念映射到相应标准。

金融行业业务本体：基础，v1.2　105

===== [原文第 114 页] =====

[图：图 10.36 —— 位置概念，图见原文档]

表 10.39 位置本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Locations Ontology |
| sm:fileAbbreviation | fibo-fnd-plc-loc |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Locations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.40 位置明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RealEstate（不动产） | 定义：土地及永久固定于其上的任何东西，包括建筑物、棚屋及附着于该结构的其他物件。解释性注释：尽管媒体常从居住生活的角度谈论“房地产市 | 父类：PhysicalLocation |

106　金融行业业务本体：基础，v1.2

===== [原文第 115 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RealEstate（不动产，续） | 场”，但不动产按用途可归为三大类，即住宅、商业和工业。不动产的例子包括未开发土地、独栋房屋、公寓、联排别墅、办公楼、零售店建筑和厂房。定义来源：http://www.investopedia.com/terms/r/realestate.asp | （同上） |
| PhysicalLocation（物理位置） | 定义：物理空间中的一个位置 | 父类：Location |
| Location（位置） | 定义：任何可定义为“……在哪里？”这类问题之答案的事物。范围注释：这包括城镇、城市、物理地址、建筑物等物理场所，也包括在线交易场所或金融市场等抽象场所。 | |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isLocatedAt（位于） | 定义：将某事物与某个位置或场所（可以是物理的或虚拟的）联系起来的属性 | 值域：Location |

#### 10.7.2 本体：国家（Countries）

该本体提供国家相关概念的极高层定义，本质上是一个占位符，用于将国家及国家内部概念映射到相应的区域标准或某个尚待定义的全球地址本体，供其他 FIBO 本体元素使用。其中收录了金融风险管理及其他应用用例所需的最少一组地缘政治和地球物理术语，且在这些概念的标准本体可用之前，这些都应视为相应标准本体的占位符。这些术语也可映射到 ISO 3166 等受控词汇表标准。

金融行业业务本体：基础，v1.2　107

===== [原文第 116 页] =====

[图：图 10.37 —— 国家概念，图见原文档]

表 10.41 国家本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Countries Ontology |
| sm:fileAbbreviation | fibo-fnd-plc-cty |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Countries/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |

表 10.42 国家明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| PopulatedPlace（聚居地） | 定义：有人居住或曾有人居住的社区，不指明其规模、人口或重要性 | 父类：PhysicalLocation |
| GeopoliticalEntity（地缘政治实体） | 定义：在地理与政治身份上兼具二者的任何国家、联邦省份、城市或其他行政单元 | 父类：PhysicalLocation |

108　金融行业业务本体：基础，v1.2

===== [原文第 117 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FederalState（联邦州） | 定义：一个自治的地缘政治单元，构成某个被认可为国家的更广泛地缘政治单元的一部分。解释性注释：这类实体有种种称谓——州、省或邦，拥有某种程度的自治，包括自身的法律体系和法院管辖权，但要向其所属的联邦让渡一定程度的主权。 | 父类：GeopoliticalEntity |
| FederalCapitalArea（联邦首都行政区） | 定义：作为联邦的国家的首都行政区，若该区域的物理区域不构成组成该联邦国家的任何州或省的一部分。 | 父类：GeopoliticalEntity |
| Country（国家） | 定义：被联合国认可为国家的自治地缘政治单元。 | 父类：GeopoliticalEntity |
| BusinessCenter（商务中心） | 定义：进行商务活动的市政区，尤其指被视为金融中心者。改编自：FpML Business Center 及相关代码，见 http://www.fpml.org/coding-scheme/business-center-7-14.xml | 父类：Municipality |
| Municipality（市政区） | 定义：具有法人地位且通常拥有自治权或管辖权的城市行政区划。解释性注释：市政区是一般性行政区划，有别于特定用途的专区。改编自：http://en.wikipedia.org/wiki/Municipality | 父类：GeopoliticalEntity |

#### 10.7.3 本体：地址（Addresses）

该本体提供地址的极高层定义，本质上是一个占位符，用于将地址映射到相应的区域标准或某个尚待定义的全球地址本体，供其他 FIBO 本体元素使用。其中收录了金融风险管理及其他应用用例所需的最少一组地址相关术语，且在这些概念可用时，这些都应视为相应全球地址标准的占位符。

金融行业业务本体：基础，v1.2　109
===== [原文第 118 页] =====

[图：图 10.38 —— 地址概念，图见原文档]

表 10.43 地址本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Addresses Ontology |
| sm:fileAbbreviation | fibo-fnd-plc-adr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Places/Addresses/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |

表 10.44 地址明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Address（地址） | 定义：指向某个可投递通信内容之位置的索引 | 父类：Index；属性限制：= 1 appliesTo.Location（fibo-fnd-plc-adr-04）；属性限制：= 1 hasDefinition.AddressingScheme（fibo-fnd-plc-adr-03） |

110　金融行业业务本体：基础，v1.2

===== [原文第 119 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AddressingScheme（编址方案） | 定义：将地址分配给对象的系统 | 父类：IndexingScheme；属性限制：∀ defines.Address（fibo-fnd-plc-adr-01） |
| PostCodeArea（邮政编码区） | 定义：由某个邮政编码唯一标识的物理区域 | 父类：PhysicalLocation |
| PostalAddress（邮政地址） | 定义：可为任何种类组织或个人寻址投递邮政通信的物理地址 | 父类：PhysicalAddress |
| PhysicalAddress（物理地址） | 定义：可为任何种类组织或个人寻址投递通信、送达文书或找到代表的物理地址。范围注释：地址是以基本固定的格式呈现的一组信息，用于描述某建筑物、公寓、其他构筑物或某地块的位置，通常以政治边界和街道名称作为参照，辅以门牌号或公寓号等其他标识符。有些地址还包含辅助邮件与包裹分拣投递的特殊代码，如 ZIP 代码或邮政编码。（维基百科） | 父类：Address；属性限制：= 1 appliesTo.PhysicalLocation（fibo-fnd-plc-adr-02） |
| VirtualAddress（虚拟地址） | 定义：标识某个虚拟（即非物理）位置的地址 | 父类：Address；类公理：¬ PhysicalAddress |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasAddress（有地址） | 定义：拥有某种使该实体可被定位、可被联系或可接收通信内容的手段 | 父属性：has；值域：Address |

#### 10.7.4 本体：设施（Facilities）

该本体提供脚手架，用于描述与设施（包括虚拟和物理设施）相关的概念，包括提供各种设施的物理场所。

金融行业业务本体：基础，v1.2　111

===== [原文第 120 页] =====

[图：图 10.39 —— 场所类型，图见原文档]

[图：图 10.40 —— 场所定义，图见原文档]

112　金融行业业务本体：基础，v1.2

===== [原文第 121 页] =====

[图：图 10.41 —— 设施概念，图见原文档]

表 10.45 设施本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Facilities |
| sm:fileAbbreviation | fibo-fnd-plc-fac |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Facilities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Facilities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/ |

金融行业业务本体：基础，v1.2　113

===== [原文第 122 页] =====

表 10.46 设施概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Facility（设施） | 定义：为服务某一特定目的、使某行动过程或操作更为便利、或提供某种能力或服务而建造、设计、设立或安装的事物。解释性注释：设施可以是具体的（如制造设施），也可以是抽象的。具体设施可以是永久性、半永久性或临时性构筑物，在给定场所提供一个或多个能力。单个场所可包含多个设施，而一个给定设施也可跨越多个场所。 | 父类：ThingInRole；属性限制：∃ provides.Capability（fibo-fnd-plc-fac-02）；属性限制：∀ isSituatedAt.Site（fibo-fnd-plc-fac-03） |
| Venue（场馆） | 定义：发生在某处的事物借以描述的场所，以在该处发生的活动或事件为语境。 | 父类：Site；属性限制：≥ 1 hasContext（fibo-fnd-plc-fac-04） |
| Capability（能力） | 定义：能力代表执行某类特定工作的才能，可涉及具备特定技能与知识的人员、知识产权、既定实践、运营设施、工具和设备。 | 属性限制：∃ involves.Facility（fibo-fnd-plc-fac-08） |
| PhysicalSite（物理场所） | 定义：物理场所是使某事物定位于其中的实际地点，该事物通常是构筑物或建筑物、考古发掘现场、飞机或航天器的着陆地点等。从生物学看，它也可以是伤口的位点、活性位点等。物理场所具有促成其所提供语境的某些特征，包括面积、形状、可达性，以及在地理场所情形下的地貌、土壤与地基条件、气候等。 | 父类：Site；属性限制：= 1 isLocatedAt.PhysicalLocation（fibo-fnd-plc-fac-01）；属性限制：= 1 hasIdentity.Address（fibo-fnd-plc-fac-07） |
| Site（场所） | 定义：场所是某事物定位于其中的地点、环境或语境。 | 父类：ThingInRole；属性限制：∃ isPlayedBy (∀ situates)（fibo-fnd-plc-fac-05、fibo-fnd-plc-fac-09）；属性限制：= 1 isLocatedAt.Location（fibo-fnd-plc-fac-06） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasLatitude（有纬度） | 定义：纬度值指示赤道与地球表面上其北侧或南侧各点之间的角距。 | 值域：string |
| hasLongitude（有经度） | 定义：经线（称作子午线）垂直于纬线延伸，且均穿过两极。经度值指示本初子午线与地球表面上其东侧或西侧各点之间的角距。 | 值域：string |
| isSituatedAt（坐落于） | 定义：指示某事物已被安置、定位或放置于某个场所，或处于某种环境、情境或语境之中 | 反向属性：situates |
| situates（使坐落） | 定义：指示某事物坐落于其中的地点、环境或语境 | 反向属性：isSituatedAt |

114　金融行业业务本体：基础，v1.2

===== [原文第 123 页] =====

#### 10.7.5 本体：虚拟地点（VirtualPlaces）

该本体提供脚手架，用于描述虚拟方位导向的概念。

[图：图 10.42 —— 虚拟地点，图见原文档]

表 10.47 虚拟地点本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | VirtualPlaces |
| sm:fileAbbreviation | fibo-fnd-plc-vrt |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Places/VirtualPlaces/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/VirtualPlaces/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

金融行业业务本体：基础，v1.2　115

===== [原文第 124 页] =====

表 10.48 虚拟地点概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NotionalPlace（名义场所） | 定义：以某种抽象描述或以一组通识概念（如“境内”、“欧元区”等）描述的场所。 | 父类：Location |
| VirtualLocation（虚拟位置） | 定义：没有物理位置的位置。 | 父类：Location |
| NetworkLocation（网络位置） | 定义：网络地址是电信网络中的一个位置，可由网络地址（某节点或接口的标识符）标识 | 父类：VirtualLocation；属性限制：= 1 isIdentifiedBy.Address（fibo-fnd-plc-vrt-01） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasURL（有 URL） | | 值域：URI |

116　金融行业业务本体：基础，v1.2
