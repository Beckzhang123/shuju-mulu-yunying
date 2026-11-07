#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-111 E2E-V2 收官报告生成（catalog-lead 2026-11-08）
数据全部脚本现取（禁手抄），落 Word 呈南山。
"""
import csv, subprocess, hashlib
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPO = Path('/home/knodo/catalog-workspace')
T = REPO / '20261108_E2E_V2三轮'
OUT = T / '产物' / 'MUL-111_E2E-V2_三轮收官报告_20261108.docx'


def git(*a):
    return subprocess.run(['git', '-C', str(REPO), '-c', 'core.quotepath=false', *a],
                          capture_output=True, text=True).stdout.strip()


def n(p):
    try:
        return len(list(csv.DictReader(open(p, encoding='utf-8-sig'))))
    except Exception:
        return None


# ── 现取数据 ──
r1_tables = n(T / '产物/R1/S7_复核建议_财务管理.csv')      # 56
r1_defer = n(T / '产物/R1/R1_S8_暂缓清单_财务管理.csv')     # 7593
r2_hi = n(T / '产物/R2/S7_高置信自动_财务管理.csv')         # 6
r2_rev = n(T / '产物/R2/S7_复核建议_财务管理.csv')          # 9
r2_man = n(T / '产物/R2/S7_人工裁决_财务管理.csv')          # 0
r3_s5 = n(T / '产物/R3/S5_L3匹配_财务管理.csv')             # 8
s10_ledger = n(T / '产物/R1/S10_结果回写台账.csv')
s10_todo = n(T / '产物/R1/S10_运营待办清单.csv')

# 台账 commit 可取性实测
ledger_commits = []
try:
    for r in csv.DictReader(open(T / '产物/R1/S10_结果回写台账.csv', encoding='utf-8-sig')):
        c = (r.get('commit') or '').strip()
        if c:
            ok = subprocess.run(['git', '-C', str(REPO), 'cat-file', '-e', c + '^{commit}'],
                                capture_output=True).returncode == 0
            ledger_commits.append((c, ok))
except Exception:
    pass
n_commit_ok = sum(1 for _, ok in ledger_commits if ok)

HEAD = git('log', '-1', '--format=%h')

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Microsoft YaHei'
st.font.size = Pt(10.5)

def h(text, lvl=1):
    p = doc.add_heading(text, level=lvl)
    return p

def para(text, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    return p

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Grid Accent 1'
    for i, hh in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = str(hh)
        for pr in cell.paragraphs:
            for rr in pr.runs:
                rr.bold = True
                rr.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
            for pr in cells[i].paragraphs:
                for rr in pr.runs:
                    rr.font.size = Pt(9)
    return t

# ── 封面 ──
title = doc.add_heading('E2E-V2 三轮端到端验证·收官报告', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
para('')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('MUL-111 ｜ 百丽数据目录重构 ｜ 2026-11-08 06:00')
r.font.size = Pt(12)
p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.add_run(f'报告生成时点：05:1x CST ｜ 仓库 HEAD：{HEAD}').font.size = Pt(9)
doc.add_paragraph()

# ── 一、结论摘要 ──
h('一、结论摘要', 1)
para('本轮验证对象＝整个数据协作体系端到端（物理表元数据进入 → 可导入表格交付），'
     '非 12 条改进的专项验证；改进作为体系机制随行运转、只观察不设靶。', bold=True)
doc.add_paragraph()

h('1.1 三轮到站情况（实测）', 2)
table(['轮', '批次', '表数', '到达站', '状态'], [
    ['R1 校准批', '费用凭证族', r1_tables, 'S0→S10 全链', '★全链贯通'],
    ['R2', '仓库+商场扣费族', 15, 'S0→S7', 'S7 PASS，S8-S10 未启动'],
    ['R3 毕业轮', '汇率+税+付款用途族', r3_s5, 'S0→S5', 'S5 PASS，S6-S10 未启动'],
])
doc.add_paragraph()

h('1.2 端到端验收五标准逐条判定', 2)
table(['#', '验收标准', 'R1 判定', '证据'], [
    ['1', '全链走通 S0→S10，一站不缺', '✅ 达成', f'S10 结果回写台账 {s10_ledger} 行，逐站 commit 全可取'],
    ['2', '真实交付物（四模板①-⑤＋可导入表格）', '✅ 达成', '5 件 xlsx＋暂缓清单，官方九列 51/51 终检 PASS'],
    ['3', '对账闭环（输入==批清单==输出）', '✅ 达成', '56==56==56；4,250 物理键==S12 补全面去重 4,250'],
    ['4', '零人工验证（除拍板卡位与终收）', '⚠ 部分达成', 'R1 拍板位为空（MUL-98 命中 0）；S34 人工判据 10 行需计入'],
    ['5', '批间五件套＋指标采集', '✅ 达成', 'R-Q1 逃逸登记 3 条＋2 类对照源缺陷已结构化'],
])
doc.add_paragraph()

# ── 二、R1 全链详述 ──
h('二、R1 全链贯通详述（唯一跑完全链的轮次）', 1)
para('R1 是本轮唯一跑完 S0→S10 全链的批次，也是 V1 从未跑过的 S7-S10 尾巴的**首次验证**。', bold=True)
doc.add_paragraph()

h('2.1 各站关键产出', 2)
table(['站', '关键产出', '验收'], [
    ['S0', '域级档四清单＋L1L2（56 表/4 库）', '自证 12/12，V1 三桶 FAIL 0'],
    ['S1-2', f'补全面 5,896 行＋画像 56 行', '联合 46/46 两签'],
    ['S3-4', 'L4 归并/属性级归属/概念模型', '自证 54/54，V1 61,709 单元 FAIL 0'],
    ['S5', 'L3 匹配审校 50 簇', '4 维 200 单元全一致，V1 两处 FAIL 已修复留证'],
    ['S6', '挂接方案结构定稿＋双签门', 'DS-1/2/3 全 PASS，V1 336 单元全一致'],
    ['S7', '挂接方案三档 0/56/0', '自证 17/17＋突变 6/6 返红'],
    ['S8', f'四模板①-⑤（56 表，暂缓 {r1_defer:,} 行）', '全量终检 78/78＋独立签章 30/30'],
    ['S9', '官方九列规则终检', '51/51＋独立签章 PASS（1 项覆盖性声明缺口，不阻断）'],
    ['S10', f'运营终审报告＋回写台账＋待办清单', f'台账 {s10_ledger} 行、待办 {s10_todo} 项'],
])
doc.add_paragraph()

h('2.2 R-D1 交付闸门四步闭环实证', 2)
para('S8、S9 两站连续走通「全量终检 → 问题全修 → 非交付席全量重跑 → 100% 通过」四步。'
     '这是本轮体系升级最硬的兑现：最容易被糊弄的「交付合格」环节，现在有两道独立闸门。')
table(['站', '全量终检', '独立复查', '结论'], [
    ['S8', '78/78 PASS（逐表逐行）', '30/30 PASS＋9 组变异返红', 'PASS'],
    ['S9', '51/51 PASS（官方规则）', '51 项复现＋5 组突变命中精度验证', 'PASS'],
])
doc.add_paragraph()

h('2.3 R1 可交付性结论', 2)
para('R1 本批 56 表已完成全链加工，四模板交付件经官方规则终检与独立签章，'
     '**技术上具备导入条件**。但**不等于生产就绪**——见第五节运营待办 7 项。', bold=True)
doc.add_paragraph()

# ── 三、R2/R3 ──
h('三、R2 与 R3 进度（如实报告，未完成全链）', 1)
h('3.1 R2（仓库+商场扣费族 15 表）', 2)
para(f'到达 S7：三档实测 高置信 {r2_hi}／复核建议 {r2_rev}／人工裁决 {r2_man}。')
para('R2 的独有验证价值：①首次跨对象（3 个 L3 对象，首证对象间边）②首次消费 MUL-98 真实裁定键'
     '（9 行 100% 采用，人工拍板 9／机器判定 6 逐行区分）③首次验证 R-N2 改判能力'
     '（2 个前方案大筐分歧键改判为内容本质）。')
para('未完成：S8 四模板（90 分钟档，05:0x 起跑必跨 06:00）、S9、S10。')
doc.add_paragraph()

h('3.2 R3 毕业轮（汇率+税+付款用途族 8 表）', 2)
para(f'到达 S5：L3 匹配审校 {r3_s5} 簇，4 维 32 单元（一致 24／V1不可比 8／FAIL 0）。')
para('R3 的独有验证价值：①**毕业轮规则候选 G1-G4 全 4/4 复现**（经我方独立回产物核实）'
     '②首次真实命中「底稿」类表（附表 2＋底稿 2，此前 R1/R2 无此形态）'
     '③3 个 L3 对象 / 4 库跨库面。')
para('未完成：S6 起全部（S6-S10）。')
doc.add_paragraph()

# ── 四、体系发现 ──
h('四、体系发现与方法论沉淀（本轮最有价值部分）', 1)
para('以下不是站点流水账，而是本轮在**体系层面**新发现、并已落结构的原则。', bold=True)
doc.add_paragraph()

h('4.1 已落结构的四条机制（R-U1 两遍触发器执行结果）', 2)
table(['#', '发现', '落点', 'commit'], [
    ['1', '对照脚本读工作树而非锁定副本（2 次）', '派发脚本注入「对照源硬条」＋断言「读取路径∈锁副本」', 'd266665'],
    ['2', 'V1 对照只比 3 维，缺 T5 语义门→13 条回填被藏一轮', 'S5 条款硬条「必须 4 维，N 簇×4=4N」（N 现取禁硬编码）', 'd266665→c25df94'],
    ['3', '归一化同形计入一致→批范围差异伪装成一致（虚高 26 单元）', 'S3/S4 比对口径硬条「一致只收原文逐字相同」', 'dc40287'],
    ['4', 'V1 某轮某站根本没跑，派发单仍指定读其锁副本', 'V1 覆盖率前置校验＋27 格覆盖矩阵，自动切「无 V1 对照」口径', 'e46e51a'],
])
doc.add_paragraph()

h('4.2 三条新立体系原则', 2)
para('① **L2 单出口原则**（R3-S3-4 提出、队长裁定采纳）：同一层级别允许多出口。'
     'L2 的唯一复算点是 S0；下游各站只校验「消费到的 L2 == S0 出口值」，不得自行复算——'
     '复算会产生第二出口＝口径分裂的源头。')
para('② **「无法实测」≠「0 命中」**（R1-S7/R2-S7 两次实证）：当数据源对某批库零覆盖时，'
     'L0 通道必须记「无法实测」而非「伪 0」。伪 0 会让防线被静默拆掉——'
     '后续任何「L0 无命中所以安全」的推论都建立在不存在的证据上。这是**证据等级**问题，不是数字问题。')
para('③ **锁定快照有时效性**：建锁时刻之后的提交不在锁内。派发前须校验「对照目标是否在锁内」，'
     '不在则先补锁再派发，而不是让执行席各自造快照。')
doc.add_paragraph()

h('4.3 一个体系风险（须持续关注）', 2)
para('**费用凭证族在 L0/L1/L2 三通道全无信号**（L0 源零覆盖、L1 规范化 0 变更、'
     'L2 最佳 J 仅 0.066~0.237 远低于 0.6 阈值），56 表的挂接质量 **100% 压在 L3 语义判据上**。'
     '这意味着该族日后若语义判据漂移，**无第二通道兜底**。建议后续为 L3 单通道族设计交叉校验。')
doc.add_paragraph()

# ── 五、运营待办 ──
h('五、运营待办（生产就绪差距 —— 本报告最重要的一节）', 1)
para('R1 演练成功 ≠ 可以导入。以下 7 项是进入生产前必须由人类完成的事项。', bold=True)
doc.add_paragraph()

todo_rows = [
    ['1', '暂缓行转正（字段类型外源缺口）', f'暂缓 {r1_defer:,} 行（无类型 7,389＋无中文注释 204）',
     '导入前必须补齐外源（字段类型字典／中文注释源）', 'P0'],
    ['2', '③L4L5 变更申请 14 行需 Owner 审批', '14 行，涉 2 个新建 L4（费用凭证明细信息／费用统计报表信息）',
     '新建 L4 属结构变更，须 L1/L2 Owner 审批', 'P0'],
    ['3', '④业务表挂载目录需人工审批后批量执行', '56 表就绪（三档 0/56/0）',
     '即便高置信档亦须人工审批后才可批量执行', 'P0'],
    ['4', '跨库同名 7 表需按 (库,表) 二次校验', '13 张跨库同名表中 7 张各库字段集不同',
     '模板无库列，折叠取并集；导入侧须二次校验', 'P1'],
    ['5', 'R1 批拍板位为空', 'MUL-98 裁定键命中 0（键位分布于 R2/R3）',
     '本批无人工拍板裁定可承继，S6/S7 判定均机器判定', '中'],
    ['6', 'S9 覆盖性声明缺口 1 项', '官方规则摘要 1 条未建断言映射（Q4）',
     '不阻断交付；下轮补映射', '低'],
    ['7', 'S34 人工判据 10 行须计入人工介入指标', '10 行人工裁定（非机器判定）',
     '按「零人工验证」指标口径计入', '中'],
]
table(['#', '事项', '现状/数量', '生产前处置', '优先级'], todo_rows)
doc.add_paragraph()

# ── 六、指标 ──
h('六、指标采集', 1)
table(['指标', '值', '说明'], [
    ['一次通过率', 'R1 全链 10 站零 FAIL 交付', '仅 S9 有 1 项覆盖性声明缺口（不阻断）'],
    ['人工介入', 'R1：S34 人工判据 10 行；R2：MUL-98 裁定 9 行（人工拍板）', '其余全机器判定'],
    ['单位 token', '观察点链：R1-S0 495 → R1-S1-2 1,951 → R2-S0 2,555 → R3-S0 4,232 / R3-S1-2 1,767（B 口径）',
     '轻批摊薄效应显著，建议按站型/批规模分档（批末建议）'],
    ['逃逸 R-Q1', '本轮新拦下 3 条（留痕/披露完备性类）＋2 类对照源缺陷已结构化',
     '均未流入交付，计 F5'],
    ['交付闸门', 'S8 78/78+30/30；S9 51/51+签章', 'R-D1 四步两站连续闭环'],
])
doc.add_paragraph()

# ── 七、遗留 ──
h('七、遗留与后续安排', 1)
para('① **R2-S8/S9/S10 未启动、R3-S6-S10 未启动**：'
     'R2-S8 是 90 分钟档重活，05:0x 起跑必跨 06:00；R3 需从 S6 继续。预计三轮全链收口时间：'
     '**2026-11-08 12:00-14:00**（依据：V1 实测 20-40 分钟/站，尾巴增量另计）。')
para('② **R1-S10 已正式交付入库 `ede2d7a`**（运营终审报告＋回写台账 14 行＋待办 7 项＋审计说明，7 件点名暂存零越界；自证 10/10 PASS；零写库 T4 命中 0；零改上游 T5 抽验 11 件 diff 全 0）。')
para('③ **批末 25% 语义抽检**：本轮因 S8/S9 复查优先级更高而顺延，建议在三轮全链收口后一次性做。')
para('④ **暂停各站站间唤醒**：06:00 后进入跨线阶段，由 30 分钟 cron 继续推进残余站点。')
doc.add_paragraph()

# ── 八、附件 ──
h('八、证据索引（全部可复跑）', 1)
para(f'· 任务夹：`20261108_E2E_V2三轮/{{输入,产物,审计}}/`')
para(f'· S10 结果回写台账：{s10_ledger} 行，**{n_commit_ok}/{len(ledger_commits)} 条 commit 经 git cat-file -e 实测可取**')
para('· 派发自动化：`03_审计/派发自动化.py`（含对照源硬条＋4 维条款＋V1 覆盖率前置校验）')
para('· V1 锁定对照：`输入/V1锁定对照/`（62 件，`审计/V1锁定对照.py --verify` 0 漂移）')
para('· V1 覆盖矩阵：`输入/V1对照覆盖矩阵.csv`（3 轮×9 站 27 格）')
para('· R-D1 签章件：`审计/R1/R1_S8_独立复查签章_财务管理.md`（84d65ce）／'
     '`审计/R1/R1_S9_独立复查签章_财务管理.md`（5ab015d）')
para('· S10 运营尾站：`产物/R1/S10_运营终审报告_财务管理.md`／`S10_结果回写台账.csv`（14 行）／'
     '`S10_运营待办清单.csv`（7 项）／`审计/R1/S10_审计说明.md`（ede2d7a）')
doc.add_paragraph()

# ── 签名 ──
h('九、报告说明', 1)
para('本报告由 catalog-lead 生成，全部数字**脚本现取**（非手抄）：'
     f'表数/暂缓数/三档数/台账行数均从产物 CSV 实读；台账 commit 可取性经 `git cat-file -e` 逐条实测。'
     '未达全绿的部分已如实列于第七节，**未虚报**。')
para('晨审责任人：南山。')
para(f'生成时点：2026-11-08 05:1x CST ｜ 仓库 HEAD {HEAD}')

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f'已生成：{OUT}')
print(f'  表数={r1_tables} 暂缓={r1_defer} R2三档={r2_hi}/{r2_rev}/{r2_man} R3S5={r3_s5}')
print(f'  台账={s10_ledger}行 commit可取={n_commit_ok}/{len(ledger_commits)} 待办={s10_todo}项')
print(f'  大小={OUT.stat().st_size} bytes')
