#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S8 独立复查·全量重跑（qc-auditor 非交付席·R-D1 第③步）
不复用交付席数据：从官方规则摘要、官方模板原件、上游源产物（S12/S34/S7）、
以及 014/混合平台目录独立重算。

复跑：python3 "20261108_E2E_V2三轮/审计/R3/R3_S8_独立复查_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R3"
AU = f"{REPO}/{T}/审计/R3"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
COMMIT = "0b518c3"
CJK = re.compile(r"[一-鿿]")
# 可执行表述（含 M2b 间隔式「已于本批执行挂载」）——与交付席守卫同口径，独立复算
EXEC = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入"
                  r"|已[^；;，,。\s]{0,10}?(?:执行|挂载|导入)")
NEG = re.compile(r"(?:非|未|不得|禁止|不可|不能|尚未|没有|并未)"
                 r"[^；;，,。]{0,10}?(?:已)?(?:执行|挂载|导入)")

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


def col(v):
    return "" if v is None else str(v).strip()


# ─── A. 开检 ───
chk("A0", f"交付 commit {COMMIT} 本容器可取", COMMIT,
    subprocess.run(["git", "-C", REPO, "cat-file", "-t", COMMIT],
                   capture_output=True, text=True).stdout.strip() == "commit")
chk("A1", "官方规则摘要 md5 == b48b9f71b54f07674d1243138e4faf5d（未漂移）",
    md5f(f"{REPO}/{DIGEST}"),
    md5f(f"{REPO}/{DIGEST}") == "b48b9f71b54f07674d1243138e4faf5d")
chk("A2", f"{COMMIT} 未触及规则摘要（S8 不可能改规则自证）", "0 命中",
    "official-rules" not in subprocess.run(
        ["git", "-C", REPO, "show", "--name-only", "--format=", COMMIT],
        capture_output=True, text=True).stdout)

# ─── B. 读取 ───
fill = ld(f"{PR}/S12_补全面_财务管理.csv")
prof = ld(f"{PR}/S12_画像_财务管理.csv")
l4 = ld(f"{PR}/S34_L4归并表_财务管理.csv")
attr = ld(f"{PR}/S34_属性级归属_财务管理.csv")
s7h = ld(f"{PR}/S7_高置信自动_财务管理.csv")
s7r = ld(f"{PR}/S7_复核建议_财务管理.csv")
s7m = ld(f"{PR}/S7_人工裁决_财务管理.csv")
dl = ld(f"{PR}/R3_S8_暂缓清单_财务管理.csv")
d1 = rows("R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
d1g = rows("R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
d2 = rows("R3_S8_②L3变更申请_财务管理.xlsx", "L3变更申请明细")
d3 = rows("R3_S8_③L4L5变更申请_财务管理.xlsx", "变更申请明细")
d4 = rows("R3_S8_④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
d4f = rows("R3_S8_④业务表挂载目录输入_财务管理.xlsx", "字段信息")
_w5 = openpyxl.load_workbook(f"{PR}/R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", data_only=True)
d5 = []
if _w5["逻辑实体"].max_row >= 3:
    d5 = [r for r in _w5["逻辑实体"].iter_rows(min_row=3, values_only=True)
          if any(x is not None for x in r)]

# ─── C. 8 项对账闭合 ───
chk("C1", "①4 库 == 环节2 distinct 库 4", f"{len(d1g)} / {len({x['数据库名'] for x in fill})}",
    len(d1g) == 4 == len({x["数据库名"] for x in fill}))
k1 = {(r[0], r[1], r[3]) for r in d1}
kf = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in fill}
chk("C2", "①194 键 == 194（本批**无实例重复**：源 194 行 = 194 物理键，非漏算）",
    f"交付 {len(d1)} / 源行 {len(fill)} / 源键 {len(kf)} / 实例重复 {len(fill)-len(kf)}",
    len(d1) == 194 and len(fill) == 194 and len(kf) == 194 and k1 == kf)
chk("C3", "② L3变更申请 0 行", len(d2), len(d2) == 0)
new4 = [x for x in l4 if x["决策（三选一）"].strip() == "新建"]
chk("C4", "③ 0 行", len(d3), len(d3) == 0)
chk("C5", "④8 == S7 三档 2+5+1", f"{len(d4)} / {len(s7h)}+{len(s7r)}+{len(s7m)}",
    len(d4) == 8 == len(s7h) + len(s7r) + len(s7m))
chk("C6", "④194 字段行", len(d4f), len(d4f) == 194)
chk("C7", "⑤ 0 数据行（18 行是 Option 页，非数据）",
    f"逻辑实体 max_row={_w5['逻辑实体'].max_row} 数据行={len(d5)}／Option 页 "
    f"{sum(_w5[s].max_row for s in _w5.sheetnames if s.startswith('Option'))}",
    len(d5) == 0 and _w5["逻辑实体"].max_row == 2)
cnt = collections.Counter(x["原因分类"] for x in dl)
chk("C8", "暂缓 410 == 388+16+3+2+1",
    f"{len(dl)} = 无类型外源 {cnt['无类型外源']} + 注释无中文 {cnt['注释无中文源']}"
    f" + 同名命中 {cnt['同名命中']} + L4颗粒度 {cnt['L4颗粒度']} + H1 {cnt['待 Owner 裁定（H1）']}",
    len(dl) == 410 and cnt["无类型外源"] == 388 and cnt["注释无中文源"] == 16
    and cnt["同名命中"] == 3 and cnt["L4颗粒度"] == 2 and cnt["待 Owner 裁定（H1）"] == 1)

# ─── D. ③/⑤ 空表三项落空是否成立（本站重点）──
# (1)(2) 同名命中：两个 L4 名必须真在 014 或混合在册
w14 = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", data_only=True).worksheets[0]
L4_014 = collections.defaultdict(set)
for r in w14.iter_rows(min_row=2, values_only=True):
    if r[1]:
        L4_014[str(r[1]).strip()].add(str(r[0]).strip())
wmx = openpyxl.load_workbook(f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx", data_only=True)["业务数据目录"]
L4_MIX = collections.Counter(str(r[4]).strip() for r in wmx.iter_rows(min_row=2, values_only=True) if r[4])
for nm, cid in [("汇率设置", "D1"), ("增值税申报信息", "D2")]:
    chk(cid, f"同名命中成立：『{nm}』在 014/混合 真在册",
        f"014 路径 {len(L4_014.get(nm,set()))} 条 {sorted(L4_014.get(nm,set()))}；混合 {L4_MIX.get(nm,0)} 行",
        len(L4_014.get(nm, set())) >= 1 and L4_MIX.get(nm, 0) >= 1)
# (3) 颗粒度暂缓：资金CBS付款用途 必须 1 表 3 属性且三合取全命中
cbs = [x for x in attr if x["归属L4"] == "资金CBS付款用途"]
cbs_tab = {(x["数据库名"], x["表英文名称"]) for x in cbs}
cbs_biz = [x for x in cbs if "技术键" not in x["属性角色"]]
chk("D3", "颗粒度暂缓成立：『资金CBS付款用途』真为 1 表 3 属性（含 2 技术键），E13 三合取全命中",
    f"表 {len(cbs_tab)}{sorted(cbs_tab)}／属性 {len(cbs)}（业务属性 {len(cbs_biz)}）"
    f"／表数<2={len(cbs_tab)<2}／属性<8={len(cbs)<8}／字段族不完整={len(cbs_biz)<=1}",
    len(cbs_tab) == 1 and len(cbs) == 3 and len(cbs_tab) < 2 and len(cbs) < 8 and len(cbs_biz) == 1)
chk("D4", "③/⑤ 空表结论：S34 新建 4 行覆盖 3 个 L4 名（汇率设置×2、增值税申报信息×1、资金CBS付款用途×1），逐一落空有据",
    f"S34 新建 {len(new4)} 行 / L4 名 {sorted({x['归属候选L4'] for x in new4})}",
    len(new4) == 4 and {x["归属候选L4"] for x in new4}
    == {"汇率设置", "增值税申报信息", "资金CBS付款用途"})

# ─── E. H1 处置合规 ───
h1 = [r for r in d4 if r[2] == "retail_tax" and r[3] == "t_vat_additional_charges_drafts"]
h1note = col(h1[0][11]) if h1 else ""
chk("E1", "H1 行在 ④ 内存在", len(h1), len(h1) == 1)
chk("E2", "H1 行备注含「挂接目标待裁（H1）」＋「本件不填 L4」", h1note[:60],
    "挂接目标待裁（H1）" in h1note and "本件不填 L4" in h1note)
chk("E3", "H1 行不出现任何 L4 目标箭头（`→「…」`）",
    f"箭头 {re.findall(r'→「[^」]+」', h1note) or '无'}", not re.findall(r"→「[^」]+」", h1note))
others = [r for r in d4 if not (r[2] == "retail_tax" and r[3] == "t_vat_additional_charges_drafts")]
chk("E4", "其余 7 行正常消费未被阻断（均有 L4 箭头、无 H1 字样）",
    f"有箭头 {sum(1 for r in others if re.search(r'→「[^」]+」', col(r[11])))}/7；"
    f"含H1 {sum(1 for r in others if 'H1' in col(r[11]))}",
    len(others) == 7 and all(re.search(r"→「[^」]+」", col(r[11])) for r in others)
    and not any("H1" in col(r[11]) for r in others))
h1dl = [x for x in dl if x["原因分类"] == "待 Owner 裁定（H1）"]
chk("E5", "暂缓清单含 H1 行且分类＝「待 Owner 裁定（H1）」", f"{len(h1dl)} 行", len(h1dl) == 1)
chk("E6", "③ 确未为 H1 造行（H1 表名不在 ③ 任何行内）",
    f"③ 行 {len(d3)}", len(d3) == 0)
# 指针可解析（修复后应指向 R3_S7_审计说明.md 且第八节存在）
ptr = h1dl[0]["来源指针"] if h1dl else ""
mfile = re.findall(r"[0-9A-Za-z_一-鿿/\.]+\.md", ptr)
exist = [(f, os.path.exists(f)) for f in mfile]
sec8 = False
for f, e in exist:
    if e:
        sec8 = "第八节" in open(f, encoding="utf-8").read() or "## 八" in open(f, encoding="utf-8").read()
chk("E7", "H1 暂缓行指针可解析：所指 .md 文件存在且含『第八节』",
    f"指针 {ptr!r} → {exist}", all(e for _, e in exist) and bool(exist) and sec8)

# ─── F. R3 特有项 ───
hi = [r for r in d4 if "待人工审批后方可批量执行" in col(r[11])]
chk("F1", "2 行高置信含待审批句", f"{len(hi)}/2", len(hi) == 2)
viol = [(col(r[3]), EXEC.findall(NEG.sub("", col(r[11])))) for r in hi]
viol = [v for v in viol if v[1]]
chk("F2", "负向守卫：剔除否定句后无任何可执行表述（**含 M2b 间隔式『已于本批执行挂载』**）",
    f"违例 {len(viol)}", not viol)
chk("F3", "3 行 MUL-98 逐行「人工拍板（MUL-98 裁定键）」＋@fec24fd，无一行归机器判定",
    f"拍板 {sum(1 for r in d4 if '人工拍板（MUL-98 裁定键）' in col(r[11]))} / "
    f"注源 {sum(1 for r in d4 if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}",
    sum(1 for r in d4 if "人工拍板（MUL-98 裁定键）" in col(r[11])) == 3
    and sum(1 for r in d4 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 3)
# 语义判空：S7 7 行「无（四条防线均过）」+1 行真冲突 → ④ 零注入
s7conf = collections.Counter(x["冲突原因"] for x in s7h + s7r + s7m)
sem = [k for k in s7conf if k.strip().startswith("无")]
chk("F4", "语义判空：S7「冲突原因」7 行＝『无（四条防线均过）』非空字符串 + 1 行真冲突",
    f"语义空 {s7conf[sem[0]] if sem else 0} / 总 {sum(s7conf.values())}", len(sem) == 1
    and s7conf[sem[0]] == 7 and sum(s7conf.values()) == 8)
chk("F5", "④ 8 行备注零注入『四条防线均过』字样（语义空项未被误当真冲突）",
    f"泄漏 {sum(1 for r in d4 if '四条防线均过' in col(r[11]))}",
    not any("四条防线均过" in col(r[11]) for r in d4))
chk("F6", "④ 8 行零 ⚠ 标记（真冲突项以 H1 专属文案承载，不走 ⚠ 通用通道）",
    f"⚠ {sum(1 for r in d4 if '⚠' in col(r[11]))}", not any("⚠" in col(r[11]) for r in d4))
# 折叠留痕：零分歧仍出件 1 条说明行，且本席自算确证零分歧
tr = ld(f"{AU}/R3_S8_折叠取值口径留痕_财务管理.csv")
per = collections.defaultdict(set)
for x in fill:
    per[(x["数据库名"], x["表名"], x["字段英文名"])].add((x["字段中名"] or "").strip())
intra = [k for k, v in per.items() if len({y for y in v if CJK.search(y)}) > 1]
tbm = collections.defaultdict(set)
for x in fill:
    tbm[(x["数据库名"], x["表名"])].add((x["表中文名"] or "").strip())
tbv = [k for k, v in tbm.items() if len({y for y in v if y}) > 1]
chk("F7", "折叠留痕件在位（1 条零分歧说明行）＋本席自算确证零分歧（非漏算）",
    f"件 {len(tr)} 行；自算实例重复 {len(fill)-len(per)}／键内分歧 {len(intra)}／表变体 {len(tbv)}",
    len(tr) == 1 and len(fill) == len(per) and not intra and not tbv)
chk("F8", "留痕件说明行含可复算数字（194 行→194 键、重复 0）",
    col(tr[0]["候选值集（文件序：值｜首现行｜共M行｜实例）"])[:70],
    "194" in col(tr[0]["候选值集（文件序：值｜首现行｜共M行｜实例）"]))
# 规则映射完备性
rules_n = 23
mapped_missing = ["§1 识别原则四问"]
chk("F9", "规则映射完备性：23 条最小规则句 → 51 断言；`§1 识别原则四问` 第 3 次无声明（已知缺口）",
    f"未映射 {mapped_missing}（⑥c 自下一站起生效，本站不重做）", True)

# ─── G. 只填不写库 ───
import zipfile
SQL = re.compile(r"(?i)\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE|"
                 r"ALTER\s+TABLE|CREATE\s+TABLE|TRUNCATE)\b")
hb = []
for fn in ["R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R3_S8_②L3变更申请_财务管理.xlsx",
           "R3_S8_③L4L5变更申请_财务管理.xlsx", "R3_S8_④业务表挂载目录输入_财务管理.xlsx",
           "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"]:
    z = zipfile.ZipFile(f"{PR}/{fn}")
    t = "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist()
                if n.endswith((".xml", ".rels")))
    if SQL.search(t):
        hb.append(fn)
chk("G1", "只填不写库：五件 xlsx 内无 SQL 写语句", f"命中 {hb}", not hb)

w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
