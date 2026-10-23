# -*- coding: utf-8 -*-
"""C 视觉设计与批评 — 源2《标签&维度目录建设方案V1.3》全25页复刻前审校
先例: analysis/C_源1a_build.py（结构照搬：schema_check/visual_reading/grayscale_skeleton/encoding_table/rebuild_spec/refinement/b_unknowns_disposition）
本轮: 三源复刻 W=/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻
纪律: 只记录实测（XML色值/几何/run级色，均自 A_源2_facts + 锁定pptx直接复核）+ 实际阅图（25张源渲染全读 + 目录4页/结束页像素级对账）；不捏造审美分数/热区；合同问题退回不偷修；复原模式不重设计
补充实测（A_源2_facts未覆盖、本轮以evidence/源2_锁定.pptx直读补齐）:
  - 全126条cxnSp的headEnd/tailEnd箭头端实测（A未记）→ /tmp级核对已固化于本文件常量
  - 目录4页run三态: 高亮=srgbClr00B050加粗 / 非高亮=schemeClr bg1+lumMod65000(渲染实测A6A6A6)加粗（B2b"白色"表述系漏记lumMod，本轮更正）
  - p13/p17 "46AB34"类值: XML原文=srgbClr D3F0CE+lumMod50000（A为扁平化近似解析）；p13 brace131=CC7136直值无误
  - p10 双胶囊系z序: 34系(底)→5系(顶)；p6 id10(底)/id5(顶)；p13 治理域标签108-112(z6-10)被113(z11)遮盖
"""
import json, os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

R = {
 "report_type": "C_visual_review_v1.2_源2",
 "role": "C:视觉设计与批评（ZhangBaili_PPT 四代理·三源复刻轮·源2全25页）",
 "mode": "复刻·复原模式：设计判断服务于忠实还原+可读性核验，保留源稿方向/绑定/角色，不做重设计",
 "inputs": {
  "contract": [f"contract/源2_page_plan_p{i}.json" for i in range(1, 26)],
  "facts": "analysis/A_源2_facts.json",
  "semantics": ["analysis/B_源2a_relations.json (p1-p13)", "analysis/B_源2b_relations.json (p14-p25)"],
  "renders": [f"renders/源2_p{i:02d}-{i:02d}.png" for i in range(1, 26)],
  "replica_draft": "build/源2_复刻对照稿.pptx（SHA 59cc0b8f，主控渲染中——本轮仅合同+源图+A几何层面审校，不预判渲染指标）",
  "design_tokens": "/workspace/.claude/skills/ZhangBaili_PPT/references/belle_design_system_v3.md"
 },
 "color_discipline": "全25页同主题链theme1（accent1 D3F0CE/accent2 00B900/accent3 6AC464/accent4 121212/accent5 CC7136/accent6 FFB200/tx1 0D0D0D）。色值全部XML实测：srgbClr直值（00B050/FFB200/44BD35/46AB34/06BD59/D2F0CD/D0EFCD/BEFFBE=accent2@20+80/FFF0CC=accent6@20+80等）与schemeClr+变换终值两种；凡A记46AB34且溯源accent1/D3F0CE者，XML原文=srgbClr D3F0CE+lumMod50000（复刻必须携带变换原值，勿用A扁平化近似）。渲染图仅用于形态/明暗/走线/文字色像素核验。",
 "pixel_audit": {
  "method": "PIL直接采样源渲染(1281x720, 960x540pt→1.3344px/pt)，目录行带几何取自A facts文本框(339.25,184.35,276.5x308.4)+行距30.84pt",
  "toc_rows": {
   "p2": "行1绿(00B050=(0,176,80)实测781px)；行2-10非高亮=bg1+lumMod65%→A6A6A6(=(166,166,166)实测526-715px/行)",
   "p5": "行2-6绿（二、项目思路+2.1-2.4共5行）；行1及行7-10=A6A6A6——视觉模型误报'行1绿'已被像素+XML双否",
   "p15": "行7-9绿（三、项目流程+3.1+3.2共3行，XML 7 runs 00B050）；余行A6A6A6（XML 15 runs bg1+lumMod65）",
   "p22": "仅行10绿（四、项目计划，XML 1 run）；余行A6A6A6（21 runs）"
  },
  "p25": "全页spTree 0对象；可见内容=版式层（slideLayout2: 1图+2sp标语'聚焦顾客，服务用户｜呈现过程，保障终端/科技中心宗旨'）；主色E6EBEF系3D场景底图实测(230,235,239)占比最大"
 },
 "arrow_ends_audit": "全126条cxnSp箭头端XML实测（A未记录，本轮补齐）：p3 cxn102=首尾双triangle；p7九条全=尾triangle且prstDash=dash；p8仅131=尾triangle(00B050)；p9十条=尾triangle(91/126/131带dash)；p13 cxn221双triangle、342=head triangle+tail none、247/248/320/321/364/365/386尾triangle带dash；p14左列12/55/52=尾arrow绿、166/167/104-112=尾triangle、90/209/210=none+dash；p16十八条=尾triangle(20带dash)；p19 24-29尾triangle、50-54尾arrow+dash；p20九条=尾arrow(21/24/28 dash)；p21七条=尾triangle；p23五条=none（网格线）。复刻禁改箭头端型/禁补双向。",
 "layout_audit": "版式层载体：p1=slideLayout1(17_自定义版式, 1sp+1pic: 3D微缩场景图+斜绿飘带+标语'让时尚与活力绽放生活之美/We embrace…')；p2/p5/p15/p22=slideLayout4(19_自定义版式, 3sp: '目录|CONTENTS'绿条+右侧装饰)；正文页=slideLayout8(5_自定义版式, 0sp空版式)；p25=slideLayout2(3_自定义版式, 2sp+1pic标语'科技中心宗旨')。装饰全部在版式/母版层，slide层复刻勿重画。",
 "facts_discrepancies_returned": [
  {"id": "FD-1", "severity": "P1", "where": "A_源2_facts p13/p17", "issue": "A记fill/ln=46AB34（溯源accent1）处，XML原文=srgbClr D3F0CE+lumMod50000：p13 id2大弧(另+alpha15000)/189/190uturn/cxn221/brace127、p17 brace60/61。A为扁平化近似（且饱和度偏高），复刻用XML原值+变换"},
  {"id": "FD-2", "severity": "P1", "where": "A_源2_facts全篇", "issue": "cxnSp未记headEnd/tailEnd——本轮已直读补齐（见arrow_ends_audit），D阶段三属性对账(rot/flip/绑定)须扩为四属性(+箭头端)"},
  {"id": "FD-3", "severity": "P2", "where": "B_源2b p15/p22 U1/U2'已核'", "issue": "'其余行=bg1白色加粗'表述漏记lumMod65000变换——渲染实测A6A6A6；复刻按schemeClr bg1+lumMod65%原值（结论不变：非高亮≠纯白）"},
  {"id": "FD-4", "severity": "P2", "where": "合同源2 p15 claim", "issue": "claim写'高亮第三行三、项目流程'，实测高亮=三行（三、+3.1+3.2）与B2b一致——claim计数欠精确，退回备案不 blocking"}
 ],
 "pages": {}
}

# ============ p1 封面（版式载体封面图式） ============
R["pages"]["p1"] = {
 "schema_check": {
  "adopted": "版式载体封面图式：slide层仅1对象——绿色两行大标题文本框2（192.75,149.0,547.8x152.6，'标签&维度目录/项目启动会'，sz4000加粗，6个run全=srgbClr 00B050 XML实测）；全部装饰在slideLayout1：浅色3D微缩场景大图（pic，白楼/'AI'轨道字/'Belle Fashion'玻璃穹顶/相机打印机模型/地面道路）+四角绿飘带+底部00B050横条+底部两行标语sp（'让时尚与活力绽放生活之美'/'We embrace fashion and vigor…'）",
  "rejected": [
   "在slide层重画3D场景/飘带/标语：均为版式层对象（合同U1），slide复刻只建标题文本框",
   "标题改用theme accent2 00B900：XML为srgbClr 00B050直值（与accent2不同值，勿换算）",
   "给封面添加任何连接线/目录元素（0 cxn 0组）",
   "把两行标题拆成两个文本框：单一txBody两段落"
  ],
  "reason": "A facts p1递归1对象0 cxn；版式slideLayout1直读=1sp+1pic+两段标语；阅图p1确认3D场景+绿带+标语全为背景层，标题为唯一前景"
 },
 "visual_reading": {
  "focus": "中部两行绿色大字（40pt加粗全页唯一大元素）——依据: 阅图+XML字号独占",
  "start": "标题(192.75,149)→背景3D场景整体扫视（穹顶'A Belle Fashion'为视觉锚点）→底部标语两行",
  "zones": "标题区(x192.8-740.6,y149-301.6)/3D场景区(版式层全域)/穹顶锚点区(约x440-560,y120-260)/底部横条标语带(版式层y≈485-525)",
  "channels": "无连接线；阅读通道=标题→背景→标语的单层垂直扫读",
  "feedback_vs_forward": "不适用（封面无关系结构）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "标题文本框(2)", "x": 192.75, "y": 149.0, "w": 547.8, "h": 152.6},
  {"name": "版式3D场景pic(整页)", "x": 0, "y": 0, "w": 960, "h": 540},
  {"name": "版式底部标语带", "x": 0, "y": 485, "w": 960, "h": 40}
 ]},
 "encoding_table": [
  {"role": "封面主标题(两行)", "position": "(192.75,149.0,547.8x152.6)", "container": "slide层", "shape": "rect文本框(id2)", "connect": "-", "color_rgb": "srgbClr 00B050（6/6 run，XML实测）", "text": "标签&维度目录/项目启动会", "effect": "无", "non_color_backup": "40pt加粗+页面唯一前景对象"},
  {"role": "3D微缩场景", "position": "版式层整页", "container": "slideLayout1", "shape": "pic(位图)", "connect": "-", "color_rgb": "浅色场景(渲染主色E6EBEF像素实测)", "text": "-", "effect": "无", "non_color_backup": "整页背景图独占"},
  {"role": "角落绿飘带+底部横条", "position": "版式层", "container": "slideLayout1", "shape": "形状(飘带)+横条", "connect": "-", "color_rgb": "00B050系(阅图深绿)", "text": "-", "effect": "无", "non_color_backup": "色带形态"},
  {"role": "封面标语", "position": "版式层底部", "container": "slideLayout1", "shape": "sp×1(两段)", "connect": "-", "color_rgb": "XML待版式层终验(渲染深灰绿)", "text": "让时尚与活力绽放生活之美/We embrace fashion and vigor to brighten up our lives", "effect": "无", "non_color_backup": "双语两行位置"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn无绑定问题；标题文本框按noFill原值",
  "d_edges": "无",
  "groups": "无组",
  "unbound_lines": "无",
  "special_objects": "3D场景pic与标语sp均在slideLayout1——复刻背景须从版式层整体搬运（合同U1）；slide层仅1文本框，两段落sz4000 b=1 run色00B050逐run复刻"
 },
 "refinement": [
  {"id": "R2-1", "severity": "P0", "location": "版式背景", "issue": "封面全部视觉在slideLayout1——若复刻只在slide层建标题，渲染将得到白板+绿字（复刻退化高危）", "fix_for_replica": "版式层连同3D场景pic/飘带/标语sp整体复刻或以母版背景图承载；WPS目检穹顶/AI字/底部横条三锚点", "status": "open"},
  {"id": "R2-2", "severity": "P1", "location": "标题文本框(2)", "issue": "标题6 run全00B050且40pt——易错点：误用theme accent2(00B900)或漏加粗", "fix_for_replica": "run色逐run写srgbClr 00B050，sz=4000 b=1；两段落行距按源", "status": "open"},
  {"id": "R2-3", "severity": "P2", "location": "标语色", "issue": "版式标语run色未入A账本", "fix_for_replica": "版式层整体搬运即自动携带；若逐对象重建须再取slideLayout1 run色", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【载体】封面装饰全在slideLayout1", "disposition": "保持原样", "action": "版式层整体复刻（R2-1）；slide层只建1文本框，零增删"}
 ]
}

# ============ p2 目录页（章一指针） ============
R["pages"]["p2"] = {
 "schema_check": {
  "adopted": "全稿目录图式（1/4）：单一文本框4（339.25,184.35,276.5x308.4, noFill）承载十行条目（一、项目背景和目标/二、项目思路/2.1-2.4/三、项目流程/3.1/3.2/四、项目计划），行距30.84pt；当前章指针=run级绿色：本页仅行1'一、项目背景和目标'3 runs=srgbClr 00B050加粗，行2-10=19 runs schemeClr bg1+lumMod65000加粗（渲染A6A6A6像素实测526-715px/行）；'目录|CONTENTS'绿条与右侧浅色几何装饰在slideLayout4（版式层）",
  "rejected": [
   "画高亮底色条：源无底条，高亮纯靠run色（p1源1a目录为渐变条，本源不同勿套用）",
   "把十行做成十个文本框或加页码：单一txBody十段落（XML同源复制到p5/p15/p22四页）",
   "给条目加连接线/图标（0 cxn）",
   "非高亮行写成纯白bg1（漏lumMod65000变换→白字白底不可见，复刻退化）"
  ],
  "reason": "A p2递归1对象；XML run直读22 runs（3绿+19灰）；像素对账行1绿00B050、行2-10 A6A6A6；版式slideLayout4直读含'目录|CONTENTS'"
 },
 "visual_reading": {
  "focus": "行1绿色'一、项目背景和目标'（唯一彩色行）→总题'目录|CONTENTS'",
  "start": "左上目录绿条→条目列(x339-616)首行(绿)→纵列下行10行",
  "zones": "目录标题带(版式层左上)/条目列(339.25,184.35,276.5x308.4)/右侧装饰(版式层)",
  "channels": "无连接线；通道=行距30.84pt的等距纵列+run色二态（绿=当前/灰=其余）",
  "feedback_vs_forward": "不适用（导航页）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "目录条目文本框(4)", "x": 339.25, "y": 184.35, "w": 276.5, "h": 308.4},
  {"name": "版式目录|CONTENTS带", "x": 0, "y": 0, "w": 340, "h": 540},
  {"name": "版式右侧装饰区", "x": 620, "y": 0, "w": 340, "h": 540}
 ]},
 "encoding_table": [
  {"role": "目录十条目(单框十段)", "position": "(339.25,184.35,276.5x308.4)", "container": "slide层", "shape": "rect文本框(id4)", "connect": "范围边E01-E06(章→节导航,B)", "color_rgb": "高亮run=srgbClr 00B050加粗 / 其余=schemeClr bg1+lumMod65000(→A6A6A6)加粗", "text": "一、项目背景和目标…四、项目计划(十行全词见B2a glossary)", "effect": "无", "non_color_backup": "行距30.84pt+编号缩进层级(一、/2.1两级)"},
  {"role": "目录|CONTENTS标题条", "position": "版式层左上", "container": "slideLayout4", "shape": "sp×3", "connect": "-", "color_rgb": "绿条(渲染深绿)", "text": "目录 | CONTENTS", "effect": "无", "non_color_backup": "版式固定位置"},
  {"role": "右侧几何装饰", "position": "版式层右侧", "container": "slideLayout4", "shape": "装饰形状", "connect": "-", "color_rgb": "浅灰绿(阅图)", "text": "-", "effect": "无", "non_color_backup": "背景装饰"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn；文本框noFill无ln",
  "d_edges": "E01-E06导航范围边无图形载体——复刻零线零箭头",
  "groups": "无组",
  "unbound_lines": "无",
  "special_objects": "p2/p5/p15/p22四页同一文本框（同坐标同文字XML同源复制）——四页一体复刻只改run着色；版式层装饰随slideLayout4复用"
 },
 "refinement": [
  {"id": "R2-4", "severity": "P0", "location": "run三态着色", "issue": "目录高亮机制=run级色切换：漏lumMod65000或误写纯白/纯黑都会改变源稿导航语义", "fix_for_replica": "行1: srgbClr 00B050；行2-10: schemeClr bg1+lumMod val=65000；全部b=1；渲染后像素抽验高亮行=(0,176,80)非高亮行=(166,166,166)", "status": "open"},
  {"id": "R2-5", "severity": "P1", "location": "四页同源目录", "issue": "p2/p5/p15/p22文本完全一致仅run分组不同——分别手打四遍易引入措辞漂移", "fix_for_replica": "同一txBody复制四份，仅重排run色边界（各页绿行集: p2={1} p5={2-6} p15={7-9} p22={10}）", "status": "open"},
  {"id": "R2-6", "severity": "P2", "location": "版式装饰", "issue": "目录绿条/右装饰在版式层——逐页重建会四倍工作量且易漂移", "fix_for_replica": "四页共用复刻的slideLayout4（或母版背景图）", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【映射】三、3.1、3.2、四目标页号不可得(p1-p13批)", "disposition": "图外标注", "action": "本报告补齐：三、项目流程→p16起(3.1=p16-p21,3.2=p21)、四、项目计划→p23-p24（B2b已核）；目录不加页码（源无页码）"},
  {"u": "U2【结构】2.3编号被p10/p11/p12三页复用", "disposition": "保持原样", "action": "目录粒度粗于页题系源文原状，三页页题各自原样，勿统一改词"}
 ]
}

# ============ p3 一、项目背景·三面板现状 ============
R["pages"]["p3"] = {
 "schema_check": {
  "adopted": "三面板并列现状图式：三个等大roundRect面板（27左x15.6/2中x333.9/11右x650.5，均y75.2,294.8x450.1，ln=009200 w12700）——左'标签现状'（正文89+三问题标签86/57/58+标签中心目录结构组[D2F0CD卡41 ln00B050 w3175内的L1商品主体49→L2销售3→L3销售类38/供应商53→40→43/客户画像48三支]+三需求组45/46/47+三枚上行箭头95/55/56[upArrow,gradFill,y393.3]）、中'维度现状'（正文20+问题标签104/105/106+标签中心85/指标中心88双柱+橙FFC000双向曲线cxn102[97↔92双端绑定,curvedConnector3,首尾双triangle,w19050]+竖排词103'同一类型'+两枚rot5400000箭头100/101）、右'平台现状'（正文21+两白底截图卡134/109[ln00B050 w3175]+截图pic18/4+能力句136/110）；三面板头=组19/5/12（round2SameRect 00B900 flipV+双triangle 0D0D0D耳标）",
  "rejected": [
   "把三面板问题标签用词统一：左'多源头建设/未统一目录/标签属性未标准化'与中'多源头建设/未统一管理/未标准化'用词不同系业务事实（B2a glossary锁定）——复刻逐字保差",
   "把cxn102当单向依赖线：首尾双triangle=双向对照（'同一类型'指双中心重复维护）",
   "给95/55/56/100/101补绑定或改cxnSp：均为upArrow形状非连接线",
   "把组6/13当游离遗留组删除：B2a已裁决为面板头内嵌标签子组（组变换后渲染于头位），与19/5/12平行同构——复刻按组变换落位（合同U1阻塞项据此解除）",
   "把截图18/4内容重绘：位图整体搬运"
  ],
  "reason": "A p3 99对象/1 cxn（双端绑定）+6组；阅图p3确认三面板等宽、绿头带耳标三角、中部橙色双向曲线、右侧两界面截图；问题标签用词差异经B2a glossary+渲染放大核对"
 },
 "visual_reading": {
  "focus": "三面板头(标签/维度/平台现状)与中部橙双向曲线（唯一跨面板彩色线）——依据: 阅图唯一高饱和连线+头带色彩",
  "start": "页题'一、项目背景'(y62.6头带上)→左面板头→左列下行(问题标签→目录结构→需求组+上行箭头)→中面板(双中心+橙曲线'同一类型')→右面板(两截图+能力句)",
  "zones": "页题带(y≈50-88)/左面板(15.6-310.4)/中面板(333.9-628.7)/右面板(650.5-945.3)/面板间隙走线区(x310-334,629-650)",
  "channels": "上行通道=左面板三upArrow(95/55/56贴需求组上指目录结构)；中面板对照通道=cxn102橙色双向曲线(593.5,356.1纵贯130pt)骑竖排词'同一类型'；右面板=两截图卡纵叠",
  "feedback_vs_forward": "需求→目录中心为上行汇聚(D推断)；cxn102为双向对照非时序——'同一类型'标注重复建设问题，无前后语义"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题带", "x": 15.6, "y": 50, "w": 930, "h": 38},
  {"name": "左面板(27)", "x": 15.6, "y": 75.2, "w": 294.8, "h": 450.1},
  {"name": "中面板(2)", "x": 333.9, "y": 75.2, "w": 294.8, "h": 450.1},
  {"name": "右面板(11)", "x": 650.5, "y": 75.2, "w": 294.8, "h": 450.1},
  {"name": "左面板目录结构卡(41)", "x": 60.1, "y": 275.4, "w": 147.3, "h": 122.7},
  {"name": "上行箭头带(95/55/56)", "x": 88.7, "y": 393.3, "w": 185.7, "h": 28.9},
  {"name": "橙双向曲线通道(102)", "x": 593.45, "y": 356.05, "w": 0.25, "h": 130.0},
  {"name": "右面板截图卡(134/109)", "x": 664.5, "y": 216.8, "w": 268.4, "h": 304.5}
 ]},
 "encoding_table": [
  {"role": "页题'一、项目背景'", "position": "头带(y62.6)", "container": "左头组19", "shape": "文本(sp25)", "connect": "-", "color_rgb": "tx1系", "text": "一、项目背景", "effect": "无", "non_color_backup": "头带位+字号"},
  {"role": "三面板容器(27/2/11)", "position": "(15.6/333.9/650.5,75.2,294.8x450.1)", "container": "slide", "shape": "roundRect", "connect": "范围覆盖三现状域", "color_rgb": "fill无 ln=srgbClr 009200 w12700", "text": "-", "effect": "无", "non_color_backup": "等宽三列独占"},
  {"role": "面板头组(19/5/12)", "position": "(93.2/415.9/730.2,62.6,133.6x25.5)", "container": "面板顶", "shape": "组=round2SameRect(00B900,flipV)+双triangle(0D0D0D)耳标", "connect": "-", "color_rgb": "00B900(accent2)/0D0D0D(tx1)", "text": "标签现状/维度现状/平台现状", "effect": "无", "non_color_backup": "圆角双耳形态独占"},
  {"role": "问题标签(86/57/58与104/105/106)", "position": "各面板头下(y≈110-135)", "container": "面板", "shape": "标签框", "connect": "判断(诊断标注,B)", "color_rgb": "绿系(渲染)", "text": "左:多源头建设/未统一目录/标签属性未标准化 中:多源头建设/未统一管理/未标准化", "effect": "无", "non_color_backup": "钉在头下正上位置+左中用词差异(强,业务事实)"},
  {"role": "标签中心目录结构卡(41)", "position": "(60.1,275.4,147.3x122.7)", "container": "左面板", "shape": "rect", "connect": "包含(两支L1-L3)+承接(三需求上行,D)", "color_rgb": "fill=srgbClr D2F0CD ln=00B050 w3175", "text": "L1:商品主体→L2:销售→L3:销售类/供应商主体→L2:基本信息→L3:基本信息/客户画像等", "effect": "无", "non_color_backup": "浅绿卡独占+缩进层级"},
  {"role": "业务标签需求三组(45/46/47)", "position": "左面板(y≈422-525)", "container": "左面板", "shape": "文本组", "connect": "汇聚(经95/55/56上行,D)", "color_rgb": "tx1系", "text": "销售类:潜力黑马/销量下降/销量上升｜供应类:热销款/累计销量TOP/大区TOP/供应品类/月产能/合作年限｜客户类:客户年龄/客户偏好/会员等级", "effect": "无", "non_color_backup": "三组纵列+箭头指向"},
  {"role": "上行箭头(95/55/56)", "position": "(88.7/154.8/258.0,393.3,16.4x28.9)", "container": "左面板", "shape": "upArrow(形状)", "connect": "需求→目录上行(D,无绑定)", "color_rgb": "gradFill(渐变,无单RGB)", "text": "-", "effect": "无", "non_color_backup": "箭头朝向独占"},
  {"role": "双中心柱(85标签中心/88指标中心)", "position": "中面板(y≈300-480)", "container": "中面板", "shape": "文本/框", "connect": "并列双源(92/97'商品类型:A类、B类'两处原词)", "color_rgb": "tx1系", "text": "标签需求→标签中心(85)｜指标需求→指标中心(88)", "effect": "无", "non_color_backup": "双柱对称+同值重复呈现"},
  {"role": "橙双向曲线(102)+竖排词(103)", "position": "(593.45,356.1,0.25x130)+词贴线", "container": "中面板右缘", "shape": "curvedConnector3", "connect": "92↔97双端绑定(xml)+首尾双triangle", "color_rgb": "ln=srgbClr FFC000 w19050", "text": "同一类型(竖排)", "effect": "无", "non_color_backup": "双向箭头+曲线形态+词骑线(三重编码)"},
  {"role": "转向箭头(100/101)", "position": "(451.6,331.1/468.4,15.9x22.6)", "container": "中面板", "shape": "upArrow rot5400000(=指右)", "connect": "需求框→中心框(D,布局推断)", "color_rgb": "gradFill", "text": "-", "effect": "无", "non_color_backup": "rot后朝向"},
  {"role": "右面板截图卡(134/109)+截图(pic18/4)", "position": "(664.5,216.8,268.4x157.4)/(664.5,382.6,268.4x138.7)", "container": "右面板", "shape": "rect白卡+pic", "connect": "-", "color_rgb": "fill=schemeClr bg1 ln=00B050 w3175", "text": "(位图内容不入账)", "effect": "无", "non_color_backup": "绿描边白卡纵叠+截图原位"},
  {"role": "平台能力句(136/110)", "position": "右面板顶部区", "container": "右面板", "shape": "文本", "connect": "支持(D,页序推断)", "color_rgb": "tx1系", "text": "数据平台具备新增目录能力/数据平台具备维度标准管理能力", "effect": "无", "non_color_backup": "两句分冠两截图卡"}
 ],
 "rebuild_spec": {
  "bindings": "唯一cxn102: begin=97#3(矩形96) end=92#3(矩形91)双端绑定——复刻保两端idx#3；其余全为形状非cxn",
  "d_edges": "E11-E14四条D边(95/55/56上行,100/101转向)：只还原图形事实(形状+朝向+位置)，不加注不加线；E19支持边无图形载体勿补",
  "groups": "组19/5/12(头带)+组6/13(内嵌标签子组,按组变换落位于头位)+组302/6/13嵌套链——子对象用abs_*坐标校验；标签中心目录结构组同理",
  "unbound_lines": "本页无未绑定cxn（102外全为形状）",
  "special_objects": "upArrow×5(95/55/56无rot+100/101 rot5400000) gradFill渐变原样；头组round2SameRect flipV+triangle耳标；截图pic18(image7.png)/4(image8.png)按240x120/240x114@676.5,242.9/403.5原位；custGeom 0个"
 },
 "refinement": [
  {"id": "R2-7", "severity": "P0", "location": "问题标签用词(86系vs104系)", "issue": "左面板'未统一目录/标签属性未标准化'与中面板'未统一管理/未标准化'一字之差是业务口径事实——复刻若'统一措辞'即篡改源稿诊断语义", "fix_for_replica": "两列标签逐字分别复刻（对照B2a glossary）；渲染后逐字校对两组各3条", "status": "open"},
  {"id": "R2-8", "severity": "P0", "location": "cxn102双向曲线", "issue": "首尾双triangle双向+FFC000+骑竖排词'同一类型'——漏一端箭头/改单向/丢词均改变'重复建设'论证", "fix_for_replica": "curvedConnector3两端idx#3绑定+head/tail triangle+ln FFC000 w19050；竖排词103贴线右", "status": "open"},
  {"id": "R2-9", "severity": "P0", "location": "组6/13处置(合同U1阻塞项)", "issue": "合同判'遗留重复组'与B2a判'内嵌标签子组'冲突——直接删除将丢'维度现状/平台现状'头标文字", "fix_for_replica": "按B2a裁决：保头组19/5/12与子组6/13全量，组变换链整体复刻，渲染核对三头各显一次；z序19(7)<6(14)/5(13)<13(21)照源", "status": "open"},
  {"id": "R2-10", "severity": "P1", "location": "upArrow 100/101 rot5400000", "issue": "rot90°后upArrow朝右——复刻漏rot会把两箭头立起且错位", "fix_for_replica": "rot=5400000原值+gradFill；WPS目检箭头横指", "status": "open"},
  {"id": "R2-11", "severity": "P2", "location": "截图位图", "issue": "image7/8.png为界面截图，缩放重采样会糊", "fix_for_replica": "pic原尺寸(410x378/原px)嵌入，勿矢量重绘", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【结构】组6/13归属(阻塞项)", "disposition": "已裁决", "action": "采B2a：内嵌标签子组按组变换落位（R2-9），合同'遗留组'判据退回备案"},
  {"u": "U2【边】箭头95/55/56方向", "disposition": "保持原样", "action": "upArrow形状原样直绘，方向=prst朝向；图外标注'D推断:需求→目录'"},
  {"u": "U3【边】箭头100/101流向", "disposition": "保持原样", "action": "rot5400000原值；图外标注布局推断"},
  {"u": "U4【内容】截图18/4文字", "disposition": "保持原样", "action": "位图整体搬运，内容不入账"}
 ]
}

# ============ p4 一、项目目标·三圆目标图 ============
R["pages"]["p4"] = {
 "schema_check": {
  "adopted": "三圆一心目标图式：中央大圆环228（ellipse 136.5⌀ gradFill@411.7,135.2+顶部竖排标签108'维度目录'）为总目标；左右两中圆grp255/257（各77.3⌀@291.2/591.6,164.8：254'方法论建设'/256'平台能力完善'，236=grpFill继承组填充）各带纵列四胶囊（左258系:统一方法论/自上而下设计/维度现状梳理/映射/维度目录运营；右336系:维度目录建设/统一维度查询/维度标准管理/维度运用）；两圆与大圆之间嵌白色S形闪电带custGeom247(flipH镜像)/279(正向)（ln=00B900 w9525 noFill）；大圆下经五条竖line（165/166/171/239/241均无绑定noFill）落到顶部圆角长条（覆盖三能力面板4/25/37: 235.8x112.5 gradFill@y344.2——平台化/标准化/一体化+各三子项）；底部大椭圆60（785.6x84 gradFill+3D）+81（814.4x38 noFill）托底八能力词+12枚347840深绿custGeom小图标+9枚33.6⌀ gradFill小圆(ln6AC464)；波形光带组144（custGeom130 738.4x31.8 gradFill）横贯圆底",
  "rejected": [
   "把chevron247/279读成指向箭头：custGeom无绑定无箭头属性——渲染近对称S形光带，按三圆横列左→中→右记序但复刻保原形状勿改向（合同U1）",
   "给五竖线加箭头或绑定：源为裸line无箭头，方向由上→下位置承载（合同U3）",
   "把两小椭圆229/230+波形带144当语义容器：装饰光带（合同U2）",
   "把八词+图标画成流程：椭圆底座托底关系非时序"
  ],
  "reason": "A p4 88对象/5cxn全无绑定/9组/53特殊形状(大量custGeom)；阅图p4确认三圆横列+S形带+下三面板+底座椭圆；chevron/光带custGeom形态经渲染核对"
 },
 "visual_reading": {
  "focus": "中央'维度目录'大圆环（最大直径+中心位）——依据: 阅图尺寸独占",
  "start": "页题'一、项目目标'(2@59.4,12.2)→大圆228'维度目录'→左圆254'方法论建设'+四胶囊→S带247→（对称）右圆256'平台能力完善'+四胶囊→五竖线下行→三能力面板(平台化/标准化/一体化)→底座八词+图标",
  "zones": "页题带(y12.2-40.4)/三圆横列带(y135.2-272)/S带间隙区(x367.8-411.4与548.4-591.6)/五竖线通道(x403.1-572.3,y267.8-322.6)/三能力面板带(y344.2-456.7)/底座椭圆带(y429.1-473.3)",
  "channels": "左右汇聚通道=胶囊列贴圆缘(S带居间)；下行通道=五竖线(165/166自圆底/239/241贯穿229/230/171下行)；托底通道=大椭圆60横贯",
  "feedback_vs_forward": "本页为汇聚结构：左方法论+右平台能力→中央维度目录（目标），再自上而下落到三能力面板——无反馈回环"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(2)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "大圆环228+标签108", "x": 411.7, "y": 135.2, "w": 136.5, "h": 136.5},
  {"name": "左圆grp255(254方法论建设)", "x": 291.2, "y": 164.8, "w": 77.3, "h": 77.3},
  {"name": "右圆grp257(256平台能力完善)", "x": 591.6, "y": 164.8, "w": 77.3, "h": 77.3},
  {"name": "S形闪电带247/279", "x": 367.8, "y": 182.9, "w": 224.2, "h": 39.0},
  {"name": "左/右胶囊纵列", "x": 77.0, "y": 114.0, "w": 185.0, "h": 155.0},
  {"name": "五竖线通道", "x": 403.1, "y": 267.8, "w": 169.2, "h": 54.8},
  {"name": "三能力面板(4/25/37)", "x": 106.3, "y": 344.2, "w": 747.4, "h": 112.5},
  {"name": "底座椭圆60/81+八词图标带", "x": 72.8, "y": 429.1, "w": 814.4, "h": 44.2}
 ]},
 "encoding_table": [
  {"role": "页题'一、项目目标'", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本(2)", "connect": "范围(统领,B)", "color_rgb": "tx1系", "text": "一、项目目标", "effect": "无", "non_color_backup": "页题位"},
  {"role": "总目标大圆环(228+108)", "position": "(411.7,135.2,136.5x136.5)", "container": "slide", "shape": "ellipse gradFill+顶部标签", "connect": "汇聚终点(B)", "color_rgb": "gradFill(无单RGB)+ln继承", "text": "维度目录", "effect": "无", "non_color_backup": "直径独占+中心位+竖排标签"},
  {"role": "左圆'方法论建设'(grp255/254)", "position": "(291.2,164.8,77.3x77.3)", "container": "组255", "shape": "ellipse gradFill", "connect": "支持(D,胶囊邻接)", "color_rgb": "gradFill", "text": "方法论建设", "effect": "无", "non_color_backup": "圆形+四胶囊贴缘"},
  {"role": "右圆'平台能力完善'(grp257/236/256)", "position": "(591.6,164.8,77.3x77.3)", "container": "组257", "shape": "ellipse grpFill", "connect": "支持(D)", "color_rgb": "grpFill(继承组填充)", "text": "平台能力完善", "effect": "无", "non_color_backup": "同左圆对称"},
  {"role": "左右八胶囊(258系/336系)", "position": "左x77-184/右x592-699,y114-269", "container": "两列", "shape": "胶囊(roundRect系)", "connect": "汇聚(D,贴圆缘)", "color_rgb": "浅色系(渲染)", "text": "统一方法论/自上而下设计/维度现状梳理/映射/维度目录运营｜维度目录建设/统一维度查询/维度标准管理/维度运用", "effect": "无", "non_color_backup": "纵列贴圆次序"},
  {"role": "S形闪电带(247fH/279)", "position": "(367.8/548.4,182.9,43.6x39.0)", "container": "圆间隙", "shape": "custGeom(闪电带)", "connect": "支持(D,居间)", "color_rgb": "fill noFill ln=srgbClr 00B900 w9525", "text": "-", "effect": "无", "non_color_backup": "S形态+镜像对称(247 flipH/279正向)"},
  {"role": "五竖线(165/166/171/239/241)", "position": "x403.1-572.3,y267.8-322.6", "container": "圆→面板通道", "shape": "line(noFill)", "connect": "范围(D,上→下无箭头)", "color_rgb": "noFill(线色继承/待WPS终验)", "text": "-", "effect": "无", "non_color_backup": "五线纵列位置"},
  {"role": "三能力面板(4/25/37)", "position": "(106.3/362.1/617.9,344.2,235.8x112.5)", "container": "slide", "shape": "roundRect gradFill", "connect": "范围覆盖(长条131/132,B)", "color_rgb": "gradFill", "text": "平台化:统一录入/统一展示/统一查询｜标准化:名称/属性/口径标准化｜一体化:指标引用/标签引用", "effect": "无", "non_color_backup": "等宽三栏+面板标题"},
  {"role": "顶部圆角长条(131/132)", "position": "面板顶带(y≈336-344)", "container": "面板上缘", "shape": "roundRect长条", "connect": "-", "color_rgb": "浅色(渲染)", "text": "(面板区标题带)", "effect": "无", "non_color_backup": "横贯三面板"},
  {"role": "底座双椭圆(60/81)", "position": "(87.2,429.1,785.6x84)/(72.8,435.4,814.4x38)", "container": "slide底", "shape": "ellipse gradFill+3D / ellipse noFill", "connect": "支持(D,几何托底)", "color_rgb": "gradFill / noFill", "text": "-", "effect": "ellipse60=scene3d/sp3d立体", "non_color_backup": "椭圆托底形态独占"},
  {"role": "八能力词+12枚小图标(custGeom 347840)+9小圆(ln6AC464)", "position": "y≈389-440横带", "container": "底座带", "shape": "文本+custGeom图标+ellipse小圆", "connect": "-", "color_rgb": "custGeom fill=srgbClr 347840(深绿)/小圆gradFill ln=6AC464", "text": "(八词见B2a l1/l2)", "effect": "无", "non_color_backup": "图标-词一一配对横排"}
 ],
 "rebuild_spec": {
  "bindings": "5条cxn(165/166/171/239/241)全部无绑定——按坐标直绘不补绑",
  "d_edges": "E02/E03(胶囊→圆)、E06(chevron指向)、E07(五竖线方向)全D：只还原图形事实；chevron247/279勿加箭头属性",
  "groups": "9组：grp255/257(圆+标签)、组144(波形光带130等)、组278(中缝白色图形簇272-277)、289/296/311/318/325(小图标组)——全部含group_xfrm_chain，子对象abs_*校验",
  "unbound_lines": "165(524.2,270.3,0x17.5)/166(552.6,267.8,0x33.8)/171(572.3,301.6,0x21.0)/239(403.1,290.4,0x31.2)/241(449.8,276.3,0x22.9)五条竖line原样",
  "special_objects": "custGeom×20+(闪电247flipH/279、波形130、白色图形簇272-277、小图标12枚)路径整体搬运禁手画；ellipse60保scene3d+sp3d；两小椭圆229/230(130.7x12.8)薄椭圆光带原样；gradFill渐变对象(228/4/25/37/圆组/小圆)保留渐变定义"
 },
 "refinement": [
  {"id": "R2-12", "severity": "P0", "location": "S形闪电带247/279", "issue": "custGeom路径+247带flipH镜像——路径画反或漏flipH即失去对称光带形态（复刻退化高危）", "fix_for_replica": "custGeom路径整体搬运；247保flipH、279无flip；ln=00B900 w9525；WPS目检两带镜像对称", "status": "open"},
  {"id": "R2-13", "severity": "P0", "location": "custGeom小图标群+3D椭圆", "issue": "12枚347840小图标/波形带/白色图形簇全为custGeom——重绘必走样；ellipse60丢3D塌成平椭圆", "fix_for_replica": "custGeom路径+组结构原样；60保scene3d+sp3d", "status": "open"},
  {"id": "R2-14", "severity": "P1", "location": "五竖线", "issue": "无绑定裸线，复刻易漏画或错接圆/面板", "fix_for_replica": "五线坐标直绘（见unbound_lines）；目检五线自圆底带贯至面板顶带", "status": "open"},
  {"id": "R2-15", "severity": "P1", "location": "右圆grpFill(236)", "issue": "236填充=grpFill继承组257——脱离组重建将失去填充", "fix_for_replica": "组257结构原样重建，236留在组内；WPS目检右圆着色", "status": "open"},
  {"id": "R2-16", "severity": "P2", "location": "渐变/继承色WPS终验", "issue": "全页大头对象为gradFill/grpFill——A无单RGB，渲染明暗已阅图核对，色值待WPS终验", "fix_for_replica": "渐变定义XML原样搬运，禁平涂替换", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】chevron247/279指向", "disposition": "保持原样", "action": "无箭头属性原样；图外按'左→中→右'记序两读备案"},
  {"u": "U2【语义】光带229/230+组144", "disposition": "保持原样", "action": "按装饰复刻（薄椭圆+波形custGeom），不注入语义"},
  {"u": "U3【边】五竖线方向", "disposition": "保持原样", "action": "无箭头裸线直绘；上→下方向由位置承载，不加箭头"}
 ]
}

# ============ p5 目录页（章二指针） ============
R["pages"]["p5"] = {
 "schema_check": {
  "adopted": "全稿目录图式（2/4）：与p2同构（同文本框2@339.25,184.35,276.5x308.4+slideLayout4版式）；run绿集={行2-6}=二、项目思路+2.1标签与业务目录关系+2.2维度与业务目录关系+2.3标签与维度的关系+2.4维度&标签目录（XML 11绿runs vs 11灰runs像素双核）；行1'一、项目背景和目标'回落灰A6A6A6",
  "rejected": [
   "沿用p2行1绿：本章指针已移交行2-6（视觉模型误报'行1绿'已被像素+XML双否——复刻以XML为准）",
   "给'二、项目思路'行加底条/图标",
   "把绿行写成同色不同粗：绿行与灰行同为b=1，仅色异"
  ],
  "reason": "XML run直读（slide5: 11绿runs=二、+2.1-2.4全部，11灰runs含一、/三、/3.1/3.2/四）；像素对账行2-6绿、行1/7-10灰A6A6A6"
 },
 "visual_reading": {
  "focus": "五行绿块(2.1-2.4子块缩进+章行)——依据: 像素实测唯一彩色区",
  "start": "目录绿条→行2'二、项目思路'(绿)→行3-6(2.1-2.4绿,缩进)下行→行7-10(灰)",
  "zones": "目录标题带(版式)/条目列(339.25,184.35,276.5x308.4)/绿行组(y≈215-369)/灰行组(余)",
  "channels": "同p2：run色二态+30.84pt行距；绿=当前章(含全部子节)",
  "feedback_vs_forward": "不适用（导航页）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "目录条目文本框(2)", "x": 339.25, "y": 184.35, "w": 276.5, "h": 308.4},
  {"name": "绿行组(行2-6)", "x": 339.25, "y": 215.2, "w": 276.5, "h": 154.2},
  {"name": "版式目录|CONTENTS带", "x": 0, "y": 0, "w": 340, "h": 540}
 ]},
 "encoding_table": [
  {"role": "目录十条目(单框十段)", "position": "(339.25,184.35,276.5x308.4)", "container": "slide层", "shape": "rect文本框(id2)", "connect": "导航范围(B)", "color_rgb": "行2-6=srgbClr 00B050加粗(11 runs)；行1/7-10=schemeClr bg1+lumMod65000(→A6A6A6)加粗", "text": "同p2十行(同源复制)", "effect": "无", "non_color_backup": "两级缩进(章/节)+行距"},
  {"role": "版式装饰", "position": "版式层", "container": "slideLayout4", "shape": "目录绿条+右装饰", "connect": "-", "color_rgb": "同p2", "text": "目录 | CONTENTS", "effect": "无", "non_color_backup": "四目录页共用"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn",
  "d_edges": "无（导航边不入图）",
  "groups": "无组",
  "unbound_lines": "无",
  "special_objects": "与p2共用txBody复制，仅run色边界不同（绿集={2,3,4,5,6}）"
 },
 "refinement": [
  {"id": "R2-17", "severity": "P0", "location": "绿行边界", "issue": "绿集={2-6}五行11 runs——边界错一位（如含行1或漏2.4）即错章指针", "fix_for_replica": "按XML run分组着色；渲染像素抽验行2-6=(0,176,80)、行1/7=(166,166,166)", "status": "open"},
  {"id": "R2-18", "severity": "P2", "location": "版式复用", "issue": "同p2 R2-6", "fix_for_replica": "四页共版式", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【映射】后四章页号", "disposition": "图外标注", "action": "同p2处置（三、→p16+，四、→p23+）"},
  {"u": "U2【结构】2.3三页复用", "disposition": "保持原样", "action": "同p2处置"}
 ]
}

# ============ p6 二、项目思路--2.1标签的概念（四段+双谱系+四列体系） ============
R["pages"]["p6"] = {
 "schema_check": {
  "adopted": "上下双段图式：上段=三分类卡横排（1.事实标签61/2.规则标签62/3.模型标签64三卡,卡描述+例子框）被两条浅绿右向长箭头夹穿——244(146.2,126.7,618.8x15.4,fill=6AC464直值,rightArrow形状)贴卡描述框上方骑'客观→主观'、65(147.1,236.4,同规格)贴例子框下方骑'静态→动态'构成双谱系；中缝三custGeom横括号1361/1366(ln00B900,rot5400000+flipH,gradFill)/1371(ln44BD35,rot5400000+flipH)分别括列二/列三+列四容器；下段'四、标签体系'四列（属性字段16/标签40/标签群:客群43/标签知识:画像47）+左栏行轨51（体系建设路径/概念/实例两行y394.3-423.1/430.9-525.5）+四句底注(168/164/166/162按x=157.6/329.9/503.4/672.6对齐)+画像列实例pic142(image9.jpeg 98x91@692,434)；页首四段文（一、标签定义7/二、标签作用10+5双份/三、标签分类13/四、标签体系15）",
  "rejected": [
   "把双箭头读成时序流程：rightArrow两端词'客观→主观/静态→动态'是谱系轴非步骤（B2a E07/E08）",
   "给三卡加连线：卡间无连线（渲染验证），并列关系",
   "把括号1361/1366/1371改drawn brace或矩形：custGeom横括号rot90°+flipH专属形态（合同U6开口两可）",
   "删id10保id5（或反之）不记录：二、标签作用双份同文同位（id10 z=3底/id5 z=53顶）——渲染重叠不显",
   "把画像pic142重绘为文本：位图原样"
  ],
  "reason": "A p6 54对象/0cxn/5特殊；阅图p6确认三卡+双绿箭头穿行+四列+人物图片；括号视觉x区间经B2a组变换核实（1361括列二/1366括列二容器/1371括列三+列四）——注：B2a原文1361括列二、1366括列二容器表述按x区间唯一贴合锁定配对"
 },
 "visual_reading": {
  "focus": "两条贯穿页面的绿色长箭头（618.8pt宽独占）——依据: 阅图最长彩色元素",
  "start": "页题→一、标签定义(40.5)→二、标签作用(64.9)→三、标签分类(91.1)→三卡+上箭头'客观→主观'→下箭头'静态→动态'→四、标签体系(245.5)→四列自'属性字段'右行→底注四句",
  "zones": "页题带(y12.2-40.4)/四段标题带(y40.5-277.5)/三卡区(y≈130-236)/双箭头带(y126.7-142.1与236.4-251.8)/括号带(y视觉287-300)/四列体系区(y300-525.5)/行轨列(x36-157,y277-525.5)/底注带(y≈505-535)",
  "channels": "双谱系通道=两rightArrow横贯（上=认识论轴客观→主观/下=时间轴静态→动态）；体系通道=四列左→右递进(行轨'概念/实例'两行纵切)；括号通道=三custGeom横向配对",
  "feedback_vs_forward": "双箭头为属性谱系非时序；四列为体系建设路径递进（属性字段→标签→客群→画像，'客群由属性或标签生成'转化句文字明示）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(2)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "四段标题带(7/10/13/15)", "x": 35.6, "y": 40.5, "w": 891.9, "h": 237.0},
  {"name": "上谱系箭头(244)", "x": 146.2, "y": 126.7, "w": 618.8, "h": 15.4},
  {"name": "三卡区(61/62/64)", "x": 130.0, "y": 130.0, "w": 660.0, "h": 105.0},
  {"name": "下谱系箭头(65)", "x": 147.1, "y": 236.4, "w": 618.8, "h": 15.4},
  {"name": "横括号带(1361/1366/1371)", "x": 156.6, "y": 287.0, "w": 660.0, "h": 13.0},
  {"name": "四列体系(16/40/43/47)", "x": 130.0, "y": 300.0, "w": 700.0, "h": 225.5},
  {"name": "行轨列(51)", "x": 36.0, "y": 277.0, "w": 121.0, "h": 248.5},
  {"name": "底注四句(162-168)", "x": 130.0, "y": 505.0, "w": 700.0, "h": 30.0}
 ]},
 "encoding_table": [
  {"role": "页题'二、项目思路--2.1标签的概念'", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本(2)", "connect": "-", "color_rgb": "tx1系", "text": "二、项目思路--2.1标签的概念", "effect": "无", "non_color_backup": "页题位（正文页题格式固定）"},
  {"role": "四段标题句(7/10+5/13/15)", "position": "x35.6,y40.5/64.9/91.1/245.5,891.9宽", "container": "slide", "shape": "rect文本", "connect": "先后(编号一-四,B)", "color_rgb": "tx1系(13白底fill=bg1)", "text": "一、标签定义:…/二、标签的作用:…精准营销、差异化…/三、标签的分类:/四、标签体系:", "effect": "无", "non_color_backup": "编号+通栏横排"},
  {"role": "三分类卡(61/62/64)", "position": "上段三列(y≈130-236)", "container": "上段", "shape": "卡(描述+例子两框)", "connect": "并列(B,无连线)", "color_rgb": "浅色卡系(渲染)", "text": "1.事实标签:描述了实体的客观事实…例采购件标签/店铺开关标签｜2.规则标签:描述属性&度量的统计结果…例重量/体积标签/日销量TOP前10｜3.模型标签:描述对实体的评估与预测…例推荐产品/消费潜力", "effect": "无", "non_color_backup": "1./2./3.编号+等宽三列"},
  {"role": "上谱系轴(244)", "position": "(146.2,126.7,618.8x15.4)", "container": "三卡上方", "shape": "rightArrow(形状)", "connect": "先后(谱系,B文字)", "color_rgb": "fill=srgbClr 6AC464直值", "text": "客观→主观(两端词)", "effect": "无", "non_color_backup": "右向箭头形态+通栏长度"},
  {"role": "下谱系轴(65)", "position": "(147.1,236.4,618.8x15.4)", "container": "三卡下方", "shape": "rightArrow(形状)", "connect": "先后(谱系,B)", "color_rgb": "fill=srgbClr 6AC464", "text": "静态→动态(两端词)", "effect": "无", "non_color_backup": "同上"},
  {"role": "横括号(1361/1366/1371)", "position": "视觉y287-300横带(1361括x156.6-312.5/1366括x322.6-478.5/1371括x482.4-816.0)", "container": "列间配对带", "shape": "custGeom横括号(rot5400000+flipH)", "connect": "映射(D,括列容器)", "color_rgb": "1361/1366 gradFill+ln srgbClr 00B900 w6350；1371 ln srgbClr 44BD35(绿描边)", "text": "-", "effect": "无", "non_color_backup": "括号开口幅度=x区间配对(强)"},
  {"role": "四列体系(16/40/43/47)", "position": "y300-525四列", "container": "下段", "shape": "列容器+行框", "connect": "先后(路径,D列序)+包含(D行轨)", "color_rgb": "浅色系(渲染)", "text": "属性字段｜标签｜标签群:客群｜标签知识:画像", "effect": "无", "non_color_backup": "列序+行轨'概念/实例'两级"},
  {"role": "行轨(51)", "position": "(36,277,121x248.5)", "container": "下段左缘", "shape": "文本/轨", "connect": "范围(概念/实例两行)", "color_rgb": "tx1系", "text": "体系建设路径/概念/实例", "effect": "无", "non_color_backup": "行轨切分四列"},
  {"role": "四句底注(168/164/166/162)", "position": "y≈505-535四列底", "container": "下段", "shape": "文本", "connect": "范围(D,x对齐)", "color_rgb": "tx1系", "text": "（属性字段）用来表述用户某一特征的量化指标｜（标签）是沉淀下来的共性客户知识…｜（客群）是为某次活动或传播而提取…｜（画像）是用户的精确刻画…", "effect": "无", "non_color_backup": "四句x位与四列一一对齐"},
  {"role": "画像列实例图(pic142)", "position": "(692,434,98x91)", "container": "第四列", "shape": "pic(image9.jpeg)", "connect": "-", "color_rgb": "位图", "text": "(不入账)", "effect": "无", "non_color_backup": "画像列独占图片"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn——全页无连接线，箭头/括号全为形状",
  "d_edges": "E09(三分类↔双谱系落位)纯视觉对应：复刻零改动，图外标注'视觉暗示非文字'；E10-E13(列序)、E14-E17(行轨包含)、E18(底注归属)按位复刻不加注",
  "groups": "0组(top_level=54无组容器)——括号虽经组变换讨论但XML为顶层custGeom，rot5400000+flipH原值",
  "unbound_lines": "无cxn；两条rightArrow为形状非线",
  "special_objects": "rightArrow×2(6AC464平涂直值)；custGeom横括号×3(1361:228.9,214.8,11.3x155.9 rot5400000 fH/1366:394.9,214.8同规格/1371:642.9,129.0,12.7x328.8 rot5400000 fH)——三枚路径相同尺寸不同，禁手画；pic142原位"
 },
 "refinement": [
  {"id": "R2-19", "severity": "P0", "location": "双谱系箭头(244/65)", "issue": "rightArrow形状+6AC464+两端词——误用连接线或漏两端词即失'双谱系'核心论证", "fix_for_replica": "形状原样(618.8x15.4)；词'客观/主观/静态/动态'按源位贴箭头两端", "status": "open"},
  {"id": "R2-20", "severity": "P0", "location": "横括号1361/1366/1371", "issue": "custGeom+rot5400000+flipH三联变换——漏rot或flipH则括号竖起/开口反向，x区间配对(1361/1366括列二、1371跨列三+四)即瓦解", "fix_for_replica": "三枚custGeom路径+rot+flipH全保；WPS目检开口朝向与B2a视觉x区间一致", "status": "open"},
  {"id": "R2-21", "severity": "P1", "location": "id5/id10双份(合同U5)", "issue": "'二、标签的作用'双份同文同位(z:10底/5顶)——保留双份无碍渲染，删除需留痕", "fix_for_replica": "保顶id5即可(被完全遮挡的id10可省略,构建说明留痕)；或双份全保z序", "status": "open"},
  {"id": "R2-22", "severity": "P1", "location": "底注x对齐", "issue": "四句底注与四列对应仅靠x位(157.6/329.9/503.4/672.6)——复刻错位即错列归属", "fix_for_replica": "四句x坐标按源直落；渲染后核对各句首字对其列左缘", "status": "open"},
  {"id": "R2-23", "severity": "P2", "location": "定义句原空格(合同U3)", "issue": "must_preserve原空格——重排文本易丢", "fix_for_replica": "按XML原值逐字(含空格)复刻+校注", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【映射】三分类↔双谱系落位", "disposition": "图外标注", "action": "零图形改动；'事实=客观静态/规则=客观动态/模型=主观动态'落位暗示入澄清清单"},
  {"u": "U2【归属】底注↔列", "disposition": "保持原样", "action": "按x位复刻（R2-22）"},
  {"u": "U3【原文】原空格", "disposition": "保持原样", "action": "XML原值+校注"},
  {"u": "U4【图】pic142文字", "disposition": "保持原样", "action": "位图搬运"},
  {"u": "U5【重复】id5/id10", "disposition": "已裁决", "action": "z序直读：id10(z3)底/id5(z53)顶——保顶组id5，id10留痕可省（R2-21）"},
  {"u": "U6【括号】开口朝向", "disposition": "保持原样", "action": "custGeom原样，配对由x区间锁定；开口两读入澄清清单"}
 ]
}

# ============ p7 二、项目思路--2.1标签与业务目录关系 ============
R["pages"]["p7"] = {
 "schema_check": {
  "adopted": "三区概念映射图式：页首两论断横条242（35.6,51.8,891.9x65.7）——左'标签'概念图区（上卡59/45: FFB200面卡ln EBC6AF+FFF0CC底卡的黄双层卡,内含业务panel'场景分析→实体/特征1-3→打标'+图pic60/61+图标级连线cxn142/147[0D0D0D,dash,尾triangle,无绑定]）经'承载于'竖箭头cxn184（192.8,298.1,0.5x64.5,fH,尾triangle,dash,end绑定125#0）落到下卡38/46（同黄双层卡,'系统'panel系统表+功能点+'由…支撑'横线cxn155[fH,211.4,378.8,27.9x0,尾triangle,dash]）；中部'业务数据目录'绿panel216（372.6,124.5,288.6x380.6,fill BEFFBE=accent2@20+80,ln00B900）内L1-L5五级分层+定义句；系统表经cxn214（bentConnector2,rot5400000 fV,双端绑定125#2→205#1）映射到L5；右侧'数仓当前标签'绿panel234（691.2,124.4,253.6x380.6）三主体列（商品主体219物/销售主体222事/店铺主体226组织）+cxn239（bent3,rot10800000,240#1→209#3尾triangle）自L3指向三列+cxn217（bent3,rot10800000 fV,悬空,目录↔数仓）+大肘形包络线cxn238（bent4,rot16200000 fH fV,702.5,150.6,127.6x233.1）环抱三列",
  "rejected": [
   "把cxn238读成流向线：bent4+rot+双flip为包络标注（'三主体同属数仓当前标签'归并），非数据流（合同U3）",
   "给cxn217补绑定或语义词：无绑定无关系词，目录↔数仓相邻语义按面板位置承载（合同U2）",
   "把黄双层卡压扁成单卡：59/45与38/46均为FFF0CC底+FFB200面两层（阴影式双层）",
   "把cxn142/147当页面级连线：概念图内图标级连线，长度<32pt",
   "给L1-L5五级加图形连线：分层包含由文字+缩进承载（B2a E11-E14文字明示）"
  ],
  "reason": "A p7 75对象/9cxn（3双端+1end-only+5无绑定）+4组；箭头端XML实测九条全尾triangle+prstDash=dash；阅图p7确认黄双卡/绿双panel/肘形线环抱右列"
 },
 "visual_reading": {
  "focus": "两大绿panel（业务数据目录/数仓当前标签,占页面中部+右部各25%宽）与左列黄卡——依据: 阅图最大色块分布",
  "start": "页首两论断(242)→左上'标签'卡(概念图+打标)→'承载于'竖箭头→左下'系统'卡(系统表/功能点)→cxn214肘形→中部目录L1-L5→cxn239→右三主体列→cxn238包络",
  "zones": "论断带(y51.8-117.5)/左上标签卡(23.6-328.5,y124.8-309)/承载于通道(x192.8,y298.1-362.6)/左下系统卡(23.6-328.5,y344.4-504.8)/目录panel216(372.6-661.2,y124.5-505.1)/数仓panel234(691.2-944.8,y124.4-505)/panel间隙走线区(x328.5-372.6与661.2-691.2)",
  "channels": "左内通道=142/147图标短线；垂直通道=184'承载于'；跨区通道=214(系统表→L5)肘形rot90、239(L3→三主体)肘形rot180、217(目录↔数仓)悬空肘形；右内通道=238包络",
  "feedback_vs_forward": "论断一'标签对L3打标'由239（L3→主体列）图形化——自目录向数仓的映射；184承载于=标签概念→系统落地的向下依赖；238=归并非流向"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题+论断带", "x": 35.6, "y": 12.2, "w": 891.9, "h": 105.3},
  {"name": "左上标签卡(59/45)", "x": 23.6, "y": 124.8, "w": 304.9, "h": 184.2},
  {"name": "承载于竖线(184)", "x": 192.8, "y": 298.1, "w": 0.5, "h": 64.5},
  {"name": "左下系统卡(38/46)", "x": 23.6, "y": 344.4, "w": 304.9, "h": 160.9},
  {"name": "目录panel(216)", "x": 372.6, "y": 124.5, "w": 288.6, "h": 380.6},
  {"name": "数仓panel(234)", "x": 691.2, "y": 124.4, "w": 253.6, "h": 380.6},
  {"name": "214肘形通道", "x": 252.6, "y": 334.4, "w": 72.2, "h": 191.7},
  {"name": "239肘形通道", "x": 649.7, "y": 330.9, "w": 58.0, "h": 52.0},
  {"name": "238包络区", "x": 702.5, "y": 150.6, "w": 127.6, "h": 233.1}
 ]},
 "encoding_table": [
  {"role": "页首两论断(242)", "position": "(35.6,51.8,891.9x65.7)", "container": "slide", "shape": "rect文本", "connect": "映射/支持(B文字)", "color_rgb": "tx1系", "text": "①业务场景中按照实体进行标签的打标…与业务数据目录的L3业务对象一致（即标签是对L3进行打标）②数仓建设中根据业务需求对主体进行了打标…", "effect": "无", "non_color_backup": "①②编号横排"},
  {"role": "标签概念卡(59面/45底)", "position": "(25.0,124.8,303.6x184.2)/(24.5,124.9,304.1x184.1)", "container": "左上", "shape": "roundRect双层(FFF0CC底+FFB200面)", "connect": "承载(经184,B)", "color_rgb": "面=FFB200直值 ln EBC6AF w12700；底=FFF0CC(accent6@lumMod20+lumOff80)", "text": "业务panel:场景分析→实体/特征1-3→打标", "effect": "无", "non_color_backup": "黄双层卡形态（底卡偏移出阴影缘）"},
  {"role": "系统概念卡(38面/46底)", "position": "(24.6,344.4,304x159.4)/(23.6,344.4,304.9x160.9)", "container": "左下", "shape": "roundRect双层同上", "connect": "承载终点", "color_rgb": "同上双值", "text": "系统panel:系统表+功能点+'由…支撑'", "effect": "无", "non_color_backup": "同构双层"},
  {"role": "业务数据目录panel(216)", "position": "(372.6,124.5,288.6x380.6)", "container": "中部", "shape": "roundRect", "connect": "映射终点(214)/包含L1-L5(B文字)", "color_rgb": "fill BEFFBE(schemeClr accent2 lumMod20 lumOff80→终值) ln=00B900 w6350", "text": "业务数据目录: L1-L5五级分层+各级定义句", "effect": "无", "non_color_backup": "绿panel+五级行结构"},
  {"role": "数仓当前标签panel(234)", "position": "(691.2,124.4,253.6x380.6)", "container": "右侧", "shape": "roundRect", "connect": "映射终点(239)/归并(238包络,D)", "color_rgb": "fill BEFFBE ln=00B900 w6350", "text": "数仓当前标签:商品主体(物)/销售主体(事)/店铺主体(组织)三列", "effect": "无", "non_color_backup": "三列+物/事/组织三注"},
  {"role": "承载于竖箭头(184)+词(185)", "position": "(192.8,298.1,0.5x64.5)+词贴线", "container": "左列中缝", "shape": "straightConnector1(fH)", "connect": "end绑定125#0系统表；词'承载于'(B)", "color_rgb": "ln 0D0D0D 尾triangle dash", "text": "承载于", "effect": "无", "non_color_backup": "单端绑定+骑词双证"},
  {"role": "由…支撑横线(155)+词(144)", "position": "(211.4,378.8,27.9x0)", "container": "系统卡内", "shape": "straightConnector1(fH)", "connect": "尾triangle落系统表侧(B:词+几何)", "color_rgb": "ln 0D0D0D 尾triangle dash", "text": "由…支撑", "effect": "无", "non_color_backup": "词位骑线"},
  {"role": "图标级连线(142/147)", "position": "(175.9,210.7,31.4x0.3)/(197.6,239.0,21.2x26.1 fV)", "container": "标签卡内", "shape": "straightConnector1(fV/fV)", "connect": "依赖(D,概念图内部)", "color_rgb": "ln 0D0D0D 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "短线贴图标"},
  {"role": "系统表→L5肘形(214)", "position": "(252.6,334.4,72.2x191.7)", "container": "左下→目录跨区", "shape": "bentConnector2 rot5400000 fV", "connect": "双端绑定125#2→205#1(xml)", "color_rgb": "ln 0D0D0D w12700 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "rot90肘形走向"},
  {"role": "L3→三主体肘形(239)", "position": "(649.7,330.9,58x52)", "container": "目录→数仓跨区", "shape": "bentConnector3 rot10800000", "connect": "双端绑定240#1→209#3(xml)", "color_rgb": "ln 0D0D0D w12700 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "rot180肘形"},
  {"role": "目录↔数仓悬空肘形(217)", "position": "(649.6,213.8,62.5x101.8)", "container": "两panel间隙", "shape": "bentConnector3 rot10800000 fV", "connect": "无绑定——语义按面板相邻(D,合同U2)", "color_rgb": "ln 0D0D0D w12700 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "位置骑两panel间隙"},
  {"role": "大肘形包络线(238)", "position": "(702.5,150.6,127.6x233.1)", "container": "数仓panel内", "shape": "bentConnector4 rot16200000 fH fV", "connect": "归并标注(D,环抱三列,合同U3)", "color_rgb": "ln 0D0D0D w12700 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "包络形态(rot270+双flip)"},
  {"role": "概念图配图(pic60/61/3/39)", "position": "(94,163,197x133)/(80,191,151x105)/(68,398,121x100)/(72,360,227x139)", "container": "左两卡内", "shape": "pic", "connect": "-", "color_rgb": "位图", "text": "(不入账)", "effect": "无", "non_color_backup": "人物/表格图形占位"}
 ],
 "rebuild_spec": {
  "bindings": "9cxn: 双端214(125#2→205#1)/239(240#1→209#3)/241(176#3→203#1)；end-only 184(→125#0)；无绑定155/147/142/217/238——绑定与悬空均按XML原样，不补不删",
  "d_edges": "E03/E04(142/147图标级)与E09(217相邻语义)与E10(238归并)D级：只还原图形事实；241(特征→L3)双端绑定已升CONFIRMED照建",
  "groups": "4组(169/180/183等图标组)——子对象abs_*坐标校验；概念图文本坐标折叠于组内（合同U4），复刻按组变换落位",
  "unbound_lines": "155(fH,211.4,378.8,27.9x0)/147(fV,197.6,239,21.2x26.1)/142(fV,175.9,210.7,31.4x0.3)/217(rot10800000 fV,649.6,213.8,62.5x101.8)/238(rot16200000 fH fV,702.5,150.6,127.6x233.1)——五条全0D0D0D+尾triangle+dash，原样直绘",
  "special_objects": "rot肘形四支(214:5400000 fV/217:10800000 fV/238:16200000 fH fV/239:10800000)为WPS高危——rot+flip+绑定三属性逐一保；黄双层卡四片(FFF0CC底偏移+FFB200面)；白底绿环圆点组(50/65/181等,FFFFFF fill ln008B00 w6350)"
 },
 "refinement": [
  {"id": "R2-24", "severity": "P0", "location": "cxn238大包络线", "issue": "bent4+rot16200000+fH+fV四变换叠加——漏任一属性包络变直线/反向，'三主体归并'标注消失", "fix_for_replica": "四属性+dash+尾triangle全保；WPS目检环抱三列(视觉x649.7-882.8,y203.3-330.9)", "status": "open"},
  {"id": "R2-25", "severity": "P0", "location": "rot肘形组(214/217/239)", "issue": "三条肘形各带rot+flip组合——先例RV教训：rot肘形最易丢变换", "fix_for_replica": "214(5400000 fV)/217(10800000 fV)/239(10800000)逐条三属性对账", "status": "open"},
  {"id": "R2-26", "severity": "P0", "location": "九条dash+尾triangle纪律", "issue": "本页全部cxn为虚线尾箭头（XML实测）——实线化/去箭头即改变源稿语言", "fix_for_replica": "九条一律prstDash=dash+tailEnd triangle", "status": "open"},
  {"id": "R2-27", "severity": "P1", "location": "黄双层卡偏移量", "issue": "底卡FFF0CC相对面卡FFB200有固定偏移(≈0.5-1pt)出阴影缘——合并单卡失立体感", "fix_for_replica": "双层各自坐标直落", "status": "open"},
  {"id": "R2-28", "severity": "P2", "location": "BEFFBE变换链", "issue": "fill=accent2 lumMod20000+lumOff80000——写成00B900平涂会过深", "fix_for_replica": "保schemeClr+变换或终值BEFFBE", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】142/147图标级连线", "disposition": "保持原样", "action": "短线原样，方向按尾triangle；图外标注概念图内部"},
  {"u": "U2【边】217目录↔数仓", "disposition": "保持原样", "action": "悬空原样不补绑；语义入澄清清单"},
  {"u": "U3【图形】238包络线", "disposition": "保持原样", "action": "归并标注原样（R2-24），不当流向线加箭头语义"},
  {"u": "U4【坐标】组内文本折叠", "disposition": "保持原样", "action": "按组变换落位，以渲染效果为准"},
  {"u": "U5【图】pic60/61/3", "disposition": "保持原样", "action": "位图原位搬运"}
 ]
}

# ============ p8 二、项目思路--2.2维度的概念（企业维度树） ============
R["pages"]["p8"] = {
 "schema_check": {
  "adopted": "树形来源图式：根'企业维度'42（x46-113,y152-208绿框）分三大支——43内部业务系统(核心)/92数据建模需求/106外部数据（一级, y152-208列）；二级73业务运营系统/76管理支撑系统/93衍生计算维度/100跨系统整合维度(三级)/107第三方数据服务/108公共开放数据（y208-316）；三级77客户相关维度/79(经120)/81组织架构维度/83资产维度/94市场环境数据/96(经99)/101跨系统整合维度(四级)/114地理与环境维度（y316-356）；每行类别右侧配示例框（x435-538间隙无线,同排邻接）；示例列右缘装饰轨线cxn128（754.9,123.0,0.2x230.1,双端绑定78→118,竖线）+右上'维度字段来源'面板129（823.0,148.3,115.7x168.2,fill bg1 ln B4E6AC w3175,四项01-04）+绿箭头cxn131（773.6,232.5,49.4x0.1,fV,尾triangle,ln00B050,end绑定129#1）；下半页'三、维度的作用'四卡（159/158/157/156: 193.7x124.5白roundRect@y404.9+色带头round2SameRect 160=00B900/161=FFB200/162=6AC464/163=121212,01-04编号）+定义句50/作用句122两横条；树连线=18条bentConnector3双端绑定(ln B4E6AC w3175,无箭头)+2条单端",
  "rejected": [
   "把cxn128读成语义边：示例列右缘装饰轨线（B2a U1），不入边账本但图形保留",
   "把树连线加箭头：18条树线全无箭头端（XML实测116/119端型空），层级包含靠线的归属不靠方向",
   "合并同名'跨系统整合维度'三级93/100与四级：两行同名系原文，层级仅靠连线区分（合同U2）——复刻须保100→101连线",
   "把'核心'标注48当第三支：是43上方的标注词",
   "把四卡头四色统一：160/161/162/163四色各异（accent2/6/3/4）系分卡编码"
  ],
  "reason": "A p8 78对象/20cxn(18双端+2end-only)+0组；箭头端XML实测仅131尾triangle；阅图p8确认绿根框三分树+右侧示例列+四色卡"
 },
 "visual_reading": {
  "focus": "根'企业维度'与三分树干（左半页树形占2/3幅面）——依据: 阅图连线密度分布",
  "start": "页题→定义句50(一、维度的定义/来源)→根42→三分支下行(43/92/106)→逐级行+右侧示例框→右上'维度字段来源'面板→下半页'三、维度的作用'122→四卡01-04左→右",
  "zones": "页题带(y12.2-40.4)/定义句带(y54.1-141.8)/树区(x46-538,y142-356)/示例框列(x538-755)/轨线128(x754.9,y123-353.1)/来源面板129(x823-938.7,y148.3-316.5)/作用句带(y364.6-452.3)/四卡区(x71.5-909.1,y404.9-529.4)",
  "channels": "树通道=18条B4E6AC肘形（根→一级3条111/112/113、一级→二级43→73/76(86/88)、92→93(103)/100(104)、106→107/108(109/110)、二级→三级73→77(90)/79(120)、76→81(91)/83(121)、93→94(98)/96(99)、100→101(105)、107→114(116)、108→117(119)）；示例通道=同排邻接无线；面板通道=131绿箭头",
  "feedback_vs_forward": "纯包含树自根下行——无反馈；'维度字段来源'面板为旁注（与页首来源句互证）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(25)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "定义/来源句(50)", "x": 35.6, "y": 54.1, "w": 891.9, "h": 87.7},
  {"name": "企业维度树区", "x": 46.0, "y": 142.0, "w": 492.0, "h": 214.0},
  {"name": "示例框列", "x": 538.0, "y": 142.0, "w": 217.0, "h": 214.0},
  {"name": "轨线128+来源面板(129)", "x": 754.9, "y": 123.0, "w": 184.0, "h": 230.1},
  {"name": "作用句(122)", "x": 46.1, "y": 364.6, "w": 891.9, "h": 87.7},
  {"name": "四卡区(156-163)", "x": 71.5, "y": 404.9, "w": 837.6, "h": 124.5}
 ]},
 "encoding_table": [
  {"role": "页题'二、项目思路--2.2维度的概念'", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本(25)", "connect": "-", "color_rgb": "tx1系", "text": "二、项目思路--2.2维度的概念", "effect": "无", "non_color_backup": "页题位"},
  {"role": "定义+来源句(50)", "position": "(35.6,54.1,891.9x87.7)", "container": "slide", "shape": "rect文本", "connect": "支持(B文字)", "color_rgb": "tx1系", "text": "一、维度的定义：维度是用于观察和分析业务数据的视角…二、维度的来源：主数据+业务枚举类字段+外部数据国行标", "effect": "无", "non_color_backup": "一/二编号两段"},
  {"role": "根框'企业维度'(42)", "position": "(46,152,67x56)", "container": "树区", "shape": "roundRect绿框", "connect": "包含根(111/112/113三线)", "color_rgb": "绿系(渲染,与一级同式)", "text": "企业维度", "effect": "无", "non_color_backup": "根位独占"},
  {"role": "三级类别框(43/92/106/73/76/93/100/107/108等)", "position": "x129.8-389.1纵向三列级", "container": "树区", "shape": "roundRect行框", "connect": "包含(双端绑定树线)", "color_rgb": "浅色行框(渲染)", "text": "内部业务系统/数据建模需求/外部数据/业务运营系统/管理支撑系统/衍生计算维度/跨系统整合维度(三级)/第三方数据服务/公共开放数据", "effect": "无", "non_color_backup": "行位+树线归属(层级唯一载体)"},
  {"role": "叶维度框(77/79/81/83/94/96/101/114/117)", "position": "y316-356行", "container": "树区", "shape": "框", "connect": "包含(90/120/91/121/98/99/105/116/119)", "color_rgb": "浅色", "text": "客户相关维度/产品相关维度/组织架构维度/资产维度/市场环境数据/地理与环境维度/跨系统整合维度(四级)/基于业务规则生成/基于时间窗口计算", "effect": "无", "non_color_backup": "末级行位"},
  {"role": "'核心'标注(48)", "position": "(163.7,152.7)", "container": "43上方", "shape": "文本", "connect": "判断(B)", "color_rgb": "tx1系", "text": "核心", "effect": "无", "non_color_backup": "贴43上方"},
  {"role": "示例框列(78/118等)", "position": "x538-755同排", "container": "示例列", "shape": "白框", "connect": "支持(D,同排邻接)", "color_rgb": "白底浅边", "text": "CRM/ERP/HR/RFM/…(示例词,B2a u1-u4注)", "effect": "无", "non_color_backup": "同排右邻"},
  {"role": "装饰轨线(128)", "position": "(754.9,123.0,0.2x230.1)", "container": "示例列右缘", "shape": "bentConnector3竖线", "connect": "双端绑定78#3→118#3(但语义=装饰轨线)", "color_rgb": "ln B4E6AC w3175", "text": "-", "effect": "无", "non_color_backup": "右缘纵贯位置"},
  {"role": "维度字段来源面板(129)+绿箭头(131)", "position": "(823.0,148.3,115.7x168.2)/(773.6,232.5,49.4x0.1 fV)", "container": "右上", "shape": "roundRect面板+straightConnector1", "connect": "依赖(B:131 end绑定129#1+面板题)", "color_rgb": "面板fill=bg1 ln B4E6AC w3175；131 ln=00B050 w6350 尾triangle", "text": "维度字段来源:01提供分析视角/02保证一致性,建立关联/03支持业务过滤与筛选/04构建技术业务沟通桥梁", "effect": "无", "non_color_backup": "01-04编号+独立面板位"},
  {"role": "作用句(122)", "position": "(46.1,364.6,891.9x87.7)", "container": "下段", "shape": "rect文本", "connect": "支持(B)", "color_rgb": "tx1系", "text": "三、维度的作用：", "effect": "无", "non_color_backup": "段题横条"},
  {"role": "四作用卡(156-163)", "position": "(71.5/286.5/500.3/715.4,404.9,193.7x124.5)", "container": "下段", "shape": "roundRect白卡+round2SameRect色带头(6pt高@y404.9)", "connect": "并列(B,01-04)", "color_rgb": "带头四色:160=00B900(accent2)/161=FFB200(accent6)/162=6AC464(accent3)/163=121212(accent4)；卡=FFFFFF", "text": "01提供分析视角…/02保证一致性…/03支持过滤筛选…/04构建沟通桥梁…", "effect": "无", "non_color_backup": "四色带头一一区分四卡(强)"}
 ],
 "rebuild_spec": {
  "bindings": "20cxn全保：双端18条(86:43#3→73#1/88:43#3→76#1/90:73#3→77#1/91:76#3→81#1/98:93#3→94#1/99:93#3→96#1/103:92#3→93#1/104:92#3→100#1/105:100#3→101#1/109:106#3→107#1/110:106#3→108#1/111:42#3→43#1/112:42#3→106#1/113:42#3→92#1/116:107#3→114#1/119:108#3→117#1/120:73#3→79#1/128:78#3→118#3)；end-only 121(悬空→83#1)/131(悬空→129#1)——起点悬空原样不补",
  "d_edges": "E19-E27(类别↔示例框同排邻接)D级：无线，复刻零画；E10(121起点=76)按几何贴合落位",
  "groups": "0组——全页顶层平铺",
  "unbound_lines": "无完全悬空线（20条中18双端2单端）",
  "special_objects": "树线18条bentConnector3多带fV(86/90/91/98/103/104/109/110/111/112/113/116/120)——flipV逐条保；四色带头round2SameRect(6x193.7)四色各异禁统一；131为全页唯一箭头线(ln00B050尾triangle)"
 },
 "refinement": [
  {"id": "R2-29", "severity": "P0", "location": "18条树线双端绑定", "issue": "层级语义唯一载体=连线归属（同名'跨系统整合维度'两级尤甚）——漏一条线即改变层级结构", "fix_for_replica": "18条绑定+idx逐条对账表复刻；渲染后核对'100→101'与'93→94/96'两簇", "status": "open"},
  {"id": "R2-30", "severity": "P0", "location": "四卡色带头四色", "issue": "00B900/FFB200/6AC464/121212四色编码四卡——统一色即失分卡语义", "fix_for_replica": "四带头各按XML色值；WPS目检四色各异", "status": "open"},
  {"id": "R2-31", "severity": "P1", "location": "cxn121起点悬空", "issue": "仅end绑定83资产维度——起点按几何=管理支撑系统76，复刻易错接组织架构81", "fix_for_replica": "线位(389.1,196.7)原样直绘贴76右侧；不补绑定", "status": "open"},
  {"id": "R2-32", "severity": "P1", "location": "树线flipV批量", "issue": "12条fV——批量生成易整体漏flip", "fix_for_replica": "逐条属性表落盘；抽三条WPS目检肘形方向", "status": "open"},
  {"id": "R2-33", "severity": "P2", "location": "cxn128语义", "issue": "双端绑定但为装饰轨线（B2a U1）——复刻保留但勿当语义边解读", "fix_for_replica": "按绑定原样建；账本外标注", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【线】cxn128装饰轨线", "disposition": "保持原样", "action": "图形保留（含双端绑定），不入语义边"},
  {"u": "U2【层级】同名跨系统整合维度", "disposition": "保持原样", "action": "两条同名行+连线100→101全保（R2-29）"},
  {"u": "U3【边】121起点", "disposition": "图外标注", "action": "按几何记76→83，绑定原样悬空"},
  {"u": "U4【词】'基于业务规则生成/基于时间窗口计算'", "disposition": "保持原样", "action": "生成方式名原词保留，勿改'维度'后缀"}
 ]
}

# ============ p9 二、项目思路--2.2维度与业务目录关系（四panel联动） ============
R["pages"]["p9"] = {
 "schema_check": {
  "adopted": "四panel联动图式：页首三论断2（35.6,52.5,891.9x84.3）；左'维度'panel 38（13.3,175.4,175.6x306.6,fill D0EFCD ln D3F0CE）内定义句+视角网格（分析视角1/2/3×视角字段1/2/3,组72/78/82圆点31.1⌀+连线86/87[009200系绿小线]/88[06BD59,fV,begin绑定85#3]）；中'业务'panel 20/59黄双层（219.1,175.4,205.1x306.7 FFF0CC底+FFB200面 ln EBC6AF）三场景并列（组34/36/41圆点45.4⌀ gradFill+pic60/61人物表图形）+关系词211'分析对象'贴cxn91（bent2,fV,悬空→39#4,尾triangle,dash,ln009200 w19050）；中右'系统'panel 45/71黄双层（443.1,177.5,220.8x307.8）三组系统表+字段+绿小线122/123/124（06BD59,尾triangle,123/124带fH fV）+关系词127'信息承载于'贴cxn126（bent3,begin绑定40#3,尾triangle,dash）；右'业务数据目录'绿panel 70（677.2,162.6,268.3x325.1,BEFFBE ln00B900）L1-L5五级+两关系词133/134'映射为'贴cxn131（straight fV,565.6,404.9,126.8x1.6,尾triangle,dash）/132（bent3,611.1,444→694.1,尾triangle）；长竖弯线cxn128（bent3,rot5400000 fH fV,324.8,204.1,18.4x527.6,双端绑定84#4→121#2,尾triangle,ln009200 w3175）纵贯左半页",
  "rejected": [
   "把86/87/88绿小线配对升CONFIRMED：无绑定（88仅begin），就近配对系D（合同U1）",
   "把cxn128读作普通竖线：rot90°+双flip后为'视觉y≈459-477贯通x70.2-597.8的长横弯轨'（B2a E13双端绑定升格但语义两读）",
   "给三panel间添加箭头：panel间关系由关系词（分析对象/信息承载于/映射为×2）+各自线承载，无额外线",
   "把黄双层压扁单卡：20/59与45/71均双层（同p7）",
   "把'映射为'两线合并：131/132两条各贴一词各指一端"
  ],
  "reason": "A p9 95对象/11cxn(1双端+2begin+1end+7无绑定)+13组；箭头端XML实测全尾triangle（91/126/131带dash）；阅图p9确认四panel横列+底轨长线+绿小线簇"
 },
 "visual_reading": {
  "focus": "右绿panel'业务数据目录'（L1-L5五级行+两'映射为'入口）——依据: 阅图右侧色块+关系词密度",
  "start": "三论断(52.5)→左维度panel(定义句+视角网格)→绿小线上行→中业务panel三场景→'分析对象'91→中右系统panel三组表字段→'信息承载于'126→'映射为'131/132→右目录L1-L5→底部长弯轨128回贯",
  "zones": "论断带(y52.5-136.8)/维度panel(13.3-188.9,y175.4-482)/业务panel(205-424.2,y175.4-482.1)/系统panel(443.1-663.9,y177.5-485.3)/目录panel(677.2-945.5,y162.6-487.7)/长弯轨128(x324.8纵贯y204.1-731.7原始框,视觉横贯底部)/关系词带(211@中panel底/127@系统panel底/133/134@目录panel左)",
  "channels": "视角通道=86/87/88绿小线（就近配对）；场景→目录通道=91'分析对象'；承载通道=126'信息承载于'；映射通道=131/132'映射为'×2；底轨=128长弯",
  "feedback_vs_forward": "论断二'同源关系'（维度↔目录）与论断三'归纳至L3'——91/126/131/132四线自左向右汇入目录panel，128底轨回贯左半（同源对照两读）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题+三论断(2)", "x": 35.6, "y": 12.2, "w": 891.9, "h": 124.6},
  {"name": "维度panel(38)", "x": 13.3, "y": 175.4, "w": 175.6, "h": 306.6},
  {"name": "业务panel(20/59)", "x": 205.0, "y": 175.4, "w": 219.2, "h": 306.7},
  {"name": "系统panel(45/71)", "x": 443.1, "y": 177.5, "w": 220.8, "h": 307.8},
  {"name": "目录panel(70)", "x": 677.2, "y": 162.6, "w": 268.3, "h": 325.1},
  {"name": "绿小线簇(86/87/88/122/123/124)", "x": 60.5, "y": 395.9, "w": 540.0, "h": 66.2},
  {"name": "关系词线(91/126/131/132)", "x": 135.3, "y": 387.3, "w": 558.8, "h": 76.8},
  {"name": "长弯轨128(视觉底部横贯)", "x": 70.2, "y": 459.0, "w": 527.6, "h": 18.4}
 ]},
 "encoding_table": [
  {"role": "三论断(2)", "position": "(35.6,52.5,891.9x84.3)", "container": "slide", "shape": "rect文本", "connect": "支持/依赖/映射(B文字)", "color_rgb": "tx1系", "text": "①维度来源于业务/分析场景…属性字段来自主数据+业务枚举类字段(如销售大区)+外部数据国行标②维度承载于系统中、系统数据已按业务数据目录治理、故维度可跟业务数据目录关联(同源关系)③维度会归纳至业务数据目录中、维度表可归纳至L3业务对象", "effect": "无", "non_color_backup": "①②③三段横排"},
  {"role": "维度panel(38)", "position": "(13.3,175.4,175.6x306.6)", "container": "左列", "shape": "roundRect", "connect": "汇聚(视角网格,B定义句)", "color_rgb": "fill=srgbClr D0EFCD ln=D3F0CE w12700", "text": "维度定义句+分析视角1/2/3×视角字段1/2/3网格", "effect": "无", "non_color_backup": "3x2网格独占"},
  {"role": "业务panel(20底/59面)", "position": "(219.1/217.8,177.4,205x305)", "container": "中列", "shape": "roundRect双层", "connect": "分析对象(91→场景,D词)", "color_rgb": "底FFF0CC+面FFB200 ln EBC6AF w12700", "text": "业务panel三场景(51引言句+场景1-3)", "effect": "无", "non_color_backup": "黄双层+三场景纵列"},
  {"role": "系统panel(45面/71底)", "position": "(443.1,177.5,218.9x304.6)/(443.1,177.5,220.8x307.8)", "container": "中右列", "shape": "roundRect双层", "connect": "信息承载于(126,B词)", "color_rgb": "同黄双层", "text": "系统panel:三组系统表+字段", "effect": "无", "non_color_backup": "三组纵列"},
  {"role": "目录panel(70)", "position": "(677.2,162.6,268.3x325.1)", "container": "右列", "shape": "roundRect", "connect": "映射终点(131/132)+包含L1-L5(B)", "color_rgb": "fill=BEFFBE ln=00B900 w6350", "text": "业务数据目录:L1数据域→L5数据属性五级", "effect": "无", "non_color_backup": "五级行+绿panel"},
  {"role": "视角绿小线(86/87/88)", "position": "(90.7,395.9,12.2x17.9)/(60.5,426.1,30.9x3.2)/(88.9,445.7,9.8x12.1 fV)", "container": "维度panel底", "shape": "straightConnector1", "connect": "汇聚(D,就近配对,88begin=85#3)", "color_rgb": "86/88 ln=06BD59 w3175、87 ln=009200 w3175,均尾triangle", "text": "-", "effect": "无", "non_color_backup": "三小线斜度各异"},
  {"role": "分析对象线(91)+词(211)", "position": "(135.3,411.9,183.9x17.5 fV)+词贴线", "container": "业务panel底", "shape": "bentConnector2", "connect": "end绑定39#4场景椭圆;词(B)", "color_rgb": "ln=009200 w19050 尾triangle dash", "text": "分析对象", "effect": "无", "non_color_backup": "词骑线"},
  {"role": "信息承载于线(126)+词(127)", "position": "(340.6,387.3,184.2x19.2)+词", "container": "系统panel底", "shape": "bentConnector3", "connect": "begin绑定40#3;词(B)", "color_rgb": "ln=009200 w19050 尾triangle dash", "text": "信息承载于", "effect": "无", "non_color_backup": "词骑线"},
  {"role": "系统内绿小线(122/123/124)", "position": "(499.7,413.1,28.4x17.1 fV)/(542.0,424.4,1.4x19 fH fV)/(568.0,415.5,19.6x17.9 fH fV)", "container": "系统panel内", "shape": "straightConnector1", "connect": "包含(D,三组内部上行)", "color_rgb": "ln=06BD59 w3175 尾triangle", "text": "-", "effect": "无", "non_color_backup": "三小线贴三组"},
  {"role": "映射为两线(131/132)+词(133/134)", "position": "(565.6,404.9,126.8x1.6 fV)/(611.1,444.0,83x17.1)+两词", "container": "系统→目录跨区", "shape": "straightConnector1/bentConnector3", "connect": "均悬空两端(131直/132弯);词×2(B)", "color_rgb": "ln=009200(131 w19050/132 w3175) 尾triangle 131dash", "text": "映射为/映射为", "effect": "无", "non_color_backup": "两线两词各指一端"},
  {"role": "长竖弯轨(128)", "position": "(324.8,204.1,18.4x527.6 rot5400000 fH fV→视觉底部横贯x70.2-597.8)", "container": "左半页底", "shape": "bentConnector3", "connect": "双端绑定84#4→121#2(xml,升CONFIRMED);语义两读(U2)", "color_rgb": "ln=009200 w3175 尾triangle", "text": "-", "effect": "无", "non_color_backup": "rot90+双flip长弯形态独占"},
  {"role": "概念图pic(60/61/48/3)", "position": "(264,214,153x146)/(250,295,130x150)/(475,235,183x225)/(475,236,184x153)", "container": "业务/系统panel内", "shape": "pic(blipFill 48为pic填充)", "connect": "-", "color_rgb": "位图", "text": "(不入账)", "effect": "无", "non_color_backup": "人物/表格图形占位"}
 ],
 "rebuild_spec": {
  "bindings": "11cxn: 双端128(84#4→121#2)；begin-only 88(85#3→悬)/126(40#3→悬)；end-only 91(悬→39#4)；悬空86/87/122/123/124/131/132——全部按XML原样",
  "d_edges": "E05(86/87/88配对)就近D：三小线按坐标落，不裁决配对；E13(128语义'逐对同源对照vs贯通底轨')两读入清单；E11/E12(131/132起点)按几何贴组",
  "groups": "13组(72/78/82视角圆点组/34/36/41场景圆点组/10/17/92/110/114/118系统组等)——abs_*校验",
  "unbound_lines": "86/87/122/123/124五条绿小线+131/132两条映射线均无绑定直绘；123/124带fH+fV、131/88/91/126带fV或dash——逐条属性保",
  "special_objects": "cxn128=rot5400000+fH+fV三变换长弯线（WPS高危top1）；黄双层卡两对(20/59,45/71)；圆点gradFill(22/39/43/75/80/84/112/116/120)与白底绿环点(ln008B00 w6350)两种;pic48为blipFill填充形状(非独立pic)"
 },
 "refinement": [
  {"id": "R2-34", "severity": "P0", "location": "cxn128三变换长弯线", "issue": "rot5400000+fH+fV叠加——任一丢失即从'底部横贯长轨'变回竖短线，页面骨架瓦解", "fix_for_replica": "三属性+双端绑定84#4→121#2全保；WPS目检视觉y≈459-477横贯x70.2-597.8", "status": "open"},
  {"id": "R2-35", "severity": "P0", "location": "四关系词骑线", "issue": "分析对象/信息承载于/映射为×2——词与线分离即失panel间关系全部语义（本页无其他载体）", "fix_for_replica": "四词按源位贴各自线；渲染后逐词核对其线端panel", "status": "open"},
  {"id": "R2-36", "severity": "P0", "location": "绿小线簇六条", "issue": "86/87/88/122/123/124无绑定+多flip组合——漏画/翻转错误即失'视角↔字段'与'三组上行'微结构", "fix_for_replica": "六条逐坐标+flip落盘；目检斜度走向", "status": "open"},
  {"id": "R2-37", "severity": "P1", "location": "D0EFCD/D3F0CE近似色", "issue": "维度panel fill D0EFCD与ln D3F0CE为近似浅绿——写成同值失描边层次", "fix_for_replica": "两值分别落（XML直值）", "status": "open"},
  {"id": "R2-38", "severity": "P2", "location": "pic48 blipFill", "issue": "系统panel图为形状blipFill填充非独立pic——重建方式不同", "fix_for_replica": "保持sp+blipFill结构", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【配对】86/87/88就近配对", "disposition": "保持原样", "action": "按坐标直绘不裁决；配对两读入澄清清单"},
  {"u": "U2【语义】128同源对照vs底轨", "disposition": "图外标注", "action": "绑定与形态原样；语义两读入清单（渲染后对照WPS再议）"},
  {"u": "U3【起点】131/132起点组", "disposition": "保持原样", "action": "按几何贴组（126落组110/118间、132贴118右缘）"},
  {"u": "U4【图】pic60/61/3/48", "disposition": "保持原样", "action": "位图/blipFill原样"}
 ]
}

# ============ p10 二、项目思路--2.3标签与维度的关系（四卡） ============
R["pages"]["p10"] = {
 "schema_check": {
  "adopted": "论断条+定义卡+2×2四卡图式：顶部核心论断条135（'标签和维度都是对业务对象的描述或分析,维度是框架、标签是框架内的具体内容,二者是包含关系'，白底横条@y56.8-105.4区内）；其下双定义行——1.维度711（88.1,156.2,809x49.3'抽象分类框架/视角/标准'）与2.标签141（88.1,199.7,809x44.9'维度下的具体值/细分结果'）两大卡675（49.5,127.1,858.9x124.5,fill FFFFFF ln D3F0CE w12700）内；下半页四卡2×2——623(49.6,294.9,251.2x215.6)/684(318.0,294.9,189.8x216.9)/693(525.5,294.9,183.1x216.9)/702(728.6,294.9,183.1x216.9)白卡，各卡头部=胶囊三件套（custGeom色块00B900+光带gradFill+图标custGeom fH fV）：标题'①父类与子类/②相互依赖/③标签可跨维度/④均归属业务对象'——胶囊双份堆叠（底系:组34[626]/45[49]/54[58]/63[67]；顶系:组5[12]/18[22]/26[30]/35[68]，z序顶系在上,文字相同渲染重叠不显）+画布外折叠遗留组(631/39/48/57/59/66/11/21/29@0.1,0.2)；卡内绿点3.6⌀(7/8/718/720/724/728)行首列表",
  "rejected": [
   "把四卡当流程加箭头：四卡为论断的四角度展开，0 cxn（B2a E11'四卡是对论断条的四角度展开'）",
   "卡3标题加'或分析视角'后缀：XML原文'标签可跨维度'——不采信口述（合同U2）",
   "删除两系胶囊之一不留痕或删顶系：顶系5/18/26/35渲染在上——保顶系可见（底系可省略留痕）",
   "把折叠遗留组搬回画布：@0.1,0.2画布外原值保留或省略留痕，勿移入版面",
   "给定义行加图标：两大定义行为纯文本行"
  ],
  "reason": "A p10 100对象/0cxn/18组/51特殊形状(custGeom胶囊三件套×10)；z序直读:34系(7-10位)先于5系(11-18位)→顶系5系在上；阅图p10确认论断条+两定义行+四卡单一清晰（双系重叠不显）"
 },
 "visual_reading": {
  "focus": "顶部论断条（页面唯一全宽强调条）——依据: 阅图+文字密度（核心论断句）",
  "start": "页题→论断条135→1.维度定义行→2.标签定义行→四卡自左上（①父类与子类）右上（②相互依赖）下行（③标签可跨维度④均归属业务对象）→卡内绿点列表",
  "zones": "页题带(y12.2-40.4)/论断条区(y56.8-127.1)/定义行区(y156.2-244.6)/四卡2x2区(y294.9-511.8,列x49.6/318/525.5/728.6)/卡头胶囊带(y294.9-330各卡)",
  "channels": "无连接线；通道=论断条→定义行→四卡的纵向总分结构+卡内绿点行列表",
  "feedback_vs_forward": "静态包含/依赖关系陈述页——无时序"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(139)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "论断条区(135/136)", "x": 53.5, "y": 56.8, "w": 854.8, "h": 48.6},
  {"name": "定义大卡(675)+两行(711/141)", "x": 49.5, "y": 127.1, "w": 858.9, "h": 124.5},
  {"name": "四卡2x2(623/684/693/702)", "x": 49.6, "y": 294.9, "w": 862.1, "h": 216.9},
  {"name": "卡头胶囊带(双系堆叠)", "x": 49.6, "y": 294.9, "w": 862.1, "h": 36.0}
 ]},
 "encoding_table": [
  {"role": "页题'二、项目思路--2.3标签与维度的关系'", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本(139)", "connect": "-", "color_rgb": "tx1系", "text": "二、项目思路--2.3标签与维度的关系", "effect": "无", "non_color_backup": "页题位"},
  {"role": "核心论断条(135)", "position": "(53.5,56.8,854.8x48.6区内)", "container": "组31式横幅(本页135)", "shape": "文本条", "connect": "包含总纲(B)", "color_rgb": "白底tx1字(渲染)", "text": "标签和维度都是对业务对象的描述或分析,维度是框架、标签是框架内的具体内容,二者是包含关系", "effect": "无", "non_color_backup": "全宽横条+首行位置"},
  {"role": "定义大卡(675)", "position": "(49.5,127.1,858.9x124.5)", "container": "定义区", "shape": "roundRect", "connect": "-", "color_rgb": "fill=srgbClr FFFFFF ln=D3F0CE w12700", "text": "-", "effect": "无", "non_color_backup": "容器描边浅绿"},
  {"role": "定义行1.维度(711)/2.标签(141)", "position": "(88.1,156.2,809x49.3)/(88.1,199.7,809x44.9)", "container": "卡675内", "shape": "rect文本行", "connect": "先后(1./2.编号,B)", "color_rgb": "fill未解析(A记'?'),渲染白底黑字", "text": "1.维度：维度是对事物进行分类、描述或分析的'视角'或'标准'…｜2.标签：是维度下的具体值或细分结果…", "effect": "无", "non_color_backup": "1./2.编号"},
  {"role": "四卡容器(623/684/693/702)", "position": "(49.6/318/525.5/728.6,294.9,251.2/189.8/183.1/183.1 x 215.6-216.9)", "container": "下半页", "shape": "roundRect白卡", "connect": "支持(四角度,B)", "color_rgb": "fill=srgbClr FFFFFF 无ln", "text": "-", "effect": "无", "non_color_backup": "2x2网格位"},
  {"role": "卡头胶囊三件套(双系)", "position": "各卡头部(如626@49.6,309.9区)", "container": "卡头(组34/45/54/63底+组5/18/26/35顶)", "shape": "custGeom×3:色块(00B900)+光带(gradFill,fH)+图标(fH fV)", "connect": "-", "color_rgb": "色块=schemeClr accent2(00B900)；光带gradFill；图标accent2", "text": "①父类与子类/②相互依赖/③标签可跨维度/④均归属业务对象", "effect": "无", "non_color_backup": "三件套构图(色块+光带+图标)四卡同构(强)"},
  {"role": "卡内绿点行(7/8/718/720/724/728)", "position": "各卡列表行首", "container": "卡内", "shape": "ellipse 3.6⌀", "connect": "-", "color_rgb": "fill=schemeClr accent2(00B900)", "text": "(行首项目符)", "effect": "无", "non_color_backup": "绿点列表式"},
  {"role": "画布外折叠遗留组(631/39/48/57/59/66/11/21/29)", "position": "@(0.1,0.2)画布外", "container": "spTree尾", "shape": "组(胶囊复制残迹)", "connect": "-", "color_rgb": "同胶囊系", "text": "(同标题文字)", "effect": "无", "non_color_backup": "画布外不可见"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn——纯卡片页",
  "d_edges": "E01-E11全部文字承载——复刻零线零箭头；四卡并列勿加流程符号",
  "groups": "18组：胶囊双系(底34/36/45/54/63+顶5/18/26/35)+折叠组(631/39/48/57/59/66/11/21/29)——复刻裁决:保顶系可见+折叠组省略留痕(或全量保z序)；组内三件套custGeom保持相对坐标",
  "unbound_lines": "无",
  "special_objects": "custGeom胶囊三件套×5簇（顶系四簇+论断区一簇36系）——色块/光带/图标三件构图禁拆散；图标fH fV照源"
 },
 "refinement": [
  {"id": "R2-39", "severity": "P0", "location": "卡3标题原文", "issue": "'标签可跨维度'无'或分析视角'后缀——口述与XML冲突，复原模式以XML为准（合同U2）", "fix_for_replica": "逐字复刻'标签可跨维度'；构建说明留痕口述差异", "status": "open"},
  {"id": "R2-40", "severity": "P0", "location": "胶囊双系堆叠(合同U1阻塞项)", "issue": "两系同位文字相同——全量重建会双倍对象且z序错则文字重影；只搬文字不搬构图则胶囊走样", "fix_for_replica": "保顶系(5/18/26/35)完整三件套重建；底系与折叠组省略并在构建说明留痕（z序证据已固化）", "status": "open"},
  {"id": "R2-41", "severity": "P1", "location": "custGeom三件套", "issue": "色块+光带(gradFill fH)+图标(fH fV)三件构图——手绘必走样", "fix_for_replica": "custGeom路径整体搬运×四簇；WPS目检四卡头同构", "status": "open"},
  {"id": "R2-42", "severity": "P2", "location": "定义行fill未解析", "issue": "A记fill='?'——需按XML再取（渲染白底）", "fix_for_replica": "复刻时直查slide10.xml 711/141 fill原值", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【结构】胶囊双份堆叠+折叠组(阻塞项)", "disposition": "已裁决", "action": "z序直读34系底/5系顶→保顶系，折叠组省略留痕（R2-40）；渲染核对四卡标题单一清晰"},
  {"u": "U2【措辞】卡3标题", "disposition": "保持原样", "action": "XML原词复刻，口述差异留痕（R2-39）"}
 ]
}

# ============ p11 2.3(1) banner+逻辑+核心定义表 ============
R["pages"]["p11"] = {
 "schema_check": {
  "adopted": "banner+三区图式：顶部banner=组31（内含136白底横幅roundRect 854.8x48.6@53.5,56.8+正文135+关系词136——坐标折叠于组内,渲染位于顶部）'目录关系：标签和维度是业务数据目录的分析视角；标签和维度的数据来源为业务数据目录的L5'；大绿卡5（53.5,116.5,854.8x421.3,BEFFBE ln00B900）内三区——'一、逻辑'区：核心逻辑句13（139.4,122.1,656.2x50.7'表字段是数据的存储载体,维度是基于字段的分类视角,标签是维度下的具体标记的结果,经数据存储→分类逻辑→具体标记关联'）；'二、核心定义'区：graphicFrame表格8（80.8,210.4,803.2x144.9,3行3列:表字段/维度/标签×概念/核心定义/典型场景示例）；'三、具体关系(01)'白卡20（75,400,809x130.7+绿头条21 round2SameRect 00B900 809x6@397.7）+三行绿点条目27/28/30（109.7⌀3.6）+两例句23/24+关系核心句29",
  "rejected": [
   "把banner当slide层自由文本：135/136在组31内坐标折叠——复刻按组变换落位（合同U1）",
   "把表格8重画为文本行：graphicFrame原生表格整表搬运（3行3列结构）",
   "给'数据存储→分类逻辑→具体标记'画三框箭头：源为句内文字箭头（B2a E03/E04文字明示），无图形载体",
   "修掉29'多个字段）'多余右括号：XML原文保留（合同U2）",
   "把绿头条21加高或改色：6pt薄条00B900原值"
  ],
  "reason": "A p11 20对象/0cxn/1组+1gf；阅图p11确认浅绿banner+大绿卡+表格+白卡绿头条三区"
 },
 "visual_reading": {
  "focus": "顶部banner句（全页语义总纲）与白卡三行绿点列表——依据: 阅图色带+字号分布",
  "start": "页题→banner(目录关系两句)→一、逻辑核心句13→二、核心定义表格(表字段/维度/标签三行)→三、具体关系(01)白卡→三行绿点+两例+关系核心句",
  "zones": "banner区(y56.8-105.4)/逻辑句区(y122.1-172.8)/定义表区(y210.4-355.3)/具体关系白卡区(y397.7-530.7)",
  "channels": "无连接线；通道=三区纵向编号(一/二/三)+表格行列+绿点列表",
  "feedback_vs_forward": "静态定义页——'数据存储→分类逻辑→具体标记'为句内逻辑链非页面图形流"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(25)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "banner组31(136横幅)", "x": 53.5, "y": 56.8, "w": 854.8, "h": 48.6},
  {"name": "大绿卡(5)", "x": 53.5, "y": 116.5, "w": 854.8, "h": 421.3},
  {"name": "逻辑句(13)", "x": 139.4, "y": 122.1, "w": 656.2, "h": 50.7},
  {"name": "定义表gf(8)", "x": 80.8, "y": 210.4, "w": 803.2, "h": 144.9},
  {"name": "具体关系白卡(20/21)", "x": 75.0, "y": 397.7, "w": 809.0, "h": 133.0}
 ]},
 "encoding_table": [
  {"role": "页题'…关系(1)'", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本(25)", "connect": "-", "color_rgb": "tx1系", "text": "二、项目思路--2.3标签&维度与业务数据目录的关系（1）", "effect": "无", "non_color_backup": "页题位"},
  {"role": "banner横幅(组31:136+135)", "position": "渲染顶部(53.5,56.8,854.8x48.6)", "container": "组31(坐标折叠)", "shape": "roundRect白底+正文+关系词", "connect": "支持(B banner句)", "color_rgb": "136 fill=bg1(FFFFFF)；正文深绿字(渲染)", "text": "目录关系：标签和维度是业务数据目录的分析视角；标签和维度的数据来源为业务数据目录的L5", "effect": "无", "non_color_backup": "全宽横幅位"},
  {"role": "大绿卡(5)", "position": "(53.5,116.5,854.8x421.3)", "container": "slide", "shape": "roundRect", "connect": "-", "color_rgb": "fill=BEFFBE ln=00B900 w6350", "text": "-", "effect": "无", "non_color_backup": "全页容器"},
  {"role": "核心逻辑句(13)", "position": "(139.4,122.1,656.2x50.7)", "container": "卡5内", "shape": "rect文本", "connect": "先后(B句内→链)", "color_rgb": "tx1系", "text": "他们通过'数据存储→分类逻辑→具体标记'的关系形成关联，核心逻辑可以…", "effect": "无", "non_color_backup": "一、逻辑区首句"},
  {"role": "核心定义表(gf8)", "position": "(80.8,210.4,803.2x144.9)", "container": "卡5内", "shape": "graphicFrame表格3行3列", "connect": "并列/映射(B)", "color_rgb": "表格样式(白底绿系,渲染)", "text": "表头:概念/核心定义/典型场景示例｜表字段:数据库表存储数据的最小单位/物理存储载体｜维度:抽象视角或逻辑框架…｜标签:维度下的具体标记值/细分结果…(例age/gender/product_type;25-35岁/男等)", "effect": "无", "non_color_backup": "表格行序(表字段→维度→标签)"},
  {"role": "具体关系白卡(20)+绿头条(21)", "position": "(75,400,809x130.7)+(75,397.7,809x6)", "container": "卡5内底部", "shape": "roundRect+round2SameRect", "connect": "依赖/支持(B)", "color_rgb": "卡fill=srgbClr FFFFFF；头条fill=schemeClr accent2(00B900)", "text": "三、具体关系（01）：表字段是底层数据载体…", "effect": "无", "non_color_backup": "6pt绿薄头条独占"},
  {"role": "绿点行(27/28/30)+例句(23/24)+核心句(29)", "position": "y420.3-531.7三行", "container": "白卡20内", "shape": "ellipse绿点+文本", "connect": "依赖(B)", "color_rgb": "绿点fill=accent2(00B900)", "text": "表字段是数据在数据库中的实际存储形式…如birth_year…｜维度是对表字段的'业务化解读'…｜关系核心:维度通常依赖表字段存在 少数维度可能基于多个字段计算，…", "effect": "无", "non_color_backup": "绿点行列表式"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn",
  "d_edges": "全页文字承载（E01-E11）——零图形线",
  "groups": "组31（banner）——坐标折叠按组变换落位，渲染位(53.5,56.8)核验",
  "unbound_lines": "无",
  "special_objects": "graphicFrame表格8整表搬运（保3x3结构+表样式）；绿头条21(6x809)薄条形态；banner双页复用（p12同源）"
 },
 "refinement": [
  {"id": "R2-43", "severity": "P0", "location": "banner组31坐标折叠", "issue": "135/136在组内坐标≠渲染位——直接按子坐标落位banner会飞出画布（合同U1）", "fix_for_replica": "组31+组变换整体复刻，渲染核对banner在顶部y56.8-105.4", "status": "open"},
  {"id": "R2-44", "severity": "P0", "location": "原文'多个字段）'", "issue": "29句多余右括号系XML原文——'修正'即篡改（合同U2）", "fix_for_replica": "逐字保留+构建校注", "status": "open"},
  {"id": "R2-45", "severity": "P1", "location": "表格gf样式", "issue": "graphicFrame表格样式引用主题——重建表格样式漂移风险", "fix_for_replica": "整表XML搬运或逐格复刻表样式引用；WPS目检框线与表头底色", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【载体】banner组31折叠", "disposition": "保持原样", "action": "按组变换落位（R2-43）"},
  {"u": "U2【原文】多余右括号", "disposition": "保持原样", "action": "原值+校注（R2-44）"}
 ]
}

# ============ p12 2.3(2) banner+02/03卡+示例表 ============
R["pages"]["p12"] = {
 "schema_check": {
  "adopted": "banner+双卡+示例表图式：banner同p11（组31同源）；大绿卡5（53.5,116.5,854.8x421.1）内——'02'卡：白卡2（74.8,133.2,822.1x100.6）+绿头条18（round2SameRect 00B900 822.1x6@125.7）+正文4（121,157.4,711.6x76.5'维度确定后,需要通过具体值实现分类…年龄维度birth_year→18-25岁/26-35岁'）+绿点8/7；'03'卡：白卡10（73.8,255.4,822.1x135.5）+绿头条11（00B900@247.9）+三行绿点15/17/20（'字段取值是标签来源/基于字段计算/消费能力维度高消费标签monthly_spend>5000元'）；'四、示例'表：graphicFrame 21（218.5,421.8,457.4x110.4,4行3列:表字段(储存层)/维度(逻辑层)/标签(标记层)——出生年份/年龄/18-25、26-35…；row3维度列'消费时间'）",
  "rejected": [
   "把示例表row3'消费时间'改'消费能力'：疑源文笔误，按XML表格原值保留（合同U1）",
   "把02/03卡做成流程箭头衔接：两卡纵叠静态展开",
   "给示例表加'→'列：层级(储存层/逻辑层/标记层)为表头原词",
   "banner重画不复用：与p11同源（组31），漂移即两页不一致"
  ],
  "reason": "A p12 25对象/0cxn/1组+1gf；阅图p12确认banner+两白卡绿头条+底部示例表"
 },
 "visual_reading": {
  "focus": "两白卡的6pt绿头条与底部示例表——依据: 阅图结构三段式",
  "start": "页题→banner→02卡(标题句+例句+绿点2行)→03卡(标题+三行绿点)→四、示例表(表头储存/逻辑/标记三层→4行)",
  "zones": "banner区(y56.8-105.4)/02卡区(y125.7-233.8)/03卡区(y247.9-390.9)/示例表区(y421.8-532.2)",
  "channels": "无连接线；通道=02/03编号+表格行列",
  "feedback_vs_forward": "静态定义页——'储存层→逻辑层→标记层'为表头层级非流程图"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "banner(组31)", "x": 53.5, "y": 56.8, "w": 854.8, "h": 48.6},
  {"name": "大绿卡(5)", "x": 53.5, "y": 116.5, "w": 854.8, "h": 421.1},
  {"name": "02卡(2+18)", "x": 74.8, "y": 125.7, "w": 822.1, "h": 108.1},
  {"name": "03卡(10+11)", "x": 73.8, "y": 247.9, "w": 822.1, "h": 143.0},
  {"name": "示例表gf(21)", "x": 218.5, "y": 421.8, "w": 457.4, "h": 110.4}
 ]},
 "encoding_table": [
  {"role": "banner(组31同p11)", "position": "(53.5,56.8,854.8x48.6)", "container": "组31", "shape": "roundRect+文本", "connect": "支持(B)", "color_rgb": "同p11", "text": "目录关系：…分析视角；…数据来源为业务数据目录的L5", "effect": "无", "non_color_backup": "跨页同源banner"},
  {"role": "大绿卡(5)", "position": "(53.5,116.5,854.8x421.1)", "container": "slide", "shape": "roundRect", "connect": "-", "color_rgb": "BEFFBE ln00B900 w6350", "text": "-", "effect": "无", "non_color_backup": "容器"},
  {"role": "02卡(2+18+4)", "position": "(74.8,133.2,822.1x100.6)+头条(74.8,125.7,822.1x6)", "container": "卡5内", "shape": "roundRect白卡+round2SameRect绿头条", "connect": "包含/转化(B)", "color_rgb": "卡FFFFFF；头条accent2(00B900)", "text": "02 维度是分类框架、标签是框架下的具体值：维度确定后需通过具体值实现分类…例'年龄'维度下基于birth_year计算出年龄后划分为'18-25岁''26-35岁'等标签…", "effect": "无", "non_color_backup": "02编号+薄头条"},
  {"role": "03卡(10+11+13/16)", "position": "(73.8,255.4,822.1x135.5)+头条(73.8,247.9,822.1x6)", "container": "卡5内", "shape": "同02", "connect": "映射/依赖(B)", "color_rgb": "同02", "text": "03 表字段与标签的间接关联——通过维度衔接：表字段本身不是标签,但字段的'取值'是标签的来源…部分标签需要基于字段计算（非直接取值）…", "effect": "无", "non_color_backup": "03编号+三行绿点"},
  {"role": "绿点行(8/7/15/17/20)", "position": "两卡内行首", "container": "卡内", "shape": "ellipse 3.6⌀ accent2", "connect": "-", "color_rgb": "00B900", "text": "(行首项目符)", "effect": "无", "non_color_backup": "绿点列表式"},
  {"role": "示例表(gf21)", "position": "(218.5,421.8,457.4x110.4)", "container": "卡5内底部", "shape": "graphicFrame表格4行3列", "connect": "映射(B逐行)", "color_rgb": "表格样式(渲染绿系)", "text": "表头:表字段（储存层）/维度（逻辑层）/标签（标记层）｜出生年份/年龄/18-25、26-35…｜…｜row3维度列'消费时间'(原文如此)", "effect": "无", "non_color_backup": "三层表头+行序"}
 ],
 "rebuild_spec": {
  "bindings": "0 cxn",
  "d_edges": "全文字承载；示例表逐行映射为表格行非图形",
  "groups": "组31同p11复用",
  "unbound_lines": "无",
  "special_objects": "gf21表格整表搬运；两绿头条6pt原值；banner双页一致"
 },
 "refinement": [
  {"id": "R2-46", "severity": "P0", "location": "示例表row3'消费时间'", "issue": "与02卡正文'消费能力'不一致——改词即篡改表格原值（合同U1）", "fix_for_replica": "按XML表格原值'消费时间'复刻+构建校注留痕", "status": "open"},
  {"id": "R2-47", "severity": "P1", "location": "banner跨页一致", "issue": "p11/p12 banner同源——两次独立构建易漂移", "fix_for_replica": "同一组31资产复用两页", "status": "open"},
  {"id": "R2-48", "severity": "P2", "location": "表格样式", "issue": "同p11 R2-45", "fix_for_replica": "整表搬运", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【原文】row3消费时间", "disposition": "保持原样", "action": "原值+校注（R2-46）"},
  {"u": "U2【载体】banner折叠", "disposition": "保持原样", "action": "同p11处置"}
 ]
}

# ============ p13 二、项目思路--2.4维度&标签目录（数据目录枢纽） ============
R["pages"]["p13"] = {
 "schema_check": {
  "adopted": "全链路枢纽图式（全稿最复杂页,138对象）：顶部论断136'数据目录 打通业务-系统-数仓…枢纽'；左列业务panel118（21.2,106.8,226.2x160.7,FFB200面 ln EBC6AF）+系统panel115（20.8,309.8,226.7x152.6同黄）+概念图pic117/119/120+uturn回转箭头189(fH)/190(fH fV)（46AB34→XML原文=srgbClr D3F0CE+lumMod50000,fill）位于y89.8/y459.8+闭环六词；左大括号131（leftBrace rot16200000,ln CC7136直值）括业务+系统两panel底+词132'业务操作信息化'；中部数据目录大panel104（263.1,106.8,678.9x354.6,BEFFBE ln00B900）内：外层大弧custGeom 2（rot10800000 fV,fill=schemeClr accent1+lumMod50%+alpha15%——A记46AB34系扁平化近似,XML原值D3F0CE链）+白底106（290.4,151.2,401.4x290.7）+内层113（318.6,188.2,319.2x240.5,ln92D050 w12700）+五治理域标签组112系（108-112,z序6-10被113(z11)遮盖→渲染仅露标签头呈顶部横排'数据安全/数据质量/数据模型/数据标准/元数据'）+业务数据目录列195（L1数据域→L5数据属性五级,cxn387竖线end绑定201#0贴列侧）+指标数据目录列196（L1/L2/L3数据指标+分析视角+维度集343-346四chip扇形+L4维度&标签[NEW 384]+cxn221曲线双端绑定199↔194双triangle+词222'动态关联'+cxn342双端绑定301→283 head triangle+词341'分析视角'+cxn320/321/364/365绿008B00连线+cxn386双端220→194+cxn385 begin 219）+六属性组（业务/技术/管理×两列,350-378系,位于两列下方）+右大括号127（rot16200000,ln=srgbClr D3F0CE+lumMod50000——A记46AB34同上更正）括中右两panel+词128；右侧数仓panel105（707.3,151.2,219.3x290.6白底）+内168（ln92D050）数仓五层169（贴注171/172/178'不同度量与分析角度汇总叠加/以数据的方式记录业务的操作动作过程'）+源层元素179-188+绿线cxn175双端绑定173→177+词174'跨业务系统数据汇聚与建模'骑线+custGeom小箭头180/181（008B00=accent2系）+cxn247（L5→结构化,bent3,rot5400000 fV,悬空,尾triangle,dash,ln363636）与cxn248（双端201→243,对称成对）+底部三chip316/317/319金字塔排布+cxn303竖线",
  "rejected": [
   "把五治理域标签改横排重建：XML为纵stack于内层113后方（z序被遮）——复刻保z序原样，渲染自然呈'仅露头'（合同U2裁决：纵stack原值vs横排呈现→保纵stack+z序）",
   "把uturn189/190当流程箭头定向：回转指向无绑定，闭环六词环向按位置拼合（合同U6）",
   "给大弧custGeom2加箭头或读成流程线：无绑定无箭头属性——数据开发实现流按视觉推断（D级,合同U1）",
   "把247/248不对称处理：247悬空/248双端成对原样（合同U3）",
   "把左大括号131色改绿：ln=CC7136橙棕直值（右括号127才是D3F0CE lumMod50%绿灰）——两括双色系源稿事实"
  ],
  "reason": "A p13 138对象/13cxn(5双端+1begin+1end+6无绑定)+7组；箭头端XML实测221双tri/342 head tri/247/248/320/321/364/365/386尾tri带dash；括号线色本轮直读XML更正A的46AB34近似；z序直读106(z4)<108-112(z6-10)<113(z11)；阅图p13确认三区+顶部横排标签头+底部六词闭环"
 },
 "visual_reading": {
  "focus": "中部数据目录大panel（占幅面70%,内外三层嵌套+双目录列）——依据: 阅图面积+嵌套深度",
  "start": "顶部论断136→左业务panel(概念图+uturn189)→左括号131'业务操作信息化'→中部大panel:五治理域标签头(顶部横排)→白底106内双目录列(左195五级/右196指标列+NEW)→右括号127'数据体系/数据目录'辖域→右侧数仓panel五层→底部uturn190+闭环六词→cxn175绿线'跨业务系统数据汇聚与建模'",
  "zones": "论断带(y≈56.8-100)/左列panels(20.8-247.5,y106.8-462.4)/中部大panel104(263.1-942,y106.8-461.4)/内白106(290.4-691.8,y151.2-441.9)/内层113(318.6-637.8,y188.2-428.7)/双目录列(≈325-630,y200-430)/六属性组带(y≈430-530两列)/右数仓panel105(707.3-926.6,y151.2-441.8)/uturn回转带(y89.8与459.8)/括号通道(x162与640.1)",
  "channels": "左归并通道=131括号+词132；中内映射通道=221曲线(双tri'动态关联')/342('分析视角')/320/321/364/365(008B00绿线簇)/303竖线；列内包含通道=385/386/387三条363636细线；右汇聚通道=175绿线+词174；L5下挂通道=247/248对线；闭环通道=uturn189/190+六词",
  "feedback_vs_forward": "业务/系统→数据目录（左→中归并）；目录↔指标列动态关联（221双向）；L5→结构化/非结构化（247/248下行）；数仓→源层（175跨系统汇聚）——uturn双箭头构成度量回环（D级）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "论断带(136)", "x": 53.5, "y": 56.8, "w": 854.8, "h": 43.0},
  {"name": "业务panel(118)+pic117", "x": 21.2, "y": 106.8, "w": 226.2, "h": 160.7},
  {"name": "系统panel(115)+pic120", "x": 20.8, "y": 309.8, "w": 226.7, "h": 152.6},
  {"name": "uturn回转带(189/190)", "x": 230.8, "y": 89.8, "w": 160.0, "h": 389.6},
  {"name": "中部大panel(104)+大弧2", "x": 263.1, "y": 106.8, "w": 678.9, "h": 354.6},
  {"name": "内白106+内层113", "x": 290.4, "y": 151.2, "w": 401.4, "h": 290.7},
  {"name": "双目录列(195/196)", "x": 318.6, "y": 188.2, "w": 319.2, "h": 240.5},
  {"name": "六属性组带", "x": 263.1, "y": 430.0, "w": 500.0, "h": 100.0},
  {"name": "右数仓panel(105/168)", "x": 707.3, "y": 151.2, "w": 219.3, "h": 290.6},
  {"name": "左括号131+词132", "x": 20.8, "y": 340.5, "w": 291.8, "h": 9.4},
  {"name": "右括号127+词128", "x": 640.1, "y": 189.2, "w": 302.0, "h": 10.5}
 ]},
 "encoding_table": [
  {"role": "顶部论断(136)", "position": "(53.5,56.8,854.8x~43)", "container": "slide", "shape": "文本条", "connect": "支持(B)", "color_rgb": "白底tx1(渲染)", "text": "数据目录 打通业务-系统-数仓，让数据全链路协同，一体化建设和管理，是数据全生命周期体系化运营的枢纽", "effect": "无", "non_color_backup": "全宽首行"},
  {"role": "业务panel(118)", "position": "(21.2,106.8,226.2x160.7)", "container": "左列", "shape": "roundRect黄", "connect": "归并(经131括号,B词132)", "color_rgb": "fill=srgbClr FFB200 ln=EBC6AF w12700", "text": "业务panel(未来/现状概念图)+pic119/117", "effect": "无", "non_color_backup": "黄panel+概念图"},
  {"role": "系统panel(115)", "position": "(20.8,309.8,226.7x152.6)", "container": "左列", "shape": "roundRect黄", "connect": "归并(131)+固化句133(B)", "color_rgb": "同上", "text": "系统panel:'系统是业务操作结构的固化,是数据底层内容的源头'+pic120", "effect": "无", "non_color_backup": "同构黄panel"},
  {"role": "uturn回转箭头(189/190)+闭环六词(132系)", "position": "(230.8,89.8,160x16.9 fH)/(230.8,459.8,160x19.6 fH fV)", "container": "左列上下缘", "shape": "uturnArrow", "connect": "反馈(D,回转指向,合同U6)", "color_rgb": "fill=schemeClr accent1+lumMod50000(XML原值;A近似记46AB34)", "text": "(六词:业务结果度量等,B2a cyc)", "effect": "无", "non_color_backup": "uturn形态+fH/fV差异"},
  {"role": "左大括号(131)+词(132)", "position": "(162,340.5,9.4x291.8 rot16200000视觉横贯x20.8-312.6,y≈486)+词贴下方", "container": "左列底", "shape": "leftBrace", "connect": "范围(业务+系统→'业务操作信息化',B词)", "color_rgb": "ln=srgbClr CC7136 w9525(橙棕,XML直值)", "text": "业务操作信息化", "effect": "无", "non_color_backup": "括号横贯幅+词位"},
  {"role": "数据目录大panel(104)+大弧(2)", "position": "(263.1,106.8,678.9x354.6)+弧bbox(251.7,156.7,537.3x258.3 rot10800000 fV)", "container": "中部", "shape": "roundRect+custGeom弧", "connect": "枢纽容器(B论断)", "color_rgb": "panel=BEFFBE ln00B900 w6350；弧fill=accent1+lumMod50%+alpha15%(浅绿纱,XML原值)", "text": "-", "effect": "无", "non_color_backup": "三层嵌套容器(104>106>113)"},
  {"role": "五治理域标签(组112:108-112)", "position": "XML纵stack于106上缘后方(z6-10,被113 z11遮盖)", "container": "panel106内", "shape": "标签框×5", "connect": "范围(B:数据体系五域)", "color_rgb": "标签样式(渲染顶部横排露头)", "text": "数据安全/数据质量/数据模型/数据标准/元数据", "effect": "无", "non_color_backup": "纵stack+z序遮盖→'仅露头'呈现(强,勿改横排重建)"},
  {"role": "业务数据目录列(195)", "position": "内层113左列", "container": "113内", "shape": "五级行列", "connect": "包含(L1→L5,B文字)+387竖线(end绑定201#0)", "color_rgb": "行框浅色", "text": "L1数据域/L2数据主题/L3业务对象/L4数据汇总?/L5数据属性(五级,B2a dir1)", "effect": "无", "non_color_backup": "五级行序"},
  {"role": "指标数据目录列(196)+NEW(384)", "position": "内层113右列", "container": "113内", "shape": "列+四chip扇形+L4框", "connect": "动态关联(221)/分析视角(342)/包含(D)", "color_rgb": "chip/框浅色;NEW标注红系?(渲染)", "text": "L1/L2/L3数据指标+分析视角+维度集(四chip)+L4维度&标签[NEW]", "effect": "无", "non_color_backup": "NEW标注位+chip扇形"},
  {"role": "动态关联曲线(221)+词(222)", "position": "(412.6,290.2,29.3x63.9)", "container": "双列间", "shape": "curvedConnector3", "connect": "双端绑定199↔194(xml)+首尾双triangle", "color_rgb": "ln=srgbClr D3F0CE+lumMod50000 w6350(XML原值,同FD-1)", "text": "动态关联", "effect": "无", "non_color_backup": "双向曲线+骑词"},
  {"role": "分析视角肘形(342)+词(341)", "position": "(506.2,297.4,58.2x0.2 rot10800000 fV)", "container": "L3下方", "shape": "bentConnector2", "connect": "双端绑定301→283(xml)+head triangle", "color_rgb": "ln=363636 w6350 dash", "text": "分析视角", "effect": "无", "non_color_backup": "head箭头在L3侧(方向载体)"},
  {"role": "绿线簇(320/321/364/365)+竖线(303)", "position": "(451.9/545.0,y303.6-361.9四条fV)/(585.7,304.5,0.3x55.5)", "container": "列内", "shape": "straightConnector1/line", "connect": "包含/先后(D,金字塔+chip)", "color_rgb": "320/321/364/365 ln=008B00 w6350 尾triangle dash；303 ln=363636 w6350", "text": "-", "effect": "无", "non_color_backup": "四绿线斜向+竖线"},
  {"role": "列内细线(385/386/387)", "position": "(486.1,243,0x9.3)/(478.4,278.4,15.1x0.3 rot5400000)/(375,243.5,0.6x94.2)", "container": "双列内", "shape": "line/bentConnector3", "connect": "385 begin=219#2/386双端220#2→194#0/387 end=201#0", "color_rgb": "ln=363636 w6350(385)/w3175(386) 尾triangle dash(386)", "text": "-", "effect": "无", "non_color_backup": "列内层级贴线"},
  {"role": "六属性组(350-378系)", "position": "两目录列下方两列×三行", "container": "panel104下带", "shape": "组(业务/技术/管理属性×2)", "connect": "支持(D,x位置对应)", "color_rgb": "浅色组", "text": "业务属性/技术属性/管理属性(×两列,对应L4/L5与指标列)", "effect": "无", "non_color_backup": "两列三行组位"},
  {"role": "右括号(127)+词(128)", "position": "(640.1,189.2,10.5x593.4 rot16200000视觉横贯x348.6-942)+词", "container": "中右两panel", "shape": "leftBrace", "connect": "范围(B词'数据体系/数据目录'辖域)", "color_rgb": "ln=srgbClr D3F0CE+lumMod50000 w9525(绿灰,XML原值——A记46AB34已更正)", "text": "数据体系/数据目录(竖标137/138)", "effect": "无", "non_color_backup": "括号幅+双竖标"},
  {"role": "数仓panel(105/168)+五层(169)+贴注(171/172/178)", "position": "(707.3,151.2,219.3x290.6)+(735.6,188.2,183.4x240.5)", "container": "右列", "shape": "roundRect白底双层(ln92D050 w12700)", "connect": "包含五层(B)", "color_rgb": "fill=FFFFFF ln=92D050 w12700", "text": "数仓五层(贴注:不同度量与分析角度汇总叠加/以数据的方式记录业务的操作动作过程[两处相同,原文])", "effect": "无", "non_color_backup": "五层行+双贴注"},
  {"role": "跨系统汇聚绿线(175)+词(174)", "position": "(780,329.6,103x0)", "container": "数仓panel内", "shape": "line", "connect": "双端绑定173→177(xml)", "color_rgb": "ln=6AC464 w6350", "text": "跨业务系统数据汇聚与建模(骑线)", "effect": "无", "non_color_backup": "骑词+绿线"},
  {"role": "小箭头custGeom(180/181)", "position": "(785/805,388.6,12.8x15.1)", "container": "源层上方", "shape": "custGeom箭头", "connect": "先后(D)", "color_rgb": "fill=schemeClr accent2系(008B00渲染)", "text": "-", "effect": "无", "non_color_backup": "双小箭头位"},
  {"role": "L5下挂对线(247/248)", "position": "(385.5,345.7,13.4x33.3 rot5400000 fV 悬空)/(356.6,349.2,11.6x26.2 rot5400000 双端201#2→243#0)", "container": "L5下方", "shape": "bentConnector3×2", "connect": "247悬空(D)/248双端(xml)——对称成对", "color_rgb": "ln=363636 w3175 尾triangle dash", "text": "-", "effect": "无", "non_color_backup": "对线对称位"},
  {"role": "源层元素(179-188)+结构化241/非结构化243", "position": "数仓panel下带+中部下带", "container": "下带", "shape": "框/标签", "connect": "支持(247/248下挂)", "color_rgb": "浅色", "text": "源系统/源表源字段(结构化)｜文件集/文件(非结构化)", "effect": "无", "non_color_backup": "两组对位"},
  {"role": "概念图pic(117/119/120)", "position": "(68,319,177x139)/(76,124,160x131)/(62,151,130x103)", "container": "左两panel内", "shape": "pic", "connect": "-", "color_rgb": "位图", "text": "(不入账)", "effect": "无", "non_color_backup": "人物/表格图形"}
 ],
 "rebuild_spec": {
  "bindings": "13cxn: 双端221(199#3↔194#1)/248(201#2→243#0)/342(301#1→283#3)/386(220#2→194#0)/175(173#3→177#1)；begin 385(219#2→悬)；end 387(悬→201#0)；悬空247/320/321/303/364/365——全按原样",
  "d_edges": "E05/E06(uturn回转)、E18(大弧语义)、E22(247方向)、E24(六属性归属)、E26(闭环环向)D级：图形事实原样，语义入清单；治理域'纵stack原值'保z序(6-10<11)自然遮盖",
  "groups": "7组(112治理域/343-346 chip组/350-378属性组等)——组变换链校验",
  "unbound_lines": "247(rot5400000 fV)/320/321(fV)/364/365(fV)/303——六条dash+尾triangle(除303)逐条属性保",
  "special_objects": "custGeom大弧2(rot10800000 fV+alpha15%纱)与小箭头180/181；uturn×2(189fH/190fH fV)；双leftBrace(rot16200000双色系:131橙棕CC7136/127绿灰D3F0CE lumMod50)；curvedConnector3双tri(221)；全部rot肘形(342/386/247/248 rot5400000-10800000)WPS高危"
 },
 "refinement": [
  {"id": "R2-49", "severity": "P0", "location": "rot/flip密集区(13对象)", "issue": "大弧2/342/386/247/248/189/190/131/127/320/321/364/365全部带rot(+flip)——全稿rot密度最高页，任一丢失即结构错位", "fix_for_replica": "rot/flip逐对象属性表对账（13条）；WPS重点目检括号横贯位与uturn朝向", "status": "open"},
  {"id": "R2-50", "severity": "P0", "location": "色值FD-1更正落地", "issue": "大弧/uturn/221线/右括号A记46AB34——若复刻用了A扁平值,绿色饱和度偏高失'浅绿纱'层次", "fix_for_replica": "四处一律改XML原值:accent1(D3F0CE)+lumMod50000(+弧alpha15000)；渲染与源图对比明度", "status": "open"},
  {"id": "R2-51", "severity": "P0", "location": "五治理域纵stack+z序", "issue": "重建时把标签摆成整齐横排=改变源稿XML事实（渲染'露头'效果来自z序遮盖）", "fix_for_replica": "108-112按纵stack坐标+z序(<113)原样；WPS目检仅露标签头", "status": "open"},
  {"id": "R2-52", "severity": "P1", "location": "247/248对称对线", "issue": "一悬空一双端——补绑或删悬空线即破坏作者'成对'构型", "fix_for_replica": "两线各按绑定状态原样", "status": "open"},
  {"id": "R2-53", "severity": "P1", "location": "双贴注172/178同文", "issue": "两处'以数据的方式记录业务的操作动作过程'相同——勿当重复删除（原文如此）", "fix_for_replica": "两处逐字保留", "status": "open"},
  {"id": "R2-54", "severity": "P2", "location": "竖标137/138辖域", "issue": "'数据体系/数据目录'辖域两读（合同U5）", "fix_for_replica": "按源位复刻；语义入澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】大弧2起终点", "disposition": "图外标注", "action": "custGeom原样无箭头；'目录→数仓数据开发实现流'按视觉推断入清单"},
  {"u": "U2【形态】治理域纵stack", "disposition": "已裁决", "action": "保纵stack+z序遮盖（R2-51），渲染'露头'自然呈现"},
  {"u": "U3【边】247/248", "disposition": "保持原样", "action": "对线构型原样（R2-52）"},
  {"u": "U4【归属】六属性组对应", "disposition": "保持原样", "action": "按x位复刻，对应关系入清单"},
  {"u": "U5【层级】竖标辖域", "disposition": "图外标注", "action": "原样复刻+清单"},
  {"u": "U6【边】uturn环向", "disposition": "保持原样", "action": "uturn原样；六词环向按位置拼合入清单"},
  {"u": "U7【图】pic117/119/120", "disposition": "保持原样", "action": "位图原位"}
 ]
}

# ============ p14 二、项目思路--2.4维度&标签目录示例（分层结构三栏表） ============
R["pages"]["p14"] = {
 "schema_check": {
  "adopted": "三栏分层定义+双示例链图式：顶部要点卡93（51.5,47.9,854.8x119.2白底）内四行要点242（'L1-L2:引用业务数据目录的L1-L2;L3:是L2下标签&维度的细分,是相同属性L5的集合;同时在L1信息科技-L2数据管理下新增:L3基础规则数据。其余,可直接引用目前的标签表+维度表,如:商品标签表、电商商品信息表;L4:是L4的组成,是最小颗粒度的标签或维度'）；表头三枚3D色条custGeom 80（00B050'标签&维度目录分层结构'196宽）/82（00B050'定义'207宽）/83（06BD59'示例'336宽）@y202.6高25.8 lnFFFFFF；主体白卡207（92.8,239.6,761.9x251.8）；左列L1-L4级行（64/65/76/74标签+201/88/204/205行名'数据域/数据主题/维度集/标签、维度'+定义列）+左列绿色竖箭头12/55/52（straightConnector1,46AB34直值,尾arrow,x206.4,y267.6/327.8/405.0三段纵连）；示例列双链——零售链97（D0EFCD圆角'零售（电商运营）'）经166/167两条D0EFCD填充粗斜线（fH/正向,尾triangle,双端绑定97#2→98#0/99#0）分叉至98/99（电商订单/电商活动），再各下竖/斜线104/105（363636,悬空）汇至132（订单来源维度）/135,复经106/107（fill FFC000橙,双端132#2→162#0/end→161#0）至161/162（是否天猫渠道/双十一订单标签）；信息科技链94→95（数据管理）经竖线108至159（基础规则数据类）,再经cxn112（双端159#2→164#0）至164（人民币RMB）；x736.4处三条叠放竖线109/110/111（363636,悬空）+'数据管理→L3行'语义；三条横贯细线90/209/210（46AB34 w9525,dash?——XML实测90/209/210尾none dash）为行分隔",
  "rejected": [
   "把三条叠放竖线109/110/111合并为一条：作者叠画意图不明——按一条语义记账但复刻三条全保（合同U1）",
   "修正'L4:是L4的组成'笔误：原文逐字保留（合同U2）",
   "把示例链斜线改成直角折线：166/167为填充色粗斜线（fill D0EFCD）非细线",
   "把币种维度(705,374)单归一链：双属（信息科技链L3行+数据管理竖线指向）按版式原样（合同U3）",
   "把表头三色条平涂：custGeom+3D(lnFFFFFF)原样"
  ],
  "reason": "A p14 50对象/17cxn(4双端+1end+12悬空)；箭头端XML实测12/55/52尾arrow、166/167/104-112尾triangle、90/209/210尾none+dash；阅图p14确认三栏+双链竖箭头串"
 },
 "visual_reading": {
  "focus": "示例列双链的橙色FFC000下段（106/107填充线+终框）——依据: 阅图唯一橙色高亮",
  "start": "页题→顶部要点四行242→表头三色条80/82/83→左列L1-L4四行定义自上而下→示例列：零售链97→98/99→132/135→161/162纵行；信息科技94→95→159→164纵行→三条叠线区x736",
  "zones": "页题带(y12.2-40.4)/要点卡(y47.9-167.1)/表头色条带(y202.6-228.4)/主体白卡207(y239.6-491.4)/左列定义区(x92.8-300)/示例列区(x519-855,y250-491)/零售链(y275.5-449)/信息科技链(y275.5-449右段)/三叠竖线区(x736.4,y275.5-376.2)",
  "channels": "左列通道=12/55/52三条46AB34尾arrow竖箭头（层级包含演示）；零售链通道=166/167分叉斜线(D0EFCD粗)+104/105汇线+106/107橙线；信息科技通道=108竖线+112双端线；行分隔=90/209/210三条横线",
  "feedback_vs_forward": "层级包含自上而下（L1→L4）——竖箭头方向向下即包含方向；无反馈"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(10)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "要点卡(93/242)", "x": 51.5, "y": 47.9, "w": 854.8, "h": 119.2},
  {"name": "表头三色条(80/82/83)", "x": 92.8, "y": 202.6, "w": 762.5, "h": 25.8},
  {"name": "主体白卡(207)", "x": 92.8, "y": 239.6, "w": 761.9, "h": 251.8},
  {"name": "左列L1-L4行区", "x": 92.8, "y": 250.0, "w": 207.4, "h": 234.0},
  {"name": "零售链区(97-162)", "x": 519.0, "y": 250.4, "w": 164.4, "h": 199.0},
  {"name": "信息科技链区(94-164)", "x": 736.4, "y": 250.0, "w": 150.0, "h": 199.0},
  {"name": "左列竖箭头通道(12/55/52)", "x": 206.4, "y": 267.6, "w": 0.0, "h": 180.7}
 ]},
 "encoding_table": [
  {"role": "页题(10)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "二、项目思路--2.4维度&标签目录示例", "effect": "无", "non_color_backup": "页题位"},
  {"role": "顶部要点四行(242)", "position": "(61.2,51,891.9x112.9)", "container": "卡93内", "shape": "rect文本", "connect": "范围(B)", "color_rgb": "tx1系", "text": "L1-L2:引用…;L3:是L2下标签&维度的细分,是相同属性L5的集合;同时在L1信息科技-L2数据管理下新增:L3基础规则数据。其余,可直接引用…商品标签表、电商商品信息表;L4:是L4的组成,是最小颗粒度的标签或维度。(原文如此)", "effect": "无", "non_color_backup": "四行要点+分号结构"},
  {"role": "表头三色条(80/82/83)", "position": "(92.8/300.2/518.9,202.6,196/207.2/336.4x25.8)", "container": "表头带", "shape": "custGeom色条 3D", "connect": "范围(三栏)", "color_rgb": "80/82=srgbClr 00B050、83=srgbClr 06BD59；ln=FFFFFF w12700", "text": "标签&维度目录分层结构/定义/示例", "effect": "scene3d+sp3d(3D立体条)", "non_color_backup": "三色条三栏题(83绿略异)"},
  {"role": "L1-L4级行(64/65/76/74+201/88/204/205)", "position": "左列y250-485四行", "container": "白卡207内", "shape": "标签+行框", "connect": "包含(竖箭头演示,B)", "color_rgb": "行框浅色", "text": "L1数据域(公司顶层信息分类…)/L2数据主题(互不重叠数据的高层面分类…)/L3维度集(具有一定逻辑关系的标签/维度的组合)/L4标签、维度(最小颗粒度的维度/标签)", "effect": "无", "non_color_backup": "L1-L4行序+定义列"},
  {"role": "左列竖箭头(12/55/52)", "position": "(206.4,267.6/327.8/405.0,0x50.2/48.7/43.3)", "container": "左列行间", "shape": "straightConnector1", "connect": "包含(D,层级演示)", "color_rgb": "ln=srgbClr 46AB34 w15875 尾arrow(直值,本页无变换链)", "text": "-", "effect": "无", "non_color_backup": "三段纵连+箭头向下"},
  {"role": "零售链头(97)+分叉斜线(166/167)", "position": "(519,250.4,164.4x25.1 D0EFCD)/(550.2/601.2,275.5,51/48.4x27.9)", "container": "示例列", "shape": "roundRect+straightConnector1", "connect": "双端绑定97#2→98#0/99#0(xml)", "color_rgb": "97 fill=D0EFCD；线fill=D0EFCD ln=363636 w9525 尾triangle(166带fH)", "text": "零售（电商运营）→电商订单/电商活动", "effect": "无", "non_color_backup": "粗斜线分叉形态"},
  {"role": "零售链汇线(104/105)+L3行(132/135)", "position": "(550.1,329.5,99.4x44.4斜+0x44.4竖)", "container": "示例列", "shape": "straightConnector1×2", "connect": "悬空(几何贴合98/99→132/135)", "color_rgb": "ln=363636 w9525 尾triangle", "text": "订单来源维度/促销订单标签", "effect": "无", "non_color_backup": "斜+竖双线叠画"},
  {"role": "橙色终段(106/107)+L4行(161/162)", "position": "(550.1,399.0,99.4x50.2斜/0x50.2竖)", "container": "示例列", "shape": "straightConnector1×2", "connect": "106双端132#2→162#0/107 end→161#0", "color_rgb": "fill=srgbClr FFC000 ln=363636 w9525 尾triangle", "text": "是否天猫渠道/双十一订单标签", "effect": "无", "non_color_backup": "橙填充线独占(层级终点强调)"},
  {"role": "信息科技链(94/95→159→164)+竖线(108/112)", "position": "右段y250-485", "container": "示例列右", "shape": "行框+straightConnector1", "connect": "112双端159#2→164#0;108悬空", "color_rgb": "线ln=363636 w9525 尾triangle", "text": "信息科技→数据管理→基础规则数据类(币种维度)→人民币RMB", "effect": "无", "non_color_backup": "链序+币种维度双属位(705,374)"},
  {"role": "三叠竖线(109/110/111)", "position": "(736.4,328.5/329.5/331.8,0x32.2/44.4/44.4)", "container": "数据管理下方", "shape": "straightConnector1×3", "connect": "悬空×3——'数据管理→L3行'一条语义(U1)", "color_rgb": "ln=363636 w9525 尾triangle", "text": "-", "effect": "无", "non_color_backup": "三条近同位叠放(作者叠画)"},
  {"role": "行分隔横线(90/209/210)", "position": "(93.5,418.9/343.4/285.1,754.2x0)", "container": "白卡内", "shape": "line×3", "connect": "-", "color_rgb": "ln=46AB34 w9525 尾none+dash", "text": "-", "effect": "无", "non_color_backup": "三横线行分隔"}
 ],
 "rebuild_spec": {
  "bindings": "17cxn: 双端166(97#2→98#0)/167(97#2→99#0)/106(132#2→162#0)/112(159#2→164#0)；end-only 107(→161#0)；悬空12/55/52/90/209/210/104/105/108/109/110/111——原样",
  "d_edges": "E09(三叠线一条语义)与E06/E07(104/105几何贴合)D级：全保图形；币种维度双属按版式原样",
  "groups": "0组",
  "unbound_lines": "12条悬空线逐条坐标+尾arrow/triangle型落盘（90/209/210为none型）",
  "special_objects": "表头custGeom三色条×3保3D(lnFFFFFF)；166带fH；橙色106/107填充线（fill+ln双层）；D0EFCD粗斜线166/167（fill色块式斜线）"
 },
 "refinement": [
  {"id": "R2-55", "severity": "P0", "location": "三叠竖线109/110/111", "issue": "三条近同位叠放（y差1-2.3pt）——'清理重画'为一条即丢作者叠画原状（合同U1）", "fix_for_replica": "三条各按坐标全保；账本按一条语义记E09留痕", "status": "open"},
  {"id": "R2-56", "severity": "P0", "location": "'L4:是L4的组成'原文", "issue": "疑为'L4是L3的组成'笔误——改字即篡改（合同U2）", "fix_for_replica": "逐字保留+校注", "status": "open"},
  {"id": "R2-57", "severity": "P1", "location": "表头3D色条", "issue": "custGeom+scene3d——丢3D塌成平面色块", "fix_for_replica": "三条custGeom+3D原样；WPS目检立体棱", "status": "open"},
  {"id": "R2-58", "severity": "P1", "location": "斜线/竖线成对叠画(104+105/106+107)", "issue": "每段两条（斜+竖）叠放——漏任一条即改变密度质感", "fix_for_replica": "两对四条全保", "status": "open"},
  {"id": "R2-59", "severity": "P2", "location": "币种维度双属", "issue": "两链并行同带（合同U3）", "fix_for_replica": "按版式原样；归属两读入清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】三叠竖线", "disposition": "保持原样", "action": "三条全保+一条语义记账（R2-55）"},
  {"u": "U2【文】L4笔误", "disposition": "保持原样", "action": "原值+备案（R2-56）"},
  {"u": "U3【构】币种维度双属", "disposition": "图外标注", "action": "版式原样；双属入清单"}
 ]
}

# ============ p15 目录页（章三指针） ============
R["pages"]["p15"] = {
 "schema_check": {
  "adopted": "全稿目录图式（3/4）：同构（文本框2+slideLayout4）；run绿集={行7-9}=三、项目流程+3.1维度&标签目录设计流程+3.2项目分工及流程（XML 7绿runs/15灰runs,像素双核）；灰=A6A6A6（bg1+lumMod65%）",
  "rejected": [
   "按合同claim只高亮'第三行'一行：实测三行（三、+3.1+3.2）——与B2b'已核'一致，claim计数欠精确退回备案（FD-4）",
   "非高亮行写纯白（漏lumMod65000，FD-3）",
   "给高亮行加底条"
  ],
  "reason": "XML run直读slide15（7绿/15灰）+像素对账行7-9绿、余行A6A6A6"
 },
 "visual_reading": {
  "focus": "行7-9三行绿块（章+两子节）", "start": "目录绿条→行7'三、项目流程'(绿)→行8/9(3.1/3.2绿)→余行灰",
  "zones": "同p2；绿行组(y≈369-400区段)",
  "channels": "同p2 run色二态", "feedback_vs_forward": "不适用"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "目录条目文本框(2)", "x": 339.25, "y": 184.35, "w": 276.5, "h": 308.4},
  {"name": "绿行组(行7-9)", "x": 339.25, "y": 369.2, "w": 276.5, "h": 92.5}
 ]},
 "encoding_table": [
  {"role": "目录十条目", "position": "(339.25,184.35,276.5x308.4)", "container": "slide层", "shape": "rect文本框(id2)", "connect": "导航(B)", "color_rgb": "行7-9=00B050加粗(7 runs)；余=bg1+lumMod65000(→A6A6A6)加粗", "text": "十行同p2", "effect": "无", "non_color_backup": "两级缩进+行距"}
 ],
 "rebuild_spec": {"bindings": "0cxn", "d_edges": "无", "groups": "无", "unbound_lines": "无", "special_objects": "同源txBody复制；绿集={7,8,9}"},
 "refinement": [
  {"id": "R2-60", "severity": "P0", "location": "绿行边界(三行)", "issue": "绿集={7,8,9}——合同claim'第三行'欠精确，按XML三行", "fix_for_replica": "7 runs着色（三、+3.1+3.2整组）；像素抽验", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【文】高亮run级铁证", "disposition": "已裁决", "action": "三行绿00B050+余行bg1+lumMod65%（含lumMod修正FD-3）"}
 ]
}

# ============ p16 三、项目流程--3.1（四阶段全流程图） ============
R["pages"]["p16"] = {
 "schema_check": {
  "adopted": "四列阶段流程+跨列耦合图式：顶部三要点卡93（52.4,53.5,854.8x93.6白底）内242三行（'一、L1-L2的建设方法与数据目录建设方法保持一致;其中,L1信息科技-L2数据管理下新增L3基础规则数据…二、…三、…'）；四阶段头=3D箭头条带y154.7-182.8——168（homePlate 00B050'1.数据资产目录设计准备'180宽）/169（chevron 00B050'2.L1~L2数据分组设计'）/170（chevron 00B050'3.L3业务对象设计'）/171（chevron FFC000橙'4.L3标签&维度集、L4标签/维度'357宽——唯四阶段橙色=重点）+FFC000竖线270（585,193.8,1.5x325.6）自4头下垂分隔列3/4；大白容器167（22.4,191.1,919.2x349.1）内四列框组——列1:172/174两白卡(171.3x144.5@32.3)+1.1业务盘点/1.2系统盘点子框；列2:185/186/187（2.1数据域设计→2.2完善→2.3 L2数据主题设计）+输出标注196/202/204（L1初稿/确定稿/L2主题域）；列3:188/189/190（3.1识别→3.2补充→3.3整合）+205/206；列4:191/192/6/16/195+4.1-4.5框+194现状框+7+底部横线9+竖排22'指导可用库建设'（两条平行竖线13/20夹持）+custGeom小图标176（46AB34）+消除歧义句207；跨列cxn：197（bent3 rot16200000 fH,双端173#0→188#0,ln005C00,尾tri——列1→列3长回线）、198（fV,172#3→185#1）、200（fV,189#3→191#1）、203/201（橙805900,186→187竖线对）、208/212（rot10800000 fV,188/190→187回喂）、219/222（188/190→189汇入）、232（005C00 w9525,191#2→悬）、14（rot16200000 fV,7#0→6#2）、15/18/19（列4内竖横线）、217（bent2 fV,悬→190#2）、9（底横线112.3,503.1→618）；空壳blip pic118(775,494,21x21无图)与实图pic12(image14.png 20x20@771,492)叠放+pic11(838,472)",
  "rejected": [
   "给空壳blip#118/#11补图：XML原值无图——保持空壳原样（合同U1）",
   "把cxn13/20平行双竖线合并或定向加箭头语义：无锚点，'指导可用库建设'按竖排文字读作4.4→可用库（D,合同U2）",
   "修正'梳理：L3L、54现状'为'L3、L4'：疑笔误原样保留（合同U3）",
   "把阶段4头改绿色与前三一致：FFC000橙+FFC000竖线270为阶段4重点编码",
   "把197长回线拉直：bent3+rot16200000+fH跨列回线形态"
  ],
  "reason": "A p16 69对象/19cxn(12双端+2end+1begin+4悬空)+0组；箭头端XML实测18条尾triangle(20带dash)；阅图p16确认四列+3D箭头条+橙竖线+蛇形跨列线"
 },
 "visual_reading": {
  "focus": "四阶段3D箭头条带（homePlate+chevron序列,阶段4橙色加宽）——依据: 阅图唯一横向色带序列",
  "start": "页题→顶部三要点→四阶段头1→2→3→4（横带左→右）→各列自上而下子框→跨列回线197（列1→列3）→列2→列3回喂208/212→列4竖排'指导可用库建设'→底部横线9",
  "zones": "页题带/要点卡(y53.5-147.1)/四阶段头带(y154.7-182.8)/列1区(x32.3-203.6)/列2区(x203.6-395.6)/列3区(x395.6-585)/列4区(x585-942)/橙竖线270(x585,y193.8-519.4)/跨列回线197通道/底部横线9(y503.1)",
  "channels": "阶段通道=homePlate→chevron→chevron→chevron（头带形态递进）；列内通道=竖线对203/201（橙）与219/222；回喂通道=208/212（188/190→187自右向左）；汇入通道=200（189→191）；指引通道=13/20双竖线+竖排22；长回线=197",
  "feedback_vs_forward": "E05/E06(208/212)为反馈边（业务对象识别结果反哺L2主题定义,XML双端绑定）——全稿少数真反馈线；其余为先后/支持"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(2)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "要点卡(93/242)", "x": 52.4, "y": 53.5, "w": 854.8, "h": 93.6},
  {"name": "四阶段头带(168-171)", "x": 23.9, "y": 154.7, "w": 918.2, "h": 28.1},
  {"name": "大白容器(167)", "x": 22.4, "y": 191.1, "w": 919.2, "h": 349.1},
  {"name": "列1(172/174)", "x": 32.3, "y": 213.8, "w": 171.3, "h": 314.3},
  {"name": "列2(185-187+输出)", "x": 203.6, "y": 213.8, "w": 192.0, "h": 314.3},
  {"name": "列3(188-190)", "x": 395.6, "y": 213.8, "w": 189.4, "h": 314.3},
  {"name": "列4(191-195+7)", "x": 585.0, "y": 191.1, "w": 357.1, "h": 349.1},
  {"name": "橙竖线(270)", "x": 585.0, "y": 193.8, "w": 1.5, "h": 325.6},
  {"name": "长回线197通道", "x": 266.0, "y": 77.0, "w": 66.3, "h": 361.2}
 ]},
 "encoding_table": [
  {"role": "页题(2)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.1标签&维度与目录设计思路", "effect": "无", "non_color_backup": "页题位"},
  {"role": "顶部三要点(242)", "position": "(70.8,57.4,891.9x89.7)", "container": "卡93", "shape": "rect文本", "connect": "支持(B)", "color_rgb": "tx1系", "text": "一、L1-L2的建设方法与数据目录建设方法保持一致…二、…三、…(三行,编号一二三)", "effect": "无", "non_color_backup": "三行编号"},
  {"role": "阶段头带(168-171)", "position": "(23.9/203.6/395.6/585,154.7,179.8/197.3/196.1/357.1x28.1)", "container": "容器顶", "shape": "homePlate+chevron×3", "connect": "先后(1→4阶段,B结构)", "color_rgb": "168/169/170=srgbClr 00B050；171=FFC000(橙,阶段4重点)；ln=FFFFFF w12700", "text": "1.数据资产目录设计准备/2.L1~L2数据分组设计/3.L3业务对象设计（用于L3的设计）/4.L3标签&维度集、L4标签/维度", "effect": "scene3d+sp3d(3D箭头条)", "non_color_backup": "homePlate起头+chevron递进+四条宽度递增(强)"},
  {"role": "橙竖线(270)", "position": "(585,193.8,1.5x325.6)", "container": "列3/4分界", "shape": "line", "connect": "范围(D,阶段4辖域)", "color_rgb": "ln=FFC000 w9525", "text": "-", "effect": "无", "non_color_backup": "纵贯分隔线"},
  {"role": "列1两卡(172/174)+子框", "position": "(32.3,213.8/383.6,171.3x144.5)", "container": "容器167", "shape": "roundRect白卡+子框", "connect": "支持(198:172→185)", "color_rgb": "白卡", "text": "1.1业务盘点(业务调研/流程架构梳理/相关材料收集/流程输入输出盘点)/1.2系统盘点(信息化调研/系统功能点盘点/相关材料收集/系统数据资源盘点)", "effect": "无", "non_color_backup": "两卡纵叠+四子项列表"},
  {"role": "列2三框+输出标注(185-187/196/202/204)", "position": "x203.6-395.6纵列", "container": "容器167", "shape": "框+标注", "connect": "先后(201/203橙竖线对)+回喂终点(208/212)", "color_rgb": "白框+输出标注浅绿", "text": "2.1数据域设计→2.2数据域设计完善→2.3 L2数据主题设计；输出:L1初稿/L1确定稿/L2主题域", "effect": "无", "non_color_backup": "三框纵列+右侧输出标注位"},
  {"role": "橙竖线对(201/203)", "position": "(307,275.2/343.3,0x49.8)", "container": "列2内", "shape": "straightConnector1×2", "connect": "201 end→186#0/203双端186#2→187#0", "color_rgb": "ln=805900(橙棕) 尾triangle", "text": "-", "effect": "无", "non_color_backup": "两段竖连线"},
  {"role": "列3三框(188/189/190)", "position": "x395.6-585纵列", "container": "容器167", "shape": "白框", "connect": "汇入(219/222)+回喂起点(208/212)+支持(197终点)", "color_rgb": "白框", "text": "3.1业务对象识别→3.2业务对象补充→3.3业务对象整合；输出:候选业务对象/L3业务对象", "effect": "无", "non_color_backup": "三框纵列"},
  {"role": "列4框组(191/192/6/16/195+194/7)", "position": "x585-942区", "container": "容器167", "shape": "框组", "connect": "先后(232→悬/15/18/19内连)", "color_rgb": "白框+194现状框", "text": "4.1引用业务对象分析得出L4、L5设计/4.2L3、L4设计清单/4.4标签/维度标准化/4.5可用库…/梳理:L3L、54现状(原文)/…", "effect": "无", "non_color_backup": "框序+竖排指引词"},
  {"role": "长回线(197)", "position": "(266,77,66.3x361.2 rot16200000 fH)", "container": "列1→列3跨区", "shape": "bentConnector3", "connect": "双端绑定173#0→188#0(xml)", "color_rgb": "ln=005C00 w6350 尾triangle", "text": "-", "effect": "无", "non_color_backup": "rot270+fH跨列回线形态"},
  {"role": "回喂对(208/212)+汇入对(219/222)", "position": "(377.2,299.9/402.2,32.4x102.3/35 rot10800000 fV)/(479.8,309.1/377.7,0x50.3)", "container": "列2-3间", "shape": "bentConnector3/straightConnector1", "connect": "208:188#1→187#3/212:190#1→187#3(反馈,xml)；219:188#2→189#0/222:190#0→189#2(fV)", "color_rgb": "ln=005C00 w6350 尾triangle", "text": "-", "effect": "无", "non_color_backup": "自右向左回喂走向"},
  {"role": "指引双竖线(13/20)+竖排词(22)+底横线(9)", "position": "(693.8/663.3,391.1-489,0x97.8)/(693.8,247.2-286)/(112.3,503.1,505.9x1.6)", "container": "列4底", "shape": "straightConnector1×3", "connect": "13/20悬空(D:4.4→可用库,按竖排词)；9悬空(现状→可用库识别)", "color_rgb": "ln=005C00(9 w9525) 尾triangle(13/9/20 dash仅20)", "text": "指导可用库建设(竖排)", "effect": "无", "non_color_backup": "双竖线夹竖排词构图"},
  {"role": "空壳blip(118/11)+实图(12)+小图标(176)", "position": "(775,494,21x21)/(838,472,21x21)/(771,492,20x20 image14.png)/(111.8,355.2,14x14.1)", "container": "列4/列1", "shape": "pic(空壳×2+实图)+custGeom", "connect": "-", "color_rgb": "176 fill=srgbClr 46AB34", "text": "-", "effect": "无", "non_color_backup": "空壳原样勿补图(U1)"}
 ],
 "rebuild_spec": {
  "bindings": "19cxn: 双端197(173#0→188#0)/198(172#3→185#1)/200(189#3→191#1)/203(186#2→187#0)/208(188#1→187#3)/212(190#1→187#3)/219(188#2→189#0)/222(190#0→189#2)/14(7#0→6#2)/15(192#2→6#0)/18(6#3→16#1)/19(16#0→195#2)；end-only 201(→186#0)/217(→190#2)；begin 232(191#2→悬)；悬空270/9/13/20——全原样",
  "d_edges": "E03(201起点=2.1)、E10(232终点=4.2)、E16(217起点=底部横线9右端)、E17(9语义)、E18(13/20方向)D级：按几何贴合落位，语义按竖排词读法入清单",
  "groups": "0组；空壳pic118/11保持rId引用空壳",
  "unbound_lines": "270(FFC000竖线)/9/13/20三条005C00竖横线——坐标原样",
  "special_objects": "3D箭头条四枚(homePlate+chevron×3,阶段4橙+加宽)；rot肘形197(16200000 fH)/208/212(10800000 fV)/14(16200000 fV)——WPS高危四条；空壳blip×2；custGeom 176"
 },
 "refinement": [
  {"id": "R2-61", "severity": "P0", "location": "rot回线簇(197/208/212/14)", "issue": "四条rot肘形（16200000×2/10800000×2+flip）——漏变换即跨列线飞位；197为全页最长回线", "fix_for_replica": "四条rot/flip/绑定逐条对账；WPS目检197自列1顶绕行至列3", "status": "open"},
  {"id": "R2-62", "severity": "P0", "location": "阶段4橙色编码(171+270)", "issue": "FFC000橙头+FFC000竖线270成对——改绿即失'阶段4=本项目建设重点'的强调", "fix_for_replica": "171=FFC000、270=FFC000两处保橙；WPS目检与前三头色差", "status": "open"},
  {"id": "R2-63", "severity": "P0", "location": "空壳blip(118/11)", "issue": "复刻'补图/删引用'都改变XML原状（合同U1）", "fix_for_replica": "两空壳pic按原rId空引用保留；构建说明留痕", "status": "open"},
  {"id": "R2-64", "severity": "P1", "location": "回喂边方向(208/212)", "issue": "自右向左回喂（188/190→187）——箭头反装即变'先后'失反馈语义（XML双端绑定方向为准）", "fix_for_replica": "绑定端序照源；尾triangle朝187", "status": "open"},
  {"id": "R2-65", "severity": "P2", "location": "'L3L、54现状'笔误", "issue": "疑'L3、L4'——原样（合同U3）", "fix_for_replica": "逐字+校注", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【图】空壳blip", "disposition": "保持原样", "action": "空壳保留勿补图（R2-63）"},
  {"u": "U2【边】13/20方向", "disposition": "图外标注", "action": "双竖线原样；按'指导可用库建设'读4.4→可用库入清单"},
  {"u": "U3【文】笔误", "disposition": "保持原样", "action": "原值+校注"},
  {"u": "U4【层级】L5口径", "issue": "L5仅现于4.1框——两页层级口径原文如此", "disposition": "保持原样", "action": "原样保留不调和"},
  {"u": "U5【边】232终点", "disposition": "图外标注", "action": "begin绑定原样；终点几何贴合4.2记D"}
 ]
}

# ============ p17 三、项目流程--3.1 L3设计思路（形状箭头页） ============
R["pages"]["p17"] = {
 "schema_check": {
  "adopted": "全形状箭头映射图式（0条cxn）：顶部核心思路胶囊10（23.9,94.5,163.9x39.8,FFC000 3D'核心思路'）+思路三条文本9（187.7,55,762.6x121.7）；左面板22（36.8,202.6,235x318.2,sysClr window白'标签&维度目录L3设计思路'标题134）内两组——brace60（leftBrace rot10800000,ln=srgbClr D3F0CE+lumMod50000[XML原值,A记46AB34更正],圈'标签+业务相关维度'y209.8-398.9）与brace61（同色,y416.2-511.1圈'公共基础相关维度'）；左下来源框——'来源--内部'129（主数据123/业务枚举类字段50）与'来源--外部'56（社会公知57/国标、行标等58）；中部两'业务数据目录'框66（492.3,249.4,115.7x101.8,ln B4E6AC——内L3业务对象69+系统字段68）与75（无法映射L3的);右侧五级梯（79数据域/81数据主题/84引用业务对象/87标签&维度集/89标签、维度五框竖排堆叠+新增L3标注104+右注105）+双白卡56b/66b（FFFFFF ln B4E6AC w3175）；全页箭头=6枚upArrow形状（70/95/103/139/62+73）：70(534.3,297.4,14.7x20.2无rot=指上,92D050)+旁注72'聚合'、95(623,290.4,20.9x29.1 rot5400000=指右)、103(623,454.6同rot)、139/62(459.9/461.9,245.9/288.1,8.5x87.3/83.5 rot5400000=指右,平行叠放两条)、73(456.1,454.6,20.9x29.1 rot5400000,fill BFBFBF灰)；加号图标pic118（image16.png 21x21@838,384）",
  "rejected": [
   "把upArrow改cxnSp或加绑定：全页0条cxn——方向由prst+rot裁定（合同U1）",
   "合并139/62两条平行箭头：同路线叠放原样保留两条（合同U3）",
   "把73灰箭头改绿：BFBFBF灰=无法映射通道的差异化编码（与92D050绿对照）",
   "给五级梯加连线：五框竖排堆叠无连线（B2b E07文字明示分层）",
   "修正'会产全域使用'脱字：原样（合同U4）"
  ],
  "reason": "A p17 62对象/0cxn/8特殊形状(6 upArrow+2 leftBrace)；阅图p17确认大括号两组+右梯+多枚横指箭头；rot直读5400000×5"
 },
 "visual_reading": {
  "focus": "左上'核心思路'橙胶囊+左侧双大括号组——依据: 阅图橙色唯一+括号竖幅",
  "start": "页题→橙胶囊10→思路三条9→左面板22（标签组:brace60圈内部来源行→brace61圈外部来源行）→中部'业务数据目录'66（聚合箭头70+L3业务对象）→右五级梯自上而下79→89→底部75（无法映射→新增L3 104）→各右指箭头95/103/139/62/73",
  "zones": "页题带/思路区(y55-176.7)/左面板22(36.8-271.8,y202.6-520.8)/brace60辖域(y209.8-398.9)/brace61辖域(y416.2-511.1)/中框66/56b(443.6-608,y245-351)/底部框75区(y415.7-517.5)/右梯(653.2-952.7,y242.6-520.8)/箭头带(x456-644,y245-484)",
  "channels": "上行通道=70（无rot指上+词'聚合'）；右行通道=139/62（双条平行,内部类型入目录）+95（目录内容→梯,对齐数据域行y284）+103（无法映射→新增L3,y455）；灰通道=73（外部来源入目录侧）；分组通道=brace60/61两括号",
  "feedback_vs_forward": "来源→目录（右行映射）→目录层级梯（引用方向目录→梯,合同B2b m4）——'需在引用L3后进行完善'文字明示时序（E08），无回环图形"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(25)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "核心思路胶囊(10)+三条(9)", "x": 23.9, "y": 55.0, "w": 926.4, "h": 121.7},
  {"name": "左面板(22)", "x": 36.8, "y": 202.6, "w": 235.0, "h": 318.2},
  {"name": "brace60辖域(标签+业务相关维度)", "x": 36.8, "y": 209.8, "w": 253.6, "h": 189.1},
  {"name": "brace61辖域(公共基础相关维度)", "x": 36.8, "y": 416.2, "w": 253.6, "h": 94.9},
  {"name": "中框(66/56b)", "x": 443.6, "y": 245.9, "w": 164.4, "h": 105.3},
  {"name": "底部框(75)", "x": 316.7, "y": 415.7, "w": 115.7, "h": 101.8},
  {"name": "右五级梯(79-89)", "x": 653.2, "y": 242.6, "w": 299.5, "h": 278.2},
  {"name": "箭头带(70/95/103/139/62/73)", "x": 456.1, "y": 245.9, "w": 188.0, "h": 238.2}
 ]},
 "encoding_table": [
  {"role": "页题(25)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.1标签&维度与目录设计思路", "effect": "无", "non_color_backup": "页题位(与p16/p18同题——三章共用页题原文)"},
  {"role": "核心思路胶囊(10)+三条(9)", "position": "(23.9,94.5,163.9x39.8)+(187.7,55,762.6x121.7)", "container": "顶部", "shape": "roundRect 3D+rect文本", "connect": "依赖/先后(B文字)", "color_rgb": "10 fill=srgbClr FFC000 ln=FFFFFF w12700", "text": "思路：标签与维度均来自于业务数据目录,且与L3业务对象存在概念相同、对应…可引用业务数据目录L1-L3且也分L1-L5…会产(生)全域使用的基础规则数据需在引用L3后进行完善", "effect": "10=3D", "non_color_backup": "橙胶囊+三条列表"},
  {"role": "左面板(22)+标题(134)", "position": "(36.8,202.6,235x318.2)", "container": "左列", "shape": "roundRect(sysClr window白)", "connect": "依赖(B要点)", "color_rgb": "fill=sysClr window ln未显(渲染白卡)", "text": "标签&维度目录L3设计思路", "effect": "无", "non_color_backup": "面板容器+内部两分组"},
  {"role": "双大括号(60/61)", "position": "(290.4,209.8,12.2x189.1)/(290.3,416.2,12.2x94.9) rot10800000", "container": "左面板右缘", "shape": "leftBrace", "connect": "范围(分组,U2构型)", "color_rgb": "ln=srgbClr D3F0CE+lumMod50000 w9525(XML原值)", "text": "(圈'标签+业务相关维度'/'公共基础相关维度')", "effect": "无", "non_color_backup": "括号幅=分组辖域"},
  {"role": "来源--内部框(129:123/50)", "position": "左面板上组", "container": "组60内", "shape": "框+行", "connect": "映射(经139/62右行,D)", "color_rgb": "浅色框", "text": "来源--内部：主数据/业务枚举类字段", "effect": "无", "non_color_backup": "组内行位"},
  {"role": "来源--外部框(56:57/58)", "position": "左面板下组", "container": "组61内", "shape": "框+行", "connect": "映射(经73灰箭头,D)", "color_rgb": "浅色框", "text": "来源--外部：社会公知/国标、行标等", "effect": "无", "non_color_backup": "组内行位"},
  {"role": "业务数据目录框(66/69/68)+白卡(56b)", "position": "(492.3,249.4,115.7x101.8 ln B4E6AC)", "container": "中部", "shape": "roundRect白卡", "connect": "映射终点+包含L3/字段(B)", "color_rgb": "fill=bg1(FFFFFF) ln=B4E6AC w3175", "text": "业务数据目录：L3业务对象+系统字段", "effect": "无", "non_color_backup": "目录框+两行"},
  {"role": "聚合上箭头(70)+词(72)", "position": "(534.3,297.4,14.7x20.2无rot)+词", "container": "66下缘", "shape": "upArrow", "connect": "汇聚(D:字段聚合为对象)", "color_rgb": "fill=srgbClr 92D050", "text": "聚合", "effect": "无", "non_color_backup": "唯一指上箭头+骑词"},
  {"role": "双平行右箭头(139/62)", "position": "(459.9,245.9/461.9,288.1,8.5x87.3/83.5 rot5400000)", "container": "左→中通道", "shape": "upArrow×2(rot90=指右)", "connect": "映射(D:内部来源类型入目录)", "color_rgb": "fill=92D050×2", "text": "-", "effect": "无", "non_color_backup": "两条平行叠放(U3)"},
  {"role": "目录→梯箭头(95)", "position": "(623,290.4,20.9x29.1 rot5400000)", "container": "中→右通道", "shape": "upArrow(rot90)", "connect": "映射(D:目录内容流入层级梯,对齐数据域行)", "color_rgb": "fill=92D050", "text": "-", "effect": "无", "non_color_backup": "y290对齐梯首行"},
  {"role": "底部目录框(75)+箭头(103/73)", "position": "(316.7,415.7,115.7x101.8)+(623,454.6,20.9x29.1 rot5400000)绿/(456.1,454.6,20.9x29.1 rot5400000)灰", "container": "底部", "shape": "白卡+upArrow×2", "connect": "转化(D:无法映射者经完善新增L3)/映射(D:外部来源)", "color_rgb": "75 fill=bg1 ln=B4E6AC；103=92D050绿/73=schemeClr bg1→BFBFBF灰(实测fill记bg1+lumMod?渲染灰)", "text": "业务数据目录(无法映射L3的)+新增L3标注(104)", "effect": "无", "non_color_backup": "绿/灰双通道差异化(强)"},
  {"role": "右五级梯(79/81/84/87/89)", "position": "(653.2,242.6-520.8纵排)", "container": "右列", "shape": "五框竖排堆叠", "connect": "包含(B文字:也分L1-L5)", "color_rgb": "框浅色", "text": "数据域→数据主题→引用业务对象→标签&维度集→标签/维度", "effect": "无", "non_color_backup": "五级竖排+右注105"},
  {"role": "加号图标(pic118)", "position": "(838,384,21x21)", "container": "梯右侧", "shape": "pic(image16.png)", "connect": "支持(D:新增示意)", "color_rgb": "位图", "text": "-", "effect": "无", "non_color_backup": "贴基础规则数据/新增L3旁"}
 ],
 "rebuild_spec": {
  "bindings": "0cxn——全页无连接线（U1）；六枚upArrow+两brace+梯框全为形状",
  "d_edges": "E01-E06全D级（箭头形+文字暗示）：方向=prst+rot裁定（70上/139/62/95/103/73右），不加注；brace分组构型按幅落位",
  "groups": "0组",
  "unbound_lines": "无（0cxn）",
  "special_objects": "upArrow×6（五枚rot5400000+70无rot；139/62平行两条；73灰fill差异化）——WPS高危在rot×5；leftBrace×2 rot10800000（FD-1色值更正适用）；pic118加号图标"
 },
 "refinement": [
  {"id": "R2-66", "severity": "P0", "location": "upArrow rot×5", "issue": "五枚rot5400000（=指右）——漏rot则箭头竖起,通道全错", "fix_for_replica": "rot逐枚保；70无rot（指上）独一枚勿误加；WPS目检方向", "status": "open"},
  {"id": "R2-67", "severity": "P0", "location": "绿/灰箭头双色", "issue": "103绿(92D050)与73灰(BFBFBF系)分指'目录→新增L3'与'外部→目录'两通道——同色即失差异化", "fix_for_replica": "两色按XML；WPS对照明度差", "status": "open"},
  {"id": "R2-68", "severity": "P1", "location": "brace60/61辖域幅", "issue": "两括号幅(189.1/94.9)即分组语义——拉长/缩短即改分组", "fix_for_replica": "rot10800000+幅值原样；目检圈住对应行组", "status": "open"},
  {"id": "R2-69", "severity": "P2", "location": "'会产全域使用'脱字", "issue": "疑脱'生'（合同U4）", "fix_for_replica": "原样+校注", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】0cxn全形状", "disposition": "保持原样", "action": "六枚upArrow原样勿转cxn；方向prst+rot裁定"},
  {"u": "U2【构】双括号分组", "disposition": "保持原样", "action": "构型记录原样（R2-68）"},
  {"u": "U3【边】139/62叠放", "disposition": "保持原样", "action": "两条平行全保"},
  {"u": "U4【文】脱字", "disposition": "保持原样", "action": "原值+校注"}
 ]
}

# ============ p18 三、项目流程--3.1 L1、L2核心设计方法 ============
R["pages"]["p18"] = {
 "schema_check": {
  "adopted": "两方法带+原则+示例树图式（0条cxn纯文字承载）：顶部大绿带92（41.4,56.8,889.9x162.6,fill=srgbClr 00B900直值[非BEFFBE!]）内两白条97/98（877.2x42.5@y113.7/168.3）——①业务划分法带（标签93+过程句96'根据企业价值链、流程架构、业务实践等输入并结合数据架构总体设计原则,对企…'+结论句14）与②数据聚合法带（标签99+结论句13'…识别核心业务对象作为数据主题,其他对象按业务相关性归属'）+适用标注100/101（L1用①/L2用①+②）；左下划分原则绿卡102（41.4,231.4,598.7x284.8,BEFFBE ln00B900——00B900浅绿变体）内原则句17（54.1,378.2,583.5x137.9'层级规范:根据百丽业务复杂性,L2层级的主题域下可以设置一个层级或多个层级…'+五条原则：遵从流程16/层级规范/兼顾数据/不可交叉/内容完整/名称规范）；右下示例橙卡103（645.4,231.4,282x284.8,fill=FFB200 ln F5E3D7）内L1/L2示例树（L1数据域28+行22/26/2/27…→L2数据主题29+组113（784,340,内嵌106/107两列容器+对象框110渠道/111商品管理…）+省略号'....'128/129/131与'……'27两种写法）；leftBrace 90（776.5,161.5,16.7x267.6 rot5400000,ln=E0AA86[=accent5 lumMod60+lumOff40变换终值]圈示例树）",
  "rejected": [
   "给两法之间画箭头或连线：0 cxn，两法'结合'由14句文字承载（B2b E01）",
   "把顶带92色写BEFFBE：fill=srgbClr 00B900直值（全稿少见的浓绿大带）——与102卡BEFFBE区分",
   "统一省略号写法：'....'与'……'两种并存各自原样（合同U3）",
   "把示例树组113拆平：组嵌套(104容器含113组含106/107列)按XML记录（合同U2）",
   "给braces 90补绑定/改色：装饰括号ln E0AA86橙棕变换值"
  ],
  "reason": "A p18 47对象/0cxn/1组；阅图p18确认浓绿顶带+两白条+左绿卡五原则+右橙卡示例树"
 },
 "visual_reading": {
  "focus": "顶部浓绿方法带（00B900直值全幅横带）——依据: 阅图最大饱和色块",
  "start": "页题→顶带①句96→②句13→白条97/98下行→适用标注100/101→左绿卡五原则（遵从流程/层级规范…）→右橙卡示例树（L1行→L2组113两列+省略号）",
  "zones": "页题带/顶带92(41.4-931.3,y56.8-219.4)/白条97/98(y113.7-211)/左原则卡102(41.4-640.1,y231.4-516.2)/右示例卡103(645.4-927.4,y231.4-516.2)/示例树组113(784-927,y340-516)/括号90(x776.5,y161.5-429.1)",
  "channels": "无连接线；通道=①②编号带式+原则列表+示例树缩进列（构型D）",
  "feedback_vs_forward": "静态方法说明——两法'结合'（先后无图形时序）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(3)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "顶方法带(92)", "x": 41.4, "y": 56.8, "w": 889.9, "h": 162.6},
  {"name": "白条(97/98)", "x": 41.4, "y": 113.7, "w": 877.2, "h": 97.1},
  {"name": "左原则卡(102)+句17", "x": 41.4, "y": 231.4, "w": 598.7, "h": 284.8},
  {"name": "右示例卡(103)", "x": 645.4, "y": 231.4, "w": 282.0, "h": 284.8},
  {"name": "示例树组(113)", "x": 784.0, "y": 340.0, "w": 143.4, "h": 176.2},
  {"name": "括号(90)", "x": 776.5, "y": 161.5, "w": 16.7, "h": 267.6}
 ]},
 "encoding_table": [
  {"role": "页题(3)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.1标签&维度与目录设计思路（L1与L2核心设计方法）", "effect": "无", "non_color_backup": "页题位"},
  {"role": "顶部方法带(92)", "position": "(41.4,56.8,889.9x162.6)", "container": "slide", "shape": "roundRect", "connect": "并列(B:两法结合)", "color_rgb": "fill=srgbClr 00B900(浓绿直值) 无ln", "text": "-", "effect": "无", "non_color_backup": "全幅浓绿带(全稿唯一)"},
  {"role": "①业务划分法(93+96+14)", "position": "顶带内上段", "container": "带92内", "shape": "标签+两白条句", "connect": "支持(B)", "color_rgb": "白条=bg1(FFFFFF)", "text": "①业务划分法(自上而下)：根据企业价值链、流程架构、业务实践等输入并结合数据架构总体设计原则…遵从流程:与业务流程框架L1保持一致", "effect": "无", "non_color_backup": "①编号+白条文本"},
  {"role": "②数据聚合法(99+13)", "position": "顶带内下段", "container": "带92内", "shape": "标签+白条句", "connect": "支持(B)", "color_rgb": "白条=bg1", "text": "②数据聚合法(自下而上)：以现有业务对象为基础识别核心业务对象作为数据主题、其他对象按业务相关性归属", "effect": "无", "non_color_backup": "②编号"},
  {"role": "适用标注(100/101)", "position": "带内右侧", "container": "带92内", "shape": "文本标注", "connect": "判断(B:L1用①/L2用①+②)", "color_rgb": "深色字于绿底/白条", "text": "L1数据域→方法①；L2数据主题→方法①+②", "effect": "无", "non_color_backup": "标注位"},
  {"role": "划分原则卡(102)+五原则(15-17)", "position": "(41.4,231.4,598.7x284.8)", "container": "左下", "shape": "roundRect", "connect": "判断(B)", "color_rgb": "fill=BEFFBE(accent2@20+80) ln=00B900 w6350", "text": "划分原则：遵从流程/层级规范(L2主题域下最多不超过两级)/兼顾数据/不可交叉/内容完整/名称规范", "effect": "无", "non_color_backup": "五条原则列表+绿卡"},
  {"role": "示例卡(103)+L1/L2示例树(28/29/113)", "position": "(645.4,231.4,282x284.8)", "container": "右下", "shape": "roundRect+嵌套组", "connect": "包含(D构型)", "color_rgb": "fill=srgbClr FFB200 ln=F5E3D7 w12700", "text": "示例:L1数据域(行22/26/2/27….)→L2数据主题(组113:渠道110/商品管理111/…两列)", "effect": "无", "non_color_backup": "橙卡+两列嵌套树+两种省略号"},
  {"role": "示例括号(90)", "position": "(776.5,161.5,16.7x267.6 rot5400000)", "container": "示例卡左缘", "shape": "leftBrace", "connect": "范围(D,圈示例树)", "color_rgb": "ln=E0AA86 w6350(accent5 CC7136 lumMod60+lumOff40变换终值)", "text": "-", "effect": "无", "non_color_backup": "括号幅"}
 ],
 "rebuild_spec": {
  "bindings": "0cxn（U1：关系全由文字句承载）",
  "d_edges": "E04示例树包含D构型：按嵌套组复刻零连线",
  "groups": "组113（784,340内嵌106/107两列容器）——嵌套层级按XML（U2）；子对象abs_*校验",
  "unbound_lines": "无",
  "special_objects": "浓绿带00B900直值（与BEFFBE区分）；leftBrace90 rot5400000+ln E0AA86变换值；两种省略号写法原样"
 },
 "refinement": [
  {"id": "R2-70", "severity": "P0", "location": "顶带浓绿00B900", "issue": "A记fill='srgbClr 00B900'——复刻误用BEFFBE(本源常用浅绿)即失去'方法带'强调强度", "fix_for_replica": "00B900直值；WPS目检与p19/p20顶带FFF4D9的对比", "status": "open"},
  {"id": "R2-71", "severity": "P1", "location": "示例树嵌套组113", "issue": "两层嵌套(104>113>106/107)——拆平即失示例树结构（合同U2）", "fix_for_replica": "嵌套组原样重建", "status": "open"},
  {"id": "R2-72", "severity": "P2", "location": "省略号两种写法", "issue": "'....'/'……'并存（合同U3）", "fix_for_replica": "各自原样", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】0cxn", "disposition": "保持原样", "action": "零连线复刻，关系文字承载"},
  {"u": "U2【构】组113嵌套", "disposition": "保持原样", "action": "按XML嵌套重建（R2-71）"},
  {"u": "U3【文】省略号", "disposition": "保持原样", "action": "两种写法各自原样"}
 ]
}

# ============ p19 三、项目流程--3.1 L3及L4核心设计方法（双列映射） ============
R["pages"]["p19"] = {
 "schema_check": {
  "adopted": "双法带+双列五扇出图式：顶部双法带（FFF4D9浅橙直值92+两白条2/98@101.8/146.6,857.9x31.2）——①业务场景分析法（93+96'引用业务数据目录L3业务对象,根据业务价值流、业务分析要求、业务实体属性分类等方式识别维度目录的L3'）与②数据识别法（99+13'从业务系统数据表为基础,按照主数据+枚举类可用为维度、实体及属性可作为标签的原则识别后聚合出L3'）+引导句4（102.2,233.9,382.2x52.5'引入业务数据目的L3业务对象,并对其进行分析得出维度&标签目录的L4'[原文'目的'疑'目录']）；左列绿panel30（29.4,233.9,454.9x287.6,BEFFBE ln00B900）内列头3'业务数据目录'+行框87'业务对象维度'扇出五行（42基础属性/9业务属性/18生命周期/21关联关系/15+20规则约束[行+说明文本框]）；右列绿panel55（515.1,233.9,416.4x287.6）内列头5'①业务场景分析法'+L4识别31+引导句32扇出五行（33/36/39/43/47五类L4标签/维度）；十箭头全双端绑定（左5条bentConnector3 fV 24/26/27/28自87#3扇出+29残段begin-only；右5条straight 50-54尾arrow+dash横线42#3→33#1等——其中53/54起点挂说明文本框#20/#23作者绑法quirk）",
  "rejected": [
   "修正'引入业务数据目的L3'：疑'目录'笔误原样（合同U2）",
   "把53/54起点重绑到行容器18/21：作者绑在说明文本框20/23——绑定复刻原样（合同U1）",
   "给29残段补终点：begin-only悬空原样（第五扇出唯一单端）",
   "把左右两列合并为一张十行表：双panel+双列头结构（业务对象维度→五类维度集→五类L4）",
   "把FFF4D9带改成FFF0CC：本页顶带=srgbClr FFF4D9直值（与p7黄卡FFF0CC不同值）"
  ],
  "reason": "A p19 58对象/10cxn(9双端+1begin)；箭头端XML实测24-29尾triangle、50-54尾arrow+dash；阅图p19确认双绿列+五扇出+五横箭头"
 },
 "visual_reading": {
  "focus": "左右两绿panel的五扇出/五横箭头阵列——依据: 阅图对称双列+线簇",
  "start": "页题→顶带①②→引导句4→左列头87业务对象维度→五扇出下行→五横箭头→右列五类L4→底部两列头5/31",
  "zones": "页题带/顶带(41.4-931.3,y58.1-185.5)/引导句4(102.2-484.4,y233.9-286.4)/左panel30(29.4-484.3,y233.9-521.5)/右panel55(515.1-931.5,y233.9-521.5)/左扇出通道(x105.2,y300.4-497.6)/右横箭头带(x468.7-570.1,y300.4-498.5)",
  "channels": "左扇出通道=24/26/27/28四条bent3(fV)+29残段（87→五行）；右映射通道=50-54五条横线尾arrow+dash（左五行→右五行一一对应）；双列头通道=3/5标签",
  "feedback_vs_forward": "自上而下（对象维度→L4）+左右映射——无反馈"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(7)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "双法带(92+2/98)", "x": 41.4, "y": 58.1, "w": 889.9, "h": 127.4},
  {"name": "引导句(4)", "x": 102.2, "y": 233.9, "w": 382.2, "h": 52.5},
  {"name": "左panel(30)", "x": 29.4, "y": 233.9, "w": 454.9, "h": 287.6},
  {"name": "右panel(55)", "x": 515.1, "y": 233.9, "w": 416.4, "h": 287.6},
  {"name": "左扇出线簇", "x": 105.2, "y": 300.4, "w": 26.2, "h": 197.2},
  {"name": "右横箭头带(50-54)", "x": 468.7, "y": 300.4, "w": 103.5, "h": 198.1}
 ]},
 "encoding_table": [
  {"role": "页题(7)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.1标签&维度与目录设计思路（L3及L4核心设计方法）", "effect": "无", "non_color_backup": "页题位"},
  {"role": "双法带(92+2/98+96/13)", "position": "(41.4,58.1,889.9x127.4)", "container": "顶部", "shape": "roundRect+两白条", "connect": "支持(B:E11两法结合)", "color_rgb": "带fill=srgbClr FFF4D9(浅橙直值)；白条=bg1", "text": "①业务场景分析法:引用业务数据目录L3业务对象…识别维度目录的L3｜②数据识别法:从业务系统数据表为基础…识别后聚合出L3", "effect": "无", "non_color_backup": "①②编号双行"},
  {"role": "引导句(4)", "position": "(102.2,233.9,382.2x52.5)", "container": "左panel顶", "shape": "rect文本", "connect": "转化(B)", "color_rgb": "tx1系", "text": "引入业务数据目的L3 业务对象，并对其进行分析得出维度&标签目录的L4。(原文'目的'疑'目录')", "effect": "无", "non_color_backup": "引导句位"},
  {"role": "左panel(30)+列头(3)+五行(42/9/18/21/15+20)", "position": "(29.4,233.9,454.9x287.6)", "container": "左列", "shape": "roundRect+行框", "connect": "包含(扇出线,B绑定)", "color_rgb": "panel=BEFFBE ln00B900 w6350；行框白", "text": "业务数据目录·业务对象维度→基础属性/业务属性/生命周期/关联关系/规则约束维度(五行)", "effect": "无", "non_color_backup": "列头+五行等距"},
  {"role": "右panel(55)+列头(5)+L4识别(31)+五行(33-47)", "position": "(515.1,233.9,416.4x287.6)", "container": "右列", "shape": "同左", "connect": "映射终点(B绑定)", "color_rgb": "同左", "text": "①业务场景分析法→L4识别：基础属性标签/维度、业务属性…、生命周期…、关联关系…、规则约束…(五类L4,与左列同名对应)", "effect": "无", "non_color_backup": "同名一一对应(行位对齐)"},
  {"role": "左扇出四线+残段(24/26/27/28/29)", "position": "(105.2,300.4-497.6,26.2宽bent3 fV)", "container": "左panel内", "shape": "bentConnector3×4+straight残段", "connect": "24:87#3→42#1/26:87#3→9#1/27:87#3→18#1/28:87#3→21#1(xml)；29 begin 87#3→悬", "color_rgb": "ln=009200 w3175 尾triangle", "text": "-", "effect": "无", "non_color_backup": "四弯一残扇出束"},
  {"role": "右五横箭头(50-54)", "position": "(468.7-570.1,y300.4-498.5)", "container": "两列间", "shape": "straightConnector1×5", "connect": "50:42#3→33#1/51:9#3→36#1/52:15#3→39#1/53:20#3→43#1/54:23#3→47#1(xml,53/54起点挂文本框quirk)", "color_rgb": "ln=009200 w3175 尾arrow+dash", "text": "-", "effect": "无", "non_color_backup": "五线等距一一对应(强)"}
 ],
 "rebuild_spec": {
  "bindings": "10cxn: 双端24/26/27/28(87#3→42/9/18/21#1)+50/51/52/53/54(42/9/15/20/23#3→33/36/39/43/47#1)；begin-only 29(87#3→悬)——53/54起点=说明文本框原样",
  "d_edges": "E05(29第五扇出)按残段+几何贴合15左缘记D；一一对应语义由箭头承载（U3）",
  "groups": "0组",
  "unbound_lines": "无（29为begin-only非全悬空）",
  "special_objects": "左扇出bent3×4带fV；右五线dash+尾arrow（全页dash横线族）；FFF4D9顶带直值"
 },
 "refinement": [
  {"id": "R2-73", "severity": "P0", "location": "五横箭头dash+尾arrow", "issue": "50-54为虚线空心箭头（与24-29实线三角族不同端型）——端型混用即失两族差异", "fix_for_replica": "50-54=prstDash dash+tailEnd arrow；24-29=实线+triangle；两族分别落盘", "status": "open"},
  {"id": "R2-74", "severity": "P0", "location": "53/54绑定quirk", "issue": "起点挂说明文本框#20/#23（非行容器）——'修正'绑定即偏离XML地面真值（合同U1）", "fix_for_replica": "绑定原样照挂；线位坐标原样", "status": "open"},
  {"id": "R2-75", "severity": "P1", "location": "29残段", "issue": "第五扇出唯一单端（24.7x0.1近水平残段）——补全即越权", "fix_for_replica": "begin绑定+悬空端原样", "status": "open"},
  {"id": "R2-76", "severity": "P2", "location": "'业务数据目的'笔误", "issue": "疑'目录'（合同U2）", "fix_for_replica": "原值+校注", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】53/54挂文本框", "disposition": "保持原样", "action": "绑定与线位原样（R2-74）"},
  {"u": "U2【文】笔误", "disposition": "保持原样", "action": "原值+校注"},
  {"u": "U3【构】一一对应", "disposition": "保持原样", "action": "由五箭头绑定承载，不加'一一对应'字样"}
 ]
}

# ============ p20 三、项目流程--3.1 ②数据识别法执行流 ============
R["pages"]["p20"] = {
 "schema_check": {
  "adopted": "三步竖链→三类汇聚→合流标准化图式：顶部双法带（同p19同构：18 FFF4D9+27/20白条+34/51文本）；左列三步竖链（87'提取/系统清单'→4'识别/业务表'→6'表字段信息识别'——cxn16/17双端竖箭头ln009200尾arrow）；中部三类行组29（175.2,387.2,317.2x139.2 FFF4D9容器）内三行（42主数据表/字段+7枚举类表/字段+10实体表/字段各附定义）+cxn19（横线142.9,456.7,32.3x0.4,双端6#3→18#1——endCxn挂顶部方法带#18与几何终点枚举行#7不符,作者误绑原样）；三支汇流cxn21/24/28（bent3,7#3/10#3/42#3→26#1,21/24带dash尾arrow）入26'自下而上梳理·维度/标签'（含内嵌30维度/标签）；上路径35'①业务场景分析法'→33'自上而下设计·维度/标签'（含内嵌）经cxn36（464.1,314.5,52.4x1.2 fV尾arrow）；合流加号图标pic37（image18.png 21x21@548,378）居33/26与38之间；右'标准化'竖卡38（665.6,320.5,90.3x161.1,fill F7F2C0 lnFFFFFF 3D——'名称统一/定义统一/标签值统一/维度枚举值统一/管理部门确定'五条）+两汇入cxn47/48（bent3,33#3/32#3→38#1,ln009200 w12700尾arrow）；产出图标pic49（image20.png 32x26@776,387 svgBlip+PNG回退）+标准L4框46",
  "rejected": [
   "把cxn19终点改绑枚举行#7：endCxn挂#18系作者误绑——绑定复刻原样,语义按几何读（合同U1）",
   "给标准化→标准L4补cxn：仅图标#49居间（D级,合同U2）——保留图标位勿加线",
   "把加号37/产出49矢量重绘：svgBlip+PNG回退双资产——LO渲染只出位图（合同U3）",
   "把三类行与三步链之间加箭头：汇流由21/24/28三条bent3承载（起点即三类行）",
   "把38竖卡横排：90.3x161.1竖长比+F7F2C0独有色"
  ],
  "reason": "A p20 48对象/9cxn全双端+2pic；箭头端XML实测16/17/19/36尾arrow、21/24/28尾arrow带dash(21/24)、47/48尾arrow；阅图p20确认左竖链+中部三类+加号+右竖卡"
 },
 "visual_reading": {
  "focus": "右侧F7F2C0'标准化'竖卡与加号图标——依据: 阅图竖长色块+圆形图标",
  "start": "页题→顶带①②→左三步竖链87→4→6→三类行（主数据/枚举类/实体）→三支汇流→26'自下而上梳理'→（上路径33'自上而下设计'←36←35①法）→加号37→标准化38五条→产出图标49→标准L4",
  "zones": "页题带/顶带(41.4-931.3,y58.1-185.5)/三步竖链(x73-145,y283.1-439.4)/三类行组29(175.2-492.4,y387.2-526.4)/双路径框33/35区(y300-330)/加号位(548,378)/标准化卡38(665.6-755.9,y320.5-481.6)/产出图标49(776,387)",
  "channels": "竖链通道=16/17（87→4→6）；三汇通道=21/24/28（三类→26）；上路径=36（35→33）；合流通道=47/48（33/26→38）；图标通道=37加号/49产出（无线）",
  "feedback_vs_forward": "自下而上（三步→三类→梳理）与自上而下（①法→设计）双路径经加号合流入标准化——单向前进无回环"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(5)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "顶双法带(18+27/20)", "x": 41.4, "y": 58.1, "w": 889.9, "h": 127.4},
  {"name": "三步竖链(87/4/6)", "x": 73.0, "y": 283.1, "w": 72.0, "h": 156.3},
  {"name": "三类行组(29)", "x": 175.2, "y": 387.2, "w": 317.2, "h": 139.2},
  {"name": "双路径框(35→33)", "x": 420.0, "y": 300.0, "w": 210.0, "h": 30.0},
  {"name": "自下而上框(26/30)", "x": 420.0, "y": 409.0, "w": 210.0, "h": 30.0},
  {"name": "加号图标(37)", "x": 548.0, "y": 378.0, "w": 21.0, "h": 21.0},
  {"name": "标准化竖卡(38)", "x": 665.6, "y": 320.5, "w": 90.3, "h": 161.1},
  {"name": "产出图标(49)+标准L4(46)", "x": 776.0, "y": 387.0, "w": 90.0, "h": 40.0}
 ]},
 "encoding_table": [
  {"role": "页题(5)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.1标签&维度与目录设计思路（②数据识别法）", "effect": "无", "non_color_backup": "页题位"},
  {"role": "顶双法带(18+27/20+34/51)", "position": "(41.4,58.1,889.9x127.4)", "container": "顶部", "shape": "roundRect+两白条", "connect": "支持(B)", "color_rgb": "FFF4D9直值+bg1白条", "text": "①业务场景分析法…/②数据识别法…(同p19同构)", "effect": "无", "non_color_backup": "双行带式"},
  {"role": "三步竖链(87/4/6)+两竖箭头(16/17)", "position": "x73-145,y283.1-439.4", "container": "左列", "shape": "框+straightConnector1", "connect": "16:87#2→4#0/17:4#2→6#0(xml先后)", "color_rgb": "ln=009200 w9525 尾arrow", "text": "提取/系统清单→识别/业务表→表字段信息识别", "effect": "无", "non_color_backup": "三框纵列+两箭头"},
  {"role": "三类行组(29:42/7/10)", "position": "(175.2,387.2,317.2x139.2)", "container": "中部", "shape": "FFF4D9容器+三行", "connect": "汇聚起点(21/24/28)", "color_rgb": "容器fill=srgbClr FFF4D9", "text": "主数据表/字段(…定义)/枚举类表/字段(…)/实体表/字段(…)三行各附定义", "effect": "无", "non_color_backup": "三行等距+定义小字"},
  {"role": "误绑横线(19)", "position": "(142.9,456.7,32.3x0.4)", "container": "6→三类区", "shape": "straightConnector1", "connect": "双端6#3→18#1(误绑原样;语义按几何=表字段识别→枚举行)", "color_rgb": "ln=009200 w9525 尾arrow", "text": "-", "effect": "无", "non_color_backup": "横线位"},
  {"role": "三支汇流(21/24/28)", "position": "(486.9-524.3,y409.4-505.2)", "container": "三类→26", "shape": "bentConnector3×3", "connect": "21:7#3→26#1/24:10#3→26#1/28:42#3→26#1(xml)", "color_rgb": "ln=009200 w3175 尾arrow(21/24 dash)", "text": "-", "effect": "无", "non_color_backup": "三弯汇聚束"},
  {"role": "上路径(35→33)+线(36)", "position": "y300-330区+(464.1,314.5,52.4x1.2 fV)", "container": "上部", "shape": "框+straightConnector1", "connect": "36:35#3→33#1(xml)", "color_rgb": "ln=009200 w9525 尾arrow", "text": "①业务场景分析法→自上而下设计·维度/标签(内嵌维度/标签)", "effect": "无", "non_color_backup": "框序+横线"},
  {"role": "自下而上框(26/30)", "position": "y409-439区", "container": "中下", "shape": "框+内嵌", "connect": "汇流终点", "color_rgb": "同框式", "text": "自下而上梳理·维度/标签(内嵌维度/标签)", "effect": "无", "non_color_backup": "与33对称位"},
  {"role": "合流加号(pic37)", "position": "(548,378,21x21)", "container": "33/26与38之间", "shape": "pic(image18.png)", "connect": "汇聚(D:加号语义,图标非cxn)", "color_rgb": "位图", "text": "-", "effect": "无", "non_color_backup": "圆形加号图标独占(U2/U3)"},
  {"role": "标准化竖卡(38)", "position": "(665.6,320.5,90.3x161.1)", "container": "右侧", "shape": "rect竖卡", "connect": "汇流终点(47/48)", "color_rgb": "fill=srgbClr F7F2C0 ln=FFFFFF w12700", "text": "标准化：名称统一/定义统一/标签值统一/维度枚举值统一/管理部门确定", "effect": "3D(scene3d/sp3d)", "non_color_backup": "竖长比+F7F2C0独有色+3D"},
  {"role": "两汇入线(47/48)", "position": "(597.2,314.5/401.1,68.4宽bent3)", "container": "33/26→38", "shape": "bentConnector3×2", "connect": "47:33#3→38#1/48:32#3→38#1(xml)", "color_rgb": "ln=009200 w12700 尾arrow(48 fV)", "text": "-", "effect": "无", "non_color_backup": "双弯汇入"},
  {"role": "产出图标(pic49)+标准L4(46)", "position": "(776,387,32x26)+(邻框)", "container": "38右侧", "shape": "pic(svgBlip+PNG)+框", "connect": "转化(D:仅图标居间,U2)", "color_rgb": "位图(svg+PNG双资产)", "text": "标准L4", "effect": "无", "non_color_backup": "图标→产出框顺序"}
 ],
 "rebuild_spec": {
  "bindings": "9cxn全双端: 16(87#2→4#0)/17(4#2→6#0)/19(6#3→18#1误绑原样)/21(7#3→26#1)/24(10#3→26#1)/28(42#3→26#1)/36(35#3→33#1)/47(33#3→38#1)/48(32#3→38#1)",
  "d_edges": "E10(标准化→标准L4)D级：仅保图标49位，不加线；E03语义按几何读（绑定原样）",
  "groups": "0组",
  "unbound_lines": "无（全双端）",
  "special_objects": "38竖卡3D+F7F2C0独有色；pic37/49 svgBlip+PNG回退（LO只出位图）；dash线2条(21/24)"
 },
 "refinement": [
  {"id": "R2-77", "severity": "P0", "location": "cxn19误绑原样", "issue": "endCxn=#18与几何终点(枚举行#7)不符——重绑即偏离XML（合同U1）；但复刻后视觉若显错接需与源渲染对照确认源稿本就如此", "fix_for_replica": "绑定按XML照挂+线位原样；渲染对比源图同位置", "status": "open"},
  {"id": "R2-78", "severity": "P0", "location": "加号/产出svg图标", "issue": "svgBlip+PNG回退——只搬位图半边会丢清晰度（WPS优先svg,LO只出PNG,合同U3）", "fix_for_replica": "双资产(pic的svgBlip+blipFill回退)整体搬运；两渲染器各验一次", "status": "open"},
  {"id": "R2-79", "severity": "P1", "location": "F7F2C0竖卡3D", "issue": "独有色+竖长比+3D——改横/改色/丢3D均失'标准化=终点强调'", "fix_for_replica": "90.3x161.1原比例+F7F2C0+3D", "status": "open"},
  {"id": "R2-80", "severity": "P2", "location": "三汇线dash差异", "issue": "21/24带dash、28不带——细节端型族", "fix_for_replica": "逐条dash属性保", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【边】19误绑", "disposition": "保持原样", "action": "绑定原样+语义按几何记（R2-77）"},
  {"u": "U2【边】标准化→L4无线", "disposition": "保持原样", "action": "仅图标位，不加线"},
  {"u": "U3【图】svg+PNG", "disposition": "保持原样", "action": "双资产搬运（R2-78）"}
 ]
}

# ============ p21 三、项目流程--3.2项目分工及流程（五泳道蛇形） ============
R["pages"]["p21"] = {
 "schema_check": {
  "adopted": "五泳道蛇形图式：五横道行带（135数据治理小组y98-180/136领域对接人y188-270/137数仓组y279-361/138数据平台小组y369-458/139滴普y465-529，均856.1x63-89白roundRect+左侧道标签18/20/22/23/74）+三段任务横幅（9'维度目录建设'x88-310/170'维度目录梳理&完善'x351-708 00B050 3D 356.9x34@52.9/171'维度目录系统化'x732-935）+八任务框蛇形折返（1.建立方法论#2@x131道1[内列四步:初稿编制/方法论评审/定稿/宣贯]→2.维度梳理#28@x356道3[L3维度集/L4维度/标准化]→3.标签梳理#15@x356道4[L3标签集/L4标签/标准化/标签中维度]→4.目录完善#21@x542道1[完善定义/整合]→5.目录确认#34@x542道2[确认/修改/补充完善]→6.录入数据平台@x694道1(y106-173——落数据治理小组行带,U1原文如此)→7.目录打通指标中心#36@x76x道3→8.打通标签中心#43道4）+底部62'数据平台功能补充'(道5,内六功能小框)+63 92D050色条；七条cxn（ln009200 w3175尾triangle）：10(2#3→28#1 bent3自道1折向道3)/55(21#2→42#0竖线)/103(28#2→16#0 fH)/107(36#2→44#0)/54(34#3→50#1 fV bent3)/105(悬空 bent3 fV——3→4蛇形回上)/106(悬空 fH竖线——6→7右列纵落)",
  "rejected": [
   "把6.录入数据平台挪到数据平台小组道：与页24表r6'维度目录初始化录入=数据治理组'互证，落道系原文——原样保留（合同U1）",
   "把3.标签梳理挪道或改参与方：落数据平台小组道与页24表r3/r4口径不一致——两页各自原样（合同U2）",
   "给105/106补绑定：蛇形链3→4与6→7为D级无绑定（合同U3）",
   "把五道标签做成竖列：横道行带+左标签结构",
   "把任务框编号改圆圈数字：源为'1.'-'8.'句点式"
  ],
  "reason": "A p21 75对象/7cxn(5双端+2悬空)；箭头端XML实测七条全尾triangle；阅图p21确认五横道+蛇形折返+底部功能带；泳道归属经B2b与p24表互证"
 },
 "visual_reading": {
  "focus": "三段00B050任务横幅（梳理&完善/系统化）与蛇形折返线——依据: 阅图横幅色带+跨道连线",
  "start": "页题→左道标签列（数据治理小组→滴普纵读）→横幅1区（1.建立方法论）→蛇形1→2(跨道下行)→2→3(道3→道4)→3→4(回上道1)→4→5(道1→道2)→5→6(右列)→6→7(纵落道3)→7→8(道4)→底部62功能补充",
  "zones": "页题带/道1-5行带(y98-529)/横幅区(y52.9-86.9)/任务框群(x120-930)/蛇形通道(x264-488与x831)/底部功能带(y464.9-529)",
  "channels": "蛇形通道=10/55/103/107/54五条绑定线+105/106两条悬空线（3→4回上弯/6→7右列纵落）；道位通道=任务框所在行带即参与方编码；横幅通道=三段阶段覆盖",
  "feedback_vs_forward": "1→8单向蛇形折返推进——无反馈；道位=分工（只读位置即可判参与方）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(5)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "三段横幅(9/170/171)", "x": 78.1, "y": 52.9, "w": 856.1, "h": 34.0},
  {"name": "道1行带(135)", "x": 78.1, "y": 98.0, "w": 856.1, "h": 82.5},
  {"name": "道2行带(136)", "x": 78.1, "y": 187.7, "w": 856.1, "h": 82.0},
  {"name": "道3行带(137)", "x": 78.1, "y": 279.2, "w": 856.1, "h": 82.5},
  {"name": "道4行带(138)", "x": 78.1, "y": 369.4, "w": 856.1, "h": 88.6},
  {"name": "道5行带(139)", "x": 78.1, "y": 464.9, "w": 856.1, "h": 63.9},
  {"name": "蛇形通道(10/55/103/107/54/105/106)", "x": 263.8, "y": 134.6, "w": 568.0, "h": 280.9}
 ]},
 "encoding_table": [
  {"role": "页题(5)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目流程--3.2项目分工及流程", "effect": "无", "non_color_backup": "页题位"},
  {"role": "五道行带(135-139)+道标签(18/20/22/23/74)", "position": "(78.1,y98/188/279/369/465,856.1x各)", "container": "slide", "shape": "roundRect白行带+左标签", "connect": "范围(道=参与方,B构型)", "color_rgb": "行带FFFFFF；标签绿系(渲染)", "text": "数据治理小组/领域对接人/数仓组/数据平台小组/滴普", "effect": "无", "non_color_backup": "行带y位即分工通道(强)"},
  {"role": "三段任务横幅(9/170/171)", "position": "(88.1/351.2/732,52.9,222/356.9/203x34)", "container": "顶部", "shape": "roundRect 3D", "connect": "范围(阶段覆盖任务框,B)", "color_rgb": "fill=srgbClr 00B050 ln=FFFFFF w12700", "text": "维度目录建设/维度目录梳理&完善/维度目录系统化", "effect": "3D", "non_color_backup": "横幅x覆盖=阶段辖任务"},
  {"role": "八任务框(2/28/15/21/34/44系/36/43)", "position": "蛇形位(见adopted)", "container": "各行带内", "shape": "roundRect白框+编号", "connect": "先后(蛇形线,B绑定+D)", "color_rgb": "白框tx1字", "text": "1.建立方法论(初稿编制/方法论评审/定稿/宣贯)…8.打通标签中心", "effect": "无", "non_color_backup": "1.-8.编号+框位道位双编码"},
  {"role": "蛇形绑定线(10/55/103/107/54)", "position": "(263.8,138)/(608.3,161.6)/(421.8,355.4)/(831.8,354.9)/(674.6,139.7)", "container": "跨道", "shape": "bentConnector3/straightConnector1", "connect": "10:2#3→28#1/55:21#2→42#0/103:28#2→16#0(fH)/107:36#2→44#0/54:34#3→50#1(fV)(xml)", "color_rgb": "ln=009200 w3175 尾triangle", "text": "-", "effect": "无", "non_color_backup": "折返走向"},
  {"role": "蛇形悬空线(105/106)", "position": "(488.1,134.6,54.2x280.9 fV)/(831.6,173.3,0.2x114.5 fH)", "container": "3→4与6→7", "shape": "bentConnector3/straightConnector1", "connect": "悬空(D:3→4回上/6→7纵落)", "color_rgb": "ln=009200 w3175 尾triangle", "text": "-", "effect": "无", "non_color_backup": "几何唯一贴合"},
  {"role": "底部功能带(62/63)", "position": "(120.2,468.6,781.2x58.5)", "container": "道5", "shape": "rect+roundRect色条", "connect": "支持(平台功能补充)", "color_rgb": "63 fill=srgbClr 92D050；62 ln=92D050 w12700", "text": "数据平台功能补充(六功能小框)", "effect": "无", "non_color_backup": "底带+色条"}
 ],
 "rebuild_spec": {
  "bindings": "7cxn: 双端10(2#3→28#1)/55(21#2→42#0)/103(28#2→16#0)/107(36#2→44#0)/54(34#3→50#1)；悬空105/106——原样",
  "d_edges": "E03(105:3→4)与E06(106:6→7)D级：几何唯一贴合直绘不补绑；泳道归属两处口径(U1/U2)原样",
  "groups": "0组",
  "unbound_lines": "105(fV bent3)/106(fH竖线)——两属性+尾triangle保",
  "special_objects": "三横幅3D(00B050+FFFFFF描边)；蛇形fV/fH三条(54/103/105/106)；道带等距结构"
 },
 "refinement": [
  {"id": "R2-81", "severity": "P0", "location": "蛇形悬空线105/106", "issue": "3→4回上弯与6→7纵落为全链闭环关键两段——漏画蛇形断链；补绑则违复原纪律", "fix_for_replica": "两线按坐标+flip直绘；渲染核对105自3右缘上折至4左缘、106自6底纵落至7顶", "status": "open"},
  {"id": "R2-82", "severity": "P0", "location": "泳道归属业务事实(6./3.落道)", "issue": "6.录入数据平台落在数据治理小组道、3.标签梳理落在数据平台小组道——与p24表口径部分不一致系源文原状,'顺手修正'即篡改分工事实（合同U1/U2）", "fix_for_replica": "两框按源道位复刻；构建说明留痕两页口径差（与p24互证备案）", "status": "open"},
  {"id": "R2-83", "severity": "P1", "location": "三横幅3D", "issue": "00B050+白描边+3D——丢3D/描边即失阶段横幅质感", "fix_for_replica": "3D+lnFFFFFF w12700原样", "status": "open"},
  {"id": "R2-84", "severity": "P2", "location": "任务框子步骤", "issue": "各框内子步骤列表（如1.框四步）——漏子步骤即失分工粒度", "fix_for_replica": "按B2b l1-l5全量子项复刻", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【构】6.落数据治理小组道", "disposition": "保持原样", "action": "道位原样+与p24表互证备案（R2-82）"},
  {"u": "U2【构】3.落道与表口径不一", "disposition": "保持原样", "action": "两页各自原样"},
  {"u": "U3【边】105/106无绑定", "disposition": "保持原样", "action": "悬空直绘（R2-81）"}
 ]
}

# ============ p22 目录页（章四指针） ============
R["pages"]["p22"] = {
 "schema_check": {
  "adopted": "全稿目录图式（4/4）：同构；run绿集={行10}仅'四、项目计划'（XML 1绿run/21灰runs,像素双核行10绿282px）",
  "rejected": [
   "给'三、项目流程'组保绿（p15遗留）：本页已回落灰A6A6A6——绿随章走（B2b U2已核）",
   "加页码或底条"
  ],
  "reason": "XML run直读slide22+像素对账行10绿、行1-9灰"
 },
 "visual_reading": {
  "focus": "行10绿'四、项目计划'（单行绿）", "start": "目录绿条→行10(绿)→自上而下灰行扫读",
  "zones": "同p2；绿行(y≈461.5-484.9)", "channels": "run色二态", "feedback_vs_forward": "不适用"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "目录条目文本框(2)", "x": 339.25, "y": 184.35, "w": 276.5, "h": 308.4},
  {"name": "绿行(行10)", "x": 339.25, "y": 461.5, "w": 276.5, "h": 21.2}
 ]},
 "encoding_table": [
  {"role": "目录十条目", "position": "(339.25,184.35,276.5x308.4)", "container": "slide层", "shape": "rect文本框(id2)", "connect": "导航(B)", "color_rgb": "行10=00B050加粗(1 run)；行1-9=bg1+lumMod65000(→A6A6A6)加粗(21 runs)", "text": "十行同p2", "effect": "无", "non_color_backup": "两级缩进+行距"}
 ],
 "rebuild_spec": {"bindings": "0cxn", "d_edges": "无", "groups": "无", "unbound_lines": "无", "special_objects": "同源txBody复制；绿集={10}"},
 "refinement": [
  {"id": "R2-85", "severity": "P0", "location": "绿行单行边界", "issue": "绿集={10}单行1 run——上一章组回落灰勿遗留", "fix_for_replica": "逐run着色；像素抽验行10绿/行9灰", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【文】p23标题'三、项目计划'与目录'四、'编号不一", "disposition": "保持原样", "action": "两处各自原样（见p23）"},
  {"u": "U2【文→已核】run级铁证", "disposition": "已裁决", "action": "单行绿00B050+21 runs灰bg1+lumMod65%"}
 ]
}

# ============ p23 三、项目计划（甘特图） ============
R["pages"]["p23"] = {
 "schema_check": {
  "adopted": "时间轴甘特图式：页题6'三、项目计划'（编号与目录'四、'不一致,原文）；左侧竖条36（73.8,104.7,35x332.4,fill 44BD35 lnFFFFFF,'维度目录建设'竖排）；顶部时间轴=rightArrow 244（73.8,91.2,805x8.2,fill 6AC464）+六刻度文字（09.20/09.30/1030/11.100/11.30/长期——'1030''11.100'缺字原文）+六枚菱形旗标custGeom（305@291.3/307@391.7/308@558.6/9@643.4/17@782.2/310@851.3,均44BD35 12.3x17.8@y76.4）+红旗flowChartPunchedTape 3（626,100.2,21.2x15.4,fill FF0000——里程碑旗）；五条竖网格线cxn28/30/31/34/2（x296.6/397.4/565/788.7/648.8,y93.4-446,ln 23551A w3175,无绑定,非语义边）；九条甘特带homePlate（39完成立项@119-297/5方法论编制及宣贯@297-396/54标签L3-L4梳理完善与7维度L3-L4梳理完善@400-564/11目录的确认与13录目录入平台@564-649/19目录关联标签中心/21目录关联指标中心/22指标中心关联标签中心@651-787,均44BD35 21.2高）+底部功能带16'维度目录管理功能设计开发'@139-433/18'维度目录&指标中心&标签中心打通的相关功能开发'@139-431/4与20'平台能力不断完善/迭代'@433-861（长带）+两里程碑标注52'维度目录建设完成'@x650（11.10刻度右缘,红旗3旁）与62'项目完成 持续运营'@x782",
  "rejected": [
   "修刻度'1030'→'10.30'、'11.100'→'11.10'：原文缺字原样（合同U1）",
   "把里程碑52挪到11.30对齐页24表末项：位于x650（11.10刻度右缘）——以原位为准（合同U2）",
   "删五条网格线：非语义边但为甘特骨架——全保（合同U3）",
   "统一页题编号'四、'：页题写'三、'系原文,与目录不一致两处各自原样（合同p22 U1）",
   "把九带+两长带改成表格：homePlate五边形带状独占"
  ],
  "reason": "A p23 37对象/5cxn全悬空；箭头端XML实测五条全none（网格线）；阅图p23确认绿箭头时间轴+菱形旗标+红旗+九带；带位x区间与B2b g1-m1逐条核对"
 },
 "visual_reading": {
  "focus": "顶部绿色时间轴箭头与红旗里程碑（FF0000唯一红）——依据: 阅图色彩稀缺性",
  "start": "页题→左竖条'维度目录建设'→时间轴自左（09.20）右行（长期）→逐带自上而下（完成立项→方法论→标签/维度梳理→确认录入→三打通）→底部两长带（功能开发/迭代）→红旗52'维度目录建设完成'",
  "zones": "页题带/时间轴带(y76.4-99.4)/刻度旗标带(y76.4-93.8)/网格线区(x296.6-788.7,y93.4-446)/九带区(y135.3-428)/底部长带区(y445.1-503.2)/里程碑位(x626-650与x782)",
  "channels": "时间通道=244箭头+六刻度+五网格线；带通道=homePlate带的x起止（时间范围编码）；里程碑通道=红旗3+标注52/62",
  "feedback_vs_forward": "纯时间推进（09.20→长期）——无反馈；带长=工期、带位=起止（业务事实坐标）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(6)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "左竖条(36)", "x": 73.8, "y": 104.7, "w": 35.0, "h": 332.4},
  {"name": "时间轴带(244+刻度+旗标)", "x": 73.8, "y": 76.4, "w": 805.0, "h": 23.0},
  {"name": "红旗里程碑(3)", "x": 626.0, "y": 100.2, "w": 21.2, "h": 15.4},
  {"name": "网格线区(28/30/31/34/2)", "x": 296.6, "y": 93.4, "w": 492.1, "h": 352.8},
  {"name": "九带区(39-22)", "x": 118.9, "y": 135.3, "w": 668.3, "h": 292.8},
  {"name": "底部长带区(16/18/4/20)", "x": 139.1, "y": 445.1, "w": 721.8, "h": 58.3}
 ]},
 "encoding_table": [
  {"role": "页题(6)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "三、项目计划(编号与目录'四、'不一,原文)", "effect": "无", "non_color_backup": "页题位"},
  {"role": "左竖条(36)", "position": "(73.8,104.7,35x332.4)", "container": "左缘", "shape": "rect竖条", "connect": "范围(轴名)", "color_rgb": "fill=srgbClr 44BD35 ln=FFFFFF w12700", "text": "维度目录建设(竖排)", "effect": "无", "non_color_backup": "窄竖条形态独占"},
  {"role": "时间轴箭头(244)", "position": "(73.8,91.2,805x8.2)", "container": "顶部", "shape": "rightArrow(形状)", "connect": "先后(时间,B)", "color_rgb": "fill=srgbClr 6AC464", "text": "-", "effect": "无", "non_color_backup": "通栏右向箭头"},
  {"role": "六刻度+菱形旗标(305/307/308/9/17/310)", "position": "y76.4六枚@x291.3-851.3", "container": "时间轴上", "shape": "custGeom菱形旗+刻度文字", "connect": "范围(刻度锚)", "color_rgb": "fill=srgbClr 44BD35", "text": "09.20/09.30/1030/11.100/11.30/长期(缺字原文)", "effect": "无", "non_color_backup": "旗标x位=刻度位"},
  {"role": "红旗里程碑(3)", "position": "(626,100.2,21.2x15.4)", "container": "11.10刻度下", "shape": "flowChartPunchedTape", "connect": "判断(里程碑)", "color_rgb": "fill=srgbClr FF0000(全页唯一红)", "text": "(旗形)", "effect": "无", "non_color_backup": "旗形+独红色(强)"},
  {"role": "五网格线(28/30/31/34/2)", "position": "x296.6/397.4/565/648.8/788.7,y93.4-446", "container": "甘特区", "shape": "line(cxn,无绑定)", "connect": "非语义边(U3)——网格骨架", "color_rgb": "ln=srgbClr 23551A w3175(31/2带fH fV)", "text": "-", "effect": "无", "non_color_backup": "纵贯位=刻度对齐"},
  {"role": "九甘特带(39/5/54/7/11/13/19/21/22)", "position": "y135.3-428逐带(见adopted x区间)", "container": "甘特区", "shape": "homePlate(五边形带)", "connect": "先后(时间范围,B)", "color_rgb": "fill=srgbClr 44BD35", "text": "完成立项(至09.20)/方法论编制及宣贯/标签L3-L4梳理完善/维度L3-L4梳理完善/目录的确认/录目录入平台/目录关联标签中心/目录关联指标中心/指标中心关联标签中心", "effect": "无", "non_color_backup": "带x起止=工期(业务事实坐标,禁改)"},
  {"role": "底部功能带(16/18/4/20)", "position": "y445.1-503.2", "container": "底部", "shape": "homePlate长带", "connect": "支持(平台迭代)", "color_rgb": "fill=44BD35", "text": "维度目录管理功能设计开发/维度目录&指标中心&标签中心打通的相关功能开发/平台能力不断完善/迭代×2", "effect": "无", "non_color_backup": "两行四带长条"},
  {"role": "里程碑标注(52/62)", "position": "x650/x782,y≈425-440", "container": "红旗下/右端", "shape": "文本标注", "connect": "判断(里程碑)", "color_rgb": "tx1系", "text": "维度目录建设完成/项目完成 持续运营", "effect": "无", "non_color_backup": "标注位挂靠刻度(52@11.10右缘,U2)"}
 ],
 "rebuild_spec": {
  "bindings": "5cxn全悬空（28/30/31/34/2网格线）——直绘不补绑不入语义",
  "d_edges": "无语义D边（时间关系由带位承载）；E0条目时间范围=带x坐标业务事实",
  "groups": "0组",
  "unbound_lines": "五条23551A网格线（31/2带fH fV）坐标原样",
  "special_objects": "homePlate甘特带13条（九+四长）；custGeom菱形旗×6；FF0000红旗flowChartPunchedTape（prst稀缺型,prstGeom直写）；rightArrow时间轴；刻度缺字原文"
 },
 "refinement": [
  {"id": "R2-86", "severity": "P0", "location": "甘特带x坐标=业务数据", "issue": "13条带的起止x位即工期数据（零依赖线页）——挪带即改计划事实", "fix_for_replica": "逐带x/w按源直落；渲染对照源图逐带核起止刻度", "status": "open"},
  {"id": "R2-87", "severity": "P0", "location": "刻度缺字(1030/11.100)", "issue": "补字即篡改原文（合同U1）——但复刻后易被下游'顺手修正'", "fix_for_replica": "缺字原样+构建校注锁定；验收清单明示'刻度缺字=源稿原状'", "status": "open"},
  {"id": "R2-88", "severity": "P0", "location": "红旗FF0000+52挂靠位", "issue": "全页唯一红=里程碑强调；52在x650（11.10右缘）非11.30——挪旗/挪标注即改里程碑口径（合同U2）", "fix_for_replica": "旗3+52原位；与页24表11.30口径差备案", "status": "open"},
  {"id": "R2-89", "severity": "P1", "location": "五网格线fH fV(31/2)", "issue": "两条带双flip——纯竖线flip视觉无差但属性对账会挂", "fix_for_replica": "属性照源保留（勿清洗flip）", "status": "open"},
  {"id": "R2-90", "severity": "P2", "location": "页题编号不一", "issue": "'三、'vs目录'四、'（合同p22 U1）", "fix_for_replica": "页题原样'三、项目计划'+留痕", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【时】刻度缺字", "disposition": "保持原样", "action": "原样+校注（R2-87）"},
  {"u": "U2【时】里程碑挂靠", "disposition": "保持原样", "action": "原位为准（R2-88）"},
  {"u": "U3【边】五网格线", "disposition": "保持原样", "action": "全保不入语义账本"}
 ]
}

# ============ p24 四、项目计划--周工作跟进清单（表格页） ============
R["pages"]["p24"] = {
 "schema_check": {
  "adopted": "表格+双卡图式：页题25'周工作跟进清单'；主表graphicFrame 3（35.2,52.5,888.2x378.3,12行×6列——表头:核心事项/核心输出物/参与方/计划完成时间/当前状态；四阶段分组：方法论编制（r1梳理模版编制/r2方法论定稿&宣贯,9.30已完成）、维度&标签梳理完善（r3已有维度/标签梳理完善10.30进行中/r4维度标签相关属性的确认11.10未开始/r5…）、维度目录系统化（r6初始化录入11.10/r7关联标签中心与关联指标中心11.21/r8指标中心关联标签中心11.?、r9…）、其他（r10当前状态空/r11输出物/参与方/状态多格空——原文留空,null勿补）+r12…）；底部双卡——上周卡372（29.8,444.7,442.6x73.5白roundRect ln868686 w9525）+绿标签375（37,453.3,52.5x58.5,00B050 3D'上周'竖排）+文本42'1.完成启动会；2.老版本数据字段中维度的梳理,完成50%。'；本周卡24+376+7（同构,'1.老版本数据字段中维度的梳理,完100%；2.已有标签/维度的梳理,进…'）",
  "rejected": [
   "补r10/r11空格：原文留空（或合并）——如实null勿补（合同U1）",
   "给表格与双卡加连接线：无绑定关系（合同U2）",
   "把'上周/本周'绿标签横排：52.5x58.5竖长比+3D",
   "把表格重画为文本网格：graphicFrame原生表整表搬运",
   "修'完成50%/完100%'不等式写法：原文原样"
  ],
  "reason": "A p24 8对象/0cxn/1gf；阅图p24确认12x6表+底部双卡；空格经B2b U1与渲染核对"
 },
 "visual_reading": {
  "focus": "主表（占页面70%）与底部两绿标签卡——依据: 阅图表格密度+绿色块",
  "start": "页题→表头六列→四阶段行组纵读（已完成→进行中→未开始状态列）→底部上周卡→本周卡",
  "zones": "页题带/主表gf3(35.2-923.4,y52.5-430.8)/上周卡(29.8-472.4,y444.7-518.2)/本周卡(480.9-923.5,y444.6-518.1)",
  "channels": "无连接线；通道=表格行列+状态列文字（已完成/进行中/未开始）+双卡并列",
  "feedback_vs_forward": "跟进清单周节律（上周→本周）——表内为计划-状态对照,无图形流"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "页题(25)", "x": 59.4, "y": 12.2, "w": 808.0, "h": 28.2},
  {"name": "主表gf(3)", "x": 35.2, "y": 52.5, "w": 888.2, "h": 378.3},
  {"name": "上周卡(372/375/42)", "x": 29.8, "y": 444.7, "w": 442.6, "h": 73.5},
  {"name": "本周卡(24/376/7)", "x": 480.9, "y": 444.6, "w": 442.6, "h": 73.5}
 ]},
 "encoding_table": [
  {"role": "页题(25)", "position": "(59.4,12.2,808x28.2)", "container": "slide", "shape": "rect文本", "connect": "-", "color_rgb": "tx1系", "text": "周工作跟进清单", "effect": "无", "non_color_backup": "页题位(注:目录章名'四、项目计划'与此页题措辞异,原文)"},
  {"role": "主跟进表(gf3)", "position": "(35.2,52.5,888.2x378.3)", "container": "slide", "shape": "graphicFrame表格12行x6列", "connect": "并列/先后(行组)", "color_rgb": "表格样式(渲染绿系表头)", "text": "核心事项/核心输出物/参与方/计划完成时间/当前状态五列表头+12行四阶段全量(r10/r11空格如实null)", "effect": "无", "non_color_backup": "行组次序+状态列文字(已完成/进行中/未开始)"},
  {"role": "上周卡(372+375+42)", "position": "(29.8,444.7,442.6x73.5)+(37,453.3,52.5x58.5)", "container": "底部左", "shape": "roundRect白卡+竖绿标签+文本", "connect": "并列(与本周卡,无绑定U2)", "color_rgb": "卡fill=srgbClr FFFFFF ln=868686 w9525；标签fill=00B050 ln=FFFFFF w12700", "text": "上周｜1.完成启动会；2.老版本数据字段中维度的梳理，完成50%。", "effect": "标签3D", "non_color_backup": "竖标签+左卡位"},
  {"role": "本周卡(24+376+7)", "position": "(480.9,444.6,442.6x73.5)", "container": "底部右", "shape": "同构", "connect": "并列", "color_rgb": "同上", "text": "本周｜1.老版本数据字段中维度的梳理，完100%；2.已有标签/维度的梳理，进…", "effect": "标签3D", "non_color_backup": "双卡同构对照(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0cxn",
  "d_edges": "E01表格行组关系由表格结构承载；双卡无绑定（U2）零线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "gf3整表搬运（12x6+空格null保真）；两绿标签3D竖排（52.5x58.5）"
 },
 "refinement": [
  {"id": "R2-91", "severity": "P0", "location": "表格空格null", "issue": "r10当前状态空、r11多格空——补'-'或'无'即虚构源数据（合同U1）", "fix_for_replica": "空格如实空；表格搬运保空单元格结构", "status": "open"},
  {"id": "R2-92", "severity": "P1", "location": "12x6表格完整性", "issue": "graphicFrame重建最易丢行/并格——r1-r12行组与四阶段分组是跟进语义骨架", "fix_for_replica": "整表XML搬运或逐格复刻后行数列数对账", "status": "open"},
  {"id": "R2-93", "severity": "P2", "location": "双卡措辞", "issue": "'完成50%/完100%'不等式写法原文", "fix_for_replica": "逐字保留", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【表】空格null", "disposition": "保持原样", "action": "如实空（R2-91）"},
  {"u": "U2【边】表-双卡无连线", "disposition": "保持原样", "action": "零线复刻"}
 ]
}

# ============ p25 空白结束页 ============
R["pages"]["p25"] = {
 "schema_check": {
  "adopted": "版式载体空白结束图式：slide层spTree 0对象（XML原值,非读取失败）；全部可见内容在slideLayout2——1张3D场景图pic（与封面同族浅色场景,主色E6EBEF像素实测）+2sp标语（'聚焦顾客，服务用户｜呈现过程，保障终端'/'Focus on customers, Serve users, Present process, Guarantee front-line users support'/'科技中心宗旨'）",
  "rejected": [
   "在slide层补'谢谢'字样或页码：0对象系源稿事实（合同claim+B2b U1）",
   "重画3D场景：版式层整体搬运",
   "把标语并入slide层：标语在slideLayout2"
  ],
  "reason": "A p25全计数0；版式slideLayout2直读=2sp+1pic；像素扫描全页无slide层前景内容（dark样本均来自版式场景图）"
 },
 "visual_reading": {
  "focus": "版式标语区（浅场景上的宗旨文字）——依据: 阅图唯一文字源",
  "start": "整页浅3D场景→标语文字区（版式定位）",
  "zones": "版式3D场景pic(整页)/标语sp区(版式层)", "channels": "无", "feedback_vs_forward": "不适用（结束页）"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "版式3D场景pic", "x": 0, "y": 0, "w": 960, "h": 540},
  {"name": "版式标语区", "x": 0, "y": 0, "w": 960, "h": 540}
 ]},
 "encoding_table": [
  {"role": "结束页标语(版式层)", "position": "slideLayout2内", "container": "slideLayout2", "shape": "sp×2(三段文字)", "connect": "-", "color_rgb": "版式run色(待版式层终验,渲染深色)", "text": "聚焦顾客，服务用户｜呈现过程，保障终端/Focus on customers…/科技中心宗旨", "effect": "无", "non_color_backup": "结束页唯一文字"},
  {"role": "3D场景底图(版式层)", "position": "整页", "container": "slideLayout2", "shape": "pic", "connect": "-", "color_rgb": "浅场景(主色E6EBEF像素实测)", "text": "-", "effect": "无", "non_color_backup": "与封面同族场景"}
 ],
 "rebuild_spec": {
  "bindings": "0cxn 0对象", "d_edges": "无", "groups": "无", "unbound_lines": "无",
  "special_objects": "slide层保持空spTree；复刻=沿用slideLayout2（或母版）承载全部结束页视觉——与p1版式复用同一策略"
 },
 "refinement": [
  {"id": "R2-94", "severity": "P0", "location": "空白页保真", "issue": "'空白=没做完'误判风险最高的一页——0对象是源稿设计（合同claim明示）", "fix_for_replica": "slide层零对象；版式层标语+场景随slideLayout2复用；构建说明明示'空白系原状'", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1【页】0对象系原值", "disposition": "保持原样", "action": "空白保真（R2-94）"},
  {"u": "U2【页】标语XML在版式", "disposition": "保持原样", "action": "版式层整体搬运自动携带；若母版另有页脚以母版为准"}
 ]
}

# ============ 统计与落盘 ============
def _stats():
    pages = R["pages"]
    p0 = p1_ = p2_ = 0
    p0_list = []
    zones_cnt = 0
    roles_cnt = 0
    disp = {}
    unk_cnt = 0
    for pk, pg in pages.items():
        for rf in pg.get("refinement", []):
            sev = rf.get("severity")
            if sev == "P0":
                p0 += 1; p0_list.append(f"{pk}:{rf['id']}")
            elif sev == "P1": p1_ += 1
            elif sev == "P2": p2_ += 1
        zones_cnt += len(pg.get("grayscale_skeleton", {}).get("zones", []))
        roles_cnt += len(pg.get("encoding_table", []))
        for u in pg.get("b_unknowns_disposition", []):
            unk_cnt += 1
            d = u.get("disposition", "?")
            disp[d] = disp.get(d, 0) + 1
    return {"pages": len(pages), "refinement_P0": p0, "refinement_P1": p1_, "refinement_P2": p2_,
            "P0_ids": p0_list, "zones_total": zones_cnt, "encoding_roles_total": roles_cnt,
            "b_unknowns_disposition_total": unk_cnt, "disposition_breakdown": disp}

R["summary"] = {
 "schema_distribution": {
  "p1": "版式载体封面图式（3D场景+绿两行大字,slide仅1对象）", "p2": "目录/章节导航图式（高亮行1）",
  "p3": "三面板并列现状图式（问题标签+上行箭头+橙双向曲线）", "p4": "三圆一心目标图式（S闪电带+五竖线+三能力面板+底座椭圆）",
  "p5": "目录/章节导航图式（高亮行2-6）", "p6": "四段+双谱系图式（双rightArrow谱系轴+三括号+四列体系）",
  "p7": "三区概念映射图式（黄双卡承载于/绿双panel/大肘形包络）", "p8": "树形来源图式（企业维度三分树18绑定线+四色卡）",
  "p9": "四panel联动图式（四关系词骑线+rot长弯轨+绿小线簇）", "p10": "论断+定义卡+2x2四卡图式（胶囊双系堆叠）",
  "p11": "banner+逻辑+核心定义表图式", "p12": "banner+02/03卡+示例表图式", "p13": "全链路枢纽图式（三区+双目录列+括号归并+uturn闭环）",
  "p14": "三栏分层定义+双示例链图式（3D色条表头+竖箭头+橙终段）", "p15": "目录/章节导航图式（高亮行7-9）",
  "p16": "四阶段流程图式（3D箭头条+跨列回线+反馈边）", "p17": "全形状映射图式（0cxn,6upArrow+双brace+五级梯）",
  "p18": "方法带+原则+示例树图式（浓绿00B900顶带）", "p19": "双法带+双列五扇出图式（十绑定箭头两族端型）",
  "p20": "执行流合流图式（三步竖链+三汇流+加号+标准化竖卡）", "p21": "五泳道蛇形图式（8任务框折返+三横幅）",
  "p22": "目录/章节导航图式（高亮行10）", "p23": "时间轴甘特图式（homePlate带+菱形旗+红旗里程碑）",
  "p24": "表格+双卡图式（12x6跟进表+上周/本周）", "p25": "版式载体空白结束图式（0对象）"
 },
 "wps_high_risk_objects": {
  "note": "rot/flip/3D/custGeom/svg双资产——D阶段四属性对账清单(rot/flip/绑定/箭头端)",
  "rot_flip_cxn": {
   "p7": ["214(rot5400000 fV)", "217(rot10800000 fV)", "238(rot16200000 fH fV)", "239(rot10800000)"],
   "p9": ["128(rot5400000 fH fV 长弯轨)"], "p13": ["2(rot10800000 fV 大弧)", "247(rot5400000 fV)", "248(rot5400000)", "342(rot10800000 fV)", "386(rot5400000)"],
   "p16": ["197(rot16200000 fH 长回线)", "208(rot10800000 fV)", "212(rot10800000)", "14(rot16200000 fV)"],
   "p21": ["105(fV bent3)", "106(fH)", "54(fV)", "103(fH)"], "p23": ["31(fH fV)", "2(fH fV)"],
   "p14": ["166(fH)"], "p8": ["12条fV树线(86/90/91/98/103/104/109/110/111/112/113/116)"],
   "p9_fV_small": ["88/91/122/123/124/126/131/132"]
  },
  "rot_shapes": {"p3": ["100/101(upArrow rot5400000)"], "p6": ["1361/1366/1371(custGeom括号 rot5400000 fH)"],
   "p13": ["189(fH)/190(fH fV) uturn", "131/127(leftBrace rot16200000)"], "p17": ["95/103/139/62/73(upArrow rot5400000)×5", "60/61(leftBrace rot10800000)"], "p18": ["90(leftBrace rot5400000)"]},
  "three_d": ["p4:ellipse60", "p14:80/82/83表头色条", "p16:168/169/170/171阶段条", "p17:10核心思路胶囊", "p20:38标准化竖卡", "p21:9/170/171横幅", "p24:375/376上周本周标签"],
  "custGeom_dense": ["p4(闪电247fH/279+波形130+白图形簇272-277+小图标12枚)", "p6(括号×3)", "p10(胶囊三件套×5簇)", "p13(大弧2+小箭头180/181)", "p16(图标176)", "p23(菱形旗×6)"],
  "svg_dual_asset": ["p20:pic37加号+pic49产出(svgBlip+PNG,LO只出位图)"],
  "z_order_sensitive": ["p10双胶囊系(34系底/5系顶)", "p13治理域108-112(z6-10)被113(z11)遮盖", "p6 id10(z3)/id5(z53)"]
 },
 "binding_ground_truth_note": "绑定账本以源2_锁定.pptx XML为地面真值（126cxn: 双端80/单端11/悬空35——A_源2_facts口径）；主控复刻稿已跑绑定回填补丁(147/147对齐,协调方通报)——本轮C审校不预判渲染,D阶段按四属性(rote/flip/绑定/箭头端)逐条对账",
 "computed": _stats()
}

out = os.path.join(W, "analysis", "C_源2_visual_review.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print("written:", out)
c = R["summary"]["computed"]
print(f"pages={c['pages']} P0={c['refinement_P0']} P1={c['refinement_P1']} P2={c['refinement_P2']}")
print("zones:", c["zones_total"], "roles:", c["encoding_roles_total"])
print("unknowns:", c["b_unknowns_disposition_total"], c["disposition_breakdown"])
