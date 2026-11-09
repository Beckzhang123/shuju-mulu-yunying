#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-211 关键注入复跑（纯净副本，每例真拷贝，无硬链接）"""
import csv, os, re, shutil, subprocess, sys

SRC = '/tmp/qc211c'          #  pristine be81be7 extraction
WSREL = '20261109_第2.2批_跨域挂载'
P_OUT = '产物/S3_L4归属候选.csv'
P_S5 = '产物/S3_转S5终裁清单.csv'


def fresh(tag):
    d = '/tmp/run_' + tag
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    for x in (WSREL, '04_知识'):
        shutil.copytree(os.path.join(SRC, x), os.path.join(d, x))
    return d


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        r = csv.DictReader(f)
        return list(r), r.fieldnames


def wr(p, rows, f):
    with open(p, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=f)
        w.writeheader()
        w.writerows(rows)


def run(d):
    p = subprocess.run([sys.executable, os.path.join(d, WSREL, '审计/S3_执行脚本.py'),
                        '--verify-only'], capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout


PAT = re.compile(r'①本L3子树\s*(?:（.*?）\s*)?(?:(\d+)\s*个在册\s*L4|在册\s*L4\s*(\d+)\s*个)')

cases = {}


def case(n):
    def deco(fn):
        cases[n] = fn
        return fn
    return deco


@case('P1_S5_999')
def _(d):
    p = os.path.join(d, WSREL, P_S5)
    rows, f = rd(p)
    for r in rows:
        m = PAT.search(r['全部证据留痕'])
        if m:
            r['全部证据留痕'] = r['全部证据留痕'].replace(
                m.group(0), m.group(0).replace(m.group(1) or m.group(2), '999'))
            print('   [注入] S5#%s %s : %r' % (r['序号'], r['表英文名称'], r['全部证据留痕'][-60:]))
            break
    wr(p, rows, f)


@case('P2_swap_undeclared')
def _(d):
    """配平：1 号去声明、27 号补正确声明 → undeclared 仍 5、false_zero 仍 0"""
    p = os.path.join(d, WSREL, P_S5)
    rows, f = rd(p)
    for r in rows:
        if r['序号'] == '1':
            m = PAT.search(r['全部证据留痕'])
            r['全部证据留痕'] = r['全部证据留痕'].replace(m.group(0), '（子树数见 E2 列）')
            print('   [注入] S5#1 去声明')
        if r['序号'] == '27':
            r['全部证据留痕'] += '；①本L3子树（税务申报信息）在册 L4 116 个'
            print('   [注入] S5#27 补正确声明 116')
    wr(p, rows, f)


@case('P3_whitelist_forge')
def _(d):
    """白名单伪造：加入一条永不真实触发的豁免，同时把 S5#1 改成 999 → A22 应被压制"""
    sp = os.path.join(d, WSREL, '审计/S3_执行脚本.py')
    s = open(sp, encoding='utf-8').read()
    s = s.replace("    ('biz_project_oaprocess_main', 24, 24),",
                  "    ('biz_project_oaprocess_main', 24, 24),\n    ('data_batch_relation', 999, 2),")
    open(sp, 'w', encoding='utf-8').write(s)
    p = os.path.join(d, WSREL, P_S5)
    rows, f = rd(p)
    for r in rows:
        m = PAT.search(r['全部证据留痕'])
        if m:
            r['全部证据留痕'] = r['全部证据留痕'].replace(
                m.group(0), m.group(0).replace(m.group(1) or m.group(2), '999'))
            print('   [注入] 白名单加 (data_batch_relation,999,2) ＋ S5#%s 改 999' % r['序号'])
            break
    wr(p, rows, f)


@case('P4_A6_T5_as_zaice')
def _(d):
    p = os.path.join(d, WSREL, P_OUT)
    rows, f = rd(p)
    for r in rows:
        if r['通道'] == 'T5新建L4候选':
            print('   [注入] #%s 候选类型 新建L4候选 → 在册L4' % r['序号'])
            r['候选类型'] = '在册L4'
            break
    wr(p, rows, f)


@case('P5_A7_other_column')
def _(d):
    p = os.path.join(d, WSREL, P_S5)
    rows, f = rd(p)
    rows[6]['E3-稀有名属性'] += ' TODO'
    print('   [注入] S5#%s 的 E3-稀有名属性 加 TODO' % rows[6]['序号'])
    wr(p, rows, f)


@case('P6_A22_undeclared_999')
def _(d):
    """5 个豁免行之一改成「声明了但声明错」"""
    p = os.path.join(d, WSREL, P_S5)
    rows, f = rd(p)
    for r in rows:
        if r['序号'] == '27':
            r['全部证据留痕'] += '；①本L3子树（税务申报信息）在册 L4 999 个'
            print('   [注入] S5#27 补**错误**声明 999（真值 116）')
    wr(p, rows, f)


if __name__ == '__main__':
    only = sys.argv[1:]
    out = []
    for n, fn in cases.items():
        if only and not any(o in n for o in only):
            continue
        d = fresh(n)
        fn(d)
        rc, so = run(d)
        fails = [l.strip() for l in so.splitlines() if l.strip().startswith('FAIL')]
        print('=== %-26s exit=%d FAIL=%d' % (n, rc, len(fails)))
        for l in fails:
            print('    ' + l)
        out.append((n, rc, fails))
        shutil.rmtree(d, ignore_errors=True)
    print('\n#### 汇总 ####')
    for n, rc, fs in out:
        print('%-26s exit=%d : %s' % (n, rc, ','.join(x.split()[1] for x in fs) or '(无 FAIL)'))
