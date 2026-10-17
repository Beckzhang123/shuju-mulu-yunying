# FIBO Foundations 基础规范（中文全译）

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
===== [原文第 125 页] =====

### 10.8 模块：组织（Organizations）

表 10.49 组织模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Organizations |
| sm:moduleAbbreviation | FIBO-FND-ORG |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干定义组织、组织的特征以及不同组织类型的本体。其中包括正式组织与非正式组织、合法组织与非法组织等等。这些概念有意保持欠规范化（underspecified），以便于映射到具体的组织本体，例如正在制定中的 W3C 组织本体和正式组织本体、从 BMM 或 BPMN 视角看的组织、从记录管理（RMS）视角看的组织等。 |

#### 10.8.1 本体：组织（Organizations）

该本体定义组织及相关术语的高层概念，供其他 FIBO 本体元素使用。该本体有意保持欠规范化，以便于映射到具体的组织本体，例如正在制定中的 W3C 组织本体、从 BMM 或 BPMN 视角看的组织、从记录管理（RMS）视角看的组织等。

金融行业业务本体：基础，v1.2　117

===== [原文第 126 页] =====

[图：图 10.43 —— 组织概念，图见原文档]

表 10.50 组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Organizations Ontology |
| sm:fileAbbreviation | fibo-fnd-org-org |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/Organizations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/ |

表 10.51 组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Organization（组织） | 定义：一个由人组成的社会单位，经过系统化的结构设计和管理，以持续满足某种需要或追求集体目标。示例：可以是企业实体或政府、国际组织或非营利组织。定义来源：http://www.BusinessDictionary.com/ | 父类：AutonomousAgent |

118　金融行业业务本体：基础，v1.2

===== [原文第 127 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Organization（组织，续） | | 属性限制：∀ hasMember.AutonomousAgent（fibo-fnd-org-org-01）；属性限制：∀ hasPart.Organization（fibo-fnd-org-org-02）；属性限制：∃ has.Goal（fibo-fnd-org-org-03）；属性限制：≥ 0 hasAddress.PhysicalAddress（fibo-fnd-org-org-04） |

#### 10.8.2 本体：正式组织（Formal Organizations）

该本体定义正式组织的高层概念，供其他 FIBO 本体元素使用。该本体有意保持欠规范化，以便于映射到其他正式组织本体，例如正在制定中的 W3C 正式组织本体，或为特定业务与金融服务标准定义的其他本体。本本体中的概念扩展组织本体中的概念。

[图：图 10.44 —— 正式组织概念，图见原文档]

表 10.52 正式组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Formal Organizations Ontology |

金融行业业务本体：基础，v1.2　119

===== [原文第 128 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:fileAbbreviation | fibo-fnd-org-fm |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Organizations/FormalOrganizations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/ |

表 10.53 正式组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FormalOrganization（正式组织） | 定义：在某个法律司法管辖区得到承认、并具有相应权利和责任的组织。示例：例子包括公司、慈善机构、政府或教会。改编自：W3C Organization Ontology | 父类：Organization；类公理：¬ InformalOrganization；属性限制：∀ isDomiciledIn.GeopoliticalEntity（fibo-fnd-org-fm-02） |
| Group（群体） | 定义：自主实体的一个集合 | 父类：Collection；属性限制：∀ hasMember.AutonomousAgent（fibo-fnd-org-fm-01） |
| InformalOrganization（非正式组织） | 定义：未以某种方式正式设立的组织 | 父类：Organization |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isDomiciledIn（住所位于） | 定义：标识个人或组织的永久住所或主营业所。解释性注释：注意居住地（residence）不同于住所（domicile），因为个人或组织可以有许多临时居住地，但只能有一个法律住所。正式组织的住所是维持该营业机构的地址（位置），或是行使该组织治理权力之地。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012.；改编自：http://thelawdictionary.org/domicile/ | 定义域：AutonomousAgent |

120　金融行业业务本体：基础，v1.2

===== [原文第 129 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isDomiciledIn（住所位于，续） | | 值域：GeopoliticalEntity |

#### 10.8.3 本体：合法组织（Legitimate Organizations）

该本体定义合法组织与非法组织的概念，供其他 FIBO 本体元素使用。提供这些区分是为了便于对与洗钱相关的概念建模。其中定义了俱乐部等合法组织。这些概念连同正式组织与非正式组织之分，共同构成可能扮演特定角色（如持有股份、控制公司资产等）的各类组织的全域。

[图：图 10.45 —— 合法与非法组织概念，图见原文档]

表 10.54 合法组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legitimate Organizations Ontology |
| sm:fileAbbreviation | fibo-fnd-org-lg |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/LegitimateOrganizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Organizations/LegitimateOrganizations/ |

金融行业业务本体：基础，v1.2　121

===== [原文第 130 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

表 10.55 合法与非法组织明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Club（俱乐部） | 定义：为在其成员之间追求某种共同兴趣而组成的非正式组织 | 父类：LegitimateOrganization |
| CrimeSyndicate（犯罪集团） | 定义：为从事有组织犯罪活动之目的而组成的非正式团体 | 父类：IllegalOrganization |
| IllegalCartel（非法卡特尔） | 定义：为以某种方式操纵市场（例如串通定价）而聚集在一起的一批公司 | 父类：IllegalOrganization；属性限制：∀ hasMember.FormalOrganization（fibo-fnd-org-lg-01） |
| IllegalOrganization（非法组织） | 定义：一类专门为从事非法行为而设立、或已演变为如此的组织。解释性注释：这与是否实施非法行为无关。我们可以收窄非法组织的定义——即专门为从事非法行为而设立、或已演变为如此的组织。这涉及该组织的目的、控制该实体的各实体的目的，以及该实体可能实施的行为。（定义采纳自上述注释，为清晰起见将 Illicit 改为 Illegal。）典型情况下，洗钱实体可能实施（将会实施）合法行为，且明确为此而设立，但同时也会实施非法行为。"非法"的界定完全以法律为准，而与道德无关。 | 父类：Organization；类公理：¬ LegitimateOrganization |
| LegitimateOrganization（合法组织） | 定义：为服务于某种合法目的而存在的组织 | 父类：Organization；类公理：¬ IllegalOrganization |

122　金融行业业务本体：基础，v1.2

===== [原文第 131 页] =====

### 10.9 模块：协议（Agreements）

表 10.56 协议模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Agreements |
| sm:moduleAbbreviation | FIBO-FND-AGR |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含描述参与方之间的协议以及将这些协议形式化的合同的本体。其内容涵盖书面合同和口头合同，包括可从一方转让给另一方的合同。后者构成金融证券合同的基础。合同本体还描述合同的基本属性，如合同条款、合同当事方等，其中许多构成更专门的金融行业概念（如利息支付条款、债券发行方等）的基础。 |

#### 10.9.1 本体：协议（Agreements）

该本体定义协议的概念，供其他本体元素使用。此处定义的协议是参与方之间实际达成的协议，本本体旨在与合同本体配合参照，后者定义将这些协议形式化的实际合同。在 FIBO 各本体中，协议与合同这两个概念有意保持区分，即二者均不打算被视为对方的子类型。

金融行业业务本体：基础，v1.2　123

===== [原文第 132 页] =====

[图：图 10.46 —— 协议概念，图见原文档]

表 10.57 协议本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Agreements Ontology |
| sm:fileAbbreviation | fibo-fnd-agr-agr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Agreements/Agreements/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/ |

124　金融行业业务本体：基础，v1.2

===== [原文第 133 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |

表 10.58 协议明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Agreement（协议） | 定义：两个或两个以上具有法律行为能力的当事方之间经协商达成且通常可依法强制执行的一致理解。解释性注释：尽管具有约束力的合同可以（而且常常）由协议产生，但协议通常记载经协商和解的相互让步，而合同则规定可接受的最低履约标准。解释性注释：协议提供界定各指名当事方之间具有法律约束力的合同之条款与条件的语言，通常进而形成合同。解释性注释：协议可以以合同或其他正式文书的形式形式化，也可以不形式化。无论哪种情形，协议都是可被称为各当事方之间的协议者，而合同则被表述为界定（且通常排他性地界定）两方之间协议者。定义来源：http://www.businessdictionary.com/definition/agreement.html | 属性限制：∃ confers.Commitment（fibo-fnd-agr-agr-02）；属性限制：= 2 hasPartyInRole.PartyInRole（fibo-fnd-agr-agr-04） |
| Commitment（承诺） | 定义：一种法律构造，表示某当事方以某种方式行事或不行事的许诺。编辑注释：某当事方行事或不行事的许诺在该当事方方面产生一项义务，并且在该承诺是向某一其他当事方做出的情形下，通常还导致该其他当事方方面存在某种相应权利。因此，义务与权利被视为该承诺（Commitment）概念的两个互逆方面。 | |
| CommitmentAtLarge（不特定承诺） | 定义：某当事方在不直接牵涉该承诺潜在受益人的情况下做出的承诺。范围注释：构成可转让证券的基础，包括可转让合同以及可能的其他协议类型，如软件许可。 | 父类：UnilateralCommitment |
| IndividualUnilateralCommitment（特定对象单方承诺） | 定义：某当事方向另一特定当事方单方面做出的承诺 | 父类：UnilateralCommitment |

金融行业业务本体：基础，v1.2　125

===== [原文第 134 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| MutualAgreement（相互协议） | 定义：两个或两个以上特定指名当事方之间的协议。任何一方的权利和义务未经事先同意不得转让给另一方。范围注释：这可能是也可能不是合同性协议——它还构成 REA 交易模型的基础，后者可能涉及也可能不涉及合同性协议，因为 REA 也用于刻画单个组织内部的交易。 | 父类：Agreement；属性限制：∃ confers.MutualCommitment（fibo-fnd-agr-agr-05） |
| MutualCommitment（相互承诺） | 定义：两个或两个以上当事方之间的承诺 | 父类：Commitment |
| UnilateralCommitment（单方承诺） | 定义：由一方做出的、不指明该承诺所指向对象的承诺 | 父类：Commitment |

#### 10.9.2 本体：合同（Contracts）

该本体定义与合同相关的概念，供其他 FIBO 本体元素使用。这些概念包括作为参与方之间协议之具体证据的书面合同，以及口头合同。合同进一步细分为双边合同和可转让合同，后者是大多数金融工具的基础。本本体还定义合同的属性，特别是合同条款和合同当事方。这些概念均构成金融服务行业中诸多概念的基础，例如利息支付条款是一种合同条款集，证券持有人是一种合同对手方。

126　金融行业业务本体：基础，v1.2
===== [原文第 135 页] =====

[图] 原文第 135 页为整页插图（图题：图 10.47 —— 合同基本概念），图见原文档

金融行业业务本体：基础，v1.2　127

===== [原文第 136 页] =====

[图：图 10.48 —— 合同当事方，图见原文档]

[图：图 10.49 —— 合同类型，图见原文档]

128　金融行业业务本体：基础，v1.2

===== [原文第 137 页] =====

[图：图 10.50 —— 合同承诺，图见原文档]

[图：图 10.51 —— 已弃用的合同条款与要素，图见原文档]

金融行业业务本体：基础，v1.2　129

===== [原文第 138 页] =====

表 10.59 合同本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Contracts Ontology |
| sm:fileAbbreviation | fibo-fnd-agr-ctr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/201760201/Agreements/Contracts/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/ |

表 10.60 合同明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ConditionsPrecedent（先决条件） | 定义：某项义务的先决条件。这些条件会改变该义务在另行表述状态下的内容。 | 父类：ContractualElement |
| Contract（合同） | 定义：两个或两个以上有行为能力当事方之间自愿、经审慎作出且具有法律约束力的协议。解释性注释：合同通常为书面形式，但也可以是口头的或默示的，且一般涉及雇佣、买卖或租赁。定义来源：http://www.businessdictionary.com/definition/contract.html | 父类：Agreement；属性限制：≥ 2 hasContractParty.ContractParty（fibo-fnd-agr-ctr-02）；属性限制：= 1 isAssignable.yesOrNo（fibo-fnd-agr-ctr-04）；属性限制：= 1 hasEffectiveDate.Date（fibo-fnd-agr-ctr-03）；属性限制：∃ hasContractualElement.ContractualElement（fibo-fnd-agr-ctr-12） |
| ContractCounterparty（合同对手方） | 定义：在合同将其中任一方标识为主事方的情况下，该合同的另一方。解释性注释：若合同未将任何一方标识为主事方，则全部当事方均仅被标识为合同当事方。也就是说，此处定义的对手方概念专门与主事方（principal）相对；"对手方"一词另有其他用法。 | 父类：ContractParty |

130　金融行业业务本体：基础，v1.2

===== [原文第 139 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractDocument（合同文档） | 定义：载明某书面合同正式条款与条件的书面文档，无论其为纸质或电子形式。范围注释：此处的"书面"并不一定指纸质文档，还包括合同以电子方式表达的情形，无论是正式文档的电子表示（如 PDF 形式），还是电子消息，在后一情形下，该消息须被明确赋予正式合同效力，例如由当事方之间的单独覆盖性协议予以表明。 | 父类：LegalDocument |
| ContractOriginator（合同发起方） | 定义：发起合同并在该合同中担任主事方的当事方，不论所有人或对手方为何 | 父类：ContractPrincipal |
| ContractParty（合同当事方） | 定义：合同的一方，即具有订约能力、作为合同签署方的个人或组织，并授予或让渡合同中界定的某些权利和义务 | 父类：PartyInRole |
| ContractPrincipal（合同主事方） | 定义：在合同将某一方区分为主事方的情况下，被标识为该合同主事方或第一当事方的一方。解释性注释：在法律上，主事方（principal）是在某项责任或义务中承担主要责任的一方，与背书人、保证人或担保人相对。定义来源：http://www.businessdictionary.com/definition/principal.html | 父类：ContractParty |
| ContractTermsSet（合同条款集，已弃用） | 定义：合同授予或订立时确定缔约各方权利与义务的条款与条件。范围注释：其中包括各类合同共有的通用条件，如构成协议或合同组成部分的一般与特别安排、规定、要求、规则、规范和标准，以及特定合同特有的特 | 父类：ContractualElement、Commitment；属性限制：∀ hasPart.ContractTermsSet（fibo-fnd-agr-ctr-01） |
| ContractThirdParty（合同第三方） | 定义：可能间接参与某项安排、合同、交易、诉讼或事务，但并非其主事方的人。定义来源：http://www.businessdictionary.com/definition/third-party.html | 父类：PartyInRole |
| ContractualCommitment（合同承诺） | 定义：界定缔约各方所作承诺的条款与条件，例如合同授予或订立时的权利与义务。范围注释：其中包括各类合同共有的通用条件，如构成协议或合同组成部分的一般与特别安排、规定、要求、规则、规范和标准，以及特 | 父类：Commitment、ContractualElement；属性限制：∀ hasPart.ContractualElement（fibo-fnd-agr-ctr-11） |

金融行业业务本体：基础，v1.2　131

===== [原文第 140 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractualCommitment（合同承诺，续） | 殊条件（如合同变更条件、支付条件、价格变动条款、违约金）。改编自：http://www.businessdictionary.com/definition/conditions-of-contract.html | （同上） |
| ContractualDefinition（合同定义） | 定义：在合同或其他法律文书中界定某事物的合同要素 | 父类：ContractualElement |
| ContractualElement（合同要素） | 定义：构成协议或合同之组成部分的一般与特别安排、规定、要求、规则、规范和标准。改编自：http://www.businessdictionary.com/definition/terms-and-conditions.html | |
| MutualContractualAgreement（相互合同协议，双边合同） | 定义：两个或两个以上特定指名当事方之间的合同；任何一方的权利和义务未经事先书面许可或变更合同本身，不得转让给另一方 | 父类：MutualAgreement、Contract；属性限制：≥ 2 hasContractParty.ContractParty（fibo-fnd-agr-ctr-05）；类公理：¬ UnilateralContract |
| NonBindingTerms（非约束性条款） | 定义：对发行方或持有人不具有法律约束力的合同承诺 | 父类：ContractualCommitment |
| NonBindingTermsSet（非约束性条款集，已弃用） | 定义：对发行方或持有人不具有法律约束力的条款 | 父类：ContractTermsSet |
| PromissoryNote（本票） | 定义：本票是由一方（出票人或承诺人）向另一方（收款人或被承诺人）作出的书面、经签署、无条件的无担保承诺，承诺出票人在见票时或在固定或可确定的日期支付指定款项。解释性注释：本票（如银行券或货币券）是可流通票据。定义来源：http://www.businessdictionary.com/definition/promissory-note.html | 父类：UnilateralContract、WrittenContract |
| TransferableContract（可转让合同） | 定义：一方（持有人）的权利和义务可转让给另一方的合同，受让方由此就该合同的另一方承担同样的权利和义务。解释性注释：注意，转让合同一方所有权的能力与可转让性（assignability）概念是有区别的。前一情形下合同可以自由交易；后一情形下，发生的是向第三方进行的某种法律上的权利转移，而（通常为双边的）合同的签署人并不改变。定义来源：http://www.edmcouncil.org/ | 类公理：≡ (WrittenContract ∪ (∃ confers.CommitmentAtLarge) ∪ (∃ hasCounterparty.TransferableContractHolder) ∪ (∃ hasPrincipal.ContractOriginator))（fibo-fnd-agr-ctr-13、fibo-fnd-agr-ctr-06、fibo-fnd-agr-ctr-07、fibo-fnd-agr-ctr-08） |
| TransferableContractHolder（可转让合同持有人） | 定义：持有可转让合同并在持有期间享有该合同所定权益的当事方 | 父类：ContractCounterparty |

132　金融行业业务本体：基础，v1.2

===== [原文第 141 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| UnilateralContract（单方合同） | 定义：仅一方作出明示承诺、或未经事先取得对方对等协议即承担某项履行的合同。解释性注释：在单方（单侧）合同中，一方（称为要约人，offeror）作出承诺，以换取另一方（称为受要约人，offeree）的某种行为（或不作为）。若受要约人依要约人的承诺行事，要约人即有法律义务履行合同，但受要约人不能被强制行事（或不行事），因为未曾向要约人作出任何回报承诺。受要约人履行之后，仅存在一项可强制执行的承诺，即要约人的承诺。单方合同不同于双方相互交换承诺的双边合同（Bilateral Contract）。双边合同常用于商业交易；货物买卖即是一种双边合同。定义来源：http://legal-dictionary.thefreedictionary.com/Unilateral+contract | 父类：Contract；属性限制：∀ confers.UnilateralCommitment（fibo-fnd-agr-ctr-09） |
| VerbalContract（口头合同） | 定义：因某种口头交流而存在的合同 | 父类：Contract；类公理：¬ WrittenContract |
| WrittenContract（书面合同） | 定义：由合同各方书面签署的正式合同 | 父类：Contract；属性限制：∃ isEvidencedBy.ContractDocument（fibo-fnd-agr-ctr-10） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| definesTermsFor（为……界定条款） | 定义：该合同为某事物界定条款 | 定义域：Contract |
| hasContractParty（有合同当事方） | 定义：拥有作为合同签署方的一方，该方被授予合同中界定的某些权利和义务，并按合同向对方让渡某些权利、施加某些义务 | 父属性：hasPartyInRole；定义域：Contract；值域：ContractParty |
| hasContractualElement（有合同要素） | 定义：指示构成合同之一部分的要素，如合同定义、描述承诺的条款等 | 父属性：comprises；定义域：Contract；值域：ContractualElement |
| hasCounterparty（有对手方） | 定义：标识合同的对手方 | 父属性：hasContractParty；定义域：Contract；值域：ContractCounterparty |
| hasEffectiveDate（有生效日期） | 定义：合同、关系或保单生效的日期 | 父属性：hasDate；值域：Date |
| hasGoverningJurisdiction（有管辖司法管辖区） | 定义：经所有当事方同意的、治理该合同的司法管辖区。解释性注释：在书面合同中，这一点通常会得到明确标识，例如作为"管辖法律"（Governing Law），即因合同产生的任何争议应予解决的司法管辖区。 | 父属性：isGovernedBy；定义域：Contract；值域：Jurisdiction |

金融行业业务本体：基础，v1.2　133

===== [原文第 142 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasNonBindingTerms（有非约束性条款） | 定义：指合同所包含但不被视为具有约束力的条款。解释性注释：换言之，将来违反此类条款不视为违反合同。 | 父属性：hasContractualElement；定义域：Contract；值域：NonBindingTerms |
| hasPrincipal（有主事方） | 定义：标识合同的主要或主事方 | 父属性：hasContractParty；定义域：Contract；值域：ContractPrincipal |
| hasTerms（有条款，已弃用） | 定义：标识界定和描述合同各方承诺、权利与义务的书面条款，这些条款载明共同商定的定义、计算等，并构成合同的一部分。解释性注释：这些条款通常为方便起见按定义分组（如债务偿还条款），可能等同于、也可能不等同于合同中正式的条款、节、段或其他文本构造。 | 父属性：has；定义域：Contract；值域：ContractTermsSet |
| hasThirdParty（有第三方） | 定义：标识并非合同签署方、但在合同所界定整体语境中具有某种角色的一方 | 父属性：hasPartyInRole；定义域：Contract；值域：ContractThirdParty |
| isEvidenceFor（是……的证据） | 定义：合同文档为某书面合同提供正式书证并载明其细节 | 定义域：ContractDocument；值域：WrittenContract；反向属性：isEvidencedBy |
| isEvidencedBy（由……证明） | 定义：书面合同拥有某种正式书面文档（无论纸质或电子形式），该文档证明并形式化该合同的条款与条件 | 定义域：WrittenContract；值域：ContractDocument |
| isQualifiedBy（受……限定） | 定义：指示对某项合同承诺的约束或其他细化 | 定义域：ContractualCommitment |
| supersedes（取代） | 定义：本合同所取代的一份或任何较早的合同 | 定义域：Contract；值域：Contract |
| isAssignable（可让与） | 定义：指示该合同及其项下权利能否由某一签署方让与某一其他方。解释性注释：让与（assignment，拉丁语 cessio）是在合同法和不动产法中具有相近含义的术语。两种情形下，它都涵盖一方（让与人，assignor）向另一方（受让人，assignee）转移其持有的权利。让与的具体内容确定某些附加权利和责任（或义务）。典型情形是第三方与让与人之间存在合同，而该合同实际转移给受让人。历史注释：概念和注释源自 SMER——场外衍生品（OTC Derivatives）。 | 定义域：Contract；值域：yesOrNo |

134　金融行业业务本体：基础，v1.2

===== [原文第 143 页] =====

### 10.10 模块：法律（Law）

表 10.61 法律模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Law |
| sm:moduleAbbreviation | FIBO-FND-LAW |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含若干定义法律概念的本体，包括宪法／章程、法律和司法管辖区。它还包括法律能力的定义，如签署能力、订约能力等。 |

#### 10.10.1 本体：法律核心（Legal Core）

该本体定义高层法律概念，供其他 FIBO 本体元素使用。这些概念包括法律和宪章，二者的表述层次均比国家或州的法律与宪法更为抽象，从而使法律既构成成文法的基础，也构成公司规章的基础；宪章既构成国家或州宪法的基础，也构成设立法人实体的组成性文书的基础。该本体还定义其中某些变体，如政府宪章和条例。其他法律类型在司法管辖区本体中作为本本体概念的扩展提供。法院（Court of Law）亦在此定义。

金融行业业务本体：基础，v1.2　135

===== [原文第 144 页] =====

[图：图 10.52 —— 法律核心概念，图见原文档]

表 10.62 法律核心本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legal Core Ontology |
| sm:fileAbbreviation | fibo-fnd-law-cor |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/LegalCore/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

136　金融行业业务本体：基础，v1.2
===== [原文第 145 页] =====

表 10.63 法律核心明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Constitution（宪法／章程） | 定义：宪章界定某个国家、州或社会团体的基本原则和法律，确定政府的权力与职责，并保障其中人民的某些权利。编辑注释：它界定了制定法律（就国家宪法而言）、规则与条例（就参与方或组织章程而言）或合同承诺的框架，以及它们具有效力的框架。定义来源：Merriam-Webster Online Dictionary | 属性限制：∀ governs.Law（fibo-fnd-law-cor-01） |
| CourtOfLaw（法院） | 定义：法院是依据成文法或普通法审理案件并作出裁决的法院。定义来源：Merriam-Webster Online Dictionary | 父类：FormalOrganization |
| GovernmentalConstitution（政府宪章） | 定义：界定政府之性质与权限范围的一组规则和原则。编辑注释：它界定了制定法律的框架以及法律具有效力的框架。解释性注释：大多数宪章试图规制国家机构之间的关系，基本上是行政、立法与司法三者之间的关系，但也规制这些分支内部各机构之间的关系。例如，行政部门可分为政府首脑、政府部门／各部、执行机构和文职／行政体系。大多数宪章还试图界定个人与国家的关系，并确立公民的基本权利。因此它是一个地区最根本的法律，其他一切法律和规则均由其层级派生；在某些地区，它实际上被称为基本法。定义来源：http://en.wikipedia.org/wiki/Constitution#Governmental_constitutions | 父类：Constitution |
| Law（法律） | 定义：由社会机构强制执行以治理行为的一套规则和准则。编辑注释：任何可能在某种语境中具有效力的法律或法律体系，包括国家法律、公司规章等。解释性注释：法律是一个没有普遍公认定义的术语。某些法律由政府制定，特别是由其立法机关制定。法律本身的形成可能受宪章（成文或不成文）及其所载权利的影响。法律以无数方式塑造政治、经济和社会，并充当人与人之间关系的社会调解者。定义来源：http://en.wikipedia.org/wiki/Law | |
| Ordinance（条例） | 定义：权威性的规则或法律；法令或命令；公共禁令或规定，如禁止过度鸣笛的市政法令。（来源：Dictionary.com） | 父类：Law |

金融行业业务本体：基础，v1.2　137

===== [原文第 146 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| constrains（约束） | 定义：强制、迫使或责成。定义来源：http://dictionary.reference.com/browse/constrains | 定义域：Law；值域：AutonomousAgent；反向属性：isConstrainedBy |
| hasInForce（有效施行有） | 定义：将某司法管辖区或情境与当前在该情境或该管辖区内有效施行的规则、条例或法律（统称"法律"）相关联 | 值域：Law；反向属性：isInForceIn |
| isConstrainedBy（受……约束） | 定义：标识迫使或责成某人以某种方式行事的政策、规则、条例、合同或其他事物 | 定义域：AutonomousAgent；值域：Law；反向属性：constrains |
| isInforceIn（在……有效） | 定义：标识某法律（包括地方法规、公司规章和国家法律）在其中具有效力的司法管辖区或类似语境 | 定义域：Law；反向属性：hasInForce |

#### 10.10.2 本体：司法管辖区（Jurisdiction）

该本体定义与司法管辖区相关的高层概念，供其他 FIBO 本体元素使用。其中包括司法管辖区的一般定义及若干基本类型，以及区分一类管辖区与另一类管辖区的各项因素。该本体还定义法律体系的基本类型，并扩展法律核心本体中的基本法律概念。

138　金融行业业务本体：基础，v1.2

===== [原文第 147 页] =====

[图] 原文第 147 页为整页插图（图题：图 10.53 —— 司法管辖区基本概念），图见原文档

金融行业业务本体：基础，v1.2　139

===== [原文第 148 页] =====

[图] 原文第 148 页为整页插图（图题：图 10.54 —— 大陆法系司法管辖区），图见原文档

140　金融行业业务本体：基础，v1.2

===== [原文第 149 页] =====

[图] 原文第 149 页为整页插图（图题：图 10.55 —— 普通法系司法管辖区），图见原文档

金融行业业务本体：基础，v1.2　141

===== [原文第 150 页] =====

[图：图 10.56 —— 成文法，图见原文档]

表 10.64 司法管辖区本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Jurisdiction Ontology |
| sm:fileAbbreviation | fibo-fnd-law-jur |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/Law/Jurisdiction/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/ |

表 10.65 司法管辖区明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CivilLawJurisdiction（大陆法系司法管辖区） | 定义：大陆法系司法管辖区 | 父类：Jurisdiction；属性限制：∀ isGovernedBy.CivilLawSystem |

142　金融行业业务本体：基础，v1.2

===== [原文第 151 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CivilLawJurisdiction（大陆法系司法管辖区，续） | | 属性限制（续）：∀ isGovernedBy.CivilLawSystem（fibo-fnd-law-jur-07） |
| CivilLawSystem（大陆法系） | 定义：起源于欧洲、在晚期罗马法框架内经学理化发展的法律体系，其最显著的特征是核心原则被编纂成可援引的体系，作为法律的首要渊源。解释性注释：可与普通法系对照，后者的思想框架来自法官创立的判决法，基于"在不同场合对相似事实不同对待是不公平的"这一原则赋予先前法院裁决以先例权威（司法先例原则）。定义来源：http://en.wikipedia.org/wiki/Civil_law_(legal_system) | 父类：LegalSystem；属性限制：∃ appliesIn.CivilLawJurisdiction（fibo-fnd-law-jur-05） |
| CommonLawJurisdiction（普通法系司法管辖区） | 定义：基于普通法的司法管辖区 | 父类：Jurisdiction；属性限制：∀ isGovernedBy.CommonLawSystem（fibo-fnd-law-jur-08） |
| CommonLawSystem（普通法系） | 定义：普通法（亦称判例法或先例法）是法官通过法院及类似裁判机构的裁决发展出来的法律。解释性注释：基于普通法的管辖区同时也会设有通过成文法的立法机关。解释性注释：相比之下，大陆法（成文化／大陆性法律）立足于经立法／议会程序通过的成文法，以及／或者行政机关在议会成文法基础上颁布的条例。普通法系是一种赋予普通法以很大潜在先例效力的法律体系，其原则是：在不同场合对相似事实不同对待是不公平的。先例的总和称为普通法，它约束今后的裁决。在当事方对法律为何产生分歧的案件中，普通法法院会考察相关法院先前的先例裁决。若类似争议在过去已获解决，法院必须遵循先前裁决所用的推理（这一原则称为"遵循先例"，stare decisis）。但若法院认定当前争议与既往所有案件根本不同（称为"首例案件"，matter of first impression），法官便有权威也有义务通过创设先例来造法。此后，新裁决即成为先例，并将约束今后的法院。定义来源：http://en.wikipedia.org/wiki/Common_law | 父类：LegalSystem；属性限制：∃ appliesIn.CommonLawJurisdiction（fibo-fnd-law-jur-06） |
| Jurisdiction（司法管辖区） | 定义：可行使权力的界限或地域；解释和适用法律的权力、权利或权威。定义来源：Merriam-Webster Online Dictionary | 属性限制：∀ isGovernedBy.LegalSystem（fibo-fnd-law-jur-02）；属性限制：∃ hasReach.Location（fibo-fnd-law-jur-01） |
| LegalSystem（法律体系） | 定义：一国的法律体制，由以下要素构成：(1) 成文或口头宪章；(2) 由宪章设立的立法机关颁布的主要立法（成文法）；(3) 由主要立法授权的个人或机构制定的附属立法（规章）；(4) 法院基于传统惯例适用的习惯；(5) 民事法、普通法、罗马法或其他法典的原则或惯例。编辑注释：这是一种中介性事物（Mediating Thing），即某事物在其中具有其意义和存在的某种语境——此处即 | 属性限制：∀ appliesIn.Jurisdiction（fibo-fnd-law-jur-03）；属性限制：∀ isGovernedBy.GovernmentalConstitution（fibo-fnd-law-jur-04） |

金融行业业务本体：基础，v1.2　143

===== [原文第 152 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| LegalSystem（法律体系，续） | 法律以及法院对法律的解释。解释性注释：当代世界各法律体系一般基于三种基本体系之一：大陆法、普通法和宗教法，或其组合。但每个国家的法律体系都由其独特的历史塑造，因而包含各自的变体。定义来源：http://www.businessdictionary.com/definition/legal-system.html | （同上） |
| StatuteLaw（成文法） | 定义：由立法机关（或在绝对君主制下由立法者个人）制定的成文法律（与口头法或习惯法相对）。解释性注释：成文法可源于国家、州立法机关或地方市政当局。成文法从属于该地区更高的宪法性法律。定义来源：http://en.wikipedia.org/wiki/Statute_law | 父类：Law；属性限制：∀ isInForceIn.Jurisdiction（fibo-fnd-law-jur-09） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| appliesIn（适用于） | 定义：指示某一特定法律体系所适用的司法管辖区 | 父属性：governs；定义域：LegalSystem；值域：Jurisdiction |
| hasReach（有辐射范围） | 定义：指示司法管辖区在其中具有效力的地缘政治单位（国家、联邦省或市政区）或地理物理范围 | 定义域：Jurisdiction；值域：Location |

#### 10.10.3 本体：法律能力（Legal Capacity）

该本体定义高层法律概念，特别是与法律责任相关的概念，供其他 FIBO 本体元素使用。该本体定义由某种法律文书授予某实体的那些东西，并将其细化为若干具体的能力、责任和权力，其中每一项都构成 FIBO 在别处用于定义法律人格、行政权力等的诸多概念的基础。

144　金融行业业务本体：基础，v1.2

===== [原文第 153 页] =====

[图：图 10.57 —— 法律能力类层次结构，图见原文档]

图 10.57 给出法律能力本体中各概念的概览。后续各图就其中若干概念提供更详细的视图，重点是进一步定义这些概念的逻辑限制。

[图：图 10.58 —— 法律能力的定义，图见原文档]

图 10.58 从该能力可授予谁、谁拥有该能力以及该能力的法律依据三个方面定义法律能力。

金融行业业务本体：基础，v1.2　145

===== [原文第 154 页] =====

[图：图 10.59 —— 法定责任的定义，图见原文档]

图 10.59 将法定责任（statutory responsibility）定义为至少由一项成文法（statute law）所强制要求的事物。

146　金融行业业务本体：基础，v1.2
===== [原文第 155 页] =====

[图：图 10.60 —— 许可的定义，图见原文档]

图 10.60 给出基本许可（licensing）的概念与关系的定义。

金融行业业务本体：基础，v1.2　147

===== [原文第 156 页] =====

表 10.66 法律能力本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Legal Capacity Ontology |
| sm:fileAbbreviation | fibo-fnd-law-lcap |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Law/LegalCapacity/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements/；http://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/ |

表 10.67 法律能力明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractualCapability（订约能力） | 定义：订立具有法律约束力的合同的能力 | 父类：LegalCapacity |
| DelegatedLegalAuthority（受授法定职权） | 定义：特定工作、职能或职位所固有的制度化法定权力，旨在使其担任者得以成功履行其职责，且该权力系通过某种正式方式授予。编辑注释：这总是伴随有对其行为或不行为的同等责任。范围注释：这具体指作出具有法律约束力之承诺的 | 父类：LegalCapacity |

148　金融行业业务本体：基础，v1.2

===== [原文第 157 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DelegatedLegalAuthority（受授法定职权，续） | 权力。 | （同上） |
| Duty（义务） | 定义：存在并被施加于某个体的某种义务 | 父类：LegalConstruct |
| LegalCapacity（法律能力） | 定义：实施某些行为或拥有某些权利的能力 | 父类：LegalConstruct |
| LegalConstruct（法律构造） | 定义：通过法律或合同的方式授予的某种东西，如权利 | 属性限制：≥ 0 isConferredOn.AutonomousAgent（fibo-fnd-law-lcap-03）；属性限制：≥ 0 isConferredBy (Contract ∪ Constitution ∪ Law)（fibo-fnd-law-lcap-01、fibo-fnd-law-lcap-04） |
| LiabilityCapacity（责任能力） | 定义：在法律上被起诉的能力 | 父类：LegalCapacity |
| LitigationCapacity（诉讼能力） | 定义：在法律上提起诉讼的法律能力 | 父类：LegalCapacity |
| License（许可） | 定义：做某事所需许可的授予。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Agreement；属性限制：∃ confers.LegalCapacity（fibo-fnd-law-lcap-05） |
| Licensee（被许可方） | 定义：被授予许可的当事方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.License)（fibo-fnd-law-lcap-07、fibo-fnd-law-lcap-08） |
| LicenseIdentifier（许可标识符） | 定义：与许可相关联的标识符 | 父类：Identifier；属性限制：= 1 identifies.License（fibo-fnd-law-lcap-06） |
| Licensor（许可方） | 定义：授予许可的当事方。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 isAPartyTo.License)（fibo-fnd-law-lcap-09、fibo-fnd-law-lcap-10）；属性限制：≥ 1 licenses（fibo-fnd-law-lcap-11） |
| SignatoryCapacity（签署能力） | 定义：某自然人代表某组织或法律人签署协议的能力 | 父类：LegalCapacity |
| StatutoryResponsibility（法定责任） | 定义：某一法律体系（成文法）之下界定的义务 | 父类：Duty；属性限制：≥ 1 isMandatedBy.StatuteLaw（fibo-fnd-law-lcap-02） |

属性

金融行业业务本体：基础，v1.2　149

===== [原文第 158 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasCapacity（有能力） | 定义：标识拥有实施某些行为之能力、或拥有某些权利或义务的某个体或组织 | 父属性：has；定义域：AutonomousAgent；值域：LegalCapacity；反向属性：isCapacityOf |
| isCapacityOf（是……的能力） | 定义：标识被授予某项给定法律能力的个体或组织。范围注释：这包括法律上职务特有的能力（如公司高管的能力），以及承担责任的才能或能力。 | 父属性：isConferredOn；定义域：LegalCapacity；值域：AutonomousAgent |
| isLicensedBy（受……许可监管） | 定义：指示监管某事物的监管机构 | 父属性：isGovernedBy；值域：PartyInRole；反向属性：licenses |
| licenses（向……颁发许可） | 定义：向某当事方颁发为执行某任务、提供某服务、行使某特权或从事某类业务或职业所需的许可。改编自：http://www.merriam-webster.com/dictionary/regulate | 父属性：governs；定义域：PartyInRole |

### 10.11 模块：所有权与控制（Ownership and Control）

表 10.68 所有权与控制模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Ownership and Control |
| sm:moduleAbbreviation | FIBO-FND-OAC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含定义所有权、资产与所有人之含义，以及法律上的控制（de jure）与事实上的控制（de facto）等控制类型的本体。这些概念构成所有权与控制关系层次结构，以及拥有或控制某物之含义的基础。 |

#### 10.11.1 本体：控制（Control）

该本体定义高层控制相关概念，供其他 FIBO 本体元素使用。该本体涵盖围绕控制的基本概念，并区分法律上的控制与事实上的控制，前者参照法律能力本体中的术语导出。

150　金融行业业务本体：基础，v1.2

===== [原文第 159 页] =====

[图] 原文第 159 页为整页插图（图题：图 10.61 —— 控制能力定义），图见原文档

金融行业业务本体：基础，v1.2　151

===== [原文第 160 页] =====

[图：图 10.62 —— 控制属性定义，图见原文档]

表 10.69 控制本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Control Ontology |
| sm:fileAbbreviation | fibo-fnd-oac-ctl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Control/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Control/ |

152　金融行业业务本体：基础，v1.2

===== [原文第 161 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates/；http://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity/ |

表 10.70 控制明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Control（控制） | 定义：某参与方直接或间接拥有指导或主导某事物之管理与政策的权力，无论是通过持有有表决权股份、通过合同还是以其他方式 | 属性限制：≥ 1 hasPartyInControl.PartyInRole（fibo-fnd-oac-ctl-07）；属性限制：≥ 1 isInControlOfThing.ThingInRole（fibo-fnd-oac-ctl-08）；属性限制：∀ holdsDuring.DatePeriod（fibo-fnd-oac-ctl-09） |
| ControlledThing（受控事物） | 定义：在某语境中受某参与方行使某种形式控制的事物 | 父类：ThingInRole；属性限制：∃ isPlayedBy (≥ 1 isControlledBy)（fibo-fnd-oac-ctl-05、fibo-fnd-oac-ctl-06） |
| ControllingCapacity（控制能力） | 定义：直接或间接拥有指导或主导受控事物的权力 | |
| ControllingParty（控制方） | 定义：在某语境中行使某种形式控制的参与方。编辑注释：在此抽象层次上，并未定义该控制是某种程度的控制权益，还是对某实体某种程度的实际控制（声称的或计算得出的）。 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 controls)（fibo-fnd-oac-ctl-02、fibo-fnd-oac-ctl-01） |
| DeFactoControl（事实控制） | 定义：因被当作标准或官方的情形或状况而被认为成立的控制，即使其未被明确表述（或实际上未被标准化） | 父类：ControllingCapacity；类公理：¬ DeJureControl |
| DeJureControl（法律控制） | 定义：在法律中形式化、或在某种法律文书中成文化的控制 | 父类：LegalConstruct；父类：ControllingCapacity |

金融行业业务本体：基础，v1.2　153

===== [原文第 162 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DeJureControl（法律控制，续） | | 类公理：¬ DeFactoControl |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasPartyInControl（有控制方） | 定义：指示一方控制某事物的控制关系中的该参与方 | 定义域：Control；值域：ControllingParty；反向属性：isControllingPartyInRole |
| isInControlOfThing（控制某事物） | 定义：指示一方控制某事物的控制关系中的该事物 | 定义域：Control；值域：ControlledThing；反向属性：isControlledThingInRole |
| isControlledThingInRole（是角色中的受控事物） | 定义：指示该事物在其中扮演受控角色的控制语境 | 定义域：ControlledThing；值域：Control；反向属性：isInControlOfThing |
| isControllingPartyInRole（是角色中的控制方） | 定义：指示该参与方在其中扮演控制某事物之角色的控制语境 | 定义域：ControllingParty；值域：Control；反向属性：hasPartyInControl |

#### 10.11.2 本体：所有权（Ownership）

该本体定义高层所有权相关概念，供其他 FIBO 本体元素使用。其中包括所有人、资产和所有权的概念，以及它们之间的关系——据此，资产是由某个所有人拥有的某事物。

154　金融行业业务本体：基础，v1.2

===== [原文第 163 页] =====

[图：图 10.63 —— 所有权的定义，图见原文档]

[图：图 10.64 —— 所有人的定义，图见原文档]

金融行业业务本体：基础，v1.2　155

===== [原文第 164 页] =====

[图] 原文第 164 页为整页插图（图题：图 10.65 —— 资产的定义），图见原文档

156　金融行业业务本体：基础，v1.2
===== [原文第 165 页] =====

[图：图 10.66 —— 相对所有权关系，图见原文档]

表 10.71 所有权本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Ownership Ontology |
| sm:fileAbbreviation | fibo-fnd-oac-own |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/Ownership/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

金融行业业务本体：基础，v1.2　157

===== [原文第 166 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/ |

表 10.72 所有权明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Asset（资产） | 由某参与方持有并具有某种价值的事物。 | 属性限制：= 1 hasAcquisitionDate.dateTime（fibo-fnd-oac-own-01）；属性限制：= 1 isPlayedBy（fibo-fnd-oac-own-02）；属性限制：≥ 1 isOwnedBy.Owner（fibo-fnd-oac-own-03） |
| Owner（所有人） | 处于所有权角色中的参与方；拥有某物者。被拥有之物是该参与方的资产。 | 父类：PartyInRole；属性限制：∃ isPlayedBy (≥ 1 owns)（fibo-fnd-oac-own-06、fibo-fnd-oac-own-04） |
| Ownership（所有权） | 所有权是某参与方被称为拥有某一独立事物的语境。该参与方正是由于是该事物的所有权方而被如此定义。 | 属性限制：≥ 1 hasOwningParty.PartyInRole（fibo-fnd-oac-own-05）；属性限制：∀ holdsDuring.DatePeriod（fibo-fnd-oac-own-07）；属性限制：≥ 1 hasOwnedThing.ThingInRole（fibo-fnd-oac-own-08） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasOwnedThing（有被拥有事物） | 定义：指示所有权关系中某参与方拥有某事物时的该方 | 定义域：Ownership；值域：Asset；反向属性：isOwnedThingInRole |
| hasOwningParty（有所有权方） | 定义：指示所有权关系中某参与方拥有某事物时的该事物 | 定义域：Ownership；值域：Owner；反向属性：isOwningPartyInRole |
| isOwnedBy（是……的资产） | 定义：标识拥有该资产的参与方 | 定义域：Asset；值域：Owner |
| isOwnedThingInRole（是角色中的被拥有事物） | 定义：指示该事物在其中扮演资产角色的所有权语境 | 定义域：Asset |

158　金融行业业务本体：基础，v1.2

===== [原文第 167 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isOwnedThingInRole（是角色中的被拥有事物，续） | | 值域：Ownership；反向属性：hasOwnedThing |
| isOwningPartyInRole（是角色中的所有权方） | 定义：指示该参与方在其中扮演所有人角色的所有权语境 | 定义域：Owner；值域：Ownership；反向属性：hasOwningParty |
| owns（拥有） | 定义：将（某物）作为自己所有，占有 | 定义域：IndependentParty；反向属性：isOwnedBy |

#### 10.11.3 本体：所有权与控制（OwnershipAndControl）

该本体定义高层所有权相关概念，供其他 FIBO 本体元素使用。其中包括所有人、资产和所有权的概念，以及它们之间的关系——据此，资产是由某个所有人拥有的某事物。

[图：图 10.67 —— 所有权与控制，图见原文档]

金融行业业务本体：基础，v1.2　159

===== [原文第 168 页] =====

表 10.73 所有权与控制本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | OwnershipAndControl |
| sm:fileAbbreviation | fibo-fnd-oac-oac |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/OwnershipAndControl/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20141101/OwnershipAndControl/OwnershipAndControl/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/ |

表 10.74 所有权与控制明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| IndependentParty（独立参与方） | 定义：IndependentParty 的代理（Proxy） | 类公理：≡ IndependentParty |
| OwnershipAndControl（所有权与控制） | 定义：所有权与控制的交集反映某独立参与方既拥有又控制另一独立事物的独特情形。 | 类公理：≡ (Ownership ∩ Control)（fibo-fnd-oac-oac-01） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isOwnedAndControlledBy（由……拥有并控制） | 定义：某事物与拥有、影响、管理并指导它的参与方之间的关系 | 值域：IndependentParty |
| ownsAndControls（拥有并控制） | 定义：对同时被拥有之某事物进行指导和行使权威性或支配性影响。编辑注释：基本规则：若 x 控制 y 且 x 拥有 y，则 x 拥有并控制 y。SWRL 规则：`controls(?x, ?y), owns(?x, ?y) -> ownsAndControls(?x, ?y)` | 值域：IndependentParty；反向属性：isOwnedAndControlledBy |

160　金融行业业务本体：基础，v1.2

===== [原文第 169 页] =====

### 10.12 模块：会计（Accounting）

表 10.75 会计模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Accounting |
| sm:moduleAbbreviation | FIBO-FND-ACC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 该模块包含通用会计概念的本体，包括债务、权益、利息等，以及货币金额。 |

#### 10.12.1 本体：会计权益（Accounting Equity）

该本体定义与权益相关的概念，供定义其他 FIBO 本体元素使用。这些概念基于与公司的权益、债务、资产和负债相关的基本会计原则。权益构成某些公司体形式之所有权的基础。

金融行业业务本体：基础，v1.2　161

===== [原文第 170 页] =====

[图] 原文第 170 页为整页插图（图题：图 10.68 —— 权益概念），图见原文档

162　金融行业业务本体：基础，v1.2

===== [原文第 171 页] =====

[图：图 10.69 —— 资本与资产，图见原文档]

表 10.76 会计权益本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Accounting Equity Ontology |
| sm:fileAbbreviation | fibo-fnd-acc-aeq |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AccountingEquity/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/AccountingEquity/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses/；http://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations/；http://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations/ |

金融行业业务本体：基础，v1.2　163

===== [原文第 172 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles/；http://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties/；http://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership/；http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |

AccountingEquity 本体的内容在下文表 10.77 中定义。

表 10.77 会计权益明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Capital（资本） | 定义：金融资本，代表债务，以货币清算用于交易，由法律实体拥有。解释性注释：金融资本采取资本资产的形式，在金融市场上交易。其市场价值并非基于所投资金的历史积累，而是基于市场对其预期收入及所涉风险的看法。定义来源：http://en.wikipedia.org/wiki/Capital_(economics) | 属性限制：∀ takesForm.MonetaryAmount（fibo-fnd-acc-aeq-03） |
| CapitalSurplus（资本公积，额外实缴资本） | 定义：资本公积是公司发行股份（普通股）时超出面值（名义价值）筹集的金额。解释性注释：资本公积是经常作为资产负债表项目出现的术语，是股东权益的一个组成部分。定义来源：http://en.wikipedia.org/wiki/Additional_paid_in_capital | 父类：Equity |
| Equity（权益） | 定义：财产中所有权权益的价值，包括企业中的股东权益。定义来源：http://en.wikipedia.org/wiki/Equity | 属性限制：= 1 representsAnInterestIn.FormalOrganization（fibo-fnd-acc-aeq-02）；属性限制：∀ takesForm.MonetaryAmount（fibo-fnd-acc-aeq-01） |
| FinancialAsset（金融资产） | 定义：由一种或多种金融工具构成、被当作资产的资产 | 父类：Asset |
| IssuedEquity（已发行权益） | 定义：可从一方转让给另一方的外部持有股东权益 | 父类：StockholdersEquity |
| OwnersEquity（所有者权益） | 定义：某企业账簿上记载的在该企业中被拥有的权益 | 父类：Equity；属性限制：∃ hasPart.StockholdersEquity（fibo-fnd-acc-aeq-04）；属性限制：∃ hasPart.CapitalSurplus（fibo-fnd-acc-aeq-05） |
| RetainedEarnings（留存收益） | 定义：公司留存而非以股利分配给其所有者的那部分净收益 | 父类：Equity |

164　金融行业业务本体：基础，v1.2

===== [原文第 173 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| RetainedEarnings（留存收益，续） | 解释性注释：若公司发生亏损，则该亏损被留存，并分别称为留存亏损、累计亏损或累计赤字。留存收益与留存亏损逐年累计，亏损抵减收益。定义来源：http://en.wikipedia.org/wiki/Retained_earnings | （同上） |
| StockholdersEquity（股东权益） | 定义：股东在某企业中持有的权益。解释性注释：当总资产大于总负债时，股东拥有正权益（正账面价值）。反之，当总负债大于总资产时，股东拥有负的股东权益（负账面价值，有时也称为股东亏损）。定义来源：http://en.wikipedia.org/wiki/Retained_earnings | 父类：Equity |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| representsAnInterestIn（代表在……中的权益） | 定义：权益总是代表某个企业组织中的权益。该组织、公司或企业是权益持有人凭借持有该权益而在其中拥有份额者 | 定义域：Equity |
| takesForm（采取……形式） | 定义：某笔资金依据其目的而采取的形式，如资本或权益 | |

#### 10.12.2 本体：货币金额（Currency Amount）

该本体定义与货币和金额相关的概念，供定义其他 FIBO 本体元素使用。这里有两种不同的概念与货币和金额相对应：具体的实际款项，以及以某种货币计价的某事物的货币测度。二者在量纲上相同，但"钱款金额"（money amount）定义为一笔钱，而"货币金额"（monetary amount）是一种抽象的货币测度。

此处给出的货币定义与 ISO 4217 所给的定义一致。ISO 4217 提供货币和资金名称的普遍适用的编码表示，国际上用于支持金融交易。该本体划分为两部分：(1) 描述该标准的核心概念体系（本模块）；(2) ISO4217-1-CurrencyCodes，其中包含 ISO 4217 规定的全部个体。

金融行业业务本体：基础，v1.2　165

===== [原文第 174 页] =====

[图：图 10.70 —— 货币与货币标识符的定义，图见原文档]

图 10.70 给出 ISO 4217 标准所规定的 Currency 和 CurrencyIdentifier 的完整定义。它还将 MoneyAmount 描绘为一种 QuantityValue，其基本货币单位为 Currency。

166　金融行业业务本体：基础，v1.2
===== [原文第 175 页] =====

[图：图 10.71 —— 汇率与利率的定义，图见原文档]

图 10.71 描绘利率和汇率的定义，供 FIBO 中其他领域专用概念扩展，包括但不限于各类参考利率（如美联储利率、LIBOR、EURIBOR 等）。

金融行业业务本体：基础，v1.2　167

===== [原文第 176 页] =====

[图：图 10.72 —— 价格的定义，图见原文档]

图 10.72 给出价格、货币价格和计算价格的定义，供 FIBO 中其他领域专用概念扩展，包括与证券市场估值相关的价格、金融服务的价格、与金融产品（包括但不限于证券）相关的价格等。

168　金融行业业务本体：基础，v1.2

===== [原文第 177 页] =====

[图：图 10.73 —— 货币金额与测度，图见原文档]

[图：图 10.74 —— MoneyAmount 的已弃用类定义，图见原文档]

上图 10.74 所示的名为 MoneyAmount 的概念已被弃用，由 AmountOfMoney 取代。实现者应注意，MoneyAmount 类很可能在未来的发布版本中从 FIBO 基础规范中删除。

CurrencyAmount 本体的主要元数据元素由下文表 10.78 给出。

金融行业业务本体：基础，v1.2　169

===== [原文第 178 页] =====

表 10.78 货币金额本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | CurrencyAmount.rdf |
| sm:fileAbbreviation | fibo-fnd-acc-cur |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/FND/20160201/Accounting/CurrencyAmount/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary/；http://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/BusinessFacingTypes/；http://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes/；http://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices/；http://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries/；http://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics；http://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits/ |

CurrencyAmount 本体的内容在下文表 10.79 中定义。

表 10.79 货币金额明细

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| AmountOfMoney（钱款金额，现金） | 定义：一笔钱。解释性注释：这是实际的一笔钱，而非以货币单位计的某笔钱的测度，尽管它具有相同的基本属性（带货币单位的十进制数）。 | 父类：QuantityValue；属性限制：≥ 1 hasBaseMoneyUnit.Currency（fibo-fnd-acc-cur-03） |
| CalculatedPrice（计算价格） | 定义：由公式确定的货币价格。改编自：http://www.businessdictionary.com/definition/price.html | 父类：MonetaryPrice；属性限制：= 1 hasFormula.CalculationFormula（fibo-fnd-acc-cur-19） |
| Currency（货币） | 定义：交易价值的媒介，通过参照负责该货币的当局的地理位置来定义。定义来源：Codes for the representation of currencies and funds, ISO 4217, Seventh edition, 2008-07-15, section 3.1. | 属性限制：= 1 hasCurrencyName.string（fibo-fnd-acc-cur-06）；属性限制：= 1 hasNumericCode.string（fibo-fnd-acc-cur-07） |

170　金融行业业务本体：基础，v1.2

===== [原文第 179 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Currency（货币，续） | | 属性限制：≤ 1 hasMinorUnit.string（fibo-fnd-acc-cur-08）；属性限制：≤ 1 representsRedenomination.boolean（fibo-fnd-acc-cur-09）；属性限制：∀ isUsedBy.GeopoliticalEntity（fibo-fnd-acc-cur-05） |
| CurrencyIdentifier（货币标识符） | 定义：表示货币或资金的三字符码（trigraph）。解释性注释：货币标识符的前（最左）两个字符提供分配给该货币当局的唯一代码。只要可行，该代码源自货币当局的地理位置，如 ISO 3166 所述。标识符（字母码）的第三（最右）字符是一个指示符，最好为助记符，源自主要货币单位或资金的名称。若该货币未如 ISO 3166-1 所述与单一地理实体相关联，则使用专门分配的标识符（alpha-2 代码）来描述该货币当局。该代码由维护机构从 ISO 3166-1:1997 第 8.1.3 节规定的用户分配代码范围 XA 至 XZ 中分配。X 之后的字符在可能情况下应为源自相关地理区域名称的助记符。定义来源：http://www.omg.org/spec/DTV/1.1/ | 父类：CodeElement；父类：Identifier；属性限制：= 1 hasCurrencyTag.string（fibo-fnd-acc-cur-12）；属性限制：∀ denotes.Currency（fibo-fnd-acc-cur-10）；属性限制：∀ identifies.Currency（fibo-fnd-acc-cur-11） |
| ExchangeRate（汇率） | 定义：一种货币可兑换为另一种货币的比率。示例：美元与英镑之间的汇率不同于美元与欧元之间的汇率。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014. | 父类：MonetaryMeasure、Rate；属性限制：∀ hasRateValue.decimal（fibo-fnd-acc-cur-12）；属性限制：∀ hasQuantityKind.MonetaryMeasure（fibo-fnd-acc-cur-13）；属性限制：= 1 hasBaseCurrency.Currency（fibo-fnd-acc-cur-14）；属性限制：= 1 hasDealtCurrency.Currency（fibo-fnd-acc-cur-15） |
| InterestRate（利率） | 定义：出借人就资产的使用向借款人收取的、以本金百分比表示的金额。解释性注释：利率通常按年标注，称为年百分率（APR）。借入的资产可包括现金、消费品以及车辆或建筑等大型资产。该利率由利息金额除以所借本金金额得出。利率在汇票、票据、债 | 父类：MonetaryMeasure、Rate；属性限制：∀ hasRateValue.decimal（fibo-fnd-acc-cur-17）；属性限制：∀ hasQuantityKind.MonetaryMeasure（fibo-fnd-acc-cur-16）；属性限制：∀ hasCurrency.Currency（fibo-fnd-acc-cur-18） |

金融行业业务本体：基础，v1.2　171

===== [原文第 180 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InterestRate（利率，续） | 券、信用卡以及多种消费和商业贷款上报价。改编自：Barron's Dictionary of Finance and Investment Terms, Ninth Edition, 2014. | （同上） |
| MonetaryAmount（货币金额） | 定义：以货币单位计的金额的测度。解释性注释：这是抽象概念，勿与一笔钱（Money Amount）相混淆。 | 父类：MonetaryMeasure；属性限制：∀ hasAmount.decimal（fibo-fnd-acc-cur-02）；属性限制：∀ hasCurrency.Currency（fibo-fnd-acc-cur-04） |
| MonetaryPrice（货币价格） | 定义：以货币金额表示的价格。解释性注释：作为转让所有权所给出的对价，价格构成商业交易的根本基础。价格可由合同固定，可留待未来日期按商定公式确定，也可在相关各方交易过程中被发现或协商确定。在商业中，价格取决于：(1) 买方愿意支付什么，(2) 卖方愿意接受什么，(3) 竞争允许收取什么。改编自：http://www.businessdictionary.com/definition/price.html；改编自：http://www.oxforddictionaries.com/definition/english/price | 父类：MonetaryAmount、Price |
| MonetaryMeasure（货币测度） | 定义：某笔钱的某种测度。解释性注释：这可以是以十进制数加货币表示的测度，也可以是参照某一其他货币金额或某笔钱（实际款项）以百分比金额表示的测度。 | 父类：Measure |
| MoneyAmount（钱款金额，已弃用） | 定义：一笔钱。已弃用：true | 父类：QuantityValue；类公理：≡ AmountOfMoney |
| PercentageMonetaryAmount（百分比货币金额） | 定义：以占某一其他金额、某名义金额或某笔具体钱款金额的百分比表示的某笔钱的测度。解释性注释：它将与其所占百分比的对象相关联。或者，在该术语的某些应用中，可能存在其所占百分比对象的枚举清单。 | 父类：MonetaryMeasure；属性限制：∀ isPercentageOf.MonetaryAmount（fibo-fnd-acc-cur-01） |
| Price（价格） | 定义：为交换其他事物而请求、预期、要求或给出的钱款、货物或服务的金额。改编自：http://www.businessdictionary.com/definition/price.html；改编自：http://www.oxforddictionaries.com/definition/english/price | 父类：QuantityValue |

172　金融行业业务本体：基础，v1.2

===== [原文第 181 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasBaseCurrency（有基准货币） | 定义：指示汇率中基准货币的谓词；该货币的一个单位代表 R 个单位的交易货币，其中 R 为汇率值 | 父属性：hasCurrency；对象属性公理（类型）：InverseFunctionalProperty；值域：Currency |
| hasBaseMoneyUnit（有基本货币单位） | 定义：钱款金额以之计价的货币 | 父属性：has；定义域：AmountOfMoney；值域：Currency |
| hasCurrency（有货币） | 定义：货币金额以之定义的货币 | 父属性：has；定义域：AmountOfMoney；值域：Currency |
| hasDealtCurrency（有交易货币） | 定义：指示汇率中交易货币的谓词；该货币的 R 个单位代表基准货币的一个单位 | 父属性：hasCurrency；值域：Currency |
| hasNotionalAmount（有名义金额） | 定义：具有以某货币金额表示的名义价值，即一个数以及该数以之计价的货币 | 父属性：has；值域：MonetaryAmount |
| hasPrice（有价格） | 定义：指示以钱款或货物金额表示的某物价值 | 父属性：has；值域：Price |
| isTenderIn（是……的流通通货） | 定义：该货币可在其中兑换货物和服务的地区或国家。解释性注释：通常也称为法定通货（legal tender），但这一定义在某些国家（如苏格兰）并不严格成立。 | 定义域：Currency；值域：GeopoliticalEntity |
| hasAmount（有金额） | 定义：总数或总量 | 父属性：hasNumericValue；值域：decimal |
| hasCurrencyName（有货币名称） | 定义：提供完整货币名称，包括变音符号 | 父属性：hasName；定义域：Currency；值域：string |
| hasCurrencyTag（有货币标记） | 定义：将一个唯一的三字符字符串与货币的标识符相关联 | 父属性：hasUniqueIdentifier；定义域：CurrencyIdentifier；值域：string |
| hasMinorUnit（有最小单位） | 定义：将货币或资金的最小单位代码与该货币或资金相关联。范围注释：有时会出现以货币最小单位表示数值的要求。此时需要了解相关货币与其最小单位之间存在的十进制关系。-0 表示该货币没有最小单位；-1、-2、-3 分别表示 10 比 1、100 比 1 和 1000 比 1 的比率。 | 定义域：Currency；值域：string |
| hasNumericCode（有数字代码） | 定义：将数字代码与货币或资金相关联 | 定义域：Currency |

金融行业业务本体：基础，v1.2　173

===== [原文第 182 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasNumericCode（有数字代码，续） | 范围注释：货币数字代码在可能情况下源自联合国国家或地区标准代码。为满足特殊要求（如 5.1.3 所述）以及就资金而言所需的额外代码，将视需要从用户分配代码范围 950 至 998 中分配。资金代码自 998 起按降序分配。 | 值域：string |
| hasRateValue（有比率值） | 定义：具有以数字表示的某比率的值（可为百分比或原始数字） | 值域：decimal |
| representsRedenomination（表示面额重定） | 定义：指示某货币已经过面额重定。范围注释：若某货币经面额重定，维护机构应为重定面额后的货币分配一个字母码和一个数字码，使其得以与该货币的原面额相区分。 | 定义域：Currency；值域：boolean |

174　金融行业业务本体：基础，v1.2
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
