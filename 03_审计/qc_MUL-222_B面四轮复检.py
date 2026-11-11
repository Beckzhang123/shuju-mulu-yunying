#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-222 追加必改 v5（P1/P2/N7/B-4）增量复检 — 只读。
交付 4987d62；判定@7bfed20；暂缓清单/SP3 取 HEAD 真源。
产出 03_审计/抽检记录_MUL-222_B面四轮复检.csv
"""
import csv, io, subprocess, hashlib, openpyxl
from collections import Counter

ROOT = '/home/knodo/catalog-workspace'
FIX, BASE = '4987d62', '7bfed20'
BATCH = '20261109_第2.3批_跨域挂载'
P_V1 = f'{BATCH}/产物/L4L5变更申请_第2.3批_卷1.xlsx'
P_JD = f'{BATCH}/产物/S5_T6回炉判定_第2.3批.csv'
P_YC = f'{BATCH}/产物/S5_T6回炉_移出暂缓_第2.3批.csv'
P_ZC = f'{BATCH}/产物/暂缓清单_S8_第2.3批.csv'
P_SP3 = f'{BATCH}/产物/S5_SP3终裁结果_第2.3批.csv'
P_SC = f'{BATCH}/审计/MUL222修复_B面二轮_自证件.csv'
P_SCR = f'{BATCH}/审计/MUL222修复_B面二轮_执行脚本.py'
P_RR = f'{BATCH}/审计/修复记录_MUL-222_B面修复二轮.csv'

REC = []
def rec(src, obj, item, got, ok):
    REC.append({'抽检源': src, 'commit': FIX, '基版': BASE, '对象': obj,
                '核对项': item, '结论': '相符' if ok else '不符', '实测': got})
    return ok

def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True)

def blob(rev, path):
    return git('show', f'{rev}:{path}').stdout

def dictrows(rev, path):
    return list(csv.DictReader(io.StringIO(blob(rev, path).decode('utf-8-sig'))))

def sc_rows(rev):
    return list(csv.reader(io.StringIO(blob(rev, P_SC).decode('utf-8-sig'))))

# ---------- A0 / 边界 ----------
rec('A0', FIX, '交付 commit 本容器独立取证', 'cat-file rc=%d' % git('cat-file', '-e', FIX).returncode,
    git('cat-file', '-e', FIX).returncode == 0)
ns = [l for l in git('-c', 'core.quotepath=false', 'show', '--name-status', '--format=', FIX)
      .stdout.decode().splitlines() if l.strip()]
rec('边界', FIX, '变更件恰 4 件且全为 M', '%d 件 %s' % (len(ns), [l[0] for l in ns]),
    len(ns) == 4 and all(l.startswith('M') for l in ns))
rec('边界', '集合', '与 lead v5 ④ 点名一致',
    '；'.join(sorted(l.split('\t', 1)[1].rsplit('/', 1)[-1] for l in ns)),
    all(x in ' '.join(ns) for x in ('MUL222修复_B面二轮_自证件.csv',
                                    'MUL222修复_B面二轮_执行脚本.py',
                                    'S5_T6回炉判定_第2.3批.csv',
                                    '修复记录_MUL-222_B面修复二轮.csv')))
rec('边界', '暂缓清单/SP3/卷1', '三件不在 commit 内（read-only 依据）',
    '暂缓清单=%s SP3=%s 卷1=%s' % (P_ZC in ' '.join(ns), P_SP3 in ' '.join(ns), P_V1 in ' '.join(ns)),
    not any(p in ' '.join(ns) for p in (P_ZC, P_SP3, P_V1)))

# ---------- B-4 ----------
jb = list(csv.reader(io.StringIO(blob(BASE, P_JD).decode('utf-8-sig'))))
jc = list(csv.reader(io.StringIO(blob(FIX, P_JD).decode('utf-8-sig'))))
jh = jc[0]
chg = {}
for i in range(1, len(jb)):
    cols = [jh[j] for j in range(len(jh)) if jb[i][j] != jc[i][j]]
    if cols:
        chg[jc[i][0]] = cols
rec('B-4', '判定CSV 序1-8', '变更面恰＝序8 一格', str(chg),
    chg == {'8': ['段3实测·归位唯一性']})
def J(n, c):
    for r in jc[1:]:
        if r[0] == n:
            return dict(zip(jh, r))[c]
SUF = '（T6 时点值；二轮定性=降 EXCLUDE（暂缓·宿主不可证），挂点不适用）'
s8 = J('8', '段3实测·归位唯一性')
rec('B-4', '判定CSV 序8 段3', '末尾追加时点限定句，且与序6/7 同口径',
    '含后缀=%s；序6=%s 序7=%s' % (SUF in s8, 'T6 时点值' in J('6', '段3实测·归位唯一性'),
                                'T6 时点值' in J('7', '段3实测·归位唯一性')),
    SUF in s8 and s8.endswith(SUF) and 'T6 时点值' in J('6', '段3实测·归位唯一性'))
rec('B-4', '判定CSV 序8', '后缀未重复叠加（防重护栏）', '后缀出现次数=%d' % s8.count('（T6 时点值'),
    s8.count('（T6 时点值') == 1)

# ---------- P2 断言可判化 ----------
sc = sc_rows(FIX)
in_inj = False
in_info = False
ass, info, inj = [], [], []
for r in sc:
    if not r:
        continue
    if r[0].startswith('可失败性注入表'):
        in_inj = True; in_info = False; continue
    if r[0].startswith('INFO 行'):
        in_inj = False; in_info = True; continue
    if in_inj:
        inj.append(r); continue
    if in_info:
        info.append(r); continue
    if not r[0] or r[0] == '断言号':
        continue
    ass.append(r)
rec('P2', '自证件', '断言 19 条全 PASS（与评论 19/19 同源）',
    '%d 条 PASS=%d' % (len(ass), sum(1 for r in ass if r[-1] == 'PASS')),
    len(ass) == 19 and all(r[-1] == 'PASS' for r in ass))
rec('P2', '自证件', 'A5 已降级 INFO 且不计入断言数',
    'INFO 行=%s' % [r[0] for r in info], [r[0] for r in info] == ['A5'])
taut = [r[0] for r in ass if r[2].strip() in ('见 Z-1', '见 L4-主 断言实测列') or 'before=None' in r[2]]
rec('P2', '自证件 19 条', '无「见 X」指针／before=None 恒真形态',
    '命中 %d 条 %s' % (len(taut), taut), not taut)
rec('P2', '注入表', '6/6 转红且含 N7/B-4 两条新增',
    '%d 行：%s' % (len(inj), [r[0] for r in inj]),
    len(inj) == 6 and all(r[-1] == '转红=是' for r in inj)
    and any('N7' in r[2] for r in inj) and any('B4' in r[2] for r in inj))

# ---------- N7 ----------
sp3 = {r['序号']: r for r in dictrows('HEAD', P_SP3)}
cc = Counter(r['终裁结论'] for r in dictrows('HEAD', P_SP3).values()) if False else \
     Counter(r['终裁结论'] for r in dictrows('HEAD', P_SP3))
CARRY = ('挂靠在册L4', '降T2挂靠', '新建L3+新建L4', '新建L4（关系型配置）', '挂靠NORMAL')
n_carry = sum(cc.get(k, 0) for k in CARRY)
n_comp = cc.get('暂缓（SP3单列）', 0) + cc.get('EXCLUDE（出流程）', 0)
rec('N7', 'SP3 @HEAD', '承载 53（挂靠*＋新建*＋降T2）／非承载 197／合计 250',
    '承载=%d 明细=%s｜非承载=%d｜合计=%d' % (
        n_carry, {k: cc.get(k, 0) for k in CARRY}, n_comp, n_carry + n_comp),
    n_carry == 53 and n_comp == 197 and n_carry + n_comp == 250)
rec('N7', '自证件 N7-主', '落件且值＝53', [r[2][:70] for r in ass if r[0] == 'N7-主'],
    any(r[0] == 'N7-主' and '=53' in r[2] for r in ass))
src_n7 = blob(FIX, P_SCR).decode('utf-8')
rec('N7', '执行脚本 N7 取数源', '应从钉版 blob 读 SP3，不得读工作树（R-U17）',
    'N7 前读 F_SP3（工作树）=%s；B_SP3=%s' % (
        'rows_s, _, _ = read_csv_preserve(F_SP3)' in src_n7,
        [l for l in src_n7.splitlines() if l.startswith('B_SP3')]),
    'read_csv_preserve(F_SP3)' not in src_n7)

# ---------- P1 ----------
zf = {(r['数据库名'], r['表英文名称']): r for r in dictrows('HEAD', P_ZC)}
plat = [k for k in zf if k[1] in ('platform_push_message', 'platform_push_message_history')]
tbl = zf.get(('outside_interface_db', 'tbl_platform_push_message'))
rec('P1', '暂缓清单 @HEAD', 'platform_push_message 族承载行已消失（P1 消解前提成立）',
    '命中 %d 行 %s；tbl_ 名单 %s' % (len(plat), plat,
                                 (tbl['序号'] + '=' + tbl['终裁/建议L3']) if tbl else '缺'),
    not plat)
rec('P1', '清单行数', 'HEAD 223 行·dup=0·序 1..223 连续',
    '%d 行 dup=%d' % (len(zf), len(dictrows('HEAD', P_ZC)) - len(zf)),
    len(zf) == 223 and len(dictrows('HEAD', P_ZC)) == len(zf))

# ---------- B-1/B-2 存活 ----------
TEN8 = [('scs_master_data', 'btc_test_item'), ('scs_qms', 'btc_test_item'),
        ('scs_master_data', 'btc_test_item_category'), ('scs_qms', 'btc_test_item_category'),
        ('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
        ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]
ok8 = all(k in zf and (zf[k]['终裁/建议L3'] == '复用在册「质检项目信息」' if 'btc_' in k[1]
                       else zf[k]['终裁/建议L3'] == '不适用（R-A41 EXCLUDE）') for k in TEN8)
rec('B-1/B-2', '8 行', '经 33f3502 清单重写后仍保留（btc 复用／EXCLUDE 不适用）',
    '；'.join('%s=%s' % (k[1], zf[k]['终裁/建议L3'] if k in zf else '**缺行**') for k in TEN8), ok8)

# ---------- R1（致命）B-3 合规回归＋断言退场 ----------
B3N = '承载面待定·随 S5 v3 落位'
imm = [r for r in dictrows('HEAD', P_ZC) if r['表英文名称'] == 'im_msg_config_receiving_record']
base_imm = [r for r in dictrows(BASE, P_ZC) if r['表英文名称'] == 'im_msg_config_receiving_record']
rec('R1', 'im_msg×3 清单处置类', 'lead B-3：清单处置类不得写「暂缓」',
    '7bfed20=%s｜HEAD=%s' % ([r['清单处置类'] for r in base_imm], [r['清单处置类'] for r in imm]),
    all(r['清单处置类'] != '暂缓' for r in imm))
rec('R1', 'im_msg×3 原因说明', 'lead B-3 对齐句是否仍在',
    '7bfed20 含句 %d/3｜HEAD 含句 %d/3' % (sum(1 for r in base_imm if B3N in r['原因说明']),
                                            sum(1 for r in imm if B3N in r['原因说明'])),
    all(B3N in r['原因说明'] for r in imm))
old = blob(BASE, P_SCR).decode('utf-8')
rec('R1', '执行脚本', 'B3-* 断言是否被删除（退场须登记）',
    '7bfed20 脚本 B3- 命中=%d｜%s 命中=%d｜自证件 B3-主 命中=%s' % (
        old.count('B3-'), FIX, src_n7.count('B3-'),
        any(r and r[0].startswith('B3') for r in sc_rows(FIX))),
    src_n7.count('B3-') > 0)
rec('R1', '修复记录', '断言退场是否有登记条目',
    '含「B3」行数=%d' % sum(1 for r in dictrows(FIX, P_RR) if 'B3' in ' '.join(str(v) for v in r.values())),
    any('B3' in ' '.join(str(v) for v in r.values()) for r in dictrows(FIX, P_RR)))

# ---------- R2（致命）序8 上游锚反向 ----------
h206 = sp3['206'] if '206' in sp3 else None
row8 = {k: J('8', k) for k in ('新结论', '依据规则', '行处置')}
hd = row8['行处置']
rec('R2', '判定CSV 序8 依据', '所引上游锚 1f2f91b 与 HEAD 真源方向是否一致',
    '序8 写「上游锚＝1f2f91b」=%s；HEAD SP3 序206=%s L4=%s' % (
        '1f2f91b' in row8['依据规则'],
        next(r['终裁结论'] for r in dictrows('HEAD', P_SP3) if r['表英文名称'] == 'platform_push_message'),
        next(r['终裁L4'] for r in dictrows('HEAD', P_SP3) if r['表英文名称'] == 'platform_push_message')),
    not ('1f2f91b' in row8['依据规则']))
rec('R2', '判定CSV 序8 结论', '下游定性是否弱于/异于上游（R-N12 段3）',
    '序8 新结论=%s｜HEAD 上游=新建L3+新建L4｜卷1 平台行=%d' % (
        row8['新结论'],
        sum(1 for r in openpyxl.load_workbook(io.BytesIO(blob(FIX, P_V1)))['变更申请明细'].iter_rows(min_row=2)
            if r[5].value and '推送' in str(r[5].value))),
    row8['新结论'] == '降 EXCLUDE（暂缓）'
    and not next(r['终裁结论'] for r in dictrows('HEAD', P_SP3)
                 if r['表英文名称'] == 'platform_push_message').startswith('新建'))
rec('R2', '自证件 B0-SP3', '上游锚与 N7 取数面是否同一真源',
    'B0 断言锚=%s｜N7 实测锚=%s' % (
        [r[1] for r in ass if r[0] == 'B0-SP3'],
        'HEAD 工作树（53 口径需 206/215=新建 才成立）'),
    False)

# ---------- R3：上游翻「新建」后的产出缺口 ----------
_v1 = openpyxl.load_workbook(io.BytesIO(blob(FIX, P_V1)))['变更申请明细']
_v1rows = [[c.value for c in r] for r in _v1.iter_rows()][1:]
_plat_in_v1 = [r for r in _v1rows if r[5] and ('推送' in str(r[5]) or '平台消息' in str(r[5]))]
_yc_rows = list(csv.reader(io.StringIO(blob(FIX, P_YC).decode('utf-8-sig'))))
_yi = {h: i for i, h in enumerate(_yc_rows[0])}
_plat_mv = [r for r in _yc_rows[1:] if r[_yi['物理表名']] == 'platform_push_message']
rec('R3', '卷1 × HEAD 上游', '上游判「新建L3+新建L4」而卷1 已删该族 → 产出缺口',
    '卷1 平台推送行=%d｜移出暂缓落痕=%d 行（含 7 销行）｜HEAD SP3=%s' % (
        len(_plat_in_v1), len(_plat_mv),
        next(r['终裁结论'] for r in dictrows('HEAD', P_SP3) if r['表英文名称'] == 'platform_push_message')),
    len(_plat_in_v1) > 0)

# ---------- 零旁损 ----------
yb = list(csv.reader(io.StringIO(blob(BASE, P_YC).decode('utf-8-sig'))))
yc = list(csv.reader(io.StringIO(blob(FIX, P_YC).decode('utf-8-sig'))))
rec('零旁损', '移出暂缓 CSV', '不在边界内且零改动',
    '%d vs %d 行，逐格相等=%s' % (len(yb), len(yc), yb == yc), yb == yc)
vb = openpyxl.load_workbook(io.BytesIO(blob(BASE, P_V1)))['变更申请明细']
vc = openpyxl.load_workbook(io.BytesIO(blob(FIX, P_V1)))['变更申请明细']
same_v1 = [[c.value for c in r] for r in vb.iter_rows()] == [[c.value for c in r] for r in vc.iter_rows()]
rec('零旁损', '卷1', '不在边界内且逐格相等', '相等=%s' % same_v1, same_v1)

# ---------- 修复记录 ----------
ra = list(csv.reader(io.StringIO(blob(BASE, P_RR).decode('utf-8-sig'))))
rf = list(csv.reader(io.StringIO(blob(FIX, P_RR).decode('utf-8-sig'))))
rec('修复记录', '前 21 条', '逐格保真＋新增 4 条（22-25）',
    '%d→%d 行，前段相等=%s，新增=%s' % (len(ra), len(rf), ra[:22] == rf[:22],
                                        [r[0] for r in rf[22:]]),
    ra[:22] == rf[:22] and [r[0] for r in rf[22:]] == ['22', '23', '24', '25'])

out = f'{ROOT}/03_审计/抽检记录_MUL-222_B面四轮复检.csv'
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['抽检源', 'commit', '基版', '对象', '核对项', '结论', '实测'])
    w.writeheader(); w.writerows(REC)
ok = sum(1 for r in REC if r['结论'] == '相符')
print('记录 %d 条：相符 %d / 不符 %d' % (len(REC), ok, len(REC) - ok))
for r in REC:
    if r['结论'] != '相符':
        print('  [不符] %s · %s · %s :: %s' % (r['抽检源'], r['对象'], r['核对项'], r['实测'][:200]))
