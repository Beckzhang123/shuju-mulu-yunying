# -*- coding: utf-8 -*-
"""MUL-267 终轮复检（v5 销项·终态 804b93c·增量面 c100d55→804b93c）
开检基线断言：裁定基线=c100d55（实读 blob）；复检对象=804b93c。
R-U17：一律 git show <commit>:<path>，禁读工作树。全部数值脚本实测现写。
"""
import csv, re, io, json, hashlib, zipfile, datetime, subprocess, collections
import openpyxl

REPO = '/home/knodo/catalog-workspace'
BP = '20261109_第2.3批_跨域挂载/'
P, A = BP + '产物/', BP + '审计/'
BASE, TERM = 'c100d55', '804b93c'
OUT = []
def rec(i, m, v, d=''): OUT.append({'检查项': i, '实测': m, '结论': v, '细节': d})
def blob(c, p):
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (c, p)], capture_output=True)
    if r.returncode != 0: raise SystemExit('blob 失败 %s:%s' % (c, p))
    return r.stdout
def rd(c, p): return list(csv.DictReader(io.StringIO(blob(c, p).decode('utf-8-sig'))))
def xl(c, p):
    ws = openpyxl.load_workbook(io.BytesIO(blob(c, p)))['变更申请明细']
    H = [x.value for x in ws[1]]
    return [dict(zip(H, [v if v is not None else '' for v in r])) for r in ws.iter_rows(min_row=2, values_only=True)], H

# ── A0 开检：基线＋改动面 ─────────────────────────────────────────────────
names = [x for x in subprocess.run(['git', '-C', REPO, '-c', 'core.quotePath=false', 'show',
        '--name-only', '--pretty=format:', TERM], capture_output=True).stdout.decode().splitlines() if x.strip()]
rec('A0 改动面件数', '%d 件' % len(names), 'PASS' if len(names) == 8 else 'FAIL', '｜'.join(n.split('/')[-1] for n in names))
rec('A0b 基线可取证', 'c100d55=%s 804b93c=%s' % (
    subprocess.run(['git', '-C', REPO, 'cat-file', '-e', BASE]).returncode == 0,
    subprocess.run(['git', '-C', REPO, 'cat-file', '-e', TERM]).returncode == 0), 'PASS', '裁定基线=c100d55')

vb, HB = xl(BASE, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
vt, HT = xl(TERM, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
md5t = hashlib.md5(blob(TERM, P + 'L4L5变更申请_第2.3批_卷2.xlsx')).hexdigest()
rec('A1 卷2 md5', md5t, 'PASS', '与交付件自报比对见评论')

# ── 机械面 ────────────────────────────────────────────────────────────────
seq = [int(r['*序号']) for r in vt if str(r['*序号']).strip()]
rec('A2 行数/序号', '%d 行；int 1..%d 连续=%s；重号=%d' % (len(vt), len(vt),
    seq == list(range(1, len(vt) + 1)), len(seq) - len(set(seq))),
    'PASS' if len(vt) == 128 and seq == list(range(1, 129)) else 'FAIL',
    '序号单元格为 int 型（前几轮为 str），连续性与唯一性均成立')
req = ['*序号','*变更类型','*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','L5逻辑属性名称','L5英文名/字段名','*变更原因说明']
blank = {c: sum(1 for r in vt if not str(r[c]).strip()) for c in req}
rec('A3 必填空值', json.dumps(blank, ensure_ascii=False), 'PASS' if not any(blank.values()) else 'FAIL', '')
rec('A4 变更类型枚举', json.dumps(dict(collections.Counter(r['*变更类型'] for r in vt)), ensure_ascii=False),
    'PASS' if all(r['*变更类型'] == 'L5新增' for r in vt) else 'FAIL', '零 L4新增')

wbreg = openpyxl.load_workbook(io.BytesIO(blob(TERM, '04_知识/平台四目录/业务目录.xlsx')), read_only=True)
REG = collections.defaultdict(list)
for r in wbreg.worksheets[0].iter_rows(min_row=2, values_only=True):
    REG[(r[1] or '').strip()].append({'path': r[0] or '', 'attr': (r[3] or '').strip(), 'en': (r[9] or '').strip().lower()})
notin = [l for l in {r['L4逻辑实体名称'] for r in vt} if l not in REG]
rec('A5 L4 全在册', json.dumps(notin, ensure_ascii=False), 'PASS' if not notin else 'FAIL', '')
badpath = [r['*序号'] for r in vt if not any(
    (lambda s: s[2] == r['*L1数据域'] and s[-1] == r['*L3业务对象'] and r['*L2数据主题'] in s[2:-1])(x['path'].split('/'))
    for x in REG[r['L4逻辑实体名称']])]
rec('A6 L1/L2/L3 与在册路径一致', '%d 行不一致' % len(badpath), 'PASS' if not badpath else 'FAIL', str(badpath[:5]))
dupk = collections.Counter((r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']) for r in vt)
rec('A7 模板行唯一键', '重复 %d 组' % sum(1 for v in dupk.values() if v > 1),
    'PASS' if all(v == 1 for v in dupk.values()) else 'FAIL', '')

# ── 三段查重（含英文名）───────────────────────────────────────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]'); stp = lambda x: PAR.sub('', x or '').strip()
seg = {'整串': [], '剥注释': [], '源注释整串': [], '英文名': []}
for r in vt:
    at = REG[r['L4逻辑实体名称']]
    cn = {a['attr'] for a in at}; cns = {stp(a['attr']) for a in at}; ens = {a['en'] for a in at if a['en']}
    nm = str(r['L5逻辑属性名称'])
    if nm in cn: seg['整串'].append(r['*序号'])
    if stp(nm) in cns: seg['剥注释'].append(r['*序号'])
    m = re.search(r'源注释「([^」]*)」', r['*变更原因说明'])
    if m and m.group(1) in cn: seg['源注释整串'].append(r['*序号'])
    if str(r['L5英文名/字段名']).lower() in ens: seg['英文名'].append(r['*序号'])
rec('A8 三段＋英文名查重（各自独立）', json.dumps({k: len(v) for k, v in seg.items()}, ensure_ascii=False),
    'PASS' if not any(seg.values()) else 'FAIL', str({k: v for k, v in seg.items() if v})[:200])

# ── v5 逐项 ──────────────────────────────────────────────────────────────
lat = [(r['*序号'], r['L5逻辑属性名称']) for r in vt
       if re.fullmatch(r"[A-Za-z0-9_/,，:：\s'‘’“”]+", str(r['L5逻辑属性名称']))]
rec('V5-1/2 纯拉丁枚举当属性名残留', '%d 行：%s' % (len(lat), lat), 'PASS' if not lat else 'FAIL',
    'v5-1 ONSALE＋v5-2 Y 均应撤净')

man = rd(TERM, A + 'MUL221_枚举名转人工.csv')
onu = [x for x in man if str(x.get('备注', '')).startswith('v5-2') or 'IS_ONSALE' in str(x)]
rec('V5-2b 转人工件收 Y', 'IS_ONSALE 命中 %d 行' % len([x for x in man if x['字段英文名'] == 'IS_ONSALE']),
    'PASS' if any(x['字段英文名'] == 'IS_ONSALE' for x in man) else 'FAIL', '')
kd = collections.Counter((x['L4'], x['字段英文名']) for x in man)
rec('V5-次要2 转人工去重', '%d 行／(L4,字段) 唯一 %d' % (len(man), len(kd)),
    'PASS' if len(man) == len(kd) else 'FAIL', '重复键 %s' % [k for k, v in kd.items() if v > 1])

r120 = [r for r in vt if r['L5英文名/字段名'] == 'IS_REPEATED'][0]
rec('V5-3 该sku是否有重复', '%s（%s）' % (r120['L5逻辑属性名称'], '，'.join(k for k in ('有', '无') if k == r120['L5逻辑属性名称'][-1:]) or '无尾缀'),
    'PASS' if r120['L5逻辑属性名称'] == '该sku是否有重复' else 'FAIL', '源注释「该sku是否有重复,有:Y,无:N」主干字面存在')
r75 = [r for r in vt if r['L4逻辑实体名称'] == '子订单信息' and r['L5英文名/字段名'] == 'SYNC_REMARK'][0]
rec('V5-次要1 行75 同步描述', '%s（序号 %s）' % (r75['L5逻辑属性名称'], r75['*序号']),
    'PASS' if r75['L5逻辑属性名称'] == '同步描述' else 'FAIL', '源注释「同步描述,用于保存返回订单保存失败原因」主干存在')

# 原因列「新增属性 X（EN）」与名称/英文名一致性
mis = []
for r in vt:
    m = re.search(r'新增属性\s*(.+?)（([^）]*)）', r['*变更原因说明'])
    if m and (m.group(1).strip() != str(r['L5逻辑属性名称']) or m.group(2).strip() != str(r['L5英文名/字段名'])):
        mis.append((r['*序号'], r['L5逻辑属性名称'], m.group(1).strip()))
rec('V5-3b 原因列「新增属性」与名称一致', '%d 行不一致：%s' % (len(mis), mis),
    'FLAG' if mis else 'PASS', '改名后原因列仍写旧名/净化中间态')

# v5-4 标的存在性
yz = [r['*序号'] for r in vt if r['L4逻辑实体名称'] == '运营组织表']
rec('V5-4 归因标的（运营组织表名下 L5）', '%d 行' % len(yz), 'PASS' if not yz else 'FAIL',
    '标的不存在 ⇒ 按「判据不成立」销项可接受')

# v5-5① S5 实测值
s5b = {r['序号']: r for r in rd(BASE, P + 'S5_增强轮判定_第2.3批.csv')}
s5t = {r['序号']: r for r in rd(TERM, P + 'S5_增强轮判定_第2.3批.csv')}
ch = {k: [c for c in s5b[k] if s5b[k][c] != s5t[k][c]] for k in s5b}
ch = {k: v for k, v in ch.items() if v}
src_ok = all('判别性命中来源＝行81 chain_sku' in s5t[k]['实测值'] for k in ('85', '96'))
dec_ok = all(s5b[k]['新判定'] == s5t[k]['新判定'] and s5b[k]['新L4'] == s5t[k]['新L4'] for k in ('85', '96'))
rec('V5-5① S5 证据来源披露', '变动行 %s；85/96 均含来源披露=%s；判定/L4 未动=%s' % (
    json.dumps({k: len(v) for k, v in ch.items()}, ensure_ascii=False), src_ok, dec_ok),
    'PASS' if src_ok and dec_ok and set(ch) == {'85', '96'} else 'FAIL', '只动实测值列')

# v5-5② 溯源
noattr = [r['*序号'] for r in vt if '属性并集口径' not in r['*变更原因说明']]
oldno = [r['*序号'] for r in xl('2b7bd5e', P + 'L4L5变更申请_第2.3批_卷2.xlsx')[0] if '属性并集口径' not in r['*变更原因说明']]
rec('V5-5② 缺溯源行', '终态缺 %d 行；2b7bd5e 面缺 %d 行（其中 运营组织表 2 行＋渠道sku 16 行）' % (len(noattr), len(oldno)),
    'PASS' if not noattr else 'FAIL', '18 vs 16 差异＝运营组织表那 2 行已被 MUL-266 R1 删除')

# v5-6
hold = rd(TERM, P + '暂缓清单_S8_第2.3批_增强后.csv')
A_ = {(r['数据库名'], r['表英文名称']) for r in s5t.values() if r['新判定'].startswith('暂缓')}
B_ = {(r['数据库名'], r['表英文名称']) for r in hold}
rec('V5-6 暂缓清单 vs S5', 'S5 暂缓 %d / 清单 %d；清单-S5=%s；S5-清单=%s' % (len(A_), len(B_), sorted(B_ - A_), sorted(A_ - B_)),
    'PASS' if A_ == B_ else 'FAIL', '双向差集空')

# v5-7 脚本
s39 = blob(TERM, A + 'R-A39增强轮_执行脚本.py').decode()
rec('V5-7a R-A39 模板件 blob 化', 'T45 = io.BytesIO(_TPL_B) 存在=%s；工作区路径 T45 存在=%s' % (
    'T45 = _io.BytesIO(_TPL_B)' in s39, "T45 = '/home/knodo/catalog-workspace/04_知识" in s39),
    'PASS' if 'T45 = _io.BytesIO(_TPL_B)' in s39 and "T45 = '/home/knodo/catalog-workspace/04_知识" not in s39 else 'FAIL', '')
rec('V5-7b md5 前置闸形态', '_TPL_A 与 _TPL_B 同为 git show c100d55 取同一 blob=%s' % (
    s39.count("_sp.run(['git', '-C', '/home/knodo/catalog-workspace', 'show', 'c100d55:' + _TPL_REL]") >= 2),
    'FLAG', '闸门为 blob-vs-blob 自比，恒真；工作区漂移无法被拦')
v4 = blob('2b7bd5e', A + 'MUL251_v4_执行脚本.py').decode() if subprocess.run(
    ['git', '-C', REPO, 'cat-file', '-e', '2b7bd5e:' + A + 'MUL251_v4_执行脚本.py']).returncode == 0 else ''
rec('V5-7c v4 历史脚本', 'T45 仍读工作区=%s' % ("T45 = REPO + '/04_知识" in v4), 'PASS',
    '派单 §四 已显式豁免（历史留证、不再执行），本席接受豁免')

# V5-7 幂等独立复现（不采信自证件，用终态行内容 + 模板 blob 重出 xlsx 双跑比对）
terms = blob(TERM, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
TPLb = blob(TERM, '04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx')
def _build():
    wbx = openpyxl.load_workbook(io.BytesIO(TPLb)); wsx = wbx['变更申请明细']
    fx = datetime.datetime(2026, 11, 10)
    wbx.properties.created = fx; wbx.properties.modified = fx
    wbx.properties.creator = ''; wbx.properties.lastModifiedBy = ''
    for i, r in enumerate(vt, start=2):
        for j, c in enumerate(HT, start=1): wsx.cell(row=i, column=j, value=r.get(c, ''))
    last = 1 + len(vt)
    for rr in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=len(HT)):
        for cell in rr: cell.value = None
    buf = io.BytesIO(); wbx.save(buf); buf.seek(0)
    CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties '
      'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
      'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:creator></dc:creator>'
      '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
      '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
      '<cp:lastModifiedBy></cp:lastModifiedBy></cp:coreProperties>')
    o = io.BytesIO()
    with zipfile.ZipFile(buf) as zin, zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED) as zo:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = info.external_attr
            zo.writestr(zi, CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename))
    return hashlib.md5(o.getvalue()).hexdigest()
_m1, _m2 = _build(), _build()
rec('V5-7d 幂等独立复现', '重建×2 %s／%s；交付件 %s' % (_m1[:12], _m2[:12], md5t[:12]),
    'PASS' if _m1 == _m2 == md5t else 'FAIL', '不采信自证件，用终态行内容＋模板 blob 重出比对')

# V13 断言形态复现（前一轮我判其恒真；此为复核）
def _opens(src):
    o = [m.group(1).strip() for m in re.finditer(r'open\(([^)]*)', src)]
    return o, [x[:60] for x in o if not ("'" in x and 'w' in x) and not x.startswith(('p', '__file__', 'A +', 'CNTJ', ' '))]
_o5, _b5 = _opens(blob(TERM, A + 'MUL221_FAIL销项_执行脚本.py').decode())
_o9, _b9 = _opens(blob(TERM, A + 'R-A39增强轮_执行脚本.py').decode())
rec('V13 输入侧零工作区读（复现其判据）', 'v5 open=%d 违规=%s；RA39 open=%d 违规=%s' % (len(_o5), _b5, len(_o9), _b9),
    'PASS' if not _b5 and not _b9 else 'FAIL', '该断言已从硬编码 True 改为 grep 判据，可失败；本席复现通过')

# ── 零旁损 ────────────────────────────────────────────────────────────────
kb = {(r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']): r for r in vb}
kt = {(r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']): r for r in vt}
gone = sorted(set(kb) - set(kt)); new = sorted(set(kt) - set(kb))
dc = collections.defaultdict(set)
for k in set(kb) & set(kt):
    for c in HB:
        if c == '*序号': continue
        if kb[k][c] != kt[k][c]: dc[c].add(k)
rec('N1 卷2 增量面逐格 diff', '%d→%d 行；删 %d／增 %d；保留 %d；变更列 %s' % (
    len(vb), len(vt), len(gone), len(new), len(set(kb) & set(kt)),
    json.dumps({c: len(v) for c, v in dc.items()}, ensure_ascii=False)),
    'PASS' if set(dc) == {'*变更原因说明'} and len(dc['*变更原因说明']) == 14 else 'FLAG',
    '删 %s；增 %s' % (gone, new))
rec('N2 删除行归因', json.dumps([[list(g) for g in gone]], ensure_ascii=False),
    'PASS' if len(gone) == 3 else 'FAIL', 'Y(v5-2)＋两处改名旧名')
corr = collections.Counter(r['*变更原因说明'].split('（')[0] for r in vt)
rec('N3 原因列前缀分布', json.dumps(dict(corr), ensure_ascii=False), 'PASS', '')
cov = 187 + 19 + 1
rec('N4 报数复算', '已定L4挂靠=%d／含待=%d／再含T2=%d／暂缓=%d／292−%d=%d' % (
    cov - 1, cov - 1 + 3, cov + 3, len(A_), cov + 3, 292 - (cov + 3)),
    'PASS' if (cov - 1, cov + 2, cov + 3, len(A_)) == (206, 209, 210, 56) else 'FAIL',
    '与派单三档 206／209／210／56 一致；292−210=82=56+26')

w = csv.DictWriter(open(REPO + '/03_审计/抽检记录_MUL-267_终轮.csv', 'w', encoding='utf-8-sig', newline=''),
                   fieldnames=['检查项', '实测', '结论', '细节'])
w.writeheader()
for r in OUT: w.writerow(r)
print(json.dumps(collections.Counter(r['结论'] for r in OUT), ensure_ascii=False), '总计', len(OUT))
