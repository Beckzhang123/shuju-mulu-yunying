#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-213 第7轮 验收注入（qc v4 G1/G2 销项复核）

G1：取证链自测的配对削弱矩阵（5 发，qc 点名 k3/k5 + 单删 case⑤）
G2：融合点两发
G3：等长错位样本（本轮已加入，验证其承重）
用法：python3 qc_MUL-213R4_取证链自测削弱.py <clean_snapshot> <workdir>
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
    subprocess.run(['cp', '-a', CLEAN, d], check=True)
    return d


def patch(d, old, new, tag):
    p = os.path.join(d, S3)
    s = open(p, encoding='utf-8').read()
    assert old in s, 'PATCH-ANCHOR-MISSING:' + tag
    open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))


def drop_case(name_frag):
    """把某个自测样本从 cases 里删掉（配对削弱的第一步）。"""
    def f(d):
        p = os.path.join(d, S3)
        s = open(p, encoding='utf-8').read()
        m = re.search(r"\n *\('" + re.escape(name_frag) + r"'.*?\),\n", s, re.S)
        assert m, 'CASE-NOT-FOUND:' + name_frag
        open(p, 'w', encoding='utf-8').write(s[:m.start()] + '\n' + s[m.end():])
    return f


def drop_conclusion_check(d):
    patch(d, """            if a['结论'] != b.get('结论'):
                out.append('自证件漂移 %s·结论：磁盘 %r → 现算 %r' % (a['编号'], b.get('结论'), a['结论']))""",
          """            # [削弱] 结论比对已删""", 'del-conclusion')


def drop_rowcount_check(d):
    patch(d, """        if len(disk_) != len(A_):
            out.append('自证件行数不符：磁盘 %d 行 / 现算 %d 行（禁 zip 截断）' % (len(disk_), len(A_)))""",
          """        # [削弱] 行数检查已删""", 'del-rowcount')


def collapse_cols(d):
    patch(d, """    CERT_COLS_REQUIRED = ('实测', '注入反例自测')""",
          """    CERT_COLS_REQUIRED = ('实测',)          # [削弱] 只比实测""", 'collapse-cols')


def no_rise(d):
    patch(d, """                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    out.append('自证件漂移 %s·%s：磁盘 %r → 现算 %r' % (
                        a['编号'], col, b.get(col, ''), a[col]))""",
          """                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    pass       # [削弱] 发现不上升""", 'no-rise')


def del_merge(d):
    """G2 单删融合点：自测不再执行，审计拿不到令牌。"""
    patch(d, """        st, tok = (st_fn or _cert_selftest)()
        audit = _cert_audit(A_, disk_, tok)""",
          """        st, tok = [], None      # [削弱] 自测环节已删、令牌不再产出
        audit = _cert_audit(A_, disk_, tok)""", 'del-merge')


def gut_selftest(d):
    """G2 叠加削弱：把自测掏空成「不跑样本、直发形状完整令牌」。"""
    p = os.path.join(d, S3)
    s = open(p, encoding='utf-8').read()
    sig = "    def _cert_selftest():\n"
    i = s.index(sig)
    # 找到该函数结束（下一个同级 def）
    j = s.find("\n    def ", i + len(sig))
    if j < 0:
        j = s.find("\n    # G2（qc v4）", i + len(sig))
    assert j > 0, 'SELFTEST-END-NOT-FOUND'
    body = (sig +
            '        # [削弱] 掏空：不跑任何样本，直接发一个「形状完整」的令牌\n'
            '        return [], (CERT_TOKEN, tuple((n, True) for n in CERT_CASES_OBSERVED), True)\n')
    open(p, 'w', encoding='utf-8').write(s[:i] + body + s[j + 1:])


def gut_and_unseat(d):
    gut_selftest(d)
    drop_conclusion_check(d)


def del_merge_and_conclusion(d):
    del_merge(d)
    drop_conclusion_check(d)


# 期望：脚本自身 exit code（1 = 按预期报错/失败；0 = 未转红）
SCEN = [
    ('G1-k1 删case①＋发现不上升', lambda d: (drop_case('①篡改实测列')(d), no_rise(d)), '期望红'),
    ('G1-k2 删case②＋删行数检查', lambda d: (drop_case('②删末行')(d), drop_rowcount_check(d)), '期望红'),
    ('G1-k3 删case③＋删行数检查', lambda d: (drop_case('③添多行')(d), drop_rowcount_check(d)), '期望红 ★'),
    ('G1-k4 删case④＋只比实测', lambda d: (drop_case('④改注入反例自测列')(d), collapse_cols(d)), '期望红 ★'),
    ('G1-k5 删case⑤＋删结论比对', lambda d: (drop_case('⑤结论翻转')(d), drop_conclusion_check(d)), '期望红 ★'),
    ('G1-单删case⑤（不配对）', drop_case('⑤结论翻转'), '期望红 ★'),
    ('G1-单删case⑥等长错位', drop_case('⑥等长错位'), '期望红'),
    ('G2-a 单删融合点', del_merge, '期望红 ★'),
    ('G2-b 删融合点＋删结论比对', del_merge_and_conclusion, '期望红 ★'),
    ('G2-c 自测掏空（不跑样本、直发完备令牌）', gut_selftest, '期望红（须显式伪造整份名单）'),
    ('G2-d 自测掏空＋删结论比对', gut_and_unseat, '期望红'),
]


def run(d):
    r = subprocess.run([sys.executable, os.path.join(d, S3), '--verify-only'], cwd=d,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, (r.stdout + r.stderr).splitlines()


def one(item):
    name, fn, _ = item
    d = clone(re.sub(r'[^\w]+', '_', name))
    fn(d)
    rc, out = run(d)
    return name, rc, out


if __name__ == '__main__':
    bad = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for name, rc, out in ex.map(one, SCEN):
            red = (rc != 0)
            if not red:
                bad.append(name)
            print('\n=== %s === %s（exit=%d）' % (name, 'RED' if red else '!! 未转红 !!', rc))
            for l in out:
                if 'FAIL' in l or 'Traceback' in l or 'NameError' in l or 'Error' in l:
                    print('   ' + l.strip()[:330])
            if rc != 0 and not any(('FAIL' in l or 'Error' in l) for l in out):
                print('   (退出非零但无 FAIL 行，末行：%s)' % (out[-1].strip()[:200] if out else '空'))
    d = clone('_CONTROL_untouched')
    rc, out = run(d)
    print('\n=== 对照：交付件未动 === %s（exit=%d）' % ('OK' if rc == 0 else '!! 异常 !!', rc))
    for l in out:
        if '发现' in l or '断言 ' in l:
            print('   ' + l.strip()[:260])
    if rc != 0:
        bad.append('对照未 exit=0')
    print('\n=== 汇总：%d/%d 场景按预期；对照 %s ===' % (
        len(SCEN) - len([b for b in bad if b != '对照未 exit=0']), len(SCEN),
        'exit=0 ✔' if rc == 0 else '异常'))
    sys.exit(0 if not bad else 1)
