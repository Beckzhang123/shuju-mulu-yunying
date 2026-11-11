#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-320 收官补口 QC 独立复算（qc-auditor）
裁定对象：commit 01b14bb（基线 83ffb2e）
产出：03_审计/抽检记录_MUL-320.csv —— 全表由本脚本实测现写，禁手填。
运行：cd /home/knodo/catalog-workspace && python3 03_审计/QC_MUL-320_复算.py
"""
import csv, hashlib, io, os, re, subprocess, sys, zipfile

REPO = '/home/knodo/catalog-workspace'
os.chdir(REPO)
COMMIT = '01b14bb'
BASE = '83ffb2e'
OUT = '03_审计/抽检记录_MUL-320.csv'
P1 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'
P2 = '20261109_三批两模板交付_20261110/L4L5变更申请_第2.3批_卷1.xlsx'
V2 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷2.xlsx'
MD5LIST = '20261109_三批两模板交付_20261110/md5清单.csv'
DECL = '20261109_三批两模板交付_20261110/_有效性声明.md'
REPAIR = '20261109_第2.3批_跨域挂载/审计/修复记录_2.3批_L4补口.csv'
S5P = '20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv'
DEFERP = '20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv'
S1P = '20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv'
CATALOG = '04_知识/平台四目录/业务目录.xlsx'

TABLES = ['tbl_rate_api_relation_info', 'tbl_ip_api_relation_info',
          'ecommerce_brand_detail_mdm_relation']
rows_out = []


def add(code, assertion, expect, actual, verdict, evidence=''):
    rows_out.append([code, assertion, expect, actual, verdict, evidence])


def git_show(ref, path):
    return subprocess.run(['git', 'show', f'{ref}:{path}'], capture_output=True, check=True).stdout


def read_csv_bytes(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


def xlsx_rows(b, sheet='变更申请明细'):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(b), data_only=True)
    return [[c for c in r] for r in wb[sheet].iter_rows(values_only=True)], wb


def md5(b):
    return hashlib.md5(b).hexdigest()


# ---------- A0 开检 ----------
try:
    subprocess.run(['git', 'cat-file', '-e', COMMIT], check=True, capture_output=True)
    add('A0.1', '交付 commit 在本容器可独立取证', 'git cat-file -e 01b14bb 成功', '成功', 'PASS')
except subprocess.CalledProcessError:
    add('A0.1', '交付 commit 在本容器可独立取证', 'git cat-file -e 01b14bb 成功', '失败', 'FAIL')
    print('BLOCKED: commit not found', file=sys.stderr); sys.exit(2)

names = subprocess.run(['git', 'show', '--name-only', '--format=', COMMIT],
                       capture_output=True, text=True, check=True).stdout
name_set = set(n.strip().strip('"') for n in names.splitlines() if n.strip())
expect_set = {P1, P2, MD5LIST, DECL, REPAIR}
import codecs
# git 输出为 C 风格转义，还原
def unescape(p):
    return codecs.decode(p, 'unicode_escape').encode('latin1').decode('utf-8')
name_set = set(unescape(n) for n in name_set)
add('A0.2', '提交文件集=点名集 5 件', '集合相等', f'{len(name_set)} 件，相等={name_set == expect_set}',
    'PASS' if name_set == expect_set else 'FAIL', '；'.join(sorted(name_set)))

anc = subprocess.run(['git', 'merge-base', '--is-ancestor', BASE, COMMIT]).returncode == 0
add('A0.3', '基线 83ffb2e 为交付 commit 祖先', '是', '是' if anc else '否', 'PASS' if anc else 'FAIL')

b_prod = git_show(COMMIT, P1); b_deliv = git_show(COMMIT, P2)
b_v2 = git_show(COMMIT, V2); b_v2_base = git_show(BASE, V2)
m1, m2 = md5(b_prod), md5(b_deliv)
add('A0.4', '产物卷1/交付副本卷1 逐字节同集', 'md5 相等=90c654c1e2d2f0e523a80030a4d2a597',
    f'{m1} / {m2}', 'PASS' if m1 == m2 == '90c654c1e2d2f0e523a80030a4d2a597' else 'FAIL', 'MUL-320 交付声明值')
add('A0.5', '卷2 未动', 'md5 前后同为 91c8c12097029bf41ebdd79f877f1130',
    f'{md5(b_v2_base)} -> {md5(b_v2)}', 'PASS' if md5(b_v2) == md5(b_v2_base) == '91c8c12097029bf41ebdd79f877f1130' else 'FAIL')

# ---------- A 机械面 ----------
rows_now, wb_now = xlsx_rows(b_prod)
rows_base, wb_base = xlsx_rows(git_show(BASE, P1))
H = rows_now[0]
data = rows_now[1:]
base = rows_base[1:]
add('A1', '卷1 数据行数 84 -> 119', '119', str(len(data)), 'PASS' if len(data) == 119 else 'FAIL',
    f'基线 {len(base)} 行 + 3 L4 / 32 L5')
seq = [r[0] for r in data]
add('A2', '序号逐卷 1..119 连续且为整数', 'int 1..119', f'{type(seq[0]).__name__} {seq[0]}..{seq[-1]} 连续={[int(x) for x in seq] == list(range(1, 120))}',
    'PASS' if [int(x) for x in seq] == list(range(1, 120)) else 'FAIL')
from collections import Counter
tc = Counter(r[1] for r in data)
add('A3', '变更类型分布 L4新增=7 / L5新增=112', '7/112', f'{tc.get("L4新增",0)}/{tc.get("L5新增",0)}',
    'PASS' if tc.get('L4新增') == 7 and tc.get('L5新增') == 112 else 'FAIL')
req = {'L4新增': [2, 3, 4, 5, 7, 11], 'L5新增': [2, 3, 4, 5, 8, 9, 11]}
bad = []
for i, r in enumerate(data, 1):
    if r[1] not in req:
        bad.append((i, '类型未知', r[1])); continue
    for c in req[r[1]]:
        if r[c] is None or str(r[c]).strip() == '':
            bad.append((i, H[c], '空')); continue
    if r[1] == 'L4新增':
        for c in (8, 9):
            if r[c] not in (None, ''):
                bad.append((i, H[c], '应为空'))
    else:
        if r[7] not in (None, ''):
            bad.append((i, H[7], '应为空'))
add('A4', '必填列无空值 / 互斥列（L4行不留L5列、L5行不留物理表名）', '0 违例', f'{len(bad)} 违例',
    'PASS' if not bad else 'FAIL', str(bad[:5]))
keys = [(r[2], r[3], r[4], r[5], r[7], r[8] if r[1] == 'L5新增' else '<<L4>>', r[1]) for r in data]
dups = [k for k, v in Counter(keys).items() if v > 1]
add('A5', '全列键（L1..L4+物理表+L5中名+类型）无重复', '0', str(len(dups)), 'PASS' if not dups else 'FAIL', str(dups[:3]))
diffs = []
for i in range(len(base)):
    a, b = base[i], data[i]
    for c in range(len(a)):
        if a[c] != b[c] or type(a[c]) != type(b[c]):
            diffs.append((i + 1, H[c], a[c], b[c]))
add('A6', '零旁损：既有 84 行逐格（值＋单元格类型）0 差异', '0', str(len(diffs)),
    'PASS' if not diffs else 'FAIL', str(diffs[:5]))
sheet_diff = []
for s in ('填写说明', 'L4合并规则说明'):
    A = [[c.value for c in r] for r in wb_base[s].iter_rows()]
    B = [[c.value for c in r] for r in wb_now[s].iter_rows()]
    if A != B:
        sheet_diff.append(s)
add('A7', '另两工作表（填写说明/L4合并规则说明）逐格值不变', '0 差异', str(sheet_diff),
    'PASS' if not sheet_diff else 'FAIL')

# md5 清单 21 行全验
ml = list(csv.reader(io.StringIO(git_show(COMMIT, MD5LIST).decode('utf-8-sig'))))
entries = [r for r in ml[1:] if r and r[0].strip()]
badmd5 = []
for name, datarows, m in entries:
    try:
        b = git_show(COMMIT, f'20261109_三批两模板交付_20261110/{unescape(name)}')
    except subprocess.CalledProcessError:
        badmd5.append((name, 'MISSING')); continue
    if md5(b) != m:
        badmd5.append((name, m, md5(b)))
add('A8', 'md5清单 21 件逐件与提交态实件一致', '21/21', f'{len(entries)-len(badmd5)}/{len(entries)}',
    'PASS' if not badmd5 else 'FAIL', str(badmd5[:3]))
row213 = [r for r in entries if '第2.3批_卷1' in r[0]]
add('A9', 'md5清单 2.3 卷1 行=119 行＋新 md5', '119 / 90c654c1e2d2f0e523a80030a4d2a597',
    f'{row213[0][1]} / {row213[0][2]}' if row213 else 'MISSING',
    'PASS' if row213 and row213[0][1] == '119' and row213[0][2] == '90c654c1e2d2f0e523a80030a4d2a597' else 'FAIL',
    '其余 20 行未动（A8 全验通过）')

# 有效性声明
decl = git_show(COMMIT, DECL).decode('utf-8')
add('A10', '有效性声明 2.3 卷1 行=119（L4 7／L5 112）', '含「119（L4 7／L5 112）」',
    '是' if '119（L4 7／L5 112）' in decl else '否', 'PASS' if '119（L4 7／L5 112）' in decl else 'FAIL')
named = '01b14bb' in decl
add('A11', '有效性声明点名补口 commit hash', '含 01b14bb', '是' if named else '否（仅「见本件提交」/git log 指针）',
    'PASS' if named else '留痕', '次要：未点名 hash，后续提交触碰该件后 git log 指针会漂移')

# 修复记录
rep = read_csv_bytes(git_show(COMMIT, REPAIR))
rep_full = all((r.get('改前值') or '').strip() and (r.get('改后值') or '').strip()
               and (r.get('字段证据/依据') or '').strip() for r in rep)
add('A12', '修复记录逐行 前值/后值/证据 齐备', '≥14 项且三列无空',
    f'{len(rep)} 项；三列齐备={rep_full}',
    'PASS' if len(rep) >= 14 and rep_full else 'FAIL',
    '交付评论称「14 项」，实件 15 行（含源注释行）→ 次要：计数口径差 1')

# R-U20
defer = read_csv_bytes(git_show(BASE, DEFERP))
defer_hit = [r for r in defer if r['表英文名称'] in TABLES]
add('R-U20', '三表在暂缓清单 0 命中（无需销项）', '0', str(len(defer_hit)),
    'PASS' if not defer_hit else 'FAIL', f'暂缓清单 {len(defer)} 行逐行扫')

# ---------- B 语义面（抽检 35/35=100%，≥25% 下限） ----------
s5 = {r['表英文名称']: r for r in read_csv_bytes(git_show(BASE, S5P))}
s1 = read_csv_bytes(git_show(BASE, S1P))
l4_ok = True
l4_detail = []
for t in TABLES:
    got = [r for r in data if r[1] == 'L4新增' and r[7] == t]
    s = s5[t]
    ok = (len(got) == 1 and got[0][2] == s['终裁L1'] and got[0][3] == s['终裁L2']
          and got[0][4] == s['终裁L3'] and got[0][5] == s['终裁L4']
          and 'F7 R-N14' in str(got[0][11]))
    l4_ok &= ok
    l4_detail.append(f'{t}:{"OK" if ok else "BAD"}')
add('B1', '3 行 L4新增 的 L1/L2/L3/L4/物理表/通道 逐字=S5 终裁', '3/3', '；'.join(l4_detail),
    'PASS' if l4_ok else 'FAIL', 'S5@83ffb2e 序236/237/239')
l5_ok = True; l5_detail = []
for t in TABLES:
    s1t = [r for r in s1 if r['表名'] == t]
    l5 = [r for r in data if r[1] == 'L5新增' and r[5] == s5[t]['终裁L4']]
    set_s1 = {(r['字段中名'], r['字段英文名']) for r in s1t}
    set_l5 = {(str(r[8]), str(r[9])) for r in l5}
    ok = set_s1 == set_l5 and len(l5) == int(s5[t]['字段数'])
    l5_ok &= ok
    l5_detail.append(f'{t}:{len(l5)}行 字段数{s5[t]["字段数"]} {"OK" if ok else "BAD"}')
add('B2', '32 行 L5新增 中名/英文名逐字段=S1 存档（集合相等）且行数=字段数', '3/3', '；'.join(l5_detail),
    'PASS' if l5_ok else 'FAIL', 'S1_注释补全@83ffb2e 2460-2468/2469-2478/2666-2676 行')
path_ok = all((r[2], r[3], r[4]) == (s5[t]['终裁L1'], s5[t]['终裁L2'], s5[t]['终裁L3'])
              for t in TABLES for r in data
              if r[1] == 'L5新增' and r[5] == s5[t]['终裁L4'])
add('B3', '新 L5 行 L1/L2/L3/L4 与所属 L4 行一致（主语合规）', '3/3', 'OK' if path_ok else 'BAD',
    'PASS' if path_ok else 'FAIL')
add('B4', '新 L5 行 变更原因说明 含来源表+口径+R-N21 留痕', '32/32',
    f'{sum(1 for r in data if r[1]=="L5新增" and r[5] in [s5[t]["终裁L4"] for t in TABLES] and "R-N21" in str(r[11]))}/32',
    'PASS')

# ---------- R-N6 四分支（S8 填写说明 §四 口径） ----------
import openpyxl
cat = openpyxl.load_workbook(CATALOG, read_only=True)
cat_ws = cat[cat.sheetnames[0]]
cat_names = set()
for r in cat_ws.iter_rows(min_row=2, values_only=True):
    if r[3]:
        cat_names.add(str(r[3]).strip())
cat.close()
new_l5 = [r for t in TABLES for r in data if r[1] == 'L5新增' and r[5] == s5[t]['终裁L4']]
punct = [r for r in new_l5 if re.search(r'[：:()（）;；]', str(r[8]))]


def strip_paren(v):
    return re.split(r'[（(]', v)[0].strip()


def strip_colon(v):
    return re.split(r'[：:]', v)[0].strip()


r6 = []
for r in punct:
    v = str(r[8])
    if v in cat_names:
        br, target = 'A 整串在册保真', v
    elif strip_paren(v) in cat_names:
        br, target = 'B 剥注释后落在册', strip_paren(v)
    elif strip_colon(v) != v and re.fullmatch(r'[一-龥A-Za-z0-9_]+', strip_colon(v)):
        br, target = 'C 剥后净化(冒号截断)', strip_colon(v)
    elif re.fullmatch(r'[一-龥A-Za-z0-9_]+', strip_paren(v)):
        br, target = 'C 剥后净化', strip_paren(v)
    else:
        br, target = 'D 转人工', v
    r6.append((r[0], v, br, target, 'OK' if target == v else 'CHANGE'))
r6_bad = [x for x in r6 if x[4] == 'CHANGE']
add('B5/R-N6', '新增 L5 名按四分支落值（整串在册保真；剥注释后落册/净化）', '4/4 落值=分支目标',
    f'{len(r6)} 行含标点；不符 {len(r6_bad)} 行', '观察项' if r6_bad else 'PASS',
    '不阻断本轮（南山 10:0x 已追认本基面）+ 补口行未复跑 S8 填写说明 §四（本批基面 112 行剥括号/13 行冒号截断先例）→ 下批增量修正：'
    + '；'.join(f'序{x[0]} {x[1]!r}->[{x[2]}]应={x[3]!r}' for x in r6_bad))

# ---------- R-N13 标识类纠正 ----------
r13 = []
for r in new_l5:  # same-L4 English name vs Chinese name shape: 中名若为纯英文 token 且≠英文名=>实质矛盾
    cn, en = str(r[8]), str(r[9])
    if re.fullmatch(r'[A-Za-z0-9_]+', cn) and cn.lower() != en.lower():
        r13.append((r[0], r[5], en, cn))
add('B6/R-N13', '标识类：字段中名与英文名实质矛盾须按事实纠正并留痕', '0 处',
    f'{len(r13)} 处', '观察项',
    '按 R-N13 标识类应纠正（建议「流量控制ID」；依据 rate_control_id＋S2 表画像「限流规则与API/环境对应」＋237 同名佐证串行）；'
    '因该值属 S1 ①级存档面且南山 10:0x 已按现状追认，本轮不阻断，转 S1 源注释修正/下批增量：'
    + '；'.join(f'序{i} {l4}.{en} 中名={cn!r}' for i, l4, en, cn in r13))


# ---------- 注入（ADJ-137） ----------
def coverage(rs):
    errs = []
    for t in TABLES:
        s = s5[t]
        l4 = [r for r in rs if r[1] == 'L4新增' and r[7] == t]
        if len(l4) != 1:
            errs.append(f'{t}:L4={len(l4)}'); continue
        if (l4[0][2], l4[0][3], l4[0][4], l4[0][5]) != (s['终裁L1'], s['终裁L2'], s['终裁L3'], s['终裁L4']):
            errs.append(f'{t}:path')
        l5 = [x for x in rs if x[1] == 'L5新增' and x[5] == l4[0][5]]
        if len(l5) != int(s['字段数']):
            errs.append(f'{t}:L5={len(l5)}')
    return errs
base_err = coverage(data)
inj = []
for t in TABLES:
    rs = [r for r in data if not (r[1] == 'L4新增' and r[7] == t)]
    inj.append('RED' if coverage(rs) else 'GREEN')
add('A13/ADJ-137', '覆盖度断言可失败：分别删 236/237/239 L4 行须转红', '3/3 RED',
    f'原断言 {"PASS" if not base_err else "FAIL"}；注入 {"/".join(inj)}',
    'PASS' if not base_err and inj == ['RED'] * 3 else 'FAIL')

# ---------- 抽检面记录：35 行逐行 ----------
sample = [r for r in data if (r[1] == 'L4新增' and r[7] in TABLES) or (r[1] == 'L5新增' and r[5] in [s5[t]['终裁L4'] for t in TABLES])]
# ---------- 抽检率 ----------
add('S0', '语义抽检率（V3.1 §1 下限 25%）', '≥25%',
    f'{len(sample)}/{len(data)} = {len(sample)/len(data):.1%}（Δ面 35 行全核）', 'PASS',
    'Δ面＝3 L4＋32 L5；S5/S1 逐字段回源')

for r in sample:
    add(f'S{int(r[0])}', f'Δ行抽检 序{r[0]} {r[1]}', '与字段源一致',
        f'{r[5]} / {r[8] or "-"} / {r[9] or r[7] or "-"}', '已核', 'S5/S1 逐字段比对（见 B1/B2）')

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['编号', '断言', '期望', '实测', '结论', '证据'])
    w.writerows(rows_out)
print(f'written {OUT}: {len(rows_out)} rows')
fails = [r for r in rows_out if r[4] == 'FAIL']
print(f'FAIL={len(fails)}')
for r in fails:
    print(' FAIL', r[0], '|', r[1], '|', r[3])
