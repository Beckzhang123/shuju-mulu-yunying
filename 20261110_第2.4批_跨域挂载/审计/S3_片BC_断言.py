# -*- coding: utf-8 -*-
"""
第2.4批 S3 片B+C 自证件生成器（MUL-262）
读主件 → 跑断言 → 每条断言内建「注入反例」实跑（改坏产物副本 → 断言必须返红）。
输出：审计/S3_片BC_自证件_快速版.csv

写法纪律（R-2 沉淀，沿用片A）：断言必须可失败——注入后仍未返红的断言，本生成器自行判 FAIL。
禁恒真式；断言体必须真实触及被检对象单元格/计数/口径。
"""
import copy
import csv
import hashlib
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
MAIN = os.path.join(PROD, 'S3_L4归属候选_片BC.csv')
OUT = os.path.join(AUD, 'S3_片BC_自证件_快速版.csv')
SCRIPT = os.path.join(AUD, 'S3_片BC_执行脚本.py')
NOTE = os.path.join(AUD, 'S3_片BC_审计说明.md')
S2B = os.path.join(PROD, 'S2_表画像_片B_pms.csv')
S2C = os.path.join(PROD, 'S2_表画像_片C_mdm零散.csv')
S0 = os.path.join(PROD, 'S0_域剖面分派表.csv')
A22 = os.path.join(ROOT, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv')
A23 = os.path.join(ROOT, '20261109_第2.3批_跨域挂载/产物/S3_L4归属候选.csv')

STATUS_WL = ['新建候选', '新建L3候选', '新建L4候选', '在册L4',
             'EXCLUDE出流程（不建 L4）', '转S5终裁中']
BANNED = ['转S5待定', '待人工', '暂缓', '挂起']  # 禁词清单（BANNED）＃豁免 ——定义性出现，扫描时以本行自识别
INHERIT_N = 6
N_ROWS = 126
SNAP_RE = r'(_lwh_\d{8}|_bk\d{6,8}|_\d{8}|_his$|_snap$|_history$|_backup$)'


def read(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


ROWS = read(MAIN)
HEADER = list(ROWS[0].keys())
S2ROWS = read(S2B) + read(S2C)
S2KIND = {}
for r in S2ROWS:
    S2KIND[(r['数据库名'], r['表英文名称'])] = dict(
        final=r['终裁处置'], layer=r['判据层'], fields=r['字段数'],
        nonbiz=r.get('是否非业务表', ''))
S0ROWS = {(r['数据库名'], r['表英文名称']): (r['建议L1数据域'], r['建议L2数据主题'])
          for r in read(S0) if not r['数据库名'].startswith('【')}
A22R = {(r['数据库名'], r['表英文名称']): r for r in read(A22)}
A23R = {(r['数据库名'], r['表英文名称']): r for r in read(A23)}


def col(rows, name):
    return [r[name] for r in rows]


PERMISSIVE_EMPTY = {'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '候选Top3（含分值）'}


def blank_cells_strict(rows):
    return sum(1 for r in rows for c in HEADER
               if c not in PERMISSIVE_EMPTY and not str(r.get(c, '') or '').strip())


# ── 断言：(号, 内容, 判据函数, 注入函数, 注入说明) ────────────────────────────
def ev_a1(rows):
    """行数 126 ＝ S2 片B 56 ＋ 片C 70 键集（双向差集 0）。"""
    n = len(rows)
    keys = {(r['数据库名'], r['表英文名称']) for r in rows}
    s2k = set(S2KIND)
    per_db = {}
    for r in rows:
        per_db[r['数据库名']] = per_db.get(r['数据库名'], 0) + 1
    ok = n == N_ROWS and len(keys) == N_ROWS and keys == s2k
    return (ok, f'主件 {n} 行／唯一键 {len(keys)}／与 S2 键集 缺{len(s2k - keys)} 多{len(keys - s2k)}；'
                f'逐库={per_db}')


def inj_a1(rows):
    return rows[:-1]


def ev_a2(rows):
    """SP3 状态列 ⊂ 六值白名单。"""
    bad = [r['SP3状态'] for r in rows if r['SP3状态'] not in STATUS_WL]
    return (not bad, f'越界取值 {len(bad)} 项{("：" + "、".join(sorted(set(bad)))) if bad else ""}；'
                     f'实测取值集={sorted(set(col(rows, "SP3状态")))}')


def inj_a2(rows):
    rows = copy.deepcopy(rows)
    rows[5]['SP3状态'] = '转S5待定'   # ＃豁免 注入载荷（反例值）
    return rows


EXEMPT_MARK = '＃豁免'


def _scan_file(path, exempt_marker=EXEMPT_MARK):
    hits = []
    txt = open(path, encoding='utf-8', errors='replace').read()
    for w in BANNED:
        for i, line in enumerate(txt.split('\n'), 1):
            if w in line and exempt_marker not in line:
                hits.append(f'{os.path.basename(path)}:{i}:{w}')
    return hits


def ev_a3(rows):
    """禁词扫描覆盖**全部五件交付**（主件/自证件/脚本/断言/审计说明），不只是主表。

    - 主件 CSV：全列全格逐格扫（不过滤列）；
    - 自证件 CSV：只扫「实测值/证据」「注入复跑结果」两列（「断言内容/注入反例」列按设计
      必须写出禁词本身，属定义性出现）；
    - 脚本/断言/说明 MD：逐行扫，正当出现须打 ＃豁免 标记。
    """
    hits = []
    for r in rows:
        for c, v in r.items():
            for w in BANNED:
                if w in str(v or ''):
                    hits.append(f"主件.{r['表英文名称']}.{c}:{w}")
    if os.path.exists(OUT):
        for i, r in enumerate(read(OUT), 2):
            if r.get('断言号') in ('A2', 'A3'):   # 禁词清单自证的元断言（其描述/载荷按定义含禁词）
                continue
            for c in ('实测值/证据', '注入复跑结果'):
                for w in BANNED:
                    if w in str(r.get(c, '') or ''):
                        hits.append(f'自证件:{i}.{c}:{w}')
    files = [SCRIPT, os.path.join(AUD, 'S3_片BC_断言.py'), NOTE]
    for p in files:
        if os.path.exists(p):
            hits += _scan_file(p)
    # OUT 是「本断言正在生成的」自证件：首次运行时必然不存在，故只核「已存在则扫」，
    # 不进 missing 集（否则断言在首跑恒 FAIL——那是恒假而非可失败）。NOTE 必须存在。
    missing = [os.path.basename(p) for p in [MAIN] + files if not os.path.exists(p)]
    return (not hits and not missing,
            f'扫主件 {len(rows)} 行×{len(HEADER)} 列全格＋自证件结果列＋脚本/断言/说明 '
            f'{len(files) - len([x for x in missing if x in [os.path.basename(p) for p in files]])} 件；'
            f'未落件={missing or "无"}；禁词命中 {len(hits)} 处'
            + (('：' + '；'.join(hits[:5])) if hits else ''))


def inj_a3(rows):
    rows = copy.deepcopy(rows)
    rows[10]['最终建议'] += '（暂缓）'   # ＃豁免 注入载荷（反例值）
    return rows


SUBST_RE = re.compile(r'(?:实质重合|实质交集)\s*(\d+)\s*项')


def subst_count(ev):
    m = SUBST_RE.search(ev or '')
    return int(m.group(1)) if m else -1


def ev_a4(rows):
    """R-A30 实质口径（片BC 强化版，派发单硬门 3）：**每一行**都要给
    「阈值来历（阈判据＋数值）＋改判反例」，且在册L4 行还要给 L3 名＋L4 名＋属性匹配数。
    新建L4候选行需给「不覆盖证明＋匹配数（显式 0 或低于弱证据线）＋定名依据」。
    EXCLUDE／沿袭行按各自通道给对应口径（EXCLUDE 不出匹配面；沿袭行给前批指针）。
    """
    bad, n_adopt, n_new, n_inh, n_ex = [], 0, 0, 0, 0
    for r in rows:
        ev = r['证据指针']
        has_th = '阈判据' in ev
        has_counter = '改判反例' in ev
        if not (has_th and has_counter):
            bad.append(f"{r['表英文名称']}(阈判据={has_th},反例={has_counter})")
            continue
        if r['沿袭标记'] != '本批判定':
            n_inh += 1
            if '证据指针原文' not in ev:
                bad.append(f"{r['表英文名称']}(沿袭缺前批证据原文)")
        elif r['SP3状态'] == 'EXCLUDE出流程（不建 L4）':
            n_ex += 1
        elif r['SP3状态'] == '在册L4':
            n_adopt += 1
            if not ('目录侧 L3「' in ev and 'L4「' in ev and subst_count(ev) >= 0):
                bad.append(f"{r['表英文名称']}(在册L4 证据三项不齐)")
        elif r['SP3状态'] == '新建L4候选':
            n_new += 1
            if not ('不覆盖证明' in ev and '定名依据' in ev
                    and re.search(r'实质重合\s*(0\s*项|rci=\d+)', ev)):
                bad.append(f"{r['表英文名称']}(新建候选三项不齐)")
    empty = (n_adopt + n_new) == 0
    return (not bad and not empty,
            f'逐行阈判据＋改判反例：缺口 {len(bad)} 行；分桶 在册L4 {n_adopt}／新建候选 {n_new}／'
            f'沿袭 {n_inh}／EXCLUDE {n_ex}；沿袭行另核前批证据原文'
            + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a4(rows):
    rows = copy.deepcopy(rows)
    r = next(x for x in rows if x['SP3状态'] == '新建L4候选' and '不覆盖证明' in x['证据指针'])
    r['证据指针'] = '本表为新实体，参见 S2 表画像；阈判据：见审计说明；改判反例：见审计说明'
    return rows


def ev_a5(rows):
    """R-A30 反表名自证（静态面）：**凡给出具体候选名的行**都须有实质属性重合（rci≥2），
    仅表名/路径/同库承重者必须为 0。

    分母口径说明：本片 `在册L4` 为 0 行（见审计说明 §五），若只取采纳行则本断言恒真（0/0）。
    故分母取「给出具体在册候选名的行」（在册L4 ＋ T4候选保留 ＋ 沿袭引用的前批候选名），
    这才是 R-A30 要守的「采纳/推荐依据」面；占位值（以「（」开头，如 T2 挂靠槽位）不计。
    """
    cand_face = [r for r in rows
                 if not r['L4候选Top1'].startswith('（')
                 and r['SP3状态'] != '新建L4候选']   # 新建候选无在册名可采纳，其 0 匹配即不覆盖证明
    nameonly = []
    for r in cand_face:
        if r['沿袭标记'] != '本批判定':
            continue   # 沿袭行的属性证据责任在前批（A7 已核前批 pointer 原文）
        cnt = subst_count(r['证据指针'])
        if cnt < 2:
            nameonly.append(f"{r['表英文名称']}(实质重合{cnt})")
    denom = sum(1 for r in cand_face if r['沿袭标记'] == '本批判定')
    ratio = (len(nameonly) / denom) if denom else 0.0
    return (denom > 0 and ratio <= 0.05,
            f'候选面（具体候选名·本批判定）{denom} 行／沿袭引用 {len(cand_face) - denom} 行；'
            f'仅表名承重 {len(nameonly)} 行；占比 {ratio:.4f}（阈值 0.05）'
            + ('' if not nameonly else '：' + '；'.join(nameonly[:3])))


def inj_a5(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['SP3状态'] == '在册L4':
            r['证据指针'] = ('目录侧 L3「零售/门店运营/市场费用信息」/ L4「渠道运营费用」；'
                             '名称相似0.95；证据类型=表名；阈判据：略；改判反例：略')
            return rows
    # 无在册行：取一行「本批判定 + 具体候选名」的行，把证据换成仅表名承重
    for r in rows:
        if r['沿袭标记'] == '本批判定' and not r['L4候选Top1'].startswith('（') \
                and r['SP3状态'] != '新建L4候选':
            r['证据指针'] = ('目录侧 L3「x」/ L4「y」；名称相似0.95；证据类型=表名；'
                             '阈判据：略；改判反例：略')
            return rows
    rows[0]['证据指针'] = '只有路径'
    return rows


LAST_PROBE = None
LAST_BASE_TOP = None


def ev_a6(rows):
    """R-A30 反表名自证（动态注入）：把探针表的表名/中文名/BI 换成不相关词后重跑匹配，
    候选与合分必须变化；且主件同行 Top3 须含原名 Top1（引擎与主件同源）。"""
    sys.path.insert(0, AUD)
    import importlib.util
    spec = importlib.util.spec_from_file_location('s3bc', SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    ent = m.load_catalogs()
    EC = {e: m.mk_cn(v['cn']) for e, v in ent.items()}
    EE = {e: m.mk_en(v['en']) for e, v in ent.items()}
    df = m.build_df(EC)
    # 字段面：从 git 锚定的 S1 读（与执行脚本同源）
    s1 = m.read_csv_bytes(m.gitshow(m.PIN_S1[0], m.PIN_S1[1]))
    fields = m.load_fields(s1)
    filed = {r['表英文名称']: r for r in rows if r['沿袭标记'] == '本批判定'}
    target = None
    for r in S2ROWS:
        k = (r['数据库名'], r['表英文名称'])
        if r['终裁处置'] != 'NORMAL' or k[1] not in filed:
            continue
        f = filed[k[1]]
        if f['候选Top3（含分值）'] in ('—', '') or '实质重合' not in f['证据指针']:
            continue
        if not re.search(r'证据类型=[^；]*表名', f['证据指针']):
            continue     # 探针必须取「表名实际参与打分」的行，否则改名不动结论＝断言恒假
        if len([1 for c in fields[k]['cn'] if len(m.canon(c)) >= 2]) < 8:
            continue
        l1, l2 = S0ROWS[k]
        target = (r, k, l1, l2)
        break
    assert target, '探针选取失败：本片无满足条件的 NORMAL 行（断言无法执行＝不可信）'
    r0, k, l1, l2 = target
    base, _ = m.evaluate({**r0, '数据库名': k[0], '表英文名称': k[1]}, fields[k], ent, EC, EE, l1, l2, df, m.MAX_DF)
    base_top = base[0]['entity'] if base else '（无）'
    mut = dict(r0)
    mut['表英文名称'] = 'zzz_unrelated_probe_xyz'
    mut['表中文名称'] = '无关词探针'
    mut['所属BI业务项'] = '无关词探针'
    got, _ = m.evaluate(mut, fields[k], ent, EC, EE, l1, l2, df, m.MAX_DF)
    got_top = got[0]['entity'] if got else '（无）'
    changed = (got_top != base_top) or ((got[0]['comp'] if got else 0) != (base[0]['comp'] if base else 0))
    filed_row = next((x for x in rows if x['表英文名称'] == k[1] and x['数据库名'] == k[0]), None)
    consistent = bool(filed_row) and (base_top in filed_row['候选Top3（含分值）'])
    global LAST_PROBE, LAST_BASE_TOP
    LAST_PROBE = k[1]
    LAST_BASE_TOP = base_top
    return (changed and consistent,
            f'探针表={k[0]}.{k[1]}；原名 Top1={base_top}({base[0]["comp"]:.3f}) → '
            f'改名为「zzz_unrelated_probe_xyz/无关词探针」后 Top1={got_top}'
            f'({got[0]["comp"]:.3f})；结论/合分已变化={changed}；主件同行 Top3 含原名 Top1={consistent}')


def inj_a6(rows):
    """注入：探针表行改成「名字换了、结论照抄」的反例形态（候选族整体替换为无关实体）。"""
    rows = copy.deepcopy(rows)
    for r in rows:
        if LAST_PROBE and r['表英文名称'] == LAST_PROBE:
            r['候选Top3（含分值）'] = '无关实体(0.90)'
            r['L4候选Top1'] = '无关实体'
            r['L4候选Top2'] = ''
            r['L4候选Top3'] = ''
            return rows
    rows[0]['候选Top3（含分值）'] = '无关实体(0.90)'
    rows[0]['L4候选Top1'] = '无关实体'
    return rows


def ev_a7(rows):
    """沿袭 6 表：候选名/置信度/状态与前批逐表一致，且证据带前批 commit 指针。"""
    inh = [r for r in rows if r['沿袭标记'] != '本批判定']
    bad = []
    for r in inh:
        k = (r['数据库名'], r['表英文名称'])
        if r['沿袭标记'] == '源自2.2批':
            a = A22R.get(k)
            if not a:
                bad.append(f'{k[1]}:2.2批无此表')
                continue
            ch = a['通道']
            want = ('新建L4候选' if ch == 'T5新建L4候选'
                    else '在册L4' if ch == 'T4沿用既有L4' else '转S5终裁中')
            ptr = '2.2 批 S3@c9b555a'
            cand = a['L4归属候选']
        elif r['沿袭标记'] == '源自2.3批':
            a = A23R.get(k)
            if not a:
                bad.append(f'{k[1]}:2.3批无此表')
                continue
            want = '转S5终裁中'   # 2.3 批两表均「证据链不足以定挂·转S5」
            ptr = '2.3 批 S3@8366c6f'
            cand = a['L4候选']
        else:
            bad.append(f'{k[1]}:沿袭标记取值越界 {r["沿袭标记"]}')
            continue
        if r['SP3状态'] != want:
            bad.append(f'{k[1]}:状态{r["SP3状态"]}≠应{want}')
        if cand and r['L4候选Top1'] != cand:
            bad.append(f'{k[1]}:候选名{r["L4候选Top1"]}≠前批{cand}')
        if ptr not in r['证据指针']:
            bad.append(f'{k[1]}:证据缺前批指针')
        if '引用' not in r['匹配通道']:
            bad.append(f'{k[1]}:通道非引用口径({r["匹配通道"]})')
    return (len(inh) == INHERIT_N and not bad,
            f'沿袭行 {len(inh)}（应 {INHERIT_N}）；逐表不一致 {len(bad)} 项'
            + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a7(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] != '本批判定':
            r['L4候选Top1'] = '本批造名不入格'
            break
    return rows


def ev_a8(rows):
    """沿袭 6 表不得被引擎重判：通道必须为「引用X批@commit」，不得出现引擎通道词。"""
    inh = [r for r in rows if r['沿袭标记'] != '本批判定']
    engine = ('T4沿用', 'T5新建', 'T2挂靠', 'SP3转S5', 'R-N14', 'EXCLUDE出流程', 'R-A42')
    bad = [r['表英文名称'] for r in inh
           if not r['匹配通道'].startswith('引用') or any(e in r['匹配通道'] for e in engine)]
    return (not bad, f'沿袭行通道全为「引用<批>@<commit>」：缺口 {len(bad)} 行'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a8(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] != '本批判定':
            r['匹配通道'] = 'T4沿用既有L4·属性集×第二证据互证'
            break
    return rows


def ev_a9(rows):
    """出流程口径：仅 EXCLUDE 出流程；T1/T2/NORMAL 全部进匹配面（K16 四类处置定义）。"""
    ex = [r for r in rows if r['处置类'] == 'EXCLUDE']
    bad_ex = [r['表英文名称'] for r in ex if r['SP3状态'] != 'EXCLUDE出流程（不建 L4）']
    bad_in = [r['表英文名称'] for r in rows if r['处置类'] != 'EXCLUDE'
              and r['SP3状态'] == 'EXCLUDE出流程（不建 L4）']
    dist = {}
    for r in rows:
        dist[r['处置类']] = dist.get(r['处置类'], 0) + 1
    return (not bad_ex and not bad_in and len(ex) > 0,
            f'终裁分布={dist}；EXCLUDE {len(ex)} 行未出流程 {len(bad_ex)}；'
            f'非 EXCLUDE 却出流程 {len(bad_in)}')


def inj_a9(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['处置类'] == 'T2':
            r['SP3状态'] = 'EXCLUDE出流程（不建 L4）'
            break
    return rows


def ev_a10(rows):
    """沿袭标记：源自2.2批 4／源自2.3批 2／本批判定 120，三者互斥且合计 126。"""
    c = {}
    for r in rows:
        c[r['沿袭标记']] = c.get(r['沿袭标记'], 0) + 1
    ok = (c.get('源自2.2批') == 4 and c.get('源自2.3批') == 2
          and c.get('本批判定') == 120 and sum(c.values()) == N_ROWS)
    return (ok, f'分布={c}；应 源自2.2批4／源自2.3批2／本批判定120')


def inj_a10(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '本批判定':
            r['沿袭标记'] = '源自2.2批'
            break
    return rows


def ev_a11(rows):
    """终裁处置与 S2 逐表一致（不越权改判 S2）。"""
    bad = [r['表英文名称'] for r in rows
           if S2KIND[(r['数据库名'], r['表英文名称'])]['final'] != r['处置类']]
    return (not bad, f'与 S2 终裁差异 {len(bad)} 行'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a11(rows):
    rows = copy.deepcopy(rows)
    rows[0]['处置类'] = 'T1' if rows[0]['处置类'] != 'T1' else 'NORMAL'
    return rows


def ev_a12(rows):
    """建议 L1/L2 与 S0 域剖面分派表逐表一致。"""
    bad = [r['表英文名称'] for r in rows
           if S0ROWS[(r['数据库名'], r['表英文名称'])] != (r['建议L1'], r['建议L2'])]
    return (not bad, f'与 S0 差异 {len(bad)} 行'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a12(rows):
    rows = copy.deepcopy(rows)
    rows[3]['建议L2'] = '完全错误的主题域'
    return rows


def ev_a13(rows):
    """必填列零空白（Top2/Top3/候选Top3 为可选备查列）。"""
    n = blank_cells_strict(rows)
    return (n == 0, f'必填列空白单元格 {n} 个（豁免列：{sorted(PERMISSIVE_EMPTY)}）')


def inj_a13(rows):
    rows = copy.deepcopy(rows)
    rows[7]['最终建议'] = ''
    return rows


def ev_a14(rows):
    """新建 L4 候选名过 R-N5 字符集 ^[一-龥A-Za-z0-9_]+$（在册名保真豁免）。"""
    bad = []
    for r in rows:
        if r['SP3状态'] != '新建L4候选':
            continue
        nm = r['L4候选Top1']
        if not re.match(r'^[一-龥A-Za-z0-9_]+$', nm or ''):
            bad.append(nm)
    return (not bad, f'新建 L4 候选 {sum(1 for r in rows if r["SP3状态"] == "新建L4候选")} 名；'
                     f'越界 {len(bad)}' + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a14(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['SP3状态'] == '新建L4候选':
            r['L4候选Top1'] = '含括号（非法）的名字'
            break
    return rows


def ev_a15(rows):
    """Top1/Top2/Top3 与「候选Top3（含分值）」同源（不得两套结论）。"""
    bad = []
    for r in rows:
        top3 = r['候选Top3（含分值）']
        if top3 in ('—', ''):
            continue
        parts = [p.strip().rsplit('(', 1)[0] for p in top3.split(' | ') if p.strip()]
        for i, c in enumerate(['L4候选Top1', 'L4候选Top2', 'L4候选Top3']):
            v = r[c]
            if not v or v.startswith('（'):
                continue
            if c == 'L4候选Top1' and r['SP3状态'] == '新建L4候选':
                continue      # 新建候选的 Top1 是拟建新名，不在在册候选族内
            if c == 'L4候选Top1' and ('R-N14关系型配置' in r['匹配通道']
                                      or r['沿袭标记'] != '本批判定'):
                continue      # 关系型宿主/沿袭引用名，非候选族 Top1
            if i < len(parts) and v != parts[i]:
                bad.append(f"{r['表英文名称']}.{c}={v}≠{parts[i]}")
    return (not bad, f'同源不一致 {len(bad)} 处' + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_a15(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['L4候选Top2']:
            r['L4候选Top2'] = '另一个不同的名字'
            break
    return rows


def ev_a16(rows):
    """R-A42 时点副本：副本行结论必须与主表行同态（不独立判定）。"""
    snap = [r for r in rows if 'R-A42' in r['匹配通道']]
    main = {r['表英文名称']: r for r in rows}
    bad = []
    for r in snap:
        base = re.sub(SNAP_RE, '', r['表英文名称'])
        if base in main:
            m = main[base]
            if (r['L4候选Top1'], r['SP3状态']) != (m['L4候选Top1'], m['SP3状态']):
                bad.append(f"{r['表英文名称']}≠主表{base}")
    return (not bad and len(snap) > 0, f'R-A42 副本行 {len(snap)}；与主表不同态 {len(bad)}'
                                       + (('：' + '、'.join(bad)) if bad else ''))


def inj_a16(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if 'R-A42' in r['匹配通道']:
            r['SP3状态'] = '在册L4'
            break
    return rows


def ev_a17(rows):
    """REPROD：复跑幂等——脚本重跑后主件 md5 不变。"""
    before = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True)
    after = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    return (r.returncode == 0 and before == after,
            f'复跑 exit={r.returncode}；md5 {before[:12]}… → {after[:12]}… 相同={before == after}')


def inj_a17(rows):
    rows = copy.deepcopy(rows)
    rows[0]['最终建议'] = rows[0]['最终建议'] + '（人为扰动）'
    with open(MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=HEADER, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    return rows


def ev_a18(rows):
    """R-N14：T2 行一律不出新实体（状态恒「转S5终裁中」）。"""
    t2 = [r for r in rows if r['处置类'] == 'T2']
    bad = [r['表英文名称'] for r in t2 if r['SP3状态'] != '转S5终裁中']
    return (not bad and len(t2) > 0, f'T2 行 {len(t2)}；状态非「转S5终裁中」{len(bad)}'
                                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a18(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['处置类'] == 'T2':
            r['SP3状态'] = '新建L4候选'
            break
    return rows


def ev_a19(rows):
    """R-N12 段3 链一致性：S2 判「非业务表＝是」的表，本片不得出「新建L4候选」。"""
    bad = [r['表英文名称'] for r in rows
           if S2KIND[(r['数据库名'], r['表英文名称'])].get('nonbiz') == '是'
           and r['SP3状态'] == '新建L4候选']
    n_nonbiz = sum(1 for r in rows if S2KIND[(r['数据库名'], r['表英文名称'])].get('nonbiz') == '是')
    return (not bad, f'S2 非业务表=是 共 {n_nonbiz} 行；其中被判新建 L4 候选 {len(bad)} 行'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a19(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if S2KIND[(r['数据库名'], r['表英文名称'])].get('nonbiz') == '是':
            r['SP3状态'] = '新建L4候选'
            break
    return rows


def ev_a20(rows):
    """每行证据指针长度与信息量下限（防「略」「见审计说明」类不可校验表述）：
    单格证据须 ≥120 字，且不得出现「略」「见上」「参见审计说明」等占位词。"""
    bad = []
    for r in rows:
        ev = r['证据指针']
        short = len(ev) < 120
        ph = any(w in ev for w in ('略；', '见上', '参见审计说明', '待补'))
        if short or ph:
            bad.append(f"{r['表英文名称']}(len={len(ev)},占位={ph})")
    return (not bad, f'逐行证据 {len(rows)} 行；长度<120 或含占位词 {len(bad)} 行'
                     + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a20(rows):
    rows = copy.deepcopy(rows)
    rows[0]['证据指针'] = '略；见审计说明'
    return rows


def ev_a21(rows):
    """逐行「阈判据」内的数值必须与执行脚本常量一致（防阈值话术与实现脱钩）。"""
    sys.path.insert(0, AUD)
    import importlib.util
    spec = importlib.util.spec_from_file_location('s3bc_c', SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    need = [f'attr≥{m.TH_ATTR_HI}', f'rci≥2', f'MAX_DF={m.MAX_DF}']
    bad = []
    for r in rows:
        ev = r['证据指针']
        if r['处置类'] == 'EXCLUDE' or r['沿袭标记'] != '本批判定':
            continue   # 不出匹配面/沿袭行不套本片阈值
        if r['处置类'] == 'T2':
            need_here = [f'判据层「{r["判据层"]}」'] if False else []
            # 列内无判据层，用 S2 取
            layer = S2KIND[(r['数据库名'], r['表英文名称'])]['layer']
            need_here = [f'判据层「{layer}」', '阈判据', '改判反例']
        else:
            need_here = need
        miss = [x for x in need_here if x not in ev]
        if miss:
            bad.append(f"{r['表英文名称']}(缺{miss[:2]})")
    return (not bad, f'逐行阈值常量比对（TH_ATTR_HI={m.TH_ATTR_HI}／MAX_DF={m.MAX_DF}）；'
                     f'不一致 {len(bad)} 行' + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_a21(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['处置类'] == 'NORMAL':
            r['证据指针'] = r['证据指针'].replace('attr≥0.42', 'attr≥0.99')
            break
    return rows


ASSERTS = [
    ('A1', '行数 126＝S2 片B 56＋片C 70 键集（双向差集 0）', ev_a1, inj_a1, '删末行 → 行数 125'),
    ('A2', 'SP3 状态列 ⊂ 六值白名单（禁词「转S5待定」不出现）＃豁免', ev_a2, inj_a2, '第 6 行状态改为「转S5待定」＃豁免'),   # ＃豁免 断言语义描述
    ('A3', '禁词扫描覆盖全部五件交付（主件/自证件/脚本/断言/说明）＃豁免', ev_a3, inj_a3, '第 11 行建议追加「（暂缓）」＃豁免'),   # ＃豁免 断言语义描述
    ('A4', 'R-A30/硬门3：逐行给「阈判据＋改判反例」；在册L4 另给 L3＋L4＋匹配数', ev_a4, inj_a4, '一行证据指针改为占位表述'),
    ('A5', 'R-A30 反表名自证（静态）：具体候选名行的仅表名承重占比 ≤0.05 且分母非空', ev_a5, inj_a5, '一个候选行证据改为仅「名称相似+证据类型=表名」'),
    ('A6', 'R-A30 反表名自证（动态）：表名换不相关词后候选/合分须变化', ev_a6, inj_a6, '探针行候选族替换为无关实体'),
    ('A7', '沿袭 6 表：候选名/状态与前批逐表一致＋带前批 commit 指针', ev_a7, inj_a7, '一行沿袭行候选名改为本批造名'),
    ('A8', '沿袭 6 表通道全为「引用<批>@<commit>」（未被引擎重判）', ev_a8, inj_a8, '一行沿袭行通道改为引擎通道'),
    ('A9', '出流程口径：仅 EXCLUDE 出流程，T1/T2/NORMAL 全进匹配面', ev_a9, inj_a9, '一行 T2 改为出流程'),
    ('A10', '沿袭标记分布：源自2.2批 4／源自2.3批 2／本批判定 120', ev_a10, inj_a10, '一行本批判定改为源自2.2批'),
    ('A11', '终裁处置与 S2 逐表一致（不越权改判 S2）', ev_a11, inj_a11, '首行处置类改值'),
    ('A12', '建议 L1/L2 与 S0 域剖面分派表逐表一致', ev_a12, inj_a12, '第 4 行 L2 改为错误值'),
    ('A13', '必填列零空白（Top2/Top3 为可选备查列）', ev_a13, inj_a13, '第 8 行最终建议清空'),
    ('A14', '新建 L4 候选名过 R-N5 字符集（在册名保真豁免）', ev_a14, inj_a14, '一个新建名注入全角括号'),
    ('A15', 'Top1/2/3 与「候选Top3（含分值）」同源（不得两套结论）', ev_a15, inj_a15, '一个 Top2 改为不同名字'),
    ('A16', 'R-A42 时点副本结论随主表同态（不独立判定）', ev_a16, inj_a16, '副本行状态改为「在册L4」'),
    ('A17', '复跑幂等：脚本重跑后主件 md5 不变', ev_a17, inj_a17, '先人为改动主件一行再复跑比对'),
    ('A18', 'R-N14：T2 行一律不出新实体（状态恒「转S5终裁中」）', ev_a18, inj_a18, '一行 T2 改为「新建L4候选」'),
    ('A19', 'R-N12 段3：S2 非业务表=是的表不出「新建L4候选」', ev_a19, inj_a19, '一行非业务表改为新建候选'),
    ('A20', '逐行证据无占位词且长度≥120（防不可校验表述）', ev_a20, inj_a20, '首行证据改为「略；见审计说明」'),
    ('A21', '逐行阈值数值与执行脚本常量一致（防话术脱钩）', ev_a21, inj_a21, '一行证据把 attr≥0.42 改为 attr≥0.99'),
]


def run(rows):
    out, npass, nfail = [], 0, 0
    for aid, desc, fn, inj, inote in ASSERTS:
        ok, detail = fn(rows)
        inject_result = ''
        if inj is not None:
            try:
                bad = inj(copy.deepcopy(rows))
                bad_ok, bad_detail = fn(bad)
                inject_result = ('如期FAIL' if not bad_ok
                                 else f'未返红（注入无效·断言不可失败）｜{bad_detail[:120]}')
                if bad_ok:
                    ok = False
                    detail = detail + '｜注入后断言未返红：断言不可失败（判 FAIL）'
            except Exception as ex:
                inject_result = f'注入执行异常：{type(ex).__name__}: {ex}'
                ok = False
                detail = detail + '｜注入异常，断言不可验证（判 FAIL）'
        npass += 1 if ok else 0
        nfail += 0 if ok else 1
        out.append({'断言号': aid, '断言内容': desc, '结果': 'PASS' if ok else 'FAIL',
                    '实测值/证据': detail, '注入反例': inote, '注入复跑结果': inject_result})
    return out, npass, nfail


def main():
    rows = read(MAIN)
    out, npass, nfail = run(rows)
    # 注入 A17 会改写主件；跑完必须恢复为脚本再生件（守「主件不被自证件污染」）
    before = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    subprocess.run([sys.executable, SCRIPT], capture_output=True, check=True)
    after = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    out.append({'断言号': 'A22', '断言内容': '自证件跑完后主件已恢复为脚本再生件（零污染）',
                '结果': 'PASS' if before == after else 'FAIL',
                '实测值/证据': f'自证件收尾复跑脚本后主件 md5={after}（收尾前 {before}）',
                '注入反例': '（A17 的注入已改写主件，本步验证恢复）',
                '注入复跑结果': '不适用（本步即恢复动作的验证）'})
    npass += 1 if before == after else 0
    nfail += 0 if before == after else 1
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言号', '断言内容', '结果', '实测值/证据',
                                          '注入反例', '注入复跑结果'],
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(f'[WRITE] {os.path.basename(OUT)} {len(out)} 条断言：PASS {npass} / FAIL {nfail}')
    for x in out:
        if x['结果'] != 'PASS':
            print(f"  FAIL {x['断言号']}: {x['实测值/证据'][:200]}")
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
