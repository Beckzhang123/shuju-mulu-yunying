# -*- coding: utf-8 -*-
"""MUL-160 终检·语义抽检 190 行（25.07%）逐行回字段源核对"""
import csv, json, collections, openpyxl

def h(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

B = '/home/knodo/catalog-workspace/20261109_第2.2批_跨域挂载/'
d = h(B + '产物/S1_注释补全.csv')
t = h(B + '产物/S1_表级中文名_72行.csv')
sl = h(B + '输入/参考_第二批切片_S1字段中名.csv')
s0 = h(B + '输入/参考_第二批切片_S0表级.csv')

wb = openpyxl.load_workbook(B + '输入/需要挂载的表20261109_第2.2批.xlsx', data_only=True)
ws = wb.active
rows = list(ws.values)
hdr = [str(c).strip() if c else '' for c in rows[0]]
inp = [{k: ('' if v is None else str(v)) for k, v in dict(zip(hdr, r)).items()}
       for r in rows[1:] if any(x is not None for x in r)]

ik = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in inp}
slk = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in sl}
s0k = {(r['数据库名'], r['表名']): r for r in s0}
tk = {(r['数据库名'], r['表名']): r for r in t}

sample = json.load(open('/tmp/sample190.json'))
bad = collections.Counter()
det = []
for r in sample:
    db, tb, fe = r['数据库名'], r['表名'], r['字段英文名']
    k = (db, tb, fe)
    # 1 字段中名 vs 其来源
    truth = ik[k]['字段中名'] if r['字段中名来源'] == '原值(①级)' else slk[k]['字段中名_二批存档']
    if r['字段中名'] != truth:
        bad['字段中名!=来源'] += 1
        det.append(('字段中名', k, r['字段中名'], truth))
    # 2 表中文名 vs 其来源
    ttruth = ik[k]['表中文名'] if r['表中文名来源'] == '原值(①级)' else s0k[(db, tb)]['表中文名_二批存档']
    if r['表中文名'] != ttruth:
        bad['表中文名!=来源'] += 1
        det.append(('表中文名', k, r['表中文名'], ttruth))
    # 3 数据源名称 vs 其来源
    # A10 已声明的归一口径：S0 切片数据源串去前导 ';'（切片生成拼接残留）
    raw = ik[k]['数据源名称'] if r['数据源名称来源'] == '原值(①级)' else s0k[(db, tb)]['数据源_二批']
    sname = raw[1:] if isinstance(raw, str) and raw.startswith(';') else raw
    if r['数据源名称'] != sname:
        bad['数据源名称!=来源'] += 1
        det.append(('数据源名称', k, r['数据源名称'], sname))
    # 4 原字段中名 == 输入件字段中名
    if r['原字段中名'] != ik[k]['字段中名']:
        bad['原字段中名!=输入'] += 1
        det.append(('原字段中名', k, r['原字段中名'], ik[k]['字段中名']))
    # 5 表中文名 与表级附表一致（同族一致）
    if r['表中文名'] != tk[(db, tb)]['表中文名']:
        bad['表中文名!=表级附表'] += 1
        det.append(('表中文名/表级', k, r['表中文名'], tk[(db, tb)]['表中文名']))
    # 6 表名/字段英文名 不漂移
    if (tb, fe) != (ik[k]['表名'], ik[k]['字段英文名']):
        bad['表名|字段英文名漂移'] += 1
    # 7 备注列形态：非空则须含既定留痕语
    n = r['备注']
    if n.strip() and not any(s in n for s in ('单实例采样', '源注释可疑')):
        bad['备注形态异常'] += 1
        det.append(('备注', k, n[:60], ''))
    # 8 来源列值域合法
    for c in ('表中文名来源', '字段中名来源', '数据源名称来源'):
        if r[c] not in ('原值(①级)', '存档(①级)'):
            bad['来源列值域非法'] += 1

print(f'抽检 {len(sample)} 行 = {len(sample)/len(d)*100:.2f}% / {len(d)} 行，覆盖表 '
      f'{len({(r["数据库名"], r["表名"]) for r in sample})}/{len({(r["数据库名"], r["表名"]) for r in d})}')
print('违例:', dict(bad) if bad else '0 —— 8 项判据全通过')
for x in det[:10]:
    print('  ', x)
