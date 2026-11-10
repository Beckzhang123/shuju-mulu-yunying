#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片A·cms 98 表表画像生成器（新面 64 全链判定 ＋ 沿袭面 34 一致性核定）
规则版本：K16@4c261fd（R-A41 唯一入口／R-A42 快照族／R-A43 消息族／R-A45 报表看内容／R-A40 字典三层／R-N14 三类分流／R-N5 字符集）
SP 锚：@3ab0dfe（SP2 T5 人工率≤1‰、SP3 无法判定转 S5）
输入基线：commit 5457afd（输入 md5 23469308e751ae30c4a7da3b74f42b94）

口径要点
  1) 表集合由输入件 (库,表) 精确切片，数据库名/数据源名称/表中文名取源值，零改写；
  2) 沿袭面 34 表＝跨批交叉预检.json「2.2」cms 段，逐表沿用 2.2 批 PASS 结论（R-N1/R-A9 一致性锁，禁新名禁重复建模）；
  3) 终裁处置＝逐表过字段清单后的 R-A21 四分类结论（唯一终裁列）；「机械分类器(R-A21)」列跑仓库内分类器、「已废止信号(R-A19)」列跑已废止的 R-A19——两列均为存档/召回口径，列名自带口径标记，下游禁止据此两列定性（R-A21b）；
  4) 派生：终裁 EXCLUDE→是否非业务表=是＋BI=无（技术实现表）；T1/T2/NORMAL→否＋ BI 出值（R-A41：派生列口径）；
  5) 17 列＝skill 十列在前（逐字列名）＋处置类/非业务判定(R-A19 存档信号)/判据层/排除理由/字段数/终裁处置/仲裁依据。
"""
import csv, json, collections, importlib.util
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261110_第2.4批_跨域挂载'
BATCH22 = f'{ROOT}/20261109_第2.2批_跨域挂载'
AUD = f'{TASK}/审计'
OUT = f'{TASK}/产物/S2_表画像_片A_cms.csv'
DB = 'cms'
SYS = '零售内容管理系统（cms库）'   # 2.2 批 S0_系统清单 在册（同一数据源 零售系统部_10_250_81_47_3306）

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '机械分类器(R-A21)', '已废止信号(R-A19)', '判据层', '排除理由',
        '字段数', '终裁处置', '仲裁依据']


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


RA21 = load_mod(f'{ROOT}/20261109_C维持199表全流程/审计/挂载处置分类器.py', 'ra21')
RA19 = load_mod(f'{ROOT}/20261108_生产制造域验证/审计/R_A19_文本判据分层.py', 'ra19')
JUDGE = load_mod(f'{AUD}/S2_片A_判定表.py', 'judge_a')
NEW = JUDGE.NEW


def read_source():
    """输入件切片：(库,表) → {cn, ds, fields[(en,cn)]}"""
    wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.4批.xlsx', read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    tabs = collections.OrderedDict()
    for r in rows:
        if r[6] != DB:
            continue
        tabs.setdefault(r[0], {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))
    return tabs


def read_archive22():
    """2.2 批 cms 产物（沿袭面权威结论）"""
    return {r['表英文名称']: r for r in csv.DictReader(
        open(f'{BATCH22}/产物/S2_表画像.csv', encoding='utf-8-sig')) if r['数据库名'] == DB}


def read_inherit_keys():
    """跨批交叉预检.json 的 2.2 cms 段"""
    j = json.load(open(f'{AUD}/跨批交叉预检.json', encoding='utf-8'))
    return sorted(x.split('.', 1)[1] for x in j['2.2'] if x.startswith('cms.'))


def derive(final):
    """R-A41 派生：EXCLUDE→是/无；T1,T2,NORMAL→否/BI 出值"""
    return ('是', True) if final == 'EXCLUDE' else ('否', False)


def build():
    tabs = read_source()
    arch = read_archive22()
    ale = read_inherit_keys()

    missing = set(tabs) - set(arch) - set(NEW)
    extra = (set(NEW) | set(arch)) - set(tabs)
    if missing or extra:
        raise SystemExit(f'判定表与源切片不闭合 missing={sorted(missing)} extra={sorted(extra)}')
    if set(ale) != set(arch) & set(tabs):
        raise SystemExit(f'沿袭面集合与 2.2 产物/源切片不一致 diff={set(ale) ^ (set(arch) & set(tabs))}')

    out = []
    for t, src in tabs.items():
        kind = '沿袭' if t in arch else '新面'
        if kind == '沿袭':
            a = arch[t]
            d = dict(mod=a['所属系统的功能模块'], bi=a['所属BI业务项'], role=a['表的作用'],
                     scene=a['一句话业务场景'], final='NORMAL', layer='沿袭-2.2批结论',
                     excl='', arb='源自2.2批：沿用 2.2 批 PASS 结论（R-N1 旧名/R-A9 已挂口径一致性锁），'
                                '字段集逐字复核（2.4 输入件较 2.2 输入件仅多 id＋四项审计列，业务字段零差异），'
                                '禁新名禁重复建模；BI 根名、作用、场景与本批指令零改写。')
        else:
            d = NEW[t]

        f21, why21 = RA21.classify(src['cn'], t)
        c19, layer19, _ = RA19.judge(src['cn'], t, [x[1] for x in src['f']])
        nonbiz, need_none = derive(d['final'])
        bi = '无（技术实现表）' if need_none else d['bi']
        out.append({
            '表英文名称': t, '表中文名称': src['cn'], '所属系统': SYS,
            '所属系统的功能模块': d['mod'], '所属BI业务项': bi,
            '表的作用': d['role'], '一句话业务场景': d['scene'],
            '是否非业务表': nonbiz, '数据库名': DB, '数据源名称': src['ds'],
            '机械分类器(R-A21)': f21, '已废止信号(R-A19)': c19,
            '判据层': d['layer'], '排除理由': d['excl'] if nonbiz == '是' else '',
            '字段数': len(src['f']), '终裁处置': d['final'], '仲裁依据': d['arb'],
            '_kind': kind, '_why21': why21, '_layer19': layer19,
        })
    return out


def write(rows):
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    rows = build()
    write(rows)
    print(f'wrote {OUT}')
    print(f'rows={len(rows)} fields={sum(r["字段数"] for r in rows)} '
          f'沿袭={sum(1 for r in rows if r["_kind"]=="沿袭")} 新面={sum(1 for r in rows if r["_kind"]=="新面")}')
    print('终裁分布', dict(collections.Counter(r['终裁处置'] for r in rows)))
    print('是否非业务表', dict(collections.Counter(r['是否非业务表'] for r in rows)))
    print('机械分类器(存档口径)', dict(collections.Counter(r['机械分类器(R-A21)'] for r in rows)))
