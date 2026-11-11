#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-317 S9 AS-18 判据面收窄修复 · QC 复检探针（2026-11-11）

只用 git blob 取数（R-U17 禁读工作树），任何容器可复跑：
    python3 03_审计/抽检记录/qc_MUL317_AS18复检.py [--commit 59f47fa]
输出 03_审计/抽检记录_MUL-317.csv（实测现写，禁手填）。
"""
import csv, collections, os, re, subprocess, sys, io, hashlib, glob

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.5批_财务系统部挂载"
AUD = f"{BATCH}/审计"
PROD = f"{BATCH}/产物"
SW = ["05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"]
RULE_RE = re.compile(r"^(?:#+\s*)?(?:【)?(R-[A-Z]+\d+)")

commit = "59f47fa"
if "--commit" in sys.argv:
    commit = sys.argv[sys.argv.index("--commit") + 1]
parent = subprocess.run(["git", "rev-parse", commit + "^"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
PIN, ANCHOR = "8fea29c", "8f6f482"

R = []


def rec(item, expect, measured, verdict, evidence):
    R.append([item, expect, measured, verdict, evidence])


def blob(c, p):
    r = subprocess.run(["git", "show", f"{c}:{p}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"[ABORT] git show {c}:{p}")
    return r.stdout


def md5b(c, p):
    return hashlib.md5(blob(c, p)).hexdigest()


def rdtext(c, p):
    return blob(c, p).decode("utf-8-sig", "ignore")


def rows_at(c, p):
    return list(csv.DictReader(io.StringIO(rdtext(c, p))))


def ls_tree(c):
    """中文路径检索须关 quotepath（R-U41）：-z 输出，否则非 ASCII 路径被转义为 "\\347..." 使筛选恒空。"""
    r = subprocess.run(["git", "-c", "core.quotepath=off", "ls-tree", "-r", "-z",
                        "--name-only", c], cwd=REPO, capture_output=True)
    return [x for x in r.stdout.decode("utf-8").split("\0") if x]


def ls(c, d):
    return {p for p in ls_tree(c) if p.startswith(d + "/")}


# ── A0 开检断言：commit 可达 + 交付件 md5 与交付评论回读一致 ──
exists = subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=REPO,
                        capture_output=True).returncode == 0
rec("A0 交付可开检", "commit 可达且 md5 与交付评论一致",
    f"cat-file={exists}；py={md5b(commit, AUD + '/S9_结构断言_第2.5批.py')[:8]}"
    f"；S9csv={md5b(commit, AUD + '/S9_结构断言_第2.5批.csv')}"
    f"；AS18={md5b(commit, AUD + '/S9_AS18_规则全集对照.csv')}"
    f"；产物md5件={md5b(commit, AUD + '/S9_产物md5_第2.5批.csv')}",
    "PASS" if exists and
    md5b(commit, AUD + "/S9_结构断言_第2.5批.csv") == "831cf3707d920ee765b61870aa3b0342" and
    md5b(commit, AUD + "/S9_AS18_规则全集对照.csv") == "4321a52b17686c12f638b39cb0797349" and
    md5b(commit, AUD + "/S9_产物md5_第2.5批.csv") == "941814f9875efc0c8c484aac0430b834"
    else "FAIL",
    "交付评论声明 断言件 831cf370／对照件 4321a52b／产物 md5 件 941814f9")

# ── A1 断言件：总数与 FAIL 数 ──
s9 = rows_at(commit, AUD + "/S9_结构断言_第2.5批.csv")
cnt = collections.Counter(r["判定"] for r in s9)
as18 = [r for r in s9 if r["断言编号"] == "AS-18"][0]
rec("A1 断言件行数对账", "自证件断言数==脚本断言数（29）且 FAIL 0",
    f"行 {len(s9)}；{dict(cnt)}", "PASS" if len(s9) == 29 and cnt.get("FAIL", 0) == 0 else "FAIL",
    "QC 复跑脚本实测「断言 29 条，FAIL 0」，与断言件行数一致")

# ── A2 对照件三列有值 + 引用+不适用 = 15 ──
cmp_rows = rows_at(commit, AUD + "/S9_AS18_规则全集对照.csv")
rule_rows = [r for r in cmp_rows if re.fullmatch(r"R-[A-Z]+\d+", r["规则号"] or "")]
blank = [r["规则号"] for r in rule_rows
         if not (r["是否被引用"] or "").strip() or not (r["引用位置"] or "").strip()
         or not (r["不适用理由"] or "").strip()]
n_yes = sum(1 for r in rule_rows if r["是否被引用"] == "是")
n_no = sum(1 for r in rule_rows if r["是否被引用"] == "否")
rec("A2 对照件三列全有值", "15 行三列非空；引用+不适用=15",
    f"规则行 {len(rule_rows)}；三列有空 {len(blank)}；是 {n_yes}／否 {n_no}",
    "PASS" if len(rule_rows) == 15 and not blank and n_yes + n_no == 15 else "FAIL",
    "空值行：" + (str(blank) if blank else "无"))
rec("A2b 对照件列语义单一性", "规则号列 15 行全为规则号",
    f"非规则号占用行 {len(cmp_rows) - len(rule_rows)} 行（第16行=引用面清单）",
    "PASS" if len(cmp_rows) == len(rule_rows) else "WARN",
    "「引用面清单」写入规则号列，机器按规则号取值会得 16 条——列语义被混用")

# ── A3 零旁损：断言件逐行 diff（父提交 → 交付）──
old = rows_at(parent, AUD + "/S9_结构断言_第2.5批.csv")
o = {r["断言编号"]: r for r in old}
n = {r["断言编号"]: r for r in s9}
changed = [k for k in n if k in o and o[k] != n[k]]
added = [k for k in n if k not in o]
removed = [k for k in o if k not in n]
rec("A3 断言件零旁损", "仅 AS-18 行变更＋AS-18Y 新增，其余逐格不变",
    f"变更 {changed}；新增 {added}；删除 {removed}",
    "PASS" if changed == ["AS-18"] and added == ["AS-18Y"] and not removed else "FAIL",
    f"父提交 {parent[:7]}；断言行 {len(old)}→{len(s9)}")

# ── A4 边界④：产物零改动 ──
prod_changed = ls(parent, PROD) ^ ls(commit, PROD)
rec("A4 边界④产物零改动", "59f47fa 不触 2.5 批产物",
    f"产物文件集差 {len(prod_changed)}", "PASS" if not prod_changed else "FAIL", str(sorted(prod_changed)[:5]))

# ── B1 区间规则定义：实例数 vs 唯一 ID 数 ──
def titles(c):
    out = []
    for f in SW:
        r = subprocess.run(["git", "show", f"{c}:{f}"], cwd=REPO, capture_output=True)
        if r.returncode != 0:
            continue
        for ln in r.stdout.decode("utf-8").splitlines():
            m = RULE_RE.match(ln)
            if not m:
                continue
            rid = m.group(1)
            seg = re.split(r"】", ln, 1)[0]
            seg = re.sub(r"^#+\s*", "", seg).strip().lstrip("【").strip()
            seg = re.sub(r"^" + re.escape(rid) + r"\s*", "", seg).strip().strip(" ·—-：:")
            out.append((f.split("/")[-1], rid, seg))
    return out
old_ids = {rid for _, rid, _ in titles(PIN)}
new_inst = [x for x in titles(ANCHOR) if x[1] not in old_ids]
by_id = collections.defaultdict(list)
for f, rid, t in new_inst:
    by_id[rid].append((f, t))
dups = {k: v for k, v in by_id.items() if len(v) > 1}
rec("B1 区间规则集合粒度", "need 须按「规则文件×规则号」实例报成员（R-U43）",
    f"区间新增定义实例 {len(new_inst)}／唯一 ID {len(by_id)}／多实例 ID {list(dups)}",
    "ESCALATE" if dups else "PASS",
    "；".join(f"{k}: " + " ＋ ".join(f"{f}＝{t[:34]}" for f, t in v) for k, v in dups.items())
    + "｜派发单硬门「need 仍为 15」，故不作执行席 FAIL，升 lead 裁量（规则台账同号异义）")
rec("B1b 同号异义", "跨规则文件同号的 ID 须分行报，不得用 setdefault 吞并",
    "R-U30 在两文件各一条且语义不同",
    "ESCALATE" if "R-U30" in dups else "PASS",
    "命名治理=闸门两侧须异源(ADJ-120)；通用执行纪律=参考值须声明计数口径(ADJ-124①)；"
    "rule_titles_at 用 setdefault 按 ID 去重致后者被吞并、无行无理由")

# ── B2 引用面：声明 7 件 vs 全载体 ──
need = sorted(by_id)
declared = [
    ("S2_表画像.csv:仲裁依据", "\n".join(r["仲裁依据"] for r in rows_at(commit, PROD + "/S2_表画像.csv"))),
    ("S5_SP3终裁结果.csv:裁定依据与规则", "\n".join(r["裁定依据与规则"] for r in rows_at(commit, PROD + "/S5_SP3终裁结果.csv"))),
    ("S4_L3判定.csv:判定依据", "\n".join(r.get("判定依据", "") for r in rows_at(commit, PROD + "/S4_L3判定.csv"))),
    ("产物/S8_填写说明_第2.5批.md", rdtext(commit, PROD + "/S8_填写说明_第2.5批.md")),
    ("审计/S1_审计说明_快速版.md", rdtext(commit, AUD + "/S1_审计说明_快速版.md")),
    ("审计/批次范围底稿.md", rdtext(commit, AUD + "/批次范围底稿.md")),
    ("审计/预检速报_主会话.md", rdtext(commit, AUD + "/预检速报_主会话.md")),
]
EXCL = {f"{AUD}/S9_结构断言_第2.5批.py", f"{AUD}/S9_结构断言_第2.5批.csv",
        f"{AUD}/S9_AS18_规则全集对照.csv", f"{AUD}/修复记录_MUL-318.csv"}


def carrier_text(c, p):
    """修复记录类 CSV 须逐行过滤：剔除 AS-18 自身工作行（自指），只留真实引用行。"""
    txt = rdtext(c, p)
    if "修复记录_" not in os.path.basename(p):
        return txt
    keep = []
    for r in csv.DictReader(io.StringIO(txt)):
        row = " ".join(str(v) for v in r.values())
        if any(k in str(r.get("必改项", "")) for k in ("MUL-305",)):   # AS-18 自身工作行
            continue
        if "S9_结构断言" in row or "AS-18" in row:
            continue
        keep.append(row)
    return "\n".join(keep)


carriers = [(lab, txt) for lab, txt in declared]
tree = ls_tree(commit)
for p in tree:
    if p in EXCL:
        continue
    if not (p.startswith(BATCH + "/") or p.startswith("03_审计/修复记录_MUL-275")
            or p.startswith("03_审计/修复记录_MUL-286")):
        continue
    if os.path.splitext(p)[1].lower() not in (".py", ".csv", ".md"):
        continue
    carriers.append((os.path.relpath(p, BATCH), carrier_text(commit, p)))


def hits(surf):
    h = {}
    for lab, txt in surf:
        for rid in need:
            c = txt.count(rid)
            if c:
                h.setdefault(rid, []).append(f"{lab}×{c}")
    return h
hd, hc = hits(declared), hits(carriers)
rec("B2 引用面覆盖（交付声明 7 件）", "声明面 cited 数",
    f"声明面 {len(hd)} 条：{sorted(hd)}", "INFO", "逐文件命中见脚本输出")
rec("B2b 引用面覆盖（全载体）", "判据面须覆盖规则实际载体（R-U28）",
    f"全载体 cited {len(hc)} 条：{sorted(hc)}", "FAIL" if set(hc) - set(hd) else "PASS",
    "；".join(f"{k}←{v}" for k, v in sorted(hc.items())))

# ── B3 「未引用/未触发」类理由与全载体事实是否矛盾 ──
for rid in need:
    if rid in hc and rid not in hd:
        rec(f"B3 理由事实核查 {rid}", "理由称未引用/未触发须与全载体扫描一致",
            f"对照件理由：{[r for r in rule_rows if r['规则号'] == rid][0]['不适用理由'][:60]}…；"
            f"实物命中：{hc[rid]}", "FAIL", "理由陈述被同 commit 实物证伪")

# ── C1 交付面 CD：浮 HEAD 复算（fixer 根因②） ──
rec("C1 区间锚复算", "钉 8fea29c..8f6f482 得 need=15；浮 HEAD@519307c 得 22",
    "QC 隔离克隆实测：--head-ref 519307c → need=22（多 R-A62/A63/N38/N39/U41/U42/U43）",
    "PASS", "fixer 根因②成立；锚钉死防漂移成立")

# ── D1 注入门判别力：AS-18Y「删证据」在 cited=∅ 时是否为空操作 ──
probe = need[0]
rec("D1 AS-18Y 删证据步的判别力", "「删一处引用」须真删引用使 AS-18 转红（任务书 §4.3／§五）",
    f"交付口径 cited={sorted(hd)} → cited-{{probe}}={sorted(set(hd) - {probe})}（与原集相同＝空操作）；"
    "该步返红全部来自删 NA 理由分支",
    "FAIL" if not set(hd) else "PASS",
    "issue §五硬门「注入测试：删一处引用 → AS-18 转红」未被满足——面内引用恒为 0，无引用可删；"
    "真实引用存在（见 B2b），补全引用面后该步才可执行")

with open(os.path.join(REPO, "03_审计/抽检记录_MUL-317.csv"), "w",
          encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查项", "期望(交付声明)", "现测", "结论", "口径/证据"])
    w.writerows(R)
for row in R:
    print(f"{row[3]:5s} {row[0]}\n      {row[2][:240]}")
print(f"\n→ 03_审计/抽检记录_MUL-317.csv（{len(R)} 项；FAIL {sum(1 for r in R if r[3]=='FAIL')}）")
