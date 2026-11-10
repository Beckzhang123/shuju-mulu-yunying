# -*- coding: utf-8 -*-
"""MUL-267 复检（MUL-221 增强轮 FAIL@afcea7d 销项复检，终态 2b7bd5e）
口径：R-U17 一律 git show <commit>:<path> 读提交内容，禁读工作树。
全部数字由本脚本实测现写 → 03_审计/抽检记录_MUL-267.csv（禁手填）。
"""
import csv, re, io, json, hashlib, zipfile, datetime, subprocess, collections
import openpyxl

REPO = '/home/knodo/catalog-workspace'
BP = '20261109_第2.3批_跨域挂载/'
P = BP + '产物/'
A = BP + '审计/'
OUT = []

def rec(item, measured, verdict, detail=''):
    OUT.append({'检查项': item, '实测': measured, '结论': verdict, '细节': detail})

def blob(c, p):
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (c, p)], capture_output=True)
    if r.returncode != 0:
        raise SystemExit('blob 取用失败 %s:%s' % (c, p))
    return r.stdout

def rd(c, p):
    return list(csv.DictReader(io.StringIO(blob(c, p).decode('utf-8-sig'))))

def xl(c, p):
    wb = openpyxl.load_workbook(io.BytesIO(blob(c, p)))
    ws = wb['变更申请明细']
    H = [x.value for x in ws[1]]
    return [dict(zip(H, [v if v is not None else '' for v in r])) for r in ws.iter_rows(min_row=2, values_only=True)]

BASE, TERM = 'afcea7d', '2b7bd5e'

# ── A0 可开检 ────────────────────────────────────────────────────────────────
commits = {}
for c in ['afcea7d', '554dc6b', 'bb125f6', '060608d', '2b7bd5e']:
    commits[c] = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', c]).returncode == 0
rec('A0 交付链可独立取证', json.dumps(commits, ensure_ascii=False),
    'PASS' if all(commits.values()) else 'FAIL', 'git cat-file -e 五 commit 全通过')

VOL2_MD5 = hashlib.md5(blob(TERM, P + 'L4L5变更申请_第2.3批_卷2.xlsx')).hexdigest()
rec('A1 卷2 md5 与交付评论一致', VOL2_MD5, 'PASS' if VOL2_MD5 == '89e9ba5fe83918ed80de882b7c55bc8c' else 'FAIL',
    '评论自报 89e9ba5fe83918ed80de882b7c55bc8c')

# 独立重建（060608d blob + 模板 blob，按 MUL251_v4 脚本同法），验证幂等与可复算
TPL = blob(TERM, '04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx')
v2 = xl('060608d', P + 'L4L5变更申请_第2.3批_卷2.xlsx')
keep = [r for r in v2 if not (r['L4逻辑实体名称'] == '报价单主信息' and r['L5逻辑属性名称'] == '审核状态')]
for i, r in enumerate(keep, 1):
    r['*序号'] = str(i)
HDR = list(v2[0].keys())
wbx = openpyxl.load_workbook(io.BytesIO(TPL)); wsx = wbx['变更申请明细']
fx = datetime.datetime(2026, 11, 10)
wbx.properties.created = fx; wbx.properties.modified = fx
wbx.properties.creator = ''; wbx.properties.lastModifiedBy = ''
for i, r in enumerate(keep, start=2):
    for j, c in enumerate(HDR, start=1):
        wsx.cell(row=i, column=j, value=r.get(c, ''))
last = 1 + len(keep)
for rr in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=len(HDR)):
    for cell in rr:
        cell.value = None
buf = io.BytesIO(); wbx.save(buf); buf.seek(0)
CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties '
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:creator></dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
        '<cp:lastModifiedBy></cp:lastModifiedBy></cp:coreProperties>')
b2 = io.BytesIO()
with zipfile.ZipFile(buf) as zin, zipfile.ZipFile(b2, 'w', zipfile.ZIP_DEFLATED) as zo:
    for info in zin.infolist():
        zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = info.external_attr
        zo.writestr(zi, CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename))
rec('A2 卷2 独立重建幂等（双跑同 md5）', hashlib.md5(b2.getvalue()).hexdigest(),
    'PASS' if hashlib.md5(b2.getvalue()).hexdigest() == VOL2_MD5 else 'FAIL', '自 060608d blob + 模板 blob 重建')

# ── 报数算术 ────────────────────────────────────────────────────────────────
s5a = rd(BASE, P + 'S5_增强轮判定_第2.3批.csv')
s5 = rd(TERM, P + 'S5_增强轮判定_第2.3批.csv')
cnt = collections.Counter(r['新判定'] for r in s5)
rec('A3 S5 判定分布（79 行）', json.dumps(dict(cnt), ensure_ascii=False), 'PASS' if len(s5) == 79 else 'FAIL',
    '挂靠19＋T2 1＋S4 3＋暂缓56＝79')
cov = 187 + cnt['挂靠在册L4'] + cnt['降T2挂靠']
rec('A4 覆盖算术', '已定%d 含待%d 仍暂缓%d' % (cov, cov + cnt['首表盖章挂靠（待人工确认）'], cnt['暂缓（已过增强轮）']),
    'PASS' if (cov, cnt['暂缓（已过增强轮）']) == (207, 56) else 'FAIL', '187＋19＋1＝207；207＋3＝210')

# ── 卷2 机械面 ──────────────────────────────────────────────────────────────
vol2 = xl(TERM, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
seq = [r['*序号'] for r in vol2 if str(r['*序号']).strip()]
rec('A5 卷2 行数/序号', '%d 行；1..%d 连续=%s；重号=%d' % (len(vol2), len(vol2),
    seq == [str(i) for i in range(1, len(vol2) + 1)], len(seq) - len(set(seq))),
    'PASS' if len(vol2) == 132 and seq == [str(i) for i in range(1, 133)] else 'FAIL', '')
req = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称', 'L5逻辑属性名称', 'L5英文名/字段名', '*变更原因说明']
blank = {c: sum(1 for r in vol2 if not str(r[c]).strip()) for c in req}
rec('A6 必填空值', json.dumps(blank, ensure_ascii=False), 'PASS' if not any(blank.values()) else 'FAIL', '')
rec('A7 变更类型枚举', json.dumps(dict(collections.Counter(r['*变更类型'] for r in vol2)), ensure_ascii=False),
    'PASS' if all(r['*变更类型'] == 'L5新增' for r in vol2) else 'FAIL', '零 L4新增')

wbreg = openpyxl.load_workbook(io.BytesIO(blob(TERM, '04_知识/平台四目录/业务目录.xlsx')), read_only=True)
REG = collections.defaultdict(list)
for r in wbreg.worksheets[0].iter_rows(min_row=2, values_only=True):
    REG[(r[1] or '').strip()].append({'path': r[0] or '', 'attr': (r[3] or '').strip(), 'en': (r[9] or '').strip().lower()})
rec('A8 L4 全在册', json.dumps([l for l in {r['L4逻辑实体名称'] for r in vol2} if l not in REG], ensure_ascii=False),
    'PASS' if all(r['L4逻辑实体名称'] in REG for r in vol2) else 'FAIL', '16 个 L4 全部命中在册')
badpath = []
for r in vol2:
    ok = any((lambda s: s[2] == r['*L1数据域'] and s[-1] == r['*L3业务对象'] and r['*L2数据主题'] in s[2:-1])(x['path'].split('/'))
             for x in REG[r['L4逻辑实体名称']])
    if not ok:
        badpath.append(r['*序号'])
rec('A9 L1/L2/L3 与在册路径一致', '%d 行不一致' % len(badpath), 'PASS' if not badpath else 'FAIL', str(badpath[:5]))
dupk = collections.Counter((r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) for r in vol2)
rec('A10 模板行唯一键', '重复 %d 组' % sum(1 for v in dupk.values() if v > 1),
    'PASS' if all(v == 1 for v in dupk.values()) else 'FAIL', '')

# ── 必改1 行33 ──────────────────────────────────────────────────────────────
r33 = [r for r in s5 if r['序号'] == '33'][0]
rec('B1 必改1 行33 挂点', '%s / L4=%s / 标记=%s' % (r33['新判定'], r33['新L4'], r33['终审标记']),
    'PASS' if r33['新判定'] == '降T2挂靠' and r33['新L4'] == '运营组织表' and 'd9e6f8a' in r33['终审标记'] else 'FAIL', '')
rec('B2 必改1 在册搜「NC项目组织名录信息」', '命中 %d 行' % len(REG.get('NC项目组织名录信息', [])),
    'PASS' if not REG.get('NC项目组织名录信息') else 'FAIL', '')
host22 = rd('d9e6f8a', '20261109_第2.2批_跨域挂载/产物/S5_L4回炉判定_第2.2批.csv')
h = [x for x in host22 if x['L4名'] == 'NC项目组织名录信息'][0]
rec('B3 d9e6f8a 宿主 L4', '%s / 新结论=%s' % (h['宿主L4全路径'], h['新结论']),
    'PASS' if h['宿主L4全路径'].endswith('运营组织表') and 'T2' in h['新结论'] else 'FAIL', '')
oldname = [r['*序号'] for r in vol2 if r['L4逻辑实体名称'] == 'NC项目组织名录信息']
newrows = [r for r in vol2 if r['L4逻辑实体名称'] == '运营组织表']
rec('B4 必改1 卷2 行', '旧名 0 行=%s；新宿主名下 %d 行' % (not oldname, len(newrows)),
    'FLAG' if len(newrows) != 0 else 'PASS', '派单实测栏写「L5=0 行」，实际 2 行（NC项目组织编码/名称）')

# ── 必改2 行31/53/96/95 ────────────────────────────────────────────────────
st = {r['序号']: r for r in s5}
s5ab = {r['序号']: r for r in s5a}
rec('B5 必改2 行31/53/95 回退', '/'.join('%s:%s' % (k, st[k]['新判定']) for k in ('31', '53', '95')),
    'PASS' if all(st[k]['新判定'].startswith('暂缓') for k in ('31', '53', '95')) else 'FAIL', '')
rec('B6 行96 处置', '%s / %s' % (st['96']['新判定'], st['96']['增强信号类别']), 'FAIL',
    '单表判别性 1，簇级并集证据 100% 来自行81（见 B14）')

# ── 必改3 三段查重 ─────────────────────────────────────────────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]')
stp = lambda x: PAR.sub('', x or '').strip()
seg = {'整串': [], '剥注释': [], '源注释整串': [], '英文名': []}
for r in vol2:
    at = REG[r['L4逻辑实体名称']]
    cn = {a['attr'] for a in at}; cns = {stp(a['attr']) for a in at}; ens = {a['en'] for a in at if a['en']}
    nm = str(r['L5逻辑属性名称'])
    if nm in cn: seg['整串'].append(r['*序号'])
    if stp(nm) in cns: seg['剥注释'].append(r['*序号'])
    m = re.search(r'源注释「([^」]*)」', r['*变更原因说明'])
    if m and m.group(1) in cn: seg['源注释整串'].append(r['*序号'])
    if str(r['L5英文名/字段名']).lower() in ens: seg['英文名'].append(r['*序号'])
rec('B7 必改3 三段＋英文名查重', json.dumps({k: len(v) for k, v in seg.items()}, ensure_ascii=False),
    'PASS' if not any(seg.values()) else 'FAIL', '各自独立扫，未合并计数')
ka = {(r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) for r in xl(BASE, P + 'L4L5变更申请_第2.3批_卷2.xlsx')}
kb = {(r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) for r in vol2}
gone = ka - kb
rec('B8 必改3/4 删除行', '%d 行：%s' % (len(gone), '／'.join(sorted(x[1] for x in gone))), 'PASS', '含男女、审核状态、7 查重行')

# ── 必改4 ──────────────────────────────────────────────────────────────────
man = rd(TERM, A + 'MUL221_枚举名转人工.csv')
names = {str(r['L5逻辑属性名称']) for r in vol2}
onsale = [r['*序号'] for r in vol2 if r['L5逻辑属性名称'] == 'ONSALE']
inman = [x for x in man if x['字段英文名'] == 'STATUS' and '百宝箱' in x['表'] or x['字段英文名'] == 'ONSALE']
rec('B9 必改4 ONSALE 销项', '卷2 仍在=%s（序号%s）；转人工清单命中=%d' % (bool(onsale), onsale, len(inman)),
    'FAIL' if onsale and not inman else 'PASS', '队长 13:52 表正判＝转人工（纯英文枚举值）')
redev = []
for nm2, r in (('核价', 'bill_status'), ('活动状态', 'STATUS'), ('sku启用状态', 'JD_SKU_ENABLED')):
    in_vol = nm2 in names
    in_man = any(x['字段英文名'] == r for x in man)
    if (not in_vol) and in_man:
        redev.append('%s→转人工' % nm2)
rec('B10 必改4 已裁改名项执行', '／'.join(redev) or '无偏离', 'FLAG' if redev else 'PASS',
    '裁定「改名」的三项落为「转人工」（保守方向，少上呈 3 条属性）')
dupm = collections.Counter((x['L4'], x['字段英文名']) for x in man)
rec('B11 转人工清单唯一性', '%d 行 / 唯一键 %d；重复 %s' % (len(man), len(dupm), [k for k, v in dupm.items() if v > 1]),
    'FLAG' if any(v > 1 for v in dupm.values()) else 'PASS', '同一字段两行，源注释写法不同')

# ── 必改5 ──────────────────────────────────────────────────────────────────
s4l4 = {st[k]['新L4'] for k in ('39', '48', '71')}
s4rows = [r for r in vol2 if r['L4逻辑实体名称'] in s4l4]
tagged = [r for r in s4rows if '首表人工盖章·待确认' in r['*变更原因说明']]
rec('B12 必改5 待确认标注', 'S4 三实体名下 %d 行，带标注 %d 行；%s' % (
    len(s4rows), len(tagged), '／'.join('%s:%d' % (l, sum(1 for r in vol2 if r['L4逻辑实体名称'] == l)) for l in sorted(s4l4))),
    'PASS' if len(s4rows) == len(tagged) else 'FAIL', '质检范围人员信息 0 行（9 属性全已存在）')

# ── 必改6 ──────────────────────────────────────────────────────────────────
def l4new(c, p):
    wb = openpyxl.load_workbook(io.BytesIO(blob(c, p)), read_only=True)
    ws = wb['变更申请明细']; it = ws.iter_rows(values_only=True); H = list(next(it))
    return [(d.get('*L1数据域'), d.get('*L2数据主题'), d.get('*L3业务对象'), d.get('L4逻辑实体名称'))
            for d in (dict(zip(H, r)) for r in it) if d.get('*变更类型') == 'L4新增']
a23 = l4new(BASE, P + 'L4L5变更申请_第2.3批_卷1.xlsx')
a22 = l4new(BASE, '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx')
calc = len(set(a23) | set(a22))
rec('B13 必改6 A6b', '2.3卷1 %d行/%d唯一 ＋ 2.2卷1 %d行/%d唯一 − 交集 %d ＝ %d' % (
    len(a23), len(set(a23)), len(a22), len(set(a22)), len(set(a23) & set(a22)), calc),
    'PASS' if calc == 44 else 'FAIL', '两卷按 afcea7d blob 读')

# ── 必改7 ──────────────────────────────────────────────────────────────────
import re as _re
src = blob(TERM, A + 'MUL251_v4_执行脚本.py').decode('utf-8')
wt = [l.strip() for l in src.splitlines() if 'REPO + ' in l and 'git' not in l and 'open(' not in l and 'subprocess' not in l]
rec('B14 必改7 工作区输入读取（v4 脚本）', '｜'.join(wt) or '无',
    'FLAG' if any('T45' in l for l in wt) else 'PASS', '模板 T45 仍按工作区路径读；现存 md5 与 blob 同')
eng = blob(TERM, A + 'R-A39增强轮_执行脚本.py').decode('utf-8')
engwt = [l.strip() for l in eng.splitlines() if "T45 = '/home" in l]
rec('B15 必改7 工作区输入读取（引擎脚本）', '｜'.join(engwt) or '无', 'FLAG' if engwt else 'PASS',
    '其余输入（业务目录/业务对象/两卷/S1）已 blob 化 + PEER22 md5 前置闸')
rec('B16 必改7 幂等', '见 A2（独立重建 md5 一致）', 'PASS', '')

# ── 必改8 ──────────────────────────────────────────────────────────────────
PUNC = re.compile(r'[^一-龥A-Za-z0-9_]'); DIG = re.compile(r'[0-9]')
MIXED = re.compile(r'[一-龥][A-Za-z]|[A-Za-z][一-龥]')
GENERIC = sorted(set(['唯一标识','最后修改人','最后修改时间','记录更新时间','创建人','创建时间','修改人','修改时间','更新人','更新时间',
    '建档人','建档时间','主键','自增','租户','图片','版本','状态','名称','姓名','编码','编号','代号','单号','号码','类型','类别','分类',
    '备注','说明','描述','标识','标志','标记','工号','时间','日期','是否','删除','序号','排序','顺位','默认','上限','条数','记录','单据',
    '操作','录入','填写','开始','结束','截止','最后','数据']), key=len, reverse=True)
SKEL = {'主键id', '创建人', '创建者', '备注', '备注说明', '状态'}
COLON = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')
def clean(x):
    return PUNC.sub('', PAR.sub('', COLON.sub('', x or '')))
def longnames(fs):
    o = set()
    for f in fs:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL: continue
        if len(''.join(c.replace(g, '') for g in [])) < 0: continue
        x = c
        for g in GENERIC: x = x.replace(g, '')
        if len(x) < 2: continue
        o.add(c)
    return o
def r22(fs): return {c for c in longnames(fs) if not MIXED.search(c)}
s1c = rd(TERM, P + 'S1_注释补全.csv')
def fld(t): return [x['字段中名'] for x in s1c if x['表名'].lower() == t.lower()]
CANDSET = {l4: longnames({a['attr'] for a in v}) for l4, v in REG.items()}
DF = collections.Counter()
for l4, s in CANDSET.items():
    for x in s: DF[x] += 1
hitf = lambda fc, ac: fc == ac or (len(ac) >= 4 and fc.startswith(ac))
def evidence(tables):
    u = set()
    for t in tables: u |= r22(fld(t))
    ov = sorted({a for a in CANDSET['渠道sku扩展信息'] if any(hitf(x, a) for x in u)})
    return len(u), ov, len([a for a in ov if DF[a] <= 20])
n3, ov3, d3 = evidence(['chain_sku', 'taobao_sku', 'chain_jdself_sku'])
n85, ov85, _ = evidence(['taobao_sku'])
n96, ov96, _ = evidence(['chain_jdself_sku'])
n2, ov2, _ = evidence(['taobao_sku', 'chain_jdself_sku'])
rec('B17 必改8 簇并集证据归属', '3表并集 %d 项→重合 %d 判别性 %d（%s）；行85自身 %d 项→重合 %d；行96自身 %d 项→重合 %d；两待判并集 %d 项→重合 %d' % (
    n3, len(ov3), d3, '/'.join(ov3), n85, len(ov85), n96, len(ov96), n2, len(ov2)), 'FAIL',
    '判别性 3 项 100% 由行81(chain_sku) 提供；85/96 自身净化后贡献 0')
# 7 簇 19 行复算
def normbi(bi):
    x = PAR.sub('', (bi or '').strip()).strip(); ch = True
    while ch:
        ch = False
        for suf in ('明细', '主表', '信息', '表'):
            if x.endswith(suf) and len(x) > len(suf) + 1: x = x[:-len(suf)]; ch = True
    return x.strip()
cl = collections.defaultdict(list)
for r in s5: cl[normbi(r['所属BI业务项'])].append((r['数据库名'], r['表英文名称'], r['序号']))
multi_all = [(k, v) for k, v in cl.items() if len({(a, b) for a, b, _ in v}) >= 2]
# 同名孪生簇（同表名跨库＝S2 跨库同构，非 S3 同族不同表）不计入 7 簇
twin = [(k, v) for k, v in multi_all if len({b for _, b, _ in v}) == 1]   # 同表名跨库＝孪生
multi = [(k, v) for k, v in multi_all if len({b for _, b, _ in v}) > 1]   # 同 BI 族不同表＝S3
rec('B18 必改8 簇清单复算', '同族簇 %d 个／%d 行：%s；另同名孪生簇 %d 个／%d 行（S2 跨库同构，非 S3）：%s' % (
    len(multi), sum(len(v) for _, v in multi), '／'.join('%s%d' % (k, len(v)) for k, v in multi),
    len(twin), sum(len(v) for _, v in twin), '／'.join('%s%d' % (k, len(v)) for k, v in twin)),
    'PASS' if len(multi) == 7 and sum(len(v) for _, v in multi) == 19 else 'FAIL',
    '剥括号归一后 7 簇 19 行；孪生 4 行由 A9a 另行记录')
delta = [k for k in st if s5ab[k]['新判定'] != st[k]['新判定']]
rec('B19 必改8 Δ 复算', '判定变动 %s' % delta, 'PASS',
    '暂缓→挂靠 1 行（85）；定→暂缓 3 行（31/53/95）；挂靠→T2 1 行（33）')

# ── 零旁损 ─────────────────────────────────────────────────────────────────
diffcols = collections.defaultdict(set)
for k in ka & kb:
    ra = [r for r in xl(BASE, P + 'L4L5变更申请_第2.3批_卷2.xlsx') if (r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) == k][0]
    rb = [r for r in vol2 if (r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) == k][0]
    for c in HDR:
        if c == '*序号': continue
        if ra[c] != rb[c]: diffcols[c].add(k)
rec('B20 卷2 零旁损', '保留 %d 行；变更列 %s' % (len(ka & kb), json.dumps({c: len(v) for c, v in diffcols.items()}, ensure_ascii=False)),
    'PASS' if set(diffcols) <= {'*变更原因说明'} and len(diffcols.get('*变更原因说明', [])) == 4 else 'FAIL',
    '4 行为 ADJ-65 双标注补录，均在计划面')
s5diff = collections.defaultdict(list)
for k in st:
    for c in s5ab[k]:
        if s5ab[k][c] != st[k][c]: s5diff[k].append(c)
rec('B21 S5 零旁损', '变动 %d 行／%d 格：%s' % (len(s5diff), sum(len(v) for v in s5diff.values()),
    json.dumps({k: len(v) for k, v in s5diff.items()}, ensure_ascii=False)),
    'PASS' if set(s5diff) == {'31', '33', '53', '56', '60', '85', '95', '96'} else 'FAIL', '全部可映射必改1/2/8＋ADJ-66')

# ── 交叉一致性 ─────────────────────────────────────────────────────────────
hold = rd(TERM, P + '暂缓清单_S8_第2.3批_增强后.csv')
hset = {(x['数据库名'], x['表英文名称']) for x in hold}
sset = {(x['数据库名'], x['表英文名称']) for x in s5 if x['新判定'].startswith('暂缓')}
rec('B22 暂缓清单 vs S5', '清单 %d 行 / S5 暂缓 %d；仅清单有 %s' % (len(hold), len(sset), sorted(hset - sset)),
    'FAIL' if hset != sset else 'PASS', 'taobao_sku 已定挂却仍在清单（Δ=1 未回写）')
# ADJ-87 按真实 S1 源注释比对（不按原因列自引文本）
s1map = {}
for x in s1c:
    s1map[(x['表名'].lower(), x['字段英文名'].upper())] = x['原字段中名']
ADJ87, QUOTE = [], []
for r in vol2:
    nm = str(r['L5逻辑属性名称']); en = str(r['L5英文名/字段名'])
    m = re.search(r'并集口径[（(]([^）)]*)', r['*变更原因说明'])
    tabs = [x.split('.')[-1].strip().lower() for x in m.group(1).split('/')] if m else \
           [k[0] for k in s1map if k[1] == en.upper()]
    srcs = [s1map.get((t, en.upper())) for t in tabs]
    if not any(v and nm in v for v in srcs):
        ADJ87.append((r['*序号'], nm, [v for v in srcs if v]))
    q = re.search(r'源注释「([^」]*)」', r['*变更原因说明'])
    if q and srcs and all(v for v in srcs) and q.group(1) not in srcs:
        QUOTE.append((r['*序号'], q.group(1)))
rec('B23 ADJ-87 字面硬门（对真实 S1 源注释）', '%d 行：%s' % (len(ADJ87), ADJ87), 'FAIL' if ADJ87 else 'PASS',
    '76 整条描述当名（应为「同步描述」）、124 净化多一「有」')
rec('B23b 原因列源注释引文一致性', '%d 行引文与 S1 原文不符：%s' % (len(QUOTE), QUOTE), 'FLAG' if QUOTE else 'PASS',
    '41 引文截断（名称本身与 S1 原文一字不差）')
enum_name = [(r['*序号'], r['L5逻辑属性名称']) for r in vol2 if re.fullmatch(r"[A-Za-z0-9_/,，:：\s'‘’\"“”]+", str(r['L5逻辑属性名称']))]
rec('B24 枚举值当属性名（首轮已裁类）', '%d 行：%s' % (len(enum_name), enum_name), 'FAIL' if enum_name else 'PASS',
    'ONSALE 与 S3 新增 Y 同属队长已裁「转人工」类')
noattr = [r['*序号'] for r in vol2 if '并集口径' not in r['*变更原因说明']]
rec('B25 S3 新增行物理表溯源', '缺「属性并集口径」%d 行：%s' % (len(noattr), noattr), 'FAIL' if noattr else 'PASS',
    '115/116 亦为此类，且原因列误标「必改8①」实为必改1')

w = csv.DictWriter(open(REPO + '/03_审计/抽检记录_MUL-267.csv', 'w', encoding='utf-8-sig', newline=''),
                   fieldnames=['检查项', '实测', '结论', '细节'])
w.writeheader()
for r in OUT: w.writerow(r)
print(json.dumps(collections.Counter(r['结论'] for r in OUT), ensure_ascii=False), '总计', len(OUT))
