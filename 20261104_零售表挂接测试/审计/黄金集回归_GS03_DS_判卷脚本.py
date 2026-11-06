# -*- coding: utf-8 -*-
"""黄金集回归 通用逐格判卷（零模型调用）
用法: python3 判卷脚本.py <黄金指纹> <黄金文件> <回归文件> <期望行数> [身份列,逗号分隔]
黄金指纹 = commit:path，脚本用 git cat-file 取基线 blob（不读工作树，防竞态）；
回归文件 = 本次现跑产物。
判定: 列序一致 + 行数对账 + 身份列逐行对位 + 逐格 diff==0 → PASS。
"""
import hashlib
import subprocess
import sys

import pandas as pd

ROOT = '/home/knodo/catalog-workspace'


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()


def load(path_or_blob):
    if ':' in path_or_blob and not path_or_blob.startswith('/'):
        commit, path = path_or_blob.split(':', 1)
        raw = subprocess.run(['git', '-C', ROOT, 'cat-file', '-p', f'{commit}:{path}'],
                             capture_output=True, check=True).stdout
    else:
        raw = open(path_or_blob, 'rb').read()
    return pd.read_csv(__import__('io').BytesIO(raw), dtype=str,
                       keep_default_na=False, encoding='utf-8-sig'), md5_bytes(raw)


def main():
    gold_ref, reg_path, expect_rows = sys.argv[1], sys.argv[2], int(sys.argv[3])
    keys = sys.argv[4].split(',') if len(sys.argv) > 4 else []

    g, gmd5 = load(gold_ref)
    n, nmd5 = load(reg_path)
    print(f'黄金 {gold_ref}\n  md5={gmd5} rows={len(g)} cols={len(g.columns)}')
    print(f'回归 {reg_path}\n  md5={nmd5} rows={len(n)} cols={len(n.columns)}')
    assert list(g.columns) == list(n.columns), '列序/列名不一致'
    assert len(g) == len(n) == expect_rows, f'行数对账失败 {len(g)}/{len(n)}/{expect_rows}'
    for c in keys:
        assert (g[c] == n[c]).all(), f'身份列 {c} 行序错位'

    cells = diff = 0
    bycol = {}
    rows_bad = set()
    for i in range(len(g)):
        for c in g.columns:
            cells += 1
            if g.iat[i, g.columns.get_loc(c)] != n.iat[i, n.columns.get_loc(c)]:
                diff += 1
                rows_bad.add(i)
                bycol[c] = bycol.get(c, 0) + 1
    print(f'\n逐格: 总格数={cells} 差异格数={diff} 差异率={diff / cells:.4%}')
    print(f'行级: 差异行={len(rows_bad)}/{len(g)}')
    if bycol:
        print('差异列分布: ' + ', '.join(f'{k}={v}' for k, v in sorted(bycol.items())))
        for i in sorted(rows_bad)[:30]:
            for c in g.columns:
                gv, nv = g.iat[i, g.columns.get_loc(c)], n.iat[i, n.columns.get_loc(c)]
                if gv != nv:
                    print(f'  row{i + 1} 列[{c}] 黄金={gv!r} 回归={nv!r}')
    print(f'\nmd5 三方: 回归={nmd5} 黄金={gmd5} 一致={nmd5 == gmd5}')
    print('判定: ' + ('PASS' if diff == 0 else 'FAIL'))
    sys.exit(0 if diff == 0 else 3)


if __name__ == '__main__':
    main()
