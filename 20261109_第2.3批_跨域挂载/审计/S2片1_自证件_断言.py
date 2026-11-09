#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片1 自证件断言（快速版）。元断言按 R-U4 内建注入反例：ok = 真表ok and (not 注入ok)。
注入反例刻意构造为「应被该断言拦下」的坏样本；注入不返红则该断言自身判 FAIL。
"""
import csv, json, re, hashlib, os
from collections import Counter, defaultdict

BASE = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载'
OUT = f'{BASE}/产物/S2_表画像_片1.csv'
COLS10 = ['表英文名称','表中文名称','所属系统','所属系统的功能模块','所属BI业务项','表的作用','一句话业务场景','是否非业务表','数据库名','数据源名称']
SUBJ = ['系统管理员','系统开发人员','系统自动','智能体agent']
POSTS = ['商品管理员','补货专员','电商运营专员','营销运营专员','仓管员','调货专员','联盟运营专员','报关专员','商品企划专员','内容运营专员','核价专员','品牌管理员','商品数据管理员','库存管理员','库管员','财务专员','售后客服','物流专员','会员运营专员','商家运营专员','数据分析专员','品类运营专员','质检专员','采购专员','库存分析专员','结算专员','订单管理员','店铺店长','销售分析专员','培训管理员','商品主管']
VAGUE = ['用户','人员','工作人员']

def load(p=OUT):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def md5(p):
    h = hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

def a_subject(row):
    """主语合规：句首主语 ∈ 五类；岗位在白名单；无模糊主语（整词判，禁子串——
       「系统开发人员」含「人员」不得误杀，R-U4 通用词误杀教训）"""
    s = row['一句话业务场景']
    head = s.split('在')[0] if '在' in s else s
    if head in VAGUE: return False
    if head in SUBJ: return True
    if head in POSTS: return True
    return False

def a_sentence_shape(row):
    return bool(re.match(r'^.+在.+下.+，用于.+。$', row['一句话业务场景']))

def a_excl_bi(row):
    return (row['是否非业务表']=='是') == (row['所属BI业务项']=='无（技术实现表）')

def a_excl_reason(row):
    if row['处置类(R-A21)']=='EXCLUDE': return bool(row['排除理由'].strip())
    return True

def run_assertions(rows, tag=''):
    R = []
    def add(aid, name, ok, detail):
        R.append({'断言':aid, '名称':name, '结果':'PASS' if ok else 'FAIL', '实测':detail})
        return ok
    # A1 行数 139
    add('A1','产出行数==139', len(rows)==139, f'实测 {len(rows)} 行')
    # A2 十列列头齐全（逐字）
    hdr = list(rows[0].keys()) if rows else []
    missing = [c for c in COLS10 if c not in hdr]
    add('A2','十列列头齐全（逐字）', not missing, f'缺列={missing}' if missing else '十列全部命中')
    # A3 场景句模板零命中
    tpl = sum(1 for r in rows if r['一句话业务场景'].startswith('业务人员在系统功能中查看并维护'))
    add('A3','场景句非模板（模板首串命中==0）', tpl==0, f'命中 {tpl} 行')
    # A4 所属系统非空率 ≥99%
    nn = sum(1 for r in rows if r['所属系统'].strip())
    rate = nn/len(rows) if rows else 0
    add('A4','所属系统非空率≥99%', rate>=0.99, f'{nn}/{len(rows)}={rate:.2%}')
    # A5 EXCLUDE 排除理由非空率==100%
    ex = [r for r in rows if r['处置类(R-A21)']=='EXCLUDE']
    exr = sum(1 for r in ex if r['排除理由'].strip())
    add('A5','EXCLUDE 排除理由非空率==100%', exr==len(ex), f'{exr}/{len(ex)}')
    # A6 处置类合计
    c = Counter(r['处置类(R-A21)'] for r in rows)
    tot = sum(c.values())
    legal = set(c) <= {'NORMAL','T1','T2','EXCLUDE'} and c.get('NORMAL',0)+c.get('T1',0)+c.get('T2',0)+c.get('EXCLUDE',0)==139 and tot==139
    add('A6','处置类合计 NORMAL+T1+T2+EXCLUDE==139 且类别合法', legal, f'{dict(c)} 合计 {tot}')
    # A7 互斥：非业务表=是 ⇔ BI=无（技术实现表）
    bad = [r['表英文名称'] for r in rows if not a_excl_bi(r)]
    add('A7','非业务表⇔BI=无 互斥（双向）', not bad, f'违例 {len(bad)} 行' + (f'：{bad[:5]}' if bad else ''))
    # A8 主语合规
    bads = [r['表英文名称'] for r in rows if not a_subject(r)]
    add('A8','主语合规（五类/31岗位白名单/无模糊主语）', not bads, f'违例 {len(bads)} 行' + (f'：{bads[:5]}' if bads else ''))
    # A9 句式
    badsh = [r['表英文名称'] for r in rows if not a_sentence_shape(r)]
    add('A9','场景句式 [主语]在[场景]下[做什么]，用于[价值]', not badsh, f'违例 {len(badsh)} 行' + (f'：{badsh[:5]}' if badsh else ''))
    # A10 十列零空值
    empt = [(r['表英文名称'],c) for r in rows for c in COLS10 if not str(r[c]).strip()]
    add('A10','十列零空值', not empt, f'空值 {len(empt)} 处' + (f'：{empt[:5]}' if empt else ''))
    # A11 表集合对账（与输入 xlsx 的 7 库 139 表精确一致）
    tabs = json.load(open(f'{BASE}/审计/S2片1_备料.json', encoding='utf-8'))
    want = {(t['db'], t['table']) for t in tabs}
    got = {(r['数据库名'], r['表英文名称']) for r in rows}
    add('A11','表集合与源对账（(库,表) 精确一致·零缺零多）', want==got,
        f'源 {len(want)} 产出 {len(got)} 缺 {len(want-got)} 多 {len(got-want)}')
    # A12 表中文名保持源值
    src = {(t['db'], t['table']): t['cn'] for t in tabs}
    diff = [(r['数据库名'],r['表英文名称']) for r in rows if src.get((r['数据库名'],r['表英文名称']))!=r['表中文名称']]
    add('A12','表中文名保持源值（零改写）', not diff, f'改写 {len(diff)} 行' + (f'：{diff[:5]}' if diff else ''))
    # A13 数据源名称保持源值
    sds = {(t['db'], t['table']): t['ds'] for t in tabs}
    dds = [(r['数据库名'],r['表英文名称']) for r in rows if sds.get((r['数据库名'],r['表英文名称']))!=r['数据源名称']]
    add('A13','数据源名称保持源值（零改写）', not dds, f'改写 {len(dds)} 行')
    # A14 同库同源系统唯一（V17）
    g = defaultdict(set)
    for r in rows: g[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k:v for k,v in g.items() if len(v)>1}
    add('A14','同库同源「所属系统」单值（V17）', not multi, f'多值组 {len(multi)}' + (f'：{multi}' if multi else ''))
    return R

if __name__ == '__main__':
    rows = load()
    R = run_assertions(rows)
    # ── 注入反例自证（R-U4）：每条元断言必须能被注入拦下 ──
    def mutate(rows, fn):
        import copy
        m = copy.deepcopy(rows); fn(m); return m
    injections = [
      ('A1', lambda m: m.pop()),
      ('A2', lambda m: m[0].pop('数据库名')),
      ('A3', lambda m: m[0].__setitem__('一句话业务场景','业务人员在系统功能中查看并维护「X」相关数据，用于业务处理与记录')),
      ('A4', lambda m: m[0].__setitem__('所属系统','') or m[1].__setitem__('所属系统','')),
      ('A5', lambda m: [r.__setitem__('排除理由','') for r in m if r['处置类(R-A21)']=='EXCLUDE']),
      ('A6', lambda m: m[0].__setitem__('处置类(R-A21)','OTHER')),
      ('A7', lambda m: m[0].__setitem__('所属BI业务项','无（技术实现表）')),
      ('A8', lambda m: m[0].__setitem__('一句话业务场景','用户在X下做Y，用于Z。')),
      ('A9', lambda m: m[0].__setitem__('一句话业务场景','随便写一句没有句式的话')),
      ('A10', lambda m: m[0].__setitem__('表的作用','')),
      ('A11', lambda m: m[0].__setitem__('表英文名称','__not_in_source__')),
      ('A12', lambda m: m[0].__setitem__('表中文名称','篡改中文名')),
      ('A13', lambda m: m[0].__setitem__('数据源名称','篡改数据源')),
      ('A14', lambda m: m[0].__setitem__('所属系统','另一个系统')),
    ]
    inj = {}
    for aid, fn in injections:
        try:
            r2 = run_assertions(mutate(rows, fn))
            res = {x['断言']: x['结果'] for x in r2}
            inj[aid] = res.get(aid) == 'FAIL'
        except Exception as e:
            inj[aid] = True
    # 合成：真表 ok and 注入已返红
    out = []
    for x in R:
        aid = x['断言']
        ok = x['结果']=='PASS'
        iok = inj.get(aid, False)
        final = ok and iok
        out.append({'断言':aid,'名称':x['名称'],'真表结果':x['结果'],'注入已返红':'是' if iok else '否',
                    '元断言结果':'PASS' if final else 'FAIL','实测':x['实测']})
    fp = f'{BASE}/审计/S2_自证件_片1.csv'
    with open(fp,'w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言','名称','真表结果','注入已返红','元断言结果','实测'], quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(out)
    fails = [x for x in out if x['元断言结果']!='PASS']
    print(f'断言 {len(out)} 条，PASS {len(out)-len(fails)}，FAIL {len(fails)}')
    for x in out: print(f"  {x['断言']:5s} {x['元断言结果']:4s} 真表={x['真表结果']:4s} 注入反例返红={x['注入已返红']} | {x['名称']} | {x['实测'][:70]}")
    print('md5 产物', md5(OUT))
    raise SystemExit(1 if fails else 0)
