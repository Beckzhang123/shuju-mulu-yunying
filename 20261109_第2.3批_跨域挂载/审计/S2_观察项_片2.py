#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 表画像·片2 观察项登记（供 QC 裁定；每条带证据指针与影响行）"""
import csv

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'

OBS = [
    {'观察号': 'O1', '类别': '判据偏离·已由 ADJ-31 裁定',
     '标题': '7 行时点快照/备份判 EXCLUDE，未按 R-A34a（EXCLUDE↔业务表→NORMAL）',
     '影响行数': 7,
     '影响行': 'portal.por_privilege_info_bk20230717；portal_02.por_privilege_info_bk20230717；'
              'portal.por_privilege_info_20221101；portal.por_privilege_info_bk20240508；'
              'portal.por_user_index_privilege_20221201；portal.por_sys_role_resource_bk20240424；'
              'portal.por_sys_role_resource_20221101',
     '证据': '逐表字段集与各自在册主表全等（14/14、14/14、14/14、14/14、10/10、7/7、7/7，diff 0），主表同片在册；'
             'R-A21 EXCLUDE 判据明列「备份/迁移」；R-A34a 前提「误排除会永久丢表」在本情形不成立。'
             '族内一致性：主表 T2（挂靠）与时点副本 EXCLUDE（排除）分列，证据见 审计/S2_族内观察_片2.csv 快照备份族行。',
     '建议': '判据细化：R-A34a 增加前置「同片存在字段全等的主表时，备份/快照维持 EXCLUDE」；本条提请 QC 裁定，'
             '若裁定按 R-A34a 执行，7 行改回 NORMAL（改动仅终裁处置/是否非业务表/BI/排除理由四列）；'
             '已由 ADJ-31/R-A35 裁定维持 EXCLUDE（R-A34a 抬升撤销）@441b10c，产物 5 行仲裁依据文本已同步'},
    {'观察号': 'O2', '类别': '分类器缺陷',
     '标题': 'R-A21 REPORT_EN 正则 `FACT` 未加词边界，误命中表名中的 "factory"',
     '影响行数': 1,
     '影响行': 'db_uc_scm.uc_user_factory（归档值与分类器原判均为 T1/报告数据，判据层 L1.5-报告数据）',
     '证据': '字段为 user_id＋factory_no＋审计，零度量、无统计期、无指标值；T1 语义（报告数据）不成立。'
             '同库 uc_user_brand/uc_user_division 等 6 张同形权限关联表均判 T2，本表同族应同判。本站终裁 T2。',
     '建议': '分类器 REPORT_EN 改为 `(?<![A-Za-z])FACT(?![A-Za-z])` 或 `(^|_)FACT(_|$)`；本条属工具层缺陷，'
             '本片仅在终裁层纠正，未修改仓库内分类器（避免影响片1/片3已交付基线），提请规则 Owner 修复'},
    {'观察号': 'O3', '类别': '分类器缺陷·T2 判据面',
     '标题': 'R-A21 的 T2 判据依赖中文名/表名关键词，账户、偏好、菜单、项目等系统命名表漏判为 NORMAL',
     '影响行数': 17,
     '影响行': 'portal.por_privilege_user_group、por_dd_app_user、por_dd_app_system_user、por_prompt_info、por_footmark；'
              'portal_02.por_privilege_user_group、por_dd_app_user、por_dd_app_system_user、por_footmark；'
              'db_uc_scm.uc_user、uc_user_gender、uc_favorite、uc_project、uc_resource、itg_search_udata、uc_search_udata；'
              'db_uc_new.bas_brand_company',
     '证据': '上述表字段均为账户凭据/双键授权关联/菜单功能点/收藏与查询偏好/关联关系表，零业务度量；'
             '§4.1（权限表/菜单表/关系表）、§4.3#2（仅 ID 对 ID）、§4.3#4（登录凭据/令牌会话）、§4.3#9（收藏偏好）'
             '判非业务。派发单 F2「T2 占比 58% 最高、须复核是否过宽」的复核结论为双向：'
             'T2→NORMAL 5 行（本片 O4/品牌主数据）＋NORMAL→T2 17 行＋T1→T2 1 行，净效应 T2 上升至 67 行（ADJ-32 后实测）。',
     '建议': 'T2 判据增补「字段形态」通道（零度量＋仅 ID 对/凭据字段 → T2），不依赖中文名关键词；'
             '本条与 O2 一并提请规则 Owner 评估，未在本片改分类器'},
    {'观察号': 'O4', '类别': '分类器缺陷·假阳',
     '标题': 'R-A21 的 `^SYS_` 前缀规则把系统命名的业务主数据表误判 T2',
     '影响行数': 3,
     '影响行': 'db_uc_new.sys_organization（组织机构树）、db_uc_new.sys_company（租赁公司主体）、db_uc_new.sys_notice（公告）',
     '证据': 'sys_organization 为 code/name/parent_id/parent_ids 完整组织树，§4.3#4 明列「组织主数据（组织树实体）判业务表」，'
             '614 在册「人力资源/组织管理/内部组织」；sys_company 含 linkman/work_phone/mobile_phone/address 业务主体属性（§4.2）；'
             'sys_notice 含 title/content/notice_type（§4.3#1 承载投放内容）。三表均无配置项特征。',
     '建议': '`^SYS_` 前缀仅作弱信号，须叠加字段形态复核；本片仅终裁层纠正'},
    {'观察号': 'O5', '类别': '判据边界·已由 ADJ-32 裁定',
     '标题': '推送状态类表（消息体＋消费状态）T2 与 EXCLUDE 边界未定',
     '影响行数': 2,
     '影响行': 'portal.por_bpc_msg_record、portal_02.por_bpc_msg_record（本片判 T2；同批片3 outside_interface_db.tbl_platform_push_message 判 EXCLUDE）',
     '证据': '本表字段 employee_code/system_code/topic/msg_info/msg_status/msg_status_detail，无业务单号无店铺；'
             '按 §4.1「推送状态表」倾向非业务，按 R-A21 EXCLUDE 清单（日志/临时/备份/迁移/序列/附件/中间表）不含推送状态故留 T2 挂靠。'
             '两片口径差异来自判据清单本身未收口，非执行差异。',
     '建议': '由 catalog-lead 统一片1/片2/片3 口径：推送状态类是否纳入 EXCLUDE 清单；'
             '已由 ADJ-32/R-A36 裁定：⑤纯投递状态→EXCLUDE @04f7bfe，por_bpc_msg_record×2 终裁已改 EXCLUDE'},
    {'观察号': 'O6', '类别': '族内一致性·已登记',
     '标题': '快照/备份族与在册主表处置类不同（主表 T2、时点副本 EXCLUDE）',
     '影响行数': 7,
     '影响行': '同 O1 清单',
     '证据': '族内一致性口径为「同名跨库族处置类应一致」；本族成员与主表非同表（主表 vs 时点副本），'
             '按 R-A21 主表挂靠（T2）与备份排除（EXCLUDE）分别处置，已在 审计/S2_族内观察_片2.csv「快照备份族」行给出字段集 diff 与理由。',
     '建议': '接受为设计内差异；如 QC 要求同族单值，则按 O1 裁定同步调整'},
]

with open(f'{TASK}/审计/S2_观察项_片2.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['观察号', '类别', '标题', '影响行数', '影响行', '证据', '建议'])
    w.writeheader()
    w.writerows(OBS)
print('wrote 观察项', len(OBS))
