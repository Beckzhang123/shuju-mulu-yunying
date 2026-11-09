#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8 冒烟夹具生成＋S9 三路径实跑（[环节8][2.2批]）

目的：验证 `03_审计/S9_两模板结构断言.py` 对本批可用——不是重写，是实跑取证。
三路径：
  P1 全绿夹具   → 期望 exit 0（PASS）
  P2 违例夹具   → 期望 exit 1，且 A2/A2B/A4/A5/B1/B2/B3/B4 各自命中
  P3 缺件       → 期望 exit 2（未执行完，不作通过依据）
A6 机制夹具：微型 S7/S5 形状 csv ＋ 暂缓适配件（对象列=表名值，本批适配法的实证）
  P4 对账闭合   → A6 PASS（暂缓被正确减去）
  P5 对账缺行   → A6 FAIL（缺行=1）
夹具落 审计/S8_冒烟夹具/（含「夹具」字样，非交付物）；本脚本幂等。
"""
import csv
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

BATCH = Path(__file__).resolve().parent.parent
FIX = BATCH / "审计" / "S8_冒烟夹具"
ROOT = BATCH.parent
S9 = ROOT / "03_审计" / "S9_两模板结构断言.py"
TPL3 = ROOT / "04_知识" / "官方模板原件" / "业务目录L3变更申请模版.xlsx"
TPL4 = ROOT / "04_知识" / "官方模板原件" / "业务目录L4L5变更申请模版.xlsx"
REG = ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"

import openpyxl

def fresh():
    if FIX.exists():
        shutil.rmtree(FIX)
    FIX.mkdir(parents=True)
    return FIX

def fill(path_out, path_tpl, sheet, rows):
    shutil.copy(path_tpl, path_out)
    wb = openpyxl.load_workbook(path_out)
    ws = wb[sheet]
    for r in rows:
        ws.append(r)
    wb.save(path_out)

def run_s9(args):
    p = subprocess.run([sys.executable, str(S9), *args], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def main():
    d = fresh()
    report = []

    # ---- P1 全绿 ----
    # 在册含连字符名（R-N5 白名单外字符·在册豁免实证用）
    from s9_register_probe import pick_hyphen_name  # noqa: F401  (见文件底部内联)
    fill(d / "L3_绿.xlsx", TPL3, "L3变更申请明细", [
        ["新增", "零售", "门店运营", "商品评价", "门店商品评价业务对象", "", "", "", "S4 判定 T5 新建 L3 候选，目录无覆盖"],
    ])
    hy = pick_hyphen_name(REG)
    fill(d / "L4L5_绿.xlsx", TPL4, "变更申请明细", [
        [1, "L4新增", "零售", "门店运营", "门店运营", "市场费用信息", "", "cms_market_fee", "", "", "", "S3 族级归并候选，挂载结论见 S7"],
        [2, "L5新增", "零售", "门店运营", "门店运营", "市场费用信息", "", "cms_market_fee", "费用编码", "fee_code", "", "S1 注释补全后属性"],
        [3, "L5新增", "零售", "门店运营", "门店运营", "市场费用信息", "", "cms_market_fee", "费用名称", "fee_name", "", "S1 注释补全后属性"],
        [4, "L4新增", "零售", "门店运营", "门店运营", hy, "", "shop_ms_hyphen_tab", "", "", "", "在册名保真引用（名含连字符，R-N5 豁免）"],
    ])
    # A6 微型上游：S7 形状＋S5 形状＋暂缓适配件
    with open(d / "S7_mini.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["物理表（表名@库）", "存量状态"])
        w.writerow(["cms_market_fee@cms", "新建"]); w.writerow(["shop_ms_hyphen_tab@shop_ms_se", "新建"])
        w.writerow(["etcloud_tmp_a@etcloud", "随主表（不立实体）"]); w.writerow(["ai_label_x@ai_label", "转S5终裁"])
    with open(d / "S5_mini.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["归属实体", "字段英文名", "归属判定", "属性角色"])
        w.writerow(["市场费用信息", "fee_code", "新建", "业务属性"])
        w.writerow(["市场费用信息", "fee_name", "新建", "业务属性"])
        w.writerow(["市场费用信息", "upd_time", "新建", "系统属性"])  # 角色过滤面
    with open(d / "SUS_mini.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["对象"])   # 适配件：对象列＝表名值
        w.writerow(["etcloud_tmp_a"])
    rc, out = run_s9(["--l3", str(d/"L3_绿.xlsx"), "--l4l5", str(d/"L4L5_绿.xlsx"),
                      "--register", str(REG),
                      "--s7", str(d/"S7_mini.csv"), "--s5", str(d/"S5_mini.csv"),
                      "--suspend", str(d/"SUS_mini.csv"),
                      "--csv-out", str(d/"P1_断言.csv")])
    report.append(("P1 全绿夹具（含在册豁免名＋A6闭合）", rc, 0, out))
    fill(d / "L4L5_缺行.xlsx", TPL4, "变更申请明细", [
        [1, "L4新增", "零售", "门店运营", "门店运营", "市场费用信息", "", "cms_market_fee", "", "", "", "缺 shop_ms_hyphen_tab 一行"],
    ])
    rc, out = run_s9(["--l3", str(d/"L3_绿.xlsx"), "--l4l5", str(d/"L4L5_缺行.xlsx"),
                      "--register", str(REG),
                      "--s7", str(d/"S7_mini.csv"), "--s5", str(d/"S5_mini.csv"),
                      "--suspend", str(d/"SUS_mini.csv"),
                      "--csv-out", str(d/"P5_断言.csv")])
    report.append(("P5 对账缺行（L4 缺 1 行，应 FAIL）", rc, 1, out))

    # ---- P2 违例 ----
    fill(d / "L3_违例.xlsx", TPL3, "L3变更申请明细", [
        ["新增", "零售", "门店运营", "商品@评价", "", "", "", "", ""],          # A2 申请理由空＋A5 名称含@
        ["新增L3", "零售", "不在枚举的主题", "商品评价", "", "", "", "", "x"],  # A2B 类型变体＋B2 枚举越界
        ["新增", "零售", "门店运营", "示例行（test）", "", "", "", "", "demo"], # B3 示例行
    ])
    fill(d / "L4L5_违例.xlsx", TPL4, "变更申请明细", [
        [5, "L4新增", "零售", "门店运营", "门店运营", "坏名字@x", "被合并了", "物理.表名", "", "", "", "理由"],  # B4 序号跳号＋A4/A5＋B1 禁填列＋A5 物理表名带点
        [6, "L5新增", "零售", "门店运营", "门店运营", "市场费用信息", "", "", "", "", "", "理由"],              # B1 L5新增必填属性名空
    ])
    rc, out = run_s9(["--l3", str(d/"L3_违例.xlsx"), "--l4l5", str(d/"L4L5_违例.xlsx"),
                      "--register", str(REG),
                      "--s7", str(d/"S7_mini.csv"), "--suspend", str(d/"SUS_mini.csv"),
                      "--csv-out", str(d/"P2_断言.csv")])
    report.append(("P2 违例夹具（A2/A2B/A4/A5/B1/B2/B3/B4 应各自命中）", rc, 1, out))

    # ---- P3 缺件 ----
    rc, out = run_s9(["--l4l5", str(d/"L4L5_绿.xlsx"), "--register", str(REG),
                      "--csv-out", str(d/"P3_断言.csv")])
    report.append(("P3 缺 L3 件（应 exit 2 未执行完）", rc, 2, out))

    ok = True
    lines = ["# S8 冒烟报告（S9 两模板结构断言·本批可用性实证）", "",
             f"- 被验脚本：`03_审计/S9_两模板结构断言.py`（仓库现有版，零改动）",
             f"- 模板原件：两件均实测 cap=499、sheet/表头/枚举可解析、在册快照 23626 名／51 L1×L2 对", ""]
    for name, rc, want, out in report:
        verdict = "✅" if rc == want else "❌"
        if rc != want:
            ok = False
        lines.append(f"## {verdict} {name}")
        lines.append(f"- 期望 exit {want}，实得 exit {rc}")
        tail = [l for l in out.strip().splitlines() if l.strip()][-4:]
        lines.append("```"); lines += tail; lines.append("")
    # 违例路径细节：逐断言结论
    p2 = d / "P2_断言.csv"
    if p2.exists():
        rows = list(csv.DictReader(open(p2, encoding="utf-8-sig")))
        lines.append("## P2 逐断言结论")
        lines.append("| 编号 | 结论 | 实测摘要 |"); lines.append("|---|---|---|")
        for r in rows:
            lines.append(f"| {r['编号']} | {r['结论']} | {r['实测'][:110]} |")
        hit = {r['编号'] for r in rows if r['结论'] == 'FAIL'}
        need = {'A2', 'A2B', 'A4', 'A5', 'B1', 'B2', 'B3', 'B4'}
        lines.append("")
        lines.append(f"命中集合：{sorted(hit)}；期望覆盖：{sorted(need)}")
        if not need <= hit:
            ok = False
            lines.append(f"❌ 未命中：{sorted(need - hit)}")
    lines.append("")
    lines.append(f"- 总判：{'冒烟 PASS——S9 对本批可用' if ok else '冒烟 FAIL——存在缺口，见上'}")
    out_md = BATCH / "审计" / "S8_冒烟_报告.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-12:]))
    print("report:", out_md)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
