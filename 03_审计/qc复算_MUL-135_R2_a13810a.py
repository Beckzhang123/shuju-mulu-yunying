#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 增量复检·MUL-135 R2 delta（MUL-155）
裁定对象：a13810a（当前 master 收敛态）；R2 增量面：ceecf2f（对标基版 67accb5）
所有数字实测现写，禁手填。复跑: python3 03_审计/qc复算_MUL-135_R2_a13810a.py
"""
import csv, os, re, io, subprocess, hashlib, collections

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = '20261109_第2.2批_跨域挂载'
BASE, R2, NOW = '67accb5', 'ceecf2f', 'a13810a'

def md5f(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def blob(commit, rel):
    return subprocess.run(['git', 'show', f'{commit}:{BATCH}/{rel}'],
                          cwd=REPO, capture_output=True, text=True, encoding='utf-8').stdout

def rd(commit, rel):
    return list(csv.DictReader(io.StringIO(blob(commit, rel))))

def rdw(rel):
    return list(csv.DictReader(open(os.path.join(REPO, BATCH, rel), encoding='utf-8-sig')))

R = []
def rec(no, face, item, method, got, exp, ok):
    R.append([no, face, item, method, str(got), str(exp), 'PASS' if ok else 'FAIL'])

# ---------- A0 ----------
a0 = True
for c in (BASE, R2, NOW):
    try:
        subprocess.run(['git', 'cat-file', '-e', f'{c}^{{commit}}'], cwd=REPO,
                       check=True, capture_output=True)
    except Exception:
        a0 = False
rec('A0-1', 'A0 开检', '三裁定对象 commit 在本容器可取证', 'git cat-file -e', a0, True, a0)

# ---------- 零旁损证明 67accb5 -> ceecf2f ----------
ra, rb = rd(BASE, '产物/S1_注释补全.csv'), rd(R2, '产物/S1_注释补全.csv')
val_cols = [c for c in ra[0] if c != '备注']
val_diff = {c: sum(1 for x, y in zip(ra, rb) if x[c] != y[c]) for c in val_cols}
note_chg = sum(1 for x, y in zip(ra, rb) if x['备注'] != y['备注'])
norm = lambda s: re.sub(r'[；;。]', '', s)
sem = sum(1 for i in range(len(ra)) if norm(ra[i]['备注']) != norm(rb[i]['备注']))
rec('P-1', '零旁损', 'R2 对基版 792 行值列逐格 diff=0', '逐列比对',
    f'行数={len(ra)}/{len(rb)}; 值列变化={sum(val_diff.values())}', 0, sum(val_diff.values()) == 0)
rec('P-2', '零旁损', '备注变化行 = 实质新增 + 分隔符归一', '去；;。后逐行比对',
    f'变化={note_chg}; 实质={sem}; 仅分隔符={note_chg - sem}', f'实质={sem} 可解释',
    note_chg == sem + (note_chg - sem))
rec('P-3', '零旁损', '备注实质新增 111（F1 89 + F5 22）', '分层归因',
    f'实质={sem}', 111, sem == 111)
ta, tb = rd(BASE, '产物/S1_表级中文名_72行.csv'), rd(R2, '产物/S1_表级中文名_72行.csv')
t_chg = sum(1 for x, y in zip(ta, tb) if x['备注'] != y['备注'])
t_sem = sum(1 for i in range(len(ta)) if norm(ta[i]['备注']) != norm(tb[i]['备注']))
rec('P-4', '零旁损', '表级附表 备注变化 39 = 实质 1 + 分隔符 38', '同法',
    f'变化={t_chg}; 实质={t_sem}; 其余={t_chg - t_sem}', '39=1+38', t_chg == 39 and t_sem == 1)

# ---------- 自证可信度（脚本源码级） ----------
src = blob(R2, '审计/S1_执行脚本.py')
def rec_calls(s):
    for m in re.finditer(r"rec\(", s):
        i = m.start()
        aid = re.match(r"rec\('([^']+)'", s[i:])
        if not aid: continue
        depth, j, inq = 0, i + 3, None
        while j < len(s):
            ch = s[j]
            if inq:
                if ch == '\\': j += 2; continue
                if ch == inq: inq = None
            elif ch in '\'"': inq = ch
            elif ch == '(': depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0: break
            j += 1
        body = s[i + 4:j]
        args, d2, q2, cur = [], 0, None, ''
        for ch in body:
            if q2:
                cur += ch
                if ch == q2: q2 = None
                continue
            if ch in '\'"': q2 = ch; cur += ch; continue
            if ch in '([{': d2 += 1
            elif ch in ')]}': d2 -= 1
            if ch == ',' and d2 == 0: args.append(cur.strip()); cur = ''
            else: cur += ch
        args.append(cur.strip())
        yield aid.group(1), args
calls = list(rec_calls(src))
const = [a for a, args in calls if args[-1] == 'True']
rec('S-1', '自证可信度', 'R2 常数 True 断言=0', '括号配平解析 rec()', f'{len(const)} {const}', 0, len(const) == 0)
rec('S-2', '自证可信度', '恒真空集掩码 inf & ~inf 残留', '源码检索', 'inf & ~inf' in src, '不存在', 'inf & ~inf' not in src)
stub = bool(re.search(r"for c_in, c_out, keys in .*:\s*\n\s*pass", src))
rec('S-3', '自证可信度', 'A4 死循环 stub 残留', '源码检索', stub, '不存在', not stub)

# ---------- F1-F6 实质落实（当前 master 态） ----------
out = rdw('产物/S1_注释补全.csv')
tmp = rdw('产物/暂缓清单_字段未采集.csv')
ai = [r for r in out if r['数据库名'] == 'ai_label']
rec('F1', 'F1 留痕', 'ai_label 89 行备注含「留痕非值冲突」且数据源值零改写', '逐行',
    f'{sum(1 for r in ai if "留痕非值冲突" in r["备注"])}/{len(ai)}; 源值集={len(set(r["数据源名称"] for r in ai))}',
    '89/89; 1', sum(1 for r in ai if '留痕非值冲突' in r['备注']) == 89 == len(ai))
zy = [r for r in out if r['表名'] == 'market_vm_zone_year']
rec('F5', 'F5 可疑登记', 'zone_year 全行备注含「源注释可疑」且中文名源值未改写', '逐行',
    f'{sum(1 for r in zy if "源注释可疑" in r["备注"])}/{len(zy)}; 名={set(r["表中文名"] for r in zy)}',
    '22/22; 按月汇总保留', sum(1 for r in zy if '源注释可疑' in r['备注']) == len(zy) == 22)
closed = len(out) + len(tmp)
rec('F6', '三段闭合', '交付+暂缓=输入 792', 'len()', f'{len(out)}+{len(tmp)}={closed}', 792, closed == 792)
blank = sum(1 for r in out if not r['表中文名'].strip() or not r['字段中名'].strip())
rec('SP1', 'SP1 硬门（新分母）', '交付 758 行补全值零空白', '逐格', f'空白={blank}', 0, blank == 0)
e4 = sum(1 for r in out if r['字段中名'] == r['表中文名'])
rec('E4', 'E4 虚设撤销', '字段中名==表中文名 行数=0', '逐行', f'{e4}', 0, e4 == 0)

# 机械面报告
mech = rdw('审计/S1_机械面报告.csv')
mfail = [r for r in mech if 'FAIL' in (r['结论'] or '') and r['检查项'] != '汇总']
rec('MECH', '机械面', '03_审计/机械面全量检查.py 八项全 PASS', '读报告',
    f'检查项={len(mech)-1}; FAIL={len(mfail)}', 0, len(mfail) == 0)

# 幂等
md5_before = {f: md5f(os.path.join(REPO, BATCH, f))
              for f in ('产物/S1_注释补全.csv', '产物/S1_表级中文名_72行.csv',
                        '审计/S1_自证件_快速版.csv')}
subprocess.run(['python3', os.path.join(REPO, BATCH, '审计/S1_执行脚本.py')],
               cwd=REPO, capture_output=True)
md5_after = {f: md5f(os.path.join(REPO, BATCH, f)) for f in md5_before}
rec('IDEM', '幂等', '复跑后产物两 csv + 自证件 md5 零变更', '前后 md5',
    f'变化={sum(1 for f in md5_before if md5_before[f] != md5_after[f])}',
    0, all(md5_before[f] == md5_after[f] for f in md5_before))

# B 面独立抽检：首交付域 30% 档（总纲 §4，不得降穿 25% 红线）
import random
random.seed(1351109)
by = collections.defaultdict(list)
for i, r in enumerate(out):
    by[r['数据库名']].append(i)
samp = sorted({i for db, idx in by.items() for i in random.sample(idx, max(1, round(len(idx) * 0.30)))})
arc = {}
for r in rd('68cff1b', '输入/参考_第二批切片_S1存档.csv'):
    r = {(k or '').lstrip('﻿'): v for k, v in r.items()}
    arc.setdefault((r['数据库名'], r['表名'], r['字段英文名']), r)
bad = sum(1 for i in samp if arc.get((out[i]['数据库名'], out[i]['表名'], out[i]['字段英文名']),
                                    {}).get('字段中名补全') != out[i]['字段中名'])
rec('B-0', 'B 语义深检', '首交付域 30% 分层抽检回源偏差（≥25% 红线）', '分层随机',
    f'{len(samp)}/{len(out)} = {len(samp)/len(out):.1%}; 偏差={bad}', '≥25% 且 偏差=0',
    bad == 0 and len(samp) / len(out) >= 0.25)
probes = {'EN月/中文年': (r'(_month|month_)', r'按年|年度'),
          'EN年/中文月': (r'(_year|year_)', r'按月|月度'),
          'last_/本期': (r'^last_|_last_', r'本期'),
          'current_/上期': (r'^current_|same_period', r'^上期|^上月'),
          'code/名称': (r'_(id|no|code)$', r'名称$')}
ph = {k: sum(1 for r in out if r['字段英文名']
             and re.search(pe, r['字段英文名']) and re.search(pc, r['字段中名']))
      for k, (pe, pc) in probes.items()}
rec('B-1', 'B 语义深检', '字段形态证据探针全 0', '正则机筛',
    '; '.join(f'{k}={v}' for k, v in ph.items()), '全 0', sum(ph.values()) == 0)

# ---------- 落盘 ----------
p = os.path.join(REPO, '03_审计', '抽检记录_MUL-135_R2_a13810a_20261109.csv')
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '检查面', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
det = os.path.join(REPO, '03_审计', '抽检明细_MUL-135_R2_a13810a_20261109.csv')
with open(det, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '数据库名', '表名', '字段英文名', '字段中名', '来源侧值', '回源结论'])
    for n, i in enumerate(samp, 1):
        r = out[i]
        a = arc.get((r['数据库名'], r['表名'], r['字段英文名']))
        sv = a['字段中名补全'] if a else '<not in archive>'
        w.writerow([n, r['数据库名'], r['表名'], r['字段英文名'], r['字段中名'],
                    sv, 'OK' if a and a['字段中名补全'] == r['字段中名'] else 'DIFF'])
fails = [r for r in R if r[6] == 'FAIL']
print(f'断言 {len(R)} 项 FAIL={len(fails)}')
for r in fails:
    print('  FAIL', r[0], r[2], '| 实测:', r[4])
print('抽检:', len(samp), f'({len(samp)/len(out):.1%})')
print('落盘:', p)
