#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ADJ 裁定台账原子领号器（P1-6，2026-11-10 依据热升级方案 V3.0 落地）
背景：2026-11-10 两个并行 run 同领 ADJ-92 撞号手工重编。本脚本以 flock 独占锁
保证领号原子性；领号即追加占位行（状态=占位），后续裁定内容回填该行。

用法（在 catalog-workspace 根目录执行）：
    python3 05_技能底稿/adj_claim.py                 # 领一个号（打印新 ADJ 编号）
    python3 05_技能底稿/adj_claim.py --backfill ADJ-99 "问题一句话" "结论一句话" [状态]
                                                      # 回填占位行（默认状态=已生效）

纪律：禁手工编 ADJ 号（总表 §5）。领号后尽快回填；占位行>24h 未回填由 G20 tick 提醒。
"""
import argparse, csv, fcntl, os, re, sys, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # catalog-workspace
LEDGER = os.path.join(BASE, '05_技能底稿', '裁定台账.csv')
LOCK = LEDGER + '.lock'
PAT = re.compile(r'^ADJ-(\d+)$')
HEADER = ['裁定编号', '讨论日期', '问题', '涉及表', '裁定结论', '沉淀规则', '状态']


def next_number(rows):
    mx = 0
    for r in rows:
        m = PAT.match((r[0] or '').strip())
        if m:
            mx = max(mx, int(m.group(1)))
    return mx + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ledger', default=LEDGER,
                    help='台账路径（测试隔离用；缺省=真实台账）')
    ap.add_argument('--backfill', nargs='+', metavar='ARG',
                    help='回填：ADJ-xx 问题 结论 [状态]；推荐具名式 '
                         '--backfill ADJ-xx --q 问题 --tables 涉及表 --conclusion 结论 '
                         '--rule 沉淀规则 [--status 状态]（七列全覆盖）')
    ap.add_argument('--q', help='具名回填：问题列（第二列）')
    ap.add_argument('--tables', help='具名回填：涉及表列（第四列）')
    ap.add_argument('--conclusion', help='具名回填：裁定结论列（第五列）')
    ap.add_argument('--rule', help='具名回填：沉淀规则列（第六列）')
    ap.add_argument('--status', help='具名回填：状态列（第七列，缺省 已生效）')
    args = ap.parse_args()

    ledger = os.path.abspath(args.ledger)
    lock = ledger + '.lock'
    with open(lock, 'w') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)  # 独占锁：并发领号在此串行
        # 表头守门（csv_guard，防 BOM/字段漂移致 KeyError——6d5d2f8 教训）
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from csv_guard import guard_csv
        guard_csv(ledger, HEADER)
        with open(ledger, encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))
        header, body = rows[0], rows[1:]

        if args.backfill:
            # 具名式优先：七列全覆盖（位置式只能填 问题/结论/状态 三列，
            # 涉及表 与 沉淀规则 静默留空——2026-11-10 ADJ-133 实测踩中，
            # 位置式传入 5 个实参时第 3/4 个会被当成 结论/状态，静默错位）
            aid = args.backfill[0]
            named = any([args.q, args.tables, args.conclusion, args.rule, args.status])
            if named:
                q = args.q or ''
                tables = args.tables or ''
                concl = args.conclusion or ''
                rule = args.rule or ''
                status = args.status or '已生效'
            elif len(args.backfill) >= 3:
                q, concl = args.backfill[1], args.backfill[2]
                tables, rule = '', ''
                status = args.backfill[3] if len(args.backfill) > 3 else '已生效'
                if len(args.backfill) > 4:
                    sys.exit('位置式最多 4 个实参（ADJ / 问题 / 结论 / 状态）；'
                             '需要填「涉及表」「沉淀规则」请用具名式 --q/--tables/--conclusion/--rule')
            else:
                sys.exit('位置式至少 3 个实参：ADJ-xx 问题 结论')
            hit = False
            for r in body:
                if (r[0] or '').strip() == aid:
                    while len(r) < len(header):
                        r.append('')
                    r[1] = datetime.date.today().isoformat()
                    r[2], r[3], r[4], r[5], r[6] = q, tables, concl, rule, status
                    hit = True
                    break
            if not hit:
                sys.exit(f'未找到占位行 {aid}（可能被误删，请人工核对台账')
        else:
            n = next_number(body)
            aid = f'ADJ-{n:02d}'
            body.append([aid, datetime.date.today().isoformat(), '〔领号占位〕待回填', '', '', '', '占位'])

        with open(ledger, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(body)

        if not args.backfill:
            print(aid)
            print('（已追加占位行；请回填：--backfill %s "问题" "结论"），并 git commit 台账' % aid,
                  file=sys.stderr)


if __name__ == '__main__':
    main()
