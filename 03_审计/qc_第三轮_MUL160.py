# -*- coding: utf-8 -*-
"""MUL-160 终检·第三轮独立复算：补齐原 31 项中尚未由本席独立重算的判据
（G1-1b / G1-3 / G2-F2b / G2-F3a / G2-F3b / G2-F4 / G2-F6b / G2-F6c /
  G3-1 / G3-2 / G3-3 / G4-3 / G5-c）
一律自行实现判据，不读取 03_审计/复算_MUL-153_4bc7af0.py 的结论列。
"""
import csv, os, sys, ast, re
from collections import Counter, defaultdict

ROOT = sys.argv[1]
TASK = '20261109_第2.2批_跨域挂载'
NEW = os.path.join(ROOT, 'xHEAD', TASK)
B67 = os.path.join(ROOT, 'x67accb5', TASK)
R = []

def rec(cid, item, method, got, exp, ok):
    R.append([cid, item, method, got, exp, 'PASS' if ok else 'FAIL'])

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

d = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
hold = load(os.path.join(NEW, '产物/暂缓清单_字段未采集.csv'))
t = load(os.path.join(NEW, '产物/S1_表级中文名_72行.csv'))
d67 = load(os.path.join(B67, '产物/S1_注释补全.csv'))
t67 = load(os.path.join(B67, '产物/S1_表级中文名_72行.csv'))
mr = load(os.path.join(NEW, '审计/S1_机械面报告.csv'))
md = open(os.path.join(NEW, '审计/S1_审计说明_快速版.md'), encoding='utf-8').read()
src = open(os.path.join(NEW, '审计/S1_执行脚本.py'), encoding='utf-8').read()

kf = lambda r: (r['数据库名'], r['表名'], r['字段英文名'])
kt = lambda r: (r['数据库名'], r['表名'])

# ---- G1-1b 暂缓 34 行 vs 67accb5 占位行 (库+表) 多重集 ----
o_b = Counter((r['数据库名'], r['表名']) for r in d67 if not r['字段英文名'].strip())
h_b = Counter((r['数据库名'], r['表名']) for r in hold)
rec('G1-1b', '暂缓 34 行与 67accb5 占位行（库+表）多重集对位（含 retail_pgs 重复占位）',
    'Counter 多重集相等（独立实现）',
    f'暂缓={sum(h_b.values())} 表={len(h_b)}; 67accb5占位={sum(o_b.values())} 表={len(o_b)}; 相等={o_b==h_b}',
    '34 行 / 31 表，多重集相等',
    o_b == h_b and sum(h_b.values()) == 34 and len(h_b) == 31)

# ---- G1-3 暂缓 5 承继列与占位行逐格相等 ----
cols5 = ['表中文名', '数据源类型', '数据源名称']
o5 = defaultdict(list)
for r in d67:
    if not r['字段英文名'].strip():
        o5[(r['数据库名'], r['表名'])].append(tuple(r[c] for c in cols5))
h5 = defaultdict(list)
for r in hold:
    h5[(r['数据库名'], r['表名'])].append(tuple(r[c] for c in cols5))
diff = [k for k in set(o5) | set(h5) if sorted(o5.get(k, [])) != sorted(h5.get(k, []))]
rec('G1-3', '暂缓行 3 承继列（表中文名/数据源类型/数据源名称）与 67accb5 占位行逐格相等',
    '按(库,表)分组多重集逐格比较（独立实现）',
    f'差异表={len(diff)}; 暂缓关键列空值={sum(1 for r in hold if not all(r[c].strip() for c in cols5))}',
    '差异 0；关键列空 0', len(diff) == 0 and all(all(r[c].strip() for c in cols5) for r in hold))

# ---- G2-F2b A11 脚本层无恒空掩码 ----
has_mask = bool(re.search(r'inf\s*&\s*~inf|\.intersection\(\s*$', src))
has_setdiff = ('- register' in src) or ('∖' in src) or (re.search(r'set\([^)]*\)\s*-\s*', src) is not None)
rec('G2-F2b', 'A11 脚本层无恒空掩码（inf & ~inf 等），用真集合差',
    '源码正则扫描（独立实现）',
    f'含恒空掩码={has_mask}; 含集合差形态={has_setdiff}',
    '无恒空掩码 且 用集合差', (not has_mask) and has_setdiff)

# ---- G2-F3a A10 为留痕行 ----
tree = ast.parse(src)
a10 = []
for n in ast.walk(tree):
    if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'rec' and n.args:
        a = n.args[0]
        if isinstance(a, ast.Constant) and a.value == 'A10':
            a10.append(ast.unparse(n.args[1]) if len(n.args) > 1 else '')
rec('G2-F3a', 'A10 为留痕行（rec 第二实参=「留痕」，无 PASS/FAIL 语义）',
    'AST 取 A10 的 rec() 第二实参',
    f'A10 第二实参={a10}', '=留痕', a10 == ["'留痕'"])

# ---- G2-F3b A12 词典命中给复算值 ----
has_a12_calc = bool(re.search(r"len\(\s*stub_tokens\s*\)|len\(\s*lx_hits\s*\)", src))
rec('G2-F3b', 'A12 判据由 len(stub_tokens)/len(lx_hits) 实算（非硬写 True）',
    '源码正则（独立实现）',
    f'含实算式={has_a12_calc}', '含 len(stub_tokens)/len(lx_hits) 实算式', has_a12_calc)

# ---- G2-F4 A4 无 pass 死代码 + 显式三元组集合包含 ----
seg = src[src.find("rec('A4'"):]
seg = seg[:seg.find('\n\n', seg.find('rec('))] if 'rec(' in seg else seg
a4_block = src[max(0, src.find("def orig_pairs")):src.find("rec('A4'") + 200]
has_pass = bool(re.search(r'^\s*pass\s*$', a4_block, re.M))
has_trip = ('(c, k, v)' in src) or ('for c, v in' in src) or ('pairs' in src)
rec('G2-F4', 'A4 内无 pass 死代码；断言为显式 (列,键,值) 集合包含',
    '源码片段扫描（独立实现）',
    f'含 pass 死代码={has_pass}; 含显式列键值对构造={has_trip}',
    '无 pass；显式三元组集合', (not has_pass) and has_trip)

# ---- G2-F6a 机械面报告存在且全 PASS ----
fails = [r for r in mr if 'FAIL' in str(r.get('结论', ''))]
real_items = [r for r in mr if r['sheet'] != 'TOTAL']
rec('G2-F6a', '机械面报告存在、检查项 8 条（TOTAL 汇总行除外）且 FAIL 行=0',
    '报告回读逐行结论（独立实现；TOTAL 为汇总行不计入检查项）',
    f'明细检查项={len(real_items)}（另含 TOTAL 汇总行 {len(mr)-len(real_items)}）; FAIL 行={len(fails)}; '
    f'结论取值={sorted({r["结论"].strip() for r in mr})}',
    '检查项=8；FAIL=0', len(real_items) == 8 and len(fails) == 0)

# ---- G2-F6b 暂缓清单豁免机械面：载体无暂缓 sheet + 说明有豁免登记 + 同键重复 3 表 ----
import openpyxl
wbx = openpyxl.load_workbook(os.path.join(NEW, '产物/S1_注释补全_机械面载体.xlsx'), read_only=True)
sheets = wbx.sheetnames
exempt_doc = ('豁免' in md) and ('台账' in md)
dupkeys = [k for k, v in Counter((r['数据库名'], r['表名']) for r in hold).items() if v > 1]
rec('G2-F6b', '暂缓清单豁免机械面理由成立（台账件；同键重复 3 表会误触 C2）',
    '载体 sheet 名回读 + 说明豁免登记回读 + 暂缓同键重复实算',
    f'载体 sheets={sheets}（不含暂缓={not any("暂缓" in s for s in sheets)}）; 说明含豁免+台账={exempt_doc}; 暂缓同键重复表数={len(dupkeys)}',
    '不含暂缓 sheet；说明已登记；同键重复 3 表',
    (not any('暂缓' in s for s in sheets)) and exempt_doc and len(dupkeys) == 3)

# ---- G2-F6c 表级「本批字段行数」口径 ----
tot = sum(int(r['本批字段行数']) for r in t)
stub_tables = {kt(r) for r in hold}
stub_rows = sum(int(r['本批字段行数']) for r in t if kt(r) in stub_tables)
rec('G2-F6c', '表级「本批字段行数」72 表合计 792 含 34 占位行；补全率分母仍 758',
    '按暂缓表集合切分合计 + 对比交付 758',
    f'72表合计={tot}; 占位表贡献={stub_rows}; 真实字段行={tot-stub_rows}',
    '792 / 34 / 758 且 SP1 分母=758',
    tot == 792 and stub_rows == 34 and (tot - stub_rows) == 758 and len(d) == 758)

# ---- G3-1 交付 11 非备注列 vs 67accb5 逐格 diff=0 ----
o67 = {kf(r): r for r in d67}
cols11 = [c for c in d[0].keys() if c != '备注']
nd = sum(1 for r in d for c in cols11 if o67[kf(r)][c] != r[c])
rec('G3-1', '交付 758 行 11 非备注列对 67accb5 逐格 diff=0（全量非抽样）',
    '按键 join 全量逐格（独立实现）',
    f'非备注列数={len(cols11)}; diff 格={nd}', '11 列；0 格', len(cols11) == 11 and nd == 0)

# ---- G3-2 备注变化全为旧备注全文子串 ----
note_chg = [r for r in d if o67[kf(r)]['备注'] != r['备注']]
kept = [r for r in note_chg if o67[kf(r)]['备注'].strip() and o67[kf(r)]['备注'] in r['备注']]
nonblank_old = [r for r in note_chg if o67[kf(r)]['备注'].strip()]
rec('G3-2', '备注变��行中旧备注非空者全部为全文子串（追加式零改写）',
    '子串包含检查（独立实现）',
    f'备注变化={len(note_chg)}; 旧文非空={len(nonblank_old)}; 全文保留={len(kept)}',
    '旧文非空行 100% 保留', len(kept) == len(nonblank_old))

# ---- G3-3 表级非备注列 diff=0 + 备注变化 40 格分类 ----
ot = {kt(r): r for r in t67}
cols_t = [c for c in t[0].keys() if c != '备注']
nt_d = sum(1 for r in t for c in cols_t if ot[kt(r)][c] != r[c])
cat = Counter()
for r in t:
    o, n = ot[kt(r)]['备注'], r['备注']
    if o == n:
        continue
    cat['旧空新增' if not o.strip() else ('前缀追加' if n.startswith(o) else '改写')] += 1
rec('G3-3', '表级附表 5 非备注列 diff=0；备注变化 40 格分类（31 改写/7 前缀追加/2 旧空新增）',
    '全量逐格 + 备注分类（独立实现）',
    f'非备注diff={nt_d}; 备注变化={sum(cat.values())} 分类={dict(cat)}',
    'diff=0；40 格，31/7/2',
    nt_d == 0 and sum(cat.values()) == 40 and cat['改写'] == 31 and cat['前缀追加'] == 7 and cat['旧空新增'] == 2)

# ---- G4-3 rec() 末实参字面 True ----
tree2 = ast.parse(src)
lit = [n.lineno for n in ast.walk(tree2)
       if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'rec' and n.args
       and isinstance(n.args[-1], ast.Constant) and n.args[-1].value is True]
rec('G4-3', 'rec() 末实参为字面 True 的断言数=0（无恒真式）',
    'AST 全量解析（独立实现）',
    f'字面 True 的 rec 行号={lit}', '0 处', len(lit) == 0)

# ---- G5-c 生成器层+断言层双建 ----
has_rx = 'SUS_DUP_RX' in src or ('DUP' in src and 're.compile' in src)
has_a19 = "rec('A19'" in src
rec('G5-c', '源注释可疑面生成器层探形正则 + 断言层 A19 双建',
    '源码扫描（独立实现）',
    f'含探形正则={has_rx}; 含 A19={has_a19}', '两层均已建', has_rx and has_a19)

fails_ = [r for r in R if r[5] == 'FAIL']
print(f'第三轮独立复算 {len(R)} 项，FAIL={len(fails_)}')
for r in fails_:
    print('  FAIL', r[0], r[1], '|', r[3], '| 期望', r[4])
with open(os.path.join(ROOT, 'qc_第三轮复算_HEAD.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['编号', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
print('产出 qc_第三轮复算_HEAD.csv')
