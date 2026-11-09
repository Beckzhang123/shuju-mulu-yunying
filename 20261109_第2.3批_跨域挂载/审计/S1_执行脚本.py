#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 注释补全·第2.3批跨18库挂载（MUL-142）·可复现执行脚本
规则锚: K16@f47abfc(R-N5) + SP1@3ab0dfe(补全率100%) + 输入基线 commit 0dcfcaa
四级优先级: ①存档(切片3,666键1:1, 原值3,559逐字同+可救46) → ②目录匹配(三段键39,157面(ffill分段表头)实测0命中=真0; 表级可评测0/无法实测107=库级零覆盖37+表级零覆盖70,A14留痕)
         → ③同表回填/跨库同名互证(50行) → ④词根语义推断(42行, 附依据)
存档46行复核(派发单F4令: 不得照抄③词根合成值): 19行复核通过(存档①级) + 27行证伪重推导(留痕)
铁律: 不修改任何非空原值; 每行带级位来源列; SP1 空白=0 硬断言; R-U4 注入反例内建; R-U6b 全排序防哈希序
"""
import hashlib, os, re, sys
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))

# ---------- 0. 输入基线校验（md5, 对应 commit 0dcfcaa） ----------
MD5_EXPECT = {
    '需要挂载的表20261109_第2.3批.xlsx': 'd7efba6f8ee6fc1d2f50a4bb510a47b0',
    '参考_第二批切片_S1存档.csv':        '39dff834b6f75706d850383effa597f1',
}
def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()
for f, v in MD5_EXPECT.items():
    got = md5(os.path.join(IN, f))
    assert got == v, f'输入md5漂移 {f}: got={got} expect={v}（基线0dcfcaa失配,中止）'

# ---------- 1. 装载 ----------
df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
assert len(df) == 3666 and len(ar) == 3666 and len(s0) == 292, '装载行数失配'
KEY = ['数据库名', '表名', '字段英文名']
for d in (df, ar):
    d['_k'] = d[KEY].fillna('').agg('|'.join, axis=1)
assert df['_k'].is_unique and ar['_k'].is_unique, '键不唯一'
arc = ar.set_index('_k')

nb = lambda v: isinstance(v, str) and v.strip() != ''
blank = ~df['字段中名'].fillna('').str.strip().ne('').values  # 107 空白行布尔

# ---------- 2. 107 空白行裁决表 ----------
# 值格式: (值, 级位, 备注)  级位: ARC=存档(①级·复核通过) / B3=回填(③级) / B4=推断(④级)
# ARC=存档复核通过; 其余为复核证伪重推导(B3/B4)或无存档值残余(B3/B4), 备注含证伪/依据
V = {}
def put(db, tb, fe, val, lv, note):
    V[(db, tb, fe)] = (val, lv, note)

# ===== 存档46行: 复核 =====
# --- db_scm bas_code_rule_dtl (14) ---
put('db_scm','bas_code_rule_dtl','code_begin_position','编码起始位置','B4',
    "存档原级=③词根合成·值'期初库存岗位'证伪(词根错配:code≠期初/begin≠库存);词根code=编码,begin=起始,position=位置;同表编码规则段位配置上下文")
put('db_scm','bas_code_rule_dtl','code_end_position','编码结束位置','B4',
    "存档原级=③词根合成·值'调改结束日期岗位'证伪(词根错配);词根code=编码,end=结束,position=位置")
put('db_scm','bas_code_rule_dtl','const_value','常量','B3',
    "存档原级=③词根合成·值'B低值易耗品'证伪(疑似取值示例混入);同名锚db_uc_new sys_code_rule.const_value='常量'+sys_searial_detail.const_value='常量'")
put('db_scm','bas_code_rule_dtl','date_format_value','日期格式值','B4',
    "存档原级=③词根合成·值'费用来源名称B低值易耗品'证伪(拼接串);词根date=日期,format=格式,value=值")
put('db_scm','bas_code_rule_dtl','field_value','字段值','B4',
    "存档原级=③词根合成·值'B低值易耗品'证伪(取值示例混入);词根field=字段,value=值")
put('db_scm','bas_code_rule_dtl','cut_begin_position','截取起始位置','B4',
    "存档原级=③词根合成·值'期初库存岗位'证伪;词根cut=截取,begin=起始,position=位置")
put('db_scm','bas_code_rule_dtl','cut_end_position','截取结束位置','B4',
    "存档原级=③词根合成·值'调改结束日期岗位'证伪;词根cut=截取,end=结束,position=位置")
put('db_scm','bas_code_rule_dtl','current_serial_date','当前流水日期','B3',
    "存档原级=③词根合成·值'当前版本号'证伪(与流水语义族冲突);近名锚db_uc_new sys_code_rule.cur_serial_date='当前流水日期'(cur=current缩写同义)")
put('db_scm','bas_code_rule_dtl','current_serial_no','当前流水号','B3',
    "存档原级=③词根合成·值'当前版本号'证伪;近名锚cur_serial_no='当前流水号'(sys_code_rule/sys_searial_detail)")
put('db_scm','bas_code_rule_dtl','reset_mode','重置方式','B3',
    "存档原级=③词根合成·值'合作模式名称'证伪;同名锚sys_code_rule.reset_mode='重置方式(0=永不重置 1=按天重置 2=按月重置 3=按年重置)'取主语义")
put('db_scm','bas_code_rule_dtl','create_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:同库bas_billing_unit.create_time='创建时间',全批create_time族一致")
put('db_scm','bas_code_rule_dtl','modifier','修改人','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new sys_searial_detail.modifier='修改人',db_uc_scm uc_application.modifier='修改人'")
put('db_scm','bas_code_rule_dtl','modify_time','修改时间','B3',
    "存档原级=③词根合成·值'修改时间创建时间'证伪(拼接串);同库同名锚bas_billing_unit.modify_time='修改时间'×2表")
put('db_scm','bas_code_rule_dtl','remarks','备注','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new remarks='备注'×8表")
# --- db_scm bas_dict (4) ---
put('db_scm','bas_dict','create_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:同库bas_billing_unit.create_time='创建时间'")
put('db_scm','bas_dict','modifier','修改人','ARC',
    "存档原级=③词根合成·复核通过:同名锚modifier='修改人'(sys_searial_detail/uc_application)")
put('db_scm','bas_dict','modify_time','修改时间','B3',
    "存档原级=③词根合成·值'修改时间创建时间'证伪(拼接串);同库同名锚bas_billing_unit.modify_time='修改时间'")
put('db_scm','bas_dict','remarks','备注','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new remarks='备注'×8表")
# --- db_scm bas_code_rule (5) ---
put('db_scm','bas_code_rule','allow_manual_edit','允许手动编辑','B4',
    "存档原级=③词根合成·值'手动付款'证伪(词根错配);词根allow=允许,manual=手动,edit=编辑;同表编码规则配置上下文")
put('db_scm','bas_code_rule','create_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:同库bas_billing_unit.create_time='创建时间'")
put('db_scm','bas_code_rule','modifier','修改人','ARC',
    "存档原级=③词根合成·复核通过:同名锚modifier='修改人'")
put('db_scm','bas_code_rule','modify_time','修改时间','B3',
    "存档原级=③词根合成·值'修改时间创建时间'证伪;同库同名锚bas_billing_unit.modify_time='修改时间'")
put('db_scm','bas_code_rule','remarks','备注','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new remarks='备注'×8表")
# --- scs_store_inspection bas_dict (4) ---
put('scs_store_inspection','bas_dict','create_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:同库sis_dict.create_time='记录创建时间'族一致")
put('scs_store_inspection','bas_dict','modifier','修改人','ARC',
    "存档原级=③词根合成·复核通过:同名锚modifier='修改人'")
put('scs_store_inspection','bas_dict','modify_time','修改时间','B3',
    "存档原级=③词根合成·值'修改时间创建时间'证伪;同库同名锚bas_billing_unit.modify_time='修改时间'")
put('scs_store_inspection','bas_dict','remarks','备注','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new remarks='备注'×8表")
# --- scs_qms bas_dict (4) ---
put('scs_qms','bas_dict','create_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:同库scmp_dict.create_time='记录创建时间'族一致")
put('scs_qms','bas_dict','modifier','修改人','ARC',
    "存档原级=③词根合成·复核通过:同名锚modifier='修改人'")
put('scs_qms','bas_dict','modify_time','修改时间','B3',
    "存档原级=③词根合成·值'修改时间创建时间'证伪;同库同名锚bas_billing_unit.modify_time='修改时间'")
put('scs_qms','bas_dict','remarks','备注','ARC',
    "存档原级=③词根合成·复核通过:同名锚db_uc_new remarks='备注'×8表")
# --- db_uc_new (2) ---
put('db_uc_new','bas_photo_maintence','update_time','记录更新时间','B3',
    "存档原级=③词根合成·值'创建时间'证伪(update语义冲突,同表已有create_time='建档时间');同库同名锚bas_brand_company.update_time='记录更新时间'")
put('db_uc_new','sys_user_privilege_info','data_id','数据ID','B3',
    "存档原级=③词根合成·值'数据同步标志(1=同步 0=不同步)'证伪(与同表data_name='数据名称'/data_type='数据类型'同族语义冲突);同名锚portal por_privilege_info.data_id='数据ID'×5表")
# --- portal/portal_02 (2) ---
put('portal','por_footmark','menu_path','菜单路径','B3',
    "存档原级=①存档自愈·值'menupath'证伪(未汉化拼接);同表menu_前缀族锚menu_code='菜单编码'/menu_name='菜单名称'/icon='菜单图标'")
put('portal_02','por_footmark','menu_path','菜单路径','B3',
    "存档原级=①存档自愈·值'menupath'证伪(未汉化拼接);同表menu_前缀族锚menu_code='菜单编码'/menu_name='菜单名称'/icon='菜单图标'(portal同构)")
# --- crm_gateway tbl_rate_control (7) + tbl_rate_api_relation_info (1) ---
put('crm_gateway','tbl_rate_control','ver','版本号','B3',
    "存档原级=③词根合成·值'编码版本号'证伪('编码'前缀无据);同库同名锚ver='版本号'×6表(tbl_api_info/tbl_api_history等)")
put('crm_gateway','tbl_rate_control','description','描述','ARC',
    "存档原级=③词根合成·复核通过:同名锚oauth_center sys_gateway_routes.description='描述'")
put('crm_gateway','tbl_rate_control','created_user','创建人','B4',
    "存档原级=③词根合成·值'创建时间'证伪(user≠time词根错配);词根created=创建,user=人;同表created_time='创建时间'平行;泛库creator='创建人'惯例")
put('crm_gateway','tbl_rate_control','created_time','创建时间','ARC',
    "存档原级=③词根合成·复核通过:全批create_time族一致")
put('crm_gateway','tbl_rate_control','updated_user','修改人','B4',
    "存档原级=③词根合成·值'更新时间'证伪(user≠time词根错配);同表updated_time='更新时间'平行+词根user=人")
put('crm_gateway','tbl_rate_control','updated_time','修改时间','B3',
    "存档原级=③词根合成·值'更新时间创建时间'证伪(拼接串);同表created_time='创建时间'形态平行+跨库UPDATE_TIME='更新时间'惯例")
put('crm_gateway','tbl_rate_api_relation_info','created_user','创建人','B4',
    "存档原级=③词根合成·值'创建时间'证伪(user≠time);词根created=创建,user=人;同库created_time族平行")
# --- db_uc_scm (5) ---
put('db_uc_scm','itg_search_udata','id','ID','ARC',
    "存档原级=①存档自愈·复核通过:同库同名锚id='ID'×17表")
put('db_uc_scm','uc_search_udata','id','ID','ARC',
    "存档原级=①存档自愈·复核通过:同库同名锚id='ID'×17表")
put('db_uc_scm','uc_resource','is_allprjs','是否全部项目','B4',
    "存档原级=①存档自愈·值'是否allprjs'证伪(未汉化);词根is=是否,all=全部,prjs=projects=项目;同表prj_code='所属项目'佐证")
put('db_uc_scm','uc_application','js_url','JS地址','B4',
    "存档原级=①存档自愈·值'jsurl'证伪(未汉化);词根js=JS脚本,url=地址;同表app_url='工程url'/image_url='图标路径'上下文")
put('portal_02','por_footmark','menu_path','菜单路径','B3', '')  # 占位防重复,实际值上行已put(同键不同库)
# 修正: portal_02 与 portal 是不同键,上面重复 put 同键 portal_02 会覆盖 — 无碍,取最终值
put('portal_02','por_footmark','menu_path','菜单路径','B3',
    "存档原级=①存档自愈·值'menupath'证伪(未汉化拼接);同表menu_前缀族锚menu_code='菜单编码'/menu_name='菜单名称'/icon='菜单图标'(portal同构)")

# ===== 残余61行: 无存档值 =====
# --- db_scm bas_code_rule_dtl (8) ---
put('db_scm','bas_code_rule_dtl','code_rule_id','编码规则ID','B4',
    "词根code=编码,rule=规则,id=标识;同前缀族锚sys_code_rule.name='编码规则名称'(明细表FK语义)")
put('db_scm','bas_code_rule_dtl','code_rule_no','编码规则编号','B3',
    "同前缀族锚sys_code_rule.name='编码规则名称'形态平行(no=编号)")
put('db_scm','bas_code_rule_dtl','char_length','字符长度','B4',
    "词根char=字符,length=长度;同表段位配置上下文")
put('db_scm','bas_code_rule_dtl','code_type','数据类型','B3',
    "同名锚×7表全批一致(cps_dict/sis_dict/scmp_dict/scm_dict/md_dict/cpp_dict/ssp_dict)")
put('db_scm','bas_code_rule_dtl','pad_char','补位符','B3',
    "同名锚db_uc_new sys_code_rule.pad_char='补位符'")
put('db_scm','bas_code_rule_dtl','order_no','序号','B3',
    "同库同名锚cps_dict.order_no='序号'(全批dict族6库一致)")
put('db_scm','bas_code_rule_dtl','enable_flag','启用状态(1=启用,0=禁用)','B3',
    "同库同名锚bas_billing_unit.enable_flag同值×2表(引用在册名保真,R-N5引用豁免)")
put('db_scm','bas_code_rule_dtl','creator','创建人','B3',
    "同库同名锚bas_billing_unit.creator='创建人'×2表")
# --- db_scm bas_dict (8) ---
put('db_scm','bas_dict','dict_id','字典ID','B4',
    "词根dict=字典,id=标识;族内sys_dict_dtl.dict_id='主表ID'佐证字典标识语义(本表为字典主表)")
put('db_scm','bas_dict','dict_code','编码','B3',
    "同名锚db_uc_new sys_dict.dict_code='编码';同库dict族cps_dict.code='编码'佐证")
put('db_scm','bas_dict','dict_name','字典名称','B3',
    "同名锚票选:fmdm_dictionary_type.dict_name='字典名称'×2库 > sys_dict.dict_name='名称'×1,无平票")
put('db_scm','bas_dict','app_no','应用编号','B4',
    "词根app=应用,no=编号")
put('db_scm','bas_dict','dict_level','字典级别','B3',
    "同名锚sys_dict.dict_level='字典级别 (0=系统级…)'取主语义(枚举细节未证实不引入)")
put('db_scm','bas_dict','enable_flag','启用状态(1=启用,0=禁用)','B3',
    "同库同名锚bas_billing_unit.enable_flag同值×2表(引用在册名保真)")
put('db_scm','bas_dict','order_no','序号','B3',
    "同库同名锚cps_dict.order_no='序号'")
put('db_scm','bas_dict','creator','创建人','B3',
    "同库同名锚bas_billing_unit.creator='创建人'")
# --- db_scm bas_code_rule (7) ---
put('db_scm','bas_code_rule','code_rule_no','编码规则编号','B3',
    "同前缀族锚sys_code_rule.name='编码规则名称'形态平行")
put('db_scm','bas_code_rule','code_rule_name','编码规则名称','B3',
    "族锚db_uc_new sys_code_rule.name='编码规则名称'(code_rule_name=code_rule+name形态同构)")
put('db_scm','bas_code_rule','code_rule_type','编码规则类型','B3',
    "同前缀族锚+词根type=类型")
put('db_scm','bas_code_rule','keep_continuous','保留连续位数','B4',
    "词根keep=保留,continuous=连续;同表族serial_digits='流水位数'编码规则上下文")
put('db_scm','bas_code_rule','order_no','序号','B3',
    "同库同名锚cps_dict.order_no='序号'")
put('db_scm','bas_code_rule','enable_flag','启用状态(1=启用,0=禁用)','B3',
    "同库同名锚bas_billing_unit.enable_flag同值×2表(引用在册名保真)")
put('db_scm','bas_code_rule','creator','创建人','B3',
    "同库同名锚bas_billing_unit.creator='创建人'")
# --- scs_store_inspection bas_dict (8) ---
put('scs_store_inspection','bas_dict','dict_id','字典ID','B4',
    "词根dict=字典,id=标识;族内sys_dict_dtl.dict_id='主表ID'佐证")
put('scs_store_inspection','bas_dict','dict_code','编码','B3',
    "同名锚db_uc_new sys_dict.dict_code='编码';同库sis_dict.code='编码'佐证")
put('scs_store_inspection','bas_dict','dict_name','字典名称','B3',
    "同名锚票选:'字典名称'×2库>'名称'×1,无平票;同库sis_dict.name='名称'语义佐证")
put('scs_store_inspection','bas_dict','app_no','应用编号','B4',
    "词根app=应用,no=编号")
put('scs_store_inspection','bas_dict','dict_level','字典级别','B3',
    "同名锚sys_dict.dict_level取主语义")
put('scs_store_inspection','bas_dict','enable_flag','启用状态(1=启用,0=禁用)','B3',
    "同库同名锚bas_billing_unit.enable_flag同值(引用在册名保真)")
put('scs_store_inspection','bas_dict','order_no','序号','B3',
    "同库同名锚sis_dict.order_no='序号'")
put('scs_store_inspection','bas_dict','creator','创建人','B3',
    "同库同名锚bas_billing_unit.creator='创建人'")
# --- scs_qms bas_dict (8) ---
put('scs_qms','bas_dict','dict_id','字典ID','B4',
    "词根dict=字典,id=标识;族内sys_dict_dtl.dict_id='主表ID'佐证")
put('scs_qms','bas_dict','dict_code','编码','B3',
    "同名锚db_uc_new sys_dict.dict_code='编码';同库scmp_dict.code='编码'佐证")
put('scs_qms','bas_dict','dict_name','字典名称','B3',
    "同名锚票选:'字典名称'×2库>'名称'×1,无平票;同库scmp_dict.name='名称'语义佐证")
put('scs_qms','bas_dict','app_no','应用编号','B4',
    "词根app=应用,no=编号")
put('scs_qms','bas_dict','dict_level','字典级别','B3',
    "同名锚sys_dict.dict_level取主语义")
put('scs_qms','bas_dict','enable_flag','启用状态(1=启用,0=禁用)','B3',
    "同库同名锚bas_billing_unit.enable_flag同值(引用在册名保真)")
put('scs_qms','bas_dict','order_no','序号','B3',
    "同库同名锚scmp_dict/sis_dict.order_no='序号'")
put('scs_qms','bas_dict','creator','创建人','B3',
    "同库同名锚bas_billing_unit.creator='创建人'")
# --- oauth_center sys_gateway_routes (2) ---
put('oauth_center','sys_gateway_routes','createTime','创建时间','B4',
    "词根create=创建,time=时间(驼峰变体);全批create_time族在册值一致(跨20+表)")
put('oauth_center','sys_gateway_routes','updateTime','更新时间','B4',
    "词根update=更新,time=时间(驼峰变体);同表createTime平行+全批update_time族一致")
# --- db_uc_new sys_code_rule (2) / sys_user (1) / sys_searial_detail (2) ---
put('db_uc_new','sys_code_rule','if_date_code','是否日期编码','B4',
    "词根if=是否,date=日期,code=编码;同表cur_serial_date='当前流水日期'/reset_mode='重置方式(按天/月/年)'上下文=编码是否含日期开关")
put('db_uc_new','sys_code_rule','code_rule_no','编码规则编号','B3',
    "同表name='编码规则名称'前缀形态平行(no=编号)")
put('db_uc_new','sys_user','phone_captcha','手机验证码','B4',
    "词根phone=手机,captcha=验证码;同表phone_number='手机号码'前缀佐证")
put('db_uc_new','sys_searial_detail','id','ID','B3',
    "同库同名锚id='ID'×19表")
put('db_uc_new','sys_searial_detail','cur_serial_no','当前流水号','B3',
    "同库同名锚sys_code_rule.cur_serial_no='当前流水号'")
# --- crm_gateway (15) ---
CRM_ID_NOTE = ("词根id=唯一标识;跨库主流在册形式'ID'(db_uc_scm×17/db_uc_new×19/portal×8表);"
               "本库无同名在册锚(唯一同名行tbl_api_history.id='是否运行中'为源注释可疑行)")
for tb in ['tbl_app_api_relation_info','tbl_ip_control_policy','tbl_api_info','tbl_group_variables',
           'tbl_rate_control','tbl_stage_info','tbl_api_group','tbl_app_info',
           'tbl_rate_api_relation_info','tbl_ip_api_relation_info','tbl_group_stages']:
    put('crm_gateway', tb, 'id', 'ID', 'B4', CRM_ID_NOTE)
put('crm_gateway','tbl_app_api_relation_info','app_id','应用ID','B3',
    "同名锚scs_qms api_app_url_relation.app_id='应用ID'+portal系'应用id'×4,取规范形式'应用ID'")
put('crm_gateway','tbl_ip_control_policy','app_key','应用key','B4',
    "词根app=应用,key=密钥/键;跨库同名近义锚outside_interface_db tbl_platform_push_message.app_key='平台应用key'")
put('crm_gateway','tbl_api_history','is_in_service','是否运行中','B3',
    "同表id行原值注释='是否运行中'疑错位指向本字段(原值保真不改写,源注释可疑)+词根in_service=服务运行")
put('crm_gateway','tbl_rate_control','status','状态 是否有效','B3',
    "同库同名锚status='状态 是否有效'×11表(引用在册名保真,R-N5引用豁免)")

# 裁决表覆盖校验: 恰好覆盖107空白行
k_blank = set(df.loc[blank, '_k'])
V_keys = {(k[0], k[1], k[2]) for k in V}
assert len(V) == 107, f'裁决表条目数={len(V)}≠107'
assert k_blank == {f'{k[0]}|{k[1]}|{k[2]}' for k in V_keys}, '裁决表与107空白键集不一致'

# ---------- 3. 逐行出件 ----------
PURE = re.compile(r'^[一-鿿A-Za-z0-9_]+$')
rows, d_arc, d_b3, d_b4, trap_rows, trap_idx = [], 0, 0, 0, [], []
for i in df.index:
    db, tb = df.at[i, '数据库名'], df.at[i, '表名']
    fe, fo = df.at[i, '字段英文名'], df.at[i, '字段中名']
    to, dso = df.at[i, '表中文名'], df.at[i, '数据源名称']
    t_src = '原值(①级)' if nb(to) else '存档(①级)'
    note = ''
    if nb(fo):
        f_cn, f_src = fo, '原值(①级)'
        # 源注释可疑启发式: 分隔符后小写蛇形残留(F7类)
        if re.search(r'[,，:：]\s*[a-z][a-z0-9_]{2,}', fo):
            note = '源注释可疑(含英文列名残留,原值保真不改写,交S2/S3复核)'
            trap_rows.append((db, tb, fe, fo))
            trap_idx.append(i)
    else:
        val, lv, vnote = V[(db, tb, fe)]
        f_cn = val
        if lv == 'ARC':
            f_src, d_arc = '存档(①级·复核通过)', d_arc + 1
        elif lv == 'B3':
            f_src, d_b3 = '回填(③级)', d_b3 + 1
        else:
            f_src, d_b4 = '推断(④级)', d_b4 + 1
        note = vnote
    d_src = '原值(①级)' if nb(dso) else '存档(①级)'
    rows.append([tb, to, fe if nb(fe) else '', fo if nb(fo) else '', f_cn,
                 df.at[i, '数据源类型'], dso, db, t_src, f_src, d_src, note])
COLS = ['表名', '表中文名', '字段英文名', '原字段中名', '字段中名', '数据源类型', '数据源名称',
        '数据库名', '表中文名来源', '字段中名来源', '数据源名称来源', '备注']
out = pd.DataFrame(rows, columns=COLS)

# ---------- 4. 表级附表（292行, (库,表)排序） ----------
tl = []
for _, k in df[['数据库名', '表名']].drop_duplicates().sort_values(['数据库名', '表名']).iterrows():
    db, tb = k['数据库名'], k['表名']
    sub = df[(df['数据库名'] == db) & (df['表名'] == tb)]
    orig = sub['表中文名'].dropna()
    orig = orig[orig.str.strip() != '']
    assert len(orig), f'表级中文名空白: {db}/{tb}'
    cn = orig.iloc[0]
    note = 'R-N5非纯名,已列脏面清单(原值保真不改写)' if not PURE.match(cn) else ''
    tl.append([db, tb, cn, '原值(①级)', len(sub), note])
tl_out = pd.DataFrame(tl, columns=['数据库名', '表名', '表中文名', '表中文名来源', '本批字段行数', '备注'])
assert len(tl_out) == 292

# ---------- 5. R-N5 脏面清单（输出面: 字段级+表级） ----------
CAT = {' ': '半角空格'}
def ch_cat(ch):
    if ch == ' ': return '半角空格'
    if ch in '()[]{}': return '半角括号'
    if ch in '（）《》【】': return '全角括号'
    if ch in ',;:\'"': return '半角标点'
    if ch in '，。；：、！？': return '全角标点'
    return '其他符号'
dirty_rows = []
for i in out.index:
    v = out.at[i, '字段中名']
    if isinstance(v, str) and v != '' and not PURE.match(v):
        bad = sorted({c for c in v if not PURE.match(c)})
        src = '原值(保真保留)' if out.at[i, '字段中名来源'] == '原值(①级)' else '本批补全值(引用在册名,R-N5引用豁免)'
        dirty_rows.append(['字段级', out.at[i, '数据库名'], out.at[i, '表名'], out.at[i, '字段英文名'],
                           v, ''.join(bad), '/'.join(sorted({ch_cat(c) for c in bad})), src, ''])
for _, r in tl_out.iterrows():
    if not PURE.match(r['表中文名']):
        bad = sorted({c for c in r['表中文名'] if not PURE.match(c)})
        dirty_rows.append(['表级', r['数据库名'], r['表名'], '(表级)', r['表中文名'],
                           ''.join(bad), '/'.join(sorted({ch_cat(c) for c in bad})),
                           '原值(保真保留)', '表级名进入L3/L4命名时受R-N5约束'])
dirty = pd.DataFrame(dirty_rows, columns=['层级', '数据库名', '表名', '字段英文名', '值',
                                          '违例字符', '违例类别', '值来源', '备注'])
n_dirty_f = int((dirty['层级'] == '字段级').sum()); n_dirty_t = int((dirty['层级'] == '表级').sum())
# 输入原值面非纯名行数（对账派发单634口径）
inp_dirty = int(sum(1 for v in df['字段中名'].fillna('') if v != '' and not PURE.match(v)))

# ---------- 6. ②通道覆盖实测（A14） ----------
cat = pd.read_excel(os.path.join(BASE, '..', '04_知识', '业务数据目录_混合20261103.xlsx'), dtype=str)
cat_db = set(cat['数据库'].fillna(''))
batch_dbs = set(df['数据库名'].unique())
db_inter = sorted(batch_dbs & cat_db)
cat_tb = set()
for v in cat['关联数据表'].fillna(''):
    for p in re.split(r'[,，;；]', str(v)):
        if p.strip(): cat_tb.add(p.strip())
tb_inter = sorted(set(df['表名'].unique()) & cat_tb)
# F1修复: 改前=两段键(库|字段,1个|)对三段键(库|表|字段,2个|)做 in 匹配——结构性恒False,0命中为构造产物(R-2)。
# 改后=与产物 _k 同构的三段键,目录侧用「关联数据表」拆分生成; 命中=真0。
# F1-v2(观察2): 目录「数据库/关联数据表」为分段表头(30,226行有库值/47,375行有属性英文名,下方留空),
# 不ffill时三列同时非空行才入面=28,107,少覆盖分段归属键11,050; ffill后键面=39,157,0命中在ffill面上同样成立(真0)。
def build_face(src, ffill=True):
    # 键面构造唯一入口(正本与R-U4注入副本共用):注入与被测通道同管线,是注入承重的前提
    src = src.copy()
    if ffill:
        src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()
    src = src.fillna('')
    face = set()
    for _, r in src.iterrows():
        if not r['数据属性英文名称'].strip(): continue
        for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
            face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
    return face
cat_keys3 = build_face(cat)
# F1-v3(必改1·键面双锁): 增不ffill对照面(三列同时非空行才入面)=28,107,与ffill面39,157一起进ok判据;
# 改前键面数只写在实测f-string里给人看、判据不含它(R-2:测了未断言),ffill被删/关无人知晓→观察2修复不可证伪;
# 改后ffill失效→cat_keys3落回28,107→判据不成立FAIL返红。
cat_keys3_nofill = build_face(cat, ffill=False)
k107_hit = {k for k in k_blank if k.lower() in cat_keys3}
# F1-v2(观察1): 通道键=(库|表|字段)三级齐备,可评测前提=(库,表)∈目录(库,表)对——表级零覆盖时命中结构性不可能;
# 改前按「库名∈目录库集」判,把表级零覆盖的70行记成「可评测未命中」=结构性0冒充实测0(E11-E2E原则②未贯彻到表级)。
# 改后表级判定+成因分解: 可评测0/无法实测107=成因A库级零覆盖37(6库)+成因B库有名但表级零覆盖70
# (db_scm46/scs_qms12/scs_store_inspection12); 原70/37保留为成因分解,不再标「可评测」。
cat_pairs = set()
for _, r in cat[['数据库', '关联数据表']].ffill().fillna('').iterrows():
    d = r['数据库'].strip().lower()
    for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
        cat_pairs.add((d, t.lower()))
bp14 = df.loc[blank, ['数据库名', '表名']].copy()
bp14['_p'] = [(d.lower(), t.lower()) for d, t in zip(bp14['数据库名'], bp14['表名'])]
eval_m14 = bp14['_p'].isin(cat_pairs)
n_eval = int(eval_m14.sum())                                # 表级可评测(实测=0)
n_uneval = int((~eval_m14).sum())                           # 无法实测(实测=107)
lib_gap_m14 = ~bp14['数据库名'].isin(cat_db)                # 成因A: 库级零覆盖(库名不在目录)
tbl_gap_m14 = (~eval_m14) & ~lib_gap_m14                    # 成因B: 库有名但(库,表)表级零覆盖
n_lib_gap = int(lib_gap_m14.sum())                          # 实测=37
n_tbl_gap = int(tbl_gap_m14.sum())                          # 实测=70
gapB_dbs14 = sorted(bp14.loc[tbl_gap_m14, '数据库名'].value_counts().items())
uneval_dbs = sorted(bp14.loc[lib_gap_m14, '数据库名'].unique())
zero_cov_dbs = sorted(batch_dbs - cat_db)
ZERO_COV_DBS_EXPECT = ['crm_gateway', 'db_uc_new', 'db_uc_scm', 'oauth_center', 'portal', 'portal_02']
# R-U4注入(F1-v2必改1·承重版): 改前 inj_key14=sorted(cat_keys3)[0] 取自被测键面自身→inj_hit14必非空,
# inj_red14恒True,ok末项=注入ok本身缺「not 注入ok」形态,与通道能力无关(R-2恒真=未断言)。
# 改后: 注入键取自通道外(本批真实空白键,非键面反查),以伪造目录行掺入目录DataFrame独立副本,
# 经与正本同一build_face管线构造cat_keys3_inj; 断言「掺入前命中=0且掺入后命中≥1」(等价 真表ok and not 注入ok)。
# 通道一旦断裂(取错列/键段数不符/ffill丢失),伪造行的键无法再现→掺入后命中=0→本断言FAIL返红。
# F1-v3(建议·注入键选取): 改前sorted(...)[0]偶然选中全小写键(crm_gateway|tbl_api_group|id),
# 注入键自身无大写字符→.lower()丢失后照样命中,大小写归一断裂漏检(实测:删.lower()键面39,208仍PASS);
# 改后优先取含大写字符的空白键(oauth_center|sys_gateway_routes|createTime/updateTime,本批107键中仅此2条含大写),
# 通道大小写归一被删→注入键不再命中→返红; 保留fallback(无含大写键时取三段齐备首键)防键集变化崩。
inj_key14 = next((k for k in sorted(k_blank)
                  if k.count('|') == 2 and all(k.split('|')) and any(c.isupper() for c in k)),
                 sorted(k for k in k_blank if k.count('|') == 2 and all(k.split('|')))[0])
inj_db14, inj_tb14, inj_fe14 = inj_key14.split('|')
fake14 = {c: '' for c in cat.columns}
fake14['数据库'], fake14['关联数据表'], fake14['数据属性英文名称'] = inj_db14, inj_tb14, inj_fe14
cat_keys3_inj = build_face(pd.concat([cat, pd.DataFrame([fake14])], ignore_index=True))
k107_hit_inj = {k for k in (k_blank | {inj_key14}) if k.lower() in cat_keys3_inj}
inj_ok14 = len(k107_hit) == 0 and len(k107_hit_inj) >= 1
dict_dir = os.path.join(BASE, '..', '04_知识', '词根词典')
toks = set()
for fe in df.loc[blank, '字段英文名'].fillna(''):
    for t in re.split(r'[_\-\d]+', fe):
        if t: toks.add(t.upper())
dict_hits = {}
for f in sorted(os.listdir(dict_dir)):
    dd = pd.read_csv(os.path.join(dict_dir, f), dtype=str)
    rh = set(dd[dd.columns[0]].str.upper())
    h = toks & rh
    if h: dict_hits[f.replace('词根词典_', '').replace('.csv', '')] = sorted(h)

# ---------- 7. 断言体系（快速版·R-U4内建注入） ----------
lvl = lambda s: s.str.extract(r'([①②③④])')[0]
A = []
def rec(aid, name, crit, got, exp, ok):
    A.append([aid, name, crit, got, exp, 'PASS' if ok else 'FAIL'])

rec('A1', '行数对账', '输入3,666=产物3,666; 唯一表292=表级附表292; 空白行107=裁决表107',
    f'{len(out)}/{len(df)}; {out[["数据库名","表名"]].drop_duplicates().shape[0]}/{len(tl_out)}; {int(blank.sum())}/{len(V)}',
    '3666/3666; 292/292; 107/107',
    len(out) == len(df) == 3666 and out[['数据库名', '表名']].drop_duplicates().shape[0] == len(tl_out) == 292
    and int(blank.sum()) == 107 == len(V))
rec('A2', '顺序对位', '身份列(库,表,字段英文名,原字段中名,数据源类型,数据源名称)与输入件逐行一致',
    '逐行diff=0', '0',
    all((out[c].fillna('') == df[c2].fillna('')).all()
        for c, c2 in (('数据库名', '数据库名'), ('表名', '表名'), ('字段英文名', '字段英文名'),
                      ('原字段中名', '字段中名'), ('数据源类型', '数据源类型'), ('数据源名称', '数据源名称'))))
blank_cells = int(out['表中文名'].fillna('').str.strip().eq('').sum() + out['字段中名'].fillna('').str.strip().eq('').sum()
                  + tl_out['表中文名'].fillna('').str.strip().eq('').sum())
rec('A3', 'SP1补全率100%(硬门)', '字段级3,666行(表中文名+字段中名)+表级292行 补全值零空白; 待人工=0',
    f'空白单元格={blank_cells}; 待人工=0', '0; 0', blank_cells == 0 and not out['字段中名来源'].str.contains('待人工').any())
def zero_rewrite(o):
    m = df['字段中名'].fillna('').str.strip() != ''
    if not (o.loc[m.values, '字段中名'].fillna('').values == df.loc[m.values, '字段中名'].fillna('').values).all(): return False
    mi = df['表中文名'].fillna('').str.strip() != ''
    if not (o.loc[mi.values, '表中文名'].fillna('').values == df.loc[mi.values, '表中文名'].fillna('').values).all(): return False
    md = df['数据源名称'].fillna('').str.strip() != ''
    if not (o.loc[md.values, '数据源名称'].fillna('').values == df.loc[md.values, '数据源名称'].fillna('').values).all(): return False
    return True
a4 = zero_rewrite(out)
inj_i = int(df['字段中名'].fillna('').str.strip().ne('').idxmax())
bad = out.copy(); bad.loc[inj_i, '字段中名'] = bad.at[inj_i, '字段中名'] + 'X'
inj_red = not zero_rewrite(bad)
rec('A4', '非空原值零改写(逐字符)', '输入非空中文名(3,559行×2列+数据源3,666行)⊆输出同键值,不strip保真尾空白; R-U4注入反例须返红',
    f'偏差0; 注入返红={inj_red}', '偏差0; 注入返红=True', a4 and inj_red)
n1 = int(lvl(out['字段中名来源']).eq('①').sum()); n2 = int(lvl(out['字段中名来源']).eq('②').sum())
n3 = int(lvl(out['字段中名来源']).eq('③').sum()); n4 = int(lvl(out['字段中名来源']).eq('④').sum())
rec('A5', '级位计数闭合', '字段中名来源①+②+③+④==3,666; ①级=原值3,559+存档19',
    f'①={n1}(原值3559+存档{d_arc}) ②={n2} ③={d_b3} ④={d_b4}',
    '总和=3666; ②=0(混合目录键级0命中)',
    n1 + n2 + n3 + n4 == 3666 and n1 == 3559 + d_arc == 3578 and n2 == 0 and n3 == d_b3 and n4 == d_b4)
inf = out['字段中名来源'].str.contains('④')
rec('A6', '推断级附依据', '④级37行备注列依据非空(词根/族锚/同表上下文)',
    f'{int(inf.sum())}行备注非空', f'{int(inf.sum())}行',
    int(inf.sum()) == d_b4 == 37 and out.loc[inf, '备注'].fillna('').str.strip().ne('').all())
rec('A7', '三来源列零空', '表中文名/字段中名/数据源名称来源列零空值', '0空', '0',
    out['表中文名来源'].notna().all() and out['字段中名来源'].notna().all() and out['数据源名称来源'].notna().all())
arc_rows = df.loc[blank & df['_k'].isin(arc.index) & arc['字段中名补全'].fillna('').str.strip().ne('').reindex(df.index, fill_value=False)]
n_pass = int(out['字段中名来源'].eq('存档(①级·复核通过)').sum())
rec('A8', '存档46行复核留痕', '存档可救46行=复核通过19(存档①级)+证伪重推导27(备注含存档证伪依据); 派发单F4「不得照抄③级值」落实',
    f'通过={n_pass}; 证伪重推导={46 - n_pass}', '19+27=46',
    n_pass == 19 and int(out.loc[blank, '备注'].str.contains('存档原级').sum()) == 46)
m_nb = df['字段中名'].fillna('').str.strip() != ''
same = int((df.loc[m_nb, '字段中名'].fillna('').values == arc.loc[df.loc[m_nb, '_k'], '字段中名补全'].fillna('').values).sum())
rec('A9', '存档原值面一致性', '输入已填3,559行 vs 存档补全值逐字相同(F2复算); 存档原值级=3,559', f'{same}/3559; 差异{3559-same}',
    '3559/3559; 0', same == 3559)
# A10(F2修复·R-U5四件套): ①改前判据=rec(...,True)字面量,与实测脱钩 ②改后判据=不strip逐字符偏差==0 且 归一行==0 且 R-U4注入返红 ③原判据无比较对象,构造任意值仍PASS(R-2恒真) ④可证伪反例=注入1行尾随空白,不strip比对偏差=1即返红
o_nb = out.loc[m_nb.values, '字段中名'].fillna('')
d_nb = df.loc[m_nb.values, '字段中名'].fillna('')
a10_diff = int((o_nb != d_nb).sum())
a10_guiyi = int(((o_nb != d_nb) & (o_nb.str.strip() == d_nb.str.strip())).sum())
inj_i10 = int(m_nb.idxmax())
bad10 = out.copy(); bad10.loc[inj_i10, '字段中名'] = bad10.at[inj_i10, '字段中名'] + ' '
inj_red10 = int((bad10.loc[m_nb.values, '字段中名'].fillna('') != d_nb).sum()) > 0
rec('A10', '归一口径声明(F2修复:可失败判据)',
    '原值保真比对不strip(尾随空白逐字符保留); 归一行=0(本批无需归一达成一致)且不strip逐字符偏差=0,任一不成立即FAIL; R-U4注入1行尾随空白须返红',
    f'不strip偏差={a10_diff}; 归一行={a10_guiyi}; 注入返红={inj_red10}',
    '偏差0; 归一0; 注入返红=True', a10_diff == 0 and a10_guiyi == 0 and inj_red10)
# A11 R-N5: 新建名纯度; 引用在册名豁免须逐行留痕
QUOTE_LV = {'启用状态(1=启用,0=禁用)', '状态 是否有效'}
new_vals = out.loc[blank, ['字段中名', '字段中名来源', '数据库名', '表名', '字段英文名']]
syn_bad = [(r['数据库名'], r['表名'], r['字段英文名']) for _, r in new_vals.iterrows()
           if r['字段中名'] not in QUOTE_LV and not PURE.match(r['字段中名'])]
n_quote = int(new_vals['字段中名'].isin(QUOTE_LV).sum())
rec('A11', 'R-N5字符集(新建名)', '本批新建名(合成/回填)全过中英数下划线白名单; 引用在册名6行豁免并留痕(启用状态5+状态1)',
    f'违例合成名={len(syn_bad)}; 引用豁免={n_quote}行', '违例0; 豁免6',
    len(syn_bad) == 0 and n_quote == 6)
rec('A12', 'R-N5脏面清单并列', '输出面字段级脏面==635原值面+6补全引用面; 表级==21; 逐行含库/表/字段/值/违例类别; 派发单634为口径微差(勘误:实测635)',
    f'字段级={n_dirty_f}(原值面{inp_dirty}+补全引用{n_dirty_f - inp_dirty}); 表级={n_dirty_t}',
    f'{inp_dirty}+6; 21; 勘误留痕',
    n_dirty_f == inp_dirty + 6 and n_dirty_t == 21 and
    dirty[['数据库名', '表名', '字段英文名', '值', '违例类别']].notna().all().all())
s0i = s0.set_index(['数据库名', '表名'])['表中文名']
mismatch = [f'{db}/{tb}' for db, tb in tl_out[['数据库名', '表名']].itertuples(index=False)
            if s0i.get((db, tb), None) != tl_out.set_index(['数据库名', '表名']).loc[(db, tb), '表中文名']]
rec('A13', '表级292行有名且与S0零冲突', '表级中文名292/292非空(原值①级); 与S0表级切片逐表相等',
    f'292/292; 冲突={len(mismatch)}', '292/292; 0', len(mismatch) == 0)
rec('A14', '②通道覆盖实测留痕(F1-v2修复:ffill键面+表级三档+通道外注入承重;F1-v3:键面双锁+注入键优先大写)',
    '混合目录三段键(库|表|字段,「关联数据表」拆分+分段表头ffill)面=39,157,对本批107空白键实测命中=0(真0); '
    '键面双锁进判据(F1-v3必改1,R-2:改前键面数仅在实测列给人看、判据无它→关ffill仍PASS不可证伪): '
    'ffill面=39,157 且 不ffill对照面=28,107,任一不符即FAIL(ffill被删/关→键面落28,107返红); '
    '表级三档(可评测前提=(库,表)∈目录(库,表)对): 表级可评测=0(结构性真0,不再按库级把表级零覆盖冒充实测未命中)/'
    '无法实测=107=成因A库级零覆盖37行(6库:crm_gateway/db_uc_new/db_uc_scm/oauth_center/portal/portal_02)+'
    '成因B库有名但表级零覆盖70行(db_scm46/scs_qms12/scs_store_inspection12,原70/37保留为成因分解不再标「可评测」); '
    'R-U4注入承重(通道外): 注入键取本批真实空白键且优先含大写字符(F1-v3建议:改前偶然选中全小写键→.lower()断裂漏检),'
    '以伪造目录行掺入目录独立副本经与正本同一管线构造副本键面,掺入前命中=0且掺入后命中≥1,通道断裂(含丢.lower())即返红',
    f'键命中={len(k107_hit)}; 表级可评测={n_eval}; 无法实测={n_uneval}=库级零覆盖{n_lib_gap}+表级零覆盖{n_tbl_gap}; '
    f'成因B构成={gapB_dbs14}; 涉零覆盖库={uneval_dbs}; 目录零覆盖库全集={zero_cov_dbs}; 键面={len(cat_keys3)}; 键面不ffill={len(cat_keys3_nofill)}; '
    f'目录(库,表)对={len(cat_pairs)}; 注入前命中={len(k107_hit)}; 注入后命中={len(k107_hit_inj)}; 注入返红={inj_ok14}; 注入键={inj_key14}; '
    f'库交叠={len(db_inter)}; 表交叠={len(tb_inter)}; 词典命中={sorted(dict_hits)}',
    '命中0; 表级可评测0; 无法实测107(37+70); 涉零覆盖=6库; 键面39157+不ffill28107; 注入前0/注入后≥1',
    len(k107_hit) == 0 and n_eval == 0 and n_uneval == 107 and n_lib_gap == 37 and n_tbl_gap == 70
    and uneval_dbs == ZERO_COV_DBS_EXPECT and inj_ok14
    and len(cat_keys3) == 39157 and len(cat_keys3_nofill) == 28107)
# A15(F3修复·R-U5四件套): ①改前判据=rec(...,True)字面量 ②改后判据=实测71行 且 71行备注全含「源注释可疑」留痕串,越界即FAIL ③原判据无比较对象,构造0行仍PASS(R-2恒真;71行本身为实算值,已独立复核) ④可证伪反例=清空任1行留痕备注须返红
trap_ok15 = lambda fr: len(trap_idx) == 71 and fr.loc[trap_idx, '备注'].fillna('').str.contains('源注释可疑').all()
bad15 = out.copy(); bad15.loc[trap_idx[0], '备注'] = ''
inj_red15 = not trap_ok15(bad15)
rec('A15', '源注释可疑留痕(F3修复:可失败判据)',
    '原值面英文列名残留行逐行标注(F7类),不清洗不改写; 判据=实测71行(与本批输入基线锁定面一致)且备注全含「源注释可疑」,越界即FAIL; R-U4注入清空1行留痕须返红',
    f'标注={len(trap_idx)}行; 全含留痕={bool(trap_ok15(out))}; 注入返红={inj_red15}',
    '71行; True; True', bool(trap_ok15(out)) and inj_red15)

aud = pd.DataFrame(A, columns=['断言ID', '断言名', '判据/口径', '实测', '阈值/期望', '结论'])
aud.insert(0, '输入基线', 'commit 0dcfcaa (md5已校验: xlsx=d7efba6f/存档=39dff834)')
fails = int((aud['结论'] == 'FAIL').sum())

# ---------- 8. 落盘 ----------
out.to_csv(os.path.join(OUTP, 'S1_注释补全.csv'), index=False, encoding='utf-8-sig')
tl_out.to_csv(os.path.join(OUTP, 'S1_表级中文名_292行.csv'), index=False, encoding='utf-8-sig')
aud.to_csv(os.path.join(OUTA, 'S1_自证件_快速版.csv'), index=False, encoding='utf-8-sig')
dirty.to_csv(os.path.join(OUTA, 'S1_脏面清单.csv'), index=False, encoding='utf-8-sig')
print(f'断言 {len(A)} 项 FAIL={fails}')
print('字段中名来源分布:', out['字段中名来源'].value_counts().to_dict())
print('表级来源分布:', tl_out['表中文名来源'].value_counts().to_dict())
print(f'脏面: 字段级{n_dirty_f}(原值面{inp_dirty}+补全引用{n_dirty_f - inp_dirty}) 表级{n_dirty_t}')
print(f'存档复核: 通过{n_pass} 证伪重推导{46 - n_pass}; 源注释可疑{len(trap_rows)}行')
sys.exit(1 if fails else 0)
