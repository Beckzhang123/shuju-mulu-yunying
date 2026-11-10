#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A45 回炉重判自证：逐条断言落 审计/R-A45重判_自证件.csv"""
import hashlib, re, subprocess, sys
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
REPO = BASE.parent
SRC = REPO / "20261109_C维持199表全流程" / "产物" / "S2_表画像_C维持199_RA21重判.csv"
OUT = BASE / "产物" / "S2_表画像_C维持199_R-A45重判.csv"
DIFF = BASE / "审计" / "R-A45重判_差异表.csv"
SELF = BASE / "审计" / "R-A45重判_自证件.csv"
META = REPO / "04_知识" / "需要挂载表_元数据补全_20261103.xlsx"
BASELINE = "21e49a7"

src = pd.read_csv(SRC)
out = pd.read_csv(OUT)
dif = pd.read_csv(DIFF)
meta = pd.read_excel(META, sheet_name="补全后全量")
meta["T"] = meta["表名"].astype(str).str.upper(); meta["D"] = meta["数据库名"].astype(str).str.upper()
field_tabs = set(zip(meta["T"], meta["D"]))

res = []
def A(no, item, expect, actual, ok):
    res.append({"断言号": no, "检查项": item, "期望": expect, "实测": actual,
                "结论": "PASS" if ok else "FAIL"})

# A1 行数
A("A1", "行数对账（输出 vs 源 RA21 重判）", "199 = 199", f"{len(out)} = {len(src)}", len(out) == len(src) == 199)
# A2 键集
ks = lambda d: set(zip(d["表英文名称"].astype(str), d["数据库名"].astype(str)))
A("A2", "表集合对账（库.表 键集相等，差集=0）", "差集=0", f"差集={len(ks(out) ^ ks(src))}", len(ks(out) ^ ks(src)) == 0)
# A3 三列非空
nn = out[["处置类(R-A21)", "是否非业务表", "定性依据"]].isna().sum().sum()
A("A3", "三列逐行有值（199×3，空值=0）", "空值=0", f"空值={nn}", nn == 0)
# A4 机械映射
bad = int(((out["处置类(R-A21)"] == "EXCLUDE") != (out["是否非业务表"] == "是")).sum())
A("A4", "四分类→是否非业务表 机械映射（EXCLUDE→是；T1/T2/NORMAL→否）", "违例=0", f"违例={bad}", bad == 0)
# A5 R-A21b 双向互斥
b1 = int(((out["是否非业务表"] == "是") & (out["处置类(R-A21)"] != "EXCLUDE")).sum())
b2 = int(((out["是否非业务表"] == "否") & (out["处置类(R-A21)"] == "EXCLUDE")).sum())
A("A5", "R-A21b 双向互斥（是⟺EXCLUDE）", "违例=0", f"是∧非EXCLUDE={b1}；否∧EXCLUDE={b2}", b1 == 0 and b2 == 0)
# A6 四列逐格 diff（L3/L4/BI/场景句）
src2 = src.set_index(["表英文名称", "数据库名"]); out2 = out.set_index(["表英文名称", "数据库名"])
for i, col in enumerate(["所属BI业务项", "一句话业务场景", "表的作用", "所属系统的功能模块"], 1):
    a = src2[col].reindex(out2.index); b = out2[col]
    d = int((a.fillna("§NA§") != b.fillna("§NA§")).sum())
    A(f"A6-{i}", f"{col} 逐格 diff（vs 21e49a7）", "diff=0", f"diff={d}", d == 0)
# A7 L3/L4 载体未改
try:
    rc = subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", BASELINE, "--",
                         "20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv"],
                        capture_output=True).returncode
    A("A7", "L3/L4 载体 S5S7_挂载处置_199表.csv 相对基线未改动", "变更=0", f"git diff 退出码={rc}", rc == 0)
except Exception as e:
    A("A7", "L3/L4 载体未改动", "变更=0", f"异常 {e}", False)
# A8 T1 张数落 40–60 区间
t1 = int((out["处置类(R-A21)"] == "T1").sum())
A("A8", "T1 张数落南山卡 10 估算区间 40–60", "40 ≤ T1 ≤ 60", f"T1={t1}", 40 <= t1 <= 60)
# A9 定性依据逐行含字段名（禁仅表名自证）
ev_txt = out["定性依据"].astype(str)
noname = ev_txt.str.contains(r"含「[^」]*」→T1|^表名含|^中文名含")
hasfield = ev_txt.str.contains(r"[A-Za-z][A-Za-z_]{2,}|×\d+|键：|度量×")
v9 = int((noname & ~hasfield).sum())
A("A9", "定性依据逐行写字段名（禁以表名/中文名关键词为唯一依据）", "违例=0",
  f"仅表名自证且无字段证据={v9}", v9 == 0)
# A10 字段面证据覆盖
dif["有字段证据"] = dif["字段面证据"].astype(str).str.len() > 10
A("A10", "199 行逐行有字段面证据（第5类须写「无字段清单」）", "覆盖=199",
  f"覆盖={int(dif['有字段证据'].sum())}", int(dif["有字段证据"].sum()) == 199)
# A11 字段清单可用性
miss = [(t, d) for t, d in zip(out["表英文名称"].astype(str).str.upper(), out["数据库名"].astype(str).str.upper())
        if (t, d) not in field_tabs]
A("A11", "字段清单可获得性（表+库精确命中补全后全量）", "缺失=0", f"缺失={len(miss)}", len(miss) == 0)
# A12 R-A42 快照族不进 T1
snap = out[out["表英文名称"].astype(str).str.contains(r"(_bk\d{6,8}|_\d{8}|_history|_his|_snap|_backup)$", regex=True, case=False)]
A("A12", "R-A42 快照族不进 T1", "快照族∧T1=0", f"命中快照族={len(snap)}, 其中T1={int((snap['处置类(R-A21)']=='T1').sum())}",
  int((snap["处置类(R-A21)"] == "T1").sum()) == 0)
# A13 BI 互斥（是否非业务表=是 ⇔ BI=无）
bi = out["所属BI业务项"].astype(str).str.strip()
bi_none = bi.str.startswith("无")            # 「无」「无（技术实现表）」同属技术表标注
is_tech = (bi_none)
v13 = int(((out["是否非业务表"] == "是") & (~bi_none)).sum() + ((out["是否非业务表"] == "否") & bi_none).sum())
A("A13", "skill §8#3 互斥：是否非业务表=是 ⇔ 所属BI业务项=无（含「无（技术实现表）」）", "违例=0",
  f"违例={v13}（是∧BI非无=0；否∧BI=无=0）", v13 == 0)
# A14 幂等
sys.path.insert(0, str(BASE / "审计"))
import importlib.util
spec = importlib.util.spec_from_file_location("ra45", BASE / "审计" / "R-A45重判_执行脚本.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
tmp = BASE / "审计" / "_idem_tmp.csv"
orig = mod.OUT; mod.OUT = tmp; mod.DIFF_CSV = BASE / "审计" / "_idem_diff.csv"
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    mod.main()
again = pd.read_csv(tmp)
same = out.fillna("§NA§").equals(again.fillna("§NA§"))
sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()[:16]
A("A14", "幂等（纯函数二次重建逐格相等）", "diff=0", f"逐格相等={same}；sha256={sha}", same)
tmp.unlink(missing_ok=True); (BASE / "审计" / "_idem_diff.csv").unlink(missing_ok=True)
# A15 分布记录
vc = out["处置类(R-A21)"].value_counts().to_dict()
A("A15", "分类分布（R-A21 基线 137/10/51/1 → R-A45 重判）", "记录实测",
  f"T1={vc.get('T1')}／T2={vc.get('T2')}／NORMAL={vc.get('NORMAL')}／EXCLUDE={vc.get('EXCLUDE')}", True)
A("A15b", "T1 变化量（基线 137 → 本次）", "记录实测",
  f"{137} → {vc.get('T1')}（Δ{vс if False else (vc.get('T1')-137)}）".replace("vс if False else ",""), True)
# A16 变更明细
A("A16", "差异表逐行：表｜原定性(T1)｜新定性｜字段面证据｜是否变更", "11 列齐全",
  f"列={len(dif.columns)}；变更行={int((dif['是否变更']=='是').sum())}", len(dif.columns) >= 11)
# A17 召回集合完整性
A("A17", "名称召回集合 = R-A21 T1 全集 + R-A45 新增召回（源 T1=137 全部纳入字段面复判）",
  "源T1 全部已复判", f"源T1={int((src['处置类(R-A21)']=='T1').sum())}，差异表名称召回=是 {int((dif['名称召回']=='是').sum())}",
  int((dif["名称召回"] == "是").sum()) >= int((src["处置类(R-A21)"] == "T1").sum()))
# A18 T2 增量说明
t2new = dif[(dif["原定性(R-A21)"] == "T1") & (dif["新定性(R-A45)"] == "T2")]
t2ok = t2new["字段面证据"].astype(str).str.contains("口径定义|零业务金额度量|配置/映射类|零指标列")
A("A18", "T1→T2 增量逐行有口径定义/配置映射字段面证据", "每行证据含「口径定义/零业务金额度量/配置映射」",
  f"T1→T2={len(t2new)} 行，缺证据={int((~t2ok).sum())}", int((~t2ok).sum()) == 0)
pd.DataFrame(res).to_csv(SELF, index=False, encoding="utf-8-sig")
print(pd.DataFrame(res).to_string(max_colwidth=60))
print("\nFAIL 数:", int((pd.DataFrame(res)["结论"] == "FAIL").sum()))
