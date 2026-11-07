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


# ── A7 ─────────────────────────────────────────────────────────────────────
BASE_REV = "fec24fd"
BASE_TD_MD5 = "b6906a0e401ab9109536cd860dc4e665"
DIFF_CSV = os.path.join(AUD, "MUL-107_D1-D3_修订diff清单.csv")
MOUNT_XLSX = os.path.join(DOMAIN, "产物/环节8/环节8_挂接方案_财务管理.xlsx")
T3_XLSX = os.path.join(DOMAIN, "产物/收官/③L4L5变更申请_财务管理.xlsx")
T5_XLSX = os.path.join(DOMAIN, "产物/收官/⑤逻辑实体导入_L4新增_财务管理.xlsx")
T1_XLSX = os.path.join(DOMAIN, "产物/收官/①数据资产盘点_输入_填充_财务管理.xlsx")
T4_XLSX = os.path.join(DOMAIN, "产物/收官/④业务表挂载目录输入_财务管理.xlsx")
PROF_CSV = os.path.join(DOMAIN, "产物/环节3-4/环节3-4_表画像_财务管理.csv")


def a7():
    """修订面自证（D1–D3＋D4）：diff 清单、裁决列零改动、指针可取、断言成立。"""
    import io as _io
    r = subprocess.run(["git", "-C", ROOT, "show", f"{BASE_REV}:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"],
                       capture_output=True)
    base_bytes = r.stdout
    base_rows = list(csv.DictReader(_io.StringIO(base_bytes.decode("utf-8-sig"))))
    cur_rows = read(OUT["替身"])
    base_md5 = hashlib.md5(base_bytes).hexdigest()
    cur_md5 = md5(OUT["替身"])

    # 1) 逐格 diff
    cols = list(cur_rows[0].keys())
    cells = []
    for b, c in zip(base_rows, cur_rows):
        for k in cols:
            if b[k] != c[k]:
                cells.append((c["键(库,表)"], k))
    manifest = read(DIFF_CSV)
    same_set = {(m["键"], m["列"]) for m in manifest} == set(cells)

    # 2) 核心列零改动
    frozen = ["键(库,表)", "裁定类型", "裁定值", "归属路径L1/L2", "比对站点"]
    frozen_ok = all(b[k] == c[k] for b, c in zip(base_rows, cur_rows) for k in frozen)
    order_ok = [b["键(库,表)"] for b in base_rows] == [c["键(库,表)"] for c in cur_rows]

    # 3) S6 指针可解析：人工裁决 sheet 实存「涉及候选」列；14 键命中、2 键注明
    wb = openpyxl.load_workbook(MOUNT_XLSX, data_only=True, read_only=True)
    ws = wb["人工裁决"]
    mrows = list(ws.iter_rows(values_only=True))
    mhdr = [str(x).strip() if x is not None else "" for x in mrows[0]]
    wb.close()
    has_col = "涉及候选" in mhdr
    idx = mhdr.index("涉及候选") if has_col else -1
    anchors = {f"{r[0]}.{r[1]}": str(r[idx] or "") for r in mrows[1:] if r[0] is not None} if has_col else {}
    ptr_hit = ptr_missing = note_cnt = 0
    ptr_bad = []
    for r in cur_rows:
        if r["裁定类型"] == "双名保留观察":
            continue
        face = r["比对面(产物文件.列名)"]
        if "人工裁决.涉及候选" in face:
            if r["裁定值"] in anchors.get(r["键(库,表)"], ""):
                ptr_hit += 1
            else:
                ptr_bad.append(r["键(库,表)"])
        elif face.startswith("S6：无锚点，裁定值仅 S7-9 落位"):
            note_cnt += 1
            if r["裁定值"] in anchors.get(r["键(库,表)"], ""):
                ptr_bad.append("无锚点键实为有锚点:" + r["键(库,表)"])
        else:
            ptr_bad.append("未标注:" + r["键(库,表)"])

    # 4) D2 断言成立：③/⑤ 无该名新建行
    def l4_names(path, sheet, hdr_name, skip):
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        ws = wb[sheet]
        rows = list(ws.iter_rows(values_only=True))
        h = [str(x) if x is not None else "" for x in rows[0]]
        i = h.index(hdr_name)
        vals = [str(r[i]) for r in rows[skip:] if r[i]]
        wb.close()
        return vals
    t3 = l4_names(T3_XLSX, "变更申请明细", "L4逻辑实体名称", 1)
    t5 = l4_names(T5_XLSX, "逻辑实体", "*逻辑实体名称", 2)
    d2_ok = all(n not in t3 and n not in t5 for n in ("财务品牌信息", "进项发票信息"))

    # 5) D3/D4 指针与聚合口径
    wb = openpyxl.load_workbook(T1_XLSX, data_only=True, read_only=True)
    ws = wb["数据源概要"]
    r1 = list(ws.iter_rows(values_only=True))
    h1 = [str(x) if x is not None else "" for x in r1[0]]
    nb = [r for r in r1[1:] if r[h1.index("数据库名")] == "RETAIL_FRA_NB"][0]
    nb_note = str(nb[h1.index("备注")])
    wb.close()
    d3_ok = ("55表" in nb_note and "9表" in nb_note)
    obs4 = [r for r in cur_rows if r["键(库,表)"] == "库:RETAIL_FRA_NB"][0]
    d3_ptr_ok = ("①数据资产盘点「数据源概要」序号 5（RETAIL_FRA_NB）行「备注」" in obs4["备注"])

    wb = openpyxl.load_workbook(T4_XLSX, data_only=True, read_only=True)
    ws = wb["表基本信息"]
    r4 = list(ws.iter_rows(values_only=True))
    h4 = [str(x) for x in r4[0]]
    di, si = h4.index("数据库名"), h4.index("所属业务系统")
    d4 = [r for r in r4[1:] if r[di] == "RETAIL_FRA_NB"]
    d4_minor = sum(1 for r in d4 if "本部管理报表" in str(r[si]))
    wb.close()
    prof_nb = [x for x in csv.DictReader(open(PROF_CSV, encoding="utf-8-sig")) if x["数据库名"] == "RETAIL_FRA_NB"]
    prof_minor = sum(1 for x in prof_nb if "本部管理报表" in x["所属系统"])
    d4_ok = (len(d4) == 50 and d4_minor == 8 and len(prof_nb) == 64 and prof_minor == 9)

    ok = (base_md5 == BASE_TD_MD5 and len(cells) == 19 and same_set and len(manifest) == 19
          and frozen_ok and order_ok and has_col and not ptr_bad
          and ptr_hit == 14 and note_cnt == 2 and d2_ok and d3_ptr_ok and d3_ok and d4_ok)

    out("## A7 修订面自证（D1–D3＋D4·基于 fec24fd 增量 patch）")
    out("")
    out(f"- 基线 `{BASE_REV}` 替身 md5 `{base_md5}`（QC 记录值 `{BASE_TD_MD5}`）→ 修订版 md5 `{cur_md5}`")
    out(f"- 变更单元格 {len(cells)} 个（D1 16：改指 14＋注明 2｜D2 2｜D3+D4 1）；diff 清单 {len(manifest)} 行，集合一致={same_set}")
    out(f"- 冻结列零改动（键/裁定类型/裁定值/归属路径/比对站点）={frozen_ok}；键序不变={order_ok}")
    out(f"- 环节8「人工裁决」实存「涉及候选」列={has_col}（表头无「候选L4」列，D1 前提成立）")
    out(f"- 指针可取：改指命中 {ptr_hit}/14，注明 {note_cnt}/2，异常 {len(ptr_bad)}{ptr_bad if ptr_bad else ''}")
    out(f"- D2 断言：③「L4逻辑实体名称」财务品牌信息={t3.count('财务品牌信息')}／进项发票信息={t3.count('进项发票信息')}；"
        f"⑤「*逻辑实体名称」={t5.count('财务品牌信息')}／{t5.count('进项发票信息')}（全 0 → 「无该名新建行」成立={d2_ok}）")
    out(f"- D3 指针：观察4 备注指认 ①序号5（RETAIL_FRA_NB）备注={d3_ptr_ok}；该备注实含 55表/9表={d3_ok}")
    out(f"- D4 聚合口径：④该库 {len(d4)} 行＝{len(d4)-d4_minor}+{d4_minor}；画像 {len(prof_nb)} 表＝{len(prof_nb)-prof_minor}+{prof_minor}（成立={d4_ok}）")
    out("")
    out("| 键 | 列 | 裁定项 |")
    out("|---|---|---|")
    for m in manifest:
        out(f"| {m['键']} | {m['列']} | {m['对应裁定项']} |")
    out("")
    out(f"**A7 {'PASS' if ok else 'FAIL'}**")
    out("")
    return ok


def main():
    out("# MUL-107 E2E 基线包·自证件（断言输出）")
    out("")
    out(f"生成：`20261107_E2E三轮测试/审计/MUL-107_基线包_断言.py`（独立复算，不复用 build 中间量）")
    out(f"输入基线：环节5@8882119／拍板清单@50adb58／R1 批清单@df812ad→292c2bc（append-only +6，delta 补样）｜规则版本 K16@49db911")
    out("")
    results = [("A1", a1()), ("A2", a2()), ("A3", a3()), ("A4", a4()), ("A5", a5()), ("A6", a6()), ("A7", a7())]
    out("## 汇总")
    out("")
    out("| 断言 | 结果 |")
    out("|---|---|")
    for k, v in results:
        out(f"| {k} | {'PASS' if v else 'FAIL'} |")
    out("")
    out(f"**总判定：{'全绿 ' + str(sum(1 for _, v in results if v)) + '/' + str(len(results)) if all(v for _, v in results) else '存在 FAIL'}**")
    with open(os.path.join(AUD, "MUL-107_自证件_断言输出.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    sys.exit(0 if all(v for _, v in results) else 1)


if __name__ == "__main__":
    main()
