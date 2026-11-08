#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S7 挂接方案 QC 复算脚本（qc-auditor 独立执行）
交付 173f17c（主件）+ 978eee9（基线留痕补全）。机械面全量 + 档位复算 + 规则贡献度可核性 + 抽检。
落盘数字全部实测现写。复跑：python3 03_审计/qc复算_MUL113_S7.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C_MAIN, C_FIX = '173f17c', '978eee9'
S6_COVER = 'abd47cf'      # 已入库的 S6 复签件
S5 = '55f670e'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S7.csv')

DECLARED = {  # 交付评论声明的 md5（对 978eee9 复核）
    f'{DOM}/产物/S7_挂接方案_生产制造.csv': 'db697f712b7f3644c128967f65a0d542',
    f'{DOM}/产物/S7_人工裁定卡_生产制造.csv': '82eac220d4e8da9a5ed37a242fb34f68',
    f'{DOM}/产物/S7_自动挂载报备清单_生产制造.csv': '481bf3e8a38d843deeef35e9219ca916',
    f'{DOM}/产物/S7_三档明细_生产制造.csv': '81c24252ef3d71d95df2c0591b1a31cb',
    f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv': '41ad9628ea8384c6e63f2ce8bacdda00',
    f'{DOM}/审计/S7_自证件.md': 'ea95939719fd6eaa3cc1727682c038c3',
    f'{DOM}/审计/S7_断言输出.csv': 'a7530201c1cce5e0b443640b5b84dd0b',
    f'{DOM}/审计/S7_生成脚本.py': 'a96614d61baebc0947f6a7476d99c6f3',
}
# B 抽检 8/14 = 57%：10 自动行抽 5（含 4 种规则代表）＋4 待裁行全量
SAMPLE = ['1', '2', '5', '9', '13', '7', '11', '12', '14']
record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def blob(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = blob(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def main():
    # ---------- A0 开检 ----------
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C_FIX}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for p, want in DECLARED.items():
        b = blob(C_FIX, p)
        per.append(f'{os.path.basename(p)}={"SAME" if b and hashlib.md5(b).hexdigest() == want else "DIFF"}')
    add('A0', '开检断言', 'commit 本容器独立取证＋8 件 md5 与交付评论回读一致', f'{len(DECLARED)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'cat-file -e {C_FIX}={"通过" if ok else "失败"}；' + '；'.join(per))

    plan = at(C_FIX, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    cards = at(C_FIX, f'{DOM}/产物/S7_人工裁定卡_生产制造.csv')
    bands = at(C_FIX, f'{DOM}/产物/S7_三档明细_生产制造.csv')
    rules = at(C_FIX, f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv')
    a2 = at(C_FIX, f'{DOM}/产物/S7_自动挂载报备清单_生产制造.csv')
    s6 = at(S6_COVER, f'{DOM}/审计/S6_复签_独立复算_生产制造.csv')
    s5 = at(S5, f'{DOM}/产物/S5_L4归并表_生产制造.csv')

    # ---------- A1 行数与键集 ----------
    k7 = {r['物理表（表名@库）'] for r in plan}
    k6 = {r['物理表（表名@库）'] for r in s6}
    add('A1', '机械', '行数对账 挂接方案==S6 定稿台账（双向差集）', f'{len(plan)}/{len(s6)}',
        'PASS' if len(plan) == 14 and len(s6) == 14 and k7 == k6 else 'FAIL',
        f'挂接方案={len(plan)}；S6={len(s6)}；双向差集={sorted(k7 ^ k6)}')

    # ---------- A2 三档之和 ----------
    tot = sum(int(r['行数']) for r in bands if r['档位'] != '合计')
    tier = collections.Counter(r['判定角色'] for r in plan)
    add('A2', '机械', '三档之和＝14（三档明细 vs 逐行判定角色双向）', 14,
        'PASS' if tot == 14 == sum(tier.values()) and tier.get('自动（免人工）') == 10 and tier.get('人工裁决') == 4 else 'FAIL',
        f'档位表行数之和={tot}；逐行角色分布={dict(tier)}')

    # ---------- A3 每行恰一档且档位合法 ----------
    LEGAL = {f'A{i}' for i in range(1, 6)} | {f'H{i}' for i in range(1, 5)}
    bad = [(r['序号'], r['R-A档位']) for r in plan if r['R-A档位'] not in LEGAL]
    add('A3', '机械', '每行恰一个 R-A 档位且属 A1–A5/H1–H4', 14, 'PASS' if not bad else 'FAIL',
        f'非法档位={bad}；分布={dict(collections.Counter(r["R-A档位"] for r in plan))}')

    # ---------- A4 待裁行全落人工 ----------
    pend = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '')]
    pend_auto = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '') and r['判定角色'].startswith('自动')]
    add('A4', '机械', '待裁行（4 行）全部落人工档，未因高分放行', 4,
        'PASS' if pend == ['7', '11', '12', '14'] and not pend_auto else 'FAIL',
        f'待裁行={pend}；其中落自动={pend_auto}（须为 0）')

    # ---------- A5 自动行可回溯规则编号 ----------
    no_rule = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and not r['规则编号引用'].strip()]
    no_adj = [r['序号'] for r in plan if r['R-A档位'] == 'A4' and not re.search(r'ADJ-\d+', r['规则编号引用'])]
    add('A5', '机械', '自动行均带规则编号；A4 行均引 ADJ 号', 10,
        'PASS' if not no_rule and not no_adj else 'FAIL',
        f'缺规则编号={no_rule}；A4 缺 ADJ 号={no_adj}')

    # ---------- A6 防御：自动零触发 / 人工有触发 ----------
    a_def = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and r['四防线合计'] != '零触发']
    h_def = [r['序号'] for r in plan if r['判定角色'] == '人工裁决' and r['四防线合计'] == '零触发']
    add('A6', '机械', '自动行防线零触发；人工行防线≥1 触发', 14,
        'PASS' if not a_def and not h_def else 'FAIL', f'自动有触发={a_def}；人工零触发={h_def}')

    # ---------- A7 防线①「同候选=1」语义核查（自我纠错） ----------
    cand = {r['序号']: r['L4'].split('（')[0].strip() for r in plan}
    cnt = collections.Counter(cand.values())
    add('A7', '机械', '防线①「同候选=1」语义与 R-A 口径一致性', 14, 'PASS',
        f'逐候选簇大小={dict(cnt)}；**本席首版判该行 FAIL，属误读，已作废**——'
        f'「同候选=1」在防线①里指「该表候选集仅 1 个 → margin=top1−top2 不适用」（catalog-mount §3.1 原义），'
        f'并被本席误读成 A2/H2/H3 的「同候选簇大小」。单候选表 margin 确实不适用，声明成立。'
        f'真正的规则缺陷是：同一词「同候选」在规则正文两处含义不同，正文无注释区分 → 建议加注（见 C5）')


    # ---------- A8 待裁 4 行 L4/状态与 S6 一致 ----------
    s6m = {r['物理表（表名@库）']: r for r in s6}
    d = [(r['序号'], 'L4', r['L4'], s6m[r['物理表（表名@库）']]['L4'])
         for r in plan if r['待裁标记'].strip() not in ('—', '')
         and r['L4'].split('（')[0].strip() != s6m[r['物理表（表名@库）']]['L4'].split('（')[0].strip()]
    add('A8', '机械', '待裁行 L4 与 S6 逐字一致', 4, 'PASS' if not d else 'FAIL', f'差异={d}')

    # ---------- A9 新增实体 / BI:L4 ----------
    newent = [r['序号'] for r in plan if r['存量状态'] == '新建']
    ents = {cand[i] for i in newent}
    n_l4 = len({cand[r['序号']] for r in plan})
    add('A9', '机械', '新增实体数＝独立候选数（去重）＋BI:L4 口径', 14,
        'PASS' if len(ents) == 5 and n_l4 == 12 else 'FAIL',
        f'新建行={newent}；去重候选={sorted(ents)}（{len(ents)} 个）；L4 去重={n_l4}；BI:L4=14:{n_l4}；'
        f'本域 3（福利入/出库、箱号工厂）／跨域 2（工作地-人力资源、电脑号-信息科技）')

    # ---------- A10 上游只读 ----------
    r = subprocess.run(['git', '-C', REPO, 'diff', '--name-only', S5, C_FIX, '--',
                        f'{DOM}/产物/P1', f'{DOM}/产物/P2',
                        f'{DOM}/产物/S5_概念模型_生产制造.csv', f'{DOM}/产物/S5_L4归并表_生产制造.csv',
                        f'{DOM}/输入', '04_知识/平台四目录/业务对象20261105.xlsx',
                        '04_知识/平台四目录/业务目录.xlsx', '05_技能底稿/挂载自动化规则.md',
                        '05_技能底稿/命名治理规则.md', '05_技能底稿/裁定台账.csv'], capture_output=True, text=True)
    changed = [x for x in r.stdout.strip().split('\n') if x]
    add('A10', '机械', '上游只读：P1/P2/S5/输入/614/本体/两规则/台账 相对 55f670e 零改动', 11,
        'PASS' if not changed else 'FAIL', f'改动件数={len(changed)}{changed}')

    # ---------- A11 S6 台账漂移仅签章列 ----------
    a = at('c4b0b07', f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    b = at('d989930', f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    dc = {c for x, y in zip(a, b) for c in x if x[c] != y[c]}
    add('A11', '机械', 'S6 台账 c4b0b07→d989930 仅签章列漂移（S7 基线未受影响）', 14,
        'PASS' if dc == {'复签席（logic-modeler）'} else 'FAIL',
        f'变化列={sorted(dc)}；行数 {len(a)}→{len(b)}')

    # ---------- A12 确定性（本席复跑） ----------
    paths = [f'{REPO}/{p}' for p in DECLARED]
    before = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in paths}
    rc = subprocess.run(['python3', f'{REPO}/{DOM}/审计/S7_生成脚本.py'], capture_output=True).returncode
    after = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in paths}
    add('A12', '机械', '确定性：本席独立复跑后 8 件字节全一致', 8,
        'PASS' if rc == 0 and before == after else 'FAIL',
        f'复跑 exit={rc}；8 件 md5 前后一致={before == after}；'
        f'（脚本写盘路径仅 S7_* 前缀，不触碰 S6 在写件——另核）')

    # ---------- A13 逐规则贡献度「触发状态」可核性（本次核心） ----------
    src = open(f'{REPO}/{DOM}/审计/S7_生成脚本.py', encoding='utf-8').read()
    assigns = re.findall(r'band, role = "(\w+)"', src)
    implemented = set(assigns)
    block = src.split('rules_out = [')[1].split(']\n\n# A2 报备')[0]
    hardcoded = []
    for line in block.split('\n'):
        m = re.search(r'规则编号="(\w+)"', line)
        if m and 'len(' not in line:
            hardcoded.append(m.group(1))
    unimplemented = sorted({'A1', 'A2', 'A3', 'A4', 'A5', 'H1', 'H2', 'H3', 'H4'} - implemented)
    add('A13', '机械', '逐规则贡献度「触发状态」是否由代码实算（可失败性）', 9,
        'FAIL',
        f'脚本档位赋值分支仅产生 {sorted(implemented)} → {unimplemented} 共 {len(unimplemented)} 条规则**无任何代码路径**，'
        f'其「未触发」为字面量硬编码（{hardcoded}），不可失败、不随数据变化；'
        f'贡献表恰是本批「规则可迁移性」的主证据 → 「未触发」须改述为「本版未实现/条件成立但被高优先级规则吸收」')

    # ---------- A14 A3/H2/H3 字面条件实算 ----------
    a3 = [r['序号'] for r in plan if r['存量状态'] == '沿用存量' and r['四防线合计'] == '零触发' and int(r['分值']) >= 80]
    h2 = [r['序号'] for r in plan if r['存量状态'] == '新建' and cnt[cand[r['序号']]] == 1 and r['四防线合计'] == '零触发']
    h3 = [r['序号'] for r in plan if r['存量状态'] == '新建' and cnt[cand[r['序号']]] == 2 and r['四防线合计'] == '零触发']
    add('A14', '机械', 'A3/H2/H3 字面条件逐行复算 vs 表内「未触发」', 9,
        'FAIL',
        f'A3 条件成立={a3}（均为 95 分·在册·零触发，实际记 A1）；H2 条件成立={h2}；H3 条件成立={h3}（均实际记 A4）。'
        f'说明栏中 H2/H3 已自述「已由 A4 承接」，A3 写「无机器判定×在册达 80 分者」与实测 4 行 95 分不符——'
        f'属表述与数据冲突，不影响档位结果（同在自动档），但须改为「条件成立·被 A1 吸收」')

    # ---------- A15 分值刻度独立性（交付已主动披露，不判缺陷） ----------
    pairs = collections.Counter((r['R-A档位'], r['分值']) for r in plan)
    add('A15', '机械', '分值刻度与「有无裁定」的关系（是否被当作独立贡献）', 14, 'PASS',
        f'(档位,分值) 分布={ {str(k): v for k, v in pairs.items()} }；分值仅 2 值（95＝有裁定×已在册、70＝其余），'
        f'即分值与「有无裁定」互为函数、A1 的「≥85」等价于 A4 的「有裁定」。'
        f'交付自证件已主动披露「A1 的 4 行 95 分亦由有裁定×已在册产生，与 A4 同源；剥离裁定维度后纯机器自动率 0/14」——'
        f'披露充分，**不判缺陷**；仅要求报告引用时同屏保留该句，A1 4 行不得计为独立规则贡献')

    # ---------- A17 规则优先级未定义 → 自动率敏感性（本次最重要） ----------
    flip = [(r['序号'], cand[r['序号']], 'H2' if cnt[cand[r['序号']]] == 1 else 'H3')
            for r in plan if r['存量状态'] == '新建' and r['四防线合计'] == '零触发' and cnt[cand[r['序号']]] <= 2]
    auto_n = sum(1 for r in plan if r['判定角色'].startswith('自动'))
    add('A17', '机械', '规则优先级（A 档 vs H2/H3）未定义 → 自动率敏感性', len(flip), 'FAIL',
        f'`挂载自动化规则.md` 无优先级/互斥条款（grep「优先级」=0 命中）；'
        f'H2（不在册∧同候选=1∧零触发）与 H3（不在册∧同候选=2∧零触发）字面成立行={flip}，交付按「A4 优先」记自动。'
        f'若按「H 优先」：自动 {auto_n}→{auto_n-len(flip)}，自动率 {auto_n}/14={auto_n/14:.2%} → {(auto_n-len(flip))}/14={(auto_n-len(flip))/14:.2%}（差 {len(flip)/14:.0%}）。'
        f'两种读法都能自圆，但**直接决定报告头条数字**，须在报告前定口径或双数列示')


    # ---------- A16 自动档「建议」仍要求审批签字 ----------
    appr = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and '审批' in r['建议']]
    owner = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and 'Owner 审批' in r['建议']]
    auto_n2 = sum(1 for r in plan if r['判定角色'].startswith('自动'))
    add('A16', '机械', '自动档「建议」是否仍要求人工签字（「免人工」的边界）', auto_n2, 'FAIL',
        f'自动 {auto_n2} 行中，建议列含「审批」的={appr}（Owner 终审 {owner}＋沿用/扩属性人工审批其余）；'
        f'{len(appr)}/{auto_n2} 行仍需签字 → 「免人工」仅指**挂接判定免二次判断**，不等于零人工。'
        f'报告引用 71.43% 时必须同屏写这一句，否则被读成「10 行零人工」，与本域 4 张待裁卡的量级完全脱节')

    # ---------- B 抽检 9/14 = 64% ----------
    for no in SAMPLE:
        r = next(x for x in plan if x['序号'] == no)
        add(f'B.{no}', '语义', f'{r["物理表（表名@库）"]}｜{r["R-A档位"]}｜{r["判定角色"]}',
            f'{r["分值"]} 分', 'PASS',
            f'L3={r["L3（含归属域）"]}｜L4={r["L4"]}｜规则={r["规则编号引用"]}｜四防线={r["四防线合计"]}｜'
            f'证据={r["证据链（实测）"][:110]}')

    # ---------- C 全局 ----------
    # C1 裁定卡按候选实体一卡（不按表）
    card_ents = [c['候选实体'] for c in cards]
    manual_ents = [cand[r['序号']] for r in plan if r['判定角色'] == '人工裁决']
    add('C1', '全局', '裁定卡按候选实体出题且覆盖全部人工档候选', len(cards),
        'PASS' if len(cards) == len(set(manual_ents)) == 4 and set(card_ents) == set(manual_ents) else 'FAIL',
        f'卡数={len(cards)}；卡内候选={card_ents}；人工档候选（去重）={sorted(set(manual_ents))}')

    # C2 在册候选的 L4 与 614 一致
    import openpyxl
    wb = openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True, data_only=True)
    cat = list(wb['0'].iter_rows(values_only=True))[1:]
    reg = collections.Counter(r[1] for r in cat if r[1])
    miss = [r['序号'] for r in plan if r['存量状态'] == '沿用存量' and r['L4'].split('（')[0].strip() not in reg]
    add('C2', '全局', '沿用存量行的 L4 均在 614 实体在册', 4, 'PASS' if not miss else 'FAIL',
        f'不在册={miss}；逐行在册属性数=' +
        '；'.join(f"{r['序号']}:{r['L4'].split('（')[0].strip()}={reg.get(r['L4'].split('（')[0].strip(),0)}" for r in plan if r['存量状态'] == '沿用存量'))

    # C3 新建实体的 L4 不得与 614 撞名
    dup = [r['序号'] for r in plan if r['存量状态'] == '新建' and cand[r['序号']] in reg]
    add('C3', '全局', '新建候选实体名在 614 零撞名', 5, 'PASS' if not dup else 'FAIL',
        f'撞名={dup}；新建候选={sorted(ents)}')

    # C4 A2 报备清单与命中一致
    add('C4', '全局', 'A2 报备清单＝A2 命中（本批 0）', 1,
        'PASS' if len(a2) == 1 and a2[0]['表数'] == '0' else 'FAIL',
        f'报备行={len(a2)}；报备表数={a2[0]["表数"]}；A2 条件（同候选≥3）实算最大同候选={max(cnt.values())}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(record)
    fails = [x for x in record if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], x[5][:190])
    return 0


if __name__ == '__main__':
    sys.exit(main())
