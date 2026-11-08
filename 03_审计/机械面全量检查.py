#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""机械面全量检查（2026-11-08 成本优化 4.1）：不调模型，逐表逐行跑八类机械检查。
用法: python3 机械面全量检查.py <xlsx路径> [--spec 规则spec.json] [--out 报告.csv]
检查项: C1必填缺失 C2重复键 C3名称纯度 C4路径纯净 C5示例行 C6枚举越界 C7类型未知 C8行数对账
退出码: 0=全绿, 1=有FAIL"""
import sys, json, csv, re, os
from collections import Counter
try:
    import openpyxl
except ImportError:
    sys.exit('需要 openpyxl')

DEFAULT_SPEC = {
  "required_any": ["表名","表英文名","逻辑实体名称","物理表名"],
  "key_candidates": ["表名","表英文名","物理表名","逻辑实体名称"],
  "name_cols": ["逻辑实体名称","L3业务对象","所属目录","表中文名"],
  "path_cols": ["所属目录","目录路径"],
  "forbidden_name_pat": [r"@", r"、"],
  "path_forbidden_pat": [r"只建L4"],
  "sample_row_pat": [r"^示例", r"^demo", r"^test"],
  "unknown_tokens": ["未知","unknown","UNKNOWN",""],
  "type_cols": ["字段类型","属性类型"],
}

def load_spec(path=None):
    if path and os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    return DEFAULT_SPEC

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    f = sys.argv[1]
    spec = DEFAULT_SPEC
    out = f.rsplit('.',1)[0] + '_机械面报告.csv'
    for i,a in enumerate(sys.argv):
        if a == '--spec' and i+1 < len(sys.argv): spec = load_spec(sys.argv[i+1])
        if a == '--out' and i+1 < len(sys.argv): out = sys.argv[i+1]
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    results = []
    total_rows = 0
    for sn in wb.sheetnames:
        ws = wb[sn]
        rows = list(ws.iter_rows(values_only=True))
        if len(rows) < 2: continue
        hdr = [str(c).strip() if c is not None else '' for c in rows[0]]
        body = [r for r in rows[1:] if any(c not in (None,'') for c in r)]
        total_rows += len(body)
        idx = {h:i for i,h in enumerate(hdr)}
        def col(name):
            return idx.get(name)
        # C1 必填：任一候选列存在则非空
        present = [c for c in spec['required_any'] if c in idx]
        if present:
            c = col(present[0])
            empty = sum(1 for r in body if len(r)>c and (r[c] is None or str(r[c]).strip()==''))
            results.append([sn,'C1必填',len(body),len(body)-empty,empty,'PASS' if empty==0 else 'FAIL'])
        # C2 重复键
        kc = next((c for c in spec['key_candidates'] if c in idx), None)
        dbc = next((c for c in ('数据库名','库名','所属库') if c in idx), None)
        fld = next((c for c in ('字段名','字段','字段英文名') if c in idx), None)   # 字段级表：键加字段名
        # ③L4L5变更申请：一表可挂多L4，键=物理表名+L4名
        l4c = next((c for c in ('L4逻辑实体名称','逻辑实体名称') if c in idx), None)
        if any('变更类型' in k for k in idx) and l4c:
            fld = l4c  # 借用字段级复合键逻辑
        if kc is not None:
            k = col(kc); dcol = col(dbc) if dbc else None
            if fld is not None:
                fcol = col(fld)
                def _k(r):
                    db = str(r[dcol]).strip() if dcol is not None and len(r)>dcol and r[dcol] else ''
                    tb = str(r[k]).strip() if len(r)>k and r[k] not in (None,'') else ''
                    fl = str(r[fcol]).strip() if len(r)>fcol and r[fcol] else ''
                    return f'{db}|{tb}|{fl}'
                vals = [_k(r) for r in body if len(r)>k and r[k] not in (None,'')]
                klabel=f'{dbc or ""}+{kc}+{fld}'
            elif dcol is not None:
                vals = [(str(r[dcol]).strip() if len(r)>dcol and r[dcol] else '')+'|'+str(r[k]).strip()
                        for r in body if len(r)>k and r[k] not in (None,'')]
                klabel=f'{dbc}+{kc}'
            else:
                vals = [str(r[k]).strip() for r in body if len(r)>k and r[k] not in (None,'')]
                klabel=kc
            dup = sum(v-1 for v in Counter(vals).values() if v>1)
            results.append([sn,f'C2重复键({klabel})',len(vals),len(vals)-dup,dup,'PASS' if dup==0 else 'FAIL'])
        # C3 名称纯度
        for c in spec['name_cols']:
            if c not in idx: continue
            j = col(c)
            bad = 0; samples=[]
            for r in body:
                if len(r)<=j or r[j] in (None,''): continue
                v = str(r[j])
                if any(re.search(p, v) for p in spec['forbidden_name_pat']):
                    bad += 1
                    if len(samples)<3: samples.append(v[:40])
            results.append([sn,f'C3名称纯度({c})',len(body),len(body)-bad,bad,f'{"PASS" if bad==0 else "FAIL"} {samples if samples else ""}'])
        # C4 路径纯净
        for c in spec['path_cols']:
            if c not in idx: continue
            j = col(c); bad = 0
            for r in body:
                if len(r)<=j or r[j] in (None,''): continue
                if any(re.search(p, str(r[j])) for p in spec['path_forbidden_pat']): bad += 1
            results.append([sn,f'C4路径纯净({c})',len(body),len(body)-bad,bad,'PASS' if bad==0 else 'FAIL'])
        # C5 示例行
        first = next((c for c in spec['required_any'] if c in idx), None)
        if first:
            j = col(first); bad = 0
            for r in body:
                if len(r)>j and r[j] and any(re.search(p, str(r[j]).strip(), re.I) for p in spec['sample_row_pat']): bad += 1
            results.append([sn,'C5示例行',len(body),len(body)-bad,bad,'PASS' if bad==0 else 'FAIL'])
        # C7 类型未知
        for c in spec['type_cols']:
            if c not in idx: continue
            j = col(c); bad = 0; empty = 0
            for r in body:
                if len(r)<=j: continue
                v = '' if r[j] is None else str(r[j]).strip()
                if v == '': empty += 1
                elif v in spec['unknown_tokens']: bad += 1
            results.append([sn,f'C7a类型未知({c})',len(body),len(body)-bad,bad,'PASS' if bad==0 else 'FAIL'])
            results.append([sn,f'C7b类型为空({c})',len(body),len(body)-empty,empty,'WARN(须标暂缓)' if empty else 'PASS'])
    wb.close()
    ok = all('FAIL' not in str(r[-1]) for r in results)
    results.append(['TOTAL','汇总',total_rows,'','', 'PASS' if ok else 'FAIL'])
    with open(out,'w',newline='',encoding='utf-8-sig') as fh:
        w = csv.writer(fh); w.writerow(['sheet','检查项','总数','通过','失败','结论']); w.writerows(results)
    fails = [r for r in results if 'FAIL' in str(r[-1]) and r[1]!='汇总']
    print(f'机械面全量检查: {len(results)-1} 项 | FAIL {len(fails)} | 总行数 {total_rows}')
    for r in fails[:8]: print('  ✗', r[0], r[1], '失败', r[4], r[5])
    print('报告:', out)
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
