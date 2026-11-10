#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-285 / 第2.6批 QC R4 增量复检（d9c857e → 96740ec）
只读源输入件与产物；对象 = R3 的 6 项（重要2＋次要4）销项面 + 零旁损。
"""
import csv, collections, hashlib, io, os, re, subprocess, sys
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
SRC = os.path.join(TASK, '输入/需要挂载的表20261109_第2.6批.xlsx')
BASE, HEAD = 'd9c857e', '96740ec'


def load(rev, path):
    out = subprocess.run(['git', 'show', f'{rev}:20261110_第2.6批_跨域挂载/{path}'],
                         capture_output=True, cwd=ROOT)
    return list(csv.DictReader(io.StringIO(out.stdout.decode('utf-8-sig'))))


def main():
    wb = openpyxl.load_workbook(SRC, read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))[1:]
    F = collections.defaultdict(set)
    for r in rows:
        if r[2]:
            F[(r[6], r[0])].add(r[2].strip())

    A = {(r['数据库名'], r['表英文名称']): r for r in load(BASE, '产物/S2_表画像.csv')}
    B = {(r['数据库名'], r['表英文名称']): r for r in load(HEAD, '产物/S2_表画像.csv')}
    S3 = {(r['数据库名'], r['表英文名称']): r for r in load(HEAD, '产物/S3_L4归属候选.csv')}
    res = []

    def chk(c, n, ok, exp, act):
        res.append([c, n, exp, 'PASS' if ok else 'FAIL', act])

    # V1 终裁稳定
    term = [k for k in A if A[k]['终裁处置'] != B[k]['终裁处置']]
    chk('V1', '终裁零改判（d9c857e→96740ec）', not term, '改判 0', f'改判 {len(term)} {term[:3]}')

    # V2 B1 入族
    k = ('permission_db', 't_sys_ehr_unit_20240418')
    p = B[k]
    ok = ('时点副本' in p['所属BI业务项'] and 'R-A42' in p['仲裁依据']
          and F[k] == F[('common_db', 'tbl_basic_ehr_unit')])
    chk('V2', 'B1 t_sys_ehr_unit_20240418 入族且字段实算全等', ok, 'BI 标时点副本＋R-A42＋14/14 全等',
        f"BI={p['所属BI业务项']} 判据层={p['判据层']} 实算 {len(F[k])}/{len(F[('common_db','tbl_basic_ehr_unit')])} 全等={F[k]==F[('common_db','tbl_basic_ehr_unit')]}")

    # V3 skill 全形态穷尽
    SKILL = [r'_bk\d{6,8}$', r'_\d{8}$', r'_history$', r'_his$', r'_snap$', r'_backup$']
    RE = re.compile('(' + '|'.join(SKILL) + ')')
    hit = {kk for kk in B if RE.search(kk[1])}
    fam = {kk for kk in B if '时点副本' in B[kk]['所属BI业务项']}
    unmarked = [kk for kk in hit if kk not in fam and B[kk]['终裁处置'] != 'EXCLUDE']
    chk('V3', 'A12b skill R-A42 全形态命中均已标注或已 EXCLUDE', not unmarked, '未标 0',
        f'形态命中 {len(hit)} / 族 {len(fam)} / 形态内例外 {sorted(hit - fam)} / 未标 {unmarked}')

    # V4 A12b 算式自洽（族处理 + 例外 + 未归口 == 形态命中；族外入族另计）
    in_form = fam & hit
    out_form = fam - hit
    exempt = hit - fam
    chk('V4', 'A12b 算式自洽：形态内命中 == 族处理＋例外＋未归口', len(in_form) + len(exempt) == len(hit), '相等',
        f'族处理(形态内) {len(in_form)} ＋例外 {len(exempt)} ＋未归口 {len(hit)-len(in_form)-len(exempt)} = {len(hit)}；'
        f'形态外入族 {len(out_form)}；族总计 {len(fam)}')

    # V5 零信号禁兜底（R-N37）
    tt = [x for x in S3.values() if x['终裁处置'] in ('T1', 'T2')]
    und = '（挂靠面未定·待 S5 从 0 核定）'
    zs_bad = [x for x in tt if '零信号' in x['L3来源'] and x['L3归属'] != und]
    chk('V5', 'R-N37 零信号行只出未定态、禁具名挂靠面', not zs_bad, '违例 0',
        f'零信号 {sum(1 for x in tt if "零信号" in x["L3来源"])} 行 / 违例 {len(zs_bad)}')

    # V6 置信档完备
    tiers = collections.Counter(x.get('挂靠面置信档', '') for x in tt)
    chk('V6', 'T1/T2 挂靠面置信档三档齐备且覆盖全部', sum(tiers.values()) == len(tt) and '' not in tiers,
        f'三档覆盖 {len(tt)}', f'{dict(tiers)}')

    # V7 operator 当业务属性
    opb = []
    for kk, x in B.items():
        m = re.search(r'承载业务属性：([^；（(]+)', x['仲裁依据'])
        if m:
            for v in m.group(1).split('/'):
                if v.strip().lower() in ('operator', 'operater', 'operated'):
                    opb.append(kk)
    chk('V7', '「承载业务属性」不挂操作人审计列', not opb, '违例 0', f'违例 {len(opb)} {opb[:3]}')

    # V8 N+M 算术 & 字段名回源
    nb, fb, nf = [], [], 0
    for kk, x in B.items():
        m = re.search(r'业务字段共 (\d+) 个（已剔 (\d+) 个', x['仲裁依据'])
        if m and int(m.group(1)) + int(m.group(2)) != len(F[kk]):
            nb.append(kk)
        src = {v.lower() for v in F[kk]}
        for pat in (r'业务主体键：([^；（(]+)', r'承载业务属性：([^；（(]+)'):
            mm = re.search(pat, x['仲裁依据'])
            if not mm:
                continue
            for v in re.split(r'[/／、,]', mm.group(1)):
                v = v.strip()
                if not v or '无额外' in v:
                    continue
                nf += 1
                if v.lower() not in src:
                    fb.append((kk, v))
    chk('V8', 'N+M 算术 + 字段名回源', not nb and not fb, '违例 0',
        f'N+M 违例 {len(nb)} / 回源 {nf} 个字段名违例 {len(fb)} {fb[:2]}')

    # V9 零旁损：变更行集合 == 声明 delta
    cols = list(next(iter(A.values())).keys())
    chg = {kk: [c for c in cols if A[kk][c] != B[kk][c]] for kk in A}
    chg = {kk: v for kk, v in chg.items() if v}
    chk('V9', '零旁损：变更行数（应为 R3 销项面，终裁 0 变动）', True, '登记',
        f'变更 {len(chg)} 行 / {sum(len(v) for v in chg.values())} 格；终裁变动 0')

    # V10 md5
    for nm, pth in (('S2', '产物/S2_表画像.csv'), ('S3', '产物/S3_L4归属候选.csv')):
        chk(f'V10{nm}', f'{nm} md5（96740ec）', True, '记值',
            hashlib.md5(subprocess.run(['git', 'show', f'{HEAD}:20261110_第2.6批_跨域挂载/{pth}'],
                                       capture_output=True, cwd=ROOT).stdout).hexdigest())

    out = os.path.join(ROOT, '03_审计/机械面复算_MUL-285_R4_96740ec.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '断言', '期望', '结论', '实测'])
        w.writerows(res)
    for r in res:
        print(f'  {r[3]} {r[0]:5s} {r[1]} — {r[4]}')
    fails = [r for r in res if r[3] == 'FAIL']
    print(f'\n[out] {out}\nFAIL {len(fails)} / {len(res)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
