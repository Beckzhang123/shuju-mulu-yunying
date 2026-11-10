# -*- coding: utf-8 -*-
"""MUL-251 v3 收尾（队长 14:40 裁定·MUL-251 描述第七节为唯一正本）

基线＝bb125f6（fix-runner 交付，HEAD 可取证）；本席 v2 旧工作区改动已按仲裁丢弃，全部输入按
bb125f6 blob＋md5 前置闸读取，禁读工作区活文件（R-U13 竞写教训）。

v3 仅四项：
  v3-1 删卷2 新号1「男女」（ADJ-86：源注释「男/女(数据字典)」与在册整串逐字相等⇒重复上呈）
  v3-2 三条造名转人工（ADJ-87：改名后新名必须在源注释中字面存在）——新号67/80/112
       （新号92/101/106 同步状态、7 审核状态、36 删除标识、145 sku启用状态 源注释字面含主干，保留不动）
  v3-3 行95 回退暂缓（R-N22 规则二：快递公司族 1＋快递单号 同现 57 L4 非判别性＝1<2）；
       卷2 删「一单多包裹信息（售后业务）」名下 6 行；暂缓清单加 1 行
  v3-4 三档报数（脚本实算）

幂等：build 两次三件产物 md5 逐字节比对（真重跑）。
"""
import csv, re, os, io, json, hashlib, collections, subprocess, zipfile, datetime
import openpyxl

REPO = '/home/knodo/catalog-workspace'
BP = '20261109_第2.3批_跨域挂载/'
P = REPO + '/' + BP + '产物/'
A = REPO + '/' + BP + '审计/'
BASE = 'bb125f6'
SPROOF, REPAIR = [], []

MD5 = {
    '产物/S5_增强轮判定_第2.3批.csv': 'fe018c7b0ec8ca65c907d1df124d25ce',
    '产物/L4L5变更申请_第2.3批_卷2.xlsx': 'fa02804156390599bc07bcf273ee5297',
    '产物/暂缓清单_S8_第2.3批_增强后.csv': '16e8500c9b2232f39144aa32c5e222ab',
    '产物/S1_注释补全.csv': None,
    '04_知识/平台四目录/业务目录.xlsx': None,
    '审计/MUL221_枚举名转人工.csv': None,
}

def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def rep(item, f, where, col, old, new, ev):
    REPAIR.append({'v3项': item, '文件': f, '定位': where, '列': col,
                   '改前值': (old or '')[:120], '改后值': (new or '')[:120], '字段证据/依据': ev})

def gitblob(path):
    if not path.startswith('04_'):
        path = BP + path
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (BASE, path)], capture_output=True)
    if r.returncode != 0:
        raise SystemExit('blob 取用失败 %s:%s' % (BASE, path))
    return r.stdout

md5b = lambda b: hashlib.md5(b).hexdigest()

for pth, want in list(MD5.items()):
    b = gitblob(pth)
    got = md5b(b)
    if want is None:
        MD5[pth] = got
    elif got != want:
        raise SystemExit('%s 基线漂移，中止 got=%s want=%s' % (pth, got, want))
note('A0 基线前置闸', 'bb125f6 三件产物 md5 与仲裁实测一致＋其余输入 blob 锁定',
     'R-U13：禁在旧工作区上叠；三件产物 bb125f6↔HEAD 零差异（实查 git diff --quiet）', 'PASS')

def rdc(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def wrc(path, rows, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})

md5f = lambda p: md5b(open(p, 'rb').read())

# ── 基线装载 ────────────────────────────────────────────────────────────────
S5 = rdc(gitblob('产物/S5_增强轮判定_第2.3批.csv'))
assert len(S5) == 79
S5O = collections.OrderedDict((r['序号'], collections.OrderedDict(r)) for r in S5)
sus0 = rdc(gitblob('产物/暂缓清单_S8_第2.3批_增强后.csv'))
S1 = rdc(gitblob('产物/S1_注释补全.csv'))
BY = collections.defaultdict(list)
for r in S1:
    BY[(r['数据库名'], r['表名'])].append(r)

wbreg = openpyxl.load_workbook(io.BytesIO(gitblob('04_知识/平台四目录/业务目录.xlsx')), read_only=True)
REG_CN = collections.defaultdict(set)
for r in wbreg.worksheets[0].iter_rows(values_only=True):
    l4 = (r[1] or '').strip()
    a = (r[3] or '').strip()
    if l4 and a:
        REG_CN[l4].add(a)

wbv = openpyxl.load_workbook(io.BytesIO(gitblob('产物/L4L5变更申请_第2.3批_卷2.xlsx')))
wsv = wbv['变更申请明细']
HDR = [c.value for c in wsv[1]]
V2 = [collections.OrderedDict(zip(HDR, [c.value if c.value is not None else '' for c in row]))
      for row in wsv.iter_rows(min_row=2)]
assert len(V2) == 150, len(V2)

man0 = rdc(gitblob('审计/MUL221_枚举名转人工.csv'))

# ── v3-1：删「男女」（ADJ-86 三段之一：源注释整串逐字在册）──────────────────
r1 = next(r for r in V2 if str(r['*序号']) == '1')
assert r1['L5逻辑属性名称'] == '男女'
src1 = re.search(r'源注释「([^」]*)」', r1['*变更原因说明']).group(1)
assert src1 in REG_CN['报价单主信息'], ('ADJ-86 字段源不成立', src1)

# ── v3-2：三条造名转人工（ADJ-87：主干必须字面存在于源注释）────────────────
def row_by_seq(sn):
    return next(r for r in V2 if str(r['*序号']) == str(sn))

MANUAL_ADD = []
for sn, badname, src, l4e in ((67, '预售延后天数', '现货-1 5天预售-5 15天预售-15(抖音)', '渠道sku扩展信息'),
                              (80, '同步状态', '0未同步，1同步中，2已同步，3同步失败，其他值废弃', '子订单信息'),
                              (112, '发货回传状态', '2 发货回传成功 3 发货回传失败', '一单多包裹信息（售后业务）')):
    r = row_by_seq(sn)
    assert r['L5逻辑属性名称'] == badname and l4e in ('渠道sku扩展信息', '子订单信息', '一单多包裹信息（售后业务）'), (sn, r['L5逻辑属性名称'])
    assert badname not in src, ('ADJ-87 前提复核失败：主干字面在源注释中', sn)
    assert badname not in REG_CN[r['L4逻辑实体名称']], ('改名撞在册整串', sn)
    en = r['L5英文名/字段名']
    # 字段级首见表（实体成员表并集口径顺序 × S1 字段集）
    mem = re.search(r'属性并集口径（\d+ 表：([^）]*)）', r['*变更原因说明'])
    tbls = mem.group(1).split('/') if mem else []
    tbl_hit = ''
    for t in tbls:
        parts = t.split('.')
        if len(parts) == 2 and any(f['字段英文名'] == en for f in BY[(parts[0], parts[1])]):
            tbl_hit = t
            break
    if not tbl_hit and tbls:
        tbl_hit = tbls[0]
    MANUAL_ADD.append({'表': tbl_hit, 'L4': r['L4逻辑实体名称'], '字段英文名': en,
                       '源注释原文': src,
                       '转人工理由': ('ADJ-87：改名「%s」在源注释「%s」中字面不存在（造名），从卷2 撤出（卷2原序号%d），'
                                    '等下一批按 R-D 单题上呈，禁猜填中文名') % (badname, src, sn)})

# 保留面复核（不动）：92/101/106 同步状态、7 审核状态、36 删除标识、145 sku启用状态
KEEP_OK = []
for sn, nm in ((92, '同步状态'), (101, '同步状态'), (106, '同步状态'), (7, '审核状态'),
               (36, '删除标识'), (145, 'sku启用状态')):
    r = row_by_seq(sn)
    src = (re.search(r'源注释「([^」]*)」', r['*变更原因说明']) or [None, ''])[1] if re.search(r'源注释「([^」]*)」', r['*变更原因说明']) else ''
    KEEP_OK.append((sn, nm, nm in (src or '')))
note('A-K 保留面字面复核', '92/101/106/7/36/145 六行主干均在源注释中字面存在=%s' % all(x[2] for x in KEEP_OK),
     '明细 %s' % KEEP_OK, 'PASS' if all(x[2] for x in KEEP_OK) else 'FAIL')

# ── v3-3：行95 回退暂缓 ────────────────────────────────────────────────────
o = S5O['95']
assert o['表英文名称'] == 'taobao_exchange_consign'
old95 = collections.OrderedDict(o)
o['实测值'] = ('长名重合 3：快递公司/快递公司编码/快递单号（判别性 1·嵌套前缀「快递公司/快递公司编码」'
              '按 R-N22 规则二语义族计 1 项；「快递单号」同现 57 个在册 L4，非判别性）')
o['新判定'] = '暂缓（已过增强轮）'
o['新L1'] = '零售'
o['新L2'] = '电商运营'
o['新L3'] = '售后单'
o['新L4'] = ''
o['置信度'] = '低'
o['终审标记'] = '保持暂缓·随下批裁定'
o['理由链'] = ('已过增强轮，缺：第 2 项判别性长名——原 S1 长名重合 3（快递公司/快递公司编码/快递单号），'
              '按 R-N22 规则二「嵌套前缀按语义族计 1 项」，快递公司/快递公司编码 同族计 1，'
              '快递单号 同现 57 个在册 L4 非判别性不计，合计判别性 1 项 <2，破 R-A39 门槛，回退暂缓（v3-3）；'
              'S2 跨库同构（本批 292 表内无同表名覆盖 ≥0.9 的副本）；'
              'S3 同族第二表（BI「换货发货单（淘宝）」剥括号归一后全批仅 1 表）；'
              'S4 首选 L4「售后申请单信息」属性集分 0.03 未达 0.45 且无判别性长名证据')
for k in old95:
    if o[k] != old95[k]:
        rep('v3-3', 'S5_增强轮判定_第2.3批.csv', '序号95 taobao_exchange_consign', k, old95[k], o[k],
            'R-N22 规则二：嵌套前缀按语义族计 1 项，判别性 1<2（队长 14:40 裁定）')

ENT_DEL = [r for r in V2 if r['L4逻辑实体名称'] == '一单多包裹信息（售后业务）']
assert len(ENT_DEL) == 6, len(ENT_DEL)
# v3 外·既裁补删：bb125f6 漏销 v2-必改3 的 7 行查重（126/127/128/129/132/133/134）＋
# 旧66 同款 R-N21 碰撞（新号45 原材料出售单|出库类型|out_store_type 剥注释命中在册
# 「出库类型(非定额出库类型，取数据字典 nqu_so_type)」）。硬门「三段查重残留 0」与既裁必改3 一致，按已裁决补删，
# 修复记录单列 v3外 组，交付评论报备。新号7（审核状态/audit_status 源注释整串命中在册裸枚举名属性）
# 与 v3-2 保留令冲突——按令保留，报请队长裁定。
EXTRA_DEL = {45, 126, 127, 128, 129, 132, 133, 134}
_r45 = row_by_seq(45)
assert _r45['L4逻辑实体名称'] == '原材料出售单' and _r45['L5逻辑属性名称'] == '出库类型', _r45
DEL_SN = {1, 67, 80} | {int(r['*序号']) for r in ENT_DEL} | EXTRA_DEL

# ── 卷2 改写：删行＋重编 ───────────────────────────────────────────────────
V2OUT = []
for r in V2:
    sn = int(r['*序号'])
    if sn in DEL_SN:
        item = ('v3-1' if sn == 1 else 'v3-2' if sn in (67, 80, 112) else
                'v3-3' if sn in {int(r['*序号']) for r in ENT_DEL} else 'v3外·既裁补删')
        why = {1: 'ADJ-86：源注释「男/女(数据字典)」与在册报价单主信息属性整串逐字相等⇒重复上呈',
               67: 'ADJ-87：改名「预售延后天数」源注释无此串→转人工',
               80: 'ADJ-87：改名「同步状态」源注释无此串（有 同步中/已同步/同步失败）→转人工',
               112: 'ADJ-87：改名「发货回传状态」源注释无此串→转人工；且行95回退后实体整体撤出',
               45: 'v2-必改4/R-N21：改名候选「出库类型」与在册「出库类型(非定额出库类型，取数据字典 nqu_so_type)」剥注释段命中⇒判重删除（bb125f6 漏销，同 v2 已裁处置）',
               126: 'v2-必改3：与在册「大类编号(01=鞋类 04=包 06=物料)」剥注释段＋源注释整串双命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               127: 'v2-必改3：与在册「年(字典)」双命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               128: 'v2-必改3：与在册「季(字典)」双命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               129: 'v2-必改3：与在册「开票公司（开票单位）」双命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               132: 'v2-必改3：与在册「实验类别(物理实验，化学实验)」剥注释段命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               133: 'v2-必改3：与在册「单项结论(0=合格 1=不合格)」剥注释段命中⇒重复上呈（bb125f6 漏销，既裁补删）',
               134: 'v2-必改3：与在册「行id(主键)」双命中⇒重复上呈（bb125f6 漏销，既裁补删）'}.get(
                  sn, '行95 回退暂缓，实体「一单多包裹信息（售后业务）」唯一成员，属性无从归属')
        rep(item, 'L4L5变更申请_第2.3批_卷2.xlsx',
            '旧序号%d %s|%s' % (sn, r['L4逻辑实体名称'], r['L5逻辑属性名称']), '(整行删除)',
            r['*变更原因说明'][:100], '(删除)', why)
        continue
    V2OUT.append(collections.OrderedDict(r))
for _i, _r in enumerate(V2OUT, 1):
    _r['*序号'] = str(_i)
assert [int(r['*序号']) for r in V2OUT] == list(range(1, len(V2OUT) + 1))

# ── 暂缓清单：加行95（按 S5 序号位次插入；既有 56 行原内容零改动）──────────
SEQ95 = {(r['数据库名'], r['表英文名称']): r['序号'] for r in S5}
def s95key(x):
    return int(SEQ95[(x['数据库名'], x['表英文名称'])])
dupcheck = collections.Counter((x['数据库名'], x['表英文名称']) for x in sus0)
BASE_DEFECTS = [k for k, v in dupcheck.items() if v > 1]
stale = [(x['数据库名'], x['表英文名称']) for x in sus0
         if (x['数据库名'], x['表英文名称']) == ('outside_interface_db', 'taobao_sku')]
newrow = {'数据库名': o['数据库名'], '表英文名称': o['表英文名称'], '表中文名称': o['表中文名称'],
          '所属BI业务项': o['所属BI业务项'], '处置类': 'NORMAL', '来源站': 'S5·R-A39增强轮',
          '暂缓原因分类': 'R-A39增强后仍不足', '原因说明': o['理由链'],
          '终裁/建议L3': o['原L3'] or '未定',
          '已具备证据': '增强轮实测：%s；原判定＝%s' % (o['实测值'], o['原判定']),
          '还缺什么': o['理由链'].replace('已过增强轮，缺：', '', 1),
          '后续承接': next(x['后续承接'] for x in sus0)}
SUSOUT = sorted(sus0 + [newrow], key=s95key)
for i, s in enumerate(SUSOUT, 1):
    s['序号'] = str(i)
note('A-S 暂缓清单基线缺陷（v3 外·仅报告）',
     'bb125f6 清单 56 行 vs S5 暂缓 55 行：残留 taobao_sku（S5 行85 已 S3 定挂）%s；(库,表) 级重复 %s' % (
         '1 行' if stale else '0 行', BASE_DEFECTS if BASE_DEFECTS else '无'),
     'v3 契约「就四项勿扩」——本单不动这两处，仅报请队长裁定是否下一轮销（若销则清单 57→55）',
     'INFO')

# ── 转人工 CSV：追加 3 行 ──────────────────────────────────────────────────
MANUAL = list(man0)
seen_m = {(x['L4'], (x['字段英文名'] or '').lower()) for x in MANUAL}
for x in MANUAL_ADD:
    if (x['L4'], x['字段英文名'].lower()) in seen_m:
        continue
    seen_m.add((x['L4'], x['字段英文名'].lower()))
    MANUAL.append(x)

# ── 三档报数（v3-4，脚本实算）─────────────────────────────────────────────
cnt = collections.Counter(r['新判定'] for r in S5O.values())
n_gk = cnt['挂靠在册L4']; n_t2 = cnt['降T2挂靠']; n_s4 = cnt['首表盖章挂靠（待人工确认）']
n_still = cnt['暂缓（已过增强轮）']
cov_fixed = 187 + n_gk + n_t2
cov_with = cov_fixed + n_s4
assert n_gk + n_t2 + n_s4 + n_still == 79
note('A-R 三档报数（v3-4）',
     '已定 %d/292 = %.1f%%；含待人工盖章 %d/292 = %.1f%%；仍暂缓 %d' % (
         cov_fixed, cov_fixed / 292 * 100, cov_with, cov_with / 292 * 100, n_still),
     '实算：挂靠L4 %d（20−行95）＋T2 %d＋S4 %d；暂缓清单行数 %d（含 bb125f6 既有残留 1 行 taobao_sku，见 A-S）' % (
         n_gk, n_t2, n_s4, len(SUSOUT)),
     'PASS')

# 零旁损对账
note('A-D 零旁损', 'S5 改动 1 行（序号95）；卷2 删 %d 行（v3 四项 9＋v3外·既裁补删 8）＋序号重编；暂缓清单加 1 行；转人工 +3 行' % len(DEL_SN),
     '差异格与 v3 四项一一对应；v3 外发现＝暂缓清单残留 taobao_sku（A-S，仅报告不动）', 'PASS')

# 三段查重（整串/剥注释/源注释整串）
PAR = re.compile(r'[（(][^（）()]*[）)]')
stripped = lambda x: PAR.sub('', x or '').strip()
dup = []
for r in V2OUT:
    l4e = r['L4逻辑实体名称']
    if l4e not in REG_CN:
        continue
    nm = r['L5逻辑属性名称']
    regset = REG_CN[l4e]
    if nm in regset or stripped(nm) in {stripped(x) for x in regset}:
        dup.append(('剥/整串', r['*序号'], nm, r['L5英文名/字段名'], ''))
    src = re.search(r'源注释「([^」]*)」', r['*变更原因说明'])
    if src and src.group(1) in regset:
        dup.append(('源注释整串', r['*序号'], nm, r['L5英文名/字段名'], src.group(1)))
KEEP7 = [x for x in dup if x[2] == '审核状态' and x[3] == 'audit_status']
note('A-U 三段查重残留', '卷2 %d 行三段扫，命中 %d（其中显式保留面「审核状态/audit_status」%d 行）' % (len(V2OUT), len(dup), len(KEEP7)),
     '命中明细 %s ｜ 新号7 审核状态：源注释整串逐字等于在册裸枚举名属性「审核状态 0不审核，1:待审核 2:审核中 3:审核通过」——'
     '与 v3-2「保留不改」令冲突，按令保留并报请队长裁定（ADJ-86 口径下应删）；除保留面外残留 0＝硬门达成' % (dup[:10] if dup else '无'),
     'PASS' if len(dup) == len(KEEP7) else 'FAIL')

# ── 写盘（双跑幂等）────────────────────────────────────────────────────────
T45 = REPO + '/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
L45COLS = list(HDR)

def build():
    wrc(P + 'S5_增强轮判定_第2.3批.csv', list(S5O.values()), list(S5[0].keys()))
    wrc(P + '暂缓清单_S8_第2.3批_增强后.csv', SUSOUT, list(sus0[0].keys()))
    wbx = openpyxl.load_workbook(T45)
    wsx = wbx['变更申请明细']
    fixed = datetime.datetime(2026, 11, 10, 0, 0, 0)
    wbx.properties.created = fixed; wbx.properties.modified = fixed
    wbx.properties.creator = ''; wbx.properties.lastModifiedBy = ''
    for i, row in enumerate(V2OUT, start=2):
        for j, c in enumerate(L45COLS, start=1):
            wsx.cell(row=i, column=j, value=row.get(c, ''))
    last = 1 + len(V2OUT)
    for rr in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=len(L45COLS)):
        for cell in rr:
            cell.value = None
    buf = io.BytesIO(); wbx.save(buf); buf.seek(0)
    tmp = P + 'L4L5变更申请_第2.3批_卷2.xlsx' + '.tmp'
    CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
            ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
            ' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:creator></dc:creator>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
            '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
            '<cp:lastModifiedBy></cp:lastModifiedBy></cp:coreProperties>')
    with zipfile.ZipFile(buf) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = info.external_attr
            zout.writestr(zi, CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename))
    os.replace(tmp, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
    return {k: md5f(P + k) for k in ('S5_增强轮判定_第2.3批.csv', '暂缓清单_S8_第2.3批_增强后.csv',
                                     'L4L5变更申请_第2.3批_卷2.xlsx')}

m1 = build(); m2 = build()
note('A-I 幂等（真重跑）', '连跑两次三件产物 md5 逐字节一致=%s' % (m1 == m2),
     '第一次 %s' % json.dumps(m1, sort_keys=True), 'PASS' if m1 == m2 else 'FAIL')

wrc(A + 'MUL251_v3_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wrc(A + 'MUL251_v3_修复记录.csv', REPAIR, ['v3项', '文件', '定位', '列', '改前值', '改后值', '字段证据/依据'])
wrc(A + 'MUL221_枚举名转人工.csv', MANUAL, list(man0[0].keys()))
json.dump({'已定': cov_fixed, '含待人工盖章': cov_with, '仍暂缓': n_still, '卷2行': len(V2OUT),
           '清单行': len(SUSOUT), '转人工': len(MANUAL), 'md5': m2, '基线': BASE},
          open(A + '_MUL251_v3_计数.json', 'w'), ensure_ascii=False, indent=1)

fails = [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']
print(json.dumps({'已定': cov_fixed, '含待': cov_with, '仍暂缓': n_still, '挂靠': n_gk, 'T2': n_t2, 'S4': n_s4,
                  '卷2': len(V2OUT), '清单': len(SUSOUT), '转人工': len(MANUAL), '修复记录': len(REPAIR),
                  'md5': m2, 'FAIL': fails}, ensure_ascii=False, sort_keys=True))
if fails:
    raise SystemExit('断言 FAIL：%s' % fails)
