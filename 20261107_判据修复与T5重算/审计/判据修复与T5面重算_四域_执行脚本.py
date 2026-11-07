# -*- coding: utf-8 -*-
"""
T5/T6 判据修复落地 + 四域 1,093 簇 T5 面单通道增量重算  [MUL-103 / V3.1 §4.4-§4.5]

依据（规则版本读入契约 O5）：
  设计方案_终版V3.1        @4b72580  20261107_流程重设计辩论/产物/设计方案_终版V3.1.md §4.4/§4.5
  命名治理规则 K16         @800a347  05_技能底稿/命名治理规则.md（R-N1/R-N2/R-N3 不变）
  架构师判据实测 ARCH-20261107-01 §3.2（财务域 337 簇四组判据产出量对照）

判据（逐字落地 V3.1）：
  §4.4 T5 判据修复版：语义 top1 jac<0.20 ∧ 与最近 L3 公共子串<3 字 → 才可判「无宿主」
                        （去掉短名噪声：38.3% 的 614 权威 L3 名≤4 字，旧 0.45 门槛结构性失效 99.1%）
  §4.5 T6 新判据：      三道结构门均不触发（非报告/非规则/非关系）
                        ∧ 语义门（同上）
                        ∧（簇≥2 ∨ L5 top1 形态<50%）
                        → L3 缺口候选 → 进人工定名终审（T5 红线不变：任何新增永远交人工）

E11 单通道增量：只重算 T5 面（「是否有宿主」＋「是否进缺口候选」），不整域重跑；
  原产物其它列（结论对象/理由链/终审标记）一律不改，原通道仅作「先行通道是否已处置」的对照。
  落地口径：结构门（T1/T2/T3）沿用各域原判定所依据的信号定义复算，判据复现断言 A10
  在财务域 337 簇上与 MUL-80 判定表逐格比对 0 差异（证明门公式与原判定同源）。

输入基线（P1 防竞态）：逐文件钉 commit + blob md5，运行时 git diff --quiet 校验零漂移；
  基线在本脚本内登记（派发单 "各域环节5产物为输入，基线 promote 时补注各域 commit"）。
  另校验设计文档 @4b72580、规则文件 @800a347 零漂移。

产物（全部脚本计算，计数禁止手填；断言全部可失败式，禁恒真·R-2 沉淀）：
  产物/环节5_T5面重算_C档.csv / _财务管理.csv / _数据目录挂载.csv / _oracle.csv
  产物/环节5_T5T6缺口候选清单_四域.csv
  产物/四域T5面重算汇总.csv
  审计/自检记录_判据修复与T5面重算.csv
  审计/C档lcs护栏修复前后对比.csv
  输入/输入基线清单.csv
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261107_判据修复与T5重算"
OUT_DIR = f"{TASK}/产物"
AUD_DIR = f"{TASK}/审计"
IN_DIR = f"{TASK}/输入"

ANCHOR_XLSX = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"      # 614 权威 L3
ONTO_XLSX = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"        # L4/L5 邻接
META_XLSX = f"{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx"     # C档字段证据

DESIGN_MD = f"{REPO}/20261107_流程重设计辩论/产物/设计方案_终版V3.1.md"
RULE_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
DESIGN_COMMIT = "4b72580"
RULE_COMMIT = "800a347"

# ---------------------------------------------------------------- 输入基线（逐文件 commit 钉死）
# 值=(相对路径, 基线 commit=该文件最后一次实质变更的提交, 期望行数或 None)
DOMAINS = collections.OrderedDict([
    ("C档", {
        "product": ("20261106_C档表全流程重跑/产物/环节5_L3匹配_C档重跑.csv", "46fb8a4"),
        "decision": ("20261106_C档表全流程重跑/审计/判定表_环节5_C档重跑.csv", "46fb8a4"),
        "profile": ("20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv", "6bf9647"),
        "fields_kind": "xlsx",     # 需要挂载表_元数据补全!补全后全量
        "expect": 392,
    }),
    ("财务管理", {
        "product": ("20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv", "8882119"),
        "decision": ("20261106_财务管理域全流程/审计/判定表_环节5_财务管理.csv", "8882119"),
        "profile": ("20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv", "6ab0e78"),
        "fields_csv": ("20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv", "e80c8b2"),
        "fields_kind": "csv",
        "expect": 337,
    }),
    ("数据目录挂载", {
        "product": ("20261105_数据目录挂载任务/产物/环节5_L3匹配_数据目录挂载.csv", "5321fbc"),
        "decision": None,
        "profile": ("20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv", "4cbd381"),
        "fields_csv": ("20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv", "e707b42"),
        "fields_kind": "csv",
        "expect": 312,
    }),
    ("oracle", {
        "product": ("20261105_oracle表挂接测试_全流程重跑/产物/环节5_L3匹配_oracle.csv", "5518e08"),
        "decision": None,
        "profile": ("20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv", "d363eae"),
        "fields_csv": ("20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv", "57b4f55"),
        "fields_kind": "csv",
        "expect": 52,
    }),
])
EXPECT_TOTAL = 1093

# ---------------------------------------------------------------- 断言框架（可失败式，禁恒真·R-2）
_CHECKS = []
_ROWFAILS = []
_ROWCHECK_N = [0]


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    print(("[断言PASS] " if ok else "[断言失败] ") + f"{code} {msg}")
    return ok


def rowcheck(cond, code, key, msg):
    _ROWCHECK_N[0] += 1
    if not bool(cond):
        _ROWFAILS.append((code, key, msg))
    return bool(cond)


def _write_self_check():
    rows = list(_CHECKS) + [(c, "FAIL", f"[{k[:50]}] {m}") for c, k, m in _ROWFAILS]
    with open(f"{AUD_DIR}/自检记录_判据修复与T5面重算.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(rows)


def finish():
    _write_self_check()
    bad = [c for c, s, _ in _CHECKS if s == "FAIL"]
    if bad or _ROWFAILS:
        print(f"\n=== 存在失败断言：全局 {len(bad)} 项 + 逐行 {len(_ROWFAILS)} 项 ===")
        sys.exit(1)
    print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS，产物生成完毕")


# ---------------------------------------------------------------- 文本工具
# 与 MUL-80（财务域）同口径；注意 lcs_len 的两处实现必须显式区分：
#   lcs_len_fixed = V3.1 修复后（尾部截断护栏 len(seg)==j）
#   lcs_len_old   = MUL-58（C档）沿用的缺陷版，仅用于「护栏修复前后对比」留痕


def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0


def lcs_len_fixed(name, phrase):
    """V3.1 护栏版：a[i:i+j] 尾部截断时必须 len(seg)==j 才计长度"""
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


def lcs_len_old(name, phrase):
    """缺陷版（20261106_C档表全流程重跑/审计/环节5_L3匹配_C档重跑_执行脚本.py:124-133 原样）：
    内层 for 上界 len(a) 未扣 i，尾部 a[i:i+j] 会截断成短串；短串命中即把 best 记为 j，虚报长度。"""
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a), best, -1):
            if a[i:i + j] in b:
                best = j
                break
    return best


def lcs_cov_fixed(name, phrase):
    a = norm(name)
    return lcs_len_fixed(name, phrase) / len(a) if a else 0


def md5file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True)


# ---------------------------------------------------------------- 信号词表（MUL-31/MUL-58/MUL-80 同口径）
STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF|MAP_|SYSTEM_)", re.I)
STRONG_REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "走势", "排名", "累计", "同期", "销存",
                       "日结", "宽表", "看板", "大屏", "热搜", "榜单", "分析页", "简报")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
DICT_MORPH = re.compile(r"(字典|码表|词库|别名|换算|属性名|属性值|分类树|类型表|标签表|类型$|单位档案|计量单位|类目体系|税率|品牌映射|分类映射|类别表|类目表|分类表|关键词|标签管理|基础数据)")
REL_WORDS = ("对应表", "对应", "映射", "授权", "对照", "关系")
CHANNELS = ("T0", "T1", "T2", "T3", "T4", "T5")

# ---------------------------------------------------------------- 装载 614 权威 L3 + L4/L5 邻接
wb = openpyxl.load_workbook(ANCHOR_XLSX, read_only=True)
ANCHOR = [tuple("" if v is None else str(v).strip() for v in r)
          for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in ANCHOR if a[6]]
L21_SET = {a[4] for a in ANCHOR if a[4]}
ADJ = {a[6]: (a[0], a[2], a[4]) for a in ANCHOR if a[6]}

wb = openpyxl.load_workbook(ONTO_XLSX, read_only=True)
ws = wb["0"]
_hdr = [str(x) for x in next(ws.iter_rows(values_only=True))]
ONTO_ROWS = [dict(zip(_hdr, ["" if v is None else str(v).strip() for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def l3_of_path(path):
    s = [t for t in path.split("/") if t]
    if len(s) < 4:
        return ""
    if len(s) == 4:
        return s[3]
    if s[4] in L21_SET:
        return s[5] if len(s) > 5 else s[4]
    return s[4]


ONTO = collections.defaultdict(lambda: {"l4": set(), "l5cn": set(), "l5en": set()})
for _r in ONTO_ROWS:
    _l3 = l3_of_path(_r["*所属目录"])
    if not _l3:
        continue
    o = ONTO[_l3]
    if _r["*逻辑实体名称"]:
        o["l4"].add(_r["*逻辑实体名称"])
    if _r["数据属性中文名称"]:
        o["l5cn"].add(_r["数据属性中文名称"])
    if _r["数据属性英文名称"]:
        o["l5en"].add(_r["数据属性英文名称"].lower())

check(len(L3_LIST) == 614 and len(set(L3_LIST)) == 614, "A1",
      f"614 权威 L3 锚点装载 = {len(L3_LIST)} 唯一名（业务对象20261105.xlsx@3d19298）")
onto_cov = sum(1 for x in L3_LIST if x in ONTO)
ONTO_COV_L3 = set(x for x in L3_LIST if x in ONTO)
check(onto_cov == 461, "A1b",
      f"L4/L5 邻接覆盖 {onto_cov}/614 权威 L3（业务目录20261016.xlsx@3d19298）；"
      f"其余 {614 - onto_cov} 个对象平台导出无属性行（营业目标/滚动计划/营销洞察等新建对象），"
      f"L5 形态证据对其不可用——与 MUL-80 财务域同口径跳过，不臆造属性")
check(sum(1 for x in L3_LIST if len(x) <= 4) == 235, "A1c",
      "L3 名≤4 字 = 235（38.3%）——与 ARCH-20261107-01 实测 38.3% 一致，短名噪声结构成立")


# ---------------------------------------------------------------- 输入基线校验（P1 防竞态）
BASELINE_ROWS = []


def pin(rel, commit):
    path = f"{REPO}/{rel}"
    exists = os.path.exists(path)
    check(exists, "A0a", f"输入存在：{rel}")
    if not exists:
        return ""
    h = md5file(path)
    d = git("diff", "--quiet", commit, "--", rel)
    check(d.returncode == 0, "A0b",
          f"输入基线 {commit} 后零漂移：{rel}（git diff 退出码 {d.returncode}）")
    BASELINE_ROWS.append([rel, commit, h])
    return h


for dname, cfg in DOMAINS.items():
    for key in ("product", "decision", "profile", "fields_csv"):
        v = cfg.get(key)
        if v:
            pin(v[0], v[1])

META_HASH = pin("04_知识/需要挂载表_元数据补全_20261103.xlsx", "1d6ea75")
pin("04_知识/平台四目录/业务对象20261105.xlsx", "3d19298")
pin("04_知识/平台四目录/业务目录20261016.xlsx", "3d19298")

d = git("diff", "--quiet", DESIGN_COMMIT, "--", os.path.relpath(DESIGN_MD, REPO))
check(d.returncode == 0, "A0c", f"设计方案终版 V3.1 基线 @{DESIGN_COMMIT} 零漂移（判据依据）")
d = git("diff", "--quiet", RULE_COMMIT, "--", os.path.relpath(RULE_MD, REPO))
check(d.returncode == 0, "A0d", f"规则版本 K16 @{RULE_COMMIT} 零漂移（R-N1/R-N2/R-N3）")

with open(f"{IN_DIR}/输入基线清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["输入文件", "基线commit", "blob md5"])
    w.writerows(BASELINE_ROWS)

# ---------------------------------------------------------------- 字段证据装载
META_FIELDS = collections.defaultdict(set)


def load_meta_fields():
    wb = openpyxl.load_workbook(META_XLSX, read_only=True)
    ws = wb["补全后全量"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        t = str(r[0] or "").strip()
        db = str(r[6] or "").strip().lower()
        fe = str(r[2] or "").strip().lower()
        fc = str(r[3] or "").strip()
        if t and (fe or fc):
            META_FIELDS[(t, db)].add((fe, fc))
    wb.close()


load_meta_fields()


def load_csv_fields(rel):
    """与 MUL-80/58 同口径：list 保留重复行（平均字段数按行计），L5 形态另取集合"""
    out = collections.defaultdict(list)
    with open(f"{REPO}/{rel}", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            out[(r["表名"].strip(), r["数据库名"].strip())].append(
                (r["字段英文名"].strip().lower(), r["字段中名"].strip()))
    return out


def parse_tables(cell):
    """产品列 `N表：a@db、b@db` 或 `a@db、b@db` → [(表名, 表名@库)]"""
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", str(cell or "")).strip()
    if not s:
        return []
    return [(x.split("@")[0].strip(), x.strip()) for x in re.split(r"[、,，;；]", s) if x.strip()]


# ---------------------------------------------------------------- 逐域重算
SUMMARY = []
CAND_ROWS = []
GUARD_ROWS = []
ALL_OUT = {}


def phrase_builder(dname):
    """各域原有语料口径（E11：只换判据，不换语料）：C档=BI名；其余=BI名+表中文名"""
    if dname == "C档":
        return lambda bi, tabs: bi
    if dname == "财务管理":
        return lambda bi, tabs: bi + "".join(r["表中文名称"] or "" for r in tabs)
    return lambda bi, tabs: bi + "。" + "。".join(sorted({str(r.get("表中文名称", "")) for r in tabs}))


def l5_overlap(tabs, fields):
    fen, fcn = set(), set()
    for r in tabs:
        for fe, fc in set(fields.get((r["表英文名称"], r["数据库名"].strip()), ())):
            if fe:
                fen.add(fe)
            if fc:
                fcn.add(fc)
    tot = len(fcn | fen)
    if not tot:
        return None, 0.0
    best = (0.0, 0, "")
    for l3 in L3_LIST:
        o = ONTO.get(l3)
        if not o or not (o["l5cn"] or o["l5en"]):
            continue
        hit = len(fcn & o["l5cn"]) + len(fen & o["l5en"])
        if hit and hit / tot > best[0]:
            best = (hit / tot, hit, l3)
    return (best[2] or None), (best[0] if best[2] else 0.0)


for dname, cfg in DOMAINS.items():
    prod_rel, prod_commit = cfg["product"]
    prof_rel, prof_commit = cfg["profile"]
    with open(f"{REPO}/{prod_rel}", encoding="utf-8-sig") as f:
        prod = list(csv.DictReader(f))
    with open(f"{REPO}/{prof_rel}", encoding="utf-8-sig") as f:
        profile = list(csv.DictReader(f))
    fields = META_FIELDS if cfg["fields_kind"] == "xlsx" else load_csv_fields(cfg["fields_csv"][0])

    clusters = collections.OrderedDict()
    for r in profile:
        if r["是否非业务表"] == "否":
            clusters.setdefault(r["所属BI业务项"], []).append(r)

    # 判定表（财务域有独立门列，用于 A10 同源性校验）
    dec = {}
    if cfg["decision"]:
        with open(f"{REPO}/{cfg['decision'][0]}", encoding="utf-8-sig") as f:
            dec = {r["BI业务项"]: r for r in csv.DictReader(f)}

    check(len(prod) == cfg["expect"], f"A2-{dname}",
          f"{dname} 环节5 产物 {len(prod)} 行 = 基线登记 {cfg['expect']} 簇")
    check(set(r["BI业务项"] for r in prod) == set(clusters), f"A2b-{dname}",
          f"{dname} 产物 BI 集合与环节3-4 业务簇集合双向一致（{len(clusters)} 簇）")

    build_phrase = phrase_builder(dname)
    out_rows = []
    n_gate = n_sem = n_hit = n_net = n_hit_nolcs = n_a10 = 0

    for i, pr in enumerate(prod, 1):
        bi = pr["BI业务项"]
        orig_ch = pr["匹配通道"][:2]
        rowcheck(orig_ch in CHANNELS, f"A3-{dname}", bi, f"原通道枚举非法:{orig_ch}")
        tabs = clusters.get(bi, [])
        rowcheck(bool(tabs), f"A3b-{dname}", bi, "簇内业务表为空")

        n = len(tabs)
        names = [r["表英文名称"] for r in tabs]
        statn = sum(1 for x in names if STAT_NAME.match(x)) / n if n else 0
        strong = sum(1 for r in tabs
                     if any(w in ((r["表中文名称"] or "") + (r["表的作用"] or ""))
                            for w in STRONG_REPORT_WORDS)) / n if n else 0
        cfgn = sum(1 for x in names if CFG_NAME.search(x)) / n if n else 0
        cfgw = sum(1 for r in tabs
                   if any(w in (r["表中文名称"] or "") for w in CFG_WORDS)) / n if n else 0
        dictm = sum(1 for r in tabs if DICT_MORPH.search(r["表中文名称"] or "")) / n if n else 0
        relw = any(w in bi for w in REL_WORDS)
        avgf = sum(len(fields.get((r["表英文名称"], r["数据库名"].strip()), set()))
                   for r in tabs) / n if n else 0

        g1 = statn >= 0.5 or strong >= 0.55
        g2 = cfgn >= 0.5 or cfgw >= 0.55 or dictm >= 0.55
        g3 = bool(relw and avgf <= 15)
        gate_any = g1 or g2 or g3

        # A10：财务域门公式与原判定表逐格同源校验
        if dec and bi in dec and "T1结构门" in dec[bi]:
            n_a10 += 1
            for code, val, key in (("T1", g1, "T1结构门"), ("T2", g2, "T2结构门"),
                                   ("T3", g3, "T3关系门")):
                rowcheck((dec[bi][key] == "✓") == val, f"A10-{dname}", bi,
                         f"{code} 结构门复算与原判定表不一致（原={dec[bi][key]} 复算={val}）")

        phrase = build_phrase(bi, tabs)
        scored = [(jac(phrase, x), x) for x in L3_LIST]
        top1_jac, top1_l3 = max(scored, key=lambda t: (t[0], t[1]))
        lcs_pairs = [(lcs_len_fixed(x, phrase), x) for x in L3_LIST]
        max_lcs, max_lcs_l3 = max(lcs_pairs, key=lambda t: (t[0], t[1]))

        l5_top, l5_ratio = l5_overlap(tabs, fields)
        size_cond = (n >= 2) or (l5_top is not None and l5_ratio < 0.50)

        sem_free = (top1_jac < 0.20) and (max_lcs < 3)      # §4.4 修复版语义门：无宿主
        hit = (not gate_any) and sem_free and size_cond     # §4.5 T6

        hit_nolcs = (not gate_any) and (top1_jac < 0.20) and size_cond  # 对账变体（去 LCS 护栏）

        if gate_any:
            disp = "非候选（三道结构门已触发→T1/T2/T3 先行面）"
        elif not sem_free:
            disp = "非候选（语义门未过：存量有宿主）"
        elif not size_cond:
            disp = "非候选（单表簇且L5 top1形态≥50%，证据不足以立缺口）"
        elif orig_ch in ("T1", "T2", "T3"):
            disp = f"判据命中·已被先行通道{orig_ch}处置（仅登记，不重复出结论）"
        else:
            disp = "净新增缺口候选（进人工定名终审）"

        net_new = hit and orig_ch in ("T4", "T0")
        n_gate += 1 if gate_any else 0
        n_sem += 1 if sem_free else 0
        n_hit += 1 if hit else 0
        n_hit_nolcs += 1 if hit_nolcs else 0
        n_net += 1 if net_new else 0

        rowcheck(not (gate_any and hit), f"A5-{dname}", bi,
                 "通道顺序不可倒：结构门触发簇不得进入 T6 判据命中")
        rowcheck((not hit) or (sem_free and size_cond and not gate_any), f"A5b-{dname}", bi,
                 "T6 命中未同时满足：结构门全✘ ∧ 语义门 ∧ 尺寸/形态条件")
        rowcheck(net_new <= hit, f"A6-{dname}", bi, "净新增 ⊆ 判据命中")
        rowcheck(not (hit and orig_ch in ("T1", "T2", "T3") and net_new), f"A7-{dname}", bi,
                 "先行通道已处置簇被误标净新增")

        reason = (f"T1门{'✓' if g1 else '✘'}(表名统计{statn:.0%}/强报表词{strong:.0%})；"
                  f"T2门{'✓' if g2 else '✘'}(表名配置{cfgn:.0%}/注释配置词{cfgw:.0%}/字典形态{dictm:.0%})；"
                  f"T3门{'✓' if g3 else '✘'}(关系词{'有' if relw else '无'}/均{avgf:.1f}字段)；"
                  f"语义门{'✓无宿主' if sem_free else '✘有宿主'}"
                  f"(top1[{top1_l3}]jac={top1_jac:.3f}；最大公共子串{max_lcs}字[{max_lcs_l3}])；"
                  f"L5形态top1[{l5_top or '无'}]{l5_ratio:.0%}；簇{n}表；→{disp}")

        out_rows.append([
            i, dname, bi, pr["物理表（表名@库）"], n, orig_ch, pr["匹配结论L3对象"],
            "✓" if g1 else "✘", "✓" if g2 else "✘", "✓" if g3 else "✘",
            top1_l3, f"{top1_jac:.3f}", max_lcs, f"{max_lcs}", l5_top or "", f"{l5_ratio:.3f}",
            "是" if sem_free else "否", "是" if size_cond else "否", "是" if hit else "否",
            disp, reason, pr["终审标记（人工确认项）"],
        ])

        if net_new:
            CAND_ROWS.append([
                dname, bi, pr["物理表（表名@库）"], n, orig_ch, pr["匹配结论L3对象"],
                f"{top1_jac:.3f}", max_lcs, top1_l3, l5_top or "", f"{l5_ratio:.3f}",
                "是", f"T6 缺口候选（V3.1 §4.5：三道结构门均不触发 ∧ 语义门 ∧ 簇{n}表/L5形态{l5_ratio:.0%}）",
                "必填（四原则 Y/N ＋ 定名合格）", "必填（一题一卡，可整批收卡）",
            ])

        # C档护栏修复前后对比（逐 BI × 每域最近 L3 全量）
        if dname == "C档":
            for x in L3_LIST:
                lo = lcs_len_old(x, phrase)
                ln = lcs_len_fixed(x, phrase)
                if lo != ln:
                    GUARD_ROWS.append([bi, x, ln, lo, lo - ln,
                                       "虚报" if lo > ln else "低估"])
                rowcheck(lo >= ln, "A9-C档", bi, f"旧口径 lcs({x})={lo} < 修复版 {ln}（护栏修复方向异常）")

    check(len(out_rows) == cfg["expect"], f"A8-{dname}",
          f"{dname} 输出 {len(out_rows)} 行 = 输入簇数 {cfg['expect']}（零丢失）")
    if dec and any("T1结构门" in r for r in dec.values()):
        check(n_a10 == cfg["expect"], f"A10b-{dname}",
              f"{dname} 结构门同源校验覆盖 {n_a10}/{cfg['expect']} 簇 × 3 门 = {n_a10 * 3} 次逐格比对（可失败）")

    out_path = f"{OUT_DIR}/环节5_T5面重算_{dname}.csv"
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "域", "BI业务项", "物理表（表名@库）", "簇规模", "原通道", "原结论L3对象",
                    "T1结构门", "T2结构门", "T3关系门", "语义Top1(L3)", "语义Top1_jac",
                    "最大公共子串(字·修复版)", "最大公共子串(字·旧口径)", "L5形态Top1", "L5Top1占比",
                    "语义门=无宿主", "尺寸/形态条件", "T6判据命中", "处置", "通道裁决理由链", "继承原终审标记"])
        w.writerows(out_rows)
    ALL_OUT[dname] = out_path

    SUMMARY.append([dname, cfg["expect"], n_gate, n_sem, n_hit, n_net, n_hit_nolcs])
    print(f"\n--- {dname}：{cfg['expect']} 簇｜结构门触发 {n_gate}｜语义门无宿主 {n_sem}"
          f"｜T6 判据命中 {n_hit}｜净新增缺口候选 {n_net}（去LCS护栏变体 {n_hit_nolcs}）")

check(sum(s[1] for s in SUMMARY) == EXPECT_TOTAL, "A1d",
      f"四域簇数对账 {sum(s[1] for s in SUMMARY)} = C档392＋财务337＋挂载312＋oracle52 = {EXPECT_TOTAL}")

# ---------------------------------------------------------------- 产物：缺口候选清单 + 汇总
# 跨域同名候选族：同一 BI 概念在多域各自成簇 → 一次定名决策覆盖多行（人工面去重，不合并产物行）
_bi_domains = collections.defaultdict(set)
for r in CAND_ROWS:
    _bi_domains[r[1]].add(r[0])
CAND_OUT = []
for r in CAND_ROWS:
    fam = len(_bi_domains[r[1]]) > 1
    CAND_OUT.append(list(r) + ["是（" + "/".join(sorted(_bi_domains[r[1]])) + "）" if fam else "否"])

with open(f"{OUT_DIR}/环节5_T5T6缺口候选清单_四域.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["域", "BI业务项", "物理表（表名@库）", "簇规模", "原通道", "原结论L3对象",
                "语义Top1_jac", "最大公共子串(字)", "语义Top1(L3)", "L5形态Top1", "L5Top1占比",
                "T6判据命中", "判据依据链", "四原则Y/N（人工）", "定名终审（人工）", "跨域同名候选族"])
    w.writerows(CAND_OUT)
check(len(CAND_ROWS) == sum(s[5] for s in SUMMARY), "A11",
      f"缺口候选清单 {len(CAND_ROWS)} 行 = 四域净新增合计 {sum(s[5] for s in SUMMARY)}")
n_fam = sum(1 for v in _bi_domains.values() if len(v) > 1)
check(n_fam >= 1, "A11b",
      f"候选跨域同名族 {n_fam} 个 BI 名跨域出现（人工定名可合并决策，产物行不合并）")

with open(f"{OUT_DIR}/四域T5面重算汇总.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["域", "簇数", "三道结构门触发", "语义门=无宿主", "T6判据命中(含先行通道已处置)",
                "净新增缺口候选", "对账变体·去LCS护栏(命中)"])
    w.writerows(SUMMARY)
    w.writerow(["合计", sum(s[1] for s in SUMMARY), sum(s[2] for s in SUMMARY),
                sum(s[3] for s in SUMMARY), sum(s[4] for s in SUMMARY),
                sum(s[5] for s in SUMMARY), sum(s[6] for s in SUMMARY)])

with open(f"{AUD_DIR}/C档lcs护栏修复前后对比.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["BI业务项", "L3对象", "修复版lcs(字)", "旧口径lcs(字)", "虚报字数", "偏差方向"])
    w.writerows(GUARD_ROWS)

# C档护栏缺陷实证断言（可失败：必须真的存在虚报，否则说明对比未生效）
c_infl = [r for r in GUARD_ROWS if r[4] > 0]
check(len(c_infl) > 0, "A9b",
      f"C档护栏缺陷实证：旧口径虚报 lcs 的 (BI×L3) 对 {len(c_infl)} 条（修复前缺陷真实存在）")
if GUARD_ROWS:
    worst = max(GUARD_ROWS, key=lambda r: r[4])
    check(worst[4] > 0, "A9c",
          f"最大虚报：{worst[0]} × {worst[1]}，旧口径 {worst[3]} 字 → 修复版 {worst[2]} 字（虚报 {worst[4]} 字）")
check(len(GUARD_ROWS) > 0, "A9d", "护栏对比留痕非空（逐 (BI×L3) 对记录）")

# 定名合格前置检查（净新增候选必须可进定名终审）
bad_name = [r[1] for r in CAND_ROWS if not r[1] or len(norm(r[1])) < 2]
check(not bad_name, "A12", f"净新增候选 BI 名有效（非空且≥2字），异常:{bad_name[:3]}")

finish()
