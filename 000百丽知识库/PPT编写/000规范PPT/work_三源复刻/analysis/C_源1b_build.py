# -*- coding: utf-8 -*-
"""C 视觉设计与批评 — 源1b（p19-p36）复刻审校（完整独立版 v1.2）
先例: analysis/C_源1a_build.py（v1.1 字段范本）；本批新增每页 replica_verification（v1.2）
取代: 早期分片拼装版（C1b_frag_* + C1b_batch_hook 钩子）——本文件为完整独立交付，全部事实本轮重新核验
纪律: 只记录实测(XML色值/几何/绑定) + 实际阅图(像素级带状diff/裁剪取样)；不捏造审美分数；合同问题退回不偷修
核验基准: build/源1_复刻对照稿.pptx（2026-10-18 03:19稿, 72页交错: 页位2N-1=源pN / 2N=刻pN）
         + renders/源1全_主控复验/_png/pg-01..72.png（03:31冻结渲染）+ 指标.json
"""
import json

W = "/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻"

R = {
 "report_type": "C_visual_review_v1.2",
 "role": "C:视觉设计与批评（ZhangBaili_PPT 四代理·三源复刻轮·Kimi协议）",
 "mode": "复刻·复原模式：设计判断服务于忠实还原+可读性核验，保留源稿方向/绑定/角色，不做重设计；本批含复刻页核验(replica_verification)",
 "inputs": {
  "contract": [f"contract/源1_page_plan_p{i}.json" for i in range(19, 37)],
  "facts": "analysis/A_源1_facts.json",
  "semantics": "analysis/B_源1b_relations.json",
  "renders_src": [f"renders/源1_p{i:02d}-{i:02d}.png" for i in range(19, 37)],
  "renders_replica": "renders/源1全_主控复验/p19_并排.png … p36_并排.png（上=源基线/下=复刻页）+ _png/pg-01..72（像素对账用）",
  "diff_metrics": "renders/源1全_主控复验/指标.json（p33=3.81/p27=3.73/p34=2.28/p35=1.06/p25=0.90…）",
  "replica_deck": "build/源1_复刻对照稿.pptx（03:19稿, XML对账用）",
  "design_tokens": "/workspace/.claude/skills/ZhangBaili_PPT/references/belle_design_system_v3.md"
 },
 "color_discipline": ("全部色值为XML实测（srgbClr直值/schemeClr+变换解析终值，A_源1_facts记录，本轮抽样复核id28/267/40等）；渲染图仅用于形态/明暗/走线核验。"
   "主题链: p19-p26/p28-p32/p34-p36=slideLayout17→slideMaster2→theme2(accent1 D3F0CE/accent2 00B900/accent3 6AC464/accent4 181818/accent5 CC7136/accent6 FFB200)；"
   "p27=layout14→master2→theme2；p33=layout31→master3→theme3(同theme2唯accent4=121212)。颜色语义不跨页（p28黄BF8500系=示例组合线、p34绿00A84C=源头线/蓝173E96=数仓线/深252C3C=结构线，均为各页页面事实，不当全局语义）"),
 "pages": {},
}

# ============ p19 六步示例2/6 逆向盘点（9系统分组网格） ============
R["pages"]["p19"] = {
 "schema_check": {
  "adopted": "六步示例页图式：标题15'业务对象L3设计示例（2/6）'+说明条18/19(F1F5F8底)+示例副题20(绿下划线)+六步导航22-27交错布局(步1/22上y142.8、步2/23下y163.1绿色46AB34高亮、步3-6/24-27居中一排y154.1)+主体容器21(F1F5F8,58.1,134.9,872.5x383.2)内左右双区：左=近透明浅绿大容器28(accent2{lumMod20%;lumOff80%;alpha7%}≈BEFFBE@7%,ln 00B900,67.0,190.6,625.3x319.4)承载9个白底系统分组(ln accent1,D3F0CE系)分三行(上排4:248/240/231/226@y221.2+中排3:208/195/29@y324.7+底排2:32/36@y448.5)+分组总题256'电商-系统模块'(316.5,196.0)+右=白容器257(ln F5E7DC,697.6,190.6,221.3x319.4)内橙胶囊261(accent6=FFB200)+FFF0CC说明框262/264(内文263/265)",
  "rejected": [
   "把9个系统分组画成线性流程或加箭头：A确证0 cxnSp(87对象全平铺sp)，分组是同一盘点的并列范围实例(B misread)",
   "统一nav23'补充业务信息'与说明条19'识别业务信息'双措辞：must_preserve禁改",
   "给263'正向→逆向'/265'识别合并'补造cxnSp或箭头形状：关系仅由文字明示",
   "把容器28画成不透明浅绿实心：源为accent2@alpha7%透明叠加(XML复核：<a:alpha val=\"7000\"/>)，实心化将改变页面明度层",
   "把9组读成4+4+2行：实测中排仅3组(208/195/29)，底排2组(32/36)——上4中3底2"
  ],
  "reason": "合同primary_relation=converges(逆向盘点识别的业务信息汇入正向梳理)；87对象全为平铺sp(0组/0图片/0表格/0cxnSp, counts确证)；渲染目检9组三行网格+右列橙胶囊双黄框在位；全部关系由文字+空间承载"
 },
 "visual_reading": {
  "focus": "左浅绿容器28内9个系统分组网格(占主体宽约70%)——第二步'逆向盘点源系统'的范围实例主体；nav步2绿色高亮(23)为当前步状态锚",
  "start": "标题(44.2,16.2)→说明条19(y60.9)→示例副题20(y99.1)→nav(步2绿,交错)→分组总题256'电商-系统模块'(316.5,196.0)→9分组自左上248按行扫描至底排32/36→右列橙胶囊261→黄框262→黄框264",
  "zones": "标题带(y16-48)/说明条带(y52-90)/副题(y99-126)/nav交错带(y142-180)/主体容器21(y135-518)：左绿容器28(67-692,y191-510)含上排4组(y221-319)+中排3组(y325-444)+底排2组(y448-500)；右白列257(698-919,y191-510)",
  "channels": "无连接线(0 cxnSp)；阅读通道=分组网格行列扫描(上4+中3+底2)+右列纵向261→262→264；nav交错布局(步1上/步2下)自身构成时序暗示",
  "feedback_vs_forward": "263'在正向梳理核心业务流程后，通过逆向的系统功能及表盘点'=先后；265'识别对应的业务信息并于正向梳理进行合并'=逆向汇入正向(反馈汇合)——均为纯文字承载，无图形回馈/前进通道"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "标题区(15)", "x": 44.22, "y": 16.16, "w": 773.75, "h": 32.35},
  {"name": "说明条(18/19)", "x": 58.1, "y": 52.55, "w": 872.5, "h": 37.53},
  {"name": "示例副题(20)", "x": 316.5, "y": 99.1, "w": 336.1, "h": 26.7},
  {"name": "六步导航交错带(22-27)", "x": 67.7, "y": 142.8, "w": 851.2, "h": 37.6},
  {"name": "主体容器(21)", "x": 58.1, "y": 134.87, "w": 872.48, "h": 383.23},
  {"name": "左透明浅绿容器(28)", "x": 66.98, "y": 190.64, "w": 625.27, "h": 319.36},
  {"name": "上排4分组(248/240/231/226)", "x": 77.3, "y": 221.2, "w": 607.3, "h": 98.0},
  {"name": "中排3分组(208/195/29)", "x": 77.4, "y": 324.7, "w": 607.2, "h": 119.4},
  {"name": "底排2分组(32/36)", "x": 77.8, "y": 448.5, "w": 453.0, "h": 51.8},
  {"name": "右白容器(257)", "x": 697.63, "y": 190.64, "w": 221.29, "h": 319.36},
  {"name": "橙胶囊(261)", "x": 699.2, "y": 190.6, "w": 224.3, "h": 21.2}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符(layout17 title)", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象L3设计示例（2/6）", "effect": "无", "non_color_backup": "系列页码2/6+字号(继承sz1800 b1)"},
  {"role": "六步导航条(22-27)", "position": "(67.7,142.8/163.1/154.1x4,266.4/172.7/135.7/144.6/146.8x17.3)", "container": "顶部", "shape": "custGeom胶囊×6", "connect": "p19E01导航索引(步2=本页)", "color_rgb": "D9D9D9+BFBFBF边×5；步2/23=46AB34填充+46AB34边(高亮)", "text": "1.正向梳理流程识别业务信息/2.逆向盘点源系统补充业务信息/3-6", "effect": "无", "non_color_backup": "交错上下位+绿色高亮态(强)"},
  {"role": "左透明浅绿容器(28)", "position": "(66.98,190.64,625.27x319.36)", "container": "主体", "shape": "roundRect", "connect": "9分组总托", "color_rgb": "accent2{lumMod20%+lumOff80%+alpha7%}(≈BEFFBE@7%透明)+00B900边w6350", "text": "无", "effect": "无", "non_color_backup": "近透明浅绿大底(独占明度层)"},
  {"role": "9系统分组(248/240/231/226/208/195/29/32/36)", "position": "三行4+3+2(见zones)", "container": "28内", "shape": "rect白底", "connect": "p19E04范围实例", "color_rgb": "FFFFFF+accent1系边", "text": "商品数字化/大拇指（商品数据）/运营平台/选品中心/订单系统/客服系统/分销管理系统/百胜Adaptor（中小渠道对接）/对接平台（大平台对接）+组内模块字段词条", "effect": "无", "non_color_backup": "网格位次+组头字(强)"},
  {"role": "分组总题(256)", "position": "(316.5,196.0,128.3x24.2)", "container": "28顶部", "shape": "文本框", "connect": "范围标题", "color_rgb": "tx1", "text": "电商-系统模块", "effect": "无", "non_color_backup": "总题位"},
  {"role": "右白容器(257)", "position": "(697.63,190.64,221.29x319.36)", "container": "主体", "shape": "roundRect", "connect": "右列总托", "color_rgb": "FFFFFF+ln F5E3D7 w12700", "text": "无", "effect": "无", "non_color_backup": "右列独立容器"},
  {"role": "橙胶囊(261)", "position": "(699.2,190.6,224.3x21.2)", "container": "257顶", "shape": "roundRect", "connect": "范围声明", "color_rgb": "accent6(FFB200)填充", "text": "以电商业务使用的核心业务系统功能盘点为例", "effect": "无", "non_color_backup": "橙底独占(强)"},
  {"role": "双黄说明框(262/264+263/265)", "position": "(704.5,222.7,208.6x83.3 / 704.5,316.9,208.7x119.0)", "container": "257内", "shape": "roundRect+文本", "connect": "p19E02先后/p19E03转化(纯文字)", "color_rgb": "FFF0CC(accent6@20%)+FFB200边", "text": "在正向梳理核心业务流程后，通过逆向的系统功能及表盘点…/在系统盘点中，识别对应的业务信息并于正向梳理进行合并（拍摄规则/库存策略/销售差异调整单）", "effect": "无", "non_color_backup": "双框纵列+措辞"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn(全页87 sp平铺)——零绑定工作；关系全由文字+空间承载，复刻禁新增任何线",
  "d_edges": "p19E02/E03按263/265文字明示；E01导航索引按nav高亮——均不画线",
  "groups": "0组容器(A counts确证)；9分组+词条全部独立sp按坐标直排",
  "unbound_lines": "无",
  "special_objects": "nav custGeom×6(交错三行y142.8/163.1/154.1,步2绿色态勿统一)；容器28的alpha7%透明填充必须原样(透明度丢失即整页明度变化)；custGeom共6个"
 },
 "refinement": [
  {"id": "R19-1", "severity": "P0", "location": "9组系统分组名+组内词条", "issue": "分组名含两处括注(百胜Adaptor（中小渠道对接）/对接平台（大平台对接）)与全部模块/字段词条是第二步盘点的业务事实主体", "fix_for_replica": "逐字复刻；复验9组名齐全序不变", "status": "open"},
  {"id": "R19-2", "severity": "P0", "location": "nav交错布局+步2高亮", "issue": "六步导航是系列页(p18-p23)的连续状态锚，高亮位置错页即破坏系列导航", "fix_for_replica": "22/23上下交错+24-27中排原样；步2=46AB34绿", "status": "open"},
  {"id": "R19-3", "severity": "P0", "location": "双措辞(补充/识别)", "issue": "nav用'补充业务信息'、说明条用'识别业务信息'——统一即篡改原文(B must_preserve)", "fix_for_replica": "两处各按原文", "status": "open"},
  {"id": "R19-4", "severity": "P1", "location": "容器28透明度", "issue": "alpha7%近透明浅绿是页面明度层次的关键，实心化会让9分组沉入重绿底", "fix_for_replica": "solidFill带alpha原样回填；渲染对照明度", "status": "open"},
  {"id": "R19-5", "severity": "P1", "location": "零线纪律(合同U1)", "issue": "0 cxnSp确证，复刻者习惯性给'正向→逆向→合并'补箭头", "fix_for_replica": "全页零箭头零连接线", "status": "open"},
  {"id": "R19-6", "severity": "P2", "location": "词条跨系统重复(U2)", "issue": "订单系统与客服系统内同名词条(退款/工单/质检模块)重复出现", "fix_for_replica": "按源两处并存；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 分组与表清单逐系统对应缺边", "disposition": "保持原样", "action": "不补造confirmed箭头；空间分区原样"},
  {"u": "U2 同名词条跨系统重复", "disposition": "图外标注", "action": "两处并存留痕， 作者澄清"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.44,
  "checks": "像素带状diff仅标题带y22-40pt(占位符→txBox降级所致, 见batch_findings)；9分组网格/右列橙胶囊/双黄框/透明容器明度渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "系统性占位符降级(粗体丢失)", "fix": "保<p:ph>或内联继承样式"}]
 }
}

# ============ p20 六步示例3/6 整理候选（三栏行对齐） ============
R["pages"]["p20"] = {
 "schema_check": {
  "adopted": "三栏行对齐图式：标题17(3/6)+说明条128/129+归属原则区132/130(132为F1F5F8外框,130为noFill文本框载三类归属原则)+nav135-140(步3/137绿色46AB34)+示例区133(F1F5F8)内三白栏268(业务信息清单)/269(整合、合并处理)/270(候选业务对象)各含子框与词条+中栏三个custGeom绿箭头块175/177/259(D3F0CE)+判据框224(noFill)+四条判据227/232/249/258+右栏三结果词条260/266/267(267=accent1@alpha70%浅色=跨域转交)",
  "rejected": [
   "把绿箭头块175/177/259当连接器升格cxnSp：它们是行内动作标签(B misread)",
   "给三栏间补箭头：0 cxnSp确证，行对齐+栏标题即全部流向(U1)",
   "把右栏结算公司(浅色)改深色或当'已归本领域候选'：accent1@alpha70%=转其他业务领域出口",
   "合并判据四条或与p15开展方法页的合并判据混同复制——两页不同示例/方法页",
   "把归属原则三类合并省略任一类"
  ],
  "reason": "合同primary_relation=converges；43对象全sp(0cxn/0组/0表)；三栏标题+行对齐(175→260/177→266/259→267)承载全部流向；267填充XML复核=accent1+alpha70%"
 },
 "visual_reading": {
  "focus": "中栏三个绿箭头块175/177/259(y327/376/479)——动作标签纵列是'整理'过程视觉锚；右栏260/266/267为结果列",
  "start": "标题→说明条129(第三步动作)→归属原则130(三类)→nav(步3绿)→示例134→左栏146→中栏144→右栏145",
  "zones": "说明条带(y52-90)/归属原则区(y94-217)/nav带(y258-297)/示例区133(y250-526)：左栏268(64.1,307.9,278.3x208.2)/中栏269(349.7,307.9,330.8x208.2)/右栏270(687.1,307.9,231.8x208.2)/判据框224(中栏下部)",
  "channels": "无连接线；通道=三栏横排+行对齐(y335:175→260 / y385:177→266 / y488:259→267)；nav交错带(135上/136下/137绿/138-140中排)",
  "feedback_vs_forward": "左→中→右单向(栏序)；259'转其他业务领域'→267浅色=分流出口(否路)；无图形回环"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "说明条(128/129)", "x": 58.1, "y": 52.55, "w": 872.5, "h": 37.53},
  {"name": "归属原则区(132/130)", "x": 58.1, "y": 94.0, "w": 872.5, "h": 123.4},
  {"name": "nav交错带(135-140)", "x": 67.7, "y": 258.7, "w": 851.2, "h": 37.6},
  {"name": "示例容器(133)", "x": 58.05, "y": 250.15, "w": 872.5, "h": 276.35},
  {"name": "左栏(268)", "x": 64.1, "y": 307.85, "w": 278.3, "h": 208.15},
  {"name": "中栏(269)", "x": 349.73, "y": 307.85, "w": 330.8, "h": 208.15},
  {"name": "右栏(270)", "x": 687.1, "y": 307.85, "w": 231.83, "h": 208.15},
  {"name": "绿箭头块列(175/177/259)", "x": 362.09, "y": 327.23, "w": 309.0, "h": 188.9},
  {"name": "判据框(224)", "x": 349.7, "y": 425.0, "w": 330.8, "h": 91.0}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象L3设计示例（3/6）", "effect": "无", "non_color_backup": "系列页码3/6"},
  {"role": "归属原则区(132+130)", "position": "(58.1,94.0,872.5x123.4)", "container": "上部", "shape": "roundRect+noFill文本", "connect": "p20E06注解", "color_rgb": "132=F1F5F8+E8E8E8边；130=noFill", "text": "业务对象归属原则：主数据类(多源产生可切割…/单一源头…)/事务数据类(销售订单拆为门店订单/线上订单)/参考数据类(一般不作为业务对象管理)", "effect": "无", "non_color_backup": "三类分段文字(强)"},
  {"role": "nav(135-140)", "position": "(67.7,258.7-296.1交错)", "container": "中部", "shape": "custGeom×6", "connect": "p20E07导航(步3=本页)", "color_rgb": "137=46AB34绿高亮,余D9D9D9", "text": "1-6步(步3.整理候选业务对象)", "effect": "无", "non_color_backup": "步3高亮态"},
  {"role": "三白栏(268/269/270)", "position": "(64.1/349.7/687.1,307.9,278.3/330.8/231.8x208.2)", "container": "示例区", "shape": "roundRect白", "connect": "p20E01三栏流向", "color_rgb": "FFFFFF", "text": "栏头141业务信息清单/144整合、合并处理/145候选业务对象+子框146-154等", "effect": "无", "non_color_backup": "三栏并置+栏头(强)"},
  {"role": "绿箭头动作块(175/177/259)", "position": "(362.09,327.2/375.9/479.3,309.0x36.85)", "container": "中栏", "shape": "custGeom箭头块", "connect": "p20E02/E03/E04行内动作标签", "color_rgb": "D3F0CE(accent1)", "text": "合并不同状态/阶段/抽象整合业务对象/转其他业务领域", "effect": "无", "non_color_backup": "箭头块形态+行位(非cxn)"},
  {"role": "判据框+四条(224+225/227/232/249/258)", "position": "中栏下部(y425-516)", "container": "中栏", "shape": "roundRect noFill+文本", "connect": "p20E05判据支持", "color_rgb": "224=noFill", "text": "分析两个业务元素是否可以抽象合并+类似业务目的/业务行为/生命周期和状态变化/与其他业务对象关联关系", "effect": "无", "non_color_backup": "框位贴抽象整合下方"},
  {"role": "结果词条(260/266/267)", "position": "右栏(y335/385/488)", "container": "右栏", "shape": "rect", "connect": "p20E02-E04终点", "color_rgb": "260/266=白底按源；267=accent1@alpha70%(浅色,XML复核)", "text": "快递单/营销活动计划/结算公司", "effect": "无", "non_color_backup": "行对齐+267浅色态(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——禁补任何线；流向=栏标题+行对齐",
  "d_edges": "E01-E04按行对齐(D)；E05判据按框位；E06/E07按文字——均不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "custGeom共9个(nav×6+绿箭头块×3)；267的alpha70%填充原样(浅色出口态勿改实色)"
 },
 "refinement": [
  {"id": "R20-1", "severity": "P0", "location": "三栏行对齐结构", "issue": "175→260/177→266/259→267三行对齐是全页唯一流向载体，错行即错配合并关系", "fix_for_replica": "三行y对齐逐条复原；复验右栏词条与动作标签同行", "status": "open"},
  {"id": "R20-2", "severity": "P0", "location": "归属原则三类+判据四条", "issue": "主数据/事务/参考三类与判据四条是第三步的方法论主体，含'销售订单拆为门店订单/线上订单'原词", "fix_for_replica": "逐字复刻不合并不删类", "status": "open"},
  {"id": "R20-3", "severity": "P0", "location": "结算公司浅色态", "issue": "accent1@alpha70%浅色=跨域转交出口编码，改色即改语义", "fix_for_replica": "透明度填充原样；勿改深色", "status": "open"},
  {"id": "R20-4", "severity": "P1", "location": "绿箭头块属性", "issue": "175/177/259为custGeom sp非cxnSp，转成连接器即改变载体性质", "fix_for_replica": "custGeom原样复原", "status": "open"},
  {"id": "R20-5", "severity": "P1", "location": "判据归属两读(合同U2)", "issue": "判据四条位置贴抽象整合177下方，但'合并'语义亦适用175", "fix_for_replica": "框位原样；澄清清单", "status": "open"},
  {"id": "R20-6", "severity": "P2", "location": "结算公司同名两处(U3)", "issue": "左栏154与右栏267同名'结算公司'", "fix_for_replica": "两处并存；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 三栏间无cxn", "disposition": "保持原样", "action": "行对齐承载，不补线"},
  {"u": "U2 判据适用动作", "disposition": "图外标注", "action": "两读入清单"},
  {"u": "U3 结算公司同名", "disposition": "图外标注", "action": "入/出两读留痕"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.41,
  "checks": "像素带状diff仅标题带；三栏/绿箭头块/判据框/267浅色渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p21 六步示例4/6 验证业务对象（表格+双chevron） ============
R["pages"]["p21"] = {
 "schema_check": {
  "adopted": "表格判定+面板图式：标题6(4/6)+说明条8/9+命名建议10/11+nav13-18(步4/16绿色)+示例容器7(F1F5F8)内左=候选业务对象判定表19(graphicFrame 11列x5行,67.7,276.7,660.2x206.9)+右=白面板44(754.8,276.4,164.1x206.9)载完整性集成性合理性验证47+说明39+两chevron45/46(custGeom,727.9,331.8/420.2,25.3x15.4,渲染绿系)+底部双下划线custGeom40/41(accent2填充的开放路径带,290.3,486.5,365.9x10.0 / 753.2,486.5,153.1x10.0)+双标签20/42",
  "rejected": [
   "把五项识别原则判定与完整性集成性合理性验证合并成一个校验列表：9文字明示'判断通过后'串行两道",
   "把底部标签42'2.完整性、集成性验证'补全'合理性'：原文缺项，改字即改原文(U2)",
   "把chevron45/46升格为cxnSp绑定：FREEFORM箭头形状非连接器(U1)",
   "把表中工单行'客户服务工单'当作与'工单'不同的新对象：是加前缀词后的命名(E03)",
   "把判定表转画为形状网格：graphicFrame表格是源载体，深拷贝保真(先例已修)"
  ],
  "reason": "合同primary_relation=converges；22sp+1graphicFrame+0cxn；chevron几何指向右(y331.8/y420.2位于表右缘与面板之间)佐证E01串行；表格克隆缺陷曾为本页高危(先验82.31%级)，本轮已修复验证"
 },
 "visual_reading": {
  "focus": "左侧11列判定表19——全页最大信息块；右白面板44与其并列构成'判定→验证'两道",
  "start": "标题→说明条9(第四步动作+冲突处理)→命名建议11→nav(步4绿)→示例12→判定表19(列头→5行判Y)→chevron→面板47→底部双标签",
  "zones": "说明条带(y54-107)/命名建议带(y114-166)/nav带(y222-260)/示例容器7(y205-507)：表19(67.7,276.7-483.6)+面板44(754.8,276.4-483.2)+chevron带(x727.9-753.2)/底部下划线带(y486.5-496.5)",
  "channels": "无cxn；通道=表→chevron→面板横向推进(两道串行的唯一图形载体)；底部双下划线40/41分别圈定表与面板的归属标签20/42",
  "feedback_vs_forward": "前进=左表→右面板(chevron指向)；无回环；'冲突时与领域业务负责部门确认'为条件分支(纯文字E02)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "说明条(8/9)", "x": 58.1, "y": 54.35, "w": 872.5, "h": 53.1},
  {"name": "命名建议(10/11)", "x": 58.1, "y": 114.15, "w": 872.5, "h": 51.7},
  {"name": "nav交错带(13-18)", "x": 67.7, "y": 222.0, "w": 851.2, "h": 37.6},
  {"name": "示例容器(7)", "x": 56.76, "y": 205.22, "w": 872.48, "h": 301.38},
  {"name": "判定表(19)", "x": 67.7, "y": 276.65, "w": 660.15, "h": 206.87},
  {"name": "右面板(44)", "x": 754.79, "y": 276.35, "w": 164.14, "h": 206.87},
  {"name": "chevron带(45/46)", "x": 727.85, "y": 331.83, "w": 25.33, "h": 103.75},
  {"name": "底部下划线带(40/41)", "x": 290.34, "y": 486.5, "w": 615.9, "h": 9.98}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象L3设计示例（4/6）", "effect": "无", "non_color_backup": "系列页码4/6"},
  {"role": "说明条(8/9)", "position": "(58.1,54.35,872.5x53.1)", "container": "顶部", "shape": "roundRect+文本", "connect": "E01/E02条件", "color_rgb": "F1F5F8+E8E8E8边", "text": "第四步…如果前四项基本原则和业务粒度合理性原则冲突时与领域业务负责部门确认并达成一致…进行完整性、集成性、合理性验证", "effect": "无", "non_color_backup": "说明条位"},
  {"role": "nav(13-18)", "position": "(67.7,222-260交错)", "container": "中部", "shape": "custGeom×6", "connect": "E04导航(步4=本页)", "color_rgb": "16=46AB34绿高亮", "text": "4.验证业务对象等六步", "effect": "无", "non_color_backup": "步4高亮态"},
  {"role": "判定表(19)", "position": "(67.7,276.65,660.15x206.87)", "container": "示例区", "shape": "graphicFrame表格(11列x6行含表头)", "connect": "E01判定本体/E05标签1", "color_rgb": "表内按源(白底+表头带)", "text": "五项识别原则11列头+5候选行(线上订单/工单→客户服务工单/分销商/质检单/退款单)判Y", "effect": "无", "non_color_backup": "表格行列结构(强)"},
  {"role": "右面板(44+47+39)", "position": "(754.79,276.35,164.14x206.87)", "container": "示例区", "shape": "roundRect白+文本", "connect": "E01终点/E06标签2", "color_rgb": "FFFFFF", "text": "完整性、集成性、合理性验证(三项全)", "effect": "无", "non_color_backup": "右面板独占位"},
  {"role": "双chevron(45/46)", "position": "(727.85,331.83/420.24,25.33x15.39)", "container": "表面板之间", "shape": "custGeom双箭头形", "connect": "E01先后(几何佐证,D)", "color_rgb": "spPr无直值(style继承,渲染绿系85,192,114/170,215,163实测)", "text": "无", "effect": "无", "non_color_backup": "右向双箭头形态(强)"},
  {"role": "底部双下划线(40/41)", "position": "(290.34/753.18,486.5,365.85/153.12x9.98)", "container": "底部", "shape": "custGeom开放路径带", "connect": "E05/E06标签圈定", "color_rgb": "accent2(00B900)填充", "text": "无", "effect": "无", "non_color_backup": "下划线宽度对应表/面板"},
  {"role": "双标签(20/42)", "position": "表/面板正下方", "container": "底部", "shape": "文本框", "connect": "E05/E06注解", "color_rgb": "tx1", "text": "1.业务对象五项识别原则/2.完整性、集成性验证(缺'合理性',原样)", "effect": "无", "non_color_backup": "编号+措辞差异(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——chevron是sp非cxn，保持sp形态(U1)",
  "d_edges": "E01表→面板按chevron几何+9文字；E02冲突条件按文字——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "graphicFrame表格19必须深拷贝保真(先例p21/29/30/32表格克隆已修复验证)；custGeom×10(nav6+chevron2+下划线2)全部禁prst替代；chevron样式继承(无直值)渲染绿色系已核"
 },
 "refinement": [
  {"id": "R21-1", "severity": "P0", "location": "判定表19", "issue": "11列长列名(含'*业务领域经营或管理不可或缺的人、事、物')与5行判Y是第四步主体；表格克隆曾出82.31%级缺陷", "fix_for_replica": "graphicFrame整体深拷贝；复验列头逐字+Y值行位", "status": "open"},
  {"id": "R21-2", "severity": "P0", "location": "两道串行结构", "issue": "表(五项原则)→面板(完整性集成性合理性)是'判断通过后'的两道校验，合并即丢E01", "fix_for_replica": "表/面板并列+双chevron在位；勿合并", "status": "open"},
  {"id": "R21-3", "severity": "P0", "location": "标签42缺'合理性'双措辞(U2)", "issue": "面板47三项全而标签42两项——补全即改原文", "fix_for_replica": "两处各按原文；澄清清单", "status": "open"},
  {"id": "R21-4", "severity": "P1", "location": "chevron性质(U1)", "issue": "FREEFORM双箭头非cxnSp，转连接器即改载体", "fix_for_replica": "custGeom原样+style继承", "status": "open"},
  {"id": "R21-5", "severity": "P1", "location": "custGeom下划线40/41", "issue": "开放路径手绘线，prst化或加粗即失真", "fix_for_replica": "custGeom路径整体搬运", "status": "open"},
  {"id": "R21-6", "severity": "P2", "location": "冲突条件句", "issue": "'前四项基本原则和业务粒度合理性原则冲突时'不得简化", "fix_for_replica": "全句逐字", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 chevron语义", "disposition": "保持原样", "action": "几何指向保留，不升格cxn"},
  {"u": "U2 标签42措辞", "disposition": "图外标注", "action": "原样保留双措辞，作者澄清"}
 ],
 "replica_verification": {
  "verdict": "通过(表格克隆修复确认)",
  "diff_pct": 0.41,
  "checks": "像素带状diff仅标题带；graphicFrame表格19在刻页渲染一致(曾82.31%级缺陷已消)；custGeom×10计数一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p22 六步示例5/6 确认业务对象（模板卡+关键数据项表） ============
R["pages"]["p22"] = {
 "schema_check": {
  "adopted": "模板卡图式：标题17(5/6)+说明条20/21+定义说明条52+nav24/43/48-51(步5/50绿色)+示例容器22(F1F5F8)内左侧业务对象定义模板四行卡(55/57/59/61白roundRect行+56/58/60/62字段名+63-66值)+中部关键数据项表67/69(graphicFrame,420.5,290.3,285.5x156.0)+右侧参考依据面板70(白,737.9,278.7,181.0x179.6)载72",
  "rejected": [
   "去掉字段名前*号：*是模板必填标记(B misread)",
   "把'作为建立逻辑模型的输入'读成'输出'——原文是输入(E04)",
   "给模板卡与关键数据项表补造绑定箭头：0 cxnSp确证(U1)",
   "合并/省略模板四行或关键数据项(含末行'……'省略号)",
   "把参考依据三类合并"
  ],
  "reason": "合同primary_relation=converges；27sp+1graphicFrame+0cxn；模板四行字段56/58/60/62逐字对应claim；表格克隆修复后一致"
 },
 "visual_reading": {
  "focus": "左侧模板四行卡(x77-389)与中部关键数据项表——'确认'动作的两个产出物并列",
  "start": "标题→说明条21→定义说明52→nav(步5绿)→示例23→模板四行自上而下→表69→右面板72",
  "zones": "说明条带(y52-100)/定义说明带(y220-265)/nav带(y160-198)/示例容器22(y140-515)：模板行带(y278-458)/表带(407.6,278.7-458.3)/右面板(737.9,278.7-458.3)",
  "channels": "无连接线；通道=模板行纵列+表列+右面板并列；参考依据72文字载输入(E03)与输出(E04)",
  "feedback_vs_forward": "参考依据(系统功能界面/表证单书/物理表)→模板填写→建立逻辑模型输入——单向链条纯文字承载"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "说明条(20/21)", "x": 56.75, "y": 52.55, "w": 872.5, "h": 47.25},
  {"name": "nav交错带(24/43/48-51)", "x": 67.7, "y": 160.8, "w": 851.2, "h": 37.6},
  {"name": "示例容器(22)", "x": 56.76, "y": 140.07, "w": 872.48, "h": 375.28},
  {"name": "模板四行卡带(55-66)", "x": 77.3, "y": 278.7, "w": 312.0, "h": 179.6},
  {"name": "关键数据项表(67/69)", "x": 407.6, "y": 278.66, "w": 311.69, "h": 179.63},
  {"name": "参考依据面板(70/72)", "x": 737.91, "y": 278.66, "w": 181.02, "h": 179.63}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象L3设计示例（5/6）", "effect": "无", "non_color_backup": "系列页码5/6"},
  {"role": "nav(24/43/48-51)", "position": "(67.7,160.8-198.2交错)", "container": "中部", "shape": "custGeom×6", "connect": "E05导航(步5=本页)", "color_rgb": "50=46AB34绿高亮", "text": "5.确认业务对象等六步", "effect": "无", "non_color_backup": "步5高亮态"},
  {"role": "模板四行卡(55-66)", "position": "(77.3,278.7起四行)", "container": "示例区左", "shape": "roundRect白行×4+字段/值文本", "connect": "E01模板结构", "color_rgb": "FFFFFF", "text": "*L1-数据域：零售/*L2-数据主题：电商运营—电商商品档案/*业务对象(CHN)：商品/*业务对象定义：包含标题颜色、尺码、条码等", "effect": "无", "non_color_backup": "*号+四行纵列(强)"},
  {"role": "关键数据项表(67/69)", "position": "(420.54,290.28,285.49x155.97)", "container": "示例区中", "shape": "graphicFrame表格", "connect": "E02关键数据项", "color_rgb": "表内按源", "text": "商品ID/商品名称/商品编码/年份/款色编码/……(末行省略号)", "effect": "无", "non_color_backup": "表格结构"},
  {"role": "参考依据面板(70+72)", "position": "(737.91,278.66,181.02x179.63)", "container": "示例区右", "shape": "roundRect白+文本", "connect": "E03输入/E04输出", "color_rgb": "FFFFFF", "text": "系统功能界面/收集的表、证、单、书资料/后台系统物理表→作为建立逻辑模型的输入", "effect": "无", "non_color_backup": "右面板位+三类列表"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——模板/表/面板零连线，并列即关系",
  "d_edges": "E01/E02按容器并列；E03/E04按72文字——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "graphicFrame表69深拷贝；custGeom×6(nav)；末行'……'省略号行原样(U2)"
 },
 "refinement": [
  {"id": "R22-1", "severity": "P0", "location": "模板四行*字段+值", "issue": "*L1-数据域等*号是必填标记，值句含'包含标题颜色、尺码、条码等'截断式列举", "fix_for_replica": "逐字复刻含*号；不补全列举", "status": "open"},
  {"id": "R22-2", "severity": "P0", "location": "关键数据项表", "issue": "表格是'确认'第二产出物，列项含末行省略号(U2)", "fix_for_replica": "graphicFrame深拷贝；省略号行保留", "status": "open"},
  {"id": "R22-3", "severity": "P1", "location": "'输入'用字", "issue": "'作为建立逻辑模型的输入'误写'输出'即反转用途", "fix_for_replica": "逐字", "status": "open"},
  {"id": "R22-4", "severity": "P2", "location": "参考依据三类", "issue": "三类依据并列", "fix_for_replica": "三类俱全", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 模板-表无连线", "disposition": "保持原样", "action": "空间并列，不补线"},
  {"u": "U2 关键数据项省略号", "disposition": "保持原样", "action": "省略号原样，不补列"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.42,
  "checks": "像素带状diff仅标题带；模板行/表69/右面板渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p23 六步示例6/6 业务对象认责（双线分责） ============
R["pages"]["p23"] = {
 "schema_check": {
  "adopted": "认责分派图式：标题25(6/6)+说明条31/32+元数据说明41+nav35-40(步6/40绿色46AB34)+示例容器33(F1F5F8)内左=业务对象定义卡(42/45/47/54四行roundRect+44/46/53/68字段+71/73/74/75值)+右=双白面板87(业务认责,478.1,304.0,425.2x81.5)/88(技术认责,478.1,390.9,425.2x72.8)+两条D3F0CE…实测46AB34浅绿直线cxn82(flipV)/84自*业务对象(CHN)行47右缘分出至77/78",
  "rejected": [
   "把两cxn起点改锚到整卡或*L2行：XML确证起点=shape 47(*业务对象(CHN)行)(B misread)",
   "把'待定'补成具体组织名：技术认责方担任组织原文未定",
   "把业务/技术认责方合并为单一'认责方'",
   "把两条线读成先后(先业务后技术)：同源47并行分出",
   "给职责列表补编号/箭头"
  ],
  "reason": "合同primary_relation=converges；2条cxnSp均双端绑定(82:47idx3→77idx1 / 84:47idx3→78idx1)——本批(源1b)仅有的真绑定页之一(与p28/p34并列)；A counts: 2cxnSp top-level"
 },
 "visual_reading": {
  "focus": "两条浅绿分派线82/84自卡片中部47行右缘(389-493)呈浅扇形分出至双面板——全页唯一关系图形",
  "start": "标题→说明条32(第六步+唯一数据所有者)→元数据41→nav(步6绿)→示例34→定义卡四行→cxn82/84→双面板→职责列表",
  "zones": "说明条带(y52-110)/元数据带(y215-263)/nav带(y159-198)/示例容器33(y149.1-513.2)：定义卡(x77-389,y304-464)/cxn通道(x389-493,y343-420)/双面板(x478-903,y304-464)",
  "channels": "cxn82(388.99,343.16,104.01x40.15,flipV)/84(388.99,383.31,104.01x37.0)——46AB34 w9525；面板内通道=角色77/78+组织79/80+职责85/89/86纵列",
  "feedback_vs_forward": "单源双分派(业务对象→业务认责方/技术认责方)——并行无先后无回环"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "说明条(31/32)", "x": 58.1, "y": 52.55, "w": 872.5, "h": 57.7},
  {"name": "nav交错带(35-40)", "x": 67.7, "y": 159.9, "w": 851.2, "h": 37.6},
  {"name": "示例容器(33)", "x": 56.75, "y": 149.1, "w": 872.5, "h": 364.05},
  {"name": "定义卡区(42-75)", "x": 77.3, "y": 304.0, "w": 311.7, "h": 159.7},
  {"name": "cxn分派通道(82/84)", "x": 388.99, "y": 343.16, "w": 104.01, "h": 77.15},
  {"name": "业务认责面板(87)", "x": 478.09, "y": 304.02, "w": 425.15, "h": 81.49},
  {"name": "技术认责面板(88)", "x": 478.09, "y": 390.86, "w": 425.15, "h": 72.83}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象L3设计示例（6/6）", "effect": "无", "non_color_backup": "系列页码6/6(系列终页)"},
  {"role": "nav(35-40)", "position": "(67.7,159.9-197.3交错)", "container": "中部", "shape": "custGeom×6", "connect": "E07导航(步6=本页)", "color_rgb": "40=46AB34绿高亮", "text": "6.业务对象认责等六步", "effect": "无", "non_color_backup": "步6高亮态"},
  {"role": "定义卡四行(42-75)", "position": "(77.3,304起,与p22同构)", "container": "示例区左", "shape": "roundRect行×4", "connect": "E01/E02起点侧", "color_rgb": "FFFFFF", "text": "*L1-数据域/*L2-数据主题/*业务对象(CHN)：商品/*业务对象定义四行", "effect": "无", "non_color_backup": "四行纵列"},
  {"role": "分派线(cxn82/84)", "position": "(388.99,343.16,104.01x40.15 fV / 388.99,383.31,104.01x37.0)", "container": "卡→面板", "shape": "straightConnector1", "connect": "E01(47→77)/E02(47→78)双端绑定", "color_rgb": "46AB34 w9525", "text": "无", "effect": "无", "non_color_backup": "双线浅扇形(强)"},
  {"role": "业务认责面板(87)", "position": "(478.09,304.02,425.15x81.49)", "container": "示例区右", "shape": "roundRect白+文本", "connect": "E01终点/E03/E05", "color_rgb": "FFFFFF", "text": "角色：业务认责方(电商中心)+职责5项(明确数据定义/制定数据标准/制定质量规则/划分安全定级/监控相关数据问题)", "effect": "无", "non_color_backup": "上面板位"},
  {"role": "技术认责面板(88)", "position": "(478.09,390.86,425.15x72.83)", "container": "示例区右", "shape": "roundRect白+文本", "connect": "E02终点/E04/E06", "color_rgb": "FFFFFF", "text": "角色：技术认责方(待定)+职责2项(为数据管理提供技术支持/推动数据架构、标准和规则等内容的落地)", "effect": "无", "non_color_backup": "下面板位+'待定'原文"}
 ],
 "rebuild_spec": {
  "bindings": "2条双端真绑定全保：82(47idx3→77idx1,fV)/84(47idx3→78idx1)；起点锚点=shape 47(*业务对象(CHN)行容器)——勿改锚",
  "d_edges": "E03-E06按面板内文字包含——不画线",
  "groups": "0组",
  "unbound_lines": "无(2/2均绑定)",
  "special_objects": "cxn82 flipV=1(WPS高危项, 丢flip即线上翘方向错)；custGeom×6(nav)"
 },
 "refinement": [
  {"id": "R23-1", "severity": "P0", "location": "cxn82/84起点锚点", "issue": "起点=47(*业务对象(CHN)行)而非整卡——改锚即改'认责对象=业务对象本身'语义(U1)", "fix_for_replica": "stCxn 47 idx3 原样；复验两线自47行右缘分出", "status": "open"},
  {"id": "R23-2", "severity": "P0", "location": "职责5+2项+'待定'", "issue": "业务5项/技术2项职责与'待定'是认责制度事实", "fix_for_replica": "逐字；'待定'勿补组织名", "status": "open"},
  {"id": "R23-3", "severity": "P1", "location": "cxn82 flipV", "issue": "flipV丢失使上分派线走向错向", "fix_for_replica": "原生flipV回填", "status": "open"},
  {"id": "R23-4", "severity": "P2", "location": "'且有一个唯一的数据所有者'句", "issue": "认责目标句", "fix_for_replica": "逐字", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 起点为何自CHN行出发", "disposition": "保持原样", "action": "锚点按XML；推测(认责对象=业务对象)留痕待作者澄清"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.43,
  "checks": "像素带状diff仅标题带；双分派线走向/双面板/定义卡渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p24 业务对象设计结果示例（图片主体页） ============
R["pages"]["p24"] = {
 "schema_check": {
  "adopted": "图片主体图式：标题3'业务对象设计结果示例'+单张大图8(pic/blipFill,67.7,65.6,857.4x430.4)+右上'示例'标签4(C00000红底+0D0D0D边,rot2344382≈3.92°)；图片内容为电商场景结构化结果(L2电商运营→商品/订单/客服/分销四组业务对象→唯一标识/关键数据项→支撑系统映射)",
  "rejected": [
   "把图片拆解重画为非图片结构(must_preserve要求整体保留)",
   "把'示例'标签当流程节点或去除",
   "凭可见名称补造未OCR部分：小字未完整辨读(U1)",
   "把图片内CANDIDATE分支结构升格CONFIRMED(PICTURE无cxnSp)"
  ],
  "reason": "合同primary_relation=converges；3对象极简页(标题+图+标签)；B edges全CANDIDATE_D(图片载体无XML证据)"
 },
 "visual_reading": {
  "focus": "大图8全幅(x67.7-925.1)——唯一主体",
  "start": "标题→'示例'标签(右上)→图内自L2电商运营顶部分组下扫→各对象挂标识/关键数据项→底部支撑系统",
  "zones": "标题带(y16-48)/大图(y65.6-496)/示例标签(843.5-964.4,y227.7-256.8)",
  "channels": "图片内部线型未辨(U2)；页面级通道=单图满幅",
  "feedback_vs_forward": "不适用(成果展示页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "大图(8)", "x": 67.7, "y": 65.61, "w": 857.4, "h": 430.38},
  {"name": "示例标签(4)", "x": 843.52, "y": 227.69, "w": 120.83, "h": 29.08}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "业务对象设计结果示例", "effect": "无", "non_color_backup": "字号"},
  {"role": "结果大图(8)", "position": "(67.7,65.61,857.4x430.38)", "container": "无", "shape": "pic(blipFill)", "connect": "E01-E03(图内CANDIDATE)", "color_rgb": "图片原色(无重着色,XML复核无duotone/srcRect)", "text": "(图内)电商运营→商品/订单/客服/分销→标识/关键数据项→支撑系统", "effect": "无", "non_color_backup": "单图满幅(强)"},
  {"role": "示例标签(4)", "position": "(843.52,227.69,120.83x29.08 rot2344382)", "container": "图右上", "shape": "rect", "connect": "图例标记", "color_rgb": "C00000+0D0D0D边w9525", "text": "示例", "effect": "无", "non_color_backup": "红底斜置(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn；图内关系不外化",
  "d_edges": "E01-E03全CANDIDATE_D——图外不补画任何'还原线'",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "pic8整体保留(media/image24.png, 源刻同名同字节)；标签4 rot2344382原生(WPS斜置高危小项)"
 },
 "refinement": [
  {"id": "R24-1", "severity": "P0", "location": "大图8整体性", "issue": "结果示例的信息主体在图片内，拆绘即引入未OCR内容的捏造风险", "fix_for_replica": "pic原位保留；不拆不重绘", "status": "open"},
  {"id": "R24-2", "severity": "P1", "location": "示例标签斜置", "issue": "rot2344382丢失即变水平标签，失去'示意图'警示形态", "fix_for_replica": "原生rot回填", "status": "open"},
  {"id": "R24-3", "severity": "P2", "location": "图内小字未OCR(U1-U4)", "issue": "完整定义/清单/线型未辨", "fix_for_replica": "按图保留；明细入澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 图片小字未OCR", "disposition": "保持原样", "action": "图片整体保留，不补造"},
  {"u": "U2 图内线型未辨", "disposition": "保持原样", "action": "不外化还原"},
  {"u": "U3 覆盖完整性", "disposition": "图外标注", "action": "澄清清单"},
  {"u": "U4 L1层是否在图内", "disposition": "图外标注", "action": "澄清清单"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.34,
  "checks": "像素带状diff仅标题带；image24.png源刻同media；标签斜置在位",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p25 L4/L5开展过程（四段面板+编号圈+模板带） ============
R["pages"]["p25"] = {
 "schema_check": {
  "adopted": "分段过程图式：标题3'L4逻辑实体 L5属性标准设计 开展过程及支撑模板'+右上输入①XX输出②小图标(75-79椭圆76/77绿边008B00)+四段阶梯五边形面板10-13(homePlate,BEFFBE+00B900边,rot16200000朝右,adj 4054/8122/8122/14924,自左上向右下阶梯:y158.3/190.9/137.4/161.9——注意3号面板12最高y137.4)+面板内六步小节15-20(一~六)+左侧竖排'过程动作-六步'标签14+各段动作盒(23/24/31/32/37/38/45/48/49,深绿46AB34系)+编号圈椭圆群(白底0D0D0D/BF8600/008B00边,19.6pt)+底部支撑模版带56(F1F5F8):模板1-6灰(59/63/67/70/61/65)+模板7-8黄(69/72)+产出标签73'过程稿'/74'最终产出'+黄色汇总底托57(FFF0CC)",
  "rejected": [
   "把四面板改成无方向矩形：五边形箭头形状是本页唯一流向编码(0 cxnSp)(B misread)",
   "把编号圈1-8当步骤序号：它们是支撑模板序数引用(U1)",
   "把模板1-6/7-8的过程稿/最终产出分组改画或换色",
   "合并两处'L5属性数据标准完善'(48/49)：分属五、标准定义与六、差异映射",
   "把'支撑模版'改写'支撑模板'：本页原字'模版'(与p26'模板'两页各守)"
  ],
  "reason": "合同primary_relation=converges；76sp全平铺(0cxn/0组)；homePlate方向+中文数字编号承载先后；灰/黄模板分组由样式+标签73/74明示(E12/E13 CONFIRMED_by_text)"
 },
 "visual_reading": {
  "focus": "四个BEFFBE五边形面板阶梯带(y137-385)——过程骨架；底部模板带(y407-520)为产出锚",
  "start": "标题→右上输入/输出小图标→四段阶段标题自左上向右下阶梯下移→左竖标签'过程动作-六步'→各面板六步小节+动作盒+编号圈→底部支撑模版带(灰1-6→黄7-8→标签73/74)",
  "zones": "标题带(y16-48)/右上图标带(803.5-910,y24.9-52.4)/面板阶梯带(x63.3-955.4,y137.4-385)/左竖标签14/动作盒群(y192-385)/模板带56(76.8,407.4,833.2x112.4)",
  "channels": "无cxn；通道=面板阶梯(形状方向+位次)+编号圈序数对应(1-8)+模板带灰/黄分组；六步vs四段映射由空间编码(段3含三四/段4含五六,U3)",
  "feedback_vs_forward": "前进=面板1→4(五边形右向)；产出分流=过程稿(1-6灰)vs最终产出(7-8黄)——并列非先后"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "右上输入输出图标(75-79)", "x": 803.51, "y": 24.9, "w": 106.4, "h": 27.6},
  {"name": "面板1(10)", "x": 63.34, "y": 158.31, "w": 250.54, "h": 223.6},
  {"name": "面板2(11)", "x": 259.04, "y": 190.92, "w": 252.17, "h": 156.75},
  {"name": "面板3(12)", "x": 458.19, "y": 137.36, "w": 269.13, "h": 246.92},
  {"name": "面板4(13)", "x": 676.56, "y": 161.88, "w": 278.82, "h": 188.18},
  {"name": "动作盒群+编号圈带", "x": 63.3, "y": 192.0, "w": 892.1, "h": 193.0},
  {"name": "支撑模版带(56)", "x": 76.82, "y": 407.42, "w": 833.24, "h": 112.43},
  {"name": "黄底托(57)", "x": 76.82, "y": 407.42, "w": 833.24, "h": 112.43}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "L4逻辑实体 L5属性标准设计 开展过程及支撑模板", "effect": "无", "non_color_backup": "字号"},
  {"role": "右上输入输出图标(75-79)", "position": "(803.5/890.6,32.9,19.6pt圆+78/79文本)", "container": "右上", "shape": "ellipse×2+文本", "connect": "U2图标语义", "color_rgb": "白底+008B00边", "text": "输入①XX/输出②(按源)", "effect": "无", "non_color_backup": "绿边双圆"},
  {"role": "四段面板(10-13)", "position": "(见zones,阶梯位)", "container": "主体", "shape": "homePlate(rot16200000右向)", "connect": "E06-E08阶段先后(形状语义D)", "color_rgb": "BEFFBE+00B900边w6350", "text": "识别核心数据范围/单系统盘点及规范化设计/跨系统整合及原则校验/核心数据标准补充及数据源定义", "effect": "无", "non_color_backup": "五边形方向+阶梯位次(强)"},
  {"role": "六步小节(15-20)", "position": "各面板内", "container": "面板", "shape": "文本框", "connect": "E01-E05先后(中文数字)", "color_rgb": "tx1", "text": "一、数据范围筛选…六、差异映射", "effect": "无", "non_color_backup": "一~六编号(强)"},
  {"role": "动作盒(23/24/31/32/37/38/45/48/49)", "position": "各段面板内/侧", "container": "段内", "shape": "roundRect", "connect": "E09-E11动作→模板(序数对应D)", "color_rgb": "46AB34(accent1实测D3F0CE系深绿按源)", "text": "核心系统清单识别/单系统核心表单判别及汇总/…/L5属性数据标准完善(48与49两处同文)", "effect": "无", "non_color_backup": "盒位+编号圈贴附"},
  {"role": "编号圈群(椭圆×26)", "position": "动作盒旁+模板卡旁(19.58pt直径)", "container": "散布", "shape": "ellipse", "connect": "模板序数引用(U1)", "color_rgb": "白底+0D0D0D边(多数)/BF8600边(47/50/51/52/55/68/71黄边组)/008B00边(41/76/77)", "text": "数字1-8", "effect": "无", "non_color_backup": "圈+数字(强)"},
  {"role": "支撑模版带(56+模板卡8张)", "position": "(76.82,407.42,833.24x112.43)", "container": "底部", "shape": "roundRect底托+模板卡", "connect": "E12过程稿范围/E13最终产出范围", "color_rgb": "57=FFF0CC+FFD166边；模板1-6灰系/7-8黄系", "text": "百丽系统清单/业务域-系统清单/单系统库表清单/单系统核心数据筛选汇总/L4逻辑实体合并/L5属性去重/L5属性总览及标准补充/物理表映射", "effect": "无", "non_color_backup": "灰/黄双色分组(强)"},
  {"role": "产出标签(73/74)", "position": "模板带两端", "container": "底部", "shape": "roundRect", "connect": "E12/E13标签", "color_rgb": "73灰系/74黄系", "text": "过程稿/最终产出", "effect": "无", "non_color_backup": "标签文字(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——全部关系由形状方向+编号+文字承载",
  "d_edges": "E06-E08按homePlate方向(D)；E09-E11按序数+几何(D)——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "homePlate×4 rot16200000+adj(4054/8122/8122/14924)原生复刻(adj已在本轮刻稿验证回填)；椭圆×26(三色边族)；阶梯y位次勿抹平(3号面板12最高y137.4)"
 },
 "refinement": [
  {"id": "R25-1", "severity": "P0", "location": "四面板homePlate方向编码", "issue": "矩形化或去rot即丢全页唯一流向语义", "fix_for_replica": "homePlate+rot16200000+adj逐项回填；复验四面板右向箭头形态", "status": "open"},
  {"id": "R25-2", "severity": "P0", "location": "六步小节+两处同文", "issue": "一~六编号承载先后；48/49'L5属性数据标准完善'两处并存分属五/六", "fix_for_replica": "逐字；两处都保留不合并", "status": "open"},
  {"id": "R25-3", "severity": "P0", "location": "模板1-6灰/7-8黄分组", "issue": "过程稿vs最终产出的分组是产出语义(73/74标签+双色)", "fix_for_replica": "八卡配色+双标签原样", "status": "open"},
  {"id": "R25-4", "severity": "P1", "location": "编号圈序数对应(U1)", "issue": "圈与动作/模板对应仅序数+几何('2'圈两处/'4'圈五处)", "fix_for_replica": "圈位原样；不补连线", "status": "open"},
  {"id": "R25-5", "severity": "P1", "location": "量化输入词", "issue": "'电商域-20个核心系统''订单系统-423张表 220+张有效表'是业务数据", "fix_for_replica": "逐字", "status": "open"},
  {"id": "R25-6", "severity": "P2", "location": "'支撑模版'用字", "issue": "本页'模版'vs p26'模板'", "fix_for_replica": "各按原字", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 编号圈对应", "disposition": "保持原样", "action": "序数+几何原样，澄清清单"},
  {"u": "U2 右上图标语义", "disposition": "图外标注", "action": "图标原样，语义澄清"},
  {"u": "U3 六步vs四段映射", "disposition": "保持原样", "action": "空间编码原样"}
 ],
 "replica_verification": {
  "verdict": "通过(homePlate adj修复确认)",
  "diff_pct": 0.90,
  "checks": "像素带状diff仅标题带y22-40；刻稿homePlate×4的adj(4054/8122/8122/14924)与源逐值一致(本轮XML对账slide49/50)；面板/编号圈/模板带渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p26 支撑模板展示（8截图阵列, 5emf+3png） ============
R["pages"]["p26"] = {
 "schema_check": {
  "adopted": "截图阵列图式：标题20'L4逻辑实体 L5属性标准 设计支撑模板'+八张模板截图两排四列(上排:4百丽系统清单244.5-442.6/5业务域—系统清单457.4-667.1/6单系统库表清单/7单系统核心数据筛选汇总681.8-943.8,y86.6-209.7；下排:8L4逻辑实体合并29.3-445.1/9L5属性去重459.9-946.3/19L5属性总览及标准补充24.7-445.1/10物理表映射457.4-941.3,y241.3-373.4与395.9-519.0)+每图配图题(11-18,图题在截图上方)",
  "rejected": [
   "把p26'模板'与p25'模版'统一用字：两页原字不同(B misread)",
   "给8张截图编造内容或OCR猜列名：仅记可辨列头(U1)",
   "把本页读成流程页：8张截图是并列模板展示，无先后",
   "调整图题与截图对位：就近原则原样(U2)"
  ],
  "reason": "合同primary_relation=converges；8pic+9sp；图题11-18与p25模板1-8名逐字同名校验(E09跨页CONFIRMED)；media源刻全同(image25/26/32.png+image27-31.emf)"
 },
 "visual_reading": {
  "focus": "八张截图阵列(2x4)——满版平铺无其他焦点",
  "start": "标题→上排四图题→四截图→下排四图题→四截图；与p25底部模板带同名对应",
  "zones": "上排图题带(y60-86)/上排截图带(y86.6-209.7)/下排图题带(y~370-396)/下排截图带(y395.9-519.0)",
  "channels": "无连接线；通道=2x4网格位次+图题对位",
  "feedback_vs_forward": "不适用(模板展示页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "上排截图(4-7)", "x": 244.49, "y": 86.61, "w": 699.3, "h": 123.04},
  {"name": "下排截图(8/9/19/10)", "x": 24.71, "y": 241.28, "w": 921.6, "h": 132.3},
  {"name": "下排第二带(19/10)", "x": 24.71, "y": 395.95, "w": 921.6, "h": 123.04}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "L4逻辑实体 L5属性标准 设计支撑模板", "effect": "无", "non_color_backup": "字号"},
  {"role": "八图题(11-18)", "position": "各截图上方", "container": "网格", "shape": "文本框", "connect": "E01-E08注解(就近对位)", "color_rgb": "tx1", "text": "百丽系统清单/业务域—系统清单/单系统库表清单/单系统核心数据筛选汇总/L4逻辑实体合并/L5属性去重/L5属性总览及标准补充/物理表映射", "effect": "无", "non_color_backup": "图题位(强)"},
  {"role": "八截图(4-10/19)", "position": "(见zones,2x4阵列)", "container": "网格", "shape": "pic(blipFill)×8", "connect": "E09跨页映射p25模板1-8", "color_rgb": "图片原色(无重着色)", "text": "(图内列头:系统编号/系统名称/数据库名/表名等可辨部分)", "effect": "无", "non_color_backup": "阵列位次(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn",
  "d_edges": "E01-E08图题-截图注解(就近)；E09跨页同名校验——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "emf×5(image27-31)+png×3(image25/26/32)——[Content_Types]已注册emf(本轮复核)；emf矢量保真依赖content-type+原media字节，禁转位图"
 },
 "refinement": [
  {"id": "R26-1", "severity": "P0", "location": "8图题逐字+跨页对应", "issue": "图题与p25模板1-8同名锚定跨页语义；'模板/模版'两页各守原字", "fix_for_replica": "逐字；与p25并排校验同名", "status": "open"},
  {"id": "R26-2", "severity": "P0", "location": "8截图2x4布局", "issue": "上4(模板1-4)下4(模板5-8)阵列是展示结构", "fix_for_replica": "位次原样", "status": "open"},
  {"id": "R26-3", "severity": "P1", "location": "emf保真", "issue": "emf丢失content-type或转位图即糊化", "fix_for_replica": "原media+注册(本轮已验)", "status": "open"},
  {"id": "R26-4", "severity": "P2", "location": "截图小字(U1)", "issue": "数据行小字不可辨", "fix_for_replica": "按图保留；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 截图小字", "disposition": "保持原样", "action": "仅记可辨列头"},
  {"u": "U2 图题对位", "disposition": "保持原样", "action": "就近对位原样"}
 ],
 "replica_verification": {
  "verdict": "通过(emf保真确认)",
  "diff_pct": 0.70,
  "checks": "像素带状diff仅标题带；刻页8图media与源完全同名(image25-32)+emf在[Content_Types]注册(本轮XML复核slide51/52 rels)；阵列位次一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p27 章节目录页（03章游标） ============
R["pages"]["p27"] = {
 "schema_check": {
  "adopted": "章节目录导航图式：与p2同构(总题占位符2'数据治理全域开展整体方法论及实践'+四条目3-6纵列x101.2,y168/219.4/270.8/322.1)+渐变高亮条8(87.15,262.58,262.7x38.35,gradFill)——本页高亮落条目三'03 指标数据目录开展方法'(y270.8-297.3)=第03章隔页(p28-p32指标目录内容佐证)；layout14→master2→theme2",
  "rejected": [
   "把高亮条挪到其他章：它是章节游标(B misread)",
   "把目录页读成流程页：四章并列非执行流",
   "在本页添加四条目以外内容",
   "把p27与p33当成不同结构：同四章目录仅高亮章不同"
  ],
  "reason": "合同U1高亮语义CANDIDATE_D(几何覆盖+后续页内容佐证)；6对象极简(0cxn)；高亮条gradFill无srgb直值——渲染像素级复验可行"
 },
 "visual_reading": {
  "focus": "总题与条目三高亮——唯一底色元素落在03章",
  "start": "总题→条目一(扫过)→条目二(扫过)→条目三(高亮驻留)→条目四",
  "zones": "总题区(85.3,94.8,607.7x50.2)/条目列(x101.2-515,y168-348.6)/高亮条8(y262.6-300.9)",
  "channels": "无连接线；纵列下行节奏51.4pt",
  "feedback_vs_forward": "不适用(导航页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "总题(2)", "x": 85.33, "y": 94.8, "w": 607.67, "h": 50.17},
  {"name": "条目一(3)", "x": 101.2, "y": 168.0, "w": 413.8, "h": 26.5},
  {"name": "条目二(4)", "x": 101.2, "y": 219.4, "w": 413.8, "h": 26.5},
  {"name": "条目三+高亮(5+8)", "x": 87.15, "y": 262.58, "w": 262.7, "h": 38.35},
  {"name": "条目四(6)", "x": 101.2, "y": 322.1, "w": 413.8, "h": 26.5}
 ]},
 "encoding_table": [
  {"role": "总题(2)", "position": "(85.33,94.8,607.67x50.17)", "container": "无", "shape": "占位符idx10(layout14定义sz3600 b1)", "connect": "-", "color_rgb": "tx1继承", "text": "数据治理全域开展整体方法论及实践", "effect": "无", "non_color_backup": "占位符继承36pt粗体(强)"},
  {"role": "导航高亮条(8)", "position": "(87.15,262.58,262.7x38.35)", "container": "条目三底", "shape": "rect", "connect": "E02指向03章", "color_rgb": "gradFill渐变(无srgb直值;渲染左深绿(≈07B908)右渐隐)", "text": "无", "effect": "无", "non_color_backup": "位置独占条目三(强)"},
  {"role": "四条目(3-6)", "position": "(101.2,168/219.4/270.8/322.1,413.8x26.5)", "container": "无", "shape": "占位符", "connect": "E01并列导航", "color_rgb": "tx1继承", "text": "01数据目录概述/02业务数据目录开展方法/03指标数据目录开展方法/04数据目录持续运营方向", "effect": "无", "non_color_backup": "01-04编号+纵列次序(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn",
  "d_edges": "E01并列/E02指向(D)——均不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "高亮条8 gradFill原样(渐变方向+stop)；占位符必须以<p:ph>复刻或内联layout14继承样式(见系统性P0)"
 },
 "refinement": [
  {"id": "R27-1", "severity": "P0", "location": "高亮条几何=条目三", "issue": "高亮位置是章节游标的唯一语义，挪位即改章指向", "fix_for_replica": "(87.15,262.58,262.7x38.35)逐pt复原+gradFill原样", "status": "open"},
  {"id": "R27-2", "severity": "P0", "location": "占位符复刻(系统性)", "issue": "总题+四条目全部为占位符，layout14的idx10定义sz3600 b1、条目样式继承——刻稿已降级为txBox致全部文字变细变小(本页diff 3.73%主因)", "fix_for_replica": "恢复<p:ph type/idx>或把继承样式内联直值", "status": "open"},
  {"id": "R27-3", "severity": "P1", "location": "四章名逐字+01-04编号", "issue": "章名是全稿结构锚", "fix_for_replica": "逐字", "status": "open"},
  {"id": "R27-4", "severity": "P2", "location": "与p2/p10同构对照", "issue": "三页目录同构仅高亮不同", "fix_for_replica": "复刻后三页并排仅高亮位不同", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 高亮'当前章'语义", "disposition": "保持原样", "action": "几何+后续页佐证(D)，不加文字说明"}
 ],
 "replica_verification": {
  "verdict": "退回修(占位符降级)",
  "diff_pct": 3.73,
  "checks": "像素diff带=y101-136(总题)+y173-190/224-241/275-292/326-344(四条目)——全部为文字行带；高亮条8像素级一致(左缘/右端meanRGB源=刻=07B908系/背景色, 实测两版完全相等)；XML: 源slide53占位符5个 vs 刻slide54全部降级txBox+无<p:ph>(layout14 idx10的sz3600 b1继承丢失)",
  "defects": [{"loc": "总题+四条目全部文字", "nature": "占位符→txBox降级: 继承sz/b丢失(总题36pt粗→默认18pt非粗)", "fix": "保<p:ph>或内联样式; 修复后本页diff应降至<0.5%"}]
 }
}

# ============ p28 指标的分层结构（cxn密集结构页） ============
R["pages"]["p28"] = {
 "schema_check": {
  "adopted": "三区结构图式：标题12'指标的分层结构'+左指标产生区55(战略KPI53/业务结果指标42/业务过程指标44)+中大容器31(BEFFBE,150.7,75.2,414.4x432.6)内白容器32(170.5,213.6,373.4x271.6)载L1数据域34/L2数据主题35两条00B050 3D横幅+L3指标40+组36(dashed,374,299,141x52)+三chip37/38/39(复合/派生/原子)+指标类型盒69(noFill+46AB34边)+指标标准容器60(noFill+008B00边,内62/64/65)+右侧定义框区(24原子/27派生/28复合)+右下黄底示例区86(FFF0CC+BF8500边,581.3,170.8,345.8x193.9)载75订单金额/76优惠金额/77订单折扣率/78 618活动期间长靴类订单金额+12cxnSp(11双端绑定+1无绑定85)",
  "rejected": [
   "把cxn71终点改绑到L3指标40：XML确证终点=容器32(B misread)",
   "把cxn74读成'指标标准→指标类型'反向或省略：它是指标类型69→业务属性62(指标类型=业务属性字段,p29表证)",
   "把黄色BF8500线(79/80/81)当跨页语义：本页黄=示例组合/派生关系线",
   "给无绑定的cxn85补造端点(U1)",
   "把战略KPI/业务结果/业务过程读成目录层级：它们是产生来源(左侧汇入L3)"
  ],
  "reason": "合同primary_relation=converges；12cxnSp中11双端(A cxn_bindings确证66/67/68/70/71/72/73/74/79/80/81)+85无绑定；三绿汇聚+竖链+黄示例三通道XML全证"
 },
 "visual_reading": {
  "focus": "中部BEFFBE大容器31的L1→L2→L3竖链(x357.1,y150-485)——结构主骨；左三源+右黄示例区为两翼",
  "start": "标题→左指标产生区三框→三绿弧66/67/68汇入L3指标40→L1/L2横幅下行(70/71)→L3内69/60两分支(73/72)→cxn74弯至业务属性62→右三定义框→右下黄示例三线",
  "zones": "标题带(y16-48)/左源区(x65-185,y277-353)/中大容器31(y75.2-507.8)/右定义框区(x575-927,y86-165)/右下示例区86(y170.8-364.7)/组36 dashed(374,299,141x52)",
  "channels": "绿汇聚00B900: 66(129.1,277.2,56x39.4)/67(y316.3,h0.27)/68(fV,y316.6,h36.6)→40；竖链46AB34: 70(357.1,149.1,0x21.7)/71(357.1,199.9,0x13.7→容器32)；L3分支: 73(329.9,316.2,27.2x0.4→69)/72(271.5,317.2,65.9x93.8 rot16200000 fH→60)；74(238.1,316.2,279.5x137.4 bentConnector4 fH adj-6440/113097→62)；黄示例BF8500: 79(843.7,283.4,26x24 rot5400000 fH fV)/80(870.9,280.2,26.2x30.6 rot16200000 fV)/81(819.6,204.9,3.5x119.6 rot10800000 fH adj-261197)；无绑定85(517.6,248.7,63.6x43.1 fV)",
  "feedback_vs_forward": "前进=左三源→L3(绿)与L1→L2→L3(竖链)+L3→类型/标准(分支)；示例通道=75+76→77(叠加公式)与75→78(加限定派生)——黄线单向"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "左源区(55/53/42/44)", "x": 65.0, "y": 277.2, "w": 120.0, "h": 75.9},
  {"name": "中大容器(31)", "x": 150.73, "y": 75.18, "w": 414.39, "h": 432.57},
  {"name": "白容器(32)", "x": 170.45, "y": 213.62, "w": 373.37, "h": 271.63},
  {"name": "L1横幅(34)", "x": 170.45, "y": 119.96, "w": 373.37, "h": 29.15},
  {"name": "L2横幅(35)", "x": 170.45, "y": 170.75, "w": 373.37, "h": 29.15},
  {"name": "L3+类型/标准区(40/69/60)", "x": 185.08, "y": 273.83, "w": 332.5, "h": 191.8},
  {"name": "dashed组(36)", "x": 374.0, "y": 299.0, "w": 141.0, "h": 52.0},
  {"name": "右定义框(24/27/28)", "x": 575.0, "y": 86.0, "w": 352.0, "h": 79.0},
  {"name": "黄示例区(86)", "x": 581.27, "y": 170.75, "w": 345.75, "h": 193.94},
  {"name": "cxn85无绑定带", "x": 517.6, "y": 248.7, "w": 63.62, "h": 43.12}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "指标的分层结构", "effect": "无", "non_color_backup": "字号"},
  {"role": "指标产生三源(53/42/44)", "position": "左列(y277-353)", "container": "左区", "shape": "roundRect", "connect": "E01-E03汇聚起点", "color_rgb": "按源(白底)", "text": "战略KPI/业务结果指标/业务过程指标", "effect": "无", "non_color_backup": "左列纵序"},
  {"role": "L1/L2横幅(34/35)", "position": "(170.45,119.96/170.75,373.37x29.15)", "container": "31内", "shape": "roundRect", "connect": "E04/E05包含链", "color_rgb": "00B050+FFFFFF边", "text": "L1数据域/L2数据主题", "effect": "scene3d+sp3d", "non_color_backup": "深绿3D横幅(强)"},
  {"role": "L3指标(40)+组36+三chip(37/38/39)", "position": "白容器32内下部", "container": "32内", "shape": "roundRect+dashed组+chip", "connect": "E06包含/E07标准化", "color_rgb": "按源", "text": "L3指标+复合指标/派生指标/原子指标", "effect": "无", "non_color_backup": "层位+chip横排"},
  {"role": "指标类型盒(69)/指标标准容器(60)", "position": "(357.13,273.83,160.5x84.7 / 185.08,397.1,332.5x68.5)", "container": "L3内", "shape": "roundRect noFill", "connect": "E07包含(73/72)", "color_rgb": "noFill+46AB34边/noFill+008B00边w12700", "text": "指标类型58/业务属性62+技术属性64+管理属性65+指标标准83", "effect": "无", "non_color_backup": "双描边盒(色分类型/标准)"},
  {"role": "三定义框(24/27/28)", "position": "右上(x575-927)", "container": "右区", "shape": "rect", "connect": "类型定义注解", "color_rgb": "按源", "text": "原子指标=业务过程+度量(订单金额/优惠金额)/派生指标=原子+修饰词或维度(618活动期间长靴类订单金额)/复合指标=叠加公式(订单折扣率)", "effect": "无", "non_color_backup": "定义句位"},
  {"role": "黄示例区(86+75/76/77/78)", "position": "(581.27,170.75,345.75x193.94)", "container": "右下", "shape": "roundRect+四chip", "connect": "E09-E11示例组合", "color_rgb": "FFF0CC+BF8500边", "text": "订单金额/优惠金额/订单折扣率/618活动期间长靴类订单金额", "effect": "无", "non_color_backup": "黄底示例区(强)"},
  {"role": "绿汇聚线(cxn66/67/68)", "position": "(129.07,277.2-353.2三弧)", "container": "左→L3", "shape": "bentConnector3", "connect": "E01-E03双端绑定", "color_rgb": "00B900 w9525", "text": "无", "effect": "无", "non_color_backup": "三弧汇聚形态(强)"},
  {"role": "竖链线(cxn70/71)", "position": "(357.13,149.1/199.9竖线)", "container": "容器内", "shape": "straightConnector1", "connect": "E04(34→35)/E05(35→容器32)双端", "color_rgb": "46AB34 w9525", "text": "无", "effect": "无", "non_color_backup": "竖直短链"},
  {"role": "L3分支线(cxn72/73)", "position": "(271.5,317.2 rot16200000 fH / 329.9,316.2)", "container": "L3内", "shape": "bentConnector3/straightConnector1", "connect": "E06(40→69)/E07(40→60)双端", "color_rgb": "46AB34 w9525", "text": "无", "effect": "无", "non_color_backup": "分支走向"},
  {"role": "类型→业务属性弯线(cxn74)", "position": "(238.09,316.19,279.51x137.44)", "container": "69→62", "shape": "bentConnector4", "connect": "E08双端(69→62)", "color_rgb": "46AB34 w9525 adj-6440/113097", "text": "无", "effect": "无", "non_color_backup": "长弯走向(强)"},
  {"role": "黄示例三线(cxn79/80/81)", "position": "(843.7/870.9/819.6,y204.9-307.2)", "container": "示例区内", "shape": "bentConnector3", "connect": "E09(75→77)/E10(76→77)/E11(75→78)双端", "color_rgb": "BF8500 w9525", "text": "无", "effect": "无", "non_color_backup": "黄线+小弯钩"},
  {"role": "无绑定线(cxn85)", "position": "(517.6,248.7,63.62x43.12 fV)", "container": "定义框与类型盒间", "shape": "line", "connect": "U1语义不明", "color_rgb": "BF8500 w9525", "text": "无", "effect": "无", "non_color_backup": "原样保留"}
 ],
 "rebuild_spec": {
  "bindings": "11条双端全保: 66(53→40)/67(42→40,adj50000)/68(44→40,fV,adj50000)/70(34→35)/71(35→32——终点是容器32非40!)/72(40→60,rot16200000 fH)/73(40→69,fV)/74(69→62,bentConnector4 fH adj-6440/113097)/79(75→77,rot5400000 fH fV)/80(76→77,rot16200000 fV)/81(75→78,rot10800000 fH adj-261197)；85无绑定不补",
  "d_edges": "全部11绑定按XML方向复原——特别是71终点=32、74方向69→62；85按坐标直绘",
  "groups": "组36(dashed框)按源grpSp重建(U2)",
  "unbound_lines": "85一条——BF8500短线勿漏勿补端",
  "special_objects": "WPS高危rot/flip族: 72(rot16200000 fH)/74(fH+双adj)/79(rot5400000 fH fV)/80(rot16200000 fV)/81(rot10800000 fH)——逐条回填；00B050 3D横幅×2(34/35)+p29组头同款；B记74在刻稿曾降级bentConnector3+70/71/73降line(prst降级,视觉等价P2)——D阶段以原生prst对齐"
 },
 "refinement": [
  {"id": "R28-1", "severity": "P0", "location": "11条绑定逐条", "issue": "cxn71终点=容器32与cxn74方向69→62两个非显然绑定最易错改；三绿汇聚错即丢'产生来源'语义", "fix_for_replica": "按A明细逐条复原；复验71落32/74自69出", "status": "open"},
  {"id": "R28-2", "severity": "P0", "location": "黄示例三线", "issue": "75+76→77(叠加)与75→78(派生)是复合/派生概念的示例证据", "fix_for_replica": "三线原生rot/flip复原", "status": "open"},
  {"id": "R28-3", "severity": "P0", "location": "无绑定85纪律(U1)", "issue": "85语义不明(引线/装饰/关系暗示)——臆测补绑即捏造", "fix_for_replica": "原样直绘；澄清清单", "status": "open"},
  {"id": "R28-4", "severity": "P1", "location": "WPS高危rot族(5条)", "issue": "72/74/79/80/81的rot/flip/adj丢失即错位(先例RV12-1同类)", "fix_for_replica": "逐条回填并WPS复验", "status": "open"},
  {"id": "R28-5", "severity": "P1", "location": "prst降级(74/70/71/73)", "issue": "刻稿曾将bentConnector4→3与straightConnector1→line(视觉等价但原生不符)", "fix_for_replica": "D阶段原生prst对齐", "status": "open"},
  {"id": "R28-6", "severity": "P2", "location": "dashed组36语义(U2)", "issue": "虚线框与三chip包含关系两读", "fix_for_replica": "原样；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 cxn85两端语义", "disposition": "保持原样", "action": "无绑定原样，不臆测"},
  {"u": "U2 dashed组36", "disposition": "图外标注", "action": "两读入清单"},
  {"u": "U3 chip与盒69层级", "disposition": "保持原样", "action": "视觉就近归属留痕"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.27,
  "checks": "像素带状diff仅标题带；11条绑定在刻稿渲染走向一致；3D横幅/黄示例区/弯线74形态在位",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}, {"loc": "cxn74等prst", "nature": "bentConnector4→3降级(视觉等价)", "fix": "D阶段原生prst对齐"}]
 }
}

# ============ p29 指标标准化模板（三表定义页） ============
R["pages"]["p29"] = {
 "schema_check": {
  "adopted": "三表模板图式：标题5+说明条50/51+归类说明55+三组头56(00B050 3D)/58/59(同系)+三张graphicFrame表格:业务属性表57(58.1,216.6,872.5x103.1,12列)+管理属性表60(58.1,378.5,503.7x78.2,5列)+技术属性表61(573.0,378.5,357.6x76.6,4列)——管理/技术双表并列于下带",
  "rejected": [
   "把'指标应直接与L2数据主题进行挂载（不应挂载在L2-1子主题）'读反方向(B misread)",
   "把三表合并成一个21列大表：三类属性分组是模板结构",
   "把业务属性表'指标类型'列与p28指标类型盒69分离：同一概念(cxn74已绑定)",
   "给三表补示例数据行：仅表头+1示例行(U1)",
   "简化挂载条件句"
  ],
  "reason": "合同primary_relation=converges；8sp+3graphicFrame+0cxn；三表列数12/5/4与claim逐字对应；表格克隆缺陷曾17.65%级，本轮修复验证"
 },
 "visual_reading": {
  "focus": "业务属性12列大表57(全宽y216.6-319.7)——最大信息块；下带双表并列",
  "start": "标题→说明条51(标准化=模板/定义/字典)→归类说明55(挂L2不挂L2-1)→组头56→表57逐列→下带组头58/59→表60/61",
  "zones": "说明条带(y52-90)/归类说明带(y108-170)/组头带(y189.5-211.8)/业务表(y216.6-319.7)/下带双表(y378.5-456.7)",
  "channels": "无连接线；通道=三组头命名各自表格(56→57/58→60/59→61)",
  "feedback_vs_forward": "不适用(模板定义页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "说明条(50/51/52)", "x": 58.1, "y": 52.55, "w": 872.5, "h": 118.2},
  {"name": "组头一(56)", "x": 58.1, "y": 189.54, "w": 872.48, "h": 22.21},
  {"name": "业务属性表(57)", "x": 58.1, "y": 216.59, "w": 872.48, "h": 103.08},
  {"name": "管理属性组头+表(58/60)", "x": 58.1, "y": 345.0, "w": 503.65, "h": 111.7},
  {"name": "技术属性组头+表(59/61)", "x": 573.0, "y": 345.0, "w": 357.57, "h": 110.1}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "指标目录—指标标准化(按源标题)", "effect": "无", "non_color_backup": "字号"},
  {"role": "说明条(50+51/52+55)", "position": "(58.1,52.55起)", "container": "顶部", "shape": "roundRect+文本", "connect": "E01-E03包含(文字)", "color_rgb": "50=F1F5F8；52=BEFFBE+00B900边", "text": "建立标准化的指标模板/对每个指标标准准确定义/形成指标字典+归类:多维跨域指标直接挂L2不挂L2-1", "effect": "无", "non_color_backup": "说明条+归类句"},
  {"role": "三组头(56/58/59)", "position": "(58.1,189.5 / 58.1,345 / 573.0,345)", "container": "表前", "shape": "roundRect", "connect": "E05并列命名", "color_rgb": "00B050+FFFFFF边", "text": "业务属性/管理属性/技术属性", "effect": "scene3d+sp3d", "non_color_backup": "深绿3D组头(强)"},
  {"role": "业务属性表(57)", "position": "(58.1,216.59,872.48x103.08)", "container": "主体", "shape": "graphicFrame表格12列", "connect": "E01模板主体", "color_rgb": "表内按源", "text": "指标中文名/英文名/定义/数据域/数据主题/简称/指标类型/下级指标/计算规则/计量单位/分析维度/数据精度", "effect": "无", "non_color_backup": "12列结构(强)"},
  {"role": "管理属性表(60)", "position": "(58.1,378.5,503.65x78.17)", "container": "下带左", "shape": "graphicFrame表格5列", "connect": "E02", "color_rgb": "表内按源", "text": "归口管理部门/更新日期/数仓实现日期/创建日期/废止日期", "effect": "无", "non_color_backup": "5列结构"},
  {"role": "技术属性表(61)", "position": "(573.0,378.5,357.57x76.59)", "container": "下带右", "shape": "graphicFrame表格4列", "connect": "E03", "color_rgb": "表内按源", "text": "指标编码/数据来源/取值逻辑/更新频率", "effect": "无", "non_color_backup": "4列结构"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn",
  "d_edges": "E01-E05全文字/组头命名——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "graphicFrame×3深拷贝(曾17.65%级缺陷已修)；00B050 3D组头×3"
 },
 "refinement": [
  {"id": "R29-1", "severity": "P0", "location": "业务属性12列", "issue": "12列头逐字是指标字典模板主体；'指标类型'列与p28盒69同概念", "fix_for_replica": "graphicFrame深拷贝；列头逐字", "status": "open"},
  {"id": "R29-2", "severity": "P0", "location": "挂载条件句方向", "issue": "'直接与L2挂载(不应挂L2-1)'读反即倒置归类规则", "fix_for_replica": "全句逐字", "status": "open"},
  {"id": "R29-3", "severity": "P1", "location": "三表分立", "issue": "合并21列大表即破坏三类属性模板结构", "fix_for_replica": "三表三位原样", "status": "open"},
  {"id": "R29-4", "severity": "P2", "location": "表仅示例行(U1)", "issue": "三表均表头+1示例行", "fix_for_replica": "不添行", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 表行示例", "disposition": "保持原样", "action": "模板定义非实例集合，不补行"}
 ],
 "replica_verification": {
  "verdict": "通过(表格克隆修复确认)",
  "diff_pct": 0.55,
  "checks": "像素带状diff仅标题带；三表(12/5/4列)渲染与源一致(曾17.65%级缺陷已消)；3D组头在位",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p30 指标拆解（嵌套公式+九要素表） ============
R["pages"]["p30"] = {
 "schema_check": {
  "adopted": "嵌套公式图式：标题14'指标拆解'+上半嵌套容器族:外框15(BEFFBE,67.7,62.3,850.8x149.4)=复合指标26+深绿叠加公式23(00B050 3D,80.0,98.8,170.8x97.7)+中层16(BEFFBE,262.6,90.2,644.1x112.6)=派生指标25+维度21/修饰词22两chip+内层17(BEFFBE,383.5,129.5,508.8x66.9)=原子指标27+业务过程28+度量19(00B050 3D,566.6,160.2,136.5x22.3)+最内18(454.4,154.0,423.1x34.5)含属性20；下半九要素表24(graphicFrame,67.7,225.4,850.8x296.1,3列10行)",
  "rejected": [
   "把嵌套容器读成无序摆放：嵌套即公式(复合⊃派生⊃原子)(B misread)",
   "把'属性'仅当原子指标要素：它同时是维度/修饰词来源(E07/E08双支持边)",
   "把9要素表'叠加公式'行省略",
   "把维度示例三级层级压平",
   "拆掉嵌套改画流程图"
  ],
  "reason": "合同primary_relation=converges；13sp+1graphicFrame+0cxn；三层嵌套几何(15⊃16⊃17⊃18)与表24公式句互证(U1双表达)"
 },
 "visual_reading": {
  "focus": "上半三层BEFFBE嵌套(左深绿'叠加公式'竖块领起)——公式的空间化；下半大表满幅",
  "start": "标题→外框15复合指标→左侧叠加公式23→中层16派生指标(维度/修饰词/原子)→内层17原子(业务过程/度量/属性)→下半表24逐行",
  "zones": "标题带(y16-48)/嵌套带(y62.3-211.7)/要素表带(y225.4-521.5)",
  "channels": "无连接线；通道=嵌套包含(几何)+表行(文字)双表达",
  "feedback_vs_forward": "不适用(公式拆解页)；属性→维度/修饰词是来源支持(表文字)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "外框-复合指标(15/26)", "x": 67.7, "y": 62.29, "w": 850.76, "h": 149.39},
  {"name": "叠加公式块(23)", "x": 80.04, "y": 98.75, "w": 170.76, "h": 97.66},
  {"name": "中层-派生指标(16/25)", "x": 262.61, "y": 90.18, "w": 644.14, "h": 112.59},
  {"name": "内层-原子指标(17/27)", "x": 383.48, "y": 129.47, "w": 508.82, "h": 66.93},
  {"name": "最内-属性(18/20)", "x": 454.42, "y": 154.04, "w": 423.08, "h": 34.53},
  {"name": "度量块(19)", "x": 566.59, "y": 160.16, "w": 136.49, "h": 22.3},
  {"name": "九要素表(24)", "x": 67.7, "y": 225.36, "w": 850.76, "h": 296.11}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "指标拆解(按源标题)", "effect": "无", "non_color_backup": "字号"},
  {"role": "复合指标外框(15+26)", "position": "(67.7,62.29,850.76x149.39)", "container": "上半", "shape": "roundRect", "connect": "E10汇聚终点", "color_rgb": "BEFFBE+00B900边", "text": "复合指标", "effect": "无", "non_color_backup": "最外层框(强)"},
  {"role": "叠加公式块(23)", "position": "(80.04,98.75,170.76x97.66)", "container": "15内左", "shape": "roundRect", "connect": "E01依赖", "color_rgb": "00B050+FFFFFF边", "text": "叠加公式(除法运算/加权汇总等)", "effect": "scene3d+sp3d", "non_color_backup": "深绿3D独占块(强)"},
  {"role": "派生指标中层(16+25+21/22)", "position": "(262.61,90.18,644.14x112.59)", "container": "15内", "shape": "roundRect", "connect": "E02-E04包含", "color_rgb": "BEFFBE+00B900边", "text": "派生指标+维度(地理/时间/产品)+修饰词", "effect": "无", "non_color_backup": "第二层框"},
  {"role": "原子指标内层(17+27+28+19)", "position": "(383.48,129.47,508.82x66.93)", "container": "16内", "shape": "roundRect", "connect": "E05/E06包含", "color_rgb": "BEFFBE+00B900边；度量19=00B050 3D", "text": "原子指标+业务过程(门店销售)+度量(金额数量周期)", "effect": "sp3d(19)", "non_color_backup": "第三层框"},
  {"role": "属性最内(18+20)", "position": "(454.42,154.04,423.08x34.53)", "container": "17内", "shape": "roundRect", "connect": "E07/E08来源(U2双身份)", "color_rgb": "BEFFBE系", "text": "属性(人员编号/门店状态/产品系列)", "effect": "无", "non_color_backup": "最内层位置"},
  {"role": "九要素表(24)", "position": "(67.7,225.36,850.76x296.11)", "container": "下半", "shape": "graphicFrame表格(3列10行)", "connect": "E01-E10文字互证", "color_rgb": "表内按源", "text": "要素/解释/示例: 业务过程-门店销售/度量-金额数量周期/属性-…/原子指标-门店数量门店销量驻店时长/维度-三级层级/修饰词-有效门店数量/派生指标-有效门店数量/叠加公式-除法运算加权汇总/复合指标-门店平均销量门店库存周转天数促销门店覆盖率", "effect": "无", "non_color_backup": "表格10行结构(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——嵌套包含即关系",
  "d_edges": "E01-E10全部由嵌套几何+表24文字承载——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "graphicFrame表24深拷贝(曾13.54%级缺陷已修)；00B050 3D块×2(23/19)；四层嵌套y/x逐pt复原(嵌套即公式)"
 },
 "refinement": [
  {"id": "R30-1", "severity": "P0", "location": "四层嵌套几何", "issue": "嵌套层次=公式包含关系，错层/拉平即改公式", "fix_for_replica": "15/16/17/18四层xfrm逐pt复原；复验每层内框不越界", "status": "open"},
  {"id": "R30-2", "severity": "P0", "location": "九要素表10行", "issue": "要素/解释/示例三列10行含维度三级层级原文", "fix_for_replica": "graphicFrame深拷贝逐字", "status": "open"},
  {"id": "R30-3", "severity": "P1", "location": "属性双身份(U2)", "issue": "属性20在原子层内而表称其为维度/修饰词来源——双重身份", "fix_for_replica": "位置原样；两条支持边仅账本记录不画线", "status": "open"},
  {"id": "R30-4", "severity": "P1", "location": "深绿3D块(23/19)", "issue": "3D丢失塌平", "fix_for_replica": "scene3d+sp3d原样", "status": "open"},
  {"id": "R30-5", "severity": "P2", "location": "双表达并存(U1)", "issue": "嵌套图与表是同一内容两种表达", "fix_for_replica": "两者都保留互证", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 嵌套vs表双表达", "disposition": "保持原样", "action": "两者并存"},
  {"u": "U2 属性归属", "disposition": "图外标注", "action": "双身份记录，澄清清单"}
 ],
 "replica_verification": {
  "verdict": "通过(表格克隆修复确认)",
  "diff_pct": 0.25,
  "checks": "像素带状diff仅标题带；四层嵌套+大表渲染与源一致(曾13.54%级缺陷已消)；本页为全批最低diff之一",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p31 原子指标识别四原则（原则表页, pattFill） ============
R["pages"]["p31"] = {
 "schema_check": {
  "adopted": "原则表图式：标题2+前置约束3(不是所有度量属性都能识别原子指标,必须同时满足4特征)+大容器11(F1F5F8,43.8,101.7,885.6x392.6)内四行原则卡(每行:左原则名chip14/18系白底92D050边+中含义卡白底92D050边14/28/29/30(166.3,166.3-476.5,460.7x65.0)+右备注卡31-34(pattFill wdUpDiag+92D050边,644.1,166.3,268.1x65.0))+顶部绿条19(accent1,166.3,124.5,460.7x21.7)",
  "rejected": [
   "把'必须同时满足4特征'读成'满足任一即可'：AND非OR(B misread)",
   "给四原则补优先级或先后：并列",
   "把吊牌价反例读成绝对禁止：是分类(违背周期性→作基础数据)",
   "漏掉备注列的pattFill纹理(4格wdUpDiag+adj)",
   "把'可退款金额暂不考虑'删改"
  ],
  "reason": "合同primary_relation=converges；18sp全平铺(0cxn)；四行卡行对齐承载并列；pattFill×4为源唯一纹理填充(本轮刻稿adj已回填验证)"
 },
 "visual_reading": {
  "focus": "四行原则卡纵列(y166.3-476.5)——行对齐=并列AND；右列纹理格为反例视觉锚",
  "start": "标题→约束句3→绿条19(表头带)→四行自上而下(唯一性→比较性→周期性→分析性): 原则名→含义→备注",
  "zones": "约束句带(y52-100)/容器11(y101.7-494.3)/表头绿条(y124.5-146.2)/四行卡带(y166.3-476.5,行距81.7)",
  "channels": "无连接线；通道=四行x三列网格(原则名/含义/备注)",
  "feedback_vs_forward": "不适用(原则表页)；AND条件由约束句3文字承载"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "约束句(3)", "x": 48.8, "y": 52.0, "w": 875.0, "h": 42.0},
  {"name": "大容器(11)", "x": 43.76, "y": 101.69, "w": 885.56, "h": 392.59},
  {"name": "表头绿条(19)", "x": 166.27, "y": 124.51, "w": 460.7, "h": 21.73},
  {"name": "四行含义卡(14/28/29/30)", "x": 166.27, "y": 166.32, "w": 460.7, "h": 310.2},
  {"name": "四行备注卡(31-34 pattFill)", "x": 644.12, "y": 166.32, "w": 268.05, "h": 310.2}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "指标识别说明：原子指标的识别原则", "effect": "无", "non_color_backup": "字号"},
  {"role": "前置约束句(3)", "position": "(48.8,52.0,875x42)", "container": "顶部", "shape": "文本框", "connect": "E01判断条件(AND)", "color_rgb": "tx1", "text": "不是所有度量属性就一定能识别出原子指标，必须同时满足以下4个特征，否则不能把度量属性当作原子指标", "effect": "无", "non_color_backup": "约束句位+'同时'(强)"},
  {"role": "表头绿条(19)", "position": "(166.27,124.51,460.7x21.73)", "container": "容器内", "shape": "roundRect", "connect": "表头", "color_rgb": "accent1(D3F0CE)", "text": "原则含义(按源)", "effect": "无", "non_color_backup": "表头带"},
  {"role": "四原则行(含义卡14/28/29/30+chip 18/20-26系)", "position": "(166.27,166.32/248.06/329.79/411.52,460.7x64.97)", "container": "11内", "shape": "roundRect白+chip", "connect": "E02并列(AND)", "color_rgb": "FFFFFF+92D050边w6350", "text": "唯一性/比较性/周期性/分析性+各自含义句", "effect": "无", "non_color_backup": "四行等距纵列(强)"},
  {"role": "四备注卡(31-34)", "position": "(644.12,166.32起四行,268.05x64.97)", "container": "11内右列", "shape": "roundRect pattFill", "connect": "反例注解", "color_rgb": "pattFill wdUpDiag+92D050边(4格,adj 9785等8处)", "text": "子单总优惠金额vs主单优惠金额(唯一性)/活动优惠金额跨活动对比(比较性)/吊牌价→基础数据(周期性)/可退款金额暂不考虑(分析性)", "effect": "无", "non_color_backup": "纹理格独占(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——四行并列零线",
  "d_edges": "E01 AND条件按文字；E02并列按行对齐——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "pattFill×4(wdUpDiag+avLst adj 9785等8值)原生复刻——本轮刻稿adj已逐值回填(验证)；纹理丢失/相位错即反例格失真(曾致8.75%级diff,已修复)"
 },
 "refinement": [
  {"id": "R31-1", "severity": "P0", "location": "'同时满足'AND语义", "issue": "约束句3的'同时'是四原则的逻辑关系，改成'或'或加优先级即改判定逻辑", "fix_for_replica": "逐字；不加优先级标记", "status": "open"},
  {"id": "R31-2", "severity": "P0", "location": "四行反例注记", "issue": "备注列四反例(子单优惠金额/跨活动对比/吊牌价→基础数据/可退款金额暂不考虑)是判定实操锚", "fix_for_replica": "逐字；纹理格原样", "status": "open"},
  {"id": "R31-3", "severity": "P1", "location": "pattFill纹理保真", "issue": "wdUpDiag+adj丢失即纹理错位(曾为本页8.75%级diff根因)", "fix_for_replica": "pattFill+adj逐值回填(已修)；WPS原生目检", "status": "resolved(刻稿已修, 复测0.52%)"},
  {"id": "R31-4", "severity": "P2", "location": "表三列结构", "issue": "原则名/含义/备注三列", "fix_for_replica": "三列结构原样", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 四原则权重", "disposition": "保持原样", "action": "并列AND原样，澄清清单"}
 ],
 "replica_verification": {
  "verdict": "通过(pattFill修复确认)",
  "diff_pct": 0.52,
  "checks": "像素带状diff仅标题带；刻稿pattFill×4(wdUpDiag)与adj值(9785等)逐值与源一致(slide61/62对账)——曾8.75%级缺陷已消",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p32 原子指标命名规范（样例表页） ============
R["pages"]["p32"] = {
 "schema_check": {
  "adopted": "样例表图式：标题5'指标识别说明：原子指标命名及业务定义规范--样例说明'+单张满幅样例表3(graphicFrame,67.7,54.8,879.5x475.4,四列:度量属性/原子指标规范化名称/指标定义/业务关键词,11行含表头)+右上'参考'标签4(roundRect noFill+FF0000红边,rot2256744≈3.76°)",
  "rejected": [
   "把度量属性与规范化名称的10对对应读成随意：一一命名规范样例(B misread)",
   "把'参考'标签当流程节点或去除",
   "把业务关键词与定义的关系升格confirmed：列结构暗示(CANDIDATE)",
   "改写定义句限定词(如'已退款的订单不纳入统计''包含虚拟商品')",
   "给表补第11例或删例"
  ],
  "reason": "合同primary_relation=converges；2sp+1graphicFrame极简；表行10对与claim逐字对应；表格克隆缺陷曾13.54%级(与p30同批)，本轮修复验证"
 },
 "visual_reading": {
  "focus": "满幅样例表3——唯一主体",
  "start": "标题→'参考'标签(右上)→表自左上(列头)逐行下扫",
  "zones": "标题带(y16-48)/样例表(y54.8-530.2)/参考标签(872.4-959.2,y61.6-93.6)",
  "channels": "表格四列结构即通道；无图形",
  "feedback_vs_forward": "不适用(样例表页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "样例表(3)", "x": 67.7, "y": 54.76, "w": 879.5, "h": 475.4},
  {"name": "参考标签(4)", "x": 872.38, "y": 61.61, "w": 86.84, "h": 32.02}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "指标识别说明：原子指标命名及业务定义规范--样例说明", "effect": "无", "non_color_backup": "字号"},
  {"role": "样例表(3)", "position": "(67.7,54.76,879.5x475.4)", "container": "满幅", "shape": "graphicFrame表格(4列11行)", "connect": "E01转化/E02注解/E03(CANDIDATE)", "color_rgb": "表内按源", "text": "10对: 订单金额→电商销售金额/商品数量→实物商品销售数量/价格→商品线上销售价格/库存→商品当前库存数量/优惠金额→优惠金额/退款金额→电商退款金额/运费→商品运输费用/退货数量→线上退货数量/应收金额→商家应收金额/支付金额→实际支付金额+定义句(含'已退款的订单不纳入统计''包含虚拟商品'限定)+业务关键词", "effect": "无", "non_color_backup": "四列行对(强)"},
  {"role": "参考标签(4)", "position": "(872.38,61.61,86.84x32.02 rot2256744)", "container": "右上", "shape": "roundRect", "connect": "U1指向不明", "color_rgb": "noFill+FF0000边w12700", "text": "参考", "effect": "无", "non_color_backup": "红边斜置(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn",
  "d_edges": "E01/E02表列结构；E03 CANDIDATE——不升格",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "graphicFrame表3深拷贝(曾13.54%级已修)；标签4 rot2256744原生+FF0000红边"
 },
 "refinement": [
  {"id": "R32-1", "severity": "P0", "location": "10对命名逐对", "issue": "10对度量属性→规范化名称是一一命名规范样例", "fix_for_replica": "graphicFrame深拷贝逐字逐对", "status": "open"},
  {"id": "R32-2", "severity": "P1", "location": "'参考'标签斜置+红边", "issue": "rot/红边丢失即失'参考'警示形态(U1指向虽不明,形态是事实)", "fix_for_replica": "原生rot+FF0000边", "status": "open"},
  {"id": "R32-3", "severity": "P2", "location": "业务关键词关系(E03)", "issue": "关键词=定义提炼仅列结构暗示", "fix_for_replica": "不升格；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 '参考'标签指向", "disposition": "保持原样", "action": "标签原样，指向入澄清清单"},
  {"u": "U2 关键词提炼规则", "disposition": "图外标注", "action": "CANDIDATE不升格"}
 ],
 "replica_verification": {
  "verdict": "通过(表格克隆修复确认)",
  "diff_pct": 0.78,
  "checks": "像素带状diff仅标题带；四列11行大表渲染与源一致(曾13.54%级缺陷已消)；参考标签斜置红边在位",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p33 章节目录页（04章游标, theme3） ============
R["pages"]["p33"] = {
 "schema_check": {
  "adopted": "章节目录导航图式：与p27同构(总题占位符2+四条目3-6+渐变高亮条8)——本页高亮落条目四'04 数据目录持续运营方向'(y322.1-348.6,条8@87.15,314.69,262.7x38.35)=第04章隔页(p34-p36持续运营内容佐证)；差异于p27: theme链=slideLayout31→slideMaster3→theme3(同theme2唯accent4=121212)",
  "rejected": [
   "把高亮条挪到其他章或照抄p27条目三(B misread)",
   "在本页添加四条目以外内容",
   "把theme3当theme2处理：accent4不同(#121212 vs #181818)",
   "把p27/p33读成不同结构：同构仅高亮不同"
  ],
  "reason": "合同U1高亮语义CANDIDATE_D(几何+后续页佐证)；6对象极简；theme3链A确证(p10同款布局31链)"
 },
 "visual_reading": {
  "focus": "总题与条目四高亮",
  "start": "总题→条目一~三(扫过)→条目四(高亮驻留)",
  "zones": "总题区(85.3,94.8)/条目列(x101.2-515,y168-348.6)/高亮条8(y314.7-353.1)",
  "channels": "无连接线；纵列下行节奏同p27",
  "feedback_vs_forward": "不适用(导航页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "总题(2)", "x": 85.33, "y": 94.8, "w": 607.67, "h": 50.17},
  {"name": "条目一(3)", "x": 101.2, "y": 168.0, "w": 413.8, "h": 26.5},
  {"name": "条目二(4)", "x": 101.2, "y": 219.4, "w": 413.8, "h": 26.5},
  {"name": "条目三(5)", "x": 101.2, "y": 270.8, "w": 413.8, "h": 26.5},
  {"name": "条目四+高亮(6+8)", "x": 87.15, "y": 314.69, "w": 262.7, "h": 38.35}
 ]},
 "encoding_table": [
  {"role": "总题(2)", "position": "(85.33,94.8,607.67x50.17)", "container": "无", "shape": "占位符idx10(layout31同款定义sz3600 b1)", "connect": "-", "color_rgb": "tx1继承", "text": "数据治理全域开展整体方法论及实践", "effect": "无", "non_color_backup": "占位符继承36pt粗体(强)"},
  {"role": "导航高亮条(8)", "position": "(87.15,314.69,262.7x38.35)", "container": "条目四底", "shape": "rect", "connect": "E02指向04章", "color_rgb": "gradFill渐变(渲染左深绿右渐隐;与p27同机制不同y)", "text": "无", "effect": "无", "non_color_backup": "位置独占条目四(强)"},
  {"role": "四条目(3-6)", "position": "(101.2,168/219.4/270.8/322.1)", "container": "无", "shape": "占位符", "connect": "E01并列导航", "color_rgb": "tx1继承", "text": "01数据目录概述/02业务数据目录开展方法/03指标数据目录开展方法/04数据目录持续运营方向", "effect": "无", "non_color_backup": "01-04编号+纵列(强)"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn",
  "d_edges": "E01/E02(D)——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "theme3链复刻(layout31→master3, accent4#121212)；高亮条gradFill+几何逐pt；占位符复刻要求同p27(系统性P0)"
 },
 "refinement": [
  {"id": "R33-1", "severity": "P0", "location": "高亮条几何=条目四", "issue": "章节游标唯一语义", "fix_for_replica": "(87.15,314.69,262.7x38.35)+gradFill原样", "status": "open"},
  {"id": "R33-2", "severity": "P0", "location": "占位符复刻(系统性)", "issue": "刻稿降级txBox致总题+四条目全部变细变小(本页diff 3.81%为全批最高主因)", "fix_for_replica": "恢复<p:ph>或内联继承样式", "status": "open"},
  {"id": "R33-3", "severity": "P1", "location": "theme3继承", "issue": "本页为36页中仅有两个theme3页之一(p10/p33)", "fix_for_replica": "主题链原样映射", "status": "open"},
  {"id": "R33-4", "severity": "P2", "location": "与p27同构对照", "issue": "同四章仅高亮不同", "fix_for_replica": "两页并排仅高亮位不同", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 高亮'当前章'语义", "disposition": "保持原样", "action": "几何+后续页佐证(D)"}
 ],
 "replica_verification": {
  "verdict": "退回修(占位符降级)",
  "diff_pct": 3.81,
  "checks": "像素diff带=y101-136(总题)+四条目行带y173-344——与p27完全同构(两页行带分布逐行一致)；高亮条8像素级一致(左缘/右端meanRGB源=刻完全相等)；theme3链在刻稿保持layout31(本轮XML复核slide65/66 rels)；XML: 源slide65占位符5个 vs 刻slide66全降级txBox",
  "defects": [{"loc": "总题+四条目全部文字", "nature": "占位符→txBox降级: layout31 idx10的sz3600 b1继承丢失", "fix": "保<p:ph>或内联样式; 修复后应降至<0.5%——全批最高指标项的根因即此, 非图形缺陷"}]
 }
}

# ============ p34 枢纽全景页（业务-系统-数仓流转, cxn+custGeom+3D） ============
R["pages"]["p34"] = {
 "schema_check": {
  "adopted": "枢纽全景图式：标题2'通过数据目录打通业务-系统-数据一体化流转，持续化运营'+右上双图例(190数据平台能力/191数据目录产品能力)+顶部门户横幅110(00B050 3D,453.4,70.4,303.7x80.5)+右上数据安全框127(FFF0CC)+中央custGeom绿箭头脊4(00B050 3D,323.5,208.4,311.6x200.0)托双目录列48/47(白)+左业务框7/系统框12/13(五层)+底部治理带(数据标准19/93双现+数据集成28+ETL管理33+数据质量92,各含三件套组合23/29/34/94/98)+数仓区8(pic9 duotone accent2深绿重着色,765.8,246.6,149.0x157.3,srcRect l5257/t6430/r4267/b5851)+数据模型组合72+12cxnSp(8双端+1仅起点69+3无绑定79/80/86)+三upArrow(171/172/173,92D050)+右箭头6(BCE292)+触点①-⑦",
  "rejected": [
   "把①-⑦读成七步时间线：①③各两现是触点编号(B misread)",
   "把58/59两条层间边改画向下'保持一致'：XML flipV=1方向向上(属性→逻辑实体→业务对象)",
   "把两个挂载(系统表65/指标81)混为一个'资产挂载'",
   "把源头标准化(19+20,③第一处)与入湖治理(106+109,③第二处)合成单触点",
   "把颜色当永久语义：本页绿00A84C=源头线/蓝173E96=数仓线/深252C3C=结构线(页面事实)"
  ],
  "reason": "合同primary_relation=converges；12cxnSp中8双端+1仅起点+3无绑定(A cxn_bindings确证)；duotone重着色XML在刻稿已保(本轮复核slide67/68各2处duotone)；曾嵌套组重复克隆缺陷已消(刻稿无重复id,115形状对齐)"
 },
 "visual_reading": {
  "focus": "中央绿脊4托双目录列(x323-635,y208-408)——与p5同构的视觉主骨；左双竖框(业务/系统)+底部治理带+右数仓区三翼",
  "start": "标题→右上双图例→门户横幅110→左业务框7→绿脊双目录→右数仓→底部治理带自左(数据标准)右行(集成/ETL/质量)",
  "zones": "标题带(y16-48)/图例带(右上)/门户横幅(y70.4-150.9)/左双竖框(x128.7-270,y158.8-405)/绿脊双列区(x323-635,y208.4-408.3)/数仓区8(x754.7-927,y208.4-414.3)/底部治理带(y~415-505)/回环通道(cxn86绕右缘x627-648.7,y186.8-620.4)",
  "channels": "结构线252C3C: 14(7→13,fH)/53(50→51)/54(51→52)/58(57→55,fV↑)/59(55→52,fV↑)/68(12→48,rot5400000 fH fV adj-30422)/71(7→49)/70(7→63)；回环69(110→仅起点,rot10800000 fV adj99886)；绿源头线79(00A84C w19050,rot10800000 fV adj99951,无绑定)；蓝回流线80(173E96 w19050,fH,无绑定)；深回环86(rot16200000 fH adj352727,无绑定,绕行y至620.4)；upArrow171(数据目录→服务⑤⑥)/172(数仓→服务)/173(指标中心→门户⑦)+rightArrow6(目录→数仓模型④)",
  "feedback_vs_forward": "前进=左源→目录→数仓(70/71/68/6)；反馈=69门户→业务优化+86大回环(语义不明U3)+绿79源头规范+蓝80资产回流；层间双上行(58/59)与p5结构同构但方向语义属本页事实"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "门户横幅(110)", "x": 453.39, "y": 70.35, "w": 303.71, "h": 80.48},
  {"name": "数据安全框(127)", "x": 757.29, "y": 81.2, "w": 169.75, "h": 67.5},
  {"name": "绿箭头脊(4,custGeom 3D)", "x": 323.49, "y": 208.36, "w": 311.61, "h": 199.97},
  {"name": "业务目录列(48)", "x": 330.58, "y": 243.38, "w": 146.87, "h": 158.33},
  {"name": "指标目录列(47)", "x": 486.81, "y": 243.85, "w": 141.58, "h": 157.82},
  {"name": "左业务/系统双竖框(7/12/13)", "x": 128.65, "y": 158.8, "w": 141.5, "h": 246.5},
  {"name": "数仓区(8+pic9)", "x": 754.73, "y": 208.36, "w":172.31, "h": 205.98},
  {"name": "底部治理带(19/28/33/92/93)", "x": 118.0, "y": 415.0, "w": 780.0, "h": 90.0},
  {"name": "回环通道(86)", "x": 627.1, "y": 186.77, "w": 21.55, "h": 433.59}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "通过数据目录打通业务-系统-数据一体化流转，持续化运营", "effect": "无", "non_color_backup": "字号"},
  {"role": "门户横幅(110)", "position": "(453.39,70.35,303.71x80.48)", "container": "顶部", "shape": "roundRect", "connect": "E09反馈起点/E14门户", "color_rgb": "00B050+FFFFFF边", "text": "数据资产门户(四功能115/126/193/122/124)", "effect": "scene3d+sp3d", "non_color_backup": "深绿3D横幅(强)"},
  {"role": "绿箭头脊(4)", "position": "(323.49,208.36,311.61x199.97)", "container": "中部", "shape": "custGeom异形", "connect": "双目录承托", "color_rgb": "00B050+FFFFFF边", "text": "无", "effect": "scene3d+sp3d", "non_color_backup": "custGeom+3D+体量(强)"},
  {"role": "双目录列(48/47)", "position": "(330.58/486.81,243.4,146.9/141.6x158)", "container": "绿脊上", "shape": "roundRect白", "connect": "E26/E27包含(五层49-57/三层60-63)", "color_rgb": "FFFFFF", "text": "数据域→数据主题→业务对象→逻辑实体→属性 / 数据域→数据主题→指标（标准定义）", "effect": "无", "non_color_backup": "层行链(强)"},
  {"role": "层间结构线(cxn53/54/58/59)", "position": "(404.01,y297.5-378.8四短竖线)", "container": "业务目录列内", "connect": "E01/E02下行+58/59上行(fV)", "color_rgb": "252C3C w9525", "text": "无", "effect": "无", "non_color_backup": "四短竖线方向组(58/59向上勿统一)"},
  {"role": "左源双竖框(7/12/13)", "position": "(128.65一带,y158.8-405)", "container": "左带", "shape": "roundRect", "connect": "E05/E06/E07起点+五层包含", "color_rgb": "按源", "text": "业务(价值链→业务操作五层38-42)/系统(信息流→功能点五层43-46/194)", "effect": "无", "non_color_backup": "双竖框+五层"},
  {"role": "数仓区(8+pic9+72)", "position": "(754.73,208.36,172.31x205.98)", "container": "右带", "shape": "roundRect白+pic+组合", "connect": "E15模型设计/E11指标开发", "color_rgb": "8=FFFFFF+D9D9D9边；pic9=duotone(accent2 shade45%satMod135%→white)深绿重着色+srcRect裁切", "text": "数据仓库10+图9+数据模型组合72(73-77)", "effect": "无", "non_color_backup": "pic形态+duotone(强)"},
  {"role": "三通道彩线(79绿/80蓝/86深)", "position": "(145.3,314.7,185x22 / 621.1,304,127x0 / 627.1,186.8,21.6x433.6)", "container": "跨区", "shape": "bentConnector3/straightConnector1", "connect": "E10源头规范(D)/E11资产回流(D)/U3回环语义不明", "color_rgb": "00A84C/173E96/252C3C(均w19050或12700)", "text": "20'从源头规范系统数据'+③/84'数仓完成指标开发…'+⑤/无", "effect": "无", "non_color_backup": "三色三义(页面事实)"},
  {"role": "回环线(cxn69)", "position": "(128.65,110.6,324.74x20.86 rot10800000 fV)", "container": "顶部", "shape": "bentConnector3", "connect": "E09仅起点(110)→91业务优化(D)", "color_rgb": "252C3C w12700 adj99886", "text": "91'基于数据分析结果进行业务操作优化'", "effect": "无", "non_color_backup": "顶部长回环"},
  {"role": "箭头形状组(171/172/173+6)", "position": "(466.7/826.7/583.7,y145.9-208.5 / 642.8,333.1,106.3x37.0)", "container": "跨区", "shape": "upArrow×3+rightArrow", "connect": "E12/E13/E14/E15(D,形状自语义)", "color_rgb": "92D050×3/6=BCE292+CFDBF8边", "text": "⑥/179'API、标签、算法'/⑦/④78'基于指标和业务数据进行数仓模型设计'", "effect": "无", "non_color_backup": "箭头方向+夹持位(强)"},
  {"role": "底部治理带(19/28/33/92/93+五组合)", "position": "(y415-505横带)", "container": "底部", "shape": "roundRect+组合三件套", "connect": "E28-E32包含", "color_rgb": "按源(19/93双'数据标准')", "text": "数据标准(标准管理/检查/推荐)×2+数据集成(离线/实时/运维监控)+ETL管理(Mapping/监控预警/调度配置)+数据质量(概览/规则/监控)", "effect": "无", "non_color_backup": "五能力组三件套(强)"},
  {"role": "触点编号①-⑦", "position": "85/174/176/178/182/186/188等", "container": "贴线/贴句", "shape": "文本框", "connect": "E06-E17各触点", "color_rgb": "tx1", "text": "①×2/②/③×2/④/⑤/⑥/⑦", "effect": "无", "non_color_backup": "圈号字符(①③双现为源事实)"}
 ],
 "rebuild_spec": {
  "bindings": "8条双端: 14(7→13,fH)/53(50→51)/54(51→52)/58(57→55,fV)/59(55→52,fV)/68(12→48,rot5400000 fH fV adj-30422)/70(7→63)/71(7→49)；69仅起点(110)不补终点；79/80/86无绑定坐标直绘",
  "d_edges": "E09按69几何+91文字；E10/E11按79/80几何+文字；E12-E15按箭头形状——均不补绑",
  "groups": "7个组容器(23/29/34/72/74/94/98)按源chain重建——嵌套组克隆跳过逻辑已修(本轮无重复id)",
  "unbound_lines": "79/80/86三条为无绑定高危漏画项(先例p5同型)——复验三色线在位",
  "special_objects": "custGeom绿脊4(与p5 id111同构)整体搬运+3D；pic9 blipFill必须整节深拷贝(duotone+srcRect)——本轮刻稿duotone已保但srcRect丢失(见replica_verification)；WPS高危rot族: 68/69/79/86+upArrow组；'系统数据半自动化更细'原字(188)"
 },
 "refinement": [
  {"id": "R34-1", "severity": "P0", "location": "58/59方向向上", "issue": "属性→逻辑实体→业务对象两条上行边改向下即倒置目录层级组装方向(XML flipV裁决)", "fix_for_replica": "fV保留；复验四短竖线两下两上", "status": "open"},
  {"id": "R34-2", "severity": "P0", "location": "双挂载/双③/①双现", "issue": "系统表挂载65与指标挂载81对象不同；③两触点(源头标准化/入湖治理)不得合并；①两现(高阶设计/定义指标)", "fix_for_replica": "全部触点原样；构建说明留痕", "status": "open"},
  {"id": "R34-3", "severity": "P0", "location": "12cxn绑定比例", "issue": "8双端+1仅起点+3无绑定——补绑(69终点/79/80/86)即捏造证据等级", "fix_for_replica": "按A明细逐条；无绑定按坐标+原生rot/flip", "status": "open"},
  {"id": "R34-4", "severity": "P0", "location": "pic9 srcRect(本轮新发现)", "issue": "刻稿pic9丢<a:srcRect l=5257 t=6430 r=4267 b=5851/>——数仓示意图显示全图而非源裁切窗, y372-398带区域diff至65%", "fix_for_replica": "构建器add_picture路径深拷贝blipFill全节(duotone已保, 补srcRect)；修后复测", "status": "open"},
  {"id": "R34-5", "severity": "P1", "location": "'系统数据半自动化更细'原字(U7)", "issue": "疑'更新'笔误但XML确证'更细'", "fix_for_replica": "原字保留；澄清清单", "status": "open"},
  {"id": "R34-6", "severity": "P1", "location": "custGeom绿脊+3D", "issue": "手绘重绘必失真+3D塌平", "fix_for_replica": "custGeom路径搬运+scene3d/sp3d", "status": "open"},
  {"id": "R34-7", "severity": "P2", "location": "双'数据标准'容器(U8)", "issue": "源头区19与底部93同套能力两现", "fix_for_replica": "两组并存；澄清清单", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 cxn69终点", "disposition": "保持原样", "action": "仅起点+几何原样"},
  {"u": "U2 cxn79/80两端", "disposition": "保持原样", "action": "无绑定按几何复原"},
  {"u": "U3 cxn86回环语义", "disposition": "保持原样", "action": "不臆测不删除；最小澄清问题入清单"},
  {"u": "U4 箭头形状", "disposition": "保持原样", "action": "夹持位复原"},
  {"u": "U5 指标目录层间无箭头", "disposition": "图外标注", "action": "不补线；澄清清单"},
  {"u": "U6 触点归属", "disposition": "保持原样", "action": "按位置+文字"},
  {"u": "U7 '更细'笔误", "disposition": "图外标注", "action": "原字+作者澄清"},
  {"u": "U8 双数据标准", "disposition": "图外标注", "action": "两组并存留痕"}
 ],
 "replica_verification": {
  "verdict": "退回修(pic srcRect丢失)",
  "diff_pct": 2.28,
  "checks": "像素diff带: 标题带y22-40(占位符降级)+数仓pic区y254-400(细分为y273-312/318-334/340-400等带,x759-919最强65%/块)——XML定位: 刻slide68的pic9 blipFill含duotone(与源一致,曾缺陷已修)但缺<a:srcRect l=5257 t=6430 r=4267 b=5851/>(源slide67有)→图像裁切窗丢失; 无重复id(嵌套组克隆缺陷已修, 曾74-77双现); 115形状数与源一致; custGeom1=1",
  "defects": [{"loc": "pic9(数仓示意图)", "nature": "srcRect裁切矩形丢失→显示全图而非裁切窗(与p5同根因, 全卷仅p5/p34两处)", "fix": "blipFill整节深拷贝补srcRect; 修后本页应降至约0.4%级"}, {"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p35 持续运营（三列差异治理流） ============
R["pages"]["p35"] = {
 "schema_check": {
  "adopted": "四区三列流图式：标题11+左竖标签230'数据目录持续运营事项'+四列容器: 业务设计232(F1F5F8,61.8,58.5,100.3x434.3,内白卡238)/数据目录设计初始化231(BEFFBE,170.0,58.5,530.9x434.3,内业务数据目录252五层266-272+指标目录253三层291-293)/数据目录持续维护235区/差异识别及治理233(F1F5F8,713.3,58.5,212.7x434.3,内双白卡239/240各89.8宽)+大括号248/345/346(rightBrace,rot16200000,部分y为负位于画布外)+16个小箭头形状355-370(rightArrow,46AB34)+1条粗绿绑定线cxn282(46AB34 w34925=2.75pt,rot16200000 fH,adj1800000,双端249→258,xfrm陈旧以绑定为准)",
  "rejected": [
   "把cxn282的存储xfrm当实际路径：xfrm陈旧,以stCxn/endCxn为准(U1)(B misread)",
   "给业务分析需求250/251→指标目录253补箭头：无箭头形状/cxnSp(U2)",
   "把三列顶部装饰竖条248/345/346当内容节点：y为负画布外(U3)",
   "把16个箭头形状改向或省略：除cxn282外唯一流向编码",
   "把三侧差距与三侧治理方向读成无序：一一对应"
  ],
  "reason": "合同primary_relation=converges；72sp+1cxnSp；cxn282双端绑定确证；其余17条边全CANDIDATE_D(箭头形状+几何)；四区标题文字明示结构"
 },
 "visual_reading": {
  "focus": "中部BEFFBE大容器231(y58.5-492.8)——双目录初始化主体；粗绿线282跨列斜贯为最强关系视觉",
  "start": "标题→左竖标签230→业务设计区(业务242+价值链→业务操作五层243-247)→信息流三行(254/256→252; 249→257→252; 250/251→253)→持续维护区(261→262→275; 258→260→259→275)→cxn282→差异识别列333/332/334→治理列337/336/338",
  "zones": "标题带(y16-48)/左竖标签(x61.8-162,y58.5-492.8)/业务设计区(y58.5-492.8,x61.8-162)/初始化大容器231(x170-700.9)/持续维护区(x520-700,y143-440)/差异治理双卡(x713.3-925.9,y112.6-485.4)/大括号带(x323/580/816,y负-221)",
  "channels": "小箭头16枚: 355/358(y175行)/356/357/359(y267行)/360/361/362/363(y265行)/364(下箭头rot5400000,y212)/365-367(y170-383三行大16.4x11.8)/368-370(y279-380)；cxn282粗绿(系统表信息249→元数据采集258)",
  "feedback_vs_forward": "前进=左→中列(信息流)与中内下行(261→262→275,258→260→259→275)；差异→治理=右二列(333→337等)；无图形回环；263持续分析需求识别无出箭头(U5)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "左竖标签+业务设计区(230/232/238)", "x": 61.77, "y": 58.5, "w": 100.28, "h": 434.25},
  {"name": "初始化大容器(231)", "x": 169.96, "y": 58.5, "w": 530.89, "h": 434.25},
  {"name": "业务数据目录(252+266-272)", "x": 182.0, "y": 150.0, "w": 165.0, "h": 270.0},
  {"name": "指标目录(253+291-293)", "x": 355.0, "y": 327.0, "w": 113.0, "h": 93.0},
  {"name": "持续维护区(235+258-264/275)", "x": 520.0, "y": 143.7, "w": 180.0, "h": 296.4},
  {"name": "差异治理双卡(239/240)", "x": 713.26, "y": 112.64, "w": 212.68, "h": 372.76},
  {"name": "大括号带(248/345/346)", "x": 323.43, "y": -30.66, "w": 8.19, "h": 279.41},
  {"name": "cxn282粗绿通道", "x": 375.37, "y": 176.84, "w": 1.0, "h": 243.96}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "数据目录的持续运营，支撑\"业务-系统-数仓\"的差异识别及治理", "effect": "无", "non_color_backup": "字号"},
  {"role": "左竖标签(230)", "position": "(61.8,58.5一带竖排)", "container": "左缘", "shape": "文本框", "connect": "全区标识", "color_rgb": "tx1", "text": "数据目录持续运营事项", "effect": "无", "non_color_backup": "竖排标签"},
  {"role": "四区容器(232/231/233+235区)", "position": "(61.77/169.96/713.26,58.5,100.3/530.9/212.7x434.3)", "container": "主体", "shape": "roundRect", "connect": "四区分组", "color_rgb": "232/233=F1F5F8+E8E8E8边；231=BEFFBE+00B900边", "text": "区头234数据目录设计(初始化)/235数据目录持续维护/237差异识别及治理等", "effect": "无", "non_color_backup": "四区底色分组(强)"},
  {"role": "业务设计区内容(242-247)", "position": "232内纵列", "container": "左区", "shape": "roundRect/文本", "connect": "E01-E05左源", "color_rgb": "白卡238+按源", "text": "业务+价值链→业务流程→业务活动→业务任务→业务操作五层+业务信息254/系统255/系统表信息249/业务分析需求250/指标标准化251", "effect": "无", "non_color_backup": "纵列次序"},
  {"role": "双目录(252/253)", "position": "231内(见zones)", "container": "中区", "shape": "roundRect", "connect": "E02/E05/E18终点", "color_rgb": "按源(白底)", "text": "业务数据目录L1~L5(266-268业务侧/271-272系统侧)/指标目录L1~指标（标准定义）(291-293)", "effect": "无", "non_color_backup": "双目录层行(强)"},
  {"role": "持续维护区(261/262/275+258/259/260+263/264)", "position": "235区(x520-700)", "container": "中区右", "shape": "roundRect", "connect": "E06-E10维护流", "color_rgb": "262=E9EEBA(直值)+按源", "text": "业务架构变化→基于方法论更新(L1~L3)→逻辑实体及属性(L4~L5)更新/元数据采集→发现系统变更→系统表推荐挂载/持续分析需求识别+数仓已开发指标关联", "effect": "无", "non_color_backup": "两组维护流纵列"},
  {"role": "粗绿绑定线(cxn282)", "position": "可视路径: 249右缘→258左缘跨列(存储xfrm(375.4,176.8,1.0x244.0)陈旧)", "container": "跨列", "shape": "bentConnector3", "connect": "E11依赖(249→258)双端绑定", "color_rgb": "46AB34 w34925(2.75pt粗)", "text": "无", "effect": "无", "non_color_backup": "全页唯一粗线(强)"},
  {"role": "16小箭头(355-370)", "position": "见channels逐位", "container": "跨区", "shape": "rightArrow(364为下箭头rot5400000)", "connect": "E01-E17(D,形状自语义)", "color_rgb": "46AB34", "text": "无", "effect": "无", "non_color_backup": "箭头方向+夹持位(强)"},
  {"role": "差异识别三框(333/332/334)", "position": "239卡内纵列(y170-395)", "container": "右列", "shape": "roundRect", "connect": "E12/E14/E16终点", "color_rgb": "按源(白卡239内)", "text": "业务系统化差距/系统表入仓差距/指标开发实现差距", "effect": "无", "non_color_backup": "三行纵列"},
  {"role": "治理方向三框(337/336/338)", "position": "240卡内纵列", "container": "右列", "shape": "roundRect", "connect": "E13/E15/E17终点", "color_rgb": "按源(白卡240内)", "text": "系统功能建设规划/数据入仓规划/数仓建设规划", "effect": "无", "non_color_backup": "三行纵列一一对应(强)"},
  {"role": "三大括号(248/345/346)", "position": "(323.4,-30.7/580.6,1.8/816.2,9.3,8.19宽,rot16200000)", "container": "列顶(部分画布外)", "shape": "rightBrace", "connect": "列范围标记(U3)", "color_rgb": "noFill+0D0D0D边w9525 adj0/50000", "text": "无", "effect": "无", "non_color_backup": "括号覆盖(如实含画布外段)"}
 ],
 "rebuild_spec": {
  "bindings": "1条双端: 282(249idx2→258idx2,rot16200000 fH adj1800000)——锚点必须249/258, 可视路径按渲染还原(U1)",
  "d_edges": "E01-E10/E12-E17按16箭头几何；E18按空间并列——均不补线",
  "groups": "0组",
  "unbound_lines": "无(cxn282外全为sp箭头)",
  "special_objects": "16小箭头方向禁改(364为唯一下箭头rot5400000)；三大括号y负值画布外段原样保留(勿裁剪回页内)；262直值E9EEBA独一处"
 },
 "refinement": [
  {"id": "R35-1", "severity": "P0", "location": "16箭头方向编码", "issue": "除cxn282外全部流向由小箭头承载，漏/改向即断流", "fix_for_replica": "逐枚按坐标+rot复原(364下箭头独一枚)", "status": "open"},
  {"id": "R35-2", "severity": "P0", "location": "cxn282锚点", "issue": "xfrm陈旧——按xfrm直绘会画成竖细线，必须按绑定249→258还原可视跨列粗线(U1)", "fix_for_replica": "stCxn/endCxn保留+按源渲染路径绘制", "status": "open"},
  {"id": "R35-3", "severity": "P0", "location": "三差距↔三治理对应", "issue": "业务侧/系统侧/指标侧一一对应(365-367/368-370两列箭头)", "fix_for_replica": "六箭头行对齐复原", "status": "open"},
  {"id": "R35-4", "severity": "P1", "location": "业务分析需求→指标目录无箭头(U2)", "issue": "仅空间并列暗示", "fix_for_replica": "不补箭头；澄清清单", "status": "open"},
  {"id": "R35-5", "severity": "P1", "location": "双目录层级差异", "issue": "业务目录L1~L5与指标目录L1~指标标准定义层级不同", "fix_for_replica": "两目录层行各自原样", "status": "open"},
  {"id": "R35-6", "severity": "P2", "location": "装饰竖条画布外(U3)", "issue": "248/345/346部分y为负", "fix_for_replica": "原生坐标保留", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 cxn282 xfrm陈旧", "disposition": "保持原样", "action": "以绑定为锚, 按可视路径绘制"},
  {"u": "U2 需求→指标目录无箭头", "disposition": "保持原样", "action": "空间并列, 不补造"},
  {"u": "U3 装饰竖条", "disposition": "保持原样", "action": "画布外段保留"},
  {"u": "U4 L1~L3/L4~L5分步更新", "disposition": "图外标注", "action": "下箭头364串联原样, 澄清清单"},
  {"u": "U5 263去向", "disposition": "图外标注", "action": "无出箭头原样"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 1.06,
  "checks": "像素带状diff仅标题带；粗绿线282可视走向/16小箭头/三大括号/双目录渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ p36 运营保障体系（组织/流程/工具三方面, 11图） ============
R["pages"]["p36"] = {
 "schema_check": {
  "adopted": "三方面保障图式：标题3'数据目录运营保障体系'+三大F2F2F2 3D容器(顶横幅2(41.7,42.8,886.5x241.2)+左下4(41.7,286.9,443.0x227.2)+右下5(495.5,286.9,432.3x227.2))+三banner(194明确运营组织与职责00B050 3D(51.5,52.1,866.8x27.4)/195确定运营流程/197运营管理工具线上化)+顶区两图:组织架构图21(89.2,94.0,351.9x176.9)+职责划分表255(556.3,96.9,342.8x173.7)+左下三套流程图(459/101/184,含白框185/186托底)+右下PC端四截图(200/203/205/208)+移动端两截图(217/211)+功能caption(212-215/218/219)",
  "rejected": [
   "把三方面读成线性流程：并列三方面(B misread)",
   "把组织架构图/职责表/流程图/工具截图当可编辑文本拆绘：PICTURE整体保留",
   "给三方面补造cxnSp：0 cxnSp确证",
   "合并或删任一banner/截图/caption",
   "把移动端两图当PC端重复"
  ],
  "reason": "合同primary_relation=converges；21sp+11pic+0cxn；三banner+标题文字明示三方面(E01 CONFIRMED_by_text)；media源刻11张png全同(image33-43)"
 },
 "visual_reading": {
  "focus": "顶横幅2内组织架构图21+职责表255双图并列——'组织与职责'主体；下两容器分载流程图阵与工具截图阵",
  "start": "标题→banner194→组织架构图21(委员会→推进组→9业务域)→职责表255(7角色)→banner195→三套流程图(业务L1-L3/L4-L5/指标)→banner197→PC端四图→移动端两图→caption",
  "zones": "标题带(y16-48)/banner194带(y52.1-79.5)/顶容器2(y42.8-284)/左下容器4(y286.9-514.1)/右下容器5(y286.9-514.1)",
  "channels": "无连接线；通道=三容器分区+banner命名+图内自结构",
  "feedback_vs_forward": "不适用(保障体系并列页)"
 },
 "grayscale_skeleton": {"canvas_pt": "960x540", "zones": [
  {"name": "banner194", "x": 51.45, "y": 52.07, "w": 866.83, "h": 27.4},
  {"name": "顶容器(2)", "x": 41.73, "y": 42.75, "w": 886.5, "h": 241.19},
  {"name": "组织架构图(21)", "x": 89.19, "y": 93.95, "w": 351.86, "h": 176.94},
  {"name": "职责划分表(255)", "x": 556.32, "y": 96.87, "w": 342.83, "h": 173.67},
  {"name": "左下容器(4)+三流程图", "x": 41.73, "y": 286.86, "w": 443.03, "h": 227.2},
  {"name": "右下容器(5)+工具截图", "x": 495.5, "y": 286.86, "w": 432.28, "h": 227.2}
 ]},
 "encoding_table": [
  {"role": "页标题", "position": "(44.22,16.16,773.75x32.35)", "container": "无", "shape": "占位符", "connect": "-", "color_rgb": "tx1继承", "text": "数据目录运营保障体系", "effect": "无", "non_color_backup": "字号"},
  {"role": "三banner(194/195/197)", "position": "(51.45,52.07,866.83x27.4等)", "container": "各区头", "shape": "roundRect", "connect": "E01-E04分解", "color_rgb": "00B050+FFFFFF边", "text": "明确运营组织与职责/确定运营流程/运营管理工具线上化", "effect": "scene3d+sp3d", "non_color_backup": "深绿3D banner(强)"},
  {"role": "三大容器(2/4/5)", "position": "(41.73,42.75 / 41.73,286.86 / 495.5,286.86)", "container": "主体", "shape": "roundRect", "connect": "三方面分区", "color_rgb": "F2F2F2(bg1系)+3D", "text": "无(承载图区)", "effect": "scene3d+sp3d", "non_color_backup": "三分区(强)"},
  {"role": "组织架构图(21)", "position": "(89.19,93.95,351.86x176.94)", "container": "顶区", "shape": "pic", "connect": "E02包含", "color_rgb": "图片原色", "text": "(图内)数据治理委员会→推进组+领域业务对接人→9业务域(供应链与经营计划/品牌传播与营销/商品企划与设计/商品采购/生产制造/零售/人力/财务/信息技术)→各域角色", "effect": "无", "non_color_backup": "架构图形态(强)"},
  {"role": "职责划分表(255)", "position": "(556.32,96.87,342.83x173.67)", "container": "顶区", "shape": "pic", "connect": "E02职责", "color_rgb": "图片原色", "text": "(图内)7角色及职责表", "effect": "无", "non_color_backup": "表格图形态"},
  {"role": "三套流程图(459/101/184+185/186托底)", "position": "左下容器内纵列", "container": "左下", "shape": "pic×3+白框×2", "connect": "E03包含", "color_rgb": "白框185/186=FFFFFF+A6A6A6边", "text": "(图内)业务数据目录运营流程L1-L3/L4-L5/指标目录运营流程", "effect": "无", "non_color_backup": "三图纵列+流程图标题逐字"},
  {"role": "工具截图阵(200/203/205/208/217/211)+caption(212-215/218/219)", "position": "右下容器内", "container": "右下", "shape": "pic×6+文本", "connect": "E04包含", "color_rgb": "图片原色", "text": "(图内)PC端四功能+移动端两功能；caption: 采集/挂载/开发播报/运营日报/业务数据目录/指标数据目录", "effect": "无", "non_color_backup": "截图阵+caption对位"}
 ],
 "rebuild_spec": {
  "bindings": "0条cxn——三方面由banner命名",
  "d_edges": "E01-E04按banner+容器包含——不画线",
  "groups": "0组",
  "unbound_lines": "无",
  "special_objects": "pic×11(image33-43.png, 源刻全同)整体保留禁拆绘；F2F2F2 3D容器×3+00B050 3D banner×3(3D丢失塌平)；185/186白框z序在流程图之下"
 },
 "refinement": [
  {"id": "R36-1", "severity": "P0", "location": "三banner+三方面并列", "issue": "banner是三方面分区的唯一命名载体，流程化或合并即改体系结构", "fix_for_replica": "三banner逐字+三分区原样；零箭头", "status": "open"},
  {"id": "R36-2", "severity": "P0", "location": "11张图片整体性", "issue": "组织架构/职责表/三流程/六截图均为PICTURE——拆绘即引入未OCR内容捏造风险(U1-U3)", "fix_for_replica": "pic原位保留；media字节同源", "status": "open"},
  {"id": "R36-3", "severity": "P1", "location": "3D容器/banner", "issue": "F2F2F2容器与00B050 banner的3D效果", "fix_for_replica": "scene3d+sp3d原样", "status": "open"},
  {"id": "R36-4", "severity": "P2", "location": "caption对位", "issue": "六功能caption与截图对位按就近", "fix_for_replica": "caption位原样", "status": "open"}
 ],
 "b_unknowns_disposition": [
  {"u": "U1 架构图小字", "disposition": "保持原样", "action": "图片保留， 明细澄清清单"},
  {"u": "U2 流程图细节", "disposition": "保持原样", "action": "仅记流程标题"},
  {"u": "U3 工具截图界面文字", "disposition": "保持原样", "action": "仅记caption"}
 ],
 "replica_verification": {
  "verdict": "通过(余标题带)",
  "diff_pct": 0.36,
  "checks": "像素带状diff仅标题带；11图media源刻同名(image33-43.png, slide71/72 rels对账)；三banner/三容器渲染一致",
  "defects": [{"loc": "标题带y22-40", "nature": "占位符降级(粗体丢失)", "fix": "同系统性P0"}]
 }
}

# ============ 证据引用（本轮实际核验记录） ============
R["evidence_refs"] = [
 {"what": "p19-p36源基线18张", "file": "renders/源1_p19-19.png … 源1_p36-36.png", "seen": "逐页阅图核布局结构(六步导航交错/9组网格/三栏/表格/嵌套/四面板/截图阵列/目录×2/枢纽/三列流/三区保障)"},
 {"what": "p19-p36复刻并排18张", "file": "renders/源1全_主控复验/p19_并排.png … p36_并排.png(_png/pg-01..72)", "seen": "逐页像素级带状diff定位: 16页仅标题带y22-40; p27/p33全文字行带; p34另含数仓pic区y254-400"},
 {"what": "p33/p27目录页文字带测量", "file": "_png/pg-65/66, pg-53/54", "seen": "标题区墨量源33.3%vs刻5.5%(粗体丢失); 高亮条左缘/右端meanRGB两版完全相等(7.8,185.2,8.3/213.9,230.2,227.3等)"},
 {"what": "p34数仓pic区XML对账", "file": "build/源1_复刻对照稿.pptx slide67(源)/slide68(刻)", "seen": "blipFill: 源含duotone+srcRect(l5257/t6430/r4267/b5851), 刻含duotone但缺srcRect; media同image21.png; 无重复id; 115形状对齐"},
 {"what": "p25/p31修复项对账", "file": "slide49/50, slide61/62", "seen": "homePlate adj(4054/8122/8122/14924)与pattFill(wdUpDiag×4+adj 9785等8值)源刻逐值一致——曾缺陷已修"},
 {"what": "p26/p24/p36媒体对账", "file": "slide51/52, slide47/48, slide71/72 rels + [Content_Types].xml", "seen": "p26: image25-32(含emf×5)源刻全同+emf已注册; p24: image24.png同; p36: image33-43.png同"},
 {"what": "占位符降级普查", "file": "slide37-72全批", "seen": "18/18页: 源占位符(内容页1个/目录页5个)在刻页全部转为txBox(刻ph=0); layout17 title定义sz1800 b1, layout14/31 idx10定义sz3600 b1"},
 {"what": "辅助脚本(沿用, 本轮只读)", "file": "analysis/C1b_digest.py / C1b_regiondiff.py", "seen": "事实/语义/合同摘要+分块diff(本轮直接以_png重算, 结论一致)"},
]

# ============ C 级未知（复刻后需WPS/作者终验） ============
R["unknowns"] = [
 "占位符→txBox系统性降级(18/18页): 修复路径二选一——恢复<p:ph>链或把layout14/17/31继承样式(sz/b)内联为直值; 修复后p27/p33应降至<0.5%, 其余16页标题带归零",
 "p34 pic9 srcRect(l5257/t6430/r4267/b5851)与p5同根因: 构建器add_picture路径须深拷贝blipFill全节(duotone已保, 补srcRect), 全卷仅此两处",
 "p27/p33高亮条gradFill: 渐变方向/stop在LibreOffice渲染两版像素一致, WPS原生呈现待D阶段目检终验",
 "p35 cxn282: xfrm陈旧已按绑定+可视路径处置, WPS中原生重路由行为待验",
 "p24/p26/p36图片小字未OCR明细: 复刻保留图片即可, 若需可编辑化须作者提供原图文本(澄清清单)",
 "p34 cxn86无绑定大回环/69仅起点: 语义未明, 按几何原样, WPS原生锚点复核建议D阶段进行",
 "各页文字级版式(字号/字重/行距): A/B未提供逐run属性, 复刻以源pptx文本属性为准逐字复原(与1a批同结论)",
]

# ============ 复刻核验（全局汇总, 03:19稿+03:31冻结渲染） ============
R["replica_verification"] = {
 "object": "build/源1_复刻对照稿.pptx 之刻页(页位2N)，逐页记录在各页 replica_verification 字段",
 "diff_pct_field_note": "各页 replica_verification.diff_pct 为本轮像素复测(阈值>24灰度), 与官方指标.json 相差≤0.04个百分点(如p31 0.52 vs 0.50)",
 "method": ("逐页像素级带状diff(行/列轮廓定位差异带, 阈值24灰度) + 关键区域裁剪取样(高亮条/pic区/标题墨量) "
            "+ XML对账(占位符计数/blipFill子元素/adj值/重复id/media清单, 经zipfile+lxml读03:19稿) "
            "+ 指标.json(03:31冻结)对照；先例已修项(表格深拷贝/嵌套组/emf/duotone/homePlate adj/pattFill adj)逐项复扫确认"),
 "batch_findings": {
  "评审基准": {"deck": "build/源1_复刻对照稿.pptx mtime 2026-10-18 03:19", "renders": "renders/源1全_主控复验/ 指标.json mtime 03:31(冻结)", "note": "早期分片评审基于01:44/02:05快照的batch_hook结论中, p3/p6/p31/p34(duotone/重复id)/p25(adj)/表格克隆等缺陷在本稿已全部修复——本轮逐项验证通过"},
  "修复验证_表格克隆页": {"pages": "p29=0.55% / p30=0.25% / p32=0.78% / p21=0.41%", "former": "82.31/17.65/13.54/(p21同批高危)", "conclusion": "graphicFrame深拷贝修复确认——四页像素diff均仅剩标题带, 表格内容零差异"},
  "修复验证_其他曾修项": {"p25": "homePlate×4 adj(4054/8122/8122/14924)逐值回填确认", "p31": "pattFill wdUpDiag×4+adj(9785等8值)确认(曾8.75%→0.52%)", "p26": "emf×5保真+content-type注册确认", "p34": "duotone×2保留+嵌套组无重复id确认(曾缺陷均消)"},
  "存活缺陷_P0_系统性": {
   "issue": "占位符→txBox降级(18/18页, 刻ph=0/源ph=1或5)",
   "evidence": "源slide53/65标题为<p:ph type=body idx=10>继承layout14/31的sz3600 b1; 刻slide54/66为txBox无ph→LibreOffice按默认渲染非粗体(标题墨量33.3%→5.5%实测); layout17 title(sz1800 b1)同理",
   "impact": "p27=3.73%/p33=3.81%(全批Top2指标的全部根因——高亮条本身像素级一致); 其余16页各贡献~0.25-0.9%标题带",
   "fix": "复刻sp保留<p:ph type/idx>(首选)或把继承sz/b内联为直值; 修后全批除p34外应全部降至<0.5%"
  },
  "存活缺陷_P0_单点": {
   "issue": "p34 pic9丢失<a:srcRect l=5257 t=6430 r=4267 b=5851/>",
   "evidence": "源slide67 blipFill含srcRect, 刻slide68无(duotone已在); 数仓示意图显示全图而非裁切窗, 区域块diff至65%(y340-400带最强)",
   "impact": "p34=2.28%中的约1.9个百分点",
   "fix": "blipFill整节深拷贝补srcRect(与p5同根因同修法, 全卷仅两处)"
  },
  "低危记录": {"p28": "cxn74 bentConnector4→3与70/71/73 straightConnector1→line的prst降级(视觉等价, P2)", "p35": "cxn282按绑定+可视路径在位"}
 },
 "pages_verdicts": {k: v["replica_verification"]["verdict"] for k, v in R["pages"].items()},
 "note": "D阶段仍需: ①全量cxn绑定三属性(stCxn/endCxn/idx)对账(本批绑定集中在p23/p28/p34/p35) ②gradFill/pattFill/style继承色WPS原生目检 ③两P0修复后重渲染复测指标"
}

# ============ 汇总统计 ============
def _count():
    sch = {}
    p0 = p1 = p2 = roles = 0
    disp = {}
    for k, pg in R["pages"].items():
        for r in pg["refinement"]:
            if r["severity"] == "P0": p0 += 1
            elif r["severity"] == "P1": p1 += 1
            else: p2 += 1
        roles += len(pg["encoding_table"])
        for b in pg["b_unknowns_disposition"]:
            disp[b["disposition"]] = disp.get(b["disposition"], 0) + 1
    return p0, p1, p2, roles, disp

_p0, _p1, _p2, _roles, _disp = _count()
_schema = {
 "六步示例图式（nav交错+分组/三栏/表格/模板卡/双线分派/图片主体）": ["p19", "p20", "p21", "p22", "p23", "p24"],
 "过程方法图式（四段homePlate面板+编号圈+模板带）": ["p25"],
 "模板展示图式（8截图阵列2x4, 5emf+3png）": ["p26"],
 "目录/章节导航图式（03/04章游标）": ["p27", "p33"],
 "结构图式（分层包含+11条绑定cxn+黄示例线）": ["p28"],
 "模板定义图式（三表12/5/4列）": ["p29"],
 "要素拆解图式（四层嵌套公式+九要素表）": ["p30"],
 "原则表图式（四行AND+ pattFill反例格）": ["p31"],
 "样例表图式（10对命名+参考标签）": ["p32"],
 "枢纽全景图式（业务-系统-数仓流转+三色线+触点）": ["p34"],
 "持续运营图式（四区三列流+16箭头+粗绿绑定线）": ["p35"],
 "保障体系图式（三banner+11图分区）": ["p36"],
}
R["summary_counts"] = {
 "pages": 18,
 "encoding_roles_total": _roles,
 "refinement": {"P0": _p0, "P1": _p1, "P2": _p2, "total": _p0 + _p1 + _p2},
 "b_unknowns_disposition": _disp,
 "schema_distribution": _schema,
 "replica_diff_pct": {"p19": 0.44, "p20": 0.39, "p21": 0.41, "p22": 0.42, "p23": 0.43, "p24": 0.34, "p25": 0.90, "p26": 0.70,
                      "p27": 3.73, "p28": 0.27, "p29": 0.55, "p30": 0.25, "p31": 0.52, "p32": 0.78, "p33": 3.81, "p34": 2.28, "p35": 1.06, "p36": 0.34},
 "p0_per_page": {k: sum(1 for r in pg["refinement"] if r["severity"] == "P0") for k, pg in R["pages"].items()},
 "p0_top5_pages": ["p34", "p19", "p20", "p21", "p25", "p28", "p35"],
}

with open(f"{W}/analysis/C_源1b_visual_review.json", "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print("written C_源1b_visual_review.json")
print("pages:", len(R["pages"]), "| roles:", _roles, "| P0/P1/P2:", _p0, _p1, _p2, "| disp:", _disp)
for k in sorted(R["pages"], key=lambda s: int(s[1:])):
    print(k, R["pages"][k]["replica_verification"]["verdict"], R["pages"][k]["replica_verification"]["diff_pct"])
