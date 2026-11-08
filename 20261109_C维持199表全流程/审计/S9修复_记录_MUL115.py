#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-115 · 修复执行记录 + 列级 diff 自证（qc §4.4.1 指纹覆盖）

对比 基线 6e7b9e5 → 本次修复后，逐 sheet 逐列给出变化格数；
另输出逐条修复记录（前值／后值／字段证据）。

复跑：python3 "20261109_C维持199表全流程/审计/S9修复_记录_MUL115.py"
输出：审计/修复记录_MUL115_C维持199.csv
      审计/修复变化_列级diff_MUL115.csv
"""
import io, os, csv, subprocess, collections
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL = f"{TDIR}/产物/四模板"
AUD = f"{TDIR}/审计"
BASE = "6e7b9e5"
FILES = {
    "①": "①数据资产盘点_输入_C维持199.xlsx",
    "②": "②L3变更申请_C维持199.xlsx",
    "③": "③L4L5变更申请_C维持199.xlsx",
    "④": "④业务表挂载目录输入_C维持199.xlsx",
    "⑤": "⑤逻辑实体导入_L4新增_C维持199.xlsx",
}


def sheet_rows(raw_or_path, sheet):
    if isinstance(raw_or_path, bytes):
        wb = openpyxl.load_workbook(io.BytesIO(raw_or_path), read_only=True, data_only=True)
    else:
        wb = openpyxl.load_workbook(raw_or_path, read_only=True, data_only=True)
    ws = wb[sheet]
    rows = [tuple(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return rows


def blob(rel):
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE}:{rel}"],
                          capture_output=True, check=True).stdout


def wb_sheets(raw):
    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True)
    sn = list(wb.sheetnames)
    wb.close()
    return sn


KEYCOLS = {
    ("①", "数据源概要"): ["数据库名"],
    ("②", "情况说明"): [0],
    ("③", "变更申请明细"): ["物理表名", "L4逻辑实体名称"],
    ("④", "表基本信息"): ["数据库名", "表名"],
    ("④", "字段信息"): ["所属表名", "字段名"],
    ("⑤", "逻辑实体"): ["来源备注", "数据属性英文名称", "*逻辑属性名称"],
}


def keyfn(hdr, cols):
    idx = []
    for c in cols:
        idx.append(c if isinstance(c, int) else hdr.index(c))
    return lambda r: tuple(str(r[i]) if i < len(r) else "" for i in idx)


diff_rows = []
for tag, name in FILES.items():
    old = blob(f"{TPL}/{name}")
    new = open(os.path.join(REPO, TPL, name), "rb").read()
    for sh in wb_sheets(new):
        o = sheet_rows(old, sh) if sh in wb_sheets(old) else []
        n = sheet_rows(new, sh)
        hdr = list(n[0]) if n else []
        ohdr = list(o[0]) if o else hdr
        obody = [r for r in o[1:] if any(x is not None for x in r)] if o else []
        nbody = [r for r in n[1:] if any(x is not None for x in r)]
        cols = KEYCOLS.get((tag, sh))
        if cols:
            try:
                kf = keyfn(hdr, cols)
                okey = {kf(r): r for r in obody}
                nkey = {kf(r): r for r in nbody}
                removed_rows = len(set(okey) - set(nkey))
                added_rows = len(set(nkey) - set(okey))
                percol = collections.Counter()
                for k in set(okey) & set(nkey):
                    a, b = okey[k], nkey[k]
                    for c in range(max(len(a), len(b))):
                        x = a[c] if c < len(a) else None
                        y = b[c] if c < len(b) else None
                        if str(x) != str(y):
                            percol[str(hdr[c]) if c < len(hdr) else f"col{c+1}"] += 1
                changed = f"保留键 {len(set(okey) & set(nkey))}；逐列改格：" + (
                    "；".join(f"{k}:{v}" for k, v in percol.most_common()) or "—")
            except ValueError:
                removed_rows, added_rows, changed = len(obody), len(nbody), "键列不在表头，略"
        else:
            oc, nc = collections.Counter(obody), collections.Counter(nbody)
            removed_rows, added_rows, changed = (sum((oc - nc).values()),
                                                 sum((nc - oc).values()), "无自然键，按行多重集")
        diff_rows.append([tag, sh, len(obody), len(nbody), removed_rows, added_rows, changed])

with open(os.path.join(REPO, AUD, "修复变化_列级diff_MUL115.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["件", "sheet", "基线行数", "修复后行数", "退出键数", "新入键数",
                "键内逐列改格（键=各 sheet 自然键，见脚本 KEYCOLS）"])
    w.writerows(diff_rows)

# ---------------- 逐条修复记录 ----------------
REC = [
    ["F1", "④表基本信息", "199 行",
     "142 行",
     "维持C暂缓 47 + 约访谈 8 = 55 键（43 唯一表名）出④；另 F10 2 表出④",
     "输入清单「所属批次」=维持C暂缓/约访谈；human-adjudication-list §7「维持C不入④」；C档治理路径 §3「C 永不直入④」"],
    ["F1", "④字段信息", "15,602 行", "F1 后 13,912 行（删 1,690）",
     "按 ④表基本信息 55 键对应表删字段行",
     "④表基本信息 键集 × 输入清单批次列"],
    ["F1", "③L4L5变更申请", "165 行 / 104 实体", "F1 后 129 行 / 81 实体",
     "删 36 行（涉 23 实体）；23 实体与保留表零交叉，整簇删无旁损",
     "零旁损断言：f1_ents 每实体的物理表集 ⊆ 排除表集（构建期 assert，已通过）"],
    ["F1", "⑤逻辑实体", "6,012 行 / 104 实体", "F1 后 5,548 行 / 81 实体",
     "删 23 实体 464 行",
     "③ 23 实体在 ⑤ 的行数合计=464"],
    ["F1", "①数据源概要", "20 库 / 表数量合计 199", "18 库 / 表数量合计 142",
     "ai、retail_nc 两库整库出清（不留 0 值行）",
     "ai: t_ai_feedback(约访谈)+t_brand_alias(维持C)；retail_nc: 5 表全为维持C"],
    ["F1", "暂缓清单", "8 行", "55 行表级（+F10 2 = 57）",
     "补 47 行维持C暂缓，原因逐行落「输入建议：可先不挂／证据弱（C档）」，指针=清单批次列",
     "human-adjudication-list §7；输入清单批次列"],
    ["F2", "④字段信息", "重复键 4,316（F1 后）/ 冗余 8,154 行", "重复键 0 / 键唯一 5,758 行",
     "按 (所属表名,字段名) 去重，同键优先留含中文注释行（其次非空、再按原序）",
     "qc-template Mt3；根因两层：48 组跨库同名（字段 sheet 无库名列）+ 源内同 (库,表,字段) 多数据源实例"],
    ["F2", "④表基本信息", "备注无差异留痕", "21 表备注追加「F2 跨库同名差异留痕：N 键」",
     "对 279 组「同键不同内容」按表登记（F1 后口径；全量口径为 298 组）",
     "审计/修复明细_F2_跨库同名差异键.csv（逐表差异键数）"],
    ["F3", "⑤逻辑实体", "首页商品投放信息 @零售/门店运营/门店营运管理（非在册非叶级）",
     "@零售/门店运营/门店营运管理/货架陈列（在册·叶级）",
     "路径回填 11 行",
     "04_知识/平台四目录/业务目录.xlsx 465 路径；③ L3=货架陈列 一致"],
    ["F3", "③④⑤", "对外销售成本信息：③ 两行（销售日结/费用凭证）＋⑤ 混挂 51 行",
     "拆为两实体：对外销售成本信息@零售/门店运营/门店事务/销售日结（29 行）、对外销售成本核算信息@财务管理/费用管理/费用凭证（22 行）",
     "③ 一行一表；⑤ 按来源备注拆分 29+22",
     "上游 环节5_L3匹配@46fb8a4：STA_DATA_FOREIGN_FEE→销售日结；STA_SOURCE_FOREIGN_FEE→费用凭证"],
    ["F3/F4", "③L4L5变更申请", "箱号工厂归属信息 L2=条码管理（不在 014 L2 枚举）",
     "L2=生产标签", "改 1 行",
     "04 目录 L2 全集（51 值）；生产制造在册 L2 十条，无「条码管理」"],
    ["F3/F4", "④表基本信息", "box_factory_relation 备注 归属=生产制造/条码管理",
     "归属=生产制造/生产标签", "改 1 行",
     "014 在册叶级 生产制造/生产标签/箱条码信息"],
    ["F5", "②L3变更申请", "数据区 1 行占位（新增L3｜—｜—｜（无新增））",
     "数据区 0 行；0 新增仅在[情况说明]表述", "删 1 行",
     "bdc-template-filling §1：空表即正确，禁占位行（导入会造名为「（无新增）」的 L3）"],
    ["F6", "④字段信息", "空白字段注释 220 行（F1 后）", "留存面 120 行转暂缓；62 行英文注释保留",
     "120 行移出 ④并入暂缓清单；62 行按 §5.2「外源原值忠实转写」保留",
     "qc-template §5.2；逐字断言：62/62 行原文 == 源「字段中名」"],
    ["F7", "④表基本信息", "retail_nc.NCCRS_ORGCODE 备注含「目标L3=待定」",
     "0 行（随 F1 出④）", "残留计数 0",
     "该表批次=维持C暂缓；F1 后全量扫描「待定」=0、「目标L3=—」=0"],
    ["F8", "③/⑤", "品牌信息 与在册同名，无处置痕迹",
     "③变更原因说明 + ⑤来源备注（33 行）追加 R-N4 判不同概念留痕",
     "允许新建 + 留痕",
     "R-N4；在册同名 @零售/电商运营/电商商品档案/品牌配置（电商），L1/L3/属性集三项不符"],
    ["F9", "④字段信息", "字段类型 = 数据源类型 oracle(14,933)/mysql(669)",
     "字段类型 = 未知（5,627/5,627）",
     "F1+F2+F10 后 5,747 行统一改「未知」，F6 再落后终态 5,627 行",
     "外源 盘点输入_标准化模板_20261103.xlsx 40,868 行字段类型值域={未知}；本次终态 5,627 行键级命中 100%（5,627/5,627）"],
    ["F10", "③④⑤", "单表且 ≤7 属性新建实体 5 个", "留存 2 个（管理城市信息 5 / 项目组织信息 5）转暂缓",
     "③ −2 行（129→127）、⑤ −10 行（5,548→5,538）、④ −2 表 −11 字段行（5,758→5,747）",
     "bdc-template-filling §1.7-2；另 3 个（付款用途信息 3/会计期间信息 5/组织岗位编制信息 6）已在 F1 面内"],
    ["F2", "④字段信息(跨库代表行)", "同键多实例时基线取第一行",
     "同键改取含中文注释的实例（质量优先），275 键的中文名/注释随之切换为代表实例值",
     "275 键内容变化（全部为源内跨库同名实例差异，0 例中文→非中文质量下降）",
     "源 元数据 同 (库,表,字段) 多数据源实例，逐列仅「数据源名称」与个别中文名不同；断言：质量下降=0"],
    ["F2/⑤", "⑤逻辑实体(跨库代表行)", "同上，基线取第一实例",
     "保留基线代表实例（本批未改选）", "0 行变更",
     "说明：⑤ 侧代表实例沿用基线选择，未纳入本轮改值；如需同口径统一切换属改判，需 catalog-lead 裁定"],
    ["F11", "⑤逻辑实体", "未入⑤ 2,181 唯一源键未给分解",
     "已给全分解式（见下）;16 条登记暂缓（字段中文名/英文名缺失）",
     "未入 2,181 = 实体已有同英文字段 1,951 + 中文名重复 135 + 沿用存量L3不建新实体 85 + 实例独有未入 8 + 英文字段名缺失 2",
     "口径：按 (库,表,字段) 唯一键、F1+F10 后；源唯一键 7,719，入⑤ 5,538，未入 2,181（闭合）"],
    ["F12", "机械面", "五件仅 10 检查项（①0/②0/③3/④5/⑤2）",
     "71 项，逐 sheet 7/1+2/11/11/10/16/5，无 sheet 为 0",
     "补跑 ④字段信息 C2 键唯一、②枚举、①必填与表数量对账、⑤路径与实体集双向",
     "审计/S9检查项覆盖矩阵_MUL115.csv；审计/S9断言结果_MUL115.csv"],
]

with open(os.path.join(REPO, AUD, "修复记录_MUL115_C维持199.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["FAIL", "件/sheet", "修前值", "修后值", "动作", "字段证据"])
    w.writerows(REC)

print("列级 diff：")
for r in diff_rows:
    print(f"  {r[0]} {r[1]:<10} {r[2]:>6} → {r[3]:>6}  删{r[4]} 增{r[5]}  {r[6][:70]}")
print(f"\n修复记录 {len(REC)} 条")
