#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次1 P1-P7：封面/目录/隔页①/消费主体之变(cs_versus)/四难账(logic_tree)/品牌大脑解法(对照表)/五站演进(渐进条)
逐页设计合同：颜色/结构/元素 按 work/01_架构与整体设计.md。封面与隔页自绘标题（占位符删除，理由：版式承载家族）。"""
import sys; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

D = "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版"

def no_ph(slide):
    for ph in list(slide.placeholders):
        ph._element.getparent().remove(ph._element)

# ---------- P1 封面 ----------
def p1(prs):
    s = S(prs.slides.add_slide(prs.slide_layouts[9])); no_ph;
    slide = prs.slides[-1]
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    t = s.rect(64, 64, 250, 26, "cv_org", fill=PALE2, rnd=0.5)
    box(t, [("科技中心 · 数据中台部 ｜ 数据治理组", 10, True, LGREEN)])
    a = s.rect(64, 168, 56, 4, "cv_accent", fill=BRAND)
    t = s.rect(64, 190, 830, 62, "cv_title")
    box(t, [("AI 数据资产目录建设方法论", 34, True, INK)], PP_ALIGN.LEFT)
    t = s.rect(64, 262, 830, 34, "cv_sub")
    box(t, [("让 AI 读懂百丽 —— 从面向人的业务记录，到面向 AI 的业务建模", 16, False, C("008B00"))], PP_ALIGN.LEFT)
    t = s.rect(64, 306, 830, 24, "cv_meta")
    box(t, [("基于 15 篇专题研究 ｜ 291 个任务锚点定稿 ｜ 编织方法论（人类使用版 V1.0）", 11, False, GRAY)], PP_ALIGN.LEFT)
    for i, w in enumerate([16, 28, 40, 52, 64]):
        d = s.rect(64 + i * 72, 352, w, 5, f"cv_bar_{i}", fill=C(STAGE[i]))
    b = hband(s, 64, 420, 830, 56, "cv_band")
    t = s.rect(84, 432, 460, 32, "cv_band_l"); box(t, [("汇报人：张北海 ｜ 2026 年 10 月", 12, False, INK)], PP_ALIGN.LEFT)
    t = s.rect(560, 432, 310, 32, "cv_band_r"); box(t, [("向季总与集团领导汇报 ｜ 领导汇报版", 10.5, False, GRAY)], PP_ALIGN.RIGHT)
    strip_styles(slide)

# ---------- P2 目录：五问动线 ----------
def p2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "今天回答五个问题", "从立项论证到落地路线——AI 数据资产目录方法论全景", "目录 02")
    items = [
        ("01", "为什么现在必须建", "消费主体之变 · 四难与四笔账 · 品牌大脑瓶颈的解法 · 为什么是现在", "P3"),
        ("02", "建一个什么样的目录", "五层结构 L1-L5 · 三套目录的关系 · 与存量 V1.0 绝不重建", "P8"),
        ("03", "目录怎么编织出来", "五阶段×十步 · L3 任务锚点识别 · L4/L5 资产挂接 · 七维质量门禁", "P13"),
        ("04", "建完怎么管、怎么证活", "治理三板斧 · 消费遥测 · 与工作台/知识库/数字员工的关系", "P21"),
        ("05", "需要各位领导拍什么板", "必问五题速答 · 三个最小行动 · 一句话带走", "P25"),
    ]
    y = 118
    for i, (no, name, sub, pg) in enumerate(items):
        c = s.rect(32, y, 860, 62, f"toc_{i}", rnd=0.10)
        grad(c)
        if i == 0:
            s.rect(32, y, 4, 62, f"toc_cursor_{i}", fill=BRAND)
        t = s.rect(52, y + 8, 56, 44, f"toc_no_{i}"); box(t, [(no, 20, True, AMBER if i == 0 else C("6AC464"))])
        t = s.rect(116, y + 7, 600, 24, f"toc_name_{i}"); box(t, [(name, 15, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(116, y + 34, 640, 20, f"toc_sub_{i}"); box(t, [(sub, 10, False, GRAY)], PP_ALIGN.LEFT)
        t = s.rect(800, y + 18, 76, 26, f"toc_pg_{i}"); box(t, [(pg, 11, True, LGREEN)])
        y += 72
    src_note(s, "章节动线：①时代之问 P3-7 ｜ ②总体架构 P8-12 ｜ ③编织方法 P13-20 ｜ ④治理与行动 P21-27", y=480)
    strip_styles(slide)

# ---------- P3 隔页① ----------
def p3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    t = s.rect(60, 128, 200, 96, "dv_no"); box(t, [("01", 66, True, C("D3F0CE"))], PP_ALIGN.LEFT)
    t = s.rect(58, 132, 196, 92, "dv_no2"); box(t, [("01", 62, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(64, 236, 400, 44, "dv_name"); box(t, [("时代之问", 30, True, INK)], PP_ALIGN.LEFT)
    t = s.rect(64, 286, 500, 24, "dv_sub"); box(t, [("为什么要建 AI 数据资产目录", 13, False, GRAY)], PP_ALIGN.LEFT)
    subs = ["消费主体之变：数据的第一消费者从人变成 Agent",
            "四难与四笔账：找不到 · 读不懂 · 调不通 · 管不住",
            "目录是品牌大脑两大瓶颈的解法，是'两个统一'的落地",
            "为什么是现在：AI 消费已真实存在，家底已备好"]
    y = 340
    for i, x in enumerate(subs):
        s.rect(68, y + 6, 5, 5, f"dv_dot_{i}", fill=C("6AC464"))
        t = s.rect(84, y, 520, 22, f"dv_item_{i}"); box(t, [(x, 11.5, False, INK)], PP_ALIGN.LEFT)
        y += 30
    for i in range(4):
        s.rect(760 + i * 26, 150, 16, 16, f"dv_pg_{i}", fill=BRAND if i == 0 else C("D3F0CE"), rnd=0.5)
    t = s.rect(760, 176, 110, 18, "dv_pglab"); box(t, [("第 1 章 / 共 4 章", 8.5, False, GRAY)], PP_ALIGN.RIGHT)
    b = hband(s, 60, 444, 836, 48, "dv_band")
    t = s.rect(80, 454, 796, 30, "dv_quote")
    box(t, [("“AI 时代需要的数据资产目录，不是‘更全的清单’，而是‘活的、带治理约束的、机器可消费的业务知识网络’”", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    strip_styles(slide)

# ---------- P4 cs_versus：范式转移 ----------
def p4(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "数据的第一消费者正在从人变成 Agent，目录必须换范式",
                "三个隐性假设同时失效——这是范式转移，不是版本升级", "① 时代之问 4/28", 118)
    # 左栏：传统（蓝系）
    lc = s.rect(32, 118, 424, 352, "vs_left_bg", fill=BLUE_BG, rnd=0.05)
    t = s.rect(52, 130, 384, 26, "vs_left_ttl"); box(t, [("✕  传统目录 · 为人浏览而建", 13, True, BLUE_LBL)])
    lh = [("假设一 · 消费者是人", "“Agent 不会‘看卡片’——它要结构化字段、API、机器可读语义”"),
          ("假设二 · 目的是“找”", "AI 要的是“调”上来直接用——找不到是 fail，调不通也是 fail"),
          ("假设三 · 价值在覆盖", "一万个空壳卡片，不如一个高密度、高信任的资产")]
    y = 168
    for i, (h, d) in enumerate(lh):
        c = s.rect(52, y, 384, 86, f"vs_lcard_{i}", fill=WHITE, line=C("B5D1EB"), rnd=0.08)
        t = s.rect(66, y + 10, 356, 22, f"vs_lh_{i}"); box(t, [(h, 12.5, True, BLUE_LBL)], PP_ALIGN.LEFT)
        t = s.rect(66, y + 36, 356, 42, f"vs_ld_{i}"); box(t, [(d, 10.5, False, INK)], PP_ALIGN.LEFT)
        y += 98
    # 中缝
    o = s.rect(462, 250, 44, 44, "vs_mid", fill=WHITE, line=AMBER, lw=1.5, rnd=0.5)
    box(o, [("VS", 13, True, C("BF8500"))])
    ar = s.add(MSO_SHAPE.RIGHT_ARROW, 466, 306, 36, 16, "vs_arrow"); solid(ar, C("6AC464"))
    # 右栏：AI目录（绿）
    rc = s.rect(516, 118, 412, 352, "vs_right_bg", fill=PALE2, rnd=0.05)
    t = s.rect(532, 130, 380, 26, "vs_right_ttl"); box(t, [("✓  AI 目录 · 机器消费优先", 13, True, LGREEN)])
    rh = [("可调 · 语义直连", "语义查询 / API / 向量检索取代关键词搜索与人工卡片"),
          ("可信 · 证据生成", "上下文由查询历史与管道证据生成 + 人工认证，敢让它调"),
          ("可约束 · 权限护栏", "权限前置过滤 + 动作三防——无权字段不进模型上下文")]
    y = 168
    for i, (h, d) in enumerate(rh):
        c = s.rect(532, y, 380, 86, f"vs_rcard_{i}", fill=WHITE, line=C("A8DFA0"), rnd=0.08)
        s.rect(532, y, 3, 86, f"vs_racc_{i}", fill=C("6AC464"))
        t = s.rect(548, y + 10, 352, 22, f"vs_rh_{i}"); box(t, [(h, 12.5, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(548, y + 36, 352, 42, f"vs_rd_{i}"); box(t, [(d, 10.5, False, INK)], PP_ALIGN.LEFT)
        y += 98
    b = hband(s, 32, 472, 896, 22, "p4_band")
    t = s.rect(48, 475, 700, 17, "p4_q"); box(t, [("“老目录追求广度，新目录追求密度＋信任度——这是范式转移，不是版本升级”", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(750, 475, 170, 17, "p4_src"); box(t, [("出处：五方向深度规划 L28-36", 8, False, GRAY)], PP_ALIGN.RIGHT)
    strip_styles(slide)

# ---------- P5 四难与账 ----------
def p5(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "AI 用数据有四难，每难都是一笔正在发生的账",
                "根因在目录不在模型——六大根因全部落在架构与运营可控范围", "① 时代之问 5/28", 118)
    ds = [("找不到", "目录只描述技术形态，语义碎片化"),
          ("读不懂", "只管“事实”不管“事理”，规则无载体"),
          ("调不通", "要的数调不上来——调不通也是 fail"),
          ("管不住", "权限无管控、质量无门槛，风险敞口")]
    y = 118
    for i, (n, d) in enumerate(ds):
        x = 32 + i * 224
        c = s.rect(x, y, 212, 66, f"diff_{i}", fill=PALE2, line=C("A8DFA0"), rnd=0.10)
        t = s.rect(x + 12, y + 8, 188, 24, f"diff_n_{i}"); box(t, [(n, 14, True, LGREEN)])
        t = s.rect(x + 12, y + 34, 188, 26, f"diff_d_{i}"); box(t, [(d, 9.5, False, GRAY)])
    # 汇聚节点
    n0 = s.rect(388, 200, 184, 30, "hub", fill=WHITE, line=AMBER, lw=1.2, rnd=0.3)
    box(n0, [("根子在目录，不在模型", 12, True, C("BF8500"))])
    for i in range(4):
        cx = 32 + i * 224 + 106
        s.line(cx, 184, cx, 192, f"hln_{i}", C("6AC464"), 1)
        s.line(cx, 192, 480, 200, f"hlnb_{i}", C("6AC464"), 1)
    roots = ["事理缺位", "语义碎片化", "知识流失", "载体错配", "运营缺位", "闭环断裂"]
    y = 248
    for i, r in enumerate(roots):
        x = 32 + (i % 3) * 300
        yy = y + (i // 3) * 40
        s.line(480, 230, x + 92, yy, f"rln_{i}", C("92D050"), 0.75)
        c = s.rect(x, yy, 184, 30, f"root_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.15)
        box(c, [(f"根因{i+1} ｜ {r}", 10.5, False, INK)])
    # 四笔账
    t = s.rect(32, 336, 300, 22, "acct_ttl"); box(t, [("不建的账——隐性但真实", 13, True, LGREEN)], PP_ALIGN.LEFT)
    accts = [("时间账", "AI 项目 80% 时间", "在找数据、对语义（客户原声）"),
             ("周期账", "3 个月 → 2 周", "场景就绪周期：2 周系 CTQ 目标值"),
             ("口径账", "“高价值会员”打架", "同一指标两库定义不一致，决策跟着错"),
             ("风险账", "越权 · 错数喂 AI", "AI 野蛮生长的合规与质量敞口")]
    y = 366
    for i, (n, v, d) in enumerate(accts):
        x = 32 + i * 224
        c = s.rect(x, y, 212, 108, f"acct_{i}", rnd=0.08)
        grad(c)
        t = s.rect(x + 12, y + 10, 188, 20, f"acct_n_{i}"); box(t, [(n, 11.5, True, LGREEN)])
        t = s.rect(x + 12, y + 34, 188, 30, f"acct_v_{i}")
        box(t, [(v, 13.5, True, C("BF8500") if i == 0 else INK)])
        t = s.rect(x + 12, y + 68, 188, 34, f"acct_d_{i}"); box(t, [(d, 9.5, False, GRAY)])
    src_note(s, "出处：研究方案 L42（80%/CTQ）· 战略研判 L29-32 · 五方向深度规划 L293 ｜ “3个月→2周”为目标值非实测（M2 出正式对比）", y=480)
    strip_styles(slide)

# ---------- P6 品牌大脑解法 + 两个统一 ----------
def p6(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录正是品牌大脑两大瓶颈的解法，是“两个统一”的工程化落地",
                "季总十二年复盘的卡点 × 目录两大资产一一对应（承接分析 A2/A7）", "① 时代之问 6/28", 118)
    pairs = [("瓶颈①", "数据量与精细度不足", "事实资产 · 四类管理", "引用不搬迁，精细到字段 / Chunk"),
             ("瓶颈②", "判断拆成机器规则的工程复杂度被严重低估", "事理模型 · 三级台阶", "L0 Prompt → L1 29句话 → L2 本体，渐进不强上")]
    y = 118
    for i, (tag, lhs, rname, rdesc) in enumerate(pairs):
        lc = s.rect(32, y, 400, 74, f"bn_{i}", fill=BLUE_BG, rnd=0.08)
        t = s.rect(46, y + 8, 372, 20, f"bn_t_{i}"); box(t, [(f"{tag} ｜ {lhs[:18]}", 11.5, True, BLUE_LBL)], PP_ALIGN.LEFT)
        t = s.rect(46, y + 32, 372, 34, f"bn_d_{i}"); box(t, [(lhs[18:] if len(lhs) > 18 else "“做了五六年仍在起步”——周期教训", 9.5, False, GRAY)], PP_ALIGN.LEFT)
        ar = s.add(MSO_SHAPE.RIGHT_ARROW, 440, y + 27, 44, 20, f"bn_ar_{i}"); solid(ar, C("6AC464"))
        rc = s.rect(492, y, 436, 74, f"sol_{i}", fill=PALE2, rnd=0.08)
        t = s.rect(508, y + 8, 408, 22, f"sol_n_{i}"); box(t, [(rname, 12.5, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(508, y + 34, 408, 32, f"sol_d_{i}"); box(t, [(rdesc, 9.5, False, INK)], PP_ALIGN.LEFT)
        y += 86
    q = hband(s, 32, 296, 896, 30, "p6_quote")
    t = s.rect(48, 301, 700, 20, "p6_q")
    box(t, [("季总：“2021 年立项、原计划三年，做了五六年仍在起步”——不是方向错，是缺这本账册", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(750, 301, 170, 20, "p6_src"); box(t, [("季总分析 L31/L63", 8, False, GRAY)], PP_ALIGN.RIGHT)
    # 两个统一表（原生表格）
    from pptx.util import Emu
    gt = s.sp.add_table(3, 3, Pt(32), Pt(340), Pt(896), Pt(132))
    tb = gt.table
    tb.columns[0].width = Pt(190); tb.columns[1].width = Pt(400); tb.columns[2].width = Pt(306)
    data = [("“两个统一”（季总定调）", "目录落地载体", "机制一句话"),
            ("业务语言统一", "术语层 + 7+1 语义规范（八类语义要素）", "说话一口径——“已揽收=已收件”有唯一裁决"),
            ("数据标准统一", "引用契约语义基线（口径版本冻结）", "数据一标准——引用不搬迁但标准全集团一致")]
    for r in range(3):
        for c in range(3):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(6)
            cell.margin_top = cell.margin_bottom = Pt(3)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            if r == 0:
                set_run(p.add_run(), data[r][c], 11.5, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN
            else:
                set_run(p.add_run(), data[r][c], 10.5 if c == 0 else 10, c == 0, LGREEN if c == 0 else INK)
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    src_note(s, "汇报话术：“目录让 230 个 Skill 找到该调什么数、按什么规则调”（季总分析 L81）", y=478)
    strip_styles(slide)

# ---------- P7 五站演进 ----------
def p7(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五站演进到 AI 原生，AI 消费已真实存在——目录补上“AI 读得懂”的最后一层",
                "信息化采集 → 数字化治理 → 智能化应用 → 协同在线 → AI 原生；目录=工程化资产的 AI 化转译", "① 时代之问 7/28", 130)
    stage_strip(s, ["2014 信息化", "2020 数字化", "2023 智能化", "协同在线", "2025 AI原生+目录"],
                notes=["自建 ERP · 采集", "体系治理 · 6套数仓汇1套", "品牌大脑启动", "四在线 · 审批在群", "任务-Agent-Skill-API"])
    # 家底三段
    bands = [("算力底座", [("20 张", "A800/A100"), ("40+", "模型"), ("300亿", "周Token")]),
             ("业务底座", [("300+", "城市"), ("近8000", "直营店"), ("600+", "门店指标")]),
             ("AI 消费", [("230 个", "底层Skill在建"), ("过万次", "货品AI助理"), ("291 个", "任务锚点定稿")])]
    y = 216
    for i, (n, kv) in enumerate(bands):
        x = 32 + i * 300
        c = s.rect(x, y, 288, 118, f"asset_{i}", rnd=0.07)
        grad(c)
        t = s.rect(x + 14, y + 8, 120, 22, f"asset_n_{i}"); box(t, [(n, 12, True, LGREEN)])
        for j, (v, lab) in enumerate(kv):
            xx = x + 14 + j * 90
            t = s.rect(xx, y + 36, 86, 30, f"asset_v_{i}_{j}"); box(t, [(v, 15, True, C("BF8500") if (i == 2 and j == 2) else INK)])
            t = s.rect(xx, y + 68, 86, 30, f"asset_l_{i}_{j}"); box(t, [(lab, 8.5, False, GRAY)])
    # 诚实边界 + 金句
    lc = s.rect(32, 352, 560, 116, "p7_bound", fill=WHITE, line=C("CDDFC8"), rnd=0.06)
    t = s.rect(48, 362, 520, 22, "p7_bttl"); box(t, [("诚实边界（防形式化）", 12, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(48, 390, 528, 66, "p7_btxt")
    box(t, [("不足 3 个真实 Agent 场景的单位可先暂缓；目录厚度 = AI 应用厚度，不强行铺厚——", 10.5, False, INK),
            ("AI 应用长一寸，目录厚一分；阶段承诺 M1 语义地基 / M2 服务化 / M3 认知底座，每阶段可演示", 10.5, False, INK)], PP_ALIGN.LEFT)
    rc = s.rect(608, 352, 320, 116, "p7_quote", fill=PALE2, rnd=0.06)
    t = s.rect(624, 380, 288, 60, "p7_q")
    box(t, [("“真正遥遥无期的", 14, True, LGREEN), ("是终态，不是起步。”", 14, True, LGREEN)])
    src_note(s, "出处：季总分析 L33-46/L99 ｜ 战略研判 L76/L98 ｜ 锚点数=定稿五列表 V3.0（291）", y=478)
    strip_styles(slide)

if __name__ == "__main__":
    prs = new_deck()
    p1(prs); p2(prs); p3(prs); p4(prs); p5(prs); p6(prs); p7(prs)
    prs.save(DECK)
    print("batch1 built:", DECK, "slides:", len(prs.slides._sldIdLst))
