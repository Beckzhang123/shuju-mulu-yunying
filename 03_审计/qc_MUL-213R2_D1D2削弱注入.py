#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-213 第5轮 验收注入（qc D1／D2 销项复核）

D1：对 A20 判据体做 4 类削弱，要求逐一转红（附原始行）
  ① 删 `elif not flips` 分支 ＋ A9 条件恒真注入
  ①b 删 `elif not flips` 分支（不加注入）—— 新增坏样本①应独立拦下
  ② 删 `if mutless` 分支
  ③ 删 `covered != set(expect)` 分支
  ④ 把固定坏样本之一改绿（样本①的 audit 改成可拦下形态）
D2：对 --verify-only 取证通道做 3 类篡改，要求逐一 exit=1
  a 篡改自证件 A1「实测」列
  b 删自证件末行
  c 改 A22「注入反例自测」列
  对照：交付件未动 → exit=0、漂移 0

用法：python3 qc_MUL-213R2_D1D2削弱注入.py <clean_snapshot> <workdir>
"""
import csv, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

S3 = '20261109_第2.2批_跨域挂载/审计/S3_执行脚本.py'
CERT = '20261109_第2.2批_跨域挂载/审计/S3_自证件_快速版.csv'

CLEAN, WORK = sys.argv[1], sys.argv[2]
os.makedirs(WORK, exist_ok=True)


def clone(name):
    d = os.path.join(WORK, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    subprocess.run(['cp', '-a', CLEAN, d], check=True)      # 真拷贝
    return d


def patch(d, old, new, tag):
    p = os.path.join(d, S3)
    s = open(p, encoding='utf-8').read()
    assert old in s, 'PATCH-ANCHOR-MISSING:' + tag
    open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))


def edit_cert(d, fn):
    p = os.path.join(d, CERT)
    rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
    hdr = list(rows[0].keys())
    rows = fn(rows)
    os.unlink(p)
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        w.writerows(rows)


def run(d):
    r = subprocess.run([sys.executable, os.path.join(d, S3), '--verify-only'], cwd=d,
                       capture_output=True, text=True, timeout=600)
    out = (r.stdout + r.stderr).splitlines()
    return r.returncode, out


# ---------- D1 削弱 ----------
def w1_const_inject(d):
    """删 `elif not flips` ＋ A9 恒真注入"""
    patch(d, """            elif not flips:
                bad.append('%s(无突变可翻红)' % no)""", """            # [削弱] elif not flips 分支已删""", 'w1-del-notflips')
    p = os.path.join(d, S3)
    s = open(p, encoding='utf-8').read()
    s = s.replace("""    def ev_a9(V):
        concrete""", """    def ev_a9(V):
        return (True, '（削弱：A9 条件恒真，说明文字保留）')
        concrete""", 1)
    open(p, 'w', encoding='utf-8').write(s)


def w1b_del_only(d):
    patch(d, """            elif not flips:
                bad.append('%s(无突变可翻红)' % no)""", """            # [削弱] 仅删 elif not flips（不加注入）""", 'w1b')


def w2_del_mutless(d):
    patch(d, """        if mutless:
            bad.append('无已注册突变：' + '/'.join(sorted(mutless)))""",
          """        # [削弱] if mutless 分支已删""", 'w2')


def w3_del_cover(d):
    patch(d, """        if covered != set(expect):
            bad.append('覆盖集不符(缺 %s／多 %s)' % (sorted(set(expect) - covered),
                                                sorted(covered - set(expect))))""",
          """        # [削弱] 覆盖集分支已删""", 'w3')


def w4_green_fixture(d):
    patch(d, """        dict(name='①断言恒真且无翻转', audit=[('X1', True, [], None)], expect=['X1'], mutless=[]),""",
          """        dict(name='①断言恒真且无翻转', audit=[('X1', True, ['m'], None)], expect=['X1'], mutless=[]),  # [削弱] 改绿""",
          'w4')


# ---------- D2 篡改 ----------
def i_a_tamper(d):
    edit_cert(d, lambda rows: [dict(r, 实测='篡改值') if r['编号'] == 'A1' else r for r in rows])


def i_b_drop_last(d):
    edit_cert(d, lambda rows: rows[:-1])


def i_c_tamper_inject_col(d):
    edit_cert(d, lambda rows: [dict(r, 注入反例自测='随便写的说明，未实测') if r['编号'] == 'A22' else r
                               for r in rows])


SCEN = [
    ('D1①删 not flips ＋ A9 恒真注入', w1_const_inject, '期望 A20 红'),
    ('D1①b 仅删 not flips', w1b_del_only, '期望 A20 红（坏样本①拦下）'),
    ('D1②删 mutless 分支', w2_del_mutless, '期望 A20 红（坏样本②拦下）'),
    ('D1③删覆盖集分支', w3_del_cover, '期望 A20 红（坏样本③拦下）'),
    ('D1④固定坏样本①改绿', w4_green_fixture, '期望 A20 红'),
    ('D2a 篡改 A1 实测', i_a_tamper, '期望 exit=1'),
    ('D2b 删自证件末行', i_b_drop_last, '期望 exit=1'),
    ('D2c 改 A22 注入反例自测', i_c_tamper_inject_col, '期望 exit=1'),
]


def one(item):
    name, fn, _ = item
    d = clone(re.sub(r'[\s（）()／]+', '_', name))
    fn(d)
    rc, out = run(d)
    return name, rc, out


if __name__ == '__main__':
    bad = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for name, rc, out in ex.map(one, SCEN):
            key = [l for l in out if 'FAIL A20' in l or 'FAIL 取证链' in l or '漂移明细' in l
                   or l.startswith('自证件（只读比对')]
            red = (rc == 1)
            if not red:
                bad.append(name)
            print('\n=== %s === %s（exit=%d）' % (name, 'RED' if red else '!! 未转红 !!', rc))
            for l in key:
                print('   ' + l.strip()[:400])
    # 对照：交付件未动
    d = clone('_CONTROL_untouched')
    rc, out = run(d)
    print('\n=== 对照：交付件未动 === %s（exit=%d）' % ('OK' if rc == 0 else '!! 异常 !!', rc))
    for l in out:
        if l.startswith('自证件（只读比对') or '断言 ' in l:
            print('   ' + l.strip()[:300])
    if rc != 0:
        bad.append('对照未 exit=0')
    print('\n=== 汇总：%d/%d 场景按预期，对照 %s ===' % (
        len(SCEN) - len([b for b in bad if b != '对照未 exit=0']), len(SCEN),
        'exit=0 ✔' if rc == 0 else '异常'))
    sys.exit(0 if not bad else 1)
