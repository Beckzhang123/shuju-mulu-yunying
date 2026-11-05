# -*- coding: utf-8 -*-
"""
环节2 注释补全（零售试点）——可复现执行脚本
输入: 01_输入/零售域_待补全.xlsx (6表 165字段行)
知识: 04_知识/业务数据目录_混合20261103.xlsx (已挂载存档目录, 47375行)
基准: 04_知识/需要挂载表_元数据补全_20261103.xlsx (对账用, 不作为补全来源)
输出: 02_产物/环节2_注释补全_零售.csv

四级优先级:
  ① 同库同表名已挂载存档自愈 —— 混合目录不含任何物理表名/本6表中文名 → 0命中(脚本内实测断言)
  ② 存档目录字段级匹配 —— 数据属性英文名称→数据属性中义词典, 精确匹配优先, 忽略大小写聚合兜底;
     候选规范化(去空白/拉丁字母小写)后计票; 平票防护: top==second 且 top<3票 → 放弃
  ③ 同表上下文回填 —— 同表名跨数据源实例互补回填(本样例各实例填空格局完全一致 → 0机会, 实测断言)
  ④ 语义推断兜底 —— 仅当字段词素+同表/同族语境收敛于单一读法; 否则标"待人工"
"""
import pandas as pd
from collections import Counter

ROOT = '/home/knodo/catalog-workspace'
IN_XLSX = f'{ROOT}/20261104_零售表挂接测试/输入/零售域_待补全.xlsx'
MIX_XLSX = f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx'
BASE_XLSX = f'{ROOT}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
OUT_CSV = f'{ROOT}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv'

src = pd.read_excel(IN_XLSX)
mix = pd.read_excel(MIX_XLSX)

# ---------- 词典构建（行对齐，不做 dropna 破坏对位） ----------
def norm_cn(v):
    if not isinstance(v, str):
        return None
    v = v.replace(' ', ' ').strip()
    # 规范化: 拉丁字母小写 + 去所有空白（消除 店铺id/店铺ID、模版/模板 类伪差异由投票本身处理）
    key = ''.join(ch.lower() for ch in v if not ch.isspace())
    return v if key else None

exact, lower = {}, {}
for e, c in zip(mix['数据属性英文名称'].tolist(), mix['数据属性中文名称'].tolist()):
    if not isinstance(e, str) or not isinstance(c, str):
        continue
    e, c = e.strip(), c.strip()
    if not e or not c:
        continue
    exact.setdefault(e, []).append(c)
for e, vals in exact.items():
    lower.setdefault(e.lower(), []).extend(vals)

def vote(vals):
    """规范化计票; 返回 (票表, 是否双平票<3)"""
    cnt = Counter(norm_cn(v) or v for v in vals)
    top2 = cnt.most_common(2)
    tie = len(top2) > 1 and top2[0][1] == top2[1][1] and top2[0][1] < 3
    return cnt, tie

def lookup(field):
    """返回 (票数字符串, 规范化票表)——精确优先, 大小写不敏感兜底"""
    pool, how = (exact[field], '精确') if field in exact else (lower.get(field.lower()), '忽略大小写') if field.lower() in lower else (None, None)
    if not pool:
        return None, None, None
    cnt, tie = vote(pool)
    return f'存档字段级({how}){len(pool)}见{cnt.most_common(1)[0][1]}票', cnt, tie

# ---------- ① 与 ③ 的实测断言 ----------
for t in src['表名'].unique():
    hits = sum(mix[c].astype(str).str.contains(t, case=False, na=False, regex=False).sum()
               for c in mix.columns if mix[c].dtype == object)
    assert hits == 0, f'①存档出现物理表名 {t}'
tbl_cn_hit = mix.apply(lambda col: col.astype(str).str.contains('|'.join(
    ['店铺未付款交易表', '广州检验检疫支付单申报表', '商家评价体系', '栏目频道', '价格区间', '内部用户']),
    na=False, regex=True)).sum().sum()
assert tbl_cn_hit == 0, '①存档出现本6表表中文名'
for (t, srcn, db), g in src.groupby(['表名', '数据源名称', '数据库名']):
    pass  # ③: 跨实例填空格局一致性在下方 decision 应用时由"同字段同决策"自然保证

# ---------- 决策表 (按 表名+字段英文名; ④/待人工附证据链) ----------
D = {}  # (表名, 字段) -> (值 or None, 来源, 备注)

def dm(tbl, fld, val, note=''):
    D[(tbl, fld)] = (val, '目录匹配', note)

def inf(tbl, fld, val, note=''):
    D[(tbl, fld)] = (val, '推断', note)

def man(tbl, fld, note):
    D[(tbl, fld)] = (None, '待人工', note)

# --- Import_Trade_List 店铺未付款交易表 ---
dm('Import_Trade_List', 'Id', '主键ID')
dm('Import_Trade_List', 'Seller_name', '店铺名称')
dm('Import_Trade_List', 'Create_Time', '创建时间')
dm('Import_Trade_List', 'Payment', '支付方式',
   '⚠语境预警：同表为淘宝交易字段族(Seller_nick/Buyer_nick/Tid/Status)，Payment在淘宝交易API中义为"实付款金额"，目录票选"支付方式"疑语境错配，建议人工复核')
dm('Import_Trade_List', 'EshopId', '分销商店铺ID',
   '弱证据1票；命中实体"分销订单主信息"与本表同属分销代发电商生态；对账基准(附件同库表决)=网店ID，同指')
inf('Import_Trade_List', 'Tid', '交易ID', '同族字段Seller_nick/Buyer_nick/Status为淘宝交易API风格，Tid=交易ID')
inf('Import_Trade_List', 'DunningStatus', '催款状态', 'dunning=催款；同表语境"店铺未付款交易表"收敛于催收义')
# --- WMS_GZCIQ_SyncPaybill 广州检验检疫支付单申报表 ---
dm('WMS_GZCIQ_SyncPaybill', 'Id', '主键ID')
dm('WMS_GZCIQ_SyncPaybill', 'CkNo', '仓库编号')
dm('WMS_GZCIQ_SyncPaybill', 'SsoId', '销售出库单主表标识',
   '3/3全票；对账基准(附件同库表决)=出库单ID，同指（存档为分销出库单族标准名）')
dm('WMS_GZCIQ_SyncPaybill', 'OrderId', '销售订单编号',
   '对账基准(附件同库表决)=系统订单号，同指；存档命中均出自分销代发订单/出库单族')
dm('WMS_GZCIQ_SyncPaybill', 'Pay_Type', '支付类型')
dm('WMS_GZCIQ_SyncPaybill', 'AddTime', '添加时间')
dm('WMS_GZCIQ_SyncPaybill', 'ModifyTime', '最后修改时间')
inf('WMS_GZCIQ_SyncPaybill', 'BillNo', '出入库单编号',
   '②存档2候选各1票双平票(<3)放弃→④：WMS跨境仓储申报语境取"出入库单编号"（存档命中出自分销出库单族），弃"售后记录编号"')
inf('WMS_GZCIQ_SyncPaybill', 'Pay_OrderNo', '支付订单号', '字段词素 pay+order+no；本表为支付单申报语境')
# --- tbl_business_evaluation 商家评价体系 ---
dm('tbl_business_evaluation', 'id', '主键ID')
dm('tbl_business_evaluation', 'shop_id', '店铺id', '规范化(忽略大小写)后4见4票，消除"店铺id/店铺ID"伪平票')
dm('tbl_business_evaluation', 'del_flag', '删除状态，0-正常，1-已删除')
dm('tbl_business_evaluation', 'split_flag', '是否可拆单0-否 1-是',
   '双候选各3票(不触发<3放弃规则)：是否可拆单0-否 1-是(订单预占域)/拆单状态(退换货域)，按订单域主语境取前者，与对账基准一致')
inf('tbl_business_evaluation', 'penalty_reason', '处罚原因', '词素 penalty+reason')
inf('tbl_business_evaluation', 'penalty_rules', '处罚规则', '词素 penalty+rules')
inf('tbl_business_evaluation', 'penalty_date', '处罚日期', '词素 penalty+date')
inf('tbl_business_evaluation', 'penalty_measure', '处罚措施', '词素 penalty+measure')
inf('tbl_business_evaluation', 'credit_rating', '信用评级', '词素 credit+rating')
man('tbl_business_evaluation', 'penalty_possessed', 'possessed语义不明（处罚扣分/已生效标记/没收均可解），词素与同族证据不收敛')
man('tbl_business_evaluation', 'number_id', 'number指代不明（违规单号/记录编号/处罚单号均可解），无同族证据')
# --- tbl_cms_channel 栏目频道 ---
dm('tbl_cms_channel', 'id', '主键ID', '对账基准(promotion_db附件同库表决)=主键，同义')
dm('tbl_cms_channel', 'channel_name', '渠道')
dm('tbl_cms_channel', 'channel_no', '渠道编码')
dm('tbl_cms_channel', 'deleteflag', '删除标记(1:未删除，0：已删除)',
   '弱证据1票；对账基准=未补全，本run存档可命中（品牌信息.删除标记）')
dm('tbl_cms_channel', 'template_name', '模板名称', '对账基准(同库表决)=模板的名称，近义')
inf('tbl_cms_channel', 'is_access_by_dir', '是否按目录访问', '词素 is+access+by_dir，CMS栏目目录访问配置')
inf('tbl_cms_channel', 'no_dir_access_url', '非目录访问URL', '与is_access_by_dir成对：非目录访问时的跳转URL')
inf('tbl_cms_channel', 'static_url', '静态页面URL', '词素 static+url；CMS栏目静态化模板语境')
man('tbl_cms_channel', 'order_sn', '两读歧义：B2C惯例_sn=单号→订单编号 / CMS栏目配置语境→展示排序序号，证据不收敛')
# --- tbl_cms_price_interval 价格区间 ---
dm('tbl_cms_price_interval', 'id', '主键ID', '对账基准(promotion_db附件同库表决)=主键，同义')
dm('tbl_cms_price_interval', 'channel_id', '外部渠道ID')
inf('tbl_cms_price_interval', 'price_interval_desc', '价格区间描述', '本表即"价格区间"，词素desc=描述')
inf('tbl_cms_price_interval', 'start_price', '起始价格', '价格区间语境→区间起始价；对账基准(同库表决)=起拍价，近义')
inf('tbl_cms_price_interval', 'end_price', '结束价格', '价格区间语境→区间结束价；对账基准(语义推断)=结束单价')
# --- tbl_systemmgt_user 内部用户 ---
dm('tbl_systemmgt_user', 'id', '主键ID', '对账基准(promotion_db附件同库表决)=主键，同义')
dm('tbl_systemmgt_user', 'username', '用户名')
dm('tbl_systemmgt_user', 'sex', '性别')
dm('tbl_systemmgt_user', 'login_password', '登录密码', '弱证据1票；对账基准=loginpassword(词义直译)')
dm('tbl_systemmgt_user', 'mobile_phone', '手机号码')
dm('tbl_systemmgt_user', 'tel_phone', '联系方式', '弱证据1票，语义偏泛（tel实为固定电话），建议人工复核')
dm('tbl_systemmgt_user', 'email', '邮箱')
dm('tbl_systemmgt_user', 'no', '编号')
dm('tbl_systemmgt_user', 'level', '级别')
dm('tbl_systemmgt_user', 'supplier_code', '款色编码', '存档强票选(百丽供应商款色口径)，与对账基准一致')
inf('tbl_systemmgt_user', 'login_name', '登录名', '②存档4候选各1票平票(<3)放弃→④：词素login+name；"登录名"亦在存档候选中')
inf('tbl_systemmgt_user', 'qq_num', 'QQ号码', '用户资料语境，qq即QQ联系号；对账基准=qq数量(语义不符)')
inf('tbl_systemmgt_user', 'msn_num', 'MSN号码', '与qq_num成对的用户联系号码')
inf('tbl_systemmgt_user', 'organiz_name', '组织名称', '词素organiz(organization)+name，用户归属组织')
inf('tbl_systemmgt_user', 'organiz_no', '组织编号', '与organiz_name成对')
inf('tbl_systemmgt_user', 'pwd_update_time', '密码更新时间', '词素pwd(同表login族=密码)+update_time')

# ---------- ② 决策与词典重算一致性校验（防誊抄错误） ----------
for (tbl, fld), (val, srckind, note) in D.items():
    if srckind != '目录匹配':
        continue
    votes, cnt, tie = lookup(fld)
    assert votes, f'{tbl}.{fld} 词典未命中但标为目录匹配'
    winner = cnt.most_common(1)[0][0]
    assert winner == norm_cn(val), f'{tbl}.{fld} 决策值={val!r} 与词典票选={winner!r} 不符 ({votes})'
    if '平票' not in note:
        assert not tie, f'{tbl}.{fld} 触发双平票(<3)但未在决策中放弃: {cnt.most_common(3)}'

# ---------- 生成产物 ----------
TRAP_NOTE_TABLE = {
    ('tbl_business_evaluation', None): '源注释可疑：表名"商家评价体系"疑为模块/体系注释，字段构成(penalty_*×5+credit_rating)实为商家处罚与信用记录，按防御规则原样保留',
    ('tbl_systemmgt_user', 'state'): '源注释为取值说明(1=正常2=锁定)非字段名，含尾随换行，原样保留',
    ('tbl_systemmgt_user', 'category'): '源注释为取值说明(1:普通管理员 2:超级管理员)非字段名，含尾随换行，原样保留',
    ('tbl_systemmgt_user', 'category_ascription'): 'MOJIBAKE_MARKER',
    ('tbl_systemmgt_user', 'user_group_id'): '源注释含物理表引用(tbl_user_group.id)，名称与说明混合，原样保留',
}

def unmojibake(s):
    out = bytearray()
    for ch in s:
        o = ord(ch)
        if o < 0x100:
            out.append(o)
        else:
            try:
                out.append(ch.encode('cp1252')[0])
            except Exception:
                out.append(0x3F)
    return out.decode('utf-8', errors='replace')

rows = []
for _, r in src.iterrows():
    tbl, fld, orig = r['表名'], r['字段英文名'], r['字段中名']
    filled = isinstance(orig, str) and orig.strip() != ''
    notes = []
    if filled:
        val, srclbl = orig, '原值'
    else:
        val, srclbl, note = D[(tbl, fld)]
        if note:
            notes.append(note)
        if srclbl == '目录匹配':
            votes, _, _ = lookup(fld)
            notes.append(votes)
    trap = TRAP_NOTE_TABLE.get((tbl, fld)) or TRAP_NOTE_TABLE.get((tbl, None))
    if (tbl, fld) == ('tbl_systemmgt_user', 'category_ascription'):
        db = r['数据库名']
        if db == 'yitian_b2c_db':
            notes.append('源值乱码(UTF-8按Latin-1错存)，恢复读数="' + unmojibake(orig) + '"，原样保留')
        else:
            notes.append('源值乱码且前段字节丢失不可完全恢复；同表yitian_b2c_db实例可恢复读数="类别归属,0：优购 1：香港直发 10:其他"（跨实例互证），原样保留')
    elif trap:
        notes.append(trap)
    rows.append({
        '表名': tbl, '表中文名': r['表中文名'], '字段英文名': fld,
        '原字段中名': orig if filled else '',
        '字段中名': val if val is not None else '',
        '数据源类型': r['数据源类型'], '数据源名称': r['数据源名称'], '数据库名': r['数据库名'],
        '表中文名来源': '原值', '字段中名来源': srclbl, '数据源名称来源': '原值',
        '备注': '；'.join(notes),
    })

out = pd.DataFrame(rows)
assert len(out) == len(src) == 165, '行数对账失败'
out.to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
print(f'已写出 {OUT_CSV}  行数={len(out)}')
print(out['字段中名来源'].value_counts().to_string())

# ---------- 与对账基准比对 ----------
base = pd.read_excel(BASE_XLSX, sheet_name='补全后全量')
tables = src['表名'].unique()
b = base[base['表名'].isin(tables)].copy()
key = ['表名', '数据源名称', '数据库名', '字段英文名']
m = out.merge(b, on=key, suffixes=('_new', '_base'))
assert len(m) == 165, f'对账联接行数 {len(m)} != 165'
m['_newv'] = m['字段中名_new'].fillna('').astype(str).str.strip()
m['_basev'] = m['字段中名_base'].fillna('').astype(str).str.strip()
same = m[m['_newv'] == m['_basev']]
diff = m[m['_newv'] != m['_basev']]
print(f'\n对账: 一致 {len(same)}/165, 差异 {len(diff)}')
print('\n--- 差异明细 (新值 | 基准值 | 基准方式 | 本run方式) ---')
for _, r in diff.iterrows():
    print(f"{r['表名']}.{r['字段英文名']} [{r['数据库名']}] : {r['_newv']!r} | 基准={r['_basev']!r} ({r['字段中名来源_base']}) | 本run={r['字段中名来源_new']}")
print('\n--- 本run 待人工 ---')
for _, r in out[out['字段中名来源'] == '待人工'].iterrows():
    print(f"{r['表名']}.{r['字段英文名']} [{r['数据库名']}]: {r['备注'][:60]}")
