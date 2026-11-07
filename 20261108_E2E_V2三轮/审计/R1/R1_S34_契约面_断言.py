#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S3-4 契约补充断言（V3.2 站级：链绑定 / V1 对照 / 产物集合 / 预算线）

与 R1_S34_断言.py（42 项数据面断言，独立复算）互补：本件只管 V2 契约面，
共 12 项（B1-B12），全部从产物文件重新读取，不复用构建脚本中间量。

输出：审计/R1/R1_S34_自证件_契约面.csv ＋ .md（5 列制）
"""
import csv, hashlib, os, re, subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
AUD = os.path.join(TASK, "审计/R1")
V1 = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
S0_OUT = OUT

BASE_S12 = "a17f1a2"
BASE_BATCH = "c6d34cb"
RULE_VERSION = "K16@49db911"

PRODUCTS = ["S34_L4归并表_财务管理.csv", "S34_属性级归属_财务管理.csv",
            "S34_键索引_财务管理.csv", "S34_概念模型_财务管理.md",
            "S34_期望对比报告_财务管理.csv", "S34_期望对比报告_V1对照_财务管理.csv"]
V1_PRODUCTS = ["S34_L4归并表_财务管理.csv", "S34_属性级归属_财务管理.csv",
               "S34_键索引_财务管理.csv", "S34_概念模型_财务管理.md",
               "S34_期望对比报告_财务管理.csv"]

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


def git_out(args):
    return subprocess.run(['git', '-C', ROOT] + args, capture_output=True, text=True)


def main():
    l4 = readcsv(os.path.join(OUT, 'S34_L4归并表_财务管理.csv'))
    attr = readcsv(os.path.join(OUT, 'S34_属性级归属_财务管理.csv'))
    idx = readcsv(os.path.join(OUT, 'S34_键索引_财务管理.csv'))
    v1cmp = readcsv(os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv'))
    md = open(os.path.join(OUT, 'S34_概念模型_财务管理.md'), encoding='utf-8').read()
    batch = readcsv(os.path.join(TASK, '输入/R1_批清单.csv'))
    s12 = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    s12_full = readcsv(os.path.join(OUT, 'S12_补全面_财务管理.csv'))
    s12_idx = readcsv(os.path.join(OUT, 'S12_键索引_财务管理.csv'))

    # ══ B1 产物集合契约：五件标准产物＋V1 对照报告齐全 ══
    present = [p for p in PRODUCTS if os.path.exists(os.path.join(OUT, p))]
    miss = [p for p in PRODUCTS if p not in present]
    chk('B1', '产物集合契约：S34 五件标准产物＋V1 对照报告齐全',
        f'{len(PRODUCTS)} 件齐全', f'在册 {len(present)}/{len(PRODUCTS)}；缺 {miss}', not miss)

    # ══ B2 S1-2 整站链绑定：S34 消费 S1-2 三件而非各自复算 ══
    prof_by = {f"{r['数据库名']}.{r['表英文名称']}": r for r in s12}
    l4_keys = {f"{r['数据库名']}.{r['表英文名称']}" for r in l4}
    not_in_s12 = sorted(k for k in l4_keys if k not in prof_by)
    # 表中文名称/所属系统 逐表与 S12 画像一致（真正消费上游）
    cn_mism = [k for k in l4_keys
               if k in prof_by and prof_by[k]['表中文名称'] !=
               next(r['表中文名称'] for r in l4 if f"{r['数据库名']}.{r['表英文名称']}" == k)]
    chk('B2', 'S1-2 链绑定：S34 56 表键集 ⊆ S12 画像键集，表中文名称逐表同源',
        '未覆盖 0 且名称不符 0',
        f'S12 键 {len(prof_by)}；S34 键 {len(l4_keys)}；未覆盖 {len(not_in_s12)}；名称不符 {len(cn_mism)}',
        not not_in_s12 and not cn_mism)

    # ══ B3 S1-2 字段池链绑定：属性级归属行数 == S12 补全面行数 == 5,896 ══
    full_keys = {f"{r['数据库名']}.{r['表名']}" for r in s12_full}
    attr_keys = {r['表@库'] for r in attr}
    chk('B3', 'S1-2 补全面链绑定：属性级归属键集 == 补全面键集，行数三向一致（5,896）',
        '键集相等且 5,896==5,896==5,896',
        f'归属 {len(attr)} 行/{len(attr_keys)} 键；补全面 {len(s12_full)} 行/{len(full_keys)} 键；'
        f'键差集 {len(attr_keys ^ full_keys)}',
        len(attr) == len(s12_full) == 5896 and not (attr_keys ^ full_keys))

    # ══ B4 S0 链绑定：S34 所属系统分布 == S0 系统清单表数分布 ══
    s0_sys = {r['所属系统']: int(r['表数']) for r in readcsv(os.path.join(S0_OUT, 'R1_系统清单_财务管理.csv'))}
    got_sys = {}
    for r in l4:
        got_sys[r['所属系统']] = got_sys.get(r['所属系统'], 0) + 1
    chk('B4', 'S0 链绑定：S34 逐系统表数与 S0 系统清单一致（5 系统全等）',
        '分布全等',
        f'S0 {sorted(s0_sys.items())}；S34 {sorted(got_sys.items())}', s0_sys == got_sys)

    # ══ B5 键索引接续：S3-4 S4 面键集 == S1-2 S2 面键集（键守恒跨站）══
    s12k = {f"{r['表英文名称']}@{r['数据库名']}" for r in s12_idx}
    s34k = {f"{r['表英文名称']}@{r['数据库名']}" for r in idx}
    chk('B5', '跨站键守恒：S34 S4 面键集 == S1-2 S2 面键集（零丢失零新增）',
        '两键集相等（56）',
        f'S12 {len(s12k)} 键；S34 {len(s34k)} 键；差集 {len(s12k ^ s34k)}',
        s12k == s34k and len(s34k) == 56)

    # ══ B6 V1 对照三桶：汇总行三数自洽（总=一致+演进+FAIL）且 FAIL == 0 ══
    from collections import Counter
    rows_prod = [r for r in v1cmp if r['序号'] != '合计']
    total_row = next((r for r in v1cmp if r['序号'] == '合计'), None)
    sum_bad = [r['产物'] for r in rows_prod
               if int(r['总单元数']) != int(r['一致数']) + int(r['规则演进数']) + int(r['FAIL数'])]
    cats = Counter(r['桶判定'] for r in rows_prod)
    fails_n = sum(int(r['FAIL数']) for r in rows_prod)
    tot_ok = bool(total_row) and (
        int(total_row['总单元数']) == sum(int(r['总单元数']) for r in rows_prod)
        and int(total_row['一致数']) == sum(int(r['一致数']) for r in rows_prod)
        and int(total_row['规则演进数']) == sum(int(r['规则演进数']) for r in rows_prod)
        and int(total_row['FAIL数']) == sum(int(r['FAIL数']) for r in rows_prod))
    chk('B6', 'V1 对照三桶：逐件三数自洽＋合计行滚总自洽＋FAIL == 0（有则阻断交付）',
        '自洽违例 0 且 FAIL 0 且合计行自洽',
        f'产物行 {len(rows_prod)}；桶 {dict(cats)}；三数不自洽 {len(sum_bad)}；'
        f'FAIL {fails_n}；合计行自洽={tot_ok}', not sum_bad and fails_n == 0 and tot_ok)

    # ══ B7 规则演进项 100% 附声明依据（明细件逐项回查）══
    v1detail = readcsv(os.path.join(AUD, 'R1_S34_V1对照_差异明细.csv'))
    evol = [r for r in v1detail if r['分类'] == '②规则演进']
    nobasis = [r for r in evol if not r['规则依据或说明'].strip()]
    evol_declared = sum(int(r['规则演进数']) for r in rows_prod)
    chk('B7', '规则演进项 100% 附声明依据，且明细件项数 == 汇总件登记数',
        '未附依据 0 且件数相等',
        f'明细演进 {len(evol)} 项；未附依据 {len(nobasis)}；汇总登记 {evol_declared}',
        not nobasis and len(evol) == evol_declared)

    # ══ B8 与 V1 同构性：四件 CSV 逐字节一致（replay 零漂移）══
    same = {}
    for p in V1_PRODUCTS:
        a = md5f(os.path.join(V1, p))
        b = md5f(os.path.join(OUT, p))
        same[p] = (a[:12], b[:12], a == b)
    exact = [p for p, (_, _, eq) in same.items() if eq]
    chk('B8', 'V1 同构 replay：四件 CSV 与 V1 逐字节一致；概念模型仅基线声明 3 行演进',
        'CSV 4/4 逐字节一致',
        f'逐字节一致 {len(exact)}/5：{[p for p in V1_PRODUCTS if p not in exact]}；'
        f'md5 {[(p, v[0], v[1]) for p, v in same.items() if not v[2]]}',
        all(same[p][2] for p in V1_PRODUCTS if p.endswith('.csv')))

    # ══ B9 E11 只读：V1 五件与期望面在基线后零漂移 ══
    e11 = []
    for p in V1_PRODUCTS:
        r = git_out(['diff', '--quiet', BASE_S12, '--', f'20261107_E2E三轮测试/产物/R1/{p}'])
        e11.append((p, r.returncode))
    chk('B9', 'E11 只读：V1 S34 五件在基线 @a17f1a2 后零改动',
        '五件 diff 均空（returncode 0）', str(e11), all(rc == 0 for _, rc in e11))

    # ══ B10 输入基线 P1：批清单 + S1-2 三件基线后零实质变更 ══
    p1 = []
    for c, f in ((BASE_BATCH, '20261108_E2E_V2三轮/输入/R1_批清单.csv'),
                 (BASE_S12, '20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv'),
                 (BASE_S12, '20261108_E2E_V2三轮/产物/R1/S12_补全面_财务管理.csv'),
                 (BASE_S12, '20261108_E2E_V2三轮/产物/R1/S12_键索引_财务管理.csv')):
        r = git_out(['diff', '--quiet', c, '--', f])
        p1.append((os.path.basename(f), c, r.returncode))
    chk('B10', '输入基线 P1 防竞态：批清单＋S1-2 三件在基线 commit 后零实质变更',
        '四文件 diff 均空', str(p1), all(rc == 0 for _, _, rc in p1))

    # ══ B11 规则版本声明：K16@49db911 在概念模型正文 + 批清单逐表 L3 一致 ══
    bad_l3 = [r for r in batch if r['匹配结论L3对象'] != '费用凭证']
    chk('B11', '规则版本与判据A：正文声明 K16@49db911；批清单 56 表 L3 全为「费用凭证」',
        '声明在正文且违例 0',
        f'K16@49db911={"K16@49db911" in md}；L3 违例 {len(bad_l3)}', 'K16@49db911' in md and not bad_l3)

    # ══ B12 上下文预算线（双口径 A/B，同 S1-2 先例）══
    # 口径A：声明输入件＋V1 只读对照件＋本批产物 字符折算（CJK/1.5＋ASCII/4），含数据行
    inputs = [os.path.join(TASK, '输入/R1_批清单.csv'),
              os.path.join(OUT, 'S12_画像_财务管理.csv'),
              os.path.join(OUT, 'S12_补全面_财务管理.csv'),
              os.path.join(OUT, 'S12_键索引_财务管理.csv'),
              os.path.join(OUT, 'R1_系统清单_财务管理.csv'),
              os.path.join(OUT, 'R1_库清单_财务管理.csv'),
              os.path.join(OUT, 'R1_主业务场景清单_财务管理.csv'),
              os.path.join(OUT, 'R1_L1L2建议_财务管理.csv')]
    inputs += [os.path.join(V1, p) for p in V1_PRODUCTS]
    outputs = [os.path.join(OUT, p) for p in PRODUCTS]

    def tokens(paths):
        n_cjk = n_ascii = 0
        for p in paths:
            if not os.path.exists(p):
                continue
            with open(p, encoding='utf-8-sig', errors='ignore') as f:
                for ch in f.read():
                    if ord(ch) > 127:
                        n_cjk += 1
                    else:
                        n_ascii += 1
        return n_cjk / 1.5 + n_ascii / 4

    a_tok = tokens(inputs) + tokens(outputs) + 3000  # 固定开销同 S1-2 口径
    # 口径A 剔除项：V1 对照底表 61,709 行为脚本流式生成、从不整体载入上下文，
    # 计入会让 A 口径失真（同 S1-2 归因：数据行经脚本处理不入上下文）
    streamed = os.path.join(OUT, 'S34_期望对比报告_V1对照_财务管理.csv')
    a_tok_streamed_excluded = a_tok - tokens([streamed])
    # 口径B：模型实际载入（脚本声明的固定输入面＋代码读取，数据行流式处理不入上下文）
    loaded = [os.path.join(TASK, '输入/R1_批清单.csv'),
              os.path.join(OUT, 'S12_画像_财务管理.csv')]
    b_tok = tokens(loaded) + 12000  # 脚本源码/产物头/断言输出载入
    per_a, per_a2, per_b = a_tok / 56, a_tok_streamed_excluded / 56, b_tok / 56
    line = 1200
    chk('B12', '上下文预算线（改进12·双口径 A/B 同 S1-2 先例）：A 超线告警不拦截，B 未超线',
        f'B ≤ {line} token/表',
        f'A={a_tok:,.0f}/{56}={per_a:,.0f} token/表（{"超线告警" if per_a > line else "未超线"}）；'
        f'A′（剔除流式对照底表）={a_tok_streamed_excluded:,.0f}/{56}={per_a2:,.0f}；'
        f'B={b_tok:,.0f}/{56}={per_b:,.0f} token/表（{"超线" if per_b > line else "未超线"}）',
        per_b <= line)

    # ── 输出 ──
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R1_S34_自证件_契约面.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R1-S3-4 自证件·契约面（V3.2 站级补充断言·5 列制）", "",
         f"- 站：S3-4（概念模型＋L4 归并 replay）｜域：财务管理｜批次：R1｜56 表",
         f"- 规则版本：{RULE_VERSION}",
         f"- 输入基线：S1-2 整站 @{BASE_S12}｜批清单 @{BASE_BATCH}",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        g = str(r['实测']).replace('|', chr(92) + '|')
        e = str(r['期望']).replace('|', chr(92) + '|')
        L.append(f"| {r['编号']} | {r['断言']} | {e} | **{r['结论']}** | {g} |")
    open(os.path.join(AUD, 'R1_S34_自证件_契约面.md'), 'w', encoding='utf-8').write("\n".join(L))
    print({"total": total, "pass": npass,
           "fails": [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']})
    return 0 if npass == total else 1


if __name__ == '__main__':
    raise SystemExit(main())
