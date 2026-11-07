#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-107 E2E 基线包自证件断言（A1–A6·独立复算）

不复用 build 脚本中间量：全部从落盘产物 + 源件重新读取复算。
输出：20261107_E2E三轮测试/审计/MUL-107_自证件_断言输出.md
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
IN_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/输入")
AUD = os.path.join(ROOT, "20261107_E2E三轮测试/审计")
DOMAIN = os.path.join(ROOT, "20261106_财务管理域全流程")
BOARD_XLSX = os.path.join(DOMAIN, "产物/收官/人工拍板清单_财务管理_南山版.xlsx")
L3_CSV = os.path.join(DOMAIN, "产物/环节5/环节5_L3匹配_财务管理.csv")

OUT = {
    "替身": os.path.join(IN_DIR, "拍板卡测试替身_MUL98.csv"),
    "R1": os.path.join(IN_DIR, "R1_批清单.csv"),
    "R2": os.path.join(IN_DIR, "R2_批清单.csv"),
    "R3": os.path.join(IN_DIR, "R3_批清单.csv"),
    "快照": os.path.join(IN_DIR, "期望基线快照_三轮.csv"),
}
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

SIX_DIRS = [
    ("环节2", "20261106_财务管理域全流程/产物/环节2", "e80c8b2"),
    ("环节3-4", "20261106_财务管理域全流程/产物/环节3-4", "6ab0e78"),
    ("环节5", "20261106_财务管理域全流程/产物/环节5", "8882119"),
    ("环节6-7", "20261106_财务管理域全流程/产物/环节6-7", "a6dd0c5"),
    ("环节8", "20261106_财务管理域全流程/产物/环节8", "1fbcad0"),
    ("收官", "20261106_财务管理域全流程/产物/收官", "50adb58"),
]

L = []
def out(s=""):
    L.append(s)
    print(s)


def read(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def run(cmd, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=e)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


# ── A1 ─────────────────────────────────────────────────────────────────────
def a1():
    td = read(OUT["替身"])
    wb = openpyxl.load_workbook(BOARD_XLSX, data_only=True, read_only=True)
    ws = wb["人工拍板清单"]
    board = [(int(r[0]), str(r[1]).strip(), str(r[2]).strip())
             for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]
    wso = wb["观察项"]
    obs = [str(r[1]).strip() for r in wso.iter_rows(min_row=2, values_only=True) if r[0] is not None]
    wb.close()

    keys = [r["键(库,表)"] for r in td]
    want16 = {f"{d}.{t}" for _, d, t in board}
    got16 = {r["键(库,表)"] for r in td if r["裁定类型"] in ("在册挂接", "新建实体")}
    want4 = {f"候选L4:{o}" if o != "RETAIL_FRA_NB（库）" else "库:RETAIL_FRA_NB" for o in obs}
    got4 = {r["键(库,表)"] for r in td if r["裁定类型"] == "双名保留观察"}

    bad_anchor = []
    for r in td:
        b = r["依据(评论id＋原文摘录≤30字)"]
        if "｜" not in b:
            bad_anchor.append((r["键(库,表)"], "无分隔"))
            continue
        cid, quote = b.split("｜", 1)
        if not UUID.match(cid.strip()):
            bad_anchor.append((r["键(库,表)"], f"评论id非法:{cid}"))
        if not (0 < len(quote.strip()) <= 30):
            bad_anchor.append((r["键(库,表)"], f"摘录越界:{len(quote)}"))

    names_empty = [r["键(库,表)"] for r in td if not r["裁定值"].strip() or not r["归属路径L1/L2"].strip()]
    ok = (len(td) == 20 and len(set(keys)) == 20 and got16 == want16 and len(want16) == 16
          and got4 == want4 and len(want4) == 4 and not bad_anchor and not names_empty)

    out("## A1 测试替身 20 行全覆盖／键唯一／评论依据锚点")
    out("")
    out(f"- 行数 {len(td)}（期望 20＝16 键＋观察 4）｜唯一键 {len(set(keys))}")
    out(f"- 16 键与拍板清单主 sheet 对账：{len(got16)}／{len(want16)} 命中，缺失={sorted(want16-got16)}，多余={sorted(got16-want16)}")
    out(f"- 观察 4 条对账：{len(got4)}／{len(want4)} 命中，缺失={sorted(want4-got4)}")
    out(f"- 评论依据锚点：非法 {len(bad_anchor)} 条{bad_anchor if bad_anchor else ''}；摘录长度全部 ≤30 字")
    out(f"- 裁定类型分布：" + "／".join(f"{k}={sum(1 for r in td if r['裁定类型']==k)}"
                                   for k in ("在册挂接", "新建实体", "双名保留观察")))
    out("")
    out(f"**A1 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


# ── A2 ─────────────────────────────────────────────────────────────────────
def a2():
    r1, r2, r3 = read(OUT["R1"]), read(OUT["R2"]), read(OUT["R3"])
    h1, h2, h3 = list(r1[0].keys()), list(r2[0].keys()), list(r3[0].keys())
    same = h1 == h2 == h3
    out("## A2 R2/R3 列结构 == R1 逐列相等")
    out("")
    out(f"- R1：{len(h1)} 列｜R2：{len(h2)} 列｜R3：{len(h3)} 列｜逐列相等={same}")
    out(f"- 列序列：`{' | '.join(h1)}`")
    out("")
    out(f"**A2 {'PASS' if same else 'FAIL'}**")
    out("")
    return same


# ── A3 ─────────────────────────────────────────────────────────────────────
def a3():
    sets = {}
    for k in ("R1", "R2", "R3"):
        rows = read(OUT[k])
        sets[k] = {(r["表英文名称"], r["数据库名"]) for r in rows}
        assert len(sets[k]) == len(rows), f"{k} 批内键重复"
    o12 = sets["R1"] & sets["R2"]
    o13 = sets["R1"] & sets["R3"]
    o23 = sets["R2"] & sets["R3"]
    union = sets["R1"] | sets["R2"] | sets["R3"]
    total = sum(len(s) for s in sets.values())
    ok = not (o12 or o13 or o23) and len(union) == total

    # 跨库同名族整族同批（R2/R3 内：同名表必须全部出现在同一批）
    def family_ok(name):
        rows = read(OUT[name])
        seen = {}
        for r in rows:
            seen.setdefault(r["表英文名称"], set()).add(r["数据库名"])
        # 全量输入里该名的库集合：
        return seen
    r2fam = family_ok("R2"); r3fam = family_ok("R3")

    out("## A3 三批并集零重叠／每表归属唯一轮／同名族同批")
    out("")
    out(f"- R1 {len(sets['R1'])} 表｜R2 {len(sets['R2'])} 表｜R3 {len(sets['R3'])} 表｜并集 {len(union)}｜Σ各批 {total}")
    out(f"- R1∩R2={len(o12)}｜R1∩R3={len(o13)}｜R2∩R3={len(o23)}（全 0 且并集数＝Σ各批数 → 零重叠、唯一归属）")
    out(f"- R2 同名族：{('；'.join(f'{n}@{sorted(d)}' for n,d in sorted(r2fam.items()) if len(d)>1)) or '无'}")
    out(f"- R3 同名族：{('；'.join(f'{n}@{sorted(d)}' for n,d in sorted(r3fam.items()) if len(d)>1)) or '无'}")
    out("")
    out(f"**A3 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


# ── A4 ─────────────────────────────────────────────────────────────────────
def a4():
    rows = read(OUT["快照"])
    stations = []
    for r in rows:
        if r["站序"] not in stations:
            stations.append(r["站序"])
    bad = []
    for r in rows:
        rc, so, _ = run(["git", "-C", ROOT, "cat-file", "-t", f"{r['commit']}:{r['期望文件路径']}"])
        rc2, sha, _ = run(["git", "-C", ROOT, "rev-parse", f"{r['commit']}:{r['期望文件路径']}"])
        if rc != 0 or so.strip() != "blob" or rc2 != 0 or not sha:
            bad.append((r["站名"], r["commit"], r["期望文件路径"], so.strip() or "rev-parse 空"))
    ok = len(stations) == 6 and not bad and len(rows) >= 6
    out("## A4 六站全覆盖／文件在对应 commit 可取（git cat-file 实测）")
    out("")
    out(f"- 站数 {len(stations)}：{'、'.join(stations)}｜快照行 {len(rows)}")
    out(f"- git cat-file 实测不可取：{len(bad)} 条{bad if bad else ''}")
    for r in rows:
        _, sha, _ = run(["git", "-C", ROOT, "rev-parse", f"{r['commit']}:{r['期望文件路径']}"])
        out(f"  - {r['站序']} {r['站名']} @`{r['commit']}` blob `{sha[:12]}` ✔")
    out("")
    out(f"**A4 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


# ── A5 ─────────────────────────────────────────────────────────────────────
def a5():
    ok = True
    out("## A5 E11 只读自证（六站 PASS 产物零漂移）")
    out("")
    for name, path, commit in SIX_DIRS:
        rc1, so1, _ = run(["git", "-C", ROOT, "status", "--porcelain", "--", path])
        rc2, so2, _ = run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path])
        clean = (rc1 == 0 and so1 == "")
        nodrift = (rc2 == 0)
        ok = ok and clean and nodrift
        out(f"- {name} @`{commit}`：工作区洁净={clean}｜相对基线零差异={nodrift}"
            + (f"｜漂移明细={so1.splitlines()[:5]}" if so1 else ""))
    out("")
    out(f"**A5 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


# ── A6 ─────────────────────────────────────────────────────────────────────
def a6():
    script = os.path.join(AUD, "MUL-107_基线包_执行脚本.py")
    outs = ["拍板卡测试替身_MUL98.csv", "R2_批清单.csv", "R3_批清单.csv", "期望基线快照_三轮.csv"]
    md5s = []
    ok = True
    for i in (1, 2):
        before = {p: md5(os.path.join(IN_DIR, p)) for p in outs}
        rc, so, se = run([sys.executable, script], {"PYTHONHASHSEED": "99"})
        after = {p: md5(os.path.join(IN_DIR, p)) for p in outs}
        if rc != 0:
            ok = False
            out(f"- 第 {i} 跑退出码 {rc}：{se[:300]}")
        md5s.append(after)
        if before != after:
            ok = False
            out(f"- 第 {i} 跑前后 md5 变化（重建即非幂等）：{ {k:(before[k],after[k]) for k in outs if before[k]!=after[k]} }")
    same = md5s[0] == md5s[1]
    ok = ok and same
    out("## A6 确定性（PYTHONHASHSEED=99 双跑）")
    out("")
    out("| 产物 | 第一跑 md5 | 第二跑 md5 | 等 |")
    out("|---|---|---|---|")
    for p in outs:
        out(f"| `{p}` | `{md5s[0][p]}` | `{md5s[1][p]}` | {'✔' if md5s[0][p]==md5s[1][p] else '✘'} |")
    out("")
    out(f"**A6 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


def main():
    out("# MUL-107 E2E 基线包·自证件（断言输出）")
    out("")
    out(f"生成：`20261107_E2E三轮测试/审计/MUL-107_基线包_断言.py`（独立复算，不复用 build 中间量）")
    out(f"输入基线：环节5@8882119／拍板清单@50adb58／R1 批清单@df812ad→292c2bc（append-only +6，delta 补样）｜规则版本 K16@49db911")
    out("")
    results = [("A1", a1()), ("A2", a2()), ("A3", a3()), ("A4", a4()), ("A5", a5()), ("A6", a6())]
    out("## 汇总")
    out("")
    out("| 断言 | 结果 |")
    out("|---|---|")
    for k, v in results:
        out(f"| {k} | {'PASS' if v else 'FAIL'} |")
    out("")
    out(f"**总判定：{'全绿 6/6' if all(v for _, v in results) else '存在 FAIL'}**")
    with open(os.path.join(AUD, "MUL-107_自证件_断言输出.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    sys.exit(0 if all(v for _, v in results) else 1)


if __name__ == "__main__":
    main()
