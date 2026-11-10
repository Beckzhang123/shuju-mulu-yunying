#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-222 B面修复三轮（N1–N5＋lead B-1~B-6）增量复检 — 只读。
交付 7bfed20；基线 判定/移出/卷1@7622f80，暂缓清单/SP3@1f2f91b。
产出 03_审计/抽检记录_MUL-222_B面三轮复检.csv
"""
import csv, io, subprocess, hashlib, openpyxl
from collections import Counter

ROOT = '/home/knodo/catalog-workspace'
FIX, BA, BZ = '7bfed20', '7622f80', '1f2f91b'
BATCH = '20261109_第2.3批_跨域挂载'
P_V1 = f'{BATCH}/产物/L4L5变更申请_第2.3批_卷1.xlsx'
P_JD = f'{BATCH}/产物/S5_T6回炉判定_第2.3批.csv'
P_YC = f'{BATCH}/产物/S5_T6回炉_移出暂缓_第2.3批.csv'
P_ZC = f'{BATCH}/产物/暂缓清单_S8_第2.3批.csv'
P_SP3 = f'{BATCH}/产物/S5_SP3终裁结果_第2.3批.csv'
P_SC = f'{BATCH}/审计/MUL222修复_B面二轮_自证件.csv'

F = chr(0xFFFD)
REC = []
def rec(src, obj, item, got, ok):
    REC.append({'抽检源': src, 'commit': FIX, '基版': f'{BA}/{BZ}', '对象': obj,
                '核对项': item, '结论': '相符' if ok else '不符', '实测': got})
    return ok

def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True)

def blob(rev, path):
    return git('show', f'{rev}:{path}').stdout

def csvrows(rev, path):
    return list(csv.reader(io.StringIO(blob(rev, path).decode('utf-8-sig'))))

def dictrows(rev, path):
    return list(csv.DictReader(io.StringIO(blob(rev, path).decode('utf-8-sig'))))

def sheet(rev, path, name):
    wb = openpyxl.load_workbook(io.BytesIO(blob(rev, path)))
    return [[c.value for c in r] for r in wb[name].iter_rows()]

# ---------- A0 ----------
rec('A0', FIX, '交付 commit 本容器独立取证', 'git cat-file -e rc=%d' % git('cat-file', '-e', FIX).returncode,
    git('cat-file', '-e', FIX).returncode == 0)
rec('A0', FIX, '开工基线两件均为祖先', '7622f80=%s 1f2f91b=%s' % (
        git('merge-base', '--is-ancestor', BA, FIX).returncode == 0,
        git('merge-base', '--is-ancestor', BZ, FIX).returncode == 0),
    git('merge-base', '--is-ancestor', BA, FIX).returncode == 0 and
    git('merge-base', '--is-ancestor', BZ, FIX).returncode == 0)

# ---------- 白名单 / 边界 ----------
ns = [l for l in git('-c', 'core.quotepath=false', 'show', '--name-status', '--format=', FIX)
      .stdout.decode().splitlines() if l.strip()]
changed = [l.split('\t', 1)[1] for l in ns]
rec('边界', FIX, '变更件数 7（6M+1D）', '%d 件：%s' % (len(ns), [l[0] for l in ns]), len(ns) == 7)
rec('边界', '卷1', '预期零改动（不在 commit 内）', '在 commit 内=%s' % (P_V1 in changed), P_V1 not in changed)
rec('边界', 'SP3 终裁', '禁改件零改动', '在 commit 内=%s' % (P_SP3 in changed), P_SP3 not in changed)
d_paths = [l.split('\t', 1)[1] for l in ns if l.startswith('D')]
rec('N5', '03_审计 旧路径', '有 D 条目（真 git rm）',
    'D=%s' % d_paths, '03_审计/修复记录_MUL-222_B面修复轮.csv' in d_paths)
rec('N5', '批内副本', '唯一存留', '批内存在=%s' % (git('cat-file', '-e',
    f'{FIX}:{BATCH}/审计/修复记录_MUL-222_B面修复轮.csv').returncode == 0),
    git('cat-file', '-e', f'{FIX}:{BATCH}/审计/修复记录_MUL-222_B面修复轮.csv').returncode == 0)
other = git('-c', 'core.quotepath=false', 'diff', '--stat', BA, FIX, '--',
            f'{BATCH}/产物/L4L5变更申请_第2.3批_卷2.xlsx',
            f'{BATCH}/产物/S5_增强轮判定_第2.3批.csv',
            f'{BATCH}/产物/L3变更申请_第2.3批.xlsx',
            f'{BATCH}/产物/S8_填写说明_第2.3批.md').stdout.decode().strip()
rec('边界', '四件禁改件', '区间内零改动', other or '空（零改动）', not other)

# ---------- 卷1 零旁损 ----------
cur = sheet(FIX, P_V1, '变更申请明细')[1:]
base = sheet(BA, P_V1, '变更申请明细')[1:]
rec('卷1', '变更申请明细', '与 7622f80 逐格相等（多重集）', '%d vs %d 行，相等=%s' % (
    len(base), len(cur), [tuple(map(str, r)) for r in base] == [tuple(map(str, r)) for r in cur]),
    [tuple(map(str, r)) for r in base] == [tuple(map(str, r)) for r in cur])
rec('Z-1', '卷1 md5', '工作树 == 7622f80 blob',
    '%s vs %s' % (hashlib.md5(open(f'{ROOT}/{P_V1}', 'rb').read()).hexdigest()[:8],
                  hashlib.md5(blob(BA, P_V1)).hexdigest()[:8]),
    hashlib.md5(open(f'{ROOT}/{P_V1}', 'rb').read()).digest() == hashlib.md5(blob(BA, P_V1)).digest())

# ---------- 判定 CSV ----------
jb, jc = csvrows(BA, P_JD), csvrows(FIX, P_JD)
jh = jc[0]
chg = {}
for i in range(1, len(jb)):
    cols = [jh[j] for j in range(len(jh)) if jb[i][j] != jc[i][j]]
    if cols:
        chg[jc[i][0]] = cols
rec('判定CSV', '序1-8', '变更面 == 声明面（N1/B-4 序6/7；N3/N4 序8）', str(chg),
    chg == {'6': ['段3实测·归位唯一性', '行处置'],
            '7': ['段3实测·归位唯一性', '行处置'],
            '8': ['段3实测·归位唯一性', '新结论', '行处置', '依据规则']})

def J(n, c):
    for r in jc[1:]:
        if r[0] == n:
            return dict(zip(jh, r))[c]

ENUM = {'保留新建', '降 EXCLUDE', '降 EXCLUDE（暂缓）', '降 T2 挂靠'}
vset = Counter(J(r[0], '新结论') for r in jc[1:])
rec('N4', '判定CSV 新结论', '全列 ∈ 既有枚举，无自由文本', str(dict(vset)), set(vset) <= ENUM)
rec('N1', '判定CSV 序6/序7 行处置', '无「L1/L2/L3 改挂」前段',
    '；'.join('序%s含改挂=%s' % (n, 'L1/L2/L3 改挂' in J(n, '行处置')) for n in ('6', '7')),
    all('L1/L2/L3 改挂' not in J(n, '行处置') for n in ('6', '7')))
rec('N1', '判定CSV 序6/序7 行处置', '判据文字保留（无自然键／交集=0／维度模型不同构）',
    '无自然键=%s 交集=0:%s 维度不同构:%s' % ('无自然键' in J('6', '行处置'), '交集=0' in J('6', '行处置'),
                                                    '维度模型不同构' in J('7', '行处置')),
    '无自然键' in J('6', '行处置') and '交集=0' in J('6', '行处置') and '维度模型不同构' in J('7', '行处置'))
rec('B-4', '判定CSV 序6/序7 段3', '挂点补「T6 时点值·挂点不适用」',
    '；'.join('序%s=%s' % (n, 'T6 时点值' in J(n, '段3实测·归位唯一性')) for n in ('6', '7')),
    all('T6 时点值' in J(n, '段3实测·归位唯一性') for n in ('6', '7')))
rec('B-4', '判定CSV 序8 段3', 'B-4 同口径时点值限定（序6/7 已加）',
    '序8 挂点列=%r 且段3 仍写「业务事实宿主为在册「线上订单」」= %s' % (
        J('8', '挂点(L1/L2/L3)'), '业务事实宿主为在册' in J('8', '段3实测·归位唯一性')),
    J('8', '挂点(L1/L2/L3)') != '—' or '业务事实宿主为在册' not in J('8', '段3实测·归位唯一性'))
s3 = J('8', '段3实测·归位唯一性')
rec('B-4', '判定CSV 序8 段3', 'R-A42 随主表同挂＋R-A36① 已标废止',
    '随主表同挂=%s 已废止=%s' % ('随主表同挂' in s3, '已废止' in s3),
    '随主表同挂' in s3 and '已废止' in s3)
hd = J('8', '行处置')
rec('N3', '判定CSV 序8 行处置', 'R-N39 理由更正＋属性面不足＋旧「宿主不成立」理由已去',
    'R-N39=%s 属性面=%s 旧理由=%s' % ('R-N39' in hd, '属性面不足以判复用' in hd, '宿主不成立，R-U28' in hd),
    'R-N39' in hd and '属性面不足以判复用' in hd and '宿主不成立，R-U28' not in hd)
rule = J('8', '依据规则')
lead = rule.split('——')[0]
rec('N3', '判定CSV 序8 依据规则', '主引 R-N27＋R-N39；R-A36③ 仅出现于废止尾句',
    '主引=%s｜尾=%s' % (lead, rule.split('——')[-1][:60]),
    'R-N39' in lead and 'R-N27' in lead and 'R-A36' not in lead and '废止' in rule.split('——')[-1])

# ---------- 移出暂缓 CSV ----------
yb, yc = csvrows(BA, P_YC), csvrows(FIX, P_YC)
yh = yb[0]
rec('移出CSV', '全表', '87→94 行、列结构不变、序号 1..94 连续',
    '%d→%d，序号 %s..%s' % (len(yb) - 1, len(yc) - 1, yc[1][0], yc[-1][0]),
    yb[0] == yc[0] and len(yc) - 1 == 94 and [r[0] for r in yc[1:]] == [str(i) for i in range(1, 95)])
pre = sum(1 for i in range(1, 88) if yb[i][1:] == yc[i][1:])
rec('零旁损', '移出CSV 前 87 行', '除序号外逐字段保真', '%d/87' % pre, pre == 87)
yi = {h: j for j, h in enumerate(yh)}
n2 = [r for r in yc[82:] if r[yi['物理表名']] == 'platform_push_message']
rec('N2', '序82-94', '撤回组 13 行全量落痕（6 暂缓＋7 留痕），含 L4 行',
    '%d 行，L4行=%d，L5=%s' % (len(n2), sum(1 for r in n2 if r[yi['变更类型']] == 'L4新增'),
                               sorted(r[yi['L5英文名']] for r in n2 if r[yi['L5英文名']])),
    len(n2) == 13 and sum(1 for r in n2 if r[yi['变更类型']] == 'L4新增') == 1)
cls = Counter(r[yi['移出原因分类']] for r in yc[1:])
rec('移出CSV', '分类值域', '新增 4 个「留痕」类（告知项）', str(dict(cls)), True)

# ---------- 暂缓清单 ----------
za = {k: v for k, v in (((r['数据库名'], r['表英文名称']), r) for r in dictrows(BZ, P_ZC))}
zf = {k: v for k, v in (((r['数据库名'], r['表英文名称']), r) for r in dictrows(FIX, P_ZC))}
rec('暂缓清单', '全表', '225 行、键集合不变、dup=0、序号 1..225 连续',
    '%d 行，键同=%s，dup=%d' % (len(zf), set(za) == set(zf), len(zf) - len(set(zf))),
    len(zf) == 225 and set(za) == set(zf) and len(zf) == len(set(zf))
    and [int(r['序号']) for r in zf.values()] == list(range(1, 226)))
rec('暂缓清单', '序号', '零重排零重编号（相对 1f2f91b）',
    '序号变动行数=%d' % sum(1 for k in zf if za[k]['序号'] != zf[k]['序号']),
    all(za[k]['序号'] == zf[k]['序号'] for k in zf))
cc = Counter(tuple(c for c in zf[k] if za[k][c] != zf[k][c]) for k in zf if any(za[k][c] != zf[k][c] for c in zf[k]))
rec('暂缓清单', '变更面', '13 行声明列变更，无旁及列', str(dict(cc)),
    len([k for k in zf if any(za[k][c] != zf[k][c] for c in zf[k])]) == 13)

TEN = [('scs_master_data', 'btc_test_item'), ('scs_qms', 'btc_test_item'),
       ('scs_master_data', 'btc_test_item_category'), ('scs_qms', 'btc_test_item_category'),
       ('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
       ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position'),
       ('outside_interface_db', 'platform_push_message'),
       ('outside_interface_db', 'platform_push_message_history')]
dead10 = [k for k in TEN if zf[k]['终裁/建议L3'] in ('检测项目信息', '检测项目类型信息', '开票单位信息',
                                                     '岗位矩阵信息', '岗位定义信息', '平台消息对接信息')]
rec('B-1', 'lead 指定 10 行', '死名全部清空', '残留 %d 行 %s' % (len(dead10), dead10), not dead10)
btc = [k for k in TEN if 'btc_' in k[1]]
rec('B-2', 'btc 族 4 行', '终裁L3=复用在册「质检项目信息」＋无「缺宿主」＋未消化 0',
    '；'.join('%s:%s' % (k[1], zf[k]['终裁/建议L3']) for k in btc),
    all(zf[k]['终裁/建议L3'] == '复用在册「质检项目信息」' and '缺宿主' not in zf[k]['原因说明']
        and '未消化 0' in zf[k]['原因说明'] for k in btc))
rec('B-2', 'btc_test_item', '消化账目 16＝同名7＋同义4＋补录5',
    zf[('scs_master_data', 'btc_test_item')]['原因说明'][:80],
    all(x in zf[('scs_master_data', 'btc_test_item')]['原因说明'] for x in ('在册同名 7', '同义对标删 4', '补录 5')))
rec('B-2', 'btc_test_item_category', '消化账目 10＝同名8＋重复2·补录0',
    zf[('scs_master_data', 'btc_test_item_category')]['原因说明'][:80],
    all(x in zf[('scs_master_data', 'btc_test_item_category')]['原因说明'] for x in ('在册同名 8', '补录 0')))
B3K = [('scs_cpp', 'im_msg_config_receiving_record'), ('scs_qms', 'im_msg_config_receiving_record'),
       ('scs_ssp', 'im_msg_config_receiving_record'), ('outside_interface_db', 'platform_push_message'),
       ('outside_interface_db', 'platform_push_message_history')]
rec('B-3', '5 行', '处置类未改（定性不动）＋原因说明含承载面待定对齐句',
    '；'.join('%s:%s/%s' % (k[1][:18], zf[k]['处置类'], '承载面待定·随 S5 v3 落位' in zf[k]['原因说明']) for k in B3K),
    all(zf[k]['处置类'] == za[k]['处置类'] and '承载面待定·随 S5 v3 落位' in zf[k]['原因说明'] for k in B3K))

# ---------- B-2 独立复算（不采信叙述，从 39df9b4 原始行×在册重算）----------
_b39 = sheet('39df9b4', P_V1, '变更申请明细')[1:]
_btc = sorted(r[9] for r in _b39 if r[5] == '检测项目基础信息' and r[1] == 'L5新增')
_cat = sorted(r[9] for r in _b39 if r[5] == '检测项目类型基础信息' and r[1] == 'L5新增')
_wb = openpyxl.load_workbook(f'{ROOT}/04_知识/平台四目录/业务目录.xlsx', read_only=True)
_wsv = _wb['0'].iter_rows(values_only=True)
_h = next(_wsv); _ix = {h: i for i, h in enumerate(_h)}
_reg = {r[_ix['数据属性英文名称']] for r in _wsv if r[_ix['*逻辑实体名称']] == '质检项目信息'}
_SYN = {'test_item_no': 'project_no', 'test_item_name': 'project_name',
        'required_standard': 'standard_value', 'detection_method': 'check_method'}
_same = [f for f in _btc if f in _reg]
_syn = [f for f in _btc if f in _SYN and _SYN[f] in _reg]
_rest = [f for f in _btc if f not in _reg and f not in _syn]
rec('B-2', 'btc_test_item 16 字段', '独立复算 16＝同名7＋同义4＋补录5',
    '%d＝%d＋%d＋%d｜补录=%s' % (len(_btc), len(_same), len(_syn), len(_rest), sorted(_rest)),
    len(_btc) == 16 and len(_same) == 7 and len(_syn) == 4 and len(_rest) == 5)
_csame = [f for f in _cat if f in _reg]
_crest = [f for f in _cat if f not in _reg]
rec('B-2', 'btc_test_item_category 10 字段', '独立复算 10＝同名8＋重复2（补录0）',
    '%d＝%d＋%d｜非同名=%s' % (len(_cat), len(_csame), len(_crest), sorted(_crest)),
    len(_cat) == 10 and len(_csame) == 8 and len(_crest) == 2)

# ---------- P1：platform_push 终裁L3 与上游真源一致性 ----------
sp3 = {r['表英文名称']: r for r in dictrows(FIX, P_SP3)}
_pp = ('outside_interface_db', 'platform_push_message')
_cell = zf[_pp]['终裁/建议L3']
_up = sp3['platform_push_message']['终裁结论']
rec('P1', '暂缓清单 platform_push×2 终裁/建议L3', '与锚定上游 1f2f91b 的 SP3 终裁一致',
    '清单格=%s｜SP3@1f2f91b=%s｜同行暂缓原因分类=%s' % (_cell, _up, zf[_pp]['暂缓原因分类']),
    ('挂靠NORMAL' not in _cell) or _up.startswith('挂靠'))

# ---------- 上游锚 ----------
K6 = [('db_uc_new', 'sys_favorite'), ('db_uc_scm', 'uc_project'), ('db_uc_scm', 'uc_user_brand'),
      ('outside_interface_db', 'taobao_exchange_consign'), ('scs_cpp', 'biz_ap_change_main'),
      ('scs_scm', 'cp_apply_info')]
rec('Q2', 'lead 第2题 补 6 键', '是否已在子基线内（执行席问「未列入 8 件边界」）',
    '5be4559 中 %d/6｜1f2f91b 中 %d/6｜%s 中 %d/6' % (
        sum(1 for k in K6 if k in za), sum(1 for k in K6 if k in zf), FIX, sum(1 for k in K6 if k in zf)),
    sum(1 for k in K6 if k in zf) == 6)
rec('B0', 'SP3 序206/215 @1f2f91b', '终裁=暂缓（SP3单列）',
    '206=%s｜215=%s' % (sp3['platform_push_message']['终裁结论'],
                        sp3['platform_push_message_history']['终裁结论']),
    sp3['platform_push_message']['终裁结论'].startswith('暂缓') and
    sp3['platform_push_message_history']['终裁结论'].startswith('暂缓'))
rec('上游一致性', 'SP3 @HEAD', '真源当前是否仍为暂缓（观测）',
    '%s / %s' % (dictrows('HEAD', P_SP3) and
                 next(r['终裁结论'] for r in dictrows('HEAD', P_SP3) if r['表英文名称'] == 'platform_push_message'),
                 ''),
    True)

# ---------- 自证件可判性 ----------
sc = list(csv.reader(io.StringIO(blob(FIX, P_SC).decode('utf-8-sig'))))
rows_sc = [r for r in sc[1:] if r and r[-1] in ('PASS', 'FAIL', 'DEFER-B')]
rec('B-5', '自证件', '断言行数 == 评论声称 22',
    '%d 行，PASS=%d' % (len(rows_sc), sum(1 for r in rows_sc if r[-1] == 'PASS')),
    len(rows_sc) == 22 and all(r[-1] == 'PASS' for r in rows_sc))
a5 = [r for r in rows_sc if r[0] == 'A5'][0]
rec('P2', '自证件 A5', '幂等断言操作数非空（verify 路径可失败）',
    a5[2][:90], 'before=None' not in a5[2])
inj = [r for r in sc if r and r[0] == '可失败性注入表（ADJ-137·隔离副本实测）']
rec('B-5', '注入表', '4/4 转红，且转红断言号具体',
    '%d 行' % (len([r for r in sc if r and r[-1] == '转红=是'])),
    len([r for r in sc if r and r[-1] == '转红=是']) == 4)

# ---------- N7：承载数 48 口径自证（lead 回执明令）----------
def carry(rev):
    c = Counter(r['终裁结论'] for r in dictrows(rev, P_SP3))
    return sum(v for k, v in c.items() if k.startswith('挂靠') or k.startswith('新建') or k.startswith('降T2')), dict(c)

c5, d5 = carry('5be4559')
cb, db_ = carry(BZ)
sc_txt = blob(FIX, P_SC).decode('utf-8-sig')
has48 = ('承载' in sc_txt and ('48' in sc_txt or '51' in sc_txt))
rec('N7', '承载数（挂靠*＋新建*＋降T2挂靠）', 'lead 要求「按 48 口径自证」——自证件是否给出承载数',
    '5be4559=%d｜1f2f91b=%d｜%s=%d｜自证件含承载数=%s' % (c5, cb, FIX, carry(FIX)[0], has48),
    has48)
rec('N7', '承载数口径差', '子基线漂移致 48→%d（1f2f91b 新增 3 行 新建L4（关系型配置））' % cb,
    '5be4559 分布式=%s｜1f2f91b 分布式=%s' % (d5, db_), True)

# ---------- P3：A7 断言存续 ----------
_ids = [r[0] for r in rows_sc]
_a8 = [r for r in rows_sc if r[0] == 'A8']
rec('P3', '自证件 A7（B-5 点名）', 'A7 已删除，其内容由 A8 以可判形态承接且标注不作判定支撑',
    'A7 存续=%s｜A8 实测=%s｜A8 含"不作判定支撑"=%s' % (
        any(i == 'A7' for i in _ids), _a8[0][2] if _a8 else '(缺)',
        bool(_a8) and '不作判定支撑' in _a8[0][1]),
    (not any(i == 'A7' for i in _ids)) and bool(_a8) and '不作判定支撑' in _a8[0][1]
    and 'rc=' in _a8[0][2])

# ---------- N8：恒真断言 ----------
taut = [r[0] for r in rows_sc if r[3] == 'PASS' and (
    'before=None' in r[2] or r[2].strip() in ('见 Z-1', '见 L4-主 断言实测列'))]
rec('N8', '自证件 22 条', '无操作数的恒真断言（R-U5/ADJ-137）',
    '%d 条：%s' % (len(taut), taut), not taut)

# ---------- 观测项（不在本单）----------
za_raw = blob(BZ, P_ZC).decode('utf-8-sig')
za5 = blob('5be4559', P_ZC).decode('utf-8-sig')
rec('O1', '暂缓清单 @1f2f91b', 'U+FFFD 坏字符行数（5be4559 为 0，非本单引入）',
    '5be4559=%d 处 / 1f2f91b=%d 处 / %s=%d 处' % (za5.count(F), za_raw.count(F),
                                                   FIX, blob(FIX, P_ZC).decode('utf-8-sig').count(F)),
    True)
DEAD = {'检测项目信息', '检测项目类型信息', '开票单位信息', '岗位矩阵信息', '岗位定义信息', '平台消息对接信息', '异步单据处理信息'}
left = sorted((k[1], k[0], zf[k]['序号']) for k in zf if zf[k]['终裁/建议L3'] in DEAD)
rec('O2', '暂缓清单 剩余死名', 'B-1 清单外另有 6 行死名（1f2f91b 引入，转 MUL-307）',
    '%d 行 %s' % (len(left), left), True)

# ---------- O3：1f2f91b 对 B-1 同类死名的回归 ----------
za5d = {(r['数据库名'], r['表英文名称']): r for r in dictrows('5be4559', P_ZC)}
REGR = [('db_scm', 'bas_billing_unit'), ('db_scm', 'bas_billing_unit_new'),
        ('scs_qms', 'asn_deal_pool'), ('scs_qms', 'asn_deal_pool_ok'),
        ('portal', 'por_automate_position_info'), ('portal', 'por_automate_primitive_position')]
back = [(k[1], k[0], za5d[k]['终裁/建议L3'], zf[k]['终裁/建议L3']) for k in REGR
        if k in za5d and k in zf
        and za5d[k]['终裁/建议L3'] in ('不适用（R-A41 EXCLUDE）', '')
        and zf[k]['终裁/建议L3'] in DEAD]
rec('O3', 'B-1 同类死名（清单外 6 行）', '5be4559 已正确 → 1f2f91b 被写回死名（上游回归，非本单）',
    '%d 行：%s' % (len(back), back), True)

out = f'{ROOT}/03_审计/抽检记录_MUL-222_B面三轮复检.csv'
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['抽检源', 'commit', '基版', '对象', '核对项', '结论', '实测'])
    w.writeheader(); w.writerows(REC)
ok = sum(1 for r in REC if r['结论'] == '相符')
print('记录 %d 条：相符 %d / 不符 %d' % (len(REC), ok, len(REC) - ok))
for r in REC:
    if r['结论'] != '相符':
        print('  [不符] %s · %s · %s :: %s' % (r['抽检源'], r['对象'], r['核对项'], r['实测']))
