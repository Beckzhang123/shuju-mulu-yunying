# -*- coding: utf-8 -*-
"""MUL-101 对账复核脚本·2026-11-07
目的：对架构师回执 ARCH-20261107-01 的 §1 三处事实纠偏 + 成本口径做队长侧独立复算。
可复跑：在仓库根 /home/knodo/catalog-workspace 下执行 python3 本文件。
"""
import csv, re, collections, openpyxl

# ---------- 纠偏① T5 判据可达性（财务域 337 簇） ----------
p = re.compile(r'jac=([0-9.]+)/lcs=([0-9.]+)')
rows = list(csv.DictReader(open('20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv', encoding='utf-8-sig')))
col = '近邻Top3对照（含相似度与处置）'
never, top1_lcs, jac_max = 0, 0, 0.0
for r in rows:
    pairs = p.findall(r[col])[:3]
    if not pairs:
        continue
    vals = [max(float(a), float(b)) for a, b in pairs]
    if max(vals) < 0.45:
        never += 1
    j = [float(a) for a, b in pairs]; l = [float(b) for a, b in pairs]
    jac_max = max(jac_max, max(j))
    if l[0] >= j[0]:
        top1_lcs += 1
print('① 财务域 rows=%d | Top3全<0.45的行=%d | Top1由lcs决定=%d/%d | Top3中jac最大=%.3f'
      % (len(rows), never, top1_lcs, len(rows), jac_max))

w = openpyxl.load_workbook('04_知识/平台四目录/业务对象20261105.xlsx', read_only=True).worksheets[0]
names = [str(x[6]).strip() for x in list(w.iter_rows(values_only=True))[1:] if x and x[6]]
print('① L3总数=%d | ≤4字=%d(%.1f%%)' % (len(names),
      sum(1 for x in names if len(x) <= 4), 100 * sum(1 for x in names if len(x) <= 4) / len(names)))

# ---------- 纠偏③ 53 键口径 ----------
def keys(s):
    s = re.sub(r'^\s*\d+表[：:]\s*', '', str(s))
    return [x.strip() for x in re.split(r'[;；,，\n]', s) if x.strip()]

OBJ4 = {'财报', '费用部门', '内部组织', '财务成本核算信息'}
def stats(flt, label):
    rs = [r for r in rows if flt(r)]
    ks = [k for r in rs for k in keys(r['物理表（表名@库）'])]
    print('③ %-24s 簇=%d 键=%d 唯一表名=%d' % (label, len(rs), len(ks), len({k.split('@')[0] for k in ks})))
stats(lambda r: 'T2' in r['匹配通道'] and r['匹配结论L3对象'] in OBJ4, 'T2∧4宽L3')
stats(lambda r: r['匹配结论L3对象'] == '财报', '财报全通道')
obj_cnt = collections.Counter(r['匹配结论L3对象'] for r in rows)
print('③ 簇占比≥8%%的对象: %s' % {o: c for o, c in obj_cnt.most_common() if c >= 0.08 * len(rows)})

# ---------- 人工面勘误（247→36） ----------
susp = list(csv.DictReader(open('20261106_财务管理域全流程/产物/收官/暂缓清单_财务管理.csv', encoding='utf-8-sig')))
manual = [r for r in susp if r['原因分类'] == '人工档']
d4 = [r for r in manual if r['模板'] == '④业务表挂载目录输入']
x4 = [r for r in d4 if 'X' in r['原因'] or '非业务' in r['原因']]
by_t = collections.Counter(r['模板'] for r in manual)
print('② 人工档总数=%d | ④=%d(X非业务=%d, 真裁决=%d) | ③=%d | ⑤=%d | 真实人工面=%d'
      % (len(manual), len(d4), len(x4), len(d4) - len(x4),
         by_t.get('③L4L5变更申请', 0), by_t.get('⑤逻辑实体导入', 0),
         (len(d4) - len(x4)) + by_t.get('③L4L5变更申请', 0) + by_t.get('⑤逻辑实体导入', 0)))

# ---------- 成本口径（F5 周报） ----------
f5 = list(csv.DictReader(open('20261106_每周成本与用量报告/产物/F5周报_智能体维度_2026-11-06.csv', encoding='utf-8-sig')))
tot, nc, cr = {}, {}, {}
for r in f5:
    a = r['agent']; i, o, c = int(r['tokens_in']), int(r['tokens_out']), int(r['cache_read'])
    tot[a] = i + o + c; nc[a] = i + o; cr[a] = c
T, NC = sum(tot.values()), sum(nc.values())
print('② 总tokens=%.1fM cache_read占比=%.1f%% | qc全口径=%.2f%% qc非cache=%.1f%% | 非cache总=%.2fM'
      % (T / 1e6, 100 * sum(cr.values()) / T, 100 * tot['qc-auditor'] / T,
         100 * nc['qc-auditor'] / NC, NC / 1e6))

# ---------- C 档 lcs 护栏（代码证据，静态断言） ----------
src = open('20261106_C档表全流程重跑/审计/环节5_L3匹配_C档重跑_执行脚本.py', encoding='utf-8').read()
print('① C档脚本含len(seg)==j护栏: %s（缺失→尾部截断使lcs_cov可虚高至1.000）'
      % ('len(seg)==j' in src or 'len(a[i:i+j])==j' in src))

# ---------- R-N 规则读入面 ----------
import glob, os
hits = [f for f in glob.glob('05_技能底稿/skills/*/SKILL.md') + glob.glob('05_技能底稿/agents/*.md')
        if 'R-N' in open(f, encoding='utf-8').read()]
print('⑤ SKILL/指令含R-N引用: %d/%d %s（69ec2c5 起草两技能后新增；其余仍零命中→O5读入契约）'
      % (len(hits), len(glob.glob('05_技能底稿/skills/*/SKILL.md')) + len(glob.glob('05_技能底稿/agents/*.md')), hits))
