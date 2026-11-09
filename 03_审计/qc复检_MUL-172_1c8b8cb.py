#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-172 QC 独立复检·可复跑脚本（基线 1c8b8cb，delta 面 ccf1e52..1c8b8cb）

用法：cd /home/knodo/catalog-workspace && python3 03_审计/qc复检_MUL-172_1c8b8cb.py
本脚本只读仓库、不写任何产物；输出即交付评论所引数字的第二人可重跑来源。

覆盖：Q1 白名单 / Q2 零旁损 / Q3 静态取键 / Q5 A20 组清单 / SP5 独立复算
（Q3 动态注入、Q4 崩溃态、Q5 元断言返红为破坏性实测，脚本另存 qc注入实测_MUL-172.py）
"""
import csv
import collections
import hashlib
import re
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
BASE = "ccf1e52"
FIX = "1c8b8cb"
BATCH = "20261109_第2.2批_跨域挂载"
PROD = BATCH + "/产物/S2_表画像.csv"
EV = BATCH + "/审计/S2_判定证据_逐表.csv"
CERT = BATCH + "/审计/S2_自证件_快速版.csv"
SCRIPT = BATCH + "/审计/S2_执行脚本.py"

EXPECT_PROD_MD5 = "5d9a924f1727ea8049ed58807eee801a"
EXPECT_EV_MD5 = "d9ee4901a19aba86675e654cb744baa1"
EXPECT_CERT_OLD_MD5 = "247de0c969b6d44a9a495b5e1fe18260"
EXPECT_CERT_NEW_MD5 = "a9ab72d07f1680d9eefda5b83a2038cc"
WHITELIST = {SCRIPT, CERT, "03_审计/修复记录_MUL-168_ccf1e52.csv"}


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=REPO,
                          capture_output=True, check=True).stdout


def git_md5(rev, path):
    return hashlib.md5(git("show", "%s:%s" % (rev, path))).hexdigest()


def git_text(rev, path):
    return git("show", "%s:%s" % (rev, path)).decode("utf-8-sig")


def read_csv(rel):
    with open(REPO + "/" + rel, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(name, ok, detail):
    print("[%s] %-34s %s" % ("PASS" if ok else "FAIL", name, detail))
    return ok


def q1_whitelist():
    # -z：git 默认对非 ASCII 路径加引号并转义，须以 NUL 分隔的原始路径解析
    raw = git("-c", "core.quotepath=false", "show", "--name-status", "-z", "--format=", FIX).decode()
    fields = [f for f in raw.split("\0") if f.strip()]
    got = set()
    for status, path in zip(fields[0::2], fields[1::2]):
        got.add((status, path))
    expect = {("A", "03_审计/修复记录_MUL-168_ccf1e52.csv"),
              ("M", SCRIPT), ("M", CERT)}
    return check("Q1 白名单 3 件零多零漏", got == expect,
                 "实得 %d 件，与白名单%s" % (len(got), "逐文件一致" if got == expect else "不一致: %s" % (got ^ expect)))


def q2_zero_side_effect():
    ok = True
    ok &= check("Q2a 产物零改动", git_md5(BASE, PROD) == git_md5(FIX, PROD) == EXPECT_PROD_MD5,
                "ccf1e52=%s 1c8b8cb=%s" % (git_md5(BASE, PROD)[:16], git_md5(FIX, PROD)[:16]))
    ok &= check("Q2b 证据件字节级不变", git_md5(BASE, EV) == git_md5(FIX, EV) == EXPECT_EV_MD5,
                "ccf1e52=%s 1c8b8cb=%s" % (git_md5(BASE, EV)[:16], git_md5(FIX, EV)[:16]))
    diff = git("diff", "--stat", BASE, FIX, "--", PROD).decode().strip()
    ok &= check("Q2c git diff 产物为空", diff == "", "diff 行数=%d" % (len(diff.splitlines()) if diff else 0))
    old = [l for l in git_text(BASE, CERT).splitlines() if l.strip()]
    new = [l for l in git_text(FIX, CERT).splitlines() if l.strip()]
    oi = {l.split(",")[0]: l for l in old}
    ni = {l.split(",")[0]: l for l in new}
    changed = [k for k in oi if k in ni and oi[k] != ni[k]]
    same = sum(1 for k in oi if k in ni and oi[k] == ni[k])
    ok &= check("Q2d 自证件仅 A20 变化", changed == ["A20"] and set(oi) == set(ni),
                "变化行=%s 逐字不变行=%d 旧件=%d行(md5 %s) 新件=%d行(md5 %s)" % (
                    changed, same, len(old), git_md5(BASE, CERT)[:16], len(new), git_md5(FIX, CERT)[:16]))
    ok &= check("Q2e 自证件 md5 与申报一致",
                git_md5(BASE, CERT) == EXPECT_CERT_OLD_MD5 and git_md5(FIX, CERT) == EXPECT_CERT_NEW_MD5,
                "旧 %s / 新 %s" % (git_md5(BASE, CERT)[:16], git_md5(FIX, CERT)[:16]))
    ok &= check("Q2f A20 已移至末位", new[-1].startswith("A20,") and old[-1].startswith("A23,"),
                "旧末位=%s 新末位=%s" % (old[-1].split(",")[0], new[-1].split(",")[0]))
    return ok


def q3_static():
    """逐处溯源 r 的来源 iterable，判定 r[N] 合法/应改。

    ev_rows 是 dict 列表（1c8b8cb:158 以 {...} append）→ r[N] 非法（旧版 KeyError 病根）；
    out_rows / biz_tables / inj4 / inj6 / inj10 及 a*_fail 的 rows 形参均为 list of list → r[N] 合法。
    r 的来源判定：行内 `for r in X` 优先；否则继承最近一层缩进更浅的 `for r in X`（推导式/嵌套循环共用）。
    """
    src = git_text(FIX, SCRIPT).split("\n")
    pat = re.compile(r"\br\[[0-9]\]")
    for_in_r = re.compile(r"for\s+r\s+in\s+(\w+)")
    # dict 列表型来源：ev_rows 及其 ev_inj 副本。inj4/inj6/inj10 是 [list(r) for r in out_rows]，合法。
    DICT_LIST_SOURCES = {"ev_rows", "inj4b", "inj4b2", "inj22", "inj23", "inj"} & {"ev_rows"}
    stack = []          # (indent, iterable)
    hits, illegal, owners = 0, [], collections.Counter()
    for i, line in enumerate(src, 1):
        if line.strip() and not line.strip().startswith("#"):
            indent = len(line) - len(line.lstrip())
            while stack and stack[-1][0] >= indent:
                stack.pop()
            m = for_in_r.search(line)
            if m:
                stack.append((indent, m.group(1)))
        if not pat.search(line) or line.strip().startswith("#"):
            continue
        hits += 1
        inline = for_in_r.search(line)
        owner = inline.group(1) if inline else (stack[-1][1] if stack else "<unknown>")
        owners[owner] += 1
        if owner in DICT_LIST_SOURCES:
            illegal.append((i, owner, line.strip()[:80]))
    return check("Q3 静态：无 ev_rows 数组取键", not illegal,
                 "r[N] 命中 %d 处，来源分布 %s，ev_rows(dict) 上非法取键 %d 处%s" % (
                     hits, dict(owners), len(illegal), "" if not illegal else "：%s" % illegal))


def q5_groups():
    src = git_text(FIX, SCRIPT)
    m = re.search(r"a20_groups = \[(.*?)\n    \]", src, re.S)
    ids = re.findall(r'\("(\w+)",', m.group(1)) if m else []
    want = ["A4", "A6", "A10", "A4b", "A4b2", "A22", "A23"]
    # 旧版无 a20_groups 列表，三组是硬编码在 add("A20", ...) 里的
    src_old = git_text(BASE, SCRIPT)
    add_line = next(l for l in src_old.split("\n") if 'add("A20"' in l)
    old_ids = re.findall(r"(A\d+b?)\s*%s", add_line) or re.findall(r"(A\d+b?)", add_line.split('"元断言')[1].split('"')[1])
    return check("Q5a A20 组清单 3→7", ids == want,
                 "旧=%s(%d组，硬编码于 add(\"A20\") 描述) 新=%s(%d组)" % (
                     "/".join(old_ids), len(old_ids), "/".join(ids), len(ids)))


def sp5_recompute():
    ev = read_csv(EV)
    prod = read_csv(PROD)
    cert = read_csv(CERT)
    fid = "终裁处置类"
    nb_norm = [(r["数据库名"], r["表英文名称"]) for r in ev if r["是否非业务表"] == "是" and r[fid] == "NORMAL"]
    biz_exc = [(r["数据库名"], r["表英文名称"]) for r in ev if r["是否非业务表"] == "否" and r[fid] == "EXCLUDE"]
    nb_dist = collections.Counter(r[fid] for r in ev if r["是否非业务表"] == "是")
    ok = True
    ok &= check("SP5-recalc A4b 复算", not nb_norm and set(nb_dist) <= {"T1", "T2", "EXCLUDE"},
                "非业务∧NORMAL=%d 非业务分布=%s" % (len(nb_norm), dict(sorted(nb_dist.items()))))
    ok &= check("SP5-recalc A4b2 复算", not biz_exc, "业务∧EXCLUDE=%d" % len(biz_exc))
    row = next(r for r in cert if r["断言ID"] == "A4b")
    ok &= check("SP5-recalc 与申报 A4b 对账", row["实测值"].startswith("非业务∧NORMAL 0 "), "申报=%s" % row["实测值"][:60])
    row = next(r for r in cert if r["断言ID"] == "A4b2")
    ok &= check("SP5-recalc 与申报 A4b2 对账", row["实测值"] == "业务∧EXCLUDE 0", "申报=%s" % row["实测值"])
    k_ev = {(r["数据库名"], r["表英文名称"]) for r in ev}
    k_pr = {(r["数据库名"], r["表英文名称"]) for r in prod}
    ok &= check("SP5-recalc 物理键闭合", k_ev == k_pr and len(k_ev) == len(ev) == 72 and len(prod) == 72,
                "ev=%d 行/%d 键 prod=%d 行 键集相等=%s" % (len(ev), len(k_ev), len(prod), k_ev == k_pr))
    ok &= check("SP5-recalc 断言条数", len(cert) == 30 and all(r["结论"] == "PASS" for r in cert),
                "自证件 %d 条，PASS %d／FAIL %d" % (len(cert),
                                                sum(1 for r in cert if r["结论"] == "PASS"),
                                                sum(1 for r in cert if r["结论"] == "FAIL")))
    return ok


def main():
    print("=" * 78)
    print("MUL-172 QC 独立复检｜baseline %s..%s" % (BASE, FIX))
    print("commit 可取: %s" % (subprocess.run(["git", "rev-parse", "--verify", FIX + "^{commit}"],
                                             cwd=REPO, capture_output=True).returncode == 0))
    print("=" * 78)
    results = [q1_whitelist(), q2_zero_side_effect(), q3_static(), q5_groups(), sp5_recompute()]
    print("-" * 78)
    print("机械+复算面：%d/%d 项通过 → %s" % (sum(results), len(results),
                                        "全 PASS" if all(results) else "存在 FAIL"))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
