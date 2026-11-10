#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S5 逻辑模型终裁（375 表 · L4 归并＋属性归属）— MUL-286

规则版本：K16@3aa89ca（修复轮 2026-11-10 实查规则正本 HEAD）｜
R-N1/R-N3/R-N5/R-N11/R-N12/R-N14/R-N21/R-N22/R-N23/R-N25/R-N28/R-N31/R-A40/R-A41/R-A45/R-A50
SP 锚：@3ab0dfe（SP2 T5 人工率≤1‰、SP3 转 S5 终裁、SP5 两法互证）

修复轮（QC FAIL@d1551c5 · 必改 I1/I2/I3 配套）：
  I2 Pass2 宿主资格：新建 L4 作宿主须「业务字段交集 ≥3 且 含非骨架判别性字段」（公共字段交集
     ——备注/描述/删除标识/时间序列/租户/组织维度编码类——不构成同实体证据，is_public_field）；
     T1/T2 挂靠型不进新建宿主池（R-N12 段3：落表即成 L4新增 行、与 S2=T1/T2 矛盾）。
  I3 R-N14 形态实测：未过门表逐行实测三类形态（字典/关系型/单表单例）三条件，实测值落
     S5_R-N12三段门实测.csv 新增三列＋C0 暂缓通道文本双处留痕；豁免不成立即不立 L4。
  I1 配套 R-N25：复用在册 L4 的行组另加英文名集合比对（REG5_EN），命中即不上呈（重复申报）。

两遍制（关键设计）：
  Pass 1 — 立实体：逐簇（同 L3＋同主从根）判定「沿用在册 L4」或「新建 L4」；
           新建须过 R-N12 三段门（准入三选一／对象存在性六问／判定链一致）。
  Pass 2 — 挂靠：Pass 1 未定挂点的表（T1/T2 挂靠型、以及 NORMAL 中未过三段门者），
           按 R-A21「L4 挂所述对象」/ R-N14「回落 T2 挂靠」，挂到**同一 L3 下**
           语义最近的 L4（含本批新建实体，新建宿主受上述 I2 门槛约束）。逐级降档：
             ① 字段面重合（本表业务字段 vs 该 L4 属性词表，≥2 项）
             ② 名称语义（本表中文名/BI 项 vs L4 名）
             ③ 对象级默认（该 L3 下在册属性量最大的 L4）——标「对象级默认」，S5 复核项
           三档皆无可挂 → 暂缓（R-N28，须已实测，不得未测先判）。

两模板口径：
  L3 变更申请：仅收「614 不覆盖的新建 L3」。本批 375 表全部落在 614 在册 72 个财务管理 L3
              内 → 0 行，须逐表给「不需新建」证据（死线铁律：0 行须给不可上卷证据）。
  L4L5 变更申请：L4新增行＝每 (实体, 物理表) 一对一行（硬门：纯表名一表一行＋原因≥20字；
              同名跨库同形表按 (实体,表名) 一行归并、双库列入原因——QC I6）；
              L5新增行＝新建 L4 的全部业务字段，减去 R-N21 查重命中项；
              沿用在册 L4 按 R-N25 只上呈真增量（S8 承接）。
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import _2_5_l3route as R

AUD = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(os.path.dirname(AUD), "产物")
P_S2 = os.path.join(PROD, "S2_表画像.csv")
P_S3 = os.path.join(PROD, "S3_L4归属候选.csv")
P_S4 = os.path.join(PROD, "S4_L3判定.csv")

OUT = os.path.join(PROD, "S5_SP3终裁结果.csv")
OUT_L4 = os.path.join(PROD, "S5_L4归并表.csv")
OUT_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
OUT_DUP = os.path.join(AUD, "S5_R-N21上呈查重.csv")
OUT_GATE = os.path.join(AUD, "S5_R-N12三段门实测.csv")
OUT_AUD = os.path.join(AUD, "S5_自证件_快速版.csv")

COLS = ["序号", "来源S3序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项",
        "S2终裁处置", "L1数据域", "L2数据主题",
        "终裁L3", "L3在册", "终裁L4", "L4在册", "终裁通道", "置信度",
        "R-N12段1准入", "R-N12段2存在性", "R-N12段3判定链",
        "SP3状态", "两法判定", "裁定依据与规则", "字段数", "上呈L5数", "证据指针"]

SUFFIX_RULES = [
    (r"(?i)(AMOUNT|AMT|_JE$|BALANCE|PRICE|COST|INCOME|FEE|MONEY)", "金额"),
    (r"(?i)(^ID$|_ID$|^UUID$)", "编号"),
    (r"(?i)(_NO$|_CODE$|^CODE$|_SN$)", "代码"),
    (r"(?i)(_NAME$|^NAME$)", "名称"),
    (r"(?i)(_TIME$|_DATE$|_DT$|TIME$|DATE$)", "日期"),
    (r"(?i)(QTY|QUANTITY|_NUM$|COUNT)", "数量"),
    (r"(?i)(RATE|RATIO|PERCENT)", "率"),
    (r"(?i)(FLAG|IS_|_YN$|STATUS)", "标志"),
    (r"(?i)(SORT|SEQ)", "顺序"),
    (r"(?i)(REMARK|DESC|CONTENT|MEMO|NOTE|ADDR|URL)", "内容"),
]
CN_SUFFIX = [("编号", r"(编号|ID|号)"), ("代码", r"(代码|编码|代号)"), ("名称", r"名称"),
             ("金额", r"(金额|额|余额|合计)"), ("日期", r"(日期|时间)"), ("数量", r"(数量|个数)"),
             ("率", r"(率|比例|比率)"), ("标志", r"(标志|标识|是否)"), ("顺序", r"(顺序|序号|排序)"),
             ("内容", r"(备注|说明|描述|内容|地址|链接)")]

def _gloss(tbl):
    """表名逐词释义（共享实现见 _2_5_common.EN_GLOSS／C.gloss；未登录词剔除）。"""
    return C.gloss(tbl)


def l5_suffix(en, cn):
    for pat, suf in SUFFIX_RULES:
        if re.search(pat, en or ""):
            return suf
    for suf, pat in CN_SUFFIX:
        if re.search(pat, cn or ""):
            return suf
    return "内容"


def l4_name(cn, cls, tbl=""):
    """L4 名＝主题词+后缀（R-N5/规范10）；不以「表」结尾；字符集 ^[一-龥A-Za-z0-9_]+$。"""
    base = re.sub(r"[（(].*?[)）]", "", str(cn or "")).strip()
    # 「无中文主题词」判定：剔除通用的「表/信息/数据」后仍无汉字 → 视为未翻译（如 xxx_1表）
    if not re.search(r"[一-龥]", re.sub(r"(信息表|数据表|主表|表|信息|数据)", "", base)):
        # 上游中文名为英文原文：按表名逐词释义；未登录词剔除，不再回填英文残串
        base = _gloss(tbl) or "业务对象"
        base = re.sub(r"[^一-龥A-Za-z0-9_]", "", base)
        base = re.sub(r"(信息表|数据表|主表|表)$", "", base).strip() or "业务对象"
        if base.endswith(("信息", "明细", "汇总", "配置", "记录", "单据", "清单", "档案")):
            return base
        return base[:24] + "信息"
    base = re.sub(r"[^一-龥A-Za-z0-9_]", "", base)
    base = re.sub(r"(_\d+)+$", "", base)          # 去表名数字残尾（_1/_2）
    base = re.sub(r"[A-Za-z_]{8,}$", "", base)     # 去长英文残渣
    base = re.sub(r"^(bip|fmdm|sys|tbl|ods|bi|sb|ivat|ovat)(?=[一-龥])", "", base)
    base = re.sub(r"(信息表|数据表|主表|表)$", "", base).strip() or "业务对象"
    base = base[:28]
    if base.endswith(("信息", "明细", "汇总", "配置", "记录", "单据", "清单", "档案")):
        return base
    return base + "信息"


NAME_OK = re.compile(r"^[一-龥A-Za-z0-9_（）()／/\-\.,、%]+$")


def strip_comment(cn):
    """R-N6② 剥注释：去括注、去冒号后枚举。仅用于比对/净化产出，不用于比对在册别名。"""
    s = re.sub(r"[（(].*?[)）]", "", str(cn or ""))
    s = re.split(r"[：:]", s)[0]
    s = re.split(r"[，,]", s)[0]
    return s.strip()


PLACEHOLDER = re.compile(r"^[~\-—\s]*$")


def derive_from_en(en):
    """源注释为空/占位符（~、-、空格）时，按英文字段名逐词释义（可溯，非臆造）。"""
    tbl = str(en or "")
    parts = re.split(r"[_\d]+", tbl.lower())
    out = []
    for w in parts:
        if not w:
            continue
        if w in C.EN_GLOSS:
            out.append(EN_GLOSS[w])
        elif len(w) <= 3:
            out.append(w.upper())
    if out:
        return "".join(out)
    return re.sub(r"[^A-Za-z0-9_]", "", tbl) or ""


def purify_name(nm, reg5, l5_norm, en=""):
    """R-N6 四分支（名称纯度）：→ (最终名, 分支号, 是否上呈)。

    ① 整串 ∈ 在册 → 原样保真、零改写（豁免，上呈与否由 R-N21 决定）
    ② 整串 ∉ 在册 ∧ 剥注释后 ∈ 在册 → 填剥后名（向在册收敛）
    ③ 剥注释后 ∉ 在册 → 剥注释净化后填入
    ④ 剥不出非空主干 / 主干仍含白名单外字符 → 转人工（禁猜），不上呈
    """
    raw = (nm or "").strip()
    # 源注释为占位符（~ / - / 空）→ 按英文字段名释义，避免产出无意义名（实测 528 行）
    if PLACEHOLDER.match(raw) or not raw:
        raw = derive_from_en(en)
        if not raw:
            return (nm or ""), "④转人工（源注释占位且英文名无语义词）", False
    if raw in reg5:
        return raw, "①整串在册·原样保真", True
    core = strip_comment(raw)
    if core and core in reg5:
        return core, "②剥注释后落在册", True
    core2 = re.sub(r"[^一-龥A-Za-z0-9_]", "", core)
    if not core2:
        return raw, "④转人工（剥注释后无主干）", False
    if not NAME_OK.match(core2):
        return core2, "④转人工（主干含白名单外字符）", False
    if len(core2) > 40:
        core2 = core2[:40]
    return core2, "③剥注释净化（新建名）", True


def _r_n1_match(name, reg_names):
    """R-N1 旧名优先：候选名与在册名逐字相等、或剥后缀后相等 → 返回在册名。"""
    if not name:
        return ""
    if name in reg_names:
        return name
    core = re.sub(r"(信息|明细|汇总|配置|记录|单据|清单|档案|表)$", "", name)
    if not core:
        return ""
    for x in reg_names:
        if re.sub(r"(信息|明细|汇总|配置|记录|单据|清单|档案|表)$", "", x) == core:
            return x
    return ""


def build_register_names():
    import openpyxl
    l4, l5, l5_en = set(), set(), set()
    wb = openpyxl.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[1]:
            l4.add(str(r[1]).strip())
        if r[3]:
            l5.add(str(r[3]).strip())
        if r[8]:
            l5.add(str(r[8]).strip())
            l5_en.add(str(r[8]).strip())
    wb.close()
    return l4, l5, l5_en


def build_l4_vocab():
    """L3 → {L4: 属性名集}（挂靠宿主的字段面证据面）＋属性名全局 df。"""
    import openpyxl
    vocab = collections.defaultdict(lambda: collections.defaultdict(set))
    wb = openpyxl.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        path, l4, l5 = r[0], r[1], r[3]
        if not l4 or not l5:
            continue
        p = [x for x in str(path or "").split("/") if x]
        if not p:
            continue
        vocab[p[-1]][str(l4).strip()].add(str(l5).strip())
    wb.close()
    df = collections.Counter()
    for m in vocab.values():
        seen = set()
        for v in m.values():
            seen |= v
        for f in seen:
            df[f] += 1
    return {k: dict(v) for k, v in vocab.items()}, df


def _sixq(seg2):
    return re.findall(r"=(是|否)", seg2 or "")


def rn14_form(fields, tbl, bi, seg2_pass, seg3_ok):
    """R-N14 三类形态实测（MUL-286 QC I3 配套）→ (形态, 三条件实测文本, 豁免是否成立)。

    字典类→挂上级（不建 L4）；关系型配置→R-A7 允许保留 L4（零度量＋双外键＋审计＋BI「对应/关系/映射」）；
    单表单例→允许单独成 L4（自然主键＋属性≥8＋可实例化，且须过段2 六问＋段3 链一致，R-N14/R-N23）。
    豁免不成立时实测值仍落表留痕——禁未实测就写「暂缓」当处置（ADJ-96）。
    """
    biz = C.biz_fields(fields)
    n = len(biz)
    en_l = [(f["en"] or "") for f in biz]
    fk = [e for e in en_l if re.search(r"(?i)(_ID$|_NO$|_CODE$)", e)]
    meas = [e for e in en_l if re.search(r"(?i)(AMOUNT|AMT|QTY|RATE|PRICE|BALANCE)", e)]
    has_code = any(re.search(r"(?i)(^CODE$|_CODE$|编码)", e) for e in en_l)
    has_name = any(re.search(r"(?i)(^NAME$|_NAME$|名称)", e) for e in en_l)
    has_sort = any(re.search(r"(?i)(^SORT|_SORT|^ORDER|_ORDER|排序|序号)", e) for e in en_l)
    trio = sum([has_code, has_name, has_sort])
    audit_n = len(fields) - len(biz)
    is_dict = (trio == 3 and not meas and not fk)
    bi_form = bool(re.search(r"(对应|关系|映射)", str(bi or "")))
    is_rel = (not meas) and len(fk) >= 2 and audit_n >= 2 and bi_form
    has_id = any(re.match(r"(?i)^(ID|.*_ID|.*_NO|.*_CODE)$", e) for e in en_l)
    natkey = any(re.search(r"(?i)(_NO$|_CODE$)", e) for e in en_l)
    inst = has_id and n >= 2
    if is_dict:
        return ("字典类",
                f"三件套(code/name/sort)={trio}/3｜零度量={not bool(meas)}｜业务主体键={len(fk)}→挂上级，不建 L4（R-N14①）",
                False)
    if is_rel:
        return ("关系型配置",
                f"零度量={not bool(meas)}｜双外键={len(fk)}｜审计字段={audit_n}｜BI「对应/关系/映射」形态={bi_form}"
                f"→R-A7 允许保留 L4（R-N14②）",
                True)
    if 8 <= n <= 40 or (n > 40 and natkey):
        ok = natkey and n >= 8 and inst and seg2_pass and seg3_ok
        return ("单表单例",
                f"自然主键(非仅代理id)={natkey}｜属性≥8={n >= 8}（实测 {n}）｜可实例化={inst}｜"
                f"段2六问{'全过' if seg2_pass else '未全过'}｜段3一致={seg3_ok}"
                f"→{'允许单独成 L4（R-N14③）' if ok else '豁免不成立，不立 L4（R-N14③/R-N23）'}",
                ok)
    return ("不适用",
            f"属性 {n}（非 8–40 单例带自然键形态｜字典三件套 {trio}/3｜关系型零度量={not bool(meas)}·双外键={len(fk)}）"
            f"→无 R-N14 豁免形态，不立 L4",
            False)


def gate_rn12(fields, tbl, cls, s2_nonbiz, n_tab):
    """R-N12 三段门实测 → (段1, 段2, 段3, 是否过门)"""
    biz = C.biz_fields(fields)
    n = len(biz)
    # 段1 准入三选一
    seg1_ok = []
    if n_tab >= 2:
        seg1_ok.append(f"①物理表≥2（簇内 {n_tab} 表）")
    if n >= 8:
        seg1_ok.append("②L5属性≥8")
    fk = [f for f in biz if re.search(r"(?i)(_ID$|_NO$|_CODE$)", f["en"] or "")]
    meas = [f for f in biz if re.search(r"(?i)(AMOUNT|AMT|QTY|RATE|PRICE|BALANCE)", f["en"] or "")]
    if len(fk) >= 2 and not meas:
        seg1_ok.append("③关系型(R-A7)")
    seg1 = "＋".join(seg1_ok) if seg1_ok else f"未过（L5属性={n}<8 且非关系型且簇内 1 表）"
    # 段2 对象存在性六问
    has_id = any(re.match(r"(?i)^(ID|.*_ID|.*_NO|.*_CODE)$", f["en"] or "") for f in biz)
    q = {"不可或缺": n >= 2, "唯一标识": has_id, "独立性": n >= 2,
         "可实例化": has_id and n >= 2,
         "生命周期": any(re.search(r"(?i)(TIME|DATE|STATUS|FLAG)", f["en"] or "") for f in biz),
         "属性族≥2": n >= 2}
    seg2 = f"通过 {sum(q.values())}/6（" + "；".join(f"{k}={'是' if v else '否'}" for k, v in q.items()) + "）"
    tech = re.search(r"(?i)(_log$|_tmp|temp_|pool|queue|异步|排队|日志|临时)", tbl) is not None
    if tech:
        seg2 += "；技术中间态→不得立 L4"
    # 段3 判定链一致
    if s2_nonbiz == "是":
        seg3, ok3 = "违例：S2 判非业务表，不得立 L4（R-N12 段3）", False
    elif cls in {"T1", "T2"}:
        seg3, ok3 = f"S2 终裁 {cls}（挂靠型），不独立立实体（R-A21）", False
    else:
        seg3, ok3 = "一致：S2 判 NORMAL，S3/S5 同向", True
    passed = bool(seg1_ok) and all(q.values()) and ok3 and not tech
    return seg1, seg2, seg3, passed


def main():
    s2 = {(r["数据库名"], r["表英文名称"]): r for r in csv.DictReader(open(P_S2, encoding="utf-8-sig"))}
    s3 = {(r["数据库名"], r["表英文名称"]): r for r in csv.DictReader(open(P_S3, encoding="utf-8-sig"))}
    s4 = {(r["数据库名"], r["表英文名称"]): r for r in csv.DictReader(open(P_S4, encoding="utf-8-sig"))}
    s1 = C.load_s1()
    REG4, REG5, REG5_EN = build_register_names()
    REG3_ALL = set(C.load_l3_register())
    VOCAB_L4, DF = build_l4_vocab()
    l5_norm = {strip_comment(x) for x in REG5}

    # ── 簇：同 L3 + 同主从根 ─────────────────────────────────────────
    detail = re.compile(r"(_dtl$|_detail|_ext$|_extend|明细$|扩展$)")
    clusters = collections.OrderedDict()
    def _l3_of(kk):
        """簇归属 L3：以 S4 自下而上（已解 L2 约束/S0 打回）为准，S3 的 hint 仅兜底。"""
        v = s4[kk]["自下而上L3"]
        if v:
            return v
        v = s4[kk]["L3判定"]
        if v and v != "（待 S5 终裁）":
            return v
        return s3[kk]["L3归属"]

    for key in s3:
        r3 = s3[key]
        root = detail.sub("", r3["表英文名称"].lower())
        clusters.setdefault((_l3_of(key), root), []).append(key)

    state = {}   # (库,表) → dict(l3, l4, l4_state, ch, conf, seg1, seg2, seg3, passed)

    CLUSTER_SIZE = {}
    for _m in clusters.values():
        for _k in _m:
            CLUSTER_SIZE[_k] = len(_m)

    # ── Pass 1：立实体 ──────────────────────────────────────────────
    for (l3, _root), members in clusters.items():
        n_tab = len(members)
        for kk in members:
            r2, r3 = s2[kk], s3[kk]
            fields, biz = s1[kk], C.biz_fields(s1[kk])
            cls, nonbiz = r2["终裁处置"], r2["是否非业务表"]
            seg1, seg2, seg3, passed = gate_rn12(fields, kk[1], cls, nonbiz, n_tab)
            seg2_pass = "通过 6/6" in seg2
            seg3_ok = passed or str(seg3).startswith("一致")
            conf = r3["Top1置信度"]
            cand = r3["L4候选Top1"]
            l3_eff = l3 or r4_l3(s4, kk)
            l3_note = ""
            if not l3_eff and kk[0] in C.S0_PUSHBACK:
                # S0 库级 L2 过粗（已登记打回）：按表名语义给阶段 L3，明确标「待 S0 复核」
                l3_eff, l3_why = R.cross_l2_probe(kk[1], r2["表中文名称"], "", biz,
                                                  r2["所属BI业务项"])
                l3_note = "〔待 S0 复核 L2：S0 判「应收管理」，语义指向 财务主数据〕"
            # R-N14 形态实测（未过门表逐行实测，豁免成立与否都落表留痕——ADJ-96 禁未测先判）
            form14, txt14, ok14 = ("不适用（三段门已过）", "", False) if passed else \
                rn14_form(fields, kk[1], r2["所属BI业务项"], seg2_pass, seg3_ok)
            st = {"l3": l3_eff, "l3_note": l3_note, "seg1": seg1, "seg2": seg2,
                  "seg3": seg3, "passed": passed, "conf": conf, "l4": "", "l4_state": "",
                  "ch": "", "path": "", "rn14": form14, "rn14_txt": txt14, "rn14_ok": ok14}
            if cls == "EXCLUDE":
                st.update(l4="", l4_state="不适用", ch="R-A41 EXCLUDE（技术表·出流程）", path="D")
            elif cand and conf in {"高", "中"}:
                st.update(l4=cand, l4_state="在册", path="A",
                          ch=f"T4 沿用在册 L4（{conf}置信·E1 属性证据）")
            elif passed:
                nm = l4_name(r2["表中文名称"], cls, kk[1])
                hit = _r_n1_match(nm, REG4)
                if hit:
                    st.update(l4=hit, l4_state="在册", path="A",
                              ch=f"T4 沿用在册 L4（R-N1 旧名优先：候选「{nm}」命中在册「{hit}」）")
                else:
                    st.update(l4=nm, l4_state="新建（本批）", path="B",
                              ch="T5 新建 L4（R-N12 三段门全过）")
            else:
                st.update(l4="", l4_state="", ch="", path="C")   # Pass 2 挂靠
            state[kk] = st

    # ── Pass 2：挂靠（含本批新建的 L4 作候选宿主） ──────────────────
    # 本批新建 L4 属性词表：以簇内各表业务字段并集构造（cn→en 影射随建，供判别性字段判定）
    new_vocab = collections.defaultdict(set)
    new_vocab_en = collections.defaultdict(dict)
    for kk, st in state.items():
        if st["l4_state"] == "新建（本批）":
            for f in C.biz_fields(s1[kk]):
                cn = f["cn"]
                if cn and len(cn) <= 30 and cn not in new_vocab_en[st["l4"]]:
                    new_vocab[st["l4"]].add(cn)
                    new_vocab_en[st["l4"]][cn] = f["en"] or ""

    def _host_ok_new(l4, inter, fset_en, n_biz, cov):
        """MUL-286 QC I2：新建 L4 作宿主须「业务字段交集 ≥3 且 含非骨架判别性字段」。
        交集成员落公共字段（备注/描述/删除标识/时间序列/租户/组织编码维度类）不构成同实体证据。
        QC B1 独立基础数据逐张重判：业务字段 ≥8 且 IDF 覆盖 <0.5 的新建宿主匹配（实证
        bip_bd_transtype 0.15／psnl_catg 0.18／dept_type 0.22 vs 真同簇 0.56/0.72/1.00）
        判「独立基础数据被宿主并集吸入」，不挂新建实体。→ (是否通过, 拒因, 判别字段)"""
        if len(inter) < 3:
            return False, "count", []
        # sorted：交集来自 set，禁止按哈希序进证据文本（幂等要求——两跑逐字节一致）
        disc = sorted(c for c in inter
                      if not C.is_public_field({"en": fset_en.get(c) or new_vocab_en[l4].get(c) or "", "cn": c}))
        if not disc:
            return False, "disc", []
        if n_biz >= 8 and cov < 0.5:
            return False, "cov", disc
        return True, "", disc

    for kk, st in state.items():
        if st["path"] != "C":
            continue
        r2 = s2[kk]
        cls = r2["终裁处置"]
        fields = s1[kk]
        fset = {f["cn"] for f in C.biz_fields(fields) if f["cn"] and len(f["cn"]) <= 30}
        fset_en = {f["cn"]: (f["en"] or "") for f in C.biz_fields(fields) if f["cn"] and len(f["cn"]) <= 30}
        l3 = st["l3"]
        # 候选宿主池＝该 L3 下在册 L4 ∪ 本批新建 L4（同 L3）
        # MUL-286 QC I2/I3：T1/T2 挂靠型不得挂入本批新建实体（R-N12 段3 判定链一致；
        # 落表即成 L4新增 行、与该表 S2=T1/T2 矛盾）——新建宿主仅对 S2=NORMAL 表开放。
        allow_new_host = cls not in {"T1", "T2"}
        pool = dict((x, set(v)) for x, v in (VOCAB_L4.get(l3) or {}).items())
        new_hosts = {}
        if allow_new_host:
            for nl, nv in new_vocab.items():
                owner = next((s["l3"] for k2, s in state.items()
                              if s["l4"] == nl and s["l4_state"] == "新建（本批）"), "")
                if owner == l3:
                    pool.setdefault(nl, set()).update(nv)
                    new_hosts[nl] = True
        # ① 字段面重合
        best, best_n, best_cov, best_note = "", 0, 0.0, ""
        wsum = sum(1.0 / (1.0 + DF.get(f, 0)) for f in fset) or 1.0
        n_biz = len(fset)
        for l4, v in pool.items():
            inter = fset & v
            if len(inter) < 2:
                continue
            cov = sum(1.0 / (1.0 + DF.get(f, 0)) for f in inter) / wsum
            if l4 in new_hosts:
                ok_gate, why, disc = _host_ok_new(l4, inter, fset_en, n_biz, cov)
                if not ok_gate:
                    if why == "cov" and cov > (st.get("indie_new_cov") or 0.0):
                        # QC B1 独立基础数据逐张重判：大表低覆盖（交集/字段面覆盖<0.5）非同实体证据，
                        # 不挂新建实体；且不得由 C3 对象级代表「充数」（R-N14 禁项①）→ 直接暂缓留证
                        st["indie_new"] = True
                        st["indie_new_cov"] = cov
                        st["indie_new_stats"] = (f"新建宿主「{l4}」字段面覆盖 {cov:.2f}<0.5"
                                                 f"（交集 {len(inter)}/业务字段 {n_biz}）")
                    continue
                note = f"；判别字段 {'、'.join(disc[:3])}"
            else:
                note = ""
            if (cov, len(inter)) > (best_cov, best_n):
                best, best_n, best_cov, best_note = l4, len(inter), cov, note
        if best:
            _st_owner = _l4_state_of(best, state)
            st.update(l4=best, l4_state=_st_owner, path="C1",
                      ch=f"R-A21 {cls} 挂靠（字段面宿主：重合 {best_n} 项·覆盖 {best_cov:.2f}{best_note}）")
            continue
        # ② 名称语义
        tgt = f"{r2['表中文名称']} {r2['所属BI业务项']}"
        nb, nsc = "", 0.0
        for l4 in pool:
            sc = _name_sim(tgt, l4)
            if sc > nsc:
                nb, nsc = l4, sc
        if nb and nsc >= 0.55:
            st.update(l4=nb, l4_state=_l4_state_of(nb, state), path="C2",
                      ch=f"R-A21 {cls} 挂靠（名称语义宿主：相似 {nsc:.2f}）")
            continue
        # ③ 对象级代表实体：取该 L3 下**名称与该 L3 最贴近**的在册 L4（即该 L3 的核心实体）。
        #     R-A21「T2 挂所属对象」＝挂到对象自身的代表实体，而不是随便挑属性最多的一个
        #     （本批实测：按属性量最大会把组织表挂到「唯品会账单明细」，已废弃该口径）。
        #     QC B1 逐张重判：被新建宿主以低覆盖拒入的独立基础数据不进 C3——对象级代表
        #     不是其所属对象，挂入即「充数」（R-N14 禁项①），直接暂缓留证。
        cands = list((VOCAB_L4.get(l3) or {}).keys())
        if cands and not st.get("indie_new"):
            rep = max(cands, key=lambda x: _name_sim(x, l3))
            if _name_sim(rep, l3) >= 0.34:
                st.update(l4=rep, l4_state=_l4_state_of(rep, state), path="C3",
                          ch=f"R-A21 {cls} 挂靠（对象级代表实体：与 L3「{l3}」名称贴近 "
                             f"{_name_sim(rep, l3):.2f}）")
                continue
        why_indie = (f"｜QC B1 独立基础数据逐张重判：{st['indie_new_stats']}，"
                     f"不挂新建实体亦不挂对象级代表（R-N14 禁项①禁充数）→ 暂缓留证"
                     if st.get("indie_new") else "")
        st.update(l4="", l4_state="未定", path="C0",
                  ch=(f"R-N28 暂缓（同 L3 下字段面/名称/代表实体三档均无可挂宿主，已实测）"
                      f"｜R-N14 {st['rn14']}：{st['rn14_txt']}{why_indie}" if st.get("rn14_txt") or why_indie else
                      "R-N28 暂缓（同 L3 下字段面/名称/代表实体三档均无可挂宿主，已实测）"))

    # ── 空壳回收（R-N31） ─────────────────────────────────────────
    def up_count(l4):
        n = 0
        for kk2, st2 in state.items():
            if st2["l4"] != l4:
                continue
            for f in C.biz_fields(s1[kk2]):
                nm = (f["cn"] or "").strip()
                if nm and not (nm in REG5 or strip_comment(nm) in l5_norm or (f["orig"] or "").strip() in REG5):
                    n += 1
        return n

    for l4 in {s["l4"] for s in state.values() if s["l4_state"] == "新建（本批）"}:
        if up_count(l4) == 0:
            for st in state.values():
                if st["l4"] == l4:
                    st.update(l4="", l4_state="未定", path="C0",
                              ch="R-N28 暂缓（R-N31 空壳回收：上呈 L5=0）")

    # ── 产出 ────────────────────────────────────────────────────────
    rows, l4rows, attrs, dups, gates = [], [], [], [], []
    l4_seen = collections.OrderedDict()
    _seen_keys = set()
    for kk, st in state.items():
        if kk in _seen_keys:
            continue
        _seen_keys.add(kk)
        r2, r3 = s2[kk], s3[kk]
        r4 = s4[kk]
        fields = s1[kk]
        l3, l4, l4_state = st["l3"], st["l4"], st["l4_state"]
        cls = r2["终裁处置"]
        two = r4["判定依据"].split("SP5 两法：")[-1] if "SP5 两法：" in r4["判定依据"] else "未判"
        up = 0
        for f in C.biz_fields(fields):
            nm = (f["cn"] or "").strip()
            if not nm:
                continue
            final_nm, branch, ok_up = purify_name(nm, REG5, l5_norm, f["en"])
            key3 = strip_comment(nm)
            # R-N21 三段查重：整串 / 剥注释 / 源注释整串 命中在册即不上呈
            hit = nm in REG5 or key3 in l5_norm or (f["orig"] or "").strip() in REG5
            # R-N25（MUL-286 QC I1）：复用在册 L4 的行组另加英文名集合比对，命中即不上呈（重复申报）
            en_hit = bool(l4) and l4_state == "在册" and (f["en"] or "").strip() in REG5_EN
            dups.append({"数据库名": kk[0], "表英文名称": kk[1], "字段英文名": f["en"],
                         "候选L5名": nm, "剥注释名": key3, "源注释原文": f["orig"],
                         "在册命中": "是" if hit else "否",
                         "R-N25英文名命中": "是" if en_hit else "否",
                         "处置": "不上呈（R-N21 查重命中）" if hit else
                                 ("不上呈（R-N25 英文名命中在册）" if en_hit else "上呈")})
            will_up = (not hit) and (not en_hit) and bool(l4) and ok_up
            if will_up:
                up += 1
            attrs.append({"数据库名": kk[0], "表英文名称": kk[1], "字段英文名": f["en"],
                          "字段中名": f["cn"], "L5属性名": final_nm,
                          "源注释原文": nm, "R-N6分支": branch,
                          # 无挂点的行（暂缓/排除）L4 标「未归属」并给原因，不留空（R-N12 字段全归属口径）
                          "L4": l4 or "未归属（暂缓/排除）",
                          "L5后缀类": l5_suffix(f["en"], f["cn"]),
                          "补全来源": f["src"], "上呈": "是" if will_up else "否"})
        gates.append({"数据库名": kk[0], "表英文名称": kk[1], "表中文名称": r2["表中文名称"],
                      "S2终裁处置": cls, "簇规模": CLUSTER_SIZE.get(kk, 1),
                      "段1准入三选一": st["seg1"], "段2对象存在性": st["seg2"],
                      "段3判定链": st["seg3"], "三段门": "过" if st["passed"] else "未过",
                      "R-N14形态": st.get("rn14", ""), "R-N14三条件实测": st.get("rn14_txt", ""),
                      "R-N14豁免": "是" if st.get("rn14_ok") else "否",
                      "业务字段数": len(C.biz_fields(fields))})
        rows.append({
            "序号": len(rows) + 1, "来源S3序号": r3["序号"],
            "数据库名": kk[0], "表英文名称": kk[1], "表中文名称": r2["表中文名称"],
            "所属BI业务项": r2["所属BI业务项"], "S2终裁处置": cls,
            "L1数据域": r3["建议L1"], "L2数据主题": r3["建议L2"],
            "终裁L3": l3 + (" " + st["l3_note"] if st.get("l3_note") else ""),
            "L3在册": ("在册（S0 待复核）" if st.get("l3_note")
                      else ("在册" if (l3 and l3 in REG3_ALL) else
                            ("未定（无 L3 落点）" if not l3 else "待核（614 不覆盖）"))),
            "终裁L4": l4, "L4在册": l4_state, "终裁通道": st["ch"], "置信度": st["conf"],
            "R-N12段1准入": st["seg1"], "R-N12段2存在性": st["seg2"],
            "R-N12段3判定链": st["seg3"],
            "SP3状态": ("排除（出流程）" if cls == "EXCLUDE" else
                        ("终裁完成" if l4 else "待S5复核")),
            "两法判定": two, "裁定依据与规则": _reason(st, cls),
            "字段数": len(fields), "上呈L5数": up,
            "证据指针": r3["证据指针"],
        })
        if l4 and l4 not in l4_seen:
            l4_seen[l4] = kk
            l4rows.append({"L4逻辑实体": l4, "L1数据域": r3["建议L1"], "L2数据主题": r3["建议L2"],
                           "L3业务对象": l3, "L4在册": l4_state, "来源通道": st["ch"],
                           "承载表数": 0, "L5属性数": 0, "代表物理表": kk[1], "置信度": st["conf"]})
    for x in l4rows:
        x["承载表数"] = sum(1 for r in rows if r["终裁L4"] == x["L4逻辑实体"])
        x["L5属性数"] = sum(1 for a in attrs if a["L4"] == x["L4逻辑实体"] and a["上呈"] == "是")

    _write(OUT, COLS, rows)
    _write(OUT_L4, list(l4rows[0].keys()), l4rows)
    _write(OUT_ATTR, list(attrs[0].keys()), attrs)
    _write(OUT_DUP, list(dups[0].keys()), dups)
    _write(OUT_GATE, list(gates[0].keys()), gates)
    selfcheck(rows, l4rows, attrs, dups, gates, REG4)
    return rows, l4rows, attrs


def _l4_state_of(l4, state):
    """该 L4 是本批新建实体还是在册实体：在 state 里找已立的新建实体名，否则按在册。"""
    for s in state.values():
        if s["l4"] == l4 and s["l4_state"] == "新建（本批）":
            return "新建（本批）"
    return "在册"


def r4_l3(s4, kk):
    v = s4[kk]["L3判定"]
    return "" if v == "（待 S5 终裁）" else v


def _name_sim(a, b):
    import difflib
    a = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(a or ""))
    b = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(b or ""))
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def _reason(st, cls):
    ch, l3, l4 = st["ch"], st["l3"], st["l4"]
    if cls == "EXCLUDE":
        return "R-A41：R-A21 技术表（无业务归属），出排除清单，不建 L3/L4"
    if ch.startswith("T4"):
        return f"R-N1 旧名优先：沿用在册 L4「{l4}」，不新建（L3「{l3}」在册）"
    if ch.startswith("T5"):
        return (f"R-N12 三段门全过（准入{st['seg1']}｜对象存在性六问全过｜判定链同向）；"
                f"按 R-N5 主题词+后缀命名立新 L4「{l4}」；属性按 R-N21 三段查重后上呈真增量，"
                f"R-N31 空壳检查通过（上呈 L5>0）")
    if ch.startswith("R-A21") or ch.startswith("R-N14"):
        return f"R-A21 {cls} 挂靠型：不建 L3，L4 挂所述对象「{l4}」（{ch.split('（')[-1].rstrip('）')}）"
    return "R-N28：三档降级均无可挂宿主（已实测字段面/名称/对象级），转 S8 暂缓清单"


def _write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def selfcheck(rows, l4rows, attrs, dups, gates, REG4):
    A = []

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S5-A1", "375 行全覆盖", len(rows) == 375, f"{len(rows)}")
    asm("S5-A2", "EXCLUDE 行终裁L4 为空（不立实体）",
        all(not r["终裁L4"] for r in rows if r["S2终裁处置"] == "EXCLUDE"), "")
    bad = [r for r in rows if r["S2终裁处置"] == "EXCLUDE" and r["L4在册"] == "新建（本批）"]
    asm("S5-A3", "R-N12段3：S2 判非业务表者不得新建 L4", not bad, f"违例 {len(bad)}")
    zero = [x for x in l4rows if x["L4在册"] == "新建（本批）" and x["L5属性数"] == 0]
    asm("S5-A4", "R-N31：新建 L4 不留零上呈 L5 的空壳", not zero, f"空壳 {len(zero)}")
    asm("S5-A4b", "反例门：存在新建 L4 且上呈 L5>0（A4 非恒真）",
        any(x["L4在册"] == "新建（本批）" and x["L5属性数"] > 0 for x in l4rows), "")
    new4 = [x for x in l4rows if x["L4在册"] == "新建（本批）"]
    bad2 = [x for x in new4 if not re.match(r"^[一-龥A-Za-z0-9_]+$", x["L4逻辑实体"])
            or x["L4逻辑实体"].endswith("表")]
    asm("S5-A5", "L4 命名 R-N5（新建面）：字符合法且不以「表」结尾", not bad2, f"违例 {len(bad2)}")
    bad_n = [x for x in l4rows if x["L4在册"] == "在册" and x["L4逻辑实体"] not in REG4]
    asm("S5-A5b", "R-N1：沿用在册 L4 名逐字等于目录原名", not bad_n, f"违例 {len(bad_n)}")
    # 字段全归属：每个业务字段都有 L4，或显式标「未归属（暂缓/排除）」并可在 S5 行上溯到暂缓原因
    unl = [a for a in attrs if a["L4"].startswith("未归属")]
    unl_tabs = {(a["数据库名"], a["表英文名称"]) for a in unl}
    nondone = {(r["数据库名"], r["表英文名称"]) for r in rows if r["SP3状态"] != "终裁完成"}
    asm("S5-A6", "字段全归属：未归属字段必属暂缓/排除行（无悬空归属）",
        len(attrs) > 0 and unl_tabs <= nondone,
        f"{len(attrs)} 行；未归属 {len(unl)} 行，涉及 {len(unl_tabs)} 表 ⊆ 暂缓/排除 {len(nondone)} 表")
    asm("S5-A7", "R-N21 三段查重逐字段留痕", len(dups) == len(attrs), f"{len(dups)} vs {len(attrs)}")
    bad3 = [x for x in l4rows if x["L4在册"] == "新建（本批）" and x["L5属性数"] == 0]
    asm("S5-A8", "新建 L4 均有 ≥1 上呈 L5", not bad3, f"违例 {len(bad3)}")
    # 挂点覆盖率（不是硬门，但必须披露）
    cov = sum(1 for r in rows if r["终裁L4"])
    print(f"挂点覆盖：{cov}/375 ({cov/375:.1%})")
    print("终裁通道:", dict(collections.Counter(r["终裁通道"].split("（")[0] for r in rows)))
    print("L4 实体:", len(l4rows), "| 新建:", sum(1 for x in l4rows if x["L4在册"] == "新建（本批）"),
          "| 在册:", sum(1 for x in l4rows if x["L4在册"] == "在册"))
    print("上呈 L5:", sum(1 for a in attrs if a["上呈"] == "是"), "/", len(attrs),
          "| 查重命中不上呈:", sum(1 for d in dups if d["在册命中"] == "是"))
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_AUD, "FAIL=", sum(1 for x in A if x[2] == "FAIL"))


if __name__ == "__main__":
    main()
