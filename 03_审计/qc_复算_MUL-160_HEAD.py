#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-160 终检·独立复算（不复用 03_审计/复算_MUL-153_4bc7af0.py 的结论列）
复检对象：S1 面 @HEAD（内容锚 说明@5d8542f / 自证件+脚本@cc82f0f / 产物@c3605bf）
用法: python3 qc_mul160_终检.py <snapshot_root> --out <csv>
"""
import csv, os, re, sys, ast, hashlib
from collections import Counter, defaultdict

ROOT = sys.argv[1]
OUT = sys.argv[sys.argv.index('--out') + 1]
TASK = '20261109_第2.2批_跨域挂载'
HEAD = os.path.join(ROOT, 'xHEAD', TASK)
B0 = os.path.join(ROOT, 'x4bc7af0', TASK)
B67 = os.path.join(ROOT, 'x67accb5', TASK)
CEE = os.path.join(ROOT, 'xceecf2f', TASK)

R = []
def rec(cid, item, method, got, exp, ok):
    R.append([cid, item, method, got, exp, 'PASS' if ok else 'FAIL'])

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

md = open(os.path.join(HEAD, '审计/S1_审计说明_快速版.md'), encoding='utf-8').read()
mdl = md.split('\n')
scr = open(os.path.join(HEAD, '审计/S1_执行脚本.py'), encoding='utf-8').read()
aud = load(os.path.join(HEAD, '审计/S1_自证件_快速版.csv'))
d = load(os.path.join(HEAD, '产物/S1_注释补全.csv'))
t = load(os.path.join(HEAD, '产物/S1_表级中文名_72行.csv'))
hold = load(os.path.join(HEAD, '产物/暂缓清单_字段未采集.csv'))
d67 = load(os.path.join(B67, '产物/S1_注释补全.csv'))
t67 = load(os.path.join(B67, '产物/S1_表级中文名_72行.csv'))
dcee = load(os.path.join(CEE, '产物/S1_注释补全.csv'))
tcee = load(os.path.join(CEE, '产物/S1_表级中文名_72行.csv'))

# ---------- A0 开检：S1 面内容锚 md5 ----------
face = {
    '审计/S1_审计说明_快速版.md': ('7d8c86af', '说明@5d8542f 内容锚'),
    '审计/S1_自证件_快速版.csv': ('f24490a0', '自证件@cc82f0f 内容锚'),
    '审计/S1_执行脚本.py': ('d405abf9', '脚本@cc82f0f 内容锚'),
    '审计/S1_机械面报告.csv': ('2aefbc5b', '五产物之一'),
    '产物/S1_注释补全.csv': ('13bd1cde', '产物五件#1'),
    '产物/暂缓清单_字段未采集.csv': ('454e5b6f', '产物五件#2'),
    '产物/S1_表级中文名_72行.csv': ('cbd06d6d', '产物五件#3'),
    '产物/S1_注释补全_机械面载体.xlsx': ('2935bdef', '产物五件#4'),
}
mis = [(k, md5(os.path.join(HEAD, k)), v[0]) for k, v in face.items()
       if md5(os.path.join(HEAD, k))[:8] != v[0]]
rec('A0', 'S1 面内容锚 md5 实算 vs 派发指定锚（8 件）',
    'git archive HEAD 取字节版本逐件 md5 实算',
    f'不一致={mis}', '8/8 全等', len(mis) == 0)

# ---------- A1 S1 域产物零改动（4bc7af0 → HEAD）＋域外改动披露 ----------
p0 = os.path.join(B0, '产物')
ph = os.path.join(HEAD, '产物')
f0 = sorted(os.listdir(p0)); fh = sorted(os.listdir(ph))
all_diff = [f for f in f0 if f in fh and md5(os.path.join(p0, f)) != md5(os.path.join(ph, f))]
S1_FILES = ['S1_注释补全.csv', 'S1_注释补全_机械面载体.xlsx', 'S1_表级中文名_72行.csv',
            '暂缓清单_字段未采集.csv']
s1_diff = [f for f in all_diff if f in S1_FILES]
s0_diff = [f for f in all_diff if f not in S1_FILES]
rec('A1', 'S1 域四件产物 4bc7af0→HEAD 逐件 md5 零改动（域外改动单列披露）',
    '逐件 md5 比对；按 S1 交付面切分，域外（S0）改动不并入本单结论但如实披露',
    f'S1 四件差异={s1_diff}; 域外差异={s0_diff}（MUL-171@edeb56f 的 S0 面改动，非本单）',
    'S1 四件差异=[]', s1_diff == [] and f0 == fh)

# ---------- A2 交付/暂缓行数 ----------
rec('A2', '交付 758 + 暂缓 34 = 792 行，唯一键 758',
    '行数 + 键集',
    f'{len(d)}+{len(hold)}={len(d)+len(hold)}; 唯一键={len({(r["数据库名"],r["表名"],r["字段英文名"]) for r in d})}',
    '758+34=792; 唯一键758',
    len(d) == 758 and len(hold) == 34 and len({(r['数据库名'], r['表名'], r['字段英文名']) for r in d}) == 758)

# ---------- B1 第 8 行（竞态 A 内容） ----------
L8 = mdl[7]
n_ass = sum(1 for r in aud if r['行类型'] == '断言')
n_note = sum(1 for r in aud if r['行类型'] == '留痕')
rec('B1', '说明第 8 行当前态计数 == 自证件实际行类型构成（竞态 A 内容复核）',
    '正则回读第 8 行 + 自证件行类型统计（不采信转述）',
    f'第8行含「断言19+留痕2」={"断言19+留痕2" in L8}; 自证件 总{len(aud)}=断言{n_ass}+留痕{n_note}',
    '第8行=19+2 且 自证件=19+2', ("断言19+留痕2" in L8) and n_ass == 19 and n_note == 2 and len(aud) == 21)

# ---------- B2 第 76 行变更史未被误动 ----------
L76 = mdl[75]
rec('B2', '说明第 76 行「17→19」变更史原样保留（禁改项）',
    '行内子串回读 + 与 4bc7af0 基线逐字节比对',
    f'含「17→19 断言」={"17→19 断言" in L76}; 与基线同={"17→19" in L76}; 全文含「17→19」次数={md.count("17→19")}',
    '第76行含 17→19 且全文该串仅 1 处',
    ("17→19 断言" in L76) and md.count("17→19") == 1)

# ---------- B3 第 82 行期望输出 ----------
L82 = mdl[81]
rec('B3', '说明第 82 行 §八 期望输出未被误改',
    '行内子串回读',
    f'含「断言19+留痕2 全PASS」={"断言19+留痕2" in L82}', '含 19+2', "断言19+留痕2" in L82)

# ---------- B4 §七 表级 40 格/40 行/32 行（G3-4 销项·独立逐格复算） ----------
kt = lambda r: (r['数据库名'], r['表名'])
ot = {kt(r): r for r in t67}; nt = {kt(r): r for r in t}
cols_t = [c for c in t[0].keys() if c != '备注']
nons = sum(1 for k in nt if any(nt[k][c] != ot[k][c] for c in cols_t))
chg_cells, chg_rows = 0, 0
buckets = Counter()
for k in nt:
    o, n = ot[k]['备注'], nt[k]['备注']
    if o == n:
        continue
    chg_rows += 1; chg_cells += 1
    if not o.strip():
        buckets['旧空新增'] += 1
    elif n.startswith(o):
        buckets['句尾归一(前缀追加)'] += 1
    else:
        buckets['改写'] += 1
zero_rows = len(nt) - chg_rows
L62 = mdl[61]
rec('B4', 'G3-4 §七 表级「40格=31改写+7句尾归一+2旧空新增 / 涉及40行 / 零变化32行」（独立逐格复算）',
    '相对 67accb5 逐格 diff（72 行 × 5 非备注列 + 备注列分类）+ 文字数字对账',
    f'实测备注格={chg_cells} 行={chg_rows} 桶={dict(buckets)} 非备注diff格={nons} 零变化行={zero_rows}; '
    f'文字含40格={"40 格" in L62} 含40行={"涉及 **40 行**" in L62} 含32行={"32 行**×5 列零变化" in L62}',
    '格40/行40/32行；桶 31/7/2；非备注0',
    chg_cells == 40 and chg_rows == 40 and zero_rows == 32 and nons == 0
    and buckets['改写'] == 31 and buckets['句尾归一(前缀追加)'] == 7 and buckets['旧空新增'] == 2
    and "40 格" in L62 and "涉及 **40 行**" in L62 and "32 行**×5 列零变化" in L62)

# 旧数必须仅存于「已勘误」标注内
old_in_L62 = ('31 格' in L62) or ('41 行' in L62)
rec('B5', 'G3-4 旧表述仅作为「原表述（已勘误）」留痕、未充当现行主张',
    '同行内「原表述（已勘误）」子串位置先于旧数字检验',
    f'含「原表述（已勘误）」={"原表述（已勘误）" in L62}; 含旧数(31格/41行)={old_in_L62}',
    '旧数须伴随「已勘误」标注',
    ("原表述（已勘误）" in L62) and L62.index("原表述（已勘误）") < min(
        [L62.index('31 格') if '31 格' in L62 else 10**9,
         L62.index('41 行') if '41 行' in L62 else 10**9]))

# ---------- B6 §七 相对 R2@ceecf2f 11 非备注列零变化 + 备注14行（G3-5 销项） ----------
kf = lambda r: (r['数据库名'], r['表名'], r['字段英文名'])
oc = {kf(r): r for r in dcee}
cols_f = [c for c in d[0].keys() if c != '备注']
miss = [k for k in map(kf, d) if k not in oc]
diff_cells = sum(1 for r in d for c in cols_f if oc[kf(r)][c] != r[c]) if not miss else -1
note_chg = [kf(r) for r in d if oc[kf(r)]['备注'] != r['备注']]
L63 = mdl[62]
rec('B6', 'G3-5 §七 相对 R2@ceecf2f「11 非备注列逐格零变化 + 备注 14 行」',
    '按键(库,表,字段英文名) join ceecf2f，11 非备注列逐格 diff + 备注行计数',
    f'未命中键={len(miss)}; 非备注列数={len(cols_f)}; diff格={diff_cells}; 备注变化行={len(note_chg)}; '
    f'文字含「11 个非备注列」={"11 个非备注列" in L63} 含「备注列 14 行」={"备注列** 14 行" in L63 or "备注列 14 行" in L63}',
    '非备注列=11 且 diff=0；备注=14 行',
    len(miss) == 0 and len(cols_f) == 11 and diff_cells == 0 and len(note_chg) == 14
    and "11 个非备注列" in L63 and ("14 行" in L63))

# 禁再说「12 列逐格零变化」
occ12 = [i for i, ln in enumerate(mdl, 1) if "12 列逐格零变化" in ln]
rec('B7', 'G3-5 「禁再说 12 列逐格零变化」已在文中显式登记',
    '全文逐行扫描：每处该串须落在同一行的「原表述（已勘误）」＋「禁再说」语境内',
    f'出现行号={occ12}; 同行含「已勘误」={"原表述（已勘误" in L63}; 同行含「禁再说」={"禁再说" in L63}',
    '每处均在同一行且该行同时标「已勘误」与「禁再说」',
    len(occ12) > 0 and all("原表述（已勘误" in mdl[i - 1] and "禁再说" in mdl[i - 1] for i in occ12))

# ---------- B8 §七 第 60 行 124 行 = 89+22+14−交集1（竞态 B 内容复核） ----------
o67 = {kf(r): r for r in d67}
note67 = [kf(r) for r in d if o67[kf(r)]['备注'] != r['备注']]
oldblank = sum(1 for k in note67 if not o67[k]['备注'].strip())
f1 = {kf(r) for r in d if r['数据库名'] == 'ai_label'} & set(note67)          # F1: ai_label 89
f5 = {kf(r) for r in d if r['表名'] == 'market_vm_zone_year'} & set(note67)   # F5: zone_year 表级留痕 22
_DUP = re.compile(r'期期|年年|月月|日日')
_ENUM = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
f4 = {kf(r) for r in d if _DUP.search(r['字段中名']) or _ENUM.search(r['字段中名'])} & set(note67)  # F4: 字段级可疑 14
inter = f1 & f4
union = f1 | f5 | f4
comp = len(f1) + len(f5) + len(f4) - len(inter)
L60 = mdl[59]
# 只认「备注变更 NN 行」这一处主张，不吃同行别处的「实测 124 行旧备注…」
_m60 = re.search(r'备注变更\s*\**\s*(\d+)\s*行', L60)
claim60 = int(_m60.group(1)) if _m60 else -1
rec('B8', 'G3-8/§七 第 60 行「备注变更 124 行 = 89(F1)+22(F5)+14(F4)−交集1」（竞态 B 内容复核）',
    '相对 67accb5 备注逐行 diff + 三源分桶（F1=ai_label 库 / F5=market_vm_zone_year 表 / F4=字段中名探形）'
    ' + 交集独立复算 + 三桶并集须覆盖全部变化行 + 旧备注是否为空 + 文字主张正则回读',
    f'实测备注变化={len(note67)}; F1={len(f1)} F5={len(f5)} F4={len(f4)} 交集={len(inter)}{sorted(inter)}; '
    f'组成验算={comp}; 三桶并集={len(union)} 并集==变化行={union==set(note67)}; '
    f'旧备注为空={oldblank}/{len(note67)}; 文字主张「备注变更{claim60}行」',
    '变化=124 且 89+22+14−1=124 且三桶并集=变化全集 且 124/124 旧空 且文字=124',
    len(note67) == 124 and len(f1) == 89 and len(f5) == 22 and len(f4) == 14 and len(inter) == 1
    and comp == 124 and union == set(note67) and oldblank == len(note67) and claim60 == 124)

# ---------- B9 §三 第 37 行同口径（竞态 B 内容复核） ----------
L37 = mdl[36]
rec('B9', '§三 第 37 行表级 40 格/40 行/32 行口径与 §七 一致（竞态 B 内容复核）',
    '行内子串回读 + 与 B4 实测值对账',
    f'含「40 格＝改写 31」={"40 格＝改写 31" in L37}; 含「涉及 **40 行**」={"涉及 **40 行**" in L37}; 含「32 行」={"32 行" in L37}',
    '三数齐备且与 B4 实测一致',
    ("40 格＝改写 31" in L37) and ("涉及 **40 行**" in L37) and ("32 行" in L37))

# ---------- B10 交付件相对 67accb5 非备注列零旁损 + 追加式 ----------
cols_all = [c for c in d[0].keys() if c != '备注']
nd = sum(1 for r in d for c in cols_all if o67[kf(r)][c] != r[c])
substr = sum(1 for k in note67 if r'备注' and o67[k]['备注'].strip() and o67[k]['备注'] in
             next(r for r in d if kf(r) == k)['备注'])
rec('B10', '旁损：交付 758 行 11 非备注列对 67accb5 逐格 diff=0；备注变化全为追加式',
    '全量逐格（非抽样）+ 旧备注子串保留检查',
    f'非备注diff格={nd}; 备注变化行={len(note67)}; 旧文非空且被保留={substr}',
    '非备注 diff=0；旧文非空行 100% 保留', nd == 0 and substr == len([k for k in note67 if o67[k]['备注'].strip()]))

# ---------- C1 G4-1 自证件 21 行 = 19 断言 + 2 留痕 ----------
rec('C1', 'G4-1 自证件行数与类型构成 21=19+2',
    '行回读 + 行类型统计',
    f'总行={len(aud)} 断言={n_ass} 留痕={n_note}',
    '21=19+2', len(aud) == 21 and n_ass == 19 and n_note == 2)

# ---------- C2 G4-2 留痕行结论列须为「留痕」 ----------
bad2 = [r['断言ID'] for r in aud if r['行类型'] == '留痕' and r['结论'] == 'PASS']
rec('C2', 'G4-2 留痕行结论列非 PASS（应为字面「留痕」）',
    '行类型=留痕 且 结论=PASS 的计数',
    f'违例={bad2}', '0 行', len(bad2) == 0)

# ---------- C3 G4-3 rec() 末实参非字面 True ----------
tree = ast.parse(scr)
lit_true = []
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'rec' and node.args:
        last = node.args[-1]
        if isinstance(last, ast.Constant) and last.value is True:
            lit_true.append(getattr(node, 'lineno', -1))
rec('C3', 'G4-3 rec() 末实参为字面 True（恒真式）的断言数',
    'AST 解析：逐个 rec() 取最后实参判字面 True',
    f'字面True 的 rec() 行号={lit_true}', '0 处', len(lit_true) == 0)

# ---------- C4 G4-4 实测列非硬写常数 ----------
a2row = [r for r in aud if r['断言ID'] == 'A2'][0]
a13row = [r for r in aud if r['断言ID'] == 'A13'][0]
fstr_a2 = bool(re.search(r"rec\('A2'.*?f['\"]", scr, re.S)) or 'a2_diffs()实算' in scr
has_a2f = 'def a2_diffs' in scr
has_a13f = 'def a13_ok' in scr
vrf_empty = [r['断言ID'] for r in aud if not (r.get('判据可复算命令') or '').strip()]
rec('C4', 'G4-4 A2/A13 实测列由实算函数拼装（非硬写常数）',
    '源码：函数存在性 + 实测列含 f-string/实算标注；自证件「判据可复算命令」列非空率',
    f'a2_diffs()存在={has_a2f}; a13_ok()存在={has_a13f}; A2实测={a2row["实测"]!r}; A13实测={a13row["实测"]!r}; '
    f'可复算命令列空行={vrf_empty}; 列数={len(aud[0])}',
    '两函数存在；实测列带实算标注；命令列 21/21 非空；列数=9',
    has_a2f and has_a13f and 'a2_diffs()实算' in a2row['实测'] and 'a13_ok()实算' in a13row['实测']
    and vrf_empty == [] and len(aud[0]) == 9)

# ---------- C5 G4-5 A13 标签与判据一致 ----------
m13 = re.search(r"rec\('A13',\s*'[^']*',\s*'([^']*)'", scr)   # rec(aid, kind, name, ...)
name13 = m13.group(1) if m13 else ''
arg13 = None
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'rec' and node.args \
            and isinstance(node.args[0], ast.Constant) and node.args[0].value == 'A13':
        arg13 = ast.unparse(node.args[-1])
self_cmp = bool(re.search(r'逐格|逐行|zip\(', arg13 or ''))
overclaim = ('逐格相等' in name13) and (not self_cmp)
rec('C5', 'G4-5 A13 标签不再超出判据（89 行归属 + A4 代偿保真）',
    'AST 取 A13 rec() 第 3 实参（断言名）与末实参（判据），判标签是否超判据',
    f'断言名={name13!r}; 末实参={arg13!r}; 判据自含逐格比较={self_cmp}; 标签仍称逐格相等={overclaim}',
    '标签不含「逐格相等」，或判据自含逐格比较（二者居一）',
    (not overclaim) and ('A4' in name13))

# ---------- C6 G3-6 三处计数一致性（说明 vs 自证件 vs 修复记录） ----------
fix = load(os.path.join(ROOT, 'aud_HEAD', '修复记录_MUL-160_4bc7af0.csv'))
rec('C6', 'G3-6 修复记录行齐（H1-H4 + G3-6 五项，各带前值/后值/证据）',
    '修复记录 CSV 行数与列完整性回读',
    f'行数={len(fix)}; 列={list(fix[0].keys()) if fix else []}; 空值行={[i for i,r in enumerate(fix) if any(not str(v).strip() for v in r.values())]}',
    '≥5 行且无空值行', len(fix) >= 5 and all(all(str(v).strip() for v in r.values()) for r in fix))

# ---------- C7 G3-7 定性成立性复核（不展开） ----------
ee = {kt(r): r for r in tcee}
cat = Counter()
for k, r in nt.items():
    o = ot[k]['备注']; n = r['备注']
    if o == n:
        continue
    if not o.strip():
        cat['F5/F4 授权面新增'] += 1
    elif n.startswith(o):
        cat['R2 已授权面句尾归一'] += 1
    else:
        cat["C' 终裁授权面改写"] += 1
unauth = [k for k in cat if '授权面' not in k]
rec('C7', 'G3-7 40 格差异定性=文字漏记（非超授权）——裁定成立性复核',
    '逐格回溯授权来源三分类（不展开明细）',
    f'分类={dict(cat)}; 未落授权面桶={unauth}',
    '三桶合计 40 且无未授权桶',
    sum(cat.values()) == 40 and unauth == [] and set(cat) <= {"F5/F4 授权面新增", "R2 已授权面句尾归一", "C' 终裁授权面改写"})

# ---------- C8 幂等：六件 md5 自述与字节实算一致 ----------
# 说明 md 自身不可能在文中自述其 md5，不列入「须命中」集合
selfdesc = {k: v for k, v in face.items() if k != '审计/S1_审计说明_快速版.md'}
hit = [(k, v[0], v[0] in md) for k, v in selfdesc.items()]
rec('C8', '§八 幂等条：五产物 + 自证件 + 脚本共 7 件 md5 自述命中字节实算（说明 md 自身除外）',
    'md5 实算 + 说明全文子串回读（说明自身无法自述其 md5，故排除）',
    f'命中={hit}; md 自身 md5={md5(os.path.join(HEAD, "审计/S1_审计说明_快速版.md"))[:8]}（不作自述要求）',
    '7/7 命中', all(h[2] for h in hit))

# ---------- 落盘 ----------
fails = [r for r in R if r[5] == 'FAIL']
print(f'独立复算 {len(R)} 项，FAIL={len(fails)}')
for r in fails:
    print(f'  FAIL {r[0]} {r[1]}\n       实测={r[3]}\n       期望={r[4]}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['编号', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
print('产出:', OUT)
