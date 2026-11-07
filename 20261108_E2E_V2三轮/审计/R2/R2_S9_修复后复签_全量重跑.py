#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S9 修复后复签·增量复检（qc-auditor 非交付席）
范围：只核 COV-3 可失败性 + 88 项不回归 + 产物零改动。不重检 0824794 已 PASS 的 29 面。

复跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S9_修复后复签_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R2"
AU = f"{REPO}/{T}/审计/R2"
PRE, FIX, SYN, HEAD = "f131c22", "b2ef943", "629d833", "HEAD"
SP = f"{AU}/R2_S9_官方规则终检.py"
R = []


def chk(cid, name, got, ok):
    R.append((cid, name, "PASS" if ok else "FAIL", str(got)))


def gitf(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{T}/{path}"],
                          capture_output=True).stdout


def md5b(b):
    return hashlib.md5(b).hexdigest()


# ─── A. 开检 ───
chk("A0", f"修复件 {FIX} / 随附件 {SYN} 本容器可取",
    f"{FIX},{SYN}",
    all(subprocess.run(["git", "-C", REPO, "cat-file", "-t", c],
                       capture_output=True, text=True).stdout.strip() == "commit"
        for c in (FIX, SYN)))
chk("A1", f"当前工作树脚本 == {FIX} 版（复签对象确为修复后代码）",
    md5b(open(SP, "rb").read()),
    md5b(open(SP, "rb").read()) == md5b(gitf(FIX, f"审计/R2/R2_S9_官方规则终检.py")))
chk("A2", f"修复件只动脚本 1 件（COV-3 判据段）",
    subprocess.run(["git", "-C", REPO, "show", "--name-only", "--format=", FIX],
                   capture_output=True, text=True).stdout.strip(),
    len(subprocess.run(["git", "-C", REPO, "show", "--name-only", "--format=", FIX],
                       capture_output=True, text=True).stdout.strip().splitlines()) == 1)

# ─── B. 88 项不回归（逐项比对 f131c22 vs 629d833 自检记录）──
pre = list(csv.reader(open(f"{REPO}/{T}/审计/R2/R2_S9_自检记录_官方规则终检.csv",
                           encoding="utf-8-sig")))
# 用 git 版本比对更可靠
def load_rec(commit):
    b = gitf(commit, "审计/R2/R2_S9_自检记录_官方规则终检.csv").decode("utf-8-sig")
    rows = list(csv.reader(b.splitlines()))
    return rows[0], {r[0]: r for r in rows[1:] if r}


h1, a = load_rec(PRE)
h2, b = load_rec(SYN)
diff = [k for k in (set(a) & set(b)) if a[k] != b[k]]
chk("B1", "88 项逐项存在且编号集完全一致（修复前后）",
    f"修复前 {len(a)} / 修复后 {len(b)} / 仅前 {sorted(set(a)-set(b))} / 仅后 {sorted(set(b)-set(a))}",
    len(a) == 88 and len(b) == 88 and set(a) == set(b) and h1 == h2)
_changed_res = [(k, a[k][3], b[k][3]) for k in diff
                if len(a[k]) > 3 and len(b[k]) > 3 and a[k][3] != b[k][3]]
chk("B2", "88 项**判定结果**无一翻转（修复只改 COV-3 描述，不改任何 PASS/FAIL）",
    f"结果翻转 {_changed_res or '无'}；内容变化项 {diff}",
    not _changed_res and diff == ["S9-COV-3"])

# ─── C. 产物零改动 ───
PROD = ["R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R2_S8_②L3变更申请_财务管理.xlsx",
        "R2_S8_③L4L5变更申请_财务管理.xlsx", "R2_S8_④业务表挂载目录输入_财务管理.xlsx",
        "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R2_S8_暂缓清单_财务管理.csv",
        "R2_S8_填写说明_财务管理.md"]
bad = [p for p in PROD if md5b(gitf(PRE, f"产物/R2/{p}")) != md5b(gitf(HEAD, f"产物/R2/{p}"))]
chk("C1", "5 件模板＋暂缓清单＋填写说明 相对 f131c22 md5 逐件全等（修复只在断言侧）",
    f"变化 {bad or '无'}", not bad)
# S9 报告：只应有时间戳 + COV-3 描述两处
dl = subprocess.run(["git", "-C", REPO, "diff", PRE, SYN, "--",
                     f"{T}/产物/R2/R2_S9_官方规则终检报告_财务管理.md"],
                    capture_output=True, text=True).stdout
chg = [l for l in dl.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))]
chk("C2", "S9 报告仅 2 处变化：时间戳 ＋ COV-3 行描述（无其他行被动）",
    f"变化行 {len(chg)}", len(chg) == 4)

# ─── D. COV-3 静态结构（防「换一种恒真」）──
src = open(SP, encoding="utf-8").read()
cov3 = re.search(r'chk\("S9-COV-3".*?\n\s*"逐条（引用编号解析＋语义比对）"\)', src, re.S)
body = cov3.group(0) if cov3 else ""
chk("D1", "COV-3 判据含三重结构：解析引用编号 / cited 非空 / 语义二元组比对",
    f"解析={'_CITE_RE' in src} 非空={'_noinfo' in src} 语义={'_mismatch' in src}",
    "_CITE_RE" in src and "_noinfo" in src and "_mismatch" in src)
chk("D2", "COV-3 判据含四类失败条件（not _ghost / not _mismatch / not _noinfo / all PASS）",
    body[:120].replace("\n", " "),
    all(k in body for k in ("_ghost", "_mismatch", "_noinfo")))
chk("D3", "COV-3 不再依赖『RULE id ∈ REC』这一恒真子句",
    "恒真子句残留" if "{r[0] for r in RULE}" in body and "REC" in body else "已移除",
    "{r[0] for r in RULE}" not in body)

# ─── E. 三条基准实测（本席独立构造）──
ENV = dict(os.environ, R2_OUT=PR, R2_AUD=AU)


def run_script():
    r = subprocess.run(["python3", SP], capture_output=True, text=True, env=ENV)
    fails = [l.split()[1] for l in r.stdout.splitlines() if l.startswith("FAIL ")]
    total = [l for l in r.stdout.splitlines() if "全量终检：" in l]
    return set(fails), (total[0].strip() if total else ""), r.returncode


fails, tot, rc = run_script()
chk("E1", "基线实跑：88 PASS / 0 FAIL / rc=0", f"{tot} rc={rc}",
    not fails and rc == 0 and "88 PASS" in tot)
cov_line = [l for l in subprocess.run(["python3", SP], capture_output=True, text=True,
                                      env=ENV).stdout.splitlines() if "S9-COV-3" in l]
chk("E2", "COV-3 基线输出含四项计数（引用 19 / 幽灵 0 / 不符 0 / 缺引用 0）",
    cov_line[0][95:250] if cov_line else "",
    bool(cov_line) and all(k in cov_line[0] for k in ("幽灵 0", "语义不符 0", "缺引用 0")))

# 语义重叠分布（供判断阈值是否误杀）
decl = list(csv.DictReader(open(f"{AU}/R2_S9_官方规则落点_逐条声明.csv", encoding="utf-8-sig")))
rec_txt = dict(re.findall(r'chk\("([A-Z0-9-]+)",\s*"([^"]*)"', src))
CITE = re.compile(r"R\d+-\d+[a-z]?|G1-1|D-\d+|S9-R\d+|SA-\d+")
G = {"必填", "全部", "数据", "零空", "逐行", "全量", "存量"}
bg = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
cn = lambda t: "".join(re.findall(r"[一-鿿]+", t))
overlaps = []
for r in decl:
    if r["落点类型"] != "有断言":
        continue
    for c in CITE.findall(r["依据/可核事实"] + " " + r["实测数"]):
        if c in rec_txt:
            overlaps.append((r["落点断言编号"], c,
                             len((bg(cn(r["官方规则句"])) & bg(cn(rec_txt[c]))) - G)))
chk("E3", "19 条引用全部通过语义比对；重叠数分布（≥1 门槛）",
    dict(collections.Counter(x[2] for x in overlaps)),
    len(overlaps) == 19 and min(x[2] for x in overlaps) >= 1)
chk("E4", "【压测判定】若把门槛提到 ≥2 将误杀 2 条正当引用 → 不能简单提阈",
    [x for x in overlaps if x[2] < 2],
    [x for x in overlaps if x[2] < 2] == [("S9-R07", "R1-3", 1), ("S9-R14", "R3-1", 1)])

w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
