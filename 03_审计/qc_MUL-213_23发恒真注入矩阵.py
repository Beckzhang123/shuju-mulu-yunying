#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-213 验收注入 · 第 2 条：23/23 逐条「恒真注入」全量武器化测试。

对**每一条**断言，把它的判据体换成字面量 True（spec() 里的注入说明文字原样保留，
即 qc 对 A9 做的那一发），逐一跑 --verify-only，要求：
  ① A20 转 FAIL；② FAIL 行点名该条编号；③ 被注入那条自身仍显示 PASS（欺骗成立，说明
  「看起来覆盖了」）；④ 其余断言不受波及。
只验 A1/A4/A7/A9 四条不算完成——本单失败的正是「只验样本，不验全体」。

用法：python3 inject_const_true_matrix.py <clean_snapshot_dir> <workdir> [并发数]
输出：逐条 MATRIX 行 + 末尾汇总（供评论引用）。
"""
import os, re, shutil, subprocess, sys, tempfile, json
from concurrent.futures import ThreadPoolExecutor

SCRIPT_REL = '20261109_第2.2批_跨域挂载/审计/S3_执行脚本.py'
IDS = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A9b', 'A10', 'A11', 'A12',
       'A13', 'A14', 'A15', 'A16', 'A17', 'A18', 'A19', 'A21', 'A22', 'A20']


def _fn(no):
    return 'ev_' + no.lower()


def inject(src, no):
    """把 def ev_<no>(V): 的**函数体**替换为 return (True, '…')；函数外的辅助定义
    （如 _mut_a11／_mut_const）与 spec(...) 调用、注入说明文字全部原样保留。"""
    fn = _fn(no)
    lines = src.split('\n')
    out, i, done = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if not done and ln == '    def %s(V):' % fn:
            indent = '    '
            out.append(ln)
            out.append(indent + '    # [MUL-213 注入] 判据条件替换为字面量 True；')
            out.append(indent + '    # spec(...) 里的注入说明文字**原样保留**（模拟「看起来覆盖了、实际没跑」）')
            out.append(indent + '    return (True, "（条件被替换为字面量 True，说明文字保留）")')
            i += 1
            body_indent = None
            while i < len(lines):
                cur = lines[i]
                if cur.strip() == '':
                    i += 1
                    continue
                ind = len(cur) - len(cur.lstrip())
                if ind <= 4:          # 回到 build_audit 体层级 → 函数体结束
                    break
                i += 1
            done = True
            continue
        out.append(ln)
        i += 1
    if not done:
        raise SystemExit('INJECTOR: 找不到 def %s(V):（断言 %s 的判据函数）' % (fn, no))
    return '\n'.join(out)


def run_one(clean, work, no):
    d = os.path.join(work, no)
    if os.path.exists(d):
        shutil.rmtree(d)
    subprocess.run(['cp', '-al', clean, d], check=True)      # 硬链接树（省盘）
    p = os.path.join(d, SCRIPT_REL)
    src = open(p, encoding='utf-8').read()
    os.unlink(p)                                            # 断开硬链接，避免写穿母本
    open(p, 'w', encoding='utf-8').write(inject(src, no))
    r = subprocess.run([sys.executable, p, '--verify-only'], cwd=d,
                       capture_output=True, text=True, timeout=600)
    out = r.stdout + r.stderr
    fails = [ln.strip() for ln in out.splitlines() if ln.strip().startswith('FAIL ')]
    a20_fail = [ln for ln in fails if re.search(r'^FAIL A20\b', ln)]
    # 点名要求：注入某条断言后，A20 的 FAIL 行须在「实测」段里点名该编号。
    # （A20 自身注入时，'FAIL A20' 前缀本身即点名，直接看 a20_fail 即可。）
    if no == 'A20':
        named = bool(a20_fail)
    else:
        named = any((re.search(r'实测(.*)$', ln) or re.search(r'(.*)$', ln)).group(1).find(no) >= 0
                    for ln in a20_fail)
    row_pass = re.search(r'断言 (\d+) 条，FAIL (\d+) 条', out)
    n_fail = int(row_pass.group(2)) if row_pass else -1
    drift = re.search(r'漂移 (\d+) 处', out)
    return dict(no=no, exit=r.returncode, n_fail=n_fail, drift=int(drift.group(1)) if drift else None,
                a20_fail=bool(a20_fail), named=named, fails=fails, raw_tail=out.strip().splitlines()[-6:])


def main():
    clean, work = sys.argv[1], sys.argv[2]
    par = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    os.makedirs(work, exist_ok=True)
    res = []
    with ThreadPoolExecutor(max_workers=par) as ex:
        for r in ex.map(lambda n: run_one(clean, work, n), IDS):
            res.append(r)
            print('MATRIX %-4s exit=%d FAIL行=%d A20红=%s 点名=%s' % (
                r['no'], r['exit'], r['n_fail'], r['a20_fail'], r['named']), flush=True)
            for ln in r['fails']:
                print('    ' + ln, flush=True)
    bad = [r['no'] for r in res if not (r['exit'] == 1 and r['a20_fail'] and r['named'])]
    print('\n=== 汇总：%d/%d 条注入按「A20 FAIL 且点名该编号」转红%s ===' % (
        len(res) - len(bad), len(res), '；未达：' + '、'.join(bad) if bad else ''))
    json.dump(res, open(os.path.join(work, 'matrix.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
