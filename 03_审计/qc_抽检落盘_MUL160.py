# -*- coding: utf-8 -*-
"""MUL-160 终检·抽检记录落盘（脚本实测现写，禁手填）"""
import csv, json, hashlib, openpyxl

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

FN = '字段中名'
FE = '字段英文名'
sample = json.load(open('/tmp/sample190.json'))
out = []
for r in sample:
    db, tb, fe = r['数据库名'], r['表名'], r[FE]
    k = (db, tb, fe)
    f_truth = ik[k][FN] if r['字段中名来源'] == '原值(①级)' else slk[k]['字段中名_二批存档']
    t_truth = ik[k]['表中文名'] if r['表中文名来源'] == '原值(①级)' else s0k[(db, tb)]['表中文名_二批存档']
    raw = ik[k]['数据源名称'] if r['数据源名称来源'] == '原值(①级)' else s0k[(db, tb)]['数据源_二批']
    s_truth = raw[1:] if isinstance(raw, str) and raw.startswith(';') else raw
    ok_t = r['表中文名'] == t_truth and r['表中文名'] == tk[(db, tb)]['表中文名']
    ok_f = r[FN] == f_truth
    ok_s = r['数据源名称'] == s_truth
    ok_o = r['原字段中名'] == ik[k][FN]
    note = r['备注']
    ok_n = (not note.strip()) or ('单实例采样' in note) or ('源注释可疑' in note)
    ok_v = all(r[c] in ('原值(①级)', '存档(①级)')
               for c in ('表中文名来源', '字段中名来源', '数据源名称来源'))
    out.append([db, tb, fe, r['表中文名'], r[FN], r['数据源类型'], r['数据源名称'],
                r['表中文名来源'], r['字段中名来源'], r['数据源名称来源'],
                '是' if ok_t else '否', '是' if ok_f else '否', '是' if ok_s else '否',
                '是' if ok_o else '否', '是' if ok_n else '否', '是' if ok_v else '否',
                'PASS' if (ok_t and ok_f and ok_s and ok_o and ok_n and ok_v) else 'FAIL'])

with open('qc_抽检记录_MUL160_HEAD.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['数据库名', '表名', FE, '表中文名', FN, '数据源类型', '数据源名称',
                '表中文名来源', '字段中名来源', '数据源名称来源',
                '表中文名==来源且==表级附表', '字段中名==来源', '数据源名称==来源(A10去前导;)',
                '原字段中名==输入', '备注留痕形态', '来源列值域合法', '结论'])
    w.writerows(out)

nfail = sum(1 for r in out if r[-1] == 'FAIL')
print(f'抽检 {len(out)} 行 FAIL={nfail} 覆盖表 {len({(r[0], r[1]) for r in out})}')
print('md5', hashlib.md5(open('qc_抽检记录_MUL160_HEAD.csv', 'rb').read()).hexdigest()[:8])
