# -*- coding: utf-8 -*-
"""
MUL-292 执行脚本（fix-runner）
[2.2批][S9增量R3修复] ADJ-116 落交付目录＋4实体补32行L5＋跨批L5归位
基线 7822573｜规则版本 K16@7822573｜幂等：无待变更即不落盘，复跑零变更
白名单：交付卷1/卷2/卷3(新)/L3 ＋ 跨域卷2/暂缓清单 ＋ S5(必改7点名) ＋ 本脚本/修复记录/幂等json
禁改：md5清单.csv、_有效性声明.md（R-U33）、S2/S3/S4/S5 判定结论列、20261109_第2.3批/*
"""
import hashlib, json, os, sys
import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REPO)
SRC = "20261109_第2.2批_跨域挂载/产物"
DEL = "20261109_三批两模板交付_20261110"
F_V1 = f"{SRC}/L4L5变更申请_第2.2批_卷1.xlsx"
F_V2 = f"{SRC}/L4L5变更申请_第2.2批_卷2.xlsx"
F_L3 = f"{SRC}/L3变更申请_第2.2批.xlsx"
F_HOLD = f"{SRC}/暂缓清单_字段未采集.csv"
F_S5 = f"{SRC}/S5_L4回炉判定_第2.2批.csv"
D_V1 = f"{DEL}/L4L5变更申请_第2.2批_卷1.xlsx"
D_V2 = f"{DEL}/L4L5变更申请_第2.2批_卷2.xlsx"
D_V3 = f"{DEL}/L4L5变更申请_第2.2批_卷3.xlsx"
D_L3 = f"{DEL}/L3变更申请_第2.2批.xlsx"
FIXLOG = "03_审计/修复记录_MUL-292.csv"
RUNJSON = "03_审计/MUL-292_幂等复跑.json"

changes = []   # (必改项, 表件, 位置, 前值, 后值, 字段证据)
def rec(*a): changes.append(a)

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

def subprocess_run_capture(cmd):
    import subprocess
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd} 失败：{r.stderr[-800:]}")
    return r.stdout

# ---------- 附录A：4实体宿主行（L1/L2/L3 取自卷1 L4行实测） ----------
ENT = [
    # (L4名, 表, 库, 预期字段数, L1, L2, L3)
    ("申报模板地区关系信息", "sb_mb_dq_r", "etcloud", 4, "财务管理", "税务管理", "税务申报信息"),
    ("申报模板机构启用关系信息", "sb_org_mb_r", "etcloud", 11, "财务管理", "税务管理", "税务申报信息"),
    ("申报地区部门启用关系", "sys_region_department", "etcloud", 4, "财务管理", "税务管理", "税务申报信息"),
    ("商品与热搜词分词关系信息", "bs_pro_keyword_seg_rel", "ias", 13, "零售", "电商运营", "商品（电商）"),
]
# 必改3·14格：卷2 (L4名, 英文名) → (新中文名, 值说明)
NAMES14 = [
    ("工程项目OA流程单信息", "pay_status", "付款状态", "回传参数；值域：paymentStatus 1 未付款、2 已付款、4 付款终止"),
    ("工程项目OA流程单信息", "pay_time", "付款时间", "回传参数"),
    ("工程项目OA流程单信息", "oa_pay_workflow_no", "OA付款流程单号", "回传参数"),
    ("工程项目OA流程单信息", "oa_payment_methods", "OA付款方式", "OA返回"),
    ("工程项目OA流程单信息", "status", "有效状态", "值域：1-有效；0-失效"),
    ("工程项目OA流程单信息", "del_flag", "删除标识", "值域：1:删除,0:正常"),
    ("工程项目计划信息", "duty_user", "责任人", "取值：工号/供应商编号，多个逗号隔开、施工方供应商编号"),
    ("工程项目计划信息", "status", "状态", "字典：project_plan_status（unfinished/underway/completed）"),
    ("工程项目计划信息", "del_flag", "删除标识", "值域：1:删除,0:正常"),
    ("开改关店项目信息", "project_template_code", "项目模板编码", "来源任务中心"),
    ("开改关店项目信息", "category_level", "品类级别", "值域：1-中端、2-高端、3-综合"),
    ("销售组织架构信息", "organ_no", "组织编码", "存储层级关系"),
    ("销售组织架构信息", "organ_original_no", "组织原始编码", "取值：品牌部编码、地区编码等"),
    ("销售组织架构信息", "organ_level", "组织级别", "管理架构：1.品牌部;2.地区;3.省区;4.管理区域;5.管理城市"),
]
OLDNAME_EXPECT = {
    ("工程项目OA流程单信息","pay_status"): "付款状态(回传参数)：paymentStatus 1 未付款、2 已付款、4 付款终止",
    ("工程项目OA流程单信息","pay_time"): "付款时间(回传参数)",
    ("工程项目OA流程单信息","oa_pay_workflow_no"): "OA付款流程单号(回传参数)",
    ("工程项目OA流程单信息","oa_payment_methods"): "OA付款方式(OA返回)",
    ("工程项目OA流程单信息","status"): "有效状态：1-有效；0-失效",
    ("工程项目OA流程单信息","del_flag"): "删除标识(1:删除,0:正常)",
    ("工程项目计划信息","duty_user"): "责任人（工号/供应商编号，多个逗号隔开、施工方供应商编号）",
    ("工程项目计划信息","status"): "状态，字典：project_plan_status（unfinished/underway/completed）",
    ("工程项目计划信息","del_flag"): "删除标识(1:删除,0:正常)",
    ("开改关店项目信息","project_template_code"): "项目模板编码(来源任务中心)",
    ("开改关店项目信息","category_level"): "品类级别: 1-中端、2-高端、3-综合",
    ("销售组织架构信息","organ_no"): "组织编码(存储层级关系)",
    ("销售组织架构信息","organ_original_no"): "组织原始编码（品牌部编码、地区编码、...）",
    ("销售组织架构信息","organ_level"): "组织级别(管理架构:1.品牌部;2.地区;3.省区;4.管理区域;5 管理城市）",
}
MARK = "名称规范化（R-N33·值说明移入）"
C_OLD = "   本批：按库实例出行 L4 50 行 / L5 767 行；按表名去重 L4 50 行 / L5 356 行。"
C_L5_TOTAL = 956   # 卷1 449 ＋ 卷2 475 ＋ 卷3 32

def load(p):
    return openpyxl.load_workbook(p)

def cells_sig(ws, nrows):
    return [[ws.cell(r, c).value for c in range(1, 13)] for r in range(1, nrows + 1)]

def renumber(ws):
    n = 0
    for r in range(2, ws.max_row + 1):
        if any(ws.cell(r, c).value not in (None, "") for c in range(2, 13)):
            n += 1
            ws.cell(r, 1).value = n
    return n

# ---------- S1 存档：4实体字段面 ----------
def s1_fields():
    import csv
    out = {}
    with open(f"20261109_第2.2批_跨域挂载/输入/参考_第二批切片_S1存档.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    hdr = rows[0]
    hdr[0] = hdr[0].replace("﻿", "")
    iE, iC, iCC, iDB = hdr.index("字段英文名"), hdr.index("字段中名"), hdr.index("字段中名补全"), hdr.index("数据库名")
    iT, iTcn = hdr.index("表名"), hdr.index("表中文名")
    for r in rows[1:]:
        t = r[iT]
        if not r[iE]:
            continue  # 每表末尾 1 行空行不计
        seen = {x[0] for x in out.get(t, [])}
        if r[iE] in seen:
            continue  # 规范数据源分组去重，保序
        out.setdefault(t, []).append((r[iE], r[iC] or r[iCC], r[iDB]))
    return out

S1 = s1_fields()
for l4, tb, db, n, *_ in ENT:
    got = S1.get(tb, [])
    assert len(got) == n, f"{tb} S1存档字段数 {len(got)} ≠ 附录A {n}"
    assert all(x[2] == db for x in got), f"{tb} 库不符"

# ---------- 32 行新行内容 ----------
def build_rows32():
    # 名称规范化特例（必改3口径：值说明移入原因列）
    special = {
        ("sb_org_mb_r", "flzljylist"): ("附列资料禁用代码", "取值说明「以逗号隔开」"),
        ("sb_org_mb_r", "state"): ("状态", "值域「1-有效 0-已删除」"),
        ("sys_region_department", "auto_id"): ("启用自动顺排", "说明「当堆日期的时候」"),
        ("bs_pro_keyword_seg_rel", "seg_id"): ("分词记录ID", "关联说明「关联bs_week_cate_keyword_seg.id」"),
        ("bs_pro_keyword_seg_rel", "period_sdate"): ("日期", "说明「自然周周末日期」"),
    }
    out = []
    for l4, tb, db, n, l1, l2, l3 in ENT:
        for en, cn, _db in S1[tb]:
            reason = (f"ADJ-126 零L5处置分级补行（R-N34·字段面已采）：L4新增行在位而 L5=0，"
                      f"系「暂缓清单_字段未采集」误登记（S1 存档实测已采），"
                      f"按 S1存档切片实测补 {db}.{tb}.{en}（宿主 L4={l4}）")
            if (tb, en) in special:
                newn, desc = special[(tb, en)]
                reason += f"；{MARK}：原中名「{cn}」→「{newn}」，{desc}移入本列。"
                cn = newn
            out.append([None, "L5新增", l1, l2, l3, l4, None, None, cn, en, None, reason])
    for i, row in enumerate(out, 1):
        row[0] = i
    return out

ROWS32 = build_rows32()
assert len(ROWS32) == 32

# ---------- 修复①：交付卷1 按真源重出（删拼多多 L4 行＋重编号） ----------
def fix_d_v1():
    wb = load(D_V1); ws = wb["变更申请明细"]
    hit = [r for r in range(2, ws.max_row + 1)
           if str(ws.cell(r, 6).value) == "拼多多评价信息" and str(ws.cell(r, 2).value) == "L4新增"]
    if not hit and ws.max_row == 499:
        return  # 已是目标态
    assert len(hit) == 1, f"交付卷1 拼多多 L4 行命中 {len(hit)}"
    r0 = hit[0]
    before = [str(ws.cell(r0, c).value)[:40] for c in (1, 2, 6, 8)]
    ws.delete_rows(r0, 1)
    n = renumber(ws)
    wb.save(D_V1)
    rec("必改1", "交付/L4L5变更申请_第2.2批_卷1.xlsx", f"原第{r0}行（序{before[0]}）",
        "L4新增|拼多多评价信息|tbl_pdd_reviews", f"整行删除；序号重编 1..{n}（49 L4＋449 L5＝498）",
        "ADJ-116 商品评价不新建；真源=跨域面@0027bc0（498行）")

# ---------- 修复①：交付L3 按真源重出（删商品评价行＋对真源逐格同步，A20 逃逸面） ----------
def fix_d_l3():
    wb = load(D_L3); ws = wb["L3变更申请明细"]
    hit = [r for r in range(2, ws.max_row + 1) if str(ws.cell(r, 4).value) == "商品评价"]
    if hit:
        assert len(hit) == 1, f"交付L3 商品评价行命中 {len(hit)}"
        r0 = hit[0]
        ws.delete_rows(r0, 1)
        rec("必改1", "交付/L3变更申请_第2.2批.xlsx", f"第{r0}行",
            "新增|零售|电商运营|商品评价", "整行删除；L3件＝2行",
            "ADJ-116 商品评价不新建；真源=跨域面@0027bc0（2行）")
    # R3 必改2：与真源 0027bc0 逐格同步（首轮在旧交付件删行、未按真源重出，I2 缺尾段 124 字）
    src = head_wb(F_L3)
    fixed = 0
    for sn in wb.sheetnames:
        wa, wsb = wb[sn], src[sn]
        mr, mc = max(wa.max_row, wsb.max_row), max(wa.max_column, wsb.max_column)
        for r in range(1, mr + 1):
            for c in range(1, mc + 1):
                a, b = wa.cell(r, c).value, wsb.cell(r, c).value
                if a != b:
                    wa.cell(r, c).value = b
                    rec("必改1·R3返工", "交付/L3变更申请_第2.2批.xlsx", f"{sn}!{wa.cell(r, c).coordinate}",
                        str(a), str(b),
                        "QC R3 必改2：首轮 fix_d_l3 在旧交付件 delete_rows 未按真源重出该行（自证件缺 A20 逃逸）；按真源 0027bc0 逐格补齐")
                    fixed += 1
    if fixed:
        wb.save(D_L3)

# ---------- 修复②③④：卷2 两路径（删15孤儿L5＋14格规范化＋C条刷新） ----------
def fix_v2(path, tag):
    wb = load(path); ws = wb["变更申请明细"]
    pend = []
    hit = [r for r in range(2, ws.max_row + 1) if str(ws.cell(r, 6).value) == "拼多多评价信息"]
    if hit:
        assert len(hit) == 15, f"{tag} 拼多多 L5 命中 {len(hit)}≠15"
        assert all(str(ws.cell(r, 2).value) == "L5新增" for r in hit)
        ws.delete_rows(min(hit), 15)
        rec("必改2", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx",
            f"原{min(hit)}–{max(hit)}行（15行L5新增）",
            "拼多多评价信息 15 行 L5（id/platform_shop_name/order_no/review_content/item_title/item_id/item_color/item_size/buyer_nickname/review_time/review_image/seller_reply_Content/add_review_content/create_time/update_time）",
            "整段删除；序号重编 1..475", "R-N35：其 L4 行已判不建（ADJ-116），孤儿 L5 必须同删")
        pend.append("del15")
    # R3 必改1：序号自1起连续（首轮 delete_rows 后漏调 renumber，A19 逃逸面）
    nums = [ws.cell(r, 1).value for r in range(2, ws.max_row + 1)]
    if nums != list(range(1, len(nums) + 1)):
        bads = [i for i in range(len(nums)) if nums[i] != i + 1]
        b0 = bads[0]
        renumber(ws)
        rec("必改2·R3返工", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", "变更申请明细!A列",
            f"序号 {nums[0]}..{nums[b0 - 1]} 断点后 {nums[b0]}..{nums[-1]}（n={len(nums)}，max={max(nums)}）",
            "序号自1起重编 1..475 连续全数值",
            "QC R3 必改1（R-N26 每卷各自自1起连续）；首轮 fix_v2 删行后漏调 renumber（fix_d_v1 有调而 fix_v2 缺），自证件缺 A19 逃逸")
        pend.append("renum")
    # 14格规范化
    for l4, en, newn, desc in NAMES14:
        rs = [r for r in range(2, ws.max_row + 1)
              if str(ws.cell(r, 6).value) == l4 and str(ws.cell(r, 10).value) == en]
        assert len(rs) == 1, f"{tag} ({l4},{en}) 命中 {len(rs)}"
        r = rs[0]
        old = ws.cell(r, 9).value
        if str(old) != newn:
            assert str(old) == OLDNAME_EXPECT[(l4, en)], f"{tag} ({l4},{en}) 原名不符：{old!r}"
            reason = ws.cell(r, 12).value or ""
            add = f"；{MARK}：原中名「{old}」→「{newn}」，值说明「{desc}」移入本列。"
            ws.cell(r, 9).value = newn
            ws.cell(r, 12).value = (reason + add) if reason else add
            rec("必改3", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", f"{l4}｜{en}｜L5逻辑属性名称",
                str(old), newn, f"QC R2 必改8：抄存档原值含 ( ) / ；；值说明移入变更原因说明（R-N33 原因列记最终名称）")
            pend.append(f"name:{en}")
        elif MARK not in str(ws.cell(r, 12).value or ""):
            ws.cell(r, 12).value = (ws.cell(r, 12).value or "") + f"；{MARK}：值说明「{desc}」移入本列。"
            rec("必改3", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", f"{l4}｜{en}｜变更原因说明",
                "(缺规范化留痕)", f"追加{MARK}句", "补齐前次仅改名未移值说明的中间态")
            pend.append(f"reason:{en}")
    if pend:
        # C条刷新（必改4/必改9）——按表名去重 L4 从卷1 实算（卷2 无 L4 行）
        wc = wb["填写说明"]
        cur = wc.cell(15, 1).value
        if str(cur).strip() == C_OLD.strip():
            wb1 = load(F_V1); ws1 = wb1["变更申请明细"]
            l4tabs = {str(ws1.cell(r, 8).value) for r in range(2, ws1.max_row + 1)
                      if str(ws1.cell(r, 2).value) == "L4新增"}
            assert len(l4tabs) == 49, f"按表名去重 L4 实算 {len(l4tabs)}≠49"
            wc.cell(15, 1).value = ("   本批：按库实例出行 L4 49 行 / L5 956 行；"
                                    "按表名去重 L4 49 行 / L5 356 行（L5 去重口径为回炉时点快照，未随本轮重算）。")
            rec("必改4", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", "填写说明!A15（C条）",
                str(cur).strip(), "按库实例出行 L4 49 行 / L5 956 行；按表名去重 L4 49 行（L5 356 标注回炉时点快照）",
                f"补行后重算：卷1 449＋卷2 475＋卷3 32＝{C_L5_TOTAL}；49 L4 实测各持独立表名；QC R2 必改9（767 已失真）")
            pend.append("C条")
    if pend:
        wb.save(path)
    return pend

# ---------- 修复⑤：新建卷3（32行L5，与卷1/卷2同构） ----------
def fix_d_v3():
    need = True
    if os.path.exists(D_V3):
        wb = load(D_V3); ws = wb["变更申请明细"]
        cur = [[ws.cell(r, c).value for c in range(1, 13)] for r in range(2, 34)]
        if ws.max_row == 33 and cur == [list(r) for r in ROWS32]:
            need = False
        else:
            raise SystemExit(f"卷3 已存在但内容不符，禁静默改口径：{D_V3}")
    if not need:
        return
    base_path = D_V2  # 以修后交付卷2为底（DV/填写说明/移出至暂缓同构继承）
    wb = load(base_path)
    dvs = [(dv.type, dv.formula1, str(dv.sqref)) for dv in wb["变更申请明细"].data_validations.dataValidation]
    ws = wb["变更申请明细"]
    ws.delete_rows(2, ws.max_row - 1)  # 清空数据行
    for i, row in enumerate(ROWS32, 2):
        for c, v in enumerate(row, 1):
            ws.cell(i, c).value = v
    ws.data_validations.dataValidation = []
    for t, f1, sq in dvs:
        dv = DataValidation(type=t, formula1=f1, allow_blank=True, showDropDown=False)
        dv.add(sq)
        ws.add_data_validation(dv)
    wb.save(D_V3)
    rec("必改5", "交付/L4L5变更申请_第2.2批_卷3.xlsx（新增件·包内第11件）", "变更申请明细 2–33 行",
        "(无此件)", "32行L5新增＝4(申报模板地区关系信息)＋11(申报模板机构启用关系信息)＋4(申报地区部门启用关系)＋13(商品与热搜词分词关系信息)，序号1..32",
        "ADJ-126·R-N34 字段面已采→补行；容量 1005>998 故分卷；sqref B2:B500 同构")

# ---------- 修复④补：卷1 两路径 C条 同步刷新（必改4 位置列＝卷1/卷2 填写说明） ----------
def fix_v1_c(path, tag):
    wb = load(path)
    wc = wb["填写说明"]
    cur = wc.cell(15, 1).value
    if str(cur).strip() != C_OLD.strip():
        return
    wb1v = load(F_V1)["变更申请明细"]
    l4tabs = {str(wb1v.cell(r, 8).value) for r in range(2, wb1v.max_row + 1)
              if str(wb1v.cell(r, 2).value) == "L4新增"}
    assert len(l4tabs) == 49, f"按表名去重 L4 实算 {len(l4tabs)}≠49"
    wc.cell(15, 1).value = ("   本批：按库实例出行 L4 49 行 / L5 956 行；"
                            "按表名去重 L4 49 行 / L5 356 行（L5 去重口径为回炉时点快照，未随本轮重算）。")
    rec("必改4", f"{tag}/L4L5变更申请_第2.2批_卷1.xlsx", "填写说明!A15（C条）",
        str(cur).strip(), "按库实例出行 L4 49 行 / L5 956 行；按表名去重 L4 49 行（L5 356 标注回炉时点快照）",
        "必改4 位置列＝卷1/卷2 填写说明；两路径同改；补行后重算 449+475+32=956")
    wb.save(path)

# ---------- 修复⑥：暂缓清单销项 4 行（R-U20） ----------
def fix_hold():
    raw = open(F_HOLD, "rb").read()
    lines = raw.split(b"\n")
    tgt = [b"sb_mb_dq_r", b"sb_org_mb_r", b"sys_region_department", b"bs_pro_keyword_seg_rel"]
    keep, dropped = [], []
    for ln in lines:
        if any(t + b"," in ln for t in tgt) and "字段清单未采集".encode("utf-8") in ln:
            dropped.append(ln)
        else:
            keep.append(ln)
    if not dropped:
        return
    assert len(dropped) == 4, f"暂缓清单命中 {len(dropped)}≠4"
    open(F_HOLD, "wb").write(b"\n".join(keep))
    rec("必改6", "跨域产物/暂缓清单_字段未采集.csv", "；".join(ln.decode("utf-8")[:40] for ln in dropped),
        "4行「字段清单未采集」登记", "删除；其余行与 760340b 相比仅减 4（34→30 数据行）",
        "ADJ-126：S1 存档实测 4 表字段已采（4/11/4/13），登记与事实相反（R-U20 台账随修复件销项）")

# ---------- 修复⑦：S5 段2④ 说明列订正（只改说明，不改判定列） ----------
def fix_s5():
    raw = open(F_S5, "rb").read().decode("utf-8")
    subs = [
        ("sb_mb_dq_r", "4.不过（纯系统执行态/无业务主体）",
         "4.通过（一条记录＝某模板在某地区启用，业务可识别实例成立）"),
        ("sys_region_department", "4.不过（纯系统执行态/无业务主体）",
         "4.通过（一条记录＝某部门归某区域，业务可识别实例成立）"),
    ]
    lines = raw.split("\n")
    changed = False
    for tbl, old, new in subs:
        idx = [i for i, ln in enumerate(lines) if f"etcloud.{tbl}" in ln]
        assert len(idx) == 1, f"S5 {tbl} 行命中 {len(idx)}"
        ln = lines[idx[0]]
        if old not in ln:
            assert new in ln, f"S5 {tbl} 既无旧短语也无新短语，状态异常"
            continue  # 已订正，幂等跳过
        assert ln.count(old) == 1, f"S5 {tbl} 目标短语命中 {ln.count(old)}"
        if old in ln:
            lines[idx[0]] = ln.replace(old, new)
            rec("必改7", "跨域产物/S5_L4回炉判定_第2.2批.csv", f"L4名={tbl}｜段2六问逐项实测 第4问",
                old, new, "QC R2 必改7：说明与其自身「保留」结论冲突；只改说明列，判定列（新结论=保留）零改动")
            changed = True
    if changed:
        open(F_S5, "wb").write("\n".join(lines).encode("utf-8"))

# ================= 主流程 =================
BASELINE = "7822573"   # 派发时 HEAD（R-U8：钉时点常量，禁用 HEAD 动态引用）
R3BASE = "8a12f0e"     # R3 判定 FAIL 的缺陷态（QC 留证 commit，bundle 内可达）

def head_bytes(path):
    import subprocess
    return subprocess.run(["git", "show", f"{BASELINE}:{path}"], capture_output=True).stdout

def head_wb(path, sheet=None):
    import io
    b = head_bytes(path)
    return openpyxl.load_workbook(io.BytesIO(b))

def build_records():
    """修复记录＝基线 7822573 与现值的确定性差分（可复跑、不依赖首次运行内存态）"""
    import csv as _csv, io
    recs = []
    # 必改1：交付卷1（HEAD 499行含拼多多L4 → 现498）
    hw = head_wb(D_V1)["变更申请明细"]
    for r in range(2, hw.max_row + 1):
        if str(hw.cell(r, 6).value) == "拼多多评价信息" and str(hw.cell(r, 2).value) == "L4新增":
            recs.append(["必改1", "交付/L4L5变更申请_第2.2批_卷1.xlsx", f"基线序{hw.cell(r,1).value}行",
                         "L4新增|拼多多评价信息|tbl_pdd_reviews｜基线499行(50L4+449L5)",
                         "整行删除；序号自1起重编 1..498（49L4+449L5）",
                         "ADJ-116 商品评价不新建；真源=跨域面@0027bc0（498行，本席逐格全等断言）"])
    # 必改1：交付L3
    recs.append(["必改1", "交付/L3变更申请_第2.2批.xlsx", "基线第3行",
                 "新增|零售|电商运营|商品评价｜基线3数据行", "整行删除；2数据行",
                 "ADJ-116；真源=跨域面@0027bc0（2行，逐格全等断言）"])
    # 必改2/3/4：卷2 两路径
    for path, tag in [(D_V2, "交付"), (F_V2, "跨域")]:
        hw = head_wb(path)["变更申请明细"]
        pdd = [(hw.cell(r, 1).value, hw.cell(r, 10).value) for r in range(2, hw.max_row + 1)
               if str(hw.cell(r, 6).value) == "拼多多评价信息"]
        recs.append(["必改2", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx",
                     f"基线序{'/'.join(str(a) for a,_ in pdd)}（15行L5新增）",
                     "拼多多评价信息 15 行 L5：" + ",".join(str(b) for _, b in pdd),
                     "整段删除；序号自1起重编 1..475",
                     "R-N35：其 L4 行已判不建（ADJ-116），孤儿 L5 同删"])
        cw = head_wb(path)["填写说明"]
        recs.append(["必改4", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", "填写说明!A15（C条）",
                     cw.cell(15, 1).value,
                     "本批：按库实例出行 L4 49 行 / L5 956 行；按表名去重 L4 49 行 / L5 356 行（L5 去重口径为回炉时点快照，未随本轮重算）",
                     "补行后重算：卷1 449＋卷2 475＋卷3 32＝956；49 L4 各持独立表名（卷1 实算）；QC R2 必改9"])
    for path, tag in [(D_V1, "交付"), (F_V1, "跨域")]:
        cw = head_wb(path)["填写说明"]
        recs.append(["必改4", f"{tag}/L4L5变更申请_第2.2批_卷1.xlsx", "填写说明!A15（C条）",
                     cw.cell(15, 1).value,
                     "本批：按库实例出行 L4 49 行 / L5 956 行；按表名去重 L4 49 行 / L5 356 行（L5 去重口径为回炉时点快照，未随本轮重算）",
                     "必改4 位置列＝卷1/卷2 填写说明，两路径同改；补行后重算 449+475+32=956"])
    for l4, en, newn, desc in NAMES14:
        old = OLDNAME_EXPECT[(l4, en)]
        recs.append(["必改3", "交付+跨域/L4L5变更申请_第2.2批_卷2.xlsx", f"{l4}｜{en}｜L5逻辑属性名称（两路径同改）",
                     old, newn, f"QC R2 必改8：抄存档原值含禁用符号；值说明「{desc}」移入变更原因说明（R-N33 原因列记最终名称）"])
    # 必改5：卷3 新增（文件级＋32行逐行）
    recs.append(["必改5", "交付/L4L5变更申请_第2.2批_卷3.xlsx（新增件·包内第11件）", "整件",
                 "(基线无此件)", "新建：变更申请明细/填写说明/移出至暂缓 三sheet与卷1/卷2同构；DV 3项 sqref B2:B500/C2:C500/D2:D500",
                 "容量 1005>2×499=998 ⇒ 两卷装不下（议题第四节）；ADJ-126·R-N34 字段面已采→补行，不转暂缓"])
    for row in ROWS32:
        db, tb = {e[0]: (e[2], e[1]) for e in ENT}[row[5]]
        recs.append(["必改5", "交付/L4L5变更申请_第2.2批_卷3.xlsx", f"序{row[0]}",
                     "(无此行)", f"{'|'.join('' if v is None else str(v) for v in row)}",
                     f"S1存档切片 {db}.{tb}.{row[9]}；宿主L4={row[5]}（L4新增行在卷1，同包跨卷 R-N35）"])
    # 必改6：暂缓清单
    hlines = head_bytes(F_HOLD).split(b"\n")
    tgt = [b"sb_mb_dq_r", b"sb_org_mb_r", b"sys_region_department", b"bs_pro_keyword_seg_rel"]
    dropped = [ln for ln in hlines if any(t + b"," in ln for t in tgt) and "字段清单未采集".encode() in ln]
    recs.append(["必改6", "跨域产物/暂缓清单_字段未采集.csv", "；".join(ln.decode("utf-8").split(",")[1] for ln in dropped),
                 f"{len(dropped)}行「字段清单未采集」登记（基线{len(hlines)}物理行）",
                 "删除4行；其余行与 760340b 相比仅减 4",
                 "ADJ-126：S1 存档实测 4 表字段已采（4/11/4/13），登记与事实相反（R-U20）"])
    # 必改7：S5
    for tbl, old, new in [("sb_mb_dq_r", "4.不过（纯系统执行态/无业务主体）", "4.通过（一条记录＝某模板在某地区启用，业务可识别实例成立）"),
                          ("sys_region_department", "4.不过（纯系统执行态/无业务主体）", "4.通过（一条记录＝某部门归某区域，业务可识别实例成立）")]:
        recs.append(["必改7", "跨域产物/S5_L4回炉判定_第2.2批.csv", f"L4名={tbl}｜段2六问逐项实测 第4问",
                     old, new, "QC R2 必改7：与其自身「保留」结论冲突；只改说明列，判定列（新结论=保留）零改动"])
    # R3 返工 delta（前值＝QC 判 FAIL 的缺陷态 R3BASE=8a12f0e，禁手填）
    for p, tag in [(D_V2, "交付"), (F_V2, "跨域")]:
        import subprocess as _sp
        _b = _sp.run(["git", "show", f"{R3BASE}:{p}"], capture_output=True).stdout
        _w = openpyxl.load_workbook(io.BytesIO(_b))["变更申请明细"]
        ns = [_w.cell(r, 1).value for r in range(2, _w.max_row + 1)]
        bads = [i for i in range(len(ns)) if ns[i] != i + 1]
        cur = load(p)["变更申请明细"]
        cn = [cur.cell(r, 1).value for r in range(2, cur.max_row + 1)]
        recs.append(["必改2·R3返工", f"{tag}/L4L5变更申请_第2.2批_卷2.xlsx", "变更申请明细!A列",
                     f"序号 {ns[0]}..{ns[bads[0] - 1]} 断点后 {ns[bads[0]]}..{ns[-1]}（n={len(ns)}，max={max(ns)}）" if bads else f"序号 1..{len(ns)} 连续",
                     f"序号 1..{len(cn)} 连续全数值" if cn == list(range(1, len(cn) + 1)) else "仍不连续（异常）",
                     "QC R3 必改1（R-N26）；首轮删行后漏调 renumber，A19 逃逸面已补进 verify()"])
    _b = _sp.run(["git", "show", f"{R3BASE}:{D_L3}"], capture_output=True).stdout
    _w = openpyxl.load_workbook(io.BytesIO(_b))["L3变更申请明细"]
    _cur = load(D_L3)["L3变更申请明细"]
    for r in range(1, max(_w.max_row, _cur.max_row) + 1):
        for c in range(1, max(_w.max_column, _cur.max_column) + 1):
            a, b = _w.cell(r, c).value, _cur.cell(r, c).value
            if a != b:
                recs.append(["必改1·R3返工", "交付/L3变更申请_第2.2批.xlsx", f"L3变更申请明细!{_cur.cell(r, c).coordinate}",
                             str(a), str(b),
                             "QC R3 必改2：首轮在旧交付件删行未按真源 0027bc0 重出该行（A20 逃逸面已补进 verify()）；按真源逐格补齐"])
    return recs

def write_records():
    recs = build_records()
    buf = io.StringIO()
    w = _csv.writer(buf, lineterminator="\n")
    w.writerow(["必改项", "表件", "位置", "前值", "后值", "字段证据"])
    for x in recs:
        w.writerow(x)
    open(FIXLOG, "w", encoding="utf-8", newline="").write(buf.getvalue())
    return len(recs)

# ================= 验收断言（⑤验收 1–10，实测值输出） =================
def verify():
    out = {}
    def cnt(path):
        wb = load(path); ws = wb["变更申请明细"]
        l4 = sum(1 for r in range(2, ws.max_row + 1) if str(ws.cell(r, 2).value) == "L4新增")
        l5 = sum(1 for r in range(2, ws.max_row + 1) if str(ws.cell(r, 2).value) == "L5新增")
        return wb, ws, l4, l5
    # 1 行数闭合
    wb1, ws1, l4_1, l5_1 = cnt(D_V1)
    wb2, ws2, l4_2, l5_2 = cnt(D_V2)
    wb3, ws3, l4_3, l5_3 = cnt(D_V3)
    wl3 = load(D_L3)["L3变更申请明细"]
    n_l3 = sum(1 for r in range(2, wl3.max_row + 1) if wl3.cell(r, 1).value)
    out["1行数闭合"] = {"卷1": [l4_1, l5_1, ws1.max_row - 1], "卷2": [l4_2, l5_2, ws2.max_row - 1],
                        "卷3": [l4_3, l5_3, ws3.max_row - 1], "L3件": n_l3}
    assert (l4_1, l5_1, ws1.max_row - 1) == (49, 449, 498)
    assert (l4_2, l5_2, ws2.max_row - 1) == (0, 475, 475)
    assert (l4_3, l5_3, ws3.max_row - 1) == (0, 32, 32)
    assert n_l3 == 2
    assert 498 + 475 + 32 + 2 == 1005 + 2
    # 2 孤儿L5=0（判据＝同包跨卷）
    l4set = set()
    for ws in (ws1, ws2, ws3):
        for r in range(2, ws.max_row + 1):
            if str(ws.cell(r, 2).value) == "L4新增":
                l4set.add(str(ws.cell(r, 6).value))
    orph = []
    for ws in (ws1, ws2, ws3):
        for r in range(2, ws.max_row + 1):
            if str(ws.cell(r, 2).value) == "L5新增" and str(ws.cell(r, 6).value) not in l4set:
                orph.append(str(ws.cell(r, 6).value))
    # 豁免：存量 L4 属性新增行（QC R1/R2 已裁「不属本簇」PASS 面）＝与基线同 L4 同行数全等，否则即新增孤儿
    import collections
    base_cnt = collections.Counter()
    hl4_all = set()
    hws_by = {}
    for p in (D_V1, D_V2):
        hws = head_wb(p)["变更申请明细"]
        hws_by[p] = hws
        for r in range(2, hws.max_row + 1):
            if str(hws.cell(r, 2).value) == "L4新增":
                hl4_all.add(str(hws.cell(r, 6).value))
    for p in (D_V1, D_V2):
        hws = hws_by[p]
        for r in range(2, hws.max_row + 1):
            if str(hws.cell(r, 2).value) == "L5新增" and str(hws.cell(r, 6).value) not in hl4_all:
                base_cnt[str(hws.cell(r, 6).value)] += 1
    cur_cnt = collections.Counter(orph)
    out["2孤儿L5"] = {"现存(非本包L4新增)": dict(cur_cnt),
                      "存量L4豁免(基线同数)": dict(base_cnt),
                      "新增孤儿": {k: v - base_cnt.get(k, 0) for k, v in cur_cnt.items() if v > base_cnt.get(k, 0)},
                      "已消孤儿": {k: v - cur_cnt.get(k, 0) for k, v in base_cnt.items() if v > cur_cnt.get(k, 0)}}
    assert cur_cnt == base_cnt, f"孤儿集与基线不等：现{dict(cur_cnt)} 基线{dict(base_cnt)}"
    # 3 拼多多归零
    hits = []
    for wb, name in [(wb1, "卷1"), (wb2, "卷2"), (wb3, "卷3"), (load(D_L3), "L3")]:
        for sn in wb.sheetnames:
            for row in wb[sn].iter_rows():
                for c in row:
                    if c.value and isinstance(c.value, str) and any(k in c.value for k in ("tbl_pdd_reviews", "拼多多评价信息", "商品评价")):
                        hits.append((name, sn, c.coordinate))
    out["3拼多多命中"] = hits
    assert not hits
    # 4 补行闭合＋顺序全等
    seq = {}
    for r in range(2, ws3.max_row + 1):
        seq.setdefault(str(ws3.cell(r, 6).value), []).append(str(ws3.cell(r, 10).value))
    ok4 = {}
    for l4, tb, db, n, *_ in ENT:
        want = [x[0] for x in S1[tb]]
        ok4[l4] = {"实测": len(seq[l4]), "应补": n, "顺序全等": seq[l4] == want}
        assert len(seq[l4]) == n and seq[l4] == want
    out["4补行闭合"] = ok4
    # 5 暂缓清单销项
    cur = open(F_HOLD, "rb").read()
    hlines = head_bytes(F_HOLD).split(b"\n")
    tgt = [b"sb_mb_dq_r", b"sb_org_mb_r", b"sys_region_department", b"bs_pro_keyword_seg_rel"]
    dropped = [ln for ln in hlines if any(t + b"," in ln for t in tgt) and "字段清单未采集".encode() in ln]
    keep = [ln for ln in hlines if ln not in dropped]
    exact = (cur == b"\n".join(keep))
    hit5 = [t.decode() for t in tgt if (t + b",") in cur]
    out["5暂缓清单"] = {"4表命中": hit5, "仅减4且其余逐字节相等": exact,
                        "数据行": len([x for x in cur.split(b"\n")[1:] if x.strip()])}
    assert not hit5 and exact
    # 6 R-N21 三段查重（对在册同L4＝卷1/卷2同L4既有L5行＋32行互查）
    seg_hits = []
    existing = {}
    for ws in (ws1, ws2):
        for r in range(2, ws.max_row + 1):
            if str(ws.cell(r, 2).value) == "L5新增":
                existing.setdefault(str(ws.cell(r, 6).value), set()).update(
                    {str(ws.cell(r, 9).value), str(ws.cell(r, 10).value)})
    seen = {}
    for row in ROWS32:
        l4, cn, en = row[5], row[8], row[9]
        ex = existing.get(l4, set())
        for v in (cn, en):
            if v in ex:
                seg_hits.append((l4, v, "存量同L4"))
        s = seen.setdefault(l4, {"整串": set(), "剥注释": set(), "英文名": set()})
        if cn in s["整串"] or en in s["英文名"] or cn.split("(")[0] in s["剥注释"]:
            seg_hits.append((l4, cn, "同L4互查"))
        s["整串"].add(cn); s["英文名"].add(en); s["剥注释"].add(cn.split("(")[0])
    out["6R-N21三段查重命中"] = seg_hits
    out["6口径"] = "三段＝整串/剥注释/英文名，按同L4分组对存量同L4属性与32行组内互查（跨实体同名属性不在查重面）"
    assert not seg_hits
    # 7 名称纯度（32行）
    bad7 = [(row[0], row[8]) for row in ROWS32 if any(ch in str(row[8]) for ch in "()（）/；")]
    out["7名称纯度违例"] = bad7
    assert not bad7
    # 8 两路径一致（逐格）
    def cmp_wb(pa, pb, sheets):
        d = 0
        A, B = load(pa), load(pb)
        for sn in sheets:
            wa, wbk = A[sn], B[sn]
            mr = max(wa.max_row, wbk.max_row); mc = max(wa.max_column, wbk.max_column)
            for r in range(1, mr + 1):
                for c in range(1, mc + 1):
                    if wa.cell(r, c).value != wbk.cell(r, c).value:
                        d += 1
        return d
    d1 = cmp_wb(D_V1, F_V1, ["变更申请明细", "填写说明", "移出至暂缓"])
    d2 = cmp_wb(D_V2, F_V2, ["变更申请明细", "填写说明", "移出至暂缓"])
    out["8两路径逐格差异"] = {"卷1": d1, "卷2": d2}
    assert d1 == 0 and d2 == 0
    # 卷3 与卷1/卷2 同构（sheet 集＋填写说明＋移出至暂缓 逐格）
    wb2f = load(D_V2)
    same3 = {"sheet集": wb3.sheetnames == wb2f.sheetnames}
    for sn in ("填写说明", "移出至暂缓"):
        A, B = wb3[sn], wb2f[sn]
        same3[sn] = all(A.cell(r, c).value == B.cell(r, c).value
                        for r in range(1, max(A.max_row, B.max_row) + 1)
                        for c in range(1, max(A.max_column, B.max_column) + 1))
    out["卷3同构"] = same3
    assert all(same3.values())
    # A19（QC R3 逃逸面补）：逐卷逐路径 序号==1..n 连续全数值
    a19 = {}
    for p in (D_V1, F_V1, D_V2, F_V2, D_V3):
        wsx = load(p)["变更申请明细"]
        ns = [wsx.cell(r, 1).value for r in range(2, wsx.max_row + 1)]
        ok = ns == list(range(1, len(ns) + 1)) and all(isinstance(x, (int, float)) for x in ns)
        a19[os.path.basename(p) + ("@交付" if p.startswith(DEL) else "@跨域")] = "连续1..%d✓" % len(ns) if ok else f"断点：{ns[:3]}...{ns[-3:]}"
        assert ok, f"A19 失败 {p}"
    out["A19序号连续性"] = a19
    # A20（QC R3 逃逸面补）：交付L3 与真源 0027bc0 逐格比对
    d3 = cmp_wb(D_L3, F_L3, ["L3变更申请明细", "填写说明", "L3识别原则"])
    out["A20交付L3对真源逐格差异"] = d3
    assert d3 == 0, f"A20 失败：交付L3 对真源差异 {d3} 格"
    # C条（必改4）5 处全在位：卷1/卷2 两路径＋卷3
    cnew = "按库实例出行 L4 49 行 / L5 956 行"
    cold = "L4 50 行 / L5 767 行"
    cc = {}
    for p in (D_V1, F_V1, D_V2, F_V2, D_V3):
        v = str(load(p)["填写说明"].cell(15, 1).value)
        cc[os.path.basename(p) + ("@交付" if p.startswith(DEL) else "@跨域")] = {
            "新值在位": cnew in v, "旧值残留": cold in v}
        assert cnew in v and cold not in v
    out["C条5处"] = cc
    # 9+结构补充：DV 同构
    out["DV"] = {os.path.basename(p): [str(dv.sqref) for dv in load(p)["变更申请明细"].data_validations.dataValidation]
                 for p in (D_V1, D_V2, D_V3)}
    assert all(len(v) == 3 for v in out["DV"].values())
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    import io
    import csv as _csv
    if mode == "run":
        pre_md5 = {p: md5(p) for p in [D_V1, D_V2, D_V3] if os.path.exists(p)}
        fix_d_v1(); fix_d_l3(); fix_v2(D_V2, "交付"); fix_v2(F_V2, "跨域"); fix_d_v3(); fix_hold(); fix_s5(); fix_v1_c(D_V1, "交付"); fix_v1_c(F_V1, "跨域")
        post_md5 = {p: md5(p) for p in [D_V1, D_V2, D_V3] if os.path.exists(p)}
        print(json.dumps({"mode": mode, "本轮变更处数": len(changes),
                          "三卷md5_本轮前": pre_md5, "三卷md5_本轮后": post_md5}, ensure_ascii=False, indent=1))
    elif mode == "record":
        n = write_records()
        print(f"修复记录重建：{n} 条 → {FIXLOG}")
    elif mode == "verify":
        verify()
    elif mode == "idem":
        r1 = json.loads(subprocess_run_capture(["python3", __file__, "run"]))
        n_recs = write_records()
        v = verify()
        md5_run1 = {p: md5(p) for p in [D_V1, D_V2, D_V3]}
        r2 = json.loads(subprocess_run_capture(["python3", __file__, "run"]))
        md5_run2 = {p: md5(p) for p in [D_V1, D_V2, D_V3]}
        doc = {"基线commit": BASELINE, "修复记录条数": n_recs,
               "首轮run": r1, "复跑run": {"本轮变更处数": r2["本轮变更处数"]},
               "三卷md5_首跑后": md5_run1, "三卷md5_复跑后": md5_run2,
               "幂等成立": md5_run1 == md5_run2 and r2["本轮变更处数"] == 0,
               "验收断言": v}
        open(RUNJSON, "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(json.dumps({"幂等成立": doc["幂等成立"], "修复记录条数": n_recs,
                          "复跑变更处数": r2["本轮变更处数"]}, ensure_ascii=False))
    else:
        raise SystemExit(f"未知 mode {mode}")
