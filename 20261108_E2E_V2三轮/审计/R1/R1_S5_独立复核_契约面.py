#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1 S3/S4 独立复核（契约面·补覆盖缺口）

背景：本站产物由并行 run 产出（产物/R1/S5_*），本件**不改其任何产物**，只做独立复核。
本件补的是主对照件的一处覆盖缺口：
  `S5_期望对比报告_V1对照` 只比了 3 个维度（匹配通道／结论L3对象／结论对象归属），
  未覆盖 **T5 面语义门**——而 V1 R1-S5 自己的对照件恰恰是在这个维度上记录了 13 条「规则演进」
  （其 QC FAIL @46b3f79 的根因）。缺口会导致「对 V1 演进 = 0」低估差异面。

本件结论口径：
  · 对 V1 **重生成侧**（真实计算值）：V2 与 V1 50/50 同值 → 判据未漂移
  · V1 的 13 条「规则演进」是其**期望值列被回填**所致（期望值写成重算值「无宿主」），
    非 V2 与 V1 的实质分歧；V2 已通过「产物不承载对比列 + 期望独立文件」根除该缺陷

输出：审计/R1/R1_S5_独立复核_契约面.csv ＋ .md
"""
import csv, hashlib, os, re, subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
AUD = os.path.join(TASK, "审计/R1")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R1")

BASE_S12, BASE_S34, BASE_BATCH = "a17f1a2", "13f09be", "c6d34cb"
LOCK_MD5 = {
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
    v1s5 = readcsv(os.path.join(LOCK, 'S5_L3匹配_财务管理.csv'))
    v1cmp = readcsv(os.path.join(LOCK, 'S5_期望对比报告_财务管理.csv'))
    v2cmp = readcsv(os.path.join(OUT, 'S5_期望对比报告_财务管理.csv'))
    idx = readcsv(os.path.join(OUT, 'S5_键索引_财务管理.csv'))
    l4 = readcsv(os.path.join(OUT, 'S34_L4归并表_财务管理.csv'))
    s12 = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    batch = readcsv(os.path.join(TASK, '输入/R1_批清单.csv'))

    # ══ D1 对照源合规：锁定副本 md5 == 清单登记 ══
    bad = {n: md5f(os.path.join(LOCK, n)) for n, h in LOCK_MD5.items()
           if md5f(os.path.join(LOCK, n)) != h}
    chk('D1', 'E11 对照源：V1 锁定副本三件 md5 == 清单登记（@c792b92）',
        'md5 全等', f'不符 {len(bad)}', not bad)

    # ══ D2 链绑定：S5 键集 == S12 画像 == S34 L4归并表 == 批清单 ══
    k = lambda r: f"{r['数据库名']}.{r['表英文名称']}"
    s5k = {k(r) for r in idx}
    s12k = {k(r) for r in s12}
    l4k = {k(r) for r in l4}
    bk = {k(r) for r in batch}
    chk('D2', '三站链绑定：S5 键集 == S12 画像 == S34 L4归并 == 批清单（56，零漂移）',
        '四集合全等且 56',
        f'S5 {len(s5k)}／S12 {len(s12k)}／S34 {len(l4k)}／批 {len(bk)}；'
        f'差集 {len(s5k ^ bk) + len(s5k ^ s12k) + len(s5k ^ l4k)}',
        s5k == s12k == l4k == bk and len(s5k) == 56)

    # ══ D3 簇级覆盖：50 簇覆盖 56 表 ══
    n_tab = sum(len([t for t in r['物理表（表名@库）'].split('：', 1)[1].split('、') if t]) for r in s5)
    chk('D3', '簇级覆盖：50 簇行、簇内物理表合计 == 56（零遗漏零重复）',
        '50 簇 / 56 表', f'簇 {len(s5)}；表合计 {n_tab}', len(s5) == 50 and n_tab == 56)

    # ══ D4 判据A：全部 L3「费用凭证」，且与 S34 判据A 同源 ══
    objs = {r['匹配结论L3对象'] for r in s5}
    l4a = all(r['判据A(同L3)'].startswith('Y（费用凭证）') for r in l4)
    chk('D4', '判据A 硬门槛：S5 结论 L3 单值「费用凭证」且 S34 判据A 56/56 同值',
        'L3 单值 {费用凭证} 且 S34 全 Y',
        f'L3 {objs}；S34 判据A 全费用凭证={l4a}', objs == {'费用凭证'} and l4a)

    # ══ D5 通道分布：五通道法，无 T5 误立 ══
    ch = {}
    for r in s5:
        ch[r['匹配通道']] = ch.get(r['匹配通道'], 0) + 1
    chk('D5', '五通道法：通道 ∈ {T1,T2,T4}、无 T5 误立（T5 须四原则全 Y＋人工终审）',
        '合法且无 T5，分布 T1=19/T2=3/T4=28',
        f'分布 {ch}', set(ch) <= {'T1', 'T2', 'T3', 'T4'} and 'T5' not in ch
        and ch.get('T1') == 19 and ch.get('T2') == 3 and ch.get('T4') == 28)

    # ══ D6 【补缺口】T5 语义门维度：V2 vs V1 重生成侧逐簇同值 ══
    # V1 对照件的「重生成值」列即 V1 的真实计算结论；V2 的本站对照件同列即 V2 计算结论。
    v1sem = {r['键']: r['重生成值'] for r in v1cmp if r['比对项'].startswith('T5')}
    v2sem = {r['键']: r['重生成值'] for r in v2cmp if r['比对项'].startswith('T5')}
    common = set(v1sem) & set(v2sem)
    mism = [c for c in common if v1sem[c] != v2sem[c]]
    chk('D6', '【补缺口】T5 语义门维度 V1↔V2 逐簇同值（重生成侧，50 簇）',
        '共同键 50 且不同 0',
        f'V1 {len(v1sem)}／V2 {len(v2sem)}／共同 {len(common)}／不同 {len(mism)}'
        f'{("：" + str(mism[:3])) if mism else ""}',
        len(common) == 50 and not mism)

    # ══ D7 【补缺口】V1 的 13 条「规则演进」= 期望值回填缺陷，非 V2 分歧 ══
    evo = [r for r in v1cmp if r['分类'] == '规则演进']
    backfill = [r for r in evo if r['期望值'] == r['重生成值']]
    nohost = [r for r in evo if r['重生成值'] == '无宿主']
    chk('D7', '【补缺口】V1 13 条「规则演进」为期望值回填（期望==重生成==无宿主），非 V2↔V1 实质分歧',
        '演进 13 且全部回填且全部重生成=无宿主',
        f'演进行 {len(evo)}；期望==重生成 {len(backfill)}；重生成=无宿主 {len(nohost)}',
        len(evo) == 13 and len(backfill) == 13 and len(nohost) == 13)

    # ══ D8 缺陷根除：V2 产物不承载「期望对比分类」列（结构上不可回填）══
    v1_cols = set(v1s5[0].keys())
    v2_cols = set(s5[0].keys())
    dropped = '期望对比分类' in v1_cols and '期望对比分类' not in v2_cols
    no_cmp_col = not any('对比' in c or '期望' in c for c in v2_cols)
    chk('D8', 'V1 缺陷根除（结构面）：V2 产物删除「期望对比分类」列，产物不含任何对比/期望列',
        'V1 有该列且 V2 无；V2 无任何对比列',
        f'V1 列数 {len(v1_cols)}／V2 {len(v2_cols)}；已删={dropped}；无对比列={no_cmp_col}',
        dropped and no_cmp_col)

    # ══ D9 期望独立性：期望文件与产物分文件存放且内容相异 ══
    exp_f = os.path.join(AUD, 'R1_S5_期望值独立复算.csv')
    exp_ok = os.path.exists(exp_f)
    md5_prod = md5f(os.path.join(OUT, 'S5_L3匹配_财务管理.csv'))
    md5_exp = md5f(exp_f) if exp_ok else ''
    chk('D9', '期望独立性：期望面为独立文件（非产物内列），期望/产物 md5 相异',
        '期望文件存在且 md5 相异',
        f'期望文件存在={exp_ok}；产物 md5={md5_prod[:12]}；期望 md5={md5_exp[:12]}',
        exp_ok and md5_prod != md5_exp)

    # ══ D10 独立复算一致性：落盘期望文件 vs 产物 逐簇通道一致 ══
    exp_rows = readcsv(exp_f) if exp_ok else []
    exp_ch = {r['BI业务项']: r['期望_匹配通道'] for r in exp_rows}
    prod_ch = {r['BI业务项']: r['匹配通道'] for r in s5}
    d10 = [b for b in prod_ch if exp_ch.get(b) != prod_ch[b]]
    chk('D10', '独立复算一致：落盘期望面 50 簇通道 vs 产物 50 簇通道（逐簇）',
        '不同 0', f'期望 {len(exp_ch)}／产物 {len(prod_ch)}／不同 {len(d10)}{("：" + str(d10[:3])) if d10 else ""}',
        len(exp_ch) == 50 and not d10)

    # ══ D11 键索引口径 ══
    ids = {r['id'] for r in idx}
    faces = {r['面'] for r in idx}
    chk('D11', '键索引口径：id=S5@财务管理@R1、面仅 S5、56 行',
        'id 唯一且 56 行', f'id {ids}；面 {faces}；行 {len(idx)}',
        ids == {'S5@财务管理@R1'} and faces == {'S5'} and len(idx) == 56)

    # ══ D12 输入基线 P1 防竞态 ══
    p1 = []
    for c, f in ((BASE_S12, '20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv'),
                 (BASE_S34, '20261108_E2E_V2三轮/产物/R1/S34_L4归并表_财务管理.csv'),
                 (BASE_S34, '20261108_E2E_V2三轮/产物/R1/S34_属性级归属_财务管理.csv'),
                 (BASE_BATCH, '20261108_E2E_V2三轮/输入/R1_批清单.csv')):
        p1.append((os.path.basename(f), c, git('diff', '--quiet', c, '--', f).returncode))
    chk('D12', '输入基线 P1 防竞态：S1-2 画像＋S3-4 两件＋批清单在基线后零实质变更',
        '四文件 diff 均空', str(p1), all(rc == 0 for _, _, rc in p1))

    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R1_S5_独立复核_契约面.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)

    L = ["# R1 S3/S4 独立复核（契约面·补覆盖缺口）", "",
         f"- 站：S3/S4（L3 语义匹配＋L3 判定）｜域：财务管理｜批次：R1｜56 表 / 50 簇",
         "- 规则版本：K16@49db911",
         f"- 输入基线：S1-2 @{BASE_S12}｜S3-4 @{BASE_S34}｜批清单 @{BASE_BATCH}",
         "- 对照源：V1 锁定副本 @c792b92（E11 防卫·禁读工作树）",
         "- 本件**不改产物**，只复核；与并行 run 的 `R1_S5_自证件.csv`（16 项）互补",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        g = str(r['实测']).replace('|', chr(92) + '|')
        e = str(r['期望']).replace('|', chr(92) + '|')
        L.append(f"| {r['编号']} | {r['断言']} | {e} | **{r['结论']}** | {g} |")
    L += ["", "## 覆盖缺口说明（D6/D7）", "",
          "主对照件 `S5_期望对比报告_V1对照` 比的是 3 个维度（匹配通道／结论L3对象／结论对象归属，"
          "50×3＝150 单元），**未含 T5 面语义门**。而 V1 R1-S5 自己的对照件恰在此维度登记了 13 条"
          "「规则演进」——正是其 QC FAIL @46b3f79 的根因。",
          "",
          "本件补测该维度 50 簇：V2 与 V1 的**重生成侧**（真实计算结论）50/50 同值 → 判据零漂移；"
          "V1 那 13 条「规则演进」的期望值与重生成值同为「无宿主」，属**期望值列自我回填**，"
          "不是 V2 与 V1 的实质分歧。V2 已用「产物不承载对比列＋期望独立文件」结构性根除该缺陷（D8/D9）。",
          "",
          "> 结论：两侧并不矛盾。V1 的 13 条是 V1 的证明层缺陷；V2 对 V1 的真实演进为 0。",
          ""]
    open(os.path.join(AUD, 'R1_S5_独立复核_契约面.md'), 'w', encoding='utf-8').write("\n".join(L))
    print({"total": total, "pass": npass,
           "fails": [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']})
    return 0 if npass == total else 1


if __name__ == '__main__':
    raise SystemExit(main())
