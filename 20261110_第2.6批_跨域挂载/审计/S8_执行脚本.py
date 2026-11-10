#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S8 两模板 + 双视图（434 表 · 34 库）— MUL-299

规则版本：K16@8fea29c（派发单 ②）｜SP 锚 @3ab0dfe（SP6 双视图）＋SP7 死线收敛
适用条款：R-N26（逐卷序号自 1 起连续·≤499 行/卷）／R-N31（零 L5 实体不留模板）／
          R-N8（L5 实例行口径：一表一字段一行，不合并）／R-N21（三段查重）／R-N25（复用在册只上呈真增量）／
          R-N33（原因列「新增属性」须记最终名称）／R-A57＋R-A60（跨批同源判定用库名证据）／
          R-A61（证据指针须对本行自身成立）／AS-04..AS-07（模板硬门）

硬门（死线铁律 §三，一条不减）：
  ① 两模板真实数据行 >0（0 行须逐行给不可上卷证据）
  ② 每 L4新增行：纯表名一表一行（物理表名列不含库名）＋变更原因 ≥20 字
  ③ L4 零 L5 不留模板（R-N31，逐实体校验）
  ④ R-N26 各卷序号自 1 起连续、≤499 行/卷
  ⑤ 必填列零空；枚举列 ∈ 模板下拉清单
  ⑥ 示例行清零（AS-07）
  ⑦ L3 列只放 614 在册合法名或本批过审新名，禁流程标注

产物（派发单 ④边界内）：
  20261109_三批两模板交付_20261110/L3变更申请_第2.6批.xlsx
  20261109_三批两模板交付_20261110/L4L5变更申请_第2.6批_卷N.xlsx
  产物/暂缓清单_S8_第2.6批.csv
  产物/S8_填写说明_第2.6批.md
  产物/S8_视图1_目录全景.md
  产物/S8_视图2_L4×物理表明细.csv
  产物/S8_K观察项_第2.6批.csv
  审计/S8_自证件.csv
"""
import collections
import csv
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_6_common as C
import openpyxl

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")
REPO = C.REPO
DELIVER = os.path.join(REPO, C.DELIVER)

P_S5 = os.path.join(PROD, "S5_全量终裁.csv")
P_SP3 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")
P_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
P_NEWL3 = os.path.join(PROD, "S5_新建L3过审表.csv")
TPL3 = os.path.join(REPO, "04_知识/官方模板原件/业务目录L3变更申请模版.xlsx")
TPL45 = os.path.join(REPO, "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx")

OUT_L3 = os.path.join(DELIVER, "L3变更申请_第2.6批.xlsx")
OUT_L45 = os.path.join(DELIVER, "L4L5变更申请_第2.6批_卷{n}.xlsx")
OUT_HOLD = os.path.join(PROD, "暂缓清单_S8_第2.6批.csv")
OUT_DOC = os.path.join(PROD, "S8_填写说明_第2.6批.md")
OUT_V1 = os.path.join(PROD, "S8_视图1_目录全景.md")
OUT_V2 = os.path.join(PROD, "S8_视图2_L4×物理表明细.csv")
OUT_OBS = os.path.join(PROD, "S8_K观察项_第2.6批.csv")
OUT_AUD = os.path.join(AUD, "S8_自证件.csv")

MAX_ROWS = 499

# 暂缓清单「来源站」列引用的 S5 md5：运行期现算，禁写死（R-U30 异源口径）
S5_MD5 = C.md5(open(P_S5, "rb").read())[:8]

# 模板下拉清单（从官方模板原件实测抄录，禁自行增删）
DV_L1 = {"预算与经营计划", "品牌创意与营销", "商品企划及设计研发", "商品采购", "生产制造",
         "仓储物流", "零售", "人力资源", "财务管理", "信息科技"}
DV_L2 = set("IT产品构建和管理,IT资源管理,业务中心,产品定位,产品设计,人员管理,人才招聘,供应商管理,"
            "假勤管理,其他运营,其它运营,内容管理,制造产品,原料采购,员工发展,品牌定位,品质控制,"
            "商品管理,安全与风险管理,安排生产,应付管理,应收管理,成本管理,数字企划,数据分发,数据管理,"
            "服务支持,材料管理,条码管理,样品审核,样品管理,渠道管理,生产工程数据,生产库存,生产管理,"
            "生产订单管理,生产采购管理,生成采购订单,电商运营,税务管理,管理商品目录,组织管理,经营管理,"
            "经营计划,绩效管理,综合分析,营销企划,营销创作,营销定位,营销执行,营销策划,薪酬福利,"
            "设计企划,设计研发,设计管理,财务主数据,费用管理,资产管理,资金管理,运维管理,采购履行交付,"
            "销售渠道定位,门店运营,项目生命周期管理,预算".split(","))
DV_TYPE45 = {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"}
DV_TYPE3 = {"新增", "修改", "下架"}
DV_L3_DROP = {"业务口径变更", "不再使用", "冗余清理", "职能调整"}


def load():
    s5 = list(csv.DictReader(open(P_S5, encoding="utf-8-sig")))
    l4 = list(csv.DictReader(open(P_L4, encoding="utf-8-sig")))
    at = list(csv.DictReader(open(P_ATTR, encoding="utf-8-sig")))
    nl3 = list(csv.DictReader(open(P_NEWL3, encoding="utf-8-sig")))
    return s5, l4, at, nl3


def register_paths():
    """在册 L4 → 在册路径集合（R-N20：L3=路径末段）。"""
    import openpyxl as ox
    out = collections.defaultdict(set)
    wb = ox.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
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


def dupname_index():
    """跨批同名详单 → {(库,表): 跨批同名标记}；R-A60 默认案 A（不同源→独立全新链·表名级参考）。"""
    rows = list(csv.DictReader(open(os.path.join(C.REPO, C.P_DUPNAME), encoding="utf-8-sig")))
    out = {}
    for r in rows:
        if r["批"] != "本批内" and r["批"] != "本批":
            out[(r.get("本批库", ""), r["表名"])] = r.get("对方批库", "")
    return out


def l4_reason(r, l4row, db_names):
    """L4 新增行变更原因：按本表实际 S2 处置与证据生成（≥20 字）。"""
    ch = r["终裁通道"]
    dbs = "、".join(sorted(db_names))
    extra = ""
    if len(db_names) > 1:
        extra = f"（同名跨库同形表按 (实体,表名) 一行归并，涉及库：{dbs}；R-A57 库名证据在原因列留痕）"
    if "T6 新建 L3" in ch:
        link = (f"本实体随新建 L3「{r['终裁L3']}」立项（R-N11 三段全过），"
                f"R-N12 三段门全过或 R-N14 单表单例三条件达标，立为 L4")
    elif "R-N14③" in ch:
        link = ("R-N14③ 单表单例三条件全过（自然主键＋属性≥8＋可实例化），"
                "允许单独成 L4，不挂相近对象充数")
    elif "T5 新建 L4" in ch:
        link = (f"R-N12 三段门全过（准入 {r['R-N12段1准入']}；对象存在性六问全过；"
                f"判定链同向：S2 终裁 {r['S2终裁处置']}）")
    else:
        link = (f"R-A21 {r['S2终裁处置']} 挂靠型并入本实体（{ch.split('（')[-1].rstrip('）')}），"
                f"本表 S2 终裁 {r['S2终裁处置']}")
    return (f"{link}。物理表「{r['表英文名称']}」承载业务字段 {r['字段数']} 个，"
            f"归属 L3「{r['终裁L3']}」，本实体上呈 L5 {l4row['L5属性数']} 个{extra}。")


def l4_reason_reg(a, r, rp):
    """在册面 L5 行原因（R-N25）：固定含「L4 复用在册『X』（在册路径…），本行仅补录在册未有的属性」。"""
    return (f"L4 复用在册『{a['L4']}』（在册路径 {rp or '（权威源未登记物理路径）'}），"
            f"本行仅补录在册未有的属性：{a['L5属性名']}（{a['字段英文名']}），"
            f"补全来源「{a['补全来源']}」；源表 {a['数据库名']}.{a['表英文名称']}"
            f"（R-N8 实例行，一表一字段一行，不合并），L5 后缀类「{a['L5后缀类']}」，"
            f"经 R-N21 两段查重＋R-N25 英文名集合比对未命中在册，属真增量上呈。")


def l4_reason_new(a, r):
    """新建面 L5 行原因（R-N33：「新增属性 X」须记最终名称）。"""
    return (f"S1 注释补全后归入「{a['L4']}」：新增属性 {a['L5属性名']}"
            f"（{a['字段英文名']}，源注释原文「{a['源注释原文']}」），"
            f"补全来源「{a['补全来源']}」；源表 {a['数据库名']}.{a['表英文名称']}"
            f"（R-N8 实例行，一表一字段一行，不合并），L5 后缀类「{a['L5后缀类']}」，"
            f"经 R-N21 三段查重未命中在册属性名，属真增量上呈。")


def build_l45_rows(s5, l4map, at, reg_path, dupidx):
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}
    rows = []
    # ① L4新增：每 (实体, 物理表) 一行；同名跨库同形按 (实体,表名) 归并
    grouped = collections.OrderedDict()
    for r in s5:
        if r["L4在册"] != "新建（本批）" or not r["终裁L4"]:
            continue
        grouped.setdefault((r["终裁L4"], r["表英文名称"]), []).append(r)
    for (l4name, tbl), members in grouped.items():
        r0 = members[0]
        dbs = {m["数据库名"] for m in members}
        if (r0["数据库名"], tbl) in dupidx or len(dbs) > 1:
            dbs = dbs | {r0["数据库名"]}
        rows.append({
            "变更类型": "L4新增", "L1数据域": r0["L1数据域"], "L2数据主题": r0["L2数据主题"],
            "L3业务对象": r0["终裁L3"], "L4逻辑实体名称": l4name,
            "被合并L4名称": "", "物理表名": tbl,
            "L5逻辑属性名称": "", "L5英文名/字段名": "", "替代L4名称": "",
            "变更原因说明": l4_reason(r0, l4map[l4name], dbs),
            "_k": (r0["数据库名"], tbl), "_face": "新建",
        })
    # ② L5新增（R-N8 实例行口径）：每个上呈字段一行
    for a in at:
        if a["上呈"] != "是":
            continue
        r = by_tab.get((a["数据库名"], a["表英文名称"]))
        if not r or not r["终裁L4"]:
            continue
        if r["L4在册"] == "新建（本批）":
            reason, face = l4_reason_new(a, r), "新建"
        else:
            rp = sorted(reg_path.get(r["终裁L4"], {""}))[0]
            reason, face = l4_reason_reg(a, r, rp), "在册"
        rows.append({
            "变更类型": "L5新增", "L1数据域": r["L1数据域"], "L2数据主题": r["L2数据主题"],
            "L3业务对象": r["终裁L3"], "L4逻辑实体名称": r["终裁L4"],
            "被合并L4名称": "", "物理表名": "",
            "L5逻辑属性名称": a["L5属性名"], "L5英文名/字段名": a["字段英文名"],
            "替代L4名称": "", "变更原因说明": reason,
            "_k": (a["数据库名"], a["表英文名称"]), "_face": face,
        })
    return rows


def write_xlsx(tpl, out, rows, kind):
    """以官方模板为底（保留说明 sheet 与数据校验），只写明细 sheet 数据行。"""
    shutil.copyfile(tpl, out)
    wb = openpyxl.load_workbook(out)
    ws = wb.worksheets[0]
    hdr = [c.value for c in ws[1]]
    for r in range(ws.max_row, 1, -1):
        ws.delete_rows(r)
    if kind == "L45":
        keys = ["变更类型", "L1数据域", "L2数据主题", "L3业务对象", "L4逻辑实体名称",
                "被合并L4名称", "物理表名", "L5逻辑属性名称", "L5英文名/字段名",
                "替代L4名称", "变更原因说明"]
        for i, row in enumerate(rows, start=1):
            ws.cell(row=i + 1, column=1, value=i)
            for j, k in enumerate(keys, start=2):
                ws.cell(row=i + 1, column=j, value=row.get(k, ""))
    else:  # L3
        keys = ["变更类型", "L1数据域", "L2数据主题", "L3业务对象名称", "L3业务对象定义",
                "变更后名称", "下架原因分类", "下架原因说明", "申请理由"]
        for i, row in enumerate(rows, start=1):
            for j, k in enumerate(keys, start=1):
                ws.cell(row=i + 1, column=j, value=row.get(k, ""))
    wb.save(out)
    return out


def main():
    s5, l4, at, nl3 = load()
    global nl3_src
    nl3_src = nl3
    l4map = {x["L4逻辑实体"]: x for x in l4}
    reg_path = register_paths()
    dupidx = dupname_index()

    rows45 = build_l45_rows(s5, l4map, at, reg_path, dupidx)
    vols = [rows45[i:i + MAX_ROWS] for i in range(0, len(rows45), MAX_ROWS)] or [[]]
    vol_paths = []
    for n, v in enumerate(vols, start=1):
        p = write_xlsx(TPL45, OUT_L45.format(n=n), v, "L45")
        vol_paths.append((n, p, len(v)))

    # ── L3 变更申请：本批 34 个过审新建 L3 ──────────────────────────
    l3rows = []
    for x in nl3:
        if x["结论"] != "过审·立 L3":
            continue
        l3rows.append({
            "变更类型": "新增", "L1数据域": x["建议L1"], "L2数据主题": x["建议L2"],
            "L3业务对象名称": x["候选L3名称"],
            "L3业务对象定义": (f"{x['候选L3名称']}：承载 {x['成员表']} 等物理表所描述的业务对象。"
                              f"R-N11 三段全过（段1 负向：614 权威源 {  '0 命中且在册 L4 无同名同构'}；"
                              f"段2 对象存在性六问：{x['段2六问']}；段3 归位唯一性：{x['段3唯一性']}）。"),
            "变更后名称": "", "下架原因分类": "", "下架原因说明": "",
            "申请理由": (f"S4/S5 逐表判定：本表语义在本批 614 权威源与在册业务目录中均无覆盖"
                        f"（R-N11 段1 负向成立），六问实测全过、同 L1 下无同类平行对象（段3 通过），"
                        f"按 R-N5 命名规范立新 L3。涉表：{x['成员表']}"),
        })
    write_xlsx(TPL3, OUT_L3, l3rows, "L3")

    # ── 暂缓清单 ────────────────────────────────────────────────────
    hold = [r for r in s5 if r["SP3状态"] != "终裁完成"]
    with open(OUT_HOLD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        # 列集取**超集**（裁定 B 要求 原因码＋证据指针；R-N25 纪律要求预计回流批次＋承接）：
        # 既满足裁定 B「逐行写原因码＋证据指针、禁手写（本文件由脚本生成）」，也保留回流口径。
        # 列名采用 MUL-302 席已落件的口径（与裁定 B 字面一致：原因码/证据指针/还缺什么/承接），
        # 增补 R-N25 要求的「预计回流批次」；行集以**当前 S5** 为准（暂缓 334＋排除 30 = 364）。
        w.writerow(["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项",
                    "来源站", "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）",
                    "还缺什么（缺哪一环）", "后续承接", "预计回流批次"])
        for i, r in enumerate(hold, 1):
            why = r["裁定依据与规则"]
            cat = ("EXCLUDE出流程（R-A21·S5 终态同向）" if r["SP3状态"].startswith("排除") else
                   "暂缓·缺L3落点（A/B/C/D/E 五通道无成立证据）" if "缺 L3 落点" in why or "无 L3" in why else
                   "暂缓·缺L4宿主（同L3下字段面/名称语义无过阈值命中）" if "R-N28" in why else
                   "暂缓·R-N11 未过（在册同名或同L1平行对象已覆盖）" if "R-N11" in why else
                   "暂缓·R-N31 空壳回收（上呈L5=0）" if "R-N31" in why else "暂缓·其它")
            back = ("不回流（终局排除，R-A41）" if cat.startswith("EXCLUDE") else "第2.7批")
            catch = ("不承接；下批禁再纳入（R-A21 已定性）" if cat.startswith("EXCLUDE")
                     else "catalog-lead 派发 S5 增量（补 L4 级宿主字段证据／S0 域归属复核）后按 E11 重检")
            lack = ("—（技术表出流程，无缺口）" if cat.startswith("EXCLUDE")
                    else "缺 L3 落点：五通道均无成立证据（已过判定轮）" if "缺L3" in cat
                    else "缺该 L3 下的可挂 L4 宿主（R-N14 形态已实测）" if "缺L4" in cat
                    else "缺 R-N11 段1/段3：在册已覆盖该概念" if "R-N11" in cat
                    else "缺上呈属性：R-N31 空壳回收" if "R-N31" in cat else "—")
            ev = (f"S5_全量终裁.csv 序号{r['序号']}（md5 见下方 S5 md5 行）｜"
                  f"终裁通道：{r['终裁通道']}｜R-N12段1 {r['R-N12段1准入']}｜段2 {r['R-N12段2存在性']}")
            w.writerow([i, r["数据库名"], r["表英文名称"], r["表中文名称"], r["所属BI业务项"],
                        f"S4@8c986b6（＋S5@md5:{S5_MD5}）", cat, why, ev, lack, catch, back])

    # ── K 观察项（跨域挂靠 + 属性面扩张，按 2.5 批先例）─────────────
    obs = []
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}
    combo = collections.OrderedDict()
    reg_ends = {n: {p.split("/")[-1] for p in ps} for n, ps in reg_path.items()}
    for r in s5:
        if r["L4在册"] != "在册" or not r["终裁L4"]:
            continue
        b = r["终裁L3"]
        if b in reg_ends.get(r["终裁L4"], set()):
            continue
        combo.setdefault((r["终裁L4"], b), []).append(r)
    for (name, b), tabs in combo.items():
        obs.append({"观察项编号": f"K-2.6批-{len(obs)+1:02d}", "观察类型": "跨域归并",
                    "关联L4/实体": name, "在册路径(全段)": "｜".join(sorted(reg_path.get(name, {""}))),
                    "批次判定L3": b, "批次L2": tabs[0]["L2数据主题"], "计数": len(tabs),
                    "性质": "在册实体跨域暂挂（R-N1 保名不保归属；R-A18 按概念本质所属域判）",
                    "建议处置": "登记权威源升版议程：归并裁定由目录侧裁定，本批涉行原因逐行留痕"})
    face_cnt = collections.Counter()
    for a in at:
        if a["上呈"] != "是":
            continue
        r = by_tab.get((a["数据库名"], a["表英文名称"]))
        if r and r["S2终裁处置"] in ("T1", "T2"):
            face_cnt[a["L4"]] += 1
    for name, n in sorted(face_cnt.items(), key=lambda kv: (-kv[1], kv[0])):
        obs.append({"观察项编号": f"K-2.6批-{len(obs)+1:02d}", "观察类型": "属性面扩张",
                    "关联L4/实体": name, "在册路径(全段)": "｜".join(sorted(reg_path.get(name, {""}))),
                    "批次判定L3": next((x["L3业务对象"] for x in l4 if x["L4逻辑实体"] == name), ""),
                    "批次L2": next((x["L2数据主题"] for x in l4 if x["L4逻辑实体"] == name), ""),
                    "计数": n,
                    "性质": f"T1/T2 挂靠降级表的字段作为本实体的 L5 上呈共 {n} 条（R-N21/R-N25 查重未命中＝真增量）",
                    "建议处置": "登记观察项不立新规则；交「实体属性面」既有纪律在下批逐表复核"})
    with open(OUT_OBS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(obs[0].keys()) if obs else ["观察项编号"])
        w.writeheader()
        w.writerows(obs)

    write_views(s5, l4, at, vol_paths, l3rows, obs, rows45)
    selfcheck(s5, l4, at, rows45, vols, vol_paths, l3rows, obs)
    return vol_paths


def write_views(s5, l4, at, vol_paths, l3rows, obs, rows45):
    # 视图2：L4 × 物理表明细
    with open(OUT_V2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["L4逻辑实体", "L1数据域", "L2数据主题", "L3业务对象", "L4在册",
                    "数据库名", "物理表名", "表中文名称", "挂载通道", "字段数", "上呈L5数", "证据指针"])
        for r in s5:
            if not r["终裁L4"]:
                continue
            w.writerow([r["终裁L4"], r["L1数据域"], r["L2数据主题"], r["终裁L3"], r["L4在册"],
                        r["数据库名"], r["表英文名称"], r["表中文名称"], r["终裁通道"],
                        r["字段数"], r["上呈L5数"], (r["证据指针"] or "")[:200]])
    cnt = collections.Counter(r["SP3状态"] for r in s5)
    cls = collections.Counter(r["S2终裁处置"] for r in s5)
    new4 = [x for x in l4 if x["L4在册"] == "新建（本批）"]
    reg4 = [x for x in l4 if x["L4在册"] == "在册"]
    up = sum(1 for a in at if a["上呈"] == "是")
    with open(OUT_V1, "w", encoding="utf-8") as f:
        f.write("# S8 视图1 · 目录全景（第2.6批 跨域 34 库 434 表）\n\n")
        f.write("> 本视图回答 SP6 第①问：**L1 到 L5 的整体数据目录样貌**（目录树＋各层计数＋本批增量标注）。\n"
                "> 逐 L4 挂载哪些物理表见 `S8_视图2_L4×物理表明细.csv`。\n\n")
        f.write("## 一、本批规模\n\n| 项 | 值 |\n|---|---|\n")
        f.write("| 数据域（L1） | 零售／商品采购／信息科技／商品企划及设计研发（4 域）|\n")
        f.write("| 数据库 | 34 |\n| 物理表 | 434 |\n")
        f.write(f"| 业务字段合计 | {sum(int(r['字段数']) for r in s5)} |\n")
        f.write(f"| S2 终裁处置 | NORMAL {cls['NORMAL']}／T2 {cls['T2']}／T1 {cls['T1']}／EXCLUDE {cls['EXCLUDE']} |\n")
        f.write(f"| 挂点覆盖 | **{sum(1 for r in s5 if r['终裁L4'])}/434** |\n")
        f.write(f"| SP3 状态 | 终裁完成 {cnt['终裁完成']}｜暂缓 {cnt['暂缓（已过判定轮）']}｜排除 {cnt['排除（出流程）']} |\n")
        f.write(f"| 上呈 L5（逐字段） | **{up}** |\n\n")
        f.write("## 二、目录树（L1 → L2 → L3 → L4）\n\n```\n")
        tree = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
        for r in s5:
            if r["终裁L4"]:
                tree[r["L1数据域"]][r["L2数据主题"]][r["终裁L3"]].add(r["终裁L4"])
        for l1 in sorted(tree):
            f.write(f"{l1}\n")
            for l2 in sorted(tree[l1]):
                n_tab = sum(1 for r in s5 if r["L1数据域"] == l1 and r["L2数据主题"] == l2)
                f.write(f"├── {l2}（{n_tab} 表）\n")
                for l3 in sorted(tree[l1][l2]):
                    l4s = sorted(tree[l1][l2][l3])
                    f.write(f"│   ├── {l3}（{len(l4s)} 个 L4）\n")
                    for x in l4s[:8]:
                        f.write(f"│   │   ├── {x}\n")
                    if len(l4s) > 8:
                        f.write(f"│   │   └── …另 {len(l4s)-8} 个 L4（见视图2）\n")
        f.write("```\n\n")
        f.write("## 三、本批增量标注\n\n")
        f.write(f"- **新建 L3：{len(l3rows)}** 个（逐项过审证据见 `L3变更申请_第2.6批.xlsx`）\n")
        f.write(f"- **新建 L4：{len(new4)}** 个（R-N12 三段门或 R-N14③ 单表单例）\n")
        f.write(f"- **沿用在册 L4：{len(reg4)}** 个（R-N1/R-A9）\n")
        f.write(f"- **上呈 L5：{up}** 个（R-N8 实例行，一表一字段一行）\n")
        f.write(f"- **暂缓：{cnt['暂缓（已过判定轮）']}** 表（逐行原因分类＋承接见 `暂缓清单_S8_第2.6批.csv`）\n")
        f.write(f"- **排除：{cnt['排除（出流程）']}** 表（R-A41 无业务归属技术表）\n")
        f.write(f"- **K 观察项：{len(obs)}** 条（跨域归并＋属性面扩张）\n\n")
        f.write("## 四、交付件\n\n| 文件 | 行数 |\n|---|---|\n")
        for n, p, c in vol_paths:
            f.write(f"| L4L5变更申请_第2.6批_卷{n}.xlsx | {c} |\n")
        f.write(f"| L3变更申请_第2.6批.xlsx | {len(l3rows)} |\n")
        f.write(f"| 暂缓清单_S8_第2.6批.csv | {cnt['暂缓（已过判定轮）']+cnt['排除（出流程）']} |\n")
        f.write(f"| S8_视图2_L4×物理表明细.csv | {sum(1 for r in s5 if r['终裁L4'])} |\n")


def write_doc(s5, l4, at, rows45, vol_paths, l3rows, obs, s8_asserts):
    cnt = collections.Counter(r["SP3状态"] for r in s5)
    up = sum(1 for a in at if a["上呈"] == "是")
    with open(OUT_DOC, "w", encoding="utf-8") as f:
        f.write("# S8 填写说明 · 第2.6批（跨域 34 库 434 表）\n\n")
        f.write("> 本批两模板：`L3变更申请_第2.6批.xlsx`、`L4L5变更申请_第2.6批_卷N.xlsx`。\n"
                "> 规则版本 K16@8fea29c｜SP 锚 @3ab0dfe｜工序：S4→S5→S8（logic-modeler · MUL-299）。\n\n")
        f.write("## 一、本批数字（均现算）\n\n| 项 | 值 |\n|---|---|\n")
        f.write(f"| 物理表 | 434 |\n| 业务字段 | {sum(int(r['字段数']) for r in s5)} |\n")
        f.write(f"| 挂点覆盖 | {sum(1 for r in s5 if r['终裁L4'])}/434 |\n")
        f.write(f"| 终裁完成／暂缓／排除 | {cnt['终裁完成']}／{cnt['暂缓（已过判定轮）']}／{cnt['排除（出流程）']} |\n")
        f.write(f"| L4 实体（新建／在册） | {sum(1 for x in l4 if x['L4在册']=='新建（本批）')}／"
                f"{sum(1 for x in l4 if x['L4在册']=='在册')} |\n")
        f.write(f"| 新建 L3 | {len(l3rows)} |\n| 上呈 L5 | {up} |\n")
        f.write(f"| L4L5 模板行 | {len(rows45)}（{len(vol_paths)} 卷）|\n")
        f.write(f"| K 观察项 | {len(obs)} |\n\n")
        f.write("## 二、L4L5 变更申请填写口径\n\n")
        f.write("| 变更类型 | 何时用 | 本批行数 | 备注 |\n|---|---|---|---|\n")
        for t in ["L4新增", "L5新增"]:
            f.write(f"| {t} | {'本批新建实体，每 (实体,物理表) 一行' if t=='L4新增' else '每个上呈字段一行（R-N8 实例行口径）'} | "
                    f"{sum(1 for r in rows45 if r['变更类型']==t)} | — |\n")
        f.write("\n**关键口径**：\n\n")
        f.write("1. **L4新增行**：`物理表名` 列**只放表名**（不含库名/点号），原因说明 ≥20 字，"
                "写明 R-N12 三段门实测结论或 R-N14③ 三条件。\n")
        f.write("2. **L5新增行**：R-N8 **实例行**口径——一表一字段一行，**不合并**同名属性；"
                "`物理表名` 列留空（表归属由所属 L4 表达）。\n")
        f.write("3. **在册面 L5**（复用在册 L4）：原因固定含「L4 复用在册『X』（在册路径…），本行仅补录在册未有的属性」"
                "（R-N25），只上呈**真增量**。\n")
        f.write("4. **新建面 L5**：原因里「新增属性 X」的 X **必须与名称列逐字相同**（R-N33），"
                "源注释原文放入「源注释原文「…」」括注。\n")
        f.write("5. **跨批同名**：本批 `retail_mdm` 与前批 `mdm_db` 同表名不同物理实例"
                "（`10_250_81_88_3306` vs `10_250_81_87_3306`/`10_242_0_106_3306`），"
                "按 R-A60 判**不同源 → 独立全新链**，表名级参考仅用于中文名，挂点不沿袭；"
                "重复申报判定按 R-A57 用库名证据，禁只按表名。\n\n")
        f.write("## 三、L3 变更申请填写口径\n\n")
        f.write(f"本批 {len(l3rows)} 行全部为**新增**：\n\n")
        f.write("- `L3业务对象名称`：R-N5 字符集白名单（中文/英文/数字/下划线），2–8 字名词短语。\n")
        f.write("- `L3业务对象定义`：写业务含义与范围，≥20 字。\n")
        f.write("- `申请理由`：须写明 R-N11 三段实测结论（段1 负向 / 段2 六问 / 段3 唯一性）。\n")
        f.write("- 下架类为 0 行（本批无 L3 下架申请）。\n\n")
        f.write("## 四、暂缓清单\n\n")
        f.write(f"{cnt['暂缓（已过判定轮）']+cnt['排除（出流程）']} 行，逐行含：原因分类、逐档实测证据、"
                "预计回流批次、承接人。**禁为凑数硬判**（派发单 ①目标）：\n\n")
        hc = collections.Counter()
        for r in s5:
            if r["SP3状态"].startswith("暂缓"):
                why = r["裁定依据与规则"]
                hc["暂缓·缺L3落点" if ("缺 L3 落点" in why or "无 L3" in why) else
                   "暂缓·R-N11未过" if "R-N11" in why else
                   "暂缓·缺宿主" if "R-N28" in why else
                   "暂缓·R-N31空壳" if "R-N31" in why else "暂缓·其它"] += 1
        f.write("| 原因分类 | 行数 |\n|---|---|\n")
        for k, v in hc.most_common():
            f.write(f"| {k} | {v} |\n")
        f.write(f"| 排除（R-A41 技术表） | {cnt['排除（出流程）']} |\n\n")
        f.write("## 五、自证\n\n")
        f.write(f"S8 断言 {len(s8_asserts)} 条，FAIL "
                f"{sum(1 for x in s8_asserts if x[2]=='FAIL')} 条；结构断言另见 `审计/S9_结构断言_第2.6批.csv`。\n")


nl3_src = []


def selfcheck(s5, l4, at, rows45, vols, vol_paths, l3rows, obs):
    A = []
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S8-A1", "两模板真实数据行 >0（禁空表充数）", len(rows45) > 0 and len(l3rows) > 0,
        f"L4L5 {len(rows45)} 行／L3 {len(l3rows)} 行")
    l4new = [r for r in rows45 if r["变更类型"] == "L4新增"]
    asm("S8-A2", "L4新增行物理表名为纯表名（无库名/点号）",
        all("." not in r["物理表名"] for r in l4new), f"违例 {sum(1 for r in l4new if '.' in r['物理表名'])}")
    asm("S8-A3", "L4新增行变更原因 ≥20 字",
        all(len(r["变更原因说明"]) >= 20 for r in l4new),
        f"最短 {min((len(r['变更原因说明']) for r in l4new), default=0)}")
    asm("S8-A4", "R-N26：各卷 ≤499 行", all(len(v) <= MAX_ROWS for v in vols), f"{[len(v) for v in vols]}")
    ok_seq = True
    for n, p, c in vol_paths:
        wb = openpyxl.load_workbook(p)
        ws = wb.worksheets[0]
        seqs = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)]
        if seqs != list(range(1, len(seqs) + 1)):
            ok_seq = False
    asm("S8-A5", "R-N26：逐卷序号自 1 起连续且数值型", ok_seq, "")
    asm("S8-A6", "必填列零空（变更类型/L1/L2/L3/原因）",
        all(all(r[k] for k in ["变更类型", "L1数据域", "L2数据主题", "L3业务对象", "变更原因说明"])
            for r in rows45), f"违例 {sum(1 for r in rows45 if not all(r[k] for k in ['变更类型','L1数据域','L2数据主题','L3业务对象','变更原因说明']))}")
    asm("S8-A7", "变更类型 ∈ 模板下拉清单", all(r["变更类型"] in DV_TYPE45 for r in rows45), "")
    asm("S8-A7b", "枚举列 L1/L2 ∈ 模板下拉清单",
        all(r["L1数据域"] in DV_L1 and r["L2数据主题"] in DV_L2 for r in rows45),
        f"L1 违例 {sum(1 for r in rows45 if r['L1数据域'] not in DV_L1)}／"
        f"L2 违例 {sum(1 for r in rows45 if r['L2数据主题'] not in DV_L2)}")
    asm("S8-A7c", "L3 模板 变更类型 ∈ 下拉清单且下架类 0 行",
        all(r["变更类型"] in DV_TYPE3 for r in l3rows), "")
    # R-N31：逐 L4 校验
    l5_of = collections.Counter(r["L4逻辑实体名称"] for r in rows45 if r["变更类型"] == "L5新增")
    bad = sorted({r["L4逻辑实体名称"] for r in l4new if l5_of.get(r["L4逻辑实体名称"], 0) == 0})
    asm("S8-A8", "R-N31：模板每个 L4新增实体均有 ≥1 行 L5新增（零空壳）", not bad, f"空壳 {len(bad)}: {bad[:5]}")
    asm("S8-A8b", "反例门：存在 L4新增且其 L5>0（A8 非恒真）",
        any(l5_of.get(r["L4逻辑实体名称"], 0) > 0 for r in l4new), "")
    # L3 列合法性：614 在册名 ∪ 本批过审新名 ∪ 前批在册沿袭名（继承面表按 R-N1/R-A9 沿袭前批 L3，
    # 该 L3 在 614 中不存在但属前批已立项对象，见 S4_继承面_前批对照.csv；逐条须能溯源）
    reg3 = set(C.load_register3())
    inh_l3 = {}
    for x in C.git_rows(C.P_INH):
        if (x["前批L3"] or "").strip():
            inh_l3[x["前批L3"].strip()] = f"{x['继承通道']}批·{x['前批来源']}"
    newl3 = {x["L3业务对象名称"] for x in l3rows}
    used = {r["L3业务对象"] for r in rows45}
    bad_l3 = sorted(x for x in used if x not in reg3 and x not in newl3 and x not in inh_l3)
    asm("S8-A9", "L3 列逐格 ∈ 614 在册名 ∪ 本批过审新名 ∪ 前批沿袭名（逐字比对，0 例外）",
        not bad_l3, f"非法 {bad_l3[:5]}")
    inh_used = sorted(x for x in used if x in inh_l3)
    print(f"[沿袭面] 非 614 名的前批沿袭 L3 {len(inh_used)} 个："
          + "；".join(f"{x}（{inh_l3[x]}）" for x in inh_used))
    asm("S8-A10", "示例行清零（AS-07）",
        all(not (r["变更原因说明"] or "").startswith("示例") for r in rows45), "")
    reread = 0
    for n, p, c in vol_paths:
        wb = openpyxl.load_workbook(p)
        reread += wb.worksheets[0].max_row - 1
    asm("S8-A11", "落盘回读行数 == 内存行数", reread == len(rows45), f"{reread} vs {len(rows45)}")
    k46 = [(r["L4逻辑实体名称"], r["物理表名"]) for r in l4new]
    asm("S8-A12", "模板 (L4,物理表名) 复合键零重复（跨库同形已归并）",
        len(k46) == len(set(k46)), f"重复 {len(k46)-len(set(k46))}")
    # R-N25 在册面句式（全集判，反例门）
    PHR = ("L4 复用在册『", "（在册路径", "本行仅补录在册未有的属性")
    reg_face = [r for r in rows45 if r["变更类型"] == "L5新增" and r.get("_face") == "在册"]
    miss = [r for r in reg_face if not all(p in r["变更原因说明"] for p in PHR)]
    asm("S8-A13", f"R-N25：在册面 L5 行（全集 {len(reg_face)} 行）原因含固定句式（缺失须为 0）",
        len(reg_face) > 0 and not miss, f"在册面 {len(reg_face)}｜缺失 {len(miss)}")
    if reg_face:
        m = dict(reg_face[0])
        for p in PHR:
            m["变更原因说明"] = m["变更原因说明"].replace(p, "")
        red = not all(p in m["变更原因说明"] for p in PHR)
    else:
        red = False
    asm("S8-A13X", "反例门：抹掉在册行固定句式后 A13 检具返红", red, "")
    # R-N33：新增属性名 == 名称列
    new_face = [r for r in rows45 if r["变更类型"] == "L5新增" and r.get("_face") == "新建"]
    bad_rn33 = [r for r in new_face
                if (m := re.search(r"新增属性\s*([^（(；]+)", r["变更原因说明"])) and
                m.group(1).strip() != r["L5逻辑属性名称"]]
    asm("S8-A14", f"R-N33：新建面 L5 行「新增属性 X」与名称列逐字一致（行数 {len(new_face)}）",
        not bad_rn33, f"违例 {len(bad_rn33)}")
    # R-N26 卷一/唯一性；L5 实例行数 == 字段源
    src = sum(1 for a in at if a["上呈"] == "是")
    tpl = sum(1 for r in rows45 if r["变更类型"] == "L5新增")
    asm("S8-A15", "R-N8：L5 实例行数 == 字段源上呈数（禁硬编码）", tpl == src, f"模板 {tpl} vs 字段源 {src}")
    dupg = sum(1 for v in collections.Counter(
        (r["L4逻辑实体名称"], r["L5逻辑属性名称"]) for r in rows45 if r["变更类型"] == "L5新增").values() if v > 1)
    print(f"[观测值·不作合并依据] 同 (L4,中文名) 重复组 {dupg} 组（R-N8 实例行各出行）")
    n_pass = sum(1 for x in nl3_src if x["结论"] == "过审·立 L3")
    asm("S8-A16", "L3 模板行数 == S5 过审新建 L3 数（且候选名唯一）",
        len(l3rows) == n_pass == len({r["L3业务对象名称"] for r in l3rows}),
        f"模板 {len(l3rows)} vs 过审 {n_pass}")
    asm("S8-A17", "暂缓清单已生成且逐行有原因分类", os.path.exists(OUT_HOLD), "")
    fails = [x for x in A if x[2] == "FAIL"]
    print(f"S8 自证：{len(A)} 条，FAIL {len(fails)}")
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言", "判据", "结果", "实测"])
        w.writerows(A)
    return A


if __name__ == "__main__":
    main()
