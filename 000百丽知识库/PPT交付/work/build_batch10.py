#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第十批（终批）P91-P99
P91区块链六问 / P92新旧世界 / P93身份证明 / P94资产证明 / P95授权证明 /
P96合约证明 / P97追溯证明 / P98贡献证明 / P99三重表达终章
"""
import shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/B3-batch10.pptx"
C = lambda h: RGBColor(int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER, AMBER_T = C("008B00"), C("00B900"), C("FFB200"), C("FFF0CC")
BLUE_D, BLUE_L = C("235C91"), C("2A669B")
LADDER = ["D3F0CE", "A8DFA0", "6AC464", "00B900", "008B00"]

def set_run(r, t, s, b=False, c=INK):
    r.text = t
    r.font.size, r.font.bold, r.font.name = Pt(s), b, "微软雅黑"
    r.font.color.rgb = c
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None: ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', "微软雅黑")

def box(sh, lines, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(3); tf.margin_top = tf.margin_bottom = Pt(0)
    for i, sp_ in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), sp_[0], sp_[1], sp_[2] if len(sp_)>2 else False, sp_[3] if len(sp_)>3 else INK)

def solid(sh, fill=None, line=None, lw=0.75):
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False

def grad(sh, c2="E8F6E3"):
    spPr = sh._element.spPr
    for tag in ('solidFill','noFill','gradFill'):
        for el in spPr.findall(qn('a:'+tag)): spPr.remove(el)
    g = etree.SubElement(spPr, qn('a:gradFill')); gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c in ((0,"FFFFFF"),(100000,c2)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos)); etree.SubElement(gs, qn('a:srgbClr'), val=c)
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    ln = spPr.find(qn('a:ln'))
    if ln is None: ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln): ln.remove(ch)
    sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val="CDDFC8")
    ln.set('w','9525')
    eff = spPr.find(qn('a:effectLst'))
    if eff is not None:
        for el in (g, ln):
            spPr.remove(el); eff.addprevious(el)

def card(sp, add, x, y, w, h, name, bar_color="008B00"):
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, name); grad(c)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, h, name+"_bar"); solid(bar, C(bar_color))
    return c

def new_slide(prs, title, subtitle, tag=None):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    def add(st, x, y, w, h, name):
        sh = slide.shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h)); sh.name = name; sh.shadow.inherit = False
        return sh
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.name = "标题 1"; ph.width = Pt(660)
            box(ph, [(title, 18, True, INK)], PP_ALIGN.LEFT)
        else: ph._element.getparent().remove(ph._element)
    t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "sub"); solid(t)
    box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    a = add(MSO_SHAPE.RECTANGLE, 44, 76, 42, 3, "acc"); solid(a, BRAND)
    if tag:
        c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 780, 22, 144, 24, "tag"); solid(c, AMBER)
        box(c, [(tag, 9.5, True, INK)])
    return slide, add

def down_arrow(sp, add, x, y, w, h, name, color=C("6AC464")):
    a = add(MSO_SHAPE.DOWN_ARROW, x, y, w, h, name); solid(a, color); return a

def right_arrow(sp, add, x, y, w, h, name, color=C("6AC464")):
    a = add(MSO_SHAPE.RIGHT_ARROW, x, y, w, h, name); solid(a, color); return a

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst): prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ============ P91 区块链 × 本体：六问协作 ============
s, add = new_slide(prs, "区块链 × 本体 × AI Agent：治理六问", "谁参与 · 有什么 · 允许做什么 · 如何协作 · 如何奖励 · 出问题怎么办", "总图集 91")
hub = add(MSO_SHAPE.OVAL, 400, 190, 160, 90, "p91hub"); solid(hub, C("008B00"))
box(hub, [("区块链", 15, True, WHITE), ("上链 · 用链", 9.5, False, C("E8F6E3"))])
Q6 = [("谁参与？", "人 / 应用 / Agent / 模型", 60, 96), ("有什么？", "数据（加密）· 知识", 700, 96),
      ("允许做什么？", "权限本体约束操作", 60, 290), ("如何协作？", "本体模型理解任务-规划-协作-调整", 700, 290)]
for i, (a_, b_, x, y) in enumerate(Q6):
    cc = card(s, add, x, y, 240, 92, f"q91_{i}", LADDER[min(i+1, 4)])
    box(cc, [(a_, 12, True, C("008B00")), (b_, 9, False, GRAY)])
    if x < 300 and y < 200: right_arrow(s, add, 306, y+38, 88, 16, f"qa91_{i}", C("92D050"))
    elif x > 300 and y < 200:
        la = add(MSO_SHAPE.LEFT_ARROW, 566, y+38, 88, 16, f"qa91_{i}"); solid(la, C("92D050"))
    elif x < 300: right_arrow(s, add, 306, y+38, 88, 16, f"qa91_{i}", C("92D050"))
    else:
        la = add(MSO_SHAPE.LEFT_ARROW, 566, y+38, 88, 16, f"qa91_{i}"); solid(la, C("92D050"))
rw = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, 300, 300, 44, "p91rw"); solid(rw, C("FFF0CC"), AMBER, 0.5)
box(rw, [("如何奖励？ 出问题怎么办？", 11, True, C("7A5C00")), ("→ 贡献证明 + 追溯证明（见后两页）", 9, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 400, 900, 34, "p91n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("分工：本体管「说得清」，AI Agent 管「做得动」，区块链管「信得过」", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 442, 900, 50, "p91f"); solid(ft)
box(ft, [("AI Agent：理解任务 → 决策和规划 → 交互协作 → 动态调整（全程上链留痕）", 10.5, False, GRAY),
         ("后续六页：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献——六大证明体系逐个拆", 10.5, False, GRAY)])

# ============ P92 计算领域的时代演进 ============
s, add = new_slide(prs, "计算领域的时代演进：从规则驱动到自主进化", "旧世界靠人写规则，新世界靠 Token 与 Transformer 自主生长", "总图集 92")
lp = card(s, add, 40, 104, 440, 270, "p92l", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 114, 408, 26, "p92lt"); solid(lt)
box(lt, [("旧世界 ｜ 规则驱动", 13, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["人写规则，机器执行", "确定性流程，变更靠人力", "知识锁在文档与系统里",
                        "规模越大，维护越重"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 150+k*54, 408, 46, f"lr92_{k}"); solid(rb)
    box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
rp = card(s, add, 520, 104, 440, 270, "p92r", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 114, 408, 26, "p92rt"); solid(rt)
box(rt, [("新世界 ｜ 自主进化", 13, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["Token 表达，模型理解", "Transformer 架构规模化学习", "知识成为可计算资产",
                        "越用越强，持续进化"]):
    rb = add(MSO_SHAPE.RECTANGLE, 536, 150+k*54, 408, 46, f"rr92_{k}"); solid(rb)
    box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
ar = right_arrow(s, add, 484, 220, 30, 26, "p92ar", C("FFB200"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 390, 900, 34, "p92n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("演进主线：规则 → 数据 → 模型；而治理从未缺席——新旧世界都要「可信」底座", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 432, 900, 60, "p92f"); solid(ft)
box(ft, [("技术坐标：Transformer 与 Token 是新世界的语法和词——大模型（LLM）在此之上涌现", 10.5, False, GRAY),
         ("与全书呼应：本体是给新世界装上「业务语法」——涌现不等于可信，语义约束才可信", 10.5, False, GRAY)])

# ============ P93-P98 六大证明体系（同构系列） ============
def proof_page(prs, no, title, sub, tag, chain, side_rows, foot, foot2):
    """chain: 顶部三步链 [(名称,说明)×3]；side_rows: 右侧要点"""
    s, add = new_slide(prs, title, sub, tag)
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 900, 44, f"hd{no}")
    solid(hd, C("008B00")); box(hd, [(title.split("：")[0] + " ｜ " + chain[0][0] + " → " + chain[1][0] + " → " + chain[2][0], 12.5, True, WHITE)])
    for i, (a_, b_) in enumerate(chain):
        x = 40 + i*228
        cc = card(s, add, x, 156, 216, 92, f"ch{no}_{i}", LADDER[min(i+1, 4)])
        box(cc, [(a_, 11.5, True, C("008B00")), (b_, 9, False, GRAY)])
        if i < 2: right_arrow(s, add, x+218, 192, 18, 16, f"ca{no}_{i}", C("92D050"))
    side = card(s, add, 724, 156, 216, 92, f"sd{no}", "FFB200")
    box(side, [("要点速记", 11, True, C("7A5C00")), (side_rows[0], 8.5, False, GRAY)])
    for k, r_ in enumerate(side_rows[1:]):
        rb = add(MSO_SHAPE.RECTANGLE, 40, 262+k*44, 900, 38, f"sr{no}_{k}")
        solid(rb, C("F0F9EC") if k % 2 == 0 else WHITE, C("CDDFC8"), 0.4)
        box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
    nb = add(MSO_SHAPE.RECTANGLE, 40, 442, 900, 30, f"nb{no}"); solid(nb, AMBER_T, AMBER, 0.5)
    box(nb, [(foot, 11.5, True, C("7A5C00"))])
    ft = add(MSO_SHAPE.RECTANGLE, 40, 478, 900, 14, f"ft{no}"); solid(ft)
    box(ft, [(foot2, 9, False, GRAY)])
    return s, add
proof_page(prs, 93, "身份证明体系：给每个主体一个 DID", "参与方发身份 → 可验证凭证 → 验证者核验", "总图集 93",
    [("发身份", "人/应用/Agent/模型生成 DID"), ("发凭证", "签发可验证凭证（加密）"), ("验身份", "验证者校验身份")],
    ["DID 关联：身份证 · 职业证 · AppID",
     "主体类型：人 / 应用 / Agent / 模型，一视同仁",
     "动态属性：开发商、算力参数等随智能合约自动更新",
     "验证者核验通过，方可进入协作"],
    "治理第一步：先证明「你是谁」——机器主体与人类同场持证",
    "证明体系 1/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")
proof_page(prs, 94, "资产证明体系：数字资产产权链", "资产上链 → 哈希指纹 → 自动流转", "总图集 94",
    [("资产上链", "大模型/训练数据/Agent 成果"), ("生成指纹", "哈希写入区块链（ERC721）"), ("自动流转", "他方申请使用时自动执行")],
    ["NFT 标准：ERC721 表达图示资产集合",
     "上链对象：大模型 · 训练数据 · AI Agent 成果",
     "标准条款：资产集合（合同1 等）以 ERC721 登记",
     "流转规则：谁申请、凭什么用、如何结算——链上可查"],
    "确权是交易的前提：成果上链，产权与流转全程可信",
    "证明体系 2/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")
proof_page(prs, 95, "授权证明体系：权限凭证链", "权限建模 → 签发凭证 → 出示核验", "总图集 95",
    [("权限建模", "每个操作定义触发条件"), ("签发凭证", "签发可验证凭证（VC）"), ("出示核验", "获取 · 存储 · 出示")],
    ["三角色：签发者 · 持有者 · 验证者",
     "凭证动作：发行 → 发送表述 → 验证",
     "场景感知：场景变化，自动开关权限",
     "维护职责：维护标识符与模式，防止凭证漂移"],
    "授权从「口头同意」变成「凭证通行」——条件不满足，自动失效",
    "证明体系 3/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")
proof_page(prs, 96, "合约证明体系：规则合约化", "业务规则 → 智能合约 → 实时监控", "总图集 96",
    [("规则合约化", "碳硅协作规则转智能合约"), ("数据供给", "可信数据源 + 公共基础数据"), ("实时监控", "物联网 + API 随时查进度")],
    ["合约内容：条件规则（如「货到付款」）+ 触发机制",
     "规则来源：业务（合约）规则 + 规则服务 + 模板",
     "数据双源：可信数据源（商业）+ 公共基础数据（政府）",
     "端侧执行：合约在端侧运行，进度透明"],
    "把「答应的事」写成「会执行的代码」——货到自动付款，无需催办",
    "证明体系 4/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")
proof_page(prs, 97, "追溯证明体系：全链路操作哈希链", "操作记录 → Merkle 根 → 区块链接力", "总图集 97",
    [("记录操作", "主体（人/Agent）+ 时间戳 + 哈希"), ("Merkle 归集", "根节点哈希记入账本"), ("区块接力", "区块N+1 引用上一区块哈希")],
    ["区块头：版本号 + 上一区块哈希 + Merkle 根节点",
     "区块体 Body：批量操作记录",
     "数据-操作关联：每条数据与其操作记录绑定成链",
     "示例：销售调整由谁发起、法务专员是否复核——可回放"],
    "出了问题不扯皮：谁在何时动了什么，链上一目了然",
    "证明体系 5/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")
proof_page(prs, 98, "贡献证明体系：贡献值计量链", "贡献定义 → 自动采集 → 凭证兑付", "总图集 98",
    [("贡献定义", "碳基与硅基贡献维度显式化"), ("自动采集", "实时上链，透明防篡改"), ("凭证兑付", "FT 同质化通证计量")],
    ["碳基贡献：创意 · 决策 · 审核",
     "硅基贡献：算力 · 执行 · 迭代",
     "计量口径：贡献行为（标注数据、优化模型）+ 量纲",
     "治理：投票调整评分规则，避免一方坐大"],
    "人机同酬的前提是贡献可计量——通证（FT）把协作变成可结算的账",
    "证明体系 6/6：身份 · 资产 · 授权 · 合约 · 追溯 · 贡献")

# ============ P99 三重表达终章 ============
s, add = new_slide(prs, "终章：物理世界的三种表达", "世界模型 · 本体模型 · 大模型——数学、语义、Token 三重奏", "总图集 99")
TRI99 = [("世界模型", "数学表达", ["物理世界客观规律、基本公理", "物理场 + 数学建模（为状态建模）", "复刻物理世界的演化"], "A8DFA0", C("1E5E20")),
         ("本体模型", "语义表达", ["业务专家的行为模式、认知逻辑", "定义 AI 的身份边界、核心能力、行为约束", "本体语义规则 + 行为边界"], "00B900", WHITE),
         ("大模型", "Token 表达", ["文本 / 图像 Token", "通过 Token 处理和计算，自主感知", "Transformer 架构的涌现能力"], "008B00", WHITE)]
for i, (a_, b_, rows, hc, tc) in enumerate(TRI99):
    x = 40 + i*304
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 284, 60, f"t99_{i}"); solid(hd, C(hc))
    box(hd, [(a_, 15, True, tc), (b_, 10, False, tc)])
    cc = card(s, add, x, 166, 284, 186, f"c99_{i}", hc)
    yy = 178
    for r_ in rows:
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+14, yy, 256, 52, f"cr99_{i}_{yy}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 9.5, False, INK)])
        yy += 58
    if i < 2: right_arrow(s, add, x+288, 244, 12, 18, f"ta99_{i}", C("92D050"))
phy = add(MSO_SHAPE.RECTANGLE, 40, 366, 900, 22, "p99phy"); solid(phy)
box(phy, [("同源异构：三种表达都指向同一个物理世界——AI Agent 站在三者交汇处自主行动", 11.5, True, LGREEN)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 396, 900, 44, "p99n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("全书收束：数学保真、语义保对、Token 保活——本体把业务写进 AI 的世界观，智能体由此可信行动", 12, True, C("7A5C00")),
         ("总图集 99 页完 ｜ 逻辑架构忠实重建 · 百丽设计语言 v2.4.1", 9.5, False, GRAY)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch10 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
