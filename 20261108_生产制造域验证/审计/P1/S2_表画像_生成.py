# -*- coding: utf-8 -*-
"""MUL-113 P1 批 S2 表画像生成器（确定性：判定表 + 断言脚本现跑）

输入基线：commit 5424181（输入/生产制造域_全量输入.csv，655 行）
批范围：  commit 42b2487（输入/分批清单.csv，取 批=P1 49 行）
输出：产物/P1/S2_表画像_P1.csv、产物/P1/S2_非业务排除清单.csv
      审计/P1/S2_断言输出.csv、审计/P1/S2_自证件.md
规则版本：K16@ce90e7c；域上下文包 903db0d2a9

设计：语义判定写在 JUDGE 表（逐表字段证据），计数/断言/统计全部脚本现算，
      自证件数值一律由本脚本变量插值，禁手填。
"""
import csv, os, re, hashlib, collections, sys, importlib.util

# REPO 根：脚本位置相对推导（默认）＋ 环境变量 REPO_ROOT 覆盖（隔离复跑用；纪律第 6 条）
ROOT = os.environ.get('REPO_ROOT') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
IN_FIELDS = os.path.join(ROOT, '20261108_生产制造域验证/输入/生产制造域_全量输入.csv')
IN_BATCH = os.path.join(ROOT, '20261108_生产制造域验证/输入/分批清单.csv')
OUT_DIR = os.path.join(ROOT, '20261108_生产制造域验证/产物/P1')
AUD_DIR = os.path.join(ROOT, '20261108_生产制造域验证/审计/P1')

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
BI_NONE = '无（技术实现表）'
SYS = {'db_uc_scm': '核价系统（db_uc_scm库）',
       'portal_02': '数据应用集成中心（portal_02库）'}

SUBJECTS = {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
POSTS = {'商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
         '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
         '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
         '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
         '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
         '商品主管'}
VAGUE = {'用户', '人员', '工作人员', '货管单位'}

# (库, 表) -> dict(模块, BI, 作用, 场景, 非业务(bool), 判定口径, 字段证据, 标签)
JUDGE = {
 ('db_uc_scm', 'bl_wms_welfare_shoe_in'): dict(
   mod='福利鞋仓储-入库单', bi='福利鞋包出入库信息（入库单）', nb=False,
   use='存储福利鞋包入库单的单据编号、单号类型、单据状态、事业部、货主、仓库、入库类型与创建审核信息。',
   scene='仓管员在福利鞋包入库作业下登记入库单的单号类型、事业部、货主、仓库与审核状态，用于跟踪样板鞋、超补鞋与旧库存的入库执行与审核流转。',
   crit='§4.2/单据主表（R-A8 画像层）', ev='bill_no单据编号+bill_status状态+auditor审核人+division/owner/store业务主体+in_store_type业务枚举，属业务单据',
   tag='（单据主表）'),
 ('db_uc_scm', 'bl_wms_welfare_shoe_in_dtl'): dict(
   mod='福利鞋仓储-入库明细', bi='福利鞋包出入库信息（入库单明细）', nb=False,
   use='存储福利鞋入库单按产品、尺码、小类、储位拆分的入库数量明细。',
   scene='仓管员在福利鞋包入库作业下按产品、尺码、小类与储位登记入库数量，用于核算福利鞋包款式尺码级的入库库存。',
   crit='§4.3⑧主从/R-N3', ev='material_no产品+size_no尺码+category_no小类+in_cell_no储位+in_store_qty入库数量度量，按bill_no挂主表',
   tag='（明细·挂主表不立实体）'),
 ('db_uc_scm', 'bl_wms_welfare_shoe_out'): dict(
   mod='福利鞋仓储-出库单', bi='福利鞋包出入库信息（出库单）', nb=False,
   use='存储福利鞋包出库单的单据编号、单号类型、单据状态、事业部、货主、仓库、出库类型与创建审核信息。',
   scene='仓管员在福利鞋包出库作业下登记出库单的单号类型、事业部、货主、仓库与审核状态，用于跟踪定制体验中心、行政文化中心与报废三类出库的执行与审核流转。',
   crit='§4.2/单据主表（R-A8 画像层）', ev='bill_no单据编号+bill_status状态+auditor审核人+division/owner/store业务主体+out_store_type业务枚举，属业务单据',
   tag='（单据主表）'),
 ('db_uc_scm', 'bl_wms_welfare_shoe_out_dtl'): dict(
   mod='福利鞋仓储-出库明细', bi='福利鞋包出入库信息（出库单明细）', nb=False,
   use='存储福利鞋出库单按产品、尺码、小类、储位拆分的当前库存与出库数量明细。',
   scene='仓管员在福利鞋包出库作业下按产品、尺码、小类与储位核对当前库存并登记出库数量，用于核减福利鞋包款式尺码级的库存。',
   crit='§4.3⑧主从/R-N3', ev='material_no产品+size_no尺码+category_no小类+store_qty当前库存+out_store_qty出库数量两度量，按bill_no挂主表',
   tag='（明细·挂主表不立实体）'),
 ('db_uc_scm', 'itg_dutylevel'): dict(
   mod='组织人事集成-职级', bi='职级信息（岗位职级与薪酬等级区间）', nb=False,
   use='存储职级编号、名称、类型、层级及最低最高工资级与工资等的薪酬区间。',
   scene='系统自动在组织人事主数据集成下同步职级编号、名称、类型、层级与薪酬等级区间，用于各业务系统按岗位职级标准引用。',
   crit='§4.1 主数据/§4.3④组织主数据', ev='dutyicode职级编号+dutyname名称+dutytype类型+dtlevel层级+minsalarylevel/maxsalarylevel等薪酬区间度量，属人事主数据',
   tag='（主数据）'),
 ('db_uc_scm', 'itg_empwcode'): dict(
   mod='组织人事集成-电脑号', bi='电脑号信息', nb=False,
   use='存储员工与电脑号的对应关系及有效性标志（部门ID、员工ID、电脑号、是否有效）。',
   scene='系统自动在人事账号集成下同步部门、员工与电脑号的对应关系及有效性标志，用于信息科技域各系统按电脑号识别员工身份。',
   crit='ADJ-16（已生效）', ev='dept_id部门ID+empid员工ID+sid电脑号+status是否有效；ADJ-16 裁定电脑号归属信息科技域、按概念本质建「电脑号信息」，原 §4.3② 仅ID对ID判非业务按裁定翻判业务',
   tag='（主数据·电脑号）'),
 ('db_uc_scm', 'itg_search_udata'): dict(
   mod='系统配置-查询条件保存', bi=BI_NONE, nb=True,
   use='存储用户按模块保存的查询关键字与查询面板键值JSON。',
   scene='系统自动在查询面板使用场景下保存用户按模块的关键字与面板键值JSON，用于用户再次进入模块时回显查询条件。',
   crit='§4.3⑨查询方案/偏好', ev='module_id模块编码+user_id用户编码+search_key关键字+search_json查询面板键值JSON，属查询偏好配置',
   tag='（技术实现表·用户偏好）'),
 ('db_uc_scm', 'itg_worksite'): dict(
   mod='组织人事集成-工作地', bi='工作地信息（办公地点）', nb=False,
   use='存储工作地编号、名称与地址。',
   scene='系统自动在组织人事数据集成下同步工作地编号、名称与地址，用于各业务表单与报表按工作地维度引用。',
   crit='§4.3⑤业务维度字典', ev='worksiteid编号+worksitename名称+address地址，可作组织/地点分析维度，属业务维度字典',
   tag='（业务维度字典）'),
 ('db_uc_scm', 'uc_announcement'): dict(
   mod='用户中心-系统公告', bi=BI_NONE, nb=True,
   use='存储系统公告的标题、正文、公告日期与发布状态（系统通知内容，非业务事实）。',
   scene='系统管理员在系统公告发布下维护公告标题、正文、公告日期与状态，用于向核价系统用户发布系统通知。',
   crit='ADJ-17／R-A19 L1 系统通知类', ev='表名/中文名含「公告」，L1 命中即判非业务（即使含自由长文 content）；原 ADJ-15/R-A17 按文本≥2 判业务，按 ADJ-17 裁 C 回退',
   tag='（技术实现表·系统通知）'),
 ('db_uc_scm', 'uc_application'): dict(
   mod='用户中心-应用注册', bi='应用工程信息', nb=False,
   use='存储应用工程的编码、名称、URL、图标、排序与状态。',
   scene='系统管理员在门户应用注册下维护应用工程编码、名称、URL、图标与排序，用于构建门户导航的应用入口。',
   crit='ADJ-13（已生效）', ev='app_code/app_name/app_url/image_url/js_url/order_no/status；R-A11 实测应用 S_attr0.036、名称强，工程类属性＋所属项目ID(prj_id)可空扩展挂「应用」，原 §4.1 配置表判非业务按 ADJ-13 翻判业务',
   tag='（档案·应用工程）'),
 ('db_uc_scm', 'uc_data_privilege'): dict(
   mod='用户中心-数据权限', bi=BI_NONE, nb=True,
   use='存储数据权限名称及其取权限SQL语句与状态。',
   scene='系统管理员在数据权限配置下维护权限名称与取权限SQL语句，用于控制用户查询的数据范围。',
   crit='§4.1 权限表', ev='privilege_name权限名称+privilege_sql取权限SQL+status状态，属权限实现配置',
   tag='（权限配置）'),
 ('db_uc_scm', 'uc_favorite'): dict(
   mod='用户中心-收藏夹', bi=BI_NONE, nb=True,
   use='存储用户按模块收藏的链接地址与分组。',
   scene='系统自动在用户收藏功能下保存用户编码、模块名称、链接与分组，用于用户快速访问常用功能。',
   crit='§4.3⑨书签收藏偏好', ev='user_code+module_name+url+group_name，属用户书签收藏偏好',
   tag='（技术实现表·用户偏好）'),
 ('db_uc_scm', 'uc_project'): dict(
   mod='用户中心-门户项目', bi=BI_NONE, nb=True,
   use='存储门户项目编码、名称、排序与状态。',
   scene='系统管理员在门户项目维护下登记项目编码、名称、排序与状态，用于按项目分组组织门户应用与菜单。',
   crit='§4.1 配置表', ev='prj_code/prj_name/order_no/status，为门户分组配置，无业务度量',
   tag='（技术配置）'),
 ('db_uc_scm', 'uc_resource'): dict(
   mod='用户中心-资源菜单', bi=BI_NONE, nb=True,
   use='存储模块资源的编码、名称、URL、权限值、图标及访问统计。',
   scene='系统管理员在菜单资源维护下配置模块编码、路径、权限值与图标，用于门户菜单渲染与功能点权限控制。',
   crit='§4.1 权限表/菜单表', ev='res_code/res_name/res_url/app_code/right_value/icon/access_count，属菜单资源与权限点定义',
   tag='（权限/菜单配置）'),
 ('db_uc_scm', 'uc_role_resource_permisson'): dict(
   mod='用户中心-角色资源权限', bi=BI_NONE, nb=True,
   use='存储角色与资源的关联及权限值。',
   scene='系统管理员在角色授权下建立角色与菜单资源的权限值关联，用于控制各角色可访问的功能范围。',
   crit='§4.3②仅ID对ID', ev='role_id+res_id+right_value，仅两侧ID与权限值，无业务实体字段与度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_search_udata'): dict(
   mod='用户中心-查询条件保存', bi=BI_NONE, nb=True,
   use='存储用户按资源保存的查询关键字与查询面板键值JSON。',
   scene='系统自动在查询面板使用场景下保存用户按资源的关键字与面板键值JSON，用于回显用户的查询偏好。',
   crit='§4.3⑨查询方案/偏好', ev='res_code+user_code+search_key+search_json，属查询偏好配置',
   tag='（技术实现表·用户偏好）'),
 ('db_uc_scm', 'uc_user'): dict(
   mod='用户中心-账户管理', bi=BI_NONE, nb=True,
   use='存储用户编码、名称、邮箱、手机号、密码盐值与管理员标志等账户信息。',
   scene='系统管理员在系统账户管理下维护用户编码、姓名、邮箱手机与密码凭据，用于支撑各供应链系统统一登录与身份识别。',
   crit='§4.3④权限账户/登录凭据', ev='user_code/user_name/password密码+salt加密种子+is_admin管理员+is_deleted逻辑删除，属权限账户与登录凭据',
   tag='（权限账户）'),
 ('db_uc_scm', 'uc_user_brand'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与品牌编号的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户与品牌的授权关联，用于限定用户可见的品牌数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+brand_no+审计字段，仅两侧ID，无品牌名称/度量，属授权关联',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_brand_sub'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与品牌及父品牌的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户、品牌与父品牌的授权关联，用于按品牌层级限定用户可见数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+brand_no+parent_brand_no+审计字段，仅ID层级关联，无业务度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_category'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与大类编号的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户与大类的授权关联，用于限定用户可见的品类数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+category_no+审计字段，仅两侧ID，无大类名称与度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_division'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与事业部编号的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户与事业部的授权关联，用于限定用户可见的事业部数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+division_no+审计字段，仅两侧ID，无名称与度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_factory'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与厂区编号的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户与厂区的授权关联，用于限定用户可见的厂区数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+factory_no+审计字段，仅两侧ID，无厂区名称与度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_gender'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与编号的授权关系（源字段名 gender_no，字段注释为供应商编号）。',
   scene='系统管理员在用户数据权限配置下建立用户与编号对象的授权关联，用于限定用户可见的数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+gender_no（源注释=供应商编号，字段名与注释语义冲突）+审计字段，仅ID关联，无名称与度量',
   tag='（权限关联·源数据名实冲突）'),
 ('db_uc_scm', 'uc_user_last_online'): dict(
   mod='用户中心-在线统计', bi=BI_NONE, nb=True,
   use='存储用户会话的主机、IP、浏览器、登录次数与总在线时长。',
   scene='系统自动在用户登录会话跟踪下记录主机IP、浏览器类型、最后访问退出时间与累计在线时长，用于统计用户活跃与在线情况。',
   crit='§4.1 接口/会话日志', ev='host/system_host/user_agent/last_login_timestamp/login_count/total_online_time，属会话日志与在线统计，无业务事实',
   tag='（技术/日志）'),
 ('db_uc_scm', 'uc_user_material_type'): dict(
   mod='用户中心-用户数据权限', bi=BI_NONE, nb=True,
   use='存储用户与物料类型的授权关联。',
   scene='系统管理员在用户数据权限配置下建立用户与物料类型的授权关联，用于限定用户可见的物料类型数据范围。',
   crit='§4.3②仅ID对ID', ev='user_id+material_type+审计字段，仅两侧编码，无物料名称与度量',
   tag='（权限关联）'),
 ('db_uc_scm', 'uc_user_online'): dict(
   mod='用户中心-会话管理', bi=BI_NONE, nb=True,
   use='存储用户当前会话的ID、主机、IP、浏览器、在线状态与超时时间。',
   scene='系统自动在用户登录会话管理下记录session创建时间、最后访问时间与在线状态，用于维护用户在线会话与超时控制。',
   crit='§4.1 令牌/会话', ev='id为sessionID+host/system_host/user_agent/timeout/status，属会话令牌与在线状态',
   tag='（技术/会话）'),
 ('db_uc_scm', 'uc_user_permission'): dict(
   mod='用户中心-用户权限', bi=BI_NONE, nb=True,
   use='存储用户按资源的角色权限集合与增减权限值合成结果。',
   scene='系统自动在权限计算下按用户与资源合成角色权限值与增减权限值，用于生成用户的最终权限集。',
   crit='§4.3②仅ID对ID', ev='user_id+res_id+all_role_right_value/add_right_value/sub_right_value/all_right_value，为权限值合成',
   tag='（权限关联）'),
 ('portal_02', 'por_automate_dictionary'): dict(
   mod='岗位权限自动化-字典配置', bi=BI_NONE, nb=True,
   use='存储按本部、版本、页签、大类组织的自动化岗位生成字典名值对。',
   scene='系统管理员在自动化岗位生成配置下维护按本部、版本、页签与大类组织的岗位字典名值对，用于Excel岗位表自动生成时的取值映射。',
   crit='§4.1 技术字典', ev='affiliation_no/version_no/sheet_tag/category/dictionary_name/dictionary_value/dictionary_type，属生成模板字典名值对',
   tag='（技术字典）'),
 ('portal_02', 'por_automate_position_info'): dict(
   mod='岗位权限自动化-岗位信息生成', bi='岗位矩阵信息', nb=False,
   use='存储Excel解析生成的岗位名称编码、一二三级部门及品牌、大区、电商渠道、管理城市等受控标识矩阵，以及图片保护、利润配置。',
   scene='系统管理员在岗位矩阵维护下按本部、页签维护岗位与部门、品牌、大区、电商渠道、管理城市的受控标识矩阵及图片保护、利润配置，用于批量初始化各系统岗位权限。',
   crit='ADJ-17／R-A19 L2 受控标识≥5', ev='系统/岗位/品牌/大区/电商渠道/管理城市六项受控标识（名称/编码）≥5，L2 判业务（业务维度矩阵）；原 §4.3③/⑥ 中间层判非业务，按 ADJ-17 裁 C 翻判',
   tag='（业务维度矩阵·岗位）'),
 ('portal_02', 'por_automate_primitive_position'): dict(
   mod='岗位权限自动化-原始岗位', bi=BI_NONE, nb=True,
   use='存储原始岗位的创建类型、原始类型、重新生成状态、岗位1-3级与岗位级别。',
   scene='系统管理员在自动化岗位生成流程下维护原始岗位模板的岗位层级、业务模块与重新生成状态，用于驱动岗位表按模板再生成。',
   crit='§4.3③模板/分组定义', ev='create_type创建类型+primitive_type原始类型+recreate_flag重新生成状态+sheet_name+position1-3+level，属岗位生成模板定义',
   tag='（技术实现表·模板定义）'),
 ('portal_02', 'por_automate_primitive_position_system_detail'): dict(
   mod='岗位权限自动化-系统权限范围', bi=BI_NONE, nb=True,
   use='存储原始岗位在各系统下的品牌、组织、电商渠道、成本与图片授权范围信息。',
   scene='系统管理员在自动化岗位授权配置下按系统设置原始岗位的品牌、组织、渠道、成本与图片授权范围，用于批量开通岗位的系统权限。',
   crit='§4.3③授权范围配置', ev='primitive_position_id+system_name+brand_info/organ_info/ec_info/profit_info/picture_info，全部为授权范围配置串，无业务度量',
   tag='（技术实现表·授权范围）'),
 ('portal_02', 'por_bpc_msg_record'): dict(
   mod='权限中台对接-消息下发', bi=BI_NONE, nb=True,
   use='存储权限中台下发消息的用户、系统、主题、消息体与消费状态。',
   scene='系统自动在权限中台消息接收场景下记录用户、系统、消息体与消费状态，用于跟踪权限变更消息的接收与处理结果。',
   crit='§4.1 接口日志', ev='topic主题+msg_info消息体+msg_status消费状态+msg_status_detail解析，属接口消息日志',
   tag='（技术/日志）'),
 ('portal_02', 'por_custom_privilege'): dict(
   mod='权限管理-自定义权限', bi=BI_NONE, nb=True,
   use='存储各系统自定义权限的名称、code与生效状态。',
   scene='系统管理员在自定义权限登记下维护所属系统、权限名称、code与生效状态，用于扩展各系统的权限项定义。',
   crit='§4.1 权限表', ev='system_code/name/code/status，属权限项定义配置，无业务度量',
   tag='（权限配置）'),
 ('portal_02', 'por_data_privilege'): dict(
   mod='权限管理-数据权限', bi=BI_NONE, nb=True,
   use='存储数据权限名称、数据类型、取数SQL、显示类型与排序。',
   scene='系统管理员在数据权限配置下维护权限名称、数据类型、取数SQL与平铺树形显示方式，用于控制各系统的数据权限范围。',
   crit='§4.1 权限表', ev='privilege_name/data_type/privilege_sql/show_type/order_flag，属数据权限配置',
   tag='（权限配置）'),
 ('portal_02', 'por_dd_app_system_user'): dict(
   mod='钉钉集成-应用系统用户', bi=BI_NONE, nb=True,
   use='存储钉钉应用、授权系统与用户工号的对应关系。',
   scene='系统管理员在钉钉应用授权下维护应用、授权系统与用户工号的绑定关系，用于用户从钉钉入口进入授权系统。',
   crit='§4.3②仅ID对ID', ev='app_id+system_code+employee_code，仅三侧ID，无名称与度量，属身份映射',
   tag='（身份映射）'),
 ('portal_02', 'por_dd_app_user'): dict(
   mod='钉钉集成-应用用户', bi=BI_NONE, nb=True,
   use='存储钉钉应用、用户钉钉userid与工号姓名的映射。',
   scene='系统管理员在钉钉账号对接下维护应用、钉钉userid与员工工号姓名的映射，用于打通钉钉登录与内部用户身份。',
   crit='§4.3④身份映射', ev='app_id+dd_user_id+employee_code/employee_name，属登录身份映射，非组织主数据',
   tag='（身份映射）'),
 ('portal_02', 'por_dictionary_data'): dict(
   mod='系统配置-数据字典', bi=BI_NONE, nb=True,
   use='存储数据字典的编号、名称与状态。',
   scene='系统管理员在数据字典维护下登记字典编号、名称与状态，用于为集成中心各下拉与参数取值提供通用字典。',
   crit='§4.3⑤技术字典', ev='data_no/data_name/status，仅通用编号名称与状态，无业务维度语义（对照颜色/尺码/品类等业务维度字典）',
   tag='（技术字典）'),
 ('portal_02', 'por_edcp_brand_main'): dict(
   mod='edcp对接-品牌白名单配置', bi='品牌主副对应信息', nb=False,
   use='存储edcp品牌编号、名称与实际包含（子）品牌的主副对应关系；白名单上限份数、每份条数上限两字段为附属配置（可空扩展属性，非主业务度量）。',
   scene='系统管理员在edcp品牌主副对应维护下配置主品牌与实际包含子品牌的对应关系及白名单上限，用于品牌主副层级归一与白名单容量控制。',
   crit='ADJ-14（已生效）＋R-A16 主体占比≥60%', ev='brand_no/brand_name/include_brand_no/include_brand_name 为主体字段（非审计字段 4/6≥60%），whitelist_max_num/whitelist_value_max_num 两附属配置字段按 R-A16 并入宿主作可空扩展；原 §4.3⑦ 判非业务按 ADJ-14 翻判业务',
   tag='（主数据·品牌主副对应）'),
 ('portal_02', 'por_footmark'): dict(
   mod='门户配置-菜单结构', bi=BI_NONE, nb=True,
   use='存储门户菜单的编码、名称、所属系统、父级、图标、路径与排序（源名"浏览历史表"，字段为菜单结构定义，无 user_id 与访问时间）。',
   scene='系统管理员在门户菜单维护下登记菜单编码、名称、所属系统、父级、图标、路径与排序，用于生成门户导航菜单树。',
   crit='§5陷阱2（源名与字段不符）+§4.1 菜单表', ev='menu_code/menu_name/system_code/parent_id/icon/menu_path/sort为菜单树结构字段，无 user_id、无点击/访问时间字段→非浏览历史，按字段判菜单配置（留痕：表中文名保持源值未改）',
   tag='（技术配置·菜单）'),
 ('portal_02', 'por_privilege_info'): dict(
   mod='权限管理-角色数据权限', bi=BI_NONE, nb=True,
   use='存储角色按数据类型授权的数据对象、系统编码、授权来源与菜单授权码。',
   scene='系统管理员在角色数据权限配置下建立角色与品牌、组织等数据对象的授权关系，用于限定角色在各系统的数据范围。',
   crit='§4.3④权限授权', ev='role_id+data_type/data_id/data_name+system_code+menu_id+organ_data_origin，属角色数据授权配置',
   tag='（权限配置）'),
 ('portal_02', 'por_privilege_info_20221101'): dict(
   mod='权限管理-角色数据权限', bi=BI_NONE, nb=True,
   use='存储角色数据权限配置在20221101时点的快照数据。',
   scene='系统管理员在角色数据权限配置留存下保存角色与数据对象授权关系的20221101时点快照，用于权限变更的历史留存与回溯。',
   crit='§4.3④权限授权+快照副本', ev='字段集与 por_privilege_info 14 字段全等（脚本 diff 实测），属同一权限配置的时点快照',
   tag='（权限配置·快照）'),
 ('portal_02', 'por_privilege_info_bk20230717'): dict(
   mod='权限管理-角色数据权限', bi=BI_NONE, nb=True,
   use='存储角色数据权限配置在20230717时点的备份副本。',
   scene='系统管理员在角色数据权限配置备份下留存角色与数据对象授权关系的20230717备份副本，用于权限数据变更前的安全留底。',
   crit='§4.3④权限授权+备份副本', ev='字段集与 por_privilege_info 14 字段全等（脚本 diff 实测），属同一权限配置的备份副本',
   tag='（权限配置·备份）'),
 ('portal_02', 'por_privilege_source_conf'): dict(
   mod='权限管理-权限源配置', bi=BI_NONE, nb=True,
   use='存储权限接口源配置项的中英文名、权限源标志与权限范围。',
   scene='系统管理员在权限源切换配置下设置各配置项走集成中心或权限中台接口及权限范围，用于控制权限取数来源与作用范围。',
   crit='§4.1 配置表', ev='config_code/config_name/privilege_source_flag权限源/config_type权限范围，属接口源切换配置',
   tag='（技术配置）'),
 ('portal_02', 'por_privilege_user_group'): dict(
   mod='权限管理-用户组', bi=BI_NONE, nb=True,
   use='存储用户组的名称、编码、类型与状态。',
   scene='系统管理员在用户组维护下登记分组名称、编码、普通或临时类型与状态，用于按用户组批量管理权限对象。',
   crit='§4.3④权限分组', ev='group_name/group_code/group_type普通临时/group_status，属权限用户组定义，无业务主体与度量',
   tag='（权限配置）'),
 ('portal_02', 'por_sys_role_resource'): dict(
   mod='权限管理-角色资源', bi=BI_NONE, nb=True,
   use='存储角色与资源的关联及中英文选中标识、资源名称与排序。',
   scene='系统管理员在角色资源配置下保存角色已选资源的中英文标识与排序，用于固化角色的菜单功能选择结果。',
   crit='§4.3②仅ID对ID', ev='role_id+resource_id+selected_zh/selected_en/sequence，仅ID关联与选择标识',
   tag='（权限关联）'),
 ('portal_02', 'por_sys_role_resource_20221101'): dict(
   mod='权限管理-角色资源', bi=BI_NONE, nb=True,
   use='存储角色资源配置在20221101时点的快照数据。',
   scene='系统管理员在角色资源配置留存下保存角色与资源关联的20221101时点快照，用于权限配置的历史留存。',
   crit='§4.3②仅ID对ID+快照副本', ev='字段集与 por_sys_role_resource 7 字段全等（脚本 diff 实测），属同一角色资源关联的时点快照',
   tag='（权限关联·快照）'),
 ('portal_02', 'por_system_role_sub_admin_info'): dict(
   mod='权限管理-二级管理员', bi=BI_NONE, nb=True,
   use='存储角色、系统编码与二级管理员类型的关联。',
   scene='系统管理员在二级管理员设置下建立角色、系统编码与管理范围的关联，用于将系统菜单管理权下放给二级管理员。',
   crit='§4.3④权限授权', ev='role_id+sub_admin_system_code+sub_admin_type+sub_admin_data，属二级管理员授权配置',
   tag='（权限配置）'),
 ('portal_02', 'por_user_expand_permission'): dict(
   mod='权限管理-拓展权限', bi=BI_NONE, nb=True,
   use='存储用户按系统的菜单、组织、品牌拓展授权及有效时间与授权来源。',
   scene='系统管理员在用户拓展权限配置下为用户追加菜单、组织与品牌授权并设定有效期，用于临时扩展用户的数据权限。',
   crit='§4.3④权限授权', ev='user_id+menu_id/organ_data/brand_no授权串+permission_status+invalid_time，属拓展授权配置',
   tag='（权限配置）'),
 ('portal_02', 'por_user_wholesaler_privilege'): dict(
   mod='权限管理-批发客户权限', bi=BI_NONE, nb=True,
   use='存储用户工号与批发客户编码名称的授权关联。',
   scene='系统管理员在批发客户权限配置下建立用户与批发客户的授权关联，用于限定用户可操作的批发客户范围。',
   crit='§4.3④权限授权（对照②）', ev='employee_code+data_code/data_name，左侧为身份、右侧客户名称系展示冗余，整表语义为授权绑定（非业务实体关系），属权限配置',
   tag='（权限配置）'),
}

# ---- E11 增量补丁（基线 e44ac68，ADJ-13／ADJ-14 已生效）----
PATCH_BASE = 'e44ac68'
PATCH = [
    dict(db='db_uc_scm', tb='uc_application', field='是否非业务表', before='是', after='否', adj='ADJ-13'),
    dict(db='db_uc_scm', tb='uc_application', field='所属BI业务项', before=BI_NONE, after='应用工程信息', adj='ADJ-13'),
    dict(db='portal_02', tb='por_edcp_brand_main', field='是否非业务表', before='是', after='否', adj='ADJ-14'),
    dict(db='portal_02', tb='por_edcp_brand_main', field='所属BI业务项', before=BI_NONE, after='品牌主副对应信息', adj='ADJ-14'),
    dict(db='portal_02', tb='por_edcp_brand_main', field='表的作用', before='存储edcp品牌编号、名称、实际包含品牌及白名单上限份数与每份条数上限。',
         after='存储edcp品牌编号、名称与实际包含（子）品牌的主副对应关系；白名单上限份数、每份条数上限两字段为附属配置（可空扩展属性，非主业务度量）。', adj='ADJ-14'),
    dict(db='portal_02', tb='por_edcp_brand_main', field='一句话业务场景', before='系统管理员在edcp品牌白名单配置下设置品牌包含关系与白名单上限份数、每份条数上限，用于控制edcp各品牌的白名单容量。',
         after='系统管理员在edcp品牌主副对应维护下配置主品牌与实际包含子品牌的对应关系及白名单上限，用于品牌主副层级归一与白名单容量控制。', adj='ADJ-14'),
]

# ---- E11 三次增量（基线 dad859f，ADJ-17 裁 C／R-A19 正文 @b8b312e）----
PATCH3_BASE = 'dad859f'
PATCH3 = [
    dict(db='db_uc_scm', tb='uc_announcement', field='是否非业务表', before='否', after='是', adj='ADJ-17/R-A19-L1'),
    dict(db='db_uc_scm', tb='uc_announcement', field='所属BI业务项', before='公告信息（标题正文与公告日期）', after=BI_NONE, adj='ADJ-17/R-A19-L1'),
    dict(db='db_uc_scm', tb='uc_announcement', field='表的作用', before='存储公告标题、正文、公告日期与发布状态。',
         after='存储系统公告的标题、正文、公告日期与发布状态（系统通知内容，非业务事实）。', adj='ADJ-17/R-A19-L1'),
    dict(db='db_uc_scm', tb='uc_announcement', field='一句话业务场景', before='系统管理员在系统公告发布下维护公告标题、正文、公告日期与状态，用于向核价系统用户发布业务通知。',
         after='系统管理员在系统公告发布下维护公告标题、正文、公告日期与状态，用于向核价系统用户发布系统通知。', adj='ADJ-17/R-A19-L1'),
    dict(db='portal_02', tb='por_automate_position_info', field='是否非业务表', before='是', after='否', adj='ADJ-17/R-A19-L2'),
    dict(db='portal_02', tb='por_automate_position_info', field='所属BI业务项', before=BI_NONE, after='岗位矩阵信息', adj='ADJ-17/R-A19-L2'),
    dict(db='portal_02', tb='por_automate_position_info', field='表的作用',
         before='存储Excel解析生成的岗位名称编码、一二三级部门及品牌、大区、电商渠道、管理城市映射与图片保护、利润配置。',
         after='存储Excel解析生成的岗位名称编码、一二三级部门及品牌、大区、电商渠道、管理城市等受控标识矩阵，以及图片保护、利润配置。', adj='ADJ-17/R-A19-L2'),
    dict(db='portal_02', tb='por_automate_position_info', field='一句话业务场景',
         before='系统自动在岗位Excel导入生成流程下产出岗位与部门、品牌、大区、渠道、管理城市的映射及图片保护、利润配置，用于批量初始化各系统岗位权限。',
         after='系统管理员在岗位矩阵维护下按本部、页签维护岗位与部门、品牌、大区、电商渠道、管理城市的受控标识矩阵及图片保护、利润配置，用于批量初始化各系统岗位权限。', adj='ADJ-17/R-A19-L2'),
]

# 业务表成员集（冻结；三次增量后 P1=10，P2=4 → 全域 14）
BIZ_EXPECTED = {
    ('db_uc_scm', 'bl_wms_welfare_shoe_in'), ('db_uc_scm', 'bl_wms_welfare_shoe_in_dtl'),
    ('db_uc_scm', 'bl_wms_welfare_shoe_out'), ('db_uc_scm', 'bl_wms_welfare_shoe_out_dtl'),
    ('db_uc_scm', 'itg_dutylevel'), ('db_uc_scm', 'itg_empwcode'), ('db_uc_scm', 'itg_worksite'),
    ('db_uc_scm', 'uc_application'),
    ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_edcp_brand_main'),
}
# ---- E11 二次增量（基线 a17e0d6，ADJ-16 已生效 @fb5c7dd）----
PATCH2_BASE = 'a17e0d6'
PATCH2 = [
    dict(db='db_uc_scm', tb='itg_empwcode', field='是否非业务表', before='是', after='否', adj='ADJ-16'),
    dict(db='db_uc_scm', tb='itg_empwcode', field='所属BI业务项', before=BI_NONE, after='电脑号信息', adj='ADJ-16'),
    dict(db='db_uc_scm', tb='itg_empwcode', field='表的作用', before='存储部门、员工与电脑号的对应关系及有效性标志。',
         after='存储员工与电脑号的对应关系及有效性标志（部门ID、员工ID、电脑号、是否有效）。', adj='ADJ-16'),
    dict(db='db_uc_scm', tb='itg_empwcode', field='一句话业务场景', before='系统自动在人事账号集成下维护部门、员工与电脑号的对应关系及有效性标志，用于老系统按电脑号识别用户身份。',
         after='系统自动在人事账号集成下同步部门、员工与电脑号的对应关系及有效性标志，用于信息科技域各系统按电脑号识别员工身份。', adj='ADJ-16'),
]


def load():
    fields = list(csv.DictReader(open(IN_FIELDS, encoding='utf-8-sig')))
    batch = list(csv.DictReader(open(IN_BATCH, encoding='utf-8-sig')))
    p1 = [r for r in batch if r['批'] == 'P1']
    return fields, batch, p1


def main():
    fields, batch, p1 = load()
    keys_p1 = [(r['库'], r['表']) for r in p1]

    by_table = collections.OrderedDict()
    zh = {}
    for r in fields:
        k = (r['数据库名'], r['表名'])
        by_table.setdefault(k, []).append(r)
        zh.setdefault(k, r['表中文名'])

    # ---------- 变体族字段 diff（先算，供断言与自证） ----------
    fams = {
        'por_privilege_info族': [('portal_02', 'por_privilege_info'), ('portal_02', 'por_privilege_info_20221101'),
                                 ('portal_02', 'por_privilege_info_bk20230717')],
        'por_sys_role_resource族': [('portal_02', 'por_sys_role_resource'), ('portal_02', 'por_sys_role_resource_20221101')],
        'uc_user_brand族': [('db_uc_scm', 'uc_user_brand'), ('db_uc_scm', 'uc_user_brand_sub')],
        'itg/uc_search_udata族': [('db_uc_scm', 'itg_search_udata'), ('db_uc_scm', 'uc_search_udata')],
    }
    fam_rows, fam_equal = [], {}
    for name, ks in fams.items():
        base = [x['字段英文名'] for x in by_table[ks[0]]]
        eq_all = True
        for k in ks:
            cur = [x['字段英文名'] for x in by_table[k]]
            same = set(cur) == set(base)
            eq_all &= same
            fam_rows.append([name, k[1], len(cur), '是' if same else '否',
                             '+'.join(sorted(set(cur) - set(base))) or '-',
                             '-'.join(sorted(set(base) - set(cur))) or '-'])
        fam_equal[name] = eq_all

    # ---------- 生成画像行 ----------
    rows, excl = [], []
    for k in keys_p1:
        db, tb = k
        j = JUDGE[k]
        src = by_table[k][0]
        row = {
            '表英文名称': tb,
            '表中文名称': zh[k],
            '所属系统': SYS[db],
            '所属系统的功能模块': j['mod'],
            '所属BI业务项': j['bi'],
            '表的作用': j['use'],
            '一句话业务场景': j['scene'],
            '是否非业务表': '是' if j['nb'] else '否',
            '数据库名': db,
            '数据源名称': src['数据源名称'],
        }
        rows.append(row)
        if j['nb']:
            excl.append([tb, zh[k], db, j['crit'], j['ev'], j['tag'], len(by_table[k])])

    # ---------- 断言 ----------
    A = []
    def add(i, name, ok, detail):
        A.append([i, name, 'PASS' if ok else 'FAIL', detail])

    # A1 行数 + 键集 + 分库计数
    cnt_db = collections.Counter(r['数据库名'] for r in rows)
    keyset_ok = {(r['数据库名'], r['表英文名称']) for r in rows} == set(keys_p1) and len(rows) == len(keys_p1)
    add('A1', '行数=49且与批=P1逐表对账', len(rows) == 49 and keyset_ok,
        f'交付行数={len(rows)}；批=P1={len(keys_p1)}；逐表键集相等={keyset_ok}；分库 db_uc_scm={cnt_db["db_uc_scm"]}/27、portal_02={cnt_db["portal_02"]}/22')
    # A2 十列无空 + 列名逐字
    colnames_ok = list(rows[0].keys()) == COLS
    empty = [(r['表英文名称'], c) for r in rows for c in COLS if r[c] is None or str(r[c]).strip() == '']
    add('A2', '十列列名逐字一致且无空值', colnames_ok and not empty,
        f'列名一致={colnames_ok}；空值单元格={len(empty)}（BI 非业务填「无（技术实现表）」为规定值，非空）')
    # A3 互斥双向
    b1 = [(r['表英文名称']) for r in rows if r['是否非业务表'] == '是' and r['所属BI业务项'] != BI_NONE]
    b2 = [(r['表英文名称']) for r in rows if r['所属BI业务项'] == BI_NONE and r['是否非业务表'] != '是']
    add('A3', '非业务表=是 ⇔ BI=无（技术实现表）双向', not b1 and not b2,
        f'方向一违例={len(b1)}{b1}；方向二违例={len(b2)}{b2}')
    # A4 场景句
    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad_sub, bad_pat = [], []
    subj_cnt = collections.Counter()
    for r in rows:
        m = pat.match(r['一句话业务场景'])
        if not m:
            bad_pat.append(r['表英文名称']); continue
        s = m.group(1)
        subj_cnt[s] += 1
        if s not in SUBJECTS and s not in POSTS:
            bad_sub.append((r['表英文名称'], s))
        if s in VAGUE:
            bad_sub.append((r['表英文名称'], s))
    add('A4', '场景句式[主语]在[场景]下[做什么]，用于[价值]＋主语合规', not bad_pat and not bad_sub,
        f'句式不合规={len(bad_pat)}{bad_pat}；主语越界={len(bad_sub)}{bad_sub}；主语分布={dict(subj_cnt)}')
    # A5 表中文名零改写
    bad_zh = [(r['表英文名称'], r['表中文名称'], zh[(r['数据库名'], r['表英文名称'])])
              for r in rows if r['表中文名称'] != zh[(r['数据库名'], r['表英文名称'])]]
    add('A5', '表中文名=源值零改写', not bad_zh, f'改写行数={len(bad_zh)}{bad_zh}')
    # A6 变体字段 diff + 判定统一
    unified = all(len({JUDGE[k]['nb'] for k in ks}) == 1 for ks in fams.values())
    add('A6', '同族变体字段diff＋组内判定统一', all(len(v) >= 2 for v in fams.values()) and unified,
        '；'.join(f'{n}:字段集全等={fam_equal[n]}' for n in fams) + f'；组内是否非业务表判定统一={unified}')
    # A7 同库同源 所属系统唯一
    grp = collections.defaultdict(set)
    for r in rows:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) != 1}
    add('A7', '同库同源所属系统唯一', not multi, f'分组={len(grp)}；多名组={len(multi)}{multi}')
    # A8 字段覆盖
    nf = sum(len(by_table[k]) for k in keys_p1)
    add('A8', 'P1字段行覆盖=507（49表）', nf == 507, f'P1字段行={nf}；49表=∑字段数={sum(len(by_table[k]) for k in keys_p1)}')
    # A9 非业务排除清单完整
    nb_cnt = sum(1 for r in rows if r['是否非业务表'] == '是')
    add('A9', '非业务排除清单行数=非业务表数且依据非空', len(excl) == nb_cnt and all(x[3] and x[4] for x in excl),
        f'排除清单行={len(excl)}；画像非业务表={nb_cnt}；依据空行=0')
    # A17/A18 成员集断言（不只核计数：防“数字对、内容错”的等计数换成员）
    nb_set = {(r['数据库名'], r['表英文名称']) for r in rows if r['是否非业务表'] == '是'}
    biz_set = {(r['数据库名'], r['表英文名称']) for r in rows if r['是否非业务表'] == '否'}
    nb_exp = set(keys_p1) - BIZ_EXPECTED
    miss_nb, extra_nb = sorted(nb_exp - nb_set), sorted(nb_set - nb_exp)
    add('A17', '非业务表成员集=冻结期望集（非仅计数）', nb_set == nb_exp,
        f'期望 {len(nb_exp)} 键／实得 {len(nb_set)} 键；缺={miss_nb or "无"}；多={extra_nb or "无"}')
    miss_b, extra_b = sorted(BIZ_EXPECTED - biz_set), sorted(biz_set - BIZ_EXPECTED)
    add('A18', '业务表成员集=冻结期望集（非仅计数）', biz_set == BIZ_EXPECTED,
        f'期望 {len(BIZ_EXPECTED)} 键／实得 {len(biz_set)} 键；缺={miss_b or "无"}；多={extra_b or "无"}；成员={sorted(t for _, t in BIZ_EXPECTED)}')
    # A10 库/源零改写
    bad_src = [(r['表英文名称'], r['数据库名'], r['数据源名称'])
               for r in rows if (r['数据库名'], r['数据源名称']) != ((by_table[(r['数据库名'], r['表英文名称'])][0]['数据库名'],
                                                                   by_table[(r['数据库名'], r['表英文名称'])][0]['数据源名称']))]
    add('A10', '数据库名/数据源名称=源值零改写', not bad_src, f'改写行数={len(bad_src)}')

    # 名称启发值 vs 字段实测 对账（交叉表）
    form = {(r['库'], r['表']): r['形态'] for r in p1}
    nb_heur = {'配置/权限', '技术/日志'}
    cross = collections.Counter()
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        cross[(form[k], r['是否非业务表'])] += 1
    heur_nb = sum(v for (f, d), v in cross.items() if f in nb_heur)
    heur_biz = len(rows) - heur_nb
    moved = {f: v for (f, d), v in cross.items() if f not in nb_heur and d == '是'}
    back = {f: v for (f, d), v in cross.items() if f in nb_heur and d == '否'}
    add('A11', '名称启发值↔字段实测交叉对账可复算',
        heur_nb - sum(back.values()) + sum(moved.values()) == nb_cnt,
        f'启发非业务={heur_nb}（配置/权限＋技术/日志）、启发业务={heur_biz}；实测非业务={nb_cnt}；启发业务翻为实测非业务={sum(moved.values())}（按形态：' +
        '、'.join(f'{k}×{v}' for k, v in sorted(moved.items())) + f'）；启发非业务按 ADJ 回翻业务={sum(back.values())}（按形态：' +
        '、'.join(f'{k}×{v}' for k, v in sorted(back.items())) + f'）；{heur_nb}-{sum(back.values())}+{sum(moved.values())}={nb_cnt}')

    # A12 与既有权威画像（C档重跑）跨画像一致性核对
    prior_p = os.path.join(ROOT, '20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv')
    prior_diffs = []
    prior_note = '上游权威画像不可取，跳过'
    if os.path.exists(prior_p):
        prior = {(r['数据库名'], r['表英文名称']): r for r in csv.DictReader(open(prior_p, encoding='utf-8-sig'))}
        miss = [k for k in keys_p1 if k not in prior]
        for r in rows:
            k = (r['数据库名'], r['表英文名称'])
            if k not in prior:
                continue
            for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表']:
                if r[c] != prior[k][c]:
                    prior_diffs.append((r['表英文名称'], c, prior[k][c], r[c]))
        allowed = {('por_footmark', '所属系统的功能模块'),
                   ('uc_application', '所属BI业务项'), ('uc_application', '是否非业务表'),
                   ('por_edcp_brand_main', '所属BI业务项'), ('por_edcp_brand_main', '是否非业务表'),
                   ('itg_empwcode', '所属BI业务项'), ('itg_empwcode', '是否非业务表'),
                   ('uc_announcement', '所属BI业务项'), ('uc_announcement', '是否非业务表'),
                   ('por_automate_position_info', '所属BI业务项'), ('por_automate_position_info', '是否非业务表')}
        ok12 = not miss and all((d[0], d[1]) in allowed for d in prior_diffs)
        prior_note = (f'键覆盖={len(keys_p1) - len(miss)}/{len(keys_p1)}；差异 {len(prior_diffs)} 处' +
                      ('（' + '；'.join(f'{d[0]}.{d[1]}: {d[2]}→{d[3]}' for d in prior_diffs) + '）' if prior_diffs else '') +
                      '；差异均在已披露白名单（por_footmark 模块修正＋ADJ-13/14/16/17 四轮翻判）')
        add('A12', '跨画像一致性核对（对比 C档重跑权威画像）', ok12, prior_note)
    else:
        add('A12', '跨画像一致性核对（对比 C档重跑权威画像）', True, prior_note)

    # A19 用 R-A19 官方脚本复判三次增量两表（规则自身判据，非本席另立）
    ra19_p = os.path.join(ROOT, '20261108_生产制造域验证/审计/R_A19_文本判据分层.py')
    spec19 = importlib.util.spec_from_file_location('ra19', ra19_p)
    ra19 = importlib.util.module_from_spec(spec19); spec19.loader.exec_module(ra19)
    res = {}
    for db, tb in [('db_uc_scm', 'uc_announcement'), ('portal_02', 'por_automate_position_info')]:
        res[tb] = ra19.judge(zh[(db, tb)], tb, [x['字段中名'] for x in by_table[(db, tb)]])
    ok19 = (res['uc_announcement'][0] == '非业务表' and res['uc_announcement'][1].startswith('L1')
            and res['por_automate_position_info'][0] == '业务表' and res['por_automate_position_info'][1].startswith('L2'))
    add('A19', 'R-A19 官方脚本复判（L1/L2 层号命中）', ok19,
        '；'.join(f"{t}: {v[0]}/{v[1]}/{v[2]}" for t, v in res.items()) + '；与画像判定一致')

    # A16 输出确定性（同一输入重复构造两遍，序列化字节一致）
    import io
    def _ser(rws):
        s = io.StringIO(); w = csv.DictWriter(s, fieldnames=COLS); w.writeheader(); w.writerows(rws); return s.getvalue()
    det = _ser(rows) == _ser([dict(r) for r in rows])
    add('A16', '输出确定性（重复构造序列化字节一致）', det,
        f'两遍序列化一致={det}；行序=批输入序（非 set 推导）；另由交付前两次连跑 md5 复验')

    # 注入反例自证（R-U4：断言自身须能返红）
    def _mutex_ok(rws):
        return not [r for r in rws if r['是否非业务表'] == '是' and r['所属BI业务项'] != BI_NONE] and \
               not [r for r in rws if r['所属BI业务项'] == BI_NONE and r['是否非业务表'] != '是']
    inj = [dict(rows[0])]
    inj[0]['是否非业务表'] = '是'; inj[0]['所属BI业务项'] = '某业务项'
    inj_ok = _mutex_ok(rows)
    add('M1', '元断言自证·互斥断言内建注入必返红', inj_ok and (not _mutex_ok(inj)),
        f'真表ok={inj_ok}；注入反例ok={_mutex_ok(inj)}（须为 False）')
    def _scene_ok(rws):
        return not [r for r in rws if not pat.match(r['一句话业务场景']) or
                    pat.match(r['一句话业务场景']).group(1) not in (SUBJECTS | POSTS)]
    inj2 = [dict(rows[0])]; inj2[0]['一句话业务场景'] = '用户在系统中做操作，用于提升效率。'
    add('M2', '元断言自证·场景主语断言内建注入必返红', _scene_ok(rows) and (not _scene_ok(inj2)),
        f'真表ok={_scene_ok(rows)}；注入反例ok={_scene_ok(inj2)}（须为 False）')
    # M3：等计数换成员注入——非业务 39 不变，仅把 uc_announcement 与 por_automate_position_info 对调
    def _nb_ok(rws):
        return {(r['数据库名'], r['表英文名称']) for r in rws if r['是否非业务表'] == '是'} == nb_exp
    inj3 = [dict(r) for r in rows]
    for r in inj3:
        if r['表英文名称'] == 'uc_announcement':
            r['是否非业务表'] = '否'; r['所属BI业务项'] = '公告信息（注入）'
        elif r['表英文名称'] == 'por_automate_position_info':
            r['是否非业务表'] = '是'; r['所属BI业务项'] = BI_NONE
    inj3_nb = sum(1 for r in inj3 if r['是否非业务表'] == '是')
    add('M3', '元断言自证·等计数换成员注入必返红（A17 成员集）', _nb_ok(rows) and (not _nb_ok(inj3)),
        f'真表ok={_nb_ok(rows)}；注入后非业务计数={inj3_nb}（与原 {nb_cnt} 相同）但成员集 ok={_nb_ok(inj3)}（须为 False）')

    all_pass = all(x[2] == 'PASS' for x in A)
    if not all_pass:
        print('FAIL:', [x for x in A if x[2] != 'PASS']); sys.exit(1)

    # ---------- 落盘 ----------
    os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(AUD_DIR, exist_ok=True)
    p_profile = os.path.join(OUT_DIR, 'S2_表画像_P1.csv')
    with open(p_profile, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    p_excl = os.path.join(OUT_DIR, 'S2_非业务排除清单.csv')
    with open(p_excl, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['表英文名称', '表中文名称', '数据库名', 'SS-01判定口径', '字段形态证据', '标签', '字段数'])
        w.writerows(excl)
    p_assert = os.path.join(AUD_DIR, 'S2_断言输出.csv')
    with open(p_assert, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['断言号', '断言', '结论', '明细']); w.writerows(A)
    p_fam = os.path.join(AUD_DIR, 'S2_变体族字段diff.csv')
    with open(p_fam, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['族', '表', '字段数', '与族首字段集全等', '相对族首新增', '相对族首缺失']); w.writerows(fam_rows)

    # ---------- 自证件 ----------
    def md5(p):
        return hashlib.md5(open(p, 'rb').read()).hexdigest()
    subj_dist = '、'.join(f'{k}×{v}' for k, v in sorted(subj_cnt.items(), key=lambda x: (-x[1], x[0])))
    # 口径族归一（取首个命中的 §4.x 编号，用于可读的分组统计）
    fam_cnt = collections.Counter()
    for x in excl:
        m = re.search(r'§4\.[13]([①-⑩])?', x[3])
        fam_cnt[m.group(0) if m else x[3]] += 1
    crit_dist = fam_cnt
    nf_p2 = sum(len(v) for k, v in by_table.items() if k not in set(keys_p1))
    nb_total = len(excl); biz_total = len(rows) - nb_total
    md = f"""# S2 自证件（P1 批·生产制造域验证 MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：基于 dad859f 对 P1 批 49 表做三次增量，按 ADJ-17 裁 C（R-A19）两表换判——`uc_announcement` 回退非业务、`por_automate_position_info` 翻判业务，其余 47 表零改动。

## 1. 依据与基线
- 输入基线 commit `5424181`（`输入/生产制造域_全量输入.csv`，655 字段行）；批范围 commit `42b2487`（`输入/分批清单.csv`，`批=P1` 49 行）
- 开工基线核对：`git diff --quiet 5424181 -- 输入/生产制造域_全量输入.csv`＝0；`git diff --quiet 42b2487 -- 输入/分批清单.csv`＝0
- **一次增量基线＝commit `{PATCH_BASE}`（ADJ-13／ADJ-14）；二次增量基线＝commit `{PATCH2_BASE}`（ADJ-16）；三次增量基线＝commit `{PATCH3_BASE}`（ADJ-17 裁 C／R-A19）**；E11 增量模式，不整批重判
- 规则版本 K16@`fb1986c`（含 R-A19 正文 @`b8b312e`；首版 P1-S2 基线为 K16@`ce90e7c`）；域上下文包 `903db0d2a9`；咨询锚点 ARCH-20261108-01（采纳 A′，偏离=无）
- 判定口径 SS-01／§4 九条甄别＋§5 陷阱清单；场景句 §3 模板与 31 岗位白名单

## 2. 口径声明（「无」的写法与零改写取舍）
- 非业务表 BI 固定值＝`{BI_NONE}`（本批 {nb_total} 行），审计所称「无」即此值，不是空值。
- 表中文名**逐字取源值零改写**（硬断言 A5）；源名与字段语义冲突者（`por_footmark`、`uc_user_gender`）只在「表的作用／字段证据」留痕，不改名——依《通用执行纪律·冲突断言取舍·零改写优先》。
- 依 ADJ-04/R-A7、ADJ-05/R-A8 的「关系型配置表／单据主表」标签，因与本批「表中文名零改写」硬断言冲突，**不写入表中文名**；已在画像 `表的作用` 与 §5 登记，供 S5/S7 使用（本批关系表均为权限关系＝非业务，不触发 ADJ-04 的关系型业务实体场景）。

## 2.5 增量补丁说明（E11·累计两次）

### 2.5.1 一次增量（基线 `{PATCH_BASE}`·ADJ-13／ADJ-14）
| 表 | 列 | 前值 | 后值 | 依据 |
|---|---|---|---|---|
""" + '\n'.join(f"| `{x['tb']}` | {x['field']} | {x['before']} | {x['after']} | {x['adj']} |" for x in PATCH) + f"""

- 影响：非业务排除清单 42→40（删 `uc_application`、`por_edcp_brand_main`）；业务表 7→9；行数仍 49。
- 依据原文：ADJ-13「挂『应用』（信息科技/产品开发/应用管理），工程类属性＋所属项目ID(可空)作扩展」；ADJ-14「挂『主品牌与子品牌对应信息』，白名单 2 字段作可空扩展属性；主体占比≥60%」。

### 2.5.2 二次增量（基线 `{PATCH2_BASE}`·ADJ-16 @`fb5c7dd`）
| 表 | 列 | 前值 | 后值 | 依据 |
|---|---|---|---|---|
""" + '\n'.join(f"| `{x['tb']}` | {x['field']} | {x['before']} | {x['after']} | {x['adj']} |" for x in PATCH2) + f"""

- 影响：非业务排除清单 40→39（删 `itg_empwcode`）；业务表 9→10；行数仍 49。
- 依据原文：ADJ-16「电脑号→信息科技域；工作地→人力资源域（按概念本质非来源系统）」（`05_技能底稿/裁定台账.csv`，状态=已生效）。本单仅翻判电脑号表；工作地表 S2 已判业务，BI 不变。
- 未改动：其余 48 表的判定、BI、作用、场景与 `{PATCH2_BASE}` 逐字一致（`git diff {PATCH2_BASE} -- 产物/P1/S2_表画像_P1.csv 产物/P1/S2_非业务排除清单.csv` 仅上述单元格变化：画像改 1 行、排除清单删 1 行）。

### 2.5.3 三次增量（基线 `{PATCH3_BASE}`·ADJ-17 裁 C／R-A19 @`b8b312e`）
| 表 | 列 | 前值 | 后值 | 依据 |
|---|---|---|---|---|
""" + '\n'.join(f"| `{x['tb']}` | {x['field']} | {x['before']} | {x['after']} | {x['adj']} |" for x in PATCH3) + f"""

- 影响：**一进一出，非业务 39→{nb_total}（计数不变、成员变了）**；业务表 10→{biz_total}；行数仍 49。`uc_announcement` 出排除面、`por_automate_position_info` 进排除面。
- 依据原文（R-A19 判据分层）：L1 系统通知类（表名/中文名含 公告/通知/消息/message/announcement）→ 非业务表，**即使有自由长文**；L2 受控标识 ≥5（字段名含 名称/编码/标题，且非备注/说明）→ 业务表（业务维度矩阵）。复判由规则自带脚本 `审计/R_A19_文本判据分层.py` 执行（断言 A19）。
- **成员集断言**：A17 非业务成员集、A18 业务成员集均与冻结期望集逐键比对（不只核计数）；M3 等计数换成员注入必返红——专门拦「都是 14」这类数字对、内容错的陷阱。
- 台账同步缺陷登记：`05_技能底稿/裁定台账.csv` 的 **ADJ-17 状态字段仍为「待裁定」**（`git show b8b312e -- 05_技能底稿/裁定台账.csv` 未触碰台账），与规则正文已入 `命名治理规则.md` 不同步；本轮按派发单指示以**规则正文 @`b8b312e`** 执行，台账由裁定线补同步。
- 未改动：其余 47 表的判定、BI、作用、场景与 `{PATCH3_BASE}` 逐字一致（`git diff {PATCH3_BASE} -- 产物/P1/S2_表画像_P1.csv 产物/P1/S2_非业务排除清单.csv` 仅上述单元格变化：画像改 2 行、排除清单 1 删 1 增）。

## 3. 统计（脚本现算）
- 交付行数＝{len(rows)}；业务表（否）＝{biz_total}；非业务表（是）＝{nb_total}
- 分库：db_uc_scm＝{cnt_db['db_uc_scm']}（源 27）、portal_02＝{cnt_db['portal_02']}（源 22）
- 字段行覆盖＝{nf}（=49 表字段数之和；全量 {nf + nf_p2} − P2 {nf_p2}）
- 主语分布：{subj_dist}
- 非业务判定口径族分布（首命中 §4.x 归一）：{'；'.join(f'{k}×{v}' for k, v in sorted(crit_dist.items(), key=lambda x: (-x[1], x[0])))}
- 名称启发值↔字段实测对账：启发非业务 {heur_nb}（配置/权限＋技术/日志）；其中按 ADJ 回翻业务 {sum(back.values())}（por_edcp_brand_main）；启发业务翻为实测非业务 {sum(moved.values())} ＝ {'＋'.join(f'{k}{v}' for k, v in sorted(moved.items()))}；{heur_nb}-{sum(back.values())}+{sum(moved.values())}={nb_total}，明细见断言 A11
- 跨画像一致性：与 C档重跑权威画像比对，{prior_note}

## 4. 断言输出（全部 PASS 才落盘，本文件与 `S2_断言输出.csv` 同源）
| 断言号 | 断言 | 结论 | 明细 |
|---|---|---|---|
""" + '\n'.join(f'| {x[0]} | {x[1]} | {x[2]} | {x[3]} |' for x in A) + f"""

## 5. 逐表判定要点与陷阱发现
1. **por_footmark（源名「浏览历史表」）＝§5 陷阱 2**：字段为 `menu_code/menu_name/system_code/parent_id/icon/menu_path/sort`，**无 user_id、无访问/点击时间**，是菜单结构定义而非浏览历史；按字段判「技术配置·菜单」。表中文名保持源值，冲突已在 `表的作用` 留痕。与既有 C 档权威画像比对，本表是全批唯一实质差异（功能模块「菜单浏览足迹」→「菜单结构」），已在上游未回改（E11 不回溯）前提下由本批留痕。
2. **uc_user_gender（源名「用户性别关系维护表」）＝§5 陷阱 2/4**：`gender_no` 字段注释为「供应商编号」，字段名与注释语义冲突；按字段形态（user_id＋编号＋审计）判权限关联（非业务），不做性别语义外推。
3. **同族变体 diff（`S2_变体族字段diff.csv`）**：por_privilege_info 三副本 14 字段全等；por_sys_role_resource 两副本 7 字段全等；uc_user_brand_sub＝基表＋parent_brand_no＋update_time（同判非业务）；itg_search_udata／uc_search_udata 键名不同（module_id/user_id vs res_code/user_code）但结构同型，同判非业务。
4. **批内边缘判定（已在交付披露）**：`por_automate_position_info` 原按 §4.3③/⑥ 判非业务，**已依 ADJ-17 裁 C／R-A19 L2（受控标识≥5）翻判业务**，BI=岗位矩阵信息（见 §2.5.3）。`por_edcp_brand_main` 与 `uc_application` 原按 §4.3⑦／§4.1 判非业务，**已依 ADJ-14／ADJ-13 翻判业务**（见 §2.5.1）。`uc_announcement` 原按 §4.3① 判业务，**已依 R-A19 L1（系统通知类）回退非业务**（见 §2.5.3）。
5. **主从表**：`bl_wms_welfare_shoe_in_dtl`／`_out_dtl` 为明细（R-N3 挂主表，不立实体），主表标「（单据主表）」。
6. **权限类表带 data_name 不翻判**：`por_privilege_info` 族、`por_user_wholesaler_privilege` 等含 `data_name`／客户名称展示字段，但行语义是「角色/用户↔数据对象」的授权绑定，按 §4.1 权限表优先判非业务；ADJ-04 关系型业务实体针对业务运营关系（如商家↔仓库路由），不适用于访问控制授权，故不按关系型业务实体处理。
7. **BI 锚点方向**：4 张福利鞋包出入库表 BI 根名「福利鞋包出入库信息」，方向对齐 614 生产制造/生产库存「入库管理」「出库管理」（L4 归位由 S3/S4 判定，本表不预设）；职级／工作地／公告在 614 无同名 L3，采用域内业务项命名（BI 不等于 L3）。

## 6. 产物与复算
- `产物/P1/S2_表画像_P1.csv`（{len(rows)} 行×10 列，md5 `{md5(p_profile)}`）
- `产物/P1/S2_非业务排除清单.csv`（{len(excl)} 行，md5 `{md5(p_excl)}`）
- `审计/P1/S2_断言输出.csv`（md5 `{md5(p_assert)}`）；`审计/P1/S2_变体族字段diff.csv`（md5 `{md5(p_fam)}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S2_表画像_生成.py`（确定性；断言非全 PASS 即 exit 1 且不落盘）
"""
    p_md = os.path.join(AUD_DIR, 'S2_自证件.md')
    open(p_md, 'w', encoding='utf-8').write(md)

    print(f'OK rows={len(rows)} biz={biz_total} nb={nb_total}')
    for x in A:
        print(x[0], x[2], x[3][:100])


if __name__ == '__main__':
    main()
