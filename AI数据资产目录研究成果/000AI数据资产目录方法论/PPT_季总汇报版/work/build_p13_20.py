#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次3 P13-P20：隔页③/编织总纲(E4配方)/L3是什么/L3识别双法/291的账/L4L5挂接/质量门禁/组织启动"""
import sys, math; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
from build_p08_12 import divider
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def p13(prs):
    divider(prs, "03", "编织方法", "目录怎么编织出来",
            ["编织总纲：五条理念定世界观，五阶段定节奏", "L3 任务锚点：识别六步 + 两轮校准",
             "L4/L5：四类资产四段式挂接，五类细粒度", "质量门禁：七维独立审查 + 完成度公式"],
            "“把流程架构翻译成任务锚点，给每个锚点挂上可信的资产，用判据卡守住每一步质量，用排除台账保住每一次选择的可审计性”", 2)

# ---------- P14 编织总纲（E4配方复用） ----------
def p14(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "编织总纲：五条理念定世界观，五阶段把流程架构翻译成五层目录",
                "继承不重建 · 锚点即任务 · 资产四挂 · 形态渐进 · 红线留人", "③ 编织方法 14/28", 130)
    stage_strip(s, ["阶段0 准备", "阶段1 骨架", "阶段2 锚点", "阶段3 资产", "阶段4 治理"],
                notes=["1 周 · 架构 JSON 化", "1-2 天/域 · L1/L2 原样复制", "2-4 周/域 · 核心阶段", "1-2 周/域 · 四段式挂接", "持续 · 契约与生命周期"])
    NAMES = ["准备", "骨架编织", "锚点编织", "资产编织", "治理编织"]
    IDEAS = ["继承不重建", "拉通原则", "锚点即任务", "资产四挂", "红线留人"]
    DESCS = ["备齐地面真值：流程架构+存量目录+术语桥接表",
             "L1/L2 原样复制流程架构——L2 是继承层不是设计层",
             "六步出锚：扫描→成型→判定→分级→归属→红线",
             "四类资产零缺失，L5 按资产实态组合五类",
             "引用契约+形态升级规则+锚点生命周期"]
    POINTS = [["流程 L1-L3 必需", "L4 是校准真值"], ["断档检查留痕", "禁重新发明分组"],
              ["六条判定≥3含①②", "两轮校准对账闭合"], ["事实 N:M 不搬迁", "红线事理强制 L2"],
              ["升级=LLM 转化", "退役编码不回收"]]
    CW, CH, CY, GAP = 164, 240, 210, 10.6
    def icon(i, cx, cy):
        lc = LGREEN; p = f"m5ic{i}_"
        def SH(st, dx, dy, w, h, n, fill=WHITE, lw=1.1):
            sh = s.add(st, cx + dx, cy + dy, w, h, p + n); solid(sh, fill, lc, lw); return sh
        def L(x1, y1, x2, y2, n):
            ln = s.line(x1, y1, x2, y2, p + n, lc, 1.1)
        if i == 0:
            SH(MSO_SHAPE.OVAL, -15, -15, 30, 30, "o1"); SH(MSO_SHAPE.OVAL, -9, -9, 18, 18, "o2"); SH(MSO_SHAPE.OVAL, -3.5, -3.5, 7, 7, "o3", fill=lc)
        elif i == 1:
            SH(MSO_SHAPE.RECTANGLE, -9, -15, 18, 9, "top")
            SH(MSO_SHAPE.RECTANGLE, -21, 7, 12, 9, "b0"); SH(MSO_SHAPE.RECTANGLE, -6, 7, 12, 9, "b1"); SH(MSO_SHAPE.RECTANGLE, 9, 7, 12, 9, "b2")
            L(cx, cy - 6, cx, cy - 2, "lv"); L(cx - 15, cy + 7, cx, cy - 2, "l0"); L(cx + 15, cy + 7, cx, cy - 2, "l1")
        elif i == 2:
            SH(MSO_SHAPE.OVAL, -14, -12, 20, 9, "ct"); SH(MSO_SHAPE.RECTANGLE, -14, -7, 20, 15, "cb"); SH(MSO_SHAPE.OVAL, -14, 6, 20, 9, "cbt")
            ar = s.add(MSO_SHAPE.RIGHT_ARROW, cx + 5, cy - 5, 16, 9, p + "ar"); solid(ar, lc, None)
            for k in range(2): L(cx - 9, cy - 3 + k * 5, cx - 2, cy - 3 + k * 5, f"r{k}")
        elif i == 3:
            SH(MSO_SHAPE.OVAL, -13, -13, 26, 26, "go"); SH(MSO_SHAPE.OVAL, -6, -6, 12, 12, "gi", fill=lc)
            for k in range(6):
                ang = math.radians(k * 60)
                L(cx + 13 * math.cos(ang), cy + 13 * math.sin(ang), cx + 18 * math.cos(ang), cy + 18 * math.sin(ang), f"g{k}")
        else:
            L(cx - 17, cy + 14, cx + 17, cy + 14, "base")
            L(cx - 17, cy + 12, cx - 6, cy + 1, "s1"); L(cx - 6, cy + 1, cx + 2, cy + 7, "s2"); L(cx + 2, cy + 7, cx + 15, cy - 9, "s3")
            tri = s.add(MSO_SHAPE.ISOSCELES_TRIANGLE, cx + 11, cy - 15, 9, 8, p + "up"); solid(tri, lc, None); tri.rotation = 72
            SH(MSO_SHAPE.OVAL, -19, 10, 4.5, 4.5, "d0", fill=lc); SH(MSO_SHAPE.OVAL, 13, -11, 4.5, 4.5, "d1", fill=lc)
    for i in range(5):
        x = 32 + i * (CW + GAP)
        c = s.rect(x, CY, CW, CH, f"vc_{i}", rnd=0.06); grad(c)
        acc = s.rect(x, CY, 3, CH, f"vacc_{i}", fill=C("CDDFC8") if i < 4 else C("A8DFA0"))
        icon(i, x + CW / 2, CY + 44)
        t = s.rect(x + 4, CY + 80, CW - 8, 24, f"vl_{i}"); box(t, [(NAMES[i], 15, True, LGREEN)])
        t = s.rect(x + 2, CY + 100, CW - 4, 18, f"vi_{i}"); box(t, [(f"理念：{IDEAS[i]}", 9.5, True, C("BF8500"))])
        t = s.rect(x + 8, CY + 122, CW - 16, 44, f"vd_{i}"); box(t, [(DESCS[i], 9.5, False, GRAY)])
        dv = s.line(x + 20, CY + 170, x + CW - 20, CY + 170, f"vdiv_{i}", C("CDDFC8"), 0.75)
        for k, pt_ in enumerate(POINTS[i]):
            dot = s.rect(x + 14, CY + 182 + k * 24, 4.5, 4.5, f"vp_d_{i}_{k}", fill=C("6AC464") if i < 4 else C("008B00"), rnd=0.5)
            t = s.rect(x + 24, CY + 176 + k * 24, CW - 34, 16, f"vp_t_{i}_{k}"); box(t, [(pt_, 9.5, False, INK)], PP_ALIGN.LEFT)
    b = hband(s, 32, 462, 896, 26, "p14_band")
    t = s.rect(48, 465, 700, 20, "p14_b")
    box(t, [("百丽全量实证：输入 10 域 / 61 个 L2 / 438 个流程 L4 节点 → 产出 291 锚（两轮校准 371→291）", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(750, 465, 170, 20, "p14_src"); box(t, [("人类使用版 L31-110/L224", 8, False, GRAY)], PP_ALIGN.RIGHT)
    strip_styles(slide)

# ---------- P15 L3 是什么 ----------
def p15(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L3 任务锚点：AI 替人执行的任务——不是流程、不是系统、不是部门、不是 Agent",
                "流程 L3=业务能力 255；目录 L3=任务锚点 291——AI 部署在流程 L4、登记在目录 L3", "③ 编织方法 15/28", 118)
    defs = [("一句话定义", "AI Agent 的“工位”", "挂着要查的事实、要遵循的事理、要产出的结果"),
            ("正式定义", "任务管理单元", "事实+事理+行动三元支撑的 AI 业务数据/本体"),
            ("操作性定义", "锚点登记表 8 列", "编号/任务名/对应L4/判定/KF/VD/形态/红线——填得出就是一个 L3")]
    for i, (n, v, d) in enumerate(defs):
        x = 32 + i * 300
        c = s.rect(x, 112, 288, 62, f"def_{i}", fill=PALE2, rnd=0.08)
        t = s.rect(x + 12, 118, 264, 18, f"def_n_{i}"); box(t, [(n, 9.5, True, GRAY)])
        t = s.rect(x + 12, 136, 264, 20, f"def_v_{i}"); box(t, [(v, 12.5, True, LGREEN)])
        t = s.rect(x + 12, 156, 264, 16, f"def_d_{i}"); box(t, [(d[:20], 8, False, GRAY)])
    # 左：任务✓
    lc = s.rect(32, 190, 420, 226, "l3_ok_bg", fill=PALE2, rnd=0.05)
    t = s.rect(48, 198, 390, 24, "l3_ok_t"); box(t, [("✓ 任务配当 L3 的三个理由", 13, True, LGREEN)], PP_ALIGN.LEFT)
    oks = [("单一可评估目标", "“流失预警任务”有明确目标与口径——可考核"),
           ("稳定对象", "“Agent 换代（GPT-4→GPT-5）任务不变；任务退役 Agent 还在”"),
           ("判断类工作", "AI 独立做出判断并输出结果——每个决策点一个 L3")]
    y = 230
    for i, (h, d) in enumerate(oks):
        qmark(s, 52, y + 2, 14, f"ok_m_{i}", LGREEN, "✓")
        t = s.rect(74, y, 364, 22, f"ok_h_{i}"); box(t, [(h, 11.5, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(74, y + 22, 364, 32, f"ok_d_{i}"); box(t, [(d, 9.5, False, GRAY)], PP_ALIGN.LEFT)
        y += 60
    # 右：四不是✕
    rc = s.rect(468, 190, 460, 226, "l3_no_bg", fill=BLUE_BG, rnd=0.05)
    t = s.rect(484, 198, 430, 24, "l3_no_t"); box(t, [("✕ 四个“不是”——每错一种，目录烂一种", 13, True, BLUE_LBL)], PP_ALIGN.LEFT)
    nos = [("流程", "一个锚含几十个决策点，颗粒度崩溃"), ("系统", "换供应商就重编——目录变系统台账"),
           ("部门", "组织年年调，目录年年重排"), ("Agent", "年年换代——“登记手机号，不是手机”")]
    y = 230
    for i, (h, d) in enumerate(nos):
        qmark(s, 488, y + 3, 14, f"no_m_{i}", RED_TXT, "✕")
        t = s.rect(510, y, 80, 22, f"no_h_{i}"); box(t, [(h, 11.5, True, BLUE_LBL)], PP_ALIGN.LEFT)
        t = s.rect(590, y, 322, 22, f"no_d_{i}"); box(t, [(d, 9.5, False, INK)], PP_ALIGN.LEFT)
        y += 44
    b = hband(s, 32, 428, 896, 26, "p15_band")
    t = s.rect(48, 431, 760, 20, "p15_q")
    box(t, [("哲学底座：Agent 是“归因策略”，任务才是稳定本体——业界（Collibra/Atlan）尚无以任务为一等目录实体，百丽先行", 10, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L15/L224 ｜ 粒度研究 L23 ｜ L3 概念解构 L25-26/L147-155 ｜ R2 研究稿（业界定位为外部佐证）", y=462)
    strip_styles(slide)

# ---------- P16 识别双法 ----------
def p16(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L3 识别：华为四原则到六判定，自上而下 × 自下而上双向校准",
                "六条判定 ≥3 条且必含①②；T2B 出“应有什么”，B2T 出“实际有什么”，对账闭合零遗漏", "③ 编织方法 16/28", 118)
    # 左：四原则→六判定映射
    t = s.rect(32, 110, 420, 22, "map_ttl"); box(t, [("判定准则：四原则 → 六判定（扩展链）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    maps = [("①企业运作不可缺少", "① AI 可替代性 + ② 目标明确可评估", False),
            ("②有唯一身份标识", "锚点编号 + 主 L2 唯一（树形刚性）", False),
            ("③相对独立有属性", "③ 闭环可控 + ⑤ 粒度匹配", False),
            ("④可实例化", "⑥ 数据可得（AI 化表达）", False),
            ("—（AI 时代新增）", "④ 聚焦 AI 场景：传统系统已覆盖不建", True)]
    y = 136
    for i, (l, r, new) in enumerate(maps):
        lc = s.rect(32, y, 168, 34, f"mp_l_{i}", fill=BLUE_BG, rnd=0.08)
        box(lc, [(l[:11], 9, True, BLUE_LBL)])
        ar = s.add(MSO_SHAPE.RIGHT_ARROW, 204, y + 10, 24, 14, f"mp_a_{i}"); solid(ar, C("6AC464"))
        rc = s.rect(232, y, 236, 34, f"mp_r_{i}", fill=PALE2 if not new else C("FFF0CC"), rnd=0.08)
        box(rc, [(r, 9, True, LGREEN if not new else C("BF8500"))])
        y += 42
    t = s.rect(32, y + 2, 436, 34, "mp_rule", fill=WHITE, line=C("CDDFC8"), rnd=0.1)
    box(t, [("规则：≥3 条且必含①②——①②判“是不是任务”，③-⑥判“值不值得建”", 9.5, True, INK)])
    # 右上：T2B 下钻
    t = s.rect(500, 110, 428, 22, "t2b_ttl"); box(t, [("自上而下 T2B：从流程架构下推（精度最高）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    t2b = ["流程 L3 业务能力 / L4 节点（255/438）", "决策点扫描：十动词雷达（判断/评估/预测/推荐…）",
           "伞形下探：L4 伞形编排活动下探 L5", "锚点成型：拆分(>10事理/步骤>8)·合并(>60%共享)"]
    y = 138
    for i, x in enumerate(t2b):
        c = s.rect(516, y, 396, 26, f"t2b_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        box(c, [(x, 9, False, INK)])
        if i < 3:
            s.line(714, y + 26, 714, y + 34, f"t2b_ln_{i}", C("46AB34"), 1.2, arrow=True)
        y += 34
    # 右下：B2T 上推
    t = s.rect(500, 282, 428, 22, "b2t_ttl"); box(t, [("自下而上 B2T：从存量与痛点反推（起步最快）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    b2t = [("存量 AI 用例清单", "用例当草案反向补判定"), ("7385 条指标", "业务关注点清单"),
           ("“数据在群”高频问题", "反复要的表=反复发生的任务"), ("报表反推", "反复看的报表背后是决策点")]
    for i, (n, d) in enumerate(b2t):
        x = 500 + (i % 2) * 220; yy = 310 + (i // 2) * 52
        c = s.rect(x, yy, 208, 44, f"b2t_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        t = s.rect(x + 10, yy + 4, 188, 18, f"b2t_n_{i}"); box(t, [(n, 9.5, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(x + 10, yy + 22, 188, 18, f"b2t_d_{i}"); box(t, [(d, 8, False, GRAY)], PP_ALIGN.LEFT)
    a2t = s.add(MSO_SHAPE.UP_ARROW, 852, 300, 40, 152, "b2t_up"); solid(a2t, C("D3F0CE"), C("46AB34"), 1.0)
    # 中缝底部：对账
    ck = s.rect(500, 424, 428, 46, "p16_check", fill=C("008B00"), rnd=0.10)
    box(ck, [("两法合流：对账闭合——每 L3/L4 出锚或进排除，零遗漏", 11, True, WHITE),
             ("实证：两轮校准 371→291；排除率约 1/3（台账留痕）", 8.5, False, C("E1F3E0"))])
    src_note(s, "出处：R1 研究稿（华为四原则五源考证）｜ 人类使用版 L114-150/L82 ｜ 实施指南 L66-79 ｜ 映射关系系宣贯归纳", y=478)
    strip_styles(slide)

# ---------- P17 291 的账 ----------
def p17(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "291 个锚点的账：两轮校准 371→291，账面全部闭合",
                "输入 10 域/61 L2/438 流程 L4；排除率约 1/3——删掉的每一个都有台账", "③ 编织方法 17/28", 118)
    # 左：双漏斗
    t = s.rect(32, 112, 420, 22, "fn_ttl"); box(t, [("两轮校准：让目录对齐流程地面真值", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    f1 = s.rect(72, 146, 340, 52, "fn1_top", fill=C("A8DFA0"), rnd=0.06); box(f1, [("第一轮推断草案  371 锚", 12, True, INK)])
    ar1 = s.add(MSO_SHAPE.DOWN_ARROW, 226, 200, 32, 22, "fn1_ar"); solid(ar1, C("6AC464"))
    t = s.rect(168, 196, 160, 30, "fn1_note", fill=WHITE, line=C("CDDFC8"), rnd=0.2)
    box(t, [("净减 80：合并47·删除12·口径收窄", 7.5, False, GRAY)])
    f2 = s.rect(102, 226, 280, 52, "fn1_bot", fill=C("008B00"), rnd=0.06); box(f2, [("两轮校准定稿  291 锚", 12, True, WHITE)])
    t = s.rect(32, 290, 420, 18, "fn1_src"); box(t, [("—其中域 10：227 个 L4 校准 179→102（合并 27 组/删除 12）", 8.5, False, GRAY)])
    f3 = s.rect(72, 316, 340, 44, "fn2_top", fill=C("D3F0CE"), rnd=0.06); box(f3, [("候选决策点（动词雷达全量扫描）", 10, False, INK)])
    ar2 = s.add(MSO_SHAPE.DOWN_ARROW, 226, 362, 32, 18, "fn2_ar"); solid(ar2, C("6AC464"))
    t = s.rect(140, 358, 200, 26, "fn2_note", fill=WHITE, line=C("CDDFC8"), rnd=0.2)
    box(t, [("六条判定 + 排除率约 1/3", 8, False, GRAY)])
    f4 = s.rect(102, 382, 280, 44, "fn2_bot", fill=C("6AC464"), rnd=0.06); box(f4, [("出锚 291 ＋ 排除台账（100% 留痕）", 10.5, True, WHITE)])
    # 右：分布条 + QA卡
    t = s.rect(500, 112, 428, 22, "bar_ttl"); box(t, [("291 × 10 域分布（6/8/12/32/36/15/15/34/31/102）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    DOM = [("1 预算与OTB", 6), ("2 商品企划", 8), ("3 研发设计", 12), ("4 供应链", 32), ("5 市场营销", 36),
           ("6 商品运营", 15), ("7 零售运营", 15), ("8 财务管理", 34), ("9 人力资源", 31), ("10 信息科技", 102)]
    y = 140; maxv = 102
    for i, (n, v) in enumerate(DOM):
        t = s.rect(500, y, 108, 18, f"dom_n_{i}"); box(t, [(n, 8.5, False, INK)], PP_ALIGN.RIGHT)
        w = max(10, int(v / maxv * 240))
        s.rect(614, y + 3, w, 12, f"dom_b_{i}", fill=C("008B00") if v == 102 else C("6AC464"), rnd=0.3)
        t = s.rect(620 + w, y, 40, 18, f"dom_v_{i}"); box(t, [(str(v), 9, True, INK)], PP_ALIGN.LEFT)
        y += 26
    qa = s.rect(500, 404, 428, 62, "p17_qa", fill=PALE2, rnd=0.08)
    t = s.rect(514, 410, 400, 50, "p17_qat")
    box(t, [("独立七维审查：Critical 0（无编造/无缺失/无 ID 冲突/账面全部闭合）", 9.5, True, LGREEN),
            ("8 项 Major 全部修复 + 五项机读自检通过后放行；12 项 Minor 留下版", 9, False, INK)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L76-82/L206/L225-226 ｜ QA L26/L34/L39 ｜ 分布与 438=128+83+227 均经机读复核", y=478)
    strip_styles(slide)

# ---------- P18 L4/L5 挂接 ----------
def p18(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "L4 四类资产“训｜事｜理｜推”四段式挂接，L5 五类细粒度按实态选择",
                "实线=专属归属（1:1），虚线=引用（N:M）——一眼看穿所有权", "③ 编织方法 18/28", 118)
    gt = s.sp.add_table(5, 4, Pt(32), Pt(112), Pt(896), Pt(150))
    tb = gt.table
    for i, wd in enumerate([110, 130, 300, 356]): tb.columns[i].width = Pt(wd)
    rows = [("资产", "映射", "画法与纪律", "一句话"),
            ("事实", "N:M", "登记引用关系非资产本体，源目录归属不变", "租房签租约，不搬家"),
            ("事理", "1:1", "一个本体对应一个推理任务；红线锚强制 L2+留人", "操作规程专属本岗位"),
            ("训练", "1:1*", "仅预测/生成/分类类锚设；RAG 检索类不设（*通用集挂域级为例外）", "不是每个工位都要教材"),
            ("推理", "1:1", "产出归属+确认后可回流源目录", "工作日志确认后归档")]
    for r, row in enumerate(rows):
        for c in range(4):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(6); cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            if r == 0:
                set_run(p.add_run(), row[c], 11, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN
            else:
                set_run(p.add_run(), row[c], 10.5 if c < 2 else 9.5, c < 2, LGREEN if c < 2 else INK)
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    # 四段式范例
    t = s.rect(32, 274, 300, 22, "exp_ttl"); box(t, [("L4 表达式范例（≤120 字，291 锚通用语法）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    segs = [("训", "预测训练集", C("D3F0CE")), ("事", "POS 交易表+库存表\n[引用分析侧]", C("E1F3E0")),
            ("理", "补货规则 L2 本体\n[H1 自动下单留人]", C("A8DFA0")), ("推", "补货建议\n[确认区逐项]", C("6AC464"))]
    x = 32
    for i, (n, d, col) in enumerate(segs):
        c = s.rect(x, 302, 214, 62, f"exp_{i}", fill=col, rnd=0.08)
        t = s.rect(x + 10, 308, 30, 22, f"exp_n_{i}"); box(t, [(n, 13, True, INK if i < 3 else WHITE)])
        t = s.rect(x + 44, 306, 162, 54, f"exp_d_{i}")
        box(t, [(d.split("\n")[0], 9.5, True, INK if i < 3 else WHITE), (d.split("\n")[1] if "\n" in d else "", 8, False, INK if i < 3 else C("F0F7EE"))], PP_ALIGN.LEFT)
        if i < 3:
            tp = s.rect(x + 214, 322, 12, 22, f"exp_sep_{i}"); box(tp, [("｜", 12, False, GRAY)])
        x += 226
    t = s.rect(32, 368, 896, 16, "exp_note"); box(t, [("出处：人类使用版 L96-98 原范例 ｜ 完成标准：四类要素零缺失（不设训练要写明原因）", 8, False, GRAY)], PP_ALIGN.LEFT)
    # L5 五类
    t = s.rect(32, 392, 300, 22, "l5_ttl"); box(t, [("L5 细粒度五类：按资产实态选择", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    L5 = [("字段", "结构化表", "店-SKU 周销序列"), ("Chunk", "文档/图像", "趋势报告语料块"),
          ("Triple", "关系图谱", "补货控制规则三元组"), ("单条语义", "29 句话", "口径/规则句"),
          ("推理实例", "模型输出", "单次补货建议记录")]
    for i, (n, src_, eg) in enumerate(L5):
        x = 32 + i * 180
        c = s.rect(x, 420, 168, 58, f"l5_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        s.rect(x, 420, 168, 3, f"l5_acc_{i}", fill=C("6AC464"))
        t = s.rect(x + 10, 426, 148, 20, f"l5_n_{i}"); box(t, [(f"{n} ← {src_}", 10, True, LGREEN)], PP_ALIGN.LEFT)
        t = s.rect(x + 10, 448, 148, 26, f"l5_e_{i}"); box(t, [(eg, 8, False, GRAY)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L90-102/L158-162/L172-174 ｜ 粒度研究 L122-163 ｜ 定稿五列表 L3/L35-38（实例）", y=480)
    strip_styles(slide)

# ---------- P19 质量门禁 ----------
def p19(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "质量门禁：七维独立审查，291 锚零 Critical 放行",
                "任何 Critical 总打回；独立审查者执行，非编织者自查——质量不靠自觉靠门禁", "③ 编织方法 19/28", 118)
    gt = s.sp.add_table(8, 3, Pt(32), Pt(112), Pt(520), Pt(268))
    tb = gt.table
    for i, wd in enumerate([150, 250, 120]): tb.columns[i].width = Pt(wd)
    rows = [("维度", "判据", "方式"), ("1 五层结构合规", "L1/L2 零差异；L3 任务语法；L4 四要素", "全检"),
            ("2 六条判定合规", "≥3 条且含①②，回溯域文件", "抽检 30 锚"), ("3 映射类型学", "事实 N:M 标注；事理 1:1；训练纪律", "抽检 20 行"),
            ("4 形态与红线", "红线锚事理全 L2 + 执行留人", "全检红线"), ("5 编目规则", "无重复登记；跨域共享标注", "抽检"),
            ("6 数据可得性", "事实源为企业真实系统", "域级评估"), ("7 可复现性", "每锚可追溯 L3/L4", "溯源链")]
    for r, row in enumerate(rows):
        for c in range(3):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(6); cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            if r == 0:
                set_run(p.add_run(), row[c], 10.5, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN
            else:
                set_run(p.add_run(), row[c], 9.5, c == 0, LGREEN if c == 0 else INK)
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    t = s.rect(576, 112, 352, 22, "c_ttl"); box(t, [("完成度公式 C=Σw·s/Σw（关键锚权重高）", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    tiers = [("≥0.75 可发布", C("D3F0CE"), INK), ("≥0.85 试点就绪", C("6AC464"), WHITE), ("≥0.95 理论扎实", C("008B00"), WHITE)]
    for i, (n, col, tc) in enumerate(tiers):
        x = 576 + i * 120
        c = s.rect(x, 140, 112, 34, f"c_{i}", fill=col, rnd=0.15)
        box(c, [(n, 10, True, tc)])
        if i < 2:
            s.line(x + 112, 157, x + 120, 157, f"c_ln_{i}", C("46AB34"), 1.5, arrow=True)
    qc = s.rect(576, 188, 352, 84, "p19_major", fill=PALE2, rnd=0.07)
    t = s.rect(590, 196, 324, 68, "p19_mj")
    box(t, [("8 项 Major 高发错误实录（7 类）", 11, True, LGREEN),
            ("结构错位 / 零锚注记缺失 / 红线例外未声明 / 编号双义 /", 9, False, INK),
            ("双登记无互引 / 判定不足 / 要素说明缺失——每条配方法论化修复手法", 9, False, INK)], PP_ALIGN.LEFT)
    fc = s.rect(576, 284, 352, 96, "p19_fix", fill=WHITE, line=C("A8DFA0"), rnd=0.07)
    t = s.rect(590, 292, 324, 80, "p19_fx")
    box(t, [("定稿实录：Critical 0 + Major 8 + Minor 12", 10, True, INK),
            ("→ 打回 → 8/8 修复 + 五项机读自检通过 → 放行", 10, True, INK),
            ("（这条审查链本身，就是“目录不是拍脑袋”的最好证明）", 9, False, GRAY)], PP_ALIGN.LEFT)
    b = hband(s, 32, 392, 896, 30, "p19_band")
    t = s.rect(48, 397, 860, 20, "p19_b")
    box(t, [("门禁实证即方法论自证：这份 291 锚目录本身就是“多 agent 并行 10 域一次迭代”建出来的——用 AI 建 AI 目录，已经发生过", 10, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L188-216/L229 ｜ 编织方法论 L178", y=432)
    strip_styles(slide)

# ---------- P20 组织与启动 ----------
def p20(prs):
    slide = add_slide(prs); s = S(slide)
    page_header(s, "五角色 3 人起步，三种启动姿势，6 周冲刺出对比数据",
                "治理组管语义与契约，模型组管 Agent 与 Skill；试点=指标异动归因（协调成本≈0）", "③ 编织方法 20/28", 118)
    ROLES = [("目录架构师", "1-2 人 · 主责", "方法论持有：骨架/锚点判定/审查门禁"),
             ("业务专家", "每锚 30 分钟×2-3 次", "事理源：填空式口述（非访谈式）"),
             ("数据 Owner", "一次性 30 分钟", "事实开放 + 引用契约签署"),
             ("AI 工程师", "1-2 人 · 协作", "消费方视角 + Skill 集成"),
             ("域 Owner", "一封邮件级别", "域内锚点背书 + 协调专家时间")]
    for i, (n, cost, d) in enumerate(ROLES):
        x = 32 + i * 180
        c = s.rect(x, 112, 168, 92, f"role_{i}", rnd=0.08)
        grad(c)
        t = s.rect(x + 12, 120, 144, 22, f"role_n_{i}"); box(t, [(n, 11.5, True, LGREEN)])
        t = s.rect(x + 12, 144, 144, 18, f"role_c_{i}"); box(t, [(cost, 9, True, C("BF8500") if i in (1, 2, 4) else GRAY)])
        t = s.rect(x + 12, 164, 144, 34, f"role_d_{i}"); box(t, [(d, 8.5, False, GRAY)])
    t = s.rect(32, 218, 300, 22, "st_ttl"); box(t, [("三种启动姿势", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    ST = [("全量编织", "有 L4 架构的企业——精度最高，按域推进"),
          ("快速最小版", "选 1 个试点域走完五阶段，2-4 周出成果再铺开"),
          ("存量校准版", "已有 AI 用例清单——用例当草案反向补判定")]
    for i, (n, d) in enumerate(ST):
        y = 244 + i * 56
        c = s.rect(32, y, 420, 48, f"st_{i}", fill=WHITE, line=C("CDDFC8"), rnd=0.10)
        s.rect(32, y, 3, 48, f"st_acc_{i}", fill=C("6AC464"))
        t = s.rect(46, y + 4, 120, 20, f"st_n_{i}"); box(t, [(n, 11, True, INK)], PP_ALIGN.LEFT)
        t = s.rect(46, y + 24, 396, 20, f"st_d_{i}"); box(t, [(d, 8.5, False, GRAY)], PP_ALIGN.LEFT)
    # 右：W1-W6
    t = s.rect(480, 218, 448, 22, "w_ttl"); box(t, [("首个试点：指标异动归因 · 6 周冲刺（W6 出对比数据）", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    WS = ["W1 选题打分", "W2 专家填空", "W3 成稿演练", "W4 接数登记", "W5 试运行", "W6 复盘"]
    for i, w in enumerate(WS):
        x = 480 + i * 74
        c = s.rect(x, 244, 68, 60, f"w_{i}", fill=C(STAGE[i] if i < 5 else "008B00"), rnd=0.10)
        box(c, [(w.split(" ")[0], 10.5, True, INK if i == 0 else WHITE), (w.split(" ")[1], 8.5, False, GRAY if i == 0 else C("E8F6E3"))])
        if i < 5:
            s.line(x + 68, 274, x + 74, 274, f"w_ln_{i}", C("46AB34"), 1.2, arrow=True)
    kc = s.rect(480, 318, 448, 84, "p20_kpi", fill=PALE2, rnd=0.07)
    t = s.rect(494, 326, 420, 68, "p20_kt")
    box(t, [("W6 交付三件：方法论 v1.1 ＋ “有目录 vs 没目录”对比数据 ＋ 第二锚点计划", 10, True, INK),
            ("六十分原则：“第一个 L3 六十分万岁——跑通方法比完美交付重要”", 10, True, LGREEN),
            ("FDE 验收指标：“平台外补表消失率”——群里“麻烦拉个表”消失越快，目录越成功", 9.5, False, GRAY)], PP_ALIGN.LEFT)
    b = hband(s, 32, 414, 896, 26, "p20_band")
    t = s.rect(48, 417, 800, 20, "p20_b")
    box(t, [("启动承诺：不用立项、不用买平台——下周一就能启动（不买重型平台：自建轻量+MCP 标准+可导出反锁定）", 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    src_note(s, "出处：人类使用版 L20-27/L232-236 ｜ 实施指南 L85-129 ｜ 季总分析 L68/L134/L135", y=448)
    strip_styles(slide)

if __name__ == "__main__":
    prs = open_deck()
    p13(prs); p14(prs); p15(prs); p16(prs); p17(prs); p18(prs); p19(prs); p20(prs)
    prs.save(DECK)
    print("batch3 appended, slides:", len(prs.slides._sldIdLst))
