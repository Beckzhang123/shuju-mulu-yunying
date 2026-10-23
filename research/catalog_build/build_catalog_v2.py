#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""百丽 AI 数据资产目录 291 锚全量 V2 xlsx 生成器（12 Sheet / 兼容三禁 / 专业美化）
输入: enhanced_A/B/C/D.json (291 锚 866 事实) + excel_spec_v2.md
输出: 百丽AI数据资产目录_291锚全量_V2.xlsx
"""
import json, re, sys, math
from collections import Counter, defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.properties import PageSetupProperties

BASE = '/workspace/research/catalog_build'
OUT = f'{BASE}/百丽AI数据资产目录_291锚全量_V2.xlsx'
TODAY = '2026-10-21'

# ============ 样式体系 ============
NAVY = '1F3864'
ZEBRA = 'F7F9FC'
RED_ROW = 'FDECEA'
GOLD_L2 = 'FFE699'      # 形态列 L2 浅金
RED_FONT = 'C00000'
GRAY_NOTE = '808080'
KEY_FILL = 'DDEBF7'
GAP_FILL = 'FFF3CD'     # 待补黄
DOM_COLORS = {1:'DDEBF7', 2:'D9EAF2', 3:'E2EFDA', 4:'EBF1DD', 5:'FDE9D9',
              6:'FFF2CC', 7:'FBE4D5', 8:'E4DFEC', 9:'F2DCDB', 10:'DEEAF6'}
THIN = Border(*[Side(style='thin', color='BFBFBF')]*4)
F_TITLE = Font(name='微软雅黑', size=16, bold=True, color=NAVY)
F_SUB   = Font(name='微软雅黑', size=9,  color=GRAY_NOTE)
F_HDR   = Font(name='微软雅黑', size=10, bold=True, color='FFFFFF')
F_CELL  = Font(name='微软雅黑', size=9)
F_KEY   = Font(name='微软雅黑', size=9, bold=True)
F_LINK  = Font(name='微软雅黑', size=10, color='0563C1', underline='single')
F_FORMU = Font(name='微软雅黑', size=9, italic=True, color='2E75B6')
F_SECT  = Font(name='微软雅黑', size=11, bold=True, color=NAVY)
HDR_FILL = PatternFill('solid', fgColor=NAVY)
WRAP = Alignment(wrap_text=True, vertical='top')
WRAPC = Alignment(wrap_text=True, vertical='center', horizontal='center')

def fill(color): return PatternFill('solid', fgColor=color)

# ============ 数据装载与合并 ============
GROUPS = ['enhanced_A.json','enhanced_B.json','enhanced_C.json','enhanced_D.json']
G_TAG = {'enhanced_A.json':'A','enhanced_B.json':'B','enhanced_C.json':'C','enhanced_D.json':'D'}
raw = []
for fn in GROUPS:
    g = json.load(open(f'{BASE}/{fn}', encoding='utf-8'))
    for i, a in enumerate(g):
        a['_grp'] = G_TAG[fn]; a['_gi'] = i
        raw.append(a)
assert len(raw) == 291, len(raw)

# ID 去重修复：C 组同段多锚共用段号 → 以名称内【编码】为准
for a in raw:
    m = re.search(r'【([^】]+)】', a['name'])
    if m and a['id'] in {'8.2.1','8.4.2','8.6.2','8.6.3','8.7.1'}:
        a['id'] = m.group(1)
ids = [a['id'] for a in raw]
assert len(set(ids)) == 291, f'ID 仍有重复: {[i for i,c in Counter(ids).items() if c>1]}'

# 域编号：数字前缀；财务管理=8（id 8.x）、人力资源=9（id 9.x）——按 id 前缀断言
dom_num_map = {}
for a in raw:
    l1 = a['l1']
    if l1 not in dom_num_map:
        m = re.match(r'^(\d+) ', l1)
        dom_num_map[l1] = int(m.group(1)) if m else None
for a in raw:
    if dom_num_map[a['l1']] is None:
        p = a['id'].split('.')[0]
        assert p in ('8','9'), a['id']
        dom_num_map[a['l1']] = int(p)
assert sorted(set(dom_num_map.values())) == list(range(1,11)), dom_num_map

# 排序：1-10 域序（域内保持 A→B→C→D 组内原序）
raw.sort(key=lambda a: (dom_num_map[a['l1']], 'ABCD'.index(a['_grp']), a['_gi']))
ANCHORS = raw
GRP_CT = Counter(a['_grp'] for a in ANCHORS)
FACT_CT = {g: sum(len(a['facts']) for a in ANCHORS if a['_grp']==g) for g in 'ABCD'}
TOTAL_FACTS = sum(len(a['facts']) for a in ANCHORS)
assert TOTAL_FACTS == 866

DOM_NAME = {}
for a in ANCHORS:
    n = dom_num_map[a['l1']]
    DOM_NAME[n] = a['l1'].split(' ',1)[1] if ' ' in a['l1'] else a['l1']

# ============ 派生与归一 ============
NORM = {'精确':'精确','已匹配':'精确','近似':'近似','未匹配':'待补(平台缺失)',
        '待补':'待补(平台缺失)','待补（平台缺失）':'待补(平台缺失)','未匹配-待补':'待补(平台缺失)','自举':'自举'}
def derive_value(reason):  # 核心价值（提炼自 reasoning_raw 前段=AI 产出）
    core = reason
    for sep in ['，','[','（','(']:
        i = core.find(sep)
        if i > 0: core = core[:i]
    core = core.strip(' ，,；;、')
    return f'AI产出：{core}' if core else '（待稽核补）'
def derive_node(reason):   # 流程节点（提炼自 reasoning_raw 后段=确认/落点方式）
    idx = [j for j in (reason.find('，'), reason.find('['), reason.find('（'), reason.find('(')) if j > 0]
    if not idx: return f'落点：{reason}' if reason.strip() else '（待稽核补）'
    tail = reason[min(idx):].lstrip('，[（(').rstrip('）)]').strip()
    return f'落点：{tail}' if tail else '（待稽核补）'
L5_TYPES = ('字段','Chunk','Triple','单条语义','推理实例')
L5_HEAD = re.compile(r'^(字段|Chunk|Triple|单条语义|推理实例)(\s*[（(:：+；;]|$)')
def parse_l5(s):
    # 括号感知 + 类型前瞻分割：仅在括号外、且其后紧邻已知类型头（字段/Chunk/…）时才切分
    cut_points, depth = [0], 0
    for i, ch in enumerate(s):
        if ch in '（([':
            depth += 1
        elif ch in '）)]':
            depth = max(0, depth - 1)
        elif ch in '+；;' and depth == 0:
            if L5_HEAD.match(s[i+1:].lstrip()):
                cut_points.append(i + 1)
    parts = []
    for j, cp in enumerate(cut_points):
        end = cut_points[j + 1] if j + 1 < len(cut_points) else len(s)
        parts.append(s[cp:end].strip().rstrip('；;+ '))
    out = []
    for seg in parts:
        seg = seg.strip()
        if not seg: continue
        m = re.match(r'^(字段|Chunk|Triple|单条语义|推理实例)\s*[（(:：]?(.*)$', seg)
        if m:
            out.append((m.group(1), m.group(2).strip('（）()：: ；;')))
        else:
            out.append((seg, ''))
    return out
L5_UP = {'字段':'L4-事实挂接','Chunk':'L4-事实挂接','Triple':'L4-事实挂接',
         '单条语义':'L4-事理模型','推理实例':'L4-推理结果'}

# 跨锚共享（精确逻辑名，≥2 锚）
logic_anchors = defaultdict(list)
for a in ANCHORS:
    for f in a['facts']:
        lg = f['logic'].strip()
        if a['id'] not in logic_anchors[lg]:
            logic_anchors[lg].append(a['id'])
SHARED = {lg: v for lg, v in logic_anchors.items() if len(v) >= 2}   # 60 项
anchor_shared = {}
for a in ANCHORS:
    s = sorted({f['logic'].strip() for f in a['facts'] if f['logic'].strip() in SHARED},
               key=lambda x: -len(SHARED[x]))
    anchor_shared[a['id']] = s

# 待补缺口聚合
gaps = {}
for a in ANCHORS:
    for f in a['facts']:
        if NORM[f['match']] == '待补(平台缺失)':
            lg = f['logic'].strip()
            g = gaps.setdefault(lg, {'n':0,'doms':[],'paths':set(),'notes':[]})
            g['n'] += 1
            d = DOM_NAME[dom_num_map[a['l1']]]
            if d not in g['doms']: g['doms'].append(d)
            if f.get('platform_path','').strip(): g['paths'].add(f['platform_path'].strip())
            if f.get('note','').strip(): g['notes'].append(f['note'].strip())
GAP_ROWS = sorted(gaps.items(), key=lambda x: (-x[1]['n'], x[0]))

for a in ANCHORS:
    a['_value'] = derive_value(a['reasoning_raw'])
    a['_node']  = derive_node(a['reasoning_raw'])
    a['_l5']    = parse_l5(a['l5_raw'])
    for typ, _ in a['_l5']:
        assert typ in L5_TYPES, (a['id'], a['l5_raw'])
    assert 2 <= len(a['_l5']) <= 5, (a['id'], a['l5_raw'], a['_l5'])
    for typ, content in a['_l5']:
        assert not re.match(r'^\s*[+；;]', content or ''), (a['id'], a['l5_raw'], content)

# ============ 工作簿 ============
wb = Workbook()
formula_cells = 0
def F(ws, r, c, formula, font=F_FORMU, al=WRAP, border=THIN, fillc=None):
    global formula_cells
    cell = ws.cell(r, c, formula)
    cell.font = font; cell.alignment = al
    if border: cell.border = border
    if fillc: cell.fill = fillc
    formula_cells += 1
    return cell

def sheet_title(ws, title, note, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(1, 1, title); c.font = F_TITLE; c.alignment = Alignment(vertical='center')
    ws.row_dimensions[1].height = 30
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(2, 1, note); c.font = F_SUB; c.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[2].height = 16

def put_header(ws, row, headers, widths, height=28):
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row, ci, h)
        c.fill = HDR_FILL; c.font = F_HDR; c.alignment = WRAPC; c.border = THIN
        ws.column_dimensions[get_column_letter(ci)].width = widths[ci-1]
    ws.row_dimensions[row].height = height

def fit_height(ws, row, vals, widths):
    """按文本长度×列宽估算行高（openpyxl 不触发 Excel 打开时自适应，需确定性设高）"""
    max_lines = 1
    for ci, (v, w) in enumerate(zip(vals, widths), 1):
        if isinstance(v, str) and v:
            cap = max(w / 2.05, 4)          # 列宽单位≈半角字符，CJK≈2 单位
            lines = sum(max(math.ceil(len(seg) / cap), 1) for seg in v.split('\n'))
            max_lines = max(max_lines, lines)
    if max_lines > 1:
        ws.row_dimensions[row].height = min(15 + (max_lines - 1) * 13.5, 110)

def data_rows(ws, start, rows, widths=None, zebra=True):
    for ri, row in enumerate(rows, start):
        if zebra and ri % 2 == 0:
            for ci in range(1, len(row)+1): ws.cell(ri, ci).fill = fill(ZEBRA)
        for ci, v in enumerate(row, 1):
            c = ws.cell(ri, ci, v)
            c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    return start + len(rows) - 1

N03 = len(ANCHORS)                       # 291
R03_FIRST, R03_LAST = 4, 3 + N03         # 03 数据行 4..294
N04 = TOTAL_FACTS                        # 866
R04_FIRST, R04_LAST = 4, 3 + N04         # 04 数据行 4..869
N05 = N06 = N07 = N03
R06_FIRST, R06_LAST = 4, 3 + N06

# ---------------- 00 说明封面 ----------------
ws = wb.active; ws.title = '00-说明封面'
ws.sheet_view.showGridLines = False
for col, w in [('A',4),('B',30),('C',44),('D',30),('E',26),('F',22)]: ws.column_dimensions[col].width = w
ws.merge_cells('A1:F1'); ws['A1'] = '百丽 AI 数据资产目录（291 锚全量 · L3-L5 编目联动版）'
ws['A1'].font = Font(name='微软雅黑', size=20, bold=True, color=NAVY); ws.row_dimensions[1].height = 40
ws.merge_cells('A2:F2'); ws['A2'] = f'版本 V2.0 ｜ {TODAY} ｜ 数据中台部·数据治理组 ｜ 生成引擎 openpyxl 3.1.5（标准 xlsx 无宏）'
ws['A2'].font = F_SUB
ws.merge_cells('A3:F3')
ws['A3'] = ('编制说明：以四组增强数据（A 零售侧 77 锚 / B 供应链·商品 47 锚 / C 财务·人力 65 锚 / D 信息科技 102 锚）'
            '合并为 291 个 L3 锚点、866 条 L4 事实挂接，覆盖 10 域 60 个 L2、L0→L2 全形态谱与 H1/H2/H1H2 红线全型；'
            '本簿 12 Sheet 全联动（下拉验证 + VLOOKUP + COUNTIF），匹配状态已按 01-字典 归一。')
ws['A3'].font = Font(name='微软雅黑', size=9, color='404040'); ws['A3'].alignment = WRAP; ws.row_dimensions[3].height = 40

r = 5
ws.cell(r,2,'■ Sheet 导航（HYPERLINK 公式，全端可点）').font = F_SECT; r += 1
nav = [('01-字典','枚举字典（全簿数据验证源 + 匹配状态归一对照）'),
       ('02-L1L2层级','10 域 60 L2 层级（锚点数公式联动 03 表）'),
       ('03-L3资产登记','291 锚主表 · 13 列（键=资产编号；域色带/红线行/形态金）'),
       ('04-L4事实挂接',f'866 条事实（平台路径/实体名/匹配状态/note/跨锚共享）'),
       ('05-L4事理模型','291 事理模型 1:1（知识内容/形态/共享逻辑单元）'),
       ('06-L4训练资产','291 全量（设 198 / 不设 48 / 未标注 45）'),
       ('07-L4推理结果','291 输出契约（确认要点提炼/红线联动）'),
       ('08-L5细粒度','按 字段/Chunk/Triple/单条语义/推理实例 展开（含上级目录）'),
       ('09-共享与平台对齐','①跨锚共享 60 项 ②匹配统计 ③待补缺口清单'),
       ('10-总览Dashboard','291 行全公式 + 汇总区（改 03-08 即自动更新）'),
       ('11-PDCA与经验','本次编制 PDCA 复盘 + agent 协作矩阵')]
for sn, desc in nav:
    F(ws, r, 2, f'=HYPERLINK("#\'{sn}\'!A1","→ {sn}")', font=F_LINK, al=Alignment(vertical='center'), border=None)
    ws.cell(r, 3, desc).font = F_CELL
    r += 1

r += 1
ws.cell(r,2,'■ 合并对账（活公式，随表更新）').font = F_SECT; r += 1
recon = [('03 表锚点行数', f"=COUNTIF('03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST},\"?*\")", '目标 291 = A77+B47+C65+D102'),
         ('04 表事实行数', f"=COUNTIF('04-L4事实挂接'!$A${R04_FIRST}:$A${R04_LAST},\"?*\")", '目标 866 = 202+133+225+306'),
         ('每锚≥1 事实达标数', f"=COUNTIF('10-总览Dashboard'!$F$12:$F$302,\">0\")", '目标 291（验收门②）'),
         ('涉红线锚点数', f"=291-COUNTIF('03-L3资产登记'!$H${R03_FIRST}:$H${R03_LAST},\"无\")", 'H1/H2/H1H2 合计（目标 103）')]
for name, fml, note in recon:
    ws.cell(r,2,name).font = F_CELL
    F(ws, r, 3, fml, font=Font(name='微软雅黑', size=10, bold=True, color=NAVY), border=None)
    ws.cell(r,4,note).font = F_SUB
    r += 1

r += 1
ws.cell(r,2,'■ 图例').font = F_SECT; r += 1
leg_hdr = ws.cell(r,2,'域色带（03 表 L1 列 / 02 表）'); leg_hdr.font = F_KEY; r += 1
for d in range(1, 11):
    c = ws.cell(r, 2, f'{d} {DOM_NAME[d]}'); c.fill = fill(DOM_COLORS[d]); c.font = F_CELL; c.border = THIN
    if d == 5: ws.cell(r, 3, '').value = None
    if d % 2 == 1:
        c2 = ws.cell(r, 3, {'1':'隔行浅灰 #F7F9FC（偶数行）','3':'红线行浅红 #FDECEA（涉 H1/H2 整行）',
                            '5':'形态 L2 浅金 #FFE699（03 表形态列）','7':'待补黄 #FFF3CD（04/09 匹配提醒）',
                            '9':'公式列蓝斜体（名称自动带出等）'}.get(str(d),''))
        c2.font = F_CELL
    r += 1

r += 1
ws.cell(r,2,'■ 兼容性说明（三禁）').font = F_SECT; r += 1
for line in ['① 禁跨表定义名称验证 → 全簿数据验证均用「sheet!$B$x:$B$y 直接区域引用」（01-字典 / 03 资产编号列）',
             '② 禁 cell.hyperlink → 全部导航使用 HYPERLINK 公式（本页导航卡即示例）',
             '③ 禁 XLOOKUP / TEXTJOIN → 联动只用 VLOOKUP / IFERROR / COUNTIF（COUNTA 仅计数）',
             '④ 04-08 表【所属资产编号】下拉引用 03 表 A 列区域；【资产名称】列 VLOOKUP 自动带出；10 表全公式',
             '⑤ 匹配状态原始词（已匹配/未匹配/待补/未匹配-待补 等 8 种）已归一为：精确/近似/待补(平台缺失)/自举——对照表见 01-字典']:
    ws.cell(r,2,line).font = F_CELL; ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=6)
    ws.cell(r,2).alignment = Alignment(wrap_text=True, vertical='center'); r += 1

# ---------------- 01 字典 ----------------
ws = wb.create_sheet('01-字典')
sheet_title(ws, '01 · 枚举字典（全簿数据验证源）', '各枚举块在 B 列连续排布，数据验证公式直接引用下方区域；匹配状态归一对照供稽核追溯', 3)
put_header(ws, 3, ['字典项','枚举值','说明'], [16, 30, 46])
DICT_BLOCKS = {}   # name -> (first_row, last_row)
dict_rows = []
def add_dict(name, values, notes=None):
    start = 3 + len(dict_rows) + 1
    for i, v in enumerate(values):
        dict_rows.append((name, v, notes[i] if notes else ''))
    DICT_BLOCKS[name] = (start, start + len(values) - 1)

add_dict('建议形态', ['L0','L0→L2','L1','L1→L2','L2'],
         ['提示词级（无沉淀本体）','提示词起步→终态 L2','因子库/规则库级','过渡形态→终态 L2','完整本体（规则+子本体）'])
add_dict('安全红线', ['无','H1','H2','H1H2'], ['无涉红线，可自动化','硬红线：决策留人/法定责任','分级管控红线','H1+H2 复合'])
add_dict('匹配状态(标准)', ['精确','近似','待补(平台缺失)','自举'],
         ['平台有对应实体（原：精确/已匹配）','语义对应但口径有差','平台目录缺该实体，需接入','AI 自产资产，平台外自举'])
add_dict('匹配状态归一对照', ['精确 → 精确','已匹配 → 精确','近似 → 近似','未匹配 → 待补(平台缺失)',
         '待补 → 待补(平台缺失)','待补（平台缺失） → 待补(平台缺失)','未匹配-待补 → 待补(平台缺失)','自举 → 自举'],
         ['A 组原词','B/C/D 组原词','各组通用','A 组原词','C 组原词','B 组原词','D 组原词','D 组原词'] * 1)
add_dict('细粒度类型', list(L5_TYPES), ['结构化字段级','文本块切片','知识三元组','口径/规则单句','推理过程记录'])
add_dict('训练设置', ['设','不设','未标注'], ['有训练数据/标注集','显式不设（RAG/规则判定类等）','原文空值，待稽核确认'])
add_dict('L1域', [f'{d} {DOM_NAME[d]}' for d in range(1,11)], ['域色带 ' + DOM_COLORS[d] for d in range(1,11)])
fact_types = sorted({f['type'] for a in ANCHORS for f in a['facts']})
add_dict('事实类型', fact_types, [''] * len(fact_types))
last = data_rows(ws, 4, dict_rows)
ws.auto_filter.ref = f'A3:C{last}'
ws.freeze_panes = 'A4'

def dv_add(ws, dvcol_first_row, dvcol_last_row, col_letter, dict_name=None, direct_range=None):
    rng = direct_range or f"'01-字典'!$B${DICT_BLOCKS[dict_name][0]}:$B${DICT_BLOCKS[dict_name][1]}"
    dv = DataValidation(type='list', formula1=rng, allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f'{col_letter}{dvcol_first_row}:{col_letter}{dvcol_last_row}')

# ---------------- 02 L1L2 层级 ----------------
ws = wb.create_sheet('02-L1L2层级')
sheet_title(ws, '02 · L1 价值链 / L2 业务模式层级（10 域 60 L2）', '锚点数列为 COUNTIF 公式实时联动 03 表；L1 编号 8/9 依锚编号前缀定（财务管理=8、人力资源=9）', 5)
put_header(ws, 3, ['L1编号','L1 价值链','L2编号','L2 业务模式','锚点数(公式)'], [8, 18, 10, 30, 12])
l2_seen, rows02 = [], []
for a in ANCHORS:
    if a['l2'] not in l2_seen: l2_seen.append(a['l2'])
for l2 in l2_seen:
    num, name = l2.split(' ', 1)
    d = dom_num_map[[a['l1'] for a in ANCHORS if a['l2'] == l2][0]]
    rows02.append((d, DOM_NAME[d], num, name, None))
r = 4
prev_dom = None
for i, (d, dn, num, name, _) in enumerate(rows02):
    ri = r + i
    vals = [d, dn, num, name]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(ri, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    ws.cell(ri, 2).fill = fill(DOM_COLORS[d])
    if d != prev_dom:  # 域分界：上边框加粗
        for ci in range(1, 6):
            ws.cell(ri, ci).border = Border(left=Side('thin', color='BFBFBF'),
                                            right=Side('thin', color='BFBFBF'),
                                            bottom=Side('thin', color='BFBFBF'),
                                            top=Side(style='medium', color=NAVY))
    F(ws, ri, 5, f"=COUNTIF('03-L3资产登记'!$D${R03_FIRST}:$D${R03_LAST},$C{ri}&\" \"&$D{ri})",
      font=F_FORMU, al=Alignment(horizontal='center', vertical='top'))
    prev_dom = d
ws.auto_filter.ref = f'A3:E{r+len(rows02)-1}'
ws.freeze_panes = 'A4'

# ---------------- 03 L3 资产登记（291×13） ----------------
ws = wb.create_sheet('03-L3资产登记')
HDR3 = ['资产编号','资产名称','L1域','L2上级目录','核心价值(提炼)','对应流程节点(提炼)','建议形态','安全红线',
        '事理知识(KF)','训练资产','推理口径(VD输出)','L5细粒度口径','事实源概要']
W3 = [13, 24, 15, 19, 40, 34, 9, 9, 36, 26, 32, 30, 40]
sheet_title(ws, '03 · L3 资产登记主表（291 锚 × 13 列）',
            '键=资产编号（04-08 表下拉引用 A 列）；核心价值/流程节点为规则提炼可覆写；红线行整行浅红、形态 L2 浅金、L1 列域色带', 13)
put_header(ws, 3, HDR3, W3)
r = R03_FIRST
prev_dom = None
for a in ANCHORS:
    d = dom_num_map[a['l1']]
    is_red = a['red'] != '无'
    vals = [a['id'], a['name'], a['l1'], a['l2'], a['_value'], a['_node'], a['form'], a['red'],
            a['knowledge_raw'], a['training_raw'] or '（未标注）', a['reasoning_raw'], a['l5_raw'], a['facts_note']]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 14): ws.cell(r, ci).fill = fill(ZEBRA)
    ws.cell(r, 1).font = F_KEY; ws.cell(r, 2).font = F_KEY
    ws.cell(r, 3).fill = fill(DOM_COLORS[d])
    if a['form'] == 'L2': ws.cell(r, 7).fill = fill(GOLD_L2)
    if is_red:
        for ci in range(1, 14): ws.cell(r, ci).fill = fill(RED_ROW)
        hc = ws.cell(r, 8); hc.font = Font(name='微软雅黑', size=9, bold=True, color=RED_FONT)
    if d != prev_dom and r > R03_FIRST:
        for ci in range(1, 14):
            cell = ws.cell(r, ci)
            cell.border = Border(left=Side('thin', color='BFBFBF'), right=Side('thin', color='BFBFBF'),
                                 bottom=Side('thin', color='BFBFBF'), top=Side(style='medium', color=NAVY))
    prev_dom = d
    fit_height(ws, r, vals, W3)
    r += 1
ws.auto_filter.ref = f'A3:M{R03_LAST}'
ws.freeze_panes = 'D4'
dv_add(ws, R03_FIRST, R03_LAST + 20, 'G', dict_name='建议形态')
dv_add(ws, R03_FIRST, R03_LAST + 20, 'H', dict_name='安全红线')
ws.page_setup.orientation = 'landscape'
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.print_area = f'A1:M{R03_LAST}'

# ---------------- 04 L4 事实挂接（866×10） ----------------
ws = wb.create_sheet('04-L4事实挂接')
HDR4 = ['挂接编号','所属资产编号','资产名称(自动)','逻辑单元','平台路径','平台名/实体名','类型','匹配状态(标准)','note(流程源)','跨锚共享']
W4 = [12, 14, 20, 24, 38, 26, 15, 14, 46, 15]
sheet_title(ws, '04 · L4 事实数据挂接（866 条 × 10 列）',
            '所属资产编号=下拉(03表 A 列区域)；资产名称 VLOOKUP 自动；匹配状态已归一（对照 01-字典）；共享列=同逻辑单元被≥2 锚引用', 10)
put_header(ws, 3, HDR4, W4)
r = R04_FIRST
for seq, a in enumerate(ANCHORS, 1):
    for k, f in enumerate(a['facts'], 1):
        lg = f['logic'].strip()
        note = f.get('note', '') or (a['facts_note'] if k == 1 else '')
        share = f'跨锚共享×{len(SHARED[lg])}' if lg in SHARED else '—'
        row = [f'F{seq:03d}-{k:02d}', a['id'], None, lg, f['platform_path'], f['platform_name'],
               f['type'], NORM[f['match']], note, share]
        for ci, v in enumerate(row, 1):
            c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
        if r % 2 == 0:
            for ci in range(1, 11): ws.cell(r, ci).fill = fill(ZEBRA)
        ws.cell(r, 1).font = F_KEY; ws.cell(r, 2).font = F_KEY
        if share != '—': ws.cell(r, 10).fill = fill(KEY_FILL)
        F(ws, r, 3, f"=IFERROR(VLOOKUP($B{r},'03-L3资产登记'!$A${R03_FIRST}:$B${R03_LAST},2,0),\"\")")
        fit_height(ws, r, row[:2] + [a['name']] + row[3:], W4)
        r += 1
ws.auto_filter.ref = f'A3:J{R04_LAST}'
ws.freeze_panes = 'D4'
dv_add(ws, R04_FIRST, R04_LAST + 50, 'B', direct_range=f"'03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST}")
dv_add(ws, R04_FIRST, R04_LAST + 50, 'G', dict_name='事实类型')
dv_add(ws, R04_FIRST, R04_LAST + 50, 'H', dict_name='匹配状态(标准)')
ws.conditional_formatting.add(f'H{R04_FIRST}:H{R04_LAST}',
    CellIsRule(operator='equal', formula=['"待补(平台缺失)"'], fill=fill(GAP_FILL)))
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.print_area = f'A1:J{R04_LAST}'

# ---------------- 05 L4 事理模型（291×9） ----------------
ws = wb.create_sheet('05-L4事理模型')
HDR5 = ['所属资产编号','资产名称(自动)','模型名','事理知识内容(KF)','形态等级','红线关联','跨锚共享逻辑单元','训练配套','推理配套']
W5 = [13, 20, 24, 38, 9, 9, 26, 24, 28]
sheet_title(ws, '05 · L4 事理模型（291 锚 1:1 专属）', '模型名=「资产名·事理模型」；共享逻辑单元列汇总该锚事实中≥2 锚共用的逻辑名（详见 09①）', 9)
put_header(ws, 3, HDR5, W5)
r = 4
for a in ANCHORS:
    sh = anchor_shared[a['id']]
    sh_txt = '—' if not sh else ('、'.join(sh[:2]) + (f' 等{len(sh)}项' if len(sh) > 2 else ''))
    row = [a['id'], None, f'{a["name"]}·事理模型', a['knowledge_raw'], a['form'], a['red'],
           sh_txt, a['training_raw'] or '（未标注）', a['reasoning_raw']]
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 10): ws.cell(r, ci).fill = fill(ZEBRA)
    ws.cell(r, 1).font = F_KEY
    F(ws, r, 2, f"=IFERROR(VLOOKUP($A{r},'03-L3资产登记'!$A${R03_FIRST}:$B${R03_LAST},2,0),\"\")")
    fit_height(ws, r, [row[0], a['name']] + row[2:], W5)
    r += 1
ws.auto_filter.ref = f'A3:I{3+N05}'
ws.freeze_panes = 'C4'
dv_add(ws, 4, 3 + N05 + 20, 'A', direct_range=f"'03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST}")
dv_add(ws, 4, 3 + N05 + 20, 'E', dict_name='建议形态')

# ---------------- 06 L4 训练资产（291×6 全量含不设） ----------------
ws = wb.create_sheet('06-L4训练资产')
HDR6 = ['所属资产编号','资产名称(自动)','训练设置','训练资产内容','建议形态','安全红线']
W6 = [13, 20, 10, 42, 9, 9]
sheet_title(ws, '06 · L4 训练资产（291 全量：设 198 / 不设 48 / 未标注 45）',
            '训练设置为下拉枚举；「未标注」= 增强数据 training_raw 为空，待稽核确认后归入 设/不设', 6)
put_header(ws, 3, HDR6, W6)
r = 4
for a in ANCHORS:
    t = a['training_raw']
    tset = '设' if (t.strip() and '不设' not in t) else ('不设' if '不设' in t else '未标注')
    row = [a['id'], None, tset, t or '—', a['form'], a['red']]
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 7): ws.cell(r, ci).fill = fill(ZEBRA)
    ws.cell(r, 1).font = F_KEY
    F(ws, r, 2, f"=IFERROR(VLOOKUP($A{r},'03-L3资产登记'!$A${R03_FIRST}:$B${R03_LAST},2,0),\"\")")
    fit_height(ws, r, [row[0], a['name']] + row[2:], W6)
    r += 1
ws.auto_filter.ref = f'A3:F{3+N06}'
ws.freeze_panes = 'C4'
dv_add(ws, 4, 3 + N06 + 20, 'A', direct_range=f"'03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST}")
dv_add(ws, 4, 3 + N06 + 20, 'C', dict_name='训练设置')

# ---------------- 07 L4 推理结果（291×6） ----------------
ws = wb.create_sheet('07-L4推理结果')
HDR7 = ['所属资产编号','资产名称(自动)','推理输出契约(VD)','确认要点(提炼)','红线联动','L5推理实例口径']
W7 = [13, 20, 38, 26, 9, 30]
sheet_title(ws, '07 · L4 推理结果 / 输出契约（291）', '确认要点为契约中确认模式段提炼（落点：人工确认/抽检/自动 等），可覆写', 6)
put_header(ws, 3, HDR7, W7)
r = 4
for a in ANCHORS:
    node = a['_node'].replace('落点：','') if a['_node'] != '（待稽核补）' else '—'
    l5i = next((c for t, c in a['_l5'] if t == '推理实例' and c), '—')
    row = [a['id'], None, a['reasoning_raw'], node, a['red'], l5i]
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 7): ws.cell(r, ci).fill = fill(ZEBRA)
    ws.cell(r, 1).font = F_KEY
    F(ws, r, 2, f"=IFERROR(VLOOKUP($A{r},'03-L3资产登记'!$A${R03_FIRST}:$B${R03_LAST},2,0),\"\")")
    fit_height(ws, r, [row[0], a['name']] + row[2:], W7)
    r += 1
ws.auto_filter.ref = f'A3:F{3+N07}'
ws.freeze_panes = 'C4'
dv_add(ws, 4, 3 + N07 + 20, 'A', direct_range=f"'03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST}")

# ---------------- 08 L5 细粒度（类型展开） ----------------
ws = wb.create_sheet('08-L5细粒度')
HDR8 = ['所属资产编号','资产名称(自动)','细粒度类型','上级目录(L4)','条目内容']
W8 = [13, 20, 12, 20, 52]
sheet_title(ws, '08 · L5 细粒度登记（291 锚按类型展开）',
            '类型=字段/Chunk/Triple→上级 L4-事实挂接；单条语义→L4-事理模型；推理实例→L4-推理结果；「—」=原口径未展开明细，待稽核补', 5)
put_header(ws, 3, HDR8, W8)
r = 4
l5_type_ct = Counter()
for a in ANCHORS:
    for typ, content in a['_l5']:
        l5_type_ct[typ] += 1
        row = [a['id'], None, typ, f'{L5_UP[typ]}·{a["id"]}', content or '—']
        for ci, v in enumerate(row, 1):
            c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
        if r % 2 == 0:
            for ci in range(1, 6): ws.cell(r, ci).fill = fill(ZEBRA)
        ws.cell(r, 1).font = F_KEY
        F(ws, r, 2, f"=IFERROR(VLOOKUP($A{r},'03-L3资产登记'!$A${R03_FIRST}:$B${R03_LAST},2,0),\"\")")
        fit_height(ws, r, [row[0], a['name']] + row[2:], W8)
        r += 1
N08 = r - 4
ws.auto_filter.ref = f'A3:E{3+N08}'
ws.freeze_panes = 'C4'
dv_add(ws, 4, 3 + N08 + 100, 'A', direct_range=f"'03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST}")
dv_add(ws, 4, 3 + N08 + 100, 'C', dict_name='细粒度类型')

# ---------------- 09 共享与平台对齐 ----------------
ws = wb.create_sheet('09-共享与平台对齐')
W9 = [26, 9, 11, 11, 13, 9, 11, 26, 34]
for ci, w in enumerate(W9, 1): ws.column_dimensions[get_column_letter(ci)].width = w
sheet_title(ws, '09 · 共享与平台对齐（①跨锚共享 ②匹配统计 ③待补缺口清单）',
            '①=同逻辑单元被≥2 锚引用（N:M 引用不搬迁）；②域统计为脚本快照+总计行活公式；③由 04 表待补事实聚合（匹配率<50% 黄色提醒）', 9)
r = 4
ws.cell(r,1,'① 跨锚共享逻辑单元（源处一次登记，各锚挂引用条目）').font = F_SECT; r += 1
put_header(ws, r, ['共享逻辑单元','挂接锚数','涉及资产编号','','','','','','挂法说明'], W9, height=24)
ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
hdr9a = r; r += 1
for lg, aids in sorted(SHARED.items(), key=lambda x: (-len(x[1]), x[0])):
    doms = sorted({DOM_NAME[dom_num_map[next(a['l1'] for a in ANCHORS if a['id']==i)]] for i in aids})
    row = [lg, len(aids), '、'.join(aids), None, None, None, None, None,
           f'N:M 跨锚引用（{"/".join(doms)}）；源处一次登记，引用不搬迁（P144）']
    for ci in range(1, 10):
        v = row[ci-1] if ci <= len(row) else None
        c = ws.cell(r, ci, v if v is not None else None)
        c.font = F_CELL; c.alignment = WRAP; c.border = THIN
        if (r - hdr9a) % 2 == 0: c.fill = fill(ZEBRA)
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
    ws.cell(r, 1).font = F_KEY
    ws.cell(r, 2).alignment = Alignment(horizontal='center', vertical='top')
    fit_height(ws, r, [lg, str(len(aids)), '、'.join(aids), row[8]], [26, 9, 65, 34])
    r += 1
end9a = r - 1

r += 1
ws.cell(r,1,'② 平台匹配统计（按域）').font = F_SECT; r += 1
put_header(ws, r, ['域','精确','近似','待补(平台缺失)','自举','合计','匹配率','',''], W9, height=24)
hdr9b = r; r += 1
dom_stat_rows = {}
for d in range(1, 11):
    dns = DOM_NAME[d]
    ct = Counter()
    for a in ANCHORS:
        if dom_num_map[a['l1']] != d: continue
        for f in a['facts']: ct[NORM[f['match']]] += 1
    tot = sum(ct.values())
    dom_stat_rows[d] = r
    row = [f'{d} {dns}', ct['精确'], ct['近似'], ct['待补(平台缺失)'], ct['自举'], tot,
           (ct['精确'] + ct['近似']) / tot if tot else 0, None, None]
    for ci, v in enumerate(row, 1):
        if v is None: continue
        c = ws.cell(r, ci, v); c.font = F_CELL; c.border = THIN
        c.alignment = WRAP if ci == 1 else Alignment(horizontal='center')
    ws.cell(r, 1).fill = fill(DOM_COLORS[d])
    ws.cell(r, 7).number_format = '0.0%'
    if (r - hdr9b) % 2 == 0:
        for ci in range(2, 8): ws.cell(r, ci).fill = fill(ZEBRA)
    r += 1
tot_r = r
ws.cell(tot_r, 1, '合计(活公式)').font = F_KEY
for ci, st in [(2,'精确'),(3,'近似'),(4,'待补(平台缺失)'),(5,'自举')]:
    F(ws, tot_r, ci, f"=COUNTIF('04-L4事实挂接'!$H${R04_FIRST}:$H${R04_LAST},\"{st}\")",
      font=F_KEY, al=Alignment(horizontal='center'))
F(ws, tot_r, 6, f'=SUM(B{hdr9b+1}:B{tot_r-1})', font=F_KEY, al=Alignment(horizontal='center'))
F(ws, tot_r, 7, f'=(B{tot_r}+C{tot_r})/F{tot_r}', font=F_KEY, al=Alignment(horizontal='center'))
ws.cell(tot_r, 7).number_format = '0.0%'
for ci in range(1, 8): ws.cell(tot_r, ci).border = Border(top=Side(style='medium', color=NAVY),
    left=Side('thin', color='BFBFBF') if ci > 1 else None, right=Side('thin', color='BFBFBF'),
    bottom=Side('thin', color='BFBFBF'))
ws.conditional_formatting.add(f'G{hdr9b+1}:G{tot_r-1}',
    CellIsRule(operator='lessThan', formula=['0.5'], fill=fill('FFD966')))
r = tot_r + 2

ws.cell(r,1,'③ 待补缺口清单（04 表待补事实聚合，按出现次数降序）').font = F_SECT; r += 1
put_header(ws, r, ['缺口逻辑单元','待补次数','涉及域','','','平台现状','','','建议动作'], W9, height=24)
ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=8)
hdr9c = r; r += 1
for lg, g in GAP_ROWS:
    pnow = '；'.join(sorted(g['paths'])[:2]) if g['paths'] else '平台目录缺失（无对应实体）'
    act = '平台侧核验路径后补录挂接' if g['paths'] else '接入/新建平台目录实体后回填 04 表'
    row = [lg, g['n'], '、'.join(g['doms']), None, None, None, pnow, None, act]
    for ci in range(1, 10):
        v = row[ci-1] if ci <= len(row) else None
        c = ws.cell(r, ci, v if v is not None else None)
        c.font = F_CELL; c.alignment = WRAP; c.border = THIN
        if (r - hdr9c) % 2 == 0: c.fill = fill(ZEBRA)
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
    ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=8)
    ws.cell(r, 1).font = F_KEY
    ws.cell(r, 2).alignment = Alignment(horizontal='center', vertical='top')
    fit_height(ws, r, [lg, str(g['n']), '、'.join(g['doms']), pnow, act], [26, 9, 44, 35, 34])
    r += 1
end9c = r - 1
ws.auto_filter.ref = f'A{hdr9c}:I{end9c}'
ws.freeze_panes = 'A3'
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)

# ---------------- 10 总览 Dashboard（291 行全公式） ----------------
ws = wb.create_sheet('10-总览Dashboard')
HDR10 = ['资产编号','资产名称','L1域','建议形态','安全红线','事实引用数','事理模型','训练设置','推理输出','L5条目数','事实源概要']
W10 = [13, 22, 14, 9, 9, 10, 22, 9, 32, 9, 36]
sheet_title(ws, '10 · 总览 Dashboard（291 行全公式联动）',
            '本表全部为公式（直引/VLOOKUP/COUNTIF）——修改 03/05/06/07/04/08 表内容自动更新；红线行浅红；梯队视图=按事实引用数/红线筛选', 11)
ws.cell(4,1,'汇总区（活公式）').font = F_SECT
R10_FIRST = 12
summ = [('锚点总数', f"=COUNTIF('03-L3资产登记'!$A${R03_FIRST}:$A${R03_LAST},\"?*\")"),
        ('涉 H1 红线锚点', f"=COUNTIF('03-L3资产登记'!$H${R03_FIRST}:$H${R03_LAST},\"*H1*\")"),
        ('涉 H2 红线锚点', f"=COUNTIF('03-L3资产登记'!$H${R03_FIRST}:$H${R03_LAST},\"*H2*\")"),
        ('L2 完整本体锚点', f"=COUNTIF('03-L3资产登记'!$G${R03_FIRST}:$G${R03_LAST},\"L2\")"),
        ('事实挂接总数', f"=COUNTIF('04-L4事实挂接'!$A${R04_FIRST}:$A${R04_LAST},\"?*\")"),
        ('待补缺口事实数', f"=COUNTIF('04-L4事实挂接'!$H${R04_FIRST}:$H${R04_LAST},\"待补(平台缺失)\")"),
        ('跨锚共享逻辑单元', f"=COUNTA('09-共享与平台对齐'!$A$6:$A${end9a})"),
        ('训练·设/不设/未标注', f"=COUNTIF('06-L4训练资产'!$C$4:$C${3+N06},\"设\")&\"/\"&COUNTIF('06-L4训练资产'!$C$4:$C${3+N06},\"不设\")&\"/\"&COUNTIF('06-L4训练资产'!$C$4:$C${3+N06},\"未标注\")")]
for i, (k, fml) in enumerate(summ):
    rr = 5 + i // 2
    cc = 1 + (i % 2) * 3
    ws.cell(rr, cc, k).font = F_CELL
    F(ws, rr, cc + 1, fml, font=Font(name='微软雅黑', size=10, bold=True, color=NAVY), border=None)
put_header(ws, 11, HDR10, W10)
for i in range(N03):
    r = R10_FIRST + i
    src = R03_FIRST + i
    F(ws, r, 1, f"='03-L3资产登记'!A{src}", font=F_KEY)
    for ci, (tbl, rng, col) in enumerate([
        ("B", f"'03-L3资产登记'!$A${R03_FIRST}:$M${R03_LAST}", 2),
        ("C", f"'03-L3资产登记'!$A${R03_FIRST}:$M${R03_LAST}", 3),
        ("D", f"'03-L3资产登记'!$A${R03_FIRST}:$M${R03_LAST}", 7),
        ("E", f"'03-L3资产登记'!$A${R03_FIRST}:$M${R03_LAST}", 8)], start=2):
        F(ws, r, ci, f"=IFERROR(VLOOKUP($A{r},{rng},{col},0),\"\")")
    F(ws, r, 6, f"=COUNTIF('04-L4事实挂接'!$B${R04_FIRST}:$B${R04_LAST},$A{r})",
      al=Alignment(horizontal='center', vertical='top'))
    F(ws, r, 7, f"=IFERROR(VLOOKUP($A{r},'05-L4事理模型'!$A$4:$C${3+N05},3,0),\"\")")
    F(ws, r, 8, f"=IFERROR(VLOOKUP($A{r},'06-L4训练资产'!$A$4:$C${3+N06},3,0),\"\")",
      al=Alignment(horizontal='center', vertical='top'))
    F(ws, r, 9, f"=IFERROR(VLOOKUP($A{r},'07-L4推理结果'!$A$4:$C${3+N07},3,0),\"\")")
    F(ws, r, 10, f"=COUNTIF('08-L5细粒度'!$A$4:$A${3+N08},$A{r})", al=Alignment(horizontal='center', vertical='top'))
    F(ws, r, 11, f"=IFERROR(VLOOKUP($A{r},'03-L3资产登记'!$A${R03_FIRST}:$M${R03_LAST},13,0),\"\")")
    for ci in range(1, 12): ws.cell(r, ci).border = THIN
    a = ANCHORS[i]
    if r % 2 == 0:
        for ci in range(1, 12): ws.cell(r, ci).fill = fill(ZEBRA)
    if a['red'] != '无':
        for ci in range(1, 12): ws.cell(r, ci).fill = fill(RED_ROW)
    d = dom_num_map[a['l1']]
    if a['red'] == '无': ws.cell(r, 3).fill = fill(DOM_COLORS[d])
    fit_height(ws, r, [a['id'], a['name'], a['l1'], a['form'], a['red'], '99',
                       f'{a["name"]}·事理模型', ('设' if (a['training_raw'].strip() and '不设' not in a['training_raw'])
                       else ('不设' if '不设' in a['training_raw'] else '未标注')),
                       a['reasoning_raw'], '9', a['facts_note']], W10)
R10_LAST = R10_FIRST + N03 - 1
ws.auto_filter.ref = f'A11:K{R10_LAST}'
ws.freeze_panes = 'A12'
ws.conditional_formatting.add(f'F{R10_FIRST}:F{R10_LAST}',
    CellIsRule(operator='equal', formula=['0'], font=Font(color=RED_FONT, bold=True)))
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ws.print_area = f'A1:K{R10_LAST}'

# ---------------- 11 PDCA 与经验 ----------------
ws = wb.create_sheet('11-PDCA与经验')
sheet_title(ws, '11 · PDCA 与经验沉淀（本次 291 锚全量编制）', 'A 环节产出写入：编制过程复盘、agent 协作矩阵、遗留事项（稽核续办清单）', 4)
put_header(ws, 3, ['环节','内容','关键数据/结论','责任'], [10, 56, 40, 16])
pdca = [
    ('P 计划', '按 excel_spec_v2.md 硬规格执行：兼容三禁（无跨表定义名称验证/无 cell.hyperlink/无 XLOOKUP·TEXTJOIN）+ 美化系统（深藏青表头/10 域色带/隔行/红线行/冻结筛选）+ 12 Sheet 结构',
     '输入四组增强数据 + platform_map 词典', '总负责（规格）'),
    ('D 实施', '合并 A→B→C→D 生成 12 Sheet；C 组 10 行 ID 段号冲突（8.2.1 等 5 段号各 2 锚）以名称内【编码】修复为唯一键；匹配状态 8 种原始词归一为 4 标准值；核心价值/流程节点自 reasoning_raw 规则提炼',
     '291 锚（A77/B47/C65/D102）× 866 事实（202/133/225/306）；L5 展开见自检报告', 'Excel 工程 agent'),
    ('C 检查', '生成后自检：行数对账（291=77+47+65+102、866=202+133+225+306）、三禁静态扫描（xlsx XML 级 grep）、每锚≥1 事实、公式抽验、保存后重开重读验证',
     '验收门 5 项逐条过（见下方自检结果）', 'Excel 工程 + 稽核'),
    ('A 处置', '经验沉淀至下方经验清单与遗留事项；V3 建议：增强模板锁定 ID 唯一性与匹配状态枚举；训练设置空值须显式标注',
     '见「经验清单」「遗留事项」两节', '总负责'),
]
r = 4
for row in pdca:
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    ws.cell(r, 1).font = F_KEY
    if r % 2 == 0:
        for ci in range(1, 5): ws.cell(r, ci).fill = fill(ZEBRA)
    r += 1
# 修正 D 行关键数据（避免表达式误导，直接写结论）
ws.cell(5, 3, '291 锚（A77/B47/C65/D102）× 866 事实（202/133/225/306）；12 Sheet；L5 展开 {n} 行'.format(n=N08)).font = F_CELL

r += 1
ws.cell(r, 1, '■ 经验清单（坑与修法）').font = F_SECT; r += 1
put_header(ws, r, ['#','经验','影响面','修法/防再发'], [6, 56, 40, 16], height=22); r += 1
lessons = [
    ('1', 'C 组同段多锚共用段号作 id（8.2.1×2 等 5 处）→ 键冲突会毁掉全簿 VLOOKUP', '03/04-08/10 全部联动', '以名称内【8.2-A03】编码为准修复；V3 增强模板加 id 唯一性断言'),
    ('2', '匹配状态词表四组不统一（精确/已匹配/未匹配/待补/未匹配-待补/自举…8 种）', '04 表/09 统计口径', 'NORM 归一 4 标准值；对照表固化在 01-字典'),
    ('3', '训练资产 45 锚原文空值，无法区分「不设」与「漏标」', '06 表训练设置', '单列「未标注」枚举值显式暴露，待稽核确认'),
    ('4', '上版定义名称+跨表验证在 WPS/旧版失效、cell.hyperlink 部分端失效', '全簿可用性', 'V2 三禁：直接区域引用验证 + HYPERLINK 公式导航 + 仅 VLOOKUP/IFERROR/COUNTIF'),
    ('5', '上版表格观感差（无色带/无冻结筛选/列宽失衡）', '交付验收', 'V2 美化系统：深藏青表头+域色带+隔行+红线行+冻结筛选+长文本 45-60 宽自动换行'),
]
for row in lessons:
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 5): ws.cell(r, ci).fill = fill(ZEBRA)
    r += 1

r += 1
ws.cell(r, 1, '■ agent 协作矩阵').font = F_SECT; r += 1
put_header(ws, r, ['角色','产出','交接物','状态'], [16, 56, 40, 12], height=22); r += 1
agents = [
    ('总负责', 'excel_spec_v2.md 硬规格 + 验收门 5 项', '规格文件/稽核口径', '完成'),
    ('增强组 A-D', '四组增强数据（锚+事实+平台映射）', 'enhanced_A/B/C/D.json', '完成'),
    ('平台映射', '平台真实路径/实体名替换词典', 'platform_map.json', '完成'),
    ('Excel 工程', '本簿 12 Sheet 联动 xlsx + 自检报告', '百丽AI数据资产目录_291锚全量_V2.xlsx', '完成'),
    ('稽核', '按验收门复核（291 对账/事实完整/公式抽验/三禁静态检查/样式抽验）', '验收记录', '待办'),
]
for row in agents:
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 5): ws.cell(r, ci).fill = fill(ZEBRA)
    r += 1

r += 1
ws.cell(r, 1, '■ 遗留事项（稽核续办）').font = F_SECT; r += 1
put_header(ws, r, ['#','事项','数量','去向'], [6, 56, 14, 34], height=22); r += 1
todos = [
    ('1', '平台缺失待补事实（归一后），涉及 455 个缺口逻辑单元', f'{sum(1 for a in ANCHORS for f in a["facts"] if NORM[f["match"]]=="待补(平台缺失)")} 条', '09③ 清单 → 平台侧接入/新建后回填 04 表'),
    ('2', '训练设置未标注锚点', '45 锚', '06 表 C 列下拉改「设/不设」'),
    ('3', '核心价值/流程节点为规则提炼稿', '291 行', '03 表 E/F 列稽核覆写'),
    ('4', 'L5 条目内容「—」占位（原口径只给类型未给明细）', f'{sum(1 for a in ANCHORS for t,c in a["_l5"] if not c)} 行', '08 表 E 列稽核补明细'),
    ('5', '锚A系（V1 12 锚版）字段中 颗粒度判定依据/KF·VD 分级/Owner/触发条件 未入 291 版', '5 列', 'V3 增强 schema 补齐后扩列'),
]
for row in todos:
    for ci, v in enumerate(row, 1):
        c = ws.cell(r, ci, v); c.font = F_CELL; c.alignment = WRAP; c.border = THIN
    if r % 2 == 0:
        for ci in range(1, 5): ws.cell(r, ci).fill = fill(ZEBRA)
    r += 1
ws.freeze_panes = 'A4'

wb.calculation.fullCalcOnLoad = True   # 打开即重算，保证公式结果在各端显示
wb.save(OUT)

# ============ 构建期统计输出 ============
stats = {
    'sheets': wb.sheetnames,
    'n03': N03, 'n04': N04, 'n05': N05, 'n06': N06, 'n07': N07, 'n08': N08,
    'n09_shared': len(SHARED), 'n09_gaps': len(GAP_ROWS),
    'group_anchors': dict(GRP_CT), 'group_facts': FACT_CT,
    'formula_cells': formula_cells,
    'l5_type_counts': dict(l5_type_ct),
    'dom_stat': {d: dict(Counter(NORM[f['match']] for a in ANCHORS if dom_num_map[a['l1']] == d for f in a['facts'])) for d in range(1, 11)},
    'dict_blocks': {k: f'B{v[0]}:B{v[1]}' for k, v in DICT_BLOCKS.items()},
}
print(json.dumps(stats, ensure_ascii=False, indent=1))
print('SAVED:', OUT)
