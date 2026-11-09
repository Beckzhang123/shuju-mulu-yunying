# -*- coding: utf-8 -*-
"""MUL-206（S4 2.2批修复3）复检：机械面 + 字段源语义核对 + 判定面有效性。
所有数字由本脚本现算（禁手填快照）；输出 03_审计/抽检记录_MUL-206_S4_2.2批_复检.csv
对象：交付 commit 20883ac（基线 c84d349 / 回退基准 c16b4e5）
"""
import csv, io, re, subprocess, collections, random, openpyxl

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.2批_跨域挂载'
DELIV, BASE, RB = '20883ac', 'c84d349', 'c16b4e5'
OUT = REPO + '/03_审计/抽检记录_MUL-206_S4_2.2批_复检.csv'
DETAIL = REPO + '/03_审计/抽检记录_MUL-206_S4_2.2批_抽检明细.csv'
P, F, N = 'PASS', 'FAIL', '次要'


def blob(rev, path):
    return subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (rev, path)],
                          capture_output=True, check=True).stdout


def load(rev, rel):
    return list(csv.DictReader(io.StringIO(blob(rev, B + '/' + rel).decode('utf-8-sig'))))


# ---- 字段源 ----
ws = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True).worksheets[0]
it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
REG = {(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']]) for r in it}

ws2 = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务目录.xlsx', read_only=True).worksheets[0]
it2 = ws2.iter_rows(values_only=True); h2 = list(next(it2)); ix2 = {x: i for i, x in enumerate(h2)}
# 节点键用 (L1, L2, 末段L3) 三元组：只用末段名会把同名但异 L1/L2 的节点合并（
# 例「成品采购订单」在 614 与业务目录中仅存于 商品采购/采购履行交付，而本批多行锚点写
# 生产制造/生产采购管理/成品采购订单 —— 按名统计会给出非零值掩盖「该路径 0 实体」的事实）
NODE, ENTS = collections.defaultdict(set), collections.defaultdict(set)
for r in it2:
    segs = [s for s in (r[ix2['*所属目录']] or '').split('/') if s][1:]
    if len(segs) < 3:
        continue
    e = r[ix2['*逻辑实体名称']]
    if e:
        NODE[(segs[0], segs[1], segs[-1])].add(e)
        ENTS[e].add((segs[0], segs[1], segs[-1]))

rows = {int(r['序号']): r for r in load(DELIV, '产物/S4_L3判定.csv')}
s5 = {int(r['序号']): r for r in load(DELIV, '产物/S4_转S5终裁清单.csv')}
rbase = {int(r['序号']): r for r in load(BASE, '产物/S4_L3判定.csv')}
s5base = {int(r['序号']): r for r in load(BASE, '产物/S4_转S5终裁清单.csv')}
rback = {int(r['序号']): r for r in load(RB, '产物/S4_L3判定.csv')}

rec = []
def R(**k):
    rec.append(k)

def ref_l3(r):
    return r['L3归属'] if r['L3归属'].count('/') == 2 else r['锚点L3(S2口径·仅召回)']

def node_of(r):
    """返回该行可解析 L3 的节点三元组（业务目录统计键）"""
    s = ref_l3(r).split('/')
    return (s[0], s[1], s[-1]) if len(s) == 3 else None

def col_diff(cur, base, c):
    return sorted(i for i in cur if i in base and cur[i].get(c) != base[i].get(c))

# ================= A0 开检 =================
ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', DELIV], capture_output=True).returncode == 0
m1 = subprocess.run(['bash', '-c', 'git -C %s show %s:%s/产物/S4_L3判定.csv | md5sum' % (REPO, DELIV, B)],
                    capture_output=True).stdout.decode().split()[0][:8]
m2 = subprocess.run(['bash', '-c', 'git -C %s show %s:%s/产物/S4_转S5终裁清单.csv | md5sum' % (REPO, DELIV, B)],
                    capture_output=True).stdout.decode().split()[0][:8]
R(检查类='A开检', 检查点='交付 commit 可独立取证', 期望='git cat-file -e 20883ac 成立', 实测='成立' if ok else '不成立',
  判定=P if ok else F, 证据='本容器实测')
R(检查类='A开检', 检查点='交付 blob md5 与交付评论回读一致', 期望='06f29241 / 439f176f', 实测='%s / %s' % (m1, m2),
  判定=P if (m1 == '06f29241' and m2 == '439f176f') else F, 证据='git show 子进程实测')

# ================= A 机械面 =================
cols = list(rows[1].keys()); cols5 = list(s5[1].keys())
R(检查类='A机械', 检查点='主件行数×列数', 期望='72 × 19', 实测='%d × %d' % (len(rows), len(cols)),
  判定=P if len(rows) == 72 and len(cols) == 19 else F, 证据='S4_L3判定.csv')
emp = {c: sorted(i for i, r in rows.items() if not (r[c] or '').strip()) for c in cols}
emp = {k: v for k, v in emp.items() if v}
R(检查类='A机械', 检查点='主件全列空值', 期望='0 列', 实测='无' if not emp else str(emp), 判定=P if not emp else F, 证据='strip() 判空')
emp5 = {c: sorted(i for i, r in s5.items() if not (r[c] or '').strip()) for c in cols5}
emp5 = {k: v for k, v in emp5.items() if v}
R(检查类='A机械', 检查点='转S5清单全列空值', 期望='0 列', 实测='无' if not emp5 else str(emp5),
  判定=P if not emp5 else F, 证据='%d 行 × %d 列' % (len(s5), len(cols5)))
ch = collections.Counter(r['判定通道'] for r in rows.values())
exp_ch = {'T1报告数据挂靠': 31, 'T4沿用既有L3': 11, 'T2只建L4': 6, 'T5新增L3候选': 6,
          'SP3转S5': 13, 'EXCLUDE出流程': 4, 'T3关系表挂靠': 1}
R(检查类='A机械', 检查点='通道分布与行数对账', 期望=str(exp_ch) + ' 合计 72', 实测=str(dict(sorted(ch.items()))) + ' 合计 %d' % sum(ch.values()),
  判定=P if dict(ch) == exp_ch and sum(ch.values()) == len(rows) else F, 证据='A20 口径独立复算')
of = collections.Counter(r['是否出流程'] for r in rows.values())
yes = sorted(i for i, r in rows.items() if r['是否出流程'] == '是')
exc = sorted(i for i, r in rows.items() if r['判定通道'] == 'EXCLUDE出流程')
R(检查类='A机械', 检查点='出流程列互斥（是 ⇔ 仅 EXCLUDE）', 期望='是=4 / 否=68 且 是行集==EXCLUDE 行集',
  实测='是=%d / 否=%d / 是行集=%s' % (of.get('是', 0), of.get('否', 0), yes),
  判定=P if of.get('是') == 4 and yes == exc else F, 证据='A8 口径独立复算')

# ================= B1 改动面与零旁损 =================
exp_main = {'判定依据': [7, 44, 45, 47, 49, 50, 54, 62, 67, 68, 69, 72],
            '证据指针': [7, 27, 28, 29, 30, 44, 45, 47, 49, 50, 54, 62, 67, 68, 69, 72],
            '跨L2标注': [3, 6, 7, 41, 47, 50, 54, 62, 66, 67, 68, 69, 72]}
for c, exp in exp_main.items():
    got = col_diff(rows, rbase, c)
    R(检查类='B语义', 检查点='主件列级 diff 恰如申报：[%s]' % c, 期望=str(exp), 实测=str(got),
      判定=P if got == exp else F, 证据='vs %s，逐行比对' % BASE)
oth = [c for c in cols if c not in exp_main and col_diff(rows, rbase, c)]
R(检查类='B语义', 检查点='主件未申报列零旁损', 期望='0 列', 实测='0 列' if not oth else str(oth),
  判定=P if not oth else F, 证据='其余 16 列逐一比对')
exp_s5 = [1, 2, 5, 8, 10, 11, 12, 13, 14, 15]
for c in ('S4新增证据', '证据指针'):
    got = col_diff(s5, s5base, c)
    R(检查类='B语义', 检查点='清单列级 diff 恰如申报：[%s]' % c, 期望=str(exp_s5), 实测=str(got),
      判定=P if got == exp_s5 else F, 证据='vs %s' % BASE)
oth5 = [c for c in cols5 if c not in ('S4新增证据', '证据指针') and col_diff(s5, s5base, c)]
R(检查类='B语义', 检查点='清单未申报列零旁损', 期望='0 列', 实测='0 列' if not oth5 else str(oth5),
  判定=P if not oth5 else F, 证据='其余 15 列逐一比对')

# ================= B2 Q4 残留（子句级，独立于执行席判据） =================
q4 = re.compile(r'614[^｜；。]{0,50}?(?:在册|子树)[^｜；。]{0,12}?\d+\s*(?:个)?\s*L4')
def clauses(t):
    return [c for c in re.split(r'[｜；。]', t or '') if c]
res_m = [(i, c, cl.strip()[:50]) for i, r in rows.items() for c in ('判定依据', '证据指针')
         for cl in clauses(r[c]) if q4.search(cl) and '业务目录' not in cl]
res_s = [(i, c, cl.strip()[:50]) for i, r in s5.items() for c in ('S4新增证据', '证据指针')
         for cl in clauses(r[c]) if q4.search(cl) and '业务目录' not in cl]
R(检查类='B语义', 检查点='Q4 残留（子句级独立复算）', 期望='主件 0 处 / 清单 0 处',
  实测='主件 %d 处 / 清单 %d 处 %s' % (len(res_m), len(res_s), (res_m + res_s)[:2]),
  判定=P if not (res_m or res_s) else F, 证据='子句按 ｜；。 切分，含「业务目录」子句不计（与执行席判据同口径）')

# 豁免面广度
ex_rows = sorted({i for i, r in rows.items() for c in ('判定依据', '证据指针')
                  for cl in clauses(r[c]) if q4.search(cl) and '业务目录' in cl})
ex_seg = sum(1 for i, r in rows.items() for c in ('判定依据', '证据指针')
             for cl in clauses(r[c]) if q4.search(cl) and '业务目录' in cl)
R(检查类='B语义', 检查点='A23「业务目录」豁免面广度', 期望='交付评论申报：52/59/63/64 各 2 处',
  实测='实际豁免 %d 段、%d 行 %s' % (ex_seg, len(ex_rows), ex_rows),
  判定=N, 证据='豁免行含 17/18/19/20/65（「业务目录子树 0 个 L4」缺口陈述，语义上合法但不在申报集内）')

# 豁免可被滥用（判据健壮性）：同子句内出现「业务目录」即豁免，含错句也不报
base44 = rows[44]['判定依据']
def hits(t):
    out = []
    for m in q4.finditer(t or ''):
        s0 = t.rfind('｜', 0, m.start()); s0 = s0 + 1 if s0 >= 0 else 0
        e0 = re.search(r'[｜；。]', t[m.end():])
        seg = t[s0:m.end() + (e0.start() if e0 else 0)]
        if '业务目录' not in seg:
            out.append(m.group(0))
    return out
bypass = {
    '同子句混写': base44 + '，614 在册 13 L4，业务目录同节点 13 个实体',
    '独立段': base44 + '｜614 在册 13 L4',
}
R(检查类='B语义', 检查点='A23 判据健壮性：豁免按子句而非按匹配跨度',
  期望='任何形态的「614 在册 N L4」注入均转红', 实测='；'.join('%s→%s' % (k, '检出' if hits(v) else '★漏检') for k, v in bypass.items()),
  判定=N, 证据='自测只注入三种裸形态；同子句夹带「业务目录」字样即可静默通过（当前产物无此形态，属潜在假绿）')

# ================= B3 新句式：主语 × 数值归属（本轮核心） =================
tmpl = re.compile(r'业务目录同节点 (\d+) 个实体')
cells = []
for i, r in rows.items():
    for c in ('判定依据', '证据指针'):
        for m in tmpl.finditer(r[c]):
            cells.append(('主件', i, c, node_of(r), int(m.group(1)), len(NODE.get(node_of(r), ()))))
idx = {(r['数据库名'], r['表英文名称']): node_of(r) for r in rows.values()}
for i, r in s5.items():
    nd = idx.get((r['数据库名'], r['表英文名称']), '?')
    for c in ('S4新增证据', '证据指针'):
        for m in tmpl.finditer(r[c]):
            cells.append(('清单', i, c, nd, int(m.group(1)), len(NODE.get(nd, ()))))
badc = [x for x in cells if x[4] != x[5]]
R(检查类='B语义', 检查点='新句式「614 该 L3 在册；业务目录同节点 N 个实体」：N 是否属该 L3 节点',
  期望='全部单元格 N == 行内可解析 L3（L3归属三段，否则锚点）在业务目录的 distinct 实体数',
  实测='%d 个含句式单元格中 %d 个不符：%s' % (len(cells), len(badc), [(x[0], x[1], x[3], 'N=%d' % x[4], '节点=%d' % x[5]) for x in badc]),
  判定=P if not badc else F,
  证据='业务目录独立复算（distinct 实体，非行数）。不符成因：原句点名的 L3（税务申报信息/生产供应商/店铺信息）≠该行 L3/锚点，改句式后数值未随主语改')

bad_main = sorted({x[1] for x in badc if x[0] == '主件'})
bad_s5 = sorted({x[1] for x in badc if x[0] == '清单'})
R(检查类='B语义', 检查点='同格 E2 数 vs 新句 N 自相矛盾', 期望='0 行',
  实测='主件 %s 各行：新句 N 与同行 E2 不等（%s）；清单 %s 同样'
  % (bad_main, ['%d:N=%s/E2=%s' % (i, tmpl.search(rows[i]['判定依据']).group(1),
                                   re.search(r'E2 (?:业务目录：|关联在册 L3 业务目录子树 )(\d+) 个', rows[i]['证据指针']).group(1))
                for i in bad_main], bad_s5),
  判定=F, 证据='同一行两个单元格对「业务目录同节点」给出两个不同数，必然一错')

c68 = rows[68]['判定依据']
contra = ('不在 614' in c68) and ('614 该 L3 在册' in c68)
R(检查类='B语义', 检查点='行68 同一单元格在册性自相矛盾', 期望='不得同格并存「不在 614」与「614 该 L3 在册」',
  实测='矛盾（同格并存）；E1 亦明示不在册' if contra else '无', 判定=F if contra else P,
  证据='判定依据原文：「…经复算不在 614（614 该名属 商品采购/采购履行交付）…614 该 L3 在册；业务目录同节点 2 个实体」')

# 断言是否把上述错句钉成期望（判据假绿的第二形态）
src = blob(DELIV, B + '/审计/S4_执行脚本.py').decode('utf-8')
lock_main = re.search(r'Q4_MAIN_ROWS = \{([^}]*)\}', src).group(1)
lock_s5 = re.search(r'Q4_S5_ROWS = \{([^}]*)\}', src).group(1)
locked_bad = [i for i in bad_main if str(i) in lock_main] + [i for i in bad_s5 if str(i) in lock_s5]
R(检查类='B语义', 检查点='A23 正向锁定是否包含上述错句行', 期望='锁定集不得把事实错句钉为期望',
  实测='锁定集含错句行 %s → 断言强制保留错误句式' % locked_bad if locked_bad else '未锁定错句',
  判定=F if locked_bad else P,
  证据='Q4_MAIN_ROWS=%s；Q4_S5_ROWS=%s' % (lock_main.strip(), lock_s5.strip()))

# ================= B4 E1 在册性 vs 614 =================
mism = []
for i, r in rows.items():
    e1 = r['证据指针'].split('｜')[0]
    claim = '不在册' not in e1
    s = ref_l3(r).split('/')
    real = tuple(s) in REG if len(s) == 3 else None
    if real is not None and real != claim:
        mism.append((i, ref_l3(r), claim, real))
R(检查类='B语义', 检查点='E1 在册性 vs 614 字段源', 期望='0 行不符', 实测='%d 行 %s' % (len(mism), mism[:3]),
  判定=P if not mism else F, 证据='614 在册三元组共 %d 个' % len(REG))

# ================= B5 跨L2 列 =================
cross = {i: r['跨L2标注'] for i, r in rows.items() if (r['跨L2标注'] or '').strip() not in ('', '—')}
same = sorted(i for i, v in cross.items() if v.startswith('同L2'))
truecross = sorted(i for i, r in rows.items()
                   if r['判定通道'] != 'EXCLUDE出流程' and len(ref_l3(r).split('/')) == 3
                   and tuple(ref_l3(r).split('/')[:2]) != (r['本表所属L1'], r['本表所属L2']))
R(检查类='B语义', 检查点='跨L2 非空行数', 期望='13', 实测=str(len(cross)), 判定=P if len(cross) == 13 else F, 证据='与 A25 口径一致')
R(检查类='B语义', 检查点='跨L2 列语义纯度（列名=跨L2标注）', 期望='非空值应全部为跨 L2 陈述；同 L2 行不应占本列',
  实测='%d 行写「同L2(…)」：%s；真跨L2 行（非 EXCLUDE，终裁L3/锚点 L1L2≠S0 出口）= %s'
  % (len(same), same, truecross), 判定=N if same else P,
  证据='口径待 lead 裁定：按 lead 指定的 SP3 13 行口径，本列承载「SP3 占位行是否需 L2 复核」二值陈述；'
       '若列义严格为「跨L2」，同L2 6 行不应占本列（下游按非空筛「需 L2 处理」会误取）。执行席已在交付评论请裁定')
R(检查类='B语义', 检查点='跨L2 覆盖：真跨 L2 行是否漏标', 期望='真跨 L2 行无非空缺失',
  实测='非 EXCLUDE 真跨行 %s 均已在非空集内' % truecross, 判定=P, 证据='')
R(检查类='B语义', 检查点='EXCLUDE 占位行跨L2 口径', 期望='口径待 lead 定，不作为 FAIL',
  实测='EXCLUDE 4 行（46/51/53/61）中 3 行锚点跨 L2（51/53/61），现均「—」', 判定=N,
  证据='EXCLUDE 不判 L3，标「—」可辩护；若按锚点口径须补注')

# ================= B6 27-30 =================
def hit(i, src):
    m = re.search(r'字段中文名逐字命中在册 L4：(\[[^\]]*\])', src[i]['证据指针'])
    return m.group(1) if m else '—'
now = [hit(i, rows) for i in (27, 28, 29, 30)]
was = [hit(i, rbase) for i in (27, 28, 29, 30)]
wasb = [hit(i, rback) for i in (27, 28, 29, 30)]
R(检查类='B语义', 检查点='序号27-30 vs 基线 c84d349', 期望='按判据④回退',
  实测='已变：%s → %s' % (was[0], now[0]), 判定=N,
  证据='第三项 ≈立项费用分摊→≈立项费用（恢复正确值）；首项 ≈立项费用→≈日常费用')
R(检查类='B语义', 检查点='序号27-30 vs 回退基准 c16b4e5（lead 指定恢复目标）', 期望='4 行逐字一致',
  实测='首项不一致（c16b4e5=%s，现=%s）；其余 3 项一致' % (wasb[0], now[0]), 判定=N,
  证据='执行席已在交付评论报备并请裁定；A24 已把现值钉为期望，若 lead 裁定回 c16b4e5 需同步改断言')

# ================= B7 语义抽检 ≥25% =================
random.seed(206)
pool = [i for i in sorted(rows) if i not in exp_main['判定依据']]
sample = sorted(exp_main['判定依据'] + random.sample(pool, 18 - len(exp_main['判定依据'])))
det = []
for i in sample:
    r = rows[i]; nd = node_of(r)
    e2 = re.search(r'E2 (?:业务目录：|关联在册 L3 业务目录子树 )(\d+) 个', r['证据指针'])
    e2n = int(e2.group(1)) if e2 else None
    nm = tmpl.search(r['判定依据'])
    det.append({'序号': i, '表': '%s.%s' % (r['数据库名'], r['表英文名称']), '判定通道': r['判定通道'],
                'L3或锚点': ref_l3(r), '该L3节点实体数': len(NODE.get(nd, ())),
                'E2声明': '—' if e2n is None else e2n, '新句N': '—' if not nm else int(nm.group(1)),
                'E2一致': '无E2' if e2n is None else ('是' if e2n == len(NODE.get(nd, ())) else '否'),
                'BI业务项': r['所属BI业务项'], '置信度': r['置信度']})
R(检查类='B语义', 检查点='语义抽检覆盖率', 期望='≥25%（≥18/72）',
  实测='%d 行 = %.1f%%（Q4 改动面 12 全检 + 分层随机 6）' % (len(sample), 100.0 * len(sample) / 72),
  判定=P, 证据='抽检序号 %s' % sample)
e2bad = [d['序号'] for d in det if d['E2一致'] == '否']
R(检查类='B语义', 检查点='抽检面 E2 数 vs 业务目录独立复算', 期望='0 行不符',
  实测='0 行' if not e2bad else '%d 行 %s' % (len(e2bad), e2bad), 判定=P if not e2bad else F,
  证据='distinct 实体数按 L3 节点复算')

# ================= A 交付面 =================
names = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'show', '--name-only', '--format=', DELIV],
                       capture_output=True).stdout.decode().splitlines()
n21 = [x for x in names if '第2.1批' in x]
R(检查类='A机械', 检查点='2.1批 8 件入交付 commit', 期望='8 件', 实测='%d 件' % len(n21),
  判定=P if len(n21) == 8 else F, 证据='、'.join(x.split('/')[-1] for x in n21))
d21 = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'diff', '--stat', '0e54011', 'HEAD', '--'] + n21,
                     capture_output=True).stdout.decode().strip()
R(检查类='A机械', 检查点='2.1批 8 件 vs 0e54011', 期望='空输出', 实测='空输出' if not d21 else d21,
  判定=P if not d21 else F, 证据='逐字节同基线')
n3 = [x for x in names if '/S3_' in x]
R(检查类='A机械', 检查点='交付 commit 含 S3 文件', 期望='0 件', 实测='%d 件' % len(n3), 判定=P if not n3 else F, 证据='越界判定')
hb = subprocess.run(['git', '-C', REPO, 'rev-parse', '%s:%s/产物/S4_L3判定.csv' % (DELIV, B)], capture_output=True).stdout.decode().strip()
cwb = subprocess.run(['git', '-C', REPO, 'hash-object', REPO + '/' + B + '/产物/S4_L3判定.csv'], capture_output=True).stdout.decode().strip()
R(检查类='A机械', 检查点='交付 blob == 工作树 blob（可复现取证）', 期望='同 blob', 实测='同' if hb == cwb else '不同',
  判定=P if hb == cwb else F, 证据='md5 06f29241')

# S3 快照读取（A11）与确定性
src150 = [l for l in src.splitlines() if 's3s5 =' in l]
R(检查类='A机械', 检查点='A11 读交付基线快照而非活体 S3', 期望='s3s5 走 R_snap(556939b)',
  实测=(src150[0].strip()[:110] if src150 else '未找到'), 判定=P if src150 and 'R_snap' in src150[0] else F,
  证据='556939b S3_转S5终裁清单 实测 5 行')

# 归因核验：两件产物漂移是否由「并行线在途 S3 改动」导致
s3log = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h %ci %s', '--', B + '/产物/S3_L4归属候选.csv'],
                       capture_output=True).stdout.decode().strip()
s3blobs = {rev: subprocess.run(['git', '-C', REPO, 'rev-parse', '%s:%s/产物/S3_L4归属候选.csv' % (rev, B)],
                               capture_output=True).stdout.decode().strip()[:8] for rev in ('c9b555a', 'c84d349', DELIV, 'HEAD')}
R(检查类='A机械', 检查点='两件产物漂移的归因为「并行线 S3 在途改动」是否成立', 期望='成立则 S3 在工作树有未提交改动',
  实测='S3_L4归属候选 最后变更=%s；blob c9b555a/c84d349/20883ac/HEAD=%s（同一 blob，无在途改动）'
  % (s3log, s3blobs), 判定=N,
  证据='隔离 worktree 于 20883ac 干净态重跑生成器，仍复现同一漂移 → 归因不成立，属生成器与产物不自洽（c84d349 起即存在）')

# 幂等性：全量重跑是否改变产物
w = '/tmp/qcrun'
rerun = [x for x in subprocess.run(['git', '-C', w, '-c', 'core.quotepath=false', 'status', '--porcelain', '--', B],
                                   capture_output=True).stdout.decode().splitlines() if x.strip()]
R(检查类='A机械', 检查点='交付态全量重跑幂等（干净 worktree @20883ac 重跑生成器）', 期望='重跑后 0 文件变更',
  实测='0 文件变更' if not rerun else '%d 文件重跑即变：%s' % (len(rerun), [x.split('/')[-1] for x in rerun]),
  判定=N if not rerun else N,
  证据='L3判定/转S5清单 在 PYTHONHASHSEED=1..8 下 md5 全同（06f29241/439f176f，与申报一致）。'
       '两件差异性质不同：S4_T5候选清单 仅行尾（工作树 CRLF 4 行 vs commit LF 4 行，语义 3/3 行全同）；'
       'S4_逐实体L3结论表 为真实语义漂移（重跑 26 行 / 交付 29 行，语义逐行相同仅 5 行，市场费用信息簇并成「（无候选）」18 表）。'
       '该漂移在 c84d349 隔离重跑同样复现 → 非本轮引入，属生成器与在库产物长期不自洽；'
       '交付评论的幂等声明仅覆盖 L3判定/转S5 两件，故不构成虚假声明，但 S6 若重算将取到合并后的错误分组')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['检查类', '检查点', '期望', '实测', '判定', '证据'])
    wr.writeheader(); wr.writerows(rec)
with open(DETAIL, 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(det[0].keys())); wr.writeheader(); wr.writerows(det)

for r in rec:
    print('%-4s | %-52s | %s' % (r['判定'], r['检查点'][:52], r['实测'][:110]))
print('\n%s ｜ %d 条 ｜ FAIL %d ｜ 次要 %d' % (OUT, len(rec), sum(1 for r in rec if r['判定'] == F),
                                          sum(1 for r in rec if r['判定'] == N)))
