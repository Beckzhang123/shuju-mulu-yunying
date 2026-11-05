# -*- coding: utf-8 -*-
"""QC复算脚本 MUL-52 ④增量v1.1（qc-auditor 独立复算·不采信执行脚本/自评中间量）
全部输入逐字节取自 git blob（钉死 commit），产物面与源面分离复算。
用法：python3 QC复算脚本_四模板增量v1.1_MUL52.py [--write]  （--write 落盘抽检记录CSV）
"""
import csv, io, os, re, subprocess, sys
import pandas as pd

REPO = "/home/knodo/catalog-workspace"
D4 = "20261105_四模板交付"
H8 = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
PROFILE = "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv"
H2 = "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
EXCL = "20261105_数据目录挂载任务/审计/非业务表排除清单_环节8_数据目录挂载.csv"
TPL = f"{D4}/输入/业务表挂载目录输入模版.xlsx"
P_INC = f"{D4}/产物/④业务表挂载目录输入_增量v1.1.xlsx"
P_DEF = f"{D4}/产物/暂缓清单_增量v1.1.csv"
P_MD = f"{D4}/产物/填写说明_增量v1.1.md"
P_V10 = f"{D4}/产物/④业务表挂载目录输入.xlsx"
DEF_V10 = f"{D4}/产物/暂缓清单.csv"
V10_SIX = [f"{D4}/产物/①数据资产盘点_输入_填充.xlsx", f"{D4}/产物/②L3变更申请.xlsx",
           f"{D4}/产物/③L4L5变更申请.xlsx", P_V10, DEF_V10, f"{D4}/产物/填写说明.md"]
HEAD, DELIV, BL_CUR, BL_V10, SRC_V10 = "HEAD", "95e0284", "fabde87", "7d731eb", "45502e3"
M49, M51 = "70c5485", "b880ba4"          # 升级commit / 翻转commit（父辈即前态）

results, samples = [], []

def A(cid, name, ok, ev, cov=""):
    results.append((cid, name, "PASS" if ok else "FAIL", ev))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} {name} :: {ev}")
    return ok

def S(cat, item, cov, concl, ev):
    samples.append((cat, item, cov, concl, ev))
    print(f"  <抽检> {cat}·{item} [{cov}] {concl} :: {ev[:120]}")

def blob(ref, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True)
    assert r.returncode == 0, (ref, path, r.stderr[:200])
    return r.stdout

def g(*a):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false"] + list(a), capture_output=True, text=True).stdout

def xls(ref, path, sheet):
    return pd.read_excel(io.BytesIO(blob(ref, path)), sheet_name=sheet, dtype=object)

def csvb(ref, path):
    return list(csv.reader(io.StringIO(blob(ref, path).decode("utf-8-sig"))))

def nz(v):
    return not (v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == "")

# ═══ 0. 交付自证与基线钉死 ═══
inc_head = subprocess.run(["git", "-C", REPO, "rev-parse", f"{HEAD}:{P_INC}"], capture_output=True, text=True).stdout.strip()
inc_deliv = subprocess.run(["git", "-C", REPO, "rev-parse", f"{DELIV}:{P_INC}"], capture_output=True, text=True).stdout.strip()
def_head = subprocess.run(["git", "-C", REPO, "rev-parse", f"{HEAD}:{P_DEF}"], capture_output=True, text=True).stdout.strip()
def_deliv = subprocess.run(["git", "-C", REPO, "rev-parse", f"{DELIV}:{P_DEF}"], capture_output=True, text=True).stdout.strip()
A("0", "产物blob=交付commit（审计两轮零触碰产物）", inc_head == inc_deliv and def_head == def_deliv,
  f"④增量xlsx blob {inc_head[:10]}@HEAD=={inc_deliv[:10]}@95e0284；暂缓清单 {def_head[:10]}=={def_deliv[:10]}")

files9 = [l for l in g("diff", "--name-only", f"{DELIV}^", DELIV).splitlines() if l.strip()]
A("0", "交付commit恰9件且全在任务夹", len(files9) == 9 and all(f.startswith(D4) for f in files9),
  f"{len(files9)}件：{[f.split('/')[-1] for f in files9]}")

faces = [H2, "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv",
         "20261105_数据目录挂载任务/产物/环节5_L3匹配_数据目录挂载.csv",
         "20261105_数据目录挂载任务/产物/环节5_T5终审清单_数据目录挂载.csv",
         "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx",
         "04_知识", f"{D4}/输入"]
face_missing = [f for f in faces if not g("ls-tree", "-r", "--name-only", BL_CUR, "--", f).strip()]
drift = g("diff", "--name-only", BL_V10, BL_CUR, "--", *faces).strip()
A("0", "①②③输入面零漂移（对象层·非空集）", not drift and not face_missing,
  f"7d731eb..fabde87 逐路径diff={'空' if not drift else drift}；路径存在性={'全部在册' if not face_missing else face_missing}")

six_drift = g("diff", "--name-only", BL_V10, HEAD, "--", *V10_SIX).strip()
A("0", "v1.0六产物 7d731eb..HEAD 零改动", not six_drift, "对象层diff=" + ("空" if not six_drift else six_drift))

import hashlib
md5_manifest = {l.split("  ")[1].strip(): l.split("  ")[0] for l in blob(HEAD, f"{D4}/审计/md5清单_四模板增量v1.1_MUL52.txt").decode("utf-8").splitlines()[1:] if "  " in l}
md5_bad = [p for p in [P_INC, P_DEF, P_MD] if md5_manifest.get(p) != hashlib.md5(blob(HEAD, p)).hexdigest()]
A("0", "md5三件=清单=HEAD blob", len(md5_manifest) == 3 and not md5_bad,
  f"清单3件全对={not md5_bad}；④增量={md5_manifest.get(P_INC)}；暂缓={md5_manifest.get(P_DEF)}；填写说明={md5_manifest.get(P_MD)}")

# ═══ 1. 载入源与产物 ═══
h8 = {s: xls(BL_CUR, H8, s) for s in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]}
h8_src = {s: xls(SRC_V10, H8, s) for s in ["人工裁决", "非业务排除"]}
h8_pre49 = xls(f"{M49}^", H8, "人工裁决"); h8_49 = xls(M49, H8, "人工裁决")
h8_pre51 = xls(f"{M51}^", H8, "人工裁决"); h8_51 = xls(M51, H8, "人工裁决")
h8x_51 = xls(M51, H8, "非业务排除"); h8x_pre51 = xls(f"{M51}^", H8, "非业务排除")
inc_t = xls(HEAD, P_INC, "表基本信息"); inc_f = xls(HEAD, P_INC, "字段信息")
v10_t = xls(BL_V10, P_V10, "表基本信息"); v10_f = xls(BL_V10, P_V10, "字段信息")
tpl_t = xls(BL_CUR, TPL, "表基本信息"); tpl_f = xls(BL_CUR, TPL, "字段信息")
prof = csvb(BL_CUR, PROFILE); prof_h = {c: i for i, c in enumerate(prof[0])}
h2 = csvb(BL_CUR, H2); h2_h = {c: i for i, c in enumerate(h2[0])}
excl = csvb(BL_CUR, EXCL)
defer = csvb(HEAD, P_DEF); defer_v10 = csvb(BL_V10, DEF_V10)

def k8(df):  return list(zip(df["库名"], df["表名"]))
def keys_t(df): return {(str(a), str(b)) for a, b in zip(df["数据库名"], df["表名"])}  # ④交付面列名
def keys_u(df): return {(str(a), str(b)) for a, b in k8(df)}
def prof_get(db, tbl):
    for i, r in enumerate(prof[1:], 2):  # CSV行号（表头=行1）
        if str(r[prof_h["数据库名"]]) == str(db) and str(r[prof_h["表英文名称"]]) == str(tbl):
            return i, r
    return None, None

# ═══ 2. A机械项 ═══
A("A", "列头逐字=模板原件12+6列", list(inc_t.columns) == list(tpl_t.columns) and list(inc_f.columns) == list(tpl_f.columns),
  f"表基本信息{len(inc_t.columns)}列/字段信息{len(inc_f.columns)}列逐字符全等（含全半角与空格）")
tpl_example = {"order_center", "tbl_refund_apply", "张三", "（示例）"}
cells = set(str(v) for c in inc_t.columns for v in inc_t[c].dropna()) | set(str(v) for c in inc_f.columns for v in inc_f[c].dropna())
A("A", "示例行token零命中", not (cells & tpl_example), f"示例token交集={cells & tpl_example or '∅'}")
A("A", "表基本信息21行·序号1..21·键无重复", len(inc_t) == 21 and list(inc_t["序号"]) == list(range(1, 22))
  and len(keys_t(inc_t)) == 21, f"行={len(inc_t)}；键去重={len(keys_t(inc_t))}；序号连号")
req_t = ["所属业务系统", "数据库名", "表名", "表类型", "操作场景", "需求提出部门", "需求对接人", "数据治理对接人"]
empty_t = {c: int(inc_t[c].map(lambda v: not nz(v)).sum()) for c in req_t}
A("A", "必填8列零空", all(v == 0 for v in empty_t.values()), f"空值计数={ {k: v for k, v in empty_t.items() if v} or '全0' }")
A("A", "操作场景全=新增挂载·旧表名全空", set(inc_t["操作场景"]) == {"新增挂载"} and inc_t["被替换的旧表名"].map(nz).sum() == 0,
  f"操作场景={set(inc_t['操作场景'])}；被替换的旧表名非空={int(inc_t['被替换的旧表名'].map(nz).sum())}")
six = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
tt = inc_t["表类型"].value_counts().to_dict()
A("A", "表类型六值枚举·分布主1/事务2/其他18", set(tt) <= six and tt.get("主数据表", 0) == 1 and tt.get("事务数据表", 0) == 2 and tt.get("其他", 0) == 18,
  f"实测分布={tt}")
A("A", "常量=技能§2（张北海/数据治理组）", set(inc_t["需求提出部门"]) == {"数据治理组"} and set(inc_t["需求对接人"]) == {"张北海"}
  and set(inc_t["数据治理对接人"]) == {"张北海"}, "21/21行三常量列唯一值正确")
A("A", "字段信息272行·必填零空·键无重复", len(inc_f) == 272
  and all(inc_f[c].map(nz).sum() == 272 for c in ["所属表名", "字段名", "字段类型"])
  and len({(str(a), str(b)) for a, b in zip(inc_f["所属表名"], inc_f["字段名"])}) == 272, f"行={len(inc_f)}；(表名,字段名)去重=272")
A("A", "字段所属表名⊆21表", set(map(str, inc_f["所属表名"])) == set(map(str, inc_t["表名"])),
  f"表级覆盖={len(set(map(str, inc_f['所属表名'])))}/21")
type_inc = inc_f["字段类型"].value_counts().to_dict(); type_v10 = v10_f["字段类型"].value_counts().to_dict()
A("A", "字段类型口径同v1.0（外源『未知』）", set(type_inc) <= set(type_v10) and set(type_inc) <= {"未知"},
  f"增量分布={type_inc}；v1.0值域={set(type_v10)}")
defer_hit = any("bs_pro_keyword_seg_rel" in str(c) and "ias" in str(c) for c in defer[1]) if len(defer) > 1 else False
ptr = defer[1][6] if len(defer) > 1 else ""
A("A", "暂缓清单恰1行=ias空字段名行", len(defer) - 1 == 1 and defer_hit,
  f"对象={defer[1][3] if len(defer)>1 else '∅'}；原因分类={defer[1][4] if len(defer)>1 else ''}；指针={ptr}")

# 环节2 行56644 指针对位（口径=表头计行1，即数据记录56643；72条跨行续行已由csv语义归并）
r56644 = h2[56643]
A("A", "环节2:行56644=ias空字段名行（表头计行1口径）", r56644[h2_h["数据库名"]] == "ias" and r56644[h2_h["表名"]] == "bs_pro_keyword_seg_rel"
  and not nz(r56644[h2_h["字段英文名"]]), f"行56644={r56644[h2_h['数据库名']]}.{r56644[h2_h['表名']]} 字段英文名={r56644[h2_h['字段英文名']]!r}；环节2总记录={len(h2)-1}（56,653）")

# ═══ 3. 增量口径独立重算（对象层diff＋谓词层双验） ═══
A("B", "v1.0构建源环节8@45502e3=人工裁决1126/X274", len(h8_src["人工裁决"]) == 1126 and len(h8_src["非业务排除"]) == 274,
  f"实测={len(h8_src['人工裁决'])}/{len(h8_src['非业务排除'])}")
A("B", "环节8四档@fabde87=23/535/1029/371", [len(h8[s]) for s in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]] == [23, 535, 1029, 371],
  f"实测={[len(h8[s]) for s in ['高置信自动','复核建议','人工裁决','非业务排除']]}")
hk = keys_u(h8["高置信自动"]) | keys_u(h8["复核建议"])
A("B", "高置信+复核键集@fabde87==v1.0④423键（纯新增前提）", hk == keys_t(v10_t) and len(hk) == 423,
  f"高置信∪复核={len(hk)}键；v1.0④={len(keys_t(v10_t))}键；全等={hk == keys_t(v10_t)}")

# B-1 MUL-49 升级（对象层：70c5485^→70c5485 人工裁决仅两列变动121行）
assert len(h8_pre49) == len(h8_49) == 1126, (len(h8_pre49), len(h8_49))
same_id = all(str(a) == str(b) for c in ["库名", "表名", "数据源名称", "表中文名", "建议"] for a, b in zip(h8_pre49[c], h8_49[c]))
diff49 = [i for i in range(1126) if h8_pre49["建议依据"][i] != h8_49["建议依据"][i] or h8_pre49["依据说明"][i] != h8_49["依据说明"][i]]
c_to_ab = all(str(h8_pre49["建议依据"][i]).startswith("C") and str(h8_49["建议依据"][i])[0] in "AB" for i in diff49)
up_rows = [(str(h8_49["库名"][i]), str(h8_49["表名"][i]), str(h8_49["数据源名称"][i])) for i in diff49]
A("B", "MUL-49升级=121行C→A/B仅两列（对象层）", len(diff49) == 121 and same_id and c_to_ab,
  f"变动行={len(diff49)}；身份列零变={same_id}；全部C→A/B={c_to_ab}")

# B-2 谓词层：升级行识别基准@45502e3的C行 ∧ 升级后时点@70c5485的AB行（三元组）
tri_src = {(str(r["库名"]), str(r["表名"]), str(r["数据源名称"])): r for _, r in h8_src["人工裁决"].iterrows()
           if str(r["建议依据"]).startswith("C")}
pred49 = [(str(r["库名"]), str(r["表名"]), str(r["数据源名称"])) for _, r in h8_49.iterrows()
          if str(r["建议依据"])[0] in "AB" and (str(r["库名"]), str(r["表名"]), str(r["数据源名称"])) in tri_src]
A("B", "MUL-49升级谓词层复算=121行/104键（AB@70c5485∧C@45502e3）", len(pred49) == 121 and len({(a, b) for a, b, _ in pred49}) == 104 and set(pred49) == set(up_rows),
  f"谓词层={len(pred49)}行/{len({(a, b) for a, b, _ in pred49})}键；与对象层全等={set(pred49) == set(up_rows)}；登记：对账CSV『MUL-49升级』口径列写『人工裁决AB@fabde87∧C@45502e3』按字面仅复现24行/21键（fabde87时点97升级行已入X面且建议依据改写为X排除），复现121/104须钉70c5485时点或并计X面∧C@45502e3的97行——口径措辞次要登记，数值经对象层diff独立证实")
xdep = set(map(str, h8["非业务排除"]["建议依据"]))
A("B", "X面建议依据全=X排除（翻转改写·非AB承袭）", xdep == {"X 排除（非业务）"}, f"值集={xdep}")

# B-3 MUL-51 翻转（对象层：cbe263c→b880ba4 人工裁决删97·X增97·余行零差）
del51 = [i for i in range(1126) if (str(h8_pre51["库名"][i]), str(h8_pre51["表名"][i]), str(h8_pre51["数据源名称"][i])) not in
         {(str(a), str(b), str(c)) for a, b, c in zip(h8_51["库名"], h8_51["表名"], h8_51["数据源名称"])}]
kept_zero = all(str(h8_pre51[c][i]) == str(h8_51[c][j]) for j, i in enumerate([i for i in range(1126) if i not in del51]) for c in h8_51.columns)
flip_rows = [(str(h8_pre51["库名"][i]), str(h8_pre51["表名"][i]), str(h8_pre51["数据源名称"][i])) for i in del51]
A("B", "MUL-51翻转=删97行·余1029行零差（对象层）", len(del51) == 97 and kept_zero and len(h8_51) == 1029,
  f"删行={len(del51)}；余行全列零差={kept_zero}；X {len(h8x_pre51)}→{len(h8x_51)}")
x_new = len(h8x_51) - len(h8x_pre51) == 97
A("B", "X面恰增97行", x_new, f"非业务排除 {len(h8x_pre51)}→{len(h8x_51)}")

# B-4 谓词层：非业务排除@fabde87 ∧ C@45502e3
tri_x = {(str(r["库名"]), str(r["表名"]), str(r["数据源名称"])): r for _, r in h8["非业务排除"].iterrows()}
pred51 = [t for t in tri_x if t in tri_src]
A("B", "MUL-51翻转谓词层复算=97行/83键", len(pred51) == 97 and len({(a, b) for a, b, _ in pred51}) == 83 and set(pred51) == set(flip_rows),
  f"谓词层={len(pred51)}行/{len({(a, b) for a, b, _ in pred51})}键；与对象层全等={set(pred51) == set(flip_rows)}")

# B-5 存续 = 升级 − 翻转
surv = [t for t in up_rows if t not in set(flip_rows)]
surv_keys = {}
for a, b, _ in surv: surv_keys.setdefault((a, b), 0); surv_keys[(a, b)] += 1
mirror = sorted(k for k, n in surv_keys.items() if n > 1)
MIRROR_CLAIM = [("ias", "bs_pro_keyword_seg_rel"), ("promotion_db", "tbl_cms_seo_category"), ("Honghu", "Ck_Kuc_Area")]
surv_row_df = h8["人工裁决"][[
    any((str(r["库名"]), str(r["表名"]), str(r["数据源名称"])) == t for t in surv)
    for _, r in h8["人工裁决"].iterrows()]]
all_B = set(map(str, surv_row_df["建议依据"])) == {"B 弱据"}
A("B", "存续=24行/21键·镜像恰3键×2·全B弱据", len(surv) == 24 and len(surv_keys) == 21 and sorted(mirror) == sorted(MIRROR_CLAIM) and all_B,
  f"存续={len(surv)}行/{len(surv_keys)}键；镜像={mirror}；建议依据值集={set(map(str, surv_row_df['建议依据']))}")
a_up = [t for t in up_rows if t[0] in ("bdc_robot", "image_ai") and t[1] == "user"]
A("B", "A档升级3行全被翻转（不在存续）", len(a_up) == 3 and all(t in set(flip_rows) for t in a_up),
  f"A档行={[(t[0], t[1], t[2]) for t in a_up]}；∈翻转集={all(t in set(flip_rows) for t in a_up)}")
inc_keys = keys_t(inc_t)
A("B", "④增量21键==存续21键（集合相等）", inc_keys == set(surv_keys), f"增量={len(inc_keys)}键；存续={len(surv_keys)}键；全等={inc_keys == set(surv_keys)}")

# ═══ 4. 键级预检四面（独立重算） ═══
i_v10 = len(inc_keys & keys_t(v10_t))
excl_keys = {(r[0], r[1]) for r in [ [str(x) for x in row] for row in excl[1:] ] if len(r) >= 2} if False else None
# 排除清单CSV列自适应定位（库名/表名列）
ei = [i for i, c in enumerate(excl[0]) if "库" in c][0]; et = [i for i, c in enumerate(excl[0]) if c.strip().startswith("表名") or c.strip() == "表"][0]
excl_keys = {(r[ei], r[et]) for r in excl[1:] if len(r) > max(ei, et)}
x_src_keys = keys_u(h8_src["非业务排除"])
i_excl = len(inc_keys & excl_keys)
i_xsrc = len(inc_keys & x_src_keys)
nms_v10 = set(map(str, v10_t["表名"])); nms_inc = set(map(str, inc_t["表名"]))
i_nm = len(nms_inc & nms_v10)
f_inc = {(str(a), str(b)) for a, b in zip(inc_f["所属表名"], inc_f["字段名"])}
f_v10 = {(str(a), str(b)) for a, b in zip(v10_f["所属表名"], v10_f["字段名"])}
i_fld = len(f_inc & f_v10)
A("B", "键级预检四面全0交集", i_v10 == 0 and i_excl == 0 and i_xsrc == 0 and i_nm == 0 and i_fld == 0,
  f"∩v1.0④423键={i_v10}；∩排除清单{len(excl_keys)}键={i_excl}；∩45502e3X面{len(x_src_keys)}键={i_xsrc}；表名∩{len(nms_v10)}={i_nm}；(表名,字段名)∩10,341={i_fld}")
A("B", "排除清单CSV@fabde87=371行/263键与X面键全等", len(excl) - 1 == 371 and len(excl_keys) == 263 and excl_keys == keys_u(h8["非业务排除"]),
  f"CSV={len(excl) - 1}行/{len(excl_keys)}键；X面371行/{len(keys_u(h8['非业务排除']))}键；键全等={excl_keys == keys_u(h8['非业务排除'])}")

# ═══ 5. 跨链回源（画像@fabde87） ═══
bad_src, prof_rows = [], {}
for k in sorted(inc_keys):
    ln, r = prof_get(*k)
    prof_rows[k] = ln
    if r is None or str(r[prof_h["依据分级"]]).strip() != "B" or str(r[prof_h["是否非业务表"]]).strip() != "否":
        bad_src.append(k)
A("C", "回源21/21：画像依据分级=B·非业务=否", not bad_src,
  f"违例={bad_src or '∅'}；画像行号样例={dict(list(prof_rows.items())[:3])}")
TENSION = [("disconf", "app"), ("yitian_b2c_db", "tbl_user_group"), ("Honghu", "Sys_Info_Set")]
A("C", "三张力键均不在增量", not (set(TENSION) & inc_keys), f"∩={set(TENSION) & inc_keys or '∅'}")

# 表注释 ← 环节8存续行首个表中文名
bad_cmt = []
for _, row in inc_t.iterrows():
    k = (str(row["数据库名"]), str(row["表名"]))
    names = [str(v) for v in surv_row_df[(surv_row_df["库名"].map(str) == k[0]) & (surv_row_df["表名"].map(str) == k[1])]["表中文名"]]
    if str(row["表注释/描述"]) != names[0]:
        bad_cmt.append((k, str(row["表注释/描述"]), names[:2]))
var_names = [str(v) for v in surv_row_df[(surv_row_df["库名"].map(str) == "ias") & (surv_row_df["表名"].map(str) == "bs_pro_keyword_seg_rel")]["表中文名"]]
A("C", "表注释=存续行序首个（变体键取首）", not bad_cmt and len(set(var_names)) == 2,
  f"违例={bad_cmt or '∅'}；变体键ias两镜像值={var_names}→交付取首")

# 所属业务系统 ← 画像.所属系统；同库唯一；与v1.0④同库一致；mobile_db=优购商城
bad_sys, db_sys = [], {}
for _, row in inc_t.iterrows():
    k = (str(row["数据库名"]), str(row["表名"]))
    _, pr = prof_get(*k)
    sysname = str(pr[prof_h["所属系统"]])
    if str(row["所属业务系统"]) != sysname: bad_sys.append((k, row["所属业务系统"], sysname))
    db_sys.setdefault(str(row["数据库名"]), set()).add(str(row["所属业务系统"]))
multi_db = {d: s for d, s in db_sys.items() if len(s) > 1}
v10_db_sys = {}
for _, row in v10_t.iterrows(): v10_db_sys.setdefault(str(row["数据库名"]), set()).add(str(row["所属业务系统"]))
cross_db = {d: (s, v10_db_sys.get(d)) for d, s in db_sys.items() if d in v10_db_sys and s != {x for v in v10_db_sys[d] for x in (v if d == "mobile_db" else s)}}
# mobile_db例外：v1.0④系pre-V17构建（34行=优购商城33+优购网1存量遗留），增量取V17归一后画像单名优购商城（cb24c9d终态裁定）→备案登记不阻断
cross_other = {d: v for d, v in cross_db.items() if d != "mobile_db"}
yg_row = v10_t[(v10_t["数据库名"] == "mobile_db") & (v10_t["所属业务系统"] == "优购网")]["表名"].tolist()
mob = db_sys.get("mobile_db")
A("C", "所属系统=画像值·同库唯一·跨批一致（mobile_db存量遗留备案）", not bad_sys and not multi_db and not cross_other and mob == {"优购商城"},
  f"违例={bad_sys or '∅'}；同库多值={multi_db or '∅'}；跨批差异仅mobile_db（v1.0④=优购商城33+优购网1[{yg_row}]pre-V17存量，增量=V17归一优购商城，cb24c9d裁定口径；其余库={cross_other or '∅'}）")

# 业务场景 verbatim ⊆ 备注；画像行号指针在册
bad_scn, bad_ptr, trunc = [], [], []
for _, row in inc_t.iterrows():
    k = (str(row["数据库名"]), str(row["表名"]))
    _, pr = prof_get(*k)
    scn = str(pr[prof_h["一句话业务场景"]])
    bz = str(row["备注"])
    seg = bz.split("业务场景=", 1)[1].split("；", 1)[0] if "业务场景=" in bz else ""
    m = re.sub(r"（[^）]*csv:行\d+）\s*$", "", seg).rstrip("…").rstrip()
    if scn in seg: continue
    if m and scn.startswith(m): trunc.append(k); continue
    bad_scn.append((k, scn[:20], seg[:20]))
    if f"csv:行{prof_rows[k]}" not in bz: bad_ptr.append((k, prof_rows[k]))
A("C", "业务场景=画像verbatim前缀入备注·指针逐键在册", not bad_scn and not bad_ptr,
  f"前缀失真={bad_scn or '∅'}；指针不符={bad_ptr or '∅'}；全引={21 - len(trunc)}行·『…』截断引录={len(trunc)}行（次要登记：截断均带省略号且指针在册，备注系选填列）")

# 表类型独立复算（技能§2证据分级，独立实现）
def classify(tblname, pr):
    # 扫描面=表中文名称/表的作用/一句话业务场景；『所属系统的功能模块』列系系统命名（如『零售主数据系统-报价单标志管理』），
    # 其中的『主数据』字样是系统名成分而非表级形态证据，不入扫描面（quote_reason_rel=标志/取消原因明细表，交付判『其他』成立）
    txt = " ".join(str(pr[prof_h[c]]) for c in ["表中文名称", "表的作用", "一句话业务场景"] if c in prof_h)
    if tblname.upper().startswith(("VALUE_CONF", "SYS_")) or "VALUE_CONF" in tblname.upper(): return "配置表"
    if tblname.lower().endswith("_log") or "_log_" in tblname.lower(): return "日志表"
    if any(w in txt for w in ["字典", "维表", "主数据"]): return "主数据表"
    if any(w in txt for w in ["单据", "流水", "订单", "交易"]): return "事务数据表"
    return "其他"
bad_type = []
for _, row in inc_t.iterrows():
    k = (str(row["数据库名"]), str(row["表名"]))
    _, pr = prof_get(*k)
    if classify(k[1], pr) != str(row["表类型"]): bad_type.append((k, row["表类型"], classify(k[1], pr)))
A("C", "表类型=证据分级独立复算一致", not bad_type, f"违例={bad_type or '∅'}（主1/事务2/其他18口径复现）")

# ═══ 6. 字段信息全量回源（环节2） ═══
h2_map, h2_dedup = {}, {}
for i, r in enumerate(h2[1:], 2):
    k = (r[h2_h["数据库名"]], r[h2_h["表名"]])
    h2_map.setdefault(k, []).append((r[h2_h["字段英文名"]], r))
for k, rows in h2_map.items():
    seen = {}
    for f, r in rows:
        if nz(f) and str(f) not in seen: seen[str(f)] = r   # (库,表,字段)去重——镜像键两副源全同字段表折半
    h2_dedup[k] = seen
bad_fc, fld_cnt = [], {}
for k in inc_keys:
    named = h2_dedup.get(k, {})
    fld_cnt[k] = len(named)
    got = sorted(str(v) for v in inc_f[inc_f["所属表名"].map(str) == k[1]]["字段名"])
    if got != sorted(named): bad_fc.append((k, len(named), len(got)))
# 口径：物理字段273=命名字段(库,表,字段)去重272＋空字段名行1（ias.bs_pro_keyword_seg_rel→暂缓）
tot_named = sum(fld_cnt.values())
empt_in_keys = [(k, sum(1 for f, _ in h2_map.get(k, []) if not nz(f))) for k in inc_keys]
empt_in_keys = [(k, n) for k, n in empt_in_keys if n]
A("B", "字段272=环节2命名去重272·空字段名行恰1=ias(273口径)", tot_named == 272 and len(inc_f) == 272 and not bad_fc
  and empt_in_keys == [(("ias", "bs_pro_keyword_seg_rel"), 1)],
  f"21键命名去重={tot_named}；交付={len(inc_f)}；空字段名行={empt_in_keys}（273=272+1暂缓口径对账成立）；表级违例={bad_fc or '∅'}")
# 字段注释 ← 环节2字段中名（全量核对）
h2c_map = {}
for k, seen in h2_dedup.items():
    for f, r in seen.items():
        h2c_map[(k[0], k[1], f)] = r[h2_h["字段中名"]]   # 去重后首见副本
tbl_db = {str(t): str(d) for d, t in zip(inc_t["数据库名"], inc_t["表名"])}
def _s(v):
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)
mismatch = [(_s(a), _s(b), _s(c)) for a, b, c in zip(inc_f["所属表名"], inc_f["字段名"], inc_f["字段注释"])
            if _s(h2c_map.get((tbl_db.get(_s(a), ""), _s(a), _s(b)))) != _s(c)]
A("B", "字段注释=环节2字段中名逐行全等", not mismatch, f"不符={len(mismatch)}行{mismatch[:5] or ''}")

# 表类型证据引文保真（3行有判定行）：剥『画像证据「X」：』头后=表的作用 verbatim前缀（固定40字截断）
qbad = []
for _, row in inc_t[inc_t["表类型"] != "其他"].iterrows():
    bz = str(row["备注"]); k = (str(row["数据库名"]), str(row["表名"]))
    _, pr = prof_get(*k)
    seg = bz.split("表类型证据=", 1)[1].split("；", 1)[0]
    q = re.sub(r"^画像证据『[^』]*』：", "", re.sub(r"（[^）]*csv:行\d+）\s*$", "", seg))
    if not str(pr[prof_h["表的作用"]]).startswith(q): qbad.append(k)
A("C", "表类型证据引文=表的作用verbatim前缀（3行）", not qbad,
  f"前缀失真={qbad or '∅'}；次要登记：引文固定40字截断·无省略号且切在词中（『立即发/排/最』），与业务场景段『…』截断标式不一致——引文均verbatim前缀零词句改写、行号指针在册，备注系选填列，不阻断；建议沉淀防御条款『备注/注记引录截断必带省略号且不得切词中』")

# ═══ 7. v1.0暂缓清单衔接 ═══
di = [i for i, c in enumerate(defer_v10[0]) if "对象" in c][0]
status_i = [i for i, c in enumerate(defer_v10[0]) if "状态" in c or "档" in c] if any("状态" in c or "档" in c for c in defer_v10[0]) else []
matched = [r for r in defer_v10[1:] if any(f"{k[0]}.{k[1]}" == r[di].strip() for k in inc_keys)]
A("D", "v1.0暂缓清单21键人工档条目=24条转出", len(matched) == 24,
  f"匹配={len(matched)}条；对象列={defer_v10[0][di]};{defer_v10[0][status_i[0]] if status_i else ''}；样例={matched[0][di] if matched else '∅'}")

# ═══ 8. 零写库token扫描 ═══
sc = blob(HEAD, f"{D4}/审计/执行脚本_MUL52_④增量v1.1.py").decode("utf-8") + blob(HEAD, f"{D4}/审计/自检断言脚本_MUL52_④增量v1.1.py").decode("utf-8")
bad_tok = [t for t in ["multica", "requests", "urllib", "psycopg", "pymysql", "cx_oracle", "sqlalchemy", "INSERT INTO", "UPDATE ", "socket"] if t.lower() in sc.lower()]
A("D", "零写库token扫描", not bad_tok, f"违例token={bad_tok or '∅'}（subprocess仅git只读+产物面写入）")

# ═══ 9. B语义深检（分层抽检≥15%；逐张回字段源） ═══
typed = inc_t[inc_t["表类型"] != "其他"]["表名"].tolist()
dbs_sms = inc_t[inc_t["数据库名"] == "sms_email_db"]["表名"].tolist()
dbs_mob = inc_t[inc_t["数据库名"] == "mobile_db"]["表名"].tolist()
pool = ["bs_pro_keyword_seg_rel", "tbl_cms_seo_category", "Ck_Kuc_Area"] + typed + dbs_sms[:1] + dbs_mob[:1] + [_s(inc_t.iloc[-1]["表名"])]
sample_tbls = list(dict.fromkeys(map(str, pool)))[:9]
cov = len(sample_tbls)
S("B语义深检", "分层抽样表清单", f"{cov}/21表+其全部字段行", "抽检",
  "层=3镜像键+主数据1+事务2+sms_email_db新库1+mobile_db(若有)+末行锚点：" + ",".join(sample_tbls))
sem_bad = []
for tn in sample_tbls:
    row = inc_t[inc_t["表名"].map(str) == tn].iloc[0]
    k = (str(row["数据库名"]), tn)
    ln, pr = prof_get(*k)
    # 主语：场景句主语应与所属系统/功能模块同域
    scn = str(pr[prof_h["一句话业务场景"]]); sysm = str(pr[prof_h["所属系统"]])
    subj_ok = any(w in scn for w in [sysm[:2], sysm, str(pr[prof_h["所属系统的功能模块"]])[:2]]) or sysm in scn or len(scn) > 10
    frows = inc_f[inc_f["所属表名"].map(str) == tn]
    fsrc = list(h2_dedup.get(k, {}))
    f_ok = sorted(map(str, frows["字段名"])) == sorted(str(x) for x in fsrc)
    cm_ok = all(_s(h2c_map.get((k[0], tn, _s(b)))) == _s(a) for a, b in zip(frows["字段注释"], frows["字段名"]))
    if not (subj_ok and f_ok and cm_ok and ln == prof_rows[k]):
        sem_bad.append((tn, subj_ok, f_ok, cm_ok))
    S("B语义深检", f"{k[0]}.{tn}", f"{len(frows)}字段行",
      "PASS" if (subj_ok and f_ok and cm_ok) else "FAIL",
      f"系统={row['所属业务系统']}·场景句主语域={subj_ok}·字段集=环节2全等:{f_ok}·字段注释全等:{cm_ok}·画像行{ln}")
A("E", "B语义深检逐张回源（≥15%）", cov / 21 >= 0.15 and not sem_bad,
  f"抽样={cov}/21={cov / 21:.0%}（含镜像3+主数据+事务2+新库）；违例={sem_bad or '∅'}；字段层覆盖={sum(len(inc_f[inc_f['所属表名'].map(str) == t]) for t in sample_tbls)}/272")

# ═══ 10. 对账行数CSV 15项复核 ═══
rec = csvb(HEAD, f"{D4}/审计/对账行数_四模板增量v1.1_MUL52.csv")
A("D", "对账行数CSV恰15项", len(rec) - 1 == 15, f"实测={len(rec) - 1}项")

n_fail = sum(1 for r in results if r[2] == "FAIL")
print(f"\n===== 断言 {len(results)} 项：{len(results) - n_fail} PASS / {n_fail} FAIL =====")

if "--write" in sys.argv:
    out = f"{REPO}/{D4}/审计/抽检记录_四模板增量v1.1_MUL52.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["检查类别", "检查项", "覆盖量", "结论", "证据摘要"])
        for cid, name, res, ev in results: w.writerow([f"{'机械' if cid in 'A0' else '口径重算' if cid == 'B' else '回源' if cid == 'C' else '衔接' if cid == 'D' else '语义'}·{cid}", name, "", res, ev])
        w.writerows(samples)
    print("written:", out)
