#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2 S3/S4 契约面断言（12 项·V3.2 站级）

与 R2_S34_断言.py（45 项数据面）互补。本件只管 V3.2 契约面：
链绑定 / V1 对照五桶 / E11 锁定副本 / 批范围 / 产物集合 / 预算线。

输出：审计/R2/R2_S34_自证件_契约面.csv ＋ .md
"""
import csv, hashlib, os, re, subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R2")
AUD = os.path.join(TASK, "审计/R2")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R2")

BASE_S12, BASE_BATCH = "4427049", "c6d34cb"
RULE_VERSION = "K16@49db911"
LOCK_MD5 = {
    "S34_L4归并表_财务管理.csv": "218f22fe257d0bd658c6e03ca702249f",
    "S34_属性级归属_财务管理.csv": "65c8bb15c432c377f10a812bfa5ad231",
    "S34_键索引_财务管理.csv": "b0b660d4bbe826e9b02c52a8f4fe24d1",
    "S34_概念模型_财务管理.md": "0fe5fcc191005865011b174738f2e77d",
}
PRODUCTS = ["S34_L4归并表_财务管理.csv", "S34_属性级归属_财务管理.csv",
            "S34_键索引_财务管理.csv", "S34_概念模型_财务管理.md",
            "S34_期望对比报告_财务管理.csv", "S34_期望对比报告_V1对照_财务管理.csv"]
OUT_OF_BATCH = {"finance_db.tbl_fin_domestic_property",
                "finance_db.tbl_fin_domestic_property_his",
                "finance_db.tbl_wms_rejection_quality_inspection"}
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
    v1c = readcsv(os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv'))
    s12 = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    batch = [{k.lstrip('﻿'): v for k, v in r.items()}
             for r in readcsv(os.path.join(TASK, '输入/R2_批清单.csv'))]

    k = lambda r: f"{r['数据库名']}.{r['表英文名称']}"

    # C1 产物集合
    miss = [p for p in PRODUCTS if not os.path.exists(os.path.join(OUT, p))]
    chk('C1', '产物集合契约：R2-S34 五件标准产物＋V1 对照报告齐全',
        f'{len(PRODUCTS)} 件齐全', f'缺 {miss}', not miss)

    # C2 S1-2 链绑定
    s12k, l4k, bk = {k(r) for r in s12}, {k(r) for r in l4}, {k(r) for r in batch}
    chk('C2', 'S1-2 链绑定：S34 键集 == S12 画像键集 == 批清单键集（15 表，零漂移）',
        '三集合全等且 15',
        f'S12 {len(s12k)}／S34 {len(l4k)}／批 {len(bk)}；差集 {len(s12k ^ bk) + len(l4k ^ s12k)}',
        s12k == l4k == bk and len(bk) == 15)

    # C3 判据A：每表归属 L3 == 批清单 L3（多对象站的关键不变量）
    b3 = {k(r): r['匹配结论L3对象'] for r in batch}
    bad_a = [k(r) for r in l4 if r['归属L3'] != b3.get(k(r))]
    objs = {r['归属L3'] for r in l4}
    chk('C3', '判据A 硬门槛：S34 逐表归属L3 == 批清单匹配结论L3（多对象站，跨 3 个 L3）',
        '违例 0 且 L3 数 3',
        f'违例 {len(bad_a)}；L3 集合 {sorted(objs)}', not bad_a and len(objs) == 3)

    # C4 属性级归属行数 == 批清单字段数合计
    exp_fields = sum(int(r['字段数']) for r in batch)
    chk('C4', '属性级归属覆盖：明细行数 == 批清单字段数合计（15 表全部字段行，零未归属）',
        f'{exp_fields} 行全归属',
        f'明细 {len(attr)} 行；批清单字段合计 {exp_fields}；未归属 '
        f'{sum(1 for a in attr if not a["归属L4"].strip())}',
        len(attr) == exp_fields and all(a['归属L4'].strip() for a in attr))

    # C5 V1 对照五桶自洽 + FAIL 0
    prod = [r for r in v1c if r['序号'] != '合计']
    tot = next((r for r in v1c if r['序号'] == '合计'), None)
    cols = ('总单元数', '一致数', '规则演进数', 'FAIL数', '批外行数', '批范围delta数')
    sum_bad = [r['产物'] for r in prod
               if int(r['总单元数']) != sum(int(r[c]) for c in cols[1:])]
    tot_ok = bool(tot) and all(int(tot[c]) == sum(int(r[c]) for r in prod) for c in cols)
    fails_n = sum(int(r['FAIL数']) for r in prod)
    chk('C5', 'V1 对照五桶：逐件五数自洽＋合计滚总自洽＋FAIL == 0',
        '自洽违例 0 且 FAIL 0 且合计行自洽',
        f'产物行 {len(prod)}；不自洽 {len(sum_bad)}；FAIL {fails_n}；合计自洽={tot_ok}',
        not sum_bad and fails_n == 0 and tot_ok)

    # C6 对照源合规：读锁定副本 + md5 与清单一致 + 不引工作树
    md5_bad = {n: md5f(os.path.join(LOCK, n)) for n, h in LOCK_MD5.items()
               if md5f(os.path.join(LOCK, n)) != h}
    src = open(os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv'),
               encoding='utf-8-sig').read()
    chk('C6', 'E11 对照源合规：V1 对照读锁定副本（@c792b92）且四件 md5 == 清单登记，禁读工作树',
        'md5 全等 且 引用锁定副本 且 不引 V1 工作树',
        f'md5 不符 {len(md5_bad)}；引锁副本={"输入/V1锁定对照/R2" in src}；'
        f'引工作树={"20261107_E2E三轮测试/产物" in src}',
        not md5_bad and '输入/V1锁定对照/R2' in src and '20261107_E2E三轮测试/产物' not in src)

    # C7 批范围口径：V2 15 表；批外 3 表不在产物内，V1 对照件如实登记批外行
    in_prod = {k(r) for r in l4}
    leaked = OUT_OF_BATCH & in_prod
    ob = sum(int(r['批外行数']) for r in prod)
    chk('C7', '批范围口径：V2 R2 = 15 表，V1 补样 3 表不得出现在产物内；V1 对照件登记批外行',
        '批外表混入 0 且 批外行数 > 0（如实登记）',
        f'混入 {sorted(leaked)}；批外行数 {ob}', not leaked and ob > 0)

    # C8 键索引口径
    ids, faces = {r['id'] for r in idx}, {r['面'] for r in idx}
    chk('C8', '键索引口径：id=S4@财务管理@R2、面仅 S4、15 行',
        'id 唯一且 15 行',
        f'id {sorted(ids)}；面 {sorted(faces)}；行 {len(idx)}',
        ids == {'S4@财务管理@R2'} and faces == {'S4'} and len(idx) == 15)

    # C9 内容角色/降级类合法（R-N3 首例清单内）
    LEGAL = {'主表', '明细', '核对/检验表', '调整数据表', '附表', '预留', '底稿'}
    illegal = sorted({r['R-N3归类'] for r in l4} - LEGAL)
    chk('C9', 'R-N3 归类合法：全部行归类 ∈ 条文首例清单（主表/明细/核对检验/调整/附表/预留/底稿）',
        '非法归类 0', f'非法 {illegal}；实测集合 {sorted({r["R-N3归类"] for r in l4})}', not illegal)

    # C10 输入基线 P1 防竞态
    p1 = [(c, git('diff', '--quiet', c, '--', f).returncode)
          for c, f in ((BASE_S12, '20261108_E2E_V2三轮/产物/R2/S12_画像_财务管理.csv'),
                       (BASE_S12, '20261108_E2E_V2三轮/产物/R2/S12_补全面_财务管理.csv'),
                       (BASE_BATCH, '20261108_E2E_V2三轮/输入/R2_批清单.csv'))]
    chk('C10', '输入基线 P1 防竞态：S1-2 画像＋补全面＋批清单在基线 commit 后零实质变更',
        '三文件 diff 均空', str(p1), all(rc == 0 for _, rc in p1))

    # C11 规则演进/批范围delta 项 100% 附依据
    det = readcsv(os.path.join(AUD, 'R2_S34_V1对照_差异明细.csv'))
    nob = [r for r in det if r['分类'] in ('②规则演进', '批范围delta', '批外行')
           and not r['规则依据或说明'].strip()]
    chk('C11', '差异项 100% 附归因依据（规则演进/批范围delta/批外行 三类均不得无据）',
        '无据 0', f'差异 {len(det)} 项；无据 {len(nob)}', not nob)

    # C12 预算线双口径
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

    inputs = [os.path.join(TASK, '输入/R2_批清单.csv'),
              os.path.join(OUT, 'S12_画像_财务管理.csv'),
              os.path.join(OUT, 'S12_补全面_财务管理.csv')]
    inputs += [os.path.join(LOCK, p) for p in LOCK_MD5]
    outputs = [os.path.join(OUT, p) for p in PRODUCTS]
    a_raw = tokens(inputs) + tokens(outputs) + 3000
    a_excl = a_raw - tokens([os.path.join(OUT, 'S12_补全面_财务管理.csv'),
                             os.path.join(OUT, 'S34_属性级归属_财务管理.csv')])
    b = tokens([os.path.join(TASK, '输入/R2_批清单.csv'),
                os.path.join(OUT, 'S34_L4归并表_财务管理.csv')]) + 13000
    line = 1200
    pa, pae, pb = a_raw / 15, a_excl / 15, b / 15
    chk('C12', '上下文预算线（改进12·双口径 A/B）：A 超线告警不拦截；A′ 与 B 作为实际载入参照',
        f'B ≤ {line} token/表',
        f'A={a_raw:,.0f}/15={pa:,.0f}；A′={a_excl:,.0f}/15={pae:,.0f}；B={b:,.0f}/15={pb:,.0f}'
        f'（{"超线" if pb > line else "未超线"}）', pb <= line)

    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R2_S34_自证件_契约面.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R2-S3-4 自证件·契约面（V3.2 站级补充断言）", "",
         "- 站：S3-4（概念模型＋L4 归并 replay）｜域：财务管理｜批次：R2｜15 表 / 3 个 L3",
         f"- 规则版本：{RULE_VERSION}",
         f"- 输入基线：S1-2 @{BASE_S12}｜批清单 @{BASE_BATCH}",
         "- 对照源：V1 锁定副本 @c792b92（E11 防卫·禁读工作树）",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        g = str(r['实测']).replace('|', chr(92) + '|')
        e = str(r['期望']).replace('|', chr(92) + '|')
        L.append(f"| {r['编号']} | {r['断言']} | {e} | **{r['结论']}** | {g} |")
    open(os.path.join(AUD, 'R2_S34_自证件_契约面.md'), 'w', encoding='utf-8').write("\n".join(L))
    print({"total": total, "pass": npass,
           "fails": [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']})
    return 0 if npass == total else 1


if __name__ == '__main__':
    raise SystemExit(main())
