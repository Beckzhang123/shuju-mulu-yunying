# FIBO V2 金融行业业务本体总览（中文全译）

> 原文：FIBO V2 金融行业业务本体总览 (OMG dtc-19-01-01).pdf ｜ 来源：omg.org ｜ 原文页数：79 页

===== [原文第 1 页] =====

日期：2019 年 1 月

金融行业业务本体（Financial Industry Business Ontology）版本 2

FTF Beta 1

__________________________________________________

OMG 文档编号：dtc/2019-01-01

标准文档 URL：https://www.omg.org/spec/FIBO/2.0

规范性机器可消费文件：

```
https://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/FunctionalEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/GovernmentEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/EuropeanJurisdiction/EUGovernmentEntitiesAndJurisdictions.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/EuropeanJurisdiction/UKGovernmentEntitiesAndJurisdictions.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/NorthAmericanJurisdiction/CAGovernmentEntitiesAndJurisdictions.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/NorthAmericanJurisdiction/USGovernmentEntitiesAndJurisdictions.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LEIEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/DerivativesContracts/DerivativesBasics.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/DerivativesContracts/Swaps.rdf
```

===== [原文第 2 页] =====

```
https://www.omg.org/spec/EDMC-FIBO/DER/DerivativesContracts/SwapsIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/RateDerivatives/IRSwaps.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/RateDerivatives/RateDerivatives.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/DebtAndEquities/Debt.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/DebtAndEquities/Guaranty.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FinancialInstruments/FinancialInstruments.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/BusinessRegistries.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/FinancialServicesEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/Markets.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegistrationAuthorities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/RegulatoryAgencies.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/EuropeanEntities/EUFinancialServicesEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/EuropeanEntities/EURegulatoryAgencies.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/EuropeanEntities/EuropeanFinancialServicesEntitiesIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CAFinancialServicesEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/CARegulatoryAgencies.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USExampleIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USFinancialServicesEntitiesIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/NorthAmericanEntities/USRegulatoryAgencies.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/ClientsAndAccounts.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/FinancialProductsAndServices.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Accounting/AccountingEquity.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Accounting/CurrencyAmount.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Accounting/ISO4217-CurrencyCodes.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/Agents.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/People.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Agreements.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Agreements/Contracts.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Arrangements.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/ClassificationSchemes.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Codes.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Documents.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/IdentifiersAndIndices.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Lifecycles.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/Reporting.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/BusinessDates.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/FinancialDates.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/Occurrences.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Goals.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/Objectives.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Law/Jurisdiction.rdf
```

===== [原文第 3 页] =====

```
https://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCapacity.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Law/LegalCore.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Organizations/FormalOrganizations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Organizations/LegitimateOrganizations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Organizations/Organizations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Control.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/Ownership.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/OwnershipAndControl.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Parties/Parties.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Parties/Roles.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/Addresses.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/Countries.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/Facilities.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/Locations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/VirtualPlaces.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/PaymentsAndSchedules.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/ProductsAndServices.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Quantities/QuantitiesAndUnits.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Relations/Relations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Utilities/Analytics.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Utilities/AnnotationVocabulary.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/EconomicIndicators/EconomicIndicatorPublishers.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/EconomicIndicators/EconomicIndicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/EconomicIndicators/NorthAmericanIndicators/CAEconomicIndicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/EconomicIndicators/NorthAmericanIndicators/USEconomicIndicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/ForeignExchange/ForeignExchange.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/Indicators/Indicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/InterestRates/CommonInterestRates.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/InterestRates/InterestRatePublishers.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/InterestRates/InterestRates.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Debt/DebtInstruments.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Equities/EquityInstruments.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Equities/ShareTerms.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/Baskets.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/ParametricSchedules.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/Pools.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/ecuritiesClassification.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecuritiesIdentification.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecuritiesIdentificationIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecuritiesIssuance.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecuritiesListings.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecuritiesRestrictions.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/SecurityAssets.rdf
```

（译注：上列最后一个文件名在原文抽取文本中即为 ecuritiesClassification.rdf，疑缺首字母 S，即 SecuritiesClassification.rdf。）

说明性机器可消费文件：

```
https://www.omg.org/spec/EDMC-FIBO/MetadataFIBO.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/AllBE-Europe.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/AllBE-EuropeAndNorthAmerica.rdf
```

===== [原文第 4 页] =====

```
https://www.omg.org/spec/EDMC-FIBO/BE/AllBE-NorthAmerica.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/AllBE.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/MetadataBE.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/Corporations/MetadataBECorporations.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/MetadataBEFunctionalEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/GovernmentEntities/MetadataBEGovernmentEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/MetadataBELegalEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/MetadataBEOwnershipAndControl.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/MetadataBEPartnerships.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/Metadata/BEPrivateLimitedCompanies.rdf
https://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/MetadataBESoleProprietorships.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/AllDER-ReferenceIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/AllDER.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/MetadataDER.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/DerivativesContracts/Metadata/DERDerivativesContracts.rdf
https://www.omg.org/spec/EDMC-FIBO/DER/RateDerivatives/MetadataDERRateDerivatives.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/AllFBC-Europe.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/AllFBC-EuropeAndNorthAmerica.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/AllFBC-NorthAmerica.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/AllFBC-NorthAmericanExamples.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/AllFBC.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/MetadataFBC.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/DebtAndEquities/MetadataFBCDebtAndEquities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FinancialInstruments/MetadataFBCFinancialInstruments.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/FunctionalEntities/MetadataFBCFunctionalEntities.rdf
https://www.omg.org/spec/EDMC-FIBO/FBC/ProductsAndServices/MetadataFBCProductsAndServices.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/AllFND.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/MetadataFND.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Accounting/MetadataFNDAccounting.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/AgentsAndPeople/MetadataFNDAgentsAndPeople.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Agreements/MetadataFNDAgreements.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Arrangements/MetadataFNDArrangements.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/DatesAndTimes/MetadataFNDDatesAndTimes.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/GoalsAndObjectives/MetadataFNDGoalsAndObjectives.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Law/MetadataFNDLaw.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Organizations/MetadataFNDOrganizations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/OwnershipAndControl/MetadataFNDOwnershipAndControl.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Parties/MetadataFNDParties.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Places/MetadataFNDPlaces.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/ProductsAndServices/MetadataFNDProductsAndServices.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Quantities/MetadataFNDQuantities.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Relations/MetadataFNDRelations.rdf
https://www.omg.org/spec/EDMC-FIBO/FND/Utilities/MetadataFNDUtilities.rdf
```

===== [原文第 5 页] =====

```
https://www.omg.org/spec/EDMC-FIBO/IND/AllIND-NorthAmerica.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/AllIND-ReferenceRates.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/AllIND.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/MetadataIND.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/EconomicIndicators/MetadataINDEconomicIndicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/ForeignExchange/MetadataINDForeignExchange.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/Indicators/MetadataINDIndicators.rdf
https://www.omg.org/spec/EDMC-FIBO/IND/InterestRates/MetadataINDInterestRates.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/AllSEC-ReferenceIndividuals.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/AllSEC.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/MetadataSEC.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Debt/MetadataSECDebt.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Equities/MetadataSECEquities.rdf
https://www.omg.org/spec/EDMC-FIBO/SEC/Securities/MetadataSECSecurities.rdf
```

===== [原文第 6 页] =====

版权所有 © 2014-2018，EDM Council, Inc.

版权所有 © 2014-2018，Object Management Group, Inc.

**规范的使用——条款、条件与通知**

本文档中的材料依照下文所载条款、条件和通知，详述一项对象管理组（Object Management Group，OMG）规范。本文档不代表在任何公司产品中实现本规范任何部分的承诺。本文档所含信息可能随时变更，恕不另行通知。

**许可**

上列各公司已向对象管理组（OMG）授予非独占、免版税、已付讫、全球范围的许可，允许其复制和分发本文档、修改本文档并分发修改后版本的副本。上列各版权所有人均已同意：任何人因使用本文所载规范，或使任何计算机软件遵循该规范，而使用了任一此类版权所有人纳入本材料的作品，不应被视为侵犯了该版权所有人在上述材料中的版权。

在遵守下述全部条款和条件的前提下，本规范版权所有人在此授予您一项已付讫、非独占、不可转让、永久、全球范围的许可（不含分再许可的权利），允许您使用本规范来创建和分发基于本规范的软件及专用规范，并依照《版权法》（Copyright Act）的规定使用、复制和分发本规范；但须满足：

(1) 上述版权声明与本许可声明均出现在本规范的任何副本上；

(2) 对规范的使用仅出于信息目的，不将其复制或张贴到任何网络计算机上、不在任何媒体上广播，亦不得以其他方式转售或出于商业目的转让；且

(3) 不对本规范作任何修改。

若您违反上述任何条款或条件，本有限许可自动终止，恕不另行通知。许可终止后，您应立即销毁您持有或控制的任何规范副本。

**专利**

特提请采用者注意：遵循或采用 OMG 规范可能需要使用某项受专利权保护的发明。OMG 不负责识别任何 OMG 规范可能需要何种专利许可，亦不负责对其获知的此类专利的法律有效性或范围进行法律调查。OMG 规范仅具前瞻性与建议性。潜在用户应自行保护自身免受专利侵权责任的损害。

**一般使用限制**

任何对本规范的未经授权使用，均可能违反版权法、商标法以及通信法规与条例。本文档包含受版权保护的信息。保留所有权利（All Rights Reserved）。未经版权所有人许可，不得以任何形式或借助任何手段——图形、电子或机械方式，包括影印、录音、录制磁带或信息存储与检索系统——复制或使用本文中受版权保护的任何部分。

===== [原文第 7 页] =====

**保证免责声明**

虽然本出版物被认为准确，但其按“现状”（AS IS）提供，并可能含有错误或误印。对象管理组与上列公司对本出版物不作任何明示或默示的保证，包括但不限于任何所有权保证、适销性默示保证或特定用途适用性保证。在任何情况下，对象管理组或上列任何公司均不对本文所含错误，或任何用户或任何第三方在提供、履行或使用本材料的过程中发生的直接、间接、附带、特殊、后果性、信赖或补偿性损害（包括利润、收入、数据或使用的损失）承担责任，即使已被告知此类损害的可能性。

使用本规范开发的软件，其质量与性能的全部风险由您承担。本保证免责声明构成授予您的本规范使用许可的必要组成部分。

**受限权利条款**

美国政府对本材料的使用、复制或披露受下列条款约束：DFARS 252.227-7013《技术数据与计算机软件权利》条款 (c)(1)(ii) 项，或 48 C.F.R. 52.227-19《商业计算机软件——受限权利》条款 (c)(1) 与 (2) 项，或如国防部 F.A.R. 补充条例 48 C.F.R. 227.7202-2 及其后续版本所规定，或如《联邦采购条例》48 C.F.R. 12.212 及其后续版本（以适用者为准）所规定。本规范的版权所有人如上所示，可通过对象管理组联系：Object Management Group, 109 Highland Avenue, Needham, MA 02494, U.S.A.。

**商标**

CORBA®、CORBA logos®、FIBO®、Financial Industry Business Ontology®、FINANCIAL INSTRUMENT GLOBAL IDENTIFIER®、IIOP®、IMM®、Model Driven Architecture®、MDA®、Object Management Group®、OMG®、OMG Logo®、SoaML®、SOAML®、SysML®、UAF®、Unified Modeling Language®、UML®、UML Cube Logo®、VSIPL® 和 XMI® 是 Object Management Group, Inc. 的注册商标。

完整商标清单见：https://www.omg.org/legal/tm_list.htm。文中提及的所有其他产品或公司名称仅用于识别目的，且可能是其各自所有者的商标。

**合规**

上列版权所有人确认：对象管理组（以其自身或通过其指定方行事）现在且始终是唯一有权授权计算机软件的开发者、供应商和销售者使用认证标志、商标或其他特殊标识来表明与本材料合规的实体。

依据本许可条款开发的软件，当且仅当其软件合规性在性质上与规范中所述适用一致性点（compliance points）完全匹配时，方可声称与本规范合规（compliance）或一致（conformance）。仅与适用一致性点部分匹配而开发的软件，只能声称“基于本规范”，不得声称与本规范合规或一致。若对象管理组（Object Management Group, Inc.）已实施或批准测试套件，则使用本规范开发的软件只有令人满意地通过该测试套件，方可声称与本规范合规或一致。
===== [原文第 8 页] =====

## OMG 问题报告程序

所有 OMG 规范都须接受持续审查与改进。作为此过程的一部分，我们鼓励读者通过主网页“OMG 规范（OMG Specifications）——报告问题（report an issue）”项下所列的问题报告表单（Issue Reporting Form），报告他们可能发现的任何歧义、不一致或不准确之处。

===== [原文第 9 页] =====

## 目录

1 范围（Scope）…… 1

1.1 概述（Overview）…… 1

1.2 FIBO 的应用与用途 …… 3

1.3 FIBO 概念表述 …… 4

1.3.1 定义 …… 4

1.3.2 定义政策 …… 4

2 一致性（Conformance）…… 5

2.1 概述 …… 5

2.2 模型内容的一致性技术应用 …… 5

2.2.1 评估 FIBO 模型一致性 …… 5

2.3 FIBO 扩展一致性 …… 6

2.3.1 标注 …… 6

2.3.2 模型一致性 …… 6

3 参考文献 …… 9

3.1 规范性参考文献 …… 9

3.2 非规范性参考文献 …… 10

3.3 对已采纳 OMG 规范的更改 …… 10

4 术语与定义 …… 11

5 符号与缩略语 …… 13

5.1 符号 …… 13

5.2 缩略语 …… 13

6 附加信息 …… 15

6.1 如何阅读本规范 …… 15

6.1.1 读者对象 …… 15

6.2 致谢 …… 16

6.3 组织结构 …… 17

6.4 解释模型逻辑 …… 17

6.4.1 引言 …… 17

6.4.2 模型包含什么 …… 18

6.4.3 解释 …… 18

（页脚：Financial Industry Business Ontology (FIBO) 2 — i）

===== [原文第 10 页] =====

6.5 模型记法的逻辑解释 …… 20

6.6 阅读附录 …… 22

6.6.1 解读类表 …… 22

6.6.2 解读类图 …… 26

7 引言（Introduction）…… 31

7.1 本章读者对象 …… 31

7.2 FIBO 背景 …… 31

7.3 使用场景 …… 31

7.3.1 模型驱动开发 …… 32

7.3.2 语义技术开发 …… 32

7.3.3 系统和/或数据源的集成 …… 32

8 架构（Architecture）…… 35

8.1 本体架构与命名空间 …… 35

8.2 模块化结构 …… 35

9 附加元数据 …… 39

9.1 引言 …… 39

9.1.1 元数据标准的使用 …… 39

9.2 “元数据”文件与导入文件 …… 40

9.2.1 模块化结构导入文件 …… 40

9.2.2 元数据文件 …… 40

9.2.3 FIBO 组件元数据 …… 41

9.2.4 元数据本体文件的元数据 …… 43

9.2.5 本体文件元数据 …… 43

9.3 元数据内容 …… 44

9.3.1 规范级元数据 …… 44

9.3.2 领域级、模块级与本体级元数据 …… 45

9.4 本体实体级元数据 …… 46

9.4.1 定义、注释与标签 …… 46

9.4.2 同义术语 …… 46

9.4.3 溯源与交叉引用注释 …… 47

9.4.4 变更管理注释 …… 47

附录 A：本规范组成部分的机器可读文件（规范性）…… 49

附录 B：业务实体 …… 51

（页脚：Financial Industry Business Ontology: (FIBO) 2 — ii）

===== [原文第 11 页] =====

附录 C：集合投资工具 …… 53

附录 D：衍生品 …… 55

附录 E：金融业务与商业 …… 57

附录 F：基础 …… 59

附录 G：指数与指标 …… 61

附录 H：贷款 …… 63

附录 J：证券 …… 65

（页脚：Financial Industry Business Ontology (FIBO) 2 — iii）

===== [原文第 12 页] =====

## 前言

### OMG

对象管理组（Object Management Group, Inc.，OMG）成立于 1989 年，是一个开放成员资格的非营利计算机行业标准联盟，负责制定和维护计算机行业规范，以支持在分布式异构环境中互操作、可移植、可复用的企业应用。其成员包括信息技术供应商、最终用户、政府机构和学术界。

OMG 成员公司遵循一套成熟的开放流程来编写、采纳和维护其规范。OMG 规范实现模型驱动架构（Model Driven Architecture®，MDA®），通过覆盖多种操作系统、编程语言、中间件与网络基础设施以及软件开发环境的全生命周期企业集成方法，使投资回报（ROI）最大化。OMG 的规范包括：UML®（统一建模语言，Unified Modeling Language™）、CORBA®（公共对象请求代理体系结构，Common Object Request Broker Architecture）、CWM™（公共仓库元模型，Common Warehouse Metamodel），以及面向数十个垂直市场的行业特定标准。

有关 OMG 的更多信息见 https://www.omg.org/。

### OMG 规范

如前所述，OMG 规范涉及中间件、建模和垂直领域框架。所有 OMG 正式规范均可从以下 URL 获取：

https://www.omg.org/spec

所有 OMG 正式规范均可从我们的网站免费下载。（实现 OMG 规范的产品由各供应商自行提供。）规范副本有 PostScript 和 PDF 格式，可从上文提及的规范目录获取，或联系对象管理组（Object Management Group, Inc.）：

OMG 总部

109 Highland Avenue

Needham, MA 02494

USA

电话：+1-781-444-0404

传真：+1-781-444-0320

电子邮件：pubs@omg.org

某些 OMG 规范同时也以 ISO 标准形式发布。请查阅 http://www.iso.org

（页脚：Financial Industry Business Ontology: (FIBO) 2 — iv）

===== [原文第 13 页] =====

### 提交背景

本版本的 FIBO 规范取代 FIBO 版本 1 之下的系列规范。此前多个独立的 FIBO 规范（如基础（Foundations）、业务实体（Business Entities）等各一个）所涵盖的主题材料集合，在 FIBO v2 中被标识为领域（Domain），并全部作为本单一 FIBO 规范的组成部分提供，即附录 B 及其后各规范性附录（附录 A 详列作为本规范组成部分的机器可读交付物，与 FIBO v1 的做法相同）。

一般而言，新内容此前已由 EDM Council 在单独的命名空间 spec.edmcouncil.org/fibo 中发布，已经过审查，并且在大多数情况下已开始被金融行业使用。

（页脚：Financial Industry Business Ontology (FIBO) 2 — v）

===== [原文第 14 页] =====

本页有意留白。
===== [原文第 15 页] =====

## 1 范围

### 1.1 概述

FIBO 是对金融行业术语所表示概念的一个模块化形式模型，这些术语见于合同、产品/服务规范以及治理与监管合规文档等正式的金融组织文档，也见于金融行业的数据与报文之中。

金融行业的范围涵盖管理资金的各类组织，包括信用社、银行、信用卡公司、保险公司、消费金融公司、证券经纪公司、投资基金以及部分政府支持企业（government sponsored enterprises），还包括政府本身。

就本规范的范围而言，所定义的金融业包括批发金融（含买方（buy-side）与卖方（sell-side））和零售金融，以及处理这些领域活动的监管机构体系。

在地域上，本规范的范围覆盖全球金融市场，包括西方银行业与伊斯兰银行业的实践和流程。

金融行业所使用的信息在概念上分为：指称性信息（referential information，包括基础、工具与业务实体）、时间敏感概念（temporally sensitive concepts，指其值随时间变化的事物，如价格与收益率，称为市场数据（market data））以及过程相关概念（process related concepts，包括公司行为（corporate actions）及证券发行（securities issuance）等其他过程相关本体）。

**指称性概念**：就指称性信息而言，本规范的范围除与业务实体相关的概念外，还覆盖全部各类金融工具（financial instrument）。金融工具都是某种形式的合同，在语义上以合同及其条款来描述，表示这些合同中所作的承诺。其中既包括可由不同当事方买卖的合同（可转让证券），也包括在当事方之间订立的合同。具体包括：

- 可转让证券（negotiable securities）
  - 股权证券（如股份等），包括公开交易的和私募持有的
  - 债务证券，包括抵押贷款支持证券、贷款支持证券和资产支持证券
  - 认股权类工具（rights instruments）
  - 集合投资工具（集体投资基金及在该类基金中交易的工具）
  - 场外交易的衍生品（exchange traded derivatives，交易所交易衍生品）
- 双边协议（over the counter instruments，场外工具）
  - 场外（OTC）衍生品
  - 场外债务合同（货币市场工具、贷款参与）
  - 贷款合同，包括抵押贷款、零售贷款和公司贷款

**时间相关概念**：随时间取不同值的信息在概念上被单独对待，但仍纳入本规范的范围。这些包括具有过去、当前和预计未来值的金融信息，如价格、收益率与分析数据。其中包括：

- 公开报价的指数与指标
  - 与金融工具相关的指数，如股票指数
  - 反映某一经济体状况的因素的指标（经济指标）
  - 货币之间的汇率
  - 信用指数
  - 其他公开可得或收费的、与金融和经济事务相关的数据

（页脚：Financial Industry Business Ontology (FIBO) 2 — 1）

===== [原文第 16 页] =====

- 证券定价（包括交易所价格、成交价格等）
- 债务的收益率
- 证券分析（analytics），包括
  - 债务分析——久期（duration）、凸性（convexity）等各种测度
  - 收益率曲线以及对价格或价值变动的其他分析测度
- 衍生品定价
- 衍生品分析，统称为“希腊字母”（greeks）
- 一般债务分析，如贷款的净现值（NPV）
- 基金测度与基金分析
- 任何其他对一个工具、一组工具或一个市场提供某种测度的随时间变化的值
- 状态随时间变化的事物的阶段与状态（phase and status），包括
  - 贷款状态
  - 证券交易状态
  - 工具及业务实体的信用评级与信用状态
  - 金融领域中其他有状态事物的状态与阶段概念

**过程相关概念**：本体的使用不限于静态或时间性信息，还能够表示事件、活动和过程的表示，包括证券、贷款及其他金融工具的生命周期、业务流程工作流的正式规范，以及过程定义中所规定事件的发生。其中包括：

- 公司行为与事件
  - 表示业务实体信息或状态变更的事件
  - 表示某证券信息变更的事件（如股票分拆）
  - 要求持有人采取某种行动的公司事件
- 证券发行
  - 股权证券与债务证券各种发行形式的过程定义，例如 IPO（首次公开发行）、债券银团发行、债券拍卖、市政债务发行
  - 资产支持证券和抵押贷款支持证券（机构类与私营标签类）的发行过程

请注意，公司行为与事件范围的主要内容体现在 ISO 15022 与 ISO 20022 公司行为报文标准之中。

**基础概念**：本体的一大特性在于，它以更一般的“事物”范畴为参照来界定具体概念，从而在这些概念之间实现消歧。为支持这一点，本规范的范围包含若干高层概念抽象。其中包括：

- 金融业通用的概念
  - 金融工具通用概念
  - 各种证券或基金概念中引用的概念，如篮子（basket）与资产池（pool）
  - 债务概念及常见合同条款类型（利息条款、还款条款等）
  - 税务、监管、合规及其他治理相关概念，以及负责这些事务的实体

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 2）

===== [原文第 17 页] =====

  - 与金融行业参与方和全球金融体系相关的信息，如批发市场等（交易所、清算所、托管银行等）
  - 零售银行与零售金融概念，包括活期账户、放贷等
  - 会计与报告概念
- 并非金融专有的概念；这些包括但不限于：
  - 定义日期、时间、日历和日程的概念
  - 法律、合同、协议与交易
  - 实体的种类，包括人与组织、法律实体
  - 由角色或其他情境（如职能）定义的事物的概念
  - 地理、地缘政治及其他位置概念
  - 信息的种类：编排、代码与方案、文档、报文等
  - 数学与分析概念，例如与公式、曲线、量和测量有关的概念
  - 其他常见业务抽象，如与任何企业都相关的目标、目的、战略、政策、风险等
  - 事件、活动、过程定义等（发生的事情或预定要发生之事的规定）
  - 业务实体之间的关系，包括所有权与控制关系
  - 一般可复用的关系

FIBO 的范围不包括更基础的概念构件，通常称为“上层本体”（upper ontology）或“顶层本体”（top level ontology）。相反，FIBO 的重点是提供可在实际应用概念中利用上述范围所定义概念的本体。

### 1.2 FIBO 的应用与用途

FIBO 相对于数据、报文或推理元模型的关键优势之一在于，它能够提供牢固植根于金融行业人员所理解和使用的概念的语义锚点（semantic anchor）。FIBO 使逻辑数据模型的创建成为可能，使这些逻辑模型的形式语义源自 FIBO。

FIBO 提供本体以支持语义推理与查询应用。

FIBO 支持对新法规和既有法规进行消歧。只要监管要求可以引用 FIBO 中的形式概念，这些监管要求或其强制报告中引用的术语在语义上就是无歧义的。

FIBO 的一个重要目标是让形式化的业务定义可用于法律文档，例如合同、销售与支付条款和条件、知识产权保护、合规报告；并支撑广告和面向客户的网站中所用的较非正式语言。

本规范中的业务术语与定义可用作一个参照模型（reference model），企业可将自己的专有模型（语义模型或本体）绑定到该模型；同时也可用作所有相关数据模型的目录（catalog）。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 3）

===== [原文第 18 页] =====

### 1.3 FIBO 概念表述

FIBO 概念采用两种形式的定义来编制：

1. 概念的结构化本体规范及其与其他概念的关系，使用网络本体语言（Web Ontology Language，OWL）表示。
2. 自然语言定义，以金融行业的词汇用自然语言表示这些概念。

本规范同时涵盖这些模型以及用于生成和呈现该模型的底层架构。

FIBO 规范分为若干顶层部分，称为“领域”（domain），载于附录 B 至附录 J。“领域”的概念在第 8 章中说明。

#### 1.3.1 定义

人类可读的定义由业务主题专家（subject matter expert，SME）编制并在其参与下完成。部分定义源自行业数据或报文标准中与这些术语对应的数据元素的定义。必要时对这些定义进行了改写，以确保它们描述的是事物或事实本身，而不是关于这些事物或事实之数据的数据元素；随后由行业主题专家进行审查，以确保此类改写准确把握了业务概念的含义。当数据标准或报文标准中的定义不完整、依赖具体情境或同义反复时，由参与这些审查的行业主题专家重新拟定定义，或提出并采用第三方定义。

#### 1.3.2 定义政策

某些情况下，定义取自第三方来源。为 FIBO 行业术语确定定义的政策如下（在未来的迭代和扩展中仍将如此执行）：

FIBO 定义的引用来源仅限：任何 ISO 标准、任何 OMG 标准、任何其他标准（如 FpML、GLEIF、ISDA、CFTC、OFR、FINRA）、任何政府文档/网站/法律（美国的以 .gov 结尾），包括欧盟（europa.eu），以及允许自由引用的学术站点。未引用上述来源的既有定义将随着 FIBO 的更新而被弃用。

FIBO 引用将基于 IEEE 引用格式。IEEE 参考文献引用指南见：

https://ieee-dataport.org/sites/default/files/analysis/27/IEEE%20Citation%20Guidelines.pdf。

对在线、印刷、个人及其他所有参考文献均将遵循 IEEE 引用格式。

在所有情况下，定义的来源或其所改编自的来源都记录在该概念的注释元数据中。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 4）

===== [原文第 19 页] =====

## 2 一致性

### 2.1 概述

本章为下列类型的制品（artifact）定义一致性点（conformance point）：

- FIBO 的扩展（extension）
- FIBO 的技术应用，如逻辑数据模型、XML 模式（schema）、操作性本体、代码及其他技术制品
- 数据一致性

FIBO 内容的技术应用的一致性是最重要的一致性点，因为它触及的核心问题是：遵循 FIBO 所定义的本体究竟意味着什么。相较而言，扩展与表示的一致性虽然仍然重要，但属于次要关切。

### 2.2 模型内容的一致性技术应用

FIBO 内容的技术应用是指声称遵循 FIBO 的逻辑数据模型、XML 模式、操作性本体、代码制品及其他技术制品。

#### 2.2.1 评估 FIBO 模型一致性

设某技术应用包含一组信息元素，其中部分元素与 FIBO 中的概念相对应，则当且仅当满足下列条件时，该应用是 FIBO 模型一致（FIBO Model Conformant）的：

- 这些信息元素中至少有一个对应于其声称一致的那个 FIBO 本体中的概念。
- 该应用不允许存在这样的实际数据：它们不能构成上述对应 FIBO 概念的有效实例集合。换言之，若将这些数据表示为对应 FIBO 概念的一组个体（individual），则它们将构成一个无矛盾的有效 FIBO 模型。

信息元素可以带有附加信息，或比 FIBO 中的相应元素受到更多约束，这是允许的。

##### 2.2.1.1 完全 FIBO 模型一致性

若某技术应用对 FIBO 本体的完整集合满足 FIBO 模型一致，则该应用满足完全 FIBO 模型一致性（Full FIBO Model Conformance）。

##### 2.2.1.2 FIBO 本体模型一致性

若某技术应用对某一特定 FIBO 本体满足 FIBO 模型一致，则该应用对该特定本体满足 FIBO 本体一致性（FIBO Ontology Conformance）。因此，附录 B 及其后各附录中的每个领域都分别构成一个独立的一致性点。

##### 2.2.1.3 FIBO 领域模型一致性

若某技术应用对某一特定 FIBO 领域满足 FIBO 模型一致，则该应用对该领域中所有本体满足 FIBO 本体一致性。因此，附录 B 及其后各附录中的每个领域都分别构成一个独立的一致性点。

##### 2.2.1.4 FIBO 模块模型一致性

若某技术应用对某一特定 FIBO 模块满足 FIBO 模型一致，则该应用对该模块中所有本体满足 FIBO 本体一致性。因此，附录 B 及其后各附录中每个领域的每个模块都分别构成一个独立的一致性点。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 5）

===== [原文第 20 页] =====

### 2.3 FIBO 扩展一致性

本一致性点定义适用于对模型内容进行本地使用的扩展。对每个对 FIBO 本体进行扩展的本体，可声称下列一致性点：

- **FIBO 全量扩展（FIBO-Full Extension）在 OWL 中**：满足 FIBO 扩展一致性（见下文）及 OWL2 一致性

反过来，技术应用要声称 FIBO 扩展一致性，必须同时满足 FIBO 模型一致性（见 2.2.1）。声称 FIBO 扩展一致性的本体还必须满足以下三个子节中与标注（labeling）、模型一致性和与主题材料关系相关的规则。

#### 2.3.1 标注

所有命名模型构造均须提供面向业务的标签。这些标签必须符合下列正式要求：

- 标签应使用正常的英文表达，包括空格和标点，除专有名词外一律小写。
- 标签应表示一个通俗英文名称（采用美式英语拼写），即金融业对该概念最常用的名称。
- 标签不必在整个模型中唯一，但在现实可行的场合应当唯一，并且在任何单个本体文件内必须始终唯一。
- 至少应有一个面向业务的标签，其形式不是首字母缩略词也不包含缩略词（包括业务缩略词）。

#### 2.3.2 模型一致性

推理（reasoning）是推理引擎评估本体及相关知识库中所作逻辑断言的机制。逻辑断言（logical assertion）只是声明某一前提为真的显式陈述。这些断言合在一起构成一个逻辑理论，而一个一致的理论（consistent theory）是不包含任何逻辑矛盾的理论。这意味着，至少存在该理论的一种解释，使其中所含全部公理均可证为真。FIBO 本体中所表达的逻辑断言已使用多个专为支持 OWL 2 而设计的推理引擎进行了检查，包括内部逻辑一致性（即单个本体内部的一致性）检查，以及连同导入闭包（imports closure）的逻辑一致性检查（即除所论单个本体中的公理外，还包括任何被导入本体中的全部公理在内的一致性）。

任何 FIBO 扩展要保持一致，除须按 OWL 规范在语法上正确外，还必须验证其在逻辑上是一致的（内部一致以及就导入而言一致）。可用于验证 OWL 2 本体逻辑一致性的推理引擎示例，在维基百科的一篇文章中有所讨论（脚注 1：http://en.wikipedia.org/wiki/Semantic_reasoner）。OMG 本体特别兴趣组（ontology@omg.org）的成员也可就可能协助 FIBO 用户验证其扩展的工具提出建议。

除逻辑一致外，一致的 FIBO 扩展还必须是它所导入的每个 FIBO 本体的保守扩展（conservative extension），即该扩展不得证明关于被导入本体中所定义概念的新的逻辑断言。更形式化地说：任何仅涉及某个被导入 FIBO 本体词汇表之概念的逻辑断言，在某个一致的扩展中可证，当且仅当其在被导入本体中可证。此条件确保一致的 FIBO 扩展使用被导入 FIBO 本体中定义的概念而不通过收窄或约束来改变其含义，并支持一致 FIBO 扩展之间的可组合性。与逻辑一致性一样，推理器可用于验证某 OWL2 本体是被导入本体的保守扩展，但一般而言它是一个

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 6）

===== [原文第 21 页] =====

更困难的问题，因此推理器判定它需要更长的时间。诸如禁止对被导入概念施加限制之类的务实准则有助于确保扩展是保守的，但一般而言，仍可能以隐微的方式间接约束被导入的概念，因此应使用推理器来验证一致性。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 7）
===== [原文第 22 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 8）

===== [原文第 23 页] =====

## 3 参考文献

### 3.1 规范性参考文献

下列规范性文献通过本正文的引用而成为本规范的条款。对于注明日期的参考文献，其后对这些出版物的任何修正或修订均不适用。

| 参考文献 | 描述 |
|---|---|
| [Dublin Core] | DCMI Metadata Terms, Issued 2013-06-14 by the Dublin Core Metadata Initiative. Available at http://www.dublincore.org/documents/dcmi-terms/ |
| [ISO 4217a] | ISO 4217 Codes for the representation of currencies and funds, Seventh edition, 2008-07-15 |
| [ISO 4217b] | ISO 4217 Currency and funds code list, 2014-03-28 |
| [LCC] | OMG Languages, Countries and Codes Specification formal/17-12-07. Available at https://www.omg.org/spec/LCC/ |
| [MOF Core] | Meta Object Facility (MOF™) Core, v2.4.1. OMG Available Specification, formal/2011-08-07. Available at https://www.omg.org/spec/MOF/2.4.1/ |
| [XMI] | XML Metadata Interchange Specification, v2.5.1. OMG Available Specification, formal/2015-06-07. Latest version available at https://www.omg.org/spec/XMI/ |
| [ODM 1.1] | Ontology Definition Metamodel™ (ODM™). Available at http://www.omg.org/spec/ODM/ |
| [OMG AB Specification Metadata] | OMG Architecture Board recommendations for specification of ontology metadata, Available at http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| [OWL 2] | OWL 2 Web Ontology Language Quick Reference Guide (Second Edition), W3C Recommendation 11 December 2012. Available at http://www.w3.org/TR/2012/REC-owl2-quick-reference-20121211/. |
| [RDF 1.1] | RDF 1.1 Concepts and Abstract Syntax, W3C Last Call Working Draft. Latest version Available at http://www.w3.org/TR/2013/WD-rdf11-concepts-20130723/ |
| [RDF Concepts] | Resource Description Framework (RDF): Concepts and Abstract Syntax. Graham Klyne and Jeremy J. Carroll, Editors. W3C Recommendation, 10 February 2004. Latest version is available at http://www.w3.org/TR/rdf-concepts/. |
| [RDF Schema] | RDF Vocabulary Description Language 1.0: RDF Schema. Dan Brickley and R.V. Guha, Editors. W3C Recommendation, 10 February 2004. Latest version is available at http:// www.w3.org/TR/rdf-schema/ |
| [SKOS] | SKOS Simple Knowledge Organization System Reference, W3C Recommendation 18 August 2009. Available at http://www.w3.org/TR/2009/REC-skos-reference-20090818/ |
| [UML2] | Unified Modeling Language™ (UML®). Available at https://www.omg.org/spec/UML |
| [Unicode] | The Unicode Standard, Version 3, The Unicode Consortium, Addison-Wesley, 2000. ISBN 0-201-61633-5, as updated from time to time by the publication of new versions. (See http:// www.unicode.org/unicode/standard/versions/ for the |

（页脚：Financial Industry Business Ontology (FIBO) 2 — 9）

===== [原文第 24 页] =====

| 参考文献 | 描述（续） |
|---|---|
| [Unicode]（续） | latest version and additional information on versions of the standard and of the Unicode Character Database). |
| [UTF-8] | RFC 3629: UTF-8, a transformation format of ISO 10646. F. Yergeau. IETF, November 2003, http://www.ietf.org/rfc/rfc3629.txt |
| [W3C Datatypes in RDF and OWL] | XML Schema Datatypes in RDF and OWL, W3C Working Group Note 14 March 2006, Available at http://www.w3.org/TR/2006/NOTE-swbp-xsch-datatypes-20060314/ |
| [XML Schema Datatypes] | XML Schema Part 2: Datatypes. W3C Recommendation 02 May 2000. Latest version is available at http://www.w3.org/TR/xmlschema-2/ |

（此表接续上页 [Unicode] 条目。）

### 3.2 非规范性参考文献

下列说明性文献在本正文或附录的若干部分中被引用：

| 参考文献 | 描述 |
|---|---|
| [DL Handbook] | The description logic handbook: theory, implementation, and applications Cambridge University Press New York, NY, USA ©2003 Available at: https://dl.acm.org/citation.cfm?id=885746 |
| [FpML] | Financial products Markup Language – www.fpml.org |
| [ISO 1087] | ISO 1087-1:2000 Terminology — Vocabulary — Part 1: Theory and application |
| [ISO 15022] | https://www.iso20022.org/15022/iso-15022-home |
| [ISO 20022] | www.iso20022.org |
| [SMIF RFP] | Semantic Information Modeling for Federation (SIMF) RFP. Object Management Group, ad/11-12-10. Available at: https://www.omg.org/cgi-bin/doc?ad/11-12-10 |
| [SMIF] | Semantic Modeling for Information Federation. Object Management Group, adtf/2016-12-01. Available at http://smif.modeldriven.org/SMIFSubmissionMasterDocument.pdf All materials available at: http://smif.modeldriven.org/ |
| [UMLCMP] | UML Concept Modeling Profile. Available at: http://spec.edmcouncil.org/UMLCMP/index.html |

### 3.3 对已采纳 OMG 规范的更改

本规范不更改或取代任何 OMG 规范。本规范使用源自 [SMIF] 提交草案规范的概念建模档案（Concept Modeling Profile）[UMLCMP]。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 10）

===== [原文第 25 页] =====

## 4 术语与定义

就本规范而言，适用下列术语和定义。

**内容（Content）**

定义：主题材料（subject matter）或元内容（meta-content）。

**业务主题材料（Business subject matter）**

定义：定义并描述企业在经营性业务过程中必须打交道的人（及其所扮演的角色）、组织和其他事物的种类的主题材料，不论这些内容以何种形式呈现给组织中的人员（例如文本文档、网页、音频广播）。

示例：业务概念，例如：OTC 衍生品、营业日（business day）。

示例：业务概念之间的关系，例如：互换交易有 ISDA 确认函（ISDA confirmation）。

示例：约束，例如：每份 ISDA 确认函对应恰好一笔互换交易。

示例：描述，例如：ISDA 是 OTC 衍生品市场参与方中最大的行业组织。

示例：业务流程（以业务概念定义），例如：若争议方（Disputing Party）对合格履约保障品（Eligible Credit Support）任何转移的价值提出合理争议，则该争议方应不迟于随后的当地营业日（Local Business Day）收市时通知另一方。

注：业务主题材料主要关于事物的种类，但可在三种角色下包含个体（individual）：(1) 作为主题材料中引用的独一无二之物，如 ISDA、《多德-弗兰克法案》、欧共体条约；(2) 作为由枚举定义的类型，如某交易业务开立账户所用的货币；(3) 出现在示例中。

注：业务主题材料通常按业务管辖领域（或类似范围）划界，例如衍生品交易——该业务主题材料即关于衍生品交易业务。企业的其他职责领域有不同的主题材料。例如，IS（信息系统）部门的主题材料包括经营性业务（包括衍生品交易）中事物的信息模型；财务部门的主题材料包括经营性业务中事物的财务模型。

**模型论一致性（Model-Theoretic Conformance）**

定义：某模型与关于其意图建模什么以及意图如何建模的某种理论相一致的具体方式。

**本体（Ontology）**

定义：概念化（conceptualization）的形式化。就本规范而言，该形式化采用 OWL，并以 ODM 作为呈现手段；该概念化即业务主题材料的概念化。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 11）

===== [原文第 26 页] =====

**关系属性（Relationship Property）**

定义：参照某一其他事物类来定义的某事物类的属性。

**简单属性（Simple Property）**

定义：参照某一数据类型（datatype）来定义的某类的属性。

**主题材料（Subject matter）**

定义：关于论域（universe of discourse）中事物的信息；构成口语、书面语或艺术表达之基础的本质性事实、数据或观念；通常指（尤其是艺术或文学作品的）实质内容，以区别于其形式。

**词汇表（Vocabulary）**

定义：一组词，其中每个词都给出一个或多个形式定义，这些定义适用于该词所指称的有意义概念。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 12）

===== [原文第 27 页] =====

## 5 符号与缩略语

### 5.1 符号

本规范未引入任何符号。

### 5.2 缩略语

本规范全文使用下列缩略语：

- OWL – Web Ontology Language（网络本体语言）
- ODM – Ontology Definition Metamodel（本体定义元模型）
- RDF – Resource Definition Framework
- SME – Subject Matter Expert（主题专家）
- SMIF – Semantic Modeling for Information Federation（信息联邦语义建模）
- UML – Unified Modeling Language（统一建模语言）
- URI – Uniform Resource Identifier（统一资源标识符）
- URL – Uniform Resource Locator（统一资源定位符）
- XMI – XML Metadata Interchange（XML 元数据交换）
- XML – eXtensible Markup Language（可扩展标记语言）

仅在本规范各附录中使用的其他符号和缩略语在相应附录中给出。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 13）

===== [原文第 28 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 14）
===== [原文第 29 页] =====

## 6 附加信息

### 6.1 如何阅读本规范

#### 6.1.1 读者对象

本规范的读者对象包括：

- 标准制定社群
- 金融行业业务社群
- 监管社群
- 技术架构师
- 语义建模者

每一章开头都有一句话指明该章的预期读者。该章的语言随后针对来自该读者群的读者作恰当表述。凡未标明“预期读者”之处，该章内容意在使所有一般读者都能理解。

##### 6.1.1.1 标准制定社群

该读者群应能理解并验证本规范阐述模型内容生产与维护安排的方式。

##### 6.1.1.2 金融行业业务社群

本规范包含旨在供业务主题专家使用的类图和报告的描述。本节和“阅读附录”一章（第 6.6 节）是仅有的面向业务主题专家的内容。

##### 6.1.1.3 监管社群

同金融行业业务社群。

##### 6.1.1.4 技术架构师

这些读者包括但不限于：

- 工具供应商和开发者
- 其他内容提供方/增强内容提供方
- 业务分析师——在现场使用该模型的任何人，无论其是建模人员、元数据分析师等
- 技术管理层

“架构”一章的大部分内容意在供上述读者群以及“语义建模者”读者群阅读和理解。

##### 6.1.1.5 语义建模者

本规范中的大部分内容意在供语义建模者阅读和理解，其中包括“一致性”章（第 2 章）和“架构”章（第 8 章）。

语义建模者读者群不同于技术读者群，尽管有些人可能兼具两方面的技能。本规范中面向语义建模读者的章节，不要求读者接受过任何形式化技术培训即可理解并据其内容行事。这些章节确实要求对语义学和形式逻辑有清晰的理解。并不必然期望技术读者能够阅读并理解语义建模材料的全部内容。还应注意，在某些技术环境中具有特定含义的术语，对语义建模读者群可能具有不同（或往往只是微妙不同）的含义。在语义和技术两类读者群都是预期读者的地方，本规范已注意尽量使用所有适用的术语，并对在这两类读者群中有多种不同用法的词加以限定。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 15）

===== [原文第 30 页] =====

### 6.2 致谢

提交本规范的组织如下：

- 企业数据管理协会（Enterprise Data Management Council，EDM Council）

下列公司在内容和架构的开发中提供了重要的专业知识和资源：

- Adaptive Inc.
- Australia and New Zealand Banking Group
- AVOX/DTCC
- Bank of America
- Barclays Capital
- BBH
- Bloomberg
- Business Semantics
- CIBC
- Citigroup Inc.
- Credit Suisse Group AG
- CUSIP
- The Federal National Mortgage Association（联邦国民抵押贷款协会，Fannie Mae）
- David Frankel Consulting
- FacetApp
- Fidelity
- GoldenSource Corporation
- HSBC Holdings plc
- Hypercube Ltd.
- JPMorgan Chase & Co.
- The Manufacturers Life Insurance Company
- Michigan State University
- Model Driven Solutions
- Model Systems
- Morgan Stanley
- MphasiS
- National Australia Bank
- No Magic

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 16）

===== [原文第 31 页] =====

- Nomos Software
- Nordea Bank
- Oakland University
- OntoAge
- OpenFinance
- PricewaterhouseCoopers LLP
- Revelytix
- Sallie Mae
- SAP
- Semantic Arts
- State Street
- Sungard
- SWIFT
- Tahoe Blue
- Thematix Partners LLC
- Thomson Reuters
- UBS AG
- University of British Columbia
- University College Cork
- Wells Fargo
- Wizdom Systems, Inc.

### 6.3 组织结构

在本规范的语境中，模块（module）是一组本体的集合，作为某一领域（domain）相对于该领域命名空间（例如 FND）的组件加以组织，从文件管理角度看则是一个文件夹。本规范中每个模块都包含一个或多个本体。对每个领域和模块，都有一个“元数据（metadata）”本体文件，以某个命名个体（named individual）——即该领域或模块——的元数据形式提供关于该领域或模块的元数据。给定模块中的每个主本体都定义为一个 OWL 文件，“元数据”文件亦然。

### 6.4 解释模型逻辑

预期读者：业务主题专家（Business Subject Matter experts）

#### 6.4.1 引言

本模型旨在供掌握相关主题知识的业务领域专家阅读和理解。理解它不需要建模理论、技术建模语言、技术开发或数据建模方面的知识。

解释模型内容需要具备以下知识：

- 集合论（set theory）
- 业务（商业、法律、金融）

（页脚：Financial Industry Business Ontology (FIBO) 2 — 17）

===== [原文第 32 页] =====

#### 6.4.2 模型包含什么

本规范所述的模型包含称为“类（Class）”的元素，表示某个现实或可能世界中的事物范畴；以及关于这些事物的“属性（Property）”，表现为某一类事物与另一类事物之间、或某类事物与某种数据（称为“数据类型（datatype）”）之间的关系。类和属性至少都含有所代表术语的定义，此外还有关于用法、审查历史、术语和定义来源等的信息。

以这种逻辑表示的模型可用描述逻辑（Description Logic，DL）来描述，并可使用概念建模档案（Concept Modeling Profile）[UMLCMP] 或本体定义元模型（Ontology Definition Metamodel）[ODM] 在 UML 工具中表示，还可用网络本体语言 [OWL] 进行文本序列化。

这些模型的解释依赖“开放世界假设”（Open World Assumption，OWA）。这是使用网络本体语言（OWL）的一个后果，也是本体模型的共同特征，因为本体模型关注的是世界中事物的语义，而非可得的数据。这种解释模型的方式是说：缺乏关于某事物的具体数据并不意味着该事物或该数据不存在（缺乏证据不构成不存在之证据）。这与大多数数据模型借以解释的封闭世界假设（closed world assumption，CWA）形成对照，后者假定数据是完备的。

这些概念在以下各子节中说明。

#### 6.4.3 解释

模型传达“类”（事物范畴）和“属性”。属性有两种形式：

- “对象属性（object property）”：这是关于某事物的陈述，以另一事物来表述，而那另一事物同样被表述为一种“事物（Thing）”。
- “数据属性（datatype property）”：这是关于某事物的陈述，以某种简单的信息类型来表述，例如文本条目、是/否回答、日期、数字以及文本信息的选择集。

此外，还有表示其他集合论概念的关系，尤其是逻辑并集、逻辑交集和互斥。

每个类还有一个“子类（sub class）”关系，含义是“是一个（is a）”，在多数类图上通常显示为封闭的向上箭头。该关系表明非箭头端的事物是箭头端事物的“一种”。

大多数类以称为“限制（restriction）”的逻辑语句来定义。限制给出世界中某事物被视为该类成员的一个条件（通常是必要且充分条件，有时仅是充分条件）。限制的表述依据是该类对某属性的拥有，以及该属性适用于该类成员时的性质——例如，给定类的任何成员是否必然具有某属性、是否必须只取来自给定类或类集的值、是否必须处于特定数值界限之内等等。这些限制每一个都可用形式描述逻辑（DL）表达，可反映为 OWL 模型语法，并能在 FIBO 模型的图示视图上表示。例如，在 DL 中它们分别称为存在限制、全称限制和基数限制。基数限制可以参照某个类加以限定（qualified），也可以不加限定（unqualified）。

##### 6.4.3.1 类

类是一种集合论构造。类被定义为按对某类事物给出的断言（属性及属性限制）来确定的一组个体。集合成员资格的含义是：世界中任何使所述事实为真或适用的个体，都是该集合的成员。从逻辑理论的角度看，这些集合大多是内涵地（intensionally）定义的（译注：原文作 intentionally，应为 intensionally）。在某些情况下，FIBO 将一个集合显式定义为其成员的列表（用逻辑理论的术语说，即外延定义（extensional definition））。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 18）

===== [原文第 33 页] =====

##### 6.4.3.2 子类或“是一个”关系

除少数例外，模型中的每个类都是一个或多个类的子类。类与其子类所属的类之间的关系可解释为“是一个（is a）”形式的关系，意思是：显示有子类关系的事物，是该关系箭头所指事物的一种。

该关系正式表明：拥有此子类关系的类继承相关类的全部事实。此外，该关系是传递性的。例如，若股份是一种证券，且证券是一种可转让合同，则股份是一种可转让合同。

此类关系构成一个正式的继承结构，称为分类体系（Taxonomy）。这种意义上的分类体系可以是单继承（技术模型设计中常见）或多重继承。FIBO 模型中为多重继承，意即事物类型（如合同类型）可以以一种以上的方式分类。因此，例如，利率互换既是一种互换，也是一种利率衍生品。

作为多重继承的例子，可以说在林奈物种分类体系中，鲸是哺乳动物；同时还可以按栖息地建立一套分类，据此鲸也可以是海洋动物。

##### 6.4.3.3 对象属性

对象属性（Object Property）被定义为以与另一类事物的关系来表述的属性。

对象属性符合“主语—谓语—宾语”的形式，其中主语是关系源头的那个事物类，宾语是关系所指的事物，谓语则是属性本身。

关于这些对象属性还有一些附加信息，例如它们是否对称、是否传递等。这些对对象属性的细化的使用和解释超出了本解释性子节范围。

##### 6.4.3.4 数据属性

数据属性（Datatype Property）是关于某类事物的断言，以某种简单的信息类型来表述。

可对其断言简单属性的信息类型有：

- 字符串（文本）
- 十进制（数字）
- 整数（完整数字）
- 布尔值（是/否）
- 枚举数据范围（文字描述的选择集）

##### 6.4.3.5 逻辑并集

逻辑并集（logical union）表明：任何属于构成该并集的任一类事物成员的个体，都是该并集的成员。

对象属性可以引用并集，就像引用其他事物类一样。

并集没有名称或定义。在业务概念必然是逻辑并集的场合，会定义一个命名类，并与相应并集建立等价类关系。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 19）

===== [原文第 34 页] =====

##### 6.4.3.6 互斥（不相交）类

鉴于每个事物都是由其属性定义的潜在成员集合，如果为一个集合断言的属性与为另一个集合断言的属性并不互斥，那么世界中的任一事物就可能被定义为多个集合的成员。

当一个集合的成员资格必然排除另一集合的成员资格（即一个集合的定义特意排除另一集合的成员）时，这在类之间表示为一种逻辑关系，称为“不相交于（disjoint with）”关系。

在未指明类互斥（且其父类也不互斥）的情况下，任何个体都可以同时属于两个类（即两组成员事物）。

##### 6.4.3.7 属性间的子属性关系

属性也像类那样排布在层次结构中。当一个属性意在表示对某个更一般属性的较窄但相关的关系时，用“子属性于（sub property of）”关系表示。该关系中命名的属性表示更一般的含义，以此方式标注的属性表示同一含义的较窄定义。

##### 6.4.3.8 逆关系

模型中的属性都是单向的，因为它们被表述为“主语—谓语—宾语”三元组。而在业务领域中，一类事物与另一类事物之间在两个方向上都可能存在有意义的术语和定义（例如“客户拥有账户”与“账户属于客户”）。

当模型中包含具有这种逆向关系的属性时，建模为“逆于（inverse of）”断言。

##### 6.4.3.9 选择列表（文本型）

某些情况下，一个属性可以取一组可能字面值（literal）之一，例如文本值。虽然这在数据模型中很常见（以枚举形式给出），但数据模型中给出枚举的大多数场合，在本模型中或建模为一组类，或建模为同一类的一组个体。

在模型语义确实要求枚举字面值的少数场合，以枚举数据范围（enumerated data range）给出。

##### 6.4.3.10 个体的选择集

这是显式列出其成员的一个类或一组事物（用理论术语说，即该类的外延定义）。

如上所述的外延式事物集合（也称为枚举（enumeration）——与数据枚举不同）采取命名类加一组以该类为类型的个体（Individual）的形式。

### 6.5 模型记法的逻辑解释

本规范所含类图意在符合概念建模档案（Concept Modeling Profile）[UMLCMP]，包括所提供类图中使用的一整套 UML 构造型（stereotype）和图形记法。用于表示描述逻辑表达式的文本记法（即类表中包含本体细节的“类表达式（Class Expression）”栏中的那些表达式）在前述各章已有描述，其含义结合《描述逻辑手册》[DL Handbook] 所定义的记法在下面表 6-1 中说明。注意，这并不求全，只包括 FIBO 规范中使用的主要模式，尤其是属性限制方面的模式。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 20）

===== [原文第 35 页] =====

**表 6-1 描述逻辑表达式记法**

| 构造 | 逻辑解释 | DL 记法 |
|---|---|---|
| **布尔连接词与枚举** | | |
| 交集（intersection） | 两个类的交集恰由那些同时是这两个类的实例的个体组成。 | C ∩ D |
| 并集（union） | 两个类的并集包含至少属于其中一个类的每一个个体。 | C ∪ D |
| 枚举（enumeration） | 枚举通过枚举其全部实例来定义一个类。 | oneOf (i1, i2, i3, … in) |
| **属性限制** | | |
| 全称量化（universal quantification） | 全称量化用于描述这样一个类：其全部相关个体都必须是给定类的实例（即 OWL 中的 allValuesFrom）。图示中：无名称的 {redefines}。 | ∀R.C，其中 R 是关系（属性），C 是约束全部相关个体取值的类 |
| 存在量化（existential quantification） | 存在量化用于把一个类定义为经由某特定属性与至少一个某类实例相连的全部个体的集合（即 OWL 中的 someValuesFrom）。图示中：无名称的 {subsets}。 | ∃R.C，其中 R 是关系（属性），C 是约束相关个体某些取值的类 |
| 个体值（individual value） | 个体值限制用于描述与某一特定个体相关的个体所构成的类（即 OWL 中的 hasValue）。图示中：带个体取值范围的 {redefines}。 | ∀R.I，其中 R 是关系（属性），I 是个体 |
| 精确基数（exact cardinality） | 基数（数量）限制通过限制角色（关系，在 OWL 中为属性）填充子（filler）集合的基数来定义类。精确基数限制把可能填充子的基数恰好限制为指定数目。图示中：端点上的多重性（multiplicity）。 | = n R（非限定限制）；= n R.C（限定限制，即对类 Class 或数据范围 DataRange 限定） |
| 最大基数（maximum cardinality） | 最大基数限制把可能填充子的基数至多限制为指定数目（含该数目）。图示中：端点上的多重性。 | ≤ n R（非限定限制）；≤ n R.C（限定限制） |
| 最小基数（minimum cardinality） | 最小基数限制把可能填充子的基数至少限制为指定数目（含该数目）。图示中：端点上的多重性。 | ≥ n R（非限定限制）；≥ n R.C（限定限制） |
| **类公理** | | |
| 等价类（equivalent classes） | 若两个类包含完全相同的个体，则视之为等价。 | ≡ C |
| 不相交类（disjoint classes） | 不相交意味着一个类的成员资格明确排除另一类的成员资格。图示中：带 <<disjointWith>> 标签的虚线箭头。 | ¬ C |

如上一节所述，限制显示为关联元素（带箭头的连线），其中关联端没有名称。带有 {subsets propertyName} 标示的命名关联是指示属性的子属性。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 21）

===== [原文第 36 页] =====

对 FIBO 中规定的绝大多数属性限制而言，这些限制被定义为类成员资格的必要条件（necessary condition）而非充分条件（sufficient condition）。因此，各表默认以必要条件为常态，仅当某限制施加充分条件时才会予以说明。

### 6.6 阅读附录

本规范包含若干附录。其中第一个（附录 A）描述随 FIBO 交付的各类规范性与说明性制品，而附录 B 及其后各附录以类图和表格报告的形式描述模型内容。每个 FIBO 领域各有一个附录。这些附录意在供 FIBO 规范的潜在用户阅读，因此面向技术架构师和语义建模者读者群撰写。除附录 A 外，各附录中的全部材料均为规范性的，惟各类图除外，类图是说明性的。

#### 6.6.1 解读类表

**类表达式（Class Expressions）栏：**

在每个本体的章节中，题为“类表达式（Class Expressions）”的栏给出每个类的逻辑表达式。这些表达式以接近“自然语言”的形式呈现，直接从模型的 OWL 生成。自然语言表达式代表底层的 OWL 表达式，说明如下。

**属性名称拆分以适应自然语言：**

某些情况下，属性的动词会被拆开，以便更自然地使用自然语言，如下例所示：“has”与“capacity”之间出现的“some”反映的是一个名为 hasCapacity 的属性带有 someValuesFrom 限制。动词“has”和“is”用于实现这种谓词名称拆分。

`has some capacity that is a signatory capacity`

**子类关系**：RDF 的 subClassOf 关系用如下措辞表示：

`A sub class of [Class].`

示例：

`A sub class of formal organization.`

在 OWL 中，这表示表中该行所述类具有 rdfs:subClassOf [Class] 关系。

**限制**：包括存在限制（在 OWL 中为 someValuesFrom）、全称限制（allValuesFrom）和基数限制。当基数限制涉及对某类或数据类型的引用时，为限定（qualified）限制，否则为非限定限制。

对各类限制的解释如下：

存在限制（someValuesFrom）体现为如下风格的措辞：

`some [property] that is a [Class]`

或在动词拆分时：

`it has/is some [property] that is a [Class]`

这对应于下列 OWL 关系：受限制的 OWL 类是具有属性 [property] 的事物集合的成员，且该属性必须存在至少一次取值来自类 [Class] 的出现。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 22）

===== [原文第 37 页] =====

这反映 OWL 中的下列语句：

`Restriction onProperty [property] someValuesFrom [Class]`

示例：

`it has some objective that is a business objective`

（注意，本例中的谓词名为 hasObjective，使用了上文所述的属性名拆分技术。）

全称限制（allValuesFrom）体现为如下风格的措辞：

`only [property] a [Class]`

或在动词拆分时：

`it has/is only [property] a [Class]`

这反映 OWL 中的下列语句：

`Restriction onProperty [property] allValuesFrom [Class]`

示例：

`it is only conferred by of a court of law`

（再请注意，上例中的动词 isConferredBy 被拆分。）

**基数限制**

最小基数限制体现为如下风格的措辞：

`it [property] at least [n] [Class](s)`

或在动词拆分时：

`it has/is [property] at least [n] [Class](s)`

这反映 OWL 中的下列语句：

`Restriction onProperty [property] onClass [Class] minQualifiedCardinality=n`

若为非限定，则：

`Restriction onProperty [property] minCardinality=n`

示例：

`it governs at least 2 federal state(s)`

最大基数限制体现为如下风格的措辞：

`it [property] at most [n] [Class](s)`

或在动词拆分时：

`it has/is [property] at most [n] [Class](s)`

其效果为：

`Restriction onProperty [property] onClass [Class] maxQualifiedCardinality=n`

（页脚：Financial Industry Business Ontology (FIBO) 2 — 23）

===== [原文第 38 页] =====

若为非限定，则：

`Restriction onProperty [property] maxCardinality=n`

示例：

`it has at most 1 legal form that is a entity legal form`

这反映 OWL 中的下列语句：

`Restriction onProperty hasLegalForm onClass EntityLegalForm maxQualifiedCardinality=n`

（注意，本例再次使用拆分属性名“has legal form”的技术，以反映表达该公理时所用的自然语言。）

精确基数限制体现为如下风格的措辞：

`exactly [n] [property] that is a [Class]`

或在动词拆分时：

`it has/is exactly [n] [property] that is a [Class]`

这对应于带特定数值的 OWL 基数限制。

这反映 OWL 中的下列语句：

`Restriction onProperty [property] onClass [Class] qualifiedCardinality=n.`

若为非限定，则：

`Restriction onProperty [property] cardinality=n`

注意：词序可以围绕属性动词拆开，以获得更自然的语言表达，如前文所述，亦如下例所示，其中属性为 hasIdentity。

示例：

`it has exactly 1 identity that is a natural person`

（注意，本例中属性名 hasIdentity 被拆分。）

**最小 0 基数限制**

基数限制的一种特殊用法是当基数给定为最小为零（min 0）时，这在 OWL 中没有逻辑效果。出现这种情况时，应将该模型理解为：受此限制的类通常会有该给定属性的某种出现，但该属性并不需要出现即可定义该类。

示例：

`it holds at least 0 license(s)`

意即所论类一般预期具有属性“holds”且取值范围为“license”，但该属性对该类并不总是存在，且即使该属性不存在，该类仍保持同样的解释。

**所谓“级联”限制**

某些情况下，为限制定义的值域（range）本身是另一个限制，或某个其他空白节点（blank node），如逻辑并集。空白节点的存在在自然语言中通过使用“something（某物）”一词来表示。当值域是另一个限制时，其形式为：

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 24）
===== [原文第 39 页] =====

`it [property one] something that [restriction type wording] [property two] that is a [class]`

这反映 OWL 中的下列语句：

`Restriction onProperty [propertyOne] [restriction type] (Restriction onProperty propertyTwo [restriction type] onClass [Class])`

示例：

存在型：

`it is played by something that has some capacity that is a signatory capacity`

在本例中，受限制的类是某种角色中的参与方（party in a role），而这串（“级联”的）限制是说：成为该类（角色中参与方之类）的成员，就是成为由某物扮演的事物，而该物具有所论的能力，此例中即“签署能力（signatory capacity）”，也就是签署法律文档的能力。

全称型：

`it is played by something that is only member of of a government body`

（注意，双重的“of”是自然语言生成的一个痕迹。）

在本例中，所定义的类仍然是某种角色中的参与方，其含义是：该角色由某物扮演，而该物具有“member of”关系以表明它是某个政府机构的成员。

**值域为逻辑并集的限制**：这使用“that”一词引出作为该限制值域的空白节点，形式如下：

`it [property] [restriction type wording] thing that [class] OR [class] …`

这反映 OWL 中的下列语句：

`Restriction onProperty [property] onClass (unionOf (Class, Class … ))`

示例：

`it identifies exactly 1 thing that legal person OR formal organization`

这反映 OWL 中的下列语句：

`Restriction onProperty identifies onClass (unionOf (LegalPerson, FormalOrganization)) qualifiedCardinality=1`

**互斥关系：**

这些直接从 OWL 报告，不使用进一步的自然语言，形式如下：

`This class is mutually exclusive with the class [Domain/Module/Ontology/ClassName].`

这反映 OWL 中的下列语句：

`disjointWith [Class]`

注意，所引用的类带有其命名空间结构（领域缩写、模块、本体、类名）。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 25）

===== [原文第 40 页] =====

示例：

`This class is mutually exclusive with the class FND/AgentsAndPeople/People/IncapacitatedAdult.`

**类等价关系：**

这些直接从 OWL 报告，不使用进一步的自然语言，形式如下：

`This class is equivalent to [Domain/Module/Ontology/ClassName]`

注意，所引用的类带有其命名空间结构（领域缩写、模块、本体、类名）。

这反映 OWL 中的下列语句：

`equivalentClass [Class]`

示例：

`This class is equivalent to BE/SoleProprietorships/SoleProprietorships/SoleProprietorship`

**属性表达式：**

在含属性的本体对应的属性表中，“属性公理（Property Axioms）”栏给出子属性关系、定义域（domain）、值域（range）和逆属性（如存在）。

对于没有定义域和/或值域的属性，分别用“Anything（任何事物）”一词作为定义域或值域来反映。在 OWL 中，凡未陈述定义域或值域的属性，均被当作万物皆为其成员的全类（OWL 中的 Thing，某些其他系统中的 Top）。“属性公理”栏因此解释如下：

`Sub property of [rdfs:subPropertyOf.property].`

`Domain [rdfs:domain.Class / Anything]`

`Range [rdfs:range.Class / Anything / the union of ([Class] and [Class])].`

`Is inverse of [owl:inverseOf.property].`

在每种情形下，陈述中所引用的属性或类都给出其完整路径，即 [领域缩写/模块/本体/[propertyName 或 ClassName]]。

**属性类型：**

除属性公理外，属性表另有一栏说明属性的类型，题为“属性类型（Property Type）”。该栏直接反映底层 OWL 中的属性类型，不给出解释性的受控自然语言。对象属性是值域为另一类的属性，数据属性是值域为某数据类型的属性。若属性属于相应种类，还会给出更特殊的属性类型（如传递属性和函数型属性）。在这些情形下，应理解该属性同时也是 OWL 对象属性（或者，若所列属性类型中任何一个适用于数据属性——多数并不适用——则同时也是 OWL 数据属性）。

#### 6.6.2 解读类图

本规范中的类图使用一种工具（Cameo Concept Modeler）绘制，该工具允许将 FIBO 本体按概念建模档案规范 [UMLCMP] 建模为“概念模型（Concept Model）”。

这些类图中的图形特征，或对应于描述逻辑断言，或在某些情况下对应于关于模型内容位置的信息（例如显示某个类或属性位于该图所述概念模型之外的另一个概念模型中）。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 26）

===== [原文第 41 页] =====

UML 概念建模档案 [UMLCMP] 类图所表示的描述逻辑断言可以方便地序列化为 RDF/OWL。虽然这些类图并不直接表示 OWL 语法或三元组（triple），但在生成这些模型时，它们对应于 OWL 构造。本节描述图特征、每一特征所代表的逻辑，以及如 FIBO OWL 机器可读文件所反映的所生成 OWL 三者之间的关系。

**反映模型内容位置的图形特征**

下列图形特征不反映任何模型逻辑，只用于指示模型内容的位置。

**类——带阴影与不带阴影的框**：带阴影的类位于该图所述的概念模型（本体）之内。不带阴影的类位于另外某个概念模型中。

**属性——在关联端上使用 X 标记**：位于某个概念模型（本体）中、而不在表示该属性定义域的类所处的概念模型之中的属性（关联端），以 X 符号代替箭头或无箭头等其他标记显示。这些 X 符号在模型逻辑中没有含义。

**反映模型逻辑的图形特征**

下列特征具有为其描述的逻辑含义。FIBO 使用的逻辑是描述逻辑，可以（且在此）用集合论的术语来理解。这里也给出相应的 OWL 序列化。

**类**：由矩形框表示。类是某个现实或可能世界中一组事物。矩形框反映了 UML 类（Class）元素的使用。

在大多数情况下，UML 类元素中的“属性（Attributes）”分区被关闭。视某张图所示详细程度而定，也可打开该分区以表示属性的另一种视图（主要是数据属性），此时该属性显示为该分区中的一行文本，说明见下文。在所有情况下，UML 的“操作（Operations）”分区均被抑制。

类之间有连线，表示模型中的关系。这些连线（此处建模为 UML 关联（association））并不表示属性；相反，它们的端点才是属性。

**标签**：类图形（框）饰有文字标签。该标签在生成的 OWL 中对应 RDFS 标签（rdfs:label）。类的正式名称（总采用 UpperCamelCase 形式）反映在该元素的 URI 中，但不显示在图上。类表同时给出类名和人类可读标签。

**泛化（Generalization）**：当一个类特化（specialize）另一个类（其成员也是另一类的成员）时，用 UML 泛化关系表示，绘制为带三角形箭头的箭头，从作出该断言的类指向更一般的类。这对应于为箭头无箭头一端的类断言的 RDFS 语句 rdfs:subClassOf。

注意：某些 UML 泛化关系带有为相应泛化集（Generalization Set）给出机器生成标签的文字修饰，例如“{incomplete, overlapping} set 1”。这在 FIBO 的模型逻辑中没有含义，也不会引起任何 RDF 或 OWL 断言的生成。泛化集在逻辑并集的定义中得到了更正式的使用（见下文），在那里并集本身的类元素对应于 OWL 中的某种事物。

**不相交（Disjoints）**：当一个类与另一个类不相交（即一个类的成员资格与另一个（或多个）类的成员资格互斥）时，此关系显示为虚线箭头，并带有显示 <<disjointWith>> 构造型的标签。

**等价类**：当一个类与另一个类、或与某个逻辑并集或交集等价时，此关系通过两个 UML 类元素（框）之间的双向泛化关系指示，并在元素旁标出 <<Equivalent Class>> 构造型。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 27）

===== [原文第 42 页] =====

**逻辑并集**：两个或多个类的逻辑并集显示为一个与类相同的框（UML 中的类元素），但没有名称。视特定图所给信息程度而定，其中可显示 CMP 构造型 <<Union>>。

**逻辑交集**：两个或多个类的逻辑交集显示为一个与类相同的框（UML 中的类元素），但没有名称。视特定图所给信息程度而定，其中可显示 CMP 构造型 <<Intersection>>。

**数据类型**：XML 基本数据类型表示为一个框，与类的元素类似。与类一样，这些使用 UML 类元素表示。视图中所示详细程度而定，框内可带有构造型标示以将其识别为数据类型。

**属性**：由连线的命名端、或类元素内的文本材料表示。

**作为关联端的属性**：UML 关联（Association）元素画为类框之间的连线，使这些关联元素的端点表示属性。关联元素本身没有名称或标签，不对应底层逻辑或生成的 OWL 中的任何事物。

当一条连线（UML 关联）的两端都有名称时，这两个属性互为逆属性。在它们的 OWL 序列化中，其中一个属性将带有一条断言，表明它“逆于（inverse of）”（owl:inverseOf）另一个属性。当 UML 关联的两端都表示属性时，两端都没有箭头。

当关联只有一端表示属性时，会有一个箭头指向作为该属性值域的类。

如上所述，当属性位于另外某个概念模型（本体）中时，这些标示让位于指示该元素位置（归属）差异的“X”元素。

这一表示方式既用于在 OWL 中被识别为对象属性的属性，也用于数据属性。CMP 不区分这些属性种类，数据属性只能通过其值域是 XML 基本数据类型之一这一事实来识别。

**作为文本材料的属性**：表示属性的另一种方式是把每个属性显示为类元素某一分区中的一行文本。这些文本给出属性名称、一个冒号以及该属性的目标数据类型或类名。此记法使用 UML 属性（Attribute）元素。

**子属性公理**：当一个属性是另一属性的子属性时，由花括号中的“subsets”一词连同父属性名称反映，形式如下：

`{subsets property}`

这种指示子属性关系的方式不适用于以 UML 属性（Attribute）记法表示的属性。子属性关系在模型中仍然存在，但对以这种格式呈现的属性不作显示。

**限制**

包括存在限制（在 OWL 中为 someValuesFrom）、全称限制（allValuesFrom）和基数限制。当基数限制涉及对某类或数据类型的引用时，为限定限制，否则为非限定限制。

限制表示在关联线的端点上。与属性不同，它们没有名称。对各类限制的解释如下：

**存在限制**：这些对应于 OWL 中的“some values from”限制（owl:someValuesFrom），含义是：所述属性“必须存在某些”以所述类或数据类型为值域的出现。同一属性也可能有不符合该准则的其他出现。

在模型类图上，存在限制按如下方式识别：

- 关联端没有名称（表明它是限制而非属性）

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 28）

===== [原文第 43 页] =====

- 关联端伴有 {subsets} 文字标注。

{subsets} 标注给出该限制所限制的属性的名称。

关联端所连接的类给出该限制所涉及的类。

示例：

给定从“类一（Class One）”引出的关联线远端的一个关联端，该关联端邻接“类二（Class Two）”，且带文本元素 {subsets propertyThree}，则这表示对“类一”的存在限制，限制的是“类二（ClassTwo）”之上的属性“property three”。

`Class two`

`{subsets property three}`

在 OWL 中这表示为：

`Restriction onProperty [propertyThree] someValuesFrom [ClassTwo]`

**全称限制**：这些对应于 OWL 中的“all values from”限制（owl:allValuesFrom），含义是：所述属性的任何出现“只能是”以所述类或数据类型为值域的出现。不得存在不符合该准则的同一属性的其他出现。该属性也不必有任何出现。

在模型类图上，全称限制按如下方式识别：

- 关联端没有名称（表明它是限制而非属性）
- 关联端伴有 {redefines} 文字标注。

{redefines} 标注给出该限制所限制的属性的名称。

关联端所连接的类给出该限制所涉及的类。

示例：

给定从“类四（Class Four）”引出的关联线远端的一个关联端，该关联端邻接“类二”，且带文本元素 {redefines propertySix}，则这表示对“类一”的存在限制，限制的是“类五（ClassFive）”之上的属性“property three”。（译注：原文如此——本例行文中的“类一/类四/property three”与示例图文字“Class five / {redefines property six}”及末尾 OWL 表达式不一致，系原文自身疏漏。）

`Class five`

`{redefines property six}`

在 OWL 中这表示为：

`Restriction onProperty [propertySix] allValuesFrom [ClassFive]`

**基数限制**

这些通过在关联端旁使用 UML 多重性指示符（m..n）来表示。它们可以邻接指示限制的 {subsets} 声明，也可以位于表示属性的关联端上。在后一情形下，OWL 中会同时生成该属性以及对该属性取所述值的基数限制。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 29）

===== [原文第 44 页] =====

UML 关联的文字标注通常有两个数字 m..n。在 OWL 中，相应的限制类型为最小基数、最大基数和精确基数。

这些可按表 6-2 解释。

**表 6-2 基数限制解释为 OWL 基数**

| 图示标识 | 含义 | OWL |
|---|---|---|
| m..* | 至少 m | minCardinality = m；minQualifiedCardinality = m |
| 1..* | 至少一个 | minCardinality = 1；minQualifiedCardinality = 1 |
| 0..n | 至多 n | maxCardinality = n；maxQualifiedCardinality = n |
| 0..1 | 至多 1 | maxCardinality = 1；maxQualifiedCardinality = 1 |
| n | 恰好 n | Cardinality = n；QualifiedCardinality = n |
| m..n | 至少 m 且至多 n | minCardinality = m + maxCardinality = n；minQualifiedCardinality = m + maxQualifiedCardinality = n |
| 0..* | 见下文 | minCardinality = 0 |

如果表示该限制的关联端与类“Thing”相关联，则这是非限定限制。否则即为限定基数限制，以该类限定。

**最小 0 基数限制**

基数限制的一种特殊用法是当基数给定为最小为零（min 0）时，这在 OWL 中没有逻辑效果。出现这种情况时，应将该模型理解为：受此限制的类通常会有该给定属性的某种出现，但该属性并不需要出现即可定义该类。

示例：

`license`

`{subsets holds}`

`0..*`

这意指所论类一般预期具有属性“holds”且取值范围为“license”，但即使该属性不存在，该类仍保持其作为类的同样解释。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 30）

===== [原文第 45 页] =====

## 7 引言

### 7.1 本章读者对象

本章面向一般读者，介绍 FIBO 规范、其背景与语境，以及本规范的一些潜在用法。

技术读者群（传统技术与语义技术皆含）请参阅“架构”章（第 8 章）。

业务读者群（金融行业参与方、监管者及其他人员）请参阅解释模型逻辑的子节（6.4）以及附录 B 及其后各附录中的模型内容本身。

### 7.2 FIBO 背景

金融行业业务本体（Financial Industry Business Ontology，FIBO）是一个业务概念及其含义的知识库，由企业数据管理协会（EDM Council）整理维护，并以网络本体语言 [OWL] 形式的一系列本体呈现，供一系列共享且无歧义概念能够带来效益的应用使用。

FIBO 各本体维护在一个持续更新的单一在线源代码控制仓库（GitHub）中。FIBO 的记录系统（system of record）就是该仓库中的那组 OWL 文件。为便于人类和机器阅读与使用，这些 OWL 内容以多种格式提供表示。这些表示会自动更新到 EDM Council 的 FIBO 专用网站 https://spec.edmcouncil.org/fibo，供实现者使用并供金融行业参考。每当底层仓库中的 OWL 文件发生变化，所有已发布格式的内容都会随之持续更新。此外，达到适当成熟度并通过若干质量测试的材料会每季度发布一次，并被标识为该内容的“生产版（Production）”子集。FIBO 的这种季度性生产版（Production）发布构成 OMG FIBO 规范的基础。今后，EDM Council 的每次 FIBO 季度发布都将构成对本规范后续更新的基础。

作为本规范组成部分在对象管理组发布的 OWL 机器可读文件，位于 omg.org 域中的可解引用（dereferenceable）URI 处，如本规范封面页及随附清单（Inventory）所示。OMG 的 URI 结构遵循 EDM Council 在上述 EDM Council URI 发布的相应 OWL 文件的结构。

本 FIBO 版本 2 规范意在取代先前被标识为版本 1 的各 OMG FIBO 规范，即 FIBO 基础（FIBO Foundations）、FIBO 业务实体（FIBO Business Entities）、FIBO 指数与指标（FIBO Indices and Indicators）和 FIBO 金融业务与商业（FIBO Financial Business and Commerce）。EDM Council GitHub 仓库中曾用于生成 FIBO 版本 1 各规范及 EDM Council 出版物的同一源材料（即同一组 OWL 本体文件），现在用作本 FIBO 版本 2 规范内容的生成起点。FIBO 版本 2 与 FIBO 版本 1 各规范的不同之处在于，先前各规范的内容被合并到本单一 FIBO 规范之中。本规范还纳入了自 FIBO 版本 1 各规范最后发布日期以来的变更与改进，并新增了更多主题领域。FIBO 版本 2 中的全部内容变更意在向后兼容较早的 OMG FIBO 版本 1 规范。

本 FIBO 版本 2 规范由 OMG 以 OMG 定义的“非主张（non-assert）”知识产权模式提供，并依 MIT 许可证（MIT License）条款提供，允许自由使用这些内容（包括用于商业应用），唯一要求是将这些内容归属于企业数据管理协会（EDM Council）。

### 7.3 使用场景

预期读者：技术实现者（传统与语义技术）；技术管理层

为该模型设想的使用方式如下：

（页脚：Financial Industry Business Ontology (FIBO) 2 — 31）

===== [原文第 46 页] =====

- 模型驱动开发
  - 数据库模式（schema）的开发
  - 报文模式（message schema）的开发
  - 某业务单元或组织内公共报文的开发
- 语义技术开发
- 系统和/或数据源（data feed）的集成

此外，可在本地扩展该模型以扩大所建模的范围，然后再在任何上述使用场景中使用此类本地扩展。

#### 7.3.1 模型驱动开发

模型驱动开发（Model Driven Development）指自上而下地开发技术制品，从（程序的）需求或（数据的）数据语义的高层业务视角出发。

本规范所定义的模型意在设计为置身于任何模型驱动开发框架之内，作为一个概念模型（conceptual model），并可在本地以附加概念加以扩展。无论开发针对数据库、报文还是两者的组合，情况都是如此。

对所提供模型与元数据的分析，可实现逻辑数据模型生产的自动化或部分自动化，或至少给出一个开发逻辑数据模型的候选起点。

本规范描述和呈现的模型支持类之间的多重继承，而许多逻辑数据模型会采用单继承分类体系开发（因为这常是逻辑或物理模型开发上的一个约束条件）。

如果在 UML 工具中使用本模型，用户可以在逻辑数据模型构造与 FIBO 模型内容中与之对应的语义之间建立形式映射。这简化了技术数据模型制品的确认与核查。

#### 7.3.2 语义技术开发

作为本规范的一部分，模型内容以网络本体语言（OWL）格式提供，这是语义技术应用中最常用的格式。

#### 7.3.3 系统和/或数据源的集成

本模型最简单的应用是：在比较不同逻辑或物理数据模型内的术语时，直接把这些术语作为公共参照点。例如在集成不同系统时，这样做很有价值。

许多系统可能没有为其所用数据元素正式声明的本体，或者数据库模式本身可能就被视为其中术语含义的唯一记录。通常，每当需要集成两个或更多系统时，都会有一项耗时且几乎无休止的“映射”工作：对参与集成的各数据库或报文模式中每个术语的含义进行猜测，或许还会记录下来。

实际上，即使每个数据库和报文模式中各元素的预期含义是已知的，系统与系统之间也不存在容易的一对一映射。这通常是良好设计的结果：设计越多地使用可复用的公共数据结构，该设计就越高效，但相应地，术语的语义就越不显明。

在汇聚来自两个以上系统或数据源的数据元素的集成项目中，需要在各系统或数据源之间进行的映射数量是此类数据源和馈送数量的指数函数。要使映射工作量只与数据源和馈送的数量成算术关系，就需要有一个单一的术语“中枢（hub）”，可用作各数据模型之间的公共参照点。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 32）

===== [原文第 47 页] =====

虽然使用单一数据模型常常也能做到这一点，但实际上数据模型的局限（如在许多情况下——虽非全部——只能采用单继承分类体系）意味着，找不到一个能够对照交叉引用所有数据模型和馈送中全部术语的模型。作为本规范组成部分呈现的模型是一个语义模型，包含有意义概念的全部定义，可供需要集成的任何数据源或馈送中的任何数据元素指称——只要该模型可以在本地扩展，以覆盖不属于当前规范范围的部分领域。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 33）

===== [原文第 48 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 34）
===== [原文第 49 页] =====

## 8 架构

预期读者：技术人员，包括企业架构师、信息架构师和实现者。

本章概述用于开发 FIBO 本体的本体架构和建模策略。

### 8.1 本体架构与命名空间

FIBO 的本体架构设计为尽可能促进复用和本体演化。其设计也便于与其他标准映射，尤其是与金融行业领域标准映射，例如 FpML（金融产品标记语言，Financial Products Mark-up Language）[FpML]。用于金融报告的标准数不胜数，其中许多复杂冗长，存在重叠和特定司法管辖区的语义。以非常高层、抽象的概念知识促进映射的基础术语集方法，是 FIBO 基础（Foundations）的一个重要设计目标。

国家（Country）、组织（Organization）等概念直接参照适用标准派生，例如 OMG 的语言与国家代码标准 [LCC]。

### 8.2 模块化结构

金融行业业务本体由若干 OWL 本体文件组成。这些文件分组为模块化结构，共同构成完整的 FIBO 规范。各组件见表 8-1。

**表 8-1 FIBO 模块化结构组件**

| 示例（Exemplar） | 组件类型 |
|---|---|
| FIBO Specification | FIBO 规范（Specification） |
| FND | 领域（Domain） |
| FND/Accounting | 模块（Module） |
| EuropeanEntities | 子模块（Sub Module） |
| CurrencyAmount | 本体（Ontology） |

FIBO 的每个组件都嵌套于一个更广的组件之内，惟 FIBO 规范组件除外——所有其他组件都包含于其中。FIBO 规范包含若干领域（Domain）；每个领域包含若干模块（Module），每个模块要么包含本体（Ontology）（“本体”指单个 OWL 文件），要么包含其他模块。

某些模块包含带有 OWL 个体（Individual）的本体文件，这些个体是同一模块中各类或属性的示例或特定司法管辖区的实例；这些称为子模块（Sub Module），以类似于模块的方式嵌套于该包/命名空间片段之内。注意，位于另一模块之内的普通模块（例如 Bonds）不被标识为子模块，而是标识为模块。

每个组件既由操作系统目录结构中的一个目录表示，也由该组件 URI 中的一个命名空间片段表示（例如“/Accounting/”）。

每个组件都有一个命名空间缩写，该缩写也分为若干部分，分别表示该组件及其在包含结构中上层的各组件。例如，FIBO 基础（FND）领域中的会计（Accounting）模块的命名空间缩写为 fibo-fnd-acc，该缩写构成该模块中每个本体四段式缩写的前三段，例如 CurrencyAmount 本体的缩写为 fibo-fnd-acc-cur。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 35）

===== [原文第 50 页] =====

这些组件描述如下。

**领域（Domain）**：领域将主题相关的概念组合在一起，例如业务实体、衍生品、证券等的概念。FIBO 有一个特殊的领域级元素称为 FIBO 基础（FIBO Foundations），提供对全部业务领域都具有基础性的概念。类似地，另设一个称为金融业务与商业（Financial Business and Commerce）的领域，收纳跨多个其他 FIBO 领域通用但对金融特定的概念，如金融工具与债务概念。

FIBO 当前及预期的领域列于下面表 8-2。这些领域在概念上分为：指称性信息（基础、工具与业务实体）、时间敏感概念（其值随时间变化的事物，如价格与收益率，称为市场数据）以及过程相关概念（公司行为及证券发行等其他过程相关本体）。

**表 8-2 FIBO 领域**

| FIBO 领域 | 状态 | 附录 |
|---|---|---|
| **指称性概念** | | |
| 业务实体（Business Entities） | 已收录于本版本 | 附录 B |
| 集合投资工具（Collective Investment Vehicles） | 未来完善 | 附录 C |
| 衍生品（Derivatives） | 已收录于本版本 | 附录 D |
| 金融业务与商业（Financial Business and Commerce） | 已收录于本版本 | 附录 E |
| 基础（Foundations） | 已收录于本版本 | 附录 F |
| 指数与指标（Indices and Indicators） | 已收录于本版本 | 附录 G |
| 贷款（Loans） | 未来完善 | 附录 H |
| 证券（Securities） | 已收录于本版本 | 附录 J |
| **时间可变概念** | | |
| 市场数据（Market Data） | 未来完善 | 附录 K |
| **过程概念** | | |
| 公司行为与事件（Corporate Actions and Events） | 未来完善 | 附录 L |
| 业务流程（Business Process） | 未来完善 | 附录 M |

**模块（Module）**：每个领域划分为若干模块。例如，衍生品/资产衍生品（Derivatives / Asset Derivatives）模块包括：收录公共资产衍生品概念的 AssetDerivatives.rdf 一般本体、BondOptions.rdf 本体、EquityForward.rdf 本体等，逐一收录每类知名资产衍生品合同的业务概念。

通过 FIBO 基础，FIBO 的多数模块最终将依赖：(1) 基本术语与本体元数据（Basic Terminology and Ontology Metadata）以及 (2) 公共的 FIBO 基础本体，即定义日期、时间、日历和日程的概念（FinancialDates.rdf）及其他。

按照设计，FIBO 避免使用循环依赖，尽管 OWL 语言支持循环依赖。当现实世界的主题材料具有循环性质时，概念以分段方式引入，以保持非循环的导入图。这得益于能够在一个本体中为某个类创建附加断言，将其置于更下游的另一个单独本体中。

FIBO 标准复用下列来源的元数据定义：

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 36）

===== [原文第 51 页] =====

- 都柏林核心元数据术语标准（The Dublin Core Metadata Terms Standard）
- W3C 简单知识组织系统（SKOS）
- OMG 架构委员会的规范元数据建议（The OMG Architecture Board's Specification Metadata Recommendation）

SKOS 与 OMG 规范元数据被显式导入，而都柏林核心未被导入，原因在于它是 RDF 词汇表，而只有 OWL 本体才能被正式导入。

表 8-3 列出视为 FIBO 之外的前缀和命名空间。

**表 8-3 被引用/外部本体的前缀与命名空间**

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
| lcc-639-1 | http://www.omg.org/spec/LCC/Languages/ISO639-1-LanguageCodes/ |
| lcc-cr | http://www.omg.org/spec/LCC/Countries/CountryRepresentation/ |
| lcc-3166-1 | http://www.omg.org/spec/LCC/Countries/ISO3166-1-CountryCodes/ |

FIBO 采用的命名空间方法基于 OMG 指南，构造方式如下：

- 标准前缀

  https://www.omg.org/spec/

- 规范名称，EDMC-FIBO
- 领域缩写：例如 FND 或 BE
- 模块名
- 本体名

注意，FIBO 各本体的 URI/IRI 策略采用“斜杠（slash）”而非“井号（hash）”方式，以便适配服务器端应用。

尽管技术上并非必需，本规范确实强制规定使用命名空间前缀。这些前缀以“-”分隔的各部分构造如下：

- 规范名称

  fibo

- 领域缩写：例如

  fnd

（页脚：Financial Industry Business Ontology (FIBO) 2 — 37）

===== [原文第 52 页] =====

- 模块名缩写
  - 若模块还包含更深层的模块，则含所含模块的缩写
- 本体名缩写

FIBO 各本体对应的命名空间和前缀在附录 B 及其后各附录中按每个领域的每个本体给出。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 38）

===== [原文第 53 页] =====

## 9 附加元数据

### 9.1 引言

随本规范提供两类辅助性 OWL 文件。一类辅助文件为用户提供导入全部 FIBO 或某一给定领域全部本体的手段，称为“全量（All）”文件（文件名为 All[DomainName]）。另一类辅助 OWL 文件为每个领域和模块以及 FIBO 规范本身编制元数据。这些辅助文件列于下面表 9-1（译注：原文此处写作“表 2（Table 2）”，实指表 9-1）。该表以一个领域（基础，缩写 FND）和该领域内一个模块（会计，Accounting）为例作说明。

本节所述元数据为 OMG FIBO 版本 2 规范所特有，派生自 EDM Council 发布 FIBO 内容时维护的类似元数据，仅针对 OMG 特有事项略作变化，并将 EDM Council URI 替换为相应的 OMG URI。

**表 9-1 元数据文件与全量（All）文件的类型与示例**

| 功能 | 示例文件名（.rdf） | 示例命名个体 |
|---|---|---|
| 模块化结构（领域） | AllFND | 无（N/A） |
| 元数据：FIBO 整体 | MetadataFIBO | FIBOSpecification |
| 元数据：领域 | MetadataFND | FNDDomain |
| 元数据：模块 | MetadataFNDAccounting | AccountingModule |
| 元数据：子模块 | 不需要 | 不需要 |
| 本体 | CurrencyAmount | 无（N/A） |

关于 FIBO 组件（领域、模块等）的元数据，在这些元数据本体文件中作为代表该领域或模块的某个命名个体（owl:NamedIndividual）的注释来维护。其中每一项的示例都包含在表 9-1 中。模块化结构（“All”）文件中没有命名个体。各 OWL 本体文件中也没有命名个体，它们的元数据作为元数据注释维护在 OWL 文件的“本体（ontology）”元素自身之内。

鉴于元数据文件和 All 文件都采取 OWL 本体文件的形式，它们也有自己的文件元数据，给出关于该元数据文件本身的基本注释。这些注释不同于 FIBO 组件（领域、模块等）的元数据，是另行规定的。

每个元数据本体都有自己的命名空间缩写，该元数据本体文件的缩写以 -mod 结尾，以便区别于它所记述的 FIBO 组件的缩写，例如记述模块 fibo-fnd-acc 的 fibo-fnd-acc-mod，以及记述领域 fibo-fnd 的 fibo-fnd-mod。类似地，FIBO 规范本身的缩写是 fibo，其元数据本体文件的缩写是 fibo-spec。

#### 9.1.1 元数据标准的使用

如第 8 章所述，FIBO 规范复用既有的元数据标准，包括：

- 都柏林核心元数据术语标准（The Dublin Core Metadata Terms Standard）
- W3C 简单知识组织系统（SKOS）
- OMG 架构委员会的规范元数据建议（The OMG Architecture Board's Specification Metadata Recommendation）

（页脚：Financial Industry Business Ontology (FIBO) 2 — 39）

===== [原文第 54 页] =====

这些元数据定义并非 RDF Schema 或 OWL 的固有元素，尽管本标准（尤其是 rdfs:label）对其作了广泛使用。（译注：此句原文抽取词序有错乱，此处按上下文复原。）本规范的本节描述整个标准中所用的元数据，并在适当之处给出示例以资澄清。

元数据项缩写 IRI 中使用的“sm”命名空间前缀指 OMG 规范元数据本体，如第 8 章的表 8-3（译注：原文写作“表 8.1”，实指表 8-3）所标识。

### 9.2 “元数据”文件与导入文件

#### 9.2.1 模块化结构导入文件

随规范提供一组文件，用于导入 FIBO 中的全部本体、某一给定 FIBO 领域的全部本体以及每个 FIBO 模块的全部本体。这些文件称为“全量（All）”文件，采取 RDF/OWL 本体的形式。

##### 9.2.1.1 FIBO 整体 All 文件

FIBO 整体的“全量（All）”文件在 EDM Council 的发布过程中自动生成，但 OMG FIBO 版本 2 规范没有生成相应的“全量”文件。因此，这些文件既不包含在本规范中，也不在本章中规定。

##### 9.2.1.2 领域 All 文件

领域“全量（All）”文件包含对某一给定领域中全部本体的导入。

##### 9.2.1.3 All 文件元数据

“全量（All）”文件还有关于该“全量”本体文件自身的元数据。这些元数据维护在本体文件的本体声明部分。所用的元数据元素见表 9-2。

**表 9-2 “All”文件中的元数据元素**

| 元数据元素 | 必需内容（描述） |
|---|---|
| rdfs:label | “[领域或模块名称]的全量导入本体（All imports ontology for the [name of Domain or Module]）” |
| sm:copyright | EDM Council 版权声明；对象管理组版权声明 |
| dct:license | MIT 许可证链接 |
| sm:filename | All 文件名 |
| sm:fileAbbreviation | fibo-[domain or module]-all |
| versionIRI | 该 All 文件的 OWL versionIRI |
| dct:abstract | 描述该 All 文件的性质与角色 |
| dct:issued | 正式发布日期（季度发布日期）加上任意时刻（18:00），因为这是一个完整的日期/时间值。 |
| sm:contentLanguage | OWL（W3C OWL 参考文献的 URI） |

MIT 许可证链接解引用（dereference）至一个在线资源，其中给出 FIBO 内容据以提供的 MIT 许可证条款。

#### 9.2.2 元数据文件

每个元数据文件包含一个代表 FIBO 组件（例如某领域或某模块）的“命名个体（Named Individual）”（owl:NamedIndividual）。与每个 FIBO 组件相关的元数据作为该命名个体上的注释维护，存放在与该组件对应的文件系统目录中的元数据文件里。

对 FIBO 整体而言，该命名个体代表 FIBO 规范本身。

注意，“领域（Domain）”在 FIBO 结构中被识别为一个独立概念，但在其更一般的意义上使用“模块（Module）”概念的元数据，即使用 OMG 规范元数据的模块注释。类似地，子模块在适用之处使用模块规范元数据注释，但不具有与模块相同的元数据要求。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 40）

===== [原文第 55 页] =====

元数据文件按领域缩写组合命名（例如 MetadataFND），模块元数据文件则在领域缩写后附上模块名（例如 MetadataFNDAccounting）。

这些文件也有其自身的元数据，因为它们是 OWL 本体文件。此元数据另行描述，并维护在该元数据本体文件的本体声明之内。

##### 9.2.2.1 所用命名空间缩写

在下两节的命名个体元数据和本体元数据中给出的命名空间，见第 8 章表 8-3。

#### 9.2.3 FIBO 组件元数据

FIBO 组件（领域、模块等）的元数据，作为元数据文件中命名个体（owl:NamedIndividual）上的元数据注释给出，如表 9-3 所述。

**表 9-3 FIBO 组件元数据**

**1：FIBO 规范元数据**

组件类型：规范（Specification）

文件名：MetadataFIBO

命名个体：FIBOSpecification

| 元数据内容与说明 | 示例 |
|---|---|
| rdf:type | sm:Specification |
| rdfs:label | 简短名称 | Financial Industry Business Ontology |
| skos:definition | 描述该个体（代表 FIBO 规范元数据的个体） | individual representing metadata about the FIBO specification |
| sm:specificationTitle | 正式标题 | Financial Industry Business Ontology (FIBO) |
| sm:specificationAbbreviation | 规范缩写 | FIBO |
| dct:issued | EDMC 季度发布日期 | 2018-06-30T18:00:00 |
| sm:specificationURL | 规范的正式 URL | https://www.omg.org/spec/EDMC-FIBO/ |
| dct:abstract | 全部 FIBO 的摘要 | |
| sm:technologyArea | 规范覆盖的技术领域 | ‘formal semantics’（形式语义） |
| sm:topicArea | 行业主题 | ‘finance’（金融） |
| sm:copyright | EDM Council 版权 | Copyright (c) 2013-2018 EDM Council, Inc. |
| sm:copyright | OMG 版权 | Copyright (c) 2015 - 2018 Object Management Group, Inc. |
| dct:license | MIT 许可证链接 | http://opensource.org/licenses/MIT |
| sm:dependsOn | 依赖项（若有） | 未给出（None given） |
| sm:keyword | 各类关键词 | FIBO, Financial Industry Business Ontology |
| rdfs:seeAlso | 其他相关 URI | www.edmcouncil.org |
| dct:hasPart | 列出代表本规范各组成部分（各领域）的全部命名个体 | &fibo-be-mod;BEDomain（脚注 2） |

（脚注 2：注意，hasPart 关系的内容以 RDF 资源（Resource）声明给出；其形式为前置与符号（&）、后接分号（;）的命名空间缩写。）

（页脚：Financial Industry Business Ontology (FIBO) 2 — 41）

===== [原文第 56 页] =====

**2：领域元数据**

组件类型：领域（Domain）

示例文件名：MetadataFND

示例命名个体：FNDDomain

| 元数据内容与说明 | 示例 |
|---|---|
| rdf:type | sm:Module |
| rdfs:label | 领域短名称（供 FIBOPedia（脚注 3）使用） | Foundations |
| dct:title | 领域完整标题（供规范附录标题使用） | EDMC Financial Industry Business Ontology (FIBO) Foundations (FND) Domain |
| sm:moduleAbbreviation | 模块缩写（小写） | fibo-fnd |
| dct:abstract | 领域摘要 | |
| sm:copyright | EDM Council 版权 | Copyright (c) 2013-2018（脚注 4）EDM Council, Inc. |
| sm:copyright | OMG 版权 | Copyright (c) 2013-2018 Object Management Group, Inc. |
| dct:license | MIT 许可证链接 | http://opensource.org/licenses/MIT |
| dct:creator | FCT 的公共落地 URI | https://spec.edmcouncil.org/fibo/fct/Foundations |
| sm:keyword | 描述该领域的一个或多个关键词短语 | foundational vocabulary（基础词汇） |
| rdfs:seeAlso | FIBO 规范网页链接 | https://spec.edmcouncil.org/fibo/ |
| dct:hasPart | 列出代表属于该领域的各模块的全部命名个体。注意：无论各本体的状态如何，这必须包括所有模块。 | &fibo-fnd-acc-mod; AccountingModule |
| sm:contributor | 可选的贡献者列表，各贡献者为单独的贡献者元素 | Company Name, Inc. |

（脚注 3：FIBOPedia 是由 OWL 生成的 EDM Council 交付物格式之一。）

（脚注 4：EDM Council 与 OMG 各版权声明中的起始年份，将依 EDM Council 首次创建和/或向 OMG 提交所论制品的日期而异。）

**3：模块元数据**

组件类型：模块（Module）

文件名：MetadataFNDAccounting

示例命名个体：AccountingModule

| 元数据内容与说明 | 示例 |
|---|---|
| rdf:type | sm:Module |
| rdfs:label | 模块短名称 | Accounting |
| dct:title | 模块长名称 | FIBO FND Accounting Module |
| sm:moduleAbbreviation | 模块缩写（小写） | fibo-fnd-acc |
| dct:abstract | 模块摘要 | This module contains ontologies of general accounting concepts including debt, equity, interest and so on, as well as currency amounts.（该模块包含一般会计概念的本体，包括债务、权益、利息等，以及货币金额。） |
| sm:copyright | EDM Council 版权 | Copyright (c) 2013-2018 EDM Council, Inc. |

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 42）

===== [原文第 57 页] =====

| 元数据内容与说明（续） | 示例 |
|---|---|
| sm:copyright | OMG 版权 | Copyright (c) 2013-2018 Object Management Group, Inc. |
| rdfs:seeAlso | 对 FIBO 本身 URI 的引用 | https://spec.edmcouncil.org/fibo/ |
| dct:hasPart | 列出属于该模块的各本体的全部 IRI。注意：无论各本体状态如何，这必须包括所有本体。 | https://spec.edmcouncil.org/fibo/ontology/FND/Accounting/AccountingEquity/ |
| sm:contributor | 可选的贡献者列表，各贡献者为单独的贡献者元素 | Company Name, Inc. |

#### 9.2.4 元数据本体文件的元数据

包含上述命名个体的元数据本体文件，本身也是 OWL 本体文件，因此包含描述该文件的元数据。这些文件所用的元数据见表 9-4。

注意，此元数据在规范、领域和本体元数据文件之间有所不同，如表中所标明。

**表 9-4 元数据本体文件的本体文件元数据**

| 元数据元素 | 必需内容（描述） |
|---|---|
| rdfs:label | “[领域或模块名称]的元数据本体（Metadata ontology for the [name of Domain or Module]）” |
| sm:copyright | EDM Council 版权声明；对象管理组版权声明 |
| dct:license | MIT 许可证链接 |
| sm:filename | 元数据文件名，例如 MetadataFNDAccounting.rdf |
| sm:fileAbbreviation | fibo-[domain or module]-mod；仅对规范元数据文件为 fibo-spec |
| versionIRI | 该元数据文件的 OWL versionIRI |
| dct:abstract | 描述该元数据文件的性质与角色 |
| sm:contentLanguage | OWL（W3C OWL 参考文献的 URI） |
| owl:imports | 应为 sm、av 以及该元素各组件的元数据本体文件，例如 FND 领域的 MetadataFNDAccounting；模块所属的各本体。 |
| dct:issued | 该文件作为 EDM Council 发布过程一部分的发布日期（另有一单独元素 sm:publicationDate，用于 OMG 文件发布到 OMG 提交过程的日期）。 |

#### 9.2.5 本体文件元数据

除上列独立元数据文件外，还为 FIBO 内容本体维护元数据。每个本体的元数据断言在本体文件自身的“本体（ontology）”元素之内。没有与这些本体文件对应的 OWL 命名个体。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 43）

===== [原文第 58 页] =====

**表 9-5 本体文件元数据**

组件类型：本体（Ontology）

示例文件名：CurrencyAmount

这些文件没有命名个体（There is no Named Individual for these）

| 元数据内容与说明 | 示例 |
|---|---|
| rdfs:label | 本体名 + “Ontology” | Currency Amount Ontology |
| dct:abstract | 本体摘要 | |
| dct:license | MIT 许可证链接 | http://opensource.org/licenses/MIT |
| sm:contentLanguage | OWL URI | http://www.w3.org/standards/techs/owl#w3c_all |
| sm:copyright | EDM Council 版权声明 | Copyright (c) 2013-2018 EDM Council, Inc. |
| sm:copyright | OMG 版权声明 | Copyright (c) 2013-2018 Object Management Group, Inc. |
| sm:dependsOn | 直接依赖项列表 | URIs |
| sm:directSource | 适用时的直接来源 | e.g., ISO 4217 |
| sm:fileAbbreviation | 该本体的命名空间缩写 | fibo-fnd-acc-cur |
| sm:filename | 本体文件名 | CurrencyAmount.rdf |
| rdfs:seeAlso | 领域、模块、FIBO 元数据 URI | |
| owl:versionIRI | 完整版本 IRI | e.g., /2018Q2/ |
| skos:editorialNote | 编辑注释（如适用） | （通常为 Provisional） |
| hasMaturityLevel | 来自受控列表的成熟度等级文本 | ‘Release’、‘Provisional’ 或 ‘Informative’ |

### 9.3 元数据内容

本子节描述上文所规定元数据的实际内容。

#### 9.3.1 规范级元数据

FIBO 规范本身的元数据定义在一个单独的元数据文件中，如前一子节所述。与领域和模块的元数据不同，这些元数据不载于本规范的任何附录，而是载于下面表 9-6。

**表 9-6 FIBO 规范元数据**

| 元数据项 | 值 |
|---|---|
| rdf:type | sm:Specification |
| rdfs:label | Financial Industry Business Ontology |
| dct:abstract | 金融行业业务本体（FIBO）是行业从业者、语义技术专家与信息科学家之间的一项协作努力，旨在对用于精确定义下列内容的语言进行标准化：金融工具的条款、条件与特征；业务实体的法律与关系结构；市场数据的内容与时间维度；以及公司行为的法律义务与过程方面。构成 FIBO 规范的定义与关系已被模块化为若干领域（domain），各领域又包含若干模块（module），每个模块进一步模块化为一个或多个组成本体。FIBO 各本体以 OWL 2 本体的形式从 EDM Council 网站提供，并以符合“信息建模与联邦语义（Semantics for Information Modeling and Federation，SMIF）”草案规范的 UML 模型形式提供，链接于 https://www.omg.org/spec/EDMC-FIBO/ 。 |

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 44）
===== [原文第 59 页] =====

| 元数据项（续） | 值 |
|---|---|
| （dct:abstract 续） | |
| dct:hasPart | &fibo-be-mod;BEDomain |
| dct:hasPart | &fibo-der-mod;DERDomain |
| dct:hasPart | &fibo-fbc-mod;FBCDomain |
| dct:hasPart | &fibo-fnd-mod;FNDDomain |
| dct:hasPart | &fibo-ind-mod;INDDomain |
| dct:hasPart | &fibo-sec-mod;SECDomain |
| dct:issued | 2018-08-27T18:00:00 |
| dct:license | http://opensource.org/licenses/MIT |
| dct:title | Financial Industry Business Ontology (FIBO) |
| sm:copyright | Copyright (c) 2013-2018 EDM Council, Inc. |
| sm:copyright | Copyright (c) 2015-2018 Object Management Group, Inc. |
| sm:dependsOn | http://www.omg.org/spec/LCC/ |
| sm:dependsOn | http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| sm:keyword | FIBO |
| sm:keyword | Financial Industry Business Ontology |
| sm:specificationAbbreviation | FIBO |
| sm:specificationURL | https://www.omg.org/spec/EDMC-FIBO/ |
| sm:technologyArea | formal semantics |
| sm:topicArea | finance |
| rdfs:seeAlso | http://www.edmcouncil.org/ |

#### 9.3.2 领域、模块与本体级元数据

每个领域和模块都将拥有特定于该领域或模块的唯一元数据，如附录 B 及其后各附录中的元数据表所示。此外，每个本体都将包含整理（curation）元数据及其他元数据。领域和模块元数据载于前一子节所述的模块“元数据（Metadata）”本体中，而本体元数据包含于本体自身之内。

对软件（包括 OWL 本体、CMP/UML 模型、XMI）显式采用 MIT 许可证（脚注 5），意在向本体的使用者保证：这些本体可自由获取，使用时需注明出处，且不附带任何保证。

这些细节载于附录 B 及其后各附录中各领域、模块和本体的相应表格中。

（脚注 5：见 http://opensource.org/licenses/mit-license.php）

（页脚：Financial Industry Business Ontology (FIBO) 2 — 45）

===== [原文第 60 页] =====

### 9.4 本体实体级元数据

本子节描述应用于各本体中每个命名概念（类和属性）的元数据。

#### 9.4.1 定义、注释与标签

**表 9-7 定义、标注与注释**

| 术语 | 要求 | 术语类型 | 注释用法 | 使用说明 |
|---|---|---|---|---|
| 定义（Definition） | 定义 | 注释 | skos:definition | 术语的主要正式定义。必须始终存在 |
| 变更历史（Change history） | 注释 | 注释 | skos:changeNote | 指示为何作某项修改的注释 |
| 一般注释、编辑注释（General note, editorial comment） | 注释 | 注释 | skos:editorialNote | “进一步注释（Further Notes）”叙述的大部分以此方式表达 |
| 示例（Examples） | 注释 | 注释 | skos:example | 示例 |
| 解释性注释（Explanatory note） | 注释 | 注释 | fibo-utl-av:explanatoryNote | 提供关于概念之补充解释的注释 |
| 历史注释（Historical note） | 注释 | 注释 | skos:historyNote | 关于概念历史的注释 |
| 注释（Note） | 注释 | 注释 | skos:note | 在无专门注释注释适用时使用 |
| 范围注释（Scope note） | 注释 | 注释 | skos:scopeNote | 关于术语或概念范围的澄清信息 |
| 用法注释（Usage note） | 注释 | 注释 | fibo-utl-av:usageNote | 用于提示某个概念意图如何使用 |
| 首选标签（Preferred Label） | 标签 | 标签 | skos:prefLabel | 若概念存在首选标签，则替代 rdfs:label |
| 备选标签（Alternate Label） | 标签 | 标签 | skos:altLabel | prefLabel 之外的备选标签。应用于替代 rdfs:label 表示备选 |

#### 9.4.2 同义术语

同义语对 FIBO 本体具有根本意义，既体现在其使用中（例如在自然语言处理应用中），也体现在 FIBO 自身的维护中——这反映在业务领域视图所需的各本体报告与审查中。在基本层面上，业务审查报告所需的内容可以少至只有概念、一个标签、其文本形式的正式定义以及任何同义语。

从根本上说，一个本体及其派生的任何扩展，对给定概念都应只包含单个定义元素，同义语则用注释属性 fibo-utl-av:synonym 捕获。（译注：此句原文抽取词序有错乱，此处按上下文复原。）在给定本体之内，使用具有相同含义的单独类加上 OWL 的类等价构造（equivalentClass），不被视为最佳实践。但是，在将本体彼此对齐或映射时，这种做法可能是必要的，因为相同概念存在于不同的命名空间中。fibo-utl-av:abbreviation 可视情况用于指定与概念相关的缩写和首字母缩略词。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 46）

===== [原文第 61 页] =====

#### 9.4.3 溯源与交叉引用注释

在 FIBO 各本体中，只要可能，都会尽力为术语及其定义的出处提供引用，包括这些定义为 FIBO 用途而改编的情形。任何纳入来自某特定标准（如 FpML、ISO 20022、任何监管出版物等）术语的 FIBO 本体，都应将该标准标注为给定概念或其定义的来源。

FIBO 注释词汇表（AnnotationVocabulary）中提供四个注释属性，以便为本标准中规定的术语和定义编制溯源（provenance）文档。它们是：

- fibo-fnd-utl-av:adaptedFrom——用于 skos:definition 中的文本改编自该属性值域中所定义术语之定义的情形（值域可以是字符串、URI 或 BibliographicCitation）。（译注：本条原文抽取词序有错乱，此处按上下文复原。）
- fibo-fnd-utl-av:definitionOrigin——用于 skos:definition 中的文本是该属性值域中所定义术语之定义的直接副本的情形（值域可以是字符串、URI 或 BibliographicCitation）。
- fibo-fnd-utl-av:termOrigin——提供记录某术语出处（在某标准中、在某其他文档中或由某组织给出）的手段。该属性的值域是派生出该术语的文档和/或组织（值域可以是字符串、URI 或 BibliographicCitation）。
- fibo-fnd-utl-av:nameOrigin——提供记录经由注释 fibo-utl-av:termOrigin 所引用的标准、其他文档或组织中原始术语名称的手段。

注意，FIBO 并不推荐某一特定的引用标准。有若干本体可考虑用于此目的，而 OMG 规范元数据提供了一个名为 BibliographicCitation 的类，可用作此注释的值域，并可映射到给定应用、组织或知识库所偏好的引用定义。

#### 9.4.4 变更管理注释

除在规范级和领域级为给定 FIBO 本体提供的版本信息外，在概念级还可以有适用于变更管理的附加注释。这些注释可包括：

- skos:changeNote
- fibo-fnd-utl-av:modifiedBy——标识负责该变更的人员和/或组织
- fibo-fnd-utl-av:modifiedOn——标识该变更的日期和时间
- skos:isDeprecated

为保持向后兼容，被删除的元素仍保留在模型中并注释为“已弃用（deprecated）”；对于被重命名或移至另一命名空间的元素，保留既有元素并标记为已弃用，同时在新的位置引入新元素。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 47）

===== [原文第 62 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology: (FIBO) 2 — 48）

===== [原文第 63 页] =====

## 附录 A：本规范组成部分的机器可读文件（规范性）

FIBO 各本体的交付形式为：(1) RDF/XML 序列化的 OWL（规范且具决定性）；(2) 供元数据本体和领域级导入本体使用的附加 RDF/XML 序列化 OWL（说明性）；(3) UML XMI——由应用了面向 RDF 和 OWL 的 UML 概念建模档案 [UMLCMP] 的 UML 序列化而来（说明性）。若 OWL 文件与 UMLCMP XMI 之间存在差异，以 OWL 文件为准。

无论形式如何，FIBO 所含的每个本体都规范性引用 DCMI 都柏林核心元数据术语 [Dublin Core]、W3C 简单知识组织系统（SKOS）建议 [SKOS]，以及 OMG 架构委员会的规范元数据建议 [OMG AB Specification Metadata]，这些均不属于本规范的组成部分。

各 RDF/XML 文件按模块（目录）组织，并在给定模块内按名称的字母顺序排列，如每个 OWL 文件的 URI 结构所示。这些文件是符合 UTF-8 的 XML Schema 文件，同时符合 OWL 2，可用任何文本编辑器、XML 编辑器或 RDF/OWL 编辑器查看。它们已通过 W3C RDF 验证器和曼彻斯特大学 OWL 2 验证器验证语法正确性，并已使用 StarDog Union 的 Pellet OWL 2 推理器以及牛津大学的 HermiT OWL 2 推理器检查逻辑一致性。该规范一经采纳，这些 OWL 本体将可从 OMG 网站解引用，并附带技术文档（HTML）。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 49）

===== [原文第 64 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 50）

===== [原文第 65 页] =====

## 附录 B：业务实体（Business Entities）

请参阅拟插入于此的单独文档 finance/2018-09-24。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 51）

===== [原文第 66 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 52）

===== [原文第 67 页] =====

## 附录 C：集合投资工具（Collective Investment Vehicles）

拟于此处插入一份单独文档；本版本规范未提供该文档。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 53）

===== [原文第 68 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 54）

===== [原文第 69 页] =====

## 附录 D：衍生品（Derivatives）

请参阅拟插入于此的单独文档 finance/2018-09-25。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 55）

===== [原文第 70 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 56）

===== [原文第 71 页] =====

## 附录 E：金融业务与商业（Financial Business and Commerce）

请参阅拟插入于此的单独文档 finance/2018-09-26。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 57）

===== [原文第 72 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 58）

===== [原文第 73 页] =====

## 附录 F：基础（Foundations）

请参阅拟插入于此的单独文档 finance/2018-09-27。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 59）

===== [原文第 74 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 60）

===== [原文第 75 页] =====

## 附录 G：指数与指标（Indices and Indicators）

请参阅拟插入于此的单独文档 finance/2018-09-28。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 61）

===== [原文第 76 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 62）

===== [原文第 77 页] =====

## 附录 H：贷款（Loans）

拟于此处插入一份单独文档；本版本规范未提供该文档。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 63）

===== [原文第 78 页] =====

本页有意留白。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 64）

===== [原文第 79 页] =====

## 附录 J：证券（Securities）

请参阅拟插入于此的单独文档 finance/2018-09-29。

（页脚：Financial Industry Business Ontology (FIBO) 2 — 65）
