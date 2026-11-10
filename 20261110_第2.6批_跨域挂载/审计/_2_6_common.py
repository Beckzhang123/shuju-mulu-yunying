#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 跨域34库434表 · S5→S8 共享库（logic-modeler MUL-299）

规则版本：K16@8fea29c（派发单 ② 指定）＋后继新增条款实查 HEAD（R-N34/R-N35/R-A60/R-A61/R-N36）
SP 锚：@3ab0dfe（SP1/SP2/SP3/SP4/SP5/SP6）＋SP7 死线收敛

统一口径（全站共用，改这里即改全链）：
  1) 输入一律走 `git show <commit>:<path>`（R-U17），禁读工作树；各输入按「实际落库提交」逐件 pin，
     并在自证件里逐条登记 pin 值与 md5，防竞态（P1 教训：派发基线 8fea29c 早于四件上游产物入库）。
  2) 表集合＝S4_L3判定.csv 434 行（库,表）键集，1:1 不增不减。
  3) 字段面＝S1_注释补全.csv 5,725 行按 (库,表) 聚合（含 3 处「表级占位」行，字段面未采集）。
  4) 终裁处置＝S2 承接（R-A41 唯一入口），本席不重判 S2。
"""
import collections
import csv
import hashlib
import io
import os
import re
import subprocess

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.6批_跨域挂载"
DELIVER = "20261109_三批两模板交付_20261110"

P_S1 = f"{BATCH}/产物/S1_注释补全.csv"
P_S2 = f"{BATCH}/产物/S2_表画像.csv"
P_S3 = f"{BATCH}/产物/S3_L4归属候选.csv"
P_S4 = f"{BATCH}/产物/S4_L3判定.csv"
P_T5 = f"{BATCH}/产物/S4_T5候选清单.csv"
P_S5L = f"{BATCH}/产物/S4_转S5终裁清单.csv"
P_INH = f"{BATCH}/审计/S4_继承面_前批对照.csv"
P_DUPNAME = f"{BATCH}/审计/预检_同名跨库详单.csv"
P_REG4 = "04_知识/平台四目录/业务目录.xlsx"
P_REG3 = "04_知识/平台四目录/业务对象20261105.xlsx"
P_RULES = "05_技能底稿/命名治理规则.md"

# ── 输入基线（P1 防竞态）──
# 派发单 ③ 写 commit 8fea29c，但四件上游产物**均在该提交之后入库**（8fea29c 上这些路径不存在）。
# 本席按「实际落库提交」逐件 pin：`git log -1 --format=%h -- <path>` 解析，值随每件最后一次入库提交走。
# pin 结果逐件写进自证件（pin 提交 + blob md5 + 工作区 md5 异源比对），交付评论同列，便于复核时复现。
BASELINE_DISPATCH = "8fea29c"   # 派发单 ③ 写的输入基线（登记时不覆盖，仅作差异披露）
RULE_ANCHOR_HEAD = "a284e0c"    # 开局时规则正本实查 HEAD（派发单 ② K16@8fea29c 的后继）

_OVERRIDE_PIN = {}              # 可注入固定 pin（复跑复现用），默认动态解析


def _resolve_pin(path):
    if path in _OVERRIDE_PIN:
        return _OVERRIDE_PIN[path]
    r = subprocess.run(["git", "log", "-1", "--format=%h", "--", path],
                       cwd=REPO, capture_output=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit(f"[ABORT] 解析 {path} 的 pin 失败")
    return r.stdout.decode().strip()


PIN = {p: _resolve_pin(p) for p in (P_S1, P_S2, P_S3, P_S4, P_T5, P_S5L, P_INH, P_DUPNAME)}

BATCH_N = 434
S1_ROWS = 5725


def git_bytes(path, commit="HEAD"):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"[ABORT] git show {commit}:{path} 失败：{r.stderr.decode()[:300]}")
    return r.stdout


def md5(b):
    return hashlib.md5(b).hexdigest()


def git_rows(path, commit=None):
    commit = commit or PIN.get(path, "HEAD")
    text = git_bytes(path, commit).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def load_all():
    """装载并强校验行数；返回各件行数摘要供自证件。"""
    d = {}
    d["s1"] = git_rows(P_S1)
    assert len(d["s1"]) == S1_ROWS, f"S1 行数 {len(d['s1'])} != {S1_ROWS}"
    for k, p in [("s2", P_S2), ("s3", P_S3), ("s4", P_S4)]:
        d[k] = git_rows(p)
        assert len(d[k]) == BATCH_N, f"{k} 行数 {len(d[k])} != {BATCH_N}"
    d["t5"] = git_rows(P_T5)
    d["s5list"] = git_rows(P_S5L)
    d["inh"] = git_rows(P_INH)
    d["dupname"] = git_rows(P_DUPNAME)
    return d


def pin_manifest():
    """逐输入件登记 (路径, pin, md5, 行数) —— 自证件用，异源校验：磁盘 git blob vs 工作区文件。"""
    out = []
    for p, c in PIN.items():
        b = git_bytes(p, c)
        wpath = os.path.join(REPO, p)
        wmd5 = md5(open(wpath, "rb").read()) if os.path.exists(wpath) else ""
        out.append({"输入件": p.split("/")[-1], "pin提交": c, "blob_md5": md5(b),
                    "工作区md5": wmd5, "一致": "是" if md5(b) == wmd5 else "否",
                    "行数": max(0, b.decode("utf-8-sig").count("\n"))})
    return out


# ── 字段面骨架判定（全站共用） ────────────────────────────────────────────
AUDIT = re.compile(
    r"(^id$|^id_|_id$|create|update|modify|insert|delet|operator|creator|updater|version|tenant|"
    r"remark|备注|创建|修改|更新|录入|制单|审核人|删除|(时间|日期)$|_time$|_date$|_dt$|_at$|"
    r"is_?del|del_?flag|^(is_|是否)|status|状态$|enable|排序|^sort|^seq|序号|^pk_|uuid|guid|time_seq)", re.I)
GENATTR = re.compile(
    r"(名称|编码|编号|代码|备注|描述|类型|状态|序号|排序|说明|简称|全称|标志|标识|层级|"
    r"^name$|^code$|^no$|_no$|number|type|status|remark|desc|sort|^seq$|^order$|value|"
    r"^key$|^flag$|level|^id$|^sn$|^title$)", re.I)
METRIC = re.compile(r"(amount|amt|price|cost|qty|quantity|count|cnt|num|total|sum|rate|ratio|"
                    r"pct|percent|score|fee|money|金额|数量|价格|成本|比率|占比|率$|数$|额$|折扣|扣率)", re.I)
NATKEY = re.compile(r"((^|_)(code|no|number|sn|key)$|编码$|编号$|单号$|代码$|码$|^code|_no$)", re.I)
PLACEHOLDER = re.compile(r"^[\s~\-—._]*$")


def load_fields(s1_rows):
    """S1 → {(库,表): [ {en, cn, cn_src, orig, src, nl} ]} 保序去重。"""
    tab = collections.OrderedDict()
    seen = collections.defaultdict(set)
    for r in s1_rows:
        k = (r["库名"], r["表名"])
        en = r["字段英文名"] or ""
        cn = (r["字段中名补全"] or "").strip() or (r["字段中名"] or "").strip()
        if (en, cn) in seen[k]:
            continue
        seen[k].add((en, cn))
        tab.setdefault(k, []).append({
            "en": en, "cn": cn, "orig": (r["字段中名"] or "").strip(),
            "src": r["补全来源"] or "", "nl": (r["表中文名"] or "").strip(),
        })
    return tab


def is_skeleton(f):
    return bool(AUDIT.search(f["en"] or "") or AUDIT.search(f["cn"] or ""))


def is_discr(a):
    """判别性属性：非通用词根、非审计/状态。"""
    return bool(str(a or "").strip()) and not GENATTR.search(str(a)) and not AUDIT.search(str(a))


def biz_fields(fs):
    return [f for f in fs if not is_skeleton(f)]


def bg(s):
    z = re.sub(r"[^一-龥a-z0-9]", "", str(s or "").lower())
    return {z[i:i + 2] for i in range(len(z) - 1)} if len(z) >= 2 else ({z} if z else set())


def nz(s):
    return re.sub(r"[^一-龥a-z0-9]", "", str(s or "").lower())


def name_sim(a, b):
    import difflib
    a = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(a or ""))
    b = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(b or ""))
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def strip_comment(nm):
    """R-N6② 剥注释（仅比对/净化用）。"""
    s = re.sub(r"[（(].*?[)）]", "", str(nm or ""))
    s = re.split(r"[：:]", s)[0]
    s = re.split(r"[，,]", s)[0]
    return s.strip()


def core_name(nm):
    """名称主干：剥括注 + 剥通用尾缀（用于在册同名/同构比对）。"""
    n = strip_comment(nm)
    n = re.sub(r"(信息表|数据表|明细表|主表|子表|配置表|记录表|历史表|表)$", "", n)
    n = re.sub(r"(信息|明细|汇总|配置|记录|单据|清单|档案)$", "", n)
    return n.strip()


NAME_OK = re.compile(r"^[一-龥A-Za-z0-9_]+$")


def l5_suffix(en, cn):
    rules = [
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
    for pat, suf in rules:
        if re.search(pat, en or ""):
            return suf
    for suf, pat in [("编号", r"(编号|ID|号)"), ("代码", r"(代码|编码|代号)"), ("名称", r"名称"),
                     ("金额", r"(金额|额|余额|合计)"), ("日期", r"(日期|时间)"), ("数量", r"(数量|个数)"),
                     ("率", r"(率|比例|比率)"), ("标志", r"(标志|标识|是否)"), ("顺序", r"(顺序|序号|排序)"),
                     ("内容", r"(备注|说明|描述|内容|地址|链接)")]:
        if re.search(pat, cn or ""):
            return suf
    return "内容"


def l4_name(cn, tbl):
    """L4 名＝主题词+后缀（R-N5 字符集白名单；不以「表」结尾；2–8 字口径见 S5 断言）。"""
    base = re.sub(r"[（(].*?[)）]", "", str(cn or "")).strip()
    if not re.search(r"[一-龥]", re.sub(r"(信息表|数据表|主表|表|信息|数据)", "", base)):
        base = "业务对象"
    base = re.sub(r"[^一-龥A-Za-z0-9_]", "", base)
    base = re.sub(r"(_\d+)+$", "", base)
    base = re.sub(r"^(bip|sys|tbl|ods|bi|sb)(?=[一-龥])", "", base)
    base = re.sub(r"(信息表|数据表|主表|表)$", "", base).strip() or "业务对象"
    base = base[:28]
    if base.endswith(("信息", "明细", "汇总", "配置", "记录", "单据", "清单", "档案")):
        return base
    return base + "信息"


# ── 在册目录装载 ──────────────────────────────────────────────────────────
def load_register3():
    """614 权威源 L3：{名: {l1,l2,dfn,desc}}。"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, P_REG3), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        n = (r[6] or "").strip()
        if n:
            out[n] = {"l1": (r[0] or "").strip(), "l2": (r[2] or "").strip(),
                      "desc": (r[1] or "").strip(), "dfn": (r[8] or "").strip()}
    wb.close()
    return out


def load_register4():
    """业务目录：L4 实体 → 属性面/路径；以及 (库,表) → L4 集合（在册物理映射）。"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    L4 = collections.OrderedDict()
    tblmap = collections.defaultdict(set)
    for r in ws.iter_rows(min_row=2, values_only=True):
        path, l4n, l5, l5en, db, tb = r[0], r[1], r[3], r[8], r[22], r[24]
        if not path or not l4n:
            continue
        seg = [x for x in str(path).split("/") if x and x != "业务数据目录"]
        if len(seg) < 3:
            continue
        nm = str(l4n).strip()
        d = L4.setdefault(nm, {"l1": seg[0], "l2": seg[1], "l3": seg[-1],
                               "cn": set(), "en": set(), "paths": set()})
        if l5:
            d["cn"].add(str(l5).strip())
        if l5en:
            d["en"].add(str(l5en).strip())
        d["paths"].add("/".join(seg))
        if db and tb:
            tblmap[(str(db).strip().lower(), str(tb).strip().lower())].add(nm)
    wb.close()
    # L5 名全集（R-N21 三段查重口径）
    reg5 = set()
    reg5_en = set()
    for d in L4.values():
        reg5 |= d["cn"]
        reg5_en |= d["en"]
    return L4, tblmap, reg5, reg5_en


def build_l4_order(L4):
    """L4 属性名 df（跨实体出现次数）→ IDF 权重。"""
    df = collections.Counter()
    for d in L4.values():
        for a in d["cn"]:
            if a:
                df[a] += 1
    n = max(len(L4), 1)

    def idf(a):
        d = df.get(a, 0)
        return 2.0 if d <= 0 else max(0.1, min(2.0, 2.0 * (n / (d + n))))

    return df, idf
