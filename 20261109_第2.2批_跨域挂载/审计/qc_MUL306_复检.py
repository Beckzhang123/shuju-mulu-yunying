#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-306 复检：机械面＋delta 面可复算脚本（qc-auditor·2026-11-11）

用法：python3 qc_MUL306_复检.py [rev]
默认 rev=HEAD。所有断言只读 git 对象（git show），不读工作树，
不受并发席未提交改动影响。

输出：每条断言 `编号,断言,期望,结论,实测`，可直接落 03_审计/抽检记录_MUL-306.csv。
"""
import hashlib
import io
import subprocess
import sys

import openpyxl

REPO = '/home/knodo/catalog-workspace'
REV = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
OLD = '数据标注产线'
NEW = '数据标注管理'


def git(*args, binary=False):
    r = subprocess.run(['git', '-C', REPO, *args], capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout if binary else r.stdout.decode('utf-8', 'replace')


def blob(rev, path):
    return git('show', f'{rev}:{path}', binary=True)


def lsx(rev, path):
    out = git('-c', 'core.quotepath=false', 'ls-tree', '-r', '--name-only', rev, path)
    return [x for x in (out or '').splitlines() if x.endswith('.xlsx')]


def load(rev, path):
    return openpyxl.load_workbook(io.BytesIO(blob(rev, path)))


def count_name(wb, name):
    n = 0
    for sh in wb.sheetnames:
        for row in wb[sh].iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    n += c.value.count(name)
    return n


def data_rows(rev, path, sheet=None):
    wb = load(rev, path)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    return sum(1 for r in ws.iter_rows(min_row=2)
               if any(c.value not in (None, '') for c in r))


def cell_diffs(rev_a, rev_b, paths_a, paths_b):
    total = 0
    for pa, pb in zip(paths_a, paths_b):
        wa, wb = load(rev_a, pa), load(rev_b, pb)
        if wa.sheetnames != wb.sheetnames:
            raise SystemExit(f'sheet 名不等：{pa}')
        for sh in wa.sheetnames:
            sa, sb = wa[sh], wb[sh]
            for r in range(1, max(sa.max_row, sb.max_row) + 1):
                for c in range(1, max(sa.max_column, sb.max_column) + 1):
                    if sa.cell(r, c).value != sb.cell(r, c).value:
                        total += 1
    return total

DELIV = '20261109_三批两模板交付_20261110/'
BATCH = '20261109_第2.2批_跨域挂载/产物/'
D22 = [DELIV + 'L3变更申请_第2.2批.xlsx'] + [DELIV + f'L4L5变更申请_第2.2批_卷{v}.xlsx' for v in (1, 2, 3)]
B22 = [BATCH + 'L3变更申请_第2.2批.xlsx'] + [BATCH + f'L4L5变更申请_第2.2批_卷{v}.xlsx' for v in (1, 2, 3)]
S7 = BATCH + 'S7_挂载方案_三档.xlsx'
PRE = '8f6f482'      # 本单前一个 commit（76730e5 的父）
SUPP = '21320dd'     # S7 补件 commit

rows = []


def A(code, desc, expect, ok, actual):
    rows.append((code, desc, expect, 'PASS' if ok else 'FAIL', actual))


# A0 开检：交付 commit 在本容器可独立取证
ok = all(git('cat-file', '-e', f'{c}^{{commit}}') is not None for c in ['76730e5', '2f6c0f4', SUPP])
A('A0', '交付 commit 本容器可取（76730e5/2f6c0f4/21320dd）', '3/3 可取', ok,
  'cat-file -e 三 commit 均返回 0' if ok else '有 commit 不可取')

# A1 6 件 pin 逐一与开工基线相等
pins = [(DELIV + 'L3变更申请_第2.2批.xlsx', '5c3d7b4'),
        (DELIV + 'L4L5变更申请_第2.2批_卷1.xlsx', 'f3a0f85'),
        (DELIV + 'L4L5变更申请_第2.2批_卷2.xlsx', '5c3d7b4'),
        (DELIV + 'L4L5变更申请_第2.2批_卷3.xlsx', '535dc34')]
same = [p for p, pin in pins if blob('2b3ab64', p) == blob(pin, p)]
A('A1', '4 件 xlsx pin 与开工基线 2b3ab64 逐字节相等', '4/4', len(same) == 4, f'{len(same)}/4 相等')
pin2 = [(DELIV + '_有效性声明.md', '5153cf9'), (DELIV + 'md5清单.csv', '5d54f42')]
drift = [(p, git('diff', '--quiet', '2b3ab64', pin, '--', p)) for p, pin in pin2]

# A2 改名总量：交付侧/批次侧各 151，合计 302；S7 补件 8 → 310
csv_rows = [r for r in (git('show', f'{SUPP}:20261109_第2.2批_跨域挂载/审计/改名落件_MUL-306.csv') or '').splitlines() if r.strip()]
A('A2', '改名落件 CSV 数据行（含表头外）=', '310', len(csv_rows) - 1 == 310, f'{len(csv_rows) - 1} 行')

# A3 旧名在 2.2 面 8 件＋S7 内命中 0；新名 151/侧
hits_old = {}
hits_new = {}
for p in D22 + B22 + [S7]:
    wb = load(REV, p)
    hits_old[p] = count_name(wb, OLD)
    hits_new[p] = count_name(wb, NEW)
A('A3', '2.2 面 8 件＋S7 旧名命中', '0（全 9 件）', sum(hits_old.values()) == 0,
  '；'.join(f'{k.split("/")[-1]}={v}' for k, v in hits_old.items() if v) or '全 0')
deliv_new = sum(hits_new[p] for p in D22)
batch_new = sum(hits_new[p] for p in B22)
A('A4', '新名计数 交付侧/批次侧', '151/151（S7 另计 8）', deliv_new == 151 and batch_new == 151,
  f'交付侧={deliv_new}／批次侧={batch_new}／S7={hits_new[S7]}')

# A5 逐格改动面＝纯改名（前值.replace(旧,新)==后值），零旁损
rename_ok, rename_total, other = True, 0, 0
for pa in D22:
    pb = BATCH + pa.split('/')[-1]
    wa = load(PRE, pa)
    wb2 = load(REV, pa)
    if wa.sheetnames != wb2.sheetnames:
        rename_ok = False
        continue
    for sh in wa.sheetnames:
        sa, sb = wa[sh], wb2[sh]
        for r in range(1, max(sa.max_row, sb.max_row) + 1):
            for c in range(1, max(sa.max_column, sb.max_column) + 1):
                v1, v2 = sa.cell(r, c).value, sb.cell(r, c).value
                if v1 != v2:
                    if isinstance(v1, str) and isinstance(v2, str) and v1.replace(OLD, NEW) == v2:
                        rename_total += 1
                    else:
                        other += 1
A('A5', '交付面全簿改动格＝纯改名且旁损 0', '151 格改名／0 旁损',
  rename_ok and other == 0, f'改名 {rename_total} 格／其它差异 {other} 格')

# A6 结构面零改动（sheet 名/DV/合并/列宽/冻结）
def prof(rev, p):
    wb = load(rev, p)
    return {ws.title: (ws.max_row, ws.max_column, len(ws.data_validations.dataValidation),
                       len(ws.merged_cells.ranges),
                       tuple(sorted((k, v.width) for k, v in ws.column_dimensions.items())),
                       ws.freeze_panes) for ws in wb.worksheets}


struct_same = all(prof(PRE, p) == prof(REV, p) for p in D22 + [S7] if p != S7)
A('A6', '结构面（sheet/DV/合并/列宽/冻结）改名前后一致', '全部一致', struct_same,
  '交付面 4 件一致' if struct_same else '存在结构差异')

# A7 卷3 补落：源 535dc34 md5 ＝ 复制时目标 md5
src_md5 = hashlib.md5(blob('535dc34', DELIV + 'L4L5变更申请_第2.2批_卷3.xlsx')).hexdigest()
A('A7', '卷3 源 md5（535dc34）', '7cd81cd504592eb480891008461d4525',
  src_md5 == '7cd81cd504592eb480891008461d4525', src_md5)
pre_exist = git('cat-file', '-e', f'{PRE}:{BATCH}L4L5变更申请_第2.2批_卷3.xlsx')
A('A8', '补落前批次产物目录无卷3', '不存在', pre_exist is None,
  '8f6f482 内不存在' if pre_exist is None else '已存在')

# A9 声明三处订正
decl = git('show', f'{REV}:{DELIV}_有效性声明.md')
A('A9', "声明 '16 件' 残留", '0', decl.count('16 件') == 0, f'{decl.count("16 件")} 处')
A('A10', '声明 2.5 批行数（明细覆盖 7 件）', '2 行并卷式（含 7 件名）',
  sum(1 for l in decl.splitlines() if '第2.5批' in l and l.startswith('|')) == 2,
  f'{sum(1 for l in decl.splitlines() if "第2.5批" in l and l.startswith("|"))} 行')
import re

names = set()
for line in decl.splitlines():
    if not line.startswith('|') or '.xlsx' not in line:
        continue
    cell = line.split('|')[1].strip()
    parts = cell.split('／')
    if len(parts) > 1:
        m = re.match(r'^(.*_卷)(\d+)$', parts[0])
        for p in parts:
            names.add(f'{m.group(1)}{re.findall(r"[0-9]+", p)[-1]}.xlsx')
    else:
        names.add(cell)
tree = set(x.split('/')[-1] for x in lsx(REV, DELIV))
A('A11', '声明件名集 == 交付目录 xlsx 集', f'{len(tree)}/{len(tree)}', names == tree,
  f'声明 {len(names)} 件／盘上 {len(tree)} 件／差 {sorted(names ^ tree) or "∅"}')

# A12 md5清单：行数、逐件现算、4 行注记
md5txt = (git('show', f'{REV}:{DELIV}md5清单.csv') or '').lstrip('﻿')
md5rows = [l.split(',') for l in md5txt.splitlines() if l.strip()]
bad = [(r[0], r[2]) for r in md5rows if hashlib.md5(blob(REV, DELIV + r[0])).hexdigest() != r[2]]
annot = [r for r in md5rows if len(r) > 3]
A('A12', 'md5清单 行数／逐件现算相等', f'{len(tree)} 行／0 不符',
  len(md5rows) == len(tree) and not bad, f'{len(md5rows)} 行／不符 {len(bad)} 件')
A('A13', 'md5清单注记行在本单后被保留', '4 行仍带「刷新@76730e5」', len(annot) == 4,
  f'{len(annot)} 行（注记如被抹，R-U40② 的「谁改件谁刷行」留痕即失）')

# A14 交付面 vs 批次面内容一致（逐格）
d = cell_diffs(REV, REV, D22, B22)
A('A14', '交付面 4 件 vs 批次面 4 件逐格 diff', '0', d == 0, f'{d} 格')

# A15 行数对账（声明值 vs 实测）
cnt = {p.split('/')[-1]: data_rows(REV, p) for p in D22}
expect = {'L3变更申请_第2.2批.xlsx': 2, 'L4L5变更申请_第2.2批_卷1.xlsx': 498,
          'L4L5变更申请_第2.2批_卷2.xlsx': 475, 'L4L5变更申请_第2.2批_卷3.xlsx': 32}
mis = {k: (v, expect[k]) for k, v in cnt.items() if v != expect[k]}
A('A15', '2.2 四件数据行数 == 声明值', '2/498/475/32', not mis, str(cnt))

# A16 自证迟滞（LS-1）：交付评论声称的 302/0 是否仍与当前 HEAD 一致
A('A16', '交付面新名计数在后续 6 个 commit 后是否仍为 151/侧', '151/151',
  sum(count_name(load(REV, p), NEW) for p in D22) == 151, f'{sum(count_name(load(REV, p), NEW) for p in D22)}')

# ---- B 语义深检（抽检率下限 25%：交付面 151 格 → 全量格面核主语/归属，另抽 39 行回字段源）----
# B1 移出至暂缓三列（E/J/K）行内自洽：同一条暂缓行的 L3名/移出原因/宿主全路径必须同口径
tot = bad_rows = 0
for p in D22[1:]:
    w = load(REV, p)
    ws = w['移出至暂缓']
    hdr = [c.value for c in ws[1]]
    ci = {h: i + 1 for i, h in enumerate(hdr) if h}
    for r in range(2, ws.max_row + 1):
        e = ws.cell(r, ci['*L3业务对象']).value
        if not isinstance(e, str) or NEW not in e:
            continue
        tot += 1
        j, k = ws.cell(r, ci['移出原因']).value, ws.cell(r, ci['宿主L4全路径']).value
        if not (isinstance(j, str) and NEW in j) or not (isinstance(k, str) and NEW in k) or OLD in (k or ''):
            bad_rows += 1
A('B1', '移出至暂缓 行级三列同口径（L3名/移出原因/宿主全路径）', f'{tot} 行全一致',
  bad_rows == 0, f'{tot} 行命中／不符 {bad_rows} 行')

# B2 宿主全路径段位：L3 名必须落在第 3 段（R-N20 段位铁律）
seg_bad = []
for p in D22[1:]:
    ws = load(REV, p)['移出至暂缓']
    hdr = [c.value for c in ws[1]]
    ci = {h: i + 1 for i, h in enumerate(hdr) if h}
    for r in range(2, ws.max_row + 1):
        k = ws.cell(r, ci['宿主L4全路径']).value
        if isinstance(k, str) and NEW in k:
            seg = k.split('/')
            if len(seg) < 4 or seg[:3] != ['信息科技', '数据管理', NEW]:
                seg_bad.append((p.split('/')[-1], r, k))
A('B2', '宿主全路径段位＝信息科技/数据管理/<新名>/L4', '0 处越段', not seg_bad, f'{len(seg_bad)} 处')

# B3 明细页 L3 名 vs L1/L2 归属一致（张冠李戴＝致命）
mm = tot2 = 0
for p in D22[1:]:
    ws = load(REV, p)['变更申请明细']
    hdr = [c.value for c in ws[1]]
    ci = {h: i + 1 for i, h in enumerate(hdr) if h}
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, ci['*L3业务对象']).value == NEW:
            tot2 += 1
            if (ws.cell(r, ci['*L1数据域']).value, ws.cell(r, ci['*L2数据主题']).value) != ('信息科技', '数据管理'):
                mm += 1
A('B3', '明细页新名行 L1/L2 归属', f'{tot2} 行全＝信息科技/数据管理', mm == 0, f'{tot2} 行／不符 {mm}')

# B4 L3 模板：名称/定义/域 三处主语同一实体
ws = load(REV, D22[0])['L3变更申请明细']
b4 = (ws['D2'].value == NEW and (ws['B2'].value, ws['C2'].value) == ('信息科技', '数据管理')
      and NEW in str(ws['E2'].value))
A('B4', 'L3 模板 名称列/定义句/L1/L2 主语同一', 'D2=新名·B2C2=信息科技/数据管理·E2 含新名', b4,
  f'D2={ws["D2"].value}／B2C2={ws["B2"].value},{ws["C2"].value}／E2含新名={NEW in str(ws["E2"].value)}')

# B5 定义句只替换名称串（未重写整句）：新旧定义仅该串不同
e_old = load(PRE, D22[0])['L3变更申请明细']['E2'].value
e_new = ws['E2'].value
A('B5', 'L3 定义句＝只替换名称串（非整句重写）', 'e_old.replace(旧,新)==e_new',
  isinstance(e_old, str) and e_old.replace(OLD, NEW) == e_new, f'等长差异 {len(e_new)-len(e_old)} 字符')

# B6 改名未触碰「标注产线流程节点实例信息」等 L4 实体名（同词根不同对象，误替换即致命）
ph_bad = []
for p in D22:
    wb2 = load(REV, p)
    for sh in wb2.sheetnames:
        for row in wb2[sh].iter_rows():
            for c in row:
                if isinstance(c.value, str) and '数据标注管理产线' in c.value:
                    ph_bad.append((p.split('/')[-1], sh, c.coordinate))
A('B6', '误替换产物「数据标注管理产线」', '0 格', not ph_bad, f'{len(ph_bad)} 格')

# B7 跨批命名一致性：2.6 批同源 ai_label 表在下游用了哪个名（本单范围外，记为观察项）
p26 = DELIV + 'L4L5变更申请_第2.6批_卷1.xlsx'
try:
    wb26 = load(REV, p26)
    o26 = count_name(wb26, OLD)
    n26 = count_name(wb26, NEW)
except Exception:
    o26, n26 = -1, -1
A('B7', '同包 2.6 批同源表 L3 名与本单新名一致（全局一致性）', 'old=0', o26 == 0,
  f'2.6卷1 旧名 {o26} 格／新名 {n26} 格（范围外，见裁定 C 项）')

# ---- C 补件轮增量断言（catalog-lead 补件＋口径更正 v2 的验收口径）----
C_COMMIT = '21320dd'

# C1 补件 commit 恰 3 件
cfiles = [x for x in (git('-c', 'core.quotepath=false', 'show', '--name-only',
                          '--pretty=format:', C_COMMIT) or '').splitlines() if x]
A('C1', '补件 commit 文件数', '3（声明／S7三档／改名落件CSV）', len(cfiles) == 3,
  f'{len(cfiles)} 件：' + '；'.join(x.split('/')[-1] for x in cfiles))

# C2 S7 全簿值 diff 恰 8 格且坐标为 J2/J3/J5/J6/U2/U3/U5/U6
want = {('人工裁决', x + r) for x in ('J', 'U') for r in ('2', '3', '5', '6')}
wa, wb2 = load(C_COMMIT + '^', S7), load(C_COMMIT, S7)
got = {(sh, wa[sh].cell(r, c).coordinate)
       for sh in wa.sheetnames if sh in wb2.sheetnames
       for r in range(1, max(wa[sh].max_row, wb2[sh].max_row) + 1)
       for c in range(1, max(wa[sh].max_column, wb2[sh].max_column) + 1)
       if wa[sh].cell(r, c).value != wb2[sh].cell(r, c).value}
A('C2', 'S7 全簿值 diff 坐标', '恰 8 格＝人工裁决 J/U×2,3,5,6', got == want,
  f'{len(got)} 格，坐标集{"相符" if got == want else "不符：" + str(sorted(got ^ want))}')

# C3 S7 sheets 数 4、DV 改前改后均 0
dv_a = sum(len(w.data_validations.dataValidation) for w in wa.worksheets)
dv_b = sum(len(w.data_validations.dataValidation) for w in wb2.worksheets)
A('C3', 'S7 sheets 数／DV 改前→改后', '4 页／0→0',
  wa.sheetnames == wb2.sheetnames and len(wb2.sheetnames) == 4 and dv_a == 0 and dv_b == 0,
  f'{len(wb2.sheetnames)} 页／{dv_a}→{dv_b}')

# C4 v2 硬门③：md5清单 vs 开工基线 2b3ab64 恰 4 行变动（diff 行数 4+/4-）
m_a = (git('show', f'2b3ab64:{DELIV}md5清单.csv') or '').lstrip('﻿').splitlines()
m_b = (git('show', f'{C_COMMIT}:{DELIV}md5清单.csv') or '').lstrip('﻿').splitlines()
A('C4', 'md5清单 vs 2b3ab64 变动行数', '恰 4 行（其余 17 行逐字不动）',
  len(m_a) == len(m_b) and sum(1 for x, y in zip(m_a, m_b) if x != y) == 4,
  f'{len(m_a)}→{len(m_b)} 行／变动 {sum(1 for x, y in zip(m_a, m_b) if x != y)} 行')

# C5 v2 硬门②：声明表物理行 14（14 行覆盖 21 件）
dn = git('show', f'{C_COMMIT}:{DELIV}_有效性声明.md')
A('C5', '声明表物理行数（并卷式）', '14 行覆盖 21 件',
  sum(1 for l in dn.splitlines() if l.startswith('|') and '.xlsx' in l) == 14,
  f'{sum(1 for l in dn.splitlines() if l.startswith("|") and ".xlsx" in l)} 行／覆盖 {len(names)} 件')

# C6 补件时点批次侧卷3 仍是 f7702d96（未被并发重同步）——用于区分「谁改的」
v3 = hashlib.md5(blob(C_COMMIT, BATCH + 'L4L5变更申请_第2.2批_卷3.xlsx')).hexdigest()
A('C6', f'补件 commit {C_COMMIT} 时批次侧卷3 md5', 'f7702d968dd8bf80…（改后待同步态）',
  v3.startswith('f7702d968dd8bf80'), v3)

# C7 孤儿 commit c3d52ce：非 HEAD 祖先、未被任何分支包含、内容齐全可取证
orphan = git('cat-file', '-t', 'c3d52ce') == 'commit\n' and \
    subprocess.run(['git', '-C', REPO, 'merge-base', '--is-ancestor', 'c3d52ce', 'HEAD']).returncode != 0
A('C7', '孤儿 commit c3d52ce 状态', '存在但非 HEAD 祖先（未混入主干）', orphan,
  'commit 对象在库／merge-base 判定非祖先')

print('编号,断言,期望,结论,实测')
for r in rows:
    print(','.join(str(x).replace(',', '，') for x in r))
print(f'\n# rev={REV[:7]}  FAIL={sum(1 for r in rows if r[3]=="FAIL")}/{len(rows)}', file=sys.stderr)
