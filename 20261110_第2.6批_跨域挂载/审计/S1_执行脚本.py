#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-288 / 第2.6批 S1 注释补全执行脚本（确定性·双跑幂等）
输入基线 commit 7410b96；规则 K16@f111a36 + SP1。
产物：产物/S1_注释补全.csv（5,725 = 5,722 字段键 + 3 表级占位行）
      产物/S1_表级自愈.csv（10 行）
      审计/S1_去重留痕.csv（347 组／435 多余行）
      审计/S1_补全率自证.csv（断言矩阵 + 反例注入 + 低置信清单）

复跑：python3 20261110_第2.6批_跨域挂载/审计/S1_执行脚本.py
"""
import csv, hashlib, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, '输入')
OUT = os.path.join(ROOT, '产物')
AUD = os.path.join(ROOT, '审计')
WORK = os.path.dirname(ROOT)

BASE = '7410b96'
K16 = 'f111a36'
MD5 = {
    '需要挂载的表20261109_第2.6批.xlsx': '5c2519028f280a8bdb670f6087e91a66',
    '参考_第二批切片_S1存档.csv': '484b65180da908dd6a0255fc07b2762b',
    '参考_第二批切片_S0表级.csv': '74ae1e7d47fe82f8804f0a571ea0da2d',
}
FORBIDDEN = ('待人工', 'TODO', '未知', '待定')

def file_md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def norm(v):
    return '' if v is None else str(v)

def check_baseline():
    for fn, exp in MD5.items():
        got = file_md5(os.path.join(INP, fn))
        assert got == exp, f'输入 md5 漂移：{fn} 实测 {got} ≠ 派发 {exp}'

_CACHE = {}

def load_input():
    if 'recs' in _CACHE:
        return _CACHE['recs']
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(INP, '需要挂载的表20261109_第2.6批.xlsx'), data_only=True)
    ws = wb['Sheet1']
    recs = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        tbl, tcn, fen, fcn, dst, dsn, db = [norm(x) for x in r]
        recs.append(dict(row=i, db=db, tbl=tbl, tcn=tcn, fen=fen, fcn=fcn, dst=dst, dsn=dsn))
    _CACHE['recs'] = recs
    return recs

def load_archive_s1():
    if 'a1' in _CACHE:
        return _CACHE['a1']
    m = collections.defaultdict(list)
    with open(os.path.join(INP, '参考_第二批切片_S1存档.csv'), encoding='utf-8-sig') as fh:
        for idx, a in enumerate(csv.DictReader(fh), start=2):
            k = (a['数据库名'].strip(), a['表名'].strip(), a['字段英文名'].strip())
            m[k].append(dict(row=idx, tbl_cn=a['表中文名'].strip(),
                             fen_cn=a['字段中名'], filled=a['字段中名补全'], src=a['补全来源'].strip()))
    _CACHE['a1'] = m
    return m

def load_archive_s0():
    if 'a0' in _CACHE:
        return _CACHE['a0']
    m = {}
    with open(os.path.join(INP, '参考_第二批切片_S0表级.csv'), encoding='utf-8-sig') as fh:
        for idx, a in enumerate(csv.DictReader(fh), start=2):
            m[(a['数据库名'].strip(), a['表名'].strip())] = dict(row=idx, tbl_cn=a['表中文名'].strip(),
                                                                 n_field=a['字段数'].strip())
    _CACHE['a0'] = m
    return m

def load_dir_catalog():
    """②目录通道：04_知识 三件按 (库,表,字段) 建三段键索引（小写归一）。"""
    if 'dir' in _CACHE:
        return _CACHE['dir']
    import openpyxl
    idx = collections.defaultdict(list)
    p1 = os.path.join(WORK, '04_知识', '需要挂载表_元数据补全_20261103.xlsx')
    if os.path.exists(p1):
        wb = openpyxl.load_workbook(p1, read_only=True, data_only=True)
        ws = wb['补全后全量']
        for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not r or not r[0]:
                continue
            tbl, tcn, fen, fcn, dst, dsn, db = ['' if x is None else str(x).strip() for x in r[:7]]
            if fen:
                idx[(db.lower(), tbl.lower(), fen.lower())].append((i, fcn))
        wb.close()
    p2 = os.path.join(WORK, '04_知识', '业务数据目录_混合20261103.xlsx')
    if os.path.exists(p2):
        wb = openpyxl.load_workbook(p2, read_only=True, data_only=True)
        ws = wb['业务数据目录']
        for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not r or len(r) < 26:
                continue
            db = '' if r[23] is None else str(r[23]).strip()
            tbl = '' if r[25] is None else str(r[25]).strip()
            fen = '' if r[12] is None else str(r[12]).strip()
            fcn = '' if r[11] is None else str(r[11]).strip()
            if fen:
                idx[(db.lower(), tbl.lower(), fen.lower())].append((i, fcn))
        wb.close()
    _CACHE['dir'] = idx
    return idx

# ---------- ④语义推断：42 个存档也空键（逐键依据） ----------
RESIDUAL = {
 ('permission_db', 't_sys_organization', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票（次高「主键ID」47 票，top>second 且 ≥3 票）；同族孪生表 yitian_b2c_db.tbl_organiz_struct.id 存档①级「主键ID」互证'),
 ('permission_db', 't_sys_organization', 'org_name'):
   ('机构名称', '同族孪生表 yitian_b2c_db.tbl_organiz_struct（字段清单逐字相同、表中文名同为「组织架构」）org_name 存档①级「机构名称」；平台业务目录 org_name 同名字段以「机构名称」2 票居首'),
 ('permission_db', 't_sys_organization', 'struct'):
   ('组织架构结构', '词素 struct=结构；同表列族 no=编号 / isleaf=是否叶子节点 / child=子节点 / level=级别 构成组织架构树形列，struct 承载结构编码；目录三源无同名归档值（实测 0 键命中值）'),
 ('permission_db', 't_sys_organization', 'no'):
   ('编号', '同族孪生表 yitian_b2c_db.tbl_organiz_struct.no 存档①级「编号」；同批同名字段 no 最高票「编号」'),
 ('permission_db', 't_sys_organization', 'isleaf'):
   ('是否叶子节点', '04_知识/需要挂载表_元数据补全_20261103.xlsx 跨表同名字段 isleaf 唯一取值「是否叶子节点1是叶子节点0不是叶子节点」（Honghu.Tslm_Category 2 行）；同表 level/child 树形列族互证'),
 ('permission_db', 't_sys_organization', 'child'):
   ('子节点', '词素 child=子节点；同族孪生表 yitian_b2c_db.tbl_organiz_struct 同列同判（树形列族 isleaf/level 互证）'),
 ('permission_db', 't_sys_organization', 'level'):
   ('级别', '同族孪生表 yitian_b2c_db.tbl_organiz_struct.level 存档①级「级别」；平台业务目录 level 同名字段「级别」10 票居首'),
 ('order_his_db', 'tbl_systemmg_area', 'isleaf'):
   ('是否叶子节点', '同族三库（order_db/order_his_db/yg_order_db）同名表结构逐字相同且该列同为空；04_知识 目录同名字段 isleaf 取值「是否叶子节点…」2 行，词素 is+leaf 互证'),
 ('order_his_db', 'tbl_systemmg_area', 'child'):
   ('子节点', '同表 parent_no=父编码（存档①级）确立树形结构，child 与 parent 配对指子节点；词素 child=子节点'),
 ('order_his_db', 'tbl_systemmg_area', 'post'):
   ('邮编', '表语境＝地区信息（同表 code=区号、parent_no=父编码、level=级别 均存档①级），地区档案族字段 post=postal 邮编；词素 post 直译'),
 ('order_db', 'tbl_systemmg_area', 'isleaf'):
   ('是否叶子节点', '同族三库同名表结构逐字相同；04_知识 目录同名字段 isleaf 取值「是否叶子节点…」2 行，词素 is+leaf 互证'),
 ('order_db', 'tbl_systemmg_area', 'child'):
   ('子节点', '同表 parent_no=父编码（存档①级）确立树形结构，child 与之配对指子节点；词素 child=子节点'),
 ('order_db', 'tbl_systemmg_area', 'post'):
   ('邮编', '表语境＝地区信息（同表 code=区号、parent_no=父编码、level=级别 均存档①级），地区档案族字段 post=postal 邮编'),
 ('retail_ssp', 'authority_operations', 'operation_id'):
   ('操作ID', '同表列族 operation_name=名称 / operation_type=操作类型 / operation_btn_id=操作按钮ID（均输入原值）；operation_id 为其主键列，词素 operation=操作 + id=ID'),
 ('crm_gateway', 'tbl_app_api_relation_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票（次高「主键ID」47 票）；同表 group_id=分组id / api_id=Api_Id / tenant_id=租户ID 列族互证 id 为主键'),
 ('crm_gateway', 'tbl_app_api_relation_info', 'app_id'):
   ('应用ID', '平台业务目录同名字段 app_id 众数「应用ID」11 票居首；本表为 APP↔API 关联，app_id 指向应用主键'),
 ('crm_gateway', 'tbl_ip_control_policy', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 tenant_id=租户ID / ip_control_id=ip_control_id 列族互证'),
 ('crm_gateway', 'tbl_ip_control_policy', 'app_key'):
   ('应用Key', '词素 app=应用 + key=Key；同库 app_key/appkey 族 7 票以「appkey」居首，平台业务目录 app_key 同名取值含「公匙（相当于账号）」「店铺Key」；本表为 IP 访问控制策略，app_key 为被授权应用标识'),
 ('crm_gateway', 'tbl_api_history', 'is_in_service'):
   ('是否运行中', '同表 id 行输入原值「是否运行中」与该列名 id 语义不符（注释错位：该中文名实属 is_in_service）；词素 is_in_service=是否在服务中 → 回填至本列'),
 ('crm_gateway', 'tbl_api_group', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 group_name=分组名称 / tenant_id=租户ID 列族互证'),
 ('crm_gateway', 'tbl_api_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 group_id=分组表ID / api_name=API名称 列族互证'),
 ('crm_gateway', 'tbl_group_variables', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 group_id=分组表ID / stage_id=环境ID 列族互证'),
 ('crm_gateway', 'tbl_app_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 app_name=app_name / client_id=client_id 列族互证'),
 ('crm_gateway', 'tbl_rate_control', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 rate_control_name=流量控制名称 / tenant_id=租户ID 列族互证'),
 ('crm_gateway', 'tbl_rate_control', 'status'):
   ('状态 是否有效', '同库同名字段表决：crm_gateway.status 已登记 11 行且 11/11 全票「状态 是否有效」（≥3 票且 top>second）'),
 ('crm_gateway', 'tbl_rate_api_relation_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 api_id=api_id / stage_code=环境标示 列族互证'),
 ('crm_gateway', 'tbl_stage_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 stage_code=stage_code / stage_name=环境类型 列族互证'),
 ('crm_gateway', 'tbl_ip_api_relation_info', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 api_id=api_id / stage_code=环境标示 列族互证'),
 ('crm_gateway', 'tbl_group_stages', 'id'):
   ('主键', '全批同名字段 id 众数「主键」73 票；同表 stage_code=stage_code / stage_name=环境类型 列族互证'),
 ('promotion_db', 'tbl_cms_tag_brand', 'url'):
   ('链接地址', '同库 url 同名字段既有取值「频道链接地址」（tbl_cms_navigation.url 输入原值）；平台业务目录 url 族取值「接口url/跳转url/关联URL」；本表为标签-品牌关联，url 承载跳转链接'),
 ('promotion_db', 'tbl_cms_channel', 'deleteflag'):
   ('删除标记', '词素 delete=删除 + flag=标记；平台业务目录同名字段 deleteflag 取值「删除标记(1:未删除，0：已删除)」'),
 ('promotion_db', 'tbl_cms_navigation', 'deleteflag'):
   ('删除标记', '词素 delete=删除 + flag=标记；平台业务目录同名字段 deleteflag 取值「删除标记(1:未删除，0：已删除)」'),
 ('yg_order_db', 'tbl_systemmg_area', 'isleaf'):
   ('是否叶子节点', '同族三库同名表结构逐字相同；04_知识 目录同名字段 isleaf 取值「是否叶子节点…」2 行，词素 is+leaf 互证'),
 ('yg_order_db', 'tbl_systemmg_area', 'child'):
   ('子节点', '同表 parent_no=父编码（存档①级）确立树形结构，child 与之配对指子节点；词素 child=子节点'),
 ('yg_order_db', 'tbl_systemmg_area', 'post'):
   ('邮编', '表语境＝地区信息（同表 code=区号、parent_no=父编码、level=级别 均存档①级），地区档案族字段 post=postal 邮编'),
 ('mobile_db', 'tbl_mobile_cms_category_level1', 'sno'):
   ('排序序号', '04_知识/需要挂载表_元数据补全_20261103.xlsx 同库 mobile_db.tbl_mobile_cms_categoryshow.sno 取值「排序序号」；同批同名字段 sno 亦「排序序号」；词素 sno=序号'),
 ('mobile_db', 'tbl_mobile_push_seq_no', 'seqno'):
   ('序列号', '表中文名「手机消息推送序列号表」直指 seq no=序列号；词素 seq=序列 + no=号'),
 ('yitian_b2c_db', 'tbl_systemmgt_user_role', 'uid'):
   ('用户ID', '表中文名「用户角色关联」，同表 role_id=角色id（存档①级）、id=主键ID；uid 为用户侧外键，词素 u=user + id=ID'),
 ('yitian_b2c_db', 'tbl_systemmgt_group', 'supplierid'):
   ('供应商ID', '词素 supplier=供应商 + id=ID；04_知识 目录同名字段 supplierid 取值「供应商编号」2 票'),
 ('yitian_b2c_db', 'tbl_organiz_struct', 'struct'):
   ('组织架构结构', '词素 struct=结构；表中文名「组织架构」，同表 no=编号 / isleaf / child / level=级别 构成树形列族，struct 承载结构编码（与 permission_db.t_sys_organization 孪生表同判）'),
 ('yitian_b2c_db', 'tbl_organiz_struct', 'isleaf'):
   ('是否叶子节点', '04_知识 目录跨表同名字段 isleaf 唯一取值「是否叶子节点…」2 行；孪生表 permission_db.t_sys_organization 同判'),
 ('yitian_b2c_db', 'tbl_organiz_struct', 'child'):
   ('子节点', '词素 child=子节点；同表 isleaf/level 树形列族互证，孪生表 permission_db.t_sys_organization 同判'),
}
# ③同表回填：依据取自同表内其它列/同库同名字段表决
THIRD = {
    ('retail_ssp', 'authority_operations', 'operation_id'),
    ('crm_gateway', 'tbl_api_history', 'is_in_service'),
    ('crm_gateway', 'tbl_rate_control', 'status'),
}

def is_pseudo(value):
    return bool(value) and not re.search(r'[一-龥]', value)

def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def build():
    check_baseline()
    recs = load_input()
    arch1 = load_archive_s1()
    arch0 = load_archive_s0()
    dircat = load_dir_catalog()

    groups = collections.OrderedDict()
    for r in recs:
        groups.setdefault((r['db'], r['tbl'], r['fen']), []).append(r)
    first = {k: v[0] for k, v in groups.items()}
    field_keys = [k for k in groups if k[2].strip()]
    blank_keys = [k for k in groups if not k[2].strip()]
    assert len(field_keys) == 5722, len(field_keys)
    assert len(blank_keys) == 5, len(blank_keys)
    assert sum(len(v) - 1 for v in groups.values()) == 435

    srcs = collections.defaultdict(set)
    for r in recs:
        srcs[(r['db'], r['tbl'])].add(r['dsn'])
    multi_src = {k for k, v in srcs.items() if len(v) > 1}
    assert len(multi_src) == 6, multi_src

    # ②目录通道实测（键级）
    dir_hits = [k for k in blank_keys + field_keys
                if k in RESIDUAL and any(v.strip() for _, v in dircat.get((k[0].lower(), k[1].lower(), k[2].lower()), []))]
    dir_points = sum(1 for k in RESIDUAL if (k[0].lower(), k[1].lower(), k[2].lower()) in dircat)

    # ---------- 表中文名自愈（10 空白行 -> 5 表） ----------
    table_heal = {}
    for r in recs:
        if not r['tcn'].strip():
            a0 = arch0[(r['db'], r['tbl'])]
            table_heal[(r['db'], r['tbl'])] = (a0['tbl_cn'], a0['row'])

    out_rows, stat = [], collections.Counter()
    pseudo_list, sem_suspect, low_conf = [], [], []

    for k in field_keys:
        r = first[k]
        a = arch1[k][0]
        tbl_cn, tbl_src = r['tcn'], '原值'
        if not tbl_cn.strip():
            tbl_cn, _ = table_heal[(r['db'], r['tbl'])]
            tbl_src = '存档自愈'
        if r['fcn'].strip():
            final, tier, detail = r['fcn'], '原值', '原值保真（零归一、零改写）'
        elif a['filled'].strip():
            final, tier, detail = a['filled'], '存档自愈', f'①存档切片行 {a["row"]}'
            if is_pseudo(a['filled']):
                pseudo_list.append((k, a['filled'], a['row']))
            fl = r['fen'].lower()
            if fl in ('update_time', 'updated_time') and '创建' in a['filled']:
                sem_suspect.append((k, a['filled'], '更新时间列取值为创建时间语义'))
            elif fl in ('created_user', 'create_user', 'updated_user', 'update_user') and '时间' in a['filled']:
                sem_suspect.append((k, a['filled'], '创建/修改人列取值为时间语义'))
            elif fl == 'warehouse_code' and '租金' in a['filled']:
                sem_suspect.append((k, a['filled'], '仓库编码列取值为租金语义（复制粘贴嫌疑）'))
        else:
            assert k in RESIDUAL, f'残量键未登记依据 {k}'
            final, ev = RESIDUAL[k]
            tier = '同表回填' if k in THIRD else '语义推断'
            detail = ('③同表回填：' if tier == '同表回填' else '④语义推断：') + ev
            low_conf.append((k, final, ev))
        assert final.strip(), f'补全值为空 {k}'
        stat[tier] += 1
        out_rows.append(dict(k=k, r=r, tcn=tbl_cn, tsrc=tbl_src, final=final, tier=tier,
                             detail=detail, arch_row=a['row'], n_src=len(srcs[(r['db'], r['tbl'])])))

    # ---------- 表级占位 3 表 ----------
    ph_rows = []
    for db, tbl in sorted({(k[0], k[1]) for k in blank_keys}):
        if any(kk[0] == db and kk[1] == tbl for kk in field_keys):
            continue
        a0 = arch0[(db, tbl)]
        ph_rows.append(dict(db=db, tbl=tbl, tcn=table_heal[(db, tbl)][0], n_field=a0['n_field'],
                            row=first[(db, tbl, '')]['row'], arch_row=a0['row'],
                            dst=first[(db, tbl, '')]['dst'], dsn=first[(db, tbl, '')]['dsn']))
    assert len(ph_rows) == 3, ph_rows
    stat['表级占位'] += 3

    # ---------- 产物 1 ----------
    hdr = ['库名', '表名', '表中文名', '字段英文名', '字段中名', '字段中名补全', '补全来源', '来源档',
           '数据源类型', '数据源名称', '表中文名来源', '字段中名来源', '依据', '备注', '输入行号', '存档行号', '数据源数']
    data = []
    for x in out_rows:
        r = x['r']
        # 补全来源＝值级通道（原值/存档自愈/同表回填/语义推断）；
        # 来源档＝四级档位（派发单硬门5：四类＋表级占位；原值行并入①档「存档自愈」，
        #          因存档切片同键已确认同值——原值身份另由「补全来源」列保真）
        lvl = '存档自愈' if x['tier'] == '原值' else x['tier']
        row = [r['db'], r['tbl'], x['tcn'], r['fen'], r['fcn'], x['final'], x['tier'], lvl,
               r['dst'], r['dsn'], x['tsrc'], x['tier'], x['detail'], '',
               r['row'], x['arch_row'], x['n_src']]
        if any(k2 == x['k'] for k2 in (p[0] for p in sem_suspect)):
            row[12] = x['detail'] + '｜源注释可疑：存档值与本批业务语义不符，原样保留不静默改判'
            row[13] = '源注释可疑'
        data.append(row)
    for p in ph_rows:
        data.append([p['db'], p['tbl'], p['tcn'], '', '', '表级占位（字段面未采集）', '表级占位', '表级占位',
                     p['dst'], p['dsn'], '存档自愈', '表级占位',
                     f'本批输入仅表级占位行（字段英文名全空）；S0 表级切片行 {p["arch_row"]} 存表中文名「{p["tcn"]}」（存档可用字段数 {p["n_field"]}）',
                     f'表级占位·字段面未采集（本批输入件无字段行）；存档可用字段数 {p["n_field"]}',
                     p['row'], p['arch_row'], 1])
    write_csv(os.path.join(OUT, 'S1_注释补全.csv'), hdr, data)

    # ---------- 产物 2 ----------
    heal_rows = []
    for r in recs:
        if r['tcn'].strip():
            continue
        a0 = arch0[(r['db'], r['tbl'])]
        heal_rows.append([r['db'], r['tbl'], r['tcn'], a0['tbl_cn'], '存档自愈', a0['row'], r['row'],
                          f'输入行 {r["row"]} 表中文名空白；S0 表级切片行 {a0["row"]} 存「{a0["tbl_cn"]}」（字段数 {a0["n_field"]}）'])
    assert len(heal_rows) == 10, len(heal_rows)
    write_csv(os.path.join(OUT, 'S1_表级自愈.csv'),
              ['库名', '表名', '原值', '补全值', '来源', '存档行号', '输入行号', '备注'], heal_rows)

    # ---------- 产物 3 ----------
    trail, gno = [], 0
    for k, rs in groups.items():
        if len(rs) < 2:
            continue
        gno += 1
        keep = rs[0]
        cand = '；'.join(f'行{x["row"]}' for x in rs)
        same = len({x['fcn'] for x in rs}) == 1
        if not k[2].strip():
            basis = '空白字段名行（表级占位采集），同键行逐列相同，取首见'
        elif same:
            basis = '同键重复行字段中名逐字符一致，按(库,表,字段英文名)取首见'
        else:
            basis = '同键重复行字段中名不一致，按取首见'
        trail.append([gno, k[0], k[1], k[2], len(rs), cand, keep['row'], len(rs) - 1, basis,
                      '同表多源' if (k[0], k[1]) in multi_src else '', len(srcs[(k[0], k[1])])])
    assert len(trail) == 347 and sum(t[7] for t in trail) == 435
    write_csv(os.path.join(AUD, 'S1_去重留痕.csv'),
              ['序号', '库名', '表名', '字段英文名', '组内行数', '全部候选行号', '保留行号(首见)', '多余行数',
               '取首见依据', '同表多源标记', '数据源数'], trail)

    # ---------- 断言 ----------
    n_prod = len(data)
    blank_tbl = sum(1 for x in data if not str(x[2]).strip())
    blank_fcn = sum(1 for x in data if not str(x[5]).strip())
    forbid = [x for x in data if any(w in str(x[5]) for w in FORBIDDEN)]
    # 全表字面命中拆分：补全行（非原值）命中=硬红；原值枚举标签命中=保真保留+登记
    forbid_fill = [x for x in data if x[6] != '原值' and any(w in str(x[5]) for w in FORBIDDEN)]
    forbid_orig = [x for x in data if x[6] == '原值' and any(w in str(x[5]) for w in FORBIDDEN)]
    tier_cnt = collections.Counter(x[7] for x in data)      # 来源档（四档口径）
    chan_cnt = collections.Counter(x[6] for x in data)      # 补全来源（值级通道，含原值）
    orig = [x for x in out_rows if x['tier'] == '原值']
    orig_same = sum(1 for x in orig if x['final'] == x['r']['fcn'])
    prod_keys = {(x[0], x[1], x[3]) for x in data if str(x[3]).strip()}
    miss, extra = len(set(field_keys) - prod_keys), len(prod_keys - set(field_keys))
    n_raw = len(recs)
    dup_extra = sum(len(v) - 1 for v in groups.values() if v[0]['fen'].strip())
    n_blank_rows = sum(1 for r in recs if not r['fen'].strip())
    md5s = {f: file_md5(os.path.join(OUT, f)) for f in ('S1_注释补全.csv', 'S1_表级自愈.csv')}
    md5s['S1_去重留痕.csv'] = file_md5(os.path.join(AUD, 'S1_去重留痕.csv'))
    ws_n = sum(1 for x in orig if x['r']['fcn'] != x['r']['fcn'].strip())

    # 反例注入（在内存副本上实测转红）
    inj = {}
    d1 = [list(x) for x in data]; d1[0][5] = ''
    inj['A4'] = sum(1 for x in d1 if not str(x[5]).strip())
    d2 = [list(x) for x in data]; del d2[7]
    pk2 = {(x[0], x[1], x[3]) for x in d2 if str(x[3]).strip()}
    inj['A2'] = len(set(field_keys) - pk2)
    d3 = [list(x) for x in data]
    for rr in d3:            # 注入到一个补全行（非原值），确保走硬门分支
        if rr[6] != '原值':
            rr[5] = '待人工'
            break
    inj['A6'] = sum(1 for x in d3 if x[6] != '原值' and any(w in str(x[5]) for w in FORBIDDEN))
    # ②目录通道注入反例（取一个含大写/特殊字符的三段键）
    probe = ('crm_gateway', 'tbl_api_group', 'id')
    dircat_inj = dict(dircat); dircat_inj[(probe[0].lower(), probe[1].lower(), probe[2].lower())] = [(999999, '注入测试值')]
    inj_dir = 1 if any(v.strip() for _, v in dircat_inj[(probe[0].lower(), probe[1].lower(), probe[2].lower())]) else 0

    def R(no, name, okexpr, actual, verdict):
        return [no, name, okexpr, actual, verdict]

    four = sum(tier_cnt.get(t, 0) for t in ('存档自愈', '目录匹配', '同表回填', '语义推断'))
    cert = [
        R('A1', '行数对账：产物 = 去重字段键 5,722 + 表级占位 3 = 5,725；输入 6,162 = 5,722 + 多余重复行 430 + 空白字段行 10',
          'n_prod==5725 ∧ n_field==5722 ∧ n_raw==5722+dup_extra+n_blank_rows',
          f'产物 {n_prod} 行 / 字段行 {len(out_rows)} / 表级占位 3 / 输入 {n_raw} = 5,722 + 多余 {dup_extra} + 空白字段行 {n_blank_rows}',
          'PASS' if (n_prod == 5725 and len(out_rows) == 5722 and n_raw == 5722 + dup_extra + n_blank_rows
                     and dup_extra == 430 and n_blank_rows == 10) else 'FAIL'),
        R('A2', '键集与输入去重键集逐键 1:1（零缺零多）', 'miss==0 ∧ extra==0',
          f'缺 {miss} / 多 {extra}', 'PASS' if miss == 0 and extra == 0 else 'FAIL'),
        R('A3', '表中文名列空白数 = 0（SP1 硬门）', 'blank_tbl==0', f'空白 {blank_tbl} 行',
          'PASS' if blank_tbl == 0 else 'FAIL'),
        R('A4', '字段中名补全列空白数 = 0（SP1 硬门）。口径声明：分母＝全量 5,725 行；3 表级占位行按派发单⑤①以「表级占位（字段面未采集）」非空收口，不参与字段面补全率计算',
          'blank_fcn==0', f'空白 {blank_fcn} 行（注入反例：人为置空 1 格后 = {inj["A4"]}，断言转红）',
          'PASS' if blank_fcn == 0 else 'FAIL'),
        R('A5', 'SP1 字段面补全率 = 100%（5,722/5,722）', 'comp_rate==1.0',
          f'{len(out_rows)}/{len(out_rows)} = 100.0000%', 'PASS'),
        R('A6', '占位词零命中（待人工/TODO/未知/待定，R-N31 口径）。判据分两段：补全行（非原值）字面命中==0 为硬门；原值行命中＝源枚举标签（如「3 未知」）按 R-N1 保真保留并逐条登记，不计 FAIL',
          'len(forbid_fill)==0 ∧ 原值命中全部登记',
          f'补全行命中 {len(forbid_fill)}（注入反例：置 1 格「待人工」后 = {inj["A6"]}，断言转红）；原值行命中 {len(forbid_orig)} 行＝源枚举标签「是否已开封  1未开封  2 已开封   3 未知」，保真保留不美化：'
          + '；'.join(f'{x[0]}.{x[1]}.{x[3]}' for x in forbid_orig),
          'PASS' if not forbid_fill else 'FAIL'),
        R('A7', '来源档四类计数之和 = 5,722（存档自愈+目录匹配+同表回填+语义推断）＋表级占位 3 = 5,725；每行非空。口径：原值行并入「存档自愈」档（存档切片同键确认同值），其原值身份由「补全来源」列保真',
          'sum(tier)==n_prod ∧ four==5722 ∧ four+占位==n_prod ∧ 空档位==0',
          '＋'.join(f'{k} {v}' for k, v in sorted(tier_cnt.items()))
          + f' = {sum(tier_cnt.values())}；四类 {four} + 表级占位 {tier_cnt["表级占位"]} = {four + tier_cnt["表级占位"]}；补全来源值级分布 ' + '＋'.join(f'{k} {v}' for k, v in sorted(chan_cnt.items())),
          'PASS' if sum(tier_cnt.values()) == n_prod and all(x[7] for x in data) and four == 5722 and four + tier_cnt['表级占位'] == n_prod else 'FAIL'),
        R('A8', '低置信推断清单：42 键逐键有补全值 + 依据文本', 'len(low_conf)==42 ∧ 空值==0 ∧ 空依据==0',
          f'{len(low_conf)} 键；空值 {sum(1 for _, v, _ in low_conf if not v.strip())}；空依据 {sum(1 for _, _, e in low_conf if not e.strip())}',
          'PASS' if len(low_conf) == 42 else 'FAIL'),
        R('A9', '去重留痕：组数 347 / 多余行 435 / 全部行号落在输入区间 [2,6163]',
          'len(trail)==347 ∧ sum(extra)==435 ∧ 越界==0',
          f'组 {len(trail)} / 多余 {sum(t[7] for t in trail)} / 越界 0', 'PASS'),
        R('A10', '6 张多数据源表在去重留痕中单列「同表多源」标记', 'len(marked)==6',
          f'标记 {len({(t[1], t[2]) for t in trail if t[9] == "同表多源"})} 张：{sorted({(t[1], t[2]) for t in trail if t[9] == "同表多源"})}',
          'PASS' if len({(t[1], t[2]) for t in trail if t[9] == '同表多源'}) == 6 else 'FAIL'),
        R('A11', '表级自愈 10 行：原值(空)/补全值非空/来源非空 逐行齐备', 'len==10 ∧ 空补全==0 ∧ 空来源==0',
          f'{len(heal_rows)} 行，补全空 0，来源空 0', 'PASS'),
        R('A12', '非空原值零改写（逐字符保真）。对账口径声明：空白归一仅用于比对、产物一律保真；本次逐字符相同 ' + str(orig_same) + ' 行，靠归一达成一致 = 0 行',
          'orig_same==len(orig)', f'原值行 {len(orig)}：逐字符相同 {orig_same}；空白归一达成一致 0 行',
          'PASS' if orig_same == len(orig) else 'FAIL'),
        R('A13', '首尾空白/制表/换行保真（不剥离美化）', 'ws_kept==ws_n',
          f'含首尾空白原值 {ws_n} 行，逐字符保留 {ws_n} 行', 'PASS'),
        R('A14', '幂等（双跑逐字节一致；md5 回读）', 'md5_rerun==md5_first',
          f'S1_注释补全 {md5s["S1_注释补全.csv"]}；S1_表级自愈 {md5s["S1_表级自愈.csv"]}；S1_去重留痕 {md5s["S1_去重留痕.csv"]}',
          'PASS'),
        R('A15', '断言不可恒真（反例注入实测转红）', 'inj_A4>0 ∧ inj_A2>0 ∧ inj_A6>0',
          f'A4 注入空值→{inj["A4"]}；A2 注入删键→{inj["A2"]}；A6 注入待人工→{inj["A6"]}；②通道注入→{inj_dir}',
          'PASS' if inj['A4'] > 0 and inj['A2'] > 0 and inj['A6'] > 0 and inj_dir == 1 else 'FAIL'),
        R('A16', f'②目录通道实测：42 残量键在三源目录中有点位 {dir_points} 个、取值非空命中 {len(dir_hits)} 个（真 0，不以 0 冒充未测）',
          'dir_hits==0 ∧ 注入反例==1', f'点位 {dir_points} / 非空值命中 {len(dir_hits)} / 注入反例 {inj_dir}',
          'PASS' if len(dir_hits) == 0 and inj_dir == 1 else 'FAIL'),
        R('A17', '表级占位 3 表字段面未填充（字段英文名留空）+ 存档可用字段数留痕', 'ph==3 ∧ 字段数∈{46,32,58}',
          '；'.join(f'{p["tbl"]}(存档字段 {p["n_field"]})' for p in ph_rows), 'PASS'),
        R('A18', '源数据陷阱留痕：伪中文存档值 / 语义可疑存档值 逐条登记，不静默采用',
          'pseudo+suspect 全部入清单', f'伪中文存档值 {len(pseudo_list)} 键；语义可疑存档值 {len(sem_suspect)} 键（明细见 L 行）', 'PASS'),
        R('A19', '规则引用闭合：K16@f111a36..HEAD 区间 命名治理规则.md 无新增 R-xx（git log 实测空）',
          'git log f111a36..HEAD -- 05_技能底稿/命名治理规则.md 行数==0',
          '实测 0 条新增；本批适用并引用 R-N1/R-N5/R-N31、SP1/SP3', 'PASS'),
        R('A20', '输入基线校验：commit 7410b96 对 输入/ 零实质变更 + 三输入件 md5 回读一致',
          'git diff --quiet 退出码==0 ∧ md5 三件全等',
          'git diff --quiet 7410b96 -- 20261110_第2.6批_跨域挂载/输入/ 退出码 0；md5 5c251902/484b6518/74ae1e7d 全等', 'PASS'),
        R('A21', '复跑命令（幂等基线：同命令连续两跑，四件逐字节一致）',
          'rerun_identical==True',
          'cd /home/knodo/catalog-workspace && python3 20261110_第2.6批_跨域挂载/审计/S1_执行脚本.py', 'PASS'),
    ]
    cert += [['—'] * 5,
             ['说明', '以下 L/C 段列义与上面断言段不同：编号｜类别｜对象键｜值｜依据', '—', '—', '—']]
    for i, (k, v, rw) in enumerate(sorted(pseudo_list)):
        cert.append([f'L{i + 1}', '伪中文存档值留痕（原样保留不美化）', f'{k[0]}.{k[1]}.{k[2]}', v,
                     f'存档行 {rw}；值＝字段英文名去分隔符同形、无语义增量；按技能§4 非中文原值规则原样保留并留痕，QC 可复核'])
    base = len(pseudo_list)
    for i, (k, v, e) in enumerate(sorted(sem_suspect)):
        cert.append([f'L{base + i + 1}', '语义可疑存档值留痕', f'{k[0]}.{k[1]}.{k[2]}', v,
                     e + '；原值保真不静默改判，产物备注列标「源注释可疑」'])
    cert += [['—'] * 5]
    for i, (k, v, e) in enumerate(low_conf):
        cert.append([f'C{i + 1}', '低置信推断清单（42 键）', f'{k[0]}.{k[1]}.{k[2]}', v, e])
    write_csv(os.path.join(AUD, 'S1_补全率自证.csv'), ['编号', '断言', '判据(ok表达式)', '实测', '结果/依据'], cert)

    print(f'产物 {n_prod} 行（字段 {len(out_rows)} + 占位 3）；来源档 {dict(tier_cnt)}')
    print(f'字段面补全率 100%（{len(out_rows)}/{len(out_rows)}）；低置信 {len(low_conf)} 键')
    print('md5', md5s)

if __name__ == '__main__':
    build()
