#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 证据基座 v2：加英文 L5 名（字段面双语言证据，R-A30 合规）。只读。"""
import csv, io, json, os, re, collections
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
B = os.path.join(ROOT, "20261110_第2.6批_跨域挂载")
W = os.path.dirname(os.path.abspath(__file__))
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
BUSDIR = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")


def load_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def norm(s):
    s = str(s or "").lower()
    return re.sub(r"[\s\-_/／·．.()（）\[\]【】:：,，、;；'\"“”‘’]+", "", s)


def norname(s):
    """字段英文名归一：小写、去下划线数字后缀噪音"""
    s = str(s or "").strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
L3_614 = []
for r in list(wb.worksheets[0].iter_rows(min_row=2, values_only=True)):
    if r[6]:
        L3_614.append({"L1": str(r[0] or "").strip(), "L2": str(r[2] or "").strip(),
                       "L3": str(r[6]).strip(), "定义": str(r[8] or "").strip(),
                       "部门": str(r[9] or "").strip()})

wb2 = openpyxl.load_workbook(BUSDIR, read_only=True, data_only=True)
L3_CN = collections.defaultdict(set)   # (L1,L2,L3) -> {L5中文归一}
L3_EN = collections.defaultdict(set)   # (L1,L2,L3) -> {L5英文归一}
L4_BY_L3 = collections.defaultdict(set)
L4_CN = collections.defaultdict(set)
L4_EN = collections.defaultdict(set)
n = 0
for r in wb2.worksheets[0].iter_rows(min_row=2, values_only=True):
    l1, l2, l3, l4 = (str(r[0] or "").strip(), str(r[1] or "").strip(),
                      str(r[3] or "").strip(), str(r[4] or "").strip())
    if not l3:
        continue
    n += 1
    if l4:
        L4_BY_L3[(l1, l2, l3)].add(l4)
    l5cn, l5en = str(r[6] or "").strip(), str(r[12] or "").strip()
    if l5cn:
        L3_CN[(l1, l2, l3)].add(norm(l5cn))
        if l4:
            L4_CN[(l1, l2, l3, l4)].add(norm(l5cn))
    if l5en:
        e = norname(l5en)
        L3_EN[(l1, l2, l3)].add(e)
        if l4:
            L4_EN[(l1, l2, l3, l4)].add(e)

s3 = load_csv(os.path.join(B, "产物/S3_L4归属候选.csv"))
s1 = load_csv(os.path.join(B, "产物/S1_注释补全.csv"))
FIELD = collections.defaultdict(list)
for r in s1:
    FIELD[(r["库名"], r["表名"])].append(
        (r["字段英文名"], (r["字段中名补全"] or r["字段中名"] or "").strip()))

AUDIT = re.compile(r"(^id$|^id_|_id$|create|update|modify|insert|delet|operator|creator|updater|"
                   r"version|tenant|remark|备注|创建|修改|更新|录入|制单|审核人|删除|"
                   r"(时间|日期)$|_time$|_date$|_dt$|_at$|is_?del|del_?flag|"
                   r"^(is_|是否)|status|状态$|enable|生效|失效|有效标志|排序|^sort|^seq|序号|"
                   r"流水号$|^pk_|uuid|guid|hash|md5|^flag$|标志$)", re.I)

tblout = {}
for r in s3:
    k = (r["数据库名"], r["表英文名称"])
    fs = FIELD.get(k, [])
    core = [(e, c) for e, c in fs if not (AUDIT.search(e) or AUDIT.search(c))]
    tblout[f"{k[0]}\t{k[1]}"] = {
        "n_all": len(fs),
        "n_core": len(core),
        "core_cn": sorted({norm(c) for e, c in core if c}),
        "core_en": sorted({norname(e) for e, c in core if e}),
    }

OUT = os.path.join(W, "S4_证据基座.json")
json.dump({
    "L3_614": L3_614,
    "L3_CN": {f"{a}\t{b}\t{c}": sorted(v) for (a, b, c), v in L3_CN.items()},
    "L3_EN": {f"{a}\t{b}\t{c}": sorted(v) for (a, b, c), v in L3_EN.items()},
    "L4_BY_L3": {f"{a}\t{b}\t{c}": sorted(v) for (a, b, c), v in L4_BY_L3.items()},
    "tbl": tblout,
}, open(OUT, "w"), ensure_ascii=False)

print(f"614 L3={len(L3_614)}  业务目录行={n}  L3 有CN属性={len(L3_CN)} 有EN属性={len(L3_EN)}")
print("样例:", json.dumps(tblout["retail_rdc\tsys_standard"], ensure_ascii=False)[:260])
