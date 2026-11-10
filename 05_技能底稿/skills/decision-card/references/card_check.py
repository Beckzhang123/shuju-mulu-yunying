#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""决策卡机械校验（decision-card skill 配套）

用法: python3 card_check.py <卡片文本文件>
退出码: 0=全部 PASS, 1=有 FAIL

只校验「可脚本化」的五项（C1-C5）；C6「业务语言」与 C7「推荐是否有理由」需人判。
"""
import re
import sys

ANCHORS = ['背景', '证据', '选项', '我的建议', '沉淀', '回一个字母']
CODE_FENCE = re.compile(r'```.*?```', re.S)
INTERNAL = re.compile(r'R-[A-Z]\d+|(?<![A-Za-z])SP\d|K16@[0-9a-f]{7,}')


def strip_code(text: str) -> str:
    return CODE_FENCE.sub('', text)


def check(path: str):
    raw = open(path, encoding='utf-8').read()
    body = strip_code(raw)
    results = []

    # C1 单卡
    n = body.count('决策卡')
    results.append(('C1 单卡', n == 1, f'「决策卡」出现 {n} 次（应=1）'))

    # C2 六段齐备
    missing = [a for a in ANCHORS if a not in body]
    results.append(('C2 六段齐备', not missing,
                    '缺: ' + '/'.join(missing) if missing else '六段全在'))

    # C3 无内部代号（正文，排除代码块；⑤沉淀段允许出现规则编号——R-D 协议要求必给 R-xx）
    body_for_c3 = '\n'.join(
        ln for ln in body.splitlines() if '沉淀' not in ln
    )
    hits = INTERNAL.findall(body_for_c3)
    results.append(('C3 业务语言', not hits,
                    '命中内部代号: ' + ','.join(sorted(set(hits))[:6]) if hits else '零命中'))

    # C4 有推荐且点到字母
    m = re.search(r'我的建议[：:]\s*\**\s*([ABC])', body) or \
        re.search(r'我的建议[^\n]{0,30}?([ABC])', body)
    results.append(('C4 有推荐', bool(m), f'推荐={m.group(1)}' if m else '未见明确推荐'))

    # C5 单字母收口
    tail = '\n'.join(body.strip().splitlines()[-6:])
    results.append(('C5 单字母收口', '回一个字母' in tail,
                    '末6行含「回一个字母」' if '回一个字母' in tail else '末6行未见收口句'))

    bar = '=' * 46
    print(bar)
    for name, ok, detail in results:
        print(f'{"PASS" if ok else "FAIL"} | {name:14s} | {detail}')
    fails = [r for r in results if not r[1]]
    print(bar)
    print(f'合计 {len(results)} 项 | PASS {len(results)-len(fails)} | FAIL {len(fails)}')
    return 0 if not fails else 1


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(check(sys.argv[1]))
