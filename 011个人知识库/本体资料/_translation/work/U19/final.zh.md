# FIBO Business Entities 业务实体规范（中文全译）

> 原文：FIBO Business Entities 业务实体规范 (OMG formal-2018-01-01).pdf ｜ 来源：OMG（对象管理组，www.omg.org）｜ 原文页数：142 页

===== [原文第 1 页] =====

一份 OMG® FIBO® 业务实体（Business Entities）出版物

对象管理组（Object Management Group，OMG）

金融行业业务本体——业务实体

版本 1.0

OMG 文档编号：formal/2018-01-01

发布日期：2018 年 1 月

规范性引用：http://www.omg.org/spec/EDMC-FIBO / BE /1.0/

规范性机器可读文件：

http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Corporations/Corporations.rdf

http://www.omg.org/spec/EDMC-FIBO/ BE /FunctionalEntities/FunctionalEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/FunctionalEntities/FunctionalEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/FunctionalEntities/Publishers.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/CorporateBodies.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/CorporateBodies.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/FormalBusinessOrganizations.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/FormalBusinessOrganizations.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LegalPersons.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/LegalPersons.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LEIEntities.rdf

金融行业业务本体：业务实体，v1.0　ii

===== [原文第 2 页] =====

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/LegalEntities/LEIEntities.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/ControlParties.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateControl.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateOwnership.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/OwnershipAndControl/Executives.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/OwnershipParties.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Partnerships/Partnerships.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/PrivateLimitedCompanies/PrivateLimitedCompanies.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/SoleProprietorships/SoleProprietorships.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Trusts/Trusts.rdf

http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Corporations/Corporations.xml

http://www.omg.org/spec/EDMC-FIBO/ BE / FunctionalEntities/FunctionalEntities .xml

http://www.omg.org/spec/EDMC-FIBO/ BE /201 50201 /FunctionalEntities/FunctionalEntities.xml

===== [原文第 3 页] =====

http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/FunctionalEntities/Publishers.xml

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/CorporateBodies.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/CorporateBodies.xml

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/FormalBusinessOrganizations.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/FormalBusinessOrganizations.xml

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LegalPersons.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/LegalPersons.xml

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LEIEntities.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/LegalEntities/LEIEntities.xml

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/ControlParties.xml

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateControl.xml

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateOwnership.xml

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/OwnershipAndControl/Executives.xml

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/OwnershipParties.xml

http://www.omg.org/spec/EDMC-FIBO/BE/Partnershipsl/Partnerships.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Partnerships/Partnerships.xml

http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/PrivateLimitedCompanies/PrivateLimitedCompanies.xml

http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/SoleProprietorships/SoleProprietorships.xml

http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts.xml

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/Trusts/Trusts.xml

http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Corporations/Corporations.xmi

http://www.omg.org/spec/EDMC-FIBO/ BE / FunctionalEntities/FunctionalEntities .xmi

http://www.omg.org/spec/EDMC-FIBO/ BE /201 50201 / FunctionalEntities/FunctionalEntities.xm i

http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/FunctionalEntities/Publishers.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/CorporateBodies.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/CorporateBodies.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/FormalBusinessOrganizations.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/FormalBusinessOrganizations.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LegalPersons.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/LegalPersons.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/LegallEntities/LEIEntities.xmi

金融行业业务本体：业务实体，v1.0　iii

===== [原文第 4 页] =====

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/LegalEntities/LEIEntities.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/ControlParties.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateControl.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateOwnership.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/OwnershipAndControl/Executives.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/OwnershipParties.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/Partnershipsl/Partnerships.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Partnerships/Partnerships.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/PrivateLimitedCompanies/PrivateLimitedCompanies.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20160201/SoleProprietorships/SoleProprietorships.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts.xmi

http://www.omg.org/spec/EDMC-FIBO/BE/20150201/Trusts/Trusts.xmi

__________________________________________________

注：上述各机器可读文件（规范性与说明性）的最新版本亦可在相应的无版本号 URL 处获取，即去掉“/201xxxxx/”组成部分后所列的 URL。

金融行业业务本体：业务实体，v1.0　iv

===== [原文第 5 页] =====

版权所有 © 2014-2017，EDM Council（企业数据管理协会）

版权所有 © 2014-2017，Object Management Group, Inc.（对象管理组）

规范的使用——条款、条件与声明

本文档中的材料依据下述条款、条件和声明详述一项对象管理组（OMG）规范。本文档不表示承诺在任何公司的产品中实现本规范的任何部分。本文档所含信息如有变更，恕不另行通知。

许可

上述各公司已授予对象管理组（OMG）一项非独占性、免版税、已付清、世界范围的许可，以复制和分发本文档、修改本文档并分发修改后版本的副本。上述各版权所有人均已同意：任何人因使用本文所载规范或使任何计算机软件符合该规范而使用任何此类版权所有人所含材料的行为，均不应被视为侵犯其版权。

在遵守下述全部条款和条件的前提下，本规范版权的所有人特此授予你一项已付清、非独占性、不可转让、永久、世界范围的许可（无再许可权利），用以：基于本规范创建并分发软件和专用规范，以及依照《版权法》（Copyright Act）的规定使用、复制和分发本规范；但须满足：(1) 本规范的任何副本上均出现上述版权声明及本许可声明；(2) 对本规范的使用仅出于信息目的，不将其复制或张贴到任何联网计算机上、不在任何媒体上广播、亦不将其另行转售或以商业目的转让；(3) 不对本规范作任何修改。若你违反上述任何条款或条件，本有限许可自动终止，无需通知。许可终止时，你应立即销毁你持有或控制的所有规范副本。

专利

请采纳者注意，遵循或采纳 OMG 规范可能需要使用某项受专利权保护的发明。OMG 不承担识别任何 OMG 规范可能需要许可的专利、亦不承担对提请其注意的这些专利的法律有效性或范围进行法律调查的责任。OMG 规范仅具前瞻性和建议性。潜在用户应自行保护自己免于承担专利侵权责任。

一般使用限制

任何对本规范的未经授权使用均可能违反版权法、商标法以及通信法规和成文法。本文档包含受版权保护的信息。保留所有权利。未经版权所有人许可，本文档中受版权保护的任何部分均不得以任何形式或任何手段——图形、电子或机械手段，包括复印、录音、磁带录制或信息存储与检索系统——复制或使用。

金融行业业务本体：业务实体，v1.0　v

===== [原文第 6 页] =====

免责声明

尽管本出版物被认为是准确的，但它“按原样”提供，并可能含有错误或排印错误。对象管理组及上述各公司对本出版物不作任何明示或默示的保证，包括但不限于任何所有权保证、适销性默示保证或特定目的适用性保证。在任何情况下，对象管理组或上述任何公司均不对本文所含错误、或任何用户或任何第三方在提供、履行或使用本材料过程中发生的直接、间接、附带、特殊、后果性、信赖或补偿损害（包括利润、收入、数据或使用的损失）承担责任，即使已被告知发生此类损害的可能性。

使用本规范开发的软件，其质量和性能的全部风险由你承担。本免责声明构成授予你的本规范使用许可的必要组成部分。

受限权利标识

美国政府对本材料的使用、复制或披露受以下条款限制：《国防联邦采购条例补充》（DFARS）252.227-7013“技术数据和计算机软件权利”条款 (c)(1)(ii) 项，或《联邦条例汇编》（C.F.R.）第 48 编 52.227-19“商业计算机软件——受限权利”条款 (c)(1) 和 (c)(2) 项，或如国防部 F.A.R. 补充条例 48 C.F.R. 227.7202-2 及其后续版本所规定，或如《联邦采购条例》48 C.F.R. 12.212 及其后续版本所适用地规定。本规范版权所有人如上所示，可经对象管理组联系，地址：Object Management Group, 109 Highland Avenue, Needham, MA 02494, U.S.A.。

商标

CORBA®、CORBA logos®、FIBO®、Financial Industry Business Ontology®、FINANCIAL INSTRUMENT GLOBAL IDENTIFIER®、IIOP®、IMM®、Model Driven Architecture®、MDA®、Object Management Group®、OMG®、OMG Logo®、SoaML®、SOAML®、SysML®、UAF®、Unified Modeling Language®、UML®、UML Cube Logo®、VSIPL® 和 XMI® 是对象管理组（Object Management Group, Inc.）的注册商标。

完整商标清单见：http://www.omg.org/legal/tm_list.htm。文中提及的所有其他产品或公司名称仅用于识别目的，且可能是其各自所有者的商标。

合规

上述版权所有人确认，对象管理组（以其自身或其指定人的身份行事）现在是、且将始终是唯一有权授权计算机软件的开发者、供应商和销售者使用认证标志、商标或其他特殊标识以表明与这些材料相符合的实体。

在本许可条款下开发的软件，当且仅当该软件的合规性完全符合本规范所述适用一致性点的性质时，方可声称与本规范合规或一致。仅部分符合适用一致性点的软件只能声称“基于本规范”，但不得声称与本规范合规或一致。若对象管理组（Object Management Group, Inc.）实施或批准了测试套件，则使用本规范开发的软件只有令人满意地通过该测试套件，方可声称与本规范合规或一致。

金融行业业务本体：业务实体，v1.0　vi

===== [原文第 7 页] =====

OMG 的问题报告程序

所有 OMG 规范均需持续审查与改进。作为该过程的一部分，我们鼓励读者通过主页 http://www.omg.org 上“文档（Documents）”下的“报告缺陷/问题（Report a Bug/Issue）”表单（http://issues.omg.org/issues/create-new-issue）报告他们发现的任何歧义、不一致或不准确之处。

金融行业业务本体：业务实体，v1.0　vii

===== [原文第 8 页] =====

本页有意留白。

金融行业业务本体：业务实体，v1.0　viii
===== [原文第 9 页] =====

目录

1 范围........................................................................................................................1

1.1 概述.......................................................................................................................1

1.2 业务实体的金融行业业务本体范围.........................1

1.2.1 本规范与 FIBO 整体的关系..................................................................1

1.2.2 业务范围......................................................................................................................1

1.3 定义.....................................................................................................................2

1.3.1 定义政策....................................................................................................................2

2 一致性............................................................................................................2

2.1 存在一致性点的应用..........................................................................................2

2.2 一致性点......................................................................................................3

2.2.1 一致的技术应用.........................................................................................3

2.2.2 一致的扩展..........................................................................................................3

3 参考文献...............................................................................................................4

3.1 规范性引用文献...................................................................................................4

3.2 非规范性引用文献............................................................................................5

4 术语与定义...............................................................................................5

5 符号与缩写......................................................................................6

5.1 符号........................................................................................................................6

5.2 缩写.................................................................................................................6

6 补充信息...............................................................................................6

6.1 受众.......................................................................................................................6

6.1.1 标准社群............................................................................................................7

6.1.2 金融行业业务与监管社群.........................................................7

6.1.3 信息技术（IT）架构师、企业架构师与开发者......................7

6.1.4 分类学者与本体学者..................................................................................................7

6.2 致谢.......................................................................................................7

6.3 记法.........................................................................................................................9

7 引言.............................................................................................................11

7.1 受众....................................................................................................................11

7.1.1 本子条款的受众.................................................................................................11

7.1.2 阅读本标准..........................................................................................................11

7.2 规范概述................................................................................................11

7.2.1 非技术性概述.......................................................................................................11

7.2.2 技术性概述.......................................................................................................11

7.3 业务使用场景..........................................................................................12

7.3.1 业务实体使用场景......................................................................................12

8 架构.............................................................................................................13

8.1 概述.....................................................................................................................13

8.2 对其他 FIBO 规范的依赖..............................................................................13

金融行业业务本体：业务实体，v1.0　ix

===== [原文第 10 页] =====

8.3 BE 词汇表的“关于”文件.............................................................................................13

8.4 命名空间定义........................................................................................13

9 模型内容报告...........................................................................................17

9.1 概述.....................................................................................................................17

9.2 模块：法律实体.................................................................................................17

9.2.1 本体：法人......................................................................................................17

9.2.2 本体：正式商业组织............................................................................27

9.2.3 本体：法人团体.................................................................................................36

9.2.4 本体：LEI 实体...................................................................................................42

9.3 模块：公司..................................................................................................45

9.3.1 本体：公司.........................................................................................................45

9.4 模块：合伙企业..................................................................................................50

9.4.1 本体：合伙企业.................................................................................................51

9.5 模块：信托.............................................................................................................62

9.5.1 本体：信托............................................................................................................62

9.6 模块：所有权与控制..................................................................................70

9.6.1 本体：所有权当事方................................................................................................70

9.6.2 本体：控制当事方..............................................................................................77

9.6.3 本体：公司所有权...........................................................................................89

9.6.4 本体：公司控制...........................................................................................93

9.6.5 本体：高管..........................................................................................................103

9.7 模块：按功能定义的业务实体.........................................................117

9.7.1 本体：功能实体..............................................................................................117

9.7.2 本体：发布者...........................................................................................................121

9.8 模块：独资企业....................................................................................123

9.8.1 本体：独资企业...........................................................................................124

9.9 模块：私人有限公司..........................................................................126

9.9.1 本体：私人有限公司.................................................................................126

附录 A：随本规范一并交付的交付物（规范性）.........................129

金融行业业务本体：业务实体，v1.0　x

===== [原文第 11 页] =====

前言

OMG

对象管理组（Object Management Group, Inc.，OMG）成立于 1989 年，是一个开放成员资格的非营利计算机行业标准联盟，负责制定并维护计算机行业规范，用于在分布式异构环境中实现可互操作、可移植和可复用的企业应用。其成员包括信息技术供应商、最终用户、政府机构和学术界。

OMG 成员公司遵循一套成熟、开放的流程编写、采纳并维护其规范。OMG 的规范实现了模型驱动架构®（Model Driven Architecture®，MDA®），通过覆盖多种操作系统、编程语言、中间件与网络基础设施以及软件开发环境的全生命周期企业集成方法，使投资回报率（ROI）最大化。OMG 的规范包括：UML®（统一建模语言®，Unified Modeling Language®）；CORBA®（公共对象请求代理体系结构，Common Object Request Broker Architecture）；CWM™（公共仓库元模型™，Common Warehouse Metamodel™）；以及面向数十个垂直市场的行业特定标准。有关 OMG 的更多信息见 http://www.omg.org/。

OMG 规范

如上所述，OMG 规范涉及中间件、建模和垂直领域框架。所有 OMG 规范均可从 OMG 网站获取：

http://www.omg.org/spec

OMG 的所有正式规范均可从我们的网站免费下载。（实现 OMG 规范的产品可向各供应商获取。）规范副本有 PostScript 和 PDF 两种格式，可从上文所述的规范目录获取，或联系对象管理组（Object Management Group, Inc.）：

OMG 总部

109 Highland Avenue

Needham, MA 02494

USA

电话：+1-781-444-0404

传真：+1-781-444-0320

电子邮件：pubs@omg.org

某些 OMG 规范亦可作为 ISO 标准获取。请查阅 http://www.iso.org

问题

鼓励读者通过以下报告表单报告本规范的任何技术或编辑问题：

http://issues.omg.org/issues/create-new-issue

金融行业业务本体：业务实体，v1.0　xi

===== [原文第 12 页] =====

本页有意留白。

金融行业业务本体：业务实体，v1.0　xii

===== [原文第 13 页] =====

## 1 范围

### 1.1 概述

FIBO 业务实体（Business Entities，BE）规范提供通用及金融领域特定的概念，用于定义法律实体（legal entity）与业务实体，包括但不限于任何可以开立账户、取得贷款、参与证券公募或私募发行、或从事其他需要金融服务的业务活动的实体（例如独资企业、公司、合伙企业或信托，以及政府组织和非营利组织）。

业务实体（BE）规范是称为金融行业业务本体（Financial Industry Business Ontology，FIBO）的规范族的一部分。FIBO 是对合同、产品/服务规范以及治理与合规报告等官方沟通中所使用金融行业术语所表示概念的一个模块化形式模型。金融行业的范围涵盖管理资金的各类组织，包括信用社、银行、信用卡公司、保险公司、消费金融公司、证券经纪公司、投资基金以及某些政府支持企业。本规范提供定义金融服务实体及其相互关系、以及其他可能需要任何种类金融服务的业务实体所需的高层法律与业务实体概念。

《基础》（Foundations）规范描述了所采用的建模记法，以及向领域专家呈现本材料的要求。

### 1.2 业务实体的金融行业业务本体范围

#### 1.2.1 本规范与 FIBO 整体的关系

本规范在金融行业业务本体（FIBO）的总体框架和名目下，描述一组关于业务实体的本体及相关本体，包括法律实体及各类实体形式。本规范所述本体内容采用与所有 FIBO 本体相同的建模框架开发和维护。它通过扩展或引用的方式，使用《基础》（Foundations）中所述“基础性”中层本体的一个子集。

#### 1.2.2 业务范围

本规范的业务范围是金融行业企业、监管者及其他行业参与者认为与金融服务领域相关的全部术语，这些术语描述和/或界定各类业务实体和法律实体。

本规范中概念的范围为下列各项所共有：

- 法律实体。

- 正式组织。

- 界定或描述通过发行股份注册设立的公司及其他形式注册设立实体的术语。

- 界定其他种类法律实体之存在的术语。

- 信托特有的术语。

- 界定上述各类组织之间及内部的所有权与控制等关系的术语。

金融行业业务本体：业务实体，v1.0　1

===== [原文第 14 页] =====

- 不依其法律结构、而是按其角色或功能界定的实体，包括但不限于银行、非营利实体、政府机构、非政府及准非政府组织、国际机构等。

### 1.3 定义

本文中每个概念、属性和个体所对应的人类可读定义，均遵循 ISO 704 [ISO 704] 中规定的定义构建指南编写，类似于典型的亚里士多德式（Aristotelian）定义编写风格。它们由一个业务主题专家团队从多个标准商业与金融行业参考文献以及相关法规改编而来。这些定义的来源材料在可能的范围内均予注明。自最初的 FIBO《基础》规范 [Foundations] RFC 提交以来，FIBO 内容团队开发所依循的过程已有显著演进，多数工作组会议的纪要可从 EDM Council wiki 获取。来自多家领先机构及相关咨询公司的不同 IT 与业务背景的贡献者在该过程中对材料进行了内部评审。内容亦酌情取自最初的 EDM Council 语义库（Semantics Repository）。

#### 1.3.1 定义政策

某些情况下，定义取自第三方来源。为 FIBO 行业术语确定定义的政策如下（对未来迭代和扩展亦同样适用）：

1. 若主题专家未对某术语给出认可的定义，则使用“Barrons DICTIONARY OF FINANCE AND INVESTMENT TERMS, 8th Edition, John Downes and Jordan Elliot Goodman”（《巴伦金融与投资术语词典》第 8 版）。

2. 若某术语及其可接受的定义不在 Barrons 词典中，则以 http://www.investopedia.com/dictionary/ 为权威来源，前提是满足许可要求。

3. 若某术语及其可接受的定义既不在 Barrons 词典中也不在 investopedia 词典中，则以 http://www.bankersalmanac.com/addcon/dictionary/ 为权威来源。

4. 若某术语在这些金融行业来源中无可接受的定义、或不存在于这些金融行业来源中，则以 http://www.merriam-webster.com 为权威来源。

5. 当某金融行业术语的定义与另一行业中相同术语的定义冲突时，FIBO 内采用金融行业的定义。

在所有情况下，取得定义或据以改编的来源均记录在该概念的注释元数据中。

## 2 一致性

### 2.1 存在一致性点的应用

本条款为下列类型的制品定义一致性点：

- FIBO 的技术应用，如逻辑数据模型、XML 模式（schema）、操作性本体、代码及其他技术制品

- FIBO 的扩展

2　金融行业业务本体：业务实体，v1.0

===== [原文第 15 页] =====

- 供业务消费的 FIBO 表示

  - 以图的形式

  - 以电子表格或表的形式

FIBO 技术应用的一致性是最重要的一致性点，因为它涉及“与 FIBO 所定义本体保持一致”意味着什么这一核心问题。

注意，除一致的应用外，还存在若干场景：有人可能在将 FIBO 本体用作业务概念模型的同时，采用自己的设计来满足其需求。对于以正当方式开发常规数据库应用或操作性 OWL 本体的每一种可能途径，无法逐一为其定义特定的一致性点，那样的应用才算良好。

### 2.2 一致性点

这些一致性点由《基础》规范 [Foundations] 中定义的通用 FIBO 一致性点组成，并应用于本规范中的各特定本体。

本规范具有下列一致性点：

#### 2.2.1 一致的技术应用

- 若某技术应用对完整的 FIBO BE 本体集合是 FIBO 模型一致（FIBO Model Conformant）† 的，则该应用满足“FIBO BE 完全模型一致性”（Full FIBO BE Model Conformance）。

- 若某技术应用对某一特定 FIBO BE 本体是 FIBO 模型一致的，则该应用满足该特定本体的“FIBO BE 本体一致性”（FIBO BE Ontology Conformance）。因此，第 9 条款中每个本体各有一个单独的一致性点。

† “FIBO 模型一致”在《基础》规范 [Foundations] 中定义。

#### 2.2.2 一致的扩展

- 若某本体对 BE 中的某本体是 FIBO 扩展一致（FIBO Extension Conformant）† 的，且是 FIBO ODM 一致（FIBO ODM Conformant）† 的，则它满足该本体的“ODM 中的 FIBO BE 扩展”（FIBO BE Extension in ODM）。若这对 BE 中所有本体均成立，则它满足“ODM 中的 FIBO BE 完全扩展”（FIBO BE-Full Extension in ODM）。

- 若某本体对 BE 中的某本体是 FIBO 扩展一致的，且是 FIBO OWL 一致（FIBO OWL Conformant）† 的，则它满足该本体的“OWL 中的 FIBO BE 扩展”（FIBO BE Extension in OWL）。若这对 BE 中所有本体均成立，则它满足“OWL 中的 FIBO BE 完全扩展”（FIBO BE-Full Extension in OWL）。

† “FIBO 扩展一致”、“FIBO ODM 一致”和“FIBO OWL 一致”在《基础》规范 [Foundations] 中定义。

金融行业业务本体：业务实体，v1.0　3

===== [原文第 16 页] =====

## 3 参考文献

### 3.1 规范性引用文献

下列规范性文献通过本文中的引用而构成本规范的条款。对于注明日期的引用文献，其后出的修改或修订均不适用。

| **引用标识** | **描述** |
|---|---|
| [Dublin Core] | DCMI Metadata Terms，都柏林核心元数据倡议（Dublin Core Metadata Initiative）2013-06-14 发布。见 http://www.dublincore.org/documents/dcmi-terms/。 |
| [FIBO Foundations] | Financial Industry business Ontology (FIBO) – Foundations。见 http://www.omg.org/spec/EDMC-FIBO/FND/。 |
| [ISO 1087] | ISO 1087-1:2000 Terminology — Vocabulary — Part 1: Theory and application |
| [MOF Core] | Meta Object Facility (MOF™) Core, v2.4.1. OMG 可用规范，formal/2011-08-07。见 http://www.omg.org/spec/MOF/2.4.1/。 |
| [MOF XMI] | MOF 2/XMI (XML Metadata Interchange) Mapping Specification, v2.4.1. OMG 可用规范，formal/2011-08-09。见 http://www.omg.org/spec/XMI/2.4.1/。 |
| [ODM] | Ontology Definition Metamodel™ (ODM™)。见 http://www.omg.org/spec/ODM/。 |
| [OMG AB Specification Metadata] | OMG 架构委员会关于本体元数据规范的建议。见 http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| [OWL 2] | OWL 2 Web Ontology Language Quick Reference Guide (Second Edition), W3C Recommendation, 2012 年 12 月 11 日。见 http://www.w3.org/TR/2012/REC-owl2-quick-reference-20121211/。 |
| [RDF 1.1] | RDF 1.1 Concepts and Abstract Syntax, W3C Last Call Working Draft。最新版本见 http://www.w3.org/TR/2013/WD-rdf11-concepts-20130723/ |
| [RDF Concepts] | Resource Description Framework (RDF): Concepts and Abstract Syntax. Graham Klyne 与 Jeremy J. Carroll 主编。W3C 推荐，2004 年 2 月 10 日。最新版本见 http:// www.w3.org/TR/rdf-concepts/。 |
| [RDF Schema] | RDF Vocabulary Description Language 1.0: RDF Schema. Dan Brickley 与 R.V. Guha 主编。W3C 推荐，2004 年 2 月 10 日。最新版本见 http:// www.w3.org/TR/rdf-schema/。 |
| [SKOS] | SKOS Simple Knowledge Organization System Reference, W3C 推荐，2009 年 8 月 18 日。见 http://www.w3.org/TR/2009/REC-skos-reference-20090818/。 |
| [UML2] | Unified Modeling Language™ (UML®), version 2.4.1. OMG 规范，formal/2011-08-06。见 http://www.omg.org/spec/UML/2.4.1/。 |

4　金融行业业务本体：业务实体，v1.0
===== [原文第 17 页] =====

| **引用标识** | **描述** |
|---|---|
| [Unicode] | The Unicode Standard, Version 3, The Unicode Consortium, Addison-Wesley, 2000. ISBN 0-201-61633-5，并随新版本的出版不时更新。（最新版本及该标准与 Unicode 字符数据库各版本的其他信息见 http:// www.unicode.org/unicode/standard/versions/。） |
| [UTF-8] | RFC 3629: UTF-8, a transformation format of ISO 10646. F. Yergeau. IETF, 2003 年 11 月，http://www.ietf.org/rfc/rfc3629.txt |
| [W3C Datatypes in RDF and OWL] | XML Schema Datatypes in RDF and OWL, W3C Working Group Note, 2006 年 3 月 14 日。见 http://www.w3.org/TR/2006/NOTE-swbp-xsch-datatypes-20060314/。 |
| [XML Schema Datatypes] | XML Schema Part 2: Datatypes. W3C 推荐，2000 年 5 月 2 日。最新版本见 http://www.w3.org/TR/xmlschema-2/。 |

### 3.2 非规范性引用文献

下列说明性文献在本文或附录的各部分中被引用。

| **引用标识** | **描述** |
|---|---|
| [ODM 1.1 RTF Report] | ODM 1.1 RTF Report，2013 年 11 月。可从 ODM 1.1 RTF 获取，文档编号 ptc/13-08-01。见 http://www.omg.org/cgi-bin/doc?ptc/13-08-01 |
| [OMV] | Ontology Metadata Vocabulary (OMV) - http://omv2.sourceforge.net/（一个为本体级信息提供元数据的标准） |
| [W3C Organization Ontology] | W3C Organization Ontology。见：http://www.w3.org/TR/vocab-org/ |

## 4 术语与定义

就本规范而言，适用下列术语和定义。

内容（Content）

定义：主题材料或元内容。

业务概念模型（Business conceptual model）

定义：一个仅表示业务主题材料、而不涉及任何解决方案设计或数据模型表示的模型。

本体（Ontology）

定义：概念化的形式化。就本规范而言，该形式化以 OWL 表述，并以 ODM 作为其呈现手段；该概念化是对业务主题材料的概念化。

操作性本体（Operational Ontology）

定义：预期在某应用中使用的本体。

金融行业业务本体：业务实体，v1.0　5

===== [原文第 18 页] =====

主题材料（Subject matter）

定义：关于论域中事物的信息；构成口头、书面或艺术表达或再现之基础的本质性事实、数据或观念；常特指（尤其就艺术或文学作品而言）实质内容，以别于形式。

分类体系（Taxonomy）

定义：彼此处于某种分类关系之中的一组术语。

## 5 符号与缩写

### 5.1 符号

本规范未引入任何符号。

### 5.2 缩写

本规范全文使用下列缩写：

- LEI – Legal Entity Identifier（法律实体标识符）

- OWL – Web Ontology Language（Web 本体语言）

- ODM – Ontology Definition Metamodel（本体定义元模型）

- RDF – Resource Definition Framework（资源定义框架）

- SME – Subject Matter Expert（主题专家）

- UML – Unified Modeling Language（统一建模语言）

- URI – Uniform Resource Identifier（统一资源标识符）

- URL – Uniform Resource Locator（统一资源定位符）

- XMI – XML Metadata Interchange（XML 元数据交换）

- XML – eXtensible Markup Language（可扩展标记语言）

仅在本规范各附录中使用的其他符号和缩写于相应附录中给出。

## 6 补充信息

### 6.1 受众

本规范具有下列受众：

- 标准社群

- 金融行业业务与监管社群

- 信息技术（IT）架构师

- 分类学者与本体学者

6　金融行业业务本体：业务实体，v1.0

===== [原文第 19 页] =====

#### 6.1.1 标准社群

预期该受众能够跟踪并验证本规范为本文所定义模型（本体）建立文档的方式。

#### 6.1.2 金融行业业务与监管社群

如一致性条款（第 2 条款）所述，本规范定义概念、这些概念之间的关系、细化这些概念含义的逻辑语句，以及实例化这些概念供业务主题专家使用的知名个体（例如特定监管机构、中央银行和注册登记机构）。某些图中可能存在并非面向该受众的技术细节，以及表中的逻辑表达式，但图所附各表中的概念和注释（包括定义、示例、解释性注释等）对该受众而言应当是可消费且切题的。

#### 6.1.3 信息技术（IT）架构师、企业架构师与开发者

这些受众包括但不限于：

- 工具供应商与开发者

- 其他内容提供方/增强内容提供方

- 业务分析师——在现场使用该模型的任何人，无论其是建模人员、元数据分析师等

- 技术管理

“架构”一节的主要内容预期供这些受众及“分类学者与本体学者”受众阅读和理解。

#### 6.1.4 分类学者与本体学者

本规范中的大部分材料预期供负责为企业开发分类体系和本体的人员阅读和理解。此类人员必须熟悉一阶逻辑、描述逻辑，以及 RDF [RDF Concepts] 和 OWL [OWL 2] 语言的 W3C 规范族。他们还应熟悉这些语言的本体定义元模型 [ODM] 表示。对本受众而言，整部规范都很重要，包括与一致性相关的细节（第 2 条款）、架构与总体方法（第 8 条款），尤其是本体的内容（第 9 条款）。

### 6.2 致谢

提交本规范的组织如下：

- 企业数据管理协会（Enterprise Data Management Council）

下列公司为本规范内容及架构的开发提供了重要的专业知识和资源：

- Adaptive Inc.

- Australia and New Zealand Banking Group（澳新银行集团）

- AVOX/DTCC

- Bank of America（美国银行）

- Barclays Capital（巴克莱资本）

金融行业业务本体：业务实体，v1.0　7

===== [原文第 20 页] =====

- BBH（布朗兄弟哈里曼）

- Bloomberg LP（彭博）

- Business Semantics

- CIBC（加拿大帝国商业银行）

- Citigroup Inc.（花旗集团）

- Credit Suisse Group AG（瑞士信贷集团）

- CUSIP

- The Federal National Mortgage Association (Fannie Mae)（联邦国民抵押贷款协会，房利美）

- David Frankel Consulting

- FacetApp

- Fidelity（富达）

- GoldenSource Corporation

- HSBC Holdings plc（汇丰控股）

- JPMorgan Chase & Co.（摩根大通）

- The Manufacturers Life Insurance Company（宏利人寿保险公司）

- Michigan State University（密歇根州立大学）

- Model Driven Solutions

- Model Systems

- Morgan Stanley（摩根士丹利）

- MphasiS

- National Australia Bank（澳大利亚国民银行）

- No Magic

- Nomos Software

- Nordea Bank（北欧联合银行）

- Oakland University（奥克兰大学）

- OntoAge

- OpenFinance

- PricewaterhouseCoopers L.L.P（普华永道）

- Revelytix

- Sallie Mae（沙利美）

- SAP

- Semantic Arts

- State Street（道富）

- Sungard（ SunGard ）

- SWIFT（环球银行金融电信协会）

- Tahoe Blue

- Thematix Partners LLC

- Thomson Reuters（汤森路透）

- UBS AG（瑞银集团）

- University of British Columbia（不列颠哥伦比亚大学）

- University College Cork（科克大学）

8　金融行业业务本体：业务实体，v1.0

===== [原文第 21 页] =====

- Wells Fargo（富国银行）

- Wizdom Systems, Inc.

### 6.3 记法

本文所含各图均为 ODM 一致的 UML 图，换言之，它们符合 OMG 本体定义元模型 [ODM] 规范中规定的 RDF 与 OWL 的 UML 档案（profile）。这包括所提供各图中使用的 UML 构造型（stereotype）集合及图形记法。

这些图所采用的配色方案包括：

- 基本 OWL 类：白色表示在当前（本地）本体中定义的类，琥珀色表示在某个被导入（被引用）本体中定义的类

- OWL 限制类及其他类表达式（并、交、补）：绿色

- OWL 对象属性：蓝色

- OWL 数据属性：深灰色

- OWL 数据类型：粉色

- OWL 个体：浅灰色

在本规范（及其所依赖的各 FIBO 规范）语境中，模块（module）是一组本体，其相对于 BE 命名空间组织为一个子域，并从文件管理角度组织为一个文件夹。本规范的每个模块包含一个或多个本体（例如公司、法律实体、合伙企业）。每个模块有一个“关于”（about）文件，以表格形式提供关于该模块的元数据。给定模块中的每个主要本体均定义为 ODM 一致的 UML 模型，并同时以 OWL 定义（“关于”文件除外，它仅以 RDF/XML 表达）。规范性本体以 ODM XMI（即符合 ODM 的 RDF 与 OWL 元模型的 XMI）、ODM UML XMI（即符合 ODM 规范中 RDF 与 OWL 的 UML 档案的 XMI）以及 RDF/XML 序列化的 OWL 2 表达。

用于表示描述逻辑表达式的记法（即类明细表中“父类”列内包含本体细节的那些表达式）与《描述逻辑手册》[DL Handbook] 中定义的记法一致。表 6.1 描述了其中一些基础内容。注意，这并非详尽无遗，仅包括 FIBO IND 规范中使用的主要模式，尤其是属性限制方面的模式。

表 6.1 描述逻辑表达式记法

| **构造** | **描述** | **记法** |
|---|---|---|
| **布尔连接词与枚举** | | |
| 交（intersection） | 两个类的交恰由同时是这两个类的实例的那些个体组成。 | C ∩ D |
| 并（union） | 两个类的并包含至少属于这两个类之一的每一个个体。 | C ∪ D |
| 枚举（enumeration） | 枚举通过逐一列举其全部实例来定义一个类。 | oneOf (i₁, i₂, i₃, … iₙ) |
| **属性限制** | | |
| 全称量化（universal quantification） | 全称量化用于描述这样一个类：其所有相关个体都必须是某给定类的实例（即 OWL 中的 allValuesFrom）。 | ∀R.C，其中 R 是关系（属性），C 是约束相关个体全部取值的那个类 |

金融行业业务本体：业务实体，v1.0　9

===== [原文第 22 页] =====

| **构造** | **描述** | **记法** |
|---|---|---|
| 存在量化（existential quantification） | 存在量化用于将一个类定义为所有这样的个体的集合：它们经某特定属性至少与某一个某类的实例相连（即 OWL 中的 someValuesFrom）。 | ∃R.C，其中 R 是关系（属性），C 是约束相关个体部分取值的那个类 |
| 个体值（individual value） | 个体值限制用于描述与某一个特定个体相关联的个体所构成的类（即 OWL 中的 hasValue）。 | ∀R.I，其中 R 是关系（属性），I 是该个体 |
| 精确基数（exact cardinality） | 基数（数目）限制通过限制角色（关系，或 OWL 中的属性）填充子集合的基数来定义类。精确基数限制将可能填充子的基数限定为恰为指定的数目。 | = n R（非受限限制）；= n R.C（受限限制，即含 onClass 或 onDataRange） |
| 最大基数（maximum cardinality） | 最大基数限制将可能填充子的基数限定为至多指定的数目（含）。 | ≤ n R（非受限限制）；≤ n R.C（受限限制） |
| 最小基数（minimum cardinality） | 最小基数限制将可能填充子的基数限定为至少指定的数目（含）。 | ≥ n R（非受限限制）；≥ n R.C（受限限制） |
| **类公理** | | |
| 等价类（equivalent classes） | 若两个类恰含相同的个体，则认为它们等价。 | C ≡ D |
| 不相交类（disjoint classes） | 不相交意味着属于一个类即明确排除属于另一个类。 | C ¬ D |

在本文各表针对限制的表格表示中，图所示限制的标识符以括号形式紧跟在逻辑表达式之后。这些标识符不属于逻辑的一部分，纳入它们是为了便于比对。这些标识符依照 FIBO《基础》规范 [FIBO Foundations] 中确立的先例命名，即本体的命名空间前缀后接一个唯一编号。此外，某些限制是嵌套的，其中嵌入（嵌套）限制的内容也以括号形式包含在内。在这些情况下，所有标识符均以括号形式紧跟在复杂限制的完整规定之后一并给出。还要注意，在存在括号嵌套元素的复杂限制情形中，用作属性与角色填充子之间分隔符的“点记法”被嵌入的括号式填充子定义所取代。从描述逻辑的视角看，“角色”本质上就是 OWL 中的属性，而角色“填充子”（filler）是在给定公理（即某限制或其他逻辑表达式）中为该角色提供取值的类或个体。

对 FIBO 中规定的绝大多数属性限制而言，这些限制被定义为类成员资格的必要条件，而非充分条件。因此，各表默认以必要条件为准，仅当某限制施加的是充分条件时才会予以说明。

10　金融行业业务本体：业务实体，v1.0

===== [原文第 23 页] =====

## 7 引言

### 7.1 受众

鼓励读者阅读第 6.1 子条款关于本标准不同预期受众的内容。

#### 7.1.1 本子条款的受众

本子条款的受众是任何希望从业务或技术角度理解本标准的人。

#### 7.1.2 阅读本标准

技术受众（传统技术与语义技术两方面）请阅读“架构”一节（第 8 条款）。

业务受众（金融行业参与者、监管者及其他人员）请阅读本引言。

本标准定义的业务内容预期既以面向业务的格式、又以完整的技术格式呈现。后者仅供技术与标准受众消费。本规范界定本标准的内容，以及将其呈现给业务领域读者的方式。

### 7.2 规范概述

#### 7.2.1 非技术性概述

受众：业务读者

本规范提供业务实体术语、定义和关系的一个模型。该模型不含任何技术设计内容，是业务实体概念的一种表示。本规范描述实现这一目标的技术安排、对将在本地扩展本内容或对本模型提出更新的语义建模人员提出的要求，以及本内容及未来扩展向业务领域参与者呈现所依循的要求，使他们在无需任何正式技术培训的情况下即可理解并评审模型内容。

#### 7.2.2 技术性概述

受众：技术架构师

本模型内容的开发和维护以统一建模语言（UML）作为建模工具框架，但所有模型内容均以 Web 本体语言（OWL）的形式构造构建。这一点通过 OMG 的本体定义元模型（ODM）规范实现。

本规范对 ODM 规范的使用限于一个特定的 OWL 构造子集，并且对所用每个 OWL 构造分别限定所允许的 UML 基类范围，如《FIBO 基础》[FIBO Foundations] 规范中所定义。

模型内容以 XMI 文件形式的序列化 ODM UML 提供（“ODM XMI”）；以 XMI 文件形式的序列化 UML 提供（“UML XMI”）；并以 RDF/XML 语法的 OWL 文件提供。各交付物在附录 A 中描述。

金融行业业务本体：业务实体，v1.0　11

===== [原文第 24 页] =====

### 7.3 业务使用场景

#### 7.3.1 业务实体使用场景

本规范支持若干业务场景，包括：

- 法律实体识别

  - 与（哑）LEI 相辅相成的所有权与控制层级需在某处维护；面向业务实体的 FIBO 包含这些关系的语义，并构成构建这一支撑性用途的概念模型。

- 交易跟踪

- 交易对手信用风险

12　金融行业业务本体：业务实体，v1.0
===== [原文第 25 页] =====

## 8 架构

### 8.1 概述

模块化本体架构的总体方法在 FIBO《基础》规范 [FIBO Foundations] 中给出。业务实体（BE）规范利用了该模块化方法与架构。它在《基础》规范之上扩展了若干附加模块：(1) 公司（Corporations）、(2) 功能实体（Functional Entities）、(3) 法律实体（Legal Entities）、(4) 所有权与控制（Ownership and Control）、(5) 合伙企业（Partnerships）、(6) 私人有限公司（Private Limited Companies）、(7) 独资企业（Sole Proprietorships）和 (8) 信托（Trusts）。

### 8.2 对其他 FIBO 规范的依赖

如上所述，BE 扩展了《基础》[Foundations] 规范中定义的概念。《基础》各本体包含诸如合同之类的法律概念、诸如产品与服务提供之类的业务概念、以及分类方案、标识方案、日期与时间等一般概念。BE 还依赖《语言、国家与代码》（Languages, Countries, and Codes，LCC）规范 [1] 中 ISO 3166 国家代码与国家 subdivisions 的概念，《基础》规范用 LCC 来规定货币代码。此外，BE 规范依赖 OMG 架构委员会的《规范元数据》建议 [2]。

### 8.3 BE 词汇表的“关于”文件

业务实体（以及所有 FIBO 规范）的“关于”文件提供描述 BE 及其各模块的内容，对本文规范中的内容形成补充，并在某些情况下以 RDF/XML 元数据的形式与其重复。设计这些文件的目的：(1) 为直接下载机器可读内容（经由内容协商）、并将其导入能够解释和显示这些文件的工具的人们，描述该规范的机器可读内容；(2) 供在 OMG 网站上为本规范文档打标签之用；(3) 在 AboutBE-1.0.rdf 的情况下提供一个导入其余所有文件（包括全部 FND）的高层本体，以便利使用。

### 8.4 命名空间定义

BE 所需使用的对应于外部元素的命名空间和前缀，包括 FIBO《基础》规范中列出的全部命名空间和前缀。表 8.1 列出 BE 所依赖的、FIBO 之外的前缀和命名空间。表 8.2 提供使用业务实体规范所需的前缀和命名空间。使用《基础》[Foundations] 规范所需的相关命名空间和前缀已在其中给出，此处不再重复。表 8.1 和表 8.2 中给出的前缀是规范性的，任何一致的扩展都必须使用这些前缀。

表 8.1 被引用/外部词汇表的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| rdf | http://www.w3.org/1999/02/22-rdf-syntax-ns# |
| rdfs | http://www.w3.org/2000/01/rdf-schema# |
| owl | http://www.w3.org/2002/07/owl# |
| xsd | http://www.w3.org/2001/XMLSchema# |

金融行业业务本体：业务实体，v1.0　13

===== [原文第 26 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| dct | http://purl.org/dc/terms/ |
| skos | http://www.w3.org/2004/02/skos/core# |
| sm | http://www.omg.org/techprocess/ab/SpecificationMetadata/ |
| lcc-lr | http://www.omg.org/spec/LCC/Languages/LanguageRepresentation/ |
| lcc-639-1 | http://www.omg.org/spec/LCC/Languages/ISO639-1-LanguageCodes/ |
| lcc-cr | http://www.omg.org/spec/LCC/Countries/CountryRepresentation/ |
| lcc-3166-1 | http://www.omg.org/spec/LCC/Countries/ISO3166-1-CountryCodes/ |

如《基础》[Foundations] 规范所述，FIBO 采用的命名空间方法以 OMG 指南为依据，构造如下：

- 标准前缀 http://www.omg.org/spec/

- 族名 EDMC-FIBO

- 规范缩写：此处为 BE

- 模块名

- 本体名

注意，FIBO 各本体的 URI/IRI 策略采用“斜杠”而非“井号”方式，以便于服务器端应用。命名空间前缀按下述方式构造，各组成部分以“-”分隔：

- 规范族名 fibo

- 规范缩写：be

- 模块名的缩写

- 本体名的缩写

与 FIBO 业务实体（BE）各本体对应的命名空间和前缀汇总于表 8.2。这些命名空间按模块给出，模块内按字母顺序排列，并不意在表达任何导入关系。该表包括属于本规范机器可读交付物、但不要求纳入各主要本体导入闭包的“关于”文件的命名空间定义。

表 8.2 FIBO 业务实体的前缀和命名空间

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-be | http://www.omg.org/spec/EDMC-FIBO/BE/AboutBE/ |
| fibo-be-1.0 | http://www.omg.org/spec/EDMC-FIBO/BE/1.0/AboutBE-1.0/ |
| fibo-be-corp-mod | http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/AboutCorporations/ |
| fibo-be-corp-corp | http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/ |

14　金融行业业务本体：业务实体，v1.0

===== [原文第 27 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-be-fct-mod | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/AboutFunctionalEntities/ |
| fibo-be-fct-fct | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/FunctionalEntities/ |
| fibo-be-fct-pub | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers/ |
| fibo-be-le-mod | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/AboutLegalEntities/ |
| fibo-be-le-cb | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/ |
| fibo-be-le-fbo | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/ |
| fibo-be-le-lp | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |
| fibo-be-le-lei | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LEIEntities/ |
| fibo-be-oac-mod | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/AboutBEOwnershipAndControl/ |
| fibo-be-oac-cpty | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/ |
| fibo-be-oac-cctl | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl/ |
| fibo-be-oac-cown | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership/ |
| fibo-be-oac-exec | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives/ |
| fibo-be-oac-opty | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/ |
| fibo-be-ptr-mod | http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/AboutPartnerships/ |
| fibo-be-ptr-ptr | http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships/ |
| fibo-be-plc-mod | http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/AboutPrivateLimitedCompanies/ |
| fibo-be-plc-plc | http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies/ |
| fibo-be-spa-mod | http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/AboutSoleProprietorships/ |
| fibo-be-spa-spa | http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships/ |
| fibo-be-tr-mod | http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/AboutTrusts/ |

金融行业业务本体：业务实体，v1.0　15

===== [原文第 28 页] =====

| **命名空间前缀** | **命名空间** |
|---|---|
| fibo-be-tr-tr | http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts/ |

16　金融行业业务本体：业务实体，v1.0

===== [原文第 29 页] =====

## 9 模型内容报告

### 9.1 概述

本条款定义组成业务实体（BE）规范内容的各本体中规定的术语、定义、关系和附加逻辑。

### 9.2 模块：法律实体（Legal Entities）

表 9.1 法律实体模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Legal Entities |
| sm:moduleAbbreviation | FIBO-BE-LE |
| sm:moduleVersion | 1 |
| sm:moduleAbstract | 本模块包含定义法律人格及一般业务实体之基础的本体。它们包括对各类实体的形式语义的定义，其中包括在 ISO 法律实体标识符（LEI）工作意义上被视为“法律实体”的那些实体、实体之间的关系、组织的组成部分、成员资格、分类、地址关系等。本模块依赖并扩展若干 FIBO《基础》模块，特别是描述正式组织、所有权与控制关系的那些模块，并因此直接或间接地依赖它们各自所依赖的本体。 |

#### 9.2.1 本体：法人（Legal Persons）

本本体定义法律人格（legal personhood）概念。此处定义的法人（legal person）是任何能够自身招致责任的法人或组织。

表 9.2 法人本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Indicators |
| sm:fileAbbreviation | fibo-ind-ind-ind |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/IND/Indicators/Indicators/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/IND/20160801/Indicators/Indicators/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/ |

（译注：本表 sm:filename、sm:fileAbbreviation 及 IRI 取值在原文中如此，疑为原规范排版错误；按上下文该本体应为 LegalPersons／fibo-be-le-lp。）

金融行业业务本体：业务实体，v1.0　17

===== [原文第 30 页] =====

[图] 原文第 30 页为整页插图（图题：图 9.1 —— 签署人定义），图见原文档

18　金融行业业务本体：业务实体，v1.0

===== [原文第 31 页] =====

[图：图 9.2 —— 法人的定义，图见原文档]

法人是具有责任能力、并在某个司法管辖区被承认为法人的代理。法人可以有一个目的（objective），并可以指派一名签署人。

金融行业业务本体：业务实体，v1.0　19

===== [原文第 32 页] =====

[图：图 9.3 —— 授权委托书定义，图见原文档]

[图：图 9.4 —— 法律实体定义，图见原文档]

法律实体是在恰好一个司法管辖区内设立（organized）、且不能是自然人（即不能是人类个体）的法人。

20　金融行业业务本体：业务实体，v1.0
===== [原文第 33 页] =====

[图：图 9.5 —— 业务实体的定义，图见原文档]

业务实体是至少有一个业务目的、并可以持有任意数目执照的正式组织。业务实体的示例包括公司、合伙企业、独资企业、某些种类的有限责任组织、某些种类的信托等。

金融行业业务本体：业务实体，v1.0　21

===== [原文第 34 页] =====

[图：图 9.6 —— 营业执照的定义，图见原文档]

营业执照是在某个司法管辖区得到承认、恰好适用于一个业务实体、并恰好在一个日期期间内有效的执照。它通常允许该业务在承认它的司法管辖区内开展经营。

22　金融行业业务本体：业务实体，v1.0

===== [原文第 35 页] =====

[图：图 9.7 —— 法人层次结构，图见原文档]

表 9.3 法人概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BusinessEntity（业务实体） | 定义：为从事业务活动而依商法组建和管理的实体。解释性注释：各国法律体系中界定了多种类型的业务实体，包括公司、合作社、合伙企业、独资企业、个体经营者、有限责任公司、某些信托及信托公司等。具体规则因国家以及州或省而异。FIBO 按地区定义了美国、英国和欧盟一些较广为认可的类型。但是，约束特定实体类型的法规——即使那些被描述为大致等价的类型——在不同司法管辖区之间也各不相同。改编自：http://en.wikipedia.org/wiki/Types_of_business_entity；改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：FormalOrganization；属性限制：hasObjective.BusinessObjective（fibo-be-le-lp-08）；属性限制：≥ 0 holds.License（fibo-be-le-lp-09） |

金融行业业务本体：业务实体，v1.0　23

===== [原文第 36 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BusinessLicense（营业执照） | 定义：允许持有人在某个司法管辖区内、在某段时期内经营业务或从事特定职业的执照。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：License；属性限制：isRecognizedIn.Jurisdiction（fibo-be-le-lp-11）；属性限制：= 1 appliesTo.BusinessEntity（fibo-be-le-lp-12）；属性限制：= 1 holdsDuring.DatePeriod（fibo-be-le-lp-13） |
| BusinessObjective（业务目的） | 定义：反映某业务的战略目标与方向的目的。解释性注释：业务目的使一个组织能够界定其目标与方向。公司在其运营的各个层面运用战略与战术来实现其目的。这些目的界定了公司配置资源的方式以及它可能具有的优势、劣势和机遇。目的一旦实施，公司通常不再变更，除非情况发生变化。为组织设定清晰的航向是其成功的关键。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Objective |
| CharteredLegalPerson（特许法人） | 定义：由皇家特许状（royal charter）或敕令设立的法人。示例：名称中带“Royal Institute”（皇家学会）的任何机构。此外，在君主国或公国，大学通常由皇家特许状设立（对较古老的大学而言，往往早于任何枢密院，即系由君主直接设立）。英格兰银行和英国广播公司（BBC）亦经皇家特许状注册设立。 | 父类：JuridicalPerson |
| JuridicalPerson（拟制法人，又称 artificial person、juridical entity、juristic person） | 定义：一种实体（如商行），它不是单个自然人（人类个体），而是经法律授权承担义务与权利、被承认为具有独立身份即法律人格的法律主体。定义来源：Black's Law Dictionary Free Online，见 http://thelawdictionary.org/juridical-person | 父类：LegalEntity、FormalOrganization |

24　金融行业业务本体：业务实体，v1.0

===== [原文第 37 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| LegalEntity（法律实体） | 定义：能够谈判合同、承担金融义务并偿还债务、依某司法管辖区的法律设立的合伙企业、公司或其他组织。示例：合格法律实体的示例包括但不限于：所有金融中介机构；银行与金融公司；为其他资本结构发行权益、债务或其他证券的所有实体；在交易所上市的所有实体；交易股票或债务的所有实体、投资载体（包括作为公司实体或集体投资协议设立的共同基金、养老基金和另类投资载体——包括伞形基金及伞形结构下的基金、对冲基金、私募股权基金等）；受金融监管机构管辖的所有实体及其关联方、子公司和控股公司；金融交易的对手方。范围注释：“法律实体”一词包括但不限于在法律上或财务上对金融交易的履行负责、或在其司法管辖区内拥有独立订立法律合同之权利的唯一当事方，无论其是否注册成立或以其他方式构成（例如信托、合伙、合同）。它排除自然人，但包括政府组织和超国家机构。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012，legal entity 词条；改编自：ISO 17442, Financial services - Legal Entity Identifier (LEI), first edition, 2012-06-01, 第 3.1 节 | 父类：LegalPerson；属性限制：= 1 isOrganizedIn.Jurisdiction（fibo-be-le-lp-07）；类公理：¬ NaturalPerson |
| LegalPerson（法人） | 定义：能够招致法律义务并可在法律上被起诉的任何实体。解释性注释：拥有法律人格意味着能够在某一法律体系内拥有法律权利和义务，例如订立合同、起诉与被诉。法律人格是法律能力的前提条件，即任何法人变更（订立、转移等）权利和义务的能力。改编自：http://en.wikipedia.org/wiki/Legal_personalit | 父类：AutonomousAgent；属性限制：≥ 1 isRecognizedIn.Jurisdiction（fibo-be-le-lp-06）；属性限制：≥ 1 hasCapacity.Liability（fibo-be-le-lp-01） |
| NaturalPerson（自然人） | 定义：在法律看来能够承担义务的成年之人。 | 父类：LegalPerson、Adult；类公理：¬ IncapacitatedAdult |

金融行业业务本体：业务实体，v1.0　25

===== [原文第 38 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NotForProfitObjective（非营利目的） | 定义：反映某组织的慈善、教育、宗教、人道主义、公共服务或其他非营利目标的目的。解释性注释：并非所有业务活动的目的都是为其所有人赚取利润。非营利组织赚取或受赠的全部金钱均用于追求该组织的目标。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；改编自：http://www.investopedia.com/terms/n/not-for-profit.asp | 父类：Objective；类公理：¬ ProfitObjective |
| PowerOfAttorney（授权委托书） | 定义：一方（委托人 principal）给予另一方（代理人 agent 或受托代理人 attorney-in-fact）的书面法律授权，使其代表委托人行事。它可以是 (1) 一般授权书（general power of attorney），授权代理人总体上代表委托人行事；或 (2) 特别授权书（special power of attorney），仅限于特定行为或情形。受托代理人在其权限范围内作出的决定和采取的行动对委托人具有法律约束力。授权委托书仅在委托人在世且未变为残疾或丧失行为能力期间持续有效。虽然它常授予委托人的律师，但成为受托代理人并不需要是执业律师。改编自：http://www.businessdictionary.com/definition/power-of-attorney.html | 父类：LegalCapacity；属性限制：≥ 1 isConferredOn.NaturalPerson（fibo-be-le-lp-02） |
| ProfitObjective（营利目的） | 定义：反映对某种财务利益追求的目的，当某项业务活动所获收入超过维持该活动所需的开支、成本和税费时，该利益即可实现。解释性注释：所得的任何利润归该业务的所有人，他们可以决定将其用于该业务，也可以不作此决定。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；改编自：http://www.investopedia.com/terms/p/profit.asp | 父类：BusinessObjective |
| PublicPurpose（公共目的，公共利益） | 定义：反映一般被认为由全体民众共享、并意在惠及全体民众的价值观的目的。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；改编自：http://www.yourdictionary.com/public-purpose | 父类：Objective |
| ReligiousObjective（宗教目的） | 定义：反映某组织宗教目标的非营利目的。 | 父类：NotForProfitObjective |

26　金融行业业务本体：业务实体，v1.0

===== [原文第 39 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Signatory（签署人） | 定义：具有代表某法人签署合同之能力的某代理。 | 父类：PartyInRole；属性限制：= 1 hasIdentity.NaturalPerson（fibo-be-le-lp-03）；属性限制：isPlayedBy (≥ 1 hasCapacity.SignatoryCapacity)（fibo-be-le-lp-04、fibo-be-le-lp-05） |
| StatutoryBody（法定机构） | 定义：由政府设立、在某领域活动中审理证据并作出裁判的机构。改编自：http://www.collinsdictionary.com/dictionary/english/statutory-body | 父类：JuridicalPerson |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| designatesSignatory（指派签署人） | 定义：指派可代表该法人签署合同的某参与方。 | 父属性：designates；定义域：LegalPerson；值域：Signatory |
| hasObjective（有目的） | 定义：将某代理与其力图在某个时间框架内、以可用资源达成的某一特定目的（结果）相关联。改编自：http://www.businessdictionary.com/definition/objective.html | 父属性：has；定义域：AutonomousAgent；值域：Objective |
| isOrganizedIn（设立于） | 定义：指明某法律实体据以设立所依法律的司法管辖区。 | 父属性：isRecognizedIn；定义域：LegalEntity；值域：Jurisdiction |
| isRecognizedIn（被承认于） | 定义：指明某法人获授权开展业务、或某协议可被承认并可能被强制执行的司法管辖区。 | 定义域：(Agreement ∪ LegalPerson)（译注：原文排版为“(Agreement LegalPerson)”，应为并集，并集符号在提取中丢失）；值域：Jurisdiction |

#### 9.2.2 本体：正式商业组织（Formal Business Organizations）

本本体定义正式商业组织及相关概念。本本体涵盖组织的组成部分、成员资格、分类、地址关系及一般适用于正式商业组织的其他属性。正式商业组织这一概念构成在其他 FIBO-BE 本体中阐发各类组织（注册设立的与未注册设立的组织）类型的基础。

金融行业业务本体：业务实体，v1.0　27

===== [原文第 40 页] =====

表 9.4 正式商业组织本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | FormalBusinessOrganizations |
| sm:fileAbbreviation | fibo-be-le-fbo |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/FormalBusinessOrganizations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

[图：图 9.8 —— 正式商业组织层次结构，图见原文档]

28　金融行业业务本体：业务实体，v1.0
===== [原文第 41 页] =====

[图] 原文第 41 页为整页插图（图题：图 9.9 —— 正式设立组织的成员），图见原文档

金融行业业务本体：业务实体，v1.0　29

===== [原文第 42 页] =====

[图] 原文第 42 页为整页插图（图题：图 9.10 —— 正式设立的组织），图见原文档

30　金融行业业务本体：业务实体，v1.0

===== [原文第 43 页] =====

[图] 原文第 43 页为整页插图（图题：图 9.11 —— 行业板块分类；图 9.12 —— 组织标识符），图见原文档

金融行业业务本体：业务实体，v1.0　31

===== [原文第 44 页] =====

[图：图 9.13 —— 非营利组织，图见原文档]

表 9.5 正式商业组织概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Branch（分支机构） | 定义：商业组织或公司中被标识为分支机构的一部分。 | 父类：OrganizationalSubUnit |
| Division（事业部） | 定义：公司的一部分，如某条业务线，可能有单独的会计或报告要求。 | 父类：OrganizationalSubUnit |

32　金融行业业务本体：业务实体，v1.0

===== [原文第 45 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FormallyConstitutedOrganization（正式设立的组织） | 定义：其各主体方（principals）之间存在某种正式合同性协议的任何组织。 | 父类：FormalOrganization；属性限制：≥ 0 isClassifiedBy.OrganizationIndustrySectorClassification（fibo-be-le-fbo-01）；属性限制：≥ 1 isGovernedBy.OrganizationCoveringAgreement（fibo-be-le-fbo-02）；属性限制：≥ 0 isIdentifiedBy.OrganizationIdentifier（fibo-be-le-fbo-06） |
| FormallyConstitutedOrganizationMember（正式设立组织的成员） | 定义：某个正式设立组织的成员。 | 父类：OrganizationMember；属性限制：isPlayedBy (isMemberOf.FormallyConstitutedOrganization)（fibo-be-le-fbo-04、fibo-be-le-fbo-07） |
| JointVenture（合资企业） | 定义：两个或更多业务实体之间的正式合资事业。 | 父类：FormallyConstitutedOrganization |
| NonGovernmentalOrganization（非政府组织，NGO） | 定义：作为公民群体、独立于政府运作的非营利组织。解释性注释：NGO 既非政府的组成部分，亦非传统的营利企业。NGO 通常由普通公民设立，其资金可来自政府、基金会、企业或个人。解释性注释：NGO 有时被称为公民社会，在社区、国家和国际层面组织起来，以服务于特定的社会或政治目的，其性质是合作性的而非商业性的。解释性注释：某些 NGO 完全回避正式资金，主要靠志愿者运作。NGO 是从事广泛活动的高度多样化的组织群体，在世界不同地区采取不同形式。某些可能具有慈善地位，另一些则可能基于社会目的的承认而注册享受税收豁免。还有一些可能是政治、宗教或其他利益集团的前台组织。改编自：http://www.investopedia.com/ask/answers/13/what-is-non-government-organization.asp；改编自：https://en.wikipedia.org/wiki/Non-governmental_organization | 父类：NotForProfitOrganization；属性限制：hasObjective.PublicPurpose（fibo-be-le-fbo-10） |

金融行业业务本体：业务实体，v1.0　33

===== [原文第 46 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NotForProfitOrganization（非营利组织，non-profit organization） | 定义：将其盈余收入用于进一步实现其宗旨或使命、而非将盈余收入作为利润或红利分配给组织所有人（董事、投资者或同等者）的组织。解释性注释：在美国，非营利组织是明确无需就其收入纳税的协会。此类组织因其社会合意的目标（例如医院、慈善组织等）、或因其满足美国国家税务局（IRS）所定的某组要求而获得此项豁免。解释性注释：非营利组织的图景高度多样，尽管许多人已把 NPO 与慈善组织联系起来。慈善组织确实构成该部门中常常引人注目或可见的一面，但还存在许多其他类型的非营利组织。总体而言，它们或服务于会员、或服务于社区。服务会员的组织包括互助会、合作社、工会、信用社、行业协会、体育俱乐部、退休人员俱乐部及其他惠及特定人群（即组织会员）的组织。服务社区的组织通常侧重于在全球或本地范围内向社区整体提供服务：实施人类服务项目或工程、援助与发展项目、医学研究、教育与健康服务等。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012；改编自：https://en.wikipedia.org/wiki/Nonprofit_organization | 父类：FormalOrganization；属性限制：hasObjective.NotForProfitObjective（fibo-be-le-fbo-08）；属性限制：(¬ hasObjective.ProfitObjective)（fibo-be-le-fbo-09）（译注：否定符号“¬”在原文提取中丢失，此处按 FIBO 模型补入） |
| OrganizationCoveringAgreement（组织涵盖协议） | 定义：正式组织中各主体方之间的正式协议，涵盖各主体方之间以及各主体方与该实体之间的关系。 | 父类：WrittenContract |
| OrganizationIdentificationScheme（组织标识方案） | 定义：为业务实体定义识别代码的正式方案。 | 父类：IdentificationScheme；属性限制：defines.OrganizationIdentifier（fibo-be-le-fbo-03） |
| OrganizationIdentifier（组织标识符） | 定义：唯一标识某个正式组织的文本代码；补充说明：可用此类代码识别的事物包括但不限于法律实体。在最一般层面，它可以是基金的标识符、法律实体的标识符、信托的标识符，或 LEI 范围（拟制人加信托）内事物的标识符。 | 父类：Identifier |
| OrganizationIndustrySectorClassification（组织行业板块分类） | 定义：按组织所经营行业板块对组织进行的分类。 | 父类：Reference；属性限制：classifies.FormallyConstitutedOrganization（fibo-be-le-fbo-05） |

34　金融行业业务本体：业务实体，v1.0

===== [原文第 47 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| OrganizationalSubUnit（组织子单元） | 定义：作为某个更大正式组织之一部分、且仅在该正式组织语境内才得到完全承认的组织；换言之，它本身不是法律实体。 | 父类：FormalOrganization |
| RegisteredAddress（注册地址） | 定义：实体注册登记时所用、且可向其送达法律文书的地址。 | 父类：PostalAddress（PhysicalAddress） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasEquity（有权益） | 定义：该正式设立的组织拥有某种形式的股东权益。 | 父属性：has；定义域：FormallyConstitutedOrganization；值域：StockholdersEquity |
| hasInternalEntity（有内部实体） | 定义：该组织拥有被正式定义为内部实体的某组成部分，例如用于报告、管理或会计目的。 | 父属性：hasSubUnit；定义域：FormallyConstitutedOrganization；值域：OrganizationalSubUnit |
| hasOperatingAddress（有经营地址） | 定义：该组织开展其经营活动的地址。 | 父属性：has；定义域：FormallyConstitutedOrganization；值域：Address |
| hasPrimaryAddress（有主要地址） | 定义：寄往该组织的信函可投递的主要地址；即其总部地址。 | 父属性：has；定义域：FormallyConstitutedOrganization；值域：Address |
| hasRegisteredAddress（有注册地址） | 定义：该组织拥有其注册登记时所用、且可向其送达法律文书的地址。 | 父属性：has；定义域：FormallyConstitutedOrganization；值域：RegisteredAddress |
| hasSignatory（有签署人） | 定义：拥有被授权代表该实体签署合同的参与方。 | 父属性：hasPartyInRole；定义域：FormallyConstitutedOrganization；值域：Signatory |
| hasSubUnit（有子单元） | 定义：该公司拥有分支机构，该机构是该公司的一部分。该分支机构可在另一国家，或在该公司注册登记（注册设立）所在的国家。 | 父属性：hasPart；属性公理：为 isSubUnitOf 的逆；定义域：FormallyConstitutedOrganization；值域：OrganizationalSubUnit |

金融行业业务本体：业务实体，v1.0　35

===== [原文第 48 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isSubUnitOf（是……的子单元） | 定义：该组织是某个正式设立组织的子单元，具有并发挥着作为该组织一个正式组成部分（如分支机构）的角色与功能。 | 父属性：isPartOf；定义域：OrganizationalSubUnit；值域：FormallyConstitutedOrganization |

#### 9.2.3 本体：法人团体（Corporate Bodies）

本本体定义确立司法上的人或拟制人（特别是法人团体，包括以股权、以保证、以协议方式注册设立的团体）之法律人格的基本机制。

表 9.6 法人团体本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | CorporateBodies |
| sm:fileAbbreviation | fibo-be-le-cb |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/ |
| owl:VersionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/LegalEntities/CorporateBodies/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

36　金融行业业务本体：业务实体，v1.0
===== [原文第 49 页] =====

[图] 原文第 49 页为整页插图（图题：图 9.14 —— 公司的种类；图 9.15 —— 公司的定义），图见原文档

金融行业业务本体：业务实体，v1.0　37

===== [原文第 50 页] =====

[图] 原文第 50 页为整页插图（图题：图 9.16 —— 章程的种类；图 9.17 —— 法人团体分类体系），图见原文档

38　金融行业业务本体：业务实体，v1.0

===== [原文第 51 页] =====

表 9.7 法人团体概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BenefitCorporation（共益公司） | 定义：依特定州立法设立、以提供某种既定社会效益、并相应放宽股东回报最大化义务的非营利公司。解释性注释：这是美国特有的一类非营利公司，由多个州的近期立法界定。例如在加利福尼亚州，共益公司可依其目的定义为公共利益公司或互益公司。改编自：www.bcorporation.net；参见：http://www.business.ca.gov/Portals/0/Home/Docs/AB%202641%20SOS.pdf | 父类：NotForProfitCorporation |
| BodyIncorporatedThroughAgreement（经协议注册设立的团体） | 定义：具有法律人格、经各主体方之间某项协议而设立的团体，且无将各主体方与责任隔离开的股权或保证工具。 | 父类：Corporation |
| BodyIncorporatedWithGuarantee（以保证注册设立的团体） | 定义：无股本、其成员责任以每名成员于该公司清算时承诺出资的数额为限的注册设立实体。 | 父类：Corporation；类公理：¬ BodyIncorporatedThroughAgreement；属性限制：≥ 0 isGovernedBy.BodyLimitedByGuaranteePrincipalsAgreement（fibo-be-le-cb-06） |
| BodyLimitedByGuaranteePrincipalsAgreement（保证有限责任团体主体方协议） | 定义：保证有限责任团体各主体方之间的正式协议。 | 父类：OrganizationCoveringAgreement |
| CommonInterestDevelopmentCorporation（共同利益开发公司） | 定义：依特定州立法、作为业主协会（homeowners' association）之业务实体而设立的非营利公司。解释性注释：共同利益开发（common interest development）通常是住宅的一种类型，由独立产权单元（如共管公寓、联排别墅或独栋住宅）组成，共享游泳池、绿化和停车等公共区域的所有权。共同利益开发（亦称社区利益开发或 CID）由业主协会管理。示例：http://www.dre.ca.gov/files/pdf/re39.pdf；改编自：http://www.nolo.com/dictionary/common-interest-development-term.html | 父类：NotForProfitCorporation |
| CompanyIncorporatedByGuarantee（以保证注册设立的公司） | 定义来源：www.investorwords.com | 父类：BodyIncorporatedWithGuarantee |

金融行业业务本体：业务实体，v1.0　39

===== [原文第 52 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Corporation（公司） | 定义：被当作一个实体对待的正式组织——即与其所有人相区别的拟制人或法律实体——由国家或国度的法律创建、或在国家或国度法律的授权下创建。解释性注释：公司有三个显著特征：(1) 所有权与经营管理及一般责任相分离，即其对债权人的责任以自身资源为限，不同于某些合伙企业和独资企业；(2) 能够谈判合同并拥有财产；(3) 所有权可转让，不受成员变动或其股东寿命的影响。解释性注释：公司由董事会管理或在董事会指导下管理，董事会通常决定公司政策。高级管理人员管理公司的日常事务。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012，corporation 词条；改编自：http://thelawdictionary.org/corporation/ | 父类：FormallyConstitutedOrganization；父类：JuridicalPerson；属性限制：= 1 isConstitutedBy.InstrumentOfIncorporation（fibo-be-le-cb-09）；属性限制：≥ 1 hasLegalName.text（fibo-be-le-cb-05）；属性限制：≥ 1 isDomiciledIn.Country（fibo-be-le-cb-07）；属性限制：= 1 isIncorporatedIn.Jurisdiction（fibo-be-le-cb-01） |
| ForProfitCorporation（营利公司） | 定义：以营利为目的的公司，换言之，确保实现这样一种财务利益：某项业务活动所获收入超过维持该活动所需的开支、成本和税费。改编自：http://www.investopedia.com/terms/p/profit.asp | 父类：Corporation；类公理：¬ NotForProfitCorporation；属性限制：hasObjective.ProfitObjective（fibo-be-le-cb-10） |
| IncorporationGuarantee（注册设立保证） | 定义：作为某注册设立实体以保证方式注册设立之手段一部分的保证。 | 父类：Constitution；属性限制：= 1 hasNotionalAmount.MonetaryAmount（fibo-be-le-cb-03）；属性限制：= 1 isProvidedBy（fibo-be-le-cb-02） |

40　金融行业业务本体：业务实体，v1.0

===== [原文第 53 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| NotForProfitCorporation（非营利公司，non-profit corporation） | 定义：被其司法管辖区的监管及税务机关批准为以教育、慈善、社会、宗教、公民或人道主义目的运作的公司。解释性注释：非营利公司由设立人（incorporator）设立，拥有董事会和高管，但无股东。这些设立人、董事和高管不得获得利润（或来自利润的任何金钱）的分配，但高管和管理人员可因向公司提供服务而领取合理薪酬。改编自：http://legal-dictionary.thefreedictionary.com/nonprofit+corporation | 父类：Corporation；父类：NotForProfitOrganization |
| StockCorporation（股份公司） | 定义：拥有股东（持股人）、其中每名股东通过股份获得公司所有权之一部分的公司。解释性注释：股份公司的股份可以股利（dividend）形式获得投资回报。股份用于在公司年会及其他公司会议上就公司政策事项投票或选举董事。改编自：http://biztaxlaw.about.com/od/glossarys/g/stockcorp.htm；改编自：http://www.oecd.org/daf/ca/CorporateGovernanceFactbook.pdf | 父类：Corporation；类公理：¬ BodyIncorporatedThroughAgreement；类公理：¬ BodyIncorporatedWithGuarantee；属性限制：issuesEquity.IssuedEquity（fibo-be-le-cb-04） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isConstitutedBy（由……设立） | 定义：实体据以注册设立的文书。 | 定义域：Corporation；值域：Constitution |
| isIncorporatedIn（注册设立于） | 定义：该法律实体据以注册设立的法律司法管辖区。 | 父属性：isOrganizedIn；定义域：Corporation；值域：Jurisdiction |
| issuesEquity（发行权益） | 定义：将某股份公司与其经由注册设立及后续公司行为所发行的权益（以股份形式）相关联。 | 定义域：StockCorporation；值域：IssuedEquity |

金融行业业务本体：业务实体，v1.0　41

===== [原文第 54 页] =====

#### 9.2.4 本体：LEI 实体（LEI Entities）

本本体定义围绕具备订约能力之业务实体的概念。此处定义的术语是与法律实体标识符（Legal Entity Identifier，LEI）工作相关的术语。该项工作中名为 legal entity（法律实体）的术语，在此被标识为在某个司法管辖区被承认能够招致某种责任的正式组织，无论其是否为法律界所理解的法人。它被标注为“具备订约能力的实体”（contractually capable entity），以避免与 Legal Entity 的通行法律术语相混淆。此类实体被认定为需要 LEI，但该标识符本身分配给被承认具备订约能力的那个正式组织。

表 9.8 LEI 实体本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | LEIEntities |
| sm:fileAbbreviation | fibo-be-le-lei |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LEIEntities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20150201/LegalEntities/LEIEntities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

42　金融行业业务本体：业务实体，v1.0

===== [原文第 55 页] =====

[图：图 9.18 —— LEI 实体，图见原文档]

表 9.9 LEI 实体概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractuallyCapableEntity（具备订约能力的实体） | 定义：对金融交易的履行承担法律或财务责任、或在其司法管辖区内拥有独立订立法律合同之权利的唯一实体，无论其是否注册成立或以其他方式构成（例如信托、合伙、合同）。这排除自然人，但包括政府组织和超国家机构。改编自：ISO 17442 | 父类：AgentInRole；属性限制：= 1 hasIdentity.LegalEntity（fibo-be-le-lei-03） |
| LegalEntity（扩展自《法人》本体的 LegalEntity） | | 属性限制：= 1 isIdentifiedBy.LegalEntityIdentifier（fibo-be-le-lei-04） |
| LegalEntityIdentifier（法律实体标识符） | 定义：按 ISO 17442 的定义唯一标识某法律实体的组织标识符。 | 父类：OrganizationIdentifier；属性限制：= 1 identifies.LegalEntity（fibo-be-le-lei-02） |
| LegalEntityIdentifierScheme（法律实体标识符方案） | 定义：定义 LEI 的方案。 | 父类：OrganizationIdentificationScheme；属性限制：defines.LegalEntityIdentifier（fibo-be-le-lei-01） |

金融行业业务本体：业务实体，v1.0　43

===== [原文第 56 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| MunicipalEntity（市政实体） | 定义：法律实体意义上的市政实体，即为某个市政区招致债务者，即法律实体意义上的市政区（Municipality），有别于市政当局。草拟定义：作为城市或市政区的法律实体。它拥有一个在该法律实体所对应地理区域内制定适用法律的政府。它既被标识为法律实体、又被标识为立法者，因为它能够以自身名义招致债务。 | 父类：LegalEntity；类公理：¬ Sovereign；类公理：¬ SupranationalEntity |
| Sovereign（主权实体） | 定义：对应于某个国度（state）或国家的法人。 | 父类：LegalEntity；类公理：¬ SupranationalEntity |
| SupranationalEntity（超国家实体） | 定义：由国际法或条约设立、或在国际层面注册设立的政府或非政府实体；一个国际组织或联盟，成员国度借此超越国家边界或各自利益，共同参与决策并就关涉更大群体的事项投票。解释性注释：欧盟和世界贸易组织均为超国家机构。在欧盟中，每个成员国就影响各成员国的政策投票。这一构造给欧盟带来的好处，是源自社会与经济政策的协同效应，以及在国际舞台上更强的话语权。改编自：ISO 17442, Financial services - Legal Entity Identifier (LEI)，第 3.2 节；改编自：http://www.investopedia.com/terms/s/supranational.asp | 父类：LegalEntity |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasAddressOfLegalFormation（有法律成立地址） | 定义：指明该实体的法律成立地址，即该实体所在司法管辖区内、就取得 LEI 的注册目的所用的地址。 | 父属性：hasRegisteredAddress；定义域：LegalEntity；值域：RegisteredAddress |

44　金融行业业务本体：业务实体，v1.0
===== [原文第 57 页] =====

### 9.3 模块：公司（Corporations）

表 9.10 公司模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Corporations |
| sm:moduleAbbreviation | FIBO-BE-CORP |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 本模块包含描述以发行股份方式注册设立之公司本质特征的本体。这些本体中的术语建立在关于更一般的注册设立团体的术语之上，并包括关于持股的术语，后者构成此类实体之间或对其所有权与控制关系的基础。 |

#### 9.3.1 本体：公司（Corporations）

本本体为以发行股份方式注册设立的公司定义基础概念。本本体中定义的术语适用于所有此类实体。这些概念中有许多构成此类实体之间所存在的所有权与控制关系的基础。

表 9.11 公司本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Corporations |
| sm:fileAbbreviation | fibo-be-corp-corp |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Corporations/Corporations/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

金融行业业务本体：业务实体，v1.0　45

===== [原文第 58 页] =====

[图] 原文第 58 页为整页插图（图题：图 9.19 —— 股份公司的定义），图见原文档

46　金融行业业务本体：业务实体，v1.0

===== [原文第 59 页] =====

[图] 原文第 59 页为整页插图（图题：图 9.20 —— 公司类层次结构；图 9.21 —— 宗教公司的定义），图见原文档

金融行业业务本体：业务实体，v1.0　47

===== [原文第 60 页] =====

表 9.12 公司概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BoardAgreement（董事会协议） | 定义：该组织董事会成员之间的正式、具法律约束力的协议。 | 父类：OrganizationCoveringAgreement |
| JointStockCompany（股份两合公司，joint stock company） | 定义：1. 在英国，指公司（corporation）最初（17 世纪）的名称，其所有人的责任以他们所持股票（股份）的名义价值为限。2. 在美国，指其股东负无限责任的公司。美国股份两合公司的投资者获得可转让的股票（股份），并可选举董事会，但对公司的债务和义务承担连带及个别责任。美国股份两合公司不能持有不动产产权。定义来源：http://www.businessdictionary.com/definition/joint-stock-company.html | 父类：StockCorporation |
| PrivatelyHeldCompany（私人持股公司，又称 closed corporation、privately held corporation） | 定义：其已发行股份全部由某个家族或一小群投资者持有、因而不能为公众所购买的公司。定义来源：http://www.businessdictionary.com/definition/closed-corporation.html | 父类：StockCorporation |
| PubliclyHeldCompany（公开持股公司） | 定义：其股份被公开交易和持有的公司。 | 父类：StockCorporation |
| RegistrationIdentifier（注册标识符） | 定义：在某组织设立或注册所在司法管辖区注册时正式分配给该组织、在该司法管辖区内用于标识该组织的标识符。解释性注释：官方通信可能需要它，且它可公开获得。范围注释：在某些司法管辖区（如加利福尼亚州），注册标识符发放给公司，包括非营利公司、有限责任公司、某些合伙企业以及在加州营业的外国公司（foreign corporation）。美国各州对公司注册采用相同或非常相似的流程。详见 http://www.business.ca.gov/StartaBusiness/DefiningaBusiness/Corporation.aspx | 父类：OrganizationIdentifier；属性限制：= 1 isGovernedBy.Jurisdiction（fibo-be-corp-corp-06） |

48　金融行业业务本体：业务实体，v1.0

===== [原文第 61 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ReligiousCorporation（宗教公司） | 定义：其目的特定于某个为相当多人共同认可的基本信仰与实践体系、并依法律注册设立的非营利组织。解释性注释：宗教公司往往在次国家层级依法律获得承认，例如由州政府或省政府承认。负责监管此类公司的政府机构通常是官方记录的持有者，例如州公司管理部门。改编自：https://en.wikipedia.org/wiki/Religious_corporation | 父类：NotForProfitCorporation；属性限制：hasObjective.ReligiousObjective（fibo-be-corp-corp-09） |
| StockCorporation（扩展自《法人团体》本体的 StockCorporation） | | 属性限制：isGovernedBy.BoardAgreement（fibo-be-corp-corp-02）；属性限制：= 1 isIdentifiedBy.RegistrationIdentifier（fibo-be-corp-corp-03）；属性限制：= 1 hasDateOfIncorporation.Date（fibo-be-corp-corp-08）；属性限制：≥ 0 hasDateOfRegistration.Date（fibo-be-corp-corp-07）；属性限制：≥ 0 hasLegalFormAbbreviation.text（fibo-be-corp-corp-04）；属性限制：= 1 hasNominalCapital.MonetaryAmount（fibo-be-corp-corp-01）；属性限制：= 1 hasIssuedCapital.MonetaryAmount（fibo-be-corp-corp-05） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDateOfIncorporation（有注册设立日期） | 定义：设立申报文件中所载的正式注册设立日期。 | 父属性：hasDate；值域：Date |
| hasDateOfRegistration（有注册日期） | 定义：公司为监管和/或税务目的在某司法管辖区进行注册的日期。 | 父属性：hasDate；值域：Date |

金融行业业务本体：业务实体，v1.0　49

===== [原文第 62 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasNominalCapital（有名义资本，又称 has authorized capital、has authorized stock、has nominal share capital、has registered capital） | 定义：名义资本（nominal capital）是额定股本（authorized share capital）的另一种称法，即公司可合法发行证券的最大价值。该数额在公司注册设立时规定于组织大纲（英国；在美国为公司章程），但经股东批准后可在此后变更。额定股本可分为：(1) 已发行股本（issued capital）——实际发行股份的面值；(2) 实缴股本（paid up capital）——从股东处收取的换股款项；以及 (3) 未催缴股本（uncalled capital）——股东就其所购股份尚未支付的款项。定义来源：http://www.businessdictionary.com/definition/authorized-share-capital.html | 父属性：has；值域：MonetaryAmount |
| hasIssuedCapital（有已发行股本，又称 has subscribed capital、has subscribed share capital） | 定义：公司由股东持有的股份总额。公司可随时发行新股份，直至额定股本的足额。定义来源：http://www.businessdictionary.com/definition/issued-share-capital.html | 父属性：hasNominalCapital；值域：MonetaryAmount |
| hasLegalFormAbbreviation（有法律形式缩写） | 定义：注册设立公司在其注册所在司法管辖区内所定义确切形式的缩写，例如 LLC、LLP、Ltd、PLC、Corp。 | 值域：text |

### 9.4 模块：合伙企业（Partnerships）

表 9.13 合伙企业模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Partnerships |
| sm:fileAbbreviation | fibo-be-ptr-ptr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Partnerships/Partnerships/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/；http://www.omg.org/spec/EDMC-FIBO/FND/ |

50　金融行业业务本体：业务实体，v1.0

===== [原文第 63 页] =====

| 元数据术语 | 取值 |
|---|---|
| sm:dependsOn（续） | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties |

（译注：此两行依赖项在原文中紧接上表 sm:dependsOn 取值，因跨页断开，此处合于上表续列。）

#### 9.4.1 本体：合伙企业（Partnerships）

本本体定义合伙企业及相关概念。这些概念区分普通合伙人与有限合伙人，以及他们所持有的权益类型。其中包括基于拥有普通、有限或两类合伙人皆有的情形对合伙企业类型的抽象定义。本本体同时涵盖法律上注册设立与未注册设立两种合伙形式。

表 9.14 合伙企业本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Partnerships |
| sm:fileAbbreviation | fibo-be-ptr-ptr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/Partnerships/Partnerships/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/Partnerships/Partnerships/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties |

金融行业业务本体：业务实体，v1.0　51

===== [原文第 64 页] =====

[图] 原文第 64 页为整页插图（图题：图 9.22 —— 合伙协议的定义），图见原文档

52　金融行业业务本体：业务实体，v1.0
===== [原文第 65 页] =====

[图] 原文第 65 页为整页插图（图题：图 9.23 —— 有限合伙人的定义），图见原文档

金融行业业务本体：业务实体，v1.0　53

===== [原文第 66 页] =====

[图] 原文第 66 页为整页插图（图题：图 9.24 —— 合伙企业类层次结构），图见原文档

54　金融行业业务本体：业务实体，v1.0

===== [原文第 67 页] =====

[图] 原文第 67 页为整页插图（图题：图 9.25 —— 合伙企业的定义），图见原文档

金融行业业务本体：业务实体，v1.0　55

===== [原文第 68 页] =====

[图] 原文第 68 页为整页插图（图题：图 9.26 —— 普通合伙人的定义），图见原文档

56　金融行业业务本体：业务实体，v1.0

===== [原文第 69 页] =====

[图] 原文第 69 页为整页插图（图题：图 9.27 —— 合伙人的定义；图 9.28 —— 法人有限合伙人的定义），图见原文档

金融行业业务本体：业务实体，v1.0　57

===== [原文第 70 页] =====

表 9.15 合伙企业概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CorporateLimitedPartner（法人有限合伙人） | 定义：合伙企业中的一名有限合伙人，其现在是且只能是法人（即不是自然人）。 | 父类：LimitedPartner；属性限制：= 1 hasIdentity.Corporation（fibo-be-ptr-ptr-02） |
| EquityApportionmentTermsSet（权益分摊条款集） | 定义：规定某个正式商业组织中权益分摊的条款。 | 父类：ContractTermsSet |
| GeneralPartner（普通合伙人） | 定义：合伙企业中的一名合伙人，其持有普通合伙人权益的某一部分，且通常与该合伙企业的其他合伙人对该合伙企业所招致的责任承担连带及个别责任。 | 父类：Partner；父类：DeJureControllingInterestParty；属性限制：= 1 hasIdentity.NaturalPerson（fibo-be-ptr-ptr-10）；属性限制：isPlayedBy (holdsPartnershipEquityIn.GeneralPartnerEquity)（fibo-be-ptr-ptr-18、fibo-be-ptr-ptr-23）；属性限制：isPlayedBy (hasCapacity.LiabilityCapacity)（fibo-be-ptr-ptr-12、fibo-be-ptr-ptr-22） |
| GeneralPartnerEquity（普通合伙人权益） | 定义：由普通合伙人持有的合伙企业权益；这种权益通常伴随其持有人拥有完全的责任能力。 | 父类：PartnershipEquity；父类：ControllingEquity；属性限制：confers.ConstitutionalDeJureControl（fibo-be-ptr-ptr-11） |
| LegallyIncorporatedPartnership（法律上注册设立的合伙企业） | 定义：在给定司法管辖区内被界定为法人的任何合伙企业，例如有限责任合伙企业（若其为法人的话）。 | 父类：Corporation；父类：Partnership；属性限制：≥ 2 hasMember.LegallyIncorporatedPartnershipMember（fibo-be-ptr-ptr-05） |
| LegallyIncorporatedPartnershipMember（法律上注册设立合伙企业的成员） | 定义：作为某个法律上注册设立的合伙企业（如 LLC 或 LLP）之成员或合伙人的参与方。 | 父类：Partner |
| LiabilityApportionmentTermsSet（责任分摊条款集） | 定义：规定某个正式商业组织对债务或所招致其他责任之分摊的条款。 | 父类：ContractTermsSet |

58　金融行业业务本体：业务实体，v1.0
===== [原文第 71 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| LimitedPartner（有限合伙人） | 定义：合伙企业中的一名合伙人，其责任以其权益持有或保证为限。 | 父类：Partner；属性限制：∃ isPlayedBy (holdsPartnershipEquityIn.LimitedPartnerEquity)（fibo-be-ptr-ptr-08、fibo-be-ptr-ptr-26） |
| LimitedPartnerEquity（有限合伙人权益） | 定义：由有限合伙人持有的合伙企业权益；这种权益不伴随其持有人方面的任何责任能力。 | 父类：PartnershipEquity；父类：IssuedEquity |
| NaturalPersonLimitedPartner（自然人有限合伙人） | 定义：合伙企业中的一名有限合伙人，其现在是且只能是自然人（natural person），即人类个体。 | 父类：LimitedPartner；属性限制：= 1 hasIdentity.NaturalPerson（fibo-be-ptr-ptr-09） |
| NonIncorporatedPartnership（非注册设立的合伙企业） | 定义：各合伙人对该实体所招致的责任承担连带及个别责任的合伙企业。 | 父类：PartnershipWithGeneralPartners |
| Partner（合伙人） | 定义：合伙企业的一名成员。范围注释：本术语不直接用于特定种类的合伙企业。几乎所有合伙企业都有普通合伙人，而（多数为法律上注册设立的）各类合伙企业还有有限合伙人。本术语是二者的共同祖先（fibo-be-ptr-ptr-07）。定义来源：http://www.investorwords.com/3608/partner.html | 父类：ConstitutionalOwner；父类：FormallyConstitutedOrganizationMember；属性限制：∃ isPlayedBy (∀ isMemberOf.Partnership)（fibo-be-ptr-ptr-21、fibo-be-ptr-ptr-24）；属性限制：∃ isPlayedBy (= 1 isAPartyTo.PartnershipAgreement)（fibo-be-ptr-ptr-16、fibo-be-ptr-ptr-25） |

（译注：本块类表达式中的存在量词符号"∃"与全称量词符号"∀"在文本提取中或讹作"$"、引号，或被整体丢失，个别并集符号"∪"亦在提取中丢失；对照原 PDF 的实际显示，译文中均已复原。基数限制（= 1、≥ n）与不相交符号"Ø"按原样保留。）

金融行业业务本体：业务实体，v1.0　59

===== [原文第 72 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Partnership（合伙企业） | 定义：两个或更多法律实体以共同身份开展某些业务活动的经营体。 | 父类：JuridicalPerson；父类：FormallyConstitutedOrganization；属性限制：≥ 2 hasMember.Partner（fibo-be-ptr-ptr-19）；属性限制：∃ hasPartyInRole.Partner（fibo-be-ptr-ptr-13）；属性限制：≥ 1 isGovernedBy.PartnershipAgreement（fibo-be-ptr-ptr-04）；属性限制：≥ 1 hasEquity.PartnershipEquity（fibo-be-ptr-ptr-06）；属性限制：≥ 0 hasObjective.ProfitObjective（fibo-be-ptr-ptr-27） |
| PartnershipAgreement（合伙协议，又称 articles of partnership 合伙章程） | 定义：设立合伙企业的文件，给出业务细节以及各合伙人向企业出资的数额。定义来源：http://www.investorguide.com/definition/partnership-agreement.html | 父类：OrganizationCoveringAgreement；属性限制：∃ hasPartyInRole.Partner（fibo-be-ptr-ptr-14） |
| PartnershipEquity（合伙权益） | 定义：某个合伙企业中的权益。 | 父类：StockholdersEquity；属性限制：≥ 1 representsAnInterestIn.Partnership（fibo-be-ptr-ptr-03） |
| PartnershipIncorporatedByEquity（经权益注册设立的合伙企业） | 定义：通过发行权益注册设立的合伙企业，带有有限合伙人（即责任受限的合伙人），且这些合伙人必然不是自然人（即不能是个人）。 | 父类：PartnershipWithLimitedPartners；父类：StockCorporation |
| PartnershipIncorporatedThroughAgreement（经协议注册设立的合伙企业） | 定义：具有法律人格、但不存在有限合伙人权益之发行的合伙企业。 | 父类：BodyIncorporatedThroughAgreement；父类：Partnership |

60　金融行业业务本体：业务实体，v1.0

===== [原文第 73 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| PartnershipWithCorporateLimitedPartners（有法人有限合伙人的合伙企业） | 定义：带有有限合伙人（即责任受限的合伙人）且这些合伙人必然非自然人（即不能是个人）的合伙企业。 | 父类：PartnershipWithLimitedPartners；类公理：Ø PartnershipWithNaturalPersonLimitedPartners；属性限制：≥ 1 hasMember.CorporateLimitedPartner（fibo-be-ptr-ptr-15） |
| PartnershipWithGeneralAndLimitedPartners（有普通与有限合伙人的合伙企业） | 定义：同时拥有有限合伙人与普通合伙人的合伙企业。 | 父类：PartnershipWithGeneralPartners；父类：PartnershipWithLimitedPartners；类公理：Ø PartnershipWithOnlyLimitedPartners |
| PartnershipWithGeneralPartners（有普通合伙人的合伙企业） | 定义：拥有两名或更多普通合伙人的合伙企业。 | 父类：Partnership；属性限制：≥ 2 hasMember.GeneralPartner（fibo-be-ptr-ptr-01） |
| PartnershipWithGeneralPartnersWithLimitedLiability（有承担有限责任之普通合伙人的合伙企业） | 定义：拥有普通合伙人、且其普通合伙人承担有限责任的合伙企业。范围注释：因此这必然是法人（否则无人承担责任）；美国某些州的示例是有限责任有限合伙企业（limited liability limited partnership）。 | 父类：PartnershipWithGeneralPartners |
| PartnershipWithLimitedPartners（有有限合伙人的合伙企业） | 定义：拥有有限合伙人（即责任以其权益或保证为限的合伙人）的合伙企业。 | 父类：Partnership；属性限制：≥ 1 hasMember.LimitedPartner（fibo-be-ptr-ptr-17） |
| PartnershipWithNaturalPersonLimitedPartners（有自然人有限合伙人的合伙企业） | 定义：带有有限合伙人（即责任受限的合伙人）且这些合伙人必然是自然人（即不能是公司）的合伙企业。范围注释：美国的示例是有限责任合伙企业（Limited Liability Partnership）。 | 父类：PartnershipWithLimitedPartners；属性限制：≥ 1 hasMember.NaturalPersonLimitedPartner（fibo-be-ptr-ptr-20） |
| PartnershipWithOnlyLimitedPartners（仅有有限合伙人的合伙企业） | 定义：拥有有限合伙人但没有普通合伙人的合伙企业。 | 父类：PartnershipWithLimitedPartners；父类：Corporation |
| holdsPartnershipEquityIn（持有合伙权益） | 定义：将一名合伙人与其在该合伙企业中持有的权益相关联。 | 属性：owns；值域：PartnershipEquity |

金融行业业务本体：业务实体，v1.0　61

===== [原文第 74 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| setsOutEquityTermsIn（规定权益条款） | 定义：拥有规定某个正式商业组织中权益分摊的条款。 | 父属性：hasTerms；定义域：OrganizationCoveringAgreement；值域：EquityApportionmentTermsSet |
| setsOutLiabilityTermsIn（规定责任条款） | 定义：拥有规定某个正式商业组织对债务或所招致其他责任之分摊的条款。 | 父属性：hasTerms；定义域：OrganizationCoveringAgreement；值域：LiabilityApportionmentTermsSet |
| dateTradingFrom（起始经营日期） | 定义：合伙企业开始经营的日期。 | 值域：dateTime |

### 9.5 模块：信托（Trusts）

表 9.16　信托模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Trusts |
| sm:moduleAbbreviation | FIBO-BE-TR |
| sm:moduleVersion | 1.0 |
| sm:ModuleAbstract | 本模块包含定义信托类型及相关事实的本体。信托被定义为一种正式设立的组织，具有法律为信托规定的特定参与方（信托人 trustor、受托人 trustee 与受益人 beneficiary），其中每一方均为某信托协议的签署人。信托的类型包括用于信托基金的信托，后者在建模后将归入本模块。本模块依赖并扩展若干 FIBO《基础》模块，特别是描述正式组织、所有权与控制关系的那些模块，并因此直接或间接地依赖它们各自所依赖的本体。 |

#### 9.5.1 本体：信托（Trusts）

本本体定义信托的基础通用术语。信托是依照管辖信托的适用当地法规设立的实体，至少拥有三个特定、明确定义的参与方，在许多司法管辖区称为信托人（有时称发起人 sponsor）、受托人与受益人。本本体中的术语可按需扩展以表示特定类型的信托，例如基金领域中的信托。

62　金融行业业务本体：业务实体，v1.0

===== [原文第 75 页] =====

表 9.17　信托本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Trusts |
| sm:fileAbbreviation | fibo-be-tr-tr |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/Trusts/Trusts/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20150201/Trusts/Trusts/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

[图] 原文第 75 页为整页插图（图题：图 9.29 —— 信托），图见原文档

金融行业业务本体：业务实体，v1.0　63

===== [原文第 76 页] =====

[图] 原文第 76 页为整页插图（图题：图 9.30 —— 受托人），图见原文档

64　金融行业业务本体：业务实体，v1.0

===== [原文第 77 页] =====

[图] 原文第 77 页为整页插图（图题：图 9.31 —— 信托人），图见原文档

金融行业业务本体：业务实体，v1.0　65

===== [原文第 78 页] =====

[图：图 9.32 —— 信托受益人，图见原文档]

[图：图 9.33 —— 信托类层次结构，图见原文档]

66　金融行业业务本体：业务实体，v1.0
===== [原文第 79 页] =====

[图：图 9.34 —— 信托基金经理，图见原文档]

表 9.18　信托概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| FundUnitHolder（基金单位持有人） | 定义：在某基金中持有某个单位（份额）的参与方。 | 父类：TrustBeneficiary；属性限制：= 1 hasIdentity.LegalPerson（fibo-be-tr-tr-10）；属性限制：isPlayedBy (= 1 isAPartyTo.TrustFundTrust)（fibo-be-tr-tr-12、fibo-be-tr-tr-27） |

金融行业业务本体：业务实体，v1.0　67

===== [原文第 80 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Trust（信托） | 定义：一种信义关系，其中一方（称为信托人 trustor）授予另一方（受托人 trustee）为第三方（受益人 beneficiary）的利益而持有财产或资产所有权的权利。 | 父类：JuridicalPerson；父类：FormallyConstitutedOrganization；属性限制：= 1 isGovernedBy.TrustAgreement（fibo-be-tr-tr-15）；属性限制：∃ hasPartyInRole.Trustor（fibo-be-tr-tr-06）；属性限制：∃ hasPartyInRole.Trustee（fibo-be-tr-tr-13）；属性限制：∃ hasPartyInRole.TrustBeneficiary（fibo-be-tr-tr-11） |
| TrustAgreement（信托协议，又称 trust deed 信托契据、trust document 信托文件、trust instrument 信托文书） | 定义：信托人据以将一项或多项资产的所有权（产权）授予一名或多名受托人、以便为一个或多个信托受益人的利益进行保全与保护的正式协议。它通常载明：(1) 设立信托的目的（该目的达成即信托终止）；(2) 置入信托之资产的细节；(3) 受托人的权力与限制、其报告义务及其他相关规定；以及 (4) 也可规定受托人的报酬（如有）。涉及不动产的信托协议必须载有对该不动产的准确描述以及信托人设立该信托的明示书面同意方为有效。经遗嘱认证的遗嘱也可起到信托协议的作用。定义来源：http://www.businessdictionary.com/definition/trust-agreement.html | 父类：OrganizationCoveringAgreement；属性限制：∃ hasPartyInRole.Trustor（fibo-be-tr-tr-17）；属性限制：∃ hasPartyInRole.Trustee（fibo-be-tr-tr-02）；属性限制：∃ hasPartyInRole.TrustBeneficiary（fibo-be-tr-tr-19） |
| TrustBeneficiary（信托受益人） | 定义：年金、转让（如信用证）、合同、保险单、判决、许诺、信托、遗嘱等为其现在或未来利益（好处）而设立的个人或组织。定义来源：http://www.businessdictionary.com/definition/beneficiary.html | 父类：FormallyConstitutedOrganizationMember；属性限制：= 1 hasIdentity.IndependentParty（fibo-be-tr-tr-08）；属性限制：isPlayedBy (isAPartyTo.TrustAgreement)（fibo-be-tr-tr-18、fibo-be-tr-tr-22） |

68　金融行业业务本体：业务实体，v1.0

===== [原文第 81 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Trustee（受托人） | 定义：为他人利益而持有或管理并投资资产的个人或组织。受托人在法律上有义务以受益人的利益为重作出一切与信托相关的决定，否则可能对损害承担责任。如信托契据中有规定，受托人可就其服务获得报酬。在债券市场的具体情形中，受托人为借款人管理一笔债券发行，并确保发行人满足与该借款相关的所有条款与条件。定义来源：http://www.investorwords.com/5086/trustee.html | 父类：FormallyConstitutedOrganizationMember；属性限制：∃ hasIdentity.LegalPerson（fibo-be-tr-tr-04）；属性限制：isPlayedBy (= 1 isAPartyTo.TrustAgreement)（fibo-be-tr-tr-16、fibo-be-tr-tr-28）；属性限制：∃ isPlayedBy (isAMemberOf.Trust)（fibo-be-tr-tr-07、fibo-be-tr-tr-24）；属性限制：∃ isPlayedBy (manages.Trust)（fibo-be-tr-tr-14、fibo-be-tr-tr-26） |
| TrustFundManager（信托基金经理） | 定义：信托基金经理代表受托人行事，管理该信托的资产。 | 父类：PartyInRole；属性限制：∃ hasIdentity.LegalPerson（fibo-be-tr-tr-21）；属性限制：∃ isPlayedBy (manages.Trust)（fibo-be-tr-tr-01、fibo-be-tr-tr-25） |
| TrustFundTrust（信托基金信托） | 定义：构成某一基金之基础的信托。 | 父类：Trust；属性限制：∃ isManagedBy.TrustFundManager（fibo-be-tr-tr-20）；属性限制：∃ hasPartyInRole.FundUnitHolder（fibo-be-tr-tr-05） |
| Trustor（信托人，又称信托设立人） | 定义：设立信托、并将财产置于一名或多名受托人的保护与管理之下、以使一个或多个可确定的受益人获得即时或最终利益的实体。并非总是需要识别信托人，信托人本人也可以是受托人和/或受益人之一。在法律用语中，信托人在英国称为 settlor（设立人），在美国称为 grantor（授予人）；而在日常用法中，其也可被称为 creator（创建人）、donor（捐赠人）、initiator（发起人）、owner（所有人）或 Trust maker（信托制立人）。定义来源：http://www.businessdictionary.com/definition/trustor.html | 父类：FormallyConstitutedOrganizationMember；属性限制：∃ hasIdentity.IndependentParty（fibo-be-tr-tr-03）；属性限制：isPlayedBy (= 1 isAPartyTo.TrustAgreement)（fibo-be-tr-tr-09、fibo-be-tr-tr-23） |

金融行业业务本体：业务实体，v1.0　69

===== [原文第 82 页] =====

### 9.6 模块：所有权与控制（Ownership and Control）

表 9.19　利率发布者本体元数据（译注：此表题为原文笔误，按内容实为"所有权与控制"模块元数据）

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Ownership and Control |
| sm:moduleAbbreviation | FIBO-BE-OAC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 本模块包含定义所有权与控制的各种类型与层面的本体，这些关系适用于业务实体之间及内部。本模块中的本体包括：按所有权与控制角色界定的参与方类型，连同界定这些参与方的各种能力；另一类则是直接存在于组织之间的所有权与控制关系，这些关系因上述角色的存在而产生。在与之相关的更一般术语之外，还定义了注册设立公司所独有的特定所有权与控制关系类型。本模块还包括一类控制关系本体，即凭借授予公司高级管理人员、董事会成员及其他执行角色的权力而存在的控制关系。 |

#### 9.6.1 本体：所有权参与方（Ownership Parties）

本本体定义与各类组织所有权参与方相关的概念。此处定义的概念是"角色中的参与方"（party in role）概念，它们界定某个实体（如某个组织或法人）在某种角色（如在该实体中持有权益的所有人角色）中的性质。这些角色按参与方所享有的所有权来界定，并区分章程性所有权（即以股东权益界定的所有权）与更一般的投资所有权。

表 9.20　所有权参与方本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | OwnershipParties |
| sm:fileAbbreviation | fibo-be-oac-opty |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/OwnershipParties/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/ |

70　金融行业业务本体：业务实体，v1.0

===== [原文第 83 页] =====

[图] 原文第 83 页为整页插图（图题：图 9.35 —— 章程性所有权），图见原文档

金融行业业务本体：业务实体，v1.0　71

===== [原文第 84 页] =====

[图] 原文第 84 页为整页插图（图题：图 9.36 —— 保证提供者的定义），图见原文档

72　金融行业业务本体：业务实体，v1.0

===== [原文第 85 页] =====

[图] 原文第 85 页为整页插图（图题：图 9.37 —— 实体所有权），图见原文档

金融行业业务本体：业务实体，v1.0　73

===== [原文第 86 页] =====

[图] 原文第 86 页为整页插图（图题：图 9.38 —— 所有权参与方类层次结构），图见原文档

74　金融行业业务本体：业务实体，v1.0
===== [原文第 87 页] =====

[图：图 9.39 —— 投资者所有权，图见原文档]

表 9.21　所有权参与方概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ConstitutionalOwner（章程性所有人） | 定义：以股东权益的形式持有某个实体权益头寸的参与方。 | 父类：EntityOwner；属性限制：∃ isPlayedBy (holdsEquityIn.StockholdersEquity)（fibo-be-oac-opty-08、fibo-be-oac-opty-12） |
| ControllingEquity（控制性权益） | | 父类：StockholdersEquity；属性限制：∃ confers.DeJureControl（fibo-be-oac-opty-05） |
| EntityOwner（实体所有人） | 定义：对某个实体拥有某种所有权权益的参与方。 | 父类：Owner；属性限制：∃ isPlayedBy (holdsEquityIn.Equity)（fibo-be-oac-opty-09、fibo-be-oac-opty-10） |

金融行业业务本体：业务实体，v1.0　75

===== [原文第 88 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InvestmentEquity（投资权益） | 定义：代表对某个实体的所有权权益、但可能采取也可能不采取股东权益形式的权益。 | 父类：Equity；属性限制：∃ isEquityHeldBy.Investor（fibo-be-oac-opty-06） |
| Investor（投资者） | 定义：通过投资方式拥有某个组织某种权益的参与方。 | 父类：EntityOwner；属性限制：∃ isPlayedBy (holdsEquityIn.InvestmentEquity)（fibo-be-oac-opty-03、fibo-be-oac-opty-13） |
| InvestorContract（投资者合同） | 定义：规定某投资者向该实体投资之条件、并规定授予该投资者之各项权利的合同。 | 父类：WrittenContract；属性限制：∃ definesTermsFor.InvestmentEquity（fibo-be-oac-opty-02） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| guarantees（保证） | 定义：提供正式的保证或许诺，特别是指与某一产品、服务或交易相关的某些条件将得到履行。改编自：https://www.google.com/#q=guarantees | |
| hasConstitutionalOwner（有章程性所有人） | 定义：将某物（如某个正式商业组织）中的章程性利益/职位与其全部或部分持有或拥有该利益的参与方相关联。 | 父属性：isPartiallyOwnedBy；定义域：FormallyConstitutedOrganization；值域：ConstitutionalOwner |
| hasInvestor（有投资者） | 定义：将某物（如某个正式商业组织）中的投资利益与其全部或部分持有或拥有该利益的参与方相关联。 | 父属性：isPartiallyOwnedBy；定义域：FormallyConstitutedOrganization；值域：Investor |
| holdsAnOwnershipInterestIn（持有所有权权益） | 定义：将某个参与方与其持有所有权权益的某个组织相关联。 | 父属性：owns；值域：FormallyConstitutedOrganization |
| holdsEquityIn（持有权益） | 定义：将某个参与方与其持有的某种权益相关联。 | 父属性：owns；值域：Equity |
| isEquityHeldBy（权益由……持有） | 定义：将某种权益与持有该权益的参与方相关联。 | 父属性：isOwnedBy；属性公理：为 holdsEquityIn 的逆；值域：EntityOwner |

76　金融行业业务本体：业务实体，v1.0

===== [原文第 89 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isPartiallyOwnedBy（被部分拥有） | 定义：将某物（如某个正式商业组织）中的利益或职位与其全部或部分持有或拥有它的参与方相关联。 | 父属性：isOwnedBy；属性公理：为 holdsAnOwnershipInterestIn 的逆；定义域：FormallyConstitutedOrganization；值域：EntityOwner |

#### 9.6.2 本体：控制参与方（Control Parties）

本本体定义与各类控制参与方相关的概念。此处定义的概念是"角色中的参与方"概念，它们界定某个实体（如某个组织或法人）在某种角色（如在该实体中持有控制性权益的角色或控制该实体的角色）中的性质。这些角色按参与方所享有的控制类型来界定，例如事实控制（de facto control）或法律上控制（de jure control）。本本体的一个重要特征是区分控制性权益（如有表决权股份）的持有，与一个主体对另一主体控制权的事实存在——后者如在公司申报文件中所主张，或作为对控制性权益进行计算分析的结论。

表 9.22　控制参与方本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | ControlParties |
| sm:fileAbbreviation | fibo-be-oac-cpty |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/ControlParties/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/ |

金融行业业务本体：业务实体，v1.0　77

===== [原文第 90 页] =====

[图] 原文第 90 页为整页插图（图题：图 9.40 —— 实体控制方），图见原文档

78　金融行业业务本体：业务实体，v1.0

===== [原文第 91 页] =====

[图：图 9.41 —— 控制能力，图见原文档]

[图：图 9.42 —— 控制参与方类层次结构，图见原文档]

金融行业业务本体：业务实体，v1.0　79

===== [原文第 92 页] =====

[图] 原文第 92 页为整页插图（图题：图 9.43 —— 受控方），图见原文档

80　金融行业业务本体：业务实体，v1.0

===== [原文第 93 页] =====

[图] 原文第 93 页为整页插图（图题：图 9.44 —— 控制度），图见原文档

金融行业业务本体：业务实体，v1.0　81

===== [原文第 94 页] =====

[图：图 9.45 —— 控制权益方，图见原文档]

[图：图 9.46 —— 法律上控制权益方，图见原文档]

82　金融行业业务本体：业务实体，v1.0
===== [原文第 95 页] =====

[图] 原文第 95 页为整页插图（图题：图 9.47 —— 事实控制权益方），图见原文档

金融行业业务本体：业务实体，v1.0　83

===== [原文第 96 页] =====

[图：图 9.48 —— 全资所有的定义，图见原文档]

表 9.23　控制参与方概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| COCOBondholder（COCO 债券持有人） | 定义：持有银行发行的或有可转换债券（COCO）的人，该类债券可转换为对银行的权益持有。 | 父类：PartyHoldingSomeOptionForControl |
| ConstitutionalContractualControl（章程性合同性控制） | 定义：在某个组织的各主体方之间订立的某份合同中规定的某种控制。 | 父类：ConstitutionalDeJureControl；父类：ContractualControl；属性限制：∃ isConferredBy.OrganizationCoveringAgreement（fibo-be-oac-cpty-02） |
| ConstitutionalDeJureControl（章程性法律控制） | 定义：以某种具有章程地位（即构成该实体之设立基础）的文书——如表决权股份、普通合伙人权益等——为依据的控制。 | 父类：DeJureControllingInterest |
| ContractualControl（合同性控制） | 定义：凭借某实体与他人之间某份合同的条款而授予该实体的控制。 | 父类：ControllingCapacity；属性限制：∃ isConferredBy.Contract（fibo-be-oac-cpty-13） |

84　金融行业业务本体：业务实体，v1.0

===== [原文第 97 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ContractualControllingParty（合同性控制方） | 定义：行使某份合同中所规定之某种控制的参与方。 | 父类：DeJureControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.ContractualControl)（fibo-be-oac-cpty-04、fibo-be-oac-cpty-20） |
| ControlledParty（受控方） | 定义：以某种方式并在某种程度上受某个其他参与方控制的参与方。 | 父类：PartyInRole；属性限制：∃ isPlayedBy (isControlledToSomeDegreeBy.AutonomousAgent)（fibo-be-oac-cpty-32、fibo-be-oac-cpty-33） |
| ControllingAlliance（控制联盟） | 定义：为共同对某个实体行使控制而结成某种联盟或协议的某组实体。 | 父类：Group |
| ControllingInterestOptionHolder（控制权益期权持有人） | 定义：持有某种期权的参与方，该期权可行使以在未来某个时刻、由该持有人自行决定授予其某种法律上控制权益。 | 父类：PartyHoldingSomeOptionForControl |
| ControllingInterestParty（控制权益方） | 定义：在某种情境下对某个其他参与方持有某种形式控制性权益的参与方。 | 父类：ControllingParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.ControllingCapacity)（fibo-be-oac-cpty-06、fibo-be-oac-cpty-28） |
| ControllingLeverageParty（控制杠杆方） | 定义：因某项权益投资而行使控制的参与方。 | 父类：DeFactoControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.InvestmentBasedDeFactoControl)（fibo-be-oac-cpty-12、fibo-be-oac-cpty-29） |
| CourtAppointedControl（法院指定控制） | 定义：由某个法院的行为授予某个实体的控制，例如在破产接管情形中。 | 父类：ControllingCapacity；属性限制：∃ isConferredBy.CourtOfLaw（fibo-be-oac-cpty-15） |
| DeFactoControllingInterestParty（事实控制权益方） | 定义：通过股份等章程性文书以外的途径对某个实体行使某种控制的参与方。示例：隐名合伙人，即某人作出了一笔大额投资，而该投资是双边的（不属于公司章程性框架的一部分）。范围注释：进一步分为通过贷款形成的财务杠杆；非财务形式的杠杆（影响力）。 | 父类：ControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.DeFactoControl)（fibo-be-oac-cpty-07、fibo-be-oac-cpty-24） |

金融行业业务本体：业务实体，v1.0　85

===== [原文第 98 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DegreeOfControl（控制度） | 定义：一个实体对另一个实体所拥有的控制程度。 | 父类：Reference；属性限制：∃ hasPercentageControl.Percentage（fibo-be-oac-cpty-05） |
| DeJureControllingInterest（法律上控制权益） | 定义：由某种正式法律构造形式化的控制性权益。 | 父类：DeJureControl |
| DeJureControllingInterestParty（法律上控制权益方） | 定义：可行使法律上控制权益的实体。 | 父类：ControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.DeJureControllingInterest)（fibo-be-oac-cpty-01、fibo-be-oac-cpty-27） |
| EntityControllingParty（实体控制方） | 定义：能够主导某个业务实体之活动的参与方。范围注释：此处假定，由于控制源于某种形式的所有权或合同性文书，可履行此参与方角色的实体范围与实体所有人的范围相同，即自然人、法人与正式组织的逻辑并集。 | 父类：ControllingParty；属性限制：∃ isPlayedBy (∀ (controls.FormallyConstitutedOrganization) (hasDegreeOfControl.DegreeOfControl) (hasNatureOfControl.DeFactoControl))（fibo-be-oac-cpty-10、fibo-be-oac-cpty-43、fibo-be-oac-cpty-19、fibo-be-oac-cpty-17、fibo-be-oac-cpty-18） |
| EquityBasedDeJureControl（基于权益的法律上控制） | 定义：基于持有某个实体中某种形式权益的法律上控制权益。 | 父类：ConstitutionalDeJureControl |
| InfluenceBasedDeFactoControl（基于影响力的事实控制） | 定义：通过向某个实体投资以外的方式对该实体施加的某种影响与控制。 | 父类：DeFactoControl |
| InfluenceBasedDeFactoControllingParty（基于影响力的事实控制权益方） | 定义：通过投资以外的方式对某个实体施加某种影响与控制的参与方。 | 父类：DeFactoControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.InfluenceBasedDeFactoControl)（fibo-be-oac-cpty-14、fibo-be-oac-cpty-30） |
| InvestmentBasedDeFactoControl（基于投资的事实控制） | 定义：通过向某个实体投资而产生的控制，而非以持有该实体章程性权益（股份等）的形式产生。 | 父类：DeFactoControl |
| InvestmentBasedDeFactoControllingInterestParty（基于投资的事实控制权益方） | 定义：基于其在该实体中持有的某项投资而行使某种程度事实控制的参与方。 | 父类：DeFactoControllingInterestParty；父类：Investor；属性限制：∃ isPlayedBy (holdsSomeMeansOf.InvestmentBasedDeFactoControl)（fibo-be-oac-cpty-08、fibo-be-oac-cpty-31） |

86　金融行业业务本体：业务实体，v1.0

===== [原文第 99 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| JointControllingParty（共同控制方） | 定义：能够集体主导某个商业组织事务的某组实体。 | 父类：EntityControllingParty；类公理：Ø SoleControllingParty；属性限制：∃ hasIdentity.ControllingAlliance（fibo-be-oac-cpty-16） |
| LimitedDeFactoControl（有限事实控制） | 定义：在规定限度内主导某个实体事务的能力。这些限度以持有此类控制的实体可使受控实体开展的各项活动来描述。 | 父类：DeFactoControl |
| LimitedControllingParty（有限控制方） | 定义：能够在特定程度上主导某个商业组织事务的某个单一实体。 | 父类：EntityControllingParty；属性限制：∃ isPlayedBy (∀ (controls.FormallyConstitutedOrganization) (hasDegreeOfControl.DegreeOfControl) (hasNatureOfControl.LimitedDeFactoControl))（fibo-be-oac-cpty-03、fibo-be-oac-cpty-45、fibo-be-oac-cpty-23、fibo-be-oac-cpty-21、fibo-be-oac-cpty-22） |
| MajorityControllingParty（多数控制方） | 改编自：http://www.ecfr.gov/cgi-bin/retrieveECFR?gp=1&amp;SID=156b3a57ae63855b0de1b32e322c998a&amp;ty=HTML&amp;h=L&amp;r=PART&amp;n=17y2.0.1.1.8#17:2.0.1.1.8.0.17.2 | 父类：SoleControllingParty |
| PartyHoldingSomeOptionForControl（持有控制期权的一方） | 定义：持有行使某种法律上控制权益之期权的参与方。 | 父类：ControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.DeJureControllingInterest)（fibo-be-oac-cpty-11、fibo-be-oac-cpty-26） |
| Receiver（接管人） | 定义：由某个法院指定、负责清算某个不再具有偿付能力之实体事务的参与方。 | 父类：DeJureControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.CourtAppointedControl)（fibo-be-oac-cpty-09、fibo-be-oac-cpty-25） |
| SignificantControllingInterestParty（重大控制权益方） | 定义：在该实体中拥有介于某个较低显著门槛与 50% 之间（但不足 50%）的重大表决权权益的个人。 | 父类：DeJureControllingInterestParty |
| SoleControllingParty（单独控制方） | 定义：主导某个正式商业组织事务的单一实体。 | 父类：EntityControllingParty |
| TotalOwner（全资所有人） | 定义：对所拥有的实体拥有 100% 所有权的实体。 | 父类：ConstitutionalOwner |
| WarrantHolder（认股权证持有人） | 定义：持有某种认股权证的人，该权证一经行使即授予其在某个实体中的某种法律上控制权益。 | 父类：PartyHoldingSomeOptionForControl |

金融行业业务本体：业务实体，v1.0　87

===== [原文第 100 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasControllingInterestParty（有控制权益方） | 定义：标示有能力对某个正式商业组织行使某种控制的实体。 | 父属性：hasPartyInRole；定义域：FormallyConstitutedOrganization；值域：ControllingInterestParty |
| hasDegreeOfControl（有控制度） | 定义：就某种活动而言，（单独或与其他参与方共同）拥有的控制程度（部分、多数或完全）。 | 父属性：has；定义域：EntityControllingParty；值域：DegreeOfControl |
| hasMajorityControllingParty（有多数控制方） | 定义：公司的母方（如存在）。 | 父属性：isControlledToSomeDegreeBy；定义域：FormallyConstitutedOrganization；值域：MajorityControllingParty |
| hasNatureOfControl（有控制性质） | 定义：拥有控制的性质或种类，即事实控制或有限事实控制。 | 父属性：has；定义域：EntityControllingParty；值域：DeFactoControl |
| hasPercentageControl（有控制百分比） | 定义：标示某参与方对另一参与方所拥有的控制百分比（以 100 为满分）。 | 父属性：has；定义域：DegreeOfControl；值域：Percentage |
| hasSignificantControllingInterestParty（有重大控制权益方） | 定义：标示在本公司中拥有相当比例权益、但低于 50% 的实体。 | 父属性：hasControllingInterestParty；定义域：FormallyConstitutedOrganization；值域：SignificantControllingInterestParty |
| hasTotalOwner（有全资所有人） | 定义：标示完全控制该组织的参与方，即拥有 100% 权益的参与方。 | 父属性：hasConstitutionalOwner；定义域：FormallyConstitutedOrganization；值域：TotalOwner |
| holdsSomeMeansOf（持有某种手段） | 定义：该参与方持有的某种控制手段。 | 定义域：ControllingInterestParty；值域：ControllingCapacity |
| isBasedOnInvestmentEquity（基于投资权益） | 定义：标示基于投资的事实控制，即该控制基于某参与方对某种投资权益的持有。 | 父属性：isConferredBy；定义域：InvestmentBasedDeFactoControl；值域：InvestmentEquity |

88　金融行业业务本体：业务实体，v1.0

===== [原文第 101 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isControlledToSomeDegreeBy（在某种程度上受……控制） | 定义：标示对某个正式商业组织拥有某种控制程度的参与方。 | 父属性：isControlledBy；定义域：FormallyConstitutedOrganization；值域：EntityControllingParty |

#### 9.6.3 本体：公司所有权（Corporate Ownership）

本本体定义与公司特定所有权相关的概念。这些角色按参与方所享有的所有权来界定，是上述概念在以发行股份方式注册设立的公司中应用时的具体例子。

表 9.24　控制参与方本体元数据（译注：此表题为原文笔误，按内容实为公司所有权本体元数据）

| 元数据术语 | 取值 |
|---|---|
| sm:filename | CorporateOwnership |
| sm:fileAbbreviation | fibo-be-oac-cown |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateOwnership/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/ |

金融行业业务本体：业务实体，v1.0　89

===== [原文第 102 页] =====

[图] 原文第 102 页为整页插图（图题：图 9.49 —— 股东的定义），图见原文档

90　金融行业业务本体：业务实体，v1.0
===== [原文第 103 页] =====

[图：图 9.50 —— 公司所有权类层次结构，图见原文档]

[图：图 9.51 —— 持股的定义，图见原文档]

金融行业业务本体：业务实体，v1.0　91

===== [原文第 104 页] =====

表 9.25　公司所有权概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BeneficialOwner（受益所有人，又称 actual owner 实际所有人） | 定义：即使某项财产的所有权（产权）登记在另一实体（称为名义所有人 nominee 或注册所有人 registered owner）名下，仍享有该财产的占有和/或所有权利益（如收取收益）的实体。使用名义所有人（其可以是代理人、保管人或受托人）不改变税务申报与纳税责任方面的地位，受益所有人仍承担责任。定义来源：http://www.businessdictionary.com/definition/beneficial-owner.html | 父类：Shareholder |
| PublicShareholder（公众股东） | 定义：在某个上市公司中持有公开发行股份的股东。 | 父类：Shareholder |
| RegisteredShareholder（在册股东） | 定义：在某个公司的股东名册上登记的股东。 | 父类：Shareholder |
| Shareholder（股东） | 定义：拥有某个公司一股或多股股份、且股票凭证以其名义发行的个人、团体或组织。公司只有一名股东在法律上是允许的。在美国亦称 stockholder。定义来源：http://www.businessdictionary.com/definition/shareholder.html | 父类：TransferableContractHolder；父类：ConstitutionalOwner；属性限制：∃ isPlayedBy (holdsEquityIn.StockholdersEquity)（fibo-be-oac-cown-02、fibo-be-oac-cown-04） |
| Shareholding（持股） | 定义：股东（持股人）的法律权力随其持股比例而不同。通常，持股 10% 及以下不提供保护。持股 15% 可赋予请求法院反对变更股份类别权利的权力。持股至多 49.9% 通常赋予要求召开特别股东大会的权力。持股 50% 及以上赋予罢免董事、并按公司规则收购少数股东股份以将其逐出的权力。持股 75% 的股东有权修改组织大纲与组织章程及公司名称、削减股本、允许公司向其他股东购买自身股份以及关闭该业务。持股 100% 当然赋予公司立法下的全部权力。定义来源：http://www.businessdictionary.com/definition/company-shareholdings.html | 父类：FinancialAsset；属性限制：∃ isEquityHeldBy.Shareholder（fibo-be-oac-cown-01） |

92　金融行业业务本体：业务实体，v1.0

===== [原文第 105 页] =====

#### 9.6.4 本体：公司控制（Corporate Control）

本本体定义与公司特定控制相关的概念。这些概念以控制参与方本体中定义的一般控制类型（事实控制与控制性权益）为基础，是上述概念在以发行股份方式注册设立的公司中应用时的具体例子。

表 9.26　公司控制本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | CorporateControl |
| sm:fileAbbreviation | fibo-be-oac-cctl |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/OwnershipAndControl/CorporateControl/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/；http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateOwnership/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/OwnershipParties/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

金融行业业务本体：业务实体，v1.0　93

===== [原文第 106 页] =====

[图] 原文第 106 页为整页插图（图题：图 9.52 —— 母公司），图见原文档

94　金融行业业务本体：业务实体，v1.0

===== [原文第 107 页] =====

[图：图 9.53 —— 联属企业，图见原文档]

[图：图 9.54 —— 扩展的有表决权股东定义，图见原文档]

金融行业业务本体：业务实体，v1.0　95

===== [原文第 108 页] =====

[图] 原文第 108 页为整页插图（图题：图 9.55 —— 受控公司），图见原文档

96　金融行业业务本体：业务实体，v1.0

===== [原文第 109 页] =====

[图] 原文第 109 页为整页插图（图题：图 9.56 —— 扩展的公司定义），图见原文档

金融行业业务本体：业务实体，v1.0　97

===== [原文第 110 页] =====

[图] 原文第 110 页为整页插图（图题：图 9.57 —— 公司控制类层次结构），图见原文档

98　金融行业业务本体：业务实体，v1.0
===== [原文第 111 页] =====

[图] 原文第 111 页为整页插图（图题：图 9.58 —— 子公司），图见原文档

金融行业业务本体：业务实体，v1.0　99

===== [原文第 112 页] =====

表 9.27　公司控制概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Affiliate（联属方，又称关联方） | 定义：与某个特定人联属的人，是直接或间接通过一个或多个中介控制该特定人、受该特定人控制、或与其处于共同控制之下的人。 | 类公理：(MajorityControllingParty ∪ ControlledCompany)（fibo-be-oac-cctl-14） |
| ControlledCompany（受控公司） | 定义：另一个组织通过持有表决权股份而对其实施某种程度控制的公司。 | 父类：ControlledParty；属性限制：∃ hasIdentity.FormallyConstitutedOrganization（fibo-be-oac-cctl-04）；属性限制：∃ isPlayedBy (isControlledToSomeDegreeBy.IndependentParty)（fibo-be-oac-cctl-05） |
| DomesticUltimateParent（境内最终母公司） | 定义：在注册设立所在国家或司法管辖区内被认定为某一给定公司之最终母公司的组织；这种关系可能存在也可能不存在，例如在没有母公司的情形下。 | 父类：TotalControllingInterestCompany |
| GlobalUltimateParent（全球最终母公司） | 定义：被认定为某一公司之最终母公司的组织；这种关系可能存在也可能不存在，例如在没有母公司的情形下。 | 父类：TotalControllingInterestCompany |
| JointVenturePartner（合资方） | 定义：担任某一经营体之合资方角色的参与方。 | 父类：EntityControllingParty |
| NonWhollyOwnedSubsidiary（非全资子公司） | 定义：并非全资子公司的子公司。 | 父类：Subsidiary |
| OverFiftyPercentControllingInterestCompany（逾百分之五十控制权益公司） | | 父类：VotingShareholdingCompany |
| SignificantShareholdingCompany（重大持股公司） | 定义：在另一个公司中拥有重大表决权权益的公司。 | 父类：SignificantControllingInterestParty；父类：VotingShareholdingCompany |

100　金融行业业务本体：业务实体，v1.0

===== [原文第 113 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| StockCorporation（扩展自法人团体本体的股份公司定义） | 解释性注释：此处定义的限制扩展了股份公司的定义，将其与持有其股份的外部实体相关联。 | 属性限制：≥ 0 hasControllingInterestParty.VotingShareholder（fibo-be-oac-cctl-09）；属性限制：≥ 0 hasSignificantControllingInterestParty.SignificantShareholdingCompany（fibo-be-oac-cctl-08）；属性限制：≥ 0 hasMajorityControllingInterestParty.OverFiftyPercentControllingInterestCompany（fibo-be-oac-cctl-06）；属性限制：≥ 0 isWhollyOwnedBy.TotalControllingInterestCompany（fibo-be-oac-cctl-07） |
| Subsidiary（子公司） | | 父类：ControlledCompany |
| TotalControllingInterestCompany（全额控制权益公司，母公司） | 定义：对其持有所发行表决权股份的一个或多个组织拥有 100% 所有权的组织。解释性注释：凭借持有 100% 的股份所有权，全额控制权益公司（若存在差异）亦持有 100% 的控制性权益。因此，它既是全资所有人，也是全额控制方。 | 父类：TotalOwner；父类：OverFiftyPercentControllingInterestCompany |
| VotingShareholder（有表决权股东） | 定义：在某个以发行股份设立之有限责任的公司中拥有表决权股份的参与方。 | 父类：Shareholder；父类：DeJureControllingInterestParty；属性限制：∃ isPlayedBy (holdsSomeMeansOf.EquityBasedDeJureControl)（fibo-be-oac-cctl-03、fibo-be-oac-cctl-10） |
| VotingShareholding（有表决权持股） | 定义：对某种表决权股份的持有。 | 父类：Shareholding；属性限制：∃ isEquityHeldBy.VotingShareholder（fibo-be-oac-cctl-01） |
| VotingShareholdingCompany（有表决权持股公司） | 定义：在某个注册设立的公司中持有表决权股份的正式商业组织。 | 父类：VotingShareholder；属性限制：∃ hasIdentity.FormallyConstitutedOrganization（fibo-be-oac-cctl-02） |
| WhollyOwnedSubsidiary（全资子公司） | | 父类：Subsidiary |

金融行业业务本体：业务实体，v1.0　101

===== [原文第 114 页] =====

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasAffiliate（有联属方） | 定义：拥有这样一个参与方——其直接或间接通过一个或多个中介控制本公司、受本公司控制、或与本公司处于共同控制之下。 | 父属性：hasControllingInterestParty；定义域：StockCorporation；值域：Affiliate |
| hasDomesticUltimateParent（有境内最终母公司） | 定义：将某个组织与其被认定的最终母公司（在其注册设立所在国家或司法管辖区内，如存在）相关联。改编自：最终母公司的共识定义，并区分境内与全球母公司。 | 父属性：hasMajorityControllingParty；定义域：StockCorporation；值域：DomesticUltimateParent |
| hasGlobalUltimateParent（有全球最终母公司） | 定义：将某个组织与其被认定的最终母公司（如存在）相关联。改编自：最终母公司的共识定义，并区分境内与全球母公司。 | 父属性：hasMajorityControllingParty；定义域：StockCorporation；值域：GlobalUltimateParent |
| hasMajorityControllingInterestParty（有多数控制权益方） | 定义：将某个公司与对其拥有多数所有权及控制的组织（即其母组织，如存在）相关联。 | 父属性：hasSignificantControllingInterestParty；定义域：StockCorporation；值域：OverFiftyPercentControllingInterestCompany |
| hasMajorityOwnedSubsidiary（有多数持股子公司） | 定义：将某个公司与其多数持股的子公司之一相关联，即该公司持有其 50% 以上（50% 加一股）已发行股份的子公司。 | 父属性：hasSubsidiary；定义域：StockCorporation；值域：WhollyOwnedSubsidiary |
| hasSubsidiary（有子公司） | 定义：将某个公司与其子公司之一相关联，即该公司直接或间接通过一个或多个中介控制的联属企业。 | 定义域：StockCorporation；值域：Subsidiary |
| holdsMajorityControllingVotingRightsIn（持有多数控制性表决权） | 定义：将某个法人与某个该参与方持有其 50% 或以上控制性表决权的公司相关联。 | 父属性：holdsSignificantControllingVotingRightsIn；值域：StockCorporation |
| holdsSignificantControllingVotingRightsIn（持有重大控制性表决权） | 定义：将某个法人与某个该参与方持有其相当比例控制性表决权的公司相关联。 | 父属性：holdsSomeControllingVotingRightsIn；值域：StockCorporation |
| holdsSomeControllingVotingRightsIn（持有部分控制性表决权） | 定义：将某个法人与某个该参与方持有其部分控制性表决权的公司相关联。 | 父属性：controls；定义域：LegalPerson；值域：StockCorporation |
| isWhollyOwnedBy（被全资拥有） | 定义：将某个公司与其对其拥有 100% 所有权及控制的组织相关联。 | 父属性：hasMajorityControllingInterestParty；定义域：StockCorporation；值域：TotalControllingInterestCompany |

102　金融行业业务本体：业务实体，v1.0

===== [原文第 115 页] =====

#### 9.6.5 本体：高管（Executives）

本本体定义与高管及其正式能力相关的概念。本本体中定义的概念涵盖各类公司高级管理人员、董事会成员等，连同界定这些参与方角色所依据的各种能力，以及能够担任这些角色的实体种类（主要是自然人）。

表 9.28　高管本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Executives |
| sm:fileAbbreviation | fibo-be-oac-exec |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/Executives/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20150201/OwnershipAndControl/Executives/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/ControlParties/；http://www.omg.org/spec/EDMC-FIBO/BE/OwnershipAndControl/CorporateControl/；http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/CorporateBodies/；http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

金融行业业务本体：业务实体，v1.0　103

===== [原文第 116 页] =====

[图] 原文第 116 页为整页插图（图题：图 9.59 —— 高管类层次结构），图见原文档

104　金融行业业务本体：业务实体，v1.0

===== [原文第 117 页] =====

[图] 原文第 117 页为整页插图（图题：图 9.60 —— 注册设立权能），图见原文档

金融行业业务本体：业务实体，v1.0　105

===== [原文第 118 页] =====

[图] 原文第 118 页为整页插图（图题：图 9.61 —— 权力的授予），图见原文档

106　金融行业业务本体：业务实体，v1.0
===== [原文第 119 页] =====

[图：图 9.62 —— 负责任方，图见原文档]

[图：图 9.63 —— 事实控制权益，图见原文档]

金融行业业务本体：业务实体，v1.0　107

===== [原文第 120 页] =====

[图：图 9.64 —— 董事会与董事会能力的定义，图见原文档]

[图：图 9.65 —— 董事会成员资格与权力，图见原文档]

108　金融行业业务本体：业务实体，v1.0

===== [原文第 121 页] =====

[图：图 9.66 —— 有表决权股东，图见原文档]

[图：图 9.67 —— 公司高级管理人员，图见原文档]

金融行业业务本体：业务实体，v1.0　109

===== [原文第 122 页] =====

表 9.29　高管概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| DeFactoControllingInterestParty（自"控制参与方"本体扩展的事实控制权益方定义） | 解释性注释：控制权所有人（即 SEC 规章所称的控制人 control person）可以拥有某种手段或权利，使其能够通过代理权委托或投票以外的途径对董事会组成行使控制。并非所有控制人都拥有这一权能，因为它并非持有重大（例如 20% 或以上）所有权权益所固有。 | 属性限制：≥ 0 nominates.BoardMember（fibo-be-oac-exec-03） |
| VotingShareholder（自"公司控制"本体扩展的有表决权股东定义） | 解释性注释：有表决权股东可以通过以下方式对董事会组成行使控制：(1) 亲自出席股东大会并直接投票；(2) 指定代理人按其意志投票，既可以按代理委托书所载建议投票，也可以按偏离该建议但在代理委托书上详细说明的方式投票；(3) 明示或默示地拒绝该代理委托；或 (4) 通过其自行直接创建的表决票。 | 属性限制：≥ 0 elects.BoardMember（fibo-be-oac-exec-01） |
| ArticlesOfIncorporation（公司章程，又称 articles of association 组织章程） | 定义：公司章程是这样一种合同：(1) 存在于成员（股东、认股人）与该组织之间；(2) 存在于成员相互之间。它规定董事与股东个人及在会议中的权利和义务。某些法定条款（如涉及股份配发、转让与没收的条款）必须载入；其余条款由股东选定，以构成该组织的章程细则。但法院可裁定某项条款越权（ultra vires），如果其被认为不公平、不合法或不合理。章程副本须向相应主管机关（如公司注册官）备案。章程是公开文件，任何人（通常需付费）均可在该组织场所或注册官办公室查阅。该组织的贷款人特别关注其中对借款设定上限的条款——超过该上限，组织管理层在承担更多债务之前必须获得股东批准。美国惯用术语为 articles of incorporation（公司设立章程）。定义来源：http://www.businessdictionary.com/definition/articles-of-association.html | 父类：InstrumentOfIncorporation |
| Auditor（审计师） | 定义：具备（州一级）资格开展审计的个人。审计师可以是内部审计师（其本职工作即审计自己所在公司的人），也可以是外部审计师（来自公司外部的人，通常受雇于服务众多不同客户的审计事务所）。定义来源：http://www.investorwords.com/326/auditor.html | 父类：ResponsibleParty |

110　金融行业业务本体：业务实体，v1.0

===== [原文第 123 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BoardCapacity（董事会能力） | 定义：存于某个公司董事会之中的能力。 | 父类：DelegatedLegalAuthority；属性限制：∃ isConferredOn.BoardMember（fibo-be-oac-exec-10）；属性限制：≥ 1 isConferredBy (InstrumentOfIncorporation ∪ CompanyBylaw ∪ BoardAgreement)（fibo-be-oac-exec-07、fibo-be-oac-exec-34）；属性限制：∃ isGovernedBy.CompanyLaw（fibo-be-oac-exec-12） |
| BoardMember（董事会成员，董事） | 定义：某个公司董事会中的成员。 | 父类：OrganizationMember；父类：LegallyDelegatedAuthority；属性限制：∃ hasIdentity.LegalPerson（fibo-be-oac-exec-05）；属性限制：∃ isPlayedBy (isMemberOf.BoardOfDirectors)（fibo-be-oac-exec-02、fibo-be-oac-exec-31）；属性限制：isPlayedBy (= 1 isAPartyTo.BoardAgreement)（fibo-be-oac-exec-19、fibo-be-oac-exec-30） |

金融行业业务本体：业务实体，v1.0　111

===== [原文第 124 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| BoardOfDirectors（董事会） | 定义：注册设立公司的治理机构（称为 the board）。其成员（董事）通常由公司认股人（股东）选举（一般是在年度股东大会即 AGM 上），以治理公司并维护认股人的利益。董事会拥有最终决策权，且通常有权：(1) 确定公司的政策、目标与总体方向；(2) 通过章程细则；(3) 任命名顾问委员会、执行委员会、财务委员会及其他委员会的成员；(4) 聘任、监督、评估并解聘董事总经理与高级管理人员；(5) 确定并支付股利；以及 (6) 增发股份。尽管其成员未必都参与公司的日常经营，但整个董事会（依据集体责任原则）对公司政策、行为及不作为的后果承担责任。董事会成员通常包括最高层的高管（称为内部董事 inside directors 或执行董事 executive directors），以及从更广泛的社会中选出的专家或受敬重人士（称为外部董事 outside directors 或非执行董事 non-executive directors）。定义来源：http://www.businessdictionary.com/definition/board-of-directors.html | 父类：EntityControllingParty；属性限制：∃ hasMember.BoardMember（fibo-be-oac-exec-04）；属性限制：∃ hasIdentity.Group（fibo-be-oac-exec-18）；属性限制：∃ isPlayedBy (hasCapacity.BoardCapacity)（fibo-be-oac-exec-33）；属性限制：∃ nominates.CorporateOfficer（fibo-be-oac-exec-24） |
| Bylaw（章程细则，又称 byelaws、delegated legislation 授权立法） | 定义：公司章程细则在英国通常称为组织章程（Articles of Association），在美国称为公司设立章程（Articles of Incorporation）。在政府用法中，bylaws 一词用于描述由部委、地方当局（例如市政当局）或公共公司依照成文法（称为母法 parent act）授予或授予其权力之下的权力制定的法律、命令、条例、规则等。改编自：http://www.businessdictionary.com/definition/bylaw.html | 父类：Law |
| ChiefExecutiveOfficer（首席执行官，CEO） | 定义：对公司整体经营与业绩负责的最高执行官。他/她是公司的领导者，充当董事会（the board）与公司各部分或各层级之间的主要纽带，并对公司的成败负全责。CEO 的主要职责之一是维护并执行董事会确立的公司政策。其亦称总裁（President）或董事总经理（managing director），还可以兼任董事会主席（chairman 或 chairperson）。定义来源：http://www.businessdictionary.com/definition/chief-executive-officer-CEO.html | 父类：CorporateOfficer；父类：ExecutiveBoardMember |

112　金融行业业务本体：业务实体，v1.0

===== [原文第 125 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| ChiefFinancialOfficer（首席财务官，CFO） | 定义：负责某个公司或项目之财务控制与规划的最高层高管。他/她主管全部会计职能，包括：(1) 信用控制；(2) 编制预算与财务报表；(3) 协调融资与筹资；(4) 监控支出与流动性；(5) 管理投资与税务事项；(6) 向董事会报告财务业绩；以及 (7) 向 CEO 及时提供财务数据。亦称首席财务员（chief finance officer）、审计长（comptroller）、财务总监（controller）或财务控制长（finance controller）。定义来源：http://www.businessdictionary.com/definition/chief-financial-officer-CFO.html | 父类：CorporateOfficer；父类：Executive |
| CompanyBylaw（公司章程细则，又称 corporate bylaw） | 定义：管辖某个公司之管理的正式规则与条例。在注册设立时与章程（charter）一并制定。定义来源：http://www.investorwords.com/660/bylaws.html | 父类：Bylaw |
| CompanyLaw（公司法，又称 corporate law） | 定义：规范公司之设立、注册或注册成立、治理与解散的立法。定义来源：http://www.businessdictionary.com/definition/company-law.html | 父类：StatuteLaw |
| CompanySecretary（公司秘书，美国称 corporate secretary） | 定义：由公司董事任命、负责确保该公司遵守公司立法下法律义务的高级管理人员。他/她的正式职责包括：(1) 召集会议；(2) 记录会议纪要；(3) 保管法定记录簿；(4) 适当支付股利与利息；以及 (5) 妥善起草与执行协议、合同及决议。公司秘书并非自动成为公司的雇员，且若受聘承担执行职责，不得担任其董事股东。若某公司仅有两名董事，其中一人可出任其秘书；但独资董事不得兼任。某公司（如会计师事务所）不得出任任何公司的公司秘书。在美国称为 corporate secretary。定义来源：http://www.businessdictionary.com/definition/company-secretary.html | 父类：CorporateOfficer |

金融行业业务本体：业务实体，v1.0　113

===== [原文第 126 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| CompanyStatutoryObligation（公司法定义务） | 定义：公司法（成文法）中规定的义务。 | 父类：StatutoryResponsibility；属性限制：∃ isMandatedBy.CompanyLaw（fibo-be-oac-exec-11） |
| CorporateOfficer（公司高级管理人员） | 定义：被赋予某些经营职责的公司高管。公司高级管理人员通常由董事会任命，通常包括首席执行官（CEO）、首席财务官（CFO）、总裁，在某些公司还包括首席运营官。定义来源：http://www.investorwords.com/15091/corporate_officers.html | 父类：ResponsibleParty；属性限制：∃ hasIdentity.NaturalPerson（fibo-be-oac-exec-15）；属性限制：∃ isPlayedBy (hasResponsibility.CorporateOfficerDuty)（fibo-be-oac-exec-22、fibo-be-oac-exec-26）；属性限制：∃ isPlayedBy (hasResponsibility.CompanyStatutoryObligation)（fibo-be-oac-exec-09、fibo-be-oac-exec-28）；属性限制：∃ isPlayedBy (hasCapacity.CorporateOfficerCapacity)（fibo-be-oac-exec-16、fibo-be-oac-exec-32）；属性限制：∃ isPlayedBy (hasCapacity.SignatoryCapacity)（fibo-be-oac-exec-20、fibo-be-oac-exec-29） |
| CorporateOfficerCapacity（公司高管能力） | 定义：授予某个公司之公职人员的能力。范围注释：该术语最初参照注册设立公司表述，现已与其相关术语一并改为适用于任何法人团体；未来可能针对注册设立公司及其他法人团体进行特化。 | 父类：DelegatedLegalAuthority；属性限制：∃ isConferredBy.CompanyLaw（fibo-be-oac-exec-21） |
| CorporateOfficerDuty（公司高管职责） | 定义：某个公司的高级管理人员所负的某种职责。 | 父类：CompanyStatutoryObligation |
| Executive（高管） | 定义：被任命负责管理某个组织事务、并被授予在规定边界内作出决定之权力的人。定义来源：http://www.businessdictionary.com/definition/executive.html | 父类：LegallyDelegatedAuthority；属性限制：∃ hasIdentity.NaturalPerson（fibo-be-oac-exec-23） |
| ExecutiveBoardMember（执行董事，又称 inside director 内部董事） | 定义：担任某个公司董事会成员、同时在该公司承担执行职责的个人。 | 父类：Executive；父类：BoardMember |

114　金融行业业务本体：业务实体，v1.0
===== [原文第 127 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| InstrumentOfIncorporation（扩展自法人团体本体的注册设立文书定义） | 解释性注释：扩展注册设立文书的定义，以约束公司章程细则。 | 属性限制：= 1 governs.CompanyBylaw（fibo-be-oac-exec-06） |
| LegallyDelegatedAuthority（法律上受权方） | 定义：对某个实体拥有某种法律控制的参与方。 | 父类：ControllingParty；属性限制：∃ hasIdentity.LegalPerson（fibo-be-oac-exec-14） |
| NonExecutiveBoardMember（非执行董事，又称 outside director 外部董事） | 定义：担任某个公司董事会成员、但对公司经营不承担执行职责的人。 | 父类：BoardMember |
| ResponsibleParty（负责任方） | 定义：被赋予某种职责的参与方。 | 父类：PartyInRole；属性限制：∃ hasIdentity.NaturalPerson（fibo-be-oac-exec-08）；属性限制：∃ isPlayedBy (hasResponsibility.Duty)（fibo-be-oac-exec-17） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| delegatesControlTo（向……授予控制权） | 定义：标示该法人已向其授予某种权力或控制的参与方。改编自：最终母公司的共识定义，并区分境内与全球母公司。 | 父属性：designates；定义域：LegalPerson；值域：LegallyDelegatedAuthority |
| elects（选举） | 定义：通过投票选择某人担任某一职位或其他职位。示例：协会管理人员的选举、股东对董事的选举。改编自：http://www.businessdictionary.com/definition/elect.html；改编自：http://www.investorwords.com/9558/election.html | 定义域：PartyInRole；值域：PartyInRole |

金融行业业务本体：业务实体，v1.0　115

===== [原文第 128 页] =====

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasDelegatedControlOfItself（有对自身的受授控制权） | 定义：标示已向该参与方授予某种权力或控制的法人，且因此该参与方对自身拥有控制权。 | 父属性：hasDelegatedControlOf；定义域：LegallyDelegatedAuthority；值域：LegalPerson；属性公理：为 delegatesControlTo 的逆 |
| hasResponsibleParty（有负责任方） | 定义：就某个正式组织负有某种特定职责的参与方。 | 父属性：hasPartyInRole；定义域：FormalOrganization；值域：ResponsibleParty |
| hasResponsibility（有职责） | 定义：标示负责任者所承担的某一特定义务负担。改编自：http://dictionary.reference.com/browse/responsibility | 父属性：hasCapacity；定义域：AutonomousAgent；值域：Duty |
| hasVestedInIt（有被授予的权力） | 定义：标示授予该控制参与方的被授予之法律权力。 | 父属性：hasCapacity；定义域：LegallyDelegatedAuthority；值域：DelegatedLegalAuthority |
| nominates（提名） | 定义：任命某人或推荐其被任命至某一职位或岗位。解释性注释：注意 nominates 被定义为两个"角色中的参与方"之间的关系（其值域在审计师情形下可以是公司或合伙企业），而 appoints 则是独立参与方之间的关系。定义来源：http://www.merriam-webster.com/dictionary/nominate | 定义域：PartyInRole；值域：PartyInRole |

116　金融行业业务本体：业务实体，v1.0

===== [原文第 129 页] =====

### 9.7 模块：按功能定义的业务实体（Functionally Defined Business Entities）

表 9.30　按功能定义的业务实体模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Functional Entities |
| sm:moduleAbbreviation | FIBO-BE-FCT |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 本模块包含描述按功能（而非形式）定义的实体的本体。这些实体包括特殊目的载体、银行、营利与非营利实体等，也包括按其在某一过程中所发挥之功能来描述的实体，例如清算所、结算实体等。 |

#### 9.7.1 本体：功能实体（Functional Entities）

本本体为按功能定义的实体定义基础概念，例如某一功能性定义实体可能采取的各种形式之间的关系。它还包括若干按功能定义的基本实体类型，例如商业实体与非营利实体。本本体中的概念可在其他本体中扩展，后者可专用于特定种类的功能性定义业务实体或组织。

表 9.31　功能实体本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | FunctionalEntities |
| sm:fileAbbreviation | fibo-be-fct-fct |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/FunctionalEntities/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20150201/FunctionalEntities/FunctionalEntities/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/；http://www.omg.org/spec/EDMC-FIBO/BE/Corporations/Corporations/ |

金融行业业务本体：业务实体，v1.0　117

===== [原文第 130 页] =====

[图] 原文第 130 页为整页插图（图题：图 9.68 —— 功能实体类层次结构），图见原文档

118　金融行业业务本体：业务实体，v1.0

===== [原文第 131 页] =====

[图：图 9.69 —— 功能实体，图见原文档]

[图：图 9.70 —— 商业企业，图见原文档]

金融行业业务本体：业务实体，v1.0　119

===== [原文第 132 页] =====

表 9.32　功能实体概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Business（商业企业） | 定义：以货物和服务相互交换或换取货币的组织或经济体系。每个商业企业都需要某种形式的投资以及足够的、可长期向其售出产出的顾客，方能盈利。商业企业可以为私人拥有、非营利或国家所有。公司型商业企业的示例是百事公司（PepsiCo），而家庭式餐饮企业则是私人企业。定义来源：http://www.businessdictionary.com/definition/business.html | 父类：FunctionalBusinessEntity；属性限制：≥ 1 isCharacterizedBy.CommercialActivity（fibo-be-fct-fct-06） |
| Commerce（商贸） | 定义：买卖货物的商业活动。 | 父类：CommercialActivity |
| CommercialActivity（商业活动） | 定义：开展贸易及其他商业性（即营利性）活动的情境。解释性注释：正是这种情境把商业企业或商业组织与一般组织区分开来，后者包括政府、跨国组织与非营利组织。注意，这些区分通常是参照上述各类情境作出的，并不一定反映在这些组织的结构之中。 | |
| CooperativeSociety（合作社） | 定义：由顾客或工人拥有、管理并为其利益服务的商业企业。 | 父类：FunctionalBusinessEntity |
| FamilyOffice（家族办公室） | 定义：相关立法中所界定的家族办公室。 | 父类：FunctionalBusinessEntity |
| FunctionalBusinessEntity（功能性业务实体） | 定义：按其功能界定的业务实体。解释性注释：功能性业务实体的关键区别特征在于：它本身可以被组建为某种业务实体或法律实体，但对该实体的定义并不依赖于其始终具有某一特定法律结构（例如始终是一家有限公司）。以此方式可定义例如银行、特殊目的载体、大多数政府机构等。 | 父类：AgentInRole；属性限制：= 1 hasIdentity.AutonomousAgent（fibo-be-fct-fct-03） |
| Merchant（商户） | 定义：从事贸易活动的业务实体。 | 父类：Business；属性限制：≥ 1 isCharacterizedBy.Commerce（fibo-be-fct-fct-02） |

120　金融行业业务本体：业务实体，v1.0

===== [原文第 133 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| SoleProprietorship（独资企业，又称 proprietorship、sole trader 个体经营者） | 定义：在税务与责任目的上，个人与其公司被视为同一实体的商业结构。解释性注释：独资企业是未在州里登记为有限责任公司或公司的企业。所有人不为该公司单独缴纳所得税，而是在其个人所得税申报表中报告业务收入或亏损。所有人与独资企业不可分离，因此其对任何业务债务承担责任。定义来源：investorwords.com | 父类：Business；属性限制：= 1 hasIdentity.NaturalPerson（fibo-be-fct-fct-01） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| isCharacterizedBy（以……为特征） | 定义：情境性定义之物被定义时所处的那种情境。 | 属性公理：为 characterizes 的逆 |

#### 9.7.2 本体：发布者（Publishers）

本本体为信息发布者定义基础概念，包括其主要功能是发布信息的实体，以及（无论其是否为该意义上的发布者）担任某种信息之发布者角色的实体。本本体还包括所发布的信息本身，即出版物。

表 9.33　发布者本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | Publishers |
| sm:fileAbbreviation | fibo-be-fct-pub |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/Publishers/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/FunctionalEntities/Publishers/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/BE/FunctionalEntities/FunctionalEntities/；http://www.omg.org/spec/EDMC-FIBO/FND/ |

金融行业业务本体：业务实体，v1.0　121

===== [原文第 134 页] =====

[图：图 9.71 —— 发布者、出版物与发布机构的定义，图见原文档]

表 9.34　发布者概念

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| Publication（出版物） | 定义：以印刷方式（如报纸、杂志、小册子、信件、电报，经计算机调制解调器或程序，或以海报、宣传册、小册子）、口头方式或广播方式（电台、电视）公开的任何东西。改编自：http://legal-dictionary.thefreedictionary.com/Publication | 父类：Document |
| Publisher（发布者） | 定义：负责印刷或分发数字信息或印刷信息的参与方。解释性注释：该角色通常由某种功能为发布机构（有时在该不同意义上也称为 publisher）的实体担任。发布者还可以包括银行、政府机构等。改编自：http://www.businessdictionary.com/definition/publisher.html | 父类：PartyInRole；属性限制：= 1 hasIdentity.IndependentParty（fibo-be-fct-pub-01） |

122　金融行业业务本体：业务实体，v1.0
===== [原文第 135 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| PublishingHouse（发布机构） | 定义：其主要角色是发布信息的某个组织。范围注释：此处所指意义上的发布机构，包括任何以直接或间接方式传播信息、且不论信息类型如何而使信息公开可用的组织。其中包括主要功能为市场数据供应商的组织。 | 父类：FunctionalBusinessEntity；属性限制：= 1 hasIdentity.FormalOrganization（fibo-be-fct-pub-02） |

属性

| **名称** | **注释** | **属性公理** |
|---|---|---|
| hasPublisher（有发布者） | 定义：其角色是发布该信息的某个人或组织。 | 定义域：Publication；值域：Publisher；逆属性：publishes |
| isPublishedBy（由……发布） | 定义：标示传播该材料的独立参与方（即个人或组织）。 | 定义域：Publication；值域：IndependentParty |
| publishes（发布） | 定义：编制并向公众发布供其消费的材料。定义来源：http://www.thefreedictionary.com/publish | 定义域：Publisher；值域：Publication |

### 9.8 模块：独资企业（Sole Proprietorships）

下文表 9.35 给出定义独资企业模块主要元数据元素的元数据。

表 9.35　独资企业模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Sole Proprietorships |
| sm:moduleAbbreviation | FIBO-BE-SPS |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 本模块包含描述由单个人开展、且该人对该经营的全部债务直接负责的业务实体或金融经营体的本体。 |

金融行业业务本体：业务实体，v1.0　123

===== [原文第 136 页] =====

#### 9.8.1 本体：独资企业（Sole Proprietorships）

本本体定义表示独资企业（即由对组织债务负责的个人拥有的组织）的基础概念。

下文表 9.36 给出定义独资企业本体主要元数据元素的元数据。

表 9.36　独资企业本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | SoleProprietorships.rdf |
| sm:fileAbbreviation | fibo-be-sps-sps |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/SoleProprietorships/SoleProprietorships/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/SoleProprietorships/SoleProprietorships/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/ |

图 9.72 概览了独资企业本体中定义的概念。

[图：图 9.72 —— 独资企业概念，图见原文档]

独资企业本体的详细内容见表 9.37。

表 9.37　独资企业明细

类

124　金融行业业务本体：业务实体，v1.0

===== [原文第 137 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| SoleProprietor（独资经营者，又称 sole owner 独资所有人、sole trader 个体经营者） | 定义：拥有某个业务、享有该业务全部利润的权利、且在税务与责任目的上与该业务被视为同一（未注册设立的）实体的参与方。解释性注释：独资经营者对任何业务债务承担无限责任。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：Owner；属性限制：= 1 hasIdentity.LegallyCapablePerson（fibo-be-sps-sps-05）；属性限制：∃ isPlayedBy (ownsAndControls.SoleProprietorship)（fibo-be-sps-sps-03、fibo-be-sps-sps-04） |

金融行业业务本体：业务实体，v1.0　125

===== [原文第 138 页] =====

| **名称** | **注释** | **类表达式** |
|---|---|---|
| SoleProprietorship（独资企业） | 定义：由单个人拥有的未注册设立的企业。改编自：Barron's Dictionary of Business and Economics Terms, Fifth Edition, 2012 | 父类：BusinessEntity、FormalOrganization；属性限制：∃ hasCapacity.LiabilityCapacity（fibo-be-sps-sps-02）；属性限制：= 1 isOwnedAndControlledBy.LegallyCapablePerson（fibo-be-sps-sps-01） |

### 9.9 模块：私人有限公司（Private Limited Companies）

下文表 9.38 给出定义私人有限公司模块主要元数据元素的元数据。

表 9.38　私人有限公司模块元数据

| 元数据术语 | 取值 |
|---|---|
| sm:moduleName | Private Limited Companies |
| sm:moduleAbbreviation | FIBO-BE-PLC |
| sm:moduleVersion | 1.0 |
| sm:moduleAbstract | 本模块包含描述私人有限公司所对应业务实体的本体，即同时具有公司与合伙企业或独资企业某些特征的混合型业务实体。 |

#### 9.9.1 本体：私人有限公司（Private Limited Companies）

本本体定义表示私人有限公司的基础概念，即兼具公司与合伙企业特征但两者皆非的公司。

下文表 9.39 给出定义私人有限公司本体主要元数据元素的元数据。

126　金融行业业务本体：业务实体，v1.0

===== [原文第 139 页] =====

表 9.39　私人有限公司本体元数据

| 元数据术语 | 取值 |
|---|---|
| sm:filename | PrivateLimitedCompanies.rdf |
| sm:fileAbbreviation | fibo-be-plc-plc |
| OntologyIRI | http://www.omg.org/spec/EDMC-FIBO/BE/PrivateLimitedCompanies/PrivateLimitedCompanies/ |
| owl:versionIRI | http://www.omg.org/spec/EDMC-FIBO/BE/20160201/PrivateLimitedCompanies/PrivateLimitedCompanies/ |
| sm:dependsOn | http://www.omg.org/spec/EDMC-FIBO/FND/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/LegalPersons/；http://www.omg.org/spec/EDMC-FIBO/BE/LegalEntities/FormalBusinessOrganizations/ |

图 9.73 概览了私人有限公司本体中定义的概念。

[图：图 9.73 —— 私人有限公司概念，图见原文档]

私人有限公司本体的详细内容见表 9.40。

表 9.40　私人有限公司明细

金融行业业务本体：业务实体，v1.0　127

===== [原文第 140 页] =====

类

| **名称** | **注释** | **类表达式** |
|---|---|---|
| PrivateCompanyWithLimitedLiability（承担有限责任的私人公司） | 定义：同时具有公司与合伙企业或独资企业（视所有人多少而定）某些特征的混合型业务实体。解释性注释：承担有限责任的私人公司虽是业务实体，却不是公司。该法律形式与公司共有的主要特征是有限责任，与合伙企业共有的主要特征是穿透式所得税征收的适用性。它通常比公司更灵活，并且非常适合单一所有人的公司。改编自：https://en.wikipedia.org/wiki/Limited_liability_company#Overview | 父类：BusinessEntity、JuridicalPerson、FormallyConstitutedOrganization |

128　金融行业业务本体：业务实体，v1.0

===== [原文第 141 页] =====

## 附录 A：本规范随附的交付物（规范性）

FIBO 本体以下列形式交付：(1) 以 RDF/XML 序列化的 OWL（规范且权威）；(2) UML XMI——由应用了 RDF 与 OWL 之 ODM 档案（profile）的 UML 序列化而来（规范性）；(3) ODM XMI——基于 RDF 与 OWL 的 ODM MOF 元模型序列化而来（规范性）；以及 (4) Visual Ontology Modeler（VOM）模型文件——基于 MagicDraw 的 VOM 插件（说明性）。如果 OWL 文件、ODM XMI 与 UML XMI 之间存在差异，以 OWL 文件为准，其次是 UML XMI，最后是 ODM XMI。

无论其形式如何，业务实体所含的每个本体均规范性引用 DCMI 都柏林核心元数据术语（Dublin Core Metadata Terms）[1]、W3C 简单知识组织系统（SKOS）推荐标准 [2] 以及 OMG 架构委员会的规范元数据推荐（Specification Metadata Recommendation）[3]，它们不属于本规范的组成部分。

各 RDF/XML 文件按模块（目录）组织，并在给定模块内按名称的字母顺序排列，如各 OWL 文件的 URI 结构所示。这些文件是符合 UTF-8 的 XML 模式文件，同时符合 OWL 2，可使用任何文本编辑器、XML 编辑器或 RDF 或 OWL 编辑器查看。其语法正确性已通过 W3C RDF 校验器与曼彻斯特大学 OWL 2 校验器验证，并已使用 Clark & Parsia 的 Pellet OWL 2 推理器以及牛津大学的 HermiT OWL 2 推理器检查其逻辑一致性。预期在本规范获批后，这些 OWL 本体将可随同技术文档（HTML）从 OMG 网站解引（dereference）。

[1] http://www.dublincore.org/documents/dcmi-terms/

[2] http://www.w3.org/TR/2009/REC-skos-reference-20090818/

[3] http://www.omg.org/techprocess/ab/SpecificationMetadata/

金融行业业务本体：业务实体，v1.0　129

===== [原文第 142 页] =====

本页有意留白。

130　金融行业业务本体：业务实体，v1.0
