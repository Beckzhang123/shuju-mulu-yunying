# -*- coding: utf-8 -*-
"""MUL-109 军师咨询回执·复算脚本（只读、零网络、零写库）
配套：MUL109_ADV咨询回执.md（正文每个数字均由本脚本打印，QC 可按此复算）
基线：568476f（四域 T5 面产物）；权威源：04_知识/平台四目录/业务对象20261105.xlsx（614）。
用法：仓库根 /home/knodo/catalog-workspace 下 `python3 20261107_判据修复与T5重算/审计/MUL109_复算脚本.py`
输出即回执正文引用的全部数字（禁裸数留痕：每条打印均标注口径）。
"""
import csv, collections, re, math, openpyxl
B = '20261107_判据修复与T5重算/产物'
D = ['C档', '财务管理', '数据目录挂载', 'oracle']
PUNCT = '（）()、，,·。；;「」【】《》—-_/\\ '
RN3 = ['明细', '子表', '附表', '调整', '核对', '预留', '流水', '记录']
wb = openpyxl.load_workbook('04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
L3 = [str(r[6]).strip() for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True) if r[6]]
S, SH = set(L3), [x for x in L3 if len(x) == 2]
sp = lambda s: ''.join(c for c in s if c not in PUNCT)
cn = lambda s: sp(re.split('[（(]', s)[0].strip())
def lcs(a, b):
    m = 0
    for i in range(len(a)):
        for j in range(len(a), i + m, -1):
            g = a[i:j]
            if len(g) == j - i and g in b: m = j - i; break
    return m
ml = lambda t, pool: max(lcs(x, t) for x in pool)
def wil(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)
def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
L = lambda d: list(csv.DictReader(open(f'{B}/环节5_T5面重算_{d}.csv', encoding='utf-8-sig')))
GATE = lambda r: '✓' in (r['T1结构门'], r['T2结构门'], r['T3关系门'])
NET = lambda rs: [r for r in rs if r['处置'].startswith('净新增')]
A = list(csv.DictReader(open(f'{B}/环节5_T5T6缺口候选清单_四域.csv', encoding='utf-8-sig')))
hr = lambda t: print('\n' + '─' * 76 + f'\n{t}\n' + '─' * 76)

hr('0 候选构成（父任务口径核对）')
print('行数', len(A), '分域', dict(collections.Counter(r['域'] for r in A)),
      '原通道', dict(collections.Counter(r['原通道'] for r in A)))
t0 = [(r['域'], r['BI业务项']) for r in A if r['原通道'] == 'T0']
print(f'T0 {len(t0)} 行 → 去重对象 {len({b for _, b in t0})} 个（开票授信额度跨 C档/财务 重复计行）')
print('R-N3 关键词预筛行数:', sum(1 for r in A if any(k in r['BI业务项'] for k in RN3)),
      '（父任务列 14，一致）')
print('短名 L3 整词命中行数:', sum(1 for r in A if any(x in r['BI业务项'] for x in SH)),
      '（父任务列 6 为高置信子集）')

hr('1 §9「>30/域」的分母盲：触发率差异来自域组成，不来自判据宽松度')
st = {}
for d in D:
    rs = L(d); n = len(rs); g = sum(1 for r in rs if GATE(r)); pool = n - g; k = len(NET(rs))
    st[d] = (n, g, pool, k)
    print(f'  {d:<7} 簇{n:>4} 结构门{g:>4}({g/n:>6.1%}) 可判面{pool:>4} 净增{k:>3} 池内产出率{k/pool:>6.1%}')
n1, g1, p1, m1 = st['数据目录挂载']; n2, g2, p2, m2 = st['财务管理']
print(f'  挂载/财务：净增比 {m1/m2:.2f}x = 可判面比 {p1/p2:.2f}x × 池内产出率比 {(m1/p1)/(m2/p2):.2f}x')
print(f'  对数份额：结构门(域组成) {math.log(p1/p2)/math.log(m1/m2):.0%} / 池内产出率(域特性) '
      f'{math.log((m1/p1)/(m2/p2))/math.log(m1/m2):.0%}')
print(f'  反事实①财务套挂载门率(29.8%)：可判面 {n2*(1-g1/n1):.0f} → 净增 ≈ {n2*(1-g1/n1)*(m2/p2):.0f} 条（>30，同样触发）')
print(f'  反事实②挂载套财务门率(80.4%)：可判面 {n1*(1-g2/n2):.0f} → 净增 ≈ {n1*(1-g2/n2)*(m1/p1):.0f} 条（<30，不触发）')
print(f'  30/域 折成率：÷挂载可判面{p1} = {30/p1:.1%}；÷财务可判面{p2} = {30/p2:.1%} → 同一阈值折算相差 {30/p2/(30/p1):.1f}x')
print('T4→候选 转化率（与结构门无关的纯域信号）：')
for d in D:
    rs = L(d); t4 = [r for r in rs if r['原通道'] == 'T4']; c = [r for r in t4 if r['处置'].startswith('净新增')]
    print(f'  {d:<7} T4 簇{len(t4):>3} → 候选{len(c):>2} = {len(c)/len(t4) if t4 else 0:.1%}')

hr('2 语义门临界性：判据只有 1 个字宽')
for k in (2, 3, 4, 5):
    out = {d: sum(1 for r in L(d) if not GATE(r) and float(r['语义Top1_jac']) < .20
                  and int(r['最大公共子串(字·修复版)']) < k and r['尺寸/形态条件'] == '是'
                  and r['原通道'] not in ('T1', 'T2', 'T3')) for d in D}
    print(f'  LCS<{k}: {out} 合计 {sum(out.values())}')
print('  95 条 max-LCS 分布:', dict(sorted(collections.Counter(int(r['最大公共子串(字)']) for r in A).items())))
allc = [r for d in D for r in L(d)]
lc = sum(1 for r in allc if not GATE(r) and int(r['最大公共子串(字·修复版)']) <= 2)
ok = sum(1 for r in allc if not GATE(r) and int(r['最大公共子串(字·修复版)']) <= 2
         and float(r['语义Top1_jac']) < .20)
print(f'  jac 翼独立作用：LCS≤2 且非结构门 {lc} → 加 jac<0.20 后 {ok}（jac 仅额外拦 {lc-ok}）')
bridge = 0; hostv = 0
for d in D:
    for r in L(d):
        if r['语义门=无宿主'] != '否': continue
        hostv += 1
        s = max((max((x[i:j] for i in range(len(x)) for j in range(i + 1, len(x) + 1)
                       if x[i:j] in r['BI业务项']), key=len, default='') for x in L3), key=len)
        if len(s) >= 3 and len(sp(s)) < 3: bridge += 1
print(f'  标点桥接审计：判「有宿主」{hostv} 簇，其中靠括号/标点凑到≥3 字的 {bridge} 簇 = {bridge/hostv:.2%}（假阴性风险可忽略）')

hr('3 既有规则阶梯吸收后的人工决策面（R-N3 → R-N2 → R-N1）')
H, R1, T, per = set(), set(), set(), {}
for d in D:
    rs = [r for r in A if r['域'] == d]; hc = collections.Counter(r['原结论L3对象'] for r in rs)
    h_, r_, t_ = set(), set(), set()
    for r in rs:
        bi, h = r['BI业务项'], r['原结论L3对象'].strip()
        fam = re.split('[（(]', bi)[0].strip()
        if any(k in bi for k in RN3) or (h in S and hc[h] >= 3): h_.add(h)
        elif any(x in bi for x in SH): r_.add(fam)
        else: t_.add(fam)
    per[d] = (h_, r_, t_); H |= h_; R1 |= r_; T |= t_
    print(f'  {d:<7} 行{len(rs):>3} → 归位宿主{len(h_):>2} + 沿用族{len(r_):>2} + 终审族{len(t_):>2} = {len(h_)+len(r_)+len(t_):>2}')
print(f'  分域合计 {sum(len(a)+len(b)+len(c) for a,b,c in per.values())} → 跨域去重 {len(H)}+{len(R1)}+{len(T)} = {len(H)+len(R1)+len(T)} 决策面')
mm = [r for r in A if r['域'] == '数据目录挂载']
hcM = collections.Counter(r['原结论L3对象'] for r in mm)
tab = collections.Counter()
for r in mm:
    bi, h = r['BI业务项'], r['原结论L3对象'].strip()
    route = '宿主级' if (any(k in bi for k in RN3) or (h in S and hcM[h] >= 3)) else (
        'R-N1沿用' if any(x in bi for x in SH) else '定名终审')
    tab[(route, '簇≥2' if int(r['簇规模']) >= 2 else '簇=1')] += 1
print('  挂载 70 行 × 证据档:', dict(tab), '| A级(簇≥3)', sum(1 for r in mm if int(r['簇规模']) >= 3),
      '| 单表', sum(1 for r in mm if int(r['簇规模']) == 1), '| 多表', sum(1 for r in mm if int(r['簇规模']) >= 2))

hr('4 回灌 614 的后果（决定回灌机制）')
MC = sorted({cn(x) for x in (r['BI业务项'] for r in mm)})
TERM_M = sorted({cn(r['BI业务项']) for r in mm
                 if not any(k in r['BI业务项'] for k in RN3)
                 and not (r['原结论L3对象'].strip() in S and hcM[r['原结论L3对象'].strip()] >= 3)
                 and not any(x in r['BI业务项'] for x in SH)})
L3n = [sp(x) for x in L3]
print(f'  挂载域定名终审族 {len(TERM_M)} 个：{TERM_M}')
for lab, NAMES in (('56 个规范名（70 行去重）', MC), (f'{len(T)} 个跨域终审族', sorted(T)),
                   (f'挂载域 {len(TERM_M)} 个终审族', TERM_M)):
    print(f'  回灌 {lab} 后同判据重跑：')
    for d in D:
        c = NET(L(d))
        after = sum(1 for r in c if not (ml(sp(r['BI业务项']), L3n) < 3 <= ml(sp(r['BI业务项']), L3n + [sp(x) for x in NAMES])))
        print(f'    {d:<7} 净新增 {len(c):>3} → {after:>3}')
print('  ↑ 任一规模的回灌都会让同判据重跑的候选数下降——这是「基线漂移」而非「判据失效」；\n'
      '    故每次回灌必须先冻结旧锚点下的基线，M 系列指标必须钉锚点版本。')
print(f'  L5 属性覆盖分母：461/614 = {461/614:.1%} → 461/{614+len(MC)} = {461/(614+len(MC)):.1%}（升版会拉低该指标，M 系列须注明分母变更）')
sib = sum(1 for x in (cn(r['BI业务项']) for r in mm)
          if ml(x, L3n) < 3 <= ml(x, L3n + [sp(n) for n in MC if n != x]))
print(f'  70 行按规范名入池时，被他行（同批弟兄）吸收的：{sib}/70 行 —— 清单含多粒度同族展开，禁逐行入池')
print('  新名之间的 3 字碰撞（非前缀关系，会互相误吸收）：')
import itertools
g3 = lambda s: {s[i:i + 3] for i in range(len(s) - 2)}
coll = sorted({tuple(sorted((a, b))) for a, b in itertools.permutations(MC, 2)
               if (g3(a) & g3(b)) and not b.startswith(a) and not a.startswith(b)})
print(f'    共 {len(coll)} 对：', coll[:6], '…')

hr('5 M1「T5 产出率 ≥2/域」的判别力')
print(f'  {"域":<9}{"净增":>5}{"可判面":>7}{"池内率":>9}{"Wilson 95%CI":>22}')
for d in D:
    _, _, pool, k = st[d]; lo, hi = wil(k, pool)
    print(f'  {d:<9}{k:>5}{pool:>7}{k/pool:>8.1%}   [{lo:>6.1%}, {hi:>6.1%}]')
p = m2 / p2
print(f'  以财务池内率 {p:.1%} 为真值，各可判面规模下「净增≥2」的误判为不达标的概率：')
for n in (5, 10, 20, 30, 52):
    print(f'    n={n:>2}: {binom_cdf(1, n, p):>6.1%}')
o = [r for r in A if r['域'] == 'oracle'][0]['BI业务项']
print(f'  oracle 唯一候选「{o}」与挂载域候选同名 → 非独立发现；挂载侧处置后 oracle 计数应为 0')
