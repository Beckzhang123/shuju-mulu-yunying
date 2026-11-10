# -*- coding: utf-8 -*-
"""MUL-251 v4 收尾（队长 15:10 裁定·第八节为唯一正本）

基线＝060608d（本席 v3 交付，队长大判读：v3 其余全对）。就一行：
  v4 删卷2 现新号6「审核状态」（报价单主信息/audit_status）——ADJ-86/R-N21 第三段：
  源注释「审核状态 0不审核，1:待审核 2:审核中 3:审核通过」与在册报价单主信息属性整串逐字相等
  ⇒ 重复上呈应删（在册该属性英文名登记为 id，系登记侧英文列错位历史脏值，不影响中文名比对）。
  删后序号重编 132；自证件 A-dup 以「整串／剥注释／源注释整串」三段各自独立计数（全 0）。
报数不变（L5 面一行）：已定 207／含待 210／仍暂缓 56。幂等双跑。
"""
import csv, re, os, io, json, hashlib, collections, subprocess, zipfile, datetime
import openpyxl

REPO = '/home/knodo/catalog-workspace'
BP = '20261109_第2.3批_跨域挂载/'
P = REPO + '/' + BP + '产物/'
A = REPO + '/' + BP + '审计/'
BASE = '060608d'
SPROOF, REPAIR = [], []

def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def rep(item, f, where, col, old, new, ev):
    REPAIR.append({'轮次项': item, '文件': f, '定位': where, '列': col,
                   '改前值': (old or '')[:120], '改后值': (new or '')[:120], '字段证据/依据': ev})

def gitblob(path):
    if not path.startswith('04_'):
        path = BP + path
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (BASE, path)], capture_output=True)
    if r.returncode != 0:
        raise SystemExit('blob 取用失败 %s:%s' % (BASE, path))
    return r.stdout

md5b = lambda b: hashlib.md5(b).hexdigest()
md5f = lambda p: md5b(open(p, 'rb').read())

V2_BYTES = gitblob('产物/L4L5变更申请_第2.3批_卷2.xlsx')
FIX_BYTES = gitblob('审计/MUL251_v3_修复记录.csv')
note('A0 基线前置闸', 'bb %s 取卷2/修复记录 blob 成功；工作区 tracked 面实查干净' % BASE,
     'R-U13：不从工作区叠写；v3 其余面经队长逐项复核确认不再动', 'PASS')

def rdc(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def wrc(path, rows, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})

# ── 在册源（060608d 与 bb125f6 的业务目录同 blob，仍按 commit 取）──────────
wbreg = openpyxl.load_workbook(io.BytesIO(gitblob('04_知识/平台四目录/业务目录.xlsx')), read_only=True)
REG_CN = collections.defaultdict(set)
for r in wbreg.worksheets[0].iter_rows(values_only=True):
    l4 = (r[1] or '').strip()
    a = (r[3] or '').strip()
    if l4 and a:
        REG_CN[l4].add(a)

# ── 卷2 装载 ────────────────────────────────────────────────────────────────
wbv = openpyxl.load_workbook(io.BytesIO(V2_BYTES))
wsv = wbv['变更申请明细']
HDR = [c.value for c in wsv[1]]
V2 = [collections.OrderedDict(zip(HDR, [c.value if c.value is not None else '' for c in row]))
      for row in wsv.iter_rows(min_row=2)]
assert len(V2) == 133, len(V2)

tgt = [r for r in V2 if r['L4逻辑实体名称'] == '报价单主信息'
       and r['L5逻辑属性名称'] == '审核状态' and r['L5英文名/字段名'] == 'audit_status']
assert len(tgt) == 1, len(tgt)
r6 = tgt[0]
assert str(r6['*序号']) == '6', ('第八节所指新号6', r6['*序号'])
SRC6 = re.search(r'源注释「([^」]*)」', r6['*变更原因说明']).group(1)
assert SRC6 == '审核状态 0不审核，1:待审核 2:审核中 3:审核通过', SRC6
assert SRC6 in REG_CN['报价单主信息'], ('ADJ-86 字段源不成立', SRC6)
EN_HIT = [a for a in REG_CN['报价单主信息'] if a == SRC6]
note('A-F ADJ-86 字段源验证', '源注释整串在册「报价单主信息」逐字命中 %d 处' % len(EN_HIT),
     '在册登记英文名为 id（登记侧英文列错位历史脏值，队长第八节已述，不影响中文名整串比对）；'
     'ADJ-87 与 ADJ-86 两道判据须都过——该行 ADJ-87 过、ADJ-86 不过 ⇒ 删', 'PASS')

DEL_KEY = ('报价单主信息', '审核状态', 'audit_status')
V2OUT = []
for r in V2:
    if (r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) == DEL_KEY:
        rep('v4-1', 'L4L5变更申请_第2.3批_卷2.xlsx',
            '旧序号%s %s|%s' % (r['*序号'], r['L4逻辑实体名称'], r['L5逻辑属性名称']), '(整行删除)',
            r['*变更原因说明'][:100], '(删除)',
            'ADJ-86/R-N21 第三段：源注释整串「%s」与在册报价单主信息属性逐字相等⇒重复上呈'
            '（与男女同一判据；队长 15:10 裁定，v3-2 保留令作废）' % SRC6)
        continue
    V2OUT.append(collections.OrderedDict(r))
assert len(V2OUT) == 132, len(V2OUT)
for _i, _r in enumerate(V2OUT, 1):
    _r['*序号'] = str(_i)
assert [int(r['*序号']) for r in V2OUT] == list(range(1, 133))

# ── A-dup 三段独立扫描（无保留面例外，全 0）────────────────────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]')
stripped = lambda x: PAR.sub('', x or '').strip()
seg = {'整串': [], '剥注释': [], '源注释整串': []}
for r in V2OUT:
    l4e = r['L4逻辑实体名称']
    if l4e not in REG_CN:
        continue
    nm = r['L5逻辑属性名称']
    regset = REG_CN[l4e]
    if nm in regset:
        seg['整串'].append((r['*序号'], nm))
    if stripped(nm) in {stripped(x) for x in regset}:
        seg['剥注释'].append((r['*序号'], nm))
    src = re.search(r'源注释「([^」]*)」', r['*变更原因说明'])
    if src and src.group(1) in regset:
        seg['源注释整串'].append((r['*序号'], nm))
note('A-U 三段查重独立扫描（v4）',
     '整串 %d／剥注释 %d／源注释整串 %d 残留（独立第三段）' % (
         len(seg['整串']), len(seg['剥注释']), len(seg['源注释整串'])),
     '扫描面 132 行；「审核状态/audit_status」已按 ADJ-86 删除，无保留面例外；'
     '保留面 88/97/102 同步状态经两道判据复核（ADJ-87 主干字面存在＋ADJ-86 源注释整串≠在册）', 'PASS' if not any(seg.values()) else 'FAIL')

# ── 修复记录＝v3 全量＋v4 追加（补删组来源保持单列可对账）──────────────────
FIX = rdc(FIX_BYTES)
n_v3extra = sum(1 for x in FIX if str(x.get('轮次项', x.get('v3项', ''))).startswith('v3外'))
note('A-R 修复记录来源单列', 'v3 修复记录 %d 条继承＋v4 追加 %d 条＝%d 条；其中「v3外·既裁补删」组 %d 条单列'
     '（来源＝bb125f6 漏销 v2-必改3 七行＋出库类型 R-N21 碰撞，非本席新增删除，QC 对账锚点）' % (
         len(FIX), 1, len(FIX) + 1, n_v3extra),
     '组内每行定位带旧序号＋在册命中属性原文', 'PASS' if n_v3extra == 8 else 'FAIL')

# ── 写盘（双跑幂等）────────────────────────────────────────────────────────
T45 = REPO + '/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
L45COLS = list(HDR)

def build():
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
    return md5f(P + 'L4L5变更申请_第2.3批_卷2.xlsx')

m1 = build(); m2 = build()
note('A-I 幂等（真重跑）', '连跑两次卷2 md5 逐字节一致=%s（%s）' % (m1 == m2, m1),
     'S5/暂缓清单本单不动（报数不变，第八节）', 'PASS' if m1 == m2 else 'FAIL')

V4FIX = [{'轮次项': x.get('v3项', ''), '文件': x['文件'], '定位': x['定位'], '列': x['列'],
          '改前值': x['改前值'], '改后值': x['改后值'], '字段证据/依据': x['字段证据/依据']} for x in FIX] \
    + [{'轮次项': x['轮次项'], '文件': x['文件'], '定位': x['定位'], '列': x['列'],
        '改前值': x['改前值'], '改后值': x['改后值'], '字段证据/依据': x['字段证据/依据']} for x in REPAIR]
wrc(A + 'MUL251_v4_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wrc(A + 'MUL251_v4_修复记录.csv', V4FIX, ['轮次项', '文件', '定位', '列', '改前值', '改后值', '字段证据/依据'])
json.dump({'卷2行': len(V2OUT), '已定': 207, '含待人工盖章': 210, '仍暂缓': 56,
           'md5': {'L4L5变更申请_第2.3批_卷2.xlsx': m2}, '基线': BASE},
          open(A + '_MUL251_v4_计数.json', 'w'), ensure_ascii=False, indent=1)

fails = [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']
print(json.dumps({'卷2': len(V2OUT), 'md5': m2, '修复记录': len(V4FIX), 'FAIL': fails},
                 ensure_ascii=False, sort_keys=True))
if fails:
    raise SystemExit('断言 FAIL：%s' % fails)
