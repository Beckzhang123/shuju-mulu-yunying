#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-215 增量复检·抽检/实测留档（脚本实测现写，禁手填——MUL-104 手写快照禁令）

复检对象：05c8373（MUL-214 修复件，基线 05c8373^）
重跑即得同一 CSV：
    python3 03_审计/抽检记录_MUL-215.py            # 快检（秒级）
    QC215_DEEP=1 python3 03_审计/抽检记录_MUL-215.py  # 追加生成器回潮实测（约 6 分钟，两次 S7＋一次 S5 重跑）

口径：所有「期望/实测」均由本条命令现场算出，无一项转述上游自报。
"""
import csv, subprocess, sys, os, hashlib, re, difflib, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REV, BASE = '05c8373', '05c8373^'
BATCH = '20261109_第2.2批_跨域挂载'
OUT = '03_审计/抽检记录_MUL-215.csv'
DEEP = os.environ.get('QC215_DEEP') == '1'

import pandas as pd


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def blob(rev, f):
    r = subprocess.run(['git', 'show', f'{rev}:./{f}'], capture_output=True)
    if r.returncode:
        sys.exit(f'BLOCKED: 取不到 {rev}:{f}')
    return r.stdout.decode('utf-8-sig')


rows = []


def add(item, expect, actual, verdict, note=''):
    rows.append(dict(条目=item, 期望=expect, 实测=actual, 判定=verdict, 说明=note))


# ── A0 开检断言（通用执行纪律 A0）───────────────────────────
ok = subprocess.run(['git', 'cat-file', '-e', f'{REV}^{{commit}}']).returncode == 0
add('A0 交付 commit 可独立取证', '05c8373 在本容器可取', 'git cat-file -e 返回 0' if ok else '取不到',
    'PASS' if ok else 'BLOCKED', '未取证不得进 A/B/C')

# ── 零旁损（议题§五）──────────────────────────────────────
files = [f.strip('"') for f in
         sh('git', '-c', 'core.quotepath=false', 'show', '--name-only', '--format=', REV).strip().split('\n')
         if f.strip()]
add('零旁损·改动件数', '恰 7 件（6 产物＋1 修复记录）', f'{len(files)} 件', 'PASS' if len(files) == 7 else 'FAIL')
xlsx = [f for f in files if f.lower().endswith('.xlsx')]
add('零旁损·模板 xlsx 零改动', '0 个 .xlsx', f'{len(xlsx)} 个', 'PASS' if not xlsx else 'FAIL', ';'.join(xlsx))

numstat = sh('git', '-c', 'core.quotepath=false', 'show', '--numstat', '--format=', REV)
prod_add = rec_add = 0
for ln in numstat.strip().split('\n'):
    if not ln.strip():
        continue
    a, _d, f = ln.split('\t', 2)
    if '修复记录' in f:
        rec_add = int(a)
    else:
        prod_add += int(a)
add('零旁损·产物改动行数', '14 行', f'{prod_add} 行', 'PASS' if prod_add == 14 else 'FAIL')
add('零旁损·修复记录', '33 行新增', f'{rec_add} 行新增', 'PASS' if rec_add == 33 else 'FAIL')

# 逐格 diff：CSV 按列名定位，md 按删行↔增行配对（一行改＝一格）
CSV_PROD = [f for f in files if f.endswith('.csv') and '修复记录' not in f]
MD_PROD = [f for f in files if f.endswith('.md')]
cells = []
for f in CSV_PROD:
    ro = list(csv.reader(blob(BASE, f).splitlines()))
    rn = list(csv.reader(blob(REV, f).splitlines()))
    hdr = ro[0]
    for i in range(min(len(ro), len(rn))):
        if ro[i] != rn[i]:
            for j in range(len(hdr)):
                if ro[i][j] != rn[i][j]:
                    cells.append((f, ro[i][0], hdr[j], ro[i][j], rn[i][j]))
for f in MD_PROD:
    o, n = blob(BASE, f).splitlines(), blob(REV, f).splitlines()
    minus, plus = [], []
    for line in difflib.unified_diff(o, n, lineterm='', n=0):
        if line.startswith('-') and not line.startswith('---'):
            minus.append(line[1:])
        elif line.startswith('+') and not line.startswith('+++'):
            plus.append(line[1:])
    for a, b in zip(minus, plus):
        cells.append((f, f'行{o.index(a) + 1}', '整行', a, b))
n_csv = sum(1 for c in cells if c[0].endswith('.csv'))
n_md = len(cells) - n_csv
add('变更面·逐格计数', '交付/commit 声称 30 格（6 件 14 行 30 格）',
    f'实算 {len(cells)} 格（CSV {n_csv}＋md {n_md}）',
    'PASS' if len(cells) == 30 else '偏差',
    f'自报 30 ↔ 实测 {len(cells)}，{("低估" if len(cells) > 30 else "高估")} {abs(len(cells) - 30)} 格；'
    '行数 14 对得上，格数不对得上')

# 修复记录 ↔ 实际变更 一一对应
rec = list(csv.reader(open('03_审计/修复记录_MUL-214.csv', encoding='utf-8-sig')))
bad = [i + 2 for i, r in enumerate(rec[1:]) if len(r) != 6]
add('修复记录·CSV 结构完整（每行 6 字段）', '0 行破格',
    f'{len(bad)} 行破格（第 {",".join(map(str, bad))} 行＝7 字段：证据字段含未转义逗号）',
    'FAIL' if bad else 'PASS', '序17「对比存量L4」行；下游按列名读会错位')

norm = lambda c: '证据链' if c.startswith('证据链') else c
act = {(c[0].split('/')[-1], c[1], norm(c[2])) for c in cells if c[0].endswith('.csv')}
recs = set()
for r in rec[1:]:
    if len(r) < 6 or not r[0].startswith('产物/S') or '视图1' in r[0]:
        continue
    m = re.search(r'序(\d+)', r[1])
    recs.add((r[0].split('/')[-1], m.group(1) if m else None, norm(r[2])))
add('修复记录·逐格一一对应（28 个 CSV 格）', '实际变更集 == 记录集（双向差集 ∅）',
    f'实际 {len(act)}／记录 {len(recs)}；实-记 {sorted(act - recs)}；记-实 {sorted(recs - act)}',
    'PASS' if act == recs else 'FAIL', '无多记/漏记')

# ── A6 复跑：权威跑法 vs 交付评论跑法 ──────────────────────
GATE = '03_审计/S9_两模板结构断言.py'
COMMON = ['--l3', f'{BATCH}/产物/L3变更申请_第2.2批.xlsx',
          '--l4l5', f'{BATCH}/产物/L4L5变更申请_第2.2批_卷1.xlsx',
          '--l4l5', f'{BATCH}/产物/L4L5变更申请_第2.2批_卷2.xlsx',
          '--s7', f'{BATCH}/产物/S7_挂载方案.csv',
          '--s7-status-col', 'S5决策', '--s7-status-values', '新建,SP3终裁,沿用存量',
          '--s5', f'{BATCH}/审计/S8_L5对账源.csv', '--s5-status-values', '新建', '--s5-role', '业务属性',
          '--suspend', f'{BATCH}/审计/S8_SUS适配.csv',
          '--register', '04_知识/平台四目录/业务目录.xlsx']


def run_gate(extra, out_csv):
    subprocess.run(['python3', GATE, *COMMON, *extra, '--csv-out', out_csv],
                   capture_output=True, text=True)
    with open(out_csv, encoding='utf-8-sig') as fh:
        rs = list(csv.DictReader(fh))
    a6 = [r for r in rs if r['编号'] == 'A6'][0]
    npass = sum(1 for r in rs if r['结论'] == 'PASS')
    return a6, npass, len(rs)


a6_ok, np_ok, n_ok = run_gate(['--s7-table-col', '表英文名称'], '/tmp/mul215_gate_ok.csv')
a6_bad, np_bad, n_bad = run_gate([], '/tmp/mul215_gate_noflag.csv')
add('A6 权威跑法（--s7-table-col 表英文名称）', '28/28 PASS，应交 61＝交付 61',
    f"{a6_ok['结论']}（{np_ok}/{n_ok}）；{a6_ok['实测'][:150]}",
    'PASS' if a6_ok['结论'] == 'PASS' else 'FAIL')
add('A6 照抄交付评论跑法（漏 --s7-table-col）', '应可复现 → 同 PASS',
    f"{a6_bad['结论']}（{np_bad}/{n_bad}）：S7 默认列「物理表（表名@库）」取空→源集 0",
    'FAIL' if a6_bad['结论'] == 'FAIL' else 'PASS', 'R-N9 跑法不可照抄复现')
add('A6 证据件 md5', '本席实跑 == 交付附件',
    f"本席 {hashlib.md5(open('/tmp/mul215_gate_ok.csv', 'rb').read()).hexdigest()}；"
    '交付附件 16abeb3e8810eedccba2f202223b4925',
    'PASS' if hashlib.md5(open('/tmp/mul215_gate_ok.csv', 'rb').read()).hexdigest()
    == '16abeb3e8810eedccba2f202223b4925' else 'FAIL', '结论真、证据真，唯跑法记述有误')

# ── 交付面残留（议题四①②③④）────────────────────────────
plan = pd.read_csv(f'{BATCH}/产物/S7_挂载方案.csv', dtype=str, keep_default_na=False, encoding='utf-8-sig')
named = plan[(plan['L4逻辑实体'] != '') & (~plan['L4逻辑实体'].str.startswith('（'))]
is_reuse = (named['S5决策'] == '沿用存量') | ((named['S5决策'] == 'SP3终裁') & named['S5审批状态'].str.contains('沿用'))
n_new, n_reu = named[~is_reuse]['L4逻辑实体'].nunique(), named[is_reuse]['L4逻辑实体'].nunique()

v1 = open(f'{BATCH}/产物/S7_视图1_目录全景.md', encoding='utf-8').read()
stale = [n for n, pat in [('行14 计数「新建 38／沿用 5」', '新建 38／沿用 5'),
                          ('§3.2 标题「新建 L4（38 个）」', '新建 L4（38 个）'),
                          ('§3.3 标题「沿用在册 L4（5 个）」', '沿用在册 L4（5 个）')] if pat in v1]
in32 = [n for n in ('申报附列资料', '进项影像导入批次')
        if re.search(rf'^- \*\*{n}\*\*.*S5=沿用存量', v1[v1.index('### 3.2'):v1.index('### 3.3')], re.M)]
add('清单外①·视图1 计数/清单未随改判更新', '0 处陈旧计数（现算新建 %d／沿用 %d）' % (n_new, n_reu),
    f'残留 {len(stale)} 处：{("、".join(stale) or "无")}；两条沿用实体仍列在 §3.2 新建清单内：{in32}',
    'FAIL' if (stale or in32) else 'PASS',
    '同文件 §二目录树已改【沿用】→ 文件内自相矛盾')

tiers = plan['置信度档'].value_counts().to_dict()
sec4 = v1[v1.index('## 四、挂载面分档汇总'):v1.index('## 五')]
decl_single = re.search(r'人工-单例新建 \| (\d+)', sec4)
decl_rev = re.search(r'复核建议 \| (\d+)', sec4)
add('清单外①b·视图1 §四 分档表（本席扩展发现）', f"人工-单例新建 {tiers.get('人工-单例新建')}／复核建议 {tiers.get('复核建议')}",
    f"表内写 {decl_single.group(1) if decl_single else '?'}／{decl_rev.group(1) if decl_rev else '?'}",
    'PASS' if (decl_single and int(decl_single.group(1)) == tiers.get('人工-单例新建')
               and int(decl_rev.group(1)) == tiers.get('复核建议')) else 'FAIL',
    '议题未列；未随两表改判联动')

gen_s7 = open(f'{BATCH}/审计/S7_执行脚本.py', encoding='utf-8').read()
hard = re.search(r"len\(cnt\['nl4'\]\) == (\d+)", gen_s7)
add('清单外②·生成器 A18 硬编码断言', f'A18 常量应为现算新建 L4={n_new}',
    f"硬编码 == {hard.group(1) if hard else '?'}（现算 {n_new}）→ 下次重跑 A18 必 FAIL",
    'FAIL' if hard and int(hard.group(1)) != n_new else 'PASS', 'E11 事实回潮：数据变了断言没跟')

zero_rows = plan[(plan['置信度档'] == '复核建议') & (plan['置信度分'] == '0')]
bad_chan = zero_rows[zero_rows['挂载通道'].str.contains('级联通道未达阈')]
add('清单外④b·档↔分值↔通道 自洽（本席扩展发现）',
    '复核建议 行须 分=70＋通道=L3 语义匹配（先例 5/5）',
    f'档=复核建议 且 分=0 共 {len(zero_rows)} 行 序{zero_rows["序号"].tolist()}；'
    f'其中通道仍写「级联通道未达阈」{len(bad_chan)} 行',
    'FAIL' if len(zero_rows) else 'PASS', '只改档未联动 分/通道 → 出现无规则路径可生成的组合')

s5 = pd.read_csv(f'{BATCH}/产物/S5_L4归并建议.csv', dtype=str, keep_default_na=False, encoding='utf-8-sig')
COL = 'L4逻辑实体（主题词+后缀）'
prec = s5[(s5['三选一决策'] == '沿用存量') & (~s5['序号'].isin(['17', '19']))]
add('清单外③·S5「L4逻辑实体」列沿用行命名一致性', '7 条沿用行同一口径（在册名）',
    f"5 条先例={prec[COL].tolist()}；序17/19={s5[s5['序号'].isin(['17','19'])][COL].tolist()}",
    'FAIL', '生成器 l4_map 直读该列→S7 挂载通道与 A6 假红随之回潮（本席实测复现，见下）')

# ── 深检：生成器回潮实测（QC215_DEEP=1）─────────────────
if DEEP:
    wt = '/tmp/mul215_wt'
    subprocess.run(['git', 'worktree', 'remove', '--force', wt], capture_output=True)
    shutil.rmtree(wt, ignore_errors=True)
    subprocess.run(['git', 'worktree', 'add', '--detach', wt, REV], capture_output=True, text=True)

    def run_gen(script, root):
        """在隔离 worktree 内重跑生成器。

        两个脚本的根目录解析方式不同，必须分别隔离，否则会写回真源仓库：
          S7_执行脚本.py 用 `--root`（默认 /home/knodo/catalog-workspace，必须显式覆盖）
          S5_执行脚本.py 用 env REPO（默认同上）
        """
        extra = ['--root', root] if 'S7_' in script else []
        return subprocess.run(['python3', f'{BATCH}/审计/{script}', *extra], cwd=root,
                              env={**os.environ, 'REPO': root}, capture_output=True, text=True).stdout

    def changed_cells(root):
        out = subprocess.run(['git', '-c', 'core.quotepath=false', 'diff', '--numstat'], cwd=root,
                             capture_output=True, text=True).stdout
        return [l.split('\t', 2)[2] for l in out.strip().split('\n') if l.strip()]

    # ① 原样重跑 S7 生成器 → A18 红（断言常量与现算不符）
    o1 = run_gen('S7_执行脚本.py', wt)
    a18 = [l for l in o1.splitlines() if l.startswith(('FAIL', 'PASS')) and 'A18' in l]
    ch1 = changed_cells(wt)
    subprocess.run(['git', 'checkout', '--', '.'], cwd=wt, capture_output=True)
    add('清单外②实锤·S7 生成器原样重跑', 'A18 应 PASS 且产物零变化',
        f"{a18[0][:70] if a18 else '?'}；被改写件 {len(ch1)} 个：{ch1}",
        'PASS' if (a18 and a18[0].startswith('PASS') and not ch1) else 'FAIL',
        'A18 常量 38 ≠ 现算 36；若通过重启生成器回填，两表改判格会被冲销')

    # ② 只把 A18 常量改 38→36 再跑 → S7 自证全绿（但重生成仍以 S5 存量命名为源）
    g = f'{wt}/{BATCH}/审计/S7_执行脚本.py'
    src = open(g, encoding='utf-8').read()
    open(g, 'w', encoding='utf-8').write(re.sub(r"len\(cnt\['nl4'\]\) == 38", "len(cnt['nl4']) == 36", src))
    o2 = run_gen('S7_执行脚本.py', wt)
    tail2 = [l for l in o2.splitlines() if l.startswith('断言 ')]
    ch2 = [c for c in changed_cells(wt) if 'S7_执行脚本.py' not in c]
    add('清单外②修法验证·A18 常量 38→36', 'S7 自证转全绿（27 条 0 FAIL）',
        f"{tail2[0] if tail2 else '?'}；重生成改写 {len(ch2)} 个产物",
        'PASS' if tail2 and 'FAIL 0' in tail2[0] else 'FAIL',
        '但重生成会以 S5 存量命名为源，故单修 A18 不足以止血——见下行端到端')
    subprocess.run(['git', 'checkout', '--', '.'], cwd=wt, capture_output=True)

    # ②b 端到端：S5 生成器名表改在册名 → 重生成 S5 → 重生成 S7 → 两表全链路正确
    g5 = f'{wt}/{BATCH}/审计/S5_执行脚本.py'
    s5src = open(g5, encoding='utf-8').read()
    s5src = s5src.replace("'进项影像导入批次信息'", "'进项影像导入批次'").replace("'申报附列资料模板信息'", "'申报附列资料'")
    open(g5, 'w', encoding='utf-8').write(s5src)
    open(g, 'w', encoding='utf-8').write(re.sub(r"len\(cnt\['nl4'\]\) == 38", "len(cnt['nl4']) == 36", src))
    run_gen('S5_执行脚本.py', wt)
    run_gen('S7_执行脚本.py', wt)
    e2e = pd.read_csv(f'{wt}/{BATCH}/产物/S7_挂载方案.csv', dtype=str, keep_default_na=False, encoding='utf-8-sig')
    e2e = e2e[e2e['序号'].isin(['42', '44'])]
    rows_e2e = [f"序{r['序号']} {r['L4逻辑实体']}/{r['置信度分']}/{r['置信度档']}/{r['S5决策']}"
                for _, r in e2e.iterrows()]
    ok_e2e = all('信息' not in x and '/70/复核建议/沿用存量' in x for x in rows_e2e)
    add('清单外③修法验证·S5 名表改在册名后全链路重生成', '序42/44 = 在册名/70/复核建议/沿用存量，A6 仍 PASS',
        f"{'；'.join(rows_e2e)}", 'PASS' if ok_e2e else 'FAIL',
        'S5_执行脚本 L4_OVERRIDE ＋ S7 A18 常量两处同修即闭环（本席实测）')
    subprocess.run(['git', 'checkout', '--', '.'], cwd=wt, capture_output=True)

    # ③ S5 生成器原样重跑 → 序17/19 三选一决策回「新建」
    o3 = run_gen('S5_执行脚本.py', wt)
    ch3 = changed_cells(wt)
    d3 = subprocess.run(['git', 'diff', '--', f'{BATCH}/产物/S5_L4归并建议.csv'], cwd=wt,
                        capture_output=True, text=True).stdout
    back = d3.count(',新建,') > 0
    add('清单外③实锤·S5 生成器原样重跑', '产物零变化',
        f"被改写件 {len(ch3)} 个：{ch3}；序17/19 回「新建」={back}",
        'FAIL' if ch3 else 'PASS',
        'S5_执行脚本 L4_OVERRIDE 仍写提案名 → 决策随之回新建，S7 通道/A6 连带回潮')
    subprocess.run(['git', 'checkout', '--', '.'], cwd=wt, capture_output=True)

    # ④ S7 派生产物未随改判再生（三档.xlsx / 自证件 md5）
    import openpyxl
    wb = openpyxl.load_workbook(f'{BATCH}/产物/S7_挂载方案_三档.xlsx', data_only=True)
    hit = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(min_row=2, values_only=True):
            if str(row[0]) in ('42', '44'):
                hit.append(f'[{ws.title}]序{row[0]} L4={row[10]}/分={row[14]}/档={row[15]}/决策={row[16]}')
    add('清单外⑤·派生件 S7_挂载方案_三档.xlsx 未随改判再生', '序42/44 应为 在册名/70/复核建议/沿用存量',
        '；'.join(hit), 'FAIL' if any('信息' in h or '/新建/' in h or '/0/' in h for h in hit) else 'PASS',
        '议题修复面未列；同属「改判未同步展示面」')

    se = pd.read_csv(f'{BATCH}/审计/S7_自证件_快速版.csv', dtype=str, keep_default_na=False, encoding='utf-8-sig')
    stale_md5 = []
    for _, r in se.iterrows():
        if r['断言'].startswith('md5 '):
            p = f'{BATCH}/产物/{r["断言"][4:]}'
            if os.path.exists(p) and hashlib.md5(open(p, 'rb').read()).hexdigest() != r['实测/说明']:
                stale_md5.append(r['断言'][4:])
    add('清单外⑥·S7_自证件 md5 与实件不符', '0 条不符',
        f'{len(stale_md5)} 条不符：{stale_md5}', 'FAIL' if stale_md5 else 'PASS',
        '自证件 md5 快照未随改判刷新（同 MUL-104 手写快照族）')

    subprocess.run(['git', 'worktree', 'remove', '--force', wt], capture_output=True)

# ── 落盘 ────────────────────────────────────────────────
with open(OUT, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['条目', '期望', '实测', '判定', '说明'])
    w.writeheader()
    w.writerows(rows)
print(f'written {OUT}（{len(rows)} 行，DEEP={DEEP}）')
for r in rows:
    print(f"  [{r['判定']}] {r['条目']}: {r['实测'][:88]}")
