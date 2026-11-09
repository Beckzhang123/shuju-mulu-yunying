#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-167 R-U4 外部变异测试 · 钉 commit 083089f

不看执行席自评，自己造沙箱、造变异，看自证断言是否真翻红（可失败性）。
可复跑：
    python3 20261109_第2.3批_跨域挂载/审计/qc变异_MUL-167_083089f.py

原理：从 git 对象重建 083089f 的执行现场 → 逐条打补丁（变异）→ 重跑 → 读自证件结论列。
  正向变异（M*）：篡改"事实" → 对应断言必须 FAIL（否则该断言恒真）；
  反向变异（N*）：把"注入条款"改成 no-op → 对应断言必须 FAIL（否则注入条款不承重）。
"""
import csv, os, shutil, subprocess, sys, tempfile

REPO = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True,
                      check=True).stdout.strip()
BATCH = '20261109_第2.3批_跨域挂载'
COMMIT = '083089f'


def sh(*args, cwd=REPO):
    r = subprocess.run(args, capture_output=True, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f'失败 {args}: {r.stderr.decode()[:400]}')
    return r.stdout


def build_sandbox(root):
    d = os.path.join(root, BATCH)
    for sub in ('输入', '产物', '审计'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    os.makedirs(os.path.join(root, '04_知识'), exist_ok=True)
    files = ['输入/需要挂载的表20261109_第2.3批.xlsx', '输入/参考_第二批切片_S1存档.csv',
             '输入/参考_第二批切片_S0表级.csv', '审计/S1_执行脚本.py', '审计/S1_机械面检查.py']
    for rel in files:
        open(os.path.join(d, rel), 'wb').write(sh('git', 'show', f'{COMMIT}:{BATCH}/{rel}'))
    # 依赖：目录 xlsx + 词根词典（工作区同一路径，只读拷贝）
    shutil.copy(os.path.join(REPO, '04_知识', '业务数据目录_混合20261103.xlsx'),
                os.path.join(root, '04_知识', '业务数据目录_混合20261103.xlsx'))
    shutil.copytree(os.path.join(REPO, '04_知识', '词根词典'), os.path.join(root, '04_知识', '词根词典'))
    return d


MUTS = [
    # id, 说明, 期望翻红的断言, old, new
    ('M1', 'A14 目录三段键面清空（事实失真）', 'A14',
     "inj_key14 = sorted(cat_keys3)[0]", "cat_keys3 = set()\ninj_key14 = 'zzz|zzz|zzz'"),
    ('M2', 'A15 把 71 行留痕串洗掉（事实失真）', 'A15',
     "            note = '源注释可疑(含英文列名残留,原值保真不改写,交S2/S3复核)'",
     "            note = '已清洗(英文列名残留)'"),
    ('M3', 'A10 给一行补全值加尾随空白（事实失真）', 'A10',
     "o_nb = out.loc[m_nb.values, '字段中名'].fillna('')",
     "out.loc[out.index[0], '字段中名'] = out.loc[out.index[0], '字段中名'] + ' '\n"
     "o_nb = out.loc[m_nb.values, '字段中名'].fillna('')"),
    ('M4', 'A14 可评测计数偏移 1（事实失真）', 'A14',
     "n_eval = int(blank_db.isin(batch_dbs & cat_db).sum())",
     "n_eval = int(blank_db.isin(batch_dbs & cat_db).sum()) - 1"),
    ('M5', 'A13 注入 1 行表级名不一致', 'A13',
     "mismatch = [f'{db}/{tb}' for db, tb in tl_out[['数据库名', '表名']].itertuples(index=False)",
     "tl_out.loc[tl_out.index[0], '表中文名'] += 'X'\n"
     "mismatch = [f'{db}/{tb}' for db, tb in tl_out[['数据库名', '表名']].itertuples(index=False)"),
    ('N1', 'A14 注入条款 no-op（不混入真键）', 'A14',
     "inj_hit14 = {k for k in (k_blank | {inj_key14}) if k.lower() in cat_keys3}",
     "inj_hit14 = {k for k in k_blank if k.lower() in cat_keys3}"),
    ('N2', 'A10 注入条款 no-op（不加空白）', 'A10',
     "bad10 = out.copy(); bad10.loc[inj_i10, '字段中名'] = bad10.at[inj_i10, '字段中名'] + ' '",
     "bad10 = out.copy()"),
    ('N3', 'A15 注入条款 no-op（不清备注）', 'A15',
     "bad15 = out.copy(); bad15.loc[trap_idx[0], '备注'] = ''", "bad15 = out.copy()"),
]


def run_mut(root, mid, old, new):
    d = build_sandbox(root)
    p = os.path.join(d, '审计', 'S1_执行脚本.py')
    src = open(p, encoding='utf-8').read()
    if old not in src:
        return 'PATTERN_NOT_FOUND', {}
    open(p, 'w', encoding='utf-8').write(src.replace(old, new, 1))
    subprocess.run([sys.executable, p], capture_output=True)
    aud = os.path.join(d, '审计', 'S1_自证件_快速版.csv')
    concl = {}
    if os.path.exists(aud):
        for row in csv.DictReader(open(aud, encoding='utf-8-sig')):
            concl[row['断言ID']] = (row['结论'], row['实测'])
    shutil.rmtree(root)
    return 'OK', concl


def main():
    bad = 0
    print('=' * 78)
    print('MUL-167 R-U4 外部变异测试 @ 083089f')
    print('=' * 78)
    for mid, desc, target, old, new in MUTS:
        root = tempfile.mkdtemp(prefix=f'qc167mut_{mid}_')
        status, concl = run_mut(root, mid, old, new)
        if status != 'OK':
            print(f'  [{mid}] {desc} → {status}')
            bad += 1
            continue
        verdict, meas = concl.get(target, ('<缺行>', ''))
        red = verdict == 'FAIL'
        print(f'  [{"PASS" if red else "FAIL"}] {mid} {desc}')
        print(f'        期望 {target} 翻红 → 实测 {target}={verdict}')
        if red:
            print(f'        实测列: {meas[:150]}')
        else:
            bad += 1
    print('=' * 78)
    print(f'变异测试：{len(MUTS) - bad}/{len(MUTS)} 达到预期（不足即为断言恒真或注入不承重）')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
