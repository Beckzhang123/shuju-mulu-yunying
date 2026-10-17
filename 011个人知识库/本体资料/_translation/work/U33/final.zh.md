# OBO Foundry 协同演化（2007，Nat Biotech）

> 原文：OBO Foundry coordinated evolution 2007 (Nat Biotech).pdf ｜ 来源：Nature Biotechnology，25(11): 1251–1255（2007） ｜ 原文页数：5 页
> （译注：原文为双栏排版，文本提取时两栏文字逐行交错，译文已按原文栏目顺序复原为单栏阅读顺序。）

===== [原文第 1 页] =====

观点（PERSPECTIVE）

OBO Foundry：本体的协同演化以支持生物医学数据集成

Barry Smith1、Michael Ashburner2、Cornelius Rosse3、Jonathan Bard4、William Bug5、Werner Ceusters6、Louis J Goldberg7、Karen Eilbeck8、Amelia Ireland9、Christopher J Mungall10、OBI 联盟（the OBI Consortium）11、Neocles Leontis12、Philippe Rocca-Serra9、Alan Ruttenberg13、Susanna-Assunta Sansone9、Richard H Scheuermann14、Nigam Shah15、Patricia L Whetzel16 与 Suzanna Lewis10

任何种类的数据，当其存在的形式允许与其他数据相集成时，其价值都会大大提升。实现集成的一条途径，是使用共同的受控词汇表（controlled vocabulary）或"本体"（ontology）对多个数据体进行注释。遗憾的是，这一方法的成功本身导致了本体的激增，而激增又反过来给集成制造了障碍。开放生物医学本体（Open Biomedical Ontologies，OBO）联盟正在推行一项克服这一问题的策略。既有的 OBO 本体（包括基因本体）正在经历协同改革，新本体也正在一套不断演化的本体开发共享原则的基础上创建。其结果是一个不断扩张的本体家族，它们被设计为可互操作、逻辑上形式良好，并纳入对生物学现实的准确表示。我们描述这一 OBO Foundry 倡议，并为那些有意参与者提供指南。

在今天的高通量技术所产生的海量数据中搜寻生物学与临床上重要的东西时，一种常见策略是创建并分析把原始数据与受控、结构化词汇表中的表达式联系起来的"注释"（annotation），从而使这些数据可供检索和算法处理1。以用户数量以及跨物种、跨粒度的覆盖面来衡量，此类事业中最成功的是基因本体（Gene Ontology，GO）2。目前存在超过 1100 万条注释，将 UniProt、Ensembl 等数据库中描述的基因产物关联到 GO 中的术语3，其中 50 万条已由不同模式生物共同体的专业管护者基于对 52,000 篇科学期刊论文所报告实验结果的分析进行了人工核验（http://www.ebi.ac.uk/GOA/）。与约 18 万个基因相关的数据已按此方式完成人工注释，这项事业目前正在"参照基因组计划"（Reference Genome Project，美国国立卫生研究院国家人类基因组研究所资助 2P41HG002273-07）中得到细化和系统化，该计划将为人基因组以及一组有代表性的模式生物基因组提供全面的 GO 注释，以支持对影响人类健康的主要分子系统的研究。

1 纽约州生物信息学与生命科学卓越中心与哲学系，布法罗大学（University at Buffalo），701 Ellicott Street，Buffalo，New York 14203，USA。2 遗传学系，剑桥大学（University of Cambridge），Downing Street，Cambridge，CB2 3EH，UK。3 生物结构系，华盛顿大学（University of Washington），Box 357420，Seattle，Washington 98195，USA。4 生物医学科学系，爱丁堡大学（The University of Edinburgh），1 George Square，Edinburgh EH8 9JZ，Scotland，UK。5 神经生物学与解剖学系，德雷塞尔大学医学院（Drexel University College of Medicine），2900 Queen Lane，Philadelphia，Pennsylvania 19129，USA。6 精神病学系与纽约州生物信息学与生命科学卓越中心，布法罗大学，701 Ellicott Street，Buffalo，New York 14203，USA。7 口腔生物学系与纽约州生物信息学与生命科学卓越中心，布法罗大学，701 Ellicott Street，Buffalo，New York 14203，USA。8 人类遗传学埃克尔斯研究所，犹他大学（University of Utah），15 North 2030 East，Salt Lake City，Utah 84112，USA。9 欧洲生物信息学研究所（European Bioinformatics Institute），Wellcome Trust Genome Campus，Hinxton，Cambridge，CB10 1SD，UK。10 生命科学部，劳伦斯伯克利国家实验室（Lawrence Berkeley National Lab），1 Cyclotron Road，Berkeley，California 94720，USA。11 http://obi.sourceforge.net/community/index.php。12 化学系，鲍林格林州立大学（Bowling Green State University），212 Physical Sciences Laboratory Building，1001 East Wooster Street，Bowling Green，Ohio 43403，USA。13 科学共享（Science Commons），麻省理工学院计算机科学与人工智能实验室转交，Building 32-386D，32 Vassar Street，Cambridge，Massachusetts 02139，USA。14 病理学系，德克萨斯大学西南医学中心（University of Texas Southwestern Medical Center），Harry Hines Blvd.，Dallas，Texas 75390 USA。15 斯坦福医学信息学，斯坦福大学医学院（Stanford University School of Medicine），251 Campus Drive，Stanford，California 94305，USA。16 生物信息学中心与遗传学系，宾夕法尼亚大学医学院（University of Pennsylvania School of Medicine），423 Guardian Drive，Philadelphia，Pennsylvania 19104，USA。通信应寄往 B.S.（phismith@buffalo.edu）。2007 年 11 月 7 日在线发表；doi:10.1038/nbt1346

NATURE BIOTECHNOLOGY VOLUME 25 NUMBER 11 NOVEMBER 2007 1251
©2007 Nature 出版集团（Nature Publishing Group） http://www.nature.com/naturebiotechnology

**从回溯式映射到前瞻式标准化**

分子生物学领域的标志在于拥有大量定义明确的数据，可供不受限制地用作算法处理的输入。相形之下，临床领域只有有限数量的数据可用于研究目的，且这些数据仍绝大部分由自然语言文本构成。即便在能够获得更系统性临床数据之处，本地编码方案的使用也意味着这些数据无法以对研究有用的方式累积4。解决这一问题的一条途径是统一医学语言系统（Unified Medical Language System，UMLS）5，它是约 100 个来源词汇表的汇编，通过一种基于识别组成术语之间同义关系的回溯式映射过程加以组合。对文档标引与检索等应用而言，UMLS 已产出非常有用的成果。但由于各成员词汇表没有共同的架构6,7，UMLS 的映射并未把它们的术语真正融合为任何单一系统8。

因此，人们日益认识到需要前瞻式标准化（prospective standardization）策略，旨在逐步改进并相互对齐那些用于生物医学数据管理、描述与发表的框架。

===== [原文第 2 页] =====

观点（PERSPECTIVE）

**表 1 初始 Foundry 本体的覆盖范围**

（译注：表 1 为图形化表格，此处依原文版式还原为 Markdown 表格；精确的对齐与合并单元格见原文档。）

| 粒度 | 连续体（Continuant）：独立 | 连续体（Continuant）：依存 | 发生体（Occurrent） |
|---|---|---|---|
| 生物体（Organism） | 生物体（NCBI 分类或类似） | 器官功能（生理学本体，待定） | 生物体层级过程（GO） |
| 器官（Organ） | 解剖学实体（FMA, CARO） | 表型性质（PATO） | — |
| 细胞与细胞组分（Cell and cellular component） | 细胞（CL, FMA）；细胞组分（FMA, GO） | 细胞功能（GO） | 细胞过程（GO） |
| 分子（Molecule） | 分子（ChEBI, SO, RnaO, PRO） | 分子功能（GO） | 分子过程（GO） |

左列为本体所表示实体的粒度（空间尺度）；顶部为与这些实体在时间中的存在方式相对应的划分47。"连续体"（continuant）在时间中持存。"发生体"（occurrent，即过程）在时间中依相继阶段展开。连续体一方面划分为物理事物，另一方面划分为性质与功能。后者是依存连续体（dependent continuant）：例如果蝇翅膀的形状这一性质，其存在依赖其承担者翅膀，并与之相伴持存于时间之中；又如酶催化某类反应这一功能，同样与酶本身相伴持存于时间之中，且即便未在任何该类反应实例中被行使也依然存在。NCBI，美国国家生物技术信息中心；CL，Cell Ontology（细胞本体）；SO，Sequence Ontology（序列本体）；RnaO，RNA Ontology（RNA 本体）；PRO，Protein Ontology（蛋白质本体）。

这一趋势的两个显著产物，是美国国家癌症研究所的癌症生物医学信息学网格（Cancer Biomedical Informatics Grid，caBIG）项目9 与 HL7 的参考信息模型（Reference Information Model，RIM）（http://hl7.org）。caBIG 试图通过标准化此类数据的采集、格式化、处理与存储方式，把所有癌症研究数据集成到一个共同的网络基础设施之中。类似地，HL7 RIM 为从临床基因组学到医院计费在内、与医疗保健相关的所有信息的交换、管理与集成提供了标准。然而，由于 caBIG 与 HL7 都聚焦于"数据与信息应如何在计算机与消息系统中表示"这一元层（meta-level）问题，可以说它们未能妥善处理对象层（object-level）问题，即如何最好地表示生物医学研究中主要关心的蛋白质、生物体、疾病或药物相互作用7,10。

**本体开发中的一场协作实验**

2001 年，Ashburner 与 Lewis 发起了一项应对上述对象层问题的策略：创建 OBO，一个面向生命科学本体开发者的伞型组织。OBO 采用了 GO 取得成功所依赖的关键原则，即：本体应当是开放的、正交的（orthogonal）、以良定义的语法实例化的，并被设计为共享一个共同的标识符空间11。本体必须是开放的，意思是本体本身以及以其术语描述的数据体，应可不受任何约束或许可限制地供使用，从而可不受限制地用于新目的。它们也应乐于接受共同体讨论所带来的修改。它们必须是正交的，以确保注释的可叠加性并带来模块化开发的益处。它们必须在语法上形式良好，以支持算法处理。它们还必须采用共同的标识符系统，以便在本体演化的同时保持与既有注释的向后兼容。

OBO 目前包含 60 多个本体，其作为本体信息资源的角色得到 NIH 路线图国家生物医学本体中心（NCBO）及其 BioPortal12 的支持。与此同时，OBO 本体中一个子集的开发者们发起了 OBO Foundry，这是一场协作实验，基于参与者自愿接受一套不断演化的原则（见 http://obofoundry.org），这些原则在原始 OBO 原则之外额外要求本体：(i) 以协作努力的方式开发；(ii) 使用无歧义定义的共同关系（relation）；(iii) 提供用户反馈程序以及标识相继版本的程序；并且 (iv) 拥有明确划定的主题范围（例如，一个专于细胞组分的本体不应包含如"数据库"或"整数"之类的术语）。初始 Foundry 本体覆盖范围的图形化表示见表 1。

**迄今的进展**

自 OBO Foundry 建立以来，GO 与解剖学基础模型（Foundational Model of Anatomy，FMA）13 等本体已依其原则完成改革，新的本体也依其原则创建14–16。或许最重要的是，一些本体已被废止归并（laid to rest）。在 OBO Foundry 之前，至少存在四个细胞类型本体：一个出自 Bard、Rhee 与 Ashburner17，另一个出自 Kelso 等18，第三个隐含在 GO 之内，第四个是 FMA 内的一个子本体。前三个现在合并为单一的细胞类型本体（CL）19，而它本身又在与 FMA 所含细胞类型表示相集成。

Foundry 倡议还服务于对齐由不同共同体分别开展的本体开发工作，例如在不同模式生物上的研究。此类研究要产出对理解人类疾病有价值的结果，有赖于我们进行可靠跨物种比较的能力。由于大量模式生物数据定位于解剖结构，依据此类比较作推理一直受到不同共同体间解剖学本体开发缺乏协调的阻碍。一些本体表示结构，另一些表示功能，还有一些表示发育阶段，有些则混用这些组合，以致关闭了自动推理的机会。Foundry 通过启动共同解剖学参照本体（Common Anatomy Reference Ontology，CARO）14，为渐进解决这一问题制定了路线图：CARO 既为怀有既有解剖学本体、希望朝兼容方向启动改革的模式生物共同体提供指南，也为希望从头构建新本体的共同体提供指南。CARO 以 FMA 的顶层类型为基础，正用作鱼类多物种、硬蜱科与软蜱科（蜱）、蚊与非洲爪蟾解剖学本体的创建模板，也用作果蝇与斑马鱼解剖学本体改革的基础19。

生物医学调查本体（Ontology for Biomedical Investigations，OBI）旨在满足用受控词汇表支持实验数据集成的需要——这一需要最早由转录组学领域的微阵列基因表达数据学会（MGED）提出，该学会开发了 MGED 本体20 作为微阵列数据的注释资源。在认识到蛋白质与代谢物表征等领域存在趋同需求之后，这一努力被拓宽为最初所称的 FuGO（功能基因组学调查本体，Functional Genomics Investigation Ontology）21。FuGO 于 2006 年进一步扩展，纳入临床与流行病学研究、生物医学成像以及更多实验领域，成为今天的 OBI——一个旨在为

1252 VOLUME 25 NUMBER 11 NOVEMBER 2007 NATURE BIOTECHNOLOGY
©2007 Nature 出版集团 http://www.nature.com/naturebiotechnology

===== [原文第 3 页] =====

观点（PERSPECTIVE）

生物学与生物医学调查一切领域的设计、方案、仪器、材料、过程、数据和分析类型的协调表示提供服务的本体。目前有 25 个小组参与构建 OBI（http://obi.sf.net/community），而 Foundry 的纪律对其分布式开发已被证明至关重要。

与大多数使用 OBO 文件格式及模型生物等生物学家共同体所偏好的 OBO-Edit 软件的 OBO 本体不同，OBI 使用 OWL-DL Web 本体语言。使 OWL 与 OBO 本体可互操作的需求催生了双向 OBO–OWL 转换工具22，它们将以 GO 和其他 OBO 本体术语标注的数据，与语义网（Semantic Web）23 框架下持续涌入的数据体相集成；语义网是一项利用 OWL 本体在分布式计算机系统中编码知识的影响深远的倡议24。

**良好实践的模型**

每个 Foundry 本体都构成一个图论（graph-theoretic）结构，术语之间由表示诸如 'is_a' 或 'part_of' 等关系的边连接，构成如"血清素 is_a 生物胺"或"胞质分裂 part_of 细胞增殖"这样的断言。由于 OBO 本体中的关系最初被以不一致的方式使用25，OBO 关系本体（Relation Ontology，RO）26 得以开发，为本体构建者提供一致表述关系断言的指南。这些指南已在证明其效用——例如在解剖学变化的表示27，以及在把多样的图像集与系统发育数据集相链接方面28。

Foundry 正在提供指南的其他领域还包括命名约定29 与通路的表示30。定义表述方面的良好实践模型是 FMA13，一个围绕 'is_a' 与 'part_of' 两大骨干层次结构构建的解剖学实体类型表示。FMA 强制执行一条规则：所有定义都采用"属—种差"（genus-species）形式：

A = def. 一个 B，其 C（an A = def. a B that C's）其中 B 是 A 的 'is_a' 父节点，C 是把同时也是 A 的那个 B 的子族标记出来的种差（differentia）。例如：

细胞 = def. 一个以最大连通质膜外表面为边界的解剖学结构（cell = def. an anatomical structure that has as its boundary the external surface of a maximally connected plasma membrane）

质膜 = def. 一个以最大磷脂双层为部分、且其中嵌有两种或更多类型蛋白质实例的细胞组分（plasma membrane = def. a cell component that has as its parts a maximal phospholipids bilayer in which instances of two or more types of protein are embedded）

以这种方式把定义锚定于 'is_a' 层次结构，削弱了个人意见在决定术语应置于层次结构何处方面的作用，从而在本体内部与本体之间培育一致性，并帮助防止常见错误6,7,26。

为实现跨本体协调，复合术语应尽可能由取自 Foundry 本体的组成术语构成，并用 RO 中的关系表达式连接31。这种"交叉乘积"（cross-products）方法论正被应用于驱动 NCBO 的生物学项目之一，用于对果蝇、斑马鱼和人类中与疾病相关的基因等位基因进行注释12,32。专业管护者将这些等位基因与使用多个 OBO Foundry 本体的术语表述的表型描述相关联——例如，将表型性质本体（Phenotypic Quality Ontology，PATO）的术语"浓度升高"（increased concentration）与 FMA 的术语"血液"（blood）以及 ChEBI 的术语"葡萄糖"（glucose）组合，以表示血糖升高的表型。这种通过显式组合进行的术语创建，避免了如下瓶颈：例如在哺乳动物表型本体（Mammalian Phenotype Ontology）中，每个新术语都必须先获批准纳入本体，然后才能用于注释。但该方法只有当结果术语无歧义时才行得通，而 Foundry 在此帮助提供了必要的严格性。正交性原则有助于减少在来自不同本体、看似等价的术语之间作任意选择的必要；PATO 表型性质本体为术语构成提供模板，而 RO 为组合提供形式上连贯的"黏合剂"33。

OBO Foundry 倡议当前的范围总结于表 2。Foundry 本体由对底层科学有透彻了解的生物学家创建和维护。在领域专家共同控制本体、数据和注释的情况下（如 GO/UniProt 协作），三者可以同步管护，从而在流程的每个阶段提供现实检验34。随着实验结果在注释中得到描述，这会带来本体的扩展或修正，进而带来更好的注释35。Foundry 工作的成果随后可被外部团体用作基准（benchmark）——例如帮助识别在人类癌症中以显著频率发生突变的基因36，或识别参与抗原加工的细胞组分37，或者在一般情况下，精炼原本嘈杂的文本与数据挖掘结果38–41。

**OBO Foundry 的应用**

神经生理学。Foundry 方法论效用的一个演示，是 Senselab 项目（http://senselab.med.yale.edu/）中创建 NeuronDB 数据库的持续工作。NeuronDB 涵盖三类神经元的属性：电压门控电导、神经递质与神经递质受体。对神经递质的初始表示定义了一个 'is_a' 层次结构，其中含有"神经递质受体"（neurotransmitter receptor）等类以及"GABA 受体"（GABA receptor）等子类。在这一初始本体中，受体并未被定义，严格地说，人们本无从知晓例如某个受体是蛋白质还是蛋白质复合物。Foundry 提供了一套原则和至少一个在做此类选择时可加评估的任务，即：每个本体的范围都应明确划定，并且（依据正交性）任何术语都不应出现在多于一个本体之中。审视既有本体时我们发现，GO 分子功能（GO MF）本体已有诸如"受体活性"（receptor activity，GO:0004872）等类，以及描述受体活性的若干子类，而 NeuronDB 中涉及的正是这些。我们评审了由此产生的一百三十个受体类。凡已存在的 MF 类，我们即予复用；凡不存在的，我们创建既有 MF 类的子类，并将结果提交给 GO 以备将来纳入。让 NeuronDB 与 GO 透明互操作还带来了一个额外益处：我们现在可以利用 GO 注释，通过检索针对 MF 术语的注释来找到与这些受体类相对应的蛋白质。这是一个范例，说明小型本体构建者如何在令自身本体的用户受益的同时，为共享资源的增长作出建设性贡献。

神经解剖学。为支持生物医学信息学研究网络（Biomedical Informatics Research Network，BIRN）42 内神经退行性与神经系统疾病的研究，BIRN 本体工作组正应用 Foundry 原则来形式化表示若干大领域，包括：(i) 神经解剖学43，其注释不仅须捕捉结构性的部分与拓扑连接系统，还须捕捉诸如海马 CA1、CA2 与 CA3 区这类细胞构筑分区；(ii) 功能系统，如用于运动规划与运动记忆的基底神经节回路；以及 (iii) 神经化学（例如脑干单胺类核团的神经化学）。BIRN 本体工作组的成员将 Foundry 视为一个框架，使这些不同的轴线可在其中进行算法化组合；他们正把结果纳入 BIRN 的神经影像图谱项目，并用其将空间定位的微阵列表达数据与小鼠影像结果相集成。

NATURE BIOTECHNOLOGY VOLUME 25 NUMBER 11 NOVEMBER 2007 1253
©2007 Nature 出版集团 http://www.nature.com/naturebiotechnology
===== [原文第 4 页] =====

观点（PERSPECTIVE）

**表 2 OBO Foundry 本体（截至 2007 年 4 月）**

| 本体 | 范围 | URL | 管护人 |
|---|---|---|---|
| **成熟本体：正在渐进改革** | | | |
| 细胞本体（Cell Ontology，CL） | 从原核到哺乳动物的细胞类型 | http://obofoundry.org/cgi-bin/detail.cgi?cell | Michael Ashburner、Jonathan Bard、Oliver Hofmann、Sue Rhee |
| 基因本体（Gene Ontology，GO） | 所有生物中基因产物的属性 | http://www.geneontology.org | 基因本体联盟（Gene Ontology Consortium） |
| 解剖学基础模型（Foundational Model of Anatomy，FMA） | 哺乳动物尤其是人体的结构 | http://fma.biostr.washington.edu | J.L.V. Mejino, Jr.、Cornelius Rosse |
| 斑马鱼解剖学本体（Zebrafish Anatomical Ontology，ZAO） | 斑马鱼（Danio rerio）的解剖结构 | http://zfin.org/zf_info/anatomy/dict/sum.html | Melissa Haendel、Monte Westerfield |
| **成熟本体：仍待全面评审** | | | |
| 生物兴趣化学实体（Chemical Entities of Biological Interest，ChEBI） | 天然产物分子实体或用于干预生物体生命过程的合成产物 | http://www.ebi.ac.uk/chebi | Paula Dematos、Rafael Alcantara |
| 疾病本体（Disease Ontology，DO） | 人类疾病的类型 | http://diseaseontology.sf.net | Rex Chisholm |
| 植物本体（Plant Ontology，PO） | 有花植物的结构、生长与发育阶段 | http://plantontology.org | 植物本体联盟（Plant Ontology Consortium） |
| 序列本体（Sequence Ontology，SO） | 核酸序列的特征与性质 | http://www.sequenceontology.org | Karen Eilbeck |
| **已有早期版本的本体** | | | |
| 临床调查本体（Ontology for Clinical Investigations，OCI） | 临床试验及相关临床研究 | http://www.bioontology.org/wiki/index.php/CTO:Main_Page | OCI 工作组 |
| 共同解剖学参照本体（Common Anatomy Reference Ontology，CARO） | 一切生物的解剖结构 | http://obofoundry.org/cgi-bin/detail.cgi?caro | Fabian Neuhaus、Melissa Haendel、David Sutherland |
| 环境本体（Environment Ontology） | 生境及相关的空间区域与场所 | http://www.obofoundry.org/cgi-bin/detail.cgi?id=envo | Norman Morrison、Dawn Field |
| 生物医学调查本体（Ontology for Biomedical Investigations，OBI） | 应用于生物医学调查的设计、方案、仪器与分析 | http://obi.sf.net | OBI 工作组 |
| 表型性质本体（Phenotypic Quality Ontology，PATO） | 生物医学实体的性质 | http://www.phenotypeontology.org | Michael Ashburner、Suzanna Lewis、Georgios Gkoutos |
| 蛋白质本体（Protein Ontology，PRO） | 依演化关系分类的蛋白质类型与修饰 | http://pir.georgetown.edu/pro | 蛋白质本体联盟（Protein Ontology Consortium） |
| 关系本体（Relation Ontology，RO） | 生物医学本体中的关系 | http://obofoundry.org/ro | Barry Smith、Chris Mungall |
| RNA 本体（RNA Ontology，RnaO） | RNA 三维结构、序列比对与相互作用 | http://roc.bgsu.edu/ | RNA 本体联盟（RNA Ontology Consortium） |

生物与生物医学调查最低信息（The Minimum Information for Biological and Biomedical Investigations，MIBBI）。这一倡议代表了第一个以 OBO 与 OBO Foundry 为范本的新标准化努力44。MIBBI 提供信息资源，以推动对众多规定性检查清单的整合——这些清单规定了在各类实验领域报告结果时应纳入的核心元数据项45。此类"最低信息"检查清单的激增，使人们越来越难以对既有规范获得全貌，造成不必要的重复劳动，并在第三方试图使用所描述的信息时引发问题。MIBBI 门户的运作方式与 OBO 及 NCBO Bioportal 类似，是面向所有应对这些问题的倡议的开放信息资源；MIBBI Foundry 则促进检查清单的协作式开发，并将其集成为正交的模块46。

**如何加入**

与 OBO 一样，OBO Foundry 是一个开放的共同体。任何在生物医学领域工作的个人或团体，只要有意加入这一倡议，都受到欢迎；所有讨论论坛（见 http://obofoundry.org）都向所有感兴趣者无限制开放。建议的第一步是加入一个或多个相关领域的邮件列表，借此熟悉 Foundry 的协作方法论，并识别具有重叠生物医学专长的成员。拥有新本体资源者可提交给现有成员进行非正式审议；随后将经历一个处理与 Foundry 原则合规性的阶段，尤其是重叠领域的潜在冲突问题。加入 Foundry 倡议的成员资格，源于一种随着原则演化而增量落实这些原则的承诺；Foundry 的协调人（目前为 Ashburner、Lewis、Mungall 与 Smith）扮演着类似期刊编辑的角色，而正交性所带来的分工有助于确保开发决策由单个本体的作者作出。

通过加入这一倡议，本体的作者承诺与其他成员合作，以确保对任何特定领域都收敛于单一本体。批评同样受欢迎：Foundry 是将科学方法应用于本体开发任务的一次尝试，因此它承认任何资源都不会存在于一种无法进一步改进的形式之中。

我们的长期目标是：生物医学研究所产生的数据，应构成一个单一、一致、可累积扩展且可算法驾驭的整体。我们为实现这一目标所作的努力仍处在验证阶段，它们反映了一种在两个不可或缺之物之间的走钢丝：一边是对科学进步不可或缺的灵活性，另一边是对成功协调不可或缺的原则建制。

1254 VOLUME 25 NUMBER 11 NOVEMBER 2007 NATURE BIOTECHNOLOGY
©2007 Nature 出版集团 http://www.nature.com/naturebiotechnology

===== [原文第 5 页] =====

观点（PERSPECTIVE）

**致谢**

Foundry 正在接受 BISC 基因本体联盟、MGED、NCBO 及 RNA 本体等资助项下的专项资助。我们感谢所有这些资助来源，也感谢欧洲联盟 ACGT 项目以及洪堡基金会与大众基金会。

在线发表于 http://www.nature.com/naturebiotechnology
重印与许可信息可在线获取：http://npg.nature.com/reprintsandpermissions/

**参考文献**

1. Yue, L. & Reisdorf, W.C. Pathway and ontology analysis: emerging approaches connecting transcriptome data and clinical endpoints. Curr. Mol. Med. 5, 11–21 (2005).
2. Gene Ontology Consortium. The Gene Ontology (GO) project in 2006. Nucleic Acids Res. 34 (database issue), D322–D326 (2006).
3. Camon, E. et al. The Gene Ontology Annotation (GOA) Project. Genome Res. 13, 662–672 (2003).
4. Kohane, I.S. et al. Building national electronic medical record systems via the World Wide Web. J. Am. Med. Inform. Assoc. 3, 191–207 (1996).
5. Bodenreider, O. The Unified Medical Language System (UMLS): integrating biomedical terminology. Nucleic Acids Res. 32 (database issue), D267–D270 (2004).
6. Ceusters, W., Smith, B., Kumar, A. & Dhaen, C. Mistakes in medical ontologies: where do they come from and how can they be detected? Stud. Health Technol. Inform. 102, 145–164 (2004).
7. Ceusters, W., Smith, B. & Goldberg, L. A terminological and ontological analysis of the NCI Thesaurus. Methods Inf. Med. 44, 498–507 (2005).
8. Campbell, K.E., Oliver, D.E. & Shortliffe, E.H. The Unified Medical Language System. Toward a collaborative approach for solving terminologic problems. J. Am. Med. Inform. Assoc. 5, 12–16 (1998).
9. Buetow, K.H. Cyberinfrastructure: empowering a 'third way' in biomedical research. Science 308, 821–824 (2005).
10. Smith, B. & Ceusters, W. HL7 RIM: an incoherent standard. Stud. Health Technol. Inform. 124, 133–138 (2006).
11. Ashburner, M., Mungall, C.J. & Lewis, S.E. Ontologies for biologists: a community model for the annotation of genomic data. Cold Spring Harb. Symp. Quant. Biol. 68, 227–236 (2003).
12. Rubin, D.L. et al. National Center for Biomedical Ontology: advancing biomedicine through structured organization of scientific knowledge. OMICS 10, 185–198 (2006).
13. Rosse, C. & Mejino, J.L.F. The Foundational Model of Anatomy ontology. In Anatomy Ontologies for Bioinformatics (eds. Burger, A. et al.) (Springer, New York, in the press).
14. Haendel, M. et al. CARO: the Common Anatomy Reference Ontology. In Anatomy Ontologies for Bioinformatics (eds. Burger, A. et al.) (Springer, New York, in the press).
15. Leontis, N.B. et al. The RNA Ontology Consortium: an open invitation to the RNA community. RNA 12, 533–541 (2006).
16. Natale, D.A. et al. Framework for a protein ontology. BMC Bioinformatics [online] (in the press).
17. Bard, J., Rhee, S.Y. & Ashburner, M. An ontology for cell types. Genome Biol. [online] 6, R21 (2005).
18. Kelso, J. et al. eVOC: a controlled vocabulary for unifying gene expression data. Genome Res. 13, 1222–1230 (2003).
19. Mabee, P.M. et al. Phenotype ontologies: the bridge between genomics and evolution. Trends Ecol. Evol. 22, 345–350 (2007).
20. Whetzel, P.L. et al. The MGED Ontology: a resource for semantics-based description of microarray experiments. Bioinformatics 22, 866–873 (2006).
21. Whetzel, P.L. et al. Development of FuGO: an ontology for functional genomics investigations. OMICS 10, 199–204 (2006).
22. Golbreic, C. et al. OBO and OWL: leveraging semantic web technologies for the life sciences. In Proceedings 6th International Semantic Web Conference (ISWC 2007), (Springer, in the press).
23. Brinkley, J.F., Detwiler, L.T., Gennari, J.H., Rosse, C. & Suciu, D. A framework for using reference ontologies as a foundation for the semantic web. Proc. AMIA Fall Symposium, 2006, 95–100.
24. Lacy, L.W. Owl: Representing Information Using the Web Ontology Language (Trafford Publishing, Victoria, BC, Canada, 2005).
25. Smith, B., Köhler, J. & Kumar, A. On the application of formal principles to life science data: a case study in the Gene Ontology. Data Integration in the Life Sciences (DILS) Workshop 2004, 79–94.
26. Smith, B. et al. Relations in biomedical ontologies. Genome Biol. [online] 6, R46 (2005).
27. Bittner, T. & Goldberg, L.J. Spatial location and its relevance for terminological inferences in bio-ontologies. BMC Bioinformatics 23, 1674–1682 (2007).
28. Ramírez, M.J. et al. Linking of digital images to phylogenetic data matrices using a morphological ontology. Syst. Biol. 56, 283–294 (2007).
29. Schober, D., et al. Towards naming conventions for use in controlled vocabulary and ontology engineering. Bio-Ontologies Workshop, ISMB/ECCB, Vienna, 20 July 2007, 87–90.
30. Ruttenberg, A., Rees, J., & Zucker, J. What BioPAX communicates and how to extend OWL to help it. OWL: Experiences and Directions Workshop Series <http://owl-workshop.man.ac.uk/acceptedLong/submission_26.pdf> (2006).
31. Hunter, L. & Bada. M. Enrichment of OBO ontologies. J. Biomed. Inform. 40, 300–315 (2007).
32. Hill, D.P., Blake, J.A., Richardson, J.E. & Ringwald, M. Extension and integration of the Gene Ontology (GO): combining GO vocabularies with external vocabularies. Genome Res. 12, 1982–1991 (2002).
33. Mungall, C.J. Obol: integrating language and meaning in bio-ontologies. Comp. Funct. Genomics 5, 509–520 (2004).
34. Camon, E. et al. The Gene Ontology Annotation (GOA) Database: sharing knowledge in Uniprot with Gene Ontology. Nucleic Acids Res. 32 (database issue), D262–D266 (2004).
35. Blake, J., Hill, D.P. & Smith, B. Gene Ontology annotations: what they mean and where they come from. Bio-Ontologies Workshop, ISMB/ECCB, Vienna, 20 July 2007, 79–82.
36. Sjoblom, T. et al. The consensus coding sequences of human breast and colorectal cancers. Science 314, 268–274 (2006).
37. Lee, J.A. et al. Components of the antigen processing and presentation pathway revealed by gene expression microarray analysis following B cell antigen receptor (BCR) stimulation. BMC Bioinformatics [online] 7, 237 (2006).
38. Rebholz-Schuhmann, D., Kirsch, H. & Couto, F. Facts from text—is text mining ready to deliver? PLoS Biol. [online] 3, e65 (2005).
39. Witte, R., Kappler, T. & Baker, C.J.O. Ontology design for biomedical text mining. In Semantic Web: Revolutionizing Knowledge Discovery in the Life Sciences (eds. Baker C.J.O. & Cheung, K.-H.) 281–313 (Springer, New York, 2007).
40. Zhang, S. & Bodenreider, O. Aligning multiple anatomical ontologies through a reference. International Workshop on Ontology Matching (OM 2006) 193–197 (2006).
41. Luo, F. et al. Modular organization of protein interaction networks. Bioinformatics 23, 207–214 (2007).
42. Martone, M.E., Gupta, A. & Ellisman, M.H. E-neuroscience: challenges and triumphs in integrating distributed data from molecules to brains. Nat. Neurosci. 7, 467–472 (2004).
43. Fong, L. et al. An ontology-driven knowledge environment for subcellular neuroanatomy. OWL Experiences and Directions, 3rd International Workshop, Innsbruck, Austria, June 6–7, 2007 (in the press).
44. Taylor, C.F. et al. Promoting coherent minimum reporting requirements for biological and biomedical investigations: the MIBBI Project. Nat. Biotechnol. (in the press).
45. Brazma, A. et al. Minimum information about a microarray experiment (MIAME)—toward standards for microarray data. Nat. Genet. 29, 365–371 (2001).
46. Sansone, S.A. et al. A strategy capitalizing on synergies: the Reporting Structure for Biological Investigation (RSBI) working group. OMICS 10, 164–171 (2006).
47. Grenon, P., Smith, B. & Goldberg, L. Biodynamic ontology: applying BFO in the biomedical domain. In Ontologies in Medicine (ed. Pisanelli, D.M.) 20–38 (IOS, Amsterdam, 2004).

NATURE BIOTECHNOLOGY VOLUME 25 NUMBER 11 NOVEMBER 2007 1255
©2007 Nature 出版集团 http://www.nature.com/naturebiotechnology
