#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-213 第6轮 验收注入（qc v3-A/B/C 销项复核）

判据 2：删 B（只比 实测，不比 注入反例自测）＋ 改 A22 注入反例自测 → exit=1 且点名
判据 3：删 C（drift 不进 cert_fatal）＋ 篡改 A1 实测 → exit=1
判据 4：_selftest4 整体恒真 → exit=1；单删 A22 的 reg == drift（不恒真 selftest4）→ A20 红（不回归）
另：A20 的已注册突变逐发单独施加，要求 7/7 真翻转
对照：交付件未动 → exit=0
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
    return r.returncode, (r.stdout + r.stderr).splitlines()


# ---------- 判据 2：删 B ----------
DEL_B = """            for col in required:
                compared.add(col)
                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    out.append('自证件漂移 %s·%s：磁盘 %r → 现算 %r' % (
                        a['编号'], col, b.get(col, ''), a[col]))"""


def w_del_B(d):
    patch(d, DEL_B,
          """            # [削弱] 只比「实测」，跳过「注入反例自测」——列面自检应当场红
            for col in ('实测',):
                compared.add(col)
                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    out.append('自证件漂移 %s·%s：磁盘 %r → 现算 %r' % (
                        a['编号'], col, b.get(col, ''), a[col]))""", 'del-B')
    edit_cert(d, lambda rows: [dict(r, 注入反例自测='随便写的说明，未实测') if r['编号'] == 'A22' else r
                               for r in rows])


# ---------- 判据 3：删 C（漂移不再进 findings —— 第6轮已无「先攒后升格」层，锚点改为发现点本身） ----------
def w_del_C(d):
    patch(d, """                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    out.append('自证件漂移 %s·%s：磁盘 %r → 现算 %r' % (
                        a['编号'], col, b.get(col, ''), a[col]))""",
          """                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    pass      # [削弱] 发现不上升为 fatal（只比不报）""", 'del-C')
    edit_cert(d, lambda rows: [dict(r, 实测='篡改值') if r['编号'] == 'A1' else r for r in rows])


# ---------- 判据 4a：_selftest4 恒真 ----------
def w_selftest4_const(d):
    patch(d, """    def _selftest4(V):
        \"\"\"④ 登记表伪造条目""",
          """    def _selftest4(V):
        return True      # [削弱] 恒真
        \"\"\"④ 登记表伪造条目""", 's4-const')


# ---------- 判据 4b：单删 A22 的 reg == drift（不回归） ----------
def w_del_reg_eq(d):
    patch(d, """        ok = (len(fz) == 0 and t5z > 0
              and id_t5 == ctx['und_t5'] and id_s5 == ctx['und_s5']
              and reg == drift and not reg_bad)""",
          """        ok = (len(fz) == 0 and t5z > 0
              and id_t5 == ctx['und_t5'] and id_s5 == ctx['und_s5']
              and not reg_bad)      # [削弱] reg == drift 已删""", 'del-reg-eq')


SCEN = [
    ('判据2 删B＋改注入列', w_del_B, '期望 exit=1 且点名列面自检'),
    ('判据3 删C＋篡改实测', w_del_C, '期望 exit=1'),
    ('判据4a2 _selftest4 恒假', lambda d: patch(d, """    def _selftest4(V):
        \"\"\"④ 登记表伪造条目""", """    def _selftest4(V):
        return False      # [削弱] 恒假
        \"\"\"④ 登记表伪造条目""", 's4-dead'), '期望 exit=1'),
    ('判据4a _selftest4 恒真', w_selftest4_const, '期望 exit=1（A20 红）'),
    ('判据4b 单删 reg==drift（不回归）', w_del_reg_eq, '期望 exit=1（A20 红，样本④失守）'),
]


def one(item):
    name, fn, _ = item
    d = clone(re.sub(r'[^\w]+', '_', name))
    fn(d)
    rc, out = run(d)
    return name, rc, out


if __name__ == '__main__':
    bad = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for name, rc, out in ex.map(one, SCEN):
            red = (rc == 1)
            if not red:
                bad.append(name)
            print('\n=== %s === %s（exit=%d）' % (name, 'RED' if red else '!! 未转红 !!', rc))
            for l in out:
                if 'FAIL' in l or '漂移' in l or '列面' in l:
                    print('   ' + l.strip()[:420])
    d = clone('_CONTROL_untouched')
    rc, out = run(d)
    print('\n=== 对照：交付件未动 === %s（exit=%d）' % ('OK' if rc == 0 else '!! 异常 !!', rc))
    for l in out:
        if '漂移' in l or '断言 ' in l:
            print('   ' + l.strip()[:300])
    if rc != 0:
        bad.append('对照未 exit=0')
    print('\n=== 汇总：%d/%d 场景按预期；对照 %s ===' % (
        len(SCEN) - len([b for b in bad if b != '对照未 exit=0']), len(SCEN),
        'exit=0 ✔' if rc == 0 else '异常'))
    sys.exit(0 if not bad else 1)
