# -*- coding: utf-8 -*-
"""GS-20 判卷：回归产物 vs 黄金@d9288bc 逐格 diff（零模型调用）。
三方 md5：回归产物 / git blob(d9288bc 旧路径) / 工作树存档（新路径）。
"""
import hashlib, subprocess, sys, zipfile
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
REG = f'{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS20_工作区/黄金集回归_GS20_环节8_挂接方案_零售.xlsx'
BASE = f'{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS20_工作区/黄金集回归_GS20_黄金基线_d9288bc.xlsx'
# 黄金基线由 git blob 现场导出（d9288bc 旧路径 02_产物/），保证可独立复跑
with open(BASE, 'wb') as fh:
    fh.write(subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false', 'show',
                             'd9288bc:02_产物/环节8_挂接方案_零售.xlsx'], capture_output=True, check=True).stdout)
WORK = f'{ROOT}/20261104_零售表挂接测试/产物/环节8_挂接方案_零售.xlsx'

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def cells(p):
    wb = openpyxl.load_workbook(p)
    out = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    out[(ws.title, c.coordinate)] = c.value
    return out

a, b = cells(REG), cells(BASE)
keys = sorted(set(a) | set(b), key=lambda k: (k[0], int(''.join(ch for ch in k[1] if ch.isdigit())), k[1]))
diffs = [(k, repr(b.get(k)), repr(a.get(k))) for k in keys if a.get(k) != b.get(k)]
print(f'回归非空格={len(a)} 黄金非空格={len(b)} 并集={len(keys)}')
print(f'DIFF_CELLS={len(diffs)}')
for k, g, r in diffs:
    print(f'DIFF|sheet={k[0]}|cell={k[1]}|golden={g}|reg={r}')
print('MD5 回归 =', md5(REG))
print('MD5 gitblob(d9288bc) =', md5(BASE))
print('MD5 工作树存档 =', md5(WORK))
print('MD5 三方一致 =', md5(REG) == md5(BASE) == md5(WORK))
# zip member level differences (for md5 mismatch attribution)
def zinfo(p):
    z = zipfile.ZipFile(p); return {i.filename: z.read(i.filename) for i in z.infolist()}
za, zb = zinfo(REG), zinfo(BASE)
zdiff = [n for n in sorted(set(za)|set(zb)) if za.get(n) != zb.get(n)]
print('ZIP成员差异=', zdiff)
sys.exit(0 if not diffs else 1)
