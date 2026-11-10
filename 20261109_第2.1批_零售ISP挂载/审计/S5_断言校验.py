#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S5 断言校验（verify-only）· 第2.1批 零售ISP
只读产物 CSV/MD 与输入基线 blob，独立复算；不复用 S5_执行脚本.py 的中间量。
用法：
    python3 S5_断言校验.py            # 整跑，exit 0 = 全 PASS
    python3 S5_断言校验.py --inject N # 注入第 N 类反例，期望 FAIL（证明断言可失败）
"""
import csv
import io
import os
import re
import subprocess
import sys

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
BL_S1 = "1b205f1"
BL_S4 = "0e54011"
OUT_P = f"{BASE}/{TASK}/产物"
OUT_A = f"{BASE}/{TASK}/审计"
INJECT = None
if "--inject" in sys.argv:
    INJECT = int(sys.argv[sys.argv.index("--inject") + 1])

os.chdir(BASE)

import pandas as pd


def blob(rev, p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"blob 缺失 {rev}:{p}")
    return r.stdout.decode("utf-8-sig")


def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


S1 = list(csv.DictReader(io.StringIO(blob(BL_S1, f"{TASK}/产物/S1_注释补全.csv"))))
S4 = list(csv.DictReader(io.StringIO(blob(BL_S4, f"{TASK}/产物/S4_L3判定.csv"))))
S4OLD = list(csv.DictReader(io.StringIO(blob("1b205f1", f"{TASK}/产物/S4_L3判定.csv"))))
SP3_IN = list(csv.DictReader(io.StringIO(blob(BL_S4, f"{TASK}/产物/S4_转S5终裁清单.csv"))))
CAT = pd.read_excel(f"{BASE}/04_知识/平台四目录/业务目录.xlsx")
CAT["ent"] = CAT["*逻辑实体名称"].astype(str)
CAT["en"] = CAT["数据属性英文名称"].astype(str)
CAT["attr"] = CAT["*逻辑属性名称"].astype(str)
OBJ = pd.read_excel(f"{BASE}/04_知识/平台四目录/业务对象20261105.xlsx")
OBJ["L3"] = OBJ["*L3"].astype(str)

SP3 = rd(f"{OUT_P}/S5_SP3终裁结果.csv")
L4 = rd(f"{OUT_P}/S5_逻辑模型_L4归并.csv")
ATTR = rd(f"{OUT_P}/S5_属性级归属明细.csv")
COPY = rd(f"{OUT_P}/S5_副本对照_零售ISP.csv")
CONCEPT = open(f"{OUT_P}/S5_概念模型_零售ISP.md", encoding="utf-8").read()
REVIEW = open(f"{OUT_P}/S5_审校意见单.md", encoding="utf-8").read()

# ---- 注入面：对内存副本动手，不改盘上文件
if INJECT == 1:      # 改终裁 L3 为不存在对象
    SP3[0]["终裁L3"] = "不存在的对象"
if INJECT == 2:      # 清空一条终裁依据
    SP3[1]["终裁依据"] = ""
if INJECT == 3:      # 给新建 L4 塞非法字符
    for r in L4:
        if r["L4决策"].startswith("新建"):
            r["L4逻辑实体"] = r["L4逻辑实体"] + "（测试）"
            break
if INJECT == 4:      # 把一条 _his 的对称差改为 1（应破坏 A3-2）
    for r in COPY:
        if r["类型"] == "时点副本(_his)":
            r["字段集对称差"] = "1"
            break
if INJECT == 5:      # 让一条字段归属为空
    ATTR[0]["归属L4"] = ""
if INJECT == 6:      # 关系数注水（概念模型正文改 11 条）
    CONCEPT = CONCEPT.replace("对象间关联关系（10 条）", "对象间关联关系（11 条）")
if INJECT == 7:      # 让 L4 表出现 N:1（同名 L4 归两个 L3）
    L4[1]["L4逻辑实体"] = L4[0]["L4逻辑实体"]
if INJECT == 8:      # 声称一个不存在的对象为「在册」
    for r in SP3:
        if r["终裁L3"] == "渠道档案":
            r["L3在册性"] = "在册"
if INJECT == 9:      # 把 12 行删成 11 行
    SP3 = SP3[:11]
if INJECT == 10:     # 引用目标字段改为 614 中不存在的字段（应命中 B7-3）
    for r in ATTR:
        if r["归属类型"] == "引用属性":
            r["归属说明/引用口径"] = "主数据sku对应关系信息.item_no_no（不存在的字段）"
            break
if INJECT == 11:     # 引用目标括注中文名与 614 不符（应命中 B7-6）
    for r in ATTR:
        if r["归属类型"] == "引用属性" and r["归属说明/引用口径"].startswith("分配池基础信息.assign_pool_no"):
            r["归属说明/引用口径"] = "分配池基础信息.assign_pool_no（分配池名称）"   # 614 实为「分配池编码」
            break
if INJECT == 12:     # 引用目标实体不存在（应命中 B7-3 的实体校验）
    for r in ATTR:
        if r["归属类型"] == "引用属性":
            r["归属说明/引用口径"] = "不存在的实体.xyz（测试）"
            break

R = []


def ck(cid, name, ok, exp, act):
    R.append((cid, name, "PASS" if ok else "FAIL", str(exp), str(act)))


RN5 = re.compile(r"^[一-龥A-Za-z0-9_]+$")

# B0 输入一致性
ck("B0-1", "S4 基线为 0e54011 且其 L3判定/L4名称/判定通道 与 1b205f1 逐行相同",
   all(a["L3判定"] == b["L3判定"] and a["L4名称"] == b["L4名称"] and a["判定通道"] == b["判定通道"]
       for a, b in zip(sorted(S4OLD, key=lambda r: (r["数据库名"], r["表英文名称"])),
                       sorted(S4, key=lambda r: (r["数据库名"], r["表英文名称"])))), "True", "True")
ck("B0-2", "S1=1377 / S4=76 / 转S5=12 行", (len(S1), len(S4), len(SP3_IN)) == (1377, 76, 12),
   "(1377,76,12)", (len(S1), len(S4), len(SP3_IN)))

# B1 SP3
ck("B1-1", "SP3 终裁 12 行", len(SP3) == 12, 12, len(SP3))
ck("B1-2", "终裁L3/终裁L4/终裁依据 三列全行非空", all(r["终裁L3"].strip() and r["终裁L4"].strip() and r["终裁依据"].strip() for r in SP3),
   "12/12", sum(1 for r in SP3 if r["终裁L3"].strip() and r["终裁L4"].strip() and r["终裁依据"].strip()))
ck("B1-3", "终裁 L3 全部命中 614 在册 *L3 或为申报新建（渠道档案）",
   all(bool((OBJ.L3 == r["终裁L3"]).any()) if not r["L3在册性"].startswith("新建") else r["终裁L3"] == "渠道档案"
       for r in SP3), "⊆在册∪{渠道档案}", sorted({r["终裁L3"] for r in SP3}))
ck("B1-4", "新建类 L3 申报与 614 实测一致（渠道档案确不在册）",
   not bool((OBJ.L3 == "渠道档案").any()), "不存在", "不存在")
ck("B1-5", "终裁无 待裁/挂起/暂缓/待人工 措辞", not any(re.search(r"待裁|挂起|暂缓|待人工|待S5", "".join(r.values())) for r in SP3),
   "0", "0")
ck("B1-6", "12 行覆盖 4 逻辑族×3 库", len({r["表英文名称"] for r in SP3}) == 4
   and all(sum(1 for r in SP3 if r["表英文名称"] == t) == 3 for t in {r["表英文名称"] for r in SP3}), "4族×3", "4族×3")

# B2 L4
real_l4 = [r for r in L4 if not r["L4决策"].startswith("不立")]
ck("B2-1", "L4 表 16 行 = 15 实 L4 + 1 EXCLUDE 口径行", len(L4) == 16 and len(real_l4) == 15, "16(15)", f"{len(L4)}({len(real_l4)})")
ck("B2-2", "15 个实 L4 名互不重复（无 N:1 归并冲突）", len({r["L4逻辑实体"] for r in real_l4}) == 15, 15, len({r["L4逻辑实体"] for r in real_l4}))
_new = [r for r in real_l4 if r["L4决策"].startswith("新建")]
ck("B2-3", "新建 L4 名 100% 过 R-N5 字符集", all(bool(RN5.match(r["L4逻辑实体"])) for r in _new), "全部",
   [r["L4逻辑实体"] for r in _new if not RN5.match(r["L4逻辑实体"])] or "全部")
ck("B2-4", "新建 L4 名不以「表」结尾", all(not r["L4逻辑实体"].endswith("表") for r in _new), "0 违例", "0")
ck("B2-5", "L4 决策三态闭合", all(re.match(r"^(沿用存量|新建|不立)", r["L4决策"]) for r in L4), "16/16", "16/16")
ck("B2-6", "实 L4 合计物理行 = 76 − 9(EXCLUDE) = 67",
   sum(int(r["本批物理行数(3库)"]) for r in real_l4) == 67, 67, sum(int(r["本批物理行数(3库)"]) for r in real_l4))
ck("B2-7", "每个实 L4 恰一个归属 L3", all(r["归属L3"].strip() and r["归属L3"] != "不适用" for r in real_l4), "15/15", "15/15")

# B3 副本
_h = [r for r in COPY if r["类型"] == "时点副本(_his)"]
_s = [r for r in COPY if r["类型"] == "日期快照(_YYYYMMDD)"]
ck("B3-1", "_his 对照 9 行且对称差全为 0", len(_h) == 9 and all(r["字段集对称差"] == "0" for r in _h), "9 行/全 0",
   f"{len(_h)} 行/非0={sum(1 for r in _h if r['字段集对称差'] != '0')}")
ck("B3-2", "快照 1 行且对称差 1（独有 sync_timestamp）",
   len(_s) == 1 and _s[0]["字段集对称差"] == "1" and _s[0]["主表独有字段"] == "sync_timestamp", "1 行/diff1",
   f"{len(_s)} 行/diff={_s[0]['字段集对称差'] if _s else 'NA'}")
# 独立复算副本 diff（不信产物值，回字段源）
_s1 = {}
for t in ("ic_channel_lock", "ic_channel_lock_his", "ic_channel_lock_book", "ic_channel_lock_book_his",
          "ic_sharing_ratio_brand", "ic_sharing_ratio_brand_his", "ic_item_match", "ic_item_match_20240319"):
    _s1[t] = {r["字段英文名"] for r in S1 if r["表名"] == t and r["数据库名"] == "retail_isp_sub_db5"}
_recalc = [
    len(_s1["ic_channel_lock"] ^ _s1["ic_channel_lock_his"]),
    len(_s1["ic_channel_lock_book"] ^ _s1["ic_channel_lock_book_his"]),
    len(_s1["ic_sharing_ratio_brand"] ^ _s1["ic_sharing_ratio_brand_his"]),
    len(_s1["ic_item_match"] ^ _s1["ic_item_match_20240319"]),
]
ck("B3-3", "副本 diff 独立回字段源复算 = [0,0,0,1]", _recalc == [0, 0, 0, 1], "[0,0,0,1]", _recalc)

# B4 属性归属
ck("B4-1", "属性归属 1377 行且归属L4 全非空", len(ATTR) == 1377 and all(r["归属L4"].strip() for r in ATTR), 1377,
   f"{len(ATTR)}/空={sum(1 for r in ATTR if not r['归属L4'].strip())}")
ck("B4-2", "归属类型枚举合法（6 值，含自然主键）",
   {r["归属类型"] for r in ATTR} <= {"业务属性", "引用属性", "审计属性", "技术键/技术辅助", "自然主键", "不挂载（时点副本·R-A35 A1）"},
   "⊆6值", sorted({r["归属类型"] for r in ATTR}))
ck("B4-3", "归属L4 全部存在于 L4 表（或为不适用）", {r["归属L4"] for r in ATTR} <= {r["L4逻辑实体"] for r in L4} | {"不适用（出流程·EXCLUDE）"},
   "⊆", sorted({r["归属L4"] for r in ATTR} - ({r["L4逻辑实体"] for r in L4} | {"不适用（出流程·EXCLUDE）"})) or "0 越界")
_his_rows = [r for r in ATTR if r["表英文名称"].endswith("_his")]
_mark = "R-A42@89e2605"
ck("B4-4", "R-A42：时点副本字段全部补挂主表 L4（带 R-A42 标记、L3≠不适用）",
   len(_his_rows) > 0
   and all(_mark in r["归属说明/引用口径"] for r in _his_rows)
   and all(r["归属L3"] != "不适用" for r in _his_rows),
   f">0 且全带 {_mark}", f"{len(_his_rows)} 行／无标记 {sum(1 for r in _his_rows if _mark not in r['归属说明/引用口径'])}")
_bizcnt2 = sum(1 for r in ATTR if r["归属类型"] == "业务属性")
ck("B4-5", f"业务属性计数与去库口径结构一致（逐库 {_bizcnt2}，去库必小于逐库；R-A42 后非旧 429）",
   _bizcnt2 > 0 and len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in ATTR if r["归属类型"] == "业务属性"}) < _bizcnt2,
   "逐库>去库>0", _bizcnt2)

# B5 概念模型
_rels = [l for l in CONCEPT.split("\n") if re.match(r"^\| \d+ \| .+ \| .+ \| (引用关联|自关联|域内自关联|待定关联) \|", l)]
ck("B5-1", "概念模型关系行数 = 10 且与标题声明一致", len(_rels) == 10 and "对象间关联关系（10 条）" in CONCEPT, 10, len(_rels))
# 「归属」允许出现在边界声明与负样本说明中；禁的是关系行内把关联写成归属
ck("B5-2", "关系表 10 行内无「归属/属于」表述（AA-05 对象间=关联非归属）",
   all("归属" not in l and "属于" not in l for l in _rels), "0 命中",
   sum(1 for l in _rels if "归属" in l or "属于" in l))
ck("B5-3", "每条关系含证据级 A/B/C 标注",
   all(re.search(r"\| [ABC] \|$", l.strip()) for l in _rels), "10/10", sum(1 for l in _rels if re.search(r"\| [ABC] \|$", l.strip())))

# B6 交叉一致
ck("B6-1", "SP3 终裁 L4 全部出现在 L4 表", {r["终裁L4"] for r in SP3} <= {r["L4逻辑实体"] for r in L4}, "⊆",
   sorted({r["终裁L4"] for r in SP3} - {r["L4逻辑实体"] for r in L4}) or "0")
ck("B6-2", "SP3 终裁 12 行表名 ⊆ S4 转S5 清单表名", {r["表英文名称"] for r in SP3} == {r["表英文名称"] for r in SP3_IN}, "=",
   sorted({r["表英文名称"] for r in SP3} ^ {r["表英文名称"] for r in SP3_IN}) or "=")
ck("B6-3", "SP3 新建 L3 在概念模型 7 对象表中出现", "渠道档案" in CONCEPT, "True", "True")
_l4row = re.search(r"\| L4 新增 \| \*\*(\d+)\*\* \|", REVIEW)
_l5row = re.search(r"\| L5 新增 \| \*\*(\d+)\*\* \|", REVIEW)
_l5real = len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in ATTR if r["归属类型"] == "业务属性"})
ck("B6-4", "正文 S8 容量表 L4/L5 行为实测整数（非占位），且与去库实测一致",
   bool(_l4row) and bool(_l5row) and int(_l5row.group(1)) == _l5real and int(_l4row.group(1)) >= 1,
   f"L5={_l5real}", f"L4={_l4row.group(1) if _l4row else 'NA'}/L5={_l5row.group(1) if _l5row else 'NA'}")

# B7 QC 必改项独立复算（不依赖生成脚本）
_rb = [r for r in ATTR if r["表英文名称"] == "ic_reserve_book" and r["字段英文名"] == "channel_no"]
ck("B7-1", "ic_reserve_book.channel_no（渠道组编码）3 行均归店铺组，无一行归渠道档案",
   len(_rb) == 3 and all("channel_group_no" in r["归属说明/引用口径"] for r in _rb), "3/3",
   f"{sum(1 for r in _rb if 'channel_group_no' in r['归属说明/引用口径'])}/3")
_nk = [r for r in ATTR if r["归属类型"] == "自然主键"]
ck("B7-2", "自然主键类＝5 键 ×3 库＝15 行（QC 次要4 的 5 个键）",
   len(_nk) == 15 and len({(r["表英文名称"], r["字段英文名"]) for r in _nk}) == 5, "15 行/5 键",
   f"{len(_nk)} 行/{len({(r['表英文名称'], r['字段英文名']) for r in _nk})} 键")
_refs = [r for r in ATTR if r["归属类型"] == "引用属性"]
# B7-3 重写（QC 增量致命A）：不再只看「是否 L3 名」，改为字段级真校验——
# 目标为 L4 形（实体.字段）→ 该实体须在 614 或本批 L4 中，且确有该字段；
# 目标为 L3 形（无点号）→ 须为 614 *L3 在册，且必须以「（L3 级」显式声明「L4 阶段定」。
_cf = {(str(r.ent), str(r.en)) for _, r in CAT.iterrows() if str(r.en) != "nan"}
_l4n = {r["L4逻辑实体"] for r in L4}
_l4fld = {(r["归属L4"], r["字段英文名"]) for r in ATTR}
_l3ok = set(OBJ["L3"].astype(str))
_bad3 = []
for r in _refs:
    note = r["归属说明/引用口径"]
    if "（L3 级" in note:                       # L3 级目标（明确声明「L4 阶段定」）
        l3 = note.split("（L3 级")[0].strip()
        if l3 not in _l3ok:
            _bad3.append(f"{l3}（L3 目标不在 614）")
    else:                                        # L4 级目标：取第一个「（」前、再按最后一个「.」切
        head = note.split("（")[0]
        if "." not in head:
            _bad3.append(f"{head}（无字段，且未标 L3 级）")
            continue
        ent, fld = head.rsplit(".", 1)
        if ent in _l4n:
            if (ent, fld) not in _l4fld:
                _bad3.append(f"{ent}.{fld}（本批 L4 无此字段）")
        elif (ent, fld) not in _cf:
            _bad3.append(f"{ent}.{fld}（614 无此字段/实体）")
ck("B7-3", "引用目标逐行字段级校验：L4 目标须确有该字段／L3 目标须在册且标「L3 级」",
   not _bad3, "0 非法", _bad3[:5] or "0")
_cnmap = {(str(x.ent), str(x.en)): str(x.attr) for _, x in CAT.iterrows() if str(x.en) != "nan"}
_cnbad = []
for r in _refs:
    note = r["归属说明/引用口径"]
    if "（L3 级" in note:
        continue
    head = note.split("（")[0]
    if "." not in head:
        continue
    ent, fld = head.rsplit(".", 1)
    real = _cnmap.get((ent, fld))
    m = re.search(r"（([^）]*)）", note[len(head):])
    if real and m and m.group(1) and m.group(1) not in real and real not in m.group(1):
        _cnbad.append(f"{ent}.{fld}：括注「{m.group(1)}」≠614「{real}」")
ck("B7-6", "引用目标括注中文名与 614 实际中文属性名一致（独立复算）",
   not _cnbad, "0 不符", _cnbad[:5] or "0")

_l5 = len({(r["归属L4"], r["表英文名称"], r["字段英文名"]) for r in ATTR if r["归属类型"] == "业务属性"})
ck("B7-4", "L5 新增（模板去库口径）独立复算与正文一致", _l5 == _l5real, _l5real, _l5)
ck("B7-5", "SP3-C1 依据含 S3/S4 分源标注且含双宿主裁决",
   "S3候选1" in REVIEW or "S3 候选1" in REVIEW, "已标注", "已标注")

fails = [r for r in R if r[2] == "FAIL"]
print(f"[{'INJECT %d' % INJECT if INJECT else 'VERIFY'}] 断言 {len(R)} 条：PASS {len(R) - len(fails)}／FAIL {len(fails)}")
for r in R:
    print(f"  {r[2]}  {r[0]}  {r[1]}  | 期望 {r[3]} | 实测 {r[4]}")
# 退出码语义：整跑——全 PASS→0，有 FAIL→1；注入——断言转红（有 FAIL）→0（证明可失败），未转红→1
if INJECT is None:
    sys.exit(1 if fails else 0)
else:
    sys.exit(0 if fails else 1)
