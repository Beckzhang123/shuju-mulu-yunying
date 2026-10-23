#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""语义化重构 v2：吸收总图集技巧——语义域分区(zone)·关系连线+边标签(edge)·大身份锚点(anchor)·真图形(漏斗/循环/汇聚)
重设计 P4/P9/P10/P11/P15/P16/P17/P22/P24；其余页沿用原批次函数。"""
import sys, math; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import build_p01_07 as b1, build_p08_12 as b2, build_p13_20 as b3, build_p21_28 as b4

# ===== 图集词汇构件 =====
def zone(s, x, y, w, h, name, color, title, tcolor, sub=None):
    """语义域：大面积浅色分区 + 域标题（区域即语义）。"""
    c = s.rect(x, y, w, h, name, fill=color, rnd=0.03)
    t = s.rect(x + 14, y + 8, w - 28, 22, f"{name}_t"); box(t, [(title, 13.5, True, tcolor)], PP_ALIGN.LEFT)
    if sub:
        t2 = s.rect(x + 14, y + 30, w - 28, 16, f"{name}_s"); box(t2, [(sub, 8.5, False, GRAY)], PP_ALIGN.LEFT)
    return c

def anchor(s, cx, cy, d, name, label, fill=WHITE, line=LGREEN, tc=LGREEN, fs=15):
    """大身份锚点：圆形主节点（每域一个）。"""
    o = s.rect(cx - d/2, cy - d/2, d, d, name, fill=fill, line=line, lw=1.5, rnd=0.5)
    box(o, [(label, fs, True, tc)])
    return o

def node(s, x, y, w, h, name, lines, fill=WHITE, line=C("CDDFC8"), lw=0.9, rnd=0.12, align=PP_ALIGN.CENTER):
    """语义节点：白卡节点（承文字）。"""
    c = s.rect(x, y, w, h, name, fill=fill, line=line, lw=lw, rnd=rnd)
    box(c, lines, align)
    return c

def edge(s, x1, y1, x2, y2, name, label=None, color=None, lw=1.1, dash=None, arrow=True, lab_dy=-13, lab_w=96):
    """关系连线：带箭头与动词标签——关系语义显式（图集第一技巧）。"""
    ln = s.line(x1, y1, x2, y2, name, color or C("46AB34"), lw, dash, arrow)
    if label:
        mx, my = (x1 + x2)/2, (y1 + y2)/2 + lab_dy
        t = s.rect(mx - lab_w/2, my - 8, lab_w, 15, f"{name}_lab", fill=WHITE)
        box(t, [(label, 8, False, color or C("46AB34"))])
    return ln

# ============ P4 范式转移（图集p8式：双域+身份锚点+镜像行） ============
def p4_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "数据的第一消费者正在从人变成 Agent，目录必须换范式",
                "三个隐性假设同时失效——这是范式转移，不是版本升级", "① 时代之问 4/28", 118)
    zone(s, 32, 112, 424, 336, "zn_l", BLUE_BG, "✕ 人的时代 · 目录为人浏览而建", BLUE_LBL, "关键词搜索 · 点开卡片 · 覆盖率考核")
    zone(s, 516, 112, 412, 336, "zn_r", PALE2, "✓ Agent 的时代 · 机器消费优先", LGREEN, "语义直连 · 调用即所得 · 密度+信任")
    anchor(s, 100, 176, 52, "anc_l", "人", fill=WHITE, line=BLUE_LBL, tc=BLUE_LBL, fs=17)
    anchor(s, 588, 176, 52, "anc_r", "AI", fill=WHITE, line=LGREEN, tc=LGREEN, fs=17)
    t = s.rect(132, 152, 300, 46, "anc_l_d"); box(t, [("消费者 = 人", 11, True, BLUE_LBL), ("目录是“账册”", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    t = s.rect(620, 152, 292, 46, "anc_r_d"); box(t, [("消费者 = Agent", 11, True, LGREEN), ("目录是“知识网络”", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    ROWS = [("假设一 · 消费者是人", "Agent 不会“看卡片”：要结构化字段、API、机器可读语义", "换通道", "可发现 · 可理解", "语义查询 / API / 向量检索"),
            ("假设二 · 目的是“找”", "AI 要的是“调”上来直接用——找不到是 fail，调不通也是 fail", "变动作", "可消费 · 可调通", "一次调用即所得"),
            ("假设三 · 价值在覆盖", "一万个空壳卡片，不如一个高密度、高信任的资产", "改标尺", "可信 · 可约束", "密度 + 信任度 = 生死线")]
    y = 214
    for i, (lh, ld, verb, rh, rd) in enumerate(ROWS):
        lc = node(s, 48, y, 252, 66, f"mir_l_{i}", [(lh, 10.5, True, BLUE_LBL), (ld[:19], 8, False, GRAY)], fill=WHITE, line=C("B5D1EB"), align=PP_ALIGN.LEFT)
        ar = s.add(MSO_SHAPE.RIGHT_ARROW, 312, y + 24, 60, 18, f"mir_ar_{i}"); solid(ar, C("6AC464"))
        tb = s.rect(310, y + 2, 64, 16, f"mir_v_{i}"); box(tb, [(verb, 8, True, C("BF8500"))])
        rc = node(s, 384, y, 60, 66, f"mir_lm_{i}", [("失效", 10, True, RED_TXT)])
        node(s, 532, y, 380, 66, f"mir_r_{i}", [(rh, 10.5, True, LGREEN), (rd, 8.5, False, INK)], fill=WHITE, line=C("A8DFA0"), align=PP_ALIGN.LEFT)
        y += 76
    t = s.rect(444, 130, 80, 26, "p4_vs", fill=WHITE, line=AMBER, lw=1.5, rnd=0.5)
    box(t, [("范式转移", 10.5, True, C("BF8500"))])
    b = hband(s, 32, 458, 896, 24, "p4_band")
    t = s.rect(48, 461, 700, 18, "p4_q"); box(t, [("“老目录追求广度，新目录追求密度＋信任度——这是范式转移，不是版本升级”", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(750, 461, 170, 18, "p4_src"); box(t, [("五方向深度规划 L28-36", 8, False, GRAY)], PP_ALIGN.RIGHT)
    strip_styles(slide)

# ============ P9 五层结构（嵌套容器 + 工位节点图） ============
def p9_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五层结构：10 条价值链 → 291 个任务锚点 → 四类资产 → 五类细粒度",
                "左：层级嵌套（容器即归属）；右：一个“工位”的节点解剖（连线即挂载）", "② 总体架构 9/28", 118)
    # 左：嵌套容器 L1⊃L2⊃L3⊃(L4/L5)
    zone(s, 32, 112, 470, 350, "nest_l1", C("E1F3E0"), "L1 主题域分组 · 10 条价值链（继承流程架构）", C("2A669B"))
    zone(s, 52, 148, 430, 296, "nest_l2", C("E8F6E3"), "L2 主题域 · 61 个业务模式（60 有锚 + 9.11 零锚注记）", C("2A669B"))
    zone(s, 72, 184, 390, 240, "nest_l3", WHITE, "L3 任务锚点 · 291 个 ★核心层", LGREEN)
    s.rect(72, 184, 390, 2.5, "nest_l3_acc", fill=BRAND)
    for i, (nm, d) in enumerate([("1.1-A01 开关店价值评估", "预算域"), ("2.2-A04 数据洞察与分析", "企划域"), ("4-04 补货建议", "供应链域"), ("10.3 域内 IT 任务", "科技域")]):
        x = 88 + (i % 2) * 186; y = 226 + (i // 2) * 56
        node(s, x, y, 176, 44, f"n3_{i}", [(nm, 9, True, INK), (f"{d}", 7.5, False, GRAY)])
    t = s.rect(88, 342, 360, 16, "n3_more"); box(t, [("…… 共 291 个，按业务价值流排序", 8, False, GRAY)], PP_ALIGN.LEFT)
    n4 = node(s, 88, 362, 358, 50, "nest_l4", [("L4 可实例化管理单元", 10.5, True, LGREEN), ("四类资产挂接：训｜事｜理｜推", 8.5, False, INK)], fill=C("F1F5F8"))
    t = s.rect(100, 400, 334, 14, "nest_l5"); box(t, [("L5 细粒度：字段 / Chunk / Triple / 单条语义 / 推理实例", 7.5, False, GRAY)])
    # 右：工位节点解剖（图集节点-连线式）
    t = s.rect(520, 108, 408, 20, "ws_ttl"); box(t, [("一个“工位”长什么样 —— 1.1-A01 的节点解剖", 12, True, LGREEN)], PP_ALIGN.LEFT)
    hubn = node(s, 628, 136, 192, 46, "ws_hub", [("任务锚点 1.1-A01", 12, True, WHITE), ("开关店价值评估", 8.5, False, C("E8F6E3"))], fill=C("008B00"))
    AN = [("训", "开关店案例SFT+回报测算COT", "1:1", 532, 208), ("事", "门店/POS/租金/客流 · N:M引用", "N:M", 652, 208),
          ("理", "评估指标本体L2 · H2审批留人", "1:1", 532, 300), ("推", "评分+判定+报告 · 逐项确认", "1:1", 652, 300)]
    for i, (n, d, m, x, y) in enumerate(AN):
        anchor(s, x + 26, y + 24, 40, f"ws_a_{i}", n, fill=WHITE, line=C("6AC464"), tc=LGREEN, fs=13)
        node(s, x + 54, y, 152, 48, f"ws_n_{i}", [(d[:17], 8.5, False, INK)], fill=C("F7FBF5"), align=PP_ALIGN.LEFT)
        sx = x + 26
        edge(s, sx + (14 if x < 600 else -14), y + 24 - (10 if y < 250 else -10) if False else y + 24, 724 if x < 600 else 724, y + 24 - 12 if y == 208 else 182, f"ws_e_{i}", m, C("46AB34"), 1.0, lab_dy=-6, lab_w=44)
    ln = s.line(724, 182, 724, 196, "ws_hub_ln", C("008B00"), 1.4, arrow=True)
    # 底部语义注
    b = hband(s, 520, 366, 408, 68, "ws_band")
    t = s.rect(536, 374, 380, 52, "ws_bt")
    box(t, [("挂载语义（连线即关系）", 10, True, LGREEN),
            ("实线 1:1 = 专属归属（理/训/推）｜ 虚线 N:M = 引用不搬迁（事）", 9, False, INK),
            ("红线锚（H1/H2）事理强制 L2 本体 + 终端执行留人", 9, False, INK)], PP_ALIGN.LEFT)
    src_note(s, "出处：定稿五列表 L3/L9 ｜ L3 概念解构 L25-26 ｜ 层级节奏：L1/L2 按年 · L3 按季 · L4/L5 按 T+1", y=480)
    strip_styles(slide)

# ============ P10 三套目录（图集p10式：三域+域间关系线） ============
def p10_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "三套目录：物理三套、逻辑一套、双向流动、终态一底座三视图",
                "三个语义域各司其职，域间关系线即衔接机制（引用与回流）", "② 总体架构 10/28", 118)
    badges = [("物理 · 三套", "各有五层与 Owner"), ("逻辑 · 一套", "L1/L2 同源 · 7+1 术语"), ("机制 · 双向", "引用消费 ⇄ 结果回流"), ("终态 · 三视图", "本体底座贯通")]
    for i, (a, b_) in enumerate(badges):
        x = 32 + i * 224
        c = s.rect(x, 110, 212, 32, f"bd_{i}", fill=PALE2, rnd=0.2)
        box(c, [(f"{a} ｜ {b_}", 8.5, True, LGREEN)])
    ZS = [(32, "zn_op", BLUE_BG, "作业侧目录", BLUE_LBL, "业务对象", "订单 / 客户 / 物料", "1800+（华为实践）", "GPO · 年度变更", "事务流程：行级·强一致"),
          (356, "zn_an", C("F1F5F8"), "分析侧目录", C("52616B"), "分析主题", "多维聚合 · 口径统一", "880+（华为实践）", "分析 Owner · 季度", "多维分析：汇总·批量"),
          (680, "zn_ai", PALE2, "AI 数据资产目录", LGREEN, "AI 业务任务", "291 个任务锚点（百丽定稿）", "推理闭环：事实+事理+行动", "AI 领域 Owner · T+1", "AI 推理与训练消费")]
    for x, nm, col, ttl, tc, anch1, anch2, scale, own, cons in ZS:
        zone(s, x, 152, 248, 250, nm, col, ttl, tc)
        anchor(s, x + 46, 216, 46, f"{nm}_a", "L3", fill=WHITE, line=tc, tc=tc, fs=13)
        node(s, x + 78, 196, 158, 40, f"{nm}_n1", [(anch1, 9.5, True, tc), (anch2[:14], 7.5, False, GRAY)], align=PP_ALIGN.LEFT)
        for j, (lab, val) in enumerate([("规模", scale), ("节奏/Owner", own), ("消费者", cons)]):
            t = s.rect(x + 16, 252 + j * 30, 62, 22, f"{nm}_k{j}"); box(t, [(lab, 8, False, GRAY)])
            t = s.rect(x + 80, 252 + j * 30, 156, 22, f"{nm}_v{j}"); box(t, [(val, 8.5, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(x + 16, 344, 216, 40, f"{nm}_ft"); box(t, [("四个共用兜底：L1/L2 同源 · 登记一次归属方", 7.5, False, GRAY)])
    # 域间关系线（图集技巧：关系是第一公民）
    edge(s, 280, 240, 356, 240, "e_op_ai", "视图/MCP 引用", C("46AB34"), 1.4, dash="dash", lab_dy=-12, lab_w=86)
    edge(s, 604, 240, 680, 240, "e_an_ai", "引用 · 不搬迁", C("46AB34"), 1.4, dash="dash", lab_dy=-12, lab_w=80)
    edge(s, 680, 288, 604, 288, "e_ai_an", "推理结果回流（经业务确认）", C("008B00"), 1.4, lab_dy=10, lab_w=150)
    edge(s, 356, 288, 280, 288, "e_ai_op", "转化登记 · AI 留关联", C("008B00"), 1.4, lab_dy=10, lab_w=130)
    b = hband(s, 32, 414, 896, 30, "p10_band")
    t = s.rect(48, 419, 700, 20, "p10_b")
    box(t, [("“数据一份、骨架一套、语义一套、目录三套”——引用衔接 + 本体贯通，不是三选一", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：三套.md:11-59 ｜ 口径：1800+/880+ 系华为实践数据（非百丽），291 为百丽定稿实数", y=452)
    strip_styles(slide)

# ============ P11 衔接闭环（三崩法压缩 + 真循环图） ============
def p11_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "强行合并三种崩法、各自孤岛三种崩法——“三套＋引用＋贯通”才是正确解",
                "上：六种失败模式速览；下：衔接机制真实循环（边标签即规则）", "② 总体架构 11/28", 118)
    for i, (ttl, tc, bg, its) in enumerate([
            ("✕ 强行合并", BLUE_LBL, BLUE_BG, ["语义锚点错乱 · 节奏拖累 · 责任混乱"]),
            ("✕ 各自孤岛", BLUE_LBL, BLUE_BG, ["语义漂移 · 消费成本爆炸 · 闭环断裂"]),
            ("✓ 正确解", LGREEN, PALE2, ["三套各司其职 + 引用衔接 + 终态本体贯通"])]):
        x = 32 + i * 300
        c = s.rect(x, 112, 288, 56, f"c3_{i}", fill=bg, rnd=0.08)
        box(c, [(ttl, 12, True, tc), (its[0], 8.5, False, INK)])
    # 循环图：源侧资产 → 引用 → AI目录 → 推理产出 → 业务确认 → 转化登记 → 回到源侧
    t = s.rect(32, 184, 300, 20, "cy_ttl"); box(t, [("衔接机制：一圈转出价值闭环", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    n1 = node(s, 60, 226, 210, 60, "cy_n1", [("作业侧 / 分析侧资产", 11.5, True, BLUE_LBL), ("归属与责任不变", 8.5, False, GRAY)], fill=WHITE, line=C("B5D1EB"), lw=1.2)
    n2 = node(s, 620, 226, 210, 60, "cy_n2", [("AI 目录 · L4", 11.5, True, LGREEN), ("登记引用 + 推理留痕", 8.5, False, GRAY)], fill=PALE2, line=C("A8DFA0"), lw=1.2)
    n3 = node(s, 620, 350, 210, 60, "cy_n3", [("业务确认", 11.5, True, INK), ("采纳进入业务流程", 8.5, False, GRAY)], fill=WHITE)
    n4 = node(s, 60, 350, 210, 60, "cy_n4", [("转化登记", 11.5, True, INK), ("成为源侧新资产", 8.5, False, GRAY)], fill=WHITE)
    ar1 = s.add(MSO_SHAPE.RIGHT_ARROW, 290, 240, 312, 24, "cy_ar1"); solid(ar1, C("6AC464"))
    box(ar1, [("正向 ｜ 视图 / MCP 引用 · 无须物理搬迁", 9.5, True, WHITE)])
    ar2 = s.line(725, 286, 725, 350, "cy_ar2", C("46AB34"), 1.6, arrow=True)
    t = s.rect(738, 300, 130, 30, "cy_ar2t"); box(t, [("AI 推理产出", 8.5, False, INK)], PP_ALIGN.LEFT)
    ar3 = s.add(MSO_SHAPE.LEFT_ARROW, 290, 364, 312, 24, "cy_ar3"); solid(ar3, C("008B00"))
    box(ar3, [("反向 ｜ 确认后转化 · AI 侧留转化关联", 9.5, True, WHITE)])
    ar4 = s.line(165, 350, 165, 286, "cy_ar4", C("008B00"), 1.6, arrow=True)
    t = s.rect(178, 302, 100, 30, "cy_ar4t"); box(t, [("资产增值", 8.5, False, INK)], PP_ALIGN.LEFT)
    qc = s.rect(340, 296, 312, 44, "cy_hub_q", fill=PALE2, rnd=0.3)
    box(qc, [("“AI 目录的 L4 是参考文献，作业/分析目录才是编目系统”", 9.5, True, LGREEN), ("——类比金句（辨析.md:39）", 7.5, False, GRAY)])
    src_note(s, "出处：三套.md:21-59 ｜ 回流判定：确认前=AI 侧推理实例；确认后=源侧新资产 + AI 留关联", y=424)
    strip_styles(slide)

# ============ P15 L3（中心节点 + 排除虚线 + 定义带） ============
def p15_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L3 任务锚点：AI 替人执行的任务——四个“不是”挡在门外",
                "中心节点=登记对象；虚线排除=易混对象；下挂=工位的三重供给", "③ 编织方法 15/28", 118)
    defs = [("一句话", "AI Agent 的“工位”"), ("正式", "任务管理单元（事实+事理+行动）"), ("操作性", "锚点登记表 8 列填得出")]
    for i, (a, b_) in enumerate(defs):
        x = 32 + i * 300
        c = s.rect(x, 110, 288, 34, f"df_{i}", fill=PALE2, rnd=0.15)
        box(c, [(f"{a}定义 ｜ {b_}", 9.5, True, LGREEN)])
    # 中心 + 四排除（节点-连线）
    hub = node(s, 388, 158, 190, 56, "l3_hub", [("L3 任务锚点", 14, True, WHITE), ("一个锚=一个最小决策单元", 8.5, False, C("E8F6E3"))], fill=C("008B00"))
    NOS = [("流程", "含几十个决策点，颗粒度崩溃", 60, 168), ("系统", "换供应商就重编", 60, 224),
           ("部门", "组织年年调，目录年年重排", 60, 280), ("Agent", "年年换代——“登记手机号不是手机”", 60, 336)]
    for i, (n, d, x, y) in enumerate(NOS):
        node(s, x, y, 200, 46, f"no_{i}", [(f"✕ {n}", 10.5, True, BLUE_LBL), (d[:17], 7.5, False, GRAY)], fill=BLUE_BG, line=C("B5D1EB"))
        edge(s, x + 200, y + 23, 388, 186, f"noe_{i}", "不是", RED_TXT, 1.0, dash="dash", lab_dy=-8, lab_w=40)
    # 右侧：三理由 + 三供给
    t = s.rect(620, 158, 308, 20, "ok_t"); box(t, [("✓ 配当 L3 的三个理由", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    for i, (a, b_) in enumerate([("单一可评估目标", "“流失预警”有明确口径，可考核"),
                                  ("稳定对象", "Agent 换代任务不变；任务退役 Agent 还在"),
                                  ("判断类工作", "AI 独立判断并输出——每决策点一个 L3")]):
        y = 184 + i * 46
        qmark(s, 624, y + 3, 14, f"okm_{i}", LGREEN, "✓")
        t = s.rect(644, y, 284, 20, f"okh_{i}"); box(t, [(a, 10, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(644, y + 20, 284, 18, f"okd_{i}"); box(t, [(b_, 8, False, GRAY)], PP_ALIGN.LEFT)
    zone(s, 60, 396, 518, 74, "sup_z", C("F1F5F8"), "工位的三重供给（连线即挂载）", C("52616B"))
    for i, (n, m) in enumerate([("事实 · N:M", "引用不搬迁"), ("事理 · 1:1", "三级台阶"), ("推理 · 1:1", "确认后回流")]):
        x = 84 + i * 168
        anchor(s, x + 22, 440, 38, f"sup_{i}", n.split(" · ")[0], fill=WHITE, line=C("6AC464"), tc=LGREEN, fs=11)
        t = s.rect(x + 46, 424, 118, 34, f"supt_{i}"); box(t, [(m, 8.5, False, INK)], PP_ALIGN.LEFT)
        edge(s, x + 42, 434, 483, 406, f"supe_{i}", m.split(" ")[0][:3], C("46AB34"), 1.0, lab_dy=-4, lab_w=42)
    src_note(s, "出处：人类使用版 L15/L224 ｜ 粒度研究 L23 ｜ L3 概念解构 L25-26 ｜ 训练资产亦 1:1（纯 RAG 类不设，见 P18）", y=480)
    strip_styles(slide)

# ============ P16 识别双法（下钻链 + 向心汇聚 + 对账合流） ============
def p16_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L3 识别：自上而下 × 自下而上双向校准，对账闭合零遗漏",
                "左链下钻（应有什么）· 右阵上推（实际有什么）· 底部合流（出锚或进排除）", "③ 编织方法 16/28", 118)
    # 左：T2B 下钻链（节点+箭头+边标签）
    zone(s, 32, 110, 420, 268, "t2b_z", C("F1F5F8"), "自上而下 T2B · 从流程架构下推（精度最高）", C("52616B"))
    T2B = [("流程 L3/L4", "255 业务能力 · 438 节点", 136), ("决策点扫描", "十动词雷达（判断/评估/预测…）", 186),
           ("伞形下探", "L4 伞形编排 → 下探 L5", 236), ("锚点成型", "拆分（>10 事理/步骤>8）· 合并（>60% 共享）", 286)]
    for i, (n, d, y) in enumerate(T2B):
        node(s, 60, y, 240, 38, f"t2n_{i}", [(n, 10.5, True, INK), (d[:22], 7.5, False, GRAY)], fill=WHITE, line=C("CDDFC8"))
        t = s.rect(306, y + 4, 132, 30, f"t2l_{i}"); box(t, [(["输入", "扫描", "下探", "成型"][i], 8, True, C("46AB34"))])
        if i < 3:
            s.line(180, y + 38, 180, y + 48, f"t2e_{i}", C("46AB34"), 1.6, arrow=True)
    # 右：B2T 汇聚阵
    zone(s, 476, 110, 452, 268, "b2t_z", PALE2, "自下而上 B2T · 从存量与痛点反推（起步最快）", LGREEN)
    B2T = [("存量 AI 用例", "用例当草案"), ("7385 指标", "关注点清单"), ("群高频问题", "反复要的表"), ("报表反推", "背后是决策点")]
    for i, (n, d) in enumerate(B2T):
        x = 496 + (i % 2) * 212; y = 288 + (i // 2) * 40
        node(s, x, y, 200, 34, f"b2n_{i}", [(f"{n} · {d}", 8.5, False, INK)], fill=WHITE, line=C("CDDFC8"))
        edge(s, x + 100, y, 702, 236, f"b2e_{i}", None, C("46AB34"), 1.0, lab_dy=-6, lab_w=10)
    node(s, 612, 190, 180, 40, "b2_hub", [("锚点草案", 11.5, True, LGREEN), ("反向补六条判定 + L4 资产", 7.5, False, GRAY)], fill=WHITE, line=C("A8DFA0"), lw=1.2)
    # 底部：合流
    s.line(240, 378, 400, 412, "fl_1", C("008B00"), 1.8, arrow=True)
    s.line(700, 378, 560, 412, "fl_2", C("008B00"), 1.8, arrow=True)
    ck = s.rect(360, 412, 240, 44, "p16_check", fill=C("008B00"), rnd=0.12)
    box(ck, [("对账闭合 · 零遗漏", 12.5, True, WHITE), ("每 L3/L4 出锚或进排除（台账留痕）", 8, False, C("E8F6E3"))])
    t = s.rect(620, 416, 308, 40, "p16_ev"); box(t, [("实证：两轮校准 371→291（净减 80）", 9.5, True, INK), ("排除率约 1/3——删掉的每一个都有台账", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L69-84/L146-150 ｜ 实施指南 L66-79 ｜ 六条判定（≥3 含①②）详表见宣贯版 6.4/6.5", y=480)
    strip_styles(slide)

# ============ P17 291 的账（真漏斗 + 带轴分布图） ============
def p17_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "291 个锚点的账：两轮校准 371→291，账面全部闭合",
                "左：校准漏斗（真梯形）；右：10 域分布（带量纲条形）；右上：独立质检结论", "③ 编织方法 17/28", 118)
    t = s.rect(32, 108, 420, 20, "fn_t"); box(t, [("两轮校准漏斗", 12, True, LGREEN)], PP_ALIGN.LEFT)
    f1 = s.add(MSO_SHAPE.TRAPEZOID, 92, 136, 300, 64, "fn1"); solid(f1, C("A8DFA0"), None)
    f1.rotation = 180
    box(f1, [("第一轮推断 371 锚", 12, True, INK)])
    s.line(242, 200, 242, 218, "fne1", C("46AB34"), 1.6, arrow=True)
    t = s.rect(112, 202, 260, 15, "fn_n1"); box(t, [("净减 80 = 合并 47 · 删除 12 · 口径收窄", 8, False, GRAY)])
    f2 = s.add(MSO_SHAPE.TRAPEZOID, 122, 220, 240, 60, "fn2"); solid(f2, C("008B00"), None)
    f2.rotation = 180
    box(f2, [("两轮校准定稿 291 锚", 12, True, WHITE)])
    t = s.rect(32, 288, 420, 18, "fn_d10"); box(t, [("域 10 单列：227 个 L4 校准 179→102（合并 27 组 / 删除 12）", 8.5, False, GRAY)])
    f3 = s.add(MSO_SHAPE.TRAPEZOID, 92, 314, 300, 54, "fn3"); solid(f3, C("D3F0CE"), None)
    f3.rotation = 180
    box(f3, [("候选决策点（动词雷达全量）", 10, False, INK)])
    s.line(242, 368, 242, 384, "fne2", C("46AB34"), 1.6, arrow=True)
    t = s.rect(122, 368, 240, 15, "fn_n2"); box(t, [("六条判定 · 排除率约 1/3", 8, False, GRAY)])
    f4 = s.add(MSO_SHAPE.TRAPEZOID, 122, 386, 240, 52, "fn4"); solid(f4, C("6AC464"), None)
    f4.rotation = 180
    box(f4, [("出锚 291 ＋ 排除台账 100% 留痕", 10.5, True, WHITE)])
    # 右：分布（带基轴线=真实图表感）
    t = s.rect(500, 108, 428, 20, "bar_t"); box(t, [("291 × 10 域分布（锚点数）", 12, True, LGREEN)], PP_ALIGN.LEFT)
    DOM = [("1 预算OTB", 6), ("2 商品企划", 8), ("3 研发设计", 12), ("4 供应链", 32), ("5 市场营销", 36),
           ("6 商品运营", 15), ("7 零售运营", 15), ("8 财务管理", 34), ("9 人力资源", 31), ("10 信息科技", 102)]
    y = 134; mv = 102
    s.line(612, 130, 612, 396, "axis", C("92D050"), 1.0)
    for i, (n, v) in enumerate(DOM):
        t = s.rect(500, y, 106, 18, f"dn_{i}"); box(t, [(n, 8.5, False, INK)], PP_ALIGN.RIGHT)
        w = max(8, int(v / mv * 226))
        s.rect(616, y + 3, w, 12, f"db_{i}", fill=C("008B00") if v == 102 else C("6AC464"), rnd=0.3)
        t = s.rect(622 + w, y, 36, 18, f"dv_{i}"); box(t, [(str(v), 9, True, INK)], PP_ALIGN.LEFT)
        y += 26
    t = s.rect(612, 398, 200, 14, "axis_lab"); box(t, [("0 ———————→ 102 锚", 7.5, False, GRAY)], PP_ALIGN.LEFT)
    qa = s.rect(500, 416, 428, 58, "p17_qa", fill=PALE2, rnd=0.08)
    t = s.rect(514, 422, 400, 46, "p17_qat")
    box(t, [("独立七维审查：Critical 0 · 8 Major 全修 · 12 Minor 留下版", 9.5, True, LGREEN),
            ("“无编造、无缺失、无 ID 冲突、账面全部闭合”——机读复核后放行", 9, False, INK)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L76-82/L206/L225-226 ｜ QA L26/L34/L39 ｜ 438=128+83+227", y=480)
    strip_styles(slide)

# ============ P22 链路枢纽（真辐射网络 + 边标签 + 回流弧） ============
def p22_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "目录是任务-Agent-Skill-API 链路的注册与路由层",
                "枢纽辐射图：边标签即注册关系；虚线回弧即价值回流", "④ 治理与行动 22/28", 118)
    hub = anchor(s, 480, 250, 120, "p22_hub", "目录", fill=C("008B00"), line=C("008B00"), tc=WHITE, fs=20)
    t = s.rect(408, 316, 144, 30, "p22_hubsub"); box(t, [("注册 · 路由 · 治理 · 计量", 8.5, False, GRAY)])
    SAT = [("任务", "L3 登记任务锚点", "登记", 190, 150), ("Agent", "目录节点的外壳字段", "外壳", 770, 150),
           ("Skill", "数据类 Skill 供给契约 → L4", "契约", 190, 350), ("API", "绑定类型 = L4 挂接属性", "绑定", 770, 350)]
    for i, (n, d, lab, x, y) in enumerate(SAT):
        node(s, x - 84, y - 30, 168, 60, f"sat_{i}", [(n, 12.5, True, LGREEN), (d[:18], 8, False, GRAY)], fill=PALE2, line=C("A8DFA0"), lw=1.1)
        ex, ey = x + (84 if x < 480 else -84), y + (0)
        edge(s, ex if x > 480 else ex, ey, 480 - (44 if x < 480 else -44), 250 - (32 if y < 250 else -32), f"se_{i}", lab, C("46AB34"), 1.3, dash=None, lab_dy=-10, lab_w=44)
    # 链路外环流向（任务→Agent→Skill→API）
    for (x1, y1, x2, y2) in [(274, 150, 686, 150), (274, 350, 686, 350)]:
        pass
    top = s.add(MSO_SHAPE.RIGHT_ARROW, 288, 118, 384, 16, "ring_top"); solid(top, C("D3F0CE"), C("46AB34"), 1.0)
    box(top, [("链路流向：任务 → Agent → Skill → API（2025 货品 AI 助理退厂场景过万次）", 8.5, True, C("2A669B"))])
    bot = s.add(MSO_SHAPE.LEFT_ARROW, 288, 386, 384, 16, "ring_bot"); solid(bot, C("E1F3E0"), C("46AB34"), 1.0)
    box(bot, [("MCP 标准接口打通（2023 底单点难解 → MCP 后重启）", 8.5, True, C("2A669B"))])
    rb = s.line(480, 312, 480, 386, "p22_ret", C("008B00"), 1.6, dash="dash", arrow=True)
    t = s.rect(494, 336, 150, 30, "p22_rett"); box(t, [("推理结果回流", 8.5, True, LGREEN), ("确认后转化源侧资产", 7.5, False, GRAY)], PP_ALIGN.LEFT)
    qb = hband(s, 32, 424, 896, 30, "p22_band")
    t = s.rect(48, 429, 760, 20, "p22_q")
    box(t, [("“目录让 230 个 Skill 找到该调什么数、按什么规则调”——汇报标准话术（季总分析 L81）", 11, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：季总分析 T18 L33 / B2 L67/L81 ｜ 粒度研究 L16/L23", y=462)
    strip_styles(slide)

# ============ P24 治理循环（三角循环 + 分色 + 遥测） ============
def p24_v2(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "治理三板斧守住接缝，消费遥测证明目录活着",
                "左：契约-监控-通知三角循环（边标签即触发条件）；右：分色处置与三个活指标", "④ 治理与行动 24/28", 118)
    zone(s, 32, 110, 440, 300, "gz", C("F1F5F8"), "治理三层闭环", C("52616B"))
    n1 = node(s, 172, 136, 160, 52, "g_n1", [("① 引用契约", 11.5, True, LGREEN), ("注册时 · 可校验可追责", 8, False, GRAY)])
    n2 = node(s, 60, 300, 160, 52, "g_n2", [("③ 变更通知", 11.5, True, LGREEN), ("影响分析 · 双跑/熔断", 8, False, GRAY)])
    n3 = node(s, 284, 300, 160, 52, "g_n3", [("② 健康度监控", 11.5, True, LGREEN), ("七维指标 · 运行时持续", 8, False, GRAY)])
    edge(s, 332, 188, 364, 300, "g_e1", "源侧变更", C("46AB34"), 1.4, lab_dy=-8, lab_w=64)
    edge(s, 284, 326, 220, 326, "g_e2", "契约版本更新", C("46AB34"), 1.4, lab_dy=-10, lab_w=80)
    edge(s, 140, 300, 220, 188, "g_e3", "发现漂移", C("46AB34"), 1.4, lab_dy=-8, lab_w=56)
    st = node(s, 210, 224, 84, 44, "g_star", [("语义健康", 9.5, True, C("BF8500")), ("★头号敌人", 8, False, C("BF8500"))], fill=C("FFF0CC"), line=C("BF8500"), lw=1.0)
    t = s.rect(52, 356, 400, 40, "g_sem")
    box(t, [("语义漂移：引用“健康”但结论已错、无报错——", 8.5, False, INK),
            ("契约冻结的不只是结构，还有语义口径的版本指针", 8.5, False, INK)], PP_ALIGN.LEFT)
    # 右：分色 + 遥测
    t = s.rect(496, 108, 432, 20, "h_t"); box(t, [("健康分分色处置", 12, True, LGREEN)], PP_ALIGN.LEFT)
    for i, (n, d, col, tc) in enumerate([("绿 ≥90", "例行周报", C("D3F0CE"), INK), ("黄 60-89", "7 日会诊", C("FFF0CC"), C("BF8500")), ("红 <60", "摘除路由", C("9C1B1B"), WHITE)]):
        x = 496 + i * 148
        c = s.rect(x, 132, 140, 44, f"h_{i}", fill=col, rnd=0.12)
        box(c, [(n, 10.5, True, tc), (d, 8, False, tc)])
    t = s.rect(496, 190, 432, 20, "tm_t"); box(t, [("消费遥测三指标（条目数不是成绩单）", 12, True, LGREEN)], PP_ALIGN.LEFT)
    for i, (n, d) in enumerate([("调用成功率", "Agent 经 API/MCP 调目录"), ("采纳率", "AI 建议被业务采纳"), ("命中率", "真实问题答对率")]):
        x = 496 + i * 148
        c = s.rect(x, 214, 140, 54, f"tm_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        t = s.rect(x + 10, 222, 120, 20, f"tmn_{i}"); box(t, [(n, 10, True, LGREEN)])
        t = s.rect(x + 10, 244, 120, 20, f"tmd_{i}"); box(t, [(d, 7.5, False, GRAY)])
    qc = s.rect(496, 282, 432, 128, "p24_q", fill=PALE2, rnd=0.07)
    t = s.rect(510, 290, 404, 112, "p24_qt")
    box(t, [("两个“活证据”", 11, True, LGREEN),
            ("① M2 试点：目录从“找”变“调”——Agent 可调“已认证指标”", 9.5, False, INK),
            ("② FDE 验收：“平台外补表消失率”——没人绕开目录补表才叫活", 9.5, False, INK),
            ("防形式化：目录厚度=AI 应用厚度，不强行铺厚", 9.5, True, LGREEN),
            ("诚实起点：消费遥测百丽现状“未启程”——今天立标尺", 8.5, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：引用治理 L24/L79-125 ｜ 五方向 L67-70 ｜ 季总分析 L141-142", y=424)
    strip_styles(slide)

PAGES = [b1.p1, b1.p2, b1.p3, p4_v2, b1.p5, b1.p6, b1.p7,
         b2.p8, p9_v2, p10_v2, p11_v2, b2.p12,
         b3.p13, b3.p14, p15_v2, p16_v2, p17_v2, b3.p18, b3.p19, b3.p20,
         b4.p21, p22_v2, b4.p23, p24_v2, b4.p25, b4.p26, b4.p27, b4.p28]

if __name__ == "__main__":
    prs = new_deck()
    for fn in PAGES:
        fn(prs)
    prs.save(DECK)
    print("semantic v2 built:", len(prs.slides._sldIdLst), "pages")
