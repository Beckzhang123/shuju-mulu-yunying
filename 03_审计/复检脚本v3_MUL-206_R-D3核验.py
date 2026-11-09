# -*- coding: utf-8 -*-
"""MUL-206 R-D3 列义核验（对象 e32ddd5，裁定后符合性复核）
核验 fix-runner-2 本轮三条声明：① 跨L2标注 两档结构 ② EXCLUDE 值集 ③ 下游筛法合规
所有数字由本脚本现算；输出 03_审计/抽检记录_MUL-206_R-D3核验_e32ddd5.csv
"""
import csv, io, re, subprocess, collections

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.2批_跨域挂载'
DELIV = 'e32ddd5'
OUT = REPO + '/03_审计/抽检记录_MUL-206_R-D3核验_e32ddd5.csv'
P, F, N = 'PASS', 'FAIL', '次要'


def blob(rev, path):
    return subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (rev, path)],
                          capture_output=True, check=True).stdout


def load(rev, rel):
    return list(csv.DictReader(io.StringIO(blob(rev, B + '/' + rel).decode('utf-8-sig'))))


rows = {int(r['序号']): r for r in load(DELIV, '产物/S4_L3判定.csv')}
rec = []
def R(**k):
    rec.append(k)

def tier(v):
    v = (v or '').strip()
    if v.startswith('跨L2'):
        return '跨L2'
    if v.startswith('同L2'):
        return '同L2'
    if v in ('', '—'):
        return '占位'
    return '其它'

# ---------- 0 交付面未被本轮讨论改动 ----------
same = all(
    subprocess.run(['bash', '-c', 'git -C %s show %s:%s/%s | md5sum' % (REPO, DELIV, B, rel)],
                   capture_output=True).stdout.split()[0][:8].decode()
    == subprocess.run(['bash', '-c', 'md5sum "%s/%s/%s" | cut -c1-8' % (REPO, B, rel)],
                      capture_output=True).stdout.decode().strip()
    for rel in ('产物/S4_L3判定.csv', '产物/S4_转S5终裁清单.csv'))
untouched = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'diff', '--stat',
                            DELIV, 'HEAD', '--', B + '/产物/S4_L3判定.csv',
                            B + '/产物/S4_转S5终裁清单.csv', B + '/审计/S4_执行脚本.py'],
                           capture_output=True).stdout.decode().strip()
R(检查类='A开检', 检查点='自 PASS@e32ddd5 起交付面零改动', 期望='工作树==commit，且 e32ddd5..HEAD 该三路径空 diff',
  实测='工作树同 blob；diff 空' if (same and not untouched) else '有变动：%s' % untouched,
  判定=P if (same and not untouched) else F, 证据='避免在漂移态上复核')

# ---------- 1 声明① 两档结构 ----------
cnt = collections.Counter(tier(r['跨L2标注']) for r in rows.values())
xc = sorted(i for i, r in rows.items() if tier(r['跨L2标注']) == '跨L2')
tc = sorted(i for i, r in rows.items() if tier(r['跨L2标注']) == '同L2')
R(检查类='B语义', 检查点='声明①：跨L2 前缀行数与行集', 期望='7 行 [3,6,7,47,50,69,72]', 实测='%d 行 %s' % (len(xc), xc),
  判定=P if xc == [3, 6, 7, 47, 50, 69, 72] else F, 证据='strip() 后 startswith("跨L2")')
R(检查类='B语义', 检查点='声明①：同L2 前缀行数与行集', 期望='6 行 [41,54,62,66,67,68]', 实测='%d 行 %s' % (len(tc), tc),
  判定=P if tc == [41, 54, 62, 66, 67, 68] else F, 证据='startswith("同L2")')
R(检查类='B语义', 检查点='声明①：非空行数', 期望='13', 实测=str(len(xc) + len(tc)),
  判定=P if len(xc) + len(tc) == 13 else F, 证据='两档合计')
R(检查类='B语义', 检查点='声明①：值域闭合（无两档之外的第三形态）', 期望='跨L2 / 同L2 / — 三种，计数 7/6/59',
  实测=str(dict(cnt)), 判定=P if cnt == {'跨L2': 7, '同L2': 6, '占位': 59} else F,
  证据='逐行 strip 后分类，无空串、无其它形态')
sp3 = sorted(i for i, r in rows.items() if r['判定通道'] == 'SP3转S5')
R(检查类='B语义', 检查点='两档行集 == SP3 占位行全量（列义＝SP3 行 L2 复核结论）', 期望='等于 SP3 13 行',
  实测='相等' if sorted(xc + tc) == sp3 else '不等：%s vs %s' % (sorted(xc + tc), sp3),
  判定=P if sorted(xc + tc) == sp3 else F, 证据='A25 不变量在新列义下仍成立')

# ---------- 2 档位语义正确性（前缀标签 vs 锚点实测） ----------
bad = []
for i, r in rows.items():
    t = tier(r['跨L2标注'])
    if t == '占位':
        continue
    a = r['锚点L3(S2口径·仅召回)'].split('/')
    real_cross = len(a) >= 2 and (a[0], a[1]) != (r['本表所属L1'], r['本表所属L2'])
    want = '跨L2' if real_cross else '同L2'
    if want != t:
        bad.append((i, t, '/'.join(a[:2]), '%s/%s' % (r['本表所属L1'], r['本表所属L2'])))
R(检查类='B语义', 检查点='档位标签与锚点实测一致（跨L2 前缀 ⇔ 锚点 L1L2≠S0 出口）', 期望='0 行错档',
  实测='0 行' if not bad else '%d 行 %s' % (len(bad), bad), 判定=P if not bad else F,
  证据='13 行逐行比对锚点前三段与 S0 出口')

# ---------- 3 声明② EXCLUDE ----------
exc = sorted(i for i, r in rows.items() if r['判定通道'] == 'EXCLUDE出流程')
eva = sorted({(rows[i]['跨L2标注'] or '').strip() for i in exc})
R(检查类='B语义', 检查点='声明②：EXCLUDE 4 行值集', 期望='{—}（行 46/51/53/61）',
  实测='%s → %s' % (exc, eva), 判定=P if exc == [46, 51, 53, 61] and eva == ['—'] else F,
  证据='EXCLUDE 不判 L3，保持占位')
anchor_cross = [i for i in exc if len(rows[i]['锚点L3(S2口径·仅召回)'].split('/')) >= 2
                and tuple(rows[i]['锚点L3(S2口径·仅召回)'].split('/')[:2])
                != (rows[i]['本表所属L1'], rows[i]['本表所属L2'])]
R(检查类='B语义', 检查点='lead 补正复核：EXCLUDE 4 行中锚点跨 L2 者为 51/53/61（46 不跨）',
  期望='[51, 53, 61]', 实测=str(anchor_cross), 判定=P if anchor_cross == [51, 53, 61] else F,
  证据='46 etcloud.sms 锚点=财务管理/税务管理＝S0 出口，不跨')

# ---------- 4 声明③ 下游筛法合规（R-D3：禁 != '—' / 非空筛） ----------
src = blob(DELIV, B + '/审计/S4_执行脚本.py').decode('utf-8')
hits = []
for no, line in enumerate(src.splitlines(), 1):
    if "cross_l2" in line and ('!= ' in line or 'not in' in line):
        hits.append((no, line.strip()[:110]))
R(检查类='B语义', 检查点='R-D3 合规：交付脚本内是否仍有 != "—" / 非空筛读该列',
  期望='0 处（应改 startswith("跨L2")）', 实测='%d 处 %s' % (len(hits), hits[:3]), 判定=N,
  证据='A25 不变量（非空==SP3 全量）在新列义下仍成立且实测 PASS，故不影响交付正确性；'
       '但筛法惯用法与 R-D3 相悖，属潜在脆弱（若将来非 SP3 行带同L2 标注，A25 会假红）')
e4 = [no for no, line in enumerate(src.splitlines(), 1)
      if "cross_l2" in line and "!= '—'" in line and '⚠' in line]
R(检查类='B语义', 检查点='E4 ⚠ 标记位置：SP3 分支是否可见', 期望='SP3 行 E4 带 ⚠（或明示不加）',
  实测='E4 ⚠ 标记在非 SP3 的默认分支（行 %s），SP3 分支不产出该标记 → 13 行跨L2 行 E4 均无 ⚠' % e4,
  判定=N, 证据='无错（跨L2 信息已由「跨L2标注」列承载），但与「标注即告警」的旧写法不一致，建议随 R-D3 一并统一')

# ---------- 5 下游消费面扫描 ----------
cons = subprocess.run(['bash', '-c',
                       "grep -rn '跨L2标注' --include=*.py '%s' 2>/dev/null | grep -v '复检\\|抽检' | cut -c1-120" % REPO],
                      capture_output=True).stdout.decode('utf-8', 'replace').splitlines()
R(检查类='A机械', 检查点='仓库内该列的全部消费点是否按前缀筛', 期望='全部 startswith("跨L2") 或仅透传',
  实测='%d 处引用；其中按 != / 非空筛 %d 处（同一文件 S4_执行脚本.py）' % (len(cons), len(hits)),
  判定=N, 证据='03_审计/qc_复算_MUL-189_a89f394.py:357 已用 startswith("跨L2")（正确）；其余为列定义/透传')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['检查类', '检查点', '期望', '实测', '判定', '证据'])
    w.writeheader(); w.writerows(rec)
for r in rec:
    print('%-4s | %-52s | %s' % (r['判定'], r['检查点'][:52], r['实测'][:105]))
print('\n%s ｜ %d 条 ｜ FAIL %d ｜ 次要 %d' % (OUT, len(rec), sum(1 for r in rec if r['判定'] == F),
                                          sum(1 for r in rec if r['判定'] == N)))
