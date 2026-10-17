===== [原文第 183 页] =====

### 10.13 模块：日期与时间（Dates and Times）

表 10.80 日期与时间模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Dates and Times |
| sm:moduleAbbreviation | fibo-fnd-dt |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干描述在金融服务中具有特定参照意义的日期与时间概念的本体。这些本体以可用于金融业务主题本体的形式，涵盖基础性的日期与时间概念，包括发生（occurrence）以及营业日之类的约定。营业日约定概念将在证券与衍生品的专用本体中，基于本模块中的本体作进一步扩展。 |

#### 10.13.1 本体：金融日期（FinancialDates）

该本体提供日期与日程概念的定义，供其他 FIBO 本体使用。

[图：图 10.75 —— 时间区间，图见原文档]

金融行业业务本体：基础，v1.2　175

===== [原文第 184 页] =====

时间区间被定义为时间轴的片段，以及从时间/空间连续统视角看的若干位置。本文在此引入时间区间概念，把它作为一种结构性概念，即历法期间、日期期间、时长和循环区间的父类。

[图：图 10.76 —— 历法期间与时间方向，图见原文档]

176　金融行业业务本体：基础，v1.2

===== [原文第 185 页] =====

[图：图 10.77 —— 日期定义，图见原文档]

金融行业业务本体：基础，v1.2　177

===== [原文第 186 页] =====

[图：图 10.78 —— 循环区间定义，图见原文档]

178　金融行业业务本体：基础，v1.2

===== [原文第 187 页] =====

[图：图 10.79 —— 日期时间与日期时间戳定义，图见原文档]

金融行业业务本体：基础，v1.2　179

===== [原文第 188 页] =====

[图：图 10.80 —— 日程定义，图见原文档]

180　金融行业业务本体：基础，v1.2

===== [原文第 189 页] =====

[图：图 10.81 —— 日期期间定义，图见原文档]

[图：图 10.82 —— 显式日期、期间与时长，图见原文档]

金融行业业务本体：基础，v1.2　181

===== [原文第 190 页] =====

[图：图 10.83 —— 时长定义，图见原文档]

表 10.81 金融日期本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | FinancialDates |
| sm:fileAbbreviation | fibo-fnd-dt-fd |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20174021101/DatesAndTimes/FinancialDates/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |

表 10.82 金融日期明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AdHocSchedule（临时日程） | 定义：由（包含）若干 AdHocScheduleEntry 组成的日程，其中每个条目指定一个日期 | 父类：Schedule |

182　金融行业业务本体：基础，v1.2
===== [原文第 191 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AdHocSchedule（临时日程，续） | 解释性注释：其他本体可按需扩展 AdHocSchedule 和/或 AdHocScheduleEntry，以便把该日期与某一事物关联起来。特别是，Occurrences 本体扩展 AdHocScheduleEntry，使每个条目关联一个发生种类（OccurrenceKind）。其意图是：该发生种类的某次发生（Occurrence）发生在相应的日期上。 | 属性限制：∃ comprises.AdHocScheduleEntry（fibo-fnd-dt-fd-18） |
| AdHocScheduleEntry（临时日程条目） | 定义：共同构成一个临时日程的多个临时日程条目中的一条，包含一个日期 | 属性限制：= 1 hasDate.Date（fibo-fnd-dt-fd-24） |
| AdHocScheduleEntry（临时日程条目，续） | 用法注释：其他本体可按需扩展 AdHocScheduleEntry。特别是，Occurrences 本体扩展 AdHocScheduleEntry，使其包含一个发生种类。其含义是：一个临时日程条目包含一个日期以及一个预定在该日期发生的事件；换言之，该发生种类的发生应当发生在该发生种类的日期上。用法注释：AdHocScheduleEntry 的 Date 可以是 ExplicitDate，也可以是任何种类的 CalculatedDate，例如：* OccurrenceBasedDate——一种本身由某次发生定义的日期（见 Occurrences 本体）* RelativeDate——相对另一日期的日期，如 T+3 * SpecifiedDate——由任意规则定义的日期 | （同上） |
| CalculatedDate（计算日期） | 定义：以某种方式已被计算或将被计算的日期。解释性注释：在日期尚未计算出来之前，CalculatedDate 的 'hasDateValue' 属性不会被设置。由于计算可能依赖于未来未必会发生的事件，'hasDateValue' 属性可能永远不会被设置。 | 父类：Date；类公理：¬ ExplicitDate |
| CalendarPeriod（历法期间） | 定义：一种枚举，指示 CalendarSpecifiedDate 是参照历法周、历法月、历法季度还是历法年来确定的。编辑注释：这些"历法××"（calendar xxx）术语旨在强调它们是历法上的期间，而不是时长。例如，历法年总是从 1 月 1 日开始，到 12 月 31 日结束。"历法年"一词并不等同于 1 年的时长（一段时间量），历法年也不能从一年中的任意一天开始。例如，历法年绝不会从 9 月 1 日开始。类似的要点适用于其他种类的历法期间，如"历法周""历法月"和"历法季度"。 | 父类：TimeInterval |
| CalendarSpecifiedInterval（历法规定区间） | 定义：一种循环区间，它被规定为某个历法期间（如某个历法月）的第 n 天，并带有一个时间方向（自该期间起始正向计，或自该期间末尾反向计）。第 n 天是序数，不是基数。'1' 表示该历法期间的第一天。示例：每个历法月的第 15 天。示例：每个季度的最后一天，规定为 RelativeDay 1，且 TimeDirection 设为 FromEnd。 | 父类：RecurrenceInterval；属性限制：= 1 hasCalendarPeriod.CalendarPeriod（fibo-fnd-dt-fd-14）；属性限制：= 1 hasTimeDirection.TimeDirection（fibo-fnd-dt-fd-15）；属性限制：= 1 hasOrdinalNumber.integer（fibo-fnd-dt-fd-16）；类公理：¬ ExplicitRecurrenceInterval |

金融行业业务本体：基础，v1.2　183

===== [原文第 192 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Date（日期） | 定义：某个历法上的一个历日。用法注释：日期可以有值也可以没有值，可以是显式的也可以是计算得到的。有值的日期，要么是在创建时以字面量形式显式设定的，要么是某种形式的计算日期。在一个日期实例中，'hasDateValue' 属性的存在既表明该日期已知，也给出该日期的值。没有值的日期是某种形式的计算日期，其实际日期（尚）未确定。 | 属性限制：≤ 1 hasDateValue.string（fibo-fnd-dt-fd-01） |
| DatePeriod（日期期间） | 定义：跨越一个或多个历日的时间跨度，由下列三个属性中的至少两个定义：(1) 起始日期，(2) 结束日期，(3) 日期期间（时长）；若缺失的属性多于一个，则该日期期间无效。用法注释：若 startDate 或 endDate 无值，则该日期期间未知。若日期期间未知，则时长应当省略或未知（无值）。 | 父类：TimeInterval；属性限制：≤ 1 hasStartDate.Date（fibo-fnd-dt-fd-06）；属性限制：≤ 1 hasEndDate.Date（fibo-fnd-dt-fd-07）；属性限制：≤ 1 hasDuration.Duration（fibo-fnd-dt-fd-08） |
| DateTime（日期时间） | 定义：日期与时间的组合，不含时区。用法注释：日期与时间的组合且不含时区时，使用 DateTime。日期、时间加时区的组合，使用 DateTimeStamp。用法注释：若该 DateTime（尚）未知，则省略 'hasDateTimeValue'。 | 属性限制：= 1 hasDateTimeValue.dateTime（fibo-fnd-dt-fd-09） |
| DateTimeStamp（日期时间戳、时间戳） | 定义：日期、时间与时区的组合。用法注释：当时间戳包含时区字段时，使用 DateTimeStamp。日期与时间的组合且不含时区时，使用 DateTime。用法注释：若该 DateTimeStamp（尚）未确定，则省略 'hasDateTimeStampValue'。 | 属性限制：= 1 hasDateTimeStampValue.dateTimeStamp（fibo-fnd-dt-fd-10） |
| Duration（时长） | 定义：具有某一特定长度的时间段。用法注释：若时长（尚）未知，则 'hasDurationValue' 属性缺失。 | 父类：TimeInterval；属性限制：≤ 1 hasDurationValue.string（fibo-fnd-dt-fd-11） |
| ExplicitDate（显式日期） | 定义：要求 'hasDateValue' 属性必须存在的日期。 | 父类：Date；属性限制：= 1 hasDateValue.string（fibo-fnd-dt-fd-05） |
| ExplicitDatePeriod（显式日期期间） | 定义：起始日期、结束日期和时长均为显式的日期期间。用法注释：与 DatePeriod 一样，{起始日期、结束日期、时长} 三者中任何一个都可以省略，因为缺失的属性可由其余两个推断出来。 | 父类：DatePeriod；属性限制：≤ 1 hasEndDate.ExplicitDate（fibo-fnd-dt-fd-25）；属性限制：≤ 1 hasStartDate.ExplicitDate（fibo-fnd-dt-fd-27） |

184　金融行业业务本体：基础，v1.2

===== [原文第 193 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ExplicitDatePeriod（显式日期期间，续） | | 属性限制：≤ 1 hasDuration.ExplicitDuration（fibo-fnd-dt-fd-26） |
| ExplicitDuration（显式时长） | 定义：必须设置 'hasDurationValue' 属性的时长。解释性注释：该类用于时长在创建时即保证已知的场合。 | 父类：Duration；属性限制：= 1 hasDurationValue.string（fibo-fnd-dt-fd-12） |
| ExplicitRecurrenceInterval（显式循环区间） | 定义：经由显式时长定义的循环区间。 | 父类：RecurrenceInterval；属性限制：= 1 hasDurationValue.string（fibo-fnd-dt-fd-13） |
| RecurrenceInterval（循环区间、频率） | 定义：在常规日程的各元素之间保持一致的时间区间。 | 父类：TimeInterval |
| RegularSchedule（常规日程） | 定义：其时间区间规律性重复的日程。编辑注释：BusinessDates 本体用一个可选的 BusinessDayAdjustment 扩展 'RegularSchedule'，后者规定当某个预定日期落在周末或节假日时应当如何处理。解释性注释：常规日程是被定义为一组日期的日程，这组日期自循环起始日期开始，并按每个循环区间重复出现。该集合的大小由一个计数定义。与常规日程关联的"起始日程残段"（initial ScheduleStub）标识在循环起始日期之前适用的任何特殊处理。类似地，"结束日程残段"（final ScheduleStub）标识循环结束时的任何特殊处理。例如，按每个历法月到期偿还的抵押贷款，可能在第一个历法月之前有一笔首期还款，或在最后一笔月供之后有一笔末期还款。示例：某公司债券自 2015 年第一天起付息 10 年。利息在每 6 个月期间期满后 15 天到期支付：即 7 月 15 日和 1 月 16 日。该付息日程是一个 RegularSchedule，具有以下属性：* comprises：标识利息支付明细 * 整体 DatePeriod：起始日期为 '2015-01-01'，结束日期为 '2025-01-15'，时长为 'P10Y15D' * hasCount 为 20（10 年内每年 2 次支付）* hasRecurrenceInterval 为 'P6M' * hasRecurrenceStartDate 为 '2015-01-15'。示例：一笔 30 年期抵押贷款自 2015 年 7 月起每月 10 日按月偿付。该抵押贷款于 2015 年 6 月 15 日发放，因此首期还款涵盖 6 月 15 日—6 月 30 日期间，末期还款涵盖 2045 年 6 月 1 日—14 日期间。该还款日程是一个具有以下属性的 RegularSchedule：* comprises：常规付款发生种类（含付款明细）（见 Occurrences 本体的 'comprises' 属性）* hasInitialStub：2015 年 6 月 15—30 日，用于首期付款 * hasFinalStub：2045 年 6 月 1—14 日，用于末期付款 | 父类：Schedule；属性限制：≤ 1 hasInitialStub.ScheduleStub（fibo-fnd-dt-fd-19）；属性限制：≤ 1 hasFinalStub.ScheduleStub（fibo-fnd-dt-fd-20）；属性限制：= 1 hasRecurrenceInterval.RecurrenceInterval（fibo-fnd-dt-fd-21）；属性限制：= 1 hasRecurrenceStartDate.Date（fibo-fnd-dt-fd-22）；属性限制：= 1 hasCount.positiveInteger（fibo-fnd-dt-fd-23） |

金融行业业务本体：基础，v1.2　185

===== [原文第 194 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RegularSchedule（常规日程，续） | * hasCount：358 * hasOverallPeriod：起始日期为 2015 年 6 月 15 日，时长 30 年 * hasRecurrenceInterval：规定每个历法月的第 10 天 * hasRecurrenceStartDate：2015 年 7 月 1 日。解释性注释：常规日程是被定义为一组日期的日程，这组日期自循环起始日期开始，并按每个循环区间重复出现。该集合的大小由一个计数定义。与常规日程关联的"起始日程残段"标识在循环起始日期之前适用的任何特殊处理。类似地，"结束日程残段"标识循环结束时的任何特殊处理。例如，按每个历法月到期偿还的抵押贷款，可能在第一个历法月之前有一笔首期还款，或在最后一笔月供之后有一笔末期还款。用法注释：其他本体可按需扩展 RegularSchedule。特别是，Occurrences 本体扩展 RegularSchedule，使其"包含"一个"发生种类"。其意图是：一个常规日程包含若干预定日期以及一个预定在每个这样的日期上发生的事件，换言之，该发生种类的发生应当发生在 RegularSchedule 定义的每个日期上。用法注释：循环起始日期可以是 ExplicitDate，也可以是任何种类的 CalculatedDate。因此，起始日期可以相对另一日期（如 T+3），或由某一发生种类的发生触发，等等。循环起始日期还可以相对于该日程整体 DatePeriod 的起始日期。 | （同上） |
| RelativeDate（相对日期） | 定义：在另一日期之前或之后某个时长的计算日期。解释性注释：当 'hasRelativeDuration' 属性为负时，RelativeDate 在 'isRelativeTo' 日期之前；否则 RelativeDate 在 'isRelativeTo' 日期之后。示例：结算日期定义为 T+3：交易日期之后 3 天。'hasRelativeDuration' 属性设为 '3D'。 | 父类：CalculatedDate；属性限制：= 1 hasRelativeDuration.string（fibo-fnd-dt-fd-02）；属性限制：= 1 isRelativeTo.Date（fibo-fnd-dt-fd-03）；类公理：¬ SpecifiedDate |
| Schedule（日程） | 定义：将要发生的事件或事物的集合，以及它们将发生的日期和/或时间。解释性注释：整体期间覆盖该日程的整个 DatePeriod，即从该日程最早的日期到最后日期。日程可以是临时的（本质上是一份日期与事件的清单，事件之间的时长并无一致性），可以是常规的（事件之间存在一致重复的区间），也可以是二者的组合。改编自：http://www.merriam-webster.com/dictionary/schedule | 父类：Collection；属性限制：= 1 hasOverallPeriod.DatePeriod（fibo-fnd-dt-fd-17） |
| ScheduleStub（日程残段） | 定义：日程循环部分开始之前或结束之后的日期期间，可关联到特定的发生种类。示例：一笔 30 年期抵押贷款按 RegularSchedule 规定在每月首日按月还款。若该抵押贷款并非从某个历法月的首日开始，则起始 ScheduleStub 规定截至下一个历法月首日之前那段 DatePeriod 的应还付款。类似地，结束 ScheduleStub 规定最后一个完整历法月结束之后那段 DatePeriod 的最后一笔应还付款。 | 父类：Collection；属性限制：= 1 hasDatePeriod.DatePeriod（fibo-fnd-dt-fd-28） |

186　金融行业业务本体：基础，v1.2

===== [原文第 195 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ScheduleStub（日程残段，续） | 编辑注释：Occurrences 本体扩展 ScheduleStub，使其"包含"一个发生种类。其含义是：一个日程残段包含一个日期期间以及一个预定在该日期期间内发生的事件；换言之，该发生种类的发生应当发生在该 ScheduleStub 的 DatePeriod 内。 | （同上） |
| SpecifiedDate（规定日期） | 定义：由某一规则定义的计算日期，该规则以字符串形式由 'hasDateSpecification' 属性承载。 | 父类：CalculatedDate；属性限制：= 1 hasDateSpecification.string（fibo-fnd-dt-fd-04） |
| TimeDirection（时间方向） | 定义：历法规定日期是从历法期间的起始还是末尾计算。 | |
| TimeInterval（时间区间） | 定义：时间轴的一个片段，时间中的一个位置。解释性注释：每个时间区间都有起点、终点和时长，即使并不已知。每个时间区间都是"有限的"，即时间轴的一个有界片段。时间区间的起点或终点可以通过参照为某一并不已知的时间区间而发生的事件来定义。解释性注释：时间区间可以是无界的，即其起点为太初（primordiality），或其终点为无尽（perpetuity），或二者兼有（永恒，eternity）。该词汇表假定无界时间区间存在并具有某种时长，但其时长未知。示例：亨利五世（Henry V）的生平。示例：格里高利历日期为 2001 年 9 月 11 日的那一天。改编自：http://www.omg.org/spec/DTV/ | 父类：Location |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCalendarPeriod（有历法期间） | 定义：用于计算 CalendarSpecifiedDate 的历法期间，如历法周、历法月、历法季度或历法年 | 父属性：has；值域：CalendarPeriod |
| hasCount（有计数） | 定义：指示一个集合中事物的数目，例如 RegularSchedule 中的条目数 | 父属性：hasNumericValue；值域：xsd:positiveInteger |
| hasDate（有日期） | 定义：标识一个特定日期 | 父属性：has；值域：Date |
| hasDatePeriod（有日期期间） | 定义：标识一个特定的时间期间，包括起始日期、结束日期和/或时长 | 父属性：has；值域：DatePeriod |
| hasDateSpecification（有日期规定） | 定义：规定如何计算某个 SpecifiedDate 的规则。编辑注释：该规则被建模为简单字符串，因为 OWL2 无法为此类规则的语义建模。 | 定义域：SpecifiedDate；值域：xsd:string |
| hasDateTime（有日期时间） | 定义：标识一个特定的日期与时刻，不包括时区 | 父属性：has；值域：DateTime |

金融行业业务本体：基础，v1.2　187

===== [原文第 196 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDateTime（有日期时间，续） | | 值域：DateTime |
| hasDateTimeStamp（有日期时间戳） | 定义：标识一个特定的日期与时刻，包括时区 | 父属性：has；值域：DateTimeStamp |
| hasDateTimeStampValue（有日期时间戳值） | 定义：规定一个实际的字面量（显式）日期和时间，包括时区 | 值域：xsd:dateTimeStamp |
| hasDateTimeValue（有日期时间值） | 定义：规定一个实际的字面量（显式）日期和时间 | 值域：xsd:dateTime |
| hasDateValue（有日期值） | 定义：规定一个实际的字面量（显式）日期，采用为 xsd:date 规定的格式（即 ISO 8601 格式）记录，不含时间或时区信息；其语义与 xsd:date 的语义完全相同。示例：2002-10-10 表示 2002 年 10 月 10 日。用法注释：为与 FPML 保持一致（参见 FPML Coding Schemes，2014 年 6 月 30 日，版本 1.56，第 2.1.1 节），年份必须（MUST）以 4 位数字表示，月份和日期必须（MUST）以 2 位数字表示，必要时以前导零补齐。不应（NOT）指定时间与时区。 | 值域：xsd:string |
| hasDuration（有时长） | 定义：某个日期期间或类似概念的时长，例如合同的期限（tenor）。用法注释：若 DatePeriod 的起始或结束 Date 是 CalculatedDate 或 ExplicitDate，则该时长可以省略或未知。 | 父属性：has；值域：Duration；类型：FunctionalProperty |
| hasDurationValue（有时长值） | 定义：规定一个字面量（显式）时长（时间量），采用为 xsd:duration 规定的格式（即 ISO 8601 格式）记录；其语义与 xsd:duration 的语义完全相同。用法注释：负时长用于表示在某一其他日期之前（而非之后）的相对日期。示例：PT5M 表示 5 分钟。示例：-P3D 表示负 3 天的时长。它与 OffsetDates 一起使用，以指定在某一其他日期之前（先前）3 天。示例：PT6S 表示 6 秒。示例：PT4H 表示 4 小时。示例：P2M 表示 2 个月。示例：P3D 表示 3 天。示例：P1Y2M3DT4H5M6S 表示 1 年 2 个月 3 天 4 小时 5 分钟 6 秒。示例：P1Y 表示 1 年。 | 定义域：Duration；值域：xsd:string |
| hasEndDate（有结束日期） | 定义：某个日程或日期期间的结束日期 | 父属性：hasDate；类型：FunctionalProperty |
| hasExplicitDate（有显式日期） | | 父属性：hasDate；值域：ExplicitDate；类型：FunctionalProperty |
| hasFinalStub（有结束残段） | 定义：标识常规日程末尾的任何特殊期间 | 父属性：hasStub |

188　金融行业业务本体：基础，v1.2

===== [原文第 197 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasInitialStub（有起始残段） | 定义：标识常规日程开头的任何特殊期间 | 父属性：hasStub |
| hasOrdinalNumber（有序数） | 定义：表示第 1、第 2、第 3 等的序数。解释性注释：负序数表示倒数第 1、倒数第 2 等。 | 值域：xsd:integer |
| hasOverallPeriod（有整体期间） | 定义：包含日程的全部日期，包括任何日程残段 | 父属性：hasDatePeriod；定义域：Schedule |
| hasRecurrenceInterval（有循环区间） | | 父属性：has；值域：RecurrenceInterval |
| hasRecurrenceStartDate（有循环起始日期） | 定义：RegularSchedule 第一次循环的起始日期 | 父属性：hasStartDate |
| hasRelativeDuration（有相对时长） | 定义：两个显式日期之间的时长，以 hasDurationValue 属性所述的形式规定。解释性注释：相对时长可以为负。 | 父属性：hasDurationValue；值域：xsd:string |
| hasSchedule（有日程） | 定义：指示某事物的日程 | 父属性：has；值域：Schedule |
| hasStartDate（有起始日期） | 定义：某事物的起始日期 | 父属性：hasDate；类型：FunctionalProperty |
| hasStub（有残段） | | 父属性：has；定义域：RegularSchedule；值域：ScheduleStub |
| hasTimeDirection（有时间方向） | 定义：TimeDirection 指示 CalendarSpecifiedDate 是从历法期间的起始还是末尾计算。 | 父属性：has；值域：TimeDirection |
| isRelativeTo（相对于） | 定义：指示某个 RelativeDate 或 RelativeDatePeriod 是相对于该日期定义的 | 值域：Date |

个体

| **名称** | **注释** | **公理** |
|---|---|---|
| CalendarMonth（历法月） | 定义：把历法年划分为 12 个时间区间所得的时间区间，每个时间区间各有特定名称，并包含特定数目的历日。规范性引用：ISO 8601 第 2.2.11 条 | 类型：CalendarPeriod |
| CalendarQuarter（历法季度） | 定义：3 个月的时间区间，起始于 1 月 1 日、4 月 1 日、7 月 1 日或 10 月 1 日 | 类型：CalendarPeriod |
| CalendarWeek（历法周） | 定义：起始于星期一的七个历日的时间区间。规范性引用：ISO 8601 第 2.2.8 条 | 类型：CalendarPeriod |
| CalendarYear（历法年） | 定义：历法中为地球绕太阳公转一周所需、并以整数个历日近似表示的循环时间区间；格里高利历中的一年。规范性引用：ISO 8601 第 2.2.13 条 | 类型：CalendarPeriod |

金融行业业务本体：基础，v1.2　189

===== [原文第 198 页] =====

| **名称** | **注释** | **公理** |
|---|---|---|
| Friday（星期五） | 定义：时长为 1 天且紧接在某个星期六之前的时间区间 | 类型：TimeInterval |
| FromEnd（自结束起） | 定义：CalendarSpecifiedDate 是自历法期间末尾起的第 n 个日期。示例：历法月结束前两天。 | 类型：TimeDirection |
| FromStart（自起始起） | 定义：CalendarSpecifiedDate 是自历法期间起始起的第 n 天。 | 类型：TimeDirection |
| Monday（星期一） | 定义：时长为 1 天且紧接在某个星期二之前的时间区间 | 类型：TimeInterval |
| Saturday（星期六） | 定义：时长为 1 天且紧接在某个星期日之前的时间区间。解释性注释：某个星期六是时长为 1 天且起始格里高利年 2000 的时间区间。这一要求把星期几的重复序列锚定到具体的格里高利日。它要求 2000 年 1 月 1 日是星期六。由此可得 2000 年 1 月 2 日必定是它所紧接的星期日，依此类推。 | 类型：TimeInterval |
| Sunday（星期日） | 定义：时长为 1 天且紧接在某个星期一之前的时间区间 | 类型：TimeInterval |
| Thursday（星期四） | 定义：时长为 1 天且紧接在某个星期五之前的时间区间 | 类型：TimeInterval |
| Tuesday（星期二） | 定义：时长为 1 天且紧接在某个星期三之前的时间区间 | 类型：TimeInterval |
| Wednesday（星期三） | 定义：时长为 1 天且紧接在某个星期四之前的时间区间 | 类型：TimeInterval |

#### 10.13.2 本体：发生（Occurrences）

该本体在 FinancialDates 本体所定义日期与日程概念的基础上，扩展定义发生（即事件相关）概念，供其他 FIBO 本体使用。

190　金融行业业务本体：基础，v1.2
===== [原文第 199 页] =====

[图：图 10.84 —— 发生与发生种类定义，图见原文档]

[图：图 10.85 —— 对金融日期本体的扩展，图见原文档]

金融行业业务本体：基础，v1.2　191

===== [原文第 200 页] =====

[图：图 10.86 —— 基于发生的日期定义，图见原文档]

表 10.83 发生本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Occurrences |
| sm:fileAbbreviation | fibo-fnd-dt-oc |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/DatesAndTimes/Occurrences/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/ |

192　金融行业业务本体：基础，v1.2

===== [原文第 201 页] =====

表 10.84 发生明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Occurrence（发生） | 定义：一次发生是某一发生种类的一次出现（happening）。每次发生都有一个 DateTimeStamp，标识该发生在何时发生；还有一个（可能是虚拟的）位置（Location），标识该发生在何处发生。编辑注释：为了让其他本体能够接受 FinancialDates 而不必承诺于这里建模的 'Occurrence' 与 'OccurrenceKind' 这两个特定概念，Occurrences 的所有方面都收纳在本本体中。 | 属性限制：= 1 isLocatedAt.Location（fibo-fnd-dt-oc-04）；属性限制：= 1 exemplifies.OccurrenceKind（fibo-fnd-dt-oc-05） |
| OccurrenceBasedDate（基于发生的日期） | 定义：OccurrenceBasedDate 是相对于某一发生种类的某次发生而定义的计算日期。在该次发生发生之前，OccurrenceBasedDate 的 'hasDateValue' 属性不会被设置。'triggeredBy' 属性把 OccurrenceBasedDate 与赋予其含义的发生种类相关联。 | 父类：CalculatedDate；属性限制：= 1 isTriggeredBy.OccurrenceKind（fibo-fnd-dt-oc-07）；类公理：¬ RelativeDate；类公理：¬ SpecificedDate |
| OccurrenceKind（发生种类） | 定义：发生种类是一种事件类型，具有描述。发生种类可能永远不发生，因此没有日期。发生种类以发生（Occurrence）的形式发生，而发生是有日期的。编辑注释：为了让其他本体能够接受 FinancialDates 而不必承诺于这里建模的 'Occurrence' 与 'OccurrenceKind' 这两个特定概念，Occurrences 的所有方面都收纳在本本体中。 | 属性限制：= 1 hasDescription.string（fibo-fnd-dt-oc-06） |
| AdHocScheduleEntry（临时日程条目） | 定义：AdHocScheduleEntry 的代理（概念） | 属性限制：= 1 comprises.OccurrenceKind（fibo-fnd-dt-oc-01） |
| RegularSchedule（常规日程） | 定义：RegularSchedule 的代理（概念） | 属性限制：= 1 comprises.OccurrenceKind（fibo-fnd-dt-oc-02） |
| ScheduleStub（日程残段） | 定义：ScheduleStub 的代理（概念） | 属性限制：= 1 comprises.OccurrenceKind（fibo-fnd-dt-oc-03） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDescription（有描述） | 定义：某事物的文字描述 | 值域：string |
| isTriggeredBy（由……触发） | 定义：某个 OccurrenceBasedDate 由例示该发生种类的某次发生触发 | 定义域：OccurrenceBasedDate；值域：OccurrenceKind |
| hasOccurrence（有发生） | 定义：标识给定发生种类的各次发生 | 父属性：has；定义域：OccurrenceKind；值域：Occurrence |
| isExemplifiedBy（由……例示） | 定义：标识给定概念的示例 | 定义域：OccurrenceKind；值域：Occurrence；反向属性：exemplifies |

金融行业业务本体：基础，v1.2　193

===== [原文第 202 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| exemplifies（例示） | 定义：以示例说明 | 定义域：Occurrence；值域：OccurrenceKind；反向属性：hasOccurrence |

#### 10.13.3 本体：营业日期（BusinessDates）

该本体在 FinancialDates 本体所定义日期与日程概念的基础上，扩展定义这样一类日期概念——当日期落在某一给定商务中心所界定的周末或节假日时，可依这些概念对其进行调整——供其他 FIBO 本体使用。

[图：图 10.87 —— 商务约定，图见原文档]

在调整日程中的日期时，人们使用若干约定，例如抵押贷款的还款日程、员工的假期日程等。图 10.87 概览了营业日期本体中所表示的这些概念。

194　金融行业业务本体：基础，v1.2

===== [原文第 203 页] =====

[图：图 10.88 —— 循环区间，图见原文档]

图 10.88 描绘了在定义商务日程时常用的若干业务循环区间，包括每月循环出现的日子、星期几以及月末。

[图：图 10.89 —— 营业日约定，图见原文档]

通常需要具体的约定及相关规则，才能准确规定：当某个付款日、结算日或其他相对于某一历法和起始日期的日期落在节假日或其他非营业日（例如周末）时，应当如何处理，如图 10.89 所示。

金融行业业务本体：基础，v1.2　195

===== [原文第 204 页] =====

[图：图 10.90 —— 计算日期，图见原文档]

金融日期本体中定义的计算日期概念，在营业日期本体中得到扩展，加入了一条公理，声明一个计算日期至多有一个营业日调整。

表 10-85 营业日期本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | BusinessDates |
| sm:fileAbbreviation | fibo-fnd-dt-bd |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20174021101/DatesAndTimes/BusinessDates/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/ |

表 10-86 营业日期明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BusinessDayAdjustment（营业日调整） | 定义：一种营业日约定，规定当某个日期落在某一商务中心的周末或节假日时如何处理 | 父类：Convention |

196　金融行业业务本体：基础，v1.2

===== [原文第 205 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BusinessDayAdjustment（营业日调整，续） | | 属性限制：= 1 hasBusinessDayConvention.BusinessDayConvention（fibo-fnd-dt-bd-01）；属性限制：= 1 hasBusinessCenter.BusinessCenter（fibo-fnd-dt-bd-03） |
| BusinessDayConvention（营业日约定） | 定义：处理落在周末或节假日的日期的可能方式的枚举 | 父类：Convention |
| BusinessRecurrenceInterval（业务循环区间） | 定义：用业务循环区间约定规定的循环区间 | 父类：RecurrenceInterval；属性限制：= 1 hasBusinessRecurrenceIntervalConvention.BusinessRecurrenceIntervalConvention（fibo-fnd-dt-bd-04） |
| BusinessRecurrenceIntervalConvention（业务循环区间约定） | 定义：一种对循环出现的日子建模的约定，例如月末、每月的某一天、星期几，或更具体地，短期国库券（t-bill）拍卖日 | 父类：Convention |
| CalculatedDate（计算日期） | 定义：CalculatedDate（来自金融日期本体）的代理（概念） | 属性限制：≤ 1 hasBusinessDayAdjustment.BusinessDayAdjustment（fibo-fnd-dt-bd-05） |
| Convention（约定） | 定义：在某一实践共同体中做"某事"的广为接受或业已确立的方式。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；改编自：https://en.oxforddictionaries.com/definition/convention | |
| DayOfMonth（每月某日） | 定义：指示每月一个特定的、循环出现的日子 的业务循环区间。范围注释：该类仅在日程中的常规周期为按月（即周期为 1 个月）时才被使用或才有意义。 | 父类：BusinessRecurrenceInterval；属性限制：= 1 hasOrdinalNumber.nonNegativeInteger（fibo-fnd-dt-bd-06） |
| DayOfWeek（星期某日） | 定义：指示每周一个特定的、循环出现的日子 的业务循环区间。范围注释：该类仅在日程中的常规周期为按周（即周期为 1 周）时才被使用或才有意义。 | 父类：BusinessRecurrenceInterval；类表达式：≡ oneOf {Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday} |
| EndOfMonth（月末） | 定义：指示某个历法月最后一天的业务循环区间，不论该月的长短 | 父类：BusinessRecurrenceInterval |
| RegularSchedule（常规日程） | 定义：RegularSchedule（来自金融日期本体）的代理（概念） | 属性限制：≤ 1 hasBusinessDayAdjustment.BusinessDayAdjustment（fibo-fnd-dt-bd-02） |

金融行业业务本体：基础，v1.2　197

===== [原文第 206 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasBusinessCenter（有商务中心） | 定义：标识开展业务活动、因而其商务历法用于调整日期的地点 | 父属性：has；定义域：BusinessDayAdjustment；值域：BusinessCenter |
| hasBusinessDayAdjustment（有营业日调整） | 定义：标识用于处理周末和节假日的营业日调整约定 | 父属性：has；值域：BusinessDayAdjustment |
| hasBusinessDayConvention（有营业日约定） | 定义：标识关于当某个日期落在非营业日时应当如何处理的约定 | 父属性：has；定义域：BusinessDayAdjustment；值域：BusinessDayConvention |
| hasBusinessRecurrenceIntervalConvention（有业务循环区间约定） | 定义：标识关于某些循环出现的日期相对某一给定日程（例如月末）应当如何处理的约定 | 父属性：has；定义域：BusinessRecurrenceInterval；值域：BusinessRecurrenceIntervalConvention |
| holdsDuring（在……期间成立） | 定义：声明某一条件或状态在某一指定日期期间内成立的关系 | 父属性：hasDatePeriod |

个体

| **名称** | **注释** | **公理** |
|---|---|---|
| BusinessDayFollowing（随后营业日） | 定义：BusinessDayFollowing 是一种营业日约定，意思是某个非营业日的日期将调整为随后的第一个营业日。规范性引用：FPML 5.1 'BusinessDayConventionEnum' | 类型：BusinessDayConvention |
| BusinessDayModifiedFollowing（修正随后营业日） | 定义：BusinessDayModifiedFollowing 是一种营业日约定，意思是某个非营业日的日期将调整为随后的第一个营业日，除非该日落在下一个历法月，此时该日期将为之前第一个为历法日（calendar date）的日期。规范性引用：FPML 5.1 'BusinessDayConventionEnum' | 类型：BusinessDayConvention |
| BusinessDayModifiedPreceding（修正此前营业日） | 定义：BusinessDayModifiedPreceding 是一种营业日约定，意思是某个非营业日的日期将调整为之前的第一个营业日，除非该日落在上一个历法月，此时该日期将为随后的第一个营业日。规范性引用：FPML 5.1 'BusinessDayConventionEnum' | 类型：BusinessDayConvention |
| BusinessDayNearest（最近营业日） | 定义：BusinessDayNearest 是一种营业日约定，意思是某个非营业日的日期将调整为最近的营业日——即若该非营业日落在星期日或星期一以外的任何一天，将调整为之前的第一个营业日；若落在星期日或星期一，则将调整为随后的第一个营业日。规范性引用：FPML 5.1 'BusinessDayConventionEnum' | 类型：BusinessDayConvention |

198　金融行业业务本体：基础，v1.2
===== [原文第 207 页] =====

| **名称** | **注释** | **公理** |
|---|---|---|
| BusinessDayNone（不作营业日调整） | 定义：BusinessDayNone 是一种营业日约定，意思是当某个日期落在非营业日时不对该日期作调整。规范性引用：FPML 5.1 'BusinessDayConventionEnum' | 类型：BusinessDayConvention |
| BusinessDayPreceding（此前营业日） | | 类型：BusinessDayConvention |
| BusinessRecurrenceIntervalEndOfMonth（业务循环区间月末） | 定义：历法月的最后一天，不论该历法月的长短。规范性引用：FIX 5.0SP2 'LegDateRollConvention/EOM'；规范性引用：FPML 5.1 'RollConventionEnum/EOM' | 类型：BusinessRecurrenceIntervalConvention |

金融行业业务本体：基础，v1.2　199

===== [原文第 208 页] =====

### 10.14 模块：量（Quantities）

定义量模块主要元数据元素的元数据见下文表 10.87。

表 10.87 量模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Quantities |
| sm:moduleAbbreviation | FIBO-FND-QT |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干定义与量、单位、量纲和量值相关概念的本体。 |

#### 10.14.1 本体：量与单位（QuantitiesAndUnits）

该本体提供一组初始概念，支持在 FIBO 中表示量、单位、量制和单位制。它与 OMG 日期时间词汇表（DTV）的量本体相兼容，并可直接映射到该本体；但为在 FND 中就地覆盖量与测量并消除 SBVR 标记，已将其集成进 FND。

定义 QuantitiesAndUnits 本体主要元数据元素的元数据见下文表 10-88。

表 10.88 量与单位本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | QuantitiesAndUnits.rdf |
| sm:fileAbbreviation | fibo-fnd-qt-qtu |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Quantities/QuantitiesAndUnits/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements/ |

图 10.91 概览了 QuantitiesAndUnits 本体中定义的概念。后续各图给出其中若干概念的更详细视图，重点是进一步定义这些概念的逻辑限制。

200　金融行业业务本体：基础，v1.2

===== [原文第 209 页] =====

[图：图 10.91 —— 量与单位本体概览，图见原文档]

图 10.92 更详细地定义了量，包括与 Quantity、MeasurementUnit、BaseUnit 和 DerivedUnit 各类相关的属性与限制。

[图：图 10.92 —— 量与计量单位的定义，图见原文档]

图 10.93 更详细地定义了量种类，包括与 QuantityKind、BaseQuantity 和 DerivedQuantity 各类相关的属性与限制。

金融行业业务本体：基础，v1.2　201

===== [原文第 210 页] =====

[图：图 10.93 —— 量种类的定义，图见原文档]

图 10.94 给出与 SystemsOfQuantities 和 SystemsOfUnits 相关的一组定义。

[图：图 10.94 —— 量制与单位制的定义，图见原文档]

最后，图 10.95 给出刻画量值的一组定义。

[图：图 10.95 —— 量值的定义，图见原文档]

QuantitiesAndUnits 本体的详细内容见下文表 10.89。

202　金融行业业务本体：基础，v1.2

===== [原文第 211 页] =====

表 10.89 量与单位明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BaseQuantity（基本量） | 定义：某一给定量制中按惯例选定的一个子集内的量种类，该子集中的任何量都不能用该子集中的其他量来表示。示例：国际量制（ISQ）包含下列基本量（及其 SI 基本计量单位）：长度（米）、质量（千克）、持续时间（秒）、电流（安培）、热力学温度（开尔文）、物质的量（摩尔）和发光强度（坎德拉）。这些基本量之间不可相互比较。然而，其中任何一种种类的所有量之间均可相互比较。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：QuantityKind；属性限制：= 1 hasDefinition.SystemOfQuantities（fibo-fnd-qt-qtu-06） |
| Base Unit（基本单位） | 定义：由某一单位制定义、作为某一基本量之参考计量单位的计量单位。解释性注释：非基本单位的量单位都是导出单位。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：MeasurementUnit；属性限制：= 1 hasDefinition.SystemOfUnits（fibo-fnd-qt-qtu-04） |
| DerivedQuantity（导出量） | 定义：某一量制中的一种量种类，它不是该量制的基本量，但可以用该量制的基本量来定义。示例：速度（长度/时间）、质量密度（质量/长度³）。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：QuantityKind；属性限制：= 1 isDerivedFrom.BaseQuantity（fibo-fnd-qt-qtu-07） |
| DerivedUnit（导出单位） | 定义：导出量的计量单位。解释性注释：每个导出单位都用基本单位来定义。示例：1 分钟 = 60 秒。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：MeasurementUnit；属性限制：= 1 isDerivedFrom.BaseUnit（fibo-fnd-qt-qtu-05） |
| MeasurementUnit（计量单位） | 定义：按惯例定义和采用的一种量，任何其他同种类的量都可与它比较，以把两个量之比表达为一个数。示例：周、日、小时、分、秒、千克、焦耳、米。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：Quantity；属性限制：≥ 1 appliesTo.QuantityKind（fibo-fnd-qt-qtu-03）；属性限制：≥ 1 hasDefinition.SystemOfUnits（fibo-fnd-qt-qtu-02） |
| ParticularQuantity（特定量） | 定义：属于某个体事物、且可作为某一量种类之实例加以量化的性质。解释性注释：特定量由一个确定摹状词给出，该摹状词标识该个体事物及该性质。特定量是特定事物的性质，通常由一个表示性质的术语加一个量值来表达。示例：某个给定人的体重、地球的质量、光速，以及二者之间的距离（译注：原文此处疑有字符缺失），都称为"特定量"。 | 父类：Measure |

金融行业业务本体：基础，v1.2　203

===== [原文第 212 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ParticularQuantity（特定量，续） | 定义来源：http://www.omg.org/spec/DTV/1.1/ | （同上） |
| Quantity（量） | 定义：现象、物体或物质的这样一种性质：可以相对于某一参照基准把一个数赋给它。解释性注释：这里所定义的量被称为"标量"，以区别于"矢量"。不过，分量为量的矢量或张量也被视为量。示例：秒、千克、焦耳、米。这些是一般意义上的量，也就是这里所说的量的含义。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：Measure；属性限制：∃ hasQuantityKind.QuantityKind（fibo-fnd-qt-qtu-01） |
| QuantityKind（量种类） | 定义：对"量"的一种分类类型，把量刻画为可相互比较的。解释性注释："量种类"的每个实例也是"量"的一个特化。因此，"持续时间"这一概念是"量种类"的一个实例，同时又是"量"的一个特化，即它是实际量的一个分类器。但某个给定的持续时间（即某事物的持续时间）是"持续时间"的一个实例，因而是一个"特定量"，而不是"量种类"的实例。例如，"年"不是量种类的实例；它是量的实例，但不是量的一个类别。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：Classifier |
| QuantityValue（量值） | 定义：数与计量单位合在一起，给出某个量的大小。解释性注释：量值所表示的量，就是与该计量单位之比为该数的那个量。示例：2 天、3.5 小时、150 磅、45.5 英里。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：Measure；属性限制：= 1 hasMeasurementUnit.MeasurementUnit（fibo-fnd-qt-qtu-15）；属性限制：= 1 hasNumericValue.decimal（fibo-fnd-qt-qtu-14） |
| Rate（比率） | 定义：相对于某一其他量测得的量。改编自：http://www.thefreedictionary.com/rate；改编自：http://www.icoachmath.com/math_dictionary/rate.html | 父类：Quantity |
| SystemOfQuantities（量制） | 定义：一组量，连同把这组量联系起来的 一组互不矛盾的方程。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：ClassificationScheme；属性限制：∀ defines.BaseQuantity（fibo-fnd-qt-qtu-09）；属性限制：∀ involves.DerivedQuantity（fibo-fnd-qt-qtu-08） |
| SystemOfUnits（单位制） | 定义：与某一量制相关联的一组计量单位，连同一组规则——为该量制中的每个基本量指定一个计量单位作为基本单位——以及一组从基本单位导出其他单位的规则。示例：国际单位制（SI）是一个单位制。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：ClassificationScheme；属性限制：= 1 appliesTo.SystemOfQuantities（fibo-fnd-qt-qtu-13） |

204　金融行业业务本体：基础，v1.2

===== [原文第 213 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| SystemOfUnits（单位制，续） | | 属性限制：≥ 1 defines.MeasurementUnit（fibo-fnd-qt-qtu-10）；属性限制：≥ 1 defines.BaseUnit（fibo-fnd-qt-qtu-12）；属性限制：≥ 1 defines.DerivedUnit（fibo-fnd-qt-qtu-11） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasMeasurementUnit（有计量单位） | 定义：量值以某一特定计量单位表示。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父属性：has；定义域：QuantityValue；值域：MeasurementUnit |
| hasQuantityKind（有量种类） | 定义：某个量是其量种类这一量类别的一个实例。示例：小时（这一持续时间）是"持续时间"——一种特定的时间量——的一个实例。因此，"小时"的量种类是"持续时间"。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父属性：has；定义域：Quantity；值域：QuantityKind |
| isDerivedFrom（由……导出） | 定义：导出量由基本量导出；导出单位由基本单位导出。定义来源：http://www.omg.org/spec/DTV/1.1/ | |
| hasNumericValue（有数值） | 定义：与某个量值相关联的数。定义来源：http://www.omg.org/spec/DTV/1.1/ | 值域：decimal |

金融行业业务本体：基础，v1.2　205

===== [原文第 214 页] =====

### 10.15 模块：产品与服务（Products and Services）

定义 ProductsAndServices 模块主要元数据元素的元数据见下文表 10.90。

表 10.90 产品与服务模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Products and Services |
| sm:moduleAbbreviation | FIBO-FND-PAS |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干本体，定义买方、卖方、客户、委托人、产品与服务等一般性概念，以及它们之间甚高层次的关系，供其他 FIBO 本体使用。 |

#### 10.15.1 本体：产品与服务（Products and Services）

该本体定义买方、卖方、委托人、客户、产品、货物与服务的基础概念，供其他 FIBO 本体使用。

定义 ProductsAndServces（译注：原文此处拼写如此，应为 ProductsAndServices）本体主要元数据元素的元数据见下文表 10.91。

表 10.91 产品与服务本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | ProductsAndServices.rdf |
| sm:fileAbbreviation | fibo-fnd-pas-pas |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/ProductsAndServices/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/ProductsAndServices/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |

206　金融行业业务本体：基础，v1.2
===== [原文第 215 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Facilities/；http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/ |

图 10.96 概览了 ProductsAndServices 本体中的概念。后续各图给出其中若干概念的更详细视图，重点是进一步定义这些概念的逻辑限制。

[图：图 10.96 —— 产品与服务类层次结构，图见原文档]

图 10.97 从生产者与供应商的角度细化产品的定义。

金融行业业务本体：基础，v1.2　207

===== [原文第 216 页] =====

[图：图 10.97 —— 产品的定义——生产者与供应商，图见原文档]

图 10.98 从买方与卖方的角度细化产品的定义。

[图：图 10.98 —— 买方与卖方的定义，图见原文档]

图 10.99 细化服务提供方的定义。

208　金融行业业务本体：基础，v1.2

===== [原文第 217 页] =====

[图：图 10.99 —— 服务提供方的定义，图见原文档]

图 10.100 描绘服务协议的定义。

金融行业业务本体：基础，v1.2　209

===== [原文第 218 页] =====

[图：图 10.100 —— 服务协议的定义，图见原文档]

图 10.101 给出客户的定义。

[图：图 10.101 客户的定义，图见原文档]

图 10.102 给出委托人的定义。注意，某些参与方可以既是客户又是委托人。例如，在许多银行产品（如各类账户）的情形下，账户持有人既是委托人又是客户。在此类情形下，分配给委托人（和/或客户）的标识符可能与账号相同，也可能不同。这些标识符对处理包括但不限于"了解你的客户（KYC）"在内的用例至关重要，并且结合法律实体标识符（定义于 FIBO 业务实体规范 [FIBO BE]），对交易对手识别与风险管理亦至关重要。

210　金融行业业务本体：基础，v1.2

===== [原文第 219 页] =====

[图：图 10.102 —— 委托人的定义，图见原文档]

图 10.103 给出交易事件与交易确认的定义。

[图：图 10.103 —— 交易事件与确认，图见原文档]

最后，图 10.104 细化服务的定义。

金融行业业务本体：基础，v1.2　211

===== [原文第 220 页] =====

[图：图 10.104 —— 服务的定义，图见原文档]

产品与服务本体的详细内容见下文表 10.92。

表 10.92 产品与服务本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Buyer（买方、购买方） | 定义：在销售合同项下，以金钱或其他对价为交换，取得或同意取得所有权（就货物而言）或利益或使用（就服务而言）的参与方。改编自：http://www.businessdictionary.com/definition/buyer.html | 父类：PartyInRole；属性限制：≥ 1 buys.Product（fibo-fnd-pas-pas-06） |
| Client（委托人） | 定义：在销售合同项下，以金钱或其他对价为交换，取得或同意取得所有权（就货物而言）或利益或使用（就服务而言）的参与方。改编自：http://www.businessdictionary.com/definition/buyer.html | 父类：PartyInRole；属性限制：≥ 0 isIdentifiedBy.ClientIdentifier（fibo-fnd-pas-pas-16）；属性限制：∃ isPlayedBy（≥ 1 isAPartyTo.ServiceAgreement）（fibo-fnd-pas-pas-17, fibo-fnd-pas-pas-18） |
| ClientIdentifier（委托人标识符） | 定义：委托人的标识符 | 父类：Identifier；属性限制：= 1 identifies.Client（fibo-fnd-pas-pas-19） |
| Commodity（大宗商品） | 定义：商业中使用的一种基础货物，可与同种类的其他大宗商品互换。解释性注释：大宗商品最常被用作生产其他货物或服务的投入品。某种给定大宗商品的质量可能略有差异，但各生产者所产者基本一致。改编自：http://www.investopedia.com/terms/c/commodity.asp | 父类：Good |
| Customer（客户） | 定义：接收或消费产品（货物或服务）、并能在不同的产品供应商之间进行选择的买方。改编自：http://www.businessdictionary.com/definition/customer.html | 父类：Buyer |

212　金融行业业务本体：基础，v1.2

===== [原文第 221 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Customer（客户，续） | | 属性限制：≥ 1 buysFrom.Supplier（fibo-fnd-pas-pas-13）；属性限制：≥ 0 isIdentifiedBy.CustomerIdentifier（fibo-fnd-pas-pas-14） |
| CustomerIdentifier（客户标识符） | 定义：客户的标识符 | 父类：Identifier；属性限制：= 1 identifies.Customer（fibo-fnd-pas-pas-15） |
| Good（货物） | 定义：任何不属于钱款或不动产的有形事物。解释性注释：由农业、建筑、制造或采掘活动生产的、内在有用且相对稀缺的有形物品。根据《联合国国际货物销售合同公约》，"货物"一词不包括：(1) 供个人使用而购买的物品，(2) 在拍卖或止赎出售中购买的物品，(3) 航空器或远洋船舶。改编自：http://www.businessdictionary.com/definition/good.html | 类公理：¬ AmountOfMoney；类公理：¬ RealEstate |
| Producer（生产者） | 定义：产品的制造者，也称为制作者（maker）。改编自：http://www.investorwords.com/3872/producer.html | 父类：PartyInRole；属性限制：≥ 1 produces.Product（fibo-fnd-pas-pas-04） |
| Product（产品） | 定义：商业分销的货物，它 (1) 是有形财产，(2) 是制造、加工或生产过程的产出或结果，或 (3) 在被消费或使用之前经过某一分销渠道。改编自：http://www.businessdictionary.com/definition/product.html | 父类：Good ∩ Service（fibo-fnd-pas-pas-25）；属性限制：∀ isIdentifiedBy.ProductIdentifier（fibo-fnd-pas-pas-01）；属性限制：≥ 1 isProducedBy.Producer（fibo-fnd-pas-pas-02） |
| ProductIdentifier（产品标识符） | 定义：产品的标识符 | 父类：Identifier；属性限制：= 1 identifies.Product（fibo-fnd-pas-pas-05） |
| Seller（卖方、销售方） | 定义：向实际或潜在买方进行销售、提出销售要约或订立合同进行销售的参与方。改编自：http://www.businessdictionary.com/definition/seller.html | 父类：PartyInRole；属性限制：≥ 1 sells.Product（fibo-fnd-pas-pas-07） |
| Service（服务） | 定义：一种无形的、不被存储且不产生所有权的经济活动；服务在销售时点即被消费。示例：服务包括无形产品，如会计、银行、清洁、咨询、教育、保险、专业知识、医疗或运输服务。改编自：http://www.investorwords.com/6664/service.html；改编自：http://www.businessdictionary.com/definition/services.html | 属性限制：≥ 1 provides.Capability（fibo-fnd-pas-pas-22）；属性限制：∀ isProvidedBy.ServiceProvider（fibo-fnd-pas-pas-23）；属性限制：∀ isProvisionedBy.ServiceProvider（fibo-fnd-pas-pas-24） |

金融行业业务本体：基础，v1.2　213

===== [原文第 222 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ServiceAgreement（服务协议、服务合同） | 定义：委托人与服务提供方之间的书面合同，其中服务提供方以时间、精力和/或专长的形式提供某种服务，以换取报酬。改编自：http://www.businessdictionary.com/definition/service-contract.html | 父类：MutualContractualAgreement、WrittenContract；属性限制：∀ governs.Service（fibo-fnd-pas-pas-11）；属性限制：= 1 hasContractParty.ServiceProvider（fibo-fnd-pas-pas-12） |
| ServiceProvider（服务提供方） | 定义：向其他参与方提供并通常置备专业服务（如咨询、金融、法律、不动产、教育、通信、存储或处理服务）的参与方，通常定义于某一服务协议。改编自：http://en.wikipedia.org/wiki/Service_provider | 父类：PartyInRole；属性限制：≥ 1 provides.Service（fibo-fnd-pas-pas-08）；属性限制：≥ 1 provisions.Service（fibo-fnd-pas-pas-09）；属性限制：≥ 0 iprovisions.Facility（fibo-fnd-pas-pas-10） |
| Supplier（供应商） | 定义：供应货物或服务的参与方。解释性注释：供应商可区别于承包商或分包商，后者通常为交付物增添专门投入。改编自：http://www.businessdictionary.com/definition/supplier.html | 父类：PartyInRole；属性限制：≥ 1 supplies.Product（fibo-fnd-pas-pas-03） |
| TransactionConfirmation（交易确认） | 定义：来自卖方或服务提供方的书面通信，列载交易的相关细节。改编自：Barron's Dictionary of Banking Terms, Sixth Edition, 2012 | 父类：LegalDocument；属性限制：= 1 isEvidenceFor.TransactionEvent（fibo-fnd-pas-pas-21） |
| TransactionEvent（交易事件） | 定义：任何出售、让与、租赁、许可、放贷、垫付、出资，或对任何财产（有形或无形）或钱款之任何权益或使用权的其他转让，无论该交易以何种方式实施，也无论交易条款是否被正式记录于文档。改编自：Barron's Dictionary of Banking Terms, Sixth Edition, 2012 | 父类：OccurrenceKind；属性限制：≥ 0 isEvidencedBy.TransactionConfirmation（fibo-fnd-pas-pas-21） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| buys（购买） | | 定义域：Buyer；值域：Product |
| buysFrom（从……购买） | | 定义域：Buyer；值域：Seller |
| isProducedBy（由……生产） | 定义：标识通过某一生产过程制造、加工或创造该产品的生产者 | 父属性：isProvidedBy；定义域：Product |

214　金融行业业务本体：基础，v1.2
===== [原文第 223 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isProducedBy（由……生产，续） | | 值域：Producer；反向属性：produces |
| isProvisionedBy（由……置备） | 定义：标识置备该服务或设施的服务提供方 | 父属性：isProvidedBy；值域：ServiceProvider；反向属性：provisions |
| isSuppliedBy（由……供应） | | 父属性：provides；定义域：Product；值域：Supplier；反向属性：supplies |
| produces（生产） | 定义：标识经由某一生产过程制造、加工或创造的产品 | 父属性：provides；定义域：Producer；值域：Product |
| provisions（置备） | 定义：为交付某项服务之需，对所需事物进行定制、提供或装备 | 父属性：provides；定义域：ServiceProvider |
| sells（销售） | | 定义域：Seller；值域：Product |
| sellsTo（销售给） | | 定义域：Seller；值域：Buyer |
| supplies（供应） | | 父属性：provides；定义域：Supplier；值域：Product |

#### 10.15.2 本体：付款与日程（Payments and Schedules）

该本体定义付款、收款人、付款人和付款日程等基础概念，并在其他方面扩展日期与时间模块中的日程概念。

定义 PaymentsAndSchedules 本体主要元数据元素的元数据见下文表 10.93。

表 10.93 付款与日程本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | PaymentsAndSchedules.rdf |
| sm:fileAbbreviation | fibo-fnd-pas-psch |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/PaymentsAndSchedules/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/PaymentsAndSchedules/ |

金融行业业务本体：基础，v1.2　215

===== [原文第 224 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/；http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/ProductsAndServices/ |

图 10.105 概览了 PaymentsAndSchedules 本体中的概念。后续各图给出其中若干概念的更详细视图，重点是进一步定义这些概念的逻辑限制。

[图：图 10.105 —— 付款与日程类层次结构，图见原文档]

图 10.106 给出付款的定义。

216　金融行业业务本体：基础，v1.2

===== [原文第 225 页] =====

[图：图 10.106 —— 付款的定义，图见原文档]

图 10.107 给出收款人的定义。

[图：图 10.107 —— 收款人的定义，图见原文档]

图 10.108 给出付款人的定义。

金融行业业务本体：基础，v1.2　217

===== [原文第 226 页] =====

[图：图 10.108 付款人的定义，图见原文档]

图 10.109 描绘付款事件的定义。

[图：图 10.109 —— 付款事件的定义，图见原文档]

图 10.110 描绘付款义务的定义。

218　金融行业业务本体：基础，v1.2

===== [原文第 227 页] =====

[图：图 10.110 付款义务的定义，图见原文档]

最后，图 10.111 描绘付款日程的定义。

[图：图 10.111 付款日程的定义，图见原文档]

付款与日程本体的详细内容见下文表 10.94。

金融行业业务本体：基础，v1.2　219

===== [原文第 228 页] =====

表 10.94 付款与日程本体明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Payee（收款人） | 定义：应向其支付债务、或汇票、本票或支票凭其指示付款的参与方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∃ isPlayedBy（≥ 1 isAPartyTo.PaymentObligation）（fibo-fnd-pas-psch-05, fibo-fnd-pas-psch-06） |
| Payer（付款人） | 定义：支付账单或费用的参与方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∀ hasObligation.PaymentObligation（fibo-fnd-pas-psch-07） |
| Payment（付款） | 定义：为履行某一义务（例如清偿某项索款或债务）而交付钱款。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Occurrence；属性限制：= 1 fulfillsObligation.PaymentObligation（fibo-fnd-pas-psch-03）；属性限制：∃ hasPartyInRole.Payee（fibo-fnd-pas-psch-02）；属性限制：∃ hasPartyInRole.Payer（fibo-fnd-pas-psch-01）；属性限制：∀ hasPaymentAmount.MonetaryAmount（fibo-fnd-pas-psch-04） |
| PaymentEvent（付款事件） | 定义：涉及为履行某一义务而交付钱款的事件。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：TransactionEvent；属性限制：= 1 appliesTo.PaymentObligation（fibo-fnd-pas-psch-09）；属性限制：= 1 involves.Payment（fibo-fnd-pas-psch-08） |
| PaymentObligation（付款义务） | 定义：按合同所载条款支付一笔钱款、或同意做（或不做）某事的法律上可强制履行的义务。示例：借款人偿还贷款的义务，以及出借人强制要求付款的法律权利。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Commitment、Duty；属性限制：∀ isConferredBy.Contract（fibo-fnd-pas-psch-11）；属性限制：∀ isObligationOf.Payer（fibo-fnd-pas-psch-10） |
| PaymentSchedule（付款日程） | 定义：为履行某一义务而交付钱款的日程，例如息票付款日程、贷款还款日程、利息支付日程。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Schedule；属性限制：= 1 comprises.PaymentEvent（fibo-fnd-pas-psch-12） |

220　金融行业业务本体：基础，v1.2

===== [原文第 229 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| fulfillsObligation（履行义务） | 定义：满足对某项索款、债务或其他义务的付款要求 | 定义域：Payment；值域：PaymentObligation |
| hasObligation（有义务） | 定义：标识某一给定参与方承担的职责或义务 | 父属性：has；定义域：Payer；值域：PaymentObligation；反向属性：isObligationOf |
| hasPaymentAmount（有付款金额） | 定义：规定某次付款所涉及的货币金额 | 父属性：has；定义域：Payment；值域：MonetaryAmount |
| isObligationOf（是……的义务） | 定义：标识已招致某一给定义务的参与方 | 父属性：isConferredOn；定义域：PaymentObligation；值域：Payer |

金融行业业务本体：基础，v1.2　221

===== [原文第 230 页] =====

本页有意留白。

222　金融行业业务本体：基础，v1.2
===== [原文第 231 页] =====

## 附录 A：构成本规范组成部分的机器可读文件（规范性）

FIBO 本体以下列形式交付：(1) RDF/XML 序列化的 OWL（规范性的、权威的定本），(2) UML XMI，由 UML 序列化并应用了 RDF 与 OWL 的 ODM 档案（规范性），(3) ODM XMI，基于 RDF 与 OWL 的 ODM MOF 元模型序列化（规范性），(4) 可视本体建模器（Visual Ontology Modeler，VOM）模型文件，基于 MagicDraw 的 VOM 插件（说明性）。若 OWL 文件、ODM XMI 与 UML XMI 之间存在差异，以 OWL 文件为准，其次为 UML XMI，最后为 ODM XMI。

无论形式如何，基础（Foundations）所含的每个本体都规范性引用 DCMI 都柏林核心元数据术语（Dublin Core Metadata Terms）4、W3C 简单知识组织系统（SKOS）推荐标准5，以及 OMG 架构委员会的规范元数据建议6，它们不属于本规范的组成部分。

各个 RDF/XML 文件按模块（目录）组织，在给定模块内按名称字母排序，正如每个 OWL 文件的 URI 结构所示。这些文件是符合 UTF-8 的 XML Schema 文件，同时兼容 OWL 2，可用任何文本编辑器、XML 编辑器或 RDF 或 OWL 编辑器查看。它们已通过 W3C RDF 校验器和曼彻斯特大学 OWL 2 校验器验证语法正确性，并使用 Clark & Parsia 的 Pellet OWL 2 推理器以及牛津大学的 HermiT OWL 2 推理器检查了逻辑一致性。预计在本规范被采纳后，这些 OWL 本体将可从 OMG 站点随同技术文档（HTML）一起被解引（dereference）。

注意，这些本体使用了 OWL 2 语言的特性以及其他 ODM 修订内容，在 ODM 1.1 规范发布之前，这些内容在本体定义元模型（Ontology Definition Metamodel，ODM）中将不可用。ODM RTF 已发布一份便捷文档（OMG 成员可获得），其中纳入了 FIBO 所需、且已被工作组解决的对规范的修改；我们预计，待该报告及相关规范发布后，此文档将于今年晚些时候提供。

（脚注 4：http://www.dublincore.org/documents/dcmi-terms/）

（脚注 5：http://www.w3.org/TR/2009/REC-skos-reference-20090818/）

（脚注 6：http://www.omg.org/techprocess/ab/SpecificationMetadata/）

金融行业业务本体：基础，v1.2　223

===== [原文第 232 页] =====

本页有意留白。

224　金融行业业务本体：基础，v1.2

===== [原文第 233 页] =====

## 附录 B：共享语义处理方式（规范性）

### B.1 引言

预期读者：语义建模者；技术架构师

模型内容以来自金融服务业务实体领域之外的术语奠基（grounded）。这些术语维护在基础本体中。凡有可能，本附录中的术语都与适当的标准机构和学术机构所规定的术语交叉引用，使这些术语的含义奠基于更广泛的语义建模共同体。

其中一些外部标准采用形式本体的形式，通常（但非必然）以网络本体语言（OWL）建模，且无论何种情形都奠基于形式一阶逻辑。此外，有些术语派生自并非形式地奠基于一阶逻辑的模型，但以这样或那样的方式被认定为有意义的概念——或通过模型内容的显式标注，或通过某种单独的意义理论，或通过模型层面上将其标识为语义模型的某种陈述。此类模型通常采用统一建模语言（UML），或某种其他形式体系，例如可扩展商业报告语言（XBRL）的形式体系。

其中一些模型只是部分地被引用，例如因为该标准由其业务需求所界定的范围与基础本体中概念的范围差异很大，或者因为该本体含有与基础相抵触的形式公理或事实。

本附录描述在基础本体中对这类外部标准进行交叉引用的各种处理方式。已识别出若干种处理方式，取决于 FIBO Foundations 中所引用的标准或词汇表的性质、其所采用的语言，或我们对作出直接形式引用的把握程度。例如，对某些本体我们希望作直接、显式的引用；而对另一些本体，我们对其模型内容的维护安排可能了解较少或把握较低，因此选择以自己的命名空间创建该本体的一份本地"快照"。

### B.2 共享语义处理方式

情形 1：完整、稳定的 OWL 本体

处理方式：若尚不存在作为该标准一部分的 ODM 表示，则用 ODM 创建该本体的一份替身（surrogate）。

由于这是以 ODM 表示的，它应具有该外部标准的实际 URI。FIBO 中的材料表示对该本体以其原命名空间的直接使用。

情形 2：本体快照

若外部本体是 OWL 的，而我们想在某一时点为其制作快照。

处理方式：

- 在我们的存储库中创建该本体的一份克隆副本
- 分配一个将此标识为克隆的 URI（包含原 URI 的各元素，加上 "/fiboclone/"）
- 使用 OWL equivalentClass，从 FIBO 克隆中的元素指向该本体中的相应元素。

金融行业业务本体：基础，v1.2　225

===== [原文第 234 页] =====

何时使用快照

当我们出于任何原因不想引用该外部本体的变更时，使用快照。

情形 3：部分快照

此处理方式适用于：外部本体具有更宽泛或不同的业务需求和概念范围，以致我们可能不愿全部引用或复制的情形。

处理方式：仅对我们希望引用的那些本体部分创建克隆。

其余处理与情形 2 相同，只是 URI 片段 "/fiboclone" 应改为 "/fibopartialclone"。

226　金融行业业务本体：基础，v1.2

===== [原文第 235 页] =====

## 附录 C：逻辑模型与概念模型比较（说明性）

预期读者：技术管理层

### C.1 比较表

逻辑数据模型与语义模型之间的主要差异见表 C1.1。

表 C1.1 模型比较

| **逻辑数据模型** | **语义模型** |
|---|---|
| 表示数据库设计中的元素 | 不应包含设计信息，而是业务概念的模型 |
| 表示数据模型设计构件（面向对象设计中的类；关系数据库设计中的表） | 用集合论概念表示"事物" |
| 为复用与效率而合并公共数据结构 | 不含效率方面的考量，因为它不是设计；按概念的适用情形重述概念 |
| 单一继承层次结构 | 多重继承 |
| 可以定义一个类的若干可选属性，使应用开发者能够知道这些属性是否适用 | 定义对给定种类的事物适用哪些事实。 |
| 用枚举来限定类 | 枚举类（"事物"） |
| 封闭世界假定（CWA） | 开放世界假定（OWA） |

这些内容将在随后各小节中进一步说明。

### C.2 详细模型比较

设计元素与业务概念

逻辑数据模型表示某种数据结构（如数据库或报文设计）的设计。它与物理数据模型的不同在于，它不特定于任何单一实现或平台。也就是说，逻辑数据模型是一种"平台无关模型"（PIM），有别于"平台特定模型"（PSM）。

虽然逻辑数据模型不特定于任何单一物理实现，它确实表示某种设计。也就是说，逻辑数据模型如同任何逻辑设计一样，表示某位设计者的某些设计工作成果。

语义模型不表示任何解决方案的任何设计，而是显式表示关于问题域的事实。

如果设计者着手设计某物，通常应有其所依据的东西。在软件设计中，设计者依据正式的业务需求陈述开展工作，如"用例"模型或需求规格文档。对数据而言，等价物就是语义模型。也就是说，数据模型的设计者理应从某种关于待处理事项的知识来源出发开展工作，这些事项即其正在为之设计的数据库或报文所要容纳者。

金融行业业务本体：基础，v1.2　227

===== [原文第 236 页] =====

所表示的构件（类、表或事物）

为了创建表示某一数据库或报文方案之逻辑设计的模型，建模者将创建表示该设计之构件的模型。例如，在关系数据库中，建模者会创建数据库表的模型，连同这些表之间的关系、公钥与私钥等。因此，设计的逻辑表示是数据库构造物（即表、关系、键等）的表示。逻辑数据模型设计因而采用一种对这些元素具有形式表示的记法。它可以采取实体关系模型（ERM）的形式，或采用 UML 设计记法中以类模型形式出现的面向对象模型。

因此，依开发者所选记法的不同，该模型可以是数据实体与关系的 ERM 模型，或者是类、关联、组合关系等的 UML 类模型。这些就是模型元素所指称的对象。

相比之下，语义模型不表示逻辑设计，语义模型中的事物表示的是业务域本身中的现实世界实体。

例如，证券的逻辑数据模型可能包含关于股票、债券等数据的数据库表的表示，而证券域的语义模型将包含股票和债券本身的表示，作为"事物"的种类。

语义模型元素与其所表示事物之间的关系，在语义网"网络本体语言"即 OWL 记法中是显式的。在 OWL 模型中，每一种"事物"（也称"类"）都是一个集合论构造物，以成员的性质来定义集合的成员资格。OWL 本体模型中的所有类都是某一称为"全集"（Universal）的类的子类，该类通常标注为"Thing"。这是万物皆为成员的集合。这样，"模型中的每一事物都是某物"就得到了显式表达。

复用

在开展数据模型设计时，识别相似的术语集并将其合并为可复用的集合是明智的做法。语义模型最终可能会合并公共概念，前提是该概念可以被描述为该种类事物的一个更一般、更抽象的变体。然而，这并非模型设计的要求——事物可以按数据结构的相似性来合并，而不涉及其含义。

这其实是下述基本事实的另一面：既然语义模型不是设计，它就没有设计约束（注意，对个别的语义技术应用而言可能并非如此——在那里约束的应用是正当的，但与关系数据库或报文设计的约束大不相同）。

单一继承与多重继承

某些（但非全部）关系设计环境与记法的一个局限在于：类被排列成类的层次结构。这将是单一继承的"树"，即每个类只有一个其特化所自的父类（此处暂不考虑多态）。

语义模型更贴近地反映种类分类体系在现实世界中的格局，即一组类可以按多于一个的性质来定义。例如，按两种不同的分类层次结构，鲸既是海洋动物又是哺乳动物；而一头鲸作为鲸这一类事物的成员，被分类为这两种种类的事物。

这在为不同应用建模证券种类时特别有价值。例如，风险管理与证券交易表现分析基于资产类型、现金流行为等而有不同的要求。一个应用需要按某一组要求对事物分类。监管者与交易者的要求不同，甚至不同的监管者、或监管分析与系统性风险分析的不同领域，都可能规定对工具全集进行"切分"以供分析的不同方式。

可选性

在标准中，尤其是报文标准中，好的做法是设置若干对给定类别的数据元素（例如债务证券的数据元素）可能适用也可能不适用的属性，并把它们全部设为可选。这是实用的：对任何债务工具而言，并非所有属性必然适用，而想要从一地向另一地发送报文的人，将能用该证券所具有的那些属性来填充报文。

228　金融行业业务本体：基础，v1.2

===== [原文第 237 页] =====

这一定义上并不表示业务从业者可能拥有的知识，即对于给定种类的给定工具，哪些事实必然适用。为了提供完整而正确的报文，发送方需要运用模型之外的知识，即关于哪些事实必然适用于给定工具的知识。这种智能通常需要内建到依照该模式构建所发送报文的应用之中。该知识并不表示在该模式中。

归根结底，这只是换一种方式说明：报文的逻辑设计并不是关于该工具的知识的表示。毋庸赘言，这并非对此类报文的批评，它只是说明为什么报文模式不是关于这些工具的知识的记录。

枚举

对不同种类的事物，一种有效且良好的设计方法是提供单一的数据元素，它是枚举，含有区分这些事物的若干条目中的每一条。

在语义模型中，枚举中的每一事物都是单独的一类"事物"。模型中出现枚举表明这是逻辑模型。

注意，为简单起见，语义模型中有时会提供（文本字符串即"字面量"的）枚举。然而，这通常表明需要进一步开展该模型语义的开发。

开放世界假定与封闭世界假定

FIBO 规范以 OWL 表达，而 OWL 采用开放世界假定。

- 开放世界假定：证据的缺失并非缺失的证据
- 封闭世界假定：证据的缺失即缺失的证据

其实践含义是：可以在语义模型中断言关于某事物的事实，而无须考虑这些事实是否由实际数据表示。例如，任何事件的一个事实是它有一个原因，但事件的原因无须已知或无须被表示。

在更细的层面上，语义模型可以描述并表示关于事物的事实，而无须这些事实被表示为数据。常常，定义事物之本性的事实可能与数据不直接对应。例如，许多金融工具类型是按它们赋予合同某一方或另一方的法律权利和义务来定义的。这些权利和义务可能间接对应于数据元素，但法律事实本身可能更抽象，即以"有权"（has right to）或"承诺"（commits to）表述的事实可能指称权利的抽象概念，而数据可以包含那些权利和义务的细节，这些细节可被视为揭示那些权利和义务之存在的某种签名。

这对任何依据本身即为抽象的事实来定义和分类的事物都成立。这将包括大多数法律概念。

### C.3 模型划分

FIBO 基础概念按语义建模共同体使用"划分"（partition）一词的意义，划分为若干非互斥的类别。它们是：

- 独立的、相对的和中介的事物
- 具体的和抽象的事物
- 连续体与发生体事物。

每个划分都表示为 OWL Thing 的一个类以及 OWL Thing 类的一个子类型，不带额外的原型（archetype）指示。

本规范模型中定义的术语，以及本规范未来增补中、或由本规范扩展派生的本地本体中定义的任何术语，可以不以 'OWL Thing' 为直接父类。本规范所述模型中所有

金融行业业务本体：基础，v1.2　229

===== [原文第 238 页] =====

事物类都被赋予一个父类，它要么是事物的某个原型类，要么以某个原型为祖先；而所有原型都被赋予上述三个划分中每一个之下的父类——存在于上述划分之外单独划分中的时间性术语除外。

本模型部分内容的使用者可以选择忽略上述划分，以便在他们自己的单独划分之下处置模型内容。

#### C.3.1 独立、相对与中介事物

这组划分依据大量哲学文献（尤其是 C. S. 皮尔士（Peirce）的文献）所得出的范畴，对模型作出区分。这种划分依赖该文献中的下述主张：一切可命名、可分类的事物都落入这些范畴中的一个且仅一个。本规范所述模型体现了这一原则。

独立事物是凭其自身、不参照任何语境而定义的事物。例如，业务实体是独立事物。

相对事物是其定义与含义特定于某一具体语境的事物。在该语境中被定义者本身被标识为某一独立事物，或在某些情形下某一其他种类的相对事物，它充当被定义为该相对事物的角色或关系。例如，合同的一方是相对事物，其本身是某一独立事物，在此情形下是某一业务实体。

中介事物是某事物被定义为某一相对事物时所处的语境。例如，合同关系的语境，或订立某一具体种类合同所处的语境，就是业务实体被标识为某一合同当事方时所处中介事物。"中介事物"（Mediating Thing）一词与该词最广义上的"语境"（context）同义。

相对事物总是与某一可充任该相对事物所标识角色的事物有"同一性"（identity）关系。这通常（但非总是）是某一独立事物。某些情形下，同一性关系可以指称某一其他相对事物，例如证券发行人可以是一个"特殊目的载体"，后者本身被定义为一种相对实体，其同一者可以是一个因发行股份而设立的公司、一家有限责任合伙或某种其他形式的法律实体。因此，虽然相对事物通常应当与某一独立事物有同一性关系，但这一关系最一般的应用对象是全类"事物"（Thing）。

#### C.3.2 具体与抽象事物

这一划分只是标识某物是具有重量和质量的具象项，还是一种抽象构造物。金融服务业中许多经形式确认的概念就其本性而言是抽象的。

原型只有在对该原型的所有事物都必然如此时，才可被标识为具体的或抽象的。注意，具有法律地位、且可以纸质或无纸化（dematerialized）形式提供的事物，在本模型中被标识为具体的。"抽象"划分的意图是定义那些就其本性而言即为抽象的事物，例如目标。

一类重要的抽象事物是由信息构成的事物。按照建模原则，只有真实的事物才可以在本模型中表示。这必然排除数据库键和局部定义的标识符之类的事物。任何种类的信息在被视为真实、从而能够在此建模之前，都需要通过常识检验。证券标识符、业务实体标识符、信用评级等公共信息构造物通过了这一检验，因为它们由某一方发布。此外，在开展某一业务过程期间在实体或参与方之间传递的文档、报文等同样是真实的，即使它们未被发布。它们之所以通过真实性检验，是因为文档这类信息构造物具有某种现实的业务、法律或金融意义，即对某一本身被建模为现实世界一部分（而非某一数据或应用之技术设计的一部分）的事物具有某种影响。

230　金融行业业务本体：基础，v1.2
===== [原文第 239 页] =====

#### C.3.3 连续体与发生体事物

这一划分把两类事物区分开来：按其本性在一段时间内存在（其存在有始有终）的事物，以及按其本性在某一时间点上发生的事物。一个事物可说是在发生抑或具有持续存在，其所处的精确时间尺度本身取决于被建模的领域，此处即与业务实体相关、更广泛而言与人类世界中开展业务活动相关的全部概念。因此，举例来说，在天文尺度上人会被视为发生体事物，时间尺度上粒度的差异依本体使用语境而定。更确切地说，人仍可被视为连续体事物，而人的一生是相应的发生体事物；因此在许多情形下，力求把事物的定义明确地表述为要么是连续体、要么是发生体，是合理的。

为免生疑，连续体与发生体事物的划分不由任何公理形式地表示，仅具定义性质。这意味着本模型中的术语可以与那些采用不同的连续体/发生体形式区分方式的模型中的术语交叉引用，例如所谓的四维、三维及类似的建模安排。本规范所述模型中给出的划分不含此类断言，其提供是为了使问题域能够按所定义事物的基本性质来划分。这使模型能够包含与事件、过程、状态等相关的概念，尽管这些概念未在业务实体语义模型中使用。

金融行业业务本体：基础，v1.2　231

===== [原文第 240 页] =====

本页有意留白。

232　金融行业业务本体：基础，v1.2

===== [原文第 241 页] =====

## 附录 D：如何扩展 FIBO 本体（说明性）

预期读者：本附录的预期读者是语义建模者，他们应熟悉语义建模的基本原理，但不一定熟悉 FIBO 特有的原理。这里也重述基本的 OWL 原理。本附录不面向纯业务读者或纯技术读者。

本附录应与一致性条款（第 2 章）一并阅读。

### D.1 本附录所用术语

本规范通篇使用若干套术语，某些术语（如"事物"）在不同专门用法中含义可能不同。除非另有说明，这些词在此的预期含义是本体内容业务交流所用的含义，而非技术建模或传统语义网术语中的含义。若某术语的形式定义未给出、或未经由本规范"定义"条款（第 4 章）被引用，则应假定该词取普通英文含义，而非任何技术知识体系或实践共同体的含义。

本规范所述模型遵循网络本体语言（OWL）的原理。OWL 把"类"（Class）这一概念定义为集合论构造物，不应与 UML 建模范式中"类"一词的用法混淆。在面向业务读者的描述中，我们通常用"事物"一词代替之，其依据是 OWL 库类"Thing"是 OWL 模型中所有类的最终父类（因此它们都是事物）。这也就免去了向业务读者解释 UML 类与 OWL 类之间种种微妙差异的必要。"事物"一词指称 OWL 个体的专门技术用法，不是本附录所用的含义。

在本附录中，"类"与"事物"将可互换使用，用以描述作为集合论构造物的 OWL 类，即以自然语言（词典）意义上谈论"某类事物"的用法（例如在"这是哪一类的机车？"或"鱼属于哪一类动物？"这样的句子中）。这对应于该术语在 OWL 中的用法，但不对应于（或并非不加限定地对应于）该术语在 UML 中的用法。

### D.2 概述

#### D.2.1 事物的类

在 OWL 中、因而在 FIBO 模型中，类的成员资格可以内涵地（intensionally）通过定义该类成员资格（外延）的诸性质来定义，也可以外延地（extensionally）通过列出构成该类的集合的成员来定义。

在本规范所述模型中，所有类都以内涵方式定义，除非外延模型不可避免。此处采用的建模记法支持外延类的定义，但不鼓励使用，除非用于定义必然外延的类，例如星期几。

#### D.2.2 模型与业务主题材料的关系

"模型中每一事物都有一个最终超类即'事物'（Thing）全集"这一形式陈述，是该模型被形式地标识为业务概念模型（而非数据模型表示）的依据。

为保持模型作为业务概念模型的完整性，所有加入模型的类都必须：

金融行业业务本体：基础，v1.2　233

===== [原文第 242 页] =====

1. 被赋予一个超类（新类与之有子类关系的类），取自模型中现有的某一类，
2. 表示业务域本身中的某物，并且
3. 表示一组可能的成员，这些成员在所有情形下同时是 (1) 中超类所定义集合的成员。

#### D.2.3 如何建模新类

在语义建模中，要求按下述两个准则对模型中每一种新"事物"（以下称"类"）建模：

- 这是什么种类的事物？
- 哪些事实把它与其他事物区分开来？

处理这些问题的结果是：对论域中每一种类（或类）的事物（此处即业务实体与法律实体），其定义将以下述问题为依据：

"这是其所是者之中最简单的事物种类是什么？"

通过以更简单的事物种类来定义类，未来的变更将是增量式的。这一益处只有在模型中每个类都被充分泛化为某个更抽象的概念时才成立。

若未能在分类层次结构中充分泛化"事物"的类，其结果是日后对该部分分类体系的增补可能具有破坏性。当模型将来扩展以涵盖更多概念时，如果模型构件未被充分抽象，就将不得不打断现有的泛化链，插入支持这些新概念的新术语。因此，建模者在此方面发挥想象力十分重要。

#### D.2.4 声明类不相交

不相交关系表明两个类的事物互斥，即一个类的成员不能同时是另一个类的成员。

类不相交指的是：当两个类之间存在不相交关系时，一个类的成员不能同时是另一个类的成员。在 OWL 中，这一关系使用 'isDisjoint' 构造。

新的 'isDisjoint' 关系应标注自然语言标注"互斥"（mutually exclusive）。

一个类可以有多组彼此不相交的子类。

注意，不相交性经由子类关系继承。若不相交被误用，可能导致不一致。反过来，如果存在不一致而不相交性使用得当，那么模型某处必有某个错误陈述，断言某个个体可以是多于一个互不相交类的成员。因此，只要实现正确，不相交关系的应用就为模型的后续扩展提供了有用的诊断手段。

#### D.2.5 如何建模关于事物的新事实

模型中有两种"事实"（以形式建模术语说，两种"属性"）：

1. 关系属性（OWL 中称为对象属性）；
2. 简单属性（OWL 中称为数据属性）

二者意图相似，都断言关于其作为属性所属之类的某事，但在模型图中的显示方式不同。

事实（属性）应只在其所适用的类的层次上呈现于模型之中。如果某一事实并非总是适用、或与某一概念的含义无关，就应把它应用于该类的一个或多个适用子类型。类似地，属性不应应用于那些并不总是为真的子类。

例如，脊椎动物是这样一类事物：是动物且有脊柱。把"有脊柱"建模为所有动物的可选属性并不恰当。对每一个是脊椎动物的类，逐一说明"这一类脊椎动物也有脊柱"同样没有意义。

注意，这里与数据建模不同。在数据模型中，把属性赋予某个类、将其设为可选、再让某些子类使用该属性而另一些不用，可能更高效。这对数据模型是恰当的，因为这样的模型并不意在传达那些类的含义；相反，模型的使用者必须知道哪些子类会有该属性的数据、哪些没有。相比之下，FIBO 的语义模型意在传达这类使用者所需掌握的知识。因此，数据模型设计工作会引入的效率考量，在扩展 FIBO 模型时不应纳入考虑。

234　金融行业业务本体：基础，v1.2

===== [原文第 243 页] =====

对子类的影响

向现有类添加新的关系属性或简单属性时，要确保该事实对该类的所有子类、这些子类的子类等等都为真。如果添加新属性所断言的含义并非必然对该类事物的所有后代类为真，那么把它添加到该类就不正确。相反，应把它添加到它确实适用的那些子类（即：对"作为该类成员意味着什么"的含义有所贡献的那些子类）上。

如果存在一组可清晰识别的、该属性适用的子类，那么可以把这些子类归并为一个带该属性的新子类。然而，添加这样一个类，意味着把它插入现有类层次结构之中，应谨慎处理——这构成破坏性而非增量性的变更，将有不同且更严格的变更管理要求。

添加关系属性

凡有可能，关系属性都应是模型中已有某一关系属性的特化。添加关系属性时，应使用 RDF 构造 "subPropertyOf" 断言其父属性。

新属性应以某种方式扩展或细化父属性的含义。

也允许多于一个父属性。这适用于某一关系属性的含义可识别地派生自两个或更多其他关系属性之含义的情形。这种构造应节制而谨慎地使用。

关系属性的类型

就 OWL 语言而言，本模型中可断言的关系种类之间存在若干区分。例如，可以断言某一关系是对称的，或它是"函数型的"。函数型关系是这样的关系：只有显示为该属性值域之类型的某一个体，可以是该事物。

在 UML 建模环境中，关于某一给定关系属于何种关系的信息，通过标记值（tagged values）提供。

目前，区分不同关系类型的术语在模型中未被广泛使用。如有疑问，添加关系时不应试图填写这一信息。

添加新关系并使之成为某一现有关系的子属性时，建模者应检查父关系及其各级父关系，核实它们是否被定义为这些专门的 OWL 对象属性类型之一。若是，则新关系也将具有该类型，因此建模者必须确保这对所添加的关系是正确的。

金融行业业务本体：基础，v1.2　235

===== [原文第 244 页] =====

添加简单属性

简单属性只能以简单信息类型或枚举数据域为值域（谓语的宾语）。

简单信息类型见模型子条款"业务类型"。其中包括文本、数字、日期、是/否回答等概念。

简单属性不应以技术数据类型（XML 基本数据类型集或 UML 建模框架中提供的数据类型）为值域。XML 基本数据类型在基于 RDF/XML 的 OWL 本体中是允许的，并会用于从这些模型派生的操作性本体，但为了业务上理解模型，这些类型要么被赋予别名（如布尔型的"是/否"），要么从它们派生出更精细的类型，例如各种数字。

FIBO 中没有"复杂类型"。在不同 UML 编辑环境中，出于呈现目的，可以考虑把某些关系属性（OWL 对象属性）当作简单类型来呈现，即使用 UML 的"属性"构造，但这在本规范所定义的 ODM 子集中不受正式支持。若使用这一技术，此类属性必须被正式标识为 OWL 对象属性；数据类型属性不得指称本身具有属性的类，例如货币金额或带日期的值。

#### D.2.6 逆关系

每当两个关系构成一个逆对，必须通过在这两个关系之间添加一个关系来指明这一点，使用 OWL 构造 'inverseOf'。该关系应标注自然语言标注"逆"（inverse）。

关于现实世界中事物的许多关系属性成对出现，其中一个是另一个的逆。例如，"账户由账户持有人持有"与"账户持有人持有账户"是同一件事的两种说法，分别取自账户与账户持有人的视角。

此处所用语义记法以及语义网中的所有关系都是单向的，即它们是"主语 谓语 宾语"形式的"三元组"。

这与数据建模中处理关系的方式不同。数据建模格式中关系的"端"，可类比为语义模型中彼此分离的关系。

何时添加这些逆关系：凡在定义概念含义方面被认为相关，关系属性（对称者除外——见"关系属性的类型"）也可被赋予一个逆。指明所有可能存在的逆并非形式要求。若这两种含义均在通行使用；若它们对应于金融业中在用且有形式定义的指名术语；或者，若为它们所表述事实的那个类的子类型常规定义的关系属性，通常以与已规定方向相反的方向被规定或引用——则此类关系应存在于模型及模型扩展之中。

因此，鉴于模型中新增的事物类是现有事物的特化，新增类有时会要求添加某一现有关系属性的逆，该逆此前隐含未现、但并未作为属性存在于模型中。

#### D.2.7 如何以及何时使用枚举

建模记法中有两种枚举：

- 枚举数据域
- 枚举类

枚举数据域看起来很像数据模型中的枚举数据类型。但二者用法不同，通常并不对应。

"枚举数据域"构造应用于枚举可能的数据字面量，即文本、数字等，其中任一旦仅任一，可以是该类某一实例的该数据类型属性的字面量值。

236　金融行业业务本体：基础，v1.2
===== [原文第 245 页] =====

在数据模型中，枚举可以枚举真实事物的类型，并常用于给某个类打"标志"以说明它是什么种类的事物；这种安排不能用于 FIBO 语义模型。如果某一类事物可以属于多种类型，那么这些类型应建模为不同的类，其中每一个都是它们共同所属的那个事物类的子类。

当某一类要通过枚举其成员来定义（该类的外延定义）时，该类本身不应建模为 OWL 类，而应建模为 OWL 枚举类。

#### D.2.8 基础概念的使用

由于要求把事物类抽象到尽可能简单的类型，FIBO 中已完成的建模必然要求创建一组类，这些类就其本性而言并非业务实体或金融服务术语与定义所独有。

还有第二种需要并非金融服务所独有术语的情形。这就是当关于某一业务实体的某一关系事实（OWL 对象属性）关联到某一事物、而该事物本身并非金融服务业语境所独有概念的情形。

并非金融服务业所独有的术语维护在模型存储库的一个单独部分，并被赋予单独的命名空间。它们被打包为 FIBO 基础本体。使用这些本体中的适当术语对本规范而言是规范性的，但在许多情形下，这些本体还在演化、改进，并与其他公开可用的标准本体以及相关学术工作更好地对齐。

以语义网的术语说，这些是中层本体。它们还通过纳入一个"上层本体"得到补充，该上层本体由三组欠规格化的高层划分组成，所有模型内容都被划入其中。

添加新类或关系属性时，建模者应在基础本体中寻找并选择表示其所需特化或引用之术语的概念。他们还应识别并充分尊重该术语的"原型"（Archetype，如可用）。特别是，应检视并理解所需原型术语所处的各本体划分，以免在结果本体中引发不一致。

未经先在这些基础本体中、或在某一公认的外部本体中寻找适当术语，不应添加新的一般术语；该外部本体本身必须采用附录 C（共享语义处理方式）（译注：原文如此，"共享语义处理方式"为附录 B）所述方法之一进行交叉引用，以创建必要的关系。

#### D.2.9 内容创建小结

总之，在面向业务实体、金融证券、贷款、衍生品等的任何本体中，有两种需要事物类的情形：

- 某物所属的"事物"种类；
- 关于事物的事实中所指称的事物。

第一个问题将引导建模者为新类寻找一个更一般的事物类，作为新类的超类。应首先在被扩展的本体中寻找，穷尽之后，再到适当的基础本体中寻找；在实现新的子类（"是一个"）关系之前，必须检视并完全理解该基础本体。

第二个问题将引导建模者找出其需要指称的适当的事物类。这通常（但非必然）要求创建某个新的事物类。例如，新增一类"利息支付条款"可能是恰当的，以便为某个由独特利息支付条款定义的计息工具新类定义一个属性。

建模者首先应寻找恰好适用于该新关系的某个事物类。例如，"货币金额"或"带日期的货币金额"这样的概念，可以是关于多个事物类的多个关系属性的适当目标（语义网用语中的"值域"）。

若无这样的类，建模者应添加某个现有事物类的适当子类，该现有事物类含义更宽，

金融行业业务本体：基础，v1.2　237

===== [原文第 246 页] =====

但在其他方面与新关系属性所要指称的类相同。在上面的利息支付条款例子中，建模者应添加"利息支付条款集"类的一个新子类型，或视情况添加"固定利息支付条款集"或"债券固定利息支付条款集"。应为其标注一个恰当的面向业务的标注，使之在该本体中被唯一地描述，并尽可能反映其含义中的独特之处（注意，含义并不随这些标注而来，而对模型的业务理解则随这些标注的分配而来）。

当建模者所扩展的本体中没有可供特化的术语时，应到 FIBO 基础本体中寻找，这些本体正是为提供此类术语而创建的。它们是关于并非金融服务特有之事物的本体，其中包括合同等法律概念、服务提供等业务概念，以及关于时间、日期、数学构造物、事件与活动等等的一大批概念。

若找不到合适的通用术语，则可能需要扩展某个 FIBO 基础本体。这应作为协作性工作来进行，因为该术语几乎肯定会在将来再次被他人所需。此类术语应形式地参照其他公开可用的本体来定义（这些本体或者以语义网格式定义，或者以某种呈现、记法或理论奠基方式定义，从而毫不含糊地表明所涉术语不是数据模型或其他逻辑设计的组成部分）。

### D.3 呈现方面的考量

本规范所述的呈现一致性要求，主要面向在不同建模工具中创建或搭建编辑环境者，不在本附录讨论范围之内。不过，在为模型内容创建扩展的过程中，建模者应牢记若干考量，如本小节所述。

#### D.3.1 标注

所有类、关系属性和简单属性都应被赋予自然语言标注。这些标注应像正常书写的文本一样带空格呈现。

这些标注应符合以下样式要求：

- 类：名称应采用首词大写的句式大小写（Upper Sentence Case）
  - 缩写（若使用）应采用其通常的全大写形式，例如 ABC。
  - 小词（of、and 等）也应大写（这是为了使技术用户能够在不损失含义的情况下压缩名称）。
- 关系属性：名称应采用"主语 谓语 宾语"的形式，大小写如所示
  - 主语和宾语应使用类本身的全名，除非这样做过于累赘。
  - 关系名称的谓语（动词部分）应全部小写，带空格。
  - 若可能，关系线（显示在不含关系属性所附框的"简单"图中）应只标注谓语。
- 简单属性：名称应采用首词大写的句式大小写
- 其他类型的"事物"构造物（OWL 并类、交类、枚举类和枚举数据域）应遵循与类相同的命名约定。

除上述定义业务领域术语的构造物外，还有若干内建构造物，以集合论术语就这些类和属性作出附加陈述。这些应按下述方式标注：

- 逻辑并关系：用 UML 的泛化集构造（UML "GeneralizationSet"）呈现。这种集合只有一个名称。该名称应为带空格、全小写的自然语言标注。

238　金融行业业务本体：基础，v1.2

===== [原文第 247 页] =====

该标注应清楚表明它是定义参与该泛化集的诸类之逻辑并的并关系，例如以 'union' 一词结尾。

- 不相交（OWL disjointWith）：应始终带标注"互斥"（mutually exclusive）
- 关系的逆（OWL inverseOf）：应始终带标注"逆"（inverse）

#### D.3.2 本体

这些以 UML 基类"包"（Package）实现。其名称应采用首词大写的句式大小写。凡有可能，应考虑采用短的或单词形式的名称。

#### D.3.3 UML 方面的考量

UML 图

图不会从任何建模环境传入或传出模型存储库。图由建模者制作，用于向其工作领域的业务领域专家呈现；在为未来更新而新提交模型内容时，则呈现给更广的共同体，且必须设计得让业务领域专家能够读懂。

UML 记法

任何图上都不应出现显式的 UML 记法。

此处的指导原则是语言问题：任何图，只要含有属于某种技术记法、或看上去属于某种技术记法的内容，就会向业务评审者表明：这张图使用了一种他们未受过正式训练的语言。无论图的含义看上去多么显然，任何技术记法的出现都意味着它看上去需要某种技术训练才能解析其含义。

这意味着：

- 图上不得出现被挪作他用的标点符号。例如：
  - 不得有花括号，因而不得有 OCL
  - 不得有书名号（guillemets）——因此必须禁用构造型指示
  - 关系两端或属性名旁不得有加号
- 未使用的 UML 类分区（如操作分区）必须设为不可见——或者手动调整类框大小直至多余的线消失，或者以其他方法实现；
- 关系多重性可以例外，但其含义必须向预期评审该模型内容的业务领域专家解释清楚
- 泛化箭头是上述规则的一个例外：尽管它表示一种技术记法（UML 中的泛化），其含义更为普世，可以在任何评审之前向业务领域专家解释。此类解释必须或者参照亚里士多德式（Aristotelian）三段论，或者以"是一个"关系配合自然分类体系中的例子来描述，视业务受众的知识而定，但不应提及 UML 或"泛化""传递性"之类的词。
- 命名空间指示：某些工具用双冒号表示，这违反上述第一条规则。带这些指示的图可以创建和维护，以便内容维护者跟踪什么在哪个本体之中，但这些图不应被视为适合向业务领域普遍分发。

金融行业业务本体：基础，v1.2　239

===== [原文第 248 页] =====

图布局

建模者应注意以清晰且一致的方式布局这些图。

泛化关系应布局为"箭头"垂直向上，采用垂直树式或直连式布线。这是因为这一关系虽然技术中立（它表示基本的亚里士多德三段论），但必须向业务领域专家解释，因此应以与解释时相同的视觉布局呈现，即以最一般的词在顶、最具体的词在底来表示分类层次结构。这些泛化关系绝不应画成向下或向侧。

凡有可能，图中概念的空间排列应尽量遵循这些概念在相应原型图中的布局。

当同一本体中存在大量概念时，建模者应尽量创建多张独立的图，分别强调业务主题材料的不同侧面（例如把合同条款与法律义务分开，或把事件与参与方分开）。

子属性关系是妨碍图清晰、整洁的特定隐患。不过，这些很少应展示给业务领域专家。凡属可行，鼓励建模者为每个单独的主题图创建一组三张图：一张包含所有需要建模的材料；一张不含关系属性的类构件；一张不含简单属性（必要时压缩类符号，以消除属性分区边界的痕迹）。

图注释

图还可以饰以说明性注释。但其中不应包含任何对模型内容有实质意义的东西，因为在模型传入模型存储库或其他建模环境时，这些注释不会被保留。

UML 图边界

与注释一样，业务图中可以包含它们以助读，但这些 UML 边界不构成模型内容的组成部分，在模型内容于环境间传递时不被保留。

UML 包

UML 包不构成模型的一部分，除非该包被赋予 OWL 本体构造型。

OWL 本体包不可以嵌套于其他 OWL 本体包之内。

建模者可按其打算对模型的用途适当安排包，并可作为其中一环选择构造包的层次结构。未赋予 OWL 本体构造型的包可用于这种组织目的。这种包只能包含其他此类包或 OWL 本体包（也就是说，它们不应包含散落的类或其他构造物）。此类包不构成模型内容的组成部分，在模型内容于环境间传递时不被保留。

任何包之间的关系都不应被解释为、也不应被创建来暗示任何本体之间的关系。

所有本体导入都必须用 ODM "owlImports" 构造显式建模。每个本体都应包含一张图，显示该本体所需的全部 OWL 导入，直至并包括"Lattice"本体。

240　金融行业业务本体：基础，v1.2

===== [原文第 249 页] =====

## 附录 E：用 FIBO 创建应用（说明性）

### E1. 引言

本附录包含关于生产操作性应用的指南，这些应用以各 FIBO 业务概念本体为参照点。此类应用包括操作性 OWL 本体以及基于传统数据模型的应用。以下各小节列出创建此类应用的总体原则，并逐项列出从这些 FIBO 规范的内容派生操作性本体或逻辑数据模型时要考虑的事项。

#### E.1.1 原则

为避免作出与 FIBO 中已有断言相矛盾的断言，以下是基本原则：

1. 不必包含所有祖先类，但这些祖先类之间已断言的不相交必须被尊重。
2. 不能把两个祖先类在 FIBO 中不相交的类引入同一个逻辑类层次结构。因为否则就有可能引入矛盾，或引入对应于关于世界的矛盾的、不真实的（或荒谬的）事实的数据结构。
3. 已为之定义了限制的关系（例如函数型对象属性），在逻辑数据模型中不得放宽其多重性，但可以进一步收紧。
4. 不应引入与所用 FIBO 术语中的某一事实、或与任何虽未直接使用、但与所用术语有涉的 FIBO 术语中的某一事实直接矛盾的新事实或关系。

#### E.1.2 操作性本体

使用一个或多个 FIBO 业务概念本体所列术语创建操作性 OWL 本体时，应考虑下列问题：

- 何时用布尔值替换对象属性
- 缩短继承层次结构
- 使用独立事物而不带相对事物
- 把相对事物重定义为独立事物
  - 当应用的语境与"中介事物"（即相对事物被定义时所处语境）匹配时，这是有效的
  - 示例：法律实体是相对事物，但对范围限定于单一司法管辖区或 LEI 发放机构的应用而言，可将其视为独立事物
- 属性链的使用
- 抽取单一继承（单层级）分类体系
  - 作为 FIBO 材料的一个子集，也可以是一致的
- OWL 限制 versus 多个对象属性之间的 rdfsSubPropertyOf 关系。

金融行业业务本体：基础，v1.2　241

===== [原文第 250 页] =====

#### E.1.3 传统应用

使用一个或多个 FIBO 业务概念本体所列术语创建逻辑数据模型时，应考虑下列问题：

- 可能的架构
  - 使用语义欠规格化的类，并用枚举标识语义
  - 其他风格——例如，本体的直接再现并添加数据库键
- 一般问题
  - 枚举——不要在一个枚举数据类型中混杂多种语义（会导致组合爆炸）。
  - 文本：何时把以文本字段收尾的属性链收拢为一个以文本为数据类型的属性。
  - 把成对的对象属性合并为一个关联——用对象属性名作为关联两端的标注。
- UML 方面的考量
  - 何时把带特定原型的对象属性呈现为 UML 关联或泛化
  - 多重性
- 相对事物
  - 当应用的语境与"中介事物"（即相对事物被定义时所处语境）匹配时，可把它们当作独立类处理。
  - 示例：法律实体是相对事物，但对范围限定于单一司法管辖区或 LEI 发放机构的应用而言，可将其视为独立事物。
- 在分类体系的局部内定位
  - 在层次结构中选取起点（例如在 MBS、债券、证券之间择定）的模式；在该层逐个遍历适用的对象属性；在作为对象属性值域的事物分类体系中向下（而非向上）遍历；并将这些定义为模型可能的全域范围。
- 经由语境抽取
  - 从给定的"中介事物"出发，遍历到在该语境中定义的每个"相对事物"，以及可承担这些相对事物之"同一性"属性的每个"独立事物"——这应得到恰好为该应用所需事物的集合。

242　金融行业业务本体：基础，v1.2
