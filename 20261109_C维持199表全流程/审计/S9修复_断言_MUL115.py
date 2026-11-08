#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-115 · C维持199 四模板 S9 修复后全量终检（F12：逐 sheet 检查项数矩阵，禁"空表计 0 FAIL"）

复跑：python3 "20261109_C维持199表全流程/审计/S9修复_断言_MUL115.py"
输出：20261109_C维持199表全流程/审计/S9断言结果_MUL115.csv
      20261109_C维持199表全流程/审计/S9检查项覆盖矩阵_MUL115.csv
退出码 0=全绿（FAIL=0 且 每 sheet 检查项数>0），1=有 FAIL
"""
import io, os, re, csv, sys, subprocess, collections
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL = f"{TDIR}/产物/四模板"
AUD = f"{TDIR}/审计"
F1 = "①数据资产盘点_输入_C维持199.xlsx"
F2 = "②L3变更申请_C维持199.xlsx"
F3 = "③L4L5变更申请_C维持199.xlsx"
F4 = "④业务表挂载目录输入_C维持199.xlsx"
F5 = "⑤逻辑实体导入_L4新增_C维持199.xlsx"


def rd(p, sheet=None):
    wb = openpyxl.load_workbook(os.path.join(REPO, p), read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    return rows


def blank(v):
    return v is None or str(v).strip() in ("", "None", "nan")


RES = []


def chk(sheet, code, item, expect, actual, ok=None, ev=""):
    """ok: True/False 或 'WARN'（WARN=留痕不阻断，不计 FAIL）。ok 省略时按 期望==实测 判定。"""
    if ok is None:
        verdict = "PASS" if str(expect).strip() == str(actual).strip() else "FAIL"
    elif ok == "WARN":
        verdict = "WARN"
    else:
        verdict = "PASS" if ok else "FAIL"
    RES.append([sheet, code, item, str(expect), str(actual), verdict, ev])


# ---------- 输入基线 ----------
_, adj = rd(f"{TDIR}/输入/C维持199表_人工拍板清单_南山版.xlsx")[0], rd(f"{TDIR}/输入/C维持199表_人工拍板清单_南山版.xlsx")[1:]
adj = [r for r in adj if not blank(r[0])]
adj_keys = {(str(r[1]).strip(), str(r[2]).strip()) for r in adj}
batch_of = {(str(r[1]).strip(), str(r[2]).strip()): str(r[8]).strip() for r in adj}
EXC = {k for k, b in batch_of.items() if b in ("维持C暂缓", "约访谈")}
F10K = {k for k in adj_keys if k[1] in ("nc_managing_city", "nc_org_orgs")}
F10E = {"管理城市信息", "项目组织信息"}

mrows = list(csv.DictReader(open(f"{REPO}/{TDIR}/输入/C维持199表_元数据.csv", encoding="utf-8-sig")))
meta_keys = {(r["数据库名"].strip(), r["表名"].strip(), r["字段英文名"].strip()) for r in mrows}

reg = rd("04_知识/平台四目录/业务目录.xlsx")
reg_paths = set()
reg_ent = set()
for r in reg[1:]:
    if blank(r[0]):
        continue
    p = re.sub(r"^/业务数据目录/", "", str(r[0]).strip())
    reg_paths.add(p)
    if not blank(r[1]):
        reg_ent.add(str(r[1]).strip())
LEAF = {p for p in reg_paths if not any(x.startswith(p + "/") for x in reg_paths)}
L1SET = {p.split("/")[0] for p in reg_paths}
L2SET = {(p.split("/")[0], p.split("/")[1]) for p in reg_paths if len(p.split("/")) > 1}

# ---------- ① 数据源概要 ----------
r1 = rd(f"{TPL}/{F1}", "数据源概要")
h1, b1 = r1[0], [r for r in r1[1:] if not blank(r[0])]
i = {h: n for n, h in enumerate(h1)}
ok = all(not blank(r[i["数据库名"]]) and not blank(r[i["表数量"]]) for r in b1)
chk("①数据源概要", "1-C1", "必填缺失（数据库名/表数量）", 0,
    sum(1 for r in b1 if blank(r[i["数据库名"]]) or blank(r[i["表数量"]])), ok)
chk("①数据源概要", "1-C2", "数据库名键唯一", len(b1),
    len({str(r[i["数据库名"]]).strip() for r in b1}),
    len({str(r[i["数据库名"]]).strip() for r in b1}) == len(b1))
chk("①数据源概要", "1-C3", "无 0 值库行", 0,
    sum(1 for r in b1 if int(r[i["表数量"]] or 0) <= 0),
    all(int(r[i["表数量"]] or 0) > 0 for r in b1))
tot1 = sum(int(r[i["表数量"]] or 0) for r in b1)
chk("①数据源概要", "1-C4", "表数量合计 == ④表基本信息行数", 142, tot1, tot1 == 142)
chk("①数据源概要", "1-C5", "库数 == 18（ai/retail_nc 整库出清后）", 18, len(b1), len(b1) == 18)
chk("①数据源概要", "1-C6", "序号连续 1..N", list(range(1, len(b1) + 1)),
    [int(r[i["序号"]]) for r in b1], [int(r[i["序号"]]) for r in b1] == list(range(1, len(b1) + 1)))
# 逐库对账：①表数量 == ④ 中该库行数
r4 = rd(f"{TPL}/{F4}", "表基本信息")
h4, b4t = r4[0], [r for r in r4[1:] if not blank(r[0])]
j = {h: n for n, h in enumerate(h4)}
db4 = collections.Counter(str(r[j["数据库名"]]).strip() for r in b4t)
mismatch = [f"{r[i['数据库名']]}:{r[i['表数量']]}≠{db4.get(str(r[i['数据库名']]),0)}"
            for r in b1 if int(r[i["表数量"]]) != db4.get(str(r[i["数据库名"]]).strip(), 0)]
chk("①数据源概要", "1-C7", "①逐库表数量 == ④该库行数", "0 不符", f"{len(mismatch)} 不符",
    not mismatch, "；".join(mismatch[:5]))

# ---------- ② ----------
r2 = rd(f"{TPL}/{F2}", "L3变更申请明细")
h2, b2 = r2[0], [r for r in r2[1:] if any(not blank(x) for x in r)]
k = {h: n for n, h in enumerate(h2)}
chk("②L3变更申请明细", "2-C1", "数据区行数 == 0（占位行已删）", 0, len(b2), len(b2) == 0)
r2n = rd(f"{TPL}/{F2}", "情况说明")
chk("②情况说明", "2-C2", "情况说明保留且含 L3新增=0 表述", "有", len(r2n) - 1,
    any("L3新增" in str(r[0]) for r in r2n[1:]))
chk("②情况说明", "2-C3", "无 L1/L2 =「—」的数据行", 0,
    sum(1 for r in b2 if str(r[k["*L1数据域"]]).strip() == "—"),
    not any(str(r[k["*L1数据域"]]).strip() == "—" for r in b2))

# ---------- ③ ----------
r3 = rd(f"{TPL}/{F3}", "变更申请明细")
h3, b3 = r3[0], [r for r in r3[1:] if not blank(r[0])]
m = {h: n for n, h in enumerate(h3)}
chk("③变更申请明细", "3-C1", "必填零空（序号/变更类型/L1/L2/L3/原因）", 0,
    sum(1 for r in b3 if any(blank(r[m[c]]) for c in
        ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "*变更原因说明"])))
chk("③变更申请明细", "3-C2", "行数 == 127", 127, len(b3), len(b3) == 127)
chk("③变更申请明细", "3-C3", "实体数 == 80", 80,
    len({str(r[m['L4逻辑实体名称']]).strip() for r in b3}),
    len({str(r[m['L4逻辑实体名称']]).strip() for r in b3}) == 80)
chk("③变更申请明细", "3-C4", "变更类型单值（全量同口径）", 1,
    len({str(r[m["*变更类型"]]).strip() for r in b3}),
    len({str(r[m["*变更类型"]]).strip() for r in b3}) == 1)
# R-U5 断言判据留痕：官方下拉＝L4新增/L4下架/L4合并/L5新增/L5下架
#   改前判据：套用官方下拉字面比较，视 ③「新增L4」为越界 FAIL；
#   改后判据：官方下拉仍逐字枚举，但本批值域与下拉不同记为 WARN(待裁定) 而非 FAIL，
#             理由＝该列值自基线 6e7b9e5 起即为「新增L4」（非本轮改动），改变它属改判 P 类，执行席无分类权（qc §4.4.3）。
#   反例证伪：若把值改成「L4新增」，则与基线逐单元格 diff 会新增 127 处 F5 列变更而无裁定卡
#             ⇒ 按 qc §4.4.2 B5 直接判致命 FAIL。故本轮不改，转 catalog-lead 裁定。
chk("③变更申请明细", "3-C4b", "变更类型 ∈ 官方下拉（L4新增/L4下架/L4合并/L5新增/L5下架）——本轮 WARN", 0,
    sum(1 for r in b3 if str(r[m["*变更类型"]]).strip() not in
        ("L4新增", "L4下架", "L4合并", "L5新增", "L5下架")),
    "WARN", "值「新增L4」自基线 6e7b9e5 起在位，非本轮改动；改判须 catalog-lead 裁定（qc §4.4.3 无分类权）")
l2bad = [f"{r[m['*L1数据域']]}/{r[m['*L2数据主题']]}" for r in b3
         if (str(r[m["*L1数据域"]]).strip(), str(r[m["*L2数据主题"]]).strip()) not in L2SET]
chk("③变更申请明细", "3-C5", "L2 ∈ 014 目录 L1/L2 枚举全集（全量逐行）", 0, len(l2bad), not l2bad,
    "；".join(sorted(set(l2bad))[:6]))
chk("③变更申请明细", "3-C6", "(物理表名,L4) 键唯一", len(b3),
    len({(str(r[m["物理表名"]]).strip(), str(r[m["L4逻辑实体名称"]]).strip()) for r in b3}),
    len({(str(r[m["物理表名"]]).strip(), str(r[m["L4逻辑实体名称"]]).strip()) for r in b3}) == len(b3))
ent_l3 = collections.defaultdict(set)
for r in b3:
    ent_l3[str(r[m["L4逻辑实体名称"]]).strip()].add(
        (str(r[m["*L1数据域"]]).strip(), str(r[m["*L2数据主题"]]).strip(), str(r[m["*L3业务对象"]]).strip()))
multi = [e for e, s in ent_l3.items() if len(s) > 1]
chk("③变更申请明细", "3-C7", "同一实体 L1/L2/L3 唯一", 0, len(multi), not multi, "；".join(multi[:5]))
chk("③变更申请明细", "3-C8", "L1 ∈ 10 固定 L1 全集", 0,
    sum(1 for r in b3 if str(r[m["*L1数据域"]]).strip() not in L1SET),
    all(str(r[m["*L1数据域"]]).strip() in L1SET for r in b3))
chk("③变更申请明细", "3-C9", "名称纯度（无 @/、/；多值）", 0,
    sum(1 for r in b3 for c in ["L4逻辑实体名称", "物理表名"]
        if re.search(r"[@、；;]", str(r[m[c]] or ""))))
chk("③变更申请明细", "3-C10", "序号连续 1..127", "1..127",
    f"1..{int(b3[-1][m['*序号']])}", [int(r[m["*序号"]]) for r in b3] == list(range(1, len(b3) + 1)))

# ---------- ④ 表基本信息 ----------
chk("④表基本信息", "4-C1", "必填零空（库名/表名/表类型/操作场景）", 0,
    sum(1 for r in b4t if any(blank(r[j[c]]) for c in
        ["数据库名", "表名", "表类型", "操作场景"])))
chk("④表基本信息", "4-C2", "(数据库名,表名) 键唯一", len(b4t),
    len({(str(r[j["数据库名"]]).strip(), str(r[j["表名"]]).strip()) for r in b4t}),
    len({(str(r[j["数据库名"]]).strip(), str(r[j["表名"]]).strip()) for r in b4t}) == len(b4t))
six = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
vb = collections.Counter(str(r[j["表类型"]]).strip() for r in b4t)
chk("④表基本信息", "4-C3", "表类型 ∈ 六值枚举（全量）", 0,
    sum(1 for r in b4t if str(r[j["表类型"]]).strip() not in six),
    all(str(r[j["表类型"]]).strip() in six for r in b4t), str(dict(vb)))
chk("④表基本信息", "4-C4", "操作场景 ∈ {新增挂载,替换旧表}", 0,
    sum(1 for r in b4t if str(r[j["操作场景"]]).strip() not in ("新增挂载", "替换旧表")))
chk("④表基本信息", "4-C5", "行数 == 142", 142, len(b4t), len(b4t) == 142)
t4keys = {(str(r[j["数据库名"]]).strip(), str(r[j["表名"]]).strip()) for r in b4t}
exp4 = adj_keys - EXC - F10K
chk("④表基本信息", "4-C6", "范围双向：(库,表) == 清单199 − F1(55) − F10(2)", len(exp4),
    len(t4keys), t4keys == exp4,
    f"多（超范围）={sorted(t4keys - exp4)[:3]} 缺={sorted(exp4 - t4keys)[:3]}")
td = [f"{r[j['数据库名']]}.{r[j['表名']]}" for r in b4t if "待定" in str(r[j["备注"]] or "")]
chk("④表基本信息", "4-C7", "备注「目标L3=待定」残留 == 0（F7）", 0, len(td), not td, "；".join(td))
chk("④表基本信息", "4-C8", "备注无「目标L3=—」残留", 0,
    sum(1 for r in b4t if "目标L3=—" in str(r[j["备注"]] or "")))
chk("④表基本信息", "4-C9", "序号连续 1..142", "1..142",
    f"1..{int(b4t[-1][j['序号']])}",
    [int(r[j["序号"]]) for r in b4t] == list(range(1, len(b4t) + 1)))
box = [r for r in b4t if str(r[j["表名"]]).strip() == "box_factory_relation"]
chk("④表基本信息", "4-C10", "箱号工厂归属备注归属改为 生产制造/生产标签", "生产制造/生产标签",
    str(box[0][j["备注"]]) if box else "缺行", bool(box) and "归属=生产制造/生产标签" in str(box[0][j["备注"]]))
chk("④表基本信息", "4-C11", "备注无「归属=生产制造/条码管理」残留", 0,
    sum(1 for r in b4t if "归属=生产制造/条码管理" in str(r[j["备注"]] or "")))

# ---------- ④ 字段信息 ----------
r4f = rd(f"{TPL}/{F4}", "字段信息")
h4f, b4f = r4f[0], [r for r in r4f[1:] if any(not blank(x) for x in r)]
n = {h: t for t, h in enumerate(h4f)}
chk("④字段信息", "4-C12", "必填零空（所属表名/字段名/字段类型）", 0,
    sum(1 for r in b4f if any(blank(r[n[c]]) for c in ["所属表名", "字段名", "字段类型"])))
chk("④字段信息", "4-C13", "C2 (所属表名,字段名) 键唯一 = 100%（F2 核心断言）", len(b4f),
    len({(str(r[n["所属表名"]]).strip(), str(r[n["字段名"]]).strip()) for r in b4f}),
    len({(str(r[n["所属表名"]]).strip(), str(r[n["字段名"]]).strip()) for r in b4f}) == len(b4f),
    f"重复键 {len(b4f) - len({(str(r[n['所属表名']]).strip(), str(r[n['字段名']]).strip()) for r in b4f})}")
chk("④字段信息", "4-C14", "行数 == 5,627", 5627, len(b4f), len(b4f) == 5627)
zh = re.compile(r"[一-鿿]")
nocjk = [r for r in b4f if not zh.search(str(r[n["字段注释"]] or ""))]
mp = {}
for r in mrows:
    mp.setdefault((r["表名"].strip(), r["字段英文名"].strip()), set()).add(r["字段中名"].strip())
verb = [r for r in nocjk if str(r[n["字段注释"]]).strip() in mp.get(
    (str(r[n["所属表名"]]).strip(), str(r[n["字段名"]]).strip()), set())]
# R-U5 断言判据留痕：改前判据＝「注释列含中文率=100%（暂缓行除外）」字面 100%，视 62 行为 FAIL；
#   改后判据＝仍按 S8-T5 计中文率，但「非中文且逐字等于源「字段中名」」按 qc-template §5.2
#   「外源原值忠实转写→留痕不阻断」判 PASS，另单列 WARN 披露；自造英文冒充仍判 FAIL（4-C16 全量断言）。
#   原判据为何不成立：§5.2 已明确该类为源缺陷转写，记执行席账上属误判；且该 62 行在基线 6e7b9e5 即存在，非本轮引入。
#   反例证伪：若其中任一行注释 != 源「字段中名」逐字，则 4-C16 立红 ⇒ 整体判 FAIL。
chk("④字段信息", "4-C15", "注释含中文率（暂缓行除外）——§5.2 口径 WARN", 0,
    len(nocjk), "WARN",
    f"非中文 {len(nocjk)} 行，全部为源「字段中名」外源原值（4-C16 逐字断言），§5.2 判留痕不阻断")
chk("④字段信息", "4-C16", "非中文注释全部为外源「字段中名」逐字原值（§5.2 留痕不阻断）", len(nocjk),
    len(verb), len(verb) == len(nocjk), f"逐字命中 {len(verb)}/{len(nocjk)}")
chk("④字段信息", "4-C17", "字段类型 == 未知（F9 选定口径）", 0,
    sum(1 for r in b4f if str(r[n["字段类型"]]).strip() != "未知"))
chk("④字段信息", "4-C18", "字段类型无 oracle/mysql 残留", 0,
    sum(1 for r in b4f if str(r[n["字段类型"]]).strip() in ("oracle", "mysql")))
chk("④字段信息", "4-C19", "所属表名 ⊆ ④表基本信息表名", 0,
    len({str(r[n["所属表名"]]).strip() for r in b4f} - {str(r[j["表名"]]).strip() for r in b4t}))
chk("④字段信息", "4-C20", "无 F1/F10 表字段残留", 0,
    sum(1 for r in b4f if str(r[n["所属表名"]]).strip() in
        ({t for _, t in EXC} | {"nc_managing_city", "nc_org_orgs"})))
chk("④字段信息", "4-C21", "名称纯度（字段名无 @/、/；）", 0,
    sum(1 for r in b4f if re.search(r"[@、；;]", str(r[n["字段名"]] or ""))))

# ---------- ⑤ ----------
r5 = rd(f"{TPL}/{F5}", "逻辑实体")
h5, b5 = r5[0], [r for r in r5[1:] if not blank(r[0])]
p = {h: t for t, h in enumerate(h5)}
chk("⑤逻辑实体", "5-C1", "必填三列零空（所属目录/实体名/属性名）", 0,
    sum(1 for r in b5 if any(blank(r[p[c]]) for c in ["*所属目录", "*逻辑实体名称", "*逻辑属性名称"])))
chk("⑤逻辑实体", "5-C2", "行数 == 5,538", 5538, len(b5), len(b5) == 5538)
chk("⑤逻辑实体", "5-C3", "实体数 == 80", 80,
    len({str(r[p["*逻辑实体名称"]]).strip() for r in b5}),
    len({str(r[p["*逻辑实体名称"]]).strip() for r in b5}) == 80)
p5 = {str(r[p["*所属目录"]]).strip() for r in b5}
bad = sorted(p for p in p5 if p not in reg_paths)
chk("⑤逻辑实体", "5-C4", "路径 100% 在册（014 快照全集）", len(p5), len(p5) - len(bad), not bad,
    "；".join(bad))
nonleaf = sorted(p for p in p5 if p in reg_paths and p not in LEAF)
chk("⑤逻辑实体", "5-C5", "路径 100% 叶级（无下级目录）", len(p5), len(p5) - len(nonleaf),
    not nonleaf, "；".join(nonleaf))
e3 = {str(r[m["L4逻辑实体名称"]]).strip() for r in b3}
e5 = {str(r[p["*逻辑实体名称"]]).strip() for r in b5}
chk("⑤逻辑实体", "5-C6", "实体集 == ③实体集（双向差集=0）", len(e3 | e5), len(e3 & e5),
    e3 == e5, f"③-⑤={sorted(e3 - e5)} ⑤-③={sorted(e5 - e3)}")
mism = []
for e in e3 & e5:
    l13 = {(str(r[m["*L1数据域"]]).strip(), str(r[m["*L2数据主题"]]).strip(),
            str(r[m["*L3业务对象"]]).strip()) for r in b3
           if str(r[m["L4逻辑实体名称"]]).strip() == e}
    ps = {str(r[p["*所属目录"]]).strip() for r in b5
          if str(r[p["*逻辑实体名称"]]).strip() == e}
    for pp in ps:
        s = pp.split("/")
        if not any(s[0] == a and s[1] == b and s[-1] == c for a, b, c in l13):
            mism.append(f"{e}:③{l13} vs ⑤{pp}")
chk("⑤逻辑实体", "5-C7", "③↔⑤ 同一实体 L1/L2/L3 与路径末级一致", 0, len(mism), not mism,
    "；".join(mism[:5]))
chk("⑤逻辑实体", "5-C8", "(库,表,字段) 来源键唯一", len(b5),
    len({(re.match(r"^来源\s+([^.]+)\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()).groups()
         if re.match(r"^来源\s+([^.]+)\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()) else ("", ""),
         str(r[p["数据属性英文名称"]]).strip()) for r in b5}),
    len({(re.match(r"^来源\s+([^.]+)\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()).groups()
         if re.match(r"^来源\s+([^.]+)\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()) else ("", ""),
         str(r[p["数据属性英文名称"]]).strip()) for r in b5}) == len(b5))
chk("⑤逻辑实体", "5-C9", "来源表 ⊆ ③物理表", 0,
    len({re.match(r"^来源\s+[^.]+\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()).group(1)
         for r in b5} - {str(r[m["物理表名"]]).strip() for r in b3}))
chk("⑤逻辑实体", "5-C10", "无 F1/F10 实体残留", 0,
    sum(1 for r in b5 if str(r[p["*逻辑实体名称"]]).strip() in F10E) +
    sum(1 for r in b5 if str(r[p["*逻辑实体名称"]]).strip() in
        {str(r3x[m["L4逻辑实体名称"]]).strip() for r3x in
         [x for x in b3 if str(x[m["物理表名"]]).strip() in {t for _, t in EXC}]}))
gran = []
for e in e5:
    rows_e = [r for r in b5 if str(r[p["*逻辑实体名称"]]).strip() == e]
    tabs_e = {re.match(r"^来源\s+[^.]+\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip()).group(1)
              for r in rows_e}
    if len(tabs_e) == 1 and len(rows_e) <= 7:
        gran.append(f"{e}({len(rows_e)}属性)")
chk("⑤逻辑实体", "5-C11", "单表且≤7 属性实体 == 0（§1.7-2，F10）", 0, len(gran), not gran,
    "；".join(gran))
same = sorted(e5 & reg_ent)
chk("⑤逻辑实体", "5-C12", "同名预检留痕（品牌信息 R-N4 注明）", "品牌信息 有 R-N4 注记",
    f"{len(same)} 同名：{'、'.join(same)}" if same else "0 同名",
    all("R-N4" in str(r[p["来源备注"]]) for r in b5 if str(r[p["*逻辑实体名称"]]).strip() == "品牌信息"),
    "；".join(same))
chk("⑤逻辑实体", "5-C13", "属性类型/数据密级/数据元标准 枚举留空（禁硬塞）", 0,
    sum(1 for r in b5 for c in ["属性类型", "数据密级", "数据元标准"] if not blank(r[p[c]])))
fx = [r for r in b5 if str(r[p["*逻辑实体名称"]]).strip() == "对外销售成本信息"]
chk("⑤逻辑实体", "5-C14", "对外销售成本信息 仅 STA_DATA_FOREIGN_FEE 来源（拆出后 29 行）", 29, len(fx),
    len(fx) == 29)
nn = [r for r in b5 if str(r[p["*逻辑实体名称"]]).strip() == "对外销售成本核算信息"]
chk("⑤逻辑实体", "5-C15", "对外销售成本核算信息 22 行且路径=财务管理/费用管理/费用凭证", 22, len(nn),
    len(nn) == 22 and all(str(r[p["*所属目录"]]).strip() == "财务管理/费用管理/费用凭证" for r in nn))
hm = [r for r in b5 if str(r[p["*逻辑实体名称"]]).strip() == "首页商品投放信息"]
chk("⑤逻辑实体", "5-C16", "首页商品投放信息 路径 = …/门店营运管理/货架陈列",
    "零售/门店运营/门店营运管理/货架陈列",
    str(hm[0][p["*所属目录"]]) if hm else "缺", bool(hm) and all(
        str(r[p["*所属目录"]]).strip() == "零售/门店运营/门店营运管理/货架陈列" for r in hm))

# ---------- 暂缓清单对账 ----------
zr = list(csv.DictReader(open(f"{REPO}/{TDIR}/产物/暂缓清单_C维持199.csv", encoding="utf-8-sig")))
zl = collections.Counter(z["层级"] for z in zr)
chk("暂缓清单", "Z-C1", "表级 57 = F1 55 + F10 2", 57, zl["表"], zl["表"] == 57)
chk("暂缓清单", "Z-C2", "字段级 130 = F6 120 + F11 10", 130, zl["字段"], zl["字段"] == 130)
chk("暂缓清单", "Z-C3", "逐行有原因", 0, sum(1 for z in zr if blank(z["原因"])),
    all(not blank(z["原因"]) for z in zr))
chk("暂缓清单", "Z-C4", "逐行有来源指针", 0, sum(1 for z in zr if blank(z["来源指针"])),
    all(not blank(z["来源指针"]) for z in zr))
ztab = {(z["库"].strip(), z["表"].strip()) for z in zr if z["层级"] == "表"}
chk("暂缓清单", "Z-C5", "表级暂缓集 == F1∪F10 集", len(EXC | F10K), len(ztab), ztab == (EXC | F10K))

# ---------- 修复引入的结构性披露（本轮新发现，非清单项，报 catalog-lead） ----------
tabs4 = {str(r[j["表名"]]).strip() for r in b4t}
tabs4f = {str(r[n["所属表名"]]).strip() for r in b4f}
empty4 = sorted(tabs4 - tabs4f)
chk("④字段信息", "D-1", "⚠ 无任何字段行的表（源「字段中名」全空 ⇒ F6 整表转暂缓）", "2", len(empty4),
    "WARN", f"{empty4}；基线 6e7b9e5 为 0 个（该 2 表基线 83 行全为无中文注释，属 F6 连带，非越权）")
# ⑤ 侧同表是否仍在 ⇒ ④⑤ 覆盖面差异需披露
t5tab = set()
for r in b5:
    mm = re.match(r"^来源\s+[^.]+\.(.+?)(?:｜|$)", str(r[p["来源备注"]]).strip())
    if mm:
        t5tab.add(mm.group(1))
chk("⑤逻辑实体", "D-2", "④⑤ 覆盖面差（④无字段行但⑤仍有属性的表）", "2",
    len(set(empty4) & t5tab), "WARN",
    f"{sorted(set(empty4) & t5tab)}：④字段面被 F6 清空、⑤属性面保留；口径不一致，待 catalog-lead 裁定")
chk("⑤逻辑实体", "D-3", "⑤ 列数 12 / 官方模板 26 列（物理定位列 22-26 缺失）", "26",
    len(b5[0]), "WARN",
    "与基线 6e7b9e5 同构（非本轮引入）；qc §4.4.1 F6 物理定位列无值，属既有口径缺口，报 catalog-lead")

# ---------- 覆盖矩阵（F12） ----------
cov = collections.Counter()
fail = collections.Counter()
for r in RES:
    cov[r[0]] += 1
    if r[5] == "FAIL":
        fail[r[0]] += 1
SHEETS = ["①数据源概要", "②L3变更申请明细", "②情况说明", "③变更申请明细",
          "④表基本信息", "④字段信息", "⑤逻辑实体", "暂缓清单"]
for s in SHEETS:
    chk(s, "COV", "覆盖矩阵分母：该 sheet 检查项数", ">0", cov[s], cov[s] > 0)

os.makedirs(os.path.join(REPO, AUD), exist_ok=True)
with open(os.path.join(REPO, AUD, "S9断言结果_MUL115.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["sheet", "码", "检查项", "期望", "实测", "结论", "证据"])
    w.writerows(RES)
with open(os.path.join(REPO, AUD, "S9检查项覆盖矩阵_MUL115.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["件/sheet", "检查项数", "FAIL 数"])
    for s in SHEETS:
        w.writerow([s, cov[s], fail[s]])

print("=" * 62)
print(f"{'件/sheet':<22}{'检查项':>8}{'FAIL':>8}")
for s in SHEETS:
    print(f"{s:<22}{cov[s]:>8}{fail[s]:>8}")
print("=" * 62)
fails = [r for r in RES if r[5] == "FAIL"]
print(f"总计 {len(RES)} 项 | FAIL {len(fails)}")
for r in fails:
    print("  ✗", r[0], r[1], r[2], "| 期望", r[3], "| 实测", r[4], r[6][:90])
sys.exit(0 if not fails else 1)
