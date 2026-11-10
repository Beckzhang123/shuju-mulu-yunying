#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 S7 增量复检（qc-auditor）— 645020a → df2ccbe

裁定范围＝增量面（已 PASS 的机械/语义面按 E11 不重检）：
  D1 五件零变动件逐件字节比对（零旁损证明）
  D2 视图1 delta 逐行 diff（恰 3 处：L5 行 / 括注 / §六.3）
  D3 自证件五列契约 + A24b 落盘 + 期望列可判定
  D4 脚本断言面：条数不减、条件不弱化（仅 A24b 同义改写）
  D5 修订版幂等：独立 worktree 重跑 == 提交字节
  D6 patch 独立复现：git apply 到 645020a 后 == df2ccbe 三件

用法：python3 qc_MUL-216_增量复检_df2ccbe.py [--root] [--base] [--rev] [--patch]
输出：03_审计/抽检记录_MUL-216_S7_df2ccbe_增量.csv（脚本现写，禁手填）
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--base', default='645020a')
ap.add_argument('--rev', default='df2ccbe')
ap.add_argument('--patch', default='')
ARGS = ap.parse_args()
ROOT, BASE, REV = ARGS.root, ARGS.base, ARGS.rev
BATCH = '20261109_第2.1批_零售ISP挂载'
OUT = os.path.join(ROOT, '03_审计', f'抽检记录_MUL-216_S7_{REV}_增量.csv')

rows = []


def rec(item, verdict, evidence):
    rows.append(dict(检查项=item, 结论=verdict, 回源证据=evidence))


def blob(rev, path):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{path}'],
                          capture_output=True, check=True).stdout


def md5(b):
    return hashlib.md5(b).hexdigest()


# ── D1 五件零变动（零旁损证明）────────────────────────────��
ZERO_FILES = ['产物/S7_挂载方案.csv', '产物/S7_挂载方案_三档.xlsx',
              '产物/S7_视图2_L4×物理表明细.csv', '产物/S7_挂载目录输入.csv',
              '产物/S7_挂载目录输入_字段信息.csv']
d1 = []
for f in ZERO_FILES:
    a, b = md5(blob(BASE, f'{BATCH}/{f}')), md5(blob(REV, f'{BATCH}/{f}'))
    d1.append((f, a[:8], b[:8], a == b))
rec('D1 五件零变动件 645020a vs df2ccbe 逐件字节比对',
    'PASS' if all(x[3] for x in d1) else 'FAIL',
    '／'.join(f'{x[0].split("/")[-1]}={x[1]}→{x[2]}' for x in d1))

# ── D2 视图1 delta：只应有 3 处（L5 行 / 括注 / §六.3）──────
diff = subprocess.run(['git', '-C', ROOT, 'diff', '-U0', BASE, REV, '--',
                       f'{BATCH}/产物/S7_视图1_目录全景.md'],
                      capture_output=True, text=True, check=True).stdout
plus = [l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
minus = [l[1:] for l in diff.splitlines() if l.startswith('-') and not l.startswith('---')]
touched = {'L5 行': any('L5 逻辑属性' in l for l in plus + minus),
           '括注': any('口径括注' in l or '本批 L5 交付' in l for l in plus + minus),
           '§六.3': any('S6 三项不一致' in l for l in plus + minus)}
unexpected = [l for l in plus + minus
              if not any(x in l for x in ('L5 逻辑属性', '口径括注', '本批 L5 交付', 'S6 三项不一致'))]
rec('D2 视图1 delta 范围（应仅 3 处，其余零改）',
    'PASS' if all(touched.values()) and not unexpected else 'FAIL',
    f'增行 {len(plus)}／删行 {len(minus)}／命中区块 {[k for k, v in touched.items() if v]}'
    f'／越界改动 {len(unexpected)} {unexpected[:2]}')

# ── D3 自证件五列契约 ──────────────────────────────────────
se = pd.read_csv(os.path.join(ROOT, '03_审计', '_tmp_se.csv')) if False else \
    pd.read_csv(__import__('io').BytesIO(blob(REV, f'{BATCH}/审计/S7_自证件.csv')),
                dtype=str, keep_default_na=False)
COLS5 = ['编号', '断言', '期望', '结论', '实测']
n_pass = int((se['结论'] == 'PASS').sum())
bad_exp = [r['编号'] for _, r in se.iterrows()
           if r['结论'] == 'PASS'
           and (not str(r['期望']).strip() or str(r['期望']).strip() in ('通过', '符合规范', '全绿'))]
has_a24b = 'A24b' in ','.join(se['编号'].astype(str))
# 编号唯一性只对 PASS/FAIL 断言生效；INFO-* 是分组标号（INFO-md5 天然重复 6 行）
assert_ids = se.loc[se['结论'].isin(['PASS', 'FAIL']), '编号']
dup = [k for k, v in assert_ids.value_counts().items() if v > 1]
rec('D3 自证件五列契约 + A24b 落盘 + 期望列可判定（总纲 §3/§3.2）',
    'PASS' if (list(se.columns) == COLS5 and n_pass == 31 and not bad_exp
               and has_a24b and not dup) else 'FAIL',
    f'列={list(se.columns)}／PASS {n_pass}／A24b={has_a24b}／期望无效行 {len(bad_exp)}'
    f'／重复编号 {dup}')

# ── D4 脚本断言面：条数不减、条件不弱化 ────────────────────
def task_conds(src):
    return {m.group(1).split(' ')[0]: m.group(2).strip()
            for m in re.finditer(r"task\(\s*f?'([^']+)',\s*(.+?),\s*\n?\s*f?'", src, re.S)}


old_src = blob(BASE, f'{BATCH}/审计/S7_执行脚本.py').decode('utf-8')
new_src = blob(REV, f'{BATCH}/审计/S7_执行脚本.py').decode('utf-8')
a, b = task_conds(old_src), task_conds(new_src)
changed = sorted(k for k in set(a) & set(b) if a[k] != b[k])
dropped = sorted(set(a) - set(b))
added = sorted(set(b) - set(a))
inj_old = len(re.findall(r"task\('[^']*注入", old_src))
inj_new = len(re.findall(r"task\('[^']*注入", new_src))
# 唯一允许的条件改写：A24b all(...) → len(_badf)==0（同义）
allowed = changed == ['A24b'] and 'len(_badf) == 0' in b.get('A24b', '')
rec('D4 脚本断言面：条数不减／条件不弱化／注入反例数不减',
    'PASS' if (not dropped and not added and allowed
               and inj_new >= inj_old and len(b) >= len(a)) else 'FAIL',
    f'旧 {len(a)} 条→新 {len(b)} 条／删除 {dropped}／新增 {added}'
    f'／条件变更 {changed}（{b.get("A24b","")[:34]}）／注入 {inj_old}→{inj_new}')

# ── D5 修订版幂等（独立 worktree 重跑 == 提交）───────────────
SIX = ZERO_FILES + ['产物/S7_视图1_目录全景.md']
WT = '/tmp/qc216b'
d5 = []
for f in SIX:
    p = os.path.join(WT, BATCH, f)
    if not os.path.exists(p):
        d5.append((f, '缺', '缺', False))
        continue
    a2 = md5(open(p, 'rb').read())
    b2 = md5(blob(REV, f'{BATCH}/{f}'))
    d5.append((f, a2[:8], b2[:8], a2 == b2))
se_p = os.path.join(WT, BATCH, '审计/S7_自证件.csv')
se_ok = os.path.exists(se_p) and md5(open(se_p, 'rb').read()) == md5(blob(REV, f'{BATCH}/审计/S7_自证件.csv'))
rec('D5 修订版幂等：独立 worktree 重跑六件+自证件 == 提交字节',
    'PASS' if all(x[3] for x in d5) and se_ok else 'FAIL',
    f'六件一致 {sum(1 for x in d5 if x[3])}/6／自证件一致 {se_ok}'
    + ('' if all(x[3] for x in d5) else f'／不符 {[x[0] for x in d5 if not x[3]]}'))

# ── D6 patch 独立复现（容器无关取证）──────────────────────
if ARGS.patch and os.path.exists(ARGS.patch):
    WT2 = '/tmp/qc_patch'
    three = ['产物/S7_视图1_目录全景.md', '审计/S7_执行脚本.py', '审计/S7_自证件.csv']
    d6 = [(f,
           md5(open(os.path.join(WT2, BATCH, f), 'rb').read())[:8] if os.path.exists(os.path.join(WT2, BATCH, f)) else '缺',
           md5(blob(REV, f'{BATCH}/{f}'))[:8])
          for f in three]
    ok6 = all(x[1] == x[2] for x in d6)
    rec('D6 patch 独立复现：git apply 到 645020a 后三件 == df2ccbe',
        'PASS' if ok6 else 'FAIL',
        f'patch {os.path.basename(ARGS.patch)} {os.path.getsize(ARGS.patch)}B'
        f'／三件比对 {[(x[0].split("/")[-1], x[1], x[2]) for x in d6]}')

# ── D7 交付件新 md5（修订版口径）───────────────────────────
rec('D7 修订版落盘 md5（交付评论声明值）', 'INFO',
    '／'.join(f'{f.split("/")[-1]}={md5(blob(REV, f"{BATCH}/{f}"))[:8]}' for f in SIX)
    + f'／自证件={md5(blob(REV, f"{BATCH}/审计/S7_自证件.csv"))[:8]}')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'增量复检 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:52]}")
    if r['结论'] == 'FAIL':
        print(f'        {r["回源证据"]}')
sys.exit(1 if n_fail else 0)
