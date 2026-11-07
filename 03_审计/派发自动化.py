#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""派发自动化（改进1）：站终态 PASS 后生成下一站派发单草稿（六问契约+基线+规则版本自动填充）。
用法：python3 派发自动化.py <域> <批号> <已完成站> <上站commit> [--对照源 <锁定快照目录>]

R-U1 结构落点（2026-11-08）：同类执行偏差已达 2 次（R1-S3-4、R2-S1-2 均读 V1 工作树而非锁定副本），
按两遍触发器不再口头纠正——把「对照源硬条」写进派发自动化本体，使每张派发单自动携带。
"""
import subprocess, sys, os

args = [a for a in sys.argv[1:]]
LOCK = None
if '--对照源' in args:
    i = args.index('--对照源')
    LOCK = args[i + 1]
    del args[i:i + 2]
DOM, BATCH, STAGE, COMMIT = args[0], args[1], args[2], args[3]

NEXT = {'S0': ('S1-2', 'meta-completer+table-profiler', 'S0 域级档产物'),
        'S1-2': ('S3/S4', 'object-matcher', 'S2 画像产物'),
        'S3/S4': ('S5', 'logic-modeler', 'S4 L3 匹配件'),
        'S5': ('S6', 'object-matcher+logic-modeler', 'S5 审校件'),
        'S6': ('S7', 'mount-matcher', 'S6 结构定稿'),
        'S7': ('S8-S9', 'template-formatter', 'S7 挂载件+拍板批复')}
if STAGE not in NEXT:
    sys.exit(f'终站 {STAGE} 无下一站')
nxt, seat, inp = NEXT[STAGE]

REPO = '/home/knodo/catalog-workspace'
# R-U1 结构化条款表：按「下一站」注入，覆盖 R2/R3 等后续各轮同站派发单模板。
# S5 条目来由（2026-11-08）：R1-S5 的 V1 对照件只比 3 维（匹配通道／结论L3对象／结论对象归属
# ＝50×3＝150 单元），缺第 4 维「T5 语义门」——而 V1 的 13 条「规则演进」恰落在该维，
# 少一维使「对 V1 演进=0」成为**假性零差异**（V1 那 13 条被藏了整整一轮，是其 QC FAIL @46b3f79 根因）。
# 故把「4 维齐备」写成派发单硬条，少一维即本站不 PASS。
# 2026-11-08 修正（QC @5be8dfd 必改①）：条款跨轮通用，簇数 N 须现取，禁写死 R1 常数（50）；
# 且批面指标（批外行/批范围delta）不参与单元闭合——否则 R2(15表)/R3(8表) 必假性 FAIL。
STAGE_CLAUSE = {
    'S5': ('⑥b⚠对照面硬条（R-U1 结构化）：对 V1 期望对比**必须 4 维**'
           '（匹配通道／结论L3对象／结论对象归属／**T5 语义门**）；'
           '**N 簇 × 4 维 ＝ 4N 单元**逐单元落盘——N 为本站簇数，**从本站 S12 画像（或键索引）行数现取，'
           '禁硬编码任何轮次的常数**（R1=50、R2=15、R3=8 各不相同）；'
           '**少一维即本站不 PASS**（缺维会让「对 V1 演进=0」变成假性零差异）；'
           '**每维去重簇数必须 == N**（只校行数不校簇唯一性会让「50 行覆盖 25 簇」漏过）；'
           '某维 V1 侧缺列时如实记「V1 侧不可比」单列，不可跳过不计；'
           '**单元闭合式：一致＋规则演进＋FAIL＋V1不可比 ＝ 4N**，须附算式；'
           '**批外行／批范围delta 属批面指标，单列，不并入单元闭合**。'),
    'S3/S4': ('⑥b⚠比对口径硬条（R-U1 结构化·2026-11-08 起）：**「一致」桶只收原文逐字相同**；'
              '**归一化后同形不得计入一致**——归一化会把「本批 18 表」与「本批 15 表」折叠成同一个'
              '「本批 # 表」，从而把批范围差异伪装成一致（实证：R2-S3-4 初版据此虚高 26 单元，'
              '一致 5,547 实为 5,521）。归一化命中项须逐条回查并按其真实性质分派：'
              '批范围引起的计数/对象数/链路族/共置对变化 → **批范围delta**；渲染实现差异（节点命名等）'
              ' → **规则演进**。差额须逐条落差异明细并附归因。'),
}
rule = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--',
                       '05_技能底稿/命名治理规则.md'], capture_output=True, text=True).stdout.strip()
lock_commit = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--',
                              '20261108_E2E_V2三轮/输入/V1锁定对照_md5清单.csv'],
                             capture_output=True, text=True).stdout.strip()

# 对照源条款：有锁定快照即强制（E11 防卫/R-U1 结构化）
if LOCK is None and os.path.isdir(os.path.join(REPO, '20261108_E2E_V2三轮/输入/V1锁定对照')):
    LOCK = '20261108_E2E_V2三轮/输入/V1锁定对照'
# V1 覆盖率前置校验（2026-11-08 第二类对照源缺陷：R3-S5 派发单指定了不存在的 V1 产物——
# V1 R3 链止于 S3-4，从未产出 S5。执行席独立取证 L1c/L1d 证实并如实记「V1不可比」。
# 故派发前先查覆盖矩阵：V1 该轮该站无产物时，派发单不得写「读锁副本」，须写「无 V1 对照」口径。）
COVER_MATRIX = REPO + '/20261108_E2E_V2三轮/输入/V1对照覆盖矩阵.csv'
v1_status = ''
try:
    import csv as _csv
    with open(COVER_MATRIX, encoding='utf-8-sig') as _f:
        for _r in _csv.DictReader(_f):
            if _r['轮'] != BATCH:
                continue
            _st = _r['站'].replace('/', '').replace('S3-4', 'S34').replace('S1-2', 'S12')
            _nx = nxt.replace('/', '').replace('S3/S4', 'S34').replace('-', '').replace('S1-2', 'S12')
            # 处理 "S8-S9" 这类复合站名：取首个站匹配（S8、S9 均无 V1 产物则整体无对照）
            _nx_first = _nx.split('S')[1].split('-')[0] if '-' in _nx else _nx
            if _st == _nx or (_nx.startswith('S8') and _st == 'S8') or (_nx.startswith('S9') and _st == 'S9'):
                v1_status = _r['V1有产物']
                break
except Exception:
    pass

lock_line = ''
if LOCK and v1_status == '否':
    lock_line = (f'④⚠**无 V1 对照（V1 覆盖率前置校验）**：V1 {BATCH} 链**未达 {nxt} 站**'
                 f'（实测该站产物件数 0，全仓历史无此产物）→ **本站为 V2 首跑，无对照基准**。\n'
                 f'   · **禁**伪造对照、**禁**静默降维、**禁**改 N；\n'
                 f'   · 走**契约断言**（该站 SA/官方规则断言）而非三桶对比；\n'
                 f'   · 若某维确需上游基准，只可引**本域同源上游产物**（如环节5 原判）并在自证件标注血缘；\n'
                 f'   · 若确作对照，缺基准维度须如实记「**V1不可比**」单列并计入闭合式（不得跳过不计）。\n'
                 f'   · 覆盖矩阵依据：`20261108_E2E_V2三轮/输入/V1对照覆盖矩阵.csv`')
elif LOCK:
    lock_line = (f'④⚠对照源（E11 硬条·R-U1 结构化）：期望对比一律读 `{LOCK}/<轮>/<文件名>`'
                 f'（git 提交态锁定副本 @{lock_commit}，md5 清单同目录 `V1锁定对照_md5清单.csv`）；'
                 f'**禁读 `20261107_E2E三轮测试/` 工作树**（该树存在并行链未提交改动，已实证污染）。'
                 f'自证件必须注明「对照源=锁定副本@{lock_commit}，md5=…」，'
                 f'并在断言中加一条：对照读取路径 ∈ 锁定快照目录（非工作树），违者本站不 PASS。')

print(f'''【派发自动化·{DOM}-{BATCH}】下一站 {nxt} → {seat}
①目标：{nxt} 站产物（按 V3.2 契约）
②依据：输入基线={inp} @{COMMIT}；规则版本=K16@{rule}
③白名单：任务夹 {DOM} 对应批目录
{lock_line or '④产物契约：' + nxt + ' 站标准产物+自证件（机械面全绿）'}
⑤产物契约：{nxt} 站标准产物+自证件（机械面全绿）
⑥验收断言：站级断言全绿+意图复述门（开工首动作复述目标，R-U3）
{STAGE_CLAUSE.get(nxt, '')}
⑦上报：完成后评论 @catalog-lead（markdown 链接）
（自动生成草稿，队长审后发出；连续 2 次异常回人工派发）''')
