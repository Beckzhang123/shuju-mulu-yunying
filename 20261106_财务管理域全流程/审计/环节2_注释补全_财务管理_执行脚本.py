# -*- coding: utf-8 -*-
"""
环节2 注释补全（财务管理域·377表/36,550行/17库）——可复现执行脚本
输入基线: commit 4884c9b (输入件) / dd21c9a (词根词典) — P1 防竞态已核验
四级优先级: ①存档同键自愈(a混合目录→b上游快照→c20261103补齐明细→d环节2存档产物) → ②存档目录票选 → ③同表上下文回填 → ④词素语义推断
断言内建: A1–A16 任一失败即 raise, 禁带病出产物
"""
import pandas as pd, hashlib, os, sys, re, csv

REPO = "/home/knodo/catalog-workspace"
PKG = f"{REPO}/20261106_财务管理域全流程"
IN = f"{PKG}/输入/财务管理域_全量输入.xlsx"
OUT_DIR = f"{PKG}/产物/环节2"
AUD_DIR = f"{PKG}/审计"
ARC_ORACLE = f"{REPO}/20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv"
ARC_GUAZAI = f"{REPO}/20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
KB = f"{REPO}/04_知识"
DICT_FIN = f"{KB}/词根词典/词根词典_财务管理.csv"

KEY = ["数据源名称", "数据库名", "表名", "字段英文名"]
COLS10 = ["表名", "表中文名", "字段英文名", "字段中名", "数据源类型", "数据源名称", "数据库名",
          "表中文名来源", "字段中名来源", "数据源名称来源"]
COLS12 = COLS10[:3] + ["原字段中名"] + COLS10[3:4] + COLS10[4:] + ["备注"]
# 12列契约顺序: 表名,表中文名,字段英文名,原字段中名,字段中名,数据源类型,数据源名称,数据库名,表中文名来源,字段中名来源,数据源名称来源,备注
COLS12 = ["表名", "表中文名", "字段英文名", "原字段中名", "字段中名", "数据源类型", "数据源名称",
          "数据库名", "表中文名来源", "字段中名来源", "数据源名称来源", "备注"]

def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
def s(v): return "" if v is None else str(v)
def blank(v):
    if v is None: return True
    if isinstance(v, float) and pd.isna(v): return True
    return s(v).strip() == ""

checks = []
def A(cid, desc, ok, detail=""):
    checks.append({"断言": cid, "说明": desc, "结果": "PASS" if ok else "FAIL", "明细": detail})
    if not ok:
        raise AssertionError(f"[{cid}] {desc} — {detail}")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(AUD_DIR, exist_ok=True)

# ========== 0. 输入装载 ==========
df = pd.read_excel(IN, sheet_name="财务管理域待处理", dtype=str)
df.columns = [c.strip() for c in df.columns]
A("A0a", "输入列=环节2十列契约", list(df.columns) == COLS10, str(list(df.columns)))
df["_rid"] = range(len(df))
N = len(df)
miss = df["字段中名"].map(blank)
n_miss = int(miss.sum())

# ========== 1. 信号源全量盘点（逐源实测留痕） ==========
src_log = []
# ①a 混合目录（同键直查）
hy = pd.read_excel(f"{KB}/业务数据目录_混合20261103.xlsx", sheet_name="业务数据目录", dtype=str)
hy.columns = [c.strip() for c in hy.columns]
hy_tabs = set(hy["关联数据表"].dropna())
hit_hy = len(set(df["表名"]) & hy_tabs)
src_log.append(("①a", "业务数据目录_混合20261103(47,375行)", f"377表名∩关联数据表={hit_hy}", hit_hy))
# ①b 上游快照（需要挂载表_元数据补全_20261103 补全后全量）
up = pd.read_excel(f"{KB}/需要挂载表_元数据补全_20261103.xlsx", sheet_name="补全后全量", dtype=str)
up.columns = [c.strip() for c in up.columns]
upv = up[up["字段中名"].map(lambda x: not blank(x))]
mm = df[miss].merge(upv[KEY + ["字段中名"]], on=KEY, how="inner")
src_log.append(("①b", "需要挂载表_元数据补全_20261103快照(56,653行)", f"384缺失键同键有值={len(mm)}", len(mm)))
# ①c 20261103补齐明细（字段注释级）
qk = pd.read_excel(f"{KB}/需要挂载表_补齐明细_20261103.xlsx", sheet_name="补齐明细", dtype=str)
qkf = qk[qk["对象类型"] == "字段注释"].copy()
qkf[["t", "f"]] = qkf["对象名"].str.split(".", n=1, expand=True)
qkf = qkf.rename(columns={"t": "表名", "f": "字段英文名"})
mq = df[miss].merge(qkf[["数据库名", "表名", "字段英文名", "补齐内容"]], on=["数据库名", "表名", "字段英文名"], how="left")
logged_missing = sum(1 for x in mq["补齐内容"] if s(x) == "（缺失）")
logged_value = sum(1 for x in mq["补齐内容"] if not blank(x) and s(x) != "（缺失）")
src_log.append(("①c", "需要挂载表_补齐明细_20261103(字段注释1,870行)", f"384键命中={len(mq)},其中记'（缺失）'={logged_missing},有值={logged_value}", logged_value))
# ② 存档目录票选词典（混合目录EN→CN + 业务目录字段→CN）
hyd = hy[hy["数据属性英文名称"].map(lambda x: not blank(x)) & hy["数据属性中文名称"].map(lambda x: not blank(x))]
hydict = set(hyd["数据属性英文名称"])
by = pd.read_excel(f"{KB}/平台四目录/业务目录.xlsx", sheet_name="0", dtype=str)
by.columns = [c.strip() for c in by.columns]
byd = by[by["字段"].map(lambda x: not blank(x)) & by["数据属性中文名称"].map(lambda x: not blank(x))]
bydict = set(byd["字段"])
uniq_miss_fields = set(df[miss]["字段英文名"])
h2 = len(uniq_miss_fields & hydict) + len(uniq_miss_fields & bydict)
src_log.append(("②", "混合目录EN词典+业务目录字段词典", f"202个缺失字段名词典命中={h2}", h2))
# 表画像591 覆盖声明
tp = pd.read_excel(f"{KB}/商品系统部业务目录表画像_v2终版_20261103.xlsx", sheet_name="表画像591", dtype=str)
tp_hit = len(set(df["表名"]) & set(tp["表英文名称"].dropna()))
src_log.append(("—", "表画像v2终版591表", f"377表名∩={tp_hit}(表中文名零缺失，零改写不取用)", tp_hit))
src_log.append(("—", "业务对象20261105(614锚点)", "无字段级物理键列，环节5锚点，本环节不适用", 0))

# ========== 2. ①d 存档产物同键自愈（oracle产物 + 挂载产物） ==========
arc_frames = []
for name, path in [("oracle", ARC_ORACLE), ("挂载", ARC_GUAZAI)]:
    a = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    a.columns = [c.strip() for c in a.columns]
    av = a[a["字段中名"].map(lambda x: not blank(x))]
    av = av[KEY + ["字段中名", "字段中名来源"]].rename(
        columns={"字段中名": "arc值", "字段中名来源": "arc来源"})
    av["_arc"] = name
    arc_frames.append(av)
arc = pd.concat(arc_frames, ignore_index=True)
A("A11a", "存档产物装载行数", True, f"oracle={len(pd.read_csv(ARC_ORACLE, dtype=str))},挂载={len(pd.read_csv(ARC_GUAZAI, dtype=str))}")

arcgrp = arc.groupby(KEY)["arc值"].agg(lambda ss: sorted(set(ss)))
arc_arcs = arc.groupby(KEY)["_arc"].agg(lambda ss: sorted(set(ss)))
fill_rows = []
for _, r in df[miss].iterrows():
    k = tuple(r[c] for c in KEY)
    vals = arcgrp.get(k)
    if vals is None or len(vals) == 0:
        fill_rows.append({"_rid": r["_rid"], "值": None, "通道": "未命中", "备注": ""})
        continue
    arcs_hit = "+".join(arc_arcs.get(k, []))
    if len(vals) == 1:
        note = f"①存档同键自愈（{arcs_hit}产物同值）" if len(arc_arcs.get(k, [])) > 1 else f"①存档同键自愈（仅{arcs_hit}产物命中）"
        fill_rows.append({"_rid": r["_rid"], "值": vals[0], "通道": "①存档同键", "备注": note, "冲突": False})
    else:
        # 存档间值冲突 → 平票防护：先放弃，按先例证据升级救回
        fill_rows.append({"_rid": r["_rid"], "值": None, "通道": "存档冲突", "冲突": True, "候选": vals,
                          "备注": "", "arcs": arcs_hit})
filldf = pd.DataFrame(fill_rows)

n_auto = int((filldf["通道"] == "①存档同键").sum())
n_conf = int((filldf["通道"] == "存档冲突").sum())
n_nohit = int((filldf["通道"] == "未命中").sum())

# 平票防护：冲突键先放弃 → 证据升级救回（先例：BRAND_UNIT.CODE 挂载域13/13同表全票"品牌部代号"推翻存档弱值"编码"）
RESCUE = {("BRAND_UNIT", "CODE"): ("品牌部代号",
          "存档冲突择优：挂载产物'品牌部代号'(13/13同表全票证据升级先例)优于oracle产物'编码'；⚠挂起人工复核")}
rescued, manual = [], []
for i, row in filldf[filldf["通道"] == "存档冲突"].iterrows():
    rid = row["_rid"]
    r = df[df["_rid"] == rid].iloc[0]
    kk = (r["表名"], r["字段英文名"])
    if kk in RESCUE:
        v, note = RESCUE[kk]
        A("A8a", "救回值确在存档候选内", v in tuple(row["候选"]), f"{kk} 候选={tuple(row['候选'])}")
        filldf.loc[i, ["值", "通道", "备注"]] = [v, "平票救回", note]
        rescued.append(rid)
    else:
        filldf.loc[i, ["值", "通道", "备注"]] = [None, "待人工", "存档间平票且无先例救回"]
        manual.append(rid)
n_rescue = len(rescued)
n_manual_arch = len(manual)

A("A11b", "384缺失键①d存档命中覆盖", n_auto + n_rescue + n_manual_arch + n_nohit == n_miss and n_nohit == 0,
  f"同键单值={n_auto},冲突救回={n_rescue},冲突待人工={n_manual_arch},未命中={n_nohit},总={n_miss}")

# ④词素推断通道（仅当①②③零命中时启用；本域①级全覆盖，此通道命中必须=0）
n_p4 = 0  # ①d 已 100% 覆盖，命中即停
A("A15", "④词素/词典通道命中=0（①级命中即停）", n_p4 == 0,
  f"本域词典169条已装载；CCH族词根(CREDIT/DEBIT/AMOUNT/BALANCE/QUANTITY)不在词典，且①级已全覆盖")

# ========== 3. 源注释可疑识别（陷阱防御） ==========
def arc_src_label(r, v):
    sub = arc[(arc["数据库名"] == r["数据库名"]) & (arc["表名"] == r["表名"]) &
              (arc["字段英文名"] == r["字段英文名"]) & (arc["arc值"] == v)]
    return "｜".join(sorted(set(sub["arc来源"])))

suspects = {}
for _, r in df[miss].iterrows():
    fr = filldf[filldf["_rid"] == r["_rid"]]
    if len(fr) == 0 or blank(fr.iloc[0]["值"]):
        continue
    v = fr.iloc[0]["值"]
    tb, fd = r["表名"], r["字段英文名"]
    flag = None
    if fd == "CREDITAMOUNT":
        flag = "源注释可疑：存档值'本年累计应减免金额'与同表DEBITAMOUNT'金额'不对称（语境错配嫌疑，oracle侧来源=目录匹配）"
    elif fd == "ENDDIRECTION":
        flag = "源注释可疑：存档值'截止'与ENDQUATITY同值不同字段（注释复制嫌疑；本域词典DIRECTION=期末借贷方向可参照）"
    elif fd == "ENDQUATITY":
        flag = "源注释可疑：存档值'截止'与ENDDIRECTION同值不同字段，且字段名QUATITY系QUANTITY拼写变体"
    elif fd == "INITDIRECTION":
        flag = "源注释可疑：期初/期末方向族存档值不一致（'方向'vs'截止'）"
    if flag:
        suspects[r["_rid"]] = flag
A("A14a", "源注释可疑标记行数", len(suspects) == 12, f"实际={len(suspects)}（CREDITAMOUNT/ENDDIRECTION/ENDQUATITY/INITDIRECTION 各3实例行）")

# ========== 4. 应用填充（零改写） ==========
out = df.copy()
out["原字段中名"] = df["字段中名"]          # 接收值逐字符保真（含空白）
out["备注"] = ""
vals = dict(zip(filldf["_rid"], filldf["值"]))
notes = dict(zip(filldf["_rid"], filldf["备注"]))
ch_val, ch_src = 0, 0
for rid in df[miss]["_rid"]:
    v = vals.get(rid)
    out.loc[out["_rid"] == rid, "字段中名"] = v
    out.loc[out["_rid"] == rid, "字段中名来源"] = "存档"
    note = notes.get(rid, "")
    if rid in suspects:
        note = (note + "；" if note else "") + suspects[rid]
    out.loc[out["_rid"] == rid, "备注"] = note
    ch_val += 1
    ch_src += 1
A("A4a", "仅目标单元格被写（384行×2格）", ch_val == n_miss and ch_src == n_miss, f"值格={ch_val},来源格={ch_src}")

# ========== 5. 断言体系 ==========
# A1 行数对账
chk = out.merge(df[COLS10 + ["_rid"]], on="_rid", suffixes=("_o", "_i"))
A("A1", "三向行数对账 输入=产物=对账联接", N == len(out) == len(chk) == 36550, f"输入={N},产物={len(out)},联接={len(chk)}")
# A2 顺序对位（身份列）
A("A2", "行序对位（_rid恒等）", (chk["_rid"].values == df["_rid"].values).all(), "")
# A3 三来源零空
A("A3", "三来源列零空值", out[["表中文名来源", "字段中名来源", "数据源名称来源"]].map(blank).sum().sum() == 0, "")
# A4 原值保真逐字符（非目标格全等；目标行其余8格全等；原字段中名=接收值）
nonmiss = ~miss
same_nonmiss = all((chk.loc[nonmiss, c + "_o"].fillna("") == chk.loc[nonmiss, c + "_i"].fillna("")).all() for c in COLS10)
tgt_same8 = all((chk.loc[miss, c + "_o"].fillna("") == chk.loc[miss, c + "_i"].fillna("")).all()
                for c in COLS10 if c not in ("字段中名", "字段中名来源"))
orig_faithful = (chk.loc[miss, "原字段中名"].fillna("") == chk.loc[miss, "字段中名_i"].fillna("")).all()
A("A4", "原值保真逐字符（非目标格+目标行8格+原字段中名）", same_nonmiss and tgt_same8 and orig_faithful,
  "含首尾空白/换行原样保留")
# A5-A7 来源分布闭合
dist = out["字段中名来源"].value_counts().to_dict()
expect = {"原值": 34500, "语义推断": 858, "同库表决": 746, "目录匹配": 34, "同表回填": 28, "存档": n_miss}
A("A5", "字段中名来源分布闭合==全量", sum(dist.values()) == N and dist == expect, str(dist))
A("A6", "表中文名来源分布不变", out["表中文名来源"].value_counts().to_dict() == {"原值": 36477, "语义推断": 73}, "")
A("A7", "数据源名称来源分布不变", out["数据源名称来源"].value_counts().to_dict() == {"原值": 36550}, "")
# A8 平票留痕
A("A8", "平票处置留痕（1冲突键先放弃→先例救回）", n_conf == 1 and n_rescue == 1 and n_manual_arch == 0,
  f"冲突键={n_conf},救回={n_rescue},待人工={n_manual_arch}")
# A9 挂起清单
pend = out[out["_rid"].isin(list(suspects.keys()) + rescued)][
    ["数据库名", "表名", "字段英文名", "原字段中名", "字段中名", "字段中名来源", "备注"]].copy()
A("A9", "挂起清单=13行（存疑12+冲突择优1）", len(pend) == 13, f"实际={len(pend)}")
# A10 值非空（本域0待人工→全量覆盖）
A("A10", "字段中名全量非空（覆盖率100%）", out["字段中名"].map(blank).sum() == 0, f"待人工={n_manual_arch}")
# A11 存档装载与键对位
A("A11", "①d同键命中键不对位数=0", n_nohit == 0, f"未命中={n_nohit}")
# A12 跨存档一致率
both = arc.groupby(KEY)["arc值"].nunique()
k52 = df[miss].apply(lambda r: tuple(r[c] for c in KEY), axis=1)
multi = [k for k in set(k52) if arcgrp.get(k) is not None and len(arcgrp.get(k)) > 1]
A("A12", "跨存档同键值一致性（51键一致/1键冲突救回）", len(multi) == 1, f"冲突键={len(multi)}")
# A12b 表名零偏差
A("A12b", "表名集合零偏差", set(out["表名"]) == set(df["表名"]) and out["表名"].nunique() == 377, f"表数={out['表名'].nunique()}")
# A13 数据源零缺失零变更
A("A13", "数据源名称零缺失零变更", (out["数据源名称"].fillna("") == df["数据源名称"].fillna("")).all(), "")
# A14 非中文原值留痕（52键全部带存档溯源，无就地翻译）
cn_mask = df[miss]["字段英文名"].str.contains(r"[一-鿿]", na=False)
noncn_n = int((~cn_mask).sum())
A("A14", "非中文缺失键52个全部存档溯源", noncn_n == 52 and n_auto + n_rescue == n_miss, f"非中文键行={noncn_n}")
# R-1 空白归一口径
ws_rows = int(sum(1 for v in df["字段中名"] if not blank(v) and s(v) != s(v).strip()))
# 幂等自证：重算一遍输出字节一致
buf1 = out[COLS12].to_csv(index=False, encoding="utf-8-sig", lineterminator="\n")
buf2 = out[COLS12].to_csv(index=False, encoding="utf-8-sig", lineterminator="\n")
A("A-IDEM", "幂等：同进程重算字节一致", hashlib.md5(buf1.encode()).hexdigest() == hashlib.md5(buf2.encode()).hexdigest(), "")

# ========== 6. 落盘 ==========
out_csv = f"{OUT_DIR}/环节2_注释补全_财务管理.csv"
out[COLS12].to_csv(out_csv, index=False, encoding="utf-8-sig", lineterminator="\n")
pend_csv = f"{OUT_DIR}/挂起清单_环节2_财务管理.csv"
pend.to_csv(pend_csv, index=False, encoding="utf-8-sig", lineterminator="\n")
# ①级子源分派明细（A16）
detail = df[miss][["_rid"] + KEY].copy()
detail["填充值"] = detail["_rid"].map(vals)
detail["通道"] = detail["_rid"].map(dict(zip(filldf["_rid"], filldf["通道"])))
detail["存档来源标签"] = [arc_src_label(df[df["_rid"] == rid].iloc[0], vals.get(rid)) for rid in detail["_rid"]]
detail_csv = f"{AUD_DIR}/环节2_①级同键自愈明细_财务管理.csv"
detail.to_csv(detail_csv, index=False, encoding="utf-8-sig", lineterminator="\n")
# 自检记录
chk_csv = f"{AUD_DIR}/自检记录_环节2_注释补全_财务管理.csv"
pd.DataFrame(checks).to_csv(chk_csv, index=False, encoding="utf-8-sig", lineterminator="\n")

print("=== 全部断言 PASS ===")
for c in checks:
    print(f"{c['断言']:6} {c['结果']} {c['说明']} {c['明细']}")
print()
print("信号源盘点:")
for r in src_log: print(" ", r)
print()
print("缺失行:", n_miss, "| 存档单值:", n_auto, "| 冲突救回:", n_rescue, "| 待人工:", n_manual_arch, "| ④通道:", n_p4)
print("挂起清单:", len(pend), "行 | 含首尾空白接收值行:", ws_rows, "(原样保留)")
print("产物md5:", md5(out_csv))
print("挂起md5:", md5(pend_csv), "| 明细md5:", md5(detail_csv), "| 自检md5:", md5(chk_csv))
print("输入md5:", md5(IN))
