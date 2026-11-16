#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_figures.py — 按 diagram-design 技能规范生成两张图（百丽绿品牌皮肤）

fig1_七步法总框架.html : 1888x872  横排7节点+门禁菱形+三横切带+双反馈弧
fig2_群治理三节点.html  : 1888x1008 竖向分流+三群框+AI产线带+右侧栏+升级链

设计令牌（对比度契约，白底）:
  绿色文字 #008400 ≈ 4.9:1  |  正文 #3E4653 ≈ 7:1  |  辅助 #5B6472 ≈ 6:1
  品牌绿 #00B900 仅用于图形描边/色带/箭头（粗笔划），不作正文文字色。
"""
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---- tokens ----
PAPER = "#FFFFFF"
INK = "#2B2F36"
INK_STRONG = "#111418"
BODY = "#3E4653"
MUTED = "#5B6472"
SOFT = "#8A93A0"
HAIR = "#C9CFD8"
GREEN = "#00B900"
GREEN_TXT = "#008400"
G_TINT = "rgba(0,185,0,0.055)"
G_TINT2 = "rgba(0,185,0,0.08)"
FONT = "'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif"

FULLWIDTH = set("①②③④⑤⑥⑦（）「」，。：；、→")


def w_est(s, size):
    """每字符宽度估算（保守偏宽，用于掩膜与断言）。全角=1em。"""
    tot = 0.0
    for ch in s:
        if ch in FULLWIDTH:
            tot += 1.0
        elif ch == "·":
            tot += 0.55
        elif ch == " ":
            tot += 0.32
        elif ch == ".":
            tot += 0.30
        elif ch == "-":
            tot += 0.40
        elif ch in "<>":
            tot += 0.58
        elif ch == "≥":
            tot += 0.85
        elif ch == "/":
            tot += 0.40
        elif ch.isdigit():
            tot += 0.56
        elif ch.isascii() and ch.isalpha():
            tot += 0.64
        else:
            tot += 1.0
    return tot * size


def snap4(v):
    return round(v / 4.0) * 4


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def T(x, y, s, size, fill, anchor="middle", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}"'
            f'{w} font-family="{FONT}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def MASK(x, y, w, h, fill=PAPER):
    w = snap4(w + 8)  # 掩膜左右各留量
    x = snap4(x - (w - 0) / 2.0) if False else x  # x 由调用方给中心
    return x, w, f'<rect x="{x - w / 2:.1f}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}"/>'


def html_wrap(slug, title, svg_body, vb_w, vb_h):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@400;700&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
      --color-paper:   {PAPER};
      --color-ink:     {INK};
      --color-muted:   {MUTED};
      --color-accent:  {GREEN};
      --font-sans:     {FONT};
    }}
    body {{
      font-family: var(--font-sans);
      background: #F2F3F5;
      color: var(--color-ink);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 2rem;
    }}
    .frame {{ max-width: 1960px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{
      font-size: 0.8rem; font-weight: 500; letter-spacing: 0.18em;
      color: var(--color-muted); margin-bottom: 0.4rem;
    }}
    h1 {{
      font-family: 'Noto Serif SC', serif; font-size: 1.5rem; font-weight: 700;
      color: var(--color-ink); margin-bottom: 1.2rem;
    }}
    svg {{ width: 100%; min-width: {vb_w}px; display: block; }}
    @media print {{
      .diagram-container {{ overflow-x: visible; }}
      svg {{ min-width: 0; }}
    }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">数据中台流程AI化建设七步法 · 方法论配图</p>
    <h1>{title}</h1>
    <div class="diagram-container">
{svg_body}
    </div>
  </div>
</body>
</html>
"""


def svg_open(slug, title, desc, vb_w, vb_h, body):
    return f"""      <svg viewBox="0 0 {vb_w} {vb_h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
        <title id="{slug}-title">{title}</title>
        <desc id="{slug}-desc">{desc}</desc>
        <defs>
          <marker id="{slug}-arr-gray" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto"><polygon points="0 0, 9 3.5, 0 7" fill="{MUTED}"/></marker>
          <marker id="{slug}-arr-green" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto"><polygon points="0 0, 9 3.5, 0 7" fill="{GREEN}"/></marker>
          <marker id="{slug}-arr-greend" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto"><polygon points="0 0, 9 3.5, 0 7" fill="{GREEN_TXT}"/></marker>
          <marker id="{slug}-arr-mini" markerWidth="6.5" markerHeight="5" refX="5.5" refY="2.5" orient="auto"><polygon points="0 0, 6.5 2.5, 0 5" fill="{GREEN}"/></marker>
        </defs>
        <rect width="100%" height="100%" fill="{PAPER}"/>
{body}
      </svg>"""


def title_block(eyebrow, title):
    return (T(40, 44, eyebrow, 20, MUTED, "start") +
            T(40, 84, title, 32, INK_STRONG, "start", 700))


# =====================================================================
# 图1 七步法总框架  1888 x 872
# =====================================================================
def build_fig1():
    W, H = 1888, 872
    NX0, NY, NW, NH = 40, 200, 200, 252  # 节点原点/尺寸
    PITCH = 268                            # 200 节点 + 68 间隙
    CHAIN_Y = 324                          # 主链箭头 y（节点中线附近）

    steps = [
        ("①", "选", ["识别可AI化的流程"], ["候选流程清单", "与评分卡"]),
        ("②", "梳", ["梳理L5流程"], ["泳道图与流程要素卡"]),
        ("③", "拆", ["拆解要素与工序"], ["十类要素清单与", "工序任务分解表"]),
        ("④", "编", ["编排Agent、", "Skill与模型"], ["编排方案、", "导演口令与沿袭标记"]),
        ("⑤", "协", ["搭建人机协作体系"], ["群治理三节点、", "决策卡与人机分工表"]),
        ("⑥", "试", ["试运营与优化"], ["试运行报告、", "事故修法表、", "规则库增量"]),
        ("⑦", "营", ["常态化跑批运营"], ["定时任务、台账与", "批间复盘机制"]),
    ]
    gates = [
        ("G1", ["乘法四条件满足≥3"], "（选→梳间）"),
        ("G2", ["要素卡过机械校验", "并经责任人对齐"], "（梳→拆间）"),
        ("G3", ["五件套齐套、断言可机检"], "（拆→编间）"),
        ("G4", ["人工检查点已设、", "首单可跑通"], "（编→协间）"),
        ("G5", ["八门与试运营准入", "判据定义完毕"], "（协→试间）"),
        ("G6", ["试运营判据通过、", "判带与复检达标"], "（试→营间）"),
    ]
    bands = [
        ("① 平台与工具底座：", "任务总线 · 产物真源库 · 断言底座 · 模型网关三档 · 知识库"),
        ("② 治理与质检网：", "人工检查点 · 断言 · 八门 · 异源双签 · 台账 · 评测黄金集"),
        ("③ 资产沉淀与复利：", "规则 · 断言 · 技能 · 模板 → 沿袭通道复用"),
    ]

    # ---- 断言：文字宽度不越界 ----
    for num, big, names, outs in steps:
        for s in names:
            assert w_est(s, 22) <= 184, f"fig1 步骤名超宽: {s} {w_est(s,22):.0f}"
        for s in outs:
            assert w_est(s, 20) <= 184, f"fig1 产出超宽: {s} {w_est(s,20):.0f}"
    for g, lines, rng in gates:
        for s in lines:
            assert w_est(s, 20) <= 256, f"fig1 门禁超宽: {g} {s}"
        assert w_est(rng, 18) <= 256
    for lab, con in bands:
        assert w_est(lab, 22) + w_est(con, 22) <= 1720, f"fig1 横切带超宽: {lab}"

    cx = [NX0 + i * PITCH + NW / 2 for i in range(7)]
    A = []  # svg 部件（连线层，先画）
    B = []  # 盒子层（后画）

    A.append(title_block("数据中台流程AI化建设七步法", "七步法总框架"))

    # ---- 反馈弧（虚线，正交圆角，跨线桥） ----
    # 上弧 营→编 y=112；下弧 试→拆 y=160，在 x=944 处跨桥
    A.append(f'<path d="M {cx[6]},200 V 120 Q {cx[6]},112 {cx[6]-8},112 H {cx[3]+8} '
             f'Q {cx[3]},112 {cx[3]},120 V 196" fill="none" stroke="{GREEN_TXT}" '
             f'stroke-width="2" stroke-dasharray="7,5" marker-end="url(#fig1-arr-greend)"/>')
    A.append(f'<path d="M {cx[5]},200 V 168 Q {cx[5]},160 {cx[5]-8},160 H 952 '
             f'A 8,8 0 0 0 936,160 H {cx[2]+8} Q {cx[2]},160 {cx[2]},168 V 196" '
             f'fill="none" stroke="{GREEN_TXT}" stroke-width="2" stroke-dasharray="7,5" '
             f'marker-end="url(#fig1-arr-greend)"/>')
    # 反馈标签（掩膜+6~10px 间隙）
    for label, ly, lx in [("沿袭复利（复制终态编排只改参数）", 112, (cx[3] + cx[6]) / 2),
                          ("事故修法回流规则库", 160, (cx[2] + cx[5]) / 2)]:
        tw = w_est(label, 20)
        mw = snap4(tw + 16)
        A.append(f'<rect x="{lx - mw / 2:.1f}" y="{ly - 38}" width="{mw}" height="30" rx="2" fill="{PAPER}"/>')
        A.append(T(lx, ly - 12, label, 20, GREEN_TXT, weight=500))
    # ---- 主链箭头 ----
    for i in range(6):
        x1 = NX0 + i * PITCH + NW + 3
        x2 = NX0 + (i + 1) * PITCH - 5
        A.append(f'<line x1="{x1}" y1="{CHAIN_Y}" x2="{x2}" y2="{CHAIN_Y}" '
                 f'stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig1-arr-green)"/>')
    # ---- 门禁吊柱（连线层） ----
    gate_boxes = []
    for i, (g, lines, rng) in enumerate(gates):
        gx = NX0 + i * PITCH + NW + 34  # 间隙中心 = 节点右缘 + 34
        A.append(f'<line x1="{gx}" y1="330" x2="{gx}" y2="368" stroke="{SOFT}" stroke-width="1.5"/>')
        r = 28
        cyd = 400
        gate_boxes.append(f'<polygon points="{gx},{cyd - r} {gx + r},{cyd} {gx},{cyd + r} {gx - r},{cyd}" '
                          f'fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>')
        gate_boxes.append(T(gx, cyd + 7, g, 20, INK_STRONG, weight=700))
        # 文字块整体下移：首行墨迹顶 476-16.4=459.6，避让节点框底边 452（留 7.6px）
        yy = 476
        for s in lines:
            gate_boxes.append(T(gx, yy, s, 20, BODY))
            yy += 28
        gate_boxes.append(T(gx, yy, rng, 18, MUTED))

    # ---- 七节点 ----
    for i, (num, big, names, outs) in enumerate(steps):
        x = NX0 + i * PITCH
        c = x + NW / 2
        B.append(f'<rect x="{x}" y="{NY}" width="{NW}" height="{NH}" rx="8" fill="{PAPER}" stroke="{HAIR}" stroke-width="1.25"/>')
        B.append(f'<path d="M {x},{NY + 8} Q {x},{NY} {x + 8},{NY} H {x + NW - 8} Q {x + NW},{NY} {x + NW},{NY + 8} Z" fill="{GREEN}"/>')
        # 大号单字 + 序号
        B.append(f'<text x="{c}" y="264" font-family="{FONT}" text-anchor="middle">'
                 f'<tspan font-size="26" fill="{MUTED}">{num} </tspan>'
                 f'<tspan font-size="52" font-weight="700" fill="{GREEN_TXT}">{big}</tspan></text>')
        # 步骤全称
        if len(names) == 1:
            B.append(T(c, 316, names[0], 22, INK, weight=600))
        else:
            B.append(T(c, 304, names[0], 22, INK, weight=600))
            B.append(T(c, 336, names[1], 22, INK, weight=600))
        # 分隔虚线
        B.append(f'<line x1="{x + 24}" y1="356" x2="{x + NW - 24}" y2="356" stroke="{HAIR}" stroke-width="1.2" stroke-dasharray="2,4"/>')
        # 核心产出
        n = len(outs)
        if n == 1:
            by = [408]
        elif n == 2:
            by = [396, 424]
        else:
            by = [384, 412, 440]
        for s, yy in zip(outs, by):
            B.append(T(c, yy, s, 20, BODY))

    # 门禁菱形与文字最后绘制（z 序防御：文字永不被节点框覆盖）
    B.extend(gate_boxes)

    # ---- 三条横切带 ----
    for k, (lab, con) in enumerate(bands):
        y = 560 + k * 72
        B.append(f'<rect x="40" y="{y}" width="1808" height="56" rx="8" fill="{G_TINT}" stroke="rgba(0,132,0,0.25)" stroke-width="1"/>')
        B.append(f'<text x="72" y="{y + 35}" font-family="{FONT}" font-size="22" text-anchor="start">'
                 f'<tspan font-weight="700" fill="{GREEN_TXT}">{lab}</tspan>'
                 f'<tspan fill="{BODY}">{con}</tspan></text>')

    # ---- 图例（底部横条） ----
    B.append(f'<line x1="40" y1="804" x2="1848" y2="804" stroke="#E2E6EB" stroke-width="1"/>')
    B.append(f'<line x1="40" y1="828" x2="100" y2="828" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig1-arr-green)"/>')
    B.append(T(114, 834, "主链推进", 18, MUTED, "start"))
    B.append(f'<line x1="240" y1="828" x2="300" y2="828" stroke="{GREEN_TXT}" stroke-width="2" stroke-dasharray="7,5" marker-end="url(#fig1-arr-greend)"/>')
    B.append(T(314, 834, "反馈回流", 18, MUTED, "start"))
    B.append(f'<polygon points="452,814 466,828 452,842 438,828" fill="{PAPER}" stroke="{INK}" stroke-width="1.3"/>')
    B.append(T(478, 834, "步间门禁", 18, MUTED, "start"))

    body = "        <!-- 连线层 -->\n" + "\n".join(f"        {s}" for s in A) + \
           "\n        <!-- 盒子层 -->\n" + "\n".join(f"        {s}" for s in B)
    svg = svg_open("fig1", "七步法总框架",
                   "七个步骤节点横排构成主链，步间设六个门禁菱形，主链下方为平台、治理、资产三条横切带，两条虚线反馈箭头自营和试回到编与拆。",
                   W, H, body)
    doc = html_wrap("fig1", "七步法总框架", svg, W, H)
    with open(os.path.join(OUT, "fig1_七步法总框架.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    print("fig1 written: 1888x872")


# =====================================================================
# 图2 群治理三节点  1888 x 1008
# =====================================================================
def build_fig2():
    W, H = 1888, 1008
    A, B = [], []

    # 数据（逐字冻结）
    chips = [(">0.8", "直接放行"), ("0.6-0.8", "人工复核"), ("<0.6", "拦截转决策卡")]
    groups = [
        ("决策群", ["决策卡进出（六段式）", "回一个字母", "红线确认", "例外拍板"]),
        ("任务布置群", ["派发单五件套", "导演口令", "工单流转"]),
        ("验收群", ["八门验证", "抽检≥25%", "异源双签", "裁定落规则"]),
    ]
    ssteps = [f"S{i}" for i in range(11)]

    # 断言
    for rg, act in chips:
        assert w_est(rg + " " + act, 24) <= 388, f"fig2 分流条超宽: {rg}"
    for name, bl in groups:
        assert w_est(name, 26) <= 368
        for s in bl:
            assert w_est("· " + s, 21) <= 352, f"fig2 职责超宽: {name} {s} {w_est('· '+s,21):.0f}"
    assert w_est("人机交互收敛单一前台席位；人只做三件事", 24) <= 652
    assert w_est("停摆1小时自动提醒队长 · 2小时自动上报领导", 20) <= 440
    assert w_est("（产物/证据/台账，逐批归档）", 20) <= 320

    A.append(title_block("数据中台流程AI化建设七步法", "群治理三节点"))

    # ---- 顶部入口 ----
    B.append('<rect x="600" y="128" width="260" height="60" rx="8" fill="rgba(0,185,0,0.08)" stroke="' + GREEN + '" stroke-width="2"/>')
    B.append(T(730, 166, "任务/异常进入", 24, INK_STRONG, weight=700))

    # ---- 入口扇出三分流（正交圆角） ----
    A.append(f'<path d="M 730,188 V 244" fill="none" stroke="{MUTED}" stroke-width="2" marker-end="url(#fig2-arr-gray)"/>')
    A.append(f'<path d="M 665,188 V 216 Q 665,224 657,224 H 258 Q 250,224 250,232 V 244" fill="none" stroke="{MUTED}" stroke-width="2" marker-end="url(#fig2-arr-gray)"/>')
    A.append(f'<path d="M 795,188 V 216 Q 795,224 803,224 H 1202 Q 1210,224 1210,232 V 244" fill="none" stroke="{MUTED}" stroke-width="2" marker-end="url(#fig2-arr-gray)"/>')

    chip_x = [40, 520, 1000]
    chip_cx = [250, 730, 1210]
    styles = [
        (f'fill="rgba(0,185,0,0.08)" stroke="{GREEN}" stroke-width="1.5"', GREEN_TXT, BODY),
        (f'fill="{PAPER}" stroke="{HAIR}" stroke-width="1.25"', INK, BODY),
        (f'fill="{INK}" stroke="{INK}" stroke-width="1.25"', "#FFFFFF", "#E8EBEF"),
    ]
    for (rg, act), x, (st, c1, c2) in zip(chips, chip_x, styles):
        B.append(f'<rect x="{x}" y="248" width="420" height="68" rx="8" {st}/>')
        c = x + 210
        B.append(f'<text x="{c}" y="291" font-family="{FONT}" font-size="24" text-anchor="middle">'
                 f'<tspan font-weight="700" fill="{c1}">{esc(rg)}</tspan>'
                 f'<tspan fill="{c2}"> {esc(act)}</tspan></text>')

    # ---- 汇集轨 + 进入决策群 ----
    for c in chip_cx:
        A.append(f'<line x1="{c}" y1="316" x2="{c}" y2="352" stroke="{MUTED}" stroke-width="2"/>')
    A.append(f'<line x1="240" y1="352" x2="1220" y2="352" stroke="{MUTED}" stroke-width="2"/>')
    A.append(f'<line x1="240" y1="352" x2="240" y2="386" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig2-arr-green)"/>')

    # ---- 三群框 ----
    gx = [40, 530, 1020]
    gw, gy, gh = 400, 392, 280
    for (name, bl), x in zip(groups, gx):
        B.append(f'<rect x="{x}" y="{gy}" width="{gw}" height="{gh}" rx="8" fill="{PAPER}" stroke="{HAIR}" stroke-width="1.25"/>')
        B.append(f'<path d="M {x},{gy + 8} Q {x},{gy} {x + 8},{gy} H {x + gw - 8} Q {x + gw},{gy} {x + gw},{gy + 8} V {gy + 52} H {x} Z" fill="rgba(0,185,0,0.08)"/>')
        B.append(T(x + gw / 2, gy + 36, name, 26, GREEN_TXT, weight=700))
        n = len(bl)
        y0 = gy + 52 + (gh - 52 - 36 - n * 36) / 2 + 30
        for k, s in enumerate(bl):
            yy = snap4(y0 + k * 36)
            B.append(f'<text x="{x + 28}" y="{yy}" font-family="{FONT}" font-size="21" text-anchor="start">'
                     f'<tspan fill="{SOFT}">· </tspan><tspan fill="{BODY}">{s}</tspan></text>')

    # ---- 任务流箭头（群间） ----
    for x1, x2, lx in [(440, 530, 485), (930, 1020, 975)]:
        A.append(f'<line x1="{x1 + 4}" y1="532" x2="{x2 - 6}" y2="532" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig2-arr-green)"/>')
        mw = snap4(w_est("任务流", 20) + 16)
        A.append(f'<rect x="{lx - mw / 2:.1f}" y="496" width="{mw}" height="28" rx="2" fill="{PAPER}"/>')
        A.append(T(lx, 516, "任务流", 20, GREEN_TXT, weight=500))

    # ---- 例外升级回流（验收群→决策群，虚线，走群下方） ----
    A.append(f'<path d="M 1120,672 V 708 Q 1120,716 1112,716 H 248 Q 240,716 240,708 V 676" '
             f'fill="none" stroke="{MUTED}" stroke-width="2" stroke-dasharray="7,5" marker-end="url(#fig2-arr-gray)"/>')
    mw = snap4(w_est("例外升级", 20) + 16)
    A.append(f'<rect x="{660 - mw / 2:.1f}" y="678" width="{mw}" height="28" rx="2" fill="{PAPER}"/>')
    A.append(T(660, 698, "例外升级", 20, MUTED, weight=500))

    # ---- 派发下行（任务布置群→产线带，跨回流轨加桥）与 产线带→验收群 上行 ----
    A.append(f'<path d="M 730,672 V 708 A 8,8 0 0 1 730,724 V 754" fill="none" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig2-arr-green)"/>')
    A.append(f'<path d="M 1220,756 V 678" fill="none" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig2-arr-green)"/>')

    # ---- AI 产线带 ----
    B.append('<rect x="40" y="760" width="1380" height="120" rx="8" fill="rgba(43,47,54,0.035)" stroke="' + HAIR + '" stroke-width="1.25"/>')
    B.append(T(64, 823, "AI产线", 24, GREEN_TXT, "start", 700))
    for i, s in enumerate(ssteps):
        x = 170 + i * 102
        B.append(f'<rect x="{x}" y="792" width="64" height="44" rx="6" fill="{PAPER}" stroke="{GREEN}" stroke-width="1.5"/>')
        B.append(T(x + 32, 821, s, 21, GREEN_TXT, weight=700))
        if i < 10:
            A.append(f'<line x1="{x + 68}" y1="814" x2="{x + 97}" y2="814" stroke="{GREEN}" stroke-width="2" marker-end="url(#fig2-arr-mini)"/>')
    # 产线带标注（带下方右侧）
    A.append(f'<line x1="1400" y1="882" x2="1400" y2="892" stroke="{SOFT}" stroke-width="1.2"/>')
    B.append(T(1400, 910, "AI施工，机器不写库", 20, MUTED, "end", 500))

    # ---- 出口标注 ----
    A.append(f'<line x1="730" y1="880" x2="730" y2="906" stroke="{GREEN}" stroke-width="2.5" marker-end="url(#fig2-arr-green)"/>')
    B.append('<rect x="380" y="912" width="700" height="60" rx="8" fill="' + PAPER + '" stroke="' + GREEN + '" stroke-width="2"/>')
    B.append(T(730, 950, "人机交互收敛单一前台席位；人只做三件事", 24, INK_STRONG, weight=600))

    # ---- 升级链（虚线，产线带/验收群 → 顶部说明） ----
    A.append(f'<path d="M 1420,820 H 1440 Q 1448,820 1448,812 V 156 Q 1448,148 1440,148 H 1426" '
             f'fill="none" stroke="{MUTED}" stroke-width="1.75" stroke-dasharray="6,4" marker-end="url(#fig2-arr-gray)"/>')
    A.append(f'<line x1="1420" y1="532" x2="1446" y2="532" stroke="{MUTED}" stroke-width="1.75" stroke-dasharray="6,4"/>')
    B.append(f'<rect x="940" y="114" width="480" height="64" rx="8" fill="{PAPER}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5,3"/>')
    B.append(T(1180, 136, "升级链", 18, MUTED, weight=500))
    B.append(T(1180, 166, "停摆1小时自动提醒队长 · 2小时自动上报领导", 20, INK, weight=500))

    # ---- 右侧栏：产物真源库 ----
    B.append(f'<rect x="1480" y="392" width="368" height="416" rx="8" fill="{PAPER}" stroke="{HAIR}" stroke-width="1.25"/>')
    B.append(T(1664, 434, "产物真源库", 26, GREEN_TXT, weight=700))
    B.append(T(1664, 468, "（产物/证据/台账，逐批归档）", 20, MUTED))
    B.append(f'<line x1="1516" y1="484" x2="1812" y2="484" stroke="{HAIR}" stroke-width="1.2"/>')
    for k, noun in enumerate(["产物", "证据", "台账"]):
        y = 500 + k * 100
        B.append(f'<rect x="1516" y="{y}" width="296" height="76" rx="6" fill="{G_TINT}"/>')
        B.append(T(1540, y + 46, f"0{k + 1}", 16, SOFT, "start", 500))
        B.append(T(1664, y + 47, noun, 26, GREEN_TXT, weight=700))

    body = "        <!-- 连线层 -->\n" + "\n".join(f"        {s}" for s in A) + \
           "\n        <!-- 盒子层 -->\n" + "\n".join(f"        {s}" for s in B)
    svg = svg_open("fig2", "群治理三节点",
                   "任务与异常经置信度三段分流进入决策群、任务布置群、验收群三个人机协作群，下方AI产线带执行S0至S10工序，产物归档至右侧真源库，例外沿升级链上报。",
                   W, H, body)
    doc = html_wrap("fig2", "群治理三节点", svg, W, H)
    with open(os.path.join(OUT, "fig2_群治理三节点.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    print("fig2 written: 1888x1008")


if __name__ == "__main__":
    build_fig1()
    build_fig2()
