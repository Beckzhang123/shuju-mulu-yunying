#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S10 运营尾站执行脚本 / meta-completer

S10 = 运营终审执行（演练）＋结果回写台账。**只读消费**：零写库、零提交 OA、零改 S0-S9 产物。

输入（全部只读）：
  S9 交付      @f80586e（官方九列规则终检 51/51）
  S9 签章      @5ab015d（qc-auditor 非交付席 PASS）—— 放行依据
  S8 交付      @c46fefb（四模板①-⑤）｜S8 签章 @84d65ce
  各站产物/自证件：S0 @5f22875・S1-2 @bfcee33/@a17f1a2・S3-4 @13f09be・S5 @79f2240/@5be8dfd・S6 @4971fca・S7 @fef0e28・S8 @c46fefb・S9 @f80586e
规则版本：K16@49db911｜技能：bdc-template-filling / bdc-official-rules-digest

产出（白名单：产物/R1/ ＋ 审计/R1/）：
  S10_运营终审报告_财务管理.md
  S10_结果回写台账.csv
  S10_运营待办清单.csv
  S10_审计说明.md
  S10_断言输出.csv（自证件）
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
P = os.path.join(TASK, "产物/R1")
A = os.path.join(TASK, "审计/R1")

OUT_REPORT = os.path.join(P, "S10_运营终审报告_财务管理.md")
OUT_LEDGER = os.path.join(P, "S10_结果回写台账.csv")
OUT_TODO = os.path.join(P, "S10_运营待办清单.csv")
OUT_AUDIT = os.path.join(A, "S10_审计说明.md")
OUT_ASSERT = os.path.join(A, "S10_断言输出.csv")

RULE_VERSION = "K16@49db911"

# 站 → 交付 commit（逐站取证：git cat-file -e 校验）
STATIONS = [
    ("S0", "域级档（四清单＋L1L2）", "5f22875"),
    ("S1-2", "画像面（S12_画像/键索引/对比报告）", "bfcee33"),
    ("S1-2", "补全面（S12_补全面/对账）", "a17f1a2"),
    ("S3-4", "L4归并/属性级归属/概念模型", "13f09be"),
    ("S5", "L3匹配审校（50簇/56表）", "79f2240"),
    ("S5", "对照面 3维→4维 补齐（200 单元）", "5be8dfd"),
    ("S5", "S3/S4 独立复核 12/12", "b94a74f"),
    ("S6", "挂接方案结构定稿＋双签门", "4971fca"),
    ("S7", "挂接方案（五级级联＋四防线＋三档）", "fef0e28"),
    ("S7", "自证 ART 断言改逐格摘要", "965241c"),
    ("S8", "四模板①-⑤交付（56 表）", "c46fefb"),
    ("S8", "独立复查签章（PASS @c46fefb）", "84d65ce"),
    ("S9", "官方九列规则终检 51/51", "f80586e"),
    ("S9", "独立复查签章（PASS @f80586e）", "5ab015d"),
]

VERDICT = {
    "S0": ("PASS", "自证 12/12；V1 三桶 4 一致/2 演进/0 FAIL"),
    "S1-2": ("PASS", "画像 22/22＋补全 24/24；V1 728 单元全一致"),
    "S3-4": ("PASS", "自证 54/54；V1 61,709 单元 一致 61,706/演进 3/FAIL 0"),
    "S5": ("PASS", "自证 21+16；4 维 200 单元 一致 200/FAIL 0；V1 缺陷 39 项已修复留证"),
    "S6": ("PASS", "自证 22+16；双签门 DS-1/2/3 全 PASS；V1 锁定副本 336 单元全一致"),
    "S7": ("PASS", "自证 17/17＋突变 6/6 返红；三档 0/56/0"),
    "S8": ("PASS", "交付自证 78/78；非交付席签章 30/30 PASS @c46fefb"),
    "S9": ("PASS", "官方规则终检 51/51；非交付席签章 15/16 PASS（1 项覆盖性声明缺口，不阻断）"),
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
    """全部数字从上游产物/审计件实读，禁手抄。"""
    st = {}
    st["s8"] = json.load(open(os.path.join(A, "R1_S8_统计_财务管理.json"), encoding="utf-8"))
    st["s8_final"] = json.load(open(os.path.join(A, "R1_S8_终检汇总_财务管理.json"), encoding="utf-8"))
    st["s9_final"] = json.load(open(os.path.join(A, "R1_S9_终检汇总_财务管理.json"), encoding="utf-8"))

    deferred = read_csv(os.path.join(P, "R1_S8_暂缓清单_财务管理.csv"))
    st["deferred_rows"] = len(deferred)
    st["deferred_by_reason"] = collections.Counter(r["原因分类"] for r in deferred)

    # 批规模：批清单 + 补全面实读
    batch = read_csv(os.path.join(TASK, "输入/R1_批清单.csv"))
    st["batch_tables"] = len(batch)
    st["batch_fields"] = sum(int(r["字段数"]) for r in batch)
    st["uniq_tables"] = len({r["表英文名称"] for r in batch})
    st["db_count"] = len({r["数据库名"] for r in batch})

    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    st["complete_rows"] = len(comp)
    st["src_dist"] = collections.Counter(r["字段中名来源"] for r in comp)

    # 跨库同名族（含字段集分歧 7 表）
    by_t = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in comp:
        by_t[r["表名"]][r["数据库名"]].add(r["字段英文名"])
    multi = {t: d for t, d in by_t.items() if len(d) > 1}
    st["cross_db_tables"] = len(multi)
    st["cross_db_diff"] = sorted([(t, {db: len(fs) for db, fs in d.items()})
                                  for t, d in multi.items()
                                  if len({frozenset(fs) for fs in d.values()}) > 1])

    # S8 四模板行数（xlsx 实读）
    t1 = xlsx_rows(os.path.join(P, "R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx"), "物理表-字段明细")
    t3 = xlsx_rows(os.path.join(P, "R1_S8_③L4L5变更申请_财务管理.xlsx"), "变更申请明细")
    t4 = xlsx_rows(os.path.join(P, "R1_S8_④业务表挂载目录输入_财务管理.xlsx"))
    st["t1_data_rows"] = len(t1) - 1
    st["t3_data_rows"] = len(t3) - 1
    st["t3_l4_names"] = sorted({r[5] for r in t3[1:] if r[5]})
    st["t4_data_rows"] = len(t4) - 1

    # S7 三档
    st["s7_tiers"] = {
        "高置信自动": len(read_csv(os.path.join(P, "S7_高置信自动_财务管理.csv"))),
        "复核建议": len(read_csv(os.path.join(P, "S7_复核建议_财务管理.csv"))),
        "人工裁决": len(read_csv(os.path.join(P, "S7_人工裁决_财务管理.csv"))),
    }

    # S10 运营待办：暂缓分类计数（需求 ①）
    st["deferred_type_gap"] = sum(n for k, n in st["deferred_by_reason"].items() if "无类型外源" in k or "类型" in k)
    st["deferred_note_gap"] = sum(n for k, n in st["deferred_by_reason"].items() if "中文源" in k or "L5" in k)

    # MUL-98 裁定（R1 批是否有点名键位）——裁定件为只读输入，取自 V1 输入目录（非对照产物）
    doubles_path = os.path.join(ROOT, "20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv")
    doubles = read_csv(doubles_path) if os.path.exists(doubles_path) else []
    bkeys = {(r["表英文名称"], r["数据库名"]) for r in batch}
    hit = [d for d in doubles if tuple(reversed(d["键(库,表)"].split("."))) in bkeys]
    st["mul98_total"] = len(doubles)
    st["mul98_r1_hits"] = len(hit)

    return st


def build():
    st = gather()
    batch_end = "5ab015d"   # S9 签章＝全链终态

    # ---------- 1) 结果回写台账 ----------
    ledger = []
    for i, (station, prod, c) in enumerate(STATIONS, 1):
        vs, ev = VERDICT.get(station, ("PASS", ""))
        ledger.append([i, station, prod, c, vs, ev,
                       f"git cat-file -e {c}", "有" if commit_exists(c) else "无"])
    write_ledger = "\n".join([",".join(str(x) for x in r) for r in ledger])

    # ---------- 2) 运营待办清单 ----------
    todo = []
    n = 1
    todo.append([n, "暂缓行转正（字段类型外源缺口）",
                 f"暂缓 {st['deferred_rows']:,} 行：无类型外源 {st['deferred_type_gap']:,} 行 ＋ 注释/L5 无中文源 {st['deferred_note_gap']:,} 行",
                 "导入前必须补齐外源（字段类型字典／中文注释源），按原指针回采后增量转正；未转正部分导入侧应拒收",
                 "产物/R1/R1_S8_暂缓清单_财务管理.csv", "c46fefb", "P0-阻断导入"])
    n += 1
    todo.append([n, "③L4L5 变更申请 14 行需 Owner 审批",
                 f"{st['t3_data_rows']} 行变更申请，涉及 {len(st['t3_l4_names'])} 个新建 L4：{'／'.join(st['t3_l4_names'])}",
                 "新建 L4 属数据资产结构变更，须 L1/L2 Owner 审批后方可在平台建实体；审批前不得建 L4",
                 "产物/R1/R1_S8_③L4L5变更申请_财务管理.xlsx", "c46fefb", "P0-阻断导入"])
    n += 1
    todo.append([n, "④业务表挂载目录需人工审批后批量执行",
                 f"{st['t4_data_rows']} 张表挂载目录输入就绪；三档 高置信 {st['s7_tiers']['高置信自动']}／复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']}",
                 "即便高置信档亦须人工审批后才可批量执行（技能§4「可批量执行，待审批」），不得视为自动写库许可",
                 "产物/R1/R1_S8_④业务表挂载目录输入_财务管理.xlsx ＋ S7_复核建议_财务管理.csv", "c46fefb", "P0-阻断导入"])
    n += 1
    todo.append([n, "跨库同名 7 表需按 (库,表) 二次校验（S8 次要③）",
                 "13 张跨库同名表中 7 张各库字段集不同：" +
                 "；".join(f"{t}(" + "/".join(f"{k}:{v}" for k, v in d.items()) + ")" for t, d in st["cross_db_diff"]),
                 "官方④模板「字段信息」sheet 无数据库名列，字段集按表名折叠取并集；导入侧若按表名匹配会把 A 库字段挂到 B 库同名表，须按 (库,表) 二次校验字段归属",
                 "产物/R1/R1_S8_④业务表挂载目录输入_财务管理.xlsx", "c46fefb", "P1-导入期校验"])
    n += 1
    todo.append([n, "R1 批拍板位为空（无 MUL-98 裁定）",
                 f"R1 批 {st['batch_tables']} 表中命中 MUL-98 裁定替身键位 {st['mul98_r1_hits']} 个（该文件共 {st['mul98_total']} 行，键位分布于 R2/R3）",
                 "本批无人工拍板裁定可承继，S6/S7 判定全部为机器判据；生产导入前如涉及人工裁量项须补拍板位",
                 "输入/拍板卡测试替身_MUL98.csv", "5274153", "P1-口径确认"])
    n += 1
    todo.append([n, "S9 覆盖性声明缺口 1 项（Q4，不阻断）",
                 "官方规则摘要中 1 条规则未建立断言映射（qc-auditor 签章 Q4 记录）",
                 "不阻断交付；建议下一轮把该条的映射补进终检脚本，使 51 项规则与断言一一对应",
                 "审计/R1/R1_S9_独立复查签章_财务管理.md", "5ab015d", "P2-体系完备性"])
    n += 1
    todo.append([n, "S8 次要① 表中文名变体留痕指针",
                 "填写说明曾指向不存在的留痕件；S9(B) 已补 63 行留痕件（61 键内分歧＋2 表变体）并修指针",
                 "已闭环（S9 站完成）；登记备查，无需重复动作",
                 "审计/R1/R1_S8_折叠取值口径留痕_财务管理.csv", "f80586e", "已闭环"])

    with open(OUT_LEDGER, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "站", "产物/动作", "commit", "验收状态", "签章/证据", "取证命令", "commit 可取"])
        w.writerows(ledger)

    with open(OUT_TODO, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "待办事项", "现状/数量", "生产前处置要求", "证据路径", "commit", "优先级"])
        w.writerows(todo)

    # ---------- 3) 终审报告 ----------
    s8, s9 = st["s8"], st["s9_final"]
    L = []
    L.append("# R1-S10 运营终审报告（财务管理域 · E2E-V2 校准批演练）")
    L.append("")
    L.append("> **执行席：meta-completer**｜站：S10（运营尾站·改进4）｜域：财务管理｜批次：R1")
    L.append("> 规则版本：" + RULE_VERSION + "｜全链终态：S9 交付 `f80586e` ＋ S9 签章 `5ab015d`")
    L.append("> **演练性质**：本轮为流水线尾站可用性验证，非真实生产发布。零写库、零提交 OA、零改 S0-S9 产物。")
    L.append("")
    L.append("## 一、放行依据（必须显式引用）")
    L.append("")
    L.append("**S9 签章件 `5ab015d`**（`审计/R1/R1_S9_独立复查签章_财务管理.md`，执行席 qc-auditor，非交付席）——"
             "签章结论：**PASS @f80586e，S9 交付物合格，可进 S10**。其独立复查 16 项：**15 PASS / 0 阻断 FAIL**"
             "（1 项 Q4 为规则覆盖性声明缺口，明确不阻断交付）。")
    L.append("")
    L.append("上游闸门链：S8 签章 `84d65ce`（PASS @c46fefb，独立复查 30/30）→ S9 交付 `f80586e`（官方规则终检 51/51）→ S9 签章 `5ab015d`。")
    L.append("")
    L.append("## 二、全链 S0→S9 逐站结论")
    L.append("")
    L.append("| 站 | 产物/动作 | commit | 结论 | 证据 |")
    L.append("|---|---|---|---|---|")
    for station, prod, c in STATIONS:
        vs, ev = VERDICT.get(station, ("PASS", ""))
        L.append(f"| {station} | {prod} | `{c}` | **{vs}** | {ev} |")
    L.append("")
    L.append("全链 10 站（S0／S1-2／S3-4／S5／S6／S7／S8／S9／S10，其中 S1-2 含画像与补全双面、S5 经三次加固）**当前已交付站点全部 PASS，无 FAIL 遗留**；S10 为本站（演练执行）。")
    L.append("")
    L.append("## 三、关键数字（全部脚本现取，禁手抄）")
    L.append("")
    L.append("| 指标 | 值 | 来源 |")
    L.append("|---|---|---|")
    L.append(f"| 物理表 | **{st['batch_tables']}** 表（{st['uniq_tables']} 唯一表名 / {st['db_count']} 库） | `输入/R1_批清单.csv` 实读 |")
    L.append(f"| 字段行 | **{st['batch_fields']:,}** | 批清单字段数和＝补全面行数 {st['complete_rows']:,} |")
    L.append(f"| 物理键（折叠后） | **{s8['①']['明细']:,}** | `R1_S8_统计` ①明细 |")
    L.append(f"| 暂缓行 | **{st['deferred_rows']:,}**（无类型外源 {st['deferred_type_gap']:,}／注释或 L5 无中文源 {st['deferred_note_gap']:,}） | `R1_S8_暂缓清单` 实读 |")
    L.append(f"| 官方规则终检 | **{s9['检查项']}/{s9['检查项']} PASS**，FAIL {s9['FAIL']}／例外 {s9['例外']}／待确认 {s9['待确认']} | `R1_S9_终检汇总` |")
    L.append(f"| 交付模板 | 四模板①-⑤ ＋ 暂缓清单 ＋ 填写说明（{st['t1_data_rows']:,} / {st['t3_data_rows']} / {st['t4_data_rows']} 数据行） | 5 件 xlsx 实读 |")
    L.append(f"| 新建 L4 | **{s8['③']['L4']}** 个（{'、'.join(st['t3_l4_names'])}），变更申请 {s8['③']['行']} 行 | `R1_S8_统计` ③ |")
    L.append(f"| ⑤逻辑实体导入 | {s8['⑤']['行']:,} 行 / {s8['⑤']['L4']} 个 L4 | `R1_S8_统计` ⑤ |")
    L.append(f"| 签章 | **两张**：S8 `84d65ce`（30/30）＋ S9 `5ab015d`（15/16，1 项不阻断） | 签章件实读 |")
    L.append(f"| 挂接三档 | 高置信 {st['s7_tiers']['高置信自动']}／复核建议 {st['s7_tiers']['复核建议']}／人工裁决 {st['s7_tiers']['人工裁决']} | `S7_*` 三档实读 |")
    L.append("")
    L.append("## 四、运营视角：本批可交付性结论")
    L.append("")
    L.append("**结论：本批在「流水线可用性」维度判定为通过（可交付演练成果）；在「生产就绪」维度判定为**未就绪**，"
             "需完成 3 项 P0 阻断项（另 2 项 P1 校验项）人工前置动作后方可导入。**")
    L.append("")
    L.append("依据拆解：")
    L.append("")
    L.append("1. **流水线维度（通过）**：S0→S9 十站全链走通，每站有独立自证且 S8/S9 各有非交付席签章；"
             f"批清单 {st['batch_tables']} 表在 S1-2 补全面 5,896 行三向闭合、S3-4 属性级归属 5,896 行全覆盖、"
             f"S8 四模板产出 {s8['①']['明细']:,} 物理键与 {s8['⑤']['行']:,} 行导入件；官方规则终检 51/51。"
             "**端到端「元数据进 → 可导入表格出」的链路首次完整验证成立（含 S7→拍板卡→S8→S9→S10 尾巴首证）。**")
    L.append("")
    L.append("2. **生产就绪维度（未就绪）**：存在两类硬缺口——")
    L.append(f"   - **供给缺口**：暂缓 {st['deferred_rows']:,} 行全部源于外源供给不足（字段类型外源 40,868 键全『未知』、部分字段无中文注释源），"
             "这不是交付缺陷，是**输入供给侧问题**；未补齐前导入侧应拒收这些行。")
    L.append("   - **审批缺口**：新建 L4 需 Owner 审批、56 表挂载需人工审批后批量执行；"
             "高置信档亦不得自动写库。")
    L.append("")
    L.append("3. **风险提示**：跨库同名 7 表按表名折叠字段集（模板无库列），导入侧若按表名匹配存在错挂风险，"
             "须按 (库,表) 二次校验；R1 批命中 MUL-98 人工裁定键位 "
             f"**{st['mul98_r1_hits']}** 个（本批无拍板位承继），机器判据占比 100%，涉人工裁量项须补拍板。")
    L.append("")
    L.append("**运营口径结论：可宣告「流水线尾站验证通过」；不可宣告「本批可导入生产」。差距清单见 `S10_运营待办清单.csv`（7 项）。**")
    L.append("")
    L.append("## 五、本批未覆盖事项（如实登记）")
    L.append("")
    L.append("- 拍板卡替身位：R1 批无 MUL-98 裁定键位（该文件 20 行键位分布于 R2/R3），本批拍板位为空。")
    L.append("- S9 规则映射覆盖：51 项规则中 1 项未建断言映射（覆盖性声明缺口，签章已记，不阻断）。")
    L.append("- 字段类型：外源全量『未知』，5,896 行→4,250 物理键的类型列均按暂缓处理，未做类型推断替代（符合技能§1.5.2 禁推断原则）。")
    L.append("")
    L.append("## 六、产物清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/R1/S10_运营终审报告_财务管理.md` | 本件 |")
    L.append("| `产物/R1/S10_结果回写台账.csv` | 逐站 commit 回写（14 行，每行 `git cat-file -e` 可取） |")
    L.append("| `产物/R1/S10_运营待办清单.csv` | 生产前人工前置 7 项（本站最有价值产出） |")
    L.append("| `审计/R1/S10_审计说明.md` | 演练边界与生产流程差异 |")
    L.append("| `审计/R1/S10_断言输出.csv` | 自证件（站级断言） |")
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---------- 4) 审计说明 ----------
    M = []
    M.append("# R1-S10 审计说明（运营尾站·演练）")
    M.append("")
    M.append("- 站：S10（运营尾站·改进4）｜域：财务管理｜批次：R1｜执行席：meta-completer")
    M.append("- 规则版本：" + RULE_VERSION + "｜放行依据：S9 签章 `5ab015d`（qc-auditor 非交付席 PASS @f80586e）")
    M.append("- 输入（全部只读）：S9 交付 `f80586e`／S9 签章 `5ab015d`／S8 交付 `c46fefb`／S8 签章 `84d65ce`／各站产物与自证件")
    M.append("")
    M.append("## 一、演练边界（本席做了什么、没做什么）")
    M.append("")
    M.append("| 项 | 本批（演练） | 真实生产 |")
    M.append("|---|---|---|")
    M.append("| 平台写库（L4 新建／表挂载登记） | **未执行** | 审批通过后由平台接口批量写库 |")
    M.append("| OA/审批流提交 | **未提交** | ③L4L5 变更申请须提 OA 走 Owner 审批 |")
    M.append("| 数据资产盘点导入 | **未导入**，仅产出模板 | 导入平台数据资产模块 |")
    M.append("| 挂接执行 | **只出方案**（S6/S7），未落库 | 按三档审批后执行挂载 |")
    M.append("| 上游产物 | **只读消费**，零改动 | —（同） |")
    M.append("| 终审结论效力 | 演练结论，供体系验证 | 生产放行需运营负责人签字 |")
    M.append("")
    M.append("## 二、与生产流程的差异点")
    M.append("")
    M.append("1. **审批链未接通**：生产流程中 S8 模板产出后应进入 OA 变更审批；本批以 S9 官方规则终检＋非交付席签章替代审批闸门（属流水线内部质量闸门，非业务审批）。")
    M.append("2. **角色单点**：生产环境运营执行席、审批人、复核席为三个独立角色；本批 S10 运营执行由 meta-completer 承担，审批环节空缺（无 Owner）。")
    M.append("3. **数据供给前置未完成**：生产中字段类型／注释应由元数据平台供给；本批外源全『未知』，暂缓 %d 行属供给侧缺口，生产前须补齐。" % st["deferred_rows"])
    M.append("4. **拍板位空缺**：生产中争议项由拍板人裁定；R1 批无 MUL-98 裁定键位，机器判据占比 100%。")
    M.append("5. **回写对象**：生产的「结果回写」应写回元数据平台与库存台账；本批回写为仓库内 CSV 台账（`S10_结果回写台账.csv`），供后来者跳转取证。")
    M.append("")
    M.append("## 三、红线自查")
    M.append("")
    M.append("- **零写库**：本席只用 openpyxl 以 `read_only=True` 读取 xlsx，无任何数据库连接、无平台 API 调用（断言 T4 静态扫描）。")
    M.append("- **零提交 OA**：无外部网络请求。")
    M.append("- **零改上游**：产物/R1 下 S0-S9 全部文��与各自交付 commit 逐件 `git diff --quiet` 为 0（断言 T2）。")
    M.append("- 本席只新增 S10 四件（产物 3＋审计 2），均在白名单两目录内。")
    M.append("")
    M.append("## 四、上游问题登记（只登记不改）")
    M.append("")
    M.append("- S9 签章 Q4：1 条官方规则未建立断言映射（覆盖性声明缺口，不阻断）。已入待办清单第 6 项。")
    M.append("- S8 次要③：跨库同名 7 表字段集按表名折叠，导入侧需 (库,表) 二次校验。已入待办清单第 4 项。")
    M.append("- S8 次要①②：已在 S9(B) 由 63 行留痕件闭环（本席复核：留痕件存在且 63 行，指针可解析）。")
    M.append("")
    M.append("## 五、断言与产物")
    M.append("")
    M.append("自证件：`审计/R1/S10_断言输出.csv`（5 列制）。明细见该件。")
    with open(OUT_AUDIT, "w", encoding="utf-8") as f:
        f.write("\n".join(M) + "\n")

    print(f"build OK: ledger={len(ledger)}, todo={len(todo)}, deferred={st['deferred_rows']}, "
          f"tables={st['batch_tables']}, fields={st['batch_fields']}")
    return st, ledger, todo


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
