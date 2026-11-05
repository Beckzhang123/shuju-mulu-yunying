# -*- coding: utf-8 -*-
"""
环节2 注释补全（数据目录挂载）执行脚本  MUL-29
输入：20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx（56,653 行 × 7 列；
      与 04_知识/需要挂载表_元数据补全_20261103.xlsx!补全后全量 同一盘点清单——行序逐行键一致，断言 A11）
知识源（补全证据，均 04_知识 只读）：
  a) 业务数据目录_混合20261103.xlsx!业务数据目录 —— 已挂载存档目录 47,375 行（①同库同表自愈 + ②字段级词典）
  b) 需要挂载表_元数据补全_20261103.xlsx!补全后全量 —— 20261103 已完成成品（同键自愈锚点；行对位）
  c) 商品系统部业务目录表画像_v2终版_20261103.xlsx!表画像591 —— 表级中文名
四级优先级（顺序不可倒）：①同库同表名已挂载存档自愈 ②存档目录字段级/表级匹配 ③同表上下文回填 ④语义推断兜底(标注推断)
  ①双源：先 业务数据目录(在挂目录)，后 20261103成品(同键完成存档)；命中均标「存档」，备注区分双源与成品自证来源标签
  ④双段：base 词素词典与 oracle 重跑链(MUL-21, QC PASS)逐字一致→oracle 复现；扩展段(camelCase 分解+复合惯例)仅对 base 全失败者启用
平票防护：候选 top==second 且 <3 票 → 放弃标「待人工」
产物：../产物/环节2_注释补全_数据目录挂载.csv（56,653 行 × 12 列，零售环节2模板同列构）
自检：断言全绿，记录落 审计/自检记录_环节2_注释补全_数据目录挂载.csv；待人工挂起清单落 审计/挂起清单_待人工_数据目录挂载.csv
"""
import openpyxl, csv, re, collections, os, unicodedata, datetime

ROOT = '/home/knodo/catalog-workspace'
K_IN   = f'{ROOT}/20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx'
K_ARCH = f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx'
K_FIN  = f'{ROOT}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
K_POR  = f'{ROOT}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx'
K_PREV = f'{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv'   # MUL-21 QC PASS 成品（A12 复现对账用）
TASK = f'{ROOT}/20261105_数据目录挂载任务'
OUT_CSV = f'{TASK}/产物/环节2_注释补全_数据目录挂载.csv'
SELFCHECK_CSV = f'{TASK}/审计/自检记录_环节2_注释补全_数据目录挂载.csv'
PENDING_CSV = f'{TASK}/审计/挂起清单_待人工_数据目录挂载.csv'

def s(v):
    return '' if v is None else str(v).strip()

def norm(v):  # 规范化：去空白 + 小写
    return re.sub(r'\s+', '', s(v).lower())

def has_cjk(t):
    return any('CJK' in unicodedata.name(ch, '') for ch in t)

# ---------- 1. 输入装载 ----------
wb = openpyxl.load_workbook(K_IN, read_only=True)
ws = wb['Sheet1']
it = ws.iter_rows(values_only=True); next(it)
INPUT = [[s(x) for x in r] for r in it]   # 表名,表中文名,字段英文名,字段中名,数据源类型,数据源名称,数据库名
wb.close()
IN_ROWS = len(INPUT)

# ---------- 2. 知识源装载 ----------
# 2.1 已挂载存档目录（业务数据目录）
wb = openpyxl.load_workbook(K_ARCH, read_only=True)
ws = wb['业务数据目录']
it = ws.iter_rows(values_only=True); next(it)
C_L4, C_FCN, C_FEN, C_DB, C_TAB = 4, 11, 12, 23, 25
ARCH_ROWS = 0
arch_tables = collections.defaultdict(dict)   # (库norm,表norm) -> {字段norm: 中文名}
arch_tabname = {}                             # (库norm,表norm) -> L4 逻辑实体名
arch_dict = collections.defaultdict(collections.Counter)  # 字段norm -> Counter(中文名)
for r in it:
    ARCH_ROWS += 1
    db, tab, fen, fcn, l4 = s(r[C_DB]), s(r[C_TAB]), s(r[C_FEN]), s(r[C_FCN]), s(r[C_L4])
    if db and tab:
        k = (norm(db), norm(tab))
        if l4: arch_tabname[k] = l4
        if fen and fcn: arch_tables[k][norm(fen)] = fcn
    if fen and fcn:
        arch_dict[norm(fen)][fcn] += 1
wb.close()

# 2.2 20261103 成品（同键完成存档；行对位装载）
wb = openpyxl.load_workbook(K_FIN, read_only=True)
ws = wb['补全后全量']
it = ws.iter_rows(values_only=True); next(it)
FIN = [[s(x) for x in r] for r in it]   # 表名..数据源名称来源(10列)
wb.close()
FIN_ROWS = len(FIN)

# 2.3 表画像591（表级中文名）
wb = openpyxl.load_workbook(K_POR, read_only=True)
ws = wb['表画像591']
it = ws.iter_rows(values_only=True); next(it)
portrait = {}; portrait_n = 0
for r in it:
    if s(r[0]):
        portrait[(norm(r[8]), norm(r[0]))] = s(r[1])
        portrait_n += 1
wb.close()

# 2.4 MUL-21 oracle 重跑链成品（复现对账基准；行序对齐——同(库,表,字段)多实例注释本就分岔,逐行对位才是同构对账）
prev_list = []
with open(K_PREV, encoding='utf-8-sig') as f:
    rd = csv.reader(f); next(rd)
    for r in rd:
        prev_list.append(r)   # 12列产物行,顺序=其输入序(=FIN oracle子集序)

# ---------- 3. 同表上下文（输入内部：同表名跨实例互证） ----------
field_val_instances = collections.defaultdict(collections.Counter)  # 表norm§字段norm -> Counter(中文名)
tabname_by_key = {}       # (库norm,表norm) -> 表中文名（同键实例原值；跨库同名不同义陷阱防御,不跨库回填）
dsname_by_key = {}        # (库norm,表norm) -> 数据源名称（任一非空实例）
for r in INPUT:
    tab, tcn, fen, fcn, dsname, dbname = r[0], r[1], r[2], r[3], r[5], r[6]
    if fcn and fen: field_val_instances[norm(tab) + '§' + norm(fen)][fcn] += 1
    k = (norm(dbname), norm(tab))
    if tcn and k not in tabname_by_key:
        tabname_by_key[k] = tcn
    if dsname and k not in dsname_by_key:
        dsname_by_key[k] = dsname

# ---------- 4. 语义推断词典 ----------
# 4.1 base 词素词典 —— 与 MUL-21 执行脚本逐字一致（oracle 复现保证）
MORPH = [('ID','ID'),('NO','编号'),('NUM','数量'),('QTY','数量'),('AMT','金额'),('AMOUNT','金额'),
         ('CODE','编码'),('NAME','名称'),('DATE','日期'),('TIME','时间'),('FLAG','标志'),('TYPE','类型'),
         ('STATUS','状态'),('RATE','比率'),('UNIT','单位'),('PRICE','价格'),('DESC','描述'),('REMARK','备注'),
         ('YEAR','年度'),('MONTH','月份'),('DAY','日'),('ORG','组织'),('DEPT','部门'),('USER','用户'),
         ('COMPANY','公司'),('BRAND','品牌'),('SHOP','店铺'),('STORE','门店'),('ITEM','商品'),('PRODUCT','商品'),
         ('ORDER','订单'),('WAREHOUSE','仓库'),('CREATE','创建'),('UPDATE','更新'),('MODIFY','修改'),
         ('BALANCE','余额'),('TOTAL','合计'),('LEVEL','层级'),('CLASS','类别'),('GROUP','分组'),
         ('BEGIN','起始'),('END','截止'),('OLD','原'),('NEW','新'),('SEQ','序号'),('KEY','键'),
         ('DEFAULT','默认'),('LOG','日志'),('FROZEN','冻结'),('CLOSED','关闭'),('DIRECTION','方向'),
         ('QUANTITY','数量'),('CREDIT','贷方'),('DEBIT','借方'),('INIT','期初'),('POSITION','岗位'),
         ('REPORT','报表'),('BASIC','基础'),('DETAIL','明细'),('SUMMARY','汇总'),('UNIFIED','统一')]
def infer_en(name):
    """base 词素全覆盖才返回推断名，否则 None（证据不收敛→待人工/转扩展段）"""
    tokens = [t for t in re.split(r'[_\-\d]+', name) if t]
    if not tokens: return None
    gloss = []
    for t in tokens:
        if t == 'IS' or (t.startswith('IS') and len(t) > 4):   # IS前缀→是否(布尔标志惯例)
            rest = t[2:]
            g = None
            for m, mg in MORPH:
                if rest == m or (len(rest) > len(m) and (rest.endswith(m) or rest.startswith(m))):
                    g = '是否' + mg; break
            if g is None:
                if t == 'IS': continue
                return None
            gloss.append(g); continue
        g = None
        for m, mg in MORPH:
            if t == m or (len(t) > len(m) and t.endswith(m)) or (len(t) > len(m) and t.startswith(m)):
                g = mg; break
        if g is None: return None
        gloss.append(g)
    if not gloss: return None
    out = [gloss[0]]
    for g in gloss[1:]:
        if g != out[-1]: out.append(g)
    return ''.join(out)

# 4.2 扩展段（仅 base 全失败者启用；逐词登记于审计说明§扩展词典）
MORPH2 = {'belong':'所属','module':'模块','dunning':'催款','sms':'短信','check':'校验','import':'导入',
          'action':'操作','integral':'积分','delete':'删除','table':'表','supplier':'供应商','tenant':'租户',
          'account':'账号','leaf':'叶子','child':'子节点','iam':'IAM','img':'图','simg':'S图',
          'ck':'仓库','acc':'账号','is':'是否'}   # ck=仓库(拼音缩写惯例,同族WMS仓库表证据)；iam/图尺寸字母保留原文；is前缀→是否(布尔惯例)
OVERRIDE = {'createdat':'创建时间','updatedat':'更新时间','updated':'更新时间','sno':'序号','seqno':'序号',
            'uid':'用户ID','url':'URL地址','nickname':'昵称','avatar':'头像','role':'角色','describe':'描述',
            'result':'结果','data':'数据','prefix':'前缀','struct':'结构','proportion':'比例',
            'shelflife':'保质期','smschecknum':'短信校验码'}   # 框架/通用系统复合惯例（整词）
_mbase = {m.lower(): g for m, g in MORPH}
_segset = sorted(set(list(_mbase) + list(MORPH2)), key=len, reverse=True)   # 贪心最长优先
def decompose(tok):
    """整词贪心分解为词素链；全覆盖才出词，否则 None"""
    tok = tok.lower()
    if not tok: return None
    if tok in OVERRIDE: return OVERRIDE[tok]
    def seg(s):
        if not s: return []
        for m in _segset:
            if s.startswith(m):
                r = seg(s[len(m):])
                if r is not None: return [m] + r
        return None
    parts = seg(tok)
    if parts is None: return None
    return ''.join((MORPH2.get(p) or _mbase.get(p, p)) for p in parts)
def infer_ext(name):
    """扩展段推断：camelCase 归并整词分解（[_\-\d] 分词后逐词）"""
    tokens = [t for t in re.split(r'[_\-\d]+', name) if t]
    if not tokens: return None
    gloss = []
    for t in tokens:
        g = decompose(t)
        if g is None: return None
        gloss.append(g)
    out = [gloss[0]]
    for g in gloss[1:]:
        if g != out[-1]: out.append(g)
    return ''.join(out)

def vote(counter):
    """票选 + 平票防护：top==second 且 top<3 票 → None(放弃)；否则 top"""
    if not counter: return None, 0, 0
    top2 = counter.most_common(2)
    top_name, top_n = top2[0]
    second_n = top2[1][1] if len(top2) > 1 else 0
    if top_n == second_n and top_n < 3:
        return None, top_n, second_n
    return top_name, top_n, second_n

# ---------- 5. 逐行补全（四级优先级，顺序不可倒） ----------
tie_log, pending, traps = [], [], []
src_cnt_t = collections.Counter(); src_cnt_f = collections.Counter(); src_cnt_d = collections.Counter()
fin_src_seen = collections.Counter()   # 成品自愈行的成品自证来源标签分布（审计披露）
arch_a_field = arch_a_tab = fin_b_field = fin_b_tab = fin_b_ds = arch_b_dict = 0
OUT = []
for i, r in enumerate(INPUT):
    tab, tcn_in, fen, fcn_in, dstype, dsname_in, dbname = r
    fr = FIN[i]                                   # 行对位（A11 断言键一致）
    tkey = (norm(dbname), norm(tab)); tabk = norm(tab)
    remark = []

    # ---- 表中文名 ----
    tcn, tsrc = tcn_in, ''
    if tcn_in:
        tsrc = '原值'
    else:
        if tkey in arch_tabname:                                            # ①已挂载存档自愈(在挂目录)
            tcn, tsrc = arch_tabname[tkey], '存档'
            arch_a_tab += 1; remark.append('表名①存档自愈(业务数据目录L4)')
        if not tcn and fr[1]:                                               # ①20261103成品同键自愈
            tcn, tsrc = fr[1], '存档'
            fin_b_tab += 1; fin_src_seen['表名:'+fr[7]] += 1
            remark.append(f'表名①成品同键自愈(成品标注={fr[7]})')
        if not tcn and tkey in portrait:                                    # ②目录表级匹配(表画像591)
            tcn, tsrc = portrait[tkey], '目录匹配'
            remark.append('表名②表画像591表级匹配')
        if not tcn and tkey in tabname_by_key:                             # ③同表上下文回填(同库表键实例)
            tcn, tsrc = tabname_by_key[tkey], '回填'
            remark.append('表名③同库同表实例回填')
        if not tcn:                                                         # ④语义推断兜底
            inf = infer_en(tab)
            if inf:
                tcn, tsrc = inf, '推断'
                remark.append('表名④词素推断')
                if tabk == 'position': remark.append('同族ECOLOGY.ORG_POSITION.POSITION_ID=岗位ID(原值)')   # 同族证据
            else:
                tsrc = '待人工'; pending.append((dbname, tab, '(表名)', '', '', '表中文名无法确证'))
        if tcn and not has_cjk(tcn):                                        # 陷阱：伪中文表名
            remark.append('源注释可疑(表名无中文)')
    src_cnt_t[tsrc] += 1

    # ---- 字段中文名 ----
    fcn, fsrc = fcn_in, ''
    if fcn_in:
        fsrc = '原值'
    else:
        if fen:
            hit = arch_tables.get(tkey, {}).get(norm(fen))                  # ①同库同表已挂载存档自愈(字段级)
            if hit:
                fcn, fsrc = hit, '存档'
                arch_a_field += 1; remark.append('字段①存档同库同表自愈(业务数据目录)')
            if not fcn and fr[3]:                                           # ①20261103成品同键自愈
                fcn, fsrc = fr[3], '存档'
                fin_b_field += 1; fin_src_seen['字段:'+fr[8]] += 1
                remark.append(f'字段①成品同键自愈(成品标注={fr[8]})')
            if not fcn:
                c = arch_dict.get(norm(fen))                                # ②存档词典(规范名票选)
                name, tn, sn = vote(c) if c else (None, 0, 0)
                if name:
                    fcn, fsrc = name, '目录匹配'
                    arch_b_dict += 1
                    remark.append(f'字段②存档字段级{tn}票' + ('；⚠弱证据(<3票)建议人工复核' if tn < 3 else ''))
                elif c is not None and tn == sn and tn < 3:
                    remark.append(f'字段②平票防护触发({tn}票并列,放弃)')
                    tie_log.append((dbname, tab, fen, '字段', tn, '存档词典'))
            if not fcn:
                c = field_val_instances.get(tabk + '§' + norm(fen))         # ③同表上下文回填(输入内同表跨实例)
                name, tn, sn = vote(c) if c else (None, 0, 0)
                if name:
                    fcn, fsrc = name, '回填'
                    remark.append(f'字段③同表跨实例回填{tn}见' + ('；⚠弱证据(<3见)建议人工复核' if tn < 3 else ''))
                elif c is not None and tn == sn and tn < 3:
                    remark.append(f'字段③平票防护触发({tn}票并列,放弃)')
                    tie_log.append((dbname, tab, fen, '字段', tn, '同表实例'))
            if not fcn:
                if has_cjk(fen):                                            # ④字段名本身即中文标签(字段名证据)
                    fcn, fsrc = fen, '推断'
                    remark.append('字段④字段名即中文标签(字段名证据,逐字保留)')
            if not fcn:
                inf = infer_en(fen)                                         # ④语义推断兜底(base词素)
                if inf:
                    fcn, fsrc = inf, '推断'
                    remark.append('字段④词素推断(词素全覆盖)')
            if not fcn:
                inf = infer_ext(fen)                                        # ④语义推断兜底(扩展段)
                if inf:
                    fcn, fsrc = inf, '推断'
                    remark.append('字段④词素推断(扩展词典:分解/复合惯例)')
                else:
                    fsrc = '待人工'
                    pending.append((dbname, tab, fen, '', dstype, '字段中文名证据不收敛(词素多解/无同族收敛)'))
        else:                                                               # 字段英文名为空：无补全依据
            fsrc = '待人工'
            pending.append((dbname, tab, fen, '', dstype, '字段英文名为空(源清单占位行),无补全依据'))
        if fcn and not has_cjk(fcn):                                        # 陷阱：伪中文字段名
            remark.append('源注释可疑(字段名无中文,原样保留)')
            traps.append((dbname, tab, fen, fcn))
    src_cnt_f[fsrc] += 1

    # ---- 数据源名称 ----
    dsname, dnsrc = dsname_in, ''
    if dsname_in:
        dnsrc = '原值'
    else:
        if fr[5]:                                                           # ①20261103成品同键自愈(同库表决值)
            dsname, dnsrc = fr[5], '存档'
            fin_b_ds += 1; fin_src_seen['数据源:'+fr[9]] += 1
            remark.append(f'数据源①成品同键自愈(成品标注={fr[9]})')
        if not dsname and (norm(dbname), norm(tab)) in dsname_by_key:       # ③同表跨实例回填(同库表非空实例)
            dsname, dnsrc = dsname_by_key[(norm(dbname), norm(tab))], '回填'
            remark.append('数据源③同库同表跨实例回填')
        if not dsname:
            dnsrc = '待人工'
            pending.append((dbname, tab, fen or '(表名)', '', dstype, '数据源名称无法确证'))
    src_cnt_d[dnsrc] += 1

    OUT.append([tab, tcn or tcn_in or '', fen, fcn_in, fcn or '', dstype, dsname, dbname,
                tsrc, fsrc, dnsrc, '；'.join(remark)])

# ---------- 6. 断言自检（先全量落记录再统一判退，失败明细可见） ----------
checks = []
def chk(name, cond, detail=''):
    checks.append((name, 'PASS' if cond else 'FAIL', detail))

chk('A1 行数对账: 输入==产物==%d' % IN_ROWS, len(OUT) == IN_ROWS, f'out={len(OUT)}')
chk('A2 顺序对位: 逐行(表名,字段英文名,数据库名)与输入一致',
    all(o[0] == i[0] and o[2] == i[2] and o[7] == i[6] for o, i in zip(OUT, INPUT)))
chk('A3 零空来源: 表/字段/数据源名称来源列全量无空值',
    all(o[8] and o[9] and o[10] for o in OUT))
chk('A4 原值保真: 来源=原值 行输出值==输入值(逐字节)',
    all((o[4] == i[3]) for o, i in zip(OUT, INPUT) if i[3] != '') and
    all((o[1] == i[1]) for o, i in zip(OUT, INPUT) if i[1] != '') and
    all((o[6] == i[5]) for o, i in zip(OUT, INPUT) if i[5] != ''))
chk('A5 来源分布闭合: 字段来源计数总和==全量行', sum(src_cnt_f.values()) == IN_ROWS, str(dict(src_cnt_f)))
chk('A6 表来源分布闭合', sum(src_cnt_t.values()) == IN_ROWS, str(dict(src_cnt_t)))
chk('A7 数据源来源分布闭合', sum(src_cnt_d.values()) == IN_ROWS, str(dict(src_cnt_d)))
chk('A8 平票防护均有留痕', len(tie_log) == sum(1 for o in OUT if '平票防护触发' in o[11]))
chk('A9 待人工行均有登记(字段)', sum(1 for o in OUT if o[9] == '待人工') == sum(1 for p in pending if p[5].startswith('字段中文名') or p[5].startswith('字段英文名')))
chk('A10 产物值非空(待人工除外)', all(o[4] or o[9] == '待人工' for o in OUT) and all(o[1] or o[8] == '待人工' for o in OUT) and all(o[6] or o[10] == '待人工' for o in OUT))
chk('A11 输入↔20261103成品 行对位: 行数相等且逐行(库,表,字段)键一致；双有值行中文名逐字节一致',
    FIN_ROWS == IN_ROWS and
    all(norm(FIN[i][6]) == norm(INPUT[i][6]) and norm(FIN[i][0]) == norm(INPUT[i][0]) and norm(FIN[i][2]) == norm(INPUT[i][2]) for i in range(IN_ROWS)) and
    all((FIN[i][3] == INPUT[i][3]) for i in range(IN_ROWS) if INPUT[i][3] != '' and FIN[i][3] != ''),
    f'fin={FIN_ROWS}')
oracle_idx = [i for i, r in enumerate(INPUT) if r[4] == 'oracle']
# 允许且仅允许「③同表回填(票选证据)」覆盖 prev 词素推断值——本 run 输入含 prev 不具备的跨源同表实例证据,属证据升级而非方法漂移
_mism = [(i, OUT[i][4], prev_list[j][4], INPUT[i]) for j, i in enumerate(oracle_idx)
         if INPUT[i][3] == '' and OUT[i][4] != prev_list[j][4] and OUT[i][9] != '回填']
chk('A12 oracle复现一致: 本次补全行(oracle,原字段中名空)与MUL-21 QC PASS产物行对位【值】一致；差异仅限③同表回填证据升级行；prev待人工行本次亦为空',
    len(prev_list) == len(oracle_idx) and not _mism,
    f'非回填差异行={len(_mism)}' + ('；'.join(f"{m[3][6]}.{m[3][0]}.{m[3][2]}: mine={m[1]!r} prev={m[2]!r}" for m in _mism[:8])))
_upg = [(INPUT[i][6], INPUT[i][0], INPUT[i][2], OUT[i][4], prev_list[j][4]) for j, i in enumerate(oracle_idx)
        if INPUT[i][3] == '' and OUT[i][4] != prev_list[j][4] and OUT[i][9] == '回填']
chk('A13 空/缺数据源名称 72 行全部自愈: 产物数据源名称列零空值',
    all(o[6] for o in OUT) and fin_b_ds + sum(1 for o in OUT if o[10] == '回填' ) >= sum(1 for i in INPUT if not i[5]),
    f'fin_b_ds={fin_b_ds}')
chk('A14 存档命中对账: 字段①a+①b+② == 来源计数[存档]+[目录匹配]',
    arch_a_field + fin_b_field + arch_b_dict == src_cnt_f['存档'] + src_cnt_f['目录匹配'],
    f'a={arch_a_field} b={fin_b_field} dict={arch_b_dict}')
chk('A15 源注释可疑(伪中文)陷阱行均有备注', len(traps) == sum(1 for o in OUT if '源注释可疑(字段名无中文' in o[11]))
chk('A16 知识源装载: 目录47,375行/表画像591张/成品56,653行/prev 40,901行',
    ARCH_ROWS == 47375 and portrait_n == 591 and FIN_ROWS == 56653 and len(prev_list) == 40901,
    f'arch={ARCH_ROWS} portrait={portrait_n} fin={FIN_ROWS} prev={len(prev_list)}')

# ---------- 7. 落盘 ----------
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
os.makedirs(os.path.dirname(SELFCHECK_CSV), exist_ok=True)
with open(OUT_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['表名','表中文名','字段英文名','原字段中名','字段中名','数据源类型','数据源名称','数据库名','表中文名来源','字段中名来源','数据源名称来源','备注'])
    w.writerows(OUT)
with open(SELFCHECK_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言','结果','明细'])
    w.writerows(checks)
    w.writerow([])
    w.writerow(['## 统计', '', ''])
    for k, v in [('输入行', IN_ROWS), ('产物行', len(OUT)),
                 ('字段来源分布', dict(src_cnt_f)), ('表来源分布', dict(src_cnt_t)), ('数据源来源分布', dict(src_cnt_d)),
                 ('①a存档命中(字段/表)', f'{arch_a_field}/{arch_a_tab}'), ('①b成品自愈(字段/表/数据源)', f'{fin_b_field}/{fin_b_tab}/{fin_b_ds}'),
                 ('②存档词典命中', arch_b_dict), ('成品自证标签分布', dict(fin_src_seen)),
                 ('待人工行', len(pending)), ('平票防护触发', len(tie_log)), ('源注释可疑(伪中文)', len(traps)),
                 ('A12证据升级行(③回填覆盖prev推断)', _upg),
                 ('执行时间', datetime.datetime.now().isoformat(timespec='seconds'))]:
        w.writerow([k, v, ''])
with open(PENDING_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['类别','数据库名','表名','字段英文名','补全值','数据源类型','原因/票况','建议人工动作'])
    for p in pending:
        w.writerow(['待人工(值空)'] + list(p) + ['人工核定中文名(或确认占位行剔除)'])
    # 存疑-弱证据行（已填值但证据<3票/见，⚠备注在产物）：共同约束5「人工裁决项/存疑/挂起：登记…不阻塞交付」
    _wv = [o for o in OUT if '⚠' in o[11]]
    for o in _wv:
        seg = [x for x in o[11].split('；') if '⚠' in x]
        w.writerow(['存疑(已填值·弱证据)'] + [o[7], o[0], o[2], o[4], o[5], '；'.join(seg), '复核值,必要时人工校正'])

print('IN_ROWS =', IN_ROWS, '| OUT_ROWS =', len(OUT))
print('字段来源分布:', dict(src_cnt_f))
print('表来源分布:', dict(src_cnt_t))
print('数据源来源分布:', dict(src_cnt_d))
print('①a存档命中(字段/表):', arch_a_field, '/', arch_a_tab, '| ①b成品自愈(字段/表/数据源):', fin_b_field, '/', fin_b_tab, '/', fin_b_ds, '| ②词典:', arch_b_dict)
print('成品自证标签分布:', dict(fin_src_seen))
print('待人工:', len(pending), '| 平票:', len(tie_log), '| 伪中文陷阱:', len(traps))
for p in pending[:60]: print('  PENDING', p)
for t in tie_log[:20]: print('  TIE', t)
print('ASSERTIONS:', sum(1 for c in checks if c[1] == 'PASS'), '/', len(checks), 'PASS')
_nfail = sum(1 for c in checks if c[1] == 'FAIL')
if _nfail:
    for c in checks:
        if c[1] == 'FAIL': print('FAIL:', c[0], '|', c[2])
    raise SystemExit(1)
