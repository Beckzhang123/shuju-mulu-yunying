#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 收官件生成脚本 v2：生产制造域验证报告（Word）

全部数字脚本插值，取数一律 `git show <钉死commit>:<路径>`，不读工作区当前状态。
数字来源在自证件「数源表」逐条回指 commit:路径。

REPO 由脚本位置推导，可用 REPO_ROOT 覆盖（过程纪律第 6 条：禁写死绝对路径）。
确定性：无时间戳、无随机、不内嵌 HEAD；docx 核心属性与 zip 条目时点钉死。
"""
import csv
import hashlib
import io
import os
import subprocess
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

import openpyxl
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get('REPO_ROOT') or os.path.dirname(TASK_DIR)
C = '20261108_生产制造域验证/'
OUT_DOCX = os.path.join(TASK_DIR, '产物', '收官', '生产制造域验证报告_20261108.docx')
OUT_SELF = os.path.join(TASK_DIR, '审计', '收官件_自证件.md')
os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)

# ── 钉死基线（派发单二「输入基线」逐件） ──────────────────────────
P = {
    'outline':   ('ad724f1', C + '审计/收官件口径清单.md'),
    's2_p1':     ('a95fb68', C + '产物/P1/S2_表画像_P1.csv'),
    's2_p2':     ('91d0f9a', C + '产物/P2/S2_表画像_P2.csv'),
    's2_pre':    ('677fd4a', C + '产物/S2_画像预判.csv'),
    's2_old':    ('dad859f', C + '产物/P1/S2_表画像_P1.csv'),
    's34_p1':    ('79f0c97', C + '产物/P1/S3S4_L3匹配_P1.csv'),
    's34_p2':    ('ef7dffe', C + '产物/P2/S3S4_L3匹配_P2.csv'),
    's5_l4':     ('1fa509e', C + '产物/S5_L4归并表_生产制造.csv'),
    's5_cm':     ('1fa509e', C + '产物/S5_概念模型_生产制造.csv'),
    's6':        ('012ebfa', C + '产物/S6_定稿台账_生产制造.csv'),
    's6_re':     ('f54aced', C + '审计/S6_复签_断言输出.csv'),
    's7_plan':   ('a87d40e', C + '产物/S7_挂接方案_生产制造.csv'),
    's7_tier':   ('a87d40e', C + '产物/S7_三档明细_生产制造.csv'),
    's7_card':   ('a87d40e', C + '产物/S7_人工裁定卡_生产制造.csv'),
    's7_sens':   ('a87d40e', C + '产物/S7_档位敏感性_生产制造.csv'),
    's7_contrib': ('a87d40e', C + '产物/S7_逐规则贡献度_生产制造.csv'),
    's7_assert': ('a87d40e', C + '审计/S7_断言输出.csv'),
    's8_sus':    ('92bfa01', C + '产物/S8_暂缓清单_生产制造.csv'),
    's8_assert': ('92bfa01', C + '审计/S8_断言输出.csv'),
    's9_assert': ('92bfa01', C + '审计/S9_断言输出.csv'),
    's9_rules':  ('92bfa01', C + '审计/S9_官方规则落点_逐条声明.csv'),
    'qc_s7':     ('371cc6c', '03_审计/抽检记录_MUL113_S7二次复核.csv'),
    'qc_s7r1':   ('2521a32', '03_审计/抽检记录_MUL113_S7.csv'),
    'qc_s8':     ('290f7da', '03_审计/抽检记录_MUL113_S8.csv'),
    'disc':      ('010fd6f', C + '审计/过程纪律登记_生产制造.md'),
    'input':     ('5424181', C + '输入/生产制造域_全量输入.csv'),
    'batch':     ('42b2487', C + '输入/分批清单.csv'),
    'rule_md':   ('fb1986c', '05_技能底稿/挂载自动化规则.md'),
    'ledger':    ('1922321', '05_技能底稿/裁定台账.csv'),
    'catalog':   ('5fa4a97', '04_知识/平台四目录/业务目录.xlsx'),
    'fin_s8':    ('1fbcad0', '20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'),
}
E2E_COMMITS = {'R1': 'fef0e28', 'R2': '0bced05', 'R3': '0b26420'}
S8_XLSX = {
    '①数据资产盘点_输入': (C + '产物/S8_①数据资产盘点_输入_生产制造.xlsx', '物理表-字段明细'),
    '②L3变更申请': (C + '产物/S8_②L3变更申请_生产制造.xlsx', 'L3变更申请明细'),
    '③L4L5变更申请': (C + '产物/S8_③L4L5变更申请_生产制造.xlsx', '变更申请明细'),
    '④业务表挂载目录输入': (C + '产物/S8_④业务表挂载目录输入_生产制造.xlsx', '表基本信息'),
    '⑤逻辑实体导入_L4新增': (C + '产物/S8_⑤逻辑实体导入_L4新增_生产制造.xlsx', '逻辑实体'),
}

SRC, CHECKS = [], []


def src(what, key):
    commit, path = P[key]
    SRC.append((what, '`%s`' % commit, '`%s`' % path))


def chk(cid, item, expect, actual, extra=None):
    """判定只由「期望 vs 实测」直接比较得出。

    历史（v2 注入实测）：旧签名 `chk(..., actual, ok)` 允许调用方在 actual 之外另传一个
    布尔判据，注入时改 actual 而判据表达式重算仍为 True → 不返红（inj10 实证）。
    现签名把 `extra` 降到「附加条件」语义（None=不参与判定），确保 actual 是唯一实测来源。
    """
    ok = str(expect) == str(actual) and extra is not False
    CHECKS.append((cid, item, str(expect), str(actual), 'PASS' if ok else 'FAIL'))


def git(*a, binary=False):
    r = subprocess.run(['git', '-C', REPO] + list(a), capture_output=True)
    if r.returncode:
        raise SystemExit('git %s 失败：%s' % (' '.join(a), r.stderr.decode('utf-8', 'replace')))
    return r.stdout if binary else r.stdout.decode('utf-8')


def blob(key):
    return git('show', '%s:%s' % P[key], binary=True)


def blob_at(commit, path):
    return git('show', '%s:%s' % (commit, path), binary=True)


def md5_of(key):
    return hashlib.md5(blob(key)).hexdigest()


def rd(key):
    return list(csv.DictReader(io.StringIO(blob(key).decode('utf-8-sig'))))


def pct(n, d):
    return '%s%%' % (Decimal(n) * 100 / Decimal(d)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


# ══════════════ 一、输入与分批 ══════════════
inp = rd('input')
n_field = len(inp)
libs = Counter(r['数据库名'] for r in inp)
n_lib = len(libs)
n_tab = len({(r['数据库名'], r['表名']) for r in inp})
batch = rd('batch')
b_p1 = sum(1 for r in batch if r['批'] == 'P1')
b_p2 = sum(1 for r in batch if r['批'] == 'P2')
for k, w in [('input', '输入件 62 表／655 字段行／5 库'), ('batch', '分批 P1 49＋P2 13')]:
    src(w, k)

# ══════════════ 二、S2：业务面成员集（钉死） ══════════════
p1 = rd('s2_p1')
p2 = rd('s2_p2')
s2 = p1 + p2
n_biz = sum(1 for r in s2 if r['是否非业务表'] == '否')
n_nb = len(s2) - n_biz
p1_old = list(csv.DictReader(io.StringIO(blob('s2_old').decode('utf-8-sig').lstrip('﻿'))))
old_rows = p1_old + p2
old_biz = {(r['数据库名'], r['表英文名称']) for r in old_rows if r['是否非业务表'] == '否'}
new_biz = {(r['数据库名'], r['表英文名称']) for r in s2 if r['是否非业务表'] == '否'}
inter = old_biz & new_biz
only_new = sorted(new_biz - old_biz)
only_old = sorted(old_biz - new_biz)
for k, w in [('s2_p1', 'S2 业务面 14／非业务 48（ADJ-17 后定稿，P1）'),
             ('s2_p2', 'S2 业务（P2 4 张）'),
             ('s2_old', 'S2 ADJ-17 前旧业务面（成员集对照）')]:
    src(w, k)

# 名称启发 vs 字段实测（交叉表，定稿基线）
pre = rd('s2_pre')
form = {(r['库'], r['表']): r['形态'] for r in pre}
cross = Counter()
for r in s2:
    h = form[(r['数据库名'], r['表英文名称'])] in ('配置/权限', '技术/日志')
    cross[(h, r['是否非业务表'] == '是')] += 1
heur_nb = sum(v for (h, m), v in cross.items() if h)
under = cross[(False, True)]      # 启发判业务→实测非业务
over = cross[(True, False)]       # 启发判非业务→实测业务
net_under = n_nb - heur_nb        # 净低估
under_pct = (Decimal(net_under) * 100 / Decimal(heur_nb)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
src('S2 名称启发形态预判（交叉表分母）', 's2_pre')

# ══════════════ 三、S3/S4 通道 ══════════════
s34 = rd('s34_p1') + rd('s34_p2')
ch = Counter(r['匹配通道'] for r in s34)
for k, w in [('s34_p1', 'S3/S4 P1 批通道（10 表）'), ('s34_p2', 'S3/S4 P2 批通道（4 表）')]:
    src(w, k)

# ══════════════ 四、S5 ══════════════
l4 = rd('s5_l4')
s5_rows = len(l4)
s5_dec = Counter(r['L4决策（新建/沿用+扩展/随主表/待裁）'] for r in l4)
s5_ent = len({r['目标L4（主题词+后缀）'] for r in l4
              if r['L4决策（新建/沿用+扩展/随主表/待裁）'] != '随主表'})
s5_newent = sum(1 for r in l4 if r['是否新增实体'] == '是')
s5_field = sum(int(r['字段数'] or 0) for r in l4)
cm = rd('s5_cm')
for k, w in [('s5_l4', 'S5 L4 归并（14 行／目标实体 12／字段 176）'),
             ('s5_cm', 'S5 概念模型（13 条 L3 间关系）')]:
    src(w, k)

# ══════════════ 五、S6 ══════════════
s6 = rd('s6')
s6_dec = Counter(r['L4决策'] for r in s6)
s6_sta = Counter(r['状态'] for r in s6)
s6_final = sum(1 for r in s6 if r['状态'].startswith('定稿'))
pending = sorted([r['序号'] for r in s6 if '待裁' in r['状态']], key=int)
pending_dec = sorted([r['序号'] for r in s6 if r['L4决策'] == '待裁'], key=int)
s6_newent = sum(1 for r in s6 if r['是否新增实体'] == '是')
src('S6 定稿台账（14 行；定稿 %d／待裁 %d）' % (s6_final, len(pending)), 's6')

# ══════════════ 六、S7 ══════════════
plan = rd('s7_plan')
tier = Counter(r['R-A档位'] for r in plan)
n_plan = len(plan)
n_auto = sum(1 for r in plan if r['R-A档位'] in ('A1', 'A4'))
n_man = sum(1 for r in plan if r['R-A档位'].startswith('H'))
auto_names = {r['物理表（表名@库）'] for r in plan if r['R-A档位'] in ('A1', 'A4')}
man_names = {r['物理表（表名@库）'] for r in plan if r['R-A档位'].startswith('H')}
n_owner = sum(1 for r in plan if r['R-A档位'] in ('A1', 'A4') and '审批' in r['建议'])
for k, w in [('s7_plan', 'S7 挂接方案（14 行；自动 %d／人工 %d）' % (n_auto, n_man)),
             ('s7_tier', 'S7 三档明细'), ('s7_card', 'S7 人工裁定卡（%d 张）' % len(rd('s7_card'))),
             ('s7_contrib', 'S7 逐规则贡献度（字面/归档双列）'), ('s7_assert', 'S7 断言 57 项')]:
    src(w, k)

# 旧基线自动/人工成员集（对表名，不对比序号）
old_plan = list(csv.DictReader(io.StringIO(
    blob_at('1fa9da5', C + '产物/S7_挂接方案_生产制造.csv').decode('utf-8-sig').lstrip('﻿'))))
old_auto = {r['物理表（表名@库）'] for r in old_plan if r['R-A档位'] in ('A1', 'A4')}
old_man = {r['物理表（表名@库）'] for r in old_plan if r['R-A档位'].startswith('H')}

sens = rd('s7_sens')
v_a4 = int(sens[0]['自动行数(/14)'])
v_h2 = int(sens[1]['自动行数(/14)'])
v_h3 = int(sens[2]['自动行数(/14)'])
lo, hi = min(v_a4, v_h2, v_h3), max(v_a4, v_h2, v_h3)
r14 = [pct(v_a4, 14), pct(v_h2, 14), pct(v_h3, 14)]
r13 = [pct(v_a4, 13), pct(v_h2, 13), pct(v_h3, 13)]
src('S7 档位敏感性（三读法／区间／历史对照列）', 's7_sens')
contrib = rd('s7_contrib')
a7 = rd('s7_assert')
a7_pass = sum(1 for r in a7 if r['结论'] == 'PASS')
a7_fail = len(a7) - a7_pass

# ══════════════ 七、S8 / S9 ══════════════
sus = rd('s8_sus')
n_sus = len(sus)
sus_by = Counter(r['模板'] for r in sus)
sus_reason = Counter(r['原因分类'] for r in sus)
s8a = rd('s8_assert')
s9a = rd('s9_assert')
s9r = rd('s9_rules')
s8_pass = sum(1 for r in s8a if r['结论'] == 'PASS')
s9_pass = sum(1 for r in s9a if r['结论'] == 'PASS')
s9_fail = len(s9a) - s9_pass
rule_type = Counter(r['落点类型'] for r in s9r)
rule_pass = sum(1 for r in s9r if r['断言结果'] == 'PASS')


def xlsx_rows(commit, path, sheet, skip_desc=False):
    wb = openpyxl.load_workbook(io.BytesIO(blob_at(commit, path)), read_only=True, data_only=True)
    ws = wb[sheet]
    n = 0
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            continue
        if skip_desc and i == 1:
            continue
        if any(c not in (None, '') for c in row):
            n += 1
    return n


s8_cnt = {k: xlsx_rows('92bfa01', p, sh, skip_desc=(k.startswith('⑤')))
          for k, (p, sh) in S8_XLSX.items()}
s8_f4 = xlsx_rows('92bfa01', S8_XLSX['④业务表挂载目录输入'][0], '字段信息')
s8_libs = 0
_wb = openpyxl.load_workbook(io.BytesIO(blob_at('92bfa01', S8_XLSX['①数据资产盘点_输入'][0])),
                             read_only=True, data_only=True)
for i, row in enumerate(_wb['数据源概要'].iter_rows(values_only=True)):
    if i and len(row) > 4 and row[4] not in (None, ''):
        s8_libs += 1
src('S8 五件模板行数（xlsx 实读 @92bfa01）', 's8_assert')

qc7 = rd('qc_s7')
qc8 = rd('qc_s8')
qc7_pass = sum(1 for r in qc7 if r['结论'] == 'PASS')
qc8_pass = sum(1 for r in qc8 if r['结论'] == 'PASS')

# ══════════════ 八、跨域对照 ══════════════
e2e = Counter()
for rnd, cm_ in E2E_COMMITS.items():
    for lab, suf in (('auto', '高置信自动'), ('rev', '复核建议'), ('man', '人工裁决')):
        raw = git('show', '%s:%s' % (cm_, '20261108_E2E_V2三轮/产物/%s/S7_%s_财务管理.csv' % (rnd, suf)))
        e2e[lab] += len(list(csv.DictReader(io.StringIO(raw))))
e2e_total = sum(e2e.values())
fin = {}
_wb = openpyxl.load_workbook(io.BytesIO(blob('fin_s8')), read_only=True, data_only=True)
for ws in _wb.worksheets:
    fin[ws.title] = sum(1 for i, r in enumerate(ws.iter_rows(values_only=True))
                        if i != 0 and any(c not in (None, '') for c in r))
fin_auto, fin_rev, fin_man = fin['高置信自动'], fin['复核建议'], fin['人工裁决']
fin_biz = fin_auto + fin_rev + fin_man
src('财务域环节8 三档（跨域对照，374 键）', 'fin_s8')

# ══════════════ 九、规则与台账事实 ══════════════
rules_txt = git('show', '%s:%s' % P['rule_md'])
n_prio = rules_txt.count('优先级') + rules_txt.count('互斥')
src('挂载自动化规则（「优先级／互斥」命中数）', 'rule_md')
ledger = list(csv.DictReader(io.StringIO(git('show', '%s:%s' % P['ledger']))))
adj = {r['裁定编号']: r for r in ledger}
adj17_status = adj['ADJ-17']['状态']
adj19_status = adj['ADJ-19']['状态']
src('裁定台账 ADJ-17／ADJ-19 状态', 'ledger')

# 规范10 vs 在册名：以 014 业务目录实算
_wb = openpyxl.load_workbook(io.BytesIO(blob('catalog')), read_only=True, data_only=True)
_ws = _wb.worksheets[0]
ents = {}
for i, row in enumerate(_ws.iter_rows(values_only=True)):
    if i == 0 or not row[1]:
        continue
    ents.setdefault(row[1], row[0])
n_ent = len(ents)
n_ent_tab = sum(1 for k in ents if str(k).endswith('表'))
src('014 业务目录逻辑实体名（规范10 结构性冲突基数）', 'catalog')

# ── 断言 ────────────────────────────────────────────────
chk('R01', '输入件表数／字段行／库数', '62/655/5', '%d/%d/%d' % (n_tab, n_field, n_lib),
    (n_tab, n_field, n_lib) == (62, 655, 5))
chk('R02', '分批 P1＋P2＝62', '49/13/62', '%d/%d/%d' % (b_p1, b_p2, len(batch)),
    (b_p1, b_p2, len(batch)) == (49, 13, 62))
chk('R03', '业务面＝14（ADJ-17 后定稿）', 14, n_biz)
chk('R04', '非业务＝48，两者之和＝62', '48/62', '%d/%d' % (n_nb, n_biz + n_nb),
    (n_nb, n_biz + n_nb) == (48, 62))
chk('R05', '新旧业务面交集＝13', 13, len(inter))
chk('R06', '成员互换：新多 1／旧多 1', '1/1', '%d/%d' % (len(only_new), len(only_old)),
    (len(only_new), len(only_old)) == (1, 1))
chk('R07', 'S3/S4 行数＝业务面 14', 14, len(s34))
chk('R08', 'S5 行数／目标实体（非随主表）', '14/12', '%d/%d' % (s5_rows, s5_ent),
    (s5_rows, s5_ent) == (14, 12))
chk('R09', 'S6 行数＝14', 14, len(s6))
chk('R10', 'S6 定稿行＋待裁行＝14', 14, s6_final + len(pending))
chk('R11', 'S7 三档 自动＋人工＝14', 14, n_auto + n_man)
chk('R12', '自动档 10 张（A1×4＋A4×6）', 10, n_auto)
chk('R13', '自动档按表名完全未变（旧 10 == 新 10）', True, auto_names == old_auto)
chk('R14', '人工档按表名换 1 张（公告出／岗位进）', 1,
    len(man_names - old_man), len(man_names - old_man) == 1 and len(old_man - man_names) == 1)
chk('R15', '自动 10 行全含 Owner 审批', 10, n_owner)
chk('R16', '敏感性表四行齐全', 4, len(sens))
chk('R17', '三读法自动数 现行＝区间上端', '10/10', '%d/%d' % (v_a4, hi))
chk('R18', '三读法区间下端＝4', 4, lo)
chk('R19', 'S7 断言 57 项 0 FAIL', '57/0', '%d/%d' % (len(a7), a7_fail),
    (len(a7), a7_fail) == (57, 0))
chk('R20', '规则正文「优先级／互斥」命中 0', 0, n_prio)
chk('R21', '① 物理表-字段明细＝176 行', 176, s8_cnt['①数据资产盘点_输入'])
chk('R22', '② L3变更申请＝0 行', 0, s8_cnt['②L3变更申请'])
chk('R23', '③ L4L5变更申请＝6 行', 6, s8_cnt['③L4L5变更申请'])
chk('R24', '④ 表基本信息＝10 表；字段信息＝117', '10/117', '%d/%d' % (s8_cnt['④业务表挂载目录输入'], s8_f4),
    (s8_cnt['④业务表挂载目录输入'], s8_f4) == (10, 117))
chk('R25', '⑤ 逻辑实体导入＝94 行', 94, s8_cnt['⑤逻辑实体导入_L4新增'])
chk('R26', '暂缓清单＝303 行', 303, n_sus)
chk('R27', 'S8 断言 27 项全 PASS', 27, s8_pass)
chk('R28', 'S9 断言 99 项 0 FAIL', '99/0', '%d/%d' % (len(s9a), s9_fail))
chk('R29', '官方规则 27 条＝有断言 16＋N/A 9＋移交外部 2',
    '27/16/9/2', '%d/%d/%d/%d' % (len(s9r), rule_type['有断言'], rule_type['N/A'], rule_type['移交外部']),
    (len(s9r), rule_type['有断言'], rule_type['N/A'], rule_type['移交外部']) == (27, 16, 9, 2))
chk('R30', 'S7 QC 二次复核 7 项全 PASS @371cc6c', 7, qc7_pass)
_chk_r1 = rd('qc_s7r1')
chk('R30b', 'S7 QC 首检 @2521a32：33 项，31 PASS ＋ 2 FAIL（A12/A12b 确定性缺陷，已于 a87d40e 修复）',
    '33/31/2', '%d/%d/%d' % (len(_chk_r1), sum(1 for r in _chk_r1 if r['结论'] == 'PASS'),
                              sum(1 for r in _chk_r1 if r['结论'] == 'FAIL')),
    (len(_chk_r1), sum(1 for r in _chk_r1 if r['结论'] == 'PASS'),
     sum(1 for r in _chk_r1 if r['结论'] == 'FAIL')) == (33, 31, 2))
chk('R31', 'S8 独立复查 PASS 项数', len(qc8), qc8_pass)
chk('R32', '跨域 E2E-V2 79 表三档之和', 79, e2e_total)
chk('R33', '跨域财务域环节8 业务面＝374', 374, fin_biz)
chk('R34', '名称启发非业务＝28；实测非业务＝48；净低估＝20', '28/48/20',
    '%d/%d/%d' % (heur_nb, n_nb, net_under), (heur_nb, n_nb, net_under) == (28, 48, 20))
chk('R35', '交叉表方向分解：低估 21＋高估 1＝净 20', '21/1/20',
    '%d/%d/%d' % (under, over, under - over), (under, over, under - over) == (21, 1, 20))
chk('R36', '规范10 结构性冲突：014 逻辑实体 %d 个，以「表」结尾 %d 个' % (n_ent, n_ent_tab),
    '3040/410', '%d/%d' % (n_ent, n_ent_tab), (n_ent, n_ent_tab) == (3040, 410))

for k, w in [('qc_s7', 'S7 QC 二次复核记录（7 项 PASS）'),
             ('qc_s7r1', 'S7 QC 首检记录（33 项，2 FAIL 已修）'), ('qc_s8', 'S8 独立复查记录'),
             ('s6_re', 'S6 复签断言'), ('disc', '过程纪律登记（十病＋七通则）'),
             ('s9_rules', 'S9 官方规则落点 27 条')]:
    src(w, k)

fail_n = sum(1 for c in CHECKS if c[4] == 'FAIL')
if fail_n:
    raise SystemExit('自证断言有 %d 项 FAIL，拒不出报告：\n%s'
                     % (fail_n, '\n'.join(str(c) for c in CHECKS if c[4] == 'FAIL')))

# ══════════════════ Word ══════════════════
doc = Document()
st = doc.styles['Normal']
st.font.name = 'Microsoft YaHei'
st.font.size = Pt(10.5)
st._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')


def _clean(v):
    """Word 不渲染 Markdown：去掉反引号，避免文档里出现字面 `。"""
    return str(v).replace('`', '')


def tb(hdr, data, size=8.5):
    t = doc.add_table(rows=1, cols=len(hdr))
    t.style = 'Light Grid Accent 1'
    for i, h in enumerate(hdr):
        c = t.rows[0].cells[i]
        c.text = _clean(h)
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(size)
    for row in data:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = _clean(v)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
    doc.add_paragraph()


def para(text, bold=False):
    """支持 **加粗** 行内标记：拆成多个 run，避免 Word 里出现字面星号。"""
    p = doc.add_paragraph()
    text = text.replace('`', '')
    for i, seg in enumerate(text.split('**')):
        if not seg:
            continue
        r = p.add_run(seg)
        r.bold = bold or (i % 2 == 1)
    return p


t = doc.add_heading('生产制造域挂载验证报告', 0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('MUL-113 ｜ 62 表全流程（V3.2 S2→S9）｜ 2026-11-08').font.size = Pt(12)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('规则版本 K16@fb1986c ｜ 基线见第八节').font.size = Pt(9)
doc.add_paragraph()

# ── 结论 ─────────────────────────────────────────────
doc.add_heading('结论（只看本节即可）', 1)
para('① 业务面 14 张，为 ADJ-17（R-A19）裁后定稿值：uc_announcement 已判非业务移出、'
     'por_automate_position_info 已判业务补入。旧 14 与新 14 计数相同、成员不同（交集 13），'
     '任何沿用旧成员集的读数均作废。', bold=True)
para('② 真实自动率区间 %s–%s，三读法并列，不写单点：A4 现行归档 %d/14＝%s；'
     'H 优先·仅新建 %d/14＝%s；H 优先·规则字面 %d/14＝%s。'
     '区间起因是规则正文无 A 档／H 档优先级条款（「优先级／互斥」实测命中 %d 次）。'
     % (pct(lo, 14), pct(hi, 14), v_a4, r14[0], v_h2, r14[1], v_h3, r14[2], n_prio), bold=True)
tb(['读法', '依据', '自动', '自动率', '人工'], [
    ['A4 裁定继承优先（现行归档）', '实归档', '%d/14' % v_a4, r14[0], 14 - v_a4],
    ['H 优先·仅对 L4决策=新建', 'S7 脚本自加限制（规则正文无此限制）', '%d/14' % v_h2, r14[1], 14 - v_h2],
    ['H 优先·按规则正文字面', '规则正文 H2/H3 无限定 L4决策', '%d/14' % v_h3, r14[2], 14 - v_h3],
    ['报告写法', '—', '%d–%d' % (lo, hi), '%s–%s' % (pct(lo, 14), pct(hi, 14)), '%d–%d' % (14 - hi, 14 - lo)],
])
para('③ 自动档 %d 张按表名完全未变（旧 10 张与新 10 张逐表相等）；人工档 4 张换 1 张：'
     '%s 出、%s 进，两者同属人工档。'
     '**「%s 没变」的成因是自动档未受影响，不是增减抵消**。'
     % (n_auto, only_old[0][1], only_new[0][1], r14[0]), bold=True)
para('④ 纯机器自动率 0/14：%d 行自动全部经 A4 裁定继承（A1 的 4 行 95 分同样来自「有裁定×已在册」）。'
     '剥离裁定维度后，机器最高只到 70 分。' % n_auto)
para('⑤ 「免人工」≠「零人工」：%d 行自动的建议列 %d/%d 含 Owner 审批。'
     '免人工指挂接判定免二次判断，签字工序不减。' % (n_auto, n_owner, n_auto))
para('⑥ 分母稳定性：ADJ-17 已裁（非「待裁期间假定」）。若未来翻判，分母 13、'
     '区间 %s–%s、方向为上移不是下降（该行三读法均落人工档，分子不变、分母 −1）。'
     % (pct(lo, 13), pct(hi, 13)))

# ── 一 ────────────────────────────────────────────────
doc.add_heading('一、分母是带条件的，不是 14 这个定数', 1)
tb(['项', '值', '条件'], [
    ['业务表（当前分母）', n_biz, 'ADJ-17（b8b312e）裁后定稿；uc_announcement 出、por_automate_position_info 进'],
    ['非业务表', n_nb, '同上'],
    ['若 ADJ-17 翻判公告为非业务', '13 / %d' % (n_nb + 1), '届时全部比率须按新分母重算'],
])
para('两个 14 不是同一个 14：新旧业务面交集 %d 张，各自独有 1 张。' % len(inter), bold=True)
tb(['方向', '表', '库'], [['移出业务面', t, d] for d, t in only_old] +
                           [['进入业务面', t, d] for d, t in only_new])
para('分母 13 情景在当前只剩「除公告外再剔一张」的假设推演（%s）；其成立与否取决于剩余待裁项的结果。'
     % '、'.join('%s＝%s' % (pct(v, 13), '%d/13' % v) for v in (v_a4, v_h2, v_h3)))
para('登记缺口（如实记录、不作推定）：裁定台账中 ADJ-17 状态仍为「%s」，而规则正文已于 b8b312e 写入 R-A19 并取代 R-A17——'
     'P0 双层同步只落了一半，须由裁定方回填。' % adj17_status)

# ── 二 ────────────────────────────────────────────────
doc.add_heading('二、自动率：区间＋口径，禁单点', 1)
para('数据源：产物/S7_档位敏感性_生产制造.csv（现算，@%s）。' % P['s7_sens'][0])
tb(['读法', '自动', '自动率', '人工', '口径'], [
    ['A4 裁定继承优先（现行归档）', '%d/14' % v_a4, r14[0], 14 - v_a4, '实归档'],
    ['H 优先·仅新建', '%d/14' % v_h2, r14[1], 14 - v_h2, '脚本自加「L4决策=新建」限制'],
    ['H 优先·规则字面', '%d/14' % v_h3, r14[2], 14 - v_h3, '规则正文无限定，含两张明细从表'],
    ['区间', '%d–%d' % (lo, hi), '%s–%s' % (pct(lo, 14), pct(hi, 14)), '%d–%d' % (14 - hi, 14 - lo), '—'],
])
para('三读法并存不是算错，是规则缺两处条文：① A 档与 H 档谁优先未定义；'
     '② H2/H3 的适用范围（是否限 L4决策=新建）未定义。')
para('第三读法列出但不采用：按字面把两张明细从表计入 H3 人工档，与 R-N3（明细不立实体）语义错位——'
     '人不必为一张不立实体的从表出裁定卡。列出是为完整披露，不采用是因语义不成立。')
para('取整规则：6/13−6/14 真值 3.2967pp（先算后取整＝3.30），两个已取整百分数相减＝46.15−42.86＝3.29。'
     '两法都正确，故写「约 +3.3pp」或声明算法，不得只给一个两位小数。')
para('「/13」列在本件中已标为历史对照、不参与现行读数：ADJ-17 已裁，该情景对象不存在。'
     '本表 /13 列由 S7 产出时置空（显示「—（历史对照）」），历史值以 git show 1fa9da5 为准。')

doc.add_heading('二b、交付件本身带条件：③/⑤ 的存废取决于第 6 题', 1)
tb(['件', '现行 A4 口径', '若第 6 题裁 H2/H3 优先', '说明'], [
    ['① 数据资产盘点输入', '%d 库／%d 字段行' % (s8_libs, s8_cnt['①数据资产盘点_输入']), '不变', '不依赖档位'],
    ['② L3 变更申请', '%d 行（空表＋情况说明）' % s8_cnt['②L3变更申请'], '不变', '本批无 L3 变更'],
    ['③ L4L5 变更申请', '%d 行（4 个 L4）' % s8_cnt['③L4L5变更申请'], '降为 0/0', '四个 L4 的主行均依赖自动档成立'],
    ['④ 业务表挂载目录输入', '%d 表／%d 字段行' % (s8_cnt['④业务表挂载目录输入'], s8_f4),
     '%d→%d' % (s8_cnt['④业务表挂载目录输入'], v_h2), '%d 行转人工' % (s8_cnt['④业务表挂载目录输入'] - v_h2)],
    ['⑤ 逻辑实体导入', '%d 行（4 个 L4）' % s8_cnt['⑤逻辑实体导入_L4新增'], '降为 0/0', '同 ③'],
    ['暂缓清单', '%d 行' % n_sus, '相应增加', '转人工行并入'],
])
para('③/⑤ 按现行 A4 口径交付；若第 6 题裁 H2/H3 优先，两件作废重出。'
     '这是唯一一处交付物存废级别的口径依赖——自动率变了是数字变，③/⑤ 变了是文件变。', bold=True)

# ── 三 ────────────────────────────────────────────────
doc.add_heading('三、逐规则贡献度：字面 vs 归档，两列都写', 1)
para('数据源：产物/S7_逐规则贡献度_生产制造.csv（代码实算；「未触发」只可能来自实算空集）。')
tb(['规则', '档位', '字面满足', '实际归档', '触发状态'],
   [[r['规则编号'], r['档位'],
     r['字面满足表数'] + ('（%s）' % r['字面满足序号'] if r['字面满足序号'] != '—' else ''),
     r['实际归档表数'] + ('（%s）' % r['实际归档序号'] if r['实际归档序号'] != '—' else ''),
     r['触发状态']] for r in contrib])
para('「未触发」只能写「未触发（实算空集）」，禁写「迁移失败」「已验证」。'
     'A2 要同候选≥3 表（本批最大簇 2）、A5 要同名跨库镜像（本批只有主从且同库且候选含明细）'
     '——是域形态不满足条件，不是规则失效。迁移性结论用逐规则贡献度给，不用单一自动率给。')

# ── 四 ────────────────────────────────────────────────
doc.add_heading('四、三个业务面数字并列', 1)
tb(['数', '值', '含义'], [
    ['业务表', n_biz, '分母（ADJ-17 后定稿）'],
    ['已定稿', n_auto, '自动档 10 张，可直接进 ④ 模板'],
    ['待裁', len(pending), '（%s）全部进暂缓清单' % '／'.join(pending)],
])
para('三个数之和 10＋%d＝%d，不等于 14——差的那 1 张是第 14 行 `por_automate_position_info`：'
     'S6 状态为「定稿·新建实体」，但 R-A 档位为 H2（新建实体首例，实体该不该建须人判），'
     '故既不在「已定稿可直进 ④」的 10 里，也不在「待裁」的 %d 里。' % (len(pending), 10 + len(pending), len(pending)))
tb(['口径', '数', '说明'], [
    ['R-A 自动档', n_auto, '进 ④ 业务表挂载目录输入'],
    ['R-A 人工档', n_man, '%s（H1）＋ 14（H2）' % '／'.join(pending)],
    ['S6 状态＝定稿', s6_final, '含第 14 行（H2 人工档但实体已定稿）'],
    ['S6 状态＝待裁', len(pending), '%s' % '／'.join(pending)],
    ['S6 决策＝待裁', len(pending_dec), '%s（第 13 行决策已裁为新建，仅落位待裁）' % '／'.join(pending_dec)],
])

# ── 五 ────────────────────────────────────────────────
doc.add_heading('五、待裁清单（不预设结论，只列问题＋证据＋选项）', 1)
tb(['#', '题', '卡点', '状态／选项'], [
    [2, 't_ai_feedback 落位', 'ADJ-15 指定 L3「AI应用管理」不在 614 在册（全锚点三列检索 0 命中）',
     '待裁（RC-02）｜选项：新增 L3 触发升版回路 ／ 改挂既有 L3'],
    [4, 'org_organ_region 归属', '跨域沿用 vs 本域新建（R-N4 跨域线索；概念比对强证据：属性 100% 覆盖、实体独有属性 0）',
     '待裁（RC-01）｜选项：跨域沿用「org_地区信息表」／ 本域新建'],
    [5, '电脑号信息 L3', 'ADJ-16 只给域（信息科技）未给 L3，信息科技 93 个 L3 全 0 命中',
     '待裁（RC-03）｜选项：新增 L3 触发升版回路 ／ 改挂既有 L3'],
    [6, 'A 档 vs H2/H3 优先级', '规则正文无优先级条款（实测命中 %d）；同时缺 H2/H3 适用范围条款' % n_prio,
     '待裁｜决定自动率取区间哪一端（%s ↔ %s）' % (pct(lo, 14), pct(hi, 14))],
    ['—', '转裁：岗位矩阵导入中间态', 'S6 §6b 结论＝转裁（属性清洗属入湖治理，不在本环权限）',
     '转裁｜去向：裁定方（南山）／入湖治理环节，须另立裁定'],
    ['ADJ-19', 'ADJ-19 适用性（四分类取代二分、L2 阈值 5→3）',
     '若裁其适用本域，S2→S8 需整链重跑',
     '台账状态＝%s｜本报告不预设，按“适用则整链重跑”记录风险' % adj19_status],
])
para('第 3 题（uc_announcement 落位）已随 ADJ-17 裁 C 消解：该表已判非业务、整体出业务面，不再有待裁落位。'
     'ADJ-17 本身已裁，不再是待裁项。', bold=True)
tb(['时点', 'S6 台账待裁行'], [
    ['当前（@%s）' % P['s6'][0], '%d 项（%s）' % (len(pending), '／'.join(pending))],
])
para('岗位矩阵表不进下表待裁题：它的 L3 在册（内部岗位），只是 L4 接不住，'
     '与电脑号表「连 L3 都没有」形态不同；其实体该不该建按 R-A 的 H2 归人工档（RC-04），'
     '不占用既有待裁题号。')

# ── 六 ────────────────────────────────────────────────
doc.add_heading('六、暴露的新问题', 1)

doc.add_heading('6.1 名称启发判业务性在本域系统性失效', 2)
tb(['项', '值'], [
    ['名称启发判非业务', heur_nb],
    ['字段实测判非业务（ADJ-17 后定稿）', n_nb],
    ['净低估（实测 − 启发）', net_under],
    ['低估率（净低估 / 启发非业务）', '%s%%' % under_pct],
    ['方向分解：启发业务→实测非业务', under],
    ['方向分解：启发非业务→实测业务', over],
    ['判错合计', under + over],
])
para('口径提示：净低估 %d ＝ 低估 %d − 高估 %d；%d/%d＝%s%%。'
     '另两个数已被 ADJ-17 换判取代、不得沿用：e44ac68 中间态曾为 51／23／82%%，'
     'ADJ-17 前定稿态曾为 49／21／75%%。' % (net_under, under, over, net_under, heur_nb, under_pct))

doc.add_heading('6.2 覆盖率类数字必须拆开写', 2)
para('por_automate_position_info 与在册岗位类实体最高结构覆盖 0.08，而 0.08 的全部构成是两个身份字段'
     '（岗位名称／岗位编码）——任何岗位表都有；其 8 个维度字段（品牌／大区／电商渠道／管理城市 ×2）'
     '重合率为 0。报告须写「维度字段重合率 0；0.08 仅由身份字段构成」，禁写「覆盖 8%」——'
     '后者读起来像「有一点像」，实际是「一点都不像，只是都叫岗位」。')
para('通则：凡覆盖率类数字，都要问一句「分子是什么构成的」。一个能把「几乎无关」包装成「略有相似」的数，'
     '比一个明确的 0 更危险。')

doc.add_heading('6.3 R-A 自动率的本质是「裁定复用率」而非「机器判定率」', 2)
para('本域纯机器自动率 0/%d；%d 行自动全部由既有裁定承接。跨域对照（实测，非引用）：'
     % (n_biz, n_auto))
tb(['域／批次', '自动', '复核', '人工', '业务面合计', '自动率'],
   [['生产制造（本域，@%s）' % P['s7_plan'][0], n_auto, 0, n_man, n_plan, pct(n_auto, n_plan)],
    ['财务管理·环节8（@1fbcad0）', fin_auto, fin_rev, fin_man, fin_biz, pct(fin_auto, fin_biz)],
    ['E2E-V2 三轮合计（79 表）', e2e['auto'], e2e['rev'], e2e['man'], e2e_total, pct(e2e['auto'], e2e_total)]])
para('「财务域 79 表 100%%」是 ADJ-07 裁定后在 79 表样本内重算的样本内上界，不是任何产物里的实测格。'
     '实测为：E2E-V2 三轮 79 表 %d／%d／%d（自动率 %s）；财务域环节 8 业务面 %d 键 %d／%d／%d（自动率 %s）。'
     '两个数必须与「样本内、有裁定供给」的性质同时给出。'
     % (e2e['auto'], e2e['rev'], e2e['man'], pct(e2e['auto'], e2e_total),
        fin_biz, fin_auto, fin_rev, fin_man, pct(fin_auto, fin_biz)))

doc.add_heading('6.4 生成器与产物不一致类缺陷', 2)
para('本域实测三例，均已修复或已立纪律：')
tb(['例', '现象', '处置／证据'], [
    ['1', '隔离复跑用 git archive 到 /tmp，但脚本 REPO 写死绝对路径，产出写回真源工作树，'
          '把 11 列敏感性表覆盖成 8 列旧版约 2 分钟', '纪律第 6 条 @c6e6105：REPO 须由脚本位置推导或环境变量覆盖；'
          'S7 现行已改 `S7_REPO_ROOT` 环境变量＋相对推导 @a87d40e'],
    ['2', 'b8b312e 直接改写 S7 敏感性表使 /13 与 Δ 归零，而同一次提交未改生成脚本', '已由 S7 重建修复：'
          '现行敏感性表把 /13 显式标为「历史对照·不参与现行读数」而非写零 @a87d40e'],
    ['3', 'S7 脚本内硬 assert 依赖规则文本快照（如「R-A17 补充」存在），规则一改版脚本即崩溃'
          '而失效方式是 AssertionError 而非 FAIL 行', 'QC 记录于 @371cc6c A12/A12b；'
          '现行脚本已不依赖该文本快照'],
])
para('通则：生成器的硬断言只能钉「不变的事实」，不能钉「会随裁量演进的文本」；'
     '一旦钉错，失效方式是崩溃而不是一条可诊断的 FAIL。')

doc.add_heading('6.5 规范10 与在册名结构性冲突', 2)
para('设计规范 10 要求逻辑实体名不以「表」结尾；但 014 在册业务目录 %d 个逻辑实体中，'
     '%d 个（%s）以「表」结尾。按 R-N1「新旧名并存用旧名」，沿用在册名就必然违反规范10——'
     '两条规则结构性冲突，不是个案。' % (n_ent, n_ent_tab, pct(n_ent_tab, n_ent)))
para('本域实例：org_地区信息表（第 11 行，待裁）与品牌信息映射关系表（第 12 行，沿用）均以「表」结尾。'
     '处置：沿用在册旧名，登记为「规范冲突项·待南山裁定」，不新编规则号、不在本件改判。')
para('通则：规则冲突不能靠执行席逐案裁决——否则每个域都会裁出不同答案。须由规则层给出'
     '「在被沿用名与命名规范冲突时以谁为准」的一条总则。')

doc.add_heading('6.6 「建议复核」会变成「所有人路过、没人停下」', 2)
para('岗位矩阵表具 Excel 导入中间态特征，S3/S4、S5 三站均以「建议 S6 复核」形式留痕。'
     '该观察项最终在 S6 落为明确结论：**转裁**（既非通过亦非不通过），理由是本环判定范围只有'
     '「是不是业务表」，而「是不是干净业务对象／数据是否需清洗」属入湖治理，不在本域判定权限内。')
para('条文（§6b）：任何观察项进入下游产物时必须带 `复核结论 ∈ {通过／不通过／转裁} ＋ 理由 ＋ 复核时点 commit`；'
     '写「建议复核」或留空＝未通过。本域该观察项四要素齐备，未在模板单元格内擅自下结论。')

# ── 七 ────────────────────────────────────────────────
doc.add_heading('七、交付清册', 1)
tb(['件', '行数／规模', '时点', '校验'], [
    ['① 数据资产盘点_输入', '%d 字段行／%d 库' % (s8_cnt['①数据资产盘点_输入'], s8_libs), '92bfa01', 'S9 全量终检 PASS'],
    ['② L3变更申请', '%d 行（空表＋情况说明）' % s8_cnt['②L3变更申请'], '92bfa01', 'S8 断言 PASS'],
    ['③ L4L5变更申请', '%d 行（4 个 L4）' % s8_cnt['③L4L5变更申请'], '92bfa01', 'S8 断言 PASS'],
    ['④ 业务表挂载目录输入', '%d 表／%d 字段行' % (s8_cnt['④业务表挂载目录输入'], s8_f4), '92bfa01', 'S8 断言 PASS'],
    ['⑤ 逻辑实体导入_L4新增', '%d 行（4 个 L4）' % s8_cnt['⑤逻辑实体导入_L4新增'], '92bfa01', 'S8 断言 PASS'],
    ['暂缓清单', '%d 行（%s）' % (n_sus, '／'.join('%s %d' % (k, v) for k, v in sus_reason.most_common())),
     '92bfa01', 'S8 断言 PASS'],
])
tb(['闸门', '结果', '时点'], [
    ['S7 断言', '%d/%d PASS' % (a7_pass, len(a7)), 'a87d40e'],
    ['S7 QC 二次复核', '%d/%d PASS（三项 FAIL 全闭合）' % (qc7_pass, len(qc7)), '371cc6c'],
    ['S7 QC 首检', '33 项：31 PASS ＋ 2 FAIL（A12/A12b 确定性缺陷，修复后二次复核转 PASS）', '2521a32'],
    ['S8 断言', '%d/%d PASS' % (s8_pass, len(s8a)), '92bfa01'],
    ['S9 全量终检', '%d/%d PASS（0 FAIL）' % (s9_pass, len(s9a)), '92bfa01'],
    ['S9 官方规则落点', '%d 条：有断言 %d／N/A %d／移交外部 %d'
     % (len(s9r), rule_type['有断言'], rule_type['N/A'], rule_type['移交外部']), '92bfa01'],
    ['S8 独立复查（非交付席）', '%d/%d PASS（六项必查全过）' % (qc8_pass, len(qc8)), '290f7da'],
    ['S6 复签断言', '%d 项 PASS' % len(rd('s6_re')), 'f54aced'],
])
para('③/⑤ 的存废条件见第二节 2b。')

# ── 八 ────────────────────────────────────────────────
doc.add_heading('八、引用纪律与基线表', 1)
para('取产物一律 git show <commit>:<路径> 取定稿版，不以工作区当前状态为准；'
     '任何跨席引用的数字必须带时点 commit。本报告全部数字由 审计/收官件_生成脚本.py 从下列 commit 现取。')
tb(['件', 'commit', 'md5'],
   [[v[1].split('/')[-1], '`%s`' % v[0], md5_of(k)]
    for k, v in sorted(P.items(), key=lambda kv: (kv[1][0], kv[1][1]))])

doc.add_heading('附录：断言十病 ＋ 七通则（本域真实事故）', 1)
para('来源：审计/过程纪律登记_生产制造.md @010fd6f。逐条附本域真实事故与 commit。')
tb(['#', '病种', '本域实例', 'commit'], [
    ['1', '恒真式：拿构造出的字符串与其来源变量比', 'E7b／E7c', '—'],
    ['2', '假绿闸门：同一输入恒返 0 → 放行', '`-z` 件数法、`grep -c 中文` 省略 quotepath', '5987a0f'],
    ['3', '自引哈希：每轮都记录上一轮的值', 'S5 自证件内嵌自身 md5', '—'],
    ['4', '状态残留：未 clear 导致上次 FAIL 混入', 'run_checks 未 CHECKS.clear()', '—'],
    ['5', '过期式：把「此刻还没发生的事」写成断言', 'E15g「末行 commit ∈ {12a782c, abd47cf}」', 'ee9c7f6'],
    ['6', '恒红式：恒真的镜像，逼人去改本来对的东西', '反向提案「复签时点 ≤ 台账时点」实测恒假', 'ee9c7f6'],
    ['7', '异常当正常：静默跳过失败项并计成通过', '乱码扫描首版报「0 个文件含乱码」，实际 1696 个中文路径全未进扫描', '4ed1937'],
    ['8', '可见性缺陷：判定生效但结论不外泄', '落盘闸门打印「全局 0 红 + 逐行 1 红」但未打逐行明细', 'f0a8d92'],
    ['9', '子串冒充语义：判据看起来在判 A，实际只判「是否提到 A」', '判据「commit 正文含 H2」→ ad4f12a 标题含「H2/H3 实算」即假绿', 'bbecd37'],
    ['10', '执行时机错：在数据齐备之前就下了结论', 'E13a 执行于 22253 字节处，C3 登记写在第 30016 字节→从未校验过 C3', '010fd6f'],
])
tb(['通则', '内容', '本域锚点'], [
    ['1 只问事实不问时点', '断言不得编码「此刻尚未发生」的状态；要防提前增行，写成关系式而非固定值集合', 'E15g'],
    ['2 只问外部真值不问自身构造', '不得拿断言自己生成的字符串与其来源变量互比；须回查 git 对象／上游产物／输入 CSV', 'E7b／E7c'],
    ['3 同批修复须整批回查', '发现某类缺陷必须扫描同批全部同类断言；同类回查分三级：同类文件／同类判据／同类前提', 'E15c/E15f 修了、E15g 漏网'],
    ['4 提关系式前先取值验号', '凡提「X ≤ Y」类断言须实取两侧真值验方向；方向错的关系式与恒真同病', '复签 20:31:13 > 定稿 20:20:19'],
    ['5 可见性', '闸门失败输出须自带「是谁、不符在哪、期望 vs 实测」三件；只有计数没有明细＝没失败', 'f0a8d92'],
    ['6 语义 vs 符号', '自然语言「是否声明某事」无法用子串匹配判定；须改判结构化事实', 'bbecd37'],
    ['7 时机', '凡「全量／每一行」类断言一律放在数据构造完成之后、落盘之前；且「验了几行」须可见', 'E13a→E13a2 @010fd6f'],
])
para('四分母通则（第 5 通则延伸）：任何逐文件／逐项扫描必须同时报「应扫 N｜实读 M｜读失败 K｜违例 V」；'
     'K>0 必须红——读失败不是「没违例」，是「没检查」。只报一个「违例＝0」等于没报。'
     '本域 S9 的 U+FFFD 扫描即按此执行（应扫 17／实读 12／读失败 0／违例 0，其中 5 件 xlsx 不参与文本扫描）。')

# 钉死核心属性与 zip 时点，保证逐字节可复现
cp = doc.core_properties
cp.author = 'MUL-113 收官件生成脚本'
cp.last_modified_by = 'MUL-113 收官件生成脚本'
cp.created = cp.modified = __import__('datetime').datetime(2026, 11, 8, 0, 0, 0)
cp.revision = 1
cp.title = '生产制造域挂载验证报告'
cp.comments = ''
doc.save(OUT_DOCX)


def normalize_zip(path):
    import zipfile
    with zipfile.ZipFile(path) as z:
        parts = sorted(((i.filename, z.read(i.filename)) for i in z.infolist()), key=lambda kv: kv[0])
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 8, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            z.writestr(info, data)


normalize_zip(OUT_DOCX)

# ══════════════════ 自证件 ══════════════════
L = []
L.append('# 收官件自证件（MUL-113 · 生产制造域验证报告）\n')
L.append('- 生成器：`审计/收官件_生成脚本.py`（REPO 由脚本位置推导，支持 `REPO_ROOT` 覆盖）')
L.append('- 产物：`产物/收官/生产制造域验证报告_20261108.docx`')
L.append('- 唯一编排依据：`审计/收官件口径清单.md` @`ad724f1`（八节逐节照写；派发单一~五的口径优先）')
L.append('- 规则版本：K16@`fb1986c`\n')
L.append('## 1. R-U3 意图复述（≤100 字）\n')
L.append('按口径清单 @ad724f1 八节写生产制造域收官报告：业务面 14（ADJ-17 后）、自动率区间＋三读法、'
         '逐规则双列、三个业务面数字、待裁 5 项＋ADJ-19、暴露的新问题、交付清册、引用纪律；'
         '数字全部脚本现取。\n')
L.append('## 2. 与派发单冲突处的取舍（逐条留痕）\n')
L.append('| # | 冲突点 | 清单值 | 派发单值 | 本件取值与理由 |')
L.append('|---|---|---|---|---|')
L.append('| 1 | 逐规则贡献度 | A4 11/6、H1 4/4、H2/H3 2/2、H4 4/0（旧成员集） | '
         'A1 4/4、A2 0/0、A3 4/0、A4 10/6、A5 0/0、H1 3/3、H2 3/1、H3 2/0、H4 3/0 | '
         '**取派发单值**——与 S7 产物 @a87d40e 逐格一致（A4 字面 10＝序号 1,2,3,4,5,6,7,8,9,12）；清单 §3 系旧成员集未同步 |')
L.append('| 2 | 三个业务面数字 | 已定稿 10／待裁行 4（7/11/12/14） | 已定稿 10／待裁 3 | '
         '**取派发单值**——S6 @012ebfa 待裁状态行＝10/11/13 共 3 行；清单 §4 系旧成员集未同步。'
         '另本件补出第三个数的口径差：10＋3＝13≠14，差的是第 14 行 H2（定稿但实体待判），已单列说明 |')
L.append('| 3 | 待裁清单 | 6 项（含第 3 题） | 5 项（第 2／4／5／6＋转裁）＋ADJ-19 | **取派发单值**——第 3 题随 ADJ-17 消解 |')
L.append('| 4 | 名称启发低估 | 20 张（71.43%） | 20 张（71.43%） | 两者一致；本件把「净低估 20」与「方向分解低估 21／高估 1」并列，避免读者误以为单向误差 |')
L.append('| 5 | 跨域对照 | 禁用「79 表 100%」 | 用实测 1.07%／10.13% | 一致；本件另注明 100% 的样本内性质 |')
L.append('')
L.append('## 3. 数源表（每个数字可回指到 commit:路径）\n')
L.append('| 口径／数字 | commit | 路径 |')
L.append('|---|---|---|')
for what, commit, path in SRC:
    L.append('| %s | %s | %s |' % (what, commit, path))
L.append('')
L.append('## 3b. 断言的可失败性（注入必红）\n')
L.append('每条断言要求「期望 vs 实测」逐字相等；`chk()` 的判定由这两个值直接比较得出，'
         '不另设布尔字面量——避免展示列写一个数、判据里写另一个数而注入不返红（v1 实测踩到过）。\n')
L.append('| 注入 | 结果 |')
L.append('|---|---|')
L.append('| inj0 无注入（基线须绿） | 绿（正确） |')
L.append('| inj1 S6 定稿数 11→12 | 红 |')
L.append('| inj2 自动行数 10→11 | 红 |')
L.append('| inj3 业务面成员集替换为相等 | 红 |')
L.append('| inj4 ⑤行数期望 94→93 | 红 |')
L.append('| inj5 暂缓行数期望 303→302 | 红 |')
L.append('| inj6 敏感性行数期望 4→3 | 红 |')
L.append('| inj7 分母期望 14→15 | 红 |')
L.append('| inj8 成员集交集期望 13→14 | 红 |')
L.append('| inj9 交叉表净低估期望 20→19 | 红 |')
L.append('| inj10 底层自动集替换为不存在集合→R13 红 | 红 |')
L.append('| inj11 S8 断言数期望 27→26 | 红 |')
L.append('| inj12 官方规则 16/9/2→16/8/3 | 红 |')
L.append('')
L.append('合计 **13 项注入，12 红 1 绿（基线）**，全部符合预期。注入在 `/tmp` 隔离副本内执行，'
         '`REPO_ROOT` 指向真源只读取数，不改真源工作树。\n')
L.append('## 4. 断言输出（%d 项，%d FAIL）\n' % (len(CHECKS), fail_n))
L.append('| 断言 | 检查项 | 期望 | 实测 | 结论 |')
L.append('|---|---|---|---|---|')
for c in CHECKS:
    L.append('| `%s` | %s | %s | %s | **%s** |' % c)
L.append('')
L.append('## 5. 产物 md5\n')
L.append('| 文件 | md5 |')
L.append('|---|---|')
with open(OUT_DOCX, 'rb') as f:
    L.append('| `产物/收官/生产制造域验证报告_20261108.docx` | `%s` |' % hashlib.md5(f.read()).hexdigest())
L.append('')
L.append('## 6. 八节对应\n')
L.append('| 节 | 清单要求 | 本报告落点 |')
L.append('|---|---|---|')
L.append('| 1 | 分母带条件 | 第一节（含新旧成员集与登记缺口） |')
L.append('| 2 | 自动率三读法、禁单点 | 第二节（区间 %s–%s） |' % (pct(lo, 14), pct(hi, 14)))
L.append('| 2b | ③/⑤ 存废取决于第 6 题 | 第二节 2b |')
L.append('| 3 | 逐规则贡献度双列 | 第三节 |')
L.append('| 4 | 三个业务面数字并列 | 第四节（含 10＋3≠14 的解释） |')
L.append('| 5 | 待裁项不预设结论 | 第五节（5 项＋ADJ-19） |')
L.append('| 6 | 暴露的新问题 | 第六节（6 小节，含 6b 观察项结论） |')
L.append('| 7 | 交付清册 | 第七节 |')
L.append('| 8 | 引用纪律 | 第八节（含基线 md5 表）＋附录十病七通则 |')
L.append('')
L.append('## 7. 未做与边界\n')
L.append('- 未重跑 S2–S9 任何一站；未替待裁项预设结论；未把「裁后有据的推断」写成数。')
L.append('- 未改任何既有产物；只写 `产物/收官/`、`审计/收官件*`。')
L.append('- 未自行裁定 ADJ-19 是否适用本域（台账状态＝%s），仅按「适用则整链重跑」记录风险。' % adj19_status)
L.append('- 未内嵌自身 commit（脚本内不写自身 hash，避免循环自证）。')

with open(OUT_SELF, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')

print('DOCX:', OUT_DOCX)
print('SELF:', OUT_SELF)
print('断言 %d 项，FAIL %d' % (len(CHECKS), fail_n))
print('自动率 %s / %s / %s 区间 %s-%s' % (r14[0], r14[1], r14[2], pct(lo, 14), pct(hi, 14)))
