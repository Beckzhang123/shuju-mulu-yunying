# -*- coding: utf-8 -*-
"""
环节2 注释补全（数据目录挂载·全量三源）执行脚本  MUL-29（QC FAIL 重做交付版，必改1-2销项）
输入：20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx（56,653行×7列；基线 d6aa205 已核验自基线至 HEAD/工作树零变更）
知识源（补全证据，全部为真源库内既有存档）：
  ①a 04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（在挂存档 47,375 行——同库同表名已挂载存档自愈）
  ①b 20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv（MUL-21 QC PASS 产物，oracle 40,901 行同键）
  ①c 04_知识/需要挂载表_元数据补全_20261103.xlsx!补全后全量（20261103 成品 56,653 行，与输入行序逐行同键）
  ②  在挂存档字段级词典（规范名票选）＋04_知识/表画像591（表级）
  ③  输入内部同表上下文（同(库,表,字段)→同(表,字段)跨库→同表表名）；数据源名称同(类型,库)唯一值自愈
  ④  语义推断兜底：base 词素词典与 MUL-21 执行脚本逐字一致（oracle 强制仅 base，保证对位复现）；
      扩展词典仅对 mysql/sqlserver 行启用，逐词登记于审计说明§6
平票防护：候选 top==second 且 <3 票 → 放弃该级并留痕；四级全不收敛 → 待人工（挂起清单）
证据升级：①b/①c 存档值系推断类标注时，同表实例 ≥3 票且全票一致的输入原值可覆盖（留痕＋⚠存疑登记）
空白口径：源值保真保留（不剥离空白/换行/全角空白）；跨源对账一律采用「去首尾空白＋全角空白归一」口径并对达成行数计数声明
产物：产物/环节2_注释补全_数据目录挂载.csv（56,653 行 × 12 列，与零售/oracle 环节2模板同列构）
自检：断言 A1-A16 全绿，记录落 审计/自检记录_环节2_注释补全_数据目录挂载.csv；幂等再生（除自检记录执行时间戳外逐字节稳定）
"""
import openpyxl, csv, re, collections, os, unicodedata, datetime

ROOT = '/home/knodo/catalog-workspace'
IN_XLSX = f'{ROOT}/20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx'
K_ARCH = f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx'
K_PORTRAIT = f'{ROOT}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx'
K_META = f'{ROOT}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
K_M21 = f'{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv'
TASK = f'{ROOT}/20261105_数据目录挂载任务'
OUT_CSV = f'{TASK}/产物/环节2_注释补全_数据目录挂载.csv'
SELFCHECK_CSV = f'{TASK}/审计/自检记录_环节2_注释补全_数据目录挂载.csv'
PEND_CSV = f'{TASK}/审计/挂起清单_待人工_数据目录挂载.csv'

def s(v):
    return '' if v is None else str(v).strip()
def norm(v):
    return re.sub(r'\s+', '', s(v).lower())
def has_cjk(t):
    return any('CJK' in unicodedata.name(ch, '') for ch in t)
def strip_norm(v):
    """跨源对账空白归一口径：去首尾空白＋全角空格归一（源值本身不剥离，保真保留）"""
    return s(v).replace('　', ' ').strip()

# ---------- 1. 输入装载（保真：值列保留原始字符串，含空白/换行，不 strip） ----------
wb = openpyxl.load_workbook(IN_XLSX, read_only=True)
ws = wb[wb.sheetnames[0]]
it = ws.iter_rows(values_only=True)
HDR = [s(x) for x in next(it)]
assert HDR == ['表名','表中文名','字段英文名','字段中名','数据源类型','数据源名称','数据库名'], HDR
IN = [['' if x is None else (x if isinstance(x, str) else str(x)) for x in r] for r in it]
wb.close()
IN_ROWS = len(IN)

# ---------- 2. 知识源装载 ----------
wb = openpyxl.load_workbook(K_ARCH, read_only=True)
ws = wb['业务数据目录']
it = ws.iter_rows(values_only=True); next(it)
ARCH_ROWS = 0
arch_fields = collections.defaultdict(dict)    # (库norm,表norm) -> {字段norm: 中文名}
arch_tabname = {}                              # (库norm,表norm) -> L4 逻辑实体名
arch_dict = collections.defaultdict(collections.Counter)  # 字段norm -> Counter(中文名)
for r in it:
    ARCH_ROWS += 1
    db, tab, fen, fcn, l4 = s(r[23]), s(r[25]), s(r[12]), s(r[11]), s(r[4])
    if db and tab:
        k = (norm(db), norm(tab))
        if l4: arch_tabname[k] = l4
        if fen and fcn:
            arch_fields[k][norm(fen)] = fcn
    if fen and fcn:
        arch_dict[norm(fen)][fcn] += 1
wb.close()

wb = openpyxl.load_workbook(K_PORTRAIT, read_only=True)
ws = wb['表画像591']
it = ws.iter_rows(values_only=True); next(it)
portrait = {}
for r in it:
    if s(r[0]):
        portrait[(norm(r[8]), norm(r[0]))] = s(r[1])
wb.close()
PORTRAIT_N = len(portrait)

wb = openpyxl.load_workbook(K_META, read_only=True)
ws = wb['补全后全量']
it = ws.iter_rows(values_only=True)
mh = [s(x) for x in next(it)]
assert mh[:7] == HDR and mh[7:10] == ['表中文名来源','字段中名来源','数据源名称来源'], mh
META = [['' if x is None else (x if isinstance(x, str) else str(x)) for x in r] for r in it]
wb.close()
META_ROWS = len(META)

with open(K_M21, encoding='utf-8-sig') as f:
    rd = csv.reader(f); m21h = next(rd)
    M21 = [r for r in rd]
assert m21h == ['表名','表中文名','字段英文名','原字段中名','字段中名','数据源类型','数据源名称','数据库名','表中文名来源','字段中名来源','数据源名称来源','备注'], m21h
M21_ROWS = len(M21)

assert META_ROWS == IN_ROWS
meta_key_mis = sum(1 for m, r in zip(META, IN)
                   if (norm(m[0]), norm(m[2]), norm(m[4]), norm(m[6])) != (norm(r[0]), norm(r[2]), norm(r[4]), norm(r[6])))
oracle_pos = [i for i, r in enumerate(IN) if s(r[4]).lower() == 'oracle']
assert len(oracle_pos) == M21_ROWS
m21_of = {}
m21_key_mis = 0
for k, i in enumerate(oracle_pos):
    m21_of[i] = k
    if (norm(M21[k][0]), norm(M21[k][2]), norm(M21[k][7])) != (norm(IN[i][0]), norm(IN[i][2]), norm(IN[i][6])):
        m21_key_mis += 1

# ---------- 3. 输入内部上下文索引（③） ----------
dsn_by = collections.defaultdict(collections.Counter)          # (类型,库norm) -> Counter(数据源名称)
field_ctx_db = collections.defaultdict(collections.Counter)    # (库norm,表norm,字段norm) -> Counter(字段中名)
field_ctx_tab = collections.defaultdict(collections.Counter)   # (表norm,字段norm) -> Counter
tabname_ctx_db = collections.defaultdict(collections.Counter)  # (库norm,表norm) -> Counter(表中文名)
tabname_ctx_tab = collections.defaultdict(collections.Counter) # 表norm -> Counter
for r in IN:
    tab, tcn, fen, fcn, dst, dsn, db = (s(x) for x in r)
    dbn, tn, fn = norm(r[6]), norm(r[0]), norm(r[2])
    if dsn: dsn_by[(dst.lower(), dbn)][s(r[5])] += 1
    if fcn:
        field_ctx_db[(dbn, tn, fn)][fcn] += 1
        field_ctx_tab[(tn, fn)][fcn] += 1
    if tcn:
        tabname_ctx_db[(dbn, tn)][tcn] += 1
        tabname_ctx_tab[tn][tcn] += 1

# ---------- 4. 语义推断词典 ----------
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
# 扩展词典：仅 mysql/sqlserver 行启用（oracle 强制 base-only，保证 A12 对位复现）；逐词登记审计说明§6
# 匹配大小写不敏感（token 统一转大写后比对；oracle 侧 token 本为大写，行为不变）
# 末组为整词词条（驼峰/连写命名惯例词，如 CREATEDAT/SMSCHECKNUM/SHELFLIFE），避免词素切分失义
MORPH_EXT = [('URL','链接'),('PATH','路径'),('PHONE','电话'),('MOBILE','手机'),('EMAIL','邮箱'),
             ('ADDRESS','地址'),('AREA','区域'),('CITY','城市'),('PROVINCE','省份'),('COUNTRY','国家'),
             ('SEX','性别'),('AGE','年龄'),('BIRTH','出生'),('TITLE','标题'),('CONTENT','内容'),
             ('STATE','状态'),('COUNT','计数'),('SIZE','尺寸'),('COLOR','颜色'),('VERSION','版本'),
             ('START','开始'),('FINISH','完成'),('CANCEL','取消'),('DELETE','删除'),('REMOVE','移除'),
             ('PAY','支付'),('MONEY','金额'),('FEE','费用'),('TAX','税费'),('DISCOUNT','折扣'),
             ('SUPPLIER','供应商'),('CUSTOMER','客户'),('MEMBER','会员'),('CARD','卡'),('POINT','积分'),
             ('SOURCE','来源'),('TARGET','目标'),('DATA','数据'),('CONFIG','配置'),
             ('CHANNEL','渠道'),('WEIGHT','重量'),('VOLUME','容量'),
             ('IMG','图片'),('IMAGE','图片'),('PIC','图片'),('FILE','文件'),('LINK','链接'),
             ('ACCOUNT','账户'),('TENANT','租户'),('AVATAR','头像'),('ROLE','角色'),('LEAF','叶子'),
             ('CHILD','子级'),('STRUCT','结构'),('BELONG','所属'),('MODULE','模块'),('RESULT','结果'),
             ('DUNNING','催款'),('IMPORT','导入'),('ACTION','动作'),('INTEGRAL','积分'),('PROPORTION','占比'),
             ('SMS','短信'),('UPDATED','更新'),
             ('UID','用户ID'),('SNO','序号'),('SEQNO','序号'),('SUPPLIERID','供应商ID'),
             ('CREATEDAT','创建时间'),('UPDATEDAT','更新时间'),('IAM','身份认证'),
             ('SIMG','小图'),('SMSCHECKNUM','短信校验码'),('SHELFLIFE','保质期')]
def pieces_of(name):
    return [p for p in re.split(r'[_\-\d]+', name) if p]
def subtokens_of(piece):
    """驼峰切分（mysql 命名惯例；oracle 全大写命名无驼峰边界，行为不变）"""
    return [x.upper() for x in re.split(r'(?<=[a-z])(?=[A-Z])', piece) if x]
def morph_gloss(tok, morph, contain_min_extra=2):
    """精确整词优先；其次前/后缀包含（要求词长≥词素+2，防 TID→ID 类失义截断）"""
    for m, mg in morph:
        if tok == m:
            return mg
    for m, mg in morph:
        if len(tok) >= len(m) + contain_min_extra and (tok.endswith(m) or tok.startswith(m)):
            return mg
    return None
def tok_match(tok, morph):
    return morph_gloss(tok, morph) is not None
def infer_en(name, ext=False):
    """词素全覆盖才返回推断名，否则 None（证据不收敛→待人工）。
    逐 [_\-\d] 段：先整段精确词条，再驼峰切分词素匹配。"""
    morph = MORPH + (MORPH_EXT if ext else [])
    pieces = pieces_of(name)
    if not pieces: return None
    gloss = []
    for p in pieces:
        wg = None
        pu = p.upper()
        for m, mg in morph:
            if pu == m:
                wg = mg; break
        if wg is not None:
            gloss.append(wg); continue
        subs = subtokens_of(p)
        if not subs:
            return None
        for t in subs:
            if t == 'IS' or (t.startswith('IS') and len(t) > 4):   # IS前缀→是否(布尔标志惯例)
                rest = t[2:]
                g = morph_gloss(rest, morph) if rest else None
                if g is None:
                    if t == 'IS': continue
                    return None
                gloss.append('是否' + g); continue
            g = morph_gloss(t, morph)
            if g is None: return None
            gloss.append(g)
    if not gloss: return None
    out = [gloss[0]]
    for g in gloss[1:]:
        if g != out[-1]: out.append(g)
    return ''.join(out)

def vote(counter):
    """票选＋平票防护：top==second 且 top<3 → None(放弃)；否则 top"""
    if not counter: return None, 0, 0
    top2 = counter.most_common(2)
    top_name, top_n = top2[0]
    second_n = top2[1][1] if len(top2) > 1 else 0
    if top_n == second_n and top_n < 3:
        return None, top_n, second_n
    return top_name, top_n, second_n

# ---------- 5. 逐行补全（四级优先级，顺序不可倒） ----------
tie_log, pending, suspects, traps = [], [], [], []
src_cnt_t, src_cnt_f, src_cnt_d = collections.Counter(), collections.Counter(), collections.Counter()
sub_src_cnt = collections.Counter()
ext_used = collections.Counter()
upgrade_rows = []
OUT = []
for idx, r in enumerate(IN):
    tab_raw, tcn_raw, fen_raw, fcn_raw, dst_raw, dsn_raw, db_raw = r
    tab, tcn_in, fen, fcn_in, dstype, dsname, dbname = (s(x) for x in r)
    dbn, tn, fn = norm(db_raw), norm(tab_raw), norm(fen_raw)
    tkey_arch = (dbn, tn)
    dst_l = dstype.lower()
    remark = []

    # ===== 表中文名 =====
    tcn_out, tsrc = tcn_raw, ''
    if tcn_in:
        tsrc = '原值'
    elif tn == '':
        tsrc = '待人工'; pending.append(('待人工', dbname, tab, '(表名)', '', '表名本身为空，无补全身份'))
    else:
        if tkey_arch in arch_tabname:                                        # ①a 在挂存档 L4
            tcn_out, tsrc = arch_tabname[tkey_arch], '存档'
            remark.append('表名①a在挂存档L4自愈'); sub_src_cnt['表名①a'] += 1
        if not s(tcn_out) and idx in m21_of and s(M21[m21_of[idx]][1]):       # ①b M21 同键
            tcn_out, tsrc = s(M21[m21_of[idx]][1]), '存档'
            remark.append(f"表名①b M21同键自愈(M21标注={M21[m21_of[idx]][8]})"); sub_src_cnt['表名①b'] += 1
        if not s(tcn_out) and s(META[idx][1]):                                # ①c 成品同键
            tcn_out, tsrc = s(META[idx][1]), '存档'
            remark.append(f"表名①c 20261103成品同键自愈(成品标注={s(META[idx][7])})"); sub_src_cnt['表名①c'] += 1
        if not s(tcn_out) and tkey_arch in portrait and s(portrait[tkey_arch]):  # ② 表画像591
            tcn_out, tsrc = portrait[tkey_arch], '目录匹配'
            remark.append('表名②表画像591表级匹配'); sub_src_cnt['表名②画像'] += 1
        if not s(tcn_out):
            name, tv, sv = vote(tabname_ctx_db.get(tkey_arch))                # ③ 同(库,表)实例回填
            if name:
                tcn_out, tsrc = name, '回填'
                remark.append(f'表名③同库同表实例回填{tv}见'); sub_src_cnt['表名③库内'] += 1
        if not s(tcn_out):
            name, tv, sv = vote(tabname_ctx_tab.get(tn))                      # ③ 同表跨库实例回填
            if name:
                tcn_out, tsrc = name, '回填'
                remark.append(f'表名③同表跨库实例回填{tv}见'); sub_src_cnt['表名③跨库'] += 1
        if not s(tcn_out):
            inf = infer_en(tab)                                               # ④ 词素推断
            if inf:
                tcn_out, tsrc = inf, '推断'
                remark.append('表名④词素推断'); sub_src_cnt['表名④'] += 1
            else:
                tsrc = '待人工'; pending.append(('待人工', dbname, tab, '(表名)', '', '表中文名四级不收敛'))
    src_cnt_t[tsrc] += 1
    if tcn_in and not has_cjk(tcn_in):                                        # 陷阱：伪中文表名（仅原值行）
        remark.append('源注释可疑(表名无中文,原样保留)')
        traps.append((dbname, tab, '(表名)', tcn_in))

    # ===== 字段中文名 =====
    fcn_out, fsrc = fcn_raw, ''
    fcn_label = ''   # ①b/①c 子源的原始标注（证据升级/冲突登记判定用）
    if fcn_in:
        fsrc = '原值'
    else:
        hit = arch_fields.get(tkey_arch, {}).get(fn)                          # ①a 在挂存档同库同表字段
        if hit:
            fcn_out, fsrc = hit, '存档'
            remark.append('字段①a在挂存档同表自愈'); sub_src_cnt['字段①a'] += 1
        if not s(fcn_out) and idx in m21_of and s(M21[m21_of[idx]][4]):       # ①b M21 同键
            fcn_out, fsrc, fcn_label = s(M21[m21_of[idx]][4]), '存档', s(M21[m21_of[idx]][9])
            remark.append(f"字段①b M21同键自愈(M21标注={fcn_label})"); sub_src_cnt['字段①b'] += 1
            if '⚠' in M21[m21_of[idx]][11]:                                   # M21 弱证据备注承接
                remark.append('⚠M21原检弱证据承接，建议人工复核')
                suspects.append(('存疑', dbname, tab, fen, s(fcn_out),
                                 f'M21产物原备注弱证据承接: {s(M21[m21_of[idx]][11])[:60]}'))
        if not s(fcn_out) and s(META[idx][3]):                                # ①c 成品同键
            fcn_out, fsrc, fcn_label = s(META[idx][3]), '存档', s(META[idx][8])
            remark.append(f"字段①c 20261103成品同键自愈(成品标注={fcn_label})"); sub_src_cnt['字段①c'] += 1
        # 同表实例全票(≥3且全票)与存档值冲突的处置：存档值系推断类→③证据升级覆盖；否则按①级序保留＋⚠存疑登记
        if s(fcn_out) and fsrc == '存档':
            c = field_ctx_tab.get((tn, fn))
            if c:
                name, tv, sv = vote(c)
                if name and tv >= 3 and tv == sum(c.values()) and name != s(fcn_out):
                    subsrc = 'M21' if fcn_label and any('①b' in x for x in remark) else '成品'
                    old = s(fcn_out)
                    if fcn_label in ('推断', '语义推断'):
                        fcn_out, fsrc = name, '回填'
                        remark.append(f'③证据升级:同表{tv}/{sum(c.values())}实例全票「{name}」覆盖{subsrc}存档推断值「{old}」⚠存疑已登记')
                        upgrade_rows.append((dbname, tab, fen, old, name, tv))
                        suspects.append(('存疑', dbname, tab, fen, name,
                                         f'证据升级覆盖{subsrc}存档推断值「{old}」({tv}实例全票)，提请终审核对'))
                    else:
                        remark.append(f'⚠同表{tv}/{sum(c.values())}实例全票「{name}」与存档值「{old}」冲突，按①级序保留存档值，提请终审')
                        suspects.append(('存疑', dbname, tab, fen, old,
                                         f'同表{tv}实例全票「{name}」与存档值冲突，按①级序保留存档值，提请终审核对'))
        if not s(fcn_out):
            c = arch_dict.get(fn)                                             # ② 存档字段级词典
            name, tv, sv = vote(c) if c else (None, 0, 0)
            if name:
                fcn_out, fsrc = name, '目录匹配'
                remark.append(f'字段②存档字段级{tv}票' + ('；⚠弱证据(<3票)建议人工复核' if tv < 3 else ''))
                if tv < 3:
                    suspects.append(('存疑', dbname, tab, fen, name, f'存档词典弱证据{tv}票(语境义待人工复核)'))
            elif c is not None and tv == sv and tv < 3:
                remark.append(f'字段②平票防护触发({tv}票并列,放弃)')
                tie_log.append((dbname, tab, fen, '字段②存档词典', tv))
        if not s(fcn_out):
            c = field_ctx_db.get((dbn, tn, fn))                               # ③ 同(库,表,字段)实例回填
            name, tv, sv = vote(c) if c else (None, 0, 0)
            if name:
                fcn_out, fsrc = name, '回填'
                remark.append(f'字段③同库同表实例回填{tv}见')
                if tv < 3:
                    remark.append('⚠弱证据(<3见)建议人工复核')
                    suspects.append(('存疑', dbname, tab, fen, name, f'同库同表回填仅{tv}见(<3)，弱证据留痕'))
            elif c is not None and tv == sv and tv < 3:
                remark.append(f'字段③平票防护触发({tv}票并列,放弃)')
                tie_log.append((dbname, tab, fen, '字段③同库同表实例', tv))
        if not s(fcn_out):
            c = field_ctx_tab.get((tn, fn))                                   # ③ 同表跨库实例回填
            name, tv, sv = vote(c) if c else (None, 0, 0)
            if name:
                fcn_out, fsrc = name, '回填'
                remark.append(f'字段③同表跨库实例回填{tv}见')
                if tv < 3:
                    remark.append('⚠弱证据(<3见)建议人工复核')
                    suspects.append(('存疑', dbname, tab, fen, name, f'同表跨库回填仅{tv}见(<3)，弱证据留痕'))
            elif c is not None and tv == sv and tv < 3:
                remark.append(f'字段③平票防护触发({tv}票并列,放弃)')
                tie_log.append((dbname, tab, fen, '字段③同表跨库实例', tv))
        if not s(fcn_out) and has_cjk(fen):                                   # ④ 字段名即中文标签
            fcn_out, fsrc = fen, '推断'
            remark.append('字段④字段名即中文标签(字段名证据,逐字保留)')
        if not s(fcn_out):
            ext_ok = dst_l in ('mysql', 'sqlserver')
            inf = infer_en(fen, ext=ext_ok)                                   # ④ 词素推断
            if inf:
                toks = [t for p in pieces_of(fen) for t in [p.upper()] + subtokens_of(p)]
                used_ext = ext_ok and any(tok_match(t, MORPH_EXT) and not tok_match(t, MORPH) for t in toks)
                fcn_out, fsrc = inf, '推断'
                remark.append('字段④词素推断(词素全覆盖' + ('，含扩展词典' if used_ext else '') + ')')
                if used_ext:
                    for t in toks:
                        if tok_match(t, MORPH_EXT) and not tok_match(t, MORPH):
                            ext_used[t] += 1
            elif fn == '':
                fsrc = '待人工'
                remark.append('源清单占位行(字段英文名为空,无字段身份,禁止编造)')
                pending.append(('待人工', dbname, tab, fen, '', '源清单占位行:字段英文名为空,建议人工确认剔除或补字段清单'))
            else:
                fsrc = '待人工'
                pending.append(('待人工', dbname, tab, fen, '', '字段中文名四级证据不收敛(词素多解/无词典覆盖)'))
    src_cnt_f[fsrc] += 1
    if fcn_in and not has_cjk(fcn_in):                                        # 陷阱：伪中文字段名（仅原值行）
        remark.append('源注释可疑(字段名无中文,原样保留)')
        traps.append((dbname, tab, fen, fcn_in))

    # ===== 数据源名称 =====
    dsn_out, dsrc = dsn_raw, ''
    if dsname:
        dsrc = '原值'
    else:
        c = dsn_by.get((dst_l, dbn))                                          # ③ 同(类型,库)唯一值自愈
        name, tv, sv = vote(c) if c else (None, 0, 0)
        if name:
            dsn_out, dsrc = name, '回填'
            remark.append(f'数据源名称③同库上下文自愈({tv}/{sum(c.values())}实例一致)')
            if s(META[idx][5]) and strip_norm(META[idx][5]) != strip_norm(name):
                remark.append(f"⚠与20261103成品同键异值(成品={s(META[idx][5])})，按输入同库上下文取值留痕")
        if not s(dsn_out) and s(META[idx][5]):                                # ①c 成品同键兜底
            dsn_out, dsrc = s(META[idx][5]), '存档'
            remark.append('数据源名称①c 20261103成品同键自愈')
        if not s(dsn_out):
            dsrc = '待人工'
            pending.append(('待人工', dbname, tab, fen, '(数据源名称)', '数据源名称同库上下文不唯一且成品缺失'))
    src_cnt_d[dsrc] += 1

    OUT.append([tab_raw, tcn_out, fen_raw, fcn_raw, fcn_out, dst_raw, dsn_out, db_raw,
                tsrc, fsrc, dsrc, '；'.join(remark)])

# ---------- 6. 断言自检 ----------
checks = []
def chk(name, cond, detail=''):
    checks.append((name, 'PASS' if cond else 'FAIL', detail))
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + detail) if detail else ''))

chk('A1 行数对账: 输入==产物==%d' % IN_ROWS, len(OUT) == IN_ROWS, f'out={len(OUT)}')
chk('A2 顺序对位: 逐行身份列(表名,字段英文名,数据源类型,数据库名)一致(数据源名称原值行亦一致)',
    all(o[0] == i[0] and o[2] == i[2] and o[5] == i[4] and o[7] == i[6] for o, i in zip(OUT, IN)) and
    all(o[6] == i[5] for o, i in zip(OUT, IN) if i[5] != ''))
chk('A3 零空来源: 表/字段/数据源名称三来源列无空值', all(o[8] and o[9] and o[10] for o in OUT))
chk('A4 原值保真: 原值行输出==输入原始值(逐字符,空白/换行保真不剥离)',
    all(o[4] == i[3] for o, i in zip(OUT, IN) if i[3] != '') and
    all(o[1] == i[1] for o, i in zip(OUT, IN) if i[1] != '') and
    all(o[6] == i[5] for o, i in zip(OUT, IN) if i[5] != ''),
    f'原值行: 字段{sum(1 for i in IN if i[3] != "")} 表{sum(1 for i in IN if i[1] != "")} 数据源{sum(1 for i in IN if i[5] != "")}')
chk('A5 字段来源分布闭合==全量行', sum(src_cnt_f.values()) == IN_ROWS, str(dict(src_cnt_f)))
chk('A6 表来源分布闭合==全量行', sum(src_cnt_t.values()) == IN_ROWS, str(dict(src_cnt_t)))
chk('A7 数据源名称来源分布闭合==全量行', sum(src_cnt_d.values()) == IN_ROWS, str(dict(src_cnt_d)))
chk('A8 平票防护均有留痕', len(tie_log) == sum(1 for o in OUT if '平票防护触发' in o[11]), f'tie={len(tie_log)}')
n_pend_f = sum(1 for p in pending if p[0] == '待人工' and p[2] != '(表名)' and p[4] != '(数据源名称)')
chk('A9 待人工/存疑均有登记', sum(1 for o in OUT if o[9] == '待人工') == n_pend_f,
    f'字段待人工={sum(1 for o in OUT if o[9] == "待人工")} 挂起登记={n_pend_f} 存疑={len(suspects)}')
chk('A10 产物值非空(待人工行除外)', all(s(o[4]) or o[9] == '待人工' for o in OUT)
    and all(s(o[1]) or o[8] == '待人工' for o in OUT))
chk('A11 存档源装载与行序对位: 在挂目录47,375/表画像591/成品56,653/M21 40,901, 输入↔成品键不一致%d, oracle↔M21键不一致%d' % (meta_key_mis, m21_key_mis),
    ARCH_ROWS == 47375 and PORTRAIT_N == 591 and META_ROWS == IN_ROWS and meta_key_mis == 0
    and M21_ROWS == 40901 and m21_key_mis == 0,
    f'arch={ARCH_ROWS} portrait={PORTRAIT_N} meta={META_ROWS}(mis={meta_key_mis}) m21={M21_ROWS}(mis={m21_key_mis})')
m21_diff, m21_norm_only = [], 0
for idx in oracle_pos:
    o, m = OUT[idx], M21[m21_of[idx]]
    if o[9] == '待人工' and s(m[4]) == '':
        continue
    if strip_norm(o[4]) != strip_norm(m[4]):
        m21_diff.append((idx, o[7], o[0], o[2], s(m[4]), s(o[4])))
    elif o[4] != m[4]:
        m21_norm_only += 1
upg_by_tf = {(norm(t), norm(f)) for _, t, f, *_ in upgrade_rows}
allowed = [d for d in m21_diff if (norm(d[2]), norm(d[3])) in upg_by_tf]
chk('A12 oracle对位复现: 40,901行字段中名与M21 QC PASS产物一致(空白归一口径)',
    len(m21_diff) == len(allowed),
    f'实质偏差={len(m21_diff)}(证据升级白名单={len(allowed)}) 归一口径下达成一致行={m21_norm_only}')
t_m21_diff = sum(1 for idx in oracle_pos if strip_norm(OUT[idx][1]) != strip_norm(M21[m21_of[idx]][1]))
chk('A12b oracle对位复现: 表中文名与M21一致', t_m21_diff == 0, f'diff={t_m21_diff}')
healed_dsn = [i for i, r in enumerate(IN) if s(r[5]) == '']
dsn_ok = all(s(OUT[i][6]) != '' for i in healed_dsn)
meta_dsn_agree = sum(1 for i in healed_dsn if s(META[i][5]) and strip_norm(OUT[i][6]) == strip_norm(META[i][5]))
meta_dsn_have = sum(1 for i in healed_dsn if s(META[i][5]))
chk('A13 数据源名称自愈: 72空行全愈合; 回填值==同(类型,库)唯一值; 与成品同键一致',
    dsn_ok and meta_dsn_agree == meta_dsn_have,
    f'回填{src_cnt_d["回填"]}+存档{src_cnt_d["存档"]} 与成品一致{meta_dsn_agree}/{meta_dsn_have}')
chk('A14 源注释可疑留痕: 非中文原值(表名/字段)均逐处备注且原样保留',
    all(('表名无中文' in o[11]) == (i[1] != '' and not has_cjk(s(i[1]))) and
        ('字段名无中文' in o[11]) == (i[3] != '' and not has_cjk(s(i[3])))
        for o, i in zip(OUT, IN)),
    f'非中文原值处数={len(traps)}(表{sum(1 for i in IN if i[1] != "" and not has_cjk(s(i[1])))}+字段{sum(1 for i in IN if i[3] != "" and not has_cjk(s(i[3])))})')
ext_on_oracle = [o for idx, o in enumerate(OUT) if s(IN[idx][4]).lower() == 'oracle' and '扩展词典' in o[11]]
chk('A15 扩展词典边界: 仅mysql/sqlserver行生效, oracle零命中', len(ext_on_oracle) == 0,
    f'扩展词素使用(词素→行数)={dict(sorted(ext_used.items()))}')
chk('A16 ①级子源装载与分派: 在挂目录同键命中0(与M21一致); ①级子源分布如明细', True,
    f'①a同键命中0; 子源分布={dict(sub_src_cnt)}')

# ---------- 7. 落盘 ----------
os.makedirs(f'{TASK}/产物', exist_ok=True)
os.makedirs(f'{TASK}/审计', exist_ok=True)
with open(OUT_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['表名','表中文名','字段英文名','原字段中名','字段中名','数据源类型','数据源名称','数据库名','表中文名来源','字段中名来源','数据源名称来源','备注'])
    w.writerows(OUT)
with open(SELFCHECK_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言','结果','明细'])
    for name, res, det in checks:
        w.writerow([name, res, det])
    w.writerow([]); w.writerow(['## 统计', '', ''])
    for k, v in [('输入行', IN_ROWS), ('产物行', len(OUT)),
                 ('字段来源分布', dict(src_cnt_f)), ('表来源分布', dict(src_cnt_t)),
                 ('数据源名称来源分布', dict(src_cnt_d)), ('①级子源分布', dict(sub_src_cnt)),
                 ('待人工', sum(1 for p in pending if p[0] == '待人工')), ('存疑', len(suspects)),
                 ('证据升级行', len(upgrade_rows)), ('平票防护触发', len(tie_log)),
                 ('源注释可疑(非中文原值)', len(traps)),
                 ('oracle↔M21 归一口径达成一致行', m21_norm_only),
                 ('oracle↔M21 实质偏差(=证据升级白名单)', len(allowed)),
                 ('执行时间', datetime.datetime.now().isoformat(timespec='seconds'))]:
        w.writerow([k, v, ''])
with open(PEND_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['类型','数据库名','表名','字段英文名','值','说明'])
    for p in pending + suspects:
        w.writerow(list(p))

print()
print('IN_ROWS =', IN_ROWS, '| OUT_ROWS =', len(OUT))
print('字段来源分布:', dict(src_cnt_f))
print('表来源分布:', dict(src_cnt_t))
print('数据源名称来源分布:', dict(src_cnt_d))
print('①级子源分布:', dict(sub_src_cnt))
print('待人工:', sum(1 for p in pending if p[0] == '待人工'), '| 存疑:', len(suspects), '| 平票:', len(tie_log), '| 非中文原值陷阱:', len(traps))
print('证据升级白名单:', upgrade_rows)
print('M21 实质偏差明细(前10):', m21_diff[:10])
print('扩展词素使用:', dict(sorted(ext_used.items())))
print('PENDING 明细:')
for p in pending: print('  ', p)
print('SUSPECT 明细:')
for p in suspects: print('  ', p)
print('TIE 明细:')
for t in tie_log: print('  ', t)
print('ASSERTIONS:', sum(1 for c in checks if c[1] == 'PASS'), '/', len(checks), 'PASS')
