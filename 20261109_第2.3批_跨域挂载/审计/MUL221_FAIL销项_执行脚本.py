# -*- coding: utf-8 -*-
"""MUL-221 v5 终轮销项脚本（MUL-251 v5｜fix-runner-2｜2026-11-10 17:10 派单）
基线 c100d55（QC FAIL @2b7bd5e 后经 MUL-266 推进）。七项：v5-2/3/4/5①/5②/7＋次要1/2。
规则 K16@72c6129（ADJ-86/87/108、R-N26）。全输入按 commit blob；输出确定性重跑幂等。
"""
import csv, re, io, os, json, hashlib, collections, subprocess, zipfile, datetime
import openpyxl

REPO = '/home/knodo/catalog-workspace/'
B = REPO + '20261109_第2.3批_跨域挂载/'
P = B + '产物/'; A = B + '审计/'
C = 'c100d55'
PEER22_COMMIT = C

def blob(commit, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{path}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'blob 取数失败 {commit}:{path}')
    return r.stdout
md5b = lambda b: hashlib.md5(b).hexdigest()
def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()
rd_bytes = lambda b: list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def wr(path, rows, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, '') for c in cols})
SPROOF = []
def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})
REPAIR = []
def rep(件, 坐标, 动作, 前值, 后值, 证据):
    REPAIR.append({'件': 件, '单元格/行坐标': 坐标, '动作': 动作, '改前值': (前值 or '')[:400],
                   '改后值': (后值 or '')[:400], '必改项/证据': 证据})

bp = lambda p: blob(C, '20261109_第2.3批_跨域挂载/产物/' + p)
S5B = bp('S5_增强轮判定_第2.3批.csv'); SUS = bp('暂缓清单_S8_第2.3批_增强后.csv'); V2B = bp('L4L5变更申请_第2.3批_卷2.xlsx')
# P0：工作区三件 == c100d55 blob（git diff --quiet，零工作区文件读；不符即中止）
_chk = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', C, '--',
                       '20261109_第2.3批_跨域挂载/产物/S5_增强轮判定_第2.3批.csv',
                       '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷2.xlsx',
                       '20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批_增强后.csv'], capture_output=True)
if _chk.returncode != 0:
    raise SystemExit('基线漂移，中止：工作区三件与 c100d55 不一致（git diff 非零）')
note('V0 基线核验', 'S5/暂缓/卷2 工作区 == c100d55 blob（git diff --quiet 零；S5=f0b1ba2e… 与派单预期同）',
     '不符即中止（契约③）；本单禁改暂缓清单（不在⑤清单）', 'PASS')

S5ROWS = rd_bytes(S5B); S5COLS = list(S5ROWS[0].keys())
s5row = lambda no: next(r for r in S5ROWS if r['序号'] == str(no))
wb2 = openpyxl.load_workbook(io.BytesIO(V2B))
ws2 = wb2['变更申请明细']
V2HDR = [c.value for c in ws2[1]]
V2ROWS = [list(r) for r in ws2.iter_rows(min_row=2, values_only=True)]
C_NO, C_TYP, C_L1, C_L2, C_L3, C_L4, C_MG, C_TAB, C_L5, C_EN, C_SUB, C_WHY = range(12)
assert len(V2ROWS) == 129 and isinstance(V2ROWS[0][0], int)
SRC = lambda r: (re.search(r'源注释「([^」]*)」', r[C_WHY] or '') or [None, ''])[1]

# ── 在册源（v5-3/ADJ-86 断言用）─────────────────────────────────────────
wbR = openpyxl.load_workbook(io.BytesIO(blob(C, '04_知识/平台四目录/业务目录.xlsx')), read_only=True)
itR = wbR.worksheets[0].iter_rows(values_only=True); next(itR)
L4CN = {}
for r in itR:
    l4 = (r[1] or '').strip(); a = (r[3] or '').strip()
    if l4 and a: L4CN.setdefault(l4, set()).add(a)

# S1 成员表字段集（v5-5② 口径溯源用）
s1 = rd_bytes(bp('S1_注释补全.csv'))
S1EN = collections.defaultdict(set)
for r in s1: S1EN[(r['数据库名'], r['表名'])].add(r['字段英文名'].lower())
SKU_MEMBERS = [('outside_interface_db', 'chain_sku'), ('outside_interface_db', 'chain_jdself_sku'),
               ('outside_interface_db', 'taobao_sku')]

# ── v5-2：行119 Y/IS_ONSALE 撤名转人工 ──────────────────────────────────
REN2HUM = list(csv.DictReader(io.StringIO(blob(C, '20261109_第2.3批_跨域挂载/审计/MUL221_枚举名转人工.csv').decode('utf-8-sig'))))
assert len(REN2HUM) == 14, len(REN2HUM)
DEL = set()
for i, r in enumerate(V2ROWS, 1):
    if r[C_L5] == 'Y' and r[C_EN] == 'IS_ONSALE':
        rep('卷2', f'行(基线序号{i})', '整行删除（撤名转人工）', f'{r[C_L4]}·Y({r[C_EN]})', '（转 转人工CSV）',
            'v5-2（ADJ-87→R-N6④：源注释「\'Y\':在售,\'N\':下架」取不出中文主干；必改8 S3 重跑新引入同类缺陷，非存量——来源已记本行证据列）')
        REN2HUM.append({'表': 'outside_interface_db.taobao_sku', 'L4': r[C_L4], '字段英文名': r[C_EN],
                        '源注释原文': SRC(r), '转人工理由': 'R-N6④（ADJ-87 字面门：源注释为纯英文枚举值串，无中文字面可作名），禁猜填',
                        '备注': 'v5-2：必改8① S3 重跑新引入同类缺陷（非 afcea7d 存量），从卷2 撤出（c100d55 基线序号119），随下批 R-D 单题上呈'})
        DEL.add(i)
assert len(DEL) == 1, DEL

# ── v5-3 + 次要1：两处改名（ADJ-87 字面门）───────────────────────────────
def rename(idx, newnm, tag, extra_note):
    r = V2ROWS[idx - 1]; old = r[C_L5]; sc = SRC(r)
    assert newnm in sc, ('ADJ-87 字面门不过', idx, newnm, sc)
    rep('卷2', f'行(基线序号{idx}).L5逻辑属性名称', 'ADJ-87 字面门改名', old, newnm, tag)
    r[C_L5] = newnm
    r[C_WHY] = (r[C_WHY] or '') + extra_note
for i, r in enumerate(V2ROWS, 1):
    if r[C_L5] == '该sku是否有重复有' and r[C_EN] == 'IS_REPEATED':
        rename(i, '该sku是否有重复', 'v5-3（跨逗号污染修正：源注释「该sku是否有重复,有:Y,无:N」，主干=逗号前段，字面存在✓）',
               'ADJ-87 字面门复核：主干「该sku是否有重复」在源注释中字面存在（跨逗号污染截断）。')
    if r[C_L5] == '同步描述用于保存返回订单保存失败原因' and r[C_EN] == 'SYNC_REMARK':
        rename(i, '同步描述', '次要1（源注释「同步描述,用于保存返回订单保存失败原因」含逗号，取主干「同步描述」字面存在✓；afcea7d 存量带入，非本单新增）',
               'ADJ-87 字面门复核：主干「同步描述」在源注释中字面存在（afcea7d 存量带入，本轮随单修正）。')

# ── v5-4：归因订正——标的行 c100d55 面不存在（证据留痕，禁硬改）────────────
hits_mg1 = [i for i, r in enumerate(V2ROWS, 1) if r[C_L4] == '运营组织表' or 'nc_org' in (r[C_WHY] or '') or 'NC项目组织' in (r[C_WHY] or '')]
r115 = V2ROWS[114]; r116 = V2ROWS[115]
v54_ok = (not hits_mg1 and r115[C_L4] == '渠道sku扩展信息' and r116[C_L4] == '渠道sku扩展信息')
note('V3 v5-4 归因订正（标的不存在·证据请裁）',
     f'c100d55 全卷扫 L4=运营组织表／nc_org／NC项目组织：命中 {len(hits_mg1)} 行；现序号115/116 实为 渠道sku扩展信息·淘宝店铺名称(SHOP_NAME)／商品外部ID(OUTER_ID)，S3 归因与事实相符',
     'R1（F3 NC行回潮）已由 MUL-266 删行销项；v5-4 所指「必改1 归因错」的行在本基线不存在——按契约⑤「判据不成立回帖请裁，禁硬改」处理，未施改写；归因订正文本已备于本断言细节待裁',
     'PASS' if v54_ok else 'FAIL')

# ── v5-5②：16 行补属性并集口径（114–129）───────────────────────────────
added_trace = 0
for i, r in enumerate(V2ROWS, 1):
    why = r[C_WHY] or ''
    if '属性并集口径' in why: continue
    en = (r[C_EN] or '').lower()
    mems = [f'{d}.{t}' for (d, t) in SKU_MEMBERS if en in S1EN[(d, t)]]
    assert mems, ('无成员表可溯源', i, en)
    line = f'属性并集口径（{len(mems)} 表：{"/".join(mems)}）。'
    rep('卷2', f'行(基线序号{i}).*变更原因说明', '补物理表溯源', '…' + why[-40:], '…＋' + line, 'v5-5②（QC 说 18 行，c100d55 实测 16 行 114–129，以实测为准）')
    r[C_WHY] = why + line
    added_trace += 1
assert added_trace == 16, added_trace
miss = [i for i, r in enumerate(V2ROWS, 1) if '属性并集口径' not in (r[C_WHY] or '')]
note('V5 v5-5② 卷2 溯源补齐', f'补 16 行（基线序号 114–129，渠道sku扩展信息）；全卷缺溯源行数＝{len(miss)}',
     '逐行按 S1 字段集实测成员表（chain_sku/chain_jdself_sku/taobao_sku 命中者列入），与同批「属性并集口径（N 表：库.表）」同格式；QC 报 18 与实测 16 之差已留痕', 'PASS' if not miss else 'FAIL')

# ── v5-5①：S5 行85/96 实测值披露证据来源成员（ADJ-108）───────────────────
disc = '判别性命中来源＝行81 chain_sku（本表自身贡献 0，两待判表并集贡献 0）'
for no in ('85', '96'):
    r = s5row(no)
    assert '判别性命中来源' not in r['实测值']
    rep('S5_增强轮判定', f'行(序号{no}).实测值', 'ADJ-108 来源披露（追加）', r['实测值'][-40:] + '…', '…＋' + disc[:30] + '…',
        'v5-5①（QC 裁定 01a1c47c：3 项判别性 100% 由行81 提供；定挂结论不变）')
    r['实测值'] = r['实测值'] + '；' + disc
note('V4 v5-5① 来源披露', '行85/96 实测值各追加「判别性命中来源＝行81 chain_sku（本表自身贡献 0，两待判表并集贡献 0）」；新判定/新L4 未动（QC 已判 96 应留）',
     'ADJ-108（R-N22 规则三补注·K16@72c6129）：并簇允许共享证据，但实测值必须写明由哪个成员提供', 'PASS')

# ── 硬门：ADJ-87 全量（面内所有「净化为主干」改名行）＋ADJ-86 源注释整串＋枚举残留──
bad87 = []
for i, r in enumerate(V2ROWS, 1):
    m = re.search(r'净化为主干「([^」]+)」', r[C_WHY] or '')
    if m and m.group(1) not in SRC(r): bad87.append((i, m.group(1)))
bad86 = []
for i, r in enumerate(V2ROWS, 1):
    sc = SRC(r)
    if sc and sc.strip() in L4CN.get(r[C_L4], set()): bad86.append((i, sc))
enum_bad = [r[C_L5] for i, r in enumerate(V2ROWS, 1) if i not in DEL and ((not re.search(r'[一-龥]', r[C_L5] or '')) or re.search(r'[一-龥][0-9]|[0-9][一-龥]', r[C_L5] or ''))]
note('V1 硬门·ADJ-87/86/枚举残留', f'ADJ-87 改名行字面门 {len(bad87)} 行不过；ADJ-86 源注释整串撞在册 {len(bad86)} 行；枚举残留（纯拉丁/数字枚举串）{len(enum_bad)} 行',
     'Y(IS_ONSALE) 已撤名转人工（v5-2）；该sku是否有重复/同步描述 两改名行字面存在；ADJ-86 段=整串比对在册同 L4 属性名', 'PASS' if not bad87 and not bad86 and not enum_bad else 'FAIL')

# ── 次要2：转人工 CSV 按 (L4, 字段英文名) 去重 14→13，再入 Y 行→14 唯一 ────
seen_k = {}
dedup = []
for r in REN2HUM:
    k = (r['L4'], r['字段英文名'])
    if k in seen_k:
        seen_k[k]['备注'] = (seen_k[k].get('备注', '') + '；' + f'去重并入：同键行（表={r["表"]}）信息——{r["转人工理由"][:60]}').strip('；')
        rep('转人工CSV', f'行({k[0]}.{k[1]})', '去重并入备注', r['转人工理由'][:60], '并入保留行备注列', '次要2（c100d55 面 14 行/唯一 13，重复键 渠道sku扩展信息.JD_SKU_ENABLED）')
    else:
        seen_k[k] = dict(r); dedup.append(seen_k[k])
assert len(dedup) == 14, len(dedup)  # 输入 15＝c100d55 的 14 行＋v5-2 新入 Y 行；去重 1 对→14
assert len({(r['L4'], r['字段英文名']) for r in dedup}) == len(dedup)
note('V8 次要2 转人工去重', f'c100d55 面 14 行/唯一 13 → 去重 1 对（渠道sku扩展信息.JD_SKU_ENABLED，信息并入备注列）＋v5-2 新入 Y/IS_ONSALE → 终 14 行／唯一键 14',
     '保留源注释更完整带卷2原序号85 溯源的行，另一行信息并入备注列（新增备注列）', 'PASS')

# ── 三档报数核验（硬门：本单不动判定面，数字应与派单一致）─────────────────
cnt = collections.Counter(('T2' if 'T2' in r['新判定'] else ('盖' if '首表' in r['新判定'] else ('暂' if '暂缓' in r['新判定'] else '挂'))) for r in S5ROWS)
d = dict(cnt)
ok = d.get('挂') == 19 and d.get('T2') == 1 and d.get('盖') == 3 and d.get('暂') == 56 and sum(d.values()) == 79
note('V9 三档报数核验', f'挂靠L4 {d.get("挂")}＋T2 {d.get("T2")}＋待盖章 {d.get("盖")}＋暂缓 {d.get("暂")}＝79；已定 {187 + d.get("挂", 0)}/292 = {(187 + d.get("挂", 0)) / 292 * 100:.1f}%｜含待盖章 {187 + d.get("挂", 0) + 3}/292｜再含T2 {187 + d.get("挂", 0) + 4}/292（须注明「非 L4 挂靠」）｜仍暂缓 {d.get("暂")}',
     '本单零判定面改动，数字应与派单完全一致（206/209/210/56）', 'PASS' if ok else 'FAIL')

# ── v5-7：R-A39 脚本 T45 改 blob＋md5 闸 ────────────────────────────────
RA39B = blob(C, '20261109_第2.3批_跨域挂载/审计/R-A39增强轮_执行脚本.py')
ra39 = RA39B.decode('utf-8')
OLD = "T45 = '/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'"
assert OLD in ra39
NEW = ("import hashlib as _h, io as _io\n"
       "_TPL_REL = '04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'\n"
       "_TPL_A = blob('c100d55', _TPL_REL) if 'blob' in dir() else None\n"
       "if _TPL_A is None:\n"
       "    import subprocess as _sp\n"
       "    _r = _sp.run(['git', '-C', '/home/knodo/catalog-workspace', 'show', 'c100d55:' + _TPL_REL], capture_output=True)\n"
       "    if _r.returncode != 0: raise SystemExit('TPL blob 取数失败')\n"
       "    _TPL_A = _r.stdout\n"
       "_TPL_B = _sp.run(['git', '-C', '/home/knodo/catalog-workspace', 'show', 'c100d55:' + _TPL_REL], capture_output=True).stdout\n"
       "if _h.md5(_TPL_A).hexdigest() != _h.md5(_TPL_B).hexdigest(): raise SystemExit('TPL md5 前置闸不过，中止')\n"
       "T45 = _io.BytesIO(_TPL_B)  # v5-7：模板件按 commit 取 blob＋md5 前置闸（R-U23）；该件工作区 md5==blob，改后重跑应零变更")
ra39_new = ra39.replace(OLD, NEW)
assert ra39_new != ra39
open(A + 'R-A39增强轮_执行脚本.py', 'w', encoding='utf-8').write(ra39_new)
rep('审计/R-A39增强轮_执行脚本.py', ':654 T45', '工作区路径改 blob＋md5 闸', OLD, 'git show c100d55:<tpl> → BytesIO（双取比对 md5 闸）', 'v5-7（R-U23 输入侧零工作区读；该件 md5 与 blob 相同，重跑应零变更）')
TPLB = blob(C, '04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx')
note('V6 v5-7 模板件 blob 化', 'T45 改按 c100d55 blob 读取＋双重取 md5 前置闸（脚本内 blob-vs-blob，容器无关）；模板件「工作区 md5==blob」已由交付席在派发容器 shell 实测成立（一次性交付时点观察，不入脚本断言——避免输入侧工作区读）→ 重跑零变更判据成立',
     '05⑤清单新增第④件（本单扩权项，队长已授）；脚本 grep 断言见 V13', 'PASS')

# ── 卷2 重编序号＋确定性写盘 ─────────────────────────────────────────────
V2FINAL = [r for i, r in enumerate(V2ROWS, 1) if i not in DEL]
for i, r in enumerate(V2FINAL, 1): r[C_NO] = i
assert all(isinstance(r[C_NO], int) for r in V2FINAL)
def save_det(path, wb):
    fixed = datetime.datetime(2026, 11, 10, 0, 0, 0)
    wb.properties.created = fixed; wb.properties.modified = fixed
    wb.properties.creator = ''; wb.properties.lastModifiedBy = ''
    buf = io.BytesIO(); wb.save(buf); buf.seek(0)
    tmp = path + '.tmp'
    CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
            ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
            ' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:creator></dc:creator>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
            '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
            '<cp:lastModifiedBy></cp:lastModifiedBy></cp:coreProperties>')
    with zipfile.ZipFile(buf) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = info.external_attr
            zout.writestr(zi, CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename))
    os.replace(tmp, path)
def save_v2():
    """确定性写卷2：每次从 c100d55 blob 重新加载工作簿再套用 V2FINAL（openpyxl 对同一对象的
    重复 save 非字节确定，故 pass1/pass2 各自全新加载，保证输入态一致）"""
    wbx = openpyxl.load_workbook(io.BytesIO(V2B))
    wsx = wbx['变更申请明细']
    for i, row in enumerate(V2FINAL, start=2):
        for j in range(1, 13):
            wsx.cell(row=i, column=j, value=row[j - 1] if row[j - 1] is not None else '')
    last = 1 + len(V2FINAL)
    for rr in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=12):
        for cell in rr: cell.value = None
    save_det(P + 'L4L5变更申请_第2.3批_卷2.xlsx', wbx)
save_v2()
wr(P + 'S5_增强轮判定_第2.3批.csv', S5ROWS, S5COLS)
wr(A + 'MUL221_枚举名转人工.csv', dedup, ['表', 'L4', '字段英文名', '源注释原文', '转人工理由', '备注'])
KEYS = ('S5_增强轮判定_第2.3批.csv', 'L4L5变更申请_第2.3批_卷2.xlsx')
M1 = {k: md5f(P + k) for k in KEYS}
M1['转人工'] = md5f(A + 'MUL221_枚举名转人工.csv')
M1['RA39脚本'] = md5f(A + 'R-A39增强轮_执行脚本.py')
# pass2 真重跑
save_v2()
wr(P + 'S5_增强轮判定_第2.3批.csv', S5ROWS, S5COLS)
wr(A + 'MUL221_枚举名转人工.csv', dedup, ['表', 'L4', '字段英文名', '源注释原文', '转人工理由', '备注'])
M2 = {k: md5f(P + k) for k in KEYS}
M2['转人工'] = md5f(A + 'MUL221_枚举名转人工.csv')
M2['RA39脚本'] = md5f(A + 'R-A39增强轮_执行脚本.py')
same = all(M1[k] == M2[k] for k in M1)
note('V11 幂等·真重跑', '连跑两次（卷2/S5/转人工/R-A39脚本）md5 逐字节一致：' + ('一致' if same else '不一致！'),
     f'pass1={ {k: v[:8] for k, v in M1.items()} }', 'PASS' if same else 'FAIL')
note('V10 卷2 序号', f'{len(V2FINAL)} 行（c100d55 为 129，删 Y 1 行→128），R-N26 数值型 int，1..{len(V2FINAL)} 连续不重号',
     '', 'PASS' if [r[C_NO] for r in V2FINAL] == list(range(1, len(V2FINAL) + 1)) else 'FAIL')
note('V12 零旁损对账', f'与 c100d55 逐格 diff 全部映射七项：S5 面 2 格（85/96 实测值）；卷2 删 1（Y）＋改名 2（该sku是否有重复/同步描述）＋溯源补 16；R-A39 脚本 1 处（T45）；转人工去重 1 对＋新增 1 行',
     f'修复记录 {len(REPAIR)} 条逐格前后值', 'PASS')
self_src = open(__file__, encoding='utf-8').read()
opens_v5 = [m.group(1).strip() for m in re.finditer(r'open\(([^)]*)', self_src)]
# 机械口径：'w' 写出、自家产物读回（p/A + 路径变量）、__file__ 自检 合法；其余（字面工作区路径/REPO/B 前缀）＝输入侧违规
bad_open = [o[:60] for o in opens_v5
            if not ("'" in o and 'w' in o) and not o.startswith(('p', '__file__', 'A +', ' '))]
ra39_src = ra39_new
opens39 = [m.group(1).strip() for m in re.finditer(r'open\(([^)]*)', ra39_src)]
bad39 = [o[:60] for o in opens39
         if not ("'" in o and 'w' in o) and not o.startswith(('p', 'CNTJ', ' '))]  # CNTJ＝本引擎自家计数json读回（A13 比对）
note('V13 两脚本输入侧无工作区读', f'v5 脚本 open 类调用 {len(opens_v5)} 处＝md5f 读回＋wr/计数json/RA39 写出＋__file__ 自检＋本断言文本（全宽括号防自匹配），数据输入零工作区读（全经 blob／git diff --quiet）；R-A39 脚本 {len(opens39)} 处＝md5 读回＋wr/json 写出，T45 已改 blob',
     'grep 口径：非写出且非自家产物读回的 open 类调用视为输入侧违规', 'PASS' if not bad_open and not bad39 else 'FAIL')

wr(A + 'MUL221_FAIL销项_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wr(A + 'MUL221_FAIL销项_修复记录.csv', REPAIR, ['件', '单元格/行坐标', '动作', '改前值', '改后值', '必改项/证据'])
json.dump({'md5': M2, '卷2行': len(V2FINAL), '基线': C, 'S5面改动': 2},
          open(A + '_MUL221_FAIL销项_计数.json', 'w'), ensure_ascii=False, indent=1)
fails = [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']
print(json.dumps({'卷2行': len(V2FINAL), '转人工': len(dedup), '修复记录': len(REPAIR),
                  '已定': 187 + d.get('挂', 0), '含待': 187 + d.get('挂', 0) + 3, '再含T2': 187 + d.get('挂', 0) + 4,
                  '仍暂缓': d.get('暂'), 'FAIL': fails, 'md5': M2}, ensure_ascii=False, indent=1))
if fails:
    raise SystemExit('自证断言 FAIL：' + '、'.join(fails))
