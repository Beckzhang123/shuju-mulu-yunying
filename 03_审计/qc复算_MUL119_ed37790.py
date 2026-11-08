#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-119 / S9修复3 增量复检复算脚本（qc-auditor 独立取证，非交付席）

被检面：ed37790（基线 2d89806；④ 回退目标 3fde86b）
裁定口径：只核 A/B 两项 delta + 零旁损；已 PASS 的 3fde86b 面承接既有裁定。
所有数字现场从 git 与字段源重算，不引用交付席断言结果。

用法：
    python3 03_审计/qc复算_MUL119_ed37790.py            # 打印摘要
    python3 03_审计/qc复算_MUL119_ed37790.py --out ...  # 另写抽检记录 CSV
"""
import argparse
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

import openpyxl

REPO = os.environ.get("QC_REPO", "/home/knodo/catalog-workspace")
D = "20261109_C维持199表全流程"
ED, BASE, PREV = "ed37790", "2d89806", "3fde86b"
ART = {
    "①": f"{D}/产物/四模板/①数据资产盘点_输入_C维持199.xlsx",
    "②": f"{D}/产物/四模板/②L3变更申请_C维持199.xlsx",
    "③": f"{D}/产物/四模板/③L4L5变更申请_C维持199.xlsx",
    "④": f"{D}/产物/四模板/④业务表挂载目录输入_C维持199.xlsx",
    "⑤": f"{D}/产物/四模板/⑤逻辑实体导入_L4新增_C维持199.xlsx",
    "暂缓": f"{D}/产物/暂缓清单_C维持199.csv",
}
CLAIM_MD5 = {
    "①": "a10b44144d9a564c1535eab5fddd8ddb",
    "②": "013eddb48b4901e9b0e313508292b2dc",
    "③": "7d5761ac533240c9267fbbdef7d0f6d7",
    "④": "122768896f693f633993a6442c581552",
    "⑤": "4419ff9772d44905731ddce131551859",
    "暂缓": "4b60a76d3670465ddccd6aa45cf4e781",
}
REC = []


def run(*args):
    return subprocess.run(args, cwd=REPO, capture_output=True, check=True).stdout


def git_blob(commit, path):
    return run("git", "show", f"{commit}:{path}")


def md5(b):
    return hashlib.md5(b).hexdigest()


def add(idx, item, expect, actual, ok, basis=""):
    REC.append({
        "编号": idx,
        "检查项": item,
        "结论": "PASS" if ok else "FAIL",
        "期望": expect,
        "实测": actual,
        "依据": basis,
    })


def empty(v):
    return v is None or str(v).strip() == ""


def parse_src(v):
    m = re.match(r"^来源\s+([^.\s]+)\.(.+)$", str(v).strip())
    return (m.group(1), m.group(2)) if m else (None, None)


def load_sheet(path, sheet=None):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    wb.close()
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ns = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="qc_mul119_")
    local = {}
    for name, rel in ART.items():
        for c in (ED, BASE, PREV):
            p = os.path.join(tmp, c + "_" + name + (".xlsx" if name != "暂缓" else ".csv"))
            with open(p, "wb") as f:
                f.write(git_blob(c, rel))
            local[(c, name)] = p

    # ---------- A0 开检 ----------
    ok_commits = True
    for c in (ED, BASE, PREV):
        try:
            run("git", "cat-file", "-e", f"{c}^{{commit}}")
        except subprocess.CalledProcessError:
            ok_commits = False
    add("A0-1", "被检/基线/回退目标 commit 在本容器可独立取证",
        f"{ED}/{BASE}/{PREV} 均 cat-file -e 通过", "均存在", ok_commits, "git cat-file -e")

    head = run("git", "rev-parse", "HEAD").decode().strip()
    is_anc = subprocess.run(["git", "merge-base", "--is-ancestor", ED, "HEAD"], cwd=REPO).returncode == 0
    later_touch = run("git", "diff", "--name-only", "-z", f"{ED}..HEAD", "--", D + "/")
    later_touch = [p for p in later_touch.decode().split("\0") if p.strip()]
    add("A0-2", "被检 commit 已进 HEAD 历史且被检面未被后续提交触及",
        f"{ED} ⊂ HEAD 祖先；{ED}..HEAD 对 {D}/ 改动 0",
        f"ancestor={is_anc} / 后续触及 {len(later_touch)} 件 / HEAD={head[:7]}",
        is_anc and not later_touch, "git merge-base --is-ancestor + git diff --name-only")

    changed = [p for p in run("git", "show", "-z", "--name-only", "--format=", ED).decode().split("\0") if p.strip()]
    inside = [p for p in changed if p.startswith(D + "/")]
    add("A0-3", "被检 commit 变更文件全部在任务夹内（越界=0）",
        f"全部 ⊂ {D}/", f"{len(changed)} 件 / 夹内 {len(inside)} / 越界 {len(changed)-len(inside)}",
        len(changed) == len(inside) == 7, "git show --name-only --format= ed37790")

    md5s = {k: md5(git_blob(ED, ART[k])) for k in ART}
    md5_ok = all(md5s[k] == CLAIM_MD5[k] for k in ART)
    add("A0-4", "五件+暂缓 md5 与交付评论清单一致", CLAIM_MD5, md5s, md5_ok, "git show ed37790:<path> | md5")

    # ---------- A：④ 整件回退 ----------
    f_ed = load_sheet(local[(ED, "④")], "字段信息")
    t_ed = load_sheet(local[(ED, "④")], "表基本信息")
    f_prev = load_sheet(local[(PREV, "④")], "字段信息")
    t_prev = load_sheet(local[(PREV, "④")], "表基本信息")
    f_base = load_sheet(local[(BASE, "④")], "字段信息")

    add("A-1", "④[字段信息] 列数", 6, len(f_ed[0]), len(f_ed[0]) == 6, "openpyxl max_column")
    off4 = load_sheet(os.path.join(REPO, "04_知识/官方模板原件/业务表挂载目录输入模版.xlsx"), "字段信息")
    add("A-2", "④[字段信息] 表头逐字 == 官方 6 列", off4[0], f_ed[0], off4[0] == f_ed[0], "官方模板原件")

    d = f_ed[1:]
    types = Counter(r[2] for r in d)
    add("A-3", "④ 字段类型 5,627/5,627 =「未知」、空值 0、oracle/mysql 残留 0",
        {"未知": 5627}, dict(types), types == {"未知": 5627},
        "值域统计 + oracle/mysql 残留 = %d" % sum(1 for r in d if str(r[2]).lower() in ("oracle", "mysql")))
    add("A-4", "④ 表 142 / 字段 5,627；(所属表名,字段名) 唯一 5,627/5,627",
        "142/5627, unique 5627", f"{len(t_ed)-1}/{len(d)}, unique {len(set((r[0],r[1]) for r in d))}",
        len(t_ed) - 1 == 142 and len(d) == 5627 and len(set((r[0], r[1]) for r in d)) == 5627,
        "表基本信息行数 + 字段信息键唯一性")
    add("A-5", "④[表基本信息] 12 列 142 行", "142行/12列",
        f"{len(t_ed)-1}行/{len(t_ed[0])}列",
        len(t_ed) - 1 == 142 and len(t_ed[0]) == 12, "openpyxl dims")

    tdiff = sum(1 for i in range(len(t_ed)) for j in range(len(t_ed[0])) if t_ed[i][j] != t_prev[i][j])
    fdiff = sum(1 for i in range(len(f_ed)) for j in range(6) if f_ed[i][j] != f_prev[i][j])
    add("A-6", "④ 与 3fde86b 逐格相等（表基本/字段信息）", "差异 0 格",
        f"表基本 {tdiff} 格 / 字段 {fdiff} 格", tdiff == 0 and fdiff == 0, "逐单元格 diff")
    add("A-7", "④ 整件 md5 == 3fde86b（逐字节）", CLAIM_MD5["④"],
        md5s["④"], md5s["④"] == CLAIM_MD5["④"] == md5(git_blob(PREV, ART["④"])), "git show | md5")

    srcwb = openpyxl.load_workbook(os.path.join(REPO, "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"),
                                   data_only=True, read_only=True)
    srows = list(srcwb["物理表-字段明细"].iter_rows(values_only=True))
    sdata = srows[1:]
    stypes = Counter(r[4] for r in sdata)
    sidx = defaultdict(list)
    for r in sdata:
        sidx[(r[1], r[3])].append(r)
    hit = sum(1 for r in d if (r[0], r[1]) in sidx)
    add("A-8", "外源 40,868 行字段类型值域仅{未知}；④ 键级命中 5,627/5,627",
        "40868 行 / {'未知':40868} / hit 5627",
        f"{len(sdata)} 行 / {dict(stypes)} / hit {hit}",
        len(sdata) == 40868 and stypes == {"未知": 40868} and hit == 5627,
        "盘点输入_标准化模板_20261103.xlsx[物理表-字段明细]")
    srcwb.close()

    # ---------- B：⑤ 恢复 10 行 ----------
    r_ed = load_sheet(local[(ED, "⑤")], "逻辑实体")
    r_base = load_sheet(local[(BASE, "⑤")], "逻辑实体")
    hdr = r_ed[0]
    ded, dbase = r_ed[2:], r_base[2:]
    ents5 = set(r[1] for r in ded)
    add("B-1", "⑤ 数据行 5,538 / 实体 80", "5538 / 80",
        f"{len(ded)} / {len(ents5)}", len(ded) == 5538 and len(ents5) == 80, "逻辑实体 sheet")

    diffs = []
    ncol = min(len(r_ed[0]), len(r_base[0]))
    for i in range(min(len(ded), len(dbase))):
        for c in range(ncol):
            if ded[i][c] != dbase[i][c]:
                diffs.append((i + 3, c + 1, hdr[c], dbase[i][c], ded[i][c]))
    colset = Counter(x[1] for x in diffs)
    add("B-2", "⑤ 相对 2d89806 逐格 diff：恰 10 格、全在第 9 列",
        "10 格 / 全第9列", f"{len(diffs)} 格 / 列分布 {dict(colset)}",
        len(diffs) == 10 and colset == {9: 10}, "逐单元格 diff")

    d3 = list(csv.DictReader(open(os.path.join(REPO, D, "审计/修复明细_D3_名称冒充45行.csv"), encoding="utf-8-sig")))
    eng_rows = {int(x["修后行号"]) for x in d3 if (x["元数据字段中名（源值）"] or "").strip() != ""}
    changed_rows = {x[0] for x in diffs}
    add("B-3", "10 个变化行 == D3 中「源值为英文」的 10 行",
        sorted(eng_rows), sorted(changed_rows), eng_rows == changed_rows, "修复明细_D3_名称冒充45行.csv")

    meta = list(csv.DictReader(open(os.path.join(REPO, D, "输入/C维持199表_元数据.csv"), encoding="utf-8-sig")))
    mm = defaultdict(list)
    for m in meta:
        mm[(m["数据库名"], m["表名"], m["字段英文名"])].append(m["字段中名"])
    bad = []
    for rowno, r in [(i + 3, x) for i, x in enumerate(ded)]:
        if rowno in changed_rows:
            db, tbl = parse_src(r[7])
            vals = mm.get((db, tbl, r[3]), [])
            if not vals or any(v != r[8] for v in vals):
                bad.append((rowno, (db, tbl, r[3]), r[8], vals))
    add("B-4", "10 行恢复值 == 元数据「字段中名」逐行（忠实转写）",
        "10/10 逐字相等", f"{10-len(bad)}/10" + (f" 异常 {bad}" if bad else ""),
        not bad, "C维持199表_元数据.csv 键级 join")

    empties = [(i + 3, x) for i, x in enumerate(ded) if empty(x[8])]
    bad2 = []
    for rowno, r in empties:
        db, tbl = parse_src(r[7])
        vals = mm.get((db, tbl, r[3]))
        if vals is None or any(not empty(v) for v in vals):
            bad2.append((rowno, (db, tbl, r[3]), vals))
    add("B-5", "⑤ 第 9 列空值 = 35；「源中名非空却被置空」= 0",
        "35 / 0", f"{len(empties)} / {len(bad2)}" + (f" 异常 {bad2}" if bad2 else ""),
        len(empties) == 35 and not bad2, "元数据 join")

    bc = list(csv.DictReader(open(local[(ED, "暂缓")], encoding="utf-8-sig")))
    bfield = {(x["库"], x["表"], x["字段"]): x for x in bc if x["层级"] == "字段"}
    miss = []
    ptr35 = 0
    for rowno, r in empties:
        db, tbl = parse_src(r[7])
        rec = bfield.get((db, tbl, r[3]))
        if rec is None:
            miss.append((rowno, (db, tbl, r[3])))
        elif rec["来源指针"] and "元数据" in rec["来源指针"]:
            ptr35 += 1
    add("B-6", "35 行逐行有暂缓登记 / 来源指针可回源", "35/35 / 35/35",
        f"{len(empties)-len(miss)}/{len(empties)} / {ptr35}/{len(empties)}",
        not miss and ptr35 == len(empties), "暂缓清单字段层 键级 join（来源指针含元数据指针）")

    b_base = list(csv.DictReader(open(local[(BASE, "暂缓")], encoding="utf-8-sig")))
    ka = Counter(tuple(sorted(x.items())) for x in b_base)
    kb = Counter(tuple(sorted(x.items())) for x in bc)
    removed, added = ka - kb, kb - ka
    add("B-7", "暂缓 232 → 222：仅撤销 10 行、0 新增、其余逐格保留",
        "232→222 / -10 / +0", f"{len(b_base)}→{len(bc)} / -{sum(removed.values())} / +{sum(added.values())}",
        len(b_base) == 232 and len(bc) == 222 and sum(removed.values()) == 10 and sum(added.values()) == 0,
        "逐行多重集 diff")

    for c in (21, 22, 23, 24, 25):
        ne = sum(1 for r in ded if not empty(r[c]))
        want = 0 if c == 23 else len(ded)
        add(f"B-8-{c+1}", f"⑤ 第 {c+1} 列非空数", f"{want}/{len(ded)}", f"{ne}/{len(ded)}",
            ne == want, "原地计数（列 22/23/25/26 应满、24 应空）")

    off5 = load_sheet(os.path.join(REPO, "04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx"))
    desc_eq = all((a or "") == (b or "") for a, b in zip(off5[1], r_ed[1])) and len(off5[1]) == len(r_ed[1])
    add("B-9", "⑤ 26 列表头逐字 == 官方；说明行空值等价",
        "26/26 表头相等；说明行 blank==None", "表头相等 %s / 说明行等价 %s" % (off5[0] == r_ed[0], desc_eq),
        off5[0] == r_ed[0] and desc_eq, "官方模板原件（'' 与 None 按空等价）")

    # ---------- 零旁损 ----------
    md_base = {k: md5(git_blob(BASE, ART[k])) for k in ("①", "②", "③")}
    add("Z-1", "①②③ 与 2d89806 逐字节相等", {k: CLAIM_MD5[k] for k in ("①", "②", "③")}, md_base,
        all(md_base[k] == CLAIM_MD5[k] for k in md_base), "git show | md5")

    r3 = load_sheet(local[(ED, "③")])
    hdr3 = r3[0]
    ec = [i for i, h in enumerate(hdr3) if h and "逻辑实体" in str(h)][0]
    ents3 = {row[ec] for row in r3[1:] if not empty(row[ec])}
    add("Z-2", "⑤ 实体集 == ③ 实体集（80==80，双向差集 0）", "80==80 / 差集 0",
        f"{len(ents5)}=={len(ents3)} / ③-⑤={len(ents3-ents5)} ⑤-③={len(ents5-ents3)}",
        ents5 == ents3, "③变更申请明细 L4逻辑实体名称")

    # 版本取证（三版分别裁定）
    fbase = load_sheet(local[(BASE, "④")], "字段信息")
    add("V-1", "2d89806 ④ 7 列 / 字段类型全空（既有 FAIL 证据不变）", "7 列 / 空 5627",
        f"{len(fbase[0])} 列 / {dict(Counter(r[2] for r in fbase[1:]))}", len(fbase[0]) == 7,
        "git show 2d89806:④")
    add("V-2", "2d89806 ⑤ 第 9 列空 45 / 暂缓 232（既有 FAIL 证据不变）", "45 / 232",
        f"{sum(1 for x in dbase if empty(x[8]))} / {len(b_base)}",
        sum(1 for x in dbase if empty(x[8])) == 45 and len(b_base) == 232, "git show 2d89806")

    # ---------- 幂等：构建脚本两跑（隔离 worktree，不触碰共享工作树） ----------
    wt = os.path.join(tmp, "wt_idem")
    try:
        subprocess.run(["git", "worktree", "add", "--detach", wt, ED], cwd=REPO,
                       capture_output=True, check=True)
        bsrc = git_blob(ED, f"{D}/审计/S9修复3_构建_MUL119.py").decode()
        bsrc = bsrc.replace('REPO = "/home/knodo/catalog-workspace"', f'REPO = "{wt}"')
        bp = os.path.join(wt, "_qc_build.py")
        with open(bp, "w", encoding="utf-8") as f:
            f.write(bsrc)
        targets = [os.path.join(wt, ART["④"]), os.path.join(wt, ART["⑤"]),
                   os.path.join(wt, ART["暂缓"]),
                   os.path.join(wt, D, "审计/修复执行记录_MUL119_C维持199.csv")]
        snaps = []
        for _ in range(2):
            subprocess.run([sys.executable, bp], cwd=wt, capture_output=True, check=True)
            snaps.append({os.path.basename(t): md5(open(t, "rb").read()) for t in targets})
        add("I-1", "构建脚本连跑两遍：④/⑤/暂缓/记录 md5 第二次零变更",
            "第二跑 == 第一跑 == ed37790",
            "4/4 两跑相等" if snaps[0] == snaps[1] else f"不相等 {snaps}",
            snaps[0] == snaps[1], "ed37790 隔离 worktree 内实跑两遍")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=REPO, capture_output=True)
        subprocess.run(["git", "worktree", "prune"], cwd=REPO, capture_output=True)

    # ---------- 输出 ----------
    failed = [r for r in REC if r["结论"] != "PASS"]
    print(f"断言 {len(REC)} 项：PASS {len(REC)-len(failed)} / FAIL {len(failed)}")
    for r in failed:
        print("FAIL", r["编号"], r["检查项"], "期望=", r["期望"], "实测=", r["实测"])
    if ns.out:
        with open(ns.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["编号", "检查项", "结论", "期望", "实测", "依据"])
            w.writeheader()
            w.writerows(REC)
        print("->", ns.out)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
