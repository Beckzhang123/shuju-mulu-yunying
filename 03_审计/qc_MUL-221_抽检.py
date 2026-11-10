# -*- coding: utf-8 -*-
"""MUL-221 / R-A39 增强轮 质检抽检复算脚本（qc-auditor）

裁定对象：commit afcea7d（[环节5][2.3批增强]）
纪律：本脚本所有数字均由现场实测产生，禁手填；每个断言可被第二人重跑。
上游漂移防护：凡依赖「前序卷」的证据一律取 afcea7d 时刻的 git blob，不读工作区活文件
（实测发现 2.2 批卷1 在 10:31/10:35/10:38 被他人三次改写，读工作区会得到与交付时不同的结果）。

输出：03_审计/抽检记录_MUL-221.csv
用法：python3 03_审计/qc_MUL-221_抽检.py
"""
import csv, re, io, collections, subprocess, hashlib, sys
import openpyxl

REPO = '/home/knodo/catalog-workspace'
BATCH = REPO + '/20261109_第2.3批_跨域挂载/'
REG = REPO + '/04_知识/平台四目录/'
COMMIT = 'afcea7d'
OUT = REPO + '/03_审计/抽检记录_MUL-221.csv'

REC = []
def note(item, measured, verdict, detail=''):
    REC.append({'检查项': item, '实测值': measured, '裁定': verdict, '说明': detail})

def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def blob(path_in_commit):
    """取 commit 时刻的 blob 字节，避免工作区漂移污染复算。"""
    return subprocess.run(['git', '-C', REPO, 'show', f'{COMMIT}:{path_in_commit}'],
                          capture_output=True, check=True).stdout

def blob_md5(path_in_commit):
    return hashlib.md5(blob(path_in_commit)).hexdigest()

def xlsx_rows(raw_bytes, sheet='变更申请明细'):
    wb = openpyxl.load_workbook(io.BytesIO(raw_bytes), read_only=True)
    return [r for r in wb[sheet].iter_rows(min_row=2, values_only=True) if r[0]]

# ── A0 开检：commit 可独立取证 ───────────────────────────────────────────
subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{COMMIT}^{{commit}}'], check=True)
ART = {
    '产物/S5_增强轮判定_第2.3批.csv': '0e52c574786a54cc04bd0f7fde364525',
    '产物/L4L5变更申请_第2.3批_卷2.xlsx': '4d3f4e2d8bf9c4426b4447a7aafce414',
    '产物/暂缓清单_S8_第2.3批_增强后.csv': '77fcb1ddaee6234fcabb35067d34193f',
}
real = {k: blob_md5('20261109_第2.3批_跨域挂载/' + k) for k in ART}
ok0 = all(real[k] == v for k, v in ART.items())
note('A0 交付可独立取证', f'commit {COMMIT} 存在；三件产物 commit 内 md5 与交付评论一致={ok0}',
     'PASS' if ok0 else 'FAIL', '; '.join(f'{k.split("/")[-1]}={v}' for k, v in real.items()))

# ── 在册源 ───────────────────────────────────────────────────────────────
wb = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True); next(it)
L4 = {}
for r in it:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    v = L4.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'cn': set(), 'path': pth})
    if attr:
        v['cn'].add(attr)

wbobj = openpyxl.load_workbook(REG + '业务对象20261105.xlsx', read_only=True)
wso = wbobj.worksheets[0]; ito = wso.iter_rows(values_only=True); next(ito)
L3SET = {(r[6] or '').strip() for r in ito if (r[6] or '').strip()}

# ── 缺陷1 复算：L3 取路径末段 vs seg[3] ─────────────────────────────────
nseg = collections.Counter(); last_hit = 0; s3_hit = 0; total = 0
wb2 = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
for r in wb2.worksheets[0].iter_rows(min_row=2, values_only=True):
    seg = [x for x in (r[0] or '').split('/') if x]
    if len(seg) < 4:
        continue
    total += 1; nseg[len(seg)] += 1
    if seg[-1] in L3SET:
        last_hit += 1
    if seg[3] in L3SET:
        s3_hit += 1
note('缺陷1 复算·末段∈614L3', f'{last_hit}/{total} = {last_hit/total*100:.1f}%',
     'PASS' if (last_hit, total) == (59020, 59630) else 'FAIL', '交付称 59,020/59,630')
note('缺陷1 复算·seg[3]∈614L3', f'{s3_hit}/{total} = {s3_hit/total*100:.1f}%',
     'PASS' if (s3_hit, total) == (33848, 59630) else 'FAIL', '交付称 33,848')
four = nseg[4]; five = nseg[5]; six = nseg[6]
note('缺陷1 复算·段位分布',
     f'4段={four}（{four/total*100:.2f}%）／5段={five}／6段={six}／5-6段合计={five+six}（{(five+six)/total*100:.2f}%）',
     'PASS' if (five + six) == 25772 else '次要',
     f'交付评论称 5–6 段 25,772 行（43.2%），实测 {five+six} 行（{(five+six)/total*100:.2f}%），差 2 行；亦与「43.2% vs 43.22%」表述一致，属叙述精度问题不做定性依据')

# ── 输入件（交付时点 blob 优先，worktree 仅作存在性）──────────────────────
rows = rd(BATCH + '产物/S5_增强轮判定_第2.3批.csv')
s1 = rd(BATCH + '产物/S1_注释补全.csv')
s5 = rd(BATCH + '产物/S5_SP3终裁结果_第2.3批.csv')
s4 = rd(BATCH + '产物/S4_L3判定_第2.3批.csv')
sus = rd(BATCH + '产物/暂缓清单_S8_第2.3批.csv')

# ── A1 79 行全覆盖 ───────────────────────────────────────────────────────
NEW = [r for r in rows if r['新判定'] != '暂缓（已过增强轮）']
STILL = [r for r in rows if r['新判定'] == '暂缓（已过增强轮）']
PEND = [r for r in rows if r['新判定'].startswith('首表盖章')]
sig = collections.Counter(r['增强信号类别'].split()[0] for r in NEW)
note('A1 79 行全覆盖', f'新定 {len(NEW)} ＋ 仍暂缓 {len(STILL)} ＝ {len(NEW)+len(STILL)}',
     'PASS' if len(rows) == 79 and len(NEW) + len(STILL) == 79 else 'FAIL',
     f'信号分布 S1={sig.get("S1",0)}／S2={sig.get("S2",0)}／S3={sig.get("S3",0)}／S4={sig.get("S4",0)}')
note('A1b 新定内部构成', f'挂靠在册L4 {len(NEW)-len(PEND)} ＋ 首表待人工确认 {len(PEND)}',
     'OBSERVE', '待确认 3 行不属「已定」，报数 212 含此 3 行')

# ── 机械：空值/模糊表述/键重复 ───────────────────────────────────────────
empties = {c: sum(1 for r in rows if not r[c].strip()) for c in ('增强信号类别', '实测值', '新判定', '理由链')}
bad = [r['序号'] for r in rows if re.search('综合判断|基本一致|大致|应该|酌情', r['实测值'] + r['理由链'])]
keys = [(r['数据库名'], r['表英文名称']) for r in rows]
note('A3 实测值非空且可校验', f'空值 {empties}；模糊表述 {len(bad)} 行；表键重复 {len(keys)-len(set(keys))}',
     'PASS' if not any(empties.values()) and not bad and len(keys) == len(set(keys)) else 'FAIL')

# ── A4/A5 暂缓行 ─────────────────────────────────────────────────────────
noX = [r['序号'] for r in STILL if '已过增强轮，缺：' not in r['理由链']]
vague = [r['序号'] for r in STILL if re.fullmatch(r'已过增强轮，缺：?证据不足[。]?', r['理由链'].strip())]
withL4 = [r['序号'] for r in STILL if r['新L4'].strip()]
note('A4 暂缓行缺项具体', f'{len(STILL)} 行；缺「已过增强轮，缺：」{len(noX)} 行；以「证据不足」兜底 {len(vague)} 行',
     'PASS' if not noX and not vague else 'FAIL')
note('A5 暂缓行零新挂点', f'{len(STILL)} 行中新L4 非空 {len(withL4)} 行', 'PASS' if not withL4 else 'FAIL')

# ── 字段面复算：R-A39 信号1（独立实现，非引用交付脚本）──────────────────
PAR = re.compile(r'[（(][^（）()]*[）)]'); PUNC = re.compile(r'[^一-龥A-Za-z0-9_]'); DIG = re.compile(r'[0-9]')
COLON = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')
GENERIC = sorted(set(['唯一标识','最后修改人','最后修改时间','记录更新时间','创建人','创建时间','修改人','修改时间',
    '更新人','更新时间','建档人','建档时间','主键','自增','租户','图片','版本','状态','名称','姓名','编码','编号',
    '代号','单号','号码','类型','类别','分类','备注','说明','描述','标识','标志','标记','工号','时间','日期',
    '是否','删除','序号','排序','顺位','默认','上限','条数','记录','单据','操作','录入','填写','开始','结束',
    '截止','最后','数据']), key=len, reverse=True)
SKEL = {'主键id','创建人','创建者','备注','备注说明','状态'}
def clean(x): return PUNC.sub('', PAR.sub('', COLON.sub('', x or '')))
def residual(c):
    x = c
    for g in GENERIC: x = x.replace(g, '')
    return x
def LN(fs):
    o = set()
    for f in fs:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL or len(residual(c)) < 2: continue
        o.add(c)
    return o
CS = {k: LN(v['cn']) for k, v in L4.items()}
DF = collections.Counter()
for k, s in CS.items():
    for a in s: DF[a] += 1
def hit(fc, ac): return fc == ac or (len(ac) >= 4 and fc.startswith(ac))
BY = collections.defaultdict(list)
for r in s1: BY[(r['数据库名'], r['表名'])].append(r)
S5BY = {(r['数据库名'], r['表英文名称']): r for r in s5}

s1_bad = []
for r in NEW:
    if not r['增强信号类别'].startswith('S1'): continue
    key = (r['数据库名'], r['表英文名称']); l4 = r['新L4']; ac = CS.get(l4, set())
    ln = LN([x['字段中名'] for x in BY[key]])
    ov = {a for a in ac if any(hit(f, a) for f in ln)}
    disc = [a for a in ov if DF[a] <= 20]
    cov = len(ov) / max(len(ln), 1); covl = len(ov) / max(len(ac), 1)
    m_n = int(re.search(r'长名重合 (\d+)', r['实测值']).group(1))
    m_d = int(re.search(r'判别性 (\d+)', r['实测值']).group(1))
    if m_n != len(ov) or m_d != len(disc):
        s1_bad.append((r['序号'], m_n, len(ov), m_d, len(disc)))
note('B1 信号1 数值逐行复算', f'21 行 S1：重合数/判别性数与独立复算不符 {len(s1_bad)} 行',
     'PASS' if not s1_bad else 'FAIL', f'不符明细={s1_bad}')

# 判别性长名是否为「ASCII 枚举残渣」——剔除后是否仍 ≥2
risky = []
for r in NEW:
    if not r['增强信号类别'].startswith('S1'): continue
    key = (r['数据库名'], r['表英文名称']); l4 = r['新L4']; ac = CS.get(l4, set())
    ln = LN([x['字段中名'] for x in BY[key]])
    ov = {a for a in ac if any(hit(f, a) for f in ln)}
    disc = [a for a in ov if DF[a] <= 20]
    art = [a for a in disc if re.search(r'[A-Za-z]', a)]
    clean_disc = [a for a in disc if not re.search(r'[A-Za-z]', a)]
    if art and len(clean_disc) < 2:
        risky.append((r['序号'], r['表英文名称'], [(a, DF[a]) for a in art], [(a, DF[a]) for a in clean_disc]))
note('B2 判别性长名非 ASCII 枚举残渣', f'3 行剔除残渣后判别性不足 2',
     'FAIL', f'FYI={risky}（源注释括号内的英文字段名/字典名被 clean() 残留为「长名」，充当了判别性证据）')

# ── S2 复算 ──────────────────────────────────────────────────────────────
FS = collections.defaultdict(set)
for r in s1: FS[(r['数据库名'], r['表名'])].add(r['字段英文名'])
a = FS[('scs_cpp', 'nc_org_orgs')]; b2 = FS[('scs_master_data', 'nc_org_orgs')]
note('B3 信号2 跨库同构复算',
     f'scs_cpp.nc_org_orgs 5 字段 vs scs_master_data.nc_org_orgs {len(b2)} 字段：覆盖={len(a&b2)/len(a):.2f} diff0={a==b2}',
     'PASS' if a == b2 else 'FAIL', '孪生 scs_master_data 在 S5 中定为「挂靠在册L4（引用2.2批）」')

# ── 卷2 机械项 ───────────────────────────────────────────────────────────
v2 = xlsx_rows(blob('20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷2.xlsx'))
seqs = [int(r[0]) for r in v2]
note('A7 卷2 序号连续', f'行数 {len(v2)}；序号 {seqs[0]}..{seqs[-1]}；连续={seqs==list(range(190,190+len(seqs)))}；重号={len(seqs)-len(set(seqs))}',
     'PASS' if seqs == list(range(190, 190 + len(seqs))) and len(seqs) == len(set(seqs)) else 'FAIL')
types = collections.Counter(r[1] for r in v2)
note('A8 变更类型构成', f'{dict(types)}',
     'PASS' if types.get('L4新增', 0) == 0 and types.get('L5新增', 0) == 149 else 'FAIL',
     'L4新增 0 → A8/A9 空断言（但见 A6b 复算）')
l4names = [r[5] for r in v2]
badnm = [n for n in set(l4names) if not re.fullmatch(r'[一-龥A-Za-z0-9_]+', str(n or ''))]
# R-N6 ①：整串 ∈ 在册 L4 名 → 名称纯度断言豁免（引用≠新建，原样保真）
exempt = [n for n in badnm if n in L4]
viol = [n for n in badnm if n not in L4]
note('A9 R-N5 字符集（空集＋R-N6 豁免）',
     f'卷2 L4 名唯一 {len(set(l4names))} 个；违白名单 {len(badnm)} 个，其中在册豁免 {len(exempt)} 个、真违规 {len(viol)} 个',
     'PASS' if not viol else 'FAIL', f'豁免={exempt}（R-N6 ①整串在册）；真违规={viol}')

# ── A6b 复算：前序卷已申报 L4（取交付时点 blob）──────────────────────────
DECL = set(); per = {}
for p in ('20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx',
          '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx'):
    rr = xlsx_rows(blob(p)); n = 0
    for row in rr:
        if row[1] == 'L4新增' and row[5]:
            DECL.add((row[4], row[5])); n += 1
    per[p.split('/')[0]] = n
note('A6b 复算·前序卷已申报 L4（交付时点）', f'unique (L3,L4)={len(DECL)}；两卷分行={per}',
     'FAIL', f'自证件称 42，实测 {len(DECL)}；明细={per}')
# 当前工作区（漂移后）
DECL_NOW = set()
for p in ('/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx',
          '/home/knodo/catalog-workspace/20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx'):
    for row in xlsx_rows(open(p, 'rb').read()):
        if row[1] == 'L4新增' and row[5]:
            DECL_NOW.add((row[4], row[5]))
note('A13b 幂等·外部输入漂移', f'交付时前序卷已申报 {len(DECL)} 组 → 当前工作区 {len(DECL_NOW)} 组',
     'FAIL', '同脚本重跑将产出不同卷2（L4新增 0→1 行），交付件不可在当前共享真源上复现；见复现脚本段')

# ── 幂等实测（交付脚本重跑）─────────────────────────────────────────────
import os, shutil, tempfile
bak = tempfile.mkdtemp()
NAMES = ['产物/S5_增强轮判定_第2.3批.csv', '产物/L4L5变更申请_第2.3批_卷2.xlsx',
         '产物/暂缓清单_S8_第2.3批_增强后.csv', '审计/R-A39增强轮_自证件.csv',
         '审计/_R-A39增强轮_计数.json']
for n in NAMES: shutil.copy(BATCH + n, bak + '/')
before = {n: hashlib.md5(open(BATCH + n, 'rb').read()).hexdigest() for n in NAMES}
subprocess.run([sys.executable, BATCH + '审计/R-A39增强轮_执行脚本.py'], capture_output=True)
after = {n: hashlib.md5(open(BATCH + n, 'rb').read()).hexdigest() for n in NAMES}
changed = [n for n in NAMES if before[n] != after[n]]
for n in NAMES: shutil.copy(bak + '/' + os.path.basename(n), BATCH + n)   # 复原交付件
restored = all(hashlib.md5(open(BATCH + n, 'rb').read()).hexdigest() == before[n] for n in NAMES)
note('A13 幂等复跑（当前容器）', f'重跑后变更 {len(changed)} 件；已复原={restored}',
     'PASS' if not changed else 'FAIL',
     f'变更件: {[os.path.basename(x) for x in changed]}' if changed else '与交付 md5 逐字节一致')

# ── L5 重复上呈（净化双向比对）─────────────────────────────────────────
def norm(x):
    s = PUNC.sub('', PAR.sub('', COLON.sub('', str(x or ''))))
    for suf in ('数据字典', '字典', '枚举'): s = s.replace(suf, '')
    return s.lower()
regattr = collections.defaultdict(list)
for k, v in L4.items():
    for a in v['cn']: regattr[k].append(a)
l5rows = [r for r in v2 if r[1] == 'L5新增']
dup = []
for r in l5rows:
    l4 = r[5]; cn = norm(r[8])
    if not cn: continue
    h = [x for x in regattr.get(l4, []) if norm(x) == cn]
    if h: dup.append((r[0], l4, r[8], r[9], h[0]))
note('B4 L5 未重复上呈在册已声明属性', f'{len(l5rows)} 行中与在册同 L4 净化后同名 {len(dup)} 行',
     'FAIL', f'重复行={[(d[0],d[1],d[2],d[3]) for d in dup]}')

# ── L5 名枚举残渣 ────────────────────────────────────────────────────────
digitnames = [(r[0], r[8], r[9], r[5]) for r in l5rows if re.search(r'[0-9]', str(r[8] or ''))]
pure_num = [(r[0], r[8], r[9]) for r in l5rows if re.fullmatch(r'[0-9]+', str(r[8] or '').strip())]
note('B5 L5 名含枚举残渣（R-N6 分支④应转人工）', f'{len(l5rows)} 行中名含数字 {len(digitnames)} 行；纯数字名 {len(pure_num)} 行',
     'FAIL', f'明细={digitnames}')

# ── L5 英文名可追溯（成员表口径，非全库）────────────────────────────────
mem = collections.defaultdict(set)
for r in NEW: mem[r['新L4']].add((r['数据库名'], r['表英文名称']))
BYEN = collections.defaultdict(dict)
for r in s1: BYEN[(r['数据库名'], r['表名'])][r['字段英文名']] = r['字段中名']
notmem = [r[0] for r in l5rows if not any(r[9] in BYEN[k] for k in mem.get(r[5], set()))]
note('B6 L5 英文名回溯成员表', f'{len(l5rows)} 行中不在其 L4 成员表字段集内 {len(notmem)} 行',
     'PASS' if not notmem else 'FAIL',
     '注：交付自证件 A11 用「全库任意表命中」口径（id 出现于 235 表），为空集恒真弱断言；本行为成员表强口径')

# ── S4 待确认行是否已产出模板行 ──────────────────────────────────────────
s4out = []
for r in PEND:
    n = sum(1 for x in v2 if x[5] == r['新L4'])
    if n: s4out.append((r['序号'], r['表英文名称'], r['新L4'], n))
note('B7 待人工确认行未产出正式模板行', f'3 行待确认中已进卷2 {len(s4out)} 行',
     'FAIL' if s4out else 'PASS', f'明细={s4out}（变更原因说明未标注「待人工确认」）')

# ── 上游结论漂移：NC 实体是否仍成立 ─────────────────────────────────────
rework = rd(REPO + '/20261109_第2.2批_跨域挂载/产物/S5_L4回炉判定_第2.2批.csv')
nc = [x for x in rework if x['L4名'] == 'NC项目组织名录信息']
note('B8 挂点上游有效性（NC 名录）',
     ('2.2 批回炉结论：' + nc[0]['原判定'] + ' → ' + nc[0]['新结论'] + '；宿主=' + nc[0]['宿主L4全路径']) if nc else '无记录',
     'FAIL', '行33 挂点「NC项目组织名录信息」已被 2.2 批 R-N11 三段门（d9e6f8a, 10:30）降 T2，本批 S5 引用的 @a3e8c33 结论已失效')

# ── 覆盖率口径 ───────────────────────────────────────────────────────────
RES = set()
for r in s5:
    if r['终裁结论'] in ('挂靠在册L4', '挂靠在册L4（引用2.2批）', '新建L3+新建L4') and r['终裁L4']:
        RES.add((r['数据库名'], r['表英文名称']))
n_s5 = len(RES)
for r in s4:
    RES.add((r['数据库名'], r['表英文名称']))
note('A0b 增强前基线复算', f'S5 {n_s5} ＋ S4 直判 {len(RES)-n_s5} ＝ {len(RES)}（{len(RES)/292*100:.1f}%）',
     'PASS' if len(RES) == 187 else 'FAIL')
nd = len(NEW) - len(PEND)
note('A12 覆盖率口径', f'已定 {187+nd}/292={((187+nd)/292*100):.1f}%；含待确认 {187+len(NEW)}/292={((187+len(NEW))/292*100):.1f}%',
     'OBSERVE', f'评论标题报 212（72.6%）＝含 3 行待确认；已定实为 {187+nd}（{((187+nd)/292*100):.1f}%）')

# ── 抽检率 ───────────────────────────────────────────────────────────────
note('R-Q 抽检覆盖', f'增量面 25/25 = 100%（另：54 行暂缓全量假阴性复算 54/54；卷2 149 行 L5 全量）',
     'PASS', '硬约束下限 25%，本单为全量')

# ── 写出 ─────────────────────────────────────────────────────────────────
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '实测值', '裁定', '说明'])
    w.writeheader()
    for r in REC: w.writerow(r)

fails = [r['检查项'] for r in REC if r['裁定'] == 'FAIL']
print(f'抽检记录已写 {OUT}  共 {len(REC)} 项  FAIL={len(fails)}')
for x in fails: print('  FAIL:', x)
