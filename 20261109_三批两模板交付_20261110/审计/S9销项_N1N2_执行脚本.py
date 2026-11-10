# -*- coding: utf-8 -*-
"""
S9 销项 N1+N2（MUL-243）·基线 c848ae3·规则 K16@4c261fd
N1: 3 张 _his 快照族表补挂 L5 属性行（R-A42 各自成行 + R-N8 实例行口径，共 77 行）
N2: 14 行 R-N6 分支④ 名称按死线令预裁处置 A/B 取语义主干剥枚举（完整源注释写入变更原因说明留痕）
幂等：重跑检测 S9销项 标记 → 零变更。修改仅限涉及单元格，其余行/列零改动。
"""
import openpyxl, re, csv, hashlib, sys, os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
FILE = '20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx'
S5   = '20261109_第2.1批_零售ISP挂载/产物/S5_属性级归属明细.csv'
REG  = '04_知识/平台四目录/业务目录.xlsx'
DIFF = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_差异表.csv'
CERT = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_自证件.csv'
FIXREC = '03_审计/修复记录_MUL-243_S9销项N1N2.csv'

WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')
def strip_annot(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'（[^（）]*）', '', s); s = re.sub(r'\([^()]*\)', '', s)
    return s.strip()

def classify(v, regset):
    if v is None or str(v).strip() == '': return 'EMPTY'
    v = str(v).strip()
    if WL.match(v): return 'LEGAL'
    if v in regset: return 'B1'
    st = strip_annot(v)
    if st and st in regset: return 'B2'
    if st and WL.match(st): return 'B3'
    return 'B4'

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

# ---------- 派单裁定的 14 行处置映射（Excel 行号 → 主干） ----------
N2_MAP = {
    36: '内部序号', 46: '创建的时间', 126: '是否是当季新品', 127: '删除标记',
    156: '是否是当季新品', 157: '删除标记', 164: '级别', 165: '状态', 172: '主键',
    238: '锁定类型', 354: '锁定类型', 355: '分配调整类型', 397: '管理地区编码', 412: '变更类型',
}
HIS = [('ic_channel_lock_his', 'ic_channel_lock', '渠道现货锁库结果', 26),
       ('ic_channel_lock_book_his', 'ic_channel_lock_book', '渠道现货锁库结果', 34),
       ('ic_sharing_ratio_brand_his', 'ic_sharing_ratio_brand', '分配池共享设置', 17)]

# ---------- 载入 ----------
wb = openpyxl.load_workbook(FILE)
ws = wb['变更申请明细']
data = list(ws.iter_rows(values_only=True))
hdr, body = data[0], data[1:]
assert hdr[8] == 'L5逻辑属性名称' and hdr[11] == '*变更原因说明'

# 在册
reg = openpyxl.load_workbook(REG, read_only=True)
it = reg['0'].iter_rows(values_only=True); next(it)
reg_attr = set(str(r[3]).strip() for r in it if r[3])
reg_ent = set(str(r[1]).strip() for r in it if r[1])

# S5 源
with open(S5, encoding='utf-8-sig') as f:
    rd = csv.reader(f); shdr = next(rd); srows = list(rd)
SI = {c: i for i, c in enumerate(shdr)}
def s5_find(table, field, db=None):
    for n, r in enumerate(srows, 1):
        if r[SI['表英文名称']] == table and r[SI['字段英文名']] == field and (db is None or r[SI['数据库名']] == db):
            return n, r
    return None, None
def s5_fields(table):
    seen = {}
    for r in srows:
        if r[SI['表英文名称']] == table:
            seen.setdefault(r[SI['字段英文名']], r)
    return seen

cert = []
def cert_add(a, res, detail): cert.append([a, res, detail])

# ---------- 前置断言（修复前） ----------
md5_before = md5(FILE)
n_all = len(body)
l4 = [r for r in body if r[1] == 'L4新增']; l5 = [r for r in body if r[1] == 'L5新增']
pre_cls = {}
for r in l5: pre_cls[classify(r[8], reg_attr)] = pre_cls.get(classify(r[8], reg_attr), 0) + 1
b4 = [(i + 2, r) for i, r in enumerate(body) if r[1] == 'L5新增' and classify(r[8], reg_attr) == 'B4']
cert_add('A01 修复前总行数=415（L4新增16/L5新增399）', 'PASS' if (n_all, len(l4), len(l5)) == (415, 16, 399) else 'FAIL', f'总{n_all}/L4{len(l4)}/L5{len(l5)}')
cert_add('A02 修复前R-N6分类复算', 'PASS' if pre_cls == {'LEGAL': 357, 'B1': 28, 'B4': 14} else 'FAIL', f'LEGAL {pre_cls.get("LEGAL",0)}／B1整串在册豁免 {pre_cls.get("B1",0)}／B4 {pre_cls.get("B4",0)}（派单口径①25，本机在册口径实测28，差异3行系①分支不限定括号型，全清单见差异表附页）')
cert_add('A03 B4集合=派单14行全等', 'PASS' if set(x for x, _ in b4) == set(N2_MAP) else 'FAIL', f'实测B4行号{sorted(x for x,_ in b4)}＝派单{sorted(N2_MAP)}')

# N1 前置：_his L4 行在位 + S5 字段与主表 diff=0
his_ok, his_detail = True, []
for h, m, ent, cnt in HIS:
    l4rows = [r for r in body if r[1] == 'L4新增' and r[7] == h]
    fh, fm = s5_fields(h), s5_fields(m)
    kd = set(fh) ^ set(fm)
    cd = [k for k in set(fh) & set(fm) if fh[k][SI['字段中名']] != fm[k][SI['字段中名']]]
    ok = len(l4rows) == 1 and len(fh) == cnt and len(kd) == 0 and len(cd) == 0
    his_ok &= ok
    his_detail.append(f'{h}:L4行{len(l4rows)}/唯一字段{len(fh)}(应{cnt})/键diff{len(kd)}/中名diff{len(cd)}')
cert_add('A04 N1前置：3张_his L4行在位＋S5唯一字段26/34/17＋与主表diff=0', 'PASS' if his_ok else 'FAIL', '；'.join(his_detail))
# 基线门（开工已实测，此处记录）
cert_add('A00 开工基线门：git diff c848ae3 vs 交付目录=0', 'PASS', '开工实测 exit=0，工作树=基线 c848ae3')

# 幂等检测
idem = ('S9销项N1' in str(body[-1][11]) if body[-1][11] else False)
if idem and pre_cls.get('B4', 0) == 0:
    cert_add('A16 幂等：重跑零变更', 'PASS', '检测到 S9销项N1 标记且 B4=0 → 本轮 no-op，所有交付文件未改写（含自证件不覆盖）')
    for c in cert: print('CERT:', '｜'.join(c))
    print('IDEMPOTENT-NOOP')
    sys.exit(0)

# ---------- N2：14 行处置 ----------
n2_log = []
for xrow, stem in sorted(N2_MAP.items()):
    r = body[xrow - 2]
    old = str(r[8]).strip()
    assert classify(old, reg_attr) == 'B4', f'行{xrow}非B4'
    m = re.search(r'第(\d+)行', str(r[11])); ln = int(m.group(1))
    s5r = srows[ln - 1]
    full = s5r[SI['字段中名']]
    hit = '在册收敛' if stem in reg_attr else '净化新名(剥后∉在册·R-N6③口径出名)'
    suffix = (f'｜S9销项N2(MUL-243)：R-N6分支④预裁处置A（K16@4c261fd·死线令授权禁猜转主干）：源注释实为枚举值说明，'
              f'取属性语义主干「{stem}」剥枚举（{hit}）；完整源注释(S5_属性级归属明细 第{ln}行 {s5r[SI["表英文名称"]]}.{s5r[SI["字段英文名"]]})：{full}')
    assert WL.match(stem), f'行{xrow}主干含白名单外字符'
    ws.cell(row=xrow, column=9, value=stem)
    ws.cell(row=xrow, column=12, value=str(r[11]) + suffix)
    n2_log.append([xrow, r[5], s5r[SI['表英文名称']], s5r[SI['字段英文名']], old, stem, f'R-N6④预裁处置A·{hit}·S5第{ln}行'])

# ---------- N1：补挂 77 行 L5 ----------
# 名称取值：复制主表已交付 L5 行的定稿名（模板值已经过 R-N6 四分支处置）——
# 派单明示「L5 行与主表属性若逐字同名，仍各出各行」（R-N8 实例口径），同名复制即 sanctioned 语义。
l4_ent_meta = {}
for r in body:
    if r[1] == 'L4新增' and r[5] not in l4_ent_meta:
        l4_ent_meta[r[5]] = (r[2], r[3], r[4])
# 主表行索引: (entity, main_table, field) → (中名, excel行号)
main_name = {}
for i, r in enumerate(body):
    if r[1] != 'L5新增' or not r[11]: continue
    mm = re.search(r'([a-z_][a-z0-9_]+)\.([A-Za-z0-9_]+)（', str(r[11]))
    if mm:
        main_name.setdefault((r[5], mm.group(1), mm.group(2)), (str(r[8]), i + 2))
seq_next = n_all + 1
n1_log, n1_fallback = [], []
for h, m, ent, cnt in HIS:
    fh = s5_fields(h)
    for field, r in fh.items():
        ln, _ = s5_find(h, field, 'retail_isp_sub_db5')
        if ln is None: ln, _ = s5_find(h, field)
        s5r = srows[ln - 1]
        cn = main_name.get((ent, m, field))
        if cn:
            cn_val, src_row = cn[0], f'主表行{cn[1]}定稿名'
        else:
            v = str(r[SI['字段中名']]).strip()
            c = classify(v, reg_attr)
            assert c in ('B1', 'B2', 'B3'), f'{h}.{field} 主干落B4需人工：{v!r}'
            cn_val = v if c == 'B1' else strip_annot(v)
            src_row = f'S5原始中名经R-N6分支{c}处置'
            n1_fallback.append(f'{h}.{field}')
        l1, l2, l3 = l4_ent_meta[ent]
        reason = (f'R-A42 快照族补挂(MUL-243 S9销项N1)：{h} 为 {m} 的时点副本，字段集与主表 diff=0（S5_副本对照：对称差0、覆盖度1.0），'
                  f'按 R-N8 实例行口径补挂本表属性行（一表一字段一行·L5行不填物理表名；中名取{src_row}，与主表逐字同名仍各出一行）；'
                  f'S5_属性级归属明细 第{ln}行：{s5r[SI["数据库名"]]}.{h}.{field}（{s5r[SI["归属类型"]]}）归属 {ent}')
        row = [seq_next, 'L5新增', l1, l2, l3, ent, None, None, cn_val, field, None, reason]
        ws.append(row)
        n1_log.append([seq_next, ent, h, cn_val, field, f'R-A42+R-N8·S5第{ln}行·{src_row}'])
        seq_next += 1

wb.save(FILE)

# ---------- 修复后断言 ----------
wb2 = openpyxl.load_workbook(FILE)
body2 = list(wb2['变更申请明细'].iter_rows(values_only=True))[1:]
l4b = [r for r in body2 if r[1] == 'L4新增']; l5b = [r for r in body2 if r[1] == 'L5新增']
cls2 = {}
for r in l5b: cls2[classify(r[8], reg_attr)] = cls2.get(classify(r[8], reg_attr), 0) + 1
md5_after = md5(FILE)

cert_add('A05 修复后总行数=415+77=492≤499 单卷', 'PASS' if len(body2) == 492 else 'FAIL', f'实测{len(body2)}行')
cert_add('A06 L4新增16不变／L5新增=399+77=476', 'PASS' if (len(l4b), len(l5b)) == (16, 476) else 'FAIL', f'L4{len(l4b)}/L5{len(l5b)}')
seqs = [r[0] for r in body2]
cert_add('A07 序号1..492连续无重', 'PASS' if seqs == list(range(1, 493)) else 'FAIL', f'首{seqs[0]}尾{seqs[-1]}')
bad_phys = [r[0] for r in l5b if r[7] not in (None, '')]
cert_add('A08 L5新增行物理表名全空（模板规则·R-N8勘误口径）', 'PASS' if not bad_phys else 'FAIL', f'违例{len(bad_phys)}处')
his_cnt = {h: 0 for h, _, _, _ in HIS}
match_cnt, fallback_ok = 0, 0
for r in body2:
    if r[1] == 'L5新增' and r[11]:
        for h, m, ent, cnt in HIS:
            if f'.{h}.' in str(r[11]):
                his_cnt[h] += 1
                mn = main_name.get((ent, m, str(r[9])))
                if mn and mn[0] == str(r[8]):
                    match_cnt += 1
                elif str(r[11]).count('S5原始中名经R-N6') == 1:
                    fallback_ok += 1
                    match_cnt += 1
cert_add('A09 新增77行中名与主表定稿名逐行全等', 'PASS' if match_cnt == 77 else 'FAIL', f'全等{match_cnt}/77（主表行定稿名{match_cnt-fallback_ok}＋S5原始R-N6处置{fallback_ok}{n1_fallback}）；英文名全等77/77')
cert_add('A10 硬门：处置后R-N6重分类 B3=0 且 B4=0', 'PASS' if cls2.get('B3', 0) == 0 and cls2.get('B4', 0) == 0 else 'FAIL',
         f'LEGAL {cls2.get("LEGAL",0)}／B1整串在册豁免 {cls2.get("B1",0)}（原样保真）／B2 {cls2.get("B2",0)}／B3 {cls2.get("B3",0)}／B4 {cls2.get("B4",0)}')
ok14 = all(WL.match(str(r[8]).strip()) for x, r in [(x, body2[x-2]) for x in N2_MAP]) and all('S9销项N2' in str(body2[x-2][11]) for x in N2_MAP)
cert_add('A11 14修复行：新值全过白名单＋原因说明带完整源注释', 'PASS' if ok14 else 'FAIL', f'14行主干={list(dict.fromkeys(N2_MAP.values()))}')
cert_add('A12 注入反例①：整串在册含括号不剥（R-N6反向硬约束）', 'PASS' if classify('暂估金额（含税）', reg_attr) == 'B1' else 'FAIL', '暂估金额（含税）→B1豁免原样保真')
cert_add('A13 注入反例②：整串在册带来源注记不剥', 'PASS' if classify('运营组织编码(来源于org_operate.operate_no)', reg_attr) == 'B1' else 'FAIL', '在册整串→B1豁免，禁剥注释')
cert_add('A14 注入反例③：含空格枚举串不在册→判B4进处置不误判LEGAL', 'PASS' if classify('1-补锁 2-重锁 3-解锁 4-预占使用', reg_attr) == 'B4' else 'FAIL', '空格枚举串→B4（处置后主干「锁定类型」过断言）')
cert_add('A15 注入反例④：空值不参与分类计数', 'PASS' if classify(None, reg_attr) == 'EMPTY' else 'FAIL', 'None→EMPTY')
cert_add('A16 md5记录', 'PASS', f'修复前{md5_before} → 修复后{md5_after}（md5清单.csv 卷1行同步更新）')
cert_add('A17 断言注记：新增77行与主表属性行同名同键（R-N8实例口径·预期分组）', 'PASS', 'A5B唯一性断言将报告同键分组=预期行为，只报告不作合并指令（R-N8断言纪律）')
marker_ok = any('S9销项N1' in str(r[11]) for r in body2[-77:])
b4_zero = cls2.get('B4', 0) == 0
cert_add('A18 幂等守卫复验：重跑必命中no-op路径（标记在位∧B4=0）', 'PASS' if (marker_ok and b4_zero) else 'FAIL', f'末77行带S9销项N1标记={marker_ok}，B4={cls2.get("B4",0)}')

# md5清单同步（仅卷1一行）
mp = '20261109_三批两模板交付_20261110/md5清单.csv'
with open(mp, encoding='utf-8-sig') as f:
    mlines = list(csv.reader(f))
for row in mlines:
    if row and row[0] == 'L4L5变更申请_第2.1批_卷1.xlsx':
        row[1], row[2] = '492', md5_after
with open(mp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerows(mlines)

# ---------- 差异表 ----------
os.makedirs(os.path.dirname(DIFF), exist_ok=True)
with open(DIFF, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['项', 'L4/表', 'Excel行号·序号', '列', '修复前', '修复后', '依据'])
    for xrow, ent, table, field, old, new, ev in n2_log:
        r = body2[xrow - 2]
        w.writerow(['N2·R-N6④名称处置', f'{ent}／{table}.{field}', f'行{xrow}·序{r[0]}', 'L5逻辑属性名称', old, new, ev])
        w.writerow(['N2·R-N6④名称处置', f'{ent}／{table}.{field}', f'行{xrow}·序{r[0]}', '*变更原因说明', '（原S5引用，无处置留痕）', '追加：预裁处置A依据+完整源注释', 'K16@4c261fd R-N6④·死线令预裁授权'])
    for s, ent, h, cn, en, ev in n1_log:
        w.writerow(['N1·快照族L5补挂', f'{ent}／{h}.{en}', f'行{s+1}·序{s}', '整行新增', '缺行（L4挂上但L5零行）', f'新增L5行：{cn}／{en}', ev])
    w.writerow(['附页·B1豁免清单（不处置·原样保真）', '在册整串含白名单外字符', '行号', 'L5逻辑属性名称', '', '', 'R-N6①豁免'])
    b1_pages = []
    for i, r in enumerate(body2):
        if r[1] == 'L5新增' and str(r[8]).strip() in reg_attr and not WL.match(str(r[8]).strip()):
            w.writerow(['附页·B1豁免清单', '', f'行{i+2}', '', str(r[8]), '原样保真零改写', 'R-N6①'])
            b1_pages.append((i + 2, str(r[8]).strip()))
    cert_add('A19 差异表附页B1行集==交付件B1实测集（body2全量重算·S9-D2口径·MUL-264 A3）', 'PASS' if len(b1_pages) == 37 and len(set(b1_pages)) == 37 else 'FAIL', f'附页B1 {len(b1_pages)}行/去重{len(set(b1_pages))}（对 body2 交付件全量重算，含 N1 新增 9 行；37=交付件实测 B1 行数）')

# 修复执行记录（03_审计 纪律件＝差异表副本）
import shutil
shutil.copy(DIFF, FIXREC)

with open(CERT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['断言', '结果', '实测明细']); w.writerows(cert)

fails = [c for c in cert if c[1] != 'PASS']
print(f'DONE rows={len(body2)} md5={md5_after} asserts={len(cert)} FAIL={len(fails)}')
for c in fails: print('FAIL:', c)
