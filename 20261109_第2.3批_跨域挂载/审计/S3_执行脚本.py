# -*- coding: utf-8 -*-
"""
第2.3批 S3 目录语义匹配（L4 归属候选）· 292 表全覆盖
派发单：MUL-177（MUL-137 子站）｜执行席 object-matcher｜工作流库 S3
【MUL-187 修复版】fix-runner-2 2026-11-10：修复 23ac2fc 四项致命缺陷＋观察项降级
  必改1  T1 出流程违规格   —— T1（报告数据）✅ 是（挂靠）：进匹配面，L4 挂靠所述业务对象；
                              只有 EXCLUDE 出流程（K16 四类处置定义，口径来源＝派发单订正 2，非原表）。
  必改2  片3 53 行越界重判  —— 主件保留 292 行全量，但片3 块一律置换 9ac763a（MUL-183 权威件）
                              取值（引用，不重判），新增 源片／片3来源 列；chain_jit_schedule
                              两路候选并存交 S5；8 条中置信按 必改5 降级（见 DOWNGRADE_185）。
  必改3  目录表名族假 0     —— fam 双键：(库.表) 命中 或 表名级 命中均记 fam=1.0；表名级命中
                              在证据指针注明「目录登记库＝X，与本表物理库不同」。实测命中 13 行。
  必改4  2.2 批结论丢弃     —— 与 2.2 批重叠 6 表按派发单④引用 a3e8c33 结论不重判
                              （该件状态=MUL-178 in_review·未 QC PASS，属有条件的引用，S6 双签门复核）。

产出
  产物/S3_L4归属候选.csv        292 行全覆盖（EXCLUDE 出流程逐行登记；T1/T2 挂靠型列）
  产物/S3_转S5终裁清单.csv        SP3：证据不足以定挂者单列移交 S5（禁"待人工/暂缓/挂起"）
  审计/S3_自证件_快速版.csv        断言矩阵（R-U4：每条断言内建注入反例）——由 S3_断言.py 生成
  审计/S3_执行脚本.py              本文件

三条铁律
  R-A30 禁表名自证   —— L4 候选须至少 1 类非表名证据：属性集语义 / 目录路径 /
                        同库既有登记 / 目录表名族。仅表名/表中文名命中者不入候选，
                        只登记到「反表名自证」度量面（注入反例可返红）。
  SP3   无法判定不得挂起 —— 匹配不到有证据候选者，单列清单附全部证据移交 S5 终裁。
  E1    终裁列语义   —— 片1 终裁列=`处置类(R-A21)`；片2/片3 终裁列=`终裁处置`。
                        本脚本一律经 审计/S2_合流_终裁映射.csv 取终裁值（ADJ-33 取列纪律）；
                        严禁按列名统一读 `处置类(R-A21)`——误读会把 6 张 EXCLUDE 错放回判定面。

基线
  修复基线 commit 23ac2fc（被修版）；开工前
  `git diff --quiet 23ac2fc -- 20261109_第2.3批_跨域挂载/产物/S3_L4归属候选.csv` 须 rc=0。
  引用件 md5 锁定（漂移即中止并报 catalog-lead）：
    片3 权威件 @9ac763a：产物/S3_L4归属候选_片3.csv   = 15e75c6063675d148f73434a47dda019
                        产物/S3_转S5终裁清单_片3.csv   = bf97f889f01dc90fb2e0e5f219485502
    2.2 批 S3 @a3e8c33：20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv = f3a99ba17ee399dd54071feb9e54cfaa
"""
import csv
import collections
import difflib
import hashlib
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
CATALOG = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
REG614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')

IN_S2 = os.path.join(PROD, 'S2_表画像_全量292.csv')
IN_TERM = os.path.join(AUD, 'S2_合流_终裁映射.csv')
IN_S1 = os.path.join(PROD, 'S1_注释补全.csv')
IN_L2 = os.path.join(PROD, 'S0_表级_L2建议.csv')
IN_PIAN = os.path.join(PROD, 'S0_域剖面分派表.csv')

# 引用件（必改2／必改4）：md5 锁定 @9ac763a / @a3e8c33
IN_P3_MAIN = os.path.join(PROD, 'S3_L4归属候选_片3.csv')
IN_P3_S5 = os.path.join(PROD, 'S3_转S5终裁清单_片3.csv')
IN_A22_MAIN = os.path.join(ROOT, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv')
MD5_P3_MAIN = '15e75c6063675d148f73434a47dda019'
MD5_P3_S5 = 'bf97f889f01dc90fb2e0e5f219485502'
MD5_A22_MAIN = 'f3a99ba17ee399dd54071feb9e54cfaa'
P3_COMMIT = '9ac763a'
A22_COMMIT = 'a3e8c33'

OUT_MAIN = os.path.join(PROD, 'S3_L4归属候选.csv')
OUT_S5 = os.path.join(PROD, 'S3_转S5终裁清单.csv')
OUT_AUD = os.path.join(AUD, 'S3_自证件_快速版.csv')

# ── 必改5：MUL-185 QC 降级表（9 条中置信采纳项的语义复核，8 降 1 留） ─────────────
# 证据源：03_审计/抽检记录_MUL-185_9ac763a.csv 行 28-39（sysmgt_belle_area PASS 留任；
# 掩通用骨架词（唯一标识/是否可用/主键）重评分 + 主语匹配复核，致命 8/9）。
DOWNGRADE_185 = {
    ('outside_interface_db', 'sysmgt_user'):
        'attr=0.11：账号凭证表（用户名/密码/邮箱）判进商品SKU域，属性交集仅{唯一标识,是否可用}通用骨架词，主语错配',
    ('outside_interface_db', 'base_code_dict'):
        'attr=0.00：通用编码字典判进唯品JITX仓店编码映射，零属性重合，仅名称撞字（0.25），主语错配',
    ('outside_interface_db', 'chain_activity_aikucun'):
        'attr=0.00：平台活动表（活动ID/名称/起止/状态）判进地址库映射，零属性重合，主语错配',
    ('outside_interface_db', 'sysmgt_privilege'):
        'attr=0.12：人员授权表（USER_ID/ROLE_ID）判进商品SKU域，主语错配',
    ('outside_interface_db', 'sysmgt_resource_category'):
        'attr=0.11：资源类别表（类别名/编码/描述）判进商品SKU域，主语错配',
    ('outside_interface_db', 'taobao_area2'):
        'attr=0.05：地址库表名相似定挂，属性重合仅骨架词「主键」，R-A30 表名自证',
    ('outside_interface_db', 'sysmgt_authorization'):
        'attr=0.11：角色授权表（ROLE_ID/RESOURCE_ID）判进商品SKU域，主语错配',
    ('outside_interface_db', 'chain_area_jingdong2'):
        'attr=0.05：地址库表名相似定挂，属性重合仅骨架词「主键」，R-A30 表名自证',
}

# 必改2-4 特别单列：chain_jit_schedule 两路结论并存，均保留证据，最终采信交 S5
P3_DUAL = {
    ('outside_interface_db', 'chain_jit_schedule'):
        '；【MUL-187 必改2-4】两路候选并存：9ac763a 判「唯品JITX强制转JIT记录」（低·转S5）；'
        '23ac2fc 曾判「唯品会档期信息」（中·attr 6/11：档期id/上线时/下线时/档期名）——'
        '该行系越界重判，已按 9ac763a 置换；两路证据均保留，最终采信交 S5',
}

# ── 必改4：2.2 批重叠 6 表（派发单 ④：引用不重判） ──────────────────────────────
OVERLAP_22 = {
    ('scs_cpp', 'biz_project_oaprocess_main'),
    ('scs_cpp', 'biz_project_plan'),
    ('scs_cpp', 'cpp_dict'),
    ('scs_cpp', 'nc_org_orgs'),
    ('scs_qms', 'scmp_dict'),
    ('scs_ssp', 'ssp_dict'),
}
# 其中 5 表按 2.2 批结论回填；nc_org_orgs 维持本批引擎转S5（2.2 批同判无候选），仅改引用列
OVERLAP_ADOPT = OVERLAP_22 - {('scs_cpp', 'nc_org_orgs')}
A22_REF = ('引用 2.2 批 S3 @a3e8c33（该件状态=MUL-178 in_review·未 QC PASS）；'
           '2.2 批与 2.3 批 S2 画像四列（BI/功能模块/表作用/场景句）不一致，S6 双签门须逐对复核')

# ── 阈值（全部写入自证件，可复算） ────────────────────────────────────────────
TH_ATTR_HI = 0.60      # 属性集语义分：高置信线
TH_ATTR_MID = 0.45     # 属性集语义分：中置信线
TH_ATTR_LOW = 0.40     # 属性集语义分：已具实质属性的低置信线
TH_CI = 3              # 中文实质字段重合数下限（<3 易撞骨架/通用词）
TH_MINOR = 2           # 长度≥3 的实质重合字段数下限（排除 2 字通用词）
TH_NAME_CTX = 0.50     # 名称为「第二证据」的相似度线
TH_NAME_ONLY_MAX = 0.05  # R-A30 反表名自证：仅表名命中行 / 总命中行 阈值
TH_MARGIN_HI = 0.05    # 高置信：top1−top2 合成分差
TH_MARGIN_MID = 0.03   # 中置信：top1−top2 合成分差

# 词根同源归并表（SP2 语义增强：仅对齐「取名粒度」的近义词，不减语义）——
# 例：检测/检验/质检/稽查/抽检/验货 → 检；编号/编码/代号/单号 → 号。
SYN = [
    ('检测', '检'), ('检验', '检'), ('质检', '检'), ('检查', '检'), ('稽查', '检'),
    ('抽检', '检'), ('验货', '检'), ('复检', '检'),
    ('测试', '测'), ('试验', '测'), ('实验', '测'), ('化验', '测'),
    ('编号', '号'), ('编码', '号'), ('代号', '号'), ('号码', '号'), ('单号', '号'),
    ('类型', '类'), ('类别', '类'), ('分类', '类'), ('种类', '类'),
    ('名称', '名'), ('简称', '名'), ('全称', '名'),
    ('标准', '标'), ('要求', '标'), ('规范', '标'), ('规格', '标'),
    ('标识', '识'), ('标志', '识'), ('标记', '识'),
    ('数量', '量'), ('数目', '量'), ('个数', '量'),
    ('金额', '额'), ('价格', '价'), ('单价', '价'), ('报价', '价'),
    ('日期', '日'), ('时间', '时'),
    ('部门', '部'), ('机构', '部'), ('单位', '部'), ('组织', '部'),
    ('备注', '注'), ('说明', '注'), ('描述', '注'),
    ('序号', '序'), ('排序', '序'), ('顺位', '序'), ('自增', '序'),
    ('地址', '址'), ('地点', '址'), ('位置', '址'),
    ('状态', '态'), ('情况', '态'),
]

# 骨架字段（不承载业务语义）：中英文双面剔除
SKEL_RAW_CN = ['主键', '自增', 'id', '主键id', '自增id', '行id', '用户id', '创建人', '创建者',
               '建档人', '创建时间', '建档时间', '修改人', '修改时间', '更新人', '更新时间',
               '最后修改人', '最后修改时间', '记录更新时间', '备注', '删除标识', '删除状态',
               '是否删除', '租户id', '图片', '创建时', '修改时', '更新时', '状态']
SKEL_EN = {
    'id', 'user_id', 'creator', 'create_user', 'update_user', 'create_time', 'create_user_id',
    'update_user_id', 'modifier', 'modify_time', 'update_time', 'remarks', 'remark', 'status',
    'enable_flag', 'created_time', 'updated_time', 'create_by', 'update_by', 'is_deleted',
    'delete_flag', 'del_flag', 'sort', 'sort_no', 'version', 'tenant_id', 'picture',
}
# 名称归一化后缀（去载体后缀，仅用于相似度，不用于定名）
NAME_SUFFIX = ('主表', '主信息', '信息', '表', '数据', '记录', '资料')

S5_HANDOVER = ('S5 终裁（SP3：依据齐备才定挂；本项证据不足以定挂，'
               '随基线移交 S5 由 logic-modeler 在概念/逻辑建模中定论，不回流悬置）')


# ── 工具 ───────────────────────────────────────────────────────────────────
def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canon(x):
    """规范化：去括注→去标点/空白→小写→词根归并。"""
    x = re.sub(r'[（(].*?[)）]', '', x or '')
    x = re.sub(r'[：:，,；;、\s\|/\\\-_.]', '', x).lower()
    for a, b in SYN:
        x = x.replace(a, b)
    return x


SKEL_CN = {canon(x) for x in SKEL_RAW_CN}


def mk_cn(cn_set):
    out = set()
    for c in cn_set:
        x = canon(c)
        if x and x not in SKEL_CN:
            out.add(x)
    return out


def mk_en(en_set):
    out = set()
    for e in en_set:
        x = e.strip().lower()
        if not x or x in SKEL_EN:
            continue
        for a, b in SYN:
            x = x.replace(a, b)
        if x in SKEL_CN:
            continue
        out.add(x)
    return out


def root_name(x):
    x = canon(x)
    changed = True
    while changed:
        changed = False
        for suf in NAME_SUFFIX:
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]
                changed = True
    return x


def name_sim(a, b):
    a, b = root_name(a), root_name(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.85
    return difflib.SequenceMatcher(None, a, b).ratio()


def parse_attr(evidence):
    """从片3证据文本提取属性集综合分（…·综合0.11）；无则 —。"""
    m = re.search(r'·综合([\d.]+)', evidence or '')
    return m.group(1) if m else '—'


def parse_comp(top3):
    """从片3 Top3 文本提取 top1 综合分（名(0.52) | …）；无则 —。"""
    m = re.search(r'\(([\d.]+)\)', top3 or '')
    return m.group(1) if m else '—'


# ── 载入 ──────────────────────────────────────────────────────────────────
def load_catalog():
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True)
    ent = collections.defaultdict(lambda: {
        'cn': set(), 'en': set(), 'db': collections.Counter(),
        'l1': set(), 'l2': set(), 'tabs': set(), 'paths': set(),
        'tabnames': set(), 'tab_dbs': collections.defaultdict(set),
    })
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        e = (r[1] or '').strip()
        if not e:
            continue
        p = [x for x in (r[0] or '').split('/') if x]
        db = (r[22] or '').strip()
        s = ent[e]
        s['paths'].add((r[0] or '').strip())
        s['db'][db] += 1
        if len(p) >= 3:
            s['l1'].add(p[1])
            s['l2'].add((p[1], p[2]))
        if r[24]:
            tn = str(r[24]).strip().lower()
            s['tabs'].add((db + '.' + tn))            # (库.表) 级键（原判据）
            s['tabnames'].add(tn)                     # 表名级键（必改3 双键新增）
            s['tab_dbs'][tn].add(db)
        if r[9]:
            s['en'].add(str(r[9]).strip().lower())
        if r[8]:
            s['cn'].add(str(r[8]).strip())
    wb.close()
    return ent


def load_reg614():
    import openpyxl
    wb = openpyxl.load_workbook(REG614, read_only=True)
    r1, r2, r3path = set(), set(), {}
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        l1, l2, l3 = (r[0] or '').strip(), (r[2] or '').strip(), (r[6] or '').strip()
        if not l3:
            continue
        r1.add(l1)
        r2.add((l1, l2))
        r3path[l3] = (l1, l2)
    wb.close()
    return r1, r2, r3path


def load_fields():
    tab = collections.defaultdict(lambda: {'cn': set(), 'en': set(), 'rows': 0})
    for r in read_csv(IN_S1):
        k = (r['数据库名'], r['表名'])
        tab[k]['rows'] += 1
        if r['字段英文名']:
            tab[k]['en'].add(r['字段英文名'].strip())
        if r['字段中名']:
            tab[k]['cn'].add(r['字段中名'].strip())
    return tab


def load_pian():
    """S0_域剖面分派表：库 → 建议分片归属（必改2 源片列）。"""
    return {r['数据库名']: r['建议分片归属'] for r in read_csv(IN_PIAN)
            if not r['数据库名'].startswith('【')}


def check_refs():
    """引用件 md5 锁定（必改2/必改4）：漂移即中止——引用结论只在锁定的 commit 版本上成立。"""
    checks = [(IN_P3_MAIN, MD5_P3_MAIN, '片3权威件@' + P3_COMMIT),
              (IN_P3_S5, MD5_P3_S5, '片3转S5清单@' + P3_COMMIT),
              (IN_A22_MAIN, MD5_A22_MAIN, '2.2批S3@' + A22_COMMIT)]
    for path, want, label in checks:
        got = md5(path)
        if got != want:
            raise SystemExit(f'[ABORT] 引用件漂移：{label} md5 {got} ≠ 锁定 {want}；'
                             f'上游已变更，引用结论须重新对账后再跑（报 catalog-lead）')
    print(f'[REF] 引用件 md5 全部命中：片3@{P3_COMMIT} / 2.2批@{A22_COMMIT}')


# ── 匹配引擎 ───────────────────────────────────────────────────────────────
def evaluate(table_row, fset, ent, ce, ee, l2map, allow_name_only=False):
    """
    → (eligible_sorted, name_only_rejected)

    非表名证据 4 类：属性集 / 目录路径 / 同库既有 / 目录表名族。
    表名证据仅作辅证与「第二证据」，不单独成立候选（R-A30）。
    目录表名族为双键判据（必改3）：(库.表) 命中 或 表名级 命中均记 fam=1.0。
    """
    lib, tbl = table_row['数据库名'], table_row['表英文名称']
    l1, l2 = l2map[(lib, tbl)]
    cn = mk_cn(fset['cn'])
    en = mk_en(fset['en'])
    tab_key = (lib + '.' + tbl).lower()
    bare = tbl.lower()
    bi = table_row['所属BI业务项']
    cn_name = table_row['表中文名称']

    elig, nameonly = [], []
    for e, v in ent.items():
        vc, ve = ce[e], ee[e]
        inter = cn & vc
        ci = len(inter)
        ei = len(en & ve)
        cont = ci / len(cn) if cn else 0.0
        jc = ci / len(cn | vc) if cn and vc else 0.0
        je = ei / len(en | ve) if en and ve else 0.0
        attr = 0.45 * cont + 0.25 * jc + 0.20 * je + 0.10 * (ei / len(en) if en else 0)
        nm = max(name_sim(bi, e), name_sim(cn_name, e))
        path = 1.0 if (l1, l2) in v['l2'] else (0.5 if l1 in v['l1'] else 0.0)
        db = 1.0 if v['db'].get(lib, 0) > 0 else 0.0
        fam_pair = tab_key in v['tabs']
        fam_name = bare in v['tabnames']
        fam = 1.0 if (fam_pair or fam_name) else 0.0

        ev = set()
        if ci >= 2:
            ev.add('属性集')
        if path >= 1.0:
            ev.add('目录路径')
        if db > 0:
            ev.add('同库既有')
        if fam > 0:
            ev.add('目录表名族')
        if nm >= TH_NAME_CTX:
            ev.add('表名')
        if not ev:
            continue

        comp = 0.44 * attr + 0.20 * nm + 0.14 * path + 0.12 * db + 0.10 * fam
        rec = dict(entity=e, attr=attr, cont=cont, jc=jc, je=je, ci=ci, ei=ei, nm=nm,
                   path=path, db=db, fam=fam,
                   fam_src='pair' if fam_pair else ('name' if fam_name else ''),
                   fam_dbs=sorted(v['tab_dbs'].get(bare, set())),
                   ev=ev, comp=comp,
                   n_cn=len(cn), n_en=len(en), inter=sorted(inter),
                   minor=sorted(x for x in inter if len(x) >= 3),
                   db_rows=v['db'].get(lib, 0), paths=sorted(v['paths'])[:2])

        non_name = ev - {'表名'}
        if non_name or allow_name_only:
            elig.append(rec)
        else:
            nameonly.append(rec)

    elig.sort(key=lambda x: (-x['comp'], -x['attr'], -x['nm'], x['entity']))
    return elig, nameonly


def anchor_l3(cand, reg614):
    _, _, r3path = reg614
    for p in cand['paths']:
        segs = [x for x in p.split('/') if x]
        if len(segs) >= 4 and segs[3] in r3path:
            return segs[3]
    return ''


def decide(cands):
    """
    → (置信度, 通道, 是否转S5)
    双证据门（派发单关键质量要求 2 + R-A30）：
      强属性证据（attr≥线 ∧ 实质字段重合≥TH_CI ∧ 长名重合≥TH_MINOR）
      ∧ 第二证据（表名/表名族/同库既有 至少一项）
    """
    if not cands:
        return '', '无候选', True
    t = cands[0]
    margin = (t['comp'] - cands[1]['comp']) if len(cands) > 1 else 1.0
    has_minor = len(t['minor']) >= TH_MINOR
    context = (t['nm'] >= TH_NAME_CTX) or (t['fam'] > 0) or (t['db'] > 0)

    if (t['attr'] >= TH_ATTR_HI and t['ci'] >= TH_CI and has_minor and context
            and (margin >= TH_MARGIN_HI or (t['nm'] >= 0.999 and t['attr'] >= 0.90))):
        return '高', 'T4·属性集×第二证据互证', False
    if (t['attr'] >= TH_ATTR_MID and t['ci'] >= TH_CI and has_minor and context
            and margin >= TH_MARGIN_MID):
        return '中', 'T4·属性集×第二证据互证', False
    if (t['attr'] >= TH_ATTR_LOW and t['ci'] >= TH_CI and has_minor and context):
        return '低', 'T4·证据链偏弱（候选保留供 S5 参考）', True
    return '低', 'T4·证据链不足以定挂（候选保留供 S5 参考）', True


def evidence_text(t, reg614):
    if not t:
        return ''
    anc = anchor_l3(t, reg614)
    if t['fam'] > 0 and t['fam_src'] == 'name':
        fam_txt = ('目录表名族命中（表名级·目录登记库＝' + '、'.join(t['fam_dbs'])
                   + '，与本表物理库不同）')
    else:
        fam_txt = '目录表名族命中' if t['fam'] > 0 else '目录表名族未命中'
    parts = [
        f"属性集语义 实质重合{t['ci']}/{t['n_cn']}（覆盖比{t['cont']:.2f}"
        f"·J中文{t['jc']:.2f}·J英文{t['je']:.2f}·综合{t['attr']:.2f}）",
        '重合字段=' + '、'.join(t['minor'][:6]) if t['minor'] else '无长名字段重合',
        f"目录路径{'命中' if t['path'] >= 1.0 else ('仅同L1' if t['path'] > 0 else '未命中')}",
        f"同库既有登记{t['db_rows']}行" if t['db'] > 0 else '同库无既有登记',
        fam_txt,
        f"名称相似{t['nm']:.2f}",
    ]
    if anc:
        parts.append(f"614锚点L3「{anc}」")
    parts.append('证据类型=' + '+'.join(sorted(t['ev'])))
    parts.append('在册路径=' + (t['paths'][0] if t['paths'] else '—'))
    return '；'.join(parts)


# ── 片3 置换（必改2）与 2.2 批引用（必改4） ─────────────────────────────────
def build_pian3_block():
    """读片3 权威件@9ac763a：53 行判据块 + 41 行转S5 清单 + 降级 8 行清单。"""
    p3 = {(r['数据库名'], r['表英文名称']): r for r in read_csv(IN_P3_MAIN)}
    p3s5 = read_csv(IN_P3_S5)
    assert len(p3) == 53, f'片3 权威件行数异常 {len(p3)}'
    assert len(p3s5) == 41, f'片3 转S5清单行数异常 {len(p3s5)}'
    return p3, p3s5


def apply_downgrade(rec, key):
    """必改5：MUL-185 QC 语义复核降级——撤销中置信采纳，转 S5，落选原因入证据指针。"""
    reason = DOWNGRADE_185[key]
    rec['候选来源'] = 'T4·证据链不足以定挂（候选保留供S5参考）'
    rec['置信度'] = '低'
    rec['是否转S5'] = '是'
    rec['证据指针'] = (rec['证据指针']
                      + '；【MUL-187 必改5 降级】MUL-185 QC 掩通用骨架词重评分＋主语匹配复核不通过：'
                      + reason + '（03_审计/抽检记录_MUL-185_9ac763a.csv）→ 撤销中置信采纳，转 S5')
    return rec


def build_a22_rows(key, a22):
    """必改4：按 2.2 批@a3e8c33 结论回填（引用不重判）。2.2 批处置类列名＝S2处置类。"""
    r = a22[key]
    ev = (f'【引用2.2批@{A22_COMMIT}·不重判】{r["证据指针"]}；'
          f'检索留痕：{r["检索留痕"]}；终审标记：{r["终审标记"]}')
    if r['S2处置类'] == 'T2':
        return {
            'L4候选': r['L4归属候选'],           # （T2字典类·挂所属对象）
            '挂靠型': 'T2',
            '候选来源': f'引用2.2批@{A22_COMMIT}（T2只建L4·宿主交S5定）',
            '置信度': r['置信度'],
            '证据指针': ev,
            '是否出流程': '否', '是否转S5': '是',
            '候选L3锚': '',
            '候选Top3（备查）': '—',
            '采纳候选证据类型': 'E1+E2+E3（2.2批证据类型）',
            '2.2批结论引用': A22_REF,
        }
    return {
        'L4候选': r['L4归属候选'],               # OA流程单主表 / 项目计划表（T5新建L4候选）
        '挂靠型': '',
        '候选来源': f'引用2.2批@{A22_COMMIT}（T5新建L4候选·无在册同构实体）',
        '置信度': r['置信度'],
        '证据指针': ev,
        '是否出流程': '否', '是否转S5': '否',
        '候选L3锚': r['614锚点L3'],
        '候选Top3（备查）': '—',
        '采纳候选证据类型': 'E1+E2+E3（2.2批证据类型·属性集实质交集）',
        '2.2批结论引用': A22_REF,
    }


def a22_s5_row(key, a22, idx, nfields):
    """必改4：3 张 dict 行的转S5 清单行（T2 挂靠宿主交 S5 定）。nfields=本批 S1 字段数。"""
    r = a22[key]
    assert r['S2处置类'] == 'T2', f'{key} 非 T2 行'
    return {
        '序号': idx,
        '数据库名': key[0], '表英文名称': key[1],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
        '建议L1': r['本表所属L1'], '建议L2': r['本表所属L2'],
        '处置类': 'T2', '字段数': nfields,
        '最优候选': '（T2字典类·挂所属对象）',
        '最优候选综合分': '—', '最优候选属性集分': '—',
        '最优候选证据类型': 'E1+E2+E3（2.2批@a3e8c33）',
        '候选Top3（含分值）': '—',
        '落选原因': ('T2 字典类挂靠：L4 槽位挂所属对象，宿主 L4 由 S5 指定'
                    '（R-A21 T2 挂靠·非证据不足落选）'),
        '证据明细': f'【引用2.2批@{A22_COMMIT}】{r["证据指针"]}；检索留痕：{r["检索留痕"]}',
        '移交层级': S5_HANDOVER,
    }


def downgrade_s5_row(rec, key, idx):
    """必改5：8 条降级行的转S5 清单行（9ac763a 最优候选留档＋QC 落选原因）。"""
    return {
        '序号': idx,
        '数据库名': key[0], '表英文名称': key[1],
        '表中文名称': rec['表中文名称'], '所属BI业务项': rec['所属BI业务项'],
        '建议L1': rec['建议L1'], '建议L2': rec['建议L2'],
        '处置类': rec['处置类'], '字段数': rec['字段数'],
        '最优候选': rec['L4候选'],
        '最优候选综合分': parse_comp(rec['候选Top3（备查）']),
        '最优候选属性集分': parse_attr(rec['证据指针']),
        '最优候选证据类型': rec['采纳候选证据类型'],
        '候选Top3（含分值）': rec['候选Top3（备查）'],
        '落选原因': ('MUL-185 QC 语义复核降级：' + DOWNGRADE_185[key]
                    + ' → 撤销 9ac763a 中置信采纳，转 S5（MUL-187 必改5·SP3）'),
        '证据明细': rec['证据指针'],
        '移交层级': S5_HANDOVER,
    }


def p3_s5_row(s5, idx):
    """必改2：片3 转S5 清单行并入主清单（列结构对齐主件 17 列）。"""
    return {
        '序号': idx,
        '数据库名': s5['数据库名'], '表英文名称': s5['表英文名称'],
        '表中文名称': s5['表中文名称'], '所属BI业务项': s5['所属BI业务项'],
        '建议L1': s5['建议L1'], '建议L2': s5['建议L2'],
        '处置类': s5['处置类'], '字段数': s5['字段数'],
        '最优候选': s5['最优候选'],
        '最优候选综合分': s5['最优候选综合分'],
        '最优候选属性集分': parse_attr(s5['证据明细']),
        '最优候选证据类型': s5['最优候选证据类型'],
        '候选Top3（含分值）': s5['候选Top3（含分值，全部证据）'],
        '落选原因': s5['落选原因'],
        '证据明细': s5['证据明细'],
        '移交层级': s5['移交层级'],
    }


# ── 主流程 ─────────────────────────────────────────────────────────────────
def main():
    check_refs()
    s2 = read_csv(IN_S2)
    term = {(r['数据库名'], r['表英文名称']): r for r in read_csv(IN_TERM)}
    l2map = {(r['数据库名'], r['表英文名称']): (r['建议L1'], r['建议L2']) for r in read_csv(IN_L2)}
    pian = load_pian()
    fields = load_fields()
    ent = load_catalog()
    reg614 = load_reg614()
    ce = {e: mk_cn(v['cn']) for e, v in ent.items()}
    ee = {e: mk_en(v['en']) for e, v in ent.items()}
    p3, p3s5 = build_pian3_block()
    a22 = {(r['数据库名'], r['表英文名称']): r for r in read_csv(IN_A22_MAIN)}
    assert set(p3) <= set(term), '片3 键不在映射件内'
    assert OVERLAP_22 <= set(a22), '2.2 批件缺重叠表'

    assert len(s2) == 292, f'S2 行数异常 {len(s2)}'
    assert len(term) == 292, f'终裁映射行数异常 {len(term)}'

    rows, s5rows = [], []
    stat_flow, stat_level = collections.Counter(), collections.Counter()
    nameonly_hits = 0
    hit_rows = 0
    nameonly_blocked = 0
    in_flow = 0
    downgraded, substituted, adopted = [], [], []

    for idx, r in enumerate(s2, 1):
        key = (r['数据库名'], r['表英文名称'])
        t = term[key]
        final = t['终裁值']            # E1：终裁值一律取自映射表
        l1, l2 = l2map[key]
        pian_src = pian.get(key[0], '')
        flow = final in ('NORMAL', 'T2', 'T1')   # 必改1：T1 ✅ 是（挂靠），进匹配面
        stat_flow[final] += 1

        rec = {
            '序号': idx,
            '数据库名': r['数据库名'],
            '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'],
            '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1,
            '建议L2': l2,
            '处置类': final,
            '处置类来源片': t['源片'],
            '终裁值列名': t['终裁值列'],
            '是否非业务表': r['是否非业务表'],
            '字段数': len(fields[key]['en']),
            '挂靠型': 'T1' if final == 'T1' else ('T2' if final == 'T2' else ''),
            '源片': pian_src,
            '与2.2批重叠': '是' if key in OVERLAP_22 else '否',
            '片3来源': '',
        }

        # ── 必改2：片3 53 行置换 9ac763a 取值（引用，不重判）＋ 必改5 降级 ──────
        # （含片3 EXCLUDE 3 行：出流程语义一致，证据指针按权威件逐字引用）
        if pian_src == '片3':
            p = p3[key]
            rec.update({
                'L4候选': p['L4候选'],
                '候选来源': p['候选来源'],
                '置信度': p['置信度'],
                '证据指针': p['证据指针'],
                '是否出流程': p['是否出流程'],
                '是否转S5': p['是否转S5'],
                '候选L3锚': p['候选L3锚'],
                '候选Top3（备查）': p['候选Top3（备查）'],
                '采纳候选证据类型': p['采纳候选证据类型'],
                '2.2批结论引用': '',
                '片3来源': P3_COMMIT,
            })
            if key in P3_DUAL:
                rec['证据指针'] += P3_DUAL[key]
            if key in DOWNGRADE_185:
                rec = apply_downgrade(rec, key)
                downgraded.append(dict(rec))
            else:
                substituted.append(key)
            if rec['是否出流程'] == '否':
                in_flow += 1
            stat_level[rec['置信度'] or '无候选'] += 1
            rows.append(rec)
            continue

        # ── 出流程：仅 EXCLUDE（必改1：口径来源＝派发单订正 2，非原派发单正文表） ──
        if not flow:
            rec.update({
                'L4候选': '', '候选来源': '出流程（R-A21）', '置信度': '不适用',
                '证据指针': (f'终裁处置={final} → 按 R-A21 四分类不出 L4 匹配面；'
                            f'非业务判定={r["非业务判定(R-A19)"]}；判据层={r["判据层"]}；'
                            f'理由=「{(r["排除理由"] or r["仲裁依据"] or "—").strip()}」'),
                '是否出流程': '是', '是否转S5': '否', '候选L3锚': '',
                '候选Top3（备查）': '', '采纳候选证据类型': '', '2.2批结论引用': '',
            })
            rows.append(rec)
            continue

        in_flow += 1

        # ── 必改4：5 张重叠表按 2.2 批@a3e8c33 结论回填（引用不重判） ──────────
        if key in OVERLAP_ADOPT:
            rec.update(build_a22_rows(key, a22))
            adopted.append(key)
            stat_level[rec['置信度']] += 1
            rows.append(rec)
            continue

        # ── 片1/片2 引擎判定（含 T1 挂靠与 nc_org_orgs） ─────────────────────
        cands, nameonly = evaluate(r, fields[key], ent, ce, ee, l2map)
        if nameonly:
            nameonly_blocked += 1
        level, channel, to_s5 = decide(cands)
        if final == 'T1':
            channel = channel.replace('T4·', 'T1挂靠·')
        top = cands[0] if cands else None
        adopted_flag = bool(top) and not to_s5
        stat_level[level or '无候选'] += 1

        ev_types = sorted(top['ev']) if top else []
        if adopted_flag:
            hit_rows += 1
            if ev_types == ['表名']:
                nameonly_hits += 1

        top3 = ' | '.join(f"{c['entity']}({c['comp']:.2f})" for c in cands[:3]) or '—'

        rec.update({
            'L4候选': top['entity'] if adopted_flag else '',
            '候选来源': channel,
            '置信度': level,
            '证据指针': (evidence_text(top, reg614) if top else
                        f'全目录 {len(ent)} 个在册 L4 均无属性集重合（实质中文字段重合<2）'
                        f'亦无目录表名族命中；本表业务字段 {len(mk_cn(fields[key]["cn"]))} 项、'
                        f'BI=「{r["所属BI业务项"]}」'),
            '是否出流程': '否',
            '是否转S5': '是' if to_s5 else '否',
            '候选L3锚': anchor_l3(top, reg614) if adopted_flag else '',
            '候选Top3（备查）': top3,
            '采纳候选证据类型': '+'.join(ev_types) if adopted_flag else '',
            '2.2批结论引用': A22_REF if key in OVERLAP_22 else '',
        })
        rows.append(rec)

        # ── SP3 转S5 清单（片1/片2 引擎面） ─────────────────────────────────
        if to_s5:
            reason_tail = ''
            if final == 'T1':
                reason_tail = ('；T1（报告数据）挂靠语义：L4 须挂所述业务对象（K16 四类处置·'
                               'T1 ✅挂靠），现有证据不足以锁定所述对象，宿主交 S5 定')
            if not top:
                reason = '全目录无满足候选准入的在册 L4（无属性集重合、无目录表名族）'
            elif len(top['minor']) < TH_MINOR:
                reason = f"长名字段重合 {len(top['minor'])} < {TH_MINOR}（仅通用短词撞车，不构成实质证据）"
            elif top['attr'] < TH_ATTR_MID:
                reason = f"属性集语义分 {top['attr']:.2f} < 中置信线 {TH_ATTR_MID}"
            elif top['ci'] < TH_CI:
                reason = f"实质字段重合 {top['ci']} < 定挂下限 {TH_CI}"
            else:
                m = top['comp'] - (cands[1]['comp'] if len(cands) > 1 else 0)
                reason = f"缺第二证据（表名/表名族/同库既有）或 top1−top2 分差 {m:.2f} 不足"
            reason += reason_tail

            s5rows.append({
                '序号': len(s5rows) + 1,
                '数据库名': r['数据库名'],
                '表英文名称': r['表英文名称'],
                '表中文名称': r['表中文名称'],
                '所属BI业务项': r['所属BI业务项'],
                '建议L1': l1,
                '建议L2': l2,
                '处置类': final,
                '字段数': len(fields[key]['en']),
                '最优候选': top['entity'] if top else '（无）',
                '最优候选综合分': f"{top['comp']:.4f}" if top else '0.0000',
                '最优候选属性集分': f"{top['attr']:.4f}" if top else '0.0000',
                '最优候选证据类型': '+'.join(sorted(top['ev'])) if top else '（无）',
                '候选Top3（含分值）': top3,
                '落选原因': reason,
                '证据明细': evidence_text(top, reg614) if top else
                            f'全目录 {len(ent)} 个在册 L4 均无属性集重合；'
                            f'本表业务字段={sorted(mk_cn(fields[key]["cn"]))[:8]}',
                '移交层级': S5_HANDOVER,
            })

    # ── 转S5 清单追加：3 张 dict 引用行＋片3 41 行＋降级 8 行（键集与主件闭合） ──
    for key in sorted(OVERLAP_ADOPT):
        if a22[key]['S2处置类'] == 'T2':
            s5rows.append(a22_s5_row(key, a22, len(s5rows) + 1,
                                     len(fields[key]['en'])))
    for s5 in p3s5:
        s5rows.append(p3_s5_row(s5, len(s5rows) + 1))
    by_key = {(x['数据库名'], x['表英文名称']): x for x in rows}
    for key in sorted(DOWNGRADE_185):
        s5rows.append(downgrade_s5_row(by_key[key], key, len(s5rows) + 1))

    cols = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
            '处置类', '处置类来源片', '终裁值列名', '是否非业务表', '字段数', '挂靠型', '源片',
            '与2.2批重叠', '片3来源',
            'L4候选', '候选来源', '置信度', '证据指针', '是否出流程', '是否转S5',
            '候选L3锚', '候选Top3（备查）', '采纳候选证据类型', '2.2批结论引用']
    with open(OUT_MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    s5cols = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
              '处置类', '字段数', '最优候选', '最优候选综合分', '最优候选属性集分',
              '最优候选证据类型', '候选Top3（含分值）', '落选原因', '证据明细', '移交层级']
    with open(OUT_S5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=s5cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(s5rows)

    fixed = sum(1 for x in rows if x['L4候选'] and x['是否转S5'] == '否')
    print(f'[WRITE] {os.path.basename(OUT_MAIN)} {len(rows)} 行')
    print(f'[WRITE] {os.path.basename(OUT_S5)} {len(s5rows)} 行')
    print('[终裁处置分布]', dict(stat_flow), '合计', sum(stat_flow.values()))
    print('[出流程]', sum(1 for x in rows if x['是否出流程'] == '是'), '／[进匹配面]', in_flow)
    print('[置信度分布]', dict(stat_level))
    print(f'[定挂] {fixed} ／[转S5] {sum(1 for x in rows if x["是否转S5"] == "是")}')
    print(f'[片3] 置换 {len(substituted)+len(downgraded)} 行（其中降级 {len(downgraded)}）'
          f'／[2.2批引用回填] {len(adopted)} 行')
    print(f'[采纳] {hit_rows}/{in_flow} · 仅表名命中 {nameonly_hits} · R-A30 拦下「仅表名」{nameonly_blocked} 表')
    return dict(rows=rows, s5rows=s5rows, stat_flow=stat_flow, stat_level=stat_level,
                hit_rows=hit_rows, nameonly_hits=nameonly_hits,
                nameonly_blocked=nameonly_blocked, in_flow=in_flow, ent=ent, s2=s2)


if __name__ == '__main__':
    main()
