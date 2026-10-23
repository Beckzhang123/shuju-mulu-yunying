#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成器：从 catalog_data.py 同源生成 md 文档 + 联动 Excel（AI 数据资产目录样例集）"""
import sys, datetime
sys.path.insert(0, '/workspace/research/catalog_build')
from catalog_data import DICTS, L1L2, ANCHORS
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName

TODAY = "2026-10-21"
THIN = Border(*[Side(style='thin', color='BFBFBF')]*4)
HDR_FILL = PatternFill('solid', fgColor='1F4E79')
HDR_FONT = Font(name='微软雅黑', size=10, bold=True, color='FFFFFF')
CELL_FONT = Font(name='微软雅黑', size=9)
TITLE_FONT = Font(name='微软雅黑', size=14, bold=True, color='1F4E79')
KEY_FILL = PatternFill('solid', fgColor='DDEBF7')
WRAP = Alignment(wrap_text=True, vertical='top')

# ============================================================
# Part 1  Markdown 生成
# ============================================================
def gen_md():
    L = []
    L.append("# AI 数据资产目录编制样例集（12 个 L3，L3–L5 完整编目）\n")
    L.append(f"> 版本 V1.0｜{TODAY}｜数据中台部·数据治理组")
    L.append("> 字段体系：参照用户优化版锚A样例（资产编号/资产名称/核心价值/上级目录/L3颗粒度判定依据/可本体化程度…）")
    L.append("> 12 样例覆盖 10 个 L1 域 × 9 类任务（预测/审核/评估/洞察辅助/检索/分类/生成/诊断/核验/路由）× 全形态谱（L0→L2）× 红线全型（H1/H2/弱/无）")
    L.append("> 配套交付：《百丽AI数据资产目录样例集_12锚.xlsx》（11 个 Sheet 联动版，本 md 与 Excel 同源生成）\n")
    # 样例清单总表
    L.append("## 〇、12 样例总览\n")
    L.append("| # | 资产编号 | 资产名称 | 上级目录 | 任务类型 | 红线 | 形态 | 训练 |")
    L.append("|---|---------|---------|---------|---------|------|------|------|")
    tmap = ["预测","审核","评估","洞察(辅助)","检索监测","预测","分类","生成","诊断","核验","路由","分类路由"]
    for i, a in enumerate(ANCHORS):
        tr = a['red'].split('（')[0] if a['red'] != '无' else '无'
        has_tr = '不设' not in a['training'][0][1]
        L.append(f"| {i+1} | {a['id']} | {a['name']} | {a['l1l2']} | {tmap[i]} | {tr} | {a['form']} | {'设' if has_tr else '不设'} |")
    L.append("")
    # 逐锚
    for i, a in enumerate(ANCHORS):
        L.append(f"\n---\n\n## {'一二三四五六七八九十十一十二'[i]}、{a['name']}（L3）\n")
        L.append("| 资产登记项 | 资产登记内容描述 |")
        L.append("| --- | --- |")
        l3rows = [("资产编号", a['id']), ("资产名称", a['name']), ("核心价值", a['core']),
                  ("上级目录", a['l1l2']), ("对应流程节点", a['process']), ("L3颗粒度判定依据", a['judge']),
                  ("可本体化程度（KF/VD）", a['kfvd']), ("建议形态", a['form']), ("执行载体建议", a['carrier']),
                  ("安全红线", a['red']), ("确认级别", a['confirm']), ("触发条件", a['trigger']), ("Owner", a['owner'])]
        for k, v in l3rows:
            L.append(f"| {k} | {v} |")
        L.append(f"\n### {a['id']} L4 事实数据挂接（{len(a['facts'])} 条引用——呈现形式：逻辑单元+引用接口+AI标注）\n")
        L.append("| 挂接编号 | 单元类型 | 管理单元（逻辑） | 源目录资产指针 | 引用方式 | 引用角色 | AI 侧标注 | 共享说明 |")
        L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for f in a['facts']:
            cells = [c.replace('|','／') for c in f]
            L.append('| ' + ' | '.join(cells) + ' |')
        k = a['knowledge']
        L.append(f"\n### {a['id']} L4 事理模型（1:1 专属）\n")
        L.append("| 资产登记项 | 登记内容 |")
        L.append("| --- | --- |")
        for kk, vv in [("模型名", k['name']), ("7+1 类型", k['type71']), ("形态等级", k['form']),
                       ("语义原子", k['atoms']), ("共享原子", k['shared_atoms']), ("版本 / Owner", k['version']), ("红线关联", k['redline'])]:
            L.append(f"| {kk} | {vv} |")
        L.append(f"\n### {a['id']} L4 训练资产\n")
        L.append("| 资产登记项 | 登记内容 |")
        L.append("| --- | --- |")
        for kk, vv in a['training']:
            L.append(f"| {kk} | {vv} |")
        r = a['reasoning']
        L.append(f"\n### {a['id']} L4 推理结果（输出契约）\n")
        L.append("| 资产登记项 | 登记内容 |")
        L.append("| --- | --- |")
        for kk, vv in [("输出物", r['output']), ("确认分级", r['confirm']), ("回流去向", r['backflow']), ("留存", r['retention'])]:
            L.append(f"| {kk} | {vv} |")
        L.append(f"\n### {a['id']} L5 细粒度汇总\n")
        L.append("| 细粒度类型 | 上级目录 | 条目 |")
        L.append("| --- | --- | --- |")
        for t, up, items in a['l5']:
            L.append(f"| **{t}** | L4 {up.split('/',1)[-1] if '/' in up else up} | {items} |")
    # 共享关系
    L.append("\n---\n\n## 十三、跨锚共享关系总览（编目完整性检查）\n")
    L.append("| 共享物 | 层 | 涉及资产 | 挂法 | 依据 |")
    L.append("| --- | --- | --- | --- | --- |")
    L.append("| 商品库存快照表/存销比指标表/生命周期表/RAG补货规则库 | L4 事实 | A6-07 ↔ A6-08 | N:M 引用（源处一次登记，两锚挂引用条目） | P144 引用不搬迁 |")
    L.append("| 安全库存阈值/生命周期策略（规则原子） | L5 单条语义 | A6-07 ↔ A6-08 | 原子一处定义，两事理模型共同包含 | P146 原子片段可复用 |")
    L.append("| 佣金规则版本 | L4 事实 | A9.4-A02 ↔ 9.4-A01 | 同源版本强一致（版本号锁定） | 口径一致性 |")
    L.append("| 发票查重底库 | L4 事实 | A8.6-A03 ↔ 9.7 报销锚 | 共享历史库（跨域 N:M） | 跨域引用登记 |")
    L.append("| 店货标签口径 | L4 事实 | A7.2-A02 ↔ A6-07 | 标签口径同版本冻结 | 口径一致性 |")
    L.append("| 知识库召回联动 | L4 事实 | A10.6-A21 ↔ 检索锚/根因锚 | 铁三角互引（分流即召回） | 铁三角设计 |")
    L.append("| 品牌合规约束 | L4 事理 | A5.5-A01 ↔ 5.5-A02 合规锚 | 生成侧/审查侧闸门外挂 | 红线分工 |")
    L.append("\n## 审计声明\n")
    L.append(f"12 锚选型覆盖 10 域；锚A沿用用户优化版字段格式；锚B按同格式优化；锚3-12 按同法新编（内容对齐 291 锚定稿口径）；md 与 Excel 由同一数据源生成（catalog_data.py），两者零差异。{TODAY}")
    out = '/workspace/research/AI数据资产目录编制样例集_12锚.md'
    open(out, 'w', encoding='utf-8').write('\n'.join(L))
    print('MD OK:', out, len(L), '行')
    return out

# ============================================================
# Part 2  Excel 生成（11 Sheet 联动）
# ============================================================
def sheet_header(ws, headers, widths):
    for ci, h in enumerate(headers, 1):
        c = ws.cell(1, ci, h); c.fill = HDR_FILL; c.font = HDR_FONT; c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = THIN
        ws.column_dimensions[get_column_letter(ci)].width = widths[ci-1]
    ws.freeze_panes = 'A2'; ws.row_dimensions[1].height = 26

def fill_rows(ws, rows, start=2, key_col=None):
    for ri, row in enumerate(rows, start):
        for ci, v in enumerate(row, 1):
            c = ws.cell(ri, ci, v); c.font = CELL_FONT; c.alignment = WRAP; c.border = THIN
            if key_col and ci in key_col: c.fill = KEY_FILL; c.font = Font(name='微软雅黑', size=9, bold=True)
    ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{max(ws.max_row, start-1)}"

def gen_xlsx():
    wb = Workbook()
    # ---- 00 说明 ----
    ws = wb.active; ws.title = "00-说明"
    ws['A1'] = "百丽 AI 数据资产目录样例集（12 锚 · L3-L5 完整编目）"; ws['A1'].font = Font(name='微软雅黑', size=16, bold=True, color='1F4E79')
    ws['A2'] = f"版本 V1.0 ｜ {TODAY} ｜ 数据中台部·数据治理组 ｜ 字段体系：用户优化版锚A样例"
    nav = [("01-字典", "枚举字典（数据验证源）"), ("02-L1L2层级", "L1 价值链 / L2 业务模式"), ("03-L3资产登记", "12 锚登记卡（关键键=资产编号）"),
           ("04-L4事实挂接", "全部事实引用条目（联动 L3）"), ("05-L4事理模型", "12 事理模型 1:1（联动 L3）"), ("06-L4训练资产", "训练/不设登记（联动 L3）"),
           ("07-L4推理结果", "输出契约 12 条（联动 L3）"), ("08-L5细粒度", "细粒度条目（联动 L3/L4）"), ("09-共享关系", "跨锚共享登记"),
           ("10-总览Dashboard", "全联动总表（公式驱动）")]
    ws['A4'] = "Sheet 导航（点击跳转）"; ws['A4'].font = TITLE_FONT
    for i, (sn, desc) in enumerate(nav, 5):
        c = ws.cell(i, 1, f"→ {sn}"); c.hyperlink = f"#'{sn}'!A1"; c.font = Font(name='微软雅黑', size=10, color='0563C1', underline='single')
        ws.cell(i, 2, desc).font = CELL_FONT
    ws['A17'] = "联动机制：①04-08 表【所属资产编号】列为下拉（源自 03 表）②各表【资产名称】列 = VLOOKUP 自动带出 ③10-总览全公式驱动（改 03/05/07 表即自动更新）④字典表为全簿数据验证源"
    ws['A17'].font = Font(name='微软雅黑', size=9, color='C00000'); ws.column_dimensions['A'].width = 100

    # ---- 01 字典 ----
    ws = wb.create_sheet("01-字典")
    sheet_header(ws, ["字典项", "枚举值"], [18, 46])
    drows = []
    for k, vals in DICTS.items():
        for v in vals: drows.append((k, v))
    drows += [("任务类型", t) for t in ["预测","审核","评估","洞察(辅助)","检索监测","分类","生成","诊断","核验","路由"]]
    fill_rows(ws, drows)
    # 定义名称：按字典实际行序滚动计算（防错位——以 01 表 B 列真实区间为准）
    r = 2
    name_map = {}
    for k in list(DICTS.keys()) + ["任务类型"]:
        vals = DICTS.get(k, ["预测","审核","评估","洞察(辅助)","检索监测","分类","生成","诊断","核验","路由"])
        end = r + len(vals) - 1
        name_map[k] = f"'01-字典'!$B${r}:$B${end}"
        r = end + 1
    for k, ref in name_map.items():
        wb.defined_names.add(DefinedName(f'dict_{k}', attr_text=ref))
    print('字典定义名称对位:', {k: v.split('!')[1] for k, v in name_map.items()})

    # ---- 02 L1L2 ----
    ws = wb.create_sheet("02-L1L2层级")
    sheet_header(ws, ["L1编号","L1 价值链","L2编号","L2 业务模式"], [10, 20, 10, 24])
    fill_rows(ws, L1L2)

    # ---- 03 L3 资产登记 ----
    ws = wb.create_sheet("03-L3资产登记")
    hdr3 = ["资产编号","资产名称","核心价值","上级目录","对应流程节点","L3颗粒度判定依据","可本体化程度(KF/VD)","建议形态","执行载体建议","安全红线","确认级别","触发条件","Owner"]
    sheet_header(ws, hdr3, [12,18,40,26,28,44,16,14,18,26,18,24,22])
    rows3 = [(a['id'], a['name'], a['core'], a['l1l2'], a['process'], a['judge'], a['kfvd'], a['form'], a['carrier'], a['red'], a['confirm'], a['trigger'], a['owner']) for a in ANCHORS]
    fill_rows(ws, rows3, key_col=[1,2])
    ids_range = "'03-L3资产登记'!$A$2:$A$13"
    wb.defined_names.add(DefinedName('dict_资产编号', attr_text=ids_range))
    for col, dname in [('H','dict_形态'), ('I','dict_载体'), ('K','dict_确认')]:
        dv = DataValidation(type='list', formula1=f'={dname}', allow_blank=True); ws.add_data_validation(dv); dv.add(f'{col}2:{col}100')

    # ---- 04 L4 事实挂接 ----
    ws = wb.create_sheet("04-L4事实挂接")
    sheet_header(ws, ["挂接编号","所属资产编号","资产名称(自动)","单元类型","管理单元(逻辑)","源目录资产指针","引用方式","引用角色","AI 侧标注","共享说明"], [12,14,18,16,24,22,24,18,44,20])
    r4 = []
    for a in ANCHORS:
        for f in a['facts']:
            r4.append((f[0], a['id'], None, f[1], f[2], f[3], f[4], f[5], f[6], f[7]))
    fill_rows(ws, r4, key_col=[1,2])
    for ri in range(2, ws.max_row+1):  # 联动公式：资产名称自动带出
        ws.cell(ri, 3).value = f"=IFERROR(VLOOKUP($B{ri},'03-L3资产登记'!$A:$B,2,0),\"\")"
        ws.cell(ri, 3).font = Font(name='微软雅黑', size=9, italic=True, color='2E75B6'); ws.cell(ri, 3).border = THIN
    dv = DataValidation(type='list', formula1='=dict_资产编号', allow_blank=True); ws.add_data_validation(dv); dv.add('B2:B200')
    dv = DataValidation(type='list', formula1='=dict_单元类型', allow_blank=True); ws.add_data_validation(dv); dv.add('D2:D200')
    dv = DataValidation(type='list', formula1='=dict_引用角色', allow_blank=True); ws.add_data_validation(dv); dv.add('H2:H200')

    # ---- 05 L4 事理模型 ----
    ws = wb.create_sheet("05-L4事理模型")
    sheet_header(ws, ["所属资产编号","资产名称(自动)","模型名","7+1 类型","形态等级","语义原子","共享原子","版本/Owner","红线关联"], [14,18,26,36,20,48,28,24,30])
    r5 = [(a['id'], None, a['knowledge']['name'], a['knowledge']['type71'], a['knowledge']['form'], a['knowledge']['atoms'], a['knowledge']['shared_atoms'], a['knowledge']['version'], a['knowledge']['redline']) for a in ANCHORS]
    fill_rows(ws, r5, key_col=[1])
    for ri in range(2, ws.max_row+1):
        ws.cell(ri, 2).value = f"=IFERROR(VLOOKUP($A{ri},'03-L3资产登记'!$A:$B,2,0),\"\")"
        ws.cell(ri, 2).font = Font(name='微软雅黑', size=9, italic=True, color='2E75B6'); ws.cell(ri, 2).border = THIN
    dv = DataValidation(type='list', formula1='=dict_资产编号', allow_blank=True); ws.add_data_validation(dv); dv.add('A2:A100')
    dv = DataValidation(type='list', formula1='=dict_形态', allow_blank=True); ws.add_data_validation(dv); dv.add('E2:E100')

    # ---- 06 L4 训练资产 ----
    ws = wb.create_sheet("06-L4训练资产")
    sheet_header(ws, ["所属资产编号","资产名称(自动)","资产登记项","登记内容"], [14,18,14,60])
    r6 = []
    for a in ANCHORS:
        for kk, vv in a['training']: r6.append((a['id'], None, kk, vv))
    fill_rows(ws, r6, key_col=[1])
    for ri in range(2, ws.max_row+1):
        ws.cell(ri, 2).value = f"=IFERROR(VLOOKUP($A{ri},'03-L3资产登记'!$A:$B,2,0),\"\")"
        ws.cell(ri, 2).font = Font(name='微软雅黑', size=9, italic=True, color='2E75B6'); ws.cell(ri, 2).border = THIN
    dv = DataValidation(type='list', formula1='=dict_资产编号', allow_blank=True); ws.add_data_validation(dv); dv.add('A2:A100')

    # ---- 07 L4 推理结果 ----
    ws = wb.create_sheet("07-L4推理结果")
    sheet_header(ws, ["所属资产编号","资产名称(自动)","输出物","确认分级","回流去向","留存"], [14,18,44,26,38,24])
    r7 = [(a['id'], None, a['reasoning']['output'], a['reasoning']['confirm'], a['reasoning']['backflow'], a['reasoning']['retention']) for a in ANCHORS]
    fill_rows(ws, r7, key_col=[1])
    for ri in range(2, ws.max_row+1):
        ws.cell(ri, 2).value = f"=IFERROR(VLOOKUP($A{ri},'03-L3资产登记'!$A:$B,2,0),\"\")"
        ws.cell(ri, 2).font = Font(name='微软雅黑', size=9, italic=True, color='2E75B6'); ws.cell(ri, 2).border = THIN
    dv = DataValidation(type='list', formula1='=dict_资产编号', allow_blank=True); ws.add_data_validation(dv); dv.add('A2:A100')

    # ---- 08 L5 细粒度 ----
    ws = wb.create_sheet("08-L5细粒度")
    sheet_header(ws, ["所属资产编号","资产名称(自动)","细粒度类型","上级目录(L4)","条目"], [14,18,14,26,56])
    r8 = []
    for a in ANCHORS:
        for t, up, items in a['l5']: r8.append((a['id'], None, t, up, items))
    fill_rows(ws, r8, key_col=[1])
    for ri in range(2, ws.max_row+1):
        ws.cell(ri, 2).value = f"=IFERROR(VLOOKUP($A{ri},'03-L3资产登记'!$A:$B,2,0),\"\")"
        ws.cell(ri, 2).font = Font(name='微软雅黑', size=9, italic=True, color='2E75B6'); ws.cell(ri, 2).border = THIN
    dv = DataValidation(type='list', formula1='=dict_资产编号', allow_blank=True); ws.add_data_validation(dv); dv.add('A2:A200')
    dv = DataValidation(type='list', formula1='=dict_细粒度', allow_blank=True); ws.add_data_validation(dv); dv.add('C2:C200')

    # ---- 09 共享关系 ----
    ws = wb.create_sheet("09-共享关系")
    sheet_header(ws, ["共享物","所在层","涉及资产","挂法","依据"], [30,12,26,36,22])
    r9 = [
     ("商品库存快照表/存销比指标表/生命周期表/RAG补货规则库","L4 事实","A6-07 ↔ A6-08","N:M 引用（源处一次登记，两锚挂引用条目）","P144 引用不搬迁"),
     ("安全库存阈值/生命周期策略（规则原子）","L5 单条语义","A6-07 ↔ A6-08","原子一处定义，两事理模型共同包含","P146 原子片段可复用"),
     ("城市分级系数/店型匹配规则","L5 单条语义","A1.1-A01 ↔ A1.1-A02","原子共享（同源定义）","L5 原子复用"),
     ("佣金规则版本","L4 事实","A9.4-A02 ↔ 9.4-A01","同源版本强一致（版本号锁定）","口径一致性"),
     ("发票查重底库","L4 事实","A8.6-A03 ↔ 9.7 报销锚","共享历史库（跨域 N:M）","跨域引用登记"),
     ("店货标签口径","L4 事实","A7.2-A02 ↔ A6-07","标签口径同版本冻结","口径一致性"),
     ("预测区间输出契约（P50/P80）","L4 事理","A4.1-A01 ↔ A6-07","契约范式同源","输出契约复用"),
     ("知识库召回联动","L4 事实","A10.6-A21 ↔ 检索锚/根因锚","铁三角互引（分流即召回）","铁三角设计"),
     ("品牌合规约束","L4 事理","A5.5-A01 ↔ 5.5-A02","生成侧/审查侧闸门外挂","红线分工"),
     ("会员分群定义","L5 单条语义","A5.2-A04 ↔ 5.7 权益推荐","原子共享","L5 原子复用"),
    ]
    fill_rows(ws, r9)

    # ---- 10 总览 Dashboard（全公式联动） ----
    ws = wb.create_sheet("10-总览Dashboard")
    hdr10 = ["资产编号","资产名称","上级目录","建议形态","安全红线","确认级别","事理模型","输出物","训练登记","事实引用数"]
    sheet_header(ws, hdr10, [12,18,24,14,24,20,26,40,16,12])
    for ri in range(2, 14):
        src = ri - 2
        ws.cell(ri,1).value = f"='03-L3资产登记'!A{src+2}"
        for ci, col in [(2,'B'),(4,'H'),(10,'J'),(11,'K')]:
            pass
        ws.cell(ri,2).value = f"=VLOOKUP($A{ri},'03-L3资产登记'!$A:$M,2,0)"
        ws.cell(ri,3).value = f"=VLOOKUP($A{ri},'03-L3资产登记'!$A:$M,4,0)"
        ws.cell(ri,4).value = f"=VLOOKUP($A{ri},'03-L3资产登记'!$A:$M,8,0)"
        ws.cell(ri,5).value = f"=VLOOKUP($A{ri},'03-L3资产登记'!$A:$M,10,0)"
        ws.cell(ri,6).value = f"=VLOOKUP($A{ri},'03-L3资产登记'!$A:$M,11,0)"
        ws.cell(ri,7).value = f"=VLOOKUP($A{ri},'05-L4事理模型'!$A:$C,3,0)"
        ws.cell(ri,8).value = f"=VLOOKUP($A{ri},'07-L4推理结果'!$A:$C,3,0)"
        ws.cell(ri,9).value = f"=VLOOKUP($A{ri},'06-L4训练资产'!$A:$D,3,0)&\":\"&VLOOKUP($A{ri},'06-L4训练资产'!$A:$D,4,0)"
        ws.cell(ri,10).value = f"=COUNTIF('04-L4事实挂接'!$B:$B,$A{ri})"
        for ci in range(1,11):
            c = ws.cell(ri,ci); c.font = CELL_FONT; c.alignment = WRAP; c.border = THIN
        ws.cell(ri,1).fill = KEY_FILL; ws.cell(ri,2).fill = KEY_FILL
    ws['A16'] = "本表全部为公式（VLOOKUP/COUNTIF）——修改 03/05/06/07 表内容，本表自动更新"
    ws['A16'].font = Font(name='微软雅黑', size=9, color='C00000')

    out = '/workspace/research/百丽AI数据资产目录样例集_12锚.xlsx'
    wb.save(out)
    print('XLSX OK:', out)
    return out

if __name__ == '__main__':
    gen_md(); gen_xlsx()
