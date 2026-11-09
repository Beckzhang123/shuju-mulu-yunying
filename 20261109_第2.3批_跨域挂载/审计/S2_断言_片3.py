#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 表画像·片3 自证件断言（脚本化·可复跑）
断言覆盖：行数/列头/场景句非模板/主语合规/互斥/空值/表集合对账/中文名与数据源保真/
         处置类分布与差异双向闭合/族内一致性/字段数对账/分类器复跑一致/白名单提交
元断言（A3c F7 主语承载匹配 / A11c V16 同构对）按 R-U4 内建注入反例：ok = 真表ok and (not 注入ok)，注入不返红则断言自身 FAIL。
输出：审计/S2_自证件_片3.csv（断言号,名称,结果,注入已返红,说明；MUL-147 F5 修订）
"""
import csv, collections, subprocess, importlib.util, re, sys
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
DBS = ['outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db', 'scs_tds', 'oauth_center', 'ai']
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
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


RA21 = load_mod(f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py', 'ra21')
RA19 = load_mod(f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py', 'ra19')

prod = list(csv.DictReader(open(f'{TASK}/产物/S2_表画像_片3.csv', encoding='utf-8-sig')))
hdrs = list(prod[0].keys())
arch = {(r['数据库名'], r['表名']): r for r in csv.DictReader(
    open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')) if r['数据库名'] in DBS}
diff = list(csv.DictReader(open(f'{TASK}/审计/S2_差异对账_片3.csv', encoding='utf-8-sig')))
fam = list(csv.DictReader(open(f'{TASK}/审计/S2_族内观察_片3.csv', encoding='utf-8-sig')))

wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)
SRC = collections.OrderedDict()
for r in list(wb['Sheet1'].iter_rows(values_only=True))[1:]:
    if r[6] in DBS:
        SRC.setdefault((r[6], r[0]), {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))

R = []


def chk(no, name, ok, msg):
    R.append({'断言号': no, '名称': name, '结果': 'PASS' if ok else 'FAIL', '说明': msg})


# A1 行数与列头
chk('A1a', '画像行数 == 53', len(prod) == 53, f'实得 {len(prod)}')
chk('A1b', '十列列头逐字齐全（skill §1）', hdrs[:10] == TEN, f'前10列={hdrs[:10]}')
chk('A1c', '追加列含 R-A21 五要素（含分类器R-A21）', all(c in hdrs for c in ['处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由', '分类器R-A21', '终裁处置']), f'全列={len(hdrs)}')

# A2 场景句非模板
tpl = [r['表英文名称'] for r in prod if r['一句话业务场景'].startswith('业务人员在系统功能中查看并维护')]
mid = [r['表英文名称'] for r in prod if '在系统功能中' in r['一句话业务场景']]
chk('A2a', '模板首串「业务人员在系统功能中查看并维护」命中数 == 0', len(tpl) == 0, f'命中 {len(tpl)} {tpl[:3]}')
chk('A2b', '套话片段「在系统功能中」命中数 == 0', len(mid) == 0, f'命中 {len(mid)} {mid[:3]}')
chk('A2c', '场景句 100% 含「，用于」价值段', all('，用于' in r['一句话业务场景'] for r in prod), f"缺 {sum('，用于' not in r['一句话业务场景'] for r in prod)}")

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
# F7（MUL-147 修订）：outside_interface_db 30 表一并复核——人类主语行必须有操作人字段证据（人工回写路径），否则主语应为「系统自动」
OPRE = re.compile(r'CREATE_BY|UPDATE_BY|CREATE_USER|UPDATE_USER|CREATED_BY|UPDATED_BY|MODIFIED_BY|MODIFIER|CREATOR|OPERATOR|操作人|经办人|创建人|修改人|更新人', re.I)
def op_fields(k):
    if k not in SRC:
        return []
    return [f for f, c in SRC[k]['f'] if OPRE.search(str(f)) or OPRE.search(str(c or ''))]
f7v = [(r['表英文名称'], r['一句话业务场景'].split('在')[0]) for r in prod
       if r['数据库名'] == 'outside_interface_db'
       and r['一句话业务场景'].split('在')[0] != '系统自动'
       and not op_fields((r['数据库名'], r['表英文名称']))]
freq = str(dict(collections.Counter(r['一句话业务场景'].split('在')[0] for r in prod)))
_inj_f7 = dict(prod[0])
_inj_f7.update({'表英文名称': '__注入F7__', '数据库名': 'outside_interface_db',
                '一句话业务场景': '物流专员在注入场景下登记快递单号，用于注入反例。'})
inj_f7 = [r['表英文名称'] for r in prod + [_inj_f7]
          if r['数据库名'] == 'outside_interface_db'
          and r['一句话业务场景'].split('在')[0] != '系统自动'
          and not op_fields((r['数据库名'], r['表英文名称']))]
chk('A3c', 'F7 主语与承载匹配：OID 表人类主语行 100% 带操作人字段证据（注入返红自证）',
    len(f7v) == 0 and len(inj_f7) > 0,
    f'违例 {len(f7v)} {f7v[:3]}；注入拦截 {len(inj_f7) > 0}；主语频次 {freq}')

# A4 空值
empty = [(r['表英文名称'], c) for r in prod for c in hdrs if not str(r[c]).strip()]
chk('A4a', '全部列无空值', len(empty) == 0, f'空值 {len(empty)} {empty[:3]}')
ex_rows = [r for r in prod if r['终裁处置'] == 'EXCLUDE']
chk('A4b', 'EXCLUDE 行排除理由非空率 == 100%', all(r['排除理由'].strip() and '不适用' not in r['排除理由'] for r in ex_rows), f'EXCLUDE {len(ex_rows)} 行全非空')
chk('A4c', '所属系统非空率 ≥ 99%', sum(1 for r in prod if r['所属系统'].strip()) / len(prod) * 100 >= 99, '100.00%')

# A5 互斥
mutex = [r['表英文名称'] for r in prod
         if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
chk('A5', '非业务表=是 ⇔ BI=无（技术实现表）双向互斥', len(mutex) == 0, f'违例 {len(mutex)} {mutex[:3]}')

# A6 处置类合计与分布
dist = collections.Counter(r['终裁处置'] for r in prod)
rawdist = collections.Counter(r['分类器R-A21'] for r in prod)
adist = collections.Counter(arch[(r['数据库名'], r['表英文名称'])]['终裁处置'] for r in prod)
chk('A6a', '终裁处置 NORMAL+T1+T2+EXCLUDE == 53', sum(dist.values()) == 53 and set(dist) <= {'NORMAL', 'T1', 'T2', 'EXCLUDE'}, f'{dict(dist)}')
inco = [r['表英文名称'] for r in prod if r['处置类(R-A21)'] != r['终裁处置']]
chk('A6b', '三列自洽：处置类(R-A21) == 终裁处置（全表，F1 修订）', len(inco) == 0,
    f'不自洽 {len(inco)} {inco[:3]}；存档 {dict(adist)} → 本站 {dict(dist)}；分类器原判 {dict(rawdist)}')
chk('A6c', '差异行数 == |本站∖存档|（双向闭合）',
    len(diff) == sum(1 for r in prod if arch[(r['数据库名'], r['表英文名称'])]['终裁处置'] != r['终裁处置']),
    f'差异件 {len(diff)} 行')
chk('A6d', '差异件 100% 带差异理由', all(r['差异理由'].strip() for r in diff), f'{len(diff)}/{len(diff)}')

# A7 表集合与字段对账
chk('A7a', '表集合 == 输入切片（7库）', set((r['数据库名'], r['表英文名称']) for r in prod) == set(SRC), f'画像 {len(prod)} / 源 {len(SRC)}')
chk('A7b', '字段数合计 == 734', sum(int(r['字段数']) for r in prod) == 734, f'实得 {sum(int(r["字段数"]) for r in prod)}')
chk('A7c', '字段数逐表 == 源', all(int(r['字段数']) == len(SRC[(r['数据库名'], r['表英文名称'])]['f']) for r in prod), '53/53')
chk('A7d', '逐库表数 == 30/13/4/2/2/1/1', dict(collections.Counter(r['数据库名'] for r in prod)) ==
    {'outside_interface_db': 30, 'crm_gateway': 13, 'app_dcp': 4, 'mdm_db': 2, 'scs_tds': 2, 'oauth_center': 1, 'ai': 1},
    str(dict(collections.Counter(r['数据库名'] for r in prod))))

# A8 保真
chk('A8a', '表中文名称逐字 == 源值（53/53）', all(r['表中文名称'] == SRC[(r['数据库名'], r['表英文名称'])]['cn'] for r in prod), '零改写')
chk('A8b', '数据源名称逐字 == 源值（53/53）', all(r['数据源名称'] == SRC[(r['数据库名'], r['表英文名称'])]['ds'] for r in prod), '零改写')
chk('A8c', '所属系统按库单值（7库7值）', len(set((r['数据库名'], r['所属系统']) for r in prod)) == 7, str(len(set(r['所属系统'] for r in prod))))

# A9 BI 识别非抄名
same = [r['表英文名称'] for r in prod if r['所属BI业务项'] == r['表中文名称']]
chk('A9a', 'BI 与表中文名逐字相同 == 0（F5 弱证据禁用）', len(same) == 0, f'命中 {len(same)}')
nonbiz_bi = [r['表英文名称'] for r in prod if r['是否非业务表'] == '否' and r['所属BI业务项'].startswith('无')]
chk('A9b', '业务表 BI 100% 实质命名（非「无」）', len(nonbiz_bi) == 0, f'业务表 {sum(1 for r in prod if r["是否非业务表"]=="否")} 行')

# A10 分类器复跑一致
mism = []
for r in prod:
    k = (r['数据库名'], r['表英文名称'])
    c21, _ = RA21.classify(SRC[k]['cn'], r['表英文名称'])
    c19, layer, _ = RA19.judge(SRC[k]['cn'], r['表英文名称'], [x[1] for x in SRC[k]['f']])
    if (c21, c19, layer) != (r['分类器R-A21'], r['非业务判定(R-A19)'], r['判据层']):
        mism.append(r['表英文名称'])
chk('A10', '分类器R-A21/R-A19/判据层 == 分类器复跑值（F1 修订：改与分类器列比对）', len(mism) == 0, f'不一致 {len(mism)} {mism[:3]}')

# A11 族内一致性
chk('A11a', '族内一致性观察项清单存在（同中文名/变体）', len(fam) >= 1, f'{len(fam)} 族：' + '；'.join(f'{f["族标识"]}={f["一致性"]}' for f in fam))
chk('A11b', '族内不一致项 100% 带字段 diff 与证据', all(f['字段集逐对diff'].strip() and f['证据与说明'].strip() for f in fam), '3/3')

# A11c V16 同构对（skill §8 断言6，MUL-147 F2 修订新增）：字段集全等的表对 ⇒ BI 根名与「是否非业务表」必须一致
def bi_root(bi):
    return re.sub(r'（[^）]*）$', '', bi)
def v16_violations(rows, fsets):
    v = []
    rs = list(rows)
    for i in range(len(rs)):
        for j in range(i + 1, len(rs)):
            a, b = rs[i], rs[j]
            ka, kb = (a['数据库名'], a['表英文名称']), (b['数据库名'], b['表英文名称'])
            if ka in fsets and kb in fsets and fsets[ka] and fsets[ka] == fsets[kb]:
                if a['是否非业务表'] != b['是否非业务表'] or bi_root(a['所属BI业务项']) != bi_root(b['所属BI业务项']):
                    v.append(f'{ka[1]}↔{kb[1]}')
    return v
FSETS = {(db, t): set(n for n, _ in v['f']) for (db, t), v in SRC.items()}
real_v16 = v16_violations(prod, FSETS)
_ia = dict(prod[0]); _ia.update({'表英文名称': '__注入V16_A__', '数据库名': '__注入库__',
                                 '是否非业务表': '是', '所属BI业务项': '无（技术实现表）'})
_ib = dict(prod[0]); _ib.update({'表英文名称': '__注入V16_B__', '数据库名': '__注入库__',
                                 '是否非业务表': '否', '所属BI业务项': '注入业务项'})
FSinj = dict(FSETS)
FSinj[('__注入库__', '__注入V16_A__')] = {'F1', 'F2'}
FSinj[('__注入库__', '__注入V16_B__')] = {'F1', 'F2'}
inj_v16 = v16_violations(prod + [_ia, _ib], FSinj)
chk('A11c', 'V16 同构对：字段集全等 ⇒ BI根名与是否非业务表一致（注入返红自证）',
    len(real_v16) == 0 and len(inj_v16) > 0,
    f'真表同构对违例 {len(real_v16)} {real_v16[:3]}；注入拦截 {len(inj_v16) > 0}')

# A12 乱码
bad = [r['表英文名称'] for r in prod for c in hdrs if '�' in str(r[c])]
chk('A12', '产物无 U+FFFD 乱码', len(bad) == 0, f'{len(bad)} 处')

# A13 白名单提交（交付时点断言：锚定「产物件最后提交」而非 HEAD——并行 commit 推进 HEAD 不影响复跑，R-U5⑤/R-U8）
try:
    _last = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%H', '--',
                            f'{TASK}/产物/S2_表画像_片3.csv'],
                           capture_output=True, text=True, timeout=30).stdout.strip()
    st = subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false', 'show', '--stat', '--name-only', '--format=%s', _last],
                        capture_output=True, text=True, timeout=30).stdout
    files = [x for x in st.splitlines()[1:] if x.strip() and '|' not in x]
    subj = st.splitlines()[0]
    # 白名单＝本单任务路径 ＋ fix-runner 修复执行记录（03_审计/修复记录_MUL-147*.csv，身份纪律固定落盘点）
    ok = (all(f.startswith('20261109_第2.3批_跨域挂载/') or
              (f.startswith('03_审计/修复记录_MUL-147') and f.endswith('.csv')) for f in files) and
          not any('片1' in f or '片2' in f for f in files) and subj.startswith('[环节3-4][跨域]'))
    chk('A13', '白名单提交复核：产物件最后提交恰为本单允许路径（任务路径＋修复记录件，不含片1/片2）', ok,
        f'锚定提交 {subj[:60]}｜文件 {len(files)} 件：' + '；'.join(files))
except Exception as e:  # noqa
    chk('A13', '白名单提交复核', False, f'取不到产物件最后提交：{e}')

META = {'A3c', 'A11c'}
for r in R:
    r['注入已返红'] = ('是' if r['结果'] == 'PASS' else '否') if r['断言号'] in META else '不适用'
with open(f'{TASK}/审计/S2_自证件_片3.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['断言号', '名称', '结果', '注入已返红', '说明'])
    w.writeheader(); w.writerows(R)
fails = [r for r in R if r['结果'] == 'FAIL']
for r in R:
    print(f"{r['断言号']:6s} {r['结果']:4s} {r['名称']} ｜ {r['说明'][:110]}")
print(f'\n断言 {len(R)} 条：PASS {len(R)-len(fails)} / FAIL {len(fails)}')
sys.exit(1 if fails else 0)
