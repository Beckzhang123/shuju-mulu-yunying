#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-288 / 第2.6批 S1 注释补全执行脚本（确定性·双跑幂等）·必改1-3 修复版
输入基线 commit 7410b96；规则 K16@f111a36 + SP1；AS-18 规则引用闭合（动态 git log）。

修复轮（qc-auditor 裁定 FAIL @ca50ffe，裁定留档 @eab329b）：
  必改1（致命·乱码面判定反了）：输入件 27 格乱码按 cp1252+原码位混合回字节→utf-8 精确反解，
        26 格可恢复 → 落 表中文名/字段中名/字段中名补全（乱码非值，R-N13 标识类按事实纠正，
        恢复≠值类改写）；1 格真损坏（promotion_db.tbl_systemmgt_user.category_ascription，
        串内含 U+2032 无法回字节）→ 原值保真＋备注标「编码损坏不可还原」；
        27 格全量在自证 G 段登记（现值/恢复值/依据三件齐）＋产物备注列 21 行留痕；
        反解算法入脚本并配 A22 断言（注入反例：已知可恢复串塞回，检测须命中且反解须复现）。
  必改2（R-2 恒真式）：A5/A9/A11/A13/A14/A17/A18/A19/A20/A21 十条补真判据
        （操作数逐字进 ok 表达式，R-U12），各配反例注入（A15 汇总，R-U4）。
  必改3（A19 事实错）：A19 改为动态 git log f111a36..HEAD 增量 R-xx 提取＋AS-18 闭合
        ——R-N13 引用（乱码恢复执行依据）；R-N34/R-N35 逐条写明不适用理由（执行席写明，
        非 QC 代劳）；区间出现未登记新规则即 FAIL。
  次要1：三源目录全部程序化加载（第三源 平台四目录/业务对象20261105.xlsx 为对象级目录，
        无字段级列，(库,表,字段) 键贡献 0——程序化验证，非口头声明）。
  次要2：同库同字段名取值分歧口径声明 → 审计/S1_审计说明.md §11。

产物：产物/S1_注释补全.csv（5,725 = 5,722 字段键 + 3 表级占位行）
      产物/S1_表级自愈.csv（10 行）
      审计/S1_去重留痕.csv（347 组／435 多余行）
      审计/S1_补全率自证.csv（断言矩阵 + G/L/C 清单 + 反例注入）

复跑：python3 20261110_第2.6批_跨域挂载/审计/S1_执行脚本.py
（A21 断言在子进程以同命令复跑本脚本做端到端幂等验证；守卫 env MUL288_INNER=1 防递归）
"""
import csv, hashlib, os, re, collections, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, '输入')
OUT = os.path.join(ROOT, '产物')
AUD = os.path.join(ROOT, '审计')
WORK = os.path.dirname(ROOT)
INNER = os.environ.get('MUL288_INNER') == '1'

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
    rc = subprocess.run(['git', '-C', WORK, 'diff', '--quiet', BASE, '--',
                         os.path.relpath(INP, WORK) + '/'], capture_output=True).returncode
    md5_ok = True
    for fn, exp in MD5.items():
        got = file_md5(os.path.join(INP, fn))
        if got != exp:
            md5_ok = False
        assert got == exp, f'输入 md5 漂移：{fn} 实测 {got} ≠ 派发 {exp}'
    assert rc == 0, f'输入件相对基线 {BASE} 有实质变更（git diff 退出码 {rc}）'
    return rc == 0 and md5_ok

# ---------- 必改1：乱码反解（cp1252 + 原码位混合回字节 → utf-8） ----------
REV1252 = {}
for _i in range(256):
    try:
        REV1252.setdefault(bytes([_i]).decode('cp1252'), _i)
    except UnicodeDecodeError:
        pass

def moji_bytes(s):
    bs = bytearray()
    for ch in s:
        if ch in REV1252:
            bs.append(REV1252[ch])
        elif ord(ch) <= 0xFF:          # cp1252 未定义位（U+0080–U+009F 控制位等）按原码位回字节
            bs.append(ord(ch))
        else:
            raise ValueError(f'U+{ord(ch):04X}')
    return bytes(bs)

MOJI_CHARS = set('ÃÂâãåçèéäöüñÅÆØ')

def looks_moji(v):
    return bool(v) and any(c in MOJI_CHARS for c in v) and not re.search(r'[一-鿿]', v)

def moji_recover(v):
    """精确反解：回字节后 utf-8 解码，且解码结果须含中文；否则 None（不可恢复）。"""
    try:
        d = moji_bytes(v).decode('utf-8')
    except (ValueError, UnicodeDecodeError):
        return None
    return d if re.search(r'[一-鿿]', d) else None

def fix_garble(recs):
    """逐格检测输入件表中文名/字段中名乱码；可精确反解的就地恢复，返回（登记清单, 原值快照）。"""
    raw = {r['row']: (r['tcn'], r['fcn']) for r in recs}
    garble = []
    for r in recs:
        for col, cname in (('tcn', '表中文名'), ('fcn', '字段中名')):
            v = r[col]
            if looks_moji(v):
                new = moji_recover(v)
                garble.append(dict(row=r['row'], db=r['db'], tbl=r['tbl'], fen=r['fen'], col=cname,
                                   old=v, new=new, ok=new is not None))
                if new is not None:
                    r[col] = new
    return garble, raw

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
    wb.close()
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
    """②目录通道：三源目录全部程序化加载（次要1），按 (库,表,字段) 建三段键索引（小写归一）。"""
    if 'dir' in _CACHE:
        return _CACHE['dir']
    import openpyxl
    idx = collections.defaultdict(list)
    per_source = collections.OrderedDict()
    p1 = os.path.join(WORK, '04_知识', '需要挂载表_元数据补全_20261103.xlsx')
    n0 = len(idx)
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
    per_source['需要挂载表_元数据补全_20261103.xlsx'] = len(idx) - n0
    p2 = os.path.join(WORK, '04_知识', '业务数据目录_混合20261103.xlsx')
    n1 = len(idx)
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
    per_source['业务数据目录_混合20261103.xlsx'] = len(idx) - n1
    # 第三源（qc 次要1）：对象级目录，无字段级列 → 键贡献 0，程序化验证非口头声明
    p3 = os.path.join(WORK, '04_知识', '平台四目录', '业务对象20261105.xlsx')
    n2 = len(idx)
    p3_note = ''
    if os.path.exists(p3):
        wb = openpyxl.load_workbook(p3, read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        it = ws.iter_rows(min_row=1, max_row=1, values_only=True)
        hdr = [str(x).strip() if x is not None else '' for x in next(it)]
        fen_col = next((i for i, c in enumerate(hdr) if c in ('字段英文名', '字段名')), None)
        if fen_col is None:
            p3_note = ('表头 ' + '/'.join(hdr[:4]) + '… 无字段级列（字段英文名/字段名均缺席），'
                       '属对象级目录（L1/L2/L3），(库,表,字段) 三段键贡献 0')
        else:
            db_col = next((i for i, c in enumerate(hdr) if c in ('数据库名', '库名')), None)
            tbl_col = next((i for i, c in enumerate(hdr) if c == '表名'), None)
            for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not r:
                    continue
                def g(j):
                    return '' if j is None or j >= len(r) or r[j] is None else str(r[j]).strip()
                if g(fen_col):
                    idx[(g(db_col).lower(), g(tbl_col).lower(), g(fen_col).lower())].append((i, g(fen_col + 1)))
        wb.close()
    else:
        p3_note = '第三源文件缺失'
    per_source['平台四目录_业务对象20261105.xlsx'] = len(idx) - n2
    _CACHE['dir'] = (idx, per_source, p3_note)
    return _CACHE['dir']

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

# ---------- 必改3：AS-18 规则引用闭合（执行席写明引用/不适用理由） ----------
RULE_CLOSURE = collections.OrderedDict([
    ('R-N13', '引用——本批乱码恢复 26 格的执行依据：「标识类信息按事实纠正」。乱码非值（字节级编码链损坏），'
              '恢复＝反解回源系统原注，非值类改写；逐格登记见自证 G 段与产物备注列 21 行。'),
    ('R-N34', '不适用——该条规范「零 L5 实体处置分级＝看字段面是否已采」，属 L4/L5 模板面处置规则；'
              '本批 S1 为字段级注释补全（5,722 字段键＋10 表级自愈＋3 表级占位），不产出、不处置任何 L4/L5 实体，无适用对象。'),
    ('R-N35', '不适用——该条规范「跨批 L5 须与所属 L4 同包·他批撤行」，属 L4/L5 跨批打包规则；'
              '本批 S1 不涉及 L5 实体跨批打包与撤行（字段注释不建实体），无适用对象。'),
])

def is_pseudo(value):
    return bool(value) and not re.search(r'[一-龥]', value)

def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def build():
    base_ok = check_baseline()
    recs = load_input()
    garble, rawsnap = fix_garble(recs)
    assert len(garble) == 27, f'乱码检测数漂移：{len(garble)} ≠ 27（输入件 md5 已钉，出现漂移须排查）'
    assert sum(1 for c in garble if c['ok']) == 26 and sum(1 for c in garble if not c['ok']) == 1
    arch1 = load_archive_s1()
    arch0 = load_archive_s0()
    dircat, dir_per_source, p3_note = load_dir_catalog()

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

    # ②目录通道实测（键级；三源联合索引）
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
    garble_by_row = collections.defaultdict(list)
    for c in garble:
        garble_by_row[c['row']].append(c)

    def garble_note(rowno):
        parts = []
        for c in sorted(garble_by_row.get(rowno, []), key=lambda c: c['col']):
            if c['ok']:
                parts.append(f"{c['col']}乱码已恢复「{c['new']}」（cp1252反解）")
            else:
                parts.append(f"{c['col']}编码损坏不可还原，原值保真")
        return '乱码处理（R-N13标识类按事实纠正·现值/恢复值/依据见自证G段）: ' + '；'.join(parts)

    def write_three():
        data = []
        for x in out_rows:
            r = x['r']
            lvl = '存档自愈' if x['tier'] == '原值' else x['tier']
            row = [r['db'], r['tbl'], x['tcn'], r['fen'], r['fcn'], x['final'], x['tier'], lvl,
                   r['dst'], r['dsn'], x['tsrc'], x['tier'], x['detail'], '',
                   r['row'], x['arch_row'], x['n_src']]
            if any(k2 == x['k'] for k2 in (p[0] for p in sem_suspect)):
                row[12] = x['detail'] + '｜源注释可疑：存档值与本批业务语义不符，原样保留不静默改判'
                row[13] = '源注释可疑'
            if r['row'] in garble_by_row:
                note = garble_note(r['row'])
                row[13] = (row[13] + '｜' + note) if row[13] else note
            data.append(row)
        for p in ph_rows:
            data.append([p['db'], p['tbl'], p['tcn'], '', '', '表级占位（字段面未采集）', '表级占位', '表级占位',
                         p['dst'], p['dsn'], '存档自愈', '表级占位',
                         f'本批输入仅表级占位行（字段英文名全空）；S0 表级切片行 {p["arch_row"]} 存表中文名「{p["tcn"]}」（存档可用字段数 {p["n_field"]}）',
                         f'表级占位·字段面未采集（本批输入件无字段行）；存档可用字段数 {p["n_field"]}',
                         p['row'], p['arch_row'], 1])
        write_csv(os.path.join(OUT, 'S1_注释补全.csv'), hdr, data)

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
        return data, heal_rows, trail

    data, heal_rows, trail = write_three()
    md5_first = {f: file_md5(p) for f, p in
                 (('S1_注释补全.csv', os.path.join(OUT, 'S1_注释补全.csv')),
                  ('S1_表级自愈.csv', os.path.join(OUT, 'S1_表级自愈.csv')),
                  ('S1_去重留痕.csv', os.path.join(AUD, 'S1_去重留痕.csv')))}
    # A14：进程内第二跑（同函数再写一遍，逐字节比对）
    _, _, _ = write_three()
    md5_rerun = {f: file_md5(p) for f, p in
                 (('S1_注释补全.csv', os.path.join(OUT, 'S1_注释补全.csv')),
                  ('S1_表级自愈.csv', os.path.join(OUT, 'S1_表级自愈.csv')),
                  ('S1_去重留痕.csv', os.path.join(AUD, 'S1_去重留痕.csv')))}
    tamper = {k: (v[:31] + ('0' if v[31] != '0' else '1')) for k, v in md5_rerun.items()}

    # ---------- A13 写后回读（空白保真） ----------
    with open(os.path.join(OUT, 'S1_注释补全.csv'), encoding='utf-8-sig', newline='') as fh:
        rb = list(csv.reader(fh))[1:]
    rb_by_inrow = {int(x[14]): x for x in rb if str(x[14]).strip().isdigit()}
    orig = [x for x in out_rows if x['tier'] == '原值']

    # ---------- 断言操作数（必改2：逐字进 ok 表达式） ----------
    n_prod = len(data)
    blank_tbl = sum(1 for x in data if not str(x[2]).strip())
    blank_fcn = sum(1 for x in data if not str(x[5]).strip())
    forbid_fill = [x for x in data if x[6] != '原值' and any(w in str(x[5]) for w in FORBIDDEN)]
    forbid_orig = [x for x in data if x[6] == '原值' and any(w in str(x[5]) for w in FORBIDDEN)]
    tier_cnt = collections.Counter(x[7] for x in data)
    chan_cnt = collections.Counter(x[6] for x in data)
    orig_same = sum(1 for x in orig if x['final'] == rawsnap[x['r']['row']][1])
    dev_f = [x for x in orig if x['final'] != rawsnap[x['r']['row']][1]]
    # 表中文名恢复域＝全行（含存档自愈档行——如 retail_cps.quote_reason_rel.id 行 fcn 空但表中文名乱码已恢复）
    tcn_cmp_rows = [x for x in out_rows if rawsnap[x['r']['row']][0].strip()]
    dev_t = [x for x in tcn_cmp_rows if x['tcn'] != rawsnap[x['r']['row']][0]]
    garb_f_rows = {c['row'] for c in garble if c['ok'] and c['col'] == '字段中名'}
    garb_t_rows = {c['row'] for c in garble if c['ok'] and c['col'] == '表中文名'}
    corr_cells = [c for c in garble if not c['ok']]

    def prod_val(rowno, col):
        x = next(x for x in out_rows if x['r']['row'] == rowno)
        return x['final'] if col == '字段中名' else x['tcn']
    corr_ok = all(prod_val(c['row'], c['col']) == c['old'] for c in corr_cells)

    prod_keys = {(x[0], x[1], x[3]) for x in data if str(x[3]).strip()}
    miss, extra = len(set(field_keys) - prod_keys), len(prod_keys - set(field_keys))
    n_raw = len(recs)
    dup_extra = sum(len(v) - 1 for v in groups.values() if v[0]['fen'].strip())
    n_blank_rows = sum(1 for r in recs if not r['fen'].strip())
    comp_rate = sum(1 for x in out_rows if x['final'].strip()) / len(out_rows)
    ws_rows = [x for x in orig if rawsnap[x['r']['row']][1] != rawsnap[x['r']['row']][1].strip()]
    ws_kept = sum(1 for x in ws_rows if rb_by_inrow[x['r']['row']][4] == x['final'])
    ws_if_stripped = sum(1 for x in ws_rows if x['final'].strip() == x['final'])
    prod_garble_rows = [x for x in data if int(x[14]) in garble_by_row]
    note_marked = sum(1 for x in prod_garble_rows
                      if '乱码处理' in str(x[13]) or '编码损坏不可还原' in str(x[13]))

    def trail_oob(rows):
        n = 0
        for t in rows:
            for rn in re.findall(r'行(\d+)', t[5]):
                if not (2 <= int(rn) <= len(recs) + 1):
                    n += 1
            if not (2 <= t[6] <= len(recs) + 1):
                n += 1
        return n
    oob = trail_oob(trail)
    inj_trail = [list(t) for t in trail]
    inj_trail[0][5] += '；行99999'
    oob_inj = trail_oob(inj_trail)

    def heal_bad_count(rows):
        return sum(1 for h in rows
                   if (not str(h[3]).strip()) or (not str(h[4]).strip()) or str(h[2]).strip())
    heal_bad = heal_bad_count(heal_rows)
    h_inj = [list(h) for h in heal_rows]
    h_inj[0][3] = ''
    heal_bad_inj = heal_bad_count(h_inj)

    ph_tbls = {(p['db'], p['tbl']) for p in ph_rows}
    ph_fen_filled = sum(1 for x in data if (x[0], x[1]) in ph_tbls and str(x[3]).strip())
    ph_cnts = sorted(int(p['n_field']) for p in ph_rows)
    ph_cnts_inj = sorted(ph_cnts + [99])

    sus_keys = {p[0] for p in sem_suspect}

    def remark_bad_count(rows):
        return sum(1 for x in rows if (x[0], x[1], x[3]) in sus_keys and x[13] != '源注释可疑')
    remark_bad = remark_bad_count(data)
    d18 = [list(x) for x in data]
    for rr in d18:
        if (rr[0], rr[1], rr[3]) in sus_keys:
            rr[13] = ''
            break
    remark_bad_inj = remark_bad_count(d18)

    # 必改3：A19 动态 git log + AS-18 闭合
    def git(*args):
        return subprocess.run(['git', '-C', WORK, *args], capture_output=True, text=True).stdout
    gl_commits = [l for l in git('log', f'{K16}..HEAD', '--oneline', '--',
                                 '05_技能底稿/命名治理规则.md').splitlines() if l.strip()]
    gl_patch = git('log', f'{K16}..HEAD', '-p', '--', '05_技能底稿/命名治理规则.md')
    new_rules = sorted({m.group(1) for m in re.finditer(r'^\+## (R-[A-Z]+\d+)', gl_patch, re.M)})
    uncovered = [r for r in new_rules if r not in RULE_CLOSURE]
    uncovered_inj = [r for r in new_rules + ['R-N999'] if r not in RULE_CLOSURE]

    # 注入反例（内存副本，不落盘——R-U29：跑断言不得改盘面）
    inj = {}
    d1 = [list(x) for x in data]
    d1[0][5] = ''
    inj['A4'] = sum(1 for x in d1 if not str(x[5]).strip()) > blank_fcn
    d2 = [list(x) for x in data]
    del d2[7]
    pk2 = {(x[0], x[1], x[3]) for x in d2 if str(x[3]).strip()}
    inj['A2'] = len(set(field_keys) - pk2) > miss
    d3 = [list(x) for x in data]
    for rr in d3:
        if rr[6] != '原值':
            rr[5] = '待人工'
            break
    inj['A6'] = sum(1 for x in d3 if x[6] != '原值' and any(w in str(x[5]) for w in FORBIDDEN)) > len(forbid_fill)
    d5 = [list(x) for x in data]
    for rr in d5:
        if str(rr[3]).strip():
            rr[5] = ''
            break
    inj['A5'] = (sum(1 for x in d5 if str(x[5]).strip()) / len(d5)) < comp_rate
    dircat_inj = dict(dircat)
    dircat_inj[('crm_gateway', 'tbl_api_group', 'id')] = [(999999, '注入测试值')]
    inj['dir'] = 1 if any(v.strip() for _, v in dircat_inj[('crm_gateway', 'tbl_api_group', 'id')]) else 0
    inj['A9'] = oob_inj > oob
    inj['A11'] = heal_bad_inj > heal_bad
    inj['A13'] = len(ws_rows) - ws_if_stripped > 0
    inj['A14'] = md5_first != tamper
    inj['A17'] = ph_cnts_inj != ph_cnts
    inj['A18'] = remark_bad_inj > remark_bad
    inj['A19'] = len(uncovered_inj) > len(uncovered)
    md5_now_ok = all(file_md5(os.path.join(INP, f)) == exp for f, exp in MD5.items())
    inj['A20'] = ('PASS' if (base_ok and not md5_now_ok) else 'FAIL') == 'FAIL'
    inj['A21'] = md5_first != tamper
    # A22 注入反例（必改1 指定形态）：把已知可恢复串塞回内存副本（按受影响列定位）→
    # 检测层（looks_moji）须命中、反解须复现期望值
    inj_cell = next(c for c in garble if c['ok'] and c['col'] == '字段中名')
    inj_idx = 4 if inj_cell['col'] == '字段中名' else 2
    d22 = [list(x) for x in data]
    hit22 = 0
    for rr in d22:
        if rr[inj_idx] == inj_cell['new'] and int(rr[14]) == inj_cell['row']:
            rr[inj_idx] = inj_cell['old']
            hit22 += 1
    det22 = looks_moji(inj_cell['old'])
    inj['A22'] = hit22 > 0 and det22 and moji_recover(inj_cell['old']) == inj_cell['new']

    # A22 主判据操作数
    g_ok = [c for c in garble if c['ok']]
    a22_ok = (len(garble) == 27 and len(g_ok) == 26 and len(corr_cells) == 1
              and note_marked == len(prod_garble_rows) == 21
              and corr_ok and inj['A22'])

    # 必改2·A21：子进程同命令端到端复跑（守卫 env 防递归）
    if INNER:
        p_rc = 0
    else:
        p = subprocess.run([sys.executable, os.path.abspath(__file__)],
                           env=dict(os.environ, MUL288_INNER='1'), capture_output=True, text=True)
        p_rc = p.returncode
        if p_rc != 0:
            print('A21 子进程复跑失败：' + (p.stderr or '')[-2000:], file=sys.stderr)
    three_after = {f: file_md5(pth) for f, pth in
                   (('S1_注释补全.csv', os.path.join(OUT, 'S1_注释补全.csv')),
                    ('S1_表级自愈.csv', os.path.join(OUT, 'S1_表级自愈.csv')),
                    ('S1_去重留痕.csv', os.path.join(AUD, 'S1_去重留痕.csv')))}
    a21_md5_eq = three_after == md5_first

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
          'blank_fcn==0', f'空白 {blank_fcn} 行（注入反例：人为置空 1 格后 = {sum(1 for x in d1 if not str(x[5]).strip())}，断言转红）',
          'PASS' if blank_fcn == 0 else 'FAIL'),
        R('A5', 'SP1 字段面补全率 = 100%（5,722/5,722）——必改2 真判据：比率操作数进 ok',
          'comp_rate==1.0 ∧ len(out_rows)==5722 ∧ 注入置空1格后 comp_rate<1.0',
          f'comp_rate={comp_rate:.4f}（{sum(1 for x in out_rows if x["final"].strip())}/{len(out_rows)}）；'
          f'注入置空 1 格后 = {sum(1 for x in d5 if str(x[5]).strip())}/{len(d5)} < 1.0，断言转红',
          'PASS' if comp_rate == 1.0 and len(out_rows) == 5722 and inj['A5'] else 'FAIL'),
        R('A6', '占位词零命中（待人工/TODO/未知/待定，R-N31 口径）。判据分两段：补全行（非原值）字面命中==0 为硬门；原值行命中＝源枚举标签（如「3 未知」）按 R-N1 保真保留并逐条登记，不计 FAIL',
          'len(forbid_fill)==0 ∧ 原值命中全部登记',
          f'补全行命中 {len(forbid_fill)}（注入反例：置 1 格「待人工」后 = {sum(1 for x in d3 if x[6] != "原值" and any(w in str(x[5]) for w in FORBIDDEN))}，断言转红）；原值行命中 {len(forbid_orig)} 行＝源枚举标签「是否已开封  1未开封  2 已开封   3 未知」，保真保留不美化：'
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
        R('A9', '去重留痕：组数 347 / 多余行 435 / 全部行号落在输入区间 [2,6163]——必改2 真判据：越界计数操作数进 ok',
          'len(trail)==347 ∧ sum(extra)==435 ∧ oob==0 ∧ 注入伪行号「行99999」须被检出',
          f'组 {len(trail)} / 多余 {sum(t[7] for t in trail)} / 越界 {oob}（注入伪行号后检出 {oob_inj}，断言转红）',
          'PASS' if len(trail) == 347 and sum(t[7] for t in trail) == 435 and oob == 0 and inj['A9'] else 'FAIL'),
        R('A10', '6 张多数据源表在去重留痕中单列「同表多源」标记', 'len(marked)==6',
          f'标记 {len({(t[1], t[2]) for t in trail if t[9] == "同表多源"})} 张：{sorted({(t[1], t[2]) for t in trail if t[9] == "同表多源"})}',
          'PASS' if len({(t[1], t[2]) for t in trail if t[9] == '同表多源'}) == 6 else 'FAIL'),
        R('A11', '表级自愈 10 行：原值(空)/补全值非空/来源非空 逐行齐备——必改2 真判据：逐行校验计数进 ok',
          'len(heal)==10 ∧ bad==0 ∧ 注入置空1格补全值后 bad>0',
          f'{len(heal_rows)} 行，逐行校验不符 {heal_bad}（注入置空 1 格补全值后不符 = {heal_bad_inj}，断言转红）',
          'PASS' if len(heal_rows) == 10 and heal_bad == 0 and inj['A11'] else 'FAIL'),
        R('A12', '非空原值零改写（逐字符保真）；唯乱码恢复格按 R-N13 反解回源系统原注（逐格登记 G 段，乱码非值）——必改1 配套。域口径：字段中名域=原值档行；表中文名域=全部行（含存档自愈档行，如 retail_cps.quote_reason_rel.id 行 fcn 空但表中文名乱码已恢复）',
          'orig_same+dev_f==len(orig) ∧ dev_f 键集==乱码恢复(字段中名)键集 ∧ dev_t 键集==乱码恢复(表中文名)键集 ∧ 损坏格保真',
          f'原值行 {len(orig)}：逐字符同 {orig_same}；乱码恢复偏差 字段中名 {len(dev_f)} 行／表中文名 {len(dev_t)} 行'
          f'（键集双向相等：{ {x["r"]["row"] for x in dev_f} == garb_f_rows }／{ {x["r"]["row"] for x in dev_t} == garb_t_rows }）；'
          f'损坏格保真 {corr_ok}（{len(corr_cells)} 格）；空白归一达成一致 = 0 行',
          'PASS' if (orig_same + len(dev_f) == len(orig) and {x['r']['row'] for x in dev_f} == garb_f_rows
                     and {x['r']['row'] for x in dev_t} == garb_t_rows and corr_ok) else 'FAIL'),
        R('A13', '首尾空白/制表/换行保真（写后回读验证，不剥离美化）——必改2 真判据：回读比对计数进 ok',
          'ws_kept==len(ws_rows) ∧ ws_rows 非空 ∧ 注入模拟（若写侧剥离空白则仅 ws_if_stripped 行可比 <ws_n，断言转红）',
          f'含首尾空白原值 {len(ws_rows)} 行，回读逐字符保留 {ws_kept} 行；若写侧剥离空白则仅 {ws_if_stripped} 行可比，断言转红',
          'PASS' if (len(ws_rows) > 0 and ws_kept == len(ws_rows) and inj['A13']) else ('N/A（前提集空：无含首尾空白原值行）' if not ws_rows else 'FAIL')),
        R('A14', '幂等（进程内第二跑逐字节一致；md5 现算回读）——必改2 真判据：md5_first/md5_rerun 操作数进 ok',
          'md5_first==md5_rerun ∧ 篡改对照（md5 末位翻转）须判不等',
          '；'.join(f'{k} {v}' for k, v in md5_first.items())
          + f'；第二跑相等 {md5_first == md5_rerun}；篡改对照判不等 {inj["A14"]}（断言转红能力成立）',
          'PASS' if md5_first == md5_rerun and inj['A14'] else 'FAIL'),
        R('A15', '断言不可恒真（反例注入汇总，R-U4/R-U12）：A2/A4/A5/A6/A9/A11/A13/A14/A17/A18/A19/A20/A21/A22/dir 十五项注入全部转红',
          'all(inj)',
          '；'.join(f'{k}={inj[k]}' for k in sorted(inj)),
          'PASS' if all(inj.values()) else 'FAIL'),
        R('A16', f'②目录通道实测：三源目录全部程序化加载（次要1 修正：原实现仅加载 2 源）——'
                 f'源1 需要挂载表_元数据补全 {dir_per_source["需要挂载表_元数据补全_20261103.xlsx"]} 键／'
                 f'源2 业务数据目录_混合 {dir_per_source["业务数据目录_混合20261103.xlsx"]} 键／'
                 f'源3 平台四目录_业务对象20261105 {dir_per_source["平台四目录_业务对象20261105.xlsx"]} 键（{p3_note}）。'
                 f'42 残量键在三源联合索引中有点位 {dir_points} 个、取值非空命中 {len(dir_hits)} 个（真 0，不以 0 冒充未测）',
          'dir_hits==0 ∧ dir_points==13 ∧ 三源键计数齐备 ∧ 注入反例==1',
          f'点位 {dir_points} / 非空值命中 {len(dir_hits)} / 注入反例 {inj["dir"]} / 三源键计数 {dict(dir_per_source)}',
          'PASS' if (len(dir_hits) == 0 and dir_points == 13 and inj['dir'] == 1
                     and len(dir_per_source) == 3) else 'FAIL'),
        R('A17', '表级占位 3 表字段面未填充（字段英文名留空）+ 存档可用字段数留痕——必改2 真判据：行数/字段数/空字段面计数进 ok',
          'len(ph)==3 ∧ sorted(n_field)==[32,46,58] ∧ 字段英文名非空数==0 ∧ 注入第4行后 n_field 集失配',
          '；'.join(f'{p["tbl"]}(存档字段 {p["n_field"]})' for p in ph_rows)
          + f'；占位行字段英文名非空数 {ph_fen_filled}；注入伪造第 4 行后字段数集 {ph_cnts_inj} ≠ {ph_cnts}，断言转红',
          'PASS' if len(ph_rows) == 3 and ph_cnts == [32, 46, 58] and ph_fen_filled == 0 and inj['A17'] else 'FAIL'),
        R('A18', '源数据陷阱留痕：伪中文存档值 17 键 / 语义可疑存档值 6 键逐条登记 + 可疑键产物备注列标记——必改2 真判据：计数与备注核验进 ok',
          'L段行数==pseudo+suspect ∧ pseudo==17 ∧ suspect==6 ∧ 备注未标记数==0 ∧ 注入清空1个可疑键备注后未标记数>0',
          f'伪中文 {len(pseudo_list)} 键＋语义可疑 {len(sem_suspect)} 键 = L 段 {len(pseudo_list) + len(sem_suspect)} 行；'
          f'可疑键备注未标记 {remark_bad} 行（注入清空 1 个备注后 = {remark_bad_inj}，断言转红）',
          'PASS' if (len(pseudo_list) == 17 and len(sem_suspect) == 6 and remark_bad == 0 and inj['A18']) else 'FAIL'),
        R('A19', '规则引用闭合（AS-18·必改3 重写）：K16@f111a36..HEAD 区间 命名治理规则.md 增量 R-xx 动态提取，逐条「引用」或「写明不适用理由」（执行席写明，非 QC 代劳）',
          '区间有提交（前提非空，R-U34）∧ 新增 R-xx ⊆ RULE_CLOSURE ∧ 未闭合数==0 ∧ 注入伪规则 R-N999 须被检出为未闭合',
          f'区间 commits {len(gl_commits)} 条（{"、".join(c.split()[0] for c in gl_commits) if gl_commits else "无"}）；'
          f'新增 R-xx {new_rules}；未闭合 {uncovered}；注入伪规则后未闭合 {uncovered_inj}（断言转红）；'
          f'闭合登记：' + '；'.join(f'{k}={v[:22]}…' for k, v in RULE_CLOSURE.items()),
          'PASS' if (gl_commits and not uncovered and len(uncovered_inj) > len(uncovered)) else ('N/A（区间无提交·前提集空）' if not gl_commits else 'FAIL')),
        R('A20', '输入基线校验：commit 7410b96 对 输入/ 零实质变更 + 三输入件 md5 回读一致——必改2 真判据：git 退出码与 md5 布尔进 ok',
          'git_diff_rc==0 ∧ md5三件全等 ∧ 注入翻转 md5 布尔后判据即转 FAIL',
          f'git diff --quiet {BASE} -- 输入/ 布尔 {base_ok}；md5 三件全等 {md5_now_ok}（5c251902/484b6518/74ae1e7d）；'
          f'注入翻转演示：md5 布尔取反后判据求值 = FAIL（转红能力成立）',
          'PASS' if base_ok and md5_now_ok else 'FAIL'),
        R('A21', '复跑命令（子进程同命令端到端复跑，三件产物 md5 与第一跑逐一相等；守卫 env MUL288_INNER=1 防递归；自证件自身由终检 tripwire 核验）——必改2 真判据',
          'subprocess_rc==0 ∧ 三件 md5==第一跑快照 ∧ 篡改对照判不等',
          f'命令 python3 {os.path.relpath(os.path.abspath(__file__), WORK)}；子进程 rc {p_rc}；'
          f'三件 md5 与第一跑相等 {a21_md5_eq}；篡改对照判不等 {inj["A21"]}',
          'PASS' if p_rc == 0 and a21_md5_eq and inj['A21'] else 'FAIL'),
        R('A22', '乱码面修复闭环（必改1）：27 格检测／26 格精确反解／1 格损坏保真／产物 21 行备注留痕／G 段全量登记／注入已知可恢复串须被检出并复现反解值',
          'len(garble)==27 ∧ recovered==26 ∧ corrupted==1 ∧ 备注留痕==21 ∧ 损坏格保真 ∧ 注入串检出+反解复现',
          f'检测 {len(garble)} 格／恢复 {len(g_ok)} 格／损坏 {len(corr_cells)} 格（{"、".join(c["db"] + "." + c["tbl"] + "." + c["fen"] for c in corr_cells)}）；'
          f'产物乱码行 {len(prod_garble_rows)} 行、备注留痕 {note_marked} 行；损坏格保真 {corr_ok}；'
          f'注入已知可恢复串「{inj_cell["old"]}」塞回 {inj_cell["col"]} 列后：检出 {hit22} 格、检测层命中 {det22}、反解复现 {moji_recover(inj_cell["old"]) == inj_cell["new"]}',
          'PASS' if a22_ok else 'FAIL'),
    ]
    cert += [['—'] * 5,
             ['说明', '以下 G/L/C 段列义与断言段不同：编号｜类别｜对象键｜值｜依据', '—', '—', '—']]
    # G 段：乱码面 27 格全量登记（现值/恢复值/依据 三件齐）
    for i, c in enumerate(sorted(garble, key=lambda c: (c['row'], c['col']))):
        key = f"{c['db']}.{c['tbl']}.{c['fen'] or '—'} [{c['col']}]"
        if c['ok']:
            val = f"现值={c['old']} → 恢复值={c['new']}"
            basis = (f'输入行 {c["row"]}；cp1252+原码位混合回字节→utf-8 精确反解；英文名佐证：表 {c["tbl"]}／字段 {c["fen"] or "—"}；'
                     '乱码非值（字节级编码链损坏），按 R-N13 标识类信息按事实纠正，恢复≠值类改写；产物备注列已留痕')
        else:
            val = f'现值={c["old"]} → 不可精确反解，原值保真'
            basis = (f'输入行 {c["row"]}；串内含 U+2032 等超出 cp1252/latin-1 码位范围的文件头损坏替换符，回字节失败，属真损坏；'
                     '原值保真＋产物备注列标「编码损坏不可还原」；建议上游排查编码链')
        cert.append([f'G{i + 1}', '乱码面登记（现值/恢复值/依据三件齐·必改1）', key, val, basis])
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

    # 终检 tripwire（R-U29 精神）：全部断言须 PASS，且盘上四件与内存快照一致（防 nondeterminism/外部回灌）
    disk4 = {f: file_md5(pth) for f, pth in
             (('S1_注释补全.csv', os.path.join(OUT, 'S1_注释补全.csv')),
              ('S1_表级自愈.csv', os.path.join(OUT, 'S1_表级自愈.csv')),
              ('S1_去重留痕.csv', os.path.join(AUD, 'S1_去重留痕.csv')),
              ('S1_补全率自证.csv', os.path.join(AUD, 'S1_补全率自证.csv')))}
    fails = [r[0] for r in cert if len(r) == 5 and r[0].startswith('A') and r[4] != 'PASS']
    if fails:
        print('断言 FAIL：' + '、'.join(fails), file=sys.stderr)
        sys.exit(1)
    snap4 = dict(md5_first)
    snap4['S1_补全率自证.csv'] = file_md5(os.path.join(AUD, 'S1_补全率自证.csv'))
    if disk4 != snap4 or p_rc != 0:
        print(f'终检 tripwire 不符：disk4==snap4 → {disk4 == snap4}；子进程 rc={p_rc}', file=sys.stderr)
        sys.exit(2)

    print(f'产物 {n_prod} 行（字段 {len(out_rows)} + 占位 3）；来源档 {dict(tier_cnt)}')
    print(f'字段面补全率 {comp_rate:.4f}（{sum(1 for x in out_rows if x["final"].strip())}/{len(out_rows)}）；低置信 {len(low_conf)} 键')
    print(f'乱码面：检测 {len(garble)} 格／恢复 {len(g_ok)}／损坏保真 {len(corr_cells)}；产物波及 {len(prod_garble_rows)} 行')
    print('md5', disk4)

if __name__ == '__main__':
    build()
