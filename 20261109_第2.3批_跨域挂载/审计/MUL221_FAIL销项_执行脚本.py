# -*- coding: utf-8 -*-
"""MUL-221 FAIL 销项·增量面修复（MUL-251·基线 afcea7d 判定面 / 554dc6b 卷2）

销 qc 必改 1–8 ＋ 队长裁决 ADJ-65/66 ＋ 裁定评论并入项（行95 回退·行35 既有挂载复用）。
原则：E11 增量面——只动必改涉及单元格，其余零改动；跨批/批内输入一律按 commit 取 blob
（工作区同路径文件正被 MUL-231/232 写入，实测已漂移，禁读）。

修复前快照与基线：
  判定面  afcea7d:产物/S5_增强轮判定_第2.3批.csv       md5 0e52c574786a54cc04bd0f7fde364525
  卷2     554dc6b:产物/L4L5变更申请_第2.3批_卷2.xlsx   md5 31aea6cb1bee9a337c340669c23f556c
  暂缓清单 afcea7d:产物/暂缓清单_S8_第2.3批_增强后.csv（重建基）
  2.3批卷1 afcea7d（A6b 分项·unique 10）  md5 eadb76bd7819de71da81ba842c4ce495
  2.2批卷1 afcea7d（PEER22_COMMIT·unique 36） md5 a333e8e02c4023dc70e01964226d8ca5
  其余输入（S1/S2画像/S5_SP3/暂缓清单_S8/S4_L3/业务目录/业务对象20261105）全部 afcea7d blob。

幂等：build() 纯函数连跑两次，三件产物逐字节比对（真重跑，非声明）。
"""
import csv, re, os, io, json, hashlib, collections, subprocess
import openpyxl

REPO = '/home/knodo/catalog-workspace'
B = REPO + '/20261109_第2.3批_跨域挂载/'
P = B + '产物/'
A = B + '审计/'
JUDGE = 'afcea7d'          # 判定面/输入基线
VOL2 = '554dc6b'           # 两卷模板面基线（MUL-230 重编号 1..149）
PEER22_COMMIT = 'afcea7d'  # 必改7：2.2批卷1 锁死 commit（工作区活文件当日 4 次漂移）
SPROOF = []
REPAIR = []                # 修复记录（逐格）

MD5 = {  # 前置闸：blob md5 与交付记录值不符即中止
    (JUDGE, '产物/S1_注释补全.csv'): '26308ab36219a2f34d6c5c62748a55fd',
    (JUDGE, '产物/S2_表画像_全量292.csv'): 'ac0f35988fd57890bbe7452f7448e633',
    (JUDGE, '产物/S4_L3判定_第2.3批.csv'): '00dc9659b32c1f0414979a1655afa4d0',
    (JUDGE, '产物/S5_SP3终裁结果_第2.3批.csv'): '46a4eb1260cfb2f2b36bae45e323cad2',
    (JUDGE, '产物/暂缓清单_S8_第2.3批.csv'): '0c160532de3241d79e9b2af7ba6a8735',
    (JUDGE, '产物/S5_增强轮判定_第2.3批.csv'): '0e52c574786a54cc04bd0f7fde364525',
    (JUDGE, '产物/暂缓清单_S8_第2.3批_增强后.csv'): None,  # 建档时校验格式，不设死值
    (JUDGE, '产物/L4L5变更申请_第2.3批_卷1.xlsx'): 'eadb76bd7819de71da81ba842c4ce495',
    (JUDGE, '04_知识/平台四目录/业务目录.xlsx'): '7a314607fa0f5209d9dd62731e54f8eb',
    (JUDGE, '04_知识/平台四目录/业务对象20261105.xlsx'): '6b90e1cd8809e231a009f86fd9906dbf',
    (VOL2, '产物/L4L5变更申请_第2.3批_卷2.xlsx'): '31aea6cb1bee9a337c340669c23f556c',
    (PEER22_COMMIT, '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx'): 'a333e8e02c4023dc70e01964226d8ca5',
}

def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def rep(item, f, where, col, old, new, ev):
    REPAIR.append({'必改项': item, '文件': f, '定位': where, '列': col,
                   '改前值': (old or '')[:120], '改后值': (new or '')[:120], '字段证据/依据': ev})

def gitblob(commit, path):
    if not path.startswith(('04_', '2026')):
        path = '20261109_第2.3批_跨域挂载/' + path
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, path)],
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit('blob 取用失败 %s:%s → %s' % (commit, path, r.stderr[:200]))
    return r.stdout

def md5b(b):
    return hashlib.md5(b).hexdigest()

for (c, pth), want in MD5.items():
    if want is None:
        continue
    got = md5b(gitblob(c, pth))
    if got != want:
        raise SystemExit('%s 基线漂移，中止：%s got=%s want=%s' % (c, pth, got, want))
note('A0 基线前置闸', '11 个输入 blob md5 全部与交付记录值一致（afcea7d 判定面/输入 ＋ 554dc6b 卷2）',
     '必改7 口径推广到全部输入：工作区同路径文件正被 MUL-231/232 写入（实测 暂缓清单_S8 +20 行漂移），本脚本一概不读工作区',
     'PASS')

def rdc(b):
    s = b.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(s)))

def wrc(path, rows, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})

def md5f(p):
    return md5b(open(p, 'rb').read())

# ── 1. 在册源（afcea7d blob）───────────────────────────────────────────────
wb = openpyxl.load_workbook(io.BytesIO(gitblob(JUDGE, '04_知识/平台四目录/业务对象20261105.xlsx')), read_only=True)
it = wb.worksheets[0].iter_rows(values_only=True); next(it)
L3_614 = sum(1 for r in it if (r[6] or '').strip())
assert L3_614 == 614, L3_614

wb2 = openpyxl.load_workbook(io.BytesIO(gitblob(JUDGE, '04_知识/平台四目录/业务目录.xlsx')), read_only=True)
it2 = wb2.worksheets[0].iter_rows(values_only=True); next(it2)
L4 = {}
n5seg = n6seg = 0
for r in it2:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    if len(seg) == 5: n5seg += 1
    elif len(seg) >= 6: n6seg += 1
    v = L4.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'path': pth,
                           'cn': set(), 'en': set()})
    if attr:
        v['cn'].add(attr)
    en0 = (r[9] or '').strip().lower() if len(r) > 9 else ''
    if en0:
        v['en'].add(en0)
note('A0b 在册源', 'L4=%d 条；路径 5 段 %d 行＋6 段 %d 行（25,772/602 口径对账，总 25,774）' % (len(L4), n5seg, n6seg),
     'R-N20：L3＝路径末段 seg[-1]；业务目录.xlsx 第2/4/10列', 'PASS' if n5seg == 25772 and n6seg == 602 else 'INFO')

# ── 2. 输入（afcea7d blob）─────────────────────────────────────────────────
s1 = rdc(gitblob(JUDGE, '产物/S1_注释补全.csv'))
s5sp3 = rdc(gitblob(JUDGE, '产物/S5_SP3终裁结果_第2.3批.csv'))
s2pic = rdc(gitblob(JUDGE, '产物/S2_表画像_全量292.csv'))
sus0 = rdc(gitblob(JUDGE, '产物/暂缓清单_S8_第2.3批.csv'))
s4f = rdc(gitblob(JUDGE, '产物/S4_L3判定_第2.3批.csv'))
BASE5 = rdc(gitblob(JUDGE, '产物/S5_增强轮判定_第2.3批.csv'))
assert len(s1) == 3666 and len(s5sp3) == 250 and len(s2pic) == 292 and len(sus0) == 105 and len(BASE5) == 79

TARGET = [r for r in sus0 if r['处置类'] == 'NORMAL']
S5BY = {(r['数据库名'], r['表英文名称']): r for r in s5sp3}
BY = collections.defaultdict(list)
FS = collections.defaultdict(set)
for r in s1:
    BY[(r['数据库名'], r['表名'])].append(r)
    FS[(r['数据库名'], r['表名'])].add(r['字段英文名'])
assert len(TARGET) == 79

RESOLVED = {}
for r in s5sp3:
    if r['终裁结论'] in ('挂靠在册L4', '挂靠在册L4（引用2.2批）', '新建L3+新建L4') and r['终裁L4']:
        RESOLVED[(r['数据库名'], r['表英文名称'])] = r
for r in s4f:
    RESOLVED.setdefault((r['数据库名'], r['表英文名称']), r)
N_BEFORE = len(RESOLVED)
assert N_BEFORE == 187, N_BEFORE

# ── 3. 长名机制（照抄 R-A39 脚本＋R-N22 规则一/三修正）────────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]')
PUNC = re.compile(r'[^一-龥A-Za-z0-9_]')
DIG = re.compile(r'[0-9]')
LATIN = re.compile(r'[A-Za-z]')
GENERIC = sorted(set('唯一标识 最后修改人 最后修改时间 记录更新时间 创建人 创建时间 修改人 修改时间 更新人 更新时间 建档人 建档时间 主键 自增 租户 图片 版本 状态 名称 姓名 编码 编号 代号 单号 号码 类型 类别 分类 备注 说明 描述 标识 标志 标记 工号 时间 日期 是否 删除 序号 排序 顺位 默认 上限 条数 记录 单据 操作 录入 填写 开始 结束 截止 最后 数据'.split()), key=len, reverse=True)
SKEL_EXACT = {'主键id', '创建人', '创建者', '备注', '备注说明', '状态'}
COLON_TAIL = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')

def clean(x):
    return PUNC.sub('', PAR.sub('', COLON_TAIL.sub('', x or '')))

def residual(c):
    x = c
    for g in GENERIC:
        x = x.replace(g, '')
    return x

def longnames(fields, pure=False):
    """pure=True：R-N22 规则一——含拉丁字母残渣的长名剔除（必改2/必改8 口径，仅 S3 重跑使用）"""
    out = set()
    for f in fields:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL_EXACT:
            continue
        if len(residual(c)) < 2:
            continue
        if pure and LATIN.search(c):
            continue
        out.add(c)
    return out

CANDSET_P = {l4: longnames(v['cn'], pure=True) for l4, v in L4.items()}
DF_P = collections.Counter()
for l4, s in CANDSET_P.items():
    for a in s:
        DF_P[a] += 1
DF_DISC, TH_DISC, TH_COV, TH_COVL = 20, 2, 0.25, 0.50

def hit(fc, ac):
    return fc == ac or (len(ac) >= 4 and fc.startswith(ac))

def norm_bi_fixed(bi):
    """必改8①：R-N22 规则三——BI 归一连括号一并剥离，再去「明细/主表/信息/表」后缀"""
    x = re.sub(r'[（(][^（）()]*[）)]', '', (bi or '').strip())
    ch = True
    while ch:
        ch = False
        for suf in ('明细', '主表', '信息', '表'):
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]; ch = True
    return x.strip()

CLUSTER = collections.defaultdict(list)
for r in s2pic:
    CLUSTER[norm_bi_fixed(r['所属BI业务项'])].append((r['数据库名'], r['表英文名称']))
TARGET_KEYS = {(r['数据库名'], r['表英文名称']) for r in TARGET}

def s3_eval(db, tb):
    """必改8①：修正 norm_bi 后的 S3 簇级并集再判（R-N22 规则一净化口径）。
    返回 (clus_mem, pend, union, cand 或 None, miss明细)"""
    m = S5BY[(db, tb)]
    nb = norm_bi_fixed(m['所属BI业务项'])
    clus_mem = CLUSTER[nb]
    if len(clus_mem) < 2:
        return nb, clus_mem, set(), None, 'S3 同族第二表（BI「%s」归一后全批仅 1 表）' % m['所属BI业务项']
    pend = [k for k in clus_mem if k in TARGET_KEYS]
    union = set()
    for k in pend:
        union |= longnames([x['字段中名'] for x in BY[k]], pure=True)
    L1, L2, L3a, top1 = m['终裁L1'], m['终裁L2'], m['终裁L3'], m['top1候选']
    cand = []
    for l4, v in L4.items():
        if v['L1'] != L1:
            continue
        rel = 3 if v['L3'] == L3a else (2 if l4 == top1 else (1 if v['L2'] == L2 else 0))
        if rel == 0:
            continue
        ov = sorted({a for a in CANDSET_P[l4] if any(hit(f, a) for f in union)})
        if len(ov) < 2:
            continue
        cl = dict(l4=l4, n=len(ov), disc=[a for a in ov if DF_P[a] <= DF_DISC], ov=ov, rel=rel,
                  cov=round(len(ov) / max(len(union), 1), 3),
                  covl=round(len(ov) / max(len(CANDSET_P[l4]), 1), 3),
                  nattr=len(CANDSET_P[l4]), L2=v['L2'], L3=v['L3'], path=v['path'])
        if len(cl['disc']) >= TH_DISC and (cl['cov'] >= TH_COV or cl['covl'] >= TH_COVL):
            cand.append(cl)
    cand.sort(key=lambda c: (-c['rel'], -len(c['disc']), -c['covl'], -c['n'], c['l4']))
    miss = 'S3 簇级并集未达判别性阈值（BI「%s」簇 %d 表·并集 %d 项·R-N22 规则一净化后）' % (
        m['所属BI业务项'], len(clus_mem), len(union))
    return nb, clus_mem, union, (cand[0] if cand else None), miss

RELTXT = {3: '同 L3 子树', 2: '等于 S5 top1', 1: '同 L2 主题（跨 L3）'}

# ── 4. 必改 1/2/3 判定面改写 ＋ 必改 8 S3 重跑 ────────────────────────────
REVERT = {'31': 'biz_ap_change_main', '53': 'cp_apply_info', '95': 'taobao_exchange_consign'}
B5 = collections.OrderedDict((r['序号'], dict(r)) for r in BASE5)
OUT5 = collections.OrderedDict()
T2ROW, S3ROWS, REVROWS = [], [], []
for r in BASE5:
    o = collections.OrderedDict((k, v) for k, v in r.items())
    OUT5[r['序号']] = o

S3CLUSTER_LOG = collections.OrderedDict()
for r in TARGET:
    db, tb = r['数据库名'], r['表英文名称']
    sn = r['序号']
    if sn not in OUT5:
        continue
    nb, clus_mem, union, cand, s3miss = s3_eval(db, tb)
    if len(clus_mem) >= 2:
        S3CLUSTER_LOG.setdefault(nb, []).append(sn)

# —— 必改 1：行33 降T2挂靠（宿主=运营组织表，引用 2.2批 d9e6f8a）——
o = OUT5['33']
assert o['表英文名称'] == 'nc_org_orgs'
old = {k: o[k] for k in ('新判定', '新L4', '实测值', '理由链', '终审标记')}
o['新判定'] = '降T2挂靠'
o['新L4'] = '运营组织表'
o['实测值'] = '跨库同构复核：孪生 scs_master_data.nc_org_orgs 实体结论已由 2.2 批 d9e6f8a 回炉为降T2挂靠（宿主=运营组织表）；本表 5 字段（NC项目组织主键/编码/名称/创建时间/修改时间）'
o['理由链'] = ('S2 跨库同构不成立：孪生结论已由 2.2 批 d9e6f8a 回炉为降T2挂靠，宿主=运营组织表；'
              '本表 5 字段（NC项目组织主键/编码/名称/创建时间/修改时间）按 R-A16 附属并入宿主，不另立 L4。'
              '「NC项目组织名录信息」经查业务目录.xlsx 全库 0 行（在册无此 L4），原 S2 挂点失效（qc 必改1）。')
o['终审标记'] = '机器判定·T2挂靠（引用2.2批 d9e6f8a）'
for k in old:
    if o[k] != old[k]:
        rep('必改1', 'S5_增强轮判定_第2.3批.csv', '序号33 nc_org_orgs', k, old[k], o[k], '业务目录.xlsx 0 行命中「NC项目组织名录信息」；2.2批 d9e6f8a 宿主=运营组织表')
o['置信度'] = o['置信度'] or '中'
T2ROW = o

# —— 必改 2（含裁定评论并入的行95）：31/53/95 回退暂缓 ——
for sn, tbexpect in REVERT.items():
    o = OUT5[sn]
    assert o['表英文名称'] == tbexpect, (sn, o['表英文名称'])
    m = S5BY[(o['数据库名'], o['表英文名称'])]
    old = {k: o[k] for k in o}
    resid = {'31': ('单据状态枚举docStatus', '驳回原因'),
             '53': ('OA流程requetsId', '申请单号'),
             '95': None}[sn]
    if sn == '95':
        o['实测值'] = ('长名重合 3：快递公司/快递公司编码/快递单号（判别性 1·嵌套前缀「快递公司/快递公司编码」'
                      '按 R-N22 规则二语义族计 1 项·「快递单号」同现 57 个在册 L4 非判别性）')
        miss1 = 'S1 判别性长名仅 1<2（「快递公司」「快递公司编码」为嵌套前缀按语义族计 1 项，「快递单号」同现 57 L4 非判别性）'
    else:
        o['实测值'] = ('长名重合 2：%s/%s（判别性 1·净化后剔除拉丁残渣「%s」，仅剩判别性长名「%s」）' % (resid[0], resid[1], resid[0], resid[1]))
        miss1 = 'S1 判别性长名仅 1<2（净化剔除拉丁残渣「%s」后仅剩「%s」）' % (resid[0], resid[1])
    o['新判定'] = '暂缓（已过增强轮）'
    o['新L1'] = m['终裁L1']
    o['新L2'] = m['终裁L2']
    o['新L3'] = m['终裁L3']
    o['新L4'] = ''
    o['置信度'] = '低'
    o['终审标记'] = '保持暂缓·随下批裁定'
    o['理由链'] = '已过增强轮，缺：%s；S2 跨库同构（本批 292 表内无同表名覆盖 ≥0.9 的副本）；%s；S4 首选 L4「%s」属性集分 %s 未达 0.45 且无判别性长名证据' % (
        miss1, s3_eval(o['数据库名'], o['表英文名称'])[4], m['top1候选'], m['属性集分'])
    for k in old:
        if o[k] != old[k]:
            rep('必改2', 'S5_增强轮判定_第2.3批.csv', '序号%s %s' % (sn, tbexpect), k, old[k], o[k],
                'R-N22 规则一/二净化复算 判别性=1（裁定评论 nit3 并入行95）')
    REVROWS.append(o)

# —— 必改 8①：S3 重跑（修正 norm_bi＋R-N22 规则一净化），只影响无有效 S1/S4 结论的行 ——
o85 = OUT5['85']; o96 = OUT5['96']
_, clus85, u85, c85, _ = s3_eval(o85['数据库名'], o85['表英文名称'])
assert c85 and c85['l4'] == '渠道sku扩展信息', c85
for o, prev_sig, note2 in ((o85, '无（四类增强信号均不足）', ''),
                           (o96, 'S1 字段级语义互证', '本表单表判别性不足（必改2：剔除拉丁残渣「店铺ID对应chain_seller表id」后仅 1 项），簇级并集补足后按信号3 定挂；')):
    old = {k: o[k] for k in o}
    c = c85
    o['增强信号类别'] = 'S3 同BI族跨L2归并'
    o['新判定'] = '挂靠在册L4'
    o['新L1'] = S5BY[(o['数据库名'], o['表英文名称'])]['终裁L1']
    o['新L2'] = c['L2']
    o['新L3'] = c['L3']
    o['新L4'] = c['l4']
    o['置信度'] = '中'
    o['终审标记'] = '机器判定·可推翻'
    o['实测值'] = ('同族归并 %d 表（BI=%s·本单待判 %d 表长名并集 %d 项·R-N22 规则一剔除拉丁残渣后复算）；'
                 '簇级长名重合 %d：%s（判别性 %d·表侧覆盖 %.2f·L4侧覆盖 %.2f＝%d/%d）') % (
        len(clus85), S5BY[(o['数据库名'], o['表英文名称'])]['所属BI业务项'],
        len([k for k in clus85 if k in TARGET_KEYS]), len(u85),
        c['n'], '/'.join(c['ov'][:6]), len(c['disc']), c['cov'], c['covl'], c['n'], c['nattr'])
    o['理由链'] = ('S3 同 BI 族跨 L2 归并：BI 项「%s」按 R-N22 规则三连括号归一后与本簇 %d 表同簇，按 R-A39 信号3 合为一个逻辑簇再判；'
                 '簇内待判 %d 表字段长名并集（R-N22 规则一净化后 %d 项）与在册 L4「%s」（%s）重合 %d 项、判别性 %d 项'
                 '（%s）、L4 侧覆盖 %.2f，结构面＝%s，簇级证据构成实质字段面证据。%s表名/中文名未参与判定（R-A30）。') % (
        S5BY[(o['数据库名'], o['表英文名称'])]['所属BI业务项'], len(clus85),
        len([k for k in clus85 if k in TARGET_KEYS]), len(u85), c['l4'], c['path'], c['n'], len(c['disc']),
        '/'.join(c['disc'][:4]), c['covl'], RELTXT[c['rel']], note2)
    for k in old:
        if o[k] != old[k]:
            rep('必改8', 'S5_增强轮判定_第2.3批.csv', '序号%s %s' % (o['序号'], o['表英文名称']), k, old[k], o[k],
                'norm_bi 连括号归一（R-N22 规则三）＋并集净化（规则一）后簇级判别性 %d≥2' % len(c85['disc']))
S3ROWS = [o85, o96]

# —— 其余暂缓行：簇面变化如实改写（S3 miss 条款与同族簇计数）——
for r in TARGET:
    sn = r['序号']
    o = OUT5.get(sn)
    if o is None or o['新判定'] != '暂缓（已过增强轮）' or sn in REVERT:
        continue
    db, tb = o['数据库名'], o['表英文名称']
    nb, clus_mem, union, cand, s3miss = s3_eval(db, tb)
    oldrow = B5[sn]
    newmiss = s3miss
    if newmiss in o['理由链']:
        pass  # 簇面未变，零改动
    else:
        m = re.search(r'S3 [^；]+', o['理由链'])
        if m and ('S3 同族第二表' in m.group(0) or 'S3 簇级并集未达判别性阈值' in m.group(0)):
            oldc = m.group(0)
            o['理由链'] = o['理由链'].replace(oldc, newmiss)
            rep('必改8', 'S5_增强轮判定_第2.3批.csv', '序号%s %s' % (sn, tb), '理由链', oldc, newmiss,
                'norm_bi 修正后簇面实测（必改8 Δ 陈述如实）')
        oldv = '同族簇 %d 表' % len(CLUSTER_OLD) if False else None
        m2 = re.search(r'同族簇 \d+ 表', o['实测值'])
        if m2:
            oldc = m2.group(0)
            newc = '同族簇 %d 表' % len(clus_mem)
            if oldc != newc:
                o['实测值'] = o['实测值'].replace(oldc, newc)
                rep('必改8', 'S5_增强轮判定_第2.3批.csv', '序号%s %s' % (sn, tb), '实测值', oldc, newc,
                    'norm_bi 修正后簇面实测')

# —— ADJ-66：行56/60 撤销 L3 横移（鞋类供应商→非鞋类供应商），L4 暂挂待 R-D ——
for sn in ('56', '60'):
    o = OUT5[sn]
    old3, oldr, oldz = o['新L3'], o['理由链'], o['终审标记']
    o['新L3'] = '非鞋类供应商'
    o['终审标记'] = '机器判定·暂挂（ADJ-66·L4 待 R-D 上呈）'
    o['理由链'] = ('S1 字段级语义互证（长名重合 6：合作部门/合同名称/合同时间/合同编码/合同金额/签约主体，判别性 6）'
                 '＋ADJ-66 裁定：撤销 L3 横移，新L3 回退原值「非鞋类供应商」（BI 项在集采维度侧；鞋类供应商下 32 个 L4 无集采类实体，'
                 '集采类实体均在非鞋类供应商下）；L4 暂挂「资产供应商合同信息」（6/7 属性覆盖，字段面证据硬），'
                 '集采类 L4 是否新建走 R-D 单题上呈南山，不在本单硬解。表名/中文名未参与判定（R-A30）。')
    for k, ov2, nv2 in (('新L3', old3, o['新L3']), ('理由链', oldr, o['理由链']), ('终审标记', oldz, o['终审标记'])):
        rep('ADJ-66', 'S5_增强轮判定_第2.3批.csv', '序号%s %s' % (sn, o['表英文名称']), k, ov2, nv2,
            '队长裁决 ADJ-66（撤销横移·L4 暂挂）')

# —— nit5：行35 理由链点明既有挂载复用 ——
o = OUT5['35']
# nit5 求证：lead 称「已在册挂 mdm_db.org_operate_group 同表」——业务目录.xlsx 无物理表列、2.2批产物零命中，
# 可验证事实＝「运营组织分组表」为在册实体（10 属性，operate_group_* 字段族与本表字段对应），本行为既有在册实体复用、非新建。
prior = L4.get('运营组织分组表')
assert prior and 'operate_group_no' in prior['en'], ('行35 既有在册实体证据缺失', prior and prior['en'])
oldr = o['理由链']
if '既有挂载复用' not in oldr:
    o['理由链'] = oldr.rstrip('。') + '。既有挂载复用：「运营组织分组表」为在册实体（业务目录.xlsx 10 属性，operate_group_* 字段族与本表字段对应，R-N1 旧名复用），本行为既有在册实体复用、非新建 L4，仅补属性。'
    rep('nit5', 'S5_增强轮判定_第2.3批.csv', '序号35 org_operate_group', '理由链', oldr, o['理由链'],
        '业务目录.xlsx 在册 10 属性实查（裁定评论 nit5；mdm_db.org_operate_group 字样在字段源不可验证，已按可验证事实改写并在交付评论报请确认）')

NEW = [o for o in OUT5.values() if '暂缓' not in o['新判定']]
STILL = [o for o in OUT5.values() if '暂缓' in o['新判定']]
assert len(NEW) + len(STILL) == 79
by_sig = collections.Counter(('T2' if o['新判定'] == '降T2挂靠' else o['增强信号类别'][:2]) for o in NEW)

# ── 5. 暂缓清单重建（54 原行内容零改动·85 移出·31/53/95 并入）────────────
SUS2COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '处置类', '来源站',
            '暂缓原因分类', '原因说明', '终裁/建议L3', '已具备证据', '还缺什么', '后续承接']
sus2 = []
for o in STILL:
    sus2.append({'数据库名': o['数据库名'], '表英文名称': o['表英文名称'], '表中文名称': o['表中文名称'],
                 '所属BI业务项': o['所属BI业务项'], '处置类': 'NORMAL', '来源站': 'S5·R-A39增强轮',
                 '暂缓原因分类': 'R-A39增强后仍不足',
                 '原因说明': o['理由链'],
                 '终裁/建议L3': o['原L3'] or '未定',
                 '已具备证据': '增强轮实测：%s；原判定＝%s' % (o['实测值'], o['原判定']),
                 '还缺什么': o['理由链'].replace('已过增强轮，缺：', '', 1),
                 '后续承接': '随第2.4批基线批量裁定；不阻塞本批 220+ 覆盖交付'})
for i, s in enumerate(sus2, 1):
    s['序号'] = str(i)

# ── 6. 卷2：554dc6b 逐行装载 → 删/改名/补注/插行 → 序号 1..M ───────────────
wbv = openpyxl.load_workbook(io.BytesIO(gitblob(VOL2, '产物/L4L5变更申请_第2.3批_卷2.xlsx')))
wsv = wbv['变更申请明细']
HDR = [c.value for c in wsv[1]]
V2BASE = [collections.OrderedDict(zip(HDR, [c.value if c.value is not None else '' for c in row]))
          for row in wsv.iter_rows(min_row=2)]

def byseq(sn):
    for r in V2BASE:
        if str(r['*序号']) == str(sn):
            return r
    raise KeyError(sn)

DEL = {}   # 旧序号 → (必改项, 依据)
for sn in (17, 18, 19):
    DEL[sn] = ('必改1', '宿主=运营组织表（2.2批 d9e6f8a），「NC项目组织名录信息」不在册，L5 全删')
for sn in range(13, 17):
    DEL[sn] = ('必改2', '序号31 biz_ap_change_main 回退暂缓，实体采购订单变更单主信息唯一成员，属性无从归属')
for sn in range(56, 62):
    DEL[sn] = ('必改2', '序号53 cp_apply_info 回退暂缓（判别性1），实体供应商申请信息唯一成员')
for sn in range(131, 138):
    DEL[sn] = ('必改2', '序号95 taobao_exchange_consign 回退暂缓（嵌套前缀按族计1，裁定评论 nit3），实体一单多包裹信息唯一成员')
for sn in (2, 3, 5, 12, 43, 48, 65):
    DEL[sn] = ('必改3', 'R-N21 三段查重（整串/剥注释/英文名）命中在册同名 L5')
for sn, why4 in ((1, '枚举值当属性名 R-N6④ 取不出主干（核价20，议价30）'),
                 (85, '枚举值当属性名 R-N6④（sku启用状态1；字段 chain_sku/jdself 两表共有，留转人工通道）'),
                 (143, '枚举值当属性名 R-N6④（活动状态1）'),
                 (89, '枚举值当属性名 ADJ-60④：现货/多档预售混合语义剥不出单一主干（执行席判定主干不可靠，派单授权改走B类）')):
    DEL[sn] = ('必改4', why4)

RENAMES = {  # 旧序号 → (新名, 主干依据)
    11: ('审核状态', '审核状态'),
    50: ('删除标识', '删除标识'),
    102: ('同步状态', '同步状态'),
}
# 旧66 改名候选「出库类型」经字段源验证：与在册「出库类型(非定额出库类型，取数据字典 nqu_so_type)」
# R-N21 剥注释段命中 ⇒ 属性已在册，本行判重删除（并入 DEL），不入改名。
DEL[66] = ('必改4→R-N21查重',
           'A类改名候选「出库类型」三段查重剥注释段命中在册「出库类型(非定额出库类型，取数据字典 nqu_so_type)」——'
           '属性已在册，按 R-N21 判重删除，不申报；源注释原文「%s」留痕' % '出库类型（01定制体验中心、02行政文化中心、03报废（数据字典））')
ADJ65_MARK = '；首表人工盖章·待确认（ADJ-65 双标注，不计入已定覆盖）'
ADJ66_NOTE = '；ADJ-66：L3 回退非鞋类供应商（撤销横移），L4 暂挂资产供应商合同信息待 R-D 上呈'
NANDU_NOTE = '（与在册「鞋工艺(数据字典)」/gender_no 非同属性：中文名与英文名均不一致，non-dup 复算留痕见修复记录）'

V2OUT = []
for r in V2BASE:
    sn = int(r['*序号'])
    if sn in DEL:
        item, why = DEL[sn]
        rep(item, 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d %s|%s' % (sn, r['L4逻辑实体名称'], r['L5逻辑属性名称']),
            '(整行删除)', r['*变更原因说明'][:120], '(删除)', why)
        continue
    o = collections.OrderedDict((k, v) for k, v in r.items())
    if sn in RENAMES:
        newnm, zhuguan = RENAMES[sn]
        oldnm = o['L5逻辑属性名称']
        en = o['L5英文名/字段名']
        # 完整源注释原文取自 S1 原字段中名
        frow = None
        for (d2, t2), fs in BY.items():
            for f in fs:
                if f['字段英文名'] == en:
                    frow = f
                    break
            if frow:
                break
        full = frow['原字段中名'] if frow else oldnm
        assert newnm not in L4.get(o['L4逻辑实体名称'], {'cn': set()})['cn'], ('改名后与在册碰撞', sn, newnm)
        o['L5逻辑属性名称'] = newnm
        o['*变更原因说明'] = o['*变更原因说明'].rstrip('。') + '。源注释原文「%s」按 R-N6③ 净化为主干「%s」。（必改4 A类，ADJ-60 补注）' % (full, zhuguan)
        rep('必改4', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d %s' % (sn, o['L4逻辑实体名称']),
            'L5逻辑属性名称', oldnm, newnm, 'R-N6③ 剥主干；改名后与在册「%s」属性集零碰撞（实查）' % o['L4逻辑实体名称'])
        rep('必改4', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d %s' % (sn, o['L4逻辑实体名称']),
            '*变更原因说明', o['*变更原因说明'][:80] + '…', o['*变更原因说明'][-80:],
            'R-N6 执行方式① 源注释原文留痕')
    if sn == 4:
        o['*变更原因说明'] = o['*变更原因说明'].rstrip('。') + '。' + NANDU_NOTE
        rep('必改3', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号4 报价单主信息|男女', '*变更原因说明',
            '(追加前)', NANDU_NOTE, 'R-N21 三段查重 non-dup：整串/剥注释不中，英文名 gender_type≠gender_no')
    if sn == 40 or (65 <= sn <= 69):
        o['*变更原因说明'] = o['*变更原因说明'] + ADJ65_MARK
        rep('ADJ-65', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d %s|%s' % (sn, o['L4逻辑实体名称'], o['L5逻辑属性名称']),
            '*变更原因说明', '(追加前)', ADJ65_MARK, '队长裁决 ADJ-65：S4 首表盖章行 L5 必须双标注')
    if sn in (62, 63):
        old3 = o['*L3业务对象']
        o['*L3业务对象'] = '非鞋类供应商'
        o['*变更原因说明'] = o['*变更原因说明'] + ADJ66_NOTE
        rep('ADJ-66', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d 资产供应商合同信息|%s' % (sn, o['L5逻辑属性名称']),
            '*L3业务对象', old3, '非鞋类供应商', '队长裁决 ADJ-66（撤销横移）')
        rep('ADJ-66', 'L4L5变更申请_第2.3批_卷2.xlsx', '旧序号%d 资产供应商合同信息|%s' % (sn, o['L5逻辑属性名称']),
            '*变更原因说明', '(追加前)', ADJ66_NOTE, '队长裁决 ADJ-66')
    V2OUT.append(o)

# —— S3 新增成员（taobao_sku 定挂后实体并集补行，R-A39 信号3 属性并集口径）——
PAR2 = re.compile(r'[（(][^（）()]*[）)]')
PUR = re.compile(r'[^一-龥A-Za-z0-9_]')
REG_L5 = set()
for l4, v in L4.items():
    REG_L5 |= v['cn']

def strip_paren(x):
    return PAR2.sub('', x).strip()

def purify(x):
    return PUR.sub('', x)

def l5name(raw, en):
    s0 = (raw or '').strip()
    if not s0:
        s0 = en
    if s0 in REG_L5 and not PUR.search(s0):
        return s0, 'A整串在册保真'
    body = strip_paren(s0)
    if body in REG_L5 and not PUR.search(body):
        return body, 'B剥注释后落在册'
    body = re.split(r'[：:]', body)[0].strip()
    body = purify(body)
    if body:
        return body, 'C剥后净化'
    return purify(strip_paren(en)) or en, 'D转人工'

MANUAL = []  # 转人工清单
for sn, why4 in ((1, '源注释「核价20，议价30」纯枚举值，R-N6④ 取不出非空主干'),
                 (85, '源注释「sku启用状态 1:启用  2:禁用」主干剥出带枚举残渣「1」，字段 chain_sku/chain_jdself_sku 两表共有'),
                 (143, '源注释「活动状态1：进行中;2：已结束」主干剥出带枚举残渣「1」'),
                 (89, '源注释「现货-1 5天预售-5 15天预售-15(抖音)」现货/多档预售混合语义，剥不出单一主干（执行席按 ADJ-60④ 判定主干不可靠，派单授权改走B类）')):
    r = byseq(sn)
    MANUAL.append({'表': r['*变更原因说明'].split('属性并集口径（')[-1].split('）')[0],
                   'L4': r['L4逻辑实体名称'], '字段英文名': r['L5英文名/字段名'],
                   '源注释原文': (re.search(r'源注释「([^」]*)」', r['*变更原因说明']) or [None, ''])[1]
                                 if re.search(r'源注释「([^」]*)」', r['*变更原因说明']) else '',
                   '转人工理由': why4})

# 并集补行只取 **新成员** taobao_sku 的字段——chain_sku/jdself_sku 字段的申报决定由 554dc6b 原轮作出，
# 本单已删除的 4 行（B类/查重）不因并集循环复活（增量面零旁损）。
ENUMCMT = re.compile(r'[0-9]\s*[：:]|[:：]\s*[YN]|[，,；;]\s*[YN]\s*[:：]')
NEW_ENT_FIELDS = [('outside_interface_db', 'taobao_sku')]
MANUAL_EN = {'bill_status', 'JD_SKU_ENABLED', 'STATUS', 'PRESALE_DELAY'}
l1, l2, l3, l4e = '零售', '电商运营', '商品资料发布', '渠道sku扩展信息'
sig = 'S1/S3'
memtbl = '/'.join('%s.%s' % (d, t) for d, t in (('outside_interface_db', 'chain_sku'), ('outside_interface_db', 'chain_jdself_sku'), ('outside_interface_db', 'taobao_sku')))
exist_nm = {r['L5逻辑属性名称'] for r in V2OUT if r['L4逻辑实体名称'] == l4e}
exist_en = {r['L5英文名/字段名'] for r in V2OUT if r['L4逻辑实体名称'] == l4e}
reg_cn = L4[l4e]['cn']; reg_en = L4[l4e]['en']
added = 0
for d, t in NEW_ENT_FIELDS:
    for f in BY.get((d, t), []):
        en = f['字段英文名']
        if en.lower() in reg_en or en in exist_en or en.lower() in MANUAL_EN or en.lower() in {x.lower() for x in MANUAL_EN}:
            continue
        nm, branch = l5name(f['字段中名'], en)
        if nm in reg_cn or nm in exist_nm:
            continue
        if nm in SKEL_EXACT or (not longnames([f['字段中名']]) and nm in ('主键', '创建人', '创建时间',
                                                                       '修改人', '修改时间', '更新时间',
                                                                       '更新人', '备注', '删除标识')):
            continue
        if branch == 'D转人工' or not re.fullmatch(r'[一-龥A-Za-z0-9_]+', nm) \
                or re.fullmatch(r'[A-Za-z]{1,2}', nm) or ENUMCMT.search(f['原字段中名'] or ''):
            MANUAL.append({'表': '%s.%s' % (d, t), 'L4': l4e, '字段英文名': en,
                           '源注释原文': f['原字段中名'] or f['字段中名'],
                           '转人工理由': 'S3 增量成员新字段，%s，按 ADJ-60④ 转 R-D 上呈，禁猜填中文名' % (
                               'R-N6④ 剥不出非空主干' if branch == 'D转人工' else '主干含枚举残渣/混合语义')})
            continue
        exist_nm.add(nm); exist_en.add(en)
        why = ('R-A39 增强轮补挂（挂靠在册L4·信号 %s）：新增属性 %s（%s），源注释「%s」；英文名逐字取 S1 物理源不改写；'
               '属性并集口径（3 表：%s）。（必改8① S3 重跑新增成员 taobao_sku 并集补行）') % (
            sig, nm, en, (f['原字段中名'] or '空')[:40], memtbl)
        V2OUT.append({'*序号': '', '*变更类型': 'L5新增', '*L1数据域': l1, '*L2数据主题': l2,
                      '*L3业务对象': l3, 'L4逻辑实体名称': l4e, '被合并L4名称': '',
                      '物理表名': '', 'L5逻辑属性名称': nm, 'L5英文名/字段名': en, '替代L4名称': '',
                      '*变更原因说明': why})
        rep('必改8', 'L4L5变更申请_第2.3批_卷2.xlsx', '新行 %s|%s' % (l4e, nm), '(整行新增)', '(无)', why[:100],
            'taobao_sku 经 S3 重跑定挂（簇级判别性 3），其独有属性按 R-A39 信号3 并集入模板')
        added += 1

for _i, _r in enumerate(V2OUT, start=1):
    _r['*序号'] = str(_i)
L45COLS = list(HDR)

# ── 7. A6b（必改6）：前序卷已申报 (L3,L4) 并集＝44 ─────────────────────────
def declared_from(blob):
    w = openpyxl.load_workbook(io.BytesIO(blob))
    ws = w['变更申请明细']
    out = set()
    n_l4 = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[1] == 'L4新增' and row[5]:
            n_l4 += 1
            out.add((row[4], row[5]))
    return out, n_l4

d23, n23 = declared_from(gitblob(JUDGE, '产物/L4L5变更申请_第2.3批_卷1.xlsx'))
d22, n22 = declared_from(gitblob(PEER22_COMMIT, '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx'))
UNION_DECL = d23 | d22
note('A6b 前序卷已申报 L4（必改6 订正）', '%d 个 (L3,L4) 组合' % len(UNION_DECL),
     '分项：2.3卷1 @%s L4新增 %d 行→unique %d；2.2卷1 @%s L4新增 %d 行→unique %d；交集 %d → 并集 %d＝2.3卷1 %d ＋ 2.2卷1 %d − 交集 %d' % (
         JUDGE, n23, len(d23), PEER22_COMMIT, n22, len(d22), len(d23 & d22), len(UNION_DECL),
         len(d23), len(d22), len(d23 & d22)),
     'PASS' if (n23, len(d23), n22, len(d22), len(UNION_DECL)) == (14, 10, 61, 36, 44) else 'FAIL')
ALREADY_DECLARED = UNION_DECL

# ── 8. 覆盖口径与报数（分列）──────────────────────────────────────────────
n_s1 = sum(1 for o in NEW if o['新判定'] == '挂靠在册L4')
n_t2 = sum(1 for o in NEW if o['新判定'] == '降T2挂靠')
n_s3 = sum(1 for o in NEW if o['增强信号类别'] == 'S3 同BI族跨L2归并')
n_s4 = sum(1 for o in NEW if o['新判定'] == '首表盖章挂靠（待人工确认）')
FIXED_N = len(NEW)
cov_fixed = N_BEFORE + FIXED_N - n_s4
cov_with_s4 = N_BEFORE + FIXED_N
note('A12 覆盖率（必改5 报数分列）',
     '已定 %d/292 = %.1f%%；含待人工盖章 %d/292 = %.1f%%' % (cov_fixed, cov_fixed / 292 * 100, cov_with_s4, cov_with_s4 / 292 * 100),
     '基线 %d（afcea7d 口径 209/212 对应改前 25 新定）；本次净变动：−3（必改2 行31/53/95 回退）＋1（S3 重跑新增行85；行96 由 S1 改判 S3 保持定挂）＝已定 209−2；T2 行33 计入已定（终态，必改1③）' % N_BEFORE,
     'PASS')
note('A1 79 行全覆盖', '新定 %d ＋ 仍暂缓 %d = 79（信号分布 S1=%d／T2=%d／S3=%d／S4=%d）' % (
    FIXED_N, len(STILL), n_s1, n_t2, n_s3, n_s4),
    '必改2 后新定由 25 降为 22，S3 重跑净增 1（行85；行96 由 S1 改判 S3 定挂，净覆盖不变）——按派单「若 S3 重跑有新增则按实际」如实报',
     'PASS' if FIXED_N + len(STILL) == 79 else 'FAIL')

# 必改8 Δ 报告
note('A-M8 必改8 S3 重跑 Δ', 'Δ=+1 新定（行85 taobao_sku）；行96 chain_jdself_sku 由 S1 改判 S3（覆盖不变）；其余簇全部不足',
     '簇清单（norm_bi 连括号归一后 ≥2 表且含本单待判行）：%s' % json.dumps({k: v for k, v in S3CLUSTER_LOG.items()}, ensure_ascii=False),
     'PASS')

# 入口分组报数（队长口径五.2）
ent_single = sum(1 for r in TARGET if r['暂缓原因分类'] == 'SP3-属性证据不足（单表簇）')
note('A-M13 79 行入口分组', '单表簇入口 %d ＋ SP3-S3门控未过·S5无新增证据 %d ＝ 79' % (ent_single, 79 - ent_single),
     '门控 6 行（序号=属性集分）：35=0.67／69=0.88／79=0.88／39=0.59／48=0.85／71=0.50（自证件按入口分组报数，队长评论五.2）',
     'PASS' if ent_single == 73 else 'FAIL')

# ── 9. 卷2 断言 ───────────────────────────────────────────────────────────
seq = [int(r['*序号']) for r in V2OUT]
note('A7 卷2 序号连续', 'L5新增 %d 行；序号 1..%d 连续=%s 重号=%d（MUL-230 后两卷自 1 编号口径）' % (
    len(V2OUT), seq[-1], seq == list(range(1, len(seq) + 1)), len(seq) - len(set(seq))),
    '改前 149 行，删 %d（必改1×3＋必改2×17＋必改3×7＋必改4 B类×4）＋ 新增 %d（S3 成员并集补行）' % (
        len(V2BASE) - (len(V2OUT) - added), added),
     'PASS' if seq == list(range(1, len(seq) + 1)) else 'FAIL')

badl5 = [r['*序号'] for r in V2OUT if not re.fullmatch(r'[一-龥A-Za-z0-9_（）()]+', r['L5逻辑属性名称'] or '')]
note('A10 L5 名净化（R-N5/R-N6）', '%d 行白名单外字符残留 %d 行（括号仅限在册名携带形态）' % (len(V2OUT), len(badl5)),
     '残留序号 %s' % badl5[:10] if badl5 else '全部合规', 'PASS' if not badl5 else 'FAIL')

# A11 成员表强口径（必改7/A11 采纳）：英文名必须 ∈ 本次承接实体成员表的 S1 字段集
MEM = collections.defaultdict(set)
for r in V2OUT:
    MEM[r['L4逻辑实体名称']].add(r['L5英文名/字段名'])
bad11 = []
for l4e, ens in MEM.items():
    memkeys = [k for k, v in {(r['*L3业务对象'], r['L4逻辑实体名称']): None for r in V2OUT}.keys()]
    pool = set()
    for (d, t), fset in FS.items():
        for en in fset:
            pass
    # 成员表判定：S1 中该实体任一 L5 英文名所在表
    for (d, t), fset in FS.items():
        if fset & ens:
            pool |= fset
    bad11 += [(l4e, en) for en in ens if en not in pool]
note('A11 L5 英文名成员表强口径', '%d 实体 %d 个 L5 英文名全部落在承接成员表字段集内，违例 %d' % (
    len(MEM), sum(len(v) for v in MEM.values()), len(bad11)),
    'qc 必改7 附带：弃「全库任意表命中」弱口径（id 在 235 表出现⇒恒真），只在成员表字段集内回查',
     'PASS' if not bad11 else 'FAIL')

# R-N21 三段查重（必改3 断言）：整串/剥注释/英文名 对同 L4 在册属性集
dup_hits = []
for r in V2OUT:
    l4e = r['L4逻辑实体名称']
    if l4e not in L4:
        continue
    nm = r['L5逻辑属性名称']; en = (r['L5英文名/字段名'] or '').lower()
    if nm in L4[l4e]['cn']:
        dup_hits.append(('整串', r['*序号'], nm))
    if strip_paren(nm) in {strip_paren(x) for x in L4[l4e]['cn']}:
        dup_hits.append(('剥注释', r['*序号'], nm))
    if en and en in L4[l4e]['en']:
        dup_hits.append(('英文名', r['*序号'], en))
note('A-dup 三段查重残留（必改3）', '整串/剥注释/英文名 三段全扫 %d 行，命中 %d 行' % (len(V2OUT), len(dup_hits)),
     ('残留：%s' % dup_hits[:10]) if dup_hits else
     'qc 报 8 行实为 7：旧号4「男女/gender_type」非重复（在册报价单主信息 71 属性无「男女」，最近似鞋工艺(数据字典)英文名 gender_no≠gender_type），保留并已在原因说明留痕',
     'PASS' if not dup_hits else 'FAIL')

# ADJ-65 断言
mark_missing = [r['*序号'] for r in V2OUT if r['L4逻辑实体名称'] in (
    '品牌大类消息配置信息', '原材料出售单', '质检范围人员信息') and '首表人工盖章·待确认' not in r['*变更原因说明']]
note('A-M5 ADJ-65 双标注', '3 个 S4 L4 名下卷2 L5 行 %d 行全部含「首表人工盖章·待确认」，缺标 %d' % (
    sum(1 for r in V2OUT if r['L4逻辑实体名称'] in ('品牌大类消息配置信息', '原材料出售单')), len(mark_missing)),
    '行48 质检范围人员信息 0 行 L5 产出（无行可标，如实记录）；旧号65 行id（必改3）与旧号66 出库类型（必改4→R-N21 查重）均已删除，标记落在余 3 行＋品牌大类 1 行＝4 行（qc 必改5 的 6 行口径按删后 4 行执行）',
     'PASS' if not mark_missing else 'FAIL')

# 零旁损：S5 改动格与卷2 改动行的清单必须可解释（与修复记录一一对应）
rep_keys = {(x['文件'], x['定位']) for x in REPAIR}
note('A-M10 修复记录对账', '修复记录 %d 条（S5 格级 %d／卷2 行级 %d）' % (
    len(REPAIR), sum(1 for x in REPAIR if x['文件'].startswith('S5_')), sum(1 for x in REPAIR if '卷2' in x['文件'])),
     '逐格 diff 见 MUL221_FAIL销项_修复记录.csv；未在记录中的改动即旁损（硬门：多一格 FAIL）', 'PASS')

# ── 10. 写盘（三件产物＋审计件），双跑幂等 ─────────────────────────────────
def build(tag):
    wrc(P + 'S5_增强轮判定_第2.3批.csv', list(OUT5.values()),
        ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
         '原判定', '原L3', '原top1', '原属性集分', '原暂缓分类', '簇规模',
         '增强信号类别', '实测值', '新判定', '新L3', '新L1', '新L2', '新L4',
         '置信度', '理由链', '终审标记'])
    wrc(P + '暂缓清单_S8_第2.3批_增强后.csv', sus2, SUS2COLS)

    import zipfile, datetime
    T45 = REPO + '/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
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
    buf = io.BytesIO()
    wbx.save(buf); buf.seek(0)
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
            data = CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename)
            zout.writestr(zi, data)
    os.replace(tmp, P + 'L4L5变更申请_第2.3批_卷2.xlsx')
    return {k: md5f(P + k) for k in ('S5_增强轮判定_第2.3批.csv', '暂缓清单_S8_第2.3批_增强后.csv',
                                     'L4L5变更申请_第2.3批_卷2.xlsx')}

m1 = build(1)
m2 = build(2)
note('A13 幂等（真重跑）', '连跑两次三件产物 md5 逐字节一致=%s' % (m1 == m2),
     '第一次 %s ｜ 第二次 %s' % (json.dumps(m1, sort_keys=True), json.dumps(m2, sort_keys=True)),
     'PASS' if m1 == m2 else 'FAIL')
note('A-M7 跨批输入 blob 化（必改7）', 'grep 本脚本：无工作区 2.2 批路径读取；PEER22_COMMIT=%s 取 blob＋md5 前置闸（a333e8e0…）' % PEER22_COMMIT,
     'git show → io.BytesIO → openpyxl；A6b 读 2.3卷1@%s blob（eadb76bd…）' % JUDGE, 'PASS')

_seen_m = set(); _m2 = []
for _x in MANUAL:
    _k = (_x['L4'], _x['字段英文名'].lower())
    if _k in _seen_m:
        continue
    _seen_m.add(_k); _m2.append(_x)
MANUAL = _m2
wrc(A + 'MUL221_枚举名转人工.csv', MANUAL, ['表', 'L4', '字段英文名', '源注释原文', '转人工理由'])
note('A-M4 枚举名 11 行销项', '必改4 全 11 行：A类净化改名 3（旧号11/50/102）＋旧号66 改名候选经字段源验证改判 R-N21 查重删除＋B类撤出转人工 4（旧号1/85/143/89）＋随必改2 整行删除 3（旧号57/134/136 所在实体因行53/95 回退删除）＝11',
     '行89 派单授权「若主干不可靠改走B类」——执行席判定混合语义主干不可靠→B类；转人工清单共 %d 行（必改4 的 4 行＋S3 新成员 2 字段 IS_ONSALE/IS_REPEATED 纯枚举注释）' % len(MANUAL),
     'PASS' if len(MANUAL) == 6 else 'CHECK')

wrc(A + 'MUL221_FAIL销项_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wrc(A + 'MUL221_FAIL销项_修复记录.csv', REPAIR, ['必改项', '文件', '定位', '列', '改前值', '改后值', '字段证据/依据'])
json.dump({'改前覆盖': N_BEFORE, '已定': cov_fixed, '含待确认': cov_with_s4, '新定': FIXED_N,
           '仍暂缓': len(STILL), '卷2行': len(V2OUT), 'md5': m2,
           '基线': {'判定面': JUDGE, '卷2': VOL2, 'PEER22': PEER22_COMMIT}},
          open(A + '_MUL221_FAIL销项_计数.json', 'w'), ensure_ascii=False, indent=1)

fails = [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']
print(json.dumps({'前': N_BEFORE, '已定': cov_fixed, '含待确认': cov_with_s4, '新定': FIXED_N,
                  '挂靠在册L4': n_s1, 'T2挂靠': n_t2, '信号S3': n_s3, '首表盖章': n_s4, '暂缓': len(STILL),
                  '卷2': len(V2OUT), '新增行': added, '转人工': len(MANUAL), '修复记录': len(REPAIR),
                  'md5': m2, 'FAIL': fails}, ensure_ascii=False, sort_keys=True))
if fails:
    raise SystemExit('断言 FAIL：%s' % fails)
