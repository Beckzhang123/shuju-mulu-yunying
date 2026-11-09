# -*- coding: utf-8 -*-
"""
2.3批 S2 三片合流·列结构归一 → 全量292行单件（MUL-159 / MUL-137 子站）

输入基线：commit 0dcfcaa（输入面）/ 三片产物 @HEAD
纪律（派发单硬约束）：
  1. 列结构 = 三片并集 20 列，列序固定；缺列留空 + 备注标 `源片N无此列`，**禁编造**
  2. 只做结构归一；处置类(R-A21)／是否非业务表／一句话业务场景 等判定值**原样搬运，不重判**
  3. 不改三片原文件（只读）
"""
import csv, os, sys, hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')

SLICES = [
    # (片标签, 文件名, 本片终裁列 —— ADJ-33 取列纪律)
    ('片1', 'S2_表画像_片1.csv', '处置类(R-A21)'),   # 片1 无 终裁处置 列，处置类即终裁列
    ('片2', 'S2_表画像_片2.csv', '终裁处置'),        # 片2 处置类(R-A21)=存档/分类器口径列
    ('片3', 'S2_表画像_片3.csv', '终裁处置'),        # 片3 处置类==终裁（A6b 三列自洽），仍有终裁列
]

# 并集 20 列，列序固定：片1 的 18 列在前 + 字段数/终裁处置 接后
UNION_ORDER = [
    '表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
    '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
    '处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由',
    '分类器R-A21', '仲裁依据', '所属系统置信度', '所属系统证据',
    '字段数', '终裁处置',
]
REMARK = '备注'
FULL_ORDER = UNION_ORDER + [REMARK]
OUT_NAME = 'S2_表画像_全量292.csv'


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        return list(rd), list(rd.fieldnames)


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()


def md5_file(p):
    return md5_bytes(open(p, 'rb').read())


def load_slices():
    out = []
    for label, fn, term in SLICES:
        p = os.path.join(PROD, fn)
        rows, hdr = read_csv(p)
        out.append(dict(label=label, file=fn, path=p, rows=rows, hdr=hdr,
                        terminal=term, md5=md5_file(p)))
    return out


def union_columns(slices):
    cols = []
    for s in slices:
        for c in s['hdr']:
            if c not in cols:
                cols.append(c)
    return cols


def build(force_note_len=None):
    """返回 (slices, react_rows)。react_rows 保留来片出处与缺列，供断言用。"""
    slices = load_slices()
    actual_union = union_columns(slices)
    if sorted(actual_union) != sorted(UNION_ORDER):
        raise SystemExit(f'并集列与常量不符：{sorted(actual_union)} vs {sorted(UNION_ORDER)}')

    react = []
    for s in slices:
        missing = [c for c in UNION_ORDER if c not in s['hdr']]
        # 严格按派发单字面 `源片N无此列`（不改写、不加后缀，便于 QC 逐字比对）；
        # 缺列具体构成见 审计/S2_合流_审计说明.md §2 与自证件 A6
        note = f"源片{s['label'][-1]}无此列"
        for r in s['rows']:
            o = {c: (r[c] if c in s['hdr'] else '') for c in UNION_ORDER}
            o[REMARK] = note
            o['__src'] = s['label']
            o['__missing'] = missing
            react.append(o)
    return slices, react


def write_out(react, path):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FULL_ORDER, extrasaction='ignore',
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        for r in react:
            w.writerow({k: r[k] for k in FULL_ORDER})
    return md5_file(path)


if __name__ == '__main__':
    slices, react = build()
    path = os.path.join(PROD, OUT_NAME)
    m = write_out(react, path)
    print(f'[WRITE] {path}')
    print(f'[ROW]   {len(react)} 行 × {len(FULL_ORDER)} 列')
    print(f'[MD5]   {m}')
    for s in slices:
        miss = [c for c in UNION_ORDER if c not in s['hdr']]
        print(f"[SRC]   {s['label']}: {len(s['rows'])} 行 / {len(s['hdr'])} 列 / md5={s['md5']} / 缺={miss}")
    print('[COL]   ' + ','.join(FULL_ORDER))
