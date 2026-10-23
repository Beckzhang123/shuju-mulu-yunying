# -*- coding: utf-8 -*-
"""
enhanced_A 构建脚本（编目增强 agent A，域 1/2/3/5/7 共 77 锚）
输入: anchors_291_struct.json + platform_map.json
逻辑: facts_raw 拆分 → 逻辑名 → 词典匹配（本域+共享源优先，跨域语义近似）→ enhanced facts
输出: enhanced_A.json
"""
import json, re
from collections import Counter

BASE = '/workspace/research/catalog_build'

with open(f'{BASE}/anchors_291_struct.json') as f:
    anchors = json.load(f)
with open(f'{BASE}/platform_map.json') as f:
    pm = json.load(f)

# ---------- 词典索引：逻辑名 → 条目（共享源优先 → 本域 → 其他域） ----------
def add_entries(index, scope_pri, entries, sec):
    for e in entries:
        if not e.get('逻辑名'):
            continue
        key = e['逻辑名']
        pri = scope_pri
        # 同名条目：共享源(0) > 本域(1) > 跨域(2)；同级后写覆盖前写无碍（路径一致）
        if key not in index or index[key][0] > pri:
            index[key] = (pri, e, sec)

INDEX = {}  # 逻辑名 -> (优先级, 条目, 节名)
add_entries(INDEX, 0, pm['共享源']['业务实体'], '业务实体')
add_entries(INDEX, 0, pm['共享源']['指标'], '指标')
add_entries(INDEX, 0, pm['共享源']['维度'], '维度')
add_entries(INDEX, 0, pm['共享源']['标签'], '标签')
for d in pm['域']:
    for sec in ['业务实体', '指标', '维度', '标签']:
        add_entries(INDEX, 2, d.get(sec, []), sec)

SEC_TYPE = {'业务实体': '结构化-表', '指标': '结构化-指标', '维度': '结构化-维度', '标签': '结构化-标签'}
PENDING = '待补（平台缺失）'
KB = '知识目录待建'

def platform_name_of(entry, sec):
    if sec == '业务实体':
        return entry.get('平台实体名', '')
    if sec == '指标':
        return entry.get('平台名称', '')
    if sec == '维度':
        return entry.get('平台维度模型', '').split('/')[-1]
    if sec == '标签':
        return entry.get('平台名称', '')
    return ''

def entry_fact(entry, sec, match, type_override=None, name_override=None):
    return {
        'logic': None,  # 由调用方填
        'platform_path': entry.get('平台路径', ''),
        'platform_name': name_override if name_override is not None else platform_name_of(entry, sec),
        'type': type_override or SEC_TYPE[sec],
        'match': match,
    }

# ---------- 手工映射表：逻辑名 → (词典条目名|None, match, type覆盖, 名称覆盖, 路径覆盖) ----------
M = {
    # ===== 域1 预算与OTB =====
    '门店主数据':            ('门店主数据', '精确', None, None, None),
    'POS交易':               ('POS交易/POS销售明细', '精确', None, None, None),
    '租金费用表':            ('租金费用/物业条件', '近似', None, None, None),
    '商圈客流':              ('商圈客流/商圈POI', '未匹配', None, None, PENDING),
    '商圈POI客流':           ('商圈客流/商圈POI', '未匹配', None, None, PENDING),
    '竞品分布':              ('竞品分布', '未匹配', None, None, PENDING),
    '类比店POS':             ('POS交易明细(行级)', '近似', None, None, None),
    '商品主数据':            ('商品主数据', '精确', None, None, None),
    '预算实际对比表':        ('目标达成对比', '近似', None, None, None),
    '库存表':                ('商品库存快照表', '近似', None, None, None),
    'OTB执行对比':           ('OTB商品预算测算', '近似', None, None, None),
    '费用明细账':            ('费用预算', '近似', None, None, None),
    '费用预算实际对比表':    ('目标达成对比', '近似', None, None, None),
    '目标达成对比':          ('目标达成对比', '精确', None, None, None),
    '库存售罄率表':          ('售罄率', '近似', None, None, None),
    # ===== 域2 商品企划 =====
    'RAG情报库':             ('RAG趋势库/情报库/竞品库', '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG趋势库':             ('RAG趋势库/情报库/竞品库', '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG竞品库':             ('RAG趋势库/情报库/竞品库', '未匹配', '非结构化-RAG知识库', '', KB),
    'POS销售验证':           ('POS销售验证(共享)', '精确', None, None, None),
    '社媒舆情':              ('社媒舆情/电商评论', '未匹配', '非结构化-文本', '', PENDING),
    '会员标签':              (None, '未匹配', '结构化-标签', '', PENDING),
    '历史结构达成表':        ('历史结构达成表/企划方案vs达成对比', '未匹配', None, '', PENDING),
    'POS波段售罄曲线':       ('售罄率', '近似', None, None, None),
    '上市日历表':            ('上市日历/企划时序(近似)', '近似', None, None, None),
    '供应链排产约束':        ('生产计划/排产', '近似', None, None, None),
    '企划方案vs达成对比表':  ('历史结构达成表/企划方案vs达成对比', '未匹配', None, '', PENDING),
    # ===== 域3 研发设计 =====
    'RAG设计趋势图库':       ('RAG设计趋势图库/设计要素库/评审标准库', '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG设计要素库':         ('RAG设计趋势图库/设计要素库/评审标准库', '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG评审标准库':         ('RAG设计趋势图库/设计要素库/评审标准库', '未匹配', '非结构化-RAG知识库', '', KB),
    '3.1-A01趋势库Chunk':    (None, '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG消费3.1-A01/A02产出': (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '设计语言库':            ('设计语言库(近似)', '近似', None, None, None),
    'RAG趋势报告':           (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '品牌基因库':            (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '历史主题企划':          ('设计企划案', '近似', None, None, None),
    'POS系列售罄':           ('售罄率', '近似', None, None, None),
    '2.3-A01结构表':         ('数字企划案(品类结构规划)', '近似', None, None, None),
    '品牌规范':              ('品牌规范/违禁词库(近似)', '近似', None, None, None),
    '趋势库':                (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '材料物性检测表':        ('材料物性检测表(近似)', '近似', None, None, None),
    '成本报价':              ('成本报价表', '精确', None, None, None),
    'RAG法规库':             (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '工艺路线表':            ('工艺路线表(近似)', '近似', None, None, None),
    'BOM工时表':             ('BOM工时表(近似)', '近似', None, None, None),
    '良率成本实际数据':      (None, '未匹配', '结构化-表', '', PENDING),
    '楦型库':                ('楦型库', '精确', None, None, None),
    '版型库':                ('版型库', '未匹配', None, '', PENDING),
    '样品图像':              (None, '未匹配', '非结构化-图像', '', PENDING),
    '实物检测数据':          ('材料物性检测表(近似)', '近似', None, None, None),
    'BOM成本':               ('BOM工时表(近似)', '近似', None, None, None),
    'RAG知识产权库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '设计稿图库':            (None, '未匹配', '非结构化-图像', '', KB),
    'RAG全渠道商品图像':     (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '自有IP库':              ('商标专利台账', '未匹配', '结构化-表', '', PENDING),
    # ===== 域5 市场营销 =====
    'RAG品牌资产库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '社媒声量指标':          ('社媒互动', '近似', None, None, None),
    '电商评论':              ('电商评论/社媒舆情/社媒声量', '未匹配', '非结构化-文本', '', PENDING),
    '消费者调研文本':        (None, '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG品牌VI规范库':       (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '门店物料/巡店图像库':   (None, '未匹配', '非结构化-图像', '', PENDING),
    'RAG品牌内容库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '社媒舆情流':            ('电商评论/社媒舆情/社媒声量', '未匹配', '非结构化-文本', '', PENDING),
    '客服投诉文本':          ('NPS调研数据/客服投诉文本/客服工单文本', '未匹配', '非结构化-文本', '', PENDING),
    'RAG竞品营销动态库':     (None, '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG行业报告库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '零售行业数据':          (None, '未匹配', '结构化-表', '', PENDING),
    '会员主数据':            ('会员主数据', '未匹配', '结构化-表', '', PENDING),
    '交易行为表':            ('会员主数据与交易表', '未匹配', '结构化-表', '', PENDING),
    '标签表':                (None, '未匹配', '结构化-标签', '', PENDING),
    '标签':                  (None, '未匹配', '结构化-标签', '', PENDING),
    '社媒/评论RAG':          (None, '未匹配', '非结构化-RAG知识库', '', KB),
    'NPS调研数据':           ('NPS调研数据/客服投诉文本/客服工单文本', '未匹配', '非结构化-文本', '', PENDING),
    '客服工单文本':          ('NPS调研数据/客服投诉文本/客服工单文本', '未匹配', '非结构化-文本', '', PENDING),
    '营销投放历史表':        ('营销投放项目(近似)', '近似', None, None, None),
    '销售目标':              ('零售收入预算', '近似', None, None, None),
    'RAG往年规划':           (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '历史活动投放表':        ('营销投放项目(近似)', '近似', None, None, None),
    '平台大促日历':          ('大促与营销日历表', '未匹配', '结构化-表', '', PENDING),
    '销售季节曲线':          ('销售额(日)', '近似', None, None, None),
    '营销投放表':            ('营销投放项目(近似)', '近似', None, None, None),
    'POS活动期对照':         ('POS交易明细(行级)', '近似', None, None, None),
    'POS活动前后对照':       ('POS交易明细(行级)', '近似', None, None, None),
    '渠道成本表':            (None, '未匹配', '结构化-表', '', PENDING),
    'RAG案例库':             (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '产品素材库':            ('营销文案/素材', '近似', '非结构化-多模态', None, None),
    '品牌素材':              ('营销文案/素材', '近似', '非结构化-多模态', None, None),
    '素材资产库':            ('营销文案/素材', '近似', '非结构化-多模态', None, None),
    '项目进度/费用台账':     ('营销投放项目(近似)', '近似', None, None, None),
    '营销日历表':            ('大促与营销日历表', '未匹配', '结构化-表', '', PENDING),
    '渠道资源排期表':        (None, '未匹配', '结构化-表', '', PENDING),
    '门店档期':              ('活动档期', '精确', None, None, None),
    'GMV指标':               ('销售额(日)', '近似', None, None, None),
    'RAG品牌素材库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    'RAG达人库':             (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '品牌人群包':            (None, '未匹配', '结构化-表', '', PENDING),
    '达人投放消耗/互动/转化数据': (None, '未匹配', '结构化-表', '', PENDING),
    '社媒互动流':            ('社媒互动', '近似', None, None, None),
    '分渠道投放消耗':        (None, '未匹配', '结构化-表', '', PENDING),
    'POS销售':               ('POS交易/POS销售明细', '精确', None, None, None),
    '宏观变量':              (None, '未匹配', '结构化-表', '', PENDING),
    '投放平台人群数据':      (None, '未匹配', '结构化-表', '', PENDING),
    'RAG高转化创意素材库':   (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '产品FAB':               (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '素材特征':              (None, '未匹配', '结构化-表', '', PENDING),
    '投放CTR/CVR回流数据':   (None, '未匹配', '结构化-表', '', PENDING),
    '投放竞价/消耗/效果实时流水': (None, '未匹配', '结构化-表', '', PENDING),
    '策略包络配置表':        (None, '未匹配', '结构化-表', '', PENDING),
    '投放流水明细':          (None, '未匹配', '结构化-表', '', PENDING),
    '点击/转化日志':         (None, '未匹配', '结构化-表', '', PENDING),
    '企微/小程序行为事件表': ('会员行为事件表(浏览/收藏/加购)', '未匹配', '结构化-表', '', PENDING),
    '旅程配置':              (None, '未匹配', '结构化-表', '', PENDING),
    'RAG社群FAQ库':          (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '积分/消费表':           (None, '未匹配', '结构化-表', '', PENDING),
    '权益成本表':            (None, '未匹配', '结构化-表', '', PENDING),
    '会员活跃/复购周期行为表': ('会员行为事件表(浏览/收藏/加购)', '未匹配', '结构化-表', '', PENDING),
    '交易表':                ('POS交易/POS销售明细', '近似', None, None, None),
    '召回响应历史':          (None, '未匹配', '结构化-表', '', PENDING),
    '使用效果回流':          (None, '未匹配', '结构化-表', '', PENDING),
    '营销域指标':            ('社媒互动', '近似', None, '社媒互动（品牌创意与营销指标库代表项）', None),
    '投放数据':              (None, '未匹配', '结构化-表', '', PENDING),
    '营销数据资产元数据':    (None, '近似', '结构化-元数据', '营销域数据资产清单（目录侧元数据）',
                               '/业务数据目录/品牌创意与营销/营销创作（+指标/维度/标签数据目录域切片）'),
    '投放明细':              (None, '未匹配', '结构化-表', '', PENDING),
    '电商订单触点链路':      (None, '未匹配', '结构化-表', '', PENDING),
    '会员ID映射':            (None, '未匹配', '结构化-表', '', PENDING),
    '渠道销售/费用表':       (None, '未匹配', '结构化-表', '', PENDING),
    '代理商业绩数据':        (None, '未匹配', '结构化-表', '', PENDING),
    # ===== 域7 零售运营 =====
    '竞品密度':              ('门店竞品/商场排名', '近似', None, None, None),
    '门店P&L表':             ('门店P&L表(跨域)', '精确', None, None, None),
    '门店P&L':               ('门店P&L表(跨域)', '精确', None, None, None),
    'POS衰退曲线':           ('POS交易明细(行级)', '近似', None, None, None),
    '租约':                  ('租约/门店合同', '精确', None, None, None),
    '人员成本表':            (None, '未匹配', '结构化-表', '', PENDING),
    '调改投入表':            ('开改关店可行性', '近似', None, None, None),
    '同类店调改前后对比':    (None, '未匹配', '结构化-表', '', PENDING),
    'RAG合同范本库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '历史合同台账':          ('租约/门店合同', '近似', None, None, None),
    '装修报价清单':          (None, '未匹配', '结构化-表', '', PENDING),
    'POS交易明细':           ('POS交易明细(行级)', '精确', None, None, None),
    '节假日天气':            ('节假日天气', '未匹配', '结构化-表', '', PENDING),
    '消费7.2-A01预测':       (None, '未匹配', 'AI产出-模型输出', '', KB),
    'POS实际':               ('POS交易/POS销售明细', '近似', None, None, None),
    '门店指标':              ('坪效', '近似', None, '坪效（零售/门店运营指标库代表项）', None),
    '门店库存表':            ('商品库存快照表', '近似', None, None, None),
    '商品库存':              ('商品库存快照表', '近似', None, None, None),
    'POS尺码销动':           ('POS交易明细(行级)', '近似', None, None, None),
    '排班考勤表':            ('排班考勤表(跨域)', '精确', None, None, None),
    '客流预测':              ('商圈客流/客流预测', '未匹配', '结构化-表', '', PENDING),
    '员工技能工时数据':      (None, '未匹配', '结构化-表', '', PENDING),
    '门店空间/货架数据':     ('货架陈列(陈列SOP)', '近似', None, None, None),
    '陈列图像库':            (None, '未匹配', '非结构化-图像', '', KB),
    '销售':                  ('POS交易/POS销售明细', '近似', None, None, None),
    '巡店图像流':            (None, '未匹配', '非结构化-图像', '', PENDING),
    '陈列标准RAG库':         (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '电商商品数据':          (None, '未匹配', '结构化-表', '', PENDING),
    '搜索关键词排名':        (None, '未匹配', '结构化-表', '', PENDING),
    '品类销售':              (None, '未匹配', '结构化-表', '', PENDING),
    '平台流量看板':          ('浏览量', '近似', None, None, None),
    '电商订单表':            (None, '未匹配', '结构化-表', '', PENDING),
    '平台活动数据':          (None, '未匹配', '结构化-表', '', PENDING),
    '历史大促效果':          (None, '未匹配', '结构化-表', '', PENDING),
    '客服会话记录RAG':       (None, '未匹配', '非结构化-RAG知识库', '', KB),
    '工单表':                (None, '未匹配', '结构化-表', '', PENDING),
    '订单物流数据':          (None, '未匹配', '结构化-表', '', PENDING),
    '售后政策库':            (None, '未匹配', '非结构化-文本', '', KB),
    '分销/批发订单与库存表': (None, '未匹配', '结构化-表', '', PENDING),
    '终端扫码/物流轨迹':     (None, '未匹配', '结构化-表', '', PENDING),
}

# 复合逻辑名拆分（语义上为两个独立事实源）
MANUAL_SPLIT = {
    '门店/商品主数据': ['门店主数据', '商品主数据'],
    '商圈客流/竞品密度': ['商圈客流', '竞品密度'],
    '楦型/版型库': ['楦型库', '版型库'],
    '租约与人员成本表': ['租约', '人员成本表'],
    '样品图像与实物检测数据': ['样品图像', '实物检测数据'],
}

# 锚级覆盖（同名逻辑源在不同锚语境下特殊处理）
OVERRIDES = {
    ('5.2-A06', '电商评论'): (None, '未匹配', '非结构化-RAG知识库', '', KB),  # 括注 RAG
    ('2.2-A03', '社媒舆情'): ('社媒舆情/电商评论', '未匹配', '非结构化-文本', '', PENDING),
}

# 括注中显式出现的独立逻辑源（追加为事实条目）
EXTRA = {
    '1.1-A02': [
        {'logic': 'GraphRAG商圈图谱', 'platform_path': KB, 'platform_name': '',
         'type': '关系-GraphRAG', 'match': '未匹配'},
    ],
}

# ---------- facts_raw 解析 ----------
def split_top(s):
    parts, buf, depth = [], '', 0
    for ch in s:
        if ch in '（[': depth += 1
        elif ch in '）]': depth = max(0, depth - 1)
        if ch in '+、' and depth == 0:
            if buf.strip(): parts.append(buf.strip())
            buf = ''
        else:
            buf += ch
    if buf.strip(): parts.append(buf.strip())
    return parts

def strip_parens(seg):
    quals = re.findall(r'[（(][^）()]*[）)]|\[[^\]]*\]', seg)
    core = re.sub(r'[（(][^）()]*[）)]|\[[^\]]*\]', '', seg).strip(' +、/').strip()
    q = '；'.join(q.strip('（）[]()') for q in quals if q.strip('（）[]()'))
    return core, q

def make_fact(anchor_id, core):
    if (anchor_id, core) in OVERRIDES:
        dname, match, typ, name, path = OVERRIDES[(anchor_id, core)]
    else:
        dname, match, typ, name, path = M[core]
    fact = {'logic': core}
    if dname is not None:
        pri, entry, sec = INDEX[dname]
        fact['platform_path'] = path if path is not None else entry.get('平台路径', '')
        fact['platform_name'] = name if name is not None else platform_name_of(entry, sec)
        fact['type'] = typ or SEC_TYPE[sec]
    else:
        fact['platform_path'] = path
        fact['platform_name'] = name or ''
        fact['type'] = typ
    fact['match'] = match
    return fact

# ---------- 主流程 ----------
sel = [a for a in anchors if a['l1'][:2] in ('1 ', '2 ', '3 ', '5 ', '7 ')]
assert len(sel) == 77, f'锚数异常: {len(sel)}'

out, stat = [], Counter()
for a in sel:
    quals_all = []
    facts = []
    for seg in split_top(a['facts_raw']):
        core, q = strip_parens(seg)
        if q: quals_all.append(q)
        subs = MANUAL_SPLIT.get(core, [core])
        for s in subs:
            if s not in M and (a['id'], s) not in OVERRIDES:
                raise KeyError(f"未映射逻辑源: {a['id']} '{s}' (raw: {a['facts_raw']})")
            facts.append(make_fact(a['id'], s))
    facts.extend(dict(e) for e in EXTRA.get(a['id'], []))
    c = Counter(f['match'] for f in facts)
    stat.update(c)
    # facts_note：一句话匹配率 + 缺口要点
    note = f"{len(facts)}项事实源：精确{c['精确']}、近似{c['近似']}、未匹配{c['未匹配']}"
    kb = sum(1 for f in facts if f['platform_path'] == KB)
    pend = sum(1 for f in facts if f['platform_path'] == PENDING)
    tails = []
    if kb: tails.append(f"{kb}项RAG/图谱/AI产出类知识目录待建")
    if pend: tails.append(f"{pend}项平台缺失待补")
    if any(('消费' in q or q.startswith('引') or '主锚' in q) for q in quals_all):
        tails.append("含跨锚产出消费")
    if tails: note += "（" + "，".join(tails) + "）"
    out.append({
        'id': a['id'], 'name': a['name'], 'l1': a['l1'], 'l2': a['l2'],
        'facts': facts,
        'knowledge_raw': a['knowledge_raw'], 'training_raw': a['training_raw'],
        'reasoning_raw': a['reasoning_raw'], 'form': a['form'], 'red': a['red'],
        'l5_raw': a['l5_raw'], 'facts_note': note,
    })

with open(f'{BASE}/enhanced_A.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

total = sum(stat.values())
print(f'锚: {len(out)}  事实条目: {total}')
print(f"精确: {stat['精确']}  近似: {stat['近似']}  未匹配: {stat['未匹配']}")
kb = sum(1 for o in out for f_ in o['facts'] if f_['platform_path'] == KB)
pend = sum(1 for o in out for f_ in o['facts'] if f_['platform_path'] == PENDING)
print(f'未匹配细分: 知识目录待建 {kb} / 平台缺失待补 {pend}')
tc = Counter(f_['type'] for o in out for f_ in o['facts'])
print('类型分布:', dict(tc))
