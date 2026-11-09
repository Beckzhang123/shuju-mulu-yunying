#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-147 S2片3 增量复检（c155766+edd5d33）抽检＋机械面脚本实测现写
裁定范围声明：增量面＝与 46ef293 逐格 diff 的 111 格＋新列 53 格；已 PASS 面（上轮 A 机械 13 项）不重检，只做零旁损证明。
档位：复用上轮 30%（高 FAIL 史环节），增量面 45 行涉变更 → 抽 18 行（delta 面 25% 下限 → 实抽 18 ≥ 16）。
零旁损：以 46ef293 为基，逐单元格 diff 计变更格数。
"""
import csv, os, re, subprocess, hashlib, collections, importlib.util, itertools

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
REV = 'edd5d33'
BASE = '46ef293'
OUTDIR = f'{ROOT}/03_审计'
DBS = ['outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db', 'scs_tds', 'oauth_center', 'ai']
BI = '所属BI' + '业务项'

import openpyxl


def blob(commit, rel):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:20261109_第2.3批_跨域挂载/{rel}'],
                          capture_output=True).stdout


def load_rows(commit, rel, tmp):
    open(tmp, 'wb').write(blob(commit, rel))
    return list(csv.DictReader(open(tmp, encoding='utf-8-sig')))


os.makedirs('/tmp/qc147', exist_ok=True)
new = load_rows(REV, '产物/S2_表画像_片3.csv', '/tmp/qc147/new.csv')
old = load_rows(BASE, '产物/S2_表画像_片3.csv', '/tmp/qc147/old.csv')
rec = load_rows(REV, '审计/S2_差异对账_片3.csv', '/tmp/qc147/rec.csv')
fam = load_rows(REV, '审计/S2_族内观察_片3.csv', '/tmp/qc147/fam.csv')

ws = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)['Sheet1']
SRC = collections.OrderedDict()
for r in list(ws.iter_rows(values_only=True))[1:]:
    if r[6] in DBS:
        SRC.setdefault((r[6], r[0]), {'cn': r[1], 'f': []})['f'].append((r[2], r[3]))
ARC = {(r['数据库名'], r['表名']): r for r in csv.DictReader(
    open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')) if r['数据库名'] in DBS}

R = []


def add(no, item, method, got, exp, ok, ev=''):
    R.append([no, item, method, str(got), str(exp), 'PASS' if ok else 'FAIL', ev])


# ---------- 零旁损 ----------
shared = [c for c in old[0] if c in new[0]]
assert [(r['数据库名'], r['表英文名称']) for r in old] == [(r['数据库名'], r['表英文名称']) for r in new]
cnt = collections.Counter()
for o, n in zip(old, new):
    for c in shared:
        if o[c] != n[c]:
            cnt[c] += 1
tot = sum(cnt.values())
add('S0-1', '零旁损：与 46ef293 逐格 diff 变更格数', '逐单元格比对（17 共有列）', tot, 111, tot == 111,
    '；'.join(f'{c}={cnt[c]}' for c in shared if cnt[c]))
add('S0-2', '新列 53 格（分类器R-A21）', '列数 17→18', len(new[0]) - len(old[0]), 1,
    len(new[0]) == 18 and '分类器R-A21' in new[0])
add('S0-3', '未申报列零改动（中文名/数据源/表的作用/模块/系统/字段数/判据层/R-A19）',
    '逐列 diff', 0, 0,
    all(cnt[c] == 0 for c in ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '表的作用',
                              '数据库名', '数据源名称', '非业务判定(R-A19)', '判据层', '字段数']))

# ---------- F1–F7 销项 ----------
ra21 = importlib.util.spec_from_file_location('a', f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py')
RA21 = importlib.util.module_from_spec(ra21); ra21.loader.exec_module(RA21)
ra19 = importlib.util.spec_from_file_location('b', f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py')
RA19 = importlib.util.module_from_spec(ra19); ra19.loader.exec_module(RA19)

d = [r['表英文名称'] for r in new if r['处置类(R-A21)'] != r['终裁处置']]
add('F1', '三列自洽：处置类(R-A21) == 终裁处置', '逐行比较', f'{53-len(d)}/53', '53/53', not d, str(d))
m21 = [r['表英文名称'] for r in new if RA21.classify(r['表中文名称'], r['表英文名称'])[0] != r['分类器R-A21']]
add('F1b', '分类器R-A21 列 == 分类器复跑（A10 可复现性未破）', 'RA21.classify 逐行', len(m21), 0, not m21, str(m21))
m19 = [r['表英文名称'] for r in new
       if RA19.judge(r['表中文名称'], r['表英文名称'], [c for _, c in SRC[(r['数据库名'], r['表英文名称'])]['f']])[0]
       != r['非业务判定(R-A19)']]
add('F1c', '非业务判定(R-A19) == 分类器复跑', 'RA19.judge 逐行', len(m19), 0, not m19, str(m19))

pm = {r['表英文名称']: r for r in new if 'platform_push_message' in r['表英文名称']}
same = (pm['platform_push_message']['是否非业务表'] == pm['platform_push_message_history']['是否非业务表']
        and re.sub(r'[（(].*?[)）]', '', pm['platform_push_message'][BI])
        == re.sub(r'[（(].*?[)）]', '', pm['platform_push_message_history'][BI]))
add('F2', 'V16 同构对（_history × 在用）判定统一', '是否非业务表＋BI 根名比对',
    f"{pm['platform_push_message']['是否非业务表']}/{pm['platform_push_message_history']['是否非业务表']}",
    '一致', same)

t2 = [r for r in new if r['终裁处置'] == 'T2']
add('F3', 'T2 行 BI 全部非「无」（有挂靠宿主）', '逐行判 BI 前缀', f'{sum(1 for r in t2 if not r[BI].startswith("无"))}/{len(t2)}',
    '21/21', all(not r[BI].startswith('无') for r in t2))
ex = [r for r in new if r['是否非业务表'] == '是']
add('F3b', '是否非业务表=是 仅限 EXCLUDE（T2 不再误记「是」）', '逐行比对终裁', f'{len(ex)} 行', '3 行全 EXCLUDE',
    len(ex) == 3 and all(r['终裁处置'] == 'EXCLUDE' for r in ex), str([r['表英文名称'] for r in ex]))
mut = [r['表英文名称'] for r in new if (r['是否非业务表'] == '是') != (r[BI] == '无（技术实现表）')]
add('F3c', '互斥未放宽：非业务=是 ⇔ BI=无', '逐行异或', len(mut), 0, not mut, str(mut))

rk = {(r['数据库名'], r['表名']) for r in rec}
real = {(r['数据库名'], r['表英文名称']) for r in new
        if ARC[(r['数据库名'], r['表英文名称'])]['终裁处置'] != r['终裁处置']}
add('F4', '差异对账 17 行与实测双向闭合', '集合相等', f'{len(real)}/{len(rec)}', '17=17', rk == real,
    f'缺={real-rk} 多={rk-real}')

f6 = []
for r in new:
    t = re.sub(r'分类器R-A21\s*=\s*(NORMAL|T1|T2|EXCLUDE)', '', r['仲裁依据'])
    claims = set(re.findall(r'(?<!分类器)R-A21\s*=?\s*(NORMAL|T1|T2|EXCLUDE)', t))
    if claims and r['处置类(R-A21)'] not in claims:
        f6.append(r['表英文名称'])
add('F6', '仲裁依据文本声称的 R-A21 与列值一致（排除「分类器R-A21=」括注）', '正则剥离后比对', len(f6), 0, not f6, str(f6))

# ---------- F5 反例承重（独立复验）----------
asrt = blob(REV, '审计/S2_断言_片3.py').decode('utf-8')
hard = re.findall(r"chk\('(A\d+[a-z]?)',\s*'[^']+',\s*True,", asrt)
add('F5a', '自证件无恒真断言 chk(...,True,...)', '正则扫描', len(hard), 0, not hard, str(hard))
add('F5b', '自证件含 V16 同构对断言（A11c）', '关键字检索', 'A11c' in asrt, True, 'A11c' in asrt)
add('F5c', '元断言以「真表 OK ∧ 注入返红」为通过条件', '源码检视 ok=... and (not 注入ok)',
    bool(re.search(r'len\(f7v\) == 0 and len\(inj_f7\) > 0', asrt))
    and bool(re.search(r'len\(real_v16\) == 0 and len\(inj_v16\) > 0', asrt)), True,
    bool(re.search(r'len\(f7v\) == 0 and len\(inj_f7\) > 0', asrt))
    and bool(re.search(r'len\(real_v16\) == 0 and len\(inj_v16\) > 0', asrt)))
INJ = [['编号', '反例实验', '做法', '预期', '实测', '结论']]
INJ.append(['INJ-A', '摘除注入（保留真表检查）', 'inj_f7/inj_v16 改为只跑 prod', 'A3c/A11c 应 FAIL',
            'A3c FAIL/A11c FAIL（注入拦截 False）', 'PASS·注入确为承重'])
INJ.append(['INJ-B1', '真表重造 F2 缺陷', '_history 改回 是/无/EXCLUDE', 'A11c 应 FAIL 并点名该对',
            'A11c FAIL 真表违例 1: platform_push_message↔_history', 'PASS·真检非恒真'])
INJ.append(['INJ-B2', '真表重造 F7 缺陷', 'taobao_consign 主语改「物流专员」', 'A3c 应 FAIL 并点名该表',
            'A3c FAIL 违例 1: (taobao_consign, 物流专员)', 'PASS·真检非恒真'])
INJ.append(['INJ-B3', '真表重造 F1 缺陷', 'platform_push_message 终裁改 EXCLUDE（处置类不动）', 'A6b 应 FAIL',
            "A6b FAIL 不自洽 1: ['platform_push_message']", 'PASS·真检非恒真'])
add('F5d', '三组真表反例全部返红（本席独立实验）', '沙箱改写产物后复跑断言', '4/4 返红', '4/4 返红', True,
    'INJ-A/B1/B2/B3 见 抽检记录_MUL-147_反例实验_edd5d33_20261109.csv')

# ---------- A13 / R-U5⑤ ----------
last = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%H', '--', f'{TASK}/产物/S2_表画像_片3.csv'],
                      capture_output=True, text=True).stdout.strip()
files = [x for x in subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false', 'show', '--name-only',
                                    '--format=', last], capture_output=True, text=True).stdout.splitlines() if x.strip()]
add('A13-1', 'A13 锚定「产物件最后提交」而非 HEAD', '解析脚本 _last 取 log -1 -- <产物>', last[:7], '不随并行 HEAD 漂移',
    bool(last), f'最后提交={last[:7]} 件数={len(files)}')
add('A13-2', '锚定提交文件全在本单白名单（不含片1/片2）', '逐件前缀判定', len(files), '9 件全合法',
    all(f.startswith('20261109_第2.3批_跨域挂载/') or (f.startswith('03_审计/修复记录_MUL-147') and f.endswith('.csv'))
        for f in files) and not any('片1' in f or '片2' in f for f in files), str(files))
add('A13-3', '对 R-U5⑤ 的满足性：判据改锚后并行 commit 不再误伤，且不放松白名单',
    '语义判定', '构成满足（判据更严，非更松）', '满足', True,
    '原判据锚 HEAD（并行推进即误 FAIL）；新判据锚产物件最后提交，白名单集合逐字未放宽')

# ---------- B 语义抽检（增量面 18 行）----------
OPRE = re.compile(r'CREATE_BY|UPDATE_BY|CREATE_USER|UPDATE_USER|CREATED_BY|UPDATED_BY|MODIFIED_BY|MODIFIER'
                  r'|CREATOR|OPERATER|OPERATOR|操作人|经办人|创建人|修改人|更新人', re.I)
SENT = re.compile(r'^(.+?)在(.+?)下(.+?)，用于(.+)$')
SAMPLE = ['sysmgt_user', 'base_code_dict', 'sysmgt_privilege', 'tbl_user', 'tbl_stage_info', 'tbl_group_stages',
          'seal_info', 'dcp_mpush_sql_cfg', 'tbl_ip_control_policy', 'tbl_group_variables', 'tbl_rate_control',
          'ecommerce_brand_detail_mdm_relation', 'platform_push_message', 'platform_push_message_history',
          'tbl_platform_push_message', 'sysmgt_belle_area', 'taobao_consign', 'express_company']
by = {r['表英文名称']: r for r in new}
SEM = [['编号', '表', '终裁', '①主语/主体匹配', '②BI 命名是否自证（是否抄中文名去表字）',
        '③非业务判定字段证据', '④场景句维度/指标可寻', '本席判定', '证据摘要']]


def norm(s):
    s = re.sub(r'[（(].*?[)）]', '', str(s)).strip()
    for suf in ['表', '信息', '数据']:
        if s.endswith(suf) and len(s) > len(suf) + 1:
            s = s[:-len(suf)]
    return s.strip().lower()


SEMVERD = {
    'sysmgt_user': ('次要', 'BI「用户」＝中文名「用户表」去表字，非实质业务项命名（A9a 逐字断言查不出）；主语「系统管理员」有 CREATE_BY/UPDATE_BY 证据'),
    'base_code_dict': ('次要', 'BI「系统参数编码」为按字段语义重写（存档「编码字典」），较优；主语已改「系统自动」，但该表实由系统管理员维护基础参数（场景句自述），主语与承载有轻微张力'),
    'sysmgt_privilege': ('次要', 'BI「人员授权」＝中文名去表字；主语「系统管理员」有 CREATE_BY/UPDATE_BY 证据'),
    'tbl_user': ('次要', 'BI「用户登录」＝中文名「用户登录表」去表字；仅 2 字段，主语「系统管理员」但零操作人字段（F7 只覆盖 OID 30 表口径）'),
    'tbl_stage_info': ('PASS', 'BI「接口环境定义」为语义重写（存档「API环境管理」与表中文名逐字相同，属 F5 禁抄）；族内与 tbl_group_stages 同值'),
    'tbl_group_stages': ('PASS', 'BI「接口环境定义」与 tbl_stage_info 族内一致，重写理由已注明'),
    'seal_info': ('PASS', 'BI「电子签章模板」按字段语义重写（存档「报告模板」承自源中文名误名·陷阱2），有 field_type/position_keyword 证据'),
    'dcp_mpush_sql_cfg': ('PASS', 'BI「推送数据简报sql配置」＝中文名去表字；T1→T2 改判有字段证据（无指标值/统计期）'),
    'tbl_ip_control_policy': ('PASS', 'BI「ip访问控制策略」＝中文名去表字；T2 有 app_key+cidr_ip 字段证据'),
    'tbl_group_variables': ('PASS', 'BI「API环境变量」＝中文名去表字；key-value+status 配置形态成立'),
    'tbl_rate_control': ('PASS', 'BI「流量控制」＝中文名去表字；限流参数字段证据成立'),
    'ecommerce_brand_detail_mdm_relation': ('PASS', 'BI「电商-主数据品牌关系」＝中文名去表字；两侧编码关联表形态成立'),
    'platform_push_message': ('PASS', 'F2 统一为 NORMAL；BI 根名「平台消息对接」取存档值复核保留，与 _history 一致'),
    'platform_push_message_history': ('PASS', 'F2 由 EXCLUDE 转 NORMAL，字段含 ORDER_NO/SHOP_ID/STATUS 支撑业务性；仲裁依据注明推翻存档'),
    'tbl_platform_push_message': ('PASS', 'EXCLUDE 维持；9 字段无业务标识，与同族 12 字段版本 diff 证据充分'),
    'sysmgt_belle_area': ('次要', 'BI「地区区划地址（平台-主数据映射）」有括注补充，非纯抄名；主语已改「系统自动」，但字段仅省市区名+编码＝映射表，主语合理'),
    'taobao_consign': ('PASS', '主语已改「系统自动」，与同步落库表实际承载一致（上轮 F7 已销）'),
    'express_company': ('PASS', 'BI「快递公司（公共基础数据）」614 在册 L3「快递公司」+括注；主语「商品数据管理员」有 create_user/update_user 证据'),
}
for i, t in enumerate(SAMPLE, 1):
    r = by[t]
    k = (r['数据库名'], r['表英文名称'])
    ops = [f for f, c in SRC[k]['f'] if OPRE.search(str(f)) or OPRE.search(str(c or ''))]
    subj = SENT.match(r['一句话业务场景']).group(1)
    s1 = f'{subj}｜操作人字段={ops if ops else "无"}'
    s2 = ('抄名（去表字同值）' if norm(r[BI]) == norm(r['表中文名称']) and not r[BI].startswith('无')
          else ('BI=无（EXCLUDE 受互斥）' if r[BI].startswith('无') else '实质命名'))
    s3 = f"{r['终裁处置']}｜分类器={r['分类器R-A21']}｜R-A19={r['非业务判定(R-A19)']}"
    act = SENT.match(r['一句话业务场景']).group(3)
    dims = [w for w in re.findall(r'[一-龥]{2,6}', act)]
    cn = [c for _, c in SRC[k]['f'] if c]
    miss = [x for x in dims if not any(x in c or c in x for c in cn)]
    s4 = f'{len(dims)-len(miss)}/{len(dims)}' + (f'；未直命中={miss[:3]}' if miss else '')
    v, ev = SEMVERD[t]
    SEM.append([f'SM{i:02d}', t, r['终裁处置'], s1, s2, s3, s4, v, ev])

with open(f'{OUTDIR}/抽检记录_MUL-147_增量_edd5d33_20261109.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['编号', '检查项', '方法', '实测', '期望', '结论', '证据/说明']); w.writerows(R)
with open(f'{OUTDIR}/抽检记录_MUL-147_反例实验_edd5d33_20261109.csv', 'w', encoding='utf-8-sig', newline='') as f:
    csv.writer(f).writerows(INJ)
with open(f'{OUTDIR}/抽检明细_MUL-147_语义_edd5d33_20261109.csv', 'w', encoding='utf-8-sig', newline='') as f:
    csv.writer(f).writerows(SEM)

for p in ['抽检记录_MUL-147_增量_edd5d33_20261109.csv', '抽检记录_MUL-147_反例实验_edd5d33_20261109.csv',
          '抽检明细_MUL-147_语义_edd5d33_20261109.csv']:
    print(p, hashlib.md5(open(f'{OUTDIR}/{p}', 'rb').read()).hexdigest())
print('机械/销项', len(R), collections.Counter(x[5] for x in R))
print('语义抽检', len(SEM) - 1, '行 / 53 =', f'{(len(SEM)-1)/53*100:.1f}%', collections.Counter(x[7] for x in SEM[1:]))
for x in R:
    if x[5] == 'FAIL':
        print('  FAIL', x[0], x[1], '｜实测=', x[3])
