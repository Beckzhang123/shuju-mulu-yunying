#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-107 修订 patch（QC FAIL 必改 D1–D3 ＋ D4 补注）

模式：增量 patch —— 以 `fec24fd` 的产物为基线，只改「比对面／备注」两列的指定单元格，
不重跑抽取逻辑、不动裁定值列、不动 R2/R3 与快照。

D1  16 键的 S6 指针：环节8 全落「人工裁决」sheet，该 sheet 无「候选L4」列（叫「涉及候选」）。
    按「涉及候选 含裁定值」机械判定锚点：14 键改指 `人工裁决.涉及候选`；
    2 键（lq_auth_amount 涉及候选=「—」、CBS_CEB_PURPOSE 涉及候选=「付款用途信息」≠裁定值）
    无锚点 → 写「S6：无锚点，裁定值仅 S7-9 落位」（catalog-lead 拍板口径，不采 ③/⑤ 改指）。
D2  观察 1/2 比对面：「(应无该名)」与现版产物矛盾（环节8「复核建议」实存该名）→
    改为可取证断言「③…L4逻辑实体名称 无该名新建行｜⑤…逻辑实体名称 无该名新建行」。
D3  观察 4 备注：「④说明页已登记」不实（④「填写说明」无该内容）→ 改指
    ①数据资产盘点「数据源概要」第 5 行「备注」。
D4  观察 4 备注补「8」聚合口径：④该库 50 行＝42+8、画像 64 表＝55+9。

产出：原地重写 输入/拍板卡测试替身_MUL98.csv ＋ 审计/MUL-107_D1-D3_修订diff清单.csv
断言：仅目标单元格变化；裁定值列零改动；行数/键序不变；S6 指针在目标 sheet 实存。
"""
import csv
import hashlib
import io
import os
import subprocess
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
BASE_COMMIT = "fec24fd"
TD_REL = "20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"
TD = os.path.join(ROOT, TD_REL)
DIFF_OUT = os.path.join(ROOT, "20261107_E2E三轮测试/审计/MUL-107_D1-D3_修订diff清单.csv")
MOUNT_XLSX = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx")

BASE_MD5 = "b6906a0e401ab9109536cd860dc4e665"   # fec24fd 版，QC 记录值

OLD_S6 = "环节8_挂接方案_财务管理.xlsx·候选L4"
NEW_S6 = "环节8_挂接方案_财务管理.xlsx·人工裁决.涉及候选"
NO_ANCHOR_S6 = "S6：无锚点，裁定值仅 S7-9 落位"

# 无锚点二键（机械判定，见 load_anchors；此处为断言预期值）
EXPECT_NO_ANCHOR = {"e_tax_manage.lq_auth_amount", "CMB_CPS.CBS_CEB_PURPOSE"}

D2_FACE = ("③L4L5变更申请_财务管理.xlsx·变更申请明细.L4逻辑实体名称 无该名新建行"
           "｜⑤逻辑实体导入_L4新增_财务管理.xlsx·逻辑实体.逻辑实体名称 无该名新建行")

D3_D4_NOTE = ("库级观察：8 表取少数系统名（「8」聚合口径：④该库 50 行＝42+8；画像 64 表＝55+9），零改写；"
              "双名口径真实载体＝①数据资产盘点「数据源概要」序号 5（RETAIL_FRA_NB）行「备注」"
              "（原文：所属业务系统=环节3-4画像该库多数面（55表）；本库上游双系统名（待终审）…（9表））")


def git_show_bytes(commit, rel):
    r = subprocess.run(["git", "-C", ROOT, "show", f"{commit}:{rel}"],
                       capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git show 失败：{commit}:{rel}\n{r.stderr.decode('utf-8', 'replace')}")
    return r.stdout


def load_anchors():
    """环节8「人工裁决」：库.表 → 涉及候选（并校验表头列名实存）"""
    wb = openpyxl.load_workbook(MOUNT_XLSX, data_only=True, read_only=True)
    ws = wb["人工裁决"]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(x).strip() if x is not None else "" for x in rows[0]]
    assert "涉及候选" in header, f"人工裁决 sheet 无「涉及候选」列：{header}"
    assert "候选L4" not in header, "人工裁决 sheet 意外含「候选L4」列——D1 前提需复核"
    idx = header.index("涉及候选")
    anchors = {}
    for r in rows[1:]:
        if r[0] is None:
            continue
        anchors[f"{r[0]}.{r[1]}"] = str(r[idx] or "").strip()
    wb.close()
    return anchors, header


def main():
    base = git_show_bytes(BASE_COMMIT, TD_REL)
    base_md5 = hashlib.md5(base).hexdigest()
    assert base_md5 == BASE_MD5, f"基线 md5 不符：{base_md5} ≠ {BASE_MD5}"

    rows = list(csv.DictReader(io.StringIO(base.decode("utf-8-sig"))))
    fieldnames = list(rows[0].keys())
    assert len(rows) == 20, len(rows)

    anchors, header = load_anchors()
    no_anchor = set()
    for r in rows:
        if r["裁定类型"] == "双名保留观察":
            continue
        cand = anchors.get(r["键(库,表)"])
        assert cand is not None, f"某键不在环节8人工裁决：{r['键(库,表)']}"
        if r["裁定值"] not in cand:
            no_anchor.add(r["键(库,表)"])
    assert no_anchor == EXPECT_NO_ANCHOR, f"无锚点集合与预期不符：{no_anchor ^ EXPECT_NO_ANCHOR}"

    diff = []
    new_rows = []
    for r in rows:
        nr = dict(r)
        key = r["键(库,表)"]
        if r["裁定类型"] in ("在册挂接", "新建实体"):
            if key in no_anchor:
                assert OLD_S6 in nr["比对面(产物文件.列名)"], key
                nr["比对面(产物文件.列名)"] = nr["比对面(产物文件.列名)"].replace(OLD_S6, NO_ANCHOR_S6, 1)
            else:
                assert OLD_S6 in nr["比对面(产物文件.列名)"], key
                nr["比对面(产物文件.列名)"] = nr["比对面(产物文件.列名)"].replace(OLD_S6, NEW_S6, 1)
            if nr["比对面(产物文件.列名)"] != r["比对面(产物文件.列名)"]:
                diff.append([key, "比对面(产物文件.列名)",
                             r["比对面(产物文件.列名)"], nr["比对面(产物文件.列名)"], "D1"])
        elif key in ("候选L4:财务品牌信息", "候选L4:进项发票信息"):
            assert "应无该名" in r["比对面(产物文件.列名)"]
            nr["比对面(产物文件.列名)"] = D2_FACE
            diff.append([key, "比对面(产物文件.列名)",
                         r["比对面(产物文件.列名)"], nr["比对面(产物文件.列名)"], "D2"])
        elif key == "库:RETAIL_FRA_NB":
            nr["备注"] = D3_D4_NOTE
            diff.append([key, "备注", r["备注"], nr["备注"], "D3+D4"])
        new_rows.append(nr)

    # 零旁损：除目标单元格外，全表逐格相等
    allowed = {(d[0], d[1]) for d in diff}
    for a, b in zip(rows, new_rows):
        for c in fieldnames:
            if (a["键(库,表)"], c) in allowed:
                continue
            assert a[c] == b[c], f"旁损：{a['键(库,表)']} / {c}"
    # 裁定值列零改动（显式复核）+ 键序不变
    assert [x["键(库,表)"] for x in rows] == [x["键(库,表)"] for x in new_rows]
    assert all(a["裁定值"] == b["裁定值"] for a, b in zip(rows, new_rows))
    assert all(a["裁定类型"] == b["裁定类型"] for a, b in zip(rows, new_rows))
    assert all(a["归属路径L1/L2"] == b["归属路径L1/L2"] for a, b in zip(rows, new_rows))

    # 写出（与 build 脚本同口径：utf-8-sig + LF）
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    w.writeheader()
    w.writerows(new_rows)
    out = buf.getvalue().encode("utf-8-sig")
    with open(TD, "wb") as f:
        f.write(out)

    with open(DIFF_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w2 = csv.writer(f, lineterminator="\n")
        w2.writerow(["键", "列", "旧值", "新值", "对应裁定项"])
        w2.writerows(diff)

    new_md5 = hashlib.md5(out).hexdigest()
    print(f"基线 {BASE_COMMIT} md5={base_md5} → 修订版 md5={new_md5}")
    print(f"变更单元格 {len(diff)} 个：D1 {sum(1 for d in diff if d[4]=='D1')}"
          f"（改指 {len(diff)-2-2-1}+注明 2）｜D2 2｜D3+D4 1")
    print(f"无锚点键：{sorted(no_anchor)}")
    print(f"人工裁决表头：{header[:8]}")
    print(f"diff 清单：{DIFF_OUT}")


if __name__ == "__main__":
    main()
