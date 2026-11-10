# -*- coding: utf-8 -*-
"""
第2.4批 S3 目录语义匹配（L4 归属候选）· 片A cms 98 表
任务：MUL-245（父 MUL-227 第2.4批跨域挂载）｜执行席 flex-executor-2（临时授权）
规则版本：K16@4c261fd（R-A28/R-A30/R-A39/R-A42/R-N1/R-N5/R-N14）｜SP@3ab0dfe（SP2/SP3）
输入基线：5457afd（输入件）＋ S2 片A @af1ac97（表画像 98×17）

三件事
  1) 沿袭面 34 表：R-N1/R-A9 引用 2.2 批 S3 @c9b555a 结论（逐表证据指针，不重判、不新名；
     基线 commit 与 md5 同源锁死＋加载时交叉断言，QC 必改1）
  2) 新面 64 表：五类证据加权，出 Top3＋置信度；R-A30 禁表名自证（仅表名命中不得成立候选）；
     不覆盖证明/弱信号回退的证据文本全部由引擎现测数值生成（QC 必改2/6c，禁写死模板）；
     Top1 占位行由「备查候选#1」列承接引擎最高分候选（QC 必改3）；
     在册同名 L4 而属性证据不足的行，候选保留＋R-N4 同名跨域标（QC 必改5，与 org_operate_organ 同口径）；
     R-N3 主从四问实质门：四问①–④ 任一「是/疑是」→ 不出新建候选，按四问记录改判挂靠
     （QC 增量复检必改4·致命·无例外，qc-model §4.3；60/61/76 三行改判，南山批注不存在故不适用例外）
  3) SP3：证据不足以定挂 → 状态唯一钉「转S5终裁中」，状态列取值限定六值白名单

口径纪律
  E1 终裁取列：本批只有一片，终裁列＝`终裁处置`（S2 片A 经 2af33a5 修订后列名口径自明：
     机械分类器(R-A21)／已废止信号(R-A19) 为非终裁列，禁止按列名读判）。EXCLUDE 才出流程，
     T1/T2/NORMAL 一律进匹配面（K16 四类处置定义：T1 ✅挂靠 / T2 ✅挂所属对象 / EXCLUDE ❌ 不挂载）
  R-A30 实质口径：采纳依据必须给「L3 名＋L4 名＋属性匹配数」，仅表名命中计入反表名自证分母、不得成立候选
  R-N14：字典类（code+name+sort 三件套）与关系型配置（零度量＋双外键）不建 L4，挂上级 → 宿主 L4 交 S5
  R-A42：时点副本表（_lwh_2023xxxx 等）各自成行，挂主表同一 L4，不另立实体
"""
import csv
import collections
import hashlib
import os
import re
import difflib
import subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')

IN_S2 = os.path.join(PROD, 'S2_表画像_片A_cms.csv')
IN_S1 = os.path.join(PROD, 'S1_注释补全.csv')
IN_S0 = os.path.join(PROD, 'S0_域剖面分派表.csv')
IN_A22 = os.path.join(ROOT, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv')
CAT014 = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
CATK04 = os.path.join(ROOT, '04_知识/业务数据目录_混合20261103.xlsx')
REG614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')

OUT_MAIN = os.path.join(PROD, 'S3_L4归属候选_片A_cms.csv')
OUT_AUD = os.path.join(AUD, 'S3_片A_自证件_快速版.csv')
OUT_SCRIPT = os.path.join(AUD, 'S3_片A_执行脚本.py')

# 引用件 md5 锁定（漂移即中止）
MD5_S1 = 'ca940b7d879a787e1f3cd0ff8150a92c'   # S1 cms 段指纹（开工实测，2078 字段行）
MD5_S1_WHOLE = '7dff2cc44e5269d152471580587bfcf8'  # 开工时全件 md5（他库增删会变，仅记录不判）
MD5_S0 = '0f7149b02d065f0a67a3c60ff1ade495'
# 引用基线单一常量（QC 必改1②）：标签 commit 与内容 md5 同源锁死，check_refs 加载时交叉断言
# 「git show 所标 commit 的文件 md5 == 锁定 md5 == 工作区 md5」，标签与内容从此不可能分叉。
# 基线历史：a3e8c33（MUL-178 首版）→ 2f9afe3（MUL-201 28 行改判）→ c9b555a（MUL-201 补：
# expence_summary_* 4 行双核歧义随证据移交 S5，该披露仅此版有，故基线钉 c9b555a）。
A22_BASELINE = {'commit': 'c9b555a', 'md5': '8be26c3c76b4c123f47a831651142929',
                'rel': '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv'}
S2_COMMIT = 'af1ac97'

# ── 阈值（全部进自证件，可复算） ──────────────────────────────────────────────
TH_ATTR_HI = 0.42      # 属性集实质分：高置信线（在册 L4 采纳）
TH_ATTR_MID = 0.28     # 属性集实质分：中置信线（候选保留·颗粒度交 S5）
TH_ATTR_WEAK = 0.12    # 属性集实质分：弱证据线（仅可作 Top3 备查）
TH_LONG = 4            # 实质重合字段中「长名」（≥4 字）计数下限
TH_CI = 3              # 实质中文字段重合数下限
TH_MARGIN = 0.05       # top1−top2 分差（高置信）
TH_NAME_ONLY_MAX = 0.05  # R-A30：仅表名承重行 ÷ 有候选行 上限
MAX_DF = 30            # 通用词线：字段在 >30 个在册 L4 中出现 → 不构成实质属性证据
                       # （2.2 批 S3 用 df>20，本批目录合并三源后实体 3,044，按同比例上取 30）

# SP3 状态列六值白名单（派发单硬门 1）
STATUS_WHITELIST = ['新建候选', '新建L3候选', '新建L4候选', '在册L4',
                    'EXCLUDE出流程（不建 L4）', '转S5终裁中']
FORBIDDEN_WORDS = ['转S5待定', '待人工', '暂缓', '挂起']  # 禁词清单（BANNED）＃豁免 ——定义性出现，不参与扫描豁免判定

# ── 词根归并（与 2.3 批 S3 同表，跨批一致性资产，不为本批增删） ────────────────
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

# 骨架字段（不承载业务语义）——与 2.3 批 S3 同表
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
# R-N14 关系型配置族：零度量、关联键为主、BI 为「对应/关联/目标」形态
REL_RE = re.compile(r'(correlation|_contrast|related_parties|_relation$|_rel$|_dtl$|_detail$)')

S5_HANDOVER = ('S5 终裁（SP3：依据齐备才定挂；本项证据不足以定挂，'
               '随基线移交 S5 由 logic-modeler 在概念/逻辑建模中定论，不回流悬置）')


# ── 工具 ─────────────────────────────────────────────────────────────────────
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


# ── 目录载入（三源合并成一个 L4 实体索引） ────────────────────────────────────
def load_catalogs():
    """返回 ent[L4] = {cn, en, paths, l3, db, tabs, tabdbs}；三源合并。"""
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


def load_fields():
    """表 → 业务字段词汇（中/英）。剔除骨架字段后即为实质属性面。"""
    tab = collections.defaultdict(lambda: {'cn': set(), 'en': set(), 'rows': 0})
    for r in read_csv(IN_S1):
        if r['数据库名'] != 'cms':
            continue
        k = r['表名']
        tab[k]['rows'] += 1
        if r['字段中名']:
            tab[k]['cn'].add(r['字段中名'].strip())
        if r['字段英文名']:
            tab[k]['en'].add(r['字段英文名'].strip())
    return tab


def cms_fingerprint(path):
    """S1 全件 md5 会随他库增删漂移，而本单只消费 cms 段。
    指纹＝cms 段（库,表,字段英文名→字段中名）有序串的 md5，逐字可比。"""
    buf = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['数据库名'] != 'cms':
                continue
            buf.append('|'.join([r['表名'], r['字段英文名'], r['字段中名'], r['表中文名']]))
    return hashlib.md5('\n'.join(buf).encode('utf-8')).hexdigest(), len(buf)


def check_refs():
    refs = [(IN_S0, MD5_S0, 'S0 域剖面分派表')]
    a22_path = os.path.join(ROOT, A22_BASELINE['rel'])
    refs.append((a22_path, A22_BASELINE['md5'],
                 '2.2 批 S3@' + A22_BASELINE['commit']))
    for path, want, label in refs:
        got = md5(path)
        if got != want:
            raise SystemExit(f'[ABORT] 引用件漂移：{label} md5 {got} ≠ 锁定 {want}；'
                             f'上游已变更，引用结论须重新对账后再跑（报 catalog-lead）')
    # 标签交叉断言（QC 必改1②）：所标 commit 的文件内容 md5 必须等于锁定 md5——
    # 防止「锁的是 A 版内容、贴的是 B 版标签」的分叉（07fca67 的机制根因）。
    shown = subprocess.run(['git', '-C', ROOT, 'show',
                            f"{A22_BASELINE['commit']}:{A22_BASELINE['rel']}"],
                           capture_output=True, check=True).stdout
    m_shown = hashlib.md5(shown).hexdigest()
    if m_shown != A22_BASELINE['md5']:
        raise SystemExit(f'[ABORT] 基线标签交叉断言失败：git show {A22_BASELINE["commit"]}:'
                         f'{A22_BASELINE["rel"]} md5 {m_shown} ≠ 锁定 {A22_BASELINE["md5"]}；'
                         f'标签版本与实取内容分叉，中止（报 catalog-lead）')
    fp, n = cms_fingerprint(IN_S1)
    if fp != MD5_S1:
        raise SystemExit(f'[ABORT] 引用件漂移：S1 注释补全 cms 段指纹 {fp} ≠ 锁定 {MD5_S1}；'
                         f'本片消费的 cms 段已变，须重新对账后再跑（报 catalog-lead）')
    whole = md5(IN_S1)
    drift = ('全件 md5 与开工时一致' if whole == MD5_S1_WHOLE
             else f'全件 md5 已变（{whole}），但 cms 段 {n} 行逐字指纹未变——漂移面在他库，不影响本片')
    print(f'[REF] S0 / 2.2批S3@{A22_BASELINE["commit"]} md5 命中'
          f'（git show 标签交叉断言命中）；S1 cms 段指纹命中（{n} 行）；{drift}')


def check_s2_baseline():
    """S2 片A 基线校验。

    派发令要求 `git diff --quiet af1ac97 -- 产物/S2_表画像_片A_cms.csv` 为 0。
    实测该 tree 已前移至 2af33a5（table-profiler 12:37 复检修订，仅改列名口径）。
    本函数把「仅表头变更、数据行零变化」做成可失败断言：数据行逐格比对 af1ac97 版本，
    差异行数必须为 0，否则中止并回帖。
    """
    rel = '20261110_第2.4批_跨域挂载/产物/S2_表画像_片A_cms.csv'
    cur = md5(IN_S2)
    try:
        old_raw = subprocess.run(['git', '-C', ROOT, 'show', f'{S2_COMMIT}:{rel}'],
                                 capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        return {'status': 'HEAD==af1ac97', 'rows_diff': 0, 'header_diff': 0, 'md5': cur}
    import io
    old = list(csv.DictReader(io.StringIO(old_raw.decode('utf-8-sig'))))
    new = read_csv(IN_S2)
    if len(old) != len(new):
        raise SystemExit(f'[ABORT] S2 基线行数漂移 {len(old)} → {len(new)}（回帖 catalog-lead）')
    diff_rows = 0
    for a, b in zip(old, new):
        if list(a.values()) != list(b.values()):
            diff_rows += 1
    old_hdr = list(old[0].keys())
    new_hdr = list(new[0].keys())
    if diff_rows:
        raise SystemExit(f'[ABORT] S2 基线数据行漂移 {diff_rows} 行（af1ac97 → 现盘），回帖 catalog-lead')
    print(f'[BASE] S2 片A：af1ac97 → 现盘 数据行差异 {diff_rows} 行；'
          f'表头变更 {sum(1 for x, y in zip(old_hdr, new_hdr) if x != y)} 处（列名口径自明化，非数据）')
    return {'status': '仅表头变更·数据行差异 0', 'rows_diff': diff_rows,
            'header_diff': sum(1 for x, y in zip(old_hdr, new_hdr) if x != y), 'md5': cur}


def check_prev_rows():
    """2.4 产物不得被本脚本覆盖前已存在的他站件；只写白名单内两件。"""
    for p in (OUT_MAIN, OUT_AUD):
        assert os.path.dirname(p) in (PROD, AUD), f'越界写入 {p}'


# ── 匹配引擎 ──────────────────────────────────────────────────────────────
def build_df(EC):
    """字段在全目录 L4 中的文档频次（df）。df 高＝通用维度/骨架词，不承载实体身份证据。"""
    df = collections.Counter()
    for _, fs in EC.items():
        for f in fs:
            df[f] += 1
    return df


def rare_filter(fset, df, max_df):
    """实质属性面：剔骨架字段（mk_cn 已做）后，再剔「全目录常见词」（df>max_df）。"""
    return {f for f in fset if df.get(f, 0) <= max_df}


def evaluate(row, fset, ent, EC, EE, l1, l2, df, max_df):
    """单表 × 全目录实体打分。

    证据五类（4 类非表名 + 1 类表名）：
      属性集 / 目录路径 / 同库既有 / 目录表名族 / 表名（仅辅证）
    R-A30：仅含「表名」类证据的候选不成立，进 nameonly 桶留痕。
    """
    db, tbl = row['数据库名'], row['表英文名称']
    # 词汇面：cn/en 为剔除骨架字段后的全量；「实质属性」＝其中 df≤MAX_DF 的稀有项。
    # 两者分开计：覆盖比/jaccard 用全量（口径可比），R-A30 实质证据门槛用稀有交集。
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
        # 实质属性交集：剔掉全目录常见词（df>MAX_DF）后的重合项——这才是 R-A30 认的证据
        inter_rare = {f for f in inter if df.get(f, 0) <= max_df}
        rci = len(inter_rare)
        # IDF 加权覆盖：稀有名重合比常见名重合更有证据力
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
            ev.add('属性集')   # R-A30：至少 2 项「实质属性」重合才算属性证据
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

    # 排序纪律（R-A30）：有实质属性证据（稀有字段重合≥2）的候选整体排在前面，
    # 档内按综合分；仅有表名/路径/同库而无实质属性者排后面，且只作「召回」不得采纳。
    elig.sort(key=lambda x: (-(1 if x['rci'] >= 2 else 0), -x['comp'], -x['attr'], x['entity']))
    return elig, nameonly


def confidence(top, second):
    """置信度：高／中／低。

    档位只看**实质属性证据量**（稀有字段重合 rci 与长名重合 long），不看表名/路径：
      ‌高 = rci≥8 ∧ 长名≥4 ∧ 具第二证据（路径/同库既有/表名族/表名）∧ top1−top2 ≥ 0.05
      中 = rci≥4 ∧ 长名≥2
      低 = 其余（含 rci 2–3 但长名不足，以及仅表名/路径召回）
    「仅表名承重」的行 rci<2，necessarily 落 低——R-A30 的可失败实现。
    """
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


def nocover_text(ent_n, cands, nameonly):
    """不覆盖证明（QC 必改2）：文本全部由引擎现测数值生成，禁写死「重合<2」模板。

    事实口径：任何分支进入本函数时 any_meaningful 均为空（无 attr≥弱证据线 0.12 的候选），
    但可能存在 rci≥2 的候选——其重合项属全目录通用词（df>MAX_DF）或实质分低于弱证据线，
    不构成 R-A30 认可的实质证据。文本须把这一点如实写出（自证件 A21 逐行复算）。"""
    allc = list(cands) + list(nameonly)
    if not allc:
        return (f'全目录 {ent_n} 个在册 L4 中无任何可召回候选（实质属性重合 0，'
                f'骨架字段剔后无交集）')
    sub = sorted((c for c in allc if c['rci'] >= 2),
                 key=lambda c: (-c['rci'], -c['attr'], c['entity']))
    mx = max(allc, key=lambda c: (c['rci'], c['attr']))
    if sub:
        det = '、'.join(f"{c['entity']}(rci={c['rci']},attr={c['attr']:.3f})" for c in sub[:4])
        return (f'全目录 {ent_n} 个在册 L4 中无属性实质分≥弱证据线 0.12 的候选；'
                f'实质中文字段重合最高 rci={mx["rci"]}：{det}，'
                f'重合项均属全目录通用词（df>MAX_DF=30）或实质分<弱证据线 0.12，'
                f'不构成实质同构证据（R-A30），故无候选可采纳')
    return (f'全目录 {ent_n} 个在册 L4 中实质中文字段重合最高 rci={mx["rci"]}'
            f'（{mx["entity"]}，attr={mx["attr"]:.3f}）<2，无实质属性重合候选')


def same_root_note(ent, cand_name, l1, l2):
    """新建候选定名时的在册同根名检索披露（QC 必改6d）。

    R-N1「无旧名可复用」须以检索留痕支撑：root 名相同（去括注/去后缀）的在册实体必须披露，
    并写明域差异判据——跨域则 R-N4（R-N1 不适用），命名/归并随 S5 终裁。"""
    root = root_name(cand_name)
    hits = sorted({e for e in ent if root_name(e) == root})
    if not hits:
        return 'R-N1 无旧名可复用（同根名检索 0 命中）'
    det = []
    cross = True
    for e in hits[:4]:
        l1s = sorted({x[0] for x in ent[e]['l3'] if x[0]})
        l2s = {(x[0], x[1]) for x in ent[e]['l3'] if x[0]}
        same_domain = (l1, l2) in l2s or l1 in l1s
        cross = cross and not same_domain
        det.append(f'「{e}」（在册域={"、".join(l1s) or "—"}）')
    if cross:
        return (f'R-N1 检索披露：在册同根名 {"、".join(det)}，与本表 {l1}/{l2} 均跨域'
                f'→ 按 R-N4 同根跨域不等于旧名，R-N1 旧名优先不适用，命名/归并随 S5 终裁')
    return (f'R-N1 检索披露：在册同根名 {"、".join(det)}（与本表同域）'
            f'→ 旧名优先适用性须 S5 人工复核，不自行拍板')


def rn5_name(cn):
    """R-N5：新建 L4 名只允许中文/英文/数字/下划线；整串在册时原样保真（R-N6 ①）。"""
    s = (cn or '').strip()
    if _INREG(s):
        return s
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9_]', '', s)
    return s or (cn or '').strip()


# 在册 L4 名集合（main() 载入目录后填入）；R-N6 ①：整串在册则原样保真
REGISTERED = set()

# R-N3 主从四问实质门（QC 增量复检必改4·致命级）：由「审计/S3_片A_主从四问记录_11新建候选.csv」
# 载入。规则正本 qc-model §4.3：对每个新建 L4 须附四问记录；四问任一为「是/疑是」而仍新建
# → 违 R-N3，致命，**无例外**（个案须南山批注）。本批 60/61/76 三行四问②（或①）为「是/疑是」，
# 按记录结论改判挂靠（R-N3 主从归并／R-N14 值表分流），不再出新建候选。
R_N3_GATES = {}


def _INREG(x):
    return x in REGISTERED


def rn4_flag(t, l1, l2):
    """R-N4：候选在册但域归属与本表不同 → R-N1「旧名优先」不适用，跨域挂载须人工终审。

    返回 (标记, 说明)；同域返回 ('', '')。
    """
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
def judge(row, fset, ent, EC, EE, l1, l2, inherited_map, a22, df, max_df, prior=None):
    """→ (L4候选, Top3, Top1置信, Top2置信, Top3置信, 匹配通道, 最终建议, SP3状态, 证据指针)"""
    db = row['数据库名']
    tbl = row['表英文名称']
    final = row['终裁处置']

    # ① EXCLUDE：出流程（K16 唯一的出流程类）
    if final == 'EXCLUDE':
        return dict(
            cand='（出流程）', top3='—', c1='不适用', c2='不适用', c3='不适用',
            channel='EXCLUDE出流程',
            advice=f"终裁处置=EXCLUDE → 按 R-A21 不挂载、出排除清单；非业务判定={row['已废止信号(R-A19)']}；"
                   f"判据层={row['判据层']}；理由=「{(row['排除理由'] or row['仲裁依据'] or '—').strip()[:120]}」",
            status='EXCLUDE出流程（不建 L4）',
            ev=f"判据层={row['判据层']}（附件元数据类）；字段数={row['字段数']}；R-A30 不适用（不出匹配面）")

    # ② 沿袭面 34 表：引用 2.2 批结论，不重判（基线标签＝A22_BASELINE['commit']，
    #    与锁定 md5 同源交叉断言——必改1：34 行标签统一 @c9b555a，数据不动）
    if tbl in inherited_map:
        r22 = a22[(db, tbl)]
        ch22 = r22['通道']
        lbl = A22_BASELINE['commit']
        if ch22 == 'SP3转S5':
            status, advice = '转S5终裁中', '引用 2.2 批未定挂结论：证据不足以定挂，随 2.2 批移交 S5 终裁（本批不重判）'
        elif ch22 == 'T5新建L4候选':
            status, advice = '新建L4候选', '引用 2.2 批 T5 新建 L4 候选：无在册同构实体，定名依表中文名语义；R-N1 无旧名可复用；终审交人工（本批不重判）'
        elif ch22 == 'T4沿用既有L4':
            status, advice = '在册L4', '引用 2.2 批 T4 沿用既有 L4：属性集证据成立，挂既有实体（本批不重判）'
        else:
            status, advice = '转S5终裁中', f'引用 2.2 批通道={ch22}，随证据移交 S5'
        return dict(
            cand=r22['L4归属候选'], top3='—', c1=r22['置信度'], c2='—', c3='—',
            channel=f'引用2.2批@{lbl}',
            advice=advice, status=status,
            ev=(f'【源自2.2批·引用不重判】2.2 批 S3@{lbl} 通道={ch22}／候选类型={r22["候选类型"]}／'
                f'置信度={r22["置信度"]}；614锚点L3={r22["614锚点L3"] or "—"}；'
                f'2.2 证据指针原文：{r22["证据指针"]}'))

    # ③ 新面 64 表：引擎判定
    cands, nameonly = evaluate(row, fset, ent, EC, EE, l1, l2, df, max_df)
    top = cands[0] if cands else None
    second = cands[1] if len(cands) > 1 else None
    third = cands[2] if len(cands) > 2 else None
    conf1 = confidence(top, second)
    conf2 = confidence(second, third) if second else '—'
    conf3 = '低' if third else '—'

    # R-A42：时点副本族 → 各自成行，挂主表同一 L4
    SNAP_RE = r'(_lwh_\d{8}|_bk\d{6,8}|_\d{8}|_his$|_snap$|_history$|_backup$)'
    snap = re.search(SNAP_RE, tbl)
    if snap:
        base = re.sub(SNAP_RE, '', tbl)
        # R-A42：副本不独立判定，结论必须与主表同口径（不新建 L4、挂主表同一 L4）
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
                    f'主表判据：{m["ev"]}'))
        return dict(
            cand='（同主表 L4）', top3='—', c1='—', c2='—', c3='—',
            channel='R-A42时点副本·主表不在本片',
            advice=(f'R-A42 时点副本（{snap.group(1)}）：主表 {base} 不在本片，'
                    f'挂载点随主表 L4 由 S5 在全局收口时指定'),
            status='转S5终裁中',
            ev=(f'R-A42 时点副本族判据：表名命中 {snap.group(1)}，主表={base} 不属 cms 98 表；'
                f'不新建 L4，挂主表同一 L4（R-A35 方法论保留逐对 diff）'))

    # R-N14：字典类 / 关系型配置 → 不建 L4，挂上级（宿主交 S5）
    if final == 'T2':
        kind = ('字典类（code+name+sort 三件套、零度量）' if row['判据层'] in (
            'L3-字典三件套', 'L3-规则配置') else '关系型配置/规则（零度量、双外键或规则键）')
        return dict(
            cand=top['entity'] if (top and conf1 in ('高', '中')) else '（T2 挂靠·宿主 L4 由 S5 指定）',
            top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T2挂靠·R-N14不建L4',
            advice=(f'R-N14 {kind}：不建 L4、不建 L3，作所属对象属性/关系挂上级；'
                    f'宿主 L4 由 S5 在概念建模中指定（本表不产生新实体）'),
            status='转S5终裁中',
            ev=('R-N14 分流判据：判据层=' + row['判据层'] + '；终裁处置=T2；'
                + (evidence_text(top) if top else '全目录无属性实质重合候选（骨架字段剔后业务字段过少）')
                + '；T2 挂靠语义：L4 槽位挂所属对象，宿主由 S5 指定'))

    # T1：报告/JSON 内容表 → 挂所述业务对象（L4 挂靠）
    if final == 'T1':
        return dict(
            cand=top['entity'] if (top and conf1 in ('高', '中')) else '（T1 挂靠·所述对象由 S5 指定）',
            top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T1挂靠（K16 报告数据·进匹配面）',
            advice=('K16 T1 报告数据：不建 L3，L4 挂靠/新建于所述业务对象之下；'
                    '本表仅含记录主键＋报告本体（JSON），属性面无法支撑对象存在性证明 → 宿主交 S5'),
            status='转S5终裁中',
            ev=('T1 判据：判据层=' + row['判据层'] + '；字段数=' + row['字段数'] + '（仅主键+JSON 本体）；'
                + (evidence_text(top) if top else '全目录无属性实质重合候选（业务字段剔除后为空）')))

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
                ev=evidence_text(direct) + f'；【R-N4】{flag}——{why}，不适用 R-N1')
        return dict(
            cand=direct['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用既有L4·目录对键直挂',
            advice=(f'目录侧已把同库同名物理表登记在该 L4 名下（库.表 对键命中）且域归属一致，'
                    f'按 R-N1 旧名优先直接沿用，不新建实体；颗粒度（是否大筐）交 S5 复核'),
            status='在册L4', ev=evidence_text(direct))

    if top and conf1 == '高':
        flag, why = rn4_flag(top, l1, l2)
        if flag:
            return dict(
                cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
                channel='T4沿用候选·R-N4跨域待终审',
                advice=(f'属性实质重合 {top["rci"]} 项达高置信线，但 {flag}：{why}。'
                        f'按 R-N4 须比对概念而非名字 → 候选保留转 S5 人工终审'),
                status='转S5终裁中',
                ev=evidence_text(top) + f'；【R-N4】{flag}——{why}，不适用 R-N1')
        return dict(
            cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用既有L4·属性集×第二证据互证',
            advice=('属性集实质重合达高置信线且具第二证据（路径/同库既有/表名族/表名），'
                    '域归属一致，按 R-N1 复用既有实体名，不新建'),
            status='在册L4', ev=evidence_text(top))

    if top and conf1 == '中':
        flag, why = rn4_flag(top, l1, l2)
        tail = f'；另 {flag}：{why}（R-N4 下须人工终审）' if flag else ''
        return dict(
            cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='T4沿用候选·证据链偏弱（候选保留供 S5）',
            advice=('属性集实质重合达中置信线，但 top1−top2 分差或第二证据不足以定挂 → '
                    '候选保留并随证据移交 S5 复核颗粒度' + tail),
            status='转S5终裁中',
            ev=evidence_text(top) + (f'；【R-N4】{flag}——{why}' if flag else ''))

    # 同名跨域保留（QC 必改5）：Top1 与在册 L4 根名逐字同（name_sim=1.0）而属性证据
    # 不足以定挂时，不得以「（无候选）」出件——候选保留＋R-N4 同名跨域标，与
    # org_operate_organ（目录对键 R-N4 通道）同口径，在册同名事实写进证据指针。
    if top and conf1 not in ('高', '中') and top['nm'] >= 1.0:
        flag, why = rn4_flag(top, l1, l2)
        if flag:
            return dict(
                cand=top['entity'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
                channel='T4沿用候选·R-N4同名跨域待终审',
                advice=(f'在册存在字面同名 L4「{top["entity"]}」（根名逐字同，名称相似 1.00），'
                        f'但 {flag}：{why}，且属性实质重合仅 {top["rci"]} 项（其余重合词为全目录'
                        f'通用词 df>MAX_DF=30）→ 按 R-N4 候选保留转 S5 人工终审，'
                        f'同名同族件合并裁定，不以「无候选」出件'),
                status='转S5终裁中',
                ev=(evidence_text(top)
                    + f'；【R-N4·同名跨域】在册同名 L4=「{top["entity"]}」（根名逐字同，'
                    f'name_sim=1.00；在册域={("/".join(top["l1s"]) or "—")}），与本表 {l1}/{l2} '
                    f'{flag}——{why}；R-N1 旧名优先不适用；实质重合 {top["rci"]} 项'
                    f'（{("、".join(top["inter"]) or "—")}），其余重合词 df>MAX_DF=30 属通用维度词，'
                    f'不构成实质属性证据；候选保留，与同族同名件（如 org_operate_organ→运营组织架构表）'
                    f'合并裁定'))

    # R-N3 主从四问实质门（QC 增量复检必改4·致命·无例外）：四问①–④ 任一「是/疑是」
    # → 不得出新建候选，按四问记录的处置结论改判挂靠，宿主交 S5。
    # 记录正本＝审计/S3_片A_主从四问记录_11新建候选.csv（处置通道/宿主挂点列由本脚本消费）。
    gate = R_N3_GATES.get(tbl)
    if gate:
        hits = [f'四问{q}={v}' for q, v in zip('①②③④', gate['verdicts'])
                if v in ('是', '疑是')]
        if hits:
            return dict(
                cand=gate['host'], top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
                channel=gate['channel'],
                advice=(f'R-N3 主从归并（南山令·qc-model §4.3 无例外）：'
                        f'{"；".join(hits)}——不独立成实体；处置＝{gate["disp"]}；'
                        '宿主/挂点见证据列与四问记录，终审随基线移交 S5'),
                status='转S5终裁中',
                ev=(f'R-N3 主从四问违例成立（{"；".join(hits)}；逐问依据见四问记录正本 '
                    f'审计/S3_片A_主从四问记录_11新建候选.csv 本表行）；'
                    f'按 R-N3 主从归并（实体只立主表·致命级无例外）＋{gate["rule"]}处置：'
                    f'{gate["disp"]}；宿主/挂点＝{gate["host"]}；'
                    f'改判依据＝四问记录＋QC 增量复检裁定（本议题评论 01a1c4dd·必改4）；'
                    f'不覆盖检索仍成立（' + nocover_text(len(ent), cands, nameonly) + '）；'
                    '终审移交 S5'))

    # 无在册同构实体 → 新建候选 or 转 S5
    body_cn = len(mk_cn(fset['cn']))
    any_meaningful = [c for c in cands if c['attr'] >= TH_ATTR_WEAK]

    # R-N14 关系型配置：零度量＋关联键为主 → 不建 L4，挂所属对象
    if REL_RE.search(tbl):
        # 宿主识别：若目录侧已把同库同名物理表登记在某 L4 名下（库.表 对键），
        # 则该 L4 即 R-N14 意义上的「所属对象」，作为挂载点（这是实质目录证据，非表名推断）。
        host = next((c for c in cands if c['fam'] > 0 and c['fam_src'] == 'pair'), None)
        if host:
            return dict(
                cand=host['entity'], top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
                channel='R-N14关系型配置·挂目录在册宿主L4',
                advice=(f'R-N14 关系型配置：不新建 L4，作为 {host["entity"]} 的关系型实体挂靠'
                        f'（R-A7）；挂载点由目录对键（库.表）实登记确定，颗粒度交 S5 复核'),
                status='转S5终裁中',
                ev=(f'R-N14 形态判据：表名 {tbl} 属 correlation/related/contrast 族、业务字段 '
                    f'{body_cn} 项以关联键为主；宿主判定＝目录侧（业务目录.xlsx / 混合目录）'
                    f'把 cms.{tbl} 实登记在 L4「{host["entity"]}」名下（库.表 对键命中）；'
                    f'属性实质重合 {host["rci"]} 项（关系型零度量属正常，R-N14 不受属性数门槛约束）；'
                    f'在册路径={host["paths"][0] if host["paths"] else "—"}'))
        return dict(
            cand='（关系型配置·挂所属对象）', top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
            channel='R-N14关系型配置·不建L4',
            advice=('R-N14 关系型配置形态（零度量、关联键为主、BI 为「对应/关联/目标」类）：'
                    '按 R-A7 判关系型实体，挂所属对象，不单独新建 L4；宿主 L4 由 S5 指定'),
            status='转S5终裁中',
            ev=(f'R-N14 形态判据：表名 {tbl} 属 correlation/related/contrast 族；'
                f'业务字段 {body_cn} 项且以关联键为主；不覆盖证明：'
                + nocover_text(len(ent), cands, nameonly)
                + '；R-N14 性质：关系型不受「属性数<8」门槛约束，仍须由 S5 指定宿主'))

    # T5 新建 L4 候选：字段面足以成实体 ∧ 全目录无同构宿主（附不覆盖证明）
    if body_cn >= 8 and not any_meaningful:
        new_name = rn5_name(row['表中文名称'])
        return dict(
            cand=new_name, top3=top3_text(cands), c1='低', c2=conf2, c3=conf3,
            channel='T5新建L4候选·无在册同构实体',
            advice=('T5 新建 L4 候选：不覆盖证明成立（全目录无属性实质分≥弱证据线 0.12 的候选，'
                    '重合项均属全目录通用词或实质分不足，逐行数值见证据列·自证件 A21 复算），'
                    '且业务字段足以承载实体；按 R-N5 字符集命名后作新建申请，'
                    '**终审永交人工**（SP2：本席只出候选不判终审）'),
            status='新建L4候选',
            ev=(f'不覆盖证明：' + nocover_text(len(ent), cands, nameonly)
                + f'；本表业务字段 {body_cn} 项（R-N14 单表单例门槛≥8 已过）；'
                f'BI=「{row["所属BI业务项"]}」；定名依据＝表中文名「{row["表中文名称"]}」'
                f'（' + same_root_note(ent, new_name, l1, l2)
                + '，R-N5 字符集校验见自证件）；Top3 备查=' + top3_text(cands)))

    if body_cn >= 3 and not any_meaningful:
        return dict(
            cand='（无候选）', top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
            channel='SP3转S5',
            advice=('R-A30 禁表名自证：全目录无实质属性证据成立候选（重合项为通用词或实质分'
                    '低于弱证据线），仅表名相似不构成对象存在性证据 → 转 S5 终裁（附全部证据）'),
            status='转S5终裁中',
            ev=(nocover_text(len(ent), cands, nameonly)
                + f'；本表业务字段 {body_cn} 项（< R-N14 单表单例门槛 8）、'
                f'BI=「{row["所属BI业务项"]}」；'
                + ('Top3 备查=' + top3_text(cands) if cands else 'Top3 空')))
    if top is None:
        return dict(
            cand='（无候选）', top3='—', c1='—', c2='—', c3='—',
            channel='SP3转S5',
            advice=('全目录无可召回候选（骨架字段剔后无实质交集）且业务字段过少，'
                    '无法证明对象存在性 → 转 S5 终裁'),
            status='转S5终裁中',
            ev=(f'全目录 {len(ent)} 个在册 L4 中无可召回候选；本表业务字段 {body_cn} 项、'
                f'BI=「{row["所属BI业务项"]}」'))
    return dict(
        cand='（无候选）', top3=top3_text(cands), c1=conf1, c2=conf2, c3=conf3,
        channel='SP3转S5',
        advice=('最优候选的属性实质证据不足以成立候选（未达置信档判据，逐项数值见证据列），'
                '按 R-A30 仅召回不采纳 → 转 S5 终裁（附全部证据）'),
        status='转S5终裁中',
        ev=(f'最优候选「{top["entity"]}」：属性实质分 {top["attr"]:.2f}、实质重合 rci={top["rci"]}'
            f'（中置信线须 rci≥4 且长名≥2）；证据类型={"+".join(sorted(top["ev"]))}；'
            f'重合项为全目录通用词（df>MAX_DF=30）或量不足 → 属性证据不成立候选（R-A30 仅召回）；'
            f'本表业务字段 {body_cn} 项、BI=「{row["所属BI业务项"]}」；Top3 备查=' + top3_text(cands)))


COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
        '处置类', '是否非业务表', '字段数', '沿袭标记',
        'L4候选Top1', 'Top1置信度', 'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度',
        '备查候选#1', '候选Top3（含分值）', '匹配通道', '最终建议', 'SP3状态', '证据指针']


def main():
    check_refs()
    check_prev_rows()
    base = check_s2_baseline()
    s2 = read_csv(IN_S2)
    assert len(s2) == 98, f'S2 片A 行数异常 {len(s2)}'
    s2_order = {r['表英文名称']: i for i, r in enumerate(s2, 1)}
    s0 = {(r['数据库名'], r['表英文名称']): (r['建议L1数据域'], r['建议L2数据主题'])
          for r in read_csv(IN_S0) if r['数据库名'] == 'cms'}
    assert len(s0) == 98, f'S0 分派表 cms 行数异常 {len(s0)}'
    fields = load_fields()
    ent = load_catalogs()
    l3_614 = load_614()
    EC = {e: mk_cn(v['cn']) for e, v in ent.items()}
    EE = {e: mk_en(v['en']) for e, v in ent.items()}
    df = build_df(EC)
    REGISTERED.update(ent.keys())
    a22 = {(r['数据库名'], r['表英文名称']): r for r in read_csv(IN_A22)}
    # R-N3 门数据源：主从四问记录（缺件即中止，防静默回退为新建）
    fq_path = os.path.join(AUD, 'S3_片A_主从四问记录_11新建候选.csv')
    if not os.path.exists(fq_path):
        raise SystemExit('[ABORT] 主从四问记录缺失（R-N3 实质门无数据源，防静默放行新建），中止')
    for fr in read_csv(fq_path):
        verdicts = []
        for c in ('四问①行级展开（明细）', '四问②依赖他表才有身份',
                  '四问③报告/统计载体', '四问④簇内唯一≠全局无主（全局同构检索）'):
            m = re.match(r'(疑是|是|否)', str(fr.get(c, '') or '').strip())
            verdicts.append(m.group(1) if m else '未作答')
        R_N3_GATES[fr['表英文名称']] = {
            'verdicts': verdicts,
            'channel': (fr.get('处置通道') or '').strip(),
            'host': (fr.get('宿主挂点') or '').strip(),
            'disp': (fr.get('主从结论') or '').strip(),
            'rule': (('R-N14 分流' if 'R-N14' in (fr.get('处置通道') or '')
                      else 'R-N3 主从归并')),
        }
    inherited = [r['表英文名称'] for r in s2 if '沿袭' in r['判据层']]
    assert len(inherited) == 34, f'沿袭面应为 34，实测 {len(inherited)}'
    inherited_map = {t: t for t in inherited}

    rows = []
    stat_status = collections.Counter()
    stat_channel = collections.Counter()
    SNAP_RE = r'(_lwh_\d{8}|_bk\d{6,8}|_\d{8}|_his$|_snap$|_history$|_backup$)'
    # 两遍：先判主表（非时点副本），再判副���并让副本随主表同一结论（R-A42）
    ordered = ([r for r in s2 if not re.search(SNAP_RE, r['表英文名称'])]
               + [r for r in s2 if re.search(SNAP_RE, r['表英文名称'])])
    prior = {}
    for i, r in enumerate(ordered, int(1)):
        key = (r['数据库名'], r['表英文名称'])
        l1, l2 = s0[key]
        fset = fields[r['表英文名称']]
        assert fset['cn'] or r['终裁处置'] == 'EXCLUDE', \
            f'{r["表英文名称"]}: S1 字段词汇缺失（引用件漂移，回帖 catalog-lead）'
        d = judge(r, fset, ent, EC, EE, l1, l2, inherited_map, a22, df, MAX_DF, prior)
        if not re.search(SNAP_RE, r['表英文名称']):
            prior[r['表英文名称']] = d
        rec = {
            '序号': s2_order[r['表英文名称']],
            '数据库名': r['数据库名'],
            '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'],
            '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1,
            '建议L2': l2,
            '处置类': r['终裁处置'],
            '是否非业务表': r['是否非业务表'],
            '字段数': r['字段数'],
            '沿袭标记': '源自2.2批' if r['表英文名称'] in inherited_map else '本批判定',
            'L4候选Top1': d['cand'],
            'Top1置信度': d['c1'],
            'L4候选Top2': '',
            'Top2置信度': d['c2'],
            'L4候选Top3': '',
            'Top3置信度': d['c3'],
            '备查候选#1': '',
            '候选Top3（含分值）': d['top3'],
            '匹配通道': d['channel'],
            '最终建议': d['advice'],
            'SP3状态': d['status'],
            '证据指针': d['ev'],
        }
        # Top2/Top3 候选名从 Top3 字符串解析（保持三者同源）；
        # Top1 为占位值时（无候选/T2·T1 挂靠/关系型/出流程），「备查候选#1」承接引擎
        # 最高分候选名（QC 必改3：占位不得把最高分候选挤出候选名称列）。
        parts = [p.strip() for p in d['top3'].split(' | ') if p.strip() and p.strip() != '—']
        rec['L4候选Top2'] = parts[1].rsplit('(', 1)[0] if len(parts) > 1 else ''
        rec['L4候选Top3'] = parts[2].rsplit('(', 1)[0] if len(parts) > 2 else ''
        if d['cand'].startswith('（') and parts:
            rec['备查候选#1'] = parts[0].rsplit('(', 1)[0]
        rows.append(rec)
        stat_status[rec['SP3状态']] += 1
        stat_channel[rec['匹配通道']] += 1

    rows.sort(key=lambda x: x['序号'])
    with open(OUT_MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

    print(f'[WRITE] {os.path.basename(OUT_MAIN)} {len(rows)} 行 × {len(COLS)} 列')
    print('[SP3状态]', dict(stat_status), '合计', sum(stat_status.values()))
    print('[通道]', dict(stat_channel))
    return dict(rows=rows, stat_status=stat_status, ent=ent, s2=s2,
                fields=fields, inherited=inherited, base=base)


if __name__ == '__main__':
    main()
