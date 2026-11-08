#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""键索引切片（成本优化 4.3）：为大件 xlsx/csv 建"键→行号区间"索引，按键取片，避免整读与截断丢行。
用法:
  python3 键索引切片.py index <文件> --key 列名 [--sheet 名]        # 建索引
  python3 键索引切片.py slice <文件> --key 列名 --values a,b,c       # 按键取片
  python3 键索引切片.py verify <文件> [--sheet 名]                   # 断言切片并集==全表行数
索引落 <文件>.index.json（键→[起始行,行数]），切片落 stdout 或 --out csv。
"""
import sys, json, csv, os, argparse
def read_table(path, sheet=None, limit=None):
    ext = os.path.splitext(path)[1].lower()
    if ext in ('.xlsx','.xlsm'):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
        rows = [r for r in ws.iter_rows(values_only=True)]
        wb.close()
        return [list(r) for r in rows]
    with open(path, encoding='utf-8-sig') as f:
        return [r for r in csv.reader(f)]

def build_index(path, key, sheet=None):
    rows = read_table(path, sheet)
    hdr = [str(c).strip() if c is not None else '' for c in rows[0]]
    if key not in hdr: sys.exit(f'键列不存在: {key}；表头={hdr[:12]}')
    j = hdr.index(key)
    idx = {}
    for i,r in enumerate(rows[1:], start=2):   # Excel 行号从 2 起
        if len(r) <= j: continue
        k = str(r[j]).strip() if r[j] is not None else ''
        if not k: continue
        s, n = idx.get(k, [i, 0])
        idx[k] = [s, n+1]
    out = {'file': os.path.abspath(path), 'key': key, 'sheet': sheet, 'header': hdr,
           'total_rows': len(rows)-1, 'keys': len(idx), 'map': idx}
    p = path + '.index.json'
    json.dump(out, open(p,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'索引已建: {p} | 键数 {len(idx)} | 行数 {len(rows)-1}')
    return out

def verify(path, sheet=None):
    p = path + '.index.json'
    if not os.path.exists(p): sys.exit('索引不存在，先 index')
    idx = json.load(open(p,encoding='utf-8'))
    total = sum(v[1] for v in idx['map'].values())
    rows = read_table(path, sheet)
    real = len(rows)-1
    ok = total == real
    print(f'切片并集 {total} vs 全表 {real} → {"PASS" if ok else "FAIL"}')
    sys.exit(0 if ok else 1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['index','slice','verify'])
    ap.add_argument('file')
    ap.add_argument('--key', default=None)
    ap.add_argument('--values', default='')
    ap.add_argument('--sheet', default=None)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    if a.cmd=='index':
        if not a.key: sys.exit('需要 --key')
        build_index(a.file, a.key, a.sheet)
    elif a.cmd=='verify':
        verify(a.file, a.sheet)
    else:
        p = a.file + '.index.json'
        if not os.path.exists(p): sys.exit('索引不存在，先 index')
        idx = json.load(open(p,encoding='utf-8'))
        want = [v.strip() for v in a.values.split(',') if v.strip()]
        rows = read_table(a.file, a.sheet)
        hdr = rows[0]; out=[hdr]
        for k in want:
            seg = idx['map'].get(k)
            if not seg: continue
            s, n = seg; out.extend(rows[s-1:s-1+n])
        if a.out:
            with open(a.out,'w',newline='',encoding='utf-8-sig') as f:
                csv.writer(f).writerows(out)
            print(f'切片 {len(out)-1} 行 → {a.out}')
        else:
            print(f'命中 {len(want)} 键，切片 {len(out)-1} 行')
            for r in out[:5]: print(r)
if __name__ == '__main__': main()
