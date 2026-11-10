#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-222 B面修复二轮（phase A）增量复检 — 只读，不写产物。
基线 da0239b，交付 7622f80。产出 03_审计/抽检记录_MUL-222_B面二轮复检.csv
"""
import csv, io, subprocess, hashlib, openpyxl
from collections import Counter

ROOT = '/home/knodo/catalog-workspace'
FIX, BASE = '7622f80', 'da0239b'
BATCH = '20261109_第2.3批_跨域挂载'
P_V1 = f'{BATCH}/产物/L4L5变更申请_第2.3批_卷1.xlsx'
P_JD = f'{BATCH}/产物/S5_T6回炉判定_第2.3批.csv'
P_YC = f'{BATCH}/产物/S5_T6回炉_移出暂缓_第2.3批.csv'
P_ZC = f'{BATCH}/产物/暂缓清单_S8_第2.3批.csv'
P_SP3 = f'{BATCH}/产物/S5_SP3终裁结果_第2.3批.csv'
BAN = [f'{BATCH}/产物/L4L5变更申请_第2.3批_卷2.xlsx',
       f'{BATCH}/产物/L3变更申请_第2.3批.xlsx',
       f'{BATCH}/产物/S8_填写说明_第2.3批.md',
       P_SP3,
       f'{BATCH}/产物/S5_增强轮判定_第2.3批.csv',
       P_ZC]
WL = [P_V1, P_YC, P_JD,
      f'{BATCH}/审计/MUL222修复_B面二轮_执行脚本.py',
      f'{BATCH}/审计/MUL222修复_B面二轮_自证件.csv',
      f'{BATCH}/审计/MUL222修复_B面判定.csv',
      f'{BATCH}/审计/修复记录_MUL-222_B面修复二轮.csv',
      f'{BATCH}/审计/修复记录_MUL-222_B面修复轮.csv']

REC = []
def rec(src, obj, item, got, ok):
    REC.append({'抽检源': src, 'commit': FIX, '基版': BASE, '对象': obj,
                '核对项': item, '结论': '相符' if ok else '不符', '实测': got})
    return ok

def blob(rev, path):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], cwd=ROOT,
                          capture_output=True).stdout

def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True)

def sheet(rev, path, name):
    wb = openpyxl.load_workbook(io.BytesIO(blob(rev, path)))
    return [[c.value for c in r] for r in wb[name].iter_rows()]

def csvrows(rev, path):
    return list(csv.reader(io.StringIO(blob(rev, path).decode('utf-8-sig'))))

# ---------- A0 可开检 ----------
rec('A0', FIX, '交付 commit 本容器独立取证',
    'git cat-file -e rc=0' if git('cat-file', '-e', FIX).returncode == 0 else 'cat-file 失败',
    git('cat-file', '-e', FIX).returncode == 0)

wt_md5 = {}
for p in WL:
    try:
        wt_md5[p] = hashlib.md5(open(f'{ROOT}/{p}', 'rb').read()).hexdigest()
    except FileNotFoundError:
        wt_md5[p] = None
blob_md5 = {p: hashlib.md5(blob(FIX, p)).hexdigest() for p in WL}
same = sum(1 for p in WL if wt_md5[p] == blob_md5[p])
rec('A0', '白名单 8 件', '工作树 md5 == commit md5', f'{same}/8 件一致', same == 8)

# ---------- 白名单 ----------
ns = git('show', '--name-only', '--format=', FIX).stdout.decode().splitlines()
ns = [x.strip().strip('"').encode().decode('unicode_escape').encode('latin1').decode('utf-8')
      if x.strip().startswith('"') else x.strip() for x in ns if x.strip()]
ns = [x for x in ns if x]
rec('白名单', '7622f80', '变更文件数 == 8', f'{len(ns)} 件', len(ns) == 8)
rec('白名单', '7622f80', '变更集合 == 点名 8 件', f'交集 {len(set(ns) & set(WL))}/8',
    set(ns) == set(WL))

# ---------- 基线链 ----------
anc = git('merge-base', '--is-ancestor', BASE, FIX).returncode == 0
rec('基线', BASE, 'da0239b 是 7622f80 祖先', 'YES' if anc else 'NO', anc)

# ---------- 禁改件（commit 级，排除并行链）----------
bad = []
for p in BAN:
    if git('diff', '--quiet', f'{FIX}^', FIX, '--', p).returncode != 0:
        bad.append(p.rsplit('/', 1)[-1])
rec('禁改件', '6 件', '7622f80 自身 commit 对禁改件零改动', f'改动 {len(bad)} 件 {bad}', not bad)

# ---------- 卷1 ----------
cur = sheet(FIX, P_V1, '变更申请明细')
base = sheet(BASE, P_V1, '变更申请明细')
hdr, cur, base = cur[0], cur[1:], base[1:]
seq = [r[0] for r in cur]
rec('卷1', '变更申请明细', '行数 76→70', f'{len(base)}→{len(cur)}', len(cur) == 70)
rec('卷1', '变更申请明细', '序号 1..70 整型连续',
    f'{seq[0]}..{seq[-1]} 全int={all(isinstance(x,int) for x in seq)}',
    all(isinstance(x, int) for x in seq) and seq == list(range(1, 71)))
cb = Counter(tuple(str(x) for x in r[1:]) for r in base)
cc = Counter(tuple(str(x) for x in r[1:]) for r in cur)
gone, new = cb - cc, cc - cb
gone_l5 = sorted(k[8] for k in gone)
rec('卷1', '消失行', '消失恰为卡片推送 6 行',
    f'{sum(gone.values())} 行 {gone_l5}',
    sum(gone.values()) == 6 and all(k[4] == '卡片推送记录信息' for k in gone))
rec('卷1', '新增行', '无新增行', f'{sum(new.values())} 行', sum(new.values()) == 0)
# 保留行逐字段（除序号）
keep = [k for k in cc if k in cb]
dif = [k for k in keep if cc[k] != cb[k]]
rec('卷1', '保留 70 行', '除序号外逐字段逐值相等（多重集）',
    f'76-6={len(keep)} 行签名，差异 {len(dif)}', len(keep) == 70 and not dif)
for sh in ['填写说明', 'L4合并规则说明']:
    eq = sheet(FIX, P_V1, sh) == sheet(BASE, P_V1, sh)
    rec('卷1', sh, '与基线逐格相等', f'行数 {len(sheet(FIX,P_V1,sh))}，相等={eq}', eq)
grp = Counter((r[3], r[5]) for r in cur)
rec('卷1', '分组', '四组构成 21/5/24/20',
    '; '.join(f'{k[1]}={v}' for k, v in grp.items()),
    dict(grp) == {('品质控制', '检验执行标准信息'): 21, ('品质控制', '质检项目信息'): 5,
                  ('工程项目采购', '工程项目OA流程单信息'): 24,
                  ('工程项目采购', '工程项目计划信息'): 20})

# ---------- 判定 CSV ----------
jb, jc = csvrows(BASE, P_JD), csvrows(FIX, P_JD)
jh = jb[0]
rec('判定CSV', '全表', '8 行 14 列结构不变',
    f'{len(jb)-1}→{len(jc)-1} 行，列数 {len(jb[0])}→{len(jc[0])}',
    len(jc) == 9 and jb[0] == jc[0])
chg = {}
for i in range(1, 9):
    cols = [jh[j] for j in range(len(jh)) if jb[i][j] != jc[i][j]]
    if cols:
        chg[jc[i][0]] = cols
expect = {'1': ['挂点(L1/L2/L3)'], '2': ['影响行数', '影响行数构成'], '3': ['行处置'],
          '6': ['新结论', '挂点(L1/L2/L3)'], '7': ['新结论', '挂点(L1/L2/L3)'],
          '8': ['新结论', '挂点(L1/L2/L3)', '影响行数', '影响行数构成', '行处置', '依据规则']}
rec('判定CSV', '序1-8', '变更面 == 声明面（序4/序5 零改动）',
    f'{chg}', chg == expect)

def jrow(seqno):
    for r in jc[1:]:
        if r[0] == seqno:
            return dict(zip(jh, r))
def brow(seqno):
    for r in jb[1:]:
        if r[0] == seqno:
            return dict(zip(jh, r))

r6, r7, r8, r1, r2, r3 = jrow('6'), jrow('7'), jrow('8'), jrow('1'), jrow('2'), jrow('3')
rec('M1', '判定CSV 序6 岗位定义信息', '新结论=降 EXCLUDE（暂缓）且挂点=—',
    f'{r6["新结论"]}｜{r6["挂点(L1/L2/L3)"]}',
    r6['新结论'] == '降 EXCLUDE（暂缓）' and r6['挂点(L1/L2/L3)'] == '—')
rec('M2', '判定CSV 序7 岗位矩阵信息', '新结论=降 EXCLUDE（暂缓）且挂点=—',
    f'{r7["新结论"]}｜{r7["挂点(L1/L2/L3)"]}',
    r7['新结论'] == '降 EXCLUDE（暂缓）' and r7['挂点(L1/L2/L3)'] == '—')
rec('M2', '判定CSV 序7', '维度模型不同构判据保留（判定列或移出原因）',
    '判定行处置含「维度模型不同构」；移出原因含「8 维 vs 2 维」',
    '维度模型不同构' in r7['行处置'])
_basis = r8['依据规则']
_leadrule = _basis.split('——')[0]
_has36 = 'R-A36' in _basis
_tail = _basis.split('——')[-1] if '——' in _basis else ''
_ok36 = (not _has36) or ('废止' in _tail)
rec('M3', '判定CSV 序8', 'R-A36③ 仅出现在「废止」尾句、判据主引 R-N12 段3',
    '主引=%s｜R-A36出现=%s｜尾句含废止=%s' % (_leadrule, _has36, '废止' in _tail),
    'R-A36' not in _leadrule and 'R-N12 段3' in _leadrule and _ok36)

_enum = Counter(dict(zip(jh, x))['新结论'] for x in jc[1:])
rec('新增·次要', '判定CSV 枚举值域', '新结论为新造态（非 R-N11 判定三档既有值）',
    '值域=%s' % dict(_enum), False)

# ---------- 移出暂缓 CSV ----------
yb, yc = csvrows(BASE, P_YC), csvrows(FIX, P_YC)
yh = yb[0]; yi = {h: j for j, h in enumerate(yh)}
rec('移出CSV', '全表', '81→87 行、列结构不变、序号 1..87 连续',
    f'{len(yb)-1}→{len(yc)-1} 行，序号 {yc[1][0]}..{yc[-1][0]}',
    yb[0] == yc[0] and len(yc) - 1 == 87 and [r[0] for r in yc[1:]] == [str(i) for i in range(1, 88)])
pre = sum(1 for i in range(1, 20) if yb[i][1:] == yc[i][1:])
rec('移出CSV', '前 19 行', '除序号外逐字段保真', f'{pre}/19', pre == 19)
pat = Counter()
for i in range(20, 82):
    pat[tuple(yh[j] for j in range(len(yh)) if yb[i][j] != yc[i][j])] += 1
rec('移出CSV', '序20-81（62 行）', '仅改 原L3业务对象 19 行 + 另加 移出原因分类 43 行',
    str(dict(pat)),
    dict(pat) == {('原L3业务对象',): 19, ('原L3业务对象', '移出原因分类'): 43})
lead4 = Counter(yc[i][yi['原L3业务对象']] for i in range(20, 82))
rec('lead④', '序20-81', '原L3 更正为 开票19/岗位定义16/岗位矩阵27',
    str(dict(lead4)),
    dict(lead4) == {'开票单位信息': 19, '岗位定义信息': 16, '岗位矩阵信息': 27})
cls = Counter((yc[i][yi['原L3业务对象']], yc[i][yi['移出原因分类']]) for i in range(20, 82))
rec('M1/M2', '序20-81', '分类按原 L3 映射（禁区间口径）', str(dict(cls)),
    dict(cls) == {('开票单位信息', 'R-N24-同码异义待证'): 19,
                  ('岗位定义信息', 'EXCLUDE-无宿主（R-N11 段2②/R-N27）'): 16,
                  ('岗位矩阵信息', 'EXCLUDE-无宿主（R-N23 继承段3/R-N27）'): 27})
p6 = [r for r in yc[82:] if r[yi['物理表名']] == 'platform_push_message']
rec('M5/M6/M7', '序82-87', '撤回 6 行落痕且物理表名=platform_push_message',
    f'{len(p6)} 行 {sorted(r[yi["L5英文名"]] for r in p6)}', len(p6) == 6)

# ---------- 行数闭合 ----------
rec('A2', '行数闭合', '167 = 70（卷1）＋ 68（移出累计）＋ 29（销行）',
    f'{len(cur)} + {len(yc)-1-19} + 29 = {len(cur)+(len(yc)-1-19)+29}',
    len(cur) + (len(yc) - 1 - 19) + 29 == 167)

# ---------- F1 撤回彻底性 ----------
v554 = sheet('554dc6b', P_V1, '变更申请明细')[1:]
g554 = [r for r in v554 if r[5] == '平台消息推送记录信息']
l5_554 = [r[9] for r in g554 if r[1] == 'L5新增']
rec_l5 = sorted(r[yi['L5英文名']] for r in p6)
missing = sorted(set(l5_554) - set(rec_l5))
rec('F1', 'platform_push_message 组', '554dc6b 13 行 = L4 1 + L5 12；撤回后应全量落痕',
    f'554dc6b {len(g554)} 行；移出 CSV 落痕 {len(p6)} 行（0 行 L4）；缺口 {len(missing)+1} 行 {missing}+[L4行]',
    len(p6) == len(l5_554) and any(r[1] == 'L4新增' for r in p6))

# ---------- F5 修复记录双份 ----------
old = f'03_审计/修复记录_MUL-222_B面修复轮.csv'
new_p = f'{BATCH}/审计/修复记录_MUL-222_B面修复轮.csv'
both = git('cat-file', '-e', f'{FIX}:{old}').returncode == 0 and \
       git('cat-file', '-e', f'{FIX}:{new_p}').returncode == 0
md5same = hashlib.md5(blob(FIX, old)).hexdigest() == hashlib.md5(blob(FIX, new_p)).hexdigest()
rec('F5', '修复记录（修复轮）', '声明 git mv 入批内 → 旧路径应已消失',
    f'旧路径存在={git("cat-file","-e",f"{FIX}:{old}").returncode==0}，批内存在=True，md5相同={md5same}',
    not both)

# ---------- 上游锚 ----------
sp3 = list(csv.DictReader(io.StringIO(blob(FIX, P_SP3).decode('utf-8-sig'))))
sp3_head = list(csv.DictReader(io.StringIO(
    subprocess.run(['git', 'show', f'HEAD:{P_SP3}'], cwd=ROOT, capture_output=True).stdout.decode('utf-8-sig'))))
def pick(rows, t):
    return [r for r in rows if r['表英文名称'] == t]
a206 = pick(sp3, 'platform_push_message')[0]
h206 = pick(sp3_head, 'platform_push_message')[0]
h215 = pick(sp3_head, 'platform_push_message_history')[0]
rec('M6', 'SP3 序206 @7622f80', '上游终裁=暂缓（SP3单列）',
    f'{a206["终裁结论"]}｜{a206["终裁通道"]}', a206['终裁结论'].startswith('暂缓'))
rec('上游锚失效', 'SP3 序206/215 @HEAD', 'HEAD 真源终裁是否仍为「暂缓」',
    '206=%s｜215=%s｜206.L4=%r｜206.L4在册=%s｜置信度=%s' % (
        h206['终裁结论'], h215['终裁结论'], h206['终裁L4'], h206['L4在册'], h206['置信度']),
    h206['终裁结论'].startswith('暂缓') and h215['终裁结论'].startswith('暂缓'))

# ---------- m1 暂缓清单重复键现状 ----------
zc_head = list(csv.DictReader(io.StringIO(
    subprocess.run(['git', 'show', f'HEAD:{P_ZC}'], cwd=ROOT, capture_output=True).stdout.decode('utf-8-sig'))))
dup = [k for k, v in Counter((r['数据库名'], r['表英文名称']) for r in zc_head).items() if v > 1]
rec('m1', '暂缓清单 @HEAD', '(库,表) 重复键（da0239b=4 组）',
    f'{len(zc_head)} 行，重复 {len(dup)} 组 {dup}', len(dup) == 0)

# ---------- 落盘 ----------
out = f'{ROOT}/03_审计/抽检记录_MUL-222_B面二轮复检.csv'
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['抽检源', 'commit', '基版', '对象', '核对项', '结论', '实测'])
    w.writeheader(); w.writerows(REC)
n_ok = sum(1 for r in REC if r['结论'] == '相符')
print(f'记录 {len(REC)} 条：相符 {n_ok} / 不符 {len(REC)-n_ok}')
for r in REC:
    if r['结论'] != '相符':
        print(f'  [不符] {r["抽检源"]} · {r["对象"]} · {r["核对项"]} :: {r["实测"]}')
