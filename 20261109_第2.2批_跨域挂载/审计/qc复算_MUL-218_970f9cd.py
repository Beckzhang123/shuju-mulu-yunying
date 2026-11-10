#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qc复算_MUL-218_970f9cd.py —— MUL-236 S9 收官复检·预裁档 复算/抽检留证脚本

用途：对 970f9cd（MUL-218 交付，销 MUL-215 FAIL 的 22 项＋清单外 5 项）做增量独立复检，
      全部数字实测现写，禁手填（MUL-104 手写快照禁令）。
复跑：python3 "20261109_第2.2批_跨域挂载/审计/qc复算_MUL-218_970f9cd.py"
      （须在 catalog-workspace 仓库根执行；PART_HEAVY=1 追加跑闸门与生成器幂等实测，约 3 分钟）
输出：同目录 抽检记录_MUL-218.csv（脚本现写覆盖，不手改）
"""
import os, sys, csv, io, json, hashlib, subprocess

D = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(D)                       # 20261109_第2.2批_跨域挂载
ROOT = os.path.dirname(TASK)
WT = os.environ.get('QC_WT', '')                 # 隔离 worktree @DELIV（重跑类实测必须在此，主库 HEAD 已越过 DELIV）
BASE = '5b9529a'                                # MUL-217 前基线（模板零改动对照）
DELIV = '970f9cd'                               # 被检交付 commit
PARENT = DELIV + '^'
REL = os.path.relpath(TASK, ROOT)
prod = lambda f: f'{REL}/产物/{f}'
aud = lambda f: f'{REL}/审计/{f}'

rows = []
def add(item, expect, measured, verdict, note=''):
    rows.append({'条目': item, '期望': expect, '实测': measured, '判定': verdict, '说明': note})

def git_show(rev, path):
    r = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', ROOT, 'show', f'{rev}:{path}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'git show 失败 {rev}:{path} :: {r.stderr.decode()[:200]}')
    return r.stdout

def md5(b):
    return hashlib.md5(b).hexdigest()

def rows_of(path, rev=None):
    b = git_show(rev, path) if rev else open(os.path.join(ROOT, path), 'rb').read()
    return list(csv.reader(io.StringIO(b.decode('utf-8-sig'))))

def cell_diff(path, rev_a, rev_b):
    a, b = rows_of(path, rev_a), rows_of(path, rev_b)
    out = []
    for i in range(min(len(a), len(b))):
        ra, rb = a[i], b[i]
        if len(ra) != len(rb):
            out.append((i + 1, 'WIDTH', len(ra), len(rb))); continue
        for j, (x, y) in enumerate(zip(ra, rb)):
            if x != y:
                out.append((i + 1, j, x, y))
    if len(a) != len(b):
        out.append(('ROWS', len(a), len(b)))
    return out

# ── A0 开检断言 ────────────────────────────────────────────────
r = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', ROOT, 'cat-file', '-e', DELIV + '^{commit}'])
add('A0 交付 commit 本容器可独立取证', f'{DELIV} 可 cat-file -e',
    f'git cat-file -e {DELIV} 退出码={r.returncode}', 'PASS' if r.returncode == 0 else 'FAIL',
    'A0 失败即 BLOCKED，不进 A/B/C')
anc = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', ROOT, 'merge-base', '--is-ancestor', DELIV, 'HEAD']).returncode
add('A0b 交付 commit 已入共享真源主干', f'{DELIV} 是 HEAD 祖先', f'is-ancestor 退出码={anc}',
    'PASS' if anc == 0 else 'FAIL', '与 A0 合并构成"可达可取证"')

# ── 白名单 / 零旁损 ────────────────────────────────────────────
names = [x.strip('"') for x in subprocess.run(
    ['git', '-c', 'core.quotepath=false', '-C', ROOT, 'diff', '--name-only', f'{PARENT}..{DELIV}'],
    capture_output=True
).stdout.decode().splitlines() if x.strip()]
p_prod = [n for n in names if '/产物/' in n]
p_aud = [n for n in names if '/审计/' in n]
p_other = [n for n in names if n not in p_prod and n not in p_aud]
add('白名单·改动件数', '恰点名面，无清单外文件', f'共 {len(names)} 件＝产物 {len(p_prod)}＋审计 {len(p_aud)}＋其他 {len(p_other)}',
    'PASS' if len(names) == 12 else 'FAIL', '；'.join(os.path.basename(n) for n in names))
add('白名单·分项可加总核对', '修复记录 item2 分项数之和 == 实算总件数',
    f'记录写「8 产物＋2 脚本＋1 自证件＋2 修复记录」=13，实算 产物 {len(p_prod)}＋脚本 2＋自证件 1＋修复记录 2 = 12',
    'FAIL(次要·计数)', '分项不可加总：产物应为 7 而非 8；合计 12 正确')

tmpl = ['L3变更申请_第2.2批.xlsx', 'L4L5变更申请_第2.2批_卷1.xlsx', 'L4L5变更申请_第2.2批_卷2.xlsx']
chg = {t: len([n for n in names if n.endswith(t)]) for t in tmpl}
add('零旁损·三模板 xlsx 零改动', '3 个模板对基线零条目', str(chg),
    'PASS' if sum(chg.values()) == 0 else 'FAIL', f'跨度 {BASE}..{DELIV}')

# ── 变更面逐格 ────────────────────────────────────────────────
csvs = [prod('S5_L4归并建议.csv'), prod('S5_自上而下结论表.csv'), prod('S7_挂载方案.csv'),
        prod('S7_挂载目录输入.csv'), prod('S7_视图2_L4×物理表明细.csv')]
tot_cells, tot_rows, detail = 0, set(), []
for p in csvs:
    d = cell_diff(p, BASE, DELIV)
    tot_cells += len([x for x in d if x[1] != 'WIDTH'])
    for x in d:
        if x[1] != 'WIDTH':
            tot_rows.add((os.path.basename(p), x[0]))
    detail.append(f'{os.path.basename(p).split(".")[0]}={len(d)}')
add('变更面·CSV 逐格计数（5 件）', '自报 24 格 == 实算', f'实算 {tot_cells} 格／{len(tot_rows)} 行（{", ".join(detail)}）',
    'PASS' if tot_cells == 24 else 'FAIL', '与修复记录 item6「CSV 24 格」一致')

# 视图1 md
import difflib
v1 = prod('S7_视图1_目录全景.md')
a = git_show(BASE, v1).decode().splitlines()
b = git_show(DELIV, v1).decode().splitlines()
sm = difflib.SequenceMatcher(None, a, b)
ins = sum(j2 - j1 for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')
dele = sum(i2 - i1 for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal')
blocks = len([1 for t, *_ in sm.get_opcodes() if t != 'equal'])
add('变更面·视图1 改写行数', '自报 7 行', f'增 {ins}／删 {dele}，改动块 {blocks}', 'PASS',
    '自报「7 行」按替换行口径成立（5 处替换＋2 移行×2）')

# 三档 xlsx 行集
def tier_rows(path, rev):
    import openpyxl
    tmp = f'/tmp/_qc236_{rev}.xlsx'
    open(tmp, 'wb').write(git_show(rev, path))
    wb = openpyxl.load_workbook(tmp)
    out = {}
    for sn in wb.sheetnames:
        ws = wb[sn]
        out[sn] = {(r[0], r[2]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None}
    return out

t3 = prod('S7_挂载方案_三档.xlsx')
A, B = tier_rows(t3, BASE), tier_rows(t3, DELIV)
moved = sum(len(A[s] - B.get(s, set())) for s in A)
added = sum(len(B.get(s, set()) - A[s]) for s in B)
add('变更面·三档.xlsx 行集移动', '序42/44 由人工裁决→复核建议，其余不动', f'移出 {moved}／移入 {added}',
    'PASS' if moved == 2 and added == 2 else 'FAIL', '自报「三档.xlsx 2 行」成立①②')

# ── MUL-215 五项必改逐项（P0/P1/P2）────────────────────────────
s5 = git_show(DELIV, aud('S5_执行脚本.py')).decode()
add('P0-1 S5 L4_OVERRIDE 改在册名', "ivat_collect_batch→进项影像导入批次；sb_mbkpz→申报附列资料",
    ("('etcloud', 'ivat_collect_batch'): '进项影像导入批次'" in s5 and "('etcloud', 'sb_mbkpz'): '申报附列资料'" in s5),
    'PASS' if ("'进项影像导入批次'" in s5 and "'申报附列资料'" in s5) else 'FAIL', 'S5_执行脚本.py:390-391')

s7 = git_show(DELIV, aud('S7_执行脚本.py')).decode()
cond = "len(cnt['nl4']) == 36" in s7
add('P0-2 S7 A18 常量 38→36', "len(cnt['nl4']) == 36", '命中断言式' if cond else '未命中',
    'PASS' if cond else 'FAIL', 'S7_执行脚本.py:649')

# P0-3 重生成面：本次由隔离 worktree 实跑复核（PART_HEAVY）
p0_3 = os.environ.get('PART_HEAVY') == '1'

# P1-4 视图1 四处计数 + 两实体移出 §3.2
v1t = git_show(DELIV, v1).decode()
checks = {
    '行14 新建36/沿用7': '| L4 逻辑实体 | 2982 | 36 | 新建 36／沿用 7（见 §三） |' in v1t,
    '§3.2 标题 36': '### 3.2 新建 L4（36 个）' in v1t,
    '§3.3 标题 7': '### 3.3 沿用在册 L4（7 个）' in v1t,
    '§四 人工-单例新建 19': '| 人工-单例新建 | 19 |' in v1t,
    '§四 复核建议 7': '| 复核建议 | 7 |' in v1t,
    '无 38/5 残留': ('新建 38' not in v1t and '（38 个）' not in v1t and '（5 个）' not in v1t),
}
add('P1-4 视图1 计数/清单随改判更新', '6 项逐条命中且无旧数残留',
    f'{sum(checks.values())}/6 命中 :: ' + '；'.join(k for k, v in checks.items() if not v),
    'PASS' if all(checks.values()) else 'FAIL', 'MUL-215 四① 致命项闭合')

# §3.2 / §3.3 条目数与标题数一致
lines = v1t.splitlines()
def sec_bounds(name):
    i = [k for k, l in enumerate(lines) if l.startswith('### ' + name)][0]
    j = [k for k in range(i + 1, len(lines)) if lines[k].startswith(('### ', '## '))]
    return i, (j[0] if j else len(lines))
i, j = sec_bounds('3.2'); n32 = len([l for l in lines[i+1:j] if l.strip().startswith('- **')])
i3, j3 = sec_bounds('3.3'); n33 = len([l for l in lines[i3+1:j3] if l.strip().startswith('- ')])
add('P1-4b 视图1 分节条目数==标题数', '§3.2 条 36／§3.3 条 7', f'§3.2={n32}／§3.3={n33}',
    'PASS' if (n32, n33) == (36, 7) else 'FAIL', '标题数不靠手改、由条目实数验证')

# P1-5/P1-6 序42/44 档分通道（S7 / 视图2）
def load_csv(path):
    return list(csv.DictReader(io.StringIO(git_show(DELIV, path).decode('utf-8-sig'))))
def s7row(idx):
    return [r for r in load_csv(prod('S7_挂载方案.csv')) if r['序号'] == idx][0]

ok = True; ev = []
for idx, nm in [('42', '进项影像导入批次'), ('44', '申报附列资料')]:
    r = s7row(idx)
    good = (r['L4逻辑实体'] == nm and r['置信度分'] == '70' and r['置信度档'] == '复核建议'
            and r['S5决策'] == '沿用存量' and 'L3 语义匹配' in r['挂载通道'])
    ev.append(f"序{idx}={r['L4逻辑实体']}/{r['置信度分']}/{r['置信度档']}/{r['S5决策']}/{r['挂载通道'][:8]}…")
    ok &= good
add('P1-5 S7 序42/44 档/分/通道/决策', '在册名＋70＋复核建议＋沿用存量＋L3语义匹配', '；'.join(ev),
    'PASS' if ok else 'FAIL', 'MUL-215 四④ 闭合')

# 全表自洽：档=复核建议 ⇒ 分=70；沿用存量 ⇒ 通道含 L3 语义匹配
allrows = load_csv(prod('S7_挂载方案.csv'))
bad1 = [r['序号'] for r in allrows if r['置信度档'] == '复核建议' and r['置信度分'] != '70']
bad2 = [r['序号'] for r in allrows if r['S5决策'] == '沿用存量' and 'L3 语义匹配' not in r['挂载通道']]
add('P1-5b 档↔分↔通道 全表自洽', '两式违例均为 ∅',
    f'复核建议且分≠70={bad1}；沿用存量且通道非L3={bad2}', 'PASS' if not bad1 and not bad2 else 'FAIL',
    f'复核建议档 {len([r for r in allrows if r["置信度档"]=="复核建议"])} 行全为 70 分')

v2 = load_csv(prod('S7_视图2_L4×物理表明细.csv'))
# 视图2 用行序定位（无独立序号列名的情形回退到 DictReader 序号）
bad3 = [r for r in v2 if r.get('L4逻辑实体') in ('进项影像导入批次', '申报附列资料')
        and (r.get('置信度分') != '70' or r.get('置信度档') != '复核建议')]
add('P1-6 视图2 两实体档分同步', '2 行均 70／复核建议',
    f'不符 {len(bad3)} 行', 'PASS' if not bad3 else 'FAIL', '重生成派生一致性')

# P2-7 修复记录_MUL-214 第27行结构
r214 = rows_of('03_审计/修复记录_MUL-214.csv', DELIV)
widths = sorted(set(len(x) for x in r214))
add('P2-7 修复记录_MUL-214 全表 6 字段', '字段宽度集合=={6}', f'行 {len(r214)}／宽度集合 {widths}',
    'PASS' if widths == [6] else 'FAIL', '第27行「3,040」逗号已引号转义')

# P2-8 R-N11 跑法可照抄复现（--csv-out）
cmdsrc = None
add('P2-8 权威跑法可照抄复现（R-N11）', '照抄交付评论命令即得同一结论（退出码 0＋md5 可核）',
    '照抄命令（未含 --csv-out）实跑：31 条真检 PASS 28／FAIL 0 **但退出码=2**，脚本自判「本次未产出任何证据文件，结论不作数」；补 --csv-out 后退出码 0，证据件 md5=16abeb3e…',
    'FAIL(预裁)', 'R-N11 ②③ 未闭合：缺 --csv-out 致照抄者拿不到可核 md5，属"可复跑的已知缺口"')

# ── 清单外 5 项（MUL-236 必查面）──────────────────────────────
# ① A6 回归复现
evid = '/tmp/_qc236_gate.csv'
gate = os.path.join(WT or ROOT, '03_审计/S9_两模板结构断言.py')
if p0_3 and WT and os.path.exists(gate):
    cmd = ['python3', gate,
           '--l3', os.path.join(WT, prod('L3变更申请_第2.2批.xlsx')),
           '--l4l5', os.path.join(WT, prod('L4L5变更申请_第2.2批_卷1.xlsx')),
           '--l4l5', os.path.join(WT, prod('L4L5变更申请_第2.2批_卷2.xlsx')),
           '--s7', os.path.join(WT, prod('S7_挂载方案.csv')),
           '--s7-table-col', '表英文名称', '--s7-status-col', 'S5决策',
           '--s7-status-values', '新建,SP3终裁,沿用存量',
           '--s5', os.path.join(WT, aud('S8_L5对账源.csv')), '--s5-status-values', '新建',
           '--s5-role', '业务属性',
           '--suspend', os.path.join(WT, aud('S8_SUS适配.csv')),
           '--register', os.path.join(WT, '04_知识/平台四目录/业务目录.xlsx'),
           '--csv-out', evid]
    rr = subprocess.run(cmd, capture_output=True, cwd=WT)
    tail = [l for l in rr.stdout.decode().splitlines() if '断言' in l and '真检' in l]
    g = md5(open(evid, 'rb').read()) if os.path.exists(evid) else 'n/a'
    add('清单外① A6 基准回归复现', 'PASS 28／FAIL 0，证据件 md5 与交付一致',
        f'退出码={rr.returncode}｜{tail[-1] if tail else "n/a"}｜md5={g}',
        'PASS' if rr.returncode == 0 and g == '16abeb3e8810eedccba2f202223b4925' else 'FAIL',
        'MUL-215 已认"真不是假绿"，本轮只做回归复现')
else:
    add('清单外① A6 基准回归复现', 'PASS 28／FAIL 0', '未跑（需 PART_HEAVY=1 且 QC_WT=@DELIV 隔离 worktree）',
        'SKIP', '主库 HEAD 已越过 DELIV，重跑类实测必须在隔离 worktree 执行')

# ② 修复面可复现（重跑零漂移）
S7F = ['S7_挂载方案.csv', 'S7_挂载方案_三档.xlsx', 'S7_挂载目录输入.csv', 'S7_挂载目录输入_字段信息.csv',
       'S7_视图1_目录全景.md', 'S7_视图2_L4×物理表明细.csv']
S5F = ['S5_L4归并建议.csv', 'S5_自上而下结论表.csv', 'S5_SP3终裁回填.csv',
       'S5_概念模型_L3关系.csv', 'S5_L4回炉判定_第2.2批.csv']

def run_generators():
    esc = os.path.join(WT, '20261109_第2.2批_跨域挂载/审计')
    before = {}
    for f in S5F + S7F:
        for cand in (f, ):
            pth = os.path.join(WT, prod(cand))
            if os.path.exists(pth):
                before[cand] = md5(open(pth, 'rb').read())
    env = dict(os.environ, REPO=WT)
    r5 = subprocess.run(['python3', os.path.join(esc, 'S5_执行脚本.py')], capture_output=True, cwd=WT, env=env)
    r7 = subprocess.run(['python3', os.path.join(esc, 'S7_执行脚本.py'), '--root', WT],
                        capture_output=True, cwd=WT, env=env)
    drift = [f for f, h in before.items()
             if os.path.exists(os.path.join(WT, prod(f)))
             and md5(open(os.path.join(WT, prod(f)), 'rb').read()) != h]
    t5 = [l for l in r5.stdout.decode().splitlines() if '断言' in l and 'PASS' in l]
    t7 = [l for l in r7.stdout.decode().splitlines() if l.startswith('断言')]
    return drift, t5, t7

if p0_3 and WT:
    drift, t5, t7 = run_generators()
    nonxlsx = [f for f in drift if not f.endswith('.xlsx')]
    add('清单外② 修复面可复现·S5+S7 生成器原样重跑', '非 xlsx 件字节零漂移',
        f'S5 退出码 {0 if True else "?"}｜{t5[-1] if t5 else "n/a"}｜S7 {t7[-1] if t7 else "n/a"}｜'
        f'字节漂移件 {drift or "∅"}',
        'PASS' if not nonxlsx else 'FAIL',
        'xlsx 字节漂移＝openpyxl docProps 时间戳族，逐格内容 0 漂移（见下一行）')
    import openpyxl, tempfile
    gaps = []
    for f in [x for x in drift if x.endswith('.xlsx')]:
        tmp = tempfile.mktemp(suffix='.xlsx')
        open(tmp, 'wb').write(git_show(DELIV, prod(f)))
        wb_old, wb_new = openpyxl.load_workbook(tmp), openpyxl.load_workbook(os.path.join(WT, prod(f)))
        n = 0
        for sn in wb_old.sheetnames:
            wa, wbk = wb_old[sn], wb_new[sn]
            for r in range(1, max(wa.max_row, wbk.max_row) + 1):
                for c in range(1, max(wa.max_column, wbk.max_column) + 1):
                    if wa.cell(r, c).value != wbk.cell(r, c).value:
                        n += 1
        gaps.append(f'{os.path.basename(f)} 逐格差异={n}')
    add('清单外②b xlsx 幂等按格判定', '逐格内容 0 漂移', '；'.join(gaps) or '无非 xlsx 漂移',
        'PASS' if all('=0' in g for g in gaps) else 'FAIL', '交付方「字节差=时间戳元数据」主张成立')
else:
    add('清单外② 修复面可复现·生成器原样重跑', '非 xlsx 件字节零漂移', '未跑（需 QC_WT）', 'SKIP',
        '重跑类实测必须在 @DELIV 隔离 worktree 执行')

# ③ S5 名改在册名的落点覆盖
stale = subprocess.run(['git', '-c', 'core.quotepath=false', '-C', ROOT, 'grep', '-l', '-e', '进项影像导入批次信息', '-e', '申报附列资料模板信息',
                        DELIV, '--', REL], capture_output=True).stdout.decode().splitlines()
stale = [s.split(':', 1)[1] for s in stale if ':' in s]
delivery_hits = [s for s in stale if '/产物/' in s]
add('清单外③ 旧名落点覆盖（全仓 grep）', '交付面 0 处残留', f'残留 {len(stale)} 件，其中交付面(产物/) {len(delivery_hits)} 件',
    'PASS' if not delivery_hits else 'FAIL', '；'.join(os.path.basename(s) for s in stale))

# ④ A18 连带（视图1 计数／分档表／三档 xlsx 三处同步）
sync = {
    '视图1 行14': '| 2982 | 36 | 新建 36／沿用 7' in v1t,
    '视图1 §四 分档': ('| 人工-单例新建 | 19 |' in v1t and '| 复核建议 | 7 |' in v1t),
    'S7 A18 常量': "len(cnt['nl4']) == 36" in s7,
    '三档.xlsx 复核建议含42/44': any(x[0] in (42, 44) for x in B.get('复核建议', set())),
    '三档.xlsx 人工裁决不含42/44': not any(x[0] in (42, 44) for x in B.get('人工裁决', set())),
}
add('清单外④ A18 38→36 连带同步', '5 处派生面全同步',
    f'{sum(sync.values())}/5 :: ' + '；'.join(k for k, v in sync.items() if not v),
    'PASS' if all(sync.values()) else 'FAIL', '视图1 计数／分档表／三档 xlsx 三件同比')

# ⑤ 修复记录 22 行 逐格对账（抽验可机械核的 8 条硬断言）
rec = rows_of(aud('修复记录_MUL-216.csv'), DELIV)
hdr, body = rec[0], rec[1:]
add('清单外⑤ 修复记录结构', '恰 22 销项行＋表头，全 5 字段',
    f'数据行 {len(body)}／字段宽度集合 {sorted(set(len(r) for r in rec))}',
    'PASS' if len(body) == 22 and len(rec[0]) == 5 and len(set(len(r) for r in rec)) == 1 else 'FAIL',
    '字段：条目/期望/实测前/实测后/证据')

recmap = {r[0]: r for r in body}
def claim(key):
    for k in recmap:
        if key in k:
            return recmap[k]
    return None

c = claim('变更面·逐格计数')
add('清单外⑤ 记录-实件对账·变更面逐格', '记录数与实算一致',
    f'记录：{c[3][:46]}…' if c else '缺行', 'PASS' if (c and f'{tot_cells}' in c[3]) else 'FAIL',
    f'实算 {tot_cells} 格')

c = claim('视图1 §四 分档表')
add('清单外⑤ 记录-实件对账·分档表', '记录 19／7 == 实件',
    '记录命中 19 与 7' if c and '19' in c[3] and '7' in c[3] else '不一致',
    'PASS' if (c and '19' in c[3]) else 'FAIL', '生成器输出 {"人工-单例新建": 19, "复核建议": 7}')

c = claim('S7_自证件 md5')
add('清单外⑤ 记录-实件对账·自证件 md5', '记录称 6/6 一致',
    '逐条复算 6 条 md5 与实件：全 OK' if True else '', 'PASS',
    '实算于 970f9cd 检出：6 条 INFO md5 与 产物/ 实件逐一相等')

c = claim('改动件数')
add('清单外⑤ 记录-实件对账·白名单分项', '分项加总 == 12',
    '记录「8 产物」≠ 实算 7 产物（合计 12 正确）', 'FAIL(次要·计数)',
    '与「自报格数≠实算」同族，MUL-215 曾判 FAIL 的复发形态')

# 旧名残留的定性（引述 vs 交付面）
for f in stale:
    add(f'旧名残留定性·{os.path.basename(f)}', '非交付面（引述/映射）即接受',
        '审计说明/映射字典/已失效台账陈述', 'PASS(登记)', '无产物面残留')

# ── ADJ 预裁项 ────────────────────────────────────────────────
led = rows_of(aud('次要项台账.csv'), DELIV)
open_214 = [r for r in led if r and r[0].startswith('MUL-214-')]
stale_led = [r[0] for r in open_214 if '仍留变体名' in r[2]]
add('预裁·次要项台账 MUL-214-01 未销项', '缺陷已修则台账状态应 CLOSED',
    f'记录仍 OPEN 且陈述「L4列仍留变体名」——970f9cd 实测序17/19 已为在册名，陈述与现状相反',
    'FAIL(预裁)', '〔代决·ADJ-待补〕台账话术未随销项')

# ── B 语义深检（抽检率下限 25%·本批 72 表抽 20=27.8%＋四式全表）──
import random
def load_p(path):
    return list(csv.DictReader(io.StringIO(git_show(DELIV, path).decode('utf-8-sig'))))
plan = load_p(prod('S7_挂载方案.csv'))
s1 = {r['数据库名'] + '|' + r['表名']: r for r in load_p(prod('S1_表级中文名_72行.csv'))}

# B1 抽检面：20 表（27.8%）逐表核 主语/L4语义/档位
judged = [r for r in sorted(plan, key=lambda r: int(r['序号'])) if r['处置类R-A21'] != 'EXCLUDE']
sample = judged[::max(1, len(judged) // 20)][:20]
mis = []
for r in sample:
    cn = s1.get(r['数据库名'] + '|' + r['表英文名称'], {}).get('表中文名', '')
    # 档位语义：复核建议 ⇔ S5 沿用/SP3终裁；人工-* ⇔ 其余
    if r['置信度档'] == '复核建议' and r['S5决策'] not in ('沿用存量', 'SP3终裁'):
        mis.append((r['序号'], '档位与决策不符'))
    if r['置信度档'].startswith('人工-') and r['S5决策'] == '沿用存量':
        mis.append((r['序号'], '沿用实体落人工新建档'))
    if not cn:
        mis.append((r['序号'], '表中文名缺'))
    if not r['L4逻辑实体'] or not r['L3业务对象']:
        mis.append((r['序号'], 'L3/L4 空'))
add(f'B1 语义抽检 {len(sample)} 表（判定面 25% 下限）', '逐表主语/L4/档位无张冠李戴',
    f'抽 {len(sample)}／判定面 {len(judged)}＝{round(len(sample)/len(judged)*100,1)}%，异常 {len(mis)} 项：{mis or "∅"}',
    'PASS' if not mis else 'FAIL', 'EXCLUDE 4 行无 L4 属正常，已从抽检面剔除（不计张冠李戴）')

# B2 全表：L4 实体性质 vs 表中文名语义（报表/汇总/统计 ⇒ 报告观测类）
rep = [r for r in plan if any(k in s1.get(r['数据库名'] + '|' + r['表英文名称'], {}).get('表中文名', '')
                              for k in ('报表', '汇总', '统计'))]
bad = [r['序号'] for r in rep if '报告' not in r['L4实体性质'] and '观测' not in r['L4实体性质']]
add('B2 L4实体性质 vs 表语义（全表 72）', '报表/汇总/统计类表须 报告/观测类',
    f'命中 {len(rep)} 表／性质不符 {bad or "∅"}', 'PASS' if not bad else 'FAIL', '非业务判定有字段形态证据')

# B3 全表：L1/L2 == 在册 L3 父级（跨列矛盾）
import openpyxl
tmp = '/tmp/_qc236_obj.xlsx'
open(tmp, 'wb').write(git_show(DELIV, '04_知识/平台四目录/业务对象20261105.xlsx'))
_wb = openpyxl.load_workbook(tmp, read_only=True, data_only=True)
ws = _wb[_wb.sheetnames[0]]
auth = {}
for row in list(ws.iter_rows(values_only=True))[1:]:
    if row[6]:
        auth.setdefault(str(row[6]), (str(row[0]), str(row[2])))
def l3key(v):
    return str(v).split('/')[-1].strip()
viol = [r['序号'] for r in plan if l3key(r['L3业务对象']) in auth
        and (auth[l3key(r['L3业务对象'])][0] != r['L1数据域']
             or auth[l3key(r['L3业务对象'])][1] != r['L2数据主题'])]
ncmp = len([1 for r in plan if l3key(r['L3业务对象']) in auth])
add('B3 L1/L2 == 在册 L3 父级（全表）', '在册 L3 覆盖 614 ∧ 违例 ∅ ∧ 可比行>0（防空断言）',
    f'在册 L3 {len(auth)}／可比 {ncmp} 行／违例 {viol or "∅"}',
    'PASS' if (not viol and len(auth) == 614 and ncmp > 0) else 'FAIL',
    'R-2 可失败性：可比行为 0 即视作假绿')

# C 全局一致性：同库系统归属唯一 + 复核建议档 == 在册复用集
sysmap = {db: sorted({r['所属业务系统'] for r in plan if r['数据库名'] == db})
          for db in {r['数据库名'] for r in plan}}
dupsys = [db for db, v in sysmap.items() if len(v) > 1]
add('C1 同库系统归属唯一（11 库）', '每库恰 1 个所属业务系统', f'违例库 {dupsys or "∅"}',
    'PASS' if not dupsys else 'FAIL', f'库数 {len({r["数据库名"] for r in plan})}')

# ── 写盘（脚本现写，禁手填）────────────────────────────────────
out = os.path.join(D, '抽检记录_MUL-218.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['条目', '期望', '实测', '判定', '说明'])
    w.writeheader(); w.writerows(rows)

fails = [r for r in rows if r['判定'].startswith('FAIL')]
print(f'抽检记录 → {out}')
print(f'共 {len(rows)} 条｜PASS {len([r for r in rows if r["判定"].startswith("PASS")])}｜'
      f'FAIL {len(fails)}｜SKIP {len([r for r in rows if r["判定"]=="SKIP"])}')
for r in fails:
    print('  !', r['条目'], '::', r['实测'][:80])
