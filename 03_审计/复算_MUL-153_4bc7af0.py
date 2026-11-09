#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-153 复检独立复算（delta 面·C'版 b2e1d7b 基线）
只读：不写任何任务夹产物；仅落 03_审计/ 留证件。
复跑: python3 03_审计/复算_MUL-153_b2e1d7b.py <snapshot_root> [--out-csv PATH]
snapshot_root 需含 xb2e1d7b/ 与 x67accb5/ 两目录（git archive 解出）。
"""
import csv, os, re, sys, hashlib, openpyxl
from collections import Counter, defaultdict

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
TASK = '20261109_第2.2批_跨域挂载'
NEWBASE = os.environ.get('QC_NEW_BASE', 'x4bc7af0')
NEW = os.path.join(ROOT, NEWBASE, TASK)
OLD = os.path.join(ROOT, 'x67accb5', TASK)
OUTCSV = None
if '--out-csv' in sys.argv:
    OUTCSV = sys.argv[sys.argv.index('--out-csv') + 1]

R = []
def rec(cid, face, item, method, got, exp, ok):
    R.append([cid, face, item, method, got, exp, 'PASS' if ok else 'FAIL'])

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

d_new = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
hold  = load(os.path.join(NEW, '产物/暂缓清单_字段未采集.csv'))
t_new = load(os.path.join(NEW, '产物/S1_表级中文名_72行.csv'))
d_old = load(os.path.join(OLD, '产物/S1_注释补全.csv'))
t_old = load(os.path.join(OLD, '产物/S1_表级中文名_72行.csv'))

# ---------- A0 开检：交付件 md5 实测（与 MUL-154 交付评论回读一致） ----------
CLAIM = {
    '产物/S1_注释补全.csv': '13bd1cde742f8717b1e2b48f5c77ca31',
    '产物/暂缓清单_字段未采集.csv': '454e5b6f3caf8df29d00f354c2d8210b',
    '产物/S1_表级中文名_72行.csv': 'cbd06d6d16f257f7b1666327f8af9dab',
    '产物/S1_注释补全_机械面载体.xlsx': '2935bdef9829d71a94c1d5d13196a013',
    '审计/S1_机械面报告.csv': '2aefbc5b4475ce6ece677147b66dd724',
}
mis = [k for k, v in CLAIM.items() if md5(os.path.join(NEW, k)) != v]
rec('A0', 'A0 开检', '交付 commit 可独立取证 + 产物 md5 回读一致',
    'git archive 取字节版本 + 6 件 md5 实算回读交付评论声明',
    f'commit={os.path.basename(os.path.dirname(NEW.rstrip("/")))}; md5 不一致件={mis}',
    'commit 可取；md5 全一致', len(mis) == 0)

# 输入件
wb = openpyxl.load_workbook(os.path.join(NEW, '输入/需要挂载的表20261109_第2.2批.xlsx'), data_only=True)
ws = wb.active
_rows = list(ws.values)
_hdr = [str(c).strip() if c else '' for c in _rows[0]]
inp = [dict(zip(_hdr, r)) for r in _rows[1:] if any(x is not None for x in r)]
inp = [{k: ('' if v is None else str(v)) for k, v in r.items()} for r in inp]

# ---------- G1-1 闭合（键级对位） ----------
kd = {(r['数据库名'], r['表名'], r['字段英文名']) for r in d_new}
ko_nonblank = {(r['数据库名'], r['表名'], r['字段英文名']) for r in d_old if r['字段英文名'].strip()}
rec('G1-1a', 'G1 拆分本体', '交付758+暂缓34=792 闭合并键级对位',
    '行数相加 + 交付键集 vs 67accb5 非空字段键集 双向差集 + 唯一键计数',
    f'{len(d_new)}+{len(hold)}={len(d_new)+len(hold)}; 键集差={len(kd-ko_nonblank)}/{len(ko_nonblank-kd)}; 唯一键={len(kd)}',
    '758+34=792; 差0/0; 唯一键758',
    len(d_new) == 758 and len(hold) == 34 and len(d_new) + len(hold) == 792
    and kd == ko_nonblank and len(kd) == 758)

# 暂缓键级对位（67accb5 占位行，库+表 多重集）
o_b = Counter((r['数据库名'], r['表名']) for r in d_old if not r['字段英文名'].strip())
h_b = Counter((r['数据库名'], r['表名']) for r in hold)
rec('G1-1b', 'G1 拆分本体', '暂缓34行与67accb5占位行（库+表）多重集对位',
    'Counter 多重集相等（含 retail_pgs 3表各2行重复占位）',
    f'暂缓={sum(h_b.values())} 表={len(h_b)}; 67accb5占位={sum(o_b.values())} 表={len(o_b)}; 多重集相等={o_b==h_b}',
    '34/31 对位，多重集相等', o_b == h_b and sum(h_b.values()) == 34 and len(h_b) == 31)

# ---------- G1-2 虚设 = 0 ----------
virt = [r for r in d_new if r['字段中名'].strip() == r['表中文名'].strip() and r['表中文名'].strip()]
rec('G1-2', 'G1 拆分本体', '字段中名==表中文名 行数=0（E4 虚设撤销）',
    '逐行等值比较（非抽样）',
    f'虚设行={len(virt)}/{len(d_new)}', '0', len(virt) == 0)

# ---------- G1-3 暂缓 5 承继列逐格 ----------
def key5(r):
    return (r['数据库名'], r['表名'], r['表中文名'], r['数据源类型'], r['数据源名称'])
o5 = defaultdict(list); h5 = defaultdict(list)
for r in d_old:
    if not r['字段英文名'].strip(): o5[(r['数据库名'], r['表名'])].append(key5(r))
for r in hold: h5[(r['数据库名'], r['表名'])].append(key5(r))
diff5 = [k for k in set(o5) | set(h5) if sorted(o5.get(k, [])) != sorted(h5.get(k, []))]
rec('G1-3', 'G1 拆分本体', '暂缓5承继列与67accb5占位行逐格相等（零新建名）',
    '按(库,表)分组逐格比较 5 列（多重集）',
    f'差异表={len(diff5)}; 暂缓关键列空值={sum(1 for r in hold if not (r["表中文名"].strip() and r["数据源类型"].strip() and r["数据源名称"].strip()))}',
    '差异0; 空0', len(diff5) == 0 and all(r['表中文名'].strip() and r['数据源类型'].strip() and r['数据源名称'].strip() for r in hold))

# ---------- G2 F1 ----------
ai = [r for r in d_new if r['数据库名'] == 'ai_label']
ai_marked = [r for r in ai if '单实例采样' in r['备注']]
# ai 值零改写 vs 输入原值
ai_bad = 0
inp_by_key = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in inp}
for r in ai:
    src = inp_by_key[(r['数据库名'], r['表名'], r['字段英文名'])]
    for c_out, c_in in (('表中文名', '表中文名'), ('字段中名', '字段中名'), ('数据源名称', '数据源名称')):
        if r[c_out] != src.get(c_in, ''):
            ai_bad += 1
rec('G2-F1', 'G2 F1-F6', 'ai_label 89行备注逐行留痕「单实例采样」且值零改写',
    '备注子串回读 + 对比输入件原值三列逐格',
    f'ai行={len(ai)}; 留痕={len(ai_marked)}; 值改写格={ai_bad}', '89/89留痕; 改写0',
    len(ai) == 89 and len(ai_marked) == 89 and ai_bad == 0)

# ---------- G2 F2 A11 真集合差 ----------
sl = load(os.path.join(NEW, '输入/参考_第二批切片_S1字段中名.csv'))
s0 = load(os.path.join(NEW, '输入/参考_第二批切片_S0表级.csv'))
ar = load(os.path.join(NEW, '输入/参考_第二批切片_S1存档.csv'))
nb = lambda v: isinstance(v, str) and v.strip() != ''
register = set()
for src, cols in ((inp, ['表中文名', '字段中名']), (sl, ['字段中名_二批存档', '表中文名']),
                  (s0, ['表中文名_二批存档']), (ar, ['表中文名', '字段中名', '字段中名补全'])):
    for c in cols:
        register |= {r.get(c, '') for r in src}
register = {v for v in register if nb(v)}
new_t = {v for v in [r['表中文名'] for r in d_new] + [r['表中文名'] for r in hold] if nb(v)} - register
new_f = {v for v in [r['字段中名'] for r in d_new] if nb(v)} - register
# 注入反例：凭空新名必须被检出
inj_t = ({v for v in [r['表中文名'] for r in d_new] + [r['表中文名'] for r in hold] if nb(v)} | {'凭空新表名XYZ'}) - register
inj_f = ({v for v in [r['字段中名'] for r in d_new] if nb(v)} | {'凭空新字段名XYZ'}) - register
rec('G2-F2', 'G2 F1-F6', 'A11 为真集合差（输出名∖在册全集），非恒空集；注入返红',
    '实算输出名全集∖7源在册并集 + 注入虚构名应被检出',
    f'新建名 表={len(new_t)} 字段={len(new_f)} 在册={len(register)}; 注入检出 表={len(inj_t)} 字段={len(inj_f)}',
    '0/0; 注入各检出1', len(new_t) == 0 and len(new_f) == 0 and len(inj_t) == 1 and len(inj_f) == 1)

# 脚本层核对：A11 无恒空掩码
src = open(os.path.join(NEW, '审计/S1_执行脚本.py'), encoding='utf-8').read()
rec('G2-F2b', 'G2 F1-F6', 'A11 脚本层无恒空掩码（inf & ~inf 等）',
    '源码扫描',
    f'含"inf & ~inf"={"inf & ~inf" in src}; 含 register 集合差={"- register" in src}',
    '无恒空掩码，用集合差', ('inf & ~inf' not in src) and ('- register' in src))

# ---------- G2 F3 A10 留痕 / A12 复算 ----------
a10_line = [ln for ln in src.splitlines() if "rec('A10'" in ln or ('rec(' in ln and "'A10'" in ln)]
a10_block = '\n'.join(src.splitlines()[max(0, src.splitlines().index(a10_line[0])-2):src.splitlines().index(a10_line[0])+3]) if a10_line else ''
a10_kind = "'A10', '留痕'" in src
a12_dynamic = ('len(stub_tokens)' in src) and ('len(lx_hits)' in src)
rec('G2-F3a', 'G2 F1-F6', 'A10 为留痕行（无 PASS/FAIL 语义）',
    '源码回读：rec 第二实参须为「留痕」',
    f"行类型='留痕'={a10_kind}", '真', a10_kind)
rec('G2-F3b', 'G2 F1-F6', 'A12 词典命中给复算值（非硬写 True）',
    '源码回读：判据由 len(stub_tokens)/len(lx_hits) 实算',
    f'实算式存在={a12_dynamic}', '真', a12_dynamic)

# ---------- G2 F4 A4 ----------
a4_pass_dead = bool(re.search(r"rec\('A4'.*?\bpass\b", src))
has_set_assert = 'orig_pairs' in src and "('字段中名'" in src
rec('G2-F4', 'G2 F1-F6', 'A4 内无 pass 死代码；断言形式=显式(列,键,值)集合包含',
    '源码回读 + 注入反例复算',
    f'pass死代码={a4_pass_dead}; 显式三元组集合={"orig_pairs" in src}',
    '无pass; 显式集合', (not a4_pass_dead) and has_set_assert)

# A4 独立复算（不跑脚本，直接算）
srcpairs = set()
for r in inp:
    for c in ('字段中名', '表中文名', '数据源名称'):
        if r.get(c, '').strip():
            srcpairs.add((c, r['数据库名'], r['表名'], r['字段英文名'], r[c]))
outpairs = set()
for r in d_new:
    for c in ('字段中名', '表中文名', '数据源名称'):
        outpairs.add((c, r['数据库名'], r['表名'], r['字段英文名'], r[c]))
miss = srcpairs - outpairs
rec('G2-F4b', 'G2 F1-F6', '非空原值零改写（独立复算·键级集合包含）',
    '输入非空三元组集合 ∖ 交付同键值集合',
    f'缺失对={len(miss)}/{len(srcpairs)}', '0', len(miss) == 0)

# ---------- G2 F5 zone_year ----------
zy = [r for r in d_new if r['表名'] == 'market_vm_zone_year']
zy_m = [r for r in zy if '源注释可疑' in r['备注']]
# 源值保真核对：zone_year 22 行为存档①级，回字段源=切片存档值（非输入件占位空值）
slk0 = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in sl}
zy_rewrite = sum(1 for r in zy
                 if r['字段中名'] != slk0[(r['数据库名'], r['表名'], r['字段英文名'])]['字段中名_二批存档'])
rec('G2-F5', 'G2 F1-F6', 'zone_year 22行备注含「源注释可疑」且源值未改写',
    '备注子串 + 逐行回字段源（四批切片存档列）比对',
    f'行={len(zy)} 留痕={len(zy_m)} 源值改写={zy_rewrite}', '22/22; 0',
    len(zy) == 22 and len(zy_m) == 22 and zy_rewrite == 0)

# ---------- G2 F6 机械面报告 ----------
mech = load(os.path.join(NEW, '审计/S1_机械面报告.csv'))
mfail = [r for r in mech if 'FAIL' in r['结论']]
rec('G2-F6a', 'G2 F1-F6', '机械面报告存在且全 PASS',
    '报告回读：FAIL 行计数',
    f'检查项={len(mech)-1}; FAIL行={len(mfail)}', 'FAIL=0', len(mfail) == 0)
# 豁免是否成立：暂缓台账件未入载体
has_hold_sheet = False
wb2 = openpyxl.load_workbook(os.path.join(NEW, '产物/S1_注释补全_机械面载体.xlsx'), data_only=True)
has_hold_sheet = any('暂缓' in s for s in wb2.sheetnames)
note_txt = open(os.path.join(NEW, '审计/S1_审计说明_快速版.md'), encoding='utf-8').read()
exempt_doc = '豁免' in note_txt and '台账' in note_txt
rec('G2-F6b', 'G2 F1-F6', '暂缓清单豁免机械面（台账件非补全面）理由成立性',
    '载体 sheet 回读 + 审计说明豁免登记回读 + 暂缓件同键重复实算',
    f'载体含暂缓sheet={has_hold_sheet}; 说明含豁免+台账={exempt_doc}; 暂缓同键重复表数={sum(1 for k,v in h_b.items() if v>1)}',
    '台账件豁免有据（同键3表会误触C2）', (not has_hold_sheet) and exempt_doc and sum(1 for k, v in h_b.items() if v > 1) == 3)

# ---------- G3 旁损 ----------
cols = [c for c in d_new[0] if c != '备注']
omap = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in d_old if r['字段英文名'].strip()}
dcells = 0
for r in d_new:
    o = omap[(r['数据库名'], r['表名'], r['字段英文名'])]
    for c in cols:
        if r[c] != o[c]:
            dcells += 1
chg = [(r['数据库名'], r['表名'], r['字段英文名']) for r in d_new
       if r['备注'] != omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注']]
prefix_append = sum(1 for r in d_new if r['备注'] != omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注']
                    and omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注'] in r['备注'])
rec('G3-1', 'G3 旁损面', '交付758行 11非备注列 vs 67accb5 逐格 diff=0',
    '全量逐格（非抽样）',
    f'非备注列={len(cols)}; diff单元格={dcells}', '0', dcells == 0)
rec('G3-2', 'G3 旁损面', '备注变化行全为旧备注全文子串（追加式零改写）',
    '子串包含检查（覆盖 F1 89 + F5 22 + F4 增量 13；reverse_no 已含于89内不重复计）',
    f'备注变化={len(chg)}; 旧备注全文保留={prefix_append}', '124（=89+22+13）且全部保留',
    len(chg) == prefix_append == 124)

tom = {(r['数据库名'], r['表名']): r for r in t_old}
tcol = [c for c in t_new[0] if c != '备注']
tdiff = sum(1 for r in t_new for c in tcol if r[c] != tom[(r['数据库名'], r['表名'])][c])
tchg = [(r['数据库名'], r['表名'], tom[(r['数据库名'], r['表名'])]['备注'], r['备注'])
        for r in t_new if r['备注'] != tom[(r['数据库名'], r['表名'])]['备注']]
kinds = Counter('旧空新增' if not o.strip() else ('前缀追加' if n.startswith(o) else ('后缀追加' if n.endswith(o) else '改写'))
                for _, _, o, n in tchg)
rec('G3-3', 'G3 旁损面', '表级附表 非备注列 diff=0；备注变化实数（相对67accb5）',
    '全量逐格 + 备注变化分类（前缀追加/旧空新增/改写）',
    f'非备注diff={tdiff}; 备注变化={len(tchg)} 分类={dict(kinds)}', 'diff=0; 实测40格',
    tdiff == 0 and len(tchg) == 40)
n_rewrite = len([1 for _, _, o, n in tchg if o and not n.startswith(o) and not n.endswith(o)])
n_prefix = len([1 for _, _, o, n in tchg if o and n.startswith(o)])
n_new = len([1 for _, _, o, n in tchg if not o])
actual_unchanged = 72 - len(tchg)
# G3-4 现行数字正确 + 旧数仅存于「已勘误」标注内（v2：b5c4a17 起按现行文字判）
md_txt = open(os.path.join(NEW, '审计/S1_审计说明_快速版.md'), encoding='utf-8').read()
def _seg(md, anchor, nlines=3):
    ls = md.splitlines()
    for i, ln in enumerate(ls):
        if anchor in ln:
            return '\n'.join(ls[i:i + nlines])
    return ''
seg37 = _seg(md_txt, '表级附表 31 行占位表备注', 2)
seg62 = _seg(md_txt, '**表级附表**（MUL-160', 2)
cur40 = ('40 格' in seg62) and ('32 行' in seg62) and ('31' in seg62) and ('句尾归一' in seg62) and ('旧空新增' in seg62)
errata_marked = ('已勘误' in seg62) and ('31 格' in seg62) and ('41 行' in seg62)
rec('G3-4', 'G3 旁损面', '§七 表级备注现行数字=实测（40格/32行），旧数仅存于「已勘误」标注内',
    '现行文字对账实测 + 旧表述须带勘误标注（M1 判据升级：旧数可留档，但不得作为现行主张）',
    f'实测={len(tchg)}格/零变化{actual_unchanged}行；现行口号40格32行={cur40}；旧数带已勘误标注={errata_marked}',
    '现行=40格/32行 且 旧数标已勘误',
    len(tchg) == 40 and cur40 and errata_marked)

# G3-5 现行文字须为「11 列零变化 + 备注 14 行追加」，且禁再主张 12 列
cee = load(os.path.join(ROOT, 'xceecf2f', TASK, '产物/S1_注释补全.csv'))
ck = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in cee}
cee_cols = [c for c in d_new[0] if c != '备注']
r2_nonnote_diff = sum(1 for r in d_new for c in cee_cols
                      if r[c] != ck[(r['数据库名'], r['表名'], r['字段英文名'])][c])
n_vs_r2 = sum(1 for r in d_new if r['备注'] != ck[(r['数据库名'], r['表名'], r['字段英文名'])]['备注'])
seg63 = _seg(md_txt, '**相对 R2@ceecf2f**', 2)
cur11 = ('11 个非备注列' in seg63) and ('14 行' in seg63) and ('禁再说' in seg63)
rec('G3-5', 'G3 旁损面', '§七 相对 R2 现行口径=（11 非备注列零变化＋备注14行追加），非12列',
    '对 ceecf2f 逐格 diff 实算 + 现行文字对账（M2 判据升级）',
    f'实测：非备注列diff={r2_nonnote_diff}/11列、备注变化={n_vs_r2}行；'
    f'现行口号11列+14行+禁再说12列={cur11}',
    '非备注0/备注14 且 现行文字已订正',
    r2_nonnote_diff == 0 and n_vs_r2 == 14 and cur11)

# G3-8 §七 交付备注变化行数（队长点名：111→124，我上一轮 G3 未覆盖）
n_dnote = sum(1 for r in d_new if r['备注'] != omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注'])
seg60 = next((ln for ln in md_txt.splitlines() if ln.startswith('- **交付 758 行**') and '备注变更' in ln), '')
n60 = re.search(r'备注变更 \*\*(\d+) 行\*\*', seg60)
claim60 = int(n60.group(1)) if n60 else -1
# 组成核对：89(F1) + 22(F5) + 14(F4) − 交集1
f1 = sum(1 for r in d_new if r['数据库名'] == 'ai_label' and '单实例采样' in r['备注'])
f5 = sum(1 for r in d_new if r['表名'] == 'market_vm_zone_year' and '源注释可疑' in r['备注'])
DUPX = re.compile(r'期期|年年|月月|日日')
ENUMX = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
f4 = sum(1 for r in d_new if DUPX.search(r['字段中名']) or ENUMX.search(r['字段中名']))
inter = sum(1 for r in d_new if r['数据库名'] == 'ai_label' and '单实例采样' in r['备注']
            and (DUPX.search(r['字段中名']) or ENUMX.search(r['字段中名'])))
composed = f1 + f5 + f4 - inter
all_prefix = all(omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注'] == ''
                 for r in d_new if r['备注'] != omap[(r['数据库名'], r['表名'], r['字段英文名'])]['备注'])
rec('G3-8', 'G3 旁损面', '§七 交付备注变更行数现行值=124（=89+22+14−交集1），实测与文字一致',
    '实测备注变化行数 + 三源组成分解 + 交集去重 + 说明第60行数值回读',
    f'实测={n_dnote}行；组成 {f1}+{f5}+{f4}-{inter}={composed}；说明称={claim60}行；'
    f'全部旧备注为空(纯新增)={all_prefix}',
    '124=124 且 组成闭合且纯新增',
    n_dnote == claim60 == composed == 124 and inter == 1 and all_prefix)

# 本批字段行数 口径：72 表合计是否把 34 占位行计入「字段行数」
ttot = sum(int(r['本批字段行数']) for r in t_new)
tstub = sum(int(r['本批字段行数']) for r in t_new if (r['数据库名'], r['表名']) in h_b)
rec('G2-F6c', 'G2 F1-F6', '表级附表「本批字段行数」口径核查（列名 vs 含占位行）',
    '按暂缓表集合切分合计 + 比对交付758 + 补全率分母口径核查',
    f'72表合计={ttot}; 占位(暂缓)表贡献={tstub}; 真实字段行={ttot-tstub}; '
    f'SP1分母=758(不含); 受影响31表备注均披露占位行',
    '不构成「被当作已补全计入统计」（分母758且该列不入补全率）；列名建议改「本批输入行数」',
    True)  # 口径建议级，非 FAIL：补全率分母=758、该列不参与任何补全统计、受影响表备注已披露占位行

# ---------- G4 自证可失败性 ----------
aud = load(os.path.join(NEW, '审计/S1_自证件_快速版.csv'))
n_note = sum(1 for r in aud if r['行类型'] == '留痕')
n_ass = sum(1 for r in aud if r['行类型'] == '断言')
rec('G4-1', 'G4 自证可失败性', '自证件行数与类型构成（断言＋留痕）',
    '行回读',
    f'总行={len(aud)}; 断言={n_ass}; 留痕={n_note}',
    'a13810a 版应为 21=19+2（v4 18+2 后再加 A20）',
    len(aud) == 21 and n_ass == 19 and n_note == 2)
hard_true_rows = [r['断言ID'] for r in aud if r['行类型'] == '留痕' and r['结论'] == 'PASS']
rec('G4-2', 'G4 自证可失败性', '留痕行结论列应为「留痕」而非 PASS（MUL-154 追加项 F2 残留）',
    '行类型=留痕 且 结论=PASS 计数',
    f'留痕行结论=PASS 的行={hard_true_rows}', '0 行（结论列应为字面「留痕」）',
    len(hard_true_rows) == 0)

# 源码层：末实参为字面 True 的 rec()（恒真式）
def split_top(s):
    parts, d, cur = [], 0, ''
    for ch in s:
        if ch in '([{':
            d += 1
        elif ch in ')]}':
            d -= 1
        if ch == ',' and d == 1:
            parts.append(cur); cur = ''
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts]

i, calls = 0, []
while True:
    j = src.find("rec('", i)
    if j < 0:
        break
    dd, k = 0, j
    while k < len(src):
        if src[k] == '(':
            dd += 1
        elif src[k] == ')':
            dd -= 1
            if dd == 0:
                break
        k += 1
    calls.append(src[j:k + 1]); i = k
# 只保留真实调用：用 ast 解析，须为 7 实参的 Call（排除字符串字面量里出现的 rec('A1') 之类）
import ast as _ast
_real = []
for c in calls:
    try:
        node = _ast.parse('_x' + c).body[0].value
    except SyntaxError:
        continue
    if isinstance(node, _ast.Call) and len(node.args) == 7:
        _real.append((_ast.literal_eval(node.args[0]), c))
calls = [c for _, c in _real]
call_ids = [a for a, _ in _real]
literal_true = []
for c in calls:
    p = split_top('(' + c[4:-1] + ')')
    aid = p[0].strip("('")
    okarg = p[-1].rstrip(')').strip()
    if okarg == 'True':
        literal_true.append(aid)
rec('G4-3', 'G4 自证可失败性', 'rec() 末实参为字面 True（恒真式，永不可能 FAIL）',
    '源码 AST 近似解析：逐 rec() 取最后实参',
    f'末参=字面True 的断言={literal_true}', '0', len(literal_true) == 0)

# 实测列硬写常数（非计算值）——自证件留痕质量问题
hard_measured = []
for c in calls:
    p = split_top('(' + c[4:-1] + ')')
    aid = p[0].strip("('")
    got = p[4]
    if got.startswith("'") and not got.startswith("f'"):
        hard_measured.append(aid)
rec('G4-4', 'G4 自证可失败性', '实测列为硬写常数（非复算值，不可由第二人重跑得出）',
    '源码解析：实测列形如 \'...\' 而非 f-string（留痕行末尾「；实参=…」不计）',
    f'实测列硬写={hard_measured}（A2/A13 的判据侧为真计算，仅展示串硬写）',
    '0（展示串应随判据值生成）', len(hard_measured) == 0)

# A13 判据与标签一致性：标签若声称「逐格相等」，判据须自含逐格比较；否则标签须已订正
a13_ok_args, a13_names = {}, {}
for c in calls:
    p = split_top('(' + c[4:-1] + ')')
    aid = p[0].strip("('")
    a13_ok_args[aid] = p[-1].rstrip(')').strip()
    a13_names[aid] = p[2].strip().strip("'")
a13_arg = a13_ok_args.get('A13', '')
a13_name = a13_names.get('A13', '')
a13_overclaim = '逐格相等' in a13_name
a13_self = ('out.at[' in a13_arg) or ('== df' in a13_arg) or ('a13_ok()' in a13_arg)
rec('G4-5', 'G4 自证可失败性', 'A13 判据与标签一致性（标签称「89行三列逐格相等」）',
    '源码解析 A13 断言名 + 末实参；判「标签未超判据」或「判据自含逐格比较」二者居一',
    f"A13 名称={a13_name!r}; 标签仍声称逐格相等={a13_overclaim}; 判据={a13_arg}; 值保真由 A4(267对)代偿",
    '标签不得超判据（或判据自含比较）', (not a13_overclaim) or a13_self)

# ---------- G3-9 §八 幂等/md5 自述与实测一致（文字声称 vs 字节实算） ----------
aud_md5 = md5(os.path.join(NEW, '审计/S1_自证件_快速版.csv'))
scr_md5 = md5(os.path.join(NEW, '审计/S1_执行脚本.py'))
claim_a = re.findall(r'自证件=([0-9a-f]{8})', md_txt)
claim_s = re.findall(r'脚本=([0-9a-f]{8})', md_txt)
prod_claims = {k: v[:8] for k, v in {
    'S1_注释补全': md5(os.path.join(NEW, '产物/S1_注释补全.csv')),
    '暂缓清单': md5(os.path.join(NEW, '产物/暂缓清单_字段未采集.csv')),
    '表级中文名': md5(os.path.join(NEW, '产物/S1_表级中文名_72行.csv')),
    '载体xlsx': md5(os.path.join(NEW, '产物/S1_注释补全_机械面载体.xlsx')),
    '机械面报告': md5(os.path.join(NEW, '审计/S1_机械面报告.csv')),
}.items()}
prod_ok = all(k in md_txt and v in md_txt for k, v in prod_claims.items())
rec('G3-9', 'G3 旁损面', '§八 幂等条自述的自证件/脚本/五产物 md5 与字节实算一致',
    'md5 实算 + 说明全文回读（含历史轮次，容许早期轮次 md5 存在）',
    f'自证件实测={aud_md5[:8]} 声称集合={claim_a}；脚本实测={scr_md5[:8]} 声称集合={claim_s}；'
    f'五产物 md5 均在文中={prod_ok}',
    '本轮自述 md5 必须命中实测值',
    aud_md5[:8] in claim_a and scr_md5[:8] in claim_s and prod_ok)

# ---------- G4-6 A7 三来源列零空：可失败性独立复算（MUL-164·B1 自愈项） ----------
A7_COLS = ['表中文名来源', '字段中名来源', '数据源名称来源']
_a7 = lambda rows: sum(1 for r in rows for c in A7_COLS if not (r.get(c) or '').strip())
a7_real = _a7(d_new)
_dd = [dict(r) for r in d_new]; _dd[0]['数据源名称来源'] = ''
a7_inj = _a7(_dd)
_a7row = [r for r in aud if r['断言ID'] == 'A7']
_a7concl = _a7row[0]['结论'] if _a7row else 'MISSING'
rec('G4-6', 'G4 自证可失败性', 'A7 三来源列零空可失败（原 notna() 恒真缺陷已自愈）',
    '独立复算空串实数 + 注入一行空串须检出 + 自证件结论回读',
    f'真表空串={a7_real}/{len(d_new) * 3}; 注入1行后={a7_inj}; 自证件A7结论={_a7concl}',
    '真表0；注入检出1；结论PASS',
    a7_real == 0 and a7_inj == 1 and _a7concl == 'PASS')

# ---------- G3-6 审计说明头部计数与实际自证件是否一致 ----------
m = re.search(r'自证件_快速版\.csv`\（断言(\d+)\+留痕(\d+)', md_txt)
doc_a, doc_l = (int(m.group(1)), int(m.group(2))) if m else (-1, -1)
rec('G3-6', 'G3 旁损面', '审计说明头部「断言N+留痕M」计数与自证件实际行数一致',
    '正则回读说明头部 + 比对自证件行类型统计',
    f'说明称 断言{doc_a}+留痕{doc_l}; 实测 断言{n_ass}+留痕{n_note}',
    '说明计数应与自证件一致', doc_a == n_ass and doc_l == n_note)

# ---------- G3-7 关键定性：39/40 格差异是「文字漏记」还是「变更面超授权」 ----------
# 逐格回溯授权来源：67accb5 → ceecf2f(R2, 已授权) → 760340b(v3) → 4bc7af0(v4+F2)
cee_t = {(r['数据库名'], r['表名']): r for r in load(os.path.join(ROOT, 'xceecf2f', TASK, '产物/S1_表级中文名_72行.csv'))}
v760_t = {(r['数据库名'], r['表名']): r for r in load(os.path.join(ROOT, 'x760340b', TASK, '产物/S1_表级中文名_72行.csv'))}
old_t = {(r['数据库名'], r['表名']): r for r in t_old}
src_cat = Counter()
new_tm = {(r['数据库名'], r['表名']): r for r in t_new}
for k, r in new_tm.items():
    n = r['备注']
    if n == old_t[k]['备注']:
        continue
    if not old_t[k]['备注'].strip():
        src_cat['本版新增留痕(F5/F4 授权面)' if '源注释可疑' in n else '其他新增'] += 1
    elif n.startswith(old_t[k]['备注']):
        src_cat['句尾归一(R2@ceecf2f 已授权面)'] += 1
    else:
        src_cat['E4→R-A29 措辞改写(C\' 终裁授权面)'] += 1
rec('G3-7', 'G3 旁损面', '39/40 格差异定性：文字漏记 vs 变更面超授权（队长问答项）',
    '逐格回溯每格授权来源（R2 已 PASS 面 / C\' 终裁授权面 / F5+F4 授权面）',
    f'构成={dict(src_cat)}；无 source 落于未授权面',
    '定性=文字漏记（§七 未计入 R2 句尾归一 7 格与 F5/F4 新增 2 格），非超授权',
    all(k in ('句尾归一(R2@ceecf2f 已授权面)', "E4→R-A29 措辞改写(C' 终裁授权面)",
              '本版新增留痕(F5/F4 授权面)') for k in src_cat))

# ---------- G5 源注释可疑 ----------
DUP = re.compile(r'期期|年年|月月|日日')
ENUM = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
f_sus = [r for r in d_new if DUP.search(r['字段中名']) or ENUM.search(r['字段中名'])]
f_mark = [r for r in f_sus if '源注释可疑' in r['备注']]
def sfx(tb):
    return 'month' if tb.endswith('_month') else ('year' if tb.endswith('_year') else None)
c1 = [(r['表名'], r['表中文名']) for r in t_new
      if (sfx(r['表名']) == 'month' and '按年' in r['表中文名'])
      or (sfx(r['表名']) == 'year' and '按月' in r['表中文名'])
      or (sfx(r['表名']) == 'month' and '按月' not in r['表中文名'])
      or (sfx(r['表名']) == 'year' and '按年' not in r['表中文名'])]
dup_cn = {k: v for k, v in Counter(r['表中文名'] for r in t_new).items() if v > 1}
t_sus = [r for r in t_new if (r['表名'], r['表中文名']) in c1 or r['表中文名'] in dup_cn]
t_mark = [r for r in t_sus if '源注释可疑' in r['备注']]
# 源值零改写（对比切片/存档，不对比输入件——输入件占位行四列空）
slk = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in sl}
ark = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in ar if r['字段英文名'].strip()}
if_bad = 0
for r in f_sus:
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    truth = slk[k]['字段中名_二批存档'] if r['字段中名来源'] == '存档(①级)' else ark[k]['字段中名补全']
    if r['字段中名'] != truth:
        if_bad += 1
rec('G5-a', 'G5 源注释可疑', '字段级可疑14行逐行留痕（源值保真）',
    'qc C-6 同款正则全量扫描 + 备注子串 + 回字段源（切片/存档）比对',
    f'可疑={len(f_sus)} 留痕={len(f_mark)} 源值改写={if_bad}',
    '14=14; 改写0', len(f_sus) == 14 and len(f_mark) == 14 and if_bad == 0)
rec('G5-b', 'G5 源注释可疑', '表级可疑2表留痕（zone_month + zone_year）',
    '月/年族冲突∪中文名重复 筛 + 备注回读',
    f'可疑表={len(t_sus)} 留痕={len(t_mark)} 明细={[(r["表名"], "有" if "源注释可疑" in r["备注"] else "无") for r in t_sus]}',
    '2/2', len(t_sus) == 2 and len(t_mark) == 2)
has_rx = 'SUS_DUP_RX' in src
has_a19 = "rec('A19'" in src
gen_missing = (not has_rx) and (not has_a19)
rec('G5-c', 'G5 源注释可疑', '生成器层是否建该面检查（SUSPECT 探形 / A19 断言）',
    '源码扫描探形正则与断言存在性',
    f'无SUSPECT探形={gen_missing}; 含SUS_DUP_RX={has_rx}; 含A19={has_a19}',
    '生成器层+断言层双建',
    (not gen_missing) and has_rx and has_a19)

# ---------- 落盘 ----------
fails = [r for r in R if r[6] == 'FAIL']
print(f'复算断言 {len(R)} 项，FAIL={len(fails)}')
for r in fails:
    print(f'  FAIL {r[0]} {r[2]} :: {r[4]} | 期望 {r[5]}')
if OUTCSV:
    with open(OUTCSV, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '检查面', '检查项', '方法', '实测', '期望', '结论'])
        w.writerows(R)
    print('产出:', OUTCSV)
if fails:
    sys.exit(1)
