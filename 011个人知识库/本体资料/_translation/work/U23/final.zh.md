# ACTUS 技术规范 v1.1（中文全译）

> 原文：ACTUS 技术规范 Technical Specification v1.1 (ACTUS FRF 2020).pdf ｜ 来源：actusfrf.org ｜ 原文页数：33 页
> 文档版本：VERSION v1.1-843f7a3-2020-06-08 ｜ 机构：ACTUS 金融研究基金会（ACTUS Financial Research Foundation），INFO@ACTUSFRF.ORG
> （译注：原文为双栏数学排版 PDF，抽取稿中数学公式的符号与上下标存在错位。译稿中公式按最可能的结构重排为线性写法（下标以"_"标注，如 Ipac_t+ 表示事件后应计利息），精确版式以原文档为准。原文每页重复的页眉"ACTUS: The algorithmic representation of financial contracts"及页脚版权行在译稿中不再逐页重复，版权声明见文末。）

===== [原文第 1 页] =====

# ACTUS：金融合约的算法化表示（ACTUS: The algorithmic representation of financial contracts）

版本 VERSION v1.1-843f7a3-2020-06-08

NILS BUNDI

ACTUS 金融研究基金会（ACTUS FINANCIAL RESEARCH FOUNDATION）

INFO@ACTUSFRF.ORG

## 关于本文档

本文档提供金融合同算法分类统一标准（Algorithmic Contract Types Unified Standards，ACTUS）的技术规范。该标准由 ACTUS 金融研究基金会（ACTUS Financial Research Foundation）开发、维护并发布，并由其按不时发布的开源许可证条款提供给 ACTUS 用户协会（ACTUS Users Association）。

## 版本

本文档按如下模式进行版本管理：[major].[minor]-[revision]-[date]，其中 [major] 与 [minor] 为标记主版本与次版本发布的整数，[revision] 以相应 git 提交哈希（短格式）标示当前修订版，[date] 给出该修订版的日期。各版本发布记录见下表。

| 日期 | 版本 | 描述 |
|---|---|---|
| 2018-11-01 | 1.0-RC | 技术规范的首个草案版本，覆盖"初始"18 种合约。 |
| 2019-10-23 | 1.0 | 与词典（dictionary）对齐的稳定发布版。具体而言，本版本相对草案版包含以下改进：• 修正多处命名约定 • 状态变量名称与词典对齐 • 新增合约结构（ContractStructure）及"组合"（Composition）一节 • 新增结算货币（settlementCurrency）属性并相应更新 POF • 针对含或有支付的合约新增行权日期（exerciseDate）与行权金额（exerciseAmount）术语及状态 • 移除违约惯例（default convention）并相应更新 POF • 将分类体系（Taxonomy）、事件（Event）、状态（State）、合约角色（Contract Role）的定义移至词典 • 修正多处缺陷与不一致 |
| 2020-06-08 | 1.1 | 为与 dictionary-v1.2 对齐所做的少量更新与修正。 |

## 致谢

我们谨向 ACTUS 用户协会的全体成员致谢，他们为 ACTUS 标准的总体发展、评审与测试，尤其是本文档的完成，贡献了大量时间与专业知识。没有他们的宝贵贡献，ACTUS 标准就不会有今天这样的形态。

===== [原文第 2 页] =====

## 目录

- 关于本文档 …… 1
- 版本 …… 1
- 致谢 …… 1
- 1. 引言 …… 3
- 2. 记号 …… 3
  - 2.1. 合约属性 …… 3
  - 2.2. ∅ 算子 …… 3
  - 2.3. t0-时间 …… 4
  - 2.4. 状态变量 …… 4
  - 2.5. 合约事件 …… 4
  - 2.6. 状态转移函数 …… 4
  - 2.7. 支付函数 …… 4
  - 2.8. 日期/时间 …… 4
  - 2.9. 事件顺序 …… 4
  - 2.10. 合约存续期 …… 4
- 3. 工具函数 …… 5
  - 3.1. 日程 …… 5
  - 3.2. 数组日程 …… 5
  - 3.3. 月末移位惯例 …… 5
  - 3.4. 营业日移位惯例 …… 5
  - 3.5. 营业日历 …… 5
  - 3.6. 年化分数惯例 …… 6
  - 3.7. 合约角色符号惯例 …… 6
  - 3.8. 年金金额函数 …… 6
  - 3.9. 规范合约支付函数 …… 6
  - 3.10. 结算货币汇率 …… 6
- 4. 合约组合 …… 7
- 5. 风险因子观测器 …… 7
- 6. 子合约观测器 …… 7
- 7. 合约类型 …… 9
  - 7.1. PAM：到期还本（Principal At Maturity）…… 9
  - 7.2. LAM：线性摊销（Linear Amortizer）…… 12
  - 7.3. LAX：异型线性摊销（Exotic Linear Amortizer）…… 15
  - 7.4. NAM：负摊销（Negative Amortizer）…… 18
  - 7.5. ANN：年金（Annuity）…… 19
  - 7.6. CLM：通知拆放（Call Money）…… 20
  - 7.7. UMP：未定期限形态（Undefined Maturity Profile）…… 21
  - 7.8. CSH：现金（Cash）…… 22
  - 7.9. STK：股票（Stock）…… 22
  - 7.10. COM：商品（Commodity）…… 23
  - 7.11. FXOUT：外汇直接远期（Foreign Exchange Outright）…… 23
  - 7.12. SWPPV：普通型利率互换（Plain Vanilla Interest Rate Swap）…… 24
  - 7.13. SWAPS：互换（Swap）…… 25
  - 7.14. CAPFL：利率上限/下限（Cap-Floor）…… 26
  - 7.15. OPTNS：期权（Option）…… 27
  - 7.16. FUTUR：期货（Future）…… 28
  - 7.17. CEG：信用增级担保（Credit Enhancement Guarantee）…… 29
  - 7.18. CEC：信用增级抵押（Credit Enhancement Collateral）…… 31

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 3 页] =====

## 1. 引言

金融合约是两个（或以上）交易对手之间就未来现金流交换达成的法律协议。此类法律协议通过一组契约条款与契约逻辑加以无歧义地定义。因此，金融合约可以用数学方式描述，并以机器可读算法的形式进行数字化表示。

将金融合约数字化表示的益处是多方面的。传统上，交易处理一直是这样一个领域：通过引入机器与机器可读合约，可以实现巨大的效率提升。又如，金融分析就其领域本性而言，依赖于这些合约的可计算表示的可用性，且出于可处理性（tractability）的考虑，分析中常常使用近似方法。近来，分布式账本与区块链技术的兴起以及智能合约的各类用例，为原生数字化的金融合约开辟了新的可能性。

一般而言，交易对手之间的现金流交换遵循特定模式。一种典型的现金流交换模式是子弹贷款（bullet loan）合约：最初交换本金，随后周期性地支付利息，并在合约到期时（一次性 lump sum）偿还本金。本金支付通常是固定的，而周期性利息支付的确定方式和/或支付方式则存在多种变体。例如，利息支付可能按月、按年或按任意周期到期，可能基于固定利率或浮动利率确定，可能采用不同的年化分数计算方法，也可能根本不产生利息。另一类常见模式是摊销贷款：与子弹贷款不同，其本金可以按固定或可变金额、按周期性或自定义日程分批发放与偿还。其他类型的金融合约包括但不限于：股票、远期、期权、互换、信用增级、回购协议、证券化等。通过聚焦于主要的区分性特征，ACTUS 用约 32 种泛化的现金流交换模式——即合约类型（Contract Types，CT）——描述了绝大多数金融合约。ACTUS 分类体系（taxonomy，https://github.com/actusfrf/actus-dictionary/blob/master/actus-dictionary-taxonomy.json）提供了一个分类系统，按照金融合约的区分性现金流模式对其加以组织。除该分类系统外，分类体系还包含对每种合约的描述及其所涵盖的现实世界金融工具。

另一方面，金融合约中的法律协议表示纯确定性的逻辑，或者换句话说是"金融的机制"。也就是说，金融合约定义了一组固定的规则与条件；在此条件下，给定任何外部变量，现金流义务都可以被无歧义地确定。例如，在固定利率贷款中，现金流义务是被显式定义的。同时，浮动利率贷款显式地定义了浮动利率未来如何被确定的规则，从而未来的现金流义务可以被无歧义地推导出来。衍生品合约也是如此：在给定其标的参照工具的某种演化假设的情况下，基于该假设条件下的现金流义务可以被无歧义地推导出来，以用于分析目的。

上述金融合约的特性，为从此类协议中产生的现金流义务建立一个标准化的、确定性的算法描述奠定了基础。由此，该描述是技术无关的（technology agnostic），并支持该标准在全部金融职能——从前台到后台——中应用所需的全部用例，尤其是覆盖定价、交易发起、交易处理以及一般性分析，特别是流动性预测、估值、损益（P&L）计算与预测、风险计量与汇总等。此外，该标准也为由分布式账本驱动、原生数字化的金融状态机——即智能合约——奠定了坚实的技术基础。

本文档提供 ACTUS 标准的技术规范，即金融合约的数学描述。我们首先给出全文使用的基本记号，随后介绍金融合约所构建于其上的各类通用函数。接下来数节介绍若干额外的基础概念：组合（Composition）、风险因子观测器（Risk Factor Observer）与子合约观测器（Child Contract Observer）。最后一节定义各种 ACTUS 合约。

## 2. 记号

### 2.1. 合约属性

合约属性（Contract Attributes，attributes）表示定义一份金融合约现金流交换的法律契约条款。这些属性在 ACTUS 词典（https://github.com/actusfrf/actus-dictionary/blob/master/actus-dictionary-terms.json）中定义并描述。全文以词典中的短名称引用各属性。此外，向量类型（vector-type）的属性可用下标索引，以表明引用的是某个特定的向量元素。

例 1（合约属性）：ACTUS 属性初始交换日期（Initial Exchange Date）以短形式 IED 引用。

例 2（向量类型属性的元素）：ACTUS 属性"本金偿还数组循环锚定日期"（Array Cycle Anchor Date of Principal Redemption）是向量类型属性，引用为 ARPRANX。该向量的第 i 个元素表示为 ARPRANX_i。

### 2.2. ∅ 算子

∅ 算子用于表示某个属性未定义，换言之，尚未给相应属性赋任何值。具体而言，对可选合约属性，它表示该属性未被定义；对日程时间（见 3.1 节），它表示相应日程为空，即未定义任何日程时间。

例 3（未定义属性）：IPANX=∅ 表示属性 IPANX 未定义。

例 4（空日程）：t̂IP=∅ 与 t̂IP={} 含义相同（{} 为空集），表明 IP 日程 t̂IP 不含任何日程时间。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 4 页] =====

### 2.3. t0-时间

t0 表示一份合约的 SD（状态日期，Status Date），标记据此表示合约条款与隐含状态的时间点。一般地，依据合约逻辑，我们能够对任意时间 t>t0 推导出该合约的任何合约事件及由此产生的状态，但不能对时间 t<t0 进行推导。

### 2.4. 状态变量

状态变量（State Variables，states）描述一份合约在其存续期内某一时刻 t 的状态。此类状态的例子有：（未偿付的）名义本金（Notional Principal）、适用的名义利率（Nominal Interest Rate）或当前的合约履约状态（Contract Performance）。ACTUS 词典（https://github.com/actusfrf/actus-dictionary/blob/master/actus-dictionary-states.json）定义了全部状态，并给出其数据类型、格式等进一步信息。

一般地，状态表示合约中随日程事件（scheduled events）或非日程事件（unscheduled events）在合约存续期内发生变化的若干条款。因此，表示某个契约条款的状态与其对应的条款使用完全相同的名称。

状态以短形式书写，首字母大写、加粗印刷，并以时间索引。

例 5（状态变量）：N_t 表示在时刻 t 观测到的名义本金（Notional Principal）状态。

### 2.5. 合约事件

合约事件（Contract Event，event）e_k 指在某一时刻 t、属于某一类型 k 的任何契约日程事件或非日程事件。合约事件标记合约存续期内的特定时间点，在这些时间点上或者发生现金流的交换（见 2.7 节），或者合约的状态被更新（见 2.6 节）。词典列出并描述了 ACTUS 标准定义的全部事件类型 k（https://github.com/actusfrf/actus-dictionary/blob/master/actus-dictionary-event-types.json）。全文以词典定义的短形式书写事件类型 k。

由于一个事件总是关联着事件时间 t 与支付额 c_t∈R，我们定义两个算子，用于对任何单个事件 e_k 或事件集 {e_t^k, e_s^j, ...} 读取这两个量：

```
τ(x) = t        若 x = e_t^k
     = {t,s,...} 否则若 x = {e_t^k, e_s^j, ...}

φ(x) = c_t      若 x = e_t^k
     = {c_1,c_2,...} 否则若 x = {e_t^k, e_s^j, ...}
```

其中 c_1=f(e_t^k)，c_2=f(e_s^j)，……。

例 6（合约事件）：事件时间为 s 的初始交换日期（Initial Exchange Date）事件写作 e_IED^s，其中 τ(e_IED^s)=s 且 φ(e_IED^s)=c_s；对任何合约 CT 有 c=POF_IED_CT()。

### 2.6. 状态转移函数

状态转移函数（State Transition Functions，STF）定义当某一事件 e_k 适用时，状态从事件前状态到事件后状态的转移。其中事件前时间与事件后时间分别以 t− 与 t+ 作为下标索引。

这些函数特定于某一事件与某一合约。STF 按如下模式书写：STF_[事件类型]_[合约类型]()，其中 [事件类型] 与 [合约类型] 指该 STF 所归属的事件与合约。

例 7（状态转移函数）：IP 事件与 PAM 合约的 STF 写作 STF_IP_PAM()，例如把事件前状态 I_t− 映射为事件后状态 Ipac（应计利息）状态：Ipac_t− → Ipac_t+。（译注：原文此处因抽取错位，具体状态名以原文档为准。）

### 2.7. 支付函数

支付函数（Payoff Functions，POF）定义某一事件 e_k 的现金流 c_t∈R 如何由当前状态与合约条款推导得到。必要时，所得现金流可用事件时间 c_t 索引。这些函数特定于某一事件与某一合约。POF 按如下模式书写：POF_[事件类型]_[合约类型]()，其中 [事件类型] 与 [合约类型] 指该 STF 所归属的事件与合约。

例 8（支付函数）：IP 事件 e_t^IP 与 PAM 合约的 POF 写作 POF_IP_PAM()，且 f(e_t^IP)=POF_IP_PAM()。

### 2.8. 日期/时间

ACTUS 采用 ISO 8601 日期/时间格式。因此，日期一般以如下格式表达：[YYYY]-[MM]-[DD]T[hh]:[mm]:[ss]。目前不支持时区信息。

午夜是一个特例。ISO 8601 同时认可 00:00:00 与 24:00:00 两个时间，二者均指午夜。但 24:00:00 指一天的结束，而 00:00:00 指下一天的开始。在 ACTUS 中解释相同，即这两个时间点之间的时间段（以任意时间单位度量）恒为零。

为简洁起见，我们对一个具体的日期时间变量使用"时间"一词。

关于实现的说明：由于 ISO 8601 格式的许多实现不支持 24:00:00 格式，我们将时间戳 23:59:59 解释为午夜。

### 2.9. 事件顺序

不同类型的合约事件可能发生在同一时间，即恰好同一时间点。此时，其 STF 与 POF 的求值顺序对所得现金流与状态转移具有决定性作用。因此，我们使用事件顺序指示符（event sequence indicator），它可在事件词典中为每个事件找到，隐含了在同一时刻执行不同事件的顺序。

### 2.10. 合约存续期

一份 ACTUS 合约的存续期（lifetime）是从分析用户的视角看该合约存在的时间段。在其存续期内的任意时刻，ACTUS 合约都可以就当前状态与未来现金流进行分析。

一份合约的存续期始于其 SD，终于 min(MD, AMD, PR*, STD, TD, t_max)。注意，PR* 指到期合约在事件后 N_t=0.0（即剩余未偿本金被赎清）时的 PR 事件。此外，上述定义中的 MD、AMD 与 PR（N_t=0.0）仅适用于到期合约，在所有其他情形必须视为无穷大。类似地，STD 仅适用于某些合约，对所有其他合约视为无穷大。最后，t_max 是一个参数，可用于在分析中限制所考虑的存续期。特别地，该参数用于存续期没有自然终点的合约，例如 STK。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 5 页] =====

## 3. 工具函数

### 3.1. 日程

日程（schedule）是一个函数 S，它把带 s<T 的时间 s 与周期 c 映射为循环时间序列 t̂：

```
S(s, c, T) = t̂ = { {}                    若 s=∅ ∧ T=∅
                  { s                     否则若 T=∅
                  { (s, T)                否则若 c=∅
                  { (t_1, t_2, ..., t_n=T) 否则
```

其中 t_i < t_i+1，i=1,2,...。虽然日程函数可用于创建任意时间序列，它通常用于生成某一类型 k 的循环事件 t̂_k，例如 k=IP 表示利息支付事件（全部事件列表见词典 https://github.com/actusfrf/actus-dictionary/blob/master/actus-dictionary-event.json）。该函数的输入构建如下：

- s = kANX，其中 kANX 为事件类型 k 的循环锚定日期（cycle anchor date）属性
- c = kCL，其中 kCL 为事件类型 k 的日程周期（schedule cycle）
- T 为日程结束日期（多数情况下即合约到期日）

其中，周期 kCL 的格式为 NPS：

- N 为整数
- P 为时间周期单位（D=日，W=周，M=月，Q=季度，H=半年，Y=年）
- S 为残段（stub）信息（+=长末期残段，−=短末期残段）

残段定义如下：

```
若 t_n−1 + c = T ∨ S='−'   则不适用残段修正
否则                        将 t_n 从日程中移除
```

此外，日程函数接受第四个可选的布尔参数 B，即 S(s,c,T,B)，用于表明日程结束日期 T 是否属于该日程。具体而言：

- B=T 表示 T 属于日程
- B=F 表示 T 不属于日程

日程时间序列 t̂_k 还可能受 EOF 与 BDC 惯例的影响，完整函数语法为 S(s,c,T,EOMC,BDC)。由于此类影响，日程时间序列可能不等距，换言之 t_i^k − t_i−1^k ≠ t_j^k − t_j−1^k（i≠j）。

注意，为简洁起见，本文档中将省略 EOMC 与 BDC 函数参数。

### 3.2. 数组日程

数组日程（Array Schedule）由向量值输入 ŝ=(s_0,s_1,...,s_m) 与 ĉ=(c_0,c_1,...,c_m) 定义到数组日程函数：

```
S(ŝ, ĉ, T) = (S(s_0, c_0, s_1 − c_0),
              S(s_1, c_1, s_2 − c_1), ...,
              S(s_m, c_m, T))
```

因此，数组日程是常规日程的泛化，二者在 m=1 时一致。与常规日程一样，EOMC 与 BDC 惯例在这里同样适用。

### 3.3. 月末移位惯例

对于起始时间 s 恰为天数不超过 30 的某月月末（例如 4 月 30 日）、且周期 c 为 1M 的整数倍的日程 t̂_k，属性 EOM 定义日程时间是落在各月的 30 日（同一日）还是 31 日（月末）。

更具体地说，仅当一个日程 t̂_k 满足以下条件时，EOM 才对其产生影响：

- s 是天数少于 31 天的月份（2 月、4 月等）的最后一天
- c = NPS，其中 P∈(M, Q, H 或 Y)

依照 DD（数据词典），EOM 可取以下值之一：

- EOM（EndOfMonth，月末）：时间 t_i（i=1,2,...,n−1）被移至相应月份的月末
- SD（SameDay，同一日）：时间 t_i（i=1,2,...,n−1）保持不变；但 2 月例外——若时间 s 的月内日号大于 2 月的天数，则移至 2 月的最后一天

### 3.4. 营业日移位惯例

一般而言，合约事件仅被安排在营业日。因此，BDC 惯例定义当日程时间 t_i（i=1,2,...,n−1）落在非营业日时如何移位：

- NULL：不移位
- SCF（Shift/Calculate following，先移后算·顺向）：事件被移至下一个非工作日。事件的计算在移位之后进行
- SCMF（Shift/Calculate modified following，先移后算·修正顺向）：事件被移至下一个非工作日。但如果次日落在下一个月，则取前一个非工作日。事件的计算在移位之后进行
- CSF（Calculate/Shift following，先算后移·顺向）：与 SCF 相同，但事件的计算在移位之前进行
- CSMF（Calculate/Shift modified following，先算后移·修正顺向）：与 SCMF 相同，但事件的计算在移位之前进行
- SCP（Shift/Calculate preceding，先移后算·逆向）：事件被移至前一个非工作日。事件的计算在移位之后进行
- SCMP（Shift/Calculate modified preceding，先移后算·修正逆向）：事件被移至前一个非工作日。但如果前一日落在上一个月，则取下一个非工作日。事件的计算在移位之后进行
- CSP（Calculate/Shift preceding，先算后移·逆向）：与 SCP 相同，但事件的计算在移位之前进行
- CSMP（Calculate/Shift modified preceding，先算后移·修正逆向）：与 SCMP 相同，但事件的计算在移位之前进行

### 3.5. 营业日历

某一天是否为营业日（参见上一节）由属性 CLDR 定义。此类惯例一般取决于各地区官方节假日历。营业日函数接口允许对某个 CLDR 判定任意时间 t 是否为营业日：

```
B : t ↦ {true, false}
```

其中 true 表示 t 是营业日，false 表示 t 是节假日。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 6 页] =====

例 9：两种标准 CLDR 实现如下：

- NoHoliday（默认）：每一个历日都是营业日
- MondayToFriday：星期一、星期二、星期三、星期四、星期五这五个工作日均为营业日

### 3.6. 年化分数惯例

利息收入及其他计算均基于年利率。因此，年化分数函数接口 Y 用于依照某种日计数惯例（DCC）计算任意两个时间 s 与 t（t>s）之间适用（年）利率的年分数：

```
Y : s, t, DCC ↦ R
```

注意，年化分数函数接口仅定义年化分数函数的结构，而不定义其实际实现或相应的 DCC。因此，任何 DCC 均可依照上述接口实现，从而支持用户自定义的年化分数函数。

为简洁起见，在不会引起混淆之处我们将省略 DCC 函数参数。

### 3.7. 合约角色符号惯例

合约的双方通过属性 CRID 与 CPID 定义。前者是最初创建合约的一方，后者则是交易对手。二者中 CRID/CPID 均可在合约中担任任何角色，更具体地说，在贷款（PAM）中可以是贷款方或借款方，在利率互换（SWAPS）中可以是固定利率收取方或支付方，等等。

CRID 的角色通过属性 CNTRL 定义。CPID 的角色则推导为合约中的对立方。除 CNTRL 外，各属性对 CRID（或 CPID）的角色保持中性。

另一方面，由 POF 生成的合约现金流以及某些状态对角色敏感。也就是说，从 CRID 的视角看，这些量表示的是债权（claim）或债务（obligation）。合约角色符号函数 R 把 CNTRL 属性映射为 +1（表示债权）或 −1（表示债务）：

```
R : CNTRL → {−1, +1}
```

将合约角色符号函数与现金流 x 相乘，即定义了该现金流的方向：

- x>0：x 从 CPID 流向 CRID
- x<0：x 从 CRID 流向 CPID

表 1 定义了合约角色符号函数的定义域（即属性 CNTRL 的取值范围）、含义以及函数映射到的合约角色符号。

| 取值 | 含义 | R |
|---|---|---|
| RPA | 实际头寸·资产（Real position asset） | +1 |
| RPL | 实际头寸·负债（Real position liability） | −1 |
| LG | 多头头寸（Long position） | +1 |
| ST | 空头头寸（Short position） | −1 |
| BUY | 保护买方（Protection buyer） | +1 |
| SEL | 保护卖方（Protection seller） | −1 |
| RFL | 收取第一（固定）腿（Receive first (or fixed) leg） | +1 |
| PFL | 支付第一（固定）腿（Pay first (or fixed) leg） | −1 |
| COL | 抵押品工具（Collateral instrument） | +1 |
| CNO | 净额结算工具（Close-out netting instrument） | +1 |
| GUA | 担保合约中的担保人（The guarantor in a Guarantee） | −1 |
| OBL | 担保合约中的被担保人（The obligee in a Guarantee） | +1 |
| UDL | 组合合约的标的（The underlying to a composed contract） | +1 |
| UDLP | 组合合约的标的·正号（The underlying to a composed contract with positive sign） | +1 |
| UDLM | 组合合约的标的·负号（The underlying to a composed contract with negative sign） | −1 |

表 1. 合约角色定义。

### 3.8. 年金金额函数

在年金合约（ANN）中，年金金额由借款方定期支付给贷款方。年金金额由本金偿还部分与利息部分组成，其数额的设定使得名义金额 n_t 在年金到期日 T 时被全额偿清。年金金额函数 A 按如下方式计算年金金额：

```
A(s, T, n, a, r) = (n + a) · [∏_i=1^m−1 (1 + r·Y(t_i, t_i+1))] / [1 + Σ_i=1^m−1 ∏_j=i^m−1 (1 + r·Y(t_j, t_j+1))]
```

其中 a 为截至时间 s 的应计利息，r 为实际利率，t_i（i=1,2,...,m）为满足 t_i∈t̂_PR ∧ t_i>s 的日程时间，m 为 t_i 的个数，t̂_PR 为 7.5 节所述年金合约的 PR 事件日程时间。

### 3.9. 规范合约支付函数

一份合约 x 的规范支付（canonical payoff）定义为在当前风险因子条件下求值的全部未来事件支付之和，即：

```
F(x, t) = Σ_{c∈C} c
```

其中 C = f(U_ev(x, t | {O_rf(i,s)=O_rf(i,t) ∀i ∧ s>t}))。

### 3.10. 结算货币汇率

有时金融合约以不同于计价货币（denomination currency）CUR 的另一种货币（即结算货币，settlement currency）CURS 进行结算。因此，支付额需乘以相应的汇率，该汇率推导如下：

```
X_CURS(t) = 1                          若 CURS==∅ ∨ CURS==CUR
           = CUR/f(t)                   否则
```

其中 f(t)=O_rf(concat(CUR,'/',CURS), t)。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 7 页] =====

## 4. 合约组合

组合合约（Combined Contracts，见分类体系）的支付由其子合约（child contracts，亦称标的工具 underlying instruments 或简称标的 underlyers）的某些量推导而来。一般地，此类子合约可以是任何 ACTUS 合约——基础（Basic）或组合（Combined）合约——以及任意数量的合约：单个合约或合约集合。事实上，现实中期权、互换、互换期权，以及任何类型的资产/按揭等支持证券（Asset/Mortgage/etc. backed securities）所表示的正是这样一类通过函数关系联结起来的、层次化的合约组合。这种组合方式提供了最大的灵活性，因而能够刻画任何现实世界的用例。本文将处于被引用层（即层级较低）的合约称为子合约（child contract），将引用方（即层级较高）的合约称为父合约（parent contract）。

ACTUS 词典定义了属性 CTST，它把子合约作为父合约属性集的一部分加以捕获。其中，属性 CTST 的类型为 ContractReference[]，ContractReference 是对子合约的引用（JSON 记法）：

```json
{
  "object": ,
  "type": ,
  "role":
}
```

更多信息请查阅词典（参见 https://github.com/actusfrf/actus-dictionary/blob/6e84435c70e1325e114c931badaa7e80b01a9a0d/actus-dictionary.json#L776）。

我们使用如下记法从 CTST 属性查询引用对象：

```
CTST^type_role(i)
```

其中 role 与 type 依据字段 type 与 role 的相应取值对 CTST 中的引用对象进行过滤。为简洁起见，我们将省略索引参数 i，该参数表明我们寻址的是被查询的第一个（通常也是唯一的）引用对象。

例 10（标的 MarketObject 引用）：例如期权合约的简单标的（Underlying）的 MarketObject 引用表示为 CTST^MarketObjectIdentifier_Underlying(1)，或以短形式表示为 CTST^MarketObjectIdentifier_Underlying。

例 11（第一条腿 Contract 引用）：例如互换（Swaps）合约中表示第一条腿（FirstLeg）的 Contract 对象表示为 CTST^Contract_FirstLeg(1)，或以短形式表示为 CTST^Contract_FirstLeg。

## 5. 风险因子观测器

金融合约的支付总是依赖于对其进行求值的情境（context），该情境由以下维度构成：交易对手、市场与行为因子。我们把这些金融合约所暴露于其中的因子称为风险因子（risk factors）。这表明此类因子是不确定性之源，因为金融合约只是引用这些因子，而其动态变化不受任何契约协议的控制。因此，此类因子必须被观测（observe），其在评估金融合约支付时的变化状态也必须被纳入考量。为此，我们考虑一个标准化接口 O_o(i,t,S,M)，它允许观测：

（1）若 o='rf'，某一风险因子 i 在任意时刻 t 的状态：

```
O_rf : i, t, S, M ↦ R
```

以及（2）若 o='ev'，契约性的但非日程的事件：

```
O_ev : i, k, t, S, M ↦ {e_t^k, e_s^k, ...}
```

风险因子观测器（Risk Factor Observer）接口的参数如下：

- i：被观测风险因子的标识符
- k：被观测事件的类型
- t：（事件后）观测风险因子的时间
- S：合约在时刻 t 的内部状态
- M：合约在时刻 t 的合约条款

注意，观测器接口仅定义实际观测函数的结构，而不定义其实际实现。因此，该接口允许观测函数的用户自定义实现，例如可以表示关于未来风险因子状态演化的任意假设，而这对任何类型的前瞻性分析都至关重要。

例 12（'rf'-观测器）：作为浮动利率贷款合约中浮动利率使用的、由市场驱动的 3 个月期美元 Libor 参照利率，可通过 O_rf(MarketObjectCodeRateReset, t) 在任意时刻 t 被观测。

例 13（'rf'-观测器）：按揭合约中未偿名义本金的不定期（提前）偿还可通过 O_ev(CID, PR, t) 在任意时刻 t 被观测。（译注：例 13 原文编号即为 'rf'，但依其内容为事件观测。）

为简洁起见，在不会引起混淆之处我们将省略 S 与 M 函数参数。

## 6. 子合约观测器

为评估组合合约的推导支付（derived payoff），我们考虑一个标准化接口 O_o，它允许在父合约层面观测：

（1）若 o='ev'，相对于时刻 t 的全部未来事件：

```
U_ev : i, t, a ↦ {e_v^k, e_w^l, ...}
```

其中 v,w>t，事件类型 k,l 依照子合约的日程；

（2）若 o='sv'，某一状态变量 x：

```
U_sv : i, t, x, a ↦ R
```

或（3）若 o='ca'，子合约的某一合约属性 x：

```
U_ca : i, x ↦ y
```

其中 y 为按 DD 所规定的相应属性值类型的变量。

子合约观测器（Child Contract Observer）接口的参数如下：

- i：被观测子合约的标识符
- t：对 o∈{ev,sv}，为应求取相应量的时间
- x：对 o∈{sv,ca}，为待求取的量
- a：对 o∈{ev,sv}，为求取量所附带条件的一组合约属性

注意，观测器接口仅定义实际观测函数的结构，而不定义其实际实现。因此，该接口允许观测函数的用户自定义实现，例如可使用任意数据结构。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 8 页] =====

例 14（'ev'-观测器）：CNTRL=PFL（即支付第一条腿）的 SWAPS 合约第一条腿（即 Role=FirstLeg 的子合约）相对于时刻 t 的未来事件，可按 U_ev(CTST^Contract_FirstLeg, t | {CNTRL=RPL}) 求值。

例 15（'sv'-观测器）：CNTRL=RFL（即收取第一条腿）的 SWAPS 合约第一条腿（即 Role=FirstLeg 的子合约）的状态变量 N_t 相对于时刻 t 的当前状态，可按 U_sv(CTST^Contract_FirstLeg, t, N_t | {CNTRL=RPA}) 求值。

例 16（'ca'-观测器）：OPTNS 合约的子合约 Child（即 Role=Underlying 的子合约）的合约属性 MOC，可按 U_ca(CTST^Contract_Underlying, MOC) 求值。

为简洁起见，在不会引起混淆之处我们将省略 x 与 a 函数参数。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 9 页] =====

## 7. 合约类型

### 7.1. PAM：到期还本（Principal At Maturity）

**PAM：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | t̂_AD=(t_0, t_1, ..., t_n) | 其中 t_i（i=1,2,...）为自定义输入 |
| IED | t_IED=IED |  |
| MD | t_MD=Md |  |
| PP | t̂_PP=∅（若 PPEF='N'）；((û,v̂)) 否则 | 其中 û=S(s, OPCL, T_MD)，v̂=O_ev(CID, PP, t)；s 取值见下方 |
| PY | t̂_PY=∅（若 PYTP='O'）；t̂_PP 否则 |  |
| FP | t̂_FP=∅（若 FER=∅ ∨ FER=0）；S(s, FECL, T_MD) 否则 | s 取值见下方 |
| PRD | t_PRD=PRD |  |
| TD | t_TD=TD |  |
| IP | t̂_IP=∅（若 IPNR=∅）；S(s, IPCL, T_MD) 否则 | s 取值见下方 |
| IPCI | t̂_IPCI=∅（若 IPCED=∅）；S(s, IPCL, IPCED) 否则 | s 取值见下方 |
| RR | t̂_RR=∅（若 RRANX=∅∧RRCL=∅）；t̂∖t̂_RRY 否则（若 RRNXT≠∅）；t̂ 否则 | 其中 t̂=S(s, RRCL, T_MD)，t_RRY=inf t∈t̂ 且 t>SD；s 取值见下方 |
| RRF | t_RRF=∅（若 RRANX=∅∧RRCL=∅）；inf t∈t̂ 且 t>SD 否则 | 其中 t̂=S(s, RRCL, T_MD)；s 取值见下方 |
| SC | t̂_SC=∅（若 SCEF='000'）；S(s, SCCL, T_MD) 否则 | s 取值见下方 |
| CE | t̂_CE=t(e_k) 且 Prf_t−≠Prf_t+，∀k |  |

其中各 s 的取值：

```
PP：  s = ∅             若 OPANX=∅ ∧ OPCL=∅
      s = IED+OPCL      否则若 OPANX=∅
      s = OPANX         否则

FP：  s = ∅             若 FEANX=∅ ∧ FECL=∅
      s = IED+FECL      否则若 FEANX=∅
      s = FEANX         否则

IP：  s = ∅             若 IPANX=∅ ∧ IPCL=∅
      s = IPCED         否则若 IPCED≠∅
      s = IED+IPCL      否则若 IPANX=∅
      s = IPANX         否则

IPCI：s = ∅             若 IPANX=∅ ∧ IPCL=∅
      s = IED+IPCL      否则若 IPANX=∅
      s = IPANX         否则

RR：  s = IED+RRCL      若 RRANX=∅
      s = RRANX         否则

RRF： s = IED+RRCL      若 RRANX=∅
      s = RRANX         否则

SC：  s = ∅             若 SCANX=∅ ∧ SCCL=∅
      s = IED+SCCL      否则若 SCANX=∅
      s = SCANX         否则
```

**PAM：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD |  |
| N_t | N_t0=0.0（若 IED>t_0）；R(CNTRL)×NT 否则 |  |
| Ipnr | Ipnr_t0=0.0（若 IED>t_0）；IPNR 否则 |  |
| Ipac | Ipac_t0=0.0（若 IPNR=∅）；Y(t_IP−, t_0)×N_t0×Ipnr_t0 否则 | 其中 t_IP−=sup t∈t̂_IP 且 t<t_0 |
| Feac | Feac_t0=0.0（若 FER=∅）；Y(t_FP−, t_0)×N_t0×FER 否则（若 FEB='N'，则以 Y(t_FP−,t_FP+) 相除） | 其中 t_FP−=sup t∈t̂_FP 且 t<t_0；t_FP+=inf t∈t̂_FP 且 t>t_0（原文公式排版受损，精确形式见原文档） |
| Nsc | Nsc_t0=SCIXSD（若 SCEF='[x]N[x]'）；1.0 否则 |  |
| Isc | Isc_t0=SCIXSD（若 SCEF='I[x][x]'）；1.0 否则 |  |
| Prf | Prf_t0=PRF |  |
| Sd | Sd_t0=t_0 |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 10 页] =====

（上接上页）

**PAM：状态转移函数与支付函数**

**AD**（分析日期事件）：

```
POF：0.0
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Sd_t+   = t
```

**IED**（初始交换事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (−1) × (NT + PD_IED)
STF：N_t+   = 0.0（若 IPNR=∅）；IPNR 否则
     Ipac_t+ = IPAC（若 IPAC≠∅）
              y×N_t+×Ipnr_t+（若 IPANX≠∅ ∧ IPANX<t）
              0.0 否则
     Sd_t+   = t
     其中 y=Y(IPANX, t)
```

**MD**（到期事件）：

```
POF：X_CURS(t)/CUR × (Nsc_t− × N_t− + Isc_t− × Ipac_t− + Feac_t−)
STF：N_t+   = 0.0
     Ipac_t+ = 0.0
     Feac_t+ = 0.0
     Sd_t+   = t
```

**PP**（提前偿还事件）：

```
POF：X_CURS(t)/CUR × f(O_ev(CID, PP, t))
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     N_t+   = N_t− − f(O_ev(CID, PP, t))
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**PY**（提前还息/ penalty 事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × PYRT                 若 PYTP='A'
     c × PYRT                                        若 PYTP='N'
     c × max(0, Ipnr_t− − O_rf(RRMO, t))             若 PYTP='I'
     其中 c = X_CURS(t)/CUR × R(CNTRL) × Y(Sd_t−, t) × N_t−
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1
===== [原文第 11 页] =====

（上接上页）

**FP**（费用支付事件）：

```
POF：R(CNTRL) × c                                       若 FEB='A'
     c × (Y(Sd_t−, t) × N_t− + Feac_t−)                 若 FEB='N'
     其中 c = X_CURS(t)/CUR × FER
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = 0.0
     Sd_t+   = t
```

**PRD**（提前赎回/Pre-Redemption 事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (−1) × (P_PRD + Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−)
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

PRD 事件后 N_t+ = 0.0，Ipac_t+ = 0.0。

**TD**（终止事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (P_TD + Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−)
STF：Feac_t+ = 0.0
     Ipnr_t+ = 0.0
     Ipac_t+ = 0.0
     Sd_t+   = t
```

**IP**（利息支付事件）：

```
POF：X_CURS(t)/CUR × Isc_t− × (Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−)
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
     N_t+ = N_t− + Ipac_t− + Y(Sd_t−, t) × N_t− × Ipnr_t−
     Ipac_t+ = 0.0
```

**IPCI**（利息资本化事件）：

```
POF：0.0
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**RR**（利率重置事件）：

```
POF：0.0
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = min(max(Ipnr_t− + Δr, RRLF), RRLC)
     Sd_t+   = t
     其中 Δr = min(max(O_rf(RRMO, t) × RRMLT + RRSP − Ipnr_t−, RRPF), RRPC)
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**RRF**（利率重置后生效事件）：

```
POF：0.0
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = RRNXT
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 12 页] =====

（上接上页）

**SC**（规模调整事件）：

```
POF：0.0
STF：Nsc_t+ = Nsc_t−（若 SCEF=[x]0[x]）
            (O_rf(SCMO, t) − SCIED)/SCIED 否则
     Isc_t+ = Isc_t−（若 SCEF=0[x][x]）
            (O_rf(SCMO, t) − SCIED)/SCIED 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**CE**（信用事件）：POF=0.0；STF=STF_AD_PAM()。

### 7.2. LAM：线性摊销（Linear Amortizer）

**LAM：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | t̂_PR=S(s, PRCL, T_MD, F) | s 取值见下方 |
| MD | t_MD=Md_t0 |  |
| PP | 同 PAM |  |
| PY | 同 PAM |  |
| FP | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | 同 PAM |  |
| IPCI | 同 PAM |  |
| IPCB | t̂_IPCB=∅（若 IPCB≠'NTL'）；S(s, IPCBCL, T_MD) 否则 | s 取值见下方 |
| RR | 同 PAM |  |
| RRF | 同 PAM |  |
| SC | 同 PAM |  |
| CE | 同 PAM |  |

其中：

```
PR：   s = ∅             若 PRANX=∅ ∧ PRCL=∅
       s = IED+PRCL      否则若 PRANX=∅
       s = PRANX         否则

IPCB： s = ∅             若 IPCBANX=∅ ∧ IPCBCL=∅
       s = IED+IPCBCL    否则若 IPCBANX=∅
       s = IPCBANX       否则
```

**LAM：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；t−+ceil(PRNXT/NT)×PRCL 否则 | 其中 t− 取值见下方 |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Nsc | 同 PAM |  |
| Isc | 同 PAM |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |
| Prnxt | Prnxt_t0=PRNXT（若 PRNXT≠∅）；NT×(ceil(Y(s,T_MD)/PRCL)−1) 否则 | 其中 s 取值见下方 |
| Ipcb | Ipcb_t0=0.0（若 t_0<IED）；R(CNTRL)×NT（否则若 IPCB='NT'）；R(CNTRL)×IPCBA 否则 |  |

Md 与 Prnxt 中 t−、s 的取值：

```
t− = PRANX        若 PRANX≠∅ ∧ PRANX≥t_0
     IED+PRCL     否则若 IED+PRCL≥t_0
     sup t∈t̂_PR 且 t<t_0 否则

s  = PRANX        若 PRANX≠∅ ∧ PRANX>t_0
     IED+PRCL     否则若 PRANX=∅ ∧ IED+PRCL>t_0
     t−           否则
```

其中 t−=sup t∈t̂_PR 且 t<t_0。

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 13 页] =====

（上接上页）

**LAM：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | POF_IED_PAM() | 见下方 |
| PR | 见下方 | 见下方 |
| MD | POF_MD_PAM() | 见下方 |
| PP | POF_PP_PAM() | 见下方 |
| PY | POF_PY_PAM() | 见下方 |
| FP | POF_FP_PAM() | 见下方 |
| PRD | 见下方 | 见下方 |
| TD | 见下方 | STF_TD_PAM() |
| IP | 见下方 | STF_IP_PAM() |
| IPCI | POF_IPCI_PAM() | 见下方 |
| IPCB | 0.0 | 见下方 |
| RR | POF_RR_PAM() | 见下方 |
| RRF | POF_RRF_PAM() | 见下方 |
| SC | POF_SC_PAM() | STF_SC_LAM() |
| CE | POF_CE_PAM() | STF_AD_PAM() |

**IED**：

```
STF：N_t+   = R(CNTRL) × NT
     Ipnr_t+ = IPNR
     Ipac_t+ = IPAC（若 IPAC≠∅）
              y×N_t+×Ipnr_t+（若 IPANX≠∅ ∧ IPANX<t）
              0.0 否则
     Sd_t+   = t
     Ipcb_t+ = R(CNTRL)×NT（若 IPCB='NT'）；R(CNTRL)×IPCBA 否则
```

**PR**（本金偿还事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × Nsc_t− × Prnxt_t−
STF：N_t+   = N_t− − R(CNTRL) × Prnxt_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**MD**：

```
STF：N_t+   = 0.0
     Ipac_t+ = 0.0
     Feac_t+ = 0.0
     Ipcb_t+ = 0.0
     Sd_t+   = t
```

**PP**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     N_t+   = N_t− − f(O_ev(CID, PP, t))
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 14 页] =====

（上接上页）

**PY**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**FP**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = 0.0
     Sd_t+   = t
```

**PRD**：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (−1) × (P_PRD + Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−)
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**TD**：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (P_TD + Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−)
STF：STF_TD_PAM()
```

**IP**：

```
POF：X_CURS(t)/CUR × Isc_t− × (Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−)
STF：N_t+   = N_t− + Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Ipac_t+ = 0.0
     Sd_t+   = t
```

**IPCI**：

```
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
     Ipcb_t+ = N_t−
```

**IPCB**（利息本金化边界/重设事件）：

```
POF：0.0
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**RR**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = min(max(Ipnr_t− + Δr, RRLF), RRLC)
     Sd_t+   = t
     其中 Δr = min(max(O_rf(RRMO, t) × RRMLT + RRSP − Ipnr_t−, RRPF), RRPC)
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 15 页] =====

（上接上页）

**RRF**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = RRNXT
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**SC**：POF_SC_PAM()；STF 见 PAM 中 SC，并以 Ipcb_t− 替换相应本金状态项。

**CE**：POF_CE_PAM()；STF_AD_PAM()。

### 7.3. LAX：异型线性摊销（Exotic Linear Amortizer）

**LAX：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | 见下方 |  |
| MD | 同 PAM |  |
| PI | 见下方 |  |
| PRF | t̂_PRF=ARPRANX |  |
| PP | 同 PAM |  |
| PY | 同 PAM |  |
| FP | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | t̂_IP=S(ARIPANX, ARIPCL, Md_t0) |  |
| IPCI | 同 PAM |  |
| IPCB | 同 LAM |  |
| RR | 见下方 |  |
| RRF | 见下方 |  |
| SC | 同 PAM |  |
| CE | 同 PAM |  |

PR、PI、RR、RRF 均以数组日程定义：

```
PR：  t̂_PR = {t_s^1, t_s^2, ..., t_s^i, ...}（若 ARPRCL=∅）
            s_1 ∪ s_2 ∪ ... ∪ s_i ∪ ... 否则
      其中 Ĉ = {c_1, c_2, ..., c_n}
      s_i = S(ARPRANX_i, Ĉ_i, ARPRANX_(i+1))，i ∈ {1,2,...,|ARPRANX|−1}（若 ARINCDEC='DEC'）
      n = |ARPRANX|，c_k = ARPRCL ∀k
      Ĉ_i = ARPRCL（若 |ARPRCL|=|ARPRANX|）；Ĉ（否则）
      T_i = ARPRANX_(i+1)（若 i<|ARPRANX|）；t 否则

PI：  同 PR，但 ARINCDEC='INC'，且以 ARIPANX/ARIPCL 替代 ARPRANX/ARPRCL

RR：  同 PR 形式，但以 ARRRANX/ARRRCL 替代，且 ARFIXVAR='V'

RRF： 同 RR 形式，但 ARFIXVAR='F'
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 16 页] =====

（上接上页）

**LAX：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；inf t>t_0 且 N(t)=0 否则 | 其中 N(t) 取值见下方 |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Nsc | 同 PAM |  |
| Isc | 同 PAM |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |
| Prnxt | Prnxt_t0=0.0（若 t_0≥ARPRANX_1）；ARPRNXT_i 否则（其中 i=sup k∈N 且 ARPRANX_k<t_0） |  |
| Ipcb | 同 LAM |  |

Md 中 N(t) 与 s_i、Ĉ、T_i 定义如下：

```
N(t) = NT + Σ_i=1^n(t) (−1)^k ARPRNXT_i / |s_i|_k    （若 |ARPRANX|>1）
       其中 n(t) = sup k∈N 且 ARPRANX_k < t（若 t<max(ARPRANX)）
       k_i = 0（若 ARINCDEC_i='INC'）；1 否则

s_i  = {ARPRANX_i}（若 ARPRCL=∅）
       S(ARPRANX_i, Ĉ_i, T_i) 否则

T_i  = ARPRANX_(i+1)（若 i<|ARPRANX|）；t 否则

Ĉ   = ARRRCL（若 |ARRRCL|=|ARRRANX|）；{c_1,c_2,...,c_n} 否则
```

**LAX：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | POF_IED_PAM() | STF_IED_LAM() |
| PR | POF_PR_LAM() | STF_PR_LAM() |
| MD | POF_MD_PAM() | STF_MD_LAM() |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 17 页] =====

（上接上页）

**PI**（本金增减事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (−1) × Nsc_t− × Prnxt_t−
STF：N_t+   = N_t− + R(CNTRL) × Prnxt_t−
     Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Prnxt_t+ = ARPRNXT_i
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**PRF**（本金增减生效事件）：

```
POF：0.0
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Sd_t+   = t
     其中 i = sup k∈N 且 ARPRANX_k = t
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

其余事件：

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| PP | POF_PP_PAM() | STF_PP_LAM() |
| PY | POF_PY_PAM() | STF_PY_LAM() |
| FP | POF_FP_PAM() | STF_FP_LAM() |
| PRD | POF_PRD_LAM() | STF_PRD_LAM() |
| TD | POF_TD_LAM() | STF_TD_PAM() |
| IP | POF_IP_LAM() | STF_IP_PAM() |
| IPCI | POF_IPCI_PAM() | STF_IPCI_LAM() |
| IPCB | POF_IPCB_LAM() | STF_IPCB_LAM() |

**RR**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = min(max(Ipnr_t− + Δr, RRLF), RRLC)
     Sd_t+   = t
     其中 Δr = min(max(O_rf(RRMO, t) × RRMLT + ARRATE_i − Ipnr_t−, RRPF), RRPC)
     i = sup k∈N 且 ARPRANX_k = t
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**RRF**：

```
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = ARRATE_i
     Sd_t+   = t
     其中 i = sup k∈N 且 ARRRANX_k = t
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**SC**：POF_SC_PAM()；STF_SC_LAM()。
**CE**：POF_CE_PAM()；STF_AD_PAM()。

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 18 页] =====

### 7.4. NAM：负摊销（Negative Amortizer）

**NAM：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | 同 LAM |  |
| MD | 同 PAM |  |
| PP | 同 PAM |  |
| PY | 同 PAM |  |
| FP | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | t̂_IP=(û,v̂) | 其中 û、v̂、r 见下方 |
| IPCI | 同 PAM |  |
| IPCB | 同 LAM |  |
| RR | 同 PAM |  |
| RRF | 同 PAM |  |
| SC | 同 PAM |  |
| CE | 同 PAM |  |

其中：

```
r   = IPCED（若 IPCED≠∅）；IPANX 否则（若 IPANX≠∅）
û   = ∅（若 IPANX=∅ ∧ IPCL=∅）
     S(r, IPCL, T) 否则（若 IPCED≠∅ ∧ IPCED≥T）
     ∅ 否则（若 IPCL≠∅）
v̂   = S(s, PRCL, T_MD)
     其中 T = s − PRCL
     s = IED+PRCL（若 PRANX=∅）；PRANX 否则
```

**NAM：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；t−+n×PRCL 否则 | 其中 n、t− 见下方 |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Nsc | 同 PAM |  |
| Isc | 同 PAM |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |
| Prnxt | Prnxt_t0=R(CNTRL)×PRNXT |  |
| Ipcb | 同 LAM |  |

Md 中 n 与 t−：

```
n  = ceil((PRNXT − NT) / (Y(t−, t−+PRCL) × IPNR))

t− = PRANX（若 PRANX≠∅ ∧ PRANX≥t_0）
     IED+PRCL（否则若 IED+PRCL≥t_0）
     sup t∈t̂_PR 且 t<t_0 否则
```

**NAM：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | POF_IED_PAM() | STF_IED_LAM() |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 19 页] =====

（上接上页）

**PR**：

```
POF：X_CURS(t)/CUR × Nsc_t− × (Prnxt_t− − Ipac_t− − Feac_t− − Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−)
STF：N_t+   = N_t− − (Prnxt_t− − Ipac_t+)
     Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipcb_t+ = Ipcb_t−（若 IPCB≠'NT'）；N_t+ 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

其余事件：

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| MD | POF_MD_PAM() | STF_MD_LAM() |
| PP | POF_PP_PAM() | STF_PP_LAM() |
| PY | POF_PY_PAM() | STF_PY_LAM() |
| FP | POF_FP_PAM() | STF_FP_LAM() |
| PRD | POF_PRD_LAM() | STF_PRD_LAM() |
| TD | POF_TD_LAM() | STF_TD_PAM() |
| IP | POF_IP_LAM() | STF_IP_PAM() |
| IPCI | POF_IPCI_PAM() | STF_IPCI_LAM() |
| IPCB | POF_IPCB_LAM() | STF_IPCB_LAM() |
| RR | POF_RR_PAM() | STF_RR_LAM() |
| RRF | POF_RRF_PAM() | STF_RRF_LAM() |
| SC | POF_SC_PAM() | STF_SC_LAM() |
| CE | POF_CE_PAM() | STF_AD_PAM() |

### 7.5. ANN：年金（Annuity）

**ANN：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | 同 LAM |  |
| MD | 同 PAM |  |
| PP | 同 PAM |  |
| PY | 同 PAM |  |
| FP | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | 同 NAM |  |
| IPCI | 同 PAM |  |
| IPCB | 同 LAM |  |
| RR | 同 PAM |  |
| RRF | 同 PAM |  |
| SC | 同 PAM |  |
| CE | 同 PAM |  |

**ANN：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | 同 NAM |  |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Nsc | 同 PAM |  |
| Isc | 同 PAM |  |
| Prf | 同 PAM |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 20 页] =====

（上接上页）

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Sd | 同 PAM |  |
| Prnxt | Prnxt_t0=R(CNTRL)×PRNXT（若 PRNXT≠∅）；R(CNTRL)×(NT+Ipac_t0)/n 否则 | 其中 n=|t̂|，|a| 表示集合 a 的基数 |
| Ipcb | 同 LAM |  |

**ANN：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | POF_IED_PAM() | STF_IED_LAM() |
| PR | POF_PR_NAM() | STF_PR_NAM() |
| MD | POF_MD_PAM() | STF_MD_LAM() |
| PP | POF_PP_PAM() | STF_PP_LAM() |
| PY | POF_PY_PAM() | STF_PY_LAM() |
| FP | POF_FP_PAM() | STF_FP_LAM() |
| PRD | POF_PRD_LAM() | STF_PRD_LAM() |
| TD | POF_TD_LAM() | STF_TD_PAM() |
| IP | POF_IP_LAM() | STF_IP_PAM() |
| IPCI | POF_IPCI_PAM() | STF_IPCI_LAM() |
| IPCB | POF_IPCB_LAM() | STF_IPCB_LAM() |

**RR**：

```
POF：POF_RR_PAM()
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = min(max(Ipnr_t− + Δr, RRLF), RRLC)
     Prnxt_t+ = A(t, Md_t+, N_t+, Ipac_t+, Ipnr_t+)
     Sd_t+   = t
     其中 Δr = min(max(O_rf(RRMO, t) × RRMLT + RRSP − Ipnr_t−, RRPF), RRPC)
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**RRF**：

```
POF：POF_RRF_PAM()
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × Ipcb_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Ipnr_t+ = RRNXT
     Prnxt_t+ = A(t, Md_t+, N_t+, Ipac_t+, Ipnr_t+)
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**SC**：POF_SC_PAM()；STF_SC_LAM()。
**CE**：POF_CE_PAM()；STF_AD_PAM()。

### 7.6. CLM：通知拆放（Call Money）

**CLM：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | 同 PAM |  |
| FP | 同 PAM |  |
| IP | t_IP=Md_t0 |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1
===== [原文第 21 页] =====

（上接上页）

| 事件 | 日程 | 说明 |
|---|---|---|
| IPCI | t̂_IPCI=∅（若 IPNR=∅）；S(s, IPCL, Md_t0) 否则 | 其中 s=IPANX（若 IPANX≠∅）；IED+IPCL 否则 |
| RR | 同 PAM |  |
| RRF | 同 PAM |  |
| CE | 同 PAM |  |

**CLM：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；s 否则（若 O_ev(CID, t_0)≠{}）；t_max 否则 | 其中 s=sup t∈τ(O_ev(CID, t_0)) |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**CLM：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | X_CURS(t)/CUR × R(CNTRL) × (−1) × NT | STF_IED_PAM() |
| PR | POF_PR_PAM() | STF_PR_PAM() |
| FP | POF_FP_PAM() | STF_FP_PAM() |

**IP**：

```
POF：X_CURS(t)/CUR × (Ipac_t− + Feac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−)
STF：Ipac_t+ = 0.0
     Sd_t+   = t
```

其余事件：

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| IPCI | POF_IPCI_PAM() | STF_IPCI_PAM() |
| RR | POF_RR_PAM() | STF_RR_PAM() |
| RRF | POF_RRF_PAM() | STF_RRF_PAM() |
| CE | POF_CE_PAM() | STF_AD_PAM() |

### 7.7. UMP：未定期限形态（Undefined Maturity Profile）

**UMP：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | t̂_PR=O_ev(CID, i, t_0) | 其中 i∈{PR, PI} |
| FP | 同 PAM |  |
| IPCI | t̂_IPCI=∅（若 IPNR=∅）；S(s, IPCL, Md_t0) 否则 | 其中 s=IPANX（若 IPANX≠∅）；IED+IPCL 否则 |
| RR | 同 PAM |  |
| RRF | 同 PAM |  |
| CE | 同 PAM |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 22 页] =====

（上接上页）

**UMP：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=s（若 O_ev(CID, t_0)≠{}）；t_max 否则 | 其中 s=sup_{i∈{PR,PI}, t∈τ(O_ev(CID, i, t_0))} t |
| N_t | 同 PAM |  |
| Ipnr | 同 PAM |  |
| Ipac | 同 PAM |  |
| Feac | 同 PAM |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**UMP：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_PAM() |
| IED | POF_IED_CLM() | STF_IED_PAM() |

**PR**：

```
POF：f(e_t^PR)
STF：Ipac_t+ = Ipac_t− + Y(Sd_t−, t) × Ipnr_t− × N_t−
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t−, t)/Y(t−, t+) × FER 否则
     N_t+   = N_t− − f(e_t^PR)
     Sd_t+   = t
```

其余事件：

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| FP | POF_FP_PAM() | STF_FP_PAM() |
| IPCI | POF_IPCI_PAM() | STF_IPCI_PAM() |
| RR | POF_RR_PAM() | STF_RR_PAM() |
| RRF | POF_RRF_PAM() | STF_RRF_PAM() |
| CE | POF_CE_PAM() | STF_AD_PAM() |

### 7.8. CSH：现金（Cash）

**CSH：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |

**CSH：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| N_t | N_t0=R(CNTRL)×NT |  |
| Sd | 同 PAM |  |

**CSH：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | Sd_t+ = t |

### 7.9. STK：股票（Stock）

**STK：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| DV(fix) | t_DV(fix)=∅（若 DVNP=∅）；DVANX 否则 |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 23 页] =====

（上接上页）

| 事件 | 日程 | 说明 |
|---|---|---|
| DV | t̂_DV=∅（若 DVANX=∅∧DVCL=∅）；S(s, DVCL, t_max) 否则 | 其中 s=DVANX（若 DVNP=∅）；DVANX+DVCL 否则 |
| CE | 同 PAM |  |

**STK：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**STK：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | Sd_t+ = t |
| PRD | X_CURS(t)/CUR × R(CNTRL) × P_PRD | Sd_t+ = t |
| TD | X_CURS(t)/CUR × R(CNTRL) × P_TD | Sd_t+ = t |
| DV(fix) | X_CURS(t)/CUR × R(CNTRL) × DVNP | Sd_t+ = t |
| DV | X_CURS(t)/CUR × R(CNTRL) × O_rf(concat(CID, "-DV"), t) | Sd_t+ = t，其中 concat(x,y,z) 表示字符串拼接函数 |
| CE | POF_CE_PAM() | STF_AD_STK() |

### 7.10. COM：商品（Commodity）

**COM：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 STK |  |
| TD | 同 STK |  |

**COM：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Sd | 同 STK |  |

**COM：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_STK() |
| PRD | POF_PRD_STK() | STF_PRD_STK() |
| TD | POF_PRD_STK() | STF_PRD_STK() |

### 7.11. FXOUT：外汇直接远期（Foreign Exchange Outright）

**FXOUT：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| STD | t_STD=∅（若 DS='D'）；Md_t0 否则 |  |
| STD(1) | t_STD=∅（若 DS='S'）；Md_t0 否则 |  |
| STD(2) | t_STD=∅（若 DS='S'）；Md_t0 否则 |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 24 页] =====

（上接上页）

| 事件 | 日程 | 说明 |
|---|---|---|
| CE | 同 PAM |  |

**FXOUT：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 STD=∅）；STD 否则 |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**FXOUT：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_STK() |
| PRD | POF_PRD_STK() | STF_PRD_STK() |
| TD | POF_TD_STK() | STF_TD_STK() |

**STD**（交割事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (NT − O_rf(i, Md_t) × NT2)
STF：Sd_t+ = t
     其中 i = concat(CUR2, "/", CUR)，concat(x,y,z) 表示字符串拼接函数
```

**STD(1)**（第一腿交割）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × NT
STF：Sd_t+ = t
```

**STD(2)**（第二腿交割）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (−1) × NT2
STF：Sd_t+ = t
```

**CE**：POF_CE_PAM()；STF_CD_STK()。（译注：原文此处印作 STF_CD_STK()，疑为 STF_AD_STK() 之误。）

### 7.12. SWPPV：普通型利率互换（Plain Vanilla Interest Rate Swap）

**SWPPV：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IED | 同 PAM |  |
| PR | 同 PAM |  |
| IP | t̂_IP=∅（若 DS='D'）；Md_t0 否则若 IPCL=∅；S(s, IPCL, Md_t0) 否则 | 其中 s=IPANX（若 IPANX≠∅）；IED+IPCL 否则 |
| IP(fix) | t̂_IP(fix)=∅（若 DS='S'）；Md_t0 否则若 IPCL=∅；S(s, IPCL, Md_t0) 否则 |  |
| IP(var) | t̂_IP(var)=∅（若 DS='S'）；Md_t0 否则若 IPCL=∅；S(s, IPCL, Md_t0) 否则 |  |
| RR | t̂_RR=S(s, RRCL, Md_t0) | 其中 s=RRANX（若 RRANX≠∅）；IED+RRCL 否则 |
| CE | 同 PAM |  |

**SWPPV：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | 同 PAM |  |
| N_t | 同 PAM |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 25 页] =====

（上接上页）

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Ipnr | Ipnr_t0=0.0（若 IED>t_0）；IPNR2 否则 |  |
| Ipac | Ipac_t0=IPAC（若 IPAC≠∅）；Y(t−, t_0)×N_t0×(IPNR−Ipnr_t0) 否则 | 其中 t−=sup_{t∈t̂_IP, t<t_0} t |
| Ipac1 | Ipac1_t0=Y(t−, t_0)×N_t0×IPNR | 其中 t−=sup_{t∈t̂_IP, t<t_0} t |
| Ipac2 | Ipac2_t0=Y(t−, t_0)×N_t0×Ipnr_t0 | 其中 t−=sup_{t∈t̂_IP, t<t_0} t |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**SWPPV：状态转移函数与支付函数**

**AD**：

```
POF：POF_AD_PAM()
STF：Ipac_t+  = Y(Sd_t−, t) × N_t0 × (IPNR − Ipnr_t0)
     Ipac1_t+ = Y(Sd_t−, t) × N_t0 × IPNR
     Ipac2_t+ = Y(Sd_t−, t) × N_t0 × Ipnr_t0
     Sd_t+   = t
```

**IED**：

```
POF：0.0
STF：N_t+   = R(CNTRL) × NT
     Ipac_t+ = 0.0
     Ipac1_t+ = 0.0
     Ipac2_t+ = 0.0
     Ipnr_t+ = IPNR2
     Sd_t+   = t
```

**PR**：

```
POF：0.0
STF：N_t+ = 0.0
     Ipnr_t+ = 0.0
     Sd_t+ = t
```

**PRD**：

```
POF：POF_PRD_STK()
STF：Ipac_t+  = Y(Sd_t−, t) × N_t0 × (IPNR − Ipnr_t0)
     Ipac1_t+ = Y(Sd_t−, t) × N_t0 × IPNR
     Ipac2_t+ = Y(Sd_t−, t) × N_t0 × Ipnr_t0
     Sd_t+   = t
```

**TD**：

```
POF：POF_TD_STK()
STF：N_t+ = 0.0
     Ipac_t+ = 0.0
     Ipac1_t+ = 0.0
     Ipac2_t+ = 0.0
     Ipnr_t+ = 0.0
     Sd_t+ = t
```

**IP**：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (Ipac_t− + Y(Sd_t−, t) × (IPNR − Ipnr_t−) × N_t−)
STF：Ipac_t+ = 0.0
     Sd_t+   = t
```

**IP(fix)**（固定腿利息支付）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (Ipac1_t− + Y(Sd_t−, t) × IPNR × N_t−)
STF：Ipac1_t+ = 0.0
     Sd_t+   = t
```

**IP(var)**（浮动腿利息支付）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (Ipac2_t− − Y(Sd_t−, t) × Ipnr_t− × N_t−)
STF：Ipac2_t+ = 0.0
     Sd_t+   = t
```

**RR**：

```
POF：POF_RR_PAM()
STF：Ipac_t+  = Y(Sd_t−, t) × N_t0 × (IPNR − Ipnr_t0)
     Ipac1_t+ = Y(Sd_t−, t) × N_t0 × IPNR
     Ipac2_t+ = Y(Sd_t−, t) × N_t0 × Ipnr_t0
     Ipnr_t+ = RRMLT × O_rf(RRMO, t) + RRSP
     Sd_t+   = t
```

**CE**：POF_CE_PAM()；STF_AD_SWPPV()。

### 7.13. SWAPS：互换（Swap）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 26 页] =====

**SWAPS：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | 见下方聚合事件定义 |  |
| CE | 同 PAM |  |

IP 聚合事件日程定义：

```
IP：  {e_t^k,1} ∪ {e_s^l,2}（若 DS='D'）
      {e_t^k,1} + {e_s^l,2} 否则

      其中 {e_t^k,1} = U_ev(CTST^Contract_FirstLeg, t_0 | {CNTRL=r(1)})
           {e_s^l,2} = U_ev(CTST^Contract_SecondLeg, t_0 | {CNTRL=r(2)})
           {e_t^k,1} + {e_s^l,2} = U_t ⊎ V_s
           U_t = {e_t^k,1} ⊎ {e_s^l,2}
           V_s = {x_t^k + y_s^l}
      且对任意两个事件 x_t^k ∈ {e_t^k,1}、y_s^l ∈ {e_s^l,2} 有：
           x_t^k = y_s^l ⟺ t=s ∧ k=l，⊎ 为去重并集算子（distinct union-operator），
           x_t^k + y_s^l = z_τ^m（其中 τ=t=s，m=k=l）∈ {IED, IP, PR}
      上式表明，类型为 IED、IP 或 PR 的任何两个同余事件被合并为一个新的聚合事件
      （见下方支付函数与状态转移函数）。

r(1) = RPA（若 CNTRL=RFL）；RPL 否则
r(2) = RPL（若 CNTRL=RFL）；RPA 否则
```

**SWAPS：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=max(U_sv(CTST^Contract_FirstLeg, t_0, T_md), U_sv(CTST^Contract_SecondLeg, t_0, T_md)) |  |
| Ipac | Ipac_t0=U_sv(CTST^Contract_FirstLeg, t_0, Ipac | {CNTRL=r(1)}) + U_sv(CTST^Contract_SecondLeg, t_0, Ipac | {CNTRL=r(2)}) | 其中 r(1)、r(2) 同上 |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**SWAPS：状态转移函数与支付函数**

**AD**：

```
POF：POF_AD_PAM()
STF：Ipac_t+ = U_sv(CTST^Contract_FirstLeg, t, Ipac | {CNTRL=r(1)})
             + U_sv(CTST^Contract_SecondLeg, t, Ipac | {CNTRL=r(2)})
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t−, t)/Y(t−, t+) × FER 否则
     Sd_t+   = t
```

**PRD**：

```
POF：X_CURS(t)/CUR × ((−1) × P_PRD
             + U_sv(CTST^Contract_SecondLeg, t, Ipac | {CNTRL=r(2)})
             + U_sv(CTST^Contract_FirstLeg, t, Ipac | {CNTRL=r(1)})
             + U_sv(CTST^Contract_SecondLeg, t, Ipac | {CNTRL=r(2)}))
STF：Ipac_t+ = 0.0
     Sd_t+   = t
```

**TD**：

```
POF：X_CURS(t)/CUR × (P_TD
             + U_sv(CTST^Contract_FirstLeg, t, Ipac | {CNTRL=r(1)})
             + U_sv(CTST^Contract_SecondLeg, t, Ipac | {CNTRL=r(2)}))
STF：Ipac_t+ = 0.0
     Sd_t+   = t
```

**IP**（聚合事件）：

```
POF：f(x_τ^m) + f(y_τ^m)  （对聚合事件 z_τ^m，按子合约事件分别求值后求和）
STF：Ipac_t+ = U_sv(CTST^Contract_FirstLeg, t, Ipac | {CNTRL=r(1)})
             + U_sv(CTST^Contract_SecondLeg, t, Ipac | {CNTRL=r(2)})
     Sd_t+   = t
```

**CE**：POF_CE_PAM()；STF_AD_SWAPS()。

### 7.14. CAPFL：利率上限/下限（Cap-Floor）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1
===== [原文第 27 页] =====

**CAPFL：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| IP | {e_t^k}={x_t^k + y_s^l} | 适用于全部满足下列条件的事件：x_t^k ∈ U_ev(CTST^Contract_Underlying, t_0 | {CNTRL=RPA})，y_s^l ∈ U_ev(CTST^Contract_Underlying, t_0 | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF})，且 t=s ∧ k=l=IP。也就是说，把子合约日程中同余的两个事件——一次在未定义 RRLC、RRLF 的条件下求值，另一次在定义了这两个属性的条件下求值——中类型为 IP 的事件合并为一个新的聚合事件（见下方支付函数与状态转移函数）。 |
| CE | 同 PAM |  |

**CAPFL：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=max(U_sv(CTST^Contract_Underlying, t_0, T_md | {CNTRL=RPA}), U_sv(CTST^Contract_Underlying, t_0, T_md | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF})) |  |
| Ipac | Ipac_t0=R(CNTRL)×abs(U_sv(CTST^Contract_Underlying, t_0, Ipac | {CNTRL=r(1)}) − U_sv(CTST^Contract_Underlying, t_0, Ipac | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF})) |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**CAPFL：状态转移函数与支付函数**

**AD**：

```
POF：POF_AD_PAM()
STF：Ipac_t+ = R(CNTRL) × abs(U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA})
                 − U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF}))
     Sd_t+   = t
```

**PRD**：

```
POF：X_CURS(t)/CUR × ((−1)×P_PRD + R(CNTRL) × abs(
             U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA})
             − U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF})))
STF：Ipac_t+ = R(CNTRL) × abs(U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA})
                 − U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF}))
     Sd_t+   = t
```

**TD**：

```
POF：X_CURS(t)/CUR × (P_TD + R(CNTRL) × abs(
             U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA})
             − U_sv(CTST^Contract_Underlying, t, Ipac | {CNTRL=RPA, RRLC=RRLC, RRLF=RRLF})))
STF：Ipac_t+ = 0.0
     Sd_t+   = t
```

**IP**（聚合事件）：

```
POF：R(CNTRL) × abs(f(x_τ^m) − f(y_τ^m))
STF：Ipac_t+ = 0.0
     Sd_t+   = t
     其中 abs(u) 定义为取 u 的绝对值。
```

**CE**：POF_CE_PAM()；STF_AD_CAPFL()。

### 7.15. OPTNS：期权（Option）

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 28 页] =====

（上接上页）

**OPTNS：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| MD | t_MD=MD |  |
| XD | t_XD=Xd_t0（若 Xd_t0≠∅）；inf τ(e_XD) 否则（若 τ(e_XD)≠∅ ∧ OPXT≠'E'）；∅ 否则 | 其中 e_XD = e ∈ O_ev(i, XD, t_0) 且 τ(e)≤Md_t0；i=CTST^Contract_CoveredContract(i) |
| STD | t_STD=∅（若 XD=∅）；XD+STD 否则 |  |
| CE | 同 PAM |  |

**OPTNS：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Xd | Xd_t0=XD |  |
| Xa | Xa_t0=XA |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**OPTNS：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | Sd_t+ = t |
| PRD | X_CURS(t)/CUR × (−1) × P_PRD | STF_PRD_STK() |
| TD | X_CURS(t)/CUR × P_TD | STF_TD_STK() |

**MD**（到期事件）：

```
POF：0.0
STF：Xd_t+ = Xd_t−（若 Xd_t−≠∅）
            ∅ 否则（若 x=0.0）
            t 否则
     Sd_t+ = t
     其中 x = max(S_t − OPS1, 0)（若 OPTP='C'）
             max(OPS1 − S_t, 0)（否则若 OPTP='P'）
             max(OPS1 − S_t, 0)（否则）
     S_t = O_rf(U_ca(CTST^Contract_Underlying, MOC), t)
```

（译注：原文该分段公式的第三分支（else）因抽取受损；依上下文该处对应两值差期权等情形，精确形式见原文档。）

**XD**（行权日期事件）：

```
POF：0.0
STF：Xa_t+ = max(S_t − OPS1, 0)（若 OPTP='C'）
             max(OPS1 − S_t, 0)（否则若 OPTP='P'）
             max(OPS1 − S_t, 0)（否则）
     Sd_t+ = t
     其中 S_t = O_rf(U_ca(CTST^Contract_Underlying, MOC), t)
```

（译注：同上，第三分支精确形式见原文档。）

**STD**（交割事件）：

```
POF：X_CURS(t)/CUR × R(CNTRL) × Xa_t−
STF：Xa_t+ = 0.0
     Sd_t+ = t
```

**CE**：POF_CE_PAM()；STF_AD_OPTNS()。

### 7.16. FUTUR：期货（Future）

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 29 页] =====

（上接上页）

**FUTUR：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| MD | 同 OPTNS |  |
| XD | 同 OPTNS |  |
| STD | 同 OPTNS |  |
| CE | 同 PAM |  |

**FUTUR：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Xd | 同 OPTNS |  |
| Xa | 同 OPTNS |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**FUTUR：状态转移函数与支付函数**

| 事件 | 支付函数 | 状态转移函数 |
|---|---|---|
| AD | POF_AD_PAM() | STF_AD_OPTNS() |
| PRD | POF_PRD_OPTNS() | STF_PRD_STK() |
| TD | POF_TD_OPTNS() | STF_TD_STK() |

**MD**：

```
POF：0.0
STF：Xd_t+ = ∅（若 x=0.0）；t 否则
     Sd_t+ = t
     其中 x = S_t − PFUT，S_t = O_rf(U_ca(CTST^Contract_Underlying, MOC), t)
```

**XD**：

```
POF：0.0
STF：Xa_t+ = S_t − PFUT
     Sd_t+ = t
     其中 S_t = O_rf(U_ca(CTST^Contract_Underlying, MOC), t)
```

**STD**：POF_STD_OPTNS()；STF_STD_OPTNS()。
**CE**：POF_CE_PAM()；STF_AD_FUTUR()。

### 7.17. CEG：信用增级担保（Credit Enhancement Guarantee）

**CEG：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| PRD | 同 PAM |  |
| TD | 同 PAM |  |
| FP | t̂_FP=∅（若 FER=∅∨FER=0）；S(s, FECL, T) 否则 | 其中 s=∅（若 FEANX=∅∧FECL=∅）；PRD+FECL 否则若 FEANX=∅；FEANX 否则。T=MD（若 t_XD=∅）；t_XD 否则 |
| MD | t_MD=Md_t0（若 t_XD=∅）；∅ 否则 |  |

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 30 页] =====

（上接上页）

| 事件 | 日程 | 说明 |
|---|---|---|
| XD | t_XD=Xd_t0（若 Xd_t0≠∅）；inf τ(e_CE) 否则（若 τ(e_CE)≠∅）；∅ 否则 | 其中 e_CE = e ∈ O_ev(i, CE, t_0) 且 Prf_{τ(e)+}=CET ∧ τ(e)≤Md_t0；i=CTST^Contract_CoveredContract(i) |
| STD | 同 OPTNS |  |
| CE | 同 PAM |  |

**CEG：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；max(τ({e_t^k})) 否则 | 其中 {e_t^k}={e_t^k,1}∪{e_t^k,2}∪...∪{e_t^k,n}，{e_t^k,i}=U_ev(CTST^Contract_CoveredContract(i), t_0)，n=|CTST^Contract_CoveredContract| |
| N_t | N_t0=0.0（若 t_0≥Md_t0）；CECVR(NT)×(Σ_{
\|I\|=1}^{
\|I\|} n_i / NT) 否则（若 NT≠∅） | 其中 n_i = U_sv(I(i), t_0, N_t | {})（若 CEG=NO）；U_sv(I(i), t_0, N_t | {})（否则若 CEG=NI）；O_rf(U_ca(I(i), t_0, MOC), t_0) + U_sv(I(i), t_0, Ipac | {})（否则）；I=CTST^Contract_CoveredContract（原文公式排版受损，精确形式见原文档） |
| Feac | Feac_t0=0.0（若 FER=∅）；N_t0×FER 否则（若 FEB='N'，按 Y(t_FP−,t_0)/Y(t_FP−,t_FP+) 比例折算） | 其中 t_FP−=sup t∈t̂_FP 且 t<t_0；t_FP+=inf t∈t̂_FP 且 t>t_0（原文公式排版受损，精确形式见原文档） |
| Xd | 同 OPTNS |  |
| Xa | 同 OPTNS |  |
| Prf | 同 PAM |  |
| Sd | 同 PAM |  |

**CEG：状态转移函数与支付函数**

**AD**：

```
POF：POF_AD_PAM()
STF：Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Sd_t+   = t
     其中 t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 31 页] =====

（上接上页）

**PRD**：

```
POF：POF_PRD_STK()
STF：N_t+   = N_t−（若 NT≠∅）；CECV × (Σ_i=1^{|I|} n_i) 否则
     Feac_t+ = Feac_t0
     Sd_t+   = t
     其中 n_i = U_sv(I(i), t, N_t | {})（若 CEG=NO）
              U_sv(I(i), t, N_t | {})（否则若 CEG=NI）
              O_rf(U_ca(I(i), t, MOC), t) + U_sv(I(i), t, Ipac | {})（否则）
     I = CTST^Contract_CoveredContract
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**FP**：

```
POF：X_CURS(t)/CUR × R(CNTRL) × FER（若 FEB='A'）
     X_CURS(t)/CUR × (Feac_t− + N_t− × Y(t−, t) × FER) 否则
STF：N_t+   = N_t−（若 NT≠∅）；CECV × (Σ_i=1^{|I|} n_i) 否则
     Feac_t+ = 0.0
     Sd_t+   = t
     其中 n_i 同 PRD 事件，I = CTST^Contract_CoveredContract
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**MD**：

```
POF：0.0
STF：N_t+ = 0.0
     Sd_t+ = t
```

**XD**：

```
POF：POF_XD_OPTNS()
STF：N_t+   = N_t−（若 NT≠∅）；CECV × (Σ_i=1^{|I|} n_i) 否则
     Feac_t+ = Feac_t− + Y(Sd_t−, t) × N_t− × FER（若 FEB='N'）
              Y(t_FP−, t)/Y(t_FP−, t_FP+) × R(CNTRL) × FER 否则
     Xa_t+   = CECV × N_t−
     Sd_t+   = t
     其中 n_i 同上，I = CTST^Contract_CoveredContract
     t_FP− = sup t∈t̂_FP 且 t<t_0，t_FP+ = inf t∈t̂_FP 且 t>t_0
```

**STD**：

```
POF：X_CURS(t)/CUR × R(CNTRL) × (Xa_t− + Feac_t−)
STF：N_t+   = 0.0
     Feac_t+ = 0.0
     Sd_t+   = t
```

**CE**：POF_CE_PAM()；STF_AD_CEG()。

### 7.18. CEC：信用增级抵押（Credit Enhancement Collateral）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 32 页] =====

**CEC：合约日程**

| 事件 | 日程 | 说明 |
|---|---|---|
| AD | 同 PAM |  |
| XD | 同 CEG |  |
| STD | 同 CEG |  |
| MD | 同 CEG |  |

**CEC：状态变量初始化**

| 状态 | 按 t_0 初始化 | 说明 |
|---|---|---|
| Md | Md_t0=MD（若 MD≠∅）；max(τ({e_t^k})) 否则 | 其中 {e_t^k}={e_t^k,1}∪{e_t^k,2}∪...∪{e_t^k,n}，{e_t^k,i}=U_ev(CTST^Contract_CoveredContract(i), t_0)，n=|CTST^Contract_CoveredContract| |
| N_t | N_t0=0.0（若 t_0≥Md_t0）；min(Σ_j=1^{|J|} v_j, CECV × Σ_i=1^{|I|} n_i) 否则 | 其中 n_i = U_sv(I(i), t_0, N_t | {})（若 CEG=NO）；U_sv(I(i), t_0, N_t | {})（否则若 CEG=NI）；O_rf(U_ca(I(i), t_0, MOC), t_0) + U_sv(I(i), t_0, Ipac | {})（否则）；v_j=O_rf(U_ca(J(j), MOC), t_0)；I=CTST^Contract_CoveredContract；J=CTST^Contract_CoveringContract |
| Sd | 同 PAM |  |

**CEC：状态转移函数与支付函数**

**AD**：

```
POF：POF_AD_PAM()
STF：N_t+   = 0.0（若 t≥Md_t0）
              min(Σ_j=1^{|J|} v_j, CECV × Σ_i=1^{|I|} n_i) 否则
     Sd_t+   = t
     其中 n_i = U_sv(I(i), t_0, N_t | {})（若 CEG=NO）
              U_sv(I(i), t_0, N_t | {})（否则若 CEG=NI）
              O_rf(U_ca(I(i), t_0, MOC), t_0) + U_sv(I(i), t_0, Ipac | {})（否则）
     v_j = O_rf(U_ca(J(j), MOC), t_0)
     I = CTST^Contract_CoveredContract
     J = CTST^Contract_CoveringContract
```

**XD**：

```
POF：POF_XD_OPTNS()
STF：N_t+ = min(Σ_j=1^{|J|} v_j, CECV × Σ_i=1^{|I|} n_i)
     Sd_t+ = t
     其中 n_i、v_j、I、J 同上
```

（下接下页）

版权所有 © 2018 至今，ACTUS 金融研究基金会，v1.1

===== [原文第 33 页] =====

（上接上页）

**STD**：

```
POF：X_CURS(t)/CUR × N_t−
STF：N_t+ = 0.0
     Sd_t+ = t
```

**MD**：

```
POF：0.0
STF：N_t+ = 0.0
     Sd_t+ = t
```

版权所有 © 2018 至今，ACTUS 金融研究基金会（ACTUS Financial Research Foundation），v1.1
