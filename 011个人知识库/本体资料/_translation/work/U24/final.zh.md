# ACTUS：从合约数据到风险分析（中文全译）

> 原文：ACTUS 从合约数据到风险分析 (EDM Council 2023).pdf ｜ 来源：edmcouncil.org ｜ 原文页数：48 页

===== [原文第 1 页] =====

## 从颗粒化金融合约数据到风险分析与智能金融合约

与以下嘉宾的对谈：

（译注：本页为标题幻灯片，PDF 文本提取时四个栏目的姓名与头衔发生了交错串行，以下已按原版面复原对应关系）

- **Hon. Allan I. Mendelowitz, Ph.D.** —— ACTUS 金融研究基金会（ACTUS Financial Research Foundation）会长（President）
- **Willi Brammertz, Ph.D.** —— Ariadne Business Analytics 创始人（Founder）
- **Mark Greenslade** —— Casper 协会（Casper Association）研发与标准开发负责人（Head of R&D Standards Development）
- **Francis Parr, Ph.D.** —— ACTUS 金融研究基金会研究与开源软件开发负责人（Head of Research & Open Software Development, ACTUS FRF）

===== [原文第 2 页] =====

## 主持人：Mike Meritin

EDM Council 联合创始人兼首席运营官（COO）

- 2015 年加入 EDM Council 任全职，领导行业合作（Industry Engagement）
- EDM Council 联合创始人及首任主席（2005–2007）
- EDM Council 金融委员会（Finance Board）主席（2007–2015）
- 曾任 GoldenSource 首席执行官（CEO）（2002–2015）
- 曾任 D&B Software 与 Oracle 高管
- 金融科技创新实验室（FinTech Innovation Lab）执行导师（2011 年至今）

===== [原文第 3 页] =====

## 今日座谈嘉宾

（译注：同第 1 页，四个栏目的姓名与头衔在文本提取时交错串行，以下已按原版面复原）

- **Hon. Allan I. Mendelowitz, Ph.D.** —— ACTUS 金融研究基金会（ACTUS Financial Research Foundation）会长
- **Willi Brammertz** —— Ariadne Business Analytics 创始人
- **Mark Greenslade** —— Casper 协会研发与标准开发负责人
- **Francis Parr, Ph.D.** —— ACTUS FRF 研究与开源软件开发负责人

© 2022 EDM Council Inc.

===== [原文第 4 页] =====

## 从颗粒化金融合约数据到风险分析与智能金融合约

1. ACTUS 理念导论 —— Allan I. Mendelowitz
2. 监管者本可以事先在 SVB（硅谷银行）看到什么 —— Willi Brammertz
3. ACTUS 与智能金融合约 —— Mark Greenslade
4. 使用 ACTUS 开源软件 —— Francis Parr
5. 各位的提问——讨论——总结

===== [原文第 5 页] =====

## ACTUS 理念导论

- 数据的价值，取决于你能用它做什么。
- ACTUS 金融研究基金会（ACTUS Financial Research Foundation）创建了一个开源、免版税的算法化金融合约标准。这一标准具有变革意义，因为它在金融和监管领域有多种用途。
- 本次网络研讨会将介绍这一创新的基础，并给出若干应用示例。

===== [原文第 6 页] =====

## 金融部门的核心活动

（译注：原文 OCR 质量有限；本页页首另有两处图形化文字（`*"=>`、`"Gy`）识别不清，内容见原文档）

- 金融合约的发行
- 金融合约的全生命周期管理
- 金融合约的交易与证券化
- 金融合约的分析

===== [原文第 7 页] =====

## 金融合约的关键特征

- 纯粹的现金流序列交换
- 现金流是记账单位，可以用纯数字表示
- 现金流序列由算法确定（某些情况下辅以外部输入）
- 算法所对应的序列模式种类数量有限

===== [原文第 8 页] =====

## 如今的金融合约

[译注：原文第 8 页上半部分为幻灯片中示意性的"模糊化"法律条文（类似 lorem ipsum 的占位文字，原幻灯片即有意以此表现合同法律文本冗长难读），无可读内容，内容见原文档]

填写空格式的合约正文：

> 银行应于 __2023.05.25__（日期）向 __史密斯先生__（债务人，obligor）支付 __1000__ 美元。债务人将按 __9__% 的利率每半年支付利息，并于 ____ 年后偿还全部本金。

日期、签字

===== [原文第 9 页] =====

## 以下底层洞察正是 ACTUS 标准的核心：

- 金融合约是交换承诺支付的协议。
- 金融合约虽然以自然语言书写，但合约的文字必须转换为算法，才能计算出付款义务的金额与时点。
- 尽管金融产品数以千计，现金流模式的数量却相对很少。绝大多数金融合约的付款义务都可以用不到 3 打（36 个以内）的算法来表示，由这些算法来计算自然语言合约的付款义务。

===== [原文第 10 页] =====

## ACTUS 标准由以下部分组成：

- 一组这样的算法，我们称之为合约类型（Contract Types，CT）；
- 一部合约条款的数据字典（Data Dictionary）——利率、支付周期、日计数方法（day count method）等，以及这些条款所适用的合约类型，用于计算某一具体合约的现金流义务；
- 每个合约类型的技术规范（technical specification）；
- 一个 Java 参考实现（reference implementation），可从 ACTUS 的 GitHub 下载。
===== [原文第 11 页] =====

## 为什么这很重要？

金融世界的几乎每一项活动都始于金融合约的付款义务：

交易处理、风险分析、流动性分析、交易前分析（pre-trade analysis）、前瞻性业务规划、更好的监管报送，乃至会计记录。

尽管起点相同，现有的金融数据系统却未能利用一个经验证的标准化金融合约标准为上述所有用途带来的潜在效率与其他收益。

===== [原文第 12 页] =====

## 为什么这很重要？

今天我们将给出几个使用 ACTUS 标准的示例及其相关收益：

- 以 ACTUS 标准的颗粒化金融合约数据，实现远更好、负担更轻的监管报送与监督——以硅谷银行（Silicon Valley Bank，SVB）为例
- 在 DeFi（去中心化金融）世界中，将 ACTUS 用作智能金融合约的计算核心
- 分析一家真实银行的资产负债表，以及你如何获取 ACTUS 标准并亲自测试类似的分析

===== [原文第 13 页] =====

## （章节页）

[译注：原文第 13 页页首一行 OCR 识别不清（"COTUS Sl tentaees"，疑为 ACTUS 标识文字），内容见原文档]

ACTUS —— 算法合约类型统一标准（ALGORITHMIC CONTRACT TYPES UNIFIED STANDARDS）

**一套早期预警系统：监管者本可以在事前很久就看到 SVB 的问题**

Willi Brammertz

===== [原文第 14 页] =====

## 目录

- 初步说明（Preliminary Remarks）
- 数据（Data）
- 分析（Analysis）
  - 静态、日终（Static, End of Day）
  - 压力测试（Stress tests）

（页眉/标识：ARIADNE）

===== [原文第 15 页] =====

## 本次练习的意图

- 演示标准化数据（ACTUS）在分析用例上的价值
- 我们以 SVB 作为演示案例
- 我们从监管报表（Call Report）逆向工程出合约数据
- 本练习的目的不是复现 SVB 的精确图景（从该数据源出发不可能做到），而是演示：如果数据直接以 ACTUS 标准交付，任何监管者都能当场获得这样的分析洞察。

===== [原文第 16 页] =====

## 目录

- 初步说明（Preliminary Remarks）
- 数据（Data）
- 分析（Analysis）
  - 静态、日终（Static, End of Day）
  - 压力测试（Stress tests）

（页眉/标识：ARIADNE BUSINESS ANALYTICS，即 Ariadne 商业分析）

===== [原文第 17 页] =====

## 监管报表（Call Report）里有什么

- 数据截至 2022 年 6 月末
- 账面价值及部分市场价值
- 剩余期限按粗略的期限桶分组
- 收入数据——可由此在一定程度上反推利率
- 2022 年之前相对稳定的市场行情也有助于推测利率。不过，利率是这三类信息集中最不精确的一类

===== [原文第 18 页] =====

## 我们补充了什么

- 关于国债收益率曲线与评级的市场数据：用于估值
- 交易对手信息：用于演示风险暴露分析，尤其是大额风险暴露
- 互换（swap）：基于媒体报道。我们出于演示目的纳入了互换数据

===== [原文第 19 页] =====

## ACTUS 标准下的数据——以及算法

（译注：本页为 OCR 识别的界面截图，文字质量有限；左侧为资产负债表科目树，右上为合约明细表，右下为现金流事件表与累计现金流柱状图）

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

**硅谷银行（SiliconValleyBank）合约数据——左侧科目树：**

- Treasury（头寸树根节点）
  - 现金及现金等价物
  - 股票
  - 证券
    - 可供出售（Available-for-sale）
    - 持有至到期（Held-to-maturity）
  - 按摊余成本计量的按揭贷款
    - 长期浮动利率
    - 长期固定利率
    - 中期固定利率
  - 按摊余成本计量的公司贷款
    - 中期固定利率
    - 长期固定利率
  - 授信额度——融资便利
  - 负债
    - 付息存款
      - 受保
      - 未受保
    - 不付息存款
      - 受保

**合约明细表（字段名为 ACTUS 数据字典属性，保留原文；可完整辨认的前三行如下）：**

| ContractID | ContractType | ContractRole | StatusDate | NotionalPrincipal | PremiumDiscountAtIED | ContractDealDate | InitialExchangeDate | MaturityDate |
|---|---|---|---|---|---|---|---|---|
| SVBSecuritiesHeldToMaturityFixedRate05 | PAM | RPA | 2022-06-30 | 15100 | -200 | 2022-06-29 00:00:00 | 2022-06-30 00:00:00 | 2041-03-01 00:00:00 |
| SVBSecuritiesHeldToMaturityFixedRate07 | PAM | RPA | 2022-06-30 | 25200 | -200 | 2022-06-29 00:00:00 | 2022-06-30 00:00:00 | 2038-03-01 00:00:00 |
| SVBSecuritiesHeldToMaturityFixedRate14 | PAM | RPA | 2022-06-30 | 2680 | -200 | 2022-06-29 00:00:00 | 2022-06-30 00:00:00 | 2032-03-01 00:00:00 |
| SVBSecuritiesHeldToMaturityFixedRate05 | P（其余字段 OCR 识别不清） | … | … | … | -30 | 00:00:00 | … | 2033-03-01 |
| SVBSecuritiesHeldToMaturityFixedRate02 | P（其余字段 OCR 识别不清） | … | … | … | -30 | 00:00:00 | … | 2026-03-01 |
| SVBSecuritiesHeldToMaturityFixedRate03 | P…（此行多处 OCR 识别不清，可见 620.9、-30、2028-03-01 等值） |
| SVBSecuritiesHeldToMaturityFixedRate11 | P（其余字段 OCR 识别不清） | … | … | … | -30 | 00:00:00 | … | （识别不清） |
| SVBSecuritiesHeldToMaturityFixedRate06 | P（其余字段 OCR 识别不清） | … | … | … | -30 | 00:00:00 | … | 2035-03-01 |

（界面中另有按钮/列名：ContractID、CashFlows、Export CashFlow，即"合约号、现金流、导出现金流"）

**现金流事件表（EventDate | EventType | EventValue；IP 为付息事件，MD 为到期本金偿付事件）：**

| EventDate | EventType | EventValue |
|---|---|---|
| 2034-07-01 00:00:00 | IP | 226.5 |
| 2035-07-01 00:00:00 | IP | 226.5 |
| 2036-07-01 00:00:00 | IP | 226.5 |
| 2037-07-01 00:00:00 | IP | 226.5 |
| 2038-07-01 00:00:00 | IP | 226.5 |
| 2041-03-01 00:00:00 | IP | 377.5 |
| 2041-03-01 00:00:00 | MD | 15100 |

**累计现金流柱状图：** 纵轴刻度 2000–16000，可见数据标签 MIP 226.5、MD 0；横轴时间自 2023-07-01 起，经 2027-11-30、2032-04-30、2036-08-29 至 2041-02-0x（OCR 截断）。[译注：原图为图形化柱状图，个别刻度识别不清，内容见原文档]

===== [原文第 20 页] =====

## 结论

- 如果仔细挖掘，监管报表中很可能还能提取出更多可用数据。就演示目的而言，我们认为已利用的信息已经足够。

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

（译注：本页为 OCR 识别，文字质量有限）
===== [原文第 21 页] =====

## 目录

- 初步说明（Preliminary Remarks）
- 数据（Data）
- 分析（Analysis）
  - 静态、日终（Static, End of Day）
  - 压力测试（Stress tests）

（页眉/标识：ARIADNE）

===== [原文第 22 页] =====

## 2022 年 6 月 30 日：日终资产负债表

（译注：本页为 OCR 识别的分析界面截图，文字质量有限；列间对应关系无法完全复原，以下按可辨认内容译出科目树、列名与数值，完整对应关系见原文档）

**左侧科目树：**

- SVB
  - 资产负债表（Balance Sheet）
    - 资产（Assets）
      - Treasury（头寸树根节点）
        - 现金及现金等价物
        - 高科技（High Tech Com，OCR 截断）
        - 股票
        - 证券
          - 可供出售（Available-for-sale）
          - 持有至到期（Held-to-maturity）
        - 按摊余成本计量的按揭贷款
          - 长期浮动利率
          - 长期固定利率
          - 中期固定利率
        - 按摊余成本计量的公司贷款
          - 中期固定利率
          - 长期固定利率
        - 授信额度——融资便利
    - 负债（Liabilities）
      - 付息存款
        - 受保
        - 未受保
      - 不付息存款
        - 受保
      - 短期借款
      - 长期债务
      - 其他负债
    - 权益（Equity）

**表格列名（自左至右）：** 价值（Value：应计 Accrued / 公允价值 Fair Value）｜流动性（Liquidity）｜流动性缺口（Liquidity Gap）｜久期/凸性（Dur/Conv）

**可辨认的数值单元格（按 OCR 出现顺序，行列对应关系见原文档）：** 20,059.00；20,059.00；0.00 0.00 0.00；0.00 0.00 0.00；15,208（同行其余识别不清）；0.00｜6,600.00；0.00｜3,200.00；0.00｜3,300.00；101,682.54；26,223.00｜23,961.23；96,124.00｜77,721.31；42,050.00；10,000.00；20,050.00；12,000.00；8,000.00；20,000.00；0.00；-2,721.00；20,059.00；10,136.05；19,329.63；11,879.27；-3,649.57；-2,753.49；-2,625.74；18,165.03；190.00；10,020.00；20,080.00；12,030.00；38,100.00；8,050.00；20,050.00；0.00。

[译注：原文第 22 页该表另有数处单元格（如 "sTisss5"、"FZ 190.00" 等）为扫描文字，识别不清，内容见原文档]

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

===== [原文第 23 页] =====

## 2022 年 6 月 30 日：流动性缺口、LCR

（译注：本页为 OCR 识别的流动性覆盖率（LCR）计算表截图，文字质量有限；表中 "HOLA" 应为 HQLA（高质量流动性资产，High Quality Liquid Assets）之 OCR 误识，下文按 HQLA 译出）

**优质流动性资产（HQLA）存量（AccountName：账户名称；LCR Classification：LCR 分类；Market Liquidity Level：市场流动性层级）：**

| 账户名称 | LCR 分类 | 名义价值（NominalValue） | 折扣后（After Haircuts） | 公允价值（Fair Value） | 折扣后 | 再折扣后（2023-06-30，OCR 原作 1023-06-30） | 折扣后 |
|---|---|---|---|---|---|---|---|
| 现金（Cash） | Level 1（一级资产） | 41'621.00 | 41'621.00 | 39'359.23 | 39'359.23 | 39'359.23 | 39'359.23，另列 41'621.00 |
| 有价证券（Marketable securities） | Level 1：由主权国家、中央银行（等机构）担保的有价证券 | 96'124.00 | 81'705.40 | 66'063.11 | 15'813.35 | 5'1773.40（OCR） | 18'169.89，另列 81'705.40 |
| （住房抵押贷款支持证券） | Level 2A：RMBS——住房抵押贷款支持证券（非由金融机构或其任何关联实体发行）（不得超过 HQLA 总存量的 15%） | 60'119.96 | （其余单元格 OCR 识别不清） | | | | |
| （公司债证券） | Level 2B：公司债证券（非由金融机构或其任何关联实体发行） | （识别不清） | | | | | |
| （普通股权益） | Level 2B：普通股权益（非由金融机构或其任何关联实体发行） | （识别不清） | | | | | |
| 流动性合计（Liquid） | 合计——HQLA 存量（SUM - Stock of HQLA） | （识别不清） | | | | | |

**现金流出（Cash outflow，Originator Type：来源类型）：**

- 稳定存款（Stable Deposits）
- 有存款保险计划保障的稳定存款（Stable Deposits with Insurance Scheme）
- 欠稳定零售存款（Less Stable Retail Deposits，指未被有效存款保险计划全额覆盖的存款）
- 由清算、托管与现金管理活动产生的运营性存款（Operational Deposits gen by Clearing Custody and Cash Mgmt activities）
- 其他存款（Other Deposits）
- 合计——预计现金流出总额（SUM - Total expected cash outflows）

**现金流入（Cash inflows）：**

- 有担保融出，含逆回购与证券借贷（Secured lending including reverse repos and securities borrowing）
- 承诺性授信额度（Committed facilities）
- 零售与小企业客户流入（Retail and small business customer inflows）
- 批发性流入（Wholesale inflows）
- 其他现金流入（Other cash inflows）
- 预计现金流入总额（Total expected cash inflows）

**计算公式：**

- 未来 30 个日历日净现金流出总额（Total net cash outflows over the next 30 calendar days）= 现金流出总额 − min｛预计现金流入总额；预计现金流出总额的 75%｝
- LCR = HQLA 存量 ÷ 未来 30 个日历日净现金流出总额 = 100%

**可辨认的数值行（受保/未受保存款余额）：**

- 受保（Insured）：付息存款 -28'191.75
- 未受保（Noninsured）：付息存款 -159'753.25
- 不付息存款（NonInterest-bearing deposits）：-15'975.33（折扣前后各列均为 -15'975.33）
- 187'945.00｜16'821.08（多列重复出现）；0.30；187'944.70｜16'820.78（多列重复出现）

[译注：原文第 23 页该表另有数处汇总单元格（如 "ST 38 720%"、"#DIv/o!"、"81% 733%" 等）为扫描文字，识别不清，内容见原文档]

- （表注）LCR 计算高度近似
- **问题不在 LCR，而在未入账的损失**

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

===== [原文第 24 页] =====

## 2022 年 6 月 30 日：敏感性（久期）

（译注：本页为 OCR 识别的分析界面截图，文字质量有限）

**表格列名：** 账户（Account）｜公允价值（Fair Value）｜久期（Duration）｜凸性（Convexity）；界面另有列：价值（Value）、流动性（Liquidity）、累计流动性缺口（Liquidity Gap-CUM）、利率重置缺口（Rate Reset Gap）、久期/凸性（Dur/Conv）

| 账户 | 公允价值 | 久期 | 凸性 |
|---|---|---|---|
| SVB | 18,165.03 | 57.78 | 552.95 |
| 资产负债表（Balance Sheet） | 5,241.99 | 286.66 | 3,435.67 |
| 资产（Assets） | 202,215.79 | 7.55 | 89.91 |
| 负债（Liabilities） | -196,973.80 | 0.13 | 0.87 |
| 权益（Equity） | 18,165.03 | 57.78 | 552.95 |
| 表外（Off Balance Sheet） | 12,923.04 | 35.06 | 614.97 |

**图表图例：** 含互换（With Swap）／不含互换（Without Swap）

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

===== [原文第 25 页] =====

## 2022 年 6 月 30 日：大额风险暴露

（注：本报告不基于任何实际可得数据，仅用于演示目的）

**交易对手前十大风险暴露（Top Exposures，$-USD，单位美元）**

（列名：NV 为名义价值口径，FV 为公允价值口径；Gross Exposure 为总暴露，Net Exposure 为净暴露，LGD 为违约损失率）

| 账户（Account） | 总暴露 NV | 总暴露 FV | 净暴露 NV | 净暴露 FV | LGD NV | LGD FV |
|---|---|---|---|---|---|---|
| SVB 交易对手暴露（SVBCPsExposures） | 270,447.00 | 247,170.44 | 152,205.05 | 129,235.72 | 7,195.08 | 9,080.88 |
| 交易对手类别（Counterparty Class） | 202,397.00 | 180,217.79 | 127,955.05 | 105,969.26 | 2,345.08 | 2,964.81 |
| 美国政府机构（US Agency） | 122,347.00 | 101,682.54 | 122,347.00 | 101,682.54 | 1,223.47 | 58.58 |
| 零售交易对手（Retail CPs） | 42,050.00 | 41,344.95 | （识别不清） | -1,750.00 | -250.00 | -7,300.83 |
| 公司交易对手（Corporates CPs） | 28,000.00 | 37,190.30 | （识别不清） | 7,358.05 | 1,471.61 | -5,722.56 |
| 行业（Industry） | 68,050.00 | 66,952.65 | （识别不清） | 24,250.00 | 4,850.00 | 6,116.07 |
| 个人（Private Individuals） | 42,050.00 | 41,344.95 | （识别不清） | -1,750.00 | -250.00 | -7,300.83 |
| HighTechDats（演示用交易对手名，保留原名） | 7,500.00 | 7,268.91 | 7,500.00 | 7,368.91（OCR 原作 7,368.91，疑为 7,268.91） | 1,500.00 | 97.94 |
| SmartTechnology（演示用交易对手名，保留原名） | 7,500.00 | 7,409.08 | 7,500.00 | 7,409.08 | 1,500.00 | 495.27 |
| ElectricVehicles（演示用交易对手名，保留原名） | 7,800.00 | 7,690.95 | 7,800.00 | 7,690.95 | 1,560.00 | 355.86 |
| StarUps（即 Startups，初创企业，演示用名保留原名） | 3,200.00 | 3,138.75 | 3,200.00 | 3,138.75 | 640.00 | 235.69 |

（译注：本页为 OCR 识别，个别数值行存在空格丢失造成的数字粘连，以原文档为准）

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

===== [原文第 26 页] =====

## 目录

- 初步说明（Preliminary Remarks）
- 数据（Data）
- 分析（Analysis）
  - 静态、日终（Static, End of Day）
  - 压力测试（Stress tests）

（页眉/标识：ARIADNE）

===== [原文第 27 页] =====

## 2022 年 6 月 30 日：市场 + 信用压力（不含互换）

（译注：本页为 OCR 识别的分析界面截图，文字质量有限；情景表中 Canonical 为"典范情景"（标准/基准情景），bp 为基点）

**情景组合表（mc1–mc10；三列分别为：市场情景｜信用情景｜行为情景）：**

| 情景 | 市场情景 | 信用情景 | 行为情景 |
|---|---|---|---|
| mc1 | 典范（Canonical） | 典范 | 典范 |
| mc2 | [译注：该行 OCR 识别不清，内容见原文档] | | |
| mc3 | 下行 100bp（100bp down） | 典范（OCR 原作 Canonics!） | 典范 |
| mc4 | 上行 200bp（200bp up） | 典范 | 典范 |
| mc5 | 上行且趋平（Up and flatten） | 典范 | 典范 |
| mc6 | 典范 | SVB 压力交易对手（SVB Stress CPs） | 典范 |
| mc7 | 上行 100bp（100bp up） | SVB 压力交易对手 | 典范（OCR 原作 Csnonical） |
| mc8–mc10 | [译注：原文第 27 页该数行情景文字为扫描内容，识别不清，内容见原文档] | | |

**图表：** 左图为流动性缺口（Liquidity Gap – MR），右图为累计流动性缺口（Liquidity Gap – CUM）；横轴为情景 mc1 至 mc10；纵轴刻度约 -20,000 至 40,000；左侧科目树同第 22 页（SVB 资产负债表：现金及现金等价物、股票、证券、按摊余成本计量的按揭贷款、公司贷款、授信额度、负债等）；数值口径：应计（Accrued）／公允价值（Fair Value）／IFRS。

===== [原文第 28 页] =====

## 2022 年 6 月 30 日：市场 + 信用压力（含互换）

（译注：本页为 OCR 识别的分析界面截图，文字质量有限；情景设置同第 27 页）

**图表：** 价值（Value）、流动性缺口（Liquidity Gap – MR）与累计流动性缺口（Liquidity Gap – CUM）；横轴为情景 mc1 至 mc10；纵轴刻度约 -15,000 至 45,000；左侧科目树同第 22/27 页（SVB 资产负债表：现金及现金等价物、股票、证券、按摊余成本计量的按揭贷款——长期浮动/长期固定/中期固定、按摊余成本计量的公司贷款——中期固定/长期固定、授信额度——融资便利、负债）；数值口径：应计（Accrued）／公允价值（Fair Value）／IFRS。

（页眉/标识：ARIADNE BUSINESS ANALYTICS）

===== [原文第 29 页] =====

## ACTUS + DLT = SFC

### 智能金融合约（Smart Financial Contracts）

Mark Greenslade，2023 年 5 月

===== [原文第 30 页] =====

## ACTUS + DLT = SFC：SFC 三大支柱

- SFC 完整性（Integrity）
- SFC 通证化（Tokenisation）
- SFC 支付（Payments）

ACTUS + DLT = SFC，2023 年 5 月
===== [原文第 31 页] =====

## ACTUS + DLT = SFC：SFC 完整性

- **ACTUS**（交易对手（Counter Parties）、条款集（Term Set）、算法（Algorithm）、现金流（Cash Flow））
- **密码学证明**（Cryptographic Proofs）（认证证明（Attestations）、签名（Signatures）、指纹（Fingerprints）、零知识证明（ZK-Proofs））
- **DLT**（分布式账本技术）——智能合约（Smart Contract）

ACTUS + DLT = SFC，2023 年 5 月

===== [原文第 32 页] =====

## ACTUS + DLT = SFC：SFC 通证化

- **铸造（Minting）**（标识符（Identifiers）、维度（Dimensions）、交易对手（Counter Parties）、余额（Balances）、元数据（Metadata））
- **DLT**（智能合约）
- **存续期服务（Servicing）**（审计师（Auditors）、评级（Rating）、监管者（Regulators）、市场（Markets））

ACTUS + DLT = SFC，2023 年 5 月

===== [原文第 33 页] =====

## ACTUS + DLT = SFC：SFC 支付

- **ACTUS 现金流**（时间戳（Timestamp）、方向（Direction）、金额（Amount）、计价货币（Denomination））
- **支付引擎（Payments Engine）**（验证（Verify）、计算（Calculate）、开立（Open）、结清（Close）、违约（Default）、通知（Notify））
- **DLT**（智能合约）

ACTUS + DLT = SFC，2023 年 5 月

===== [原文第 34 页] =====

## ACTUS + DLT = SFC：SFC 原则

SFC 原则（SFC Principles）：

- **奥卡姆剃刀（Occam's Razor）** —— 尽可能少，恰如其分（As Little As Possible, As Much As Necessary）
- **链中立（Chain Agnostic）** —— 标准化智能合约（Standard Smart Contracts）
- **隐私保护（Privacy Preserving）** —— 谁、什么、何时、为何（Who, What, When, Why）
- **信任但验证（Trust But Verify）** —— 处处使用密码学证明（Cryptographic Proofs Everywhere）

ACTUS + DLT = SFC，2023 年 5 月

===== [原文第 35 页] =====

## ACTUS + DLT = SFC

### 智能金融合约（Smart Financial Contracts）

Mark Greenslade，2023 年 5 月

===== [原文第 36 页] =====

## 使用 ACTUS 开源（免版税）参考实现软件

用于：（1）面向 FDIC（联邦存款保险公司）的银行分析演示；（2）容器化、启用风险因子的组合分析

Francis Parr，2023 年 5 月

===== [原文第 37 页] =====

## FDIC 原型：以一家真实运营银行的合约数据演示 ACTUS 技术

- 2020–2021 年，FDIC 发起了一场面向相关未来监管技术的竞争性演示，作为一项规划演练。
- ACTUS FRF 获得了美国一家小型商业银行持仓的合约级（contract level）数据。
- 提交给 FDIC 的"演示"（demonstration）包括：
  - 把持仓的电子表格数据转换为 ACTUS 合约；
  - 使用 actus 服务器，模拟这些合约在收益率曲线上行与下行情景下的未来现金流；
  - 就这些情景下银行预期的未来利润与流动性，生成简单易读的可视化报告。

===== [原文第 38 页] =====

## FDIC 原型：以一家真实运营银行的合约数据演示 ACTUS 技术（续）

- 此项工作由一个 6 人团队完成——在 FDIC 项目的 8 个月期间兼职投入。
- ACTUS 方案成功晋级该竞赛的第三轮/最终轮。
- 这确立了：
  - => 把一家银行的持仓映射为一个 ACTUS 合约组合是可行的；
  - => 细粒度合约级数据对前瞻性风险分析的价值。

===== [原文第 39 页] =====

## ACTUS 面向 FDIC"取代 Call Report"竞赛的解决方案

**流程：ACTUS 输入数据 + 合约类型算法 → 输出事件（Output Events）**

流程图各要素（自上而下、自左至右）：

- 风险因子情景与假设（Risk Factor Scenarios and Assumptions）
- 交易对手数据（Counterparty Data）
- 外部风险模型 API 情景（External Risk Model API Scenarios）
- ACTUS 合约（ACTUS Contracts）
- 合约现金流（Contract Cash Flows）
- ACTUS 标准金融合约数据（ACTUS Standard Financial Contract Data）
- 情景 1（Scenario 1）、情景 2（Scenario 2）、情景 3（Scenario 3）……情景 n（Scenario n）
- ACTUS 标准金融合约算法库（ACTUS Standard Financial Contract Algorithms Library）
- 资产负债表（Balance Sheet）
- 抽取、转换、加载（EXTRACT, TRANSFORM, LOAD，即 ETL）
- 多情景现金流结果（Multiple Scenario Cash Flow Results）
- 前瞻性（Forward-looking）
- 来自银行电子表格的头寸数据（Position Data from Bank spreadsheets）

（译注：本页为流程图幻灯片，以上为图中全部文字要素，箭头连接关系见原文档）

===== [原文第 40 页] =====

## 简而言之，回顾一下：ACTUS FDIC PoC——从核心记录系统出发……

（译注：本页为 OCR 识别的核心系统贷款数据截图，文字质量有限。原表表头部分字段名（DATE、CODE、FREQ 等）无法完全辨认；下表各列按 OCR 的逐列提取顺序逐位复原为行，个别单元格（尤其付款频率代码列的 "id/vy?/1d/N/yr/14" 等字符）识别不清，数值与行列的精确对应以原文档为准。数据值本身按原样保留，不做翻译）

**贷款数据（Loan Data）：**

| LN-TYPE-CODE | LN-CURR-BAL | 日期列① | 利率 | 日期列② | 日期列③ | 频率代码（OCR） | LN-PMT-AMT | 日期列④ | 付款类型代码 | LN-FORE-STATUS | LN-CEILING |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 1116782.89 | 10052020 | 5.75 | 04052027 | 04052022 | 00000000 id | 7610.48 | 10052020 | 07 | N | 000000000000 |
| 15 | 148017.16 | 10102020 | 5.00 | 05312027 | 10012020 | 00000000 id | 2179.15 | 10102020 | 07 | N | 000000000000 |
| 15 | -111012.80 | 10102020 | 4.00 | 05312027 | 10012020 | 00000000 vy? | （空） | 10102020 | 07 | N | 000000000000 |
| 15 | 3360571.44 | 10102020 | 5.00 | 06052045 | 10012020 | 00000000 1d | 1.00 | 10102020 | 07 | N | 000000000000 |
| 15 | 2520428.58 | 10102020 | 4.00 | 06052045 | 10012020 | 00000000 id | 19742.28 | 10102020 | 07 | N | 000000000000 |
| 15 | 1005681.77 | 10102020 | 5.00 | 06052045 | 10012020 | 00000000 vy? | 1.00 | 10102020 | 07 | N | 000000000000 |
| 15 | -754261.32 | 10102020 | 4.00 | 06052045 | 10012020 | 00000000 yr | 5908.06 | 10102020 | 07 | N | 000000000000 |
| 26 | 738467.00 | 05012021 | 1.00 | 05012022 | 00000000 | 00000000 id | 1.00 | 05012021 | 07 | N | 000000000000 |
| 11 | 4635908.61 | 10122020 | 4.00 | 12112020 | 00000000 | 00000000 N | 39191.75 | 10122020 | 01 | N | 000099000000 |
| 11 | 1643940.04 | 10192020 | 4.25 | 12182020 | 00000000 | 00000000 N | 0.00 | 10192020 | 01 | N | 000000000000 |
| 11 | 3588073.15 | 10082020 | 4.50 | 10082020 | 00000000 | 00000000 N | 0.00 | 10082020 | 01 | N | 000000000000 |
| 10 | 1418693.35 | 09302020 | 6.40 | 11302037 | 05302025 | 00000000 14 | 0.00 | 09302020 | 07 | N | 000000000000 |
| 10 | -425937.14 | 10302020 | 5.90 | 11302037 | 05302025 | 00000000 vy? | 7734.51 | 10302020 | 07 | N | 000000000000 |
| 10 | -425937.14 | 10302020 | 5.90 | 11302037 | 05302025 | 00000000 14 | 1.00 | 10302020 | 07 | N | 000000000000 |
| 10 | -283958.11 | 10302020 | 5.90 | 11302037 | 05302025 | 00000000 Y | 1.00 | 10302020 | 07 | N | 000000000000 |
| 02 | 835649.36 | 10152020 | 5.85 | 03152024 | 00000000 | 03152024 vy | 1.00 | 10152020 | 07 | N | 000099000000 |
| 06 | 7246556.95 | 10082020 | 4.75 | 12082027 | 00000000 | 00000000 14 | 6209.18 | 10082020 | 07 | N | 000099000000 |
| 11 | 1001750.37 | 10302020 | 3.00 | 10302020 | 00000000 | 00000000 N | 42367.18 | 10302020 | 01 | N | 000000000000 |
| 04 | 1548352.00 | 10062020 | 3.00 | 11062020 | 00000000 | 00000000 N | 0.00 | 10062020 | 01 | N | 000018000000 |
| 04 | 1599233.75 | 11012020 | 4.50 | 11262020 | 00000000 | 00000000 N | 0.00 | 11012020 | 01 | N | 000018000000 |
| 04 | 551177.00 | 09292020 | 4.25 | 05292021 | 00000000 | 00000000 N | 0.00 | 09292020 | 01 | N | 000018000000 |
| 04 | 950000.00 | 10022020 | 4.75 | 10022020 | 00000000 | 00000000 N | 0.00 | 10022020 | 01 | N | 000018000000 |
| 04 | 584921.42 | 10192020 | 3.75 | 12192020 | 00000000（OCR 原作 o0000000） | 00000000 N | 0.00 | 10192020 | 01 | N | 000018000000 |
| 04 | （空） | 10292020 | 4.75 | 01292021 | 00000000 | 00000000 N | 0.00 | 10292020 | 01 | N | 000018000000 |
| 06 | 768083.23 | 10102020 | 5.25 | 07102030 | 08102025 | 00000000 id | 9305.18 | 10102020 | 07 | N | 000018000000 |
| 12 | 1135702.91 | 11012020 | 4.95 | 10012024 | 00000000 | 00000000 vy? | （空） | 11012020 | 07 | N | 000000000000 |
| 10 | 1234278.16 | 10132020 | 4.00 | 05132025 | 05132025 | 00000000 vy | 10292.90 | 10132020 | 07 | N | 000099000000 |
| 10 | 1120882.87 | 10152020 | 6.13 | 01302025 | 01302025 | 00000000 1d | 6005.71 | 10152020 | 07 | N | 000000000000 |
| 12 | 359539.14 | 10152020 | 5.50 | 02012022 | 00000000 | 00000000 vy | 2665.42 | 10152020 | 07 | N | 000099000000 |
| 10 | 1225072.58 | 10212020 | 6.75 | 01212025 | 01212025 | 00000000 v? | 9508.16 | 10212020 | 07 | N | 000000000000 |

[译注：原文第 40 页表尾另有余额值 1097273.51 与付款额值 8539.85 两处数值在逐位对位时多出，其确切行属以原文档为准；原表最左端尚有一列序号/复选标记列识别不清]
===== [原文第 41 页] =====

## 将开源（免版税）ACTUS 作为一种监管数据策略

- 容器化的 ACTUS-webapp 易于修改/扩展，可读取小型或中型银行的数据——并创建 ACTUS 合约视图。
- 不需要对银行现有系统或操作流程做任何改变。
- 这类附加软件可由监管机构以零成本/低成本提供给银行。
- 使用该软件的银行可获得一些"前瞻性"现金流分析——安装它的额外收益。
- 监管机构由此可获取银行的 ACTUS 持仓数据，从而进行可靠的系统性分析——监管者看到的持仓与银行高管看到的一样。

===== [原文第 42 页] =====

## 用户使用 Docker 容器组件探索 ACTUS

- ACTUS 原始演示：https://demo.actusfrf.org:8080
  - 展示每种合约类型的 ACTUS 现金流事件时间轴
- 已部署的 Shiny 演示：https://dadfir3.shinyapps.io/DaDFiR3demo/
  - 针对所选利率情景的简单利润与现金流组合报告
- R Shiny 演示与 actus-webappV1.1 的 Docker 容器：https://github.com/fnparr/docker-actus
  - 与上面相同的演示——但组件化为带风险因子 API 的独立桌面演示

**架构图（各组件及其连线文字）：**

- 容器化 ACTUS 演示（Containerized ACTUS Demo）：交互式响应式应用（Interactive Reactive application app）——Shiny、R 或 FEMSdev
- 或者（EITHER）：actus-webapp v1.1 服务器（actus-webapp server）——actus-core .jar
- 容器化 MongoDB（Containerized Mongodb）：ACTUS 演示场景（ACTUS Demo scenarios）
- 可下载的 Docker 容器（downloadable docker containers）
- 将浏览器指向（Point browser at）公共服务器（To public server）：https://demo.actusfrf.org:8080 的 actus-webapp

（译注：本页为架构图幻灯片，以上为图中全部文字要素，箭头连接关系见原文档）

===== [原文第 43 页] =====

## ACTUS 云端演示 —— https://dadfir3demo.rshiny.io

（译注：本页为 OCR 识别的网页截图，文字质量有限；以下为界面中可辨认的文字要素，版面布局见原文档）

[图] 网页截图：fnparr.shinyapps.io —— DaDFiR3 演示（浏览器标签另含 R、Docker、R Markdown/Repr、FEMS、登录（Logi...）、本地文件（local...）、共享（Shar...）、镜像（Imag...）等标签文字，部分识别不清）

**页面导航标签：** 利率情景（Interest Rate Scenarios）｜贷款合约现金流组合分析（LoanContract Cashflow Portfolio Analysis）｜上传组合分析（Uploaded Portfolio Analysis）｜帮助（Help）

**左侧操作面板：**

- 选择你的组合（Choose your Portfolio）：BondPortfolio（债券组合）
- 选择分析类型（Choose the analysis type）：累计流动性（accumulated liquidity）
- 选择风险因子情景（Choose the Risk Factor Scenario）：利率上升（increasing Rates）

**主图：** 累计月度流动性——净利息 + 资本流（Cumulative Monthly Liquidity Net Interest + Capital Flows）；纵轴刻度 0、-5000、-10000（含 2、5 等刻度识别不清）；横轴：日期（Date），2015–2025

**数据表（每页显示 25 条，可搜索）：**

| contractType | statusDate | contractRole | contractID | nominalInterestRate | currency |
|---|---|---|---|---|---|
| PAM | 2015-01-01 | RPA | 101 | 0.00 | EUR |
| PAM | 2015-01-01 | RPL | 102 | 0.00 | EUR |
| PAM | 2015-01-01 | RPA | 103 | 0.01 | EUR |

（页面底部另有 "fnparr… / DaDFiR…" 页脚标识；页脚含 ACTUS——算法合约类型统一标准（ALGORITHMIC CONTRACT TYPES UNIFIED STANDARDS）标识及 "init 2015-…" 等文字，识别不清）

===== [原文第 44 页] =====

## 总结

- 一个容器化的开源细粒度合约标准，使在现有金融系统上叠加前瞻性现金流分析变得显著更容易。
- ACTUS 所定义的合约类型覆盖面之广，可以对复杂机构的所有资产类别给出完整的前瞻性视图。
- 由于 ACTUS 是一个开放标准，配有开源、免版税的参考实现与风险 API，监管者与银行高管可以拥有"同样的"风险分析工具。

===== [原文第 45 页] =====

## 有问题吗？（Questions?）

（页脚标识：ACTUS——算法合约类型统一标准（ALGORITHMIC CONTRACT TYPES UNIFIED STANDARDS））

===== [原文第 46 页] =====

## 充分挖掘你的金融数据价值：风险、监管、运营、DeFi 与素养

Getting the Most From Your Financial Data: Risk, Regulation, Operations, DeFi and Literacy

（页脚标识：ACTUS——算法合约类型统一标准；OCR 原作 "BCTUS"，应为 ACTUS 之误识）

[译注：本页为 ACTUS 另一场网络研讨会的宣传页，除上述标题与标识外无其他正文内容]

===== [原文第 47 页] =====

## 加入我们的公司会员社区……

- **350+ 家会员企业**（Member Firms）——跨行业，包括监管机构
- **25,000+ 名专业人士**（Professionals）——遍布全球：美洲、欧洲、非洲、亚洲、澳大利亚

edmcouncil.org

© 2023 EDM Council Inc.

===== [原文第 48 页] =====

## 谢谢！

EDM（EDM Council 标识）

如需更多信息（FOR MORE INFORMATION）：

Allan I. Mendelowitz

CEO，ACTUS 金融研究基金会（ACTUS Financial Research Foundation）

电子邮件：Allan.Mendelowitz@ACTUSfrf.org

EDMCouncil
