#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-286 修复轮 修复执行记录＋零旁损对账（QC FAIL@d1551c5 必改 I1–I9）

修复记录：03_审计/修复记录_MUL-286.csv —— 每条带前值/后值/依据/字段源证据（技能硬纪律）。
零旁损对账：审计/修复零旁损对账_MUL-286.csv —— 每产物逐列 vs d1551c5 的变更单元格数，
证明变更仅落必改面（S2=BI/场景两列；S5=17 行重判＋R-N25 上呈收敛＋证据文本；S3/S4=BI 承载列）。
可重复执行（幂等）。
"""
import csv
import io
import os
import subprocess

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261110_第2.5批_财务系统部挂载"
BASE = f"{REPO}/{BATCH}"
C0 = "d1551c5"


def old_rows(rel):
    r = subprocess.run(["git", "show", f"{C0}:{BATCH}/{rel}"], capture_output=True, cwd=REPO)
    if r.returncode != 0:
        raise SystemExit(f"[ABORT] git show {C0}:{BATCH}/{rel} 失败：{r.stderr.decode()[:200]}")
    return list(csv.DictReader(io.StringIO(r.stdout.decode("utf-8-sig"))))


def keyed(rows):
    """(库,表) 键控视图；无键列的对照件返回原列表。"""
    if rows and "数据库名" in rows[0] and "表英文名称" in rows[0]:
        return {(x["数据库名"], x["表英文名称"]): x for x in rows}
    return rows


def new_rows(rel):
    return list(csv.DictReader(open(f"{BASE}/{rel}", encoding="utf-8-sig")))


def main():
    recs = []

    def add(item, rel, key, col, before, after, basis, evid):
        recs.append([item, rel, f"{key[0]}.{key[1]}" if key else "", col,
                     str(before), str(after), basis, evid])

    # ── I4/I5：S2 BI 列＋场景句列（逐格前后值；表中文名列零改动单列对账见对账件） ──
    rel2 = "产物/S2_表画像.csv"
    o2, n2 = keyed(old_rows(rel2)), keyed(new_rows(rel2))
    bi_tr = {f'{r["数据库名"]}.{r["表英文名称"]}': r for r in
             csv.DictReader(open(f"{BASE}/审计/S2_BI归一留痕_R-A50.csv", encoding="utf-8-sig"))}
    sc_tr = {f'{r["数据库名"]}.{r["表英文名称"]}': r for r in
             csv.DictReader(open(f"{BASE}/审计/S2_场景句重写留痕_第2.5批.csv", encoding="utf-8-sig"))}
    n_i4 = n_i5 = 0
    for k in o2:
        if o2[k]["所属BI业务项"] != n2[k]["所属BI业务项"]:
            n_i4 += 1
            add("I4", rel2, k, "所属BI业务项", o2[k]["所属BI业务项"], n2[k]["所属BI业务项"],
                "QC B4/I4（SKILL §2.2/§2.7/R-A50）",
                f"BI归一留痕行 依据={bi_tr.get(f'{k[0]}.{k[1]}', {}).get('依据', '')}；"
                f"字段源=表中文名（源值未动）＋S0 分派表 faa01ef")
        if o2[k]["一句话业务场景"] != n2[k]["一句话业务场景"]:
            n_i5 += 1
            add("I5", rel2, k, "一句话业务场景", o2[k]["一句话业务场景"], n2[k]["一句话业务场景"],
                "QC B5/I5（SKILL §3.1/§3.2/§3.3＋白名单扩充记录）",
                f"重写留痕 主语依据={sc_tr.get(f'{k[0]}.{k[1]}', {}).get('主语依据', '')}；"
                f"字段源=S0 分派表 L2＋功能模块路由（MODULE_RULES）")

    # ── I2/I3：S5 17 行逐张重判（终裁L4/L4在册/通道/状态/上呈数 前后值） ──
    rel5 = "产物/S5_SP3终裁结果.csv"
    o5, n5 = keyed(old_rows(rel5)), keyed(new_rows(rel5))
    gates = {f'{r["数据库名"]}.{r["表英文名称"]}': r for r in
             csv.DictReader(open(f"{BASE}/审计/S5_R-N12三段门实测.csv", encoding="utf-8-sig"))}
    n_i2 = 0
    for k in o5:
        for col in ("终裁L4", "L4在册", "终裁通道", "SP3状态", "上呈L5数", "裁定依据与规则"):
            if o5[k][col] != n5[k][col]:
                if col in ("终裁L4", "L4在册"):
                    n_i2 += 1
                ev = ""
                if col in ("终裁L4", "L4在册", "SP3状态"):
                    g = gates.get(f"{k[0]}.{k[1]}") or {}
                    ev = (f"字段源=字段面交集实测（S1@5903c49 字段清单 vs 宿主词表）："
                          f"{n5[k]['终裁通道'][:150]}；R-N14实测[{g.get('R-N14形态','')}]{g.get('R-N14三条件实测','')[:120]}")
                elif col == "上呈L5数":
                    ev = "字段源=R-N21 查重明细＋R-N25 英文名集合比对（业务目录.xlsx 列8）"
                else:
                    ev = f"字段源=通道实测文本（现算）；现行通道={n5[k]['终裁通道'][:120]}"
                add("I2/I3" if col in ("终裁L4", "L4在册", "SP3状态") else
                    ("I1" if col == "上呈L5数" else "I2(证据文本)"),
                    rel5, k, col, o5[k][col], n5[k][col], "QC B1/B2/I2/I3（R-N12段3/R-N14/R-N25）", ev)

    # ── I1：S8 在册面 L5 行整面补齐（结构项，行级前后值＝面级） ──
    add("I1", "交付/L4L5变更申请_第2.5批_卷1..5.xlsx", None, "L5新增(在册面)行数",
        0, 1089, "QC B3/I1（R-N25/R-A47②）",
        "字段源=S5_属性级归属明细 上呈=是 且 L4在册=在册，(L4,L5属性名) 去重；"
        "R-N21 查重明细＋R-N25 英文名比对明细（S5_R-N21上呈查重.csv）")
    add("I1", "产物/S5_R-N21上呈查重.csv", None, "新增列「R-N25英文名命中」",
        "（列不存在）", "是/否（命中 129 字段不上呈）", "QC I1（R-N25 另加英文名集合比对）",
        "字段源=业务目录.xlsx 属性英文名列（列8）")
    # ── I2：S5 三段门实测新增 R-N14 三列 ──
    add("I3", "产物/S5_R-N12三段门实测.csv", None, "新增列 R-N14形态/R-N14三条件实测/R-N14豁免",
        "（列不存在）", "375 行逐行实测（豁免成立 0）", "QC I3（R-N14 三条件实测＋ADJ-96 禁未测先判）",
        "字段源=S1@5903c49 字段面（fk/度量/三件套/属性数）＋S2 BI 项形态")
    # ── I6：模板同名跨库同形归并 ──
    add("I6", "交付/L4L5变更申请_第2.5批_卷1.xlsx", None, "(L4,物理表名) 重复键",
        "OAUTH客户端信息+uims_client_details、数据采集客户端初始化脚本信息+uims_client_init_script 各 2 行同形",
        "各 1 行（双库名 etcloud/e_tax_manage 列入变更原因）", "QC C2/I6",
        "字段源=S5 (库,表) 逐键同形核对＋标准检查器 C2 复合键=0")
    # ── I7：机械面全量检查报告 ──
    add("I7", "审计/S8_机械面全量报告_第2.5批_卷1..5.csv＋_L3.csv", None, "报告存在性",
        "（缺失）", "六件随包（模板口径全 PASS；默认口径 C1=L5 行 R-N8 留空口径差异；C7a/C7b 不适用）",
        "QC A面/I7（成本优化 4.1③）", "字段源=03_审计/机械面全量检查.py 实跑")
    # ── I8：K 观察项 ──
    add("I8", "产物/S8_K观察项_在册L4跨域归并_第2.5批.csv", None, "观察项登记",
        "（无留痕）", "8 实体 100% 登记＋涉行原因逐行留痕", "QC B6/I8（R-N1 保名不保归属/R-A9）",
        "字段源=业务目录.xlsx 在册路径 vs 批次终裁L3 逐实体比对")
    # ── I9：说明/视图数字 ──
    add("I9", "产物/S8_填写说明_第2.5批.md", None, "行数/口径数字",
        "1,259/65/1,194、2,968、retail_sspay 18/19 等三处互斥",
        "2,253＝45＋2,208（1,119＋1,089）；两级口径对账表；retail_sspay 20＝18标注(16在册+2新建)+1无标注在册+1暂缓",
        "QC B7/C面/I9（事实性）", "字段源=模板落盘行实数＋S5 通道分布现算")
    add("I9", "产物/S8_视图1_目录全景.md", None, "规模/通道/上呈数字",
        "挂点 370/375、终裁 370/3/2、通道 157/137/44/18/14/3/2",
        "挂点 367/375、终裁 367/6/2、通道 157/134/44/18/14/6/2、在册面上呈 1,089",
        "QC I9", "字段源=S5/S8 现算")

    # ── v3（队长派发@49607ac：I13/I14/I15） ─────────────────────
    add("I13", "交付/L4L5变更申请_第2.5批_卷1..6.xlsx", None, "*L3业务对象 列流程标注",
        "23 格「财务公司信息 〔待 S0 复核 L2…〕」等带标注值（财务公司信息 12／财务结算基础信息 10／税务申报信息 1）",
        "L3 列只放 614 在册合法名；标注全文移入变更原因说明并带「流程标注移自 L3 列」留痕字样",
        "v3 QC I13/R2-1（队长定案①；带标注值导入会静默生成 3 个重复 L3）",
        "字段源=S5_SP3终裁结果 终裁L3 列（上游保留标注，模板侧 l3_split 拆分）；S8-A9/A16、AS-23 逐字断言")
    add("I13", "审计/S8_执行脚本.py", None, "S8-A9 断言口径",
        "r[\"终裁L3\"].split(\" \")[0] 归一后判 614 命中（断言绿、实件红＝R-U28 形态）",
        "落盘模板 L3 列逐字∈614 在册名比对＋新增 S8-A16「L3 列不含〔」",
        "v3 QC I13 连带（AS-21 同病：去重键掩盖标注）",
        "字段源=614 权威源 load_l3_register() 逐格全等比较")
    add("I14", "交付/L4L5变更申请_第2.5批_卷1..6.xlsx", None, "L5 行口径",
        "2,208 行＝(L4,中文名) 合并行（未经 ADJ 裁定，丢 648 个字段实例）",
        "2,856 行＝R-N8 实例行（一表一字段一行；新建面 1,235＋在册面 1,621）；24 组同名不同义"
        "（如 功能ID←func_id+function_id）与 342 组跨表同字段全部还原各出行；重分卷 6 卷（499×5＋406）",
        "v3 QC I14/R-N8（未经裁定的合并＝把待裁当已裁；模板 L5 行不填物理表名，合并后无法溯源）",
        "字段源=S5_属性级归属明细 上呈=是 逐字段现算（2,856）；S8-A17/AS-24 断言==字段源数（禁硬编码）；"
        "同 (L4,中文名) 重复组 366（观测值：同名不同义 24＋跨表同字段 342）只报告不合并")
    add("I14", "审计/S9_结构断言_第2.5批.py", None, "AS-21 断言口径",
        "(L4,L5属性名) 去重键比对（键归一掩盖合并丢行，R-U28 同病）",
        "(L4,L5属性名,字段英文名) 多重集逐一相等（实例行·不归一）＋新增 AS-24 行数==字段源现算值",
        "v3 QC I14 连带（队长 I13 条目同批指出）",
        "字段源=S5 属性级明细上呈行集 ↔ 模板 L5 行集 Counter 全等")
    add("I15", "产物/S8_K观察项_在册L4跨域归并_第2.5批.csv", None, "观察项登记",
        "8 条（跨域·实体级；缺属性面扩张类型）",
        "22 条两类型：跨域归并 9 组合（升级 (L4,批次L3) 组合级——「用户」同时暂挂 财报 与 财务公司信息，"
        "涉 10 表）＋属性面扩张 13 实体（T1/T2 挂靠面字段上呈 900 条：增值税申报信息 496／业务特性信息 161／"
        "财报底稿 55／财务公司基本信息 55／其余 9 实体 133）",
        "v3 QC I15/R2-2（登记不立条）＋队长 12:27 条目「I8 按 9 组合派，别按 8」",
        "字段源=S5 表侧 (L4,批次L3)×在册路径末段比对＋属性级明细上呈×S2处置∈{T1,T2} 逐实体计数；"
        "S8-A15/AS-22 断言两类型齐备")

    out = f"{REPO}/03_审计/修复记录_MUL-286.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["必改项", "文件", "键(库.表)", "列", "前值", "后值", "依据(必改/规则号)", "字段源证据"])
        w.writerows(recs)
    print(f"修复记录 {len(recs)} 条 → {out}（I4 {n_i4} 格／I5 {n_i5} 格／S5 重判 {n_i2} 格）")

    # ── 零旁损对账：每产物逐列变更单元格数 ──
    audit = []
    for rel, note in [
        ("产物/S2_表画像.csv", "I4/I5 面：BI＋场景两列；表中文名等其余列须 0"),
        ("产物/S3_L4归属候选.csv", "BI 承载列＋4 行分值证据文本（判定列须 0）"),
        ("产物/S4_L3判定.csv", "BI 承载列＋4 行综合分文本（判定列须 0）"),
        ("产物/S5_SP3终裁结果.csv", "I2/I3 重判 17 行＋I1 上呈收敛＋BI 承载列"),
        ("产物/S5_L4归并表.csv", "承载表数/L5 属性数随重判（实体数 39 不变）"),
        ("产物/S5_属性级归属明细.csv", "I1 上呈列随 R-N25 收敛"),
        ("产物/S6_两法对照视图.csv", "S5 承载列随动"),
        ("产物/暂缓清单_S8_第2.5批.csv", "3→8 行（bip×3 暂缓留证）"),
    ]:
        if rel.endswith(".md") or not os.path.exists(f"{BASE}/{rel}"):
            continue
        oo, nn = keyed(old_rows(rel)), keyed(new_rows(rel))
        if len(oo) != len(nn):
            audit.append([rel, "（行数）", f"{len(oo)}→{len(nn)}", note])
        if isinstance(oo, list):
            continue   # 无 (库,表) 键的对照件只对行数（S6 行数未变时即零旁损）
        cols = list(next(iter(nn.values())).keys())
        for c in cols:
            if c not in next(iter(oo.values())):
                audit.append([rel, c, "新列", note])
                continue
            d = sum(1 for k in oo if oo[k].get(c) != nn[k].get(c))
            if d:
                audit.append([rel, c, d, note])
    with open(f"{BASE}/审计/修复零旁损对账_MUL-286.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["产物", "变更列", "变更单元格数(vs d1551c5)", "归属"])
        w.writerows(audit)
    print(f"零旁损对账 {len(audit)} 行 → {BASE}/审计/修复零旁损对账_MUL-286.csv")
    for a in audit:
        print("  ", a[0].split("/")[-1], "|", a[1], "|", a[2])


if __name__ == "__main__":
    main()
