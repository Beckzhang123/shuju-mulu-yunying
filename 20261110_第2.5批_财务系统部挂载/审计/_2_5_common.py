#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 财务系统部 14库375表 · S2→S8 共享库（logic-modeler MUL-286）

规则版本：K16@8fea29c（R-A21/R-A41/R-A45/R-A42/R-A40/R-N1/R-N3/R-N11/R-N12/R-N14/R-N20/R-N21/R-N28/R-N31）
SP 锚：@3ab0dfe（SP1/SP2/SP3/SP4/SP5/SP6）

统一口径（全站共用，改这里即改全链）：
  1) 输入一律走 git show <commit>:<path>（R-U17），禁读工作树，防竞态。
  2) 表集合＝S0_域剖面分派表.csv v2（faa01ef）的 375 行 (库,表) 键集，1:1 不增不减。
  3) 字段面＝S1_注释补全.csv（5903c49）6,097 行按 (库,表) 聚合（输入 6,212 行 − 115 组重复字段行）。
  4) 终裁处置＝R-A45 字段面三分（复用 20261110_C维持199_RA45重判 的分类器，逐表现算，禁沿用切片）。
"""
import collections
import csv
import io
import os
import re
import subprocess

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.5批_财务系统部挂载"
P_S0 = f"{BATCH}/产物/S0_域剖面分派表.csv"
P_S0D = f"{BATCH}/产物/S0_域级剖析.csv"
P_S1 = f"{BATCH}/产物/S1_注释补全.csv"
P_IN = f"{BATCH}/输入/需要挂载的表20261109_第2.5批.xlsx"
P_REG4 = "04_知识/平台四目录/业务目录.xlsx"
P_REG3 = "04_知识/平台四目录/业务对象20261105.xlsx"
P_IDX = "04_知识/域上下文包/index/财务管理_L4索引.csv"
P_RULES = "05_技能底稿/命名治理规则.md"

# 输入基线（P1 固定；派发单 ③ 写 8fea29c，实测 S1 于 5903c49 入库、分派表 v2 于 faa01ef 入库，
# 二者均为 8fea29c 的后继且内容为「S0 增量 v2」与「S1 交付」，不改变本单输入语义——见审计说明 §基线）
C_S0 = "faa01ef"
C_S1 = "5903c49"
C_ENV = "8fea29c"


def git_bytes(spec):
    """git show <commit>:<path> → bytes；失败即中止（禁回退工作树）。"""
    commit, path = spec
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"[ABORT] git show {commit}:{path} 失败：{r.stderr.decode()[:200]}")
    return r.stdout


def git_rows(spec):
    text = git_bytes(spec).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def md5_bytes(b):
    import hashlib
    return hashlib.md5(b).hexdigest()


def load_s0():
    """S0 v2 分派表 375 行，按 (库,表) 保序。"""
    rows = git_rows((C_S0, P_S0))
    assert len(rows) == 375, f"S0 行数 {len(rows)} != 375"
    keys = [(r["数据库名"], r["表英文名称"]) for r in rows]
    assert len(set(keys)) == 375, "S0 (库,表) 键集非 1:1"
    return rows


def load_s0_domain():
    """S0 域级剖析 14 行：库 → 所属系统 等。"""
    return {r["数据库名"]: r for r in git_rows((C_S0, P_S0D))}


def load_s1():
    """S1 注释补全 → { (库,表): [ (字段英文名, 字段中名, 补全来源), ... ] }，保序去重。"""
    rows = git_rows((C_S1, P_S1))
    assert len(rows) == 6097, f"S1 行数 {len(rows)} != 6097"
    tab = collections.OrderedDict()
    seen = collections.defaultdict(set)
    for r in rows:
        k = (r["数据库名"], r["表名"])
        p = (r["字段英文名"], r["字段中名"])
        if p in seen[k]:
            continue
        seen[k].add(p)
        tab.setdefault(k, []).append({
            "en": r["字段英文名"], "cn": r["字段中名"],
            "src": r["补全来源"], "orig": r["原字段中名"],
            "ds": r["数据源名称"],
        })
    return tab


def ds_of(fields):
    """表的数据源名称：取该表首行（同表恒同源，S1 逐行保留原值）。"""
    return fields[0]["ds"] if fields else ""


def load_l4_index():
    """域上下文包 财务管理 L4 索引：L3 → [L4...]，及 L2 → [L3...]。"""
    rows = git_rows(("HEAD", P_IDX))
    by_l3 = collections.defaultdict(list)
    l3_of_l2 = collections.defaultdict(list)
    for r in rows:
        l3 = r["L3业务对象"].split("/")[-1]
        by_l3[l3].append({"l4": r["L4逻辑实体"], "n": int(r["L5属性数"]),
                          "l2": r["L2数据主题"], "l3": l3})
        if l3 not in l3_of_l2[r["L2数据主题"]]:
            l3_of_l2[r["L2数据主题"]].append(l3)
    return by_l3, l3_of_l2


def load_l3_register():
    """614 权威源 L3 名集 + 所属 L1/L2（R-N20：L3=路径末段，此处直接取表列）。"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, P_REG3), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        n = (r[6] or "").strip()
        if n:
            out[n] = ((r[0] or "").strip(), (r[2] or "").strip())
    wb.close()
    return out


# ── 字段面骨架判定（表画像/属性归属共用） ────────────────────────────────
AUDIT_FIELD = re.compile(
    r"^(ID|UUID|TENANT_?ID|SYSID|OBJID|BUSINESSID|SYNCHTS|TS|PUBTS|DR|"
    r"CREATE_?USER|CREATE_?TIME|UPDATE_?USER|UPDATE_?TIME|MODIFY_?USER|MODIFY_?TIME|"
    r"MODIFIER|CREATOR|CREATIONTIME|MODIFIEDTIME|CREATETM|CREATETIME|MODITIME|MODIUSER|"
    r"CREATEUSER|DEL_?FLAG|DELETE_?FLAG|DELFLAG|SORT_NO|SORT|VERSION_NUMBER|VERSION_NO)$", re.I)
CN_SKELETON = {"主键", "主键ID", "ID", "创建人", "创建时间", "修改人", "修改时间", "更新时间",
               "创建者", "更新者", "删除标志", "状态", "备注", "排序", "版本号", "租户ID",
               "是否删除", "创建部门", "最后修改时间", "最后修改人"}


def is_skeleton(f):
    """骨架字段：审计列/主键/排序/备注——不承载实体身份证据（不进 L4 打分）。"""
    en, cn = f["en"], (f["cn"] or "")
    if AUDIT_FIELD.match(en):
        return True
    if cn.strip() in CN_SKELETON:
        return True
    return False


def biz_fields(fields):
    return [f for f in fields if not is_skeleton(f)]


# ── R-A45 分类器（复用 C维持199 重判件，逐表现算） ──────────────────────
_RA45 = None


def ra45():
    global _RA45
    if _RA45 is None:
        import importlib.util
        p = os.path.join(REPO, "20261110_C维持199_RA45重判/审计/R-A45重判_执行脚本.py")
        spec = importlib.util.spec_from_file_location("ra45", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _RA45 = m
    return _RA45


def classify_table(cn, tbl, fields):
    """R-A45 字段面三分 → (处置类, 定性依据, 是否名称召回, 字段面统计)。"""
    m = ra45()
    cols = [(f["en"], f["cn"]) for f in fields if not AUDIT_FIELD.match(f["en"] or "")]
    recall = bool(m.T1_RECALL_EN.search(str(tbl)) or m.T1_RECALL_CN.search(str(cn)))
    cls, ev = m.classify(cn, tbl, cols)
    stat = {
        "字段面列数": len(cols),
        "业务主体键": len(m.SUBJ_HIT(cols)),
        "行级事项键": len(m.ITEM_HIT(cols)),
        "金额度量": len(m.AMT_HIT(cols)),
    }
    return cls, ev, recall, stat


def derive_nonbiz(cls):
    """R-A21b 派生列：EXCLUDE→是，其余→否。"""
    return "是" if cls == "EXCLUDE" else "否"


SNAP = re.compile(r"(_his|_history|_snap|_backup|_bk\d{6,8}|_\d{8}|_\d{4}\d{2}\d{2})$", re.I)


def is_snapshot(tbl):
    """R-A42 时点副本族：各自成行、挂主表同一 L4，不另立实体。"""
    return bool(SNAP.search(str(tbl)))


# ── S0 打回台账（SP4 打回权）：S0 的库级 L2 归属对本表过粗时，登记打回，不在下游静默改 L2 ──
# 判定：表的语义路由指向的 L3 不在 S0 给的 L2 池内，且该 L3 属另一 L2。
# 处置：本表 L2 按 S0 现状保留（不静默改写），L3 承认为「待 S0 复核」，实体归属由 S5 按证据裁定
# 并在交付说明逐条披露；打回单由 catalog-lead 派发 S0 增量（SP4 经 lead 派发）。
S0_PUSHBACK = {
    "retail_sspay": {
        "S0判定": "应收管理",
        "证据": "20 表全判应收管理，但其中组织/岗位/权限/模块/授权类 14 表语义指向 财务主数据/"
                "财务结算基础信息（财务公共资源系统承载的是组织与权限主数据，非应收单据）",
        "打回层级": "S0（域剖面 L2 归属）",
        "本批处置": "L2 按 S0 保留；L3 记为「待 S0 复核」，实体归属另按字段面证据判",
    },
}
