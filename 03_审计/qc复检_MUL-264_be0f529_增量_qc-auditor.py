#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-264 增量复检（qc-auditor 本席）：fix-runner 交付 commit be0f529
裁定范围（增量面）＝ 执行脚本生成式（A1/A2/A3）＋ 次要项台账 S9 销项（S9-01/02/04）
已 PASS 面（差异表本体、492 行交付件、N2 处置）承接 c09e1fb 裁定，不重检；仅验「脚本重生成 == 在档」。
全部实测现写，无手填。输出 03_审计/抽检记录_MUL-264_be0f529_qc-auditor.csv
"""
import os, re, csv, io, sys, shutil, hashlib, subprocess, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.chdir(REPO)

COMMIT = 'be0f529'
BASE_INPUT = '6459c48'          # 全量重跑输入基线（= 派单 A 项说明的 c848ae3 输入面，xlsx md5 同）
XLSX = '20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx'
SCRIPT = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_执行脚本.py'
DIFF = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_差异表.csv'
FIXREC = '03_审计/修复记录_MUL-243_S9销项N1N2.csv'
CERT = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_自证件.csv'
LEDGER = '20261109_第2.1批_零售ISP挂载/审计/次要项台账.csv'
S5 = '20261109_第2.1批_零售ISP挂载/产物/S5_属性级归属明细.csv'
REG = '04_知识/平台四目录/业务目录.xlsx'
MD5LIST = '20261109_三批两模板交付_20261110/md5清单.csv'
OUT = '03_审计/抽检记录_MUL-264_be0f529_qc-auditor.csv'

import openpyxl
WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')
rows_out = []
def rec(item, expect, actual, verdict, basis):
    rows_out.append([item, expect, actual, verdict, basis])

def gs(rev, path):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, cwd=REPO).stdout
def md5b(b): return hashlib.md5(b).hexdigest()
def md5f(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()

# ---------- A0 开检 ----------
ok = subprocess.run(['git', 'cat-file', '-e', f'{COMMIT}^{{commit}}'], cwd=REPO).returncode == 0
rec('A0 开检：交付 commit 本容器可取', 'cat-file exit=0', f'exists={ok}', 'PASS' if ok else 'FAIL', f'git cat-file -e {COMMIT}^{{commit}}')
if not ok:
    print('BLOCKED: commit not available'); sys.exit(1)

# ---------- A1 改动面 == 白名单 2 件 ----------
changed = [l for l in subprocess.run(['git','-c','core.quotepath=false','show','--name-only','--format=',COMMIT], capture_output=True, text=True, cwd=REPO).stdout.splitlines() if l.strip()]
expect = {SCRIPT, LEDGER}
rec('A1 改动面==白名单（R-U18 双向差集）', '2 件：脚本＋台账', f'{len(changed)} 件；相等={set(changed)==expect}', 'PASS' if set(changed)==expect else 'FAIL', '；'.join(changed))

# ---------- A2 脚本生成式 ----------
src = gs(COMMIT, SCRIPT).decode('utf-8')
c1 = src.count('s+415'); c2 = src.count('enumerate(body2)'); c3 = len(re.findall(r'enumerate\(body\)', src))
rec('A2a 脚本内 s+415 命中', '0', str(c1), 'PASS' if c1 == 0 else 'FAIL', 'grep')
rec('A2b 脚本内 enumerate(body2) 命中', '1', str(c2), 'PASS' if c2 == 1 else 'FAIL', 'grep')
rec('A2c 脚本内 enumerate(body) 命中（派单字面期望 0）', '字面 0（不可达）', str(c3),
    'REGISTER' if c3 == 2 else 'FAIL',
    '88 行=B4 预检（修复前结构，喂 A03/幂等守卫）；141 行=主表定稿名索引（N1 追加前取值）——均在 body2 定义(177 行)之前，改 body2 即 NameError；附页循环已改 body2=1 命中')

# ---------- A3 差异表未动 ----------
d_commit, d_wt = md5b(gs(COMMIT, DIFF)), md5f(DIFF)
rec('A3 差异表 md5（commit/工作树）', '5798691d2f52af24cb96e15e1be976da', f'{d_commit} / {d_wt}',
    'PASS' if d_commit == d_wt == '5798691d2f52af24cb96e15e1be976da' else 'FAIL', 'md5')
rec('A3b 副本 修复记录==差异表字节全等', 'md5 相等', f'{md5f(FIXREC)}',
    'PASS' if md5f(FIXREC) == d_wt else 'FAIL', 'md5')

# ---------- A4/A5 差异表内容（承重生成式） ----------
diff_bytes = gs(COMMIT, DIFF).decode('utf-8-sig')
dr = list(csv.reader(io.StringIO(diff_bytes)))
n1 = [r for r in dr[1:] if r[0].startswith('N1·')]
bad = [r for r in n1 if not re.match(r'行(\d+)·序(\d+)$', r[2]) or int(re.match(r'行(\d+)·序(\d+)$', r[2]).group(1)) != int(re.match(r'行(\d+)·序(\d+)$', r[2]).group(2)) + 1]
rec('A4 N1 段 77 条「行=序+1」', '77/77', f'{len(n1)-len(bad)}/{len(n1)}', 'PASS' if len(n1) == 77 and not bad else 'FAIL', '逐条正则回算')

# 交付件实测 B1 集合（独立回算，不读差异表）
fdx = tempfile.mkstemp(suffix='.xlsx')[1]
open(fdx, 'wb').write(gs(COMMIT, XLSX))
wbx = openpyxl.load_workbook(fdx, data_only=True); rowsx = list(wbx['变更申请明细'].iter_rows(values_only=True)); os.remove(fdx)
reg = openpyxl.load_workbook(REG, read_only=True)['0']; it = reg.iter_rows(values_only=True); next(it)
reg_attr = {str(r[3]).strip() for r in it if r[3]}
b1_del = [(i + 2, str(r[8]).strip()) for i, r in enumerate(rowsx[1:])
          if r[1] == 'L5新增' and str(r[8]).strip() in reg_attr and not WL.match(str(r[8]).strip())]
ap = [(int(re.match(r'行(\d+)', r[2]).group(1)), r[4]) for r in dr[1:] if r[0] == '附页·B1豁免清单']
rec('A5 附页 B1 行集 == 交付件 B1 实测集（独立回算）', '集合全等且 37/37', f'附页 {len(ap)}／实测 {len(b1_del)}；set相等={set(ap)==set(b1_del)}',
    'PASS' if set(ap) == set(b1_del) and len(ap) == 37 else 'FAIL', '交付件逐行 classify + 差异表附页比对')

# ---------- A6 沙箱全量重跑（R-U6②：生成数==在档数） ----------
sb = tempfile.mkdtemp(prefix='qc264_')
try:
    for rel, content in [
        (XLSX, gs(BASE_INPUT, XLSX)), (S5, gs(BASE_INPUT, S5)), (REG, gs(BASE_INPUT, REG)),
        (MD5LIST, gs(BASE_INPUT, MD5LIST)), (SCRIPT, gs(COMMIT, SCRIPT))]:
        p = os.path.join(sb, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(content)
    os.makedirs(os.path.join(sb, os.path.dirname(DIFF)), exist_ok=True)
    os.makedirs(os.path.join(sb, '03_审计'), exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(sb, SCRIPT)], capture_output=True, text=True, cwd=sb)
    gen = os.path.join(sb, DIFF)
    gmd5 = md5f(gen) if os.path.exists(gen) else 'MISSING'
    tail = [l for l in r.stdout.splitlines() if l.startswith('DONE')]
    rec('A6 沙箱全量重跑（修复后脚本 × 基线 6459c48 输入）', '差异表 md5=5798691d… · asserts FAIL=0 · exit=0',
        f'{tail[0] if tail else r.stdout.strip()[:80]} · md5={gmd5} · exit={r.returncode}',
        'PASS' if gmd5 == '5798691d2f52af24cb96e15e1be976da' and r.returncode == 0 and 'FAIL=0' in (tail[0] if tail else '') else 'FAIL',
        'R-U6② 生成式可复现在档差异表')
    cert_sb = os.path.join(sb, CERT)
    a19 = [c for c in csv.reader(open(cert_sb, encoding='utf-8-sig')) if c and c[0].startswith('A19')]
    rec('A6b 沙箱自证件 A19', 'PASS·附页B1 37行/去重37', '；'.join(a19[0]) if a19 else 'MISSING',
        'PASS' if a19 and a19[0][1] == 'PASS' else 'FAIL', '全量重跑路径触发 A19')

    # ---------- A7 no-op（现行件镜像） ----------
    sb2 = os.path.join(sb, 'noop');
    for rel in [XLSX, SCRIPT, DIFF, CERT, S5, REG, FIXREC, MD5LIST]:
        p = os.path.join(sb2, rel); os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copyfile(os.path.join(REPO, rel), p)
    before = {rel: md5f(os.path.join(sb2, rel)) for rel in [XLSX, DIFF, CERT]}
    r2 = subprocess.run([sys.executable, os.path.join(sb2, SCRIPT)], capture_output=True, text=True, cwd=sb2)
    after = {rel: md5f(os.path.join(sb2, rel)) for rel in [XLSX, DIFF, CERT]}
    noop = 'IDEMPOTENT-NOOP' in r2.stdout
    rec('A7 no-op：现行件镜像重跑', 'IDEMPOTENT-NOOP·exit=0·三件 md5 不变',
        f'noop={noop}·exit={r2.returncode}·md5不变={before==after}',
        'PASS' if noop and r2.returncode == 0 and before == after else 'FAIL', 'A16 幂等守卫')
finally:
    shutil.rmtree(sb, ignore_errors=True)

# ---------- A8 台账 ----------
parent_led = gs(f'{COMMIT}^', LEDGER).decode('utf-8-sig').splitlines(True)
commit_led = gs(COMMIT, LEDGER).decode('utf-8-sig').splitlines(True)
def row_of(lines, key):
    m = [l for l in lines if l.startswith(key + ',')]
    return m[0] if m else ''
s901, s902, s903p, s903c, s904 = row_of(commit_led,'S9-01'), row_of(commit_led,'S9-02'), row_of(parent_led,'S9-03'), row_of(commit_led,'S9-03'), row_of(commit_led,'S9-04')
ok8 = (len(commit_led) == len(parent_led) + 1 and 'CLOSED' in s901 and 'CLOSED' in s902
       and bool(s904) and s903p == s903c and '7710352' in s901 and '7710352' in s902)
rec('A8 台账 S9 销项（R-U20）', '总行 23→24·S9-01/02 CLOSED·S9-04 新增·S9-03 逐字未动',
    f'行 {len(parent_led)}→{len(commit_led)}·S9-03字节相等={s903p==s903c}·S9-04存在={bool(s904)}', 'PASS' if ok8 else 'FAIL', '父版/本版逐行比对')

# ---------- R1 C-2 归属核验（登记项，非本单改动） ----------
import glob
hit_files = []
for p in glob.glob('03_审计/qc复算_*.py'):
    t = open(p, encoding='utf-8', errors='ignore').read()
    if re.search(r'\)\s*==\s*\(134,\s*77,\s*28\)', t):
        hit_files.append(p)
rec('R1 C-2 硬编码 134 的实际归属', '登记项：指出文件', f'{hit_files}',
    'REGISTER', '派单 C 指向 qc复算_MUL-243_7710352_增量_…，实测该件 B-22 为动态 len(diff_base)-1；硬编码 134 在 f85806e 版'
                '（qc复算_MUL-243_f85806e_qc-auditor.py:330），且该件读工作树 DIFF，修复后复跑将 FAIL——转 QC 席随收口轮，不属本单')

# ---------- 写记录 ----------
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['检查项', '期望', '实测', '结论', '依据']); w.writerows(rows_out)

fails = [r for r in rows_out if r[3] == 'FAIL']
print(f'QC264 DONE checks={len(rows_out)} PASS={sum(1 for r in rows_out if r[3]=="PASS")} REGISTER={sum(1 for r in rows_out if r[3]=="REGISTER")} FAIL={len(fails)}')
for r in fails: print('FAIL:', r)
for r in rows_out: print('｜'.join(r))
