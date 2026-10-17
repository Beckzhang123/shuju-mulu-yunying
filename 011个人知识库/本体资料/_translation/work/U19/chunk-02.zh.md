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
