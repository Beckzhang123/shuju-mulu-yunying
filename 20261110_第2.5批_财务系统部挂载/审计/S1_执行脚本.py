# -*- coding: utf-8 -*-
"""
S1 注释补全 · 第2.5批（财务系统部 14库/375表/6,097唯一字段键）· MUL-276
执行脚本（断言内建，可复跑；重跑零变更）

输入基线 = commit e438856
  输入/需要挂载的表20261109_第2.5批.xlsx   md5 43f340c01bd04646cebac24bed8b9c6b  6,212 行
  输入/参考_第二批切片_S1存档.csv          md5 bb7c42992d617604f97a74a17d89127a  6,097 行
  输入/参考_第二批切片_S0表级.csv          md5 759ee70accacb76c3fa4e4676e1beb1e    375 行
  ①b 上游产物 20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv
                md5 e2499a5ce6bdca7fc372f25ad6396a78（基线内受版本控制）

四级优先级（顺序不可倒，命中即停）
  ①存档    = ①a 存档切片同键直取 ＋ ①b 上游产物同键(库,表,字段,数据源)自愈
  ②目录匹配 = 04_知识/业务数据目录_混合20261103.xlsx 三段键
  ③回填    = 同表同族字段上下文 ＋ 同库同名字段表决（≥3票且 top>second）
  ④推断    = 词素/同族窗口/跨表互证，逐行附依据

SP1 硬门：空白单元格数 = 0；零「待人工」出场。

修后版本（MUL-276 QC 复检必改 I1/I2/I5＋S2，2026-11-10）：
  I1/S2 非中文原值逐处留痕（字段级 659 行＋表级同形 316 行逐行备注）；
  I2 F6 表级改写同步「表中文名来源=默认归一(F6)」；
  I5 brdrel 由 ④显式规则迁至 ③同表上下文回填（级位与依据机制对齐）。
  值面零变化：字段中名/级位/顺序全部不变，仅备注列、F6 来源列与 brdrel 依据列变更。
"""
import hashlib
import os
import re
from collections import Counter, defaultdict

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(BASE, '输入')
OUT_P = os.path.join(BASE, '产物')
OUT_A = os.path.join(BASE, '审计')
REPO = os.path.dirname(BASE)   # 工程仓库根 /home/knodo/catalog-workspace
UPSTREAM = os.path.join(REPO, '20261106_财务管理域全流程', '产物', '环节2', '环节2_注释补全_财务管理.csv')
DIRECTORY = os.path.join(REPO, '04_知识', '业务数据目录_混合20261103.xlsx')

EXPECT = {
    '需要挂载的表20261109_第2.5批.xlsx': '43f340c01bd04646cebac24bed8b9c6b',
    '参考_第二批切片_S1存档.csv': 'bb7c42992d617604f97a74a17d89127a',
    '参考_第二批切片_S0表级.csv': '759ee70accacb76c3fa4e4676e1beb1e',
}
EXPECT_UP = 'e2499a5ce6bdca7fc372f25ad6396a78'

CJK = re.compile(r'[一-鿿]')
SRC_VOCAB = {'原值', '存档', '目录匹配', '回填', '推断'}


def norm_key(s):
    return re.sub(r'[_\-\s]', '', str(s)).lower()


def blank(v):
    return str(v).strip() == ''


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------ 0. 输入装载＋md5 硬断言
for fn, want in EXPECT.items():
    got = md5(os.path.join(IN, fn))
    assert got == want, f'输入 md5 漂移 {fn}: 期望 {want} 实得 {got}'
assert md5(UPSTREAM) == EXPECT_UP, '①b 上游产物 md5 漂移，中止'

xl = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.5批.xlsx'), dtype=str, keep_default_na=False)
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, keep_default_na=False)
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, keep_default_na=False)
up = pd.read_csv(UPSTREAM, dtype=str, keep_default_na=False)

assert list(xl.columns) == ['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名']
N_RAW, N_ARCH, N_S0 = len(xl), len(ar), len(s0)
assert (N_RAW, N_ARCH, N_S0) == (6212, 6097, 375), (N_RAW, N_ARCH, N_S0)

# ------------------------------------------------------------ 1. 首见去重 ＋ 逐行留痕
first, dup_rows = {}, []
for i, r in xl.iterrows():
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    if k in first:
        dup_rows.append((k, i))
    else:
        first[k] = i

recs = []
for k, i in first.items():
    r = xl.loc[i]
    recs.append({
        'key': k, 'idx': i,
        '表名': r['表名'], '表中文名': r['表中文名'], '字段英文名': r['字段英文名'],
        '原字段中名': r['字段中名'], '数据源类型': r['数据源类型'],
        '数据源名称': r['数据源名称'], '数据库名': r['数据库名'],
    })
recs.sort(key=lambda d: d['idx'])
N_KEYS = len(recs)
assert N_KEYS == N_ARCH, f'去重后键数 {N_KEYS} != 存档切片 {N_ARCH}'
assert set(first) == set(zip(ar['数据库名'], ar['表名'], ar['字段英文名'])), '键集与存档切片非 1:1'
assert len(dup_rows) == 115, f'重复多余行 {len(dup_rows)} != 115'

# ------------------------------------------------------------ 2. 证据面装载
arch = {(r['数据库名'], r['表名'], r['字段英文名']): (r['字段中名补全'], r['补全来源'])
        for _, r in ar.iterrows()}
up4 = {}
for _, r in up.iterrows():
    up4.setdefault((r['数据库名'], r['表名'], r['字段英文名'], r['数据源名称']), r['字段中名'])
s0tab = {(r['数据库名'], r['表名']): r['表中文名'] for _, r in s0.iterrows()}

# ② 目录三段键面（ffill 后）
dx = pd.read_excel(DIRECTORY, dtype=str, keep_default_na=False)
dx.columns = [c.strip() for c in dx.columns]
DDB, DTB, DEN, DCN = '数据库', '关联数据表', '数据属性英文名称', '数据属性中文名称'
dx[DDB] = dx[DDB].ffill()
dx[DTB] = dx[DTB].ffill()
dface = {}
for _, r in dx.iterrows():
    db, tb, en = str(r[DDB]).strip(), str(r[DTB]).strip(), str(r[DEN]).strip()
    if db and tb and en:
        dface.setdefault((db.lower(), tb.lower(), en.lower()), r[DCN])
DIR_ROWS = int(((dx[DDB].str.strip() != '') & (dx[DTB].str.strip() != '') & (dx[DEN].str.strip() != '')).sum())
DIR_PAIRS = len({(str(a).strip().lower(), str(b).strip().lower())
                 for a, b in zip(dx[DDB], dx[DTB]) if str(a).strip() and str(b).strip()})

# 同库同名字段表决面（本批输入自身；仅用非空原值计票）
libface = defaultdict(lambda: defaultdict(Counter))
for r in recs:
    if blank(r['原字段中名']):
        continue
    libface[r['数据库名']][r['字段英文名'].lower()][r['原字段中名'].strip()] += 1

# ------------------------------------------------------------ 3. 存档值核验（不照抄）
# 语义错配：存档值与本字段语义不自洽（名实不符／复制粘贴嫌疑）→ 弃用并逐行留痕
MISMATCH = {
    # ③词根合成 把 create_user/update_time 一律赋「创建时间」——时间字段被赋人名/人名被赋时间
    ('etcloud', 'create_user'): '存档③值「创建时间」与字段语义不符（人名字段被赋时间名，词素错配）',
    ('etcloud', 'update_time'): '存档③值「创建时间」与字段语义不符（修改时间被赋创建时间）',
    ('retail_crs', 'create_user'): '存档③值「创建时间」与字段语义不符（人名字段被赋时间名）',
    # _no 编码字段被赋「名称」
    ('retail_crs', 'region_no'): '存档③值「大区名称」与 _no 后缀（编码）不符',
}


def archive_verdict(rec, val, src):
    """返回 (可用值, 说明) —— 说明非空表示弃用原因。"""
    if blank(val):
        return None, '存档值空'
    if not CJK.search(val):
        return None, f'存档值「{val}」无中文字符（字段英文名同形伪中文，非注释）'
    if norm_key(val) == norm_key(rec['字段英文名']):
        return None, f'存档值「{val}」为字段英文名去分隔符同形（机械产物，非注释）'
    mm = MISMATCH.get((rec['数据库名'], rec['字段英文名'].lower()))
    if mm:
        return None, mm
    return val, ''


# ------------------------------------------------------------ 4. ④推断规则面
# 4.1 NC 余额底稿族（CCH_BALANCE_ASSID_ALL）：词素 base 全部有本批/域内证据，
#     未获得中文证据的英文后缀（_FC/_OUT/_CHARGED）原样保留，不臆断。
NC_BASE = {
    'ENDBALANCE': ('期末余额', 'END=期末（同批 NC 族 sb_kmye「期末借方余额/期末贷方余额」）、BALANCE=余额'),
    'INITBALANCE': ('期初余额', 'INIT=期初（同批 sb_kmye「期初借方余额」）、BALANCE=余额'),
    'DEBITAMOUNT': ('借方金额', 'DEBIT=借方（56,653 行语料 DEBIT 命中 40 次「借方调整金额」）、AMOUNT=金额'),
    'CREDITAMOUNT': ('贷方金额', 'CREDIT=贷方（56,653 行语料「贷方调整金额」40 次）'),
    'DEBITQUANTITY': ('借方数量', 'DEBIT=借方、QUANTITY=数量（同批 etcloud「数量」）'),
    'CREDITQUANTITY': ('贷方数量', 'CREDIT=贷方、QUANTITY=数量'),
    'ENDQUATITY': ('期末数量', 'END=期末、QUATITY 系 QUANTITY 拼写变体（本表族 ENDQUANTITY_OUT_CHARGED 同表并存可证）'),
    'ENDQUANTITY': ('期末数量', 'END=期末、QUANTITY=数量（本表正确拼写形态）'),
    'INITQUANTITY': ('期初数量', 'INIT=期初、QUANTITY=数量'),
    'ENDDIRECTION': ('期末余额方向', 'END=期末、DIRECTION=方向（财务管理词根词典 DIRECTION=期末借贷方向）'),
    'INITDIRECTION': ('期初余额方向', 'INIT=期初、DIRECTION=方向（同上词根）'),
    'LOCALDEBITAMOUNT': ('本币借方金额', 'LOCAL=本币（NC 三币种模型 原币/本币/外币，与 _FC 成对）、DEBIT=借方、AMOUNT=金额'),
    'LOCALCREDITAMOUNT': ('本币贷方金额', 'LOCAL=本币（同上）、CREDIT=贷方、AMOUNT=金额'),
    'ACCOUNTCODE': ('科目编码', 'ACCOUNT=科目（同批 NC 族 NC_SLEF_ELEMENTRELATION.ACCOUNT_CODE=科目编码）、CODE=编码'),
    'ACCOUNTNAME': ('科目名称', 'ACCOUNT=科目（同上）、NAME=名称'),
    'ORGNAME': ('机构名称', '同表 ORGCODE=机构编码 构成 code/name 对，ORG=机构、NAME=名称'),
    'ASSID': ('辅助核算ID', 'ASS=辅助核算（ASSITEM 辅助项、NC 辅助核算体系）、ID=标识'),
    'GL_ASSID': ('总账辅助核算ID', 'GL=总账（General Ledger）、ASS=辅助核算、ID=标识'),
}
NC_SUFFIX = {
    '_FC': ('FC', '外币口径后缀 FC 未获得中文证据，原样保留以免臆断'),
    '_OUT': ('OUT', 'OUT 后缀未获得中文证据（语料 *_OUT 多为「出库」但本表为余额底稿无出入库语义），原样保留'),
    '_CHARGED': ('CHARGED', 'CHARGED 后缀未获得中文证据（语料 0 命中中文对应），原样保留'),
}


def nc_compose(field):
    """拆解 NC 余额族字段名 → (中文名, 依据)；无法拆解返回 None。
    多后缀（如 _FC_CHARGED）按序拆链，未获中文证据的后缀**原样保留**，不臆断。"""
    f = field.upper()
    if f == 'GL_ASSID':
        base, ev = NC_BASE['GL_ASSID']
        return base, ev
    if f == 'ASSID':
        return NC_BASE['ASSID']
    sufs, core, evs = [], f, []
    while True:
        hit = next((s for s in NC_SUFFIX if core.endswith(s)), None)
        if not hit:
            break
        txt, ev = NC_SUFFIX[hit]
        sufs.insert(0, txt)
        evs.insert(0, ev)
        core = core[: -len(hit)]
    if core not in NC_BASE:
        return None
    base, ev = NC_BASE[core]
    ev_all = '；'.join([ev] + evs)
    return base + ''.join(sufs), ev_all


# 4.2 逐项显式规则（库, 字段小写）→ (值, 级位, 依据)
EXPLICIT = {
    # ---- etcloud 系统管理族（同表上下文/词素 + 同库表决）
    ('etcloud', 'auto_id'): ('自增ID', '推断',
        '本表族无独立 id 列，auto_id 为代理主键（AUTO=自增、ID=标识）；11 表同构同缺'),
    ('etcloud', 'sender'): ('发送方', '推断', '同表 sms 为短信表（ReceiveTime=接收时间），SENDER 与 RECEIVER 成对；语料 SENDER 命中「发送方」'),
    ('etcloud', 'receiver'): ('接收方', '推断', '同上，接收方（语料 RECEIVER 命中 15 次，含「接收方」）'),
    ('etcloud', 'smscontent'): ('短信内容', '推断', '同表 sms 短信表，SMS=短信、CONTENT=内容；同表 SMSContent 唯一文本体字段'),
    ('etcloud', 'func_id'): ('功能ID', '推断', '表 lic_cust_func（客户功能注册表）外键指向 lic_func.id；语料 func_id 命中「功能ID」'),
    ('etcloud', 'func_type'): ('功能类型', '推断', '同批同族 sys_function.function_type=「功能分类：菜单、按钮等」，取简名功能类型（FUNC=功能、TYPE=类型）'),
    ('etcloud', 'parent_id'): ('父功能ID', '推断', '同批同族 sys_function.parent_function_id=「依赖父功能ID」；lic_func 为树形功能表'),
    ('etcloud', 'app_id'): ('应用ID', '推断', '表 sys_user_app_bind（用户移动端关系表），APP=应用、ID=标识；语料 APP_ID 命中「应用id」'),
    ('etcloud', 'script_code'): ('脚本编码', '推断', '同表 uims_client_init_script 有 script_id=脚本主键、script_name=脚本名，CODE=编码'),
    ('etcloud', 'script_order'): ('脚本顺序', '推断', '同上表族；同批 sys_file_type_field.field_order=「字段顺序」可证 ORDER=顺序'),
    # ---- finance_db 收款表族（上游①b 值仍为混排/伪中文的少数项，按同表同族重推导）
    ('finance_db', 'currency_rate'): ('汇率', '推断', '同表 currency_id 为币种，_rate=汇率；语料 CURRENCY 命中「币种」'),
    ('finance_db', 'currency_id'): ('币种ID', '推断', 'CURRENCY=币种（语料命中 8 次）、ID=标识'),
    ('finance_db', 'bank_id'): ('银行ID', '推断', 'BANK=银行（语料「开户银行」「开户行」）、ID=标识'),
    ('finance_db', 'income_date'): ('收款日期', '推断', '表中文名=收款表，INCOME 在本表族为收款；同表 create_date=创建时间 可证 DATE=日期'),
    ('finance_db', 'income_style_no'): ('收款方式编号', '推断', 'INCOME=收款、STYLE=方式（语料 STYLE 命中「订货形式编码/名称」成对）、NO=编号'),
    ('finance_db', 'income_style_name'): ('收款方式名称', '推断', '同上，NAME=名称'),
    ('finance_db', 'incomed_amount'): ('收款金额', '推断', 'INCOME(D)=收款、AMOUNT=金额（语料 AMOUNT 前缀命中「金额」15 次）'),
    ('finance_db', 'income_type'): ('收款类型', '推断', 'INCOME=收款、TYPE=类型'),
    ('finance_db', 'income_account'): ('收款账号', '推断', '同表 pay_account=付款账号 成对，INCOME=收款、ACCOUNT=账号；语料 income_account 命中「收款账号」'),
    ('finance_db', 'online_pay_number'): ('线上支付单号', '推断', 'ONLINE=线上、PAY=支付、NUMBER=单号；语料 «online支付number» 为伪中文已弃'),
    ('finance_db', 'online_pay_style_name'): ('线上支付方式名称', '推断', '同上，STYLE=方式、NAME=名称'),
    ('finance_db', 'online_pay_style_no'): ('线上支付方式编号', '推断', '同上，NO=编号'),
    ('finance_db', 'verification_amount'): ('核销金额', '推断', 'VERIFICATION=核销（语料「核销状态(0：未核销，1：已核销)」「核销日期」「核销人」）、AMOUNT=金额'),
    ('finance_db', 'verification_status'): ('核销状态', '推断', '同上，STATUS=状态'),
    ('finance_db', 'verification_way'): ('核销方式', '推断', '同上，WAY=方式'),
    ('finance_db', 'error_type'): ('错误类型', '推断', 'ERROR=错误（语料「错误原因」「错误日志信息」）、TYPE=类型'),
    # brdrel 已移至 TAB_SIBLING（③同表上下文回填，级位与依据机制对齐——QC I5）
    # ---- retail_crs 权限用户表（同表上下文：organ_no 已注明对应 managing_city_no，region_no 与之同族）
    ('retail_crs', 'region_no'): ('大区编码', '推断',
        '同表 organ_no 注明「表示部门编号，对应管理城市的 managing_city_no」，managing_city_no=管理城市编码，'
        'region_no 与之同族（REGION=大区、NO=编码）；语料 region_no 272 行中「大区编码/管理大区编码」合计 40 行居前二'),
}
# 同表同族 VIEW 后缀（NC_SLEF_ELEMENT）
SIBLING_VIEW = {
    'ELE_COUNT_METHODNAME': ('元素计算方法名称', '同表 ELE_COUNT_METHOD=「元素计算方法」+ NAME 后缀（方法名）'),
    'ELE_FILTER_CONDITIONVIEW': ('辅助项筛选条件视图', '同表 ELE_FILTER_CONDITION=「辅助项筛选条件」+ VIEW 后缀'),
    'ELE_RELATIONSVIEW': ('科目属性视图', '同表 ELE_RELATIONS=「科目属性」+ VIEW 后缀'),
}
# 同表同族上下文（表级限定；③回填。QC I5：brdrel 的取值机制即同表 brdrl2..5 上下文，
# 依据前缀随机制标 ③，与级位「回填」对齐，不再借道 ④显式规则）
TAB_SIBLING = {
    ('fmdm_brdinfo', 'BRDREL'): (
        '关联联行号',
        '同表 brdrl2/brdrl3/brdrl4/brdrl5 均登记「关联联行号2..5」，brdrel 为其基字段；语料 brdrel 亦命中「关联联行号」'),
    ('fmdm_brdinfo_20230328', 'BRDREL'): (
        '关联联行号',
        '同表 brdrl2/brdrl3/brdrl4/brdrl5 均登记「关联联行号2..5」，brdrel 为其基字段；语料 brdrel 亦命中「关联联行号」'),
}


# ------------------------------------------------------------ 5. 逐行定值
def decide(rec):
    """返回 (字段中名, 级位, 证据说明)。级位 ⊂ 原值/存档/目录匹配/回填/推断。"""
    fld, lib, tab = rec['字段英文名'], rec['数据库名'], rec['表名']
    key3 = rec['key']

    # ①级：原值（非空即保真，逐字符不改写）
    if not blank(rec['原字段中名']):
        return rec['原字段中名'], '原值', '输入非空原值保真（零归一、零改写）'

    # ①a 存档切片
    aval, asrc = arch.get(key3, ('', ''))
    ok, why = archive_verdict(rec, aval, asrc)
    if ok:
        note = '①a 存档切片同键直取'
        if asrc == '①存档自愈':
            note = '①a 存档切片·存档自愈面同键直取'
        elif asrc == '③词根合成':
            note = '①a 存档切片·词根合成面同键直取（复核后采信）'
        if why:
            note += f'；{why}'
        return ok, '存档', note

    # ①b 上游产物同键（库,表,字段,数据源）
    uval = up4.get((lib, tab, fld, rec['数据源名称']), '')
    ok2, why2 = archive_verdict(rec, uval, '①b')
    if ok2:
        return ok2, '存档', f'①b 上游产物同键自愈（20261106 财务管理域环节2，md5 e2499a5c）；{why2}' if why2 \
            else '①b 上游产物同键自愈（20261106 财务管理域环节2，md5 e2499a5c）'

    # ②目录匹配
    dv = dface.get((lib.lower(), tab.lower(), fld.lower()), '')
    if dv and not blank(dv) and CJK.search(str(dv)) and norm_key(dv) != norm_key(fld):
        return str(dv).strip(), '目录匹配', '②目录匹配·三段键(库,表,字段英文名)命中'

    # ③回填：同表同族上下文
    if fld.upper() in SIBLING_VIEW:
        v, ev = SIBLING_VIEW[fld.upper()]
        return v, '回填', f'③同表上下文回填：{ev}'

    # ③回填：同表同族上下文（表级限定；QC I5）
    if (tab, fld.upper()) in TAB_SIBLING:
        v, ev = TAB_SIBLING[(tab, fld.upper())]
        return v, '回填', f'③同表上下文回填：{ev}'

    # ③回填：同库同名字段表决（≥3 票且 top>second；平票防护）
    votes = libface[lib].get(fld.lower())
    if votes:
        mc = votes.most_common()
        top_n = mc[0][1]
        second_n = mc[1][1] if len(mc) > 1 else 0
        if top_n >= 3 and top_n > second_n:
            return mc[0][0], '回填', (
                f'③同库同名字段表决：{lib}.{fld} 已登记 {sum(votes.values())} 行，'
                f'「{mc[0][0]}」{top_n} 票居首（次高 {second_n} 票），满足 ≥3 票且 top>second')

    # ④推断：显式规则
    ex = EXPLICIT.get((lib, fld.lower()))
    if ex:
        return ex[0], ex[1], f'④语义推断：{ex[2]}'

    # ④推断：NC 余额族词素合成
    if lib == 'RETAIL_NC_REPORT' and tab == 'CCH_BALANCE_ASSID_ALL':
        ncr = nc_compose(fld)
        if ncr:
            return ncr[0], '推断', f'④语义推断（NC 余额底稿族词素）：{ncr[1]}'
        if re.fullmatch(r'F(\d+)_(CODE|NAME)', fld.upper()):
            n = re.fullmatch(r'F(\d+)_(CODE|NAME)', fld.upper()).group(1)
            kind = 'CODE' if fld.upper().endswith('CODE') else 'NAME'
            cn = '编码' if kind == 'CODE' else '名称'
            return f'辅助核算项{n}{cn}', '推断', (
                f'④语义推断：本表 F1..F60 为 NC 辅助核算项目序号编码/名称成对'
                f'（同表 {len([x for x in recs if x["表名"] == tab and x["字段英文名"].upper().startswith("F")])} 个 F 列成对出现，'
                f'同域画像定性「F1-F60 为辅助核算维度编码名称」），F{n} 取「辅助核算项{n}」+{cn}')

    # ④推断：兜底词素（带后缀保留，不臆断英文残段）
    tokens = [t for t in re.split(r'[_\-]', fld) if t]
    return f'{fld}', '推断', 'TBD'


for rec in recs:
    v, tier, ev = decide(rec)
    rec['字段中名'], rec['级位'], rec['证据'] = v, tier, ev
    rec['表中文名_补'] = rec['表中文名'] if not blank(rec['表中文名']) else s0tab.get((rec['数据库名'], rec['表名']), '')

# 兜底：仅对「输入原本空白」的行检查是否仍未决（原值行按铁律保真，即便非中文也不改写）
TBD = [r for r in recs
       if blank(r['原字段中名']) and (r['证据'] == 'TBD' or blank(r['字段中名']) or not CJK.search(r['字段中名']))]
if TBD:
    print(f'!! 未决 {len(TBD)} 行：')
    for r in TBD[:40]:
        print('   ', r['数据库名'], r['表名'], r['字段英文名'], '|', r['字段中名'])
    raise SystemExit(1)

print(f'OK 定值完成 {len(recs)} 行')
print(Counter(r['级位'] for r in recs))
# QC I5 自检：brdrel 两表各 1 行走 ③同表上下文回填 通道（级位与依据机制对齐）
assert sum(1 for r in recs if r['证据'].startswith('③同表上下文回填') and r['表名'].startswith('fmdm_brdinfo')) == 2

# ------------------------------------------------------------ 6. 备注（源数据陷阱防御留痕）
# 源注释可疑：存档/上游值语义与字段不自洽，或截断为通用词而丢失限定语
SUSPECT = {
    ('RETAIL_NC_REPORT', 'ENDDIRECTION'): '源注释可疑：存档值「截止」系时间语义，与 DIRECTION（方向）不符，疑与 ENDQUATITY 同行复制',
    ('RETAIL_NC_REPORT', 'ENDQUATITY'): '源注释可疑：存档值「截止」与 ENDDIRECTION 同值不同字段（复制粘贴嫌疑）',
    ('RETAIL_NC_REPORT', 'INITDIRECTION'): '源注释可疑：期初/期末方向族取值不一致（「方向」vs「截止」）',
    ('RETAIL_NC_REPORT', 'CREDITAMOUNT'): '源注释可疑：与同表 DEBITAMOUNT「金额」不对称，「本年累计应减免金额」属别处语境错配',
}
GENERIC = {'编码', '名称', '金额', '数量', '余额', '备注', '状态', '日期', '类型', '编号'}
# 表级「同表多中文名」登记（F6）
MULTI_TAB = {('finance_db', 'tbl_wms_rejection_quality_inspection')}


def fld_nc_note(val, fld):
    """非中文「字段中名」的逐行留痕分类（SKILL §4 陷阱表/A14，QC I1）。
    值为非空原值，按铁律原样保留、不改写；备注仅作诚实披露。"""
    if str(val).strip() == '~':
        return '源值为占位符「~」，非注释亦非空白单元格，按非空原值原样保留（A14 逐处留痕）'
    if norm_key(val) == norm_key(fld):
        return '源值为字段英文名同形（大小写/分隔符差异），非中文注释，按非空原值原样保留（A14 逐处留痕）'
    return '源值为非中文文本（英文枚举/英文说明），按非空原值原样保留（A14 逐处留痕）'


def tab_is_sameform(val, tab):
    """表中文名英文同形判定：去「表」后缀后与表名去分隔符同形（QC S2）。"""
    core = re.sub(r'表$', '', str(val).strip())
    return norm_key(core) == norm_key(tab)


def tab_nc_note(val, tab):
    if tab_is_sameform(val, tab):
        tail = '＋「表」后缀' if str(val).strip() != re.sub(r'表$', '', str(val).strip()) else ''
        return f'表中文名为英文同形（表名{tail}，非中文注释），源值原样保留（A14 同类留痕）'
    return '表中文名不含中文字符，源值原样保留（A14 同类留痕）'


n_nc_fld, n_nc_tab = 0, 0
for r in recs:
    notes = []
    key = (r['数据库名'], r['字段英文名'].upper())
    if r['级位'] in ('存档',) and key in SUSPECT:
        notes.append(SUSPECT[key])
    if r['级位'] in ('存档',) and str(r['字段中名']).strip() in GENERIC:
        notes.append(f'源注释为通用词「{r["字段中名"]}」，未含限定语，按原样保留（不改写）')
    if r['证据'].startswith('③同库同名字段表决'):
        notes.append('平票防护已过：top>second 且 ≥3 票')
    if r['级位'] == '推断':
        notes.append('④级推断，依据见「依据」列')
    # I1：非中文字段中名逐行留痕（全部为非空原值行，零改写）
    if not CJK.search(str(r['字段中名'])):
        notes.insert(0, fld_nc_note(r['字段中名'], r['字段英文名']))
        n_nc_fld += 1
    # S2：表中文名英文同形逐行留痕
    if not CJK.search(str(r['表中文名'])) or tab_is_sameform(r['表中文名'], r['表名']):
        notes.append(tab_nc_note(r['表中文名'], r['表名']))
        n_nc_tab += 1
    r['备注'] = '；'.join(notes)

# 修后自检（QC I1/S2 硬数）：非中文原值行数 == 有备注行数；表级同形全覆盖
assert n_nc_fld == 659, f'非中文字段中名 {n_nc_fld} != 659'
assert n_nc_tab == 316, f'表中文名英文同形 {n_nc_tab} != 316'
assert all(r['备注'].strip() != '' for r in recs if not CJK.search(str(r['字段中名']))), '非中文行存在空备注'

# 表中文名（本批 375/375 非空，零补全）＋ 表级多值归一（F6 默认案）
# F6：finance_db.tbl_wms_rejection_quality_inspection 同表两值，委托卡口径取「业务含义清晰侧」，
#     即「拒收质检主表」；另一值「拒收质检主表（无业务含义）」在备注逐行登记，原值不丢失。
F6 = ('finance_db', 'tbl_wms_rejection_quality_inspection')
F6_CHOSEN, F6_ALT = '拒收质检主表', '拒收质检主表（无业务含义）'
f6_touched = 0
for r in recs:
    if (r['数据库名'], r['表名']) == F6 and r['表中文名'] == F6_ALT:
        r['表中文名'] = F6_CHOSEN
        r['表来源覆写'] = '默认归一(F6)'   # QC I2：表级改写须同步来源列，不得仍标「原值(①级)」
        r['表级备注'] = (f'〔默认·待南山确认〕同表两值：源值「{F6_ALT}」按委托卡口径取业务含义清晰侧'
                       f'「{F6_CHOSEN}」；原值已在审计/去重留痕登记，未丢失')
        f6_touched += 1
assert f6_touched == 26, f'F6 归一应触及 26 行，实得 {f6_touched}'
# QC I2 自检：表级来源覆写恰为 F6 26 行，且全表仅此 26 行来源非「原值(①级)」
assert sum(1 for r in recs if r.get('表来源覆写') == '默认归一(F6)') == 26

# ------------------------------------------------------------ 7. 产物写出
OUT_COLS = ['表名', '表中文名', '字段英文名', '原字段中名', '字段中名', '数据源类型', '数据源名称',
            '数据库名', '表中文名来源', '字段中名来源', '数据源名称来源', '补全来源', '备注', '依据', '输入行号']
out = []
for r in recs:
    out.append({
        '表名': r['表名'],
        '表中文名': r['表中文名'],
        '字段英文名': r['字段英文名'],
        '原字段中名': r['原字段中名'] if not blank(r['原字段中名']) else '（源空）',
        '字段中名': r['字段中名'],
        '数据源类型': r['数据源类型'],
        '数据源名称': r['数据源名称'],
        '数据库名': r['数据库名'],
        '表中文名来源': r.get('表来源覆写', '原值(①级)' if not blank(r['表中文名']) else '存档(①级·S0表级切片)'),
        '字段中名来源': {
            '原值': '原值(①级)', '存档': '存档(①级)', '目录匹配': '目录匹配(②级)',
            '回填': '回填(③级)', '推断': '推断(④级)',
        }[r['级位']],
        '数据源名称来源': '原值(①级)',
        '补全来源': r['级位'],
        '备注': '；'.join(x for x in (r.get('表级备注', ''), r['备注']) if x),
        '依据': r['证据'],
        '输入行号': r['idx'] + 2,     # Excel 行号（表头占第 1 行）
    })
odf = pd.DataFrame(out, columns=OUT_COLS)
assert len(odf) == 6097
p_out = os.path.join(OUT_P, 'S1_注释补全.csv')
odf.to_csv(p_out, index=False, encoding='utf-8-sig')

# 7.1 去重留痕
trail = []
for k, i in dup_rows:
    keep = first[k]
    kv, kvsrc = xl.loc[keep, '字段中名'], xl.loc[i, '字段中名']
    same_val = kv == kvsrc
    trail.append({
        '数据库名': k[0], '表名': k[1], '字段英文名': k[2],
        '原始行号(被去重)': i + 2, '保留行号(首见)': keep + 2,
        '保留行字段中名': kv, '被去重行字段中名': kvsrc,
        '值是否一致': '一致' if same_val else '不一致',
        '保留行表中文名': xl.loc[keep, '表中文名'], '被去重行表中文名': xl.loc[i, '表中文名'],
        '表中文名是否一致': '一致' if xl.loc[keep, '表中文名'] == xl.loc[i, '表中文名'] else '不一致（F6 同表多中文名，已按默认取业务含义清晰侧）',
        '保留行数据源名称': xl.loc[keep, '数据源名称'], '被去重行数据源名称': xl.loc[i, '数据源名称'],
        '说明': ('重复键为非空原值镜像，首见保留即保真' if (not blank(kv) and same_val) else
                 ('重复键首见与后续均为空，按首见去重' if (blank(kv) and blank(kvsrc)) else
                  '被去重行含非空中文名且与保留行不同，禁静默丢弃（见值是否一致列）')),
    })
tdf = pd.DataFrame(trail)
assert len(tdf) == 115
p_trail = os.path.join(OUT_A, 'S1_重复字段行去重留痕.csv')
tdf.to_csv(p_trail, index=False, encoding='utf-8-sig')

print('产物已写出：', p_out, len(odf))
print('留痕已写出：', p_trail, len(tdf))
print(Counter(r['级位'] for r in recs))

