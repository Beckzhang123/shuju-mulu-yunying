#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-189 口径勘误与复核 v2 · 基线 c16b4e5（git archive 隔离快照，不碰工作树）
席位：qc-auditor

复跑：python3 03_审计/qc_勘误复核_MUL-189_Q4口径.py
输出：03_审计/抽检记录_MUL-189_Q4勘误_c16b4e5.csv

修订缘由：
  前一轮把 Q4 记成「8 处」，只扫了 `614 该 L3 在册 N 个 L4` 一种写法。
  logic-modeler 指出应为「17 行 / 34 处（判定依据＋证据指针 双列）＋S5 清单 18 处」。
  本脚本按全量正则在两列 × 两文件上重扫，并对每一处给出「真事实错 / 语义歧义」二分与数值校验。
  Q1 的 50/54 双口径亦在此固化。
"""
import csv, io, os, re, subprocess, collections

csv.field_size_limit(10 ** 9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = 'c16b4e5'
SNAP = '/tmp/qc_mul189_q4fix'
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-189_Q4勘误_c16b4e5.csv')
WSD = '20261109_第2.2批_跨域挂载'

# 全量正则：614 …在册…<数字> (个)? L4 —— 覆盖
#   614 该 L3 在册 13 个 L4 / 614 在册 116 L4 /
#   614「商品（电商）」在册、业务目录同节点在册 28 个 L4 / 614「来料检验」在册、子树 7 L4
PAT = re.compile(r'614[^｜]{0,40}?在册[^｜]{0,10}?(\d+)\s*(?:个)?\s*L4')

ROWS = []


def rec(no, kind, item, expected, actual, verdict, note):
    ROWS.append(dict(抽检序号=no, 检查类=kind, 检查点=item, 期望=expected,
                     实测=actual, 判定=verdict, 实测依据=note))


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def prep():
    if os.path.isdir(SNAP):
        subprocess.run(['rm', '-rf', SNAP])
    os.makedirs(SNAP)
    tar = subprocess.run(['git', 'archive', REV], capture_output=True, cwd=ROOT).stdout
    subprocess.run(['tar', '-x', '-C', SNAP], input=tar)


import openpyxl


def load_catalog():
    ws = openpyxl.load_workbook(os.path.join(SNAP, '04_知识/平台四目录/业务目录.xlsx'),
                                read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    byname = collections.defaultdict(set)
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        e = r[ix['*逻辑实体名称']]
        if e:
            byname[segs[-1]].add(e)
    return byname


prep()
S4 = rd(os.path.join(SNAP, WSD, '产物/S4_L3判定.csv'))
S5 = rd(os.path.join(SNAP, WSD, '产物/S4_转S5终裁清单.csv'))
CAT = load_catalog()


def scan(rows, cols):
    """返回 [(行序号, 列名, 形态, 引用数, 对象名, 实算值)]"""
    out = []
    for r in rows:
        for col in cols:
            for m in PAT.finditer(str(r.get(col, ''))):
                g = m.group(0)
                n = int(m.group(1))
                if '、' in g:          # 「614「X」在册、…N 个 L4」= 数字属目录，写法可读性差但语义正确
                    mm = re.search(r'「([^」]+)」', g)
                    tgt = mm.group(1) if mm else None
                    out.append((r['序号'], col, '歧义', n, tgt, len(CAT.get(tgt, set())) if tgt else None))
                else:                   # 「614 该 L3 在册 N 个 L4」= 数字被记到 614 名下 → 事实错
                    l3 = r.get('L3归属') or r.get('S4终裁L3') or ''
                    tgt = l3.split('/')[-1] if l3.count('/') == 2 else None
                    out.append((r['序号'], col, '真错', n, tgt, len(CAT.get(tgt, set())) if tgt else None))
    return out


hits4 = scan(S4, ['判定依据', '证据指针'])
rows4 = {h[0] for h in hits4}
tru4 = [h for h in hits4 if h[2] == '真错']
amb4 = [h for h in hits4 if h[2] == '歧义']
rec('Q4-1', '口径勘误', 'Q4 全量正则复扫 S4_L3判定（判定依据＋证据指针 双列）', '17 行 / 34 处',
    '%d 行 / %d 处（真错 %d / 歧义 %d）' % (len(rows4), len(hits4), len(tru4), len(amb4)),
    'PASS' if len(rows4) == 17 and len(hits4) == 34 else 'FAIL',
    'logic-modeler 报 17 行/34 处成立。前一轮我记 8 处＝只扫了「614 该 L3 在册 N 个 L4」一种写法，'
    '以 Q4 断言字面（归到 614 名下的 L4 数）论 8 处仍成立，但**修的时候必须按 34 处扫**，否则判定依据与'
    '证据指针会一处改一处不改。行序号=%s' % sorted(rows4, key=int))

bad_tru = [(h[0], h[1], h[3]) for h in tru4 if h[5] is not None and h[3] != h[5]]
rec('Q4-2', '口径勘误', '真事实错 8 处的数值本身是否也不对（数字归错主体 ∧ 数值错）', '0 处数值错',
    '%d 处' % len(bad_tru), 'PASS' if not bad_tru else 'FAIL',
    '真事实错 = 8 行 / 16 处（每行的判定依据＋证据指针各 1 处）；etcloud 5 行（27/116/116/116/116）'
    '数值与业务目录实算一致，仅主体错（写成 614）；ai_label 3 行因 L3 为占位符「（转 S5 终裁）」'
    '无法比较 → 这 8 行是**措辞/主体错，不是数字算错**，修法是改主语不是重算')

bad_amb = [(h[0], h[3], h[5]) for h in amb4 if h[5] is not None and h[3] != h[5]]
rec('Q4-3', '口径勘误', '歧义 9 处（「614「X」在册、…N 个 L4」）数值是否正确', '0 处错',
    '%d 处错' % len(bad_amb), 'PASS' if not bad_amb else 'FAIL',
    '9 行 18 处逐值复算全部与业务目录一致（28/15/3/28/25/23/7/2/40）；'
    '语义上「、」已把 614 在册性与目录 L4 数分开，不构成事实错，只是断句差。'
    '结论：Q4 的**必改面是 8 处真错**，**建议改面是 9 行 18 处措辞**，两者不要混为一个数去改')

hits5 = scan(S5, ['S4新增证据', '证据指针'])
tru5 = [h for h in hits5 if h[2] == '真错']
rec('Q4-4', '口径勘误', 'Q4 全量正则复扫 S4_转S5终裁清单（双列）', '18 处',
    '%d 处（真错 %d / 歧义 %d，%d 行）' % (len(hits5), len(tru5), len(hits5) - len(tru5),
                                        len({h[0] for h in hits5})),
    'PASS' if len(hits5) == 18 else 'FAIL',
    'logic-modeler 报 18 处成立；真错 %d 处（继承自 S4 的 8 处主体错），其余为歧义写法。'
    '修 S4 后须同步重出 S5 清单，否则同一错在两张表里各存一份' % len(tru5))

# --- Q1 双口径固化 ---
yes = [r for r in S4 if r['是否出流程'] == '是']
no = [r for r in S4 if r['是否出流程'] == '否']
viol = sum(1 for r in S4 if (r['是否出流程'] == '是') != (r['S2处置类'] == 'EXCLUDE'))
lost = sum(1 for r in yes if r['S2处置类'] != 'EXCLUDE')
lost_mount = sum(1 for r in yes if r['判定通道'] in
                 ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选'))
rec('Q1-1', '口径勘误', 'Q1 双口径：判据违例数 / 下游会错排的表数', '54 / 50',
    '违例 %d；是=%d 否=%d；下游错排 %d（其中挂载类 %d、SP3 类 %d）'
    % (viol, len(yes), len(no), lost, lost_mount, lost - lost_mount),
    'PASS' if viol == 54 and lost == 50 else 'FAIL',
    'logic-modeler 的 50 成立：`是 ∧ 处置类≠EXCLUDE` 共 50 行。我前一轮写的 48 = '
    '50 − SP3 4 行 + T5 2 行（口径错在把「L3 是占位符」当"未给归属"再排除一次）。'
    '**两数都对但分母不同**：50＝下游会被错误排除的物理表，54＝列语义违例（50 该否却标是 ＋ '
    '4 行 EXCLUDE 该是却标否）。后续复检一律双写，主口径用 50')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['抽检序号', '检查类', '检查点', '期望', '实测', '判定', '实测依据'])
    w.writeheader(); w.writerows(ROWS)

fails = [x for x in ROWS if x['判定'] == 'FAIL']
print('== MUL-189 Q4/Q1 口径勘误复核 @%s ==' % REV)
print('检查项 %d｜PASS %d｜FAIL %d' % (len(ROWS), len(ROWS) - len(fails), len(fails)))
for x in fails:
    print('  FAIL', x['抽检序号'], x['检查点'][:60], '|', x['实测'][:80])
for x in ROWS:
    print('  %-6s %s | %s' % (x['抽检序号'], x['判定'], x['实测'][:96]))
print('台账：%s' % OUT)
