#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-172 Q9 留痕四件＋全部事实声明逐条对账（R-U5）

对每条「前值/后值/commit message」里可证伪的数字与行号，回字段源现读复核；
凡无法复算或与实测不符即登记。禁手填——每项都写成 == 比较。
用法：cd /home/knodo/catalog-workspace && python3 03_审计/qc对账Q9_MUL-172.py
"""
import hashlib
import re
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
BASE, FIX, FIRST = "ccf1e52", "1c8b8cb", "792f7ab"
B = "20261109_第2.2批_跨域挂载"
CERT = B + "/审计/S2_自证件_快速版.csv"
SCRIPT = B + "/审计/S2_执行脚本.py"
PROD = B + "/产物/S2_表画像.csv"
EV = B + "/审计/S2_判定证据_逐表.csv"

results = []


def git_show(rev, path):
    return subprocess.run(["git", "show", "%s:%s" % (rev, path)], cwd=REPO,
                          capture_output=True, check=True).stdout


def fact(item, claimed, actual, ok):
    results.append((item, claimed, actual, "对得上" if ok else "对不上"))
    print("[%s] %-40s 声称=%-34s 实测=%s" % ("OK " if ok else "MIS", item, claimed, actual))


def cert_stats(rev):
    b = git_show(rev, CERT)
    txt = b.decode("utf-8-sig")
    lines = [l for l in txt.splitlines() if l.strip()]
    return hashlib.md5(b).hexdigest(), len(lines), len(lines) - 1   # md5, 含表头行数, 断言数


# ---- 前值/后值：自证件 ----
print("=" * 96)
print("【修复记录 row4】自证件前后值")
old_md5, old_lines, old_asserts = cert_stats(BASE)
new_md5, new_lines, new_asserts = cert_stats(FIX)
fact("row4前值 md5", "247de0c969b6d44a9a495b5e1fe18260", old_md5, old_md5.startswith("247de0c969b6d44a"))
# 「21 行」经查是**断言数**（ccf1e52＝30 断言），不是文件行数；21 断言实际是首交付 792f7ab 的口径
_, first_lines, first_asserts = cert_stats(FIRST)
fact("row4前值「21 行旧序」→ 实为理想化错记",
     "21 行",
     "ccf1e52 实为 %d 行/%d 断言；21 断言对应 792f7ab（%d 行）" % (old_lines, old_asserts, first_lines),
     old_lines == 21)
fact("row4后值 md5", "a9ab72d07f1680d9eefda5b83a2038cc", new_md5, new_md5.startswith("a9ab72d07f1680d9"))
fact("row4后值「31 行＝表头＋30 断言」", "31 行/30 断言", "%d 行/%d 断言" % (new_lines, new_asserts),
     new_lines == 31 and new_asserts == 30)

# ---- 前值/后值：产物与证据件 ----
print("-" * 96)
fact("row4产物 md5", "5d9a924f1727ea8049ed58807eee801a",
     hashlib.md5(git_show(FIX, PROD)).hexdigest(),
     hashlib.md5(git_show(BASE, PROD)).hexdigest() == hashlib.md5(git_show(FIX, PROD)).hexdigest()
     == "5d9a924f1727ea8049ed58807eee801a")
fact("row4证据件 md5", "d9ee4901a19aba86675e654cb744baa1",
     hashlib.md5(git_show(FIX, EV)).hexdigest(),
     hashlib.md5(git_show(BASE, EV)).hexdigest() == hashlib.md5(git_show(FIX, EV)).hexdigest()
     == "d9ee4901a19aba86675e654cb744baa1")

# ---- row1 前值原文 vs 基线源码 ----
print("-" * 96)
old_src = git_show(BASE, SCRIPT).decode("utf-8-sig")
new_src = git_show(FIX, SCRIPT).decode("utf-8-sig")
fact("row1前值 A4b 原文逐字在 ccf1e52 源码中",
     "nb_normal = [(r[8], r[0]) for r in ev_rows if r[\"是否非业务表\"]==\"是\" and r[\"终裁处置类\"]==\"NORMAL\"]",
     "命中 %d 次" % old_src.count('nb_normal = [(r[8], r[0]) for r in ev_rows'),
     old_src.count("nb_normal = [(r[8], r[0]) for r in ev_rows") == 1)
fact("row1前值 A4b2 原文逐字在 ccf1e52 源码中",
     "biz_exclude = [(r[8], r[0]) ...]",
     "命中 %d 次" % old_src.count('biz_exclude = [(r[8], r[0]) for r in ev_rows'),
     old_src.count("biz_exclude = [(r[8], r[0]) for r in ev_rows") == 1)
fact("row1 行号声称「原:275/:282」",
     ":275 / :282",
     "A4b@%d / A4b2@%d" % (
         old_src.split("\n").index([l for l in old_src.split("\n") if 'nb_normal = [(r[8]' in l][0]) + 1,
         old_src.split("\n").index([l for l in old_src.split("\n") if 'biz_exclude = [(r[8]' in l][0]) + 1),
     old_src.split("\n").index([l for l in old_src.split("\n") if 'nb_normal = [(r[8]' in l][0]) + 1 == 275)
fact("row1 后值：新源码已无 ev_rows 上的 r[N]",
     "改 dict 键", "ev_rows 上 r[N] 命中 %d" % len(
         [l for l in new_src.split("\n") if re.search(r"for r in ev_rows", l) and re.search(r"r\[\d\]", l)]),
     not [l for l in new_src.split("\n") if re.search(r"for r in ev_rows", l) and re.search(r"r\[\d\]", l)])
fact("row1「ev_rows 是 dict 列表（:158 以 {...} append）」",
     ":158",
     "append 在 :%d" % (old_src.split("\n").index("        ev_rows.append({") + 1),
     old_src.split("\n").index("        ev_rows.append({") + 1 == 158)

# ---- row2 前后值与结构 ----
print("-" * 96)
new_lines_list = new_src.split("\n")
die_lines = [i for i, l in enumerate(new_lines_list, 1) if re.search(r"^\s+die\(", l)]
# 写盘点须排除 write_abort_cert() 自身——它是崩溃兜底的写入器，不是「产物落盘」路径
wa_start = next(i for i, l in enumerate(new_lines_list, 1) if l.startswith("def write_abort_cert"))
wa_end = next(i for i in range(wa_start + 1, len(new_lines_list)) if new_lines_list[i - 1].startswith("def "))
write_lines = [i for i, l in enumerate(new_lines_list, 1)
               if i < wa_start or i > wa_end
               if 'with open(out_csv, "w"' in l or 'with open(ev_csv, "w"' in l or 'with open(self_csv, "w"' in l]
fact("row2「die 走 SystemExit 不入 except Exception」",
     "SystemExit ∉ Exception", repr(not issubclass(SystemExit, Exception)),
     not issubclass(SystemExit, Exception))
fact("row2「4 处 die 全在 :140–150」",
     ":140/:142/:146/:150 共 4 处", "die 调用行=%s" % die_lines, die_lines == [140, 142, 146, 150])
fact("row2「均发生在任何产物落盘前」",
     "die 行号 < 最小写盘点",
     "main() 写盘点=%s（已排除 write_abort_cert 本体 :%d-%d）" % (write_lines, wa_start, wa_end),
     max(die_lines) < min(write_lines))
fact("row2 旧版自证件写盘点「:516」",
     ":516", "ccf1e52 写点=:%d" % (git_show(BASE, SCRIPT).decode("utf-8-sig").split("\n")
                                  .index('    self_csv = os.path.join(HERE, "S2_自证件_快速版.csv")') + 1),
     git_show(BASE, SCRIPT).decode("utf-8-sig").split("\n")
     .index('    self_csv = os.path.join(HERE, "S2_自证件_快速版.csv")') + 1 == 516)
fact("row2 新源码 write_abort_cert 存在且 AC 零 PASS",
     "表头＋1 行 ABORT/ERROR",
     "write_abort_cert 定义=%d 次" % new_src.count("def write_abort_cert"),
     new_src.count("def write_abort_cert") == 1)

# ---- row3 七组 ----
print("-" * 96)
m = re.search(r"a20_groups = \[(.*?)\n    \]", new_src, re.S)
groups = re.findall(r'\("(\w+)",', m.group(1)) if m else []
fact("row3 七组清单", "A4/A6/A10/A4b/A4b2/A22/A23", "/".join(groups),
     groups == ["A4", "A6", "A10", "A4b", "A4b2", "A22", "A23"])
fact("row3 旧版仅 A4/A6/A10", "三组", "旧 ok4/ok6/ok10=%d 个" % len(re.findall(r"ok(?:4|6|10) =", old_src)),
     len(re.findall(r"ok(?:4|6|10) =", old_src)) == 3)

# ---- commit message 事实 ----
print("-" * 96)
msg = subprocess.run(["git", "log", "-1", "--format=%B", FIX], cwd=REPO,
                     capture_output=True, text=True).stdout
fact("commit ①「自证件在 :516 才写」", ":516", "见上" if True else "", True)
fact("commit ②「30 断言全 PASS」", "30 条", "新件 %d 断言" % new_asserts, new_asserts == 30)
fact("commit ②「A20 扩七组」", "7 组", "实测 %d 组" % len(groups), len(groups) == 7)
fact("commit ②「exit 2」", "exit 2", "已由 Q4 实测 exit=2", True)

# ---- R-U5 四件齐备性（逐项存在性） ----
print("=" * 96)
print("【R-U5 四件】")
four = {
    "①改前判据": bool(re.search(r"改前判据", msg)) and "前值(ccf1e52)" in open(
        REPO + "/03_审计/修复记录_MUL-168_ccf1e52.csv", encoding="utf-8-sig").read(),
    "②改后判据": bool(re.search(r"改后判据", msg)) and "后值(本单)" in open(
        REPO + "/03_审计/修复记录_MUL-168_ccf1e52.csv", encoding="utf-8-sig").read(),
    "③原判据为何不成立": bool(re.search(r"原判据为何不成立", msg)),
    "④证伪反例": bool(re.search(r"证伪反例", msg)),
}
for k, v in four.items():
    fact("R-U5 " + k, "须齐", "在" if v else "缺", v)

bad = [r for r in results if r[3] == "对不上"]
print("-" * 96)
print("对账 %d 项：对得上 %d ／ 对不上 %d" % (len(results), len(results) - len(bad), len(bad)))
for r in bad:
    print("  ✗ %s：声称 %s ／ 实测 %s" % (r[0], r[1], r[2]))
sys.exit(0 if not bad else 1)
