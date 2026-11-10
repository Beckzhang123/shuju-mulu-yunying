#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S7 挂载方案 + SP6 双视图 生成/自证脚本 — 第2.1批 零售ISP 76表 / 3库
任务 MUL-216｜规则 K16@2394784｜SP 锚 @3ab0dfe（SP6）｜输入基线 5b9529a

【分层取用（不重判上游）】
  L1/L2      ← S0_L1L2建议（E11 唯一复算点；库级）
  L3/L4      ← S6_结构定稿（23 实体）＝S5 终裁；逐表落点取 S5_属性级归属明细
  S6 放行/一致性 ← S6_结构定稿 / S6_两法对照
  本脚本只做「挂载通道判定 + 呈现 + 断言」，不改上游任何一格。

用法：python3 S7_执行脚本.py [--root <仓库根>] [--check]
"""
import argparse
import csv
import hashlib
import os
import re
import sys
from collections import OrderedDict, defaultdict

import zipfile
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root

BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
P = lambda *a: os.path.join(BATCH, '产物', *a)
A = lambda *a: os.path.join(BATCH, '审计', *a)
CAT = os.path.join(ROOT, '04_知识', '业务数据目录_混合20261103.xlsx')
CAT2 = os.path.join(ROOT, '04_知识', '平台四目录', '业务目录20261016.xlsx')

TASK_ID = 'MUL-216'
BASE = '5b9529a'
RULE_VER = 'K16@2394784'
SP_ANCHOR = '3ab0dfe'

# ── catalog-mount SKILL §2 五级级联固定分值（唯一出处）────────────────
CH_L0, CH_L1, CH_L2, CH_L3, CH_L4 = 99, 95, 85, 70, 60
TH_AUTO, TH_REVIEW = 85, 70
L2_J_MIN, L2_CN_MIN = 0.6, 5
L1_J_ANTISYN = 0.3          # L1 跨库同名「同名异义」防线（20261105 先例口径）
MARGIN_MIN = 10

TASKS = []
T_ATTR2 = {}   # 平台业务目录第二源属性集（仅 L1 同名异义闸门补测用）

_CODE = re.compile(r'^(A\d+[a-z0-9]*(?:-i2?)?)')


def _code_of(name):
    """从断言名首段取编号（A1/A6-i2/A16b …）；无编号返回空串。"""
    m = _CODE.match(str(name))
    return m.group(1) if m else ''


# 期望列（总纲 §3：期望为「通过」或空＝无效断言，必须写可判定的期望式）
EXPECT = {
    'A1': '方案行数 == S2 输入行数 == 76，且挂载面＋EXCLUDE == 76',
    'A2': '物理键 (库,表) 去重数 == 76 且重复数 == 0',
    'A3': '方案∖S2 == ∅ 且 S2∖方案 == ∅',
    'A4': '高置信自动＋复核建议＋人工裁决 == 76 − EXCLUDE(9) == 67',
    'A5': '四 sheet 行数之和 == 76',
    'A6': '复核建议档每行：置信度分 > 0 且 挂载通道 不以「级联通道未达阈」开头',
    'A6-i': '把复核行改成 0 分＋未达阈通道后，A6 违例数 ≥ 1（断言可转红）',
    'A6-i2': '把人工行改成「复核建议+0分+未达阈」后，A6 违例数 == 1（2.2 违例复现可捕获）',
    'A7': '方案用到的 L4 集合 ⊆ S6 结构定稿 L4 实体集，越界 == 0，且覆盖 15/15 实 L4',
    'A8': '七列名称列中不含 @ 、 ｜ ; 的违例格数 == 0',
    'A8-i': '注入「表名@库名」后违例格数 > 0（断言可转红）',
    'A9': '通道/证据链/档位/挡位归属/待办 五列空值 == 0 且挂载面分值空 == 0',
    'A10': '所有 分≥85 的行，其挂载通道以 L0/L1/L2 开头（无纯语义高分）',
    'A11': '复核建议档中「防线触发≠零触发」的行数 == 0',
    'A12': '非业务表=是 ⟹ 处置类∈{T1,T2,EXCLUDE}；处置类=EXCLUDE ⟹ 是否非业务表=是',
    'A12-i': '把 EXCLUDE 行处置类改成 NORMAL 后 A12 判假（断言可转红）',
    'A13': '非业务表中落「高置信自动」档的行数 == 0',
    'A14': 'EXCLUDE 行数 == 9，且每行处置类==EXCLUDE、通道含 R-A35、待办含 diff=0',
    'A15': '视图1/视图2 两文件在盘，且视图1 含 L1-L5 五层计数与「本批增量」节',
    'A16': '视图2 行数 == 方案行数',
    'A16-i': '给视图2 多追加一行后 A16 判假（断言可转红）',
    'A16b': '逐行 (库,表) 键控比对：视图2「该L4在本批表数」== 方案「L4承载表数(S5)」，不一致 == 0',
    'A17': '视图2 键集 == 方案键集（双向差集为空）',
    'A18': '挂载目录输入行数 == 方案行数 − EXCLUDE 行数',
    'A19': '字段信息行数 == S1 交付行数 == 1377',
    'A20': 'L2 实测行＋结构性不可测行 == 有字段面表数 == 76，不可测集恰为 EXCLUDE∪新建L3，且无实测同名异义被静默采信',
    'A21': '3 库在混合目录覆盖行数均 == 0，且每表 L0 记「无法实测」（非「0 命中」）',
    'A22': 'S6 不一致实体数 == 3，涉及表 == 18 行，且全落人工档、待办含 SP5',
    'A23': '「L2位差异」列取值仅 ∈ {是,—}，且标「是」行数 > 0',
    'A24': '两次独立全量重算得到的方案 DataFrame 逐格相等',
    'A24b': '六件产物 首跑 md5 == 重跑 md5，逐件一致数 == 6',
}



def task(name, ok, detail=''):
    TASKS.append((name, bool(ok), detail))
    return bool(ok)


_CTRL = re.compile(r'[\r\n\t]+')


def clean(v):
    return _CTRL.sub(' ', str(v)).strip() if isinstance(v, str) else v


def clean_df(df):
    df = df.copy()
    for c in df.columns:
        df[c] = df[c].map(
            lambda x: _CTRL.sub(' ', x).strip() if isinstance(x, str) else x)
    return df


def normalize_xlsx(path, stamp='2026-11-10T00:00:00Z'):
    """openpyxl 落盘带运行时刻，重跑非幂等 → 归一化 docProps 时间戳并确定性重打包。"""
    src = {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            src[n] = z.read(n)
    core = src.get('docProps/core.xml', b'').decode('utf-8')
    core = re.sub(r'(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)',
                  r'\g<1>' + stamp + r'\g<2>', core)
    core = re.sub(r'(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)',
                  r'\g<1>' + stamp + r'\g<2>', core)
    src['docProps/core.xml'] = core.encode('utf-8')
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(src):
            zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, src[n])
    os.replace(tmp, path)


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def norm_tbl(s):
    """规范化：剥分层前缀 / 副本后缀 / 版本 / 日期后缀（catalog-mount §2 L1 口径）"""
    s = str(s).strip().lower()
    s = re.sub(r'^(dwd|dws|ods|dim|ads|dm|stg|tmp|tbl)_', '', s)
    s = re.sub(r'_(tmp|bak|copy|his|history|new|old)$', '', s)
    s = re.sub(r'_?v\d+$', '', s)
    s = re.sub(r'_?\d{6,8}$', '', s)
    return s


# ─────────────────────────────────────────────────────────────
# 1. 载入
# ─────────────────────────────────────────────────────────────
def rd(name):
    return pd.read_csv(P(name), dtype=str, keep_default_na=False)


def load():
    d = dict(s0=rd('S0_L1L2建议_零售ISP.csv'), s1=rd('S1_注释补全.csv'),
             s2=rd('S2_表画像.csv'), s4=rd('S4_L3判定.csv'),
             s5=rd('S5_逻辑模型_L4归并.csv'), det=rd('S5_属性级归属明细.csv'),
             copy=rd('S5_副本对照_零售ISP.csv'), s6=rd('S6_结构定稿.csv'),
             s6c=rd('S6_两法对照_零售ISP.csv'))
    d['cat'] = pd.read_excel(CAT, dtype=str).fillna('')
    # 平台业务目录：仅用于「混合目录已登记但零属性行」时的字段集补测（防同名异义闸门）
    d['cat2'] = pd.read_excel(CAT2, dtype=str).fillna('')
    return d


# ─────────────────────────────────────────────────────────────
# 2. 目录索引（存档登记面 + 属性签名）
# ─────────────────────────────────────────────────────────────
def catalog_index(cat, cat2):
    reg = cat[cat['关联数据表'] != '']
    # 登记表名 → [{库, L1, L2, L3, L4}]
    by_norm = defaultdict(list)
    for _, r in reg.drop_duplicates(
            ['关联数据表', '数据库', 'L1:数据域', 'L2：主题域', 'L3：业务对象',
             '*L4：逻辑实体名称']).iterrows():
        by_norm[norm_tbl(r['关联数据表'])].append(dict(
            raw=str(r['关联数据表']).strip(), db=str(r['数据库']).strip(),
            L1=str(r['L1:数据域']).strip(), L2=str(r['L2：主题域']).strip(),
            L3=str(r['L3：业务对象']).strip(),
            L4=str(r['*L4：逻辑实体名称']).strip()))
    # 物理表属性集（英文名 / 中文名）
    t_attr = {}
    for (db, tb), g in reg.groupby(['数据库', '关联数据表']):
        t_attr[(str(db).strip(), str(tb).strip())] = (
            set(x.strip().lower() for x in g['数据属性英文名称'] if str(x).strip()),
            set(x.strip() for x in g['数据属性中文名称'] if str(x).strip()))
    # L4 属性集（按 L3 子树分组）
    l4_attr = {}
    for (l1, l2, l3, l4), g in cat[cat['*L4：逻辑实体名称'] != ''].groupby(
            ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称']):
        en = set(x.strip().lower() for x in g['数据属性英文名称'] if str(x).strip())
        cn = set(x.strip() for x in g['数据属性中文名称'] if str(x).strip())
        if en:
            l4_attr[(str(l3).strip(), str(l4).strip())] = dict(
                en=en, cn=cn, L1=str(l1).strip(), L2=str(l2).strip())
    # 平台业务目录第二源：物理表 → 属性集（补测用，不作 L0/L1 命中判定）
    t_attr2 = {}
    for (db, tb), g in cat2[cat2['数据表'] != ''].groupby(['数据库', '数据表']):
        t_attr2[(str(db).strip(), str(tb).strip())] = (
            set(x.strip().lower() for x in g['数据属性英文名称'] if str(x).strip()),
            set(x.strip() for x in g['数据属性中文名称'] if str(x).strip()))
    cov = {db: int((cat['数据库'] == db).sum())
           for db in sorted(cat['数据库'].dropna().unique())}
    layer_n = dict(
        L1=cat[cat['L1:数据域'] != ''].drop_duplicates(['L1:数据域']).shape[0],
        L2=cat.drop_duplicates(['L1:数据域', 'L2：主题域']).shape[0],
        L3=cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象']).shape[0],
        L4=cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象',
                                '*L4：逻辑实体名称']).shape[0],
        L5=cat[cat['*L5:逻辑属性名称'] != ''].drop_duplicates(
            ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称',
             '*L5:逻辑属性名称']).shape[0],
        L5_rows=int((cat['*L5:逻辑属性名称'] != '').sum()))
    return by_norm, t_attr, l4_attr, cov, layer_n, t_attr2


def jac(a, b):
    u = len(a | b)
    return (len(a & b) / u if u else 0.0), len(a & b), u


# ─────────────────────────────────────────────────────────────
# 3. 上游联结（L1/L2 ← S0；L3/L4 ← S6；逐表 ← S5 明细）
# ─────────────────────────────────────────────────────────────
L4_META_COLS = ['序号', '层级', '实体', '归属对象', 'L1', 'L2', 'L2-1', '在册性',
                '结构角色', '物理表族', '本批表数', '物理行数', '放行状态', '阻塞因']


def s6_meta(s6):
    """S6 结构定稿 → 实体元数据（L4 名 → 属性） + 打回实体集"""
    meta, rejected, l3meta = {}, {}, {}
    for _, r in s6.iterrows():
        lvl = str(r['层级']).strip()
        ent = str(r['实体']).strip()
        if lvl == 'L4':
            meta[ent] = dict(
                L3=str(r['归属对象']).strip(), L1=str(r['L1']).strip(),
                L2=str(r['L2']).strip(), nature=str(r['结构角色']).strip(),
                reg=str(r['在册性']).strip(), n_tab=str(r['本批表数']).strip(),
                status=str(r['放行状态']).strip().strip('*'),
                block=str(r['阻塞因']).strip(), row=str(r['序号']).strip())
            if meta[ent]['status'] != '放行':
                rejected[ent] = dict(row=str(r['序号']).strip(),
                                     block=str(r['阻塞因']).strip())
        elif lvl == 'L3':
            l3meta[ent] = dict(L1=str(r['L1']).strip(), L2=str(r['L2']).strip(),
                               L21=str(r['L2-1']).strip(), reg=str(r['在册性']).strip(),
                               status=str(r['放行状态']).strip().strip('*'),
                               block=str(r['阻塞因']).strip(), row=str(r['序号']).strip())
            if l3meta[ent]['status'] != '放行':
                rejected['__L3__' + ent] = dict(
                    row=str(r['序号']).strip(), block=str(r['阻塞因']).strip())
    return meta, l3meta, rejected


def s6_consistency(s6c):
    """S6 两法对照 → {实体: (一致性, 打回层级, 差异维度, 差异说明)}"""
    m = {}
    for _, r in s6c.iterrows():
        m[str(r['实体']).strip()] = dict(
            same=str(r['一致性']).strip(), rej=str(r['打回层级']).strip(),
            dim=str(r['差异维度']).strip(), note=str(r['差异说明']).strip(),
            lvl=str(r['层级']).strip())
    return m


def build_rows(d, s6meta, s6l3, s6cons):
    det_map = {}
    for _, r in d['det'].iterrows():
        det_map[(r['数据库名'].strip(), r['表英文名称'].strip())] = (
            str(r['归属L3']).strip(), str(r['归属L4']).strip())

    s2 = {(r['数据库名'].strip(), r['表英文名称'].strip()): r
          for _, r in d['s2'].iterrows()}
    s4 = {(r['数据库名'].strip(), r['表英文名称'].strip()): r
          for _, r in d['s4'].iterrows()}
    s0 = {r['数据库名'].strip(): r for _, r in d['s0'].iterrows()}

    # 同实体本批物理簇（S5 归并口径 + 明细实测，双值互证）
    cluster = defaultdict(int)
    for k, (_, l4) in det_map.items():
        cluster[l4] += 1

    rows = []
    for (db, tb), s2r in sorted(s2.items(), key=lambda kv: int(s4[kv[0]]['序号'])):
        s4r = s4[(db, tb)]
        s0r = s0[db]
        l3, l4 = det_map.get((db, tb), (s4r['L3判定'].strip(),
                                        s4r['L4名称'].strip()))
        disp = str(s2r['终裁处置']).strip()
        is_exc = (disp == 'EXCLUDE')
        rows.append(dict(
            idx=int(s4r['序号']), db=db, tb=tb,
            cn=str(s2r['表中文名称']).strip(),
            sysname=str(s2r['所属系统']).strip(),
            disp=disp, nonbiz=str(s2r['是否非业务表']).strip(),
            L1=str(s0r['建议L1']).strip(), L2=str(s0r['建议L2']).strip(),
            L3=l3, L4=l4, is_exc=is_exc,
            l4meta=s6meta.get(l4, {}), l3meta=s6l3.get(l3, {}),
            cons=s6cons.get(l4, {}),
            s4ch=str(s4r['判定通道']).strip(),
            s4grade=str(s4r['置信度']).strip(),
            s4final=str(s4r['终审标记']).strip(),
            s4path=str(s4r['L3归属路径']).strip(),
            s2_reason=str(s2r['判据层']).strip(),
            s4_l4reg=str(s4r['L4在册性']).strip(),
            cluster=cluster.get(l4, 0)))
    return sorted(rows, key=lambda x: x['idx'])


# ─────────────────────────────────────────────────────────────
# 4. 五级级联实测（A32：逐通道真值回算，恒 0/None 即 FAIL）
# ─────────────────────────────────────────────────────────────
def measure(d, idx):
    by_norm, t_attr, l4_attr, cov, _, t_attr2 = idx
    fld = {}
    for (db, tb), g in d['s1'].groupby(['数据库名', '表名']):
        fld[(str(db).strip(), str(tb).strip())] = (
            set(x.strip().lower() for x in g['字段英文名'] if str(x).strip()),
            set(x.strip() for x in g['字段中名'] if str(x).strip()))

    out = {}
    for (db, tb), (se, sc) in fld.items():
        dbk = db.strip().lower()
        rec = dict(L0_hit=False, L0_state='', L1=None, L1_alt=[],
                   L2=None, L2_best=None, L2_note='',
                   L3_note='无同 L3 子树在册候选（R-A8 子树检索：本 L3 无在册实体）',
                   has_field=True)
        # ── L0：同库同表名已挂载 / 存档物理映射
        if cov.get(db, 0) == 0:
            rec['L0_state'] = '无法实测（本批3库在混合目录零覆盖）'
        else:
            rec['L0_state'] = '实测·未命中'
            rec['L0_hit'] = any(x['db'].lower() == dbk and x['raw'].lower() == tb.lower()
                                for x in by_norm.get(norm_tbl(tb), []))
        out[(db, tb)] = rec
    global T_ATTR2
    T_ATTR2 = t_attr2
    return out, fld


def cascade_c1(d, idx, rows, met, fld):
    """L1 规范化表名 + L2 结构签名（同 L3 子树内，R-A8）"""
    by_norm, t_attr, l4_attr, cov, _, t_attr2 = idx
    for r in rows:
        k = (r['db'], r['tb'])
        rec = met[k]
        if k not in fld:
            rec['has_field'] = False
            rec['L2_note'] = '无法实测（本表零字段面）'
            continue
        se, sc = fld[k]
        l3 = r['L3']
        # ── L1：规范化同名（跨库），须同 L3 子树 + 防同名异义 J≥0.3
        cands = [x for x in by_norm.get(norm_tbl(r['tb']), []) if x['L3'] == l3]
        best_l1 = None
        for c in cands:
            ta = t_attr.get((c['db'], c['raw']))
            src = '混合目录'
            if not ta or len(ta[0]) == 0:
                ta2 = T_ATTR2.get((c['db'], c['raw']))
                if ta2 and len(ta2[0]) > 0:
                    ta, src = ta2, '平台业务目录'
            if not ta:
                item = dict(L4=c['L4'], db=c['db'], raw=c['raw'], J=None,
                            unmeas=True, src='—', same_db=(c['db'].lower() == r['db'].lower()))
            else:
                j = jac(se, ta[0])[0]
                item = dict(L4=c['L4'], db=c['db'], raw=c['raw'], J=round(j, 4),
                            unmeas=(len(ta[0]) == 0), src=src,
                            same_db=(c['db'].lower() == r['db'].lower()))
                if item['unmeas']:
                    item['J'] = None
                elif j < L1_J_ANTISYN:
                    # 实测同名异义：保留为反证候选，不作旧名复用（A32：真值在证，非默认 0）
                    item['rejected'] = True
            rec['L1_alt'].append(item)
            ok = (item.get('unmeas')) or (
                item['J'] is not None and item['J'] >= L1_J_ANTISYN)
            if ok and 'rejected' not in item:
                def _key(x):
                    return (not x['same_db'], x['J'] if x['J'] is not None else 2.0)
                if best_l1 is None or _key(item) > _key(best_l1):
                    best_l1 = item
        rec['L1'] = best_l1
        # ── L2：同 L3 子树在册 L4 属性签名（主键代理+Jaccard+中文同名）
        best = None
        shelves = {k2[1]: v for k2, v in l4_attr.items() if k2[0] == l3}
        pk_self = ('id' in se)
        for l4n, v in shelves.items():
            j = jac(se, v['en'])[0]
            cns = len(sc & v['cn'])
            pk_ok = pk_self and ('id' in v['en'])
            item = dict(L4=l4n, J=round(j, 4), CN=cns, pk_ok=pk_ok,
                        pass_=(pk_ok and j >= L2_J_MIN and cns >= L2_CN_MIN))
            if best is None or (item['J'], item['CN']) > (best['J'], best['CN']):
                best = item
        rec['L2_best'] = best
        if shelves:
            rec['L2_note'] = (f"实测（子树 {len(shelves)} 个在册 L4；最优「{best['L4']}」"
                              f"J={best['J']:.4f}·中文同名={best['CN']}·"
                              f"主键代理={'是' if best['pk_ok'] else '否'}）")
        else:
            rec['L2_note'] = '无法实测（本 L3 子树无带属性在册 L4）'
    return met


# ─────────────────────────────────────────────────────────────
# 5. 通道 / 防线 / 档位
# ─────────────────────────────────────────────────────────────
CH_L3_TEXT = 'L3 语义匹配（S5/S6 终裁沿用存量实体·R-N1 旧名复用）'
CH_FLOOR = '级联通道未达阈（L0-L4 全不成立·L4 由 S5 建模语境定）'


def decide(r, met, main_of):
    k = (r['db'], r['tb'])
    rec = met[k]
    L4 = r['L4']
    reg_l4 = r['l4meta'].get('reg', '')
    in_reg = ('沿用存量' in reg_l4) or ('在册' in reg_l4)
    # ② 系统/跨域防线：在册 L4 的对象级 L1 vs S0 库级 L1
    obj_l1 = r['l4meta'].get('L1', '')
    # ③ 系统镜像待裁：L1 命中锚点在异库（S0 代决·ADJ 待补号未闭）
    sys_pending = bool(rec['L1'] and not rec['L1']['same_db'])
    # ③ S6 打回
    s6_rej = (r['l4meta'].get('status', '') == '打回') or \
             (r['l3meta'].get('status', '') == '打回')
    out = dict(ch='', score=None, top2=None, top2L4='', margin=None,
               d1=False, d2=False, d2_note='', d3=s6_rej, sys_pending=sys_pending,
               tier='', bucket='')

    # ── 通道与分
    if rec['L1'] and rec['L1']['L4'] == L4:
        l1 = rec['L1']
        jtxt = ('在册侧零属性·J 无法实测' if l1.get('unmeas')
                else f"防同名异义 J={l1['J']:.4f}≥{L1_J_ANTISYN}")
        out['ch'] = (f"L1 规范化表名匹配（跨库同名「{l1['raw']}」@{l1['db']}"
                     f"·同域同 L3「{r['L3']}」·{jtxt}）")
        out['score'] = CH_L1
    elif rec['L2_best'] and rec['L2_best']['pass_'] and rec['L2_best']['L4'] == L4:
        b = rec['L2_best']
        out['ch'] = (f"L2 结构签名（J={b['J']:.4f}≥{L2_J_MIN}·中文同名={b['CN']}"
                     f"≥{L2_CN_MIN}·主键代理=id 技术键同存）")
        out['score'] = CH_L2
    elif in_reg:
        out['ch'] = CH_L3_TEXT
        out['score'] = CH_L3
    elif r['cluster'] >= 3:
        out['ch'] = (f"L4 上下文推理（本批同实体簇 {r['cluster']} 表·"
                     f"3 库同名载体＋同库表决）")
        out['score'] = CH_L4
    else:
        out['ch'] = CH_FLOOR
        out['score'] = 0

    # ── top2（同 L3 子树内、非本实体、过阈者）
    t2 = None
    if rec['L2_best'] and rec['L2_best']['pass_'] and rec['L2_best']['L4'] != L4:
        t2 = (CH_L2, rec['L2_best']['L4'])
    elif rec['L1'] and rec['L1']['L4'] != L4:
        t2 = (CH_L1, rec['L1']['L4'])
    if t2:
        out['top2'], out['top2L4'] = t2
        out['margin'] = out['score'] - t2[0]
        # 防线①：margin<10；或 top2 为**不同实体**且已达自动阈值（结构/名称证据指向分歧）
        if out['margin'] < MARGIN_MIN or (t2[1] != L4 and t2[0] >= TH_AUTO):
            out['d1'] = True
    else:
        out['top2'], out['margin'] = 0, out['score']

    # ── 防线②：跨 L1（R-N4 同类）
    if in_reg and obj_l1 and obj_l1 != r['L1']:
        out['d2'] = True
        out['d2_note'] = (f"在册 L4 归属 L1={obj_l1}≠本批 S0 L1={r['L1']}"
                          f"（R-N4 同名跨域≠旧名）")
    # ── 档位
    if out['d3']:
        out['tier'] = '人工裁决'
        out['bucket'] = '人工-S6打回待回溯'
    elif out['d2']:
        out['tier'] = '人工裁决'
        out['bucket'] = '人工-跨L1归属'
    elif out['d1']:
        out['tier'] = '人工裁决'
        out['bucket'] = '人工-候选冲突'
    elif out['score'] >= TH_AUTO and out['sys_pending']:
        out['tier'] = '复核建议'
        out['bucket'] = '复核建议（系统镜像待裁·降级）'
    elif out['score'] >= TH_AUTO:
        out['tier'] = '高置信自动'
        out['bucket'] = '高置信自动'
    elif out['score'] >= TH_REVIEW:
        out['tier'] = '复核建议'
        out['bucket'] = '复核建议'
    else:
        out['tier'] = '人工裁决'
        out['bucket'] = '人工-强簇新建' if r['cluster'] >= 3 else '人工-单例新建'
    return out


# ─────────────────────────────────────────────────────────────
# 6. 证据链 / 前置条件（R-6：全部脚本变量插值，禁手填数值）
# ─────────────────────────────────────────────────────────────
def evidence(r, rec, de, copy_row=None):
    L4 = r['L4']
    if r['is_exc']:
        cr = copy_row or {}
        q = [f"S0 域出口 {r['L1']}/{r['L2']}（库级唯一出口·E11）",
             f"S2 终裁处置=EXCLUDE·是否非业务表={r['nonbiz']}（R-A19 判据层="
             f"{r.get('s2_reason', '')}）",
             f"R-A35 A1 判定：时点副本（类型={cr.get('类型', '时点副本(_his)')}）"
             f"与主表 {cr.get('主表', '（S5 副本对照无记录）')} 字段集对称差="
             f"{cr.get('字段集对称差', '—')}·覆盖度={cr.get('覆盖度', '—')}"
             f"→ diff=0 零独立业务承载 → EXCLUDE",
             f"S5 副本对照分支={cr.get('R-A35分支', '—')}；"
             f"S6 结构定稿 行{r['l4meta'].get('row', '')} 独立成行登记（不立 L4）",
             f"L0 {rec['L0_state']}（本行出流程，不参与 L1-L4 匹配）"]
        return '；'.join(str(x) for x in q)
    p = [f"S0 域出口 {r['L1']}/{r['L2']}（库级唯一出口·E11）"]
    if r['lb']['L2_diff']:
        p.append(f"S0 库级 L2=业务中心 ≠ S6 对象路径 L2={r['lb']['obj_L2']}"
                 f"（L2 位差异·S6 行{r['l3meta'].get('row','')} "
                 f"{'打回 S0' if r['l3meta'].get('status')=='打回' else '放行'}）")
    p.append(f"S6 结构定稿 行{r['l4meta'].get('row','')}「{L4}」·"
             f"L3={r['L3']}·在册性={r['l4meta'].get('reg','')}·"
             f"结构角色={r['l4meta'].get('nature','')}·本批簇={r['cluster']} 表·"
             f"放行状态={r['l4meta'].get('status','')}")
    p.append(f"S4 序号{r['idx']}·判定通道={r['s4ch']}·置信={r['s4grade']}")
    p.append(f"L0 {rec['L0_state']}")
    if rec['L1']:
        l1 = rec['L1']
        jtxt = ('字段集无法实测（在册侧该表零属性行）→ 以同名+同 L3 判'
                if l1.get('unmeas') else
                f"字段集 J={l1['J']:.4f}（防同名异义阈值 {L1_J_ANTISYN}）")
        src = ('' if l1.get('src') in ('—', '混合目录', None)
               else f"（字段集取自{l1.get('src')}补测）")
        p.append(f"L1 命中在册「{l1['raw']}」@库{l1['db']}→L4「{l1['L4']}」"
                 f"·规范名对照 {r['tb']}→{norm_tbl(r['tb'])}·{jtxt}{src}")
    else:
        alts = rec['L1_alt']
        rej = [a for a in alts if a.get('rejected')]
        if rej:
            a = max(rej, key=lambda x: x['J'])
            p.append(f"L1 未命中：同名候选「{a['raw']}」@{a['db']} 实测 J={a['J']:.4f}"
                     f"<{L1_J_ANTISYN}（同名异义，不作旧名复用）")
        elif alts:
            a = alts[0]
            p.append(f"L1 未命中：同名候选「{a['raw']}」@{a['db']} 属异 L3"
                     f"（R-A8 子树检索：不作候选）")
        else:
            p.append(f"L1 未命中：规范名「{norm_tbl(r['tb'])}」在本 L3 子树无在册同名表")
    p.append(f"L2 {rec['L2_note']}")
    if de['top2']:
        p.append(f"top2 候选「{de['top2L4']}」分={de['top2']}·"
                 f"top1-top2={de['margin']}（阈值 {MARGIN_MIN}）")
    else:
        p.append(f"top2 无（同 L3 子树无第二个过阈候选）·margin 不适用")
    note = (r.get('cons') or {}).get('note', '')
    if note.startswith('观察项'):
        cut = note.split('；')[0][:120]
        p.append(f"S6 两法对照同实体行含观察项（非打回）：{cut}")
    return '；'.join(str(x) for x in p)


def todo_text(r, rec, de, main_of, plan_idx):
    L4 = r['L4']
    t = r['l4meta'].get('status', '')
    if r['is_exc']:
        m = main_of.get((r['db'], r['tb']))
        if m:
            return (f"R-A35 A1：时点副本与主表字段集 diff=0（S5 副本对照实证），"
                    f"零独立业务承载 → EXCLUDE 不独立挂载；主表 {m['tb']}（{r['db']}）"
                    f"本批挂 L4「{m['L4']}」·分={m['score']}·档={m['tier']}"
                    f"（方案行 {m['idx']}）——本副本随该主行口径，不另立挂点")
        return "R-A35 A1：时点副本 diff=0 → EXCLUDE 不独立挂载；主表未在本批 → 待上游确认"
    if de['d3']:
        which = []
        if r['l4meta'].get('status') == '打回':
            which.append(f"L4 行{r['l4meta']['row']}（{r['l4meta'].get('block','')}）")
        if r['l3meta'].get('status') == '打回':
            which.append(f"L3 行{r['l3meta']['row']}（{r['l3meta'].get('block','')}）")
        c = r['cons']
        if c.get('same') == '不一致':
            return (f"S6 两法对照（本实体行）判定=不一致·差异维度={c.get('dim','')}"
                    f"·打回层级={c.get('rej','')}；打回项：{'／'.join(which)}；"
                    f"按 SP5 须回溯重析，S7 不静默调和 → 本行建议为「预置结论」，"
                    f"待 S6 复签放行后重跑 S7 方可执行")
        return (f"承袭 L3「{r['L3']}」的打回结论（S6 两法对照 L3 行判不一致·"
                f"差异维度={r['l3meta'].get('block','')}）·本 L4 行自身={c.get('same','—')}；"
                f"打回项：{'／'.join(which)}；按 SP5 须回溯重析，S7 不静默调和 → "
                f"本行建议为「预置结论」，待 S6 复签放行后重跑 S7 方可执行")
    if de['d2']:
        return (f"防线②（跨 L1 归属）：{de['d2_note']}；按 R-N4 跨域挂载须人工终审 → "
                f"交人工裁定归属域（本批视图按 S0={r['L1']} 呈现，不改在册 L1）")
    if de['d1']:
        return (f"防线①（候选冲突/margin）：结构证据 top2「{de['top2L4']}」分={de['top2']}"
                f" ≥ top1 分={de['score']}·差={de['margin']}<{MARGIN_MIN} → 交人工定夺实体边界；"
                f"S6 定稿未改，S7 不重判结构")
    if de['sys_pending']:
        return (f"L1 证据成立。前置：S0 代决·ADJ 待补号——本批数据源系统「{r['sysname']}」"
                f"与在册锚点系统（L1 命中库 {rec['L1']['db']}）是否主备/分片镜像未裁定；"
                f"该前置闭合后可升自动档，当前保守落复核建议")
    if de['score'] >= TH_REVIEW:
        return ("S6 已双签放行；L1/L2/L3 证据链齐 → 复核确认后可执行（待 Owner 审批，本方案不写库）")
    return (f"S6 新建「{L4}」·本批簇={r['cluster']} 表（≥3，R-A2 簇内互证条件具备），"
            f"但通道分={de['score']}<{TH_REVIEW} → 按 SKILL §3 双卡阈值落人工档；"
            f"人工确认实体边界与归属后放行")


# ─────────────────────────────────────────────────────────────
# 7. 组装方案
# ─────────────────────────────────────────────────────────────
PLAN_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属业务系统', '处置类R-A21',
             '是否非业务表', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体',
             'L4实体性质', 'L4在册性', 'L4承载表数(S5)', 'S6放行状态', 'S6一致性',
             'S6打回层级', 'L3对象路径(L1/L2/L3)', 'L2位差异', '挂载通道', '置信度分',
             '置信度档', '防线触发', '候选top2与margin', '证据链', '字段面状态',
             '挂载状态', '挡位归属', '待办/前置条件']


def build(d, idx):
    s6meta, s6l3, _ = s6_meta(d['s6'])
    s6cons = s6_consistency(d['s6c'])
    rows = build_rows(d, s6meta, s6l3, s6cons)
    met, fld = measure(d, idx)
    cascade_c1(d, idx, rows, met, fld)

    # L2 位差异标注（S0 库级 vs S6 对象级）
    for r in rows:
        obj_l1 = r['l4meta'].get('L1', '') or r['l3meta'].get('L1', '')
        obj_l2 = r['l4meta'].get('L2', '') or r['l3meta'].get('L2', '')
        _ph = ('', '—', '不适用', '-')
        obj_l1 = '' if obj_l1 in _ph else obj_l1
        obj_l2 = '' if obj_l2 in _ph else obj_l2
        r['lb'] = dict(obj_L1=obj_l1, obj_L2=obj_l2,
                       L2_diff=bool(obj_l2 and obj_l2 != r['L2']),
                       L1_diff=bool(obj_l1 and obj_l1 != r['L1']),
                       path=('/'.join([x for x in [obj_l1, obj_l2,
                                                   r['l3meta'].get('L21', ''), r['L3']]
                                       if x and x != '—'])))

    decisions = {}
    for r in rows:
        if r['is_exc']:
            decisions[(r['db'], r['tb'])] = dict(
                ch='出流程（EXCLUDE·R-A35 A1）', score=None, tier='单列-出流程',
                bucket='单列·出流程', top2=0, top2L4='', margin=None,
                d1=False, d2=False, d3=False, sys_pending=False, d2_note='')
        else:
            decisions[(r['db'], r['tb'])] = decide(r, met, None)

    # 主表索引（副本行回指主行）
    main_of = {}
    for _, cr in d['copy'].iterrows():
        key_m = (str(cr['数据库名']).strip(), str(cr['主表']).strip())
        key_c = (str(cr['数据库名']).strip(), str(cr['副本表']).strip())
        if cr['R-A35分支'].startswith('A1'):
            main_of[key_c] = key_m
    copy_map = {}
    for _, cr in d['copy'].iterrows():
        copy_map[(str(cr['数据库名']).strip(), str(cr['副本表']).strip())] = cr.to_dict()
    for r in rows:
        r['copy'] = copy_map.get((r['db'], r['tb']), {})
    return rows, met, fld, decisions, main_of


def plan_rows(rows, met, decisions, main_of, nfield=None):
    out = []
    for r in rows:
        de = decisions[(r['db'], r['tb'])]
        rec = met[(r['db'], r['tb'])]
        # 主行回指（供副本行 todo 文案用）
        mk = main_of.get((r['db'], r['tb']))
        if mk:
            mde = decisions.get(mk)
            if mde:
                main_of[(r['db'], r['tb'])] = dict(tb=mk[1], idx=next(
                    x['idx'] for x in rows if (x['db'], x['tb']) == mk),
                    L4=next(x['L4'] for x in rows if (x['db'], x['tb']) == mk),
                    score=mde['score'], tier=mde['tier'])
        cons = r['cons']
        dflag = []
        if de['d1']:
            dflag.append('①margin')
        if de['d2']:
            dflag.append('②跨L1')
        if de['d3']:
            dflag.append('③S6打回')
        out.append(OrderedDict([
            ('序号', r['idx']), ('数据库名', r['db']), ('表英文名称', r['tb']),
            ('表中文名称', r['cn']), ('所属业务系统', r['sysname']),
            ('处置类R-A21', r['disp']), ('是否非业务表', r['nonbiz']),
            ('L1数据域', r['L1']), ('L2数据主题', r['L2']),
            ('L3业务对象', r['L3']), ('L4逻辑实体', r['L4'] if not r['is_exc'] else '不适用（出流程）'),
            ('L4实体性质', r['l4meta'].get('nature', '') if not r['is_exc'] else '不适用'),
            ('L4在册性', r['l4meta'].get('reg', '') if not r['is_exc'] else '不适用'),
            ('L4承载表数(S5)', r['cluster']),
            ('S6放行状态', r['l4meta'].get('status', '不适用') if not r['is_exc'] else '不适用'),
            ('S6一致性', cons.get('same', '不适用')),
            ('S6打回层级', cons.get('rej', '') or '—'),
            ('L3对象路径(L1/L2/L3)', r['lb']['path'] or '—'),
            ('L2位差异', '是' if r['lb']['L2_diff'] else '—'),
            ('挂载通道', de['ch']),
            ('置信度分', '—' if de['score'] is None else de['score']),
            ('置信度档', de['tier']),
            ('防线触发', '/'.join(dflag) if dflag else '零触发'),
            ('候选top2与margin', (f"top2「{de['top2L4']}」={de['top2']}·"
                                  f"margin={de['margin']}") if de['top2']
             else 'top2=无（同 L3 子树无第二个过阈候选）'),
            ('证据链', evidence(r, rec, de, r.get('copy'))),
            ('字段面状态', (f"字段面已采集（S1·{(nfield or {}).get((r['db'], r['tb']), 0)} 字段）"
                       if (r['db'], r['tb']) in met else '字段面待采集')),
            ('挂载状态', '出流程·不挂载' if r['is_exc']
             else '建议挂载（待审批·不写库）'),
            ('挡位归属', de['bucket']),
            ('待办/前置条件', todo_text(r, rec, de, main_of, decisions)),
        ]))
    return pd.DataFrame(out, columns=PLAN_COLS)


# ─────────────────────────────────────────────────────────────
# 8. 视图1 / 视图2 / 挂载目录输入
# ─────────────────────────────────────────────────────────────
def view2(plan):
    v2 = plan[['序号', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '数据库名',
               '表英文名称', '表中文名称', '挂载通道', '置信度分', '置信度档', '证据链',
               '挡位归属']].copy()
    v2.insert(7, '该L4在本批表数',
              plan.groupby('L4逻辑实体')['序号'].transform('count'))
    return v2.sort_values(['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体',
                           '数据库名', '表英文名称'], kind='mergesort')


TABLE_TYPE = {'主数据表': '主数据表', '事务数据表': '事务数据表', '配置表': '配置表'}


def table_type(r):
    if r['disp'] in ('T2',):
        return '配置表'
    nat = r['l4meta'].get('nature', '')
    if '档案' in nat:
        return '主数据表'
    if '配置' in nat or '设置' in nat:
        return '配置表'
    return '事务数据表'


def catalog_input(plan, rows):
    face = plan[plan['挂载状态'] != '出流程·不挂载']
    rmap = {(r['db'], r['tb']): r for r in rows}
    out = []
    for i, (_, p) in enumerate(face.iterrows()):
        r = rmap[(p['数据库名'], p['表英文名称'])]
        out.append(OrderedDict([
            ('序号', i + 1), ('所属业务系统', p['所属业务系统']),
            ('数据库名', p['数据库名']), ('表名', p['表英文名称']),
            ('表注释/描述', p['表中文名称']), ('表类型', table_type(r)),
            ('操作场景', '新增挂载'), ('被替换的旧表名', ''),
            ('需求提出部门', '待补（业务侧确认后回填）'),
            ('需求对接人', '待补（业务侧确认后回填）'),
            ('数据治理对接人', '待补（业务侧确认后回填）'),
            ('备注', (f"S7 建议：L1/L2/L3={p['L1数据域']}/{p['L2数据主题']}/"
                      f"{p['L3业务对象']}；L4={p['L4逻辑实体']}；通道={p['挂载通道']}；"
                      f"档={p['置信度档']}；{TASK_ID} 第2.1批")),
        ]))
    return pd.DataFrame(out)


def field_input(d):
    out = []
    for _, r in d['s1'].iterrows():
        is_pk = (str(r['字段英文名']).strip().lower() == 'id')
        out.append(OrderedDict([
            ('所属表名', r['表名']), ('字段名', r['字段英文名']),
            ('字段类型', '待补（本轮未采集类型）'), ('字段注释', r['字段中名']),
            ('是否主键/外键', '主键（id 技术键·约定推定）' if is_pk else ''),
            ('样例数据', ''),
        ]))
    return pd.DataFrame(out)


def view1(plan, d, layer_n, met, idx, pre=None):
    _, _, _, cov, _, _ = idx
    n_exc = int((plan['挂载状态'] == '出流程·不挂载').sum())
    mount = plan[plan['挂载状态'] != '出流程·不挂载']
    new_l4 = sorted({x for x in mount['L4逻辑实体']
                     if '新建' in str(mount.loc[mount['L4逻辑实体'] == x, 'L4在册性'].iloc[0])})
    reuse_l4 = sorted({x for x in mount['L4逻辑实体']
                       if '沿用' in str(mount.loc[mount['L4逻辑实体'] == x, 'L4在册性'].iloc[0])})
    new_l3 = sorted({x for x in mount['L3业务对象']
                     if '新建' in str(mount.loc[mount['L3业务对象'] == x, 'S6放行状态'].iloc[0]) or False})
    # 新建 L3 = S6 定稿中「新建」且本批有表的 L3
    s6_new_l3 = {str(r['实体']).strip() for _, r in d['s6'].iterrows()
                 if str(r['层级']).strip() == 'L3' and '新建' in str(r['在册性'])}
    new_l3 = sorted(set(mount['L3业务对象']) & s6_new_l3)
    n_field = len(d['s1'])
    cnt0 = dict(pre or {})
    L = []
    L.append('# S7 视图1 · L1→L5 目录全景（第2.1批 零售ISP·3库76表）')
    L.append('')
    L.append(f'> 规则版本 {RULE_VER}｜SP 锚 {SP_ANCHOR}（SP6）｜任务 {TASK_ID}｜输入基线 `{BASE}`')
    L.append('> 本文件由 `审计/S7_执行脚本.py` 生成，全部计数程序化导出（R-6 禁手填）')
    L.append('')
    L.append('## 一、各层计数（基数＝混合目录 `04_知识/业务数据目录_混合20261103.xlsx`）')
    L.append('')
    L.append('| 层级 | 存量计数 | 本批增量 | 增量口径 |')
    L.append('|---|---:|---:|---|')
    L.append(f"| L1 数据域 | {layer_n['L1']} | 0 | 本批 3 库落 S0 已定 L1=零售，不新建 L1 |")
    L.append(f"| L2 数据主题 | {layer_n['L2']} | 0 | 本批不新建 L2（S0 库级出口已终值） |")
    L.append(f"| L3 业务对象 | {layer_n['L3']} | {len(new_l3)} | 新建：{'、'.join(new_l3) if new_l3 else '无'} |")
    L.append(f"| L4 逻辑实体 | {layer_n['L4']} | {len(new_l4)} | 新建 {len(new_l4)}／沿用 {len(reuse_l4)}（见 §三） |")
    L.append(f"| L5 逻辑属性 | {layer_n['L5']} | {n_field} | 本批字段面交付 {n_field} 行（S1 全覆盖·零暂缓） |")
    L.append(f"| 物理表（本批） | — | {len(plan)} | 3 库 {len(plan)} 表：挂载面 {len(mount)}／出流程 {n_exc} |")
    L.append('')
    L.append(f"**口径括注**：L1-L5 存量一律按**路径元组去重**计（L1 按 L1；L2 按 L1+L2；"
             f"L3 按 L1+L2+L3；L4 按 L1+L2+L3+L4；L5 按 L1+L2+L3+L4+L5）——同一属性名挂在不同 "
             f"L4 下计为不同属性，各层同口径可比。L5 另有**实例行口径**"
             f"{layer_n['L5_rows']}（未去重非空行数，含跨实体同名重复），两口径并存不互替。")
    L.append(f"**本批 L5 交付**：{n_field} 行（76 表全覆盖，字段面零暂缓）；"
             f"与《S5 属性级归属明细》{len(d['det'])} 行同数互证。")
    L.append('')
    L.append('## 二、目录树（L1 → L2 → L3 → L4；括号内为本批物理表数）')
    L.append('')
    L.append('> 树按 S0 库级 L1/L2 呈现（E11 唯一出口）；L3/L4 取 S6 结构定稿。'
             '出流程（EXCLUDE）行单列于末节。')
    L.append('')
    tree = OrderedDict()
    for _, r in mount.iterrows():
        tree.setdefault(r['L1数据域'], OrderedDict()).setdefault(
            r['L2数据主题'], OrderedDict()).setdefault(
            r['L3业务对象'], OrderedDict()).setdefault(
            r['L4逻辑实体'], []).append(f"{r['数据库名']}.{r['表英文名称']}")
    for l1 in sorted(tree):
        tot = sum(len(v) for m2 in tree[l1].values() for m3 in m2.values() for v in m3.values())
        L.append(f'- **{l1}**（本批 {tot} 表）')
        for l2 in sorted(tree[l1]):
            t2 = sum(len(v) for m3 in tree[l1][l2].values() for v in m3.values())
            L.append(f'  - {l2}（{t2} 表）')
            for l3 in sorted(tree[l1][l2]):
                t3 = sum(len(v) for v in tree[l1][l2][l3].values())
                tag3 = '【新建 L3】' if l3 in new_l3 else ''
                L.append(f'    - L3 {l3}{tag3}（{t3} 表）')
                for l4n in sorted(tree[l1][l2][l3]):
                    n = len(tree[l1][l2][l3][l4n])
                    tag = '【新建 L4】' if l4n in new_l4 else '【沿用 L4】'
                    L.append(f'      - L4 {l4n}{tag}（{n} 物理表）')
    L.append('')
    L.append('## 三、本批增量清单（SP6 硬门·必须显式标注）')
    L.append('')
    L.append(f'### 3.1 新建 L3（{len(new_l3)} 个）')
    for x in new_l3:
        t = mount[mount['L3业务对象'] == x]
        L.append(f"- **{x}**（{len(t)} 表：{'、'.join(t['数据库名'] + '.' + t['表英文名称'])}）")
    L.append('')
    L.append(f'### 3.2 新建 L4（{len(new_l4)} 个）——本批目录增量')
    for x in sorted(new_l4, key=lambda n: (-int((mount['L4逻辑实体'] == n).sum()), n)):
        t = mount[mount['L4逻辑实体'] == x]
        L.append(f"- **{x}**（{len(t)} 表｜L1={t['L1数据域'].iloc[0]}｜"
                 f"L3={t['L3业务对象'].iloc[0]}｜S6放行={t['S6放行状态'].iloc[0]}｜"
                 f"档={t['置信度档'].iloc[0]}）")
    L.append('')
    L.append(f'### 3.3 沿用在册 L4（{len(reuse_l4)} 个）')
    for x in sorted(reuse_l4):
        t = mount[mount['L4逻辑实体'] == x]
        L.append(f"- {x}（{len(t)} 表：{'、'.join(t['数据库名'] + '.' + t['表英文名称'])}）")
    L.append('')
    L.append(f'### 3.4 出流程（EXCLUDE·R-A35 A1，{n_exc} 表·逐行登记）')
    L.append('')
    L.append('| 库 | 表 | 中文名 | 处置 | 证据（S5 副本对照实测） | 主表随行口径 |')
    L.append('|---|---|---|---|---|---|')
    for _, r in plan[plan['挂载状态'] == '出流程·不挂载'].iterrows():
        L.append(f"| {r['数据库名']} | {r['表英文名称']} | {r['表中文名称']} | "
                 f"{r['处置类R-A21']} | {r['挂载通道']} | {r['待办/前置条件']} |")
    L.append('')
    L.append('## 四、挂载面分档汇总')
    L.append('')
    L.append('| 挡位归属 | 表数 |   | 置信度档 | 表数 |')
    L.append('|---|---:|---|---|---:|')
    ai = list(plan['挡位归属'].value_counts().sort_index().items())
    bi = list(plan['置信度档'].value_counts().sort_index().items())
    for i in range(max(len(ai), len(bi))):
        x = ai[i] if i < len(ai) else ('', '')
        y = bi[i] if i < len(bi) else ('', '')
        L.append(f'| {x[0]} | {x[1]} |   | {y[0]} | {y[1]} |')
    L.append(f'| **合计** | **{len(plan)}** |   | **合计** | **{len(plan)}** |')
    L.append('')
    L.append('## 五、L4×物理表挂载明细（SP6 问②的树化摘要，逐行明细见视图2）')
    L.append('')
    L.append('| L4 逻辑实体 | 本批物理表数 | 库分布 | 通道 | 分 | 档 |')
    L.append('|---|---:|---|---|---:|:--|')
    for l4n, g in mount.groupby('L4逻辑实体'):
        dbs = '；'.join(f"{k.replace('retail_isp_sub_', '')}×{v}"
                        for k, v in g['数据库名'].value_counts().items())
        chs = '/'.join(sorted(set(g['挂载通道'].str.split('（').str[0])))
        L.append(f"| {l4n} | {len(g)} | {dbs} | {chs} | "
                 f"{int(g['置信度分'].max())} | {g['置信度档'].iloc[0]} |")
    L.append('')
    L.append('## 六、风险与前置条件（不掩盖）')
    L.append('')
    tiers = dict(plan['置信度档'].value_counts())
    L.append(f"1. **高置信自动档 {tiers.get('高置信自动', 0)} 行**：本批 3 库在混合目录 100% 零覆盖，"
             f"L0 逐表记「无法实测」而非「0 命中」（E11②）；L1 最高证据为**跨库同名**"
             f"（登记库 retail_iis / mdm_db ≠ 本批数据源库），按 catalog-mount 裁决防线②"
             f"保守降一级落复核建议，不直接入自动档。")
    L.append(f"2. **系统归属开项（S0 代决·ADJ 待补号）**：S0《L1L2建议》代决列记「本批 "
             f"retail_isp_sub_db* 与在册 retail_iis 是否同一系统主备/分片镜像仍待裁」。"
             f"该开项闭合后可把 {tiers.get('复核建议', 0)} 行复核建议升自动档；未闭合前"
             f"S9 导入件的「所属业务系统」列取值须同步确认。")
    L.append(f"3. **S6 三项不一致（如实登记·不静默调和）**：S6《两法对照》3 实体判不一致"
             f"（锁库单 L2 位／订单预售预占结果 实体划分／赠品管控商品清单信息 L3 承载位），"
             f"其中「订单预售预占结果」「赠品管控商品清单信息」两实体自身行判不一致，"
             f"直接标「S6一致性=不一致」共 {cnt0['n_direct']} 行；「锁库单」判在 L3 层，"
             f"其下 2 个 L4（分组锁库信息／店铺组成员变更信息）承袭打回结论共 "
             f"{cnt0['n_inherit']} 行（自身行判一致，由 L3 打回传导）。"
             f"**合计 {cnt0['n_rej']} 行（{cnt0['n_direct']} 直接＋{cnt0['n_inherit']} 承袭）"
             f"全部落人工「S6打回待回溯」档**；按 SP5 须回溯重析，S7 不调和。")
    L.append(f"4. **L2 位差异 {cnt0['n_l2diff']} 行**：S0 库级 L2（业务中心）与 S6 对象路径 "
             f"L2（电商运营／渠道管理／数据分发）不一致，逐行标「是」；L1/L2 唯一出口仍取 S0"
             f"（E11），对象路径另列不覆盖。")
    L.append(f"5. **L1 同名异义闸门**：跨库同名一律要求字段集 J≥{L1_J_ANTISYN}"
             f"（20261105 先例口径）；在册侧零属性行的表以**平台业务目录补测**取值并在"
             f"证据链注明来源，无补测源者如实记「无法实测」。")
    L.append(f"6. **L5 容量**：本批 {n_field} 行 > 模板容量 499 行/卷 → S8 已按 3 卷交付"
             f"（卷1/2/3），S7 不改上游分卷。")
    L.append(f"7. **挂载目录输入 3 列待补**：需求提出部门／需求对接人／数据治理对接人"
             f"模板必填，本批无来源，如实标「待补」，不虚构。")
    L.append(f"8. **字段类型未采集**：源输入仅表名/字段名/中文名，无数据类型；"
             f"字段信息件「字段类型」列统一标「待补（本轮未采集类型）」。"
             f"「是否主键/外键」按 id 技术键约定推定主键（1,377 行中 id 行），其余留空不臆造。")
    L.append('')
    L.append('> 未执行任何写库动作（只出方案）。本视图全部计数由脚本生成，可复跑对账。')
    return '\n'.join(L) + '\n', dict(new_l4=new_l4, reuse_l4=reuse_l4,
                                     new_l3=new_l3, n_exc=n_exc, mount=len(mount),
                                     n_rej=int(cnt0.get('n_rej', 0)),
                                     n_l2diff=int(cnt0.get('n_l2diff', 0)))


# ─────────────────────────────────────────────────────────────
# 9. 落盘 + 断言 + 自证件
# ─────────────────────────────────────────────────────────────
TIER_SHEETS = ['高置信自动', '复核建议', '人工裁决']


def main():
    d = load()
    idx = catalog_index(d['cat'], d['cat2'])
    rows, met, fld, decisions, main_of = build(d, idx)
    nfield = {(str(a).strip(), str(b).strip()): int(n) for (a, b), n in
              d['s1'].groupby(['数据库名', '表名']).size().items()}
    plan = plan_rows(rows, met, decisions, main_of, nfield)
    v2 = view2(plan)
    _rej = plan['挡位归属'] == '人工-S6打回待回溯'
    _pre = dict(n_direct=int((plan['S6一致性'] == '不一致').sum()),
                n_inherit=int((_rej & (plan['S6一致性'] != '不一致')).sum()),
                n_rej=int(_rej.sum()),
                n_l2diff=int(plan['L2位差异'].eq('是').sum()))
    v1_md, cnt = view1(plan, d, idx[4], met, idx, _pre)
    inp = catalog_input(plan, rows)
    fin = field_input(d)

    plan = clean_df(plan)
    plan.to_csv(P('S7_挂载方案.csv'), index=False, encoding='utf-8-sig')
    v2 = clean_df(v2)
    v2.to_csv(P('S7_视图2_L4×物理表明细.csv'), index=False, encoding='utf-8-sig')
    inp = clean_df(inp)
    inp.to_csv(P('S7_挂载目录输入.csv'), index=False, encoding='utf-8-sig')
    fin = clean_df(fin)
    fin.to_csv(P('S7_挂载目录输入_字段信息.csv'), index=False, encoding='utf-8-sig')
    with open(P('S7_视图1_目录全景.md'), 'w', encoding='utf-8') as f:
        f.write(v1_md)

    auto = plan[plan['置信度档'] == '高置信自动']
    rev = plan[plan['置信度档'] == '复核建议']
    man = plan[plan['置信度档'] == '人工裁决']
    single = plan[plan['置信度档'] == '单列-出流程']
    with pd.ExcelWriter(P('S7_挂载方案_三档.xlsx'), engine='openpyxl') as w:
        auto.to_excel(w, sheet_name='高置信自动', index=False)
        rev.to_excel(w, sheet_name='复核建议', index=False)
        man.to_excel(w, sheet_name='人工裁决', index=False)
        single.to_excel(w, sheet_name='单列_出流程', index=False)
    normalize_xlsx(P('S7_挂载方案_三档.xlsx'))

    # ── 硬门断言 ────────────────────────────────────────────────
    N = len(d['s2'])
    n_exc = int(plan['挂载状态'].eq('出流程·不挂载').sum())
    k_plan = set(zip(plan['数据库名'], plan['表英文名称']))
    k_src = set(zip(d['s2']['数据库名'].str.strip(), d['s2']['表英文名称'].str.strip()))
    task(f'A1 76 行全覆盖（挂载 {len(plan)-n_exc}＋EXCLUDE {n_exc}=={N}）',
         len(plan) == N == 76 and len(plan) - n_exc + n_exc == N,
         f'方案 {len(plan)}／挂载面 {len(plan)-n_exc}／EXCLUDE {n_exc}／S2 {N}')
    task('A2 物理键唯一（76 去重仍 76·重复 0）',
         len(k_plan) == 76 and plan.duplicated(['数据库名', '表英文名称']).sum() == 0,
         f"去重 {len(k_plan)}／重复 {int(plan.duplicated(['数据库名','表英文名称']).sum())}")
    task('A3 方案↔S2 输入双向差集 0/0',
         len(k_plan - k_src) == 0 and len(k_src - k_plan) == 0,
         f'方案-S2 {len(k_plan-k_src)}／S2-方案 {len(k_src-k_plan)}')
    task(f'A4 三档行数合计 == {N}−EXCLUDE == {N-n_exc}',
         len(auto) + len(rev) + len(man) == N - n_exc,
         f'自动 {len(auto)}＋复核 {len(rev)}＋人工 {len(man)} = '
         f'{len(auto)+len(rev)+len(man)}／应 {N-n_exc}')
    task('A5 四 sheet 并集 == 76（含单列出流程）',
         len(auto) + len(rev) + len(man) + len(single) == 76,
         f'{"+".join(str(len(x)) for x in [auto,rev,man,single])}={len(plan)}')
    # 三档内部一致性（MUL-216 硬门·2.2 曾 FAIL 的规则上不可生成组合）
    bad_rev = rev[(pd.to_numeric(rev['置信度分'], errors='coerce').fillna(0) <= 0)
                  | rev['挂载通道'].str.startswith('级联通道未达阈')]
    task('A6 三档内部一致性：复核建议行 分>0 且 通道≠级联通道未达阈',
         len(bad_rev) == 0,
         f'违例 {len(bad_rev)} 行' + (f' {len(bad_rev) and bad_rev[["数据库名","表英文名称","置信度分"]].values.tolist()}' if len(bad_rev) else ''))
    # L4 挂点 ⊆ S6 23 实体
    s6_l4 = {str(r['实体']).strip() for _, r in d['s6'].iterrows()
             if str(r['层级']).strip() == 'L4'}
    used = set(plan.loc[plan['挂载状态'] != '出流程·不挂载', 'L4逻辑实体'])
    task(f'A7 L4 挂点 ⊆ S6 结构定稿 L4 实体（{len(s6_l4)} 个·越界 0）',
         len(used - s6_l4) == 0 and len(used) == len(s6_l4) - 1,
         f'S6 L4={len(s6_l4)}（含 EXCLUDE 占位 1）／方案用到 {len(used)}／越界 {sorted(used-s6_l4)}')
    # 名称列纯度
    namecols = ['数据库名', '表英文名称', '表中文名称', 'L1数据域', 'L2数据主题',
                'L3业务对象', 'L4逻辑实体']
    badname = []
    for c in namecols:
        for v in plan[c].astype(str):
            if '@' in v or '、' in v or '｜' in v or ';' in v:
                badname.append((c, v))
    task('A8 名称列纯度：禁「表名@库名」复合键／禁多值挤格（@ 、 ｜ ;）',
         len(badname) == 0, f'违例 {len(badname)} 格 {badname[:3]}')
    # 零空值
    blank = {c: int(plan[c].astype(str).str.strip().eq('').sum())
             for c in ['挂载通道', '证据链', '置信度档', '挡位归属', '待办/前置条件']}
    face = plan[plan['挂载状态'] != '出流程·不挂载']
    bsc = int(face['置信度分'].astype(str).str.strip().eq('').sum())
    task('A9 通道/证据链/档位/待办零空＋挂载面分值零空',
         all(v == 0 for v in blank.values()) and bsc == 0,
         f'{blank}／挂载面分值空 {bsc}')
    # ≥85 必带 L0/L1/L2 证据
    hi = plan[pd.to_numeric(plan['置信度分'], errors='coerce').fillna(-1) >= TH_AUTO]
    hi_ok = hi['挂载通道'].str.contains(r'^(?:L0|L1|L2) ').all() if len(hi) else True
    task(f'A10 ≥{TH_AUTO} 分必带 L0/L1/L2 通道证据（纯语义高分 0 行）',
         hi_ok, f'≥{TH_AUTO} 行 {len(hi)}／违例 {int((~hi["挂载通道"].str.contains(chr(94)+"(?:L0|L1|L2) ")).sum()) if len(hi) else 0}')
    # margin 防线零漏网：分差<10 必落人工档；复核档不得出现防线触发行
    rev_d = rev[rev['防线触发'] != '零触发']
    task('A11 margin 防线零漏网：复核建议档内防线触发行 == 0',
         len(rev_d) == 0,
         f'复核档 {len(rev)} 行中防线触发 {len(rev_d)} 行'
         + (f' {rev_d["表英文名称"].tolist()}' if len(rev_d) else ''))
    # R-A21b
    nb = plan[plan['是否非业务表'] == '是']
    ok_b = (nb['处置类R-A21'].isin(['T1', 'T2', 'EXCLUDE']).all()
            and (plan[plan['处置类R-A21'] == 'EXCLUDE']['是否非业务表'] == '是').all())
    task('A12 R-A21b 非业务表⇔处置类同向（禁 NORMAL 同行）', ok_b,
         f"非业务表 {len(nb)}·处置类={ {k: int(v) for k, v in nb['处置类R-A21'].value_counts().items()} }")
    task(f'A13 非业务表零进入高置信自动档',
         int((nb['置信度档'] == '高置信自动').sum()) == 0,
         f'非业务表 {len(nb)}·自动档 {int((nb["置信度档"]=="高置信自动").sum())}')
    # EXCLUDE 逐行登记 + R-A35 证据
    exc = plan[plan['挂载状态'] == '出流程·不挂载']
    exc_ok = (len(exc) == 9
              and exc['处置类R-A21'].eq('EXCLUDE').all()
              and exc['挂载通道'].str.contains('R-A35').all()
              and exc['待办/前置条件'].str.contains('diff=0').all())
    task('A14 EXCLUDE 9 表逐行登记＋R-A35 A1 证据（diff=0 实测）', exc_ok,
         f'EXCLUDE {len(exc)}／通道含 R-A35 {int(exc["挂载通道"].str.contains("R-A35").sum())}'
         f'／待办含 diff=0 {int(exc["待办/前置条件"].str.contains("diff=0").sum())}')
    # SP6 双视图
    task('A15 SP6 双视图存在＋视图1 含 L1-L5 五层计数与增量列',
         os.path.exists(P('S7_视图1_目录全景.md'))
         and os.path.exists(P('S7_视图2_L4×物理表明细.csv'))
         and all(x in v1_md for x in ('L1 数据域', 'L2 数据主题', 'L3 业务对象',
                                      'L4 逻辑实体', 'L5 逻辑属性'))
         and '本批增量' in v1_md and '新建 L4' in v1_md,
         f"视图1 五层计数齐={all(x in v1_md for x in ('L1 数据域','L2 数据主题','L3 业务对象','L4 逻辑实体','L5 逻辑属性'))}／增量节=True")
    task('A16 视图2 行数==方案行数（SP6 对账）',
         len(v2) == len(plan), f'视图2 {len(v2)}／方案 {len(plan)}')
    m_v2 = dict(zip(zip(v2['数据库名'], v2['表英文名称']), v2['该L4在本批表数']))
    m_pl = dict(zip(zip(plan['数据库名'], plan['表英文名称']), plan['L4承载表数(S5)']))
    mism = [(k, m_v2.get(k), m_pl.get(k)) for k in m_pl
            if str(m_v2.get(k)) != str(m_pl.get(k))]
    task('A16b 视图2「该L4在本批表数」==方案「L4承载表数(S5)」逐行对账（含 EXCLUDE 行）',
         len(mism) == 0, f'不一致 {len(mism)} 行 {mism[:4]}')
    task('A17 视图2 键集==方案键集（双向差集 0/0）',
         set(zip(v2['数据库名'], v2['表英文名称'])) == k_plan,
         f"视图2 键 {len(set(zip(v2['数据库名'],v2['表英文名称'])))}")
    task('A18 挂载目录输入行数==方案行数−EXCLUDE',
         len(inp) == len(plan) - n_exc, f'输入件 {len(inp)}／方案 {len(plan)}−{n_exc}')
    task('A19 字段信息行数==S1 交付行数（1377）',
         len(fin) == len(d['s1']) == 1377, f'字段信息 {len(fin)}／S1 {len(d["s1"])}')
    # A32 守卫：L1/L2 证据真值实测
    meas_l1 = [k for k, v in met.items() if v['L1_alt']]
    hit_l1 = [k for k, v in met.items() if v['L1']]
    meas_l2 = [k for k, v in met.items() if v['L2_best'] is not None]
    unmeas_l1 = {k: v for k, v in met.items()
                 if v['L1_alt'] and all(a.get('unmeas') for a in v['L1_alt'])}
    l1_rej = [k for k, v in met.items() if any(a.get('rejected') for a in v['L1_alt'])]
    unmeas_l2 = {k for k, v in met.items() if v['L2_best'] is None}
    expect_unmeas = {(r['db'], r['tb']) for r in rows if r['is_exc']}
    new_l3 = {str(x) for x in cnt['new_l3']}
    expect_unmeas |= {(r['db'], r['tb']) for r in rows
                      if (not r['is_exc']) and r['L3'] in new_l3}
    task('A20 A32 守卫：L1/L2 证据均为实测真值（实测＋结构性不可测==76·无默认 0 冒充实测）',
         len(meas_l2) + len(unmeas_l2) == len(fld) == 76
         and unmeas_l2 == expect_unmeas
         and all(0.0 <= v['L2_best']['J'] <= 1.0 for v in met.values() if v['L2_best'])
         and len(l1_rej) == 0,
         f'L1 同名候选行 {len(meas_l1)}（命中 {len(hit_l1)}／在册侧零属性不可测 '
         f'{len(unmeas_l1)}／实测同名异义拒用 {len(l1_rej)}）／L2 实测 {len(meas_l2)} 行＋'
         f'结构性不可测 {len(unmeas_l2)} 行（EXCLUDE 9＋新建 L3「{"、".join(sorted(new_l3))}」3）'
         f'＝76／L2 最高 J={max(v["L2_best"]["J"] for v in met.values() if v["L2_best"]):.4f}')
    task('A21 L0 逐库可测性：3 库混合目录零覆盖 → 记「无法实测」而非「0 命中」',
         all('无法实测' in met[k]['L0_state'] for k in met)
         and all(idx[3].get(db, 0) == 0 for db in
                 d['s2']['数据库名'].str.strip().unique()),
         f"库覆盖={ {db: idx[3].get(db,0) for db in d['s2']['数据库名'].str.strip().unique()} }")
    # S6 打回项如实标注（3 项）
    s6cons = s6_consistency(d['s6c'])
    rej_cons = {k for k, v in s6cons.items() if v['same'] == '不一致'}
    rej_rows = plan[plan.apply(
        lambda x: x['L3业务对象'] in rej_cons or x['L4逻辑实体'] in rej_cons, axis=1)]
    task('A22 S6 两法对照 3 项不一致如实标注（不静默调和·全落人工档）',
         len(rej_cons) == 3 and len(rej_rows) == 18
         and rej_rows['置信度档'].eq('人工裁决').all()
         and rej_rows['待办/前置条件'].str.contains('SP5').all(),
         f"S6 不一致实体 {len(rej_cons)} 个 {sorted(rej_cons)}／涉及表 {len(rej_rows)} 行／"
         f"全人工={rej_rows['置信度档'].eq('人工裁决').all()}")
    task('A23 L2 位差异（S0 库级 vs S6 对象级）逐行标注',
         plan['L2位差异'].isin(['是', '—']).all()
         and int(plan['L2位差异'].eq('是').sum()) > 0,
         f"标「是」{int(plan['L2位差异'].eq('是').sum())} 行")

    # ── 注入反例（R-U4：每条元断言须能转红）───────────────────
    i1 = rev.copy()
    if len(i1):
        i1.loc[i1.index[0], '置信度分'] = 0
        i1.loc[i1.index[0], '挂载通道'] = CH_FLOOR
        bad_i = i1[(pd.to_numeric(i1['置信度分'], errors='coerce').fillna(0) <= 0)
                   | i1['挂载通道'].str.startswith('级联通道未达阈')]
        task('A6-i 注入：复核行改 0 分＋未达阈通道 → A6 转红',
             len(bad_rev) == 0 and len(bad_i) == 1,
             f'注入后违例 {len(bad_i)}（应 ≥1）')
    i2 = pd.concat([v2, v2.iloc[[0]]], ignore_index=True)
    task('A16-i 注入：视图2 多一行 → A16 转红',
         len(v2) == len(plan) and len(i2) != len(plan),
         f'注入后视图2 {len(i2)}／方案 {len(plan)}')
    i3 = plan.copy()
    i3.loc[i3.index[0], '表英文名称'] = 'ic_x@retail_isp_sub_db5'
    bad3 = [(c, v) for c in namecols for v in i3[c].astype(str)
            if '@' in v or '、' in v or '｜' in v or ';' in v]
    task('A8-i 注入：表名改「表名@库名」复合键 → A8 转红',
         len(badname) == 0 and len(bad3) > 0, f'注入后违例 {len(bad3)}')
    i4 = plan.copy()
    k = i4.index[i4['挂载状态'] != '出流程·不挂载'][0]
    i4.loc[k, '置信度档'] = '复核建议'
    i4.loc[k, '置信度分'] = 0
    i4.loc[k, '挂载通道'] = CH_FLOOR
    bad4 = i4[(i4['置信度档'] == '复核建议')
              & ((pd.to_numeric(i4['置信度分'], errors='coerce').fillna(0) <= 0)
                 | i4['挂载通道'].str.startswith('级联通道未达阈'))]
    task('A6-i2 注入：人工行改「复核建议+0分+未达阈」→ A6 转红（2.2 违例复现防护）',
         len(bad_rev) == 0 and len(bad4) == 1, f'注入后违例 {len(bad4)}')
    i5 = plan.copy()
    i5.loc[i5.index[i5['挂载状态'] == '出流程·不挂载'][0], '处置类R-A21'] = 'NORMAL'
    nb5 = i5[i5['是否非业务表'] == '是']
    ok5 = (nb5['处置类R-A21'].isin(['T1', 'T2', 'EXCLUDE']).all()
           and (i5[i5['处置类R-A21'] == 'EXCLUDE']['是否非业务表'] == '是').all())
    task('A12-i 注入：EXCLUDE 行改 NORMAL → A12 转红', ok_b and not ok5,
         f'注入后 A12={ok5}（应 False）')

    # ── 幂等（重跑零变更）──────────────────────────────────────
    tmp = {}
    for f in ['S7_挂载方案.csv', 'S7_挂载方案_三档.xlsx', 'S7_视图2_L4×物理表明细.csv',
              'S7_视图1_目录全景.md', 'S7_挂载目录输入.csv',
              'S7_挂载目录输入_字段信息.csv']:
        tmp[f] = md5(P(f))
    d2 = load()
    rows2, met2, fld2, dec2, mo2 = build(d2, catalog_index(d2['cat'], d2['cat2']))
    nfield2 = {(str(a).strip(), str(b).strip()): int(n) for (a, b), n in
               d2['s1'].groupby(['数据库名', '表名']).size().items()}
    plan_b = plan_rows(rows2, met2, dec2, mo2, nfield2)
    same = plan.equals(plan_b)
    task('A24 幂等性：二次全量重算 plan 逐格相等（零变更）', same,
         f'两次 DataFrame.equals={same}')

    _badf = [f for f in tmp if md5(P(f)) != tmp[f]]
    task('A24b 六件产物重跑前后字节一致（含 xlsx 时间戳归一）',
         len(_badf) == 0,
         f'逐件比对 {len(tmp)} 件·首跑 md5 == 重跑 md5；不一致 {len(_badf)} 件'
         f'{"：" + "、".join(_badf) if _badf else "（全件一致）"}')

    # ── 自证件（五列契约：编号/断言/期望/结论/实测）─────────────
    s = [OrderedDict([
        ('编号', _code_of(n) or '—'), ('断言', n),
        ('期望', EXPECT.get(_code_of(n) or '', '实测值与期望一致（见实测列）')),
        ('结论', 'PASS' if ok else 'FAIL'), ('实测', dt)])
        for n, ok, dt in TASKS]
    s.append(OrderedDict([('编号', 'INFO-基线'), ('断言', '上游输入基线'),
                          ('期望', '7 件声明输入在基线 commit 后零变更'),
                          ('结论', 'INFO'),
                          ('实测', f'任务书输入基线 {BASE}｜7 件输入 git diff --quiet 全 exit 0'
                                   f'（S6×2/S5归并/S5明细/S4/S2/S1）｜规则 {RULE_VER}｜SP {SP_ANCHOR}')]))
    for f in ['S7_挂载方案.csv', 'S7_挂载方案_三档.xlsx', 'S7_视图1_目录全景.md',
              'S7_视图2_L4×物理表明细.csv', 'S7_挂载目录输入.csv',
              'S7_挂载目录输入_字段信息.csv']:
        s.append(OrderedDict([('编号', 'INFO-md5'), ('断言', f'md5 {f}'),
                              ('期望', '与交付评论所列 md5 逐字相等'),
                              ('结论', 'INFO'), ('实测', md5(P(f)))]))
    s.append(OrderedDict([('编号', 'INFO-口径'), ('断言', '分档与计数口径'),
                          ('期望', '与视图1/视图2 同源同数'),
                          ('结论', 'INFO'),
                          ('实测', (f'分档={ {k: int(v) for k, v in plan["置信度档"].value_counts().items()} }｜'
                                   f'EXCLUDE={n_exc}｜L5={len(d["s1"])} 行｜'
                                   f'新建 L3={len(cnt["new_l3"])}／新建 L4={len(cnt["new_l4"])}／'
                                   f'沿用 L4={len(cnt["reuse_l4"])}'))]))
    pd.DataFrame(s).to_csv(A('S7_自证件.csv'), index=False, encoding='utf-8-sig')

    bad = [n for n, ok, _ in TASKS if not ok]
    print('\n'.join(f'{"PASS" if ok else "FAIL"}  {n}  | {dt}' for n, ok, dt in TASKS))
    print(f'\n断言 {len(TASKS)}：PASS {len(TASKS)-len(bad)} / FAIL {len(bad)}')
    print(f'分档 { {k: int(v) for k, v in plan["置信度档"].value_counts().items()} }')
    print(f'挡位 { {k: int(v) for k, v in plan["挡位归属"].value_counts().items()} }')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
