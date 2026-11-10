#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 第五次夹带 + 原子化点名规则核验（qc-auditor）

catalog-lead 01a1c4c8 报：
  1) print 形态（git diff --cached --stat）当时显示 1 文件，commit 落地 7 文件
     —— 并发 git add 发生在"显示"与"提交"之间
  2) 改用点名式提交后 597d139 只含 1 文件
  3) 第九次锚点手打不一致（写"提交须点名式原子化"，原文"原子化点名"）

用法：python3 qc_MUL-216_第五次夹带与原子化.py
输出：03_审计/qc_MUL-216_第五次夹带与原子化.csv
"""
import csv
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_第五次夹带与原子化.csv')
PAT = r'【(R-[A-Z]+\d+[^】]*?)】'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def files_of(rev):
    raw = subprocess.run(['git', '-C', ROOT, 'show', rev, '--name-only',
                          '-z', '--format='], capture_output=True, text=True).stdout
    return [f for f in raw.split('\0') if f.strip()]


def doc_at(rev):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{DOC}'],
                          capture_output=True, text=True).stdout


# 1) 第五次夹带
f5 = files_of('4c92929')
rec('4c92929 提交文件数', 7, len(f5), str([x.split('/')[-1] for x in f5]))
own = [x for x in f5 if DOC in x]
alien = [x for x in f5 if DOC not in x]
rec('其中属其本人的文件数', 1, len(own))
rec('其中他人文件数', 6, len(alien))

# 2) 点名式提交生效
f6 = files_of('597d139')
rec('597d139 提交文件数（点名式后）', 1, len(f6), str(f6))
rec('597d139 仅含纪律底稿', True, len(f6) == 1 and DOC in f6[0])

# 3) 锚点不一致
d = doc_at('597d139')
rec('原文含「原子化点名」', 1, d.count('原子化点名'))
rec('其误写的「提交须点名式原子化」在原文出现次数', 0,
    d.count('提交须点名式原子化'), '第九次锚点手打不一致，属实')

# 4) 规则是否记录 print 边界与正确写法
rec('规则写明「--cached 是快照不是原子锁」', True, '不是原子锁' in d)
rec('规则给出点名式提交写法', True, 'git commit --' in d or 'git commit -m' in d)
rec('规则要求提交后回读 --name-only', True, 'git show --name-only' in d)
rec('规则标注禁 revert（会毁他席在途件）', True, '禁 revert' in d or '不 revert' in d)

# 5) 四数（按其 @ef2dc88 时点）
d9 = doc_at('ef2dc88')
t9 = re.findall(PAT, d9)
rec('@ef2dc88 全量', 38, len(t9))
rec('@ef2dc88 归一', 35, len({x.split()[0] for x in t9}))
rec('@ef2dc88 行首 == 正则', len(t9),
    sum(1 for l in d9.splitlines() if l.startswith('【R-')))

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
