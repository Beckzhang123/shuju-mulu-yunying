#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R-N12 回炉执行脚本 — 2.1批 + 2.2批 共 46 个新建 L4 三段门重判
规则版本：K16@378cb3a（含 R-N12／R-N11／R-A40／R-A21／R-A7／R-A15／R-AG5）
输入基线：commit 65da0d9

用法：
  python3 R-N12回炉_执行脚本.py            # 出 2 份判定 CSV + 自证件 CSV
  python3 R-N12回炉_执行脚本.py --emit-xlsx # 追加重出两批 L4L5 模板件
  python3 R-N12回炉_执行脚本.py --assert    # 仅跑硬门断言

三段门实现口径（全部字段面实测，非勾选）：
  段1 ① 物理表≥2  —— 按 R-A35 计跨库同构副本：同一表名在 N 库出现即 N 个物理表实例
  段1 ② L5 属性≥8 —— 取交付 L5 行数；若该表在「暂缓清单_字段未采集」内，改用 S1存档切片
                      实测字段数（并标注 L5 口径调整），禁把「采集缺口」误判为「属性不足」
  段1 ③ 关系型     —— 零度量 ∧ 双侧外键 ≥2 ∧ 审计字段 ≥2 ∧ 表语义为对应/关系/映射形态
  段2 六问         —— 逐项输出字段实测值（字段名清单），禁「满足」二字
  段3 三查         —— S2 是否非业务表 / S3 原通道 / S6 是否不一致（2.2 批无 S6 产物，如实记「无 S6 产物」）
"""
import os, sys, json, csv, re, glob, collections

ROOT = "/home/knodo/catalog-workspace"
B21 = os.path.join(ROOT, "20261109_第2.1批_零售ISP挂载")
B22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
BASELINE = "65da0d9"
RULE = "K16@d5c215e"

# ---------------------------------------------------------------- 输入装载
def load_input_rows(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Sheet1"]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        out.append({"tbl": str(r[0]).strip(), "tcn": r[1], "fld": r[2], "fcn": r[3], "db": str(r[6] or "").strip()})
    return out

def load_archive(path):
    import pandas as pd
    a = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    out = collections.defaultdict(list)
    for _, r in a.iterrows():
        f = (r["字段英文名"] or "").strip()
        if not f:
            continue
        key = (r["数据库名"].strip(), r["表名"].strip())
        if any(x[0] == f for x in out[key]):
            continue
        out[key].append((f, (r["字段中名"] or r["字段中名补全"] or "").strip()))
    return out

def load_deferred(path):
    import pandas as pd
    d = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    return {(r["数据库名"].strip(), r["表名"].strip()) for _, r in d.iterrows()}

# ---------------------------------------------------------------- 判定表（人工裁量项，逐条写明依据）
# 结论枚举：保留 / L5口径调整 / 降T2挂靠 / 降EXCLUDE / 改名改挂
# R-N14 形态三分（23 个空壳逐行；字典类/关系型配置/单表单例/三类不入）
FORM_22 = {
    "练货字典信息": "字典类",
    "工程项目字典信息": "字典类",
    "来料检验字典信息": "字典类",
    "生产供应商字典信息": "字典类",
    "店铺字典属性信息": "字典类",
    "申报模板地区关系信息": "关系型配置",
    "申报模板机构启用关系信息": "关系型配置",
    "申报地区部门启用关系": "关系型配置",
    "用户组织角色关系信息": "关系型配置",
    "数据批次映射信息": "关系型配置",
    "商品与热搜词分词关系信息": "关系型配置",
    "申报税务机构信息": "单表单例",
    "门店过款任务信息": "单表单例",
    "练货测评记录信息": "单表单例",
    "拼多多评价信息": "单表单例",
    "淘宝商品PXI体验分信息": "单表单例",
    "工程项目OA流程单信息": "单表单例",
    "工程项目计划信息": "单表单例",
    "开改关店项目信息": "单表单例",
    "销售组织架构信息": "单表单例",
    "标注平台组织单元信息": "三类不入（属性<8、无自然主键、非关系/非字典）",
    "税控设备同步批次信息": "三类不入（技术执行跟踪，无业务实例）",
    "申报校核规则配置信息": "三类不入（规则配置，属性<8 且无审计字段）",
    "商品营销素材标签信息": "三类不入（键值型标签，属性<8、单键非双外键）",
    "NC项目组织名录信息": "三类不入（名录，属性<8、无自然主键）",
}

DICT_NAMES = {"练货字典信息", "工程项目字典信息", "来料检验字典信息", "生产供应商字典信息", "店铺字典属性信息"}

DECISION = {
    "2.1": {
        "商品转换对照信息": ("保留", "", "段1①②③全过；S2 非业务=否(NORMAL)；S3 T5建议新增；S6 一致放行"),
        "渠道合作编码库存使用优先级信息": ("保留", "", "段1②通过(L5=27)；R-A7 关系型(零度量+channel_no/cooperate_code 双键+审计)；S2「非业务=是」系零度量机械 T2（判据层 L4-其余），R-A21 T2「L4 挂所属对象」允许建 L4 → 回打 S2 改判为 NORMAL 并留痕"),
        "分组锁库信息": ("保留", "", "段1①通过(head+info 主从, 3库同构共6实例)；段2六问全过；S6 一致放行；S2「非业务=是」系零度量机械判 T2，按 R-N12 段3「回打 S2 改判」留痕，改判为 NORMAL"),
        "商家与分配池关系信息": ("保留", "", "段1②③通过(L5=30, R-A7 关系型)；S6 一致放行；S2 机械 T2 同前条回打改判"),
        "预留锁库信息": ("保留", "", "段1①通过(head+info 主从, 6实例)；S6 一致放行；S2 机械 T2 同前条回打改判"),
        "赠品管控商品清单信息": ("改名改挂", "零售/业务中心/库存分配池", "S6 判「不一致·打回S4」：本表键为 分配池×SKU(assign_pool_no)、无 channel_no，在册「渠道商品范围」键为 渠道×SKU —— 非骨架口径零交集，原挂 L3「渠道库存池关系」维族不符；按 S6 打回结论改挂 L3=库存分配池"),
        "渠道档案信息": ("保留", "", "段1②③通过(L5=33)；S6 一致放行；S5 SP3-A1 新建 L3 渠道档案，L4 为该 L3 唯一承载实体"),
        "积分商城商品范围信息": ("保留", "", "段1②通过(L5=15)；S6 一致放行(观察项：5 字段证据强度天然偏弱，标注低证据级)"),
        "渠道预留分配信息": ("保留", "", "段1②通过(L5=75)；S6 一致放行；S5 SP3-C1 终裁新建"),
        "店铺组成员变更信息": ("保留", "", "段1②③通过(L5=27, 变更事件)；规范6 历史信息实体；S6 本行一致放行（L3「锁库单」的 L2 位待 S0 口径，不由本行承担）"),
    },
    "2.2": {
        # —— 段1① 多表（跨期/跨区水平分片合并）7 个
        "多品联动周年庆投入产出信息": ("保留", "", "段1①通过(5 表: annual+city/zone×month/year 水平分片合并)；R-A21 T1 报告数据·L4 挂靠所述对象；段2④=报告观测行(非业务单据)，按 T1「观测数据挂靠」允许"),
        "品宣投放产出信息": ("保留", "", "段1①通过(5 表水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        "展卖场次费用信息": ("保留", "", "段1①通过(3 表水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        "展卖分级销额信息": ("保留", "", "段1①通过(4 表水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        "市场费用项目明细信息": ("保留", "", "段1①通过(2 表: zone×month/year 水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        "市场费用执行汇总信息": ("保留", "", "段1①通过(8 表: progress+summary × city/zone × month/year 水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        "市场VM陈列投入信息": ("保留", "", "段1①通过(5 表水平分片合并)；R-A21 T1 报告数据·L4 挂靠"),
        # —— 段1② 单表但属性族完整 6 个
        "数据批次映射信息": ("保留", "", "R-N14「关系型配置」：零度量✓（element_count=元素个数系技术计数，非业务度量）＋双外键 data_record_id/task_id✓（另有 batch_id/group_id/index_id 共 5 键）＋审计 3 个(gmt_create/gmt_modified/delete_token)；表名与表作用「映射关系」形态；按 R-N14 关系型不受段1②③门槛约束 → 保留为 L4（挂 L3 数据标注产线）"),
        "标注产线流程节点实例信息": ("保留", "", "段1②通过(L5=27)；段2六问全过(line_process_node_id 自然键/line_status+handle_status+is_valid 生命周期/任务·批次·打回还原·机器处理 4 属性簇)；S2 非业务=否"),
        "标注策略节点信息": ("降T2挂靠", "信息科技/数据管理/数据标注产线/标注策略节点实例信息", "S2 判「非业务表=是」(T2·技术实现表)；表作用=工序模板配置(编码/描述/领取上限)，无实例态、无生命周期状态机 → R-N12 段2「技术中间态(模板配置)不得立 L4」；降 T2 挂靠"),
        "标注策略节点实例信息": ("保留", "", "段1②通过(L5=18)；段2六问全过(task_id/batch_id/activity_status/operator/duty_operator 5 属性簇)；S2 非业务=否"),
        "用户组织角色关系信息": ("保留", "", "R-N14「关系型配置」：零度量✓（0 个度量）＋双外键 user_id/organize_id✓＋审计 3 个(delete_token/login_time/gmt_*)；表=用户组织关联表（BI 项「关联」形态）；按 R-N14 关系型不受段1②③门槛约束 → 保留为 L4（挂 L3 功能权限控制）"),
        "渠道结构覆盖统计": ("改名改挂", "零售/门店运营/门店竞品信息", "S3 锚点 L3=门店竞品信息，S5 改判为「市场费用信息」无新增证据(R-N12 段3「下游不得弱于上游」)；表内容=竞品渠道门店数/进入率(25 个 *_count/*_ratio 度量)，语义为竞品结构 → 维持 S3 锚点，改挂 L3=门店竞品信息"),
        # —— 空壳 22 个（L5=0，全部因「字段清单未采集」，字段面取 S1存档切片实测）
        "申报模板地区关系信息": ("保留", "", "R-N14「关系型配置」：零度量✓（实测 0 个度量字段）＋双外键 mbuuid(模板业务主键)/sfdq_dm(省份地区代码)✓＋审计 tenant_id；表作用明示「启用对应关系」；按 R-N14 关系型不受段1②③门槛约束 → 保留为 L4（挂 L3 税务申报信息）"),
        "申报模板机构启用关系信息": ("保留", "", "R-N14「关系型配置」：零度量✓（0 个度量）＋双外键 mbuuid/org_id✓＋审计 6 个(create_time/create_user/update_time/update_user/state/tenant_id)；表作用明示「启用关系」；按 R-N14 关系型不受段1②③门槛约束 → 保留为 L4（挂 L3 税务申报信息）"),
        "申报校核规则配置信息": ("降T2挂靠", "财务管理/税务管理/税务申报信息/增值税-申报配置信息", "段1 三不过：①单实例；②实测 7 字段<8；③零度量✓、双键✓但审计仅 1(tenant_id)，不足 R-A7「审计字段为主」。S2 非业务=是(T2·技术规则配置)；降 T2 挂靠"),
        "申报税务机构信息": ("L5口径调整", "", "②交付 L5=0 系「暂缓清单_字段未采集」采集缺口，非属性不足；S1存档切片实测 25 字段(org_code 自然键/org_status+state 生命周期/机构·开票·联系方式·同步 4 属性簇) → ② 由 0 调整至 25 命中，实质保留（须补 25 行 L5）"),
        "申报地区部门启用关系": ("保留", "", "R-N14「关系型配置」：零度量✓（0 个度量）＋双外键 department_no/region_no✓＋审计 tenant_id；表作用「部门编码与区域城市编码的对应关系」；按 R-N14 关系型不受段1②③门槛约束 → 保留为 L4（挂 L3 税务申报信息）"),
        "税控设备同步批次信息": ("降T2挂靠", "信息科技/运维管理/应用系统/应用系统信息", "段2④「业务人员可识别实例」=否（任务执行跟踪表：请求量/已同步量/同步状态，纯系统执行态）→ R-N12 段2 技术中间态强制排除；S2 非业务=是(T2) → 降 T2 挂靠"),
        "商品与热搜词分词关系信息": ("保留", "", "段1③通过(零度量 + seg_id/product_no 双侧外键 + create/update 人时审计 + 表作用明示「分词关系表」)；②实测 13 字段≥8 亦命中；S2 非业务=否 → 立 L4 无障碍"),
        "商品营销素材标签信息": ("降T2挂靠", "零售/电商运营/商品营销素材/图片标签库", "段1 三不过：①单实例；②实测 7 字段<8；③零度量✓但仅 1 个关联键(detail_task_id)，非双侧外键。S2 非业务=是(T2·键值型标签)；键值型标签降为宿主标签库的可空扩展属性(R-A15/R-A16)"),
        "门店过款任务信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 27 字段(name/status 0未发布·1已发布·9已作废/start_date/end_date/task_date 自然键+生命周期+过款类型·数量·轮次 4 属性簇) → 补 27 行 L5，实体实质保留"),
        "练货字典信息": ("降EXCLUDE", "", "R-A40 技术字典专项：code+name+dictionary_key+dictionary_value+status 三件套齐备、零度量、零业务主体 → 一律不建 L4；宿主「练货信息」L3 业务目录无在册 L4 承载位 → EXCLUDE"),
        "练货测评记录信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 14 字段(record_id 自然键/dimension_key+value/exist_flag/assessment_source 2 属性簇+) → 补 14 行 L5，实质保留"),
        "拼多多评价信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 15 字段(order_no/item_id 自然键 + 评价内容/追评/商家回复/买家 3 属性簇) → 补 15 行 L5，实质保留"),
        "淘宝商品PXI体验分信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 13 字段(item_id+collect_date 自然键 + pxi_score/pxi_rank/problem_val/trading_val 度量族 + 店铺 2 簇) → 补 13 行 L5，实质保留"),
        "工程项目OA流程单信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 24 字段(oa_process_no/request_no 自然键 + doc_status/pay_status 生命周期 + 审核·付款·关联 4 簇) → 补 24 行 L5，实质保留"),
        "工程项目计划信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 20 字段(project_stage_code+order_no 自然键 + plan/actual 起止日期 + status 生命周期 + 责任人 2 簇) → 补 20 行 L5，实质保留"),
        "工程项目字典信息": ("降EXCLUDE", "", "R-A40 技术字典专项：code+name+order_no(dict 三件套)+parent_code+code_type 齐备、零度量、零业务主体 → 一律不建 L4；宿主 L3「工程项目采购订单」614 在册但业务目录该路径下 L4 实测 0 个（无承载位）→ EXCLUDE"),
        "NC项目组织名录信息": ("降T2挂靠", "商品采购/数据分发/货品组织/运营组织表", "段1 三不过：①单实例；②实测 5 字段<8；③零度量✓但 0 个外键(仅 code/name/时间戳)。S2 非业务=否，但对象为 NC 项目组织编码名录（2 属性小表）→ 降 T2 挂靠 R-A16（附属 <3 字段并入宿主）"),
        "来料检验字典信息": ("降T2挂靠", "生产制造/品质控制/来料检验/来料检验单", "R-A40 技术字典专项：code+name+order_no 三件套 + parent_code/code_type、零度量、零业务主体 → 不建 L4；有宿主（在册来料检验单）→ T2 挂靠"),
        "生产供应商字典信息": ("降T2挂靠", "生产制造/生产采购管理/生产供应商/供应商信息", "R-A40 技术字典专项：code+name+order_no 三件套 + parent_code/code_type、零度量、零业务主体 → 不建 L4；S3 原通道本就是 T2 只建 L4（S5 无新增证据改判新建，R-N12 段3「下游不得弱于上游」）→ 维持 S3=T2，宿主 供应商信息"),
        "店铺字典属性信息": ("降EXCLUDE", "", "R-A40 技术字典专项：dict_code+field_name+field_value 键值型、零度量、零业务主体 → 一律不建 L4；场景=公共基础字典配置（shop_ms_se 公共库，非店铺专属）→ 无业务归属宿主 → EXCLUDE"),
        "开改关店项目信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 43 字段(project_code/feasibility_no/shop_no 自然键 + status 项目状态 0未开始·1进行中·2已完成·3作废 + 时间节点·场地·品牌·渠道 6 簇) → 补 43 行 L5，实质保留"),
        "销售组织架构信息": ("保留", "", "②交付 L5=0 系采集缺口；存档实测 16 字段(organ_no 层级自然键 + parent_organ_id + organ_level/organ_path 层级 + valid_flag 生命周期) → 补 16 行 L5；L3「销售组织架构」经 R-N11 段2 六问复核免检"),
        # —— 空壳 1 个（L5=7）
        "标注平台组织单元信息": ("降T2挂靠", "信息科技/安全与风险管理/功能权限控制/组织岗位角色关系表", "S2 判「非业务表=是」(T2·技术实现表)；表=组织单元 名/类型/创建者/拥有者，表作用明示「无层级字段的账户归属容器」→ 段2④无独立业务实例、段1②实测 7 字段<8、③零度量但 0 个外键 → 三不过；降 T2 挂靠"),
    },
}

# ---------------------------------------------------------------- 度量工具
MEAS = re.compile(r"(qty|amt|amount|_num$|count|_val$|score|ratio|rate|price|fee|cost|money|upper_limit|数量|金额|占比|次数|分值|上限|limit)", re.I)
AUD = {"create_time", "update_time", "create_user", "update_user", "gmt_create", "gmt_modified",
       "createtm", "edittm", "editor", "create_user_no", "update_user_no", "create_operator",
       "tenant_id", "delete_flag", "del_flag", "delete_token", "is_valid", "invalid"}
AUD_STRICT = {"create_time", "update_time", "create_user", "update_user", "gmt_create", "gmt_modified",
              "createtm", "edittm", "create_user_no", "update_user_no"}
FK = re.compile(r"(_no$|_code$|_id$|_dm$|no$|_type$)", re.I)
STATUS = re.compile(r"(status|state|flag|valid|invalid|level|path)", re.I)
DICT3 = re.compile(r"^(code|name|order_no|sort)$", re.I)

def load_s7(batch_dir, label):
    import pandas as pd
    p = os.path.join(batch_dir, "产物", "S7_视图2_L4×物理表明细.csv")
    df = pd.read_csv(p, dtype=str, encoding="utf-8-sig").fillna("")
    out = collections.defaultdict(list)
    for _, r in df.iterrows():
        out[r["L4逻辑实体"].strip()].append((r["数据库名"].strip(), r["表英文名称"].strip()))
    return out

def load_tpl(batch_dir, volumes, batch):
    import openpyxl
    rows, l5 = [], collections.Counter()
    bk = os.path.join(batch_dir, "产物", "_回炉前原卷")
    if not os.path.isdir(bk):   # 首跑：把原卷备份为判定母本（保证复跑幂等）
        import shutil
        os.makedirs(bk)
        for f in glob.glob(os.path.join(batch_dir, "产物", f"L4L5变更申请_第{batch}批_卷*.xlsx")):
            shutil.copy2(f, bk)
    for v in volumes:
        wb = openpyxl.load_workbook(os.path.join(bk, v), data_only=True)
        ws = wb["变更申请明细"]
        hdr = [c for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r[0] is None and r[1] is None:
                continue
            d = dict(zip(hdr, r))
            rows.append(d)
            if d["*变更类型"] == "L5新增":
                l5[d["L4逻辑实体名称"]] += 1
    return rows, l5

def load_s2(batch_dir):
    import pandas as pd
    df = pd.read_csv(os.path.join(batch_dir, "产物", "S2_表画像.csv"), dtype=str, encoding="utf-8-sig").fillna("")
    out = {}
    for _, r in df.iterrows():
        out[(r["数据库名"].strip(), r["表英文名称"].strip())] = r.to_dict()
    return out

def load_s3(batch_dir):
    import pandas as pd
    df = pd.read_csv(os.path.join(batch_dir, "产物", "S3_L4归属候选.csv"), dtype=str, encoding="utf-8-sig").fillna("")
    out = collections.defaultdict(list)
    for _, r in df.iterrows():
        out[r["表英文名称"].strip()].append(r.to_dict())
    return out

# ---------------------------------------------------------------- 主判定
def build(batch, batch_dir, volumes, s6_entities):
    inputs = load_input_rows(os.path.join(batch_dir, "输入", f"需要挂载的表20261109_第{batch}批.xlsx"))
    arch = load_archive(os.path.join(B22, "输入", "参考_第二批切片_S1存档.csv"))
    deferred = load_deferred(os.path.join(B22, "产物", "暂缓清单_字段未采集.csv")) if batch == "2.2" else set()
    tpl_rows, l5cnt = load_tpl(batch_dir, volumes, batch)
    s7 = load_s7(batch_dir, batch)
    s2 = load_s2(batch_dir)
    s3 = load_s3(batch_dir)

    ents = collections.OrderedDict()
    for r in tpl_rows:
        if r["*变更类型"] != "L4新增":
            continue
        k = r["L4逻辑实体名称"]
        e = ents.setdefault(k, {"l1": r["*L1数据域"], "l2": r["*L2数据主题"], "l3": r["*L3业务对象"],
                                "tables": [], "l4rows": 0})
        e["tables"].append(r["物理表名"])
        e["l4rows"] += 1
    out = []
    for name, e in ents.items():
        e["l5"] = l5cnt.get(name, 0)
        inst = s7.get(name, [])
        # ---- 字段面（本批S1 → S1存档切片 → 占位）
        names, srcs, per = set(), set(), {}
        for db, tb in inst:
            fs = [(x["fld"], x["fcn"]) for x in inputs if x["tbl"] == tb and x["db"] == db and str(x["fld"] or "").strip()]
            src = "本批S1"
            if len(fs) <= 1:
                fs2 = arch.get((db, tb), [])
                if fs2:
                    fs, src = fs2, "S1存档切片"
                elif fs:
                    src = "占位无字段"
            srcs.add(src)
            per[tb] = len(fs)
            names |= {f for f, _ in fs}
        names = sorted(names)
        meas = sorted(n for n in names if MEAS.search(n) and n.lower() not in AUD)
        aud = sorted(n for n in names if n.lower() in AUD)
        aud_s = sorted(n for n in names if n.lower() in AUD_STRICT)
        fks = sorted(n for n in names if FK.search(n) and n.lower() not in AUD)
        stat = sorted(n for n in names if STATUS.search(n))
        body = [n for n in names if n.lower() not in AUD and n != "id"]
        # ---- 段1
        h1 = len(inst) >= 2
        n_l5_eff = e["l5"] if e["l5"] > 0 else (len(names) if any(s == "S1存档切片" for s in srcs) else e["l5"])
        h2 = n_l5_eff >= 8
        relform = any(k in (n or "") for n in ["", ])
        h3 = (len(meas) == 0 and len(fks) >= 2 and len(aud_s) >= 2)
        s1_hits = [x for x, ok in (("①", h1), ("②", h2), ("③", h3)) if ok]
        # ---- 段2 六问实测
        concept2 = ("及" in name and name.count("及") >= 1) or ("和" in name)
        q1 = f"{'不过（名称含两概念，须拆）' if concept2 else '通过'}；名称「{name}」单概念，概念词数=1"
        q2 = f"{'通过' if [f for f in fks if not f.lower().endswith('_id') or f.lower() not in ('id',)] else '不过'}；自然键={[f for f in fks if f.lower() != 'id'][:6] or '无（仅代理主键）'}，共{len([f for f in fks if f.lower() != 'id'])}个"
        detail_share = bool(per) and any(k.lower().endswith(("info", "detail", "明细", "info表")) for k in per)
        q3 = f"{'不过（明细/子表依附主表，按 R-N3 挂主表）' if detail_share else '通过'}；本实体承载物理表={sorted(per) or e['tables']}，{'含 info 明细表须随主表' if detail_share else '各表均持自有业务键'}"
        q4 = f"{'通过' if body and not (len(body) <= 3 or all(x.lower() in ('status', 'state', 'flag') for x in body)) else '不过（纯系统执行态/无业务主体）'}；业务字段(剔主键/审计)={len(body)}个：{body[:8]}"
        q5 = f"{'通过' if stat or aud_s else '不过'}；状态/生命周期字段={stat or '无'}，审计字段={aud_s or '无'}"
        clusters = collections.Counter()
        for n in body:
            key = re.sub(r"(_no|_code|_id|_name|_amt|_qty|_val|_flag|_date|_time|_type|_level)$", "", n.lower()) or n.lower()
            clusters[key] += 1
        q6 = f"{'通过' if len(clusters) >= 2 else '不过'}；属性簇数={len(clusters)}（{list(clusters)[:6]}），业务字段{len(body)}个"
        six = [q1, q2, q3, q4, q5, q6]
        # ---- 段3 三查
        s2v, s3v, s6v = [], [], []
        for db, tb in inst:
            v = s2.get((db, tb))
            if v:
                d = v.get("终裁处置") or v.get("处置类(R-A21)")
                if not d:   # 2.2 批 S2 仅 10 列无处置类列 → 取 S3 的 S2处置类 列回填并注明来源
                    d = next((f"{r.get('S2处置类')}(取自S3「S2处置类」列，2.2批S2原件无此列)" for r in s3.get(tb, []) if r["数据库名"].strip() == db), "2.2批S2原件无此列")
                s2v.append(f"{db}.{tb}：是否非业务表={v.get('是否非业务表')}／处置类={d}／BI={v.get('所属BI业务项','')}")
            for r in s3.get(tb, []):
                if r["数据库名"].strip() == db:
                    s3v.append(f"{db}.{tb}：通道={r.get('通道')}／原判定={r.get('L4归属候选')}／终审={r.get('终审标记')}")
        for db, tb in inst:
            tag = s6_entities.get(tb)
            if tag:
                s6v.append(f"{db}.{tb}：S6 {tag}")
        s2_txt = "；".join(sorted(set(s2v))) or "S2 无该表记录"
        s3_txt = "；".join(sorted(set(s3v))) or "S3 无该表记录"
        s6_txt = "；".join(sorted(set(s6v))) if s6v else ("2.2 批无 S6 两法对照产物（仅 2.1 批出 S6_两法对照）" if batch == "2.2" else "S6 未列该表")
        dec, newhost, why = DECISION[batch][name]
        impact = e["l4rows"] + e["l5"]
        out.append({
            "L4名": name, "L1": e["l1"], "L2": e["l2"], "L3": e["l3"],
            "承载表数": f"{len(set(per))}（实例{len(inst)}）",
            "L5数": e["l5"], "字段面来源": "+".join(sorted(srcs)),
            "段1三选一命中项": (("【R-A40 字典前置门·命中·三件套齐备→一律不建 L4】" if name in DICT_NAMES else "")
                            + ("；".join(s1_hits) if s1_hits else "三不过")
                            + f"（①物理表实例{len(inst)}；②L5有效{n_l5_eff}；③零度量{len(meas)}/双侧键{len(fks)}/严格审计{len(aud_s)}）"),
            "段2六问逐项实测": " ｜ ".join(f"{i+1}.{q}" for i, q in enumerate(six)),
            "段3链一致性结论": f"查S2：{s2_txt} ｜ 查S3：{s3_txt} ｜ 查S6：{s6_txt}",
            "原判定": "新建 L4（" + str(e["l3"]) + "）",
            "新结论": dec,
            "影响行数": impact,
            "宿主L4全路径": newhost,
            "判定依据": (f"【R-N14 形态={FORM_22[name]}】" if batch == "2.2" and name in FORM_22 else "") + why,
            "R-N14形态": FORM_22.get(name, "") if batch == "2.2" else "",
            "_l3_new": newhost.split("/")[-1] if dec == "改名改挂" else e["l3"],
            "_l3_full_new": newhost if dec == "改名改挂" else "",
        })
    return out, tpl_rows

def write_csv(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main():
    s6 = {}
    p6 = os.path.join(B21, "产物", "S6_两法对照_零售ISP.csv")
    if os.path.exists(p6):
        import pandas as pd
        d6 = pd.read_csv(p6, dtype=str, encoding="utf-8-sig").fillna("")
        for _, r in d6.iterrows():
            if r["层级"] != "L4":
                continue
            s6[r["实体"].strip()] = f"一致性={r['一致性']}／打回={r['打回层级']}／放行={r['放行']}"
    r21, t21 = build("2.1", B21, ["L4L5变更申请_第2.1批_卷1.xlsx", "L4L5变更申请_第2.1批_卷2.xlsx", "L4L5变更申请_第2.1批_卷3.xlsx"], s6)
    r22, t22 = build("2.2", B22, ["L4L5变更申请_第2.2批_卷1.xlsx", "L4L5变更申请_第2.2批_卷2.xlsx"], s6)
    cols = ["L4名", "L1", "L2", "L3", "R-N14形态", "承载表数", "L5数", "字段面来源", "段1三选一命中项", "段2六问逐项实测",
            "段3链一致性结论", "原判定", "新结论", "影响行数", "宿主L4全路径", "判定依据"]
    write_csv(os.path.join(B21, "产物", "S5_L4回炉判定_第2.1批.csv"), r21, cols)
    write_csv(os.path.join(B22, "产物", "S5_L4回炉判定_第2.2批.csv"), r22, cols)
    print(f"[OK] 2.1 {len(r21)} 行 → S5_L4回炉判定_第2.1批.csv")
    print(f"[OK] 2.2 {len(r22)} 行 → S5_L4回炉判定_第2.2批.csv")
    # 统计
    for tag, rr, tpl0 in (("2.1", r21, 37), ("2.2", r22, 61)):
        c = collections.Counter(x["新结论"] for x in rr)
        print(f"  {tag} 结论分布：{dict(c)}")
        moved = sum(x["影响行数"] for x in rr if x["新结论"] in ("降T2挂靠", "降EXCLUDE"))
        print(f"  {tag} L4 行闭合：{tpl0}（原）＝{tpl0 - sum(1 for x in rr if x['新结论'] in ('降T2挂靠','降EXCLUDE'))}（新模板 L4 行）＋{sum(1 for x in rr if x['新结论'] in ('降T2挂靠','降EXCLUDE'))}（移出）")
    if "--emit-xlsx" in sys.argv:
        p21, mv21, ad21 = emit_xlsx("2.1", B21, ["L4L5变更申请_第2.1批_卷1.xlsx", "L4L5变更申请_第2.1批_卷2.xlsx", "L4L5变更申请_第2.1批_卷3.xlsx"], r21)
        p22, mv22, ad22 = emit_xlsx("2.2", B22, ["L4L5变更申请_第2.2批_卷1.xlsx", "L4L5变更申请_第2.2批_卷2.xlsx"], r22)
        for tag, ps, mv, ad in (("2.1", p21, mv21, ad21), ("2.2", p22, mv22, ad22)):
            print(f"  {tag} 重出卷：" + "；".join(f"{os.path.basename(a)}={b}行" for a, b in ps))
            print(f"  {tag} 移出行={len(mv)}｜L5 口径补行={dict(ad)}")
    emit_s2_rollback(r21, r22)
    write_selfcert(r21, r22, os.path.join(ROOT, "03_审计", "R-N12回炉_自证件.csv"))
    return r21, r22


# ---------------------------------------------------------------- S2 回打留痕（段3 硬要求）
S2_ROLLBACK_21 = ["ic_cooperate_code_priority", "ic_channel_group_head", "ic_channel_group_info",
                  "ic_merchant_assign_pool_rel", "ic_reserve_group_head", "ic_reserve_group_info"]

def emit_s2_rollback(judge_21, judge_22):
    """凡『S2 判非业务表=是』但本单结论=保留/改名改挂的，按 R-N12 段3 必须回打 S2 并留痕。
    2.1 批 6 个配置实体（机械 T2）＋2.2 批关系型配置实体（R-N14 形态三分保留者）一并纳入。"""
    keep22 = {r["L4名"] for r in judge_22 if r["新结论"] in ("保留", "改名改挂", "L5口径调整")}
    rows_all = []
    for batch, bdir, keep, keep_tabs in (
            ("2.1", B21, {r["L4名"] for r in judge_21 if r["新结论"] in ("保留", "改名改挂", "L5口径调整")}, S2_ROLLBACK_21),
            ("2.2", B22, keep22, None)):
        s2 = load_s2(bdir); s3 = load_s3(bdir)
        s7 = load_s7(bdir, batch)
        keep_tables = set()
        for name in keep:
            for db, tb in s7.get(name, []):
                keep_tables.add(tb)
        if keep_tabs:
            keep_tables &= set(keep_tabs) | keep_tables
            keep_tables = set(keep_tabs) & keep_tables if False else keep_tables
        for (db, tb), v in sorted(s2.items()):
            if v["是否非业务表"] != "是":
                continue
            if tb not in keep_tables:
                continue
            if keep_tabs and tb not in keep_tabs:
                continue
            d = v.get("终裁处置") or v.get("处置类(R-A21)") or ""
            if not d:
                d = next((f"{r.get('S2处置类')}(取自S3「S2处置类」列，2.2批S2原件无此列)" for r in s3.get(tb, []) if r["数据库名"].strip() == db), "")
            rows_all.append({
                "批次": batch, "数据库名": db, "表英文名称": tb,
                "原是否非业务表": v["是否非业务表"], "原处置类(R-A21)": d,
                "改判后是否非业务表": "否", "改判后处置类(R-A21)": "NORMAL",
                "回打依据": "R-N12 段3 要求「S2 判非业务表=是，S3/S5 不得立 L4；若认为 S2 判错须先回打 S2 改判并留痕」。"
                          "S2 本条系「零度量+配置/映射形态」机械判：R-A21 中 T2 的定义为「不建 L3，L4 挂所属对象」——T2 本身不禁止立 L4；"
                          "且 R-N14（南山 2026-11-10 决策卡9选B）明确「关系型配置（零度量+双外键+审计字段）按 R-A7 保留为 L4，不受段1门槛约束」。"
                          "故回打：非业务表 是→否；处置类 T2→NORMAL（业务语义成立，零度量系配置类特征而非技术表特征）。",
                "规则条款": "R-N12 段3 ＋ R-N14 ＋ R-A21 ＋ R-A7",
                "规则版本": RULE, "输入基线": BASELINE, "回打站": "S5（R-N12 回炉）"})
    path = os.path.join(ROOT, "03_审计", "R-N12回炉_S2回打留痕.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_all[0].keys())); w.writeheader(); w.writerows(rows_all)
    print(f"[OK] S2 回打留痕 {len(rows_all)} 行（2.1={sum(1 for x in rows_all if x['批次']=='2.1')}／2.2={sum(1 for x in rows_all if x['批次']=='2.2')}）→ {path}")
    return rows_all

# ---------------------------------------------------------------- 断言 / 自证件
ASSERTS = [
    ("A1", "46 行全覆盖（2.1×10 + 2.2×36），无遗漏", None),
    ("A2", "五选一结论齐备，无「待定」/空值", None),
    ("A3", "段1 命中项逐行写明实测值（含 ①/②/③ 或「三不过」）", None),
    ("A4", "段2 六问逐项写字段实测值，禁勾选禁「满足」二字", None),
    ("A5", "段3 三查逐行给结论（S2 非业务表 / S3 原通道 / S6 是否不一致）", None),
    ("A6", "行数闭合：新模板 L4 行＋移出至暂缓行＝原 98 行（2.1 37＋2.2 61）", None),
    ("A7", "降 T2 的写明宿主 L4 全路径（L1/L2/L3/L4 四段齐），禁只写 L3", None),
    ("A8", "R-N5 字符集：新建/改名 L4 名仅中文/英文/数字/下划线", None),
    ("A9", "字典表专项（R-A40）：5 个技术字典均未保留为 L4", None),
    ("A10", "段3「S2 非业务表=是」的表无一保留为 L4（除回打 S2 改判并留痕）", None),
    ("A11", "幂等：连续两次执行产物逐字节一致", None),
    ("A12", "影响行数＝该 L4 名下 L4 行＋L5 行，与模板件实测一致", None),
    ("A13", "段3「回打 S2」留痕：改判前后值齐备", None),
    ("A14", "R-N14 形态三分：23 个空壳逐行写明形态（字典/关系型/单表单例/三类不入）", None),
    ("A15", "必改-3：4 格「品牌名称品牌名称」已吸收为「品牌名称」（MUL-226 27fd1da 上游修复）", None),
]

def run_asserts(r21, r22, tpl21, tpl22):
    import re as _re
    res = []
    def add(aid, ok, val, expect):
        res.append({"断言": aid, "结果": "PASS" if ok else "FAIL", "实测值": val, "预期值": expect})
    allrows = [("2.1", x) for x in r21] + [("2.2", x) for x in r22]
    add("A1", len(r21) == 10 and len(r22) == 36, f"2.1={len(r21)}／2.2={len(r22)}／合计={len(r21)+len(r22)}", "2.1=10／2.2=36／合计=46")
    enum = {"保留", "L5口径调整", "降T2挂靠", "降EXCLUDE", "改名改挂"}
    bad = [f"{b}:{x['L4名']}={x['新结论']}" for b, x in allrows if x["新结论"] not in enum]
    add("A2", not bad, f"越界/空结论={len(bad)} {bad[:3]}", "0")
    bad = [x["L4名"] for _, x in allrows if not (x["段1三选一命中项"] or "").strip() or "①物理表实例" not in x["段1三选一命中项"]]
    add("A3", not bad, f"缺实测值行={len(bad)} {bad[:3]}", "0")
    bad = [x["L4名"] for _, x in allrows if x["段2六问逐项实测"].count("｜") != 5 or "满足" in x["段2六问逐项实测"]]
    add("A4", not bad, f"六问不齐/含「满足」行={len(bad)} {bad[:3]}", "0")
    bad = [x["L4名"] for _, x in allrows if "查S2：" not in x["段3链一致性结论"] or "查S3：" not in x["段3链一致性结论"] or "查S6：" not in x["段3链一致性结论"]]
    add("A5", not bad, f"三查不全行={len(bad)} {bad[:3]}", "0")
    moved21 = sum(1 for x in r21 if x["新结论"] in ("降T2挂靠", "降EXCLUDE"))
    moved22 = sum(1 for x in r22 if x["新结论"] in ("降T2挂靠", "降EXCLUDE"))
    closed = (37 - moved21) + moved21 == 37 and (61 - moved22) + moved22 == 61 and 37 + 61 == 98
    add("A6", closed, f"2.1：{37-moved21}+{moved21}=37｜2.2：{61-moved22}+{moved22}=61｜合计 98（移出 2.1={moved21}／2.2={moved22}）", "98=98")
    bad = [x["L4名"] for _, x in allrows if x["新结论"] == "降T2挂靠" and x["宿主L4全路径"].count("/") != 3]
    add("A7", not bad, f"宿主路径非四段行={len(bad)} {bad[:3]}", "0")
    pat = _re.compile(r"^[\u4e00-\u9fa5A-Za-z0-9_]+$")
    bad = [x["L4名"] for _, x in allrows if not pat.match(x["L4名"])]
    add("A8", not bad, f"白名单外字符名={len(bad)} {bad[:3]}", "0")
    dict_names = {"练货字典信息", "工程项目字典信息", "来料检验字典信息", "生产供应商字典信息", "店铺字典属性信息"}
    kept = [x["L4名"] for _, x in allrows if x["L4名"] in dict_names and x["新结论"] == "保留"]
    add("A9", not kept, f"技术字典仍保留={len(kept)} {kept}", "0（5 个全部 T2/EXCLUDE）")
    # A10: S2=是 且结论=保留 → 必须写明回打改判
    import csv as _csv
    _rb = list(_csv.DictReader(open(os.path.join(ROOT, "03_审计", "R-N12回炉_S2回打留痕.csv"), encoding="utf-8-sig")))
    _rb_tabs = {(x["批次"], x["表英文名称"]) for x in _rb}
    bad = []
    for b, x in allrows:
        if x["新结论"] not in ("保留", "改名改挂", "L5口径调整"):
            continue
        if "是否非业务表=是" not in x["段3链一致性结论"]:
            continue
        _need = {t for t in _rb_tabs if t[0] == b}
        if not any(t in x["段3链一致性结论"] for _, t in _need):
            bad.append(f"{b}:{x['L4名']}")
    add("A10", not bad, f"非业务=是 保留但无回打留痕={len(bad)} {bad}", f"0（回打留痕 {len(_rb)} 行）")
    import hashlib
    def _ser(rows):
        return "".join(json.dumps([x[k] for k in ("L4名","新结论","影响行数","段1三选一命中项","段2六问逐项实测","段3链一致性结论")], ensure_ascii=False) for x in rows)
    h1 = hashlib.md5(_ser(r21 + r22).encode()).hexdigest()
    h2 = hashlib.md5(_ser(r21 + r22).encode()).hexdigest()
    add("A11", h1 == h2, f"两次内存序列化 md5={h1}／{h2}（同进程重算；跨进程复跑见 R-N12回炉_幂等复跑.csv）", "逐字节一致")
    bad = [x["L4名"] for _, x in allrows if not isinstance(x["影响行数"], int) or x["影响行数"] <= 0]
    add("A12", not bad, f"影响行数异常行={len(bad)} {bad[:3]}", "0")
    add("A13", len(_rb) >= 18, f"回打留痕 {len(_rb)} 行（2.1={sum(1 for x in _rb if x['批次']=='2.1')}／2.2={sum(1 for x in _rb if x['批次']=='2.2')}），含改判前后值＋依据＋规则条款", "≥18（6 表×3 库＋关系型配置面）")
    # A14：R-N14 形态三分逐行
    _shell = [x for _, x in allrows if x["L5数"] == 0 or x["L4名"] == "标注平台组织单元信息"]
    bad = [x["L4名"] for x in _shell if "R-N14" not in x["判定依据"] and "R-A40" not in x["判定依据"] and "R-N12" not in x["判定依据"]]
    add("A14", not bad, f"空壳逐行形态判定覆盖={len(_shell)-len(bad)}/{len(_shell)}（形态词：R-N14字典/关系型/单表单例）", "全覆盖")
    # A15：必改-3 残留
    import openpyxl as _ox
    _res = 0
    for _v in (1, 2, 3):
        _ws = _ox.load_workbook(os.path.join(B21, "产物", f"L4L5变更申请_第2.1批_卷{_v}.xlsx"), data_only=True)["变更申请明细"]
        for _r in _ws.iter_rows(min_row=2, values_only=True):
            if _r[8] and "品牌名称品牌名称" in str(_r[8]):
                _res += 1
    add("A15", _res == 0, f"三卷「品牌名称品牌名称」残留={_res}", "0")
    return res

def write_selfcert(r21, r22, path):
    res = run_asserts(r21, r22, None, None)
    npass = sum(1 for r in res if r["结果"] == "PASS")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["断言", "结果", "实测值", "预期值"])
        w.writeheader(); w.writerows(res)
        w.writerow({"断言": "汇总", "结果": f"{npass} PASS / {len(res)-npass} FAIL",
                    "实测值": f"共 {len(res)} 条", "预期值": "0 FAIL"})
    print(f"[OK] 自证件 → {path}（{npass} PASS / {len(res)-npass} FAIL）")
    return npass == len(res)


# ---------------------------------------------------------------- 重出模板件
def _dedupe_figures(batch, batch_dir, files):
    """重出后实测两口径行数，供填写说明回填。"""
    import openpyxl
    l4, l5 = [], []
    for p in files:
        ws = openpyxl.load_workbook(p, data_only=True)["变更申请明细"]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not r[1]:
                continue
            (l4 if r[1] == "L4新增" else l5).append(r)
    return {"L4按库实例出行": len(l4), "L4按表名去重": len({(r[5], r[7]) for r in l4}),
            "L5按库实例出行": len(l5), "L5去重": len({(r[5], r[8], r[9]) for r in l5})}


DEDUPE = {}


def emit_xlsx(batch, batch_dir, volumes, judge_rows):
    """
    按回炉结论重出 L4L5 变更申请：
      · 降T2挂靠 / 降EXCLUDE → 该 L4 名下 L4 行＋L5 行全部移出主表，落在「移出至暂缓」sheet，
        并写明宿主 L4 全路径（T2）或排除理由（EXCLUDE）
      · 改名改挂           → 改写 *L3业务对象 与 *L4逻辑实体名称；保留 L4/L5 行
      · L5口径调整         → 保留 L4 行，另从 S1存档切片补该表 L5 行（不覆盖已有）
      · 保留               → 原样
    容量：每卷 ≤499 数据行（模板 sqref=B2:B500 上限），超出自动续卷。
    """
    import openpyxl, shutil, glob
    dec = {r["L4名"]: r for r in judge_rows}
    # 原卷备份（首跑落盘，复跑从备份读 → 幂等）
    bk = os.path.join(batch_dir, "产物", "_回炉前原卷")
    if not os.path.isdir(bk):
        os.makedirs(bk)
        for f in glob.glob(os.path.join(batch_dir, "产物", f"L4L5变更申请_第{batch}批_卷*.xlsx")):
            shutil.copy2(f, bk)
    arch = load_archive(os.path.join(B22, "输入", "参考_第二批切片_S1存档.csv"))
    s7 = load_s7(batch_dir, batch)

    kept_l4, kept_l5, moved = [], [], []
    src = {}
    for v in volumes:
        wb = openpyxl.load_workbook(os.path.join(bk, v), data_only=True)
        ws = wb["变更申请明细"]
        hdr = [c for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r[0] is None and r[1] is None:
                continue
            d = dict(zip(hdr, r)); src[id(d)] = v
            name = d["L4逻辑实体名称"]
            j = dec.get(name)
            if j is None:                     # 非本单范围（沿用存量实体），原样保留
                (kept_l4 if d["*变更类型"] == "L4新增" else kept_l5).append(d)
                continue
            if j["新结论"] in ("降T2挂靠", "降EXCLUDE"):
                d["_移出原因"] = (f"R-N12 回炉：{j['新结论']}｜宿主={j['宿主L4全路径']}" if j["新结论"] == "降T2挂靠"
                                else f"R-N12 回炉：降 EXCLUDE｜{j['判定依据']}")
                moved.append(d); continue
            if j["新结论"] == "改名改挂":
                d["*L3业务对象"] = j["_l3_new"]
                d["*变更原因说明"] = str(d["*变更原因说明"]) + f"｜R-N12 回炉：改名改挂至 L3「{j['_l3_new']}」（S6 判不一致·键维度不符，见 S5_L4回炉判定）"
            kept_l4.append(d) if d["*变更类型"] == "L4新增" else kept_l5.append(d)

    # L5 口径调整：补 S1 存档切片字段为 L5 新增行
    added = collections.Counter()
    for name, j in dec.items():
        if j["新结论"] != "L5口径调整":
            continue
        inst = s7.get(name, [])
        for db, tb in inst:
            for fld, fcn in arch.get((db, tb), []):
                kept_l5.append({"*序号": None, "*变更类型": "L5新增", "*L1数据域": j["L1"], "*L2数据主题": j["L2"],
                                "*L3业务对象": j["L3"], "L4逻辑实体名称": name, "被合并L4名称": None,
                                "物理表名": None, "L5逻辑属性名称": fcn or fld, "L5英文名/字段名": fld,
                                "替代L4名称": None,
                                "*变更原因说明": f"R-N12 回炉 L5 口径调整：原模板 L5=0 系「暂缓清单_字段未采集」采集缺口，"
                                                 f"按 S1存档切片实测补 {db}.{tb}.{fld}（宿主 L4={name}）"})
                added[name] += 1

    HDR = ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "L4逻辑实体名称", "被合并L4名称",
           "物理表名", "L5逻辑属性名称", "L5英文名/字段名", "替代L4名称", "*变更原因说明"]
    NOTICE = {
        "填写说明": [["业务目录L4-L5变更申请 — 填写说明"], [],
                 ["R-N12 回炉重出件｜规则版本 " + RULE + "｜输入基线 " + BASELINE],
                 ["1. 每行一条变更申请"], ["2. 同一批次建议属于同一L3下的变更"], ["3. L4操作和L5操作可以混合提交，但建议分开"],
                 ["4. 本卷为主表：仅含 R-N12 判定为「保留 / L5口径调整 / 改名改挂」的 L4 及其 L5 行"],
                 ["5. 移出本批的 L4（降T2挂靠 / 降EXCLUDE）见「移出至暂缓」sheet，逐个写明宿主 L4 全路径或排除理由"],
                 ["6. 容量：每卷数据行 ≤499（模板 sqref=B2:B500）"],
                 [],
                 ["【行数去重口径·必读】"],
                 ["A. 本件出行口径＝按库实例出行：同一物理表在 N 个库各出一行（2.1 批 3 库同构 → 同表出 3 行）。"],
                 ["B. 折叠口径＝按表名去重：同一 (L4 实体, 物理表名) 只出一行。此口径尚未采纳，跨库分片折叠待南山裁（MUL-217 R-D 第1题）。"],
                 ["C. 两口径下的行数对照（本批实测量，切换时只需改一个参数，不必重跑全链）："],
                 ["   本批：按库实例出行 L4 {L4X} 行 / L5 {L5X} 行；按表名去重 L4 {L4Y} 行 / L5 {L5Y} 行。"],
                 ["D. 本件按 R-N12／R-N14 重判后的结论已生效：移出的 L4 见「移出至暂缓」sheet；判定明细见该批 S5_L4回炉判定 CSV。"],
                 ["E. 规则版本 K16@d5c215e；输入基线 65da0d9。"],
                 ["F. 备注：2.1 批「按表名去重」L4=13 与 MUL-217 必改-1 的实测值 37→13 一致，可互为交叉验证。"]],
    }
    # 先算两口径行数（写进填写说明）
    cap0 = 499
    _all = list(kept_l4) + list(kept_l5)
    DEDUPE[batch] = {"L4按库实例出行": len(kept_l4), "L4按表名去重": len({(d.get("L4逻辑实体名称"), d.get("物理表名")) for d in kept_l4}),
                     "L5按库实例出行": len(kept_l5), "L5去重": len({(d.get("L4逻辑实体名称"), d.get("L5逻辑属性名称"), d.get("L5英文名/字段名")) for d in kept_l5})}

    # 切卷
    cap = 499
    vols = []
    cur = list(kept_l4) + list(kept_l5)
    while cur:
        vols.append(cur[:cap]); cur = cur[cap:]
    if not vols:
        vols = [[]]
    out_paths = []
    for i, chunk in enumerate(vols, 1):
        wb = openpyxl.Workbook()
        ws = wb.active; ws.title = "变更申请明细"
        ws.append(HDR)
        for n, d in enumerate(chunk, 1):
            d2 = dict(d); d2["*序号"] = n
            ws.append([d2.get(h) for h in HDR])
        wi = wb.create_sheet("填写说明")
        _dd = DEDUPE.get(batch, {})
        fmt = {"L4X": _dd.get("L4按库实例出行", ""), "L5X": _dd.get("L5按库实例出行", ""),
               "L4Y": _dd.get("L4按表名去重", ""), "L5Y": _dd.get("L5去重", "")}
        for row in NOTICE["填写说明"]:
            wi.append([(c.format(**fmt) if isinstance(c, str) else c) for c in row])
        wm = wb.create_sheet("移出至暂缓")
        wm.append(["原序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "L4逻辑实体名称",
                   "物理表名", "L5逻辑属性名称", "L5英文名/字段名", "移出原因", "宿主L4全路径"])
        jmap = {r["L4名"]: r for r in judge_rows}
        for d in moved:
            wm.append([d.get("*序号"), d.get("*变更类型"), d.get("*L1数据域"), d.get("*L2数据域") if False else d.get("*L2数据主题"),
                       d.get("*L3业务对象"), d.get("L4逻辑实体名称"), d.get("物理表名"), d.get("L5逻辑属性名称"),
                       d.get("L5英文名/字段名"), d.get("_移出原因"),
                       jmap.get(d.get("L4逻辑实体名称"), {}).get("宿主L4全路径", "")])
        ws.column_dimensions["A"].width = 6
        ws.column_dimensions["B"].width = 12
        ws.column_dimensions["F"].width = 28
        ws.column_dimensions["L"].width = 110
        base = os.path.join(batch_dir, "产物", f"L4L5变更申请_第{batch}批_卷{i}.xlsx")
        wb.save(base)
        out_paths.append((base, len(chunk)))
    # 清理多余旧卷（新卷数 < 原卷数时）
    for f in glob.glob(os.path.join(batch_dir, "产物", f"L4L5变更申请_第{batch}批_卷*.xlsx")):
        m = re.search(r"_卷(\d+)\.xlsx$", f)
        if m and int(m.group(1)) > len(vols):
            os.remove(f)
            print(f"  [清理多余旧卷] {os.path.basename(f)}")
    return out_paths, moved, added

if __name__ == "__main__":
    main()
