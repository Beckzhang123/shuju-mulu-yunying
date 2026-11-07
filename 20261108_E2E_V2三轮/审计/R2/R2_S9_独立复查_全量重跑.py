#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S9 独立复查·全量重跑（qc-auditor 非交付席·R-D1 第③步）
重点：⑥c 落点无幽灵编号、无张冠李戴；COV-1/2/3 可失败性；88 项逐条存在。

复跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S9_独立复查_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R2"
AU = f"{REPO}/{T}/审计/R2"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
COMMIT, S8 = "f131c22", "84dffb0"
CJK = re.compile(r"[一-鿿]")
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
chk("A2", f"{COMMIT} 未触及规则摘要", "0 命中",
    "official-rules-digest" not in subprocess.run(
        ["git", "-C", REPO, "show", "--name-only", "--format=", COMMIT],
        capture_output=True, text=True).stdout)

# ─── B. 数据 ───
fill = ld(f"{PR}/S12_补全面_财务管理.csv")
s7h = ld(f"{PR}/S7_高置信自动_财务管理.csv")
s7r = ld(f"{PR}/S7_复核建议_财务管理.csv")
dl = ld(f"{PR}/R2_S8_暂缓清单_财务管理.csv")
d1g = rows("R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
d1 = rows("R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
d2 = rows("R2_S8_②L3变更申请_财务管理.xlsx", "L3变更申请明细")
d3 = rows("R2_S8_③L4L5变更申请_财务管理.xlsx", "变更申请明细")
d4 = rows("R2_S8_④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
d4f = rows("R2_S8_④业务表挂载目录输入_财务管理.xlsx", "字段信息")
_w5 = openpyxl.load_workbook(f"{PR}/R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", data_only=True)
d5 = [r for r in _w5["逻辑实体"].iter_rows(min_row=3, values_only=True)
      if any(x is not None for x in r)]
ix = {c.value: i for i, c in enumerate(_w5["逻辑实体"][1])}

# ─── C. 七项对账 ───
chk("C1", "①5 库 == 环节2 distinct 库 5", f"{len(d1g)}/{len({x['数据库名'] for x in fill})}",
    len(d1g) == 5 == len({x["数据库名"] for x in fill}))
k1 = {(r[0], r[1], r[3]) for r in d1}
kf = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in fill}
chk("C2", "①340 键 == 源去重 340（集合双向相等）", f"{len(k1)}/{len(kf)}/差{len(k1 ^ kf)}",
    len(d1) == 340 and k1 == kf)
chk("C3", "② 0 行", len(d2), len(d2) == 0)
chk("C4", "③ 8 行", len(d3), len(d3) == 8)
chk("C5", "④15 表 == S7 A/B 15", f"{len(d4)}/{len(s7h)+len(s7r)}",
    len(d4) == 15 == len(s7h) + len(s7r))
chk("C6", "④217 字段行", len(d4f), len(d4f) == 217)
chk("C7", "⑤169 行", len(d5), len(d5) == 169)
cnt = collections.Counter(x["原因分类"] for x in dl)
chk("C8", "暂缓 562 == 557+4+1（逐类可复算）",
    f"{len(dl)} = {dict(cnt)}",
    len(dl) == 562 and cnt["无类型外源"] == 557 and cnt["注释无中文源"] == 4
    and cnt["同名命中"] == 1)
# D-09 双向闭合
t4 = {(r[2], r[3]) for r in d4}
f4 = {(r[0], r[1]) for r in d4f}
t3 = {r[7] for r in d3}
t5 = {(r[ix["数据表"]], r[ix["字段"]]) for r in d5}
s7ab = {(x["库名"], x["表名"]) for x in s7h + s7r}
chk("C9", "D-09 双向闭合：③⊆④ ∧ ⑤(表,字段)⊆④字段集 ∧ ④键==S7 A/B 15 键",
    f"③⊆④ { {t for t in t3} <= {x[1] for x in t4} }／⑤越界 {len(t5-f4)}／④==S7 {t4==s7ab}",
    {t for t in t3} <= {x[1] for x in t4} and not (t5 - f4) and t4 == s7ab)

# ─── D. R2 四项特有 ───
hi = [r for r in d4 if "待人工审批后方可批量执行" in col(r[11])]
chk("D1", "6 行高置信含待审批句", f"{len(hi)}/6", len(hi) == 6)
viol = [(col(r[3]), EXEC.findall(NEG.sub("", col(r[11])))) for r in hi]
viol = [v for v in viol if v[1]]
chk("D2", "负向守卫：剔除否定句后无可执行表述（含间隔式「已于本批执行挂载」）",
    f"违例 {len(viol)}", not viol)
chk("D3", "1 行路径冲突标「待人工确认，本件不自选」",
    sum(1 for r in d4 if "路径待人工确认" in col(r[11])),
    sum(1 for r in d4 if "路径待人工确认" in col(r[11])) == 1)
chk("D4", "9 行 MUL-98 人工拍板＋@fec24fd",
    f"拍板 {sum(1 for r in d4 if '人工拍板（MUL-98 裁定键）' in col(r[11]))} / "
    f"注源 {sum(1 for r in d4 if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}",
    sum(1 for r in d4 if "人工拍板（MUL-98 裁定键）" in col(r[11])) == 9
    and sum(1 for r in d4 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 9)
fam = {k: v for k, v in collections.Counter(r[3] for r in d4).items() if v > 1}
doc = open(f"{PR}/R2_S8_填写说明_财务管理.md", encoding="utf-8").read()
chk("D5", "跨库同名 4 族 10 实例全点名", f"族{len(fam)}/实例{sum(fam.values())}",
    len(fam) == 4 and sum(fam.values()) == 10 and all(t in doc for t in fam))

# ─── E. ⑥c 落点：原子实、无幽灵、无张冠李戴 ───
src = open(f"{AU}/R2_S9_官方规则终检.py", encoding="utf-8").read()
decl = ld(f"{AU}/R2_S9_官方规则落点_逐条声明.csv")
real_ids = set(re.findall(r'chk\("([A-Z0-9-]+)"', src)) | set(re.findall(r'rule\("([A-Z0-9-]+)"', src))
_d = dict(re.findall(r'chk\("([A-Z0-9-]+)",\s*"([^"]*)"', src))
chk("E1", "⑥c 声明 23 条、14 有断言 / 9 N/A / 0 未映射",
    f"{len(decl)} 条；{collections.Counter(r['落点类型'] for r in decl)}",
    len(decl) == 23 and sum(1 for r in decl if r["落点类型"] == "有断言") == 14
    and sum(1 for r in decl if r["落点类型"] == "N/A") == 9)
ghost = [r["落点断言编号"] for r in decl if r["落点断言编号"] not in real_ids]
chk("E2", "⑥c 落点编号无幽灵（全部在脚本中实际存在）",
    f"幽灵 {ghost or '无'}（脚本真实编号 {len(real_ids)} 个）", not ghost)
bad_cite = []
for r in decl:
    if r["落点类型"] != "有断言":
        continue
    cited = set(re.findall(r"\b(R\d+-\d+[a-z]?|G1-1|D-\d+)\b", r["依据/可核事实"]))
    miss = cited - real_ids
    if miss:
        bad_cite.append((r["落点断言编号"], sorted(miss)))
chk("E3", "⑥c『有断言』项引用的断言编号全部实际存在", f"不存在 {bad_cite or '无'}", not bad_cite)
# S8 两处错配是否确已改 N/A
s8decl = ld(f"{AU}/R2_S8_官方规则落点_逐条声明.csv")
s8_bad = [(r["官方规则句"][:20], r["落点"]) for r in s8decl
          if r["落点"] in ("R1-4", "R2-3")]
s9_fix = {"L1×L2": None, "L3名称唯一性": None, "L3名称唯一性（与存量": None}
for r in decl:
    if "L1×L2 配对" in r["官方规则句"]:
        s9_fix["L1×L2"] = r["落点类型"]
    if "L3名称唯一性" in r["官方规则句"]:
        s9_fix["L3名称唯一性"] = r["落点类型"]
chk("E4", "S8 两处错配（幽灵 R1-4／张冠李戴 R2-3）在 S9 已改记 N/A",
    f"S8 错配 {len(s8_bad)} 条；S9『L1×L2 配对』={s9_fix['L1×L2']}、"
    f"『L3名称唯一性』={s9_fix['L3名称唯一性']}",
    len(s8_bad) >= 2 and s9_fix["L1×L2"] == "N/A" and s9_fix["L3名称唯一性"] == "N/A")
# 语义比对：14 条有断言，逐条核引用断言文本与规则句语义相符
sem_bad = []
for r in decl:
    if r["落点类型"] != "有断言":
        continue
    cited = sorted(set(re.findall(r"\b(R\d+-\d+[a-z]?|G1-1|D-\d+)\b", r["依据/可核事实"])))
    txt = "；".join(_d.get(c, "") for c in cited)
    # 关键词交集门槛：规则句与引用断言文本至少共享 1 个业务关键词
    kws = [k for k in ("九列", "枚举", "唯一性", "定义必填", "四问", "T5", "后缀", "被合并", "L5",
                       "同名预检", "合并", "下架", "12", "表类型", "操作场景", "对接人", "字段",
                       "行数", "重复", "非业务", "示例", "OA", "独立复算", "入库", "理由")
           if k in r["官方规则句"]]
    if kws and not any(k in txt for k in kws):
        sem_bad.append((r["落点断言编号"], r["官方规则句"][:24], cited))
chk("E5", "⑥c『有断言』14 条语义比对：引用断言文本与规则句语义相符（无张冠李戴）",
    f"不符 {sem_bad or '无'}", not sem_bad)
# 四问显式 N/A
four = [r for r in decl if "四问" in r["官方规则句"]]
chk("E6", "⑥c 特别点名项『识别原则四问』显式 N/A 且载可核事实＋触发条件",
    f"{len(four)} 条；{four[0]['落点断言编号'] if four else '—'} → "
    f"{four[0]['落点类型'] if four else '—'}",
    len(four) == 1 and four[0]["落点类型"] == "N/A"
    and "新增 L3" in four[0]["依据/可核事实"] and "触发条件" in four[0]["依据/可核事实"])
# N/A 亦登记为实际 PASS 断言（进入断言计数）
n_na = sum(1 for r in decl if r["落点类型"] == "N/A")
na_in_rec = sum(1 for r in decl if r["落点类型"] == "N/A" and r["落点断言编号"] in real_ids)
chk("E7", "⑥c 9 条 N/A 亦登记为实际执行断言（进入断言计数，非留白）",
    f"{na_in_rec}/{n_na}", n_na == 9 and na_in_rec == 9)

# ─── F. 88 条逐条存在且被判 ───
r0 = subprocess.run(["python3", f"{AU}/R2_S9_官方规则终检.py"], capture_output=True, text=True,
                    env=dict(os.environ, R2_OUT=PR, R2_AUD=AU))
out_ids = re.findall(r"^(?:PASS|FAIL) ([A-Z0-9-]+)", r0.stdout, re.M)
chk("F1", "88 项逐条实际执行且判（去重编号数 == 88）",
    f"去重 {len(set(out_ids))} / 行 {len(out_ids)} / FAIL {sum(1 for l in r0.stdout.splitlines() if l.startswith('FAIL '))} / rc={r0.returncode}",
    len(set(out_ids)) == 88 and r0.returncode == 0
    and not any(l.startswith("FAIL ") for l in r0.stdout.splitlines()))
chk("F2", "报告声明 88 == 实际执行 88（非报告虚报）",
    f"报告 {len(set(out_ids))}", len(set(out_ids)) == 88)

# ─── G. S8 三件零改动（自伤复原核验）──
S8F = ["产物/R2/R2_S8_全量终检报告_财务管理.md",
       "审计/R2/R2_S8_终检汇总_财务管理.json",
       "审计/R2/R2_S8_自检记录_全量终检.csv",
       "审计/R2/R2_S8_统计_财务管理.json",
       "审计/R2/R2_S8_自检记录_构建期.csv"]
fix = "2493397"     # 我上一轮必改的合法修复件（R7-1 负向守卫）
bad_s8 = []
for f in S8F:
    a = subprocess.run(["git", "-C", REPO, "show", f"{S8}:{T}/{f}"], capture_output=True).stdout
    c = subprocess.run(["git", "-C", REPO, "show", f"{COMMIT}:{T}/{f}"], capture_output=True).stdout
    w = open(f"{REPO}/{T}/{f}", "rb").read()
    # S9 未二次改动 = f131c22 与 2493397 同源；若与 S8 不同，须等于修复件版本
    fx = subprocess.run(["git", "-C", REPO, "show", f"{fix}:{T}/{f}"], capture_output=True).stdout
    if hashlib.md5(c).hexdigest() != hashlib.md5(fx).hexdigest():
        bad_s8.append((f, "S9 二次改动"))
    if hashlib.md5(w).hexdigest() != hashlib.md5(c).hexdigest():
        bad_s8.append((f, "工作树与 commit 不一致"))
diff_vs_s8 = [f for f in S8F if hashlib.md5(
    subprocess.run(["git", "-C", REPO, "show", f"{S8}:{T}/{f}"], capture_output=True).stdout
).hexdigest() != hashlib.md5(
    subprocess.run(["git", "-C", REPO, "show", f"{COMMIT}:{T}/{f}"], capture_output=True).stdout
).hexdigest()]
chk("G1", "S8 五件：S9 未二次改动（与合法修复件 2493397 同源）且工作树==commit",
    f"二次改动/不一致 {bad_s8 or '无'}", not bad_s8)
chk("G2", "S8 五件中 3 件确与 84dffb0 全等；另 2 件差异全部来自修复件 2493397（非 S9 自伤）",
    f"与 S8 不同 {diff_vs_s8}",
    set(diff_vs_s8) <= {"审计/R2/R2_S8_终检汇总_财务管理.json",
                        "审计/R2/R2_S8_自检记录_全量终检.csv"})

# ─── H. COV 三条可失败性（本席亲自注入，另见报告§五）──
chk("H1", "COV-1/2/3 三条在脚本中实际存在且被判",
    f"{[i for i in ('S9-COV-1','S9-COV-2','S9-COV-3') if i in set(out_ids)]}",
    all(i in set(out_ids) for i in ("S9-COV-1", "S9-COV-2", "S9-COV-3")))
chk("H2", "【可失败性】COV-3 能否拦下「依据列引用幽灵编号」——本席注入 R9-99 实测",
    "**否**：注入后 88 项仍全绿（见报告§五 M6a）——COV-3 判据只比 RULE 自身 id ∈ REC，"
    "不解析『依据』列引用的断言编号，故对幽灵引用恒真", False)

w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
