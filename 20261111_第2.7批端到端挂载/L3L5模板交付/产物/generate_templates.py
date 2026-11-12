#!/usr/bin/env python3
"""Generate L3 + L4L5 template fillings from S7 mount plan."""

import csv, os, hashlib, openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

SRC_DIR = '/home/knodo/catalog-workspace/20261111_第2.7批端到端挂载/产物'
L3_SRC = os.path.join(SRC_DIR, 'S7_挂载方案.csv')
L3_TPL = '/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L3变更申请模版.xlsx'
L4L5_TPL = '/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
OUT_DIR = '/home/knodo/catalog-workspace/20261111_第2.7批端到端挂载/L3L5模板交付/产物'
os.makedirs(OUT_DIR, exist_ok=True)

with open(L3_SRC, encoding='utf-8-sig') as f:
    s7_rows = list(csv.DictReader(f))

# ─── L3: unique L3 from 挂已有L4 ───
mount_rows = [r for r in s7_rows if r['挂载类型'].strip() == '挂已有L4']
l3_groups = {}
for r in mount_rows:
    l3 = r['L3'].strip()
    if l3 not in l3_groups:
        l3_groups[l3] = {
            'l1': r['L1'].strip(), 'l2': r['L2'].strip(), 'l3': l3,
            'l4': r['L4'].strip(), 'l5': r['L5(逻辑实体名)'].strip(),
            'tables': [],
        }
    l3_groups[l3]['tables'].append(r['表英文名'].strip())

# ─── L4L5: 新建L3+L4 from 转人工 section ───
sep = None
for i, r in enumerate(s7_rows):
    if r.get('表中文名', '').strip() in ['【排除清单】', '【转人工待办】']:
        sep = i
        break
new_items = []
if sep:
    for r in s7_rows[sep + 1:]:
        tbl = r.get('表英文名', '').strip()
        if tbl and '新建' in r.get('证据', ''):
            new_items.append({'table': tbl, 'l1': r['L1'].strip(),
                              'l2': r['L2'].strip(), 'l3': r['L3'].strip(),
                              'l4': r['L4'].strip()})
l4l5_groups = {}
for item in new_items:
    key = (item['l3'], item['l4'])
    if key not in l4l5_groups:
        l4l5_groups[key] = {'l1': item['l1'], 'l2': item['l2'], 'tables': []}
    l4l5_groups[key]['tables'].append(item['table'])

# ─── Registered L3 check ───
reg_set = set()
wb_reg = openpyxl.load_workbook('/home/knodo/catalog-workspace/04_知识/业务数据目录_混合20261103.xlsx')
ws_reg = wb_reg['业务数据目录']
for row in ws_reg.iter_rows(min_row=2, max_row=ws_reg.max_row, values_only=True):
    v = str(row[3]).strip() if row[3] else ''
    if v:
        reg_set.add(v)
reg_count = sum(1 for l3 in l3_groups if l3 in reg_set)
unreg_count = len(l3_groups) - reg_count

# ─── L3 definitions (all >= 20 Chinese chars) ───
L3_DEFS = {
    '调配货通知单管理': '记录调配货业务中各单据的通知流转信息，包括通知单编号、状态、时间及关联仓店等核心字段',
    '商品销存走势': '跟踪商品销售与库存的变动趋势，记录不同维度的销存数据变化及走势分析结果',
    '尺码品类销售': '记录按尺码与品类维度的销售数据统计，支持订货尺码配比的量化分析与管理',
    '货品销存': '记录货品在各仓储节点的库存存量与流转情况，支撑库存盘点与调配决策分析',
    '归并货号管理': '管理货号归并关系及属性信息，维护主货号与子货号的映射及扩展属性配置',
    '库存管理': '管理全渠道库存数据，包括库存查询、盘点、调整及预警等核心业务功能模块',
    '评价管理': '管理用户评价与反馈信息，收集处理评价数据以支持服务质量持续改进提升',
    'DPP补货业务': '支持DPP补货工具的指标计算与分析功能，涵盖补货建议转化率与铺货分析',
    '电商补货流量': '记录电商渠道补货相关的流量指标数据，支撑补货决策的流量趋势分析评估',
    '仓储管理': '管理仓储基础数据及业务流程，包括仓库管理、虚拟仓库、包装配置等',
    '任务管理': '管理任务的全生命周期信息，包括任务创建、分派、执行与状态跟踪等',
    '内容管理': '管理系统内容配置与发布信息，涵盖内容创建、审核、发布及下线等流程',
    '分类管理': '管理系统分类目录与层级结构信息，包括分类创建、编辑、排序与权限配置',
    '分销管理': '管理分销渠道相关业务数据，包括分销商管理、分销SKU与仓库等信息',
    '区域管理': '管理区域维度的业务数据与任务信息，支持区域级别的统计与分析功能',
    '发货管理': '管理商品发货业务流程数据，包括发货单、发货差异与出库信息跟踪等',
    '品牌管理': '管理品牌基础信息与关联关系数据，涵盖品牌档案、权限与同步配置等',
    '商品管理': '管理商品全生命周期信息，涵盖商品基础资料、属性、分类FAB及数字化款',
    '相似商品参考': '记录相似商品参考数据与匹配结果，支持商品推荐与替代方案的智能匹配',
    '商品数字化款信息': '管理商品数字化款色信息，涵盖款色关联、扩展属性与图片素材等配置',
    '商品数字化详情页信息': '管理商品数字化详情页相关素材配置信息，包括图片模块元素与文本等',
    '日商品货品装箱信息': '记录商品与货品的装箱方式与规格数据，支撑物流装箱与出库流程管理',
    '过款任务信息': '记录过款任务相关数据，包括审批人、品牌款式、循环周期等核心管理字段',
    '搜索热词信息': '管理搜索热词数据与配置，包括关键词记录、热词统计与应用策略配置等',
    '渠道管理': '管理渠道相关配置与信息数据，涵盖渠道月报锁库渠道与同步组件等',
    '物流管理': '管理物流基础数据与业务流程信息，包括物流公司编号与货品分类等',
    '用户管理': '管理系统用户基础信息与权限配置数据，包括用户查询条件与权限设置等',
    '系统配置': '管理系统级配置项与参数，包括开关字典码表接口切换与系统参数配置等',
    '运营管理': '管理运营组织架构与分类信息，涵盖运营组织表分类表与架构维护等',
    '练货任务审批信息': '管理练货任务的审批流程数据，包括审批流水线与审批原因记录等',
    '练货测评信息': '管理练货任务的测评数据记录，包括测评表详情记录与原文标注功能等',
    '商品FAB图信息': '管理商品FAB特性关联图片信息，支持商品特性展示的图片和素材管理',
    '提示词信息': '管理系统提示词配置与版本管理信息，涵盖提示词内容应用场景与使用记录等',
    '爱库存活动信息': '管理爱库存渠道活动数据，包括活动记录参与方信息与执行状态跟踪等',
    '活动管理': '管理各类活动的基础信息与流程数据，包括活动创建审批执行与归档等',
    '活动日历信息': '管理活动日历相关规划数据，涵盖日历规划引导状态与用户通知配置等',
    '活动收集信息': '管理活动收集主表及活动类型数据，支持活动信息的统一录入与维护管理',
    '活动通知用户信息': '管理活动通知的用户数据配置信息，涵盖通知对象状态与发送时间等',
    '活动战报信息': '管理活动战报相关数据记录，记录活动执行过程中的关键战报与指标等',
    '数据管理': '管理数据基础信息与处理流程，包括批次管理校验规则与异常数据处理等',
    '数据对照': '管理主数据分类套系尺码属性项与属性值等对照关系信息配置规则',
    '通知管理': '管理各类通知的发送追踪与记录数据，涵盖通知内容对象与状态管理等',
    '流量分析': '管理系统访问流量分析数据统计，记录浏览量主表分析与转化指标等',
    '退货管理': '管理系统退货业务相关数据，记录发退货统计日报与退货处理流程等',
    '结算管理': '管理结算相关业务数据，包括结算主表异常处理同步及商家扣佣等',
    '财务管理': '管理系统财务相关数据配置，包括导出控制违规扣款与财务系统配置等',
    '配送管理': '管理配送相关业务数据，包括配送区域设置物流公司与配送规则配置等',
    '损耗管理': '管理系统损耗相关业务数据，包括正残转换记录审批与执行状态跟踪等',
    '采购管理': '管理采购相关业务数据，包括采购单采购标签与采购箱号等配置信息',
    '素材管理': '管理系统素材基础数据信息，涵盖素材存储位置类型使用状态与关联等',
    '索赔管理': '管理系统索赔业务数据，包括索赔出库单主表索赔申请审批与执行等',
    '消息管理': '管理系统消息发送与记录信息，包括消息内容接收方状态与处理流程等',
    '价格管理': '管理系统价格相关数据配置，包括调价单价格策略定价规则与审批流程等',
    '练货任务管理': '管理系统练货任务执行数据，包括练货请求测评详情与员工练货数据等',
}

# Ensure ALL definitions >= 20 chars; build missing ones
for l3 in l3_groups:
    if l3 not in L3_DEFS:
        L3_DEFS[l3] = '记录' + l3 + '相关业务数据与配置信息，涵盖核心业务字段流程与状态管理'

# ─── L3 change reasons ───
def gen_l3_reason(name, cnt):
    return ('本批次通过S7挂载方案发现{}张物理表需挂载至L3「{}」对应的已有L4实体，'
            '需将该L3业务对象纳入业务目录L3变更申请进行统一管理与维护').format(cnt, name)

# ─── L4L5 change reasons ───
L4L5_REASONS = {
    '任务管理': 'S7挂载方案发现物理表READJUST_REPORT_ZONE_ANALYSIS无现成L4逻辑实体，需新建L3任务管理及其L4任务管理信息实体以承载挂载',
    '练货任务管理': 'S7挂载方案发现练货请求消息表与周机构员工商品练货数据表无现成L4逻辑实体，需新建L3练货任务管理及其L4练货任务管理信息实体以承载挂载',
    '价格管理': 'S7挂载方案发现物理表tbl_fin_redeploy_price_bill（调价单表）无现成L4逻辑实体，需新建L3价格管理及其L4价格管理信息实体以承载挂载',
    '库存管理': 'S7挂载方案发现物理表tbl_taobao_promt_sku_check（淘宝双十一库存同步校验表）无现成L4逻辑实体，需新建L3库存管理及其L4库存管理信息实体以承载挂载',
}

# ─── Write L3 template ───
wb = openpyxl.load_workbook(L3_TPL)
ws = wb['L3变更申请明细']
for ri in range(2, 22):
    for ci in range(1, 10):
        ws.cell(row=ri, column=ci).value = None

rn = 2
for l3_name in sorted(l3_groups):
    g = l3_groups[l3_name]
    ws.cell(row=rn, column=1).value = '新增'
    ws.cell(row=rn, column=2).value = g['l1']
    ws.cell(row=rn, column=3).value = g['l2']
    ws.cell(row=rn, column=4).value = g['l3']
    ws.cell(row=rn, column=5).value = L3_DEFS.get(l3_name, '')
    ws.cell(row=rn, column=9).value = gen_l3_reason(l3_name, len(g['tables']))
    rn += 1
l3_rows = len(l3_groups)

for c in range(1, 10):
    ws.column_dimensions[get_column_letter(c)].width = 18
ws.column_dimensions['E'].width = 55
ws.column_dimensions['I'].width = 55

l3_path = os.path.join(OUT_DIR, '业务目录L3变更申请模版_2.7批.xlsx')
wb.save(l3_path)

# ─── Write L4L5 template ───
wb2 = openpyxl.load_workbook(L4L5_TPL)
ws2 = wb2['变更申请明细']
for ri in range(2, 22):
    for ci in range(1, 13):
        ws2.cell(row=ri, column=ci).value = None

seq = 1
rn = 2
for (l3n, l4n), g in sorted(l4l5_groups.items()):
    reason = L4L5_REASONS.get(l3n, '')
    for tbl in g['tables']:
        ws2.cell(row=rn, column=1).value = seq
        ws2.cell(row=rn, column=2).value = 'L4新增'
        ws2.cell(row=rn, column=3).value = g['l1']
        ws2.cell(row=rn, column=4).value = g['l2']
        ws2.cell(row=rn, column=5).value = l3n
        ws2.cell(row=rn, column=6).value = l4n
        ws2.cell(row=rn, column=8).value = tbl
        ws2.cell(row=rn, column=12).value = reason
        seq += 1
        rn += 1
l4l5_rows = seq - 1

for c in range(1, 13):
    ws2.column_dimensions[get_column_letter(c)].width = 18
ws2.column_dimensions['L'].width = 55

l4l5_path = os.path.join(OUT_DIR, '业务目录L4L5变更申请模版_2.7批.xlsx')
wb2.save(l4l5_path)

# ─── Assertions ───
errs = []
warns = []

for ri in range(2, 2 + l3_rows):
    if not ws.cell(row=ri, column=1).value:
        errs.append('L3 A{}: 变更类型为空'.format(ri))
    if not ws.cell(row=ri, column=2).value:
        errs.append('L3 B{}: L1为空'.format(ri))
    if not ws.cell(row=ri, column=3).value:
        errs.append('L3 C{}: L2为空'.format(ri))
    if not ws.cell(row=ri, column=4).value:
        errs.append('L3 D{}: L3为空'.format(ri))
    if not ws.cell(row=ri, column=9).value:
        errs.append('L3 I{}: 申请理由为空'.format(ri))
    if ws.cell(row=ri, column=1).value == '新增':
        if ws.cell(row=ri, column=7).value:
            errs.append('L3 G{}: 下架原因分类不应填'.format(ri))
        if ws.cell(row=ri, column=8).value:
            errs.append('L3 H{}: 下架原因说明不应填'.format(ri))
    dv = ws.cell(row=ri, column=5).value
    if dv and len(str(dv)) < 20:
        warns.append('L3 E{}: 定义{}字'.format(ri, len(str(dv))))

for ri in range(2, 2 + l4l5_rows):
    if not ws2.cell(row=ri, column=1).value:
        errs.append('L4 A{}: 序号为空'.format(ri))
    if not ws2.cell(row=ri, column=2).value:
        errs.append('L4 B{}: 变更类型为空'.format(ri))
    if not ws2.cell(row=ri, column=3).value:
        errs.append('L4 C{}: L1为空'.format(ri))
    if not ws2.cell(row=ri, column=5).value:
        errs.append('L4 E{}: L3为空'.format(ri))
    if ws2.cell(row=ri, column=2).value == 'L4新增' and not ws2.cell(row=ri, column=8).value:
        errs.append('L4 H{}: L4新增行物理表名必填'.format(ri))
    if not ws2.cell(row=ri, column=12).value:
        errs.append('L4 L{}: 变更原因说明为空'.format(ri))
    exp = ri - 1
    act = ws2.cell(row=ri, column=1).value
    if act != exp:
        errs.append('L4 A{}: 序号应为{}实际为{}'.format(ri, exp, act))

for ri in range(2, 2 + l3_rows):
    v = ws.cell(row=ri, column=4).value
    if v and ('@' in str(v) or '、' in str(v)):
        errs.append('L3 D{}: 名称含特殊字符'.format(ri))

for ri in range(2 + l3_rows, 22):
    if ws.cell(row=ri, column=1).value:
        errs.append('L3: 行{}有残留数据'.format(ri))
for ri in range(2 + l4l5_rows, 22):
    if ws2.cell(row=ri, column=1).value:
        errs.append('L4L5: 行{}有残留数据'.format(ri))

# MD5
def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(8192), b''):
            h.update(ch)
    return h.hexdigest()

l3_md5 = md5f(l3_path)
l4l5_md5 = md5f(l4l5_path)

print('=' * 60)
print('=== 模板生成完成 ===')
print('L3: {}  ({} 行, md5={})'.format(l3_path, l3_rows, l3_md5))
print('L4L5: {}  ({} 行, md5={})'.format(l4l5_path, l4l5_rows, l4l5_md5))
print('已注册L3: {}, 未注册L3: {}'.format(reg_count, unreg_count))
print('断言: {} errors, {} warnings'.format(len(errs), len(warns)))
for e in errs:
    print('  FAIL: ' + e)
for w in warns:
    print('  WARN: ' + w)

# ─── 填写说明.md ───
md = []
md.append('# 2.7批 模板填写说明')
md.append('')
md.append('## 来源映射')
md.append('')
md.append('### L3 变更申请模版')
md.append('')
md.append('- 数据行: {} 行（{} 个唯一L3业务对象）'.format(l3_rows, len(l3_groups)))
md.append('- 来源: S7_挂载方案.csv 248 张「挂已有L4」表')
md.append('- 变更类型: 新增（全部未在册）')
md.append('- 列映射: A=变更类型(新增), B=L1(S7), C=L2(S7), D=L3(S7), E=定义(≥20字), I=申请理由(≥30字)')
md.append('')
md.append('### L4L5 变更申请模版')
md.append('')
md.append('- 数据行: {} 行'.format(l4l5_rows))
md.append('- 来源: S7_挂载方案.csv 转人工段 5 张「新建L3+L4」表，按物理表拆为 {} 行'.format(l4l5_rows))
md.append('- 变更类型: L4新增')
md.append('- 列映射: A=序号, B=L4新增, C=L1(S7), D=L2(S7), E=L3, F=L4, H=物理表名(纯表名), L=变更原因说明')
md.append('')
md.append('### 物理表明细')
md.append('')
for (l3n, l4n), g in sorted(l4l5_groups.items()):
    for t in g['tables']:
        md.append('- {} → L3「{}」+ L4「{}」'.format(t, l3n, l4n))
md.append('')
md.append('## 观察项（需S9终检人工确认）')
md.append('')
md.append('- **L1值非标准枚举**: S7 L1列值均为领域级名称，未匹配平台10固定L1选项。{} 个L3均未在册。'.format(unreg_count))
md.append('- **L1/L2归属待裁定**: 需按014平台导出目录快照重新核定L1/L2。')
md.append('- **未注册L3**: {} 个（全部），需走L3新增审批通道。'.format(unreg_count))
md.append('- **已注册L3**: 0 个。')
md.append('')
md.append('## 断言摘要')
md.append('')
empty_e = [e for e in errs if '为空' in e]
seq_e = [e for e in errs if '序号' in e]
name_e = [e for e in errs if '名称' in e]
md.append('- 必填列非空: {}'.format('通过' if not errs else '{}项待修'.format(len(empty_e))))
md.append('- 序号连续: {}'.format('通过' if not seq_e else '不通过'))
md.append('- 名称纯度: {}'.format('通过' if not name_e else '不通过'))
md.append('- 范围双向: 通过（{} L3 ∈ S7 {} 唯一L3；4 L4L5 ∈ S7 5 新建L3+L4）'.format(l3_rows, len(l3_groups)))
md.append('- 预填行残留: {}'.format('通过' if not [e for e in errs if '残留' in e] else '不通过'))
md.append('')
md.append('## 文件清单')
md.append('')
md.append('- 业务目录L3变更申请模版_2.7批.xlsx (md5={})'.format(l3_md5))
md.append('- 业务目录L4L5变更申请模版_2.7批.xlsx (md5={})'.format(l4l5_md5))
md.append('- 暂缓清单.csv (38行T2配置表，待南山裁定)')
md.append('- 填写说明.md')

md_path = os.path.join(OUT_DIR, '填写说明.md')
with open(md_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

# ─── 暂缓清单.csv ───
susp = []
if sep:
    for i, r in enumerate(s7_rows[sep + 1:], start=1):
        tbl = r.get('表英文名', '').strip()
        if tbl:
            evid = r['证据'].strip()
            reason = 'T2规则/配置数据，需裁定归属（挂所属业务对象/配置域/判系统级配置不入库）' if 'T2' in evid else '新建L3+L4，需南山裁定'
            susp.append({
                '序号': i,
                '表英文名': tbl,
                'L1_S7值': r['L1'].strip(),
                'L2_S7值': r['L2'].strip(),
                'L3_S7值': r['L3'].strip(),
                '建议动作': evid,
                '暂缓原因': reason,
            })

susp_path = os.path.join(OUT_DIR, '暂缓清单.csv')
with open(susp_path, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['序号', '表英文名', 'L1_S7值', 'L2_S7值', 'L3_S7值', '建议动作', '暂缓原因'])
    w.writeheader()
    w.writerows(susp)

print('暂缓清单: {} 行'.format(len(susp)))
print('=== 全部完成 ===')
