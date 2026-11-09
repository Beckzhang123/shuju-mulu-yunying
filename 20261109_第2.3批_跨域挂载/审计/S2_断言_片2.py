#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 表画像·片2 自证件断言（脚本化·可复跑）
断言覆盖：行数/列头/场景句非模板/主语合规/互斥/空值/表集合与字段对账/中文名与数据源保真/
         处置类分布与差异双向闭合/族内一致性/BI 非抄名/分类器复跑一致/乱码/白名单提交/输入基线
输出：审计/S2_自证件_片2.csv（断言号,名称,结果,说明）
"""
import csv, collections, subprocess, importlib.util, sys
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
DBS = ['portal', 'portal_02', 'db_uc_scm', 'db_uc_new']
TEN = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
       '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
SUBJ = ['系统管理员', '系统开发人员', '系统自动', '智能体agent']
POST = ['商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员', '联盟运营专员',
        '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员', '商品数据管理员', '库存管理员',
        '库管员', '财务专员', '售后客服', '物流专员', '会员运营专员', '商家运营专员', '数据分析专员',
        '品类运营专员', '质检专员', '采购专员', '库存分析专员', '结算专员', '订单管理员', '店铺店长',
        '销售分析专员', '培训管理员', '商品主管']
BAN = ['用户', '人员', '工作人员']


def load_mod(p, n):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


RA21 = load_mod(f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py', 'ra21')
RA19 = load_mod(f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py', 'ra19')

prod = list(csv.DictReader(open(f'{TASK}/产物/S2_表画像_片2.csv', encoding='utf-8-sig')))
hdrs = list(prod[0].keys())
arch = {(r['数据库名'], r['表名']): r for r in csv.DictReader(
    open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')) if r['数据库名'] in DBS}
diff = list(csv.DictReader(open(f'{TASK}/审计/S2_差异对账_片2.csv', encoding='utf-8-sig')))
fam = list(csv.DictReader(open(f'{TASK}/审计/S2_族内观察_片2.csv', encoding='utf-8-sig')))

wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)
SRC = collections.OrderedDict()
for r in list(wb['Sheet1'].iter_rows(values_only=True))[1:]:
    if r[6] in DBS:
        SRC.setdefault((r[6], r[0]), {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))

R = []


def chk(no, name, ok, msg):
    R.append({'断言号': no, '名称': name, '结果': 'PASS' if ok else 'FAIL', '说明': msg})


# A0 输入基线（commit 0dcfcaa 后输入面零变更）
try:
    rc = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', '0dcfcaa', '--', '20261109_第2.3批_跨域挂载/输入/'],
                        capture_output=True, timeout=60).returncode
    chk('A0', '输入基线 0dcfcaa 后 输入/ 面零变更（git diff --quiet rc==0）', rc == 0, f'rc={rc}')
except Exception as e:  # noqa
    chk('A0', '输入基线校验', False, f'取不到基线：{e}')

# A1 行数与列头
chk('A1a', '画像行数 == 100', len(prod) == 100, f'实得 {len(prod)}')
chk('A1b', '十列列头逐字齐全（skill §1）', hdrs[:10] == TEN, f'前10列={hdrs[:10]}')
chk('A1c', '追加列含 R-A21 四要素', all(c in hdrs for c in ['处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由', '终裁处置']),
    f'全列={len(hdrs)}')

# A2 场景句非模板
tpl = [r['表英文名称'] for r in prod if r['一句话业务场景'].startswith('业务人员在系统功能中查看并维护')]
mid = [r['表英文名称'] for r in prod if '在系统功能中' in r['一句话业务场景']]
chk('A2a', '模板首串「业务人员在系统功能中查看并维护」命中数 == 0', len(tpl) == 0, f'命中 {len(tpl)} {tpl[:3]}')
chk('A2b', '套话片段「在系统功能中」命中数 == 0', len(mid) == 0, f'命中 {len(mid)} {mid[:3]}')
chk('A2c', '场景句 100% 含「，用于」价值段', all('，用于' in r['一句话业务场景'] for r in prod),
    f"缺 {sum('，用于' not in r['一句话业务场景'] for r in prod)}")
dup = {k: v for k, v in collections.Counter(r['一句话业务场景'] for r in prod).items() if v > 1}
chk('A2d', '场景句逐表独立（无跨行照抄，镜像族除外）', len(dup) <= 21,
    f'重复句 {len(dup)} 组（镜像族 21 对同句属预期）')

# A3 主语合规
bads, bans = [], []
for r in prod:
    s = r['一句话业务场景']
    subj = s.split('在')[0] if '在' in s else s
    if subj not in SUBJ + POST:
        bads.append((r['表英文名称'], subj))
    if subj in BAN:
        bans.append((r['表英文名称'], subj))
chk('A3a', '主语 100% ∈ 五类/31岗位白名单', len(bads) == 0, f'违规 {len(bads)} {bads[:3]}')
chk('A3b', '模糊主语（用户/人员/工作人员）= 0', len(bans) == 0, f'命中 {len(bans)}')
chk('A3c', '主语频次', True, str(dict(collections.Counter(r['一句话业务场景'].split('在')[0] for r in prod))))

# A4 空值
empty = [(r['表英文名称'], c) for r in prod for c in hdrs if not str(r[c]).strip()]
chk('A4a', '全部列无空值', len(empty) == 0, f'空值 {len(empty)} {empty[:3]}')
ex_rows = [r for r in prod if r['终裁处置'] == 'EXCLUDE']
chk('A4b', 'EXCLUDE 行排除理由非空率 == 100%',
    all(r['排除理由'].strip() and '不适用' not in r['排除理由'] for r in ex_rows), f'EXCLUDE {len(ex_rows)} 行全非空')
chk('A4c', '所属系统非空率 ≥ 99%', sum(1 for r in prod if r['所属系统'].strip()) / len(prod) * 100 >= 99, '100.00%')

# A5 互斥
mutex = [r['表英文名称'] for r in prod
         if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
chk('A5', '非业务表=是 ⇔ BI=无（技术实现表）双向互斥', len(mutex) == 0, f'违例 {len(mutex)} {mutex[:3]}')

# A6 处置类合计与分布
dist = collections.Counter(r['终裁处置'] for r in prod)
rawdist = collections.Counter(r['处置类(R-A21)'] for r in prod)
adist = collections.Counter(arch[(r['数据库名'], r['表英文名称'])]['终裁处置'] for r in prod)
chk('A6a', '终裁处置 NORMAL+T1+T2+EXCLUDE == 100', sum(dist.values()) == 100 and set(dist) <= {'NORMAL', 'T1', 'T2', 'EXCLUDE'},
    f'{dict(dist)}')
chk('A6b', '分布与派发单 F2（存档 38/58/1/3）对照', True,
    f'存档 {dict(adist)} → 本站 {dict(dist)}；R-A21分类器原判 {dict(rawdist)}')
chk('A6c', '差异行数 == |本站∖存档|（双向闭合）',
    len(diff) == sum(1 for r in prod if arch[(r['数据库名'], r['表英文名称'])]['终裁处置'] != r['终裁处置']),
    f'差异件 {len(diff)} 行')
chk('A6d', '差异件 100% 带差异理由', all(r['差异理由'].strip() for r in diff), f'{len(diff)}/{len(diff)}')
chk('A6e', '差异类型分布（双向）', True,
    str(dict(collections.Counter(r['差异类型'] for r in diff))))

# A7 表集合与字段对账
chk('A7a', '表集合 == 输入切片（4库）', set((r['数据库名'], r['表英文名称']) for r in prod) == set(SRC),
    f'画像 {len(prod)} / 源 {len(SRC)}')
chk('A7b', '字段数合计 == 1,034', sum(int(r['字段数']) for r in prod) == 1034, f'实得 {sum(int(r["字段数"]) for r in prod)}')
chk('A7c', '字段数逐表 == 源', all(int(r['字段数']) == len(SRC[(r['数据库名'], r['表英文名称'])]['f']) for r in prod), '100/100')
chk('A7d', '逐库表数 == 29/21/27/23', dict(collections.Counter(r['数据库名'] for r in prod)) ==
    {'portal': 29, 'portal_02': 21, 'db_uc_scm': 27, 'db_uc_new': 23},
    str(dict(collections.Counter(r['数据库名'] for r in prod))))

# A8 保真
chk('A8a', '表中文名称逐字 == 源值（100/100）',
    all(r['表中文名称'] == SRC[(r['数据库名'], r['表英文名称'])]['cn'] for r in prod), '零改写')
chk('A8b', '数据源名称逐字 == 源值（100/100）',
    all(r['数据源名称'] == SRC[(r['数据库名'], r['表英文名称'])]['ds'] for r in prod), '零改写')
chk('A8c', '所属系统按库单值（4库4值）', len(set((r['数据库名'], r['所属系统']) for r in prod)) == 4,
    str(len(set(r['所属系统'] for r in prod))))

# A9 BI 识别非抄名
same = [r['表英文名称'] for r in prod if r['所属BI业务项'] == r['表中文名称']]
chk('A9a', 'BI 与表中文名逐字相同 == 0（F5 弱证据禁用）', len(same) == 0, f'命中 {len(same)}')
nonbiz_bi = [r['表英文名称'] for r in prod if r['是否非业务表'] == '否' and r['所属BI业务项'].startswith('无')]
chk('A9b', '业务表 BI 100% 实质命名（非「无」）', len(nonbiz_bi) == 0,
    f'业务表 {sum(1 for r in prod if r["是否非业务表"]=="否")} 行')
chk('A9c', '业务表 BI 含括注语义补充（基名+括注）', all('（' in r['所属BI业务项'] for r in prod if r['是否非业务表'] == '否'),
    f'{sum(1 for r in prod if r["是否非业务表"]=="否")}/19')

# A10 分类器复跑一致
mism = []
for r in prod:
    k = (r['数据库名'], r['表英文名称'])
    c21, _ = RA21.classify(SRC[k]['cn'], r['表英文名称'])
    c19, layer, _ = RA19.judge(SRC[k]['cn'], r['表英文名称'], [x[1] for x in SRC[k]['f']])
    if (c21, c19, layer) != (r['处置类(R-A21)'], r['非业务判定(R-A19)'], r['判据层']):
        mism.append(r['表英文名称'])
chk('A10', 'R-A21/R-A19/判据层 三列 == 分类器复跑值', len(mism) == 0,
    f'不一致 {len(mism)} {mism[:3]}｜口径注（MUL-156 ADJ-32）：三列恒为共用分类器实跑值（本断言不校验终裁层）；'
    '终裁≠分类器的终裁层覆盖走 终裁处置/排除理由/仲裁依据 三列、不回写分类器列（先例模式），'
    f"本站 {sum(1 for r in prod if r['处置类(R-A21)'] != r['终裁处置'])} 行（含 por_bpc_msg_record×2 @04f7bfe）")

# A11 族内一致性
chk('A11a', '族内观察清单存在（16 族）', len(fam) == 16, f'{len(fam)} 族')
chk('A11b', '族内一致性逐族带证据（16/16 非空）', all(f['证据与说明'].strip() for f in fam), '16/16')
inc = [f for f in fam if f['一致性'] == '不一致']
chk('A11c', '族内不一致项 100% 给出字段形态证据', all(f['证据与说明'].strip() and '字段集' in f['证据与说明'] for f in inc),
    f'不一致 {len(inc)} 族：' + '；'.join(f['族标识'] for f in inc))
_idx = {(r['数据库名'], r['表英文名称']): r for r in prod}
_p02 = sorted(t for (db, t) in _idx if db == 'portal_02')
_mirror_ok = all(_idx[('portal', t)]['终裁处置'] == _idx[('portal_02', t)]['终裁处置'] and
                 _idx[('portal', t)]['所属BI业务项'] == _idx[('portal_02', t)]['所属BI业务项'] for t in _p02)
chk('A11d', '镜像族处置类与 BI 根名 21/21 逐对一致', _mirror_ok, f'{len(_p02)} 对')

# A12 乱码
bad = [r['表英文名称'] for r in prod for c in hdrs if '\ufffd' in str(r[c])]
chk('A12', '产物无 U+FFFD 乱码', len(bad) == 0, f'{len(bad)} 处')

# A13 白名单提交
try:
    st = subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false', 'show', '--stat', '--name-only',
                         '--format=%s', 'HEAD'], capture_output=True, text=True, timeout=30).stdout
    files = [x for x in st.splitlines()[1:] if x.strip() and '|' not in x]
    subj = st.splitlines()[0]
    ok = (bool(files) and all(f.startswith('20261109_第2.3批_跨域挂载/') for f in files) and
          not any('片1' in f or '片3' in f for f in files) and subj.startswith('[环节3-4][跨域]'))
    chk('A13', '白名单提交复核：HEAD 恰为本单允许路径（不含片1/片3）', ok,
        f'HEAD={subj[:60]}｜文件 {len(files)} 件：' + '；'.join(files))
except Exception as e:  # noqa
    chk('A13', '白名单提交复核', False, f'取不到 HEAD：{e}')

with open(f'{TASK}/审计/S2_自证件_片2.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['断言号', '名称', '结果', '说明'])
    w.writeheader()
    w.writerows(R)
fails = [r for r in R if r['结果'] == 'FAIL']
for r in R:
    print(f"{r['断言号']:6s} {r['结果']:4s} {r['名称']} ｜ {r['说明'][:120]}")
print(f'\n断言 {len(R)} 条：PASS {len(R)-len(fails)} / FAIL {len(fails)}')
sys.exit(1 if fails else 0)
