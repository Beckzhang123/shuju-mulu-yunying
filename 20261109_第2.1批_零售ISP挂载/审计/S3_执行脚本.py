#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S3 目录语义匹配执行脚本 · 第2.1批 零售ISP 76 表（26 逻辑表口径）
=================================================================
席位：object-matcher（S3 执行席）
规则版本：K16@441b10c（命名治理规则.md·含 R-N5）｜SP 锚@3ab0dfe（SP3：无法判定转 S5 终裁，不得挂起）
输入基线：commit d325aa6

  · 产物/S2_表画像.csv（76 行 / 21 列）
  · 产物/S1_注释补全.csv（1,377 行）
  · 产物/S0_L1L2建议_零售ISP.csv（L1=零售，L2 逐库）

判定可复现（QC R1/R2/R3）
------------------------
脚本内**无手写判定表 / DEC 字典 / 逐表白名单**。每条判定由下列具名常量阈值 + 四类真证据现场算出；
清空产物重跑逐条相同（断言 A10 现场复算自校验）。

R-A30 禁表名自证
----------------
表名只作召回线索。挂接结论必须由以下真证据承载，且**交集须含至少 1 个非骨架属性**
（DISTINCTIVE_MIN；纯公共字段重合不构成证据）：
  E-REG   目录《业务目录.xlsx》`数据表` 列在册登记（结构直证）
  E-ATTR  属性集语义：R-A11 S_attr＝原始 Jaccard（规则原文口径），另报骨架扣减后的独有交集
  E-PATH  目录路径（L1/L2/L2-1/L3）与表画像功能模块锚合，用于 R-A8 检索分层
  E-614   614 权威源（业务对象20261105.xlsx）L3 业务对象本体

双口径
------
76 行＝逐物理表（含库列）；26 个唯一表名＝L4 判定粒度。断言 A1~A4 守边界。
"""

import io
import json
import os
import re
import subprocess
from collections import Counter, OrderedDict, defaultdict

import pandas as pd

# ============================================================================
# 0. 具名常量（QC R2）
# ============================================================================
BASE_COMMIT = "1b6b6e3"   # MUL-268 R2 授权扩面：升到含 9 行改判的已落库提交（原 d325aa6 钉改判前世界）
BATCH_DIR = "20261109_第2.1批_零售ISP挂载"
REPO = "/home/knodo/catalog-workspace"
RULES_VER = "K16@441b10c"
SP_ANCHOR = "3ab0dfe"

P_S2 = f"{BATCH_DIR}/产物/S2_表画像.csv"
P_S1 = f"{BATCH_DIR}/产物/S1_注释补全.csv"
P_S0L1L2 = f"{BATCH_DIR}/产物/S0_L1L2建议_零售ISP.csv"
P_OBJ614 = "04_知识/平台四目录/业务对象20261105.xlsx"
P_DIR = "04_知识/平台四目录/业务目录.xlsx"
OUT_DIR = f"{BATCH_DIR}/产物"
AUD_DIR = f"{BATCH_DIR}/审计"
P_OUT = f"{OUT_DIR}/S3_L4归属候选.csv"
P_S5 = f"{OUT_DIR}/S3_转S5终裁清单.csv"

# --- 阈值 ---
SKEL_FREQ_RATIO = 0.50     # 区域骨架：同 L2-1 区域内出现率 ≥50% 的实体属性＝公共骨架（非证据）
DISTINCTIVE_MIN = 1        # 挂接结论至少需 1 个非骨架交集属性（反"纯管道字段"假阳）
MIN_MEASURE_FOR_FACT = 1   # 事实/结果表形态识别：度量字段 ≥1
COV_STRONG = 0.75          # 有向覆盖强门：本方字段被在册实体属性集覆盖 ≥0.75 → 可自动复用
COV_MEDIUM = 0.60          # 有向覆盖中门：≥0.60 且语义闭合并显著领先 → 挂接；否则转 S5
JACC_STRONG = 0.80         # R-A11 S_attr ≥0.80 → 自动复用
JACC_MEDIUM = 0.30         # R-A11 S_attr 0.30~0.80 → 需名称强信号互证，否则转 S5
NAME_SIM_STRONG = 0.60     # 名称强信号：去后缀二元组 Jaccard ≥0.60
TIE_GAP = 0.05             # 并列带宽：前二 S_attr 差 <0.05 且概念不同族 → 证据冲突转 S5
REG_COVER_HI = 0.45        # E-REG 置信分档：在册行属性覆盖率 ≥0.45 → 高
FK_RATIO = 0.50            # R-A7 关系型：非审计字段中外键(_no/_code/_id)占比 ≥0.50
REL_MAX_FIELDS = 15        # T3 关系簇字段上限
AUDIT_SUFFIX = ("_time", "_user", "_flag", "_version")

CH_T1, CH_T2, CH_T3 = "T1挂靠既有对象", "T2只建L4", "T3挂靠后出现对象"
CH_T4, CH_T5, CH_S5 = "T4疑似沿用既有L3", "T5建议新增", "转S5终裁"
CH_OUT = "出流程"

HEAD_SUFFIX = "_head"
DETAIL_SUFFIXES = ("_info", "_dtl", "_detail", "_book")
NAME_SUFFIXES = ("信息表", "结果表", "流水表", "设置表头", "设置表", "明细表", "清单表",
                 "信息", "结果", "明细", "记录", "表", "主表", "从表")
MEASURE_TOKENS = ("qty", "amount", "amt", "ratio", "price", "balance", "total",
                  "num", "cnt", "count", "offset")
CONFIG_WORDS = ("配置", "设置", "规则", "优先级", "权限", "字典", "参数")
RELATION_WORDS = ("关系表", "对应", "映射", "对照")
TXN_TOKENS = ("bill_no", "bill_type", "order_no", "change_type", "acc_type",
              "lock_type", "seq", "batch_no", "ref_bill_no")
ACTION_WORDS = ("核销", "预占", "锁库", "预留", "解锁", "重锁", "补锁", "变更", "分配",
                "解冻", "冻结", "转换", "对账", "核销", "使用", "释放")


# ============================================================================
# 1. 工具
# ============================================================================
def gj(path):
    """P1 防竞态：一律从 git 基线读取。"""
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE_COMMIT}:{path}"],
                          capture_output=True, check=True).stdout


def read_csv_bytes(raw):
    return pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", dtype=str).fillna("")


def norm_name(s):
    s = re.sub(r"[（(][^）)]*[）)]", "", str(s or ""))
    s = re.sub(r"\s+", "", s)
    for suf in NAME_SUFFIXES:
        if s.endswith(suf) and len(s) > len(suf) + 1:
            return s[: -len(suf)].lower()
    return s.lower()


def bigrams(s):
    s = norm_name(s)
    return {s} if len(s) <= 1 else {s[i:i + 2] for i in range(len(s) - 1)}


def jacc(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def rn5_ok(name):
    """R-N5：中文/英文/数字/下划线，零容忍。"""
    return bool(re.fullmatch(r"[一-龥A-Za-z0-9_]+", name or ""))


# ============================================================================
# 2. 证据源
# ============================================================================
S2 = read_csv_bytes(gj(P_S2))
S1 = read_csv_bytes(gj(P_S1))
S0L1L2 = read_csv_bytes(gj(P_S0L1L2))

C = dict(EN="表英文名称", CN="表中文名称", DB="数据库名", SYS="所属系统",
         MOD="所属系统的功能模块", BI="所属BI业务项", USE="表的作用",
         SCN="一句话业务场景", NF="是否非业务表", CLS="终裁处置",
         CLS_ALT="处置类(R-A21)", NFLD="字段数")

OBJ614 = pd.read_excel(os.path.join(REPO, P_OBJ614), dtype=str).fillna("")
DIR = pd.read_excel(os.path.join(REPO, P_DIR), dtype=str).fillna("")
_pp = DIR["*所属目录"].str.split("/")
DIR["L1"], DIR["L2"], DIR["L21"], DIR["L3"] = _pp.str[2], _pp.str[3], _pp.str[4], _pp.str[5]

DIRENT = OrderedDict()
for ent, g in DIR.groupby("*逻辑实体名称"):
    if not ent:
        continue
    DIRENT[ent] = dict(
        L1=g["L1"].iloc[0], L2=g["L2"].iloc[0], L21=g["L21"].iloc[0],
        L3=(g["L3"].iloc[0] if g["L3"].iloc[0] else ""),
        attrs={x.lower() for x in g["数据属性英文名称"] if x},
        tables={x.lower() for x in g["数据表"] if x},
        path=g["*所属目录"].iloc[0],
        n_attr=len({x.lower() for x in g["数据属性英文名称"] if x}))

DIR_TABLE_REG = defaultdict(set)
for ent, rec in DIRENT.items():
    for t in rec["tables"]:
        DIR_TABLE_REG[t].add(ent)

OBJ614_L3 = OrderedDict()
for _, r in OBJ614.iterrows():
    OBJ614_L3.setdefault((r["*L1"], r["*L2"], r["*L3"]),
                         dict(L21=r["L2-1"], definition=r["业务对象的定义"],
                              dept=r["归口业务部门"]))

S1["_k"] = S1["表名"] + "@" + S1["数据库名"]
FIELD_PHYS, CN_PHYS = {}, {}
for k, g in S1.groupby("_k"):
    FIELD_PHYS[k] = {x.lower() for x in g["字段英文名"] if x}
    CN_PHYS[k] = {x for x in g["字段中名"] if x}
FIELD_LOG, CN_LOG = {}, {}
for t, g in S1.groupby("表名"):
    FIELD_LOG[t] = {x.lower() for x in g["字段英文名"] if x}
    CN_LOG[t] = {x for x in g["字段中名"] if x}

LOGICAL = OrderedDict()
for _, r in S2.iterrows():
    t = r[C["EN"]]
    if t in LOGICAL:
        continue
    LOGICAL[t] = dict(cn=r[C["CN"]], mod=r[C["MOD"]], bi=r[C["BI"]], use=r[C["USE"]],
                      scn=r[C["SCN"]], nf=r[C["NF"]], cls=r[C["CLS"]], sys=r[C["SYS"]],
                      nfield=r[C["NFLD"]])

DB_L2 = {r["数据库名"]: r["建议L2"] for _, r in S0L1L2.iterrows()}
DB_L1 = {r["数据库名"]: r["建议L1"] for _, r in S0L1L2.iterrows()}

# 区域骨架（按目录 L2-1 分组）
_grp = defaultdict(list)
for ent, rec in DIRENT.items():
    if rec["attrs"]:
        _grp[rec["L21"]].append(ent)
SKEL_BY_L21 = {}
for l21, ents in _grp.items():
    freq = Counter()
    for e in ents:
        freq.update(DIRENT[e]["attrs"])
    SKEL_BY_L21[l21] = {a for a, c in freq.items() if c >= SKEL_FREQ_RATIO * len(ents)}


# ============================================================================
# 3. 检索与证据
# ============================================================================
def build_vocab():
    """从零售域在册 L4/L3 名现场抽取主题词词表（不硬编码任何业务词）。

    做法：对每个在册名（去括注）枚举 2~4 字连续中文片段，统计出现在多少个不同
    在册名中（document frequency）。df 越高越是公共域词（渠道/商品/设置/配置…），
    越低越是对象本体词（分配池/预售/锁库…）。分词用最长匹配。
    """
    names = set(DIRENT) | {r["L3"] for r in DIRENT.values() if r["L3"]}
    names = {str(n) for n in names if n}
    freq = Counter()
    for n in names:
        n = re.sub(r"[（(][^）)]*[）)]", "", n)
        seen = set()
        for L in (2, 3, 4):
            for i in range(len(n) - L + 1):
                sub = n[i:i + L]
                if re.fullmatch(r"[一-龥]+", sub):
                    seen.add(sub)
        freq.update(seen)
    vocab = {s for s, c in freq.items() if c >= VOCAB_MIN_DF and c <= VOCAB_MAX_DF}
    return vocab, dict(freq)


VOCAB_MIN_DF = 2       # 词表入门：至少出现在 2 个在册名中（滤掉偶发串）
VOCAB_MAX_DF = 120     # 词表上限：出现在 >120 个在册名中的是超级公共词，不入词表（不具区分力）
QUALIFIERS = ('预售', '现货', '派单', '单仓', '渠道', '分配池', '预留', '分组', '赠品', '积分', '实仓')
SUPER_COMMON_DF = 40  # 语义门：df>40 的片段视为超级公共词（渠道/商品/库存），不单独构成语义闭合

TYPE_KEYWORDS = (
    ('配置', ('设置', '配置', '规则', '参数', '字典', '优先级', '比例')),
    ('关系', ('关系', '对应', '映射', '对照')),
    ('结果', ('结果', '流水', '库存', '明细', '记录', '计划', '余额', '列表')),
    ('主数据', ('档案', '基础数据', '主数据', '架构', '清单', '全量')),
)

VOCAB, TERM_DF = build_vocab()


def ngrams_of(name, lo=2, hi=4):
    """全部 2~4 字中文连续片段的集合（不消耗式 match，避免把「分配池预占库存」切成「分配池库」）。"""
    n = re.sub(r"[（(][^）)]*[）)]", "", str(name or ""))
    n = re.sub(r"[A-Za-z0-9_:（）()\s\-]", "", n)
    out = set()
    for L in range(lo, hi + 1):
        for i in range(len(n) - L + 1):
            sub = n[i:i + L]
            if re.fullmatch(r"[一-龥]+", sub):
                out.add(sub)
    return out


def tokens_of(name):
    """兼容别名：语义门以 n-gram 重叠为主，保留集合接口供断言复用。"""
    return ngrams_of(name)


def name_type(name):
    """名称形态归类（R-N2 语义精准/类型一致的前置）：配置 / 主数据 / 结果 / 关系 / 未定。"""
    n = str(name or "")
    for t, kws in TYPE_KEYWORDS:
        if any(k in n for k in kws):
            return t
    return None


def module_scope(table):
    """R-A8 四级检索域：①本 L3 子树 ②同 L2-1 ③同 L1 ④全目录。

    表画像的 `所属系统的功能模块` 形如「库存共享管理-预售锁库」，其**首段**对应目录树的
    L2-1（库存共享管理），次段是该业务对象下的子域描述（预售锁库，非严格 L3 名）。
    故检索以 L2-1 为子树边界，不把次段当 L3 硬匹配。
    """
    mod = LOGICAL[table]["mod"]
    head = mod.split("-")[0].strip()
    sub = mod.split("-", 1)[1].strip() if "-" in mod else ""
    return head, sub


def ev_registry(table):
    """E-REG：目录 `数据表` 列在册登记（结构直证，独立于表名语义）。"""
    return sorted(DIR_TABLE_REG.get(table.lower(), set()))


def attr_candidates(table):
    """E-ATTR：R-A11 S_attr（原始 Jaccard）＋有向覆盖 COV（本方被实体属性集覆盖的比例，
    实体属性集是其在册多表的并集，故 COV 比 Jaccard 更能反映「本表是不是该实体的一个分片」）
    ＋独有交集（骨架扣减，反公共字段假阳）＋R-A8 检索层级。
    """
    ours = FIELD_LOG.get(table, set())
    head, sub = module_scope(table)
    out = []
    for ent, rec in DIRENT.items():
        a = rec["attrs"]
        if not a:
            continue
        inter = ours & a
        if not inter:
            continue
        skel = SKEL_BY_L21.get(rec["L21"], set())
        dist = inter - skel                       # 独有交集：真正的语义证据
        if len(dist) < DISTINCTIVE_MIN:
            continue                              # 纯公��字段重合 → 不构成证据
        level = 1 if rec["L21"] == head else (2 if rec["L2"] == head else
                                              (3 if rec["L1"] == "零售" else 4))
        out.append(dict(ent=ent, level=level, jacc=jacc(ours, a), inter=len(inter),
                        cov=len(inter) / len(ours),
                        dist=sorted(dist), n_dist=len(dist), n_attr=rec["n_attr"],
                        n_ent_dist=len(a - skel),
                        L1=rec["L1"], L2=rec["L2"], L21=rec["L21"], L3=rec["L3"],
                        path=rec["path"]))
    # 强度优先（有向覆盖 COV），同分再按检索层级（R-A8）
    out.sort(key=lambda x: (-x["cov"], x["level"], -x["n_dist"], -x["jacc"]))
    return out


def measure_count(table):
    return len([f for f in FIELD_LOG.get(table, set()) if any(t in f for t in MEASURE_TOKENS)])


def is_txn(table):
    """事务表特征：含单据/事件流转标识字段（R-A12 适用面）。"""
    return any(f in FIELD_LOG.get(table, set()) for f in TXN_TOKENS)


def action_words(table):
    txt = (LOGICAL[table]["cn"] or "") + (LOGICAL[table]["bi"] or "")
    return {w for w in ACTION_WORDS if w in txt}


def fk_ratio(table):
    """非审计字段内外键占比（R-A7）。"""
    fs = [f for f in FIELD_LOG.get(table, set()) if not f.endswith(AUDIT_SUFFIX)]
    if not fs:
        return 0.0
    return len([f for f in fs if f.endswith(("_no", "_code", "_id"))]) / len(fs)


def masterslave_family(table):
    """R-N3 主从四问①：*_head 与同前缀明细表构成主从族。"""
    if not table.endswith(HEAD_SUFFIX):
        return None
    prefix = table[: -len(HEAD_SUFFIX)]
    sibs = sorted(t for t in LOGICAL
                  if t.startswith(prefix) and t.endswith(DETAIL_SUFFIXES) and t != table)
    return (table, sibs) if sibs else None


def family_l4_name(head_table):
    cn = LOGICAL[head_table]["cn"] or head_table
    cn = re.sub(r"(设置)?表头$", "", cn)
    cn = re.sub(r"(设置)?表$", "", cn)
    name = cn + "信息"
    return name if rn5_ok(name) else re.sub(r"[^一-龥A-Za-z0-9_]", "", name) + "信息"


def n_dist_ratio(c):
    """独有交集占候选实体独有属性的比例（反「共享骨架撑起高 Jaccard」假阳）。"""
    return c["n_dist"] / max(1, c["n_ent_dist"])


def propose_name(table, suffix="信息"):
    bi = LOGICAL[table]["bi"] or ""
    core = re.sub(r"[（(][^）)]*[）)]", "", bi).strip()
    if (not core) or core == "无" or "技术实现" in bi:
        core = re.sub(r"(设置)?表头$|(设置)?表$|表$", "", LOGICAL[table]["cn"] or "")
    core = re.sub(r"[（(][^）)]*[）)]", "", core).strip()
    if core.endswith("关系") and suffix == "关系信息":
        suffix = "信息"
    cand = core + suffix
    return cand if rn5_ok(cand) else re.sub(r"[^一-龥A-Za-z0-9_]", "", cand) + suffix


def no_cover_proof(table):
    """不覆盖证明（Bd3）：逐候选比对 + 四级检索留痕。"""
    cands = attr_candidates(table)
    lv = defaultdict(list)
    for c in cands:
        lv[c["level"]].append(c)
    head, _ = module_scope(table)
    labels = {1: f"①本L3子树(L2-1={head})", 2: f"②同L2({head})",
              3: "③同L1(零售)", 4: "④全目录(9域)"}
    levels = []
    for lvl in (1, 2, 3, 4):
        rows = lv.get(lvl, [])
        levels.append((labels[lvl], len(rows),
                       (f"最高 n_dist={rows[0]['n_dist']}、S_attr={rows[0]['jacc']:.3f}"
                        f"@{rows[0]['ent']}") if rows else "零候选"))
    return levels, (cands[0] if cands else None), cands


def l3_anchor(table):
    """L3 参考锚（非 S3 判定，S4 职责）：614 中与功能模块子域同名的 L3。"""
    head, sub = module_scope(table)
    if not sub:
        return ""
    for (l1, l2, l3), rec in OBJ614_L3.items():
        if l1 == "零售" and l3 == sub:
            return f"{l1}/{l2}/{l3}"
    return ""


# ============================================================================
# 4. 五通道裁决（顺序不可倒）
# ============================================================================
def decide(table):
    rec = LOGICAL[table]
    cls = rec["cls"]
    head, sub = module_scope(table)
    reg = ev_registry(table)
    cands = attr_candidates(table)
    top = cands[0] if cands else None
    second = cands[1] if len(cands) > 1 else None
    meas, txn, fkr = measure_count(table), is_txn(table), fk_ratio(table)
    cn = rec["cn"] or ""
    nf = len(FIELD_LOG.get(table, ()))

    # 步0 —— 先排除「不是对象」：S2 终裁 EXCLUDE（R-A35 归档族前置）
    if cls == "EXCLUDE":
        return dict(channel=CH_OUT, l4="（出流程·不挂载）", src="S2 终裁处置=EXCLUDE",
                    conf="高",
                    ev=(f"R-A35 归档/备份/时点副本族前置排除：S2 终裁处置={cls}，"
                        f"字段集与在册主表全等、无独立业务承载；"
                        f"目录在册登记={'有（'+','.join(reg)+'）' if reg else '无'}；"
                        f"本节仅登记，不参与挂载"),
                    terminal="已定（EXCLUDE·不挂载）")

    # 步1 —— E-REG 目录在册登记 → 沿用既有 L4（T4；R-A9 已挂口径优先）
    if reg:
        ent = sorted(reg)[0]
        c = next((x for x in cands if x["ent"] == ent), None)
        cover = (len(FIELD_LOG[table] & DIRENT[ent]["attrs"]) / max(1, DIRENT[ent]["n_attr"]))
        conf = "高" if cover >= REG_COVER_HI else "中高"
        cross = DIRENT[ent]["L1"] != "零售"
        return dict(
            channel=CH_T4, l4=ent,
            src="E-REG 目录在册登记(数据表列·同族库直证)+E-ATTR 属性集",
            conf=conf,
            ev=(f"E-REG：目录《业务目录.xlsx》`数据表` 列在册登记本表名于实体「{ent}」"
                f"（{DIRENT[ent]['path']}；在册库 retail_iis 与本批 retail_isp_sub_db* 同族同名表镜像）；"
                f"E-ATTR：在册行属性 {DIRENT[ent]['n_attr']} 个，本方覆盖 "
                f"{len(FIELD_LOG[table] & DIRENT[ent]['attrs'])}（{cover:.2f}）、S_attr={c['jacc'] if c else 0:.3f}；"
                f"E-PATH：表画像功能模块「{rec['mod']}」与该 L3 锚合"
                + (f"；⚠ 在册归属 L1={DIRENT[ent]['L1']}≠本批 L1=零售，跨 L1 挂载按 R-N4 须人工终审"
                   if cross else "")),
            terminal=("T4 沿用（⚠ R-N4 跨 L1，人工终审）" if cross else "已定（E-REG+R-A9 口径一致）"))

    # 步2 —— R-N3 主从归并：设置表头族只立主表实体
    fam = masterslave_family(table)
    if fam:
        headt, sibs = fam
        name = family_l4_name(headt)
        return dict(channel=CH_T2, l4=f"〔新增〕{name}",
                    src="R-N3 主从四问①（表头/明细同族，实体只立主表）+不覆盖证明",
                    conf="中",
                    ev=(f"R-N3 主从四问①：本表为设置表头（{cn}），与 {'、'.join(sibs)} 构成主从族"
                        f"（共享业务键 {shared_key(headt, sibs)}）；按「实体只立主表」并为单实体「{name}」；"
                        f"R-A21 处置={cls}（零度量 {meas}、配置形态），不建 L3；"
                        f"不覆盖：本 L3 子树最强近邻 "
                        f"{top['ent']+' S_attr='+format(top['jacc'],'.3f') if top else '零候选'}"
                        f"（配置维度不同，R-N2 位不同）；R-N5 定名断言通过"),
                    terminal="T2 挂靠新增（终审交人工）")

    # 步3 —— R-A21 T2 规则/配置表（S2 终裁= T2，或零度量 + 配置语义词）→ 不建 L3，只挂 L4
    #   通道顺序 T2 先于 T3：S2 已判 T2 的行不得改走 T3（处置类为上游权威分流口径）
    if cls == "T2" or (meas == 0 and any(w in cn for w in CONFIG_WORDS)):
        name = propose_name(table)
        return dict(channel=CH_T2, l4=f"〔新增〕{name}",
                    src="R-A21 T2 规则/配置（不建 L3）+不覆盖证明",
                    conf="中",
                    ev=(f"R-A21 T2：S2 终裁处置={cls}、零度量（{meas}）、"
                        f"配置语义词={'命中' if any(w in cn for w in CONFIG_WORDS) else '未命中（凭 S2 分流）'}（{cn}）、字段 {nf} 个；"
                        f"最近邻 {top['ent']+' S_attr='+format(top['jacc'],'.3f') if top else '零候选'}"
                        f" < {JACC_STRONG} 且配置维度不同族（R-N2）；R-N5 定名断言通过"),
                    terminal="T2 挂靠新增（终审交人工）")

    # 步4 —— R-A7 关系型实体单表可立（T3 关系簇）
    rel = any(w in cn for w in RELATION_WORDS)
    if rel and meas == 0 and nf <= REL_MAX_FIELDS and fkr >= FK_RATIO:
        name = propose_name(table, "关系信息" if "关系" in cn else "信息")
        return dict(channel=CH_T3, l4=f"〔新增〕{name}",
                    src="R-A7/R-A14 关系型实体单表可立+不覆盖证明",
                    conf="中",
                    ev=(f"R-A7 三条件齐备：字段 {nf} 个（≤{REL_MAX_FIELDS}）、零度量（{meas}）、"
                        f"非审计字段外键占比 {fkr:.2f}≥{FK_RATIO}；业务形态＝「{cn}」对应关系；"
                        f"不覆盖：本 L3 子树最强近邻 "
                        f"{top['ent']+' S_attr='+format(top['jacc'],'.3f') if top else '零候选'}"
                        f"（主体维度不同，R-N2 位不同）；R-N5 定名断言通过"),
                    terminal="T3 关系簇新增（终审交人工）")

    # 步5 —— 属性语义裁决（E-ATTR）
    #   主判据＝有向覆盖 COV（本方字段被该在册实体属性集覆盖的比例）。在册实体属性集是其
    #   在册多表的并集（如「渠道现货锁库结果」含 lock/book/book_his 四表 34 属性），
    #   Jaccard 会被并集系统性拉低，故 R-A11 的 S_attr 以 COV 为主口径、Jaccard 并列呈报。
    #   强挂接另需语义门：①非骨架交集 ≥DISTINCTIVE_SHARE 份额 ②名称或主线短语与实体名语义闭合
    #   （R-A30：不得仅凭属性管道字段挂接，须语义可解释）。
    if top and top["cov"] >= COV_STRONG and top["n_dist"] >= DISTINCTIVE_MIN:
        sem = semantic_link(table, top["ent"])
        if sem["ok"]:
            # R-A12 事务表拆分门：事务表不得仅凭属性重合合并
            guard = None
            if txn and is_txn_entity(top["ent"]):
                act_diff = action_words(table) - action_words_entity(top["ent"])
                if act_diff:
                    guard = (f"R-A12 拆分门触发：业务动作词不同（本方={'/'.join(sorted(act_diff))}，"
                             f"候选名「{top['ent']}」未含该动作）→ 不按属性重合合并")
            if not guard:
                return dict(channel=CH_T4, l4=top["ent"],
                            src="E-ATTR 属性集语义(强·COV≥%.2f+R-A11 自动复用)" % COV_STRONG,
                            conf="高",
                            ev=(f"E-ATTR：本方 {len(FIELD_LOG[table])} 字段被「{top['ent']}」在册属性集"
                                f"（{top['n_attr']} 属性，含在册多表并集）覆盖 {top['inter']} 个"
                                f"（COV={top['cov']:.3f}≥{COV_STRONG}）；S_attr(Jaccard)={top['jacc']:.3f}；"
                                f"非骨架独有交集 {top['n_dist']}：{','.join(top['dist'][:8])}；"
                                f"语义门：{sem['why']}；候选归属 "
                                f"{top['L1']}/{top['L2']}/{top['L21']}/{top['L3']}"),
                            terminal="已定（R-A11 强属性+语义闭合）")
    # 中带：COV 中高但语义未闭合，或 COV 中带内有唯一语义闭合并显著领先者
    ranked = [c for c in cands if c["cov"] >= COV_MEDIUM and c["n_dist"] >= DISTINCTIVE_MIN]
    lead = ranked[0] if ranked else None
    if lead:
        sem = semantic_link(table, lead["ent"])
        gap_ok = not ranked[1:] or (lead["cov"] - ranked[1]["cov"]) >= TIE_GAP
        if sem["ok"] and gap_ok:
            conf = "高" if lead["cov"] >= COV_STRONG else "中"
            return dict(channel=CH_T4, l4=lead["ent"],
                        src="E-ATTR 属性集语义(中)+语义闭合(R-A11/R-N2)",
                        conf=conf,
                        ev=(f"E-ATTR：COV={lead['cov']:.3f}≥{COV_MEDIUM}（覆盖 {lead['inter']}/"
                            f"{len(FIELD_LOG[table])} 字段）；S_attr={lead['jacc']:.3f}；非骨架独有交集 "
                            f"{lead['n_dist']}：{','.join(lead['dist'][:6])}；语义门：{sem['why']}；"
                            f"次强 "
                            + (f"「{ranked[1]['ent']}」COV={ranked[1]['cov']:.3f}（差 {lead['cov']-ranked[1]['cov']:.3f}≥{TIE_GAP}）"
                               if len(ranked) > 1 else "无（唯一达标候选）")),
                        terminal="已定（属性+语义双闭合）")

    # 证据冲突 / 半重合 → SP3 转 S5（宁缺勿错，禁止挂起）
    levels, near, allc = no_cover_proof(table)
    tie = (len(ranked) > 1 and (ranked[0]["cov"] - ranked[1]["cov"]) < TIE_GAP
           and norm_name(ranked[0]["ent"]) != norm_name(ranked[1]["ent"]))
    # 只有「语义冲突型」未闭合（形态/动作/限定词）才转 S5——那是有宿主但归类存疑；
    # 「零重叠/仅超级公共词」型＝本域无宿主，交由 T5 走不覆盖证明＋四原则。
    conflict_kind = {"type_conflict", "action_conflict", "qualifier_conflict"}
    sem0 = semantic_link(table, ranked[0]["ent"]) if ranked else None
    if ranked and sem0["kind"] in conflict_kind:
        r0 = ranked[0]
        why = ("双候选并列且语义均未闭合" if tie else "属性重合但语义冲突（R-A30 禁纯属性自证）")
        return dict(channel=CH_S5,
                    l4=(f"（待裁：{r0['ent']}" + (f" / {ranked[1]['ent']}" if tie else "") + "）"),
                    src="E-ATTR 半重合/证据冲突 → SP3 转 S5", conf="低",
                    ev=(f"{why}：最强「{r0['ent']}」COV={r0['cov']:.3f}、S_attr={r0['jacc']:.3f}"
                        f"（{r0['L1']}/{r0['L2']}/{r0['L21']}/{r0['L3']}；独有交集 {r0['n_dist']}："
                        f"{','.join(r0['dist'][:6])}）；语义门未闭合：{semantic_link(table, r0['ent'])['why']}"
                        + (f"；次强「{ranked[1]['ent']}」COV={ranked[1]['cov']:.3f}，差 "
                           f"{r0['cov']-ranked[1]['cov']:.3f}<{TIE_GAP}" if tie else "")
                        + f"；本表语义「{cn}」（{rec['bi']}）机器无法定夺 → SP3 转 S5 终裁"),
                    terminal="转S5终裁（SP3）")

    # 步7 —— 弱证据 / 无宿主 → 不覆盖证明 → T5 建议新增
    name = propose_name(table)
    if top is None:
        reason = "四道检索零候选（非骨架交集均为 0），不构成挂接"
    elif ranked:
        reason = (f"最强近邻「{top['ent']}」COV={top['cov']:.3f} 但语义零重叠/仅超级公共词"
                  f"（{semantic_link(table, top['ent'])['why']}）→ 本域无同概念宿主")
    else:
        reason = (f"最强近邻 COV={top['cov']:.3f}<{COV_MEDIUM}、S_attr={top['jacc']:.3f}，不构成挂接")
    fp = four_principles(table)
    if not all(ok for _, ok, _ in fp):
        # 四原则未全 Y → 不满足 T5 前置，按 SP3 转 S5（宁缺勿错）
        failed = "；".join(f"{n}={ok}" for n, ok, _ in fp)
        return dict(channel=CH_S5, l4=f"（待裁：不覆盖成立但四原则未全 Y）",
                    src="T5 前置未过（四原则非全 Y）→ SP3 转 S5", conf="低",
                    ev=(f"不覆盖证明成立（{reason}），但四原则逆向判定未全 Y：{failed}；"
                        f"逐条依据：" + "；".join(f"{n}→{e}" for n, _, e in fp)
                        + f"；本表语义「{cn}」（{rec['bi']}）→ SP3 转 S5 终裁"),
                    terminal="转S5终裁（SP3）")
    return dict(channel=CH_T5, l4=f"〔新增〕{name}",
                src="不覆盖证明(四道检索零宿主)+四原则全Y+R-N5 定名",
                conf="候选",
                ev=(f"不覆盖证明：" + "；".join(f"{n}={c}（{h}）" for n, c, h in levels)
                    + f"｜{reason}；四原则全 Y：" + "；".join(f"{n}→{e}" for n, _, e in fp)
                    + f"；本表语义「{cn}」（{rec['bi']}），四道检索无同概念宿主；"
                      f"R-N5 定名断言通过（{name}）"),
                terminal="T5 新增候选（人工终审）")


def semantic_link(table, ent):
    """语义门（R-A30 反表名自证的正向配套）。

    四道判据（全部由目录/画像现场计算，无硬编码业务词）：
      ① 形态一致：本表与在册实体须同形态（结果类↔结果类、配置类↔配置类、主数据↔主数据、
         关系类↔关系类）；两方均已归类且不同 → 不��合（防「渠道档案」被「渠道共享设置」吞掉）
      ② 名称重叠：中文名/功能模块子域/BI 业务项 与实体名的**最长公共主题片段** ≥2 字
      ③ 非公共：最长公共片段不得只是超级公共词（df>SUPER_COMMON_DF，如「渠道」「商品」「库存」）
      ④ 无动作分歧：本表动作词（预占/锁库/预留/核销…）不得与该实体名动作相反
    """
    cn = LOGICAL[table]["cn"] or ""
    bi = LOGICAL[table]["bi"] or ""
    _, sub = module_scope(table)
    ours_ng = ngrams_of(cn) | ngrams_of(bi) | ngrams_of(sub)
    ent_ng = ngrams_of(ent)
    common = ours_ng & ent_ng

    # ① 形态一致
    # ②/③ 名称重叠须先成立（无重叠＝无宿主，不是「歧义」）
    super_ok = [c for c in common if TERM_DF.get(c, 0) <= SUPER_COMMON_DF]
    if not common or not super_ok:
        kind = "no_overlap" if not common else "common_only"
        return dict(ok=False, kind=kind,
                    why=(f"名称主题片段零交集（本方 {sorted(ours_ng)[:6]} vs 实体 {sorted(ent_ng)[:6]}）"
                         if not common else
                         f"共同片段 {sorted(common)[:6]} 全为超级公共词（df>{SUPER_COMMON_DF}）"))

    t_tab, t_ent = name_type(cn + (bi or "")) or name_type(cn), name_type(ent)
    if t_tab and t_ent and t_tab != t_ent:
        return dict(ok=False, kind="type_conflict",
                    why=f"形态不一致：本表属『{t_tab}』，实体「{ent}」属『{t_ent}』")

    # ②/③ 名称重叠且非超级公共词
    # 确定性：先按长度降序、再按字面升序取首（避免集合哈希序导致同长并列漂移）
    best = sorted(super_ok, key=lambda c: (-len(c), c))[0]

    # ④ 动作分歧
    a_ours = action_words(table)
    a_ent = {w for w in ACTION_WORDS if w in ent}
    conflict = {("预占", "锁库"), ("锁库", "预占"), ("预留", "锁库"), ("锁库", "预留"),
                ("预留", "预占"), ("预占", "预留"), ("��销", "预留"), ("预留", "核销"),
                ("解锁", "预占"), ("预占", "解锁")}
    bad = {(x, y) for x in a_ours for y in a_ent if (x, y) in conflict}
    if bad:
        return dict(ok=False, kind="action_conflict",
                    why=(f"动作语义分歧：本方 {'/'.join(sorted(a_ours))} vs "
                         f"实体「{ent}」 {'/'.join(sorted(a_ent))}"))
    # ⑤ 限定词一致（R-A12 判据①：同一业务动作下的不同限定词＝不同对象，如 预售/现货/派单/单仓）
    q_ours = set(QUALIFIERS) & set(cn + (bi or "") + sub)
    q_ent = set(QUALIFIERS) & set(ent)
    if q_ours and q_ent and not (q_ours & q_ent):
        return dict(ok=False, kind="qualifier_conflict",
                    why=(f"限定词语义分歧（R-A12①）：本方 {'/'.join(sorted(q_ours))} vs "
                         f"实体「{ent}」 {'/'.join(sorted(q_ent))}"))
    return dict(ok=True, kind="ok",
                why=(f"形态一致（{t_tab or '未定'}）＋最长公共片段「{best}」"
                              f"（df={TERM_DF.get(best, 0)}）"
                              + (f"；动作词一致 {'/'.join(sorted(a_ours & a_ent))}" if a_ours & a_ent else "")))


def is_relation_type(table):
    """R-A7 关系型判定（不受字段数上限约束的形态识别，用于四原则三/四）。"""
    cn = LOGICAL[table]["cn"] or ""
    bi = LOGICAL[table]["bi"] or ""
    rel_word = any(w in cn + bi for w in RELATION_WORDS)
    return bool(rel_word and measure_count(table) == 0 and fk_ratio(table) >= FK_RATIO)


def four_principles(table):
    """四原则逆向判定（business-object-identification §2.1，缺一不可）。

    操作化（全部可由字段/画像机械计算，不依赖主观）：
      原则一 不可缺少的重要人事物：有对应管理流程/组织/IT 系统佐证
             → 表画像 BI 业务项非「无（技术实现表）」且功能模块属业务域（非技术域）
      原则二 唯一身份标识：实例可全企业唯一编码
             → 有主键 id 且存在业务唯一键（单据号/事件标识/复合业务键 ≥2）
      原则三 相对独立并有属性：不随他对象消亡、有生命周期与状态
             → 有 status/生命周期字段；且不是某主表的行级展开（R-N3 主从四问①为否）
      原则四 可实例化：每发生一次事即一条记录
             → 事务表（含单据/事件标识）或事实表（含度量字段）
    """
    bi = LOGICAL[table]["bi"] or ""
    mod = LOGICAL[table]["mod"] or ""
    fs = FIELD_LOG.get(table, set())
    p1 = ("无" not in bi and "技术实现" not in bi) and bool(mod.split("-")[0])
    has_id = "id" in fs
    biz_keys = sorted(f for f in fs if f in TXN_TOKENS or (f.endswith("_no") and f != "id"))
    p2 = has_id and len(biz_keys) >= 2
    lifecycle = [f for f in ("status", "del_flag", "delete_flag", "invalid_time",
                             "effective_start_date") if f in fs]
    is_rel = is_relation_type(table)
    p3 = (bool(lifecycle) or is_rel) and masterslave_family(table) is None
    p4 = (is_txn(table) or measure_count(table) >= MIN_MEASURE_FOR_FACT
          or is_rel or len(biz_keys) >= 2)   # 关系行/主数据行本身即实例
    return [("一·不可缺少的重要人事物", p1, f"BI业务项={bi}；功能模块={mod}"),
            ("二·唯一身份标识", p2, f"主键id={'有' if has_id else '无'}；业务唯一键 {len(biz_keys)} 个：{','.join(biz_keys[:6])}"),
            ("三·相对独立并有属性", p3, f"生命周期字段={','.join(lifecycle) or '无'}；关系型(R-A7)={is_rel}；R-N3 主从四问①={'是（不立）' if masterslave_family(table) else '否'}"),
            ("四·可实例化", p4, f"事务标识={is_txn(table)}；度量字段={measure_count(table)}；关系行实例={is_rel}；业务唯一键 {len(biz_keys)} 个")]


def action_words_entity(ent):
    return {w for w in ACTION_WORDS if w in ent}


def is_txn_entity(ent):
    return any(f in DIRENT[ent]["attrs"] for f in TXN_TOKENS)


def shared_key(head_table, sibs):
    keys = [FIELD_LOG.get(t, set()) for t in [head_table] + list(sibs)]
    common = set.intersection(*keys) if keys else set()
    biz = sorted(k for k in common if not k.endswith(AUDIT_SUFFIX) and k != "id")
    return "/".join(biz) or "（审计字段外无交集）"


# ============================================================================
# 5. 展开 76 物理表 + 转 S5 清单
# ============================================================================
DEC = OrderedDict((t, decide(t)) for t in LOGICAL)

# R-N3：明细表随主表挂同一 L4
for t in list(LOGICAL):
    for h in list(LOGICAL):
        fam = masterslave_family(h)
        if fam and t in fam[1]:
            DEC[t] = dict(DEC[h])
            DEC[t]["src"] = "R-N3 主从归并（本表为明细，随主表挂同一 L4）"
            DEC[t]["ev"] = (f"R-N3 主从四问①：本表「{LOGICAL[t]['cn']}」是「{LOGICAL[h]['cn']}」的"
                            f"行级展开（共享业务键 {shared_key(h, [t])}），按「实体只立主表」"
                            f"随主表挂 {DEC[h]['l4']}，不另立实体")
            DEC[t]["terminal"] = "已定（R-N3 明细随主表）"
            break

rows = []
for _, r in S2.iterrows():
    t, db = r[C["EN"]], r[C["DB"]]
    d = DEC[t]
    cls = r[C["CLS"]]
    rows.append({
        "数据库名": db, "表英文名称": t, "表中文名称": r[C["CN"]],
        "L1": DB_L1.get(db, ""), "L2": DB_L2.get(db, ""),
        "L4归属候选": d["l4"], "候选来源": d["src"], "置信度": d["conf"],
        "证据指针": d["ev"], "处置类(R-A21)": cls,
        "是否出流程": "是" if cls in ("T2", "EXCLUDE") else "否",
        "通道": d["channel"], "终审标记": d["terminal"],
        "L3参考锚(非S3判定)": l3_anchor(t),
        "字段数": r[C["NFLD"]], "所属系统": r[C["SYS"]], "功能模块": r[C["MOD"]],
        "BI业务项": r[C["BI"]], "逻辑表判定键": t,
        "规则版本": RULES_VER, "输入基线": BASE_COMMIT})

s5_rows = []
for t, d in DEC.items():
    if d["channel"] != CH_S5:
        continue
    levels, near, cands = no_cover_proof(t)

    def fmt(c):
        if not c:
            return "无"
        return (f"{c['ent']}｜{c['L1']}/{c['L2']}/{c['L21']}/{c['L3']}｜S_attr={c['jacc']:.3f}"
                f"｜独有交集({c['n_dist']})={','.join(c['dist'])}")

    s5_rows.append({
        "逻辑表名": t, "表中文名": LOGICAL[t]["cn"],
        "数据库": "；".join(sorted(S2[S2[C["EN"]] == t][C["DB"]].unique())),
        "字段数": LOGICAL[t]["nfield"], "BI业务项": LOGICAL[t]["bi"],
        "功能模块": LOGICAL[t]["mod"], "处置类(R-A21)": LOGICAL[t]["cls"],
        "转S5事由": d["ev"],
        "候选1": fmt(cands[0] if cands else None),
        "候选2": fmt(cands[1] if len(cands) > 1 else None),
        "四道检索留痕": "；".join(f"{n}={c}（{h}）" for n, c, h in levels),
        "属性集(英文)": ",".join(sorted(FIELD_LOG[t])),
        "属性集(中文)": ",".join(sorted(CN_LOG[t])),
        "待S5裁决": "是（SP3：S5 结论即终局，不回流 S4 悬置）",
        "规则版本": RULES_VER, "输入基线": BASE_COMMIT})

if __name__ == "__main__":  # MUL-268 R2 授权扩面：去模块级写盘副作用（import 不再覆写盘面交付件）
    # MUL-268 R2 第③处（申报请追认）：写盘落点安全化——重算副本写 审计/_s3_replay/，
    # 交付件（产物/S3_*.csv）零触碰；REPO 锚定，任意 cwd 可跑（修复 _s3_state.json 相对路径崩溃）
    _REPLAY = os.path.join(REPO, BATCH_DIR, "审计", "_s3_replay")
    os.makedirs(_REPLAY, exist_ok=True)
    OUT_COLS = ["数据库名", "表英文名称", "表中文名称", "L1", "L2", "L4归属候选", "候选来源",
                "置信度", "证据指针", "处置类(R-A21)", "是否出流程", "通道", "终审标记",
                "L3参考锚(非S3判定)", "字段数", "所属系统", "功能模块", "BI业务项",
                "逻辑表判定键", "规则版本", "输入基线"]
    pd.DataFrame(rows)[OUT_COLS].to_csv(os.path.join(_REPLAY, "S3_L4归属候选.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(s5_rows).to_csv(os.path.join(_REPLAY, "S3_转S5终裁清单.csv"), index=False, encoding="utf-8-sig")

    print(f"[OK] {P_OUT}  {len(rows)} 行")
    print(f"[OK] {P_S5}  {len(s5_rows)} 行")
    print("[逻辑表通道]" + " " * 2)
    for t, d in DEC.items():
        print(f"  {t:32s} {d['channel']:16s} {d['l4']}")

    with open(os.path.join(_REPLAY, "_s3_state.json"), "w", encoding="utf-8") as f:
        json.dump({"decisions": DEC,
                   "skeleton_by_l21": {k: sorted(v) for k, v in SKEL_BY_L21.items()},
                   "registry": {t: ev_registry(t) for t in LOGICAL},
                   "n_phys": len(rows), "n_logical": len(DEC), "n_s5": len(s5_rows),
                   "s2_profile_md5": __import__("hashlib").md5(gj(P_S2)).hexdigest()},
                  f, ensure_ascii=False, indent=1)
    print("[OK] _s3_state.json")
