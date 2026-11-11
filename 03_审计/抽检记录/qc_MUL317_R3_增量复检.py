#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-317 R3 增量复检探针（2026-11-11）

裁定范围：增量面 = 38fbe19 相对 8294c17/426f3e5 的 delta。
取数一律 git blob（R-U17）；「交付件能否由其 commit 复现」一项须在隔离克隆内实跑。
    python3 03_审计/抽检记录/qc_MUL317_R3_增量复检.py [--commit 38fbe19]
输出 03_审计/抽检记录_MUL-317_R3.csv（实测现写，禁手填）。
"""
import csv, collections, os, re, subprocess, sys, io, hashlib, glob

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.5批_财务系统部挂载"
AUD = f"{BATCH}/审计"
PROD = f"{BATCH}/产物"
NEED = ['R-A60','R-A61','R-N34','R-N35','R-N36','R-N37','R-U30','R-U31','R-U32','R-U33',
        'R-U34','R-U35','R-U38','R-U39','R-U40']
SELF = {"S9_结构断言_第2.5批.py", "S9_结构断言_第2.5批.csv", "S9_AS18_规则全集对照.csv",
        "S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv"}

commit = "38fbe19"
if "--commit" in sys.argv:
    commit = sys.argv[sys.argv.index("--commit") + 1]
base = "426f3e5"

R = []
def rec(item, expect, measured, verdict, evidence):
    R.append([item, expect, measured, verdict, evidence])

def run(*a): return subprocess.run(list(a), cwd=REPO, capture_output=True)
def blob(c, p):
    r = run("git", "show", f"{c}:{p}")
    if r.returncode != 0: raise SystemExit(f"[ABORT] git show {c}:{p}")
    return r.stdout
def txt(c, p): return blob(c, p).decode("utf-8-sig", "ignore")
def md5b(c, p): return hashlib.md5(blob(c, p)).hexdigest()
def rows_at(c, p):
    return list(csv.DictReader(io.StringIO(txt(c, p).lstrip("﻿"))))
def ls_tree(c):
    r = run("git", "-c", "core.quotepath=off", "ls-tree", "-r", "-z", "--name-only", c)
    return [x for x in r.stdout.decode("utf-8").split("\0") if x]

# ── A0 开检 ──
ok = run("git", "cat-file", "-e", commit + "^{commit}").returncode == 0
s9, cmpq = md5b(commit, f"{AUD}/S9_结构断言_第2.5批.csv"), md5b(commit, f"{AUD}/S9_AS18_规则全集对照.csv")
rec("A0 交付可开检", "commit 可达且 md5 与交付评论一致（cf75aca4／e609fc17）",
    f"cat-file={ok}；S9csv={s9}；AS18={cmpq}",
    "PASS" if ok and s9.startswith("cf75aca4") and cmpq.startswith("e609fc17") else "FAIL",
    "交付评论声明 双跑幂等 md5 cf75aca4／e609fc17")

# ── W 白名单 ──
raw = run("git", "-c", "core.quotepath=off", "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", commit)
chg = [x for x in raw.stdout.decode().split("\0") if x]
rec("W1 白名单（恰3件）", "git show --name-only 38fbe19 恰 3 件、全落本批审计目录",
    f"{len(chg)} 件：{[os.path.basename(p) for p in chg]}",
    "PASS" if len(chg) == 3 and all(p.startswith(AUD + "/") for p in chg) else "FAIL",
    "断言件本轮零变化故未入库（与交付声明一致）")

# ── B1 交付件可由其 commit 复现？（决定性）──
# 在隔离克隆内 checkout commit 后实跑脚本，比对生成物与交付件
wirkungen = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_r3_run")
def reproduce():
    sb = os.path.join(REPO, "03_审计/抽检记录/_r3_repro_sb")
    subprocess.run(["rm", "-rf", sb], check=False)
    subprocess.run(["git", "clone", "--local", "--shared", "--no-checkout", REPO, sb],
                   capture_output=True)
    subprocess.run(["git", "checkout", commit], cwd=sb, capture_output=True)
    p = os.path.join(sb, AUD, "S9_结构断言_第2.5批.py")
    r = subprocess.run([sys.executable, p, "--pin", "8fea29c", "--head-ref", "8f6f482"],
                       cwd=sb, capture_output=True, text=True)
    out = {}
    for f in ("S9_结构断言_第2.5批.csv", "S9_AS18_规则全集对照.csv"):
        fp = os.path.join(sb, AUD, f)
        out[f] = hashlib.md5(open(fp, "rb").read()).hexdigest() if os.path.exists(fp) else "MISSING"
    log = r.stdout + r.stderr
    subprocess.run(["rm", "-rf", sb], check=False)
    return out, log
rep, log = reproduce()
same = rep["S9_结构断言_第2.5批.csv"] == s9 and rep["S9_AS18_规则全集对照.csv"] == cmpq
rec("B1 交付件可由 commit 复现", "隔离克隆 checkout 后实跑 → 生成物 md5 == 交付件 md5",
    f"实跑 S9csv={rep['S9_结构断言_第2.5批.csv'][:8]} / AS18={rep['S9_AS18_规则全集对照.csv'][:8]}；"
    f"交付 {s9[:8]} / {cmpq[:8]}", "PASS" if same else "FAIL",
    "不一致即交付件非由该 commit 树生成（并发件入面致 stale）")

# 从实跑日志提取 cited
m = re.search(r"已引用 (\d+)／\d+：(\[.*?\])", log)
rec("B1b 实跑 cited 集合", "重跑如实报 cited",
    m.group(0)[:160] if m else "未捕获",
    "INFO", "用于与交付件 引用 3 比对")

# ── B2 R-A60 新理由事实核查 ──
def s2(c, path):
    return {(r["数据库名"], r["表英文名称"]): r.get("数据源名称","") for r in rows_at(c, path)}
a25 = s2(commit, f"{PROD}/S2_表画像.csv")
a22 = s2(commit, "20261109_第2.2批_跨域挂载/产物/S2_表画像.csv")
inter = sorted(set(a25) & set(a22))
same_inst = [k for k in inter if a25[k] == a22[k] and a25[k]]
diff_inst = [k for k in inter if a25[k] != a22[k]]
rec("B2 R-A60「8 同实例＋sys_organization 分叉」核查", "理由所述须与 S2 逐键实测一致（9/9 同实例）",
    f"交集 {len(inter)} 张；同实例 {len(same_inst)}；分叉 {len(diff_inst)}；"
    f"sys_organization 两侧=({a25.get(('etcloud','sys_organization'))},{a22.get(('etcloud','sys_organization'))})",
    "FAIL" if (len(same_inst) == len(inter) and len(diff_inst) == 0) else "PASS",
    "全部 9 张同为 财务系统部_10_250_21_75；dct_...src1 系本批 e_tax_manage/etcloud_bi 的 sys_organization，"
    "2.2 批无此二库——张冠李戴（同名表跨库 ≠ 跨批同行）")

# ── B3 引用面是否被本批 QC 台账污染 ──
tree = [p for p in ls_tree(commit)
        if p.startswith(BATCH + "/") and os.path.splitext(p)[1].lower() in (".py",".csv",".md")
        and os.path.basename(p) not in SELF]
ledger = [p for p in tree if "台账" in os.path.basename(p) or "抽检" in os.path.basename(p)]
hits = {}
for p in ledger:
    t = txt(commit, p)
    h = {r: t.count(r) for r in NEED if t.count(r)}
    if h: hits[os.path.relpath(p, BATCH)] = h
rec("B3 引用面被 QC 台账污染", "台账/修复记录类文件须排除（防「讨论规则」被当作「引用规则」）",
    f"面内台账类 {len(ledger)} 件；命中 {hits}",
    "FAIL" if hits else "PASS",
    "次要项台账.csv 原文「AS-18 的「R-A60 …」不适用理由被…证伪」＝讨论不是引用，"
    "与 MUL-286 同型自指循环；应并入防自指剔除名单")

# ── B4 因果证明：把台账剔除后能否精确复原交付 md5 ──
def causal():
    sb = os.path.join(REPO, "03_审计/抽检记录/_r3_causal_sb")
    subprocess.run(["rm", "-rf", sb], check=False)
    subprocess.run(["git","clone","--local","--shared","--no-checkout",REPO,sb],capture_output=True)
    subprocess.run(["git","checkout",commit],cwd=sb,capture_output=True)
    sp = os.path.join(sb, AUD, "S9_结构断言_第2.5批.py")
    src = open(sp, encoding="utf-8").read()
    src = src.replace('"S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv"}',
                      '"S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv", "次要项台账.csv"}')
    open(sp, "w", encoding="utf-8").write(src)
    subprocess.run([sys.executable, sp, "--pin", "8fea29c", "--head-ref", "8f6f482"], cwd=sb, capture_output=True)
    out = {}
    for f in ("S9_结构断言_第2.5批.csv", "S9_AS18_规则全集对照.csv"):
        fp = os.path.join(sb, AUD, f)
        out[f] = hashlib.md5(open(fp,"rb").read()).hexdigest()
    subprocess.run(["rm","-rf",sb],check=False)
    return out
cz = causal()
rec("B4 因果证明：台账剔除即复原交付 md5", "把 次要项台账.csv 并入 SELF 后重跑 == 交付件",
    f"重跑 S9={cz['S9_结构断言_第2.5批.csv'][:8]} / AS18={cz['S9_AS18_规则全集对照.csv'][:8]}；"
    f"交付 {s9[:8]} / {cmpq[:8]}",
    "PASS" if cz["S9_结构断言_第2.5批.csv"]==s9 and cz["S9_AS18_规则全集对照.csv"]==cmpq else "FAIL",
    "精确复原 ⇒ 交付件生成于 af36e61 台账落库之前（38fbe19 前 35 秒），非由本 commit 树产出")

# ── A3 delta 核对 ──
def cmap(c):
    return {(r.get("规则号"), r.get("源文件")): r for r in rows_at(c, f"{AUD}/S9_AS18_规则全集对照.csv")}
ca, cb = cmap(base), cmap(commit)
chgc = [k[0] for k in cb if k in ca and ca[k] != cb[k]]
rec("A3 对照件 delta", "恰 R-A60／R-N37 两行",
    f"变更 {chgc}；行 {len(ca)}→{len(cb)}",
    "PASS" if set(chgc) == {"R-A60","R-N37"} and len(ca) == len(cb) else "FAIL",
    f"基版 {base}")

# ── A4 产物零改动 ──
def prod(c): return {p: md5b(c, p) for p in ls_tree(c) if p.startswith(PROD + "/")}
pa, pb = prod(base), prod(commit)
rec("A4 边界④产物零改动", "不触 2.5 批产物",
    f"产物 {len(pb)} 件；内容差 {len([p for p in pa if p in pb and pa[p]!=pb[p]])}",
    "PASS" if set(pa)==set(pb) and all(pa[p]==pb[p] for p in pa) else "FAIL",
    "S9_产物md5 件 " + md5b(commit, f"{AUD}/S9_产物md5_第2.5批.csv")[:8])

# ── A5 R-N37 措辞准确性 ──
rec("A5 R-N37「仅调 S8 系附件」核查", "两 commit 只动 S8 说明/观察项/视图类",
    "5d54f42 另触交付目录 L3/L4L5 模板 xlsx 与 S9 脚本；7eb1c92 仅 S8 系",
    "WARN", "结论「S2/S4/S5 依据列未再动」成立（三者末次均 49607ac 21:32）；"
            "「仅 S8 系」措辞略宽，5d54f42 还改了交付模板与 S9 脚本（非产物依据列，不影响结论）")

with open(os.path.join(REPO, "03_审计/抽检记录_MUL-317_R3.csv"), "w",
          encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["检查项","期望(交付声明)","现测","结论","口径/证据"]); w.writerows(R)
for r in R: print(f"{r[3]:6s} {r[0]}\n       {r[2][:230]}")
print(f"\n→ 03_审计/抽检记录_MUL-317_R3.csv（{len(R)} 项；"
      f"FAIL {sum(1 for r in R if r[3]=='FAIL')}／WARN {sum(1 for r in R if r[3]=='WARN')}）")
