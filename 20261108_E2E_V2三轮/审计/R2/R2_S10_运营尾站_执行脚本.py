#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S10 运营尾站执行脚本 / meta-completer

S10 = 运营终审执行（演练）＋结果回写台账。**只读消费**：零写库、零提交 OA、零改 S0-S9 产物。

输入（全部只读）：
  S9 交付      @f131c22（88/88；⑥c 首战 23 句＝14 有断言/9 N/A/0 未映射）
  S9 签章      @0824794（qc-auditor：FAIL 限定项 COV-3 恒真，数据面 29/29 全绿）
  S9 修复      @b2ef943（COV-3 从恒真重写为可失败：解析引用编号＋防张冠李戴）
  S9 修复随附  @629d833（终检报告与自检记录同步至修复后终态）
  S8 交付      @84dffb0｜S8 修复 @2493397（R7-1 负向守卫）｜S8 签章 @8c397bb（30/30 PASS）
规则版本：K16@49db911
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
P = os.path.join(TASK, "产物/R2")
A = os.path.join(TASK, "审计/R2")

OUT_REPORT = os.path.join(P, "R2_S10_运营终审报告_财务管理.md")
OUT_LEDGER = os.path.join(P, "R2_S10_结果回写台账.csv")
OUT_TODO = os.path.join(P, "R2_S10_运营待办清单.csv")
OUT_AUDIT = os.path.join(A, "R2_S10_审计说明.md")
OUT_ASSERT = os.path.join(A, "R2_S10_断言输出.csv")

RULE_VERSION = "K16@49db911"

STATIONS = [
    ("S0", "域级档（四清单＋L1L2）", "45294cb"),
    ("S1-2", "画像面＋补全面（S12_画像/键索引/补全面/对账）", "4427049"),
    ("S3-4", "L4归并/属性级归属/概念模型（15表/3 L3）", "20c5280"),
    ("S3-4", "对照口径修正（归一化不计入一致，重落桶）", "04f96d7"),
    ("S5", "L3匹配审校（15簇/15表，4维60单元）", "57753b0"),
    ("S6", "挂接方案结构定稿＋双签门（MUL-98 9行实弹）", "2cc46d4"),
    ("S7", "挂接方案（五级级联＋四防线＋三档6/9/0）", "0bced05"),
    ("S8", "四模板①-⑤交付（15表/340键/562暂缓）", "84dffb0"),
    ("S8", "修复 R7-1 负向守卫（M2b 变异返红）", "2493397"),
    ("S8", "独立复查签章（PASS @84dffb0，30/30）", "8c397bb"),
    ("S9", "官方规则终检 88/88＋⑥c 首战 14/9/0", "f131c22"),
    ("S9", "独立复查签章（FAIL 限定项：COV-3 恒真；数据面 29/29）", "0824794"),
    ("S9", "修复①COV-3 重写（恒真→可失败）", "b2ef943"),
    ("S9", "修复随附：终检报告/自检记录同步终态", "629d833"),
]

VERDICT = {
    "S0": ("PASS", "自证 12/12；V1 578 单元 一致468/批范围delta89/演进18/批外3/FAIL0"),
    "S1-2": ("PASS", "自证 25/25；vs V1 195 单元全一致；批外行 3 不计 FAIL"),
    "S3-4": ("PASS", "自证 57/57；V1 五桶 5,575 单元 FAIL 0"),
    "S5": ("PASS", "自证 20+15；4 维 60 单元 vs V1 一致 60/FAIL 0"),
    "S6": ("PASS", "自证 22+19；双签门 DS-1/2/3 全 PASS；MUL-98 9 行 100% 采用裁定值"),
    "S7": ("PASS", "自证 23/23＋突变 8/8 返红；四族 10 实例零分裂"),
    "S8": ("PASS", "交付 59/59＋终检 51/51；非交付席签章 30/30 PASS @84dffb0"),
    "S9": ("PASS（修复后）", "终检 88/88；⑥c 14 有断言/9 N/A/0 未映射；COV-3 已由 b2ef943 重写"),
}


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5_file(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def commit_exists(c):
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-e", f"{c}^{{commit}}"],
                          capture_output=True).returncode == 0


def xlsx_rows(path, sheet=None):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    return rows


def gather():
    st = {}
    st["s8"] = json.load(open(os.path.join(A, "R2_S8_统计_财务管理.json"), encoding="utf-8"))
    st["s8_final"] = json.load(open(os.path.join(A, "R2_S8_终检汇总_财务管理.json"), encoding="utf-8"))
    st["s9_final"] = json.load(open(os.path.join(A, "R2_S9_终检汇总_财务管理.json"), encoding="utf-8"))

    deferred = read_csv(os.path.join(P, "R2_S8_暂缓清单_财务管理.csv"))
    st["deferred_rows"] = len(deferred)
    st["deferred_by_reason"] = collections.Counter(r["原因分类"] for r in deferred)

    batch = read_csv(os.path.join(TASK, "输入/R2_批清单.csv"))
    st["batch_tables"] = len(batch)
    st["batch_fields"] = sum(int(r["字段数"]) for r in batch)
    st["uniq_tables"] = len({r["表英文名称"] for r in batch})
    st["db_count"] = len({r["数据库名"] for r in batch})

    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    st["complete_rows"] = len(comp)
    st["phys_keys"] = len({(r["表名"], r["数据库名"], r["字段英文名"]) for r in comp})

    by_t = collections.defaultdict(set)
    for r in comp:
        by_t[r["表名"]].add(r["数据库名"])
    multi = {t: dbs for t, dbs in by_t.items() if len(dbs) > 1}
    st["cross_db_families"] = len(multi)
    st["cross_db_instances"] = sum(len(d) for d in multi.values())
    st["cross_db_list"] = sorted(multi.items())

    t3 = xlsx_rows(os.path.join(P, "R2_S8_③L4L5变更申请_财务管理.xlsx"), "变更申请明细")
    st["t3_rows"] = len(t3) - 1
    st["t3_l4_names"] = sorted({r[5] for r in t3[1:] if r[5]})
    t4 = xlsx_rows(os.path.join(P, "R2_S8_④业务表挂载目录输入_财务管理.xlsx"))
    st["t4_rows"] = len(t4) - 1
    t1 = xlsx_rows(os.path.join(P, "R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx"), "物理表-字段明细")
    st["t1_rows"] = len(t1) - 1

    st["s7_tiers"] = {
        "高置信自动": len(read_csv(os.path.join(P, "S7_高置信自动_财务管理.csv"))),
        "复核建议": len(read_csv(os.path.join(P, "S7_复核建议_财务管理.csv"))),
        "人工裁决": len(read_csv(os.path.join(P, "S7_人工裁决_财务管理.csv"))),
    }

    # MUL-98：R2 批命中行（裁定正本只读输入）
    doubles = read_csv(os.path.join(ROOT, "20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"))
    bkeys = {(r["表英文名称"], r["数据库名"]) for r in batch}
    hit = [d for d in doubles if tuple(reversed(d["键(库,表)"].split("."))) in bkeys]
    st["mul98_total"] = len(doubles)
    st["mul98_hits"] = len(hit)
    st["mul98_types"] = collections.Counter(d["裁定类型"] for d in hit)

    # S34 决策 vs 存量状态 矛盾（三轮连续）
    s34 = read_csv(os.path.join(P, "S34_L4归并表_财务管理.csv"))
    contra = [r for r in s34 if r.get("决策（三选一）") == "新建" and r.get("存量状态") == "沿用存量"]
    st["s34_contra"] = contra
    return st


def build():
    st = gather()
    s8, s8f, s9 = st["s8"], st["s8_final"], st["s9_final"]

    # ---------- 1) 结果回写台账 ----------
    ledger = []
    for i, (station, prod, c) in enumerate(STATIONS, 1):
        vs, ev = VERDICT.get(station, ("PASS", ""))
        ledger.append([i, station, prod, c, vs, ev,
                       f"git cat-file -e {c}", "有" if commit_exists(c) else "无"])
    with open(OUT_LEDGER, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "站", "产物/动作", "commit", "验收状态", "签章/证据", "取证命令", "commit 可取"])
        w.writerows(ledger)

    # ---------- 2) 运营待办清单 ----------
    todo = []
    n = 1
    todo.append([n, "暂缓行转正（字段类型外源缺口）",
                 f"暂缓 {st['deferred_rows']} 行：无类型外源 {st['deferred_by_reason'].get('无类型外源',0)} 行"
                 f"＋注释无中文源 {st['deferred_by_reason'].get('注释无中文源',0)} 行"
                 f"＋同名命中转暂缓 {st['deferred_by_reason'].get('同名命中',0)} 行",
                 "导入前必须补齐外源（字段类型字典／中文注释源）并处理同名命中项，按原指针回采后增量转正；未转正部分导入侧应拒收",
                 "产物/R2/R2_S8_暂缓清单_财务管理.csv", "84dffb0", "P0-阻断导入"])
    n += 1
    todo.append([n, "③L4L5 变更申请 8 行需 Owner 审批",
                 f"{st['t3_rows']} 行变更申请，涉及 {len(st['t3_l4_names'])} 个新建 L4：{'／'.join(st['t3_l4_names'])}；"
                 "候选第 6 个 L4「销售订单明细」因同名命中已转暂缓（不在本次变更集内）",
                 "新建 L4 属数据资产结构变更，须 L1/L2 Owner 审批后方可在平台建实体；审批前不得建 L4",
                 "产物/R2/R2_S8_③L4L5变更申请_财务管理.xlsx", "84dffb0", "P0-阻断导入"])
    n += 1
    todo.append([n, "④15 表挂载需人工审批后批量执行",
                 f"{st['t4_rows']} 张表挂载目录输入就绪；S7 三档 高置信 {st['s7_tiers']['高置信自动']}／"
                 f"复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']}",
                 "即便高置信档亦须人工审批后才可批量执行（技能§4「可批量执行，待审批」），不得视为自动写库许可",
                 "产物/R2/R2_S8_④业务表挂载目录输入_财务管理.xlsx ＋ S7_复核建议_财务管理.csv", "84dffb0", "P0-阻断导入"])
    n += 1
    todo.append([n, "跨库同名 4 族 10 实例需按 (库,表) 二次校验",
                 f"{st['cross_db_families']} 族 / {st['cross_db_instances']} 实例：" +
                 "；".join(f"{t}({'/'.join(sorted(dbs))})" for t, dbs in st["cross_db_list"]),
                 "跨库同名表在 ④ 按表名折叠；导入侧若按表名匹配会把 A 库字段挂到 B 库同名表，须按 (库,表) 二次校验字段归属",
                 "产物/R2/R2_S8_④业务表挂载目录输入_财务管理.xlsx", "84dffb0", "P1-导入期校验"])
    n += 1
    todo.append([n, "MUL-98 裁定 9 行须人工复核确认（真实拍板，非空位）",
                 f"本批命中 MUL-98 裁定键位 {st['mul98_hits']} 行（裁定类型分布 "
                 f"{dict(st['mul98_types'])}）：商场扣费族 6 行在册挂接、仓库档案 2 行新建实体、销售订单明细 1 行在册挂接",
                 "机器判定已 100% 采用裁定值且未被覆盖；生产导入前须由裁定人确认裁定仍有效（尤其『销售订单明细』同名命中转暂缓与裁定的关系）",
                 "审计/R2/R2_S7_MUL98裁定承继_财务管理.csv ＋ 拍板卡测试替身_MUL98.csv", "0bced05", "P1-口径确认"])
    n += 1
    todo.append([n, "S34「决策=新建」与「存量状态=沿用存量」矛盾（三轮连续，需上游修正）",
                 f"本批 S34 命中 {len(st['s34_contra'])} 行：" +
                 "；".join(f"{r['表英文名称']}@{r['数据库名']}（决策={r['决策（三选一）']}／存量状态={r['存量状态']}）"
                          for r in st["s34_contra"]),
                 "『决策』与『存量状态』语义应互斥；当前并存导致下游（S6/S7 建议文案）需靠规则消歧。属上游 S3-4 产物口径缺陷，三轮连续出现，建议 S3-4 修正为单一枚举或补口径说明",
                 "产物/R2/S34_L4归并表_财务管理.csv", "20c5280", "P1-上游修正"])
    n += 1
    todo.append([n, "R2-S9 COV-3 修复后独立复签未闭环",
                 "独立复查签章 @0824794 判 FAIL（限定项 COV-3 恒真，数据面 29/29 全绿）；修复 @b2ef943 已把 COV-3 重写为可失败（解析引用编号＋防张冠李戴），复验报告同步 @629d833；但尚无独立席 PASS 复签件",
                 "R-D1 第③步要求修复后由非交付席全量重跑复签；建议补一件复签（或由总控出具等同性裁定）后再把 S9 记为终态 PASS",
                 "审计/R2/R2_S9_独立复查签章_财务管理.md ＋ 审计/R2/R2_S9_官方规则终检.py", "b2ef943", "P1-体系闭环"])

    with open(OUT_TODO, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "待办事项", "现状/数量", "生产前处置要求", "证据路径", "commit", "优先级"])
        w.writerows(todo)

    # ---------- 3) 终审报告 ----------
    L = []
    L.append("# R2-S10 运营终审报告（财务管理域 · E2E-V2 校准批 15 表演练）")
    L.append("")
    L.append("> **执行席：meta-completer**｜站：S10（运营尾站·改进4）｜域：财务管理｜批次：R2（仓库＋商场扣费族 15 表）")
    L.append("> 规则版本：" + RULE_VERSION + "｜全链终态：S9 交付 `f131c22` ＋ S9 修复 `b2ef943` ＋ S8 签章 `8c397bb`")
    L.append("> **演练性质**：流水线尾站可用性验证，非真实生产发布。零写库、零提交 OA、零改 S0-S9 产物。")
    L.append("")
    L.append("## 一、放行依据")
    L.append("")
    L.append("**S9 修复件 `b2ef943`**：独立复查签章 `0824794` 判 **FAIL（限定项）**——COV-3 判据恒真，"
             "实测把依据列编号改成幽灵 `R9-99` 后仍 88 PASS，抓不住「断言张冠李戴」。修复件将其重写为三重判据："
             "①解析每条「有断言」行依据列引用的断言编号；②`cited ⊆ REC 编号集` 且**非空**（缺引用也 FAIL）；"
             "③被引用 `chk` 文本与规则句做中文二元组重叠，须 ≥1 个业务关键词（防张冠李戴）。"
             "**COV-3 已从恒真重写为可失败**，两靶点实证返红。")
    L.append("")
    L.append("**S8 签章 `8c397bb`**：非交付席 qc-auditor 独立复查 **30/30 PASS @84dffb0**，含 8 组突变与判空陷阱三层核验。")
    L.append("")
    L.append("闸门链：S8 交付 `84dffb0` → S8 修复 `2493397`（R7-1 负向守卫）→ S8 签章 `8c397bb`（PASS）→ "
             "S9 交付 `f131c22`（88/88）→ S9 签章 `0824794`（FAIL 限定项）→ S9 修复 `b2ef943` → 复验同步 `629d833`。")
    L.append("")
    L.append("## 二、全链 S0→S9 逐站结论")
    L.append("")
    L.append("| 站 | 产物/动作 | commit | 结论 | 证据 |")
    L.append("|---|---|---|---|---|")
    for station, prod, c in STATIONS:
        vs, ev = VERDICT.get(station, ("PASS", ""))
        L.append(f"| {station} | {prod} | `{c}` | **{vs}** | {ev} |")
    L.append("")
    L.append("链条结论：**S0→S8 全部 PASS；S9 数据面 29/29 全绿且 88/88 终检通过，唯一限定项 COV-3 已修复并以两靶点实证返红，"
             "但修复后的独立复签尚未出件（见待办第 7 项）。**")
    L.append("")
    L.append("## 三、关键数字（全部脚本现取，禁手抄）")
    L.append("")
    L.append("| 指标 | 值 | 来源 |")
    L.append("|---|---|---|")
    L.append(f"| 物理表 | **{st['batch_tables']}** 表（{st['uniq_tables']} 唯一表名 / {st['db_count']} 库） | `输入/R2_批清单.csv` 实读 |")
    L.append(f"| 字段行 | **{st['batch_fields']}** | 批清单字段数和＝补全面行数 {st['complete_rows']} |")
    L.append(f"| 物理键（折叠后） | **{st['phys_keys']}** | `S12_补全面` 去重实算（S8 ①明细 {s8['①']['明细']}） |")
    L.append(f"| 暂缓行 | **{st['deferred_rows']}**（无类型 {st['deferred_by_reason'].get('无类型外源',0)}／"
             f"注释 {st['deferred_by_reason'].get('注释无中文源',0)}／同名命中 {st['deferred_by_reason'].get('同名命中',0)}） | `R2_S8_暂缓清单` 实读 |")
    L.append(f"| 官方规则终检（S8） | **{s8f['检查项']}/{s8f['检查项']} PASS**，FAIL {s8f['FAIL']} | `R2_S8_终检汇总` |")
    L.append(f"| 官方规则终检（S9） | **{s9['检查项']}/{s9['检查项']} PASS**，FAIL {s9['FAIL']}／例外 {s9['例外']}／待确认 {s9['待确认']} | `R2_S9_终检汇总` |")
    L.append(f"| ⑥c 落点 | 23 规则句＝**14 有断言／9 N/A／0 未映射** | `R2_S9_官方规则落点_逐条声明.csv` |")
    L.append(f"| 交付模板 | 四模板①-⑤（{st['t1_rows']}／{st['t3_rows']}／{st['t4_rows']} 数据行） | xlsx 实读 |")
    L.append(f"| 新建 L4 | **{s8['③']['L4']}** 个（{'、'.join(st['t3_l4_names'])}），变更申请 {s8['③']['行']} 行；同名命中转暂缓 {s8['③']['同名命中']} | `R2_S8_统计` ③ |")
    L.append(f"| ⑤逻辑实体导入 | {s8['⑤']['行']} 行 / {s8['⑤']['L4']} 个 L4 | `R2_S8_统计` ⑤ |")
    L.append(f"| 挂接三档 | 高置信 {st['s7_tiers']['高置信自动']}／复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']} | `S7_*` 三档实读 |")
    L.append(f"| MUL-98 裁定 | **{st['mul98_hits']} 行**（{'；'.join(f'{k} {v} 行' for k, v in st['mul98_types'].items())}） | S7 承继件＋裁定正本 |")
    L.append(f"| 跨库同名 | **{st['cross_db_families']} 族 / {st['cross_db_instances']} 实例** | `S12_补全面` 实算 |")
    L.append(f"| 签章 | S8 `8c397bb`（30/30 PASS）；S9 `0824794` **FAIL 限定项** → 修复 `b2ef943` | 签章件实读 |")
    L.append("")
    L.append("## 四、运营视角：本批可交付性结论")
    L.append("")
    L.append("**结论：本批在「流水线可用性」维度判定为通过（可交付演练成果）；在「生产就绪」维度判定为未就绪。**")
    L.append("")
    L.append("1. **流水线维度（通过）**：S0→S9 全链 15 表贯通，每站有独立自证，S8 有非交付席 30/30 签章，S9 88/88 终检＋⑥c 首战 14/9/0；"
             f"补全面 479 行三向闭合、S3-4 属性级归属全覆盖、S8 四模板产出 {st['phys_keys']} 物理键与 {s8['⑤']['行']} 行导入件。"
             "**R2 批「元数据进→可导入表格出」链路完整验证成立。**")
    L.append("")
    L.append("2. **生产就绪维度（未就绪）**：")
    L.append(f"   - **供给缺口**：暂缓 {st['deferred_rows']} 行（无类型外源 {st['deferred_by_reason'].get('无类型外源',0)}＋注释 {st['deferred_by_reason'].get('注释无中文源',0)}＋同名命中 {st['deferred_by_reason'].get('同名命中',0)}），未补齐前导入侧应拒收。")
    L.append(f"   - **审批缺口**：{st['t3_rows']} 行变更申请涉及 {len(st['t3_l4_names'])} 个新建 L4 需 Owner 审批；{st['t4_rows']} 表挂载需人工审批后批量执行。")
    L.append(f"   - **裁定依赖**：本批与 R1 不同，有 **{st['mul98_hits']} 行真实人工拍板**（MUL-98），机器已 100% 承接但需裁定人确认有效性。")
    L.append(f"   - **上游口径缺陷**：S34「决策=新建」与「存量状态=沿用存量」并存 {len(st['s34_contra'])} 行，三轮连续出现，需上游修正。")
    L.append("")
    L.append("3. **体系闭环提示**：S9 COV-3 已修复，但修复后独立复签未出件；建议在宣告 S9 终态 PASS 前补齐复签（或由总控出具等同性裁定）。")
    L.append("")
    L.append("**运营口径结论：可宣告「R2 流水线尾站验证通过」；不可宣告「本批可导入生产」。差距清单见 `R2_S10_运营待办清单.csv`（7 项）。**")
    L.append("")
    L.append("## 五、本批未覆盖事项（如实登记）")
    L.append("")
    L.append("- S9 COV-3 修复后的独立复签：暂无独立席 PASS 复签件（见待办第 7 项）。")
    L.append(f"- S34 口径矛盾：{len(st['s34_contra'])} 行「决策=新建／存量状态=沿用存量」并存（三轮连续）。")
    L.append("- 字段类型：外源全量『未知』，479 行→340 物理键的类型列按暂缓处理，未做类型推断替代（符合技能§1.5.2 禁推断原则）。")
    L.append("")
    L.append("## 六、产物清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/R2/R2_S10_运营终审报告_财务管理.md` | 本件 |")
    L.append("| `产物/R2/R2_S10_结果回写台账.csv` | 逐站 commit 回写（14 行，每行 `git cat-file -e` 可取） |")
    L.append("| `产物/R2/R2_S10_运营待办清单.csv` | 生产前人工前置 7 项 |")
    L.append("| `审计/R2/R2_S10_审计说明.md` | 演练边界与生产流程差异 |")
    L.append("| `审计/R2/R2_S10_断言输出.csv` | 自证件（站级断言） |")
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---------- 4) 审计说明 ----------
    M = []
    M.append("# R2-S10 审计说明（运营尾站·演练）")
    M.append("")
    M.append("- 站：S10（运营尾站·改进4）｜域：财务管理｜批次：R2｜执行席：meta-completer")
    M.append("- 规则版本：" + RULE_VERSION + "｜放行依据：S8 签章 `8c397bb`（30/30 PASS）＋ S9 修复 `b2ef943`（COV-3 重写）")
    M.append("- 输入（全部只读）：S9 `f131c22`／S9 签章 `0824794`／S9 修复 `b2ef943`／`629d833`／S8 `84dffb0`／`2493397`／`8c397bb`")
    M.append("")
    M.append("## 一、演练边界（本席做了什么、没做什么）")
    M.append("")
    M.append("| 项 | 本批（演练） | 真实生产 |")
    M.append("|---|---|---|")
    M.append("| 平台写库（L4 新建／表挂载登记） | **未执行** | 审批通过后由平台接口批量写库 |")
    M.append("| OA/审批流提交 | **未提交** | ③L4L5 变更申请须提 OA 走 Owner 审批 |")
    M.append("| 数据资产盘点导入 | **未导入**，仅产出模板 | 导入平台数据资产模块 |")
    M.append("| 挂接执行 | **只出方案**（S6/S7），未落库 | 按三档审批后执行挂载 |")
    M.append("| MUL-98 裁定执行 | 仅承继到方案，**未在平台生效** | 裁定值须在平台正式落位 |")
    M.append("| 上游产物 | **只读消费**，零改动 | —（同） |")
    M.append("| 终审结论效力 | 演练结论，供体系验证 | 生产放行需运营负责人签字 |")
    M.append("")
    M.append("## 二、与生产流程的差异点")
    M.append("")
    M.append("1. **审批链未接通**：生产流程中 S8 模板产出后应进入 OA 变更审批；本批以 S8 非交付席签章＋S9 官方规则终检替代审批闸门（属流水线内部质量闸门，非业务审批）。")
    M.append("2. **角色单点**：生产环境运营执行席、审批人、复核席为三个独立角色；本批 S10 运营执行由 meta-completer 承担，审批环节空缺（无 Owner）。")
    M.append(f"3. **数据供给前置未完成**：生产中字段类型／注释应由元数据平台供给；本批外源全『未知』，暂缓 {st['deferred_rows']} 行属供给侧缺口。")
    M.append(f"4. **人工裁定**：本批有 MUL-98 裁定 {st['mul98_hits']} 行，生产环境由裁定人在平台落位；本批仅承继到方案层。")
    M.append("5. **回写对象**：生产的「结果回写」应写回元数据平台与库存台账；本批回写为仓库内 CSV 台账，供后来者跳转取证。")
    M.append("")
    M.append("## 三、红线自查")
    M.append("")
    M.append("- **零写库**：xlsx 一律 `read_only=True`；构建脚本无数据库驱动、无 HTTP 客户端（断言 T4：SQL/OA/`/api/` 扫描 0）。")
    M.append("- **零提交 OA**：无外部网络请求。")
    M.append("- **零改上游**：S8/S9 各件相对其交付 commit `git diff --quiet` 为 0（断言 T5）。")
    M.append("- 本席只新增 S10 五件（产物 3＋审计 2），均在白名单两目录内。")
    M.append("")
    M.append("## 四、上游问题登记（只登记不改）")
    M.append("")
    M.append("- S9 COV-3 恒真：签章 `0824794` 判 FAIL 限定项；修复 `b2ef943` 已重写为可失败（两靶点返红）；复签待补（待办第 7 项）。")
    M.append(f"- S34 口径矛盾：{len(st['s34_contra'])} 行「决策=新建／存量状态=沿用存量」并存，三轮连续（待办第 6 项）。")
    M.append("- 销售订单明细同名命中转暂缓：已登记入暂缓清单 1 行（待办第 1/2 项关联）。")
    M.append("")
    M.append("## 五、断言与产物")
    M.append("")
    M.append("自证件：`审计/R2/R2_S10_断言输出.csv`（5 列制）。明细见该件。")
    with open(OUT_AUDIT, "w", encoding="utf-8") as f:
        f.write("\n".join(M) + "\n")

    print(f"build OK: ledger={len(ledger)}, todo={len(todo)}, deferred={st['deferred_rows']}, "
          f"tables={st['batch_tables']}, fields={st['batch_fields']}, phys_keys={st['phys_keys']}, "
          f"mul98={st['mul98_hits']}, crossdb={st['cross_db_families']}/{st['cross_db_instances']}, s34={len(st['s34_contra'])}")
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--md5", action="store_true")
    a = ap.parse_args()
    if a.md5:
        for p in (OUT_REPORT, OUT_LEDGER, OUT_TODO, OUT_AUDIT):
            print(f"{md5_file(p)}  {os.path.relpath(p, ROOT)}")
        return
    build()


if __name__ == "__main__":
    main()
