# -*- coding: utf-8 -*-
"""
MUL-173 / MUL-170 E11 增量质检·注入件（qc-auditor 自造注入，刻意不复用执行者 8 组注入点）

做法：把整批目录复制到临时沙箱，逐组注入后在沙箱内跑执行者的 S2_合流_断言.py，
      要求「真件 PASS / 注入件 FAIL」——注入不返红即判门禁失效（R-U4）。
另：真件整跑两次，md5 幂等复核自证件。

用法：python3 03_审计/qc注入_MUL-170_a444c6c.py    # exit 0 = 8/8 注入全部被拦且真件全 PASS
"""
import csv, io, os, shutil, subprocess, sys, tempfile, hashlib, collections

REPO = '/home/knodo/catalog-workspace'
BATCH = '20261109_第2.3批_跨域挂载'
SRC = os.path.join(REPO, BATCH)
MERGED = '产物/S2_表画像_全量292.csv'
S2 = '产物/S2_表画像_片2.csv'
S1 = '产物/S2_表画像_片1.csv'
SELF = '审计/S2_合流_自证件.csv'
ASRT = '审计/S2_合流_断言.py'

R = []


def rec(name, ok, detail):
    R.append((name, 'PASS' if ok else 'FAIL', detail))
    print('[%s] %s\n        %s' % ('PASS' if ok else 'FAIL', name, detail))
    return ok


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        return list(rd), list(rd.fieldnames)


def write(path, rows, hdr):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        w.writerows(rows)


def run_gate(root):
    p = subprocess.run([sys.executable, os.path.join(root, BATCH, ASRT)],
                       cwd=os.path.join(root, BATCH, '审计'), capture_output=True, text=True)
    lines = [l for l in p.stdout.splitlines() if l.startswith('[PASS]') or l.startswith('[FAIL]')]
    fails = [l.split(']', 1)[1].strip().split(' ')[0] for l in lines if l.startswith('[FAIL]')]
    return p.returncode, fails, p.stdout


def sandbox():
    d = tempfile.mkdtemp(prefix='qc170_')
    shutil.copytree(SRC, os.path.join(d, BATCH))
    return d


def main():
    ok_all = True

    # ---------- 真件基线：整跑两次 + md5 幂等 ----------
    box = sandbox()
    rc, fails, out = run_gate(box)
    ok_all &= rec('真件 A1–A8 整跑', rc == 0 and not fails, 'exit=%d 失败项=%s' % (rc, fails or '无'))
    m1 = hashlib.md5(open(os.path.join(box, BATCH, SELF), 'rb').read()).hexdigest()
    rc2, fails2, _ = run_gate(box)
    m2 = hashlib.md5(open(os.path.join(box, BATCH, SELF), 'rb').read()).hexdigest()
    ok_all &= rec('幂等复跑（自证件 md5 两次相同且 == dfd0275 版）',
                  rc2 == 0 and m1 == m2 == '964028ceb32612db27cd95ef134de37a',
                  'md5 首次 %s / 复跑 %s / 常数 %s' % (m1, m2, m1 == m2 == '964028ceb32612db27cd95ef134de37a'))
    # 打印自证件原始行作为交付证据
    print('\n--- 自证件原始行（沙箱真件跑出）---')
    for line in open(os.path.join(box, BATCH, SELF), encoding='utf-8-sig'):
        print('   ', line.rstrip())

    # ---------- 注入①：改一格 仲裁依据 使其偏离源片（不动源片，只改合流件） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    rows2, _ = read(os.path.join(box, BATCH, S2))
    key = next(((r['数据库名'], r['表英文名称']) for r in rows2))
    hit = [r for r in rows if (r['数据库名'], r['表英文名称']) == key][0]
    before = hit['仲裁依据']
    hit['仲裁依据'] = before + '（QC 注入：偏离源片一字）'
    write(mp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入① 合流件改一格仲裁依据（键 %s.%s）' % key,
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s（前值末 20 字：%s）' % (rc, fails, before[-20:]))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入②：改一格判定列（终裁处置） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    src2, _ = read(os.path.join(box, BATCH, S2))   # 用片2 行：终裁处置是该片自有列，须由 A5 抓
    k1 = (src2[3]['数据库名'], src2[3]['表英文名称'])
    t = [r for r in rows if (r['数据库名'], r['表英文名称']) == k1][0]
    old_term = t['终裁处置']
    t['终裁处置'] = 'NORMAL' if old_term != 'NORMAL' else 'T2'
    write(mp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入② 合流件改一格判定列（终裁处置 %s→%s，键 %s.%s）' % (old_term, t['终裁处置'], k1[0], k1[1]),
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入③：交换两列列序（执行者注入点之外的一对：第 2/3 列） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    h2 = list(hdr)
    h2[1], h2[2] = h2[2], h2[1]
    write(mp, rows, h2)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入③ 交换合流件列序（%s⇄%s，执行者注入的是 10/11 列）' % (hdr[1], hdr[2]),
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入④：删一行（非首行、非末行：删第 150 行） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    victim = (rows[149]['数据库名'], rows[149]['表英文名称'])
    rows2 = rows[:149] + rows[150:]
    write(mp, rows2, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入④ 删合流件第 150 行（键 %s.%s，执行者注入的是删末行）' % victim,
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入⑤：改源片2（模拟「并回时源片被顺带改动」） ----------
    box = sandbox()
    sp = os.path.join(box, BATCH, S2)
    rows, hdr = read(sp)
    rows[0]['仲裁依据'] = rows[0]['仲裁依据'] + '（QC 注入：源片被动）'
    write(sp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入⑤ 改源片2 一格仲裁依据（合流件不动）',
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入⑥：备注列写错（缺列标注被篡改） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    tgt = next(r for r in rows if '无此列' in (r['备注'] or ''))
    kk = (tgt['数据库名'], tgt['表英文名称'])
    tgt['备注'] = '源片9无此列'
    write(mp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入⑥ 篡改缺列备注（键 %s.%s → 源片9无此列）' % kk,
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入⑦：造一个重复键（复制一行） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    rows = rows + [dict(rows[77])]
    write(mp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入⑦ 复制第 78 行造重复键', rc != 0 and bool(fails),
                  'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 注入⑧：改一格「是否非业务表」（枚举翻转，非执行者注入点） ----------
    box = sandbox()
    mp = os.path.join(box, BATCH, MERGED)
    rows, hdr = read(mp)
    tgt = next(r for r in rows if r['是否非业务表'] == '否')
    kk = (tgt['数据库名'], tgt['表英文名称'])
    tgt['是否非业务表'] = '是'
    write(mp, rows, hdr)
    rc, fails, _ = run_gate(box)
    ok_all &= rec('注入⑧ 翻「是否非业务表」否→是（键 %s.%s）' % kk,
                  rc != 0 and bool(fails), 'exit=%d 返红项=%s' % (rc, fails))
    shutil.rmtree(box, ignore_errors=True)

    # ---------- 落盘 ----------
    outp = os.path.join(REPO, '03_审计', 'qc注入_MUL-170_a444c6c.csv')
    with open(outp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['注入项', '结果', '实测证据'])
        for x in R:
            w.writerow(x)
        w.writerow(['TOTAL', '%d/%d PASS' % (sum(1 for x in R if x[1] == 'PASS'), len(R)), ''])
    print('\nTOTAL %d/%d PASS → %s' % (sum(1 for x in R if x[1] == 'PASS'), len(R), outp))
    print('ALL', 'PASS' if ok_all else 'FAIL')
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
