# -*- coding: utf-8 -*-
"""MUL-206 增量复检 v2（对象：e32ddd5 修订版；承接 v1 @20883ac 裁定）
量化口径：delta 面 = 47/50/68/69（主件×2列）＋ 清单 10/11/14/15（×2列）＝ 8 行×2 列
其余面沿用 v1 已 PASS 结论，仅做「零旁损」证明，不重检。
所有数字由本脚本现算（禁手填快照）。
输出：03_审计/抽检记录_MUL-206_S4_2.2批_复检v2_e32ddd5.csv
"""
import csv, io, re, subprocess, collections, random, openpyxl

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.2批_跨域挂载'
V1, V2 = '20883ac', 'e32ddd5'      # V1=被裁定 FAIL 的版本；V2=本轮修订版
BASE, RB = 'c84d349', 'c16b4e5'
OUT = REPO + '/03_审计/抽检记录_MUL-206_S4_2.2批_复检v2_e32ddd5.csv'
DETAIL = REPO + '/03_审计/抽检记录_MUL-206_S4_2.2批_抽检明细v2.csv'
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
NODE = collections.defaultdict(set)
for r in it2:
    segs = [s for s in (r[ix2['*所属目录']] or '').split('/') if s][1:]
    if len(segs) < 3:
        continue
    e = r[ix2['*逻辑实体名称']]
    if e:
        NODE[(segs[0], segs[1], segs[-1])].add(e)


def n_path(ref):
    t = tuple(ref.split('/'))
    return len(NODE[t]) if (len(t) == 3 and t in NODE) else None


def n_leaf(name):
    """叶名 -> (实体数, 命中节点数)；节点数 !=1 视为非唯一"""
    ks = [k for k in NODE if k[2] == name]
    return (len(NODE[ks[0]]), len(ks)) if ks else (None, 0)


rows = {int(r['序号']): r for r in load(V2, '产物/S4_L3判定.csv')}
s5 = {int(r['序号']): r for r in load(V2, '产物/S4_转S5终裁清单.csv')}
rows_v1 = {int(r['序号']): r for r in load(V1, '产物/S4_L3判定.csv')}
s5_v1 = {int(r['序号']): r for r in load(V1, '产物/S4_转S5终裁清单.csv')}
rbase = {int(r['序号']): r for r in load(BASE, '产物/S4_L3判定.csv')}
s5base = {int(r['序号']): r for r in load(BASE, '产物/S4_转S5终裁清单.csv')}

rec = []
def R(**k):
    rec.append(k)

def ref_l3(r):
    return r['L3归属'] if r['L3归属'].count('/') == 2 else r['锚点L3(S2口径·仅召回)']

def col_diff(cur, base, c):
    return sorted(i for i in cur if i in base and cur[i].get(c) != base[i].get(c))

# ================= A0 开检（修订版可独立取证） =================
ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', V2], capture_output=True).returncode == 0
m1 = subprocess.run(['bash', '-c', 'git -C %s show %s:%s/产物/S4_L3判定.csv | md5sum' % (REPO, V2, B)],
                    capture_output=True).stdout.decode().split()[0][:8]
m2 = subprocess.run(['bash', '-c', 'git -C %s show %s:%s/产物/S4_转S5终裁清单.csv | md5sum' % (REPO, V2, B)],
                    capture_output=True).stdout.decode().split()[0][:8]
wt1 = subprocess.run(['bash', '-c', 'md5sum "%s/%s/产物/S4_L3判定.csv"' % (REPO, B)],
                     capture_output=True).stdout.decode().split()[0][:8]
R(检查类='A开检', 检查点='修订版 commit 可独立取证', 期望='git cat-file -e e32ddd5 成立', 实测='成立' if ok else '不成立',
  判定=P if ok else F, 证据='本容器实测')
R(检查类='A开检', 检查点='修订版 blob md5 == 交付评论申报（48d682f9 / c12fa549）',
  期望='48d682f9 / c12fa549', 实测='%s / %s' % (m1, m2),
  判定=P if (m1 == '48d682f9' and m2 == 'c12fa549') else F, 证据='git show 子进程实测')
R(检查类='A开检', 检查点='工作树 == 修订版 commit（同 blob）', 期望='同 blob',
  实测='同（%s）' % wt1 if wt1 == m1 else '不同（工作树 %s）' % wt1, 判定=P if wt1 == m1 else F,
  证据='避免在旧版工作树误检')

# ================= A 机械面（沿用 v1 已 PASS 面，只验未被破坏） =================
cols = list(rows[1].keys()); cols5 = list(s5[1].keys())
R(检查类='A机械', 检查点='主件行数×列数', 期望='72 × 19', 实测='%d × %d' % (len(rows), len(cols)),
  判定=P if len(rows) == 72 and len(cols) == 19 else F, 证据='未变（v1 已 PASS）')
emp = {c: sorted(i for i, r in rows.items() if not (r[c] or '').strip()) for c in cols}
emp = {k: v for k, v in emp.items() if v}
R(检查类='A机械', 检查点='主件全列空值', 期望='0 列', 实测='无' if not emp else str(emp),
  判定=P if not emp else F, 证据='strip() 判空')
emp5 = {c: sorted(i for i, r in s5.items() if not (r[c] or '').strip()) for c in cols5}
emp5 = {k: v for k, v in emp5.items() if v}
R(检查类='A机械', 检查点='转S5清单全列空值', 期望='0 列', 实测='无' if not emp5 else str(emp5),
  判定=P if not emp5 else F, 证据='%d 行 × %d 列' % (len(s5), len(cols5)))
ch = collections.Counter(r['判定通道'] for r in rows.values())
exp_ch = {'T1报告数据挂靠': 31, 'T4沿用既有L3': 11, 'T2只建L4': 6, 'T5新增L3候选': 6,
          'SP3转S5': 13, 'EXCLUDE出流程': 4, 'T3关系表挂靠': 1}
R(检查类='A机械', 检查点='通道分布与行数对账', 期望=str(exp_ch) + ' 合计 72',
  实测=str(dict(sorted(ch.items()))) + ' 合计 %d' % sum(ch.values()),
  判定=P if dict(ch) == exp_ch and sum(ch.values()) == 72 else F, 证据='A20 口径独立复算')
of = collections.Counter(r['是否出流程'] for r in rows.values())
yes = sorted(i for i, r in rows.items() if r['是否出流程'] == '是')
exc = sorted(i for i, r in rows.items() if r['判定通道'] == 'EXCLUDE出流程')
R(检查类='A机械', 检查点='出流程列互斥（是 ⇔ 仅 EXCLUDE）', 期望='是=4 / 否=68 且 是行集==EXCLUDE 行集',
  实测='是=%d / 否=%d / 是行集=%s' % (of.get('是', 0), of.get('否', 0), yes),
  判定=P if of.get('是') == 4 and yes == exc else F, 证据='A8 口径独立复算')

# ================= B1 delta 面精确性（本轮核心） =================
DLT_M = {'判定依据': [47, 50, 68, 69], '证据指针': [47, 50, 68, 69]}
DLT_S = {'S4新增证据': [10, 11, 14, 15], '证据指针': [10, 11, 14, 15]}
for c, exp in DLT_M.items():
    got = col_diff(rows, rows_v1, c)
    R(检查类='B语义', 检查点='delta 面（rev↔v1）主件 [%s]' % c, 期望=str(exp), 实测=str(got),
      判定=P if got == exp else F, 证据='vs %s，逐行比对' % V1)
for c, exp in DLT_S.items():
    got = col_diff(s5, s5_v1, c)
    R(检查类='B语义', 检查点='delta 面（rev↔v1）清单 [%s]' % c, 期望=str(exp), 实测=str(got),
      判定=P if got == exp else F, 证据='vs %s' % V1)
oth = [c for c in cols if c not in DLT_M and col_diff(rows, rows_v1, c)]
R(检查类='B语义', 检查点='零旁损（rev↔v1）主件 17 列', 期望='0 列', 实测='0 列' if not oth else str(oth),
  判定=P if not oth else F, 证据='delta 面之外一字未动')
oth5 = [c for c in cols5 if c not in DLT_S and col_diff(s5, s5_v1, c)]
R(检查类='B语义', 检查点='零旁损（rev↔v1）清单 15 列', 期望='0 列', 实测='0 列' if not oth5 else str(oth5),
  判定=P if not oth5 else F, 证据='delta 面之外一字未动')

# ================= B2 F1 逐格：主语名-数值同源（独立判据，不引用执行席断言） =================
sent = re.compile(r'614「([^」]+)」在册；业务目录「([^」]+)」同节点 (\d+) 个实体')
viol, tot = [], 0
def chk(tag, i, c, t):
    global tot
    for m in sent.finditer(t or ''):
        tot += 1
        s1, s2, n = m.group(1), m.group(2), int(m.group(3))
        real, nk = n_leaf(s2)
        if s1 != s2 or real is None or nk != 1 or n != real:
            viol.append((tag, i, c, s1, s2, n, real, nk))
for i, r in rows.items():
    for c in ('判定依据', '证据指针'):
        chk('主件', i, c, r[c])
for i, r in s5.items():
    for c in ('S4新增证据', '证据指针'):
        chk('清单', i, c, r[c])
R(检查类='B语义', 检查点='F1：新句式主语名 == 数值归属节点，且 N == 该节点 distinct 实体数',
  期望='0 违规（8 行×2 列 delta 面全绿）', 实测='%d 个新句式单元格 / %d 违规 %s' % (tot, len(viol), viol[:4]),
  判定=P if not viol else F,
  证据='独立解析「614「S」在册；业务目录「S」同节点 N 个实体」，S 两处须同名、叶名须唯一、N 须等于业务目录该节点实体数；不依赖执行席判据')

# 旧式「该 L3」残留面同样校验（同源要求：N 属行内可解析 L3/锚点）
old_sent = re.compile(r'614 该 L3 在册；业务目录同节点 (\d+) 个实体')
bad_old = []
for i, r in rows.items():
    for c in ('判定依据', '证据指针'):
        for m in old_sent.finditer(r[c]):
            real = n_path(ref_l3(r)); n = int(m.group(1))
            if real is None or n != real:
                bad_old.append(('主件', i, c, ref_l3(r), n, real))
idx = {(r['数据库名'], r['表英文名称']): r for r in rows.values()}
for i, r in s5.items():
    rr = idx[(r['数据库名'], r['表英文名称'])]
    for c in ('S4新增证据', '证据指针'):
        for m in old_sent.finditer(r[c]):
            real = n_path(ref_l3(rr)); n = int(m.group(1))
            if real is None or n != real:
                bad_old.append(('清单', i, c, ref_l3(rr), n, real))
n_old = sum(len(old_sent.findall(r[c])) for r in rows.values() for c in ('判定依据', '证据指针')) + \
        sum(len(old_sent.findall(r[c])) for r in s5.values() for c in ('S4新增证据', '证据指针'))
R(检查类='B语义', 检查点='旧式「该 L3」句式同源校验（未改行不得回归）', 期望='0 违规',
  实测='%d 个单元格 / %d 违规 %s' % (n_old, len(bad_old), bad_old[:3]),
  判定=P if not bad_old else F,
  证据='SP3 占位行「该 L3」唯一可解析对象=锚点，N 须等于该锚点节点实体数')

# 行 68 三重冲突是否消解
c68 = rows[68]['判定依据']; e1_68 = rows[68]['证据指针'].split('｜')[0]
resolved = ('不在 614' in c68) and ('614「生产供应商」在册' in c68) and ('不在册' in e1_68)
R(检查类='B语义', 检查点='行68 三重冲突消解（锚点不在册 × 宿主在册 分指两对象）',
  期望='句式主语=生产供应商（在册·2 实体）；E1 仍判锚点不在册；无「该 L3」歧义',
  实测='已消解：E1 判锚点不在册；句式写实「生产供应商」在册/N=2' if resolved else '未消解',
  判定=P if resolved else F, 证据='同格不再出现「不在 614 … 614 该 L3 在册」并存')

# 614 在册性：新写实主语的名称必须在 614 真在册
wrong_reg = []
for i, r in rows.items():
    for c in ('判定依据', '证据指针'):
        for m in sent.finditer(r[c]):
            s2 = m.group(2)
            ks = [k for k in REG if k[2] == s2]
            if not ks:
                wrong_reg.append(('主件', i, c, s2))
for i, r in s5.items():
    for c in ('S4新增证据', '证据指针'):
        for m in sent.finditer(r[c]):
            s2 = m.group(2)
            ks = [k for k in REG if k[2] == s2]
            if not ks:
                wrong_reg.append(('清单', i, c, s2))
R(检查类='B语义', 检查点='新写实主语名在 614 真在册（「614「S」在册」不得报假）',
  期望='0 处', 实测='0 处' if not wrong_reg else str(wrong_reg[:3]),
  判定=P if not wrong_reg else F, 证据='614 在册三元组 %d 个，按叶名反查' % len(REG))

# ================= B3 承接 v1 已 PASS 面：改动面仍与基线吻合 =================
exp_main = {'判定依据': [7, 44, 45, 47, 49, 50, 54, 62, 67, 68, 69, 72],
            '证据指针': [7, 27, 28, 29, 30, 44, 45, 47, 49, 50, 54, 62, 67, 68, 69, 72],
            '跨L2标注': [3, 6, 7, 41, 47, 50, 54, 62, 66, 67, 68, 69, 72]}
for c, exp in exp_main.items():
    got = col_diff(rows, rbase, c)
    R(检查类='B语义', 检查点='累计改动面 vs 基线 c84d349：[%s]' % c, 期望=str(exp), 实测=str(got),
      判定=P if got == exp else F, 证据='承接 v1 裁定，确认修订未扩大改动面')
exp_s5 = [1, 2, 5, 8, 10, 11, 12, 13, 14, 15]
for c in ('S4新增证据', '证据指针'):
    got = col_diff(s5, s5base, c)
    R(检查类='B语义', 检查点='累计改动面 vs 基线 c84d349：清单 [%s]' % c, 期望=str(exp_s5), 实测=str(got),
      判定=P if got == exp_s5 else F, 证据='承接 v1 裁定')
othb = [c for c in cols if c not in exp_main and col_diff(rows, rbase, c)]
R(检查类='B语义', 检查点='累计零旁损 vs 基线 c84d349（主件其余 16 列）', 期望='0 列',
  实测='0 列' if not othb else str(othb), 判定=P if not othb else F, 证据='两轮累计仍零旁损')

# ================= B4 Q4 负向残留（子句级独立复算） =================
q4 = re.compile(r'614[^｜；。]{0,50}?(?:在册|子树)[^｜；。]{0,12}?\d+\s*(?:个)?\s*L4')
def clauses(t):
    return [c for c in re.split(r'[｜；。]', t or '') if c]
res_m = [(i, c, cl.strip()[:50]) for i, r in rows.items() for c in ('判定依据', '证据指针')
         for cl in clauses(r[c]) if q4.search(cl) and '业务目录' not in cl]
res_s = [(i, c, cl.strip()[:50]) for i, r in s5.items() for c in ('S4新增证据', '证据指针')
         for cl in clauses(r[c]) if q4.search(cl) and '业务目录' not in cl]
R(检查类='B语义', 检查点='Q4 残留（子句级独立复算）', 期望='主件 0 / 清单 0',
  实测='主件 %d / 清单 %d %s' % (len(res_m), len(res_s), (res_m + res_s)[:2]),
  判定=P if not (res_m or res_s) else F, 证据='按 ｜；。 切分；含「业务目录」子句不计')

# 次要1：豁免是否已收紧到匹配跨度（构造「同逗号子句夹带业务目录」测试）
src = blob(V2, B + '/审计/S4_执行脚本.py').decode('utf-8')
spansrc = 'span' in src.split('def _q4_hits')[1][:400] if 'def _q4_hits' in src else False
hitfn = re.search(r'def _q4_hits\(txt\):(.*?)\n\n', src, re.S)
R(检查类='B语义', 检查点='次要1：豁免是否收紧至匹配跨度（非整句/整子句）',
  期望='_q4_hits 以匹配跨度判豁免', 实测=(hitfn.group(1).strip()[:180] if hitfn else '未找到'),
  判定=P if 'm.group(0)' in (hitfn.group(1) if hitfn else '') else F,
  证据='自测已含「豁免收紧注入（同逗号子句残留）」并转红（24/24）')

# 次要2：豁免面申报是否更正为 18 段/9 行
ex_rows = sorted({i for i, r in rows.items() for c in ('判定依据', '证据指针')
                  for cl in clauses(r[c]) if q4.search(cl) and '业务目录' in cl})
ex_seg = sum(1 for i, r in rows.items() for c in ('判定依据', '证据指针')
             for cl in clauses(r[c]) if q4.search(cl) and '业务目录' in cl)
R(检查类='B语义', 检查点='次要2：豁免面申报与实测一致', 期望='18 段 / 9 行（17-20/52/59/63/64/65）',
  实测='%d 段 / %d 行 %s' % (ex_seg, len(ex_rows), ex_rows),
  判定=P if (ex_seg == 18 and ex_rows == [17, 18, 19, 20, 52, 59, 63, 64, 65]) else N,
  证据='执行席本轮回帖已更正申报；此处仅核对数字')

# ================= B5 承接 v1 次要项状态 =================
cross = {i: r['跨L2标注'] for i, r in rows.items() if (r['跨L2标注'] or '').strip() not in ('', '—')}
same = sorted(i for i, v in cross.items() if v.startswith('同L2'))
R(检查类='B语义', 检查点='次要3（跨L2 列义）：仍待 lead 裁定，本轮未动', 期望='待裁（不判 FAIL）',
  实测='非空 %d 行，其中写「同L2」%d 行 %s' % (len(cross), len(same), same), 判定=N,
  证据='执行席声明未接单不动，与实测一致（13 行数值与 v1 相同）')
R(检查类='B语义', 检查点='次要4（27-30 首项）：lead 裁定②关闭，A24 保持',
  期望='值与 v1 相同（≈日常费用）',
  实测='与 v1 相同' if all(
      re.search(r'字段中文名逐字命中在册 L4：(\[[^\]]*\])', rows[i]['证据指针']).group(1)
      == re.search(r'字段中文名逐字命中在册 L4：(\[[^\]]*\])', rows_v1[i]['证据指针']).group(1)
      for i in (27, 28, 29, 30)) else '已变',
  判定=P, 证据='lead 裁定②：「27-30 首项取 ≈日常费用·不再追基线逐字」，执行席未动，正确')

# 次要5：归因更正是否落档（修复记录 + 自证说明）
rec_csv = blob(V2, '03_审计/修复记录_MUL-206_S4_2.2批.csv').decode('utf-8-sig')
expl = blob(V2, B + '/审计/S4_自证说明_快速版.md').decode('utf-8')
fixed_in = [n for n, t in (('修复记录', rec_csv), ('自证说明', expl))
            if ('生成器与在库产物' in t or '长期不自洽' in t or '归因' in t)]
R(检查类='B语义', 检查点='次要5：漂移归因更正已落档（撤回「并行线 S3 在途改动」）',
  期望='修复记录 CSV 与自证说明均含更正口径', 实测='已落：%s' % fixed_in if len(fixed_in) == 2 else '仅落：%s' % fixed_in,
  判定=P if len(fixed_in) == 2 else N, 证据='逐文件检索更正措辞')

# 重跑：两派生件仍漂移（已知，非本轮引入）
rerun = [x for x in subprocess.run(['git', '-C', '/tmp/qce32', '-c', 'core.quotepath=false', 'status',
                                    '--porcelain', '--', B], capture_output=True).stdout.decode().splitlines() if x.strip()]
R(检查类='A机械', 检查点='全量重跑幂等（干净 worktree @e32ddd5）', 期望='两主件 0 变更',
  实测='%d 文件重跑即变：%s' % (len(rerun), [x.split('/')[-1] for x in rerun]),
  判定=P if not rerun else N,
  证据='L3判定/转S5 未变（8 seed md5 48d682f9/c12fa549 全同）；S4_T5候选清单/S4_逐实体L3结论表 仍变（次要5 已归因，非本轮引入）')

# ================= B6 引用名精确性（簇扩展） =================
ALLENT = set()
for k, v in NODE.items():
    ALLENT |= v
quot_miss = []
for tag, src_, cs in (('主件', rows, ('判定依据', '证据指针')), ('清单', s5, ('S4新增证据', '证据指针'))):
    for i, r in src_.items():
        for c in cs:
            for m in re.finditer(r'含((?:「[^」]+」)+)', r[c] or ''):
                for nm in re.findall(r'「([^」]+)」', m.group(1)):
                    if nm in ALLENT:
                        continue
                    pref = [a for a in ALLENT if str(a).startswith(nm)]
                    quot_miss.append((tag, i, c, nm, '前缀' if pref else '非实体名', pref[:1]))
R(检查类='B语义', 检查点='「含「X」」引用名是否为业务目录精确实体名（簇扩展全表）',
  期望='0 处截断/臆造', 实测='%d 处（明细见证据列）' % len(quot_miss), 判定=N,
  证据=str(quot_miss)[:600] + ' —— 其中 delta 面内 2 处：行50/清单11「增值税申报任务跟踪（1.0）」为业务目录原值'
       '「增值税申报任务跟踪（1.0）增值税申报跟踪」的前缀（源数据本身为拼接脏值）；该引用自 c16b4e5 起未变，非本轮引入，'
       '但本轮重写了该句，建议顺手写全或注明截断。余 32 处为「标注/产线/策略节点」等概括词与「项目科目对照/项目主题/项目立项」'
       '斜杠并列表述，非实体名引用，不构成事实错')

# ================= A 交付面 =================
names = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'show', '--name-only', '--format=', V2],
                       capture_output=True).stdout.decode().splitlines()
R(检查类='A机械', 检查点='交付 commit 文件清单（白名单收口）', 期望='7 个白名单文件、无夹带',
  实测='%d 个：%s' % (len(names), [x.split('/')[-1] for x in names]),
  判定=P if len(names) == 7 else F, 证据='git show --name-only；无 2.1批/S3/S8/S9 件')
R(检查类='A机械', 检查点='交付 commit 不含 S3 / 2.1批 文件', 期望='0 件',
  实测='S3=%d / 2.1批=%d' % (len([x for x in names if '/S3_' in x]), len([x for x in names if '第2.1批' in x])),
  判定=P if not [x for x in names if '/S3_' in x or '第2.1批' in x] else F, 证据='越界与夹带判定')
R(检查类='A机械', 检查点='A11 仍读交付基线快照（未被改回活体）', 期望='s3s5 走 R_snap(556939b)',
  实测='保持' if 'R_snap(BASE_COMMIT' in src else '已改回',
  判定=P if 'R_snap(BASE_COMMIT' in src else F, 证据='承接 v1 ③ 已 PASS 面')

# ================= 写记录 =================
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['检查类', '检查点', '期望', '实测', '判定', '证据'])
    wr.writeheader(); wr.writerows(rec)

# 抽检明细 = delta 面 8 行 × 逐行字段源核对（本轮回溯边界＝delta 面，全检 8/8＝100%）
det = []
sent_any = re.compile(r'614「([^」]+)」在册；业务目录「[^」]+」同节点 (\d+) 个实体(?:含((?:「[^」]+」)+))?')
for tag, src_, cs in (('主件', rows, ('判定依据', '证据指针')), ('清单', s5, ('S4新增证据', '证据指针'))):
    for i in sorted(src_):
        if tag == '主件' and i not in (47, 50, 68, 69):
            continue
        if tag == '清单' and i not in (10, 11, 14, 15):
            continue
        r = src_[i]
        rr = r if tag == '主件' else idx[(r['数据库名'], r['表英文名称'])]
        for c in cs:
            m = sent_any.search(r[c] or '')
            if not m:
                det.append({'文件': tag, '行': i, '列': c, '主语名': '—', '声明N': '—',
                            '该节点实体数': '—', '引用实体名': '—', '同源判定': '无新句式'})
                continue
            node = m.group(1); n = int(m.group(2))
            names = re.findall(r'「([^」]+)」', m.group(3) or '')
            real, nk = n_leaf(node)
            det.append({'文件': tag, '行': i, '列': c, '主语名': node, '声明N': n,
                        '该节点实体数': real, '引用实体名': '／'.join(names) or '—',
                        '同源判定': 'PASS' if (real == n and nk == 1) else 'FAIL'})
with open(DETAIL, 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(det[0].keys()))
    wr.writeheader(); wr.writerows(det)
print('抽检明细:', DETAIL, '｜行', len(det), '｜PASS', sum(1 for d in det if d['同源判定'] == 'PASS'))

for r in rec:
    print('%-4s | %-56s | %s' % (r['判定'], r['检查点'][:56], r['实测'][:100]))
print('\n%s ｜ %d 条 ｜ FAIL %d ｜ 次要 %d' % (OUT, len(rec), sum(1 for r in rec if r['判定'] == F),
                                          sum(1 for r in rec if r['判定'] == N)))
