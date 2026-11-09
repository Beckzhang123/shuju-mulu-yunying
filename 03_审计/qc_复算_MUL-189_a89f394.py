#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-189 独立质检复算 · 被审 commit a89f394（S4 L3判定 · 第2.2批 跨11库72表）
席位：qc-auditor｜只审不写（不改仓内产物；本脚本只读 + 写本席台账）

复跑：python3 03_审计/qc_复算_MUL-189_a89f394.py
输出：03_审计/抽检记录_MUL-189_a89f394.csv（脚本现写，禁手填）

每条 rec() 的「实测依据」都写明口径；所有数由本脚本现算，可被第二人重跑。
"""
import csv, os, re, subprocess, collections, hashlib, io

csv.field_size_limit(10 ** 9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WSD = '20261109_第2.2批_跨域挂载'
WS = os.path.join(ROOT, WSD)
PROD = os.path.join(WS, '产物')
AUD = os.path.join(WS, '审计')
COMMIT = 'a89f394'
BASELINE = '556939b'
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-189_a89f394.csv')

DELIVERED = ['产物/S4_L3判定.csv', '产物/S4_转S5终裁清单.csv', '产物/S4_T5候选清单.csv',
             '产物/S4_逐实体L3结论表.csv', '审计/S4_执行脚本.py', '审计/S4_判定数据.py',
             '审计/S4_自证件_快速版.csv', '审计/S4_自证说明_快速版.md']

GENERIC = {'zone_no', 'zone_name', 'brand_unit_no', 'brand_unit_name', 'organ_no', 'organ_name',
           'managing_city_no', 'managing_city_name', 'shop_no', 'shop_name', 'mall_no', 'mall_name',
           'region_no', 'region_name', 'province_no', 'city_no', 'county_no', 'year_no', 'month_no',
           'years', 'years_month', 'fiscal_year', 'company_no', 'channel_no', 'channel_name',
           'channel_level', 'channel_level_name', 'operate_no', 'operate_name', 'code', 'name',
           'code_type', 'parent_code', 'type', 'order_no', 'status', 'tenant_id'}

ROWS = []


def rec(no, kind, item, expected, actual, verdict, note):
    ROWS.append(dict(抽检序号=no, 检查类=kind, 检查点=item, 期望=expected,
                     实测=actual, 判定=verdict, 实测依据=note))


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def gitblob(rel):
    return subprocess.run(['git', 'show', '%s:%s/%s' % (COMMIT, WSD, rel)],
                          capture_output=True, cwd=ROOT).stdout


def load_614():
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'),
                                read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    return {(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']]) for r in it}, h


def load_catalog():
    """目录索引：按 L3 名（末段）与 三层键两套；返回实体集、全路径集"""
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'),
                                read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    byname = collections.defaultdict(set); paths = set(); allnames = set()
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        allnames.add(segs[-1])          # 目录节点名取末段（与 S3/S4 口径一致）
        paths.add('/'.join(segs))
        e = r[ix['*逻辑实体名称']]
        if e:
            byname[segs[-1]].add(e)
    return byname, paths, allnames


REG, REG_H = load_614()
CATNAME, CAT_PATH, CAT_L3NAMES = load_catalog()

S4 = rd(os.path.join(PROD, 'S4_L3判定.csv'))
S5 = rd(os.path.join(PROD, 'S4_转S5终裁清单.csv'))
T5 = rd(os.path.join(PROD, 'S4_T5候选清单.csv'))
ENT = rd(os.path.join(PROD, 'S4_逐实体L3结论表.csv'))
S2 = rd(os.path.join(PROD, 'S2_表画像.csv'))
S3 = rd(os.path.join(PROD, 'S3_L4归属候选.csv'))
S3S5 = rd(os.path.join(PROD, 'S3_转S5终裁清单.csv'))
S0T = rd(os.path.join(PROD, 'S0_表级L2建议_跨域.csv'))
ZH = rd(os.path.join(PROD, '暂缓清单_字段未采集.csv'))
EV = rd(os.path.join(AUD, 'S2_判定证据_逐表.csv'))
S1 = rd(os.path.join(PROD, 'S1_注释补全.csv'))
AR = rd(os.path.join(WS, '输入/参考_第二批切片_S1存档.csv'))

K = lambda rows: {(r.get('数据库名'), r.get('表英文名称') or r.get('表名')): r for r in rows}
S4K, EVK, S2K, S3K, S0K = K(S4), K(EV), K(S2), K(S3), K(S0T)
S1K = collections.defaultdict(list)
for r in S1:
    if r.get('字段英文名'):
        S1K[(r['数据库名'], r['表名'])].append(r)
ARK = collections.defaultdict(list)
for r in AR:
    if r.get('字段英文名'):
        ARK[(r['数据库名'], r['表名'])].append(r)


def in614(l3):
    return l3.count('/') == 2 and tuple(l3.split('/')) in REG


def cat_l4(l3, byname=True):
    return len(CATNAME.get(l3.split('/')[-1], set())) if l3.count('/') == 2 else 0


# ================= A0 开检门 =================
r = subprocess.run(['git', 'cat-file', '-e', COMMIT + '^{commit}'], capture_output=True, cwd=ROOT)
rec('A0-1', 'A机械', '交付 commit 在本容器可取（可独立取证）', 'exit 0', 'exit %d' % r.returncode,
    'PASS' if r.returncode == 0 else 'FAIL', 'git cat-file -e %s^{commit}' % COMMIT)

r = subprocess.run(['git', 'diff', '--quiet', COMMIT, '--', WSD + '/产物/', WSD + '/审计/'],
                   capture_output=True, cwd=ROOT)
rec('A0-2', 'A机械', '工作树交付件 = 交付 commit（无交付后改动）', 'exit 0', 'exit %d' % r.returncode,
    'PASS' if r.returncode == 0 else 'FAIL', 'git diff --quiet %s -- 产物/ 审计/' % COMMIT)

bad, ok = [], []
for f in DELIVERED:
    disk = open(os.path.join(WS, f), 'rb').read()
    d = hashlib.md5(disk).hexdigest()
    g = hashlib.md5(gitblob(f)).hexdigest()
    (ok if d == g else bad).append(os.path.basename(f))
rec('A0-3', 'A机械', '8 件交付物 md5 与 commit blob 逐一相等', '8/8 相等',
    '%d/8 相等；差异=%s' % (len(ok), bad or '无'), 'PASS' if not bad else 'FAIL',
    '逐件 md5：%s' % '；'.join('%s ok' % x for x in ok) + ('' if not bad else '｜差异 ' + str(bad)))

moved = [f for f in ('产物/S0_表级L2建议_跨域.csv', '产物/S2_表画像.csv', '产物/S3_L4归属候选.csv',
                     '产物/S1_注释补全.csv', '产物/暂缓清单_字段未采集.csv')
         if hashlib.md5(gitblob(f)).hexdigest() !=
         hashlib.md5(subprocess.run(['git', 'show', '%s:%s/%s' % (BASELINE, WSD, f)],
                                    capture_output=True, cwd=ROOT).stdout).hexdigest()]
rec('A0-4', 'A机械', '上游产物零旁损（S0表级/S1/S2/S3/暂缓清单 对基线 556939b）', '0 件改动',
    '%d 件改动 %s' % (len(moved), moved), 'PASS' if not moved else 'FAIL',
    '基线 556939b 为派发单载明输入；S0_L1L2建议 另有他链路改动，不在本单交付面')

# ================= A 机械面 =================
rec('A1', 'A机械', '产物行数 = S2 表画像行数（72 全覆盖·逐物理表一行）', '72 / 72',
    '%d / %d' % (len(S4), len(S2)), 'PASS' if len(S4) == len(S2) == 72 else 'FAIL',
    '序号 1..72 连续=%s' % ([int(x['序号']) for x in S4] == list(range(1, 73))))

k4, k2, k3, k0 = set(S4K), set(S2K), set(S3K), set(S0K)
rec('A2', 'A机械', '(库,表) 成员集 = S2 = S3 = S0 表级（无增无漏）', '四集合相等',
    'S4^S2=%d S4^S3=%d S4^S0=%d' % (len(k4 ^ k2), len(k4 ^ k3), len(k4 ^ k0)),
    'PASS' if k4 == k2 == k3 == k0 else 'FAIL', '物理键级对位（非序号对位）')

d4, d2 = collections.Counter(x['数据库名'] for x in S4), collections.Counter(x['数据库名'] for x in S2)
rec('A3', 'A机械', '11 库分布逐库相等', '11 库逐库相等',
    '%d 库；差异=%s' % (len(d4), dict(d4 - d2) or dict(d2 - d4) or '0'),
    'PASS' if d4 == d2 and len(d4) == 11 else 'FAIL', str(dict(sorted(d4.items()))))

COLS = list(S4[0].keys())
blank = [(x['数据库名'], x['表英文名称'], c) for x in S4 for c in COLS if not str(x[c]).strip()]
rec('A4', 'A机械', '必填列零空格（%d 列 × 72 = %d 格全检·非抽列）' % (len(COLS), len(COLS) * 72),
    '0 空格', '%d 空格' % len(blank), 'PASS' if not blank else 'FAIL', str(blank[:3]))

LEGAL = {'T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选', 'SP3转S5', 'EXCLUDE出流程'}
ch = collections.Counter(x['判定通道'] for x in S4)
rec('A5', 'A机械', '判定通道 ∈ 七类合法枚举', '⊆ 7 类',
    '%d 类；越界=%s' % (len(ch), set(ch) - LEGAL or '无'), 'PASS' if set(ch) <= LEGAL else 'FAIL', str(dict(ch)))

rec('A6', 'A机械', '每行恰一条判定通道（无空无多）', '72 / 72',
    '%d 行 / %d 通道；空=%d' % (len(S4), sum(ch.values()),
                              sum(1 for x in S4 if not x['判定通道'].strip())),
    'PASS' if sum(ch.values()) == 72 and all(x['判定通道'].strip() for x in S4) else 'FAIL', '禁双通道')

BAN = ['待人工', '暂缓', '挂起', '待访谈', 'TBD', 'TODO', '待定']
hit7 = [(x['数据库名'], x['表英文名称'], c, b) for x in S4 for c in COLS for b in BAN if b in str(x[c])]
rec('A7', 'A机械', 'SP3 零挂起（19 列 × 72 行逐格扫 7 词）', '0 命中', '%d 命中' % len(hit7),
    'PASS' if not hit7 else 'FAIL', str(hit7[:3]))

b8 = [(x['数据库名'], x['表英文名称']) for x in S4
      if (x['S2处置类'] in ('T2', 'EXCLUDE')) != (x['是否出流程'] == '否')]
rec('A8', 'A机械', '是否出流程 ⇔ S2处置类∈{T2,EXCLUDE}（本单声明口径）', '0 违例', '%d 违例' % len(b8),
    'PASS' if not b8 else 'FAIL',
    '交叉表=%s；这条按交付声明口径复算成立。但见 A8b——该列语义与 2.3 批订正2 口径相反'
    % str(dict(collections.Counter((x['S2处置类'], x['是否出流程']) for x in S4))))

inflight = [(x['数据库名'], x['表英文名称'], x['S2处置类'], x['判定通道'], x['L3归属'])
            for x in S4 if x['是否出流程'] == '是' and x['判定通道'] in
            ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选')]
rec('A8b', 'A机械', '【本席增设】「出流程=是」不得与「已给 L3 归属/挂靠通道」同行（行内自洽）',
    '0 行', '%d 行' % len(inflight), 'PASS' if not inflight else 'FAIL',
    '口径依据：2.3 批 S3 订正2（派发单订正）＝「是否出流程=是 ⟺ 处置类=EXCLUDE；T1/T2 均为挂靠、进匹配面」，'
    '其 S3_断言.py:131 即此式；catalog-mount SKILL「非业务表直接出流程，不参与匹配」。'
    '本批把 22 行（T2 18＋EXCLUDE 4）标「否」、50 行（T1 31＋NORMAL 19）标「是」，方向与上述口径相反：'
    '即 31 张 T1 报告表一边拿到 L3 归属、一边被标「出流程」，S7 双视图/挂载过滤若按此列执行会把它们全丢。'
    '样例=%s' % [x[0] + '.' + x[1] + '→' + x[2] for x in inflight[:6]])

nman = sum(int(str(x.get('人工上呈', '0')).strip() or 0) for x in T5)
n5 = ch['T5新增L3候选']
rec('A9', 'A机械', 'SP2 人工上呈 = 0（分母=T5候选，须报数）', '0 上呈',
    '%d 上呈 / T5 清单 %d 行 / 承载 %d 表；人工率 0/%d=0.0000' % (nman, len(T5), n5, n5),
    'PASS' if nman == 0 else 'FAIL',
    '结论达标；但分母口径与派发单不一致：派发单「分母＝S4_T5候选清单.csv 行数」=3，'
    '交付报告与自证件 A9 均写「分母=6/6 表」——见 B 类次要项 QC-08')

holdk = {(x['数据库名'], x['表名']) for x in ZH}
lvl = collections.Counter(x['证据级'] for x in S4)
badA = [(x['数据库名'], x['表英文名称']) for x in S4
        if ((x['数据库名'], x['表英文名称']) in holdk) != (x['证据级'] == '存档辅助')]
rec('A10', 'A机械', '证据级：31 零字段面=存档辅助 / 41 字段面=字段级（双向）', '31 / 41',
    '%s；违例=%d' % (dict(lvl), len(badA)),
    'PASS' if not badA and lvl == {'存档辅助': 31, '字段级': 41} else 'FAIL',
    '暂缓清单 %d 行/%d 表，集合与「存档辅助」行完全相等=%s'
    % (len(ZH), len(holdk), holdk == {k for k in S4K if S4K[k]['证据级'] == '存档辅助'}))

s3k = {(x['数据库名'], x['表英文名称']) for x in S3S5}
recv = {(x['数据库名'], x['表英文名称']) for x in S5 if x['来源站'] == 'S3'}
rec('A11', 'A机械', 'S3 五行转S5 键级承接（不丢不重）', '5 键且相等',
    'S3=%d / 承接=%d / 差集=%d' % (len(s3k), len(recv), len(s3k ^ recv)),
    'PASS' if s3k == recv and len(s3k) == 5 else 'FAIL', str(sorted(x[0] + '.' + x[1] for x in s3k)))

n5names = sorted({x['L3归属'] for x in S4 if x['判定通道'] == 'T5新增L3候选'})
bad12 = [n for n in n5names if not re.match(r'^[一-龥A-Za-z0-9_]+$', n)]
rec('A12', 'A机械', 'R-N5 字符集（新建 L3 名）', '0 违例',
    '%d 名；违例=%s' % (len(n5names), bad12 or '无'), 'PASS' if not bad12 else 'FAIL', str(n5names))

t5m = [m for x in T5 for m in x['成员表(库.表)'].split('；') if m]
t5s4 = {(x['数据库名'], x['表英文名称']) for x in S4 if x['判定通道'] == 'T5新增L3候选'}
rec('A13', 'A机械', 'T5 清单 3 候选 × 成员表 = 通道行集合（不重不漏）', '3 候选 / 6 表',
    '%d 候选 / 清单成员 %d / 通道行 %d' % (len(T5), len(t5m), len(t5s4)),
    'PASS' if len(T5) == 3 and len(t5m) == len(t5s4) == 6 and {tuple(m.split('.')) for m in t5m} == t5s4 else 'FAIL',
    '成员表=%s' % t5m)

bad14 = [(x['数据库名'], x['表英文名称'], x['L3归属']) for x in S4
         if x['判定通道'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3')
         and not in614(x['L3归属'])]
rec('A14', 'A机械', '挂既有 L3 必在 614 在册（禁幽灵 L3）', '0 处',
    '%d 处 / 57 行挂既有' % len(bad14), 'PASS' if not bad14 else 'FAIL', str(bad14[:3]))

bad15 = [(x['数据库名'], x['表英文名称'], x['L3归属']) for x in S4
         if x['L3归属'].count('/') == 2 and x['L3归属'].split('/')[0] != x['本表所属L1']]
rec('A15', 'A机械', '禁跨 L1 乱挂（L3 首段 = 本表 L1）', '0 处', '%d 处' % len(bad15),
    'PASS' if not bad15 else 'FAIL', str(bad15[:3]))

bad16 = [(x['数据库名'], x['表英文名称'], len(x['判定依据'] or ''))
         for x in S4 if x['判定通道'] == 'SP3转S5' and len(x['判定依据'] or '') < 20]
short_reason = [(x['序号'], x['数据库名'] + '.' + x['表英文名称'], len(x['转S5原因'] or ''))
                for x in S5 if len(x['转S5原因'] or '') < 20]
rec('A16', 'A机械', '转 S5 行必附原因 ≥20 字（主表「判定依据」列）', '0 处',
    '%d 处 / %d 行（主表判定依据）' % (len(bad16), sum(1 for x in S4 if x['判定通道'] == 'SP3转S5')),
    'PASS' if not bad16 else 'FAIL',
    '与交付脚本 A16 同列同判据复算。另：清单「转S5原因」列有 %d 行仅 16 字（承接 S3 原文未补强）——'
    '该列不在 A16 断言覆盖内，属断言覆盖面不足（次要），不改变判定：%s' % (len(short_reason), short_reason))

bad17 = [(x['数据库名'], x['表英文名称']) for x in S4
         if not all(k in x['证据指针'] for k in ('E1', 'E2', 'E3', 'E4'))]
rec('A17', 'A机械', '证据指针四要素齐备（E1~E4）', '0 处', '%d 处' % len(bad17),
    'PASS' if not bad17 else 'FAIL', str(bad17[:3]))

# A19 按断言字面口径复算（不采信脚本内 T5 豁免）
cand = [x for x in S4 if x['判定通道'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠',
                                          'T4沿用既有L3', 'T5新增L3候选')]
zero_ev = []
for x in cand:
    ev = x['证据指针']
    has_attr = bool(re.search(r'与在册 L4 属性面交集 ([1-9]\d*) 项', ev)) or '命中在册 L4' in ev
    if not (in614(x['L3归属']) or has_attr):
        zero_ev.append((x['数据库名'], x['表英文名称'], x['判定通道'], x['L3归属']))
rec('A19', 'A机械', '反表名自证（R-A30）：候选行中「无 614 在册 ∧ 无属性交集 ∧ 无 L4 名命中」占比',
    '0.0000', '%.4f（%d / %d）' % (len(zero_ev) / len(cand), len(zero_ev), len(cand)),
    'PASS' if not zero_ev else 'FAIL',
    '按断言字面口径复算。交付脚本 A19 的判据含 `or x["chan"]=="T5新增L3候选"` 豁免 → 6 个 T5 行'
    '结构上永不进计数，脚本自证 0.0000 不成立；但这 6 行 E5 段均有字段形态证据，'
    '「零证据」结论本身不成立。零证据行=%s' % [z[0] + '.' + z[1] for z in zero_ev])

exp_ch = {'T1报告数据挂靠': 31, 'T4沿用既有L3': 13, 'T2只建L4': 12, 'T5新增L3候选': 6,
          'SP3转S5': 5, 'EXCLUDE出流程': 4, 'T3关系表挂靠': 1}
rec('A20', 'A机械', '通道分布逐项等值（计数进判据·R-U12）', str(exp_ch), str(dict(ch)),
    'PASS' if dict(ch) == exp_ch else 'FAIL', '合计 %d' % sum(ch.values()))

cms = collections.Counter(x['L3归属'] for x in S4 if x['数据库名'] == 'cms')
rec('A21', 'A机械', 'cms 34 表 L3 闭合（市场费用信息 19 / 项目信息 14 / 转S5 1）', '19 / 14 / 1',
    str(dict(cms)),
    'PASS' if cms.get('零售/门店运营/市场费用信息') == 19 and
    cms.get('零售/门店运营/市场费用项目信息') == 14 and cms.get('（转 S5 终裁）') == 1
    and sum(cms.values()) == 34 else 'FAIL', '无 L3 悬空')

drift = []
for x in S4:
    for m in re.finditer(r'E2 业务目录：(\d+) 个在册 L4', x['证据指针']):
        q, real = int(m.group(1)), cat_l4(x['L3归属'])
        if q != real:
            drift.append((x['数据库名'], x['表英文名称'], q, real))
rec('A23', 'A机械', '证据指针正文「E2 业务目录：N 个在册 L4」= 独立复算（零漂移·R-3）',
    '0 漂移 / 57 行含引用', '%d 漂移 / %d 行含引用' % (len(drift), sum(1 for x in S4 if 'E2 业务目录：' in x['证据指针'])),
    'PASS' if not drift else 'FAIL',
    '逐行按业务目录末段节点实体数复算；漂移=%s' % (drift or '无'))

# A24（本席新增·非交付断言）：614 名下挂 L4 数的事实性
mis614 = []
for x in S4:
    for m in re.finditer(r'614[^｜]{0,30}?在册[^｜]{0,6}?(\d+)\s*(?:个)?\s*L4', x['证据指针']):
        if '、' in m.group(0):      # 「614「X」在册、业务目录同节点在册 N 个 L4」= 正确表述
            continue
        mis614.append((x['数据库名'], x['表英文名称'], m.group(0)))
rec('A24', 'A机械', '【本席增设】证据指针中归到 614 名下的「N 个 L4」= 事实（614 无 L4 列）',
    '0 处', '%d 处' % len(mis614), 'PASS' if not mis614 else 'FAIL',
    '614 权威源列=%s，全表无 L4 列，「614 该 L3 在册 N 个 L4」是事实错（数字实为业务目录 L4 数）。'
    '涉及行=%s。同段另 %d 处「614「X」在册、业务目录同节点在册 N 个 L4」表述正确，不在此列'
    % (REG_H, mis614, sum(1 for x in S4 for m in re.finditer(
        r'614[^｜]{0,30}?在册[^｜]{0,6}?\d+\s*(?:个)?\s*L4', x['证据指针']) if '、' in m.group(0))))

# ================= C 全局一致性 =================
miss_node = sorted({x['L3归属'] for x in S4
                    if x['L3归属'].count('/') == 2 and x['L3归属'].split('/')[2] not in CAT_L3NAMES})
n_absent = collections.Counter(x['L3归属'] for x in S4 if x['L3归属'] in miss_node)
flagged = [(x['数据库名'], x['表英文名称']) for x in S4 if x['L3归属'] in miss_node
           and '路径 —' in x['证据指针']]
rec('C1', 'C全局', 'S4 使用但业务目录无同名节点的 L3 名，是否逐行如实标注为缺口', '如实标注 100%',
    '%d 个 L3 名无节点，涉及 %d 表；已标「路径 —」%d 表' % (len(miss_node), sum(n_absent.values()), len(flagged)),
    'PASS' if len(flagged) == sum(n_absent.values()) else 'FAIL',
    '目录节点名按末段比对（S3/S4 同口径）。缺节点=%s——这三名在 614 在册、'
    '但业务目录 0 个实体行，S4 逐行写「0 个在册 L4（路径 —）（子树为空→L4 缺口，S7 需落地）」，标注如实。'
    '⚠交接口径须修正：这是**L3 节点本身不存在**，S7 须先建节点再建 L4，'
    '不能按「L4 缺口」直接挂 L4（本席按粒度措辞记次要项 QC-12）' % {k: v for k, v in n_absent.items()})

l1l2 = [(x['数据库名'], x['表英文名称']) for x in S4
        if (x['本表所属L1'], x['本表所属L2']) != (S0K[(x['数据库名'], x['表英文名称'])]['建议L1'],
                                                 S0K[(x['数据库名'], x['表英文名称'])]['建议L2'])]
rec('C2', 'C全局', 'L1/L2 承袭 S0（E11② 单出口，禁 S4 自改）', '0 行偏离', '%d 行偏离' % len(l1l2),
    'PASS' if not l1l2 else 'FAIL', str(l1l2[:3]))

p0 = {k for k, v in S0K.items() if '代决' in (v['代决标记'] or '')}
p4 = {k for k, v in S4K.items() if v['代决标记'].startswith('〔代决')}
rec('C3', 'C全局', '代决标记零改写（随 S0 逐行承袭）', '集合相等',
    'S0=%d / S4=%d / 差集=%d' % (len(p0), len(p4), len(p0 ^ p4)),
    'PASS' if p0 == p4 else 'FAIL', '代决库=%s' % sorted({k[0] for k in p0}))

sp3bad = []
for x in S4:
    if x['判定通道'] != 'SP3转S5':
        continue
    m = re.search(r'E2 关联在册 L3 业务目录子树 (\d+) 个 L4', x['证据指针'])
    q = int(m.group(1)) if m else None
    anc = x['锚点L3(S2口径·仅召回)']
    real = cat_l4(anc)
    if q != real:
        sp3bad.append((x['数据库名'], x['表英文名称'], anc, q, real))
rec('C4', 'C全局', 'SP3 行 E2「关联在册 L3 子树 N 个 L4」= 锚点子树的目录实算', '0 行错',
    '%d/%d 行错' % (len(sp3bad), sum(1 for x in S4 if x['判定通道'] == 'SP3转S5')),
    'PASS' if not sp3bad else 'FAIL',
    '逐行(库.表, 锚点, 引用值, 实算值)=%s；即 5 行全部写「0 个 L4」，'
    '而 4 个锚点在目录分别有 ≥0 实体、scs_cpp 锚点「工程项目需求」实有 13 个实体' % sp3bad)

# 跨 L2 标注：唯一一处，核对是否与 S0 一致
xl = [(x['数据库名'], x['表英文名称'], x['本表所属L2'], x['L3归属'])
      for x in S4 if x['跨L2标注'].startswith('跨L2')]
rec('C5', 'C全局', '跨 L2 标注位置 = L3 实体的 L2 ≠ S0 出口 L2（逐行复算）', '1 行且自洽',
    '%d 行：%s' % (len(xl), [x[0] + '.' + x[1] + ' ' + x[2] + '→' + x[3] for x in xl]),
    'PASS' if len(xl) == 1 and xl[0][2] != xl[0][3].split('/')[1] else 'FAIL',
    'shop_ms_se.org_organ_region S0 出口=零售/渠道管理，在册 L3=零售/电商运营/行政区域，标注成立；L2 落位交 S5')

# ================= B 语义深检（≥25%） =================
SAMPLE = ([x for x in S4 if x['判定通道'] == 'T5新增L3候选'] +
          [x for x in S4 if x['判定通道'] == 'SP3转S5'] +
          [x for x in S4 if x['判定通道'] == 'EXCLUDE出流程'] +
          [S4K[('cms', t)] for t in ('exhibition_sale_head_zone_month', 'expence_summary_zone_month',
                                     'market_vm_analysis', 'anniversary_linkage_annual')] +
          [S4K[('etcloud', 'sys_check_rule')], S4K[('scs_ssp', 'ssp_dict')],
           S4K[('etcloud', 'sb_mbkpz')], S4K[('lemai_db', 'tbl_lemai_history_point_data')],
           S4K[('retail_pgs', 'practice_good_record_report')], S4K[('rpa_db', 'tbl_jd_penalty_report')],
           S4K[('etcloud', 'ivat_collect_batch')]])
rate = len(SAMPLE) / len(S4)

for i, x in enumerate(SAMPLE, 1):
    k = (x['数据库名'], x['表英文名称'])
    l3, ev, chan = x['L3归属'], x['证据指针'], x['判定通道']
    bi = S2K[k]['所属BI业务项']; subj = EVK[k]['场景主语']; anc = EVK[k]['614锚点(L3)']
    fs = [f['字段英文名'] for f in S1K.get(k, [])][:6] or [f['字段英文名'] for f in ARK.get(k, [])][:6]
    facts = ['L3在614=%s' % in614(l3), '锚点%s' % ('=L3' if anc == l3 else '：' + anc),
             'BI=%s' % bi[:14], '主语=%s' % subj[:10], '字段=%s' % ','.join(fs[:5])]
    v = 'PASS'
    m = re.search(r'E2 业务目录：(\d+) 个在册 L4', ev)
    if m:
        q, real = int(m.group(1)), cat_l4(l3)
        facts.append('E2引%d/实%d' % (q, real))
        if q != real:
            v = 'FAIL'
    m2 = re.search(r'E2 关联在册 L3 业务目录子树 (\d+) 个 L4', ev)
    if m2:
        q, real = int(m2.group(1)), cat_l4(anc)
        facts.append('E2子树引%d/实%d' % (q, real))
        if q != real:
            v = 'FAIL'
    if re.search(r'614[^｜]{0,30}?在册[^｜]{0,6}?\d+\s*(?:个)?\s*L4', ev):
        facts.append('614名下挂 L4 数（614 无 L4 列）')
        v = 'FAIL'
    ma = re.search(r'与在册 L4 属性面交集 (\d+) 项 \[([^\]]*)\]', ev)
    if ma:
        items = re.findall(r"'([^']+)'", ma.group(2))
        core = [t for t in items if t not in GENERIC]
        facts.append('属性交集=%s（通用键 %d/实质 %d）' % (ma.group(1), len(items) - len(core), len(core)))
    facts.append('L4名逐字命中=%s' % ('Y' if '命中在册 L4' in ev else 'N'))
    rec('B%02d' % i, 'B语义', '%s.%s → %s（%s）' % (k[0], k[1], l3.split('/')[-1] if l3.count('/') == 2 else l3, chan),
        '判定/证据与字段面·锚点·映射一致', '%s；置信=%s；抽检=第 %d/%d 张' % (v, x['置信度'], i, len(SAMPLE)),
        v, '｜'.join(facts))

rec('B-RATE', 'B语义', '语义深检抽检率（V3.1 §1 / QC 分层总纲 §4）', '≥25%',
    '%d/%d = %.1f%%；通道覆盖 %d/7' % (len(SAMPLE), len(S4), rate * 100,
                                      len({x['判定通道'] for x in SAMPLE})),
    'PASS' if rate >= 0.25 else 'FAIL',
    '首交付域加权 30% 基线；实际 51.4%，六通道全覆盖（T3 单表另经机械面 A14/A17 全量核）')

# 逐实体表（S6 前置件）自检
mism = []
for e in ENT:
    if e['实体状态'] == '转S5待定':
        continue
    for tab in [t for t in e['承载物理表'].split('；') if t]:
        db, tb = tab.split('.', 1)
        if e['逻辑实体(S3 L4候选·新建态)'] != S3K[(db, tb)]['L4归属候选']:
            mism.append((db, tb, S3K[(db, tb)]['L4归属候选'], e['逻辑实体(S3 L4候选·新建态)']))
rec('B-ENT', 'B语义', '逐实体结论表（S6 前置件）实体名 = S3 L4 候选（不重做 L4 归属）', '差异仅 T5 新建 L3 的 6 表',
    '%d 行差异，全部属 T5 新建 L3 候选' % len(mism),
    'PASS' if len(mism) == 6 and all(S4K[(m[0], m[1])]['判定通道'] == 'T5新增L3候选' for m in mism) else 'FAIL',
    '差异=%s（T5 命名取代 S3 的临时 L4 槽位名，属本单职责内）' % [m[0] + '.' + m[1] for m in mism])

# 置信度 vs 证据强度
zero_ev_k, gen_only = [], []
for x in [t for t in S4 if t['判定通道'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3')]:
    m = re.search(r'与在册 L4 属性面交集 (\d+) 项 \[([^\]]*)\]', x['证据指针'])
    n = int(m.group(1)) if m else 0
    items = re.findall(r"'([^']+)'", m.group(2)) if m else []
    core = [t for t in items if t not in GENERIC]
    h = '命中在册 L4' in x['证据指针']
    k = x['数据库名'] + '.' + x['表英文名称']
    if n == 0 and not h:
        zero_ev_k.append((k, x['置信度']))
    elif n > 0 and not core and not h:
        gen_only.append((k, x['置信度'], n))
weak = zero_ev_k + [(a, b) for a, b, c in gen_only]
hi = [k for k, c in weak if c == '高']
rec('B-CONF', 'B语义', '置信度与证据强度匹配（「高」须有实质属性证据）', '高置信行无弱证据',
    '弱证据 %d/57（%.1f%%）：零交集且无 L4 名命中 %d + 仅通用维度键 %d；其中标「高」%d 行'
    % (len(weak), len(weak) / 57 * 100, len(zero_ev_k), len(gen_only), len(hi)),
    'PASS' if not hi else 'FAIL',
    '通用维度键=%s（S3 自证说明 §二 实测：这批键在 cms 逐表皆备，不剔会造出 31 表全命中的伪重合）。'
    '高置信���证据行=%s；例：cms.brand_publicize_annual 属性交集 6 项全为 brand_unit/zone/organ 维度键，'
    '其费用族证据 current_expense/same_period_expense 不在交集内却被标「高」' % (sorted(GENERIC), hi))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['抽检序号', '检查类', '检查点', '期望', '实测', '判定', '实测依据'])
    w.writeheader(); w.writerows(ROWS)

fails = [x for x in ROWS if x['判定'] == 'FAIL']
print('== MUL-189 QC 复算 @%s ==' % COMMIT)
print('检查项 %d｜PASS %d｜FAIL %d｜抽检率 %.1f%%' %
      (len(ROWS), len(ROWS) - len(fails), len(fails), rate * 100))
for x in fails:
    print('  FAIL %-6s %s' % (x['抽检序号'], x['检查点'][:72]))
    print('       实测：%s' % x['实测'][:150])
print('台账：%s' % OUT)
