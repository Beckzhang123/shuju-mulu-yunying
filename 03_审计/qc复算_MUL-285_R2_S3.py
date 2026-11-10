#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-285 / 第2.6批 S3 QC 独立复算（qc-auditor R2）
对象：commit d72e067 的 产物/S3_L4归属候选.csv（md5 bd6c7dcc57ff4ca7ecf00597fca2ad59）
只读 S2/S3 产物与源输入件，独立重算，不复用 S3 执行脚本。
"""
import csv, collections, hashlib, os, re, sys

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
S2P = os.path.join(TASK, '产物/S2_表画像.csv')
S3P = os.path.join(TASK, '产物/S3_L4归属候选.csv')
SP3_OK = {'新建候选', '新建L3候选', '新建L4候选', '在册L4',
          'EXCLUDE出流程（不建 L4）', '转S5终裁中'}


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def main():
    s2 = {(r['数据库名'], r['表英文名称']): r for r in csv.DictReader(open(S2P, encoding='utf-8-sig'))}
    s3 = list(csv.DictReader(open(S3P, encoding='utf-8-sig')))
    res = []

    def chk(c, n, ok, exp, act):
        res.append([c, n, exp, 'PASS' if ok else 'FAIL', act])

    k3 = {(x['数据库名'], x['表英文名称']) for x in s3}
    chk('S1', 'S3 行数与键集==S2', len(s3) == 434 and k3 == set(s2), '434 / 键集相等',
        f'{len(s3)} / 键集相等={k3 == set(s2)}')

    bad = [(x['数据库名'], x['表英文名称'], x['终裁处置'], s2[(x['数据库名'], x['表英文名称'])]['终裁处置'])
           for x in s3 if x['终裁处置'] != s2[(x['数据库名'], x['表英文名称'])]['终裁处置']]
    chk('S2', 'S3 终裁列==S2 终裁列（逐行）', not bad, '违例 0', f'违例 {len(bad)} {bad[:2]}')

    bad = [x['表英文名称'] for x in s3 if x['SP3状态'] not in SP3_OK]
    chk('S3', 'SP3 状态 ∈ 白名单（禁「转S5待定」）', not bad, '违例 0', f'违例 {len(bad)}')

    bad = [x['表英文名称'] for x in s3
           if (x['终裁处置'] == 'EXCLUDE') != (x['SP3状态'] == 'EXCLUDE出流程（不建 L4）')]
    chk('S4', 'EXCLUDE ⇔ SP3=EXCLUDE出流程（双向）', not bad, '违例 0', f'违例 {len(bad)}')

    # S5：R-A21 挂靠口径 —— T1/T2 不得立 L3/L4
    tt = [x for x in s3 if x['终裁处置'] in ('T1', 'T2')]
    newl3 = [x for x in tt if '新建 L3' in x['L3归属']]
    chk('S5', 'T1/T2 不得挂「转 S4 新建 L3 候选」（R-A21/R-A40 挂靠口径）',
        not newl3, 'T1/T2 建议新建 L3 的行数=0',
        f'T1/T2 共 {len(tt)} 行，其中 {len(newl3)} 行 L3归属=转 S4 新建 L3 候选'
        f'（T2 {sum(1 for x in newl3 if x["终裁处置"]=="T2")} / T1 {sum(1 for x in newl3 if x["终裁处置"]=="T1")}）')

    # S6：T2 落「在册L4」＝挂靠既有 L4，合规；但须核其通道名为「挂靠」而非「新建」
    t2l4 = [x for x in s3 if x['终裁处置'] == 'T2' and x['SP3状态'] == '在册L4']
    bad6 = [x for x in t2l4 if '挂靠' not in x['匹配通道']]
    chk('S6', 'T2 落「在册L4」时通道须为挂靠（非新建）', not bad6, '违例 0',
        f'T2+在册L4 共 {len(t2l4)} 行，通道非挂靠 {len(bad6)} 行；合规依据：T2 挂靠既有 L4 属 R-A21 允许面')

    # S7：EXCLUDE 行不得留 L4 候选
    res_ex = [x for x in s3 if x['SP3状态'] == 'EXCLUDE出流程（不建 L4）'
              and (x['L4候选Top1'].strip() not in ('', '—')
                   or x['候选Top3（含分值）'].strip() not in ('', '无候选', '—'))]
    chk('S7', 'EXCLUDE 行 L4 候选面已清空', not res_ex, '违例 0', f'违例 {len(res_ex)}')

    # S8：分片
    sh = collections.Counter(x['分片'] for x in s3)
    chk('S8', '分片行数 107/98/131/98 且 Σ=434',
        dict(sh) == {'片1': 107, '片2': 98, '片3': 131, '片4': 98},
        "{'片1':107,'片2':98,'片3':131,'片4':98}", str(dict(sh)))

    # S9：L3 归属非空
    bad = [x['表英文名称'] for x in s3 if not x['L3归属'].strip()]
    chk('S9', 'L3 归属零空值', not bad, '空 0', f'空 {len(bad)}')

    # S10：md5
    chk('S10', 'S3 产物 md5（供复跑比对）', True, '记值', md5(S3P))
    chk('S11', 'S2 产物 md5（对本轮 S2 的一致性）', True, '记值', md5(S2P))

    out = os.path.join(ROOT, '03_审计/机械面复算_MUL-285_R2_S3.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '断言', '期望', '结论', '实测'])
        w.writerows(res)
    for r in res:
        print(f'  {r[3]} {r[0]:4s} {r[1]} — {r[4]}')
    fails = [r for r in res if r[3] == 'FAIL']
    print(f'\n[out] {out}\nFAIL {len(fails)} / {len(res)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
