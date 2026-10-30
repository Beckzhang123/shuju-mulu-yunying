#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次2 P8-P12：隔页②/五层结构(层级树)/三套目录(金句+表格)/合并孤岛(三栏+闭环)/V1.0继承(卡片+话术带)"""
import sys; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def divider(prs, no, name, sub, items, quote, cur):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    t = s.rect(60, 128, 200, 96, f"dv_no_bg_{no}"); box(t, [(no, 66, True, C("D3F0CE"))], PP_ALIGN.LEFT)
    t = s.rect(58, 132, 196, 92, f"dv_no_{no}"); box(t, [(no, 62, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(64, 236, 460, 44, f"dv_name_{no}"); box(t, [(name, 30, True, INK)], PP_ALIGN.LEFT)
    t = s.rect(64, 286, 520, 24, f"dv_sub_{no}"); box(t, [(sub, 13, False, GRAY)], PP_ALIGN.LEFT)
    y = 340
    for i, x in enumerate(items):
        s.rect(68, y + 6, 5, 5, f"dv_dot_{no}_{i}", fill=C("6AC464"))
        t = s.rect(84, y, 560, 22, f"dv_item_{no}_{i}"); box(t, [(x, 11.5, False, INK)], PP_ALIGN.LEFT)
        y += 30
    for i in range(4):
        s.rect(760 + i * 26, 150, 16, 16, f"dv_pg_{no}_{i}", fill=BRAND if i == cur else C("D3F0CE"), rnd=0.5)
    t = s.rect(744, 176, 126, 18, f"dv_pglab_{no}"); box(t, [(f"第 {cur+1} 章 / 共 4 章", 8.5, False, GRAY)], PP_ALIGN.RIGHT)
    b = hband(s, 60, 444, 836, 48, f"dv_band_{no}")
    t = s.rect(80, 454, 796, 30, f"dv_quote_{no}")
    box(t, [(quote, 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    strip_styles(slide)

def p8(prs):
    divider(prs, "02", "总体架构", "建一个什么样的目录",
            ["五层结构 L1-L5：10 条价值链 → 291 个任务锚点 → 四类资产",
             "三套目录：物理三套、逻辑一套、双向流动、终态一底座三视图",
             "衔接机制：引用不搬迁、责任不变、推理回流",
             "与存量 V1.0：绝不重建，L1/L2 完全继承"],
            "“物理上三套目录，逻辑上一套语义，机制上双向流动，终态上一套底座三个视图”", 1)

# ---------- P9 五层结构（层级树） ----------
def p9(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五层结构：10 条价值链、291 个任务锚点、四类资产、五类细粒度",
                "L1/L2 继承流程架构原样复制；L3 任务锚点是核心层——AI Agent 的“工位”", "② 总体架构 9/28", 118)
    LAYERS = [
        ("L1", "主题域分组", "10 条价值链 · 继承流程架构", "10", C("D3F0CE"), False),
        ("L2", "主题域", "61 个业务模式 · 同域同 Owner · 9.11 零锚注记", "61", C("E1F3E0"), False),
        ("L3", "AI 任务锚点 ★", "291 个“工位” · 一个锚点=一个最小决策单元", "291", WHITE, True),
        ("L4", "可实例化管理单元", "四类资产挂接（训/事/理/推）· 红线锚强制本体化", "4类", C("A8DFA0"), False),
        ("L5", "细粒度", "字段 / Chunk / Triple / 单条语义 / 推理实例", "5类", C("6AC464"), False),
    ]
    y = 118
    for i, (code, nm, desc, num, bg, hl) in enumerate(LAYERS):
        x = 32 + i * 6  # 轻微缩进表达层级
        c = s.rect(x, y, 636, 58, f"lay_{code}", fill=bg, line=C("008B00") if hl else C("CDDFC8"), lw=1.5 if hl else 0.75, rnd=0.06)
        t = s.rect(x + 12, y + 6, 60, 46, f"lay_c_{code}"); box(t, [(code, 16, True, LGREEN)])
        t = s.rect(x + 78, y + 6, 200, 22, f"lay_n_{code}"); box(t, [(nm, 13, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(x + 78, y + 30, 380, 22, f"lay_d_{code}"); box(t, [(desc, 9.5, False, GRAY)], PP_ALIGN.LEFT)
        t = s.rect(x + 500, y + 12, 118, 34, f"lay_v_{code}", fill=C("008B00") if hl else WHITE, rnd=0.3)
        box(t, [(num, 14, True, WHITE if hl else LGREEN)])
        if i < 4:
            s.line(x + 40, y + 58, x + 46, y + 66, f"lay_ln_{i}", C("92D050"), 1.2, arrow=True)
        y += 66
    # 右侧：四类资产竖卡
    t = s.rect(700, 112, 228, 20, "ast_ttl"); box(t, [("L4 挂什么 · 四类资产", 11.5, True, LGREEN)])
    AST = [("训练", "教材习题", "SFT/COT/RL · 仅预测/生成/分类类锚"),
           ("事实", "查的资料", "表/RAG/图谱 · N:M 引用不搬迁"),
           ("事理", "操作规程", "一个本体对应一个任务 · 三级台阶"),
           ("推理", "工作日志", "留痕存证 · 确认后回流源目录")]
    y = 138
    for i, (n, meta, d) in enumerate(AST):
        c = s.rect(700, y, 228, 74, f"ast_{i}", rnd=0.08)
        grad(c)
        t = s.rect(712, y + 6, 80, 22, f"ast_n_{i}"); box(t, [(f"{n} · {meta}", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(712, y + 30, 204, 40, f"ast_d_{i}"); box(t, [(d, 9, False, GRAY)], PP_ALIGN.LEFT)
        y += 84
    src_note(s, "出处：定稿五列表 V3.0 L3（10/61/291/四类/五类）｜ L3 概念解构 L25-26（工位）｜ 层级节奏：L1/L2 按年 · L3 按季 · L4/L5 按 T+1", y=478)
    strip_styles(slide)

# ---------- P10 三套目录（金句+对照表） ----------
def p10(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "三套目录：物理三套、逻辑一套、双向流动、终态一底座三视图",
                "不是三选一——四个层次各有各的答案；不合并、不孤岛，靠引用衔接", "② 总体架构 10/28", 118)
    for i, (ph, note) in enumerate([("物理 · 三套目录", "各有五层结构与 Owner"), ("逻辑 · 一套语义", "L1/L2 同源 · 7+1 术语统一"),
                                     ("机制 · 双向流动", "正向引用消费 · 反向结果回流"), ("终态 · 一底座三视图", "本体成为底层基因")]):
        x = 32 + i * 224
        c = s.rect(x, 112, 212, 40, f"tr_ph_{i}", fill=PALE2, rnd=0.10)
        box(c, [(ph, 11.5, True, LGREEN), (note, 8.5, False, GRAY)])
    gt = s.sp.add_table(6, 4, Pt(32), Pt(168), Pt(896), Pt(268))
    tb = gt.table
    widths = [140, 250, 250, 256]
    for i, wd in enumerate(widths): tb.columns[i].width = Pt(wd)
    rows = [
        ("维度", "作业侧目录", "分析侧目录", "AI 数据资产目录", True),
        ("L3 锚点", "业务对象（订单/客户/物料）", "分析主题（多维聚合）", "AI 业务任务（推理闭环）", False),
        ("规模", "业务对象 1800+ · Owner 300+", "分析主题 880+ · Owner 230+", "任务锚点 291（百丽定稿实数）", False),
        ("核心消费者", "事务流程（行级·强一致·实时）", "多维分析（汇总·弱一致·批量）", "AI 推理与训练（语义+约束）", False),
        ("变更节奏", "L3/L4 年度变更", "L3 季度变更", "L4/L5 要求 T+1（结果回流）", False),
        ("Owner 体系", "GPO（作业流程责任人）", "分析 Owner", "AI 领域 Owner", False),
    ]
    for r, row in enumerate(rows):
        head = row[4]
        for c in range(4):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(6); cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            if head:
                set_run(p.add_run(), row[c], 11, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN if c == 3 else C("2A669B") if c else C("52616B")
            else:
                bold = c in (0, 3)
                col = LGREEN if c == 3 else (BLUE_LBL if c in (1, 2) else INK)
                set_run(p.add_run(), row[c], 10, bold, col)
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    b = hband(s, 32, 446, 896, 30, "p10_band")
    t = s.rect(48, 451, 690, 20, "p10_b1")
    box(t, [("四个“共用”兜底：L1/L2 同源拉通 ｜ 主题域一致 ｜ 7+1 术语一套 ｜ 登记一次归属方", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(740, 451, 180, 20, "p10_b2"); box(t, [("三套.md:11-59 ｜ P138-162", 8, False, GRAY)], PP_ALIGN.RIGHT)
    src_note(s, "口径：1800+/880+ 系参考书华为实践规模（非百丽）；291 为百丽定稿实数——宣讲明说，防误读", y=480)
    strip_styles(slide)

# ---------- P11 合并孤岛三栏 + 衔接闭环 ----------
def p11(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "强行合并三种崩法、各自孤岛三种崩法——“三套＋引用＋贯通”才是正确解",
                "TRIZ 物理矛盾分析：既要统一（语义一致）又要分化（消费适配）", "② 总体架构 11/28", 118)
    cols = [("✕ 强行合并", BLUE_LBL, BLUE_BG, ["语义锚点错乱：选业务对象还是任务当 L3？选谁都是错",
                                             "变更节奏拖累：AI 被拖到季度级，或作业侧被 T+1 风暴冲击",
                                             "责任体系混乱：合并目录=合并责任界面，“谁负责”变扯皮"]),
            ("✕ 各自孤岛", BLUE_LBL, BLUE_BG, ["语义漂移：“已揽收=已收件”类术语统一性崩溃",
                                             "AI 消费成本爆炸：每个场景重新对接语义——3 个月周期之痛",
                                             "价值闭环断裂：推理结果无法回流，“AI 自产自销”"]),
            ("✓ 正确解", LGREEN, PALE2, ["三套目录各司其职，L1/L2 同源拉通",
                                       "引用衔接：不搬迁、责任不变、结果回流（见下方闭环）",
                                       "终态本体贯通：“数据一份、骨架一套、语义一套、目录三套”"])]
    for i, (ttl, tc, bg, items) in enumerate(cols):
        x = 32 + i * 300
        c = s.rect(x, 112, 288, 206, f"col_{i}", fill=bg, rnd=0.05)
        t = s.rect(x + 14, 120, 260, 24, f"col_t_{i}"); box(t, [(ttl, 13, True, tc)])
        y = 152
        for j, it in enumerate(items):
            m = qmark(s, x + 16, y + 2, 14, f"col_m_{i}_{j}", RED_TXT if i < 2 else LGREEN, "✕" if i < 2 else "✓")
            tb2 = s.rect(x + 36, y, 240, 48, f"col_i_{i}_{j}"); box(tb2, [(it, 9.5, False, INK)], PP_ALIGN.LEFT)
            y += 54
    # 衔接闭环
    t = s.rect(32, 330, 300, 22, "loop_ttl"); box(t, [("衔接机制：一圈转出价值闭环", 13, True, LGREEN)], PP_ALIGN.LEFT)
    lc = s.rect(32, 358, 300, 112, "loop_l", fill=WHITE, line=C("CDDFC8"), rnd=0.06)
    box(lc, [("作业侧 / 分析侧资产", 12, True, BLUE_LBL), ("归属与管理责任不变", 9.5, False, GRAY)])
    rc = s.rect(628, 358, 300, 112, "loop_r", fill=WHITE, line=C("A8DFA0"), rnd=0.06)
    box(rc, [("AI 目录 · L4 事实/推理", 12, True, LGREEN), ("登记引用关系与推理留痕", 9.5, False, GRAY)])
    a1 = s.add(MSO_SHAPE.RIGHT_ARROW, 352, 372, 256, 22, "loop_fwd"); solid(a1, C("6AC464"))
    box(a1, [("正向：引用消费 · 视图/MCP 接口 · 无须物理搬迁", 9.5, True, WHITE)])
    a2 = s.add(MSO_SHAPE.LEFT_ARROW, 352, 428, 256, 22, "loop_back"); solid(a2, C("008B00"))
    box(a2, [("反向：推理结果经业务确认 → 转化为作业/分析侧资产", 9.5, True, WHITE)])
    src_note(s, "出处：三套.md:21-59（六崩法）｜ 辨析.md:39（“参考文献 vs 编目系统”）｜ 回流判定：确认前=推理实例，确认后=源侧新资产+AI留关联", y=478)
    strip_styles(slide)

# ---------- P12 V1.0 继承 ----------
def p12(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "与存量 V1.0 目录：绝不重建，L1/L2 完全继承",
                "存量三级目录升级为“作业目录底座”，AI 目录是新增第三套——你登记过的资产一条不作废", "② 总体架构 12/28", 118)
    cards = [("V1.0 升级为底座", "存量三级（L1数据域/L2主题域/L3数据层）原样保留，成为作业目录底座", "升级，不是报废"),
             ("层级各表", "不改存量三级；AI 目录新用五层 L1-L5——两套层级各表，互不干扰", "流程五层 ≠ 目录五层"),
             ("增量演进", "存量资产继承衔接，“增量演进不重建”——L1/L2 完全继承、跨目录拉通", "推倒重来=伪命题"),
             ("数仓与目录分工", "数仓七层是“存”的架构（技术分层）；目录是“管”的架构（资产分层）", "存管分离，各管一段")]
    y = 118
    for i, (n, d, hook) in enumerate(cards):
        x = 32 + (i % 2) * 452; yy = y + (i // 2) * 100
        c = s.rect(x, yy, 440, 90, f"v10_{i}", rnd=0.07)
        grad(c)
        s.rect(x, yy, 3, 90, f"v10_acc_{i}", fill=C("CDDFC8"))
        t = s.rect(x + 16, yy + 8, 300, 24, f"v10_n_{i}"); box(t, [(n, 13, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(x + 320, yy + 8, 108, 24, f"v10_h_{i}"); box(t, [(hook, 9.5, True, C("BF8500"))])
        t = s.rect(x + 16, yy + 36, 408, 46, f"v10_d_{i}"); box(t, [(d, 10.5, False, INK)], PP_ALIGN.LEFT)
    band = s.rect(32, 326, 896, 40, "p10_slogan", fill=C("008B00"), rnd=0.10)
    box(band, [("固定话术：“流程五层、目录五层、AI 部署在流程 L4、登记在目录 L3”", 14, True, WHITE)])
    t = s.rect(32, 372, 896, 18, "p10_slogan_note"); box(t, [("——防“你的 L3 和季总的 L4 撞名”评审质疑的标准应答（季总分析 B1 桥接）", 9, False, GRAY)])
    qc = s.rect(32, 400, 896, 72, "p12_reassure", fill=PALE2, rnd=0.06)
    t = s.rect(52, 410, 856, 52, "p12_q")
    box(t, [("给全集团的定心丸：V1.0 三年治理成果不但没白干，反而升级为三目录架构的底座；", 11.5, True, INK),
            ("AI 目录是其上“新增的第三套”——存量 1800+/880+（华为口径）级别的梳理成果都按此模式继承", 10, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 Q1 应答 L96 ｜ Q7 L107 ｜ Q8 L108 ｜ 三套.md:114", y=478)
    strip_styles(slide)

if __name__ == "__main__":
    prs = open_deck()
    p8(prs); p9(prs); p10(prs); p11(prs); p12(prs)
    prs.save(DECK)
    print("batch2 appended, slides:", len(prs.slides._sldIdLst))
