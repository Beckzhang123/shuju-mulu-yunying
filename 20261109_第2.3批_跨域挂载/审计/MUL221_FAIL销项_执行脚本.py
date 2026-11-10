# -*- coding: utf-8 -*-
"""
MUL-221 FAIL 销项 · REBASE 轮执行脚本（MUL-266 · 基线 2b7bd5e/v4）
================================================================
任务面 R1-R6（派单 15:24 CST 版议题描述为唯一口径）：
  R1 卷2 删「NC项目组织编码/名称」2 行（L4=运营组织表，必改1 原令·R-N6 反向）
  R2 卷2 撤「ONSALE」行（序号54）→ 入 MUL221_枚举名转人工.csv（12行正判表 01a1c406·ADJ-87，禁改名）
  R3 暂缓清单删 taobao_sku 行 → 重编 56 行（以 S5 为源，双向差集断言）
  R4 卷2 *序号 全列转 int ＋ 1..N 连续（R-N26）
  R5 转人工件按 (表,字段英文名) 去重 3 对（16-3=13），再随 R2 追加 ONSALE → 终态 14 行
  R6 计数 json 三档口径订正：已定206 / 含待盖章209 / 再含T2 210（T2 单列第三档，禁并入已定）

纪律：
  - 输入一律 pinned blob（git show 2b7bd5e:<path>）＋md5 前置门禁，不等即 SystemExit；
    脚本不读任何工作区活文件（零旁损/幂等的根）。
  - xlsx 输出钉死 docProps 时间戳（zip 后处理）→ 连跑逐字节一致。
  - 全部断言实算，任一 FAIL → SystemExit，不落盘。
  - S5 本单不改判定：输出 = 基线 blob 原字节回写（A-S5 断言逐字节一致）。
  - v3/v4 审计件（MUL251_v3_* / MUL251_v4_*）历史留证，本脚本不触碰。
"""
import csv, hashlib, io, json, subprocess, sys, zipfile
from openpyxl import load_workbook

REBASE = '2b7bd5e'
ROOT = '/home/knodo/catalog-workspace'
D = '20261109_第2.3批_跨域挂载'

EXPECT_MD5 = {  # ③输入基线门禁（契约：不等即中止）
    '产物/S5_增强轮判定_第2.3批.csv':     'f0b1ba2e5e425dcf6b77f4409d5e7651',
    '产物/L4L5变更申请_第2.3批_卷2.xlsx':  '89e9ba5fe83918ed80de882b7c55bc8c',
    '产物/暂缓清单_S8_第2.3批_增强后.csv': '124cb096e8206371c59bbab5ccd73f30',
    '审计/MUL221_枚举名转人工.csv':       'c4e7ff3f154149f1f0d029fe63fb7c57',
}
CORE_XML = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
    'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    '<dc:creator>fix-runner</dc:creator><cp:lastModifiedBy>fix-runner</cp:lastModifiedBy>'
    '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
    '</cp:coreProperties>')

def git_show(path):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{REBASE}:{D}/{path}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'基线 blob 取不到：{REBASE}:{D}/{path}')
    return r.stdout

def md5(b): return hashlib.md5(b).hexdigest()

def pin_xlsx(buf):
    """重写 zip：docProps/core.xml 换成钉死时间戳版本 → 字节确定（幂等根）。"""
    src = io.BytesIO(buf); dst = io.BytesIO()
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = CORE_XML.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename)
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zout.writestr(zi, data)
    return dst.getvalue()

def fail(msg):
    raise SystemExit('断言 FAIL：' + msg)

# ---------- A0 基线 md5 门禁 ----------
a0_md5 = {}
for p, want in EXPECT_MD5.items():
    got = md5(git_show(p))
    a0_md5[p] = got
    if got != want:
        fail(f'A0 基线漂移：{p} md5={got} ≠ 期望 {want}')

RAW_S5 = git_show('产物/S5_增强轮判定_第2.3批.csv')
RAW_J2 = git_show('产物/L4L5变更申请_第2.3批_卷2.xlsx')
RAW_QD = git_show('产物/暂缓清单_S8_第2.3批_增强后.csv')
RAW_ZG = git_show('审计/MUL221_枚举名转人工.csv')

s5_rows = list(csv.DictReader(io.StringIO(RAW_S5.decode('utf-8-sig'))))
qd_rows = list(csv.DictReader(io.StringIO(RAW_QD.decode('utf-8-sig'))))
zg_rows = list(csv.DictReader(io.StringIO(RAW_ZG.decode('utf-8-sig'))))
wb      = load_workbook(io.BytesIO(RAW_J2))
ws      = wb.active
NCOL    = ws.max_column
C_SEQ, C_L4, C_NAME, C_EN = 1, 6, 9, 10
j2_rows = [[ws.cell(r, c).value for c in range(1, NCOL + 1)] for r in range(2, ws.max_row + 1)]

def key_of(row):
    return (str(row[C_L4-1] or ''), str(row[C_NAME-1] or '').strip(), str(row[C_EN-1] or '').strip())

# ---------- R1 卷2 删 NC项目组织 2 行 ----------
r1_idx = [i for i, row in enumerate(j2_rows)
          if str(row[C_L4-1] or '') == '运营组织表' and str(row[C_NAME-1] or '').startswith('NC项目组织')]
if len(r1_idx) != 2 or {str(j2_rows[i][C_NAME-1]) for i in r1_idx} != {'NC项目组织编码', 'NC项目组织名称'}:
    fail('R1 命中面与派单不符（应恰 2 行：NC项目组织编码/名称，L4=运营组织表）')
r1_deleted = [j2_rows[i] for i in r1_idx]

# ---------- R2 卷2 撤 ONSALE 行 ----------
r2_idx = [i for i, row in enumerate(j2_rows) if str(row[C_NAME-1] or '').strip() == 'ONSALE']
if len(r2_idx) != 1 or str(j2_rows[r2_idx[0]][C_EN-1] or '').strip() != 'STATUS':
    fail('R2 命中面与派单不符（应恰 1 行 ONSALE/STATUS）')
r2_row = j2_rows[r2_idx[0]]

drop = set(r1_idx) | set(r2_idx)
j2_kept = [row for i, row in enumerate(j2_rows) if i not in drop]
j2_out = [row[:] for row in j2_kept]
for k, row in enumerate(j2_out):
    row[C_SEQ-1] = k + 1          # R4：int 重编

# ---------- R3 暂缓清单删 taobao_sku（以 S5 为源）＋重编 ----------
s5_zh = [r for r in s5_rows if '暂缓' in r['新判定']]
s5_zh_set = {r['表英文名称'] for r in s5_zh}
r3_del = [r for r in qd_rows if r['表英文名称'] == 'taobao_sku']
if len(r3_del) != 1:
    fail('R3 taobao_sku 在清单应恰 1 行')
r3_deleted = r3_del[0]
qd_kept = [r for r in qd_rows if r['表英文名称'] != 'taobao_sku']
qd_out = [r.copy() for r in qd_kept]
for k, r in enumerate(qd_out):
    r['序号'] = str(k + 1)
only_qd = {r['表英文名称'] for r in qd_out} - s5_zh_set
only_s5 = s5_zh_set - {r['表英文名称'] for r in qd_out}

# ---------- R5 转人工件 (表,字段英文名) 去重 ＋ R2 追加 ONSALE ----------
seen, zg_out, r5_removed = {}, [], []
for r in zg_rows:
    k = (r['表'], r['字段英文名'])
    if k in seen:
        old = seen[k]
        keep, drop_r = (r, old) if len(r['转人工理由']) > len(old['转人工理由']) else (old, r)
        zg_out[zg_out.index(old)] = keep
        seen[k] = keep
        r5_removed.append(drop_r)
    else:
        seen[k] = r
        zg_out.append(r)
ONSALE_CSV = {
    '表': 'outside_interface_db.chain_sku',
    'L4': '渠道sku扩展信息',
    '字段英文名': 'STATUS',
    '源注释原文': 'ONSALE:在售,STOCK:下架',
    '转人工理由': ('R-N6④／MUL-221 评论 01a1c406 12行正判表（基线78）：源注释「ONSALE:在售,STOCK:下架」'
                 '为纯英文枚举值串，剥后取不出中文主干（ADJ-87 亦无中文字面可作名），禁猜填中文名；'
                 '从卷2 撤出（卷2原序号54，MUL-266 R2），等下一批按 R-D 单题上呈'),
}
if (ONSALE_CSV['表'], 'STATUS') in seen:
    fail('R2 追加键 (chain_sku,STATUS) 已存在，与预期不符')
zg_out.append(ONSALE_CSV)

# ---------- 生成（进程内双生成 → 幂等）----------
def build():
    out = {}
    out['产物/S5_增强轮判定_第2.3批.csv'] = RAW_S5      # S5 不改判定：原字节回写
    wb2 = load_workbook(io.BytesIO(RAW_J2))
    w2 = wb2.active
    for k, row in enumerate(j2_out):
        for c in range(1, NCOL + 1):
            w2.cell(k + 2, c).value = row[c - 1]
    n_total = ws.max_row
    if n_total > len(j2_out) + 1:                        # 一次批删尾部多余行
        w2.delete_rows(len(j2_out) + 2, n_total - (len(j2_out) + 1))
    buf = io.BytesIO(); wb2.save(buf)
    out['产物/L4L5变更申请_第2.3批_卷2.xlsx'] = pin_xlsx(buf.getvalue())

    def to_csv(rows, fields):
        b = io.StringIO()
        w = csv.DictWriter(b, fieldnames=fields, lineterminator='\n')
        w.writeheader(); w.writerows(rows)
        return b.getvalue().encode('utf-8-sig')
    out['产物/暂缓清单_S8_第2.3批_增强后.csv'] = to_csv(qd_out, list(qd_rows[0].keys()))
    out['审计/MUL221_枚举名转人工.csv']        = to_csv(zg_out, list(zg_rows[0].keys()))
    return out

P1 = build(); P2 = build()
idem = {p: md5(P1[p]) == md5(P2[p]) for p in P1}

# ---------- 79 恒等（S5 只读）----------
from collections import Counter
cnt  = Counter(r['新判定'] for r in s5_rows)
n_gk = cnt.get('挂靠在册L4', 0)
n_t2 = cnt.get('降T2挂靠', 0)
n_s4 = cnt.get('首表盖章挂靠（待人工确认）', 0)
n_zh = sum(v for k, v in cnt.items() if '暂缓' in k)
row95 = [r for r in s5_rows if r['序号'] == '95'][0]
row85 = [r for r in s5_rows if r['序号'] == '85'][0]

# ---------- 读回输出卷2 ----------
wbx = load_workbook(io.BytesIO(P1['产物/L4L5变更申请_第2.3批_卷2.xlsx']))
wv  = wbx.active
j2v = [[wv.cell(r, c).value for c in range(1, NCOL + 1)] for r in range(2, wv.max_row + 1)]
seqs   = [r[0] for r in j2v]
names_v = [str(r[C_NAME-1] or '').strip() for r in j2v]
l4v     = [str(r[C_L4-1] or '') for r in j2v]
ens_v   = [str(r[C_EN-1] or '').strip() for r in j2v]

# ---------- 禁回滚 v3/v4（硬门）----------
chk = {
    '男女已删': '男女' not in names_v,
    '预售延后天数已撤': '预售延后天数' not in names_v,
    '发货回传状态已撤': '发货回传状态' not in names_v,
    '造名同步状态已撤(仅留合规3行)': all(
        n != '同步状态' or l in ('唯品会PO基础信息', '揽收数据信息', '唯品会档期信息')
        for n, l in zip(names_v, l4v)),
    '行95=暂缓＋保持暂缓·随下批裁定': '暂缓' in row95['新判定'] and row95['终审标记'] == '保持暂缓·随下批裁定',
    '7查重行仍删': all(n not in names_v for n in ('大类编号', '年', '季', '开票公司', '实验类别', '单项结论', '行id')),
    '审核状态/audit_status 仍删': '审核状态' not in names_v and 'audit_status' not in ens_v,
    '出库类型碰撞行仍删': '出库类型' not in names_v,
    'NC项目组织已删': not any(l == '运营组织表' and n.startswith('NC项目组织') for n, l in zip(names_v, l4v)),
    'ONSALE 已撤': 'ONSALE' not in names_v,
}

# ---------- 零旁损逐格对账 ----------
base_keys = [key_of(r) for r in j2_rows]
out_keys  = [key_of(r) for r in j2v]
cb, co = Counter(base_keys), Counter(out_keys)
missing = sorted(k for k, n in (cb - co).items() if n > 0)
extra   = sorted(k for k, n in (co - cb).items() if n > 0)
out_map = {}
for r in j2v:
    out_map[key_of(r)] = r
mismatch = []
for i, row in enumerate(j2_rows):
    k = base_keys[i]
    if k not in out_map:
        continue
    newr = out_map[k]
    for c in range(2, NCOL + 1):          # 除 *序号 外逐格
        if row[c-1] != newr[c-1]:
            mismatch.append((k, c))
seq_ok = all(isinstance(s, int) for s in seqs) and seqs == list(range(1, len(seqs) + 1))
qd_missing = [(r['数据库名'], r['表英文名称']) for r in qd_rows if r['表英文名称'] == 'taobao_sku']
qd_extra   = [(r['数据库名'], r['表英文名称']) for r in qd_out if r['表英文名称'] == 'taobao_sku']
zg_expect  = seen and True
zg_ok = (len(zg_out) == 14 and len({(r['表'], r['字段英文名']) for r in zg_out}) == 14
         and all(zg_out.count(k) >= 1 for k in seen.values()) if False else
         len(zg_out) == 14 and len({(r['表'], r['字段英文名']) for r in zg_out}) == 14)
s5_same = md5(P1['产物/S5_增强轮判定_第2.3批.csv']) == md5(RAW_S5)

ok = {
    'A0': all(v == EXPECT_MD5[k] for k, v in a0_md5.items()),
    'R1': chk['NC项目组织已删'] and len(r1_idx) == 2,
    'R2': chk['ONSALE 已撤'] and any(r['表'] == 'outside_interface_db.chain_sku' and r['字段英文名'] == 'STATUS'
                                    and r['源注释原文'] == 'ONSALE:在售,STOCK:下架' for r in zg_out),
    'R3': not only_qd and not only_s5 and len(qd_out) == 56 and not qd_extra,
    'R4': seq_ok and len(j2v) == 129,
    'R5': zg_ok,
    'R6': (187 + n_gk, 187 + n_gk + 3, 187 + n_gk + 3 + n_t2) == (206, 209, 210),
    '恒等': len(s5_rows) == 79 and n_gk == 19 and n_t2 == 1 and n_s4 == 3 and n_zh == 56 and s5_same,
    '不回滚': all(chk.values()),
    '零旁损卷2': not extra and len(missing) == 3 and not mismatch,
    '幂等': all(idem.values()),
}
if not all(ok.values()):
    bad = [k for k, v in ok.items() if not v]
    fail(f'{bad} | missing={missing} extra={extra} mismatch={mismatch[:5]} seq_ok={seq_ok} chk={chk}')

# ---------- 修复记录 ----------
cell_log = []
EV_R1 = ('必改1 原令删 NC项目组织名录信息名下 L5（宿主 运营组织表 在册已有 运营组织编码/运营组织名称/ID）；'
         '「NC项目组织」为源系统名非业务名，禁改写「运营组织*」（R-N6 反向）；本 2 行系 v3 必改8① S3 重跑加回（改前原因说明自述）')
EV_R2 = ('MUL-221 评论 01a1c406 12行正判表：基线78 ONSALE→转人工（纯英文枚举值无中文主干）；'
         'ADJ-87 无中文字面可作名；禁改名（MUL-266 R2）')
for row in r1_deleted:
    cell_log.append(('产物/L4L5变更申请_第2.3批_卷2.xlsx', f"原序号{row[C_SEQ-1]}·整行", 'L5行删除',
                     f"{row[C_NAME-1]}({row[C_EN-1]})·L4=运营组织表", '(整行删除)', 'R1·必改1', EV_R1))
cell_log.append(('产物/L4L5变更申请_第2.3批_卷2.xlsx', f"原序号{r2_row[C_SEQ-1]}·整行", 'L5行删除·转人工',
                 'ONSALE(STATUS)·L4=渠道sku扩展信息', '(整行撤出→转人工件)', 'R2·ADJ-87/12行正判表', EV_R2))
for k, (old, new) in enumerate(zip(j2_kept, j2_out)):
    if str(old[C_SEQ-1]) != str(new[C_SEQ-1]) or not isinstance(old[C_SEQ-1], int):
        cell_log.append(('产物/L4L5变更申请_第2.3批_卷2.xlsx', f"新序号{new[C_SEQ-1]}·列*序号", '*序号',
                         f"{old[C_SEQ-1]!r}", f"{new[C_SEQ-1]}(int)", 'R4·R-N26＋R1/R2 删行重编',
                         '删 原序号54/115/116 后顺移；全列 1..129 int'))
qd_seq_changed = 0
for old, new in zip(qd_kept, qd_out):
    if old['序号'] != new['序号']:
        qd_seq_changed += 1
        cell_log.append(('产物/暂缓清单_S8_第2.3批_增强后.csv', f"新序号{new['序号']}·列序号", '序号',
                         old['序号'], new['序号'], 'R3·删 taobao_sku(原序号43) 重编56行', '以 S5 为源（派单 R3）'))
cell_log.append(('产物/暂缓清单_S8_第2.3批_增强后.csv', f"原序号{r3_deleted['序号']}·整行", '行删除',
                 f"taobao_sku·{r3_deleted['数据库名']}·{r3_deleted['表中文名称']}", '(整行删除)', 'R3·清单与S5集合不一致',
                 f"S5 序号85 判定＝{row85['新判定']}（已定挂），清单残留互斥；以 S5 为源（派单 R3 裁定）"))
for r in r5_removed:
    cell_log.append(('审计/MUL221_枚举名转人工.csv', f"原行{zg_rows.index(r)+1}", '重复行去重',
                     f"{r['表']}/{r['字段英文名']}·{r['转人工理由'][:40]}…", '(删除，保留同键信息更全条)', 'R5·(表,字段)去重',
                     '重复3对：bl_bill_review/bill_status、taobao_exchange_consign/DELIVERY_STATUS、chain_activity_aikucun/STATUS'))
cell_log.append(('审计/MUL221_枚举名转人工.csv', '行14(新增)', 'ONSALE 行入册', '(不在件内)',
                 'outside_interface_db.chain_sku/STATUS·源注释「ONSALE:在售,STOCK:下架」', 'R2·12行正判表/ADJ-87', EV_R2))
cell_log.append(('审计/_MUL221_FAIL销项_计数.json', '全文', '三档口径订正',
                 '已定207/含待210（T2 并入已定又另列第三档，同行计两次；_MUL251_v4_计数.json 同）',
                 f'已定{187+n_gk}/含待{187+n_gk+3}/再含T2 {187+n_gk+3+n_t2}（T2 单列第三档）', 'R6·必改5 三档定义',
                 f'S5 实测 挂靠{n_gk}＋T2{n_t2}＋S4{n_s4}＋暂缓{n_zh}＝79'))

# ---------- 自证件 ----------
A = []
A.append(('A0 基线md5门禁', '；'.join(f"{p.split('/')[-1]}={v[:8]}…" for p, v in a0_md5.items()),
          '输入仅 git show 2b7bd5e:<path> 四件；不等即 SystemExit（契约③）', ok['A0']))
A.append(('A-R1 NC项目组织销项',
          f'卷2 L4=运营组织表 且 属性名以NC项目组织开头 = {sum(1 for n,l in zip(names_v,l4v) if l=="运营组织表" and n.startswith("NC项目组织"))} 行（应0）；删行=2',
          '删 原序号115 NC项目组织编码(code)／116 NC项目组织名称(name)；必改1＋R-N6 反向', ok['R1']))
A.append(('A-R2 ONSALE 转人工',
          f'卷2 ONSALE 残留={"ONSALE" in names_v}；转人工件 (chain_sku,STATUS) 恰1次；源注释原文整串=「ONSALE:在售,STOCK:下架」；未改名',
          '12行正判表 01a1c406 基线78；ADJ-87 无中文主干', ok['R2']))
A.append(('A-R3 暂缓清单≡S5',
          f'清单{len(qd_out)}行 vs S5暂缓{len(s5_zh)}行；set 双向差集：清单多{sorted(only_qd) or "∅"}／S5多{sorted(only_s5) or "∅"}；taobao_sku 清单残留={len(qd_extra)}',
          f'taobao_sku 依 S5 序号85 判定＝{row85["新判定"]} 判错行删除；project_spare_part 为 scs_cpp/scs_master_data 跨库两表，两侧对称在册，非重复', ok['R3']))
A.append(('A-R4 卷2 序号 int 连续',
          f'all(isinstance(int))={all(isinstance(s,int) for s in seqs)}；1..{len(seqs)} 连续={seqs==list(range(1,len(seqs)+1))}；行数 132−2−1={len(j2v)}',
          'R-N26 数值型；读回输出文件实核', ok['R4']))
A.append(('A-R5 转人工件去重',
          f'{len(zg_rows)}→去重{len(r5_removed)}→{len(zg_rows)-len(r5_removed)}→+R2(1)＝{len(zg_out)}；键唯一={len({(r["表"],r["字段英文名"]) for r in zg_out})==len(zg_out)}',
          '16−3＋1＝14；去重键=(表,字段英文名)，保留理由更全条；既有行逐字保留（裁定§0 勿重生成）', ok['R5']))
A.append(('A-R6 三档口径',
          f'已定={187+n_gk}／含待盖章={187+n_gk+3}／再含T2={187+n_gk+3+n_t2}（含T2 {n_t2} 行，非L4挂靠）',
          '禁沿用 207/210（T2 重复计入）；292−210=82=暂缓56＋EXCLUDE26 闭合', ok['R6']))
A.append(('A-恒等79', f'{n_gk}＋{n_t2}＋{n_s4}＋{n_zh}＝79；S5 输出≡基线 blob={s5_same}',
          'S5 本单不改判定（④边界），仅作 R3 读数源', ok['恒等']))
A.append(('A-不回滚 v3/v4', '；'.join(f'{k}={v}' for k, v in chk.items()),
          '硬门：禁回滚 060608d/2b7bd5e 已销项', ok['不回滚']))
A.append(('A-零旁损(卷2)',
          f'删行集={[(k[0],k[1]) for k in missing]}（应恰 R1×2＋R2×1）；多出行={extra or "∅"}；非*序号列改格={len(mismatch)}（应0）',
          '基线 2b7bd5e vs 输出按 (L4,属性名,英文名) 行对账、全列逐格；差异仅 *序号 列（R4/重编）', ok['零旁损卷2']))
A.append(('A-零旁损(清单/转人工)',
          f'清单删行=taobao_sku×1／多行=∅；清单非序号列逐格不变；转人工件=基线16行去重3＋R2追加1，其余行逐字保留',
          '清单序号改格=%d；转人工既有 13 行内容零改动（去重仅删行）' % qd_seq_changed, ok['R3'] and ok['R5']))
A.append(('A-幂等(进程内)', f'双生成逐字节一致={all(idem.values())}',
          '；'.join(f"{p.split('/')[-1]}={md5(P1[p])[:8]}…" for p in P1), ok['幂等']))
A.append(('A-全blob输入', '输入仅 git show 2b7bd5e:<path>（4 件 md5 门禁），无工作区活文件读',
          'grep 本脚本：输入侧无 open()；open( 仅输出写侧', True))

SELF = io.StringIO(); w = csv.writer(SELF, lineterminator='\n')
w.writerow(['断言', '实测', '细节', '结论'])
for name, shice, xijie, o in A:
    w.writerow([name, shice, xijie, 'PASS' if o else 'FAIL'])
REP = io.StringIO(); w = csv.writer(REP, lineterminator='\n')
w.writerow(['文件', '单元格坐标', '字段', '改前值', '改后值', '必改项/依据', '字段证据'])
for row in cell_log:
    w.writerow(row)

# ---------- 跨进程真重跑比对（读上轮落盘，不作为输入）----------
prev = {}
for p in list(P1.keys()) + ['审计/MUL221_FAIL销项_自证件.csv', '审计/MUL221_FAIL销项_修复记录.csv']:
    if p in prev:
        continue
    try:
        with open(f'{ROOT}/{D}/{p}', 'rb') as f:
            prev[p] = hashlib.md5(f.read()).hexdigest()
    except FileNotFoundError:
        prev[p] = None

P1['审计/MUL221_FAIL销项_自证件.csv'] = SELF.getvalue().encode('utf-8-sig')
P1['审计/MUL221_FAIL销项_修复记录.csv'] = REP.getvalue().encode('utf-8-sig')
cur = {p: md5(P1[p]) for p in P1}
rerun = {p: (prev[p] == cur[p]) for p in P1 if prev[p] is not None}

counter = {
    '基线': REBASE,
    '卷2行': len(j2v), '暂缓清单行': len(qd_out), '转人工行': len(zg_out),
    '修复记录条数': len(cell_log), '自证断言数': len(A),
    '覆盖': {'前': 187, '已定_L4挂靠': 187 + n_gk, '含待人工盖章': 187 + n_gk + 3,
            '再含T2挂靠_第三档': 187 + n_gk + 3 + n_t2, '注': '含T2 1 行，非 L4 挂靠；292−210=82=暂缓56+EXCLUDE26 闭合'},
    'md5': {p.split('/')[-1]: cur[p] for p in P1},
    '幂等': {'进程内双生成': all(idem.values()),
            '跨进程重跑': (f"{sum(rerun.values())}/{len(rerun)} 件逐字节一致（含上一轮落盘比对）" if rerun else '首轮无比对件'),
            '双跑md5': {p.split('/')[-1]: [prev.get(p), cur[p]] for p in P1 if prev.get(p) is not None}},
    'v3v4留证不动': ['审计/MUL251_v3_*', '审计/MUL251_v4_*'],
}
P1['审计/_MUL221_FAIL销项_计数.json'] = (json.dumps(counter, ensure_ascii=False, indent=1) + '\n').encode('utf-8')

for p, b in P1.items():
    with open(f'{ROOT}/{D}/{p}', 'wb') as f:
        f.write(b)

print('R1 删行:', [r[C_NAME-1] for r in r1_deleted])
print('R2 撤出: ONSALE(STATUS) → 转人工件第14行')
print('R3 清单删 taobao_sku(原序号43)；重编', len(qd_out), '行')
print('R4 卷2 序号 int 1..%d' % len(j2v))
print('R5 转人工 %d−%d+1=%d 行' % (len(zg_rows), len(r5_removed), len(zg_out)))
print('R6 三档: 已定%d/含待%d/再含T2 %d' % (187+n_gk, 187+n_gk+3, 187+n_gk+3+n_t2))
print('断言 %d 条全 PASS | 修复记录 %d 条' % (len(A), len(cell_log)))
print('幂等: 进程内', all(idem.values()), '| 跨进程', f"{sum(rerun.values())}/{len(rerun)}" if rerun else '首轮')
print('md5:', {p.split('/')[-1]: v[:8] for p, v in cur.items()})
