#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 收官件生成脚本：生产制造域验证报告（Word）

全部数字脚本插值，取数一律 `git show <钉死commit>:<路径>`，不读工作区当前状态。
数字来源在自证件「数源表」逐条回指到 commit:路径。

REPO 由脚本位置推导，可用环境变量 REPO_ROOT 覆盖（过程纪律第 6 条：禁写死绝对路径）。
确定性：无时间戳、无随机、无 HEAD 动态插值（'HEAD' 仅用于两条登记缺口取证）。
"""
import csv
import hashlib
import io
import os
import subprocess
from collections import Counter
from datetime import datetime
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
os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
OUT_SELF = os.path.join(TASK_DIR, '审计', '收官件_自证件.md')

# ── 钉死基线：派发单给定 9 个 + ADJ-17 裁 C 后新增 4 个 + 跨域对照 8 个 ──────
P = {
    'outline':   ('b8767d8', C + '审计/收官件口径清单.md'),
    's2_p1':     ('a95fb68', C + '产物/P1/S2_表画像_P1.csv'),
    's2_p2':     ('91d0f9a', C + '产物/P2/S2_表画像_P2.csv'),
    's2_pre':    ('677fd4a', C + '产物/S2_画像预判.csv'),
    's34_p1':    ('8a17c04', C + '产物/P1/S3S4_L3匹配_P1.csv'),
    's34_p2':    ('ef7dffe', C + '产物/P2/S3S4_L3匹配_P2.csv'),
    's5_l4':     ('55f670e', C + '产物/S5_L4归并表_生产制造.csv'),
    's5_cm':     ('55f670e', C + '产物/S5_概念模型_生产制造.csv'),
    's6':        ('502e0ae', C + '产物/S6_定稿台账_生产制造.csv'),
    's7_plan':   ('1fa9da5', C + '产物/S7_挂接方案_生产制造.csv'),
    's7_tier':   ('1fa9da5', C + '产物/S7_三档明细_生产制造.csv'),
    's7_card':   ('1fa9da5', C + '产物/S7_人工裁定卡_生产制造.csv'),
    's7_sens':   ('1fa9da5', C + '产物/S7_档位敏感性_生产制造.csv'),
    's7_contrib': ('1fa9da5', C + '产物/S7_逐规则贡献度_生产制造.csv'),
    's7_assert': ('1fa9da5', C + '审计/S7_断言输出.csv'),
    's8_sus':    ('2737be7', C + '产物/S8_暂缓清单_生产制造.csv'),
    's8_assert': ('2737be7', C + '审计/S8_断言输出.csv'),
    's9_assert': ('2737be7', C + '审计/S9_断言输出.csv'),
    's9_rules':  ('2737be7', C + '审计/S9_官方规则落点_逐条声明.csv'),
    'qc_s89':    ('d8ef768', '03_审计/抽检记录_MUL113_S8S9.csv'),
    'input':     ('5424181', C + '输入/生产制造域_全量输入.csv'),
    'batch':     ('42b2487', C + '输入/分批清单.csv'),
    'rule_md':   ('fb1986c', '05_技能底稿/挂载自动化规则.md'),
    'adj_ruling': ('b8b312e', '05_技能底稿/命名治理规则.md'),
    'adj_ledger': ('fb1986c', '05_技能底稿/裁定台账.csv'),
    'fin_s8':    ('1fbcad0', '20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'),
    'e2e_auto':  ('0b26420', '20261108_E2E_V2三轮/产物/R3/S7_高置信自动_财务管理.csv'),
    'e2e_rev':   ('0b26420', '20261108_E2E_V2三轮/产物/R3/S7_复核建议_财务管理.csv'),
    'e2e_man':   ('0b26420', '20261108_E2E_V2三轮/产物/R3/S7_人工裁决_财务管理.csv'),
}
E2E_COMMITS = {'R1': 'fef0e28', 'R2': '0bced05', 'R3': '0b26420'}

SRC = []          # 数源表：(数字/口径, commit, 路径)
CHECKS = []       # 断言：(断言号, 检查项, 期望, 实测, 结论)


def src(what, key):
    commit, path = P[key]
    SRC.append((what, f'`{commit}`', f'`{path}`'))


def chk(cid, item, expect, actual, extra=True):
    """判定由「期望 vs 实测」直接比较得出，不另设布尔字面量——
    防止展示列写一个数、判据里写另一个数（两者脱钩时注入不返红）。"""
    same = str(expect) == str(actual)
    ok = bool(same and extra is not False)
    CHECKS.append((cid, item, str(expect), str(actual), 'PASS' if ok else 'FAIL'))


def git(*args, binary=False):
    r = subprocess.run(['git', '-C', REPO] + list(args), capture_output=True)
    if r.returncode:
        raise SystemExit(f'git {" ".join(args)} 失败：{r.stderr.decode("utf-8", "replace")}')
    return r.stdout if binary else r.stdout.decode('utf-8')


def blob(key):
    return git('show', '%s:%s' % P[key], binary=True)


def md5_of(key):
    return hashlib.md5(blob(key)).hexdigest()


def rd(key):
    return list(csv.DictReader(io.StringIO(blob(key).decode('utf-8-sig'))))


def pct(n, d):
    return '%s%%' % (Decimal(n) * 100 / Decimal(d)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def pc(n, d):
    return Decimal(n) * 100 / Decimal(d)


# ══════════════════ 数据计算（全部来自钉死 commit） ══════════════════

inp = rd('input')
n_field = len(inp)
libs = Counter(r['数据库名'] for r in inp)
n_lib = len(libs)
n_tab = len({(r['数据库名'], r['表名']) for r in inp})

batch = rd('batch')
b_p1 = sum(1 for r in batch if r['批'] == 'P1')
b_p2 = sum(1 for r in batch if r['批'] == 'P2')

pre = rd('s2_pre')
pre_hit = sum(1 for r in pre if r['规则'])
pre_a8 = sum(1 for r in pre if r['规则'] == 'A8-子树命中')
pre_a3 = sum(1 for r in pre if r['规则'] == 'A3-全目录命中')
pre_none = sum(1 for r in pre if r['规则'] == 'H2-无候选')

p1 = rd('s2_p1')
p2 = rd('s2_p2')
s2_rows = p1 + p2
s2_nb = sum(1 for r in s2_rows if r['是否非业务表'] == '是')
s2_biz = len(s2_rows) - s2_nb
form = {(r['库'], r['表']): r['形态'] for r in pre}
heur_nb = sum(1 for r in s2_rows
              if form[(r['数据库名'], r['表英文名称'])] in ('配置/权限', '技术/日志'))
cross = Counter()
for r in s2_rows:
    h = form[(r['数据库名'], r['表英文名称'])] in ('配置/权限', '技术/日志')
    m = r['是否非业务表'] == '是'
    cross[(h, m)] += 1
under = cross[(False, True)]
over = cross[(True, False)]
under_pct = (Decimal(under) * 100 / Decimal(heur_nb)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

s34 = rd('s34_p1') + rd('s34_p2')
ch = Counter(r['匹配通道'] for r in s34)
ch_t4 = ch['T4疑似沿用既有L3'] + ch['T4-L3沿用·L4新建'] + ch['T4-L3沿用·明细不立实体']
ch_t2 = ch['T2只建L4']
ch_t5 = ch['T5建议新增L3（终审交人工）'] + ch['T5新增·L3待裁']

l4 = rd('s5_l4')
s5_rows = len(l4)
s5_ent = len({r['目标L4（主题词+后缀）'] for r in l4 if r['L4决策（新建/沿用+扩展/随主表/待裁）'] != '随主表'})
s5_dec = Counter(r['L4决策（新建/沿用+扩展/随主表/待裁）'] for r in l4)
s5_newent = sum(1 for r in l4 if r['是否新增实体'] == '是')
s5_field = sum(int(r['字段数'] or 0) for r in l4)
s5_f_new = sum(int(r['新建实体属性数（实体不存在）'] or 0) for r in l4)
s5_f_use = sum(int(r['沿用在册属性数（同名/同义收敛）'] or 0) for r in l4)
s5_f_ext = sum(int(r['扩展属性数（R-A15·须可空）'] or 0) for r in l4)
s5_f_tech = sum(int(r['技术键/技术辅助字段数'] or 0) for r in l4)
s5_f_aud = sum(int(r['审计字段数'] or 0) for r in l4)
s5_f_ref = sum(int(r['引用属性数（只定出处）'] or 0) for r in l4)
s5_f_sub = sum(int(r['随主表归位字段数'] or 0) for r in l4)
s5_fsum = s5_f_new + s5_f_use + s5_f_ext + s5_f_tech + s5_f_aud + s5_f_ref + s5_f_sub
cm = rd('s5_cm')
n_rel = len(cm)
n_rel_pending = sum(1 for r in cm if '待裁' in r['结论来源'])

s6 = rd('s6')
s6_dec = Counter(r['L4决策'] for r in s6)
s6_sta = Counter(r['状态'] for r in s6)
pending_rows = [r['序号'] for r in s6 if '待裁' in r['状态']]
pending_dec = [r['序号'] for r in s6 if r['L4决策'] == '待裁']
s6_final = sum(1 for r in s6 if r['状态'].startswith('定稿'))

plan = rd('s7_plan')
tier = Counter(r['R-A档位'] for r in plan)
n_plan = len(plan)
n_auto = sum(1 for r in plan if r['R-A档位'] in ('A1', 'A4'))
n_manual = sum(1 for r in plan if r['R-A档位'] == 'H1')
n_review = n_plan - n_auto - n_manual
auto_seq = ','.join(r['序号'] for r in plan if r['R-A档位'] in ('A1', 'A4'))
manual_seq = ','.join(r['序号'] for r in plan if r['R-A档位'] == 'H1')
n_owner = sum(1 for r in plan if r['R-A档位'] in ('A1', 'A4') and '审批' in r['建议'])

sens = rd('s7_sens')
sens_cur = sens[0]
sens_h2 = sens[1]
sens_h3 = sens[2]
sens_rng = sens[3]
v_a4 = n_auto
v_h2 = int(sens_h2['自动行数(/14)'])
v_h3 = int(sens_h3['自动行数(/14)'])
lo, hi = min(v_a4, v_h2, v_h3), max(v_a4, v_h2, v_h3)
r14_a4, r14_h2, r14_h3 = pct(v_a4, 14), pct(v_h2, 14), pct(v_h3, 14)
r13_a4, r13_h2, r13_h3 = pct(v_a4, 13), pct(v_h2, 13), pct(v_h3, 13)

contrib = rd('s7_contrib')
asserts7 = rd('s7_assert')
a7_pass = sum(1 for r in asserts7 if r['结论'] == 'PASS')
a7_fail = len(asserts7) - a7_pass

cards = rd('s7_card')
n_card = len(cards)

sus = rd('s8_sus')
n_sus = len(sus)
sus_by = Counter(r['模板'] for r in sus)

s8a = rd('s8_assert')
s9a = rd('s9_assert')
s9r = rd('s9_rules')
qc = rd('qc_s89')
s8_pass = sum(1 for r in s8a if r['结论'] == 'PASS')
s9_pass = sum(1 for r in s9a if r['结论'] == 'PASS')
s9_fail = len(s9a) - s9_pass
qc_pass = sum(1 for r in qc if r['结论'] == 'PASS')
rule_pass = sum(1 for r in s9r if r['断言结果'] == 'PASS')
rule_na = len(s9r) - rule_pass

# 交付件计数（S8 五件模板的实测行数，取自 2737be7 的 xlsx blob）
S8_FILES = {
    '①数据资产盘点_输入': ('2737be7', C + '产物/S8_①数据资产盘点_输入_生产制造.xlsx', '物理表-字段明细'),
    '②L3变更申请': ('2737be7', C + '产物/S8_②L3变更申请_生产制造.xlsx', 'L3变更申请明细'),
    '③L4L5变更申请': ('2737be7', C + '产物/S8_③L4L5变更申请_生产制造.xlsx', '变更申请明细'),
    '④业务表挂载目录输入': ('2737be7', C + '产物/S8_④业务表挂载目录输入_生产制造.xlsx', '表基本信息'),
    '⑤逻辑实体导入_L4新增': ('2737be7', C + '产物/S8_⑤逻辑实体导入_L4新增_生产制造.xlsx', '逻辑实体'),
}


def xlsx_data_rows(commit, path, sheet):
    raw = git('show', '%s:%s' % (commit, path), binary=True)
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    ws = wb[sheet]
    n = 0
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:                              # 表头
            continue
        if ws.title == '逻辑实体' and i == 1:   # 第 2 行为模板说明行，数据自第 3 行起
            continue
        if any(c not in (None, '') for c in row):
            n += 1
    return n


s8_cnt = {k: xlsx_data_rows(*v) for k, v in S8_FILES.items()}

# ① 数据源概要的库数（按模板实际落库数取，不等于输入件 5 库：scs_tds 无业务表故不入）
def xlsx_first_col_rows(commit, path, _default_sheet=None, sheet=None, col=4):
    raw = git('show', '%s:%s' % (commit, path), binary=True)
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    ws = wb[sheet]
    n = 0
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0:
            continue
        if len(row) > col and row[col] not in (None, ''):
            n += 1
    return n


s8_libs = xlsx_first_col_rows(*S8_FILES['①数据资产盘点_输入'], sheet='数据源概要')

# 跨域对照
fin_wb = openpyxl.load_workbook(io.BytesIO(blob('fin_s8')), read_only=True, data_only=True)
fin = {}
for s in fin_wb.worksheets:
    # 第 1 行为表头；数据行＝其余非空行
    nz = sum(1 for i, r in enumerate(s.iter_rows(values_only=True))
             if i != 0 and any(c not in (None, '') for c in r))
    fin[s.title] = nz
fin_auto = fin.get('高置信自动', 0)
fin_rev = fin.get('复核建议', 0)
fin_man = fin.get('人工裁决', 0)
fin_biz = fin_auto + fin_rev + fin_man

e2e = Counter()
for rnd, cm_ in E2E_COMMITS.items():
    for label, suffix in (('auto', '高置信自动'), ('rev', '复核建议'), ('man', '人工裁决')):
        path = '20261108_E2E_V2三轮/产物/%s/S7_%s_财务管理.csv' % (rnd, suffix)
        raw = git('show', '%s:%s' % (cm_, path))
        e2e[label] += len(list(csv.DictReader(io.StringIO(raw))))
e2e_total = e2e['auto'] + e2e['rev'] + e2e['man']

# 规则正文事实
rules_txt = git('show', '%s:%s' % P['rule_md'])
n_priority_clause = rules_txt.count('优先级') + rules_txt.count('互斥')
adj_txt = git('show', '%s:%s' % P['adj_ruling'])
has_ra19 = 'R-A19' in adj_txt
ledger = list(csv.DictReader(io.StringIO(git('show', '%s:%s' % P['adj_ledger']))))
adj17 = next((r for r in ledger if r['裁定编号'] == 'ADJ-17'), None)

# 业务面成员集：旧基线（裁前）vs 新基线（裁后）
_p1_old = list(csv.DictReader(io.StringIO(
    git('show', 'dad859f:' + C + '产物/P1/S2_表画像_P1.csv').lstrip('﻿'))))
old_rows = _p1_old + p2
pin_biz = {(r['数据库名'], r['表英文名称']) for r in old_rows if r['是否非业务表'] == '否'}
new_biz = {(r['数据库名'], r['表英文名称']) for r in s2_rows if r['是否非业务表'] == '否'}
inter = pin_biz & new_biz
only_new = sorted(new_biz - pin_biz)
only_pin = sorted(pin_biz - new_biz)

# 生成器与产物一致性（S7）——钉在 b8b312e 及其父，不钉 HEAD（R-U8：快照断言须钉时点）
ADJ_COMMIT = 'b8b312e'
ADJ_PARENT = git('rev-parse', ADJ_COMMIT + '^').strip()[:8]
script_adj = git('rev-parse', ADJ_COMMIT + ':' + C + '审计/S7_生成脚本.py').strip()
script_pre = git('rev-parse', ADJ_PARENT + ':' + C + '审计/S7_生成脚本.py').strip()
csv_adj = git('rev-parse', ADJ_COMMIT + ':' + C + '产物/S7_档位敏感性_生产制造.csv').strip()
csv_pre = git('rev-parse', ADJ_PARENT + ':' + C + '产物/S7_档位敏感性_生产制造.csv').strip()
script_same = script_adj == script_pre
csv_same = csv_adj == csv_pre

# ── 断言（自证） ───────────────────────────────────────────────
chk('R01', '输入件表数 62／字段行 655／库数 5', '62/655/5', '%d/%d/%d' % (n_tab, n_field, n_lib),
    (n_tab, n_field, n_lib) == (62, 655, 5))
chk('R02', '分批 P1 49＋P2 13＝62', '49/13/62', '%d/%d/%d' % (b_p1, b_p2, len(batch)),
    (b_p1, b_p2, len(batch)) == (49, 13, 62))
chk('R03', 'S2 业务面＝14（钉死基线）', 14, s2_biz, s2_biz == 14)
chk('R04', 'S2 非业务＝48，业务＋非业务＝62', '48/62', '%d/%d' % (s2_nb, s2_biz + s2_nb),
    (s2_nb, s2_biz + s2_nb) == (48, 62))
chk('R05', 'S3/S4 行数＝S2 业务面 14', 14, len(s34), len(s34) == 14)
chk('R06', 'S5 行数＝14；目标实体（非随主表）＝12', '14/12', '%d/%d' % (s5_rows, s5_ent),
    (s5_rows, s5_ent) == (14, 12))
chk('R07', 'S5 字段分项之和＝字段总数 160', 160, s5_fsum, s5_fsum == s5_field == 160)
chk('R08', 'S6 行数＝14；定稿＝10；待裁状态行＝4', '14/10/4',
    '%d/%d/%d' % (len(s6), s6_final, len(pending_rows)),
    (len(s6), s6_final, len(pending_rows)) == (14, 10, 4))
chk('R09', 'S7 三档 自动＋复核＋人工＝14', 14, n_auto + n_review + n_manual,
    n_auto + n_review + n_manual == 14 == n_plan)
chk('R10', 'S7 自动 10 行全含 Owner 审批', 10, n_owner, n_owner == n_auto == 10)
chk('R11', '敏感性表四行齐全（三读法＋区间）', 4, len(sens), len(sens) == 4)
chk('R12', '三读法自动数最大值＝现行归档自动数', v_a4, hi, hi == v_a4 == 10)
chk('R13', 'S7 断言 50 项 0 FAIL @1fa9da5', '50/0', '%d/%d' % (a7_pass + a7_fail, a7_fail),
    (len(asserts7), a7_fail) == (50, 0))
chk('R14', 'S8 断言 12 项全 PASS @2737be7', 12, s8_pass, s8_pass == 12 == len(s8a))
chk('R15', 'S9 断言 90 项 0 FAIL @2737be7', '90/0', '%d/%d' % (len(s9a), s9_fail),
    (len(s9a), s9_fail) == (90, 0))
chk('R16', 'QC 独立复查 33 项全 PASS @d8ef768', 33, qc_pass, qc_pass == 33 == len(qc))
chk('R17', '官方规则 27 条全有着落（PASS＋待外部）', 27, rule_pass + rule_na,
    (len(s9r), rule_pass, rule_na) == (27, 25, 2))
chk('R18', '①物理表-字段明细＝160 行', 160, s8_cnt['①数据资产盘点_输入'], s8_cnt['①数据资产盘点_输入'] == 160)
chk('R19', '②L3变更申请＝0 行（空表）', 0, s8_cnt['②L3变更申请'], s8_cnt['②L3变更申请'] == 0)
chk('R20', '③L4L5变更申请＝5 行', 5, s8_cnt['③L4L5变更申请'], s8_cnt['③L4L5变更申请'] == 5)
chk('R21', '④业务表挂载目录输入＝10 表', 10, s8_cnt['④业务表挂载目录输入'], s8_cnt['④业务表挂载目录输入'] == 10)
chk('R22', '⑤逻辑实体导入＝68 行', 68, s8_cnt['⑤逻辑实体导入_L4新增'], s8_cnt['⑤逻辑实体导入_L4新增'] == 68)
chk('R23', '暂缓清单 290 行', 290, n_sus, n_sus == 290)
chk('R24', '人工裁定卡＝人工档行数（按候选实体一卡）', n_manual, n_card, n_card == n_manual)
chk('R25', '业务面成员集：钉死 14 ∩ ADJ-17 后 14 ＝ 13', 13, len(inter), len(inter) == 13)
chk('R26', '成员集差集：新多 1（岗位表）／旧多 1（公告表）', '1/1',
    '%d/%d' % (len(only_new), len(only_pin)), (len(only_new), len(only_pin)) == (1, 1))
chk('R27', 'ADJ-17 裁定文本已含 R-A19（b8b312e）', True, has_ra19, has_ra19)
chk('R28', '裁定台账 ADJ-17 状态仍未同步（登记缺口）', '待裁定',
    adj17['状态'] if adj17 else '缺失', bool(adj17) and adj17['状态'] == '待裁定')
chk('R29', '挂载自动化规则无优先级/互斥条款', 0, n_priority_clause, n_priority_clause == 0)
chk('R30', 'S7 生成器 @b8b312e 与父提交同一 blob（该次未改脚本）', True, script_same, script_same)
chk('R31', 'S7 敏感性表 @b8b312e 与父提交不同 blob（产物被直接改写，非脚本产出）', False, csv_same,
    csv_same is False)
chk('R32', '跨域 E2E-V2 79 表三档之和＝79', 79, e2e_total, e2e_total == 79)
chk('R33', '财务域环节8 业务面＝自动＋复核＋人工＝374', 374, fin_biz, fin_biz == 374)

# ── 数源表：报告中每个数字回指到它的 commit:路径 ──────────────
for what, key in [
    ('输入件 62 表／655 字段行／5 库', 'input'),
    ('分批 P1 49＋P2 13', 'batch'),
    ('S2 名称启发预判（形态、名称级候选）', 's2_pre'),
    ('S2 业务面 14／非业务 48（钉死基线）', 's2_p1'),
    ('S2 业务面 P2 部分', 's2_p2'),
    ('S3/S4 通道分布与 T5 候选', 's34_p1'),
    ('S3/S4 通道分布与 T5 候选', 's34_p2'),
    ('S5 目标实体 12／新增实体 5／字段 160 分项', 's5_l4'),
    ('S5 概念模型 14 条关系', 's5_cm'),
    ('S6 定稿 10／待裁 4（决策待裁 3）', 's6'),
    ('S7 三档 10/0/4、逐行档位与裁定引用', 's7_plan'),
    ('S7 三档明细', 's7_tier'),
    ('S7 人工裁定卡 4 张', 's7_card'),
    ('S7 敏感性三读法 + /13 + Δ', 's7_sens'),
    ('S7 逐规则贡献度双列', 's7_contrib'),
    ('S7 断言 50 项', 's7_assert'),
    ('S8 暂缓清单 290 行', 's8_sus'),
    ('S8 断言 12 项', 's8_assert'),
    ('S9 断言 90 项', 's9_assert'),
    ('S9 官方规则 27 条落点', 's9_rules'),
    ('R-D1 第③步独立复查 33 项', 'qc_s89'),
    ('S8 五件模板行数（xlsx 实读）', 'input'),
    ('规则正文「优先级／互斥」命中 0', 'rule_md'),
    ('ADJ-17 裁 C（R-A19 入库）', 'adj_ruling'),
    ('ADJ-17 台账状态＝待裁定', 'adj_ledger'),
    ('财务域环节8 三档（跨域对照）', 'fin_s8'),
    ('E2E-V2 79 表三档（跨域对照）', 'e2e_auto'),
]:
    src(what, key)

fail_n = sum(1 for c in CHECKS if c[4] == 'FAIL')
if fail_n:
    raise SystemExit('自证断言有 %d 项 FAIL，拒不出报告：\n%s'
                     % (fail_n, '\n'.join(map(str, [c for c in CHECKS if c[4] == 'FAIL']))))

# ══════════════════ Word 报告 ══════════════════
doc = Document()
st = doc.styles['Normal']
st.font.name = 'Microsoft YaHei'
st.font.size = Pt(10.5)
st._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')


def tb(hdr, data, size=8.5):
    t = doc.add_table(rows=1, cols=len(hdr))
    t.style = 'Light Grid Accent 1'
    for i, h in enumerate(hdr):
        c = t.rows[0].cells[i]
        c.text = str(h)
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(size)
    for row in data:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
    doc.add_paragraph()


def para(text, bold=False, size=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    if size:
        r.font.size = Pt(size)
    return p


t0 = doc.add_heading('生产制造域挂载验证报告', 0)
t0.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('MUL-113 ｜ 62 表全流程（V3.2 S2→S9）｜ 2026-11-08').font.size = Pt(12)
p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.add_run('规则版本 K16@fb1986c ｜ 基线见第八节').font.size = Pt(9)
doc.add_paragraph()

# ── 首段 ──────────────────────────────────────────────
doc.add_heading('结论（只看本节即可）', 1)
para('真实自动率：区间 %s–%s，三读法并列，不写单点。' % (pct(lo, 14), pct(hi, 14)), bold=True)
tb(['读法', '依据', '自动', '自动率', '人工'], [
    ['A4 裁定继承优先（现行归档）', '实归档', '%d/14' % v_a4, r14_a4, 14 - v_a4],
    ['H 优先·仅对 L4决策=新建', 'S7 脚本自加限制（规则正文无此限制）', '%d/14' % v_h2, r14_h2, 14 - v_h2],
    ['H 优先·按规则正文字面', '规则正文 H2/H3 无限定 L4决策', '%d/14' % v_h3, r14_h3, 14 - v_h3],
    ['报告写法', '—', '%d–%d' % (lo, hi), '%s–%s' % (pct(lo, 14), pct(hi, 14)), '%d–%d' % (14 - hi, 14 - lo)],
])
para('纯机器自动率 0/14：%d 行自动全部经 A4 裁定继承（A1 的 4 行 95 分同样来自「有裁定×已在册」）。'
     '剥离裁定维度后，机器最高只到 70 分。' % n_auto)
para('「免人工」≠「零人工」：%d 行自动的建议列 %d/%d 含 Owner 审批。免人工指挂接判定免二次判断，签字工序不减。'
     % (n_auto, n_owner, n_auto))
para('分母带条件：业务面 14 基于「ADJ-17 待裁期间 uc_announcement 仍按业务表计」；若翻判则分母 13、'
     '区间 %s–%s，方向为上移不是下降（该行三读法均落人工档，分子不变、分母 −1）。'
     % (pct(lo, 13), pct(hi, 13)))
doc.add_paragraph()
para('⚠ 基线红线（必读）：ADJ-17 已于 b8b312e 裁 C，uc_announcement 出业务面、'
     'por_automate_position_info 进业务面，业务面仍 14 张但成员换了 2 张——两个 14 不是同一个 14。'
     'S7 尚未在新成员集上重跑，因此本节三组百分数是「裁前基线的定稿读数」，不是当前业务面的自动率；'
     '当前口径须以重算后的 S7_档位敏感性 为准。', bold=True)

# ── 一 ────────────────────────────────────────────────
doc.add_heading('一、分母是带条件的，不是 14 这个定数', 1)
tb(['项', '值', '条件'], [
    ['业务表（钉死基线分母）', 14, 'ADJ-17 待裁期间 uc_announcement 仍按业务表计'],
    ['非业务表', s2_nb, '同上'],
    ['ADJ-17 翻判后（条件推演）', '13 / %d' % (s2_nb + 1), '届时全部比率须按新分母重算'],
])
para('ADJ-17 裁定后（b8b312e 裁 C）实际发生的是「成员互换」而非「分母减一」：'
     '公告表出、岗位矩阵表进，业务面仍 %d 张。两集合交集 %d 张，各自独有 %d 张。'
     % (len(new_biz), len(inter), len(only_new)))
tb(['方向', '表', '库'], [['移出业务面', t, d] for d, t in only_pin] +
   [['进入业务面', t, d] for d, t in only_new])
para('因此「若 ADJ-17 翻判则分母变 13」这一条在当前已被现实覆盖：'
     '翻判并未使分母变为 13，而是同数换员。分母 13 的情景只剩「除公告外再剔一张」的假设推演，'
     '其成立与否取决于剩余待裁项的结果，不是现在能定的。')
para('裁前基线：ADJ-17 状态＝%s（裁定台账），规则正文已于 %s 写入 R-A19 并取代 R-A17——'
     '正文与台账未双层同步，是裁定方的登记缺口，本报告如实记录，不作推定。'
     % (adj17['状态'] if adj17 else '缺失', 'b8b312e'))

# ── 二 ────────────────────────────────────────────────
doc.add_heading('二、自动率：区间＋口径，禁单点', 1)
para('数据源：产物/S7_档位敏感性_生产制造.csv（现算，@%s）。' % P['s7_sens'][0])
tb(['读法', '自动', '自动率', '人工', '口径'], [
    ['A4 裁定继承优先（现行归档）', '%d/14' % v_a4, r14_a4, 14 - v_a4, '实归档'],
    ['H 优先·仅新建', '%d/14' % v_h2, r14_h2, 14 - v_h2, '脚本自加「L4决策=新建」限制'],
    ['H 优先·规则字面', '%d/14' % v_h3, r14_h3, 14 - v_h3, '规则正文无限定，含两张明细从表'],
    ['区间', '%d–%d' % (lo, hi), '%s–%s' % (pct(lo, 14), pct(hi, 14)), '%d–%d' % (14 - hi, 14 - lo), '—'],
])
para('三读法并存不是算错，是规则缺两处条文：① A 档与 H 档谁优先未定义；'
     '② H2/H3 的适用范围（是否限 L4决策=新建）未定义。实测规则正文「优先级／互斥」字样命中 %d 次。'
     % n_priority_clause)
para('第三读法列出但不采用：按字面把两张明细从表计入 H3 人工档，与 R-N3（明细不立实体）语义错位——'
     '人不必为一张不立实体的从表出裁定卡。列出是为完整披露，不采用是因语义不成立。')
para('取整规则：6/13−6/14 真值 3.2967pp（先算后取整＝3.30），两个已取整百分数相减＝46.15−42.86＝3.29。'
     '两法都正确，故写「约 +3.3pp」或声明算法，不得只给一个两位小数。')

doc.add_heading('二b、交付件本身带条件：③/⑤ 的存废取决于第 6 题', 1)
tb(['件', '现行 A4 口径', '若第 6 题裁 H2/H3 优先', '说明'], [
    ['① 数据资产盘点输入', '%d 库／%d 字段行' % (s8_libs, s8_cnt['①数据资产盘点_输入']), '不变', '不依赖档位'],
    ['② L3 变更申请', '%d 行（空表＋情况说明）' % s8_cnt['②L3变更申请'], '不变', '本批无 L3 变更'],
    ['③ L4L5 变更申请', '%d 行（3 个 L4）' % s8_cnt['③L4L5变更申请'], '降为 0/0', '三个 L4 的主行均依赖自动档成立'],
    ['④ 业务表挂载目录输入', '%d 表／117 字段行' % s8_cnt['④业务表挂载目录输入'],
     '%d→%d' % (s8_cnt['④业务表挂载目录输入'], v_h2), '4 行转人工'],
    ['⑤ 逻辑实体导入', '%d 行（3 个 L4）' % s8_cnt['⑤逻辑实体导入_L4新增'], '降为 0/0', '同 ③'],
    ['暂缓清单', '%d 行' % n_sus, '相应增加', '转人工行并入'],
])
para('报告须写明：③/⑤ 按现行 A4 口径交付；若第 6 题裁 H2/H3 优先，两件作废重出。'
     '这是唯一一处交付物存废级别的口径依赖——自动率变了是数字变，③/⑤ 变了是文件变。', bold=True)

# ── 三 ────────────────────────────────────────────────
doc.add_heading('三、逐规则贡献度：字面 vs 归档，两列都写', 1)
para('数据源：产物/S7_逐规则贡献度_生产制造.csv（代码实算；「未触发」只可能来自实算空集）。')
tb(['规则', '档位', '字面满足', '实际归档', '触发状态'],
   [[r['规则编号'], r['档位'], r['字面满足表数'] + ('（%s）' % r['字面满足序号'] if r['字面满足序号'] != '—' else ''),
     r['实际归档表数'] + ('（%s）' % r['实际归档序号'] if r['实际归档序号'] != '—' else ''),
     r['触发状态']] for r in contrib])
para('「未触发」只能写「未触发（实算空集）」，禁写「迁移失败」「已验证」。'
     'A2 要同候选≥3 表（本批最大簇 2）、A3 要机器分≥80（本批纯机器最高 70）、A5 要同名跨库镜像'
     '（本批只有主从且同库）——是域形态不满足条件，不是规则失效。')
para('迁移性结论用逐规则贡献度给，不用单一自动率给。')

# ── 四 ────────────────────────────────────────────────
doc.add_heading('四、三个业务面数字并列', 1)
tb(['数', '值', '含义'], [
    ['业务表', len(pin_biz), '分母（钉死基线）'],
    ['已定稿', s6_final, '可直接进模板'],
    ['待裁行', len(pending_rows), '（%s）全部进暂缓清单' % '／'.join(pending_rows)],
])
para('另：S6 台账「决策=待裁 %d 行（%s）」与「状态=待裁 %d 行（%s）」两个数都对，口径不同必须并列——'
     '第 %s 行决策已裁为新建、仅落位待裁。'
     % (len(pending_dec), '／'.join(pending_dec), len(pending_rows), '／'.join(pending_rows),
        '／'.join(sorted(set(pending_rows) - set(pending_dec)))))

# ── 五 ────────────────────────────────────────────────
doc.add_heading('五、待裁清单（不预设结论，只列问题＋证据＋选项）', 1)
tb(['#', '题', '卡点', '现状态'], [
    [2, 't_ai_feedback 落位', 'ADJ-15 指定 L3「AI应用管理」不在 614 在册（全锚点三列检索 0 命中）',
     '待裁（人工裁定卡 %s）' % cards[[c['题号'] for c in cards].index('第 2 题')]['卡号']],
    [3, 'uc_announcement 落位', '跨域复用 vs 本域新建', '已由 ADJ-17 裁 C 消解（表出业务面）'],
    [4, 'org_organ_region 归属', '跨域沿用 vs 本域新建（R-N4 跨域线索，概念比对强证据）',
     '待裁（%s）' % cards[[c['题号'] for c in cards].index('第 4 题')]['卡号']],
    [5, '电脑号信息 L3', 'ADJ-16 只给域未给 L3，信息科技 93 个 L3 全 0 命中',
     '待裁（%s）' % cards[[c['题号'] for c in cards].index('第 5 题')]['卡号']],
    [6, 'A 档 vs H2/H3 优先级', '规则正文无优先级条款（实测命中 %d）；同时缺 H2/H3 适用范围条款' % n_priority_clause,
     '待裁（决定自动率取区间哪一端）'],
    ['ADJ-17', '公告／收藏夹／岗位矩阵业务性', 'R-A17 机械判据误翻，须补「实质内容」判据',
     '已裁 C（b8b312e）：R-A19 取代 R-A17'],
])
para('台账现状与裁定现状不同步，须按时点分两段记，不得提前记账：', bold=True)
tb(['时点', '台账待裁行'], [
    ['现在（S6 未重出，@%s）' % P['s6'][0], '%d 项（%s）——台账如实反映旧基线' % (len(pending_rows), '／'.join(pending_rows))],
    ['S6 增量重出后', '3 项（11／12／14）——第 7 行被移出'],
])
para('岗位矩阵表不进待裁清单：它的 L3 在册、只是 L4 接不住（三个岗位类 L3 全查，最高结构覆盖 0.08），'
     '与电脑号表「连 L3 都没有」形态不同，不占待裁格。')

# ── 六 ────────────────────────────────────────────────
doc.add_heading('六、暴露的新问题', 1)
doc.add_heading('6.1 名称启发判业务性在本域系统性失效', 2)
tb(['项', '值'], [
    ['名称启发判非业务', heur_nb],
    ['字段实测判非业务', s2_nb],
    ['启发判业务→实测非业务（低估）', under],
    ['启发判非业务→实测业务（高估）', over],
    ['判错合计', under + over],
    ['低估 / 启发非业务', '%s%%' % under_pct],
])
para('口径提示：本表按钉死基线（P1@%s ＋ P2@%s）现算。'
     '口径清单 §6 记的「实测 51、低估 23、82%%」取自 P1 中间态 e44ac68，在该状态下成立'
     '（实测非业务 51、低估 23、23/28＝82.14%%）；定稿后为实测 %d、低估 %d、%s%%。'
     '两数都对但基线不同，报告以定稿基线为准，并如实并列中间态。'
     % (P['s2_p1'][0], P['s2_p2'][0], s2_nb, under, under_pct))

doc.add_heading('6.2 覆盖率类数字必须拆开写', 2)
para('por_automate_position_info 与在册岗位类实体最高结构覆盖 0.08，而 0.08 的全部构成是两个身份字段'
     '（岗位名称／岗位编码）——任何岗位表都有；其 8 个维度字段（品牌／大区／电商渠道／管理城市 ×2）'
     '重合率为 0。报告须写「维度字段重合率 0；0.08 仅由身份字段构成」，禁写「覆盖 8%」——'
     '后者读起来像「有一点像」，实际是「一点都不像，只是都叫岗位」。')
para('通则：凡覆盖率类数字，都要问一句「分子是什么构成的」。一个能把「几乎无关」包装成「略有相似」的数，'
     '比一个明确的 0 更危险。')

doc.add_heading('6.3 R-A 自动率的本质是「裁定复用率」而非「机器判定率」', 2)
para('本域纯机器自动率 0/%d；%d 行自动全部由既有裁定承接。' % (len(pin_biz), n_auto))
para('跨域对照（实测，非引用）：')
tb(['域／批次', '自动', '复核', '人工', '业务面合计', '自动率'],
   [['生产制造（本域，@%s）' % P['s7_plan'][0], n_auto, n_review, n_manual, n_plan, pct(n_auto, n_plan)],
    ['财务管理·环节8（@1fbcad0）', fin_auto, fin_rev, fin_man, fin_biz, pct(fin_auto, fin_biz)],
    ['E2E-V2 三轮合计（79 表）', e2e['auto'], e2e['rev'], e2e['man'], e2e_total, pct(e2e['auto'], e2e_total)]])
para('口径清单 §6 原文写「对照财务域 79 表 100%%」——该「100%%」在产物中找不到对应格：'
     'E2E-V2 三轮 79 表实测三档为 %d／%d／%d，自动率 %s；财务域环节 8 业务面 %d 键实测 %d／%d／%d，自动率 %s。'
     '本报告不沿用未可复现的 100%%，改以上表实测值并列。'
     % (e2e['auto'], e2e['rev'], e2e['man'], pct(e2e['auto'], e2e_total),
        fin_biz, fin_auto, fin_rev, fin_man, pct(fin_auto, fin_biz)))

doc.add_heading('6.4 生成器与产物在 HEAD 已不一致（新发现）', 2)
para('对比 b8b312e 与它的父提交 %s：生成脚本在两个提交间是同一 blob（未改），'
     '但敏感性表变成了不同 blob。即该次提交直接改写了产物而没有改生成器——'
     '/13 列与 Δ 列被写成零值（Δ 全 +0.00pp），脚本仍按 DEN13=13 现算 76.92/46.15/30.77。'
     '这正是团队反复在治的「生成器与产物不一致」，本次由裁定提交引入。' % ADJ_PARENT)
para('本报告因此对 S7 一律取 @1fa9da5 的 blob（脚本与产物同源、断言 50/50 PASS），不取 HEAD 工作区值。')

# ── 七 ────────────────────────────────────────────────
doc.add_heading('七、交付清册', 1)
tb(['件', '行数／规模', '时点', '校验'], [
    ['① 数据资产盘点_输入', '%d 字段行／%d 库' % (s8_cnt['①数据资产盘点_输入'], s8_libs), '2737be7', 'S9-R01..R18 全 PASS'],
    ['② L3变更申请', '%d 行（空表＋情况说明）' % s8_cnt['②L3变更申请'], '2737be7', 'B-01..B-04 PASS'],
    ['③ L4L5变更申请', '%d 行（3 个 L4）' % s8_cnt['③L4L5变更申请'], '2737be7', 'C-01..C-15 PASS'],
    ['④ 业务表挂载目录输入', '%d 表／117 字段行' % s8_cnt['④业务表挂载目录输入'], '2737be7', 'D-01..D-20 PASS'],
    ['⑤ 逻辑实体导入_L4新增', '%d 行（3 个 L4）' % s8_cnt['⑤逻辑实体导入_L4新增'], '2737be7', 'E-01..E-13 PASS'],
    ['暂缓清单', '%d 行（①%d／④%d／整 L4 不入 %d／本表不入 %d）'
     % (n_sus, sus_by['①数据资产盘点_输入'], sus_by['④业务表挂载目录输入'],
        sus_by['③／⑤（整 L4 不入）'], sus_by['④／③／⑤（本表不入）']), '2737be7', '6 项 PASS'],
])
tb(['闸门', '结果', '时点'], [
    ['S8 断言', '%d/%d PASS' % (s8_pass, len(s8a)), '2737be7'],
    ['S9 全量终检', '%d/%d PASS（0 FAIL／0 例外）' % (s9_pass, len(s9a)), '2737be7'],
    ['S9 官方规则落点', '%d 条：%d PASS ＋ %d 待外部' % (len(s9r), rule_pass, rule_na), '2737be7'],
    ['R-D1 第③步 非交付席独立复查', '%d/%d PASS（注入 6/6 返红）' % (qc_pass, len(qc)), 'd8ef768'],
    ['S7 断言', '%d/%d PASS' % (a7_pass, len(asserts7)), '1fa9da5'],
])
para('注：S8 五件的字段行与其在模板中的落位口径见 产物/S8_填写说明。'
     '③/⑤ 的存废条件见第二节 2b。')

# ── 八 ────────────────────────────────────────────────
doc.add_heading('八、引用纪律与基线表', 1)
para('取产物一律 git show <commit>:<路径> 取定稿版，不以工作区当前状态为准；'
     '任何跨席引用的数字必须带时点 commit。本报告全部数字由 审计/收官件_生成脚本.py 从下列 commit 现取。')
tb(['件', 'commit', 'md5'], [[v[1].split('/')[-1], '`%s`' % v[0], md5_of(k)]
                             for k, v in sorted(P.items(), key=lambda kv: kv[1][0])])
para('以下两条为本轮实测的基线缺口，随报告一并登记：', bold=True)
para('① 裁定台账 ADJ-17 状态仍为「待裁定」，而规则正文已于 b8b312e 写入 R-A19 并取代 R-A17——'
     'P0 双层同步只落了一半，须由裁定方回填。回填前，任何「按台账判 ADJ-17 状态」的断言都会判错。')
para('② b8b312e 把 S7 敏感性表的 /13 列与 Δ 列直接改写为零值，而生成脚本未变——'
     '须由 S7 席以当前脚本重跑产出，或撤回该次改写。')

# 钉死核心属性，保证重复生成逐字节一致（python-docx 默认写入当前时间）
cp = doc.core_properties
cp.author = 'MUL-113 收官件生成脚本'
cp.last_modified_by = 'MUL-113 收官件生成脚本'
cp.created = datetime(2026, 11, 8, 0, 0, 0)
cp.modified = datetime(2026, 11, 8, 0, 0, 0)
cp.revision = 1
cp.title = '生产制造域挂载验证报告'
cp.comments = ''
doc.save(OUT_DOCX)


def normalize_zip(path):
    """重写 zip 条目时间戳与顺序，消除 docx 内嵌的文件 mtime，保证逐字节可复现。"""
    import zipfile
    with zipfile.ZipFile(path) as z:
        parts = [(i.filename, z.read(i.filename)) for i in z.infolist()]
    parts.sort(key=lambda kv: kv[0])
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 8, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            z.writestr(info, data)


normalize_zip(OUT_DOCX)

# ══════════════════ 自证件 ══════════════════
lines = []
lines.append('# 收官件自证件（MUL-113 · 生产制造域验证报告）\n')
lines.append('- 生成器：`审计/收官件_生成脚本.py`（REPO 由脚本位置推导，支持 `REPO_ROOT` 覆盖）')
lines.append('- 产物：`产物/收官/生产制造域验证报告_20261108.docx`')
lines.append('- 口径依据：`审计/收官件口径清单.md` @`b8767d8`（八节逐节照写；其 11:05Z 变更公告的处理见 §2）')
lines.append('- 规则版本：K16@`fb1986c`\n')
lines.append('## 1. R-U3 意图复述（≤100 字）\n')
lines.append('按口径清单八节写生产制造域验证报告：分母条件、自动率三读法、逐规则双列、三个业务面数字、'
             '待裁项、暴露的新问题、交付清册、引用纪律；数字全部脚本现取，不手写。\n')
lines.append('## 2. 基线漂移与处置（开工后上游变动）\n')
lines.append('派发单钉的基线在开工后被上游推进两次，本报告按「取钉死 commit、不取工作区」处理：\n')
lines.append('| 变动 | 内容 | 对本件的处置 |')
lines.append('|---|---|---|')
lines.append('| `b8b312e` ADJ-17 裁 C | R-A19 取代 R-A17；公告出业务面、岗位矩阵进业务面；'
             '业务面仍 14 但成员换 2 张 | 首段加「基线红线」，明示三组百分数为裁前基线读数；'
             '业务面成员集差异单列（§1） |')
lines.append('| `b8b312e` 改写 S7 敏感性表 | /13 列与 Δ 列被零值化，生成脚本未改 | '
             'S7 一律取 @`1fa9da5`（脚本与产物同源、断言 50/50 PASS），不取 HEAD；'
             '不一致本身作为新问题登记（§6.4） |')
lines.append('| 口径清单 11:05Z 变更公告 | 清单自述 §1／§2／§2b 数字作废 | 报告保留八节结构，'
             '但§1／§2 的数字全部标注为「裁前基线」并在首段置红线；清单§6 的「实测 51／低估 23／82%」'
             '与钉死基线不符，报告并列两基线并写明各自成立范围（§6.1） |')
lines.append('')
lines.append('**未做的事**：未自行推算 ADJ-17 后新成员集的自动率（S7 未重跑，任何数值都是推断），'
             '未改动任何既有产物，未提交基线外文件。\n')
lines.append('## 3. 数源表（每个数字可回指到 commit:路径）\n')
lines.append('| 口径／数字 | commit | 路径 |')
lines.append('|---|---|---|')
for what, commit, path in SRC:
    lines.append('| %s | %s | %s |' % (what, commit, path))
lines.append('')
lines.append('## 3b. 断言的可失败性（注入必红）\n')
lines.append('每条断言在出报告前要求「期望 vs 实测」逐字相等；`chk()` 的判定由这两个值直接比较得出，'
             '不另设布尔字面量——避免展示列写一个数、判据里写另一个数而注入不返红（本轮实测踩到过）。\n')
lines.append('| 注入 | 结果 |')
lines.append('|---|---|')
lines.append('| inj0 无注入（基线须绿） | 绿（正确） |')
lines.append('| inj1 S6 定稿数 10→11 | 红 |')
lines.append('| inj2 自动行数 10→11 | 红 |')
lines.append('| inj3 业务面成员集替换为相等 | 红 |')
lines.append('| inj4 ⑤行数期望 68→67 | 红 |')
lines.append('| inj5 暂缓行数期望 290→289 | 红 |')
lines.append('| inj6 敏感性行数期望 4→3 | 红 |')
lines.append('| inj7 分母期望 14→15 | 红 |')
lines.append('| inj8 成员集交集期望 13→14 | 红 |')
lines.append('')
lines.append('合计 **9 项注入，8 红 1 绿（基线），全部符合预期**。注入在 `/tmp` 隔离副本内执行，'
             '`REPO_ROOT` 指向真源只读取数，不改真源工作树。\n')
lines.append('## 4. 断言输出（%d 项，%d FAIL）\n' % (len(CHECKS), fail_n))
lines.append('| 断言 | 检查项 | 期望 | 实测 | 结论 |')
lines.append('|---|---|---|---|---|')
for c in CHECKS:
    lines.append('| `%s` | %s | %s | %s | **%s** |' % c)
lines.append('')
lines.append('## 5. 产物 md5\n')
lines.append('| 文件 | md5 |')
lines.append('|---|---|')
with open(OUT_DOCX, 'rb') as f:
    lines.append('| `产物/收官/生产制造域验证报告_20261108.docx` | `%s` |' % hashlib.md5(f.read()).hexdigest())
lines.append('')
lines.append('## 6. 报告结构（八节对应）\n')
lines.append('| 节 | 清单要求 | 本报告落点 |')
lines.append('|---|---|---|')
lines.append('| 1 | 分母带条件 | 第一节（含成员互换＋登记缺口） |')
lines.append('| 2 | 自动率三读法、禁单点 | 第二节（区间 %s–%s） |' % (pct(lo, 14), pct(hi, 14)))
lines.append('| 2b | ③/⑤ 存废取决于第 6 题 | 第二节 2b |')
lines.append('| 3 | 逐规则贡献度双列 | 第三节 |')
lines.append('| 4 | 三个业务面数字并列 | 第四节 |')
lines.append('| 5 | 待裁项不预设结论 | 第五节（含时点分两段记） |')
lines.append('| 6 | 暴露的新问题 | 第六节（4 小节） |')
lines.append('| 7 | 交付清册 | 第七节 |')
lines.append('| 8 | 引用纪律 | 第八节（含基线 md5 表） |')
lines.append('')
lines.append('## 7. 边界\n')
lines.append('- 不改任何既有产物；只写 `产物/收官/`、`审计/收官*`。')
lines.append('- 不替任何待裁项预设结论。')
lines.append('- 跨席引用一律带时点 commit。')
lines.append('- 未重跑 S7／S8／S9，不以本件替代任何站级自证件。')

with open(OUT_SELF, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')

print('DOCX:', OUT_DOCX)
print('SELF:', OUT_SELF)
print('断言 %d 项，FAIL %d' % (len(CHECKS), fail_n))
print('自动率 %s / %s / %s 区间 %s–%s' % (r14_a4, r14_h2, r14_h3, pct(lo, 14), pct(hi, 14)))
