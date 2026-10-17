# 金融行业业务本体：基础（FIBO Foundations）

> 原文：FIBO Foundations 基础规范 (OMG formal-17-08-03).pdf ｜ 来源：OMG（对象管理组，www.omg.org）｜ 原文页数：250 页

===== [原文第 1 页] =====

一份 OMG® FIBO® Foundations 出版物

金融行业业务本体：基础（Financial Industry Business Ontology: Foundations）

版本 1.2

__________________________________________________

OMG 文档编号：formal/17-08-03

日期：2017 年 12 月

标准文档 URL：http://www.omg.org/spec/EDMC-FIBO/FND/1.2/

规范性机器可消费文件：

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/AccountingEquity.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/CurrencyAmount.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Accounting/ISO4217-CurrencyCodes.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/AgentsAndPeople/Agents.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/AgentsAndPeople/People.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Agreements/Agreements.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Agreements/Contracts.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Arrangements.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Arrangements/ClassificationSchemes.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/Codes.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Documents.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/IdentifiersAndIndices.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/BusinessDates.rdf

===== [原文第 2 页] =====

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/FinancialDates.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/DatesAndTimes/Occurrences.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Goals.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Objectives.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/Jurisdiction.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Law/LegalCapacity.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/LegalCore.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/FormalOrganizations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Organizations/LegitimateOrganizations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/Organizations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Control.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Ownership.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/OwnershipAndControl.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Parties/Parties.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Parties/Roles.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Places/Addresses.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Countries.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Facilities.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Locations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/VirtualPlaces.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/PaymentsAndSchedules.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/ProductsAndServices.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Quantities/QuantitiesAndUnits.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Relations/Relations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Utilities/Analytics.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/AnnotationVocabulary.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/BusinessFacingTypes.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/AccountingEquity.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/CurrencyAmount.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Accounting/ISO4217-CurrencyCodes.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/AgentsAndPeople/Agents.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/AgentsAndPeople/People.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Agreements/Agreements.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Agreemeents/Contracts.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Arrangements.xml

===== [原文第 3 页] =====

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Arrangements/ClassificationSchemes.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/Arrangements/Codes.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Arrangements/Documents.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/IdentifiersAndIndices.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/BusinessDates.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/FinancialDates.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/DatesAndTimes/Occurrences.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Goals.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Objectives.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/Jurisdiction.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Law/LegalCapacity.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/LegalCore.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/FormalOrganizations.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Organizations/LegitimateOrganizations.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/Organizations.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Control.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Ownership.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/OwnershipAndControl.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Parties/Parties.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Parties/Roles.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Places/Addresses.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Countries.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Places/Facilities.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Locations.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/VirtualPlaces.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/PaymentsAndSchedules.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/ProductsAndServices.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Quantities/QuantitiesAndUnits.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Relations/Relations.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Utilities/Analytics.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/AnnotationVocabulary.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/BusinessFacingTypes.xml

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/AccountingEquity.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/CurrencyAmount.xmi

===== [原文第 4 页] =====

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Accounting/ISO4217-CurrencyCodes.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/AgentsAndPeople/Agents.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/AgentsAndPeople/People.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Agreements/Agreements.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Agreements/Contracts.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Arrangements.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Arrangements/ClassificationSchemes.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/Codes.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/Documents.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Arrangements/IdentifiersAndIndices.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/BusinessDates.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/FinancialDates.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/DatesAndTimes/Occurrences.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Goals.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/GoalsAndObjectives/Objectives.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/Jurisdiction.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20150801/Law/LegalCapacity.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/LegalCore.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/FormalOrganizations.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Organizations/LegitimateOrganizations.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/Organizations.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Control.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Ownership.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/OwnershipAndControl.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Parties/Parties.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Parties/Roles.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Places/Addresses.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Countries.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Facilities.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/Locations.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Places/VirtualPlaces.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/PaymentsAndSchedules.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/ProductsAndServices/ProductsAndServices.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Quantities/QuantitiesAndUnits.xmi

===== [原文第 5 页] =====

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Relations/Relations.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Utilities/Analytics.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/AnnotationVocabulary.xmi

http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Utilities/BusinessFacingTypes.xmi

说明性机器可消费文件：

http://www.omg.org/spec/EDMC-FIBO/FND/20140801/AboutFND.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/AboutFND-1.2.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Accounting/AboutAccounting.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/AgentsAndPeople/AboutAgentsAndPeople.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Agreements/AboutAgreements.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Arrangements/AboutArrangements.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/DatesAndTimes/AboutDatesAndTimes.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/GoalsAndObjectives/AboutGoalsAndObjectives.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Law/AboutLaw.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Organizations/AboutOrganizations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/OwnershipAndControl/AboutOwnershipAndControl.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Parties/AboutParties.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Places/AboutPlaces.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/ProductsAndServices/AboutProductsAndServices.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Quantities/AboutQuantities.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20170201/Relations/AboutRelations.rdf

http://www.omg.org/spec/EDMC-FIBO/FND/20140801/Utilities/AboutUtilities.rdf

_________________________________________________

注：上述各机器可读文件（规范性与说明性）的最新版本也可在相应的无版本号 URL 处获取，即去掉 URL 中的“/201xxxxx/”组成部分后所列的 URL。

===== [原文第 6 页] =====

版权所有 © 2014-2017，EDM Council

版权所有 © 2014-2017，Object Management Group, Inc.

规范的使用——条款、条件与声明

本文档中的材料按照下述条款、条件和声明详述一项对象管理组（OMG）规范。本文档不表示任何公司承诺在其产品中实现本规范的任何部分。本文档所含信息如有变更，恕不另行通知。

许可

上文所列公司已授予对象管理组（Object Management Group, Inc.，OMG）一项非独占、免版税、已付清、全球范围的许可，允许其复制和分发本文档、修改本文档并分发修改后版本的副本。上述各版权所有者均已同意：任何人因使用本文所载规范或使任何计算机软件遵循该规范而使用任一此类版权所有者在此收录的材料，均不应被视为侵犯该版权所有者的版权。

在遵守下述全部条款和条件的前提下，本规范版权所有者特此授予您一项已付清、非独占、不可转让、永久、全球范围的许可（不含再许可授予权），允许您使用本规范来创建并分发基于本规范的软件和专用规范，并按照《版权法》（Copyright Act）的规定使用、复制和分发本规范；但须满足以下条件：（1）上述版权声明及本许可声明均出现在本规范的任何副本上；（2）对本规范的使用仅出于信息参考目的，不得将其复制或张贴到任何网络计算机上、不得在任何媒体上广播，亦不得将其转售或以商业目的转让；（3）不得对本规范进行任何修改。若您违反上述任何条款或条件，本有限许可将自动终止，恕不另行通知。许可终止后，您应立即销毁您持有或控制的任何规范副本。

专利

请规范采用者注意，遵循或采用 OMG 规范可能需要使用某项受专利权覆盖的发明。OMG 不负责识别任何 OMG 规范可能需要许可的专利，也不负责对提请其注意的这些专利的法律有效性或范围进行法律调查。OMG 规范仅具前瞻性和建议性。潜在用户应自行保护自己免受专利侵权责任。

一般使用限制

任何对本规范未经授权的使用都可能违反版权法、商标法以及通信法规和条例。本文档包含受版权保护的信息。保留所有权利。未经版权所有者许可，本文档中受版权保护的任何部分均不得以任何形式或任何方式——图形、电子或机械方式，包括复印、录音、磁带复制或信息存储与检索系统——进行复制或使用。

保修免责声明

虽然本出版物被认为内容准确，但系“按原样”提供，并可能含有错误或排版差错。对象管理组及上文所列公司对本出版物不作任何明示或默示的保证，包括但不限于任何所有权或权利归属的保证、适销性的默示保证或特定用途适用性的保证。在任何情况下，对象管理组或上文所列任何公司均不对本文所含错误承担责任，也不对任何用户或任何第三方在提供、履行或使用本材料的过程中发生的直接、间接、附带、特殊、后果性、信赖或补偿性损害（包括利润、收入、数据或使用的损失）承担责任，即使已被告知发生此类损害的可能性。

===== [原文第 7 页] =====

使用本规范开发的软件，其质量和性能的全部风险由您自行承担。本保修免责声明构成授予您的本规范使用许可的必要组成部分。

受限权利说明

美国政府对本文件的使用、复制或披露受以下条款所列限制的约束：DFARS 252.227-7013《技术数据和计算机软件权利》条款的 (c)(1)(ii) 项，或 48 C.F.R. 52.227-19《商业计算机软件——受限权利》条款的 (c)(1) 和 (c)(2) 项，或《国防部联邦采购条例补充规定》（DoD F.A.R. Supplement）48 C.F.R. 227.7202-2 及其后续版本中的规定，或《联邦采购条例》（Federal Acquisition Regulations）48 C.F.R. 12.212 及其后续版本中的规定（视适用情况而定）。本规范版权所有者如上所示，可通过对象管理组联系，地址：Object Management Group, 109 Highland Avenue, Needham, MA 02494, U.S.A.。

商标

CORBA®、CORBA logos®、FIBO®、Financial Industry Business Ontology®、FINANCIAL INSTRUMENT GLOBAL IDENTIFIER®、IIOP®、IMM®、Model Driven Architecture®、MDA®、Object Management Group®、OMG®、OMG Logo®、SoaML®、SOAML®、SysML®、UAF®、Unified Modeling Language®、UML®、UML Cube Logo®、VSIPL® 和 XMI® 是对象管理组（Object Management Group, Inc.）的注册商标。

完整商标清单请见：http://www.omg.org/legal/tm_list.htm。文中提及的所有其他产品或公司名称仅用于识别目的，且可能是其各自所有者的商标。

合规

上述版权所有者确认，对象管理组（其自身或通过其指定方）过去是、并将始终是唯一有权授权计算机软件的开发者、供应商和销售者使用认证商标、商标或其他特殊标志来表明与本材料合规的实体。

在本许可条款下开发的软件，当且仅当其合规性质与本规范所述适用合规点完全匹配时，方可声称与本规范合规或一致。仅部分匹配适用合规点的软件只能声称“基于本规范”开发，不得声称与本规范合规或一致。若对象管理组（Object Management Group, Inc.）实现或批准了测试套件，则使用本规范开发的软件只有顺利完成该测试套件时，方可声称与本规范合规或一致。

===== [原文第 8 页] =====

OMG 的问题报告程序

所有 OMG 规范都需接受持续的评审和改进。作为该过程的一部分，我们鼓励读者通过主页 http://www.omg.org 上“文档”（Documents）下的“报告缺陷/问题”（Report a Bug/Issue）问题报告表单（http://issues.omg.org/issues/create-new-issue）报告他们可能发现的任何歧义、不一致或不准确之处。
===== [原文第 9 页] =====

目录

1 范围 …………………………………………………………………………… 7

1.1 概述 …………………………………………………………………………… 7

1.2 FIBO 的应用与用途 …………………………………………………………… 7

1.3 FIBO 与操作性本体的区别 …………………………………………………… 8

1.4 FIBO 与数据模型的区别 ……………………………………………………… 8

1.5 定义 …………………………………………………………………………… 9

1.5.1. 定义政策 ………………………………………………………………… 9

2 一致性 ………………………………………………………………………… 11

2.1 概述 …………………………………………………………………………… 11

2.2 模型内容的合规技术应用 …………………………………………………… 11

2.2.1 评估 FIBO 模型一致性 …………………………………………………… 11

2.2.2 评估 FIBO ODM 一致性 ………………………………………………… 12

2.3 FIBO 扩展一致性 …………………………………………………………… 12

2.3.1 标注 ………………………………………………………………………… 12

2.3.2 模型一致性 ………………………………………………………………… 12

2.3.3 与主题的关系 ……………………………………………………………… 13

2.4 模型内容的合规业务呈现 …………………………………………………… 13

2.4.1 一般要求 …………………………………………………………………… 13

2.4.2 FIBO 业务图一致性 ……………………………………………………… 14

2.4.3 FIBO 业务表一致性 ……………………………………………………… 14

3 参考文献 ……………………………………………………………………… 17

3.1 规范性引用文件 ……………………………………………………………… 17

3.2 非规范性引用文件 …………………………………………………………… 18

3.3 对已采纳 OMG 规范的更改 ………………………………………………… 18

4 术语和定义 …………………………………………………………………… 19

5 符号与缩略语 ………………………………………………………………… 23

5.1 符号 …………………………………………………………………………… 23

5.2 缩略语 ………………………………………………………………………… 23

6 补充信息 ……………………………………………………………………… 25

6.1 如何阅读本规范 ……………………………………………………………… 25

金融行业业务本体：基础，v 1.2　1

===== [原文第 10 页] =====

6.1.1 读者群体 …………………………………………………………………… 25

6.2 致谢 …………………………………………………………………………… 26

6.3 记法 …………………………………………………………………………… 27

6.4 业务模型内容的解读 ………………………………………………………… 29

6.4.1 引言 ……………………………………………………………………… 29

6.4.2 模型 ………………………………………………………………………… 29

6.4.3 解读 ………………………………………………………………………… 30

7 引言 …………………………………………………………………………… 33

7.1 阅读本标准 …………………………………………………………………… 33

7.2 使用场景 ……………………………………………………………………… 33

7.2.1 模型驱动开发 ……………………………………………………………… 33

7.2.2 语义技术开发 ……………………………………………………………… 34

7.2.3 系统和/或数据源的集成 …………………………………………………… 34

8 架构 …………………………………………………………………………… 35

8.1 本体定义元模型（ODM）的使用与适配 ………………………………… 35

8.2 本体架构与命名空间 ………………………………………………………… 35

8.3 基于 FIBO 的报告 …………………………………………………………… 40

8.3.1 面向业务的方法 …………………………………………………………… 40

9 补充元数据 …………………………………………………………………… 43

9.1 引言 …………………………………………………………………………… 43

9.2 族与规范元数据 ……………………………………………………………… 43

9.3 模块元数据 …………………………………………………………………… 45

9.4 本体级元数据 ………………………………………………………………… 45

9.5 “关于”（About）文件 ……………………………………………………… 46

9.5.1 EDM Council FIBO 族 About 文件 ……………………………………… 46

9.5.2 规范 About 文件 …………………………………………………………… 46

9.5.3 规范版本 About 文件 ……………………………………………………… 46

9.5.4 模块 About 文件 …………………………………………………………… 46

9.6 本体实体级元数据 …………………………………………………………… 46

9.6.1 定义、注释与标签 ………………………………………………………… 46

9.6.2 同义术语 …………………………………………………………………… 47

9.6.3 溯源与交叉引用注释 ……………………………………………………… 47

2　金融行业业务本体：基础，v1.2

===== [原文第 11 页] =====

9.6.4 变更管理注释 ……………………………………………………………… 48

10 模型内容报告 ……………………………………………………………… 49

10.1 模块：实用工具（Utilities） ……………………………………………… 49

10.1.1 本体：注释词汇表（Annotation Vocabulary） ……………………… 49

10.1.2 本体：面向业务的类型（Business Facing Types） …………………… 54

10.1.3 本体：分析（Analytics） ………………………………………………… 58

10.2 模块：关系（Relations） …………………………………………………… 63

10.2.1 本体：关系（Relations） ………………………………………………… 63

10.3 模块：目标与目的（Goals and Objectives） ……………………………… 75

10.3.1 本体：目标（Goals） …………………………………………………… 75

10.3.2 本体：目的（Objectives） ……………………………………………… 76

10.4 模块：参与方（Parties） …………………………………………………… 78

10.4.1 本体：参与方（Parties） ………………………………………………… 78

10.4.2 本体：角色（Roles） …………………………………………………… 81

10.5 模块：编排（Arrangements） ……………………………………………… 84

10.5.1 本体：编排（Arrangements） …………………………………………… 84

10.5.2 本体：分类方案（Classification Schemes） ………………………… 85

10.5.3 本体：代码（Codes） …………………………………………………… 87

10.5.4 本体：标识符与指数（IdentifiersAndIndices） ……………………… 89

10.5.5 本体：文档（Documents） ……………………………………………… 91

10.6 模块：代理与人（Agents and People） …………………………………… 94

10.6.1 本体：代理（Agents） …………………………………………………… 94

10.6.2 本体：人员（People） …………………………………………………… 96

10.7 模块：地点（Places） ……………………………………………………… 105

10.7.1 本体：位置（Locations） ……………………………………………… 105

10.7.2 本体：国家（Countries） ……………………………………………… 107

10.7.3 本体：地址（Addresses） ……………………………………………… 109

10.7.4 本体：设施（Facilities） ……………………………………………… 111

10.7.5 本体：虚拟地点（VirtualPlaces） …………………………………… 115

10.8 模块：组织（Organizations） …………………………………………… 117

10.8.1 本体：组织（Organizations） ………………………………………… 117

10.8.2 本体：正式组织（Formal Organizations） …………………………… 119

10.8.3 本体：合法组织（Legitimate Organizations） ……………………… 121

金融行业业务本体：基础，v 1.2　3

===== [原文第 12 页] =====

10.9 模块：协议（Agreements） ……………………………………………… 123

10.9.1 本体：协议（Agreements） …………………………………………… 123

10.9.2 本体：合同（Contracts） ……………………………………………… 126

10.10 模块：法律（Law） ……………………………………………………… 135

10.10.1 本体：法律核心（Legal Core） ……………………………………… 135

10.10.2 本体：司法管辖（Jurisdiction） ……………………………………… 138

10.10.3 本体：法律能力（Legal Capacity） ………………………………… 144

10.11 模块：所有权与控制（Ownership and Control） ……………………… 150

10.11.1 本体：控制（Control） ………………………………………………… 150

10.11.2 本体：所有权（Ownership） ………………………………………… 154

10.11.3 本体：所有权与控制（OwnershipAndControl） ……………………… 159

10.12 模块：会计（Accounting） ……………………………………………… 161

10.12.1 本体：会计权益（Accounting Equity） ……………………………… 161

10.12.2 本体：货币金额（Currency Amount） ……………………………… 165

10.13 模块：日期与时间（Dates and Times） ………………………………… 175

10.13.1 本体：金融日期（FinancialDates） ………………………………… 175

10.13.2 本体：发生（Occurrences） ………………………………………… 190

10.13.3 本体：营业日期（BusinessDates） …………………………………… 194

10.14 模块：量（Quantities） …………………………………………………… 200

10.14.1 本体：量与单位（QuantitiesAndUnits） …………………………… 200

10.15 模块：产品与服务（Products and Services） …………………………… 206

10.15.1 本体：产品与服务（Products and Services） ……………………… 206

10.15.2 本体：支付与日程（Payments and Schedules） ……………………… 215

附录 A：本规范组成部分的机器可读文件 ………………………………… 223

附录 B：共享语义处理 ………………………………………………………… 225

B.1 引言 …………………………………………………………………………… 225

B.2 共享语义处理 ………………………………………………………………… 225

附录 C：逻辑模型与概念模型比较 ………………………………………… 227

C.1 比较表 ……………………………………………………………………… 227

C.2 详细模型比较 ……………………………………………………………… 227

C.3 模型划分 …………………………………………………………………… 229

C.3.1 独立、相对与中介事物 ………………………………………………… 230

4　金融行业业务本体：基础，v1.2

===== [原文第 13 页] =====

C.3.2 具体与抽象事物 ………………………………………………………… 230

C.3.3 连续体与发生体事物 …………………………………………………… 231

附录 D：如何扩展 FIBO 本体 ………………………………………………… 233

D.1 本附录所用术语 …………………………………………………………… 233

D.2 概述 …………………………………………………………………………… 233

D.2.1 事物的类 ………………………………………………………………… 233

D.2.2 模型与主题的关系 ……………………………………………………… 233

D.2.3 如何建模新类 …………………………………………………………… 234

D.2.4 声明类不相交 …………………………………………………………… 234

D.2.5 如何建模关于事物的新事实 …………………………………………… 234

D.2.6 逆关系 …………………………………………………………………… 236

D.2.7 如何以及何时使用枚举 ………………………………………………… 236

D.2.8 Foundations 概念的使用 ………………………………………………… 237

D.2.9 内容创建总结 …………………………………………………………… 237

D.3 呈现方面的考虑 ……………………………………………………………… 238

D.3.1 标注 ……………………………………………………………………… 238

D.3.2 本体 ……………………………………………………………………… 239

D.3.3 UML 方面的考虑 ………………………………………………………… 239

附录 E：使用 FIBO 创建应用（说明性） …………………………………… 241

E1. 引言 …………………………………………………………………………… 241

E.1.1 原则 ……………………………………………………………………… 241

E.1.2 操作性本体 ……………………………………………………………… 241

E.1.3 常规应用 ………………………………………………………………… 242

金融行业业务本体：基础，v 1.2　5

===== [原文第 14 页] =====

前言

OMG

对象管理组（Object Management Group, Inc.，OMG）成立于 1989 年，是一个开放成员、非营利性的计算机行业标准联盟，负责制定并维护计算机行业规范，以支持在分布式异构环境中具有互操作性、可移植性和可复用性的企业应用。其成员包括信息技术供应商、最终用户、政府机构和学术界。

OMG 成员公司遵循一套成熟、开放的流程来编写、采纳和维护其规范。OMG 的规范实现了模型驱动架构（Model Driven Architecture®，MDA®），通过覆盖多种操作系统、编程语言、中间件与网络基础设施以及软件开发环境的全生命周期企业集成方法，使投资回报率（ROI）最大化。OMG 的规范包括：UML®（Unified Modeling Language™，统一建模语言）、CORBA®（Common Object Request Broker Architecture，公共对象请求代理体系结构）、CWM™（Common Warehouse Metamodel，公共仓库元模型），以及面向数十个垂直市场的行业特定标准。

有关 OMG 的更多信息请访问 http://www.omg.org/。

OMG 规范

如上所述，OMG 规范涵盖中间件、建模和垂直领域框架。所有 OMG 规范均可从 OMG 网站获取：

http://www.omg.org/spec

所有 OMG 正式规范均可从我们的网站免费下载。（实现 OMG 规范的产品可向各供应商获取。）规范副本有 PostScript 和 PDF 两种格式，可从上文所引的规范目录获取，或联系对象管理组（Object Management Group, Inc.）：

OMG 总部

109 Highland Avenue

Needham, MA 02494

USA

电话：+1-781-444-0404

传真：+1-781-444-0320

电子邮件：pubs@omg.org

部分 OMG 规范也以 ISO 标准的形式提供。请查阅 http://www.iso.org

问题

我们鼓励读者通过报告表单报告本规范的任何技术或编辑问题：

http://issues.omg.org/issues/create-new-issue

6　金融行业业务本体：基础，v1.2
===== [原文第 15 页] =====

1 范围

1.1 概述

本规范是称为金融行业业务本体（Financial Industry Business Ontology，FIBO）的规范族中的一份。FIBO 是对金融行业术语所代表概念的一个模块化形式模型，这些术语取自合同、产品/服务规格以及治理与监管合规文件等官方金融组织文件中的用法。这被称为业务概念模型（Business Conceptual Model），以区别于数据模型或 IT 实现的模型或描述。

金融行业的范围涵盖管理货币的各类组织，包括信用社、银行、信用卡公司、保险公司、消费金融公司、证券经纪公司、投资基金以及一些政府支持企业。

本特定规范定义 FIBO 的基础（Foundations）模块：一组业务概念，旨在为其他 FIBO 规范中给出的金融行业术语语义提供支持。基础模块本身又划分为若干模型或本体。

FIBO 基础模型定义的是并非金融行业独有、但为定义金融概念所必需的一般概念。因此，FIBO 基础模块包含若干基本的法律、合同和组织概念等。其他行业标准中已有的概念不在收录范围内，但在某些情况下会收录一个“代理”（Proxy）概念供参照之用，例如地址和国家概念。收录这些概念的理由有二：

- 金融行业概念通常是非金融的一般概念（如合同、承诺、交易、组织等）的特化。这些一般概念收录在 FIBO 基础模块中，以便在其他 FIBO 规范中定义它们的特化；

- 金融行业概念的属性经常需要借助与非金融概念（如国家、司法管辖、地址等）的关系来表述。这些概念收录在 FIBO 基础模块中，以便其他 FIBO 规范中的属性可以引用它们。

FIBO 概念采用两种形式的定义来编档：

1. 概念及其与其他概念之间关系的结构化本体规范，使用网络本体语言（Web Ontology Language，OWL）表示。

2. 自然语言定义，即使用金融行业词汇以自然语言表述这些概念。

本规范既涵盖模型的内容，也涵盖用于产出和呈现该模型的底层架构。

本规范提供了若干说明性附录，以帮助潜在用户采纳和实施本规范及其他 FIBO 规范。

1.2 FIBO 的应用与用途

FIBO 相对于数据、消息或推理元模型的一项关键优势在于，它能提供一个牢固植根于金融行业从业者所理解和使用的概念的语义锚点。FIBO 使得逻辑数据模型的创建成为可能，从而使这些逻辑模型的形式语义源自 FIBO。

金融行业业务本体：基础，v 1.2　7

===== [原文第 16 页] =====

FIBO 支持派生本体，用于语义推理和查询类应用。由于 FIBO 本身是采用 OWL 语言的形式构造来表述的，这类操作性本体可以直接从 FIBO 概念本体派生，并根据需要进行调整以支持任何应用特定的约束。

FIBO 能够对新出台和现有的法规进行消歧。只要监管要求引用了 FIBO 中的形式概念，这些监管要求中所提及的术语、或其强制要求的报告中的术语，在语义上就是无歧义的。

FIBO 的一个重要目标是让形式化的业务定义可用于法律文件，如合同、销售与支付条款和条件、知识产权保护、合规报告；并为广告和面向客户的网站上使用的较非正式语言提供支撑。

本规范中的业务术语和定义可用作参照模型，企业可将其专有模型（语义模型或本体）与之关联；也可用作所有相关数据模型的目录。

1.3 FIBO 与操作性本体的区别

预期读者：技术建模者、数据架构师

无论用途如何，本体都是对现实世界论域中事物的一种形式化表示。这里涉及两种截然不同的用途：

- 业务本体（业务概念模型），如本规范所述——它使用所选记法的全部表达能力来形式化地定义论域中的事物，而不考虑应用的技术约束；

- 操作性本体（operational ontology）则受限于在某个特定语义应用的参数范围内运行。通常，它只包含业务概念本体中构造的一个子集，且该子集通常构成一个可判定的本体。

当某事物要用于应用之中时，必然会有技术约束施加于该应用。这一点在应用包含本体时与其他技术并无二致。

可能适用于操作性本体的技术约束，必然不适用于业务概念本体。也就是说，应用领域中存在某些技术约束，这一事实不应以任何方式影响业务事实在业务概念本体中被形式化捕获和建模的方式。

1.4 FIBO 与数据模型的区别

FIBO 可以与各种类型的文档/消息/数据/推理模式（schema）相区分。

- FIBO 对金融行业的现实世界或规划中的世界进行建模。

- 仅在下列特定条件下，FIBO 才会包含其自身概念的实例。除此以外，FIBO 只包含概念——即使这些概念在金融的现实世界或规划世界中只有单一实例。

为定义引用这些实例的属性所必需的实例；

o

以扩展方式定义的事物的类；以及

o

示例

o

- FIBO 不是任何一种数据、消息或推理模型，尽管它能为其增添巨大价值。它不对为推理而优化的文档/消息/数据内容或模式建模。

FIBO 不会收录关于内容、消息、信息或数据之结构的概念，即使这些数据本身是关于金融行业的。

8　金融行业业务本体：基础，v1.2

===== [原文第 17 页] =====

这里将 FIBO 模型称为“业务概念模型”，对应于信息架构 Zachman 框架的第 2 层。

FIBO 模型的范围与逻辑模型及物理模型范围之间的区别在附录 C 中进一步说明。

1.5 定义

人类可读的定义由业务主题专家（subject matter expert，SME）参与制定并汲取其意见。许多定义源自行业数据或消息标准中与这些术语对应的数据元素的定义。必要时，这些定义经过了改写，以确保它们描述的是事物或事实本身，而非关于这些事物或事实的数据的数据元素，随后由行业主题专家评审，以确保此类改写准确表达了业务概念的含义。当数据或消息标准中的定义不完整、依赖上下文或同义反复时，则由参与这些评审的行业主题专家重新拟定定义，或提出并采纳第三方定义。

1.5.1. 定义政策

在某些情况下，定义取自第三方来源。为 FIBO 行业术语确定定义的政策如下（且在未来的迭代和扩展中保持不变）：

1. 若某术语没有经主题专家认可的定义，则使用“Barrons DICTIONARY OF FINANCE AND INVESTMENT TERMS（巴伦金融与投资词典），第 8 版，John Downes 与 Jordan Elliot Goodman 著”。

2. 若某术语及其可接受的定义不在 Barrons 词典中，则在满足许可要求的前提下，以 http://www.investopedia.com/dictionary/ 为权威来源。

3. 若某术语及其可接受的定义既不在 Barrons 词典中，也不在 Investopedia 词典中，则以 http://www.bankersalmanac.com/addcon/dictionary/ 为权威来源。

4. 若某术语在这些金融行业来源中没有可接受的定义或根本不存在于这些来源中，则以 http://www.merriam-webster.com 为权威来源。

5. 当金融行业术语的定义与另一行业中相同术语的定义发生冲突时，FIBO 中采用金融行业的定义。

在所有情况下，定义的来源（或其改写所依据的来源）都记录在该概念的注释元数据中。

金融行业业务本体：基础，v 1.2　9

===== [原文第 18 页] =====

本页有意留白。

10　金融行业业务本体：基础，v1.2

===== [原文第 19 页] =====

2 一致性

2.1 概述

本条款为以下类型的制品定义一致性点：

- FIBO 的技术应用，如逻辑数据模型、XML 模式、操作性本体、代码及其他技术制品

- FIBO 的扩展

- 面向业务消费的 FIBO 表示

以图的形式

o

以电子表格或表的形式

o

FIBO 技术应用的一致性是最重要的一致性点，因为它涉及的核心问题是：与 FIBO 所定义的本体保持一致究竟意味着什么。相比之下，扩展和表示的一致性虽然仍然重要，但属于次一等关注点。

请注意，除了合规应用之外，还存在若干场景：某人可能将 FIBO 本体用作业务概念模型，同时应用自己的设计来满足其需求。对于每一种可能正当开发出合格应用（常规数据库应用或操作性 OWL 本体）的方式，我们不可能为其逐一定义具体的一致性点。非规范性附录（附录 E）描述了若干可接受的模型架构，它们可以充分反映 FIBO 基础模块及任何其他 FIBO 规范中的材料。

2.2 模型内容的合规技术应用

FIBO 内容的技术应用是指声称与 FIBO 相符的逻辑数据模型、XML 模式、操作性本体、代码制品及其他技术制品。

2.2.1 评估 FIBO 模型一致性

给定某技术应用包含一组信息元素，其中若干元素与 FIBO 中的概念相对应，则当且仅当满足以下条件时，该应用即为 FIBO 模型一致（FIBO Model Conformant）：

- 这些信息元素中至少有一个对应于声称一致性所针对的 FIBO 本体中的某个概念

- 该应用不允许存在如下实际数据：它们不构成那些对应 FIBO 概念的有效实例集；换言之，若将数据表示为对应 FIBO 概念的个体集合，则它们将构成一个无矛盾的有效 FIBO 模型

允许信息元素拥有比 FIBO 中更多的信息，或比 FIBO 中的元素受到更多限制。

2.2.1.1 完整 FIBO 基础模型一致性

若某技术应用对完整的 FIBO 基础本体集合是 FIBO 模型一致的，则该应用满足完整 FIBO 基础模型一致性（Full FIBO Foundations Model Conformance）。

金融行业业务本体：基础，v 1.2　11

===== [原文第 20 页] =====

2.2.1.2 FIBO 本体模型一致性

若某技术应用对某个特定的 FIBO 基础本体是 FIBO 模型一致的，则该应用满足该特定本体的 FIBO 本体一致性（FIBO Ontology Conformance）。因此，第 10 章中的每个本体都有各自独立的一致性点。

2.2.2 评估 FIBO ODM 一致性

FIBO 的一个扩展若以 ODM（OMG 本体定义元模型）表达，且仅使用本规范架构条款（8）中定义的 ODM 建模构造子集，则该扩展是 FIBO ODM 一致的。

若该技术应用不是 OWL 本体，则根据定义，该应用不是 FIBO ODM 一致的。

2.3 FIBO 扩展一致性

这里的一致性点定义既适用于在本地使用时对模型内容的扩展，也适用于为向 FIBO 本身提交新模型内容所做的准备。对于扩展 FIBO 本身的每个本体，可声称以下一致性点：

- ODM 表述的 FIBO 完整扩展（FIBO-Full Extension in ODM）：满足 FIBO 扩展一致性（见下文）及 FIBO ODM 一致性

- OWL 表述的 FIBO 完整扩展（FIBO-Full Extension in OWL）：满足 FIBO 扩展一致性（见下文）及 OWL2 一致性

反过来，要满足 FIBO 扩展一致性，一个本体必须满足 FIBO 模型一致性（见 2.2.1）以及以下三个子条款中与标注、模型一致性和与主题关系相关的规则。

2.3.1 标注

所有具名模型构造都必须提供面向业务的标签。这些标签必须符合以下形式要求：

- 标签应使用规范英语表达，包括空格和标点，除专有名词外一律小写。

- 标签应表示一个平实的英语名称（采用美式英语拼写），即金融行业最常用的名称。

- 标签无需在整个模型中唯一。

- 应至少存在一个不含首字母缩略词（包括业务缩略词）形式的面向业务的标签，除非此类缩略词是在业务领域中指称该概念的唯一手段（例如“CDO Squared”）。

2.3.2 模型一致性

推理（reasoning）是这样一种机制：推理器借此对本体及相关知识库中所作的逻辑断言进行求值。逻辑断言就是声明某一前提为真的显式陈述。这些断言合在一起构成一个逻辑理论，而一个一致的理论是不包含任何逻辑矛盾的理论。这意味着至少存在该理论的一种解释，使其中包含的所有公理均可证明为真。FIBO 基础本体中所表达的逻辑断言已使用多个专门为支持 OWL 2 而设计的推理器进行了检查，检查内容包括内部逻辑一致性（即单个本体内部的一致性）以及带导入闭包的逻辑一致性（即包括任何被导入本体中的全部公理以及所论单个本体中公理的一致性）。

12　金融行业业务本体：基础，v1.2

===== [原文第 21 页] =====

任何 FIBO 扩展若要一致，除了按 OWL 规范在语法上正确之外，还必须经验证在逻辑上是一致的（内部一致且相对于导入一致）。可用于验证 OWL 2 本体逻辑一致性的推理引擎示例在 Wikipedia 上的一篇文章中讨论（脚注 1：http://en.wikipedia.org/wiki/Semantic_reasoner）。OMG 本体特别兴趣组（ontology@omg.org）的成员也可以推荐可能有助于 FIBO 用户验证其扩展的工具。

除了逻辑上一致之外，合规的 FIBO 扩展还必须是它所导入的每个 FIBO 本体的保守扩展（conservative extension），即该扩展不得对被导入本体中定义的概念证明出新的逻辑断言。更形式化地说：任何仅涉及某个被导入 FIBO 本体词汇表中概念的逻辑断言，在某合规扩展中可证，当且仅当它在该被导入本体中可证。这一条件确保合规的 FIBO 扩展使用被导入 FIBO 本体中定义的概念而不通过收窄或限制改变其含义，并支持合规 FIBO 扩展的可组合性。与逻辑一致性一样，推理器可用于验证某个 OWL2 本体是被导入本体的保守扩展，但总体而言这是一个更困难的问题，因此推理器判定它需要更长时间。诸如禁止对被导入概念施加限制之类的实用准则有助于确保扩展是保守的，但一般而言仍有可能以隐蔽的方式间接限制被导入的概念，因此应使用推理器来验证一致性。

2.3.3 与主题的关系

在对 FIBO 模型内容的任何扩展中，每个作为类、对象属性或数据属性的模型元素都应对应于现实世界中的某个事物。任何模型元素都不得指称诸如数据库字段、内部标识符、数据库键之类的技术构造。

对于本身即是业务领域中重要的、公开共享部分的信息构造则作为例外处理，例如公开发布的标识符、证券标识符、评级代码等。在每一种此类情况下，都应存在某个形式化标识的方案，其中定义了所论的代码。

判断某类“信息”是否应视为真实存在的一个合适检验标准是：该信息是否被公开共享，或者若为私有，是否在业务供应链范围内提供。示例包括法定实体标识符（Legal Entity Identifier）、证券招募说明书、已发布的指数、利率。

2.4 模型内容的合规业务呈现

FIBO 内容的呈现有两个一致性点：

- FIBO 业务图（FIBO Business Diagram）

- FIBO 业务表（FIBO Business Table）

任何声称支持其中之一或两者（业务呈现一致性点）的工具，都必须能够以现有序列化格式（UML XMI、ODM XMI 或 OWL）之一导入可用的 FIBO 内容，并产出符合该一致性点所定义要求的图和/或表。

为避免疑义，本子条款描述的是呈现给业务主题专家的图，而非构成本规范本身的图。FIBO 模型一致性可以不参照本一致性点而声称，模型内容可以向包括业务读者在内的各类读者呈现，而无需声称与本子条款一致。

2.4.1 一般要求

本规范要求：模型内容以本规范所述的一组图和表中的一种或多种形式，向业务领域人员开放获取。若读者查看模型术语、

金融行业业务本体：基础，v 1.2　13

===== [原文第 22 页] =====

定义和关系的唯一途径，需要超越本规范附录所传达的知识、对某种模型语言（如 UML 或 OWL）有形式化理解，则该 FIBO 模型内容的呈现就不是合规的 FIBO 业务呈现（即合规的 FIBO 业务图或合规的 FIBO 业务表）。为避免疑义，不合规的业务呈现是指任何包含如下符号（无论图形式还是文本形式）的格式：这些符号的含义不同于一个受过良好教育但非技术背景的人会赋予那些事物的含义。

2.4.2 FIBO 业务图一致性

对于模型内容中出现的 OWL 特性（如对属性或类的限制），应以某种传达其业务意图的方式呈现，而无需参照 OWL 语法表示这些构造的方式。

OWL 构造应由无需专业技术训练即可理解的简单构造表示，如方框、箭头和线条。

所有图上的所有记法应仅表示 OWL 的特性，除非被明确标识为附加注释（旨在增进对模型业务内容的理解，且不属于模型本身的一部分）。

在由 OWL 工具或其他非 UML 工具生成的图中，不得出现不代表 OWL 某种特性的内容，除非被明确标识为旨在增进对模型业务内容理解的视觉装饰。

若使用 UML 泛化（Generalization）记法，应以“箭头”垂直向上指向的方式布局，采用垂直树状样式或直接路由样式。泛化关系也可以使用更直观的非 UML 记法表示，此时本要求不适用。

2.4.3 FIBO 业务表一致性

本子条款涉及表格形式的呈现。其范围可以从基本的术语、定义和同义词呈现，到表示全部模型内容（或除关系之间的关系以外的全部模型内容）的表。合规的 FIBO 业务表可以呈现为电子表格，或表格版式的文本文档。

2.4.3.1 基本表

采用“基本”（Basic）表格格式的合规 FIBO 业务表应仅展示以下条目：

- 术语（概念的首选标签）

类和属性可在同一列，也可分列

o

同义词可在同一列（在首选标签下方以圆括号标注），也可单列一列，列首为“同义词”（Synonyms）

o

- 定义

这些应照此标注。

该表应只展示 FIBO 模型内容中代表有意义的业务概念的构造，而不展示那些处理模型集合论逻辑的附加构造。也就是说，基本表应只展示（并区分）：

- 类

- 关系属性

- 简单属性

14　金融行业业务本体：基础，v1.2

===== [原文第 23 页] =====

2.4.3.2 扩展表

采用扩展表格格式的合规 FIBO 业务表应符合以下要求。

扩展表应涵盖每项基本模型特性，如下所示（它们可由单独的列分别覆盖，也可将多个特性归入较少数量的列中，并以子标题区分）：

- 术语

- 定义

- 同义词

- 简单属性的值域（标题为“简单类型”（Simple Type））

- 关系属性的值域（标题为“相关事物”（Related Thing））

- 属性类型

- 超类/超属性（可标注为“父”（Parent））

- 不相交（标注为“互斥”（mutually exclusive））

- 附加元数据可显示也可不显示，由建模者自行决定，并视预期用途而定（例如评审备注注释）。

以下模型构造应纳入扩展表报告，顺序大致如下：

- 类（包括与逻辑并集等价的类以及由个体枚举构成的类）

- 关系属性

- 简单属性

- 任何表示逻辑并集的具名类与作为该并集成员的各类之间的关系

- 个体

从个体到类的“typeOf”关系（标注为“类型为”（type of））

o

- 个体的枚举集合

从被枚举类到该集合中每个个体成员的“oneOf”关系

o

- 注释——对其呈现方式无特定要求。

对象属性和数据属性应在全模型的所有报告中仅出现一次，且应出现在定义该属性的本体中。

这些要求的意图是：报告展示每类事实，且仅展示一次，并按逻辑顺序排列。

金融行业业务本体：基础，v 1.2　15
===== [原文第 24 页] =====

本页有意留白。

16　金融行业业务本体：基础，v1.2

===== [原文第 25 页] =====

3 参考文献

3.1 规范性引用文件

下列规范性文件通过在本正文中引用而构成本规范的条款。对于注明日期的引用文件，这些出版物的后续修改或修订均不适用。

| 引用 | 描述 |
|---|---|
| [Dublin Core] | DCMI 元数据术语，由都柏林核心元数据倡议（Dublin Core Metadata Initiative）于 2013-06-14 发布。可访问 http://www.dublincore.org/documents/dcmi-terms/。 |
| [ISO 1087] | ISO 1087-1:2000 术语工作——词汇——第 1 部分：理论与应用 |
| [ISO 4217a] | ISO 4217 表示货币与资金的代码，第 7 版，2008-07-15 |
| [ISO 4217b] | ISO 4217 货币与资金代码表，2014-03-28 |
| [MOF Core] | 元对象设施（Meta Object Facility，MOF™）核心，v2.4.1。OMG 现行规范，formal/2011-08-07。可访问 http://www.omg.org/spec/MOF/2.4.1/。 |
| [MOF XMI] | MOF 2/XMI（XML 元数据交换）映射规范，v2.4.1。OMG 现行规范，formal/2011-08-09。可访问 http://www.omg.org/spec/XMI/2.4.1/。 |
| [ODM 1.0] | 本体定义元模型（Ontology Definition Metamodel，ODM），v1.0。现行规范，formal/2009-05-01。可访问 http://www.omg.org/spec/ODM/1.0/。 |
| [ODM 1.1] | 本体定义元模型（ODM）便利规范，v1.1，可从 ODM 1.1 RTF 获取。 |
| [OMG AB Specification Metadata] | OMG 架构委员会关于本体元数据规范的建议，可访问 http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| [OWL 2] | OWL 2 网络本体语言快速参考指南（第 2 版），W3C 推荐，2012 年 12 月 11 日。可访问 http://www.w3.org/TR/2012/REC-owl2-quick-reference-20121211/。 |
| [RDF 1.1] | RDF 1.1 概念与抽象语法，W3C 最后征求意见稿。最新版本可访问 http://www.w3.org/TR/2013/WD-rdf11-concepts-20130723/ |
| [RDF Concepts] | 资源描述框架（RDF）：概念与抽象语法。Graham Klyne 与 Jeremy J. Carroll 编。W3C 推荐，2004 年 2 月 10 日。最新版本可访问 http://www.w3.org/TR/rdf-concepts/。 |
| [RDF Schema] | RDF 词汇描述语言 1.0：RDF 模式（Schema）。Dan Brickley 与 R.V. Guha 编。W3C 推荐，2004 年 2 月 10 日。最新版本可访问 http://www.w3.org/TR/rdf-schema/。 |
| [SKOS] | SKOS 简单知识组织系统参考，W3C 推荐，2009 年 8 月 18 日。可访问 http://www.w3.org/TR/2009/REC-skos-reference-20090818/。 |
| [UML2] | 统一建模语言™（UML®）。可访问 http://www.uml.org/index.htm |
| [Unicode] | Unicode 标准，第 3 版，Unicode 联盟，Addison-Wesley，2000。ISBN 0-201-61633-5，并不时通过发布新版予以更新。（参见 http://www.unicode.org/unicode/standard/versions/，获取 |

金融行业业务本体：基础，v 1.2　17

===== [原文第 26 页] =====

| 引用 | 描述 |
|---|---|
| | 该标准最新版本以及关于该标准各版本和 Unicode 字符数据库的附加信息。） |
| [UTF-8] | RFC 3629：UTF-8，ISO 10646 的一种转换格式。F. Yergeau。IETF，2003 年 11 月，http://www.ietf.org/rfc/rfc3629.txt |
| [W3C Datatypes in RDF and OWL] | RDF 和 OWL 中的 XML 模式数据类型，W3C 工作组说明，2006 年 3 月 14 日。可访问 http://www.w3.org/TR/2006/NOTE-swbp-xsch-datatypes-20060314/。 |
| [XML Schema Datatypes] | XML 模式第 2 部分：数据类型。W3C 推荐，2000 年 5 月 2 日。最新版本可访问 http://www.w3.org/TR/xmlschema-2/。 |

3.2 非规范性引用文件

下列说明性文件在本正文中或附录的若干部分被引用：

| 引用 | 描述 |
|---|---|
| [DOLCE] | A. Gangemi、N. Guarino、C. Masolo、A. Oltramari、L. Schneider。Sweetening ontologies with DOLCE。载于 EKAW 会议论文集，西班牙 Siguenza，2002。 |
| [ISO Common Logic] | 信息技术——公共逻辑（Common Logic）ISO/IEC 24707:2007 http://www.iso.org/iso/iso_catalogue/catalogue_tc/catalogue_detail.htm?csnumber=39175 |
| [ISO MDR] | 信息技术——元数据注册（MDR）——第 3 部分：注册元模型与基本属性，ISO/IEC 11179-3:2013，可访问 http://www.iso.org/iso/home/store/catalogue_tc/catalogue_detail.htm?csnumber=50340 |
| [Knowledge Representation] | 知识表示：逻辑、哲学与计算基础，Sowa, John F. 著，Brooks/Cole，2000 |
| [Model Theory] | 数理逻辑：模型论导论，Lightstone, A. H. 著，纽约：Plenum Press，1978，H. B. Enderton（编）。 |
| [OMV] | 本体元数据词汇表（Ontology Metadata Vocabulary，OMV）——http://omv2.sourceforge.net/（一项为本体级信息提供元数据的标准） |
| [C S Peirce] | Charles Sanders Peirce 已发表著作的综合书目与索引，附二次研究书目，Ketner, K. L. 等编，Johnson Associates（康涅狄格州 Greenwich）：1977 |
| [W3C Organization Ontology] | W3C 组织本体（Organization Ontology）。可访问：http://www.w3.org/TR/vocab-org/ |
| [Zachman] | Zachman 框架 http://www.zachman.com/ |

3.3 对已采纳 OMG 规范的更改

本规范不更改或替换任何 OMG 规范。但它依赖于本体定义元模型（ODM）1.1 规范中尚未完成的修订，以支持 OWL 2 和 RDF 1.1。

18　金融行业业务本体：基础，v1.2

===== [原文第 27 页] =====

4 术语和定义

就本规范而言，适用下列术语和定义。

内容（Content）

定义：主题材料或元内容（meta-content）。

业务概念模型（Business conceptual model）

定义：一种模型，它表示且仅表示业务主题材料，而不参照任何解决方案或数据模型表示的设计。

业务呈现（Business publication）

定义：以业务用户可理解和可用的形式对主题视图的表示。

示例：文本文档、网页、音频录制、交互式搜索对话框。

业务主题材料（Business subject matter）

定义：定义并描述企业在其运营业务过程中必须处理的人（及其所扮演的角色）、组织和其他事物的种类的主题材料，而无论这些内容如何向组织中的人员呈现（例如以文本文档、网页、音频广播形式）。

示例：业务概念，如：场外衍生品（OTC derivative）、营业日（business day）。

示例：业务概念之间的关系，如：互换交易具有 ISDA 确认书。

示例：约束，如：每份 ISDA 确认书对应且仅对应一笔互换交易。

示例：描述，如：ISDA 是场外衍生品市场参与者中最大的贸易组织。

示例：业务流程（以业务概念定义），如：

若异议方合理地就任何合格信用支持（Eligible Credit Support）转让的价值提出异议，则异议方应不迟于随后当地营业日营业结束时通知对方。

注：业务主题材料主要是关于事物的种类，但也可能包含个体，其作用有三种：（1）作为主题材料中提及的独一无二的事物，如 ISDA、《多德-弗兰克法案》（Dodd-Frank Act）、《欧共体条约》（EC Treaty）；（2）作为通过枚举定义的类型，如某交易业务所维持账户的币种；（3）作为示例。

注：业务主题材料通常按业务司法管辖区域（或类似范畴）限定范围，例如衍生品交易。该业务主题材料是关于衍生品交易这一业务的。

企业的其他责任领域有不同的主题材料。例如，IT 部门的主题材料包括运营业务中事物（包括衍生品交易）的信息模型。财务部门的主题材料包括运营业务中事物的财务模型。

从衍生品交易的角度看，这些信息模型和财务模型（的相关部分）会被视为元内容。

金融行业业务本体：基础，v 1.2　19

===== [原文第 28 页] =====

业务主题材料视图（Business subject matter view）

定义：拟在某业务呈现中展示的业务主题材料的子集。

示例：概念定义；带约束的关系定义。

外延（Extension）

定义：某类事物的成员构成。这不同于其内涵（intension），即该类事物固有的属性。在将某类的内涵应用于某个体集合时，即得到该类对该集合的外延。

外延的（Extensional）

定义：可仅依据外延加以解释的逻辑；忽略不影响外延的含义差异。

类成员的外延定义（Extensional Definition of Class Membership）

定义：通过直接列举那些成员（即通过列举该类的外延）来定义一个类的成员。

内涵（Intension）

定义：某类事物固有的属性。

内涵的（Intensional）

定义：（谓词的）逻辑，无法仅依据其所适用对象的集合加以解释；需要依据含义或理解来解释。

类成员的内涵定义（Intensional Definition of Class Membership）

定义：根据该类成员固有的属性来定义一个类的成员。

元内容（Meta-content）

定义：关于主题材料的信息。

示例：控制信息，如：最后更新日期和作者、外部来源、所有者。

示例：主题材料项与主题材料范围之外内容之间的连接，例如与之相对应并指向实例数据存储位置的数据模型元素。

模型论一致性（Model-Theoretic Conformance）

定义：某模型对其所要建模的事物以及其应如何建模的某种理论遵循的方式。

本体（Ontology）

定义：一种概念化的形式化。就本规范而言，该形式化以 OWL 表达，并以 ODM 作为其渲染手段，而概念化则是业务主题材料的概念化。

操作性本体（Operational Ontology）

定义：拟在某应用内使用的本体。

主题材料（Subject matter）

20　金融行业业务本体：基础，v1.2

===== [原文第 29 页] =====

定义：关于论域中事物的信息；构成口语、书面语或艺术表达或再现基础的基本事实、数据或观念；通常指（尤其指艺术或文学作品的）实质而非形式。

分类体系（Taxonomy）

定义：彼此处于某种分类关系的一组术语。

术语集（Terminology）

定义：概念本体与术语词汇表彼此之间的总体配置。

词汇表（Vocabulary）

定义：一组词，每个词给出一个或多个形式定义，这些定义适用于该词所指称的有意义概念。

金融行业业务本体：基础，v 1.2　21

===== [原文第 30 页] =====

本页有意留白。

22　金融行业业务本体：基础，v1.2
===== [原文第 31 页] =====

5 符号与缩略语

5.1 符号

本规范未引入任何符号。

5.2 缩略语

下列缩略语在本规范全文中使用：

- OWL——网络本体语言（Web Ontology Language）

- ODM——本体定义元模型（Ontology Definition Metamodel）

- RDF——资源描述框架（Resource Definition Framework）

- SME——主题专家（Subject Matter Expert）

- UML——统一建模语言（Unified Modeling Language）

- URI——统一资源标识符（Uniform Resource Identifier）

- URL——统一资源定位符（Uniform Resource Locator）

- XMI——XML 元数据交换（XML Metadata Interchange）

- XML——可扩展标记语言（eXtensible Markup Language）

仅在本规范各附录中使用的附加符号和缩略语在那些附录中给出。

金融行业业务本体：基础，v 1.2　23

===== [原文第 32 页] =====

本页有意留白。

24　金融行业业务本体：基础，v1.2

===== [原文第 33 页] =====

6 补充信息

6.1 如何阅读本规范

6.1.1 读者群体

本规范的读者群体如下：

- 标准制定社群

- 金融行业业务社群

- 监管社群

- 技术架构师

- 语义建模者

每个条款开头都有一句话标明该条款的预期读者。随后该条款的语言即针对该读者群体适当组织。凡未标明“预期读者”之处，该条款的内容均以所有普通读者能够理解为出发点。

6.1.1.1 标准制定社群

该读者群体应能够跟踪并验证本规范为模型内容的产出与维护、以及面向业务的报告和图的产出所作安排的方式。

6.1.1.2 金融行业业务社群

如一致性条款（2）所述，本规范包含面向业务主题专家消费的图和报告的详细制作要求。本规范也包含面向该读者群体的材料，即关于“解读模型内容”的说明性附录。该读者群体无需阅读和理解本规范的其余部分。

6.1.1.3 监管社群

与金融行业业务社群相同。

6.1.1.4 技术架构师

包括但不限于：

- 工具供应商和开发者

- 其他内容提供者/增值内容提供者

- 业务分析师——在现场使用该模型的任何人，无论其是建模者、元数据分析师等；

- 技术管理层

“架构”条款的主体内容即面向这些读者群体和“语义建模者”群体，供其阅读和理解。

6.1.1.5 语义建模者

本规范中的大量材料面向语义建模者，供其阅读和理解。这包括“一致性”条款（2）、“架构”条款（8），以及关于实施和扩展本模型、提议新模型内容的非规范性附录 D。

金融行业业务本体：基础，v 1.2　25

===== [原文第 34 页] =====

语义建模者群体不同于技术群体，尽管有些人可能兼具两者的技能。本规范中面向语义建模读者编写的各条款不要求为理解并执行其内容而接受任何形式技术的培训。这些条款确实要求对语义学和形式逻辑有清晰的理解。技术读者并不必然被期望能够阅读并理解语义建模材料的所有方面。还应注意的是，某些在一个或多个技术环境中有特定含义的术语，对语义建模者群体可能具有不同（或往往只有细微不同）的含义。在语义和技术两类读者都被预期阅读的条款中，我们已注意尽量使用所有适用术语，并对在这两类读者中有多种不同用法的词加以限定。

6.2 致谢

提交本规范的组织如下：

- 企业数据管理协会（Enterprise Data Management Council）

下列公司在内容和架构的开发中提供了重要的专业知识和资源：

- Adaptive Inc.

- 澳新银行（Australia and New Zealand Banking Group）

- AVOX/DTCC

- 美国银行（Bank of America）

- 巴克莱资本（Barclays Capital）

- BBH

- 彭博（Bloomberg）

- Business Semantics

- CIBC

- 花旗集团（Citigroup Inc.）

- 瑞士信贷集团（Credit Suisse Group AG）

- CUSIP

- 联邦国民抵押贷款协会（Fannie Mae，房利美）

- David Frankel Consulting

- FacetApp

- 富达（Fidelity）

- GoldenSource Corporation

- 汇丰控股（HSBC Holdings plc）

- 摩根大通（JPMorgan Chase & Co.）

- 宏利人寿保险公司（The Manufacturers Life Insurance Company）

- 密歇根州立大学（Michigan State University）

- Model Driven Solutions

- Model Systems

- 摩根士丹利（Morgan Stanley）

- MphasiS

26　金融行业业务本体：基础，v1.2

===== [原文第 35 页] =====

- 澳洲国民银行（National Australia Bank）

- No Magic

- Nomos Software

- 诺底亚银行（Nordea Bank）

- 奥克兰大学（Oakland University）

- OntoAge

- OpenFinance

- 普华永道（PricewaterhouseCoopers LLP）

- Revelytix

- Sallie Mae

- SAP

- Semantic Arts

- 道富银行（State Street）

- Sungard

- SWIFT

- Tahoe Blue

- Thematix Partners LLC

- 汤森路透（Thomson Reuters）

- 瑞士联合银行（UBS AG）

- 英属哥伦比亚大学（University of British Columbia）

- 科克大学学院（University College Cork）

- 富国银行（Wells Fargo）

- Wizdom Systems, Inc.

6.3 记法

本文所含各图均为符合 ODM 的 UML 图，换言之，它们遵循 OMG 本体定义元模型（ODM）规范中规定的 RDF 与 OWL 的 UML 档案。这包括所提供各图中使用的 UML 构造型（stereotype）集合和图形记法。

这些图采用的配色方案包括：

- 基本 OWL 类：在当前（本地）本体中定义的类为白色，在被导入（被引用）本体中定义的类为琥珀色

- OWL 限制类及其他类表达式（并、交、补）：绿色

- OWL 对象属性：蓝色

- OWL 数据属性：深灰色

- OWL 数据类型：粉色

- OWL 个体：浅灰色

在本规范（以及它所依赖的各 FIBO 规范）语境中，模块（module）是一组本体的集合，相对 FND 命名空间组织为一个子域，从文件管理角度看则是一个文件夹。

金融行业业务本体：基础，v 1.2　27

===== [原文第 36 页] =====

本规范中的每个模块都包含一个或多个本体。每个模块都有一个“关于”（about）文件，以表格形式提供该模块的元数据。给定模块中的每个主本体都定义为符合 ODM 的 UML 模型，并同时以 OWL 定义（“关于”文件除外，它仅以 RDF/XML 表达）。规范性本体以 ODM XMI（即遵循 ODM 中 RDF 与 OWL 元模型的 XMI）、ODM UML XMI（即遵循 ODM 规范中 RDF 与 OWL 的 UML 档案的 XMI）以及 RDF/XML 序列化的 OWL 2 表达。

用于表示描述逻辑表达式的记法（即类详情表中“父”（Parent）列内包含的本体细节表达式）与《描述逻辑手册》（Description Logic Handbook，[DL Handbook]）中定义的记法一致。表 6-1 概述了其中一些基础内容。请注意，这并非详尽无遗，只包括 FIBO FND 规范中使用的主要模式，尤其是属性限制方面的模式。

表 6-1 描述逻辑表达式记法

| 构造 | 描述 | 记法 |
|---|---|---|
| **布尔连接词与枚举** | | |
| 交集（intersection） | 两个类的交集恰由同时是这两个类实例的那些个体组成。 | C ∩ D |
| 并集（union） | 两个类的并集包含至少属于其中一个类的每个个体。 | C ∪ D |
| 枚举（enumeration） | 枚举通过列举其全部实例来定义一个类。 | oneOf (i₁, i₂, i₃, … iₙ) |
| **属性限制** | | |
| 全称量化（universal quantification） | 全称量化用于描述这样一个类：其所有相关个体都必须是给定类的实例（即 OWL 中的 allValuesFrom）。 | ∀R.C，其中 R 是关系（属性），C 是约束相关个体所有取值的类 |
| 存在量化（existential quantification） | 存在量化用于将一个类定义为经某特定属性与至少一个某类实例相连的所有个体的集合（即 OWL 中的 someValuesFrom）。 | ∃R.C，其中 R 是关系（属性），C 是约束相关个体某些取值的类 |
| 个体值限制（individual value restriction） | 个体值限制用于描述与某一特定个体相关联的个体的类（即 OWL 中的 hasValue）。 | ∀R.I，其中 R 是关系（属性），I 是个体 |
| 精确基数限制（exact cardinality restriction） | 基数（数量）限制通过限制角色填充子集合的基数来定义类（在 OWL 中即关系或属性）。精确基数限制将可能填充子的基数恰好限制为指定的数目。 | = n R（非受限限制）；= n R.C（受限限制，即包括对类或数据值域 DataRange 的限制） |
| 最大基数限制（maximum cardinality restriction） | 最大基数限制将可能填充子的基数至多限制为指定的数目（含）。 | ≤ n R（非受限限制）；≤ n R.C（受限限制） |
| 最小基数限制（minimum cardinality restriction） | 最小基数限制将可能填充子的基数至少限制为指定的数目（含）。 | ≥ n R（非受限限制）；≥ n R.C（受限限制） |
| **类公理** | | |
| 等价类（equivalent classes） | 若两个类恰好包含相同的个体，则认为它们等价。 | C ≡ D |
| 不相交类（disjoint classes） | 不相交意味着属于一个类的成员资格明确排除属于另一个类。 | C ¬ D |

（译注：表中“记法”列末两行的原文记法分别为“≡ C”与“¬ C”，按《描述逻辑手册》惯例，等价与不相交应为二元关系，此处按上下文补全为 C ≡ D 与 C ¬ D 两个类之间的形式。）

28　金融行业业务本体：基础，v1.2

===== [原文第 37 页] =====

在本文各表针对限制的表格表示中，图中所示限制的标识符以圆括号形式附在逻辑表达式之后。这些标识符不属于逻辑的一部分，只是为便于对照而收录。标识符的命名方式为本体的命名空间前缀后接唯一编号。

此外，某些限制是嵌套的，即内嵌（嵌套）限制的内容也以圆括号形式附带。在这些情况下，所有标识符都将附在复杂限制的完整规范之后，同样以圆括号形式给出。还请注意，在含圆括号嵌套元素的复杂限制情形中，用作属性与角色填充子之间分隔符的“点记法”被替换为内嵌的圆括号填充子定义。从描述逻辑角度看，“角色”（role）本质上就是 OWL 中的一个属性，而角色“填充子”（filler）是在给定公理（即某限制或其他逻辑表达式）中为该角色提供取值的那个类或个体。

对于 FIBO 中规定的绝大多数属性限制，这些限制被定义为类成员资格的必要条件而非充分条件。因此，各表默认必要条件，仅在某个限制施加充分条件时才会注明。

6.4 业务模型内容的解读

预期读者：业务主题专家

6.4.1 引言

本模型内容旨在由了解业务实体和法律概念的业务领域专家阅读和理解。它不需要建模理论、技术建模语言、技术开发或数据建模方面的知识。

解读本模型内容需要具备以下知识：

- 集合论

- 逻辑学

- 业务（商业、法律、金融）

6.4.2 模型

6.4.2.1 模型包含什么

本规范所述的模型包含称为“事物”（Thing）的元素、关于这些事物以非结构化信息形式表示的简单属性（Simple Property），以及以一个“事物”与另一个“事物”之间关系形式表示的关系属性（Relationship Property）。事物、简单属性和关系属性都至少具有其所代表术语的定义，外加有关用法、评审历史、术语和定义来源等的附加信息。

6.4.2.2 模型视图

虽然本规范给出的信息传达了全部模型内容，但可以为业务读者创建补充性的图和表，它们不会展示全部信息，而只展示其一个子集。本子条款即参照此类格式和视图，供业务读者理解这些视图所展示的内容。本子条款不包含关于 OWL 或其他建模构造的技术语言，而是为这些概念使用平实的替代性英语术语。

模型内容可以以两种基本形式呈现：以图形式的可视化信息，以及以表形式的文本信息。图可以按不同的详细程度提供，并可用于展示模型各部分之间或之内的不同术语和关系集合。文本信息可以制作为基于网页的表格报告和电子表格。它们应包含术语、定义和同义词等基本信息，某些情况下还会包含关于事物类型或模型中事实所指信息类型的附加信息。业务表格和电子表格

金融行业业务本体：基础，v 1.2　29

===== [原文第 38 页] =====

无需展示关系之间的关系，因为此类信息在表格版式中将难以直观呈现。

图和表应直接反映底层模型存储库中保留的信息。例如，若两个“事物”元素之间存在关系且它们出现在同一张图中，则它们之间的关系应始终出现。

6.4.2.3 业务图

业务图反映模型中任意一组术语，可以在内容各部分之内或之间。它们可以按不同的详细程度呈现。在主题材料评审期间创建的图，通常会比面向更广泛的潜在用户群体演示而创建的图包含更大范围的术语。

6.4.3 解读

本模型传达“事物”和“事实”。事实有两种形式：

- “简单属性”：这是关于某事物的陈述，以某种简单的信息类型来表述，例如文本条目、是/否回答、日期、数字以及文本信息的选择项。

- “关系属性”：这是关于某事物的陈述，以与其他某事物的关系来表述，该其他事物同样被表述为一种“事物”。

此外，还有表示附加集合论概念的关系，特别是逻辑并集、互斥性。

每个“事物”还有一个“父”（Parent）关系，含义为“是一个”（is a），在图中通常表示为向上指的箭头。该关系表明非箭头端的事物是箭头端事物的“一种”。

这些概念在以下各子条款中说明。

6.4.3.1 事物

事物是一种集合论构造。在图中表示为一个带名称的方框。在某些图中，方框内附加的文本条目显示关于该事物的简单属性。

一个事物被定义为按照该类事物所给定的事实（属性）来定义的个体集合。集合成员资格的定义含义是：世界上任何个体，只要所述事实对其为真或适用，即属于该集合。就逻辑理论而言，这些集合是内涵定义的。也可以将一个集合显式地定义为其成员的列表（用逻辑理论的术语说，即外延定义）。

6.4.3.2 继承：父级“是一个”关系

模型中的每个事物都有一个或多个父事物。事物与其父级之间的关系可解释为“是一个”（is a）形式的关系，意思是显示父级关系的那个事物是父级关系中箭头所指事物的“一种”。

该关系形式化地表明：拥有父级的事物继承关于该父级的全部事实。此外，该关系是传递性的，意思是父级的父级关系会传递给子术语。例如，若股票是证券，证券是可转让合同，则股票是可转让合同。

此类关系构成一种形式化的继承结构，称为分类体系（taxonomy）。此意义上的分类体系可以是单一继承（技术模型设计中常见）或多重继承。在 FIBO 模型中为多重继承，意思是事物的类型（如合同的类型）可以按多种方式分类。例如，利率互换既是一种互换，也是一种利率衍生品。

30　金融行业业务本体：基础，v1.2

===== [原文第 39 页] =====

作为多重继承的一个例子，可以说在林奈物种分类体系中，鲸是哺乳动物；同时也可以按栖息地建立一套分类，据此鲸也可以是海洋动物。

从技术角度说明：父级关系在功能上等同于 UML 建模语言中称为“泛化”（Generalization）的关系。

6.4.3.3 简单属性

简单属性是关于某类事物的断言，可以以某种简单的信息类型表述。

据以作出简单属性断言的信息类型有：

- 文本

- 日期

- 数字

- 整数

- 是/否回答

- 文本描述符的选择项

对技术人员而言，这些很容易被等同于所谓的“数据类型”（datatype）。但它们代表的是信息类型而非数据本身。一个特例是可能答案的选择项——它指一个条目列表（见“选择列表”）。

6.4.3.4 关系属性

关系属性被定义为关于某事物的事实，以与另一事物的关系形式表述。

关系属性的形式为“主语—关系—宾语”，其中主语是关系所出发点的事物，宾语是关系所指向的事物。

关于这些关系属性还有一些附加信息，例如它们是否对称、是否传递等。这些对关系属性的细化，其使用和解读超出了本解释性子条款的范围。

6.4.3.5 逻辑并集

逻辑并集表明：任何个体，只要它是构成该并集的任一“事物”类的成员，即为该并集的成员。

面向业务读者呈现逻辑并集的图形方法可以多种多样，但理想的做法是呈现为一个具名的事物类，并以可清晰识别为“并集”（in union）关系的关系，指向构成该并集成员的各事物类。底层模型由一个匿名并集元素和一个具名类组成，并在两者之间断言等价。

关系属性可以像引用其他事物类一样引用并集。

6.4.3.6 互斥集合

由于每个事物都是由其属性（事实）定义的潜在成员集合，如果为一个集合断言的属性与为另一个集合断言的属性互不相关，那么世界上的任何一个事物就可能被定义为多个集合的成员。

金融行业业务本体：基础，v 1.2　31

===== [原文第 40 页] =====

当一个集合的成员资格必然排除另一个集合的成员资格时（即一个集合的定义明确排除另一个集合的成员），应在图上以标注为“互斥”（mutually exclusive）的关系表示。

当事物的类未被标示为互斥（或其父级不属于互斥的事物类）时，论域（世界）中的任何个体都可以同时属于这两个集合。

这在形式上称为“不相交”（disjoint）关系。

6.4.3.7 关系属性的层次结构

关系属性本身也以一种类似于事物类层次结构的方式构成层次结构。它们在更高级的图中以一种与父级关系线样式相似的关系表示。箭头所指的关系属性代表更一般的含义，关系线另一端（下方）的关系属性代表同一含义较窄的定义。

这在形式上称为“子属性”（sub property of）关系。

在许多情况下，关系属性在不改变属性含义的情况下于较窄的上下文中被复用。此类复用在模型中通过使用一种称为“限制”（Restriction）的逻辑断言来实现。面向业务的图应力求以清晰易懂的方式表示这些复用，指出复用了哪个属性以及其用法如何被收窄。

这些含义的收窄常常与分类体系中事物类含义的收窄相伴发生。例如，债券类型是根据（除其他因素外）对“由……发行”（issued by）关系的收窄来分类的（即“债券”含义的收窄或特化），后者的各关系之间以发行方当事人的种类性质相区别。

6.4.3.8 逆关系

这些仅需要在展示关系之间关系的图上显示。

模型中的关系属性都是单向的，因为它们被表述为“主语—动词—宾语”三元组。而在业务领域中，有意义的术语和定义可以在一个事物类与另一个事物类之间的任一方向上存在（例如，银行有客户，而某人在该银行开有账户）。

在理论上，此关系仅适用于被称为“函数性”（functional）关系的关系。对此的解释超出了本子条款的范围。

6.4.3.9 选择列表

某个简单类型的可能条目列表在图中显示为一个方框，内列可能的条目。它们以文本形式显示，通常指简单属性可能的文本取值列表。

应当注意，这些不代表也不应代表“事物”种类的列表——那将被表示为实际事物的分类体系。这是本模型与数据模型的一个重要区别，因为许多数据模型有类似的选择列表（在数据建模领域称为“枚举”），它们可以表示事物的种类或具有这些取值作为属性的事物的分类。

6.4.3.10 事物的选择集合

这是一种类或事物的集合，其成员被显式列出（用理论术语说，即该类的外延定义）。

如上所述的事物的外延集合（也称枚举——这与数据枚举不是一回事）由一个具名的事物类和一组“个体”组成，在每个个体事物与其所属的具名集合之间存在“one of”（……之一）关系。

32　金融行业业务本体：基础，v1.2

===== [原文第 41 页] =====

7 引言

7.1 阅读本标准

技术读者（传统技术和语义技术）请阅读“架构”条款（8）。

业务读者（金融行业参与者、监管者等）请阅读关于解读模型内容的子条款（6.3）以及第 10 章的模型内容本身。

本标准定义的业务内容既拟以面向业务的格式呈现，也拟以完整的技术格式呈现。后者仅供技术和标准读者使用。

本规范定义了标准的内容以及向业务读者呈现这些内容的方式。

7.2 使用场景

预期读者：技术实现者（传统技术和语义技术）；技术管理层

本规范定义的模型拟用作业务概念模型。

该模型预期的用途如下：

- 模型驱动开发

数据库模式的开发

o

消息模式的开发

o

跨业务单元或组织的公共消息传递的开发

o

- 语义技术开发

- 系统和/或数据源的集成

此外，可以在本地扩展该模型以扩大所建模内容的范围，然后再将此类本地扩展用于上述任何使用场景。

7.2.1 模型驱动开发

模型驱动开发（Model Driven Development）是指从（程序的）需求或（数据的）数据语义的高层业务视角出发，自顶向下地开发技术制品。

本规范定义的模型可置于任何模型驱动开发框架之内，作为一个概念模型，并可能在本地以附加概念加以扩展。无论开发对象是数据库、消息还是两者的组合，都是如此。

对所提供模型和元数据的分析，可以使逻辑数据模型的生产实现自动化或部分自动化，或至少在添加键和其他数据库要求之前，为逻辑数据模型的开发提供一个候选起点。

本规范描述和呈现的模型支持类之间的多重继承，而大多数逻辑数据模型会采用单一继承分类体系开发（因为这常是逻辑或物理模型开发的约束条件）。该模型将包含为多重继承分类体系定义的元数据，通过查询这些信息，可以从模型中提取出符合开发要求的合适的单一继承分类体系。

金融行业业务本体：基础，v 1.2　33

===== [原文第 42 页] =====

如果在 UML 工具中使用本模型，用户可以在逻辑数据模型构造与 FIBO 模型内容中与之对应的语义之间建立形式化映射。这简化了技术数据模型制品的确认和验证。

7.2.2 语义技术开发

作为本规范的一部分，模型内容以网络本体语言（OWL）格式提供，该格式是语义技术应用中使用的格式。

然而，语义技术开发者应当注意，那些理应适用于语义技术应用的实际技术约束并未施加于本模型，因为其首要目的是充当业务层面的概念模型。

同样应当注意，在定义业务领域术语的形式含义时，大多数含义是以法律构造、会计构造等为参照“奠基”（grounded）的。这些可能与也可能不与应用中的实例数据相对应。语义技术应用与任何其他应用一样，通常运行于实际数据之上。

因此，为满足业务概念模型的要求而在这份模型中定义的术语，与在语义技术应用中使用的本体所需要的或常见的术语之间存在明显区别。

因此，语义技术开发者需要从模型内容中提取该内容的某个合适且可判定的子集。

本规范不详细说明如何从内容中派生可判定的子集（如 OWL-DL）。必要的转换留待语义技术开发者自行完成。

本模型附带的部分元数据可对此提供帮助。

7.2.3 系统和/或数据源的集成

本概念模型最简单的应用是：在比较不同逻辑或物理数据模型内的术语时，直接将这些术语作为公共参照点。这在例如集成不同系统时很有价值。

许多系统可能没有为其使用的数据元素给出形式化声明的本体，或者数据库模式可能被视为其中术语含义的唯一记录。通常，每当需要集成两个或更多系统时，都会有一项耗时且几乎无休止的“映射”工作：猜测（也许还会记录下）参与集成的各数据库或消息模式中每个术语的含义。

实际上，即使每个数据库和消息模式中元素的预期含义已知，系统与系统之间也不存在简便的一对一映射。这通常是良好设计的结果：设计越多地复用公共数据结构，该设计的效率就越高，但相应地，术语的语义就越不明确。

在一个汇聚来自两个以上系统或数据源的数据元素的集成项目中，需要在一个系统或数据源与另一个之间执行的映射数量，是此类数据源和馈送数量的几何函数。若希望映射工作量只与数据源和馈送的数量成算术关系，就需要有一个单一的术语“枢纽”，可用作各数据模型之间的公共参照点。

虽然这通常可以借助单一数据模型实现，但在实践中，数据模型的种种限制（如在许多但非全部情况下的单一继承分类体系）意味着找不到一个能供所有数据模型和馈送中的全部术语进行交叉参照的模型。作为本规范的一部分呈现的这个模型是一个语义模型，包含有意义概念的完整定义，可供需要集成的任何数据源或馈送中的任何数据元素指称——只要该模型可在本地扩展，以覆盖不属于本现行规范范围的部分。

34　金融行业业务本体：基础，v1.2
===== [原文第 43 页] =====

8 架构

预期读者：技术人员，包括企业和信息架构师、实现者。

本条款概述用于开发基础模块本体的本体架构和建模策略。

- 本体定义元模型（ODM）标准的使用与限制

- 基础模块本体的概念架构及预期用途

- 语义建模技术与记法在业务呈现中的应用与适配

本规范第 10 章收录的技术内容（包括各图）由生成 RDF/XML 序列化 OWL 的同一批模型生成，从而进一步保证了规范本身的正确性和完整性。

8.1 本体定义元模型（ODM）的使用与适配

模型内容以统一建模语言（UML）作为建模工具框架进行开发和维护，但所有模型内容均使用网络本体语言（OWL）的形式构造构建。这通过 OMG 的本体定义元模型（ODM）规范实现。

本体定义元模型（ODM）规范提供了一种用 UML 工具表示 OWL 构造的手段。这通过 UML 的扩展能力（称为“档案”，profile）实现，用于 OWL 和 RDF 模式。ODM UML 档案定义了若干适用于标准 UML 元类的构造型，可用于以一致且有意义的方式表示 OWL 构造。

8.2 本体架构与命名空间

FIBO 的本体架构旨在尽可能促进复用和本体演化。它也旨在促进与其他标准的映射，尤其是与金融行业领域标准的映射，例如 FpML（金融产品标记语言，Financial Products Mark-up Language）（脚注 2：见 http://www.fpml.org/）。金融报告所用标准数不胜数，其中许多复杂冗长，存在重叠和辖区特定语义。为基础术语提供一种非常高层、抽象的概念知识以促进映射的方法，是 FIBO 基础模块的一个重要设计目标。

基础模块中收录的目标（Goal）、目的（Objective）、地址（Address）、国家（Country）等代理概念仅作简略处理，其设计意图就是为映射提供挂接点，例如映射到 OMG 的业务动机模型（Business Motivation Model）、ISO 的国家代码表示标准、美国《出版物 28》（US Publication 28）及其他国家邮政寻址标准等。基础本体的基本构建块如下图 8.1 所示。

如图所示，基础本体划分为若干模块。例如，实用工具（Utilities）模块包括：通用目的的 BusinessTypes.owl 本体、通用的 Relations.owl 本体，以及捕获 FIBO 特定注释的 AnnotationVocabulary.owl 本体。

基础模块最终将依赖：（1）基本术语与本体元数据（图中浅灰色部分）；（2）若干外部模块，表示自然语言、地缘政治实体（例如 ISO 3166 国家代码、区域和行政区划）、邮政寻址（来自美国《出版物 28》等标准），以及定义日期、时间、历法和日程的概念。图中深灰色层给出了这些预期外部资源的一个示例集合。

金融行业业务本体：基础，v 1.2　35

===== [原文第 44 页] =====

在这一初始版本中，基础标准复用了“基本术语与本体元数据”层（图 8.1 中高亮标出）中来自以下来源的元数据定义：

- 都柏林核心元数据术语标准（Dublin Core Metadata Terms Standard）

- W3C 简单知识组织系统（SKOS）

- OMG 架构委员会的规范元数据建议（Specification Metadata Recommendation）

SKOS 和 OMG 规范元数据被显式导入，而都柏林核心未导入，原因在于它是 RDF 词汇表，而只有 OWL 本体才能被形式化导入。

[图：图 8.1 基础本体架构（Foundations Ontology Architecture），图见原文档]

表 8.1 列出了视为 FIBO 之外的前缀和命名空间。

表 8.1 被引用/外部词汇表的前缀与命名空间

| 前缀 | 命名空间 |
|---|---|
| rdf | http://www.w3.org/1999/02/22-rdf-syntax-ns# |
| rdfs | http://www.w3.org/2000/01/rdf-schema# |
| owl | http://www.w3.org/2002/07/owl# |
| xsd | http://www.w3.org/2001/XMLSchema# |
| dct | http://purl.org/dc/terms/ |
| skos | http://www.w3.org/2004/02/skos/core# |
| sm | http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| lcc-lr | http://www.omg.org/spec/LCC/Languages/LanguageRepresentation/ |

36　金融行业业务本体：基础，v1.2

===== [原文第 45 页] =====

| 前缀 | 命名空间 |
|---|---|
| lcc-639-1 | http://www.omg.org/spec/LCC/Languages/ISO639-1-LanguageCodes/ |
| lcc-cr | http://www.omg.org/spec/LCC/Countries/CountryRepresentation/ |
| lcc-3166-1 | http://www.omg.org/spec/LCC/Countries/ISO3166-1-CountryCodes/ |

FIBO 采用的命名空间方法基于 OMG 指南，其构造方式如下：

- 一个标准前缀

http://www.omg.org/spec/

- 族名，EDMC-FIBO

- 规范的缩写：本例中为 FND

- 模块名

- 本体名

请注意，FIBO 中各本体采用的 URI/IRI 策略取“斜杠”而非“井号”方式，以便容纳服务器端应用。尽管在技术上并非必需，本规范确实强制要求使用命名空间前缀。这些前缀以“-”连接下列成分构造：

- 规范族名

fibo

- 规范缩写：

fnd

- 模块名的缩写

- 本体名的缩写

为方便起见，表 8-2 汇总了 FIBO 基础本体对应的命名空间和前缀。它们按模块的字母顺序列出，并非有意展示导入关系。

表 8.2 FIBO 基础模块的前缀与命名空间

| 命名空间前缀 | 命名空间 |
|---|---|
| fibo-fnd-acc-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AboutAccounting/ |
| fibo-fnd-acc-aeq | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AccountingEquity/ |
| fibo-fnd-acc-cur | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |
| fibo-fnd-acc-4217 | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/ISO4217-CurrencyCodes/ |
| fibo-fnd-aap-mod | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/AboutAgentsAndPeople/ |
| fibo-fnd-aap-agt | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |
| fibo-fnd-aap-ppl | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/ |

金融行业业务本体：基础，v 1.2　37

===== [原文第 46 页] =====

| 命名空间前缀 | 命名空间 |
|---|---|
| fibo-fnd-agr-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/AboutAgreements/ |
| fibo-fnd-agr-agr | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |
| fibo-fnd-agr-ctr | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/ |
| fibo-fnd-arr-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/AboutArrangements/ |
| fibo-fnd-arr-arr | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements |
| fibo-fnd-arr-cls | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/ClassificationSchemes/ |
| fibo-fnd-arr-cd | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes |
| fibo-fnd-arr-doc | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents |
| fibo-fnd-arr-id | http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices |
| fibo-fnd-dt-mod | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/AboutDatesAndTimes/ |
| fibo-fnd-dt-bd | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates |
| fibo-fnd-dt-fd | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates |
| fibo-fnd-dt-oc | http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences |
| fibo-fnd-gao-mod | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/AboutGoalsAndObjectives/ |
| fibo-fnd-gao-gl | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/ |
| fibo-fnd-gao-obj | http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Objectives/ |
| fibo-fnd-law-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Law/AboutLaw/ |
| fibo-fnd-law-jur | http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/ |
| fibo-fnd-law-lcap | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |
| fibo-fnd-law-cor | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |

38　金融行业业务本体：基础，v1.2

===== [原文第 47 页] =====

| 命名空间前缀 | 命名空间 |
|---|---|
| fibo-fnd-org-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/AboutOrganizations/ |
| fibo-fnd-org-fm | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |
| fibo-fnd-org-lg | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/LegitimateOrganizations/ |
| fibo-fnd-org-org | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |
| fibo-fnd-oac-mod | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/AboutOwnershipAndControl/ |
| fibo-fnd-oac-ctl | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Control/ |
| fibo-fnd-oac-oac | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/OwnershipAndControl |
| fibo-fnd-oac-own | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/ |
| fibo-fnd-pty-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/AboutParties/ |
| fibo-fnd-pty-pty | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |
| fibo-fnd-pty-rl | http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/ |
| fibo-fnd-plc-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Places/AboutPlaces/ |
| fibo-fnd-plc-adr | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/ |
| fibo-fnd-plc-cty | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/ |
| fibo-fnd-plc-fac | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Facilities |
| fibo-fnd-plc-loc | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/ |
| fibo-fnd-plc-vrt | http://www.omg.org/spec/EDMC-FIBO/FND/Places/VirtualPlaces |
| fibo-fnd-pas-mod | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/AboutProductsAndServices/ |
| fibo-fnd-pas-psch | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/PaymentsAndSchedules/ |
| fibo-fnd-pas-pas | http://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/ProductsAndServices/ |
| fibo-fnd-qt-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/AboutQuantities/ |

金融行业业务本体：基础，v 1.2　39

===== [原文第 48 页] =====

| 命名空间前缀 | 命名空间 |
|---|---|
| fibo-fnd-qt-qtu | http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |
| fibo-fnd-rel-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/AboutRelations/ |
| fibo-fnd-rel-rel | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/ |
| fibo-fnd-utl-mod | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AboutUtilities/ |
| fibo-fnd-utl-alx | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics |
| fibo-fnd-utl-av | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |
| fibo-fnd-utl-bt | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/ |

8.3 基于 FIBO 的报告

8.3.1 面向业务的方法

向领域专家呈现本体有多种方式，本规范意在将其中的两种标准化。

图形化呈现

FIBO 本体（模型）可以多种形式呈现给业务领域专家，以表达不同细节层次和模型不同侧面的视图，以助理解。面向业务的图的关键要求包括：限制或消除技术细节（同时在底层模型中保留），并在可能的程度上隐藏：

- 图上的构造型名称，尽管在表达某条线或某个方框的含义较为重要时，可以使用英文标签和图标；

- 属性端点上的技术标记，例如可见性，以及（可选的）名称；

- 表示类和关联类的方框中的空分区；以及

- 对象、数据或注释属性的关联类表示中的类。

这并不排除纳入表示集合论、一阶逻辑等基本概念所需的绘图元素，理解本体需要这些概念。有关绘图风格的其他要求将随本规范获得更广泛采用而陆续推出。

图 8.2 给出了一个展示简化 OWL 图的示例。

40　金融行业业务本体：基础，v1.2

===== [原文第 49 页] =====

[图：图 8.2 面向业务的 FIBO 图示例（Example Business-Facing FIBO Diagram，内容为法律能力及其相关类的类图），图见原文档]

面向主题专家的表示策略还可包括用颜色突出某些线条，并在英文标注之外，例如对象属性用蓝线、数据属性用绿线（若未在类方框内以属性样式展示）、不相交用红色虚线依赖等。

表格或文本呈现

除通过图呈现之外，还需要为业务领域专家提供更接近电子表格的视图，展示术语、关系、形式定义和其他注释，特别是用于评审、理解和使用。

报告中应提供两个层次的细节。即“基本”视图（术语、定义和同义词），以及扩展视图（给出图中所示大部分或全部相同信息）。扩展视图应包括每个事物和每个事实（关系属性和简单属性）的行条目，以及建模的集合论构造和关系（并集、父术语等）。这些表中无需展示关系之间的关系，例如子属性层次或属性逆关系。

这些构造应以英文名称表示，词间含空格而非驼峰式；与 OWL 语言等价物实质不同的名称包括：子类关系用“Is A”（是一个）、数据类型用“Type”（类型）、不用 rdfType 而用“type of”（类型为）、数据属性用“Simple Property”（简单属性）、对象属性用“Relationship Property”（关系属性）、不相交关系用“mutually exclusive”（互斥）。这些名称为美式英语，在报告中可替换为其他自然语言中定义等价的标签，还可补充可能需要增加的附加术语，以支持 FIBO 金融产品特定本体所需的并行、协同开发过程。

金融行业业务本体：基础，v 1.2　41
===== [原文第 50 页] =====

本页有意留白。

42　金融行业业务本体：基础，v1.2

===== [原文第 51 页] =====

9 补充元数据

9.1 引言

如第 8 章所述，FIBO 基础模块及依赖它的各规范复用现有的元数据标准，包括：

- 都柏林核心元数据术语标准（Dublin Core Metadata Terms Standard）

- W3C 简单知识组织系统（SKOS）

- OMG 架构委员会的规范元数据建议（Specification Metadata Recommendation）

这些元数据定义并非 RDF 模式或 OWL 的固有元素，尽管本标准尤其大量使用了 rdfs:label。本规范的这一条款描述全标准范围内使用的元数据，并在适当之处举例说明以资澄清。

9.2 族与规范元数据

基础规范有一组公共元数据，在本子条款中规定，并记录在“关于”本体子条款所述的规范及版本“关于”（About）本体中。无论“关于”本体是以 RDF/XML OWL 序列化，还是应用了 RDF 与 OWL 的 ODM 档案的 UML/XMI，抑或以 ODM XMI 表达，均包含此信息。

元数据术语缩写 IRI 中的“sm”命名空间前缀指规范元数据（Specification Metadata）本体，如表 8.1 所述。

表 9.1 FIBO 基础规范族元数据

| 元数据术语 | 取值 |
|---|---|
| sm:familyTitle | 金融行业业务本体（Financial Industry Business Ontology，FIBO） |
| sm:familyAbbreviation | FIBO |
| sm:familyURL | http://www.omg.org/spec/EDMC-FIBO/ |
| sm:familyAbstract | 构成金融行业业务本体（FIBO）的内容，是对金融行业术语所代表概念的可依形式逻辑解释的文档说明，这些术语取自合同、产品/服务规格以及治理与监管合规文件等官方金融组织文件中的用法。 |
| sm:technologyArea | 形式语义（formal semantics） |
| sm:topicArea | 金融（finance） |
| sm:keyword | 金融行业业务本体（Financial Industry Business Ontology）、FIBO、本体（ontology）、词汇表（vocabulary） |

金融行业业务本体：基础，v 1.2　43

===== [原文第 52 页] =====

表 9.2 FIBO 基础规范元数据

| 元数据术语 | 取值 |
|---|---|
| sm:specificationTitle | 金融行业业务本体（FIBO）基础规范（Financial Industry Business Ontology (FIBO) Foundations Specification） |
| sm:specificationAbbreviation | FIBO-FND |
| sm:specificationURL | http://www.omg.org/spec/EDMC-FIBO/FND/ |
| sm:specificationAbstract | FIBO 基础模块是一组业务概念，旨在为其他 FIBO 规范中给出的金融行业术语语义提供支持。FIBO 基础模型定义并非金融服务行业独有的概念。由此，其他 FIBO 规范中的金融行业术语可通过扩展派生。其中还包括可供那些规范中事物的属性指称的术语。因此，FIBO 基础模块包括若干关于法律、合同和组织等概念的基本术语。 |
| sm:dependsOn | http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| sm:keyword | 基础词汇表（Foundational vocabulary） |

表 9.3 FIBO 基础规范版本元数据

| 元数据术语 | 取值 |
|---|---|
| sm:thisVersion | 1.2 |
| sm:publicationDate | 2017-02-20T18:00:00 |
| sm:specificationVersionURL | http://www.omg.org/spec/EDMC-FIBO/FND/1.2/ |
| sm:specificationVersionStatus | 正式规范（Formal Specification） |
| skos:historyNote | 本版 FIBO FND 规范纳入了 FIBO FND 修订任务组（RTF）1.2 报告（RFC，2017 年 3 月提交于弗吉尼亚州雷斯顿会议）所规定的修改，主要处理特定领域下游 FIBO 本体在实施和开发过程中出现的问题。对 FIBO 基础模块的修订按 OMG 标准的政策与程序管理，意在尽可能保持各本体的向后兼容性。基础模块 ODM/OWL 本体的 RDF/XML 序列化 OWL 已用 Protégé 5（http://protege.stanford.edu/）、HermiT 1.3.8（http://www.hermit-reasoner.com/）和 Pellet 2.2（http://clarkparsia.com/pellet/）检查过语法错误和逻辑一致性。 |
| sm:addressForComments | http://www.omg.org/issues/ |

44　金融行业业务本体：基础，v1.2

===== [原文第 53 页] =====

9.3 模块元数据

每个模块都有该模块特有的元数据，见下文第 10 章。此外，每个本体都会包含整理元数据（curation metadata）。对软件（包括 OWL 本体、UML 模型、ODM XMI）显式采用 MIT 许可证（脚注 3：见 http://opensource.org/licenses/mit-license.php），意在向本体用户保证：这些本体可自由获取，使用时须署名，且不提供任何担保。此模块元数据记录在“关于”本体子条款所述的模块“关于”本体中。

9.4 本体级元数据

每个基础本体都有一组整理与权利元数据，在本子条款中一次性规定，而无需在每个本体重复。无论该本体是以 RDF/XML OWL 序列化，还是应用了 RDF 与 OWL 的 ODM 档案的 UML/XMI，抑或以 ODM XMI 表达，均包含此信息。

表 9.4 FIBO 基础规范整理与权利元数据

| 元数据术语 | 取值 |
|---|---|
| sm:copyright | Copyright (c) 2013-2017 EDM Council, Inc.；Copyright (c) 2013-2017 Object Management Group, Inc. |
| dct:license | http://www.omg.org/techprocess/ab/SpecificationMetadata/MITLicense |
| sm:responsibleTaskForce | http://fdtf.omg.org/ |

金融行业业务本体：基础，v 1.2　45

===== [原文第 54 页] =====

最后，每个本体都会使用 OMG 规范元数据本体包含本体特定的元数据。这些细节随第 10 章中的各个本体一并提供。

9.5 “关于”（About）文件

每份 FIBO 规范都附带一组文件，其中包含 FIBO 族、单份 FIBO 规范以及各模块规范的元数据。这样，FIBO 规范各元素的元数据就无需在每个本体中重复。这些文件统称“关于文件”（About files）。

关于文件包括：

- 关于 EDMC-FIBO 族

- 关于该规范

- 关于规范版本

- 关于每个模块

9.5.1 EDM Council FIBO 族关于文件

该文件随每份 FIBO 规范一并提供。其文件名为 AboutTheEDMC-FIBOFamily.rdf，包含子条款 9.2 所述的族级元数据。

9.5.2 规范关于文件

该文件对每份 FIBO 规范唯一，按规范的 3 或 4 字母缩写命名，例如（基础模块）AboutFND.rdf。

该文件包含子条款 9.2 所述的规范级元数据。

9.5.3 规范版本关于文件

该文件对每份 FIBO 规范唯一，按规范的 3 或 4 字母缩写及其版本命名，例如（基础模块）AboutFND-1.0.rdf。

该文件包含子条款 9.2 所述的规范版本元数据。

9.5.4 模块关于文件

该文件对每个 FIBO 模块唯一，按模块全名命名，例如（基础模块）：AboutAgreements.rdf。

该文件包含子条款 9.3 所述的模块级元数据。

9.6 本体实体级元数据

本子条款描述应用于各本体中每个具名概念（类和属性）的元数据。

9.6.1 定义、注释与标签

表 9.5 定义、标注与注释

| 术语 | 要求（术语类型） | 注释 | 用法说明 |
|---|---|---|---|
| 定义（Definition） | 定义 | skos:definition | 术语的主形式定义。必须始终存在。 |

（译注：原表设有“术语类型”（Term Type）列，其在提取稿中与“要求”（Requirement）列取值相同（定义/注释/标签），故此处合并为一列。）

46　金融行业业务本体：基础，v1.2

===== [原文第 55 页] =====

| 术语 | 要求（术语类型） | 注释 | 用法说明 |
|---|---|---|---|
| 变更历史（Change history） | 注释 | skos:changeNote | 指示某事物为何被修改的注释。 |
| 一般注释、编辑评论（General note, editorial comment） | 注释 | skos:editorialNote | “进一步说明”（Further Notes）叙述的主体以此方式表达。 |
| 示例（Examples） | 注释 | skos:example | 示例。 |
| 解释性注释（Explanatory note） | 注释 | fibo-utl-av:explanatoryNote | 提供关于概念的附加解释的注释。 |
| 历史注释（Historical note） | 注释 | skos:historyNote | 关于概念历史的注释。 |
| 注释（Note） | 注释 | skos:note | 在无合适的具体注释注释可用时使用。 |
| 范围注释（Scope note） | 注释 | skos:scopeNote | 关于术语或概念范围的澄清信息。 |
| 用法注释（Usage note） | 注释 | fibo-utl-av:usageNote | 用于提示某特定概念拟如何使用。 |
| 首选标签（Preferred Label） | 标签 | skos:prefLabel | 若概念有首选标签，则替代 rdfs:label。 |
| 备选标签（Alternate Label） | 标签 | skos:altLabel | prefLabel 之外的附加备选标签。表示备选含义时应使用它而非 rdfs:label。 |

9.6.2 同义术语

同义词是业务领域视图所需的本体报告与评审的基础，在最基本的层面上，报告可能只需概念、标签、文本形式的正式定义以及任何同义词。

从根本上说，一个本体及由其派生的任何扩展，对给定概念应只包含单一的定义元素，同义词用 fibo-utl-av:synonym 注释属性捕获。在给定本体之内，使用含义相同的多个独立类，并配合 OWL 的类等价构造（equivalentClass），不被视为最佳实践。然而，在对齐或映射本体时（即相同概念存在于不同命名空间的情形），这种做法可能是必要的。

fibo-utl-av:abbreviation 可视情况用于指定与概念相关的缩写和首字母缩略词。

9.6.3 溯源与交叉引用注释

在 FIBO 本体中，只要可能，都会尽力为术语及其定义的来源提供参照，包括这些定义为 FIBO 用途而改写的情形。虽然这对基础模块不太重要，但任何包含来自特定标准（如 FpML、ISO 20022、任何监管出版物等）术语的 FIBO 本体，都应将该标准注明为给定概念或其定义的来源。

FIBO 注释词汇表（AnnotationVocabulary）中提供了四个注释属性，以便于为本标准中规定的术语和定义编写溯源文档。它们是：

- fibo-fnd-utl-av:adaptedFrom——用于 skos:definition 中的文本改编自某术语定义的情形，该术语定义在该属性的值域中给出（值域可以是字符串、URI 或 BibliographicCitation）。请注意，这一初始版本的基础模块并未推荐特定的引用标准。有若干本体可考虑用于此目的，

金融行业业务本体：基础，v 1.2　47

===== [原文第 56 页] =====

  而 OMG 规范元数据提供了一个名为 BibliographicCitation 的类，可用作此注释的值域，并可映射到给定应用、组织或存储库所偏好的引用定义。

- fibo-fnd-utl-av:definitionOrigin——用于 skos:definition 中的文本是某术语定义的直接副本的情形，该术语定义在该属性的值域中给出（值域可以是字符串、URI 或 BibliographicCitation）。

- fibo-fnd-utl-av:termOrigin——提供记录术语来源的手段，来源可以是某标准、某其他文档或某组织。该属性的值域是术语所源自的文档和/或组织（值域可以是字符串、URI 或 BibliographicCitation）。

- fibo-fnd-utl-av:nameOrigin——提供记录原始术语名称的手段，该名称见于通过注释 fibo-utl-av:termOrigin 引用的标准、其他文档或组织中。

9.6.4 变更管理注释

除了在规范层级为给定 FIBO 本体提供的版本信息外，在概念层级还可以附加适用于变更管理目的的注释。这些注释可包括：

- skos:changeNote

- fibo-fnd-utl-av:modifiedBy——标识负责该变更的人员和/或组织

- fibo-fnd-utl-av:modifiedOn——标识变更的日期和时间

48　金融行业业务本体：基础，v1.2
