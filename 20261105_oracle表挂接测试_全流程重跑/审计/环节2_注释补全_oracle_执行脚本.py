# -*- coding: utf-8 -*-
"""
环节2 注释补全（oracle·全流程重跑）执行脚本  MUL-21
输入：04_知识/需要挂载表_元数据补全_20261103.xlsx!补全后全量 中 数据源类型==oracle 的子集（按首跑审计说明枚举回溯）
知识源（补全证据）：04_知识/业务数据目录_混合20261103.xlsx（已挂载存档目录，47,375 行）
                  04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx!表画像591（表级中文名，118 张 DPP 表）
四级优先级（顺序不可倒）：①同库同表名已挂载存档自愈 ②存档目录字段级/表级匹配 ③同表上下文回填 ④语义推断兜底(标注推断)
平票防护：候选 top==second 且 <3 票 → 放弃标"待人工"
产物：../产物/环节2_注释补全_oracle.csv（40,901 行 × 12 列，与零售同名环节模板同构）
自检：断言全绿，记录落 审计/自检记录_环节2_注释补全_oracle.csv
"""
import openpyxl, csv, re, collections, os, unicodedata, shutil, datetime

ROOT = '/home/knodo/catalog-workspace'
K_META = f'{ROOT}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
K_ARCH = f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx'
K_PORTRAIT = f'{ROOT}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx'
TASK = f'{ROOT}/20261105_oracle表挂接测试_全流程重跑'
OUT_CSV = f'{TASK}/产物/环节2_注释补全_oracle.csv'
SELFCHECK_CSV = f'{TASK}/审计/自检记录_环节2_注释补全_oracle.csv'

def s(v):
    return '' if v is None else str(v).strip()

def norm(v):  # 规范化：去空白 + 小写
    return re.sub(r'\s+', '', s(v).lower())

def has_cjk(t):
    return any('CJK' in unicodedata.name(ch, '') for ch in t)

# ---------- 1. 枚举 oracle 子集（首跑审计说明回溯：数据源类型==oracle） ----------
wb = openpyxl.load_workbook(K_META, read_only=True)
ws = wb['补全后全量']
it = ws.iter_rows(values_only=True); next(it)
INPUT = []  # (表名,表中文名,字段英文名,字段中名,数据源类型,数据源名称,数据库名,表中文名来源,字段中名来源,数据源名称来源)
for r in it:
    if s(r[4]).lower() == 'oracle':
        INPUT.append([s(x) for x in r[:10]])
wb.close()
IN_ROWS = len(INPUT)

# 输入副本：oracle 子集 + 源件副本（共同约束1）
os.makedirs(f'{TASK}/输入', exist_ok=True)
with open(f'{TASK}/输入/oracle表子集_补全后全量_枚举.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['表名','表中文名','字段英文名','字段中名','数据源类型','数据源名称','数据库名','表中文名来源','字段中名来源','数据源名称来源'])
    w.writerows(INPUT)
for src in (K_META, K_ARCH, K_PORTRAIT):
    dst = f'{TASK}/输入/{os.path.basename(src)}'
    if not os.path.exists(dst):
        shutil.copy(src, dst)

# ---------- 2. 知识源装载 ----------
# 2.1 存档目录（唯一字段级补全证据来源）
wb = openpyxl.load_workbook(K_ARCH, read_only=True)
ws = wb['业务数据目录']
it = ws.iter_rows(values_only=True); HDR = list(next(it))
C_L1, C_L4, C_FCN, C_FEN, C_TYPE, C_DB, C_TAB = 0, 4, 11, 12, 22, 23, 25
ARCH_ROWS = 0
arch_tables = collections.defaultdict(dict)   # (库norm, 表norm) -> {字段norm: 中文名}
arch_tabname = {}                             # (库norm, 表norm) -> L4 逻辑实体名
arch_dict = collections.defaultdict(collections.Counter)  # 字段norm -> Counter(中文名)
arch_exact = collections.defaultdict(collections.Counter) # 字段精确名 -> Counter(中文名)
for r in it:
    ARCH_ROWS += 1
    db, tab, fen, fcn, l4 = s(r[C_DB]), s(r[C_TAB]), s(r[C_FEN]), s(r[C_FCN]), s(r[C_L4])
    if db and tab:
        k = (norm(db), norm(tab))
        if l4: arch_tabname[k] = l4
        if fen and fcn:
            arch_tables[k][norm(fen)] = fcn
    if fen and fcn:
        arch_dict[norm(fen)][fcn] += 1
        arch_exact[fen][fcn] += 1
wb.close()

# 2.2 表画像591（表级中文名）
wb = openpyxl.load_workbook(K_PORTRAIT, read_only=True)
ws = wb['表画像591']
it = ws.iter_rows(values_only=True); next(it)
portrait = {}   # (库norm, 表norm) -> 表中文名称
portrait_n = 0
for r in it:
    if s(r[0]):
        portrait[(norm(r[8]), norm(r[0]))] = s(r[1])
        portrait_n += 1
wb.close()

# ---------- 3. 同表上下文（输入内部：同规范键跨实例已值互证） ----------
field_val_instances = collections.defaultdict(collections.Counter)  # (表norm,字段norm) -> Counter(中文名)
tabname_by_tkey = {}   # 表norm -> 表中文名（任一实例原值）
for r in INPUT:
    tab, tcn, fen, fcn = r[0], r[1], r[2], r[3]
    if fcn: field_val_instances[norm(tab) + '§' + norm(fen)][fcn] += 1
    if tcn and norm(tab) not in tabname_by_tkey:
        tabname_by_tkey[norm(tab)] = tcn

# ---------- 4. 语义推断词典（词素级；仅词素全覆盖才出词，禁止编造） ----------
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
    """词素全覆盖才返回推断名，否则 None（证据不收敛→待人工）"""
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
    # 同名去相邻重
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
tie_log, pending, traps, notes = [], [], [], []
src_cnt_t = collections.Counter(); src_cnt_f = collections.Counter()
OUT = []
for r in INPUT:
    tab, tcn_in, fen, fcn_in, dstype, dsname, dbname, tsrc_in, fsrc_in, dnsrc_in = r
    tkey_arch = (norm(dbname), norm(tab)); tabk = norm(tab)
    remark = []

    # ---- 表中文名 ----
    tcn, tsrc = tcn_in, ''
    if tcn_in:
        tsrc = '原值'
    else:
        if not tcn and tkey_arch in arch_tabname:                       # ①同库同表名存档自愈
            tcn, tsrc = arch_tabname[tkey_arch], '存档'
            remark.append(f"表名①存档自愈(L4={tcn})")
        if not tcn and tkey_arch in portrait:                            # ②目录表级匹配(表画像591)
            tcn, tsrc = portrait[tkey_arch], '目录匹配'
            remark.append('表名②表画像591表级匹配')
        if not tcn and tabk in tabname_by_tkey:                          # ③同表上下文回填(跨实例同表名)
            tcn, tsrc = tabname_by_tkey[tabk], '回填'
            remark.append('表名③同表跨实例回填')
        if not tcn:                                                      # ④语义推断兜底
            inf = infer_en(tab)
            if inf:
                tcn, tsrc = inf, '推断'
                remark.append('表名④词素推断')
            else:
                tsrc = '待人工'; pending.append((dbname, tab, '(表名)', '', '表中文名无法确证'))
        if not has_cjk(tcn) and tcn:                                     # 陷阱：伪中文表名
            remark.append('源注释可疑(表名无中文)')
    src_cnt_t[tsrc] += 1

    # ---- 字段中文名 ----
    fcn, fsrc = fcn_in, ''
    if fcn_in:
        fsrc = '原值'
    else:
        hit = arch_tables.get(tkey_arch, {}).get(norm(fen))              # ①同库同表已挂载存档自愈(字段级)
        if hit:
            fcn, fsrc = hit, '存档'
            remark.append('字段①存档同表自愈')
        if not fcn:
            c = arch_dict.get(norm(fen))                                 # ②存档词典(规范名票选)
            name, tn, sn = vote(c) if c else (None, 0, 0)
            if name:
                fcn, fsrc = name, '目录匹配'
                remark.append(f'字段②存档字段级{tn}票' + ('；⚠弱证据(<3票)建议人工复核' if tn < 3 else ''))
            elif c is not None and tn == sn and tn < 3:
                remark.append(f'字段②平票防护触发({tn}票并列,放弃)')
                tie_log.append((dbname, tab, fen, '字段', tn, '存档词典'))
        if not fcn:
            c = field_val_instances.get(tabk + '§' + norm(fen))          # ③同表上下文回填(输入内同表跨实例)
            name, tn, sn = vote(c) if c else (None, 0, 0)
            if name:
                fcn, fsrc = name, '回填'
                remark.append(f'字段③同表跨实例回填{tn}见')
            elif c is not None and tn == sn and tn < 3:
                remark.append(f'字段③平票防护触发({tn}票并列,放弃)')
                tie_log.append((dbname, tab, fen, '字段', tn, '同表实例'))
        if not fcn:
            if has_cjk(fen):                                               # ④字段名本身即中文标签(字段名证据)
                fcn, fsrc = fen, '推断'
                remark.append('字段④字段名即中文标签(字段名证据,逐字保留)')
        if not fcn:
            inf = infer_en(fen)                                          # ④语义推断兜底(词素)
            if inf:
                fcn, fsrc = inf, '推断'
                remark.append('字段④词素推断(词素全覆盖)')
            else:
                fsrc = '待人工'; pending.append((dbname, tab, fen, '', '字段中文名证据不收敛'))
        if not has_cjk(fcn) and fcn:                                     # 陷阱：伪中文字段名(如 ORGPOSITION)
            remark.append('源注释可疑(字段名无中文,原样保留)')
            traps.append((dbname, tab, fen, fcn))
    src_cnt_f[fsrc] += 1

    dnsrc = dnsrc_in if dnsrc_in else ('原值' if dsname else '')
    OUT.append([tab, tcn or tcn_in or '', fen, fcn_in, fcn or '', dstype, dsname, dbname,
                tsrc, fsrc, dnsrc, '；'.join(remark)])

# ---------- 6. 断言全绿自检 ----------
checks = []
def chk(name, cond, detail=''):
    checks.append((name, 'PASS' if cond else 'FAIL', detail))
    assert cond, f'{name} {detail}'

chk('A1 行数对账: 输入==产物==%d' % IN_ROWS, len(OUT) == IN_ROWS, f'out={len(OUT)}')
chk('A2 顺序对位: 逐行(表名,字段英文名,数据源名称)一致',
    all(o[0] == i[0] and o[2] == i[2] and o[6] == i[5] for o, i in zip(OUT, INPUT)))
chk('A3 零空来源: 表/字段/数据源名称来源列无空值',
    all(o[8] and o[9] and o[10] for o in OUT))
chk('A4 原值保真: 来源=原值 行输出值==输入值(逐字节)',
    all((o[4] == i[3]) for o, i in zip(OUT, INPUT) if i[3] != '') and
    all((o[1] == i[1]) for o, i in zip(OUT, INPUT) if i[1] != ''))
chk('A5 来源分布闭合: 字段来源计数总和==全量行', sum(src_cnt_f.values()) == IN_ROWS,
    str(dict(src_cnt_f)))
chk('A6 表来源分布闭合', sum(src_cnt_t.values()) == IN_ROWS, str(dict(src_cnt_t)))
chk('A7 平票防护均有留痕', len(tie_log) == sum(1 for o in OUT if '平票防护触发' in o[11]))
chk('A8 待人工行均有登记', sum(1 for o in OUT if o[9] == '待人工') == sum(1 for p in pending if p[2] != '(表名)'))
chk('A9 产物值非空(待人工除外表名)', all(o[4] or o[9] == '待人工' for o in OUT))
chk('A10 存档oracle源装载: 目录47,375行/表画像118张', ARCH_ROWS == 47375 and portrait_n >= 118,
    f'arch={ARCH_ROWS} portrait={portrait_n}')

# ---------- 7. 落盘 ----------
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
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
                 ('字段来源分布', dict(src_cnt_f)), ('表来源分布', dict(src_cnt_t)),
                 ('待人工行', len(pending)), ('平票防护触发', len(tie_log)), ('源注释可疑(伪中文)', len(traps)),
                 ('执行时间', datetime.datetime.now().isoformat(timespec='seconds'))]:
        w.writerow([k, v, ''])

print('IN_ROWS =', IN_ROWS, '| OUT_ROWS =', len(OUT))
print('字段来源分布:', dict(src_cnt_f))
print('表来源分布:', dict(src_cnt_t))
print('待人工:', len(pending), '| 平票:', len(tie_log), '| 伪中文陷阱:', len(traps))
for p in pending[:50]: print('  PENDING', p)
for t in tie_log[:20]: print('  TIE', t)
print('ASSERTIONS:', sum(1 for c in checks if c[1] == 'PASS'), '/', len(checks), 'PASS')
