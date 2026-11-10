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
                    help='回填：ADJ-xx 问题 结论 [状态]')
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
            aid, q, concl = args.backfill[0], args.backfill[1], args.backfill[2]
            status = args.backfill[3] if len(args.backfill) > 3 else '已生效'
            hit = False
            for r in body:
                if (r[0] or '').strip() == aid:
                    r[1] = datetime.date.today().isoformat()
                    r[2], r[4], r[6] = q, concl, status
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
