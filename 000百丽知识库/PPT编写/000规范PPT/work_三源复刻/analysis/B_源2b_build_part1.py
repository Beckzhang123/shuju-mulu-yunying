# -*- coding: utf-8 -*-
# B源2b part1: 头部 + p14/p15/p16
H = {}
H["report_type"] = "B_semantic_model"
H["role"] = "B"
H["scope"] = "源2《标签&维度目录建设方案V1.3》p14-p25（12页）"
H["method_note"] = {
  "evidence_hierarchy": "XML绑定(源2_锁定.pptx cxnSp stCxn/endCxn原值，本轮B代理以python-pptx+lxml独立重提并与A_源2_facts.json逐条对账67条0差异) > 文字明示 > 箭头/加号形状+几何唯一贴合(CANDIDATE_D) > 纯视觉邻近(不入边账本)",
  "status_values": {
    "CONFIRMED_by_binding": "双端XML绑定(cxnSp stCxn+endCxn原值)",
    "CONFIRMED_by_text": "本页文字明示关系词/关系句",
    "CANDIDATE_D": "仅形状暗示/几何贴合/单端绑定+视觉指向，不得升格"
  },
  "verb_domain": "11种：先后/范围/依赖/汇聚/反馈/包含/并列/映射/支持/判断/转化（约束性差异写note，未单列verb）",
  "sources": [
    "W/evidence/源2_p14…p25_文本结构.json（主要输入，12页全量在场）",
    "W/evidence/源2_锁定.pptx（只读；B独立解析cxnSp绑定+箭头形状prst/rot/几何作地面真值）",
    "W/renders/源2_p14…p25-*.png（视觉交叉核对，仅用于D边note与misread_risks）",
    "W/analysis/A_源2_facts.json（绑定对账参考）",
    "先例：W/analysis/B_源1a_relations.json（字段结构）"
  ],
  "binding_stats_p14_25": "cxnSp共67条：双端39 / 仅起点2 / 仅终点3 / 无绑定23；p15/p17/p18/p22/p24/p25六页0条cxn（关系由文字/表格/构型承载）；p23五条均为时间轴网格线(line,非语义边)"
}
H["reconciliation_with_A"] = {
  "per_page_counts": {"p14":"17(B4/b0/e1/n12)","p15":"0","p16":"19(B12/b1/e2/n4)","p17":"0","p18":"0","p19":"10(B9/b1/e0/n0)","p20":"9(B9/b0/e0/n0)","p21":"7(B5/b0/e0/n2)","p22":"0","p23":"5(B0/b0/e0/n5)","p24":"0","p25":"0"},
  "result": "67条cxn逐条对账（cxn_id/stCxn/endCxn的id+idx/prst）与A_源2_facts.json完全一致0差异；仅类型差（A的idx为字符串、B重提为int，归一后全等）",
  "quirks_found_by_B": [
    "p20 cxn19双端绑定存在但endCxn挂#18顶部方法带大容器，几何终点(143,457→x175)实为枚举类表/字段行#7左缘(y457=441+16行纵中心)——疑似作者误绑，绑定与线位复刻均保持原样",
    "p19 cxn53/54起点绑定挂在关联关系/规则约束两行的说明文本框(#20/#23)而非行容器——XML原样记录",
    "p14 cxn109/110/111三条近同位竖线(x736,y328-400)叠放，均无绑定——复刻保持三条原样"
  ],
  "empty_blip_shells": "p16空壳blip×2：#118(775,494)与实图#12(771,492)近同位叠放、#11(838,472)位于4.5标签标准维度标准与梳理现状行之间——XML原值无r:embed/r:link，非读取失败，复刻保持空壳原样勿当丢图补图",
  "svg_note": "p16#12/p17#118/p20#37与#49为svgBlip+PNG回退双资源（A源2增补口径），LibreOffice渲染常仅出PNG位图，复刻建议按svg原矢重建或高分辨率PNG替换"
}

P = {}

P["p14"] = {
  "page_type": "分层结构定义表（层级/定义/示例三栏）+顶部要点",
  "page_question": "标签&维度目录L1-L4四层各自定义是什么、与业务数据目录何种引用关系，示例列如何用零售与信息科技两条链演示层级包含？",
  "one_sentence": "本页以三栏表给出标签&维度目录分层结构：L1数据域/L2数据主题/L3维度集/L4标签、维度四层各自定义，示例列用零售（电商运营）→电商订单/电商活动→订单来源维度/促销订单标签→双十一订单标签等与信息科技→数据管理→基础规则数据类（币种维度）两条链的竖向箭头演示层级包含，顶部要点明示L1-L2引用业务数据目录、L3是相同属性L5的集合并在信息科技-数据管理下新增基础规则数据、L4是最小颗粒度。",
  "glossary": [
    {"term": "二、项目思路--2.4维度&标签目录示例", "shape": 10, "lock": "页标题原词"},
    {"term": "标签&维度目录分层结构/定义/示例", "shape": "80/82/83", "lock": "三栏表头原词"},
    {"term": "L1数据域/L2数据主题/L3维度集/L4标签/维度", "shape": "201/88/204/205", "lock": "四层名称与左列L1-L4标签(64/65/76/74)一一对应，不得改词"},
    {"term": "L3：是L2下标签&维度的细分，是相同属性L5的集合", "shape": 242, "lock": "L3定义原句（含L5表述）"},
    {"term": "同时在L1信息科技-L2数据管理下新增：L3基础规则数据", "shape": 242, "lock": "新增口径原句"},
    {"term": "L4：是L4的组成，是最小颗粒度的标签或维度。", "shape": 242, "lock": "原文如此（“是L4的组成”疑为“是L3的组成”笔误），逐字保留"},
    {"term": "零售（电商运营）/电商订单/电商活动/信息科技/数据管理", "shape": "97/98/99/94/95", "lock": "示例链L1-L2原词"},
    {"term": "订单来源维度/促销订单标签/币种维度/是否天猫渠道/双十一订单标签/人民币RMB", "shape": "132/135/159/161/162/164", "lock": "示例链L3-L4原词"},
    {"term": "商品标签表、电商商品信息表", "shape": 242, "lock": "可直接引用的表示例原词"}
  ],
  "content_items": [
    {"id": "t1", "type": "title", "text": "二、项目思路--2.4维度&标签目录示例", "shape_id": 10, "critical": True, "note": "页眉标题条"},
    {"id": "t2", "type": "key_points", "text": "L1-L2：引用业务数据目录的L1-L2；L3：是L2下标签&维度的细分，是相同属性L5的集合；同时在L1信息科技-L2数据管理下新增：L3基础规则数据。其余，可直接引用目前的标签表+维度表，如：商品标签表、电商商品信息表；L4：是L4的组成，是最小颗粒度的标签或维度。", "shape_id": 242, "critical": True, "note": "顶部四行要点，原文含L4疑似笔误"},
    {"id": "o1", "type": "level_row", "text": "L1 数据域｜公司顶层信息分类，通过数据视角体现公司最高层面关注的业务领域", "shape_id": "64+201+14", "critical": True, "note": "第1层带(y247-285)"},
    {"id": "o2", "type": "level_row", "text": "L2 数据主题｜互不重叠数据的高层面的分类，用于管理其下一级的业务对象", "shape_id": "65+88+19", "critical": True, "note": "第2层带(y303-343)"},
    {"id": "o3", "type": "level_row", "text": "L3 维度集｜具有一定逻辑关系的标签/维度的组合", "shape_id": "76+204+37", "critical": True, "note": "第3层带(y370-419)"},
    {"id": "o4", "type": "level_row", "text": "L4 标签/维度｜最小颗粒度的维度/标签", "shape_id": "74+205+51", "critical": True, "note": "第4层带(y444-477)"},
    {"id": "o5", "type": "example_col", "text": "示例列双链：零售链(97→98/99→132/135→161/162)与信息科技链(94→95→159→164)，行末…框(103/160/165)", "shape_id": "97-165", "critical": False, "note": "L1-L4四行右对齐示例"}
  ],
  "edges": [
    {"edge_id": "p14E01", "from_obj": "零售（电商运营）L1", "from_shape": "97", "to_obj": "电商订单L2", "to_shape": "98", "verb": "包含", "direction": "单向→", "connector_shape_id": 166, "status": "CONFIRMED_by_binding", "note": "XML双端(97i2→98i0)，斜线(550,275 51x28)flipH"},
    {"edge_id": "p14E02", "from_obj": "零售（电商运营）L1", "from_shape": "97", "to_obj": "电商活动L2", "to_shape": "99", "verb": "包含", "direction": "单向→", "connector_shape_id": 167, "status": "CONFIRMED_by_binding", "note": "XML双端(97i2→99i0)"},
    {"edge_id": "p14E03", "from_obj": "订单来源维度L3", "from_shape": "132", "to_obj": "双十一订单标签L4", "to_shape": "162", "verb": "包含", "direction": "单向→", "connector_shape_id": 106, "status": "CONFIRMED_by_binding", "note": "XML双端(132i2→162i0)，斜线(550,399 99x50)"},
    {"edge_id": "p14E04", "from_obj": "币种维度L3", "from_shape": "159", "to_obj": "人民币RMB L4", "to_shape": "164", "verb": "包含", "direction": "单向→", "connector_shape_id": 112, "status": "CONFIRMED_by_binding", "note": "XML双端(159i2→164i0)，信息科技链下竖线(x736)"},
    {"edge_id": "p14E05", "from_obj": "订单来源维度L3", "from_shape": "132", "to_obj": "是否天猫渠道L4", "to_shape": "161", "verb": "包含", "direction": "单向→", "connector_shape_id": 107, "status": "CANDIDATE_D", "note": "仅终点绑定(→161i0)，起点由几何(550,399竖线始于132底缘)贴合"},
    {"edge_id": "p14E06", "from_obj": "电商订单L2", "from_shape": "98", "to_obj": "促销订单标签L3", "to_shape": "135", "verb": "包含", "direction": "单向→", "connector_shape_id": 104, "status": "CANDIDATE_D", "note": "无绑定斜线(550,330→649,374)，终点为135顶纵中心"},
    {"edge_id": "p14E07", "from_obj": "电商订单L2", "from_shape": "98", "to_obj": "订单来源维度L3", "to_shape": "132", "verb": "包含", "direction": "单向→", "connector_shape_id": 105, "status": "CANDIDATE_D", "note": "无绑定竖线(550,330-374)两端纵中心贴合"},
    {"edge_id": "p14E08", "from_obj": "信息科技L1", "from_shape": "94", "to_obj": "数据管理L2", "to_shape": "95", "verb": "包含", "direction": "单向→", "connector_shape_id": 108, "status": "CANDIDATE_D", "note": "无绑定竖线(736,276-304)"},
    {"edge_id": "p14E09", "from_obj": "数据管理L2", "from_shape": "95", "to_obj": "币种维度L3(基础规则数据类示例)", "to_shape": "159", "verb": "包含", "direction": "单向→", "connector_shape_id": "109/110/111", "status": "CANDIDATE_D", "note": "三条近同位叠放竖线(x736,y328-400区间)均无绑定，XML各有独立id，复刻保持三条"},
    {"edge_id": "p14E10", "from_obj": "L1数据域", "from_shape": "201", "to_obj": "L2数据主题", "to_shape": "88", "verb": "包含", "direction": "单向→", "connector_shape_id": 12, "status": "CANDIDATE_D", "note": "左列绿色竖箭头(206,268-318)无绑定，层级包含非流程"},
    {"edge_id": "p14E11", "from_obj": "L2数据主题", "from_shape": "88", "to_obj": "L3维度集", "to_shape": "204", "verb": "包含", "direction": "单向→", "connector_shape_id": 55, "status": "CANDIDATE_D", "note": "绿色竖箭头(206,328-377)"},
    {"edge_id": "p14E12", "from_obj": "L3维度集", "from_shape": "204", "to_obj": "L4标签/维度", "to_shape": "205", "verb": "包含", "direction": "单向→", "connector_shape_id": 52, "status": "CANDIDATE_D", "note": "绿色竖箭头(206,405-472)"}
  ],
  "must_preserve": [
    "标题“二、项目思路--2.4维度&标签目录示例”逐字（含双连字符--）",
    "顶部要点242四行原文：含“L1-L2：引用业务数据目录的L1-L2”“是相同属性L5的集合”“L1信息科技-L2数据管理下新增：L3基础规则数据”“商品标签表、电商商品信息表”“L4：是L4的组成，是最小颗粒度的标签或维度。”（末行疑似笔误原样）",
    "四层定义句14/19/37/51全文与层名对(L1数据域/L2数据主题/L3维度集/L4标签、维度)",
    "示例链全部框词：零售（电商运营）/电商订单/电商活动/信息科技/数据管理/订单来源维度/促销订单标签/币种维度/是否天猫渠道/双十一订单标签/人民币RMB及三个“...”省略框",
    "左列绿箭头与示例区灰箭头的颜色区分（46AB34绿 vs D9D9D9灰）及三条绿横分隔线(210/209/90)的位置"
  ],
  "reading_path": ["起点：标题→顶部四行要点（分层引用与新增口径）", "第二站：左列L1→L4层名与绿箭头下探（包含链）", "第三站：中列定义逐行对读", "第四站：右列示例双链：零售链与信息科技链自上而下，行末…示意延展", "三个绿横分隔线(210@285/209@343/90@419)划分四层带——是层带分隔线非连接线"],
  "unknowns": [
    "U1【边】cxn109/110/111三条叠放竖线均无绑定且近同位——作者叠画意图不明，按“数据管理→L3行”一条语义记p14E09，复刻三条全保留",
    "U2【文】“L4：是L4的组成”原文如此（疑为“L4是L3的组成”笔误）——不改原文，仅此备案",
    "U3【构】示例列两条链并行同一行带：币种维度(705,374)在信息科技正下方且由数据管理竖线指向，同时又是L3行示例——其归属链按版式双属，原文未言明"
  ],
  "misread_risks": [
    "禁止把左列三个绿箭头读成流程先后——是目录分层包含结构",
    "禁止把三条绿横分隔线当成连接线或表格框线遗漏——它们是层带分隔",
    "示例区零售链(灰斜/竖线)与信息科技链(灰竖线)并行，勿把币种维度误归零售链；币种维度在p17明示属基础规则数据类（全域使用）",
    "“L4：是L4的组成”勿在复刻中“顺手修正”为L3"
  ]
}

P["p15"] = {
  "page_type": "章节过渡页（目录页，高亮“三、项目流程”）",
  "page_question": "本页在目录十行中高亮哪一章，宣告进入哪一部分？",
  "one_sentence": "目录页共十行（一、项目背景和目标／二、项目思路含2.1-2.4／三、项目流程含3.1-3.2／四、项目计划），绿色高亮第三行“三、项目流程”，宣告自p16起进入项目流程章节。",
  "glossary": [
    {"term": "一、项目背景和目标", "shape": 2, "lock": "目录行1"},
    {"term": "二、项目思路（2.1标签与业务目录关系/2.2维度与业务目录关系/2.3标签与维度的关系/2.4维度&标签目录）", "shape": 2, "lock": "目录行2及子行"},
    {"term": "三、项目流程（3.1维度&标签目录设计流程/3.2项目分工及流程）", "shape": 2, "lock": "目录行3及子行——本页高亮"},
    {"term": "四、项目计划", "shape": 2, "lock": "目录行10"}
  ],
  "content_items": [
    {"id": "t1", "type": "toc", "text": "十行目录全文（见glossary）", "shape_id": 2, "critical": True, "note": "单文本框(339,184 276x308)居中"}
  ],
  "edges": [],
  "must_preserve": [
    "目录十行文字与顺序逐字（含“2.4维度&标签目录”“3.1维度&标签目录设计流程”）",
    "高亮行为“三、项目流程”（渲染目视绿色高亮行）"
  ],
  "reading_path": ["唯一站：十行目录纵读，高亮第三行“三、项目流程”"],
  "unknowns": ["U1【文】高亮以渲染目视为准（绿色行），A_源2_facts未记run级颜色差异——若复刻以XML查run色须再核slide15.xml"],
  "misread_risks": ["勿把高亮行读成“二、项目思路”——p14仍属二章，本页高亮的是三、项目流程（p16页眉自证）"]
}

P["p16"] = {
  "page_type": "四阶段全流程图（1准备/2分组/3业务对象/4标签维度集，跨列耦合）",
  "page_question": "标签&维度目录设计全流程分哪四个阶段、各阶段内步骤与输出物如何衔接，3.x与2.x之间是什么方向的反向耦合，4.x列自上而下的链路如何收敛到4.6目录？",
  "one_sentence": "本页将设计流程排为四列阶段：1.数据资产目录设计准备（1.1业务盘点：业务调研/流程架构梳理/相关材料收集/流程输入输出盘点；1.2系统盘点：信息化调研/系统功能点盘点/相关材料收集/系统数据资源盘点）、2.L1~L2数据分组设计（2.1数据域设计→2.2完善→2.3 L2数据主题设计，附输出L1初稿/确定稿/L2主题域）、3.L3业务对象设计（3.1识别→3.3整合，3.2补充汇入3.3，识别与补充回喂2.3）、4.L3标签&维度集、L4标签/维度（4.1引用业务对象分析→4.2设计清单→4.4标准化→4.5标准→4.6目录，侧支梳理现状与L3/L4可用库），顶部三要点给出L1-L2同数据目录、L3维度集引用L3业务对象、L3-L4自下而上+自上而下结合的总纲。",
  "glossary": [
    {"term": "三、项目流程--3.1标签&维度与目录设计思路", "shape": 2, "lock": "页标题原词"},
    {"term": "1.数据资产目录设计准备/2.L1~L2数据分组设计/3.L3业务对象设计（用于L3的设计）/4.L3标签&维度集、L4标签/维度", "shape": "168/169/170/171", "lock": "四列阶段标题原词（含3列括注）"},
    {"term": "一、L1-L2的建设方法与数据目录建设方法保持一致…新增L3基础规则数据", "shape": 242, "lock": "要点一原句"},
    {"term": "二、L3维度集可引用业务数据目录L3业务对象，对业务对象进行固定分析视角设计得出", "shape": 242, "lock": "要点二原句"},
    {"term": "二、L3-L4采用自下而上盘点的现状梳理+建设可用库  和 自上而下的业务场景梳理相结合的方式开展。", "shape": 242, "lock": "要点三原句——编号“二、”重复系原文，勿改“三、”"},
    {"term": "梳理：L3L、54现状", "shape": 7, "lock": "框词原文（疑为“L3、L4现状”笔误），逐字保留"},
    {"term": "输出：L1主题域分组初稿/输出：L1主题域分组确定稿/输出：L2主题域/输出：候选业务对象/输出：L3业务对象/输出：L3、L4/输出现状：L4标签表/维度表、L5标签/维度", "shape": "202/204/196/205/206/17/5", "lock": "七个输出标注原词（含L5表述）"},
    {"term": "原则：主数据+枚举类可用为维度、实体及属性可作为标签", "shape": 8, "lock": "底部原则句"},
    {"term": "汇总：标签表/标签、维度表/维度", "shape": 21, "lock": "底部汇总句"},
    {"term": "指导可用库建设（竖排）/梳理系统数据表", "shape": "22/211", "lock": "两处标注词"},
    {"term": "消除歧义/统一名称、标签值、维度值等", "shape": 207, "lock": "4.5旁注原句"}
  ],
  "content_items": [
    {"id": "t1", "type": "title", "text": "三、项目流程--3.1标签&维度与目录设计思路", "shape_id": 2, "critical": True},
    {"id": "t2", "type": "key_points", "text": "顶部三要点（见glossary，编号一二二）", "shape_id": "242(容器93)", "critical": True, "note": "第二与第三条均编“二、”原文如此"},
    {"id": "s1", "type": "stage_col", "text": "阶段1：1.1业务盘点(业务调研/流程架构梳理/相关材料收集/流程输入输出盘点)+1.2系统盘点(信息化调研/系统功能点盘点/相关材料收集/系统数据资源盘点)", "shape_id": "172-184", "critical": True},
    {"id": "s2", "type": "stage_col", "text": "阶段2：2.1数据域设计→2.2数据域设计完善→2.3 L2数据主题设计（输出三标注）", "shape_id": "185-187+196/202/204", "critical": True, "note": "2.x链连线为橙色FFB200"},
    {"id": "s3", "type": "stage_col", "text": "阶段3：3.1业务对象识别→3.3业务对象整合；3.2业务对象补充→3.3（输出：候选业务对象/L3业务对象）", "shape_id": "188-190+205/206", "critical": True},
    {"id": "s4", "type": "stage_col", "text": "阶段4：4.1引用业务对象分析得出L4、L5设计→4.2L3、L4设计清单→4.4标签/维度标准化→4.5标签标准、维度标准→4.6标签&维度目录；侧支：识别：L3、L4可用库、梳理：L3L、54现状", "shape_id": "191/192/6/16/195+194/7", "critical": True, "note": "黄色竖线270(x585)为3/4阶段列分界"},
    {"id": "s5", "type": "annotation", "text": "识别场景中需要/产生的标签和分析视角(210)、竖排“指导可用库建设”(22)、消除歧义句(207)", "shape_id": "210/22/207", "critical": False}
  ],
  "edges": [
    {"edge_id": "p16E01", "from_obj": "1.1业务盘点(容器)", "from_shape": "172", "to_obj": "2.1数据域设计", "to_shape": "185", "verb": "支持", "direction": "单向→", "connector_shape_id": 198, "status": "CONFIRMED_by_binding", "note": "XML双端(172i3→185i1)，业务盘点结果供数据域设计"},
    {"edge_id": "p16E02", "from_obj": "1.1业务盘点", "from_shape": "173", "to_obj": "3.1业务对象识别", "to_shape": "188", "verb": "支持", "direction": "单向→", "connector_shape_id": 197, "status": "CONFIRMED_by_binding", "note": "XML双端(173i0→188i0)，bentConnector3长回线(rot16200000)跨列"},
    {"edge_id": "p16E03", "from_obj": "2.1数据域设计", "from_shape": "185", "to_obj": "2.2数据域设计完善", "to_shape": "186", "verb": "先后", "direction": "单向→", "connector_shape_id": 201, "status": "CANDIDATE_D", "note": "仅终点绑定(→186i0)，起点几何贴合2.1底缘(307,275-325)；橙色FFB200"},
    {"edge_id": "p16E04", "from_obj": "2.2数据域设计完善", "from_shape": "186", "to_obj": "2.3 L2数据主题设计", "to_shape": "187", "verb": "先后", "direction": "单向→", "connector_shape_id": 203, "status": "CONFIRMED_by_binding", "note": "XML双端(186i2→187i0)；橙色FFB200"},
    {"edge_id": "p16E05", "from_obj": "3.1业务对象识别", "from_shape": "188", "to_obj": "2.3 L2数据主题设计", "to_shape": "187", "verb": "反馈", "direction": "反向←(3→2)", "connector_shape_id": 208, "status": "CONFIRMED_by_binding", "note": "XML双端(188i1→187i3)，bentConnector3自右向左回喂——业务对象识别结果反哺L2主题定稿(输出：L1主题域分组确定稿)"},
    {"edge_id": "p16E06", "from_obj": "3.2业务对象补充", "from_shape": "190", "to_obj": "2.3 L2数据主题设计", "to_shape": "187", "verb": "反馈", "direction": "反向←(3→2)", "connector_shape_id": 212, "status": "CONFIRMED_by_binding", "note": "XML双端(190i1→187i3)"},
    {"edge_id": "p16E07", "from_obj": "3.1业务对象识别", "from_shape": "188", "to_obj": "3.3业务对象整合", "to_shape": "189", "verb": "汇聚", "direction": "单向→", "connector_shape_id": 219, "status": "CONFIRMED_by_binding", "note": "XML双端(188i2→189i0)"},
    {"edge_id": "p16E08", "from_obj": "3.2业务对象补充", "from_shape": "190", "to_obj": "3.3业务对象整合", "to_shape": "189", "verb": "汇聚", "direction": "单向→", "connector_shape_id": 222, "status": "CONFIRMED_by_binding", "note": "XML双端(190i0→189i2)；与E07构成两支汇入整合"},
    {"edge_id": "p16E09", "from_obj": "3.3业务对象整合", "from_shape": "189", "to_obj": "4.1引用业务对象进行分析得出L4、L5的设计", "to_shape": "191", "verb": "支持", "direction": "单向→", "connector_shape_id": 200, "status": "CONFIRMED_by_binding", "note": "XML双端(189i3→191i1)，bentConnector3(550,231)"},
    {"edge_id": "p16E10", "from_obj": "4.1引用业务对象…L4、L5设计", "from_shape": "191", "to_obj": "4.2L3、L4设计清单", "to_shape": "192", "verb": "先后", "direction": "单向→", "connector_shape_id": 232, "status": "CANDIDATE_D", "note": "仅起点绑定(191i2→)，终点几何贴合4.2顶缘(694,247-286)"},
    {"edge_id": "p16E11", "from_obj": "4.2L3、L4设计清单", "from_shape": "192", "to_obj": "4.4标签/维度标准化", "to_shape": "6", "verb": "先后", "direction": "单向→", "connector_shape_id": 15, "status": "CONFIRMED_by_binding", "note": "XML双端(192i2→6i0)，竖线(694,319-359)"},
    {"edge_id": "p16E12", "from_obj": "梳理：L3L、54现状", "from_shape": "7", "to_obj": "4.4标签/维度标准化", "to_shape": "6", "verb": "支持", "direction": "单向→", "connector_shape_id": 14, "status": "CONFIRMED_by_binding", "note": "XML双端(7i0→6i2)，bentConnector3(rot16200000,fV)自右下折入4.4"},
    {"edge_id": "p16E13", "from_obj": "4.4标签/维度标准化", "from_shape": "6", "to_obj": "4.5标签标准、维度标准", "to_shape": "16", "verb": "先后", "direction": "单向→", "connector_shape_id": 18, "status": "CONFIRMED_by_binding", "note": "XML双端(6i3→16i1)，横线(764,375)"},
    {"edge_id": "p16E14", "from_obj": "4.5标签标准、维度标准", "from_shape": "16", "to_obj": "4.6标签&维度目录", "to_shape": "195", "verb": "先后", "direction": "单向→", "connector_shape_id": 19, "status": "CONFIRMED_by_binding", "note": "XML双端(16i0→195i2)，竖线(884,247-359)"},
    {"edge_id": "p16E15", "from_obj": "梳理系统数据表(底部横线1.2侧)", "from_shape": "211区", "to_obj": "3.2业务对象补充", "to_shape": "190", "verb": "支持", "direction": "单向→", "connector_shape_id": 217, "status": "CANDIDATE_D", "note": "仅终点绑定(→190i2)，bentConnector2(112,446-480,503)自底部横线右端上折——系统盘点梳理的系统数据表补充业务对象"},
    {"edge_id": "p16E16", "from_obj": "1.2系统盘点/梳理系统数据表区", "from_shape": "174区", "to_obj": "识别：L3、L4可用库", "to_shape": "194", "verb": "支持", "direction": "单向→", "connector_shape_id": 9, "status": "CANDIDATE_D", "note": "无绑定底部绿色长横线(112,503→618)止于194左缘——现状表盘流入可用库识别"},
    {"edge_id": "p16E17", "from_obj": "4.4标签/维度标准化", "from_shape": "6", "to_obj": "识别：L3、L4可用库(建设)", "to_shape": "194", "verb": "支持", "direction": "方向未定⇄", "connector_shape_id": "13/20", "status": "CANDIDATE_D", "note": "两条平行竖线(x694/x663,y391-543)无绑定，中缝竖排标注22“指导可用库建设”——按文字读作4.4指导可用库建设；线本身无方向锚点"}
  ],
  "must_preserve": [
    "标题“三、项目流程--3.1标签&维度与目录设计思路”逐字",
    "顶部三要点242全文——尤其第三个要点编号“二、”重复系原文，禁止改为“三、”",
    "四列阶段标题与全部步骤框词（含“4.1引用业务对象，进行分析，得出L4、L5的设计”“4.4标签/维度标准化”“梳理：L3L、54现状”疑笔误原样）",
    "七个“输出：”标注与“输出现状：L4标签表/维度表、L5标签/维度”（L5表述原样）",
    "底部原则句8与汇总句21、竖排“指导可用库建设”22、“梳理系统数据表”211、消除歧义句207",
    "空壳blip#118/#11保持空壳原样（勿当丢图补图）；实图#12加号照常渲染",
    "2.x链橙色(FFB200)与其余绿(00B900)、黄竖线270(FFC000)的配色区分"
  ],
  "reading_path": ["起点：标题→顶部三要点（总纲：同构引用/引用L3业务对象/上下结合）", "第二站：四列阶段头168-171横读", "第三站：列内纵读：1.1/1.2盘点→2.1→2.2→2.3（输出三连）→3.1/3.2→3.3→4.1→4.2→4.4→4.5→4.6", "回环注：3.1/3.2回喂2.3（E05/E06反向耦合）；侧支：底部横线211/9喂3.2与可用库194；竖排22挂4.4与194之间", "终点：4.6标签&维度目录+底部原则/汇总句"],
  "unknowns": [
    "U1【图】空壳blip×2：#118(775,494)与实图#12(771,492)近同位叠放、#11(838,472)在4.5与梳理现状行之间——XML原值无图，复刻保持空壳原样勿补图",
    "U2【边】cxn13/20两条平行竖线方向无锚点——按竖排文字“指导可用库建设”读作4.4→可用库，证据等级D",
    "U3【文】“梳理：L3L、54现状”疑为“梳理：L3、L4现状”笔误——原样保留",
    "U4【层级】L5仅现于4.1框与“输出现状”标注（与p14“L4最小颗粒度”并存）——两页层级口径原文如此，未在本源内调和",
    "U5【边】cxn232终点无绑定，4.1→4.2按几何唯一贴合记D"
  ],
  "misread_risks": [
    "禁止把四列读成严格时间瀑布——3.x与2.x存在双向反馈（E05/E06方向自绑定证伪单向流）",
    "2.x链橙色与其余绿色仅是样式差异，勿读成两类不同性质关系；同色/邻近不能证明因果，方向只认绑定与文字",
    "黄竖线270(x585)是阶段3/4列分界线，勿当连接线",
    "顶部要点第三个“二、”与“L3L、54”两处原文瑕疵勿在复刻中修正",
    "“识别：L3、L4可用库”与“梳理：L3L、54现状”是两个不同侧支框，勿合并"
  ]
}
