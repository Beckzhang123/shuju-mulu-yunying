#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-119 · C维持199表 S9修复3 构建脚本（幂等：重跑零变更）

必改 A（致命）：④ 整件回退至 3fde86b —— 6 列、字段类型=「未知」5,627/5,627、md5 12276889
必改 B（重要）：⑤ 恢复 10 行「源英文名忠实转写」第 9 列；暂缓清单 232 → 222

用法：python3 "20261109_C维持199表全流程/审计/S9修复3_构建_MUL119.py"
"""
import csv
import io
import os
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL = f"{TDIR}/产物/四模板"
F4 = "④业务表挂载目录输入_C维持199.xlsx"
F5 = "⑤逻辑实体导入_L4新增_C维持199.xlsx"
ZAN = f"{TDIR}/产物/暂缓清单_C维持199.csv"
D3 = f"{TDIR}/审计/修复明细_D3_名称冒充45行.csv"
RECORD = f"{TDIR}/审计/修复执行记录_MUL119_C维持199.csv"
META = f"{TDIR}/输入/C维持199表_元数据.csv"
SRC_TPL = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
BASE_FIX4 = "3fde86b"      # ④ 回退目标
BASE_FIX2 = "2d89806"      # ③/⑤/暂缓 基线（本轮之前）

os.chdir(REPO)
changed_log = []


def git_blob(commit, rel):
    return subprocess.run(["git", "show", f"{commit}:{rel}"], capture_output=True, check=True).stdout


def read_meta_cn():
    """(数据库名, 表名, 字段英文名) -> 字段中名"""
    out = {}
    for m in csv.DictReader(open(META, encoding="utf-8-sig")):
        out[(str(m["数据库名"]), str(m["表名"]), str(m["字段英文名"]))] = str(m["字段中名"] or "").strip()
    return out


def parse_src(note):
    """'来源 ECOLOGY.BIP_FA_CATEGORY' -> ('ECOLOGY','BIP_FA_CATEGORY')"""
    s = str(note or "").split("｜")[0].strip()
    if s.startswith("来源 "):
        s = s[3:].strip()
    if "." not in s:
        return None, None
    a, b = s.split(".", 1)
    return a.strip(), b.strip()


def restore_10():
    """⑤ 数据属性中文名称恢复 10 行；返回修复记录行"""
    rows = list(csv.DictReader(open(D3, encoding="utf-8-sig")))
    targets = [r for r in rows
               if str(r["修前数据属性中文名称"]).strip()
               and str(r["修前数据属性中文名称"]) == str(r["元数据字段中名（源值）"])]
    assert len(targets) == 10, f"待恢复行应为 10，实测 {len(targets)}"

    meta_cn = read_meta_cn()
    path5 = f"{TPL}/{F5}"
    wb = openpyxl.load_workbook(path5)
    ws = wb["逻辑实体"]
    recs = []
    dirty = False
    for idx, r in enumerate(targets, 1):
        xr = int(r["修后行号"])
        target = str(r["修前数据属性中文名称"])
        db, tb = parse_src(r["来源备注"])
        field = str(r["逻辑属性名称"])
        # 行身份核验
        assert str(ws.cell(xr, 2).value) == r["逻辑实体名称"], (xr, "实体不符")
        assert str(ws.cell(xr, 10).value) == target, (xr, "英文名不符")
        # 字段源核验
        src = meta_cn.get((db, tb, field))
        assert src == target, (db, tb, field, "源字段中名", src, "≠", target)
        before = ws.cell(xr, 9).value
        if before == target:
            state = "已就位（幂等跳过）"
        else:
            assert before in (None, ""), (xr, "修前非空：", before)
            ws.cell(xr, 9).value = target
            dirty = True
            state = "已恢复"
            changed_log.append(f"⑤ 行{xr} 第9列 {before!r}->{target!r}")
        # 记录值固定为任务起点（2d89806）状态，保证重跑记录逐字节一致
        rec_before = ""
        recs.append(["B", idx, "⑤逻辑实体", f"第{xr}行({r['逻辑实体名称']}/{field})",
                     "数据属性中文名称(第9列)", rec_before, target,
                     "qc §5.2 外源原值忠实转写，非名称冒充",
                     f"{META} {db}.{tb}.{field} 字段中名={src}（来源标记=原值）；2d89806 修前={r['修前数据属性中文名称']}",
                     "已恢复"])
    if dirty:
        wb.save(path5)
    print(f"[⑤] 目标 10 行，写入 {sum(1 for x in recs if x[-1]=='已恢复')} 行，文件{'已保存' if dirty else '未变'}")
    return recs


def revoke_zan():
    """暂缓清单撤销 10 行 D3 登记；按内容键删除，保原始行字节"""
    rows = list(csv.DictReader(open(D3, encoding="utf-8-sig")))
    targets = [r for r in rows
               if str(r["修前数据属性中文名称"]).strip()
               and str(r["修前数据属性中文名称"]) == str(r["元数据字段中名（源值）"])]
    want = []
    for r in targets:
        db, tb = parse_src(r["来源备注"])
        want.append((db, tb, str(r["逻辑属性名称"])))

    raw = open(ZAN, "r", encoding="utf-8-sig", newline="").read()
    lines = raw.splitlines(keepends=True)
    recs = []
    keep = [lines[0]]
    removed = 0
    for line in lines[1:]:
        cells = next(csv.reader([line]))
        key = (cells[1], cells[2], cells[3]) if len(cells) >= 8 else None
        if key in want and "名称冒充" in cells[6]:
            want.remove(key)
            removed += 1
            keep.append(None)  # 占位保持顺序无关，稍后剔除
            recs.append([f"库={cells[1]} 表={cells[2]} 字段={cells[3]}", cells[1:4], "已撤销"])
            continue
        keep.append(line)
    keep = [x for x in keep if x is not None]
    if removed:
        with open(ZAN, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write("".join(keep))
        changed_log.append(f"暂缓清单 删除 {removed} 行")
    # 幂等：未匹配到的键说明此前已撤销
    for key in want:
        recs.append([f"库={key[0]} 表={key[1]} 字段={key[2]}", list(key), "已撤销（幂等跳过）"])
    out = []
    for loc, cells, state in recs:
        out.append(["B", "", "暂缓清单", loc, "登记行", "属性中文名缺失·源值为英文名（名称冒充）", "撤销登记",
                    "同 qc §5.2：源值为英文属忠实转写，④ 同键亦保留，⑤ 不应置空/登记暂缓",
                    f"{META} {cells[0]}.{cells[1]}.{cells[2]} 字段中名=英文原值", "已撤销"])
    print(f"[暂缓] 撤销 {removed} 行，剩余数据行 {len(keep)-1}，文件{'已保存' if removed else '未变'}")
    return out


def revert_f4():
    """④ 整件回退至 3fde86b（逐字节）"""
    path = f"{TPL}/{F4}"
    blob = git_blob(BASE_FIX4, path)
    cur = open(path, "rb").read()
    recs = []
    before_md5 = __import__("hashlib").md5(cur).hexdigest()
    after_md5 = __import__("hashlib").md5(blob).hexdigest()
    if cur != blob:
        open(path, "wb").write(blob)
        changed_log.append(f"④ 整件回退 {before_md5}->{after_md5}")
        state = "已回退"
    else:
        state = "已就位（幂等跳过）"
    rec_before_md5 = "282f63d38ef3bc06a96213f07b8cc80c"  # 任务起点 2d89806/711ddd1 版
    print(f"[④] {before_md5} -> {after_md5}（{state}）")
    recs.append(["A", 0, "④业务表挂载目录", "整件(字段信息+表基本信息)", "文件 md5", rec_before_md5, after_md5,
                 f"回退至 {BASE_FIX4}：复原官方 6 列并回填字段类型「未知」", "git show %s:④ md5=122768896f693f633993a6442c581552" % BASE_FIX4, "已回退"])
    recs.append(["A", 1, "④字段信息", "5,627 行(整列)", "字段类型(第3列)", "空", "未知",
                 "qc §5.1 外源原值忠实转写留痕不阻断；S8-T1 必填零空",
                 f"{SRC_TPL}[物理表-字段明细] 40,868 行字段类型值域仅{{未知}}，键级命中 5,627/5,627", "已回退"])
    recs.append(["A", 2, "④字段信息", "第7列", "备注(第7列)", "存在（7列）", "删除（6列）",
                 "官方模板 业务表挂载目录输入模版.xlsx[字段信息] 为 6 列，第7列为模板结构偏离",
                 "04_知识/官方模板原件/业务表挂载目录输入模版.xlsx[字段信息] 表头 6 列", "已回退"])
    return recs


def write_record(recs):
    cols = ["任务", "序号", "修复编号", "对象", "定位", "字段", "修前值", "修后值", "依据", "字段源证据", "执行状态"]
    with open(RECORD, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerows(recs)
    print(f"[记录] {RECORD} 共 {len(recs)} 条")


def main():
    print("=" * 60)
    recs = revert_f4() + restore_10() + revoke_zan()
    # 编号 B 行连续
    n = 0
    for r in recs:
        if r[0] == "B":
            n += 1
            r[1] = n
    write_record(recs)
    print("=" * 60)
    if changed_log:
        print("本次变更：")
        for x in changed_log:
            print("  -", x)
    else:
        print("本次零变更（幂等）")


if __name__ == "__main__":
    main()
