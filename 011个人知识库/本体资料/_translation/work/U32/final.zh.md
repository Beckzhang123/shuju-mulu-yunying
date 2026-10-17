# OBO Foundry 2021 现状（Database）

> 原文：OBO Foundry in 2021 (Database).pdf ｜ 来源：Database（Oxford University Press），2021，2021(0): 1–9 ｜ 原文页数：9 页
> （译注：原文为双栏排版，文本提取时两栏文字逐行交错，译文已按原文栏目顺序复原为单栏阅读顺序；第 5–6 页的表 2 在原文中为旋转排版，其提取文字呈镜像反序，译文已据原文还原为正序。）

===== [原文第 1 页] =====

Database，2021，2021(0)，1–9
DOI：https://doi.org/10.1093/database/baab069
原创论文（Original article）

OBO Foundry in 2021：将开放数据原则操作化以评估本体

Rebecca Jackson1、Nicolas Matentzoglu2、James A. Overton3、Randi Vita4、James P. Balhoff5、Pier Luigi Buttigieg6、Seth Carbon7、Melanie Courtot8、Alexander D. Diehl9、Damion M. Dooley10、William D. Duncan7、Nomi L. Harris7、Melissa A. Haendel11、Suzanna E. Lewis7、Darren A. Natale12、David Osumi-Sutherland8、Alan Ruttenberg9、Lynn M. Schriml13、Barry Smith9、Christian J. Stoeckert Jr.14、Nicole A. Vasilevsky11、Ramona L. Walls15、Jie Zheng14、Christopher J. Mungall7,\* 与 Bjoern Peters4,\*

1 Bend Informatics LLC，20770 Double Peaks Drive，Bend，OR 97701，USA
2 Semanticly，71-75 Shelton Street，London WC2H 9JQ，UK
3 Knocean Inc.，2-107 Quebec Ave.，Toronto，ON M6P 2T3，Canada
4 拉霍亚免疫学研究所（La Jolla Institute for Immunology），9420 Athena Cir，La Jolla，CA 92037，USA
5 北卡罗来纳大学文艺复兴计算研究所（Renaissance Computing Institute），100 Europa Drive，Suite 540，Chapel Hill，NC 27517，USA
6 阿尔弗雷德·韦格纳研究所（Alfred Wegener Institute），亥姆霍兹极地与海洋研究中心，Am Handelshafen 12，Bremerhaven 27570，Germany
7 劳伦斯伯克利国家实验室环境基因组学与系统生物学部（Lawrence Berkeley National Laboratory），1 Cyclotron Rd.，Berkeley，CA 94720，USA
8 欧洲生物信息学研究所（European Bioinformatics Institute，EMBL-EBI），Wellcome Genome Campus，Hinxton CB10 1SD，UK
9 布法罗大学生物医学信息学系（University at Buffalo），77 Goodell St，Buffalo，NY 14203，USA
10 西蒙弗雷泽大学传染病基因组学与"同一健康"中心（Simon Fraser University），8888 University Dr，Burnaby，BC V5A 1S6，Canada
11 科罗拉多大学医学院生物化学与分子遗传学系（University of Colorado School of Medicine），PO Box 6511，Aurora，CO 80045，USA
12 乔治城大学医学中心生物化学与分子细胞生物学系（Georgetown University Medical Center），2115 Wisconsin Avenue NW，Washington，DC 20007，USA
13 马里兰大学医学院（University of Maryland），655 W Baltimore St S，Baltimore，MD 21201，USA
14 宾夕法尼亚大学佩雷尔曼医学院遗传学系与生物医学信息学研究所（University of Pennsylvania），3400 Civic Center Blvd，Philadelphia，PA 19104，USA
15 关键路径研究所（Critical Path Institute），1730 E River Rd #200，Tucson，AZ 85718，USA
\* 通讯作者：Tel：+510-486-4170；Fax：+510-486-4229；Email：cmungall@gmail.com
通信亦可寄送至 Bjoern Peters。Tel：+858/752-6914；Fax：+858/752-6987；Email：bpeters@lji.org

引文信息：Jackson, R.C., Matentzoglu, N., Overton, J.A. et al. OBO Foundry in 2021: operationalizing open data principles to evaluate ontologies. Database (2021) Vol. 2021: article ID baab069; DOI: https://doi.org/10.1093/database/baab069

**摘要**

生物学本体（ontology）被用于组织、管护（curate）和解读生物学实验所产生的海量数据。在使用单一本体时这一做法效果良好，但集成多个本体时可能出现问题，因为它们各自独立开发，可能导致互不相容。开放生物与生物医学本体（Open Biological and Biomedical Ontologies，OBO）Foundry 的创立正是为了解决这一问题：在一组总体原则的指导下，促进本体的开发、协调、应用与共享。实现这些目标的一个挑战在于，OBO 原则最初并未以精确的方式编码，其解读带有主观性。在本文中，我们展示了如何解决这一问题：将 OBO 原则形式化编码为可操作的规则，并实现一整套自动化验证检查和一个仪表盘（dashboard），用以客观评估每个本体对每条原则的合规性（compliance）。这项工作需要投入大量精力对全部本体的元数据（metadata）进行重新管护，并与各利益相关方（stakeholder）逐一协调。我们已将这些检查应用于 OBO 全部本体套件，揭示了各个本体需要作出哪些改变才能符合我们的原则。我们的工作展示了一个规模可观的联邦式共同体如何依据客观标准加以组织和评估，从而帮助提升整体质量与互操作性——这对于 OBO 项目的存续以及实现数据可发现（Findable）、可访问（Accessible）、可互操作（Interoperable）、可重用（Reusable）（FAIR）的总体目标至关重要。

数据库网址：http://obofoundry.org/

**引言**

生物学实验所产生的数据，其数量与复杂度正以前所未有的速度增长。本体被用来组织、注释和分析这些数据，并协调关键生物学知识库中所捕捉的丰富而多样的信息（1）。研究人员面临的一大挑战是大量彼此重叠的不同本体，它们的质量与完备程度参差不齐，每一个都试图覆盖任一给定兴趣领域的不同侧面。例如，截至 2021 年 4 月，BioPortal（2）收录了超过 800 个本体和近 1000 万个术语（https://bioportal.bioontology.org/）。当我们考虑到许多应用需要"组合"使用多个本体这一事实时，上述挑战变得更加复杂。如果各本体是依据不同原则构建的，它们就无法以模块化、可互操作且连贯一致的方式协同工作。

开放生物与生物医学本体（OBO）项目启动于 2000 年代初，当时共同体显然希望将本体的范围扩展到基因本体（Gene Ontology）之外，以更广泛地应对生物学与生物医学问题（3）。OBO 的设计目的是依据共同的标准和原则来组织和指导本体的开发（4），实现本体的模块化组构，并为技术与科学质量提供保证。其机制之一是一组原则，OBO Foundry 内的所有本体都应遵循这些原则（图 1）。例如，OBO 本体必须是"开放的"、允许重用，且各本体在术语互联方式上应符合共享标准。本稿中提及的任何变更，均相对于 2007 年 OBO Foundry 论文（4）所述原则而言。目前，OBO 由一个由本体维护者与利益相关方组成的志愿团队（"OBO 运营委员会"）治理，即本文的作者们。该团队承担多项职责，包括维护网站、管理原则以及管护本体元数据。

收稿 2021 年 5 月 18 日；修回 2021 年 10 月 5 日；录用 2021 年 10 月 13 日
© 作者（们）2021。由牛津大学出版社出版。
本文为开放获取（Open Access）论文，依据知识共享署名许可协议（https://creativecommons.org/licenses/by/4.0/）发布，该协议允许在任何媒介中不受限制地重用、分发和复制，只要恰当引用原作。

===== [原文第 2 页] =====

2 Database，Vol. 2021，Article ID baab069

[图：图 1 OBO Foundry 所依据原则的示意图，图见原文档]

**图 1.** OBO Foundry 赖以构建的各项原则的示意图。

在本文中，我们描述了将 OBO Foundry 原则操作化的努力。我们与 OBO 各利益相关方密切合作，对原则进行了细化，将它们编纂为可按固定周期自动执行的操作性测试，并实现了一个仪表盘，以矩阵视图指示 OBO 中 150 多个活跃本体各自对每条原则的符合情况，并支持下钻查看完整报告。这项工作涉及大量的共同体努力，需要与每个本体逐一协作，并要求对 OBO 全部本体元数据进行彻底的重新管护。其结果使本体开发者和更广泛的用户共同体都能看到每个本体为达到合规尚需采取的步骤。

**相关工作**

以元数据标准提升本体 FAIR 程度的做法并非 OBO Foundry 独有。过去，业界曾创建"本体元数据词汇表"（Ontology Metadata Vocabulary）以帮助实现"本体的访问与重用"（5）。OBO Foundry 虽未使用该词汇表，但许多概念是共享的，如许可协议、描述和开发者联系方式。在更一般的关联数据（linked data）领域，还有"朋友之词汇表"（Vocabulary of a Friend），可用于描述词汇表之间的关系（6）。更近一些，AgroPortal 研究了常见的元数据实践，并利用研究结果构建了一个协调既有实践的新元数据模型（7）。最后，Matentzoglu 等人发布了"报告本体所需最低信息"（Minimum Information for Reporting an Ontology）指南，该指南吸收了 OBO Foundry 原则等多个项目的意见，以促进本体文档的一致性（8）。

===== [原文第 3 页] =====

Database，Vol. 2021，Article ID baab069 3

**表 1. OBO 注册库中收录的最低本体元数据**

| 字段 | 定义 | 示例 | 自动化验证 |
|---|---|---|---|
| **Title（标题）** | 本体的全名 | Ontology for Biomedical Investigations | 必须存在 |
| **id（标识符）** | 本体名称的缩写，用作该本体的排他性命名空间 | Obi | 小写、字母数字、不含空格 |
| **homepage（主页）** | 用户可获取本体信息的网站 | http://obi-ontology.org/ | 必须为 URL 格式 |
| **contact.label（联系人姓名）** | 本体负责人的姓名 | Bjoern Peters | 不得含"@"，且只能有一个标签 |
| **contact.email（联系人邮箱）** | 本体负责人的电子邮件地址 | bpeters@lji.org | 必须为邮箱格式，且只能有一个邮箱 |
| **products.id（产品标识）** | 规范本体文件（id.owl）的名称。其他产品可包括本体子集、桥接文件等 | obi.owl | 强制格式 |
| **description（描述）** | 对本体范围的简明自由文本描述 | An integrated ontology for the description of life science and clinical investigations | 必须存在 |
| **license.label（许可名称）** | 许可协议名称 | CC-BY 4.0 | 必须与 license.url 的标题一致 |
| **license.url（许可链接）** | 许可协议的 URL | https://creativecommons.org/licenses/by/4.0/ | 必须为 URL 格式 |
| **activity status（活动状态）** | 指示本体的开发状态 | active | 必须为 'active'、'inactive' 或 'orphaned' 之一 |
| **obsoletion status（废弃状态）** | 指示本体是否已被原开发者声明废弃 | false | 必须为 'true' 或 'false' |

**结果**

**在 OBO 注册库中捕获一致的本体元数据**

对于每个本体项目，OBO 考虑两个信息来源：本体本身，以及本体维护者提供并存储在 OBO 注册库（http://obofoundry.org/）中的元数据。将来，把全部元数据都放入本体文件本身或许更好，但我们目前认为有必要使用两个相互分离的资源，理由如下：

1. 识别本体的最新版本。
2. 提供关于本体如何纳入注册库的细节，这些细节并非关于本体文件制品本身的细节。
3. 允许在无须发布新版本本体的情况下更改联系人（或其他元数据）。

为了在 OBO 各本体之间自动评估原则，我们首先希望确保 OBO 注册库条目准确且一致地捕获表 1 所列的最低信息。这些元数据是 OBO Foundry 维护者认为帮助用户访问和重用本体所必需的最低要求，包括诸如本体标题和联系人等基本细节。正如 2020 年 FAIRsFAIR"语义制品最低元数据模式"研讨会的一项调查（9）所指出的，在搜索和选择本体时，参与者既想知道本体是否"被积极维护"，也想获得其"自然语言描述"。这两点分别体现为我们最低模型中的 'activity status' 与 'description'。许多注册库元数据文件还包含该调查中提及的其他条目，如领域（domain）、用途（uses）和问题跟踪器（issue tracker）。

OBO 注册库已从最初十几个本体的简短清单，成长为一个覆盖 150 多个活跃项目的全面元数据资源。为确保 OBO 注册库中的信息保持最新，我们向每个本体所登记的联系人发送了电子邮件。若未获回复，我们会动用私人关系，并在 PubMed 和 Google 上检索，尽力寻找替代联系人。当我们在 2018 年启动这项工作时，我们发现 201 个本体中有 145 个处于积极的当前开发状态，5 个仍在使用但未被积极开发，45 个已被废弃，另有 6 个无法确定联系人，从而成为"孤儿"（orphaned）。对于活跃本体，我们请开发者确认并更新 OBO 注册库中的字段，具体包括本体标题、主页、联系人、描述和许可协议。这总共带来了 60 多次 OBO 注册库元数据更新，其中大多数是补充此前缺失的信息。

为确保 OBO 注册库记录随时间推移持续保持最新，我们创建了一个轻量级系统，用于协作式管护和更新这些记录。元数据文件以结构化格式存储于 OBO GitHub 组织内的一个版本控制仓库中。这使得本体维护者和 OBO 核心团队成员都能通过 GitHub 拉取请求（pull request）提出修改建议。这些元数据通过 OBO 注册库网站或以可计算格式（YAML 与 JSON-LD）向共同体公开，并被用于按照新近操作化的原则评估本体。截至 2021 年 5 月，该仓库已有 113 位开发者的 3045 次提交，表明该系统足以供 OBO 共同体广泛使用。这一过程的最终成果，是为每个本体提供了一致且经质量控制的元数据，以及一套确保这些元数据可由共同体轻松保持最新的规程。

===== [原文第 4 页] =====

4 Database，Vol. 2021，Article ID baab069

**为 OBO 本体定义可操作的原则**

我们取 OBO 原本的这组原则，对每一条加以细化，直至得到表述更为清晰的操作规程。这些原则始终被设想为演进性的，多年来不断被重新措辞和扩充。确实，OBO Foundry 中的许多本体违反了其中许多原则。目前，符合全部原则并不是被列入 OBO 本体清单的必要条件。恰恰相反，通过列出对各条原则的符合情况，我们希望促使各团队修改其本体以提高合规性。

例如，OBO 的第一条原则是本体必须"开放"。然而，对于哪些许可条款能够满足这一目标、许可应如何声明，原先并无具体规定。一些本体把许可信息放在其主页上，另一些则将其嵌入本体元数据。经共同体讨论，我们一致同意：若本体使用知识共享署名（Creative Commons Attribution，CC BY）3.0 或更高版本的许可，或通过知识共享 CC0 声明进入公有领域，则在 OBO 的意义上可视为"开放"。这两个选项都符合开放性这一原初原则的精神，且早已被 OBO 大多数本体以及许多共同体项目广泛采用。接着，我们就许可的声明方式达成了一项约定，决定在 OBO 注册库条目中声明许可之外，同时在本体文件元数据中使用被广泛接受的都柏林核心词表（Dublin Core Terms）（10）的 'license' 属性（'dcterms:license'）。这些约定使得"开放"许可的存在性可以在本体文件本身与 OBO 注册库所含信息中都以可计算方式加以检查。

对每条原则沿用同样的流程，表 2 列出了每条原则现在的编码方式：以 ISO 的 MUST/SHOULD 措辞（11）（https://tools.ietf.org/html/rfc2119）给出的原则简明摘要，以及所执行自动化检查的描述。每条原则都链接到更详细的描述，其中包含"目的"（该原则旨在实现什么）、面向本体开发者的"建议"（描述如何最好地符合该原则）、该原则的"实施"示例、展示本体可能如何不符合该原则的"反例"，以及写明人类评审者应在本体中查看什么以判断其是否遵守该原则的"评审标准"。每条原则在公开的 GitHub 仓库（https://github.com/OBOFoundry/OBOFoundry.github.io）上都有一个与其自动化验证相关的议题（issue），用于跟踪后续问题与讨论（表 3）。此外，在每两周一次的电话会议上会持续评审新问题以及更新原则措辞的需要。与此同时，任何人都可以通过在相应 GitHub 议题中添加评论，对这一过程进行异步评论。

**建立本体元数据自动评估框架**

为了半自动化地判定本体合规性，我们实现了一套验证工具套件，其结果通过 OBO 仪表盘展示（http://dashboard.obofoundry.org/dashboard/index.html）。该仪表盘实现了每条原则的可执行程序化表达，以及运行这些检查和交付基于 Web 的报告的框架。仪表盘构建在 ROBOT 软件套件（12）之上，尤其利用了 ROBOT 对本体进行推理和生成详细报告的能力。此外，验证套件还检查 OBO 注册库中每个本体的元数据。例如，经人工管护的 'usages' 标签被用于判定本体是否满足拥有多个独立用户这一标准。

仪表盘结果以网格呈现：每个本体为一行，每条 OBO 原则为一列，每个单元格指示"该本体—该原则"组合的检查结果（图 2）。对每条 OBO 原则，仪表盘链接到（i）该原则的网页，后者又链接到（ii）描述自动化测试的网页，再链接到（iii）该自动化测试的跟踪议题。每个本体都有详细的报告页，在主仪表盘上点击本体 ID 即可访问。报告页给出所遇问题的分类明细以及修复建议。

当仪表盘的初步版本于 2020 年初首次向 OBO 本体维护者发布时，若干维护者随即开始修复仪表盘脚本识别出的问题。具体而言，比较 2019 年 11 月（OBO 仪表盘工作公布之前）与 2020 年 7 月的实验性仪表盘运行结果，我们对仪表盘代码识别的每类错误在引入仪表盘前后作逐对比较，发现报告的错误数量显著减少（P=0.0005，Wilcoxon 检验（13），图 3）。该逐对比较仅限于未配对的数据集，不包括图 3 中"ROBOT Report"或"Ontologies with Errors"的数字。

与此同时，用户报告了自动化验证代码导致假阳性与假阴性结果的问题，这些问题随后被修复，并催生了当前版本仪表盘中实现的更稳健的代码。虽然代码的迭代更新意味着当前的验证问题数量无法与项目启动时相比，但共同体的参与以及在可比较版本之间问题数量的明显下降表明：OBO 本体开发者共同体对仪表盘识别出的问题反应积极，且以透明方式突出问题可以成为解决问题的富有成效的第一步。

如图 4 所示，截至 2021 年 5 月，全部 175 个活跃 OBO Foundry 本体完全符合四条原则："FP02 Common Format（通用格式）"、"FP03 URIs"、"FP11 Locus of Authority（权威所系）"与"FP20 Responsiveness（响应性）"。符合程度最低的原则是"FP06 Textual Definitions（文本定义）"，仅有 19 个本体（约 11%）完全通过该项检查。

注意，"FP20 Responsiveness"于 2021 年 3 月才加入 OBO
===== [原文第 5 页] =====

5 Database，Vol. 2021，Article ID baab069

（译注：下表在原文中为横排旋转表格，此处已按原文内容正序还原为普通表格。）

**表 2. OBO Foundry 原则及其自动化检查**

| 原则 | 摘要 | 自动化检查 |
|---|---|---|
| **Open（开放，FP001）** | 本体必须（MUST）开放可用，供所有人使用，除以下约束外别无条件：(a) 必须注明其来源；(b) 不得改动后以原名或相同标识符再以改动形式分发。（http://obofoundry.org/principles/fp-001-open.html） | 注册库数据条目经 JSON Schema 验证。许可 schema 确保存在许可条目，且该条目具有 URL 和标签。该 schema 还检查许可是否为 CC0 或 CC-BY 许可之一。随后，从本体中检索注释，并检索 'dcterms:license' 注释（若存在）。脚本确保使用的是正确的 'dcterms:license' 属性，并将该许可与注册库许可比较以确保二者一致。注意，目前许多本体因本体文件与注册库元数据之间的不一致而未通过此项检查，但我们仍要求本体符合此原则方可加入 OBO Foundry。 |
| **Common Format（通用格式，FP002）** | 本体以一种被接受的具语法（concrete syntax）以共同的形式语言提供。（http://obofoundry.org/principles/fp-002-format.html） | 使用 OWL API 加载本体。若本体成功加载，即假定其格式良好。 |
| **URI/Identifier Space（URI/标识符空间，FP003）** | 本体中的每个类和关系（属性）都必须具有唯一的 URI 标识符，格式为：基 URI + 在 Foundry 内唯一的前缀 + 局部数字标识符。（http://obofoundry.org/principles/fp-003-uris.html） | 从本体中检索除注释属性（annotation property）外的所有实体 IRI。注释属性因旧式 OBO 子集属性转换的缘故可使用井号标签和单词。所有其他 IRI 均被检查是否处于该本体的命名空间中。若 IRI 以本体命名空间开头，则其下一个字符必须是下划线。该 IRI 还与一个正则表达式模式比对，以检查下划线之后的局部 ID 是否为数字。 |
| **Versioning（版本管理，FP004）** | 本体提供方已为本体版本管理建立了文档化规程，且本体的不同版本均被标记、存储并正式发布。（http://obofoundry.org/principles/fp-004-versioning.html） | 从本体中检索版本 IRI，若找到，则将其与正则表达式模式比对，以判定其是否为日期格式。 |
| **Scope（范围，FP005）** | 本体的范围是其意图覆盖的领域或主题事项的广度。本体必须具有明确定义的范围和符合该范围的内容。（http://obofoundry.org/principles/fp-005-delineated-content.html） | 首先，检查注册库数据中是否有 'domain' 标签。若存在，则将该领域与所有其他本体的领域比较。若该本体与一个或多个其他本体共享领域，我们返回这些本体的清单。 |
| **Textual Definitions（文本定义，FP006）** | 本体为其大多数类（特别是顶层术语）提供文本定义。（http://obofoundry.org/principles/fp-006-textual-definitions.html） | 在本体上运行 ROBOT 'report'。从报告对象中检索以下各项检查的违规计数：重复定义、多重定义和缺失定义。ROBOT 报告会对任何及所有缺失定义发出警告，因此要通过此项检查，本体中的所有术语都必须具有彼此不同的文本定义。 |
| **Relations（关系，FP007）** | 关系应当复用自关系本体（Relations Ontology，RO）。（http://obofoundry.org/principles/fp-007-relations.html） | 将本体中的对象属性与数据属性同现有 RO 属性进行比较。 |
| **Documentation（文档，FP008）** | 本体的拥有者应尽力提供尽可能多的文档。文档应详述本体生命周期特有的不同过程，并面向各种受众（用户或开发者）。（http://obofoundry.org/principles/fp-008-documented.html） | 检查注册库数据中是否有 'homepage' 与 'description' 条目。若主页存在，则检查该 URL 是否可解析（不返回 400 或更高的 HTTP 状态码）。 |

===== [原文第 6 页] =====

6 Database，Vol. 2021，Article ID baab069

**表 2.（续）**

| 原则 | 摘要 | 自动化检查 |
|---|---|---|
| **Documented Plurality of Users（有据可查的多元用户，FP009）** | 本体开发者应以文档说明该本体被多个独立的人或组织使用。（http://obofoundry.org/principles/fp-009-users.html） | 检查注册库数据中是否有 'usages' 条目。 |
| **Commitment to Collaboration（协作承诺，FP010）** | OBO Foundry 的本体开发，与其他许多面向标准的科学活动一样，应以协作方式开展。（http://obofoundry.org/principles/fp-010-collaboration.html） | 无——此项目前无法自动化。该原则不出现在任何仪表盘结果中。 |
| **Locus of Authority（权威所系，FP011）** | 应有一名负责人承担共同体与本体开发者之间的沟通：就所有 Foundry 相关事务与 Foundry 沟通、主持涉及维护的讨论（以顺应科学进展）、并确保所有用户反馈得到处理。（http://obofoundry.org/principles/fp-011-locus-of-authority.html） | 注册库数据条目经 JSON Schema 验证，以确保存在 contact 条目，且该条目具有姓名和电子邮件地址。 |
| **Naming Conventions（命名约定，FP012）** | 本体内的每个实体都必须有唯一标签，且不得有多个标签。所有标签都应使用 'rdfs:label' 属性声明。（http://obofoundry.org/principles/fp-012-naming-conventions.html） | 在本体上运行 ROBOT 'report'。从报告中检索以下各项检查的违规计数：重复标签、多重标签和缺失标签。 |
| **Maintenance（维护，FP016）** | 本体需要反映科学共识的变化，以随时间保持准确。（http://obofoundry.org/principles/fp-016-maintenance.html） | 从本体中检索版本国际化资源标识符（IRI），并与正则表达式模式比对以判定其是否为日期格式。若是，则检索该日期以确保本体的更新及时。虽然定期发布是维护的良好指标，我们意识到这并不必然意味着本体与科学共识保持同步。目前，我们尚无方法按此原则的书面表述对其完全验证。 |
| **Responsiveness（响应性，FP020）** | 本体开发者必须提供以建议和请求形式供共同体参与的渠道。（http://obofoundry.org/principles/fp-020-responsiveness.html） | 检查注册库数据中是否有 'tracker' 条目。 |

===== [原文第 7 页] =====

Database，Vol. 2021，Article ID baab069 7

**表 3. OBO Foundry 原则及其自动化验证讨论的 GitHub 议题**

| 原则 | 自动化验证 GitHub 议题 |
|---|---|
| Open | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1019 |
| Common Format | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1018 |
| URI/Identifier Space | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1017 |
| Versioning | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1016 |
| Scope | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1015 |
| Textual Definitions | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1010 |
| Relations | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/981 |
| Documentation | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1009 |
| Documented Plurality of Users | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1008 |
| Commitment to Collaboration | 无——该原则目前无法自动验证 |
| Locus of Authority | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1007 |
| Naming Conventions | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1006 |
| Maintenance | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/1020 |
| Responsiveness | https://github.com/OBOFoundry/OBOFoundry.github.io/issues/959 |

[图：图 2 OBO 仪表盘（截断显示），图见原文档]

**图 2.** OBO 仪表盘（截断显示）。各行代表 OBO 本体（此处按字母顺序显示前 15 个），各列为 OBO 原则。最后一列"Summary（汇总）"显示本体是否通过了全部测试。点击最左列的本体 ID 可进入详细报告页。

Foundry，因此图 3 中的数字不包含该项检查。此外，图 3 给出的是 2019 年 11 月与 2020 年 7 月两次运行期间均处于活跃状态的 223 个 OBO Foundry 本体的结果，而图 4 仅包含 2021 年 5 月运行时活跃本体的结果。

**讨论**

科学共同体历来依赖通过论文发表或个人交流来共享数据。近年制定的 FAIR 原则（14）阐明了共享数据要达到可发现、可访问、可互操作、可再现所需的条件。FAIR 的一项关键要求是使用可跨项目重用的词汇表，这与 OBO 项目的初始目标一致——后者比 FAIR 原则的提出早了十余年。因此，OBO 与 FAIR 的目标是高度兼容的，这些原则之间并不冲突。评估 FAIR 原则时，应把我们从 OBO 工作中汲取的经验教训纳入考量。

与 FAIR 一样，最初的 OBO 原则起到了动员号角的作用，激励共同体朝着一个表述宽泛的愿景协力前行。经过二十年的 OBO 工作之后，我们

===== [原文第 8 页] =====

8 Database，Vol. 2021，Article ID baab069

[图：图 3 仪表盘于 2019 年 11 月 11 日（蓝色柱）与 2020 年 7 月 15 日（灰色柱）报告的错误数，图见原文档]

**图 3.** 仪表盘于 2019 年 11 月 11 日（蓝色柱）和 2020 年 7 月 15 日（灰色柱）报告的错误数量。最后一列"Ontologies with Errors（存在错误的本体）"是存在一个或多个错误的本体总数，而非所有错误的计数。虽然两个日期之间有更多本体加入了 OBO Foundry，我们仅纳入在第一次和第二次运行中都存在且活跃的 223 个本体的统计。自动化检查在该时段保持不变。

[图：图 4 2021 年 5 月全部活跃 OBO Foundry 本体的原则符合情况汇总，图见原文档]

**图 4.** 2021 年 5 月全部活跃 OBO Foundry 本体的原则符合情况汇总。

===== [原文第 9 页] =====

Database，Vol. 2021，Article ID baab069 9

发现，依赖人工评审此类原则难以标准化，也无法扩展。于是我们决定把每条原则转化为合规性操作测试。我们发现，这一过程有益于清晰传达每条原则旨在达成的目标，并为本体开发者提供了达到原则合规所需行动的明确指引。

展望未来，我们计划对所有申请加入 OBO 的新本体以及每个 OBO 成员项目的每次新发布运行 OBO 仪表盘。鉴于代码可自由获取，它可以（在某些情况下已经）作为内部本体开发流水线的一部分运行，以测试内部候选发布版本。我们预计这一过程将识别出当前流水线的薄弱环节，并推动测试本身以及 OBO 共同体对这些测试（及原则）旨在达成之目标的共同理解的持续改进。

我们的方法存在若干局限，也提示了未来工作的方向。首先，当前框架一次只检视一个本体。我们计划将检查扩展到跨本体集合运行，以提供关于本体间一致性的洞察。其次，并非为 OBO Foundry 制定的所有原则都能以自动化方式可靠检查。具体而言，范围、多元用户以及与既有本体的协作仍需人工评审。尽管必须牢记这些局限，但同样重要的是认识到，与以往依赖人工志愿评审者的做法相比，当前的自动化系统在一致性和时效性方面已有巨大提升。此外，我们希望在适当之处更好地与现有的万维网联盟（W3C）及其他标准对齐。我们计划改进的一个领域是 OBO 本体的版本管理处理，这方面已有许多标准存在。

总之，本稿重点介绍了 OBO 仪表盘及相应的自动化测试，视之为 OBO Foundry 在 2021 年的主要进展。由于这是 OBO 仪表盘的首次正式发表，我们预期共同体会对所实现检查的具体实现提出反馈和批评，而我们非常欢迎这些意见。我们希望仪表盘及其底层自动化规则的量化特性将使这些讨论更具建设性。此外，我们希望其他以标准化为重点的项目能从 OBO Foundry 评估和量化我们评估原则的成功努力中获得启发，并采用类似的评审标准和方法——正如 AgroPortal（7）与地球和环境术语语义网（15）共同体已经做的那样。

**致谢**

作者感谢为仪表盘提供反馈的 OBO 共同体成员，其中包括 Chris Grove、Cerivan Slyke、Sebastian Koehler、James Seager、Anne Thessen、Sue Bello、Midori Harris、Hilmar Lapp 与 Charles T. Hoyt。

**资助**

美国国立卫生研究院（R24HG010032），资助 C.J.M. 与 B.P.；美国能源部科学办公室基础能源科学办公室主任（DE-AC02-05CH11231，部分资助 C.J.M.、W.D.、S.C.、S.E.L. 与 N.L.H.）。

**参考文献**

1. Blake, J.A. and Bult, C.J. (2006) Beyond the data deluge: data integration and bio-ontologies. J. Biomed. Inform., 39, 314–320.
2. Whetzel, P.L., Noy, N.F., Shah, N.H. et al. (2011) BioPortal: enhanced functionality via new Web services from the National Center for Biomedical Ontology to access and use ontologies in software applications. Nucleic Acids Res., 39, W541–W545.
3. Ashburner, M., Mungall, C.J. and Lewis, S.E. (2003) Ontologies for biologists: a community model for the annotation of genomic data. Cold Spring Harb. Symp. Quant. Biol., 68, 227–235.
4. Smith, B., Ashburner, M., Rosse, C. et al. (2007) The OBO Foundry: coordinated evolution of ontologies to support biomedical data integration. Nat. Biotechnol., 25, 1251–1255.
5. Hartmann, J., Palma, R., Sure-Vetter, Y. et al. (2005) Ontology metadata vocabulary and applications. Lect. Notes Comput. Sci., 3762, 906–915.
6. Vatant, B. (2013) Vocabulary of a Friend (VOAF). https://lov.linkeddata.es/vocommons/voaf/v2.3/ (18 May 2021, date last accessed).
7. Jonquet, C., Toulet, A., Dutta, B. et al. (2018) Harnessing the power of unified metadata in an ontology repository: the case of AgroPortal. J. Data Semant., 7, 191–221.
8. Matentzoglu, N., Malone, J., Mungall, C. et al. (2018) MIRO: guidelines for minimum information for the reporting of an ontology. J. Biomed. Semant., 9, 6.
9. Jonquet, C. (2020) Recap of the First Phase of Work Done by the RDA VS SIG's Ontology Metadata Task Group. https://www.rd-alliance.org/sites/default/files/20-04-29_FAIRsFAIR-workshop_Jonquet.pdf (18 May 2021, date last accessed).
10. Weibel, S., Kunze, J., Lagoze, C. et al. (1998) Dublin core metadata for resource discovery. Int. Eng. Task Force RFC, 2413, 132.
11. Bradner, S. (1997) RFC2119: Key Words for Use in RFCs to Indicate Requirement Levels. RFC Editor, Cambridge, MA, USA.
12. Jackson, R.C., Balhoff, J.P., Douglass, E. et al. (2019) ROBOT: a tool for automating ontology workflows. BMC Bioinform., 20, 407.
13. MacFarland, T.W. and Yates, J.M. (2016) Wilcoxon matched-pairs signed-ranks test. In: MacFarland T W and Yates J M (eds). Introduction to Nonparametric Statistics for the Biological Sciences Using R. Springer International Publishing, Berlin, Germany, pp.133–175.
14. Wilkinson, M.D., Dumontier, M., Aalbersberg, I.J.J. et al. (2016) The FAIR Guiding Principles for scientific data management and stewardship. Sci. Data, 3, 160018.
15. Raskin, R.G. and Pan, M.J. (2005) Knowledge representation in the semantic web for Earth and environmental terminology (SWEET). Comput. Geosci., 31, 1119–1125.
