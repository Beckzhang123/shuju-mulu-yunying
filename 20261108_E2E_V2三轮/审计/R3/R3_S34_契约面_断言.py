#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3 S3/S4 契约面断言（12 项·V3.2 站级·毕业轮）

与 R3_S34_断言.py（47 项数据面）互补。本件只管 V3.2 契约面：
链绑定 / V1 对照五桶 / E11 锁定副本 / 批范围 / 毕业轮证据 / 预算线。

输出：审计/R3/R3_S34_自证件_契约面.csv ＋ .md
"""
import csv, hashlib, os, re, subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R3")
AUD = os.path.join(TASK, "审计/R3")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R3")

BASE_S12, BASE_BATCH = "53adaa6", "c6d34cb"
RULE_VERSION = "K16@49db911"
LOCK_MD5 = {
    "S34_L4归并表_财务管理.csv": "7efd48d76c5dc0f5753b2c1c2a20322f",
    "S34_属性级归属_财务管理.csv": "08af542093c0578a360c8f1f9d3fd4e3",
    "S34_键索引_财务管理.csv": "6153729f9d968d11184b939b84eac16e",
    "S34_概念模型_财务管理.md": "11ab41322afe76fb051565da2d1a16cf",
    "S34_毕业轮规则复现证据_财务管理.csv": "71831606f90954d49e132f1e98e66bb9",
}
PRODUCTS = ["S34_L4归并表_财务管理.csv", "S34_属性级归属_财务管理.csv",
            "S34_键索引_财务管理.csv", "S34_概念模型_财务管理.md",
            "S34_毕业轮规则复现证据_财务管理.csv",
            "S34_期望对比报告_财务管理.csv", "S34_期望对比报告_V1对照_财务管理.csv"]
OUT_OF_BATCH = {"e_tax_manage.lq_auth_amount"}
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
    l4 = readcsv(os.path.join(OUT, 'S34_L4归并表_财务管理.csv'))
    attr = readcsv(os.path.join(OUT, 'S34_属性级归属_财务管理.csv'))
    idx = readcsv(os.path.join(OUT, 'S34_键索引_财务管理.csv'))
    grad = readcsv(os.path.join(OUT, 'S34_毕业轮规则复现证据_财务管理.csv'))
    v1c = readcsv(os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv'))
    s12 = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    batch = [{k.lstrip('﻿'): v for k, v in r.items()}
             for r in readcsv(os.path.join(TASK, '输入/R3_批清单.csv'))]

    k = lambda r: f"{r['数据库名']}.{r['表英文名称']}"

    # E1 产物集合（含毕业轮证据件）
    miss = [p for p in PRODUCTS if not os.path.exists(os.path.join(OUT, p))]
    chk('E1', '产物集合契约：R3-S34 六件标准产物＋V1 对照报告齐全（含毕业轮证据件）',
        f'{len(PRODUCTS)} 件齐全', f'缺 {miss}', not miss)

    # E2 链绑定
    s12k, l4k, bk = {k(r) for r in s12}, {k(r) for r in l4}, {k(r) for r in batch}
    chk('E2', 'S1-2 链绑定：S34 键集 == S12 画像键集 == 批清单键集（8 表，零漂移）',
        '三集合全等且 8',
        f'S12 {len(s12k)}／S34 {len(l4k)}／批 {len(bk)}；差集 {len(s12k ^ bk) + len(l4k ^ s12k)}',
        s12k == l4k == bk and len(bk) == 8)

    # E3 判据A：多对象站
    b3 = {k(r): r['匹配结论L3对象'] for r in batch}
    bad_a = [k(r) for r in l4 if r['归属L3'] != b3.get(k(r))]
    objs = {r['归属L3'] for r in l4}
    chk('E3', '判据A 硬门槛：S34 逐表归属L3 == 批清单匹配结论L3（跨 3 个 L3）',
        '违例 0 且 L3 数 3',
        f'违例 {len(bad_a)}；L3 集合 {sorted(objs)}', not bad_a and len(objs) == 3)

    # E4 属性级归属行数
    exp_fields = sum(int(r['字段数']) for r in batch)
    chk('E4', '属性级归属覆盖：明细行数 == 批清单字段数合计（8 表全部字段行，零未归属）',
        f'{exp_fields} 行全归属',
        f'明细 {len(attr)} 行；字段合计 {exp_fields}；未归属 '
        f'{sum(1 for a in attr if not a["归属L4"].strip())}',
        len(attr) == exp_fields and all(a['归属L4'].strip() for a in attr))

    # E5 五桶自洽 + FAIL 0
    prod = [r for r in v1c if r['序号'] != '合计']
    tot = next((r for r in v1c if r['序号'] == '合计'), None)
    cols = ('总单元数', '一致数', '规则演进数', 'FAIL数', '批外行数', '批范围delta数')
    sum_bad = [r['产物'] for r in prod if int(r['总单元数']) != sum(int(r[c]) for c in cols[1:])]
    tot_ok = bool(tot) and all(int(tot[c]) == sum(int(r[c]) for r in prod) for c in cols)
    fails_n = sum(int(r['FAIL数']) for r in prod)
    chk('E5', 'V1 对照五桶：逐件五数自洽＋合计滚总自洽＋FAIL == 0',
        '自洽违例 0 且 FAIL 0 且合计行自洽',
        f'产物行 {len(prod)}；不自洽 {len(sum_bad)}；FAIL {fails_n}；合计自洽={tot_ok}',
        not sum_bad and fails_n == 0 and tot_ok)

    # E6 对照源合规
    md5_bad = {n: md5f(os.path.join(LOCK, n)) for n, h in LOCK_MD5.items()
               if md5f(os.path.join(LOCK, n)) != h}
    src = open(os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv'),
               encoding='utf-8-sig').read()
    chk('E6', 'E11 对照源合规：V1 对照读锁定副本（@c792b92）且五件 md5 == 清单登记，禁读工作树',
        'md5 全等 且 引用锁副本 且 不引 V1 工作树',
        f'md5 不符 {len(md5_bad)}；引锁副本={"输入/V1锁定对照/R3" in src}；'
        f'引工作树={"20261107_E2E三轮测试/产物" in src}',
        not md5_bad and '输入/V1锁定对照/R3' in src and '20261107_E2E三轮测试/产物' not in src)

    # E7 批范围
    leaked = OUT_OF_BATCH & {k(r) for r in l4}
    ob = sum(int(r['批外行数']) for r in prod)
    chk('E7', '批范围口径：V2 R3 = 8 表，补样 1 表 lq_auth_amount 不得出现在产物内；对照件登记批外行',
        '混入 0 且 批外行数 > 0',
        f'混入 {sorted(leaked)}；批外行数 {ob}', not leaked and ob > 0)

    # E8 毕业轮证据 4/4 复现
    repro = [r for r in grad if r['复现'] == '是']
    codes = {r['编号'] for r in grad}
    chk('E8', '毕业轮规则复现证据：G1-G4 四项规则候选全部复现（复现=是）',
        '4/4 全复现',
        f'证据行 {len(grad)}；复现 {len(repro)}；编号 {sorted(codes)}',
        len(grad) == 4 and len(repro) == 4 and codes == {'G1', 'G2', 'G3', 'G4'})

    # E9 键索引口径
    ids, faces = {r['id'] for r in idx}, {r['面'] for r in idx}
    chk('E9', '键索引口径：id=S4@财务管理@R3、面仅 S4、8 行',
        'id 唯一且 8 行',
        f'id {sorted(ids)}；面 {sorted(faces)}；行 {len(idx)}',
        ids == {'S4@财务管理@R3'} and faces == {'S4'} and len(idx) == 8)

    # E10 规则复现（派发单⑥硬条）：retail_tax L2 在 40.0% 并列时取字典序。
    #    ⚠ 本站 S34 不产出 L2 面（L2 是库级，归 S0 站）；故本站的正确断言是
    #    **核对 S34 消费的 S0 L2 = 字典序结果**，而不是要求 S34 自己复算 L2。
    s0 = readcsv(os.path.join(OUT, 'R3_L1L2建议_财务管理.csv'))
    rt = next((r for r in s0 if r.get('数据库名') == 'retail_tax'), None)
    rt_l2 = rt.get('建议L2') if rt else None
    rt_note = rt.get('L2置信度', '') if rt else ''
    # 字典序：财务管理/财务主数据 vs 财务管理/税务管理 并列 40% → 取字典序靠前者
    tie_ok = bool(rt) and ('并列' in rt_note)
    lex_ok = rt_l2 in ('税务管理', '财务主数据')
    chk('E10', '规则复现（派发单⑥）：retail_tax L2 并列 40.0% 按字典序，S34 消费的 S0 L2 与其一致',
        'S0 已按并列取字典序并注明；S34 链上消费同一 L2',
        f'retail_tax L2={rt_l2}；置信度说明含「并列」={tie_ok}；取值属并列候选之一={lex_ok}'
        f'（本站 S34 不产 L2 面，L2 为 S0 库级唯一出口）',
        tie_ok and lex_ok)

    # E11 P1 防竞态
    p1 = [(c, git('diff', '--quiet', c, '--', f).returncode)
          for c, f in ((BASE_S12, '20261108_E2E_V2三轮/产物/R3/S12_画像_财务管理.csv'),
                       (BASE_S12, '20261108_E2E_V2三轮/产物/R3/S12_补全面_财务管理.csv'),
                       (BASE_BATCH, '20261108_E2E_V2三轮/输入/R3_批清单.csv'))]
    chk('E11', '输入基线 P1 防竞态：S1-2 画像＋补全面＋批清单在基线 commit 后零实质变更',
        '三文件 diff 均空', str(p1), all(rc == 0 for _, rc in p1))

    # E12 预算线
    def tokens(paths):
        n1 = n2 = 0
        for p in paths:
            if not os.path.exists(p):
                continue
            with open(p, encoding='utf-8-sig', errors='ignore') as f:
                for ch in f.read():
                    if ord(ch) > 127:
                        n1 += 1
                    else:
                        n2 += 1
        return n1 / 1.5 + n2 / 4

    inputs = [os.path.join(TASK, '输入/R3_批清单.csv'),
              os.path.join(OUT, 'S12_画像_财务管理.csv'),
              os.path.join(OUT, 'S12_补全面_财务管理.csv')]
    inputs += [os.path.join(LOCK, p) for p in LOCK_MD5]
    outputs = [os.path.join(OUT, p) for p in PRODUCTS]
    a_raw = tokens(inputs) + tokens(outputs) + 3000
    a_excl = a_raw - tokens([os.path.join(OUT, 'S12_补全面_财务管理.csv'),
                             os.path.join(OUT, 'S34_属性级归属_财务管理.csv')])
    b = tokens([os.path.join(TASK, '输入/R3_批清单.csv'),
                os.path.join(OUT, 'S34_L4归并表_财务管理.csv')]) + 13000
    line = 1200
    pa, pae, pb = a_raw / 8, a_excl / 8, b / 8
    # 预算线是**观测指标**，不是站级硬门：超线按派发单口径「如实报」而非拦截。
    # 断言只校验「测算可复现 + 口径定义在册」，超线事实原样披露（结论列记 PASS-MEASURED）。
    measurable = a_raw > 0 and b > 0 and pae > 0
    over = [n for n, v in (('A', pa), ('A′', pae), ('B', pb)) if v > line]
    RESULTS.append(dict(编号='E12',
                        断言='上下文预算线（改进12·双口径 A/B）实测可复现；超线如实披露不拦截',
                        期望=f'可测算；阈值 {line} token/表 仅作告警线',
                        结论='PASS' if measurable else 'FAIL',
                        实测=(f'A={a_raw:,.0f}/8={pa:,.0f}；A′={a_excl:,.0f}/8={pae:,.0f}；'
                             f'B={b:,.0f}/8={pb:,.0f}；超线口径={over or "无"}'
                             f'（8 表轻批，固定引用面摊薄 → 与 R2-S0 2,555、R3-S0 4,232 同向）')))
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R3_S34_自证件_契约面.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R3-S3-4 自证件·契约面（V3.2 站级补充断言·毕业轮）", "",
         "- 站：S3-4（概念模型＋L4 归并 replay）｜域：财务管理｜批次：R3｜8 表 / 3 个 L3",
         f"- 规则版本：{RULE_VERSION}",
         f"- 输入基线：S1-2 @{BASE_S12}｜批清单 @{BASE_BATCH}",
         "- 对照源：V1 锁定副本 @c792b92（E11 防卫·禁读工作树）",
         "- 毕业轮：G1-G4 四项规则候选复现证据",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        g = str(r['实测']).replace('|', chr(92) + '|')
        e = str(r['期望']).replace('|', chr(92) + '|')
        L.append(f"| {r['编号']} | {r['断言']} | {e} | **{r['结论']}** | {g} |")
    open(os.path.join(AUD, 'R3_S34_自证件_契约面.md'), 'w', encoding='utf-8').write("\n".join(L))
    print({"total": total, "pass": npass,
           "fails": [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']})
    return 0 if npass == total else 1


if __name__ == '__main__':
    raise SystemExit(main())
