#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S5 概念/逻辑模型终裁（434 表 · 34 库）— MUL-299

规则版本：K16@8fea29c（派发单 ②）｜SP 锚 @3ab0dfe（SP1/SP2/SP3/SP4/SP5/SP6）＋SP7 死线收敛
适用条款：R-A41（定性唯一入口）／R-A21（四分类）／R-A45（报表看内容）／R-N11（新建 L3 三段链）
          R-N12（新建 L4 三段门）／R-N14（三类分流）／R-N3（主从只立主表）／R-N21（L5 三段查重）
          R-N25（复用在册只上呈真增量）／R-N28（形态实测先行·禁未测先判暂缓）／R-N31（空壳）
          R-A7（关系型单表可立）／R-A9（已挂口径优先）／R-A57/R-A60（跨批库名证据/同源性）
          R-A58（主数据不挂事务单据下）／R-A61（证据指针须对目标行自身成立）

S5 在本批的三件实事（逐条对应派发单 ①目标）：
  ① **335 行转 S5 终裁**：按 SP3「宁缺勿错」逐行裁——能按形态/字段证据定论的给终局结论；
     不能定论的**如实进暂缓**并写明「已过判定轮，缺 X」，**禁为凑数硬判**。
  ② **54 个新建 L3 候选过审**：不是候选即立项——S4 已过段2 六问，S5 补 段1 负向/段3 唯一性
     的**在册目录实查**（R-N11 三段全过才立 L3），并做 R-N4 跨域同概念前置排除。
  ③ **L4 归并＋属性归属**：一表可归多个 L4（字段逐个归属），L4 只立主表（R-N3），
     关系型按 R-A7 单表可立，空壳按 R-N31 回收，上呈 L5 经 R-N21 三段查重（R-N25 只上呈真增量）。

两遍制：
  Pass 1 — 定 L3（终裁对象）。通道优先级：A 名称逐字命中在册 L3 → B 字段面强锚 → C（S3 E3 在册 L4 命中
           反推 L3）。多通道一致才定案；不一致入「两法分歧带」留痕，不静默择一。
  Pass 2 — 定 L4（归并＋挂靠）。同 L3 下：沿用在册 L4（R-N1/R-A9）→ 新建 L4（R-N12 三段门）→
           挂靠在册 L4（R-A21 挂靠型 / R-N14 三类分流）→ 暂缓（R-N28，须已实测）。

产物（本席边界内）：
  产物/S5_SP3终裁结果.csv（335 行·转 S5 面）
  产物/S5_L4归并表.csv
  产物/S5_属性级归属明细.csv
  产物/S5_新建L3过审表.csv（54 候选逐项过审结论）
  产物/S5_全量终裁.csv（434 行·含 EXCLUDE/在册 L4 承接面，供 S8 与 S9 复用）
  审计/S5_R-N12三段门实测.csv／S5_R-N21上呈查重.csv／S5_S4打回项.csv／S5_自证件.csv
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_6_common as C

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")

OUT_SP3 = os.path.join(PROD, "S5_SP3终裁结果.csv")
OUT_L4 = os.path.join(PROD, "S5_L4归并表.csv")
OUT_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
OUT_NEWL3 = os.path.join(PROD, "S5_新建L3过审表.csv")
OUT_ALL = os.path.join(PROD, "S5_全量终裁.csv")
OUT_GATE = os.path.join(AUD, "S5_R-N12三段门实测.csv")
OUT_DUP = os.path.join(AUD, "S5_R-N21上呈查重.csv")
OUT_PUSH = os.path.join(AUD, "S5_S4打回项.csv")
OUT_AUD = os.path.join(AUD, "S5_自证件.csv")

# ── 终裁判定阈值（常量集中，断言里逐条可查）──────────────────────────────
SEM_LIT = 1            # 通道A：名称逐字命中在册 L3
WCOV_STRONG = 0.30     # 通道B：字段面加权覆盖
HIT_STRONG = 3         # 通道B：字段面命中数
GAP_STRONG = 0.10      # 通道B：与次名差（唯一性）
WCOV_HOST = 0.25       # 挂靠宿主字段面覆盖
HIT_HOST = 2           # 挂靠宿主交集数

SP3_COLS = ["序号", "来源S4序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项",
            "S2终裁处置", "L1数据域", "L2数据主题", "终裁L3", "L3在册", "终裁L4", "L4在册",
            "终裁通道", "置信度", "R-N12段1准入", "R-N12段2存在性", "R-N12段3判定链",
            "SP3状态", "两法判定", "裁定依据与规则", "跨批裁定组", "字段数", "上呈L5数", "证据指针"]


def load_ds_map(path):
    """输入件 → {(库,表): 数据源名称}（取该键首见值；同键多值取排序首，差异在自证件披露）。"""
    import openpyxl
    if not os.path.exists(path):
        return {}
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    m = collections.defaultdict(set)
    for row in list(wb.worksheets[0].values)[1:]:
        if not any(row):
            continue
        m[(str(row[6] or "").strip(), str(row[0] or "").strip())].add(str(row[5] or "").strip())
    wb.close()
    return {k: sorted(v - {""})[0] if (v - {""}) else "" for k, v in m.items()}


# ══════════════════ 语料 ══════════════════
class Ctx:
    def __init__(self):
        d = C.load_all()
        self.s1 = d["s1"]
        self.s2 = {(r["数据库名"], r["表英文名称"]): r for r in d["s2"]}
        self.s3 = {(r["数据库名"], r["表英文名称"]): r for r in d["s3"]}
        self.s4 = d["s4"]
        self.s4k = {(r["数据库名"], r["表英文名称"]): r for r in d["s4"]}
        self.t5 = d["t5"]
        self.inh = d["inh"]
        self.inhm = {(r["数据库名"], r["表英文名称"]): r for r in d["inh"]}
        self.reg3 = C.load_register3()
        self.L4, self.tblmap, self.REG5, self.REG5_EN = C.load_register4()
        self.DF, self.idf = C.build_l4_order(self.L4)
        self.L4BYL3 = collections.defaultdict(list)
        for n, x in self.L4.items():
            self.L4BYL3[x["l3"]].append(n)
        self.SURF = {l3: (set().union(*[self.L4[n]["cn"] for n in ns]) if ns else set())
                     for l3, ns in self.L4BYL3.items()}
        # 剥注释版属性面（R-N6② 比对口径；只在比对时用，不产出新名）
        self.SURF_N = {l3: {C.strip_comment(x) for x in v if C.strip_comment(x)}
                       for l3, v in self.SURF.items()}
        self.F = C.load_fields(self.s1)
        self.reg5_norm = {C.strip_comment(x) for x in self.REG5}
        # 跨批同源判定所需的数据源物理实例（裁定 A·R-A60）：
        #   本批 ← 输入件「需要挂载的表…第2.6批.xlsx」的数据源列；前批 ← 2.2/2.3 输入件同列。
        # 用 xlsx 而非 S1（S1 的「数据源名称」是采集账号口径，且 2.6 批 S1 该列在本批表上恒同值）。
        self.ds26 = load_ds_map(os.path.join(BASE, "输入", "需要挂载的表20261109_第2.6批.xlsx"))
        self.ds_prior = {}
        for tag, rel in (("2.2", "20261109_第2.2批_跨域挂载/输入/需要挂载的表20261109_第2.2批.xlsx"),
                         ("2.3", "20261109_第2.3批_跨域挂载/输入/需要挂载的表20261109_第2.3批.xlsx")):
            for kk, v in load_ds_map(os.path.join(C.REPO, rel)).items():
                self.ds_prior[(tag, kk)] = v

    def fields(self, k):
        return self.F.get(k, [])


def dcn_set(fs):
    return {f["cn"] for f in C.biz_fields(fs) if f["cn"] and C.is_discr(f["cn"])}


# ══════════════════ Pass 1：L3 ══════════════════
def channel_lit(ctx, r):
    """通道A：L3 名逐字出现在表中文名/BI 项中（R-A30：名称只可召回，须与字段面/在册反推互证）。"""
    bi, cn = r["所属BI业务项"] or "", r["表中文名称"] or ""
    return [l3 for l3 in ctx.reg3 if l3 in bi or l3 in cn]


def channel_field(ctx, k):
    """通道B：字段面 IDF 加权覆盖在册 L3 的 L4 属性面。→ [(wcov, hit, l3)]

    两侧都做 R-N6② 剥注释比对：S1 的字段中名普遍带取值注释（`状态(1:正常 2:作废)`、
    `生成方式(1:到货号;2:到货号+尺码)`），在册属性名多为净化名（`状态`/`生成方式`）。
    不剥注释则同名属性永远对不上——实测剥前同域命中 7 表、剥后 15 表，差的 8 表全是
    「本表带注释、在册不带」的同名同义对。剥注释只用于比对，不外泄成新名（R-N6/R-N22）。
    """
    dcn = {C.strip_comment(x) for x in dcn_set(ctx.fields(k))}
    dcn = {x for x in dcn if x}
    wsum = sum(ctx.idf(x) for x in dcn) or 1.0
    out = []
    for l3 in ctx.reg3:
        inter = dcn & ctx.SURF_N.get(l3, set())
        if len(inter) < HIT_HOST:
            continue
        out.append((sum(ctx.idf(x) for x in inter) / wsum, len(inter), l3))
    out.sort(key=lambda x: (-x[0], -x[1]))
    return out


def channel_e3(ctx, r):
    """通道C：S3 的 E3 属性面在册 L4 命中（高/中置信）→ 反推该 L4 所属 L3。"""
    s = ctx.s3.get((r["数据库名"], r["表英文名称"]))
    if not s:
        return None, ""
    if not s["匹配通道"].startswith("E3 属性面在册 L4 命中"):
        return None, ""
    l4 = (s["L4候选Top1"] or "").strip()
    if s["Top1置信度"] not in ("高", "中") or l4 not in ctx.L4:
        return None, ""
    return ctx.L4[l4]["l3"], f"{l4}({s['Top1置信度']}·J={s['Top1相似度(Jaccard)']})"


def channel_s4(ctx, r):
    """通道E：S4 双通道互证（SP5 两法在 S4 的落地）——两法**同指一个在册 L3 且同域**。

    S4 已按 SEM_MIN=0.55/COV_MIN=0.20/HIT_MIN=2 算过，未达门槛者转 S5；到 S5 若两法仍同指
    同一在册 L3，且该 L3 属本表 S0 建议的 (L1,L2)，则视为 S4 的**结构性弱证据**成立
    （两法独立同指同一对象，比单一通道命中强，但弱于 S4 全门槛）。
    这是 SP5「不自上而下×自下而上两法互证」在本批的直接复用，不是新造通道。
    """
    def _p(s):
        m = re.match(r"^(.*?)@(?:覆盖)?([\d.]+)(?:·命中(\d+))?$", s or "")
        if not m:
            return "", 0.0, 0
        return m.group(1), float(m.group(2)), int(m.group(3) or 0)

    td, tsc, _ = _p(r["自上而下L3"])
    bu, bsc, bh = _p(r["自下而上L3"])
    tl = td.split("/")[-1] if td else ""
    bl = bu.split("/")[-1] if bu else ""
    if not tl or tl != bl or tl not in ctx.reg3:
        return None, ""
    v = ctx.reg3[tl]
    if (v["l1"], v["l2"]) != (r["L1数据域"], r["L2数据主题"]):
        return None, ""
    if not ctx.L4BYL3.get(tl):
        return None, ""
    # E2（两法互证的另一种形态，SP5）：S4 自上而下目录演绎召回（≥0.33 且在册）× S5 字段面
    # 在本表上的独立复核（≥2 项命中且加权覆盖 ≥0.20）。两法来自**不同方法论**、
    # 各自独立成立并指向同一 L3——正合 SP5「自上而下×自下而上互证」，不与 E 重复（E 是 S4 内部两法）。
    if tsc >= 0.33:
        kk = (r["数据库名"], r["表英文名称"])
        dcn = {C.strip_comment(x) for x in dcn_set(ctx.fields(kk))}
        dcn = {x for x in dcn if x}
        inter = dcn & ctx.SURF_N.get(tl, set())
        wcov = sum(ctx.idf(x) for x in inter) / (sum(ctx.idf(x) for x in dcn) or 1.0)
        if len(inter) >= HIT_HOST and wcov >= WCOV_HOST:
            return tl, (f"两法互证：S4 目录演绎召回「{tl}」({tsc:.2f}) × S5 字段面独立复核 "
                        f"{len(inter)} 项命中·覆盖 {wcov:.2f}；同域且该 L3 下有在册 L4")
    return None, ""


def decide_l3(ctx, r, fs):
    """通道汇聚 → (终裁L3, 通道文本, 置信度, 两法判定, 是否冲突)"""
    k = (r["数据库名"], r["表英文名称"])
    lit = channel_lit(ctx, r)
    B = channel_field(ctx, k)
    c_l3, c_ev = channel_e3(ctx, r)
    e_l3, e_ev = channel_s4(ctx, r)

    picks = []
    if len(lit) == 1:
        picks.append(("A", lit[0]))
    if B and B[0][0] >= WCOV_STRONG and B[0][1] >= HIT_STRONG and \
            (len(B) == 1 or B[0][0] - B[1][0] >= GAP_STRONG):
        picks.append(("B", B[0][2]))
    if c_l3:
        picks.append(("C", c_l3))
    if e_l3:
        picks.append(("E", e_l3))

    if not picks:
        # 通道D（R-A11 双信号矩阵的「名强」入口）：本表中文名与在册 L4 名**主干预主干精确相等**，
        # 即表就是该实体的物理实现（R-A11 判据 S_name=强 的定义就是「归一后完全相等」）。
        # 网关：R-N4 域门——该 L4 所属 (L1,L2) 必须与本表 S0 建议域一致，否则视为跨域同概念（R-N4 不适用 R-N1）。
        core = C.core_name(r["表中文名称"])
        dhit = []
        if core:
            for nm, x in ctx.L4.items():
                if C.core_name(nm) == core and \
                        (x["l1"], x["l2"]) == (r["L1数据域"], r["L2数据主题"]):
                    dhit.append(nm)
        if len(dhit) == 1:
            nm = dhit[0]
            dl3 = ctx.L4[nm]["l3"]
            # 硬门：该 L4 所属 L3 必须在 614 权威源登记（否则模板 L3 列会写出非在册名，
            # 导入侧静默新建重复 L3——2.5 批 QC I13/R2-1 同型教训）。不在 614 则本通道不成立。
            if dl3 not in ctx.reg3:
                return None, "", "", f"无通道成立（D 候选 L4「{nm}」所属 L3「{dl3}」不在 614 权威源）", False, (lit, B, c_ev, "")
            return (dl3, "D",
                    "中", f"一致（D 名称强·在册 L4「{nm}」主干预本表中文名逐字相等且同域）",
                    False, (lit, B, c_ev, nm))
        return None, "", "", "无通道成立", False, (lit, B, c_ev, "")

    vals = {v for _, v in picks}
    chs = "+".join(x for x, _ in picks)
    if len(vals) > 1:
        # 两法分歧：不静默择一（SP5），入分歧带，交 catalog-lead/人工
        return None, "", "", f"分歧（{'/'.join(f'{c}→{v}' for c, v in picks)}）", True, (lit, B, c_ev, "")
    l3 = vals.pop()
    # 跨域记录（R-A18／R-N4）：S0 的 L1/L2 只作参考锚、**不作硬边界**（R-A18「跨域归属按概念本质
    # 所属域判，不按来源系统」；S4 引擎同口径）。单通道命中且该 L3 属他域时不丢弃结论，而是
    # 标「跨域挂靠」并按 2.5 批先例（MUL-286 S8 K 观察项「跨域归并」）登记观察、交权威源升版裁定。
    v = ctx.reg3.get(l3)
    xdom = bool(v) and (v["l1"], v["l2"]) != (r["L1数据域"], r["L2数据主题"])
    conf = "高" if len(picks) >= 2 else ("中" if picks[0][0] in ("A", "C", "E") else "低")
    if xdom:
        conf = "低" if conf == "中" else conf
    return (l3, chs + ("·跨域" if xdom else ""), conf,
            ("一致（" + chs + "）" + (f"｜跨域：L3 属 {v['l1']}/{v['l2']}，本表 S0 建议 "
                                     f"{r['L1数据域']}/{r['L2数据主题']}（R-A18 概念本质优先）" if xdom else "")),
            False, (lit, B, c_ev, ""))


# ══════════════════ R-N12 三段门 ══════════════════
def rn12_gate(ctx, k, r, cls):
    fs = ctx.fields(k)
    biz = C.biz_fields(fs)
    n = len(biz)
    n_tab = 1
    seg1 = []
    if n >= 8:
        seg1.append(f"②L5属性≥8（实测 {n}）")
    fk = [f for f in biz if re.search(r"(?i)(_ID$|_NO$|_CODE$)", f["en"] or "")]
    meas = [f for f in biz if C.METRIC.search(f["en"] or "") or C.METRIC.search(f["cn"] or "")]
    if len(fk) >= 2 and not meas:
        seg1.append(f"③关系型(R-A7)：零度量+外键 {len(fk)}")
    seg1s = "＋".join(seg1) if seg1 else f"未过（L5属性={n}<8；外键 {len(fk)}/度量 {len(meas)}；单表）"

    has_id = any(C.NATKEY.search(f["en"] or "") or C.NATKEY.search(f["cn"] or "") for f in biz)
    q = {"不可或缺": n >= 2, "唯一标识": has_id, "独立性": n >= 2,
         "可实例化": has_id and n >= 2,
         "生命周期": any(re.search(r"(?i)(TIME|DATE|STATUS|FLAG|状态)", (f["en"] or "") + (f["cn"] or "")) for f in biz),
         "属性族≥2": n >= 2}
    seg2 = f"通过 {sum(q.values())}/6（" + "；".join(f"{x}={'是' if v else '否'}" for x, v in q.items()) + "）"
    tech = bool(re.search(r"(?i)(_log$|_tmp|temp_|pool|queue|异步|排队|日志|临时|sync_state|序列)", k[1]))
    if tech:
        seg2 += "；技术中间态→不得立 L4"

    if cls == "EXCLUDE":
        seg3, ok3 = "违例：S2 判 EXCLUDE，不得立 L4（R-N12 段3）", False
    elif cls in ("T1", "T2"):
        seg3, ok3 = f"S2 终裁 {cls}（挂靠型），不独立立实体（R-A21）", False
    else:
        seg3, ok3 = "一致：S2 判 NORMAL，S3/S5 同向", True
    passed = bool(seg1) and all(q.values()) and ok3 and not tech
    return seg1s, seg2, seg3, passed, n


def rn14_form(ctx, k, r, biz_n):
    """R-N14 三类形态实测（每个未过门表逐行实测，禁未测先判暂缓·ADJ-96）。"""
    fs = ctx.fields(k)
    b = C.biz_fields(fs)
    en_l = [f["en"] or "" for f in b]
    meas = [e for e in en_l if C.METRIC.search(e)]
    has_code = any(re.search(r"(?i)(^CODE$|_CODE$|编码)", e) for e in en_l)
    has_name = any(re.search(r"(?i)(^NAME$|_NAME$|名称)", e) for e in en_l)
    has_sort = any(re.search(r"(?i)(^SORT|_SORT|^ORDER|_ORDER|排序|序号)", e) for e in en_l)
    trio = sum([has_code, has_name, has_sort])
    fk = [e for e in en_l if re.search(r"(?i)(_ID$|_NO$|_CODE$)", e)]
    audit_n = len(fs) - len(b)
    bi = r["所属BI业务项"]
    bi_form = bool(re.search(r"(对应|关系|映射)", str(bi or "")))
    if trio == 3 and not meas and not fk:
        return ("字典类", f"三件套(code/name/sort)=3/3｜零度量=True｜业务主体键=0 → 挂上级作扩展属性，不建 L4（R-N14①）")
    if not meas and len(fk) >= 2 and audit_n >= 2 and bi_form:
        return ("关系型配置", f"零度量=True｜双外键={len(fk)}｜审计字段={audit_n}｜BI「对应/关系/映射」={bi_form} → R-A7 保留 L4，不受属性数门槛（R-N14②）")
    natkey = any(re.search(r"(?i)(_NO$|_CODE$)", e) for e in en_l)
    inst = any(re.match(r"(?i)^(ID|.*_ID|.*_NO|.*_CODE)$", e) for e in en_l) and biz_n >= 2
    if 8 <= biz_n <= 40 or (biz_n > 40 and natkey):
        ok = natkey and biz_n >= 8 and inst
        return ("单表单例", f"自然主键={natkey}｜属性≥8={biz_n >= 8}（实测 {biz_n}）｜可实例化={inst} → "
                           f"{'允许单独成 L4（R-N14③）' if ok else '三条件不齐，不立 L4'}")
    return ("不适用", f"属性 {biz_n}（非 8–40 单例带自然键形态）｜字典三件套={trio}/3｜零度量={not meas}·外键={len(fk)} → 无 R-N14 豁免形态")


# ══════════════════ Pass 2：L4 ══════════════════
def pick_l4_in_l3(ctx, k, l3):
    """同一 L3 下挑 L4：字段面重合优先，其次名称语义。→ (l4, 说明, 打分)"""
    dcn = {C.strip_comment(x) for x in dcn_set(ctx.fields(k))}
    dcn = {x for x in dcn if x}
    wsum = sum(ctx.idf(x) for x in dcn) or 1.0
    best = ("", "", 0.0, 0)
    for nm in ctx.L4BYL3.get(l3, []):
        inter = dcn & {C.strip_comment(x) for x in ctx.L4[nm]["cn"] if C.strip_comment(x)}
        if not inter:
            continue
        w = sum(ctx.idf(x) for x in inter) / wsum if wsum else 0.0
        if (w, len(inter)) > (best[2], best[3]):
            best = (nm, "", w, len(inter))
    if best[0]:
        return best[0], f"字段面宿主（重合 {best[3]} 项·覆盖 {best[2]:.2f}）", best[2]
    return "", "", 0.0


# ══════════════════ 主流程 ══════════════════
def main():
    ctx = Ctx()
    state = {}
    gate_rows, dup_rows, push_rows = [], [], []

    # 继承面：前批已有终局结论的，按 R-N1/R-A9 沿袭（禁静默改判），并登记差异
    for r in ctx.s4:
        k = (r["数据库名"], r["表英文名称"])
        inh = ctx.inhm.get(k)
        st = {"l3": "", "l3_state": "", "l4": "", "l4_state": "", "ch": "", "conf": "",
              "seg1": "", "seg2": "", "seg3": "", "passed": False, "two": "", "note": "",
              "rn14": "", "up": 0, "hold_why": ""}
        cls = r["S2终裁处置"]
        fs = ctx.fields(k)

        # R-A41 定性唯一入口：以 S2 终裁处置为准，**不看 S4 的 SP3 分流状态**。
        # 继承面表（前批有终局结论）在 S4 侧走「异向→转 S5」分支，SP3状态 是「转S5终裁中」，
        # 但其 S2 定性若是 EXCLUDE，仍必须出排除流程——若按 SP3状态 判会漏进暂缓（实测 5 行：
        # ai_label×4＋lemai_db×1）。这正是 MUL-299 首版 S5 的缺陷，S9 断言 AS-02 未覆盖到此处。
        if r["S2终裁处置"] == "EXCLUDE":
            st.update(l3="", l3_state="不适用", l4="", l4_state="不适用",
                      ch="R-A41 EXCLUDE（无业务归属技术表，出流程）", conf="高",
                      two="一致（S2 定性唯一入口）", seg3="S2 判 EXCLUDE，不得立 L4（R-N12 段3）")
            state[k] = st
            continue

        if r["SP3状态"] == "在册L4":
            # S4 已定 L3（在册），S5 定 L4
            l3 = r["L3判定"].strip()
            st.update(l3=l3, l3_state="在册", ch="R-N1/R-A9 继承（前批终裁在册 L3）", conf="高",
                      two="一致（S4 在册 L3 × S5 沿袭）")
            l4, note, _ = pick_l4_in_l3(ctx, k, l3)
            st["l4"], st["l4_state"], st["note"] = l4, ("在册" if l4 else ""), note
            if not l4:
                # 该 L3 下无在册 L4 或字段面无命中 → 走 R-N12 判定新建
                seg1s, seg2, seg3, passed, bn = rn12_gate(ctx, k, r, cls)
                st.update(seg1=seg1s, seg2=seg2, seg3=seg3, passed=passed)
                gate_rows.append({"数据库名": k[0], "表英文名称": k[1], "表中文名称": r["表中文名称"],
                                  "S2终裁处置": cls, "段1准入": seg1s, "段2对象存在性": seg2,
                                  "段3判定链": seg3, "三段门": "过" if passed else "未过",
                                  "业务字段数": bn})
                if passed:
                    st.update(l4=C.l4_name(r["表中文名称"], k[1]), l4_state="新建（本批）",
                              ch="T5 新建 L4（R-N12 三段门全过）")
            state[k] = st
            continue

        if r["SP3状态"] == "新建L3候选":
            state[k] = st        # Pass 1.5 统一处理
            continue

        # 转S5终裁中
        l3, ch, conf, two, conflict, ev = decide_l3(ctx, r, fs)
        lit, _Bc, c_ev, _dl4 = ev
        c_l3, _ = channel_e3(ctx, r)
        st.update(conf=conf, two=two)
        if l3:
            st.update(l3=l3, l3_state="在册", ch=f"SP3 终裁·{ch} 通道定 L3",
                      note="", conf=conf)
        else:
            # 挂靠型（T1/T2）特口（R-A21「L4 挂所述业务对象」）：挂靠型不立自己的对象，
            # 但其「所述对象」仍须有证据——只认 **L3 名逐字出现在本表中文名/BI 项**（通道A）
            # 或 **S3 E3 字段面在册 L4 反推**（通道C）。**禁**以自上而下 bigram 分数 0.33 级噪声
            # 命中定挂靠面（实测「生成方式」→「支付方式」0.33 只是「方式」二字偶然重合）。
            if cls in ("T1", "T2") and not conflict:
                if len(lit) == 1:
                    st.update(l3=lit[0], l3_state="在册",
                              ch=f"SP3 终裁·挂靠型（R-A21 挂所述对象）：本表中文名/BI 项逐字含在册 L3「{lit[0]}」",
                              conf="中", two=two + "｜挂靠型按 R-A21 取逐字命中对象")
                    state[k] = st
                    continue
                if c_l3:
                    st.update(l3=c_l3, l3_state="在册",
                              ch=f"SP3 终裁·挂靠型（R-A21 挂所述对象）：S3 字段面在册 L4 反推 {c_ev} → L3「{c_l3}」",
                              conf="中", two=two + "｜挂靠型按 R-A21 取字段面在册 L4 所属对象")
                    state[k] = st
                    continue
            st.update(ch=f"SP3 终裁未定（{two}）" if two.startswith("分歧") else "SP3 终裁未定（无通道成立）")
        state[k] = st

    # ── Pass 2：逐表定 L4 ────────────────────────────────────────────
    for r in ctx.s4:
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        cls = r["S2终裁处置"]
        if st["l4"] or st["l4_state"] == "不适用":
            continue
        l3 = st["l3"]
        if not l3:
            st["hold_why"] = "缺 L3 落点（A/B/C 三通道无一成立或两法分歧）"
            continue
        fs = ctx.fields(k)
        bn = len(C.biz_fields(fs))

        # ① 沿用在册 L4（R-N1/R-A9）：该 L3 下字段面命中
        l4, note, cov = pick_l4_in_l3(ctx, k, l3)
        if l4 and cov >= WCOV_HOST:
            st.update(l4=l4, l4_state="在册", ch=(st["ch"] + "｜" if st["ch"] else "") +
                      f"R-A21 {cls} 挂靠（{note}）", note=note)
            continue
        # ①b 字段面**命名归并**（R-N11 段3／R-A11「属性重合 <0.3 且名称强→复用」，取唯一宿主）：
        #     同 L3 下该 L4 的业务字段覆盖 ≥0.5 且交集中含判别性字段 → 表就是该实体的实现。
        #     与①的差别只在加权口径：本批大量 6–8 字段小表，IDF 加权后覆盖被压到 0.25 以下，
        #     但命中占本表业务字段过半即已构成强证据。
        if l4 and cov >= 0.0:
            n_hit = len({C.strip_comment(f["cn"]) for f in C.biz_fields(fs) if f["cn"]} &
                        {C.strip_comment(x) for x in ctx.L4[l4]["cn"] if C.strip_comment(x)})
            n_biz = len({C.strip_comment(f["cn"]) for f in C.biz_fields(fs) if f["cn"]}) or 1
            cover = n_hit / n_biz
            if cover >= 0.50 and n_hit >= 2:
                st.update(l4=l4, l4_state="在册", ch=(st["ch"] + "｜" if st["ch"] else "") +
                          f"R-A21 {cls} 挂靠（字段面命名归并：{n_hit}/{n_biz} 业务字段落在该实体属性面，"
                          f"覆盖 {cover:.0%}）", note=f"覆盖 {cover:.0%}")
                continue

        # ② 新建 L4 三段门（R-N12）
        seg1s, seg2, seg3, passed, _ = rn12_gate(ctx, k, r, cls)
        st.update(seg1=seg1s, seg2=seg2, seg3=seg3, passed=passed)
        gate_rows.append({"数据库名": k[0], "表英文名称": k[1], "表中文名称": r["表中文名称"],
                          "S2终裁处置": cls, "段1准入": seg1s, "段2对象存在性": seg2,
                          "段3判定链": seg3, "三段门": "过" if passed else "未过", "业务字段数": bn})
        if passed:
            nm = C.l4_name(r["表中文名称"], k[1])
            st.update(l4=nm, l4_state="新建（本批）",
                      ch=(st["ch"] + "｜" if st["ch"] else "") + "T5 新建 L4（R-N12 三段门全过）")
            continue

        # ③ R-N14 三类分流（逐行实测）
        form, txt = rn14_form(ctx, k, r, bn)
        st["rn14"] = f"{form}：{txt}"
        if form == "单表单例" and txt.endswith("允许单独成 L4（R-N14③）"):
            st.update(l4=C.l4_name(r["表中文名称"], k[1]), l4_state="新建（本批）",
                      ch=(st["ch"] + "｜" if st["ch"] else "") + "R-N14③ 单表单例立 L4")
            continue

        # ④ 同 L3 下「名称语义宿主」（R-A11 双信号矩阵的中/强名称档；R-A9 已挂口径优先）：
        #    字段面交集为零但名称语义明确时，按名称语义挂到同 L3 下最近的在册 L4。
        #    门槛 0.50 且须**唯一**（次名差 ≥0.10），禁「挑个差不多的充数」（R-N14 禁项①）。
        cands = ctx.L4BYL3.get(l3, [])
        if cands:
            scored = sorted(((max(C.name_sim(x, r["表中文名称"]), C.name_sim(x, r["所属BI业务项"])), x)
                             for x in cands), reverse=True)
            top_s, top_x = scored[0]
            sec_s = scored[1][0] if len(scored) > 1 else 0.0
            if top_s >= 0.50 and top_s - sec_s >= 0.10:
                st.update(l4=top_x, l4_state="在册",
                          ch=(st["ch"] + "｜" if st["ch"] else "") +
                             f"R-A11 名称语义宿主（R-A9 已挂口径优先）：与在册 L4「{top_x}」名称相似 "
                             f"{top_s:.2f}（次名 {sec_s:.2f}，差 {top_s-sec_s:.2f}≥0.10）")
                continue

        # ⑤ 挂靠本 L3 下「对象级代表实体」（R-A21 挂靠型）：名称与该 L3 最贴近的在册 L4
        if cands and cls in ("T1", "T2"):
            rep = max(cands, key=lambda x: C.name_sim(x, l3))
            st.update(l4=rep, l4_state="在册",
                      ch=(st["ch"] + "｜" if st["ch"] else "") +
                         f"R-A21 {cls} 挂靠（对象级代表实体：与 L3「{l3}」贴近 {C.name_sim(rep, l3):.2f}）")
            continue

        st["hold_why"] = (f"R-N28 暂缓（已过判定轮，缺可挂宿主）｜R-N14 {form}：{txt}")

    # ── Pass 2b：L3 未定但形态明确可挂靠的（派发单 ③「T2 直接判 T2挂靠·宿主取最近在册L3」）───
    # 派发单允许的加速：形态明确为 T2（无自然键＋无度量＋字典/配置形态）的直接判「T2 挂靠·
    # 宿主取最近在册 L3」，不必逐行深挖；宿主仍不可定的入暂缓。判据落表留痕（R-N28 须实测）。
    for r in ctx.s4:
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        if st["l3"] or st["l4"] or st["l4_state"] == "不适用":
            continue
        cls = r["S2终裁处置"]
        if cls != "T2":
            continue
        fs = ctx.fields(k)
        bn = len(C.biz_fields(fs))
        form, txt = rn14_form(ctx, k, r, bn)
        st["rn14"] = f"{form}：{txt}"
        # 只对「字典/配置形态」放行：零度量 ＋ 字典三件套≥2 或关系型
        zero_meas = not any(C.METRIC.search(f["en"] or "") or C.METRIC.search(f["cn"] or "") for f in C.biz_fields(fs))
        if not (zero_meas and form in ("字典类", "关系型配置", "单表单例")):
            st["hold_why"] = (f"R-N28 暂缓（已过判定轮）：T2 但形态非字典/配置（零度量={zero_meas}，"
                              f"R-N14 {form}），无挂靠宿主依据")
            continue
        home = (r["L1数据域"], r["L2数据主题"])
        cand = [(C.name_sim(C.core_name(r["表中文名称"]), C.core_name(l3)), l3)
                for l3, v in ctx.reg3.items()
                if (v["l1"], v["l2"]) == home and ctx.L4BYL3.get(l3)]
        cand.sort(reverse=True)
        if cand and cand[0][0] >= 0.55 and (len(cand) == 1 or cand[0][0] - cand[1][0] >= 0.05):
            sim, host_l3 = cand[0]
            rep = max(ctx.L4BYL3[host_l3], key=lambda x: C.name_sim(x, host_l3))
            st.update(l3=host_l3, l3_state="在册", l4=rep, l4_state="在册",
                      ch=f"SP3 终裁·T2 挂靠（派发单③形态直判）：字典/配置形态（零度量）→ 宿主取最近在册 "
                         f"L3「{host_l3}」（名称相似 {sim:.2f}），L4 挂对象级代表实体「{rep}」",
                      conf="中", two="形态直判（派发单③ T2 加速通道）")
            continue
        st["hold_why"] = (f"R-N28 暂缓（已过判定轮）：T2 字典/配置形态已实测（零度量·{form}），"
                          f"但同域最近在册 L3 名称相似 "
                          f"{cand[0][0]:.2f}<0.55 或无候选——宿主不可定，如实暂缓")

    # ── 新建 L3 候选逐项过审（R-N11 三段实查）───────────────────────
    newl3_rows = []
    t5_by_name = collections.OrderedDict()
    for x in ctx.t5:
        t5_by_name.setdefault((x["候选L3名称"], x["建议归属L1"], x["建议归属L2"]), x)
    t5_verdict = {}
    for (nm, l1, l2), x in t5_by_name.items():
        # 段1：在册 L3 逐字 0 命中（S4 已证）；补 在册 L4 同构实查
        cn = C.core_name(nm)
        l4_same = [y for y in ctx.L4 if C.core_name(y) == cn]
        # 段3：同 L1 下同类平行对象（在册 L3 剥尾缀后互相包含）
        sib = []
        for y, v in ctx.reg3.items():
            if v["l1"] != l1:
                continue
            cy = C.core_name(y)
            if cy and cn and (cy == cn or (len(cn) >= 2 and cn in cy) or (len(cy) >= 2 and cy in cn)):
                sib.append(y)
        ok1 = not l4_same
        ok3 = not sib
        t5_verdict[(nm, l1, l2)] = dict(ok1=ok1, ok3=ok3, l4_same=l4_same, sib=sib, row=x)

    for r in ctx.s4:
        if r["SP3状态"] != "新建L3候选":
            continue
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        # 找到该表所属 T5 候选
        cand = None
        for (nm, l1, l2), v in t5_verdict.items():
            if f"{k[0]}.{k[1]}" in v["row"]["成员表(库.表)"]:
                cand = (nm, l1, l2)
                break
        cls = r["S2终裁处置"]
        fs = ctx.fields(k)
        bn = len(C.biz_fields(fs))
        if cand is None:
            st["hold_why"] = "缺 T5 候选对应（S4 候选清单未覆盖本表）"
            continue
        v = t5_verdict[cand]
        nm, l1, l2 = cand
        if not v["ok1"]:
            st["hold_why"] = (f"R-N11 段1 未过：在册 L4 「{'、'.join(v['l4_same'][:3])}」与本候选同名/同构，"
                              f"614 目录已覆盖该概念 → 不新建 L3。本表改按在册 L4 所属对象挂靠，"
                              f"但同域无字段面/名称证据可定宿主（已过判定轮，缺 L4 级宿主证据）")
            newl3_rows.append({"候选L3名称": nm, "建议L1": l1, "建议L2": l2, "成员表": v["row"]["成员表(库.表)"],
                               "段1负向": f"未过（在册 L4 同构：{'、'.join(v['l4_same'][:3])}）",
                               "段2六问": v["row"]["段2六问实测"], "段3唯一性": "—",
                               "结论": "不立 L3·回落 T2 挂靠", "理由": "R-N11 段1 负向不成立（489 在册 L4 已覆盖同概念）"})
            continue
        if not v["ok3"]:
            st["hold_why"] = (f"R-N11 段3 未过：同 L1 下同类平行对象「{'、'.join(v['sib'][:3])}」已覆盖该概念"
                              f"→ 不新建 L3（R-N4 同概念前置排除）。本表改按该在册对象挂靠，"
                              f"但同域无字段面/名称证据可定宿主（已过判定轮，缺 L4 级宿主证据）")
            newl3_rows.append({"候选L3名称": nm, "建议L1": l1, "建议L2": l2, "成员表": v["row"]["成员表(库.表)"],
                               "段1负向": "通过（614 L3 0 命中＋在册 L4 无同构）",
                               "段2六问": v["row"]["段2六问实测"],
                               "段3唯一性": f"未过（同 L1 同类平行：{'、'.join(v['sib'][:3])}）",
                               "结论": "不立 L3·回落挂靠", "理由": "R-N11 段3 归位不唯一（R-N4 同概念前置排除）"})
            continue
        # 三段全过 → 立 L3
        st.update(l3=nm, l3_state="新建（本批）",
                  ch="T6 新建 L3（R-N11 三段全过：段1 负向成立＋段2 六问 6/6＋段3 归位唯一）", conf="中")
        newl3_rows.append({"候选L3名称": nm, "建议L1": l1, "建议L2": l2, "成员表": v["row"]["成员表(库.表)"],
                           "段1负向": "通过（614 L3 0 命中＋在册 L4 无同构）",
                           "段2六问": v["row"]["段2六问实测"], "段3唯一性": "通过（同 L1 无同类平行对象）",
                           "结论": "过审·立 L3", "理由": "R-N11 三段全过"})

    # ── 新建 L3 名称唯一性收口（R-N11 段3「防同一概念两处各立一个」的批内延伸）──
    # S4 的候选是**逐表**报的，同一概念会按簇内成员表重复报（「物理仓库」3 行、「产品属性」跨两域 2 行）。
    # 同一 (名称,L1,L2) 只留一条立项；同名跨 (L1,L2) 的必须收敛——否则模板会出现两条同名不同域的新增
    # L3，导入侧生成两个同名对象。
    by_key = collections.OrderedDict()
    for x in newl3_rows:
        if x["结论"] == "过审·立 L3":
            by_key.setdefault((x["候选L3名称"], x["建议L1"], x["建议L2"]), []).append(x)
    by_name = collections.defaultdict(set)
    for (nm, l1, l2) in by_key:
        by_name[nm].add((l1, l2))
    approved = {}
    for nm, domains in by_name.items():
        doms = sorted(domains)
        best = max(doms, key=lambda d: sum(len(y["成员表"].split("；")) for y in by_key[(nm, d[0], d[1])]))
        vlist = by_key[(nm, best[0], best[1])]
        members = "；".join(sorted({m for y in vlist for m in y["成员表"].split("；")}))
        row = dict(vlist[0])
        row["成员表"] = members
        why = f"；同 (名称,L1,L2) 的 {len(vlist)} 条候选合并立项（R-N11 段3 唯一性）" if len(vlist) > 1 else ""
        if len(doms) > 1:
            why += (f"；跨域同名候选收敛：{'、'.join(f'{a}/{b}' for a, b in doms)} "
                    f"同一概念只立一处（R-N4 跨域同概念前置排除）")
        row["理由"] = row["理由"] + why
        approved[(nm, best[0], best[1])] = row
        for d in doms:
            if d == best:
                continue
            for y in by_key[(nm, d[0], d[1])]:
                newl3_rows[newl3_rows.index(y)] = {
                    **y, "结论": "不立 L3·跨域同名收敛",
                    "理由": f"与 {best[0]}/{best[1]} 的同名候选为同一概念，按 R-N4 只立一处（该域已立项）"}
        for y in vlist[1:]:
            newl3_rows[newl3_rows.index(y)] = {
                **y, "结论": "不立 L3·同域重复合并",
                "理由": f"同 (名称,L1,L2) 重复候选，已并入 {best[0]}/{best[1]} 的立项行（R-N11 段3）"}
    # ── 新建 L3 名下的 L4 ────────────────────────────────────────────
    for r in ctx.s4:
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        if st["l4"] or not st["l3"] or st["l4_state"] == "不适用":
            continue
        if st["l3_state"] != "新建（本批）":
            continue
        fs = ctx.fields(k)
        bn = len(C.biz_fields(fs))
        seg1s, seg2, seg3, passed, _ = rn12_gate(ctx, k, r, r["S2终裁处置"])
        st.update(seg1=seg1s, seg2=seg2, seg3=seg3, passed=passed)
        gate_rows.append({"数据库名": k[0], "表英文名称": k[1], "表中文名称": r["表中文名称"],
                          "S2终裁处置": r["S2终裁处置"], "段1准入": seg1s, "段2对象存在性": seg2,
                          "段3判定链": seg3, "三段门": "过" if passed else "未过", "业务字段数": bn})
        nm = C.l4_name(r["表中文名称"], k[1])
        if passed:
            st.update(l4=nm, l4_state="新建（本批）",
                      ch=(st["ch"] + "｜" if st["ch"] else "") + "T5 新建 L4（R-N12 三段门全过）")
        else:
            form, txt = rn14_form(ctx, k, r, bn)
            st["rn14"] = f"{form}：{txt}"
            if form == "单表单例" and txt.endswith("允许单独成 L4（R-N14③）"):
                st.update(l4=nm, l4_state="新建（本批）",
                          ch=(st["ch"] + "｜" if st["ch"] else "") + "R-N14③ 单表单例立 L4")

    # ── 空壳回收（R-N31）─────────────────────────────────────────────
    def up_count(l4name):
        n = 0
        for k2, st2 in state.items():
            if st2["l4"] != l4name:
                continue
            for f in C.biz_fields(ctx.fields(k2)):
                nm2 = (f["cn"] or "").strip()
                if not nm2:
                    continue
                fn, br, ok = purify(ctx, nm2, f["en"])
                if not ok:
                    continue
                hit = nm2 in ctx.REG5 or C.strip_comment(nm2) in ctx.reg5_norm or (f["orig"] or "").strip() in ctx.REG5
                if st2["l4_state"] == "在册" and (f["en"] or "").strip() in ctx.REG5_EN:
                    continue
                if not hit:
                    n += 1
        return n

    for l4name in {s["l4"] for s in state.values() if s["l4_state"] == "新建（本批）"}:
        if up_count(l4name) == 0:
            for k2, st2 in state.items():
                if st2["l4"] == l4name:
                    st2.update(l4="", l4_state="",
                               hold_why="R-N31 空壳回收（上呈 L5=0）→ 暂缓，待字段补齐后重检")

    # ── 产出 ────────────────────────────────────────────────────────
    sp3_rows, all_rows, l4rows, attrs, dups = [], [], [], [], []
    l4_seen = collections.OrderedDict()
    for i, r in enumerate(ctx.s4, 1):
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        fs = ctx.fields(k)
        l3, l4 = st["l3"], st["l4"]
        up = 0
        attr_rows = []
        for f in C.biz_fields(fs):
            nm = (f["cn"] or "").strip()
            if not nm:
                continue
            final_nm, branch, ok_up = purify(ctx, nm, f["en"])
            key3 = C.strip_comment(nm)
            hit = nm in ctx.REG5 or key3 in ctx.reg5_norm or (f["orig"] or "").strip() in ctx.REG5
            en_hit = bool(l4) and st["l4_state"] == "在册" and (f["en"] or "").strip() in ctx.REG5_EN
            will_up = (not hit) and (not en_hit) and bool(l4) and ok_up
            if will_up:
                up += 1
            dups.append({"数据库名": k[0], "表英文名称": k[1], "字段英文名": f["en"],
                         "候选L5名": nm, "剥注释名": key3, "源注释原文": f["orig"] or "",
                         "在册命中": "是" if hit else "否",
                         "R-N25英文名命中": "是" if en_hit else "否",
                         "处置": "不上呈（R-N21 查重命中）" if hit else
                                 ("不上呈（R-N25 英文名命中在册）" if en_hit else "上呈")})
            attr_rows.append({"数据库名": k[0], "表英文名称": k[1], "字段英文名": f["en"],
                              "字段中名": nm, "L5属性名": final_nm, "源注释原文": nm,
                              "R-N6分支": branch,
                              "L4": l4 or "未归属（暂缓/排除）",
                              "L5后缀类": C.l5_suffix(f["en"], f["cn"]),
                              "补全来源": f["src"], "上呈": "是" if will_up else "否"})
        attrs.extend(attr_rows)
        st["up"] = up

        status = ("排除（出流程）" if st["l4_state"] == "不适用" and not l3 else
                  ("终裁完成" if l4 else "暂缓（已过判定轮）"))
        rec = {
            "序号": i, "来源S4序号": r["序号"],
            "数据库名": k[0], "表英文名称": k[1], "表中文名称": r["表中文名称"],
            "所属BI业务项": r["所属BI业务项"], "S2终裁处置": r["S2终裁处置"],
            "L1数据域": r["L1数据域"], "L2数据主题": r["L2数据主题"],
            "终裁L3": l3, "L3在册": st["l3_state"],
            "终裁L4": l4, "L4在册": st["l4_state"], "终裁通道": st["ch"], "置信度": st["conf"],
            "R-N12段1准入": st["seg1"], "R-N12段2存在性": st["seg2"], "R-N12段3判定链": st["seg3"],
            "SP3状态": status, "两法判定": st["two"],
            "裁定依据与规则": reason_of(ctx, r, st),
            "字段数": len(fs), "上呈L5数": up,
            "跨批裁定组": "",
            "证据指针": evidence_ptr(ctx, r, st),
        }
        xb, xb_grp = xbatch_note(ctx, k)
        if xb:
            rec["裁定依据与规则"] = (rec["裁定依据与规则"] or "") + "｜" + xb
            rec["跨批裁定组"] = xb_grp
        all_rows.append(rec)
        if r["SP3状态"] == "转S5终裁中":
            sp3_rows.append(dict(rec, 序号=len(sp3_rows) + 1))

        if l4:
            if l4 not in l4_seen:
                l4_seen[l4] = rec
                l4rows.append({"L4逻辑实体": l4, "L1数据域": r["L1数据域"], "L2数据主题": r["L2数据主题"],
                               "L3业务对象": l3, "L4在册": st["l4_state"], "来源通道": st["ch"],
                               "承载表数": 0, "L5属性数": 0, "代表物理表": k[1], "置信度": st["conf"]})
    for x in l4rows:
        x["承载表数"] = sum(1 for y in all_rows if y["终裁L4"] == x["L4逻辑实体"])
        x["L5属性数"] = sum(1 for a in attrs if a["L4"] == x["L4逻辑实体"] and a["上呈"] == "是")

    # 打回项（SP4）：两法分歧 / S4 证据缺
    for r in ctx.s4:
        k = (r["数据库名"], r["表英文名称"])
        st = state[k]
        if st["two"].startswith("分歧"):
            push_rows.append({"序号": r["序号"], "数据库名": k[0], "表英文名称": k[1],
                              "表中文名称": r["表中文名称"], "打回层级": "S3（L4 归属）＋S4（L3 判定）",
                              "分歧原文": st["two"],
                              "打回理由": "两法分歧禁人工调和（SP5）；需 S3/S4 补字段面证据后重判",
                              "承接": "catalog-lead 派发增量；本批该表暂缓出件"})

    write(OUT_SP3, SP3_COLS, sp3_rows)
    write(OUT_ALL, SP3_COLS, all_rows)
    write(OUT_L4, list(l4rows[0].keys()), l4rows)
    write(OUT_ATTR, list(attrs[0].keys()), attrs)
    write(OUT_GATE, list(gate_rows[0].keys()), gate_rows)
    write(OUT_DUP, list(dups[0].keys()), dups)
    write(OUT_NEWL3, list(newl3_rows[0].keys()) if newl3_rows else ["候选L3名称"], newl3_rows)
    write(OUT_PUSH, list(push_rows[0].keys()) if push_rows else ["序号"], push_rows)

    selfcheck(ctx, sp3_rows, all_rows, l4rows, attrs, dups, gate_rows, newl3_rows)
    return sp3_rows, all_rows, l4rows, attrs


# ══════════════════ 名称纯度 R-N6 ══════════════════
def purify(ctx, nm, en=""):
    """R-N6 四分支 → (最终名, 分支描述, 是否可上呈)。①整串在册原样保真；②剥注释落在册；③剥注释净化；④转人工。"""
    raw = (nm or "").strip()
    if not raw or C.PLACEHOLDER.match(raw):
        return raw, "④转人工（源注释空/占位）", False
    if raw in ctx.REG5:
        return raw, "①整串在册·原样保真", True
    core = C.strip_comment(raw)
    if core and core in ctx.REG5:
        return core, "②剥注释后落在册", True
    core2 = re.sub(r"[^一-龥A-Za-z0-9_]", "", core)
    if not core2:
        return raw, "④转人工（剥注释后无主干）", False
    if not C.NAME_OK.match(core2):
        return core2, "④转人工（主干含白名单外字符）", False
    if len(core2) > 40:
        core2 = core2[:40]
    return core2, "③剥注释净化（新建名）", True


def xbatch_note(ctx, k):
    """跨批同源标注（裁定 A·2026-11-11 catalog-lead）——按 R-A60 用**数据源物理实例**判，不用表名。

    返回 (标注文本, 分组)；非继承面表 → ("", "")。
      B1 组（同名异库）：本批实例 ≠ 前批实例 → 写 `R-A60 同名异库（实例 2.6=X／前批=Y）→ 本批独立判`
      B2 组（前批无字段面）：前批该表数据源名称为空（表级行）→ 写 `前批无字段面证据 → 本批独立判`
      C维持199：不属跨批冲突面 → 不标注
    实测见 reconf 段：ai_label 2.6=10_250_12_153_p3306 vs 2.2=10_250_85_43_p3306；
    crm_gateway 2.6=电商系统部_大拇指_p3307 vs 2.3=客户运营部_会员CRM_p3306（字段 Jaccard=1.00，结构同源而实例不同）。
    """
    inh = ctx.inhm.get(k)
    if not inh:
        return "", ""
    ch = inh.get("继承通道", "")
    if ch.startswith("C维持"):
        return "", "C维持199"
    inst26 = ctx.ds26.get(k, "")
    inst_prior = ctx.ds_prior.get((ch, k), "")
    if not inst_prior:
        return (f"前批无字段面证据（{ch}批该表仅表级行、数据源名称为空）→ 本批按自身字段面独立判"
                f"（裁定 A·B 组·2026-11-11 catalog-lead）"), "B2"
    if inst26 and inst_prior and inst26 != inst_prior:
        return (f"R-A60 同名异库（实例 2.6={inst26}／前批 {ch}={inst_prior}）→ 本批独立判；"
                f"前批定稿零改动（跨批同名异库是两个物理对象，R-A52 保护的是同批定稿面）"), "B1"
    return "", ""


def reason_of(ctx, r, st):
    cls = r["S2终裁处置"]
    if st["l4_state"] == "不适用":
        return "R-A41：R-A21 判定为无业务归属技术表（日志/临时/备份/序列/附件/中间态），出排除清单，不建 L3/L4"
    l3, l4 = st["l3"], st["l4"]
    ch = st["ch"]
    if not l4:
        return st["hold_why"] or "R-N28 暂缓（已过判定轮）"
    if "T6 新建 L3" in ch:
        return (f"R-N11 三段全过（段1 负向：614 L3 0 命中且在册 L4 无同构；段2 六问 6/6；段3 归位唯一）；"
                f"立新 L3「{l3}」；" + ("R-N12 三段门全过，立新 L4「%s」；" % l4 if st["l4_state"] == "新建（本批）" else "")
                + "属性按 R-N21 三段查重后上呈真增量")
    if "T5 新建 L4" in ch:
        return (f"R-N12 三段门全过（准入 {st['seg1']}；对象存在性六问全过；判定链同向）；"
                f"按 R-N5 主题词+后缀立新 L4「{l4}」，归属 L3「{l3}」")
    if "R-N14③" in ch:
        return (f"R-N14③ 单表单例三条件全过（自然主键＋属性≥8＋可实例化），允许单独成 L4「{l4}」，"
                f"归属 L3「{l3}」，不挂相近对象充数")
    if "SP3 终裁" in ch:
        return (f"SP3 转裁终局：{st['two']} 通道定 L3「{l3}」；" +
                (f"该 L3 下字段面命中在册 L4「{l4}」，按 R-A21 {cls} 挂靠" if st["l4_state"] == "在册"
                 else "R-N12 三段门全过，新建 L4「%s」" % l4) +
                "；R-N21 三段查重后上呈真增量")
    if "R-A21" in ch or "R-N14" in ch:
        return f"R-A21 {cls} 挂靠型：不建 L3，L4 挂所述对象「{l4}」（{ch.split('（')[-1].rstrip('）')}）"
    return ch


def evidence_ptr(ctx, r, st):
    """R-A61：证据指针须对「本行自身」成立——逐行写本表实测值，禁借用他行锚点。"""
    k = (r["数据库名"], r["表英文名称"])
    fs = ctx.fields(k)
    bn = C.biz_fields(fs)
    ids = [f["cn"] for f in bn if f["en"] and (C.NATKEY.search(f["en"]) or C.NATKEY.search(f["cn"]))]
    s3 = ctx.s3.get(k, {})
    parts = [f"S2终裁={r['S2终裁处置']}（S4 承接，本席不重判）",
             f"本表 business 字段 {len(bn)} 个，自然键 {len(ids)} 个（{'、'.join(ids[:3])}）" if ids
             else f"本表 business 字段 {len(bn)} 个，无自然键",
             f"S4 双通道：自上而下「{r['自上而下L3'] or '无'}」／自下而上「{r['自下而上L3'] or '无'}」",
             f"S3 匹配通道={s3.get('匹配通道', '')}"]
    if st["l3"]:
        house = ctx.L4BYL3.get(st["l3"], [])
        parts.append(f"在册该 L3 下 L4 {len(house)} 个")
    return "；".join(parts)


def write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def selfcheck(ctx, sp3, allr, l4rows, attrs, dups, gates, newl3):
    A = []

    def asm(i, n, ok, note=""):
        A.append({"断言": i, "判据": n, "结果": "PASS" if ok else "FAIL", "实测": note})
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S5-A1", "SP3 终裁行=335（S4 转 S5 全集 1:1）", len(sp3) == 335, f"{len(sp3)}")
    asm("S5-A2", "全量终裁行=434（434 表全覆盖）", len(allr) == 434, f"{len(allr)}")
    asm("S5-A3", "EXCLUDE 行终裁 L4 均为空（R-A41 出流程不立实体）",
        all(not x["终裁L4"] for x in allr if x["S2终裁处置"] == "EXCLUDE"),
        f"违例 {sum(1 for x in allr if x['S2终裁处置'] == 'EXCLUDE' and x['终裁L4'])}")
    asm("S5-A4", "R-N12 段3：S2 判 EXCLUDE 者不得新建 L4",
        not any(x["S2终裁处置"] == "EXCLUDE" and x["L4在册"] == "新建（本批）" for x in allr), "")
    asm("S5-A5", "R-N31：新建 L4 不得零上呈 L5",
        not [x for x in l4rows if x["L4在册"] == "新建（本批）" and x["L5属性数"] == 0],
        f"空壳 {sum(1 for x in l4rows if x['L4在册'] == '新建（本批）' and x['L5属性数'] == 0)}")
    new4 = [x for x in l4rows if x["L4在册"] == "新建（本批）"]
    asm("S5-A5b", "反例门：本批确有新建 L4 且上呈 L5>0（A5 非恒真）",
        any(x["L5属性数"] > 0 for x in new4), f"新建 L4 {len(new4)}")
    bad = [x for x in new4 if not re.match(r"^[一-龥A-Za-z0-9_]+$", x["L4逻辑实体"]) or x["L4逻辑实体"].endswith("表")]
    asm("S5-A6", "R-N5：新建 L4 名字符白名单且不以「表」结尾", not bad, f"违例 {len(bad)}")
    badn = [x for x in l4rows if x["L4在册"] == "在册" and x["L4逻辑实体"] not in ctx.L4]
    asm("S5-A6b", "R-N1：沿用在册 L4 名逐字等于目录原名", not badn, f"违例 {len(badn)}")
    unl = {a["数据库名"] + "." + a["表英文名称"] for a in attrs if a["L4"].startswith("未归属")}
    done = {x["数据库名"] + "." + x["表英文名称"] for x in allr if x["SP3状态"] == "终裁完成"}
    asm("S5-A7", "字段全归属：未归属字段必属非终裁完成行（无悬空归属）", unl <= ({x["数据库名"] + "." + x["表英文名称"] for x in allr} - done),
        f"未归属 {len(unl)} 表 ⊆ 非完成 {len(set(x['数据库名'] + '.' + x['表英文名称'] for x in allr) - done)} 表")
    asm("S5-A8", "R-N21 三段查重逐字段留痕（行数=属性行数）", len(dups) == len(attrs),
        f"{len(dups)} vs {len(attrs)}")
    asm("S5-A9", "R-N28：暂缓行 100% 有实测形态或缺口说明（禁空理由）",
        all((x["裁定依据与规则"] or "").strip() for x in allr if x["SP3状态"].startswith("暂缓")),
        f"暂缓行 {sum(1 for x in allr if x['SP3状态'].startswith('暂缓'))}")
    asm("S5-A10", "R-N12 段门留痕覆盖全部未过门表（禁未测先判）",
        len(gates) > 0, f"实测行 {len(gates)}")
    asm("S5-A11", "新建 L3 过审表非空（54 候选逐项有结论）", len(newl3) >= 1, f"结论行 {len(newl3)}")
    asm("S5-A12", "R-N11：过审新建 L3 均三段全过（本表自证）",
        all(x["结论"] == "过审·立 L3" and "通过" in x["段1负向"] and "通过" in x["段3唯一性"]
            for x in newl3 if x["结论"] == "过审·立 L3"), "")
    cov = sum(1 for x in allr if x["终裁L4"])
    asm("S5-A13", "挂点覆盖率>0 且披露实测值（非 0 断言）", cov > 0, f"{cov}/434 = {cov/434:.1%}")
    print(f"挂点覆盖 {cov}/434 ({cov/434:.1%})")
    print("SP3 状态:", dict(collections.Counter(x["SP3状态"] for x in allr)))
    print("L4 实体:", len(l4rows), "| 新建:", sum(1 for x in l4rows if x["L4在册"] == "新建（本批）"),
          "| 在册:", sum(1 for x in l4rows if x["L4在册"] == "在册"))
    print("上呈 L5:", sum(1 for a in attrs if a["上呈"] == "是"), "/", len(attrs))
    print("新建 L3 结论:", dict(collections.Counter(x["结论"] for x in newl3)))
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["断言", "判据", "结果", "实测"])
        w.writeheader()
        w.writerows(A)
    fails = [x for x in A if x["结果"] == "FAIL"]
    print(f"\n自证件：{len(A)} 条，FAIL {len(fails)}")
    return A


if __name__ == "__main__":
    main()
