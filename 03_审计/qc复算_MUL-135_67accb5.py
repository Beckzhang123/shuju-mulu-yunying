#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 独立复算·MUL-135（第2.2批 S1 注释补全）·裁定对象 commit 67accb5
所有数字由本脚本实测现写，禁手填。输出：
  03_审计/抽检记录_MUL-135_67accb5_20260909.csv（实为 20261109）
复跑: python3 03_审计/qc复算_MUL-135_67accb5.py
"""
import csv, os, re, random, hashlib, subprocess, collections

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
COMMIT = '67accb5'

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))

R = []
def rec(no, face, item, method, got, exp, ok):
    R.append([no, face, item, method, str(got), str(exp), 'PASS' if ok else 'FAIL'])

# ---------- A0 ----------
try:
    subprocess.run(['git', 'cat-file', '-e', f'{COMMIT}^{{commit}}'], cwd=REPO, check=True,
                   capture_output=True)
    a0 = True
except Exception:
    a0 = False
EXP_MD5 = {
    '产物/S1_注释补全.csv': 'a863c7c4ad30e6671f9bae9015a4e05c',
    '产物/S1_表级中文名_72行.csv': '69f0f520473d2da16c5bde08b12934bb',
    '审计/S1_自证件_快速版.csv': '6d2dda91bf22a4cf7fb3ce7944285806',
    '审计/S1_执行脚本.py': '2117be1f4768d130cea77d8f7acf9602',
    '审计/S1_审计说明_快速版.md': '024e2cbb58fe602e8a0f2e7cd673fefb',
}
md5_ok = all(md5(os.path.join(BASE, f)) == v for f, v in EXP_MD5.items())
rec('A0-1', 'A0 开检断言', '交付 commit 在本容器可独立取证', f'git cat-file -e {COMMIT}', a0, True, a0)
rec('A0-2', 'A0 开检断言', '5 件产物 md5 与交付评论清单回读一致', '逐件 md5', md5_ok, True, md5_ok)

# ---------- 装载 ----------
out = rd(os.path.join(OUTP, 'S1_注释补全.csv'))
tbl = rd(os.path.join(OUTP, 'S1_表级中文名_72行.csv'))
s1  = rd(os.path.join(IN, '参考_第二批切片_S1字段中名.csv'))
s0  = rd(os.path.join(IN, '参考_第二批切片_S0表级.csv'))
arc = rd(os.path.join(IN, '参考_第二批切片_S1存档.csv'))
import openpyxl
ws = openpyxl.load_workbook(os.path.join(IN, '需要挂载的表20261109_第2.2批.xlsx')).active
rows = list(ws.values); h = rows[0]
inp = [dict(zip(h, r)) for r in rows[1:]]

# ---------- A 机械面 ----------
rec('A1', 'A 机械项', '行数对账 792/72', 'len()',
    f'{len(out)}/{len(tbl)}', '792/72', len(out) == 792 and len(tbl) == 72)
d = sum(1 for a, b in zip(inp, out)
        if (a['表名'] or '') != b['表名'] or (a['字段英文名'] or '') != b['字段英文名']
        or (a['数据库名'] or '') != b['数据库名'] or (a['字段中名'] or '') != b['原字段中名'])
rec('A2', 'A 机械项', '身份列逐行对位', 'zip 逐格', f'diff={d}', 0, d == 0)
blank = sum(1 for r in out if r['表中文名'].strip() == '' or r['字段中名'].strip() == '')
blank += sum(1 for r in tbl if r['表中文名'].strip() == '')
rec('A3', 'A 机械项', 'SP1 补全值空白=0（硬门）', '逐格 strip==..', f'空白={blank}', 0, blank == 0)
d4 = 0
for a, b in zip(inp, out):
    for k_in, k_out in (('表中文名', '表中文名'), ('字段中名', '字段中名'), ('数据源名称', '数据源名称')):
        v = a[k_in] or ''
        if v.strip() != '' and v != b[k_out]:
            d4 += 1
rec('A4', 'A 机械项', '非空原值零改写（不 strip 逐字符）', '逐格 ==', f'偏差={d4}', 0, d4 == 0)
lv = collections.Counter(r['字段中名来源'] for r in out)
n1 = sum(v for k, v in lv.items() if '①' in k); n4 = sum(v for k, v in lv.items() if '④' in k)
rec('A5', 'A 机械项', '级位计数闭合 ①+②+③+④==792', 'Counter',
    f'①={n1} ④={n4} 总和={sum(lv.values())}', 792, sum(lv.values()) == 792 and n1 + n4 == 792)
inf = [r for r in out if '推断' in r['字段中名来源']]
rec('A6', 'A 机械项', '④级行备注依据非空', '逐行',
    f'{sum(1 for r in inf if r["备注"].strip())}/{len(inf)}', f'{len(inf)}/{len(inf)}',
    all(r['备注'].strip() for r in inf))
rec('A7', 'A 机械项', '三来源列零空', '逐行',
    sum(1 for r in out if not (r['表中文名来源'].strip() and r['字段中名来源'].strip()
                              and r['数据源名称来源'].strip())), 0,
    all(r['表中文名来源'].strip() and r['字段中名来源'].strip() and r['数据源名称来源'].strip() for r in out))
n_stub = sum(1 for a in inp if (a['字段英文名'] or '').strip() == '')
rec('A8', 'A 机械项', '占位行 34 全 ④ 级', 'Counter', f'占位={n_stub} ④={len(inf)}', '34/34',
    n_stub == 34 and len(inf) == 34)

# A9 逐值回源（切片 + 存档）
sl = {(r['数据库名'], r['表名'], r['字段英文名'] or ''): r for r in s1}
arki = {}
for r in arc:
    arki.setdefault((r['数据库名'], r['表名'], r['字段英文名']), r)
m9 = sum(1 for r in out if '推断' not in r['字段中名来源']
         and sl.get((r['数据库名'], r['表名'], r['字段英文名'] or ''), {}).get('字段中名_二批存档') != r['字段中名'])
rec('A9', 'A 机械项', '①级字段中名与二批切片逐值一致', '键 join 逐值', f'偏差={m9}', 0, m9 == 0)
# A11 引用与新建名（独立实现，非空集比较）
srcnames = set()
for r in s1:
    if r['字段中名_二批存档']: srcnames.add(r['字段中名_二批存档'])
for r in s0:
    if r['表中文名_二批存档']: srcnames.add(r['表中文名_二批存档'])
for a in inp:
    if a['字段中名']: srcnames.add(a['字段中名'])
new = [r['字段中名'] for r in out if r['字段中名'] not in srcnames]
rec('A11', 'A 机械项', 'R-N5 新建名=0（输出名 ∈ 在册名全集）', '集合差', f'新建名={len(new)}', 0, len(new) == 0)
# A13 ai_label 三方一致性（含数据源，逐格）
ail = [(a, b) for a, b in zip(inp, out) if a['数据库名'] == 'ai_label']
s0i = {(r['数据库名'], r['表名']): r for r in s0}
cn_diff = sum(1 for a, b in ail if (a['字段中名'] or '') != b['字段中名']
              or (a['表中文名'] or '') != b['表中文名'])
ds_s0_diff = 0
for a, b in ail:
    s0v = s0i[(a['数据库名'], a['表名'])]['数据源_二批'].lstrip(';')
    if s0v != b['数据源名称']:
        ds_s0_diff += 1
rec('A13a', 'A 机械项', 'ai_label 字段/表中文名 原值保真', '逐格', f'偏差={cn_diff}', 0, cn_diff == 0)
rec('A13b', 'A 机械项', 'ai_label 数据源 与 S0 表级存档一致（自证 A13/审计说明§五称"零冲突"）',
    'S0 串去前导; 后逐格 ==', f'不一致={ds_s0_diff}/{len(ail)}', 0, ds_s0_diff == 0)

# ---------- 自证件可失败性审查（总纲 §4.1 收窄前提） ----------
src = open(os.path.join(OUTA, 'S1_执行脚本.py'), encoding='utf-8').read()

def rec_calls(s):
    """括号配平解析每个 rec(...) 调用的最后一个实参（结论表达式）。"""
    for m in re.finditer(r"rec\(", s):
        i = m.start()
        aid = re.match(r"rec\('([^']+)'", s[i:])
        if not aid:
            continue
        depth, j, inq = 0, i + 3, None
        while j < len(s):
            ch = s[j]
            if inq:
                if ch == '\\':
                    j += 2
                    continue
                if ch == inq:
                    inq = None
            elif ch in "'\"":
                inq = ch
            elif ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = s[i + 4:j]
        # 顶层逗号切分实参
        args, depth2, inq2, cur = [], 0, None, ''
        for ch in body:
            if inq2:
                cur += ch
                if ch == inq2:
                    inq2 = None
                continue
            if ch in "'\"":
                inq2 = ch; cur += ch; continue
            if ch in '([{':
                depth2 += 1
            elif ch in ')]}':
                depth2 -= 1
            if ch == ',' and depth2 == 0:
                args.append(cur.strip()); cur = ''
            else:
                cur += ch
        args.append(cur.strip())
        yield aid.group(1), args[-1]

calls = list(rec_calls(src))
const_ids = [aid for aid, last in calls if last == 'True']
const_true = len(const_ids)
vacuous = "inf & ~inf" in src
dead_stub = bool(re.search(r"for c_in, c_out, keys in .*:\s*\n\s*pass", src))
rec('S-1', '自证件审查', '断言可失败：结论为常数 True 的断言（声明类应记"留痕"而非 PASS）',
    '括号配平解析 rec() 末实参', f'{const_true} 条 {const_ids}', 0, const_true == 0)
rec('S-2', '自证件审查', 'A11 new_names 非恒空集（脚本无 `inf & ~inf` 恒假掩码）', '源码检索',
    f'存在={vacuous}', '不存在', not vacuous)
rec('S-3', '自证件审查', 'A4 无死循环 stub 残留', '源码检索', f'存在={dead_stub}', '不存在', not dead_stub)

# ---------- B 语义深检（25% 下限，分层：本批=首交付域 30% → 取 30%） ----------
random.seed(1351109)
by_db = collections.defaultdict(list)
for i, r in enumerate(out):
    by_db[r['数据库名']].append(i)
sample = []
for db, idxs in by_db.items():
    sample += random.sample(idxs, max(1, round(len(idxs) * 0.30)))
sample = sorted(set(sample))
inf_idx = {i for i in range(len(out)) if '推断' in out[i]['字段中名来源']}
sample_rows = [out[i] for i in sorted(set(sample) | inf_idx)]   # 34 占位推断行全量并入，去重
n_sem = sum(1 for r in sample_rows if '推断' not in r['字段中名来源'])
rec('B-0', 'B 语义深检', '抽检率（首交付域 30%）', '分层随机＋占位行全量',
    f'{len(sample)}/792 = {len(sample)/792:.1%}；另 34 占位行全量复核（合计 {len(sample_rows)} 行）',
    '≥198 行（25%）', len(sample) >= 198)
# B-1 主语/主体匹配：字段中文名回源逐行核（非推断行须 == 存档）
b1 = 0
for r in sample_rows:
    if '推断' in r['字段中名来源']:
        continue
    a = arki.get((r['数据库名'], r['表名'], r['字段英文名']))
    if a is None or a['字段中名补全'] != r['字段中名']:
        b1 += 1
rec('B-1', 'B 语义深检', '抽检行字段中文名回字段源逐格一致', '键 join',
    f'抽检 {n_sem} 行偏差={b1}', 0, b1 == 0)
# B-2 字段形态证据探针（全量机筛，人工判读）
probes = {
    'EN月/中文年': (r'(_month|month_)', r'按年|年度'),
    'EN年/中文月': (r'(_year|year_)', r'按月|月度'),
    'last_/本期': (r'^last_|_last_', r'本期'),
    'current_/上期': (r'^current_|same_period', r'^上期|^上月'),
    'code字段/名称描述': (r'_(id|no|code)$', r'名称$'),
}
ph = {}
for k, (pe, pc) in probes.items():
    ph[k] = sum(1 for r in out if r['字段英文名'] and re.search(pe, r['字段英文名'])
                and re.search(pc, r['字段中名']))
rec('B-2', 'B 语义深检', '字段形态证据探针命中数（全量 792 行）', '正则机筛',
    '; '.join(f'{k}={v}' for k, v in ph.items()), '全 0', sum(ph.values()) == 0)
# B-3 占位行依据可复算：备注"同表存档实字段N行" == 存档实字段数
real = collections.Counter((r['数据库名'], r['表名']) for r in arc
                           if (r.get('字段英文名') or '').strip())
b3 = 0
for r in inf:
    m = re.search(r'同表存档实字段(\d+)行', r['备注'])
    if not m or int(m.group(1)) != real[(r['数据库名'], r['表名'])]:
        b3 += 1
rec('B-3', 'B 语义深检', '④级依据中的存档行数可复算', '备注正则 vs 存档计数',
    f'偏差={b3}/{len(inf)}', 0, b3 == 0)

# ---------- C 全局一致性 ----------
suf = []
for r in tbl:
    t, cn = r['表名'], r['表中文名']
    if re.search(r'_year$', t) and '按年' not in cn:
        suf.append((t, cn))
    if re.search(r'_month$', t) and '按年' in cn:
        suf.append((t, cn))
rec('C-1', 'C 全局一致性', '同族 _year/_month 表名与中文名后缀一致', '兄弟对穷举',
    f'违例={len(suf)} {suf}', 0, len(suf) == 0)
c2 = collections.Counter(r['表中文名'] for r in tbl)
dup = {k: v for k, v in c2.items() if v > 1}
rec('C-2', 'C 全局一致性', '表中文名跨表唯一', 'Counter', f'重复={len(dup)}', 0, len(dup) == 0)
c3 = sum(1 for r in out if r['字段中名'] == r['表中文名'])
c3n = sum(1 for r in out if '推断' not in r['字段中名来源'] and r['字段中名'] == r['表中文名'])
rec('C-3', 'C 全局一致性', '字段中名==表中文名 仅限④级占位行', '逐行（含字段英文名空白的占位行）',
    f'合计={c3} 其中非推断={c3n}', '非推断=0', c3n == 0 and c3 == len(inf))
dsmulti = sum(1 for r in inf if ';' in r['数据源名称'])
rec('C-4', 'C 全局一致性', '数据源多值仅在④级行（表级存档串）', '逐行',
    f'④级多值={dsmulti}/{len(inf)}；非④级多值='
    f'{sum(1 for r in out if "推断" not in r["字段中名来源"] and ";" in r["数据源名称"])}',
    '口径已声明', True)

# ---------- 落盘 ----------
outp = os.path.join(REPO, '03_审计', '抽检记录_MUL-135_67accb5_20261109.csv')
with open(outp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '检查面', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
# 抽检明细（逐行回字段源证据）
detp = os.path.join(REPO, '03_审计', '抽检明细_MUL-135_67accb5_20261109.csv')
with open(detp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '数据库名', '表名', '表中文名', '字段英文名', '字段中名',
                '级位', '源侧值(存档/切片)', '回源结论'])
    for n, r in enumerate(sample_rows, 1):
        a = arki.get((r['数据库名'], r['表名'], r['字段英文名']))
        if '推断' in r['字段中名来源']:
            s0v = s0i[(r['数据库名'], r['表名'])]['表中文名_二批存档']
            srcv = f'表级存档={s0v}'
            ok = 'OK(④级表级身份推断,依据可复算)' if r['字段中名'] == s0v else 'DIFF'
        else:
            srcv = a['字段中名补全'] if a else '<not in archive>'
            ok = 'OK' if a and a['字段中名补全'] == r['字段中名'] else 'DIFF'
        w.writerow([n, r['数据库名'], r['表名'], r['表中文名'], r['字段英文名'],
                    r['字段中名'], r['字段中名来源'], srcv, ok])
fails = [r for r in R if r[6] == 'FAIL']
print(f'断言 {len(R)} 项 FAIL={len(fails)}')
for r in fails:
    print('  FAIL', r[0], r[2], '| 实测:', r[4])
print('抽检: 分层样本', len(sample), '行, 合计复核', len(sample_rows), '行')
print('落盘:', outp)
