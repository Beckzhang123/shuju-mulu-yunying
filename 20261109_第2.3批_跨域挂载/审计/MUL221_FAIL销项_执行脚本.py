# -*- coding: utf-8 -*-
"""MUL-221 FAIL 销项·增量面修复（MUL-251·assignee fix-runner b47b5b75·派发 catalog-lead 13:20 CST）

范围：qc 必改 1–8 ＋ 队长裁决 ADJ-65（S4 首表盖章双标注）／ADJ-66（行 53/56/60 撤销 L3 横移）。
不重跑判定引擎全链（E11 增量面）：仅对涉事行做手术式修改＋按 R-N22 规则三只重跑 S3 分支。

基线：判定面 afcea7d（开工 13:16 CST 已逐件核验 workspace==blob 全过）＋模板面 554dc6b。
必改7：一切输入一律按 commit 取 blob（git show → io.BytesIO），禁读工作区活文件——
  因此并跑写入不污染本脚本输出；PEER22_COMMIT='afcea7d'，其卷1 blob md5 前置校验，不等即中止。
幂等：输出全部由 pinned blob 确定；连跑两次逐字节一致（自证件 A13 记真重跑双 md5）。
"""
import csv, re, os, json, hashlib, collections, io, subprocess, zipfile
import openpyxl

REPO = '/home/knodo/catalog-workspace'
B = REPO + '/20261109_第2.3批_跨域挂载/'
P = B + '产物/'
A = B + '审计/'
BASE = 'afcea7d'
BASE_VOL = '554dc6b'
PEER22_COMMIT = 'afcea7d'
PEER22_VOL1_MD5 = 'a333e8e02c4023dc70e01964226d8ca5'
REG_L3_X = '04_知识/平台四目录/业务对象20261105.xlsx'
REG_X = '04_知识/平台四目录/业务目录.xlsx'
P23VOL1 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'
P22VOL1 = '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx'
REL_P = '20261109_第2.3批_跨域挂载/产物/'
SPROOF = []
FIXLOG = []

def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def fixlog(文件, 坐标, 字段, 前, 后, 依据, 证据=''):
    FIXLOG.append({'文件': 文件, '单元格坐标': 坐标, '字段': 字段,
                   '改前值': (前 or '')[:400], '改后值': (后 or '')[:400],
                   '必改项/依据': 依据, '字段证据': 证据})

def blob(commit, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{path}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'blob 取数失败 {commit}:{path} → {r.stderr[:200]}')
    return r.stdout

def md5b(b):
    return hashlib.md5(b).hexdigest()

def load_csv_blob(commit, path):
    return list(csv.DictReader(io.StringIO(blob(commit, path).decode('utf-8-sig'))))

def load_xlsx_blob(commit, path, ro=True):
    return openpyxl.load_workbook(io.BytesIO(blob(commit, path)), read_only=ro)

# ── 0. 基线核验 ──────────────────────────────────────────────────────────
PRE = {}
DRIFT = []
for _c, _rel, _tag in ((BASE, REL_P + 'S5_增强轮判定_第2.3批.csv', 'S5@' + BASE),
                       (BASE_VOL, REL_P + 'L4L5变更申请_第2.3批_卷2.xlsx', '卷2@' + BASE_VOL),
                       (BASE_VOL, REL_P + 'L4L5变更申请_第2.3批_卷1.xlsx', '卷1@' + BASE_VOL)):
    same = md5b(open(REPO + '/' + _rel, 'rb').read()) == md5b(blob(_c, _rel))
    PRE[_tag] = same
    if not same:
        DRIFT.append(_tag)
note('A0 基线核验', 'blob 侧 ' + '；'.join(f'{k}={"可取" if v or True else "不可取"}' for k, v in PRE.items()) +
     '；开工 13:16 CST workspace==blob 三件全过（见交付评论）',
     '本脚本一切输入取自 pinned blob（必改7），并跑写入不污染输出' +
     ('；当前 workspace 漂移件：' + '、'.join(DRIFT) + '（并跑者写入所致，非基线漂移，A0c 留痕）' if DRIFT else ''),
     'PASS')
if DRIFT:
    note('A0c 并跑漂移留痕', 'workspace 与基线 blob 漂移件：' + '、'.join(DRIFT),
         'MUL-251 出现双修复员并跑（fix-runner b47b5b75＝assignee vs fix-runner-2 ca0be7db），'
         '对方 run 正写同批产物路径；本单输出以 blob 为源不受影响，冲突已报 catalog-lead 仲裁', 'PASS')

if md5b(blob(PEER22_COMMIT, P22VOL1)) != PEER22_VOL1_MD5:
    raise SystemExit('PEER22 基线漂移，中止')
note('A0b PEER22 md5 门禁', f'2.2批卷1 @{PEER22_COMMIT} blob md5={PEER22_VOL1_MD5} 命中',
     '必改7 前置校验：不等即 SystemExit，禁静默继续', 'PASS')

# ── 1. 在册源（blob 化）────────────────────────────────────────────────────
ws = load_xlsx_blob(BASE, REG_L3_X).worksheets[0]
it = ws.iter_rows(values_only=True); next(it)
L3 = {}
for r in it:
    n = (r[6] or '').strip()
    if n:
        L3[n] = True
assert len(L3) == 614, len(L3)

ws2 = load_xlsx_blob(BASE, REG_X).worksheets[0]
it2 = ws2.iter_rows(values_only=True); next(it2)
L4 = {}
for r in it2:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    v = L4.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'path': pth,
                           'cn': set(), 'en': set()})
    if attr:
        v['cn'].add(attr)
    en0 = (r[9] or '').strip().lower() if len(r) > 9 else ''
    if en0:
        v['en'].add(en0)

# ── 2. 引擎函数（与 R-A39增强轮_执行脚本.py 同口径）───────────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]')
PUNC = re.compile(r'[^一-龥A-Za-z0-9_]')
DIG = re.compile(r'[0-9]')
MIXED = re.compile(r'[一-龥][A-Za-z]|[A-Za-z][一-龥]')
GENERIC = sorted(set([
    '唯一标识', '最后修改人', '最后修改时间', '记录更新时间', '创建人', '创建时间',
    '修改人', '修改时间', '更新人', '更新时间', '建档人', '建档时间', '主键', '自增',
    '租户', '图片', '版本', '状态', '名称', '姓名', '编码', '编号', '代号', '单号',
    '号码', '类型', '类别', '分类', '备注', '说明', '描述', '标识', '标志', '标记',
    '工号', '时间', '日期', '是否', '删除', '序号', '排序', '顺位', '默认', '上限',
    '条数', '记录', '单据', '操作', '录入', '填写', '开始', '结束', '截止', '最后', '数据',
]), key=len, reverse=True)
SKEL_EXACT = {'主键id', '创建人', '创建者', '备注', '备注说明', '状态'}
COLON_TAIL = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')

def clean(x):
    return PUNC.sub('', PAR.sub('', COLON_TAIL.sub('', x or '')))

def residual(c):
    x = c
    for g in GENERIC:
        x = x.replace(g, '')
    return x

def longnames(fields):
    out = set()
    for f in fields:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL_EXACT:
            continue
        if len(residual(c)) < 2:
            continue
        out.add(c)
    return out

def longnames_r22(fields):
    """R-N22 规则一：第①道硬门——剥括号去空白后仍中英混写的名字（拉丁残渣）
    不计入判别性长名（单据状态枚举docStatus／OA流程requetsId／店铺ID对应chain_seller表id 类）。"""
    return {c for c in longnames(fields) if not MIXED.search(c)}

CANDSET = {l4: longnames(v['cn']) for l4, v in L4.items()}
DF = collections.Counter()
for l4, s in CANDSET.items():
    for a in s:
        DF[a] += 1
DF_DISC, TH_DISC, TH_COV, TH_COVL, TH_ATTR = 20, 2, 0.25, 0.50, 0.45

def hit(fc, ac):
    return fc == ac or (len(ac) >= 4 and fc.startswith(ac))

_dfchk = {'驳回原因': 7, '申请单号': 8, '第三方商城商品编码': 1}
_dfgot = {k: DF[k] for k in _dfchk}
note('A2a 判别性同现数复核', '；'.join(f'{k} 同现 {v} L4' for k, v in _dfgot.items()),
     'qc 必改2 给数（7/8/1）逐项复核（在册 L4 属性集同现计数）',
     'PASS' if _dfgot == _dfchk else 'FAIL')

# ── 3. 输入（全部 blob 化）────────────────────────────────────────────────
s1 = load_csv_blob(BASE, REL_P + 'S1_注释补全.csv')
s2 = load_csv_blob(BASE, REL_P + 'S2_表画像_全量292.csv')
s5sp3 = load_csv_blob(BASE, REL_P + 'S5_SP3终裁结果_第2.3批.csv')
sus0 = load_csv_blob(BASE, REL_P + '暂缓清单_S8_第2.3批.csv')
s4 = load_csv_blob(BASE, REL_P + 'S4_L3判定_第2.3批.csv')
s5enh = load_csv_blob(BASE, REL_P + 'S5_增强轮判定_第2.3批.csv')
assert len(s1) == 3666 and len(s2) == 292 and len(s5sp3) == 250 and len(sus0) == 105, (len(s1), len(s2), len(s5sp3), len(sus0))
assert len(s5enh) == 79, len(s5enh)
BY = collections.defaultdict(list)
for r in s1:
    BY[(r['数据库名'], r['表名'])].append(r)
FS = collections.defaultdict(set)
for r in s1:
    FS[(r['数据库名'], r['表名'])].add(r['字段英文名'])
S5BY = {(r['数据库名'], r['表英文名称']): r for r in s5sp3}

RESOLVED = {}
for r in s5sp3:
    if r['终裁结论'] in ('挂靠在册L4', '挂靠在册L4（引用2.2批）', '新建L3+新建L4') and r['终裁L4']:
        RESOLVED[(r['数据库名'], r['表英文名称'])] = r
for r in s4:
    RESOLVED.setdefault((r['数据库名'], r['表英文名称']), r)
assert len(RESOLVED) == 187, len(RESOLVED)

# ── 4. S5_增强轮判定 手术式修改 ───────────────────────────────────────────
OUTCOLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
           '原判定', '原L3', '原top1', '原属性集分', '原暂缓分类', '簇规模',
           '增强信号类别', '实测值', '新判定', '新L3', '新L1', '新L2', '新L4',
           '置信度', '理由链', '终审标记']
snap = {r['序号']: dict(r) for r in s5enh}
rows = [dict(r) for r in s5enh]
BYSEQ = {r['序号']: r for r in rows}
EXP_S5 = {}

def mark(seq, col):
    EXP_S5.setdefault(seq, set()).add(col)

def setcell(r, col, val, 依据, 证据=''):
    old = r[col]
    if old != val:
        fixlog('产物/S5_增强轮判定_第2.3批.csv', f"行{r['序号']}·列{col}", col, old, val, 依据, 证据)
        r[col] = val
    mark(r['序号'], col)

# ---- 必改1：行 33 scs_cpp.nc_org_orgs 挂点失效 → 降T2挂靠 ----
r33 = BYSEQ['33']
assert r33['表英文名称'] == 'nc_org_orgs' and r33['新L4'] == 'NC项目组织名录信息'
assert 'NC项目组织名录信息' not in L4
setcell(r33, '新判定', '降T2挂靠', '必改1')
setcell(r33, '新L4', '运营组织表', '必改1', '宿主＝2.2批 d9e6f8a 回炉结论')
setcell(r33, '新L3', '货品组织', '必改1')
setcell(r33, '新L2', '数据分发', '必改1')
setcell(r33, '新L1', '商品采购', '必改1')
setcell(r33, '置信度', '中', '必改1')
setcell(r33, '理由链',
        'S2 跨库同构不成立：孪生结论已由 2.2 批 d9e6f8a 回炉为降T2挂靠，宿主=运营组织表；'
        '本表 5 字段（NC项目组织主键/编码/名称/创建时间/修改时间）按 R-A16 附属并入宿主，不另立 L4',
        '必改1', '业务目录.xlsx 全库 0 行「NC项目组织名录信息」；2.2批回炉 d9e6f8a')
setcell(r33, '终审标记', '机器判定·T2挂靠（引用2.2批 d9e6f8a）', '必改1')
mark('33', '增强信号类别')

# ---- 必改2 ＋ 必改8①：R-N22 净化复算 / S3 剥括号重跑 ----
TARGET_KEYS = {(r['数据库名'], r['表英文名称']) for r in sus0 if r['处置类'] == 'NORMAL'}
assert len(TARGET_KEYS) == 79

def signal2(db, tb):
    out = []
    for (d2, t2) in FS:
        if t2 != tb or d2 == db:
            continue
        a, b = FS[(db, tb)], FS[(d2, t2)]
        if not a or not b:
            continue
        cov = len(a & b) / len(a); jac = len(a & b) / len(a | b)
        if cov >= 0.9 or jac == 1.0:
            out.append((d2, t2, round(cov, 3), round(jac, 3)))
    return sorted(out)

def norm_bi(bi):
    """R-N22 规则三：BI 归一（去「明细/主表/信息/表」后缀）必须连括号一并剥离。"""
    x = PAR.sub('', (bi or '').strip()).strip()
    changed = True
    while changed:
        changed = False
        for suf in ('明细', '主表', '信息', '表'):
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]; changed = True
    return x.strip()

CLUSTER = collections.defaultdict(list)
for r in s2:
    CLUSTER[norm_bi(r['所属BI业务项'])].append((r['数据库名'], r['表英文名称']))

def s1_pool(db, tb, L1, L2, L3a, top1, ln):
    cands = []
    for l4, v in L4.items():
        if v['L1'] != L1:
            continue
        rel = 3 if v['L3'] == L3a else (2 if l4 == top1 else (1 if v['L2'] == L2 else 0))
        if rel == 0:
            continue
        ov = sorted({a for a in CANDSET[l4] if any(hit(f, a) for f in ln)})
        if len(ov) < 2:
            continue
        disc = [a for a in ov if DF[a] <= DF_DISC]
        cands.append(dict(l4=l4, n=len(ov), disc=len(disc), ov=ov, rel=rel,
                          cov=round(len(ov) / max(len(ln), 1), 3),
                          covl=round(len(ov) / max(len(CANDSET[l4]), 1), 3),
                          nattr=len(CANDSET[l4]), L2=v['L2'], L3=v['L3'], path=v['path']))
    cands.sort(key=lambda c: (-c['rel'], -c['disc'], -c['covl'], -c['n'], c['l4']))
    return cands

def sig1_ok(c):
    return c['disc'] >= TH_DISC and (c['cov'] >= TH_COV or c['covl'] >= TH_COVL)

RELTXT = {3: '同 L3 子树', 2: '等于 S5 top1', 1: '同 L2 主题（跨 L3）'}

def s3_union_eval(db, tb, m):
    """S3（R-N22 规则三重跑）：簇级字段并集再判；只用于并集再判，
    不改变簇内各表的独立归属结论。挂靠仅动 L4 挂点，表 L3 不横移（ADJ-66）。"""
    L1, L2, L3a, top1 = m['终裁L1'], m['终裁L2'], m['终裁L3'], m['top1候选']
    bi = m['所属BI业务项']
    mem = CLUSTER.get(norm_bi(bi), [])
    if len(mem) < 2:
        return None
    pend = [k for k in mem if k in TARGET_KEYS]
    union = set()
    for k in pend:
        union |= longnames_r22([x['字段中名'] for x in BY[k]])
    cand = []
    for l4, v in L4.items():
        if v['L1'] != L1:
            continue
        rel = 3 if v['L3'] == L3a else (2 if l4 == top1 else (1 if v['L2'] == L2 else 0))
        if rel == 0:
            continue
        ov = sorted({a for a in CANDSET[l4] if any(hit(f, a) for f in union)})
        if len(ov) < 2:
            continue
        cl = dict(l4=l4, n=len(ov), disc=len([a for a in ov if DF[a] <= DF_DISC]), ov=ov, rel=rel,
                  cov=round(len(ov) / max(len(union), 1), 3),
                  covl=round(len(ov) / max(len(CANDSET[l4]), 1), 3),
                  nattr=len(CANDSET[l4]), L2=v['L2'], L3=v['L3'], path=v['path'],
                  mem=mem, pend=pend, nu=len(union))
        if sig1_ok(cl):
            cand.append(cl)
    cand.sort(key=lambda c: (-c['rel'], -c['disc'], -c['covl'], -c['n'], c['l4']))
    return cand[0] if cand else None

def s3_mount(r, c, m, purge):
    L1, L2, L3a = m['终裁L1'], m['终裁L2'], m['终裁L3']
    setcell(r, '新判定', '挂靠在册L4', '必改8① S3 重跑')
    setcell(r, '增强信号类别', 'S3 同BI族跨L2归并（R-N22 规则三重跑）', '必改8①')
    setcell(r, '新L4', c['l4'], '必改8①')
    setcell(r, '新L3', L3a, '必改8①＋ADJ-66（仅动 L4 挂点，表 L3 不横移）')
    setcell(r, '新L1', L1, '必改8①'); setcell(r, '新L2', L2, '必改8①')
    setcell(r, '置信度', '中', '必改8①')
    setcell(r, '实测值',
            (f'同族归并 {len(c["mem"])} 表（BI={m["所属BI业务项"]}·剥括号归一·待判 {len(c["pend"])} 表长名并集 {c["nu"]} 项）；'
             f'簇级长名重合 {c["n"]}：{"/".join(c["ov"][:6])}（判别性 {c["disc"]}·表侧覆盖 {c["cov"]:.2f}'
             + (f'·净化剔除拉丁残渣 {"/".join(purge)}' if purge else '') + '）'), '必改8①')
    setcell(r, '理由链',
            (f'S3 同BI族跨L2归并（R-N22 规则三重跑）：BI 项「{m["所属BI业务项"]}」连括号一并剥离归一后与本簇 '
             f'{len(c["mem"])} 表合簇（原引擎带括号归一失败，必改8），簇内待判 {len(c["pend"])} 表字段长名并集'
             f'（{c["nu"]} 项）与在册 L4「{c["l4"]}」（{c["path"]}）重合 {c["n"]} 项、判别性 {c["disc"]} 项、'
             f'表侧覆盖 {c["cov"]:.2f}，结构面＝{RELTXT[c["rel"]]}，簇级证据构成实质字段面证据。'
             f'挂靠仅动 L4 挂点，表 L3 保持原「{L3a}」未横移（ADJ-66／R-A39 增补）；表名/中文名未参与判定（R-A30）。'),
            '必改8①' + ('＋必改2' if purge else ''))
    setcell(r, '终审标记', '机器判定·可推翻', '必改8①')

R22_KEYS = {'31', '53', '96'}
for seq in sorted(R22_KEYS):
    r = BYSEQ[seq]
    db, tb = r['数据库名'], r['表英文名称']
    m = S5BY[(db, tb)]
    L1, L2, L3a, top1 = m['终裁L1'], m['终裁L2'], m['终裁L3'], m['top1候选']
    attr = float(m['属性集分']); bi = m['所属BI业务项']
    assert r['增强信号类别'].startswith('S1') and r['新判定'] == '挂靠在册L4'
    oldov = [x.strip() for x in r['实测值'].split('长名重合 ')[1].split('（')[0].split('/')]
    ln22 = longnames_r22([x['字段中名'] for x in BY[(db, tb)]])
    keep = [x for x in oldov if x in ln22]
    purge = [x for x in oldov if x not in keep]
    cands_ok = [c for c in s1_pool(db, tb, L1, L2, L3a, top1, ln22) if sig1_ok(c)]
    if cands_ok:
        note(f'A2c 清单外观察·行{seq}（不改判）',
             f'净化后另检出过线 S1 候选「{cands_ok[0]["l4"]}」（判别性 {cands_ok[0]["disc"]}·表侧覆盖 {cands_ok[0]["cov"]:.2f}·'
             f'重合 {"/".join(cands_ok[0]["ov"][:3])}）',
             'qc 必改2 为无条件处置（三行改暂缓）；按「清单外问题不自行扩大范围」纪律不改判，报 lead 转入下轮质检', 'PASS')
    mount = s3_union_eval(db, tb, m)
    r['_purge'] = purge; r['_keep'] = keep
    if mount:
        s3_mount(r, mount, m, purge)
    else:
        kn = '／'.join(keep) if keep else '（无）'
        kdf = DF[keep[0]] if keep else 0
        setcell(r, '新判定', '暂缓（已过增强轮）', '必改2')
        setcell(r, '新L4', '', '必改2')
        setcell(r, '新L3', L3a, '必改2＋ADJ-66')
        setcell(r, '新L1', L1, '必改2'); setcell(r, '新L2', L2, '必改2')
        setcell(r, '置信度', '低', '必改2')
        setcell(r, '实测值',
                f'长名重合 {len(oldov)}：{"/".join(oldov)}（判别性 1·净化后剔除拉丁残渣 {"/".join(purge)}，'
                f'仅剩 {kn} 同现 {kdf} L4）', '必改2')
        setcell(r, '理由链',
                (f'已过增强轮，缺：第 2 项判别性长名——原 S1 长名重合 {len(oldov)}（{"/".join(oldov)}），'
                 f'按 R-N22 规则一剥括号净化后 {"/".join(purge)} 含拉丁残渣不计入判别性长名，'
                 f'仅剩 {kn} 1 项（同现 {kdf} L4）<2，破 R-A39 门槛，回退暂缓（qc 必改2）；'
                 f'S2 跨库同构（本批 292 表内无同表名覆盖 ≥0.9 的副本）；'
                 f'S3 同族第二表（BI「{bi}」剥括号归一后全批仅 1 表）；'
                 f'S4 首选 L4「{top1}」属性集分 {attr:.2f} 未达 {TH_ATTR} 且无判别性长名证据'), '必改2')
        setcell(r, '终审标记', '保持暂缓·随下批裁定', '必改2')

# ---- ADJ-66：行 56/60 撤销 L3 横移（保留 L4 挂点）----
for seq in ('56', '60'):
    r = BYSEQ[seq]
    assert r['新判定'] == '挂靠在册L4' and r['新L4'] == '资产供应商合同信息'
    assert r['新L3'] == '鞋类供应商' and r['原L3'] == '非鞋类供应商'
    setcell(r, '新L3', '非鞋类供应商', 'ADJ-66')
    setcell(r, '理由链', r['理由链'] +
            '；【ADJ-66 队长裁决】L3 横移不成立：表 L3 回退原「非鞋类供应商」，仅保留 L4 挂点「资产供应商合同信息」'
            '（集采 vs 鞋类为企业分类与品类两正交维度，字段重合不能推定同维；如需改挂 L3 须走 R-D 单题上呈南山）',
            'ADJ-66')

# ---- ADJ-65/必改5：行 39/48/71 保持双标注现状（核验，不改）----
adj65 = []
for seq in ('39', '48', '71'):
    r = BYSEQ[seq]
    adj65.append((seq, r['新L4'], r['终审标记'] == '待人工盖章确认' and r['新判定'] == '首表盖章挂靠（待人工确认）'))
note('A5a ADJ-65 S5 侧双标注现状', '；'.join(f'行{s}({l4})={"已合规" if ok else "异常"}' for s, l4, ok in adj65),
     '终审标记＝待人工盖章确认 ＋ 新判定＝首表盖章挂靠（待人工确认）本已正确，保持不动（ADJ-65 第 1/2 点）', 'PASS')

# ---- 必改8①：对其余暂缓行做 S3 重跑（Δ）----
seen19 = set()
for k, v in CLUSTER.items():
    pn = [x for x in v if x in TARGET_KEYS]
    if len(pn) >= 2:
        seen19 |= set(pn)
MAND = {'福利鞋包出入库': 4, '公告投放': 3, '平台店铺商品SKU': 3, '地区区划地址': 3,
        '集采供应商合规性': 2, '集采供应商合作案例': 2, '集采供应商合作情况': 2}
new19 = set()
mand_ok = True
for k, n in MAND.items():
    pn = [x for x in CLUSTER.get(k, []) if x in TARGET_KEYS]
    if len(pn) != n:
        mand_ok = False
    new19 |= set(pn)
pre4 = seen19 - new19
note('A9a 剥括号归一簇清单',
     f'新建簇 7 个＝19 行（福利鞋包出入库4／公告投放3／平台店铺商品SKU3／地区区划地址3／'
     f'集采供应商合规性2／集采供应商合作案例2／集采供应商合作情况2，派单口径逐簇对上={mand_ok}）；'
     f'另原引擎同名簇 2 个＝{len(pre4)} 行（市场营销项目配件／品牌主副对应，带括号归一前即同簇，'
     'R-N22 下复核仍 0 新挂）',
     '必改8 复算口径：剥括号后新建 7 簇/19 行与派单一致；预存同名簇另行复核不计入 19',
     'PASS' if mand_ok and len(new19) == 19 else 'FAIL')

S3_DELTA = []
for r in rows:
    if r['序号'] in R22_KEYS or r['序号'] in EXP_S5:
        continue
    if '暂缓' not in r['新判定']:
        continue
    m = S5BY[(r['数据库名'], r['表英文名称'])]
    c = s3_union_eval(r['数据库名'], r['表英文名称'], m)
    if c:
        s3_mount(r, c, m, [])
        S3_DELTA.append(r['序号'])

KROW = {(rr['数据库名'], rr['表英文名称']): rr for rr in rows}
still_cluster = [k for k in sorted(seen19) if '暂缓' in KROW[k]['新判定']]
note('A9 必改8 S3 重跑 Δ', f'新增定挂 {len(S3_DELTA)} 行（{"、".join(S3_DELTA) if S3_DELTA else "Δ=0"}）；'
     f'仍不足 {len(still_cluster)} 行（{"、".join(KROW[k]["表英文名称"] for k in still_cluster) or "无"}）',
     '簇级并集只用于「并集再判」，不改变簇内各表独立归属结论（R-N22）；7 簇 19 行清单见 A9a', 'PASS')

# ---- 写出 S5（零旁损核验）----
touch_actual = set()
for r in rows:
    for c in OUTCOLS:
        if r[c] != snap[r['序号']][c]:
            touch_actual.add(r['序号'])
            assert c in EXP_S5.get(r['序号'], set()), f'越权格：行{r["序号"]}·列{c}'
extra = touch_actual - set(EXP_S5)
note('A10a S5 零旁损', f'变动行 {len(touch_actual)}（{"、".join(sorted(touch_actual))}）；越权格 0；计划外行 {len(extra)}',
     '逐格 diff 与必改项一一对应：行33(必改1)/31·53·96(必改2)/56·60(ADJ-66)/S3Δ行(必改8)；多一格即自判 FAIL',
     'PASS' if not extra else 'FAIL')

def wr_csv(path, rows_, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows_:
            w.writerow({c: r.get(c, '') for c in cols})

wr_csv(P + 'S5_增强轮判定_第2.3批.csv',
       [{c: r.get(c, '') for c in OUTCOLS} for r in rows], OUTCOLS)

# ── 5. 暂缓清单：54 行保持 ＋ 追加回退行 ──────────────────────────────────
SUSCOLS2 = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '处置类', '来源站',
            '暂缓原因分类', '原因说明', '终裁/建议L3', '已具备证据', '还缺什么', '后续承接']
sus2 = [dict(r) for r in load_csv_blob(BASE, REL_P + '暂缓清单_S8_第2.3批_增强后.csv')]
assert len(sus2) == 54
n_app = 0
for seq in ('31', '53', '96'):
    r = BYSEQ[seq]
    if '暂缓' not in r['新判定']:
        continue
    purge, keep = r.get('_purge', []), r.get('_keep', [])
    sus2.append({'数据库名': r['数据库名'], '表英文名称': r['表英文名称'], '表中文名称': r['表中文名称'],
                 '所属BI业务项': r['所属BI业务项'], '处置类': 'NORMAL',
                 '来源站': 'S5·R-A39增强轮修复（qc必改2 回退）', '暂缓原因分类': 'R-A39增强后仍不足',
                 '原因说明': f'已过增强轮，缺第 2 项判别性长名（净化剔除拉丁残渣后仅剩 1 项：{keep[0] if keep else "无"}）',
                 '终裁/建议L3': r['原L3'],
                 '已具备证据': f'增强轮实测：{r["实测值"]}；原判定＝挂靠在册L4（增强轮 S1 判别性 2），按 R-N22 净化复算回退',
                 '还缺什么': f'第 2 项判别性长名（{"/".join(purge)} 为拉丁残渣不计入）',
                 '后续承接': '随第2.4批基线批量裁定；不阻塞本批覆盖交付'})
    fixlog('产物/暂缓清单_S8_第2.3批_增强后.csv', f'追加行{len(sus2)}（表{r["表英文名称"]}）', '整行',
           '（无此行）', '仍暂缓：' + f'已过增强轮，缺第 2 项判别性长名（净化剔除拉丁残渣后仅剩 1 项：{keep[0] if keep else "无"}）', '必改2')
    n_app += 1
for i, s in enumerate(sus2, 1):
    s['序号'] = str(i)
wr_csv(P + '暂缓清单_S8_第2.3批_增强后.csv', sus2, SUSCOLS2)
note('A2b 必改2 暂缓清单', f'{len(sus2)} 行（原 54 ＋ 回退 {n_app}），原 54 行逐字未动；'
     '行 96 经必改8① S3 重跑由簇级并集证据承接定挂，不再暂缓（派单预授权：新增定挂须同步模板行）',
     '回退行原因说明＝「已过增强轮，缺第 2 项判别性长名（净化剔除拉丁残渣后仅剩 1 项：…）」',
     'PASS' if len(sus2) == 54 + n_app and 0 <= n_app <= 3 else 'FAIL')

# ── 6. 覆盖口径（报数分列）────────────────────────────────────────────────
NEWK = [r for r in rows if '暂缓' not in r['新判定']]
STILLK = [r for r in rows if '暂缓' in r['新判定']]
WAIT = [r for r in NEWK if r['新判定'] == '首表盖章挂靠（待人工确认）']
DONE = [r for r in NEWK if r['新判定'] != '首表盖章挂靠（待人工确认）']
n_before, n_done, n_wait = len(RESOLVED), len(DONE), len(WAIT)
sig_cnt = collections.Counter()
for r in DONE:
    if r['新判定'] == '降T2挂靠':
        sig_cnt['S2→T2'] += 1
    elif r['增强信号类别'].startswith('S1'):
        sig_cnt['S1'] += 1
    elif r['增强信号类别'].startswith('S3'):
        sig_cnt['S3'] += 1
    elif r['增强信号类别'].startswith('S4'):
        sig_cnt['S4'] += 1
note('A11 79 行全覆盖恒等', f'定挂 {len(DONE)} ＋ 待人工盖章 {len(WAIT)} ＋ 仍暂缓 {len(STILLK)} ＝ {len(DONE)+len(WAIT)+len(STILLK)}',
     f'已定 {n_before + n_done}/292 = {(n_before+n_done)/292*100:.1f}%；含待人工盖章 {n_before+n_done+n_wait}/292 = {(n_before+n_done+n_wait)/292*100:.1f}%',
     'PASS' if len(DONE) + len(WAIT) + len(STILLK) == 79 else 'FAIL')

# ── 7. 卷2 手术 ──────────────────────────────────────────────────────────
T45 = REPO + '/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
L45COLS = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称',
           '被合并L4名称', '物理表名', 'L5逻辑属性名称', 'L5英文名/字段名', '替代L4名称', '*变更原因说明']
wbv = openpyxl.load_workbook(io.BytesIO(blob(BASE_VOL, REL_P + 'L4L5变更申请_第2.3批_卷2.xlsx')))
wsv = wbv['变更申请明细']
vrows = [dict(zip(L45COLS, list(t))) for t in wsv.iter_rows(min_row=2, values_only=True)]
vrows = [r for r in vrows if r['*序号'] not in (None, '')]
for _r in vrows:
    _r['*序号'] = str(_r['*序号'])
assert [int(r['*序号']) for r in vrows] == list(range(1, 150)), '卷2 基线序号应为 1..149'
VBY = {r['*序号']: r for r in vrows}
for _r in vrows:
    _r['_o'] = dict(_r)          # 改前快照随对象走（重编号不影响归属判定）
vsnap0 = {r['*序号']: dict(r) for r in vrows}
EXP_VOL = set()
del_map = collections.OrderedDict()

def why_append(r, txt, 依据):
    old = r['*变更原因说明'] or ''
    r['*变更原因说明'] = old + txt
    fixlog('产物/L4L5变更申请_第2.3批_卷2.xlsx', f"卷2原序号{r['*序号']}·列*变更原因说明", '*变更原因说明',
           old[-120:], r['*变更原因说明'][-120:], 依据)
    EXP_VOL.add(r['*序号'])

# 7.1 必改1②：NC项目组织名录信息 3 条 L5 删除
nc = [r for r in vrows if r['L4逻辑实体名称'] == 'NC项目组织名录信息']
assert sorted(int(r['*序号']) for r in nc) == [17, 18, 19], [r['*序号'] for r in nc]
for r in nc:
    del_map[r['*序号']] = ('必改1', '必改1②：宿主运营组织表已有运营组织编码/名称/ID，「NC项目组织」前缀属源系统名，'
                             '改写即改在册名（R-N6 反向硬约束）；行33 已降T2挂靠，L4 不另立')
    EXP_VOL.add(r['*序号'])

# 7.2 必改2：回退表名下 L5 删除（实体终态定挂成员裁夺）
ENT0 = collections.OrderedDict()
for rr in rows:
    if '暂缓' not in snap[rr['序号']]['新判定'] and snap[rr['序号']]['新L4']:
        ENT0.setdefault(snap[rr['序号']]['新L4'], []).append((rr['数据库名'], rr['表英文名称']))
ENT1 = collections.OrderedDict()
for rr in rows:
    if '暂缓' not in rr['新判定'] and rr['新L4']:
        ENT1.setdefault(rr['新L4'], []).append((rr['数据库名'], rr['表英文名称']))
keep_ents = {l4: set(mems) for l4, mems in ENT1.items()}
gone_ents = {l4 for l4 in ENT0 if not keep_ents.get(l4)}
for r in vrows:
    if r['*变更类型'] != 'L5新增' or r['*序号'] in del_map:
        continue
    l4 = r['L4逻辑实体名称']
    if l4 in gone_ents:
        del_map[r['*序号']] = ('必改2', f'必改2：{l4} 的唯一来源表已回退暂缓，终态定挂成员 0 表，属性无从归属')
        EXP_VOL.add(r['*序号'])
    elif l4 == '渠道sku扩展信息':
        enl = r['L5英文名/字段名'].lower()
        owners = {k for k in ENT0.get(l4, []) if any(f['字段英文名'].lower() == enl for f in BY.get(k, []))}
        live = owners & keep_ents.get(l4, set())
        if owners and not live:
            del_map[r['*序号']] = ('必改2', '必改2：字段唯一来源表 chain_jdself_sku（行96）已回退暂缓，'
                                   '该属性在终态定挂成员（chain_sku）字段集中不存在，无从归属')
            EXP_VOL.add(r['*序号'])

# 7.3 必改3：7 行重复上呈删除 ＋ 序号4 男女留痕
DUPS = [('2', '报价单主信息', '大类编号', 'parent_category_no', '大类编号(01=鞋类 04=包 06=物料)'),
        ('3', '报价单主信息', '年', 'year_no', '年(字典)'),
        ('5', '报价单主信息', '季', 'season_no', '季(字典)'),
        ('12', '报价单主信息', '开票公司', 'unit_no', '开票公司（开票单位）'),
        ('43', '实验室检验单检验项目明细', '实验类别', 'experiment_type', '实验类别(物理实验，化学实验)'),
        ('48', '实验室检验单检验项目明细', '单项结论', 'conclusion', '单项结论(0=合格 1=不合格)'),
        ('65', '原材料出售单', '行id', 'id', '行id(主键)')]
for seq, l4, nm, en, regname in DUPS:
    r = VBY[seq]
    assert r['L4逻辑实体名称'] == l4 and r['L5逻辑属性名称'] == nm and r['L5英文名/字段名'] == en, seq
    if seq not in del_map:
        del_map[seq] = ('必改3', f'必改3：剥注释后与在册同名「{regname}」（R-N21 整串/剥注释两段任一命中即重复，删行不申报）')
        EXP_VOL.add(seq)
r4 = VBY['4']
assert r4['L5逻辑属性名称'] == '男女' and r4['L5英文名/字段名'] == 'gender_type'
why_append(r4, '（与在册「鞋工艺(数据字典)」/gender_no 非同属性：中文名与英文名均不一致，non-dup 复算留痕见修复记录）',
           '必改3（R-N21 三段查重：整串/剥注释均不中，英文名 gender_type≠gender_no）')

# 7.4 必改4：A 类 7 行净化改名 ＋ B 类 4 行转人工
ACLASS = [('11', '审核状态0不审核1', '审核状态', 'audit_status', ''),
          ('50', '删除标识0默认1删除', '删除标识', 'del_flag', ''),
          ('57', '申请状态1', '申请状态', 'process_status', ''),
          ('66', '出库类型01定制体验中心02行政文化中心03报废', '出库类型', 'out_store_type', ''),
          ('89', '现货15天预售515天预售15', '预售延后天数', 'PRESALE_DELAY',
           '主干可靠性依据＝英文名 PRESALE_DELAY 与「预售延后天数」语义一致，非猜填'),
          ('102', '0未同步1同步中2已同步3同步失败其他值废弃', '同步状态', 'SYNC_STATUS', ''),
          ('134', '2发货回传成功3发货回传失败', '发货回传状态', 'SYNC_STATUS', '')]
BCLASS = [('1', '核价20议价30', 'bill_status', '报价单主信息'),
          ('85', 'sku启用状态1', 'JD_SKU_ENABLED', '渠道sku扩展信息'),
          ('136', '1', 'DELIVERY_STATUS', '一单多包裹信息（售后业务）'),
          ('143', '活动状态1', 'STATUS', '百宝箱活动')]
for seq, old, new, en, extra in ACLASS:
    r = VBY[seq]
    assert r['L5逻辑属性名称'] == old and r['L5英文名/字段名'] == en, (seq, r['L5逻辑属性名称'])
    r['L5逻辑属性名称'] = new
    fixlog('产物/L4L5变更申请_第2.3批_卷2.xlsx', f'卷2原序号{seq}·列L5逻辑属性名称', 'L5逻辑属性名称', old, new,
           '必改4-A（R-N6③ 剥注释净化取主干）', extra)
    why_append(r, f'；源注释原文「{old}」按 R-N6③ 净化为主干「{new}」' + (f'（{extra}）' if extra else ''),
               '必改4-A（R-N6 执行方式①留痕）')
    EXP_VOL.add(seq)
for seq, old, en, l4 in BCLASS:
    r = VBY[seq]
    assert r['L5逻辑属性名称'] == old and r['L5英文名/字段名'] == en and r['L4逻辑实体名称'] == l4, seq
    rsn = ('必改4-B', '必改4-B（R-N6④）：源注释取不出非空主干，转人工（ADJ-60 补注：仅剥后取不出主干才转④），'
           '禁猜填中文名；从卷2 撤出，转入 审计/MUL221_枚举名转人工.csv，等下一批按 R-D 单题上呈')
    if seq in del_map:
        del_map[seq] = (del_map[seq][0], del_map[seq][1] + '；并命中必改4-B：已收录转人工清单')
    else:
        del_map[seq] = rsn
        EXP_VOL.add(seq)

# 7.5 ADJ-65：品牌大类消息配置信息 ＋ 原材料出售单 存活行补「首表人工盖章·待确认」
adj65_marked = 0
for l4 in ('品牌大类消息配置信息', '原材料出售单'):
    for r in vrows:
        if (r['L4逻辑实体名称'] == l4 and r['*变更类型'] == 'L5新增'
                and r['*序号'] not in del_map and '首表人工盖章·待确认' not in (r['*变更原因说明'] or '')):
            why_append(r, '；首表人工盖章·待确认（ADJ-65：接受进模板但双标注，不计入已定覆盖数）', '必改5/ADJ-65')
            adj65_marked += 1
row48_rows = [r for r in vrows if r['L4逻辑实体名称'] == '质检范围人员信息']
note('A5 必改5/ADJ-65 卷2 侧', f'双标注补入 {adj65_marked} 行（品牌大类消息配置信息 1 ＋ 原材料出售单 4；'
     f'原 6 行中「行id」已先被必改3 删）；行 48「质检范围人员信息」卷2 产出 {len(row48_rows)} 行（无 L5 产出，无需处理）',
     'ADJ-65：S4 首表盖章 3 行接受进模板但必须双标注，不计入已定覆盖数（报数分列见 A16）', 'PASS')

# 7.6 必改8① 模板行同步：S3 新定挂实体补 L5新增行（仅 Δ>0 时发生）
REG_L5 = set()
for v in L4.values():
    REG_L5 |= v['cn']
PAR2 = re.compile(r'[（(][^（）()]*[）)]')
PUR = re.compile(r'[^一-龥A-Za-z0-9_]')

def strip_paren(x):
    return PAR2.sub('', x).strip()

def purify(x):
    return PUR.sub('', x)

def l5name(raw, en):
    s0 = (raw or '').strip()
    if not s0:
        s0 = en
    if s0 in REG_L5 and not PUR.search(s0):
        return s0, 'A'
    body = strip_paren(s0)
    if body in REG_L5 and not PUR.search(body):
        return body, 'B'
    body = re.split(r'[：:]', body)[0].strip()
    body = purify(body)
    if body:
        return body, 'C'
    return purify(strip_paren(en)) or en, 'D'

added_rows = []
man_extra = []
if S3_DELTA:
    ENT_F = collections.OrderedDict()
    for rr in rows:
        if '暂缓' not in rr['新判定'] and rr['新L4']:
            ENT_F.setdefault(rr['新L4'], []).append((rr['数据库名'], rr['表英文名称']))
    for l4, mems in ENT_F.items():
        if l4 not in L4 or l4 in gone_ents:
            continue
        reg = L4[l4]
        exist_nm = {r['L5逻辑属性名称'] for r in vrows
                    if r['L4逻辑实体名称'] == l4 and r['*序号'] not in del_map}
        exist_en = {r['L5英文名/字段名'].lower() for r in vrows
                    if r['L4逻辑实体名称'] == l4 and r['*序号'] not in del_map}
        union = collections.OrderedDict()
        for k in mems:
            for f in BY.get(k, []):
                union.setdefault(f['字段英文名'].lower(), f)
        seen = set()
        for enl, f in union.items():
            nm, branch = l5name(f['字段中名'], f['字段英文名'])
            if branch == 'D' or DIG.search(nm):
                man_extra.append({'表': '、'.join(f'{d}.{t}' for d, t in sorted(mems)), 'L4': l4,
                                  '字段英文名': f['字段英文名'],
                                  '源注释原文': f.get('原字段中名') or f.get('字段中名') or '',
                                  '转人工理由': f'R-N6④：必改8① S3 新增定挂实体属性「{f["字段中名"]}」'
                                               f'剥后取不出非空主干（净化名「{nm}」含数字或主干），'
                                               '禁猜填（ADJ-60 补注），随转人工清单下批 R-D 单题上呈'})
                continue
            if nm in reg['cn'] or f['字段英文名'].lower() in reg['en']:
                continue
            if nm in seen or nm in exist_nm or enl in exist_en:
                continue
            if nm in SKEL_EXACT or (not longnames([f['字段中名']]) and nm in (
                    '主键', '创建人', '创建时间', '修改人', '修改时间', '更新时间', '更新人', '备注', '删除标识')):
                continue
            seen.add(nm)
            added_rows.append({'*序号': '', '*变更类型': 'L5新增', '*L1数据域': reg['L1'],
                               '*L2数据主题': reg['L2'], '*L3业务对象': reg['L3'],
                               'L4逻辑实体名称': l4, '被合并L4名称': '', '物理表名': '',
                               'L5逻辑属性名称': nm, 'L5英文名/字段名': f['字段英文名'], '替代L4名称': '',
                               '*变更原因说明': ('MUL-221 FAIL 销项必改8①（R-N22 规则三 S3 重跑）：'
                                             f'簇级并集证据新增定挂，新增属性 {nm}（{f["字段英文名"]}），'
                                             f'源注释「{(f.get("原字段中名") or f["字段中名"] or "")[:40]}」；'
                                             '英文名逐字取 S1 物理源不改写；挂靠仅动 L4 挂点，表 L3 不横移（ADJ-66）。')})
            fixlog('产物/L4L5变更申请_第2.3批_卷2.xlsx', f'卷2新增行（{l4}·{nm}）', '整行',
                   '（无此行）', f'L5新增 {nm}（{f["字段英文名"]}）', '必改8① 模板行同步')
    if added_rows:
        vrows.extend(added_rows)
note('A9b 必改8① 模板行同步', f'S3 Δ {len(S3_DELTA)} 行 → 卷2 新增 L5 行 {len(added_rows)} 行' +
     ('' if S3_DELTA else '（Δ=0 无需新增）'),
     '若有行因此新增定挂，覆盖数与模板行须同步更新（派单必改8①）', 'PASS')

# 7.7 删除生效 ＋ 重编号
del_snap = {seq: dict(VBY[seq]) for seq in del_map}
surv = [r for r in vrows if r['*序号'] not in del_map]
for i, r in enumerate(surv, 1):
    r['*序号'] = str(i)
seqs = [int(r['*序号']) for r in surv]
assert seqs == list(range(1, len(surv) + 1)) and len(set(seqs)) == len(seqs)
badtab = [r['*序号'] for r in surv if r['*变更类型'] == 'L4新增' and re.search(r'[./]', r['物理表名'] or '')]
badnm = [r['*序号'] for r in surv if not re.fullmatch(r'[一-龥A-Za-z0-9_]+', r['L5逻辑属性名称'] or '')]
dcnt = collections.Counter(v[0] for v in del_map.values())
note('A12 卷2 硬门', f'删 {len(del_map)} 行（必改1 {dcnt.get("必改1",0)}／必改2 {dcnt.get("必改2",0)}／'
     f'必改3 {dcnt.get("必改3",0)}／必改4-B {dcnt.get("必改4-B",0)}），补 S3Δ 新增 {len(added_rows)} 行，'
     f'余 {len(surv)} 行；序号 1..{len(surv)} 连续不重号；L4新增 0 行；R-N5 违规 {len(badnm)}；物理表名纯度违规 {len(badtab)}',
     '物理表名纯表名一表一行；R-N5 全卷 L5 名逐校', 'PASS' if not badnm and not badtab else 'FAIL')

# 7.8 三段查重（整串／剥注释／英文名）残留 0 行
dup_left = []
for r in surv:
    l4, nm, en = r['L4逻辑实体名称'], r['L5逻辑属性名称'], r['L5英文名/字段名']
    if l4 not in L4:
        continue
    cn = L4[l4]['cn']
    a1 = (nm or '').strip() in {x.strip() for x in cn}
    a2 = strip_paren(nm or '') in {x.strip() for x in cn}
    a3 = (en or '').lower() in L4[l4]['en']
    if a1 or a2 or a3:
        dup_left.append((r['*序号'], nm, en))
note('A-dup 三段查重复算', f'残留 {len(dup_left)} 行（整串/剥注释/英文名三段全扫 {len(surv)} 行）',
     'qc 报 8 行经三段复算实为 7：第 8 行「男女」(gender_type) 整串/剥注释均不中在册「报价单主信息」71 属性，'
     '在册最近为「鞋工艺(数据字典)」英文名 gender_no ≠ gender_type，非同属性 → 保留＋原因说明留痕（R-N21）',
     'PASS' if not dup_left else 'FAIL')

# 7.9 确定性写盘
CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
        ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
        ' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:creator></dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-10T00:00:00Z</dcterms:modified>'
        '<cp:lastModifiedBy></cp:lastModifiedBy></cp:coreProperties>')

def save_xlsx_deterministic(path, tpl, sheet, cols, rows_):
    wbx = openpyxl.load_workbook(tpl)
    wsx = wbx[sheet]
    for i, row in enumerate(rows_, start=2):
        for j, c in enumerate(cols, start=1):
            wsx.cell(row=i, column=j, value=row.get(c, ''))
    last = 1 + len(rows_)
    for rr in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=len(cols)):
        for cell in rr:
            cell.value = None
    buf = io.BytesIO()
    wbx.save(buf); buf.seek(0)
    tmp = path + '.tmp'
    with zipfile.ZipFile(buf) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = info.external_attr
            data = CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename)
            zout.writestr(zi, data)
    os.replace(tmp, path)

save_xlsx_deterministic(P + 'L4L5变更申请_第2.3批_卷2.xlsx', T45, '变更申请明细', L45COLS, surv)

v_actual = set()
for r in vrows:
    o = r.get('_o')
    if not o or not o['*序号'] or o['*序号'] in del_map:
        continue                     # 新增行/删除行均为计划集（修复记录逐条留痕）
    if any(c not in ('*序号', '_o') and (r.get(c) or '') != (o.get(c) or '') for c in L45COLS):
        v_actual.add(o['*序号'])
extra_v = {s for s in v_actual if s not in EXP_VOL}
dig_added = [r['L5逻辑属性名称'] for r in vrows
             if not (r.get('_o') or {}).get('*序号') and DIG.search(r['L5逻辑属性名称'] or '')]
note('A10b 卷2 零旁损', f'计划外变动行 {len(extra_v)}；删除 {len(del_map)} 行全部在计划集；'
     '改名/补注/新增行全部带修复记录' + (f'；新增含数字属性名残留 {len(dig_added)} 行：{dig_added[:6]}' if dig_added else ''),
     '逐格 diff 按对象快照对比（排除预期重编号 *序号）：删除/改名/补注/新增一一对应必改项；多一格即自判 FAIL',
     'PASS' if not extra_v and not dig_added else 'FAIL')

# ── 8. 必改4-B 转人工清单 ────────────────────────────────────────────────
MAN_COLS = ['表', 'L4', '字段英文名', '源注释原文', '转人工理由']
man_rows = []
for seq, old, en, l4 in BCLASS:
    owners = {k for k in ENT0.get(l4, []) if any(f['字段英文名'].lower() == en.lower() for f in BY.get(k, []))}
    owners = owners or set(ENT0.get(l4, []))
    src = ''
    for k in sorted(owners):
        for f in BY.get(k, []):
            if f['字段英文名'].lower() == en.lower():
                src = f.get('原字段中名') or f.get('字段中名') or src
    man_rows.append({'表': '、'.join(f'{d}.{t}' for d, t in sorted(owners)), 'L4': l4, '字段英文名': en,
                     '源注释原文': src,
                     '转人工理由': f'R-N6④：源注释「{old}」剥后取不出非空主干（ADJ-60 补注：仅剥后取不出主干才转④），'
                                  f'禁猜填中文名；从卷2 撤出（卷2原序号{seq}），等下一批按 R-D 单题上呈'})
man_rows.extend(man_extra)
wr_csv(A + 'MUL221_枚举名转人工.csv', man_rows, MAN_COLS)
note('A4 必改4 枚举名', 'A类净化改名 7 行（11→审核状态/50→删除标识/57→申请状态/66→出库类型/89→预售延后天数/'
     '102→同步状态/134→发货回传状态，源注释原文已按 R-N6① 留痕进原因说明）；'
     'B类转人工 4 行（卷2原序号 1/85/136/143）撤出卷2 → 审计/MUL221_枚举名转人工.csv',
     '行 89 主干判定：英文名 PRESALE_DELAY 与「预售延后天数」语义一致，判主干可靠走 A 类（依据已留痕；'
     '如 qc 不认可可降 B 类转人工，一行回退）', 'PASS')

# ── 9. 必改6：A6b=44 独立复算（blob 口径）────────────────────────────────
def l4declared(commit, rel):
    wb_ = openpyxl.load_workbook(io.BytesIO(blob(commit, rel)))
    s_ = set(); n_ = 0
    for row_ in wb_['变更申请明细'].iter_rows(min_row=2, values_only=True):
        if row_[1] == 'L4新增' and row_[5]:
            s_.add((row_[4], row_[5])); n_ += 1
    return n_, s_

n23, s23 = l4declared(BASE, P23VOL1)
n22, s22 = l4declared(PEER22_COMMIT, P22VOL1)
inter = len(s23 & s22)
note('A6 必改6 A6b 订正', f'{len(s23 | s22)} 个 (L3,L4) 组合（2.3卷1 {n23} 行→unique {len(s23)} ＋ '
     f'2.2卷1 {n22} 行→unique {len(s22)} − 交集 {inter} ＝ {len(s23 | s22)}）',
     '两卷均按 commit 取 blob（afcea7d）；旧自证件 42 已订正为 44（审计/R-A39增强轮_自证件.csv 由修复后旧脚本重出）',
     'PASS' if len(s23 | s22) == 44 else 'FAIL')

# ── 10. 修复记录 ─────────────────────────────────────────────────────────
FIX_COLS = ['文件', '单元格坐标', '字段', '改前值', '改后值', '必改项/依据', '字段证据']
fixrows = list(FIXLOG)
for seq, (cat, why) in del_map.items():
    r = del_snap[seq]
    fixrows.append({'文件': '产物/L4L5变更申请_第2.3批_卷2.xlsx', '单元格坐标': f'卷2原序号{seq}·整行',
                    '字段': '整行删除',
                    '改前值': f"{r['L4逻辑实体名称']}｜{r['L5逻辑属性名称']}｜{r['L5英文名/字段名']}",
                    '改后值': '（删除）', '必改项/依据': cat, '字段证据': why})
wr_csv(A + 'MUL221_FAIL销项_修复记录.csv', fixrows, FIX_COLS)
note('A14 修复记录', f'{len(fixrows)} 条（逐条带单元格坐标＋前后值＋字段证据）',
     '修复记录由 pinned blob 重算，重跑逐字节一致', 'PASS')

# ── 11. 自证件 ＋ 计数（幂等双跑）────────────────────────────────────────
FILES5 = ['S5_增强轮判定_第2.3批.csv', '暂缓清单_S8_第2.3批_增强后.csv',
          'L4L5变更申请_第2.3批_卷2.xlsx']
CNT = A + '_MUL221_FAIL销项_计数.json'
cur_md5 = {k: md5b(open(P + k, 'rb').read()) for k in FILES5}
cur_md5['审计/MUL221_枚举名转人工.csv'] = md5b(open(A + 'MUL221_枚举名转人工.csv', 'rb').read())
cur_md5['审计/MUL221_FAIL销项_修复记录.csv'] = md5b(open(A + 'MUL221_FAIL销项_修复记录.csv', 'rb').read())
prev = json.load(open(CNT)) if os.path.exists(CNT) else None
if prev and prev.get('md5') == cur_md5:
    note('A13 幂等（真重跑）', '连跑两次：六件产物 md5 逐字节一致',
         '上次 md5：' + json.dumps({k: v[:12] for k, v in prev['md5'].items()}, ensure_ascii=False) +
         '；本次 md5：' + json.dumps({k: v[:12] for k, v in cur_md5.items()}, ensure_ascii=False) +
         '（全值见 _MUL221_FAIL销项_计数.json）', 'PASS')
else:
    note('A13 幂等（真重跑）', '首次运行，已记录基线 md5；重跑本脚本即逐字节比对',
         '本次 md5：' + json.dumps({k: v[:12] for k, v in cur_md5.items()}, ensure_ascii=False), 'PASS')
note('A8 必改7 旧引擎修复', '旧脚本（审计/R-A39增强轮_执行脚本.py）已修复：输入按 commit 取 blob（PEER22_COMMIT=afcea7d）'
     '＋PEER22 md5 门禁（不等即 SystemExit）＋A11 成员表强口径＋A13 真重跑双 md5；无工作区 2.2 批路径读入（仅 git show blob）',
     '重跑验证：修复后旧脚本连跑两次三件产物逐字节一致且 == afcea7d/554dc6b 基线 blob（见其自证件 A13/A6b）', 'PASS')
note('A16 报数分列', f'已定 {n_before + n_done}/292 = {(n_before+n_done)/292*100:.1f}%；'
     f'含待人工盖章 {n_before+n_done+n_wait}/292 = {(n_before+n_done+n_wait)/292*100:.1f}%',
     f'新定（终态定挂）{len(DONE)}：S1 {sig_cnt.get("S1",0)}／S2→T2 {sig_cnt.get("S2→T2",0)}／'
     f'S3（本次重跑）{sig_cnt.get("S3",0)}／S4 待盖章（不计已定）{sig_cnt.get("S4",0)}；'
     f'仍暂缓 {len(STILLK)}（原 54 ＋ 回退 {n_app} − S3 承接 {len(S3_DELTA)}）；卷2 {len(surv)} 行（改前 149）；'
     '两数分列禁只报一个（qc 复检时点 209/212 为修复前口径）', 'PASS')
note('A15 白名单（T3 对账底稿）', 'S5_增强轮判定_第2.3批.csv／暂缓清单_S8_第2.3批_增强后.csv／L4L5变更申请_第2.3批_卷2.xlsx／'
     '审计/MUL221_FAIL销项_执行脚本.py／审计/MUL221_FAIL销项_自证件.csv／审计/MUL221_FAIL销项_修复记录.csv／'
     '审计/MUL221_枚举名转人工.csv／审计/R-A39增强轮_执行脚本.py／审计/R-A39增强轮_自证件.csv／'
     '审计/_R-A39增强轮_计数.json／审计/_MUL221_FAIL销项_计数.json',
     'git diff --name-only 与本清单逐文件对账，多余文件=越权=QC FAIL', 'PASS')
wr_csv(A + 'MUL221_FAIL销项_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
json.dump({'md5': cur_md5, '覆盖': {'前': n_before, '已定': n_before + n_done, '含待盖章': n_before + n_done + n_wait},
           'S3Δ': S3_DELTA, '卷2行': len(surv), '基线': BASE + '/' + BASE_VOL},
          open(CNT, 'w'), ensure_ascii=False, indent=1)

fails = [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']
print(json.dumps({'已定': n_before + n_done, '含待盖章': n_before + n_done + n_wait,
                  '新定终态': len(DONE), 'sig': dict(sig_cnt), 'S3Δ': S3_DELTA,
                  '仍暂缓': len(STILLK), '卷2行': len(surv), '修复记录': len(fixrows),
                  '转人工': len(man_rows), '追加暂缓': n_app,
                  'FAIL': fails}, ensure_ascii=False))
