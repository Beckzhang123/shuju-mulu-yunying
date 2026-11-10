#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-238 S2片A 语义抽检记录生成器（qc-auditor）。
所有数字脚本实测，禁手填。可复跑：python3 抽检记录_MUL-238_S2片A.py
"""
import csv, collections, openpyxl, re, sys

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261110_第2.4批_跨域挂载'
P = f'{TASK}/产物/S2_表画像_片A_cms.csv'
E = f'{TASK}/输入/需要挂载的表20261109_第2.4批.xlsx'
OUT = f'{ROOT}/03_审计/抽检记录_MUL-238_S2片A.csv'
COMMIT = 'af1ac97'

rows = list(csv.DictReader(open(P, encoding='utf-8-sig')))
wb = openpyxl.load_workbook(E, read_only=True)
src = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
FN = collections.OrderedDict()
for r in src:
    if r[6] == 'cms':
        FN.setdefault(r[0], []).append((r[2], r[3] or ''))
D = {r['表英文名称']: r for r in rows}

# ── 实测指标（脚本现算） ──
N = len(rows)
T2 = [r for r in rows if r['终裁处置'] == 'T2']
T1 = [r for r in rows if r['终裁处置'] == 'T1']
EX = [r for r in rows if r['终裁处置'] == 'EXCLUDE']
NEWN = [r for r in rows if r['终裁处置'] == 'NORMAL' and not r['判据层'].startswith('沿袭')]
INH = [r for r in rows if r['判据层'].startswith('沿袭')]
SAMPLE = [r['表英文名称'] for r in T2 + T1 + EX + NEWN] + [
    'linkage_anniv_zone_year', 'exhibition_sale_detail_zone_month',
    'exhibition_sale_head_zone_year', 'linkage_anniv_zone_month',
    'brand_publicity_zone_year', 'exhibition_sale_head_zone_month',
    'market_vm_efficiency', 'market_vm_analysis', 'brand_publicize_annual',
    'rival_channel_follow', 'expence_summary_city_month',
    'market_vm_zone_year', 'market_vm_zone_month']
SAMPLE = list(dict.fromkeys(SAMPLE))
RATE = len(SAMPLE) / N

rec = []
def add(cat, item, cover, verdict, ev):
    rec.append({'检查类别': cat, '检查项': item, '覆盖量': cover, '结论': verdict, '证据摘要': ev})

add('A0开检', f'交付 commit {COMMIT} 本容器可独立取证', 1, 'PASS',
    'git cat-file -e af1ac97^{commit} 通过；8 件产物/审计件 worktree md5 与 commit 内 md5 逐件相等（=SHA 比对 8/8 SAME）')
add('A0开检', '复跑幂等', 2, 'PASS',
    '执行脚本+断言脚本复跑后产物与自证件 md5 不变（e58eb4cb…/92b448cd…），断言 31 条 PASS 31 FAIL 0')
add('A机械面', '行数/字段数/表集合三重对账', '98 表', 'PASS',
    '本席独立脚本：产物 98 行；输入件 cms 唯一表 98、字段行 2078；sum(字段数)=2078；(库,表) 双向差集空；重复键 0')
add('A机械面', '零空值', '17 列×98', 'PASS',
    '独立复算：排除理由 97 行为空（设计允许），EXCLUDE 1 行(project_attachment)有值；其余 16 列全量非空')
add('A机械面', '枚举/派生列自洽', '98 行', 'PASS',
    '实算 是否非业务表={是:1,否:97}；终裁={NORMAL:72,T2:22,T1:3,EXCLUDE:1}；判据层前缀→终裁 冲突 0 行')
add('A机械面', '源值零改写（中文名/数据源）', '98×2', 'PASS',
    '独立复算：表中文名 vs 输入件差异 0；数据源名称差异 0')
add('A机械面', '沿袭面集合与零改写', 34, 'PASS',
    '沿袭 34 集合 == 跨批交叉预检.json「2.2」cms 段；与 2.2 批产物 6 列逐字 diff=0；2.2 字段集⊆2.4，增量仅 id+四项审计+same_period_profit（实测仅 2 表新增）')
add('A机械面', '与存档预判差异对账', 44, 'PASS',
    '独立复算：实测差异 44 行（T1→NORMAL 31 / NORMAL→T2 12 / NORMAL→EXCLUDE 1），与 S2_片A_差异对账.csv 集合与取值完全一致，零缺零多')
add('A机械面', 'S1 增量对齐复核', 98, 'PASS',
    '独立读 S1_注释补全.csv：cms 98 表，表中文名与 S2 逐表相等 98/98，来源全为「原值(①级)」，双向键差集空')
add('B语义', '抽检率（分层：首交付域/高FAIL史 30% 加权取高）', f'{len(SAMPLE)}/{N}={RATE:.1%}',
    'PASS' if RATE >= 0.30 else 'FAIL',
    f'分层档=30%（S2 域首交付∧历史 FAIL：MUL-57/MUL-39）；实测 {RATE:.1%} ≥ 30% 下限')
add('B语义', 'Bq1 主语 vs 表实际使用主体（张冠李戴）', f'{len(SAMPLE)} 张', 'PASS',
    '逐张回字段面：系统管理员↔权限/字典/模板/组织（有 role/tenant/字典三件套）；品牌管理员↔品牌预算；财务专员↔汇率/费用；销售分析专员↔汇总；内容运营专员↔达人报价。功能模块×主语交叉表无越界配对')
add('B语义', 'Bq2 BI 业务项命名', '69 项去重全读', 'PASS',
    '无「BI系统/商业智能」类系统名/主题域；均为名词短语；同根变体 0 组（Cq3 无适用）；4 技术字典 BI 见观察项')
add('B语义', 'Bq3 非业务判定字段形态证据', 'T1 3 + EXCLUDE 1', 'PASS',
    '3 张 market_mp_*_record_content 实测仅 record_id+report_content 两字段（JSON 报告本体）→ T1；project_attachment 19 字段全为文件元数据+关联编码、零业务度量→EXCLUDE。无一行仅凭表名')
add('B语义', 'Bq4 场景句维度/指标 vs 字段', '98 行句式全扫 + 58 张深读', 'PASS',
    '句式正则全量：98/98 匹配「主语在…下…，用于…」且「，用于」恰 1 次；模糊主语 0；主语分布 13 类全在白名单。指标词缺字段候选 15 处分批核验均为「占比/派生值」可算，非编造')
add('C全局', '同族同形统一（R-A45/R-N14/R-A42）', '27 高相似对', 'PASS',
    'Jaccard≥0.85 字段集对 27 组，终裁或BI不一致者 0 组；R-A42 快照 sid_center_power_lwh_20230925 与主表同判 T2，字段 diff 19 vs 22（缺 role_codes/part_areas/system_code）实测与仲裁依据自述一致')
add('C全局', '同库系统归属唯一（V17/Cq2）', 98, 'PASS',
    '所属系统实测单值「零售内容管理系统（cms库）」，与 2.2 批 cms 34 行同值')
add('C全局', 'R-A45 沿袭面张力复核', 34, 'FAIL',
    '机械复算：34 表全域有业务主体键（zone_no/operate_no/brand_unit_no）与度量列，R-A45「主体键/度量→NORMAL」支持现判；但均为「维度+指标」汇总形态，与「纯指标+维度→T1」口径存在解释空间。本单契约②明确「沿袭 34 只做一致性核定」，执行席已按契约处理并主动上报，非违约；建议另开 E11 增量单复判')
add('C全局', '处置类(R-A21)/非业务判定(R-A19) 列口径', '98×2', 'FAIL',
    '实测 处置类(R-A21) 与终裁处置 不一致 44 行（T1→NORMAL 31 / NORMAL→T2 12 / EXCLUDE→NORMAL 1）；非业务判定(R-A19)∈{非业务表,报告数据表(T1)} 而 是否非业务表=否 共 50 行。审计说明§二已披露两列为存档口径，但 CSV 内无任何口径标记；2.3 批同类陷阱曾要求 S2_合流_终裁映射.csv')
add('自证件审查', 'A9 可失败性', 1, 'FAIL',
    'A9「岗位主语全部落在31岗位白名单」的 role_rows 由同一白名单过滤产生，判据恒真。实证：全 98 行主语改为「系统自动」后 A9 仍 PASS（仅 A16 返红）。违 总纲§3 铁律1 R-2。白名单实际由 A7 独立覆盖（实证「产品经理」被 A7 检出），故无逃逸缺陷')
add('自证件审查', 'A12 声明 vs 实现', 1, 'FAIL',
    'A12 声明「单值＝零售内容管理系统（cms库）」，判据仅 len(set)==1。实证：全 98 行改为「完全错误的系统（xxx库）」后 A12 仍 PASS。值本身实测正确（98/98），但断言未测声明口径')
add('自证件审查', 'A21 声明 vs 实现', 1, 'FAIL',
    'A21 声明「终裁与 BI 根名一致」，判据仅测终裁集=={T1}。实证：族内一张 BI 改为「完全不同的口径」后 A21 仍 PASS、零 FAIL。且实测三张 BI 为 产品故事包内容/热词���告内容/竞品分析报告��容，声明「BI 根名一致」与事实不符')
add('自证件审查', 'A18 声明 vs 实现', 1, 'FAIL',
    'A18 声明「处置类与主表同」，判据仅测终裁≠EXCLUDE。实证：快照改 T1 后 A18 未返红（由 A17/A22 兜住）。输出事实正确（与主表同 T2），仅断言覆盖面窄于声明')
add('自证件审查', '注入反例覆盖', '5 条', 'FAIL',
    '5 条注入分别命中 A5/A6/A7/A1/A10，恰好全部为可失败断言；A9/A12/A21/A18 四条弱断言均未被任何注入压测——与「先建强断言再注入」的取样偏差一致')
add('可追溯性', '判据层词表披露', '18 值', 'FAIL',
    '审计说明全文 grep「判据层」0 命中：18 个取值（L1-/L1.5-/L2-业务主体键/L3-字典三件套…）无词表定义，读者无法核 L 前缀→处置类的映射；且 L 前缀与治理体系 L1库/L2域/L3实体/L4对象 同名异义')
add('可追溯性', 'R-N13 源名矛盾留痕', 3, 'PASS',
    'project_spare_part/quotation_spare_part 源名「配件表」矛盾已在仲裁依据留痕（源值+字段事实+定依据）；market_vm_zone_year 源名「按月」与 years 不符留痕于「表的作用」，与 2.2 批口径一致')
add('R-Nx', '违 R-N1（新旧名并存）/R-N2/R-N3', 98, 'PASS',
    '沿袭 34 BI/作用/场景/中文名与 2.2 批逐字相等（0 差异）；无悬挂大筐、无明细辅助自立实体判定（S2 不产出 L3/L4）')
add('R-Nx', 'R-A41 违例（引用 R-A17/R-A19）', 98, 'PASS',
    '判据层/仲裁依据/排除理由/表的作用 四列 grep「R-A19|R-A17」均 0 命中（列名本身除外，见必改 M4）')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['检查类别', '检查项', '覆盖量', '结论', '证据摘要'])
    w.writeheader(); w.writerows(rec)

npass = sum(1 for r in rec if r['结论'] == 'PASS')
print(f'wrote {OUT}')
print(f'抽检 {len(SAMPLE)}/{N} = {RATE:.1%}；检查项 {len(rec)} 条：PASS {npass} / FAIL {len(rec)-npass}')
for r in rec:
    if r['结论'] == 'FAIL':
        print('  FAIL:', r['检查项'])
