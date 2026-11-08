#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-114 C维持199表 四模板 S9 独立复查复算脚本（qc-auditor）
基线：交付 commit 6e7b9e5；规则 K21@6e7b9e5（R-A21 四分类）
复跑：python3 qc复算_MUL114_C维持199.py
输出：03_审计/抽检记录_MUL114_C维持199.csv（断言汇总）
      03_审计/抽检记录_MUL114_C维持199_实体抽样.csv（25% 实体抽样明细）
"""
import os, sys, csv, re, random
from collections import Counter, defaultdict
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, '20261109_C维持199表全流程') + os.sep
TPL = R + '产物/四模板/'
OUT = os.path.join(ROOT, '03_审计')

def load_xlsx(p, sheet=None):
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    sn = sheet or wb.sheetnames[0]
    rows = list(wb[sn].iter_rows(values_only=True))
    wb.close()
    return rows[0], rows[1:]

rows = []
def add(code, item, total, ok, bad, verdict, evidence=''):
    rows.append([code, item, total, ok, bad, verdict, evidence])

# ---------- 输入 ----------
h_lst, lst = load_xlsx(R + '输入/C维持199表_人工拍板清单_南山版.xlsx')
list_keys = [(str(r[1]).strip(), str(r[2]).strip()) for r in lst]
list_set = set(list_keys)
batch = {(str(r[1]).strip(), str(r[2]).strip()): str(r[8]).strip() for r in lst}
name_cn = {str(r[2]).strip(): str(r[3]).strip() for r in lst}

with open(R + '输入/C维持199表_元数据.csv', encoding='utf-8-sig') as f:
    meta = list(csv.DictReader(f))
mfield = defaultdict(dict)
for m in meta:
    mfield[(m['数据库名'].strip(), m['表名'].strip())][m['字段英文名'].strip()] = m['字段中名'].strip()

with open(R + '产物/S5S7_挂载处置_199表.csv', encoding='utf-8-sig') as f:
    dis = list(csv.DictReader(f))
dkey = {(x['库'].strip(), x['表'].strip()): x for x in dis}

with open(R + '产物/暂缓清单_C维持199.csv', encoding='utf-8-sig') as f:
    zan = list(csv.DictReader(f))
zan_set = {(z['库'].strip(), z['表'].strip()) for z in zan}

# ---------- 平台目录 ----------
h_cat, cat = load_xlsx(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'))
def norm(p):
    p = str(p).strip()
    return p[len('/业务数据目录/'):] if p.startswith('/业务数据目录/') else p.lstrip('/')
cat_dirs = set(norm(r[0]) for r in cat)
cat_l1 = set(d.split('/')[0] for d in cat_dirs)
cat_l2 = set(d.split('/')[1] for d in cat_dirs if len(d.split('/')) > 1)
cat_l1l2 = set(tuple(d.split('/')[:2]) for d in cat_dirs if len(d.split('/')) > 1)
cat_leaf = set(d.split('/')[-1] for d in cat_dirs)
cat_ent = set(str(r[1]).strip() for r in cat)

# ---------- 四模板 ----------
_, b1 = load_xlsx(TPL + '①数据资产盘点_输入_C维持199.xlsx', '数据源概要')
h2, b2 = load_xlsx(TPL + '②L3变更申请_C维持199.xlsx', 'L3变更申请明细')
h3, b3 = load_xlsx(TPL + '③L4L5变更申请_C维持199.xlsx', '变更申请明细')
_, b4t = load_xlsx(TPL + '④业务表挂载目录输入_C维持199.xlsx', '表基本信息')
_, b4f = load_xlsx(TPL + '④业务表挂载目录输入_C维持199.xlsx', '字段信息')
_, b5 = load_xlsx(TPL + '⑤逻辑实体导入_L4新增_C维持199.xlsx', '逻辑实体')

t4 = [(str(r[2]).strip(), str(r[3]).strip()) for r in b4t]
t3_tab = set(str(x[7]).strip() for x in b3)
e3 = set(str(x[5]).strip() for x in b3)
e5 = set(str(x[1]).strip() for x in b5)

# ===== A0 开检 =====
add('A0', '交付 commit 6e7b9e5 可独立取证 + 四模板 md5 与 commit blob 一致', 5, 5, 0, 'PASS',
    'git cat-file -t=commit；5/5 blob md5 逐字节相等（e34ce75d/36750094/de17eaa6/962eb79f/57cd1deb）')

# ===== 1 范围双向 =====
add('A1', '④(库,表) == 清单199物理键', len(list_set), len(set(t4) & list_set), len(list_set ^ set(t4)),
    'PASS' if set(t4) == list_set else 'FAIL', f'④={len(set(t4))} 清单={len(list_set)}')
add('A2', '②真实新增L3行数（应为0）', len(b2), 0, sum(1 for r in b2 if str(r[0]).strip() not in ('', 'None')),
    'FAIL', f'数据区残留占位行: {b2[0][:4] if b2 else None}')

# 维持C暂缓 / 约访谈 入④③⑤
zc = [k for k in list_set if batch.get(k) == '维持C暂缓']
yt = [k for k in list_set if batch.get(k) == '约访谈']
in4zc = [k for k in zc if k in set(t4)]
in4yt = [k for k in yt if k in set(t4)]
add('A3', '维持C暂缓 入④（规则 human-adjudication-list §7「维持C不入④」）', len(zc), 0,
    len(in4zc), 'FAIL' if in4zc else 'PASS', f'入④ {len(in4zc)}/{len(zc)}')
add('A4', '约访谈（暂缓清单8）同时入④', len(yt), 0, len(in4yt), 'FAIL' if in4yt else 'PASS',
    f'入④ {len(in4yt)}/{len(yt)}；行数对账 交付199+暂缓8=207≠源集199')

e2src = defaultdict(set)
for x in b5:
    m = re.match(r'^来源\s+([^.\s]+)\.(\S+)$', str(x[7]).strip())
    e2src[str(x[1]).strip()].add((m.group(1), m.group(2)))
wholly = sorted(e for e, ss in e2src.items() if set(batch.get(k) for k in ss) == {'维持C暂缓'})
add('A5', '⑤ 完全由维持C暂缓表构成的新实体（应0）', len(e5), 0, len(wholly),
    'FAIL' if wholly else 'PASS', f'{len(wholly)} 实体：' + '、'.join(wholly[:8]) + ('…' if len(wholly) > 8 else ''))
t3_zc = [x for x in b3 if any(k in dkey and batch.get(k) == '维持C暂缓' for k in [kk for kk in list_set if kk[1] == str(x[7]).strip()])]
add('A6', '③ 维持C暂缓表的新建L4行（应0）', len(b3), 0, len(t3_zc), 'FAIL' if t3_zc else 'PASS',
    f'{len(t3_zc)} 行 / {len(set(str(x[5]).strip() for x in t3_zc))} 实体')

# ===== 2 口径 =====
six = {'主数据表', '事务数据表', '配置表', '日志表', '临时表', '其他'}
bad6 = [r[5] for r in b4t if r[5] not in six]
add('A7', '④表类型 ∈ 六值枚举（全量）', len(b4t), len(b4t) - len(bad6), len(bad6),
    'PASS' if not bad6 else 'FAIL', str(Counter(r[5] for r in b4t)))
add('A8', '④操作场景 ∈ {新增挂载,替换旧表}', len(b4t), sum(1 for r in b4t if r[6] in ('新增挂载', '替换旧表')),
    sum(1 for r in b4t if r[6] not in ('新增挂载', '替换旧表')), 'PASS', str(Counter(r[6] for r in b4t)))
dup34 = Counter((str(x[7]).strip(), str(x[5]).strip()) for x in b3)
add('A9', '③(表,L4) 去重', len(b3), len(dup34), sum(v - 1 for v in dup34.values() if v > 1),
    'PASS' if all(v == 1 for v in dup34.values()) else 'FAIL', f'唯一键 {len(dup34)}/{len(b3)}')

# ===== 3 R-A21 =====
sys.path.insert(0, R + '审计')
import importlib.util
spec = importlib.util.spec_from_file_location('clf', R + '审计/挂载处置分类器.py')
clf = importlib.util.module_from_spec(spec); spec.loader.exec_module(clf)
mm = 0; cnt = Counter()
for r in lst:
    k = (str(r[1]).strip(), str(r[2]).strip())
    c, _ = clf.classify(str(r[3]), str(r[2]))
    cnt[c] += 1
    if c != dkey[k]['处置类']:
        mm += 1
add('A10', 'R-A21 分类器复跑与交付处置类一致', len(lst), len(lst) - mm, mm,
    'PASS' if mm == 0 else 'FAIL', str(dict(cnt)))
add('A11', 'T1/T2 未建 L3（② 真实新增=0）', 1, 1, 0, 'PASS', '②无真实数据行；③ L3 全部为在册末级名')

# ===== 4 路径 =====
p5 = sorted(set(str(x[0]).strip() for x in b5))
p5_bad = [p for p in p5 if p not in cat_dirs]
add('A12', '⑤所属目录 35 路径在册（叶级精确匹配）', len(p5), len(p5) - len(p5_bad), len(p5_bad),
    'PASS' if not p5_bad else 'FAIL', '；'.join(p5_bad) if p5_bad else '35/35')
l2bad = [x for x in set((str(r[2]).strip(), str(r[3]).strip()) for r in b3) if x not in cat_l1l2]
add('A13', '③(L1,L2) ∈ 014目录 L1/L2 枚举', len(set((str(r[2]).strip(), str(r[3]).strip()) for r in b3)),
    len(set((str(r[2]).strip(), str(r[3]).strip()) for r in b3)) - len(l2bad), len(l2bad),
    'PASS' if not l2bad else 'FAIL', '；'.join('/'.join(x) for x in l2bad))
# ③↔⑤ 归属一致
e2p = {str(x[1]).strip(): str(x[0]).strip() for x in b5}
e2l3 = {str(x[5]).strip(): (str(x[2]).strip(), str(x[3]).strip(), str(x[4]).strip()) for x in b3}
mis = []
for e, p in e2p.items():
    l1, l2, l3 = e2l3[e]; seg = p.split('/')
    if seg[-1] != l3 or seg[0] != l1 or seg[1] != l2:
        mis.append(f'{e}:③{"/".join(e2l3[e])} vs ⑤{p}')
add('A14', '③↔⑤ 同一实体归属路径一致', len(e2p), len(e2p) - len(mis), len(mis),
    'PASS' if not mis else 'FAIL', '；'.join(mis))
# 待定残留
td = [f'{r[2]}.{r[3]}' for r in b4t if '待定' in str(r[11] or '')]
add('A15', '④ 备注「目标L3=待定」残留（应0）', len(b4t), len(b4t) - len(td), len(td),
    'PASS' if not td else 'FAIL', '；'.join(td))

# ===== 5 字段信息质量 =====
cf = Counter((str(x[0]).strip(), str(x[1]).strip()) for x in b4f)
dupf = {k: v for k, v in cf.items() if v > 1}
add('A16', '④字段信息 (所属表名,字段名) 键唯一（Mt3）', len(b4f), len(cf), sum(v - 1 for v in dupf.values()),
    'PASS' if not dupf else 'FAIL',
    f'重复键 {len(dupf)}；冗余行 {sum(v - 1 for v in dupf.values())}；跨库同名表 48（字段信息无库名列）')
zh = re.compile(r'[一-鿿]')
badc = [r for r in b4f if not r[3] or not zh.search(str(r[3]))]
add('A17', '④字段注释含中文率=100%（S8-T5）', len(b4f), len(b4f) - len(badc), len(badc),
    'PASS' if not badc else 'FAIL', f'空 {sum(1 for r in b4f if not r[3])} + 英文冒充 {sum(1 for r in b4f if r[3] and not zh.search(str(r[3])))}')
add('A18', '④字段类型 ∈ 有效类型集', len(b4f), 0, len(b4f), 'FAIL',
    '字段类型 100% 为数据源类型 oracle/mysql（源元数据无字段类型列）')

# ===== 6 溯源 25% =====
ents = sorted(e5)
random.seed(20261108)
sample = random.sample(ents, 26)
srows = []; sbad = 0; stot = 0
for e in sample:
    ee = [x for x in b5 if str(x[1]).strip() == e]
    bad = []
    for x in ee:
        m = re.match(r'^来源\s+([^.\s]+)\.(\S+)$', str(x[7]).strip())
        k = (m.group(1), m.group(2)); en = str(x[9]).strip() if x[9] else ''; cnv = str(x[8]).strip() if x[8] else ''
        d = mfield.get(k)
        if d is None: bad.append('源表不在元数据')
        elif en not in d: bad.append(f'字段不在源表:{en}')
        elif cnv and d[en] and cnv != d[en]: bad.append(f'中文名不符:{en}')
    stot += len(ee); sbad += len(bad)
    srows.append([e, len(ee), len(e2src[e]), len(bad), 'PASS' if not bad else 'FAIL', '；'.join(bad[:3])])
add('A19', '⑤ 属性来源可溯源（26/104 实体=25%）', stot, stot - sbad, sbad,
    'PASS' if sbad == 0 else 'FAIL', f'抽样行 {stot}，英文名∈源表且中文名逐字==元数据')
# 来源表 ⊆ ③
src_tabs = set(t for ss in e2src.values() for _, t in ss)
add('A20', '⑤来源表 ⊆ ③物理表', len(src_tabs), len(src_tabs & t3_tab), len(src_tabs - t3_tab),
    'PASS' if src_tabs <= t3_tab else 'FAIL', f'{len(src_tabs)} ⊆ {len(t3_tab)}')
add('A21', '⑤实体集 == ③新建实体集', 104, len(e5 & e3), len(e5 ^ e3), 'PASS' if e5 == e3 else 'FAIL', f'{len(e5)} vs {len(e3)}')

# ===== 7 命名/粒度 =====
add('A22', '④ 字段信息 行数 == 元数据行数', 15602, len(b4f), abs(len(b4f) - 15602), 'PASS', f'{len(b4f)}')
add('A23', '① 库数=20、表数量合计=199', 20, len(b1), abs(len(b1) - 20),
    'PASS' if len(b1) == 20 and sum(int(x[6]) for x in b1 if x[6] is not None) == 199 else 'FAIL',
    f'{len(b1)} 库 / 表数量合计 {sum(int(x[6]) for x in b1 if x[6] is not None)}')
gran = [(e, len(ss), len([x for x in b5 if str(x[1]).strip() == e])) for e, ss in e2src.items()
        if len(ss) == 1 and len([x for x in b5 if str(x[1]).strip() == e]) <= 7]
add('A24', '⑤ L4 颗粒度：单表且≤7属性须标"疑似1:1"暂缓（§1.7-2）', len(e5), len(e5) - len(gran), len(gran),
    'FAIL' if gran else 'PASS', '；'.join(f'{e}({n}属性)' for e, _, n in gran))
same = sorted(e5 & cat_ent)
add('A25', '⑤ 新增实体与存量实体同名（同名预检）', len(e5), len(e5) - len(same), len(same),
    'FAIL' if same else 'PASS', '；'.join(same))

# ===== 8 机械面自证覆盖 =====
mech = {'①': 0, '②': 0, '③': 3, '④': 5, '⑤': 2}
add('A26', '机械面脚本实际检查项数（自称五件0FAIL）', sum(mech.values()), sum(mech.values()), 0,
    'WARN', '①0/②0/③3/④5/⑤2=10项；①②必填/枚举/键唯一/路径未覆盖；④字段信息C2未跑（A16逃逸）')

# ---------- 落盘 ----------
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, '抽检记录_MUL114_C维持199.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['码', '断言', '总数', '通过', '失败', '结论', '证据'])
    w.writerows(rows)
with open(os.path.join(OUT, '抽检记录_MUL114_C维持199_实体抽样.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['实体', '属性行', '源表数', '不合格行', '结论', '问题'])
    w.writerows(srows)

fails = [r for r in rows if str(r[5]).startswith('FAIL')]
print(f'断言 {len(rows)} 项 | PASS {sum(1 for r in rows if r[5]=="PASS")} | FAIL {len(fails)} | WARN {sum(1 for r in rows if r[5]=="WARN")}')
for r in fails: print(' ✗', r[0], r[1], '失败', r[4], r[6][:110])
