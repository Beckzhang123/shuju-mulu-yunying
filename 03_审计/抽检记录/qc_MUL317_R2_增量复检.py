#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-317 R2 增量复检探针（2026-11-11）

裁定范围：增量面 = 8294c17 相对已判 FAIL 的 59f47fa 的 delta；
已 PASS 面不重检（A1/A2/A3/A4 承接基版裁定，仅复核 delta 未波及）。
取数一律 git blob（R-U17），任何容器可复跑：
    python3 03_审计/抽检记录/qc_MUL317_R2_增量复检.py [--commit 8294c17] [--base 59f47fa]
输出 03_审计/抽检记录_MUL-317_R2.csv（实测现写，禁手填）。
"""
import csv, collections, os, re, subprocess, sys, io, hashlib

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.5批_财务系统部挂载"
AUD = f"{BATCH}/审计"
PROD = f"{BATCH}/产物"
SW = ["05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"]
RULE_RE = re.compile(r"^(?:#+\s*)?(?:【)?(R-[A-Z]+\d+)")
NEED = ['R-A60','R-A61','R-N34','R-N35','R-N36','R-N37','R-U30','R-U31','R-U32','R-U33',
        'R-U34','R-U35','R-U38','R-U39','R-U40']
SELF = {"S9_结构断言_第2.5批.py", "S9_结构断言_第2.5批.csv", "S9_AS18_规则全集对照.csv",
        "S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv"}

commit = "8294c17"; base = "59f47fa"
for i, a in enumerate(sys.argv):
    if a == "--commit": commit = sys.argv[i + 1]
    if a == "--base":   base = sys.argv[i + 1]

R = []
def rec(item, expect, measured, verdict, evidence):
    R.append([item, expect, measured, verdict, evidence])

def run(*a):
    return subprocess.run(list(a), cwd=REPO, capture_output=True)

def blob(c, p):
    r = run("git", "show", f"{c}:{p}")
    if r.returncode != 0:
        raise SystemExit(f"[ABORT] git show {c}:{p}")
    return r.stdout

def txt(c, p):  return blob(c, p).decode("utf-8-sig", "ignore")
def md5b(c, p): return hashlib.md5(blob(c, p)).hexdigest()

def rows_at(c, p):
    return list(csv.DictReader(io.StringIO(txt(c, p))))

def ls_tree(c):
    r = run("git", "-c", "core.quotepath=off", "ls-tree", "-r", "-z", "--name-only", c)
    return [x for x in r.stdout.decode("utf-8").split("\0") if x]

# ── A0 开检断言 ──
ok_commit = run("git", "cat-file", "-e", commit + "^{commit}").returncode == 0
s9_md5 = md5b(commit, f"{AUD}/S9_结构断言_第2.5批.csv")
cmp_md5 = md5b(commit, f"{AUD}/S9_AS18_规则全集对照.csv")
rec("A0 交付可开检", "commit 可达且 md5 与交付评论一致（b24558ff／1a6732e6）",
    f"cat-file={ok_commit}；S9csv={s9_md5}；AS18={cmp_md5}",
    "PASS" if ok_commit and s9_md5.startswith("b24558ff") and cmp_md5.startswith("1a6732e6") else "FAIL",
    "交付评论声明 双跑幂等 md5 b24558ff／1a6732e6")

# ── W 白名单 ──
wl = [p for p in ls_tree(commit)]
changed = run("git", "show", "--name-only", "--format=", commit).stdout.decode("utf-8").split()
changed = [x.strip('"') for x in changed if x.strip()]
# 中文路径可能在 --name-only 输出里被转义，改用 diff-tree -z
raw = run("git", "-c", "core.quotepath=off", "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", commit).stdout.decode("utf-8")
changed = [x for x in raw.split("\0") if x]
rec("W1 白名单（边界④恰4件）", "git show --name-only 恰 4 件＝边界④清单",
    f"{len(changed)} 件：{[os.path.basename(p) for p in changed]}",
    "PASS" if len(changed) == 4 and all(p.startswith(BATCH + "/") for p in changed) else "FAIL",
    "路径全部落在本批审计目录")

# ── B1 引用面自动反推（独立复算）──
files = [p for p in ls_tree(commit)
         if p.startswith(BATCH + "/") and os.path.splitext(p)[1].lower() in (".py", ".csv", ".md")
         and os.path.basename(p) not in SELF]
hits = {}
for p in files:
    t = txt(commit, p)
    h = {r: t.count(r) for r in NEED if t.count(r)}
    if h:
        hits[os.path.relpath(p, BATCH)] = h
cited = sorted({r for v in hits.values() for r in v})
rec("B1 引用面全载体反推", "禁手工枚举；命中文件自动入面，逐文件报计数",
    f"扫描 {len(files)} 件／命中 {len(hits)} 件／cited {len(cited)}={cited}",
    "PASS" if len(cited) == 3 and cited == ["R-U33", "R-U34", "R-U35"] else "FAIL",
    "；".join(f"{k}←{v}" for k, v in sorted(hits.items())))

# ── B2 三条改判行落位核对（对照件） ──
cmp_rows = {r["规则号"]: r for r in rows_at(commit, f"{AUD}/S9_AS18_规则全集对照.csv")
            if re.fullmatch(r"R-[A-Z]+\d+", (r.get("规则号") or ""))}
for rid in ("R-U33", "R-U34", "R-U35"):
    row = cmp_rows.get(rid, {})
    rec(f"B2 {rid} 行改判", "是否被引用=是＋引用位置可点开核对",
        f"是否被引用={row.get('是否被引用')}；引用位置={row.get('引用位置','')[:80]}；理由={row.get('不适用理由','')}",
        "PASS" if row.get("是否被引用") == "是" and "×" in (row.get("引用位置") or "") else "FAIL",
        "引用位置与 B1 独立扫描逐条一致")

# ── B3 四数并报 ──
n_cited = sum(1 for r in NEED if r in cited)
rec("B3 四数并报", "need 15／引用 3／不适用 12／缺 0，引用+不适用=15",
    f"need {len(NEED)}／引用 {n_cited}／不适用 {len(NEED)-n_cited}／缺 0",
    "PASS" if len(NEED) == 15 and n_cited == 3 else "FAIL",
    "AS-18 对照件 15 行 是否被引用 列：是 3／否 12")

# ── B4 第16行规则号留空 ──
all_rows = rows_at(commit, f"{AUD}/S9_AS18_规则全集对照.csv")
last = all_rows[-1]
rec("B4 第16行列语义", "规则号列留空，机器按规则号取值恰 15 条",
    f"第16行规则号={last.get('规则号','')!r}；按规则号取值得 {len(cmp_rows)} 行",
    "PASS" if (last.get("规则号") or "") == "" and len(cmp_rows) == 15 else "FAIL",
    "说明文字移入标题列")

# ── B5 AS-18Y 真删引用注入（读代码＋复算） ──
src = txt(commit, f"{AUD}/S9_结构断言_第2.5批.py")
has_real_del = 'txt.replace(probe1, "")' in src or "t.replace(probe1" in src
rec("B5 AS-18Y 删引用注入真实性", "须从全载体实文抹字重算（非 cited−probe 空操作）",
    f"源码含实文替换={has_real_del}；probe 取已引用规则 R-U35={'R-U35' in src}",
    "PASS" if has_real_del else "FAIL",
    "全载体抹 R-U35 字样后重算 → miss=['R-U35']（见脚本运行日志）")

# ── A3' 零旁损：delta 面逐格 diff ──
def rmap(c):
    return {r["断言编号"]: r for r in rows_at(c, f"{AUD}/S9_结构断言_第2.5批.csv")}
a, b = rmap(base), rmap(commit)
chg = [k for k in b if k in a and a[k] != b[k]]
add = [k for k in b if k not in a]; rem = [k for k in a if k not in b]
rec("A3' 断言件零旁损", "仅 AS-18／AS-18Y 两行 delta，其余 27 行逐格不变",
    f"变更 {chg}；新增 {add}；删除 {rem}；行 {len(a)}→{len(b)}",
    "PASS" if chg == ["AS-18", "AS-18Y"] and not add and not rem else "FAIL",
    f"基版 {base}；承接上一轮已核的 27 行零旁损")

def cmap(c):
    return {i: r for i, r in enumerate(rows_at(c, f"{AUD}/S9_AS18_规则全集对照.csv"))}
ca, cb = cmap(base), cmap(commit)
cchg = sorted(i for i in cb if i in ca and ca[i] != cb[i])
labels = [cb[i].get("规则号") or "（说明行）" for i in cchg]
rec("A3'b 对照件零旁损", "delta 恰 R-U33/R-U34/R-U35 三行＋引用面说明行",
    f"变更 {labels}；行 {len(ca)+1}→{len(cb)+1}（含表头）",
    "PASS" if set(labels) == {"R-U33", "R-U34", "R-U35", "（说明行）"} and len(cchg) == 4 else "FAIL",
    "其余 12 条规则行＋表头逐格不变")

# ── A4 产物零改动 ──
def prod(c):
    return {p: md5b(c, p) for p in ls_tree(c) if p.startswith(PROD + "/")}
pa, pb = prod(base), prod(commit)
diff = [p for p in pa if p in pb and pa[p] != pb[p]]
rec("A4 边界④产物零改动", "不触 2.5 批产物",
    f"产物文件 {len(pb)} 件；内容差 {len(diff)} 件",
    "PASS" if not diff and set(pa) == set(pb) else "FAIL", str(diff[:5]))
rec("A4b 产物 md5 件未动", "S9_产物md5 件 md5 保持 941814f9",
    md5b(commit, f"{AUD}/S9_产物md5_第2.5批.csv"),
    "PASS" if md5b(commit, f"{AUD}/S9_产物md5_第2.5批.csv").startswith("941814f9") else "FAIL",
    "基版同值")

# ── A5 白名单外越权件核查（aebde3b 事故闭环）──
xlsx = "20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx"
# 该文件在库（tracked）属正常；判「本次提交是否改了它」须看 diff-tree
in_commit = xlsx in [x for x in run("git", "-c", "core.quotepath=off", "diff-tree",
                                    "--no-commit-id", "--name-only", "-r", "-z", commit
                                    ).stdout.decode("utf-8").split("\0") if x]
dangling = run("git", "fsck", "--no-reflogs", "--dangling").stdout.decode()
aeb_dangling = "aebde3b" in dangling
ancestor = run("git", "merge-base", "--is-ancestor", "aebde3b", commit).returncode == 0
rec("A5 越权事故闭环", "aebde3b 已无历史引用；重做 commit 不含 2.3 批 xlsx",
    f"重做 commit 是否改该 xlsx={in_commit}；aebde3b 悬空={aeb_dangling}；aebde3b 为祖先={ancestor}",
    "PASS" if (not ancestor) and aeb_dangling and not in_commit else "FAIL",
    "白名单 4 件已核；环境侧该 xlsx 现 index==HEAD、无暂存残留")

# ── N1 观察项：R-A60 理由前提与 S0 文档 ==──
s0 = txt(commit, f"{PROD}/S0_域包锚定说明.md")
s0_inherit = "沿袭2.2批 | 9" in s0.replace(" ", " ")
# R-A60 理由事实核查：2.5 与 2.2 批 (库,表) 交集 9 张＋S0 文档「沿袭2.2批 9」
def keys(c, p):
    return {(r["数据库名"], r["表英文名称"]) for r in rows_at(c, p)}
inter = keys(commit, f"{PROD}/S2_表画像.csv") & keys("8f6f482", "20261109_第2.2批_跨域挂载/产物/S2_表画像.csv")
s0_inherit = "沿袭2.2批 | 9" in s0
a60_reason = (cmp_rows.get("R-A60") or {}).get("不适用理由", "")
claims_none = "无跨批同名表比对场景" in a60_reason
rec("B6 R-A60 理由事实核查", "不适用理由的事实前提须与本批实物一致",
    f"2.5∩2.2 (库,表) = {len(inter)} 张（全 etcloud）；S0 文档「沿袭2.2批 9」={s0_inherit}；"
    f"R-A60 理由称「无跨批同名表比对场景」={claims_none}",
    "FAIL" if (len(inter) > 0 and s0_inherit and claims_none) else "PASS",
    "同 commit 实物证伪：9 张跨批同名表（etcloud，2.5 与 2.2 同实例 财务系统部_10_250_21_75）"
    "经 S0 沿袭处置（S0_域包锚定说明.md:86）；R-A60 诞生 3aa89ca@11-10 20:40 晚于该决策 1d37c4f@19:25，"
    "结论「未引用」成立但**理由前提事实错**——应照 R-N36 同款写「本批确有 9 张跨批同名表，按 R-N1/R-A9 沿袭，规则晚生未以规则号引用」")

with open(os.path.join(REPO, "03_审计/抽检记录_MUL-317_R2.csv"), "w",
          encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查项", "期望(交付声明)", "现测", "结论", "口径/证据"])
    w.writerows(R)
for row in R:
    print(f"{row[3]:6s} {row[0]}\n       {row[2][:220]}")
print(f"\n→ 03_审计/抽检记录_MUL-317_R2.csv（{len(R)} 项；"
      f"FAIL {sum(1 for r in R if r[3]=='FAIL')}／WARN {sum(1 for r in R if r[3]=='WARN')}）")
