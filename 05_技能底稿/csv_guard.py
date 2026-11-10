#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
csv_guard.py — 关键数据文件表头守门（2026-11-10 依据热升级方案V4授权落地）

背景实证：2026-11-10 裁定台账表头残留 U+FEFF（双 BOM），5 处消费脚本
`r["裁定编号"]` 同时 KeyError 全失效（commit 6d5d2f8 一行修复）。教训：
组织度靠信息通道维系，通道（关键 CSV）格式漂移 = 消费链整体静默失能。

用法一（被 import）：
    from csv_guard import guard_csv
    header = guard_csv('05_技能底稿/裁定台账.csv',
                       ['裁定编号', '讨论日期', '问题', '涉及表', '裁定结论', '沉淀规则', '状态'])
    # 通过 → 返回实际表头列表；失败 → 打印 期望vs实际 并 SystemExit(1)

用法二（CLI 自检）：
    python3 csv_guard.py <file.csv> '字段1,字段2,...'

纪律：新派单中凡消费 关键 CSV（台账/暂缓清单/定名表/规则文件）的脚本，
读数前必须先过 guard（当前态总表 §8）。
"""
import csv as _csv
import sys


def guard_csv(path, expected_header):
    """读关键 CSV 前校验表头逐字一致（utf-8-sig 消 BOM 后仍须逐字段相等）。"""
    with open(path, encoding='utf-8-sig', newline='') as f:
        actual = next(_csv.reader(f), [])
    exp = list(expected_header)
    if actual != exp:
        print(f'[csv_guard] 表头不符：{path}', file=sys.stderr)
        print(f'  期望({len(exp)}): {exp}', file=sys.stderr)
        print(f'  实际({len(actual)}): {actual}', file=sys.stderr)
        diff = [f'{i}: 期望{e!r} 实际{a!r}' for i, (e, a) in
                enumerate(zip(exp + [""] * len(actual), actual + [""] * len(exp))) if e != a]
        for d in diff:
            print(f'  差异 {d}（注意不可见字符 U+FEFF/U+200B）', file=sys.stderr)
        raise SystemExit(1)
    return actual


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(2)
    guard_csv(sys.argv[1], [c.strip() for c in sys.argv[2].split(',')])
    print(f'[csv_guard] OK {sys.argv[1]}')
