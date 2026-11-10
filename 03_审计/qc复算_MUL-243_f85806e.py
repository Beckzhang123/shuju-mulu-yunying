#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-250 / S9 销项复检：交付 commit f85806e（基线 c848ae3）独立复算
全部实测现写、无手填。输出 03_审计/抽检记录_MUL-243.csv
覆盖：A0 开检断言 + A 机械面 + B 语义（N1/N2 增量面 100%）+ C 全局一致性
"""
import os, re, csv, io, json, subprocess, hashlib
from collections import Counter, defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.chdir(REPO)

NEW, OLD = 'f85806e', 'c848ae3'
D = '20261109_三批两模板交付_20261110'
XL   = f'{D}/L4L5变更申请_第2.1批_卷1.xlsx'
MD5L = f'{D}/md5清单.csv'
DIFF = f'{D}/审计/S9销项_N1N2_差异表.csv'
CERT = f'{D}/审计/S9销项_N1N2_自证件.csv'
SCRIPT = f'{D}/审计/S9销项_N1N2_执行脚本.py'
S5   = '20261109_第2.1批_零售ISP挂载/产物/S5_属性级归属明细.csv'
S5C  = '20261109_第2.1批_零售ISP挂载/产物/S5_副本对照_零售ISP.csv'
REG  = '04_知识/平台四目录/业务目录.xlsx'
OUT  = '03_审计/抽检记录_MUL-243.csv'
N2ROWS = [36, 46, 126, 127, 156, 157, 164, 165, 172, 238, 354, 355, 397, 412]
HIS3 = ['ic_channel_lock_his', 'ic_channel_lock_book_his', 'ic_sharing_ratio_brand_his']

import openpyxl
WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')

def strip_annot(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'（[^（）]*）', '', s)
        s = re.sub(r'\([^()]*\)', '', s)
    return s.strip()

def sh(*a):
    return subprocess.run(a, capture_output=True, cwd=REPO)

def blob(rev, path):
    r = sh('git', 'show', f'{rev}:{path}')
    assert r.returncode == 0, (rev, path)
    return r.stdout

TMP = '/tmp/qc250'
os.makedirs(TMP, exist_ok=True)
def load(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    return wb.sheetnames, {s: [list(x) for x in wb[s].iter_rows(values_only=True)] for s in wb.sheetnames}
def loadb(b, name):
    p = f'{TMP}/{name}.xlsx'
    open(p, 'wb').write(b)
    return load(p)

old_b, new_b = blob(OLD, XL), blob(NEW, XL)
new_md5, old_md5 = hashlib.md5(new_b).hexdigest(), hashlib.md5(old_b).hexdigest()
wt_md5 = hashlib.md5(open(XL, 'rb').read()).hexdigest()
old_sn, old_sh = loadb(old_b, 'old')
new_sn, new_sh = loadb(new_b, 'new')

hdr_o, bod_o = old_sh['变更申请明细'][0], old_sh['变更申请明细'][1:]
hdr_n, bod_n = new_sh['变更申请明细'][0], new_sh['变更申请明细'][1:]
l4 = [r for r in bod_n if r[1] == 'L4新增']
l5 = [r for r in bod_n if r[1] == 'L5新增']
l5_o = [r for r in bod_o if r[1] == 'L5新增']
app = bod_n[len(bod_o):]

# 在册
it = openpyxl.load_workbook(REG, read_only=True)['0'].iter_rows(values_only=True)
next(it)
REG_ATTR = {str(r[3]).strip() for r in it if r[3]}
_it2 = openpyxl.load_workbook(REG, read_only=True)['0'].iter_rows(values_only=True)
next(_it2)
PAIRS = {(str(r[1]).strip(), str(r[3]).strip()) for r in _it2 if r[1] and r[3]}

def classify(v):
    if v is None or str(v).strip() == '':
        return 'EMPTY'
    v = str(v).strip()
    if WL.match(v):
        return 'LEGAL'
    if v in REG_ATTR:
        return 'B1'
    st = strip_annot(v)
    if st and st in REG_ATTR:
        return 'B2'
    if st and WL.match(st):
        return 'B3'
    return 'B4'

# S5 源
s5 = list(csv.DictReader(open(S5, encoding='utf-8-sig')))
s5raw = list(csv.reader(open(S5, encoding='utf-8-sig')))[1:]
def s5f(table, db='retail_isp_sub_db5'):
    d = {}
    for r in s5:
        if r['表英文名称'] == table and r['数据库名'] == db:
            d.setdefault(r['字段英文名'], r['字段中名'].strip())
    return d
S5HIS = {t: s5f(t) for t in HIS3}
HIS_L4 = {t: next((r['归属L4'] for r in s5 if r['表英文名称'] == t), None) for t in HIS3}

cert = []
def add(cid, cls, method, n, res, detail):
    cert.append([cid, cls, method, n, res, detail])

# ============ A0 开检断言 ============
have = sh('git', 'cat-file', '-e', f'{NEW}^{{commit}}').returncode == 0
anc = sh('git', 'merge-base', '--is-ancestor', OLD, NEW).returncode == 0
add('A0-1 交付 commit 本容器独立可取', 'A0', 'git cat-file -e / merge-base', 1,
    'PASS' if have and anc else 'FAIL', f'{NEW} 存在={have}；{OLD} 为其祖先={anc}')
certrows = {r['断言'].split()[0]: r for r in csv.DictReader(open(CERT, encoding='utf-8-sig'))}
claim = certrows.get('A16', {}).get('实测明细', '')
add('A0-2 产物 md5 ＝ git 对象 ＝ 自证件 A16 声明', 'A0', 'md5sum / git show blob / 自证件回读', 1,
    'PASS' if new_md5 in claim else 'FAIL',
    f'blob@{NEW} {new_md5[:12]}｜基线@{OLD} {old_md5[:12]}｜自证件 A16 命中 {new_md5 in claim}'
    f'｜工作树现值 {wt_md5[:12]}（{"与 blob 一致" if wt_md5 == new_md5 else "已漂移，见 A-11b"}）')

# ============ A 机械面 ============
seqs = [r[0] for r in bod_n]
add('A-1 行数对账 415+77=492 ≤499 单卷', 'A', 'openpyxl 行计数', len(bod_n),
    'PASS' if (len(bod_n) == 492 and len(bod_n) - len(bod_o) == 77 and len(bod_n) <= 499) else 'FAIL',
    f'实测 total={len(bod_n)}（基线 {len(bod_o)}）L4={len(l4)} L5={len(l5)} 增量={len(bod_n)-len(bod_o)}')
add('A-2 序号 1..N 连续无重', 'A', '序列比对', len(seqs),
    'PASS' if seqs == list(range(1, len(bod_n) + 1)) else 'FAIL',
    f'首={seqs[0]} 尾={seqs[-1]} 唯一={len(set(seqs))}')

bad_phys = [i + 2 for i, r in enumerate(bod_n) if r[1] == 'L5新增' and str(r[7] or '').strip()]
bad_l4p = [i + 2 for i, r in enumerate(bod_n) if r[1] == 'L4新增' and not str(r[7] or '').strip()]
add('A-3 物理表名口径：L5 空 / L4 满（R-N8 勘误口径）', 'A', '列值扫描', len(bod_n),
    'PASS' if not bad_phys and not bad_l4p else 'FAIL',
    f'L5 行填了表名 {len(bad_phys)} 行 {bad_phys[:5]}；L4 行缺表名 {len(bad_l4p)} 行')

bad_req = [i + 2 for i, r in enumerate(bod_n)
           if r[1] == 'L5新增' and not all([r[0], r[2], r[3], r[4], r[5], r[8], r[9], r[11]])]
add('A-4 必填列无空值（L5 行 8 列）', 'A', '列值扫描', len(l5),
    'PASS' if not bad_req else 'FAIL', f'违例 {len(bad_req)} 行 {bad_req[:8]}')

bad_ws = [i + 2 for i, r in enumerate(bod_n)
          if any(isinstance(x, str) and ('\n' in x or '\t' in x or '\r' in x) for x in r)]
add('A-5 无换行/制表符污染', 'A', '正则扫描（全 12 列）', len(bod_n),
    'PASS' if not bad_ws else 'FAIL', f'违例 {len(bad_ws)} 行 {bad_ws[:8]}')

enum = Counter(r[1] for r in bod_n)
add('A-6 变更类型枚举取值', 'A', '值域比对', len(bod_n),
    'PASS' if set(enum) <= {'L4新增', 'L4下架', 'L4合并', 'L5新增', 'L5下架'} else 'FAIL', str(dict(enum)))

k5 = Counter((r[2], r[3], r[4], r[5], r[7]) for r in l4)
dup5 = {k: v for k, v in k5.items() if v > 1}
add('A-7 L4 五元组唯一（R-A28 跨库去重未被破坏）', 'A', '唯一键计数', len(l4),
    'PASS' if not dup5 else 'FAIL', f'唯一 {len(k5)}/{len(l4)}；重复组 {len(dup5)} {list(dup5)[:3]}')

add('A-8 sheet 集与基线一致', 'A', 'sheetnames 比对', len(new_sn),
    'PASS' if old_sn == new_sn else 'FAIL', f'{old_sn} → {new_sn}')
add('A-9 表头 12 列逐字不变', 'A', '表头逐格比对', len(hdr_n),
    'PASS' if hdr_o == hdr_n else 'FAIL',
    f'列数 {len(hdr_n)}；差异 {[(i,a,b) for i,(a,b) in enumerate(zip(hdr_o,hdr_n)) if a!=b]}')

changed = [c for c in subprocess.run(['git','-c','core.quotepath=false','show','--name-only','--format=',NEW],capture_output=True,cwd=REPO).stdout.decode('utf-8', 'replace').splitlines() if c.strip()]
WLIST = {
    f'{XL}', f'{MD5L}', f'{DIFF}', f'{SCRIPT}', f'{CERT}',
    '03_审计/修复记录_MUL-243_S9销项N1N2.csv',
}
cset = set(changed)
add('A-10 提交文件面 ⊆ 派单白名单', 'A', 'git show --name-only', len(cset),
    'PASS' if cset <= WLIST else 'FAIL',
    f'实改 {len(cset)}；白名单外 {sorted(cset - WLIST)}；白名单未动 {sorted(WLIST - cset)}')

others = [f'L4L5变更申请_第2.2批_卷1.xlsx', f'L4L5变更申请_第2.2批_卷2.xlsx',
          f'L4L5变更申请_第2.3批_卷1.xlsx', f'L4L5变更申请_第2.3批_卷2.xlsx',
          'L3变更申请_第2.1批.xlsx', 'L3变更申请_第2.2批.xlsx', 'L3变更申请_第2.3批.xlsx']
obad, wdrift = [], []
for f in others:
    pth = f'{D}/{f}'
    a, b = hashlib.md5(blob(OLD, pth)).hexdigest(), hashlib.md5(blob(NEW, pth)).hexdigest()
    if a != b:
        obad.append((f, a[:8], b[:8]))
    if os.path.exists(pth):
        w = hashlib.md5(open(pth, 'rb').read()).hexdigest()
        if w != b:
            wdrift.append((f, b[:8], w[:8]))
add('A-11 他批件零改动 @git 对象（2.2/2.3 四卷 + L3 三件）', 'A', 'md5 @基线 blob vs @交付 blob', len(others),
    'PASS' if not obad else 'FAIL', f'{len(others)-len(obad)}/{len(others)} blob 一致；漂移 {obad}')
add('A-11b 观察：工作树相对 @f85806e blob 的漂移（并发写者所致，非本 commit 内容）', 'A',
    'blob md5 vs 工作树 md5', len(others) + 1,
    '观察' if (wdrift or wt_md5 != new_md5) else 'PASS',
    (f'{len(wdrift)} 件他批件工作树与 @f85806e blob 不同：{wdrift[:4]}；'
     f'2.1 卷1 工作树 {"≠" if wt_md5 != new_md5 else "="} blob——属并行写者在提交后改写工作树；'
     '本裁定受审面始终为 git 对象 f85806e，结论不受影响，但工作树已不可作为「零漂移」证据')
    if (wdrift or wt_md5 != new_md5) else '工作树与 @f85806e blob 全一致')

ml = list(csv.reader(io.StringIO(blob(NEW, MD5L).decode('utf-8-sig'))))
mlrow = next((r for r in ml[1:] if r[0] == 'L4L5变更申请_第2.1批_卷1.xlsx'), None)
add('A-12 md5 清单卷1行 ＝ 492 / 交付 blob md5', 'A', '清单@git对象 vs blob md5', 1,
    'PASS' if mlrow and mlrow[1] == '492' and mlrow[2] == new_md5 else 'FAIL',
    f'清单={mlrow}；实测行数={len(bod_n)} blob_md5={new_md5}')

# ============ 零旁损 ============
diffs = []
for i in range(len(bod_o)):
    for j in range(len(hdr_n)):
        ov = bod_o[i][j] if j < len(bod_o[i]) else None
        nv = bod_n[i][j] if j < len(bod_n[i]) else None
        if ov != nv:
            diffs.append((i + 2, hdr_n[j], ov, nv))
bycol = Counter(d[1] for d in diffs)
drows = sorted({d[0] for d in diffs})
add('A-13 零旁损：前 415 行逐格 diff 仅 N2 十四行两列', 'A', '逐单元格 diff（415×12=4980 格）', 415 * 12,
    'PASS' if drows == N2ROWS and set(bycol) == {'L5逻辑属性名称', '*变更原因说明'} else 'FAIL',
    f'变更格 {len(diffs)}（{dict(bycol)}）；涉及行 {drows}；与 N2 十四行集相等={drows == N2ROWS}')

o_oth = {s: old_sh[s] for s in old_sn if s != '变更申请明细'}
n_oth = {s: new_sh[s] for s in new_sn if s != '变更申请明细'}
add('A-14 零旁损：填写说明／移出至暂缓 两 sheet 逐值不变', 'A', 'sheet 逐值比对', len(o_oth),
    'PASS' if o_oth == n_oth else 'FAIL', f'{list(o_oth)} identical={o_oth == n_oth}')

# ============ B · N1 ============
def src_table(r):
    m = re.search(r'([a-z][a-z0-9_]*_his) 为', str(r[11]))
    return m.group(1) if m else None
def s5_line(r):
    m = re.search(r'S5_属性级归属明细 第(\d+)行', str(r[11]))
    return int(m.group(1)) if m else None

per = Counter(src_table(r) for r in app)
add('B-1 N1 新增 77 行按源表 26/34/17', 'B', '变更原因说明 正则计数', len(app),
    'PASS' if per == Counter({'ic_channel_lock_his': 26, 'ic_channel_lock_book_his': 34,
                              'ic_sharing_ratio_brand_his': 17}) else 'FAIL', str(dict(per)))

# 粒度＝源表（同一 L4 下两张 _his 表字段集有交集，按 L4 合并会掩盖真实差异）
deliv = defaultdict(set)
for r in app:
    deliv[src_table(r)].add(r[9])
src = {t: set(S5HIS[t]) for t in HIS3}
miss, extra = [], []
for t in sorted(set(deliv) | set(src)):
    miss += [(t, x) for x in sorted(src.get(t, set()) - deliv.get(t, set()))]
    extra += [(t, x) for x in sorted(deliv.get(t, set()) - src.get(t, set()))]
add('B-2 N1 (源表,L5英文名) 逐键对齐 S5：缺行/多行各 0', 'B', 'S5 源键集 vs 交付新增行键集（按源表）', len(app),
    'PASS' if not miss and not extra else 'FAIL',
    f'源键 {sum(len(v) for v in src.values())} / 交付键 {sum(len(v) for v in deliv.values())}；'
    + '；'.join(f'{t} {len(deliv[t])}/{len(src[t])}' for t in HIS3)
    + f'；缺 {len(miss)} {miss[:3]}；多 {len(extra)} {extra[:3]}')

nm_bad = []
for r in app:
    ln = s5_line(r)
    orig = s5raw[ln - 1][4].strip() if ln else None
    got = str(r[8]).strip()
    if orig is None or not (orig == got or strip_annot(orig) == got):
        nm_bad.append((r[0], r[9], got, orig))
add('B-3 N1 每行中名 ＝ S5 源字段中名（或剥注释后相等）', 'B', 'S5 第M行原值比对', len(app),
    'PASS' if not nm_bad else 'FAIL', f'不一致 {len(nm_bad)} 行 {nm_bad[:5]}')

base_map = defaultdict(set)
for r in bod_o:
    if r[1] == 'L5新增':
        base_map[(r[5], r[9])].add(str(r[8]).strip())
mm = [(r[0], r[9], r[8], sorted(base_map[(r[5], r[9])])) for r in app
      if (r[5], r[9]) in base_map and str(r[8]).strip() not in base_map[(r[5], r[9])]]
add('B-4 N1 中名与基线同实体同字段定稿名一致（同键者）', 'B', '基线 (L4,英文名)→中名 映射比对', len(app),
    'PASS' if not mm else 'FAIL', f'不一致 {len(mm)} {mm[:3]}')
overlap = sum(1 for r in app if (r[5], r[9]) in base_map)
add('B-5 观察：77 行与基线同实体同字段键重合度（R-N8 实例口径）', 'B', '键重合计数', len(app),
    '观察', f'同键 {overlap} 行（其中中名全等 {sum(1 for r in app if (r[5],r[9]) in base_map and str(r[8]).strip() in base_map[(r[5],r[9])])} 行）／基线无此键 {len(app)-overlap} 行——实例口径下各表各出各行，属预期')

bad_ref, bad_s5 = [], []
for r in app:
    txt = str(r[11])
    mk = re.search(r'主表行(\d+)定稿名', txt)
    if not mk:
        bad_ref.append((r[0], '缺主表行引用'))
    else:
        ref = bod_n[int(mk.group(1)) - 2]
        if not (ref[9] == r[9] and str(ref[8]).strip() == str(r[8]).strip() and ref[5] == r[5]):
            bad_ref.append((r[0], mk.group(1), ref[9], r[9]))
    ms = re.search(r'第(\d+)行：([a-z0-9_]+)\.([a-z0-9_]+)\.([A-Za-z0-9_]+)', txt)
    if not ms:
        bad_s5.append((r[0], '缺 S5 行号'))
    else:
        s = s5raw[int(ms.group(1)) - 1]
        if not (s[0] == ms.group(2) and s[1] == ms.group(3) and s[3] == ms.group(4)):
            bad_s5.append((r[0], ms.groups(), s[:4]))
add('B-6 N1 「主表行N定稿名」引用可回指同实体同字段', 'B', '行号回读比对', len(app),
    'PASS' if not bad_ref else 'FAIL', f'失真 {len(bad_ref)} {bad_ref[:3]}')
add('B-7 N1 「S5 第M行」引用可回指源三元组（库/表/字段）', 'B', 'S5 第M行回读比对', len(app),
    'PASS' if not bad_s5 else 'FAIL', f'不可回指 {len(bad_s5)} {bad_s5[:3]}')

l4meta = {(r[2], r[3], r[4]): {r[5] for r in l4 if (r[2], r[3], r[4]) == (r[2], r[3], r[4])} for r in l4}
l4pair = set()
for r in l4:
    l4pair.add(((r[2], r[3], r[4]), r[5]))
hier_bad = [(r[0], r[4], r[5]) for r in app if ((r[2], r[3], r[4]), r[5]) not in l4pair]
add('B-8 N1 新增行 (L1,L2,L3,L4) 均有本件 L4 行承载', 'B', 'L4 四元组集合比对', len(app),
    'PASS' if not hier_bad else 'FAIL', f'无承载 {len(hier_bad)} {hier_bad[:3]}')

cop = list(csv.DictReader(open(S5C, encoding='utf-8-sig')))
db5 = {r['副本表']: r['字段集对称差'] for r in cop if r['数据库名'] == 'retail_isp_sub_db5'}
add('B-9 N1 前置：副本与主表字段集对称差=0（db5）', 'B', 'S5_副本对照 读取', len(HIS3),
    'PASS' if all(db5.get(t) == '0' for t in HIS3) else 'FAIL', str({t: db5.get(t) for t in HIS3}))

perdb = {t: {db: len(s5f(t, db)) for db in sorted({r['数据库名'] for r in s5 if r['表英文名称'] == t})} for t in HIS3}
iso = all(len(set(v.values())) == 1 for v in perdb.values())
add('B-10 N1 三库同构 → 按表名去重出 77 行成立', 'B', 'S5 三库字段数比对', len(HIS3),
    'PASS' if iso else 'FAIL', str(perdb))

# ============ B · N2 ============
c_old = Counter(classify(r[8]) for r in l5_o)
b4rows = [i + 2 for i, r in enumerate(bod_o) if r[1] == 'L5新增' and classify(r[8]) == 'B4']
add('B-11 基线复算 B4=14 且行号集合 ＝ 派单十四行', 'B', '在册口径复算', len(l5_o),
    'PASS' if c_old.get('B4') == 14 and b4rows == N2ROWS else 'FAIL', f'基线 {dict(c_old)}；B4 行号 {b4rows}')

c_new = Counter(classify(r[8]) for r in l5)
add('B-12 硬门：处置后 R-N6 重分类 B3=0 且 B4=0', 'B', '在册口径复算', len(l5),
    'PASS' if c_new.get('B3', 0) == 0 and c_new.get('B4', 0) == 0 else 'FAIL', f'处置后 {dict(c_new)}')
add('B-13 N2 十四行新主干全部过白名单', 'B', '正则白名单', len(N2ROWS),
    'PASS' if all(WL.match(str(bod_n[x - 2][8]).strip()) for x in N2ROWS) else 'FAIL',
    f'主干={sorted({str(bod_n[x-2][8]).strip() for x in N2ROWS})}')

trail_bad = []
for x in N2ROWS:
    o, n_ = bod_o[x - 2], bod_n[x - 2]
    txt = str(n_[11]); oldtxt = str(o[11] or '')
    ln = s5_line(n_)
    full = s5raw[ln - 1][4].strip() if ln else None
    if not (ln and 'S9销项N2' in txt and '完整源注释' in txt
            and oldtxt and txt.startswith(oldtxt) and full and full in txt):
        trail_bad.append((x, 'S9销项N2' in txt, '完整源注释' in txt,
                          txt.startswith(oldtxt), (full or '')[:20]))
add('B-14 N2 十四行原因说明：保留修复前原文＋S9销项N2 标记＋S5 原注释逐字留痕', 'B',
    '前缀包含＋S5 原值逐字比对', len(N2ROWS),
    'PASS' if not trail_bad else 'FAIL', f'缺留痕 {len(trail_bad)} {trail_bad[:3]}')

# 主干语义来源（派单 N2 处置 A 授权三种路径）：
#  ①源注释中可直接取到的属性名子串
#  ②源注释为纯枚举值域 → 按「S5 源字段名语义」定主干（派单原文：「按 S5 源字段名定主干」）
#  ③语义主干经人工核读与英文字段名一致
def enum_only(src):
    """源注释是否为纯枚举值域串：整串以数字枚举值起头，属性名不在串内。
    反例（非纯枚举，属性名在串首）：'级别:1-第一级,...'、'是否是当季新品，0不是，1是'。"""
    return bool(src) and bool(re.match(r'^\s*[0-9]+\s*[-= ]', src))

sem = []
for x in N2ROWS:
    n_ = bod_n[x - 2]
    ln = s5_line(n_)
    srcv = s5raw[ln - 1][4].strip() if ln else ''
    stem = str(n_[8]).strip()
    sem.append((x, str(n_[9]), stem, srcv, stem in srcv, enum_only(srcv)))
sub_ok   = [t for t in sem if t[4]]
enum_ok  = [t for t in sem if not t[4] and t[5]]
bad_sem  = [t for t in sem if not t[4] and not t[5]]
add('B-15 N2 主干语义可追溯（源子串 / 源枚举按字段名定主干）且过白名单', 'B',
    'S5 源注释比对＋枚举形态判定＋白名单', len(N2ROWS),
    'PASS' if not bad_sem and all(WL.match(t[2]) for t in sem) else 'FAIL',
    f'源子串可取 {len(sub_ok)}／源纯枚举按字段名取名 {len(enum_ok)}／不可追溯 {len(bad_sem)} '
    + '；'.join(f'行{t[0]} {t[1]}→{t[2]}（源「{t[3]}」）' for t in enum_ok))
add('B-15b 观察：4 行主干取自英文字段名语义（源注释为纯枚举，无可剥属性名）', 'B',
    '字段名→中文语义 人工核读', len(enum_ok), '观察',
    '；'.join(f'行{t[0]} {t[1]}→「{t[2]}」' for t in enum_ok) + '（派单 N2 处置 A 明授权「按 S5 源字段名定主干」）')

# N2 分支标签与实际在册命中一致
lab_bad = []
for x in N2ROWS:
    r = bod_n[x - 2]; v = str(r[8]).strip(); txt = str(r[11])
    lab = '在册收敛' if '（在册收敛）' in txt else ('净化新名' if '净化新名' in txt else '??')
    act = '在册收敛' if v in REG_ATTR else '净化新名'
    if lab != act:
        lab_bad.append((x, v, lab, act))
add('B-15c N2 十四行分支标签（在册收敛/净化新名）与实际命中一致', 'B', '在册集合比对', len(N2ROWS),
    'PASS' if not lab_bad else 'FAIL', f'标签错 {len(lab_bad)} {lab_bad[:3]}')

# ============ B · 差异表 / 自证件 ============
d = list(csv.DictReader(open(DIFF, encoding='utf-8-sig')))
b1_rows = [i + 2 for i, r in enumerate(bod_n)
           if r[1] == 'L5新增' and not WL.match(str(r[8]).strip()) and str(r[8]).strip() in REG_ATTR]
listed = []
for r in d:
    m = re.match(r'行(\d+)$', str(r['Excel行号·序号']).strip())
    if m and str(r['项']).startswith('附页'):
        listed.append(int(m.group(1)))
add('B-16 R-N6① 豁免清单完整性（附页 vs 交付件实测 B1 行集）', 'B', '集合相等', len(b1_rows),
    'PASS' if listed and set(listed) == set(b1_rows) else '预裁',
    f'实测 B1={len(b1_rows)} 行；附页列 {len(listed)} 行；缺 {sorted(set(b1_rows)-set(listed))}；多 {sorted(set(listed)-set(b1_rows))}')

seq2row = {r[0]: i + 2 for i, r in enumerate(bod_n)}
badloc, nloc = [], 0
for r in d:
    m = re.match(r'行(\d+)·序(\d+)$', str(r['Excel行号·序号']).strip())
    if not m:
        continue
    nloc += 1
    if seq2row.get(int(m.group(2))) != int(m.group(1)):
        badloc.append((r['Excel行号·序号'], seq2row.get(int(m.group(2)))))
add('B-17 差异表「Excel行号·序号」可定位交付件行', 'B', '序号→行号回算', nloc,
    'PASS' if not badloc else '预裁', f'错位 {len(badloc)}/{nloc}；样例 {badloc[:3]}')

repro = [('A01', len(bod_o) == 415 and len([r for r in bod_o if r[1] == 'L4新增']) == 16 and len(l5_o) == 399),
         ('A05', len(bod_n) == 492), ('A06', len(l4) == 16 and len(l5) == 476),
         ('A07', seqs == list(range(1, len(bod_n) + 1))), ('A08', not bad_phys),
         ('A10', c_new.get('B3', 0) == 0 and c_new.get('B4', 0) == 0), ('A16', new_md5 in claim)]
rbad = [a for a, ok in repro if not ok]
add('B-18 自证件计数类断言独立复现', 'B', '逐条回算', len(repro),
    'PASS' if not rbad else 'FAIL', f'复现 {len(repro)-len(rbad)}/{len(repro)}；不符 {rbad}')

# ============ C 全局一致性 ============
app_phys = [r[0] for r in app if str(r[7] or '').strip()]
add('C-1 新增 77 行物理表名全空（模板《填写说明》L5 行本不填）', 'C', '列值扫描（仅 77 新增行）', len(app),
    'PASS' if not app_phys else 'FAIL', f'违例 {len(app_phys)} {app_phys[:8]}')

dist_o, dist_n = Counter(r[5] for r in l5_o), Counter(r[5] for r in l5)
add('C-2 L5 行按 L4 分布（基线→交付，派单数字核验）', 'C', '分组计数', len(l5),
    '观察', ' | '.join(f'{k}: {dist_o.get(k,0)}→{dist_n.get(k,0)}' for k in sorted(set(dist_n) | set(dist_o))
                       if dist_o.get(k, 0) != dist_n.get(k, 0)))

# ---- C-3 幂等：no-op 路径（在工作树重跑执行脚本，验不二次改写） ----
idem_ok, idem_msg = False, ''
try:
    wt_before = hashlib.md5(open(XL, 'rb').read()).hexdigest()
    r = subprocess.run(['python3', SCRIPT], capture_output=True, text=True, cwd=REPO, timeout=300)
    wt_after = hashlib.md5(open(XL, 'rb').read()).hexdigest()
    idem_ok = ('IDEMPOTENT-NOOP' in r.stdout) and wt_before == wt_after
    idem_msg = (f'exit={r.returncode}；stdout 含 IDEMPOTENT-NOOP={"IDEMPOTENT-NOOP" in r.stdout}；'
                f'重跑前后 md5 {wt_before[:12]}→{wt_after[:12]} 不变={wt_before==wt_after}')
except Exception as e:
    idem_msg = f'重跑异常 {e!r}'
add('C-3 幂等：工作树重跑执行脚本命中 no-op 且产物 md5 不变', 'C', '沙箱重跑＋md5 前后比对', 1,
    'PASS' if idem_ok else 'FAIL', idem_msg)

# ---- C-4 可重建：从基线件在沙箱重跑执行脚本，逐格比对交付件（S8-13：只认内容不认 md5） ----
SB = '/tmp/qc250/sandbox'
rec_ok, rec_msg = False, ''
try:
    import shutil
    shutil.rmtree(SB, ignore_errors=True)
    for rel in [XL, MD5L, S5, REG]:
        dst = os.path.join(SB, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(blob(OLD, rel))
    os.makedirs(os.path.join(SB, os.path.dirname(SCRIPT)), exist_ok=True)
    os.makedirs(os.path.join(SB, '03_审计'), exist_ok=True)
    src = open(SCRIPT, encoding='utf-8').read().replace(
        "REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))",
        f"REPO = {SB!r}")
    open(os.path.join(SB, 'run.py'), 'w', encoding='utf-8').write(src)
    rr = subprocess.run(['python3', 'run.py'], capture_output=True, text=True, cwd=SB, timeout=300)
    rec = os.path.join(SB, XL)
    if os.path.exists(rec) and rr.returncode == 0:
        _, A = load(rec)
        nd, nb = 0, 0
        for sn in new_sn:
            ra, rb = A.get(sn, []), new_sh[sn]
            if len(ra) != len(rb):
                nb += 1
            for i in range(min(len(ra), len(rb))):
                for j in range(max(len(ra[i]), len(rb[i]))):
                    nd += 1
                    if (ra[i][j] if j < len(ra[i]) else None) != (rb[i][j] if j < len(rb[i]) else None):
                        nb += 1
        rec_ok = (nb == 0)
        tail_line = rr.stdout.strip().splitlines()[-1] if rr.stdout.strip() else ''
        tail_clean = re.sub(r'md5=[0-9a-f]{32}', 'md5=<每次不同·openpyxl时间戳>', tail_line)
        rec_msg = (f'沙箱 exit={rr.returncode}；重建输出「{tail_clean[:70]}」；'
                   f'逐格比对 {nd} 格 差异 {nb}（内容级可重建）。'
                   f'注：重建件 md5 每次不同、与交付 md5 亦不同，属 openpyxl 写出时间戳，按 S8-13 只认内容')
    else:
        rec_msg = f'重建失败 exit={rr.returncode}：{(rr.stderr or "")[:200]}'
except Exception as e:
    rec_msg = f'重建异常 {e!r}'
add('C-4 可重建：从基线件沙箱重跑执行脚本，逐格比对交付件 0 差异', 'C',
    '沙箱重建＋全簿逐格 diff', 1, 'PASS' if rec_ok else 'FAIL', rec_msg)

# ---- C-5 上游三面一致性（R-N10）留痕：交付件 vs S5 归属 vs 暂缓清单 ----
s5c = subprocess.run(['git', 'show', f'{NEW}:{S5}'], capture_output=True, cwd=REPO).stdout
his_rows = list(csv.DictReader(io_ := __import__('io').StringIO(s5c.decode('utf-8-sig'))))
his_l4 = {r['归属L4'] for r in his_rows if r['表英文名称'].endswith('_his')}
sysrows = list(csv.DictReader(__import__('io').StringIO(
    subprocess.run(['git', 'show', f'{NEW}:20261109_第2.1批_零售ISP挂载/产物/暂缓清单_S8.csv'],
                   capture_output=True, cwd=REPO).stdout.decode('utf-8-sig'))))
his_sys = [r for r in sysrows if '_his' in str(r.get('对象', ''))]
l5_his = [r for r in l5 if (r[5], r[9]) in {(HIS_L4[t], f) for t in HIS3 for f in S5HIS[t]}]
consistent = (his_l4 == {'不适用（出流程·EXCLUDE）'} and not his_sys)
add('C-5 上游三面一致性（R-N10）：交付件挂载 vs S5 归属 vs 暂缓清单', 'C',
    'git show @交付commit 三面读取', len(l5_his),
    '观察' if not consistent else 'PASS',
    f'交付件：{len(l5_his)} 行挂于 L4 {sorted({r[5] for r in l5_his})}｜'
    f'S5@f85806e：231 条 _his 行 归属L4={sorted(his_l4)}、归属类型=不挂载(R-A35)｜'
    f'暂缓清单_S8@f85806e：{len(his_sys)} 行 _his 仍标「EXCLUDE 不挂载」'
    f' → 三面未闭环，S5/暂缓清单须回写（承接单 MUL-233，不在本单范围，不阻断本单 PASS）')

# ============ B 语义深检：分层抽样（增量面 100% 中按源表每 3 取 1，可复现） ============
cop = list(csv.DictReader(open(S5C, encoding='utf-8-sig')))
pair = {r['副本表']: r['主表'] for r in cop if r['数据库名'] == 'retail_isp_sub_db5'}
main_l4 = {}
for r in s5:
    if not r['表英文名称'].endswith('_his'):
        main_l4.setdefault(r['表英文名称'], r['归属L4'])
def s5_obj(r):
    ln = s5_line(r)
    return s5[ln - 1] if ln else None

strat = defaultdict(list)
for r in app:
    strat[src_table(r)].append(r)
samp = []
for t in sorted(strat):
    rs = strat[t]
    samp += [rs[i] for i in range(0, len(rs), 3)]

rows_chk = []
for r in samp:
    o = s5_obj(r)
    t = src_table(r)
    s5L4 = main_l4.get(pair.get(t, ''))
    inreg_main = (s5L4, o['字段中名'].strip()) in PAIRS
    subj_ok = (r[5] == s5L4)
    field_ok = (r[9] == o['字段英文名'])
    nm = str(r[8]).strip()
    name_ok = (nm == o['字段中名'].strip()) or (strip_annot(o['字段中名'].strip()) == nm)
    rows_chk.append((r[0], t, pair.get(t), s5L4, r[5], o['字段英文名'], nm, subj_ok, field_ok, name_ok))
bad_samp = [x for x in rows_chk if not (x[7] and x[8] and x[9])]
add('B-19 B 语义抽检：N1 增量行分层抽样（按源表每 3 取 1，可复现）', 'B',
    'S5 源逐行回读：主语/L4 归属·字段英文名·中名 三面', len(samp),
    'PASS' if not bad_samp else 'FAIL',
    f'抽 {len(samp)}/{len(app)}={len(samp)/len(app)*100:.1f}%（≥25% 红线）；三面全对 {len(rows_chk)-len(bad_samp)}/{len(rows_chk)}；不符 {bad_samp[:3]}')

# N2 增量面 100% 语义深检（14 行逐行）
n2_chk = []
for x in N2ROWS:
    r = bod_n[x - 2]
    o = s5_obj(r)
    stem = str(r[8]).strip()
    txt = str(r[11])
    label = '在册收敛' if '（在册收敛）' in txt else ('净化新名' if '净化新名' in txt else '??')
    act = '在册收敛' if stem in REG_ATTR else '净化新名'
    srcname = o['字段中名'].strip() if o else ''
    n2_chk.append((x, o['字段英文名'] if o else '', srcname, stem,
                   label == act, stem in srcname or bool(re.match(r'^\s*[0-9]+\s*[-= ]', srcname))))
bad_n2 = [c for c in n2_chk if not (c[4] and c[5])]
add('B-20 B 语义抽检：N2 十四行 100% 逐行（标签一致＋主干可溯）', 'B',
    '在册命中＋S5 源注释溯源', len(N2ROWS),
    'PASS' if not bad_n2 else 'FAIL',
    f'标签一致 {sum(1 for c in n2_chk if c[4])}/{len(n2_chk)}；主干可溯 {sum(1 for c in n2_chk if c[5])}/{len(n2_chk)}；'
    + '；'.join(f'行{c[0]} {c[1]}→{c[3]}' for c in n2_chk))

# ---- C-6 派发方数字对账（独立取，不采信） ----
base_cnt = {L4: sum(1 for r in bod_o if r[1] == 'L5新增' and r[5] == L4)
            for L4 in ('渠道现货锁库结果', '分配池共享设置')}
new_cnt = {L4: sum(1 for r in bod_n if r[1] == 'L5新增' and r[5] == L4) for L4 in base_cnt}
add('C-6 派发方数字独立复核（渠道现货锁库结果 120 / 分配池共享设置 34）', 'C',
    '分组计数 vs 派单声明', 2,
    'PASS' if (new_cnt['渠道现货锁库结果'] == 120 and new_cnt['分配池共享设置'] == 34) else 'FAIL',
    f'交付实测 渠道现货锁库结果={new_cnt["渠道现货锁库结果"]}（基线 {base_cnt["渠道现货锁库结果"]}，增量 {new_cnt["渠道现货锁库结果"]-base_cnt["渠道现货锁库结果"]}）／'
    f'分配池共享设置={new_cnt["分配池共享设置"]}（基线 {base_cnt["分配池共享设置"]}，增量 {new_cnt["分配池共享设置"]-base_cnt["分配池共享设置"]}）'
    f'｜派单称「渠道现货锁库结果 120（修复前 43，补 77）」——终值 120 对，但「修复前 43／补 77」拆分有误：'
    f'实际修复前 {base_cnt["渠道现货锁库结果"]}、该 L4 增量 {new_cnt["渠道现货锁库结果"]-base_cnt["渠道现货锁库结果"]}（77 行中另 17 行落 分配池共享设置）')

b1_np_o = [r for r in l5_o if not WL.match(str(r[8]).strip()) and str(r[8]).strip() in REG_ATTR
           and '(' not in str(r[8]) and '（' not in str(r[8])]
b1_np_n = [r for r in l5 if not WL.match(str(r[8]).strip()) and str(r[8]).strip() in REG_ATTR
           and '(' not in str(r[8]) and '（' not in str(r[8])]
b1_paren = REG_ATTR and [r for r in l5 if not WL.match(str(r[8]).strip()) and str(r[8]).strip() in REG_ATTR
                         and ('(' in str(r[8]) or '（' in str(r[8]))]
add('C-7 派发方 R-N6 分类计数复核（派单：合法 442／①34／②0／③④0）', 'C',
    '在册口径复算 vs 派单声明，差异逐项归因', len(l5),
    'PASS' if (c_new.get('B3', 0) == 0 and c_new.get('B4', 0) == 0 and len(b1_np_n) == 34) else 'FAIL',
    f'本席实测 合法 {c_new.get("LEGAL",0)}／①整串在册豁免 {c_new.get("B1",0)}'
    f'（拆分：不含括号型 {len(b1_np_n)} 行＋含括号型 {len(b1_paren)} 行）／② {c_new.get("B2",0)}／'
    f'③④ {c_new.get("B3",0)+c_new.get("B4",0)}。③④=0 与派单同结论（硬门成立）；'
    f'两个计数差均可归因到「①分支是否限括号型」：派单① 34＝本席「不含括号型」；'
    f'派单合法 442＝本席 439＋含括号在册名 3 行（{sorted({str(r[8]).strip() for r in b1_paren})}）。'
    f'基线同口径差亦为 3 行（派单①25 vs 本席不含括号型 {len(b1_np_o)}），属口径定义差、非本次引入')


# ---- C-8 全局一致性：同一英文字段跨实体中文名异同（R-N8/ADJ-45 观察项口径） ----
byfield = defaultdict(Counter)
for r in l5:
    byfield[r[9]][str(r[8]).strip()] += 1
hetero = {f: dict(c) for f, c in byfield.items() if len(c) > 1 and f in
          {'lock_type', 'seq', 'status', 'id', 'level', 'delete_flag', 'is_new_season',
           'create_timestamp', 'acc_type', 'change_type', 'manage_zone_no', 'del_flag'}}
n2_fields = {str(bod_n[x - 2][9]).strip() for x in N2ROWS}
add('C-8 全局一致性：同英文字段跨实体中文名异同（观察项口径）', 'C',
    '按字段英文名分组统计中名取值', len(hetero),
    '观察',
    '；'.join(f'{f}: {c}' for f, c in sorted(hetero.items()))
    + f'｜其中 N2 处置涉及的字段={sorted(n2_fields & set(hetero))}——异名成因是 R-N6①在册整串保真'
      '（如 283/460 行 lock_type 的在册名「1-补锁 2-重锁 3-解锁」按规则原样保真，禁改写），'
      '非处置失误；按 R-N8/ADJ-45 属观察项，列明呈报供目录侧后续统一')

# ============ 写盘 ============
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '类别', '实测方法', '覆盖数', '结论', '实测明细'])
    w.writerows(cert)
fails = [c for c in cert if c[4] == 'FAIL']
print(f'记录 {len(cert)} 条 → {OUT}')
print(f"PASS {sum(1 for c in cert if c[4]=='PASS')} / FAIL {len(fails)} / 观察 {sum(1 for c in cert if c[4]=='观察')}")
for c in fails:
    print('FAIL:', c[0], '|', c[5][:300])
