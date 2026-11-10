#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 L3 判定引擎 · 第2.6批 434 表（生产版）

判定架构（与派发单六问契约一致）：
  处置类 ← S2 终裁承接（R-A41 唯一入口；本席不重判 S2）
  L3 判定 ← 双通道互证（SP5 精神前置于 S4）
      自上而下 = L1→L2→L3 目录演绎：S0 建议 L1/L2 + L3 名对表命名/BI 项的召回覆盖
      自下而上 = 物理表→字段面→对象归纳：判别性属性与 614 L3 子树属性面的重合
  两通道 Top1 一致 → 判定成立；不一致 → 按 SP3 转 S5（不回流、不填空）

规则锚：命名治理@7822573（R-N1/R-N3/R-A9/R-A18/R-A21/R-A30/R-A41/R-A45/R-N11/R-N12/R-N14/R-N31）
       工序强化@e4c201b（SP2 人工率分母＝T5候选总数；SP3 无法判定转 S5）
"""
import json, csv, os, re, collections

W = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(W, "S4_证据基座.json")
if not os.path.exists(EV):                      # 首次运行：由证据基座脚本重建（可复跑）
    import subprocess, sys as _s
    subprocess.run([_s.executable, os.path.join(W, "S4_证据基座.py")], check=True)
ROOT = "/home/knodo/catalog-workspace"
B = os.path.join(ROOT, "20261110_第2.6批_跨域挂载")
OUT_P = os.path.join(B, "产物")
AUD_P = os.path.join(B, "审计")

E = json.load(open(EV))
L3_614 = E["L3_614"]
L3_CN = {tuple(k.split("\t")): set(v) for k, v in E["L3_CN"].items()}
L3_EN = {tuple(k.split("\t")): set(v) for k, v in E["L3_EN"].items()}
L4_BY_L3 = {tuple(k.split("\t")): set(v) for k, v in E["L4_BY_L3"].items()}
TBL = {tuple(k.split("\t")): v for k, v in E["tbl"].items()}
L3_HOME = {c["L3"]: (c["L1"], c["L2"]) for c in L3_614}
L3_DEF = {c["L3"]: c["定义"] for c in L3_614}
L3_BIZ = sorted({k[2] for k in L3_CN})   # 业务目录 L3 节点名

# ---------------- 词表 ----------------
AUDIT = re.compile(r"(^id$|^id_|_id$|create|update|modify|insert|delet|operator|creator|updater|"
                   r"version|tenant|remark|备注|创建|修改|更新|录入|制单|审核人|删除|"
                   r"(时间|日期)$|_time$|_date$|_dt$|_at$|is_?del|del_?flag|"
                   r"^(is_|是否)|status|状态$|enable|生效|失效|有效标志|排序|^sort|^seq|序号|"
                   r"流水号$|^pk_|uuid|guid|hash|md5|^flag$|标志$|time_seq)", re.I)
METRIC = re.compile(r"(amount|amt|price|cost|qty|quantity|count|cnt|num|total|sum|rate|ratio|"
                    r"pct|percent|score|fee|money|weight|volume|stock|"
                    r"金额|数量|价格|成本|比率|占比|率$|数$|额$|分$|重量|库存|牌价|折扣|扣率)", re.I)
NATKEY = re.compile(r"((^|_)(code|no|number|sn|key)$|编码$|编号$|单号$|代码$|码$|^code|_no$)", re.I)
GENATTR = re.compile(r"(名称|编码|编号|代码|备注|描述|类型|状态|序号|排序|说明|简称|全称|标志|标识|"
                     r"层级|^name$|^code$|^no$|_no$|number|type|status|remark|desc|sort|^seq$|"
                     r"^order$|value|^key$|^flag$|level|^id$|^sn$|time_seq|^title$)", re.I)
# 技术中间态（R-N11 段2 强制排除族）
TECH = re.compile(r"(queue|_pool$|pool_|_tmp$|tmp_|^tmp|temp_|sync_state|sync_error|"
                  r"_lock$|lock_|signal|middle|staging|buffer|session|token|heartbeat|"
                  r"任务池|排队池|临时表|缓存|中间表|中间结果|同步状态|同步异常|心跳|"
                  r"白名单|黑名单|灰度|安装包|静态文件|路由表|访问日志|操作日志|变更记录)", re.I)
# 报表（R-A45 仅召回）
REPORT = re.compile(r"(^sta_|^sta|report|^rp_|^bi_|summary|"
                    r"报表|统计|汇总|快照|简报|月结|日结|底稿|时点副本|_his$|历史表)", re.I)
SUBJECT = re.compile(r"(customer|supplier|vendor|item|sku|product|goods|store|shop|order|"
                     r"contract|employee|staff|member|dealer|distributor|brand|"
                     r"客户|供应商|商品|店铺|门店|订单|合同|员工|会员|经销商|品牌|货品)", re.I)
DICT_CODE = re.compile(r"((^|_)(code|key)$|编码$|代码$|lookup_?code|dict_?code|^code$)", re.I)
DICT_NAME = re.compile(r"((^|_)(name|value)$|名称$|值$|lookup_?name|dict_?name|^name$)", re.I)
DICT_SORT = re.compile(r"((^|_)(sort|seq)$|^order_?no$|排序$|次序$|序位$|level$|层级$|级别$)", re.I)
RELFORM = re.compile(r"(关系表|对应表|映射表|关联表|relation|mapping|_map$|_rel$)", re.I)

def nz(s):
    return re.sub(r"[^一-龥a-z0-9]", "", str(s or "").lower())


def bg(s):
    z = nz(s)
    return {z[i:i + 2] for i in range(len(z) - 1)} if len(z) >= 2 else ({z} if z else set())


def is_discr(x):
    """判别性属性：既非通用词根、也非审计/状态字段。"""
    x = str(x).strip()
    return bool(x) and not GENATTR.search(x) and not AUDIT.search(x)


SEM_MIN, COV_MIN, HIT_MIN, GAP_MIN = 0.55, 0.20, 2, 0.10

# ---- 属性特异度（IDF）：该属性出现在多少个 614 L3 子树里 ----
ATTR_DF = collections.Counter()
for _k, _v in L3_CN.items():
    for _a in _v:
        if is_discr(_a):
            ATTR_DF[_a] += 1
for _k, _v in L3_EN.items():
    for _a in _v:
        if is_discr(_a):
            ATTR_DF[_a] += 1
_NL3 = max(len(L3_614), 1)


def idf(a):
    """df=1 → 2.0（最特异）；df≥半数 → 趋近 0.2（几乎无判别力）。"""
    df = ATTR_DF.get(a, 1)
    return max(0.2, min(2.0, (2.0 * _NL3 / (df + _NL3)) * 2.0 / 2.0 if df else 2.0)) if df else 2.0


def _idf(a):
    df = ATTR_DF.get(a, 0)
    if df <= 0:
        return 2.0
    return max(0.2, min(2.0, 2.0 * (_NL3 / (df + _NL3))))


ATTR_IDF = collections.defaultdict(lambda: 2.0)
for _a, _df in ATTR_DF.items():
    ATTR_IDF[_a] = _idf(_a)


def _wsum(attrs):
    tot = 0.0
    for a in attrs:
        tot += ATTR_IDF.get(a, 1.0)
    return tot




# ---------------- 字段面 ----------------
FIELD = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(OUT_P, "S1_注释补全.csv"), encoding="utf-8-sig")):
    FIELD[(r["库名"], r["表名"])].append(
        (r["字段英文名"], (r["字段中名补全"] or r["字段中名"] or "").strip()))


def coref(k):
    return [(e, c) for e, c in FIELD.get(k, [])
            if not (AUDIT.search(e) or AUDIT.search(c))]


# ---------------- 判别性属性缓存（性能：614×434 次比对） ----------------
_DCN = {k: frozenset(x for x in v if is_discr(x)) for k, v in L3_CN.items()}
_DEN = {k: frozenset(x for x in v if is_discr(x)) for k, v in L3_EN.items()}
_TBL_DCN = {k: frozenset(x for x in v["core_cn"] if is_discr(x)) for k, v in TBL.items()}
_TBL_DEN = {k: frozenset(x for x in v["core_en"] if is_discr(x)) for k, v in TBL.items()}

# ---------------- 双通道 ----------------
def topdown(r):
    """自上而下：目录演绎。

    **跨全 614 检索**，不限 S0 建议的 L1/L2——R-A18／R-N11 段3 明定「跨域归属按概念本质
    所属域判，不按来源系统」。S0 的 L1/L2 只作参考锚（`pref` 标记），不作硬边界：
    实测本批 `retail_cps.bill_asn`（S0 判 商品采购/管理商品目录）本质属 零售/商品管理/到货单。
    """
    q = bg(r["所属BI业务项"]) | bg(r["表中文名称"]) | bg(r["表英文名称"])
    pref = (r["建议L1"], r["建议L2"])
    out = []
    for c in L3_614:
        nb = bg(c["L3"])
        cov = len(nb & q) / len(nb) if nb else 0.0
        lit = (c["L3"] in r["所属BI业务项"]) or (c["L3"] in r["表中文名称"])
        out.append({"L3": c["L3"], "L1": c["L1"], "L2": c["L2"],
                    "score": cov, "lit": lit,
                    "pref": (c["L1"], c["L2"]) == pref,
                    "l4": len(L4_BY_L3.get((c["L1"], c["L2"], c["L3"]), ()))})
    out.sort(key=lambda x: (-x["score"], -int(x["lit"]), -int(x["pref"]), -x["l4"]))
    return out


def bottomup(r):
    """自下而上：物理表字段面 → 与 614 L3 子树属性面（判别性属性）重合。

    **特异度加权（IDF 式）**：一个属性若出现在大量 L3 子树里，它对「指向哪个对象」没有判别力
    （如 `优先级`/`联系人` 遍布物流类对象）。按该属性在 614 全库出现的 L3 子树数取倒数权重，
    使「只属于少数对象」的属性承重。这是 SP2「簇内互证」的量化形式，也是对 R-A30 的加固：
    表名不参与，字段面也不能靠通用属性充数。
    """
    k = (r["数据库名"], r["表英文名称"])
    t = TBL[k]
    dcn = _TBL_DCN.get(k, frozenset())
    den = _TBL_DEN.get(k, frozenset())
    wsum = _wsum(dcn) + _wsum(den)
    out = []
    for c in L3_614:
        key = (c["L1"], c["L2"], c["L3"])
        acn = _DCN.get(key, frozenset())
        aen = _DEN.get(key, frozenset())
        hcn, hen = dcn & acn, den & aen
        hit = len(hcn) + len(hen)
        wcov = (_wsum(hcn) + _wsum(hen)) / wsum if wsum else 0.0
        cov = max(len(hcn) / len(dcn) if dcn else 0.0,
                  len(hen) / len(den) if den else 0.0)
        out.append({"L3": c["L3"], "L1": c["L1"], "L2": c["L2"],
                    "hit": hit, "cov": cov, "wcov": wcov,
                    "hcn": sorted(hcn)[:3], "hen": sorted(hen)[:3]})
    out.sort(key=lambda x: (-x["wcov"], -x["cov"], -x["hit"]))
    return out


def dual(r):
    """双通道互证（SP2 多信号加权 / SP5 两法校验前置）。

    判据：**两个通道必须各自独立成立并指向同一个 L3**，缺一即不成立。
      · 自上而下成立 = L1/L2 目录下该 L3 被表命名/BI 项实质覆盖（score≥SEM_MIN 或 L3 名逐字命中）
      · 自下而上成立 = 该 L3 子树判别性属性被本表字段面锚定（cov≥COV_MIN 且 hit≥HIT_MIN）
    只有一路成立、另一路指向别处或不存在 → 一律不判定（SP3 转 S5）。
    理由：单靠字段面重合会在通用属性上产生伪命中（实测 `tbl_lemai_pop_article` 曾误挂「补货任务」），
    单靠表名召回则触犯 R-A30 禁表名自证。两条同时成立才构成「互证」。
    """
    td = topdown(r)[:3]
    bu = bottomup(r)[:3]
    td_top = td[0] if td else None
    bu_top = bu[0] if bu else None
    td_ok = bool(td_top) and (td_top["score"] >= SEM_MIN or td_top["lit"])
    bu_ok = bool(bu_top) and bu_top["cov"] >= COV_MIN and bu_top["hit"] >= HIT_MIN

    if not td_ok and not bu_ok:
        return None, "双通道均无证据", dict(td=td, bu=bu, note="无有效召回、无字段锚")

    if td_ok and not bu_ok:
        n = ev_note = (f"自上而下召回「{td_top['L3']}」({td_top['score']:.2f})，"
                       f"但字段面无锚证据（最高覆盖 {bu_top['cov']:.2f}/命中 {bu_top['hit']}"
                       f"＜{COV_MIN}/{HIT_MIN}）" if bu_top else "自上而下有召回，字段面无候选")
        return None, "仅自上而下弱召回→SP3", dict(td=td, bu=bu, note=n)

    if bu_ok and not td_ok:
        return None, "仅自下而上字段弱证→SP3", dict(
            td=td, bu=bu,
            note=f"字段面锚「{bu_top['L3']}」(覆盖{bu_top['cov']:.2f}/命中{bu_top['hit']})，"
                 f"但自上而下无对应召回（表命名与 L3 名无实质重合）——单靠字段面重合不足以定论")

    # 两路都成立：必须是同一个 L3
    if td_top["L3"] == bu_top["L3"]:
        sec = bu[1] if len(bu) > 1 else {"cov": 0.0}
        gap = bu_top["cov"] - sec["cov"]
        if gap < GAP_MIN:
            return None, "两通道不一致→SP3", dict(
                td=td, bu=bu,
                note=f"两法同指「{bu_top['L3']}」但字段面次名差 {gap:.2f}＜{GAP_MIN}，唯一性不足")
        return bu_top["L3"], "双通道互证一致（自上而下×自下而上）", dict(
            td=td, bu=bu,
            note=f"两法同指「{bu_top['L3']}」：语义覆盖{td_top['score']:.2f}＋字段覆盖{bu_top['cov']:.2f}"
                 f"/命中{bu_top['hit']}，次名差{gap:.2f}")

    return None, "两通道指向不同 L3→SP3", dict(
        td=td, bu=bu,
        note=f"自上而下判「{td_top['L3']}」({td_top['score']:.2f}) vs "
             f"自下而上判「{bu_top['L3']}」(覆盖{bu_top['cov']:.2f}/命中{bu_top['hit']})——证据冲突")


# ---------------- 六问 ----------------
def six(r):
    k = (r["数据库名"], r["表英文名称"])
    cf = coref(k)
    ncore = len(cf)
    nm = sum(1 for e, c in cf if METRIC.search(e) or METRIC.search(c))
    nk = [e for e, c in cf if NATKEY.search(e) or NATKEY.search(c)]
    allf = " ".join(f"{e}{c}" for e, c in FIELD.get(k, []))
    q = collections.OrderedDict()
    q["①不可或缺性"] = ncore >= 6 and not re.search(r"[及和与]", r["表中文名称"])
    q["②唯一标识性"] = len(nk) >= 1
    q["③独立性"] = not re.search(r"(明细|子表|附表|表体|_dtl$|_detail$)", r["表英文名称"], re.I)
    q["④可实例化性"] = (len(nk) >= 1 or nm >= 1) and ncore >= 5
    q["⑤生命周期"] = bool(re.search(r"(状态|state|status|有效|启用|失效|上下架|审核|审批|"
                                     r"作废|创建时间|create)", allf, re.I))
    q["⑥属性族≥2"] = ncore >= 8
    return q, sum(q.values()), ncore, nm, nk, cf


def _dir_cover(r):
    """R-N11 段1 负向证明：614 是否已有同/近名 L3（名称包含口径，双向）。

    只用于「不得新建」的排除，不用于定挂点（R-A30：表名只召回不证成）。
    """
    bi = re.sub(r"[\s\-_(（].*$", "", str(r["所属BI业务项"] or "")).strip()
    bi = re.sub(r"(档案|信息|信息表|表)$", "", bi).strip()
    if len(bi) < 2:
        return None
    for c in L3_614:
        n = c["L3"]
        if bi == n:
            return (n, c["L1"], c["L2"])
    for c in L3_614:
        n = c["L3"]
        if len(n) >= 3 and (bi in n or (n in bi and len(n) >= 3)):
            return (n, c["L1"], c["L2"])
    return None


_ADJ_CACHE = {}


def adjudicate(r):
    """返回判定 dict（不含继承面；继承面由 PRIOR 统一回填）。带缓存。"""
    ck = (r["数据库名"], r["表英文名称"])
    if ck not in _ADJ_CACHE:
        _ADJ_CACHE[ck] = _adjudicate(r)
    return _ADJ_CACHE[ck]


def _adjudicate(r):
    """判定主体。"""
    k = (r["数据库名"], r["表英文名称"])
    disp = r["终裁处置"]
    nmstr = r["表英文名称"] + " " + r["表中文名称"] + " " + r["所属BI业务项"]
    cf = coref(k)
    ncore = len(cf)
    nmetric = sum(1 for e, c in cf if METRIC.search(e) or METRIC.search(c))
    nkey = [e for e, c in cf if NATKEY.search(e) or NATKEY.search(c)]
    dcode = any(DICT_CODE.search(e) or DICT_CODE.search(c) for e, c in cf)
    dname = any(DICT_NAME.search(e) or DICT_NAME.search(c) for e, c in cf)
    dsort = any(DICT_SORT.search(e) or DICT_SORT.search(c) for e, c in cf)
    is_dict = bool(dcode and dname and dsort and nmetric == 0 and ncore <= 8)
    is_rel = bool(nmetric == 0 and len(nkey) >= 2 and RELFORM.search(nmstr))
    is_tech = bool(TECH.search(nmstr))
    is_rep = bool(REPORT.search(nmstr))
    subj = [e for e, c in cf if SUBJECT.search(e) or SUBJECT.search(c)]

    form = (f"形态实测：核心字段{ncore}／度量{nmetric}／字典三件套"
            f"{'齐(code+name+sort)' if (dcode and dname and dsort) else '缺'}"
            f"（code={'Y' if dcode else 'N'},name={'Y' if dname else 'N'},sort={'Y' if dsort else 'N'}）"
            f"／自然键{len(nkey)}"
            f"／关系型{'是' if is_rel else '否'}／技术中间态{'命中' if is_tech else '否'}"
            f"／报表词{'命中' if is_rep else '否'}")

    l3, chan2, ev = dual(r)
    td = ev["td"][0] if ev.get("td") else None
    bu = ev["bu"][0] if ev.get("bu") else None
    td_s = f"{td['L1']}/{td['L2']}/{td['L3']}@{td['score']:.2f}" if td else "无候选"
    bu_s = (f"{bu['L1']}/{bu['L2']}/{bu['L3']}@覆盖{bu['cov']:.2f}·命中{bu['hit']}"
            if bu else "无候选")

    out = dict(form=form, td_s=td_s, bu_s=bu_s, dual=chan2, dual_note=ev.get("note", ""),
               ncore=ncore, nmetric=nmetric)

    # ① EXCLUDE（S2 承接）
    if disp == "EXCLUDE":
        return dict(out, L3="—（EXCLUDE 出流程，不建 L3）", chan="T0·R-A41 EXCLUDE（S2 终裁承接）",
                    sp3="EXCLUDE出流程（不建 L4）",
                    why=f"S2 终裁 EXCLUDE 承接（R-A41 唯一入口）；{form}",
                    ptr=f"S2_表画像@d72e067 终裁处置=EXCLUDE；{form}")

    # ② R-N11 段2 技术中间态：**不得立 L3**。
    #    注意：处置类归属 S2（R-A41 唯一入口），本席不重判 EXCLUDE/挂靠；
    #    此处只决定「L3 不予立」，按 S2 已给的处置类分流（T2 挂靠 / 依据不齐转 S5）。
    if is_tech and ncore <= 12:
        hit_word = TECH.search(nmstr).group(0)
        if disp == "T2":
            return dict(out, L3="", chan=f"T2挂靠·R-N11段2④ 技术中间态（{hit_word}）→SP3",
                        sp3="转S5终裁中",
                        why=f"R-N11 段2 技术中间态强制排除（「{hit_word}」命中，核心字段仅{ncore}）→ 业务人员"
                            f"可识别实例=否，不立 L3；处置类由 S2 判 T2（R-A41 唯一入口，本席不重判），"
                            f"须挂宿主对象，宿主不可唯一确定 → SP3；{form}",
                        ptr=f"S2终裁=T2；R-N11@7822573 段2④；{td_s}；{bu_s}",
                        gap=f"技术中间态不立 L3，T2 挂靠宿主不可唯一确定（{hit_word}）",
                        next_td=td_s, next_bu=bu_s)
        return dict(out, L3="", chan=f"不立L3·R-N11段2④ 技术中间态（{hit_word}）→SP3",
                    sp3="转S5终裁中",
                    why=f"R-N11 段2 技术中间态（「{hit_word}」命中，核心字段仅{ncore}）→ 不立 L3；"
                        f"处置类由 S2 判「{disp}」（R-A41 唯一入口，本席不重判），其对象归属存在内部张力，"
                        f"按 SP3 谨慎原则转 S5 终裁；{form}",
                    ptr=f"S2终裁={disp}；R-N11@7822573 段2④；{td_s}；{bu_s}",
                    gap=f"技术中间态与 S2 处置类「{disp}」需 S5 复核（{hit_word}）",
                    next_td=td_s, next_bu=bu_s)

    # ③ T2 规则/配置类：不建 L3，挂宿主
    if disp == "T2" or is_dict or is_rel:
        sub = ("R-N14 字典类（code+name 齐、零度量）" if is_dict else
               "R-N14 关系型配置（零度量＋双自然键＋关系形态）" if is_rel else "R-A21 T2 规则/配置数据")
        if l3:
            return dict(out, L3=l3, chan=f"T2挂靠（{sub}·宿主唯一）", sp3="在册L4",
                        why=f"{sub} → 不建 L3/L4，L4 挂所述业务对象；{chan2}"
                            f"（自上而下 {td_s}／自下而上 {bu_s}）；{form}",
                        ptr=f"S2终裁=T2；614@业务对象20261105.xlsx；{form}")
        return dict(out, L3="", chan=f"T2挂靠·{chan2}", sp3="转S5终裁中",
                    why=f"{sub} → 不建 L3/L4，须挂宿主在册对象；但{ev.get('note','证据不足')}，"
                        f"按 SP3 宁缺勿错转 S5 定向；{form}",
                    ptr=f"S2终裁=T2；自上而下 {td_s}；自下而上 {bu_s}",
                    gap=f"宿主 L3 不可唯一确定（{ev.get('note','')}）",
                    next_td=td_s, next_bu=bu_s)

    # ④ T1 报告数据（R-A45 复核）
    if disp == "T1" or (is_rep and not (subj and nmetric >= 1)):
        if subj and nmetric >= 1:
            if l3:
                return dict(out, L3=l3, chan="R-A45 内容判定→业务数据挂靠（报表词仅召回）", sp3="在册L4",
                            why=f"R-A45：命中报表/历史词但字段面有业务主体键{len(subj)}个＋度量{nmetric}个"
                                f"→ 判业务数据非 T1；{chan2}（{td_s}／{bu_s}）；{form}",
                            ptr=f"R-A45@7822573；{form}")
            return dict(out, L3="", chan=f"R-A45 内容判定→{chan2}", sp3="转S5终裁中",
                        why=f"R-A45：有业务主体键/度量，非 T1，但归位无唯一解（{ev.get('note','')}）；{form}",
                        ptr=f"R-A45；{td_s}；{bu_s}", gap="归位唯一性未过", next_td=td_s, next_bu=bu_s)
        if l3:
            return dict(out, L3=l3, chan="T1挂靠（R-A21 报告数据·宿主唯一）", sp3="在册L4",
                        why=f"R-A21 T1 报告数据（R-A45 复核：无业务主体键/无度量）→ 不建 L3，"
                            f"L4 挂所述业务对象；{chan2}（{td_s}／{bu_s}）；{form}",
                        ptr=f"S2终裁=T1；R-A45@7822573；{form}")
        return dict(out, L3="", chan=f"T1挂靠·{chan2}", sp3="转S5终裁中",
                    why=f"R-A21 T1 报告数据 → 不建 L3，须挂所述业务对象；但{ev.get('note','证据不足')}；{form}",
                    ptr=f"S2终裁=T1；{td_s}；{bu_s}",
                    gap=f"报告数据宿主对象不可唯一确定（{ev.get('note','')}）",
                    next_td=td_s, next_bu=bu_s)

    # ⑤ NORMAL：R-N11 段1 三形态 → 段2 六问 → 段3 归位唯一性
    q, nyes, ncore2, nm2, nk2, _ = six(r)
    qs = "／".join(f"{a}={('Y' if b else 'N')}" for a, b in q.items()) + f" → Y={nyes}/6"

    if is_dict or is_rel:
        sub = "R-N14 字典类" if is_dict else "R-N14 关系型配置"
        if l3:
            return dict(out, L3=l3, chan=f"T2挂靠（{sub}·宿主唯一）", sp3="在册L4",
                        why=f"{sub}（R-N14 三形态实测命中）→ 不建 L3/L4，L4 挂所述对象；"
                            f"{chan2}（{td_s}／{bu_s}）；{form}；{qs}",
                        ptr=f"R-N14@7822573；{form}")
        return dict(out, L3="", chan=f"T2挂靠·{chan2}", sp3="转S5终裁中",
                    why=f"{sub} → 须挂宿主对象；但{ev.get('note','证据不足')}；{form}；{qs}",
                    ptr=f"R-N14；{td_s}；{bu_s}",
                    gap=f"宿主 L3 不可唯一确定（{ev.get('note','')}）", next_td=td_s, next_bu=bu_s)

    if nyes >= 6:
        if l3:
            return dict(out, L3=l3, chan="T4沿用既有L3（R-N11三段全过·R-N1旧名优先）", sp3="在册L4",
                        why=f"R-N11 段1 负向（非字典/非技术中间态/非纯报告）→ 段2 六问 {nyes}/6 全过 → "
                            f"段3 归位唯一：{chan2}（自上而下 {td_s}／自下而上 {bu_s}）；{form}",
                        ptr=f"614@业务对象20261105.xlsx；{form}；{qs}")
        # 六问全过但段3 无唯一解 → 先过 R-N11 段1 负向「目录不覆盖」证明
        covered = _dir_cover(r)
        if covered:
            return dict(out, L3="", chan="R-N11段2全过·段1负向不成立→SP3",
                        sp3="转S5终裁中",
                        why=f"R-N11 段2 六问 {nyes}/6 全过，但段1 负向「目录不覆盖」不成立："
                            f"614 已有同/近名 L3「{covered[0]}」（{covered[1]}/{covered[2]}）"
                            f"——按 R-N1 不得另立新名，须挂靠该在册对象；然字段面未能唯一锚定，"
                            f"按 SP3 转 S5 定向；{form}",
                        ptr=f"614@业务对象20261105.xlsx 名称包含检索命中「{covered[0]}」；{form}",
                        gap=f"段1 负向不成立：614 已有近义 L3「{covered[0]}」，宿主待 S5 定向",
                        next_td=td_s, next_bu=bu_s)
        # 段1 负向亦成立 → T5 新建候选
        return dict(out, L3="", chan="T5新建L3候选（R-N11段2全过·段3无唯一归宿）", sp3="新建L3候选",
                    why=f"R-N11 段1 负向成立（非字典/非技术中间态/非纯报告）→ 段2 六问 {nyes}/6 全过 → "
                        f"段3 在 614 全库（含跨域）无唯一归宿：{ev.get('note','无一致宿主')}；"
                        f"按 SP2 规则化定名候选；{form}",
                    ptr=f"614@业务对象20261105.xlsx 全库检索 Top3 见「候选L3建议」列；{form}；{qs}",
                    next_td=td_s, next_bu=bu_s)

    # 六问未全过 → 回落 T2 挂靠（R-N11 段2「不过怎么办」）
    if l3:
        return dict(out, L3=l3, chan="T2挂靠（R-N11段2未全过→回落挂靠·宿主唯一）", sp3="在册L4",
                    why=f"R-N11 段2 六问 {nyes}/6 未全过 → 按段2「不过→回落 T2 挂靠」处置，不立新对象；"
                        f"挂宿主唯一：{chan2}（{td_s}／{bu_s}）；{form}；{qs}",
                    ptr=f"R-N11@7822573 段2；{form}")
    return dict(out, L3="", chan=f"R-N11段2未全过·{chan2}", sp3="转S5终裁中",
                why=f"R-N11 段2 六问仅 {nyes}/6（未全过）→ 应回落 T2 挂靠，但宿主不可唯一确定"
                    f"（{ev.get('note','证据不足')}），按 SP3 转 S5；{form}；{qs}",
                ptr=f"R-N11@7822573 段2；{td_s}；{bu_s}",
                gap=f"R-N11 段2 缺 {[a for a, b in q.items() if not b]}；宿主不可唯一确定",
                next_td=td_s, next_bu=bu_s)
