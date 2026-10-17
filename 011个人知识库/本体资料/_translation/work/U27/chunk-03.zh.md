===== [原文第 120 页] =====

船舶 STEP 标准
几乎所有 AP 都可供大多数行业使用。以下是船舶行业使用 ISO 10303 STEP 进行产品模型数据交换的关键需求。
系统标准
AP 233——系统工程数据表示（开发中）
AP 233 满足交换系统需求的需要。其范围包括与系统概念的一致性；配置控制；需求、需求分析以及功能分配/分析/行为；以及物理架构。
AP 239——产品生命周期支持（已出版）
AP 239 满足从概念到报废处置的系统支持需要。它使你能够：请求、定义、论证、批准、安排工作活动/资源并捕获其反馈；将产品需求和配置记录为按设计（as-designed）、按制造（as-built）和按维护（as-maintained）状态；提供关于产品属性、运行状态、行为和使用的反馈；并为完整的船舶描述（包括结构包络、分布系统和子系统/设备）定义支持机会、设施、人员和组织。
船体结构包络（船型、结构、布置）
分布系统（电气、管路、暖通空调（HVAC）、电缆托架、机械）
任务子系统/设备（PLIB、RDL）
船体结构包络标准
以下是可通过 ISO 10303 船舶 STEP AP 与 ISO 13584 PLIB 标准交换的部分产品模型数据。
114

===== [原文第 121 页] =====

AP 215——船舶布置（已出版）
AP 215:2004 支持以下活动：将船舶划分
为舱室与区域；容积计算；舱室连通性/
相邻性检查；稳性计算与空间可达性；
面积/容积报告；液舱容量。
AP 216——船舶型表面（已出版）
AP 216:2003 涉及主船体型表面尺寸与
特性、内部舱室边界、附体、静水力学特性、
螺旋桨和控制面。
AP 218——船舶结构（已出版）
AP 218:2004 涉及造船活动以及与设计和
制造早期阶段相关的应用的数据传递，
例如：板材、加强筋、型材、装配体、连接性、
焊缝、审批和更改标识。
115

===== [原文第 122 页] =====

分布系统标准
AP 227——工厂空间配置（已出版）
AP 227:2005 是一项涉及过程工厂和船舶中物件空间配置的 ISO 标准。AP 227:2001 支持传递为过程工厂设施中的管路设计提供支持所必需的产品定义。第 2 版增加了 HVAC 和电缆托架信息，以及分布系统信息，例如：流量；选型；应力；连接性检查；系统测试；干涉检测；制造、装配和安装说明。第 2 版还涉及机械系统，例如输送机系统或船舶动力传动系统。
HVAC
管路
机械
电缆托架
AP 212——电气技术设计与安装（已出版）
AP 212:2001 是一项 ISO 标准，规定了
电气技术工厂与工业系统设计信息交换的
信息需求。它涉及传递为电气和电缆
托架提供支持所必需的电气产品定义：
电流分析；设备；照明；电缆选型；
电气连接性检查；以及干涉检测。
任务子系统/设备标准
用于零件库和目录的 ISO 13584 与 15926
在设施或船舶的产品模型数据交换能够进行之前，我们需要先成功完成构成装配体的组件的交换。为此，T 23 还参与了零件库交换的两种备选方案。我们希望能够支持这两种交换零件目录信息的方式。
AP 214——汽车机械设计过程核心数据（已出版）
AP 214:2001 用于交换机械几何、产品
结构、配置管理、装配体、供应商、
公差及其他信息。它包括图纸交换，
从而确保可以交换一套完整的制造
技术数据包。
116

===== [原文第 123 页] =====

小结
几何只是产品中需要共享和归档的一个方面。STEP AP 还捕获组件与系统的其他数据，以改进重要船舶信息的共享。更多信息见：
ISO 目录 - http://www.iso.org/iso/en/CatalogueListPage.CatalogueList/
ISO TC 184/SC 4/WG 3/T 23（船舶团队）- http://www.nsrp.org/t23/
ANSI 目录 - http://webstore.ansi.org/ansidocstore/default.asp/
美国国家造船研究计划 - http://www.nsrp.org/
欧洲海洋电子商务标准协会 - http://www.emsa.org/
日本造船技术协会（JSTRA）- http://www.jstra.jp/
韩国 STEP 中心 - http://kstep.or.kr/
PDES, Inc. - http://pdesinc.aticorp.org/
2.9.3 机电套件
用于机电产品模型数据交换的 ISO 10303
STEP 开发社区正在努力确保这些标准支持国际产品模型交换需求。电子界正参与其中，以确保其产品模型数据能够交换以支持真实的业务过程。STEP 中的集成资源部分涉及几何、材料、公差、配置管理、产品数据管理及其他一般需求。应用协议（AP）部分则是针对特定产品和过程开发的。
机电 STEP 标准
几乎所有 AP 都可供大多数行业用于大多数产品。以下是电子行业使用 ISO 10303 STEP 进行产品模型数据交换的关键需求。而且下面的 AP 可用于多个生命周期阶段。例如，AP 210 可以按生命周期和领域情境对需求进行分类，支持分析过程的声明、输入/输出和仿真库，支持设计和物料清单，并为印制布线/电路板提供制造/检验数据。
通用标准
AP 203——配置控制的机械零件与装配体三维设计（已出版）
AP 203 用于交换几何、产品结构和配置管理数据。第 2 版通过 ISO 10303 可重用数据模块为三维交换增加了公差、构造历史、图层和颜色。
117

===== [原文第 124 页] =====

系统标准
AP 233——系统工程数据表示（开发中）
AP 233 满足交换系统需求的需要。
其范围包括：与系统概念的一致性；
配置控制；需求、需求分析以及功能
分配/分析/行为；以及物理架构。
AP 232——技术数据打包：核心信息与交换（已出版）
AP 232 提供将产品信息组打包/关联
的结构，从而实现受配置控制的交换。
产品信息可以以该 AP 的 STEP 格式、
另一种 AP 的 STEP 格式或任何其他
格式交换。这一能力可满足如下工业
需求：从产品单品视角和基于文档的
视角出发，在发起组织、合作伙伴、
供应商和客户之间传达和共享产品的
完整设计定义。
AP 239——产品生命周期支持（已出版）
AP 239 满足从概念到报废处置的系统
支持需要。它使你能够：请求、定义、论证、
批准、安排工作活动/资源并捕获其
反馈；将产品需求和配置记录为按设计、
按制造和按维护状态；提供关于产品
属性、运行状态、行为和使用的反馈；
并为完整的船舶描述（包括结构包络、
分布系统和子系统/设备）定义支持
机会、设施、人员和组织。
118

===== [原文第 125 页] =====

电气标准
AP 210——电子装配、互连与封装设计（已出版）
AP 210 规定了机电设计过程的数据。
它包括支持电气模块多级层次设计
所需的特定数据，涵盖设计的电气与
机械（结构/热）两个方面。物理模型
支持多个保真度级别。支持完全中性
的电气/机械元件库。支持二维和三维
互连的详细布局结构与特征，包括
OEM 与制造方视图。
AP 212——电气技术设计与安装（已出版）
AP 212 是一项 STEP 交换标准，规定了
电气技术工厂与工业系统设计信息的
数据表示。它涉及为电气和电缆托架
提供支持所必需的电气产品定义：
电流分析；设备；照明；电缆选型；
电气连接性检查；以及电缆托架
干涉检测。
机械标准
AP 209——复合材料与金属结构分析及相关设计（已出版）
AP 209 规定了计算机可解释的复合材料
与金属结构产品定义数据表示，例如：
形状、理想化分析形状、有限元分析
（FEA）模型、分析结果和材料属性。
设计及相关分析信息在 PDM 产品结构
中管理。
119

===== [原文第 126 页] =====

AP 214——汽车机械设计过程核心数据（已出版）
AP 214 用于交换机械几何、产品
结构、配置管理、装配体、供应商、
公差及其他信息。它包括图纸交换，
从而确保可以交换一套完整的制造
技术数据包。
AP 219——尺寸检验（开发中）
AP 219 将规定对实体零件或装配体
进行尺寸检验的管理信息需求，
包括尺寸检验的管理、规划与执行，
以及结果的分析与归档。尺寸检验
可发生在产品生命周期中任何需要
检查与设计规范符合性的阶段。
元件标准
ISO 13584 零件库与目录（PLIB）（已出版）
PLIB 支持在外部供应商与内部工程和采购零件库之间交换零件目录信息。
小结
几何只是产品中需要共享和归档的一个方面。STEP AP 还捕获组件与系统的其他数据，以改进重要航空航天信息的共享。有关 ISO 10303 各部分的更多信息见：
ISO TC 184/SC 4 STEP 与 PLIB 在线信息服务 - http://www.tc184-sc4.org/
ISO 目录 - http://www.iso.org/iso/en/CatalogueListPage.CatalogueList
ANSI 目录 - http://webstore.ansi.org/ansidocstore/default.asp/
PDES, Inc. - http://pdesinc.aticorp.org/
ProSTEP iViP 协会 - http://www.prostep.org/en/
产品生命周期支持公司（Product Lifecycle Support, Inc.）- http://www.plcsinc.org/
120

===== [原文第 127 页] =====

2.9.4 过程工厂套件
NIST 在广泛国际合作与参与下，在过程工厂（以及建筑、工程与施工（AEC））AP 的开发中发挥了领导作用。
过程工厂的主要 AP 是 AP 221、AP 227 和 AP 231。迄今主要的 AEC AP 一直是 AP225。
AP221（CD）——过程工厂功能数据及其简图表示（见 2.7.7）——该 AP 涉及工厂物件与系统的功能数据及部分物理数据。其范围包括简图（如 P&ID 和数据表）；管路、阀门、容器、仪表和部分设备的标准数据；以及数据存储库概念。
http://www.btinternet.com/~Chris.Angus/epistle/standards/ap221.html
"AP221 于 1997 年投票表决并获批成为 ISO 委员会草案。随后的开发因需要与 POSC Caesar 产品模型协调而推迟。这项协调工作由 EPISTLE 数据建模组完成，该小组由 PISTEP、POSC Caesar 和 USPI-NL 提名的专家组成。数据建模组产出了 EPISTLE 核心模型版本 3 和 ISO/CD 15926-2 作为该协调过程的中间交付物，并产出 EPISTLE 核心模型版本 4 作为最终交付物。版本 4 正作为 ISO/DIS 15926-2 发布以供国际投票，并构成 AP221 国际标准草案版本的应用参考模型的基础。AP221 的国际标准草案预计将在 2001 年底前完成并出版。它将使用 STEP 应用模块；AP221 模块化形式的草案版本已在 ISO TC184/SC4 及工作组会议（旧金山，2001 年 6 月）上展示。"
ISO 18876-1 架构概述与描述
ISO 18876-2 集成与映射方法论
AP227（IS）——工厂空间配置——（见 2.6.15）——该 AP 的重点在管路设计。它包括物理与功能特性，以及对规范和物流设计工况的引用。
AP231（CD）——主要设备的过程设计与过程规范——该 AP 的范围包括过程仿真、单元操作和主要过程设备的概念设计。（目前不活跃）
& 相关 AP：
AP212（IS）——电气技术设计与安装——IS（见 2.6.8）
AP225（IS）——使用显式形状表示的建筑元素——（AEC）（见 2.6.14）
AP228——建筑服务：供暖、通风与空调——（AEC）已撤销
AP230——建筑结构框架：钢结构——（AEC）因资源不足而撤销——（AP230：建筑结构框架：钢结构。AP230 开发的基线是 CIS——CIMsteel 集成标准，由 Eureka 130 CIMsteel 项目开发。CIS/AP230 的一个简化版本正由芬兰的 SteelBase 项目采用。）
项目/原型实现（涉及的 AP）：
• EPISTLE——欧洲过程工业 STEP 技术联络执行机构（AP221）
• POSC/Caesar——在石油和石化行业开发"类 STEP"标准
• SPI-NL——荷兰工厂信息标准（Standard for Plant Information in the NetherLands）
• pdXi——过程数据交换研究所（process data eXchange institute）（AP231）
• PlantSTEP——（NIST、Bentley、Dassault、Intergraph）（AP227）
121
===== [原文第 128 页] =====

• PIEBASE——过程工业借助数据交换标准获取商业优势的执行机构（Process Industry Executive for achieving Business Advantage using Standards for data Exchange）（AP221、AP227、AP231）
• ProcessBase——（ESPRIT）——（AP221）
• PIPPIN——PIPPIN 项目（工厂信息仓库试点实施，Pilot Implementation of Process Plant Information warehouse）是欧共体 ESPRIT IV 计划下的一个合作项目。合作伙伴包括 BP、Brown and Root、EuroSTEP、Framatome、ICI、ICS、Shell 和 Quillion。项目目标是使用 STEP（ISO 10303）标准为过程工厂工程数据建造一个符合 STEP 的数据仓库。
• PISTEP 是英国过程工业公司组成的联盟。其目标是通过在整个生命周期和供应链中改进工程信息管理来提高英国过程工业的竞争力。这正通过使用信息技术和国际标准来实现。
• Eureka CIMsteel 项目（AP230）（AEC 与过程工厂）——八个国家（奥地利、丹麦、芬兰、法国、意大利、荷兰、瑞典和英国）的 40 多个合作方
2.9.5 系统工程套件
AP233 系统工程意图
为工具之间的数据传递提供支持：
• 用于系统项目管理与系统规范和设计
• 用于系统规范和设计，使其面向市场进行优化。
• 用于系统利益相关方之间的信息交换
• 覆盖从概念到报废处置的完整系统生命周期。
• 与其他 ISO/SC4 工程学科标准互操作。
范围：系统项目管理
• PDM 能力
• 工作分解
• 组织、人员与资格
• 工作分派
• 进度计划
• 资源
• 审批
• 有效性管理
范围：系统规范与设计
• 覆盖从概念到报废处置的完整系统生命周期的系统规范与设计。
• 从利益相关方需要和业务策略推导需求与权衡优化准则（有效性度量，MOE）
• 需求与 MOE 的可追溯性及其向模型的分配
• 权衡研究
• 行为模型（对激励的响应）
• 结构模型（零件清单和接口定义/描述）
• 性能模型（所需物理参数值，如重量或平均故障间隔时间（MTBF））
122

===== [原文第 129 页] =====

• 与分析工具的接口（用于决策的所有分析视图。包括分析请求和结果交付）
• 验证与确认
• 与其他 ISO/SC4 工程学科设计工具标准的互操作性
范围：系统项目管理与系统规范和设计之间的接口
• 问题跟踪与解决
• 风险分析
• 配置管理
• 评审与文档
• 工程更改请求（ECR）
超出范围：
• 工程详细设计（即机械、电气、造船）
• 制造详细设计
• 软件设计与编码
• 分析本身（即有限元计算细节）
• 企业的一般管理
[图] 图 13——系统项目管理（图中为生命周期时间轴：系统项目管理工作（System Project Management Work）在时间上与系统规范与设计工作（System Specification and Design Work）并行；规范与设计文档和模型的生命周期跨度（Life Cycle Span）覆盖全程；主要阶段包括设计工程（Design Engineering）、项目验证（Project Verification）、制造与测试（Manufacture and Test）、初期制造（Initial Manufacture）、试销（Test Marketing）、运行（Operate）、维护（Maintenance：预防性与故障相关）、制造与维护管理（Mfg. & Maint. Mgmt），图见原文档）
规范与设计文档和模型贯穿整个生命周期。系统项目管理工作持续到项目通过需求验证并经利益相关方确认为止（可能通过试销进行）。系统规范与设计工作持续到验证的技术层面。
123

===== [原文第 130 页] =====

[图] 图 14——系统规范与设计的概念数据模型（图中节点与关系含：系统（System）可有备选方案（alternative）、部分（part of）；被需求满足（satisfied by）、分配给（allocated to）、追溯至（trace to）、选择（select）；利益相关方（Stakeholder）具有需要（Needs）；需求（Requirement）与有效性度量（Measures of Effectiveness）由利益相关方需要和业务（Business）/策略（Strategy）推导（derived from）；业务与利益相关方交互（interacts with）；系统层次结构（hierarchy）展示（exhibits）可测量特性（Measurable Characteristic），经由系统分析（System Analysis）评估（evaluated with）、验证（verified with）；所用模型（kinds of models）包括行为模型（Behavior Models）、结构模型（Structure Models）、性能量（Performance Quantities），图见原文档）
124

===== [原文第 131 页] =====

概念数据模型的描述
系统是分层的；它由更小的系统（有各种称谓：子系统、部件或零件）构成。
系统与其环境交互，并由内部是什么、外部是什么以及边界处发生什么来定义。
环境包含利益相关方，后者可以是所有者、用户、操作员、维护者、外部物理特性等。
利益相关方有系统若要在市场上取得成功就必须满足的需要。
环境既包含我们自己的业务，也包含竞争对手的业务。
需求由利益相关方需要和业务策略推导而来（见图中红线）。系统须满足这些需求，但可能存在许多可能的解决方案。
用于权衡研究的优化准则（MOE）由利益相关方需要和业务策略推导而来（见图中绿线）。
示例：笔记本电脑的 MOE 可能是电池续航长、重量轻和厚度最小，前提是这些确实是客户在市场上实际用来做出选择的参数。通过优化购买者在个人购买决策中会采用的这些权衡研究参数来优化销售。
系统建成之后具有可测量特性。我们希望这些特性与需求和 MOE 中所写的内容以及系统任何模型中所含的内容相对应。
可测量特性包括：
• 对激励的响应（行为）
• 构成系统的零件或子系统及其互连方式（结构）
• 系统层次结构所展示的性能量（含单位、数值和方差）。
分析以性能属性为参数，由各零件的特性计算整体的特性。
验证由对可测量特性的测量以及与需求中所出现数值的比较构成。它证明所建造的正是所规定的。
2.9.6 工程分析核心模型
以下信息来自《工程分析核心模型——"外行人的指南"》（见附录 A 文件 20 及 http://pdesinc.aticorp.org/eacm_plainmansguide.doc（PDES Inc. 公共网站——STEP 能力——工程分析））。
"工程分析核心模型（EACM）……定义用于工程分析信息的各系统的体系结构及其间的接口。
EACM 关注管理问题，包括：
• 工程分析数据的版本管理与配置管理；
• 工程分析数据的归档与交换；以及
• 工程分析数据与创建这些数据的过程之间的审计追踪链接。
EACM 还关注技术问题，包括：
• 工程问题定义的存储，以及求解该问题某一特定方法的细节；
125

===== [原文第 132 页] =====

• 不同学科（如结构、CFD（计算流体力学）、热）之间以及不同表示（如不同网格——结构化与非结构化、h 细化与 p 细化）之间的信息传递；以及
• 测试数据在分析中的使用。"
"EACM 有三个关键方面：
• 将工程分析信息与产品设计的所有其他相关信息一起管理……；
• 将所有工程信息与创建它的活动（无论是设计决策、分析计算还是测试）相链接……；以及
• 以任何系统可用于任何计算的形式保存关于产品属性的信息，包括随空间和时间变化的场……
这三个方面合在一起意味着 EACM 是三个不同世界之间的桥梁：
• CAD 与 PDM——管理设计过程的系统由图纸办公室登记册发展而来；
• 工作流与项目管理——关注点从一端的工作时间记录到另一端的认证过程审计；
• 前沿分析——例如从有限差分 CFD 代码向 p 细化结构代码传递信息之类的问题。"
"EACM 由提供以下能力的模块组成：
• 关于产品、其环境及其使用场景信息的数据管理（该能力通过到 PDM 模块的接口提供……）；
• 产品属性的定义——既包括产品处于特定状态时的属性，也包括产品在特定使用期间变化的属性；
• 属性信息来源的审计追踪以及属性信息质量的指示器；
• 一系列用于描述作为随位置或时间变化的场之属性的数学技术——包括相对于结构化和非结构化分析网格的描述，以及相对于产品几何所用参数空间的描述。"
最初的 EACM STEP 部分在新工作项目（NWI）"流体力学"中描述。这些部分已于 2001 年 8 月作为 AWI 在 ISO 注册。文件可在以下地址查阅：
http://www.nist.gov/sc4/nwi_pwi/nwi/step/fluid_dyn/doc
该新工作项目定义流体力学数据共享、交换与存储的标准。范围内的信息将包括来自三类来源的数字流场数据、表面数据和积分数据：(1) 分析与计算，(2) 地面试验（如风洞试验），以及 (3) 飞行试验。第一版将聚焦于分析与计算相关的数据，由以下四个部分组成（见 2.8.17）：
• 10303-237，应用协议：计算流体力学
• 10303-110，集成应用资源：计算流体力学数据
• 10303-52，集成资源：基于网格的拓扑
• 10303-53，集成资源：数值分析
EACM 套件是对已为国际标准的 AP209 的补充与扩展（见 2.6.5）
126

===== [原文第 133 页] =====

2.9.7 产品生命周期支持（PLCS）
2.10 概述
产品生命周期支持（PLCS）是一项 ISO STEP 标准（ISO 10303-239），它能够创建并持续管理一套有保证的产品与支持信息（Product and Support Information，APSI），用于在复杂产品的整个生命周期中规定和控制所需的支持活动。
ISO 10303-239 作为 ISO STEP 系列标准的一部分，提供了一个面向特定应用但灵活的信息模型。行业和组织可以通过参考数据库（RDL）对该信息模型进行定制。RDL 的作用是补全 PLCS 模型在工业界部署所需的语义。
ISO 10303-239（PLCS）的优点在于其集成视图。但这也意味着它有一个庞大而通用的信息模型，其范围超出了大多数业务过程的需要或大多数 IT 应用能够管理的程度。这一问题通过定义"数据交换集（Data EXchange Set，DEX）"来解决。
2.11 数据交换集（DEX）
DEX 是将 ISO 10303-239（PLCS）信息模型划分为适合特定业务过程的各部分的一种方式。DEX 提供 PLCS 信息模型的一个子集及使用指南。DEX 可用于订立合同约定或设定一致性，但 AP239 的实现并不必须使用 DEX。
ISO 10303-239（PLCS）已作为 ISO 标准出版。各 DEX 起初通过将 ISO 10303-239（PLCS）的子集及相关使用指南材料作为 OASIS 标准出版来实现标准化。一旦它们得到广泛使用，就会被纳入为 ISO 10303-239 的一致性类。
2.12 DEX 的内容
每个 DEX 由以下部分组成：
• 引言；
• 业务过程；
• DEX 所支持业务过程的描述；
• 在所支持的 AP239 活动模型中对该过程的标识；
• 模型的使用指南；
• DEX 特定的参考数据；
• DEX 所支持的信息模型子集；
• EXPRESS 信息模型；
• XML 模式（由 EXPRESS 导出）；
PLCS 模型中有若干部分是许多 DEX 共有的（如日期和时间）。与其让每个 DEX 重复这些部分的使用指南，不如将它们打包成称为"能力（Capabilities）"的章节，在不同 DEX 之间重用。
127

===== [原文第 134 页] =====

2.13 当前 DEX 集
D001——用于支持的产品分解
交换从 PDM 系统导出的零件装配结构与用于管理支持的 LSI/LCN 结构之间的关系，以及到相关文档的链接
D002——与产品结构相关的故障
以可用于识别所需诊断与维护任务的形式交换故障分析程序的输出，并提供连贯的故障报告
D003——任务集
交换一组任务描述，以支持工作计划，或用于多个支持方案的定义。
D004——工作包定义
针对特定支持机会的工作包交换与协商，包括所需任务、地点、日期、产品和资源的清单。
D005——维护计划
用于定义和传达长期维持产品所需工作的交换，包括任何后勤支持分析的结果。
D007——运行反馈
交换对实际产品观测到的配置、位置、状态或属性，并传达工作请求以解决由其使用反馈引起的问题
D008——作为个体的产品
交换并整理制造和序列化零件信息及其与所来源产品装配结构的关系。
D009——工作包报告
支持针对工作包定义报告工作完成情况的交换。
D010——系统需求
交换与系统相关的需求信息。
2.14 PLCS Inc 的背景
PLCS Inc（产品生命周期支持）是为开发一项 ISO 标准（ISO 10303-239）而设立的国际联盟。联盟成员包括：美国国防部、英国国防部、芬兰国防军、挪威国防部、FMV（瑞典国防部）、DNV、波音、BAE SYSTEMS、罗尔斯·罗伊斯（Rolls Royce）、洛克希德·马丁（Lockheed Martin）、SAAB、Hagglunds Vehicles、BAAN、LSC、PTC、Aerosystems International 和 Pennant。Eurostep Limited 为该联盟提供技术领导和项目管理。
2.15 PLCS OASIS 技术小组委员会
在将 ISO 10303-239 交付为国际标准草案后，联盟解散。PLCS 的后续开发由 OASIS 产品生命周期支持（PLCS）技术委员会协调。
2.16 赞助方
该网站的创建是 Eurostep 与英国国防部产品数据标准团队共同努力的成果。（见 http://www.plcs-resources.org/）
128

===== [原文第 135 页] =====

产品生命周期支持（PLCS）倡议
[图] 图 15——产品生命周期支持（图中为 PLCS 倡议全生命周期示意图：从范围（Scope of）出发，含标准与商用产品结构（Standard/Commercial Product Structure）、产品表示（Product Representations）、产品性能（Product Performance）、支持性能（Support Performance）、故障分析（Failure Analysis）、维护分析（Maintenance Analysis）、衍生数据（Derived Data）、一次性数据（Disposable Data）、任务资源数据（Task Resource Data）、支持与运行反馈（Support and Operational Feedback）、数据交换事务（Transactions）、变更指令（Change Directives）、抽取与反馈（Extract & Feed back）、计划（Schedule）、查询（Query）、维护/报废（Maintain/Dispose）、响应（Respond）、使用（Use）等环节，图见原文档）
2.16.1 funSTEP
面对工业界的问题
funStep 兴趣组（Interest Group）的目标是软件解决方案之间的互操作性，无论这些方案是在公司内部和/或不同公司中的哪个环节使用。
工业界的主要目标之一是保障在信息技术、培训和数据管理方面的投资，使计算机辅助设计、电子商务及其他相关技术方面的投资获得更大收益。
funStep-IG 将软件供应商、制造商、零售商和技术开发者汇聚于同一论坛，以推动采用共同的互操作性标准。
目标
• 传播知识并促进产品数据标准在家具行业内的使用。
• 管理 funStep 标准的演进。
• 协调各工作组。
• 影响软件实现。
• 推动标准化机构采纳成果。
组织概况
• 非营利组织。
• 不专门从事软件开发。
• 基于工业需求。自下而上的方法。面向早期实现。
129
===== [原文第 136 页] =====

• 会员面向全世界的软件供应商、工业界、零售商及其他家具相关组织开放。
• 开放与其他工作组和标准化机构的合作。
funSTEP AP
目标
funStep-AP 项目的主要目标是加速家具行业产品数据交换部门应用协议的正式标准化过程，并规划为开发适应新兴标准的可互操作软件产品所需的实施工作。目标用户是对家具行业（其次是对 AEC 领域）有兴趣的软件供应商。第二步的目标是使用计算机辅助设计系统进行家具设计、或至少使用产品编目软件的家具制造商和零售商。ECOM-IS 计划下的 funStep-AP 项目将承担领导工业团队为官方标准化倡议生成具体贡献的职责。对 CEN/ISSS 和欧洲标准化机构的特殊贡献将有助于在与本项目目标密切相关的国际标准化倡议（如 ISO TC184/SC4 内的倡议）面前形成统一的欧洲立场。项目计划为期 15 个月，因为标准化过程需要 3 至 5 年。
funStep-AP 项目的主要目标是：
• 从工业角度为产品数据交换标准化过程生成具体贡献。
• 在工业部门内传播成果。
• 规划并向软件供应商的实施迈出最初几步
由于预算有限，软件实施、测试案例开发与圆桌测试组织的具体任务将在未来项目中安排，并预期软件供应商的参与会增加。funStep-AP 开发项目将与 CEN/ISSS 研讨会"家具中的数据交换"（Data Exchange in Furniture）并行开展，并将协调相当数量的最终用户、软件实施者和产品数据技术专家，以确保对 CEN/ISSS 贡献的质量。
项目
funStep-AP 开发项目应：
• 开发支持家具行业数据交换的数据模型；
• 以工业需求为研讨会讨论做出贡献；
• 采纳 CEN/ISSS 研讨会建议；
• 规划所提议标准的软件实施，并从工业实施的角度提出建议；
• 开发用于圆桌测试和互操作性测试的网站。
有关 funSTEP 概念与架构的更多信息，请访问以下网站：
http://www.funstep.org/funStep.htm
130

===== [原文第 137 页] =====

3 其他产品数据交换规范与标准
还存在其他"事实上的"、国家的、国际的产品数据交换（PDE）标准，并已得到广泛实现。其中许多最初是为解决二维制图而开发的（如 IGES、SET、VDA、DXF、DWG）。其他如 EDIF、IPC 和 Gerber 则是为解决电气/电子设计过程不同方面（如原理图、网表、照相底图等）的"点"式解决方案而开发的。
在某些情况下这些 PDE 解决方案确实是合适的。在另一些情况下，也许直接翻译最为合适。大多数主要供应商提供多种 PDE 解决方案/工具，有些还提供 PDE 翻译服务。文中引用了若干网站，供进一步讨论其他 PDE 格式的使用。
本节识别了大多数"流行的"PDE 规范和标准，并提供供应商 STEP 及其他 PDE 能力的表格。还讨论了部分主要 CAD/CAM 系统的直接转换器、翻译服务中心、STEP 工具和实体建模内核。
其他 PDE 标准：
IGES——初始图形交换规范（Initial Graphics Exchange Specification）——ANSI 标准（最新版本 5.3——1997）——最初（ANSI Y14.26M-1981）处理二维和三维图形数据，后来增加了实体模型数据（CSG 与 B-Rep）；管路、制图和电气子集/应用协议现在也已存在。（实际上，每个 CAD/CAM 供应商都为其系统配备了 IGES 转换器。）
SLC——快速原型——光固化立体造型（Stereolithography）——基于三维轮廓的数据格式
STL——（3D Systems, Inc. 的光固化立体造型接口规范（SIS）——公共领域）——三维矢量化/三角化数据——广泛使用的"事实上的"行业标准。
DXF——（AutoDesk/AutoCAD 专有——公共领域）——广泛使用的"事实上的"行业标准。
DWG——（AutoDesk/AutoCAD 专有——公共领域）——广泛使用的"事实上的"行业标准。
ACIS（.sat）——（Spatial Technologies 专有——公共领域）——由 Spatial Technology, Inc. 开发并销售的实体建模系统——ACIS 是众多商用 CAD 系统（如 AutoCAD、Mechanical Desktop、CADKEY、IronCAD 等）的实体建模内核。"它支持三维曲面和实体，基于 NURBS 和 B-rep 实体建模。"
ParaSolid（.xmt、.x_t、eXT）——（UGSolutions——专有）——由 Unigraphic Solutions 开发并销售的实体建模系统——Parasolid 是众多商用 CAD 系统（如 Unigraphics、SolidEdge、SolidWorks 等）的实体建模内核。"它支持三维曲面和实体，基于 NURBS 和 B-rep 实体建模技术。"
VDA——Verband der Deutsche Automobilindustrie（德国汽车工业协会）——德国 DIN 标准
VDA-IS（1.0）——"IGES 规范——IGES 的一个子集（主要用于图纸交换），用于德国汽车工业（DIN 66 301）——"交换二维基本 CAD 几何与尺寸的标准。""
VDA-FS（2.0）——VDA/Flachen Schnittstelle——"在不同 CAD 系统之间交换曲面数据的中性格式。由 VDA 在德国开发。"（包括/涉及裁剪曲面）
SET——Standard d'Exchange et de Transfert——法国 AFNOR 标准（Z68-300）——最初（1985 年）——内容与 IGES 非常相似，但文件结构不同且更高效。已增加对有限元建模（FEM）、数字控制（NC）和实体
131

===== [原文第 138 页] =====

建模（CSG、高级 B-Rep 和平面片（多面体）B-Rep）的覆盖——由 Aerospatiale 开发。由 GOSET 维护。
JEDMICS——美国国防部用于归档技术数据包的存储库——这些数据包主要以 CCITT Group 4 栅格格式存储，但 JEDMICS 几乎能够存储任何格式。
以下网站有关于 IGES/SET/VDA 与 STEP 的有用讨论：http://www.theorem.co.uk/docs/standard.htm（上文若干描述即取自该处）和 http://www.ukceb.org/step/pages/stpgolb1.htm
通用汽车（GM）STEP 测试中心关于曲面与实体模型对 STEP AP203 与 IGES 进行比较的一份报告可在 PDES, Inc. 公共档案中查阅，网址 @ http://pdesinc.aticorp.org/whatsnew/archives/step_overview.html
电气/电子产品数据交换标准：
EDIF——ANSI/EIA（及 IEC）标准（版本 2 0 0（ANSI/EIA 548:1988）、3 0 0（ANSI/EIA 548:1993 与 IEC 61695-1:1995）和 4 0 0（IEC 61695-2:2000）已有众多 ECAD 实现（主要是 EDIF 2 0 0））——包括原理图和网表数据
IPC D35x（IEC 61182-1:1994）——电气/电子连接性的 ANSI（及 IEC）标准
栅格 CCITT Group 4——栅格数据的国际标准
Gerber（ANSI RS-274 X 与 D）——广泛使用的行业"事实上的"照相底图标准
VHDL（IEC 61691 系列）——ANSI/IEEE——电气/电子电路的功能行为建模语言标准
既有国家标准和国际标准，也有事实上的标准和行业标准。它们的数据覆盖面和接受程度各不相同。通常，在电气/电子领域，电子设计交换格式（EDIF）一直用于原理图和网表；电子电路互连与封装协会（Institute for interconnecting and Packaging electronic Circuits，IPC）的格式一直用于电路板布局和连接；初始图形交换规范（IGES）一直用于电路板的机械结构；Gerber 照相底图格式一直用于照相布局。EDIF、IPC 和 IGES 是美国国家标准协会（ANSI）标准；Gerber 是事实上的行业"标准"。这些各自为电气/电子产品数据交换提供"点"式解决方案（即原理图到原理图、布局到布局、机械到机械……）。它们没有为产品的整个生命周期提供集成化的方法。多年来，人们一直试图协调电气/电子产品数据交换标准，但收效甚微。
AP210 涉及电子装配体及其互连和封装的设计。其范围包括"过程中"设计和"发布"设计的"按需求"（as-required）、"按设计"（as-designed）和"按使用"（as-used）产品信息。AP210 产品数据可以在供应基础的多个层级之间以及在设计、分析与制造之间共享。AP210 提供单一数据模型，允许对三维元件几何、二维裸板版图、抽象行为模型和电气网络连接进行描述和相互关联（即制造印制电路装配（PCA）所需的大部分信息）。
132

===== [原文第 139 页] =====

4 商业产品与服务
4.1 CAD/CAM/CAE 供应商的 STEP 能力
下表汇总了大多数主要 CAD/CAM/CAE 供应商商业化可用的 STEP 转换器，并对其部分近期实施计划作了评注。这些供应商各自都有某种程度的 STEP AP203 和"AP214"转换器。本表根据供应商的调查反馈和 CAx 实施者论坛的演示汇编而成。该表代表了当前时点商业化可用 STEP 转换器状况的"快照"。所有这些供应商还拥有其他转换器（如直接转换器、IGES、DXF 等）。
133

===== [原文第 140 页] =====

表 11——具备 STEP 能力的 CAD 供应商
STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
（译注：原表为按"供应商 × PDM/实体/开放壳/线框/有界曲面/平面片"六列展开的能力矩阵，OCR 提取后单元格与列的对应关系部分丢失。以下按供应商逐条列出原文各格所含条目及其出现的列数，条目本身逐格翻译。）
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Alias/StudioTools | 203 E1 导入、203 E1 导出、214 导入、214 导出、203 E2 导入@Q405、203 E2 导出@Q405（各 5 列） |
| Alias/ImageStudio | 203 E2 导入@Q405（5 列）；203 E1 导入（5 列）；214 导入（5 列） |
| Alias/Maya | 203 E2 导入@Q405（5 列）；203 E1 导入、203 E1 导出（各 4 列） |
| Autodesk/AutoCAD | 214 导入、214 导出（各 4 列） |
| Autodesk/Inventor | 203 E1 导入、203 E1 导出（各 4 列） |
| Autodesk/Mechanical Desktop | 214 导入、214 导出（各 4 列） |
134

===== [原文第 141 页] =====

STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Bentley/MicroStation | 214 导入、214 导出（各 5 列）；203 E1 导入、203 E1 导出（各 4 列） |
| CADKEY | 214 导入、214 导出（各 4 列）；203 E1 导入、203 E1 导出（各 5 列） |
| CoCreate | 214 导入、214 导出、203 E1 导入、203 E1 导出（各 5 列） |
| Dassault/CATIA V4 | 214 导入、214 导出（各 5 列）；203 E1 导入、203 E1 导出（各 3 列；其余列的格中 203 E1 与 214 条目在原文中交错排列，分布见原文档） |
| Dassault/CATIA V5 | 203 E2 导入、203 E2 导出、214 导入、214 导出（各列分布交错，见原文档）；203 E1 导入、203 E1 导出（各 4 列） |
| ITI TranscenData/CADfix | 214 导入、214 导出（各 4 列）；203 E2 导入@Q405（4 列） |
| ITI TranscenData/CADIQ | 203 E1 导入（4 列）；214 导入（4 列） |
135

===== [原文第 142 页] =====

STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Kubotek/KeyCreator | 203 E1 导入、203 E1 导出（各 4 列）；214 导入、214 导出（各 5 列）；203 E2 导入（4 列） |
| Kubotek/REALyze | 203 E1 导入、203 E1 导出（各 4 列）；214 导入、214 导出（各 5 列）；203 E2 导入（4 列） |
| Kuboteck/Spectrum | 203 E1 导入、203 E1 导出（各 4 列）；214 导入、214 导出（各 5 列）；203 E2 导入（4 列） |
| Navy LEAPS | 203 E1 导入、203 E1 导出（各 2 列，标注"计划中"） |
| LKSoft/IDA-STEP Center | 203 E1 导入、203 E1 导出、214 导入、214 导出、203 E2 导入、203 E2 导出（各 6 列，含 PDM 列） |
| LKSoft/IDA-STEP Viewer | 203 E1 导入、203 E2 导入（各 6 列，含 PDM 列） |
| McNeal Schwendler: Patran | 203 E1 导出、214 导入、214 导出（各 6 列，含 PDM 列） |
136

===== [原文第 143 页] =====

STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Open Cascade/Open Cascade 5.2 | 203 E1 导入、203 E1 导出、214 导入、214 导出（各 5 列）；203 E2 导入@Q206、203 E2 导出@Q206（各 5 列） |
| Theorem/CADverter CADDS | 203 E1 导入、203 E1 导出（各 6 列，含 PDM 列）；203 E2 导入、203 E2 导出、214 导入、214 导出（各 5 列） |
| Theorem/CADverter CATIA4 | 203 E2 导入、203 E2 导出、214 导入、214 导出、209 导入、209 导出（各 6 列，含 PDM 列） |
| Theorem/CADverter JT | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出（各 6 列，含 PDM 列） |
| Theorem/CADverter I-DEAS | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出（各 6 列，含 PDM 列）；214 导入、214 导出（各 5 列） |
137
===== [原文第 144 页] =====

STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Theorem/CADverter Parasolid | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出（各 5 列，部分列在原文中交错）；214 导入、214 导出（各 4 列） |
| Theorem/CADverter SC03 | 203 E1 导入、203 E1 导出（各 6 列，含 PDM 列）；203 E2 导入、203 E2 导出（各 5 列）；214 导入、214 导出（各 1 列） |
| Theorem/CADverter Unigraphics NX | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出、214 导入、214 导出（各 6 列，含 PDM 列） |
| Theorem/ExtReSTEP | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出（各 1 列） |
| Theorem/PDMAXS | 214 导入、214 导出、209 导入、209 导出（各 1 列） |
| Theorem/CADviewer | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出、214 导入、214 导出（各 5 列） |
138

===== [原文第 145 页] =====

STEP 应用协议（AP）：203 第 1 版、203 第 2 版和 214
AP203 第 1 版：配置控制设计
AP203 第 2 版：配置控制的机械零件与装配体三维设计
AP214：汽车机械设计过程核心数据
几何
各列依次为：供应商 ｜ PDM ｜ 实体 ｜ 开放壳 ｜ 线框 ｜ 有界曲面 ｜ 平面片
| 供应商 | 各格所列 STEP 能力 |
|---|---|
| Theorem/DXN | 203 E1 导入、203 E1 导出、203 E2 导入、203 E2 导出、214 导入、214 导出（各 6 列，含 PDM 列） |
| T-Systems/CATIA | 203 E1 导入、203 E2 导入、214 导入（各 5 列，另各有 1 列单独列出）；214 导出（4 列） |
| UGS PLM Solutions/i-deas 12 | 203 E1 导入、203 E1 导出（各 4 列，含 PDM 列 1 列）；214 导入、214 导出（各 4 列）；203 E2 导入@Q405、203 E2 导出@Q405（各 4 列） |
| UGS PLM Solutions/NX | 203 E1 导入、203 E1 导出（各 5 列，另各有 1 列单独列出）；214 导入、214 导出（各 5 列） |
139

===== [原文第 146 页] =====

表 12——具备其他 STEP 能力的供应商
| 供应商 | AP 支持 | 能力 |
|---|---|---|
| Dassault/CATIA V4 | AP227 | 导入与导出转换器 |
| LSC Group LOCAM | AP224、AP240 | 基于 PC 的系统，能够使用按 ISO 10303（STEP）AP224 定义的数据对机械备件的制造进行自动分析、估算和规划 |
| LKSoftWare | AP210、AP203、AP212、AP214、STEP API | IDA-STEP Electronics 是 IDA-STEP 产品线中的一个主要分支，处理印制电路板（PCB）和印制电路装配（PCA）周边工业数据的各个方面。IDA-STEP Electronics 提供 PCB 与 PCA 查看能力，以二维和三维显示设计视图与使用视图，并便于列出元件、网络、层、连接性等。对多种不同格式的导入与导出使 IDA-STEP Electronics 成为不同工具之间的理想桥梁或集成平台。此外，使用 IDA-STEP Electronics 可将 AP210 数据与电气和机械（ECAD/MCAD）数据集成。JSDAI™ 是一个应用编程接口（API），用于读取、写入和在运行时操纵由基于 EXPRESS 的数据模型定义的面向对象数据。特性：• 完全符合 STEP 标准（ISO 10303-11、21、22、27、28、35）• 支持 4 个不同 API 级别，以可选地支持不同种类的实现 • EXPRESS 模式编译 • 包含几乎全部 STEP 和 PLIB 标准 EXPRESS 模式的库 • 用于显示 STEP 几何的三维查看模块 • 用于开发图形化最终用户应用的 STEP-Book 框架 • 完全基于 Java™，因而平台无关 • 使用 STEP-File 或 STEP-XML 导入和导出持久数据 • 以及更多（访问 www.jsdai.net 获取更多信息）IDA-STEP 是一个用于 PDM（产品数据管理）和 CAD 数据的软件产品家族，完全基于国际性、供应商中立的 STEP 标准（ISO 10303）。这确保你在 IDA-STEP 中处理的每一个数据细节都可以随时导出为 STEP 文件。你可以用这些文件把数据迁移到另一个 PDM 系统或用于归档。STEP 文件非常适合长期归档，例如航空航天业的要求。IDA-STEP 按以下 STEP 应用协议处理数据：- AP203：配置控制设计 - AP212：电气技术设计与安装 - AP214：汽车机械设计过程核心数据 - PDM 模式（若干 STEP AP 的统一子集） |
| McNeal Schwendler: Patran | AP203、AP209 | Patran 是领先的 CAE 仿真前后处理器。该程序先进的建模与曲面工具允许你从零开始创建有限元模型。你还可以利用 Patran 先进的 CAD 访问工具直接在现有 CAD 模型上工作。借助直接访问，Patran 导入模型几何时不做修改。不发生任何转换，因此你的 CAD 几何保持原样。几何导入后，你可以使用 Patran 定义载荷、边界（接下页） |

140

===== [原文第 147 页] =====

（接上页）条件与材料属性。
| 供应商 | AP 支持 | 能力 |
|---|---|---|
| STEP Tools, Inc. | AP 201、202、203、209、214e2、215、216、218、224e2、225、227、232、238 | ST-Developer 项目许可证：一个平台（Windows、Linux、MacOS、Solaris 等）上的全部工具与库，席位数量按团队需要（额外平台可选）。销售用 ST-Developer 编程库构建的产品的无限许可。ST-ACIS v6.0 / ST-Parasolid v11.0——软件开发库：用于读取、写入、创建、搜索和操纵任何 STEP 数据的基础 C、C++ 和 Java 库。面向 AP 201、202、203、209、214e2、215、216、218、224e2、225、227、232、238、CIMsteel CIS/2 和 IFC 的定制类库。ST-Viewer v3.1：ST-ACIS 内核接口库（可选）；ST-Parasolid 内核接口库（可选）。数据查看与验证工具：ST-Viewer 几何与产品显示，带 OLE/COM 可编程接口（Windows）；STEP Part 21 文件浏览器；STEP 文件清理器；AP-203 定制数据检查器；AP-209 定制数据检查器；AP-214 定制数据检查器；通用基于 EXPRESS 的数据检查器；众多 STEP AP 的样例数据集；IGES 与 DXF 数据访问工具。EXPRESS 模式工具：带检查、数据字典和短式到长式转换的 EXPRESS 编译器；到 C++、Java 和 HTML 的 EXPRESS 生成器，以及类定制工具 |
| Surfware, Inc. | 无 STEP 转换器；有 SurfCAM 转换器、ACIS 转换器；可使用 ACIS/STEP 转换器导入 STEP AP203/AP214 文件 | SURFCAM™ CAD/CAM 系统让你凭借经验进行加工，并为 2、3、4 和 5 轴铣床、车床、线切割 EDM、激光等离子和水射流机床的 NC 编程提供前沿技术。 |
| SCRA | AP224、AP240；（Pro/E）STEPTrans；STEPValidator（ICAD）；STEPPlan（ICAD） | STEPTrans 将各种形式的现有技术数据转换为完全符合 STEP AP224 的数字格式。STEPTrans 还提供 AP203 格式文件和 IGES 文件作为输出。STEP Validator 是一个独立的 PC 应用，在三维查看器中高亮显示 STEP 特征。该应用包含记录错误的验证/偏差功能。STEPPlan 使用基于特征的 CAPP 技术在独特的数据融合环境中快速生成工艺计划。 |
141

===== [原文第 148 页] =====

| 供应商 | AP 支持 | 能力 |
|---|---|---|
| Industrial Planning Technology | AP227 | Industrial Planning Technology Inc 已开发多个导入 AP 227 的工具：(1) SmartPlanPiping[tm]——面向船厂的制造与安装规划工具 (2) SmartPipeShop[tm]——管子车间管理工具 (3) SmartRoutePiping[tm]——管路半自动三维布管器（导入和导出 AP 227）。Industrial Planning Technology 还在为 ShipConstructor CAD 软件包开发 AP 227 导入/导出转换器。 |
商业化可用的"STEP"转换器几乎只有 AP203 以及实质上"等价"的 AP214 cc1 和 cc2 转换器。换言之，已实现的是几何（线框、曲面和高级 B-Rep 实体）以及配置管理数据的一个子集。还有一些其他商业化可用的 STEP 转换器（AP202——Pro/E，AP207——CATIA，AP209——MSC，AP210——Mentorgraphics BoardStation（由 ITI 实现），AP224——SCRA）。SCRA 计划有一个工艺规划系统（STEPPlan），可读入 AP224 和 AP203 文件；若干 CAE 供应商已表示打算实现 AP210。（LKSoft 已有面向 Eagle 的 AP210 实现，并正计划为 Zuken-Redac 的 Freedom 系统（一套三维 ECAD 系统）开发 AP210 转换器。）其他仍处于与供应商的"规划"或谈判阶段。供应商需要外部资金或来自主要用户的商业理由才会实现 STEP AP。
其他 STEP AP 还有众多原型实现，例如：
• SCRA 的原型 AP210 数据转换与验证环境（DCVE）和基于 AP220 的生成式装配工艺规划器（GAPP）也已存在。（见 2.9.4 和附录 A 文件 11。）
• ISE 面向若干造船结构设计系统的选定一致性类的原型 AP216 与 AP218 实现（即）：
a) ISDP/Intelliship（Intergraph）
b) CATIA（Dassault Systems）（转换器由 STEP Tools, Inc. 提供）
c) FORAN（Sener, Ingenieria Sistemes, S.A.）
d) TRIBON（Aveva）（转换器由 Atlantec Enterprise Solutions 提供）
e) LEAPS（转换器由 Product Data Services 提供）
f) Safe Hull（ABS）
• ISE 面向若干造船结构设计系统的选定一致性类的原型 AP215 实现（即）：
a) ISDP/Intelliship（Intergraph）
b) FORAN（Sener, Ingenieria Sistemes, S.A.）
c) TRIBON（Aveva）（转换器由 Atlantec Enterprise Solutions 提供）
d) LEAPS（转换器由 Product Data Services 提供）
• ISE 面向造船管路与 HVAC 应用的一致性类 1、2、4、7 和 9 的原型 AP227（第 2 版）实现，包括：
a) ISDP/Intelliship（Intergraph）
b) CATIA（Dassault Systems）（转换器由 Atlantec Enterprise Solutions 提供）
c) FORAN（Sener, Ingenieria Sistemes, S.A.）
d) TRIBON（Aveva）（转换器由 Atlantec Enterprise Solutions 提供）
e) Simsmart（XML Part 28 实现）
f) Electric Boat（从 CATIA 输入到 PIPESTRESS 2000）
• ISE 原型 AP209 实现，经由 Electric Boat 的 COMMANDS 系统向各种工程分析程序提供数据
142

===== [原文第 149 页] =====

• ISE 原型 AP212 实现，经由 Knowledge Manager（KSSI）
若干主要航空航天公司正在自行开展实现，作为原型、概念验证乃至生产实现，以备未来需要该能力，或向其供应链成员提供和/或接收 STEP 格式数据。在 PDM 和技术数据打包领域（即 PDM 模式和 AP232）尤其如此：波音将要求其供应商以 AP232 cc 4 和 6 格式交换数据，洛克希德·马丁要求符合 AP232 cc 1、2 和 3。BAe Systems 已将 PDM 模式投入生产使用，诺斯罗普·格鲁曼已针对 AP232 的选定一致性类开发了原型 AP232/Metaphase 接口。
4.2 直接转换器、服务与工具
4.2.1 直接转换器
应当指出，许多供应商和第三方软件开发公司已为常用于数据交换的 CAD 系统开发了直接转换器。下面列举一些示例并给出相关网站。（自本手册首次出版以来，该清单已有扩充。）
• Cimsoftek——支持 MCAD 中使用的多种数据格式——http://www.cimsoftek.com
• Compunix——涉及 CATIA、UG 和 Pro/E 的众多组合——http://www.compunix-usa.com/products/products.htm
• Geometric Software Solutions, Co Ltd——（与 Spatial/Dassault 合作）——CAD/CAM/CAE/PDM 系统的特征识别与数据交换——http://www.geometricsoftware.com
• PTC——面向 CATIA®、PDGS、CADAM® 的直接几何转换器——http://www.ptc.com/products/proe/foundation/interfaces.htm
• Theorem Solutions——CADDS、CATIA、SolidEdge、SolidWorks、Unigraphics、Mechanical Desktop、Pro/Engineer 等的组合。http://www.theorem.co.uk/docs/prodov.htm
• （查阅方式：在 CADverter 中选择所列 CAD 系统）
• UGSolutions——CATIA/UG、PDGS/UG、CADD4X/5 转 UG http://support.ugs.com/services/data_exchange.html
• Spatial（Dassault Systèmes S.A 旗下公司）——CATIA v4、Pro/E、Parasolid、ACIS——http://www.spatial.com/products/interop/Components/interop_spec/?LV3=Y
• Translation Technologies, Inc.——CAD 数据转换与交换的在线服务，包括基于 Web 的解决方案——http://www.translationtech.com
4.2.2 翻译服务：
为满足产品数据交换的需要（通常针对中小型企业（SME）），STEP 界的一些主要参与者已经建立了翻译服务。访问所列网站可获得这些翻译服务的更多信息。（自本手册首次出版以来，该清单也有扩充。其中许多公司提供在线和基于 Web 的按需服务。）
• Cimsoftek——支持 MCAD 中使用的多种数据格式（按次付费或购买）——http://www.cimsoftek.com
143

===== [原文第 150 页] =====

• Geometric Software Solutions, Co Ltd——（与 Spatial/Dassault 合作）——CAD/CAM/CAE/PDM 系统的特征识别与数据交换——http://www.geometricsoftware.com
• ITI Data Exchange (DEX) Center
• (http://www.iti-oh.com/pdi/dexcenter/index.htm)
• STEP Tools, Inc. 翻译服务 (http://www.steptools.com/strepo/translate.cgi)
• Theorem Solutions——同时使用直接转换器与基于 STEP（AP203 或 AP214）转换器的数据交换翻译服务 (http://www.theorem.co.uk/docs/bureau.htm)
• UGSolutions——同时使用直接转换器与基于标准（STEP AP203/214、特色 IGES 和 DXF）转换器的数据交换翻译服务 (http://support.ugs.com/services/data_exchange.html)
• PlanetCAD（前身为 Spatial Technology Inc. 的一个部门）——使用 Theorem Solutions 公司 CADverter 的数据交换翻译服务 http://www.planetcad.com/PROD/entsolcadvert.html
• PDES, Inc. 验证系统（仅限成员）——对众多 CAD 系统中的模型"测试"/验证商业化可用的 STEP（AP203 和 AP214）转换器。（目前 PDES, Inc. 验证实验室中有 7 套 CAD 系统。）
• Translation Technologies, Inc.——CAD 数据转换与交换的在线服务，包括基于 Web 的解决方案——http://www.translationtech.com
4.2.3 实体建模器
（产品详情见各供应商网站。）
• Spatial Technology, Inc.——ACIS——用作众多 CAD/CAM 系统的实体建模内核，包括 AutoCAD、Mechanical Desktop、Design Studio 等。
  o http://www.spatial.com/
• UGSolutions——Parasolid——用作众多 CAD/CAM 系统的实体建模内核，包括 Unigraphics、Solid Edge、SolidWorks 等。
  o http://www.ugs.com/index.shtml
• Dassault——CATIA 使用自有专有实体建模内核。
  o http://www.3ds.com/home
• PTC——Pro/ENGINEER 使用自有专有实体建模内核。
  o http://www.ptc.com/
• UGS——I-DEAS 使用自有专有实体建模内核。
  o http://www.ugs.com/products/nx/ideas/
评注：理论上，如果用户使用的 CAD 系统带有 ACIS 或 Parasolid 内核，该用户就可以生成或读取 .sat（ACIS）或 .xmt、x_t 或 eXT（Parasolid）文件。然后用户可以视情况使用 ACIS/STEP 或 Parasolid/STEP 转换器来生成或读取 STEP AP203（或 AP214）文件。这在理论上解决了基于 ACIS 和 Parasolid 的系统的 STEP AP203/AP214 高级 B-Rep 转换问题。
4.2.4 STEP 工具供应商
在 STEP 标准和 STEP 转换器的开发过程中，一些公司开发了便利开发的工具。STEP 界最著名的如下：
144

===== [原文第 151 页] =====

• EPM——EXPRESS Data Manager，用于应用开发与集成的工具套件（含 EDMmodelConverter，它"使用 EXPRESS-X 将数据从一个 EXPRESS 模式转换为另一个"）(http://www.epmtech.jotne.com/products/index.html)
• ITI——（PDE/Lib、IGES/Works、CAD/IQ、CADfix）（已从 ITI PDI 更名为 TranscenData（全球互操作性解决方案））http://www.transcendata.com
• "NIST"
  a) EXPRESS Engine（原 EXPRESSO（EXPRESS 语言环境））（"免费软件"）(http://exp-engine.sourceforge.net/)
• PDTec——ECCO Toolkit（EXPRESS 编译器）（"提供……构建块以及……实施产品数据技术的软件开发环境"——(http://www.pdtec.de/)
• STEP Tools, Inc.——ST-Developer（用于构建和维护 STEP 应用）——(http://www.steptools.com/products/)
• ISE 项目——网站由 NSRP 综合造船环境（ISE）项目开发，提供公开免费的中介与翻译软件——(www.isetools.org)
  o JEN-X——将文档从 EXPRESS 转换为 XML（在 Sourceforge.net 上以开源形式提供）
  o P21 到 P28 转换器——在 STEP 与 XML 表示之间转换文件
  o 中介器（Mediators）——在各种 STEP 格式之间翻译数据的工具
在帮助用户的"工具"类别中同样值得注意的是"故障排查"工具，如 TranscenData 的 CAD/IQ，以及内置于 Theorem Solutions、CATIA、Unigraphics、Pro/ENGINEER 等转换器中的几何"修复器"。
5 试点与原型
当前，健壮的商业化 STEP 转换器包括 AP203（cc 1、2、4 和 6）与 AP214（cc 1 和 2）。这些转换器已通过 PDES, Inc. 的 STEPnet、ProSTEP 的拉力赛（rally）以及如今的 PDES, Inc./ProSTEP 联合 CAx 实施者论坛等论坛中相当广泛的测试得到了验证。早期的精度和互操作性问题已基本消除，转换器质量良好。
除上述少数例外，其他 STEP AP 的商业化实现进展相当缓慢。但这并不意味着其他 STEP AP 没有在被测试。事实上，世界各地已有并正有大量的试点、原型和验证活动，表明各种应用领域的 STEP AP 能够并确实满足这些应用协议范围中所规定的需求。
这些活动及其展示的成功表明，世界各地、尤其是 CAD/CAM 用户社区，对 STEP 取得成功有着重大支持。参与 TC184/SC4 的大多数国家都设立了 STEP 中心。世界各地有许多由本国政府资助的 STEP 相关研发项目。CAD/CAM/CAE 供应商在其获得资助的范围内参与这些原型项目。当前供应商对推出商业化 STEP 转换产品的承诺仍然有限。
为说明 STEP 相关试点活动的规模，下面将引用其中一些活动，并给出网站供参考更多信息。
145
===== [原文第 152 页] =====

SCRA 的先进技术研究所（ATI）是 PDES, Inc. 的所在地。PDES, Inc. 是一个以加速 STEP 开发与实施为使命的工业联盟。二十多家主要的汽车、航空航天以及 CAD/CAM 供应商和用户公司积极参与其众多 STEP 项目。（访问 http://pdesinc.aticorp.org/step_overview.html）
PDES, Inc. 试点：
• STIR——STEP TDP 互操作性准备就绪试点（AP232 与 AP203 cc1）
• STEPwise——STEP Web 集成供应商交换（AP232/PDM）
  a) STIR 试点的扩展
  b) 每个供应商估计的年度投产前节省——6.4 万美元
• Eurofighter PDM 试点（统一 PDM 模式）
• ISAP——国际 STEP 汽车项目
  a) 与 ProSTEP 联合
  b) AP 互操作性（AP202、AP203、AP214）
  c) PDM
• 机电试点——AP210/AP203
• AEA——航空航天发动机联盟——AP203/PDM 模式
• 工程分析——AP209
• TURBINE——AP203
  a) 截面与装配实体模型
• AWS——先进武器系统（AP203/AP202）
• CSTAR——（AP203 cc1）（见 McDonnell Douglas 的生产实现）
• AeroSTEP——（AP203 cc5 与 cc6）用于数字预装配实体（见 Boeing 的生产实现）
• STAMP——经济可承受导弹产品的供应链技术（Supply-chain Technologies for Affordable Missile Products）——AP232/STEP PDM 模式
• VAST——验证先进供应链技术（Validating Advanced Supply Chain Technology）
• LTDR（使用 STEP 进行长期数据保存）
ATI——NIST
• PreAMP——竞争前先进制造计划——AP210CD/AP220WD
ATI——DARPA
• TIGER——团队集成电子响应（Team InteGrated - Electronic Response）——PreAMP 的扩展（AP210 DIS 与 AP220 WD）
• STAMP——经济可承受导弹产品的供应链技术——AP232/STEP PDM 模式
DARPA
• MARITECH STEP 计划——加速 STEP 开发并评估在美国造船业的可实施性
AIAG
• AutoSTEP——AP203 cc6
  b) 出版物 (http://www.aiag.org/)
  c) STEP/IGES 比较
  d) 直接转换器比较
146

===== [原文第 153 页] =====

ATI——美国空军/WPAFB-WL（莱特-帕特森空军基地赖特实验室）
• PAS-C——PDES 复合材料应用协议套件——AP203/AP209/AP232/AP222
ATI——TACOM
• TACOM 试点——与陆军合作的 PAS-C 扩展——AP203/AP209/AP232/AP222
NIST
• Plant STEP 联盟——AP225
• STEP AP213 覆盖分析试点
• ATP——超模型/STEP-NC 项目（AP238 与 ISO 14649）
• IMS——综合制造系统（一系列与制造相关的项目）http://www.ims.org
NSRP——ISEC
• ESTEP——AP216 与 AP218 原型演示
• Harvest——AP 215、216、218（至 IS）
SCRA/RAMP——DLA
• STEP 基于特征的制造试点
• 含成本/时间节省指标的各报告 (http://isg-scra.org/STEP/STEPWhitePapers.html)
  a) RAMP/STEP 现场验证第 1 与第 2 阶段——AP224/AP203
  b) RAMP/STEP 商业试点 @ 德州仪器——AP224/AP203
  c) RAMP @ Focus:HOPE——AP224/AP203
  d) 中小制造商 STEP 试点——AP203
SCRA——NAVSEA
• STEP 造船 AP 开发——AP 215、216、218（至 DIS）
SCRA——TACOM TARDEC
• N-STEP——国家汽车中心产品标准交换（National Automotive Center Standard Exchange of Product）；STEP 制造套件（见附录 A 文件 14）；美国陆军探路者 STEP 项目
SCRA——ARDEC
• 精益弹药（Lean Munitions）；使用 AP224 和 AP240 支持美国陆军弹药与军械任务领域的 STEP 赋能项目；现进入第三年，已被选中进入全面生产实施
SCRA——TACOM GSIE
• AGILE；使用 AP224 和 AP240 支持美国陆军工业仓库与兵工厂的 STEP 赋能项目
Siemens NG（德国）
• 西门子工业工厂信息技术——AP212
欧洲项目（其中许多项目由 ESPRIT 资助。）
• 欧洲 STEP 中心网络（ESCN）——(http://www.uninova.pt/~escn/prodlinks.html)
（下列许多项目在上列网站中被引用。）
• EPISTLE：欧洲过程工业 STEP 技术联络执行机构——AP221、AP227、AP231 所用的数据模型
• PIPPIN：符合 STEP 的过程工厂生命周期数据交换试点实施——AP221
• PROCESSBASE：对 STEP AP221 的贡献
147

===== [原文第 154 页] =====

• SEASPRITE：船舶产品数据集成与交换的软件架构。造船业使用 STEP AP216 与 AP218 的电子数据交换。
• FunSTEP：家具 STEP——为家具行业的制造商—客户集成开发基于 STEP 的数据模型。
• CIMSTEEL：结构钢工程计算机集成制造（Computer Integrated Manufacture for constructional STEELwork）——AP230
• PISTEP：过程工业 STEP——AP221 与 AP227
• PdXi：产品数据交换研究所（product data eXchange institute）——主导了 AP231 的开发
• 石油技术开放软件公司与 Caesar Systems 有限公司（POSC/Caesar）——为石油和石化工业开发"类 STEP"标准的项目
• SEDRES——系统工程表示与交换标准化（AP233）
• STEP-NC（ESPRIT）（AP238 与 ISO 14649）http://www.step-nc.org
过程工业涉及 STEP 的日本项目
• 电厂 STEP 工作组
• 工厂 CALS/STEP
一个原生原型 AP210 三维封装建模器
Seth, A.1, Thurman, T.R.2, Mukhopadhyay, D.1, Tang, D.1, Stori, J.A.3, Ferreira, P.M.1
1美国伊利诺伊大学厄巴纳-香槟分校机械与工业工程系（Dept. of Mechanical & Industrial Engineering, University of Illinois at Urbana-Champaign）
1206 West Green Street, MC-244, Urbana, IL, 61801, U.S.A.
2Rockwell Collins
400 Collins Road N.E., Cedar Rapids, IA, 52498, U.S.A.
3SFM Technology, Inc.
202, W. Green Street, Urbana, IL, 61801, U.S.A.
动机
将电子产品与机械子系统集成为混合产品（如汽车、航空航天和军事系统与产品中所遇到的），需要具备设计和制造电气与机械两个子系统的能力，并在设计、样机制造和生产过程中管理这些子系统之间的交互与接口，以避免重新设计的需要。本项目尝试设计并开发一个集成式机电 CAD 封装建模器原型，用于以电气元件的几何和功能设计信息直接填充 AP210 文件。迄今可用于电子封装设计的 CAD 工具局限于生成纯电气设计模型以及通常不相关的、非参数化的机械二维图纸或三维实体模型。此类模型在用于机电分析时需要人工交叉解读。机电层面数据交换标准协议的支持一直严重缺乏。机电设计过程中的不同任务需要不同级别的细节。机电领域使用 CAD 和 CAE 工具最薄弱的方面一直是集成。本研究的目标是开发一个能够在封装模型设计阶段同时捕获电气与机械功能的工具。凭借这种建模方法，元件供应商将能够用元件数据与几何、引脚映射、端子属性、材料属性、连接区、阻焊膜连接处参考形状和占用区（footprint）信息来填充 AP210 模型。我们将一个商用 MCAD 建模环境与附加代码和数据结构相集成，成功生成了有效的 AP210 文件。原生 AP210 建模器的可用性使人们能够获得详细而真实的封装模型，从而对 PCB 进行广泛的机电、热、结构和阻抗分析、DFM 分析、对特征禁布区等构造的建模（例如在需要考虑锡须的无铅计划中很有用）以及高端
148

===== [原文第 155 页] =====

仿真。我们利用了 AP210 支持存储适合多学科工程分析输入的多种表示的能力。生成 AP210 信息的常见做法是从多个来源收集所需数据然后"转换"。这种做法的健壮性始终存疑，但它往往是唯一可行的做法。由于机电元件的机械库与电气库在历史上的需求分化，缺乏显式映射的方位信息，使得这种情况下的转换尤为困难。
方法论：
目标是开发一个原生支持 STEP AP210 的电子封装元件建模器，提供一个允许用户快速定义标准所要求的诸多几何构造（如引线、安装面、尺寸、占用区定义等）以及特征的某些功能能力的界面。通过提供基于封装技术的"参数化"能力，该建模器将允许快速生成"库"对象，用于便利地以 AP210 封装零件填充元件库。
[图：图 16——系统架构，图见原文档]
本项目采用的方法是开发一个设计环境，在其中填充 AP210 模型所需的信息在设计过程中被显式标识。为达成这一目标，我们选择了一款商用机械 CAD 工具——参数技术公司（Parametric Technologies Corporation）的 Pro/Engineer®。基于 AP210 封装的模型需求，我们利用 Pro/E 的参数化建模能力设计了一组模型模板，以创建用户交互能力，引导用户通过封装信息的规定与装配来完成封装项的设计。这种使用模板的方法还允许对模型数据进行系统化组织，便于在生成 AP210 文件时访问和转换。这由一套我们称之为"几何桥（Geometric Bridge）"的例程完成，它使用 PTC 的 Java 接口（J-Link）（见图 16）。AP210 文件生成器（使用 LK-Soft 的 JSDAI——一个基于 Java 的 STEP 标准数据访问接口库）随后为封装元件生成 AP210 文件。这一方法使我们得以将商用机械建模环境强大的用户界面与参数化模板能力，以及 AP210 全面而标准化的数据模型结合起来，创建单一设计环境。此外，它还允许生成和使用封装库。这一过程尤其吸引人之处在于，它将生成占用区、禁布区等的各种二维库直接链接进单一模型。它允许轻松再生并保持形状数据的一致性。与任何原型实现一样，我们的重点在于演示对全面实施中主要障碍的解决方案。在本项目中，使用的是第二版 AIM 模式的工作草案（WD）48_8。
测试案例与结果：
149

===== [原文第 156 页] =====

为演示并验证该封装建模器的能力，我们生成并验证了多个原型通用封装装配体。生成的 AP210 文件可以（部分地）通过 AP-203 读取器将其重新载入 Pro/E 来验证。这检查与流形对象（STEP Part 42 中的高级 b-rep 对象）相关联的几何与拓扑的正确性，但不验证 AP210 特有的特征信息。为检查所填充 AP210 数据模型的正确性，生成的文件被载入三个外部可获得的 STEP 验证工具，并对照模式定义约束对生成的模型执行了验证检查。三个工具，即 PD-Tec Instance Explorer、Expresso Express Engine 和 EPM Technology Express Data Manager，被用来检查为示例封装生成的文件的一致性。例如 PD-Tec 工具会检查 AP210 模式中定义的所有约束，如局部规则、唯一性规则、逆向约束、全局规则、必需显式属性赋值、超类型约束、属性类型约束以及属性实例检查。在所做的测试中，一个示例封装的生成文件通过了一致性检查，仅在 PD-Tec 工具和 EPM 工具上各有一处例外。在这两种情况下，我们对实现进行了交叉检查，结论是模式中的不一致而非实现错误。在所有情况下都严格遵守了 AP210 模式的映射表，在发生任何冲突时它凌驾于其他标准之上。生成的文件还通过了最关键的验证测试——被载入 LK-Soft 的 STEP-Book®（一个可视化 AP210 文件的商用工具）并成功查看。
本工作未来的方向包括：扩展实现以处理曲面与曲线；为封装模板工具提供更多选项；允许引线形状的参数化生成；在标准模型中存储参数化数据表；更健壮的用户界面；实现更完整的封装模型并在用户界面捕获所有必要数据；将应用更新到 AP210 第 2 版的已出版版本；以及实现连接器与连接区的数据模型。
（a）（b）（c）
（d）（e）（f）
150

===== [原文第 157 页] =====

（g）（h）
图 2：(a) QFP 示例装配体的三维视图 (b) BGA 示例装配体的三维视图 (c) 用 QFP 模板创建的变体实例 (d) 用 BGA 模板创建的变体实例 (e) 在 STEP-Book 中查看的 QFP 封装 (f) STEP-Book 中的 QFP 封装 BOM 结构 (g) 在 STEP-Book 中查看的 BGA 封装 (h) STEP-Book 中的 BGA 封装 BOM 结构
[图] 图 17——原型 AP210 三维封装建模器（即上图 2 各分图，图见原文档）
结论：
我们已利用 Pro/E 在几何建模和用户界面方面的优势以及 LK-Soft JSDAI 的 AP210 填充例程，开发了一个原生 AP210 封装建模器原型。借助这一工具，希望能使设计者无需经过非标准的第三方文件格式即可直接生成 AP210 原生文件。我们还使用多种资源为代表性封装装配体开发并测试了案例研究。该建模器是集成机械与电气领域、确保这两个领域数据一致性的重要工具。原型实现表明，这样的环境可以方便地开发出来用于工业应用。本工作得到美国国家标准与技术研究院（NIST）资助（奖项编号 COM NA1341-03-W-0985）。
6 STEP 的生产实现
由 PDES, Inc. 试点项目产生的 STEP 生产实现：
(http://pdesinc.aticorp.org/step_overview.html)——详见新闻稿档案以获取更多细节及预计的成本/时间节省。
• CSTAR——C-17 STEP 传输与检索——1995 年在 McDonnell Douglas（今波音）投入生产，使用 AP203 cc1
• AEROSTEP/PowerSTEP（波音）——1995 年与罗尔斯·罗伊斯投入生产（Catia/CADDS5——AP203 cc6）——1996 年与通用电气和普惠投入生产（Catia/UG——AP203 cc6）——1997 年与罗尔斯·罗伊斯、通用电气和普惠签订协议，使用 STEP AP203 交换数据，以支持 777 和 767-400 飞机的数字预装配验证。
• 通用汽车 STEP 翻译中心——1996 年投入生产，用于测试并验证曲面与实体模型数据交换。广泛的 STEP/IGES 对比分析。为 GM Powertrain、Delphi/Delco Electronics 和 Delphi Automotive 部门提供 CATIA/UG 翻译服务。
• 洛克希德·马丁——战术飞机系统——1998 年投入使用 CATIA STEP AP203 转换器，在 F-16、JSF、F-22、KTX-2 和 F-2 飞机项目上进行数据交换。1999 年，洛克希德·马丁战术飞机系统（LM-TAS）使用 AP209 DIS 开展了面向有限元分析的虚拟产品开发计划（VPDI-FEA）。
• NASA——政策声明：所有 NASA 场址均须配备 STEP 转换器
151

===== [原文第 158 页] =====

• EuroFighter——欧洲战斗机航空航天联盟成员（Alenia Aerospazio、BAe Systems、EADS-德国和 EADS-CASA）开发了转换器，将内部数据定义转换为符合协商一致的 STEP PDM 模式。为之开发转换器的 PDM 系统包括 Metaphase、Enovia 和 Optegra。各公司于 2001 年将这些转换器投入生产，用于"台风"战斗机（EuroFighter Typhoon）。
• SCRA 自 1994 年起支持安尼斯顿陆军仓库（Anniston Army Depot）的 STEP 驱动制造生产应用。安尼斯顿使用的主要 AP 是 AP224、AP203 和 AP240，实现这些 AP 的 SCRA 软件产品为 STEPTrans（AP224 和 AP203）、STEPValidator（AP224 和 AP203）和 STEPPlan（AP224）。安尼斯顿每天使用这一 STEP 赋能的制造能力来支持陆军武器系统（如"艾布拉姆斯"主战坦克）的翻新。
AP210 DFX 规则环境
Stori, J.A.1, Thurman, T.R.2, Ferreira, P.M.3, Seth, A.3, Mukhopadhyay, D.3, and Tang, D.3
1SFM Technology, Inc.
202, W. Green Street, Urbana, IL, 61801, U.S.A.
2Rockwell Collins
400 Collins Road N.E., Cedar Rapids, IA, 52498, U.S.A.
3美国伊利诺伊大学厄巴纳-香槟分校机械与工业工程系
1206 West Green Street, MC-244, Urbana, IL, 61801, U.S.A.
引言
在整个产品开发过程中集成可制造性与可测试性反馈的益处已得到充分确立。在电子产品的设计与生产中，在设计周期早期向设计者提供反馈可以显著提高产品质量、降低成本并缩短产品开发周期。设计周期后期详细的可制造性分析对于保证与可用制造能力的兼容性和/或促进与电子制造服务（EMS）提供商经济高效且顺畅的交互至关重要。EMS 提供商依靠详细的 DFM 分析在生产前识别问题并避免不必要的返工。
基于 AP210 技术的最终用户应用的首批生产部署之一是罗克韦尔柯林斯公司（Rockwell Collins, Inc.，RCI）的 DFX 工具，由伊利诺伊大学厄巴纳-香槟分校（UIUC）通过 RCI 与 UIUC 的研究合作开发。SFM Technology, Inc. 已从 UIUC 获得将该工具商业化的许可，并向 RCI 提供生产支持与维护。DFX 工具实现了 100 多条参数化 DFX 规则的完整系列，涵盖面向装配的设计（DFA）、面向制造的设计（DFM）和面向测试的设计（DFT），并已按 RCI 内部的可生产性与可测试性需求定制。
152

===== [原文第 159 页] =====

[图] 图 18——规则结果浏览界面（图中含图形叠加层高亮显示违规（Graphical overlay highlights violation）、违规结果树（Violation result tree）、详细违规描述窗格（Detailed violation description pane）等标注，图见原文档）
6.1.1 DFX 工具概述
DFX 工具的核心是一个基于 AP210 的内部数据模型，支持 DFA、DFM 和 DFT 领域的一整套分析需求。除基础设计实体与 PCB 布局的物理实现（导线、焊盘、过孔、信号、阻焊层和介质层等）之外，该数据模型还支持关键的 AP210 构造，如焊盘堆（padstack）、层特征（stratum feature）、层连接点和物理网络，以及 AP210 在各模型实体之间提供的广泛互连。
过程流程见图 18。规则引擎由一个 AP210 数据模型驱动，该模型将原生 ECAD 设计数据与元件库数据统一起来。规则引擎的进一步输入由一个 Web 服务接口提供，该接口从外部数据源传递相关的制造过程数据。规则引擎既可以通过在线交互式图形用户界面（GUI）环境执行，也可以离线批处理方式执行，随后通过图形浏览或基于文本的报告查看结果。
这些规则围绕伊利诺伊大学开发的一个综合几何库构建，该库支持基于边界的分析（包括邻近、偏置和相交）以及基于位图的分析（如泛洪填充和连接性）。
153
===== [原文第 160 页] =====

图 19 展示了浏览规则结果的图形环境。规则结果保存在人们熟悉的树状界面中。浏览单个违规实例时，既可直接获得违规几何的视觉反馈，又可查看该违规实例的详细文字描述，包括对所涉实体的引用，以及相关时的量化度量（如间隙或重叠距离）。
[图] 图 19——DFX 过程流程（图中含 GUI 或批处理（GUI or batch）模式、图形浏览（Graphical Browsing）、原生 ECAD、DFX 规则引擎（DFX Rules Engine）、AP210、XML 报告、纯文本报告、Web 服务接口（webservices interface）、元件数据库（component database）、过程数据库（process database）等标注；图内标题为"图 1：DFX 过程流程（Figure 1: DFX Process Flow）"，图见原文档）
6.1.2 在罗克韦尔柯林斯公司（RCI）的生产部署
DFX 工具目前在 RCI 处于生产使用状态，规则集包含按 RCI 内部规范开发的 48 条 DFM/DFA 规则和 61 条 DFT 规则。该过程流程已通过应用于源自 Zuken 的 Visula 和 CR-5000 ECAD 工具的数百个生产设计而得到验证。LKSoft 的 CADIF 到 AP210 转换器已用于填充 AP210 文件，并集成来自 RCI 内部数据库的 PCA 元件库信息；DFX 工具内部则使用 LKSoft 的 JSDAI 来导入和解析 AP210 模型。
常见设计在外层涉及数以万计的设计基元（焊盘、导线及其他铜区域），在运行 Windows 或 Linux 环境的单处理器 PC 上，完整规则集的处理时间通常在 5-10 分钟量级。
SFM Technology, Inc. 正在对规则集和系统能力进行泛化和增强，以实现更广泛的商业部署，并满足高价值领域特定分析的独特应用需求。欲了解更多信息，请联系：
SFM Technology, Inc.
202 W Green St.
Urbana, IL 61801
217-344-8078
info@sfmtech.com
154

===== [原文第 161 页] =====

7 使用 STEP 的指导
理论上，各应用协议的范围和所定义的一致性类表明了各应用领域的覆盖情况。由 PDES, Inc. 和 ProSTEP 等团体主导、由 SCRA 支持的美国陆军，以及造船和过程工业领域的国际资助项目，已经开展了大量试点、原型实现和验证活动（尤其是在过去几年）。
实际上，一般使用的 STEP 主要由 AP203 的几个一致性类（主要是 cc6 和 cc1 的一个子集，尽管大多数供应商也实现了 cc 2 和 4）以及 AP214 的 cc1 和 cc2 组成——后者实质上是配置管理数据集略有不同的 AP203。这些就是大多数 CAD/CAM 供应商选择实现的 AP/cc。
涉及零件制造的其他 STEP AP 的生产实现数量有限。一个例子是英国 RAMP（UKRAMP）对 AP224 的实现。然而，供应商实现其他 AP 的步伐一直缓慢，而且在用户社区（即其客户）以足够大的数量提出这些 STEP 转换能力需求之前仍将如此。
因此，当前时点（从生产用户的角度看），当我们谈论 STEP 时，我们实际上指的是 AP203（cc 1、2、4 和 6）和/或 AP214（cc 1 和 2）。然而，我们现在正处于许多其他 STEP AP 开发工作即将完成的时点。目前已有 22 个 AP 作为完整的国际标准出版。因此，不久之后，当我们谈论 STEP 时，我们（作为"用户"）将不得不更具体——我们将不得不"指明"我们所关心的 STEP AP 和一致性类。STEP 不止是 AP203 及其"等价物"。这将使供应商社区陷入困境——他们将实现哪些 STEP AP？更具体地说，他们将实现哪些 AP 的哪些一致性类？这些决定将由"用户"/客户驱动！实现多个 STEP AP（即为众多 AP 实现众多一致性类）对供应商而言将可能是一项庞大的工程，需要投入大量时间和资源才能完成。
供应商要承担这项工作，显然必须先建立起强有力的商业理由。"用户"社区将不得不"带着钱坐到谈判桌前"才能使之实现。几乎可以肯定，许多 STEP AP（无论是否达到 IS 状态）永远不会被供应商实现为商业化可用的转换器。其中一些 STEP AP 将在公司内部得到"内部"实现，并在公司认为成本可由预期投资回报证明合理的情况下与其供应链共享。
AP201（1994 年成为 IS）（STEP 中与 IGES 制图规范"等价"的部分）几乎不可能再被任何人实现。PTC 拥有 AP202（1996 年成为 IS）的唯一实现，但其他供应商看来正在考虑实现已与 AP202 协调过的 AP214 制图一致性类（cc 3、4 和/或 10）。
当前时点"可见度"/"势头"最大的 STEP AP 可能是 AP239——产品生命周期支持。世界各地许多公司已表示有意实现该 AP。
除 ITI 为 Mentorgraphics 的 BoardStation 布局设计系统提供的商业化可用 AP210 转换器外，预计 Cadence 和 Zuken-Redac 也将跟进推出它们自己的 AP210 实现。目前尚不清楚这些转换器已经或将要覆盖哪些一致性类。
SCRA 开发的 AP224"商业化"可用实现（历经 ISO 开发的各个阶段——CD、DIS、FDIS 和 IS）已问世数年，并在
155

===== [原文第 162 页] =====

多个场址投入生产。这是一个从 Pro/ENGINEER 到 AP224 的转换器。（回顾：AP224 是/只有一个单一的一致性类。）该实现正在英国作为国防部 UKRAMP 计划的一部分使用，并已与其工艺规划系统集成。目前尚未知有 AP224 的其他商业或生产实现。若干供应商已表示可能有意实现 AP 224（包括 PTC 和 UGSolutions）；迄今均未启动开发。所有供应商都在等待"商业理由"出现。这样的商业理由可能基于前文所述的集成制造套件场景而产生（见 2.9 节）。
造船套件和过程工业套件代表着世界各地一支庞大的用户社区。这些活动一直有着强烈的兴趣和支持。人们高度期望支持这些工作的 STEP AP 将在各自行业中得到应用。尚待确定的是供应商社区为这些应用领域提供 STEP 数据交换转换器的意愿。同样，必须提出由行业驱动的商业理由，供应商社区才会为这些 AP 的选定一致性类开发商业转换器。
因此，何时使用哪个 AP 以及为什么使用的问题，当前取决于各 AP 的开发状态以及在所关心 CAD 系统上的可用性。唯一商业化可用的 STEP 转换器只处理几何和部分配置管理数据（实质上是 AP203 cc 2、4、6 及 cc 1 的一个子集）。对在开发和标准化周期中达到不同完成阶段的 STEP AP，目前有大量原型实现的"试验"/测试正在进行。CAx-IF 中也在进行一些将"STEP"应用模块（如颜色和图层、验证属性、关联文本等）与 AP203 结合使用的试验。应用模块（AM）架构正被大力推进，预期供应商会更愿意实现"小型""即插即用"模块——这些模块可利用众多 AP 的公共元素，并以不同组合方式结合，实现与应用协议等价的功能。目前正在开发的 STEP AP 被鼓励采用应用模块方法。AP 203（第 2 版）和 AP233/PAS 20542 正在这样做。
我们鼓励用户考察已达到 IS 状态（以及即将达到 IS 状态）的 STEP 应用协议的范围及相关一致性类，以确定其中哪些（如果有的话）能满足数据交换需要。然后，审阅商业化可用的 STEP 转换器及其实现的一致性类，即可确定是否有可用的 STEP 解决方案。
PDES, Inc. 的 STEPnet 和 PDMnet 以及 ProSTEP 的圆桌/拉力赛测试在查找并解决转换问题、稳定 AP203 与 AP214（cc 1 和 2）的商业转换器以及就 STEP PDM 模式达成共识方面功不可没。可靠性和性能已大幅改善，由此产生了一些建议和提示。
（摘自 PDES, Inc. 公共网站）(http://pdesinc.aticorp.org)
"CAx 实施者论坛是 PDES, Inc. 与 ProSTEP 的联合测试工作。该论坛的目标是加速 CAx 转换器开发并确保用户需求得到满足。CAx 实施者论坛通过合并 PDES, Inc. 的 STEPnet 与 ProSTEP 的 CAD 圆桌，在 CAD 领域建立共同测试活动。CAx 实施者论坛的目标是：
• 实现满足当今需要的功能
• 识别满足明天需要的功能
• 通过建立协商一致的方法避免障碍
• 通过提供系统和 AP 互操作性测试增强用户信心
156

===== [原文第 163 页] =====

• 确保新功能不会对现有实现产生不利影响
CAx 实施者论坛与 PDM 实施者论坛正在显著提高 STEP 转换器质量并缩短转换器上市时间。"
模型质量差（而非 STEP 本身）仍然是 STEP 生产使用的主要障碍之一。"许多 STEP 转换失败和错误源于用户建模实践和/或 CAD 系统算法错误。"
"数据交换检查清单（来自 Theorem Solutions 网站）(http://www.theorem.co.uk)
a) 在接收方与发送方的对话中，需要涵盖以下要点：
b) 明确传输目的，如设计修改、机械加工。
c) 明确模型/图纸数量。
d) 明确待转换数据量。
e) 明确传输范围，如二维/三维或两者
f) 是否保持关联性？
g) 明确传输的验收限值。
h) 检查图纸办公室实践。
i) 检查要使用的磁介质。
j) 检查操作系统环境，即 UNIX、NT 或其他。
k) 商定将使用哪些数据压缩实用程序（如有）。
l) 检查 CAD 系统及版本。
m) 检查待用转换器的版本。
n) 是否需要建立流程，还是一次性传输？
o) 对每个待用转换器检查：
p) 转换器覆盖哪些 CAD 实体。
q) 检查每个被转换的 CAD 实体将生成哪些实体。
r) 转换器有哪些选项？
s) 生成什么版本的数据？
如果使用基于标准的解决方案（需要两个处理器），检查：
a) 哪些实体被转换为 CAD 实体。
b) 检查每个被转换的中性文件实体将创建哪些 CAD 实体。
c) 前处理器和后处理器有哪些选项？
d) 能够读取哪个版本的中性格式。"
"提高 STEP 转换成功率的一般信息与技巧
（来自 PDES, Inc. CAx-IF 网站 @ http://www.cax-if.org/bestprac/practice.html）
建模
• 使用转换器支持或交换协议中定义的实体类型
• 尽可能使用基本几何和基本体实体来创建模型
• 避免可能产生无法交换的几何的建模做法，例如构造拓扑边汇聚于单个退化点的实体
• 创建零件时使用最高精度
• 如今大多数 CAD 供应商实现了 AP 203（配置管理的三维设计数据）的一致性类 2、4 和 6
  o 类 6 是高级边界表示实体
157

===== [原文第 164 页] =====

  o 类 4 是拓扑边界曲面
  o 类 2 是几何边界线框和曲面
• 迄今 AP 214 的实现主要照搬了 AP 203 的几何
• 使用 b-rep 实体，因为平面片边界表示实体对应的是极少实现的 AP 203 类 5
• 如果必须使用线框，应使用几何边界的，因为拓扑边界线框对应的是几乎无人实现的 AP 203 类 3
导入 STEP 文件
• 确认文件按商定的标准定义
• 核实文件未经历任何可能损坏它们的转换，例如 ASCII 到 EBCDIC 的转换会改变在 STEP 文件中有含义的特殊字符
• 确保文件未被截断，例如被截为 80 字符的记录，或在长度上被截断
导出 STEP 文件
• 对于装配体，确认所有组件文件都在同一目录中
• 使所有几何可见且可选择
• 从文件中删除不必要的几何、图层和注释
• 导出前使用原生系统中可用的工具验证几何
• 确保 STEP 转换器能够支持待交换数据的性质"
一些用户指南/提示/分析网站：
PDES, Inc. 最佳实践指南（PDES, Inc.——公开）http://www.cax-if.org/bestprac/practice.html
• ProSTEP 最佳实践指南（ProStep 公开）http://www.prostep.org/en/services/bp/（德文）
8 STEP 转换器实施者论坛
为 STEP 转换器建立某种"官方"认证一直是 ISO STEP 界的目标。认证的定义一直是个问题。它是否仅仅是对 AP 模式和 STEP 语法的语义与语法一致性？抽象测试套件（ATS）的需求与开发为针对特定 AP 的特定一致性类认证 STEP 转换器提供了基础。
ISO TC184/SC4 STEP 界已就 STEP 转换器认证的构成及确定认证的协商一致流程达成协议。1999 年，四个 STEP 中心——PDES, Inc.（美国）、GOSET（法国）、JSTEP（日本）和 C-STEP（中国）——签署了支持 STEP 认证的谅解备忘录（MOU）。美国产品数据协会（USPRO）被指定为 STEP 认证计划的管理者，密歇根环境研究所（ERIM）的电子商务中心（CEC）被指定实施认证测试并验证结果。
这些程序设计为以电子方式执行，并带有在启动"正式"认证测试之前进行抽样自测的机制。转换器可以作为前处理器（生成 STEP 文件）和/或后处理器（读入 STEP 文件）获得认证。官方 STEP 认证测试于 1999 年启动，迄今已有七（7）个供应商转换器通过了 AP203 cc 6a 的双向认证，其中"a"表示 cc1 配置管理数据的"协商一致的"最小子集。获得认证的转换器是 Dassault 的 CATIA 4.2.2、UGSolutions 的 UNIGRAPHICS v16、Autodesk 的 Mechanical Desktop 4.1、Theorem Solutions 的 CADDS5 v4.0、SolidWorks 2000、Alibre 的 Design 和 MSC 的 Patran 2001 r1。
158

===== [原文第 165 页] =====

CAx 实施者论坛是 PDES, Inc. 与 ProSTEP iViP 的联合测试工作。该论坛的目标是加速 CAx 转换器开发并确保用户需求得到满足。CAx 实施者论坛通过合并 PDES, Inc. 的 STEPnet 与 ProSTEP iViP 的 CAD 圆桌，在 CAD 领域建立共同测试活动。
CAx 实施者论坛的目标是：
实现满足当今需要的功能
识别满足明天需要的功能
通过建立协商一致的方法避免障碍
通过提供系统和 AP 互操作性测试增强用户信心
确保新功能不会对现有实现产生不利影响
CAx 实施者论坛与 PDM 实施者论坛正在显著提高 STEP 转换器质量并缩短转换器上市时间。
有关 CAx 实施者论坛的更多信息，请发送电子邮件至：CAX-INFO-L@CAX-IF.ORG
PDM 实施者论坛是 PDM 系统的 STEP 互操作性测试平台。
PDM 实施者论坛是综合基础设施的组成部分，STEP 开发者和用户通过互联网在其中开展互操作性测试。
PDM 实施者论坛是 PDES, Inc. 与 ProSTEP 联合 STEP 测试论坛的一项活动。
PDM 实施者论坛与 CAx 实施者论坛正在显著提高 STEP 转换器质量并缩短转换器上市时间。
9 小结
STEP 标准的开发与实施是动态且持续进行的。本手册代表当前时点信息的"快照"。
本手册汇集了有关 STEP 现状及其当前可用性的信息。其意图是为需要与客户和/或供应商交换产品数据的工程用户提供有价值的信息。
本手册的重点是：识别 STEP 开发所覆盖的应用领域；识别可用于 STEP 的商业化工具；为使用当前可用的 STEP 技术提供指导；并提供更多信息的来源。
书中呈现了 STEP 开发的现状，重点放在已达到国际标准（IS）状态以及即将达到该状态的 STEP 部分。书中给出了这些 STEP 应用协议（AP）的范围，以说明各 AP 涉及与不涉及的内容。提供这些信息是为了让工程用户能够看到各 AP 的覆盖深度，并识别最能满足用户产品数据交换（PDE）需求的那些 STEP AP 及其相关一致性类。
159

===== [原文第 166 页] =====

书中给出一张表格，列出主要 CAD/CAM 供应商提供的商业化可用 PDE 转换器。该表包括 STEP 转换器、直接转换器以及使用其他 PDE 格式的转换器。
当前时点，STEP 的商业化实现主要限于 AP203——配置控制设计的几个一致性类和 AP214——汽车机械设计过程核心数据的两个一致性类，后者与 AP203 大体等价。书中提及了已将这一现有 STEP 能力投入生产的那些大公司。
书中引用了众多 STEP 应用协议的大量试点、原型和概念验证实现，以强调对演进中的 STEP 标准的能力与健壮性的成功演示。
本书试图区分当前"现实可用"的内容与未来理论上可能（且可实现）的内容，并指出实现 STEP 最终目标（即为在产品整个生命周期中表示产品数据提供一个完整、无歧义、中性的计算机可解释标准）当前面临的一些障碍。
书中为工程用户使用当前可用的 STEP 能力提供了一些指导。提供并引用了一些提示、指南和检查清单，以帮助使用当前可用的 STEP 技术。
对工程用户社区商业化可用的 STEP 实质上是 AP203 及其"相貌相似"的 AP214 cc 1 和 2（即几何（线框、曲面和实体）加部分配置管理数据）。现有的已经非常好——好到足以在波音、洛克希德·马丁、通用汽车、通用电气、普惠、罗尔斯·罗伊斯和其他大公司投入生产。但 STEP 呈现出强大得多的技术，并且已在众多研发环境中不断得到演示。
STEP 在一般工程用户社区中常被误解。它仍在演进，而 STEP 现在正处于演进中大量应用协议达到国际标准状态的时点，迄今已有 22 个 AP 作为 IS 出版。用户社区现在必须开始更细致地考察各 AP 及其相关一致性类（cc），以确定 STEP 的哪些组成部分最能满足其需求。用户将不得不开始按 AP 和 cc 来指称 STEP。为实现 STEP 的"全部"能力，用户社区将不得不推动供应商实现他们满足业务目标所需的那些 AP 一致性类。而要做到这一点，必须建立起强有力的商业理由，才能把 CAD/CAM/CAE 供应商拉上船。
160

===== [原文第 167 页] =====

10 附录
10.1 附录 A——文件
1. The Economic Benefits of Advanced Product Data (Draft), DL910T1, Michelle M. Kordell & Eric L. Gentsch, Logistics Management Institute, December 1999.
2. The Applicability of STEP to Automotive Design and Manufacturing, Automotive Industry Action Group (AIAG) D-10, March 10, 1998.
3. SCRA RAMP STEP-Driven Manufacturing Prove-Out Reports: (with metrics) (http://ramp.isg-scra.org/ap224_reports.html)
  a. Final Report for STEP Driven Manufacturing at Small and Medium Manufacturers Pilot Project, DLA RAMP Program, Team SCRA, July 15, 1997.
  b. RAMP Site Proveout of STEP Filesets Project - Phase 1 (June 8, 1994 - February 24, 1995)(Final Report-General Release), TAR2017005-0, RAMP Program, Team SCRA, (Reproduced & Distributed by USPro), March, 1995.
  c. RAMP Site Proveout of STEP Filesets Project - Phase 2 (February 25, 1995 - July 17, 1996)(Final Report), TAB2027009-0, RAMP Program, Team SCRA, March 26, 1997.
  d. RAMP Technology Transfer Pilot Program (Final Report), Texas Instruments Defense Systems and Electronics, November 21, 1996.
  e. Rapid Acquisition of Manufactured Parts Pilot Project (Final Report), Team SCRA & Focus:HOPE, July 31, 1997.
4. Product Data Exchange Technologies Success Story Booklet, IGES/PDES Organization (IPO) Workshop, Gaithersburg, Maryland, January 27, 1997.
5. The Historical Need for STEP (A White Paper), Howard Mason (British Aerospace)
6. STEP Development Methods, (A White Paper), Julian Fowler (CADDETC-Fomerly), March 7, 1995.
7. STEP:Towards Open Systems-STEP Fundamentals and Business Benefits, Dr. Kais Al-Timimi & John MacKrell, CIMdata, September, 1996.
8. Introducing STEP - The Foundation for Product Data Exchange in the Aerospace and Defence Sectors, National Research Council Canada, C2-447/1999, Susan Gilles (ed), 1999. http://strategis.ic.gc.ca/epic/internet/inad-ad.nsf/en/ad03581e.html
9. STEP-The Grand Experience, NIST, Sharon J. Kemmerer (ed.), July 1999
10. STEP-The Future of Product Data Exchange (An AIAG Booklet), Dick Justice, Russell Doty & Mike Strub, 1995.
11. On-demand manufacturing of Printed circuit assemblies Using STEP (OPUS), W. B. Gruttke, W. B. Freeman, C. T. Lanning & K. D. Buchanan, EMI International, April 1999.
161
===== [原文第 168 页] =====

12. STEP-Driven Manufacturing, CASA/SME Blue Book Series, John H. Bradham, 1998.
13. Fundamentals of STEP Implementation, Dave Loffredo, STEP Tools, Inc., http://www.steptools.com/library/fundimpl.pdf
14. STEP Manufacturing Suite, (A White Paper), Team SCRA, 30 September 2001, http://isg-scra.org/STEP/files/STEP_MfgSuiteWhitePaper.pdf
15. "AP213: Numerical Control (NC) Process Plans for Machined Parts" (A White Paper for ISO TC184/SC4), L. Slovensky, K. Yee, W. Simon, June 2000
16. "Integrating Product Data Standards", Len Slovensky, Plant Services, August 2000
17. "STEP into Automatic Machining", (STEP-NC White Paper), Martin Hardwick, STEP Tools, Inc., August 2001, http://www.manufacturingcenter.com/tooling/archives/0202/0202technotebook.asp
18. STEP Application Handbook (First Edition), Team SCRA, 1 June 2000, http://isg-scra.org/STEP/STEPHandbook.html
19. STEP Application Handbook (Second Edition), Team SCRA, 1 December 2001, http://isg-scra.org/STEP/STEPHandbook.html
20. The Engineering Analysis Core Model – A 'plain man's guide'. David Leal, December 1999, http://www.cedarlon.demon.co.uk/eacm/ (PDES Inc.'s Public Website – STEP Capabilities – Engineering Analysis)
162

===== [原文第 169 页] =====

10.2 附录 B——网站
1. SCRA——产品数据 --- http://isg-scra.org/STEP/index.html
******* STEP 中心 *******
2. 葡萄牙 STEP 中心 --- http://www.uninova.pt
3. 富士通 STEP 研发中心 --- http://www.fqs.co.jp./STEP/
4. 意大利 STEP 中心（CeSTEP）（意大利语） --- http://www.uninfo.polito.it/CESTEP/stepmenu.htm
5. PDES Inc. 公共网站 --- http://pdesinc.aticorp.org/
6. ProSTEP --- http://www.prostep.de/
7. 芬兰的 STEP ---
http://cic.vtt.fi/links/step.html（建筑与施工）
http://cic.vtt.fi/links/euproj/index.html（项目列表）
8. ISO TC 184/SC 4/WG 3/T 23（船舶团队）- http://www.nsrp.org/t23/
9. 欧洲海洋电子商务标准协会 - http://www.emsa.org/
10. 日本造船技术协会（JSTRA）- http://www.jstra.jp/
11. 韩国 STEP 中心 - http://kstep.or.kr/
******* 标准化组织 *******
12. ANSI --- http://www.ansi.org/
13. ISO --- http://www.iso.ch/iso/en/ISOOnline.frontpage
14. ISO 标准查询 --- http://www.iso.ch/iso/en/Standards_Search.StandardsQueryForm
15. NIST --- http://www.nist.gov/welcome.html
16. SC4 在线信息服务（SC4ONLINE） --- http://www.tc184-sc4.org/
17. 美国产品数据协会（USPro） --- https://www.uspro.org/
******* 信息、概述、汇总 *******
18. NIST SOAP 网站（更新于 2001-11-28）：--- http://www.mel.nist.gov/sc5/soap/ ---"一页纸看 STEP"（STEP On A Page）
19. PDES, Inc. STEP 各部分描述 --- http://pdesinc.aticorp.org/whatsnew/all_aps.html
20. PDES, Inc. STEP 概述 --- http://pdesinc.aticorp.org/step_overview.html
21. ProSTEP 最佳实践（德文） --- http://www.prostep.org/en/services/bp/
******* 工具 *******
22. EPM Technology 产品 --- http://www.epmtech.jotne.com/products/index.html
23. EuroSTEP --- http://www.eurostep.se
24. EXPRESS Engine（原 EXPRESSO） --- http://exp-engine.sourceforge.net
25. International TechneGroupe Inc.（ITI） --- http://www.iti-oh.com
26. PDTec 产品 --- http://www.pdtec.de/
27. STEP Tools, Inc. --- http://www.steptools.com/
******* 供应商 *******
28. Alias Wavefront --- http://usa.autodesk.com/adsk/servlet/index?id=5970886&siteID=123112
29. Alibre --- http://www.alibre.com/solutions/
30. Autodesk 数据交换产品 --- http://www.autodesk.com/products/dataexch/index.htm
31. Autodesk——XchangeWorks（免费插件）
http://www.solidworks.com/pages/products/xchangeworks/index.html
32. CATIA/CADAM 接口产品/IBM 数据交换服务 ---
http://www-306.ibm.com/software/applications/plm/catiav4/prods/stp/
33. PTC Pro/E 接口 --- http://www.ptc.com/products/proe/foundation/interfaces.htm
34. SDRC（现为 EDS 的一部分） --- http://www.plmsol-eds.com/
163

===== [原文第 170 页] =====

35. Solid Edge 转换器：---
http://www.ugs.com/partners/partner_pages/partnerPage.shtml?action=company&companyId=67366
--- http://www.ugs.com/products/open/parasolid/portfolio/step.shtml
36. Solid Edge 网站 --- http://www.solid-edge.com/
37. TranscendData（原 ITI PDI） --- http://www.transcendata.com/
38. UGSolutions 产品 ---
--- http://www.ugs.com/index.shtml
--- http://www.solidedge.com/overview/data.exchange.htm
39. Theorem Solutions --- http://www.theorem.co.uk/（CADverter）
******* 行业团体 *******
40. AIAG --- http://www.aiag.org/
******* 其他 *******
41. IMTECH 视图格式 --- http://www.imtechdesign.com/3dview/index.htm
164

===== [原文第 171 页] =====

10.3 附录 C——一页纸看 STEP（STEP On A Page）
ISO TC184/SC4 一页纸看 STEP ISO 10303
应用协议及相关抽象测试套件
（译注：本页为"一页纸看 STEP"海报的应用协议区，原为左、右两栏；下表按原文顺序逐条译出，状态代号含义见后页图例。）
| 状态 | 部分 | 标题（缩写） | ATS/备注 |
|---|---|---|---|
| I | 201 | 显式制图 | ATS 301 = X |
| I | 202 | 关联制图 | C |
| I | 203 | 配置控制三维设计 | (c2=I,a1=I) X |
| I | 203 | 配置控制三维设计 | TS1=I |
| I | 204 | 使用边界表示的机械设计 | I |
| X | 205 | 使用曲面表示的机械设计 | W |
| X | 206 | 使用线框的机械设计 | X |
| I | 207 | 钣金模规划与设计 | c1=I |
| X | 208 | 生命周期产品更改过程 | X |
| I | 209 | 复合材料与金属结构分析及相关设计 | X |
| I | 210 | 电子装配、互连与封装设计 | X |
| W | 210 e2 | 电子装配、互连与封装设计 | |
| X | 211 | 电子印制电路装配：测试、诊断与再制造 | X |
| I | 212 | 电气技术设计与安装 | X |
| X | 213 | 机加工零件的数字控制（NC）工艺计划 | X |
| I | 214 e2 | 汽车机械设计过程核心数据 | X |
| A | 214 e3 | 汽车机械设计过程核心数据 | |
| I | 215 | 船舶布置 | X |
| I | 216 | 船舶型表面 | X |
| X | 217 | 船舶管路 | X |
| I | 218 | 船舶结构 | W |
| C | 219 | 尺寸检验 | X |
| O | 220 | 叠层电气产品的工艺规划、制造与装配 | X |
| E | 221 | 过程工厂功能数据及其简图表示 | X |
| X | 222 | 复合材料结构的设计—制造 | X |
| C | 223 | 铸造零件设计与制造产品信息的交换 | X |
| I | 224 e3 | 使用机加工特征的工艺规划用机械产品定义 | (e2=I) I,W |
| I | 225 | 使用显式形状表示的建筑元素 | C |
| X | 226 | 船舶机械系统 | X |
| I | 227 | 工厂空间配置 | (e2=E) X |
| X | 228 | 建筑服务：暖通空调 | X |
| A | 229 | 锻造零件产品信息的交换 | X |
| X | 230 | 建筑结构框架：钢结构 | X |
| X | 231 | 过程工程数据 | X |
| I | 232 | 技术数据打包：核心信息与交换 | I |
| W | 233 e2 | 系统工程数据表示 | |
| X | 234 | 船舶运行日志、记录与报文 | X |
| C | 235 | 产品设计与验证用材料信息 | X |
| E | 236 | 家具产品与项目数据 | W |
| X | 237 | 计算流体力学 | |
| E | 238 | 计算机数字控制器的应用解释模型 | |
| I | 239 | 产品生命周期支持 | |
| I | 240 | 机加工产品的工艺计划 | |
165

===== [原文第 172 页] =====

166
（译注：本页起为"一页纸看 STEP"海报其余各区。原文开头一段为海报左侧竖排文字经 OCR 反转所得，已按正确语序复原翻译。）
第 1 部分——概述与基本原理（a2=W）
描述方法
I 11 e2——EXPRESS 语言参考手册（e3=O（ISO 10303））
I 12——EXPRESS-I 语言参考手册（2 类技术报告，非 10303 部分）
X 13——体系结构与方法论参考手册
I 14——EXPRESS-X 语言参考手册
公共资源（含 13584-20 表达式逻辑模型与 15531-42 时间模型）
应用模块（技术规范）
由于计划中的应用模块数量众多，SOAP 被迫变成了 SOAPH——"一页半看 STEP"。其清单请经由 SOAP 主页访问该文件。
集成应用资源
| 状态 | 部分 | 标题（缩写） |
|---|---|---|
| I | 101 | 制图（c1=I） |
| @ | 107 | 有限元分析定义关系 |
| X | 102 | 船舶结构 |
| I | 103 | 电气/电子（E/E）连接性 |
| I | 104 | 有限元分析 |
| I | 105 | 运动学（c1=I、c2=I） |
| E | 111 | 构造历史特征 |
| X | 106 | 建筑核心模型 |
| I | 108 | 显式几何产品模型的参数化与约束 |
| I | 109 | 产品装配模型 |
| X | 110 | 基于网格的计算流体力学 |
| E | 112 | 用于过程参数化交换的二维标准建模命令 |
集成通用资源
| 状态 | 部分 | 标题（缩写） |
|---|---|---|
| I | 41 e3 | 产品描述与支持基础 |
| I | 50 | 数学构造 |
| I | 42 e3 | 几何与拓扑表示 |
| I | 51 | 数学描述 |
| I | 43 e2 | 表示结构 |
| X | 52 | 基于网格的拓扑 |
| I | 44 e2 | 产品结构配置 |
| X | 53 | 数值分析 |
| I | 45 | 材料（c1=I） |
| I | 54 | 分类与集合论 |
| I | 46 | 可视表示（c1=I、c2=I） |
| I | 55 | 过程式与混合表示 |
| I | 47 | 公差（c1=I） |
| I | 56 | 状态 |
| X | 48 | 形状特征 |
| X | 57 | 表达式扩展 |
| I | 49 | 过程结构与属性 |
| X | 58 | 风险 |
| W | 59 | 产品形状数据质量 |
应用解释构造
| 状态 | 部分 | 标题（缩写） |
|---|---|---|
| I | 501 | 基于边的线框 |
| I | 513 | 初等 B-rep |
| I | 502 | 基于壳的线框 |
| I | 514 | 高级 B-rep |
| I | 503 | 几何边界二维线框 |
| I | 515 | 构造实体几何 |
| I | 504 | 制图注释 |
| X | 516 | 机械设计情境 |
| I | 505 | 图纸结构与管理 |
| I | 517 | 机械设计几何表示 |
| I | 506 | 制图元素（c1=I） |
| I | 518 | 机械设计着色表示 |
| I | 507 | 几何边界曲面 |
| I | 519 | 几何公差（c1=I） |
| I | 508 | 非流形曲面 |
| I | 520 | 关联制图元素 |
| I | 509 | 流形曲面 |
| I | 521 | 流形子曲面 |
| I | 510 | 几何边界线框 |
| I | 522 | 机加工特征 |
| I | 511 | 拓扑边界曲面 |
| @ | 522 e2 | 机加工特征 |
| I | 512 | 平面片 B-rep 表示 |
| I | 523 | 曲线扫掠实体 |
实现方法
| 状态 | 部分 | 标题（缩写） |
|---|---|---|
| I | 21 e2 | 交换结构的明文编码 |
| I | 25 | EXPRESS 到 OMG XMI 绑定 |
| I | 22 | 标准数据访问接口 |
| X | 26 | IDL 语言绑定（对应 #22） |
| I | 23 | C++ 语言绑定（对应 #22） |
| I | 27 | Java 语言绑定（对应 #22） |
| I | 24 | C 语言绑定（对应 #22） |
| I | 28 | EXPRESS 模式与数据的 XML 表示（e2=E） |
| X | 29 | 轻量（Ltwt）Java 绑定（对应 #22） |
一致性测试方法论与框架
| 状态 | 部分 | 标题（缩写） |
|---|---|---|
| I | 31 | 一般概念 |
| I | 32 | 对测试实验室与客户的要求 |
| X | 33 | 抽象测试套件的结构与使用 |
| I | 34 | Part 21 实现的抽象测试方法 |
| I | 35 | Part 22 实现的抽象测试方法 |
图例：TS 状态
0-10 =O=提案→批准投票
10-20=A=NP 投票散发→NP 批准
20-60=D=DTS 开发→注册为 TS
>60 =T=TS 已出版
@ 在 ISO，已批准出版
98 =X=项目撤销
图例：部分状态（E、F、I 可安全实现）
0=O=预备阶段（提案→批准 NP 投票）
10=A=提案阶段（NP 投票散发→NP 批准）
20=W=准备阶段（工作草案开发→CD 注册）
30=C=委员会阶段（CD 散发→DIS 注册）
40=E=询问阶段（DIS 散发→FDIS 注册）
50=F=批准阶段（FDIS 散发→国际标准注册）
60=I=出版阶段（国际标准已出版）
98=X=项目撤销
jgnell，1989 年 10 月 23 日；修订 2001-11-28。来源：ISO 10303 编辑委员会。在线：http://www.nist.gov/sc5/soap/
更改 1. 2004-06-19/jpbrazy 将 SOAP 逆向工程为 MS Word 源文件，以便链接到 SC4ONLINE 项目文件夹。
更改 2. 2006-05-05/jpbrazy。更新至 2005-12-31 前的出版物。

===== [原文第 173 页] =====

图例：TS 状态
0-10 =O=提案→批准投票
10-20=A=NP 投票散发→NP 批准
20-60=D=DTS 开发→注册为 TS
@ 在 ISO，已批准出版
>60 =T=TS 已出版
98 =X=项目撤销
ISO TC184/SC4 STEP 应用模块（AM）多页版 ISO 10303
公共资源（含 13584-20 表达式逻辑模型（I）与 15531-42 时间模型（E））
应用模块（技术规范）
（译注：以下为应用模块清单，原表分左右两栏，下表按原文出现顺序逐条译出；状态代号含义见上文图例。）
| 状态 | AM | 标题 |
|---|---|---|
| T | 403 | AP203 配置控制三维设计 |
| D | 410 | AP210 电子装配互连与封装设计 |
| T | 421 | 功能数据与简图表示 |
| X | 433 | AP233 系统工程与设计 |
| D | 436 | AP236 家具目录与室内设计 |
| T | 439 | AP239 产品生命周期支持 |
| X | 1219 | AP203E2 配置控制三维设计 CC1 |
| X | 1220 | AP203E2 配置控制三维设计 CC2 |
| X | 1221 | AP203E2 配置控制三维设计 CC3 |
| X | 1222 | AP203E2 配置控制三维设计 CC4 |
| X | 1223 | AP203E2 配置控制三维设计 CC5 |
| X | 1224 | AP203E2 配置控制三维设计 CC6 |
| X | 1225 | AP203E2 配置控制三维设计 CC7 |
| X | 1226 | AP203E2 配置控制三维设计 CC8 |
| T | 1227 | AP203e2_config_control_3d_design（配置控制三维设计）模块 |
| T | 1228 | 带不确定性的表示 |
| O | 1229 | AP203 配置管理 |
| T | 1230 | 配置控制的三维零件与装配体 |
| T | 1231 | 产品数据管理 |
| O | 1232 | 设计材料方面 |
| T | 1233 | 需求赋值 |
| O | 1236 | 家具产品数据与项目数据 |
| X | 1239 | 产品生命周期支持 |
| T | 1240 | 组织类型 |
| T | 1241 | 信息权利 |
| T | 1242 | 组织中的职位 |
| T | 1243 | 经验 |
| T | 1244 | 资格 |
| T | 1245 | 人员类型 |
| T | 1246 | 属性分类 |
| X | 1247 | 分类 |
| X | 1248 | 产品分解 |
| T | 1249 | 活动方法赋值 |
| T | 1250 | 附件槽位 |
| T | 1251 | 接口 |
| T | 1252 | 概率 |
| T | 1253 | 条件 |
| T | 1254 | 条件求值 |
| T | 1255 | 状态定义 |
| T | 1256 | 观测状态 |
| T | 1257 | 条件特征化 |
| T | 1258 | 观测 |
| T | 1259 | 按实现的活动 |
| T | 1260 | 方案 |
| T | 1261 | 活动方法实现 |
| O | 1264 | 风险 |
| T | 1265 | 包络 |
| T | 1001 e2 | 外观赋值 |
| T | 1002 | 颜色 |
| T | 1003 | 曲线外观 |
| T | 1004 e2 | 基本几何形状 |
| T | 1005 | 基本拓扑形状 |
| T | 1006 e2 | 基础表示 |
| T | 1007 | 一般曲面外观 |
| T | 1008 | 图层赋值 |
| T | 1009 | 形状外观与图层 |
| T | 1010 | 日期时间 |
| T | 1011 | 人员组织 |
| T | 1012 | 审批 |
| T | 1013 | 人员组织赋值 |
| T | 1014 | 日期时间赋值 |
| T | 1015 | 安全分级 |
| T | 1016 | 产品分类 |
| T | 1017 | 产品标识 |
| T | 1018 | 产品版本 |
| T | 1019 | 产品视图定义 |
| T | 1020 | 产品版本关系 |
| T | 1021 | 标识赋值 |
| T | 1022 | 零件与版本标识 |
| T | 1023 | 零件视图定义 |
| T | 1024 | 产品关系 |
| T | 1025 | 别名标识 |
| T | 1026 | 装配结构 |
| T | 1027 | 情境形状定位 |
| X | 1028 | 几何形状与拓扑 |
| X | 1029 | 边界表示模型 |
| T | 1030 | 属性赋值 |
| X | 1031 | 属性表示 |
| T | 1032 | 形状属性赋值 |
| T | 1033 | 外部模型 |
| X | 1035 | 产品视图定义结构属性 |
| T | 1036 | 独立属性 |
| X | 1037 | 独立属性使用 |
167

===== [原文第 174 页] =====

| 状态 | AM | 标题 |
|---|---|---|
| T | 1038 | 独立属性表示 |
| T | 1039 | 几何验证属性表示 |
| T | 1040 | 过程属性赋值 |
| T | 1041 | 产品视图定义关系 |
| T | 1042 | 工作请求 |
| T | 1043 | 工作单 |
| T | 1044 | 认证 |
| X | 1045 | 实体模型 |
| T | 1046 | 产品替换 |
| T | 1047 | 活动 |
| T | 1049 | 活动方法 |
| T | 1050 | 尺寸公差 |
| T | 1051 | 几何公差 |
| T | 1052 | 默认公差 |
| O | 1053 | 放置基准目标 |
| T | 1054 | 带单位的值 |
| T | 1055 | 零件定义关系 |
| T | 1056 | 配置项 |
| T | 1057 | 有效性 |
| T | 1058 | 配置有效性 |
| T | 1059 | 有效性应用 |
| T | 1060 | 产品概念标识 |
| T | 1061 | 项目 |
| T | 1062 | 合同 |
| T | 1063 | 产品出现 |
| T | 1064 | 事件 |
| T | 1065 | 时间区间 |
| X | 1066 | 构造实体几何 |
| O | 1067 | 二维构造实体几何 |
| T | 1068 | 三维构造实体几何 |
| X | 1069 | 平面片边界表示模型 |
| T | 1070 | 类 |
| T | 1071 | 活动类 |
| X | 1072 | 活动或状态空间 |
| O | 1073 | 行为 |
| T | 1074 | 属性条件 |
| O | 1075 | 属性持有的有效性 |
| O | 1076 | 产品特征空间 |
| T | 1077 | 产品类 |
| O | 1078 | 结构分析属性字典 |
| O | 1079 | 属性分布 |
| T | 1080 | 属性空间 |
| O | 1081 | 复合属性空间 |
| O | 1082 | 状态 |
| O | 1083 | 分布映射 |
| O | 1084 | 产品活动与状态空间参数化 |
| T | 1085 | 属性标识 |
| O | 1086 | B 样条函数 |
| O | 1087 | 初等函数字典 |
| O | 1088 | 外部定义数学值 |
| O | 1089 | 线性函数 |
| O | 1090 | 数学函数 |
| T | 1091 | 数学空间 |
| T | 1092 | 数学值 |
| O | 1093 | 形状定义函数 |
| O | 1094 | 表格函数 |
| O | 1095 | 网格 |
| O | 1096 | 网格函数 |
| O | 1097 | 结构化网格 |
| O | 1098 | 非结构化网格 |
| T | 1099 | 独立属性定义 |
| O | 1100 | 属性持有的统计与概率 |
| T | 1266 | 资源管理 |
| T | 1267 | 所需资源 |
| T | 1268 | 资源项 |
| T | 1269 | 按实现的资源 |
| T | 1270 | 报文 |
| T | 1271 | 状态特征化 |
| T | 1272 | 活动特征化 |
| T | 1273 | 资源属性赋值 |
| T | 1274 | 概率分布 |
| T | 1275 | 外部类 |
| T | 1276 | 位置 |
| T | 1277 | 位置赋值 |
| T | 1278 | 产品组 |
| X | 1279 | 环境 |
| T | 1280 | 所需资源特征化 |
| T | 1281 | 资源项特征化 |
| T | 1282 | 资源管理特征化 |
| T | 1283 | 按实现的资源特征化 |
| X | 1284 | 含资源的活动方法 |
| T | 1285 | 工作请求特征化 |
| T | 1286 | 工作单特征化 |
| T | 1287 | AP239 活动记录 |
| T | 1288 | 管理资源信息 |
| T | 1289 | AP239 管理资源信息 |
| T | 1290 | 文档管理 |
| T | 1291 | PLIB 类引用 |
| T | 1292 | AP239 产品定义信息 |
| T | 1293 | AP239 零件定义信息 |
| T | 1294 | 接口生命周期 |
| T | 1295 | AP239 属性 |
| T | 1296 | 条件求值特征化 |
| T | 1297 | AP239 文档管理 |
| T | 1298 | 活动方法特征化 |
| X | 1299 | 活动方法实现特征化 |
| T | 1300 | 工作输出 |
| T | 1301 | 工作输出特征化 |
| X | 1302 | 任务分派 |
| X | 1303 | AP239 活动与资源管理 |
| X | 1305 | 含资源的活动 |
| T | 1306 | AP239 任务规范配资源 |
| T | 1307 | AP239 工作定义 |
| T | 1340 | 名称赋值 |
| T | 1341 | 泛型表达式 |
| T | 1342 | 表达式 |
| T | 1343 | 产品放置 |
| T | 1344 | 数值接口 |
| T | 1345 | 项定义结构 |
| T | 1346 | 数值函数 |
| T | 1347 | 二维线框 |
| T | 1348 | 需求管理 |
| T | 1349 | 不完整数据引用机制 |
| T | 1350 | 惯性特性 |
| D | 1351 | 目录数据信息 |
| D | 1352 | 目录数据信息与形状表示 |
| D | 1353 | 参数化目录数据信息 |
| D | 1354 | 家具室内装饰 |
| D | 1355 | 参数化目录数据与形状表示 |
| X | 1356 | 家具目录与室内设计 |
| T | 1357 | 所选项 |
| T | 1358 | 位置赋值特征化 |
| O | 1359 | 论证特征化 |
168

===== [原文第 175 页] =====

| 状态 | AM | 标题 |
|---|---|---|
| O | 1360 | 带注释的呈现 |
| T | 1101 | 产品属性特征定义 |
| T | 1102 | 装配特征定义 |
| O | 1361 | 关联注释 |
| T | 1103 | 产品类别 |
| O | 1362 | 尺寸与公差标注 |
| T | 1104 | 规定产品 |
| O | 1364 | 事件赋值 |
| T | 1105 | 多语言 |
| O | 1365 | 时间区间赋值 |
| T | 1106 | 扩展度量表示 |
| D | 1366 | 标记文本表示 |
| X | 1107 | 产品管理数据 |
| O | 1367 | 文本表达式表示 |
| T | 1108 | 基于规范的配置 |
| O | 1368 | 文档顺序 |
| T | 1109 | 备选方案 |
| O | 1369 | 二进制表示 |
| T | 1110 | 表面状态 |
| O | 1370 | 数据结构表示 |
| T | 1111 | 带属性的分类 |
| O | 1371 | 基于状态的行为 |
| T | 1112 | 规范控制 |
| T | 1113 | 组 |
| O | 1433 | 项目管理 |
| T | 1114 | 分类赋值 |
| O | 1434 | 项目管理资源信息 |
| T | 1115 | 零件集合 |
| O | 1435 | 组织结构 |
| T | 1116 | PDM 材料方面 |
| O | 1436 | 项目分解 |
| T | 1118 | 度量表示 |
| O | 1437 | 进度计划 |
| O | 1119 | 构造历史 |
| O | 1438 | 工作结构 |
| O | 1120 | 配置控制三维设计连接器 |
| O | 1439 | 项目管理—管理资源信息连接器 |
| T | 1121 | 文档与版本 |
| O | 1440 | 项目管理—项目管理资源信息连接器 |
| T | 1122 | 文档赋值 |
| T | 1123 | 文档定义 |
| T | 1124 | 文档结构 |
| O | 1441 | 项目管理—组织结构连接器 |
| X | 1125 | 文件属性 |
| O | 1442 | 项目管理—项目分解连接器 |
| T | 1126 | 文档属性 |
| O | 1443 | 项目管理—进度计划结构连接器 |
| T | 1127 | 文件标识 |
| O | 1444 | 项目管理—工作结构连接器 |
| T | 1128 | 外部项标识赋值 |
| O | 1445 | 信息包 |
| T | 1129 | 外部属性 |
| O | 1446 | 系统需求 |
| T | 1130 | 派生形状元素 |
| O | 1447 | 系统需求连接器 |
| O | 1448 | 系统行为 |
| T | 1131 | 构造几何 |
| O | 1449 | 系统行为连接器 |
| @ | 1132 | 关联文本 |
| O | 1450 | 系统结构 |
| T | 1133 | 单零件表示 |
| T | 1134 | 产品结构 |
| O | 1451 | 系统结构连接器 |
| O | 1135 | 工作管理 |
| O | 1452 | 需求分类 |
| T | 1136 | 文本外观 |
| O | 1453 | 基于功能的行为 |
| O | 1137 | 简化编目 |
| O | 1454 | 转换输入输出 |
| T | 1140 | 需求标识与版本 |
| O | 1455 | 转换次序 |
| O | 1456 | 次序条件 |
| T | 1141 | 需求视图定义 |
| O | 1457 | 共享资源 |
| T | 1142 | 需求视图定义关系 |
| O | 1459 | 输入输出 |
| T | 1143 | 建筑组件 |
| O | 1460 | 需求模型赋值 |
| T | 1144 | 建筑物件 |
| T | 1145 | 建筑结构 |
| O | 1461 | 系统风险连接器 |
| T | 1146 | 建筑中的位置 |
| O | 1462 | 时长关系 |
| T | 1147 | 制造配置有效性 |
| O | 1463 | 转换 |
| O | 1464 | 用户定义属性 |
| T | 1151 | 功能数据 |
| O | 1465 | 工作草案 系统工程 |
| X | 1152 | 结构与分类 |
| O | 1466 | 计划管理 |
| O | 1153 | 工厂系统功能数据与简图表示 |
| O | 1467 | 风险管理 |
| O | 1154 | 工厂系统功能数据 |
| O | 1468 | 外部基于状态的行为模型 |
| T | 1156 | 产品结构与分类 |
| O | 1469 | 基础状态定义 |
| T | 1157 | 产品结构类 |
| O | 1470 | 参数值规范 |
| T | 1158 | 产品构成类 |
| O | 1471 | 基于状态的行为表示 |
| T | 1159 | 产品连接类 |
| O | 1472 | 一般模型参数 |
| T | 1160 | 产品包含类 |
| O | 1473 | 描述赋值 |
| T | 1161 | 产品参与连接类 |
| O | 1474 | 分析赋值 |
| T | 1162 | 产品库类 |
| O | 1475 | 分析特征化 |
| T | 1163 | 个体产品结构 |
| O | 1476 | 分析标识 |
| T | 1164 | 作为个体的产品 |
| O | 1477 | 系统建模 |
| T | 1165 | 个体产品参与连接 |
| O | 1478 | 外部功能模型 |
| T | 1166 | 个体产品构成 |
| O | 1479 | 扩展任务元素 |
| T | 1167 | 个体产品连接 |
| O | 1480 | 任务元素 |
169
===== [原文第 176 页] =====

| 状态 | AM | 标题 |
|---|---|---|
| T | 1168 | 个体产品包含 |
| T | 1169 | 活动结构与分类 |
| O | 1481 | 行为视图定义 |
| T | 1170 | 活动结构类 |
| O | 1482 | 行为标识与版本 |
| O | 1483 | 行为描述赋值 |
| T | 1171 | 活动构成类 |
| O | 1484 | 系统标识与版本 |
| T | 1172 | 活动连接类 |
| O | 1485 | 系统视图定义 |
| T | 1173 | 活动参与类 |
| O | 1486 | 决策支持 |
| T | 1174 | 活动库类 |
| O | 1487 | 权衡研究 |
| T | 1175 | 个体活动结构 |
| O | 1488 | 验证与确认 |
| T | 1176 | 个体活动 |
| O | 1489 | 问题管理 |
| T | 1177 | 个体活动构成 |
| O | 1490 | 问题 |
| T | 1178 | 个体活动连接 |
| T | 1179 | 个体活动参与 |
| T | 1501 | 基于边的线框 |
| O | 1180 | 文档结构与分类 |
| T | 1502 | 基于壳的线框 |
| T | 1507 | 几何边界曲面 |
| O | 1181 | 文档库类 |
| T | 1509 | 流形曲面 |
| O | 1182 | 文档类 |
| T | 1510 | 几何边界线框 |
| O | 1183 | 文档构成类 |
| T | 1511 | 拓扑边界曲面 |
| O | 1184 | 按实现的文档 |
| T | 1512 | 平面片边界表示 |
| O | 1185 | 个体文档构成 |
| T | 1514 | 高级边界表示 |
| O | 1186 | 人员角色与分类 |
| O | 1187 | 人员库类 |
| T | 1188 | 人员类 |
| O | 1189 | 组织中人员角色类 |
| O | 1190 | 按实现的人员 |
| O | 1191 | 组织中个体人员的角色 |
| O | 1192 | 组织结构与分类 |
| O | 1193 | 组织库类 |
| O | 1194 | 组织类 |
| O | 1195 | 组织构成类 |
| O | 1196 | 按实现的组织 |
| O | 1197 | 个体组织构成 |
| T | 1198 | 属性与属性赋值 |
| T | 1199 | 属性持有 |
| T | 1203 | 简图与符号化 |
| T | 1204 | 简图图纸 |
| T | 1205 | 简图元素 |
| T | 1206 | 制图注释 |
| T | 1207 | 图纸结构与管理 |
| T | 1208 | 简图元素库 |
| T | 1209 | 以简图元素符号化 |
| T | 1210 | 集合论 |
| T | 1211 | 关系基数 |
| T | 1212 | 分类 |
| T | 1213 | 参考数据库 |
| T | 1214 | 系统分解 |
| T | 1215 | 物理分解 |
| T | 1216 | 功能分解 |
| T | 1217 | 区域分解 |
| T | 1218 | 混合分解 |
STEP AP210 模块
| 状态 | AM | 标题 |
|---|---|---|
| D | 1601 | 改装的封装 |
| D | 1602 | 改装的零件 |
| D | 1603 | 分析模型 |
| D | 1604 | AP210 装配功能接口需求 |
| D | 1605 | AP210 装配功能需求 |
| D | 1606 | AP210 装配物理设计 |
| D | 1607 | AP210 装配物理接口需求 |
| D | 1608 | AP210 装配物理需求 |
| D | 1609 | AP210 装配需求分配 |
| D | 1610 | AP210 装配技术约束 |
| D | 1691 | 接口元件 |
| D | 1692 | 焊盘 |
| D | 1693 | 叠层二维形状 |
| D | 1694 | 叠层三维形状 |
| D | 1695 | 叠层互连模块二维设计 |
| D | 1696 | 叠层互连模块三维设计 |
| D | 1697 | 叠层互连模块三维形状 |
| D | 1698 | 叠层互连模块设计 |
| D | 1699 | 含设计意图修改的叠层互连模块设计 |
| D | 1700 | 含印制元件设计的叠层互连模块 |
170

===== [原文第 177 页] =====

| 状态 | AM | 标题 |
|---|---|---|
| D | 1611 | AP210 基于连接区的模型提取设计 |
| D | 1612 | AP210 器件功能与物理特征化 |
| D | 1701 | 布局宏定义 |
| D | 1613 | 物理单元非平面设计视图 |
| D | 1702 | 流形子曲面 |
| D | 1614 | AP210 功能分解 |
| D | 1703 | 模型参数 |
| D | 1615 | AP210 功能需求分配 |
| D | 1704 | 网络功能设计视图 |
| D | 1616 | AP210 功能规范 |
| D | 1705 | 功能使用视图 |
| D | 1617 | AP210 互连设计 |
| D | 1706 | 非特征形状元素 |
| D | 1618 | AP210 微波互连设计 |
| D | 1707 | 封装 |
| D | 1619 | AP210 互连功能需求 |
| D | 1708 | 封装连接器模型 |
| D | 1620 | AP210 互连物理需求 |
| D | 1709 | 封装零件白盒模型 |
| D | 1621 | AP210 互连需求分配 |
| D | 1710 | 封装零件黑盒模型 |
| D | 1622 | AP210 互连技术约束 |
| D | 1711 | 零件外部引用 |
| D | 1623 | AP210 叠层装配设计 |
| D | 1712 | 零件特征功能 |
| D | 1624 | AP210 封装功能与物理特征化 |
| D | 1713 | 零件特征分组 |
| D | 1625 | AP210 封装零件白盒模型 |
| D | 1714 | 零件特征位置 |
| D | 1626 | AP210 物理单元物理特征化 |
| D | 1715 | 零件出现 |
| D | 1627 | AP210 印制零件功能与物理特征化 |
| D | 1716 | 零件模板二维形状 |
| D | 1628 | AP210 产品数据管理 |
| D | 1717 | 零件模板三维形状 |
| D | 1629 | AP210 产品需求分配 |
| D | 1718 | 零件模板扩展 |
| D | 1630 | AP210 产品规则 |
| D | 1719 | 零件模板非平面形状 |
| D | 1720 | 带参数的零件模板形状 |
| D | 1631 | 二维区域 |
| D | 1721 | 物理元件特征 |
| D | 1722 | 物理布局模板 |
| D | 1632 | 装配二维形状 |
| D | 1723 | 物理节点需求到实现元件的分配 |
| D | 1633 | 装配三维形状 |
| D | 1724 | 物理单元二维设计视图 |
| D | 1634 | 装配元件放置需求 |
| D | 1725 | 物理单元三维设计视图 |
| D | 1635 | 装配功能接口需求 |
| D | 1726 | 物理单元二维形状 |
| D | 1636 | 装配模块设计 |
| D | 1727 | 物理单元三维形状 |
| D | 1637 | 装配模块宏定义 |
| D | 1728 | 物理单元设计视图 |
| D | 1638 | 含二维电缆元件的装配模块 |
| D | 1729 | 物理单元互连定义 |
| D | 1639 | 含三维电缆元件的装配模块 |
| D | 1730 | 带参数的物理单元形状 |
171

===== [原文第 178 页] =====

| 状态 | AM | 标题 |
|---|---|---|
| D | 1640 | 含宏元件的装配模块 |
| D | 1731 | 二维构造实体几何 |
| D | 1641 | 含子装配的装配模块 |
| D | 1732 | 物理单元使用视图 |
| D | 1642 | 装配模块使用视图 |
| D | 1733 | 计划特性 |
| D | 1643 | 含互连元件的装配模块 |
| D | 1734 | 预定义基准符号 |
| D | 1644 | 含电缆元件的装配模块 |
| D | 1735 | 预定义基准二维符号 |
| D | 1645 | 含封装连接器元件的装配模块 |
| D | 1736 | 预定义基准三维符号 |
| D | 1646 | 装配形状 |
| D | 1737 | 印制物理布局模板 |
| D | 1647 | 装配物理接口需求 |
| D | 1738 | 产品标识扩展 |
| D | 1648 | 装配物理需求分配 |
| D | 1739 | 生产规则 |
| D | 1649 | 装配技术 |
| D | 1740 | 需求分解 |
| D | 1650 | 裸芯片 |
| D | 1741 | 顺序叠层装配设计 |
| D | 1742 | 形状组合 |
| D | 1651 | 基本曲线 |
| D | 1743 | 形状参数 |
| D | 1652 | 基本几何 |
| D | 1744 | 屏蔽 |
| D | 1653 | 电缆 |
| D | 1745 | 信号 |
| D | 1654 | 特性 |
| D | 1746 | 软件 |
| D | 1655 | 化学物质 |
| D | 1747 | 规范文档 |
| D | 1656 | 元件分组 |
| D | 1748 | 层非平面形状 |
| D | 1657 | 元件特征 |
| D | 1749 | 样式化曲线 |
| D | 1658 | 连接性到物理网络的分配 |
| D | 1750 | 文本表示 |
| D | 1659 | 曲线扫掠实体 |
| D | 1660 | 基于基准差的模式 |
| D | 1751 | 测试需求分配 |
| D | 1752 | 热网络定义 |
| D | 1661 | 设计管理 |
| D | 1753 | 带单位的值扩展 |
| D | 1662 | 设计特定赋值到装配使用视图 |
| D | 1754 | 过孔元件 |
| D | 1663 | 设计特定赋值到互连使用视图 |
| D | 1755 | 物理连接性定义 |
| D | 1664 | 器件标记 |
| D | 1756 | 导电材料方面 |
| D | 1665 | 电气网络定义 |
| D | 1757 | 测试选择产品 |
| D | 1666 | 扩展几何公差 |
| D | 1758 | 产品概念中的约定性使用 |
| D | 1667 | 扩展基本几何形状 |
| D | 1759 | AP210 基于基准差的模型定义 |
| D | 1668 | 制造接合 |
| D | 1760 | 预定义产品数据管理特化 |
| D | 1669 | 制造需求 |
| O | 1761 | 信息产品 |
| D | 1670 | 制造技术 |
| O | 1762 | 一般产品出现 |
| O | 1763 | 一体化屏蔽 |
| D | 1671 | 特征与连接区 |
| O | 1764 | 形状特征 |
| D | 1672 | 填充区样式 |
| O | 1765 | 可特征化对象 |
| D | 1673 | 边形状特征 |
| D | 1674 | 功能到零件的赋值 |
| D | 1675 | 功能分解到装配设计 |
| D | 1676 | 功能分解到设计 |
| D | 1677 | 功能分解到互连设计 |
| D | 1678 | 带节点表示的功能分解到封装映射 |
| D | 1679 | 功能规范 |
| D | 1680 | 功能单元需求分配 |
| D | 1681 | 一般材料方面 |
| D | 1682 | 互连二维形状 |
| D | 1683 | 互连三维形状 |
| D | 1684 | 互连模块连接布线 |
| D | 1685 | 互连模块到装配模块的关系 |
| D | 1686 | 互连模块使用视图 |
| D | 1687 | 含宏的互连模块 |
| D | 1688 | 互连非平面形状 |
| D | 1689 | 互连物理需求分配 |
| D | 1690 | 互连放置需求 |
图例：TS 状态
0-10 =O=提案→批准投票
10-20=A=NP 投票散发→NP 批准
20-60=D=DTS 开发→注册为 TS
@ 在 ISO，已批准出版
>60 =T=TS 已出版
98 =X=项目撤销
jgnell，1989 年 10 月 23 日；修订 2002-11-08。来源：ISO 10303 编辑委员会。在线：http://www.nist.gov/sc5/soap/
更改 1. 2004-06-20/jpbrazy 将 SOAP 逆向工程为 MS Word 源文件，以便链接到 SC4ONLINE 项目文件夹。
更改 2. 2006-05-05/jpbrazy——状态更新至 2006-03-31
172

===== [原文第 179 页] =====

10.4 附录 D——ISO 14649 各部分的范围
ISO 14649——计算机数字控制（CNC）的数据模型
（ISO 14649 各部分正在 ISO TC184/SC1 中开发）
ISO/DIS 14649-1 概述与基本原理
计算机数字控制器的数据模型。概述与基本原理。
ISO/DIS 14649-10 通用过程数据
ISO 14649 的本部分规定了所有机加工技术中 NC 编程通常需要的过程数据。这些数据元素描述计算机数字控制器与编程系统（即 CAM 系统或车间现场编程系统）之间的接口。数字控制器的程序在编程系统上创建。该程序包括几何信息和工艺信息。它可以借助 ISO 14649 的本部分与各技术专用部分（ISO 14649-11 等）一起描述。ISO 14649 的本部分提供程序执行顺序的控制结构，主要是工作步骤的顺序及相关的机床功能。
ISO 14649 本部分定义的"machining_schema"包含对不同技术（如铣削、车削、磨削）普遍相关的数据类型定义。非铣削技术（如车削、EDM 等）的特征将在技术专用部分（如车削的 ISO 14649-12、EDM 的 ISO 14649-13 以及木材与玻璃轮廓切割的 ISO 14649-14）出版时引入。它包括工件定义、包含可能被多种技术引用的特征的特征目录、通用可执行对象以及操作定义的基础。不包括在该模式中的是几何项和表示（从 ISO 10303 的通用资源引用）以及技术专用定义（在 ISO 14649 的单独部分中定义）。
ISO 14649 的本部分不能单独使用。实现还需要至少一个技术专用部分（如铣削的 ISO 14649-11、车削的 ISO 14649-12）。此外，该模式使用与 ISO 10303-224 和 ISO 10303-214 类似的机加工特征。过程数据的描述使用 ISO 10303-11 定义的 EXPRESS 语言。数据的编码使用 ISO 10303-21。
ISO/DIS 14649-11——铣削过程数据
ISO 14649-11 的目的是：
• 重建向车间现场传输 NC 数据的公认标准！
• 为精细的高速 NC 切削操作提供基于样条的运动控制数据
• 避免中间数据格式（CLDATA）
• 提供在机床控制器上轻松修改 NC 数据所需的全部数据
• 以"工作步骤"取代旧的"M 和 G"代码
ISO 14649 的本部分规定了作为铣削过程数据所需的数据元素
173

===== [原文第 180 页] =====

ISO 14649 的本部分规定了作为铣削过程数据所需的技术专用数据元素。
它与 ISO 14649-10 所述的通用过程数据一起，描述铣削用计算机数字控制器与编程系统（即 CAM 系统或车间现场编程系统）之间的接口。它可用于所有类型机床上的铣削操作，无论是铣床、加工中心，还是具备铣削能力的动力刀具车床。本部分的范围不包括任何其他技术，如车削、磨削或 EDM。这些技术将在 ISO 14649 的后续部分中描述。
本部分 ISO 14649 所描述的 milling_schema 的主题，是定义表示铣削与钻孔机加工过程的技术专用数据类型。这既包括自由曲面铣削，也包括棱柱形工件的铣削（也称 2½D 铣削）。不包括在该模式中的是几何项、表示、制造特征、可执行对象以及所有技术共用的基类。它们从 ISO 10303 的通用资源和 ISO 14649-10 引用。过程数据的描述使用 ISO 10303-11 定义的 EXPRESS 语言。数据的编码使用 ISO 10303-21。
超出范围：
• 车削
• 磨削
• EDM
ISO 14649 本部分的范围不包括任何其他技术（如车削、磨削或 EDM）的刀具。这些技术的刀具将在 ISO 14649 的后续部分中描述。
ISO/NWI 14649-12 车削过程数据
（该部分的范围与第 11 部分类似，只是将针对回转类零件。）
ISO/DIS 14649-111 铣削刀具
ISO 14649 的本部分规定了作为铣削刀具所需的数据元素。它们与铣削过程数据 ISO 14649-11 配合使用。这些数据元素可用作从若干铣削和钻孔类刀具中选择其一的判据，而不是描述某把具体刀具的完整信息。因此，省略可选属性可给控制器更多自由，以便从更大的刀具集中选择。这里假定 NC 可访问数据库中具体刀具的完整描述。
ISO 14649 本部分定义的 milling_tool_schema 用作基础刀具模式，仅包含最重要的信息。其意图是给控制器足够的信息，以选择 NC 程序中规定的刀具。
在 ISO 6983 中，刀具仅用其编号定义（如 T8）。没有给出有关刀具类型或几何的进一步信息。这些信息是刀具装调单（tool set-up sheet）的一部分，随 NC 程序一起提供给机床。刀具装调单给出刀具位置（如 8 号刀位）与刀具类型（如"钻头 4 mm"）之间的关系。
174

===== [原文第 181 页] =====

本刀具单信息相对 ISO 14649-11 的处理方式是：把上述刀具装调单中所包含的信息纳入 NC 程序。因此，需要纳入刀具描述的最重要的信息是：
• 刀具类型
• 刀具几何
• 预期刀具寿命
刀具模式不包括属于刀具数据库的信息。刀具数据库与机床和刀具本身相关，但独立于 NC 程序。这意味着下列数据类型之类的数据不包括在刀具模式中：
- 规范性刀具寿命
- 换刀装置中的刀具位置
刀具模式不包括有关刀柄和刀具组装件的信息。
重要的是要理解，本部分所用的所有长度度量类型都不是带公差的长度度量类型，因为它们用于描述制造工件所需的刀具，而不是机床上现有刀具的实际尺寸。必须由刀具管理部门根据实际刀具尺寸和特征公差来选择真实的刀具。
ISO 14649 本部分及 ISO 14649-10 中刀具描述的总体结构与 ISO/DIS 13399-1 相同。刀具本体及其几何的许多定义引用自 NIST 刀具模型。[NISTIR5707:Modeling of Manufacturing Resource Information, July,1995]
超出范围
ISO 14649 本部分的范围不包括任何其他技术（如车削、磨削或 EDM）的刀具。这些技术的刀具将在 ISO 14649 的后续部分中描述。
ISO/NWI 14649-112 车削刀具
（该部分的范围与第 111 部分类似，只是将针对回转类零件。）
175
