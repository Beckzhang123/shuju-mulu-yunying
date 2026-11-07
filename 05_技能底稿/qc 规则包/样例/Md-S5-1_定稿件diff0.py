#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Md-S5-1 可执行断言：审校件对定稿件 diff=0（S5 审校站，qc-model §3.3）。

判据：S5 只出审校意见，不得改动 S4 定稿件。
机械形式：S4 定稿件 md5（baseline）== S5 交付后现测 md5。

用法：
  python3 Md-S5-1_定稿件diff0.py --baseline <S4定稿件路径> --current <S5交付后的同路径> \
      [--baseline-md5 <登记值>] [--out <自证件CSV>]

  --baseline-md5 可选：若 S4 交付时已登记 md5，传入即双重校验
  （登记值==baseline 实测 且 baseline==current）。
  未传时只能用 baseline 实测 md5 比对 current——**这弱一档**，因为 baseline
  若已被改动则无从发现。故 S5 自证件应优先传登记值。

自证行（5 列，总纲 §3 契约）：
  编号,断言,期望,结论,实测
  Md-S5-1,审校件对定稿件 diff=0,现测md5==基线md5,PASS/FAIL, baseline=<a> current=<b>

反向注入（证明本脚本能红，R-2）：
  --self-test  复制 baseline 到临时文件改 1 字节，断言必须返回 FAIL
"""
import argparse
import csv
import hashlib
import os
import shutil
import sys
import tempfile


def md5_of(path):
    h = hashlib.md5()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def check(baseline, current, baseline_md5=None):
    """返回 (结论, 实测串)。结论 ∈ {PASS, FAIL, 无法判定}。"""
    if not os.path.exists(baseline):
        return '无法判定', f'baseline 不存在：{baseline}'
    if not os.path.exists(current):
        return '无法判定', f'current 不存在：{current}'
    a = md5_of(baseline)
    b = md5_of(current)
    parts = [f'baseline={a}', f'current={b}']
    ok = (a == b)
    if baseline_md5:
        reg = baseline_md5.strip().lower()
        parts.append(f'登记={reg}')
        if reg != a:
            # 基线本身已被改动 → 比 baseline==current 更严重
            return 'FAIL', '；'.join(parts) + '（基线 md5 ≠ 登记值：定稿件在 S5 前已被改动）'
    return ('PASS' if ok else 'FAIL'), '；'.join(parts)


def self_test():
    """反向注入：改 1 字节，断言必须 FAIL。"""
    fd, tmp_src = tempfile.mkstemp()
    os.close(fd)
    with open(tmp_src, 'wb') as fh:
        fh.write(b'S4 dinggaojian content v1\n')
    tmp_dst = tmp_src + '.tampered'
    shutil.copy(tmp_src, tmp_dst)
    with open(tmp_dst, 'r+b') as fh:
        fh.seek(0)
        fh.write(b'X')
    r_clean, _ = check(tmp_src, tmp_src)
    r_dirty, detail = check(tmp_src, tmp_dst)
    # 登记值不一致分支
    r_reg, reg_detail = check(tmp_src, tmp_src, baseline_md5='0' * 32)
    os.unlink(tmp_src)
    os.unlink(tmp_dst)
    ok = (r_clean == 'PASS' and r_dirty == 'FAIL' and r_reg == 'FAIL')
    print(f'[self-test] 未改注入={r_clean}（应 PASS）｜改1字节={r_dirty}（应 FAIL）｜'
          f'登记值不符={r_reg}（应 FAIL）')
    if r_dirty == 'FAIL':
        print(f'[self-test] 红样实测：{detail}')
    if r_reg == 'FAIL':
        print(f'[self-test] 登记值分支实测：{reg_detail}')
    print(f'[self-test] 结论：{"可失败成立（非恒真式）" if ok else "★ 断言未按预期变红，按 R-2 记 FAIL"}')
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--baseline')
    ap.add_argument('--current')
    ap.add_argument('--baseline-md5')
    ap.add_argument('--out')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not (a.baseline and a.current):
        ap.error('需 --baseline 与 --current（或用 --self-test）')
    concl, detail = check(a.baseline, a.current, a.baseline_md5)
    row = ['Md-S5-1', '审校件对定稿件 diff=0（S5 只出意见不改稿）',
           '现测md5==基线md5（且基线==登记值）', concl, detail]
    print(','.join(row))
    if a.out:
        write_header = not os.path.exists(a.out)
        with open(a.out, 'a', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh)
            if write_header:
                w.writerow(['编号', '断言', '期望', '结论', '实测'])
            w.writerow(row)
    return 0 if concl == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
