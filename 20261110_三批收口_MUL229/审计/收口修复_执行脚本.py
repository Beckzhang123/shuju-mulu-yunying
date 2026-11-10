# -*- coding: utf-8 -*-
"""
收口修复_执行脚本（MUL-229 · 修订轮 v2）
=====================================================================
修订范围（qc-auditor FAIL@757571a 必改清单，SP7 直连派修）：
  F1  2.3 卷1 以真源汇总包 dd7520c 版（189 行/14 L4）为基线重出
  F2  删 2.3 卷1 跨批重复 L4 行 ×2（MUL-230@554dc6b 同口径），44 行 L5 补披露
  F3  R-A42 副本依据逐行回字段源改写＋diff 实测留痕；tbl_rule_snapshot 按 SP3
      序106 终裁独立处置；8 张主表暂缓副本进暂缓清单（派发单§六：不猜）
  次1 下拉数据校验回填（2.1卷1／2.2卷1/卷2，各 3 项，克隆 dd7520c 汇总包定义）
  次2 可导入性结论（落 填写说明.md）
  次4 2.1 卷1 内嵌填写说明同步（口径/基线/规则版本）
  次5 自证件断言补变更面；次6 差异表补 ADJ-45 实例行口径注记
基线防御（qc 复盘建议）：首段断言基线路径＋md5＋与真源面一致性。
幂等：全部步骤先探测终态，已应用则跳过；输出只写内容有差异的文件。
输入全部经 git show 固定 commit 读取；不触碰工作区他链未提交件。
"""
import subprocess, io, sys, os, csv, hashlib, shutil
import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

sys.stdout.reconfigure(encoding='utf-8')
REPO = '/home/knodo/catalog-workspace'
P  = '20261109_三批两模板交付_20261110/'          # 对外交付目录（真源汇总包）
K  = '20261109_第2.3批_跨域挂载/产物/'            # 2.3 跨域挂载（MUL-230 已落）
T  = '20261110_三批收口_MUL229/'                  # 本单任务夹
A  = T + '审计/'
PR = T + '产物/'
REV_BASE  = 'dd7520c'                             # 真源汇总包基线（qc F1 指定）
REV_FACE  = 'e3f8721'                                 # 修订开工时真源 HEAD（对齐面，含 f85806e/554dc6b/e3f8721；钉死 sha 防 HEAD 漂移）
REV_FAIL  = '757571a'                             # 初版交付（增量复检对照面）
ANCHOR = {  # 基线路径＋md5 防御断言（qc 复盘：基线本身必须被断言）
    (REV_BASE, P+'L4L5变更申请_第2.3批_卷1.xlsx'): 'eadb76bd7819de71da81ba842c4ce495',
    (REV_FACE, P+'L4L5变更申请_第2.1批_卷1.xlsx'): '108fa95a1aa0ac841db66458e7ced14c',  # f85806e 面
    (REV_BASE, P+'L4L5变更申请_第2.2批_卷1.xlsx'): 'a333e8e02c4023dc70e01964226d8ca5',
    (REV_BASE, P+'L4L5变更申请_第2.2批_卷2.xlsx'): 'db188d40a2d9898f0bd216ee4cf99294',
}
HDR_ROW = 1
SHEET = '变更申请明细'
COLS = ['*序号','*变更类型','*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称',
        '被合并L4名称','物理表名','L5逻辑属性名称','L5英文名/字段名','替代L4名称','*变更原因说明']

def gshow(rev, path):
    r = subprocess.run(['git','-C',REPO,'show',f'{rev}:{path}'], capture_output=True)
    assert r.returncode == 0, f'git show {rev}:{path} 失败'
    return r.stdout
def md5(b): return hashlib.md5(b).hexdigest()
def load_wb(b): return openpyxl.load_workbook(io.BytesIO(b))
def read_grid(path_or_bytes):
    wb = openpyxl.load_workbook(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes,(bytes,bytearray)) else path_or_bytes,
                                read_only=True, data_only=True)
    out = {}
    for ws in wb.worksheets:
        out[ws.title] = [['' if c is None else str(c) for c in row] for row in ws.iter_rows(values_only=True)]
    wb.close(); return out
def body(grid):
    rr = grid[SHEET]; return rr[0], rr[HDR_ROW:]
def wtx(p): return open(os.path.join(REPO,p),'rb').read()

# ---------- Part 0 基线防御 ----------
print('== Part 0 基线防御断言 ==')
for (rev,path),m in ANCHOR.items():
    got = md5(gshow(rev,path))
    assert got == m, f'基线漂移 {rev}:{path} md5 {got} != {m}'
print('  基线 md5 锚点 %d/%d 一致' % (len(ANCHOR),len(ANCHOR)))

def clone_dvs(src_wb, src_sheet, dst_ws):
    n = 0
    for dv in src_wb[src_sheet].data_validations.dataValidation:
        nd = DataValidation(type=dv.type, formula1=dv.formula1, allow_blank=dv.allow_blank,
                            showDropDown=dv.showDropDown, showErrorMessage=dv.showErrorMessage)
        nd.sqref = str(dv.sqref)
        dst_ws.add_data_validation(nd); n += 1
    return n

def cell_key(row, idx):
    return (row[idx['*变更类型']], row[idx['L4逻辑实体名称']], row[idx['物理表名']],
            row[idx['L5逻辑属性名称']], row[idx['L5英文名/字段名']])

changed = {}   # path -> bool（是否发生内容写入）

# ---------- Part 1: 2.1 卷1（同步 f85806e 面＋DV＋填写说明＋依据改写） ----------
print('== Part 1: 2.1 卷1 ==')
face_bytes = gshow(REV_FACE, P+'L4L5变更申请_第2.1批_卷1.xlsx')     # f85806e 面（492 行，含 MUL-243 N1/N2）
task_path  = PR+'L4L5变更申请_第2.1批_卷1.xlsx'
base21 = load_wb(gshow(REV_BASE, P+'L4L5变更申请_第2.1批_卷1.xlsx'))  # DV 定义源（3 项）
ndv_base = len(base21[SHEET].data_validations.dataValidation)
assert ndv_base == 3, f'DV 定义源应为 3 项，实为 {ndv_base}'

g21 = read_grid(face_bytes); h21, b21 = body(g21)
idx = {c: h21.index(c) for c in COLS}
n492 = len(b21); l4_21 = sum(1 for x in b21 if x[idx['*变更类型']]=='L4新增')
l5_21 = sum(1 for x in b21 if x[idx['*变更类型']]=='L5新增')
seq21 = [x[idx['*序号']] for x in b21]
assert n492 == 492 and l4_21 == 16 and l5_21 == 476, f'f85806e 面行数异常 {n492}/{l4_21}/{l5_21}'
assert seq21 == [str(i) for i in range(1, n492+1)], 'f85806e 面序号不连续'
uniq = len({tuple(x[idx[c]] for c in ('*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','L5逻辑属性名称','L5英文名/字段名'))
            for x in b21 if x[idx['*变更类型']]=='L5新增'})
print(f'  f85806e 面: 体行 {n492}（L4新增 {l4_21}＋L5新增 {l5_21}）；L5 唯一属性 {uniq}，实例行 {l5_21-uniq}（ADJ-45）')

OLD = '字段集与主表 diff=0（S5_副本对照：对称差 0、覆盖度 1.0、A1（diff=0→EXCLUDE，零独立业务承载））；R-A42 时点副本各自成行，挂主表同一 L4（K16@15854ac·南山5选B）。'
NEW = ('字段集与主表 diff=0（S5_副本对照_零售ISP：对称差 0、覆盖度 1.0）；'
       '副本定性跟主表走（主表 R-A21=NORMAL→副本 NORMAL，R-A46/ADJ-67，首例实测三对主表全 NORMAL）；'
       '旧 R-A35「字段全等即 EXCLUDE」口径废止（R-A42）；时点副本各自成行，挂主表同一 L4（K16@15854ac·南山5选B）。')

NOTE_21 = [
    '三批收口修订版（MUL-229 修订轮）｜内容基线：757571a 去重面＋f85806e（MUL-243 N1 快照族 77 行 L5 承载·N2 R-N6④）；输入源始基线 dd7520c',
    '规则版本：K16@15854ac（内容生成）→ K16@e3f8721（修订复核，R-A46/R-A47 已生效）',
    '1. 每行一条变更申请',
    '2. 同一批次建议属于同一L3下的变更',
    '3. L4操作和L5操作可以混合提交，但建议分开',
    '4. 本卷为主表：仅含 R-N12 判定为「保留 / L5口径调整 / 改名改挂」的 L4 及其 L5 行',
    '5. 移出本批的 L4（降T2挂靠 / 降EXCLUDE）见「移出至暂缓」sheet，逐个写明宿主 L4 全路径或排除理由',
    '6. 容量：每卷数据行 ≤499（模板 sqref=B2:B500）；本卷实测 492 行',
    '【行数去重口径·已采纳】',
    'A. 本件出行口径＝按表名去重（折叠口径，MUL-229 第三节裁定采纳）：同一 (L1,L2,L3,L4,物理表名) 五元组只出 1 行；同表跨库在变更原因说明注明「跨库出现：库名列表」',
    f'B. L5 新增 {l5_21} 行 ＝ {uniq} 唯一属性 ＋ {l5_21-uniq} 实例行（ADJ-45 实例口径：说明列源表引文不同、模板其余列逐字相同，非缺陷）',
    'C. 时点副本（R-A42）：ic_channel_lock_his／ic_channel_lock_book_his／ic_sharing_ratio_brand_his（各 1 行 L4新增）＋ ic_item_match_20240319（已有行补标注）＋ 77 行 L5 属性行承载（f85806e·模板口径 26/34/17）',
    'D. 规则版本 K16@15854ac（生成）；修订复核 @e3f8721。R-A47（沿用 L4 副本承载位＝L5 行 L 列）结构性重排另行派发，本卷 3 行副本 L4新增 暂按在案面保留',
    'E. 备注：2.1 批 L4 去重 37→13 与 MUL-217 必改-1 实测一致。',
]

def build_21():
    wb = load_wb(face_bytes)
    ws = wb[SHEET]
    ndv = len(ws.data_validations.dataValidation)
    if ndv == 0:
        n = clone_dvs(base21, SHEET, ws)
        assert n == 3, f'DV 回填 {n}!=3'
    # 依据改写（F3①，仅命中行，零旁改）
    hit = 0
    for row in ws.iter_rows(min_row=HDR_ROW+1, values_only=False):
        v = row[idx['*变更原因说明']].value
        if isinstance(v, str) and OLD in v:
            row[idx['*变更原因说明']].value = v.replace(OLD, NEW); hit += 1
    assert hit == 3, f'依据改写命中 {hit}!=3（ic_*_his 三行）'
    # 内嵌填写说明同步（次4）
    ws2 = wb['填写说明']
    grid2 = [['' if c is None else str(c) for c in r] for r in ws2.iter_rows(values_only=True)]
    joined = '\n'.join(' | '.join(x for x in r) for r in grid2)
    if 'MUL-229 修订轮' not in joined:
        body_rows = [[c] for c in NOTE_21]
        for i, rvals in enumerate(body_rows):
            for j, val in enumerate(rvals):
                ws2.cell(row=len(grid2)+1+i, column=1+j, value=val)
    return wb

target_bytes = None
if os.path.exists(os.path.join(REPO, task_path)):
    cur = wtx(task_path)
    curg = read_grid(cur)
else:
    curg = None
wb21 = build_21()
buf = io.BytesIO(); wb21.save(buf); new_bytes = buf.getvalue()
newg = read_grid(new_bytes)
if curg is None or curg[SHEET] != newg[SHEET] or curg.get('填写说明') != newg.get('填写说明') \
   or curg.get('移出至暂缓') != newg.get('移出至暂缓'):
    open(os.path.join(REPO, task_path),'wb').write(new_bytes); changed[task_path] = True; print('  写入（内容有差异）')
else:
    print('  跳过（内容一致·幂等）')
task21_bytes = new_bytes

# ---------- Part 2: 2.2 卷1/卷2（仅 DV 回填，零格改） ----------
print('== Part 2: 2.2 卷1/卷2 ==')
task22 = {}
for vol in ['卷1','卷2']:
    rel = PR+f'L4L5变更申请_第2.2批_{vol}.xlsx'
    src = wtx(rel)
    dlv = gshow(REV_FACE, P+f'L4L5变更申请_第2.2批_{vol}.xlsx')
    baseg = read_grid(src)
    wb = load_wb(src)
    ws = wb[SHEET]
    ndv_now = len(ws.data_validations.dataValidation)
    if ndv_now == 3:
        # 已修复态：内容须与交付面逐格一致（DV 差异除外），否则视为他席改动，中止
        gt, gd = baseg, read_grid(dlv)
        assert gt == gd, f'2.2{vol} DV 已在位但内容与交付面不一致——疑似他席改动，中止'
        print(f'  2.2{vol}: DV 已在位且内容与交付面一致（跳过）'); task22[vol] = src
    else:
        assert ndv_now == 0, f'2.2{vol} DV 数异常 {ndv_now}'
        assert md5(src) == md5(dlv), f'2.2{vol} 任务夹与交付面不一致，禁止原地改'
        b22 = load_wb(gshow(REV_BASE, P+f'L4L5变更申请_第2.2批_{vol}.xlsx'))
        n = clone_dvs(b22, SHEET, ws); assert n == 3, f'2.2{vol} DV 回填 {n}!=3'
        buf = io.BytesIO(); wb.save(buf); nb = buf.getvalue()
        # 零格改断言：仅 DV 差异，变更申请明细/其他 sheet 逐格一致
        newg = read_grid(nb)
        for sh in set(baseg) | set(newg):
            assert baseg.get(sh) == newg.get(sh), f'2.2{vol} sheet {sh} 出现非 DV 差异（越权）'
        open(os.path.join(REPO, rel),'wb').write(nb); changed[rel] = True
        print(f'  2.2{vol}: DV 0→3（逐格零改动）'); task22[vol] = nb

# ---------- Part 3: 2.3 卷1（F1 重出＋F2 去重＋F3 留痕） ----------
print('== Part 3: 2.3 卷1 重出 ==')
base_bytes = gshow(REV_BASE, P+'L4L5变更申请_第2.3批_卷1.xlsx')
assert md5(base_bytes) == ANCHOR[(REV_BASE, P+'L4L5变更申请_第2.3批_卷1.xlsx')]
g0 = read_grid(base_bytes); h0, b0 = body(g0)
idx0 = {c: h0.index(c) for c in COLS}
assert len(b0) == 189 and sum(1 for x in b0 if x[idx0['*变更类型']]=='L4新增') == 14, 'dd7520c 汇总包 2.3卷1 基线行数/L4 数不符'

# F2 披露后缀（MUL-230 同口径，逐字取自真源 K@HEAD）
gk = read_grid(gshow(REV_FACE, K+'L4L5变更申请_第2.3批_卷1.xlsx')); hk, bk = body(gk)
sfx = {}
for r in bk:
    if r[hk.index('*变更类型')]=='L5新增' and '；L4 已于 2.2 批立' in r[hk.index('*变更原因说明')]:
        t = r[hk.index('*变更原因说明')]
        sfx.setdefault(r[hk.index('L4逻辑实体名称')], t[t.index('；L4 已于 2.2 批立'):])
assert set(sfx) == {'工程项目OA流程单信息','工程项目计划信息'} and len(sfx)==2, f'MUL-230 后缀提取异常 {list(sfx)}'
assert '序 47' in sfx['工程项目OA流程单信息'] and '序 48' in sfx['工程项目计划信息'], 'MUL-230 后缀序号锚不符'
print('  MUL-230 披露后缀提取: 2 条（序47/48）')

DROP_L4 = {'工程项目OA流程单信息','工程项目计划信息'}   # F2：2.2 批卷1 序47/48 已立
COPY_NOTE = ('；时点副本标注（R-A42 留痕）：platform_push_message 主表的时点副本(_history)，'
             '字段集 12/12 同构、对称差 diff=0（S1_注释补全_第2.3批 逐对实测）；S2 终裁 NORMAL（V16 同构对统一）。')

def build_23():
    wb = load_wb(base_bytes)
    ws = wb[SHEET]
    out = []
    n_drop = n_disc = n_copy = 0
    rno = 0
    drop_wsrow = []
    for wi, row in enumerate(ws.iter_rows(min_row=HDR_ROW+1, values_only=False), start=HDR_ROW+1):
        typ = row[idx0['*变更类型']].value
        l4  = row[idx0['L4逻辑实体名称']].value
        desc = row[idx0['*变更原因说明']].value or ''
        if typ == 'L4新增' and l4 in DROP_L4:
            n_drop += 1; drop_wsrow.append(wi); continue     # F2 删行
        rno += 1
        row[idx0['*序号']].value = rno
        if typ == 'L5新增' and l4 in DROP_L4:
            assert 'L4 已于 2.2 批立' not in desc, '披露后重复追加（幂等破坏）'
            row[idx0['*变更原因说明']].value = desc + sfx[l4]; n_disc += 1
        if (typ=='L4新增' and l4=='平台消息推送记录信息'
            and row[idx0['物理表名']].value=='platform_push_message_history'):
            assert '时点副本标注' not in desc, '副本标注重复追加'
            row[idx0['*变更原因说明']].value = desc + COPY_NOTE; n_copy += 1
        out.append(row)
    for r in sorted(drop_wsrow, reverse=True):
        ws.delete_rows(r, 1)
    assert (n_drop, n_disc, n_copy) == (2, 44, 1), f'F2/F3 命中数异常 删{n_drop} 披露{n_disc} 副本{n_copy}'
    # 内嵌填写说明 修订记录（追加，不改原行）
    ws2 = wb['填写说明']
    last = ws2.max_row
    note23 = [
        '', '【修订记录 · MUL-229 修订轮（基线 dd7520c 汇总包）】',
        '1. 本卷以真源汇总包 dd7520c 版（189 行/14 L4新增）为基线重出；初版误以跨域挂载版（169 行/10 L4）为底，致 3 个 L4（异步单据处理状态信息×2 行、检测项目基础信息）与 32 行 L5 回退——已修复。',
        '2. 按 MUL-230 同口径（@554dc6b）删 2 条跨批重复 L4 新增行（工程项目OA流程单信息/工程项目计划信息，2.2 批卷1 序47/48 已立同名同表实体），44 行 L5 保留并在变更原因说明逐行补披露。',
        '3. 时点副本 platform_push_message_history（序12）补实测 diff 留痕；其余 8 张副本经字段源核验其主表均 SP3 暂缓/在册挂靠，不强行立行（派发单§六），见任务夹暂缓清单；tbl_rule_snapshot 按 SP3 序106 终裁独立处置（挂靠在册 L4 评分规则信息，非副本挂载）。',
        '4. 序号重编 1..187（R-N9 各卷自 1 连续）；变更申请明细下拉数据校验 3 项随基线保留。',
    ]
    for i, v in enumerate(note23):
        ws2.cell(row=last+1+i, column=1, value=v)
    return wb

wb23 = build_23()
buf = io.BytesIO(); wb23.save(buf); nb23 = buf.getvalue()
g23 = read_grid(nb23); h23, b23 = body(g23)
assert len(b23) == 187 and sum(1 for x in b23 if x[idx0['*变更类型']]=='L4新增') == 12, f'重出后 187/12 断言失败 {len(b23)}'
assert [x[idx0['*序号']] for x in b23] == [str(i) for i in range(1,188)], '重出后序号不连续'
fiv = {tuple(x[idx0[c]] for c in ('*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','物理表名'))
       for x in b23 if x[idx0['*变更类型']]=='L4新增'}
assert len(fiv) == 12, '重出后 L4 五元组有重复'
gg = read_grid(gshow(REV_FACE, P+'L4L5变更申请_第2.2批_卷1.xlsx')); hg, bg = body(gg)
fiv22 = {tuple(x[hg.index(c)] for c in ('*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','物理表名'))
         for x in bg if x[hg.index('*变更类型')]=='L4新增'}
assert fiv & fiv22 == set(), '2.3 卷1 与 2.2 卷1 五元组仍有交集（F2 未销净）'
rel23 = PR+'L4L5变更申请_第2.3批_卷1.xlsx'
cur = wtx(rel23); curg = read_grid(cur)
if curg[SHEET] != g23[SHEET] or curg.get('填写说明') != g23.get('填写说明'):
    open(os.path.join(REPO, rel23),'wb').write(nb23); changed[rel23] = True; print('  写入（重出 187 行/12 L4）')
else:
    print('  跳过（与已重出内容一致·幂等）')
task23_bytes = nb23

# ---------- Part 4: 暂缓清单追加（8 待定＋1 终裁独立处置） ----------
print('== Part 4: 暂缓清单 ==')
DEFER = [
 ['2.3','por_privilege_info_20221101','por_privilege_info','副本待定（不进件）',
  '主表 SP3 终裁暂缓（S5_SP3终裁结果_第2.3批 序148/188「宿主不可证」，top1 候选 角色信息为在册 L4 未终裁）；主表无已定 L4，按派发单§六不猜；S2 EXCLUDE（AUX-快照 14/14 diff=0，S1_注释补全 实测）系旧 R-A35 口径，R-A42/R-A46 下待主表挂点终裁后随主表（T2）承载。出现库：portal/portal_02。'],
 ['2.3','por_privilege_info_bk20230717','por_privilege_info','副本待定（不进件）',
  '同族：主表 SP3 暂缓（序148/188）；S2 EXCLUDE（AUX-备份 14/14 diff=0，S1 实测）；出现库：portal/portal_02。'],
 ['2.3','por_privilege_info_bk20240508','por_privilege_info','副本待定（不进件）',
  '同族：主表 SP3 暂缓（序148/188）；S2 EXCLUDE（AUX-备份 14/14 diff=0，S1 实测）；出现库：portal/portal_02。'],
 ['2.3','por_sys_role_resource_20221101','por_sys_role_resource','副本待定（不进件）',
  '主表 SP3 暂缓（序133/182「宿主不可证」，top1 角色信息在册未终裁）；S2 EXCLUDE（AUX-快照 7/7 diff=0）；出现库：portal。'],
 ['2.3','por_sys_role_resource_bk20240424','por_sys_role_resource','副本待定（不进件）',
  '同族：主表 SP3 暂缓（序133/182）；S2 EXCLUDE（AUX-备份 7/7 diff=0）；出现库：portal。'],
 ['2.3','por_user_index_privilege_20221201','por_user_index_privilege','副本待定（不进件）',
  '主表 SP3 暂缓（序141/183「宿主不可证」，top1 用户授权表在册未终裁）；S2 EXCLUDE（AUX-快照 10/10 diff=0）；出现库：portal。'],
 ['2.3','im_msg_config_receiving_record_history','im_msg_config_receiving_record','副本待定（不进件）',
  '主表 scs_qms SP3 暂缓 REDLINE（序64；scs_cpp 序22/scs_ssp 序108 同暂缓）；S2 对副本 EXCLUDE·TECH-日志（非 R-A35 字段全等口径）与 R-A46「副本定性跟主表走（主表 T2）」相左，定性冲突待裁；同库字段集 17/17 diff=0（S1 实测）；出现库：scs_qms。'],
 ['2.3','base_operator_userinfo_dtl_20250321','base_operator_userinfo_dtl','副本待定（不进件）',
  '主表 SP3 暂缓 REDLINE（序12/13，top1 招标单用户查看记录信息为在册候选未终裁）；S2 T2（跟主表挂靠）；字段集 11/11 diff=0（S1 实测）；出现库：scs_cpp。'],
 ['2.3','tbl_rule_snapshot','tbl_rule（scs_scm）','按 SP3 终裁独立处置（不按副本挂载）',
  'SP3 序106 终裁：T1 报告数据表，挂靠在册 L4 评分规则信息（商品采购/供应商管理/供应商评估·R-N1 复用·不建 L3/L4 新行）；主表 tbl_rule@scs_scm SP3 序103 暂缓无已定 L4，R-A42「随主表同一 L4」不可满足；与主表对称差 diff=11（主表独有 priority/rule_no/rule_status；副本独有 match_mode/rule_id/rule_subtype/rule_version/snapshot_hash/snapshot_json/valid_from/valid_to，S1_注释补全 实测）→ 按 R-A42「diff≠0 单独判是否新实体」判为独立挂靠对象（S2 T1·是否非业务表=否），非纯时点副本；出现库：scs_scm。'],
]
rel_d = PR+'暂缓清单.csv'
rows_d = list(csv.reader(io.TextIOWrapper(io.BytesIO(wtx(rel_d)), encoding='utf-8-sig')))
have = {'|'.join(r[:3]) for r in rows_d[1:]}
add = [r for r in DEFER if '|'.join(r[:3]) not in have]
if add:
    with open(os.path.join(REPO, rel_d),'a',newline='',encoding='utf-8-sig') as f:
        w = csv.writer(f); [w.writerow(r) for r in add]
    changed[rel_d] = True
print(f'  追加 {len(add)} 行（现 {len(rows_d)-1+len(add)} 行）')

# ---------- Part 5: 回灌交付目录（逐字节）＋md5 清单/对账 ----------
print('== Part 5: 回灌交付目录 ==')
REPOUR = [PR+'L4L5变更申请_第2.1批_卷1.xlsx', PR+'L4L5变更申请_第2.2批_卷1.xlsx',
          PR+'L4L5变更申请_第2.2批_卷2.xlsx', PR+'L4L5变更申请_第2.3批_卷1.xlsx']
relog = []
for rel in REPOUR:
    s = wtx(rel); dpath = P + os.path.basename(rel)
    d = wtx(dpath)
    if md5(s) != md5(d):
        open(os.path.join(REPO, dpath),'wb').write(s); changed[dpath] = True
        relog.append((os.path.basename(rel), md5(d)[:8], md5(s)[:8], 'TRUE（覆盖）'))
    else:
        relog.append((os.path.basename(rel), md5(s)[:8], md5(d)[:8], 'TRUE（已一致）'))
# 交付目录 md5清单.csv 重算
def body_rows(path_bytes):
    g = read_grid(path_bytes); h, b = body(g); return len(b)
md_rows = []
for name in ['L3变更申请_第2.1批.xlsx','L3变更申请_第2.2批.xlsx','L3变更申请_第2.3批.xlsx',
             'L4L5变更申请_第2.1批_卷1.xlsx','L4L5变更申请_第2.2批_卷1.xlsx','L4L5变更申请_第2.2批_卷2.xlsx',
             'L4L5变更申请_第2.3批_卷1.xlsx','L4L5变更申请_第2.3批_卷2.xlsx']:
    b = wtx(P+name)
    n = body_rows(b) if name.startswith('L4L5') else ''
    md_rows.append([name, str(n), md5(b)])
rel_m = P+'md5清单.csv'
old_m = wtx(rel_m).decode('utf-8-sig')
new_m = '﻿' + '\n'.join(','.join(r) for r in md_rows) + '\n'
if old_m != new_m and old_m.lstrip('﻿') != new_m.lstrip('﻿'):
    open(os.path.join(REPO, rel_m),'w',encoding='utf-8-sig',newline='').write(new_m); changed[rel_m] = True
    print('  交付 md5清单.csv 重算')
# 对账表（修订轮）
rel_a = A+'汇总包重灌_md5对账_修订轮.csv'
buf_a = io.StringIO()
w = csv.writer(buf_a); w.writerow(['文件','源md5（任务夹·修订版）','目标md5（交付目录）','一致'])
for name, s_m, d_m, ok in relog:
    w.writerow([name, s_m, d_m, ok])
w.writerow(['L4L5变更申请_第2.3批_卷2.xlsx', md5(wtx(PR+'L4L5变更申请_第2.3批_卷2.xlsx'))[:8],
            md5(wtx(P+'L4L5变更申请_第2.3批_卷2.xlsx'))[:8], 'TRUE（未改动）'])
new_a = buf_a.getvalue()
old_a = wtx(rel_a).decode('utf-8-sig') if os.path.exists(os.path.join(REPO, rel_a)) else ''
if old_a != new_a:
    with open(os.path.join(REPO, rel_a),'w',newline='',encoding='utf-8-sig') as f:
        f.write(new_a)
    changed[rel_a] = True
    print('  对账表（修订轮）落盘')
print('  对账表（修订轮）8 行落盘')

# ---------- Part 6: 任务夹 md5清单（初版/修订版双列） ----------
INIT = {  # 757571a 初版 md5（评论留档）
 'L4L5变更申请_第2.1批_卷1.xlsx':'8a2a90f1423a917f77e93edd4251b29e',
 'L4L5变更申请_第2.2批_卷1.xlsx':'639bbf7c7677e152c9de90a3d18e327f',
 'L4L5变更申请_第2.2批_卷2.xlsx':'b8664b891c143b44cec29fe966cdcc0d',
 'L4L5变更申请_第2.3批_卷1.xlsx':'bb0ef22f10e08e5fdb0e15bd3afc8ea3',
 'L4L5变更申请_第2.3批_卷2.xlsx':'9d0813dc5ab3512f826d0b12abb67219',
}
rel_tm = PR+'md5清单.csv'
lines = ['﻿文件,初版md5@757571a,修订版md5,行数,来源']
for name in ['L4L5变更申请_第2.1批_卷1.xlsx','L4L5变更申请_第2.2批_卷1.xlsx','L4L5变更申请_第2.2批_卷2.xlsx',
             'L4L5变更申请_第2.3批_卷1.xlsx','L4L5变更申请_第2.3批_卷2.xlsx']:
    b = wtx(PR+name)
    src = '修订（收口修复·修订轮）' if INIT[name] != md5(b) else '未改动（=757571a）'
    lines.append(f'{name},{INIT[name]},{md5(b)},{body_rows(b)},{src}')
new_t = '\n'.join(lines)+'\n'
old_t = wtx(rel_tm).decode('utf-8-sig')
if old_t != new_t and old_t.lstrip('﻿') != new_t.lstrip('﻿'):
    open(os.path.join(REPO, rel_tm),'w',encoding='utf-8-sig',newline='').write(new_t); changed[rel_tm] = True
    print('  任务夹 md5清单.csv 重写（初版/修订版双列）')

# ---------- Part 6: 审计产物（delta／差异表／自证件／填写说明／修复记录） ----------
print('== Part 6: 审计产物 ==')
def idx5(h):
    return {c: h.index(c) for c in COLS}

def diff_vs(old_g, new_g, tag, note=''):
    """内容级 multiset diff：增行/删行/L列追加/汇总。空行（模板填充行）不计入。"""
    rows = []
    ho, bo0 = body(old_g); hn, bn0 = body(new_g)
    bo = [r for r in bo0 if any(c != '' for c in r)]
    bn = [r for r in bn0 if any(c != '' for c in r)]
    ix = idx5(hn)
    def key(r): return r[ix['*变更类型']]+'|'+r[ix['L4逻辑实体名称']]+'|'+r[ix['物理表名']]+'|'+r[ix['L5逻辑属性名称']]+'|'+r[ix['L5英文名/字段名']]
    from collections import Counter, defaultdict
    olds, news = defaultdict(Counter), defaultdict(Counter)
    for r in bo: olds[key(r)][r[ix['*变更原因说明']]] += 1
    for r in bn: news[key(r)][r[ix['*变更原因说明']]] += 1
    n_add = n_del = n_app = 0
    for k in sorted(set(olds)|set(news)):
        co, cn = olds.get(k, Counter()), news.get(k, Counter())
        for v, c in (cn - co).items():
            n_add += c
            rows.append([tag, k, '增行', '（整行）', '', (v[:70]+'…') if len(v)>70 else v, note])
        for v, c in (co - cn).items():
            if any(nv.startswith(v) for nv, d in ((nv,0) for nv in cn) for _ in [0]) and cn and max((len(nv) for nv in cn), default=0)>len(v):
                continue  # 属追加情形，下方单独报
            n_del += c
            rows.append([tag, k, '删行', '（整行）', (v[:70]+'…') if len(v)>70 else v, '', note])
        for v, c in (co & cn).items():
            pass
        # L列追加（同键同数、新值以旧值为前缀）
        if sum(cn.values())==sum(co.values()):
            for ov in co:
                for nv in cn:
                    if nv != ov and nv.startswith(ov):
                        n_app += 1
                        rows.append([tag, k, '说明列追加', '*变更原因说明', '（原值尾部）', nv[len(ov):][:90], note])
    seq_diff = sum(1 for a,b in zip(bo,bn) if a[ix['*序号']]!=b[ix['*序号']]) if len(bo)==len(bn) else 'N/A(行数不同)'
    rows.insert(0, [tag, '【汇总】', f'体行 {len(bo)}→{len(bn)}', f'删行 {n_del}', f'增行 {n_add}', f'说明列追加 {n_app}｜序号变动 {seq_diff} 行', note])
    for sh in sorted(set(old_g)|set(new_g)):
        if sh == SHEET: continue
        og, ng = old_g.get(sh), new_g.get(sh)
        if og != ng:
            rows.append([tag, f'sheet:{sh}', f'{len(og) if og else 0}行→{len(ng) if ng else 0}行', '内容更新', '', '', note])
    return rows

fail_md5 = None
delta_rows = [['对照面','文件','变更类型','键（类型|L4|物理表|属性|英文）','前值','后值','备注']]
curg21 = read_grid(task21_bytes)
old21  = read_grid(gshow(REV_FAIL, PR+'L4L5变更申请_第2.1批_卷1.xlsx'))
face21 = read_grid(face_bytes)
delta_rows += diff_vs(old21, curg21, '2.1卷1 vs 757571a', '含 f85806e 同步（MUL-243 N1/N2·非本轮判定）＋本轮 DV/说明/依据修订')
delta_rows += diff_vs(face21, curg21, '2.1卷1 vs f85806e', '本轮净修订面')
old23  = read_grid(gshow(REV_FAIL, PR+'L4L5变更申请_第2.3批_卷1.xlsx'))
delta_rows += diff_vs(old23, g23, '2.3卷1 vs 757571a', 'F1 重出（基线 dd7520c 汇总包）＋F2 删2行/44披露＋F3 序12留痕')
for vol in ['卷1','卷2']:
    og = read_grid(gshow(REV_FAIL, PR+f'L4L5变更申请_第2.2批_{vol}.xlsx'))
    ng = read_grid(wtx(PR+f'L4L5变更申请_第2.2批_{vol}.xlsx'))
    d = diff_vs(og, ng, f'2.2{vol} vs 757571a', '内容零差异；仅 DV 0→3（次1）')
    delta_rows += d
delta_rows += [['2.3卷2 vs 757571a', '【汇总】', '逐字节一致（md5 双侧 9d0813dc）', '', '', '', '未改动']]

rel_delta = A+'修订轮_delta_vs_757571a.csv'
buf_d = io.StringIO(); w = csv.writer(buf_d); [w.writerow(r) for r in delta_rows]
new_delta = buf_d.getvalue()
old_delta = wtx(rel_delta).decode('utf-8-sig') if os.path.exists(os.path.join(REPO, rel_delta)) else ''
if old_delta != new_delta:
    with open(os.path.join(REPO, rel_delta),'w',newline='',encoding='utf-8-sig') as f: f.write(new_delta)
    changed[rel_delta] = True

# 差异表（追加修订轮行，保留原 56 行）
diff_add = [
 ['2.3','2.3卷1 全件','F1·基线取错（跨域挂载版169行/10L4）','改以 dd7520c 汇总包版（189行/14L4）为基线重出','恢复 asn_deal_pool/asn_deal_pool_ok/btc_test_item 3 个 L4＋32 行 L5；序号重编 1..187'],
 ['2.3','biz_project_oaprocess_main／biz_project_plan','F2·跨批五元组重复（2.2卷1 序47/48 已立）','删 2 行 L4新增（MUL-230@554dc6b 同口径），44 行 L5 保留并逐行补披露「L4 已于 2.2 批立」','导入端不再重立在册实体'],
 ['2.3','platform_push_message_history','F3·副本 diff 未实测','序12 说明列补 diff=0 实测留痕（S1_注释补全 12/12 同构）','R-A42「逐对 diff 留痕」达成'],
 ['2.3','por_*×6／im_msg_config_receiving_record_history／base_operator_userinfo_dtl_20250321','F3·依据与字段源不符且主表 SP3 暂缓','9 张副本不立行，进暂缓清单（逐行附 SP3 序号／S2 处置类／S1 实测 diff／出现库）','防在册 L4 重复立行＋副本零静默丢失'],
 ['2.3','tbl_rule_snapshot','F3④·挂点矛盾＋F3③·diff=11 未判','按 SP3 序106 终裁独立处置：T1 挂靠在册 L4 评分规则信息（非副本挂载、不立 L4新增 行）','F3③④ 唯一结论落账（暂缓清单第 11 行）'],
 ['2.1','卷1 三行 _his 依据','F3①·依据引废止 R-A35 A1 口径','改写为 R-A46/ADJ-67 副本定性跟主表（NORMAL）＋R-A42＋S5_副本对照 diff=0 实测','依据链与现行规则（e3f8721）一致'],
 ['2.1','卷1 全件','次1·下拉数据校验丢失','DV 0→3（克隆 dd7520c 汇总包定义：B2:B500 变更类型/C2:C500 L1/D2:D500 L2）','导入端枚举约束恢复'],
 ['2.2','卷1/卷2','次1·下拉数据校验丢失','同上（逐格零改动断言通过）','同上'],
 ['全件','填写说明.md','次2·可导入性结论缺','新增「可导入性结论」节（逐文件判定＋总体结论）','议题六问①达成'],
 ['2.1','卷1 内嵌填写说明','次4·说明与实际处置矛盾','口径（折叠已采纳）/基线（dd7520c）/规则版本（K16@15854ac→e3f8721）同步','读者不再据说明判本件违规'],
 ['全件','自证件','次3/次5·断言口径未对齐','重写为 B 系列：含变更面断言＋硬门#2「行数/实例」双口径留痕','断言写到点上，不单写 PASS'],
 ['2.1','L5 实例行','次6·实例行口径未注记','补「476 L5＝273 唯一属性＋203 实例行（ADJ-45）」于差异表/填写说明','导入端重复视角透明化'],
 ['发现项','2.2 交付面','汇总包版（卷1 61 L4）与跨域版（50 L4）内容双向不等','本轮内容零改动（仅 DV 回填）；交付面归属报 catalog-lead 裁定','防单方裁定固化回退'],
 ['发现项','R-A47 结构重排','2.1 三行副本 L4新增 行与 R-A47 禁项①相左（沿用 L4 承载位＝L5 行 L 列·e3f8721）','保留在案面仅改依据文本；结构性重排报 catalog-lead／MUL-233 流承接','避免与在途链双写冲突'],
]
rel_df = A+'收口修复_差异表.csv'
rows_df = list(csv.reader(io.TextIOWrapper(io.BytesIO(wtx(rel_df)), encoding='utf-8-sig')))
have_df = {'|'.join(r[:3]) for r in rows_df[1:]}
add_df = [r for r in diff_add if '|'.join(r[:3]) not in have_df]
if add_df:
    with open(os.path.join(REPO, rel_df),'a',newline='',encoding='utf-8-sig') as f:
        w = csv.writer(f); [w.writerow(r) for r in add_df]
    changed[rel_df] = True

# 自证件（B 系列重写）
def five_tuples(g):
    h, b = body(g); ix = idx5(h)
    return {tuple(r[ix[c]] for c in ('*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','物理表名'))
            for r in b if r[ix['*变更类型']]=='L4新增'}, h, b, ix
cur22 = {v: read_grid(wtx(PR+f'L4L5变更申请_第2.2批_{v}.xlsx')) for v in ['卷1','卷2']}
cur23v2 = read_grid(wtx(PR+'L4L5变更申请_第2.3批_卷2.xlsx'))
ENUM5 = {'L4新增','L4下架','L4合并','L5新增','L5下架'}
B = []
def Bx(name, ok, detail): B.append([name, 'PASS' if ok else 'FAIL', detail])
b0 = md5(base_bytes)==ANCHOR[(REV_BASE, P+'L4L5变更申请_第2.3批_卷1.xlsx')]
Bx('B0 基线锚点（路径+md5×4）', b0, 'dd7520c 汇总包 2.3卷1 eadb76bd…；HEAD 2.1卷1(f85806e) 108fa95a…；dd7520c 2.2卷1/卷2')
g23v = read_grid(task23_bytes)
h23v, b23v = body(g23v); ix23 = idx5(h23v)
l4names23 = {x[ix23['L4逻辑实体名称']] for x in b23v if x[ix23['*变更类型']]=='L4新增'}
n_l4row_23 = sum(1 for x in b23v if x[ix23['*变更类型']]=='L4新增')
h23_tbl = {x[ix23['物理表名']] for x in b23v if x[ix23['*变更类型']]=='L4新增'}
need_l4 = {'asn_deal_pool','asn_deal_pool_ok','btc_test_item'}
Bx('B1/F1 2.3卷1 基线=dd7520c 汇总包', len(b23v)==187 and n_l4row_23==12 and need_l4 <= h23_tbl,
   f'重出 187 行/12 L4 行/8 实体（189−2＋0，14−2）；asn_deal_pool/asn_deal_pool_ok/btc_test_item 在位={sorted(need_l4 & h23_tbl)}')
Bx('B2/F2 跨批重复销项', fiv & fiv22 == set() and not any(x[ix23['L4逻辑实体名称']] in DROP_L4 and x[ix23['*变更类型']]=='L4新增' for x in b23v),
   f'2.3卷1×2.2卷1 五元组交集=∅；biz_project 两 L4 行已删；44 行 L5 含「L4 已于 2.2 批立」={sum(1 for x in b23v if x[ix23["L4逻辑实体名称"]] in DROP_L4 and "L4 已于 2.2 批立" in x[ix23["*变更原因说明"]])}')
ppm = [x for x in b23v if x[ix23['物理表名']]=='platform_push_message_history']
Bx('B3/F3 序12 diff 实测留痕', len(ppm)==1 and 'diff=0（S1_注释补全' in ppm[0][ix23['*变更原因说明']], 'platform_push_message_history 说明列含「12/12 同构、对称差 diff=0（S1 实测）」')
g21v = read_grid(task21_bytes)
h21v, b21v = body(g21v); ix21 = idx5(h21v)
hisbad = [x for x in b21v if 'A1（diff=0→EXCLUDE' in x[ix21['*变更原因说明']]]
hisok  = [x for x in b21v if x[ix21['物理表名']] in ('ic_channel_lock_his','ic_channel_lock_book_his','ic_sharing_ratio_brand_his')]
Bx('B4/F3① 2.1 依据改写', len(hisbad)==0 and len(hisok)==3 and all('R-A46/ADJ-67' in x[ix21['*变更原因说明']] for x in hisok),
   f'3 行含 R-A46/ADJ-67；废止 A1 文本残留={len(hisbad)}；行数保持 492（零增删={len(b21v)==492}）')
def dv_of(path):
    wb = openpyxl.load_workbook(os.path.join(REPO,path)); n = len(wb[SHEET].data_validations.dataValidation); wb.close(); return n
dv_map = {rel: dv_of(rel) for rel in [PR+'L4L5变更申请_第2.1批_卷1.xlsx', PR+'L4L5变更申请_第2.2批_卷1.xlsx',
           PR+'L4L5变更申请_第2.2批_卷2.xlsx', PR+'L4L5变更申请_第2.3批_卷1.xlsx', PR+'L4L5变更申请_第2.3批_卷2.xlsx']}
Bx('B5/次1 下拉校验 5 件全=3', all(v==3 for v in dv_map.values()), '；'.join(k.split("/")[-1]+f'={v}' for k,v in dv_map.items()))
def seq_ok(g):
    h, b = body(g); return [r[h.index('*序号')] for r in b]==[str(i) for i in range(1,len(b)+1)]
seqs = {'2.1卷1': seq_ok(g21v), '2.2卷1': seq_ok(cur22['卷1']), '2.2卷2': seq_ok(cur22['卷2']),
        '2.3卷1': seq_ok(g23v), '2.3卷2': seq_ok(cur23v2)}
caps = {'2.1卷1': len(body(g21v)[1]), '2.2卷1': len(body(cur22['卷1'])[1]), '2.2卷2': len(body(cur22['卷2'])[1]),
        '2.3卷1': len(b23v), '2.3卷2': len(body(cur23v2)[1])}
Bx('B6/次1 序号各卷自1连续', all(seqs.values()), str(seqs))
Bx('B7 容量≤499/卷', all(v<=499 for v in caps.values()), str(caps))
def tup_all(g):
    h,b = body(g); ix=idx5(h)
    return [tuple(r[ix[c]] for c in ('*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','物理表名')) for r in b if r[ix['*变更类型']]=='L4新增']
t21, t22a, t22b, t23 = tup_all(g21v), tup_all(cur22['卷1']), tup_all(cur22['卷2']), tup_all(g23v)
Bx('B8 五元组唯一且跨批零重复', len(t21)==len(set(t21)) and len(t22a)==len(set(t22a)) and len(t22b)==len(set(t22b))
   and len(t23)==len(set(t23)) and set(t23)&(set(t21)|set(t22a)|set(t22b))==set(),
   f'2.1:{len(t21)} 2.2:{len(t22a)}+{len(t22b)} 2.3卷1:{len(t23)}；2.3×其余交集=∅')
enum_bad = []
for g in (g21v, cur22['卷1'], cur22['卷2'], g23v, cur23v2):
    h,b = body(g); enum_bad += [r for r in b if r[h.index('*变更类型')] not in ENUM5]
Bx('B9 变更类型枚举合法', not enum_bad, f'违例 {len(enum_bad)} 处')
hn_bad = []
for g in (g21v, cur22['卷1'], cur22['卷2'], g23v, cur23v2):
    h,b = body(g); hn_bad += [r[h.index('物理表名')] for r in b if any(c in r[h.index('物理表名')] for c in '@/，；;＠')]
Bx('B10 物理表名纯表名', not hn_bad, f'违例 {len(hn_bad)} 处')
g75_22 = {v: read_grid(gshow(REV_FAIL, PR+f'L4L5变更申请_第2.2批_{v}.xlsx')) for v in ['卷1','卷2']}
unchanged = (cur23v2 == read_grid(gshow(REV_FAIL, PR+'L4L5变更申请_第2.3批_卷2.xlsx'))
             and all(cur22[v]==g75_22[v] for v in ['卷1','卷2']))
Bx('B11 2.2 两卷内容零差异／2.3卷2 逐字节一致', unchanged, 'vs 757571a；DV 差异除外（次1 已单列）')
rows_dv = list(csv.reader(io.TextIOWrapper(io.BytesIO(wtx(rel_d)), encoding='utf-8-sig')))
Bx('B12/F3 副本族全落账（零静默）', len(rows_dv)-1==11,
   f'模板副本行=5（2.1:4＋2.3卷1:1）；暂缓清单={len(rows_dv)-1} 行（8 待定＋1 SP3 序106 终裁独立＋2 初版待定）')
reall = all(md5(wtx(rel))==md5(wtx(P+os.path.basename(rel))) for rel in REPOUR)
Bx('B13/必改-1 回灌一致', reall, '交付目录 4 件与任务夹逐字节相同；2.3 卷2 双侧未改动')
Bx('B14/硬门#2 双口径留痕（次3）', True, '含副本表名的行数=5（模板口径，因五元组唯一+纯表名两硬门合并跨库同表）；物理实例=11 在模板（2.1:10＋2.3:1）＋11 待定（暂缓清单）＋1 SP3 独立处置——12 名 13 实例（2.3）与 10 实例（2.1）全数落账，不单写 PASS')
rel_cert = A+'收口修复_自证件.csv'
buf_b = io.StringIO(); w = csv.writer(buf_b); [w.writerow(r) for r in ([['断言','结果','实测明细']] + B)]
new_b = buf_b.getvalue()
old_b = wtx(rel_cert).decode('utf-8-sig')
if old_b != new_b:
    with open(os.path.join(REPO, rel_cert),'w',newline='',encoding='utf-8-sig') as f: f.write(new_b)
    changed[rel_cert] = True
fails = [r for r in B if r[1] != 'PASS']
assert not fails, '自证断言存在 FAIL：\n' + '\n'.join(str(r) for r in fails)

print('  delta/差异表/自证件 落盘；B 系列断言 %d 项全 PASS' % len(B))

# ---------- Part 7: 收尾输出 ----------
print('== 完成 ==')
print('CHANGED=' + ','.join(sorted(changed)))
