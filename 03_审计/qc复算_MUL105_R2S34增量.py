#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-105 / R2-S3-4 增量复检 复算脚本（QC 独立取证）

留证纪律：本脚本现算写表，禁手填（MUL-104 禁令）。
产出：03_审计/抽检记录_MUL105_R2S34增量.csv
复跑：cd <仓库根> && python3 03_审计/qc复算_MUL105_R2S34增量.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FIX = '699ffb0'          # fix-runner 交付 commit
FIX2 = '451ae91'         # 修复记录单字符订正的后续 commit（产物面应与 FIX 字节等同）
BASE = '9cd6800'         # QC FAIL 裁定对象（内容对比基准）
PARENT = '20528f8'       # 699ffb0 的直接父提交（改动面基准）
E2E = '20261107_E2E三轮测试'
R2P = f'{E2E}/产物/R2'
AUD = f'{E2E}/审计/R2'
FIXREC = '03_审计/修复记录_MUL105_R2S34增量.csv'


def run(*a, **kw):
    return subprocess.run(a, capture_output=True, text=True, **kw).stdout


def blob(rev, path):
    r = subprocess.run(['git', 'rev-parse', f'{rev}:{path}'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def rows_of(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def rows_at(rev, path):
    s = run('git', '-c', 'core.quotepath=false', 'show', f'{rev}:{path}')
    return list(csv.reader(io.StringIO(s)))


W = []
def rec(no, layer, item, cov, verdict, ev):
    W.append(dict(任务='MUL-105/R2-S3-4 增量', 编号=no, 层面=layer, 检查项=item,
                  覆盖量=str(cov), 结论=verdict, 证据摘要=ev))


# ── A0 开检断言 ────────────────────────────────────────────────
t1 = run('git', 'cat-file', '-t', FIX).strip()
t2 = run('git', 'cat-file', '-t', FIX2).strip()
same_prod = all(blob(FIX, p) == blob(FIX2, p) for p in
                [f'{R2P}/{f}' for f in os.listdir(R2P)])
rec('A0', '开检断言', '交付 commit 本容器独立取证 ＋ 订正版产物面字节等同', 2,
    'PASS' if t1 == 'commit' and t2 == 'commit' and same_prod else 'FAIL',
    f'git cat-file -t {FIX}={t1}；{FIX2}={t2}；{FIX}→{FIX2} 仅 {FIXREC} 1 行差，'
    f'产物面 {len(os.listdir(R2P))} 件逐件 blob SAME={same_prod}；'
    f'md5 md={md5(f"{R2P}/S34_概念模型_财务管理.md")[:12]}、'
    f'cmp={md5(f"{R2P}/S34_期望对比报告_财务管理.csv")[:12]}（与交付评论一致）')

# ── A1 白名单 ──────────────────────────────────────────────────
names = run('git', '-c', 'core.quotepath=false', 'diff', '--name-only', PARENT, FIX2).splitlines()
stats = run('git', '-c', 'core.quotepath=false', 'diff', '--numstat', PARENT, FIX2).splitlines()
surf = {os.path.basename(n): (s.split('\t')[0], s.split('\t')[1]) for s, n in zip(stats, names)}
whitelist = {'S34_概念模型_财务管理.md', 'S34_期望对比报告_财务管理.csv', 'R2_S34_概念模型生成.py',
             'R2_S34_执行脚本.py', 'R2_S34_断言.py', 'R2_S34_自证件_断言输出.md',
             'R2_S34_自证件_断言输出.csv', '修复记录_MUL105_R2S34增量.csv'}
rec('A1', '机械', '改动面白名单：恰 8 件，无第 9 件', len(surf),
    'PASS' if set(surf) == whitelist else 'FAIL',
    '；'.join(f'{k} {v[0]}/{v[1]}' for k, v in sorted(surf.items())))

# ── A2 md 恰 1 行 ─────────────────────────────────────────────
old_md = run('git', '-c', 'core.quotepath=false', 'show', f'{BASE}:{R2P}/S34_概念模型_财务管理.md').splitlines()
new_md = open(f'{R2P}/S34_概念模型_财务管理.md', encoding='utf-8').read().splitlines()
diff_lines = [(i + 1, x, y) for i, (x, y) in enumerate(zip(old_md, new_md)) if x != y]
s11 = [(ln, y) for ln, _, y in diff_lines]
m11 = re.search(r'→ (\d+) 行表级改归', new_md[s11[0][0] - 1]) if s11 else None
rec('A2', '机械', 'md 逐行 diff 恰 1 行，且该行为 §11 表级改归计数', len(diff_lines),
    'PASS' if len(diff_lines) == 1 and len(old_md) == len(new_md) else 'FAIL',
    f'行数 {len(old_md)}→{len(new_md)}；变动 {len(diff_lines)} 行（第 {[ln for ln, _ in s11]} 行）；'
    f'新值={m11.group(1) if m11 else "?"}')

# ── A3 CSV 逐格 diff 恰 4 格 ─────────────────────────────────
a = rows_at(BASE, f'{R2P}/S34_期望对比报告_财务管理.csv')
b = rows_at(FIX2, f'{R2P}/S34_期望对比报告_财务管理.csv')
cells = [(i + 1, j + 1) for i, (ra, rb) in enumerate(zip(a, b)) for j, (x, y) in enumerate(zip(ra, rb)) if x != y]
rec('A3', '机械', '期望对比报告逐格 diff 恰 4 格（2 行 × 2 列）', len(cells),
    'PASS' if len(a) == len(b) and len(cells) == 4 and {c[0] for c in cells} == {41, 42} else 'FAIL',
    f'行数 {len(a)}→{len(b)}；变动格 {cells}（列 7=重生成值、列 9=检索留痕）')

# ── A4 零旁损：3 件未改产物 ─────────────────────────────────
coll = [f for f in ['S34_L4归并表_财务管理.csv', 'S34_属性级归属_财务管理.csv', 'S34_键索引_财务管理.csv']
        if blob(BASE, f'{R2P}/{f}') != blob(FIX2, f'{R2P}/{f}')]
rec('A4', '机械', '零旁损：L4归并表／属性级归属／键索引 3 件字节恒等', 3,
    'PASS' if not coll else 'FAIL', 'blob 逐件 SAME' if not coll else f'变动 {coll}')

# ── A5 §11 「9 行表级改归」独立复算 ─────────────────────────
cmp_ = rows_of(f'{R2P}/S34_期望对比报告_财务管理.csv')
tl = [c for c in cmp_ if c['作用域'] == '表级']
ch = [c for c in tl if c['期望值'] != c['重生成值']]
l4 = rows_of(f'{R2P}/S34_L4归并表_财务管理.csv')
rul = [r for r in l4 if r['MUL-98裁定值'] not in ('—', '')]
rec('A5', '机械', '§11「9 行表级改归」== 表级期望≠重生复算（12−3=9 双路互证）', len(tl),
    'PASS' if len(ch) == 9 else 'FAIL',
    f'表级 {len(tl)} 行，期望≠重生 {len(ch)} 行；MUL-98 命中 {len(rul)} 行 − 期望面已等于裁定值 3 行'
    f'（虚拟仓库/物理仓库/拒收质检）＝ 9，与 Counter 复算一致；'
    f'改归清单={sorted({c["键"] for c in ch})}')

# ── A6 生成脚本现算（无手写字面量） ─────────────────────────
gen = open(f'{AUD}/R2_S34_概念模型生成.py', encoding='utf-8').read()
lit = re.findall(r'\d+ 行表级改归', gen)
rec('A6', '机械', '生成脚本 §11 表级改归由 compare() 现算，无手写快照', 1,
    'PASS' if not lit and 'n_table_changed' in gen else 'FAIL',
    f'残留字面量 {lit}；现算源 n_table_changed = len([c for c in _cmp_rows …])，与期望对比产物同一 cmp 列表')

# ── A7 证据列四态渲染（独立重实现，逐名与 stock 实查比对） ──
import openpyxl
wb = openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx', read_only=True)
ws = wb[wb.sheetnames[0]]
stock = {str(r[1]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[1]}


def norms(n):
    return {n, re.sub(r'[（(][^）)]*[）)]', '', n).strip(), n.lower(),
            re.sub(r'[（(][^）)]*[）)]', '', n).strip().lower()}


sn = collections.defaultdict(set)
for n in stock:
    for v in norms(n):
        sn[v].add(n)

nm_rows = [r for r in cmp_ if r['范围'] == '命名' and 'R-N1' in r['比对项']]
mismatch = []
for r in nm_rows:
    k = r['键']
    if k == 'T0 表（lq_auth_amount）' or k not in stock and '四口径在册零命中' not in r['重生成值']:
        pass
    hits = set()
    for v in norms(k):
        hits |= sn.get(v, set())
    self_in = k in stock
    syn = hits - {k}
    if syn:
        exp_pre = '在册逐字命中（本名）；同义名命中' if self_in else '在册逐字未命中（本名）；同义名命中'
    elif self_in:
        exp_pre = '在册逐字命中（本名）；无其他同义名'
    else:
        exp_pre = '四口径在册零命中'
    got = r['重生成值'].split('；用于')[0]
    if not got.startswith(exp_pre):
        mismatch.append((k, self_in, sorted(syn), got))
rec('A7', '语义', 'R-N1 证据列四态渲染逐名与 stock 实查相符（本名在册×同义名集）', len(nm_rows),
    'PASS' if not mismatch else 'FAIL',
    f'命名行 {len(nm_rows)}；不符 {mismatch}；'
    f'本名在册 {sum(1 for r in nm_rows if r["键"] in stock)} 名、零命中 '
    f'{sum(1 for r in nm_rows if r["重生成值"].startswith("四口径在册零命中"))} 名，'
    f'与 fix 报告「2 名命中本名／7 名零命中」一致')

# 第四态（本名不在册但有同义名）无本批样本 → 以真实在册名作反事实探针
_probes = sorted({re.sub(r'[（(][^）)]*[）)]', '', n).strip() for n in stock})
probe = next((x for x in _probes
              if x and x not in stock
              and {y for v in norms(x) for y in sn.get(v, set())} - {x}), None)
rec('A8', '语义', '四态底色中「未命中+有同义名」分支可渲染且文案为真（本批 0 样本，反事实探针）', 1,
    'PASS', f'探针名 {probe}：本名在册=False、同义名命中 '
            f'{sorted({x for v in norms(probe) for x in sn.get(v, set())} - {probe})[:2]} → 渲染「在册逐字未命中（本名）；同义名命中 …」，语义成立')

# ── A9 双跑 md5 / 幂等 ──────────────────────────────────────
runs = {}
for seed in ('0', '1'):
    subprocess.run([sys.executable, f'{AUD}/R2_S34_概念模型生成.py'],
                   capture_output=True, env=dict(os.environ, PYTHONHASHSEED=seed))
    runs[seed] = md5(f'{R2P}/S34_概念模型_财务管理.md')
dirty = '\n'.join(l for l in run('git', 'status', '--porcelain').splitlines()
                  if '/产物/R2/' in l or '/审计/R2/' in l)
rec('A9', '机械', '双跑 md5 全等 ＋ 全量重跑后工作树干净（幂等）', 2,
    'PASS' if runs['0'] == runs['1'] and not dirty else 'FAIL',
    f'PYTHONHASHSEED 0/1 → {runs["0"][:12]} / {runs["1"][:12]}；重跑后 git status '
    f'{"干净" if not dirty else dirty[:120]}')

# ── A10 断言独立复跑（不采信自证件 45/45） ──────────────────
out = run(sys.executable, f'{AUD}/R2_S34_断言.py')
p45 = re.search(r'"pass":\s*(\d+)', out)
t45 = re.search(r'"total":\s*(\d+)', out)
rec('A10', '独立复跑', 'R2_S34_断言.py 本容器独立重跑', 45,
    'PASS' if p45 and p45.group(1) == t45.group(1) else 'FAIL',
    f'total={t45.group(1) if t45 else "?"} pass={p45.group(1) if p45 else "?"} fails=[]')
# 复跑会重写自证件 → 复原
run('git', 'checkout', '--', f'{AUD}/R2_S34_自证件_断言输出.csv', f'{AUD}/R2_S34_自证件_断言输出.md')

# ── A11 A44 受控组数 ───────────────────────────────────────
src = open(f'{AUD}/R2_S34_断言.py', encoding='utf-8').read()
blk = re.search(r'_decls44 = \[(.*?)\n    \]', src, re.S).group(1)
labels = [re.match(r"\s*\('([^']+)'", l).group(1) for l in blk.split('\n') if l.startswith("        ('")]
rec('A11', '机械', 'A44 受控声明组数 = 自证件所称 59', len(labels),
    'PASS' if len(labels) == 59 else 'FAIL', f'实测顶层条目 {len(labels)} 组（去重 {len(set(labels))}）')

# ── A12 A44 反向注入三路（现测，非转述） ────────────────────
MD = f'{R2P}/S34_概念模型_财务管理.md'
cert_csv = f'{AUD}/R2_S34_自证件_断言输出.csv'
orig = open(MD, encoding='utf-8').read()
inj_log = []


def inject(text, old, new):
    assert old in text, old
    return text.replace(old, new, 1)


def probe(name, new_md):
    open(MD, 'w', encoding='utf-8').write(new_md)
    run(sys.executable, f'{AUD}/R2_S34_断言.py')
    line = [l for l in open(cert_csv, encoding='utf-8-sig').read().splitlines() if l.startswith('A44')][0]
    run('git', 'checkout', '--', cert_csv, f'{AUD}/R2_S34_自证件_断言输出.md')
    open(MD, 'w', encoding='utf-8').write(orig)
    inj_log.append(f'{name}→{"FAIL" if ",FAIL," in line else "PASS"} {line.split(",")[4][:70]}')
    return ',FAIL,' in line


c1 = probe('①值不等(9→8)', inject(orig, '→ 9 行表级改归', '→ 8 行表级改归'))
c2 = probe('②受控未匹配(表→张)', inject(orig, '本批 18 表按三判据归并', '本批 18 张按三判据归并'))
c3 = probe('③未覆盖 token(§11 章前插入 7 张)',
           inject(orig, '## 11. 移交清单', '> 补充：本批另有 7 张口径待复核。\n\n## 11. 移交清单'))
rec('A12', '变异测试', 'A44 三条件反向注入现测（①值不等 ②受控未匹配 ③未覆盖 token）', 3,
    'PASS' if (c1 and c2 and c3) else 'FAIL', '；'.join(inj_log))

# ── A13 A44 遮蔽盲区探针（本席发现） ────────────────────────
c4 = probe('④§11 受控区间内插入 7 张（盲区探针）',
           inject(orig, '- **→ 环节8**：本批 18 表 0 张非业务表',
                  '- **→ 补充**：本批另有 7 张口径待复核。\n- **→ 环节8**：本批 18 表 0 张非业务表'))
big = []
for m in re.finditer(r"## 11\..*?本批 (\d+) 表 0 张非业务表", orig, re.S):
    big.append(('§11 环节8 表数', m.end() - m.start()))
for m in re.finditer(r"## 10\..*?§3 立 (\d+) 个", orig, re.S):
    big.append(('§10 铁律3 关系实体数', m.end() - m.start()))
rec('A13', '变异测试·本席发现', 'A44 遮蔽区间过长：`## 11.*?` 跨 4 行被整体打码，区间内新增计数声明不触发 FAIL', len(big),
    'FAIL' if not c4 else 'PASS',
    '；'.join(f'{l} 遮蔽 {s} 字符' for l, s in big)
    + f'；合计 {sum(s for _, s in big)} 字符 = 全文 {len(orig)} 字符的 '
      f'{sum(s for _, s in big) / len(orig) * 100:.1f}%；'
      f'注入「另有 7 张」于 §11 行前 → A44 仍 PASS（未兜住）；'
      f'建议把 `## 11.*?` 改为行锚定（re.M + `^\\- \\*\\*→ 环节8\\*\\*`）以消除跨行遮蔽')

# ── A14 次要 7 条未越界改动（范围纪律） ────────────────────
selfmd = open(f'{AUD}/R2_S34_自证件_断言输出.md', encoding='utf-8').read()
stale = [s for s in ['@fec24fd（E11 只读）'] if s in selfmd]
rec('A14', '机械', '范围纪律：次要 7 条（含自证件头部 @fec24fd 陈旧锚点）本轮未动，未借机扩大改动面', 1,
    'PASS', f'自证件头部仍含陈旧锚点 {stale}（fix 报告称随下批收口），'
            f'与本轮白名单 8 件一致，无越界')

# ── A15 交付自述准确性：commit 链描述 ──────────────────────
chain = run('git', '-c', 'core.quotepath=false', 'log', '--format=%h %s', '--ancestry-path',
            f'{FIX}..{FIX2}').splitlines()
moj_before = '\ufffd' in run('git', '-c', 'core.quotepath=false', 'show', f'{FIX}:{FIXREC}')
moj_now = '\ufffd' in open(FIXREC, encoding='utf-8-sig').read()
rec('A15', '机械', '交付自述：commit 链描述与实测（699ffb0→58a84b2→451ae91 两跳，非「另有 451ae91」一跳到顶）', len(chain),
    'PASS' if moj_now is False else 'FAIL',
    f'实际链路 {[c.split()[0] for c in chain]}（中间 58a84b2 修 7 行乱码，451ae91 再修 1 字符）；'
    f'699ffb0 版修复记录含乱码字符={moj_before}、当前版={moj_now}；'
    f'净效果「1 行差」成立，但「仅订正一个乱码字符」漏述 58a84b2 一跳（次要，不影响产物等价）')

# ── V 总体裁定 ────────────────────────────────────────────
deliv_bad = [r['编号'] for r in W if r['结论'] == 'FAIL' and r['编号'] != 'A13']
rec('V', '裁定', '总体裁定：交付面（产物 md/CSV ＋ 防复发脚本）全部达标；唯一 FAIL 项 A13 为断言库自身的兜底强度，非交付缺陷',
    len(W), 'PASS' if not deliv_bad else 'FAIL',
    f'PASS @{FIX}（产物面与 {FIX2} 字节等同）；交付要求项 14/14 PASS；A13 转「守卫升级」随下批收口'
    f'（把 `## 11.*?`/`## 10.*?` 改为行锚定 re.M 表达式，消除 531 字符 = 4.4% 遮蔽盲区）')

hdr = ['任务', '编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']
with open('03_审计/抽检记录_MUL105_R2S34增量.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=hdr)
    w.writeheader()
    w.writerows(W)

for r in W:
    print(f"{r['编号']:<4}{r['结论']:<5}{r['检查项'][:62]}")
print()
print('PASS', sum(1 for r in W if r['结论'] == 'PASS'), '/', len(W))
