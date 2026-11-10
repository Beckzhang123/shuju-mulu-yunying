#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-285 / 第2.6批 QC R3 独立复算：族面与证据句真值核验
对象：commit d9c857e（S2 md5 5bd8f797… / S3 md5 e262694a…）
只读源输入件与产物，不复用执行席脚本。
"""
import csv, collections, hashlib, os, re, sys
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
SRC = os.path.join(TASK, '输入/需要挂载的表20261109_第2.6批.xlsx')
S2P = os.path.join(TASK, '产物/S2_表画像.csv')
S3P = os.path.join(TASK, '产物/S3_L4归属候选.csv')


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def main():
    wb = openpyxl.load_workbook(SRC, read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))[1:]
    F = collections.defaultdict(set)
    for r in rows:
        if r[2]:
            F[(r[6], r[0])].add(r[2].strip())
    P = {(p['数据库名'], p['表英文名称']): p for p in csv.DictReader(open(S2P, encoding='utf-8-sig'))}
    S3 = {(x['数据库名'], x['表英文名称']): x for x in csv.DictReader(open(S3P, encoding='utf-8-sig'))}
    res = []

    def chk(c, n, ok, exp, act):
        res.append([c, n, exp, 'PASS' if ok else 'FAIL', act])

    # R1 强断言（逐字全等/真子集）实算复现
    claims, bad = 0, []
    for k, p in P.items():
        a = p['仲裁依据']
        m1 = re.search(r'本表与主表 (\S+) 的字段集\*\*逐字全等\*\*（(\d+)/(\d+)', a)
        m2 = re.search(r'本表为 (\S+) 的\*\*真子集\*\*（(\d+)/(\d+)', a)
        if m1:
            claims += 1
            mdb, mt = m1.group(1).split('.', 1)
            if not (F[k] == F[(mdb, mt)] and (int(m1.group(2)), int(m1.group(3))) == (len(F[k]), len(F[(mdb, mt)]))):
                bad.append((k, '逐字全等'))
        elif m2:
            claims += 1
            mdb, mt = m2.group(1).split('.', 1)
            if not (F[k] < F[(mdb, mt)] and (int(m2.group(2)), int(m2.group(3))) == (len(F[k]), len(F[(mdb, mt)]))):
                bad.append((k, '真子集'))
    chk('R1', '快照强断言（逐字全等/真子集）逐条实算复现', not bad,
        '违例 0', f'{claims} 条强断言 / 违例 {len(bad)} {bad[:3]}')

    # R2 快照形态穷尽：skill R-A42 全形态 vs 脚本形态
    SKILL_PAT = re.compile(r'(_his|_history|_snap|_backup|_bk\d{6,8}|_\d{8})$', re.I)
    SCRIPT_PAT = re.compile(r'(_his$|_history$|_snap$|_backup$|_bk\d{6,8}$|_20\d{2}(_1)?$)')
    skill_hit = {k for k in P if SKILL_PAT.search(k[1])}
    script_hit = {k for k in P if SCRIPT_PAT.search(k[1])}
    unmarked = [k for k in skill_hit
                if '时点副本' not in P[k]['所属BI业务项'] and '时点副本' not in P[k]['判据层']
                and P[k]['终裁处置'] != 'EXCLUDE']
    chk('R2', 'skill R-A42 全形态命中表均已标「时点副本」或已 EXCLUDE', not unmarked,
        '未标 0', f'skill 形态命中 {len(skill_hit)} / 脚本形态命中 {len(script_hit)} / '
                  f'脚本漏掉的形态 {sorted(skill_hit - script_hit)} / 未标 {unmarked}')

    # R3 证据句字段名回源（主体键/业务属性/实测字段）
    n, bad3 = 0, []
    for k, p in P.items():
        src = {x.lower() for x in F[k]}
        for pat in (r'业务主体键：([^；（(]+)', r'承载业务属性：([^；（(]+)'):
            m = re.search(pat, p['仲裁依据'])
            if not m:
                continue
            for x in re.split(r'[/／、,]', m.group(1)):
                x = x.strip()
                if not x or '无额外' in x:
                    continue
                n += 1
                if x.lower() not in src:
                    bad3.append((k[0], k[1], x))
        m = re.search(r'实测字段：([^｜]+)', p['仲裁依据'])
        if m:
            for x in m.group(1).split('）')[0].replace('…', '').split('／'):
                x = x.strip()
                if not x:
                    continue
                n += 1
                if x.lower() not in src:
                    bad3.append((k[0], k[1], x))
    chk('R3', '依据所列字段名全部可回源', not bad3, '违例 0',
        f'核对 {n} 个字段名 / 不在源清单 {len(bad3)} {bad3[:3]}')

    # R4 业务字段 N+M 算术
    bad4 = []
    for k, p in P.items():
        m = re.search(r'业务字段共 (\d+) 个（已剔 (\d+) 个', p['仲裁依据'])
        if m and int(m.group(1)) + int(m.group(2)) != len(F[k]):
            bad4.append((k, m.group(1), m.group(2), len(F[k])))
    chk('R4', '「业务字段共 N（已剔 M）」N+M==源字段数', not bad4, '违例 0', f'违例 {len(bad4)} {bad4[:3]}')

    # R5 S3：T1/T2 挂靠面（不得新建 L3、须非空）
    BAN = ('新建 L3', '新建L3', '新建 L4', '新建L4', '无在册 L3 命中')
    bad5 = [(k, x['终裁处置']) for k, x in S3.items()
            if x['终裁处置'] in ('T1', 'T2')
            and (any(b in x['L3归属'] + '｜' + x['最终建议'] for b in BAN) or not x['L3归属'].strip())]
    chk('R5', 'S3：T1/T2 挂靠面无新建 L3 且非空', not bad5, '违例 0', f'违例 {len(bad5)} {bad5[:3]}')

    # R6 S3：挂靠面语义相关度（表中文名与 L3 名零字符重合的占比，登记不阻断）
    tt = [x for x in S3.values() if x['终裁处置'] in ('T1', 'T2')]
    zero = [x for x in tt if not (set(x['表中文名称']) & set(x['L3归属']))]
    chk('R6', 'S3 挂靠面语义相关度（登记项·非门）：零字符重合占比', True, '登记',
        f'{len(zero)}/{len(tt)} = {len(zero) / max(1, len(tt)) * 100:.0f}% 零字符重合')

    # R7 零信号挂靠面行清单
    zs = [(x['数据库名'], x['表英文名称'], x['L3归属']) for x in tt if '零信号' in x['L3来源']]
    chk('R7', '零信号挂靠面行数（登记项·待裁）', True, '登记', f'{len(zs)} 行 {zs[:3]}')

    chk('R8', 'S2 md5', True, '记值', md5(S2P))
    chk('R9', 'S3 md5', True, '记值', md5(S3P))

    out = os.path.join(ROOT, '03_审计/机械面复算_MUL-285_R3_族面.csv')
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
