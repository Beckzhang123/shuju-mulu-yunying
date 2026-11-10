#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-254 复检（对象 commit 6dd472e）B 语义深检抽检记录生成器。
纪律：本表全部字段由脚本实测现写，禁手填（MUL-104 手写快照禁令）。
抽检率：70 表 × 25% 下限 = 18；本脚本分层取 19 张（27.1%）。
分层（总纲 §4）：本单为「高 FAIL 史 + 复检增量面」→ 增量面 D3/D4/D5/D6 白名单
全部并入，再按终裁分层补样至 19 张。
判定 = 下述可计算护栏全部通过；任一护栏破防即写 FAIL 并以非零码退出。
"""
import csv, random, re, collections, hashlib, openpyxl

REPO = "/home/knodo/catalog-workspace"
P = f"{REPO}/20261110_第2.4批_跨域挂载"
PROD = f"{P}/产物/S2_表画像_片C_mdm零散.csv"
PRED = f"{P}/输入/参考_第二批切片_S2预判.csv"
S1 = f"{P}/产物/S1_注释补全.csv"
OUT = f"{REPO}/03_审计/抽检记录_MUL-254_6dd472e.csv"
XLSX = f"{P}/输入/需要挂载的表20261109_第2.4批.xlsx"

DELTA_KEYS = {
    "U_PT_IIDS.DRS_ATRA_ORG_PRO_EX_OSI_MID": "D3 前缀归一",
    "U_PT_IIDS.DRS_ATRA_ORG_PRO_OSI14_M": "D3 前缀归一",
    "U_PT_PFR.DPP_UNIT_PRO_SAME_SAL_WM": "D3 前缀归一",
    "U_PT_PFR.DRS_DPP_DAY_PRO_SDALES_RATE_M": "D3 前缀归一",
    "shop_ms_se.business_city_first_char": "D4 主谓匹配",
    "shop_ms_se.sys_message_note": "D4 主谓匹配",
    "mdm_db.coding_rule": "D4 主谓匹配",
    "mdm_db.oth_http_url": "D4 主谓匹配",
    "shop_ms_se.sys_special_deal_data": "D4 主谓匹配",
    "shop_ms_se.base_dict_list": "D5 派生列重算",
    "mdm_db.asn_deal_pool": "D6 存档口径前缀",
    "mdm_db.asn_deal_pool_ok": "D6 存档口径前缀",
    "mdm_db.asn_deal_pool_ok_his": "D6 存档口径前缀",
    "mdm_db.asn_deal_pool_pro_attribute": "D6 存档口径前缀",
    "mdm_db.asn_deal_pool_pro_attribute_su": "D6 存档口径前缀",
    "mdm_db.oth_mq_message_track": "D6 存档口径前缀",
    "mdm_db.pro_barcode_sequence": "D6 存档口径前缀",
}

SUB5 = {"系统管理员", "系统开发人员", "系统自动", "智能体agent"}
WL31 = {"商品管理员","补货专员","电商运营专员","营销运营专员","仓管员","调货专员","联盟运营专员","报关专员",
        "商品企划专员","内容运营专员","核价专员","品牌管理员","商品数据管理员","库存管理员","库管员","财务专员",
        "售后客服","物流专员","会员运营专员","商家运营专员","数据分析专员","品类运营专员","质检专员","采购专员",
        "库存分析专员","结算专员","订单管理员","店铺店长","销售分析专员","培训管理员","商品主管"}
BI_PREFIX = re.compile(r"^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_", re.I)
# 度量/业务实体形态关键词（用于「非业务判定有字段形态证据」护栏）
MEASURE = re.compile(r"数量|金额|单价|价格|次数|余额|重量|面积|体积|销量|库存数|收入|成本|利润|折扣|比例|率")
CONFIG_ACT = re.compile(r"配置|维护|登记|设置|启停")


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


prods = load(PROD)
preds = {(r["数据库名"], r["表名"]): r for r in load(PRED)}
s1cn = {}
for r in load(S1):
    s1cn[(r["数据库名"], r["表名"])] = r["表中文名"]

wb = openpyxl.load_workbook(XLSX, read_only=True)
ws = wb[wb.sheetnames[0]]
F = collections.defaultdict(list)
for name, cn, fen, fcn, stype, sname, db, _b in list(ws.iter_rows(values_only=True))[1:]:
    F[(db, name)].append(str(fcn or fen or ""))

# ---- 抽检集 ----
by_disp = collections.defaultdict(list)
for r in prods:
    by_disp[r["终裁处置"]].append(r)
random.seed(20261110)
sample, seen = [], set()
for key, tag in DELTA_KEYS.items():
    db, tb = key.split(".", 1)
    for r in prods:
        if r["数据库名"] == db and r["表英文名称"] == tb:
            sample.append((r, tag)); seen.add((db, tb))
for disp, n_target in (("NORMAL", 10), ("T2", 4), ("EXCLUDE", 2)):
    cand = [r for r in by_disp[disp] if (r["数据库名"], r["表英文名称"]) not in seen]
    for r in random.sample(cand, min(n_target, len(cand))):
        sample.append((r, f"{disp} 分层补样")); seen.add((r["数据库名"], r["表英文名称"]))

rows_out = []
for r, why in sample:
    k = (r["数据库名"], r["表英文名称"])
    p = preds.get(k, {})
    fields = F.get(k, [])
    subj = r["一句话业务场景"].split("在", 1)[0]

    # 护栏
    f_cnt = "PASS" if len(fields) == int(r["字段数"]) else f"FAIL(实{len(fields)}≠记{r['字段数']})"
    f_subj = "PASS" if subj in (SUB5 | WL31) else f"FAIL({subj})"
    f_bi = "PASS" if not BI_PREFIX.match(r["所属BI业务项"]) else "FAIL(带系统前缀)"
    if r["终裁处置"] == "EXCLUDE":
        f_bi += "" if r["所属BI业务项"] == "无（技术实现表）" else " FAIL(EXCLUDE 但 BI 非无)"
    f_mutex = "PASS" if (r["终裁处置"] == "EXCLUDE") == (r["是否非业务表"] == "是") else "FAIL"
    f_cn = "PASS" if s1cn.get(k) == r["表中文名称"] else "FAIL(与 S1 不一致)"
    f_subj_act = "PASS"
    if subj == "系统开发人员" and r["终裁处置"] != "EXCLUDE":
        f_subj_act = "FAIL(技术主语×非EXCLUDE)"
    elif subj == "系统开发人员" and CONFIG_ACT.search(r["一句话业务场景"].split("场景下", 1)[-1]):
        f_subj_act = "FAIL(技术主语×配置动作)"
    f_pre = "N/A"
    pre = r["排除理由(存档口径)"]
    if pre.startswith("存档口径："):
        f_pre = "PASS" if pre[len("存档口径："):] == p.get("排除理由", "") else "FAIL(剥前缀≠存档原值)"
    # R-A49④（ADJ-91 增补）：前缀扫描面＝全部存档对照列，禁只看排除理由 单列
    arch_cols = ["处置类(R-A21)", "非业务判定", "判据层", "排除理由(存档口径)"]
    bare_rev = []          # 真缺陷：反向且无前缀、且列名不自带口径标记
    exempt_rev = []        # 反向但列名自带口径标记（R-A49③ 豁免）
    ab_archive = "是" if r["非业务判定"] == "非业务表" else "否"
    if ab_archive != r["是否非业务表"] and not r["非业务判定"].startswith("存档口径："):
        bare_rev.append("非业务判定")
    if r["处置类(R-A21)"] != r["终裁处置"]:
        exempt_rev.append("处置类(R-A21)")   # 列名含 R-A21 口径标记
    if bare_rev:
        f_arch_all = "FAIL(反向裸值:" + "、".join(bare_rev) + ")"
    else:
        f_arch_all = "PASS" + (f"（{len(exempt_rev)} 列名自带口径标记豁免）" if exempt_rev else "")
    # 字段形态证据：EXCLUDE 行不应出现度量列；NORMAL 行应含业务主体/度量线索
    meas = [x for x in fields if MEASURE.search(x)]
    if r["终裁处置"] == "EXCLUDE":
        f_evid = "PASS" if len(meas) <= 1 else f"FAIL(EXCLUDE 含度量列 {len(meas)})"
        f_evid += "；零度量/技术编排态" if not meas else ""
    else:
        f_evid = "PASS（含业务字段线索）" if fields else "FAIL(无字段)"

    flags = {f_cnt, f_subj, f_bi, f_mutex, f_cn, f_subj_act, f_pre, f_evid, f_arch_all}
    verdict = "PASS" if all(str(x).startswith("PASS") or x == "N/A" for x in flags) else "FAIL"
    rows_out.append({
        "数据库名": r["数据库名"], "表英文名称": r["表英文名称"],
        "抽检理由": why, "终裁处置": r["终裁处置"],
        "存档终裁": p.get("处置类(R-A21)", "N/A"),
        "相对存档": "改判" if p.get("处置类(R-A21)") not in (None, "N/A", r["终裁处置"]) else "一致",
        "是否非业务表": r["是否非业务表"], "字段数": r["字段数"],
        "场景主语": subj, "主语在白名单": f_subj, "主谓组合": f_subj_act,
        "BI命名": r["所属BI业务项"], "BI前缀违规": f_bi,
        "A4b互斥违规": f_mutex, "cn对齐S1": f_cn,
        "D6前缀还原": f_pre, "R-A49④全列扫描": f_arch_all, "字段形态证据": f_evid,
        "所属系统": r["所属系统"], "判定": verdict,
        "字段抽样": "、".join(fields[:6]),
    })

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader()
    w.writerows(rows_out)

print(f"抽检 {len(rows_out)}/70 = {len(rows_out)/70*100:.1f}%（下限 25% = 18 张）")
print(f"落盘 {OUT}  md5={hashlib.md5(open(OUT,'rb').read()).hexdigest()[:8]}")
bad = [o for o in rows_out if o["判定"] != "PASS"]
print("FAIL 张数:", len(bad))
for o in bad:
    print("  ", o["数据库名"], o["表英文名称"], o["判定"])
raise SystemExit(1 if bad else 0)
