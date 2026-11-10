#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-273 派修执行脚本（fix-runner，2026-11-10）
质检必改清单来源：MUL-273 qc-auditor 裁定 FAIL@47f0ccd（评论 01a1c4ad-e62b-7809-a99f-979baf95026e）

必改1  卷2 变更申请明细：8 个保留 L4 承诺 L5 补行 172 行未出件 → 按
       20261109_第2.2批_跨域挂载/输入/参考_第二批切片_S1存档.csv 字段面补出
       （字段选取口径＝该表在 S1 存档内「有字段名行的数据源分组」中命名行数最多者，
        组内按存档行序、按字段英文名去重；该口径对 9 个承诺实体逐一复现 S5 判定依据
        的承诺数 25/27/14/15/13/24/20/43/16，其中 25 行已在案，余 8 实体合计 172 行）。
       行格式镜像在案先例（申报税务机构信息 25 行 L5新增@卷2 尾）：物理表名/被合并L4名称/
       替代L4名称留空，变更原因说明以 R-N12 回炉为主语。
必改2  S5_L4回炉判定_第2.2批.csv 9 个单表单例项：判定依据逐行补 R-N14 条件③
       「可实例化（一条记录＝一次业务事件或一个业务实例，K16 R-N14 准入附加条件③）」，
       事件/实例表述一律取自各行列在案的自然键与生命周期实测值。
必改3  同 CSV：申报模板地区关系信息／申报地区部门启用关系 段2 第5问「审计字段=无」订正
       为「审计字段=['tenant_id']」（S1 存档两表均实测含 tenant_id）；后者自然键剔
       auto_id（自动顺排代理键），['auto_id','department_no','region_no']共3 →
       ['department_no','region_no']共2。
必改4  同 CSV：渠道结构覆盖统计 L3 列回写终值「门店竞品信息」（改挂前值「市场费用信息」
       仍留痕于 原判定 列与判定依据文本；宿主L4全路径=零售/门店运营/门店竞品信息）。

幂等：所有改动先探测在案终态，重跑零变更（附 MUL-273派修_幂等复跑.json 实证）。
边界：卷1 两副本零改动；DV 定义、填写说明、移出至暂缓、L4 行、md5清单 零改动。
"""
import csv
import hashlib
import json
import os
import sys
from collections import OrderedDict

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

S1_CSV = os.path.join(ROOT, "20261109_第2.2批_跨域挂载", "输入", "参考_第二批切片_S1存档.csv")
S5_CSV = os.path.join(ROOT, "20261109_第2.2批_跨域挂载", "产物", "S5_L4回炉判定_第2.2批.csv")
VOL2_PATHS = [
    os.path.join(ROOT, "20261109_三批两模板交付_20261110", "L4L5变更申请_第2.2批_卷2.xlsx"),
    os.path.join(ROOT, "20261109_第2.2批_跨域挂载", "产物", "L4L5变更申请_第2.2批_卷2.xlsx"),
]
VOL1_PATHS = [
    os.path.join(ROOT, "20261109_三批两模板交付_20261110", "L4L5变更申请_第2.2批_卷1.xlsx"),
    os.path.join(ROOT, "20261109_第2.2批_跨域挂载", "产物", "L4L5变更申请_第2.2批_卷1.xlsx"),
]
FIXLOG = os.path.join(ROOT, "03_审计", "修复记录_MUL-273.csv")
IDEMP = os.path.join(ROOT, "03_审计", "MUL-273派修_幂等复跑.json")

HDR = ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "L4逻辑实体名称",
       "被合并L4名称", "物理表名", "L5逻辑属性名称", "L5英文名/字段名", "替代L4名称", "*变更原因说明"]

# 必改2：9 个单表单例项的条件③表述（事件/实例均取自各行列在案的自然键与生命周期实测值）
COND3 = {
    "工程项目OA流程单信息": "一条记录＝一次工程项目OA流程审批单流转（oa_process_no/request_no 定位）",
    "工程项目计划信息": "一条记录＝一次工程项目计划任务实例（project_stage_code/task_id 定位）",
    "开改关店项目信息": "一条记录＝一次开改关店项目实例（project_code/feasibility_no 定位，status 0未开始·1进行中·2已完成·3作废）",
    "拼多多评价信息": "一条记录＝一次买家评价事件（order_no/item_id 定位）",
    "淘宝商品PXI体验分信息": "一条记录＝一次淘宝商品PXI体验分采集（item_id+collect_date 定位）",
    "申报税务机构信息": "一个业务实例＝一个税务申报机构实例（org_code 定位）",
    "练货测评记录信息": "一条记录＝一次练货测评记录（record_id 定位）",
    "销售组织架构信息": "一个业务实例＝一个销售组织节点实例（organ_no 层级定位）",
    "门店过款任务信息": "一条记录＝一次门店过款任务实例（task_date 定位，status 0未发布·1已发布·9已作废）",
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_s1_fields():
    """表 → 命名行最多数据源分组内的去重字段（保存档行序）。"""
    with open(S1_CSV, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for r in rows:
        if not r["字段英文名"].strip():
            continue
        out.setdefault(r["表名"], OrderedDict()).setdefault(r["数据源名称"].strip(), []).append(r)
    fields = {}
    for tbl, groups in out.items():
        best = max(groups.values(), key=len)  # 命名行最多的数据源分组＝该表规范字段面
        dedup = OrderedDict()
        for r in best:
            dedup.setdefault(r["字段英文名"], r)
        fields[tbl] = list(dedup.values())
    return fields


def load_l4_meta():
    """8 个保留 L4 的 L1/L2/L3 与承载表，取自卷1 在案 L4新增 行（零改动只读）。"""
    wb = openpyxl.load_workbook(VOL1_PATHS[0], read_only=True)
    ws = wb["变更申请明细"]
    meta = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 7 and row[1] == "L4新增" and row[7] in ("assignment_info", "practice_good_record_report",
                "tbl_pdd_reviews", "tbl_tm_pxi_item_list", "biz_project_oaprocess_main",
                "biz_project_plan", "im_project", "org_organ"):
            meta[row[5]] = {"L1": row[2], "L2": row[3], "L3": row[4], "tbl": row[7]}
    wb.close()
    return meta


def fix_vol2(path, s1_fields, l4_meta, log):
    """必改1：向卷2 变更申请明细尾追加 172 行 L5新增（已应用则零改动）。"""
    wb = openpyxl.load_workbook(path)
    ws = wb["变更申请明细"]
    pending = {m["tbl"]: k for k, m in l4_meta.items()}  # 8 个待补实体（申报税务机构信息 25 行已在案，不入探测面）
    done = any(len(r) > 1 and r[1] == "L5新增" and r[5] in pending.values()
               for r in ws.iter_rows(min_row=2, values_only=True))
    if done:
        wb.close()
        return 0
    seq = max(int(r[0]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None)
    added = 0
    for l4, m in l4_meta.items():  # 卷1 L4 行序（序号43–50）
        for fr in s1_fields[m["tbl"]]:
            seq += 1
            reason = ("R-N12 回炉保留项 L5 补行：原模板 L5=0 系「暂缓清单_字段未采集」采集缺口，"
                      "按 S1存档切片实测补 %s.%s.%s（宿主 L4=%s）" % (fr["数据库名"], fr["表名"], fr["字段英文名"], l4))
            ws.append([seq, "L5新增", m["L1"], m["L2"], m["L3"], l4, None, None,
                       fr["字段中名"], fr["字段英文名"], None, reason])
            log.append(["必改1", os.path.relpath(path, ROOT), "变更申请明细!A%d:L%d" % (ws.max_row, ws.max_row),
                        "（新增行）", "序%d｜%s｜%s(%s)｜%s" % (seq, l4, fr["字段中名"], fr["字段英文名"], reason[:60] + "…"),
                        "S1存档切片 %s.%s.%s 字段中名原值；S5_L4回炉判定 判定依据「补 N 行 L5」承诺" % (fr["数据库名"], fr["表名"], fr["字段英文名"])])
            added += 1
    wb.save(path)
    wb.close()
    return added


def fix_s5(log):
    """必改2/3/4：S5_L4回炉判定_第2.2批.csv 判定源侧订正（已应用则零改动）。"""
    with open(S5_CSV, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
        rows = list(reader)
    changed = 0
    for r in rows:
        name = r["L4名"]
        # 必改2：判定依据补条件③（幂等：已含「③可实例化」则跳过）
        if name in COND3 and "③可实例化" not in r["判定依据"]:
            old = r["判定依据"]
            r["判定依据"] = old + "；③可实例化：" + COND3[name] + "（R-N14 单表单例三条件①②③齐备）"
            log.append(["必改2", "S5_L4回炉判定_第2.2批.csv", "L4名=%s｜判定依据" % name,
                        old[-50:], "…（补）③可实例化：" + COND3[name],
                        "K16 R-N14 准入附加条件③「可实例化（一条记录＝一次业务事件或一个业务实例）」＋R-N23 不得只写形态名；事件表述取本行列在案自然键/生命周期实测值"])
            changed += 1
        # 必改3：段2 第5问 审计字段=无 → ['tenant_id']（两表 S1 存档实测含 tenant_id）
        if name in ("申报模板地区关系信息", "申报地区部门启用关系") and "审计字段=无" in r["段2六问逐项实测"]:
            old = r["段2六问逐项实测"]
            r["段2六问逐项实测"] = old.replace("审计字段=无", "审计字段=['tenant_id']", 1)
            log.append(["必改3", "S5_L4回炉判定_第2.2批.csv", "L4名=%s｜段2六问逐项实测" % name,
                        "5.不过；状态/生命周期字段=无，审计字段=无",
                        "5.不过；状态/生命周期字段=无，审计字段=['tenant_id']",
                        "S1存档切片实测 %s 含字段 tenant_id" % ("sb_mb_dq_r" if name == "申报模板地区关系信息" else "sys_region_department")])
            changed += 1
        # 必改3：申报地区部门启用关系 自然键剔 auto_id（自动顺排代理键）
        if name == "申报地区部门启用关系" and "'auto_id', 'department_no', 'region_no']，共3个" in r["段2六问逐项实测"]:
            old = r["段2六问逐项实测"]
            r["段2六问逐项实测"] = old.replace(
                "自然键=['auto_id', 'department_no', 'region_no']，共3个",
                "自然键=['department_no', 'region_no']，共2个（auto_id 为自动顺排代理键，剔出自然键）", 1)
            log.append(["必改3", "S5_L4回炉判定_第2.2批.csv", "L4名=申报地区部门启用关系｜段2六问逐项实测(第2问)",
                        "自然键=['auto_id', 'department_no', 'region_no']，共3个",
                        "自然键=['department_no', 'region_no']，共2个（auto_id 为自动顺排代理键，剔出自然键）",
                        "qc 必改清单第3项；S1存档切片 sys_region_department 字段面 ['', 'auto_id', 'department_no', 'region_no', 'tenant_id']，auto_id 无业务语义"])
            changed += 1
        # 必改4：渠道结构覆盖统计 L3 列回写终值（改挂前值留痕于 原判定 列与判定依据）
        if name == "渠道结构覆盖统计" and r["L3"] == "市场费用信息":
            old = r["L3"]
            r["L3"] = "门店竞品信息"
            log.append(["必改4", "S5_L4回炉判定_第2.2批.csv", "L4名=渠道结构覆盖统计｜L3列",
                        old, "门店竞品信息",
                        "本行判定依据「维持 S3 锚点，改挂 L3=门店竞品信息」＋宿主L4全路径=零售/门店运营/门店竞品信息；改挂前值留痕于 原判定 列「新建 L4（市场费用信息）」"])
            changed += 1
    if changed:
        with open(S5_CSV, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    return changed


def main():
    s1_fields = load_s1_fields()
    # 口径自证：9 个承诺实体逐一对回 S5 承诺数
    expect = {"sys_organization": 25, "assignment_info": 27, "practice_good_record_report": 14,
              "tbl_pdd_reviews": 15, "tbl_tm_pxi_item_list": 13, "biz_project_oaprocess_main": 24,
              "biz_project_plan": 20, "im_project": 43, "org_organ": 16}
    got = {t: len(fs) for t, fs in s1_fields.items() if t in expect}
    assert got == expect, "S1 字段口径与 S5 承诺数不齐：%r vs %r" % (got, expect)

    log = []
    n_s5 = fix_s5(log)
    l4_meta = load_l4_meta()
    assert len(l4_meta) == 8, "卷1 L4 元数据缺失：%r" % list(l4_meta)
    n_x = 0
    for p in VOL2_PATHS:
        n_x += fix_vol2(p, s1_fields, l4_meta, log)
    if not os.path.exists(FIXLOG):
        with open(FIXLOG, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["必改项", "表件", "位置", "前值", "后值", "字段证据"])
            w.writerows(log)
        print("首跑：S5 订正 %d 处，卷2 追加 %d 行，修复记录 %d 条" % (n_s5, n_x, len(log)))
    else:
        print("复跑：S5 订正 %d 处，卷2 追加 %d 行（修复记录不重写，首跑已落盘 %s）" % (n_s5, n_x, os.path.basename(FIXLOG)))


if __name__ == "__main__":
    main()
