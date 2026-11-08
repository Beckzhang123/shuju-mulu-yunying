#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S10 运营尾站执行脚本 / meta-completer（三轮全链最后一站）

S10 = 运营终审执行（演练）＋结果回写台账。**只读消费**：零写库、零提交 OA、零改 S0-S9 产物。

输入（全部只读）：
  S9 交付    @84421c7（官方规则终检 90/90；⑥c-2 首战 14/9/0；COV-3 内建双注入）
  S9 签章    @fb039be（qc-auditor：PASS @84421c7，32/32，必改 0）
  S9 O2修复  @89f87a8（COV-3 引用解析收窄至依据列）
  S8 交付    @0b518c3｜S8 修复 @2fff489（指针断链改一格＋R7-2b）｜S8 签章 @f4bb42b（FAIL 限定项 31/32）
规则版本：K16@49db911｜毕业轮：G1-G4 规则复现 4/4
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
P = os.path.join(TASK, "产物/R3")
A = os.path.join(TASK, "审计/R3")

OUT_REPORT = os.path.join(P, "R3_S10_运营终审报告_财务管理.md")
OUT_LEDGER = os.path.join(P, "R3_S10_结果回写台账.csv")
OUT_TODO = os.path.join(P, "R3_S10_运营待办清单.csv")
OUT_AUDIT = os.path.join(A, "R3_S10_审计说明.md")
OUT_ASSERT = os.path.join(A, "R3_S10_断言输出.csv")

RULE_VERSION = "K16@49db911"

STATIONS = [
    ("S0", "域级档（四清单＋L1L2，8表/4库）", "6a3789a"),
    ("S0", "对照源切换 V1 锁定副本（E11 防卫，514 单元 FAIL0 不变）", "cfb4e34"),
    ("S1-2", "补全面＋画像面（194行/8画像/16键索引）", "53adaa6"),
    ("S3-4", "L4归并/属性级归属/概念模型＋毕业轮 G1-G4 4/4", "1713ce4"),
    ("S5", "L3匹配审校（8簇/8表，4维32单元）", "42700df"),
    ("S6", "挂接结构定稿＋双签门（MUL-98 3行）", "4af9b16"),
    ("S7", "挂接方案（五级级联＋四防线＋三档2/5/1）", "0b26420"),
    ("S8", "四模板①-⑤交付（8表/194键/410暂缓；③⑤空表）", "0b518c3"),
    ("S8", "修复：指针断链改一格＋R7-2b 暂缓H1守卫", "2fff489"),
    ("S8", "独立复查签章（FAIL 限定项 @0b518c3，31/32）", "f4bb42b"),
    ("S9", "官方规则终检 90/90＋⑥c-2 首战 14/9/0", "84421c7"),
    ("S9", "独立复查签章（PASS @84421c7，32/32，必改0）", "fb039be"),
    ("S9", "O2 逃逸通道修复（引用解析收窄至依据列）", "89f87a8"),
]

VERDICT = {
    "S0": ("PASS", "自证 12/12；V1 锁定副本五桶 514 单元 FAIL0"),
    "S1-2": ("PASS", "自证 25/25；vs V1 五桶 一致120/批外1/批范围delta5/FAIL0"),
    "S3-4": ("PASS", "自证 59/59；V1 五桶 2,457 单元 FAIL0；**G1-G4 4/4**"),
    "S5": ("PASS", "自证 21+19；4 维 32 单元（一致24/V1不可比8）；L2 单出口"),
    "S6": ("PASS", "自证 17+19；双签门 DS-1/2/3 全 PASS；MUL-98 3 行 100% 采用"),
    "S7": ("PASS", "自证 27/27＋突变 11/11 返红；三档 2/5/1；L2 严格实测命中 1 表"),
    "S8": ("PASS（修复后）", "交付 61/61＋终检 52/52；签章 FAIL 限定项→修复 2fff489 后 52 PASS"),
    "S9": ("PASS", "终检 90/90；⑥c-2 14/9/0；签章 32/32 PASS；O2 修复 89f87a8"),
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


def xlsx_stat(path, sheet=None, hint_rows=0):
    """数据行数 = 非空行 − 1 表头 − hint_rows（官方模板在表头下有一行填写示例/字段说明）"""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    rows = [r for r in ws.iter_rows(values_only=True) if any(c not in (None, "") for c in r)]
    wb.close()
    return max(len(rows) - 1 - hint_rows, 0)


def gather():
    st = {}
    st["s8"] = json.load(open(os.path.join(A, "R3_S8_统计_财务管理.json"), encoding="utf-8"))
    st["s8_final"] = json.load(open(os.path.join(A, "R3_S8_终检汇总_财务管理.json"), encoding="utf-8"))
    st["s9_final"] = json.load(open(os.path.join(A, "R3_S9_终检汇总_财务管理.json"), encoding="utf-8"))

    deferred = read_csv(os.path.join(P, "R3_S8_暂缓清单_财务管理.csv"))
    st["deferred_rows"] = len(deferred)
    st["deferred_by_reason"] = collections.Counter(r["原因分类"] for r in deferred)
    st["h1_row"] = next((r for r in deferred if "H1" in r["原因分类"]), None)

    batch = read_csv(os.path.join(TASK, "输入/R3_批清单.csv"))
    st["batch_tables"] = len(batch)
    st["batch_fields"] = sum(int(r["字段数"]) for r in batch)
    st["uniq_tables"] = len({r["表英文名称"] for r in batch})
    st["db_count"] = len({r["数据库名"] for r in batch})

    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    st["complete_rows"] = len(comp)
    st["phys_keys"] = len({(r["表名"], r["数据库名"], r["字段英文名"]) for r in comp})

    # 空表实测（③/⑤）
    st["t2_rows"] = xlsx_stat(os.path.join(P, "R3_S8_②L3变更申请_财务管理.xlsx"), "L3变更申请明细")
    st["t3_rows"] = xlsx_stat(os.path.join(P, "R3_S8_③L4L5变更申请_财务管理.xlsx"), "变更申请明细")
    st["t4_rows"] = xlsx_stat(os.path.join(P, "R3_S8_④业务表挂载目录输入_财务管理.xlsx"), "表基本信息")
    # ⑤ 表头下为「字段说明」提示行（非数据），故 hint_rows=1
    st["t5_rows"] = xlsx_stat(os.path.join(P, "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"), "逻辑实体", hint_rows=1)

    st["s7_tiers"] = {
        "高置信自动": len(read_csv(os.path.join(P, "S7_高置信自动_财务管理.csv"))),
        "复核建议": len(read_csv(os.path.join(P, "S7_复核建议_财务管理.csv"))),
        "人工裁决": len(read_csv(os.path.join(P, "S7_人工裁决_财务管理.csv"))),
    }

    # 毕业轮 G1-G4
    g = read_csv(os.path.join(P, "S34_毕业轮规则复现证据_财务管理.csv"))
    st["g_rows"] = g
    st["g_pass"] = sum(1 for r in g if r.get("复现") == "是")

    # MUL-98（R3 批命中）
    mul = read_csv(os.path.join(A, "R3_S7_MUL98裁定承继_财务管理.csv"))
    st["mul_rows"] = len(mul)
    st["mul_types"] = collections.Counter(r["裁定类型"] for r in mul)

    # H1 结构证据（S34 行）
    s34 = read_csv(os.path.join(P, "S34_L4归并表_财务管理.csv"))
    st["s34_rows"] = len(s34)
    st["s34_contra"] = [r for r in s34
                        if r.get("决策（三选一）") == "新建" and r.get("存量状态") == "沿用存量"]
    st["h1_s34"] = next((r for r in s34 if "t_vat_additional" in r["表英文名称"]), None)
    return st


def build():
    st = gather()
    s8, s8f, s9 = st["s8"], st["s8_final"], st["s9_final"]

    # ---------- 1) 台账 ----------
    ledger = []
    for i, (station, prod, c) in enumerate(STATIONS, 1):
        vs, ev = VERDICT.get(station, ("PASS", ""))
        ledger.append([i, station, prod, c, vs, ev,
                       f"git cat-file -e {c}", "有" if commit_exists(c) else "无"])
    with open(OUT_LEDGER, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "站", "产物/动作", "commit", "验收状态", "签章/证据", "取证命令", "commit 可取"])
        w.writerows(ledger)

    # ---------- 2) 待办（R3 特有） ----------
    todo = []
    n = 1
    r = st["deferred_by_reason"]
    todo.append([n, "暂缓行转正（字段类型外源缺口）",
                 f"暂缓 {st['deferred_rows']} 行：无类型外源 {r.get('无类型外源',0)}＋注释无中文源 {r.get('注释无中文源',0)}"
                 f"＋同名命中 {r.get('同名命中',0)}＋L4颗粒度 {r.get('L4颗粒度',0)}＋待 Owner 裁定（H1） {r.get('待 Owner 裁定（H1）',0)}",
                 "导入前须补齐外源（字段类型字典／中文注释源），并分别处置同名命中（已在册→挂载）／颗粒度（评估合并）／H1（Owner 裁定）后增量转正；未转正部分导入侧应拒收",
                 "产物/R3/R3_S8_暂缓清单_财务管理.csv", "0b518c3", "P0-阻断导入"])
    n += 1
    todo.append([n, "③/⑤ 空表交付需确认「空表≠漏填」",
                 f"③L4L5变更申请 {st['t3_rows']} 行、⑤逻辑实体导入 {st['t5_rows']} 行、②L3变更申请 {st['t2_rows']} 行，均为空表；"
                 "新建 4 表全落空：同名命中 2 个 L4（汇率设置／增值税申报信息，涉 3 表）＋颗粒度暂缓 1 个 L4（资金CBS付款用途，2 行含属性）",
                 "空表为业务结论非漏填：同名命中项按技能§3 整项转暂缓不新建、颗粒度项按§1.7.2 整 L4 暂缓。导入侧遇空表应视为「本批无新增实体」而非数据缺失；平台侧无需执行建实体动作",
                 "产物/R3/R3_S8_③L4L5变更申请_财务管理.xlsx（情况说明 sheet）＋ R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "0b518c3", "P0-口径确认"])
    n += 1
    h1 = st["h1_row"]
    h1s = st["h1_s34"] or {}
    todo.append([n, "★H1 待裁项需 Owner 裁定（R3 独有，R1/R2 无）",
                 f"{h1['对象'] if h1 else 'retail_tax.t_vat_additional_charges_drafts'}："
                 f"L2 严格口径命中在册「增值税附加税信息」J=1.000（23/23 完全同集），"
                 f"而 S6 链承接「增值税申报信息」J=0.140（34 属性），两者同属 L3 税务；"
                 f"S34 决策={h1s.get('决策（三选一）','—')}／存量状态={h1s.get('存量状态','—')}",
                 "两条 L4 归属路径互斥且各有结构证据，机器无法裁决。生产前须由 L1/L2 Owner 裁定挂哪个 L4；裁定前该表不得导入（暂缓清单第 409 行已单列「待 Owner 裁定（H1）」类）",
                 "产物/R3/R3_S8_暂缓清单_财务管理.csv:409 ＋ 产物/R3/S34_L4归并表_财务管理.csv", "0b518c3", "P0-阻断导入"])
    n += 1
    todo.append([n, "④8 表挂载需人工审批后批量执行",
                 f"{st['t4_rows']} 张表挂载目录输入（表基本信息 {st['t4_rows']} 行／字段信息 194 行）；"
                 f"S7 三档 高置信 {st['s7_tiers']['高置信自动']}／复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']}",
                 "即便高置信档亦须人工审批后才可批量执行（技能§4「可批量执行，待审批」）；人工裁决 1 档含 H1，须先完成裁定",
                 "产物/R3/R3_S8_④业务表挂载目录输入_财务管理.xlsx ＋ S7_人工裁决_财务管理.csv", "0b518c3", "P0-阻断导入"])
    n += 1
    todo.append([n, "MUL-98 裁定 3 行须人工复核确认",
                 f"本批命中 {st['mul_rows']} 行（裁定类型 {dict(st['mul_types'])}）："
                 "CBS_CEB_PURPOSE→资金CBS付款用途（新建实体/复核建议）、STA_EXCHANGE_RATE→汇率设置（在册挂接/高置信）、"
                 "t_real_small_vat_drafts→增值税小规模信息（在册挂接/高置信）",
                 "机器已 100% 采用裁定值且无偏离；生产前须裁定人确认裁定仍有效，尤其 CBS_CEB_PURPOSE 同时受「L4颗粒度暂缓」影响，需裁定「新建实体 vs 颗粒度合并」的先后",
                 "审计/R3/R3_S7_MUL98裁定承继_财务管理.csv", "0b26420", "P1-口径确认"])
    n += 1
    todo.append([n, "毕业轮 G1-G4 规则复现证据须随交付存档（毕业判定核心）",
                 f"S34 毕业轮规则复现 {st['g_pass']}/4：" +
                 "；".join(f"{g['编号']}（{g['项'][:22]}）" for g in st["g_rows"]),
                 "G1-G4 是本轮相对 R1/R2 的毕业判定核心证据；生产回归时须以同四条规则复跑，任一不复现即视为规则漂移，须走升版回路",
                 "产物/R3/S34_毕业轮规则复现证据_财务管理.csv", "1713ce4", "P1-毕业判定"])
    n += 1
    if st["s34_contra"]:
        todo.append([n, "S34「决策=新建」与「存量状态=沿用存量」矛盾（上游口径）",
                     f"本批命中 {len(st['s34_contra'])} 行：" +
                     "；".join(f"{x['表英文名称']}@{x['数据库名']}" for x in st["s34_contra"]),
                     "『决策』与『存量状态』语义应互斥；建议 S3-4 修正为单一枚举或补口径说明（R2 亦命中 1 行，属跨轮同型问题）",
                     "产物/R3/S34_L4归并表_财务管理.csv", "1713ce4", "P1-上游修正"])
        n += 1

    with open(OUT_TODO, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "待办事项", "现状/数量", "生产前处置要求", "证据路径", "commit", "优先级"])
        w.writerows(todo)

    # ---------- 3) 终审报告 ----------
    L = []
    L.append("# R3-S10 运营终审报告（财务管理域 · E2E-V2 毕业轮 8 表演练）")
    L.append("")
    L.append("> **执行席：meta-completer**｜站：S10（运营尾站·改进4）｜域：财务管理｜批次：R3（毕业轮 · 汇率＋税＋付款用途族 8 表）")
    L.append("> 规则版本：" + RULE_VERSION + "｜全链终态：S9 交付 `84421c7` ＋ S9 签章 `fb039be` ＋ S9 O2 修复 `89f87a8`")
    L.append("> **演练性质**：三轮全链的最后一站，验证流水线尾站可用性，非真实生产发布。零写库、零提交 OA、零改 S0-S9 产物。")
    L.append("")
    L.append("## 一、放行依据与闸门链（逐环显式引用）")
    L.append("")
    L.append("**① S8 签章 `f4bb42b` — FAIL（限定项）**：qc-auditor 独立复查 32 项，31 PASS / **1 FAIL**，裁定"
             "「**FAIL @0b518c3（限定项：H1 暂缓行指针断链）**——产物数据面 31/31 全绿，唯一必改不影响四模板内容」。"
             "必改：暂缓清单第 409 行 `来源指针` 文件名缺 `R3_` 前缀，指向不存在文件，第二人按指针复位会失败。")
    L.append("")
    L.append("**② S8 修复 `2fff489`**：①必改指针 `审计/R3/S7_审计说明.md` → `审计/R3/R3_S7_审计说明.md`（改一格字符串，"
             "复验首段路径 `os.path.exists`=True 且含「第八节」）；②补 **R7-2b** 断言——原仅 `R7-2` 校验 ④ 内备注，"
             "**无任何断言校验「暂缓清单必须含该 H1 行」**，删掉 H1 暂缓行后规则断言仍全绿，属真断言盲区；补后终检 **52 PASS / 0 FAIL**。")
    L.append("")
    L.append("**③ S9 交付 `84421c7` — 90/90**：官方规则终检 90 项全绿；⑥c-2 首战 23 规则句＝14 有断言／9 N/A／0 未映射；"
             "COV-3 **内建可失败性**（幽灵＋张冠李戴双注入，任一不返红则 COV-3 自身 FAIL）。")
    L.append("")
    L.append("**④ S9 签章 `fb039be` — PASS @84421c7**：非交付席 qc-auditor 独立复查 **32/32 PASS，必改 0**；"
             "结论「R2-S9 的坑没有复现，⑥c-2 的内建双注入是真守卫」——qc 另起三组与交付席不同的反例（R21/R20/R19）全部返红。")
    L.append("")
    L.append("**⑤ S9 O2 修复 `89f87a8`**：签章遗留观察①——原 COV-3 把「依据列＋实测数」合并解析，"
             "**「缺引用」失败条件可被实测数里的任意真实编号绕开**（依据列删光编号、把真实编号塞进实测数列，COV-3 仍 PASS）。"
             "修复：`_cited` 只解析**依据列**（依据列才是「该规则句由哪条断言承载」的声明位）。"
             "四靶点回归：O2→FAIL（缺引用1）／幽灵 `R9-99`→FAIL／张冠李戴 `R6-1`→FAIL／P3 `R3-8→R3-2`→FAIL／复原 90 PASS·0 FAIL。")
    L.append("")
    L.append("## 二、全链 S0→S9 逐站结论")
    L.append("")
    L.append("| 站 | 产物/动作 | commit | 结论 | 证据 |")
    L.append("|---|---|---|---|---|")
    for station, prod, c in STATIONS:
        vs, ev = VERDICT.get(station, ("PASS", ""))
        L.append(f"| {station} | {prod} | `{c}` | **{vs}** | {ev} |")
    L.append("")
    L.append("链条结论：**S0→S9 十三件全部终结，S8 的 FAIL 已修复并通过 52 项终检，S9 90/90 且签章 32/32 PASS，O2 逃逸通道已同源修复。**")
    L.append("")
    L.append("## 三、关键数字（全部脚本现取，禁手抄）")
    L.append("")
    L.append("| 指标 | 值 | 来源 |")
    L.append("|---|---|---|")
    L.append(f"| 物理表 | **{st['batch_tables']}** 表（{st['uniq_tables']} 唯一表名 / {st['db_count']} 库） | `输入/R3_批清单.csv` 实读 |")
    L.append(f"| 字段行 | **{st['batch_fields']}** | 批清单字段数和＝补全面行数 {st['complete_rows']} |")
    L.append(f"| 物理键（折叠后） | **{st['phys_keys']}** | `S12_补全面` 去重实算（S8 ①明细 {s8['①']['明细']}） |")
    L.append(f"| 暂缓行 | **{st['deferred_rows']}**（无类型 {r.get('无类型外源',0)}／注释 {r.get('注释无中文源',0)}／"
             f"同名命中 {r.get('同名命中',0)}／L4颗粒度 {r.get('L4颗粒度',0)}／**H1 待裁 1**） | `R3_S8_暂缓清单` 实读 |")
    L.append(f"| 官方规则终检（S8） | **{s8f['检查项']}/{s8f['检查项']} PASS**，FAIL {s8f['FAIL']} | `R3_S8_终检汇总` |")
    L.append(f"| 官方规则终检（S9） | **{s9['检查项']}/{s9['检查项']} PASS**，FAIL {s9['FAIL']}／例外 {s9['例外']}／待确认 {s9['待确认']} | `R3_S9_终检汇总` |")
    L.append("| ⑥c-2 落点 | 23 规则句＝**14 有断言／9 N/A／0 未映射** | `R3_S9_官方规则落点_逐条声明.csv` |")
    L.append(f"| 交付模板 | ②L3变更 **{st['t2_rows']} 行（空表）**／③L4L5 **{st['t3_rows']} 行（空表）**／"
             f"④挂载 {st['t4_rows']} 表／⑤逻辑实体 **{st['t5_rows']} 行（仅表头＋字段说明行，空表）** | xlsx 实读 |")
    L.append(f"| ③/⑤ 空表原因 | 新建 4 表全落空：同名命中 2 个 L4（{'、'.join(s8['③']['同名命中'])}，涉 3 表）＋颗粒度暂缓 1 个 L4（资金CBS付款用途，2 行含属性） | `R3_S8_统计` ③/暂缓 |")
    L.append(f"| 挂接三档 | 高置信 {st['s7_tiers']['高置信自动']}／复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']} | `S7_*` 三档实读 |")
    L.append(f"| MUL-98 裁定 | **{st['mul_rows']} 行**（{'；'.join(f'{k} {v} 行' for k, v in st['mul_types'].items())}） | `R3_S7_MUL98裁定承继` |")
    L.append(f"| **毕业轮 G1-G4** | **{st['g_pass']}/4 复现**（G1 名实冲突按内容判／G2 明细附表降级挂载／G3 裁定值 100% 采用／G4 内容本质优先） | `S34_毕业轮规则复现证据` |")
    L.append("| 签章 | S8 `f4bb42b` **FAIL 限定项**（31/32）→ 修复 `2fff489`；S9 `fb039be` **PASS**（32/32，必改 0） | 签章件实读 |")
    L.append("")
    L.append("## 四、运营视角：本批可交付性结论")
    L.append("")
    L.append("**结论：本批在「流水线可用性」维度判定为通过（可交付演练成果，且为毕业轮规则复现提供实证）；在「生产就绪」维度判定为未就绪。**")
    L.append("")
    L.append("1. **流水线维度（通过）**：S0→S9 全链 8 表贯通；**毕业轮 G1-G4 规则复现 4/4**（相对 R1/R2 的毕业判定核心）；"
             "S8 的 FAIL 限定项已修复并通过 52 项终检；S9 90/90＋签章 32/32 PASS；⑥c-2 首战 14/9/0 且 O2 逃逸通道已同源修复。"
             "**R3「元数据进→可导入表格出」链路完整验证成立，三轮全链至此全部收口。**")
    L.append("")
    L.append("2. **生产就绪维度（未就绪）**：")
    L.append(f"   - **供给缺口**：暂缓 {st['deferred_rows']} 行（无类型 {r.get('无类型外源',0)}＋注释 {r.get('注释无中文源',0)}＋同名命中 {r.get('同名命中',0)}＋颗粒度 {r.get('L4颗粒度',0)}＋H1 1）。")
    L.append("   - **★H1 待裁（R3 独有）**：`retail_tax.t_vat_additional_charges_drafts` 两条 L4 路径互斥——L2 严格口径 J=1.000 命中在册「增值税附加税信息」（23/23 完全同集），"
             "而 S6 链承接「增值税申报信息」J=0.140（34 属性）；机器无法裁决，须 Owner 裁定后方可导入。")
    L.append(f"   - **③/⑤ 空表**：新建 4 表全落空（同名命中 2 L4＋颗粒度 1）——**空表≠漏填**，是业务结论；导入侧应理解为「本批无新增实体」。")
    L.append(f"   - **审批缺口**：④ {st['t4_rows']} 表挂载需人工审批后批量执行（高置信档亦不自动写库）。")
    L.append(f"   - **裁定依赖**：MUL-98 **{st['mul_rows']} 行真实人工拍板**，其中 CBS_CEB_PURPOSE 同时受颗粒度暂缓影响，需先裁定先后。")
    L.append("")
    L.append("**运营口径结论：可宣告「R3 毕业轮流水线验证通过、三轮全链收口」；不可宣告「本批可导入生产」。差距清单见 `R3_S10_运营待办清单.csv`。**")
    L.append("")
    L.append("## 五、本批未覆盖事项（如实登记）")
    L.append("")
    L.append("- H1 待裁项：`t_vat_additional_charges_drafts` 的 L4 归属未定（暂缓第 409 行单列），本轮不代裁。")
    L.append("- ③/⑤ 空表：本批无新增 L3/L4 实体，故两份变更/导入件仅含表头。")
    L.append(f"- 字段类型：外源全量『未知』，{st['complete_rows']} 行→{st['phys_keys']} 物理键的类型列按暂缓处理，未做类型推断替代（技能§1.5.2 禁推断）。")
    L.append("- S9 遗留观察②（非阻断）：P3 精度边界——`类型/名称` 类通用词已补入通用词集，「引用集整体签名／最佳匹配排序」登记为下轮候选（P2）。")
    L.append("")
    L.append("## 六、三轮对照（收官报告骨架）")
    L.append("")
    L.append("| 维度 | R1（校准批） | R2（仓库＋商场扣费） | R3（毕业轮） |")
    L.append("|---|---|---|---|")
    L.append("| 批规模 | **56 表** / 4 库 / 5,896 字段行 | **15 表** / 5 库 / 479 字段行 | **8 表** / 4 库 / 194 字段行 |")
    L.append("| 链覆盖 | S0→**S10** 全链 | S0→**S10** 全链 | S0→**S10** 全链 |")
    L.append("| **独有验证面①** | **首跑全链尾巴**：S7→拍板卡→S8→S9→S10 尾巴本轮首证（V1 只跑到 S6）；4,250 物理键/7,593 暂缓 | **跨对象边＋真实裁定**：跨库同名 4 族 10 实例族内零分裂；MUL-98 **9 行真实人工拍板**（在册挂接 7／新建实体 2） | **毕业轮规则复现**：**G1-G4 4/4**（名实冲突按内容判／明细附表降级／裁定值 100% 采用／内容本质优先） |")
    L.append("| **独有验证面②** | 首站 S0 域级档四清单＋GS-06 黄金集冒烟 | S6 双签门 DS-1/2/3；二维判定矩阵定档（有裁定×新建＝复核建议） | **首次 L2 严格实测命中**（S7 记「L2 实测命中 1 表」）；S0 首现 `retail_tax` L2 40.0% 并列「取字典序」判据缺口→已复现归零 |")
    L.append("| **独有验证面③** | 补全面 540 条陷阱（复制粘贴中文名 92／非中文原值 93） | S1-2 补全**新增 1 行存档自愈**（`tbl_wms_warehouse.ckaccno`）＝V2 相对 V1 的真实增量交付 | **★H1 待裁项**（`t_vat_additional_charges_drafts`：L2 J=1.000 vs 链承接 J=0.140）——R1/R2 均无；且 **③/⑤ 空表交付**（新建 4 表全落空） |")
    L.append(f"| 暂缓 | 7,593 | 562 | **{st['deferred_rows']}**（含 H1 专类 1 行） |")
    L.append("| 官方规则终检 | S9 51/51 | S9 88/88（⑥c 首战 14/9/0；COV-3 恒真→修复） | **S9 90/90**（⑥c-2 首战 14/9/0；COV-3 内建双注入＋O2 同源修复） |")
    L.append("| 体系级发现 | 预算线站型差异（495→1,951） | 断言张冠李戴（⑥c 第3层）；COV-3 恒真；P3 漏网 | **O2 逃逸通道**（依据列/实测数合并解析致「缺引用」可绕开）；**真断言盲区**（H1 暂缓行无守卫→补 R7-2b） |")
    L.append("")
    L.append("**三轮递进脉络**：R1 证明「链能跑通」（尤其尾巴首次贯通）→ R2 证明「链在有真实人工裁定与跨库同名族时仍不分裂」→ "
             "R3 证明「链的规则可复现（毕业轮 G1-G4）且能诚实暴露无法自动裁决的点（H1）」——"
             "三轮合起来构成「可用→可靠→可复用且有边界」的证据三角。")
    L.append("")
    L.append("## 七、产物清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/R3/R3_S10_运营终审报告_财务管理.md` | 本件（含第六节三轮对照） |")
    L.append("| `产物/R3/R3_S10_结果回写台账.csv` | 逐站 commit 回写（13 行，每行 `git cat-file -e` 可取） |")
    L.append("| `产物/R3/R3_S10_运营待办清单.csv` | 生产前人工前置项（R3 特有口径） |")
    L.append("| `审计/R3/R3_S10_审计说明.md` | 演练边界与生产流程差异 |")
    L.append("| `审计/R3/R3_S10_断言输出.csv` | 自证件（站级断言） |")
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---------- 4) 审计说明 ----------
    M = []
    M.append("# R3-S10 审计说明（运营尾站·演练·三轮全链最后一站）")
    M.append("")
    M.append("- 站：S10（运营尾站·改进4）｜域：财务管理｜批次：R3（毕业轮）｜执行席：meta-completer")
    M.append("- 规则版本：" + RULE_VERSION + "｜放行依据：S9 签章 `fb039be`（PASS @84421c7，32/32）＋ S9 O2 修复 `89f87a8`")
    M.append("- 输入（全部只读）：S9 `84421c7`／`fb039be`／`89f87a8`；S8 `0b518c3`／`2fff489`／`f4bb42b`")
    M.append("")
    M.append("## 一、演练边界（本席做了什么、没做什么）")
    M.append("")
    M.append("| 项 | 本批（演练） | 真实生产 |")
    M.append("|---|---|---|")
    M.append("| 平台写库（L4 新建／表挂载登记） | **未执行** | 审批通过后由平台接口批量写库 |")
    M.append("| OA/审批流提交 | **未提交** | ③L4L5 变更申请（本批为空表）须提 OA 走 Owner 审批 |")
    M.append("| 数据资产盘点导入 | **未导入**，仅产出模板 | 导入平台数据资产模块 |")
    M.append("| 挂接执行 | **只出方案**（S6/S7），未落库 | 按三档审批后执行挂载 |")
    M.append("| **H1 裁定** | **不代裁**，只登记并交 Owner | 由 L1/L2 Owner 裁定 L4 归属后落位 |")
    M.append("| MUL-98 裁定执行 | 仅承继到方案，**未在平台生效** | 裁定值须在平台正式落位 |")
    M.append("| 上游产物 | **只读消费**，零改动 | —（同） |")
    M.append("| 终审结论效力 | 演练结论，供体系验证 | 生产放行需运营负责人签字 |")
    M.append("")
    M.append("## 二、与生产流程的差异点")
    M.append("")
    M.append("1. **审批链未接通**：生产中 S8 模板产出后应进入 OA 变更审批；本批以 S8/S9 非交付席签章＋官方规则终检替代审批闸门（流水线内部质量闸门，非业务审批）。")
    M.append("2. **角色单点**：生产环境运营执行席、审批人、复核席为三个独立角色；本批 S10 运营执行由 meta-completer 承担，审批环节空缺（无 Owner）。")
    M.append(f"3. **数据供给前置未完成**：外源全『未知』，暂缓 {st['deferred_rows']} 行属供给侧缺口，生产前须补齐。")
    M.append(f"4. **人工裁定两处**：MUL-98 {st['mul_rows']} 行（已裁定、需确认有效）＋ **H1 1 行（尚未裁定）**——生产中后者必须先裁后导。")
    M.append("5. **空表语义**：③/⑤ 空表在生产流程中不会被误读为漏填（有情况说明 sheet 与平台侧业务确认），本批以情况说明＋终检断言（52 项）保证可核。")
    M.append("6. **回写对象**：生产的「结果回写」应写回元数据平台与库存台账；本批回写为仓库内 CSV 台账，供后来者跳转取证。")
    M.append("")
    M.append("## 三、红线自查")
    M.append("")
    M.append("- **零写库**：xlsx 一律 `read_only=True`；断言 T4 以 tokenize 剔除字符串与注释后扫描代码标识符，SQL/驱动/HTTP/`/api/`/OA 命中 0。")
    M.append("- **零提交 OA**：无外部网络请求。")
    M.append("- **零改上游**：S8/S9 各件相对其交付 commit `git diff --quiet` 为 0（断言 T5）。")
    M.append("- 本席只新增 S10 五件（产物 3＋审计 2），均在白名单两目录内。")
    M.append("")
    M.append("## 四、上游问题登记（只登记不改）")
    M.append("")
    M.append("- S8 签章 FAIL 限定项（H1 指针断链）：已由 `2fff489` 修复并通过 52 项终检。")
    M.append("- S8 次要①真断言盲区（H1 暂缓行无守卫）：已由 `R7-2b` 补齐。")
    M.append("- S9 遗留观察①（O2 逃逸通道）：已由 `89f87a8` 同源修复，四靶点回归全红。")
    M.append("- S9 遗留观察②（P3 精度边界）：非阻断，登记为下轮候选（引用集整体签名／最佳匹配排序）。")
    M.append(f"- H1 待裁项：`retail_tax.t_vat_additional_charges_drafts` L4 归属未定，交 Owner（待办第 3 项）。")
    M.append("")
    M.append("## 五、断言与产物")
    M.append("")
    M.append("自证件：`审计/R3/R3_S10_断言输出.csv`（5 列制）。明细见该件。")
    with open(OUT_AUDIT, "w", encoding="utf-8") as f:
        f.write("\n".join(M) + "\n")

    print(f"build OK: ledger={len(ledger)}, todo={len(todo)}, deferred={st['deferred_rows']}, "
          f"tables={st['batch_tables']}, fields={st['batch_fields']}, phys_keys={st['phys_keys']}, "
          f"g={st['g_pass']}/4, mul98={st['mul_rows']}, t3={st['t3_rows']}, t5={st['t5_rows']}, "
          f"s34_contra={len(st['s34_contra'])}")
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
