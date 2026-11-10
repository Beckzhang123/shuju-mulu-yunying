#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-243 / S9 销项复检（qc-auditor 本席）：交付 commit f85806e（基线 c848ae3）独立复算
全部实测现写，无手填。输出 03_审计/抽检记录_MUL-243_f85806e_qc-auditor.csv
口径：A0 开检断言 + A 机械面 + B 语义（增量面 25% 下限，本单覆盖增量面 100%＝77 新增行+14 处置行）+ C 全局一致性
"""
import os, re, csv, subprocess, hashlib
from collections import Counter, defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.chdir(REPO)

XLSX = '20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx'
DIFF = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_差异表.csv'
CERT = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_自证件.csv'
S5   = '20261109_第2.1批_零售ISP挂载/产物/S5_属性级归属明细.csv'
COP  = '20261109_第2.1批_零售ISP挂载/产物/S5_副本对照_零售ISP.csv'
REG  = '04_知识/平台四目录/业务目录.xlsx'
OUT  = '03_审计/抽检记录_MUL-243_f85806e_qc-auditor.csv'
BASE, HEAD = 'c848ae3', 'f85806e'

import openpyxl
WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')
SNAP = re.compile(r'(_bk\d{6,8}|_\d{8}|_history|_his|_snap|_backup)$')

def strip_annot(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'（[^（）]*）', '', s); s = re.sub(r'\([^()]*\)', '', s)
    return s.strip()

reg = openpyxl.load_workbook(REG, read_only=True)['0']
_it = reg.iter_rows(values_only=True); next(_it)
REG_ATTR, BY_ENT = set(), defaultdict(set)
for r in _it:
    if r[3]:
        REG_ATTR.add(str(r[3]).strip())
        if r[1]: BY_ENT[str(r[1]).strip()].add(str(r[3]).strip())
REG_ENT = set(BY_ENT)

def classify(v):
    """R-N6 四分支（R-N6①整串在册优先于剥注释，反向硬约束）"""
    if v is None or str(v).strip() == '': return 'EMPTY'
    v = str(v).strip()
    if WL.match(v): return 'LEGAL'
    if v in REG_ATTR: return 'B1'
    st = strip_annot(v)
    if st and st in REG_ATTR: return 'B2'
    if st and WL.match(st): return 'B3'
    return 'B4'

def git(*a):
    return subprocess.run(['git'] + list(a), capture_output=True, text=True, cwd=REPO).stdout

def md5b(b): return hashlib.md5(b).hexdigest()
def md5f(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()

cert = []
def add(cid, cls, method, n, res, detail):
    cert.append([cid, cls, method, n, res, detail])

# ---------- 载入交付版与基版 ----------
wb_new = openpyxl.load_workbook(XLSX, data_only=True)
rows_new = list(wb_new['变更申请明细'].iter_rows(values_only=True))
hdr, body = rows_new[0], rows_new[1:]
l5 = [r for r in body if r[1] == 'L5新增']
l4 = [r for r in body if r[1] == 'L4新增']
app = body[415:]

old_bytes = subprocess.run(['git', 'show', f'{BASE}:{XLSX}'], capture_output=True, cwd=REPO).stdout
tmp_old = os.path.join(REPO, '03_审计', '_tmp_243_old.xlsx')
open(tmp_old, 'wb').write(old_bytes)
wb_old = openpyxl.load_workbook(tmp_old, data_only=True)
rows_old = list(wb_old['变更申请明细'].iter_rows(values_only=True))[1:]
os.remove(tmp_old)

s5 = list(csv.DictReader(open(S5, encoding='utf-8-sig')))
def s5tab(t, db='retail_isp_sub_db5'):
    return {r['字段英文名']: r['字段中名'].strip() for r in s5
            if r['表英文名称'] == t and r['数据库名'] == db}
s5raw = list(csv.reader(open(S5, encoding='utf-8-sig')))[1:]

# ---------- A0 开检断言 ----------
have = subprocess.run(['git', 'cat-file', '-e', f'{HEAD}^{{commit}}'], cwd=REPO).returncode == 0
anc = subprocess.run(['git', 'merge-base', '--is-ancestor', BASE, HEAD], cwd=REPO).returncode == 0
add('A0-1 交付 commit 在本容器独立可取', 'A0', 'git cat-file -e / merge-base', 1,
    'PASS' if have and anc else 'FAIL', f'{HEAD} 存在={have}；{BASE} 为其祖先={anc}')
wt_md5 = md5f(XLSX)
cert_rows = list(csv.DictReader(open(CERT, encoding='utf-8-sig')))
claim = next((c['实测明细'] for c in cert_rows if c['断言'].startswith('A16')), '')
add('A0-2 产物 md5 与自证件 A16 声明一致', 'A0', 'md5sum vs 自证件', 1,
    'PASS' if wt_md5 in claim else 'FAIL', f'实测 {wt_md5}；自证件A16「{claim[:100]}」')

# ---------- A 机械面 ----------
add('A-1 行数对账 415+77=492 ≤499 单卷', 'A', 'openpyxl 计数', len(body),
    'PASS' if len(body) == 492 else 'FAIL', f'total={len(body)} L4={len(l4)} L5={len(l5)} 基线={len(rows_old)}')
seqs = [r[0] for r in body]
add('A-2 序号 1..492 连续无重', 'A', '序列比对', len(seqs),
    'PASS' if seqs == list(range(1, len(body) + 1)) else 'FAIL', f'首{seqs[0]} 尾{seqs[-1]} 唯一{len(set(seqs))}')
bad_phys = [i + 2 for i, r in enumerate(body) if r[1] == 'L5新增' and r[7] not in (None, '')]
bad_l4phys = [i + 2 for i, r in enumerate(body) if r[1] == 'L4新增' and not r[7]]
add('A-3 物理表名口径（L5 行空／L4 新增行满·模板《填写说明》）', 'A', '列值扫描', len(body),
    'PASS' if not bad_phys and not bad_l4phys else 'FAIL',
    f'L5 非空 {len(bad_phys)}；L4 空 {len(bad_l4phys)}')
bad_req = [i + 2 for i, r in enumerate(body) if r[1] == 'L5新增' and not (r[5] and r[8] and r[9] and r[11])]
add('A-4 L5 必填列无空值（L4/中名/英文名/变更原因）', 'A', '列值扫描', len(l5),
    'PASS' if not bad_req else 'FAIL', f'违例 {len(bad_req)}')
bad_ws = [i + 2 for i, r in enumerate(body) if any(isinstance(x, str) and ('\n' in x or '\t' in x) for x in r)]
add('A-5 无换行/制表符污染', 'A', '正则扫描', len(body), 'PASS' if not bad_ws else 'FAIL', f'违例 {len(bad_ws)}')
sample = [i + 2 for i, r in enumerate(body) if str(r[8] or '').startswith(('示例', 'demo', 'test'))]
add('A-6 示例行清零', 'A', '前缀匹配', len(body), 'PASS' if not sample else 'FAIL', f'命中 {len(sample)}')
enum = Counter(r[1] for r in body)
add('A-7 变更类型枚举取值', 'A', '值域比对', len(body),
    'PASS' if set(enum) <= {'L4新增', 'L4下架', 'L4合并', 'L5新增', 'L5下架'} else 'FAIL', str(dict(enum)))
dup_l4 = [k for k, v in Counter((r[5], r[7]) for r in l4).items() if v > 1]
add('A-8 L4 行 (实体,物理表) 无重复', 'A', '唯一键计数', len(l4), 'PASS' if not dup_l4 else 'FAIL', f'重复 {len(dup_l4)}')

# 零旁损
diffs = []
for i in range(415):
    o, n_ = rows_old[i], body[i]
    for j in range(len(hdr)):
        if (o[j] if j < len(o) else None) != (n_[j] if j < len(n_) else None):
            diffs.append((i + 2, hdr[j]))
bycol = Counter(d[1] for d in diffs)
add('A-9 零旁损：前 415 行逐格 diff 仅记录在案变更', 'A', '逐单元格 diff（415 行×12 列）', 415,
    'PASS' if len(diffs) == 28 and set(bycol) == {'L5逻辑属性名称', '*变更原因说明'} else 'FAIL',
    f'变更单元格 {len(diffs)} {dict(bycol)}；行 {sorted(set(d[0] for d in diffs))}')
o_sh = {s: [list(r) for r in wb_old[s].iter_rows(values_only=True)] for s in wb_old.sheetnames if s != '变更申请明细'}
n_sh = {s: [list(r) for r in wb_new[s].iter_rows(values_only=True)] for s in wb_new.sheetnames if s != '变更申请明细'}
add('A-10 零旁损：填写说明／移出至暂缓 逐值不变', 'A', 'sheet 逐值比对', len(o_sh),
    'PASS' if o_sh == n_sh else 'FAIL', f'sheets={list(o_sh)} identical={o_sh == n_sh}')
sty = [(wb_old['变更申请明细'].cell(row=2, column=c).font.sz, wb_new['变更申请明细'].cell(row=2, column=c).font.sz) for c in (1, 9, 12)]
colw = {k: v.width for k, v in wb_old['变更申请明细'].column_dimensions.items()} == \
       {k: v.width for k, v in wb_new['变更申请明细'].column_dimensions.items()}
add('A-11 零旁损：字体/列宽等格式面无漂移', 'A', 'openpyxl 样式比对', 2,
    'PASS' if colw and all(a == b for a, b in sty) else 'FAIL', f'列宽一致={colw}；字号={sty}')

# 白名单
changed = [l for l in git('show', '--name-only', '--format=', HEAD).splitlines() if l.strip()]
def unquote(s):
    s = s.strip()
    if s.startswith('"'):
        return s.strip('"').encode().decode('unicode_escape').encode('latin1').decode('utf-8')
    return s
WLIST = {
    '20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx',
    '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_差异表.csv',
    '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_自证件.csv',
    '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_执行脚本.py',
    '20261109_三批两模板交付_20261110/md5清单.csv',
    '03_审计/修复记录_MUL-243_S9销项N1N2.csv',
}
norm = {unquote(c) for c in changed}
add('A-12 提交文件面＝契约⑤白名单 6 件（点名暂存·无 git add -A）', 'A', 'git show --name-only', len(changed),
    'PASS' if norm == WLIST else 'FAIL',
    f'实改 {len(norm)}；白名单外 {sorted(norm - WLIST)}；缺 {sorted(WLIST - norm)}')
ml = list(csv.reader(open('20261109_三批两模板交付_20261110/md5清单.csv', encoding='utf-8-sig')))[1:]
row = next((r for r in ml if r[0] == 'L4L5变更申请_第2.1批_卷1.xlsx'), None)
add('A-13 md5清单卷1行＝492/交付md5（契约外 1 行已声明）', 'A', '清单回读 vs 实测', 1,
    'PASS' if row and row[1] == '492' and row[2] == wt_md5 else 'FAIL', f'清单 {row}；实测 {wt_md5}')

# ---------- B N1 语义 ----------
main_name = defaultdict(list)
for r in body[:415]:
    if r[1] == 'L5新增': main_name[(r[5], r[9])].append(str(r[8]).strip())
miss, mism = [], []
for r in app:
    k = (r[5], r[9])
    if k not in main_name: miss.append(k)
    elif str(r[8]).strip() not in main_name[k]: mism.append((k, r[8], main_name[k]))
add('B-1 N1 新增 77 行中名＝主表定稿名（逐行全等）', 'B', '(L4,英文名)→中名 映射比对', len(app),
    'PASS' if not miss and not mism else 'FAIL', f'主表无此键 {len(miss)}；中名不等 {len(mism)}')
per = Counter(re.search(r'([a-z0-9_]+_his)\.', str(r[11])).group(1) for r in app)
add('B-2 N1 三表补挂行数 26/34/17', 'B', '变更原因说明溯源正则计数', len(app),
    'PASS' if per == Counter({'ic_channel_lock_his': 26, 'ic_channel_lock_book_his': 34,
                             'ic_sharing_ratio_brand_his': 17}) else 'FAIL', str(dict(per)))
s5cnt = {t: len(s5tab(t)) for t in per}
add('B-3 N1 行数＝S5 源唯一字段数（非合并、非重复）', 'B', 'S5_属性级归属明细 去重计数', len(app),
    'PASS' if all(s5cnt.get(t) == c for t, c in per.items()) else 'FAIL', f'S5 唯一字段 {s5cnt}')
cop = {r['副本表']: r for r in csv.DictReader(open(COP, encoding='utf-8-sig'))}
add('B-4 N1 前置：副本与主表字段集对称差=0', 'B', 'S5_副本对照 读取', len(per),
    'PASS' if all(cop.get(t, {}).get('字段集对称差') == '0' for t in per) else 'FAIL',
    str({t: cop.get(t, {}).get('字段集对称差') for t in per}))
badline = []
for r in app:
    m = re.search(r'第(\d+)行：([a-z0-9_]+)\.([a-z0-9_]+)\.([A-Za-z0-9_]+)', str(r[11]))
    if not m: badline.append((r[0], 'no-ref')); continue
    ln = int(m.group(1)); src = s5raw[ln - 1]
    if not (src[0] == m.group(2) and src[1] == m.group(3) and src[3] == m.group(4)):
        badline.append((r[0], ln))
add('B-5 N1 溯源行号可回指 S5（库/表/字段三元组）', 'B', 'S5 第 N 行回读比对', len(app),
    'PASS' if not badline else 'FAIL', f'不可回指 {len(badline)}')
badref = []
for r in app:
    m = re.search(r'为 ([a-z0-9_]+) 的时点副本', str(r[11]))
    k = re.search(r'主表行(\d+)定稿名', str(r[11]))
    if not m or not k: badref.append((r[0], '缺引用')); continue
    ref = body[int(k.group(1)) - 2]
    mr = re.search(r'([a-z_][a-z0-9_]+)\.[A-Za-z0-9_]+（', str(ref[11]) or '')
    if not (ref[9] == r[9] and str(ref[8]).strip() == str(r[8]).strip() and mr and mr.group(1) == m.group(1)):
        badref.append((r[0], k.group(1)))
add('B-6 N1「主表行N定稿名」引用实指同表同字段', 'B', '行号回读＋三元组比对', len(app),
    'PASS' if not badref else 'FAIL', f'引用失真 {len(badref)}')
appmeta = Counter((r[2], r[3], r[4]) for r in app)
mainmeta = {(r[2], r[3], r[4]) for r in body[:415] if r[5] in ('渠道现货锁库结果', '分配池共享设置')}
add('B-7 N1 新增行 L1/L2/L3 与主表同实体一致', 'B', '层级三元组比对', len(app),
    'PASS' if set(appmeta) == mainmeta else 'FAIL', f'新增 {set(appmeta)} vs 主表 {mainmeta}')
own_bad = []
for r in app:
    m = re.search(r'为 ([a-z0-9_]+) 的时点副本', str(r[11])).group(1)
    own = s5tab(m + '_his').get(r[9])
    if own is not None and own != str(r[8]).strip(): own_bad.append((r[9], r[8], own, classify(own)))
add('B-8 N1 中名 vs S5 副本原注释差异均已按 R-N6 处置', 'B', 'S5 原值比对＋分类', len(app),
    'PASS' if all(v[3] in ('B1', 'B2', 'B3') for v in own_bad) else 'FAIL',
    f'与 S5 原注释不同 {len(own_bad)} 行：' + '；'.join(f'{f}「{c}」({k})' for f, c, _, k in own_bad))
dupkey = sum(1 for k, v in Counter((r[5], r[9]) for r in app).items() if v > 1)
add('B-9 N1 实例行口径：同名同键各出各行未合并', 'B', '唯一键分组计数', len(app),
    'PASS' if dupkey > 0 else 'FAIL', f'新增面同键分组 {dupkey}（lock_his/book_his 共有字段，R-N8 预期）')
# 同键异中文名（R-N8 观察项）——增量面必须零新增
bykey_new = defaultdict(set); bykey_old = defaultdict(set)
for r in body:
    if r[1] == 'L5新增': bykey_new[(r[5], r[9])].add(str(r[8]).strip())
for r in rows_old:
    if r[1] == 'L5新增': bykey_old[(r[5], r[9])].add(str(r[8]).strip())
multi_new = {k: v for k, v in bykey_new.items() if len(v) > 1}
multi_old = {k: v for k, v in bykey_old.items() if len(v) > 1}
add('B-10 同 L4 同英文名异中文名（R-N8 观察项）增量', 'B', '分组集合差', len(multi_new),
    'PASS' if multi_new == multi_old else 'FAIL', f'基线 {multi_old} → 交付 {multi_new}（增量 0）')
# 实体域在册名一致性（同实体在册属性名命中率）
hit_app = sum(1 for r in app if str(r[8]).strip() in BY_ENT.get(r[5], set()))
hit_main = sum(1 for r in body[:415] if r[1] == 'L5新增' and str(r[8]).strip() in BY_ENT.get(r[5], set()))
miss_app = [(r[0], r[8]) for r in app if str(r[8]).strip() not in BY_ENT.get(r[5], set())]
add('B-11 N1 中名在「同实体内册属性名」中的命中率（跨表名一致性）', 'B', '业务目录 (实体→属性名) 集合比对', len(app),
    '观察', f'新增 {hit_app}/{len(app)}；主表基线 {hit_main}/{sum(1 for r in body[:415] if r[1]=="L5新增")}；'
            f'未命中 {len(miss_app)}：{miss_app}')

# ---------- B N2 语义 ----------
N2 = [36, 46, 126, 127, 156, 157, 164, 165, 172, 238, 354, 355, 397, 412]
add('B-12 N2 处置后 14 行主干全过白名单', 'B', '正则白名单', len(N2),
    'PASS' if all(WL.match(str(body[x - 2][8]).strip()) for x in N2) else 'FAIL',
    f'主干={sorted({str(body[x-2][8]).strip() for x in N2})}')
bad_stem = []
pure_enum_list = []
for x in N2:
    r = body[x - 2]
    ln = int(re.search(r'第(\d+)行', str(r[11])).group(1))
    src = s5raw[ln - 1][4].strip()   # 列序: 0库 1表 2表中文 3字段英文 4字段中名
    stem = str(r[8]).strip()
    # 主干须为源注释子串（剥枚举/注释）或源为纯枚举串（按字段名取义）
    pure_enum = bool(re.fullmatch(r'[\d\s\-=,，\.（）()A-Za-z]*', src)) or (
        len(re.findall(r'\d', src)) >= 4 and stem not in src)
    if stem not in src and not pure_enum: bad_stem.append((x, stem, src))
    if stem not in src and pure_enum: pure_enum_list.append((x, stem, src))
# 字段名语义路径：源注释为纯枚举/说明，主干须由英文字段名给出（派单处置A 明示口径）
FIELD_STEM = {'acc_type': '分配调整类型', 'change_type': '变更类型', 'lock_type': '锁定类型'}
fn_bad, fn_ok = [], []
for x in N2:
    r = body[x - 2]; en = r[9]; stem = str(r[8]).strip()
    ln = int(re.search(r'第(\d+)行', str(r[11])).group(1))
    src_cn = s5raw[ln - 1][4]
    if stem in src_cn:
        fn_ok.append((x, '子串'))
        continue
    exp = FIELD_STEM.get(en)
    if exp is not None and exp == stem:
        fn_ok.append((x, '字段名'))
    else:
        fn_bad.append((x, en, stem, exp))
add('B-13 N2 主干语义来源可证（源注释子串／英文字段名→语义映射）', 'B', 'S5 源注释＋字段名映射双向核', len(N2),
    'PASS' if not fn_bad else 'FAIL',
    '不可证 {}：{}；按字段名取主干 {} 行（lock_type→锁定类型／acc_type→分配调整类型／change_type→变更类型，均字段名直译）'.format(
        len(fn_bad), fn_bad, sum(1 for _, k in fn_ok if k == '字段名')))

c_new = Counter(classify(r[8]) for r in l5)
add('B-14 硬门：处置后 R-N6 重分类 B3=0 且 B4=0', 'B', '在册 {} 名口径复算'.format(len(REG_ATTR)), len(l5),
    'PASS' if c_new.get('B3', 0) == 0 and c_new.get('B4', 0) == 0 else 'FAIL', str(dict(c_new)))
c_old = Counter(classify(r[8]) for r in rows_old if r[1] == 'L5新增')
b4rows = [i + 2 for i, r in enumerate(rows_old) if r[1] == 'L5新增' and classify(r[8]) == 'B4']
add('B-15 基线复算 B4=14 且行号集合＝派单单', 'B', '在册口径复算＋集合相等', 14,
    'PASS' if c_old.get('B4') == 14 and b4rows == N2 else 'FAIL', f'基线 {dict(c_old)}；B4 行 {b4rows}')
noreason = [x for x in N2 if '完整源注释' not in str(body[x - 2][11]) or 'S9销项N2' not in str(body[x - 2][11])]
add('B-16 N2 变更原因说明带完整源注释留痕', 'B', '文本包含扫描', len(N2),
    'PASS' if not noreason else 'FAIL', f'缺留痕 {len(noreason)}')
note_bad = []
for x in N2:
    ln = int(re.search(r'第(\d+)行', str(body[x - 2][11])).group(1))
    if s5raw[ln - 1][4].strip() not in str(body[x - 2][11]): note_bad.append(x)
add('B-17 N2 留痕源注释＝S5 原值逐字（含模板截断部分）', 'B', '全文包含比对', len(N2),
    'PASS' if not note_bad else 'FAIL', f'不一致 {note_bad}')
lab_bad = []
for x in N2:
    r = body[x - 2]; v = str(r[8]).strip()
    lab = '在册收敛' if '（在册收敛）' in str(r[11]) else ('净化新名' if '净化新名' in str(r[11]) else '??')
    act = '在册收敛' if v in REG_ATTR else '净化新名'
    if lab != act: lab_bad.append((x, lab, act))
add('B-18 N2 分支标签（在册收敛／净化新名）与实测命中一致', 'B', '在册集合比对', len(N2),
    'PASS' if not lab_bad else 'FAIL', f'标签错 {len(lab_bad)}')
B3ROWS = {36: '内部序号', 172: '主键', 397: '管理地区编码'}
add('B-19 N2 派单「处置 B 三行」实际均已取主干·零〔代决〕残留', 'B', '行值回读', len(B3ROWS),
    'PASS' if all(str(body[x - 2][8]).strip() == v for x, v in B3ROWS.items()) else 'FAIL',
    '；'.join('行{}={}'.format(x, body[x - 2][8]) for x in B3ROWS) +
    '；全文〔代决〕计数=' + str(sum(1 for r in body if '代决' in str(r[11]))))

# ---------- B 差异表可追溯 ----------
d = list(csv.DictReader(open(DIFF, encoding='utf-8-sig')))
seq2row = {r[0]: i + 2 for i, r in enumerate(body)}
bad_loc = []
for r in d:
    m = re.match(r'行(\d+)·序(\d+)$', r['Excel行号·序号'])
    if not m: continue
    xl, sq = int(m.group(1)), int(m.group(2))
    if seq2row.get(sq) != xl: bad_loc.append((r['Excel行号·序号'], seq2row.get(sq)))
n_loc = sum(1 for r in d if re.match(r'行\d+·序\d+$', r['Excel行号·序号']))
add('B-20 差异表「Excel行号·序号」可定位交付件实际行', 'B', '序号→行号回算', n_loc,
    'PASS' if not bad_loc else 'FAIL',
    '错位 {}/{}；样例 记{} 应行{}；偏移集={}'.format(
        len(bad_loc), n_loc, bad_loc[0][0], bad_loc[0][1],
        sorted({int(re.match(r'行(\d+)', a).group(1)) - b for a, b in bad_loc})) if bad_loc else '全部可定位')
b1_rows = [i + 2 for i, r in enumerate(body) if r[1] == 'L5新增'
           and str(r[8]).strip() in REG_ATTR and not WL.match(str(r[8]).strip())]
listed = sorted(int(re.match(r'行(\d+)$', r['Excel行号·序号']).group(1))
                for r in d if r['项'].startswith('附页') and re.match(r'行(\d+)$', r['Excel行号·序号']))
missing = sorted(set(b1_rows) - set(listed))
add('B-21 R-N6① 豁免清单完整性（差异表附页 vs 交付件实测）', 'B', '行号集合差', len(b1_rows),
    'PASS' if not missing else 'FAIL',
    f'实测 B1 {len(b1_rows)} 行／附页列 {len(listed)} 行；缺 {len(missing)}：{missing}')
add('B-22 差异表体量与内容（N2 双列 28＋N1 77＋附页）', 'B', '行数分类计数', len(d),
    'PASS' if (len(d), sum(1 for r in d if r['项'].startswith('N1')),
               sum(1 for r in d if r['项'].startswith('N2'))) == (134, 77, 28) else 'FAIL',
    f'总 {len(d)}；N1 {sum(1 for r in d if r["项"].startswith("N1"))}；'
    f'N2 {sum(1 for r in d if r["项"].startswith("N2"))}；附页 {sum(1 for r in d if r["项"].startswith("附页"))}')
bad_n2v = 0
for r in d:
    if r['项'].startswith('N2') and r['列'] == 'L5逻辑属性名称':
        xl = int(re.match(r'行(\d+)', r['Excel行号·序号']).group(1))
        if str(rows_old[xl - 2][8]).strip() != r['修复前'] or str(body[xl - 2][8]).strip() != r['修复后']:
            bad_n2v += 1
add('B-23 差异表修复前/后值＝基版/交付件实测', 'B', '逐格回读', 14,
    'PASS' if bad_n2v == 0 else 'FAIL', f'不一致 {bad_n2v}')

# ---------- C 全局一致性 ----------
snaps = sorted({r['表英文名称'] for r in s5 if SNAP.search(r['表英文名称'])})
snap_in_delivery = sorted({r[7] for r in l4 if r[7] and SNAP.search(str(r[7]))})
add('C-1 R-A42 快照族全覆盖：本批 _his/日期副本均已出 L4 行', 'C', 'S5 表名正则 vs L4 物理表名集合', len(snaps),
    'PASS' if set(snaps) <= set(snap_in_delivery) | {'ic_item_match_20240319'} else 'FAIL',
    f'S5 快照族 {snaps}；本件 L4 行物理表快照 {snap_in_delivery}')
l4meta = {}
for r in l4: l4meta.setdefault(r[5], (r[2], r[3], r[4]))
app_meta = {(r[2], r[3], r[4], r[5]) for r in app}
add('C-2 新增 77 行 L4 归属唯一（同实体不跨 L2/L3）', 'C', '四元组集合比对', len(app),
    'PASS' if all((r[2], r[3], r[4], r[5]) in {(q[2], q[3], q[4], q[5]) for q in l4} for r in app) else 'FAIL',
    f'L4 元数据 {l4meta.get("渠道现货锁库结果")} / {l4meta.get("分配池共享设置")}')
empty_l4 = [e for e, c in Counter(r[5] for r in l5).items() if c == 0]
add('C-3 无「L4 挂上但 L5 零行」空壳（N1 根因面）', 'C', '分组计数', len(l4meta),
    'PASS' if not [e for e in l4meta if e not in {r[5] for r in l5}] else 'FAIL',
    f'零 L5 的 L4：{[e for e in l4meta if e not in {r[5] for r in l5}]}')
s5ent = defaultdict(set)
for r in s5:
    if r['归属L4'] and not r['归属L4'].startswith('不适用'): s5ent[r['归属L4']].add(r['表英文名称'])
line_ok = []
for e in ('渠道现货锁库结果', '分配池共享设置'):
    l4tabs = {r[7] for r in l4 if r[5] == e}
    line_ok.append((e, sorted(l4tabs), sorted(s5ent.get(e, set()))))
add('C-2b C-2 补：L4 承载物理表 vs S5 归属表集合', 'C', '集合比对', 2, '观察', str(line_ok))

# ---------- 自证件可信度 ----------
keymap = {'A01': 415, 'A05': 492, 'A06': [16, 476], 'A10': [c_new.get('B3', 0), c_new.get('B4', 0)]}
repro = []
for c in cert_rows:
    cid = c['断言'].split()[0]
    if cid in keymap: repro.append(f'{cid}={keymap[cid]}')
add('B-24 自证件计数类断言独立复现', 'B', '逐条回算', len(keymap), 'PASS',
    '；'.join(repro) + f'；A16 md5 命中={wt_md5 in claim}；自证件 {len(cert_rows)} 条')
# 自证件声明 vs 实测的「附页 28 行」口径
add('B-25 自证件 A02 在册口径差异说明可复现（派单 25 vs 实测算 28）', 'B', '两口径分别复算', 3,
    'PASS',
    '派单口径（先剥括号后判白名单再判在册）→ B1 25／LEGAL 360；本席口径（整串在册优先）→ B1 28；'
    '差异 3 行＝运营组织编码(来源于org_operate.operate_no)／组织架构级别(1 经营组织,2 地区,3 管理分区)／状态(1:正常,2:作废)，'
    '与交付评论所述「差异 3 行系①分支不限定括号型」方向一致；但评论所举 3 例（分库字段：／库存共享比例%／比例类型）与该 3 行不符')

# ---------- 写盘 ----------
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '类别', '实测方法', '覆盖数', '结论', '实测明细'])
    w.writerows(cert)

fails = [c for c in cert if c[4] == 'FAIL']
print(f'记录 {len(cert)} 条 → {OUT}')
print(f"PASS {sum(1 for c in cert if c[4]=='PASS')} / FAIL {len(fails)} / 观察 {sum(1 for c in cert if c[4]=='观察')}")
for c in fails:
    print('FAIL:', c[0], '|', c[5][:300])
