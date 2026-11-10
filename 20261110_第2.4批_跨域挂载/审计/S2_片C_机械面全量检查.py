# -*- coding: utf-8 -*-
"""
[S环节3-4][2.4批] S2 片C 机械面全量检查（MUL-265 G1 补落·成本优化 4.1 随自证件提交）
只读检查：对产物 CSV＋输入件做机械面全量核对，不写任何文件。
检查面＝QC 复检 A 层 8+2 类＋G2 存档口径面＋映射对账＋三片 224：
  行数／字段行／零空值／(库,表) 唯一／A4 互斥／A4b 派生双向／R-A21b-1/2／终裁枚举／
  主语白名单／句式模板／沿袭 6 表键集／存档对照列逐字还原＋前缀完备（R-A49 判据④@1ccb3d7 全列扫描）／
  差异映射件对账／三片并集 224。
运行：python3 20261110_第2.4批_跨域挂载/审计/S2_片C_机械面全量检查.py（exit 0＝全绿）
规则版本：K16@1ccb3d7＋R-A48/R-A49/R-A50/R-A51@ead84b4｜基线：6dd472e（MUL-254 正本）
"""
import csv
import json
import sys
from collections import defaultdict

REPO = "/home/knodo/catalog-workspace"
BATCH = f"{REPO}/20261110_第2.4批_跨域挂载"
OUT_CSV = f"{BATCH}/产物/S2_表画像_片C_mdm零散.csv"
OUT_PA = f"{BATCH}/产物/S2_表画像_片A_cms.csv"
OUT_PB = f"{BATCH}/产物/S2_表画像_片B_pms.csv"
OUT_MAP = f"{BATCH}/审计/S2_片C_存档对照列差异映射.csv"
IN_PRED = f"{BATCH}/输入/参考_第二批切片_S2预判.csv"
IN_XCHECK = f"{BATCH}/审计/跨批交叉预检.json"
ARCH_PREFIX = "存档口径："
DISP4 = {"NORMAL", "T1", "T2", "EXCLUDE"}
INHERITED = {"shop_ms_se.base_dict_list", "shop_ms_se.im_project", "shop_ms_se.org_organ",
             "shop_ms_se.org_organ_region", "mdm_db.ecommerce_brand_detail_mdm_relation",
             "mdm_db.express_company"}
SUBJECTS5 = {"系统管理员", "系统开发人员", "系统自动", "智能体agent"}
WL31 = {"商品管理员","补货专员","电商运营专员","营销运营专员","仓管员","调货专员","联盟运营专员","报关专员",
        "商品企划专员","内容运营专员","核价专员","品牌管理员","商品数据管理员","库存管理员","库管员","财务专员",
        "售后客服","物流专员","会员运营专员","商家运营专员","数据分析专员","品类运营专员","质检专员","采购专员",
        "库存分析专员","结算专员","订单管理员","店铺店长","销售分析专员","培训管理员","商品主管"}
ALLOWED = SUBJECTS5 | WL31

fails = []
def chk(cid, ok, det):
    print(f"  M{cid} {'PASS' if ok else 'FAIL'} {det}")
    if not ok:
        fails.append(cid)

pred = {}
with open(IN_PRED, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        pred[(r["数据库名"], r["表名"])] = r
rows = list(csv.DictReader(open(OUT_CSV, encoding="utf-8-sig")))

# M1 行数对账
keys = [(r["数据库名"], r["表英文名称"]) for r in rows]
chk(1, len(rows) == 70 and len(set(keys)) == 70 and len(pred) >= 70,
    f"产物行={len(rows)} 唯一(库,表)={len(set(keys))} 存档预判={len(pred)}")
# M2 字段行对账
per_db = defaultdict(int)
for r in rows:
    per_db[r["数据库名"]] += r["字段数"] and int(r["字段数"]) or 0
tot = sum(int(r["字段数"]) for r in rows)
chk(2, tot == 1283 and [per_db[d] for d in ("mdm_db", "shop_ms_se", "U_PT_IIDS", "U_PT_PFR", "retail_pgs")] == [624, 274, 131, 60, 194],
    f"Σ={tot} 逐库={dict(per_db)}")
# M3 零空值（17 列）
empty = [(r["数据库名"] + "." + r["表英文名称"], c) for r in rows for c in rows[0] if not c.startswith("_") and not str(r[c]).strip()]
chk(3, not empty and len(rows[0]) == 17, f"空格={len(empty)} 列数={len(rows[0])} 首例={empty[:2]}")
# M4 A4 互斥
v4 = [k for k, r in zip(keys, rows) if (r["是否非业务表"] == "是") != (r["所属BI业务项"] == "无（技术实现表）")]
chk(4, not v4, f"违例={len(v4)} {v4[:3]}")
# M5 A4b 派生列双向
v4b = [k for k, r in zip(keys, rows) if (r["终裁处置"] == "EXCLUDE") != (r["是否非业务表"] == "是")]
chk(5, not v4b, f"双向违例={len(v4b)} {v4b[:3]}")
# M6 R-A21b-1/2
v6a = [k for k, r in zip(keys, rows) if r["是否非业务表"] == "是" and r["终裁处置"] not in {"T1", "T2", "EXCLUDE"}]
v6b = [k for k, r in zip(keys, rows) if r["是否非业务表"] == "否" and r["终裁处置"] == "EXCLUDE"]
chk(6, not v6a and not v6b, f"是∧NORMAL={len(v6a)} 否∧EXCLUDE={len(v6b)}")
# M7 终裁枚举
from collections import Counter
dist = Counter(r["终裁处置"] for r in rows)
chk(7, set(dist) <= DISP4 and dist["NORMAL"] == 41 and dist["T2"] == 22 and dist["EXCLUDE"] == 7 and dist.get("T1", 0) == 0,
    f"分布={dict(dist)}")
# M8 主语白名单
v8 = [k for k, r in zip(keys, rows) if r["一句话业务场景"].split("在", 1)[0] not in ALLOWED]
chk(8, not v8, f"主语违例={len(v8)} {v8[:3]}")
# M9 句式模板
import re
v9 = [k for k, r in zip(keys, rows) if not re.match(r"^[^在]+在.+场景下.+，用于.+", r["一句话业务场景"])]
chk(9, not v9, f"句式违例={len(v9)}")
# M10 沿袭 6 表键集＝跨批预检
xset = {t for seg in json.load(open(IN_XCHECK, encoding="utf-8")).values() for t in seg}
inh = {r["数据库名"] + "." + r["表英文名称"] for r in rows if r["数据库名"] + "." + r["表英文名称"] in INHERITED}
chk(10, inh == INHERITED and all(k in xset for k in INHERITED), f"沿袭键={len(inh)}/6 预检含={sum(1 for k in INHERITED if k in xset)}/6")
# M11 存档对照列逐字还原＋前缀完备（R-A49 判据④：全部存档对照列扫描）
ARCH_COLS = [("处置类(R-A21)", "处置类(R-A21)"), ("非业务判定(R-A19)", "非业务判定(R-A19)"),
             ("判据层", "判据层"), ("排除理由(存档口径)", "排除理由")]
def exp_prefix(col, raw, r):
    if col == "排除理由(存档口径)":
        disp = r["终裁处置"]
        return (disp == "EXCLUDE" and ("业务事实" in raw or "主数据" in raw)) or (disp != "EXCLUDE" and "TECH" in raw)
    if col == "非业务判定(R-A19)":
        return (raw == "非业务表") != (r["是否非业务表"] == "是")
    return False
detail, ok11 = [], True
for col, src in ARCH_COLS:
    rev = miss = over = bad = 0
    for r in rows:
        raw = pred[(r["数据库名"], r["表英文名称"])][src]
        v = r[col]
        exp, has = exp_prefix(col, raw, r), v.startswith(ARCH_PREFIX)
        if exp != has:
            if exp:
                miss += 1
            else:
                over += 1
        if has:
            rev += 1
            if v[len(ARCH_PREFIX):] != raw:
                bad += 1
        elif exp:
            bad += 1
    ok11 = ok11 and miss == 0 and over == 0 and bad == 0
    detail.append(f"{col}:反向{rev} 缺前缀{miss} 多前缀{over} 还原违例{bad}")
chk(11, ok11, "；".join(detail))
# M12 前缀计数钉值（排除理由 7／非业务判定(R-A19) 28）
n7 = sum(1 for r in rows if r["排除理由(存档口径)"].startswith(ARCH_PREFIX))
n28 = sum(1 for r in rows if r["非业务判定(R-A19)"].startswith(ARCH_PREFIX))
chk(12, n7 == 7 and n28 == 28, f"排除理由前缀={n7}/7 非业务判定前缀={n28}/28")
# M13 差异映射件对账（处置类 15＋非业务 28＝43）
c1 = sum(1 for r in rows if r["处置类(R-A21)"] != r["终裁处置"])
c2 = sum(1 for r in rows if (pred[(r["数据库名"], r["表英文名称"])]["非业务判定(R-A19)"] == "非业务表") != (r["是否非业务表"] == "是"))
back_m = list(csv.reader(open(OUT_MAP, encoding="utf-8-sig")))[1:]
chk(13, len(back_m) == 43 and c1 == 15 and c2 == 28,
    f"映射件={len(back_m)} 处置类改判={c1} 非业务反向={c2}")
# M14 三片并集 224 零重叠
def piece_keys(path):
    with open(path, encoding="utf-8-sig") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        i1, i2 = hdr.index("数据库名"), hdr.index("表英文名称")
        return {(x[i1], x[i2]) for x in rd}
ka, kb, kc = piece_keys(OUT_PA), piece_keys(OUT_PB), set(keys)
u = ka | kb | kc
chk(14, len(ka) == 98 and len(kb) == 56 and len(kc) == 70 and len(u) == 224
        and not (ka & kb) and not (ka & kc) and not (kb & kc),
    f"片A={len(ka)} 片B={len(kb)} 片C={len(kc)} 并集={len(u)}")
# M15 改判行留痕
fl = [r for r in rows if r["_flip"] if "_flip" in r] if False else [r for r in rows if r["终裁处置"] != r["处置类(R-A21)"]]
v15 = [r["数据库名"] + "." + r["表英文名称"] for r in fl
       if not ("改判" in r["仲裁依据"] or "推翻" in r["仲裁依据"] or "R-A43" in r["仲裁依据"])]
chk(15, not v15, f"改判行={len(fl)} 缺留痕={v15[:3]}")

print(f"机械面全量检查：15 类，PASS={15 - len(fails)} FAIL={len(fails)}")
if fails:
    sys.exit(1)
print("机械面全绿（exit 0）")
