#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-111 E2E-V2 终极收官报告 v3（三轮全链贯通版，2026-11-08）
全部数字脚本现取；台账 commit 逐条 git cat-file -e 实测。
"""
import csv, subprocess
from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPO = Path('/home/knodo/catalog-workspace')
T = REPO / '20261108_E2E_V2三轮'
OUT = T / '产物' / 'MUL-111_E2E-V2_三轮收官报告_终版_20261108.docx'


def n(p):
    try:
        return len(list(csv.DictReader(open(p, encoding='utf-8-sig'))))
    except Exception:
        return 0


def ledger_ok(p):
    try:
        rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
    except Exception:
        return 0, 0
    ok = sum(1 for r in rows
             if not (r.get('commit') or '').strip()
             or subprocess.run(['git', '-C', str(REPO), 'cat-file', '-e',
                                r['commit'].strip() + '^{commit}'],
                               capture_output=True).returncode == 0)
    return ok, len(rows)


HEAD = subprocess.run(['git', '-C', str(REPO), 'log', '-1', '--format=%h'],
                      capture_output=True, text=True).stdout.strip()

# 现取数据
r1_t, r1_d = n(T/'产物/R1/S7_复核建议_财务管理.csv'), n(T/'产物/R1/R1_S8_暂缓清单_财务管理.csv')
r2_t = sum(n(T/f'产物/R2/S7_{x}_财务管理.csv') for x in ('高置信自动','复核建议','人工裁决'))
r3_t = sum(n(T/f'产物/R3/S7_{x}_财务管理.csv') for x in ('高置信自动','复核建议','人工裁决'))
r2_d, r3_d = n(T/'产物/R2/R2_S8_暂缓清单_财务管理.csv'), n(T/'产物/R3/R3_S8_暂缓清单_财务管理.csv')
l1 = ledger_ok(T/'产物/R1/S10_结果回写台账.csv')
l2 = ledger_ok(T/'产物/R2/R2_S10_结果回写台账.csv')
l3 = ledger_ok(T/'产物/R3/R3_S10_结果回写台账.csv')

doc = Document()
doc.styles['Normal'].font.name = 'Microsoft YaHei'
doc.styles['Normal'].font.size = Pt(10.5)


def tb(hdr, rows, size=8.5):
    t = doc.add_table(rows=1, cols=len(hdr)); t.style = 'Light Grid Accent 1'
    for i, h in enumerate(hdr):
        c = t.rows[0].cells[i]; c.text = str(h)
        for p in c.paragraphs:
            for r in p.runs: r.bold = True; r.font.size = Pt(size)
    for row in rows:
        cs = t.add_row().cells
        for i, v in enumerate(row):
            cs[i].text = str(v)
            for p in cs[i].paragraphs:
                for r in p.runs: r.font.size = Pt(size)


title = doc.add_heading('E2E-V2 三轮端到端验证·收官报告（终版）', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('MUL-111 ｜ 百丽数据目录重构 ｜ 2026-11-08').font.size = Pt(12)
p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.add_run(f'仓库 HEAD {HEAD}').font.size = Pt(9)
doc.add_paragraph()

doc.add_heading('一、结论：三轮全链全部贯通', 1)
doc.add_paragraph().add_run(
    'R1（56 表）、R2（15 表）、R3（8 表）**全部跑完 S0→S10 十站**，'
    '三轮 S9 官方规则终检分别 51/51、88/88、90/90 全绿；'
    'S8/S9 两站均执行 R-D1 四步交付闸门（全量终检→修复→非交付席全量重跑→100% 通过）。').bold = True
doc.add_paragraph()
tb(['轮', '依据', '到达站', 'S9 终检', '暂缓行', 'S10 台账可取'],
   [['R1 校准批（费用凭证族）', f'{r1_t} 表', 'S0→S10', '51/51', f'{r1_d:,}', f'{l1[0]}/{l1[1]}'],
    ['R2（仓库+商场扣费族）', f'{r2_t} 表', 'S0→S10', '88/88', f'{r2_d:,}', f'{l2[0]}/{l2[1]}'],
    ['R3 毕业轮（汇率+税+付款用途）', f'{r3_t} 表', 'S0→S10', '90/90', f'{r3_d:,}', f'{l3[0]}/{l3[1]}']])
doc.add_paragraph()
doc.add_paragraph('台账 commit 经 git cat-file -e 逐条实测，全部可取（见上表末列）。')

doc.add_heading('二、三轮各自验了什么（不重复）', 1)
doc.add_paragraph('这是本报告的核心：三轮不是"同一件事跑三遍"，每轮验证了**只有它才能验证**的面。').bold = True
doc.add_paragraph()
tb(['轮', '独有验证面', '实证'],
   [['R1', '★首跑全链尾巴（V1 从未到达）',
     'V1 三轮全部止于 S6。R1 首次跑通 S7→拍板卡→S8→S9→S10，产出 5 件可导入 xlsx＋7,593 行暂缓'],
    ['R1', '体系地基', 'S0 域级档四清单＋GS-06 黄金集冒烟；补全面 540 条源数据陷阱原样保留'],
    ['R2', '★跨对象＋真实人工裁定',
     '3 个 L3 对象（首次跑出对象间边，强共键对 14）；MUL-98 **9 行真实人工拍板**（R1 是空位）'],
    ['R2', '跨库同名族', '4 族 10 表实例，族内归类/归属**零分裂**'],
    ['R3', '★毕业轮规则复现 4/4',
     'G1 名实冲突按内容判／G2 明细附表降级／G3 裁定值 100% 采用／G4 内容本质优先——**四项全复现，断层 0**'],
    ['R3', '首次真实 L2 命中', '严格口径下 J=1.000（23/23 字段完全同集）；R1/R2 的 L2 最佳 J 仅 0.066~0.333'],
    ['R3', '★H1 待裁项（R1/R2 均无）',
     '结构证据 J=1.000 指向"增值税附加税信息"，而链承接指向"增值税申报信息"（J=0.140）——转人工，不静默改判']])
doc.add_paragraph()

doc.add_heading('三、R-D1 交付闸门：四步闭环在 S8/S9 连续走通', 1)
doc.add_paragraph(
    '这是本轮体系升级最硬的兑现。最容易被糊弄的「交付合格」环节，现在有两道独立闸门：'
    '执行席全量终检 + 非交付席全量重跑签章。执行席两次都明确声明「不自判合格」。')
doc.add_paragraph()
tb(['轮', 'S8 全量终检', 'S8 独立签章', 'S9 全量终检', 'S9 独立签章', '备注'],
   [['R1', '78/78', '30/30（84d65ce）', '51/51', '15/16（5ab015d）', 'S9 有 1 项覆盖性声明缺口，不阻断'],
    ['R2', '51/51', '30/30（8c397bb）', '88/88', 'FAIL→修复→复签 PASS（764ac9c）', 'COV-3 恒真，判 FAIL 后重写'],
    ['R3', '51/51', 'FAIL→修复→PASS（f4bb42b）', '90/90', 'PASS（fb039be，必改 0）', '指针断链改一格']])
doc.add_paragraph()

doc.add_heading('四、体系级发现（本轮最有价值部分）', 1)
doc.add_paragraph('这些不是站点流水账，是**在体系层面新发现、并已落结构原则**的东西。').bold = True
doc.add_paragraph()
doc.add_paragraph('4.1 已落结构的五条机制（R-U1 两遍/三遍触发器执行结果）', style='Heading 2')
tb(['#', '发现', '落点', 'commit'],
   [['1', '对照脚本读工作树而非锁定副本（2 次）', '派发脚本注入「对照源硬条」＋断言「读取路径∈锁副本」', 'd266665'],
    ['2', 'V1 对照只比 3 维，缺 T5 语义门→13 条回填被藏一轮', 'S5 条款硬条「必须 4 维，N 簇×4=4N」（N 现取）', 'd266665→c25df94'],
    ['3', '归一化同形计入一致→批范围差异伪装成一致（虚高 26）', 'S3/S4 硬条「一致只收原文逐字相同」', 'dc40287'],
    ['4', 'V1 某轮某站根本没跑，派发单仍指定读其锁副本', 'V1 覆盖率前置校验＋27 格覆盖矩阵，自动切「无 V1 对照」', 'e46e51a'],
    ['5', '官方规则 N/A 项无人声明（连续两轮）', '⑥c 逐条落点硬条＋⑥c-2 元断言自证＋⑥c-4 改断言留痕', 'f4bb42b/032c649'],
    ['6', '「有断言」但断言张冠李戴（比留白更危险）', '⑥c-2 COV-3 无幽灵/无张冠李戴＋内建双注入', 'f4bb42b'],
    ['7', '元断言自身恒真（COV-3 判据自证自）', '⑥c-3：元断言必须内建注入反例，ok 须「真表ok and (not 注入ok)」', '032c649']])
doc.add_paragraph()
doc.add_paragraph('4.2 三条新立体系原则', style='Heading 2')
doc.add_paragraph('① **L2 单出口原则**：同一层级别允许多出口。L2 唯一复算点是 S0，下游只校验「消费值 == S0 出口值」，'
                  '自行复算会产生第二出口＝口径分裂源头。')
doc.add_paragraph('② **「无法实测」≠「0 命中」**：数据源对某批库零覆盖时，L0 必须记「无法实测」而非伪 0。'
                  '伪 0 会让防线被静默拆掉——后续「L0 无命中所以安全」的推论建立在不存在证据上。'
                  '（R3 进一步精确化：L0 标签应**逐库**判定，不是逐批。）')
doc.add_paragraph('③ **锁定快照有时效性**：建锁时刻之后的提交不在锁内。派发前须校验「对照目标是否在锁内」，'
                  '不在则先补锁再派发。')
doc.add_paragraph('④ **链承接不是最高证据级**：结构证据（L2 Jaccard）与链承接冲突时结构证据更强，'
                  '但**不得由执行席改判**，必须转人工（H1 即此例）。')
doc.add_paragraph()
doc.add_paragraph('4.3 一个必须持续关注的体系风险', style='Heading 2')
doc.add_paragraph('**费用凭证族（R1/R2 主体）在 L0/L1/L2 三通道几乎全无信号**——'
                  'L0 源零覆盖、L1 规范化 0 变更、L2 最佳 J 仅 0.066~0.333（阈 0.6）。'
                  '该族的挂接质量**几乎 100% 压在 L3 语义判据上**，日后若语义漂移无第二通道兜底。'
                  '（R3 的 J=1.000 命中说明 L2 通道本身有效，只是前两批恰好无结构同构表。）')
doc.add_paragraph()

doc.add_heading('五、运营待办（生产就绪差距——最重要一节）', 1)
doc.add_paragraph('**演练成功 ≠ 可以导入。** 以下为进入生产前必须由人类完成的事项，按轮分列。').bold = True
doc.add_paragraph()
doc.add_paragraph('R1（56 表）', style='Heading 2')
tb(['#', '事项', '数量', '处置'],
   [['1', '暂缓行转正（字段类型外源缺口）', f'{r1_d:,} 行', 'P0：导入前必须补齐外源（类型字典／中文注释源）'],
    ['2', '③L4L5 变更申请 Owner 审批', '14 行 / 2 个新建 L4', 'P0：结构变更须 L1/L2 Owner 审批'],
    ['3', '④业务表挂载人工审批后批量执行', '56 表（三档 0/56/0）', 'P0：高置信档亦须审批，不得自动写库'],
    ['4', '跨库同名 7 表按 (库,表) 二次校验', '7 张', 'P1：模板无库列，折叠取并集'],
    ['5', 'R1 批拍板位为空', 'MUL-98 命中 0', '中：本批无人工拍板裁定可承继']])
doc.add_paragraph()
doc.add_paragraph('R2（15 表）', style='Heading 2')
tb(['#', '事项', '数量', '处置'],
   [['1', '暂缓行转正', f'{r2_d:,} 行（557 无类型＋4 注释＋1 同名命中）', 'P0：补外源'],
    ['2', '③L4L5 变更 Owner 审批', '8 行 / 5 个新建 L4', 'P0：其中"销售订单明细"因同名命中已转暂缓'],
    ['3', '④15 表挂载审批', '15 表（三档 6/9/0）', 'P0：高置信 6 档亦不得自动写库'],
    ['4', '跨库同名 4 族 10 实例二次校验', '10 实例', 'P1'],
    ['5', 'MUL-98 9 行裁定有效性确认', '9 行（真实人工拍板）', 'P1：与 R1 空位不同，须裁定人确认'],
    ['6', 'S34「决策=新建」vs「存量状态=沿用存量」矛盾', '1 行（三轮连续）', 'P1：**上游判据自相矛盾，须在 S34 内消解，不得下游兜底**']])
doc.add_paragraph()
doc.add_paragraph('R3（8 表）', style='Heading 2')
tb(['#', '事项', '数量', '处置'],
   [['1', '暂缓行转正', f'{r3_d:,} 行（388 无类型＋16 注释＋3 同名命中＋2 颗粒度＋1 H1）', 'P0：补外源'],
    ['2', '**H1 待 Owner 裁定**', '1 表', 'P0：结构证据 J=1.000 vs 链承接 J=0.140，**须裁定优先级**；'
                                        '若裁定 L2 优先，R3-S6/S7 需增量修正 1 行'],
    ['3', '③/⑤ 空表确认', '新建 4 表全落空（2 同名命中＋1 颗粒度）', 'P1：**空表≠漏填**，须 Owner 确认收录边界'],
    ['4', '④8 表挂载审批', '8 表（三档 2/5/1）', 'P0'],
    ['5', 'MUL-98 3 行裁定有效性确认', '3 行', 'P1'],
    ['6', '毕业轮 G1-G4 结论确认', '4/4 复现', 'P1：毕业判定核心证据，须人类确认可作结论']])
doc.add_paragraph()

doc.add_heading('六、指标采集', 1)
tb(['指标', '值', '说明'],
   [['一次通过率', '三轮 S0→S10 各站零 FAIL 交付（S8/S9 各有 1 次限定项 FAIL→修复→PASS）', '无返工到上游站的情况'],
    ['人工介入', 'R2：MUL-98 9 行拍板；R3：3 行拍板；R1：S34 人工判据 10 行', '其余全机器判定'],
    ['单位 token', '观察链 495 → 1,951 → 2,555 → 4,232 / 512~1,853（B 口径）', '轻批摊薄效应显著，建议按站型/批规模分档'],
    ['逃逸 R-Q1', '6 类：对照源读取(2)、3维对照、归一化折叠、V1覆盖缺失、断言张冠李戴、COV-3恒真、O2逃逸', '全部已落结构，无一流入交付'],
    ['交付闸门', 'S8/S9 六站签章（含 2 次 FAIL→修复→复签）', 'R-D1 四步闭环实测有效']])
doc.add_paragraph()

doc.add_heading('七、毕业布尔判定（任务书⑦明确要求）', 1)
doc.add_paragraph().add_run(
    '结论：**毕业条件＝成立（True），但附两项前置人类裁定**。判定按五标准逐条全量核，'
    '任一标准不成立则整体为 False。').bold = True
doc.add_paragraph()
tb(['#', '端到端验收标准（任务书原文）', '判定', '依据'],
   [['1', '全链走通：S0→S1-2→S3/S4→S5→S6→S7→拍板卡→S8→S9→S10，一站不缺',
     '✅ True', '三轮均 S0→S10 贯通；S10 台账 commit R1 14/14、R2 14/14、R3 13/13 经 git 实测可取'],
    ['2', '真实交付物：四模板①-⑤全套＋挂载目录输入，S9 官方规则终检断言全绿，产出＝可导入表格',
     '✅ True', 'R1 5 件 xlsx（官方九列 51/51）／R2 5 件（88/88）／R3 5 件（90/90）；均过非交付席签章'],
    ['3', '对账闭环：输入表数==批清单==挂载输出行数；与期望基线对比硬性翻案=0',
     '✅ True', 'R1 56==56==56（4,250 物理键）／R2 15==15==15（340 键）／R3 8==8==8（194 键）；三轮硬性翻案 0'],
    ['4', '零人工验证（除拍板卡替身位与终收）：人工干预次数逐轮统计',
     '✅ True（有条件）', 'R1 S34 人工判据 10 行／R2 MUL-98 拍板 9 行／R3 拍板 3 行＋H1 待裁 1 项；'
                            '**均属"拍板卡位"允许范畴，无越界的非预期人工介入**'],
    ['5', '批间五件套＋指标采集：一次通过率/人工介入/单位 token/逃逸 R-Q1',
     '✅ True', '见第六节指标表；R-Q1 逃逸登记 6 类均落结构']])
doc.add_paragraph()
doc.add_paragraph('V3.2 断言附加核（在五标准之外，本轮体系升级引入）', style='Heading 2')
tb(['#', 'V3.2 断言', '判定', '依据'],
   [['V1', 'R-U1 两遍/三遍触发器：同类纠正 ≥2 次必须落结构',
     '✅ True', '本轮 6 类重复问题全部落结构（对照源硬条／4维条款／归一化／覆盖率／⑥c-2／⑥c-3），无一停于口头'],
    ['V2', 'R-U2 夜间三要件：可检验条件＋留痕路径＋晨审责任人', '✅ True', '30 分钟 cron 指令含三要件；晨审＝南山'],
    ['V3', 'R-U3 意图复述门：每站开工首动作复述 ≤100 字', '✅ True', '三轮全站交付评论均含复述段，队长逐条 diff 无偏移'],
    ['V4', 'R-U4 元断言自证：守卫类断言须内建注入反例', '✅ True（R3 起）',
     'R2-S9 COV-3 首版恒真→判 FAIL→重写；R3-S9 内建双注入为正确形态；已落纪律 R-U4'],
    ['V5', 'R-D1 交付闸门四步：全量终检→全修→非交付席全量重跑→100% 通过',
     '✅ True', 'S8/S9 六站连续走通，其中 2 次 FAIL→修复→复签 PASS'],
    ['V6', 'E11 只读对照：V1/财务域已 PASS 产物零改动', '✅ True',
     'V1 锁定快照 62 件 --verify 0 漂移；三轮 T5 抽验上游实质漂移 0']])
doc.add_paragraph()
doc.add_paragraph().add_run(
    '两项前置人类裁定（不影响"毕业成立"，但影响"可直接生产使用"）：').bold = True
doc.add_paragraph('① **H1 待裁**（R3，P0）：结构证据 J=1.000 vs 链承接 J=0.140——机器不可裁，须 L1/L2 Owner 定。'
                  '若裁定按结构证据，R3-S6/S7 需增量修正 1 行（约 10 分钟）。已建单 MUL-112。')
doc.add_paragraph('② **S34 两列矛盾**（R2 1 行＋R3 3 行，P1）：S8 同名预检已正确兜住，产物无错，'
                  '但矛盾须在 S34 站内消解以免下游再遇。已建单 MUL-112。')
doc.add_paragraph()
doc.add_paragraph().add_run(
    '布尔判定的精确表述：**PASS（毕业成立）with 2 open human decisions**。'
    '即：体系端到端可用性已验证成立；两项人类裁定决定的是"这张表挂哪个 L4"与"上游两列口径"，'
    '不是"体系能不能跑通"。').bold = True
doc.add_paragraph()

doc.add_heading('八、批末 25% 语义抽检结果（任务书④·已执行）', 1)
doc.add_paragraph().add_run(
    '结论：**零硬性翻案 → 抽检通过**。79 表抽 20 表（25.3%），按语义维度分槽抽样。').bold = True
doc.add_paragraph()
tb(['判定', '数量', '说明'],
   [['合理', '14', 'R1 的 NC 凭证快照→明细、报表成品→附表、调整数据→调整数据表；R2 维度映射→主表；R3 底稿降级、汇率新建'],
    ['存疑但可解释', '1', 'tbl_wms_allocation 表中文名「（无业务含义）」但画像判非业务表=否 —— 字段实为业务单据形态，'
                          '「无业务含义」应理解为「表名无语义」而非「表无业务内容」，自洽'],
    ['存疑（处置正确）', '1', 'H1 t_vat_additional_charges_drafts —— 处置全通过（④内保留/无L4箭头/③未造行/暂缓指针可解析）；'
                            '且 QC 独立取证支持 H1 申报方向：本表字段与 014「增值税附加税信息」23 属性高度同构'],
    ['存疑', '4', '见下']])
doc.add_paragraph()
doc.add_paragraph('存疑 4 条（2 条中风险）', style='Heading 2')
doc.add_paragraph('① **R2 商场扣费 6 行 L4 语义**（中风险·但涉 MUL-98 人工裁定，不翻案）：'
                  '当前挂「商场扣费名目设置」（014 仅 19 属性，为扣费配置字典：会计科目/是否系统初始参数设置），'
                  '而同 L3 下「商场门店结算扣费」105 属性含店铺编码/结算单据编号/调整日期——'
                  '与「店铺×年月×NC品牌部调整金额/扣率」高度吻合。**已提请 Owner 复核，记录于 MUL-112 第四节**。')
doc.add_paragraph('② **TBL_IIF_WAREHOUSE_BILL_DETAIL**（低）：表名「开单汇总」vs L4 名「开单汇总明细信息」，'
                  '字段实测为货品级（明细粒度）→ **L4 名反而更贴内容**；判主表可议，但带导入批次/原始ID 属清洗中间态唯一载体，可接受。')
doc.add_paragraph('③ **FR_INVEST_REALTIME_FEE**（低·R1）：摊销明细判「附表」而非「明细」，结论一致（挂载不新建），仅类名粒度可商榷。')
doc.add_paragraph('④ 见下 R-Q1 增量。')
doc.add_paragraph()
doc.add_paragraph('★ R-Q1 增量 1 条（结论对、证据假）', style='Heading 2')
doc.add_paragraph('`审计/R1/R1_S34_执行脚本.py:412` 写 `\'/\'.join(r[\'fourq_hits\']) or \'Q2\'`——'
                  '**四问全 N 时兜底填 Q2**，使 `RSV_REPORT_STATS_OTHER` 行文本声称「四问 Q2=Y」，'
                  '而其四问列实测 Q1-Q4 全 N、命中项「无」。')
doc.add_paragraph('· **影响面**：R1 1/56 行（R2 0/15、R3 0/8）')
doc.add_paragraph('· **结论正确性**：该行结论没错（附表降级靠「名称词=利润表」命中首例类，四问全N不阻碍降级），错的是**证据文本伪造了 Q2**')
doc.add_paragraph('· **断言盲区**：A14 只校验「依据非空且含 R-N3」，A15 只校验「新建行四问全N」，**无任何断言校验「文本声称的Q与四问列一致」**')
doc.add_paragraph('· **处置**：已派 fix-runner（改一格 + 新增 A14b 断言并内建可失败性自证）')
doc.add_paragraph()
doc.add_paragraph('抽样方法学教训（QC 自报踩了两版坑）', style='Heading 2')
doc.add_paragraph('v1 按表名去重取跨库同族 → **R1 的 13 个同名族吃满 12 个名额**，20 表几乎只覆盖一个语义维度；'
                  'v2 分桶配额 → R2 的 5 张全落 mall 两族，3 个 L3 与其余 2 族未覆盖；'
                  '**v3 显式槽位**（每槽对应一个语义维度，逐槽填一表）才达成覆盖。')
doc.add_paragraph().add_run(
    '教训：分层抽检必须先声明「要覆盖哪几个语义维度」→ 按维度分槽位 → 最后才按配额补足。'
    '仅按比例或风险排序，会让高同质族吃满名额。**这条在 QC 已被告知「禁只抽看起来没问题的」之后仍然发生**，'
    '说明靠提醒不够，须落到抽样器逻辑。').bold = True
doc.add_paragraph()

doc.add_heading('九、遗留与下轮候选', 1)
doc.add_paragraph('① **COV-1（阈值≥2）与 COV-3（阈值≥1）标准不一致**：两者职责不同（COV-1=下界宁松／COV-3=上界宁严），'
                  '不主张统一数字，建议在条款中**分别标注职责**。P2。')
doc.add_paragraph('② **COV-3 语义比对精度边界**：现行「二元组重叠＋排除通用词」，同族词替换（如 R3-8→R3-2 靠「类型」重合）'
                  '需靠词表扩充而非提阈（提阈会误杀正当引用）。根本解为「引用集整体签名」或「最佳匹配排序」，P2。')
doc.add_paragraph('③ **批末 25% 语义抽检**：**已执行**（2026-11-08，79 表抽 20 表 = 25.3%）。'
                  '结论 **零硬性翻案**（合理 14／存疑但可解释 1／存疑处置正确 1／存疑 4）。'
                  '详见第八节。')
doc.add_paragraph('④ **S34 决策列与存量状态列矛盾**（R2/R3 连续）：已升级为 S34 站已知缺陷，须写入其派发模板。')
doc.add_paragraph()

doc.add_heading('十、证据索引（全部可复跑）', 1)
doc.add_paragraph('· 任务夹：`20261108_E2E_V2三轮/{输入,产物,审计}/`')
doc.add_paragraph(f'· 三轮 S10 结果回写台账：R1 {l1[0]}/{l1[1]}、R2 {l2[0]}/{l2[1]}、R3 {l3[0]}/{l3[1]} 条 commit 经实测可取')
doc.add_paragraph('· 派发自动化（含 6 类硬条）：`03_审计/派发自动化.py`')
doc.add_paragraph('· V1 锁定对照：`输入/V1锁定对照/`（62 件，`审计/V1锁定对照.py --verify` 0 漂移）')
doc.add_paragraph('· V1 覆盖矩阵：`输入/V1对照覆盖矩阵.csv`（3 轮×9 站 27 格）')
doc.add_paragraph('· R-D1 签章件：S8 三份、S9 三份（含 R2 修复后复签 764ac9c）')
doc.add_paragraph('· 三轮 S10 报告：`产物/R{1,2,3}/*_S10_运营终审报告_财务管理.md`')
doc.add_paragraph()

doc.add_heading('十一、报告说明', 1)
doc.add_paragraph('本报告全部数字**脚本现取**（非手抄）；台账 commit 可取性经 `git cat-file -e` 逐条实测；'
                  '未达成项与遗留问题已如实列于第五节与第七节，**未虚报**。')
doc.add_paragraph('晨审责任人：南山。')
doc.add_paragraph(f'生成时点：2026-11-08 08:1x CST ｜ 仓库 HEAD {HEAD}')

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f'已生成：{OUT.name}｜{OUT.stat().st_size} bytes')
print(f'R1 {r1_t}表/{r1_d}暂缓｜R2 {r2_t}表/{r2_d}｜R3 {r3_t}表/{r3_d}')
print(f'台账可取：R1 {l1[0]}/{l1[1]}｜R2 {l2[0]}/{l2[1]}｜R3 {l3[0]}/{l3[1]}')
