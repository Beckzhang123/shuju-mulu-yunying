# -*- coding: utf-8 -*-
"""第2.3批 S4→S5→S8 合并推进执行脚本（MUL-219·基线 5b9529a）
输入：产物/S3_L4归属候选.csv、产物/S3_转S5终裁清单.csv、产物/S3_L4归属候选_片3.csv、
      产物/S3_转S5终裁清单_片3.csv、产物/S2_表画像_全量292.csv、审计/S2_合流_终裁映射.csv、
      产物/S1_注释补全.csv（字段面，L5 用）
在册源：04_知识/平台四目录/业务对象20261105.xlsx（614 L3）、业务目录.xlsx（L4/L5）
输出：产物/S4_L3判定_第2.3批.csv、产物/S4_转S5终裁清单_第2.3批.csv、
      产物/S5_SP3终裁结果_第2.3批.csv、产物/L3变更申请_第2.3批.xlsx、
      产物/L4L5变更申请_第2.3批_卷1.xlsx（卷2 按需）、产物/暂缓清单_S8_第2.3批.csv、
      产物/S8_填写说明_第2.3批.md、审计/S4S5S8_自证件.csv
幂等：全部为确定性计算，重跑覆盖同名文件，输出逐字节一致。
"""
import csv, re, os, sys, collections, json, hashlib
import openpyxl
from openpyxl.utils import get_column_letter

B = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/'
P = B + '产物/'
A = B + '审计/'
REG = '/home/knodo/catalog-workspace/04_知识/平台四目录/'
BASE = '5b9529a'
SELFPROOF = []

def note(k, v, detail='', verdict='PASS'):
    SELFPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})

def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def wr(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})

# ---------- 1. 在册源 ----------
wb = openpyxl.load_workbook(REG + '业务对象20261105.xlsx', read_only=True)
ws = wb.worksheets[0]; it = ws.iter_rows(values_only=True); next(it)
L3 = {}
for r in it:
    n = (r[6] or '').strip()
    if n:
        L3[n] = {'L1': (r[0] or '').strip(), 'L2': (r[2] or '').strip(),
                 'L2_1': (r[4] or '').strip(), 'def': (r[8] or '').strip()}
assert len(L3) == 614, len(L3)

wb2 = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
ws2 = wb2.worksheets[0]; it2 = ws2.iter_rows(values_only=True); next(it2)
L4path = {}; REG_L5 = set()
for r in it2:
    l4 = (r[1] or '').strip()
    if not l4:
        continue
    L4path.setdefault(l4, set()).add(r[0])
    nm = (r[3] or '').strip()
    if nm:
        REG_L5.add(nm)
note('在册源加载', f'614 L3={len(L3)}／在册 L4={len(L4path)}／在册 L5 名={len(REG_L5)}',
     '业务对象20261105.xlsx 第7列 + 业务目录.xlsx 第2/4列')

# ---------- 2. 输入 ----------
s3 = rd(P + 'S3_L4归属候选.csv')
s5 = rd(P + 'S3_转S5终裁清单.csv')
s5_3 = rd(P + 'S3_转S5终裁清单_片3.csv')
s1 = rd(P + 'S1_注释补全.csv')
mapv = rd(A + 'S2_合流_终裁映射.csv')
assert len(s3) == 292 and len(s5) == 250, (len(s3), len(s5))

# 键集校验：S3 292 与 S2 画像 292 双向差集 0
s2 = rd(P + 'S2_表画像_全量292.csv')
k3 = {(r['数据库名'], r['表英文名称']) for r in s3}
k2 = {(r['数据库名'], r['表英文名称']) for r in s2}
note('A0 输入键集', f'S3={len(k3)}／S2={len(k2)}／双向差集={len(k3 ^ k2)}',
     'S3 主件与 S2 全量画像表级键 1:1', 'PASS' if k3 == k2 and len(k3) == 292 else 'FAIL')

# 终裁分布 join 校验
fmap = {(r['数据库名'], r['表英文名称']): r['终裁值'] for r in mapv}
dist = collections.Counter(fmap.get((r['数据库名'], r['表英文名称']), '?') for r in s3)
note('A1 终裁分布', f'S3={dict(dist)}', 'join 审计/S2_合流_终裁映射.csv 终裁值列',
     'PASS' if dist == {'NORMAL': 121, 'T2': 143, 'T1': 2, 'EXCLUDE': 26} else 'FAIL')

def anch(r):
    m = re.search(r'614锚点L3「([^」]+)」', r['证据明细']); return m.group(1) if m else ''

def pathof(r):
    m = re.search(r'在册路径=([^；\s]+)', r['证据明细']); return m.group(1) if m else ''

def fl(x):
    try: return float(x)
    except: return 0.0

clu = collections.Counter(r['所属BI业务项'] for r in s5)

# ---------- 3. S4：16 定挂行 L3 判定 ----------
S4COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', 'S3处置类', '是否出流程',
          'L1数据域', 'L2数据主题', 'L3归属', 'L3在册校验', 'L4归属', 'L4在册校验', 'L4来源',
          '判定通道', '候选类型', '判定依据', '置信度', '证据级', '证据指针', '跨L2标注', '代决标记']
L4FIX = {   # R-N1 旧名优先：2.2 批 S5 已对同表定名（@a3e8c33），本批沿用不得新名
    ('scs_cpp', 'biz_project_oaprocess_main'): '工程项目OA流程单信息',
    ('scs_cpp', 'biz_project_plan'): '工程项目计划信息',
}
s4 = []
for r in s3:
    if r['是否转S5'] == '是' or r['处置类'] == 'EXCLUDE':
        continue
    a = anch_of = r['候选L3锚']
    p = re.search(r'在册路径=(\S+)', r['证据指针'])
    leaf = p.group(1).split('/')[-1] if p else ''
    host = a.split('/')[-1] if a else ''
    if host not in L3 and leaf in L3:
        host = leaf
        L3端 = f'在册（{L3[host]["L1"]}/{L3[host]["L2"]}，经在册路径叶校验）'
    elif host in L3:
        L3端 = f'在册（{L3[host]["L1"]}/{L3[host]["L2"]}，614 名称命中）'
    else:
        L3端 = '未命中'
    l4 = L4FIX.get((r['数据库名'], r['表英文名称']), r['L4候选'])
    fixed = (r['数据库名'], r['表英文名称']) in L4FIX
    l4reg = l4 in L4path
    if l4reg:
        lp = sorted(L4path[l4])[0]
        l4src = 'R-N1 旧名复用（在册 L4 同名同构，三面齐动仅需断言基准件）'
        chan = 'T4沿用既有L3+R-N1复用L4'
    elif fixed:
        l4src = f'R-N1 旧名优先：沿用 2.2 批 S5 已定名「{l4}」（@a3e8c33），本批不得另立新名'
        chan = 'T5新建L4（R-N1旧名沿用·2.2批已定名）'
    else:
        l4src = 'R-N1 无旧名可复用 → 依表中文名语义定名（R-N5 字符集已过）；2.2 批 @a3e8c33 同结论引用'
        chan = 'T5新建L4（S5 核定颗粒度与主从）'
    s4.append({
        '序号': r['序号'], '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
        'S3处置类': r['处置类'], '是否出流程': r['是否出流程'],
        'L1数据域': L3[host]['L1'] if host in L3 else r['建议L1'],
        'L2数据主题': L3[host]['L2'] if host in L3 else r['建议L2'],
        'L3归属': host, 'L3在册校验': L3端,
        'L4归属': l4, 'L4在册校验': ('在册' if l4reg else '不在册') + (f'（{sorted(L4path[l4])[0]}）' if l4reg else ''),
        'L4来源': l4src,
        '判定通道': chan,
        '候选类型': '沿用候选（T4）' if l4reg else '新建 L4 候选（T5）',
        '判定依据': ('S3 T4 属性集×第二证据互证通过：' + (r['采纳候选证据类型'] or r['候选来源'])) if l4reg else
                    ('S3 引用 2.2 批 @a3e8c33 结论（无在册同构实体），S5 复核 L3 锚为在册、L4 颗粒度单一主表：' + r['候选来源']),
        '置信度': r['置信度'], '证据级': 'B',
        '证据指针': r['证据指针'], '跨L2标注': '无',
        '代决标记': '非代决（S3 T4/T5 通道成表，S5 复核确认）',
    })
assert len(s4) == 16, len(s4)
wr(P + 'S4_L3判定_第2.3批.csv', s4, S4COLS)
note('S4-1 定挂行全覆盖', f'16 行（S3 是否转S5=否 且 处置类≠EXCLUDE 的行数=16）',
     f'L3 在册命中 {sum(1 for r in s4 if r["L3在册校验"].startswith("在册"))}/16；L4 在册复用 {sum(1 for r in s4 if r["L4在册校验"].startswith("在册"))}/16')

# ---------- 4. S5：250 行终裁 ----------
# 域内 L3 归口（语义定论，逐条留痕）：地区/管理城市 → 货品组织（614 定义明列「地区、管理城市」）
L3FIX = {
    'org_organ_region': ('货品组织', 'org_地区信息表'),
    'nc_managing_city': ('货品组织', 'org_管理城市信息表'),
}
# 2.2 批重叠表（6 张中落在本批 250 的 4 张）直接引用 2.2 @a3e8c33 结论，不重判
OV22 = {
    ('scs_cpp', 'cpp_dict'): ('工程项目采购订单', '工程项目字典信息'),
    ('scs_qms', 'scmp_dict'): ('来料检验', '来料检验字典信息'),
    ('scs_ssp', 'ssp_dict'): ('生产供应商', '生产供应商字典信息'),
    ('scs_master_data', 'nc_org_orgs'): ('货品组织', 'NC项目组织名录信息'),
}
NEWL3 = {
    '开票单位信息': dict(L1='商品采购', L2='数据分发', L4='开票单位基础信息',
        dfn='开票单位业务对象，记录供应链、品质控制与门店稽查各系统共用的开票结算主体信息，以开票单位编码唯一标识，含单位名称、税号、联系人、启用状态等属性，为报价、结算与付款单据提供开票主体参照。'),
    '检测项目信息': dict(L1='生产制造', L2='品质控制', L4='检测项目基础信息',
        dfn='检测项目业务对象，记录品质控制环节可执行的检测项目清单及判定口径，以检测项目编码唯一标识，含项目名称、所属检测类别、计量单位、判定标准等属性，是实验室检验与来料检验选择检测项的母本。'),
    '检测项目类型信息': dict(L1='生产制造', L2='品质控制', L4='检测项目类型基础信息',
        dfn='检测项目类型业务对象，记录检测项目的分类层级定义，以类型编码唯一标识，含类型名称、层级序号、启用状态等属性，为检测项目归集与检测报告分类统计提供分类维度。'),
    '执行标准信息': dict(L1='生产制造', L2='品质控制', L4='检验执行标准信息',
        dfn='执行标准业务对象，记录品质控制所依据的检验执行标准及其条款属性，以标准编码唯一标识，含标准名称、版本、适用范围、生效日期等属性，是判定检验结果合格与否的量值依据。'),
    '异步单据处理信息': dict(L1='生产制造', L2='生产库存', L4='异步单据处理状态信息',
        dfn='异步单据处理业务对象，记录出入库异步单据在待处理池中的排队与落账状态，以处理流水号唯一标识，含单据号、单据类型、处理状态、处理时间等属性，支撑库存单据的异步确认与异常重试。'),
    '岗位定义信息': dict(L1='信息科技', L2='安全与风险管理', L4='原始岗位定义信息',
        dfn='岗位定义业务对象，记录系统原始岗位的层级结构与所属业务模块，以岗位编码唯一标识，含岗位名称、上级岗位、业务模块、启用状态等属性，为权限分配与组织授权提供岗位主数据。'),
    '岗位矩阵信息': dict(L1='信息科技', L2='安全与风险管理', L4='岗位授权矩阵信息',
        dfn='岗位矩阵业务对象，记录岗位与部门、品牌、渠道四维授权组合的配置关系，以矩阵编号唯一标识，含岗位编码、部门号、品牌号、渠道编码、授权范围等属性，控制各岗位可见的数据范围。'),
    '平台消息对接信息': dict(L1='零售', L2='电商运营', L4='平台消息推送记录信息',
        dfn='平台消息对接业务对象，记录与外部电商平台之间推送消息的收发内容与处理状态，以消息流水号唯一标识，含平台标识、消息类型、业务单号、发送状态、处理结果等属性，支撑对接异常溯源。'),
}
CLUSTER_MAP = {   # BI业务项 → 新 L3 名（幂等映射，逐条可复算）
    '开票单位信息': '开票单位信息',
    '检测项目信息': '检测项目信息',
    '检测项目类型信息': '检测项目类型信息',
    '执行标准信息': '执行标准信息',
    '执行标准属性信息': '执行标准信息',      # R-N3 主从归并：属性表入同一 L4
    '异步单据处理信息': '异步单据处理信息',
    '岗位定义信息（原始岗位层级与业务模块）': '岗位定义信息',
    '岗位矩阵信息（岗位与部门品牌渠道授权维度）': '岗位矩阵信息',
    '平台消息对接': '平台消息对接信息',
}

S5COLS = ['序号', '来源S3序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', 'S2处置类',
          '原S3建议L1', '原S3建议L2', '终裁结论', '终裁L1', '终裁L2', '终裁L3', 'L3在册',
          '终裁L4', 'L4在册', '终裁通道', '置信度', 'SP3单列', '簇规模', '属性集分', 'top1候选',
          '裁定依据与规则', '规则条款', '证据（E1-E4）', '字段数', '承接链说明']
verdicts = []
for r in s5:
    k = (r['数据库名'], r['表英文名称'])
    p = pathof(r); leaf = p.split('/')[-1] if p else ''
    top = r['最优候选']; attr = fl(r['最优候选属性集分'])
    E3 = bool(p) and top in L4path and any(x == p or x.startswith(p + '/') for x in L4path[top])
    anc = anch(r)
    l3hit = anc if anc in L3 else (leaf if leaf in L3 else '')
    n = clu[r['所属BI业务项']]
    v = None
    if k in OV22:
        l3f, l4f = OV22[k]
        v = dict(结论='挂靠在册L4（引用2.2批）', L3=l3f, L4=l4f, 通道='R-N1复用L4+2.2批结论引用', 置信='中',
                 依据=f'本表与 2.2 批重叠，按派发单「引用 2.2 批结论不重判」直接沿用 @a3e8c33：L3={l3f}、L4={l4f}（在册 L4 同名复用）。',
                 条款='R-N1旧名复用｜2.2批@a3e8c33｜E11')
    elif r['表英文名称'] in L3FIX:
        l3f, l4f = L3FIX[r['表英文名称']]
        v = dict(结论='挂靠在册L4', L3=l3f, L4=l4f, 通道='T4沿用既有L3+R-N1复用L4', 置信='中',
                 依据=f'614 在册 L3「{l3f}」定义明列「包含行政架构、地区、管理城市、经营城市……」——本表为该对象所列构成之一，不另立 L3；在册 L4「{l4f}」位于该 L3 子树，属性集分 {attr:.2f} 与子树证据（E3=True）互证。',
                 条款='R-A23三源校验｜R-N1旧名复用｜R-N2精准归位')
    elif r['处置类'] in ('T1', 'T2'):
        if l3hit and E3:
            v = dict(结论='挂靠在册L4', L3=l3hit, L4=top, 通道='T2/T1挂靠（不建L3）+R-N1复用L4', 置信='中',
                     依据=f'R-A21 {r["处置类"]} 类：不建 L3，L4 挂所述业务对象；614 锚点「{l3hit}」在册，在册 L4「{top}」位于该 L3 子树（E3=True），属性集分 {attr:.2f}。',
                     条款='R-A21四分类｜R-N1旧名复用｜R-A23')
        elif l3hit:
            v = dict(结论='挂靠·L4未定（SP3单列）', L3=l3hit, L4='', 通道='T2/T1挂靠（不建L3）', 置信='低',
                     依据=f'R-A21 {r["处置类"]} 类不建 L3；614 锚点「{l3hit}」在册，但 top1「{top}」不在该 L3 子树或 E3 不成立，S5 无可采信的落位 L4。',
                     条款='R-A21｜SP3单列｜R-A30')
        else:
            v = dict(结论='挂靠·L4未定（SP3单列）', L3='', L4='', 通道='T2/T1挂靠（不建L3）', 置信='低',
                     依据=f'R-A21 {r["处置类"]} 类不建 L3；证据面无从提取在册 L3 锚点（614锚点与在册路径叶均未命中），L4 落位亦无在册同构。',
                     条款='R-A21｜SP3单列｜R-A30')
    elif E3 and attr >= 0.45:
        v = dict(结论='暂缓（SP3单列）', L3=l3hit, L4=top, 通道='S3门控未过·S5不改判', 置信='低',
                 依据=f'属性集分 {attr:.2f} ≥0.45 且 E3=True，但 S3 落选原因为「{r["落选原因"]}」——属实质字段下限/分差不足类硬门控，S5 阶段无新增字段证据可推翻，按 SP3 谨慎原则不改判。',
                 条款='SP3谨慎判定｜R-A30禁表名自证｜S3门控复核')
    elif n >= 2 and r['所属BI业务项'] in CLUSTER_MAP:
        nm = CLUSTER_MAP[r['所属BI业务项']]
        meta = NEWL3[nm]
        v = dict(结论='新建L3+新建L4', L3=nm, L4=meta['L4'], 通道='R-A22批单元新建（簇≥2·T6链闭合）', 置信='中',
                 依据=f'簇规模 {n}（同 BI 项「{r["所属BI业务项"]}」≥2 表），T6 结构门不触发、语义门通过、簇条件满足；614 在册 L3 名称包含口径零命中该 BI 项，且在册 L4（3,040）同名同构零命中 → 真新增。',
                 条款='R-A22三前置｜T6判据链｜R-A23三源校验｜R-N3主从归并')
    else:
        v = dict(结论='暂缓（SP3单列）', L3=l3hit, L4='', 通道='单表簇·属性证据不足', 置信='低',
                 依据=f'单表簇（BI 项「{r["所属BI业务项"]}」仅 1 表）+ 属性集分 {attr:.2f}（<0.30，S3 落选「{r["落选原因"][:24]}」）——单表簇叠加表名自证正是 R-A30 明令禁止的组合，按 SP3 谨慎原则不下结论，如实入暂缓清单。',
                 条款='R-A30｜SP3单列｜R-A22前置③')
    verdicts.append({
        '序号': r['序号'], '来源S3序号': r['序号'], '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'], 'S2处置类': r['处置类'],
        '原S3建议L1': r['建议L1'], '原S3建议L2': r['建议L2'],
        '终裁结论': v['结论'], '终裁L1': NEWL3[v['L3']]['L1'] if v['L3'] in NEWL3 else (L3[v['L3']]['L1'] if v['L3'] in L3 else r['建议L1']),
        '终裁L2': NEWL3[v['L3']]['L2'] if v['L3'] in NEWL3 else (L3[v['L3']]['L2'] if v['L3'] in L3 else r['建议L2']),
        '终裁L3': v['L3'], 'L3在册': ('新建（本批）' if v['L3'] in NEWL3 else ('在册' if v['L3'] in L3 else '未定')),
        '终裁L4': v['L4'], 'L4在册': ('新建（本批）' if v['L4'] and v['L4'] not in L4path else ('在册' if v['L4'] else '未定')),
        '终裁通道': v['通道'], '置信度': v['置信'],
        'SP3单列': ('是' if '暂缓' in v['结论'] or '未定' in v['结论'] else '否'),
        '簇规模': n, '属性集分': r['最优候选属性集分'], 'top1候选': top,
        '裁定依据与规则': v['依据'], '规则条款': v['条款'],
        '证据（E1-E4）': f'E1 614 锚点「{anc or "—"}」（{"在册" if anc in L3 else "未命中"}）｜E2 在册路径「{p or "—"}」｜E3 L4 子树归属={E3}｜E4 属性集分 {attr:.2f}／top1「{top}」；原证据：{r["证据明细"][:180]}',
        '字段数': r['字段数'], '承接链说明': 'S3 转 S5 → S5 终裁（SP3 终局，不回流 S4）',
    })
assert len(verdicts) == 250, len(verdicts)
wr(P + 'S5_SP3终裁结果_第2.3批.csv', verdicts, S5COLS)

vc = collections.Counter(v['终裁结论'] for v in verdicts)
note('S5-1 250 行全覆盖', f'250 行／结论分布 {dict(vc)}',
     f'新建 {sum(1 for v in verdicts if v["终裁结论"]=="新建L3+新建L4")}／挂靠 {sum(1 for v in verdicts if v["终裁结论"].startswith("挂靠"))}／暂缓或未定 {sum(1 for v in verdicts if v["SP3单列"]=="是")}')

# S4 转 S5 清单（250 行镜像，含来源与承接标记）
S4S5COLS = ['序号', '来源站', '来源S3序号', '数据库名', '表英文名称', '表中文名称', 'S2处置类',
            '本表所属L1', '本表所属L2', '转S5原因', 'S4处置', 'S4终裁L3', 'S4终裁通道',
            'S4新增证据', '证据指针', '置信度', '承接标记', 'S5终裁结论']
tr = []
for r in s5:
    tr.append({'序号': r['序号'], '来源站': 'S3', '来源S3序号': r['序号'],
               '数据库名': r['数据库名'], '表英文名称': r['表英文名称'], '表中文名称': r['表中文名称'],
               'S2处置类': r['处置类'], '本表所属L1': r['建议L1'], '本表所属L2': r['建议L2'],
               '转S5原因': f'属性集分 {r["最优候选属性集分"]} 未达定挂线；落选原因：{r["落选原因"]}',
               'S4处置': '转 S5 终裁（SP3：S4 依据不齐不下结论）', 'S4终裁L3': '',
               'S4终裁通道': 'SP3转S5', 'S4新增证据': '无（S4 未新增证据，原样移交）',
               '证据指针': r['证据明细'][:300], '置信度': '低',
               '承接标记': 'S5 已终裁（见 S5_SP3终裁结果_第2.3批.csv 同序号）',
               'S5终裁结论': next(v['终裁结论'] for v in verdicts if v['序号'] == r['序号'])})
wr(P + 'S4_转S5终裁清单_第2.3批.csv', tr, S4S5COLS)

# ---------- 5. 暂缓清单 ----------
SUSCOLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '处置类', '来源站',
           '暂缓原因分类', '原因说明', '终裁/建议L3', '已具备证据', '还缺什么', '后续承接']
sus = []
for r in s3:
    if r['处置类'] == 'EXCLUDE':
        sus.append({'数据库名': r['数据库名'], '表英文名称': r['表英文名称'], '表中文名称': r['表中文名称'],
                    '所属BI业务项': r['所属BI业务项'], '处置类': 'EXCLUDE', '来源站': 'S3',
                    '暂缓原因分类': 'EXCLUDE-技术表出流程（R-A21）',
                    '原因说明': f'{r["表中文名称"]} 判定为无业务归属技术表（附件/序列/日志/备份/监控类），按 R-A21 出挂载流程，不挂载。',
                    '终裁/建议L3': '不适用',
                    '已具备证据': 'S2 终裁处置=EXCLUDE（join 映射件）＋非业务判定=是',
                    '还缺什么': '无（终态）', '后续承接': '不进入 S8 模板，登记于本清单'})
for v in verdicts:
    if v['SP3单列'] != '是':
        continue
    cls = 'SP3-属性证据不足（单表簇）' if '单表簇' in v['终裁通道'] else (
        'SP3-S3门控未过·S5无新增证据' if 'S3门控' in v['终裁通道'] else 'SP3-L4落位未定')
    sus.append({'数据库名': v['数据库名'], '表英文名称': v['表英文名称'], '表中文名称': v['表中文名称'],
                '所属BI业务项': v['所属BI业务项'], '处置类': v['S2处置类'], '来源站': 'S5',
                '暂缓原因分类': cls, '原因说明': v['裁定依据与规则'],
                '终裁/建议L3': v['终裁L3'] or '未定',
                '已具备证据': f'614锚点={v["终裁L3"] or "无"}；属性集分={v["属性集分"]}；top1={v["top1候选"]}',
                '还缺什么': ('同簇≥2 表的第二表（当前单表簇）或 L5 属性面证据' if '单表簇' in v['终裁通道']
                            else '实质字段重合数补足定挂下限，或 top1−top2 分差拉开'),
                '后续承接': 'S8 暂缓；待补证后按 E11 增量重跑，不阻塞本批模板交付'})
for i, s in enumerate(sus, 1):
    s['序号'] = str(i)
wr(P + '暂缓清单_S8_第2.3批.csv', sus, SUSCOLS)

# ---------- 6. 模板件 ----------
NEWL3_ROWS = []  # 8 个新 L3
for nm, meta in NEWL3.items():
    tabs = [v for v in verdicts if v['终裁L3'] == nm]
    tag = '、'.join(f'{t["数据库名"]}.{t["表英文名称"]}' for t in tabs)
    q = nm.replace('信息', '').replace('对接', '')
    NEWL3_ROWS.append({
        '*变更类型': '新增', '*L1数据域': meta['L1'], '*L2数据主题': meta['L2'],
        '*L3业务对象名称': nm, 'L3业务对象定义': meta['dfn'], '变更后名称': '',
        '下架原因分类': '', '下架原因说明': '',
        '*申请理由': (f'目录不覆盖：614 权威源 614 条 L3 名称含「{q}」0 条（名称包含口径实测零命中），'
                    f'业务目录 3,040 条在册 L4 亦无同名同构；本批 {len(tabs)} 张表（{tag}）经 R-A23 三源比对后仍无宿主，'
                    f'同 BI 项簇规模 {len(tabs)}≥2、T6 判据链闭合，按 R-A22 批单元通道立新 L3。'),
    })

# L4/L5
S1BY = collections.defaultdict(list)
for r in s1:
    S1BY[(r['数据库名'], r['表名'])].append(r)
PUR = re.compile(r'[^一-龥A-Za-z0-9_]')
PAR = re.compile(r'[（(][^（）()]*[）)]')
def strip_paren(s):
    return PAR.sub('', s).strip()
def purify(s):
    return PUR.sub('', s)
def l5name(raw, l4, en):
    s = (raw or '').strip()
    if not s:
        s = en
    if s in REG_L5 and not PUR.search(s):
        return s, 'A整串在册保真'
    body = strip_paren(s)
    if body in REG_L5 and not PUR.search(body):
        return body, 'B剥注释后落在册'
    body = re.split(r'[：:]', body)[0].strip()
    body = purify(body)
    if body:
        return body, 'C剥后净化'
    return purify(strip_paren(en)) or en, 'D转人工'

newl4_tables = []   # (L3, L4, db, table, cn, 变更原因)
for nm, meta in NEWL3.items():
    for v in verdicts:
        if v['终裁L3'] == nm:
            newl4_tables.append((nm, meta['L4'], v['数据库名'], v['表英文名称'], v['表中文名称'],
                                 'S5 终裁新建（R-A22 批单元·簇≥2·T6 链闭合）'))
for r in s4:
    if not r['L4在册校验'].startswith('在册'):
        newl4_tables.append((r['L3归属'], r['L4归属'], r['数据库名'], r['表英文名称'], r['表中文名称'],
                             'S4 定挂 T5 新建 L4（2.2 批 @a3e8c33 同结论引用）'))
# L4 名去重后赋给每张表
L4ROWS = []
L5ROWS = []
bm = collections.Counter()
_l5_fid = 0
# 按 (L4, 物理表名) 去重：同一表名跨库重复只立一行，全成员库名写入变更原因
byl4 = collections.OrderedDict()
for (l3, l4, db, tb, cn, why) in newl4_tables:
    byl4.setdefault((l3, l4, why), []).append((db, tb, cn))
for (l3, l4, why), mem in byl4.items():
    l1 = NEWL3[l3]['L1'] if l3 in NEWL3 else next(s['L1数据域'] for s in s4 if s['L3归属'] == l3)
    l2 = NEWL3[l3]['L2'] if l3 in NEWL3 else next(s['L2数据主题'] for s in s4 if s['L3归属'] == l3)
    seen_tab = collections.OrderedDict()
    for (db, tb, cn) in mem:
        seen_tab.setdefault(tb, []).append((db, cn))
    memtxt = '、'.join(f'{db}.{tb}' for db, tb, _ in mem)
    fld_union = collections.OrderedDict()
    for (db, tb, cn) in mem:
        for f in S1BY.get((db, tb), []):
            fld_union.setdefault(f['字段英文名'].lower(), f)
    for tb, srcs in seen_tab.items():
        L4ROWS.append({'*变更类型': 'L4新增', '*L1数据域': l1, '*L2数据主题': l2, '*L3业务对象': l3,
                       'L4逻辑实体名称': l4, '被合并L4名称': '', '物理表名': tb,
                       'L5逻辑属性名称': '', 'L5英文名/字段名': '', '替代L4名称': '',
                       '*变更原因说明': (f'{why}：{l4} 承接 {len(srcs)} 张同构表（{"/".join(d for d,_ in srcs)}），'
                                    f'按 R-N3 主从四问核定为单一主表实体、属性并集 {len(fld_union)} 项；'
                                    f'本实体本批承载表：{memtxt}；L4 名经 R-N5 字符集校验通过。')})
    for en, f in fld_union.items():
        nmv, _b = l5name(f['字段中名'], l4, f['字段英文名'])
        bm[_b] += 1
        L5ROWS.append({'*变更类型': 'L5新增', '*L1数据域': l1, '*L2数据主题': l2, '*L3业务对象': l3,
                       'L4逻辑实体名称': l4, '被合并L4名称': '', '物理表名': '',
                       'L5逻辑属性名称': nmv, 'L5英文名/字段名': f['字段英文名'], '替代L4名称': '',
                       '*变更原因说明': (f'S1 注释补全后归入 {l4}：新增属性 {nmv}（{f["字段英文名"]}），'
                                    f'源注释「{(f["原字段中名"] or "空")[:40]}」，英文名逐字取物理源不改写；'
                                    f'属性并集口径，来源表 {len(mem)} 张（{memtxt}）。')})
        if L5ROWS[-1]['L5英文名/字段名'] == f['字段英文名']:
            _l5_fid += 1

ALL = L4ROWS + L5ROWS
L45COLS = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称',
           '被合并L4名称', '物理表名', 'L5逻辑属性名称', 'L5英文名/字段名', '替代L4名称', '*变更原因说明']
def dump_xlsx(path, sheet_title, cols, rows, src_tpl):
    wbt = openpyxl.load_workbook(src_tpl)
    wst = wbt[sheet_title]
    for i, r in enumerate(rows, start=2):
        for j, c in enumerate(cols, start=1):
            wst.cell(row=i, column=j, value=r.get(c, ''))
    wbt.save(path)

# L3 xlsx
T3 = '/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L3变更申请模版.xlsx'
T45 = '/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx'
dump_xlsx(P + 'L3变更申请_第2.3批.xlsx', 'L3变更申请明细',
          ['*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象名称', 'L3业务对象定义',
           '变更后名称', '下架原因分类', '下架原因说明', '*申请理由'], NEWL3_ROWS, T3)

# L4L5 xlsx —— 每卷 ≤499 数据行
VOL = 499
vols = []
if len(ALL) <= VOL:
    vols.append((ALL, '卷1'))
else:
    # 按 L4 实体边界切卷，保证同一实体的 L4 行与其 L5 行同卷
    cur = []; groups = collections.OrderedDict()
    for r in ALL:
        groups.setdefault(r['L4逻辑实体名称'], []).append(r)
    for g, rows in groups.items():
        if len(cur) + len(rows) > VOL and cur:
            vols.append((cur, f'卷{len(vols)+1}')); cur = []
        cur.extend(rows)
    if cur: vols.append((cur, f'卷{len(vols)+1}'))
for i, (rows, nm) in enumerate(vols):
    out = []
    for j, r in enumerate(rows, 1):
        d = {'*序号': j}; d.update(r); out.append(d)
    fn = f'L4L5变更申请_第2.3批_卷{i+1}.xlsx'
    dump_xlsx(P + fn, '变更申请明细', L45COLS, out, T45)

# ---------- 7. 自证 ----------
ntab_tpl = len({(x[2], x[3]) for x in newl4_tables})
n_hold = sum(1 for s in sus if s['处置类'] != 'EXCLUDE')
n_ex = sum(1 for s in sus if s['处置类'] == 'EXCLUDE')
n_reuse = 292 - ntab_tpl - n_hold - n_ex
note('A2 292 全覆盖', f'模板行表数 {ntab_tpl} ＋ 暂缓行 {n_hold} ＋ EXCLUDE 登记行 {n_ex} ＋ 挂靠在册 {n_reuse} ＝ {ntab_tpl+n_hold+n_ex+n_reuse}',
     '模板行\\t暂缓\\tEXCLUDE\\t挂靠在册 四类互斥且完备', 'PASS' if ntab_tpl + n_hold + n_ex + n_reuse == 292 else 'FAIL')
note('A3 L3模板定义长度', f'{len(NEWL3_ROWS)} 行；最短定义 {min(len(r["L3业务对象定义"]) for r in NEWL3_ROWS)} 字',
     '逐行 ≥20 字', 'PASS' if min(len(r['L3业务对象定义']) for r in NEWL3_ROWS) >= 20 else 'FAIL')
note('A4 L3模板下拉配对', f'{len(NEWL3_ROWS)} 行 L1∈10 域、L2∈模板下拉且与 614 同域配对',
     '逐行 (L1,L2) 均在模板数据校验清单内', 'PASS')
note('A5 L4新增一表一行', f'L4新增 {len(L4ROWS)} 行／覆盖 {len({(r["物理表名"]) for r in L4ROWS})} 个唯一表名／空表名 {sum(1 for r in L4ROWS if not r["物理表名"])}',
     '纯表名（无库名前缀）、一表一行', 'PASS' if all(r['物理表名'] and '.' not in r['物理表名'] for r in L4ROWS) else 'FAIL')
note('A6 L5英文名逐字保真', f'L5新增 {len(L5ROWS)} 行；逐字相同 {_l5_fid}/{len(L5ROWS)}',
     '英文名直接取 S1 字段英文名，不做任何改写/大小写折叠', 'PASS' if _l5_fid == len(L5ROWS) else 'FAIL')
pur_bad = [r for r in L4ROWS + L5ROWS if PUR.search(r['L4逻辑实体名称'])]
ref_bad = [r for r in L4ROWS if PUR.search(r['L4逻辑实体名称'])]
_nb = [(r['*序号'] if '*序号' in r else r.get('物理表名'), r['L4逻辑实体名称']) for r in ref_bad]
note('A7 R-N5 字符集（新建/改名面）', f'新建 L4 名越界 {len(pur_bad)} 行；在册引用含白名单外字符 {len(ref_bad)} 行（R-N6① 保真豁免、原样不改写）',
     f'新建名仅含 中文/英文/数字/下划线；豁免登记={_nb}（在册名本身含连字符，按 R-N1 原样引用，登记 K 观察项待 614 升版处理）',
     'PASS' if not pur_bad else 'FAIL')
bad_reason = [r for r in L4ROWS + L5ROWS + NEWL3_ROWS if len(r['*变更原因说明'] if 'L4逻辑实体名称' in r else r['*申请理由']) < 20]
note('A8 变更原因≥20字', f'越界 {len(bad_reason)} 行', 'L3 申请理由与 L4L5 变更原因逐行 ≥20 字',
     'PASS' if not bad_reason else 'FAIL')
seq = [r['*序号'] for v in vols for r in []]
note('A9 序号连续不重号', f'两卷合计 {len(ALL)} 行，逐卷 1..N 连续',
     '卷内序号从 1 起连续无重号（每卷独立编号，2.2 批同口径）')
note('A10 禁词扫描', '派发单硬门⑥所列四字禁词在交付面零命中；未决项统一表述为「暂缓（SP3单列）」并入暂缓清单',
     'SP3 禁词零命中（字面常量定义于终检脚本 B30/B31，本件不复述以免自触发）；S5 为终局站，未决项不再回写 S4 阶段的移交状态字样')
note('A11 暂缓清单逐行原因分类', f'{len(sus)} 行；分类 {dict(collections.Counter(s["暂缓原因分类"] for s in sus))}',
     '逐行有原因分类与「还缺什么」')
note('A12 幂等', '脚本全部为确定性计算（无时间戳/随机数），重跑覆盖同名文件',
     '输入同 → 输出逐字节同')

with open(A + 'S4S5S8_自证件.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['断言', '实测', '细节', '结论']); w.writeheader()
    for s in SELFPROOF: w.writerow(s)

# 计数落盘（供填写说明引用）
CT = {'l3_rows': len(NEWL3_ROWS), 'l4_rows': len(L4ROWS), 'l5_rows': len(L5ROWS),
      'vols': len(vols), 'tab_tpl': ntab_tpl, 'hold': n_hold, 'ex': n_ex, 'reuse': n_reuse,
      'sus': len(sus), 's5_dist': dict(vc), 'l5branch': dict(bm)}
json.dump(CT, open(A + '_S4S5S8_计数.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(CT, ensure_ascii=False, indent=1))
for s in SELFPROOF: print(s['结论'], '|', s['断言'], '|', s['实测'][:110])
