#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-304 / ADJ-140 命名卡落件·执行脚本（2.2批终态补件·收尾版）
================================================================
撞单背景（2026-11-11 03:1x 实测）:
  并发单 MUL-306 已先行落件并提交（76730e5 改名302格＋卷3首次补落＋声明订正；
  2f6c0f4 md5清单 2.2 四行刷新）。其执行序=先复制后改名，批次面/交付面两件卷3
  各自 openpyxl 再序列化（docProps 时间戳分异），提交态逐字节相等被破坏：
    批次面卷3 md5=f7702d96… ≠ 交付面卷3 md5=8365adeb…（违反验收④/R-U15 ④=⑤）
  本单 apply 幂等门检出该现场（旧串 0/272 且非本单产物），零改动中止防重复施工。
本脚本实际执行（剩余缺口收尾）:
  步1' 卷3 逐字节补落收尾：byte-copy 交付面卷3 → 批次面卷3（先改名后补落序，
       交付面零改动，清单卷3 行 8365adeb 本就等于交付面现值，无需再刷）。
  断言: 两面逐字节相等；批次面卷3 旧串0/新串30、明细32行、序号1..32、三页齐备；
        md5清单 2.2 四行 md5 与现算相符；清单 21 行。
  注: 步2（272格枚举改名）由 MUL-306 以 302 格超集落件（其留痕=审计/改名落件_MUL-306.csv），
      本单不再重复枚举；步3（凭证）由 MUL-306 2f6c0f4 落件，本单复验。
裁定源: 05_技能底稿/裁定台账.csv:141 ADJ-140（已生效）
幂等: 已相等态重跑 = 只读 verify，零变更。
"""
import csv
import hashlib
import json
import os
import shutil
import sys
from collections import Counter

import openpyxl

AUDIT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(AUDIT_DIR, "..", ".."))
DEL = os.path.join(ROOT, "20261109_三批两模板交付_20261110")
BAT = os.path.join(ROOT, "20261109_第2.2批_跨域挂载", "产物")
V3_DEL = os.path.join(DEL, "L4L5变更申请_第2.2批_卷3.xlsx")
V3_BAT = os.path.join(BAT, "L4L5变更申请_第2.2批_卷3.xlsx")
MD5_CSV = os.path.join(DEL, "md5清单.csv")
FIXREC_CSV = os.path.join(AUDIT_DIR, "修复记录_ADJ-140.csv")

OLD, NEW = "数据标注产线", "数据标注管理"
EXP_V3_MD5 = "8365adebbf0ba05526aacf657bb1a376"  # 交付面卷3 现值（MUL-306 改名后）
PRE_BAT_V3_MD5 = "f7702d968dd8bf80f0950ee5d1514b80"  # 修复前批次面卷3（MUL-306 版，收尾前值）
CLEAN_2_2 = {  # md5清单 2.2 四行：文件名 -> (行数列, 交付面现算 md5)
    "L3变更申请_第2.2批.xlsx": ("2", "3c3a1059a2d28f83c36e798893bf2709"),
    "L4L5变更申请_第2.2批_卷1.xlsx": ("498", "30aa4f3c573519ffa91051ef63f179c6"),
    "L4L5变更申请_第2.2批_卷2.xlsx": ("475", "cd13937939dcaf60c865b904df4978f2"),
    "L4L5变更申请_第2.2批_卷3.xlsx": ("32", "8365adebbf0ba05526aacf657bb1a376"),
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def counts(path):
    wb = openpyxl.load_workbook(path)
    o = n = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    if OLD in c.value:
                        o += 1
                    if NEW in c.value:
                        n += 1
    return o, n, wb


def check_v3(path, tag):
    o, n, wb = counts(path)
    assert o == 0, f"[{tag}] 旧串 {o} != 0"
    assert n == 30, f"[{tag}] 新串 {n} != 30"
    assert wb.sheetnames == ["变更申请明细", "填写说明", "移出至暂缓"], f"[{tag}] 三页失配 {wb.sheetnames}"
    ws = wb["变更申请明细"]
    nrow = sum(1 for r in ws.iter_rows(min_row=2) if any(c.value not in (None, "") for c in r))
    assert nrow == 32, f"[{tag}] 明细行 {nrow} != 32"
    seq = [v[0] for v in ws.iter_rows(min_row=2, min_col=1, max_col=1, values_only=True) if v[0] not in (None, "")]
    assert len(seq) == nrow and all(s == i + 1 for i, s in enumerate(seq)), f"[{tag}] 序号非 1..{nrow} 连续"
    return {"旧串": o, "新串": n, "明细行": nrow, "序号": f"1..{nrow}", "三页": "齐备"}


def check_credentials():
    with open(MD5_CSV, encoding="utf-8", newline="") as f:
        # 行尾 \r 容忍：master 现盘清单经他批重写后混入 CRLF（0b29652 起），值面核对不受行尾影响
        lines = [l.rstrip("\r") for l in f.read().split("\n") if l.strip()]
    assert len(lines) == 21, f"md5清单 行数 {len(lines)} != 21"
    for name, (cnt, m) in CLEAN_2_2.items():
        ln = next(l for l in lines if l.split(",")[0] == name)
        parts = ln.split(",")
        assert parts[1] == cnt, f"清单 {name} 行数列 {parts[1]} != {cnt}"
        assert parts[2] == m == md5(os.path.join(DEL, name)), f"清单 {name} md5 与现算不等"
    return {"清单行数": 21, "2.2四行": "md5==现算·行数列在位"}


def verify():
    v_del = check_v3(V3_DEL, "交付面卷3")
    v_bat = check_v3(V3_BAT, "批次面卷3")
    m_del, m_bat = md5(V3_DEL), md5(V3_BAT)
    assert m_del == m_bat == EXP_V3_MD5, f"卷3 两面不等或非预期值: del={m_del} bat={m_bat}"
    assert os.path.getsize(V3_DEL) == os.path.getsize(V3_BAT)
    cred = check_credentials()
    print(f"[verify] 卷3 两面逐字节相等 md5={m_del} ✓ {json.dumps(v_bat, ensure_ascii=False)}")
    print(f"[verify] 凭证 {json.dumps(cred, ensure_ascii=False)} ✓")
    return {"v3_md5": m_del, "v3_size": os.path.getsize(V3_DEL)}


def apply():
    m_del, m_bat = md5(V3_DEL), md5(V3_BAT)
    if m_del == m_bat == EXP_V3_MD5:
        print("[幂等] 已相等态：零变更，仅复跑断言")
        return verify()
    assert m_del == EXP_V3_MD5, f"交付面卷3 md5 {m_del} != 预期 {EXP_V3_MD5}（源被并发改动，中止）"
    assert m_bat == PRE_BAT_V3_MD5, f"批次面卷3 md5 {m_bat} != 收尾前值 {PRE_BAT_V3_MD5}（现场非预期，中止）"
    shutil.copyfile(V3_DEL, V3_BAT)  # byte-copy，禁任何内容改写
    assert md5(V3_DEL) == md5(V3_BAT) == EXP_V3_MD5, "copy 后逐字节断言失败"
    print(f"[步1'] 卷3 byte-copy 收尾 ✓ 前值 {m_bat} → 后值 {md5(V3_BAT)}（交付面零改动）")
    info = verify()
    write_fixrec(m_bat, info)
    return info


def write_fixrec(pre_md5, info):
    if os.path.exists(FIXREC_CSV):
        print("[修复记录] 已存在，幂等跳过")
        return
    rows = [
        ["1", "撞单检测", "MUL-306 已先行落件，本单 apply 零改动中止",
         "批次面/交付面 2.2 全部 8 件",
         "本单预判现场：7 件旧串 272 格（02:5x 巡检态）",
         "实测旧串 0、新串 302（MUL-306 76730e5/2f6c0f4 已提交）",
         "幂等门（AS-20）：检出旧串 0/272 且非本单产物 → 禁重复施工，转收尾模式"],
        ["2", "步1'", "卷3 逐字节补落收尾（byte-copy）",
         "20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷3.xlsx",
         f"md5={pre_md5}（MUL-306 先复制后改名·两件再序列化分异·逐字节相等被破坏）",
         f"md5={info['v3_md5']}（与交付面逐字节相等·交付面零改动）",
         "验收④＋R-U15 ④=⑤同集；源=交付面卷3（535dc34 引入·7cd81cd5 为改名前值）；清单卷3 行 8365adeb 与后值一致，无需再刷"],
        ["3", "登记移交", "范围外旧串残留（不动手）",
         "20261109_第2.2批_跨域挂载/产物/S7_挂载方案_三档.xlsx",
         "「数据标注产线」8 格命中", "未改动（清单外禁扩大）",
         "移交 catalog-lead 转下轮质检派修"],
        ["4", "登记移交", "MUL-304 vs MUL-306 口径差（lead 覆核）",
         "—", "本单派单：272 格（批次面无卷3）·声明只改两处·不补 2.5 七行（ADJ-140②收窄）",
         "MUL-306 实落：302 格（含批次面卷3）·声明三处订正·补 2.5 七行（ADJ-140②全量）",
         "两单并发派发所致；MUL-306 落件与 ADJ-140 台账全文一致，是否追认收窄口径作废由 catalog-lead 裁定"],
    ]
    with open(FIXREC_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["序号", "环节", "动作", "对象", "前值", "后值", "字段证据/依据"])
        w.writerows(rows)
    print(f"[修复记录] 修复记录_ADJ-140.csv 落盘 {len(rows)} 条 ✓")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    info = apply() if mode == "apply" else verify()
    print("SUMMARY_JSON=" + json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
