#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片1 表画像构建：139 表×十列 + 处置类(R-A21) 辅助列。
输入：S2片1_备料.json（字段清单）＋S2片1_判定_{1..5}.py（逐表判定规格）＋S2片1_分类器.py（双分类器）
输出：产物/S2_表画像_片1.csv
口径：
  所属系统 = 数据源名称权威解析（§6.2）。数据源名为机器别名形态（xx系统部_ip_port / dct_…_src）时，
             按「数据源名已载明系统名」优先取系统语义名，否则回退数据源别名原样并标代决。
  功能模块 = 表所属业务域模块名（同域族统一命名，见 MODULE 归并表）。
"""
import json, csv, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from S2片1_判定_1 import SPEC1
from S2片1_判定_2 import SPEC2
from S2片1_判定_3 import SPEC3
from S2片1_判定_4 import SPEC4
from S2片1_判定_5 import SPEC5
from S2片1_分类器 import r_a21, r_a19, r_a19_report, arbitrate

BASE = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载'
SPEC = {}
for d in (SPEC1, SPEC2, SPEC3, SPEC4, SPEC5): SPEC.update(d)

# ── 库 → 所属系统（数据源名称权威解析）──────────────────────────────────────
# 证据：数据源名内含系统语义的取系统名；仅机器别名/纯 IP 的回退别名原样（不新造系统名）
SYS_BY_DB = {
 'db_scm':               ('核价系统（db_scm库）',   '〔代决·可推翻〕数据源 供应链系统部_10_250_23_31_3306 仅部门＋IP:端口别名，无系统语义；同部门在册名「核价系统（db_uc_scm库）」（数据源 dct_供应链系统部_mysql_核价系统_p3306_src）；本库表族（复核单/核价字典/报价单工厂关系/开票单位）与 db_uc_scm 核价表族一致 → 同族派生，交系统登记册维护方确认', '中'),
 'scs_cpp':              ('供应商管理系统（scs_cpp库）', '在册：20261109_第2.2批 S0_系统清单_跨域.csv 序号5（同一数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src，QC PASS）；本批输入件数据源名逐行相同', '高'),
 'scs_master_data':      ('供应商管理系统（scs_master_data库）', '〔代决·可推翻〕数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src 已直接载明「供应商管理系统」；库名换位派生自 2.2 在册名「供应商管理系统（scs_cpp库）」，同源同部门；在挂目录 340 属性行落 生产制造/品质控制 与 商品采购，表族为检测标准/组织主数据 → 同源派生，交系统登记册维护方确认', '中'),
 'scs_qms':              ('供应商质量管理系统（scs_qms库）', '在册：20261109_第2.2批 S0_系统清单_跨域.csv 序号10（同一数据源，QC PASS；库名 qms 推断置信度中）；在挂目录 716 属性行 100% 落 生产制造/品质控制', '中'),
 'scs_scm':              ('供应链协同系统（scs_scm库）', '〔代决·可推翻〕数据源 供应链系统部_scmp_scs_3306（scmp＝Supply Chain Management Platform 语义）；表族为集采供应商审核/合作/合规＋工厂协同群＋供应商处罚规则引擎 → 供应链协同平台派生；交系统登记册维护方确认', '中'),
 'scs_ssp':              ('供应商管理系统（scs_ssp）',   '在册：20261109_第2.2批 S0_系统清单_跨域.csv 序号11（同一数据源，QC PASS）', '高'),
 'scs_store_inspection': ('门店稽查系统（scs_store_inspection库）', '〔代决·可推翻〕库名 store_inspection 直译「门店稽查」；数据源 供应链系统部_scmp_scs_3306（与 scs_scm 同平台）；表族为稽查任务与稽查 SKU 关联（含稽查人/稽查门店/签版人）→ 门店稽查子域派生；交系统登记册维护方确认', '中'),
}

def build_rows():
    tabs = json.load(open(f'{BASE}/审计/S2片1_备料.json', encoding='utf-8'))
    rows = []
    for t in tabs:
        key = (t['db'], t['table'])
        s = SPEC[key]
        sysname, sysev, sysconf = SYS_BY_DB[t['db']]
        cn = t['cn']
        # 处置类：以双分类器结果为准，逐表已人工复核（见自证件 D1）
        a21, why21 = r_a21(cn, t['table'])
        rep = r_a19_report(cn, t['table'])
        if rep: a19, layer = '报告数据表(T1)', 'L1.5-报告数据'
        else:   a19, layer = r_a19(cn, t['table'], [f[1] for f in t['fields']])
        final, basis = arbitrate(a21, a19)
        disp = s['disp']
        # 双分类器与逐表复核一致性守卫：不一致即 raise（防静默漂移）
        if disp != final:
            # 允许逐表复核推翻分类器，但必须显式登记（见 REVIEW_OVERRIDE）
            if key not in REVIEW_OVERRIDE:
                raise SystemExit(f'[GUARD] {key} 分类器={final} 但逐表判定={disp}，未登记复核推翻依据')
            odisp, obasis = REVIEW_OVERRIDE[key]
            if odisp != disp:
                raise SystemExit(f'[GUARD] {key} REVIEW_OVERRIDE 终裁={odisp} 与逐表判定={disp} 不一致')
            basis = f'{obasis}（分类器={final}，推翻为 {disp}）'
        nonbiz = s['nonbiz']
        # 互斥硬规则自检
        if (nonbiz == '是') != (s['bi'] == '无（技术实现表）'):
            raise SystemExit(f'[GUARD] {key} 非业务判定与 BI 项互斥性破坏: nonbiz={nonbiz} bi={s["bi"]}')
        if disp == 'EXCLUDE' and not s.get('reason'):
            raise SystemExit(f'[GUARD] {key} EXCLUDE 缺排除理由')
        rows.append({
          '表英文名称': t['table'],
          '表中文名称': cn,
          '所属系统': sysname,
          '所属系统的功能模块': s['module'],
          '所属BI业务项': s['bi'],
          '表的作用': s['purpose'],
          '一句话业务场景': s['sentence'],
          '是否非业务表': nonbiz,
          '数据库名': t['db'],
          '数据源名称': t['ds'],
          # ── 辅助列（判据留痕，非十列主表内容）──
          '处置类(R-A21)': disp,
          '非业务判定(R-A19)': a19,
          '判据层': layer,
          '排除理由': s.get('reason', ''),
          '分类器R-A21': a21,
          '仲裁依据': basis,
          '所属系统置信度': sysconf,
          '所属系统证据': sysev,
        })
    return rows

# 逐表复核推翻分类器登记（表 → (终裁值, 推翻依据)）
# 纪律：R-A21 名称正则只是候选信号（skill §4.2 严禁只凭表名），逐表过字段形态后可推翻，推翻须给字段级证据。
REVIEW_OVERRIDE = {
 # ── 名称正则漏检 → 字段形态证明为 基础数据字典/关联关系表（R-A21 规则数据类）──
 ('scs_cpp','cp_custom_tag'): ('T2', 'R-A21b 名称漏检补齐：中文名「自定义标记表」不含 配置/字典/规则 字样故正则未命中；字段仅 标记编码/标记名称/启用状态＋审计列，取值集合为有限允许值（基础数据形态，华为六分类→T2），零度量零业务文本'),
 ('scs_cpp','cp_custom_tag_ref'): ('T2', 'R-A21b 关联关系表：字段仅 supplier_id＋custom_tag_no＋启用状态＋审计列，属「仅 ID 对 ID」关联表，R-A21 规则数据类明列「关联关系表，不可实例化」→T2'),
 ('scs_scm','cp_custom_tag'): ('T2', 'R-A21b 名称漏检补齐：同 scs_cpp.cp_custom_tag（同构族），字段仅 标记编码/名称/类型/启用状态；有限允许值＝基础数据形态→T2'),
 ('scs_scm','cp_custom_tag_ref'): ('T2', 'R-A21b 关联关系表：同 scs_cpp.cp_custom_tag_ref（同构族），字段仅 supplier_id＋custom_tag_no＋启用状态→T2'),
 ('scs_scm','cp_template_business_classify_rel'): ('T2', 'R-A21b 关联关系表：字段仅 template_code＋business_classify_no＋审计列，纯编码对编码，无度量无业务文本→T2'),
 ('scs_scm','srm_custom_tag'): ('T2', 'R-A21b 名称漏检补齐：字段仅 标记编码/名称/类型/启用状态（含 custom_tag_type 字典引用），有限允许值＝基础数据形态→T2'),
 ('scs_scm','field_info'): ('T2', 'R-A21b 技术字典：字段 code/name/type/desc 四要素＋审计列，为集采供应商填报项的字段定义（技术字典形态），零业务度量→T2'),
 ('scs_qms','api_app_url_relation'): ('T2', 'R-A21b 关联关系表：字段仅 app_id＋url_id＋状态＋审计列，属「仅 ID 对 ID」关联表→T2'),
 ('scs_qms','number_range'): ('T2', 'R-A21b 取号配置：字段为 用途类型/起止符号/起止值/取值顺序/范围取值，属单号取值区间的配置参数（规则数据形态），零业务事实→T2'),
 # ── 关系型配置表（skill「关系表标签纠错」三分原则）：两侧外键＋审计列、零度量、BI=无 → T2 ──
 ('db_scm','quoted_price_factory_relationship'): ('T2', '关系型配置表：字段仅 bill_no＋factory_code＋备注＋审计列，零度量零业务文本，按关系表三分原则判非业务表并走 T2 挂靠（不标「无业务含义」）'),
 ('scs_cpp','base_organ_normal_managing'): ('T2', '关系型配置表：字段仅 managing_city_no＋organ_no＋jd_organ_no＋审计列，纯编码对编码无度量'),
 ('scs_scm','org_organ_business_company_region'): ('T2', '关系型配置表：字段仅 company_code＋region_no＋状态＋审计列，纯编码对编码无度量'),
 ('scs_master_data','org_organ_business_company_region'): ('T2', '关系型配置表：字段仅 company_code＋region_no＋状态＋审计列，纯编码对编码无度量'),
 ('scs_scm','srm_factory_group_brand'): ('T2', '关系型配置表：字段仅 open_conversation_id＋brand_no＋审计列，纯 ID 对编码'),
 ('scs_scm','srm_factory_group_tier1'): ('T2', '关系型配置表：字段仅 open_conversation_id＋supplier_no＋审计列，纯 ID 对编码'),
 ('scs_scm','srm_factory_group_tier2'): ('T2', '关系型配置表：字段仅 open_conversation_id＋factory_code＋审计列，纯 ID 对编码'),
 ('scs_scm','srm_draft_visible_brand'): ('T2', '关系型配置表：字段仅 draft_tier1_id＋brand_no＋审计列，纯 ID 对编码'),
 # ── 名称正则误命中 → 字段形态证明为业务事实/配置误判 ──
 ('scs_qms','field_sequence'): ('T2', 'R-A21b 正则误命中排除：表名含 sequence 被 TECH-序列 捕获，但字段为 seq_type(品牌/性别)/code/name/seq_no，语义是「字段显示排序配置」而非数据库序列（无 current_val/increment_val），属配置类→T2（不作 EXCLUDE）'),
 ('scs_master_data','warehouse_schedule_sheet'): ('NORMAL', 'R-A21b 正则误命中排除：中文名「中转仓成功设置排程事件记录表」中「设置」被 T2 规则词捕获，但此处「设置」是「成功设置排程」的动作完成态，字段为 预约单号/供应商/生产工厂/品牌/排程送检时间/验货人/验货方式/验货地点＝到货检验排程业务事实，含业务主体与时间，判 NORMAL'),
}

if __name__ == '__main__':
    rows = build_rows()
    out = f'{BASE}/产物/S2_表画像_片1.csv'
    cols = ['表英文名称','表中文名称','所属系统','所属系统的功能模块','所属BI业务项','表的作用','一句话业务场景','是否非业务表','数据库名','数据源名称',
            '处置类(R-A21)','非业务判定(R-A19)','判据层','排除理由','分类器R-A21','仲裁依据','所属系统置信度','所属系统证据']
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(rows)
    print('rows', len(rows), '→', out)
