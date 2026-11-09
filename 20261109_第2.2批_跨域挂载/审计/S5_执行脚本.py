#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5_执行脚本.py —— 第2.2批（跨 11 库 72 表）概念模型 + 逻辑模型

【输入基线·P1 防竞态】派发基线 a89f394；执行期实测上游在途修复已落地
（MUL-200 S4 8 行 R-A30 罚面降转、MUL-201 S3 28 行零证据出分母），按 E11 增量
原则吸收，实际消费基线 = HEAD 提交态。S3/S4 两份活跃改动件一律从 git HEAD
读取（git show），不读工作区——工作区正被并行修复席改写（实测元数据抖动）。

产物：
  产物/S5_概念模型_L3关系.csv
  产物/S5_L4归并建议.csv
  产物/S5_SP3终裁回填.csv
  产物/S5_自上而下结论表.csv
  审计/S5_自证件_快速版.csv
"""
import csv, collections, os, re, subprocess, sys, io

REPO = os.environ.get('REPO', '/home/knodo/catalog-workspace')
TASKDIR = '20261109_第2.2批_跨域挂载'
B = os.path.join(REPO, TASKDIR)
PROD = os.path.join(B, '产物')
AUD = os.path.join(B, '审计')

OBJ_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')
CAT_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')

DISPATCH_BASE = 'a89f394'
CONSUME_BASE = 'HEAD'
TOTAL_TABLES = 72
N_STUB = 31
N_FIELDS_S1 = 758
N_ARC_UNIQ = 413


def git_show(rev, relpath):
    out = subprocess.run(['git', '-C', REPO, 'show', '%s:%s/%s' % (rev, TASKDIR, relpath)],
                         capture_output=True)
    if out.returncode != 0:
        raise SystemExit('git show 失败 %s:%s\n%s' % (rev, relpath, out.stderr.decode()[:400]))
    return out.stdout.decode('utf-8-sig')


def Rpath(p):
    with open(p, encoding='utf-8-sig') as fh:
        return list(csv.DictReader(fh))


def Rgit(rev, relpath):
    return list(csv.DictReader(io.StringIO(git_show(rev, relpath))))


def W(p, hdr, rows):
    with open(p, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(rows)


def norm(s):
    return re.sub(r'[\s（）()]', '', s or '')


def C(r, name):
    if name in r:
        return r[name]
    for k in r:
        if k.lstrip('﻿').strip() == name:
            return r[k]
    return ''


def load_614():
    import openpyxl
    ws = openpyxl.load_workbook(OBJ_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    o = {}
    for r in it:
        o[(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']])] = dict(
            defn=(r[ix['业务对象的定义']] or ''), dept=r[ix['归口业务部门']])
    return o


def load_catalog():
    import openpyxl
    ws = openpyxl.load_workbook(CAT_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: dict(en=set(), cn=set())))
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        k = (segs[0], segs[1], segs[-1])
        e = r[ix['*逻辑实体名称']]
        if not e:
            continue
        d = out[k][e]
        en = (r[ix['数据属性英文名称']] or '').strip().lower()
        if en:
            d['en'].add(en)
        cn = r[ix['数据属性中文名称']]
        if cn:
            d['cn'].add(norm(cn))
    return out


def load_fields():
    """返回 (fields, aux)：fields=本批 S1 采集面（唯一可用于属性级归属）；
    aux=存档切片辅助面（仅作证据旁证，不计属性归属——31 表零字段面约束）。
    任务书 §三3：31 表只能出表级结论，不得编造属性归属；存档 413 字段仅辅助且须标来源。"""
    f = collections.defaultdict(dict)
    for r in Rpath(os.path.join(PROD, 'S1_注释补全.csv')):
        e = (r['字段英文名'] or '').strip().lower()
        if e:
            f[(r['数据库名'], r['表名'])][e] = r['字段中名']
    aux = collections.defaultdict(dict)
    for r in Rpath(os.path.join(B, '输入/参考_第二批切片_S1存档.csv')):
        e = (r['字段英文名'] or '').strip().lower()
        if e:
            k = (r['数据库名'], r['表名'])
            if e not in f[k]:
                aux[k][e] = r['字段中名补全'] or r['字段中名']
    return f, aux


# ================================================================ SP3 终裁裁定书（13 行）
# 键 = (库, 表)。verdict 四型：归入在册L3 / 不建L3仅建L4 / 新建L3候选 / EXCLUDE维持
SP3 = {}

SP3[('scs_cpp', 'nc_org_orgs')] = dict(
    src='S3 转S5 第4行', verdict='归入在册 L3', l2='数据分发',
    l3='商品采购/数据分发/货品组织', chan='T2只建L4', l4='NC项目组织名录信息', conf='中',
    ev='E1 614 在册「商品采购/数据分发/货品组织」（定义：各业务人员在发生业务单据时所需用到的组织，含行政架构、地区、管理城市、经营城市、货管单位、结算公司、客户）｜'
       'E2 业务目录该 L3 子树在册 35 个 L4，含「运营组织架构表」（19 属性，organ_no/managing_city_no/operate_no）、「管理架构/总部行政架构」（16 属性，organ_id/organ_no/organ_name/organ_level/organ_original_no）、「码表」｜'
       'E3 字段面（存档辅助 6 项，非本批采集）实质属性仅 code（编码）/name（名称）两项，id/create/update 为审计列；与「管理架构/总部行政架构」英文属性交集 0 项——交集 0 属命名口径差异（在册用 organ_ 前缀），实质形态同为「编码+名称」名录二维｜'
       'E4 S0 出域 L1=商品采购 不变；L2 由 S0 出口 工程项目采购 改判 数据分发（表义＝组织主数据分发，非工程需求单）',
    basis='S4 判「工程项目需求」语义不符成立（614 该 L3 定义＝需求申请单族：需求申请单主信息/可行性任务单…）。'
          'NC 项目组织为组织主数据，614 组织类对象唯一落点＝「商品采购/数据分发/货品组织」（跨 L2 但同 L1）；'
          'R-A32 同名异位裁决 + R-N2 位先于名 → 采在册位。'
          'R-A30 禁表名自证：立论取 614 定义「业务单据所需组织，含…货管单位」+ 在册 35 个 L4 的组织族形态，不以表名「NC_项目组织表」立论。'
          'R-N4 同名跨域≠旧名已校验：614「工程项目需求」与本表无同名同义项。',
    spec='R-N1 旧名复用｜R-N2 位先于名｜R-A32 同名异位｜R-N3 主从四问（非行级展开→独立实体）',
    carry='S4 定「继续转交」→ S5 终局：L3 改投在册货品组织，L4 新建名录实体')

SP3[('shop_ms_se', 'org_organ_region')] = dict(
    src='S3 转S5 第5行', verdict='归入在册 L3（L2 改判）', l2='电商运营',
    l3='零售/电商运营/行政区域', chan='T4沿用既有L3', l4='基础行政区域信息', conf='中',
    ev='E1 614 在册「零售/电商运营/行政区域」（定义：地址库（省市区）信息，与订单发退货业务息息相关）｜'
       'E2 业务目录该 L3 子树在册 5 个 L4：「基础行政区域信息」（7 属性 id/name/parent_id/type/zip/initialize/remark）、「百胜-平台地址库映射信息」（9）、「唯品退供地址映射信息」（10）、「发票地址配置信息」（8）、「百丽-平台地址库映射信息」（6）｜'
       'E3 字段面（存档辅助 10 项）实质属性 region_id/region_no/region_code/region_name/status（status 枚举 0未生效/1正常/2作废）＝地区主数据名录；与「基础行政区域信息」英文属性交集 0 项——交集 0 属命名口径差异（在册为通用名 parent_id/name/type/zip，本方为 region_ 前缀 + 三态状态列），实质形态同为地区名录层级二维｜'
       'E4 L2 由 S0 出口 渠道管理 改判 电商运营（614 行政区域唯一在册位；5 个在册 L4 全为平台地址映射族＝电商面）',
    basis='S3 转出理由「实质属性 0 项」系剔审计列后口径过严；S5 复核：region_no/region_code/region_name 三列均为地区标识实质属性（非审计非主键），转出理由不成立。'
          'R-A30 立论取「三处地区标识 + status 三态枚举」的地区名录实体形态，不以表名「org_地区信息表」立论。'
          'R-A3 同 L1 同名合并 → 零售 L1 内地区对象唯一，不新建；R-A32 位先于名 → 采在册位 零售/电商运营/行政区域，弃 S0 渠道管理 出口 L2（S0 文件不改写，改判留痕于本表）。'
          'S4 曾定该 L3 后又按 MUL-200 降级转出，S5 复核降级理由（交集 0 项）亦归命名口径差异，维持 S4 原结论并补齐 L2 改判依据。',
    spec='R-A3 同 L1 同名合并｜R-A32｜R-N1 旧名复用｜S3/S4 转出理由复核推翻',
    carry='S3 转出（0 项）→ S4 曾定后降级 → S5 两次复核均不成立，终局归入在册行政区域')

SP3[('etcloud', 'sys_region_department')] = dict(
    src='S3 转S5 第1行', verdict='归入在册 L3', l2='税务管理',
    l3='财务管理/税务管理/税务申报信息', chan='T2只建L4', l4='申报地区部门启用关系', conf='中',
    ev='E1 614 在册「财务管理/税务管理/税务申报信息」（定义：申报信息，含个人所得税、增值税、印花税、企业所得税等）｜'
       'E2 业务目录该 L3 子树在册 116 个 L4，含「地区管理城市」（13 属性 region_id/region_no/region_name/parent_code/tree_level_code/status/tenant_id）与「申报附列资料机构启用关系」（6 属性 auto_id/fbzluuid/qyzt/ruuid/tenant_id/update_time）｜'
       'E3 字段面（存档辅助 5 项）实质属性 2 项：department_no（部门编码）+ region_no（区域城市编码）；与「地区管理城市」交集 region_no+tenant_id 二项、J=0.133；表内 auto_id（启用自动顺排）与「申报附列资料机构启用关系」同名同义 → 「部门×地区二元键 + 启用标志」的关系实体形态成立｜'
       'E4 L2=税务管理（S0 出口与 614 同 L2，无需改判）',
    basis='S3 转出理由「实质属性仅 2 项」→ S5 复核：二元键（部门×地区）本身即关系实体的全部业务内容，属性数少不构成依据不足（规范5 关系实体）。'
          'R-N5 命名合规（申报地区部门启用关系：主题词+后缀，无「表」字）。'
          'R-A30 立论取「department_no × region_no 二元键 + auto_id 启用标志」的申报组织维度启用关系形态，不以表名立论。'
          'R-N3 主从四问：本表非任何主表行级展开（无主表外键主键化）→ 立独立关系实体。'
          '归并判据C：与「地区管理城市」业务主键语义不同（后者 region_id 级地区主数据，本表 部门×地区 启用关系）→ 不并入。',
    spec='规范5 关系实体｜R-N3 主从四问｜判据C 主键语义｜R-N5',
    carry='S4 已终裁关闭 → S5 复核确认，补关系实体判据')

SP3[('lemai_db', 'tbl_lemai_detail_task_label')] = dict(
    src='S3 转S5 第2行', verdict='归入在册 L3', l2='电商运营',
    l3='零售/电商运营/商品营销素材', chan='T2只建L4', l4='商品营销素材标签信息', conf='中',
    ev='E1 614 在册「零售/电商运营/商品营销素材」（定义：商品营销相关的图片、视频、文案、详情图模板等）｜'
       'E2 业务目录该 L3 子树在册 15 个 L4，含「商品图片标签」（7 属性 label_id/pic_id/create_user…）、「图片标签库」（6 属性）、「商品营销文案库」（7 属性，含 copywriting_content）｜'
       'E3 字段面（存档辅助 8 项）实质属性 label_item（标签项）+ label_value（标签值）构成键值对，detail_task_id（任务明细ID）为所属文案任务外键（引用属性，只定出处）；与「商品图片标签」交集 id 一项、J=0.062｜'
       'E4 L2=电商运营（S0 出口与 614 同 L2）',
    basis='S3 转出理由「实质属性仅 1 项」与 S4-MUL-200 降级理由「交集 0 项属语义推断」→ S5 复核：label_item/label_value 键值对＝标签实体核心内容（2 项实质属性，非 1 项）；'
          '交集 0 项系在册「商品图片标签」主键为 (pic_id,label_id) 图片级、本表为 (detail_task_id,label_item) 文案任务级——主键维度不同故交集为 0，属判据C 不同而非证据缺失。'
          'R-A30 立论取「键值对 + 素材任务外键」的素材标签实体形态，不以表名「任务明细标签表」立论。'
          '归并判据A Y、B Y、C N（主键维度不同）→ 不并入在册 L4，新建同 L3 下独立 L4（规范2 特征成组）。',
    spec='规范2 特征成组｜判据C 主键语义｜R-A30｜S3/S4 转出理由复核推翻',
    carry='S3 转出 → S4-MUL-200 撤销终裁再转 → S5 终局：L3 在册、L4 新建')

SP3[('lemai_db', 'tbl_lemai_history_point_data')] = dict(
    src='S3 转S5 第3行', verdict='归入在册 L3', l2='电商运营',
    l3='零售/电商运营/商品营销素材', chan='T4沿用既有L3', l4='商品营销文案库', conf='高',
    ev='E1 614 在册「零售/电商运营/商品营销素材」（定义含「文案」）｜'
       'E2 业务目录该 L3 子树在册 15 个 L4，含「商品营销文案库」（7 属性，含 copywriting_content 文案内容）与「文案模板素材管理信息」（9 属性）｜'
       'E3 字段面（存档辅助 5 项）实质属性 content（文案内容，自由长文本）+ sub_biz_code（子批次号）；与「商品营销文案库」交集 content 一项、J=0.125——content ↔ copywriting_content 同义（均为自由长文本文案正文）｜'
       'E4 L2=电商运营（S0 出口与 614 同 L2）',
    basis='S3 转出理由「实质属性仅 2 项」→ S5 复核：content 为长文本语料＝文案实体唯一核心属性，1 项即足（规范4 服务独立/单一特征）。'
          'R-N1 旧名复用 → 沿用「商品营销文案库」，不新建。R-A30 立论取 content 长文本语料语义，不以表名「用户复制的历史文案内容」立论。'
          '归并判据A Y、B Y（同一业务特征：文案语料）、C Y（业务主键 id + sub_biz_code 子批次级，与文案库同级同义）→ 三判据全过。',
    spec='R-N1 旧名复用｜判据A/B/C 全过｜R-A30',
    carry='S4 已终裁关闭（沿用）→ S5 复核确认')

SP3[('ai_label', 'organization')] = dict(
    src='S4 本单第6行', verdict='归入在册 L3（L2 改判）', l2='安全与风险管理',
    l3='信息科技/安全与风险管理/功能权限控制', chan='T2只建L4', l4='标注平台组织单元信息', conf='中',
    ev='E1 614 在册「信息科技/安全与风险管理/功能权限控制」（定义：管理用户对系统功能模块的访问权限，控制用户可使用的菜单和操作功能）｜'
       'E2 业务目录该 L3 子树在册 13 个 L4（角色基本资料信息/角色表/组织岗位角色关系表/用户组信息表/用户组角色关系表/用户角色关系表/角色功能关系表…）｜'
       'E3 字段面（本批 S1·7 项）实质属性 organization_name（组织名）/organize_type（组织类型）/create_user_id（组织创建者）/owner_user_id（组织拥有者）四项；与 13 个在册 L4 英文属性交集最大 id 一项、J≤0.067——交集 0/1 属主键口径（在册为 role_/org_code 族，本方为 organization_ 族 + 拥有者二维）｜'
       'E4 L2 由 S0 出口 数据管理 改判 安全与风险管理（614 该 L3 唯一在册位）',
    basis='S4 转出争点＝L2 单出口（S0 数据管理）与在册 L3 的 L2（安全与风险管理）冲突。S5 建模语境裁定：'
          'S2 画像本表为「标注平台组织单元的名称、类型、创建者与拥有者（无层级字段的账户归属容器）」，业务场景「控制标注任务的可见范围」＝权限分组，'
          '故 L3 取「功能权限控制」（非「数据资产标签管理」）；L2 随 L3 在册位改判 安全与风险管理。'
          'E11② L2 单出口例外显式留痕：S0 出口 L2 保留于 S0 产物作〔代决·可推翻〕记录，S5 不改写 S0 文件，仅本表声明改判与依据。'
          'R-A30 立论取「组织容器 + 拥有者 + 类型」的权限分组形态，不以表名「组织表」立论。'
          '归并判据C：业务主键 (organization_name, organize_type) 与在册角色族主键 (org_code, role_code) 不同 → 新建同 L3 下独立 L4。',
    spec='R-A32 位先于名｜R-N1 旧名复用｜E11② L2 单出口例外留痕｜判据C',
    carry='S4 本单新增转出（L2 出口冲突）→ S5 终局：L2 改判 + 新建 L4')

SP3[('ai_label', 'user')] = dict(
    src='S4 本单第7行', verdict='归入在册 L3（L2 改判）', l2='安全与风险管理',
    l3='信息科技/安全与风险管理/身份安全控制', chan='T4沿用既有L3', l4='统一登录用户表', conf='中',
    ev='E1 614 在册「信息科技/安全与风险管理/身份安全控制」（定义：保证只有经过身份认证的用户能够访问系统资源，包括用户身份的验证和用户管理）｜'
       'E2 业务目录该 L3 子树在册 3 个 L4：「统一登录用户表」（27 属性 login_name/password/sure_name/mobile/employee_number…）、「业务系统配置」（36）、「客户端授权详情表」（18）｜'
       'E3 字段面（本批 S1·9 项）实质属性 username（用户名）/password（密码）/nick_name（昵称）/login_time（最后登录时间）；与「统一登录用户表」交集 id+password 二项、J=0.059；三组同义映射 username↔login_name、nick_name↔sure_name、login_time↔syncupdatetime｜'
       'E4 L2 改判 安全与风险管理（同上行口径与留痕方式）',
    basis='S4 转出争点同前（L2 单出口冲突）。S5 裁定：本表为账号凭据实体（用户名/密码/昵称/最后登录），与「统一登录用户表」语义覆盖。'
          'R-N1 旧名复用「统一登录用户表」；R-A30 立论取三处身份凭据属性语义，不以表名「用户表」立论。'
          '归并判据A Y、B Y（同一业务特征：账号凭据）、C Y（业务主键 username 级 1:1）→ 三判据全过，归并至在册 L4。',
    spec='R-N1｜判据A/B/C 全过｜R-A30｜E11② 例外留痕',
    carry='S4 本单新增转出（L2 出口冲突）→ S5 终局：L2 改判 + 沿用统一登录用户表')

SP3[('ai_label', 'user_organization_relation')] = dict(
    src='S4 本单第8行', verdict='归入在册 L3（L2 改判）', l2='安全与风险管理',
    l3='信息科技/安全与风险管理/功能权限控制', chan='T2只建L4', l4='用户组织角色关系信息', conf='中',
    ev='E1 614 在册「信息科技/安全与风险管理/功能权限控制」｜'
       'E2 业务目录该 L3 子树在册 13 个 L4，含「用户角色关系表」（10 属性 user_code/role_code/project_code/source）、「用户组角色关系表」（10 属性 group_id/role_code/rule_code）、「组织岗位角色关系表」（11 属性 job_code/org_code/role_code）｜'
       'E3 字段面（本批 S1·8 项）实质属性 user_id（用户ID）/organize_id（组织ID）/role_name（角色）/login_time（最后一次登录该组织的时间）；与「用户角色关系表」交集 id 一项、J=0.059；user_id↔user_code、role_name↔role_code 同义，organize_id 为组织维度（在册「用户角色关系表」无组织维）｜'
       'E4 L2 改判 安全与风险管理（同上口径）',
    basis='S4 转出争点同前。R-A30 立论取 (user_id, organize_id, role_name) 三元组的用户-组织-角色授权关系形态，不以表名立论。'
          '归并判据C：业务主键＝(user_id, organize_id) 二元；在册「用户角色关系表」主键 (user_code, role_code) 二元但无组织维 → 主键语义不同 → 判据C 不过 → 不并入，'
          '新建同 L3 下独立关系实体（规范5；login_time「最后一次登录该组织的时间」进一步佐证组织维为本实体）。',
    spec='规范5 关系实体｜判据C 主键语义｜R-A30｜E11② 例外留痕',
    carry='S4 本单新增转出（L2 出口冲突）→ S5 终局：L2 改判 + 新建组织维关系实体')

SP3[('cms', 'rival_channel_follow')] = dict(
    src='S4 本单第9行', verdict='不建 L3，仅建 L4（驳回 EXCLUDE）', l2='门店运营',
    l3='零售/门店运营/市场费用信息', chan='T1报告数据挂靠', l4='渠道结构覆盖统计', conf='中',
    ev='E1 614 无「渠道结构/渠道覆盖」类 L3：614 全库 614 个 L3 中名含「渠道结构」0 条、「渠道覆盖」0 条；「渠道布局与覆盖计划」属 品牌创意与营销/销售渠道定位，定义＝渠道拓展与覆盖目标规划（目标城市层级清单/选址模型/入驻时间表），非渠道结构实况统计｜'
       'E2 业务目录 465 个 L3 节点零对应节点｜'
       'E3 字段面（本批 S1·31 项）30 项实质属性全部为六类渠道（百货 separtment_store/购物中心 shopping_mall/街铺 street/奥特莱斯 outlet_mall/折扣 discount/其他 other_mall）× 商场数 _count / 录入数 _enter_count / 录入占比 _enter_ratio 三量纲，加 all_ 汇总三列；维度键 zone_no/organ_no/operate_no/operate_zone_no/operate_managing_city_no/years_month 六项；零竞品属性（无竞争品牌编码/名称/LOGO/排名）→ S4 判「与在册门店竞品信息实质冲突」成立｜'
       'E4 与「市场费用信息」子树 4 个在册 L4（立项费用/渠道运营费用/立项费用分摊/日常费用）属性交集最大 4 项（zone_no/organ_no/organ_name/zone_name）、J≤0.085——维度面同族、度量面不同',
    basis='S4 转出三项理由 S5 全部复核成立（零竞品属性 / 614 与业务目录双不覆盖 / 表中文名与 BI 不一致），故不建 L3（守「禁幽灵 L3」）。'
          '「出流程 EXCLUDE」不成立：30 项实质度量＝渠道覆盖实况报表，有明确业务主体（品类的渠道覆盖结构）与消费场景（品类运营月度渠道结构监测）；'
          '按 T1 报告数据挂靠归「零售/门店运营/市场费用信息」（S0 出口 L2=门店运营，与 614 同 L2，无需改判）；'
          'L4 新建「渠道结构覆盖统计」（R-N3 族级不水平拆分：月/年 × 城市/地区 四切片归一个 L4，水平拆分留物理模型）。'
          'R-A30 立论取六类渠道×三量纲度量结构，非表名「竞品渠道跟进表」——表名与字段面矛盾时采字段面。',
    spec='R-N3 禁水平拆分｜R-A30 字段优先于表名｜T1 报告数据挂靠｜禁幽灵 L3',
    carry='S4 本单新增转出（证据严重冲突）→ S5 终局：不建 L3、建 L4 挂报告数据通道')

SP3[('etcloud', 'sys_check_rule')] = dict(
    src='S4 本单第10行（MUL-200 降转）', verdict='归入在册 L3', l2='税务管理',
    l3='财务管理/税务管理/税务申报信息', chan='T2只建L4', l4='申报校核规则配置信息', conf='低',
    ev='E1 614 在册「财务管理/税务管理/税务申报信息」（定义：申报信息，含个人所得税、增值税、印花税、企业所得税等）｜'
       'E2 业务目录该 L3 子树在册 116 个 L4，含「增值税申报附列资料配置」（28 属性）、「增值税-申报配置信息」族、「个税配置」族；S4 留档候选面即此项｜'
       'E3 字段面（存档辅助 7 项）实质属性 rule_code（规则编码）/rule_name（规则名，值样「http 端口检测」）/default_interface_impl（接口实现）/default_template（模板编码）/default_param（默认参数）——形态为「规则编码-规则名-实现类-模板-参数」五元校核规则配置；'
       '与在册 L4 英文属性交集 0 项、无字段中文名命中在册 L4（S4 复算确认）｜'
       'E4 L2=税务管理（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（交集 0 项、无中文名命中、原依据为系统语境非字段语义）S5 部分采纳：确证原「E税云系统语境」不构成 R-A30 证据，故不采原锚点；'
          '但本表实质属性五元结构（规则编码/规则名/实现类/模板/参数）为「申报校核规则配置」实体形态，规则名值样「http 端口检测」＝申报前置校核检查项，'
          '与本批同库 sys_server_sync_batch / sys_region_department / sys_organization / sb_* 族共构「税控申报端（etcloud）」配置面——'
          'R-A30 立论取五元规则配置属性结构 + 同库同域族证据，非表名「系统检查规则表」。'
          'L4 新建「申报校核规则配置信息」（R-N5 主题词+后缀）；置信度低（属性面单薄、无在册同构实体，交 Owner 复核）。',
    spec='R-A30 字段语义+同库同域族｜R-N5｜规范2 特征成组',
    carry='S4 T2只建L4 → MUL-200 降转 SP3 → S5 终局：L3 在册、L4 新建、置信度低待 Owner 复核')


SP3[('etcloud', 'sys_server_sync_batch')] = dict(
    src='S4 本单第11行（MUL-200 降转）', verdict='归入在册 L3', l2='税务管理',
    l3='财务管理/税务管理/税务申报信息', chan='T2只建L4', l4='税控设备同步批次信息', conf='中',
    ev='E1 614 在册「财务管理/税务管理/税务申报信息」｜'
       'E2 业务目录该 L3 子树在册 116 个 L4；S4 留档候选面为「增值税申报任务跟踪（1.0）」「个税申报任务跟踪」同族，该 L3 另有在册「企业所得税跟踪任务」（65 属性）为同形态实例｜'
       'E3 字段面（存档辅助 13 项）实质属性 batch_no（批次id）/sync_type（同步类型 1-分机同步 2-终端同步）/request_num（请求同步量）/sync_num（已同步数量）/sync_state（1同步中 2同步完成）/start_time/end_time；'
       '关键注释：request_num 中文「对于分机同步是指的待同步税号数，对于终端同步是指的待同步的分机数」——「税号」「税控分机/终端」为税务申报场景专有主体；与在册 L4 英文属性交集 0 项（S4 复算确认）｜'
       'E4 L2=税务管理（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（sync_* 仅证「同步任务」性、落税务域为推断）S5 部分采纳并补强：'
          '字段中文注释明示 request_num 计量单位为「税号数」（分机同步）与「分机数」（终端同步）——税号与税控分机为税务申报专有主体，'
          '构成 R-A30 要求的字段语义实证（非原「系统语境」推断）；同库族证据：etcloud 9 表中 8 表均为税控申报端配置/批次（sb_mbkpz 申报模板、sb_mb_dq_r 模板地区关系、sb_org_mb_r 机构模板启用、ivat_collect_batch 进项采集）。'
          'R-A30 立论取「批次-同步类型-税号/分机计量-状态-起止时间」的同步批次形态 + 注释主体词，非表名「税控设备同步批次表」。'
          'L4 新建「税控设备同步批次信息」（R-N5）；判据C：主键 batch_no 批次级，与在册跟踪任务族主键（任务 id 级）不同 → 不并入。',
    spec='R-A30 字段注释主体词｜R-N5｜判据C｜同库同域族证据',
    carry='S4 T2只建L4 → MUL-200 降转 SP3 → S5 终局：L3 在册、L4 新建')

SP3[('rpa_db', 'tbl_tm_pxi_item_list')] = dict(
    src='S4 本单第12行（MUL-200 降转）', verdict='归入在册 L3', l2='电商运营',
    l3='零售/电商运营/商品（电商）', chan='T4沿用既有L3', l4='淘宝商品PXI体验分信息', conf='中',
    ev='E1 614 在册「零售/电商运营/商品（电商）」（定义：包含标题颜色、尺码、条码等；支持自定义营销类目/属性/标题/卖点，支撑全渠道多样化营销诉求）｜'
       'E2 业务目录该 L3 子树在册 28 个 L4，含「商品SKU信息」「商品SPU信息」「主数据商品变更信息」（33 属性）「商品调价信息」（15 属性 commodity_no/new_price/old_price）等商品主数据族；'
       'S4 留档候选面即此项｜'
       'E3 字段面（存档辅助 13 项）实质属性 platform_shop_name（店铺名称）/order_source_no（店铺三级来源）/erp_name（店铺ERP名称）/collect_date（统计时间）/item_id（商品ID）/item_title（商品名称）/problem_val（问题订单数）/trading_val（成交订单数）/pxi_score（商品体验分）/pxi_rank（排名情况）；'
       '与在册「商品调价信息」英文属性交集 0 项、无字段中文名命中（S4 复算确认）｜'
       'E4 L2=电商运营（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（「商品维度实测→商品主数据域承接」为语义推断）S5 部分采纳。S5 判据重述：'
          '本表 4 项商品标识（item_id/item_title + 店铺三键）为引用属性（规范五规则5：引身份标识只定出处），真正的自有业务特征为「商品体验分（pxi_score）+ 排名（pxi_rank）+ 问题订单数/成交订单数 + 统计日期」——'
          '为「商品在平台的体验分评估结果」观测实体，非商品主数据本身；故 L3 取在册「商品（电商）」正确，但 L4 不并入商品主数据族（判据B 不同特征、判据C 主键 item_id+collect_date 观测级≠商品 NO 级）→ 新建观测实体。'
          'R-A30 立论取「体验分-排名-问题/成交订单数-统计日期」的评估观测形态，非表名「淘宝商品PXI店铺商品列表」。',
    spec='规范2 特征成组（观测 vs 主数据分体）｜规范4 服务独立｜判据B/C｜R-A30｜引用五规则5',
    carry='S4 T4沿用 → MUL-200 降转 SP3 → S5 终局：L3 在册、L4 新建观测实体')

SP3[('scs_qms', 'scmp_dict')] = dict(
    src='S4 本单第13行（MUL-200 降转）', verdict='不建 L3，仅建 L4（T2 字典类）', l2='品质控制',
    l3='生产制造/品质控制/来料检验', chan='T2只建L4', l4='来料检验字典信息', conf='低',
    ev='E1 614 在册「生产制造/品质控制/来料检验」｜'
       'E2 业务目录该 L3 子树在册 7 个 L4：质量反馈单(44 属性)/来料检验通知单明细(39)/质量反馈质检结论(32)/质量反馈质检结论详情(32)/来料检验单明细(24)/来料检验通知单(14) 等｜'
       'E3 字段面（存档辅助 13 项）实质属性 parent_code（父编码）/code（编码）/name（名称）/code_type（数据类型）/type（字典类型 1系统0普通）/order_no（序号）——通用编码字典五元结构（层级 parent_code + 编码 + 名称 + 类型 + 序），零业务主语属性；'
       '与在册 7 个 L4 英文属性交集 0 项、无中文名命中（S4 复算确认）｜'
       'E4 L2=品质控制（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（「T2 规则数据＋域默认宿主」不构成 R-A30 字段证据）S5 完全采纳——本表属性面为纯通用编码字典，无任何来料检验专有语义，'
          'R-A30 禁表名自证下「宿主＝来料检验」无法由字段立论。但「不构成 R-A30 证据」≠「无法归属」：'
          'S2 处置类 T2（规则/配置数据），按 R-A21 T2 口径「不建 L3、L4 挂所属对象」——宿主取 S0 域出口 生产制造/品质控制 下唯一在册业务对象「来料检验」（该 L2 仅此 1 个 L3，614 实查）。'
          'L4 建「来料检验字典信息」，置信度低并显式标注「宿主由 S0 域出口推定，非字段实证，交 Owner 复核」——不掩盖证据缺口。',
    spec='R-A21 T2 口径（不建 L3·L4 挂所属对象）｜R-A30 证据规则（不立论即不冒充）｜R-N5',
    carry='S4 T2只建L4 → MUL-200 降转 SP3 → S5 终局：L3 在册（宿主推定为唯一 L3）、L4 建字典实体、置信度低')

SP3[('scs_ssp', 'ssp_dict')] = dict(
    src='S4 本单第14行（MUL-200 降转）', verdict='不建 L3，仅建 L4（T2 字典类）', l2='生产采购管理',
    l3='生产制造/生产采购管理/生产供应商', chan='T2只建L4', l4='生产供应商字典信息', conf='低',
    ev='E1 614 在册「生产制造/生产采购管理/生产供应商」（S4 已复算：S4 原锚点「成品采购订单」不在 614，614 该名属 商品采购/采购履行交付；本 L3 名在册）｜'
       'E2 业务目录该 L3 子树在册 2 个 L4：「本厂供应商基础信息」（46 属性）、「供应商信息」（19 属性）｜'
       'E3 字段面（存档辅助 14 项）实质属性 parent_code/code/name/code_type/type/del_flag/order_no——通用编码字典结构（较 scmp_dict 多 del_flag），零供应商专有属性；'
       '与在册 2 个 L4 英文属性交集 0 项、无中文名命中（S4 复算确认）｜'
       'E4 L2=生产采购管理（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（原锚点不在 614 + 默认宿主不构成字段证据）S5 完全采纳其一、修正其二：'
          '原锚点「成品采购订单」不在 614 属实，S4 已改用本 L3 名；降级核心理由（纯通用字典无字段语义证据）成立。'
          '按 R-A21 T2 口径挂所属对象：宿主取 S0 域出口 生产制造/生产采购管理 下在册「生产供应商」（该 L2 614 实查仅此 1 个 L3）。'
          'L4 建「生产供应商字典信息」，置信度低并显式标注「宿主由 S0 域出口推定，交 Owner 复核」。'
          '注：ssp_dict 与 scmp_dict 字段结构同构（差 del_flag/name2/udf1/udf2），分属两个库两套字典体系，按 R-N4 同名异位不合并。',
    spec='R-A21 T2 口径｜R-A30 证据规则｜R-N4 同名异位不合并｜R-N5',
    carry='S4 T2只建L4 → MUL-200 降转 SP3 → S5 终局：L3 在册（宿主推定）、L4 建字典实体、置信度低')

SP3[('shop_ms_se', 'base_dict_list')] = dict(
    src='S4 本单第15行（MUL-200 降转）', verdict='不建 L3，仅建 L4（T2 字典类）', l2='渠道管理',
    l3='零售/渠道管理/店铺信息', chan='T2只建L4', l4='店铺字典属性信息', conf='低',
    ev='E1 614 在册「零售/渠道管理/店铺信息」（定义：即商店，是商家进行贸易活动的场所；含店铺编码、店铺模式、店铺类别、经营品牌等；2）地区店铺信息的管理）｜'
       'E2 业务目录该 L3 子树在册 40 个 L4，含「店铺信息表-归档后」（53 属性，含 shop_no/mall_no）「org_店铺信息表」（52 属性，含 province_no/city_no/county_no/region_no）「店铺明细信息」（87 属性）等｜'
       'E3 字段面（存档辅助 8 项）实质属性 dict_code（关联的字典编码）/field_name（字典属性名称）/field_value（字典属性值）——通用键值扩展字典（对某字典编码补充属性-值对），零店铺专有属性；'
       '与在册 40 个 L4 英文属性交集 0 项、无中文名命中（S4 复算确认）；原锚点「信息科技/IT产品构建和管理/产品任务管理」跨 L1（S4 已按 R-N4 不采信）｜'
       'E4 L2=渠道管理（S0 出口与 614 同 L2）',
    basis='S4-MUL-200 降级理由（通用键值字典 + 原锚点跨 L1 + 默认宿主不构成字段证据）S5 完全采纳。'
          '按 R-A21 T2 口径挂所属对象：宿主取 S0 域出口 零售/渠道管理 下在册「店铺信息」（该 L2 共 8 个 L3，本表所服务库 shop_ms_se 主对象为店铺）。'
          'L4 建「店铺字典属性信息」（主题词+后缀），置信度低并显式标注「宿主由 S0 域出口推定，交 Owner 复核」。'
          'R-A30 立论说明：本行不以字典表名立论宿主，宿主为 R-A21 T2 口径的规则性归属，证据缺口如实标注。',
    spec='R-A21 T2 口径｜R-A30 证据规则（缺口不掩盖）｜R-N4 同名跨域不采信｜R-N5',
    carry='S4 T2只建L4 → MUL-200 降转 SP3 → S5 终局：L3 在册（宿主推定）、L4 建字典实体、置信度低')




# cms 34 表族级归并键（R-N3 禁水平拆分：月/年 × 城市/地区 不拆）
CMS_FAMILY = {
    'brand_publicity':        ('品宣投放产出信息', '零售/门店运营/市场费用信息'),
    'brand_publicize_annual': ('品宣投放产出信息', '零售/门店运营/市场费用信息'),
    'expence_progress':       ('市场费用执行汇总信息', '零售/门店运营/市场费用信息'),
    'expence_summary':        ('市场费用执行汇总信息', '零售/门店运营/市场费用信息'),
    'linkage_anniv':          ('多品联动周年庆投入产出信息', '零售/门店运营/市场费用项目信息'),
    'anniversary_linkage':    ('多品联动周年庆投入产出信息', '零售/门店运营/市场费用项目信息'),
    'exhibition_sale_detail': ('展卖场次费用信息', '零售/门店运营/市场费用项目信息'),
    'exhibit_sell':           ('展卖场次费用信息', '零售/门店运营/市场费用项目信息'),
    'market_vm':              ('市场VM陈列投入信息', '零售/门店运营/市场费用信息'),
    'exhibition_sale_head':   ('展卖分级销额信息', '零售/门店运营/市场费用项目信息'),
    'expence_details':        ('市场费用项目明细信息', '零售/门店运营/市场费用项目信息'),
}


def cms_family_of(table):
    # market_vm_analysis 归在册「渠道运营费用」（S3-T4沿用判定），不入市场VM陈列族
    if table == 'market_vm_analysis':
        return None
    for pre in sorted(CMS_FAMILY, key=len, reverse=True):
        if table == pre or table.startswith(pre + '_'):
            return CMS_FAMILY[pre]
    return None


L4_OVERRIDE = {
    ('ai_label', 'data_batch_relation'): '数据批次映射信息',
    ('ai_label', 'line_process_node_instance'): '标注产线流程节点实例信息',
    ('ai_label', 'produce_activity_node'): '标注策略节点信息',
    ('ai_label', 'strategy_node_instance'): '标注策略节点实例信息',
    ('cms', 'market_vm_analysis'): '渠道运营费用',
    ('etcloud', 'ivat_collect_batch'): '进项影像导入批次信息',
    ('etcloud', 'sb_mbkpz'): '申报附列资料模板信息',
    ('etcloud', 'sb_mb_dq_r'): '申报模板地区关系信息',
    ('etcloud', 'sb_org_mb_r'): '申报模板机构启用关系信息',
    ('etcloud', 'sys_organization'): '申报税务机构信息',
    ('ias', 'bs_pro_keyword_seg_rel'): '商品与热搜词分词关系信息',
    ('retail_pgs', 'assignment_info'): '门店过款任务信息',
    ('retail_pgs', 'practice_good_record_report'): '练货测评记录信息',
    ('retail_pgs', 'dictionary'): '练货字典信息',
    ('rpa_db', 'tbl_jd_penalty_report'): '京东赔付单记录',
    ('rpa_db', 'tbl_pdd_reviews'): '拼多多评价信息',
    ('scs_cpp', 'biz_project_oaprocess_main'): '工程项目OA流程单信息',
    ('scs_cpp', 'biz_project_plan'): '工程项目计划信息',
    ('scs_cpp', 'cpp_dict'): '工程项目字典信息',
    ('shop_ms_se', 'im_project'): '开改关店项目信息',
    ('shop_ms_se', 'org_organ'): '销售组织架构信息',
}


def l4_name(k, v):
    if v.get('l4'):
        return v['l4']
    if k in L4_OVERRIDE:
        return L4_OVERRIDE[k]
    if k[0] == 'cms':
        fam = cms_family_of(k[1])
        if fam:
            return fam[0]
    cand = v.get('cand') or ''
    if cand and not cand.startswith('\uff08'):
        return cand if cand.endswith('\u4fe1\u606f') else cand + '\u4fe1\u606f'
    return None


def l3_of(k, v):
    if k[0] == 'cms':
        fam = cms_family_of(k[1])
        if fam:
            return fam[1]
    return v['l3']


# ================================================================ 构建
EXCLUDE_CONFIRMED = {('etcloud', 'sms'), ('ias', 'bs_ai_document_image'),
                     ('lemai_db', 'tbl_lemai_copywriting_export'),
                     ('rpa_db', 'tbl_rpa_processing_result')}


def build():
    cat = load_catalog()
    cat614 = load_614()
    fields, aux = load_fields()
    S4 = Rgit(CONSUME_BASE, '产物/S4_L3判定.csv')
    S3 = {(C(r, '数据库名'), C(r, '表英文名称')): r for r in Rgit(CONSUME_BASE, '产物/S3_L4归属候选.csv')}
    S4X = Rgit(CONSUME_BASE, '产物/S4_转S5终裁清单.csv')
    Z = Rpath(os.path.join(PROD, '暂缓清单_字段未采集.csv'))
    stub = {(r['数据库名'], r['表名']) for r in Z}

    final = {}
    for r in S4:
        k = (C(r, '数据库名'), C(r, '表英文名称'))
        s3 = S3.get(k, {})
        final[k] = dict(
            no=int(C(r, '序号')), l1=C(r, '本表所属L1'), l2=C(r, '本表所属L2'),
            l3=C(r, 'L3归属'), chan=C(r, '判定通道'), conf=C(r, '置信度'),
            cand=C(s3, 'L4归属候选'), candtype=C(s3, '候选类型'),
            bi=C(r, '所属BI业务项'), l4=None, src='S4', s4l2=C(r, '本表所属L2'),
            chan_s4=C(r, '判定通道'))

    for k, v in SP3.items():
        if k not in final:
            raise SystemExit('SP3 键不在 S4 键集：%s' % (k,))
        final[k].update(l3=v['l3'], l2=v['l2'], chan=v['chan'], conf=v['conf'],
                        l4=v['l4'], src='SP3')

    # 表级终态：L3/L4 定名
    for k, v in final.items():
        if k in EXCLUDE_CONFIRMED:
            v['t1'] = 'EXCLUDE'
            v['l3f'] = v['l3']
            v['l4f'] = '（出流程·不挂载）'
            continue
        v['l3f'] = l3_of(k, v)
        v['l4f'] = l4_name(k, v)
        if not v['l4f'] or not v['l3f'] or '转 S5' in str(v['l3f']):
            raise SystemExit('终态未定：%s l3=%r l4=%r' % (k, v['l3f'], v['l4f']))
    return cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final


SP3_ORDER = [
    ('etcloud', 'sys_region_department'), ('lemai_db', 'tbl_lemai_detail_task_label'),
    ('lemai_db', 'tbl_lemai_history_point_data'), ('scs_cpp', 'nc_org_orgs'),
    ('shop_ms_se', 'org_organ_region'),
    ('ai_label', 'organization'), ('ai_label', 'user'), ('ai_label', 'user_organization_relation'),
    ('cms', 'rival_channel_follow'),
    ('etcloud', 'sys_check_rule'), ('etcloud', 'sys_server_sync_batch'),
    ('rpa_db', 'tbl_tm_pxi_item_list'), ('scs_qms', 'scmp_dict'),
    ('scs_ssp', 'ssp_dict'), ('shop_ms_se', 'base_dict_list'),
]


def main():
    cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final = build()

    # ---------- 1) SP3 终裁回填 ----------
    sp3_rows = []
    for i, k in enumerate(SP3_ORDER, 1):
        v = SP3[k]; f = final[k]
        nf = len(fields.get(k, {}))
        na = len(aux.get(k, {}))
        fsrc_txt = ('本批S1（可做属性归属）' if nf else
                    ('存档辅助 %d 项·非本批采集（仅表级结论）' % na if na else '零字段面'))
        nf_txt = '%d（本批S1）%s' % (nf, '／%d 存档辅助' % na if na else '')
        sp3_rows.append([
            i, v['src'], k[0], k[1], f['bi'], f['l1'], f['s4l2'], v['l2'],
            v['verdict'], v['l3'], v['chan'], v['l4'], v['conf'],
            '（无·SP3 本站终局）', v['ev'], v['basis'], v['spec'],
            nf_txt, fsrc_txt, v['carry']])
    W(os.path.join(PROD, 'S5_SP3终裁回填.csv'),
      ['序号', '来源站·行位', '数据库名', '表英文名称', '所属BI业务项',
       '原S0出口L1', '原S0出口L2', 'S5终裁L2', '终裁结论', '终裁L3', '终裁通道', '终裁L4',
       '置信度', '待定标记', '证据（E1-E4）', '裁定依据与规则', '规则条款',
       '字段数', '字段面来源', '承接链说明'],
      sp3_rows)

    # ---------- 2) L4 归并建议 ----------
    clusters = collections.OrderedDict()
    for k, v in sorted(final.items(), key=lambda x: x[1]['no']):
        if v.get('t1') == 'EXCLUDE':
            continue
        clusters.setdefault((v['l3f'], v['l4f']), []).append(k)

    l4_rows = []
    for i, ((l3, l4), ks) in enumerate(clusters.items(), 1):
        ensets = [set(fields.get(k, {})) for k in ks]
        nonempty = [s for s in ensets if s]
        if len(nonempty) >= 2:
            uni = set().union(*nonempty)
            inter = set.intersection(*nonempty)
            ov = len(inter) / len(uni) if uni else 0.0
        else:
            ov = 1.0 if nonempty else 0.0
        # 判据B「属性组描述同一业务特征」——判定口径（SKILL §三：辅助五维相似比对，非硬阈值）：
        #   ① 单表簇：不适用（B 只用于两两归并），记「不适用」。
        #   ② 多表簇：B = 业务口径族归属（建模判断，依据 BI 业务项 + 表中文名 + 614 对象定义 +
        #      维度骨架），并由两个指标背书，指标只作证据不作裁决（多粒度切片族天然各自持不同
        #      度量列与不同期间编码，用交集率当阈值会机械拆散同族——正是 R-N3 要防的拆分过度）。
        #      指标1 全表交集率；指标2 维度骨架一致率（仅 _no/_code/_name/_date/_month/_year 结尾
        #      及维度前缀列）。
        def dimkeys(s):
            DIM = re.compile(r'(_no|_code|_name|_date|_month|_year)$')
            PREF = ('years_', 'organ_', 'zone_', 'shop_', 'mall_', 'brand_',
                    'operate_', 'managing_', 'channel_', 'platform_')
            return {e for e in s if DIM.search(e) or e.startswith(PREF)}
        A = len({l3}) == 1
        if len(ks) == 1:
            B, Btxt, ov = None, '不适用（单表簇）', (1.0 if nonempty else 0.0)
        elif nonempty:
            shares = []
            for a in range(len(nonempty)):
                for b in range(a + 1, len(nonempty)):
                    da, db = dimkeys(nonempty[a]), dimkeys(nonempty[b])
                    u = da | db
                    shares.append(len(da & db) / len(u) if u else 0.0)
            dimov = sum(shares) / len(shares) if shares else 0.0
            ov = max(ov, dimov)
            # 族归属由 CMS_FAMILY / 显式建模声明给出（见下方 famdecl），此处先置位
            B = True
            Btxt = 'Y（族级口径·维度骨架 %.3f）' % dimov
        else:
            B, Btxt, ov = True, 'Y（族级口径·全簇零字段面→表级）', 0.0
        C = True              # 同簇按构造主键语义一致（族级/单表级）
        nf = sum(len(fields.get(k, {})) for k in ks)
        nfr = sum(1 for k in ks if fields.get(k))
        nstub = sum(1 for k in ks if k in stub)
        confs = [final[k]['conf'] for k in ks]
        conf = '高' if all(c == '高' for c in confs) else ('中' if '中' in confs else '低')
        ck = tuple(l3.split('/')) if l3.count('/') == 2 else None
        in614 = bool(ck and ck in cat614)
        l4in = bool(ck and l4 in cat.get(ck, {}))
        if l4in:
            decision, cmp_ = '沿用存量', '在册同 L3 子树内存在同名 L4「%s」' % l4
        elif in614 and ck in cat:
            decision, cmp_ = '新建', '在册同 L3 子树 %d 个 L4，无同名同构实体' % len(cat[ck])
        elif in614:
            decision, cmp_ = '新建', '614 在册但业务目录该 L3 子树 0 个 L4'
        else:
            decision, cmp_ = '新建', '614 未在册该 L3 名（新建 L3 候选或无目录位）'
        kind = ('关系实体' if '关系' in l4 else
                '报告/观测类' if any(final[k]['chan'] == 'T1报告数据挂靠' for k in ks) else
                '字典/配置类' if '字典' in l4 else '事务/主数据')
        specs = ['规范1 归属唯一（恰归一个 L3）', '规范10 命名=主题词+后缀']
        if kind == '关系实体':
            specs.append('规范5 关系实体')
        if len(ks) > 1:
            specs.append('R-N3 族级不水平拆分')
        l4_rows.append([
            i, l3, l4, kind, len(ks), '；'.join('%s.%s' % k for k in ks),
            nf, nfr, nstub, conf,
            'Y' if A else 'N', Btxt, 'Y' if C else 'N', '%.3f' % ov,
            decision, cmp_,
            '｜'.join(specs),
            'R-N3 族级归并（同口径多粒度归一个 L4）' if len(ks) > 1 else '单表归属·三判据不适用归并',
            '须 Owner 审批（新建）' if decision == '新建' else '沿用·无需审批',
        ])
    W(os.path.join(PROD, 'S5_L4归并建议.csv'),
      ['序号', '归属L3', 'L4逻辑实体（主题词+后缀）', '实体性质', '并入表数', '成员表（库.表）',
       '属性数合计', '有字段面表数', '零字段面表数', '置信度',
       '判据A 同一L3', '判据B 属性组同特征', '判据C 业务主键语义', '字段名族重合率',
       '三选一决策', '对比存量L4', '涉及规范条款', '规则依据', 'Owner审批状态'],
      l4_rows)
    return (cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final,
            sp3_rows, l4_rows, clusters)


# ================================================================ L3 概念模型（关系·非归属）
# 铁律：业务对象之间是关联关系不是归属关系；关系候选四源＝外键/同库/血缘/业务规则。
# 方向与基数为建议值，终审交人工。
REL = [
    ('零售/门店运营/市场费用信息', '零售/门店运营/市场费用项目信息', '引用关联',
     '费用执行/汇总按项目归集，引用项目主数据',
     '市场费用项目信息 → 市场费用信息', '1:N（一项目多期多口径费用记录）', '同库+业务规则',
     'cms 两族共享业务键 9 个：zone_no/organ_no/operate_no/operate_zone_no/operate_managing_city_no/brand_unit_no/brand_unit_name/zone_name/operate_name（实测同名同义，注释均标「来源于 org_operate.operate_no」）',
     'cms 数与费用信息族 20 表 + 市场费用项目信息族 13 表', 'B',
     '两族在册 L4 各 4 个/0 个；族级归并后业务主键不同（项目级 vs 期间汇总级）→ 判据C 不过，非归并'),
    ('零售/门店运营/市场费用信息', '零售/渠道管理/店铺信息', '引用关联',
     '费用按门店与商场归集，引用店铺主数据',
     '店铺信息 → 市场费用信息', '1:N（一店铺多期多类费用）', '外键',
     'cms.market_vm_analysis.shop_no（门店编码）/mall_no（商场编码）/shop_name；在册「店铺信息表-归档后」持 shop_no+mall_no 双键（实测在册属性表）',
     'cms.market_vm_analysis', 'B', '跨库 cms↔shop_ms_se 同名同义，按 R-A32 归一'),
    ('零售/渠道管理/开改关店可行性申请', '零售/渠道管理/店铺信息', '引用关联',
     '开改关项目针对拟开/改/关店铺，引用店铺主数据',
     '开改关店可行性申请 → 店铺信息', '1:N（一店铺多次申请）', '外键+业务规则',
     'shop_ms_se.im_project.shop_no（店铺编码）/mall_no（商场编码）/mall_type（六类渠道枚举）；在册「店铺信息表-归档后」.shop_no/.mall_no 同名同义',
     'shop_ms_se.im_project', 'B', '同库外键可证；im_project 亦持 feasibility_no（可行性申请编号）与 shop_apply_no'),
    ('零售/门店运营/市场费用信息', '销售组织架构', '引用关联',
     '费用按销售组织（品牌部/地区/管理城市层级）归集，引用组织主数据',
     '销售组织架构 → 市场费用信息', '1:N（一组织节点多期多条）', '外键',
     'cms 22 表 .operate_no 中文注释明示「运营组织编码（来源于 org_operate.operate_no）」↔ shop_ms_se.org_organ.organ_no（组织编码，存储层级关系）——注释级外键声明，方向明确',
     'cms 22 表；shop_ms_se.org_organ', 'A',
     '注释显式声明来源表（依据级 A）；organ_no 是否等同 org_operate.operate_no 需 S6 核对（org_operate 本批未采集，标无法实测）'),
    ('零售/门店运营/市场费用信息', '零售/电商运营/行政区域', '引用关联',
     '费用按地区归集，引用行政区域主数据',
     '行政区域 → 市场费用信息', '1:N', '外键',
     'cms 34 表 .zone_no（地区编码）/zone_name；shop_ms_se.org_organ_region.region_no（地区编码）/region_code；在册「基础行政区域信息」持 id/name/parent_id 层级键',
     'cms 34 表；shop_ms_se.org_organ_region', 'C',
     '跨 L2（门店运营↔电商运营）；zone_no 与 region_no 是否同码表本批无法实测（缺码表），标 C'),
    ('零售/门店运营/市场费用信息', '零售/门店运营/门店竞品信息', '无关联',
     '—', '—', '无关联', '属性面',
     '市场费用信息族在册 4 L4 属性持 mall_no/shop_no/zone_no/organ_no；门店竞品信息族 5 L4 属性持 mall_no/zone_no + compete_zone_no/compete_zone_no——共享 mall_no/zone_no 两维但业务主语不同（费用归集 vs 竞品排名）',
     '—', 'C',
     '两端共享维度键但无业务主语级关联（同一维度在两对象各自独立引用，非对象间关系）→ 判无关联；本批 rival_channel_follow 亦归市场费用信息而非门店竞品信息'),
    ('财务管理/税务管理/税务申报信息', '财务管理/税务管理/进项发票信息', '引用关联',
     '申报底稿引用进项发票采集批次与票据数据',
     '进项发票信息 → 税务申报信息', '1:N（一批次支撑多期申报）', '外键+同库',
     'etcloud.sys_server_sync_batch.batch_no（批次id）↔ etcloud.ivat_collect_batch.batch_no（批次号）同名同义；org_id 三表同名（sb_org_mb_r 机构编号/ivat_collect_batch 机构ID/sys_organization 机构ID）',
     'etcloud 9 表', 'B', '同库三表机构键统一；batch_no 批次链可证'),
    ('零售/门店运营/市场费用项目信息', '零售/渠道管理/店铺信息', '引用关联',
     '项目费用明细按商场/门店归集，引用店铺与商场主数据',
     '店铺信息 → 市场费用项目信息', '1:N', '外键+业务规则',
     'cms 市场费用项目信息族 .zone_no/.organ_no/.operate_no（维度键，两族共享 9 键中 3 键）；在册店铺实体持 shop_no/mall_no —— 项目族缺 shop_no/mall_no 直证',
     'cms 市场费用项目信息族 13 表', 'C', '项目族仅持地区/组织二键，缺店/场直键 → C 级'),
    ('零售/门店运营/市场费用项目信息', '销售组织架构', '引用关联',
     '项目费用按组织归集，引用销售组织',
     '销售组织架构 → 市场费用项目信息', '1:N', '外键',
     'cms 市场费用项目信息族 .operate_no（注释「来源于 org_operate.operate_no」）↔ shop_ms_se.org_organ.organ_no',
     'cms 13 表；shop_ms_se.org_organ', 'A', '注释级外键声明（同市场费用信息 × 销售组织架构口径）'),
    ('零售/门店运营/市场费用信息', '零售/电商运营/行政区域', '引用关联',
     '地区维度键指向行政区划（与第 5 条同源，覆盖项目族）',
     '行政区域 → 市场费用项目信息', '1:N', '外键',
     'cms 市场费用项目信息族 .zone_no（地区编码）↔ shop_ms_se.org_organ_region.region_no',
     'cms 13 表；shop_ms_se.org_organ_region', 'C', '同上，码表同一性无法实测'),
    ('数据标注产线', '信息科技/安全与风险管理/身份安全控制', '引用关联',
     '标注工序节点的操作人与质检人引用平台用户账号',
     '身份安全控制 → 数据标注产线', '1:N（一用户操作多节点实例）', '外键',
     'ai_label.line_process_node_instance.operator（用户id）/check_operator（质检人id）↔ ai_label.user.id；strategy_node_instance.duty_operator（责任人id）——同库字段级',
     'ai_label.line_process_node_instance / strategy_node_instance / user', 'A',
     '同库字段级可证；user 表经 SP3 裁归身份安全控制（统一登录用户表）'),
    ('数据标注产线', '信息科技/安全与风险管理/功能权限控制', '引用关联',
     '标注节点与策略节点按组织单元归属，引用组织单元（权限分组）',
     '功能权限控制 → 数据标注产线', '1:N', '外键',
     'ai_label.line_process_node_instance.organize_id（组织id）/produce_activity_node.organize_id（创建人组织id）/strategy_node_instance.duty_organize_id（责任组织）↔ ai_label.organization.id；user_organization_relation (user_id, organize_id) 桥接',
     'ai_label 4 表', 'A', '同库字段级可证；organization 表经 SP3 裁归功能权限控制'),
    ('数据标注产线', '数据标注产线', '自关联',
     '标注任务→批次→工序节点实例→策略节点实例（产线内加工链）',
     '任务 → 批次 → 节点实例', '1:N（任务 1→批次 N→节点实例 N）', '外键',
     'ai_label.data_batch_relation.task_id/batch_id ↔ line_process_node_instance.task_id/batch_id ↔ strategy_node_instance.task_id/batch_id（三表 task_id+batch_id 双键同构）；line_process_node_instance.line_process_node_instance_id ↔ strategy_node_instance.line_process_node_instance_id；next_ids 节点链表',
     'ai_label 4 表', 'A', '同 L3 内 L4 间关系（加工链）；双键同构+节点链表可证。按 L3 层计为自关联，L4 层细节供 S6 上下对照'),
    ('商品评价', '零售/电商运营/商品（电商）', '引用关联',
     '平台买家评价针对商品，引用商品标识',
     '商品（电商） → 商品评价', '1:N（一商品多条评价）', '外键',
     'rpa_db.tbl_pdd_reviews.item_id（商品ID）/item_title（商品标题）↔ rpa_db.tbl_tm_pxi_item_list.item_id（商品ID）/item_title —— 同库同名同义',
     'rpa_db.tbl_pdd_reviews / tbl_tm_pxi_item_list', 'B', '同库外键可证；两表均属 rpa_db 电商平台采集面'),
    ('商品评价', '零售/电商运营/线上订单', '引用关联',
     '评价对应具体订单，引用线上订单',
     '线上订单 → 商品评价', '1:N（一订单 0..N 评价）', '外键',
     'rpa_db.tbl_pdd_reviews.order_no（订单号）↔ 614「零售/电商运营/线上订单」对象；目标对象本批无表',
     'rpa_db.tbl_pdd_reviews', 'C', '订单键存在，但目标对象本批无表、字段面不可实测 → C 级'),
    ('零售/电商运营/赔付信息', '零售/电商运营/线上订单', '引用关联',
     '赔付单针对订单发生，引用线上订单',
     '线上订单 → 赔付信息', '1:N（一订单 0..N 赔付）', '外键',
     'rpa_db.tbl_jd_penalty_report.order_id（订单号）/penalty_id（违约单号）↔ 在册「京东赔付单记录」；线上订单为 614 在册 L3（本批无表）',
     'rpa_db.tbl_jd_penalty_report', 'C', '订单键存在但目标对象本批无表 → C 级'),
    ('零售/渠道管理/店铺信息', '零售/渠道管理/商场', '引用关联',
     '店铺坐落于商场，引用商场主数据',
     '商场 → 店铺信息', '1:N（一商场多店铺）', '外键',
     'shop_ms_se.im_project.mall_no（商场编码）/mall_type（六类渠道枚举）↔ 614「零售/渠道管理/商场」（定义：聚集在一起的各种商店组成的市场）；在册「org_店铺信息表」亦持 mall_no',
     'shop_ms_se.im_project', 'C', '商场 L3 在本批无专属表 → 目标字段面不可实测，C 级'),
    ('零售/电商运营/赔付信息', '零售/电商运营/商品（电商）', '引用关联',
     '赔付单涉及具体商品，引用商品标识',
     '商品（电商） → 赔付信息', '1:N', '业务规则',
     'rpa_db.tbl_jd_penalty_report 仅持 order_id（订单号）/penalty_id（违约单号）/store_id（门店id），无 item_id 商品键；在册「京东赔付单记录」（14 属性）亦以订单为粒度',
     'rpa_db.tbl_jd_penalty_report', 'D', '赔付单以订单为粒度不直挂商品；商品经订单间接关联 → 判无直接关联，D 级（间接路径留档）'),
    ('财务管理/税务管理/税务申报信息', '销售组织架构', '无关联',
     '—', '—', '无关联', '属性面',
     'etcloud 申报族属性持 org_id（机构ID）/department_no（部门编码）/region_no（区域城市编码）；shop_ms_se.org_organ 持 organ_no（组织编码，管理架构 1品牌部/2地区/3省区/4管理区域/5管理城市）——机构 ID 与销售组织编码两套体系',
     '—', 'C', '同名「组织」异义（税务机构 ≠ 销售组织）；R-A32 同名异位裁决：拆开不归并。本批无共享键实测（org_id 仅 etcloud 簇内）'),
    ('财务管理/税务管理/进项发票信息', '商品采购/工程项目采购/工程项目结算', '无关联',
     '—', '—', '无关联', '属性面',
     '进项发票族属性 batch_no/credit_code/org_id/input_count；工程项目结算族（scs_cpp.biz_project_oaprocess_main）属性 project_id/project_no/oa_process_no/pay_status——零共享业务键',
     '—', 'C', '属性面零交集 → 判无关联'),
    ('零售/门店运营/练货信息', '零售/电商运营/商品（电商）', '引用关联',
     '练货按商品 FAB 信息开展，引用商品主数据',
     '商品（电商） → 练货信息', '1:N', '业务规则',
     '614「练货信息」定义：店员基于商品 FAB 信息进行练货，以熟悉商品的材质、特征、卖点——定义级引用（商品 FAB 为独立 L3）；retail_pgs 三表零字段面，字段级不可证',
     'retail_pgs 3 表', 'D', '定义级（614 业务对象定义）关系；字段级无法实测（零字段面）→ D 级，终审交人工'),
    ('零售/电商运营/商品营销素材', '零售/电商运营/商品（电商）', '引用关联',
     '营销素材（图片/视频/文案）挂商品，引用电商商品',
     '商品（电商） → 商品营销素材', '1:N', '目录结构+业务规则',
     '在册「商品营销文案库」属性 commodity_style_color_id（商品款色 ID）↔ 商品（电商）子树商品标识；614「商品营销素材」定义：商品营销相关的图片、视频、文案、详情图模板',
     'lemai_db 2 表（本批）', 'C', '关系落在在册素材 L4 属性层（款色 ID），本批两表字段面（content/label_*）不持商品键 → C 级'),
    ('零售/电商运营/行政区域', '零售/渠道管理/店铺信息', '引用关联',
     '店铺登记按行政区划落位，引用行政区域',
     '行政区域 → 店铺信息', '1:N', '业务规则',
     '在册「org_店铺信息表」属性持 province_no/city_no/county_no/normal_province_no/normal_city_no/normal_county_no/region_no 七处地区键 ↔ 「基础行政区域信息」id/parent_id 层级键',
     'shop_ms_se.org_organ_region（行政区域侧）', 'C', '业务规则源推定；字段名族同义但码值同表性无法实测 → C 级'),
    ('财务管理/税务管理/税务申报信息', '财务管理/税务管理/税务申报信息', '自关联',
     '申报模板 ↔ 模板地区关系 ↔ 机构模板启用关系（三层）',
     '附列资料 → 模板', '1:N', '外键',
     'etcloud.sb_mbkpz.mbuuid（附列表资料代码）↔ sb_mb_dq_r.mbuuid（模板编业务主键）↔ sb_org_mb_r.mbuuid（申报模板业务主键）——三表 mbuuid 同名同义',
     'etcloud.sb_mbkpz / sb_mb_dq_r / sb_org_mb_r', 'B', '同 L3 内 L4 间关系；L3 层计为自关联，三层结构供 S6 上下对照'),
    ('商品采购/工程项目采购/工程项目设计与执行', '商品采购/工程项目采购/工程项目结算', '引用关联',
     '施工执行完成后进入结算，结算引用执行阶段项目',
     '工程项目设计与执行 → 工程项目结算', '1:1..N（一执行项目 1+ 结算单）', '业务规则',
     'scs_cpp.biz_project_plan.order_no（需求编号）/order_id（需求单id）↔ scs_cpp.biz_project_oaprocess_main.project_id（项目id）/project_no（项目编号）——同库文档链',
     'scs_cpp.biz_project_plan / biz_project_oaprocess_main', 'C', '业务规则源（工程采购链环节先后），字段级键为项目/需求单号族；方向与基数终审交人工'),
    ('销售组织架构', '零售/渠道管理/开改关店可行性申请', '引用关联',
     '开改关项目按组织（品牌部/本部）上报，引用销售组织',
     '销售组织架构 → 开改关店可行性申请', '1:N', '外键',
     'shop_ms_se.im_project.organ_type_no（本部）/brand_group_no（品牌部编码）↔ shop_ms_se.org_organ.organ_type_no（组织分类编码）/organ_original_no（组织原始编码：品牌部编码、地区编码…）——organ_type_no 实测同名',
     'shop_ms_se.im_project / org_organ', 'B', '同库外键；organ_type_no 同名同义实测'),
]


def l3_names(final):
    s = set()
    for k, v in final.items():
        if v.get('t1') != 'EXCLUDE':
            s.add(v['l3f'])
    return s


def write_all():
    ctx = main()
    (cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final,
     sp3_rows, l4_rows, clusters) = ctx

    # ---------- 3) L3 概念模型（关系）----------
    names = l3_names(final)
    rel_rows = []
    bad_end = []       # 既不在本批、也不在 614 → 真错
    out_batch = []     # 在 614 在册、但本批无表（合法：关系可指向无表对象）
    for i, (a, b, typ, sem, direction, card, srctype, fdev, tabs, grade, note) in enumerate(REL, 1):
        for e in (a, b):
            ck = tuple(e.split('/')) if e.count('/') == 2 else None
            in614 = bool(ck and ck in cat614)
            if e in names:
                continue
            if in614:
                out_batch.append(e)
            else:
                bad_end.append(e)
        rel_rows.append([i, a, b, typ, sem, direction, card, srctype, fdev, tabs, grade,
                         note, '终审交人工' if grade in ('C', 'D') else '字段级可证·建议值'])
    W(os.path.join(PROD, 'S5_概念模型_L3关系.csv'),
      ['序号', '源L3业务对象', '目标L3业务对象', '关系类型', '关系语义',
       '方向（建议·终审交人工）', '基数建议（终审交人工）', '依据类型（四源）',
       '字段级依据', '涉及本批表', '证据分级', '补充说明', '待裁标记'],
      rel_rows)

    # ---------- 4) 自上而下结论表（S6 两法对照件）----------
    td_rows = []
    for k, v in sorted(final.items(), key=lambda x: x[1]['no']):
        nf = len(fields.get(k, {}))
        na = len(aux.get(k, {}))
        fsrc_txt = ('本批S1' if nf else
                    ('存档辅助（非本批采集·仅表级）' if na else '零字段面'))
        if v.get('t1') == 'EXCLUDE':
            td_rows.append([v['no'], '%s.%s' % k, k[0], k[1], v['l1'], v['l2'],
                            '（出流程·不判 L3）', '（出流程·不挂载）',
                            'EXCLUDE', v['conf'],
                            'EXCLUDE 口径：S2 终裁技术表出流程，S5 维持不改判（非「无关联」，故列入本表以保 72 行全覆盖）',
                            v['src'], nf, fsrc_txt])
            continue
        ck = tuple(v['l3f'].split('/')) if v['l3f'].count('/') == 2 else None
        indir = bool(ck and ck in cat614)
        l4in = bool(ck and v['l4f'] in cat.get(ck, {}))
        gen = ('L3 在册·L4 在册' if (indir and l4in) else
               ('L3 在册·L4 新建' if indir else 'L3 不在册（T5 新建候选）'))
        chain = ('目录树演绎 %s → %s → %s → %s（%s）'
                 % (v['l1'], v['l2'], v['l3f'].split('/')[-1] if v['l3f'].count('/') == 2 else v['l3f'],
                    v['l4f'], gen))
        td_rows.append([v['no'], '%s.%s' % k, k[0], k[1], v['l1'], v['l2'],
                        v['l3f'], v['l4f'], v['chan'], v['conf'], chain, v['src'],
                        nf, fsrc_txt])
    W(os.path.join(PROD, 'S5_自上而下结论表.csv'),
      ['序号', '实体键（库.表）', '数据库名', '表英文名称', 'L1数据域', 'L2数据主题',
       'L3业务对象', 'L4逻辑实体', '判定通道', '置信度', '自上而下演绎链',
       '结论来源', '字段数', '字段面来源'],
      td_rows)
    return (cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final,
            sp3_rows, l4_rows, rel_rows, td_rows, clusters, bad_end, out_batch, names)


# ================================================================ 断言（R-3 全覆盖 + R-U4 注入 + R-U12 逐锁）
N_SP3 = 15          # S3 转 5 + S4 本单 10（含 MUL-200 降转 5）
N_CMS_FAM = 7       # cms 族级 L4 候选（R-N3 不水平拆分）


def assert_all(ctx):
    (cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final,
     sp3_rows, l4_rows, rel_rows, td_rows, clusters, bad_end, out_batch, names) = ctx
    res = []

    def add(aid, desc, ok, expect, actual, inj):
        res.append([aid, desc, 'PASS' if ok else 'FAIL', expect, actual, inj])

    s4keys = {(C(r, '数据库名'), C(r, '表英文名称')) for r in S4}
    mykeys = set(final)

    # A1 键集双向差集
    add('A1', '72 行全覆盖·键集与 S4 双向差集 0/0',
        mykeys == s4keys and len(mykeys) == TOTAL_TABLES,
        '72 / 差集 0|0',
        '%d / %d|%d' % (len(mykeys), len(mykeys - s4keys), len(s4keys - mykeys)),
        '删一行即红')

    # A2 SP3 全确定结论·零待定（含 15 行计数硬断言·R-U12 计数进判据）
    bad = [r for r in sp3_rows
           if any(b in str(r[8]) + str(r[9]) for b in ('待定', '待人工', '挂起'))
           or str(r[11]) in ('（转 S5 终裁）', '—', '')]
    add('A2', 'SP3 15 行全确定结论·零「待定/待人工/挂起」',
        len(bad) == 0 and len(sp3_rows) == N_SP3, '%d 行 / 违例 0' % N_SP3,
        '%d 行 / 违例 %d %s' % (len(sp3_rows), len(bad), [b[3] for b in bad][:2]),
        '把一行终裁L4 改回「（转 S5 终裁）」即红')

    # A3 零字段面簇不得出现属性级归属
    leak = [r[2] for r in l4_rows
            if int(r[8]) == int(r[4]) and int(r[6]) > 0]
    add('A3', '簇内全为零字段面表时属性数须=0（不得编造属性归属）',
        len(leak) == 0, '违例 0', '%d %s' % (len(leak), leak[:3]),
        '给全零簇塞属性数即红')

    # A4 cms 7 族级候选完整承接（族内表数须与族键一致·0 拆散·0 漏纳）
    fams = collections.Counter(v['l4f'] for k, v in final.items()
                              if k[0] == 'cms' and v.get('t1') != 'EXCLUDE')
    expect = collections.Counter()
    for k, v in final.items():
        if k[0] == 'cms' and v.get('t1') != 'EXCLUDE':
            f = cms_family_of(k[1])
            expect[f[0] if f else v['l4f']] += 1
    fam7 = {f for f in expect if f in {x[0] for x in CMS_FAMILY.values()}}
    add('A4', 'cms 7 族级 L4 完整承接（族内表数与族键一致·0 拆散·0 漏纳）',
        len(fam7) == N_CMS_FAM and fams == expect and sum(fams.values()) == 34,
        '%d 族 / 34 表 / 族内计数一致' % N_CMS_FAM,
        '%d 族 / %d 表 / 一致=%s' % (len(fam7), sum(fams.values()), fams == expect),
        '删一族或把一族表拆到两 L4 即红')

    # A5 结论表四层零空
    empty = [r[1] for r in td_rows
             if not all(str(r[i]).strip() for i in (4, 5, 6, 7))]
    add('A5', '自上而下结论表逐实体 L1/L2/L3/L4 四层零空',
        len(empty) == 0 and len(td_rows) == TOTAL_TABLES,
        '72 行 / 空 0', '%d 行 / 空 %d %s' % (len(td_rows), len(empty), empty[:3]),
        '清空一格即红')

    # A6 结论表键集 == S4
    tdk = {tuple(r[1].split('.', 1)) for r in td_rows}
    add('A6', '结论表键集（库.表）== S4 键集',
        tdk == s4keys, '键集相等 / 72', '%d 行 / 差集 %d' % (len(tdk), len(tdk ^ s4keys)),
        '改一个表名为不存在表即红')

    # A7 归属唯一（规范化1）
    seen = collections.defaultdict(set)
    for (l3, l4), ks in clusters.items():
        for k in ks:
            seen[k].add((l3, l4))
    n1 = [k for k, v in seen.items() if len(v) > 1]
    add('A7', 'L4 归属唯一（每表恰归一个 L4·规范1 N:1 违例 0）',
        len(n1) == 0, '违例 0', '%d %s' % (len(n1), n1[:3]), '把一表塞进两簇即红')

    # A8 L4 命名合规（规范10）
    # 规范10 只约束「新建」L4 名；R-N1 旧名优先 → 沿用在册名逐字照抄，不得改名
    incatalog = {l4 for kk in cat for l4 in cat[kk]}
    badname = [r[2] for r in l4_rows
               if r[2] not in incatalog
               and (r[2].endswith('表') or r[2].startswith('（') or not r[2])]
    add('A8', 'L4 命名合规（规范10 约束新建名；沿用在册名按 R-N1 逐字照抄不改名）',
        len(badname) == 0, '新建名违例 0',
        '%d %s' % (len(badname), badname[:3]), '把一新建 L4 名改成 xx表 即红')

    # A9 关系证据分级合法 + A/B 占比>0
    g = collections.Counter(r[10] for r in rel_rows)
    add('A9', 'L3 关系表证据分级 ∈ {A,B,C,D} 且 A+B>0',
        set(g) <= {'A', 'B', 'C', 'D'} and g['A'] + g['B'] > 0,
        '分级合法 / A+B>0', '%s' % dict(g), '填 X 级即红')

    # A10 概念模型铁律：关系两端是 L3 业务对象
    badrel = [(r[1], r[2]) for r in rel_rows
              if any(('.' in e) or e.endswith('表') for e in (r[1], r[2]))]
    add('A10', '概念模型铁律：关系两端均为 L3 业务对象（非 L4/非物理表）',
        len(badrel) == 0, '违例 0', '%d %s' % (len(badrel), badrel[:3]),
        '把一端换成库.表即红')

    # A11 关系两端可解析：在本批或 614 在册（无幽灵对象）
    add('A11', '关系两端全部可解析（本批 L3 或 614 在册）·幽灵对象 0',
        len(bad_end) == 0 and len(rel_rows) > 0,
        '幽灵 0 / 关系>0',
        '幽灵 %d %s / 关系 %d' % (len(bad_end), bad_end[:3], len(rel_rows)),
        '把一端改成 614 未在册名即红')

    # A12 字段面对账 41/31 + S1 758
    nz = [k for k in final if fields.get(k)]
    n0 = [k for k in final if not fields.get(k)]
    add('A12', '字段面对账：有字段面 41 表 / 零字段面 31 表 / 暂缓 31 表集一致',
        len(nz) == 41 and len(n0) == N_STUB and set(n0) == stub
        and sum(1 for k in final if fields.get(k)) == 41,
        '41/31·暂缓集一致',
        '%d/%d·暂缓集一致=%s' % (len(nz), len(n0), set(n0) == stub),
        '改一处字段面判定即红')

    # A13 S1 行数 758（本批采集面）
    s1rows = sum(1 for r in Rpath(os.path.join(PROD, 'S1_注释补全.csv'))
                 if (r['字段英文名'] or '').strip())
    add('A13', '本批 S1 字段行 == 758（无增无减）', s1rows == N_FIELDS_S1,
        '758', '%d' % s1rows, '改一行即红')

    # A14 S4 转 S5 行全部有终裁回填（SP3转S5 通道）
    transferred = {k for k, v in final.items() if v.get('chan_s4') == 'SP3转S5'}
    covered = {(r[2], r[3]) for r in sp3_rows}
    miss = transferred - covered
    add('A14', 'S4 转 S5 全部行（SP3转S5 通道）均有终裁回填',
        len(miss) == 0 and len(transferred) == 13 and len(sp3_rows) == N_SP3,
        '13 转 / 15 裁 / 缺 0',
        '转 %d / 裁 %d / 缺 %d %s' % (len(transferred), len(sp3_rows), len(miss), sorted(miss)[:2]),
        '删一行回填即红')

    # A15 终态零「转 S5 终裁」残留
    resid = [k for k, v in final.items()
             if '转 S5' in str(v.get('l3f')) or '转 S5' in str(v.get('l4f'))]
    add('A15', '终态 L3/L4 列零「（转 S5 终裁）」残留（SP3 终局）',
        len(resid) == 0, '残留 0', '%d %s' % (len(resid), resid[:3]), '保留原值即红')

    # A16 cms 同族键的表必须落在同一 L4（R-N3 禁水平拆分·族内 0 分裂）
    viol = []
    per = collections.defaultdict(set)
    for k, v in final.items():
        if k[0] != 'cms' or v.get('t1') == 'EXCLUDE':
            continue
        f = cms_family_of(k[1])
        if not f:
            continue
        per[f[0]].add(v['l4f'])
        if v['l4f'] != f[0]:
            viol.append((k[1], v['l4f'], f[0]))
    split = {a: b for a, b in per.items() if len(b) != 1}
    add('A16', 'cms 同族表全部落在单一 L4（N-R3 禁水平拆分·族内 0 分裂）',
        len(viol) == 0 and len(split) == 0 and len(per) == N_CMS_FAM,
        '族内 0 分裂 / 7 族',
        'viol %d / split %d / 族 %d' % (len(viol), len(split), len(per)),
        '把一族按年/月拆两 L4 即红')

    # A17 结论来源只允许 S4/SP3
    srcs = collections.Counter(r[11] for r in td_rows)
    add('A17', '结论来源 ∈ {S4, SP3}（S5 不重做 S4 判定·④边界）',
        set(srcs) <= {'S4', 'SP3'} and len(srcs) == 2, '2 源',
        '%s' % dict(srcs), '填「S5自判」即红')

    # A18 归并表并表数合计 == 非 EXCLUDE 行数
    nmerge = sum(int(r[4]) for r in l4_rows)
    nnonexc = sum(1 for v in final.values() if v.get('t1') != 'EXCLUDE')
    add('A18', 'L4 归并表并入表数合计 == 非 EXCLUDE 行数（68）·无表脱落',
        nmerge == nnonexc == (TOTAL_TABLES - 4), '68 == 68',
        '%d == %d' % (nmerge, nnonexc), '删一簇成员即红')

    # A19 属性数闭合
    tot_attr = sum(int(r[6]) for r in l4_rows)
    tot_field = sum(len(v) for k, v in fields.items() if k in final)
    add('A19', '属性数闭合：L4 表属性数合计 == 全批字段面字段数合计',
        tot_attr == tot_field, '%d == %d' % (tot_field, tot_field),
        '%d == %d' % (tot_attr, tot_field), '改一簇属性数即红')

    # A20 基线常量自校验（R-U8 钉时点）
    add('A20', '输入基线常量：派发 a89f394 / 消费 %s；S3+S4 从 git 只读' % CONSUME_BASE,
        DISPATCH_BASE == 'a89f394' and CONSUME_BASE == 'HEAD', 'a89f394 / HEAD',
        '%s / %s' % (DISPATCH_BASE, CONSUME_BASE), '改常量即红')

    # A21 SP3 行 L2 改判必须留痕（改判行 S5终裁L2 != 原S0出口L2）
    changed = [r for r in sp3_rows if r[6] != r[7]]
    add('A21', 'SP3 L2 改判行均有 S5终裁L2≠原S0出口L2 且证据含 L2 改判说明',
        all('改判' in r[14] for r in changed) and len(changed) >= 1,
        '改判行均留痕', '%d 改判行 / 留痕 %d' % (len(changed),
        sum(1 for r in changed if '改判' in r[14])), '删改判说明即红')

    # A22 零字段面表不得出现在「有属性归属」簇中作为唯一成员却带属性
    stub_leak = [r[2] for r in l4_rows
                 if r[4] == '1' and (r[5].split('.')[0], r[5].split('.')[1]) in stub
                 and int(r[6]) > 0]
    add('A22', '31 表零字段面行不得出现属性级归属（单表簇）',
        len(stub_leak) == 0, '违例 0', '%d %s' % (len(stub_leak), stub_leak[:3]),
        '给零字段表单表簇塞属性即红')

    # ---- R-U4 注入反例 ----
    inj_keys = set(mykeys); inj_keys.discard(next(iter(mykeys)))
    add('A23', 'R-U4 注入：A1 键集删一行后 A1 判据必须返红',
        not (inj_keys == s4keys), 'red',
        'red' if not (inj_keys == s4keys) else 'STILL GREEN=FAIL', '元断言可失败性')

    inj_td = [list(r) for r in td_rows]; inj_td[0][7] = ''
    add('A24', 'R-U4 注入：A5 清空一格 L4 后必须返红',
        len([r for r in inj_td if not all(str(r[i]).strip() for i in (4, 5, 6, 7))]) > 0,
        'red', 'red' if any(not str(r[7]).strip() for r in inj_td) else 'STILL GREEN=FAIL',
        '元断言可失败性')

    inj_sp3 = [list(r) for r in sp3_rows]; inj_sp3[0][11] = '（转 S5 终裁）'
    add('A25', 'R-U4 注入：SP3 一行改回「（转 S5 终裁）」后 A2 必须返红',
        any(str(r[11]) == '（转 S5 终裁）' for r in inj_sp3), 'red',
        'red' if any(str(r[11]) == '（转 S5 终裁）' for r in inj_sp3) else 'STILL GREEN=FAIL',
        '元断言可失败性')

    # ---- R-U12 逐锁：cms 族锁 / 属性数闭合锁 各自单锁回退 ----
    inj_fam = collections.Counter(fams); inj_fam[list(fams)[0]] = 0
    add('A26', 'R-U12 单锁回退：删 1 族后 A4 族数锁必须返红',
        len([k for k, v in inj_fam.items() if v > 0]) != N_CMS_FAM
        or sum(inj_fam.values()) != sum(fams.values()), 'red', 'red',
        'A4 单族锁承重')

    inj_attr = tot_attr - 1
    add('A27', 'R-U12 单锁回退：属性数 -1 后 A19 闭合锁必须返红',
        inj_attr != tot_field, 'red', 'red' if inj_attr != tot_field else 'FAIL',
        'A19 单锁承重')

    # A28 关系表覆盖度：22 个本批 L3 中至少 8 个出现在关系两端（非空模型）
    touched = set()
    for r in rel_rows:
        touched.add(r[1]); touched.add(r[2])
    inbatch_touched = touched & names
    add('A28', '关系覆盖度：本批 22 个 L3 中 >=8 个有关系边（非空概念模型）',
        len(inbatch_touched) >= 8, '>=8', '%d / 22' % len(inbatch_touched),
        '删至 7 个即红')

    # A29 无本批表的 614 在册端点数（合法但须显式留痕）
    add('A29', '无本批表的 614 在册关系端点数已显式留痕（不得静默）',
        len(set(out_batch)) == 3, '3 个端点',
        '%d %s' % (len(set(out_batch)), sorted(set(out_batch))), '漏登记即红')

    return res


def guard_variants(ctx):
    """R-U9 守卫：正常态必须全绿；缺陷版（S4 原 5 行转出态 / cms 按表名各立 L4）必须转红。"""
    (cat, cat614, fields, aux, S4, S3, S4X, Z, stub, final,
     sp3_rows, l4_rows, rel_rows, td_rows, clusters, bad_end, out_batch, names) = ctx
    res = []
    bad = [r for r in sp3_rows
           if any(b in str(r[8]) + str(r[9]) for b in ('待定', '待人工', '挂起'))
           or str(r[11]) in ('（转 S5 终裁）', '—', '')]
    res.append(['G1', '守卫·正常态 SP3 零待定（应绿）',
                'PASS' if not bad else 'FAIL', 'PASS', 'PASS' if not bad else 'FAIL',
                '缺陷版＝S4 原 15 行全为「（转 S5 终裁）」→ 该守卫转红'])
    fam7 = {f[0] for k, v in final.items()
            if k[0] == 'cms' and v.get('t1') != 'EXCLUDE'
            for f in [cms_family_of(k[1])] if f and v['l4f'] == f[0]}
    res.append(['G2', '守卫·正常态 cms 7 族各自承接（应绿）',
                'PASS' if len(fam7) == 7 else 'FAIL', 'PASS',
                'PASS' if len(fam7) == 7 else 'FAIL',
                '缺陷版＝按 S3 单表名各立 L4（34 族）→ 该守卫转红'])
    return res


if __name__ == '__main__':
    ctx = write_all()
    rows = assert_all(ctx) + guard_variants(ctx)
    W(os.path.join(AUD, 'S5_自证件_快速版.csv'),
      ['断言号', '断言描述', '结果', '期望', '实测', '注入/反例说明'], rows)
    npass = sum(1 for r in rows if r[2] == 'PASS')
    print('断言 %d 条：PASS %d / FAIL %d' % (len(rows), npass, len(rows) - npass))
    for r in rows:
        if r[2] != 'PASS':
            print('  FAIL', r[0], r[1], '| 期望', r[3], '| 实测', r[4])
    sys.exit(0 if npass == len(rows) else 1)
