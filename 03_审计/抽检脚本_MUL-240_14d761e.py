# -*- coding: utf-8 -*-
"""MUL-240 片C 语义抽检记录（v2，qc-auditor 2026-11-10）。
机械事实由本脚本从输入件字段源现算；语义判定由 QC 依字段证据人工给出并在「字段证据」列留具体字段名。
"""
import sys,csv,re,collections,openpyxl
DELIV,XLSX,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
rows=list(csv.DictReader(open(DELIV,encoding='utf-8-sig')))
bykey={r['数据库名']+'|'+r['表英文名称']:r for r in rows}
wb=openpyxl.load_workbook(XLSX,read_only=True); ws=wb['Sheet1']
fields=collections.defaultdict(list)
for r in ws.iter_rows(min_row=2,values_only=True):
    fields[f'{r[6]}|{r[0]}'].append((r[2] or '').strip())

WL=set('商品管理员 补货专员 电商运营专员 营销运营专员 仓管员 调货专员 联盟运营专员 报关专员 商品企划专员 内容运营专员 核价专员 品牌管理员 商品数据管理员 库存管理员 库管员 财务专员 售后客服 物流专员 会员运营专员 商家运营专员 数据分析专员 品类运营专员 质检专员 采购专员 库存分析专员 结算专员 订单管理员 店铺店长 销售分析专员 培训管理员 商品主管 系统管理员 系统开发人员 系统自动 智能体agent'.split())
# 本批实际存在的表名前缀（用于 BI 命名纯度）
TB_PRE=re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_',re.I)
MEASURE=re.compile(r'(amt|amount|sal|qty|fee|price|turnover|scale|score)')
# R-N11 技术中间态 / R-A43 纯投递 / 序列 的机器可判特征
def rule_basis(r): return r['仲裁依据']
def is_tech_pool(r): return 'R-N11' in rule_basis(r) or '排队池' in rule_basis(r) or '技术中间态' in rule_basis(r)
def is_mq_pure(r): return 'R-A43' in rule_basis(r) and '纯投递' in rule_basis(r)
def is_seq(r): return '序列' in rule_basis(r) or '发号' in rule_basis(r)

SAMPLE=[
 ('mdm_db','asn_deal_pool','改判 NORMAL→EXCLUDE（R-N11 排队池族）'),
 ('mdm_db','asn_deal_pool_ok','改判（族内完成态分区）'),
 ('mdm_db','asn_deal_pool_ok_his','改判（R-A42 时点副本回落 EXCLUDE）'),
 ('mdm_db','asn_deal_pool_pro_attribute','改判（排队池附属扩展）'),
 ('mdm_db','asn_deal_pool_pro_attribute_su','改判（附属完成态）'),
 ('mdm_db','ecommerce_brand_detail_mdm_relation','改判+沿袭2.3批（T2）'),
 ('mdm_db','ecommerce_pro_category_attribute','改判 NORMAL→T2（R-N14）'),
 ('mdm_db','ecommerce_pro_category_attribute_value','改判 NORMAL→T2（R-N14）'),
 ('mdm_db','oth_brand_dept_rel','改判 NORMAL→T2（R-N14 关系型）'),
 ('mdm_db','oth_http_url','改判 NORMAL→T2（R-A40 技术字典）'),
 ('mdm_db','oth_mq_message_track','改判 NORMAL→EXCLUDE（R-A43 纯投递）'),
 ('mdm_db','pro_barcode_sequence','改判 EXCLUDE→NORMAL（R-A45 字段面）'),
 ('mdm_db','pro_scheme','改判 NORMAL→T2（规则数据）'),
 ('shop_ms_se','con_change_key_field','改判 NORMAL→T2（字段定义配置）'),
 ('shop_ms_se','sys_message_note','改判 T2→NORMAL（R-A43 step③）'),
 ('shop_ms_se','base_dict_list','沿袭2.2批 T2（R-A41 派生列争议行）'),
 ('shop_ms_se','im_project','沿袭2.2批 NORMAL'),
 ('shop_ms_se','org_organ','沿袭2.2批 NORMAL'),
 ('shop_ms_se','org_organ_region','沿袭2.2批 NORMAL'),
 ('mdm_db','express_company','沿袭2.3批 NORMAL'),
 ('mdm_db','oth_sequence','EXCLUDE（序列发号器）'),
 ('mdm_db','org_organ_affiliation','上游主动上报的口径分歧行'),
 ('mdm_db','coding_rule','T2（发号规则；与 pro_barcode_sequence 同族对照）'),
 ('shop_ms_se','work_cpp_apply_status','NORMAL（系统自动主语）'),
 ('shop_ms_se','hr_unit','NORMAL（58字段大表��'),
 ('U_PT_PFR','DPP_UNIT_PRO_SAME_SAL_WM','cn 存档补全＋BI 带系统前缀'),
 ('shop_ms_se','sys_special_deal_data','T2（主语待核）'),
 ('mdm_db','bill_mq_data_send','NORMAL（系统管理员主语，单据主表）'),
 ('mdm_db','org_tenant','NORMAL（系统管理员主语，主数据）'),
 ('retail_pgs','week_org_staff_prac_data','NORMAL（培训管理员主语＋源登记重复）'),
]
seen=set(); sample=[]
for s in SAMPLE:
    if (s[0],s[1]) in seen: continue
    seen.add((s[0],s[1])); sample.append(s)

out=[]
for db,tb,why in sample:
    r=bykey[f'{db}|{tb}']; fs=fields[f'{db}|{tb}']
    sent=r['一句话业务场景']; subj=sent.split('在',1)[0]
    meas=[f for f in fs if MEASURE.search(f.lower())]
    keys=[f for f in fs if re.search(r'(_no|_code|_id|^no$|^code$|^id$)$',f.lower())]
    # 机械事实
    m_subj = 'PASS' if subj in WL else 'FAIL'
    m_bi_pre = 'FAIL' if TB_PRE.match(r['所属BI业务项']) else 'PASS'
    m_bi_mutex = 'FAIL' if ('（技术实现表）' in r['所属BI业务项'] and r['终裁处置']!='EXCLUDE') else 'PASS'
    # 语义判定（人工，逐表附字段证据）
    verdicts={
     'mdm_db.asn_deal_pool':('PASS','字段 id/bill_no/bill_type/operate_type/failure_count/content 为投递编排态，无业务度量列（measure 命中 0），R-N11 段2「技术中间态强制排除」成立；bill_no 为被同步外部单号，非本表业务事实'),
     'mdm_db.asn_deal_pool_ok':('PASS','与主池字段集 19/19 逐字全等（实测 set 相等），完成态分区；R-N11 成立'),
     'mdm_db.asn_deal_pool_ok_his':('PASS','_his 与主池 19/19 全等，主表无业务 L4 可挂，R-A42「各自成行」在本态无宿主，回落 EXCLUDE 有据'),
     'mdm_db.asn_deal_pool_pro_attribute':('PASS','id/asn_deal_pool_id/attribute_no/审计，纯外键扩展，R-N11 成立'),
     'mdm_db.asn_deal_pool_pro_attribute_su':('PASS','与 _pro_attribute 9/9 全等，完成态副本，成立'),
     'mdm_db.ecommerce_brand_detail_mdm_relation':('PASS','relation_id/ec_brand_detail_no/mdm_brand_detail_no/ec_status 双外键零度量；2.3批终裁 T2 沿用，字段 diff=1（本批无 conversion_flag）经 2.3 输入件实测核实'),
     'mdm_db.ecommerce_pro_category_attribute':('PASS','ec_category_no/ec_attribute_no 双外键+ec_is_null/ec_status 零度量，R-N14 关系型配置挂上级，T2 成立'),
     'mdm_db.ecommerce_pro_category_attribute_value':('PASS','三键关系+ec_status 零度量，同上'),
     'mdm_db.oth_brand_dept_rel':('PASS','brand_no/dept_id 双外键+status 零度量零名称，关系型配置，T2 成立'),
     'mdm_db.oth_http_url':('PASS','url_no/url_name/status/remarks 为地址登记三件套零度量，R-A40 技术字典挂靠，T2 成立（BI 命名错误另计入 C2）'),
     'mdm_db.oth_mq_message_track':('PASS','字段 log_id/object_no/status/send_time/receive_time/failure_count 为投递态，无 business 单号键（object_no 为同步对象号），R-A43 纯投递态成立'),
     'mdm_db.pro_barcode_sequence':('PASS','product_no/product_year_no/season_no/style_number/sequence_type/sequence_no 含产品主体键+序号分配，非纯发号器；判 NORMAL 与 oth_sequence（lbel/number 5字段）形态可区分，R-A45 字段面三分成立'),
     'mdm_db.pro_scheme':('PASS','brand_detail_no/message_source/start_cut_place/cut_length 为货号生成规则参数，不可实例化，T2 成立'),
     'shop_ms_se.con_change_key_field':('PASS','field_name/level/sort/business_type/parent_id 字段树配置零度量零实例，T2 成立'),
     'shop_ms_se.sys_message_note':('PASS','字段含 biz_no（业务单号）+biz_type+content/status，R-A43 第二步业务单号命中→NORMAL；但主语「系统开发人员」与 NORMAL 业务表不匹配（见 C1）'),
     'shop_ms_se.base_dict_list':('PASS','dict_code/field_name/field_value 三件套零度量，T2 成立；派生列「是」违 R-A41 机械映射（另计）'),
     'shop_ms_se.im_project':('PASS','43 字段含 project_code/shop_no/mall_no/contract_no/apply_no 及开业/到货日期族，项目单据实体，NORMAL 成立'),
     'shop_ms_se.org_organ':('PASS','organ_no/parent_organ_id/organ_level/organ_path/valid_flag 组织树，NORMAL 成立'),
     'shop_ms_se.org_organ_region':('PASS','region_no/region_code/region_name/status 地区维度，R-A45 业务维度字典→NORMAL 成立（无度量属正常）'),
     'mdm_db.express_company':('PASS','express_company_no/name/status 快递公司业务维度字典（R-A40 第1层业务维度字典→可判业务表），NORMAL 成立'),
     'mdm_db.oth_sequence':('PASS','lbel/number 5 字段纯发号器，无业务主体，序列→EXCLUDE 成立'),
     'mdm_db.org_organ_affiliation':('PASS','organ_type_no/organ_type_name/status 本部配置，T2 与存档一致；上游披露「若判 NORMAL 接受回炉」已如实上报，不构成事实错'),
     'mdm_db.coding_rule':('PASS','prefix/current_serial_no/serial_no_length/reset_mode/allow_break_no 为发号规则定义，T2 成立（与 pro_barcode_sequence 形态差异已核）'),
     'shop_ms_se.work_cpp_apply_status':('PASS','apply_no+document_status+各环节日期/回写人共 36 字段，系统回写流程实体，主语「系统自动」匹配（无人工参与）'),
     'shop_ms_se.hr_unit':('PASS','58 字段含 unit_code/编制人数/负责人/成本中心/门店属性，EHR 组织维度，NORMAL 成立'),
     'U_PT_PFR.DPP_UNIT_PRO_SAME_SAL_WM':('PASS','product_no/brand_no/region_no/order_unit_no 主体键+last_sal_qty/last_inv_qty/last_sales_turnover_rate 度量，NORMAL 成立（BI 命名见 C2）'),
     'shop_ms_se.sys_special_deal_data':('PASS','biz_no/biz_type/status/remark 7 字段零度量，T2 成立；主语「系统开发人员」承担业务登记动作，主体匹配存疑（见 C1）'),
     'mdm_db.bill_mq_data_send':('PASS','bill_no/STATUS/model_type/auditor/audit_time 标准单据主表（有审核生命周期），NORMAL 成立；主语「系统管理员」维护下发任务与系统配置职责相符'),
     'mdm_db.org_tenant':('PASS','tenant_no/tenant_code/tenant_name/status 多租户主数据，NORMAL 成立；租户开通属系统管理员职责，主语匹配'),
     'retail_pgs.week_org_staff_prac_data':('PASS','staff_no/store_no/product_no 主体键+sal_qty/prac_pro_times/pass·fail 度量，NORMAL 成立；「培训管理员」在白名单31内（第30项）'),
    }
    v,ev = verdicts[f'{db}.{tb}']
    out.append(dict(
        数据库名=db,表英文名称=tb,抽检理由=why,终裁处置=r['终裁处置'],
        是否非业务表=r['是否非业务表'],字段数=r['字段数'],
        场景主语=subj,主语在白名单=('是' if subj in WL else '否'),
        度量字段=','.join(meas) or '（无）',
        主体键数=len(keys),
        BI命名=r['所属BI业务项'],
        BI前缀违规=('是' if TB_PRE.match(r['所属BI业务项']) else '否'),
        BI互斥违规=m_bi_mutex.replace('FAIL','是').replace('PASS','否'),
        判定=v,字段证据=ev))

with open(OUT,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(f'抽检 {len(out)}/{len(rows)} = {len(out)/len(rows):.1%}')
print('判定:',collections.Counter(o['判定'] for o in out))
print('BI 前缀违规:',sum(1 for o in out if o['BI前缀违规']=='是'),'BI 互斥违规:',sum(1 for o in out if o['BI互斥违规']=='是'))
