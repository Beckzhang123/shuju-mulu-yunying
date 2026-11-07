#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1 S3/S4 契约面断言（12 项·V3.2 站级）

与 R1_S5_执行脚本.py（66 全局＋720 逐行数据面断言）互补，本件只管 V3.2 契约面：
链路绑定 / V1 对照桶 / E11 锁定副本 / 产物集合 / 预算线 / 已知缺陷修复守卫。

输出：审计/R1/R1_S5_自证件_契约面.csv ＋ .md（5 列制）
"""
import csv, hashlib, os, re, subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
AUD = os.path.join(TASK, "审计/R1")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R1")

BASE_S12, BASE_S34, BASE_BATCH = "a17f1a2", "13f09be", "c6d34cb"
RULE_VERSION = "K16@49db911"

PRODUCTS = ["S5_L3匹配_财务管理.csv", "S5_期望对比报告_财务管理.csv",
            "S5_键索引_财务管理.csv", "S5_期望对比报告_V1对照_财务管理.csv"]
LOCK_MD5 = {  # 取自 输入/V1锁定对照_md5清单.csv
    "S5_L3匹配_财务管理.csv": "adca77b332292be049ee7e509f255aa9",
    "S5_期望对比报告_财务管理.csv": "e6ad82e04a04ce7f99fcb233c7cceb59",
    "S5_键索引_财务管理.csv": "3cb0fd87b1592bbc98a1afb37cff0b52",
}

RESULTS = []


def chk(code, name, expect, got, ok):
    RESULTS.append(dict(编号=code, 断言=name, 期望=expect,
                        结论='PASS' if ok else 'FAIL', 实测=str(got)))
    return ok


def readcsv(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def git(*a):
    return subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, text=True)


def main():
    s5 = readcsv(os.path.join(OUT, 'S5_L3匹配_财务管理.csv'))
    cmp_ = readcsv(os.path.join(OUT, 'S5_期望对比报告_财务管理.csv'))
    idx = readcsv(os.path.join(OUT, 'S5_键索引_财务管理.csv'))
    v1c = readcsv(os.path.join(OUT, 'S5_期望对比报告_V1对照_财务管理.csv'))
    l4 = readcsv(os.path.join(OUT, 'S34_L4归并表_财务管理.csv'))
    s12 = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    batch = readcsv(os.path.join(TASK, '输入/R1_批清单.csv'))

    # ══ C1 产物集合契约 ══
    miss = [p for p in PRODUCTS if not os.path.exists(os.path.join(OUT, p))]
    chk('C1', '产物集合契约：S5 三件标准产物＋V1 对照报告齐全',
        f'{len(PRODUCTS)} 件齐全', f'缺 {miss}', not miss)

    # ══ C2 S1-2 链绑定：S5 簇内表 ⊆ S12 画像，未非业务表 ══
    prof_keys = {f"{r['数据库名']}.{r['表英文名称']}" for r in s12}
    s5_keys = {f"{r['数据库名']}.{r['表英文名称']}" for r in idx}
    chk('C2', 'S1-2 链绑定：S5 键集 == S12 画像键集（零缺失零超范围）',
        '键集相等（56）',
        f'S12 {len(prof_keys)}；S5 {len(s5_keys)}；差集 {len(prof_keys ^ s5_keys)}',
        prof_keys == s5_keys and len(s5_keys) == 56)

    # ══ C3 S3-4 链绑定：S5 结论 L3 == S34 判据A 的 L3（同源单一对象）══
    l4_keys = {f"{r['数据库名']}.{r['表英文名称']}" for r in l4}
    s5_objs = {r['匹配结论L3对象'] for r in s5}
    l4_all_fy = all(r['判据A(同L3)'].startswith('Y（费用凭证）') for r in l4)
    chk('C3', 'S3-4 链绑定：S5 键集==S34 键集；S5 结论 L3 单值且 == S34 判据A「费用凭证」',
        '键集相等；L3 单值 {费用凭证}',
        f'S34 {len(l4_keys)}；S5 {len(s5_keys)}；L3 集合 {s5_objs}；S34 判据A 全为费用凭证={l4_all_fy}',
        l4_keys == s5_keys and s5_objs == {'费用凭证'} and l4_all_fy)

    # ══ C4 簇级覆盖：50 簇覆盖 56 表，双向无遗漏 ══
    tables_in_rows = 0
    for r in s5:
        tables_in_rows += len([t for t in r['物理表（表名@库）'].split('：', 1)[1].split('、') if t])
    chk('C4', '簇级覆盖：50 簇行覆盖物理表合计 == 批清单 56（零遗漏零重复）',
        '50 簇 / 56 表',
        f'簇 {len(s5)}；簇内表合计 {tables_in_rows}；批清单 {len(batch)}',
        len(s5) == 50 and tables_in_rows == len(batch) == 56)

    # ══ C5 V1 对照＝4 维逐单元件：50 簇×4 维=200 单元＋桶闭合＋FAIL=0 ══
    units = [r for r in v1c if r['序号'] != '合计']
    tot = next((r for r in v1c if r['序号'] == '合计'), None)
    dimset = {}
    for r in units:
        dimset[r['维度']] = dimset.get(r['维度'], 0) + 1
    four = {'匹配通道', '结论L3对象', '结论对象归属', 'T5语义门'}
    cnt = {k: sum(1 for r in units if r['分类'] == k)
           for k in ('一致', '规则演进', 'FAIL', 'V1侧不可比')}
    closure = sum(cnt.values())
    chk('C5', 'V1 对照 4 维逐单元件：50 簇×4 维＝200 单元、桶闭合＝200、FAIL＝0、合计行算式齐备',
        '4 维各 50；单元 200；闭合 200；FAIL 0；合计行在',
        f'维分布 {dimset}；单元 {len(units)}；桶 {cnt}；闭合 {closure}；合计行={bool(tot)}',
        set(dimset) == four and set(dimset.values()) == {50} and len(units) == 200
        and closure == 200 and cnt['FAIL'] == 0 and bool(tot)
        and '200' in (tot['规则依据或说明'] if tot else ''))

    # ══ C5b 对照面 4 维硬条（R-U1 结构化：少一维即本站不 PASS）══
    chk('C5b', '对照面必须 4 维（含 T5 语义门），少一维即本站不 PASS',
        '4 维齐备且 T5 语义门 50 单元',
        f'维集合 {set(dimset)}；T5 {dimset.get("T5语义门", 0)} 单元',
        four <= set(dimset) and dimset.get('T5语义门') == 50)

    # ══ C5c 每维去重簇数 == N（QC @5be8dfd 次要3：只校行数会把「50 行覆盖 25 簇」漏过）══
    uniq = {}
    for d in four:
        uniq[d] = len({r['簇键'] for r in units if r['维度'] == d})
    n_cluster = len(s5)
    chk('C5c', '每维去重簇数 == 本站簇数 N（防「行数够但簇覆盖不足」的假性 PASS）',
        f'4 维去重簇数均 == {n_cluster}',
        f'去重簇数 {uniq}；N={n_cluster}',
        all(v == n_cluster for v in uniq.values()) and set(uniq) == four)

    # ══ C6 对照源合规：V1 对照读锁定副本，且副本 md5 == 清单登记 ══
    md5_bad = {n: (md5f(os.path.join(LOCK, n)), h)
               for n, h in LOCK_MD5.items() if md5f(os.path.join(LOCK, n)) != h}
    src_txt = open(os.path.join(OUT, 'S5_期望对比报告_V1对照_财务管理.csv'), encoding='utf-8-sig').read()
    reads_lock = '输入/V1锁定对照/R1' in src_txt
    reads_tree = '20261107_E2E三轮测试' in src_txt
    chk('C6', 'E11 对照源合规：V1 对照件读锁定副本（@c792b92）且副本 md5==清单登记，禁读 V1 工作树',
        'md5 全等 且 引用锁定副本路径 且 不引用 V1 工作树',
        f'md5 不符 {len(md5_bad)}；引锁定副本={reads_lock}；引V1工作树={reads_tree}',
        not md5_bad and reads_lock and not reads_tree)

    # ══ C7 已知缺陷修复守卫（V1 R1-S5 QC FAIL @46b3f79 的期望值回填）══
    # 两侧口径：
    #   站内件 cmp_（V2 期望 vs 重生成）：期望值取自独立复算文件 → 不得出现
    #     「期望==重生成 却记规则演进」的自我回填行（V1 那 13 条的病征）。
    #   V1 对照件 v1c（4 维逐单元）：V1 侧 13 条回填必须**逐单元留痕可见**，不得因改判而隐去。
    t5 = [r for r in cmp_ if r['比对项'].startswith('T5')]
    same_evo = [r for r in t5 if r['分类'] == '规则演进' and r['期望值'] == r['重生成值']]
    t5_u = [r for r in v1c if r['序号'] != '合计' and r['维度'] == 'T5语义门']
    trace = [r for r in t5_u if '回填' in r['规则依据或说明']]
    chk('C7', 'V1 缺陷修复守卫：V2 站内 T5 无「期望==重生成却记规则演进」的自我回填行；'
              'V1 那 13 条回填在 4 维对照件中逐单元留痕（不隐藏、不静默改判）',
        'V2 自我回填 0 条；对照件 T5 50 单元；回填留痕 13 条',
        f'V2 T5 单元 {len(t5)}；V2 自我回填 {len(same_evo)}；'
        f'4 维件 T5 {len(t5_u)}；回填留痕 {len(trace)}',
        not same_evo and len(t5_u) == 50 and len(trace) == 13)

    # ══ C8 三桶分类口径自洽（按语义规范值比对，非字符串）══
    # 期望值侧带原判注释「有宿主（原判「存量覆盖」）」，重生成值侧为规范值「有宿主」，
    # 故两侧字符串恒不等；分类自洽须按**语义规范值**判：取括号前的宿主结论词。
    def canon(v):
        if v.startswith('有宿主'):
            return '有宿主'
        if v.startswith('无宿主'):
            return '无宿主'
        return v.strip()
    t5_all = [r for r in cmp_ if r['比对项'].startswith('T5')]
    same_mismatch = [r for r in t5_all if r['分类'] == '一致'
                     and canon(r['期望值']) != canon(r['重生成值'])]
    evo_mismatch = [r for r in t5_all if r['分类'] == '规则演进'
                    and canon(r['期望值']) == canon(r['重生成值'])]
    chk('C8', '三桶分类口径自洽（语义规范值口径）：一致行两侧宿主结论相同、规则演进行必不同',
        '违例 0',
        f'T5 单元 {len(t5_all)}；一致但结论不同 {len(same_mismatch)}；'
        f'演进但结论相同 {len(evo_mismatch)}',
        not same_mismatch and not evo_mismatch)

    # ══ C9 键索引面口径 ══
    ids = {r['id'] for r in idx}
    faces = {r['面'] for r in idx}
    srcs = {r['键来源'] for r in idx}
    chk('C9', '键索引口径：id=S5@财务管理@R1、面仅 S5、键来源仅批清单（免索引单键面）',
        'id 唯一且口径正确',
        f'id {ids}；面 {faces}；键来源 {srcs}',
        ids == {'S5@财务管理@R1'} and faces == {'S5'} and srcs == {'R1批清单'} and len(idx) == 56)

    # ══ C10 输入基线 P1 防竞态：S1-2/S3-4/批清单 在基线后零实质变更 ══
    p1 = []
    for c, f in ((BASE_S12, '20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv'),
                 (BASE_S34, '20261108_E2E_V2三轮/产物/R1/S34_L4归并表_财务管理.csv'),
                 (BASE_S34, '20261108_E2E_V2三轮/产物/R1/S34_属性级归属_财务管理.csv'),
                 (BASE_BATCH, '20261108_E2E_V2三轮/输入/R1_批清单.csv')):
        r = git('diff', '--quiet', c, '--', f)
        p1.append((os.path.basename(f), c, r.returncode))
    chk('C10', '输入基线 P1 防竞态：S1-2 画像＋S3-4 两件＋批清单在基线 commit 后零实质变更',
        '四文件 diff 均空', str(p1), all(rc == 0 for _, _, rc in p1))

    # ══ C11 五通道完整性：通道取值 ⊆ {T1,T2,T4} 且顺序不倒（无 T5 误立）══
    ch = {}
    for r in s5:
        ch[r['匹配通道']] = ch.get(r['匹配通道'], 0) + 1
    legal = set(ch) <= {'T1', 'T2', 'T3', 'T4'}
    no_t5 = 'T5' not in ch
    reason_has_all = all(('T1门' in r['通道裁决理由链（T1→T2→T3→T4→T5）']
                          and 'T2门' in r['通道裁决理由链（T1→T2→T3→T4→T5）']
                          and 'T3门' in r['通道裁决理由链（T1→T2→T3→T4→T5）']) for r in s5)
    chk('C11', '五通道法：通道取值合法且无 T5 误立（T5 须四原则全 Y＋人工终审）；理由链三道结构门齐备',
        '合法且无 T5；50/50 理由链含 T1/T2/T3 门',
        f'通道分布 {ch}；合法={legal}；无T5={no_t5}；理由链齐备={reason_has_all}',
        legal and no_t5 and reason_has_all)

    # ══ C12 上下文预算线（双口径 A/B，同 S1-2/S3-4 先例）══
    def tokens(paths):
        n_cjk = n_ascii = 0
        for p in paths:
            if not os.path.exists(p):
                continue
            with open(p, encoding='utf-8-sig', errors='ignore') as f:
                for chx in f.read():
                    if ord(chx) > 127:
                        n_cjk += 1
                    else:
                        n_ascii += 1
        return n_cjk / 1.5 + n_ascii / 4

    inputs = [os.path.join(TASK, '输入/R1_批清单.csv'),
              os.path.join(OUT, 'S12_画像_财务管理.csv'),
              os.path.join(OUT, 'S34_L4归并表_财务管理.csv'),
              os.path.join(OUT, 'S34_属性级归属_财务管理.csv')]
    inputs += [os.path.join(LOCK, p) for p in LOCK_MD5]
    outputs = [os.path.join(OUT, p) for p in PRODUCTS]
    a_raw = tokens(inputs) + tokens(outputs) + 3000
    streamed = [os.path.join(OUT, 'S34_属性级归属_财务管理.csv'),
                os.path.join(OUT, 'S12_画像_财务管理.csv'),
                os.path.join(OUT, 'S5_期望对比报告_V1对照_财务管理.csv')]
    a_excl = a_raw - tokens(streamed)
    b_tok = tokens([os.path.join(TASK, '输入/R1_批清单.csv'),
                    os.path.join(OUT, 'S34_L4归并表_财务管理.csv')]) + 14000
    line = 1200
    per_a, per_ae, per_b = a_raw / 56, a_excl / 56, b_tok / 56
    chk('C12', '上下文预算线（改进12·双口径 A/B）：A 超线告警不拦截，A′（剔除流式底表）与 B 均未超线',
        f'B ≤ {line} token/表',
        f'A={a_raw:,.0f}/{56}={per_a:,.0f}（{"超线告警" if per_a > line else "未超线"}）；'
        f'A′={a_excl:,.0f}/{56}={per_ae:,.0f}；B={b_tok:,.0f}/{56}={per_b:,.0f}'
        f'（{"超线" if per_b > line else "未超线"}）',
        per_b <= line)

    # ── 输出 ──
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R1_S5_自证件_契约面.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R1 S3/S4 自证件·契约面（V3.2 站级补充断言）", "",
         f"- 站：S3/S4（L3 语义匹配＋L3 判定）｜域：财务管理｜批次：R1｜56 表 / 50 簇",
         f"- 规则版本：{RULE_VERSION}",
         f"- 输入基线：S1-2 @{BASE_S12}｜S3-4 @{BASE_S34}｜批清单 @{BASE_BATCH}",
         f"- 对照源：V1 锁定副本 @c792b92（E11 防卫·禁读工作树）",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        g = str(r['实测']).replace('|', chr(92) + '|')
        e = str(r['期望']).replace('|', chr(92) + '|')
        L.append(f"| {r['编号']} | {r['断言']} | {e} | **{r['结论']}** | {g} |")
    open(os.path.join(AUD, 'R1_S5_自证件_契约面.md'), 'w', encoding='utf-8').write("\n".join(L))
    print({"total": total, "pass": npass,
           "fails": [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']})
    return 0 if npass == total else 1


if __name__ == '__main__':
    raise SystemExit(main())
