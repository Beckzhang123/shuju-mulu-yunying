# -*- coding: utf-8 -*-
"""独特图形页 p4/p5/p20/p21/p23/p24/p25/p38/p39/p40 + 统一模板（走读表/转变图/流水线）"""
from 构建器_结构页 import B, GREEN, DGREEN, BLUE, LGREEN, ORANGE, DBLUE, AMBER, BLACK, GREY, LGREY, WHITE, FAM_COLOR, RESP_COLOR, rgb
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Cm, Pt

# ============ p4 三条主线（时间轴） ============
def p4(b):
    s = b.slide()
    b.title(s, "行业三线并进：老治理升级 · 新治理长出 AI 领域 · 底座换范式")
    lines = [
        ("主线一 · 传统治理的现代化", ["DCMM 2.0 施行 · 新增“数据资产”域","过程合规 → 价值实现"], GREEN),
        ("主线二 · AI 数据治理兴起", ["结构化数据 → 多模态知识","本体/RAG/向量/Agent 记忆 · AI 反向赋能"], DBLUE),
        ("主线三 · 架构范式重构", ["Fabric / Mesh / 契约 · 语义层/产品化","重塑组织形态与底座"], BLUE)]
    y0 = 3.1
    b.box(s, 2.2, y0+2.7, 27.5, 0.16, fill=GREY)  # 主轴
    b.arrow(s, 29.7, y0+2.45, 1.6, 0.65, fill=GREY)
    for i, (t, pts, c) in enumerate(lines):
        y = y0 + i*2.45
        b.box(s, 3.0+i*8.0, y+2.28, 0.95, 0.95, fill=c, shape=MSO_SHAPE.OVAL)
        b.text(s, 3.0+i*8.0, y+2.28, 0.95, 0.95, str(i+1), size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, 2.3+i*8.0, y, 6.6, 2.1, fill=WHITE, line=c, lw=1.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, 2.6+i*8.0, y+0.18, 6.0, 0.7, t, size=11.5, bold=True, color=c)
        b.text(s, 2.6+i*8.0, y+0.95, 6.0, 1.1, pts, size=9.5, color=GREY, line_spacing=1.1)
    b.box(s, 2.2, 11.6, 29.1, 1.5, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 11.6, 29.1, 1.5, [[("结论：",{"bold":True,"size":13,"color":WHITE}),("老治理升级标准 · 新治理长出 AI 专属领域 · 底座换范式",{"size":13,"color":WHITE}),("　—— 对我们最重要的是主线二，它决定五个方向的选题",{"size":10.5,"color":WHITE})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.footnote(s, "第一篇 · 行业全景 ｜ 三条主线")

# ============ p5 积木墙 ============
def p5(b):
    s = b.slide()
    b.title(s, "全景地图：14 族 · 398 个方向", "没有任何企业能全部搬回家——必须做减法")
    b.box(s, 27.8, 0.62, 4.2, 2.3, fill=GREEN)
    b.text(s, 27.8, 0.62, 4.2, 2.3, [[("398",{"size":30,"bold":True,"color":WHITE})],[("个方向",{"size":10,"color":WHITE})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    BW, GAP = 3.0, 0.28  # 块宽/块距
    def zone(row, x0, blocks):
        x = x0
        for L, nm, n, c in blocks:
            b.box(s, x, row, BW, 2.5, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            b.text(s, x, row+0.22, BW, 1.1, L, size=23, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
            b.text(s, x+0.05, row+1.45, BW-0.1, 0.45, nm, size=8.5, color=WHITE, align=PP_ALIGN.CENTER)
            b.text(s, x+0.05, row+1.95, BW-0.1, 0.45, f"{n}", size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
            x += BW + GAP
        return x
    # 第一行：治理基础3 + 质量信任2 + 资产流通2
    y1 = 3.1; x = 2.2
    for label, blocks in [("治理基础",[("A","顶层",22,GREEN),("B","架构",37,GREEN),("C","元数据语义",38,GREEN)]),
                          ("质量信任",[("D","质量",17,DGREEN),("E","安全合规",37,DGREEN)]),
                          ("资产流通",[("F","资产要素",25,BLUE),("G","共享流通",14,BLUE)])]:
        xend = zone(y1, x, blocks)
        b.text(s, x, y1+2.6, xend-x-GAP, 0.5, label, size=9, bold=True, color=GREY, align=PP_ALIGN.CENTER)
        x = xend + 0.75
    # 第二行：融合工程3 + AI 双域3
    y2 = 6.7; x = 2.2
    for label, blocks in [("融合工程",[("H","流程",9,LGREEN),("I","标签知识",16,LGREEN),("J","平台",13,LGREEN)]),
                          ("AI 双域",[("L","AI数据治理",45,DBLUE),("M","AI治理",23,DBLUE),("N","前沿",21,AMBER)])]:
        xend = zone(y2, x, blocks)
        b.text(s, x, y2+2.6, xend-x-GAP, 0.5, label, size=9, bold=True, color=GREY, align=PP_ALIGN.CENTER)
        x = xend + 0.75
    # 第三行：K 橙通栏
    y3 = 10.3
    b.box(s, 2.2, y3, 29.8, 2.5, fill=ORANGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.6, y3+0.3, 3.2, 1.9, "K", size=24, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    b.text(s, 5.6, y3+0.35, 22, 0.9, "专业领域治理 · 81 个方向", size=13.5, bold=True, color=WHITE)
    b.text(s, 5.6, y3+1.35, 24, 0.8, "K-1 行业 31 ＋ K-2 垂直深耕 50（46 行业域，含纺织鞋服）", size=10, color=WHITE)
    b.text(s, 2.2, y3+2.6, 29.8, 0.5, "专业领域", size=9, bold=True, color=GREY, align=PP_ALIGN.CENTER)
    b.footnote(s, "族色全片统一：A/B/C 绿｜D/E 深绿｜F/G 蓝｜H/I/J 浅绿｜K 橙｜L/M 深蓝｜N 琥珀（与 p6-p19 走读页一致）")

# ============ p20 价值阶梯 ============
def p20(b):
    s = b.slide()
    b.title(s, "价值路径：治理投入要踩在四级台阶上", "重点看第二级——目录 AI 化的商业证据")
    steps = [("降本","475 万小时",["招行节约人工","安踏一致性 65%→92%","国网释放 110TB"],GREEN),
             ("提效","94–99%",["Atlan 上下文层","Text-to-SQL 准确率","从 10–31% 提至此"],BLUE),
             ("控险","30 亿$",["SEC off-channel 罚款","EU AI Act 最高","罚 7% 营收"],DGREEN),
             ("增值","37.86 亿",["A 股 136 家入表","Mastercard 数据服务","占比约 40%"],ORANGE)]
    for i, (nm, num, pts, c) in enumerate(steps):
        x = 2.2 + i*7.6; hgt = 3.4 + i*2.1; y = 15.6 - hgt
        b.box(s, x, y, 7.0, hgt, fill=c)
        b.text(s, x+0.3, y+0.25, 6.4, 0.8, f"{i+1} {nm}", size=13, bold=True, color=WHITE)
        b.text(s, x+0.3, y+1.05, 6.4, 1.1, num, size=20 if len(num)<=7 else 16, bold=True, color=WHITE)
        b.text(s, x+0.3, y+2.2, 6.4, hgt-2.3, pts, size=8.5, color=WHITE, line_spacing=1.15)
        if i < 3: b.arrow(s, x+7.0, 15.2, 0.6, 0.4, fill=GREY, shape=MSO_SHAPE.RIGHT_ARROW)
    b.box(s, 2.2, 16.3, 29.1, 1.2, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 16.3, 29.1, 1.2, "v6 增补层：断点消解 · 制造数据致效 · AI 语义基座", size=10.5, color=GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ============ p21 收敛漏斗（论证枢纽） ============
def p21(b):
    s = b.slide()
    b.title(s, "从 398 到 5：证据 × 现状的两层收敛", "本页是论证枢纽——五个方向不是拍脑袋")
    layers = [("14 族 · 398 个方向", 20.0, BLUE, WHITE),
              ("S/A 级行业证据", 14.0, LGREEN, BLACK),
              ("× 百丽现状匹配", 9.6, GREEN, WHITE),
              ("5 个方向", 6.2, DGREEN, WHITE)]
    y = 3.0
    for i, (t, w, c, tc) in enumerate(layers):
        x = 2.2 + (20.0-w)/2
        h = 2.4 if i < 3 else 2.0
        shape = MSO_SHAPE.TRAPEZOID if i < 3 else MSO_SHAPE.ROUNDED_RECTANGLE
        sp = b.box(s, x, y, w, h, fill=c, shape=shape)
        if i < 3: sp.rotation = 0
        b.text(s, x, y, w, h, t, size=13 if i<3 else 16, bold=True, color=tc, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if i < 3: y += h + 0.55
    pairs = [("C15 语义上下文层·A","① 目录升级",GREEN),("I8 RAG 知识库·A","② 知识治理",LGREEN),
             ("C3 血缘影响分析·S","③ 血缘解析",BLUE),("D17 ISO 5259·S","④ 质量准入",DGREEN),
             ("I15 特征商店·S","⑤ 特征治理",ORANGE)]
    for i, (ev, di, c) in enumerate(pairs):
        x = 2.2 + i*6.0
        b.box(s, x, 13.6, 4.6, 1.05, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 13.6, 4.6, 1.05, ev, size=8.5, color=BLACK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.arrow(s, x+2.0, 14.75, 0.6, 0.5, fill=GREY, shape=MSO_SHAPE.DOWN_ARROW)
        b.box(s, x, 15.4, 4.6, 1.05, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 15.4, 4.6, 1.05, di, size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.footnote(s, "证据芯片 → 方向：每方向有 S/A 级证据锚点")

# ============ p23 链式五步 ============
def p23(b):
    s = b.slide()
    b.title(s, "总纲：让百丽的数据成为 AI 可消费、可信任的资产")
    b.box(s, 3.0, 3.4, 27.5, 2.6, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 3.0, 3.4, 27.5, 2.6, "让百丽的数据成为 AI 可消费、可信任的资产", size=20, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    chain = [("装得下","目录",GREEN),("填得满","知识",LGREEN),("连得上","血缘",BLUE),("信得过","质量",DGREEN),("用得上","特征",ORANGE)]
    for i, (w5, role, c) in enumerate(chain):
        x = 2.2 + i*6.1
        b.box(s, x, 8.6, 5.2, 2.3, fill=WHITE, line=c, lw=2.2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 8.85, 5.2, 1.0, w5, size=17, bold=True, color=c, align=PP_ALIGN.CENTER)
        b.text(s, x, 9.95, 5.2, 0.7, f"（{role}）", size=10.5, color=GREY, align=PP_ALIGN.CENTER)
        if i < 4: b.arrow(s, x+5.25, 9.45, 0.8, 0.65, fill=c)
    b.text(s, 2.2, 12.0, 29.5, 0.9, "五个方向 = 这一件事的五个侧面 —— 后面所有内容，都是这二十个字的展开", size=12, bold=True, align=PP_ALIGN.CENTER, color=GREY)

# ============ p24 分层架构 ============
def p24(b):
    s = b.slide()
    b.title(s, "总体架构：总纲定方向 · 五方向分工不重叠 · 组织保障托底")
    b.box(s, 2.2, 3.0, 29.1, 1.7, fill=GREEN)
    b.text(s, 2.2, 3.0, 29.1, 1.7, "总纲——让百丽的数据成为 AI 可消费、可信任的资产", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.arrow(s, 16.0, 4.85, 1.5, 1.1, fill=GREY, shape=MSO_SHAPE.DOWN_ARROW)
    dirs = [("①","目录升级","装得下·载体",GREEN),("②","知识治理","填得满·内容",LGREEN),("③","血缘解析","连得上·连接",BLUE),("④","质量准入","信得过·信任",DGREEN),("⑤","特征治理","用得上·供给",ORANGE)]
    for i, (n, t, r, c) in enumerate(dirs):
        x = 2.2 + i*6.0
        b.box(s, x+1.65, 6.2, 1.7, 1.7, fill=c, shape=MSO_SHAPE.OVAL)
        b.text(s, x+1.65, 6.2, 1.7, 1.7, n, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, x, 8.2, 5.0, 2.3, fill=WHITE, line=c, lw=1.8, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 8.35, 5.0, 0.8, t, size=12, bold=True, color=c, align=PP_ALIGN.CENTER)
        b.text(s, x, 9.35, 5.0, 0.8, r, size=9.5, color=GREY, align=PP_ALIGN.CENTER)
        b.box(s, x+2.35, 10.6, 0.14, 1.6, fill=GREY)
    b.box(s, 2.2, 12.3, 29.1, 0.14, fill=GREY)
    b.box(s, 2.2, 13.2, 29.1, 1.9, fill=BLUE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 13.2, 29.1, 1.9, [[("共同角色：",{"bold":True,"size":13,"color":WHITE}),("治理组输出方法论 + 策划，交付部门执行",{"size":13,"color":WHITE})],[("治理组当大脑，交付部门当手脚——不替部门干活，让部门可执行",{"size":10.5,"color":WHITE})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.footnote(s, "组织原则：方法论与策划归治理组，执行归部门")

# ============ p25 循环飞轮 ============
def p25(b):
    import math
    s = b.slide()
    b.title(s, "五方向飞轮：缺任何一个齿，就转不起来")
    cx, cy, R = 16.4, 10.2, 4.6
    b.box(s, cx-3.3, cy-1.2, 6.6, 2.4, fill=GREEN, shape=MSO_SHAPE.OVAL)
    b.text(s, cx-3.3, cy-1.2, 6.6, 2.4, "AI 可消费\n可信任的资产".split("\n"), size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
    nodes = [("① 目录升级","承载",GREEN),("② 知识治理","填充",LGREEN),("③ 血缘解析","连接",BLUE),("④ 质量准入","背书",DGREEN),("⑤ 特征治理","供给",ORANGE)]
    pos = []
    for i, (t, r, c) in enumerate(nodes):
        ang = -90 + i*72
        x = cx + R*math.cos(math.radians(ang))*1.65; y = cy + R*math.sin(math.radians(ang))
        pos.append((x, y))
        b.box(s, x-2.5, y-1.1, 5.0, 2.2, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x-2.5, y-1.1, 5.0, 1.2, t, size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.text(s, x-2.5, y+0.1, 5.0, 0.9, r, size=9.5, color=WHITE, align=PP_ALIGN.CENTER)
    for i in range(5):
        x1, y1 = pos[i]; x2, y2 = pos[(i+1)%5]
        b.arrow(s, (x1+x2)/2-0.4, (y1+y2)/2-0.3, 0.8, 0.6, fill=GREY)
    b.box(s, 1.0, 8.0, 4.6, 4.4, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 1.2, 8.15, 4.2, 0.7, "一个目标", size=11, bold=True)
    b.text(s, 1.2, 8.85, 4.2, 3.4, ["AI 可消费、","可信任的资产","——五齿共转"], size=9.5, color=GREY, line_spacing=1.3)
    b.box(s, 27.2, 8.0, 5.4, 4.4, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 27.4, 8.15, 5.0, 0.7, "统一展开格式", size=11, bold=True)
    b.text(s, 27.4, 8.85, 5.0, 3.4, ["定位（痛点/目标/","度量/边界）＋","六大工作模块"], size=9.5, color=GREY, line_spacing=1.3)

# ============ p38 生态图（全片最核心） ============
def p38(b):
    import math
    s = b.slide()
    b.title(s, "五方向的内在关系：一个生态，缺一不可", "全片最核心页——砍掉任何一个，可消费可信任就不成立")
    cx, cy, R = 16.4, 9.6, 3.3
    b.box(s, cx-4.0, cy-1.9, 8.0, 3.8, fill=GREEN, shape=MSO_SHAPE.OVAL)
    b.text(s, cx-4.0, cy-1.9, 8.0, 3.8, ["AI 可消费","可信任的资产"], size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.2)
    nodes = [("1 目录升级","承载","资产挂进目录供 AI 消费",GREEN,-90),
             ("2 知识治理","填充","目录的知识延伸",LGREEN,-18),
             ("3 血缘解析","连接","打通指标↔业务目录",BLUE,54),
             ("4 质量准入","背书","结果反哺评级",DGREEN,126),
             ("5 特征治理","供给","加工成模型可消费特征",ORANGE,198)]
    for t, role, desc, c, ang in nodes:
        x = cx + R*math.cos(math.radians(ang))*1.95; y = cy + R*math.sin(math.radians(ang))*1.15
        b.box(s, cx+(x-cx)*0.98-2.6, y-1.25, 5.2, 2.5, fill=WHITE, line=c, lw=2.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, cx+(x-cx)*0.98-2.6, y-1.15, 5.2, 1.0, f"{t}·{role}", size=11, bold=True, color=c, align=PP_ALIGN.CENTER)
        b.text(s, cx+(x-cx)*0.98-2.5, y+0.05, 5.0, 1.1, desc, size=8.5, color=GREY, align=PP_ALIGN.CENTER)
        # 辐条
        lx, ly = cx+(x-cx)*0.62, cy+(y-cy)*0.62
        b.box(s, min(lx,cx+(x-cx)*0.9), min(ly,cy+(y-cy)*0.9), 0.12, 0.12, fill=c)  # 简化辐条锚点
    b.box(s, 2.2, 15.6, 29.1, 1.6, fill=ORANGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 15.6, 29.1, 1.6, "⚠ 全局架构红线：标签-特征同源同目录，防 BI/ML 两本账", size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.footnote(s, "五个方向是目标的五个侧面，不是五个孤立项目")

# ============ p39 推进路线 ============
def p39(b):
    s = b.slide()
    b.title(s, "推进顺序：目录先行 · 单点验证 · 滚动展开")
    b.box(s, 2.6, 5.5, 27.0, 0.16, fill=GREY)
    steps = [("第 1 步","目录升级先行","试点：高频资产语义补充 + 就绪度评级首发",GREEN),
             ("第 2 步","血缘+质量搭车","试点：核心指标血缘 + 经营分析域准入",BLUE),
             ("第 3 步","知识治理轻启动","试点：买手岗位隐性经验萃取",LGREEN),
             ("第 4 步","特征治理跟进","试点：选品/推荐场景，先目录血缘后商店",ORANGE)]
    for i, (n, t, pt, c) in enumerate(steps):
        x = 3.0 + i*7.0
        b.box(s, x-0.45, 5.12, 0.95, 0.95, fill=c, shape=MSO_SHAPE.OVAL)
        b.text(s, x-0.45, 5.12, 0.95, 0.95, str(i+1), size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, x-2.9, 6.7, 5.9, 3.6, fill=WHITE, line=c, lw=1.6, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x-2.65, 6.9, 5.4, 0.6, n, size=9.5, bold=True, color=c)
        b.text(s, x-2.65, 7.5, 5.4, 1.0, t, size=11.5, bold=True)
        b.text(s, x-2.65, 8.6, 5.4, 1.6, pt, size=9, color=GREY, line_spacing=1.15)
    b.box(s, 2.2, 12.0, 29.1, 1.5, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 12.0, 29.1, 1.5, "原则：每个方向只选一个最小可验证试点，成功后再放大——避免大兵团作战", size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

# ============ p40 责任矩阵 ============
def p40(b):
    s = b.slide()
    b.title(s, "治理组是大脑不是手脚：方法论输出 → 部门执行")
    b.box(s, 2.2, 3.0, 5.4, 1.8, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 3.0, 5.4, 1.8, "治理组（大脑·3人）", size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    chips = ["方法论手册","实施指南/模板","落地策划","赋能培训"]
    for i, ch in enumerate(chips):
        x = 8.6 + i*5.0
        b.box(s, x, 3.35, 4.6, 1.1, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 3.35, 4.6, 1.1, ch, size=9.5, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
        b.arrow(s, x-0.42, 3.72, 0.38, 0.36, fill=GREY)
    b.arrow(s, 28.6, 3.55, 1.2, 0.7, fill=GREY)
    b.box(s, 29.9, 3.0, 2.4, 1.8, fill=BLUE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 29.9, 3.0, 2.4, 1.8, "交付\n部门".split("\n"), size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rows = [("① 目录",GREEN,"目录 AI 化方法论+评级标准","升级试点+培训","业务域+平台组"),
            ("② 知识",LGREEN,"知识治理方法论+目录规范","买手知识试点","知识库+制度归口"),
            ("③ 血缘",BLUE,"血缘解析方法论+映射规范","核心指标试点","数仓组+平台组"),
            ("④ 质量",DGREEN,"质量准入标准+闭环指南","经营分析域试点","数仓组+业务域"),
            ("⑤ 特征",ORANGE,"特征治理方法论+一体目录","选品/推荐试点","模型组+平台组")]
    hdrs = ["方向","治理组输出（方法论）","试点","执行部门"]
    colx = [2.2, 6.0, 16.2, 23.0]; colw = [3.6, 10.0, 6.6, 8.2]
    for j, h in enumerate(hdrs):
        b.box(s, colx[j], 5.6, colw[j], 0.9, fill=BLACK)
        b.text(s, colx[j]+0.2, 5.6, colw[j]-0.4, 0.9, h, size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    for i, (d, c, o, p_, e) in enumerate(rows):
        y = 6.5 + i*1.5
        b.box(s, colx[0], y, colw[0], 1.5, fill=c)
        b.text(s, colx[0]+0.2, y, colw[0]-0.4, 1.5, f"{d}方向", size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, colx[1], y, colw[1], 1.5, fill=WHITE, line=LGREY, lw=0.75)
        b.text(s, colx[1]+0.25, y, colw[1]-0.5, 1.5, o, size=9, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, colx[2], y, colw[2], 1.5, fill=WHITE, line=LGREY, lw=0.75)
        b.text(s, colx[2]+0.25, y, colw[2]-0.5, 1.5, p_, size=9, anchor=MSO_ANCHOR.MIDDLE)
        b.box(s, colx[3], y, colw[3], 1.5, fill=WHITE, line=LGREY, lw=0.75)
        b.text(s, colx[3]+0.25, y, colw[3]-0.5, 1.5, e, size=9, anchor=MSO_ANCHOR.MIDDLE)
    b.box(s, 2.2, 14.6, 29.1, 2.4, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 2.2, 14.7, 29.1, 2.2, [[("价值度量：不是“管了多少数据”，而是“输出了多少套被采纳执行的方法论”",{"size":11.5,"bold":True,"color":WHITE})],[("采纳率 · 执行覆盖率 · 复盘迭代次数",{"size":10.5,"color":WHITE})]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)
