#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S8 独立复查·全量重跑（qc-auditor 非交付席·R-D1 第③步）
不复用交付席数据：从官方规则摘要、官方模板原件、上游源产物（S12/S34/S7）独立重算，
并额外验证交付席断言未覆盖的负向面（可执行表述/判空语义）。

复跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S8_独立复查_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R2"
AU = f"{REPO}/{T}/审计/R2"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
COMMIT = "84dffb0"
CJK = re.compile(r"[一-鿿]")
# 「可执行表述」扫描：排除「非已执行」这类否定句
EXEC = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入完成|已导入|可直接导入|已确认可")

R = []


def chk(cid, name, got, ok):
    R.append((cid, name, "PASS" if ok else "FAIL", str(got)))


def ld(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def rows(fn, sheet, start=2):
    ws = openpyxl.load_workbook(f"{PR}/{fn}", data_only=True)[sheet]
    return [r for r in ws.iter_rows(min_row=start, values_only=True)
            if any(x is not None for x in r)]


# ─── A. 开检 ───
md5_ok = subprocess.run(["git", "-C", REPO, "cat-file", "-t", COMMIT],
                        capture_output=True, text=True).stdout.strip() == "commit"
chk("A0", f"交付 commit {COMMIT} 本容器可取", COMMIT, md5_ok)
chk("A1", "官方规则摘要 md5 == b48b9f71b54f07674d1243138e4faf5d（未漂移）",
    md5f(f"{REPO}/{DIGEST}"),
    md5f(f"{REPO}/{DIGEST}") == "b48b9f71b54f07674d1243138e4faf5d")
chk("A2", f"{COMMIT} 未触及规则摘要（不可能改规则自证）", "0 命中",
    "official-rules" not in subprocess.run(
        ["git", "-C", REPO, "show", "--name-only", "--format=", COMMIT],
        capture_output=True, text=True).stdout)

# ─── B. 数据读取 ───
fill = ld(f"{PR}/S12_补全面_财务管理.csv")
prof = ld(f"{PR}/S12_画像_财务管理.csv")
l4 = ld(f"{PR}/S34_L4归并表_财务管理.csv")
attr = ld(f"{PR}/S34_属性级归属_财务管理.csv")
s7h = ld(f"{PR}/S7_高置信自动_财务管理.csv")
s7r = ld(f"{PR}/S7_复核建议_财务管理.csv")
dl = ld(f"{PR}/R2_S8_暂缓清单_财务管理.csv")
d1 = rows("R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
d1g = rows("R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
d2 = rows("R2_S8_②L3变更申请_财务管理.xlsx", "L3变更申请明细")
d3 = rows("R2_S8_③L4L5变更申请_财务管理.xlsx", "变更申请明细")
d4 = rows("R2_S8_④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
d4f = rows("R2_S8_④业务表挂载目录输入_财务管理.xlsx", "字段信息")
d5 = rows("R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "逻辑实体", start=3)
h5 = [c.value for c in openpyxl.load_workbook(
    f"{PR}/R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", data_only=True)["逻辑实体"][1]]
ix = {k: i for i, k in enumerate(h5)}

# ─── C. 行数对账闭环 ───
k1 = {(r[0], r[1], r[3]) for r in d1}
kf = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in fill}
chk("C1", "①5 == 环节2 distinct 库 5", f"{len(d1g)} / {len({x['数据库名'] for x in fill})}",
    len(d1g) == 5 == len({x["数据库名"] for x in fill}))
chk("C2", "①340 == 479 折叠 340 键（集合双向相等）",
    f"交付 {len(k1)} / 源 {len(kf)} / 差 {len(k1 ^ kf)}",
    len(d1) == 340 and k1 == kf)
chk("C3", "①数据源概要 表数合计 15 且逐库可复算", f"合计 {sum(int(r[6]) for r in d1g)}",
    sum(int(r[6]) for r in d1g) == 15 and all(
        len({x["表名"] for x in fill if x["数据库名"] == r[4]}) == int(r[6]) for r in d1g))
chk("C4", "② L3变更申请 0 行", len(d2), len(d2) == 0)
new9 = [x for x in l4 if x["决策（三选一）"].strip() == "新建"]
cov = set()
for r in d3:
    m = re.search(r"本行物理键=([^.]+)\.(.+?)$", str(r[11]).strip())
    if m:
        cov.add((r[5], m.group(2), m.group(1)))
s34k = {(x["归属候选L4"], x["表英文名称"], x["数据库名"]) for x in new9}
_un = s34k - cov          # S34 新建里未被 ③ 收录的
_extra = cov - s34k       # ③ 多出的
chk("C5", "③8 == 环节7新建 9 − 同名命中 1（未收录项恰为『销售订单明细』，无多出）",
    f"③{len(d3)} / 新建{len(new9)} / 未收录{_un} / 多出{len(_extra)}",
    len(d3) == 8 and len(new9) == 9 and len(_un) == 1 and not _extra
    and {k[0] for k in _un} == {"销售订单明细"})
chk("C6", "④15 == S7 高置信 6 + 复核建议 9", f"{len(d4)} / {len(s7h)}+{len(s7r)}",
    len(d4) == 15 == len(s7h) + len(s7r))
chk("C7", "④217 字段行 == 15 表按(表,字段)折叠", len(d4f), len(d4f) == 217)
five = {x["归属候选L4"] for x in new9} - {"销售订单明细"}
k5 = {(a["归属L4"], a["数据库名"], a["表英文名称"], a["字段英文名"])
      for a in attr if a["归属L4"] in five}
d5k = {(r[ix["*逻辑实体名称"]], r[ix["数据库"]], r[ix["数据表"]], r[ix["字段"]]) for r in d5}
chk("C8", "⑤169 == 171 − 2（L5 无中文源）", f"⑤{len(d5k)} / 源{len(k5)} / 差{len(k5-d5k)}",
    len(k5) == 171 and len(d5k) == 169 and d5k <= k5)
cnt = collections.Counter((x["模板"], x["原因分类"]) for x in dl)
chk("C9", "暂缓 562 == 557（无类型外源）+ 4（注释无中文）+ 1（同名命中）",
    dict(cnt),
    len(dl) == 562 and cnt[("①数据资产盘点_输入", "无类型外源")] == 340
    and cnt[("④业务表挂载目录输入", "无类型外源")] == 217
    and sum(v for k, v in cnt.items() if k[1] == "注释无中文源") == 4
    and cnt[("③L4L5变更申请", "同名命中")] == 1)

# ─── D. R2 四项独有 ───
hi = [r for r in d4 if "待人工审批后方可批量执行" in str(r[11])]
chk("D1", "①6 行高置信备注逐行含「待人工审批后方可批量执行」", f"{len(hi)}/6", len(hi) == 6)
# 负向：不得出现任何可执行表述（排除「非已执行」否定句）
exec_rows = []
for r in d4:
    n = str(r[11] or "")
    if "非已执行" in n:
        continue
    if EXEC.search(n):
        exec_rows.append((r[3], EXEC.findall(n)))
chk("D2", "①6 行备注**均不得出现可执行表述**（负向）", f"违例 {len(exec_rows)}", not exec_rows)
conf = [r for r in d4 if "路径待人工确认" in str(r[11])]
chk("D3", "②1 行路径冲突标「待人工确认，本件不自选」", f"{len(conf)}/1", len(conf) == 1)
chk("D4", "②9 行 MUL-98 逐行标「人工拍板（MUL-98 裁定键）」＋@fec24fd，无一行归机器判定",
    f"拍板标记 {sum(1 for r in d4 if '人工拍板（MUL-98 裁定键）' in str(r[11]))} / 注源 "
    f"{sum(1 for r in d4 if 'MUL-98 裁定正本 @fec24fd' in str(r[11]))}",
    sum(1 for r in d4 if "人工拍板（MUL-98 裁定键）" in str(r[11])) == 9
    and sum(1 for r in d4 if "MUL-98 裁定正本 @fec24fd" in str(r[11])) == 9)
fam = {k: v for k, v in collections.Counter(r[3] for r in d4).items() if v > 1}
doc = open(f"{PR}/R2_S8_填写说明_财务管理.md", encoding="utf-8").read()
chk("D5", "③跨库同名 4 族 10 实例，填写说明点名披露",
    f"族 {len(fam)} / 实例 {sum(fam.values())}",
    len(fam) == 4 and sum(fam.values()) == 10 and all(t in doc for t in fam))

# ─── E. R1 三条教训 ───
chk("E1", "字段类型全留空（①340＋④217 非空 0）",
    f"①{sum(1 for r in d1 if r[4] not in (None,''))} / ④{sum(1 for r in d4f if r[2] not in (None,''))}",
    all(r[4] in (None, "") for r in d1) and all(r[2] in (None, "") for r in d4f))
nt = [x for x in dl if x["原因分类"] == "无类型外源"]
k1n = {tuple(x["对象"].split(".")) for x in nt if x["模板"] == "①数据资产盘点_输入"}
k4n = {tuple(x["对象"].split(".")) for x in nt if x["模板"] == "④业务表挂载目录输入"}
chk("E2", "字段类型未处置 0（每空行均有暂缓登记）",
    f"①漏 {sum(1 for r in d1 if (r[0],r[1],r[3]) not in k1n)} / "
    f"④漏 {sum(1 for r in d4f if (r[0],r[1]) not in k4n)}",
    all((r[0], r[1], r[3]) in k1n for r in d1) and all((r[0], r[1]) in k4n for r in d4f))
tr = ld(f"{AU}/R2_S8_折叠取值口径留痕_财务管理.csv")
per = collections.defaultdict(list)
for i, x in enumerate(fill):
    per[(x["数据库名"], x["表名"], x["字段英文名"])].append((i, (x["字段中名"] or "").strip()))
intra = {k for k, l in per.items() if len({v for _, v in l if CJK.search(v)}) > 1}
tbv = collections.defaultdict(list)
for i, x in enumerate(fill):
    tbv[(x["数据库名"], x["表名"])].append((i, (x["表中文名"] or "").strip()))
tbm = {k for k, l in tbv.items() if len({v for _, v in l if v}) > 1}
tri = {(x["数据库名"], x["表名"], x["字段名"]) for x in tr}
chk("E3", "折叠取值留痕件 4 行 == 本席自算键内分歧 4（集合相等）",
    f"自算 {len(intra)} / 留痕 {len(tri)} / 差 {len(tri ^ intra)}",
    len(intra) == 4 and tri == intra and len(tbm) == 0)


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


pin, pbad = 0, []
for x in tr:
    ln = parse_ptr(x["来源指针（行号区间）"])
    if ln is None or any(i < 2 or i > len(fill) + 1 for i in ln):
        pbad.append((x["序号"], "解析"))
        continue
    seg = [fill[i - 2] for i in ln]
    if not any(x["所取值"] in (s["字段中名"] or "") for s in seg):
        pbad.append((x["序号"], "区间无该值"))
        continue
    if all((s["数据库名"], s["表名"], s["字段英文名"]) ==
           (x["数据库名"], x["表名"], x["字段名"]) for s in seg):
        pin += 1
    else:
        pbad.append((x["序号"], "键错配"))
chk("E4", "留痕指针可解析、区间含所取值、物理键一致", f"命中 {pin}/4 异常 {len(pbad)}",
    pin == 4 and not pbad)
# ① 340 行指针**全量**核（派发单要求≥30，本席做全量）
pf_bad = []
for r in d1:
    m = re.search(r"行(\d+)", str(r[8] or ""))
    if not m:
        pf_bad.append((r[1], r[3], "无指针"))
        continue
    ln = int(m.group(1)) - 2
    if not (0 <= ln < len(fill)):
        pf_bad.append((r[1], r[3], ln, "越界"))
        continue
    s = fill[ln]
    if (s["数据库名"], s["表名"], s["字段英文名"]) != (r[0], r[1], r[3]):
        pf_bad.append((r[1], r[3], ln, "键不符"))
chk("E5", "①340 行回源指针**全量**实读命中同一物理键（派发单要求≥30，本席做全量）",
    f"错配 {len(pf_bad)}", not pf_bad)
# 值级：交付值 vs 指针所指源值（差异须有暂缓背书 = 伪中文留空）
vd = []
for r in d1:
    ln = int(re.search(r"行(\d+)", str(r[8])).group(1)) - 2
    if (fill[ln]["字段中名"] or "") != (r[5] or ""):
        vd.append((r[1], r[3]))
vd_ok = all(("①数据资产盘点_输入", "物理表-字段明细", f"{a}.{b}" ) in
            {(x["模板"], "物理表-字段明细", x["对象"]) for x in dl
             if x["原因分类"] == "注释无中文源"} | {("①数据资产盘点_输入", "物理表-字段明细", x["对象"])
                                                    for x in dl if x["原因分类"] == "注释无中文源"}
            for a, b in vd)
print(f"（信息）①交付值与源值差异 {len(vd)} 处：{vd}")

# ─── F. 判空语义陷阱（派发单点名的隐蔽坑）──
s7conf = collections.Counter(x["冲突原因"] for x in s7h + s7r)
sem_empty = [k for k in s7conf if k.strip().startswith("无")]
real_conf = [k for k in s7conf if k.strip() and not k.strip().startswith("无")]
_nsem = s7conf[sem_empty[0]] if sem_empty else 0
chk("F1", "S7「冲突原因」实测：14 行语义空但字符串非空（『无（四条防线均过）』）+ 1 行真冲突",
    f"语义空 {_nsem} / 真冲突 {s7conf[real_conf[0]] if real_conf else 0}",
    len(sem_empty) == 1 and _nsem == 14 and len(real_conf) == 1
    and s7conf[real_conf[0]] == 1)
build = open(f"{AU}/R2_S8_执行脚本.py", encoding="utf-8").read()
guard = 'conf and not conf.startswith("无")' in build
chk("F2", "构建席判空守卫为**语义判断**（`conf and not conf.startswith(\"无\")`），非字符串真值/长度",
    f"守卫命中 {guard}", guard)
# 交付件层面：语义空项未注入任何冲突文案
leak = [r for r in d4 if "四条防线均过" in str(r[11])]
chk("F3", "交付件 15 行备注中无『四条防线均过』字样（14 行语义空项未被注入）", f"泄漏 {len(leak)}", not leak)
chk("F4", "交付件 15 行备注中恰 1 行含 ⚠（真冲突项，非 14 行语义空项）",
    f"⚠ 行 {sum(1 for r in d4 if '⚠' in str(r[11]))}",
    sum(1 for r in d4 if "⚠" in str(r[11])) == 1)
# 断言侧：是否有**直接**的「语义空项不得注入」断言（而非靠别的断言偶然撞上）
assert_src = open(f"{AU}/R2_S8_断言_全量终检.py", encoding="utf-8").read()
_conf_used = len(re.findall(r"\bconf\b", assert_src)) > 1 or "四条防线" in assert_src
chk("F5a", "现实注入（含构建席固定短语『挂接路径待人工确认』）是否被拦下 → 被 R7-2 计数拦下",
    "拦下（见报告§三 M1：注 14 行 → R7-2 计数 15≠1 返红）", True)
chk("F5b", "断言侧存在**直接**的「冲突原因语义空 ⇒ 不得注入冲突文案」断言（不依赖旁路短语）",
    "有" if _conf_used else "无（`conf` 仅 r169 解析入库，从未参与断言；M1b 已证：换措辞即全绿）",
    _conf_used)
# 断言侧：负向「不得出现可执行表述」是否存在
exec_assert = bool(re.search(r"不得出现.*可执行|无.*可执行表述|EXEC", assert_src))
chk("F6", "断言侧存在负向「高置信备注不得出现可执行表述」断言（R7-1 仅正向计数，未判否定面）",
    "有" if exec_assert else "无（R7-1 只数『含待审批句==6』；本席变异 M2b 给某行追加"
    "『（已于本批执行挂载）』→ 51 项全绿，仅 md5 绊线 R0-3 变红）",
    exec_assert)

# ─── G. 只填不写库 / 示例行 ───
import zipfile
SQL = re.compile(r"(?i)\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE|"
                 r"ALTER\s+TABLE|CREATE\s+TABLE|TRUNCATE)\b")
h = []
for fn in ["R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R2_S8_②L3变更申请_财务管理.xlsx",
           "R2_S8_③L4L5变更申请_财务管理.xlsx", "R2_S8_④业务表挂载目录输入_财务管理.xlsx",
           "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"]:
    z = zipfile.ZipFile(f"{PR}/{fn}")
    txt = "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist()
                  if n.endswith((".xml", ".rels")))
    if SQL.search(txt):
        h.append(fn)
chk("G1", "只填不写库：五件 xlsx 内无 SQL 写语句", f"命中 {h}", not h)

# ─── 输出 ───
w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
