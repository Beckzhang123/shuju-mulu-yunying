#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次4 P21-P28：隔页④/链路枢纽/六载体/治理三板斧/必问五题/三件事/金句收尾/结尾"""
import sys; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from build_p08_12 import divider
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def p21(prs):
    divider(prs, "04", "治理与行动", "建完怎么管、怎么证活、怎么参与",
            ["目录是任务-Agent-Skill-API 链路的注册与路由层",
             "六个“你天天用的”载体，与目录的关系一句话",
             "治理三板斧守住接缝，消费遥测证明活着",
             "必问五题速答 + 三个今天就能开始的最小行动"],
            "“目录厚度 = AI 应用厚度——数据复用越多，价值越高”", 3)

# ---------- P22 链路枢纽 ----------
def p22(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录是任务-Agent-Skill-API 链路的注册与路由层",
                "2025 年货品 AI 助理退厂场景跑过万次；230 个底层 Skill 的取数契约登记在 L4", "④ 治理与行动 22/28", 118)
    hub = s.rect(388, 210, 184, 84, "p22_hub", fill=C("008B00"), rnd=0.12)
    box(hub, [("AI 数据资产目录", 14, True, WHITE), ("注册 · 路由 · 治理 · 计量", 9.5, False, C("E1F3E0"))])
    nodes = [("任务", "L3 登记任务锚点", 32, 130), ("Agent", "目录节点的外壳字段", 660, 130),
             ("Skill", "数据类 Skill 供给契约 → L4", 32, 290), ("API", "绑定类型 = L4 挂接属性", 660, 290)]
    for i, (n, d, x, y) in enumerate(nodes):
        c = s.rect(x, y, 268, 66, f"nd_{i}", fill=PALE2, rnd=0.08)
        t = s.rect(x + 14, y + 8, 240, 22, f"nd_n_{i}"); box(t, [(f"{n}", 13, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(x + 14, y + 32, 240, 26, f"nd_d_{i}"); box(t, [(d, 9.5, False, INK)], PP_ALIGN.LEFT)
    s.line(300, 163, 388, 224, "e0", C("46AB34"), 1.5, arrow=True)
    s.line(660, 163, 572, 224, "e1", C("46AB34"), 1.5)
    s.line(300, 323, 388, 268, "e2", C("46AB34"), 1.5)
    s.line(660, 323, 572, 268, "e3", C("46AB34"), 1.5, arrow=True)
    fb = s.rect(388, 330, 184, 44, "p22_flow", fill=WHITE, line=C("008B00"), lw=1.2, rnd=0.15)
    box(fb, [("推理结果回流", 10.5, True, LGREEN), ("确认后转化源侧资产", 8.5, False, GRAY)])
    s.line(480, 294, 480, 330, "fb_ln", C("008B00"), 1.2, dash="dash", arrow=True)
    qb = hband(s, 32, 396, 896, 34, "p22_band")
    t = s.rect(48, 402, 760, 22, "p22_q")
    box(t, [("“目录让 230 个 Skill 找到该调什么数、按什么规则调”——汇报标准话术（季总分析 L81）", 12, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(700, 118, 228, 76, "p22_meta", fill=WHITE, line=C("CDDFC8"), rnd=0.08)
    box(t, [("链路现状", 10, True, LGREEN), ("230 Skill 在建 · MCP 标准接口", 9, False, INK), ("2023 底单点难解 → MCP 后重启", 9, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 T18 L33 / B2 L81 / L67 ｜ 粒度研究 L16/L23", y=444)
    strip_styles(slide)

# ---------- P23 六载体 ----------
def p23(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录不替代任何载体：六个“你天天用的”，一句话说清关系",
                "交互在前台、语义在目录；每个关系都有源可依——推导与转译口径已显式标注", "④ 治理与行动 23/28", 118)
    CS = [("工作台 / 群", "“审批在群、操作在群、数据在群”；工作台卡片背后的 AI 任务登记在目录 L3", "原文一句+推导口径", True),
          ("知识库", "“文档治理就是 RAG 数据治理”——文档→知识→规则→经验四级条目化，Chunk 入 L5", "原文", False),
          ("技能库（Skill）", "数据类 Skill 的供给契约登记在 L4——该调什么数、按什么规则调，查目录即知", "“技能库”系口语转译", True),
          ("数字员工（Agent）", "Agent 是 L3 任务的执行外壳；权限比人更严：无信任默认+前置过滤+动作三防", "“数字员工”系口语转译", True),
          ("岗位角色", "三 Owner 守三套（GPO/分析/AI 领域）；人人三选一：Owner / 贡献者 / 消费者", "原文+宣贯归纳", False),
          ("一张图记住", "目录供语义（登记/路由），载体管交互（群/台/库/员工）——互不替代，双向成就", "推导", True)]
    for i, (n, d, src_, derive) in enumerate(CS):
        x = 32 + (i % 3) * 300; y = 112 + (i // 3) * 128
        c = s.rect(x, y, 288, 116, f"cs_{i}", rnd=0.08)
        grad(c)
        s.rect(x, y, 3, 116, f"cs_acc_{i}", fill=C("CDDFC8"))
        t = s.rect(x + 14, y + 8, 260, 22, f"cs_n_{i}"); box(t, [(n, 12, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(x + 14, y + 32, 260, 56, f"cs_d_{i}"); box(t, [(d, 9.5, False, INK)], PP_ALIGN.LEFT)
        t = s.rect(x + 14, y + 92, 260, 16, f"cs_s_{i}")
        box(t, [(f"〔{src_}〕", 7.5, False, C("BF8500") if derive else GRAY)], PP_ALIGN.RIGHT)
    b = hband(s, 32, 372, 896, 26, "p23_band")
    t = s.rect(48, 375, 860, 20, "p23_b")
    box(t, [("诚实声明：“数字员工/技能库”为口语转译（源材料称 Agent/智能助理/底层 Skill）；工作台直引仅一句，展开为推导——坦诚就是可信度", 9.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 T11 L26 / T18 L33 / B2 L81 ｜ 五方向 L141-171 ｜ 问题清单v1 L79 ｜ R2/F 取材口径审计", y=408)
    strip_styles(slide)

# ---------- P24 治理与遥测 ----------
def p24(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "治理三板斧守住接缝，消费遥测证明目录活着",
                "契约-监控-通知三层闭环；条目数不是成绩单，Agent 调不调才是", "④ 治理与行动 24/28", 118)
    t = s.rect(32, 110, 300, 22, "g_ttl"); box(t, [("治理三板斧（三层闭环）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    GN = [("引用契约", "注册时 · 静态", "引用方与源方 Owner 的正式协议——可校验、可追责的数据对象"),
          ("健康度监控", "运行时 · 持续", "七维指标（语义最危险）加权成健康分"),
          ("变更通知", "源变更 · 触发", "影响分析+双跑/熔断 → 契约版本更新回到第一层")]
    y = 136
    for i, (n, w, d) in enumerate(GN):
        c = s.rect(32, y, 420, 76, f"g_{i}", fill=WHITE, line=C("A8DFA0"), rnd=0.08)
        s.rect(32, y, 3, 76, f"g_acc_{i}", fill=C("6AC464"))
        t = s.rect(46, y + 8, 200, 22, f"g_n_{i}"); box(t, [(f"{i+1} · {n}", 12, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(250, y + 10, 190, 18, f"g_w_{i}"); box(t, [(w, 8.5, False, C("BF8500"))], PP_ALIGN.RIGHT)
        t = s.rect(46, y + 34, 392, 36, f"g_d_{i}"); box(t, [(d, 9.5, False, INK)], PP_ALIGN.LEFT)
        if i < 2:
            s.line(240, y + 76, 240, y + 88, f"g_ln_{i}", C("46AB34"), 1.5, arrow=True)
        y += 88
    hb = s.rect(32, 400, 420, 52, "g_hub", fill=PALE2, rnd=0.3)
    box(hb, [("头号敌人：语义漂移", 11, True, C("BF8500")), ("引用“健康”但结论已错、无报错——契约冻结语义口径版本指针", 9, False, INK)])
    # 右：分色 + 遥测
    t = s.rect(480, 110, 448, 22, "h_ttl"); box(t, [("健康分分色处置（七维指标）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    HT = [("绿 ≥90", "例行周报", C("D3F0CE"), INK), ("黄 60-89", "7 日内 Owner 会诊", C("FFF0CC"), C("BF8500")),
          ("红 <60", "立即处置 · Agent 路由摘除", C("9C1B1B"), WHITE)]
    for i, (n, d, col, tc) in enumerate(HT):
        x = 480 + i * 152
        c = s.rect(x, 136, 144, 46, f"h_{i}", fill=col, rnd=0.12)
        box(c, [(n, 11, True, tc), (d, 8, False, tc)])
    t = s.rect(480, 196, 448, 22, "t_ttl"); box(t, [("怎么证明活着——消费遥测三指标", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    TM = [("调用成功率", "Agent 经 API/MCP 调目录"), ("采纳率", "AI 建议被业务采纳比例"), ("命中率", "真实业务问题答对率")]
    for i, (n, d) in enumerate(TM):
        x = 480 + i * 152
        c = s.rect(x, 222, 144, 60, f"tm_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        t = s.rect(x + 10, 230, 124, 20, f"tm_n_{i}"); box(t, [(n, 10.5, True, LGREEN)])
        t = s.rect(x + 10, 252, 124, 26, f"tm_d_{i}"); box(t, [(d, 8, False, GRAY)])
    qc = s.rect(480, 296, 448, 156, "p24_q", fill=PALE2, rnd=0.07)
    t = s.rect(496, 306, 416, 136, "p24_qt")
    box(t, [("两个“活证据”", 11.5, True, LGREEN),
            ("① M2 试点：目录从“找”变“调”——Agent 可调“已认证指标”", 10, False, INK),
            ("② FDE 验收：“平台外补表消失率”——没人绕开目录补表，才是真活了", 10, False, INK),
            ("防形式化铁律：目录厚度=AI 应用厚度，不强行铺厚", 10, True, LGREEN),
            ("诚实起点：消费遥测百丽现状“未启程”——这是远期形态，今天立标尺", 9, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：引用治理 L24/L79-125 ｜ 五方向 L67-70 ｜ 季总分析 L141-142", y=462)
    strip_styles(slide)

# ---------- P25 必问五题 ----------
def p25(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "领导必问五题速答",
                "选自季总关切预判 22 问；应答口径与正文各章一致（括注页码）", "④ 治理与行动 25/28", 118)
    gt = s.sp.add_table(6, 3, Pt(32), Pt(112), Pt(896), Pt(300))
    tb = gt.table
    for i, wd in enumerate([300, 480, 116]): tb.columns[i].width = Pt(wd)
    rows = [("问题", "应答", "详见"),
            ("和我们已有的数据目录什么关系？\n推倒重来吗？", "绝不重建：存量三级升级为“作业目录底座”，AI 目录是新增第三套，L1/L2 完全继承——登记过的资产一条不作废", "P12"),
            ("会不会又建成形式化台账、\n无人维护？", "防了两手：事理 L0/L1 起步不硬上本体；目录厚度=AI 应用厚度、不强行铺厚——活没活看消费遥测，不看条目数", "P7/P24"),
            ("Agent 权限和人一样管吗？", "更严：无信任默认+权限前置过滤（无权字段不进上下文）+动作三防；红线场景终端执行留人", "P23"),
            ("为什么现在做？\n我们 AI 应用够多吗？", "消费已真实存在：货品 AI 助理过万次、230 Skill 在建——目录是让它们规模化供给的前提", "P7"),
            ("怎么证明它活了？", "消费遥测（调用成功率/采纳率）+对比数据：试点 W6 先出初版对比，M2 出正式报告", "P24")]
    for r, row in enumerate(rows):
        for c in range(3):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(8); cell.margin_top = cell.margin_bottom = Pt(3)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            if r == 0:
                set_run(p.add_run(), row[c], 11, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN
            else:
                set_run(p.add_run(), row[c], 10 if c == 1 else 10.5, c != 1, BLUE_LBL if c == 0 else (LGREEN if c == 2 else INK))
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    b = hband(s, 32, 424, 896, 26, "p25_band")
    t = s.rect(48, 427, 860, 20, "p25_b")
    box(t, [("完整 22 问应答手册见研究文档（季总分析第三部分）——本页为高频五问", 9.5, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 L88-142（Q1:96/Q21:141/Q16:126/Q4:99/Q22:142）", y=458)
    strip_styles(slide)

# ---------- P26 三件事 ----------
def p26(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "三件事今天就能开始：填空 30 分钟、签一份契约、回一封邮件",
                "按五角色对号入座——每个角色的最小行动都只要一封邮件的量", "④ 治理与行动 26/28", 118)
    ACTS = [("业务专家", "填一次 29 句话", "30 分钟 × 2-3 次 · 填空式非访谈", "钩子：AI 替你答重复问题，\n你就是这个领域的定义者"),
            ("数据同学", "签一份引用契约", "一次性 30 分钟 · 事实开放+契约签署", "你的表从此被 291 个工位\n按规矩调用"),
            ("管理者", "回一封邮件", "为域内锚点背书 + 协调专家时间", "“一封邮件级别的支持”，\n换整个域的资产上线")]
    for i, (who, act, cost, gain) in enumerate(ACTS):
        x = 32 + i * 300
        c = s.rect(x, 112, 288, 200, f"act_{i}", rnd=0.07)
        grad(c)
        ic = s.rect(x + 124, 126, 40, 40, f"act_ic_{i}", fill=WHITE, line=C("008B00"), lw=1.2, rnd=0.5)
        box(ic, [(["✎", "✍", "✉"][i], 16, True, LGREEN)])
        t = s.rect(x + 14, 176, 260, 22, f"act_w_{i}"); box(t, [(who, 11, True, GRAY)])
        t = s.rect(x + 14, 200, 260, 26, f"act_a_{i}"); box(t, [(act, 15, True, LGREEN)])
        t = s.rect(x + 14, 230, 260, 20, f"act_c_{i}"); box(t, [(cost, 9, False, C("BF8500"))])
        t = s.rect(x + 14, 254, 260, 48, f"act_g_{i}"); box(t, [(gain.replace("\n", ""), 9.5, False, INK)], PP_ALIGN.LEFT)
    b1 = s.rect(32, 330, 896, 44, "p60", fill=C("008B00"), rnd=0.10)
    box(b1, [("“第一个 L3 六十分万岁——跑通方法比完美交付重要，卡点全记录”", 13, True, WHITE)])
    b2 = hband(s, 32, 388, 896, 60, "p26_band")
    t = s.rect(52, 398, 856, 40, "p26_b")
    box(t, [("个人启动路线：知识准备（2 周业余）→ 试点冲刺（6 周工作）→ 扩展；", 10.5, False, INK),
            ("散会前只需要想一件事：你哪个业务判断最常被人问——那就是你的第一张填空卷", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：实施指南 L94-96/L150-158 ｜ 问题清单v3 L106 ｜ 季总分析 L117/L133", y=458)
    strip_styles(slide)

# ---------- P27 金句收尾 ----------
def p27(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    a = s.rect(120, 96, 56, 4, "p27_acc", fill=BRAND)
    t = s.rect(120, 130, 720, 150, "p27_q")
    box(t, [("目录建设的实质，", 30, True, INK), ("就是把百丽二十年工程化资产", 30, True, INK),
            ("做一次“AI 化转译”。", 30, True, LGREEN)])
    t = s.rect(120, 300, 720, 30, "p27_sub")
    box(t, [("转译完成之日，就是 AI 读懂百丽之时", 15, False, GRAY)])
    mini = [("五层目录", "L1→L5 · 291 工位"), ("三套衔接", "引用不搬迁 · 结果回流"),
            ("六步识别", "判定≥3含①② · 对账闭合"), ("三件行动", "填空 · 契约 · 邮件")]
    for i, (n, d) in enumerate(mini):
        x = 120 + i * 182
        c = s.rect(x, 360, 170, 58, f"p27_m_{i}", fill=PALE2, rnd=0.10)
        t = s.rect(x + 12, 368, 146, 20, f"p27_mn_{i}"); box(t, [(n, 11, True, LGREEN)])
        t = s.rect(x + 12, 390, 146, 22, f"p27_md_{i}"); box(t, [(d, 8.5, False, GRAY)])
    t = s.rect(120, 448, 720, 20, "p27_src"); box(t, [("出处：季总分析 L378 ｜ 五方向 L77", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    strip_styles(slide)

# ---------- P28 结尾 ----------
def p28(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    t = s.rect(120, 170, 720, 60, "p28_t"); box(t, [("谢 谢 ｜ 请领导批示", 30, True, INK)])
    a = s.rect(432, 244, 56, 4, "p28_acc", fill=BRAND)
    t = s.rect(120, 270, 720, 26, "p28_s")
    box(t, [("恳请对三目录架构立项路径、试点域选择与资源投入给予指示", 12, False, GRAY)])
    b = hband(s, 120, 340, 720, 70, "p28_band")
    t = s.rect(140, 350, 680, 50, "p28_b")
    box(t, [("汇报人：张北海 ｜ 科技中心 · 数据中台部 · 数据治理组 ｜ 2026 年 10 月", 12, False, INK),
            ("方法论依据：15 篇专题研究 · 173 问理论总报告 · L1-L5 定稿五列表 V3.0 · 编织方法论（人类使用版 V1.0）", 9, False, GRAY)], PP_ALIGN.LEFT)
    strip_styles(slide)

if __name__ == "__main__":
    prs = open_deck()
    for fn in (p21, p22, p23, p24, p25, p26, p27, p28):
        fn(prs)
    prs.save(DECK)
    print("batch4 appended, slides:", len(prs.slides._sldIdLst))
