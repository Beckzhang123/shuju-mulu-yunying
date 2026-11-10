# -*- coding: utf-8 -*-
"""
第2.4批 S3 目录语义匹配（L4 归属候选）· 片B+C 合并（retail_pms 56 ＋ mdm/shop/零散 70 ＝ 126 表）
任务：MUL-262（父 MUL-227 第2.4批跨域挂载）｜执行席 flex-executor-1（机动席·临时授权）
规则版本：K16@4c261fd（R-A28／R-A30／R-A39／R-A42／R-N1／R-N4／R-N5／R-N14）｜SP@3ab0dfe（SP2/SP3）
输入基线：S2 片B @47490ce（56×17）＋ S2 片C @6dd472e（70×17）；S0 @e7ad724；S1 @9b212cc；
          沿袭引用 2.2 批 S3 @c9b555a（4 表）／2.3 批 S3 @8366c6f（2 表）
读入纪律：R-U17 —— 全部输入件走 `git show <commit>:<path>` 读 commit 对象，**不读工作树**。

三件事
  1) 沿袭面 6 表：mdm_db 2 表引用 2.3 批 S3@8366c6f；shop_ms_se 4 表引用 2.2 批 S3@c9b555a
     （R-N1/R-A9：不重判、不新名、逐表带前批证据指针原文）
  2) 新面 120 表：五类证据加权，出 Top3＋置信度；R-A30 禁表名自证（仅表名命中不成立候选）
  3) SP3：证据不足以定挂 → 状态唯一钉「转S5终裁中」，状态列取值限定六值白名单

口径纪律（与片A逐字同源，跨片一致性资产，本片不增删）
  E1 终裁取列：本片终裁列＝`终裁处置`；`处置类(R-A21)`／`非业务判定` 为非终裁列。
      片B@47490ce 列名为 `处置类(R-A21)`／`非业务判定(R-A19)`，片C@6dd472e 为 `处置类(R-A21)`／
      `非业务判定`——本脚本以**列位归一**读取，不按列名字面。EXCLUDE 才出流程，T1/T2/NORMAL 一律进匹配面
  R-A30 实质口径：采纳依据必须给「L3 名＋L4 名＋属性匹配数」；仅表名命中计入分母、不得成立候选。
      **本片在每一行的证据指针末尾追加「阈判据」＋「改判反例」两段**（派发单硬门3：
      片A 因「零证据判转S5」被要求补判据，本片逐行给阈值来历与反例，不留裸结论）
  R-N14：字典类（code+name+sort 三件套）与关系型配置（零度量＋双外键）不建 L4，挂上级 → 宿主 L4 交 S5
  R-A42：时点副本表（_his 等）各自成行，挂主表同一 L4，不另立实体
  R-N20：在册路径 L3 取值＝路径**末段**（非 seg[3]），本脚本 L3 仅作证据展示，不做掩码取段
"""
import csv
import collections
import hashlib
import io
import os
import re
import difflib
import subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')

OUT_MAIN = os.path.join(PROD, 'S3_L4归属候选_片BC.csv')
OUT_AUD = os.path.join(AUD, 'S3_片BC_自证件_快速版.csv')
OUT_SCRIPT = os.path.join(AUD, 'S3_片BC_执行脚本.py')
OUT_ASSERT = os.path.join(AUD, 'S3_片BC_断言.py')
OUT_NOTE = os.path.join(AUD, 'S3_片BC_审计说明.md')

# ── 输入件（commit 锚定 + md5 锁定；漂移即中止）────────────────────────────────
PIN_S2B = ('47490ce', '20261110_第2.4批_跨域挂载/产物/S2_表画像_片B_pms.csv',
           '0907f686087ab801dfef04b6cc21420c')
PIN_S2C = ('6dd472e', '20261110_第2.4批_跨域挂载/产物/S2_表画像_片C_mdm零散.csv',
           '4ec9999a5a893c300b091292f845c354')
PIN_S0 = ('e7ad724', '20261110_第2.4批_跨域挂载/产物/S0_域剖面分派表.csv',
          '0f7149b02d065f0a67a3c60ff1ade495')
PIN_S1 = ('9b212cc', '20261110_第2.4批_跨域挂载/产物/S1_注释补全.csv',
          'faa6cfbdfce3fa48905a7b014230840e')
PIN_A22 = ('c9b555a', '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv',
           '8be26c3c76b4c123f47a831651142929')
PIN_A23 = ('8366c6f', '20261109_第2.3批_跨域挂载/产物/S3_L4归属候选.csv',
           '9a909a36c14628a2a8aa23125baa915e')

# 三源目录（共享知识资产，只读；md5 记录，漂移须报备）
MD5_CAT014 = '7a314607fa0f5209d9dd62731e54f8eb'
MD5_CATK04 = '898e2b38ff48f645a4a4d1ee743d21bd'
MD5_REG614 = '6b90e1cd8809e231a009f86fd9906dbf'
CAT014 = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
CATK04 = os.path.join(ROOT, '04_知识/业务数据目录_混合20261103.xlsx')
REG614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')

# ── 阈值（全部进自证件，可复算；与片A逐字相同＝跨片一致性资产）────────────────
TH_ATTR_HI = 0.42      # 属性集实质分：高置信线（在册 L4 采纳）
TH_ATTR_MID = 0.28     # 属性集实质分：中置信线（候选保留·颗粒度交 S5）
TH_ATTR_WEAK = 0.12    # 属性集实质分：弱证据线（仅可作 Top3 备查）
TH_LONG = 4            # 实质重合字段中「长名」（≥4 字）计数下限
TH_CI = 3              # 实质中文字段重合数下限
TH_MARGIN = 0.05       # top1−top2 分差（高置信）
TH_NAME_ONLY_MAX = 0.05  # R-A30：仅表名承重行 ÷ 有候选行 上限
MAX_DF = 30            # 通用词线：字段在 >30 个在册 L4 中出现 → 不构成实质属性证据

# SP3 状态列六值白名单（派发单硬门 1）
STATUS_WHITELIST = ['新建候选', '新建L3候选', '新建L4候选', '在册L4',
                    'EXCLUDE出流程（不建 L4）', '转S5终裁中']
BANNED = ['转S5待定', '待人工', '暂缓', '挂起']  # 禁词清单（BANNED）＃豁免 ——定义性出现，扫描时按本行自识别

# ── 词根归并（与 2.3 批 / 片A 同表，跨批一致性资产）──────────────────────────
SYN = [
    ('检测', '检'), ('检验', '检'), ('质检', '检'), ('检查', '检'), ('稽查', '检'),
    ('抽检', '检'), ('验货', '检'), ('复检', '检'),
    ('测试', '测'), ('试验', '测'), ('实验', '测'),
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
    ('序号', '序'), ('排序', '序'),
    ('地址', '址'), ('地点', '址'), ('位置', '址'),
    ('状态', '态'), ('情况', '态'),
]

SKEL_RAW_CN = ['主键', '自增', 'id', '主键id', '自增id', '行id', '用户id', '创建人', '创建者',
               '建档人', '创建时间', '建档时间', '修改人', '修改时间', '更新人', '更新时间',
               '最后修改人', '最后修改时间', '记录更新时间', '备注', '删除标识', '删除状态',
               '是否删除', '租户id', '图片', '创建时', '修改时', '更新时', '状态', '序号',
               '时间序列', '创建人工号', '创建人姓名', '最后修改人工号', '最后修改人姓名',
               '版本号', '时间戳', '操作日志', '逻辑删除标记', '启用状态']
SKEL_EN = {
    'id', 'user_id', 'creator', 'create_user', 'update_user', 'create_time', 'create_user_id',
    'update_user_id', 'modifier', 'modify_time', 'update_time', 'remarks', 'remark', 'status',
    'enable_flag', 'created_time', 'updated_time', 'create_by', 'update_by', 'is_deleted',
    'delete_flag', 'del_flag', 'sort', 'sort_no', 'version', 'tenant_id', 'picture',
}
NAME_SUFFIX = ('主表', '主信息', '信息', '表', '数据', '记录', '资料')
REL_RE = re.compile(r'(correlation|_contrast|related_parties|_relation$|_rel$|_dtl$|_detail$)')
SNAP_RE = r'(_lwh_\d{8}|_bk\d{6,8}|_\d{8}|_his$|_snap$|_history$|_backup$)'

S5_HANDOVER = ('S5 终裁（SP3：依据齐备才定挂；本项证据不足以定挂，'
               '随基线移交 S5 由 logic-modeler 在概念/逻辑建模中定论，不回流悬置）')


# ── 工具 ─────────────────────────────────────────────────────────────────────
def gitshow(commit, rel):
    out = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{rel}'],
                         capture_output=True, check=True).stdout
    return out


def read_csv_bytes(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def md5(b):
    return hashlib.md5(b).hexdigest()


def canon(x):
    x = re.sub(r'[（(].*?[)）]', '', x or '')
    x = re.sub(r'[：:，,；;、\s\|/\\\-_.%*]', '', x).lower()
    for a, b in SYN:
        x = x.replace(a, b)
    return x


SKEL_CN = {canon(x) for x in SKEL_RAW_CN}


def mk_cn(cn_set):
    out = set()
    for c in cn_set:
        x = canon(c)
        if x and len(x) >= 2 and x not in SKEL_CN:
            out.add(x)
    return out


def mk_en(en_set):
    out = set()
    for e in en_set:
        x = (e or '').strip().lower()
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


# ── 目录载入（三源合并成一个 L4 实体索引）────────────────────────────────────
def load_catalogs():
    import openpyxl
    ent = collections.defaultdict(lambda: {
        'cn': set(), 'en': set(), 'paths': set(), 'l3': set(),
        'db': collections.Counter(), 'tabs': set(), 'tabdbs': collections.defaultdict(set)})

    def add(name, cn, en, path, db, tab, l1, l2, l3):
        if not name:
            return
        s = ent[name]
        if cn:
            s['cn'].add(str(cn).strip())
        if en:
            s['en'].add(str(en).strip().lower())
        if path:
            s['paths'].add(str(path).strip())
        if l3:
            s['l3'].add((l1 or '', l2 or '', l3))
        if db:
            s['db'][db] += 1
            if tab:
                tn = str(tab).strip().lower()
                s['tabs'].add(db + '.' + tn)
                s['tabdbs'][tn].add(db)

    wb = openpyxl.load_workbook(CAT014, read_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        p = [x for x in (r[0] or '').split('/') if x]
        add((r[1] or '').strip(), r[8], r[9], r[0],
            (r[22] or '').strip(), r[24],
            p[1] if len(p) > 1 else '', p[2] if len(p) > 2 else '', p[3] if len(p) > 3 else '')
    wb.close()

    wb = openpyxl.load_workbook(CATK04, read_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        add((r[4] or '').strip(), r[11], r[12], None,
            (r[23] or '').strip(), r[25], r[0], r[1], r[3])
    wb.close()
    return ent


def load_614():
    import openpyxl
    wb = openpyxl.load_workbook(REG614, read_only=True)
    ws = wb.worksheets[0]
    l3 = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        n = (r[6] or '').strip()
        if n:
            l3[n] = ((r[0] or '').strip(), (r[2] or '').strip())
    wb.close()
    return l3


def load_fields(s1_rows):
    """(库,表) → 业务字段词汇（中/英）。剔除骨架字段后即为实质属性面。"""
    tab = collections.defaultdict(lambda: {'cn': set(), 'en': set(), 'rows': 0})
    for r in s1_rows:
        k = (r['数据库名'], r['表名'])
        tab[k]['rows'] += 1
        if r['字段中名']:
            tab[k]['cn'].add(r['字段中名'].strip())
        if r['字段英文名']:
            tab[k]['en'].add(r['字段英文名'].strip())
    return tab


def check_refs():
    """引用件逐件 git show + md5 校验；任一漂移即中止（R-U17）。"""
    pins = []
    for lbl, (commit, rel, want) in [('S2片B@' + PIN_S2B[0], PIN_S2B), ('S2片C@' + PIN_S2C[0], PIN_S2C),
                                     ('S0@' + PIN_S0[0], PIN_S0), ('S1@' + PIN_S1[0], PIN_S1),
                                     ('2.2批S3@' + PIN_A22[0], PIN_A22), ('2.3批S3@' + PIN_A23[0], PIN_A23)]:
        raw = gitshow(commit, rel)
        got = md5(raw)
        if got != want:
            raise SystemExit(f'[ABORT] 引用件漂移：{lbl} md5 {got} ≠ 锁定 {want}；'
                             f'上游已变更，引用结论须重新对账后再跑（报 catalog-lead）')
        pins.append((lbl, got))
    for path, want, lbl in [(CAT014, MD5_CAT014, '业务目录.xlsx(014)'),
                            (CATK04, MD5_CATK04, '业务数据目录_混合20261103.xlsx(K04)'),
                            (REG614, MD5_REG614, '业务对象20261105.xlsx(614)')]:
        got = md5(open(path, 'rb').read())
        if got != want:
            raise SystemExit(f'[ABORT] 目录锚点漂移：{lbl} md5 {got} ≠ 锁定 {want}（报 catalog-lead）')
    print(f'[REF] 六件输入 blob md5 全部命中；三源目录 md5 命中（014/K04/614）')
    return pins


def check_prev_rows():
    for p in (OUT_MAIN, OUT_AUD):
        assert os.path.dirname(p) in (PROD, AUD), f'越界写入 {p}'


# ── 匹配引擎（与片A逐字同源）────────────────────────────────────────────────
def build_df(EC):
    df = collections.Counter()
    for _, fs in EC.items():
        for f in fs:
            df[f] += 1
    return df


def evaluate(row, fset, ent, EC, EE, l1, l2, df, max_df):
    db, tbl = row['数据库名'], row['表英文名称']
    cn = mk_cn(fset['cn'])
    en = mk_en(fset['en'])
    bi, cnn = row['所属BI业务项'], row['表中文名称']
    pair_key = (db + '.' + tbl).lower()
    bare = tbl.lower()

    elig, nameonly = [], []
    for e, ec in EC.items():
        if not ec:
            continue
        ee = EE[e]
        inter = cn & ec
        ci = len(inter)
        ei = len(en & ee)
        cont = ci / len(cn) if cn else 0.0
        jc = ci / len(cn | ec) if cn and ec else 0.0
        je = ei / len(en | ee) if en and ee else 0.0
        inter_rare = {f for f in inter if df.get(f, 0) <= max_df}
        rci = len(inter_rare)
        wsum = sum(1.0 / (1.0 + df.get(f, 0)) for f in cn)
        whit = sum(1.0 / (1.0 + df.get(f, 0)) for f in inter_rare)
        idf_cov = (whit / wsum) if wsum else 0.0
        attr = 0.26 * cont + 0.24 * jc + 0.38 * idf_cov + 0.12 * je
        nm = max(name_sim(bi, e), name_sim(cnn, e))
        v = ent[e]
        path = 1.0 if (l1, l2) in {(a, b) for a, b, _ in v['l3']} else 0.0
        dbhit = 1.0 if v['db'].get(db, 0) > 0 else 0.0
        fam_pair = pair_key in v['tabs']
        fam_name = bare in v['tabdbs']
        fam = 1.0 if (fam_pair or fam_name) else 0.0

        ev = set()
        if rci >= 2:
            ev.add('属性集')
        if path:
            ev.add('目录路径')
        if dbhit:
            ev.add('同库既有')
        if fam:
            ev.add('目录表名族')
        if nm >= 0.50:
            ev.add('表名')
        if not ev:
            continue

        long_ = sorted(x for x in inter_rare if len(x) >= TH_LONG)
        comp = (0.55 * attr + 0.20 * nm + 0.10 * path + 0.08 * dbhit + 0.07 * fam)
        rec = dict(entity=e, attr=attr, cont=cont, jc=jc, je=je, ci=ci, ei=ei, nm=nm,
                   idf_cov=idf_cov, rci=rci,
                   path=path, db=dbhit, fam=fam,
                   fam_src='pair' if fam_pair else ('name' if fam_name else ''),
                   fam_dbs=sorted(v['tabdbs'].get(bare, set())),
                   ev=ev, comp=comp, n_cn=len(cn), n_en=len(en),
                   inter=sorted(inter_rare), minor=long_,
                   db_rows=v['db'].get(db, 0), paths=sorted(v['paths'])[:2],
                   l3=sorted(v['l3']),
                   l1s=sorted({x[0] for x in v['l3'] if x[0]}),
                   l2s=sorted({(x[0], x[1]) for x in v['l3'] if x[0]}))
        (elig if (ev - {'表名'}) else nameonly).append(rec)

    elig.sort(key=lambda x: (-(1 if x['rci'] >= 2 else 0), -x['comp'], -x['attr'], x['entity']))
    return elig, nameonly


def confidence(top, second):
    if not top:
        return '—'
    margin = (top['comp'] - second['comp']) if second else 1.0
    second_ev = (top['nm'] >= 0.50 or top['fam'] > 0 or top['db'] > 0 or top['path'] > 0)
    if top['rci'] >= 8 and len(top['minor']) >= 4 and second_ev and margin >= TH_MARGIN:
        return '高'
    if top['rci'] >= 4 and len(top['minor']) >= 2:
        return '中'
    return '低'


def evidence_text(t):
    if not t:
        return ''
    anc = ''
    for p in t['paths']:
        segs = [x for x in p.split('/') if x]
        if len(segs) >= 4:
            anc = '/'.join(segs[1:4])
            break
    if not anc and t['l3']:
        anc = '/'.join(t['l3'][0])
    if t['fam'] > 0 and t['fam_src'] == 'name':
        fam_txt = ('目录表名族命中（表名级·目录登记库＝' + '、'.join(t['fam_dbs'])
                   + '，与本表物理库不同）')
    elif t['fam'] > 0:
        fam_txt = '目录表名族命中（库.表 对键）'
    else:
        fam_txt = '目录表名族未命中'
    parts = [
        f"目录侧 L3「{anc or '—'}」/ L4「{t['entity']}」",
        f"属性实质重合 {t['rci']} 项（全量交集{t['ci']}·业务字段{t['n_cn']}·覆盖比{t['cont']:.2f}"
        f"·J中文{t['jc']:.2f}·IDF覆盖{t['idf_cov']:.2f}·J英文{t['je']:.2f}·合分{t['attr']:.2f}）",
        ('重合字段=' + '、'.join(t['minor'][:8])) if t['minor'] else '无长名字段重合',
        f"目录路径{'命中' if t['path'] else '未命中'}",
        f"同库既有登记{t['db_rows']}行" if t['db'] > 0 else '同库无既有登记',
        fam_txt,
        f"名称相似{t['nm']:.2f}",
        '证据类型=' + '+'.join(sorted(t['ev'])),
    ]
    if t['paths']:
        parts.append('在册路径=' + t['paths'][0])
    return '；'.join(parts)


def top3_text(cands):
    return ' | '.join(f"{c['entity']}({c['comp']:.2f})" for c in cands[:3]) or '—'


def threshold_note(top, kind):
    """逐行阈值来历＋改判反例（派发单硬门3：禁裸结论）。"""
    if top:
        basis = (f"阈判据：最优候选「{top['entity']}」属性实质分 attr={top['attr']:.3f}、"
                 f"实质重合 rci={top['rci']}、长名重合 {len(top['minor'])}、合分 {top['comp']:.3f}；"
                 f"门槛＝高置信 attr≥{TH_ATTR_HI}∧rci≥8∧长名≥{TH_LONG}∧第二证据∧top1−top2≥{TH_MARGIN}；"
                 f"中置信 rci≥4∧长名≥2；属性集证据起算 rci≥2（MAX_DF={MAX_DF}）")
        if kind == 'noattr':
            basis += (f"；本例 rci={top['rci']}<2 ⇒ 不构成属性集证据（R-A30：仅表名/路径/同库不成立候选）"
                      f"；改判反例＝若该候选与本表出现≥2 项 df≤{MAX_DF} 的实质中文字段重合，"
                      f"或目录侧出现「{top.get('db','')}」库.表对键登记，则可升为候选")
        elif kind == 'mid':
            basis += (f"；本例 attr={top['attr']:.3f} 未达高置信线 {TH_ATTR_HI}（或 rci/长名/分差不足）"
                      f"⇒ 只作候选保留，颗粒度交 S5；改判反例＝若 attr 升至≥{TH_ATTR_HI} 且 rci≥8、"
                      f"长名≥{TH_LONG}、top1−top2≥{TH_MARGIN}，则升「在册L4」")
        elif kind == 'low':
            # 事实优先：低置信的成因有两条（attr 不足 / attr 够但 rci·长名不足），
            # 措辞必须与实际实测值一致，不得一律写「attr<阈值」。
            if top['attr'] >= TH_ATTR_MID:
                basis += (f"；本例 attr={top['attr']:.3f} 已达中置信线 {TH_ATTR_MID}，"
                          f"但实质重合 rci={top['rci']}<4 或长名 {len(top['minor'])}<2 ⇒ 中置信不成立，"
                          f"证据链偏弱；改判反例＝若 rci 升至≥4 且长名≥2，则升「中置信·候选保留」")
            else:
                basis += (f"；本例 attr={top['attr']:.3f} < 中置信线 {TH_ATTR_MID} 且 rci={top['rci']}<4"
                          f" ⇒ 证据链不足"
                          f"；改判反例＝若出现≥2 项 df≤{MAX_DF} 的实质字段重合（当前 rci={top['rci']}）"
                          f"或 attr 升至≥{TH_ATTR_MID}，则转候选保留")
    else:
        basis = (f"阈判据：全目录在册 L4 中无可召回候选（候选集为空）；门槛＝属性集起算 rci≥2、"
                 f"高置信 attr≥{TH_ATTR_HI}、中置信 attr≥{TH_ATTR_MID}；改判反例＝若本表任一业务字段"
                 f"与某在册 L4 出现≥2 项 df≤{MAX_DF} 的实质中文重合，或目录侧登记该表（库.表 对键），"
                 f"则该实体进入候选集")
    return basis


def t2_note(top, conf, layer):
    """T2 行的阈值说明。

    T2 的挂靠判定依据是 **S2 的 R-N14 形态判据（判据层）**，不是属性集分数——
    R-N14 明文「关系型不受段1 ②门槛约束」，故属性分不构成 T2 行的准入/否决条件；
    属性分在此只作为「宿主候选强弱」的参考，宿主仍由 S5 定。故此处不套用 T4 的
    attr/rci 门槛话术（套用会写出与本行结论相反的表述）。
    """
    if not top:
        return (f'阈判据：本行为 R-N14 T2 挂靠，准入依据＝S2 判据层「{layer}」（形态证据，'
                f'非属性分）；全目录无可召回宿主候选 ⇒ 宿主 L4 留空交 S5；'
                f'改判反例＝若该表出现业务主体键＋度量（R-A45 NORMAL 字段面特征）则 S2 须回炉改判，'
                f'本行随之转入匹配面')
    return (f'阈判据：本行为 R-N14 T2 挂靠，准入依据＝S2 判据层「{layer}」（形态证据，非属性分；'
            f'R-N14 明文关系型不受属性数门槛约束）；候选「{top["entity"]}」属性实质分 '
            f'attr={top["attr"]:.3f}／实质重合 rci={top["rci"]}／置信度={conf} 仅作**宿主候选强弱参考**，'
            f'宿主仍由 S5 指定；改判反例＝若该表出现业务主体键或可归到具体业务事项的度量'
            f'（R-A45「有业务主体键或业务度量 → NORMAL」），则 S2 终裁应由 T2 改判 NORMAL，'
            f'本行随之转入 T4/T5 判定（当前 S2 判据层「{layer}」为零度量形态，不成立该反例）')


def rn5_name(cn):
    """R-N5：新建 L4 名只允许中文/英文/数字/下划线；整串在册时原样保真（R-N6 ①）。"""
    s = (cn or '').strip()
    if s in REGISTERED:
        return s
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = re.sub(r'[^一-龥A-Za-z0-9_]', '', s)
    return s or (cn or '').strip()


REGISTERED = set()


def rn4_flag(t, l1, l2):
    """R-N4：候选在册但域归属与本表不同 → R-N1「旧名优先」不适用，跨域挂载须人工终审。"""
    if not t:
        return '', ''
    if not t['l2s']:
        return '域未知', '候选在册路径缺 L1/L2，无法核域'
    if (l1, l2) in t['l2s']:
        return '', ''
    if any(a == l1 for a, _ in t['l2s']):
        return '同域跨主题', f'候选在册在 {t["l2s"][:2]}，与本表 {l1}/{l2} 同 L1 不同 L2'
    return '跨域', f'候选在册 L1={"/".join(t["l1s"])}，与本表 {l1}/{l2} 不同域'


# ── 逐表判定 ─────────────────────────────────────────────────────────────────
def judge(row, fset, ent, EC, EE, l1, l2, inh, df, max_df, prior=None):
    db = row['数据库名']
    tbl = row['表英文名称']
    final = row['终裁处置']

    # ① EXCLUDE：出流程（K16 唯一的出流程类）
    if final == 'EXCLUDE':
        return dict(
            cand='（出流程）', top3='—', c1='不适用', c2='不适用', c3='不适用',
            channel='EXCLUDE出流程',
            advice=(f"终裁处置=EXCLUDE → 按 R-A21 不挂载、出排除清单；非业务判定={row['已废止信号']}；"
                    f"判据层={row['判据层']}；理由=「{(row['排除理由'] or row['仲裁依据'] or '—').strip()[:120]}」"),
            status='EXCLUDE出流程（不建 L4）',
            ev=(f"判据层={row['判据层']}（附件元数据类）；字段数={row['字段数']}；"
                f"是否非业务表={row['是否非业务表']}；R-A30 不适用（本表不出匹配面，"
                f"不占用候选分母，也不产生任何 L4 归属建议）；"
                f"阈判据：EXCLUDE 不进匹配面、无属性阈值可套（R-A21 四类处置中唯一出流程类）；"
                f"改判反例＝若 S2 终裁改为 NORMAL/T1/T2（即出现业务主体键或业务度量，"
                f"非技术中间态/非空壳），则本行转入匹配面并按 T4/T5 阈值重判；"
                f"本行源头判据原文：「{(row['排除理由'] or row['仲裁依据'] or '—').strip()[:100]}」"))

    # ② 沿袭面 6 表：引用前批结论，不重判
    if (db, tbl) in inh:
        src, cand, conf, chan_src, extra = inh[(db, tbl)]
        return dict(
            cand=cand, top3='—', c1=conf, c2='—', c3='—',
            channel=f'引用{src}',
            advice={'新建L4候选': f'引用{src}结论：无在册同构实体，定名依表中文名语义；R-N1 无旧名可复用；终审交人工（本批不重判）',
                    '在册L4': f'引用{src}结论：属性集证据成立，挂既有实体（本批不重判）',
                    }.get(row['SP3_推断'], f'引用{src}未定挂结论：证据不足以定挂，随前批移交 S5 终裁（本批不重判）'),
            status=row['SP3_推断'],
            ev=extra)

    # ③ R-A42：时点副本族 → 各自成行，挂主表同一 L4
    snap = re.search(SNAP_RE, tbl)
    if snap:
        base = re.sub(SNAP_RE, '', tbl)
        if prior and base in prior:
            m = prior[base]
            return dict(
                cand=m['cand'], top3=m['top3'], c1=m['c1'], c2=m['c2'], c3=m['c3'],
                channel='R-A42时点副本·随主表同一结论',
                advice=(f'R-A42 时点副本（{snap.group(1)}）：各自成行、不新建 L4，'
                        f'结论随主表 {base} 同一 L4；变更说明须标「{base} 主表的时点副本」'),
                status=m['status'],
                ev=(f'R-A42 时点副本族判据：表名命中 {snap.group(1)}，主表={base}（本批同片在册）；'
                    f'本行结论逐字随主表，不独立判定；副本与主表字段集须逐对 diff（R-A35 方法论保留）；'
                    f'主表判据：{m["ev"]}；阈判据：副本不独立过阈值，随主表；'
                    f'改判反例＝若副本与主表字段集逐对 diff≠0 且新增业务主体键，则须单独判是否为新实体'))
        return dict(
            cand='（同主表 L4）', top3='—', c1='—', c2='—', c3='—',
            channel='R-A42时点副本·主表不在本片',
            advice=(f'R-A42 时点副本（{snap.group(1)}）：主表 {base} 不在本片，'
                    f'挂载点随主表 L4 由 S5 在全局收口时指定'),
            status='转S5终裁中',
            ev=(f'R-A42 时点副本族判据：表名命中 {snap.group(1)}，主表={base} 不属本片 126 表；'
                f'不新建 L4，挂主表同一 L4（R-A35 方法论保留逐对 diff）；'
                f'阈判据：主表缺席 ⇒ 无同源阈值可过；改判反例＝主表在本片出现则逐字随主表'))

    cands, nameonly = evaluate(row, fset, ent, EC, EE, l1, l2, df, max_df)
    top = cands[0] if cands else None
    second = cands[1] if len(cands) > 1 else None
    third = cands[2] if len(cands) > 2 else None
    conf1 = confidence(top, second)
    conf2 = confidence(second, third) if second else '—'
    conf3 = '低' if third else '—'
    body_cn = len(mk_cn(fset['cn']))

    # R-N14：字典类 / 关系型配置 → 不建 L4，挂上级（宿主交 S5）
    if final == 'T2':
        kind = ('字典类（code+name+sort 三件套、零度量）' if row['判据层'] in (
            'L3-字典三件套', 'L3-规则配置') else '关系型配置/规则（零度量、双外键或规则键）')
        t = top if (top and conf1 in ('高', '中')) else None
        return dict(
            cand=t['entity'] if t else '（T2 挂靠·宿主 L4 由 S5 指定）',
            top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T2挂靠·R-N14不建L4',
            advice=(f'R-N14 {kind}：不建 L4、不建 L3，作所属对象属性/关系挂上级；'
                    f'宿主 L4 由 S5 在概念建模中指定（本表不产生新实体）'),
            status='转S5终裁中',
            ev=(f'R-N14 分流判据：判据层={row["判据层"]}；终裁处置=T2；'
                + (evidence_text(top) if top else '全目录无属性实质重合候选（骨架字段剔后业务字段过少）')
                + '；T2 挂靠语义：L4 槽位挂所属对象，宿主由 S5 指定；R-N14 不受属性数门槛约束'
                + '；' + t2_note(top, conf1, row['判据层'])))

    # T1：报告/JSON 内容表 → 挂所述业务对象
    if final == 'T1':
        return dict(
            cand=top['entity'] if (top and conf1 in ('高', '中')) else '（T1 挂靠·所述对象由 S5 指定）',
            top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T1挂靠（K16 报告数据·进匹配面）',
            advice=('K16 T1 报告数据：不建 L3，L4 挂靠/新建于所述业务对象之下；'
                    '本表仅含记录主键＋报告本体（JSON），属性面无法支撑对象存在性证明 → 宿主交 S5'),
            status='转S5终裁中',
            ev=('T1 判据：判据层=' + row['判据层'] + '；字段数=' + row['字段数'] + '（仅主键+JSON 本体）；'
                + (evidence_text(top) if top else '全目录无属性实质重合候选（业务字段剔除后为空）')
                + '；' + threshold_note(top, 'low' if top else 'empty')))

    # ④ NORMAL：在册 L4 / 新建 L4 候选 / 转 S5
    direct = next((c for c in cands if c['fam'] > 0 and c['fam_src'] == 'pair'), None)
    if direct and (direct['attr'] >= TH_ATTR_MID or direct['rci'] >= 3):
        flag, why = rn4_flag(direct, l1, l2)
        if flag:
            return dict(
                cand=direct['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
                channel='T4沿用候选·R-N4跨域待终审',
                advice=(f'目录侧已把同库同名物理表登记在该 L4 名下（库.表 对键命中），但 {flag}：{why}。'
                        f'按 R-N4 同名跨域不等于旧名，R-N1 不适用 → 候选保留转 S5 人工终审'),
                status='转S5终裁中',
                ev=evidence_text(direct) + f'；【R-N4】{flag}——{why}，不适用 R-N1；'
                   + threshold_note(direct, 'mid'))
        return dict(
            cand=direct['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用既有L4·目录对键直挂',
            advice=(f'目录侧已把同库同名物理表登记在该 L4 名下（库.表 对键命中）且域归属一致，'
                    f'按 R-N1 旧名优先直接沿用，不新建实体；颗粒度（是否大筐）交 S5 复核'),
            status='在册L4', ev=evidence_text(direct) + '；' + threshold_note(direct, 'mid'))

    if top and conf1 == '高':
        flag, why = rn4_flag(top, l1, l2)
        if flag:
            return dict(
                cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
                channel='T4沿用候选·R-N4跨域待终审',
                advice=(f'属性实质重合 {top["rci"]} 项达高置信线，但 {flag}：{why}。'
                        f'按 R-N4 须比对概念而非名字 → 候选保留转 S5 人工终审'),
                status='转S5终裁中',
                ev=evidence_text(top) + f'；【R-N4】{flag}——{why}，不适用 R-N1；'
                   + threshold_note(top, 'mid'))
        return dict(
            cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用既有L4·属性集×第二证据互证',
            advice=('属性集实质重合达高置信线且具第二证据（路径/同库既有/表名族/表名），'
                    '域归属一致，按 R-N1 复用既有实体名，不新建'),
            status='在册L4', ev=evidence_text(top) + '；' + threshold_note(top, 'high'))

    if top and conf1 == '中':
        flag, why = rn4_flag(top, l1, l2)
        tail = f'；另 {flag}：{why}（R-N4 下须人工终审）' if flag else ''
        return dict(
            cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用候选·证据链偏弱（候选保留供 S5）',
            advice=('属性集实质重合达中置信线，但 top1−top2 分差或第二证据不足以定挂 → '
                    '候选保留并随证据移交 S5 复核颗粒度' + tail),
            status='转S5终裁中',
            ev=evidence_text(top) + (f'；【R-N4】{flag}——{why}' if flag else '')
               + '；' + threshold_note(top, 'mid'))

    any_meaningful = [c for c in cands if c['attr'] >= TH_ATTR_WEAK]
    # 「不覆盖证明」的措辞必须与实测一致：有 rci≥2 的候选时不得写「无实质属性重合」，
    # 只能写「有候选但属性分低于弱证据线」。二者都是「不构成可采纳候选」，但事实不同。
    hard_noattr = [c for c in cands if c['rci'] >= 2]
    if hard_noattr:
        never = (f'全目录 {len(ent)} 个在册 L4 中实质属性重合候选最高 '
                 f'rci={hard_noattr[0]["rci"]}（attr={hard_noattr[0]["attr"]:.3f}），'
                 f'低于弱证据线 {TH_ATTR_WEAK} ⇒ 不构成可采纳候选')
    else:
        never = f'全目录 {len(ent)} 个在册 L4 中无实质属性重合候选（实质中文字段重合<2）'

    # R-N14 关系型配置：零度量＋关联键为主 → 不建 L4，挂所属对象
    if REL_RE.search(tbl):
        host = next((c for c in cands if c['fam'] > 0 and c['fam_src'] == 'pair'), None)
        if host:
            return dict(
                cand=host['entity'], top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
                channel='R-N14关系型配置·挂目录在册宿主L4',
                advice=(f'R-N14 关系型配置：不新建 L4，作为 {host["entity"]} 的关系型实体挂靠'
                        f'（R-A7）；挂载点由目录对键（库.表）实登记确定，颗粒度交 S5 复核'),
                status='转S5终裁中',
                ev=(f'R-N14 形态判据：表名 {tbl} 属 correlation/related/contrast 族、业务字段 '
                    f'{body_cn} 项以关联键为主；宿主判定＝目录侧把 {db}.{tbl} 实登记在 L4'
                    f'「{host["entity"]}」名下（库.表 对键命中）；属性实质重合 {host["rci"]} 项'
                    f'（关系型零度量属正常，R-N14 不受属性数门槛约束）；'
                    + threshold_note(host, 'low')))
        return dict(
            cand='（关系型配置·挂所属对象）', top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
            channel='R-N14关系型配置·不建L4',
            advice=('R-N14 关系型配置形态（零度量、关联键为主、BI 为「对应/关联/目标」类）：'
                    '按 R-A7 判关系型实体，挂所属对象，不单独新建 L4；宿主 L4 由 S5 指定'),
            status='转S5终裁中',
            ev=(f'R-N14 形态判据：表名 {tbl} 属 correlation/related/contrast 族；'
                f'业务字段 {body_cn} 项且以关联键为主；{never}；'
                'R-N14 性质：关系型不受「属性数<8」门槛约束，仍须由 S5 指定宿主；'
                + threshold_note(top, 'low' if top else 'empty')))

    # T5 新建 L4 候选：字段面足以成实体 ∧ 全目录无同构宿主（附不覆盖证明）
    if body_cn >= 8 and not any_meaningful:
        return dict(
            cand=rn5_name(row['表中文名称']), top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
            channel='T5新建L4候选·无在册同构实体',
            advice=('T5 新建 L4 候选：不覆盖证明成立（全目录在册 L4 无实质属性重合），'
                    '且业务字段足以承载实体；按 R-N5 字符集命名后作新建申请，'
                    '**终审永交人工**（SP2：本席只出候选不判终审）'),
            status='新建L4候选',
            ev=(f'不覆盖证明：{never}；本表业务字段 {body_cn} 项（R-N14 单表单例门槛≥8 已过）；'
                f'BI=「{row["所属BI业务项"]}」；定名依据＝表中文名「{row["表中文名称"]}」'
                f'（R-N1 无旧名可复用，R-N5 字符集校验见自证件）；Top3 备查=' + top3_text(cands)
                + '；' + threshold_note(top, 'noattr' if top else 'empty')))

    if body_cn >= 3 and not any_meaningful:
        return dict(
            cand='（无候选）', top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='SP3转S5',
            advice=('R-A30 禁表名自证：全目录无实质属性重合候选，仅表名相似不构成对象存在性证据 → '
                    '转 S5 终裁（附全部证据）'),
            status='转S5终裁中',
            ev=(f'{never}；本表业务字段 {body_cn} 项（< R-N14 单表单例门槛 8）、'
                f'BI=「{row["所属BI业务项"]}」；'
                + ('Top3 备查=' + top3_text(cands) if cands else 'Top3 空')
                + '；' + threshold_note(top, 'noattr' if top else 'empty')))

    return dict(
        cand='（无候选）', top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
        channel='SP3转S5',
        advice=('属性证据为弱信号（< %.2f）或业务字段过少，无法证明对象存在性 → 转 S5 终裁' % TH_ATTR_MID),
        status='转S5终裁中',
        ev=(f'全目录 {len(ent)} 个在册 L4 中最优候选属性实质分 '
            f'{top["attr"]:.2f}（< 中置信线 {TH_ATTR_MID}）；本表业务字段 {body_cn} 项、'
            f'BI=「{row["所属BI业务项"]}」；Top3 备查=' + top3_text(cands)
            + '；' + threshold_note(top, 'low')))


COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
        '处置类', '是否非业务表', '字段数', '沿袭标记',
        'L4候选Top1', 'Top1置信度', 'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度',
        '候选Top3（含分值）', '匹配通道', '最终建议', 'SP3状态', '证据指针']


def norm_s2(rows, which):
    """S2 片B/C 列位归一并补 SP3 推断（沿袭行用）。"""
    out = []
    for i, r in enumerate(rows, 1):
        v = dict(r)
        # 非终裁列：B@47490ce 为 处置类(R-A21)/非业务判定(R-A19)；C@6dd472e 为 处置类(R-A21)/非业务判定
        v['已废止信号'] = (r.get('非业务判定(R-A19)') or r.get('非业务判定') or r.get('已废止信号(R-A19)') or '')
        v['排除理由'] = (r.get('排除理由') or r.get('排除理由(存档口径)') or '')
        v['_src'] = which
        out.append(v)
    return out


def build_inherit(a22_rows, a23_rows):
    """沿袭面 6 表 → {（库,表）: (来源批次, 候选名, 置信度, 前批通道, 证据指针文本)}。"""
    a22 = {(r['数据库名'], r['表英文名称']): r for r in a22_rows}
    a23 = {(r['数据库名'], r['表英文名称']): r for r in a23_rows}
    inh = {}
    for db, tbl in [('shop_ms_se', 'base_dict_list'), ('shop_ms_se', 'im_project'),
                    ('shop_ms_se', 'org_organ'), ('shop_ms_se', 'org_organ_region')]:
        r = a22[(db, tbl)]
        ch = r['通道']
        status = ('新建L4候选' if ch == 'T5新建L4候选'
                  else '在册L4' if ch == 'T4沿用既有L4' else '转S5终裁中')
        inh[(db, tbl)] = (
            f"2.2批@{PIN_A22[0]}", r['L4归属候选'], r['置信度'], ch,
            (f"【源自2.2批·引用不重判】2.2 批 S3@{PIN_A22[0]}（blob md5 {PIN_A22[2][:8]}…）"
             f"通道={ch}／候选类型={r['候选类型']}／置信度={r['置信度']}；"
             f"614锚点L3={r['614锚点L3'] or '—'}；2.2 证据指针原文：{r['证据指针']}；"
             f"阈判据：沿袭行不重过阈值（R-N1/R-A9），前批阈值来历见 2.2 批 S3 审计件；"
             f"改判反例＝若 S2 片C 终裁或字段面与本批核定不一致（S2 已注明本批字段面核定一致），"
             f"或该表所属 L3 子树新增同构在册 L4，才须回炉重判——本批判据层已核定无此情形"))
    for db, tbl in [('mdm_db', 'ecommerce_brand_detail_mdm_relation'), ('mdm_db', 'express_company')]:
        r = a23[(db, tbl)]
        inh[(db, tbl)] = (
            f"2.3批@{PIN_A23[0]}", r['L4候选'], r['置信度'], r['候选来源'],
            (f"【源自2.3批·引用不重判】2.3 批 S3@{PIN_A23[0]}（blob md5 {PIN_A23[2][:8]}…）"
             f"候选来源={r['候选来源']}／置信度={r['置信度']}／是否转S5={r['是否转S5']}／"
             f"候选L3锚={r['候选L3锚'] or '—'}；候选Top3（备查）={r['候选Top3（备查）']}；"
             f"2.3 证据指针原文：{r['证据指针']}；"
             f"阈判据：沿袭行不重过阈值（R-N1/R-A9），前批阈值来历见 2.3 批 S3 审计件；"
             f"改判反例＝若本批字段面相对 2.3 批出现主体键/度量新增（S2 片C 已核定 diff 仅"
             f"conversion_flag/tenant_no 之差，形态不变）才须回炉重判——本批核定无此情形"))
    return inh


def main():
    pins = check_refs()
    check_prev_rows()

    s2b = norm_s2(read_csv_bytes(gitshow(PIN_S2B[0], PIN_S2B[1])), 'B')
    s2c = norm_s2(read_csv_bytes(gitshow(PIN_S2C[0], PIN_S2C[1])), 'C')
    assert len(s2b) == 56, f'S2 片B 行数异常 {len(s2b)}'
    assert len(s2c) == 70, f'S2 片C 行数异常 {len(s2c)}'
    s2 = s2b + s2c

    s0 = {(r['数据库名'], r['表英文名称']): (r['建议L1数据域'], r['建议L2数据主题'])
          for r in read_csv_bytes(gitshow(PIN_S0[0], PIN_S0[1]))}
    s1 = read_csv_bytes(gitshow(PIN_S1[0], PIN_S1[1]))

    ent = load_catalogs()
    EC = {e: mk_cn(v['cn']) for e, v in ent.items()}
    EE = {e: mk_en(v['en']) for e, v in ent.items()}
    df = build_df(EC)
    REGISTERED.update(ent.keys())
    fields = load_fields(s1)
    inh = build_inherit(read_csv_bytes(gitshow(PIN_A22[0], PIN_A22[1])),
                        read_csv_bytes(gitshow(PIN_A23[0], PIN_A23[1])))

    # 沿袭行的 SP3 推断（judge 内按 inh 取值）
    for r in s2:
        k = (r['数据库名'], r['表英文名称'])
        if k in inh:
            src, cand, conf, ch, extra = inh[k]
            r['SP3_推断'] = ('新建L4候选' if ch == 'T5新建L4候选'
                             else '在册L4' if ch == 'T4沿用既有L4' else '转S5终裁中')

    # 两遍：先判主表（非时点副本），再判副本并使副本随主表同一结论（R-A42）
    ordered = ([r for r in s2 if not re.search(SNAP_RE, r['表英文名称'])]
               + [r for r in s2 if re.search(SNAP_RE, r['表英文名称'])])
    prior = {}
    rows = []
    seq = {(r['数据库名'], r['表英文名称']): i for i, r in enumerate(s2, 1)}
    stat_status = collections.Counter()
    stat_channel = collections.Counter()
    for i, r in enumerate(ordered, 1):
        key = (r['数据库名'], r['表英文名称'])
        l1, l2 = s0[key]
        fset = fields[key]
        assert fset['cn'] or r['终裁处置'] == 'EXCLUDE', \
            f'{r["表英文名称"]}: S1 字段词汇缺失（引用件漂移，回帖 catalog-lead）'
        d = judge(r, fset, ent, EC, EE, l1, l2, inh, df, MAX_DF, prior)
        if not re.search(SNAP_RE, r['表英文名称']):
            prior[((r['数据库名'], r['表英文名称'])[1])] = d
        rec = {
            '序号': str(seq[key]),
            '数据库名': r['数据库名'],
            '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'],
            '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1,
            '建议L2': l2,
            '处置类': r['终裁处置'],
            '是否非业务表': r['是否非业务表'],
            '字段数': r['字段数'],
            '沿袭标记': ({'B': '本批判定', 'C': '本批判定'}[r['_src']]
                         if key not in inh else
                         ('源自2.3批' if '@8366c6f' in inh[key][0] else '源自2.2批')),
            'L4候选Top1': d['cand'],
            'Top1置信度': d['c1'],
            'L4候选Top2': '',
            'Top2置信度': d['c2'],
            'L4候选Top3': '',
            'Top3置信度': d['c3'],
            '候选Top3（含分值）': d['top3'],
            '匹配通道': d['channel'],
            '最终建议': d['advice'],
            'SP3状态': d['status'],
            '证据指针': d['ev'],
        }
        parts = [p.strip() for p in d['top3'].split(' | ') if p.strip() and p.strip() != '—']
        rec['L4候选Top2'] = parts[1].rsplit('(', 1)[0] if len(parts) > 1 else ''
        rec['L4候选Top3'] = parts[2].rsplit('(', 1)[0] if len(parts) > 2 else ''
        rows.append((i, rec))
        stat_status[rec['SP3状态']] += 1
        stat_channel[rec['匹配通道']] += 1

    # 序号口径：片B 1-56，片C 57-126（保持 S2 分片次序，便于逐片对账；两遍判定的物理次序不回写序号）
    rows.sort(key=lambda x: x[0])
    rows = [rec for _, rec in rows]
    with open(OUT_MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    print(f'[REF] ' + '；'.join(f'{lbl}={h[:8]}…' for lbl, h in pins))
    print(f'[WRITE] {os.path.basename(OUT_MAIN)} {len(rows)} 行 × {len(COLS)} 列；目录实体 {len(ent)}')
    print('[SP3状态]', dict(stat_status), '合计', sum(stat_status.values()))
    print('[通道]', dict(stat_channel))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
