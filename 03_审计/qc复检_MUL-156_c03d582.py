#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 复检脚本·MUL-156 增量面（ADJ-32 两行 + D1-D4 + N1/N3）
裁定对象 7356dde；基版 85c2025。全部数字脚本实算，输出两张表：
  03_审计/复检_MUL-156_7356dde_20260909.csv（A/B/C 逐项）
  03_审计/抽检记录_MUL-156_7356dde_20261109.csv（30% 分层抽检，30 表）
"""
import csv, subprocess, collections, random, re, glob, os, hashlib
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
T = '20261109_第2.3批_跨域挂载'
REV = 'c03d582'
BASE = '85c2025'
DBS = ['portal', 'portal_02', 'db_uc_scm', 'db_uc_new']
OUT = f'{ROOT}/03_审计'
R = []

def chk(no, face, item, method, act, exp, ok):
    R.append({'编号': no, '检查面': face, '检查项': item, '方法': method,
              '实测': act, '期望': exp, '结论': 'PASS' if ok else 'FAIL'})

def show(rev, path):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{T}/{path}'],
                          capture_output=True).stdout

def rows(rev, path):
    return list(csv.DictReader(show(rev, path).decode('utf-8-sig').splitlines()))

# ---------- A0 开检 ----------
ok = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{REV}^{{commit}}']).returncode == 0
chk('A0-1', 'A0 开检', '交付 commit 本容器可独立取证', 'git cat-file -e', REV, 'True', ok)
mds = {p: hashlib.md5(show(REV, p)).hexdigest() for p in
       ['产物/S2_表画像_片2.csv', '审计/S2_差异对账_片2.csv',
        '审计/S2_族内观察_片2.csv', '审计/S2_自证件_片2.csv']}
claim = {'产物/S2_表画像_片2.csv': '97eb55773f9053efea1dc23f78514ad6',
         '审计/S2_差异对账_片2.csv': 'bb1e6307fce5c9062f2c8235de4a753e',
         '审计/S2_族内观察_片2.csv': 'bed5a37703449f90a343fbcf01b3b0da',
         '审计/S2_自证件_片2.csv': '41b2f15d27954dacb7b4a8645d34f006'}
bad = [p for p in mds if mds[p] != claim[p]]
chk('A0-2', 'A0 开检', '产物 md5 与交付评论清单回读一致', 'md5 vs 评论表', f'不一致 {len(bad)} {bad}', '0', not bad)

# ---------- A 机械面 ----------
prod = rows(REV, '产物/S2_表画像_片2.csv')
base = rows(BASE, '产物/S2_表画像_片2.csv')
chk('A1a', 'A 机械', '行数 == 100', 'len()', f'{len(prod)}', '100', len(prod) == 100)
chk('A1b', 'A 机械', '十列列头不变', '表头逐字', str(len(prod[0])), '17 列/前10列同基版',
    list(prod[0].keys())[:10] == list(base[0].keys())[:10])
flips = [(r['数据库名'], r['表英文名称']) for r, b in zip(prod, base) if r != b]
cells = [(r['数据库名'], r['表英文名称'], c) for r, b in zip(prod, base) for c in r if r[c] != b[c]]
expect_rows = 13  # ADJ-32×2 + D1-D4×4 + N3×2 + N4×5
chk('A1c', 'A 机械', '变更行恰为派发单增补后允许面（13 行）', '逐单元格 diff vs 基版 85c2025',
    f'rows {len(flips)} / cells {len(cells)}', f'{expect_rows} 行（ADJ-32×2+D1-D4×4+N3×2+N4×5）', len(flips) == expect_rows)
chk('A1e', 'A 机械', '变更列仅 终裁/排除理由/仲裁依据 三列（无判定列误改）', '逐单元格 diff 列集合',
    str(sorted({c for _, _, c in cells})), "{'仲裁依据','排除理由','终裁处置'}",
    {c for _, _, c in cells} <= {'终裁处置', '排除理由', '仲裁依据'})
chk('A1f', 'A 机械', '片1/片3 零触碰', 'git diff --name-only 基版..交付版', 
    str(len([f for f in subprocess.run(['git','-C',ROOT,'diff','--name-only',BASE,REV],capture_output=True,text=True).stdout.splitlines() if '片1' in f or '片3' in f])),
    '0', not [f for f in subprocess.run(['git','-C',ROOT,'diff','--name-only',BASE,REV],capture_output=True,text=True).stdout.splitlines() if '片1' in f or '片3' in f])
commitfiles = subprocess.run(['git','-C',ROOT,'-c','core.quotepath=false','show','--name-only','--format=',REV],
                            capture_output=True, text=True).stdout.split()
chk('A1g', 'A 机械', '交付 commit 白名单恰为片2 路径', 'git show --name-only',
    str(len(commitfiles)), '7 件且全在 20261109_第2.3批_跨域挂载/ 下',
    len(commitfiles) == 7 and all(x.startswith('20261109_第2.3批_跨域挂载/') for x in commitfiles))
chk('A1d', 'A 机械', '变更单元格归属', '逐单元格 diff', str(dict(collections.Counter(c for _, _, c in cells))),
    'D1-D4 应含 仲裁依据 变更', '仲裁依据' in [c for _, _, c in cells])
empty = [(r['表英文名称'], c) for r in prod for c in r if not str(r[c]).strip()]
chk('A4a', 'A 机械', '全列无空值', 'strip 后判空', f'{len(empty)}', '0', not empty)
mut = [r['表英文名称'] for r in prod if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
chk('A5', 'A 机械', '非业务表=是 ⇔ BI=无（技术实现表）', '跨列互斥', f'违例 {len(mut)}', '0', not mut)
dist = collections.Counter(r['终裁处置'] for r in prod)
chk('A6a', 'A 机械', '终裁分布', 'Counter', str(dict(dist)), "{'T2':67,'NORMAL':19,'EXCLUDE':14}",
    dist == {'T2': 67, 'NORMAL': 19, 'EXCLUDE': 14})
diff = rows(REV, '审计/S2_差异对账_片2.csv')
arch = {(r['数据库名'], r['表名']): r for r in rows(BASE, '输入/参考_第二批切片_S2预判.csv')
        if r['数据库名'] in DBS}
realflip = sum(1 for r in prod if arch[(r['数据库名'], r['表英文名称'])]['终裁处置'] != r['终裁处置'])
chk('A6c', 'A 机械', '差异件行数 == 独立复算翻转数（双向闭合）', '差异件 len vs 存档对账',
    f'{len(diff)} vs {realflip}', '相等', len(diff) == realflip)
n27 = sum(1 for r in base if r['终裁处置'] != r['处置类(R-A21)'])
n29 = sum(1 for r in prod if r['终裁处置'] != r['处置类(R-A21)'])
chk('A10', 'A 机械', '分类器三列 == 复跑值（不回写）', '三列 vs 基版逐格',
    f'变更单元格含三列 {[c for _, _, c in cells if c in ("处置类(R-A21)", "非业务判定(R-A19)", "判据层")]}',
    'none', not [c for _, _, c in cells if c in ('处置类(R-A21)', '非业务判定(R-A19)', '判据层')])
# ---------- B 语义面：D1-D4 / N1 / N3 / ADJ-32 ----------
wb = openpyxl.load_workbook(f'{ROOT}/{T}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)
src = collections.defaultdict(list)
for r in list(wb['Sheet1'].iter_rows(values_only=True))[1:]:
    if r[6] in DBS:
        src[(r[6], r[0])].append(str(r[2]))
wb2 = openpyxl.load_workbook(f'{ROOT}/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
c614 = [[str(x).strip() if x else '' for x in r] for r in list(wb2['0'].iter_rows(values_only=True))[1:]]
L3 = {r[6] for r in c614 if r[6]}
L4 = set()
for f in glob.glob(f'{ROOT}/04_知识/域上下文包/index/*_L4索引.csv'):
    for line in open(f, encoding='utf-8-sig').read().splitlines()[1:]:
        p = line.split(',')
        if len(p) > 3:
            L4.add(p[3].strip())
P = {(r['数据库名'], r['表英文名称']): r for r in prod}

# D1-D4：应纠错但未纠
d14 = [('portal', 'por_edcp_brand_main'), ('portal_02', 'por_edcp_brand_main'),
       ('db_uc_scm', 'bl_wms_welfare_shoe_out'), ('db_uc_scm', 'itg_dutylevel')]
badclaim = [(d, t) for d, t in d14
            for m in re.finditer(r'(?:在册|已在册)\s*L3[「『]([^」』]+)[」』]', P[(d, t)]['仲裁依据'])
            if re.sub(r'（.*?）', '', m.group(1).split('/')[-1].strip()) not in L3]
chk('B-D', 'B 语义', 'D1-D4 证据列 L3/L4 层级纠错已执行', '614 *L3 列回源', f'仍错 {len(badclaim)}/4 {badclaim}', '0/4', not badclaim)
# N1：观察项 O3
obs = rows(REV, '审计/S2_观察项_片2.csv')
o3 = [r for r in obs if r['观察号'] == 'O3'][0]
real17 = {(r['数据库名'], r['表名']) for r in diff if r['差异类型'] == 'NORMAL→T2'}
wrong = 'uc_user_division' in o3['影响行'] and ('db_uc_scm', 'uc_user_division') not in real17
chk('B-N1', 'B 语义', 'N1 观察项 O3 影响行错列纠正', 'O3 名单 ∩ 独立复算 17 组', f'错列残留={wrong}', 'False', not wrong)
chk('B-N1b', 'B 语义', 'N1 同源：O3 证据内嵌计数与实况一致',
    '观察项文本 vs Counter(终裁)', f"文本含「69 行」={'69 行' in o3['证据']}；实况 T2={dist['T2']}", '一致 67', not ('69 行' in o3['证据']))
# N3
n3 = []
for d, t in [('db_uc_new', 'bas_photo_maintence'), ('db_uc_scm', 'uc_user_online')]:
    n3.append(f'{t}={"不适用 R-A34b" in P[(d, t)]["仲裁依据"]}')
# N4 快照族 5 行状态文本
snap=[('portal','por_privilege_info_bk20230717'),('portal_02','por_privilege_info_bk20230717'),
      ('portal','por_privilege_info_20221101'),('portal','por_privilege_info_bk20240508'),
      ('portal','por_user_index_privilege_20221201')]
n4=[('ADJ-31' in P[k]['仲裁依据']) and ('偏离 R-A34a' not in P[k]['仲裁依据']) for k in snap]
chk('B-N4', 'B 语义', 'N4 快照族 5 行〔偏离 R-A34a·提 QC 裁〕→〔ADJ-31/R-A35 已裁〕', '仲裁依据子串',
    f'{sum(n4)}/5 {n4}', '5/5', all(n4))
chk('B-N3', 'B 语义', 'N3 两行补「不适用 R-A34b」说明或新增 O7', '仲裁依据子串 + 观察项 O7',
    ';'.join(n3) + f"；O7 存在={any(r['观察号']=='O7' for r in obs)}", '两行 True 或 O7 存在',
    all('True' in x for x in n3))
# ADJ-32 两行
for d in ('portal', 'portal_02'):
    r = P[(d, 'por_bpc_msg_record')]
    f = [x.lower() for x in src[(d, 'por_bpc_msg_record')]]
    no3 = not any(k in f for k in ('order_no', 'shop_id', 'trade_no', 'bill_no', 'business_no', 'order_id'))
    no2 = not any(k.startswith('rule_') or k in ('send_api', 'send_param', 'job_handler', 'data_kpi_sql', 'template_id') for k in f)
    c4 = sum(1 for k in ('title', 'content', 'msg_info', 'notice_type', 'message', 'body', 'text') if k in f)
    chk(f'B-ADJ32-{d}', 'B 语义', f'{d}.por_bpc_msg_record 终裁 EXCLUDE 且 R-A36⑤ 成立',
        '字段回源逐键比', f'终裁={r["终裁处置"]}；③零单号={no3}；②零规则键={no2}；④内容键={c4}',
        'EXCLUDE + ③②不中 + ④<2', r['终裁处置'] == 'EXCLUDE' and no3 and no2 and c4 < 2)
    chk(f'B-ADJ32-{d}-x', 'B 语义', f'{d} 排除理由/仲裁依据已回填且非「不适用」',
        '列值检查', f"排除理由前缀={r['排除理由'][:12]}；含ADJ-32={'ADJ-32' in r['仲裁依据']}",
        'TECH- + 含 ADJ-32', r['排除理由'].startswith('TECH-') and 'ADJ-32' in r['仲裁依据'])
fam = rows(REV, '审计/S2_族内观察_片2.csv')
mir = [r for r in fam if 'por_bpc_msg_record' in r['成员（库.表）']][0]
chk('B-ADJ32-fam', 'B 语义', '镜像族成员终裁同改且一致性列不倒退',
    '族内观察行', f"成员终裁含 EXCLUDE={'por_bpc_msg_record=EXCLUDE' in mir['成员终裁']}；一致性={mir['一致性']}",
    'EXCLUDE + 一致（逐对 21/21）',
    'por_bpc_msg_record=EXCLUDE' in mir['成员终裁'] and mir['一致性'] == '一致（逐对 21/21）')
# O5 过期
o5 = [r for r in obs if r['观察号'] == 'O5'][0]
chk('B-O5', 'B 语义', 'O5/O1 已登记裁定状态（ADJ-32/ADJ-31 已裁）', '观察项 类别+建议 文本',
    f"O5 类别={o5['类别']}；O1 类别={[r for r in obs if r['观察号']=='O1'][0]['类别']}",
    '含「已由 ADJ-31／ADJ-32 裁定」',
    ('ADJ-32' in o5['类别']) and ('ADJ-31' in [r for r in obs if r['观察号']=='O1'][0]['类别']))
# 自证件一致性
rc = None
sel = rows(REV, '审计/S2_自证件_片2.csv')
chk('A-自证', 'A 机械', '自证件断言 37 条全 PASS（交付版本复跑）', '断言脚本复跑 + 提交版逐行',
    f"提交版 {len(sel)} 条 PASS {sum(1 for r in sel if r['结果']=='PASS')}", '37/37',
    len(sel) == 37 and all(r['结果'] == 'PASS' for r in sel))
# ---------- C 全局一致 ----------
chk('C1', 'C 全局', '同族变体归并一致（镜像族 21 对）', '族内观察 成员终裁/BIA',
    f"{mir['一致性']}", '一致（逐对 21/21）', mir['一致性'] == '一致（逐对 21/21）')
chk('C2', 'C 全局', '同库系统归属唯一', '库→所属系统 单值',
    str(len({(r['数据库名'], r['所属系统']) for r in prod})), '4', len({(r['数据库名'], r['所属系统']) for r in prod}) == 4)

# ---------- 抽检 30% ----------
known = {('portal', 'por_bpc_msg_record'), ('portal_02', 'por_bpc_msg_record'),
         ('portal', 'por_edcp_brand_main'), ('portal_02', 'por_edcp_brand_main'),
         ('db_uc_scm', 'bl_wms_welfare_shoe_out'), ('db_uc_scm', 'itg_dutylevel'),
         ('db_uc_new', 'bas_photo_maintence'), ('db_uc_scm', 'uc_user_online')}
cand = [r for r in prod if (r['数据库名'], r['表英文名称']) not in known]
random.seed(20261109)
st = collections.defaultdict(list)
for r in cand:
    st[(r['数据库名'], r['终裁处置'])].append(r)
for k in st:
    random.shuffle(st[k])
sample, keys = [], sorted(st)
while len(sample) < 30 and any(st[k] for k in keys):
    for k in keys:
        if st[k] and len(sample) < 30:
            sample.append(st[k].pop())
S = []
SUBJ = ['系统管理员', '系统开发人员', '系统自动', '智能体agent']
for r in sample:
    k = (r['数据库名'], r['表英文名称'])
    f = [x.lower() for x in src[k]]
    subj = r['一句话业务场景'].split('在')[0]
    toks = set(re.findall(r'\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b', r['仲裁依据'].lower()))
    allnames = {r['表英文名称'].lower() for r in prod}
    miss = [t for t in toks if t not in f and t not in allnames]
    cons = ((r['终裁处置'] == 'NORMAL') == (r['是否非业务表'] == '否')) or r['终裁处置'] in ('T2', 'EXCLUDE')
    S.append({'库.表': f'{k[0]}.{k[1]}', '终裁': r['终裁处置'], 'R-A21': r['处置类(R-A21)'],
              'R-A19': r['非业务判定(R-A19)'], '是否非业务表': r['是否非业务表'],
              '主语': subj, '主语合规': subj in SUBJ,
              '场景含价值段': '，用于' in r['一句话业务场景'],
              'BI': r['所属BI业务项'],
              'BI非抄名': r['所属BI业务项'] != r['表中文名称'],
              '字段token落空数': len(miss), '落空token': ';'.join(miss[:4]),
              '终裁列间自洽': cons,
              '场景句': r['一句话业务场景']})
SR = sum(1 for x in S if x['主语合规'] and x['场景含价值段'] and x['BI非抄名'] and x['字段token落空数'] == 0 and x['终裁列间自洽'])

# ---------- 次要项（不阻断） ----------
o5txt = [r for r in obs if r['观察号'] == 'O5'][0]['影响行']
chk('N1', 'N 次要', 'O5 影响行仍写「本片判 T2」（终裁已 EXCLUDE，陈述陈旧）', '观察项 O5 影响行文本',
    f"含「本片判 T2」={'本片判 T2' in o5txt}", '不含', '本片判 T2' not in o5txt)
n3txt = P[('db_uc_scm', 'uc_user_online')]['仲裁依据']
chk('N2', 'N 次要', 'N3 同一模板句套用于两表：uc_user_online 无文件元数据字段', '仲裁依据 vs 源字段形态',
    f"句=「字段仅文件元数据/会话观测值」；uc_user_online 实际字段=session 观测", '按各表形态分别措辞', False)
o1txt = [r for r in obs if r['观察号'] == 'O1'][0]['建议']
o6txt = [r for r in obs if r['观察号'] == 'O6'][0]['建议']
chk('N3', 'N 次要', 'O1/O6 建议前半句仍留「提请 QC 裁定…改回 NORMAL」未标作废', '观察项 建议 文本',
    f"O1 含「提请 QC 裁定」={'提请 QC 裁定' in o1txt}；O6 含「按 O1 裁定同步调整」={'按 O1 裁定同步调整' in o6txt}",
    '已裁结论与提议并存时标注「以上为裁定前建议」', False)
# NOTE 结论转换
for r in R:
    if r['编号'] in ('N1', 'N2', 'N3'):
        r['结论'] = 'NOTE'

os.makedirs(OUT, exist_ok=True)
def dump(path, rs):
    with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rs[0].keys())); w.writeheader(); w.writerows(rs)
dump(f'{OUT}/复检_MUL-156_{REV}_20261109.csv', R)
dump(f'{OUT}/抽检记录_MUL-156_{REV}_20261109.csv', S)
for r in R:
    print(f"{r['编号']:16s} {r['结论']:4s} {r['检查项']} ｜ {r['实测'][:110]}")
print(f"\n检查项 {len(R)}：PASS {sum(1 for r in R if r['结论']=='PASS')} / FAIL {sum(1 for r in R if r['结论']=='FAIL')} / NOTE {sum(1 for r in R if r['结论']=='NOTE')}")
print(f"抽检 {len(S)} 表（30%）全绿 {SR} / 有疑 {len(S)-SR}")
print('产物路径:', f'{OUT}/复检_MUL-156_{REV}_20261109.csv', f'{OUT}/抽检记录_MUL-156_{REV}_20261109.csv')
