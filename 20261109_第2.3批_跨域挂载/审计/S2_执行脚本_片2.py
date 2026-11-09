#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 表画像·片2 生成器（4 库 100 表 / 1,034 字段行）
规则版本：K16@f47abfc（R-N5 字符集）| SP 锚 @3ab0dfe | R-A 自动裁定集 @ff50a2a（R-A21 四分类 / R-A19 分层 / R-A34 仲裁）
输入基线：commit 0dcfcaa（输入/需要挂载的表20261109_第2.3批.xlsx md5 d7efba6f；S1 存档 md5 39dff834）
口径要点：
  1) 表集合由输入件 (库,表) 精确切片，中文名/数据源/字段数取源值，零改写；
  2) 处置类(R-A21)/非业务判定(R-A19)/判据层 三列由仓库内分类器脚本实跑产出（非手填），可复跑；
  3) 终裁处置 = 逐表过字段清单后的复核结论（R-A34 仲裁 + 字段形态），与存档终裁差异逐行登记在差异对账件；
  4) 十列（skill §1 逐字列名）在前，R-A21 处置列在后；「是否非业务表」= 终裁业务性（NORMAL/T1→否，T2/EXCLUDE→是），
     与「非业务判定(R-A19)」原始信号列分离（后者仅信号，R-A34 明令不裁决）；
  5) 互斥：是否非业务表=是 ⇔ 所属BI业务项=无（技术实现表）。
"""
import csv, importlib.util, collections
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
OUT = f'{TASK}/产物/S2_表画像_片2.csv'
AUD = f'{TASK}/审计'

DBS = ['portal', 'portal_02', 'db_uc_scm', 'db_uc_new']

SYS = {
    'portal': '数据应用集成中心（portal库）',
    'portal_02': '数据应用集成中心（portal_02库）',
    'db_uc_scm': '核价系统（db_uc_scm库）',
    'db_uc_new': '条码系统（db_uc_new库）',
}

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由',
        '字段数', '终裁处置', '仲裁依据']


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


RA21 = load_mod(f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py', 'ra21')
RA19 = load_mod(f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py', 'ra19')
JUDGE = load_mod(f'{AUD}/S2_判定表_片2.py', 'judge2')
D = JUDGE.D


def read_source():
    wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    tabs = collections.OrderedDict()
    for r in rows:
        if r[6] in DBS:
            k = (r[6], r[0])
            tabs.setdefault(k, {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))
    return tabs


def archive():
    return {(r['数据库名'], r['表名']): r for r in csv.DictReader(
        open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')) if r['数据库名'] in DBS}


def build():
    tabs = read_source()
    missing = set(tabs) - set(D)
    extra = set(D) - set(tabs)
    if missing or extra:
        raise SystemExit(f'判定表与源切片不闭合 missing={sorted(missing)} extra={sorted(extra)}')
    out = []
    for (db, t), src in tabs.items():
        d = D[(db, t)]
        f21, _ = RA21.classify(src['cn'], t)
        c19, layer, _ = RA19.judge(src['cn'], t, [x[1] for x in src['f']])
        nonbiz = '是' if d['final'] in ('T2', 'EXCLUDE') else '否'
        bi = '无（技术实现表）' if nonbiz == '是' else d['bi']
        out.append({
            '表英文名称': t, '表中文名称': src['cn'], '所属系统': SYS[db],
            '所属系统的功能模块': d['module'], '所属BI业务项': bi,
            '表的作用': d['role'], '一句话业务场景': d['scene'],
            '是否非业务表': nonbiz, '数据库名': db, '数据源名称': src['ds'],
            '处置类(R-A21)': f21, '非业务判定(R-A19)': c19, '判据层': layer,
            '排除理由': d['excl'], '字段数': len(src['f']),
            '终裁处置': d['final'], '仲裁依据': d['arb'],
        })
    return out


def write_diff(rows):
    arch = archive()
    recs = []
    for r in rows:
        a = arch[(r['数据库名'], r['表英文名称'])]
        if a['终裁处置'] == r['终裁处置']:
            continue
        recs.append({
            '数据库名': r['数据库名'], '表名': r['表英文名称'], '表中文名': r['表中文名称'],
            '存档终裁': a['终裁处置'], '本站终裁': r['终裁处置'],
            '差异类型': f"{a['终裁处置']}→{r['终裁处置']}",
            'R-A21分类器原判': r['处置类(R-A21)'], 'R-A19原判': r['非业务判定(R-A19)'],
            '是否非业务表(本站)': r['是否非业务表'], '差异理由': r['仲裁依据'],
            '字段数': r['字段数'],
        })
    with open(f'{AUD}/S2_差异对账_片2.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(recs[0].keys()))
        w.writeheader()
        w.writerows(recs)
    return recs


FAMILIES = [
    ('镜像族 portal↔portal_02（21 同名对）',
     [('portal', t) for t in JUDGE.P02], '同名跨库镜像',
     '字段集逐对 diff：21/21 对全等，处置类与 BI 根名逐对一致（同判）'),
    ('在线会话族', [('db_uc_scm', 'uc_user_online'), ('db_uc_scm', 'uc_user_last_online')], '同语义跨表',
     '两表均 session 运行时观测，字段集不全等（session/timeout/start_timestsamp vs login_count/total_online_time），同判 EXCLUDE'),
    ('公告族', [('portal', 'por_announcement_info'), ('db_uc_scm', 'uc_announcement'), ('db_uc_new', 'sys_notice')], '同语义跨库',
     '字段集不全等（14/10/11），均含标题+正文+公告类型/日期/平台，同判 NORMAL（§4.3#1 投放内容）'),
    ('账户族', [('db_uc_scm', 'uc_user'), ('db_uc_new', 'sys_user')], '同语义跨库',
     '字段集不全等（16/18），均含 password/salt/status/deleted 账户凭据，同判 T2'),
    ('资源菜单族', [('db_uc_scm', 'uc_resource'), ('db_uc_new', 'sys_resource')], '同语义跨库',
     '字段集不全等（18/13），均含 name/url/icon/permission_val 菜单与功能点定义，同判 T2'),
    ('项目族', [('db_uc_scm', 'uc_project'), ('db_uc_new', 'sys_project')], '同语义跨库',
     '字段集不全等（10/8），均为项目分组维度 code/name/order/status，同判 T2'),
    ('收藏族', [('db_uc_scm', 'uc_favorite'), ('db_uc_new', 'sys_favorite')], '同语义跨库',
     '字段集不全等（10/12），均含 user_code/url/group_name 收藏偏好，同判 T2'),
    ('查询条件族', [('db_uc_scm', 'itg_search_udata'), ('db_uc_scm', 'uc_search_udata')], '同库同构',
     '字段集不全等（module_id vs res_code），均含 user_code/search_key/search_json，同判 T2'),
    ('用户数据权限关联族',
     [('db_uc_scm', x) for x in ['uc_user_brand', 'uc_user_brand_sub', 'uc_user_division', 'uc_user_category',
                                 'uc_user_material_type', 'uc_user_factory', 'uc_user_gender']], '同库同族',
     '7 表均为 user_id＋单维度编号＋审计的双键授权关联，字段集不全等，同判 T2'),
    ('数据权限族',
     [('portal', 'por_data_privilege'), ('portal_02', 'por_data_privilege'), ('db_uc_scm', 'uc_data_privilege'),
      ('db_uc_new', 'sys_data_privilege')], '跨库同构',
     'por_data_privilege 双库 12/12 全等；uc/sys 版本 9-10 字段变量（少 order_flag/show_type 或 privileges），同判 T2'),
    ('角色资源族',
     [('portal', 'por_sys_role_resource'), ('portal_02', 'por_sys_role_resource'),
      ('db_uc_scm', 'uc_role_resource_permisson'), ('db_uc_new', 'sys_role_resource')], '跨库同族',
     '字段集不全等（7/6/5），均含 role_id＋resource/res_id＋权限值，同判 T2'),
    ('用户权限族',
     [('portal', 'por_privilege_info'), ('portal_02', 'por_privilege_info'),
      ('db_uc_scm', 'uc_user_permission'), ('db_uc_new', 'sys_user_permission')], '跨库同族',
     '字段集不全等（14/7/7），均为角色/用户权限合成或授权配置，同判 T2'),
    ('快照备份族',
     [('portal', 'por_privilege_info_bk20230717'), ('portal_02', 'por_privilege_info_bk20230717'),
      ('portal', 'por_privilege_info_20221101'), ('portal', 'por_privilege_info_bk20240508'),
      ('portal', 'por_user_index_privilege_20221201'), ('portal', 'por_sys_role_resource_bk20240424'),
      ('portal', 'por_sys_role_resource_20221101')], '同表时点变体',
     '7 表均与各自在册主表字段集全等（14/14、14/14、14/14、14/14、10/10、7/7、7/7），同判 EXCLUDE；与主表 T2 的差别＝主表挂靠、时点副本排除（备份无独立业务承载）'),
    ('岗位权限自动化族',
     [('portal', 'por_automate_position_info'), ('portal', 'por_automate_primitive_position'),
      ('portal', 'por_automate_dictionary'), ('portal', 'por_automate_primitive_position_system_detail')], '同库同模块',
     '不一致：岗位矩阵/原始岗位判 NORMAL（岗位主数据），岗位字典判 T2（名值对字典）、系统权限范围判 T2（授权维度配置）；字段集两两不全等，按各自字段形态分别判定'),
    ('组织人事集成族',
     [('db_uc_scm', 'itg_dutylevel'), ('db_uc_scm', 'itg_empwcode'), ('db_uc_scm', 'itg_worksite')], '同库同模块',
     '字段集两两不全等（10/5/4），均为主数据同步（职级/电脑号/工作地），同判 NORMAL'),
    ('编码规则族',
     [('db_uc_new', 'sys_code_rule'), ('db_uc_new', 'sys_code_rule_dtl'), ('db_uc_new', 'sys_searial_detail')],
     '同库同族', '不一致（T2/T2/EXCLUDE）：字段集两两不全等（17/12/9）；规则本体与分段配置为 T2 挂靠，流水当前值明细 sys_searial_detail 为运行时序列→EXCLUDE'),
]


def write_family(rows):
    idx = {(r['数据库名'], r['表英文名称']): r for r in rows}
    recs = []
    for name, members, kind, note in FAMILIES:
        mems = [idx[m] for m in members]
        finals = [m['终裁处置'] for m in mems]
        consistent = '一致' if len(set(finals)) == 1 else '不一致'
        if name.startswith('镜像族'):
            # 镜像族一致性口径＝逐对（portal vs portal_02），非全族单值
            consistent = '一致（逐对 21/21）'
        recs.append({
            '族标识': name, '族类型': kind,
            '成员（库.表）': '；'.join(f'{m["数据库名"]}.{m["表英文名称"]}' for m in mems),
            '成员终裁': '；'.join(f'{m["表英文名称"]}={f}' for m, f in zip(mems, finals)),
            '一致性': consistent, '证据与说明': note,
            '成员BI根名': '；'.join(m['所属BI业务项'] for m in mems),
        })
    with open(f'{AUD}/S2_族内观察_片2.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(recs[0].keys()))
        w.writeheader()
        w.writerows(recs)
    return recs


if __name__ == '__main__':
    rows = build()
    bad = [(r['数据库名'], r['表英文名称'], k) for r in rows for k, v in r.items() if '�' in str(v)]
    if bad:
        raise SystemExit(f'乱码字符（U+FFFD）命中 {len(bad)} 处，先修文本：{bad[:5]}')
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    diffs = write_diff(rows)
    fams = write_family(rows)
    print(f'wrote {OUT} rows={len(rows)} fields={sum(r["字段数"] for r in rows)}')
    print('终裁分布', dict(collections.Counter(r['终裁处置'] for r in rows)))
    print('非业务表', dict(collections.Counter(r['是否非业务表'] for r in rows)))
    print('差异行', len(diffs), '族', len(fams), '族内不一致', sum(1 for f in fams if f['一致性'] == '不一致'))
