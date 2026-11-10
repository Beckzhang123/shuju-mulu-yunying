# -*- coding: utf-8 -*-
"""幂等实测：连续跑两次生成脚本，比对 CSV md5 与 xlsx 单元格级哈希。
口径：CSV 逐字节同；xlsx 单元格内容同（包级 md5 随 openpyxl 打包时间戳浮动，与 2.2 批同判据）。"""
import subprocess, hashlib, sys, openpyxl, glob
B = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/'
CSVS = ['产物/S4_L3判定_第2.3批.csv', '产物/S4_转S5终裁清单_第2.3批.csv',
        '产物/S5_SP3终裁结果_第2.3批.csv', '产物/暂缓清单_S8_第2.3批.csv']
def csvh():
    return {f: hashlib.md5(open(B+f,'rb').read()).hexdigest() for f in CSVS}
def xlh():
    out = {}
    for f in sorted(glob.glob(B+'产物/*第2.3批*xlsx')):
        wb = openpyxl.load_workbook(f)
        cells = [(ws.title, tuple('' if c is None else str(c) for c in row))
                 for ws in wb.worksheets for row in ws.iter_rows(values_only=True)]
        out[f.split('/')[-1]] = hashlib.sha256(repr(cells).encode()).hexdigest()
    return out
def run(): subprocess.run([sys.executable, B+'审计/S4S5S8_执行脚本.py'], capture_output=True, check=True)
run(); a1, x1 = csvh(), xlh()
run(); a2, x2 = csvh(), xlh()
ok = True
for f in CSVS:
    s = a1[f] == a2[f]; ok &= s
    print(('PASS' if s else 'FAIL'), '| CSV 逐字节 |', f, a1[f][:12])
for k in x1:
    s = x1[k] == x2[k]; ok &= s
    print(('PASS' if s else 'FAIL'), '| xlsx 单元格级 |', k, x1[k][:12])
print('IDEMPOTENT' if ok else 'NOT IDEMPOTENT')
sys.exit(0 if ok else 1)
