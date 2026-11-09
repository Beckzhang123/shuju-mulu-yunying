#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-147 S2片3 QC 机械面＋全局一致性复核（脚本实测现写，禁手填报数）
裁定对象 commit=46ef293；规则版本 K16@f47abfc / R-A 集 @ff50a2a / skill table-profile
"""
import csv, pickle, re, collections, hashlib, subprocess, itertools, os

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
PROD = f'{TASK}/产物/S2_表画像_片3.csv'
OUT = f'{ROOT}/03_审计/抽检记录_MUL-147_机械面_46ef293_20261109.csv'
COMMIT = '46ef293'
DBS = ['outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db', 'scs_tds', 'oauth_center', 'ai']

import openpyxl
ws = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)['Sheet1']
SRC = collections.defaultdict(list)
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[6] in DBS:
        SRC[(r[6], r[0])].append((str(r[2] or ''), str(r[3] or ''), str(r[5] or ''), str(r[1] or '')))

rows = list(csv.DictReader(open(PROD, encoding='utf-8-sig')))
IDX = {(r['数据库名'], r['表英文名称']): r for r in rows}
ARC = {}
for r in csv.DictReader(open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')):
    k = (r['数据库名'], r['表名'])
    if k in SRC:
        ARC[k] = r

R = []


def add(no, layer, item, method, got, exp, ok, ev=''):
    R.append([no, layer, item, method, str(got), str(exp), 'PASS' if ok else 'FAIL', ev])


# ---------- A0 开检 ----------
try:
    subprocess.run(['git', 'cat-file', '-e', f'{COMMIT}^{{commit}}'], cwd=ROOT, check=True,
                   capture_output=True)
    add('A0-1', 'A0 开检断言', '交付 commit 本容器可独立取证', f'git cat-file -e {COMMIT}', True, True, True)
except Exception:
    add('A0-1', 'A0 开检断言', '交付 commit 本容器可独立取证', f'git cat-file -e {COMMIT}', False, True, False)

CLAIM = {f'{TASK}/产物/S2_表画像_片3.csv': 'd3aa0ba64ec7e48a369a3a2849aaa8d7',
         f'{TASK}/审计/S2_自证件_片3.csv': '5b2ef33a4a868997009c08edafb34fd4',
         f'{TASK}/审计/S2_差异对账_片3.csv': 'ba016841df2deb72a874d4765149db88',
         f'{TASK}/审计/S2_族内观察_片3.csv': '691e4e7118b7ee1fa2fddbb12d8489e4'}
# 以 commit blob 取证（工作区可能被并行运行重跑改写，A0 纪律：只认 commit）
bad = []
for p, m in CLAIM.items():
    rel = os.path.relpath(p, ROOT)
    blob = subprocess.run(['git', 'show', f'{COMMIT}:{rel}'], cwd=ROOT, capture_output=True).stdout
    if hashlib.md5(blob).hexdigest() != m:
        bad.append(rel)
add('A0-2', 'A0 开检断言', '4 件产物 md5 与交付评论清单回读一致（commit blob 口径）', 'git show 46ef293:<path> | md5',
    len(bad) == 0, True, not bad, '' if not bad else str(bad))

# ---------- A 机械项 ----------
add('A1', 'A 机械项', '画像行数 == 53', 'len(rows)', len(rows), 53, len(rows) == 53)
TEN = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
       '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
hdr = list(rows[0].keys())
add('A2', 'A 机械项', 'skill 十列列头逐字且居前 10 位', 'hdr[:10]==TEN', hdr[:10] == TEN, True, hdr[:10] == TEN)

empty = [(h, i) for i, r in enumerate(rows, 2) for h in hdr if not (r[h] or '').strip()]
add('A3', 'A 机械项', '十七列零空值', '逐列逐行判空', len(empty), 0, len(empty) == 0, str(empty[:3]))

dup = [k for k, v in collections.Counter((r['数据库名'], r['表英文名称']) for r in rows).items() if v > 1]
add('A4', 'A 机械项', '物理键唯一（库+表名）', 'Counter 重复键', len(dup), 0, len(dup) == 0, str(dup))

add('A5', 'A 机械项', '表集合 == 输入切片 53 表（双向）', 'set diff 双向', len(SRC), len(rows),
    set(SRC) == set(IDX), f'missing={set(SRC)-set(IDX)} extra={set(IDX)-set(SRC)}')

nf = [k for k in SRC if int(IDX[k]['字段数']) != len(SRC[k])]
add('A6', 'A 机械项', '字段数逐表 == 源 xlsx', '逐表 len', len(nf), 0, len(nf) == 0, str(nf[:3]))
add('A7', 'A 机械项', '字段数合计 == 734', 'sum(字段数)', sum(int(r['字段数']) for r in rows), 734,
    sum(int(r['字段数']) for r in rows) == 734)

cnbad = [k for k in SRC if IDX[k]['表中文名称'] != SRC[k][0][3]]
dsbad = [k for k in SRC if IDX[k]['数据源名称'] != SRC[k][0][2]]
add('A8', 'A 机械项', '表中文名逐字 == 源（零改写）', '逐表比对', len(cnbad), 0, len(cnbad) == 0, str(cnbad[:3]))
add('A9', 'A 机械项', '数据源名逐字 == 源（零改写）', '逐表比对', len(dsbad), 0, len(dsbad) == 0, str(dsbad[:3]))

mutex = [k for k, r in IDX.items() if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
add('A10', 'A 机械项', '非业务表=是 ⇔ BI=无（技术实现表）双向互斥', '逐行异或', len(mutex), 0, len(mutex) == 0, str(mutex[:3]))

tpl = [k for k, r in IDX.items() if r['一句话业务场景'].startswith('业务人员在系统功能中查看并维护')]
add('A11', 'A 机械项', '场景句模板首串命中 == 0', 'startswith', len(tpl), 0, len(tpl) == 0)

SENT = re.compile(r'^(.+?)在(.+?)下(.+?)，用于(.+)$')
WL = set('商品管理员 补货专员 电商运营专员 营销运营专员 仓管员 调货专员 联盟运营专员 报关专员 商品企划专员 '
         '内容运营专员 核价专员 品牌管理员 商品数据管理员 库存管理员 库管员 财务专员 售后客服 物流专员 '
         '会员运营专员 商家运营专员 数据分析专员 品类运营专员 质检专员 采购专员 库存分析专员 结算专员 '
         '订单管理员 店铺店长 销售分析专员 培训管理员 商品主管'.split()) | {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
ssub = [k for k, r in IDX.items() if not SENT.match(r['一句话业务场景'])
        or SENT.match(r['一句话业务场景']).group(1) not in WL]
add('A12', 'A 机械项', '场景句句式＋主语白名单合规（53/53）', '正则+白名单', len(ssub), 0, len(ssub) == 0, str(ssub[:3]))

ex = [k for k, r in IDX.items() if r['终裁处置'] == 'EXCLUDE']
exbad = [k for k in ex if not IDX[k]['排除理由'].strip() or '不适用' in IDX[k]['排除理由']]
add('A13', 'A 机械项', 'EXCLUDE 行排除理由非空率 100%', '逐行非空+非占位', f'{len(ex)-len(exbad)}/{len(ex)}', '100%', not exbad)

# ---------- 判定可复现（R1-R3） ----------
import importlib.util
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
RA21 = load(f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py', 'ra21')
RA19 = load(f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py', 'ra19')
m21 = [k for k, r in IDX.items() if RA21.classify(r['表中文名称'], k[1])[0] != r['处置类(R-A21)']]
m19 = []
for k, r in IDX.items():
    j = RA19.judge(r['表中文名称'], k[1], [b for a, b, *_ in SRC[k]])
    if j[0] != r['非业务判定(R-A19)'] or j[1] != r['判据层']:
        m19.append(k)
add('A14', 'A 机械项', '处置类(R-A21) == 分类器复跑值', 'RA21.classify 逐行', len(m21), 0, len(m21) == 0, str(m21[:3]))
add('A15', 'A 机械项', '非业务判定(R-A19)/判据层 == 分类器复跑值（字段中文名口径）', 'RA19.judge 逐行', len(m19), 0, len(m19) == 0, str(m19[:3]))

# ---------- C 全局一致性 ----------
def a34(a21, a19):
    if a21 == 'EXCLUDE' and a19 == '业务表': return 'NORMAL'
    if a21 == 'NORMAL' and a19 == '非业务表': return 'NORMAL'
    if a21 == 'NORMAL' and a19 == '报告数据表(T1)': return 'T1'
    return a21

d34 = [k for k, r in IDX.items() if a34(r['处置类(R-A21)'], r['非业务判定(R-A19)']) != r['终裁处置']]
add('C1', 'C 全局一致性', '终裁处置 == R-A34 仲裁表复算值（@ff50a2a）', '逐行 R-A34 复算', len(d34), 0, len(d34) == 0,
    ' / '.join(f'{k[0]}.{k[1]}({IDX[k]["处置类(R-A21)"]}+{IDX[k]["非业务判定(R-A19)"]}→{IDX[k]["终裁处置"]})' for k in d34))

# V16 同构对
byC = collections.defaultdict(list)
for k, v in SRC.items():
    byC[v[0][3].strip()].append(k)
v16 = []
for cn, ks in byC.items():
    if len(ks) < 2: continue
    f = {k: frozenset(a for a, *_ in SRC[k]) for k in ks}
    for a, b in itertools.combinations(ks, 2):
        if f[a] == f[b]:
            root = lambda s: re.sub(r'[（(].*?[)）]', '', s).strip()
            if (IDX[a]['是否非业务表'] != IDX[b]['是否非业务表']
                    or root(IDX[a]['所属BI业务项']) != root(IDX[b]['所属BI业务项'])):
                v16.append((a, b, IDX[a]['是否非业务表'], IDX[b]['是否非业务表'],
                            IDX[a]['所属BI业务项'], IDX[b]['所属BI业务项']))
add('C2', 'C 全局一致性', 'V16 同构对「是否非业务表」＋BI 根名统一（skill §8 断言6）', '逐对字段集相等→比对两列',
    len(v16), 0, len(v16) == 0, str(v16))

v17 = collections.defaultdict(set)
for k, r in IDX.items():
    v17[(k[0], r['数据源名称'])].add(r['所属系统'])
v17bad = {k: v for k, v in v17.items() if len(v) > 1}
add('C3', 'C 全局一致性', 'V17（库,数据源）→所属系统单值（skill §8 断言7）', '分组 distinct', len(v17bad), 0, not v17bad, str(v17bad))

# T2 行 BI 保留情况 vs 第二批存档口径
t2 = [k for k, r in IDX.items() if r['终裁处置'] == 'T2']
t2blank = [k for k in t2 if IDX[k]['所属BI业务项'].startswith('无')]
arc2 = list(csv.DictReader(open(f'{ROOT}/20261109_第二批元数据剖析/产物/S2_表画像_终裁.csv', encoding='utf-8-sig')))
arc2t2 = [r for r in arc2 if r['终裁处置'] == 'T2']
arc2keep = sum(1 for r in arc2t2 if not r['所属BI业务项'].strip().startswith('无'))
add('C4', 'C 全局一致性', 'T2 行保留 BI 所述对象（对照第二批存档口径）', '本站 vs 第二批',
    f'{len(t2)-len(t2blank)}/{len(t2)} 保留', f'第二批 {arc2keep}/{len(arc2t2)} 保留',
    len(t2blank) == 0, '本站 T2 行 BI 全部填「无（技术实现表）」')

# ---------- 交付评论数字可复跑 ----------
arc_ex = [k for k in SRC if ARC[k]['终裁处置'] == 'EXCLUDE']
arc_ex_overturned = [k for k in arc_ex if IDX[k]['终裁处置'] != 'EXCLUDE']
bizmap = {'业务表': '否', '非业务表': '是', '报告数据表(T1)': '否'}
flip = [k for k in SRC if bizmap[ARC[k]['非业务判定(R-A19)']] != IDX[k]['是否非业务表']]
add('C5', 'C 全局一致性', '交付评论「推翻存档 4 项 EXCLUDE」可复跑', '存档 EXCLUDE 集合 ∩ 本站非 EXCLUDE',
    len(arc_ex_overturned), '（评论称 4）', len(arc_ex_overturned) == 4,
    f'存档 EXCLUDE {len(arc_ex)} 项全部维持；本站新增 EXCLUDE 1 项(tbl_platform_push_message)')
add('C6', 'C 全局一致性', '交付评论「5 项业务性翻判」可复跑', '存档 R-A19→本站 是否非业务表 比对',
    len(flip), '（评论称 5）', len(flip) == 5, f'实测 {len(flip)} 行：{[k[1] for k in flip]}')

# ---------- 自证件可失败性 ----------
asrt = open(f'{TASK}/审计/S2_断言_片3.py', encoding='utf-8').read()
hard = re.findall(r"chk\('(A\d+[a-z]?)',\s*'([^']+)',\s*True,", asrt)
add('B1', 'B 自证件可失败性', '自证件无恒真断言（chk(...,True,...)）', '正则扫描断言脚本', len(hard), 0,
    len(hard) == 0, str(hard))
has_v16 = ('V16' in asrt) or ('同构' in asrt)
add('B2', 'B 自证件可失败性', '自证件含 V16 同构对断言', '脚本含 V16/同构 关键字', has_v16, True, has_v16)

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '层面', '检查项', '方法', '实测', '期望', '结论', '证据/说明'])
    w.writerows(R)

print('written', OUT, 'rows', len(R))
print('md5', hashlib.md5(open(OUT, 'rb').read()).hexdigest())
print(collections.Counter(x[6] for x in R))
for x in R:
    if x[6] == 'FAIL':
        print('  FAIL', x[0], x[2], '｜实测=', x[4], '｜', x[7][:150])
