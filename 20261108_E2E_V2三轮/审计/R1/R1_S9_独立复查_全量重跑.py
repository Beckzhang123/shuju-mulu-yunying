#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S9 独立复查·全量重跑脚本（qc-auditor 非交付席·R-D1 第④步）
不复用交付席数据：从官方规则摘要、官方模板原件、上游源产物、以及 c46fefb 与 f80586e
两个提交态的 blob 独立重算。

复跑：python3 "20261108_E2E_V2三轮/审计/R1/R1_S9_独立复查_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R1"
AU = f"{REPO}/{T}/审计/R1"
OFF = f"{REPO}/04_知识/官方模板原件"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
S8, S9 = "c46fefb", "f80586e"
CJK = re.compile(r"[一-鿿]")

R = []


def chk(cid, name, got, ok):
    R.append((cid, name, "PASS" if ok else "FAIL", str(got)))


def ld(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def git_show(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True).stdout


def md5b(b):
    return hashlib.md5(b).hexdigest()


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def rows(fn, sheet, start=2):
    ws = openpyxl.load_workbook(f"{PR}/{fn}", data_only=True)[sheet]
    return [r for r in ws.iter_rows(min_row=start, values_only=True)
            if any(x is not None for x in r)]


# ─── 1. 官方规则源 md5 未漂移 ───
dg = open(f"{REPO}/{DIGEST}", encoding="utf-8").read()
chk("Q1", "官方规则摘要 md5 == b48b9f71b54f07674d1243138e4faf5d（未漂移）",
    md5f(f"{REPO}/{DIGEST}"),
    md5f(f"{REPO}/{DIGEST}") == "b48b9f71b54f07674d1243138e4faf5d")
chk("Q2", "f80586e 未触及规则摘要（S9 不可能改规则来自证）",
    "0 命中", "official-rules" not in subprocess.run(
        ["git", "-C", REPO, "show", "--name-only", "--format=", S9],
        capture_output=True, text=True).stdout)

# ─── 2. 规则映射完整性（防脚本自证脚本）──
# 从摘要逐句抽取最小规则单位，人工建立到断言的映射后核对「有无未映射规则」
secs = re.split(r"\n## ", dg)
rules = []
cur = None
for s in secs:
    title = s.split("\n")[0]
    cur = title[:1] if re.match(r"^[1-4]\.", title) else ("R" if title.startswith("R-D1") else None)
    if not cur:
        continue
    for line in s.split("\n"):
        if not line.strip().startswith("- "):
            continue
        for sent in re.split(r"[。]", line.strip()[2:]):
            for part in re.split(r"[；]", sent):
                p = part.strip()
                if len(p) >= 4:
                    rules.append(p)
chk("Q3", "摘要最小规则句抽取", f"{len(rules)} 句", len(rules) > 0)
# 已映射的规则关键词 → 断言号（本席人工对照，非脚本自述）
MAPPED = {
    "必填九列齐": "R1-1/R2-9/R3-1", "变更类型枚举": "R1-2", "L1×L2 配对": "R1-4",
    "L3名称唯一性": "R1-5", "定义必填且非注释搬运": "R1-6",
    "识别原则四问": "**未映射**",
    "T5终审留痕是放行前提": "R1-7", "新增必附申请理由链": "R1-7/R4-2",
    "L4名称主题词": "R2-2", "归属L3现存": "R2-3", "被合并L4/替代L4": "R2-4",
    "L5行须挂L4": "R2-5", "同名预检": "R2-6", "合并须附字段级证据": "R2-7",
    "下架须原因分类": "R2-8", "12列齐": "R3-1", "表类型六值枚举": "R3-2",
    "操作场景枚举": "R3-3", "三对接人必填": "R3-4", "字段名/类型/注释齐": "R3-5a/R3-5b",
    "主键外键标记合法": "R3-6", "表-字段行数一致": "R3-7",
    "重复键预检": "R3-8", "非业务表不入场": "R3-9", "灰色示例行清零": "R4-1",
    "OA审批流字段": "R4-2", "一切校验独立复算": "R4-3",
}
unmapped = [k for k, v in MAPPED.items() if "未映射" in v]
chk("Q4", f"摘要 {len(MAPPED)} 条规则 → 51 断言的映射完备性（未映射规则清单）",
    f"未映射 {len(unmapped)} 条：{unmapped}", not unmapped)

# ─── 3. 自行跑终检脚本 ───
env = dict(os.environ)
r = subprocess.run(["python3", f"{AU}/R1_S9_官方规则终检.py"], capture_output=True, text=True, env=env)
npass = sum(1 for l in r.stdout.splitlines() if l.startswith("PASS "))
nfail = sum(1 for l in r.stdout.splitlines() if l.startswith("FAIL "))
chk("Q5", "交付席终检脚本实跑：51 PASS / 0 FAIL / 退出码 0",
    f"{npass} PASS / {nfail} FAIL / rc={r.returncode}",
    npass == 51 and nfail == 0 and r.returncode == 0)

# ─── 4. 留痕件 63 行完整性（自算）──
fill = ld(f"{PR}/S12_补全面_财务管理.csv")
tr = ld(f"{AU}/R1_S8_折叠取值口径留痕_财务管理.csv")
per = collections.defaultdict(list)
for i, x in enumerate(fill):
    per[(x["数据库名"], x["表名"], x["字段英文名"])].append((i, (x["字段中名"] or "").strip()))
intra = {k for k, l in per.items() if len({v for _, v in l if CJK.search(v)}) > 1}
tbv = collections.defaultdict(list)
for i, x in enumerate(fill):
    tbv[(x["数据库名"], x["表名"])].append((i, (x["表中文名"] or "").strip()))
tbm = {k for k, l in tbv.items() if len({v for _, v in l if v}) > 1}
tr_i = {(x["数据库名"], x["表名"], x["字段名"]) for x in tr if x["留痕类型"] != "表中文名实例变体"}
tr_t = {(x["数据库名"], x["表名"]) for x in tr if x["留痕类型"] == "表中文名实例变体"}
chk("Q6", "本席自算键内中文名分歧 61 == 留痕件 61 且集合相等",
    f"自算 {len(intra)} / 留痕 {len(tr_i)} / 差 {len(tr_i ^ intra)}",
    len(intra) == 61 and tr_i == intra)
chk("Q7", "本席自算表中文名变体 2 == 留痕件 2 且集合相等",
    f"自算 {len(tbm)} / 留痕 {len(tr_t)} / 差 {len(tr_t ^ tbm)}",
    len(tbm) == 2 and tr_t == tbm)
chk("Q8", "留痕件恰 63 行、无第三类",
    f"{len(tr)} 行 / 类型 {dict(collections.Counter(x['留痕类型'] for x in tr))}",
    len(tr) == 63 and set(x["留痕类型"] for x in tr) == {"键内字段中文名分歧", "表中文名实例变体"})

# 所取值 == ①交付值 63/63
d1 = rows("R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
v1t, v1f = collections.defaultdict(set), collections.defaultdict(set)
for x in d1:
    v1t[(x[0], x[1])].add(x[2] or "")
    v1f[(x[0], x[1], x[3])].add(x[5] or "")
bad = []
for x in tr:
    k3 = (x["数据库名"], x["表名"], x["字段名"])
    cand = v1t[(x["数据库名"], x["表名"])] if x["留痕类型"] == "表中文名实例变体" else v1f[k3]
    if x["所取值"] not in cand:
        bad.append((x["序号"], x["所取值"], cand))
chk("Q9", "留痕『所取值』== ①交付值（63/63 逐行回读）", f"不符 {len(bad)}", not bad)

# ─── 5. 指针可解析且指向正确物理键 ───
def parse_ptr(p):
    p = p.strip()
    if not p.startswith("行"):
        return None
    out = []
    for tok in p[1:].split(","):
        tok = tok.strip()
        if "-" in tok:
            a, b = tok.split("-")
            out.extend(range(int(a), int(b) + 1))
        elif tok.isdigit():
            out.append(int(tok))
        else:
            return None
    return out


ptr_bad, key_bad = [], []
for x in tr:
    ln = parse_ptr(x["来源指针（S12行号，区间压缩）"])
    if ln is None or any(i < 2 or i > len(fill) + 1 for i in ln):
        ptr_bad.append((x["序号"], x["来源指针（S12行号，区间压缩）"]))
        continue
    seg = [fill[i - 2] for i in ln]
    if not any(x["所取值"] in (s["字段中名"] or "") or x["所取值"] in (s["表中文名"] or "") for s in seg):
        ptr_bad.append((x["序号"], "区间无该值"))
    if x["留痕类型"] != "表中文名实例变体":
        for i in ln:
            s = fill[i - 2]
            if (s["数据库名"], s["表名"], s["字段英文名"]) != (x["数据库名"], x["表名"], x["字段名"]):
                key_bad.append((x["序号"], i))
                break
chk("Q10", "留痕指针 63 行全部可解析、区间含所取值", f"异常 {len(ptr_bad)}", not ptr_bad)
chk("Q11", "留痕指针所指行物理键 == 该行 (库,表,字段)", f"错配 {len(key_bad)}", not key_bad)

# ─── 6. 填写说明指针可解析 ───
doc = open(f"{PR}/R1_S8_填写说明_财务管理.md", encoding="utf-8").read()
m = re.search(r"审计/R1/(R1_S8_折叠取值口径留痕_财务管理\.csv)", doc)
tgt = os.path.exists(f"{AU}/{m.group(1)}") if m else False
chk("Q12", "填写说明指向留痕件且该件存在、行数 63",
    f"命中 {bool(m)} / 件存在 {tgt} / 行 {len(tr)}",
    bool(m) and tgt and len(tr) == 63)

# ─── 7. 产物数据行零改动（相对 S8 签章态 c46fefb）──
PROD = ["R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R1_S8_②L3变更申请_财务管理.xlsx",
        "R1_S8_③L4L5变更申请_财务管理.xlsx", "R1_S8_④业务表挂载目录输入_财务管理.xlsx",
        "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R1_S8_暂缓清单_财务管理.csv",
        "R1_S8_填写说明_财务管理.md"]
same, diff = [], []
for p in PROD:
    a = md5b(git_show(S8, f"{T}/产物/R1/{p}"))
    b = md5b(git_show(S9, f"{T}/产物/R1/{p}"))
    (same if a == b else diff).append(p)
chk("Q13", "6 件数据产物（5 xlsx＋暂缓清单）相对 c46fefb md5 逐件全等",
    f"相同 {len(same)-0} / 变化 {diff}", len(diff) == 1 and diff == ["R1_S8_填写说明_财务管理.md"])
# 填写说明只改指针句
d_old = git_show(S8, f"{T}/产物/R1/R1_S8_填写说明_财务管理.md").decode()
d_new = git_show(S9, f"{T}/产物/R1/R1_S8_填写说明_财务管理.md").decode()
ol, nl = d_old.splitlines(), d_new.splitlines()
ch = [(i, o, n) for i, (o, n) in enumerate(zip(ol, nl)) if o != n]
chk("Q14", "填写说明仅指针句变更（改动行数=1，其余逐行全等）",
    f"改动 {len(ch)} 行；行数 {len(ol)}→{len(nl)}", len(ch) == 1 and len(ol) == len(nl))

# ─── 8. S8→S9 链路一致性 ───
chk("Q15", "S9 输入基线声明 = S8 签章态 c46fefb 且该 commit 可取",
    S8, subprocess.run(["git", "-C", REPO, "cat-file", "-t", S8],
                       capture_output=True, text=True).stdout.strip() == "commit")
# R0-4 的自证风险：清单与产物在同 commit 被改 → 用 S8 blob 独立复核
man_now = {}
for ln in open(f"{AU}/R1_S8_md5清单_财务管理.txt", encoding="utf-8"):
    if ln.strip() and not ln.startswith("#"):
        h, n = ln.split("  ", 1)
        man_now[n.strip()] = h.strip()
man_s8 = {}
for ln in git_show(S8, f"{T}/审计/R1/R1_S8_md5清单_财务管理.txt").decode().splitlines():
    if ln.strip() and not ln.startswith("#"):
        h, n = ln.split("  ", 1)
        man_s8[n.strip()] = h.strip()
changed = [k for k in man_now if man_now.get(k) != man_s8.get(k)]
chk("Q16", "md5 清单相对 S8 仅『填写说明』一项更新（清单非整体重写）",
    f"变更项 {changed}",
    changed == ["R1_S8_填写说明_财务管理.md"] or changed == [])

# ─── 输出 ───
w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
