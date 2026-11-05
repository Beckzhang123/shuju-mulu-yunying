# -*- coding: utf-8 -*-
"""MUL-47 终审裁定单·环节8（数据目录挂载）生成脚本
mount-matcher 2026-11-05。输入=产物/环节8_挂接方案_数据目录挂载.xlsx（基线 5cdd846，开工前 git diff --quiet 复验一致）。
输出=审计/终审裁定单_环节8_挂接方案_数据目录挂载.csv（行级：键/建议/依据/等级）。
三部分：A·L0×链候选冲突3｜B·同名异义防线44（否决27+真异义12+签名缺5）｜C·抽核样本97（R-C1b全量17+每库基线49+大库加抽31）。
预检信号（部门×表中文名词典）系机械启发式，仅标存疑供终审裁量，不构成改判依据。零写库。
"""
import collections
import csv
import re
import subprocess
import sys

REPO = '/home/knodo/catalog-workspace'
XLSX = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
OUT = f'{REPO}/20261105_数据目录挂载任务/审计/终审裁定单_环节8_挂接方案_数据目录挂载.csv'
BASE = '5cdd846'

DEPT2DOM = {'财务系统部': {'财务管理'}, '零售系统部': {'零售'}, '电商系统部': {'零售'},
            '供应链系统部': {'生产制造', '商品采购'}, '商品系统部': {'商品采购', '零售'},
            '办公系统部': {'人力资源', '信息科技', '财务管理'}}
LEX = {'财务管理': '发票|税|凭证|科目|应收|应付|总账|成本|固定资产|汇率|资金|报销|结算|会计|银企|预算|完税|销项|进项',
       '零售': '门店|订单|商品|促销|库存|销售|会员|购物|券|价格|收银|渠道|直播|店铺|柜台|营运|拼团|秒杀',
       '生产制造': '生产|工单|工序|排产|制造|车间|工艺|bom|物料',
       '商品采购': '采购|供应商|供货|询价|招投标|品牌|选品',
       '信息科技': '配置|权限|应用|日志|接口|参数|菜单|角色|字典|任务调度',
       '人力资源': '员工|组织|岗位|考勤|薪酬|招聘|人员|部门|编制|人事'}


def key_of(r):
    return f"{r['数据源类型']}|{r['数据源名称'] or ''}|{r['库名']}.{r['表名']}"


def getdom(r):
    m = re.search(r"库建议L1「(.+?)」域", str(r['建议']))
    return m.group(1) if m else None


def dept_of(src):
    m = re.search(r'dct_([^_]+系统部)', src or '')
    return m.group(1) if m else None


def name_signals(cn):
    s = str(cn or '')
    hits = {d: len(re.findall(p, s, re.I)) for d, p in LEX.items()}
    mx = max(hits.values())
    tops = [d for d, v in hits.items() if v == mx and v > 0]
    if not tops:
        return {}, None
    hits = {d: v for d, v in hits.items() if v > 0}
    return hits, sorted(tops)[0]


def main():
    rc = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', BASE, '--',
                         '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx']).returncode
    assert rc == 0, f'P1 防竞态：输入产物相对基线 {BASE} 有变更，中止'

    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb['人工裁决']
    rows = list(ws.iter_rows(values_only=True))
    hdr = list(rows[0])
    data = [dict(zip(hdr, r)) for r in rows[1:]]
    assert len(data) == 1126, f'人工裁决行数 {len(data)}≠1126'

    out, n = [], 0

    def add(cat, key, cn, adv, basis, grade):
        nonlocal n
        n += 1
        out.append([n, cat, key, cn, adv, basis, grade])

    # ---------- A+B：L0×链3 + 防线44 ----------
    buckets = collections.defaultdict(list)
    for r in data:
        c = str(r['冲突原因'])
        if c.startswith('L0已挂载'):
            tag = 'L0'
        elif c.startswith('L1跨库同名命中（'):
            tag = 'VETO'
        elif '字段集分叉（同名异义防线' in c:
            tag = 'DIV'
        elif '目标签名缺失' in c:
            tag = 'NOSIG'
        else:
            continue
        m = re.search(r'Jaccard=(\d\.\d+)（实测）', str(r['证据链']))
        mv = re.search(r'否决：候选L1「(.+?)」×库建议L1「(.+?)」', str(r['证据链']))
        buckets[tag].append({'key': key_of(r), 'cn': r['表中文名'], 'cand': str(r['涉及候选']),
                             'J': m.group(1) if m else None, 'veto': f'{mv.group(1)}×{mv.group(2)}' if mv else '',
                             'ev': str(r['证据链'])})
    assert {k: len(v) for k, v in buckets.items()} == {'L0': 3, 'VETO': 27, 'DIV': 12, 'NOSIG': 5}, \
        {k: len(v) for k, v in buckets.items()}

    for x in buckets['L0']:
        cur = x['cand'].split('｜')[0].replace('目录已挂载', '').strip('「」')
        add('A·L0×链候选冲突', x['key'], x['cn'],
            f'维持目录现挂载「{cur}」（L0 表级登记=挂载判定权威口径）；链候选「库存锁库分配信息」系环节7新建（语义无覆盖·未过Owner审批）不改挂存量——若终审确认该新建L4成立，按新增挂载另行登记，本表维持现挂载',
            f'L0显式登记直查99（混合目录已挂载行·库表一致）×链候选95，margin=4<10依规转人工；表中文名锁库语义（现货/预售）与已挂载L4逐字对应、较链候选泛化名更精确；证据链：{x["ev"][:110]}',
            'A 有据')
    for x in buckets['VETO']:
        assert x['J'] is not None and float(x['J']) >= 0.3
        add('B·防线·一票否决(27)', x['key'], x['cn'],
            f'维持一票否决拦截（不挂接），候选「{x["cand"][:30]}」不采纳；随批次A第1项既定路径处置：MUL-39 扩范围画像补齐该库画像后重跑级联再判（禁个案手改）；终审如推翻须附库归属变更证据',
            f'L1跨库同名命中95·实测J={x["J"]}≥0.3（字段集证据成立）；一票否决独立触发：候选L1×库建议L1={x["veto"]}（business_system_name 冲突，catalog-mount 裁决防线2/环节8 §2c）',
            'B 弱据(实测值)')
    for x in buckets['DIV']:
        assert x['J'] is not None and float(x['J']) < 0.3
        add('B·防线·真异义(12)', x['key'], x['cn'],
            f'确认同名异义判定成立（J={x["J"]}<0.3），同名候选「{x["cand"][:30]}」不挂接；随 MUL-39 画像补齐后按新画像重匹配；终审如认定J低系字段注释缺失所致可个案复核',
            f'L1跨库同名命中95·字段集实测J={x["J"]}<0.3（同名异义防线阈值，实测值在证·A32守卫）；J=0.00行系实测真零交集非伪值（终检复检在案）',
            'B 弱据(实测值)')
    for x in buckets['NOSIG']:
        assert x['J'] is None, '签名缺失行不得登J值（A32禁伪值）'
        add('B·防线·签名缺失(5)', x['key'], x['cn'],
            f'维持「无法实测」档（禁登伪值·A32）：候选「{x["cand"][:24]}」暂不挂接；补目标侧字段证据（目录多L4挂载/中名集为空）后复测J再判，随 MUL-39 处置',
            'L1跨库同名命中95但目标侧签名缺失，字段集一致性无法实测；物理副本承袭注记在证（disconf.app×3源镜像）',
            'B 弱据(待补证)')

    # ---------- C：1061 → 抽核样本 ----------
    c = [r for r in data if r['建议依据'] == 'C 无据推断']
    assert len(c) == 1061
    rc1b = [r for r in c if 'R-C1b' in str(r['依据说明'])]
    rc1 = [r for r in c if r not in rc1b]
    assert len(rc1b) == 17 and len(rc1) == 1044
    assert all(getdom(r) is None for r in rc1b) and all(getdom(r) is not None for r in rc1)
    assert not [r for r in c if re.match(r'^(ods|dwd|dws|dim|ads)_', str(r['表名']), re.I)], 'R-C2 零适用复验失败'

    bydb = collections.defaultdict(list)
    for r in rc1:
        bydb[r['库名']].append(r)
    for k in bydb:
        bydb[k].sort(key=key_of)
    sample = [(r, 'C·抽核·R-C1b全量层') for r in sorted(rc1b, key=key_of)]
    sample += [(lst[(len(lst) - 1) // 2], 'C·抽核·每库基线层') for db, lst in sorted(bydb.items())]
    seen = {(r['数据源类型'], r['数据源名称'], r['库名'], r['表名']) for r, _ in sample}
    big = sorted(k for k, v in collections.Counter(r['库名'] for r in rc1).items() if v > 50)
    for db in big:
        lst, ln = bydb[db], len(bydb[db])
        quota = -(-ln * 5 // 100)
        for i in range(quota):
            r = lst[min(ln - 1, int((i + 0.5) * ln / quota))]
            k4 = (r['数据源类型'], r['数据源名称'], r['库名'], r['表名'])
            if k4 not in seen:
                seen.add(k4)
                sample.append((r, f'C·抽核·大库加抽层({db} 5%)'))
    assert len(seen) == len(sample), '样本键重复'
    strat = collections.Counter(t.split('·')[2].split('(')[0] for _, t in sample)
    assert strat == collections.Counter({'每库基线层': 49, '大库加抽层': 31, 'R-C1b全量层': 17}), strat

    sig_stats = collections.Counter()
    sus_kind = collections.Counter()
    for r, tag in sample:
        d, src, cn, db = getdom(r), str(r['数据源名称'] or ''), r['表中文名'], r['库名']
        dept = dept_of(src)
        exp = DEPT2DOM.get(dept)
        hits, top = name_signals(cn)
        dept_mark = '部门无信号' if not exp else ('部门信号相符' if d in exp else f'部门信号冲突(期望{"|".join(sorted(exp))})')
        nm_mark = '名称无信号' if not top else ('名称信号相符' if top == d else f'名称信号偏向{top}')
        if 'R-C1b' in tag:
            adv = (f'终审判域（R-C1b边界行全量核）：采信信号域「{top}」则补域建议改判R-C1；' if top
                   else '终审判域（R-C1b边界行全量核）：无明确域信号，') + '维持登记待判域、随 MUL-39 画像后定域'
            basis = f'R-C1b 库建议L1缺失（{db} 库·63库建议覆盖边界外）；表中文名信号→{top or "无"}；终检30样本已验「缺失边界显式登记」字面正确，本轮判业务归属'
            grade = 'C 无据推断(边界)'
            sig_stats['R-C1b·' + ('有信号' if top else '无信号')] += 1
        else:
            flags = [m for m in (dept_mark, nm_mark) if '冲突' in m or '偏向' in m]
            if flags:
                adv = f'终审重点核：域归属「{d}」存疑（{"；".join(flags)}）——确认域则维持C类建议，否则改判/登记 MUL-39'
                grade = 'C 无据推断(存疑)'
                sig_stats['R-C1·存疑'] += 1
                if '部门信号冲突' in dept_mark:
                    sus_kind['部门冲突型（系统部×库域映射不一致）'] += 1
                elif '偏向信息科技' in nm_mark and '部门信号相符' in dept_mark:
                    sus_kind['词典偏置型（财务库内配置/字典类辅助表）'] += 1
                else:
                    sus_kind['跨域语义型（名称语义偏向他域）'] += 1
            else:
                adv = f'抽核通过则维持 C 类建议（挂接至库建议L1「{d}」域·L4待终审域内选定）；不通过改判'
                grade = 'C 无据推断'
                sig_stats['R-C1·' + ('相符' if '相符' in dept_mark or '相符' in nm_mark else '无信号')] += 1
            basis = f'R-C1 库域归属推断（库→域映射·每库单一域）；预检信号：{dept_mark}；{nm_mark}' + (
                f'（名称命中词：{hits}）' if hits else '')
        add(tag, key_of(r), cn, adv, basis, grade)

    # ---------- 元信息行（置顶） ----------
    meta = [
        ['—', '元信息·输入基线', f'{XLSX}（commit {BASE}，脚本内 git diff --quiet 复验 rc=0 后开工）', '—',
         '基线一致才生成本单', 'P1 防竞态', '—'],
        ['—', '元信息·范围', 'A·L0×链冲突3；B·同名异义防线44（否决27+真异义12+签名缺5）；C·1,061抽核建议', '—',
         '对位 MUL-47 终审清单第4类', '其余人工18行（B存疑7/T0 2/margin7/L2否决2）不在本次派发面，产物内建议在案', '—'],
        ['—', '元信息·抽样设计', '确定性抽样（无随机数）：R-C1b 17行全量＋R-C1 49库每库取排序中位行1＋5大库(>50行)按ceil(5%)系统加抽31＝97行(9.2%)', '—',
         '与终检随机30样本（侧重字面一致性）互补，本轮侧重域归属业务合理性', '排序键=数据源类型|数据源名称|库.表；脚本可精确再生', '—'],
        ['—', '元信息·预检方法', '机械信号两层：数据源名称系统部→期望域（6部门映射）；表中文名域词典（6域关键词）', '—',
         '信号仅标存疑供终审裁量，不构成改判依据；本单建议列等级沿用产物建议依据档（A/B/C）', '部门/词典映射系启发式，终审可推翻', '—'],
    ]
    final = [['序号', '类别', '键（数据源类型|数据源名称|库.表）', '表中文名', '建议', '依据', '等级']] + meta + out
    assert all(r[4] for r in final[1:]), '建议列存在空值'
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        csv.writer(f).writerows(final)
    print(f'OK rows={len(final) - 1}（元信息4+裁定144） 预检统计={dict(sig_stats)}')
    print(f'存疑细分={dict(sus_kind)} —— 见单内存疑行信号注记')


if __name__ == '__main__':
    sys.exit(main())
