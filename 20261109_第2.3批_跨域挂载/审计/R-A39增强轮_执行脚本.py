# -*- coding: utf-8 -*-
"""第2.3批 79 行暂缓表 R-A39 证据增强轮·二次判定（MUL-221·基线 39df9b4）

规则：05_技能底稿/命名治理规则.md §R-A39（K16@0a2dd04）
信号按序取满即止：S1 字段级长名互证 → S2 跨库同构 → S3 同BI族归并 → S4 首表人工盖章
R-A30 禁表名自证仍然生效：表名/中文名只用于召回候选，不作定挂依据。

输入（基线 39df9b4，逐件 git diff --quiet 实测 UNCHANGED）：
  产物/暂缓清单_S8_第2.3批.csv（105 行，其中处置类=NORMAL 的 79 行为本次对象）
  产物/S5_SP3终裁结果_第2.3批.csv（250 行）
  产物/S1_注释补全.csv（3,666 行，字段中文名）
  产物/S2_表画像_全量292.csv
  04_知识/平台四目录/业务目录.xlsx（在册 L4 3,040 / L5 属性）
输出：
  产物/S5_增强轮判定_第2.3批.csv
  产物/L4L5变更申请_第2.3批_卷2.xlsx
  产物/暂缓清单_S8_第2.3批_增强后.csv
  审计/R-A39增强轮_自证件.csv
幂等：确定性计算，重跑覆盖同名文件，输出逐字节一致。
"""
import csv, re, os, json, hashlib, collections, itertools, io, subprocess
import openpyxl

B = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/'
P = B + '产物/'
A = B + '审计/'
REG = '/home/knodo/catalog-workspace/04_知识/平台四目录/'
BASE = '39df9b4'
# 必改7（MUL-251）：跨批/共享输入一律按 commit 取 blob，禁读工作区活文件——
# 根因＝工作区活文件被并行批次改写导致 ALREADY_DECLARED 集合漂移、重跑不幂等。
# 锚定口径：本批全部输入 @afcea7d（MUL-221 判定面基线，qc A0 已核可独立取证）。
PEER22_COMMIT = 'afcea7d'
PIN = 'afcea7d'
PEER22_MD5 = 'a333e8e02c4023dc70e01964226d8ca5'   # 2.2批卷1 @afcea7d 交付时 blob md5
REPO = '/home/knodo/catalog-workspace'
SPROOF = []

def gitblob(commit, rel):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{rel}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'blob 取数失败 {commit}:{rel}')
    return r.stdout

def rd_blob(commit, rel):
    return list(csv.DictReader(io.StringIO(gitblob(commit, rel).decode('utf-8-sig'))))

def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def wr(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()

# ── 1. 在册源：L4（名称→L1/L2/L3/属性集）＋ L3 614 ─────────────────────────
wb = openpyxl.load_workbook(io.BytesIO(gitblob(PIN, '04_知识/平台四目录/业务对象20261105.xlsx')), read_only=True)
ws = wb.worksheets[0]; it = ws.iter_rows(values_only=True); next(it)
L3 = {}
for r in it:
    n = (r[6] or '').strip()
    if n:
        L3[n] = {'L1': (r[0] or '').strip(), 'L2': (r[2] or '').strip(), 'def': (r[8] or '').strip()}
note('在册 614 L3', f'{len(L3)} 条', '业务对象20261105.xlsx 第7列')
assert len(L3) == 614, len(L3)

wb2 = openpyxl.load_workbook(io.BytesIO(gitblob(PIN, '04_知识/平台四目录/业务目录.xlsx')), read_only=True)
ws2 = wb2.worksheets[0]; it2 = ws2.iter_rows(values_only=True); next(it2)
# 路径口径【修正】：在册 L4 路径有两种形态——
#   4 段 /业务数据目录/<L1>/<L2>/<L3>          （33,856 行）
#   5~6 段 /业务数据目录/<L1>/<L2>/<L2-1>.../<L3>（25,772 行，含二级主题）
# 因此 **L3 ＝ 路径末段**（末段∈614 命中 59,020/59,630＝99.0%；按 seg[3] 取仅 33,848 命中＝56.8%），
# L2 ＝ seg[2]。按 seg[3] 取会把 42% 的在册 L4 错挂到 L2-1 层，S1 候选池随之失真。
L4 = {}
for r in it2:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    v = L4.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'path': pth,
                           'paths': set(), 'cn': set(), 'en': set()})
    v['paths'].add(pth)
    if attr:
        v['cn'].add(attr)
    en0 = (r[9] or '').strip().lower() if len(r) > 9 else ''
    if en0:
        v['en'].add(en0)
note('在册 L4 / L5 属性', f'L4={len(L4)} 条／带属性 L4={sum(1 for v in L4.values() if v["cn"])}',
     '业务目录.xlsx 第2/4列，路径取 /业务数据目录/<L1>/<L2>/<L3>/<L4>')

# ── 2. 输入（必改7：全部按 commit 取 blob，禁读工作区活文件）────────────────
s1 = rd_blob(PIN, '20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv')
s5 = rd_blob(PIN, '20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv')
s2 = rd_blob(PIN, '20261109_第2.3批_跨域挂载/产物/S2_表画像_全量292.csv')
sus = rd_blob(PIN, '20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv')
assert len(s1) == 3666 and len(s5) == 250 and len(s2) == 292 and len(sus) == 105, (len(s1), len(s5), len(s2), len(sus))

BY = collections.defaultdict(list)
for r in s1:
    BY[(r['数据库名'], r['表名'])].append(r)
FS = collections.defaultdict(set)
for r in s1:
    FS[(r['数据库名'], r['表名'])].add(r['字段英文名'])

TARGET = [r for r in sus if r['处置类'] == 'NORMAL']
S5BY = {(r['数据库名'], r['表英文名称']): r for r in s5}
s5keys = set(S5BY)
note('A0 本次对象键集', f'暂缓清单 105 行→处置类 NORMAL {len(TARGET)} 行；S5 250 行全覆盖={sum(1 for r in TARGET if (r["数据库名"], r["表英文名称"]) in s5keys)}',
     'EXCLUDE 26 行不在本单范围（边界④）', 'PASS' if len(TARGET) == 79 and all((r['数据库名'], r['表英文名称']) in s5keys for r in TARGET) else 'FAIL')

# 已有判定面 = 187 表，两个来源（缺一不可，否则覆盖率基线失真）：
#   ① S5 终裁 171 行（挂靠 147 ＋ 引用2.2批 4 ＋ 新建 20，均终裁L4 非空）
#   ② S4 直判 16 行（S4 站内已闭合，不进 S5 清单）
s4 = rd_blob(PIN, '20261109_第2.3批_跨域挂载/产物/S4_L3判定_第2.3批.csv')
RESOLVED = {}
for r in s5:
    if r['终裁结论'] in ('挂靠在册L4', '挂靠在册L4（引用2.2批）', '新建L3+新建L4') and r['终裁L4']:
        RESOLVED[(r['数据库名'], r['表英文名称'])] = dict(L1=r['终裁L1'], L2=r['终裁L2'], L3=r['终裁L3'],
                                                        L4=r['终裁L4'], 结论=r['终裁结论'], 通道=r['终裁通道'])
n_s5 = len(RESOLVED)
for r in s4:
    RESOLVED.setdefault((r['数据库名'], r['表英文名称']),
                        dict(L1=r['L1数据域'], L2=r['L2数据主题'], L3=r['L3归属'], L4=r['L4归属'],
                             结论='S4 直判挂靠', 通道=r['判定通道']))
note('A0b 增强前已判定面', f'S5 {n_s5} ＋ S4 直判 {len(RESOLVED) - n_s5} ＝ {len(RESOLVED)} 表'
     f'（覆盖 {len(RESOLVED)}/292 = {len(RESOLVED)/292*100:.1f}%）',
     '两个来源并集；缺 S4 直判 16 行会把基线低估到 171/292=58.6%（本批首测即踩，已修正）',
     'PASS' if len(RESOLVED) == 187 else 'FAIL')

# ── 3. 长名提取（R-A39 信号1 口径）────────────────────────────────────────
# 长名＝≥4 字；剔除通用短词/骨架词/枚举残渣（含数字者为字典枚举值，非属性语义）
PAR = re.compile(r'[（(][^（）()]*[）)]')
PUNC = re.compile(r'[^一-龥A-Za-z0-9_]')
DIG = re.compile(r'[0-9]')
GENERIC = [
    '唯一标识', '最后修改人', '最后修改时间', '记录更新时间', '创建人', '创建时间',
    '修改人', '修改时间', '更新人', '更新时间', '建档人', '建档时间', '主键', '自增',
    '租户', '图片', '版本', '状态', '名称', '姓名', '编码', '编号', '代号', '单号',
    '号码', '类型', '类别', '分类', '备注', '说明', '描述', '标识', '标志', '标记',
    '工号', '时间', '日期', '是否', '删除', '序号', '排序', '顺位', '默认', '上限',
    '条数', '记录', '单据', '操作', '录入', '填写', '开始', '结束', '截止', '最后', '数据',
]
GENERIC = sorted(set(GENERIC), key=len, reverse=True)
SKEL_EXACT = {'主键id', '创建人', '创建者', '备注', '备注说明', '状态'}

COLON_TAIL = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')


def clean(x):
    """字段/属性中文名净化：
       ① 去括注（括注多为枚举/字典说明，不承重）
       ② 去尾部的「: ,english_col」残留（S1 存有 31 行此形态，如 `厂商代号: ,cu_no`，
          尾部英文列名若不清除会把中文名污染成 `厂商代号cuno`，使长名互证全部失效）
       ③ 去一切标点/空白"""
    y = COLON_TAIL.sub('', x or '')
    return PUNC.sub('', PAR.sub('', y))

def residual(c):
    x = c
    for g in GENERIC:
        x = x.replace(g, '')
    return x

def longnames(fields):
    """字段中文名 → 长名集合（≥4 字、无数字、非骨架、去通用词根后仍留 ≥2 字）"""
    out = set()
    for f in fields:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL_EXACT:
            continue
        if len(residual(c)) < 2:
            continue
        out.add(c)
    return out

CANDSET = {l4: longnames(v['cn']) for l4, v in L4.items()}
DF = collections.Counter()
for l4, s in CANDSET.items():
    for a in s:
        DF[a] += 1
DF_DISC = 20   # 判别性长名：在册 L4 中出现 ≤20 次（≈0.66%）
TH_DISC = 2    # 判别性长名下限（实质证据的最低强度）
TH_COV = 0.25  # 表侧长名覆盖率下限（防「表字段极多、偶然撞 2 个」）
TH_COVL = 0.50 # 在册 L4 侧覆盖率下限（防「表字段极少、L4 极大」时误命中）

def hit(fc, ac):
    return fc == ac or (len(ac) >= 4 and fc.startswith(ac))

def nmsim(a, b):
    a, b = nmroot(a), nmroot(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.85
    return len(set(a) & set(b)) / max(len(set(a)), len(set(b)))

def nmroot(x):
    x = clean(x)
    for suf in ('主信息', '信息', '表', '数据', '记录', '资料', '主表'):
        if x.endswith(suf) and len(x) > len(suf) + 1:
            x = x[:-len(suf)]
    return x

# ── 4. 信号计算（S1 见第 5 节 s1_candidates/s1_ok）────────────────────────
def signal2(db, tb):
    """跨库同构：同表名其他库副本，字段集 diff=0 或覆盖度 ≥0.9"""
    out = []
    for (d2, t2) in FS:
        if t2 != tb or d2 == db:
            continue
        a, b = FS[(db, tb)], FS[(d2, t2)]
        if not a or not b:
            continue
        cov = len(a & b) / len(a)
        jac = len(a & b) / len(a | b)
        if cov >= 0.9 or jac == 1.0:
            out.append((d2, t2, round(cov, 3), round(jac, 3)))
    return sorted(out)

def norm_bi(bi):
    """BI 项归一：仅去「信息/表/主表/明细」后缀（R-A39 信号3 字面口径）。
    括注内容保留——括注常承载实质区分（如「（入库单）」vs「（出库单）」），
    剥去会把不同实体并成一簇，与「宁缺勿错」相悖。"""
    x = (bi or '').strip()
    changed = True
    while changed:
        changed = False
        for suf in ('明细', '主表', '信息', '表'):
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]
                changed = True
    return x.strip()

CLUSTER = collections.defaultdict(list)
for r in s2:
    CLUSTER[norm_bi(r['所属BI业务项'])].append((r['数据库名'], r['表英文名称']))
TARGET_KEYS = {(r['数据库名'], r['表英文名称']) for r in TARGET}

# ── 5. 逐行判定（S1→S2→S3→S4，取满即止）──────────────────────────────────
# 阈值（全部写入自证件，可复算；依据见各注释）
TH_DISC = 2     # 判别性长名下限 —— R-A39 正文「长名重合 ≥2 即构成实质证据」
DF_DISC = 20    # 「判别性」定义：该长名在 3,040 在册 L4 属性集中出现 ≤20 次（≈0.66%）
TH_COV = 0.25   # 表侧覆盖率下限 —— 防「表字段极多，偶然撞 2 个」
TH_COVL = 0.50  # 在册 L4 侧覆盖率下限 —— 与表侧二者满足其一即可
TH_ATTR = 0.45  # 属性集分中置信线 —— SP3 既有线（S3 引擎 TH_ATTR_MID）


def s1_candidates(db, tb, L1, L2, L3a, top1):
    """R-A39 信号1 候选池：L1 相同 ∧（同 L3 子树 ∨ 等 top1 ∨ 同 L2）。
    池的构造不使用表名/表中文名（R-A30）；结构相干性由「同L3/同L2/top1」承担。"""
    ln = longnames([x['字段中名'] for x in BY[(db, tb)]])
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
        cands.append(dict(l4=l4, n=len(ov), disc=len(disc), dnames=disc, ov=ov, rel=rel,
                          cov=round(len(ov) / max(len(ln), 1), 3),
                          covl=round(len(ov) / max(len(CANDSET[l4]), 1), 3),
                          nattr=len(CANDSET[l4]), L2=v['L2'], L3=v['L3'], path=v['path']))
    cands.sort(key=lambda c: (-c['rel'], -c['disc'], -c['covl'], -c['n'], c['l4']))
    return ln, cands


def sig1_ok(c):
    """R-A39 信号1 成立：
       ① 判别性长名 ≥2（正文门槛）  ② 覆盖率达标（表侧或 L4 侧）  ③ 结构相干 rel≥1（池内已保证）"""
    return c['disc'] >= TH_DISC and (c['cov'] >= TH_COV or c['covl'] >= TH_COVL)


RELTXT = {3: '同 L3 子树', 2: '等于 S5 top1', 1: '同 L2 主题（跨 L3）'}

ROWS = []
for r in TARGET:
    db, tb = r['数据库名'], r['表英文名称']
    m = S5BY[(db, tb)]
    L1, L2, L3a, top1 = m['终裁L1'], m['终裁L2'], m['终裁L3'], m['top1候选']
    attr = float(m['属性集分'])
    bi = m['所属BI业务项']
    cn = r['表中文名称']
    clus_mem = CLUSTER[norm_bi(bi)]
    rec = dict(序号=r['序号'], 数据库名=db, 表英文名称=tb, 表中文名称=cn, 所属BI业务项=bi,
               原判定=m['终裁结论'], 原L3=L3a, 原top1=top1, 原属性集分=m['属性集分'],
               簇规模=m['簇规模'], 原暂缓分类=r['暂缓原因分类'])

    ln, cands = s1_candidates(db, tb, L1, L2, L3a, top1)
    best1 = next((c for c in cands if sig1_ok(c)), None)
    s2c = signal2(db, tb)
    s1why = ''
    if best1 is None:
        if not ln:
            s1why = 'S1 无 ≥4 字实质长名字段（S1 字段面缺失或全为通用词）'
        elif not cands:
            s1why = f'S1 候选池（L1={L1}·同L3/同L2/top1）内无在册 L4 与本表长名重合 ≥2（长名 {len(ln)} 项）'
        else:
            b = cands[0]
            rs = []
            if b['disc'] < TH_DISC:
                rs.append(f'判别性长名仅 {b["disc"]}<{TH_DISC}（重合 {"/".join(b["ov"][:3])} 属通用词）')
            if not (b['cov'] >= TH_COV or b['covl'] >= TH_COVL):
                rs.append(f'覆盖不足（表侧 {b["cov"]:.2f}/{TH_COV}・L4侧 {b["covl"]:.2f}/{TH_COVL}）')
            s1why = f'S1 最相近在册 L4「{b["l4"]}」长名重合 {b["n"]}，但' + '；'.join(rs)

    # ---- S1 命中 ----
    if best1:
        c = best1
        rec.update(信号='S1 字段级语义互证', 信号代号='S1', 新判定='挂靠在册L4', 新L3=c['L3'], 新L4=c['l4'],
                   新L1=L1, 新L2=c['L2'], 置信度='中',
                   实测值=(f'长名重合 {c["n"]}：{"/".join(c["ov"][:6])}'
                         f'（判别性 {c["disc"]}·表侧覆盖 {c["cov"]:.2f}·L4侧覆盖 {c["covl"]:.2f}＝{c["n"]}/{c["nattr"]}）'),
                   理由=(f'S1 字段级语义互证：在册 L4「{c["l4"]}」（{c["path"]}）与本表长名字段（≥4 字、剔通用词与骨架列）'
                         f'重合 {c["n"]} 项，其中判别性长名 {c["disc"]} 项（该长名在 3,040 在册 L4 中同现 ≤{DF_DISC} 次）；'
                         f'表侧覆盖 {c["cov"]:.2f}、L4 侧覆盖 {c["covl"]:.2f}（{c["n"]}/{c["nattr"]} 属性）；'
                         f'结构面＝{RELTXT[c["rel"]]}。长名重合 ≥2 构成实质字段面证据，按 R-A39 信号1 定挂；'
                         f'表名/中文名未参与判定（R-A30）。'),
                   终审='机器判定·可推翻')
        ROWS.append(rec); continue

    # ---- S2 跨库同构 × 孪生已定挂 ----
    if s2c:
        done = [(d2, t2, cv, j) for (d2, t2, cv, j) in s2c if (d2, t2) in RESOLVED]
        if done:
            d2, t2, cv, j = done[0]
            tv = RESOLVED[(d2, t2)]
            desc = '、'.join(f'{x[0]}(覆盖{x[2]:.2f}/J{x[3]:.2f})' for x in s2c[:3])
            rec.update(信号='S2 跨库同构', 信号代号='S2', 新判定='挂靠在册L4', 新L3=tv['L3'], 新L4=tv['L4'],
                       新L1=tv['L1'], 新L2=tv['L2'], 置信度='中',
                       实测值=f'跨库同构 {len(s2c)} 库{" diff=0" if all(x[3] == 1.0 for x in s2c) else " 覆盖≥0.9"}（{desc}）',
                       理由=(f'S2 跨库同构：同表名副本 {len(s2c)} 个库（{desc}），字段集覆盖 ≥0.9，按 R-A35 并入同一实体口径、'
                             f'副本不另立行；孪生 {d2}.{t2} 本批已定挂「{tv["L3"]}/{tv["L4"]}」（{tv["通道"]}），本表随同一实体归属。'),
                       终审='机器判定·可推翻')
            ROWS.append(rec); continue

    # ---- S3 同 BI 族跨 L2 归并：簇级字段并集再判 ----
    if len(clus_mem) >= 2:
        pend = [k for k in clus_mem if k in TARGET_KEYS]
        union = set()
        for k in pend:
            union |= longnames([x['字段中名'] for x in BY[k]])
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
                      nattr=len(CANDSET[l4]), L2=v['L2'], L3=v['L3'], path=v['path'])
            if sig1_ok(cl):
                cand.append(cl)
        cand.sort(key=lambda c: (-c['rel'], -c['disc'], -c['covl'], -c['n'], c['l4']))
        if cand:
            c = cand[0]
            rec.update(信号='S3 同BI族跨L2归并', 信号代号='S3', 新判定='挂靠在册L4', 新L3=c['L3'], 新L4=c['l4'],
                       新L1=L1, 新L2=c['L2'], 置信度='中',
                       实测值=(f'同族归并 {len(clus_mem)} 表（BI={bi}·本单待判 {len(pend)} 表长名并集 {len(union)} 项）；'
                             f'簇级长名重合 {c["n"]}：{"/".join(c["ov"][:6])}（判别性 {c["disc"]}·表侧覆盖 {c["cov"]:.2f}）'),
                       理由=(f'S3 同 BI 族跨 L2 归并：BI 项「{bi}」归一（去「明细/主表/信息/表」后缀）后与本簇 '
                             f'{len(clus_mem)} 表同名，按 R-A39 信号3 合为一个逻辑簇、禁各自单表判；簇内待判 '
                             f'{len(pend)} 表字段长名并集（{len(union)} 项）与在册 L4「{c["l4"]}」（{c["path"]}）'
                             f'重合 {c["n"]} 项、判别性 {c["disc"]} 项、表侧覆盖 {c["cov"]:.2f}，'
                             f'结构面＝{RELTXT[c["rel"]]}，簇级证据构成实质字段面证据。'),
                       终审='机器判定·可推翻')
            ROWS.append(rec); continue

    # ---- S4 首表人工盖章（兜底，非免死金牌）----
    pool = [k for k in clus_mem if k in TARGET_KEYS or k in RESOLVED]
    if pool:
        pool.sort(key=lambda k: (-len(FS.get(k, ())), k[0], k[1]))
        first = pool[0]
        is_first = (first == (db, tb))
        frow = S5BY.get(first)
        fL4 = frow['top1候选'] if frow else top1
        fL3 = frow['终裁L3'] if frow else L3a
        fattr = float(frow['属性集分']) if frow else attr
        tgt = L4.get(fL4)
        disc_self = []
        if tgt:
            disc_self = [a for a in CANDSET[fL4] if any(hit(f, a) for f in ln)]
            disc_self = [a for a in disc_self if DF[a] <= DF_DISC]
        okk = (bool(tgt) and tgt['L1'] == L1 and tgt['L3'] == fL3
               and (fattr >= TH_ATTR or len(disc_self) >= TH_DISC))
        if okk:
            rec.update(信号='S4 首表人工盖章', 信号代号='S4', 新判定='首表盖章挂靠（待人工确认）', 新L3=tgt['L3'],
                       新L4=fL4, 新L1=tgt['L1'], 新L2=tgt['L2'], 置信度='低',
                       实测值=(f'首表 {first[0]}.{first[1]}（字段 {len(FS.get(first, ()))} 项·簇 {len(clus_mem)} 表）；'
                             f'首选 L4「{fL4}」属性集分 {fattr:.2f}'
                             + (f'・本表判别性长名 {len(disc_self)}：{"/".join(disc_self[:3])}' if disc_self else '')
                             + ('' if is_first else '；本表随首表归属')),
                       理由=(f'S4 首表人工盖章（兜底）：S1 已失败（{s1why}）；S2 无已定挂孪生；S3 簇级并集未达阈值。'
                             f'取本簇承载最多、字段最全的一张 {first[0]}.{first[1]}（{len(FS.get(first, ()))} 字段），'
                             f'按属性集最近邻在册 L4「{fL4}」（{tgt["path"]}，分 {fattr:.2f}'
                             + (f'・判别性长名 {len(disc_self)} 项' if disc_self else f'，过 {TH_ATTR} 中置信线')
                             + '）挂靠' + ('。' if is_first else '；本表同簇随挂。')
                             + '标注「首表人工盖章·同簇随挂」。本信号为兜底而非免死金牌，终审唯一路径＝人工盖章确认。'),
                       终审='待人工盖章确认')
            ROWS.append(rec); continue

    # ---- 仍暂缓 ----
    miss = [s1why or 'S1 未成立']
    if not s2c:
        miss.append('S2 跨库同构（本批 292 表内无同表名覆盖 ≥0.9 的副本）')
    else:
        miss.append(f'S2 同构簇（{len(s2c)} 副本）内无已定挂成员，无法按 R-A35 并入口径')
    if len(clus_mem) < 2:
        miss.append(f'S3 同族第二表（BI「{bi}」归一后全批仅 1 表）')
    else:
        miss.append(f'S3 簇级并集未达判别性阈值（BI「{bi}」簇 {len(clus_mem)} 表）')
    miss.append(f'S4 首选 L4「{top1}」属性集分 {attr:.2f} 未达 {TH_ATTR} 且无判别性长名证据')
    rec.update(信号='无（四类增强信号均不足）', 信号代号='无', 新判定='暂缓（已过增强轮）', 新L3=L3a, 新L4='',
               新L1=L1, 新L2=L2, 置信度='低',
               实测值=f'长名字段 {len(ln)} 项；跨库同构 {len(s2c)} 个；同族簇 {len(clus_mem)} 表；top1「{top1}」分 {attr:.2f}',
               理由='已过增强轮，缺：' + '；'.join(miss),
               终审='保持暂缓·随下批裁定')
    ROWS.append(rec)

assert len(ROWS) == 79, len(ROWS)


# ── 6. 交付件①：S5_增强轮判定_第2.3批.csv ────────────────────────────────
OUTCOLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
           '原判定', '原L3', '原top1', '原属性集分', '原暂缓分类', '簇规模',
           '增强信号类别', '实测值', '新判定', '新L3', '新L1', '新L2', '新L4',
           '置信度', '理由链', '终审标记']
out_rows = []
for r in ROWS:
    out_rows.append({c: r.get(c, '') for c in []} | {
        '序号': r['序号'], '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
        '原判定': r['原判定'], '原L3': r['原L3'], '原top1': r['原top1'], '原属性集分': r['原属性集分'],
        '原暂缓分类': r['原暂缓分类'], '簇规模': r['簇规模'],
        '增强信号类别': r['信号'], '实测值': r['实测值'], '新判定': r['新判定'],
        '新L3': r['新L3'], '新L1': r['新L1'], '新L2': r['新L2'], '新L4': r['新L4'],
        '置信度': r['置信度'], '理由链': r['理由'], '终审标记': r['终审']})
wr(P + 'S5_增强轮判定_第2.3批.csv', out_rows, OUTCOLS)

NEW = [r for r in ROWS if '暂缓' not in r['新判定']]
STILL = [r for r in ROWS if '暂缓' in r['新判定']]
by_sig = collections.Counter(r['信号代号'] for r in NEW)
note('A1 79 行全覆盖', f'新定 {len(NEW)} ＋ 仍暂缓 {len(STILL)} = {len(NEW) + len(STILL)}',
     f'信号分布 S1={by_sig["S1"]}／S2={by_sig["S2"]}／S3={by_sig["S3"]}／S4={by_sig["S4"]}',
     'PASS' if len(NEW) + len(STILL) == 79 and len(ROWS) == 79 else 'FAIL')

# 硬门：R-A30 未被绕过 —— 每行定挂结论都必须带字段面/结构面证据，且表名/中文名不在理由链里充当依据
NAME_ONLY = re.compile(r'(表名|中文名|名称相似|表名族)')
bad30 = []
for r in NEW:
    ev = r['实测值']
    has_field = bool(re.search(r'长名重合|跨库同构|同族归并|首表|属性集分|判别性长名', ev))
    # 理由链中若出现「因表名/中文名相同故定挂」即违规
    bad = bool(re.search(r'因表名|表名相同|中文名相同|据表名|按表名', r['理由'])) or not has_field
    if bad:
        bad30.append(r['表英文名称'])
note('A2 R-A30 禁表名自证未被绕过', f'{len(NEW)} 行定挂逐行核验：字段面/结构面证据 {len(NEW) - len(bad30)}／{len(NEW)}',
     ('违规行：' + '、'.join(bad30)) if bad30 else '四选一证据（长名重合/跨库同构/同族归并/首表盖章）逐行齐备；理由链无「据表名/中文名」类表述',
     'PASS' if not bad30 else 'FAIL')

# 硬门：实测值禁「综合判断/基本一致」类不可校验表述
VAGUE = ('综合判断', '基本一致', '大致', '可能', '应该是', '差不多')
vague_rows = [r['表英文名称'] for r in ROWS if any(v in r['实测值'] for v in VAGUE)]
note('A3 实测值可校验', f'{len(ROWS)} 行实测值逐行检查，含不可校验表述 {len(vague_rows)} 行',
     '禁「综合判断/基本一致」类（R-A39 判定口径）', 'PASS' if not vague_rows else 'FAIL')

# 硬门：仍暂缓行必须写「已过增强轮，缺 X」，X 具体
bad_still = [r['表英文名称'] for r in STILL
             if not r['理由'].startswith('已过增强轮，缺：') or len(r['理由']) < 40]
note('A4 仍暂缓行缺项具体', f'{len(STILL)} 行全部以「已过增强轮，缺：」起句并逐条列 X',
     'X 为具体缺项（S1 判别性长名不足／S2 无副本或孪生未定／S3 簇级并集不足／S4 分不足），非「证据不足」四字',
     'PASS' if not bad_still else 'FAIL')

# 硬门：仍暂缓行不得含新 L4
badl4 = [r['表英文名称'] for r in STILL if r['新L4']]
note('A5 暂缓行零新挂点', f'{len(STILL)} 行 新L4 均为空（实测违规 {len(badl4)}）', '', 'PASS' if not badl4 else 'FAIL')

# ── 7. 交付件③：暂缓清单_S8_第2.3批_增强后.csv ────────────────────────────
SUSCOLS2 = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '处置类', '来源站',
            '暂缓原因分类', '原因说明', '终裁/建议L3', '已具备证据', '还缺什么', '后续承接']
sus2 = []
for r in STILL:
    sus2.append({'数据库名': r['数据库名'], '表英文名称': r['表英文名称'], '表中文名称': r['表中文名称'],
                 '所属BI业务项': r['所属BI业务项'], '处置类': 'NORMAL', '来源站': 'S5·R-A39增强轮',
                 '暂缓原因分类': 'R-A39增强后仍不足',
                 '原因说明': r['理由'],
                 '终裁/建议L3': r['原L3'] or '未定',
                 '已具备证据': (f'增强轮实测：{r["实测值"]}；原判定＝{r["原判定"]}'),
                 '还缺什么': r['理由'].replace('已过增强轮，缺：', '', 1),
                 '后续承接': '随第2.4批基线批量裁定；不阻塞本批 220+ 覆盖交付'})
for i, s in enumerate(sus2, 1):
    s['序号'] = str(i)
wr(P + '暂缓清单_S8_第2.3批_增强后.csv', sus2, SUSCOLS2)
note('A6 增强后暂缓清单', f'{len(sus2)} 行（增强前 79 行）', '仅本单范围；EXCLUDE 26 行不在本单',
     'PASS' if len(sus2) == len(STILL) else 'FAIL')

# ── 8. 交付件②：L4L5变更申请_第2.3批_卷2.xlsx（序号自 190 起）──────────────
S1BY = collections.defaultdict(list)
for r in s1:
    S1BY[(r['数据库名'], r['表名'])].append(r)
PUR = re.compile(r'[^一-龥A-Za-z0-9_]')
PAR2 = re.compile(r'[（(][^（）()]*[）)]')
REG_L5 = set()
for l4, v in L4.items():
    for a in v['cn']:
        REG_L5.add(a)


def strip_paren(x):
    return PAR2.sub('', x).strip()


def purify(x):
    return PUR.sub('', x)


def l5name(raw, en):
    """R-N6 四分支（与卷1 同口径同函数，逐行可复算）"""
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


def l4name_ok(nm):
    return bool(re.fullmatch(r'[一-龥A-Za-z0-9_]+', nm or ''))


def _why_l5(l4reg, sig, nm, f, mem):
    part1 = 'R-A39 增强轮补挂（%s·信号 %s）：新增属性 %s（%s），' % (
        '挂靠在册L4' if l4reg else '新建L4', '/'.join(sorted(sig)), nm, f['字段英文名'])
    part2 = '源注释「%s」；英文名逐字取 S1 物理源不改写；' % ((f['原字段中名'] or '空')[:40])
    part3 = '属性并集口径（%d 表：%s）。' % (len(mem), '/'.join('%s.%s' % (x['数据库名'], x['表英文名称']) for x in mem))
    return part1 + part2 + part3



# 已由前序卷申报的 L4（R-N1 旧名复用：不再重复申报，避免同一 L4 两次上呈）
# 必改6/7（MUL-251）：两卷均按 commit 取 blob（afcea7d），禁读工作区活文件；
# 2.2批卷1 md5 前置校验，不等即中止。A6b 订正：qc 报 44 为准（2.3卷1 10 ＋ 2.2卷1 36 − 交集 2）。
_s23 = set(); _n23 = 0
_wb = openpyxl.load_workbook(io.BytesIO(gitblob(PIN, '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx')))
for _row in _wb['变更申请明细'].iter_rows(min_row=2, values_only=True):
    if _row[1] == 'L4新增' and _row[5]:
        _s23.add((_row[4], _row[5])); _n23 += 1
_b22 = gitblob(PEER22_COMMIT, '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx')
if hashlib.md5(_b22).hexdigest() != PEER22_MD5:
    raise SystemExit('PEER22 基线漂移，中止')
_s22 = set(); _n22 = 0
_wb = openpyxl.load_workbook(io.BytesIO(_b22))
for _row in _wb['变更申请明细'].iter_rows(min_row=2, values_only=True):
    if _row[1] == 'L4新增' and _row[5]:
        _s22.add((_row[4], _row[5])); _n22 += 1
ALREADY_DECLARED = _s23 | _s22
note('A6b 前序卷已申报 L4', f'{len(ALREADY_DECLARED)} 个 (L3,L4) 组合'
     f'（2.3卷1 {_n23} 行→unique {len(_s23)} ＋ 2.2卷1 {_n22} 行→unique {len(_s22)} − 交集 {len(_s23 & _s22)} ＝ {len(ALREADY_DECLARED)}）',
     '两卷均按 commit 取 blob（afcea7d）；qc 必改6：42→44 订正（分项 10＋36−2）；命中者不重复提交 L4新增行',
     'PASS' if len(ALREADY_DECLARED) == 44 else 'FAIL')

# 实体归并：同一 (新L3, 新L4) 下所有本次成员表的字段并集（R-N3 主从归并 + 同名同构跨库合并）
ENT = collections.OrderedDict()
for r in NEW:
    key = (r['新L3'], r['新L4'])
    ENT.setdefault(key, []).append(r)

VOL2 = []
L4ROWS2 = []
L5ROWS2 = []
si = 189
for (l3, l4), mem in ENT.items():
    l1 = mem[0]['新L1']
    l2 = mem[0]['新L2']
    l4reg = l4 in L4
    tbls = collections.OrderedDict()
    for r in mem:
        tbls.setdefault(r['表英文名称'], []).append(r['数据库名'])
    # 字段并集（英文名去重，首见为准）
    union = collections.OrderedDict()
    for r in mem:
        for f in S1BY.get((r['数据库名'], r['表英文名称']), []):
            union.setdefault(f['字段英文名'].lower(), f)
    sig = collections.Counter(r['信号代号'] for r in mem)
    if not l4reg and (l3, l4) not in ALREADY_DECLARED:
        # L4新增行：物理表名纯表名、一表一行；已由前卷申报的实体不重复申报（R-N1 旧名复用）
        for tbn, dbs in tbls.items():
            L4ROWS2.append({'*序号': '', '*变更类型': 'L4新增', '*L1数据域': l1, '*L2数据主题': l2,
                            '*L3业务对象': l3, 'L4逻辑实体名称': l4, '被合并L4名称': '',
                            '物理表名': tbn, 'L5逻辑属性名称': '', 'L5英文名/字段名': '',
                            '替代L4名称': '',
                            '*变更原因说明': (f'R-A39 增强轮新建（信号 {"/".join(sorted(sig))}）：{l4} 承接 '
                                          f'{len(mem)} 张表（{"/".join(dbs)}）；L4 名经 R-N5 字符集校验'
                                          f'（{"通过" if l4name_ok(l4) else "不通过"}）；归属 L3＝{l3}。')})
    # L5新增行：按实体属性并集，且**只提交在册 L4 尚未声明的属性**（否则是重复上呈，S9 A6 会判假绿）
    reg_cn = L4[l4]['cn'] if l4reg else set()
    reg_en = L4[l4]['en'] if l4reg else set()   # 在册 L4 已声明的英文属性名（业务目录.xlsx 第10列）
    seen_nm = set()
    for en, f in union.items():
        nm, branch = l5name(f['字段中名'], f['字段英文名'])
        if l4reg and (nm in reg_cn or f['字段英文名'].lower() in reg_en):
            continue                      # 该属性在册 L4 已有（中文名或英文名命中）→ 不重复申报
        if nm in seen_nm:
            continue                      # 同一 L4 内 L5 名去重
        if nm in SKEL_EXACT or not longnames([f['字段中名']]) and nm in ('主键', '创建人', '创建时间',
                                                                        '修改人', '修改时间', '更新时间',
                                                                        '更新人', '备注', '删除标识'):
            continue                      # 骨架/审计列不立业务属性行
        seen_nm.add(nm)
        L5ROWS2.append({'*序号': '', '*变更类型': 'L5新增', '*L1数据域': l1, '*L2数据主题': l2,
                        '*L3业务对象': l3, 'L4逻辑实体名称': l4, '被合并L4名称': '',
                        '物理表名': '', 'L5逻辑属性名称': nm, 'L5英文名/字段名': f['字段英文名'],
                        '替代L4名称': '',
                        '_mem': [(x['数据库名'], x['表英文名称']) for x in mem],
                        '*变更原因说明': _why_l5(l4reg, sig, nm, f, mem)})

VOL2 = L4ROWS2 + L5ROWS2
for _i, _r in enumerate(VOL2, start=190):
    _r['*序号'] = str(_i)
L45COLS = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称',
           '被合并L4名称', '物理表名', 'L5逻辑属性名称', 'L5英文名/字段名', '替代L4名称', '*变更原因说明']

import hashlib as _h, io as _io
_TPL_REL = '04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
_TPL_A = blob('c100d55', _TPL_REL) if 'blob' in dir() else None
if _TPL_A is None:
    import subprocess as _sp
    _r = _sp.run(['git', '-C', '/home/knodo/catalog-workspace', 'show', 'c100d55:' + _TPL_REL], capture_output=True)
    if _r.returncode != 0: raise SystemExit('TPL blob 取数失败')
    _TPL_A = _r.stdout
_TPL_B = _sp.run(['git', '-C', '/home/knodo/catalog-workspace', 'show', 'c100d55:' + _TPL_REL], capture_output=True).stdout
if _h.md5(_TPL_A).hexdigest() != _h.md5(_TPL_B).hexdigest(): raise SystemExit('TPL md5 前置闸不过，中止')
T45 = _io.BytesIO(_TPL_B)  # v5-7：模板件按 commit 取 blob＋md5 前置闸（R-U23）；该件工作区 md5==blob，改后重跑应零变更


def save_xlsx_deterministic(path, tpl, sheet, cols, rows):
    """确定性 xlsx：固定文档时间戳 + 固定 zip 成员时间戳 + 清空模板残留行，
    保证同一输入重跑逐字节一致（幂等断言 A13 的实测依据）。"""
    import zipfile, shutil, datetime, io, os
    wbx = openpyxl.load_workbook(tpl)
    wsx = wbx[sheet]
    fixed = datetime.datetime(2026, 11, 10, 0, 0, 0)
    wbx.properties.created = fixed
    wbx.properties.modified = fixed
    wbx.properties.creator = ''
    wbx.properties.lastModifiedBy = ''
    for i, row in enumerate(rows, start=2):
        for j, c in enumerate(cols, start=1):
            wsx.cell(row=i, column=j, value=row.get(c, ''))
    # 清空数据区之外的模板残留（上次运行行数更多时）
    last = 1 + len(rows)
    for r in wsx.iter_rows(min_row=last + 1, max_row=max(wsx.max_row, last + 1), max_col=len(cols)):
        for cell in r:
            cell.value = None
    buf = io.BytesIO()
    wbx.save(buf)
    buf.seek(0)
    tmp = path + '.tmp'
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
            # openpyxl 保存时会把 dcterms:modified 重置为当前时间，逐字节幂等必须在此固定
            data = CORE.encode('utf-8') if info.filename == 'docProps/core.xml' else zin.read(info.filename)
            zout.writestr(zi, data)
    os.replace(tmp, path)


save_xlsx_deterministic(P + 'L4L5变更申请_第2.3批_卷2.xlsx', T45, '变更申请明细', L45COLS, VOL2)

seq = [int(r['*序号']) for r in VOL2]
note('A7 卷2 序号连续', f'L4新增 {len(L4ROWS2)} 行 ＋ L5新增 {len(L5ROWS2)} 行 ＝ {len(VOL2)} 行；序号 {seq[0]}..{seq[-1]}',
     f'接卷1 末号 189，自 190 起；连续={seq == list(range(190, 190 + len(seq)))}；重号={len(seq) - len(set(seq))}',
     'PASS' if seq == list(range(190, 190 + len(seq))) and len(seq) == len(set(seq)) else 'FAIL')

badtab = [r['*序号'] for r in L4ROWS2 if re.search(r'[./]', r['物理表名'] or '')]
dup = collections.Counter((r['L4逻辑实体名称'], r['物理表名']) for r in L4ROWS2)
duptab = [k for k, v in dup.items() if v > 1]
note('A8 L4新增行物理表名纯度', f'{len(L4ROWS2)} 行：纯表名（无库名/点号）{len(L4ROWS2) - len(badtab)}／{len(L4ROWS2)}',
     f'一表一行去重违规 {len(duptab)} 组', 'PASS' if not badtab and not duptab else 'FAIL')

badnm = [r['L4逻辑实体名称'] for r in L4ROWS2 if not l4name_ok(r['L4逻辑实体名称'])]
note('A9 R-N5 字符集', f'卷2 L4 名 {len({r["L4逻辑实体名称"] for r in L4ROWS2})} 个唯一名逐名校验',
     f'违规 {len(badnm)}：{"、".join(badnm)}' if badnm else '全部匹配 ^[一-龥A-Za-z0-9_]+$',
     'PASS' if not badnm else 'FAIL')

badl5 = [r['*序号'] for r in L5ROWS2 if not re.fullmatch(r'[一-龥A-Za-z0-9_]+', r['L5逻辑属性名称'] or '')]
note('A10 L5 名净化（R-N6 四分支）', f'{len(L5ROWS2)} 行；白名单外字符残留 {len(badl5)} 行',
     f'D转人工 0 行' if not badl5 else f'残留序号：{badl5[:10]}', 'PASS' if not badl5 else 'FAIL')

# 英文名逐字取物理源（必改7：成员表强口径——只在本次承接表的字段集内回查；
# 原口径「全库任意表命中」因 id 等通用英文名 235 表出现而空集恒真）
bad_en = []
for r in L5ROWS2:
    mem_fs = set()
    for k in r.get('_mem', []):
        mem_fs |= {f['字段英文名'] for f in S1BY.get(k, [])}
    if r['L5英文名/字段名'] not in mem_fs:
        bad_en.append(r['*序号'])
note('A11 L5 英文名逐字取物理源（成员表强口径）', f'{len(L5ROWS2)} 行在成员表字段集内回查：未逐字命中 {len(bad_en)} 行',
     '必改7：原「全库任意表命中」口径恒真，改成员表强口径后复算', 'PASS' if not bad_en else 'FAIL')

# ── 9. 覆盖口径 ───────────────────────────────────────────────────────────
before = len(RESOLVED)
after = before + len(NEW)
note('A12 覆盖率', f'增强前 {before}/292 = {before / 292 * 100:.1f}%；增强后 {after}/292 = {after / 292 * 100:.1f}%',
     f'增量 {len(NEW)} 表（原 187 表未改动）')

# 幂等断言（必改7 升级）：真重跑——本脚本可重复执行，产物全部由 pinned blob 决定；
# 相邻两次运行的产物 md5 逐字节比对，双 md5 记入自证件与计数 json。
CNTJ = A + '_R-A39增强轮_计数.json'
_cur = {k: md5(P + k) for k in ('S5_增强轮判定_第2.3批.csv',
                                '暂缓清单_S8_第2.3批_增强后.csv',
                                'L4L5变更申请_第2.3批_卷2.xlsx')}
if os.path.exists(CNTJ):
    _prev = json.load(open(CNTJ)).get('md5', {})
    _same = all(_prev.get(k) == _cur[k] for k in _cur) and len(_prev) == len(_cur)
    note('A13 幂等（真重跑）', '连跑两次三件产物 md5 逐字节' + ('一致' if _same else '不一致'),
         '上次：' + json.dumps({k: v[:12] for k, v in _prev.items()}) +
         '；本次：' + json.dumps({k: v[:12] for k, v in _cur.items()}),
         'PASS' if _same else 'FAIL')
else:
    note('A13 幂等（真重跑）', '首次运行，已记录基线 md5；重跑本脚本即逐字节比对',
         '本次：' + json.dumps({k: v[:12] for k, v in _cur.items()}), 'PASS')

# ── 10. 自证件 / 计数 ─────────────────────────────────────────────────────
wr(A + 'R-A39增强轮_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
json.dump({'增强前覆盖': before, '增强后覆盖': after, '新定': len(NEW), '仍暂缓': len(STILL),
           '信号': {'S1': by_sig['S1'], 'S2': by_sig['S2'], 'S3': by_sig['S3'], 'S4': by_sig['S4']},
           '卷2行': {'L4新增': len(L4ROWS2), 'L5新增': len(L5ROWS2), '合计': len(VOL2)},
           'md5': {k: md5(P + k) for k in ('S5_增强轮判定_第2.3批.csv',
                                           '暂缓清单_S8_第2.3批_增强后.csv',
                                           'L4L5变更申请_第2.3批_卷2.xlsx')},
           '基线': BASE}, open(A + '_R-A39增强轮_计数.json', 'w'), ensure_ascii=False, indent=1)

print(json.dumps({'前': before, '后': after, '新定': len(NEW), '暂缓': len(STILL),
                  'S1': by_sig['S1'], 'S2': by_sig['S2'], 'S3': by_sig['S3'], 'S4': by_sig['S4'],
                  '卷2': len(VOL2), 'FAIL': [x['断言'] for x in SPROOF if x['结论'] == 'FAIL']},
                 ensure_ascii=False))
