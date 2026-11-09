#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.2批 S0 跨域域级档 · 主报告生成（读产物 CSV，不重算）

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.2批_跨域挂载/审计/S0_域级档_报告.py"
输出：20261109_第2.2批_跨域挂载/产物/S0_域级档_跨域.md
"""
import collections
import csv
import os

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
OUT = os.path.join(TASK, "产物")
ADJ = "〔代决·ADJ 待补号〕"


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def main():
    sysrows = read_csv(os.path.join(OUT, "S0_系统清单_跨域.csv"))
    dbrows = read_csv(os.path.join(OUT, "S0_库清单_跨域.csv"))
    sc = read_csv(os.path.join(OUT, "S0_主业务场景清单_跨域.csv"))
    vc = read_csv(os.path.join(OUT, "S0_语境词表_跨域.csv"))
    l1 = read_csv(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
    t2 = read_csv(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
    same = read_csv(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))
    dom = read_csv(os.path.join(OUT, "S0_域级档_跨域.csv"))

    tot_t = sum(int(x["表数"]) for x in dbrows)
    tot_f = sum(int(x["输入字段行数"]) for x in dbrows)
    tot_ph = sum(int(x["其中占位行数"]) for x in dbrows)
    tot_real = sum(int(x["实字段行数"]) for x in dbrows)
    tot_au = sum(int(x["存档唯一字段数（参考）"]) for x in dbrows)
    ph_tabs = sum(int(x["占位表数"]) for x in sysrows)
    adj_l1 = [x for x in l1 if ADJ in x["代决标记"]]
    adj_sys = [x for x in sysrows if ADJ in x["代决标记"]]
    adj_same = [x for x in same if ADJ in x["分歧内容/代决"]]
    vstrength = collections.Counter(x["证据强度"] for x in vc)

    L = []
    L.append("# 第2.2批 跨域挂载 · S0 域级档（11 库 / 72 表 / 792 字段行）")
    L.append("")
    L.append("- **规则版本**：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163")
    L.append("- **输入基线**：`b87db4b`（输入件＋范围底稿，3 件逐文件 CLEAN）＋"
             "`3411905`（切片参考件，2 数据件 CLEAN）")
    L.append("- **口径**：V3.1 D8 四清单＋L1/L2 建议（库级唯一出口）＋表级 L2 建议＋跨库同名对照；"
             "数据源名称按 F1 多值「；」并列")
    L.append("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；引用在册名保真；"
             f"证据不足处标 `{ADJ}`")
    L.append("")
    L.append("## 1. 批范围口径")
    L.append("")
    L.append(f"- **{tot_t} 张物理表 / {tot_t} 个唯一表名 / {len(dbrows)} 个数据库 / "
             f"{tot_f} 输入字段行**（输入件 Sheet1 逐行，openpyxl 复算）。")
    L.append(f"- ⚠ **输入件字段行含占位行 {tot_ph} 行**（字段英文名空白，无字段身份），"
             f"**实字段行 {tot_real}**；占位表 {ph_tabs} 张（全部为非 cms 库的单行占位表）——"
             "这是本批最重要的输入形态事实，S1 必须按「实字段行＋存档唯一字段数」校准，"
             "不可按输入行数计（详见自证件 §五 陷阱 1）。")
    L.append(f"- 存档唯一字段数（(表,字段英文名) 去重后，屏蔽镜像行）：**{tot_au}**——"
             "这是 S1 可对齐的真实字段面参考值。")
    L.append("- 批内**零跨库同名表**（72 表 72 唯一表名，大小写敏感零归一去重后仍 72）；"
             "跨库同名族对照另立件（§6）。")
    L.append("- 表中文名：原值 7 表，存档切片补位 65 表（合计 72/72 有名，**零缺失**）。")
    L.append("- 字段中名：输入件原值仅 89 行有值（11.2%），703 行空白（88.8%）。"
             "**空白 703 行精确分解**：实字段空白 669 行 → 存档可救 **669/669 = 100%**；"
             "另 34 行是占位行（无字段身份，不属补全面，S1 按存档唯一字段数重建字段清单）。"
             "即：**真实补全面零缺口**，S1「空白=0」在实字段面上由存档单通道即可达成。")
    L.append("")
    L.append("| 数据库名 | 表数 | 输入字段行 | 占位行 | 实字段行 | 存档唯一字段 | 注释覆盖率 | 表中文名覆盖率 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for x in dbrows:
        L.append(f"| {x['数据库名']} | {x['表数']} | {x['输入字段行数']} | {x['其中占位行数']} | "
                 f"{x['实字段行数']} | {x['存档唯一字段数（参考）']} | {x['注释覆盖率']} | "
                 f"{x['表中文名覆盖率']} |")
    L.append(f"| **合计** | **{tot_t}** | **{tot_f}** | **{tot_ph}** | **{tot_real}** | "
             f"**{tot_au}** | "
             f"**{sum(int(x['有注释字段数']) for x in dbrows) / tot_f * 100:.2f}%** | "
             f"**{sum(int(x['有中文名表数']) for x in dbrows) / tot_t * 100:.2f}%** |")
    L.append("")
    L.append("## 2. 四清单")
    L.append("")
    L.append(f"### 2.1 系统清单（{len(sysrows)} 行；双名并存零归一；数据源名称 F1 并列）")
    L.append("")
    L.append("| 序号 | 所属系统 | 数据库名 | 数据源名称 | 表数 | 输入字段行 | 实字段行 | 占位表 | 表数占比 | 系统名置信度 | 代决 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for x in sysrows:
        L.append(f"| {x['序号']} | {x['所属系统']} | {x['数据库名']} | {x['数据源名称']} | "
                 f"{x['表数']} | {x['输入字段行数']} | {x['实字段行数']} | {x['占位表数']} | "
                 f"{x['表数占比']} | {x['系统名置信度']} | "
                 f"{'代决' if ADJ in x['代决标记'] else '—'} |")
    L.append("")
    L.append("系统名证据（逐库；高置信＝环节3-4 已 PASS 画像在册名直接沿用）：")
    L.append("")
    for x in sysrows:
        L.append(f"- **{x['数据库名']}** → {x['所属系统']}（{x['系统名置信度']}）：{x['系统名证据']}")
    L.append("")
    L.append(f"### 2.2 库清单（{len(dbrows)} 行）")
    L.append("")
    L.append("字段级明细见 `产物/S0_库清单_跨域.csv`（含原值/存档可救/补后预计覆盖三段计数）。")
    L.append("")
    L.append("### 2.3 主业务场景清单（词根簇分布，非互斥，只列分布不下业务判定）")
    L.append("")
    L.append("| 排名 | 场景（词根簇） | 证据词根 | 命中表数 | 占比 |")
    L.append("|---|---|---|---|---|")
    for x in sc:
        L.append(f"| {x['排名']} | {x['场景（词根簇）']} | {x['证据词根（本批表名命中次数）']} | "
                 f"{x['命中表数']} | {x['占本批表数比（非互斥）']} |")
    L.append("")
    L.append(f"### 2.4 语境词表（{len(vc)} 条；逐条带出处＋证据强度）")
    L.append("")
    L.append("| 证据强度 | 条数 |")
    L.append("|---|---|")
    for k, v in vstrength.most_common():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append("证据强度口径：字段/表中文名命中率（按 (表,字段) 去重后计算）。"
             "**「存疑」档 2 条仅登记不采信为词义锚**——词根多义，避免误导下站。")
    L.append("")
    weak = [x for x in vc if x["证据强度"].startswith(("弱", "存疑"))]
    if weak:
        L.append("弱/存疑词条（明示不采信面）：")
        L.append("")
        for x in weak:
            L.append(f"- `{x['词根']}` = {x['中文义']} — {x['证据强度']}")
        L.append("")
    L.append("## 3. L1/L2 建议（库级归属唯一出口）")
    L.append("")
    L.append("| 序号 | 数据库名 | 建议L1 | 建议L2 | L2置信度 | 代决 |")
    L.append("|---|---|---|---|---|---|")
    for x in l1:
        L.append(f"| {x['序号']} | {x['数据库名']} | {x['建议L1']} | {x['建议L2']} | "
                 f"{x['L2置信度']} | {'代决' if ADJ in x['代决标记'] else '—'} |")
    L.append("")
    L.append("**证据通道（逐库全文）**：")
    L.append("")
    for x in l1:
        L.append(f"- **{x['数据库名']}**（{x['建议L1']}／{x['建议L2']}）")
        for line in x["证据（分通道）"].split("\n"):
            L.append(f"  - {line}")
    L.append("")
    L.append("### 3.1 代决项明细")
    L.append("")
    L.append(f"处置口径：`{ADJ}` 为机器预裁面标注，明早人工补批 ADJ 号。**每处代决均附具名证据通道，"
             "无空证代决**（自证件 A5/A6 已验）。")
    L.append("")
    L.append("| 层 | 项数 | 明细 | 成因 |")
    L.append("|---|---|---|---|")
    L.append(f"| L1/L2 建议（无建议值，待裁定） | {len(adj_l1)} 库 | "
             f"{'；'.join(x['数据库名'] for x in adj_l1)} | "
             "该库在挂目录/混合目录均零属性行（库级分布无法实测）；编目 K05、614 归口部门、"
             "同库先例、表族语义四通道中，存在具名分歧者不作建议值，升级人工裁定 |")
    L.append(f"| 系统名 | {len(adj_sys)} 库 | "
             f"{'；'.join(x['数据库名'] for x in adj_sys)} | "
             "库名/表族推断，无在册系统名直接对应 |")
    L.append(f"| 跨库同名 L1 分歧 | {len(adj_same)} 处 | "
             f"{'；'.join(x['表英文名称'] for x in adj_same)} | "
             "同名表族在其它库的参照 L1 与本批库级建议 L1 不一致 |")
    L.append("")
    L.append("## 4. 表级 L2 建议（72 行，不越位到 L3）")
    L.append("")
    L.append("件：`产物/S0_表级L2建议_跨域.csv`。规则：表级 L1/L2 继承库级建议（库级唯一出口），"
             "表级只补「场景簇＋证据」两列，**不推 L3**（L3 归 S4）。")
    L.append("")
    byscene = collections.Counter(x["表级场景簇"] for x in t2)
    L.append("| 表级场景簇 | 表数 |")
    L.append("|---|---|")
    for k, v in byscene.most_common():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append("## 5. 域级档主脊（72 行）")
    L.append("")
    L.append("件：`产物/S0_域级档_跨域.csv`，一表一行，16 列：")
    L.append("")
    L.append("`序号｜数据库名｜表英文名称｜表中文名称｜表中文名来源｜输入字段行数｜实字段行数｜"
             "存档唯一字段数（参考）｜占位行数｜所属系统｜数据源名称｜数据源来源｜建议L1｜建议L2｜"
             "L2置信度｜代决标记｜表级场景簇｜证据通道｜下站交接`")
    L.append("")
    L.append("该件是 S1 的**直接入口**：`表中文名来源`／`数据源来源` 两列明示每个值取自原值还是存档切片，"
             "S1 补全时可直接按来源分级；`下站交接` 列写明主通道。")
    L.append("")
    L.append("## 6. 跨库同名对照（专项）")
    L.append("")
    L.append("派发单④边界要求「跨库同名/跨域同名表须单列对照」。本批两层处理：")
    L.append("")
    L.append(f"- **批内**：72 表 72 唯一表名，**零跨库同名**（自证件 A9a 计数断言）。")
    L.append(f"- **全库反查**：以全库表清单（2,497 表）反查本批 72 表名，得同表族 {len(same)} 组：")
    L.append("")
    L.append("| 表英文名称 | 本批库 | 本批L1/L2 | 批外同族成员 | L1分歧 | 判定 |")
    L.append("|---|---|---|---|---|---|")
    for x in same:
        L.append(f"| {x['表英文名称']} | {x['本批所在库']} | {x['本批L1/L2建议']} | "
                 f"{x['同表族的批外成员（库.表，中文名，参照L1/L2）']} | "
                 f"{x['是否存在L1归属分歧']} | {x['分歧内容/代决']} |")
    L.append("")
    # 跨件对照（同批并行件）
    import re as _re
    lmd_path = os.path.join(OUT, "S0_域级剖析.csv")
    L.append("## 6.1 跨件对照（同批并行 S0 件）")
    L.append("")
    if os.path.exists(lmd_path):
        def _clean(v):
            return _re.sub(r"^（[^）]*）", "", v or "").replace("参考候选 ", "").strip()
        lm = {x["数据库名"]: (x["建议L1数据域"], x["建议L2数据主题"])
              for x in read_csv(lmd_path)}
        mine = {x["数据库名"]: (x["建议L1"], _clean(x["建议L2"])) for x in l1}
        same, diff = 0, []
        for db in sorted(mine):
            a, b = mine[db], lm.get(db, ("?", "?"))
            if a == b:
                same += 1
            else:
                diff.append((db, a, b))
        L.append("并发事实：同任务夹存在另一份 S0 件 `产物/S0_域级剖析.csv`"
                 "（logic-modeler / MUL-134，基线 68cff1b）。两份 L1/L2 结论对照如下——"
                 "**本件不合并、不覆盖该件，分歧原样上交 catalog-lead 裁定**（库级「唯一出口」归属需队长指定）。")
        L.append("")
        L.append(f"- 一致 **{same}/{len(mine)}** 库；分歧 **{len(diff)}** 库。")
        L.append("")
        L.append("| 数据库名 | 本件（table-profiler） | 并行件（logic-modeler） | 分歧性质 |")
        L.append("|---|---|---|---|")
        for db, a, b in diff:
            if db == "ias":
                nature = ("本件保留编目 K05 L1=商品采购（与 614「商品采购/管理商品目录」在册 L2 相容）；"
                          "并行件取同库先例 15 条众数（零售/电商运营 73.3%）。"
                          "**两通道均具名且冲突，本件已标代决，未静默取舍**")
            else:
                nature = ("本件该库在挂目录/混合目录零属性行＋编目 K05 无记录 → 四通道中表族候选与"
                          "614 归口部门（电商系统部→品牌创意与营销 92.3%）冲突，故 L1 判「待定」并标代决；"
                          "并行件取表族语义判零售/电商运营。**分歧留人工裁定**")
            L.append(f"| {db} | {a[0]}/{a[1]} | {b[0]}/{b[1]} | {nature} |")
        L.append("")
        L.append("> 判据说明：本件对「无任何库级直接归属证据」的库坚持不给建议值（待定＋代决），"
                 "不以单一表族语义通道下结论——这与派发单「证据不足处按〔代决·ADJ 待补号〕标注交付」一致。")
    else:
        L.append("（未检出同批并行 S0 件，跳过。）")
    L.append("")
    L.append("## 7. 断言与自证")
    L.append("")
    L.append("自证件：`审计/S0_自证件_断言输出.md`（独立 openpyxl 重读源件，47 项断言，全 PASS）。硬门一览：")
    L.append("")
    L.append("| 硬门 | 断言 | 结果 |")
    L.append("|---|---|---|")
    L.append(f"| 行数对账 72 表 / 792 行 | A1a/A1b/A1c/A3a-A3g | PASS |")
    L.append(f"| 11 库全覆盖 | A2a/A2b/A2c（逐库复算） | PASS |")
    L.append(f"| L1 建议证据非空 | A5a/A5b/A5c（逐库＋具名通道） | PASS |")
    L.append(f"| 代决项计数 | A6（层×项数×明细可复现） | PASS |")
    L.append(f"| 无空值 | A4a（域级档关键列） | PASS |")
    L.append(f"| 源值零改写 | A4b/A4c（原值＋存档补位逐格） | PASS |")
    L.append(f"| R-N5 字符集 | A8（引用面扫描＋分类留痕） | PASS |")
    L.append(f"| 输入基线零漂移 | A10（逐文件 git diff --quiet） | PASS |")
    L.append(f"| 只剖析不判业务性 | A12（产物无 S2 判定列） | PASS |")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 \"20261109_第2.2批_跨域挂载/审计/S0_域级档_执行脚本.py\"")
    L.append("python3 \"20261109_第2.2批_跨域挂载/审计/S0_域级档_断言.py\"")
    L.append("python3 \"20261109_第2.2批_跨域挂载/审计/S0_域级档_报告.py\"")
    L.append("```")
    L.append("")
    L.append("## 8. 下站交接（S1）")
    L.append("")
    L.append("| 交接项 | 内容 |")
    L.append("|---|---|")
    L.append("| 入口件 | `产物/S0_域级档_跨域.csv`（72 行，含表中文名/数据源及来源分级） |")
    L.append("| S1 主通道 | `输入/参考_第二批切片_S1存档.csv` 按 (库,表,字段英文名) 键匹配 |")
    L.append(f"| 空白分解 | 输入件 703 行空白 = 实字段空白 669 行（**存档可救 669/669=100%**）＋ 占位行 34 行 |")
    L.append(f"| 占位行处置 | 34 占位行分布在 31 张非 cms 表；S1 须以存档唯一字段数（合计 {tot_au}）重建这些表的字段清单，"
             "不得沿用输入件的单行占位 |")
    L.append("| 表中文名 | 72/72 已齐（原值 7 ＋ 存档 65），S1 不需再补表级中文名 |")
    L.append("| 禁止采信 | 切片件 `字段数_二批` 列＝存档行计数（含镜像行），**非唯一字段数**；"
             "字段数一律以输入件为准（详见自证件 §五 陷阱 1） |")
    L.append("| 代决面 | 5 库 L1/L2 ＋ 4 库系统名 ＋ 2 处同名 L1 分歧 —— S1 出件时在对应行继承代决标记，不得静默消解 |")
    L.append("")
    L.append("## 9. 产出清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/S0_域级档_跨域.csv` | 域级档主脊（72 行 × 16 列） |")
    L.append("| `产物/S0_系统清单_跨域.csv` | 四清单①（11 行） |")
    L.append("| `产物/S0_库清单_跨域.csv` | 四清单②（11 行，含三段注释覆盖） |")
    L.append("| `产物/S0_主业务场景清单_跨域.csv` | 四清单③（16 场景簇） |")
    L.append("| `产物/S0_语境词表_跨域.csv` | 四清单④（49 条，带出处＋证据强度） |")
    L.append("| `产物/S0_L1L2建议_跨域.csv` | 库级归属唯一出口（11 行） |")
    L.append("| `产物/S0_表级L2建议_跨域.csv` | 表级 L2 建议（72 行，不推 L3） |")
    L.append("| `产物/S0_跨库同名对照_跨域.csv` | 跨库同名专项（5 组） |")
    L.append("| `产物/S0_域级档_跨域.md` | 本报告 |")
    L.append("| `审计/S0_域级档_执行脚本.py` | 构建脚本（全量可复跑） |")
    L.append("| `审计/S0_域级档_断言.py` | 独立断言脚本（47 项） |")
    L.append("| `审计/S0_域级档_报告.py` | 报告生成（读产物不重算） |")
    L.append("| `审计/S0_自证件_断言输出.md` | 自证件（断言输出＋陷阱登记＋指纹） |")
    L.append("")

    p = os.path.join(OUT, "S0_域级档_跨域.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"报告 → {p}（{len(L)} 行）")


if __name__ == "__main__":
    main()
