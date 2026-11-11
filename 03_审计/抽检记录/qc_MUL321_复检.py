#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-321 复检（v7.1 增量面：F4/F1/F2/F3 四条销项）—— QC 自证件生成脚本
用法: python3 qc_MUL321_复检.py [--run]
  不带 --run：只做静态/字段源核对（A0＋F4＋对位＋零旁损），结果可复跑。
  带 --run ：在隔离 git worktree 内复跑 verify / 缺陷态注入 / V0 变异，产物落 03_审计/抽检记录_MUL-321.csv。
纪律：所有数字由脚本现算，禁手填；判定比较用 ==/∈/⊆，不用眼睛。
"""
import csv, hashlib, io, os, re, subprocess, sys, tempfile, shutil

REPO = os.environ.get('QC_REPO', '/home/knodo/catalog-workspace')
BATCH = '20261109_第2.3批_跨域挂载'
PKG = '20261109_三批两模板交付_20261110'
S = f'{BATCH}/审计/MUL222修复_B面二轮_执行脚本.py'
CERT = f'{BATCH}/审计/MUL222修复_B面二轮_自证件.csv'
J1 = f'{BATCH}/产物/L4L5变更申请_第2.3批_卷1.xlsx'
J1P = f'{PKG}/L4L5变更申请_第2.3批_卷1.xlsx'
J2 = f'{BATCH}/产物/L4L5变更申请_第2.3批_卷2.xlsx'
J2P = f'{PKG}/L4L5变更申请_第2.3批_卷2.xlsx'
ZQ = f'{BATCH}/产物/暂缓清单_S8_第2.3批.csv'
PAND = f'{BATCH}/产物/S5_T6回炉判定_第2.3批.csv'
YICHU = f'{BATCH}/产物/S5_T6回炉_移出暂缓_第2.3批.csv'
SP3 = f'{BATCH}/产物/S5_SP3终裁结果_第2.3批.csv'
DECL = f'{PKG}/_有效性声明.md'
MD5L = f'{PKG}/md5清单.csv'
HEAD = 'c9a0d8d'
BASE_V7 = '9fbabd9'
SP3_ANCHOR = '519307c'
ROWS = []


def run(*a, cwd=REPO, timeout=300):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def git_blob(commit, path, cwd=REPO):
    return subprocess.run(['git', '-C', cwd, 'show', f'{commit}:{path}'],
                          capture_output=True, timeout=300).stdout


def add(no, what, want, got, ok):
    ROWS.append((no, what, want, got, 'PASS' if ok else 'FAIL'))


def static_checks():
    # A0 开检：commit 可取
    for c in (HEAD, BASE_V7, SP3_ANCHOR):
        r = run('git', '-C', REPO, 'cat-file', '-e', f'{c}^{{commit}}')
        add('A0-commit', f'{c} 在本容器可取（git cat-file -e）', 'rc=0', f'rc={r.returncode}', r.returncode == 0)
    # A0/交付：卷1 双层同字节＋md5 清单一致
    m1a, m1b = md5(os.path.join(REPO, J1)), md5(os.path.join(REPO, J1P))
    mlist = {r[0]: r[2] for r in csv.reader(io.StringIO(open(os.path.join(REPO, MD5L), encoding='utf-8-sig').read())) if len(r) > 2}
    add('A0-md5-卷1', '批次产物 vs 交付包 逐字节相同 且 == md5清单 2.3 行',
        '90c654c1 / 90c654c1', f'{m1a[:8]} / {m1b[:8]} / 清单={(mlist.get("L4L5变更申请_第2.3批_卷1.xlsx") or "")[:8]}',
        m1a == m1b == '90c654c1e2d2f0e523a80030a4d2a597' and mlist.get('L4L5变更申请_第2.3批_卷1.xlsx') == m1a)
    m2a, m2b = md5(os.path.join(REPO, J2)), md5(os.path.join(REPO, J2P))
    add('A0-md5-卷2', '批次产物 vs 交付包 逐字节相同（v7.1 零改动面）', '91c8c120 / 91c8c120',
        f'{m2a[:8]} / {m2b[:8]}', m2a == m2b == '91c8c12097029bf41ebdd79f877f1130')
    add('A0-md5-暂缓清单', '暂缓清单 md5（方案A 下三表 0 行面）', '5c9b1971 起', md5(os.path.join(REPO, ZQ))[:8],
        md5(os.path.join(REPO, ZQ)).startswith('5c9b1971'))
    add('A0-md5-自证件', '自证件 md5 == 交付评论声称 98409b09', '98409b09', md5(os.path.join(REPO, CERT))[:8],
        md5(os.path.join(REPO, CERT)).startswith('98409b09'))
    # 机械：cert 顶格真调用数 == 自证件断言行数
    src = open(os.path.join(REPO, S), encoding='utf-8').read()
    ncert = len(re.findall(r'^\s*cert\(', src, flags=re.M))
    cert_rows = list(csv.reader(io.StringIO(open(os.path.join(REPO, CERT), encoding='utf-8-sig').read())))
    # 自证件断言行＝首个空行前的非表头行
    nassert = 0
    for r in cert_rows[1:]:
        if not r or not any(x.strip() for x in r):
            break
        nassert += 1
    add('机械-cert对位', '脚本 ^\\s*cert\\( 顶格调用数 == 自证件断言行数', f'{nassert} == {ncert}',
        f'自证件={nassert} 脚本={ncert}', nassert == ncert == 25)
    # 机械：卷1 行数/类型/序号
    from openpyxl import load_workbook
    tmp = tempfile.mktemp(suffix='.xlsx')
    open(tmp, 'wb').write(git_blob(HEAD, J1))
    ws = load_workbook(tmp)['变更申请明细']
    data = []
    for row in ws.iter_rows(min_row=2):
        v = [c.value for c in row]
        if any(x is not None and str(x).strip() != '' for x in v):
            data.append(v)
    seqs = [r[0] for r in data]
    n4 = sum(1 for r in data if r[1] == 'L4新增')
    n5 = sum(1 for r in data if r[1] == 'L5新增')
    add('机械-卷1', '119 行 / L4 7 / L5 112 / 序号 1..119 整型连续', '119/7/112/1..119',
        f'{len(data)}/{n4}/{n5}/{seqs[0]}..{seqs[-1]}',
        len(data) == 119 and n4 == 7 and n5 == 112 and seqs == list(range(1, 120)))
    # 机械：暂缓清单
    zrows = list(csv.reader(io.StringIO(git_blob(HEAD, ZQ).decode('utf-8-sig'))))
    zh = {h: i for i, h in enumerate(zrows[0])}
    zkeys = [(r[zh['数据库名']], r[zh['表英文名称']]) for r in zrows[1:]]
    add('机械-暂缓清单', '223 行·重复键 0', '223/dup 0', f'{len(zrows)-1}/{len(zkeys)-len(set(zkeys))}',
        len(zrows) - 1 == 223 and len(zkeys) == len(set(zkeys)))
    # F4：规则面 need7 ⊆ 卷1 L4 ∪ 暂缓清单（双向差集）
    sp3 = list(csv.reader(io.StringIO(git_blob(SP3_ANCHOR, SP3).decode('utf-8-sig'))))
    sh = {h: i for i, h in enumerate(sp3[0])}
    need = sorted({r[sh['表英文名称']] for r in sp3[1:] if '新建' in r[sh['终裁结论']]})
    juan = {str(r[7] or '') for r in data if r[1] == 'L4新增'}
    zset = {r[zh['表英文名称']] for r in zrows[1:]}
    fwd = sorted(set(need) - (juan | zset))
    rev = sorted(juan - set(need))
    add('F4-need7', 'SP3@519307c 终裁结论含「新建」全集 ⊆ 卷1 L4新增 ∪ 暂缓清单；双向差集并报',
        'need=7 / fwd=0 / rev=0', f'need={len(need)} / fwd={len(fwd)}{fwd} / rev={len(rev)}{rev}',
        len(need) == 7 and not fwd and not rev)
    # F4 语义：3 关系表 终裁L3/L4 == 卷1 行
    want = {'tbl_rate_api_relation_info': ('应用API管理', '流量控制api关联表'),
            'tbl_ip_api_relation_info': ('应用API管理', 'ip访问控制api关联表'),
            'ecommerce_brand_detail_mdm_relation': ('货品组织', '电商主数据品牌关系表')}
    s3 = {r[sh['表英文名称']]: (r[sh['终裁L3']], r[sh['终裁L4']]) for r in sp3[1:]}
    got = {r[7]: (r[4], r[5]) for r in data if r[1] == 'L4新增' and r[7] in want}
    add('F4-语义映射', '3 关系表 卷1(L3,L4) == SP3 终裁L3/终裁L4（表实际主语一致）', str(want), str(got), got == want)
    # 零旁损：v7 基面→HEAD 产品面零改动
    r = run('git', '-C', REPO, 'diff', '--name-only', BASE_V7, HEAD, '--', J1, J2, ZQ, MD5L)
    add('零旁损', 'v7@9fbabd9 → HEAD 卷1/卷2/暂缓清单/md5清单 零改动', '[]', r.stdout.strip() or '[]', not r.stdout.strip())
    # 声明 2.3 三行 待复检
    decl = open(os.path.join(REPO, DECL), encoding='utf-8-sig').read().splitlines()
    l23 = [l for l in decl if re.match(r'\|\s*(L3变更申请_第2\.3批|L4L5变更申请_第2\.3批_卷1|L4L5变更申请_第2\.3批_卷2)\.xlsx', l)]
    add('声明-2.3', '2.3 三行均标「待复检」（PASS 前保持）', '3/3 待复检',
        f'{sum("待复检" in l for l in l23)}/3', len(l23) == 3 and all('待复检' in l for l in l23))
    os.unlink(tmp)


def mut_worktree():
    """隔离 worktree 内复跑 verify / 缺陷态 / V0 变异。返回测值 dict。"""
    wt = tempfile.mkdtemp(prefix='qc321_')
    w = os.path.join(wt, 'ws')
    r = run('git', '-C', REPO, 'worktree', 'add', '--detach', w, HEAD)
    assert r.returncode == 0, r.stderr
    out = {}
    try:
        sw = os.path.join(w, S)
        files = [os.path.join(w, p) for p in (J1, PAND, YICHU, ZQ, SP3, CERT)]
        # 1) 完好态 verify
        pre = {os.path.basename(p): md5(p) for p in files}
        r = run('python3', sw, 'verify', cwd=w)
        post = {os.path.basename(p): md5(p) for p in files}
        st = run('git', '-C', w, 'status', '--porcelain')
        out['verify'] = dict(rc=r.returncode, out=r.stdout, drift=[k for k in pre if pre[k] != post[k]],
                             status=st.stdout.strip(), md5=pre)
        # 2) 缺陷态：卷1@519307c 70 行
        jp = os.path.join(w, J1)
        open(jp, 'wb').write(git_blob(SP3_ANCHOR, J1, cwd=w))
        defect_md5 = md5(jp)
        r2 = run('python3', sw, 'verify', cwd=w)
        out['defect'] = dict(rc=r2.returncode, out=r2.stdout, md5_before=defect_md5, md5_after=md5(jp))
        run('git', '-C', w, 'checkout', '--', J1, CERT)
        # 3) V0 变异（模拟 verify 写）
        sm = os.path.join(w, BATCH, '审计', '_V0mut.py')
        s = open(sw, encoding='utf-8').read()
        ins = ("    if mode == 'verify':\n"
               "        _raw = open(F_ZHANC, 'rb').read()\n"
               "        open(F_ZHANC, 'wb').write(_raw.replace(b'scs_cpp', b'scs_cppX', 1))\n")
        anchor = "    h_before = None\n"
        assert anchor in s
        open(sm, 'w', encoding='utf-8').write(s.replace(anchor, ins + anchor, 1))
        r3 = run('python3', sm, 'verify', cwd=w)
        run('git', '-C', w, 'checkout', '--', ZQ, CERT)
        os.unlink(sm)
        out['v0mut'] = dict(rc=r3.returncode, out=r3.stdout)
    finally:
        run('git', '-C', REPO, 'worktree', 'remove', '--force', w)
        shutil.rmtree(wt, ignore_errors=True)
    return out


def run_checks(o):
    v = o['verify']
    add('F2-verify零写', '完好态 verify：4 被检件 md5 前后逐件相等＋工作树零改动（git status 空）＋V0 断言 PASS',
        'drift=[] / status 空 / 25/25 exit0',
        f'drift={v["drift"]} / status={"空" if not v["status"] else v["status"].splitlines()[:2]} / '
        f'{v["out"].strip().splitlines()[0] if v["out"].strip() else "?"} / rc={v["rc"]}',
        not v['drift'] and not v['status'] and v['rc'] == 0 and '25/25 PASS' in v['out'])
    red = re.search(r'注入表 (\d+)/(\d+) 转红', v['out'])
    add('注入表', '注入 9/9 转红（含 A8 锚面漂移真件篡改）', '9/9',
        red.group(0) if red else '未见', bool(red) and red.group(1) == red.group(2) == '9')
    add('F2-双跑幂等', '自证件 md5 两次一致（重跑后仍 98409b09）', '98409b09 == 98409b09',
        f'{v["md5"].get("MUL222修复_B面二轮_自证件.csv", "")[:8]} == {md5(os.path.join(REPO, CERT))[:8]}',
        v['md5'].get('MUL222修复_B面二轮_自证件.csv') == md5(os.path.join(REPO, CERT)) == '98409b09f57ef68679506fbb359d9e8d')
    d = o['defect']
    fails = re.findall(r"FAIL: \('([^']+)'", d['out'])
    add('F1-缺陷态转红', '卷1@519307c 70 行缺陷态 → verify 转红（R3-主/R3-主-b/R3-主-need7 必红）·exit=4',
        'rc=4 / R3 三断言红 / 20/25',
        f'rc={d["rc"]} / FAIL={fails} / {d["out"].strip().splitlines()[0] if d["out"].strip() else "?"}',
        d['rc'] == 4 and {'R3-主', 'R3-主-b', 'R3-主-need7'} <= set(fails)
        and '20/25 PASS' in d['out'])
    add('F1-零自愈', '缺陷件 verify 跑前跑后 md5 相等（不再自动补行）', '3c99c8b3 前后不变',
        f'{d["md5_before"][:8]}→{d["md5_after"][:8]}',
        d['md5_before'] == d['md5_after'] == '3c99c8b398b0536ff10ca4eb40601ea0')
    m = o['v0mut']
    add('F2-V0判别力', 'V0 变异（verify 内写暂缓清单）→ V0 必红并点名漂移件', 'V0 FAIL / rc=4',
        ('V0 FAIL' if "'V0'" in m['out'] and 'FAIL' in m['out'] else '未转红') + f' / rc={m["rc"]}',
        m['rc'] == 4 and "'V0'" in m['out'])
    add('F3-A8判别力', 'A8 真判据 rc==0；注入#8 SP3 单值篡改 → A8 转红（由注入表 9/9 覆盖）', '转红=是',
        '注入表 9/9 含「A8 锚面漂移」', bool(red) and red.group(1) == red.group(2) == '9')


def main():
    static_checks()
    if '--run' in sys.argv:
        run_checks(mut_worktree())
    outp = os.path.join(REPO, '03_审计/抽检记录_MUL-321.csv')
    with open(outp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['项', '检查/判据', '期望', '实测', '结论'])
        w.writerows(ROWS)
    npass = sum(1 for r in ROWS if r[4] == 'PASS')
    print(f'MUL-321 复检：{npass}/{len(ROWS)} PASS -> {outp}')
    for r in ROWS:
        if r[4] != 'PASS':
            print('FAIL:', r)
    return 0 if npass == len(ROWS) else 4


if __name__ == '__main__':
    sys.exit(main())
