#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三波语义化：P2目录动线/P5真根因树/P9连线修复/P12演进域/P18资产挂接图/P20泳道/P22辐射修复/P23中心辐射/P26三路汇聚"""
import sys, math; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from rebuild_semantic import zone, anchor, node, edge, p4_v2, p10_v2, p11_v2, p15_v2, p16_v2, p17_v2, p24_v2
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import build_p01_07 as b1, build_p08_12 as b2, build_p13_20 as b3, build_p21_28 as b4

# ============ P2 目录（动线+游标+关键词节点） ============
def p2_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "今天回答五个问题", "从立项论证到落地路线——AI 数据资产目录方法论全景", "目录 02")
    items = [("01", "为什么现在必须建", "消费主体之变 · 四难与四笔账 · 品牌大脑解法 · 为什么是现在", "P3", ["范式转移", "两个统一"]),
             ("02", "建一个什么样的目录", "五层结构 L1-L5 · 三套目录关系 · 与存量 V1.0 绝不重建", "P8", ["291 工位", "三套目录"]),
             ("03", "目录怎么编织出来", "五阶段×十步 · L3 识别双法 · L4/L5 挂接 · 七维质量门禁", "P13", ["六判定", "对账闭合"]),
             ("04", "建完怎么管、怎么证活", "治理三板斧 · 消费遥测 · 与工作台/知识库/数字员工的关系", "P21", ["三板斧", "六载体"]),
             ("05", "需要各位领导拍什么板", "必问五题速答 · 三个最小行动 · 一句话带走", "P25", ["五题速答", "三件事"])]
    y = 114
    for i, (no, name, sub, pg, kws) in enumerate(items):
        c = s.rect(32, y, 860, 60, f"toc_{i}", rnd=0.10); grad(c)
        if i == 0:
            s.rect(32, y, 4, 60, f"toc_cur_{i}", fill=BRAND)
        t = s.rect(50, y + 8, 58, 44, f"toc_no_{i}"); box(t, [(no, 21, True, AMBER if i == 0 else C("6AC464"))])
        t = s.rect(114, y + 6, 420, 24, f"toc_nm_{i}"); box(t, [(name, 14.5, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(114, y + 32, 500, 20, f"toc_sb_{i}"); box(t, [(sub, 9.5, False, GRAY)], PP_ALIGN.LEFT)
        for j, kw in enumerate(kws):
            k = s.rect(624 + j * 74, y + 17, 68, 24, f"toc_kw_{i}_{j}", fill=WHITE, line=C("A8DFA0"), rnd=0.3)
            box(k, [(kw, 8, True, LGREEN)])
        t = s.rect(800, y + 17, 76, 26, f"toc_pg_{i}"); box(t, [(pg, 11, True, LGREEN)])
        if i < 4:
            s.line(78, y + 60, 78, y + 72, f"toc_ln_{i}", C("92D050"), 1.4, arrow=True)
        y += 72
    b = hband(s, 32, 470, 896, 22, "toc_band")
    t = s.rect(48, 472, 860, 18, "toc_bt")
    box(t, [("汇报动线沿五个问题递进；约 30 分钟 + 答疑——请领导重点拍板：三目录架构路径（P10-12）· 试点域与资源（P20）", 9, False, GRAY)], PP_ALIGN.LEFT)
    strip_styles(slide)

# ============ P5 真根因树（根→四难→六根因 叶） ============
def p5_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "AI 用数据有四难，每难都是一笔正在发生的账",
                "真根因树：根在上、难在中、因在叶；底部四笔账——隐性但真实", "① 时代之问 5/28", 118)
    root = node(s, 380, 108, 200, 40, "tree_root", [("AI 用不好企业数据", 13, True, WHITE)], fill=C("008B00"))
    t = s.rect(588, 116, 120, 24, "tree_rn", fill=WHITE, line=AMBER, lw=1.2, rnd=0.4)
    box(t, [("病根在目录", 9.5, True, C("BF8500"))])
    DIFF = [("找不到", "只描述技术形态", 62), ("读不懂", "只管事实不管事理", 288), ("调不通", "要的数调不上来", 514), ("管不住", "权限/质量无门槛", 740)]
    for i, (n, d, x) in enumerate(DIFF):
        node(s, x, 180, 158, 44, f"dfn_{i}", [(n, 11.5, True, LGREEN), (d, 7.5, False, GRAY)])
        s.line(x + 79, 148 if abs(x + 79 - 480) < 90 else 148, x + 79, 180, f"dfe_{i}", C("46AB34"), 1.1, arrow=True)
        s.line(480, 148, x + 79, 158, f"dfe2_{i}", C("92D050"), 0.9)
    LEAF = [("事理缺位", 1), ("语义碎片化", 0), ("知识流失", 1), ("载体错配", 0), ("运营缺位", 3), ("闭环断裂", 2)]
    leaf_pos = [(62, 1), (62+170, 1), (288+0, 1), (514+0, 1), (740, 1), (740, 1)]
    LP = [(48, 252), (218, 252), (274, 252), (500, 252), (726, 252), (726+0, 252)]
    lp2 = [(48, 252), (218, 252), (300, 252), (526, 252), (668, 252), (838, 252)]
    for i, ((nm, parent), (x, y)) in enumerate(zip(LEAF, lp2)):
        node(s, x, y, 132, 34, f"lf_{i}", [(f"根因{i+1} · {nm}", 9, False, INK)], fill=WHITE, line=C("CDDFC8"))
        px = DIFF[parent][2] + 79
        s.line(px, 224, x + 66, 252, f"lfe_{i}", C("92D050"), 0.9)
    t = s.rect(32, 300, 500, 18, "acct_t"); box(t, [("不建的账——隐性但真实（“3 个月→2 周”系 CTQ 目标值）", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    ACCT = [("时间账", "80% 时间", "在找数据、对语义（客户原声）"), ("周期账", "3 个月 → 2 周", "场景就绪：目标值非实测"),
            ("口径账", "定义打架", "“高价值会员”两库不一致"), ("风险账", "越权敞口", "AI 野蛮生长的合规风险")]
    for i, (n, v, d) in enumerate(ACCT):
        x = 32 + i * 224
        c = s.rect(x, 324, 212, 96, f"ac_{i}", rnd=0.08); grad(c)
        t = s.rect(x + 12, 332, 188, 18, f"acn_{i}"); box(t, [(n, 10.5, True, LGREEN)])
        t = s.rect(x + 12, 354, 188, 26, f"acv_{i}"); box(t, [(v, 13, True, C("BF8500") if i == 0 else INK)])
        t = s.rect(x + 12, 382, 188, 30, f"acd_{i}"); box(t, [(d, 8.5, False, GRAY)])
    qc = s.rect(32, 432, 896, 40, "p5_q", fill=PALE2, rnd=0.08)
    t = s.rect(48, 438, 864, 28, "p5_qt")
    box(t, [("六根因全部落在“架构设计 + 运营机制”可控范围——这是立项必要性的根因证明；且与本体成熟度无关，AI 应用越多痛越烈", 9.5, True, INK)], PP_ALIGN.LEFT)
    src_note(s, "出处：研究方案 L42/L70-81（根因树）｜ 战略研判 L29-32 ｜ 五方向 L293", y=478)
    strip_styles(slide)

# ============ P9 v3（连线修复版：嵌套容器+工位解剖） ============
def p9_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五层结构：10 条价值链 → 291 个任务锚点 → 四类资产 → 五类细粒度",
                "左：层级嵌套（容器即归属）；右：一个“工位”的节点解剖（连线即挂载）", "② 总体架构 9/28", 118)
    zone(s, 32, 112, 470, 350, "n_l1", C("E1F3E0"), "L1 主题域分组 · 10 条价值链（继承流程架构）", C("2A669B"))
    zone(s, 52, 148, 430, 296, "n_l2", C("E8F6E3"), "L2 主题域 · 61 个业务模式（60 有锚 + 9.11 零锚注记）", C("2A669B"))
    zone(s, 72, 184, 390, 240, "n_l3", WHITE, "L3 任务锚点 · 291 个 ★核心层", LGREEN)
    s.rect(72, 184, 390, 2.5, "n_l3acc", fill=BRAND)
    for i, (nm, d) in enumerate([("1.1-A01 开关店价值评估", "预算域"), ("2.2-A04 数据洞察与分析", "企划域"),
                                 ("4-04 补货建议", "供应链域"), ("10.3 域内 IT 任务", "科技域")]):
        x = 88 + (i % 2) * 186; y = 226 + (i // 2) * 56
        node(s, x, y, 176, 44, f"n3_{i}", [(nm, 8.5, True, INK), (d, 7.5, False, GRAY)])
    t = s.rect(88, 342, 360, 15, "n3m"); box(t, [("…… 共 291 个，域内按业务价值流排序", 8, False, GRAY)], PP_ALIGN.LEFT)
    node(s, 88, 362, 358, 48, "n_l4", [("L4 可实例化管理单元", 10.5, True, LGREEN), ("四类资产挂接：训｜事｜理｜推", 8.5, False, INK)], fill=C("F1F5F8"))
    t = s.rect(100, 400, 334, 14, "n_l5"); box(t, [("L5 细粒度：字段 / Chunk / Triple / 单条语义 / 推理实例", 7.5, False, GRAY)])
    t = s.rect(520, 108, 408, 20, "ws_t"); box(t, [("一个“工位”长什么样 —— 1.1-A01 节点解剖", 12, True, LGREEN)], PP_ALIGN.LEFT)
    node(s, 628, 134, 192, 46, "ws_hub", [("任务锚点 1.1-A01", 12, True, WHITE), ("开关店价值评估", 8.5, False, C("E8F6E3"))], fill=C("008B00"))
    AN = [("训", "预测训练集 SFT/COT", "1:1", 522, 198), ("事", "POS 交易+库存 · 引用分析侧", "N:M", 726, 198),
          ("理", "评估指标本体 L2 · H2 留人", "1:1", 522, 272), ("推", "评分+判定+报告 · 逐项确认", "1:1", 726, 272)]
    for i, (n, d, m, x, y) in enumerate(AN):
        c = s.rect(x, y, 192, 64, f"wcard_{i}", fill=C("F7FBF5"), line=C("CDDFC8"), rnd=0.10)
        anchor(s, x + 30, y + 32, 38, f"wa_{i}", n, fill=WHITE, line=C("6AC464"), tc=LGREEN, fs=12)
        t = s.rect(x + 56, y + 8, 128, 20, f"wn_{i}"); box(t, [(f"{m}", 9.5, True, LGREEN if m == "1:1" else C("BF8500"))], PP_ALIGN.LEFT)
        t = s.rect(x + 56, y + 30, 130, 30, f"wd_{i}"); box(t, [(d[:15], 7.5, False, INK)], PP_ALIGN.LEFT)
        sx = x + 96
        edge(s, sx, y, 724 - 40 + i * 14, 180, f"we_{i}", m, C("46AB34") if m == "1:1" else C("BF8500"), 1.1,
             dash=None if m == "1:1" else "dash", lab_dy=-9, lab_w=38)
    b = hband(s, 520, 352, 408, 66, "ws_band")
    t = s.rect(536, 360, 380, 50, "ws_bt")
    box(t, [("挂载语义（连线即关系）", 10, True, LGREEN),
            ("实线 1:1 = 专属归属（训/理/推）｜ 虚线 N:M = 引用不搬迁（事）", 8.5, False, INK),
            ("红线锚（H1/H2）：事理强制 L2 本体 + 终端执行留人", 8.5, False, INK)], PP_ALIGN.LEFT)
    t = s.rect(520, 428, 408, 22, "ws_rhythm"); box(t, [("层级节奏：L1/L2 按年 · L3 按季 · L4/L5 按 T+1", 9, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：定稿五列表 L3/L9 ｜ L3 概念解构 L25-26", y=480)
    strip_styles(slide)

# ============ P12 V1.0 演进域（升级不重建图） ============
def p12_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "与存量 V1.0 目录：绝不重建，L1/L2 完全继承",
                "左：升级演进图（存量域 → 三目录架构域，继承线穿越）；右：四条保障", "② 总体架构 12/28", 118)
    zone(s, 32, 112, 260, 250, "v_old", BLUE_BG, "V1.0 存量三级目录", BLUE_LBL, "作业目录底座")
    for i, nm in enumerate(["L1 数据域", "L2 主题域", "L3 数据层（七类）"]):
        node(s, 52, 166 + i * 58, 220, 46, f"vo_{i}", [(nm, 10.5, True, BLUE_LBL), (["原样保留", "原样保留", "原样保留"][i], 8, False, GRAY)], fill=WHITE, line=C("B5D1EB"))
    zone(s, 380, 112, 548, 250, "v_new", PALE2, "三目录架构（新增 AI 目录=第三套）", LGREEN, "L1/L2 同源拉通")
    node(s, 402, 166, 240, 46, "vn_ai", [("AI 数据资产目录（新）", 10.5, True, LGREEN), ("五层 L1-L5 · 291 任务锚点", 8, False, GRAY)], fill=WHITE, line=C("A8DFA0"), lw=1.2)
    node(s, 664, 166, 240, 46, "vn_op", [("作业目录底座（升级）", 10.5, True, BLUE_LBL), ("存量三级 · 不改层级", 8, False, GRAY)], fill=WHITE, line=C("B5D1EB"))
    node(s, 402, 224, 240, 46, "vn_an", [("分析目录（既有规划）", 10.5, True, C("52616B")), ("以数据平台团队规划为准", 8, False, GRAY)], fill=WHITE, line=C("CDDFC8"))
    node(s, 664, 224, 240, 46, "vn_dw", [("数仓七层 = “存”的架构", 10.5, True, C("52616B")), ("目录 = “管”的架构，各管一段", 8, False, GRAY)], fill=WHITE, line=C("CDDFC8"))
    ar = s.add(MSO_SHAPE.RIGHT_ARROW, 296, 200, 76, 30, "v12_up"); solid(ar, C("6AC464"))
    box(ar, [("升级", 10, True, WHITE), ("不重建", 9, False, WHITE)])
    edge(s, 272, 189, 402, 189, "v12_e1", "L1 原样继承", C("46AB34"), 1.3, dash="dash", lab_dy=-12, lab_w=78)
    edge(s, 272, 247, 402, 247, "v12_e2", "L2 原样继承", C("46AB34"), 1.3, dash="dash", lab_dy=-12, lab_w=78)
    t = s.rect(402, 282, 502, 40, "v12_note", fill=WHITE, line=C("CDDFC8"), rnd=0.1)
    box(t, [("跨目录树拉通：AI 目录 L1/L2 与作业/分析侧一致——登记一次、归属一方、术语一套", 8.5, False, INK)], PP_ALIGN.LEFT)
    band = s.rect(32, 380, 896, 38, "p12_sl", fill=C("008B00"), rnd=0.10)
    box(band, [("固定话术：“流程五层、目录五层、AI 部署在流程 L4、登记在目录 L3”", 13, True, WHITE)])
    t = s.rect(32, 422, 896, 16, "p12_sln"); box(t, [("——防“你的 L3 和季总的 L4 撞名”评审质疑的标准应答（季总分析 B1）", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    qc = s.rect(32, 442, 896, 38, "p12_re", fill=PALE2, rnd=0.08)
    t = s.rect(48, 448, 864, 26, "p12_req")
    box(t, [("定心丸：V1.0 三年治理成果升级为底座，登记过的资产一条不作废；“推倒重来”是伪命题", 10, True, INK)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 Q1:96 / Q7:107 / Q8:108 ｜ 三套.md:114", y=476)
    strip_styles(slide)

# ============ P18 L4/L5 挂接图（锚点+四资产+L5三层节点图） ============
def p18_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L4 四类资产挂接 + L5 五类细粒度：连线即映射，锚点即锚",
                "以 4-04 补货建议为例：实线 1:1 专属 · 虚线 N:M 引用；L5 按资产实态选择", "③ 编织方法 18/28", 118)
    hub = node(s, 404, 130, 200, 50, "a_hub", [("锚点 4-04 补货建议", 12.5, True, WHITE), ("H1 红线 · 自动下单留人", 8.5, False, C("E8F6E3"))], fill=C("008B00"))
    AS = [("训", "预测训练集 · SFT/COT", "1:1", "不设也要写明原因", 60, 208, C("D3F0CE")),
          ("事", "POS 交易 + 库存表[引用分析侧]", "N:M", "引用不搬迁 · 源目录归属不变", 271, 208, C("FFF0CC")),
          ("理", "补货控制规则 · L2 本体", "1:1", "红线强制 L2 + 执行留人", 545, 208, C("A8DFA0")),
          ("推", "补货建议[确认区逐项]", "1:1", "摘要抽检/逐项/强制人审", 756, 208, C("6AC464"))]
    for i, (n, d, m, note, x, y, col) in enumerate(AS):
        node(s, x, y, 144, 64, f"as_{i}", [(f"{n} ｜ {m}", 10.5, True, LGREEN if m == "1:1" else C("BF8500")), (d[:15], 8, False, INK)], fill=WHITE, line=C("A8DFA0"))
        edge(s, x + 72, y, 504 + (i - 1.5) * 44, 180, f"ase_{i}", m, C("46AB34") if m == "1:1" else C("BF8500"),
             1.2, dash=None if m == "1:1" else "dash", lab_dy=-14, lab_w=42)
        t = s.rect(x, y + 66, 144, 26, f"asn_{i}"); box(t, [(note[:17], 7.5, False, GRAY)])
    # L5 层
    s.line(504, 180, 504, 130, "a_hub_ln", C("008B00"), 1.4)
    t = s.rect(32, 302, 300, 20, "l5_t"); box(t, [("L5 细粒度 · 按资产实态选择（连线即拆解）", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    L5 = [("字段", "结构化表", "店-SKU 周销序列", 46), ("Chunk", "文档/图像", "趋势报告语料块", 220),
          ("Triple", "图谱", "补货规则三元组", 394), ("单条语义", "29 句话", "口径/规则句", 568), ("推理实例", "模型输出", "单次建议记录", 742)]
    for i, (n, src_, eg, x) in enumerate(L5):
        node(s, x, 330, 168, 56, f"l5n_{i}", [(f"{n} ← {src_}", 10, True, LGREEN), (eg[:12], 7.5, False, GRAY)], fill=C("F7FBF5"), line=C("CDDFC8"))
        s.line(x + 84, 330, 504 + (i - 2) * 30, 302, f"l5e_{i}", C("92D050"), 0.9)
    # 四段式语法条
    t = s.rect(32, 400, 420, 20, "syn_t"); box(t, [("L4 表达式语法（≤120 字，291 锚通用）", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    syn = s.rect(32, 424, 896, 40, "syn_bar", fill=C("F1F5F8"), rnd=0.08)
    box(syn, [("训-预测训练集 ｜ 事-POS交易表+库存表[引用分析侧] ｜ 理-补货规则 L2 本体[H1 自动下单留人] ｜ 推-补货建议[确认区逐项]", 10.5, True, INK)])
    t = s.rect(32, 464, 896, 14, "syn_n"); box(t, [("完成标准：四类要素零缺失（含“不设+原因”负要素）｜ N:M 共享链显性标注 ｜ 红线锚事理全 L2", 8, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L90-102/L158-162/L96-98 ｜ 定稿五列表 L3/L35-38 ｜ 粒度研究 L122-163", y=476)
    strip_styles(slide)

# ============ P20 泳道（角色×投入 + 三姿势路径 + W1-W6 时间轴） ============
def p20_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五角色 3 人起步，三种启动姿势，6 周冲刺出对比数据",
                "上：角色泳道（投入量即徽章）；中：三姿势三条路径；下：W1-W6 真时间轴", "③ 编织方法 20/28", 118)
    ROLES = [("目录架构师", "1-2 人 · 主责"), ("业务专家", "30 分钟 × 2-3 次"), ("数据 Owner", "一次性 30 分钟"),
             ("AI 工程师", "1-2 人 · 协作"), ("域 Owner", "一封邮件级别")]
    for i, (n, cost) in enumerate(ROLES):
        x = 32 + i * 180
        c = s.rect(x, 108, 168, 60, f"rl_{i}", fill=PALE2 if i in (0, 3) else C("FFF0CC"), rnd=0.08)
        t = s.rect(x + 12, 114, 144, 22, f"rln_{i}"); box(t, [(n, 10.5, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(x + 12, 138, 144, 22, f"rlc_{i}"); box(t, [(cost, 8.5, True, INK)], PP_ALIGN.LEFT)
        if i < 4:
            s.line(x + 168, 138, x + 180, 138, f"rll_{i}", C("CDDFC8"), 0.75)
    # 三姿势三路径
    t = s.rect(32, 180, 300, 20, "st_t"); box(t, [("三种启动姿势（路径长度=周期）", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    PATHS = [("全量编织", "按域推进 · 精度最高（有 L4）", 420, C("46AB34")), ("快速最小版", "1 域走完五阶段 · 2-4 周出成果", 300, C("6AC464")), ("存量校准版", "用例当草案 · 反向补判定", 220, C("92D050"))]
    for i, (n, d, ln, col) in enumerate(PATHS):
        y = 208 + i * 40
        t = s.rect(32, y, 110, 30, f"pn_{i}"); box(t, [(n, 9.5, True, INK)], PP_ALIGN.LEFT)
        ar = s.add(MSO_SHAPE.RIGHT_ARROW, 148, y + 7, ln, 16, f"pa_{i}"); solid(ar, col)
        t = s.rect(152 + ln, y + 2, 240, 26, f"pd_{i}"); box(t, [(d, 8.5, False, GRAY)], PP_ALIGN.LEFT)
    # W1-W6 时间轴（真轴）
    t = s.rect(500, 180, 428, 20, "w_t"); box(t, [("首个试点：指标异动归因 · 6 周冲刺", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    s.line(512, 250, 916, 250, "w_axis", C("46AB34"), 1.6, arrow=True)
    WS = [("W1", "选题打分"), ("W2", "专家填空"), ("W3", "成稿演练"), ("W4", "接数登记"), ("W5", "试运行"), ("W6", "复盘·出对比")]
    for i, (w, d) in enumerate(WS):
        x = 512 + i * 67
        s.rect(x - 4, 246, 9, 9, f"wpt_{i}", fill=C(STAGE[i] if i < 5 else "008B00"), rnd=0.5)
        t = s.rect(x - 22, 218, 62, 24, f"wl_{i}"); box(t, [(w, 10, True, INK)])
        t = s.rect(x - 30, 262, 78, 26, f"wd_{i}"); box(t, [(d, 7.5, False, GRAY)])
    fl = s.add(MSO_SHAPE.ISOSCELES_TRIANGLE, 902, 230, 14, 12, "w_flag"); solid(fl, C("008B00"), None); fl.rotation = 90
    kc = s.rect(500, 300, 428, 74, "p20_k", fill=PALE2, rnd=0.07)
    t = s.rect(514, 308, 400, 58, "p20_kt")
    box(t, [("W6 交付三件：方法论 v1.1 ＋“有/无目录”对比数据＋第二锚点计划", 9.5, True, INK),
            ("六十分原则：“第一个 L3 六十分万岁——跑通方法比完美重要”", 9.5, True, LGREEN),
            ("FDE 验收：“平台外补表消失率”——群里“拉个表”消失越快越成功", 9, False, GRAY)], PP_ALIGN.LEFT)
    b = hband(s, 32, 390, 896, 26, "p20_band")
    t = s.rect(48, 393, 850, 20, "p20_b")
    box(t, [("启动承诺：不用立项、不用买平台——下周一就能启动（自建轻量 + MCP 标准 + 可导出反锁定；“选可靠而非聪明”）", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L20-27/L232-236 ｜ 实施指南 L85-129 ｜ 季总分析 L68/L134-135", y=426)
    strip_styles(slide)

# ============ P22 v3（辐射修复：精确切点） ============
def p22_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录是任务-Agent-Skill-API 链路的注册与路由层",
                "枢纽辐射图：边标签即注册关系；外环即链路流向；虚线回弧即价值回流", "④ 治理与行动 22/28", 118)
    hc, vc, r = 480, 244, 58
    anchor(s, hc, vc, 116, "hub", "目录", fill=C("008B00"), line=C("008B00"), tc=WHITE, fs=19)
    t = s.rect(548, 232, 156, 24, "hubsub"); box(t, [("注册 · 路由 · 治理 · 计量", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    SAT = [("任务", "L3 登记任务锚点", "登记", 200, 156, "se"), ("Agent", "节点的外壳字段", "外壳", 760, 156, "sw"),
           ("Skill", "数据类 Skill 契约 → L4", "契约", 200, 336, "sw"), ("API", "绑定类型 = L4 挂接属性", "绑定", 760, 336, "se")]
    for i, (n, d, lab, x, y, corner) in enumerate(SAT):
        node(s, x - 86, y - 30, 172, 60, f"st_{i}", [(n, 12, True, LGREEN), (d[:17], 8, False, GRAY)], fill=PALE2, line=C("A8DFA0"), lw=1.1)
        # 起点=节点朝枢纽一角，终点=枢纽圆周
        sx = x + (86 if corner == "se" else -86); sy = y + (-30 if y < vc else 30)
        dx, dy = sx - hc, sy - vc; L = math.hypot(dx, dy)
        ex, ey = hc + dx / L * r, vc + dy / L * r
        edge(s, sx, sy, ex, ey, f"se_{i}", lab, C("46AB34"), 1.3, lab_dy=-14, lab_w=42)
    top = s.add(MSO_SHAPE.RIGHT_ARROW, 300, 122, 360, 15, "rg_t"); solid(top, C("D3F0CE"), C("46AB34"), 1.0)
    box(top, [("链路流向：任务 → Agent → Skill → API（货品 AI 助理退厂场景过万次）", 8.5, True, C("2A669B"))])
    bot = s.add(MSO_SHAPE.LEFT_ARROW, 300, 385, 360, 15, "rg_b"); solid(bot, C("E1F3E0"), C("46AB34"), 1.0)
    box(bot, [("MCP 标准接口（2023 底单点难解 → MCP 后重启）", 8.5, True, C("2A669B"))])
    s.line(hc, 302, hc, 385, "ret", C("008B00"), 1.6, dash="dash", arrow=True)
    t = s.rect(492, 330, 148, 28, "rett"); box(t, [("推理结果回流", 8.5, True, LGREEN), ("确认后转化源侧资产", 7.5, False, GRAY)], PP_ALIGN.LEFT)
    qb = hband(s, 32, 424, 896, 28, "p22_b")
    t = s.rect(48, 428, 760, 20, "p22_q")
    box(t, [("“目录让 230 个 Skill 找到该调什么数、按什么规则调”——汇报标准话术（季总分析 L81）", 11, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 T18 L33 / B2 L67/L81 ｜ 粒度研究 L16/L23", y=460)
    strip_styles(slide)

# ============ P23 中心辐射六载体 ============
def p23_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录不替代任何载体：六个“你天天用的”，连线即关系",
                "中心辐射：目录供语义，载体管交互——每条边标签一句话，口径已标注", "④ 治理与行动 23/28", 118)
    hc, vc = 480, 268
    anchor(s, hc, vc, 104, "c_hub", "AI 目录", fill=C("008B00"), line=C("008B00"), tc=WHITE, fs=15)
    t = s.rect(414, 326, 132, 24, "c_sub"); box(t, [("供语义 · 管注册", 8.5, False, C("E8F6E3"))])
    CS = [("工作台/群", "审批在群·操作在群·数据在群", "供任务语义〔推导〕", 190, 150),
          ("知识库", "文档治理=RAG 数据治理", "Chunk 入 L5〔原文〕", 480, 138),
          ("技能库 Skill", "230 个 Skill 取数契约", "契约登记 L4〔转译〕", 770, 150),
          ("数字员工 Agent", "执行外壳 · 权限更严三件套", "按任务不按 Agent〔转译〕", 190, 372),
          ("岗位角色", "三 Owner 守三套目录", "人人三选一〔归纳〕", 480, 392),
          ("报表/指标", "反复看的报表=决策点", "指标即关注清单〔原文〕", 770, 372)]
    for i, (n, d, lab, x, y) in enumerate(CS):
        node(s, x - 92, y - 28, 184, 56, f"cv_{i}", [(n, 10.5, True, LGREEN), (d[:16], 8, False, INK)], fill=PALE2, line=C("A8DFA0"), lw=1.0)
        t = s.rect(x - 88, y + 30, 176, 15, f"cvs_{i}"); box(t, [(lab, 7, False, C("BF8500"))])
        dx, dy = x - hc, y - vc; L = math.hypot(dx, dy)
        edge(s, x + (-92 if x > hc else 92) * (1 if x != hc else 0) or x, y + (-28 if y > vc else 28) * (1 if y != vc else 0) or y,
             hc + dx / L * 52, vc + dy / L * 52, f"ce_{i}", None, C("46AB34"), 1.1, dash="dash", lab_dy=0, lab_w=8)
    b = hband(s, 32, 432, 896, 26, "p23_b")
    t = s.rect(48, 435, 860, 20, "p23_bt")
    box(t, [("诚实声明：“数字员工/技能库”为口语转译；工作台直引仅一句、展开为推导——坦诚就是可信度（季总分析 T11/T18）", 9.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 L26/L33/L81 ｜ 五方向 L141-171 ｜ 问题清单v1 L79", y=464)
    strip_styles(slide)

# ============ P26 三路汇聚行动图 ============
def p26_v3(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "三件事今天就能开始：三条行动路径，汇于同一个起点",
                "三泳道并行（各自动作→各自收益）→ 向心汇聚“第一个 L3 六十分万岁”", "④ 治理与行动 26/28", 118)
    LANES = [("业务专家", "填一次 29 句话", "30 分钟 × 2-3 次 · 填空非访谈", "AI 替你答重复问题，你是领域定义者"),
             ("数据同学", "签一份引用契约", "一次性 30 分钟 · 开放+契约", "你的表被 291 个工位按规矩调用"),
             ("管理者", "回一封邮件", "为域内锚点背书 + 协调专家", "一封邮件换整个域的资产上线")]
    for i, (who, act, cost, gain) in enumerate(LANES):
        y = 112 + i * 84
        zone(s, 32, y, 620, 72, f"ln_{i}", [PALE2, C("FFF0CC"), C("F1F5F8")][i], who, LGREEN)
        t = s.rect(46, y + 36, 100, 30, f"lnwc_{i}"); box(t, [(cost[:12], 7.5, False, C("BF8500"))], PP_ALIGN.LEFT)
        n1 = node(s, 156, y + 16, 150, 40, f"lna_{i}", [(act, 11, True, INK)])
        ar = s.add(MSO_SHAPE.RIGHT_ARROW, 312, y + 27, 48, 18, f"lnr_{i}"); solid(ar, C("6AC464"))
        n2 = node(s, 358, y + 16, 276, 40, f"lng_{i}", [(gain[:19], 9.5, False, INK)], fill=WHITE, line=C("CDDFC8"))
        # 汇聚线
        s.line(640, y + 36, 726, 240, f"lnf_{i}", C("46AB34"), 1.4, arrow=True)
    fin = s.rect(730, 214, 198, 72, "p26_fin", fill=C("008B00"), rnd=0.12)
    box(fin, [("第一个 L3", 13, True, WHITE), ("六十分万岁", 13, True, WHITE), ("卡点全记录", 8.5, False, C("E8F6E3"))])
    t = s.rect(730, 292, 198, 40, "p26_fins"); box(t, [("三路同归：跑通方法", 8.5, False, GRAY), ("比完美交付更重要", 8.5, False, GRAY)])
    b = hband(s, 32, 372, 620, 60, "p26_band")
    t = s.rect(48, 380, 590, 44, "p26_bt")
    box(t, [("个人启动：知识准备（2 周业余）→ 试点冲刺（6 周）→ 扩展", 10, False, INK),
            ("散会只想一件事：你哪个判断最常被问——那就是你的第一张填空卷", 10, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：实施指南 L94-158 ｜ 问题清单v3 L106 ｜ 季总分析 L117/L133", y=444)
    strip_styles(slide)

PAGES = [b1.p1, p2_v3, b1.p3, p4_v2, p5_v3, b1.p6, b1.p7,
         b2.p8, p9_v3, p10_v2, p11_v2, p12_v3,
         b3.p13, b3.p14, p15_v2, p16_v2, p17_v2, p18_v3, b3.p19, p20_v3,
         b4.p21, p22_v3, p23_v3, p24_v2, b4.p25, p26_v3, b4.p27, b4.p28]

if __name__ == "__main__":
    prs = new_deck()
    for fn in PAGES:
        fn(prs)
    prs.save(DECK)
    print("semantic v3 built:", len(prs.slides._sldIdLst), "pages")
