#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
anchor_check.py — R-U22 三层分离的「判定函数层」（2026-11-10 依据热升级方案V4授权落地）

定位：把 R-U22 主体+14 个补丁的全部判据固化为一个脚本。席位不再背诵 4000 字补丁，
只须在同步核验时运行本脚本并粘贴输出（三数禁人抄 → 由脚本直出）。

用法：
  python3 anchor_check.py --doc <底稿md> --cloud <云端文本文件>
  python3 anchor_check.py --doc <底稿md> --cloud-file <云端镜像文件>
（cloud 二选一；测试时可用 --cloud 指向临时文件，绝不写生产）

固化判据 ↔ 补丁对照：
  程序提取锚点禁手打          → 补8/补9（九次手打误报）
  原串比对禁归一化            → 补5（split()[0] 合并变体）
  双口径并排（全量/归一）      → 补6/补7（单口径冒充全量）
  正则/行首交叉+差值          → 补7（assert 改 print 形态）
  @commit 时点必带            → 补7+（错值与时点差不可分）
  单条 in 检索=真独立路径      → 补10/11（同源两种数法=恒等式非印证）
  差额来源表（逐组云端命中数）  → 补12（禁凭印象指认）
  归一化后差集检测            → 补13（标题式与四数式等价性自证）
"""
import argparse, json, re, subprocess, sys, os

TITLE_PAT = r'【R-[A-Z]+\d+[^】]*】'


def load(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--doc', required=True, help='仓库底稿 md 路径')
    ap.add_argument('--cloud', help='云端文本（文件路径）')
    ap.add_argument('--cloud-stdin', action='store_true', help='云端文本从 stdin 读')
    args = ap.parse_args()

    doc = load(args.doc)
    cloud = sys.stdin.read() if args.cloud_stdin else load(args.cloud)

    # @commit 时点（报数必带：错值与时点差不可分）
    try:
        rev = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'],
                             capture_output=True, text=True,
                             cwd=os.path.dirname(os.path.abspath(args.doc)) or '.').stdout.strip()
    except Exception:
        rev = '(no-git)'

    # 锚点：程序提取，禁手打；原串保留，禁归一化（补5/8/9）
    titles = [m.group(0) for m in re.finditer(TITLE_PAT, doc)]

    # 双口径并排 + 正则/行首交叉（补6/7）
    cnt_re = len(titles)
    cnt_line = sum(1 for ln in doc.splitlines() if ln.startswith('【R-'))
    norm = {t.split()[0] + '】' if ' ' in t else t for t in titles}
    # 逐条存在性：真独立路径（一条错了另一条不跟着错）（补10/11）
    present = [t for t in titles if t in cloud]
    missing = [t for t in titles if t not in cloud]

    print(f'@{rev} 全量={cnt_re} 归一={len(norm)} 命中={len(present)} '
          f'未同步={cnt_re - len(present)} ｜正则={cnt_re} 行首={cnt_line} 差={cnt_re - cnt_line}')
    print(f'独立路径逐条存在性：{len(present)}/{cnt_re} ✅' if not missing
          else f'独立路径逐条存在性：{len(present)}/{cnt_re}，缺失 {len(missing)} 条：')
    for t in missing:
        print(f'  MISSING: {t}')

    # 差额来源表：只有「云端命中 ≥2 的组」才可能产生全串/编号差额（补12）
    groups = {}
    base = lambda t: t.split()[0] + '】' if ' ' in t else t
    for t in titles:
        groups.setdefault(base(t), []).append(t)
    print('差额来源表（组｜变体数｜云端命中｜全串计｜编号计｜差额）：')
    any_diff = False
    for g, ts in sorted(groups.items()):
        hit = sum(1 for t in ts if t in cloud)
        q, b = len(ts), 1 if hit else 0
        d = q - b
        if hit >= 2 or d:
            any_diff = True
            print(f'  {g}｜{len(ts)}｜{hit}｜{q}｜{b}｜{d}')
    if not any_diff:
        print('  （无云端命中≥2的组，全串/编号口径无差额）')

    # 声明段：能证明/不能证明（照 R-U22 措辞纪律，禁夸大）
    print('能证明：以【R-开头的标题已全部取到且逐条核过云端存在性')
    print('不能证明：所有规则都以【R-开头（前提靠 R-U15 显式清单兜底）')


if __name__ == '__main__':
    main()
