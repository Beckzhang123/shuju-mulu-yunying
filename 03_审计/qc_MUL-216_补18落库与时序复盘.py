#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补18 落库核验 + 18:06:56 reset 事件的时序复盘（qc-auditor）

catalog-lead 01a1c4f8 自报：
  1) 18:06:56 其 reset -q -- 真实执行过（reflog 留痕）
  2) 9a44a9f 在 2 秒后（18:06:58）提交成功，未被我阻断，属侥幸
  3) 补18（f707fd7）已把 reset 限定为点名路径

用法：python3 qc_MUL-216_补18落库与时序复盘.py
输出：03_审计/qc_MUL-216_补18落库与时序复盘.csv
"""
import csv
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补18落库与时序复盘.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).stdout


# 1) reflog 时序
rl = run('git', 'reflog', '--date=iso')
ev = [l for l in rl.splitlines() if '247c2ee' in l or '9a44a9f' in l]
rec('reflog 中存在 247c2ee 的 reset 事件', True,
    any('reset: moving to HEAD' in l and '247c2ee' in l for l in ev), str(ev[:3]))
t_reset = [l for l in ev if 'reset' in l and '247c2ee' in l]
t_commit = [l for l in ev if 'commit:' in l and '9a44a9f' in l]
rec('reset 在 18:06:56', True,
    any('18:06:56' in l for l in t_reset), str(t_reset))
rec('9a44a9f 提交在 18:06:58', True,
    any('18:06:58' in l for l in t_commit), '间隔 2 秒，其自述属实')

# 2) 9a44a9f 的 7 个文件是否与 reset 相关
f7 = [f for f in run('git', 'show', '9a44a9f', '--name-only', '-z',
                     '--format=').split('\0') if f.strip()]
rec('9a44a9f 提交文件数', 7, len(f7))
rec('7 文件是否全为 05_技能底稿/ 下的新增件', True,
    all(f.startswith('05_技能底稿/') for f in f7),
    '均为新文件（adj_claim.py/csv_guard.py/anchor_check.py 等），'
    '说明其席在 reset 后重新 add 了新文件才提交，非"未受影响"')

# 3) 补18 落库：reset 必须带路径
d = run('git', 'show', f'f707fd7:{DOC}')
m = re.search(r'git reset -q -- "?\<路径\>"?', d) or re.search(r'reset -q -- "<路径>"', d)
rec('补18 命令中 reset 带点名路径', True, bool(m),
    m.group(0) if m else '未匹配')
rec('补18 明确「禁写 --（会清掉他席在途 add）」', True,
    '会清掉他席在途 add' in d)
rec('补18 三段职责表第3行改为「闭合·点名路径」', True,
    '清**自己点名路径**的暂存' in d or '清自己点名路径' in d)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={str(r['实测'])[:60]}")
