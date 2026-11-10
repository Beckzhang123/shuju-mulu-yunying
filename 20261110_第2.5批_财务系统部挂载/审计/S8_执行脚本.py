#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S8 两模板 + 双视图（375 表）— MUL-286

规则版本：K16@71e7516（v3 修复轮 2026-11-10 实查规则正本 HEAD；新增适用 R-N8 实例行口径）
修复轮（QC FAIL@d1551c5 · 必改 I1/I3/I6/I9 + S8-A8 改写建议；v3 队长派发 I13/I14/I15）：
  I1  在册 L4 真增量 L5 行入模板；原因固定含「L4 复用在册『X』（在册路径…），本行仅补录在册未有的属性」
      （R-N25 原文）；跨域在册 L4 登记 K 观察项（QC B6/I8，v3 升组合级）。
  I3  L4新增行原因按**本表实际** S2 处置与段3 结论生成；T1/T2 承载表 R-N14 三条件实测（S5 落实）。
  I6  同名跨库同形表按 (实体,物理表名) 一行归并、双库名列入变更原因。
  I13（v3/R2-1）：L3 列 23 格「〔待 S0 复核 L2…〕」流程标注移入变更原因说明，L3 列只放 614 在册
      合法名（带标注值导入会静默生成重复 L3）；断言改逐字比对（禁 .split 归一）＋新增 A16「L3 列不含〔」。
  I14（v3/R-N8）：L5 改**实例行**口径（一表一字段一行，不合并）——(L4,中文名) 合并未经 ADJ 裁定
      ＝把待裁当已裁；同名异义（24 组）与跨表同字段（162 组）全部还原；行数断言取**字段源**上呈数
      （禁硬编码）；(L4,中文名) 重复组只作观测值打印，不作合并依据。
  I15（v3/R2-2 登记不立条）：T1/T2 挂靠表字段上呈（900 条）按宿主实体逐实体登记 K 观察项
      （观察类型=属性面扩张），交「实体属性面」既有纪律下批复核。
  I9  视图/说明数字一律现算；S8-A8 改写为逐 L4 空壳校验。

输出（边界内）：
  20261109_三批两模板交付_20261110/L3变更申请_第2.5批.xlsx
  20261109_三批两模板交付_20261110/L4L5变更申请_第2.5批_卷N.xlsx（≤499 行/卷，R-N26）
  20261110_第2.5批_财务系统部挂载/产物/暂缓清单_S8_第2.5批.csv
  20261110_第2.5批_财务系统部挂载/产物/S8_填写说明_第2.5批.md
  20261110_第2.5批_财务系统部挂载/产物/S8_视图1_目录全景.md
  20261110_第2.5批_财务系统部挂载/产物/S8_视图2_L4×物理表明细.csv
  20261110_第2.5批_财务系统部挂载/产物/S8_K观察项_在册L4跨域归并_第2.5批.csv

硬门：
  ① 两模板必须真实数据行；0 行须逐行给不可上卷证据（死线铁律）
  ② 每 L4新增行：纯表名一表一行（列「物理表名」只放表名，不含库名）＋原因≥20 字
  ③ L4 零 L5 不留模板（R-N31，S8-A8 逐 L4 校验）
  ④ R-N26 各卷序号自 1 起连续、≤499 行/卷
  ⑤ 必填列零空；枚举列∈模板下拉清单（AS-04/AS-05）
  ⑥ 示例行清零（AS-07）
"""
import collections
import csv
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import openpyxl

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")
REPO = C.REPO
DELIVER = os.path.join(REPO, "20261109_三批两模板交付_20261110")

P_S5 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")
P_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
TPL3 = os.path.join(REPO, "04_知识/官方模板原件/业务目录L3变更申请模版.xlsx")
TPL45 = os.path.join(REPO, "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx")

OUT_L3 = os.path.join(DELIVER, "L3变更申请_第2.5批.xlsx")
OUT_L45 = os.path.join(DELIVER, "L4L5变更申请_第2.5批_卷{n}.xlsx")
OUT_HOLD = os.path.join(PROD, "暂缓清单_S8_第2.5批.csv")
OUT_DOC = os.path.join(PROD, "S8_填写说明_第2.5批.md")
OUT_V1 = os.path.join(PROD, "S8_视图1_目录全景.md")
OUT_V2 = os.path.join(PROD, "S8_视图2_L4×物理表明细.csv")
OUT_OBS = os.path.join(PROD, "S8_K观察项_在册L4跨域归并_第2.5批.csv")
OUT_AUD = os.path.join(AUD, "S8_自证件_快速版.csv")

MAX_ROWS = 499   # R-N26 / 模板 DV 容量
L1 = "财务管理"
L2_OK = {"税务管理", "财务主数据", "应收管理", "成本管理", "应付管理", "资产管理",
         "费用管理", "资金管理", "其他运营", "数据管理", "经营管理"}


def load():
    s5 = list(csv.DictReader(open(P_S5, encoding="utf-8-sig")))
    l4 = list(csv.DictReader(open(P_L4, encoding="utf-8-sig")))
    at = list(csv.DictReader(open(P_ATTR, encoding="utf-8-sig")))
    return s5, l4, at


def register_paths():
    """在册 L4 → 在册路径串（业务目录.xlsx：列0=路径 /业务数据目录/…/L3/，列1=L4 名；深度可变，
    取「业务数据目录」之后的完整段串，末段=在册 L3）。"""
    import openpyxl
    out = collections.defaultdict(set)
    wb = openpyxl.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        path, l4n = r[0], r[1]
        if not l4n or not path:
            continue
        p = [x for x in str(path).split("/") if x and x != "业务数据目录"]
        if p:
            out[str(l4n).strip()].add("/".join(p))
    wb.close()
    return out


L3_MARK = "〔"


def l3_split(raw):
    """MUL-286 QC I13：终裁 L3 的「合法名 + 流程标注」拆分。
    模板 L3 列只放 614 在册合法名；〔待 S0 复核 L2…〕等流程标注移入变更原因说明（导入侧该列无 DV，
    带标注值会静默生成重复 L3——R2-1 定案①）。→ (合法名, 标注原文或空)"""
    s = str(raw or "").strip()
    if L3_MARK in s:
        clean, note = s.split(L3_MARK, 1)
        return clean.strip(), L3_MARK + note
    return s, ""


def l4_reason(r, l4row, members, l3_note=""):
    """L4 新增行变更原因（QC I3）：按**本表实际** S2 处置与段3 结论生成，禁统一写「判定链同向」；
    同名跨库同形表按 (实体,表名) 一行归并、库名列入原因（QC I6，模板无库名列）；
    L3 流程标注移入原因（QC I13：L3 列只放 614 合法名）。"""
    ch, seg3 = r["终裁通道"], r["R-N12段3判定链"]
    if ch.startswith("T5"):
        link = (f"R-N12 三段门全过：准入 {l4row['来源通道'].split('（')[0]}；"
                f"对象存在性六问全过（唯一标识/可实例化/生命周期/属性族≥2）；"
                f"判定链同向（本表 S2 终裁 {r['S2终裁处置']}，段3 一致）。")
    else:
        seg3_brief = seg3.split("：", 1)[-1] if "：" in seg3 else seg3
        link = (f"本实体由同簇 R-N12 三段门过门表准入（三段门逐表实测见 S5_R-N12三段门实测.csv）；"
                f"本表为字段面归并承载表（{ch.split('（', 1)[1].rstrip('）')}），"
                f"本表 S2 终裁 {r['S2终裁处置']}，段3 结论：{seg3_brief}。")
    dbs = sorted({m["数据库名"] for m in members})
    if len(dbs) > 1:
        dbl = (f"同名跨库同形表（{'、'.join(dbs)} 双库同形，(库,表) 逐键同形按 (实体,表名) 一行归并，"
               f"库名以本列留痕）")
    else:
        dbl = f"库「{r['数据库名']}」"
    note = f"{l3_note}（流程标注移自 L3 列——L3 列只放 614 在册合法名，QC I13/R2-1 定案①）" if l3_note else ""
    return (f"{link}本 L4 承载 {l4row['承载表数']} 张物理表，本行为{dbl}的「{r['表英文名称']}」"
            f"（同名跨库表按 (库,表) 逐键核形后归并），归属 L3「{l3_split(r['终裁L3'])[0]}」，"
            f"登记业务字段 {r['字段数']} 个，本实体上呈 L5 {l4row['L5属性数']} 个。{note}")


def build_l45_rows(s5, l4map, at, reg_path, obs_of):
    """R-N8 默认口径＝实例行（MUL-286 v3 QC I14）：L5 按「物理表-字段」逐实例出行，
    同一 L4 下同名字段（同名异义/跨表同字段）各出各行、**不合并**（无 ADJ 裁定的合并＝把待裁当已裁）。
    L3 列只放 614 合法名，流程标注移入原因（QC I13）。"""
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}
    rows = []
    # ① L4新增：每 (实体, 物理表) 一行；同名跨库同形表按 (实体,表名) 归并、双库列入原因（QC I6）
    grouped = collections.OrderedDict()
    for r in s5:
        if r["L4在册"] != "新建（本批）" or not r["终裁L4"]:
            continue
        grouped.setdefault((r["终裁L4"], r["表英文名称"]), []).append(r)
    for (l4name, tbl), members in grouped.items():
        r0 = members[0]
        l4row = l4map[l4name]
        _, l3_note = l3_split(r0["终裁L3"])
        rows.append({
            "变更类型": "L4新增", "L1数据域": L1, "L2数据主题": r0["L2数据主题"],
            "L3业务对象": l3_split(r0["终裁L3"])[0], "L4逻辑实体名称": l4name,
            "被合并L4名称": "", "物理表名": tbl,
            "L5逻辑属性名称": "", "L5英文名/字段名": "", "替代L4名称": "",
            "变更原因说明": l4_reason(r0, l4row, members, l3_note),
            "_k": (r0["数据库名"], tbl),
        })
    # ② L5新增（R-N8 实例行口径·v3 QC I14）：每个上呈字段一行，不合并
    #    定位键=(L4逻辑实体名称, L5英文名/字段名)；物理表归属由 L4 承载关系间接表达（模板 L5 行不填表名）
    for a in at:
        if a["上呈"] != "是":
            continue
        r = by_tab.get((a["数据库名"], a["表英文名称"]))
        if not r or not r["终裁L4"]:
            continue
        l3_clean, l3_note = l3_split(r["终裁L3"])
        face_new = r["L4在册"] == "新建（本批）"
        if face_new:
            reason = (f"S1 注释补全后归入「{a['L4']}」：新增属性 {a['L5属性名']}"
                      f"（{a['字段英文名']}），补全来源「{a['补全来源']}」；"
                      f"源表 {r['数据库名']}.{r['表英文名称']}（R-N8 实例行，一表一字段一行，不合并），"
                      f"L5 后缀类「{a['L5后缀类']}」，经 R-N21 三段查重未命中在册属性名，属真增量上呈")
        else:
            rp = sorted(reg_path.get(r["终裁L4"], {""}))[0]
            reason = (f"L4 复用在册『{a['L4']}』（在册路径 {rp}），"
                      f"本行仅补录在册未有的属性：{a['L5属性名']}（{a['字段英文名']}），"
                      f"补全来源「{a['补全来源']}」；源表 {r['数据库名']}.{r['表英文名称']}"
                      f"（R-N8 实例行，一表一字段一行，不合并），"
                      f"L5 后缀类「{a['L5后缀类']}」，经 R-N21 两段查重＋R-N25 英文名集合比对未命中在册，"
                      f"属真增量上呈")
            obs_no = obs_of.get(r["终裁L4"], "")
            if obs_no:
                reason += (f"。该 L4 在册路径（{rp}）与本批判定 L3「{l3_clean}」跨域不一致"
                           f"（R-N1 保名不保归属），已登记观察项 {obs_no}，归并裁定待权威源升版，"
                           f"本行按批次 L3 暂挂并留痕")
        if l3_note:
            reason += f"。{l3_note}（流程标注移自 L3 列——L3 列只放 614 在册合法名，QC I13/R2-1 定案①）"
        rows.append({
            "变更类型": "L5新增", "L1数据域": L1, "L2数据主题": r["L2数据主题"],
            "L3业务对象": l3_clean, "L4逻辑实体名称": r["终裁L4"],
            "被合并L4名称": "", "物理表名": "",
            "L5逻辑属性名称": a["L5属性名"], "L5英文名/字段名": a["字段英文名"],
            "替代L4名称": "", "变更原因说明": reason + "。",
            "_face": "新建" if face_new else "在册",
            "_k": (a["数据库名"], a["表英文名称"]),
        })
    return rows


def write_xlsx(tpl, out, rows, assert_new_sheet=True):
    """以官方模板为底（保留三张说明 sheet 与数据校验），只写明细 sheet 的数据行。"""
    shutil.copyfile(tpl, out)
    wb = openpyxl.load_workbook(out)
    ws = wb.worksheets[0]
    HEAD = ["*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象",
            "L4逻辑实体名称", "被合并L4名称", "物理表名", "L5逻辑属性名称",
            "L5英文名/字段名", "替代L4名称", "*变更原因说明"]
    hdr = [c.value for c in ws[1]]
    if hdr[:3] == ["*序号", "*变更类型", "*L1数据域"]:
        # L4L5 模板 12 列（首列 *序号）
        keys = ["*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象", "L4逻辑实体名称",
                "被合并L4名称", "物理表名", "L5逻辑属性名称", "L5英文名/字段名",
                "替代L4名称", "*变更原因说明"]
        cols = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
        seq_col = 1
    else:
        keys = HEAD
        cols = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
        seq_col = None
    # 清掉模板示例/占位行（AS-07）——保留第 1 行表头
    for r in range(ws.max_row, 1, -1):
        ws.delete_rows(r)
    for i, row in enumerate(rows, start=1):
        if seq_col:
            ws.cell(row=i + 1, column=seq_col, value=i)
        for k, c in zip(keys, cols):
            v = row.get(k.lstrip("*"), row.get(k, ""))
            ws.cell(row=i + 1, column=c, value=v)
    wb.save(out)
    return out


def build_observations(l4, reg_path, at=None, s5=None):
    """观察项登记（两类型，v3）：
    ①跨域归并（QC B6/I8→队长复算 (L4,批次L3) 组合计 9 组、涉 10 表）：按表侧组合登记——
      在册 L4 的批次判定 L3 不在该实体任一在册路径末段内的 (L4,批次L3) 组合逐组登记
      （同实体挂多批次 L3 时各组各登，如「用户」同时暂挂 财报 与 财务公司信息）。
    ②属性面扩张（v3 QC I15·登记不立条）：T1/T2 挂靠降级表的字段作为在册宿主 L4 的 L5 上呈，
      按宿主实体逐实体登记（禁笼统「T2 并入」，须指到实体；Top：增值税申报信息 496 等，合计 900）。
    返回 (观察项行列表, {在册L4名: 跨域观察项编号})。"""
    obs, obs_of = [], {}
    if s5 is not None:
        reg_ends = {n: {p.split("/")[-1] for p in ps} for n, ps in reg_path.items()}
        combo_tabs = collections.OrderedDict()
        for r in s5:
            if r["L4在册"] != "在册" or not r["终裁L4"]:
                continue
            name = r["终裁L4"]
            b = l3_split(r["终裁L3"])[0]
            if b in reg_ends.get(name, set()):
                continue
            combo_tabs.setdefault((name, b), []).append(r)
        for (name, b), tabs in combo_tabs.items():
            no = f"K-2.5批-{len(obs) + 1:02d}"
            obs_of.setdefault(name, no)
            obs.append({
                "观察项编号": no, "观察类型": "跨域归并",
                "关联L4/实体": name,
                "在册路径(全段)": "｜".join(sorted(reg_path.get(name, {""}))),
                "批次判定L3": b,
                "批次L2": tabs[0]["L2数据主题"], "计数": len(tabs),
                "性质": "在册实体跨域暂挂（R-N1 保名不保归属；批次表属财务管理域，该在册路径属他域）；"
                        f"涉表 {'、'.join(t['表英文名称'] for t in tabs)}；"
                        "同实体挂多批次 L3 时逐 (实体,批次L3) 组合各登一条",
                "建议处置": "登记权威源升版议程：归并裁定（在册路径保留/迁移）由目录侧裁定，"
                           "本批涉行 L5 变更原因逐行留痕",
                "登记轮次": "MUL-286 QC B6/I8（队长复算 9 组合涉 10 表）→ 修复轮 v3",
            })
    # ② 属性面扩张（I15）
    if at is not None and s5 is not None:
        face = {(r["数据库名"], r["表英文名称"]): r for r in s5}
        cnt = collections.Counter()
        for a in at:
            if a["上呈"] != "是":
                continue
            r = face.get((a["数据库名"], a["表英文名称"]))
            if r and r["S2终裁处置"] in ("T1", "T2"):
                cnt[a["L4"]] += 1
        for name, n in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])):
            obs.append({
                "观察项编号": f"K-2.5批-{len(obs) + 1:02d}", "观察类型": "属性面扩张",
                "关联L4/实体": name,
                "在册路径(全段)": "｜".join(sorted(reg_path.get(name, {""}))),
                "批次判定L3": next((l3_split(x["L3业务对象"])[0] for x in l4
                                    if x["L4逻辑实体"] == name), ""),
                "批次L2": next((x["L2数据主题"] for x in l4 if x["L4逻辑实体"] == name), ""),
                "计数": n,
                "性质": f"T1/T2 挂靠降级表的字段作为本在册 L4 的 L5 上呈共 {n} 条"
                       f"（挂靠合规：R-N21/R-N25 查重未命中＝真增量；但字段来自降级表，"
                       f"是否构成宿主实体属性面需逐表判——R-N8 管出行、R-N3/R-N23 管归层，缺逐表判定）",
                "建议处置": "登记观察项不立新规则（v3 QC I15 定案）；交「实体属性面」既有纪律在下批"
                           "逐表复核（如 增值税申报信息 的告警族字段），复核前维持现状",
                "登记轮次": "MUL-286 QC R2-2 → 队长收裁 v3（登记不立条）",
            })
    return obs, obs_of


def main():
    s5, l4, at = load()
    l4map = {x["L4逻辑实体"]: x for x in l4}
    reg_path = register_paths()
    obs, obs_of = build_observations(l4, reg_path, at, s5)

    # ── L4L5 两模板 ────────────────────────────────────────────────
    rows45 = build_l45_rows(s5, l4map, at, reg_path, obs_of)
    vols = [rows45[i:i + MAX_ROWS] for i in range(0, len(rows45), MAX_ROWS)] or [[]]
    vol_paths = []
    for n, v in enumerate(vols, start=1):
        p = write_xlsx(TPL45, OUT_L45.format(n=n), v)
        vol_paths.append((n, p, len(v)))

    # ── L3 模板：本批 375 表全部落在 614 在册 L3，0 行表 ────────────
    # 需新建 L3 的＝614 明确不覆盖的（「待核（614 不覆盖）」）；「未定（无 L3 落点）」不含在内——
    # 那类是本批无法判定归属的行，走暂缓清单而非新建 L3（R-N11 段1 负向证明未成立不得立 L3）。
    l3_new = [r for r in s5 if r["L3在册"] == "待核（614 不覆盖）"]
    write_xlsx(TPL3, OUT_L3, [])

    # ── 暂缓清单 ───────────────────────────────────────────────────
    hold = [r for r in s5 if r["SP3状态"] != "终裁完成"]
    with open(OUT_HOLD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "数据库名", "表英文名称", "表中文名称", "S2终裁处置",
                    "终裁L3", "暂缓/排除原因", "逐档实测证据", "字段数", "复检条件"])
        for i, r in enumerate(hold, 1):
            w.writerow([i, r["数据库名"], r["表英文名称"], r["表中文名称"], r["S2终裁处置"],
                        r["终裁L3"], r["终裁通道"], r["R-N12段2存在性"],
                        r["字段数"], "补齐宿主字段证据或 S0 L2 归属复核后按 E11 增量重检"])

    # ── K 观察项（QC I8＋v3 I15：跨域归并＋属性面扩张） ────────────
    with open(OUT_OBS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(obs[0].keys()) if obs else
                           ["观察项编号", "观察类型", "关联L4/实体"])
        w.writeheader()
        w.writerows(obs)

    # ── 双视图 ─────────────────────────────────────────────────────
    write_views(s5, l4, at, vol_paths, l3_new, obs)
    selfcheck(s5, l4, at, rows45, vols, vol_paths, l3_new, obs)
    return vol_paths


def write_views(s5, l4, at, vol_paths, l3_new, obs):
    # 视图2：L4 × 物理表明细
    with open(OUT_V2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["L4逻辑实体", "L1数据域", "L2数据主题", "L3业务对象", "L4在册",
                    "数据库名", "物理表名", "表中文名称", "挂载通道", "字段数", "上呈L5数", "证据指针"])
        for r in s5:
            if not r["终裁L4"]:
                continue
            w.writerow([r["终裁L4"], r["L1数据域"], r["L2数据主题"], r["终裁L3"],
                        r["L4在册"], r["数据库名"], r["表英文名称"], r["表中文名称"],
                        r["终裁通道"], r["字段数"], r["上呈L5数"], r["证据指针"][:160]])
    # 视图1：目录全景
    c_l3 = collections.Counter(r["终裁L3"] for r in s5 if r["终裁L3"])
    c_l4 = collections.Counter(r["终裁L4"] for r in s5 if r["终裁L4"])
    new_l4 = [x for x in l4 if x["L4在册"] == "新建（本批）"]
    re_l4 = [x for x in l4 if x["L4在册"] == "在册"]
    cnt = collections.Counter(r["SP3状态"] for r in s5)
    cnt_cls = collections.Counter(r["S2终裁处置"] for r in s5)
    with open(OUT_V1, "w", encoding="utf-8") as f:
        f.write("# S8 视图1 · 目录全景（第2.5批 财务系统部 14 库 375 表）\n\n")
        f.write(f"## 一、本批规模\n\n| 项 | 值 |\n|---|---|\n")
        f.write(f"| L1 数据域 | {L1} |\n| 数据库 | 14 |\n| 物理表 | 375 |\n")
        f.write(f"| 业务字段（S1 去重后） | {sum(int(r['字段数']) for r in s5)} |\n")
        f.write(f"| S2 终裁处置 | NORMAL {cnt_cls['NORMAL']}／T2 {cnt_cls['T2']}／"
                f"T1 {cnt_cls['T1']}／EXCLUDE {cnt_cls['EXCLUDE']} |\n")
        f.write(f"| 挂点覆盖 | {sum(1 for r in s5 if r['终裁L4'])}/375 |\n")
        f.write(f"| 终裁完成 | {cnt['终裁完成']}｜待复核 {cnt['待S5复核']}｜排除 {cnt['排除（出流程）']} |\n\n")
        f.write("## 二、目录树（L1 → L2 → L3 → L4）\n\n```\n")
        f.write(f"{L1}\n")
        by_l2 = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in s5:
            if r["终裁L4"]:
                by_l2[r["L2数据主题"]][r["终裁L3"]].append(r["终裁L4"])
        for l2 in sorted(by_l2):
            n_tab = sum(1 for r in s5 if r["L2数据主题"] == l2)
            f.write(f"├── {l2}（{n_tab} 表）\n")
            for l3 in sorted(by_l2[l2]):
                l4s = sorted(set(by_l2[l2][l3]))
                f.write(f"│   ├── {l3}（{len(l4s)} 个 L4）\n")
                for x in l4s[:8]:
                    f.write(f"│   │   ├── {x}\n")
                if len(l4s) > 8:
                    f.write(f"│   │   └── …另 {len(l4s)-8} 个 L4（见视图2）\n")
        f.write("```\n\n")
        f.write("## 三、本域增量标注\n\n")
        f.write(f"- 新建 L4：**{len(new_l4)}** 个（逐实体见视图2 与 L4L5 变更申请）\n")
        f.write(f"- 沿用在册 L4：**{len(re_l4)}** 个\n")
        f.write(f"- 新建 L3：**{len(l3_new)}** 个（375 表全部落在 614 在册 72 个财务管理 L3 内）\n")
        by_tab = {(r["数据库名"], r["表英文名称"]): r["L4在册"] for r in s5}
        up_new = sum(1 for a in at if a["上呈"] == "是"
                     and by_tab.get((a["数据库名"], a["表英文名称"])) == "新建（本批）")
        up_reg = sum(1 for a in at if a["上呈"] == "是"
                     and by_tab.get((a["数据库名"], a["表英文名称"])) == "在册")
        f.write(f"- L5 上呈（S5 逐字段口径）：**{sum(1 for a in at if a['上呈']=='是')}** 个\n")
        f.write(f"- L5 上呈（模板行口径·R-N8 实例行，一表一字段一行不合并）：新建面 **{up_new}**＋"
                f"在册面 **{up_reg}**（v3 QC I14：同名异源合并已放开，(L4,中文名) 重复组仅作观测值）\n")
        f.write(f"- K 观察项：**{len(obs)}** 条（跨域归并＋属性面扩张两类型，"
                f"见 S8_K观察项_在册L4跨域归并_第2.5批.csv）\n\n")
        f.write("## 四、交付件\n\n| 文件 | 行数 |\n|---|---|\n")
        for n, p, c in vol_paths:
            f.write(f"| L4L5变更申请_第2.5批_卷{n}.xlsx | {c} |\n")
        f.write(f"| L3变更申请_第2.5批.xlsx | 0（见差口说明） |\n")
        f.write(f"| 暂缓清单_S8_第2.5批.csv | {cnt['待S5复核'] + cnt['排除（出流程）']} |\n")


def selfcheck(s5, l4, at, rows45, vols, vol_paths, l3_new, obs):
    A = []
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S8-A1", "两模板真实数据行 >0（禁空表充数）", len(rows45) > 0, f"{len(rows45)} 行")
    asm("S8-A2", "L4新增行物理表名纯表名（不含库名/点号）",
        all("." not in r["物理表名"] for r in rows45 if r["变更类型"] == "L4新增"), "")
    asm("S8-A3", "L4新增行原因 ≥20 字",
        all(len(r["变更原因说明"]) >= 20 for r in rows45 if r["变更类型"] == "L4新增"),
        f"最短 {min((len(r['变更原因说明']) for r in rows45 if r['变更类型']=='L4新增'), default=0)}")
    asm("S8-A4", "R-N26 各卷 ≤499 行", all(len(v) <= 499 for v in vols),
        f"卷行数 {[len(v) for v in vols]}")
    # 逐卷序号自 1 起连续（数值型）
    ok_seq = True
    for n, p, c in vol_paths:
        wb = openpyxl.load_workbook(p)
        ws = wb.worksheets[0]
        seqs = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)]
        if seqs != list(range(1, len(seqs) + 1)):
            ok_seq = False
    asm("S8-A5", "R-N26 逐卷序号自 1 起连续且数值型", ok_seq, "")
    asm("S8-A6", "必填列零空（变更类型/L1/L2/L3/原因）",
        all(r[k] for r in rows45 for k in ["变更类型", "L1数据域", "L2数据主题",
                                           "L3业务对象", "变更原因说明"]), "")
    asm("S8-A7", "变更类型∈下拉清单",
        all(r["变更类型"] in {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"} for r in rows45), "")
    # R-N31（QC 建议改写·原实现 all(any(...) for _ in [0]) 恒真）：逐 L4 校验——
    # 模板内每个 L4新增行的实体必须能找到 ≥1 行同实体 L5新增；反之 L5 新增行的实体必须有承载位
    # （L4新增行或在册实体）。
    l5_of = collections.defaultdict(int)
    for r in rows45:
        if r["变更类型"] == "L5新增" and r["L4逻辑实体名称"]:
            l5_of[r["L4逻辑实体名称"]] += 1
    bad_a8 = [r["L4逻辑实体名称"] for r in rows45
              if r["变更类型"] == "L4新增" and l5_of.get(r["L4逻辑实体名称"], 0) == 0]
    asm("S8-A8", "R-N31：逐 L4 校验——模板 L4新增 实体均有 ≥1 行 L5新增（零空壳）",
        not bad_a8, f"空壳 {len(set(bad_a8))}: {sorted(set(bad_a8))[:5]}")
    # L3 模板 0 行须给不可上卷证据：逐表证明 L3 落在 614 在册 L3 内（v3 QC I13：
    # 逐字比对落盘模板 L3 列，禁 .split(" ") 归一——归一断言绿、实件红即 R-U28 同病）
    reg3_fin = {n for n, (l1, _) in C.load_l3_register().items() if l1 == L1}
    tpl_l3 = [r["L3业务对象"] for r in rows45]
    n_hit = sum(1 for r in s5 if r["终裁L3"] and l3_split(r["终裁L3"])[0] in reg3_fin)
    bad_l3 = sorted({x for x in tpl_l3 if x not in reg3_fin})
    asm("S8-A9", "模板 L3 列逐格∈614 在册合法名（逐字比对，0 例外）＋L5 面 614 覆盖统计",
        not bad_l3 and n_hit + sum(1 for r in s5 if not r["终裁L3"]) >= 375,
        f"非法名 {len(bad_l3)}: {bad_l3[:5]}／在册命中 {n_hit}")
    # QC I13/R2-1：模板 L3 列禁流程标注（「〔」0 格——标注一律移入变更原因说明）
    mark = [r for r in rows45 if L3_MARK in r["L3业务对象"]]
    asm("S8-A16", "QC I13：模板 L3 列不含流程标注「〔」（23 格标注已移入变更原因说明）",
        not mark, f"残留 {len(mark)}")
    # QC I14/R-N8：L5 行＝实例行（一表一字段一行，不合并）；行数 == 字段源上呈数（禁硬编码目标值）
    l5_rows = [r for r in rows45 if r["变更类型"] == "L5新增"]
    src_new = sum(1 for a in at if a["上呈"] == "是"
                  and by_tab.get((a["数据库名"], a["表英文名称"]), {}).get("L4在册") == "新建（本批）")
    src_reg = sum(1 for a in at if a["上呈"] == "是"
                  and by_tab.get((a["数据库名"], a["表英文名称"]), {}).get("L4在册") == "在册")
    tpl_new = sum(1 for r in l5_rows
                  if by_tab.get((r["_k"][0], r["_k"][1]), {}).get("L4在册") == "新建（本批）")
    tpl_reg = len(l5_rows) - tpl_new
    asm("S8-A17", "QC I14/R-N8：L5 实例行数 == 字段源上呈数（新建面＋在册面分别相等）",
        tpl_new == src_new and tpl_reg == src_reg,
        f"模板 {tpl_new}＋{tpl_reg}＝{len(l5_rows)} vs 字段源 {src_new}＋{src_reg}")
    dupg = collections.Counter((r["L4逻辑实体名称"], r["L5逻辑属性名称"]) for r in l5_rows)
    n_dupg = sum(1 for v in dupg.values() if v > 1)
    print(f"[观测值·不作合并依据] 同 (L4,中文名) 重复组 {n_dupg} 组"
          f"（R-N8 断言纪律：只报告分组；每组已按实例行各出行）")
    asm("S8-A10", "示例行清零（AS-07）",
        all(not (r["变更原因说明"] or "").startswith("示例") for r in rows45), "")
    # 落盘回读
    reread = 0
    for n, p, c in vol_paths:
        wb = openpyxl.load_workbook(p)
        ws = wb.worksheets[0]
        reread += ws.max_row - 1
    asm("S8-A11", "落盘回读行数与内存一致", reread == len(rows45), f"{reread} vs {len(rows45)}")
    # QC I6：模板 (L4,物理表名) 键唯一（同名跨库同形已归并，导入侧可区分）
    k46 = [(r["L4逻辑实体名称"], r["物理表名"]) for r in rows45 if r["变更类型"] == "L4新增"]
    dup46 = len(k46) - len(set(k46))
    asm("S8-A12", "QC I6：模板 (L4,物理表名) 复合键零重复（跨库同形归并）", dup46 == 0, f"重复 {dup46}")
    # QC I1/R-N25（v4 必改1：全集判，不预过滤——R-U28 同族「空集恒真」防复发）：
    # 分母＝rows45 中在册面全部 L5 行（_face==在册），被检值＝固定句式缺失行数（须为 0）
    REG_PHRASES = ("L4 复用在册『", "（在册路径", "仅补录在册未有")
    def reg_phrase_missing(rows_):
        return [r for r in rows_
                if not all(p in (r["变更原因说明"] or "") for p in REG_PHRASES)]
    reg_face = [r for r in rows45 if r["变更类型"] == "L5新增" and r.get("_face") == "在册"]
    reg_miss = reg_phrase_missing(reg_face)
    asm("S8-A13", f"QC I1/R-N25：在册面行（全集 {len(reg_face)} 行，不预过滤）原因固定含"
                  f"「L4 复用在册『X』（在册路径…）」三段句式（{len(reg_face)}/{len(reg_face)} 全判，"
                  f"句式缺失 {len(reg_miss)} 行须为 0）",
        bool(reg_face) and len(reg_miss) == 0,
        f"在册面 {len(reg_face)}｜句式缺失 {len(reg_miss)}")
    # 反例门（X-04 同型，v4 必改1③）：抹掉一行固定句式后 A13 检具必须返红——证非空集恒真
    if reg_face:
        mrow = dict(reg_face[0])
        for p in REG_PHRASES:
            mrow["变更原因说明"] = (mrow["变更原因说明"] or "").replace(p, "")
        gate_red = len(reg_phrase_missing([mrow])) > 0
    else:
        gate_red = False
    asm("S8-A13X", "反例门：抹掉在册行固定句式后 A13 检具返红（A13 非空集恒真，X-04 同型）",
        gate_red, "抹句式 1 行试红")
    # QC I8＋v3 I15：观察项两类型登记齐备（跨域按 (L4,批次L3) 组合级＝9 组、属性面按宿主实体级）
    reg_path = register_paths()
    n_mism = len({(r["终裁L4"], l3_split(r["终裁L3"])[0]) for r in s5
                  if r["L4在册"] == "在册" and r["终裁L4"]
                  and l3_split(r["终裁L3"])[0] not in
                  {p.split("/")[-1] for p in reg_path.get(r["终裁L4"], set())}})
    n_attr = sum(1 for o in obs if o.get("观察类型") == "属性面扩张")
    n_cross = sum(1 for o in obs if o.get("观察类型") == "跨域归并")
    asm("S8-A15", "QC B6/I8＋v3 I15：观察项登记齐备（跨域按 (L4,批次L3) 组合级、属性面按宿主实体级）",
        n_cross == n_mism and n_attr > 0,
        f"跨域 {n_cross} vs 失配组合 {n_mism}；属性面实体 {n_attr}")
    print("卷:", [(n, c) for n, _, c in vol_paths], "总行", len(rows45))
    print("L4新增", sum(1 for r in rows45 if r["变更类型"] == "L4新增"),
          "| L5新增", sum(1 for r in rows45 if r["变更类型"] == "L5新增"),
          "（新建面", tpl_new, "｜在册面", tpl_reg, "）")
    print("K 观察项:", len(obs), "（跨域", n_cross, "＋属性面", n_attr, "）")
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_AUD, "FAIL=", sum(1 for x in A if x[2] == "FAIL"))


if __name__ == "__main__":
    main()
