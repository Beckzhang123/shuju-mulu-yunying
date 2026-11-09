# -*- coding: utf-8 -*-
"""
MUL-159 R-U4 断言可失败性·本席独立注入（qc-auditor 自撰）
原则：
  1. 注入面与执行者 S2_合流_断言.py 的注入互斥——本席自造，不复用其代码；
  2. 双向自检：基线未篡改须保持绿（防「永远返红」的假断言）＋每条注入须真返红；
  3. 取数一律 git show <commit>，不读工作树。

退出码：0 = 全部符合预期；1 = 有断言恒真/恒假。
"""
import csv, io, sys, subprocess, collections, copy

REPO = '/home/knodo/catalog-workspace'
BATCH = '20261109_第2.3批_跨域挂载'
COMMIT = 'dfd0275'
if '--commit' in sys.argv:
    COMMIT = sys.argv[sys.argv.index('--commit') + 1]


def show(p):
    return subprocess.run(['git', 'show', f'{COMMIT}:{p}'], cwd=REPO,
                          capture_output=True, check=True).stdout.decode('utf-8-sig')


def rd(p):
    r = csv.reader(io.StringIO(show(p), newline=''))
    h = next(r)
    return h, [x for x in r]


MH, MRAW = rd(f'{BATCH}/产物/S2_表画像_全量292.csv')
SRC, HDR = {}, {}
for lab, fn in [('片1', '片1'), ('片2', '片2'), ('片3', '片3')]:
    h, rows = rd(f'{BATCH}/产物/S2_表画像_{fn}.csv')
    HDR[lab] = h
    for r in rows:
        d = dict(zip(h, r))
        SRC[(d['数据库名'], d['表英文名称'])] = (lab, d)
UNION = []
for lab in ['片1', '片2', '片3']:
    for c in HDR[lab]:
        if c not in UNION:
            UNION.append(c)
EXPECT = HDR['片1'] + ['字段数', '终裁处置', '备注']
MAP = list(csv.DictReader(io.StringIO(show(f'{BATCH}/审计/S2_合流_终裁映射.csv'), newline='')))


# ---- 判据函数（与 qc复算 同口径，独立复写） ----
def j_p1(hdr, rows):
    return hdr == EXPECT and len(hdr) == 21 and len(set(hdr)) == 21 and all(len(r) == 21 for r in rows)

def j_p2(hdr, rows):
    return len(rows) == 292

def j_p3(hdr, rows):
    ks = [(dict(zip(hdr, r))['数据库名'], dict(zip(hdr, r))['表英文名称']) for r in rows]
    return len(ks) == 292 and len(set(ks)) == 292

def j_p4(hdr, rows):
    cells = bad = 0
    for r in rows:
        d = dict(zip(hdr, r))
        lab, s = SRC[(d['数据库名'], d['表英文名称'])]
        for c in HDR[lab]:
            cells += 1
            if d[c] != s[c]:
                bad += 1
    return cells == 5156 and bad == 0

def j_p5(hdr, rows):
    for r in rows:
        d = dict(zip(hdr, r))
        lab, s = SRC[(d['数据库名'], d['表英文名称'])]
        for c in set(UNION) - set(HDR[lab]):
            if d[c] != '':
                return False
    return True

def j_p7(mapping):
    return collections.Counter(x['终裁值'] for x in mapping) == {'NORMAL': 121, 'T2': 143, 'EXCLUDE': 26, 'T1': 2}


cases = []
def run(tag, fn, args, note, expect_fail):
    ok = fn(*args)
    got_fail = not ok
    verdict = 'OK' if got_fail == expect_fail else 'BAD'
    cases.append((tag, note, 'FAIL(返红)' if got_fail else 'PASS(保持绿)',
                  '返红' if expect_fail else '保持绿', verdict))
    print(f'  {verdict:4} {tag:44} 判据={("返红" if got_fail else "保持绿"):5} 期望={("返红" if expect_fail else "保持绿")}')

print('=' * 78)
print(f'MUL-159 R-U4 独立注入  对象 commit={COMMIT}')
print('=' * 78)
print('\n[I0] 基线对照：未篡改须全绿（防恒真假断言）')
run('I0-P1 基线 列结构', j_p1, (MH, MRAW), '不篡改', False)
run('I0-P2 基线 行数', j_p2, (MH, MRAW), '不篡改', False)
run('I0-P3 基线 键唯一', j_p3, (MH, MRAW), '不篡改', False)
run('I0-P4 基线 判定值', j_p4, (MH, MRAW), '不篡改', False)
run('I0-P5 基线 缺列留空', j_p5, (MH, MRAW), '不篡改', False)
run('I0-P7 基线 终裁分布', j_p7, (MAP,), '不篡改', False)

print('\n[I1-I6] 注入：每条须真返红')
h1 = list(MH); h1[18], h1[19] = h1[19], h1[18]
run('I1-P1 表头互换「字段数/终裁处置」列序', j_p1, (h1, MRAW), '列序漂移', True)
run('I2-P2 删末行（292→291）', j_p2, (MH, MRAW[:-1]), '吞行', True)
r3 = copy.deepcopy(MRAW); r3[1] = list(r3[0])
run('I3-P3 复制首行造重复键', j_p3, (MH, r3), '重复键', True)
r4 = copy.deepcopy(MRAW); i4 = MH.index('处置类(R-A21)')
r4[0][i4] = 'T2' if r4[0][i4] != 'T2' else 'NORMAL'
run('I4-P4 翻转一格 处置类(R-A21)', j_p4, (MH, r4), '判定值改写', True)
r5 = copy.deepcopy(MRAW); i5 = MH.index('终裁处置')
for i, r in enumerate(r5):
    d = dict(zip(MH, r))
    if SRC[(d['数据库名'], d['表英文名称'])][0] == '片1':
        r5[i][i5] = 'NORMAL'; break
run('I5-P5 给片1缺列行编造终裁值', j_p5, (MH, r5), '缺列编造', True)
m6 = copy.deepcopy(MAP)
for x in m6:
    if x['终裁值'] == 'EXCLUDE':
        x['终裁值'] = 'NORMAL'; break
run('I6-P7 映射件抹掉 1 张 EXCLUDE', j_p7, (m6,), '分布篡改', True)

bad = [c for c in cases if c[4] == 'BAD']
print('\n' + '=' * 78)
print(f'合计 {len(cases)} 条（6 基线 + 6 注入）：符合预期 {len(cases)-len(bad)} / 异常 {len(bad)}')
for b in bad:
    print('  BAD:', b)
print('=' * 78)

with open(f'{REPO}/03_审计/复检_MUL-159_{COMMIT}_注入_20261109.csv', 'w',
          encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '注入/基线', '判据返回', '期望', '结论'])
    w.writerows(cases)
print(f'落盘：03_审计/复检_MUL-159_{COMMIT}_注入_20261109.csv')
sys.exit(1 if bad else 0)
