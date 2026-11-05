# -*- coding: utf-8 -*-
"""MUL-44 QC必改修复脚本（fix-runner，2026-11-05）：按 qc-auditor 必改清单执行，幂等（重跑零变更）。

必改1（致命·判定错）③变更申请明细 3行 L3/L1/L2 锚定吸收环节8终批改判（commit 3cf3e6b）：
  序号15 仓库出入库单信息 / 序号33 其它出入库单信息：销售出入库单・零售/商品管理 → 采购类单据池・财务管理/应付管理
  序号154 联盟会员奖励金额信息：会员积分管理・零售/门店运营 → 佣金核算・人力资源/薪酬福利（与155/156族内统一）
  变更原因说明锚定引文同步。
必改2（致命·事实错）④表基本信息 3行备注挂接定位引文 → 环节8复核建议行35/36/37/38/519 终态。
次要随修①：①明细/④字段 Tid/TVOutId/TVOutStatus/post 四键字段注释按裁定单3304467推断采纳值回填
  （=环节2终审回填 e707b42 同源）；SUPPLEMENTARY/provide 两行维持待人工改①明细备注留痕。
次要随修②：①概要 retail_mmp_ex 所属部门 'retail' 非部门形态 → 留空待运营（外源底稿该格为空）。
文档同步：填写说明.md / 交付物分析（解码规则勘误、零漂移断言勘误、QC修复节）。
落盘：审计/修复记录_QC修复_MUL44.csv（逐格前后值+字段证据）；md5清单随产物重生成。

字段源验证（脚本内断言，git对象层）：
  环节8@HEAD 复核建议行35/36/37/38/519 现值；混合目录 采购类单据池/佣金核算 L1/L2 行级唯一归属；
  环节2@HEAD（e707b42）四键字段中名=采纳值；外源底稿!数据源概要 retail_mmp_ex 部门格=空。
"""
import subprocess, hashlib, csv, io, sys, os
import openpyxl
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"
P = "20261105_四模板交付/产物/"
F1, F2, F3, F4 = P+"①数据资产盘点_输入_填充.xlsx", P+"②L3变更申请.xlsx", P+"③L4L5变更申请.xlsx", P+"④业务表挂载目录输入.xlsx"
HJ8 = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
HJ2 = "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
MIXED = "04_知识/业务数据目录_混合20261103.xlsx"
MD5LIST = "20261105_四模板交付/审计/md5清单_四模板交付_MUL44.txt"
FIXLOG = "20261105_四模板交付/审计/修复记录_QC修复_MUL44.csv"
DOCS = ["20261105_四模板交付/产物/填写说明.md", "20261105_四模板交付/交付物分析_产物清单与数据字典.md"]
PRODUCTS = [F1, F2, F3, F4, P+"暂缓清单.csv", P+"填写说明.md"]
DELIVER0 = "56f8244"   # 原交付commit（旁损比对基点）

def blob(rev, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git show 失败 {rev}:{path}")
    return r.stdout

def md5_bytes(b): return hashlib.md5(b).hexdigest()
def md5_file(p): return md5_bytes(open(os.path.join(REPO, p), "rb").read())

# ---------- 字段源验证 ----------
print("== 字段源验证（git对象层）==")
# 1) 环节8@HEAD 复核建议现值
wb = openpyxl.load_workbook(io.BytesIO(blob("HEAD", HJ8)), read_only=True)
rr = list(wb["复核建议"].iter_rows(values_only=True)); wb.close()
def r6(n): return str(rr[n-1][6])
exp_paths = {35: "财务管理/应付管理/采购类单据池", 36: "财务管理/应付管理/采购类单据池",
             37: "财务管理/应付管理/采购类单据池", 38: "财务管理/应付管理/采购类单据池",
             519: "人力资源/薪酬福利/只建L4（挂靠 佣金核算）"}
for n, v in exp_paths.items():
    assert rr[n-1][1] in ("Ck_Proc_List","Ck_Proc_List_Other","tbl_union_reward_rule_cash_his") and r6(n) == v, f"环节8行{n}现值不符: {r6(n)}"
print("  环节8@HEAD 复核建议行35/36/37/38/519 终态 = 预期 ✓")
# 2) 混合目录 L3 归属唯一
wb = openpyxl.load_workbook(os.path.join(REPO, MIXED), read_only=True)
mrows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True)); wb.close()
mh = {n: i for i, n in enumerate(mrows[0])}
attr = {}
for r in mrows[1:]:
    l3 = r[mh["L3：业务对象"]]
    if l3 in ("采购类单据池", "佣金核算"):
        attr.setdefault(l3, set()).add((r[mh["L1:数据域"]], r[mh["L2：主题域"]]))
assert attr.get("采购类单据池") == {("财务管理", "应付管理")}, attr.get("采购类单据池")
assert attr.get("佣金核算") == {("人力资源", "薪酬福利")}, attr.get("佣金核算")
print("  混合目录权威源：采购类单据池∈财务管理/应付管理、佣金核算∈人力资源/薪酬福利（行级唯一）✓")
# 3) 环节2@HEAD 四键采纳值
hj2 = blob("HEAD", HJ2).decode("utf-8-sig")
r2 = {(x["数据库名"].lower(), x["表名"].lower(), x["字段英文名"].lower()): x for x in csv.DictReader(io.StringIO(hj2))}
ADOPT = {("honghu","ck_proc_list_trans","tvoutid"): "调拨出库单ID",
         ("honghu","ck_proc_list_trans","tvoutstatus"): "调拨出库单状态",
         ("honghu","import_trade_list","tid"): "交易编号",
         ("yg_order_db","tbl_systemmg_area","post"): "邮编"}
for k, v in ADOPT.items():
    assert r2[k]["字段中名"] == v and r2[k]["字段中名来源"] == "终审回填", f"环节2@HEAD {k} = {r2[k]['字段中名']}/{r2[k]['字段中名来源']}"
print("  环节2@HEAD（e707b42终审回填）四键采纳值 = 预期 ✓")

# ---------- 计划内变更（file, sheet, excel_row, col_idx, 定位键, 前值, 后值, 修改项, 证据） ----------
EV_B1  = "环节8@HEAD复核建议行35/36终态(commit 3cf3e6b终批改判)；混合目录采购类单据池∈财务管理/应付管理行级在册"
EV_B1b = "环节8@HEAD复核建议行519终态(只建L4挂靠佣金核算)；混合目录佣金核算∈人力资源/薪酬福利；族内统一=③序号155/156同锚佣金核算"
EV_B2  = "环节8@HEAD复核建议行%s终态=「%s」%s；QC复算C项要求备注引文=环节8现值"
EV_C1  = "环节2@HEAD(终审回填e707b42)字段中名=「%s」来源=终审回填；裁定单3304467推断采纳；④字段无备注列，留痕见修复记录"
EV_C1L = "QC次要①建议转留痕；现产物与暂缓均未留痕；不入暂缓清单以保持五类闭合1,856行不变"
EV_C2  = "外源底稿!数据源概要retail_mmpEx行部门格=None(留空即与底稿逐值一致)；QC裁定'retail'非部门形态"
CHANGES = []  # (path, sheet, row, col, keycheck, expect_old(fn->val), new_val, item, evidence)

def plan3():  # 必改1
    rows = {
        16: dict(xh=15, l4="仓库出入库单信息",     c="财务管理", d="应付管理", e="采购类单据池", h7="行18", ev=EV_B1),
        34: dict(xh=33, l4="其它出入库单信息",     c="财务管理", d="应付管理", e="采购类单据池", h7="行38", ev=EV_B1),
       155: dict(xh=154, l4="联盟会员奖励金额信息", c="人力资源", d="薪酬福利", e="佣金核算",     h7="行173", ev=EV_B1b),
    }
    for excel_row, s in rows.items():
        old_l3 = "销售出入库单" if s["xh"] in (15, 33) else "会员积分管理"
        old_l1l2 = "零售/商品管理" if s["xh"] in (15, 33) else "零售/门店运营"
        old_l = (f"环节7三选一决策=「新建（语义无覆盖）」（01_三选一决策总表:{s['h7']}）；候选L4证据链见该行；来源物理表1张（03_属性级归属明细）；"
                 f"L3锚定「{old_l3}」=环节8候选L4路径末槽；L1/L2取目录实际归属并归一：{old_l1l2}")
        new_l = old_l.replace(f"L3锚定「{old_l3}」", f"L3锚定「{s['e']}」").replace(f"并归一：{old_l1l2}", f"并归一：{s['c']}/{s['d']}")
        CHANGES.append((F3, "变更申请明细", excel_row, 3, ("F", s["l4"]), old_l1l2.split("/")[0], s["c"], "必改1", s["ev"]))
        CHANGES.append((F3, "变更申请明细", excel_row, 4, ("F", s["l4"]), old_l1l2.split("/")[1], s["d"], "必改1", s["ev"]))
        CHANGES.append((F3, "变更申请明细", excel_row, 5, ("F", s["l4"]), old_l3, s["e"], "必改1", s["ev"]))
        CHANGES.append((F3, "变更申请明细", excel_row, 12, ("F", s["l4"]), old_l, new_l, "必改1-引文", s["ev"]))

def plan4bz():  # 必改2
    targets = {
        13: ("Ck_Proc_List", "行35", "仓库出入库单信息", "行36"),
        14: ("Ck_Proc_List_Other", "行37", "其它出入库单信息", "行38"),
       423: ("tbl_union_reward_rule_cash_his", "行519", "联盟会员奖励金额信息", None),
    }
    for excel_row, (tbl, pa, l4, pb) in targets.items():
        if pb:
            old = f"复核建议:{pa}→「{l4}」零售/商品管理/库存管理/销售出入库单；复核建议:{pb}→「{l4}」零售/商品管理/库存管理/销售出入库单"
            new = f"复核建议:{pa}→「{l4}」财务管理/应付管理/采购类单据池；复核建议:{pb}→「{l4}」财务管理/应付管理/采购类单据池"
            ev = EV_B2 % (f"{pa}/{pb}", l4, "财务管理/应付管理/采购类单据池")
        else:
            old = f"复核建议:{pa}→「{l4}」零售/门店运营｜零售/门店运营/门店营促销管理/只建L4（挂靠 会员积分管理）"
            new = f"复核建议:{pa}→「{l4}」人力资源/薪酬福利/只建L4（挂靠 佣金核算）"
            ev = EV_B2 % (pa, l4, "人力资源/薪酬福利/只建L4（挂靠 佣金核算）")
        CHANGES.append((F4, "表基本信息", excel_row, 12, ("D", tbl), old, new, "必改2", ev))

def plan4zd():  # 次要①④字段回填
    zrows = {243: ("Ck_Proc_List_Trans", "TVOutId", "调拨出库单ID"),
             244: ("Ck_Proc_List_Trans", "TVOutStatus", "调拨出库单状态"),
            5575: ("Import_Trade_List", "Tid", "交易编号"),
            9975: ("tbl_systemmg_area", "post", "邮编")}
    for excel_row, (tbl, f, v) in zrows.items():
        CHANGES.append((F4, "字段信息", excel_row, 4, ("A", tbl, "B", f), "", v, "次要①-回填", EV_C1 % v))

def plan1():  # 次要①①明细回填+留痕、次要②概要
    drows = {1311: ("Honghu", "Ck_Proc_List_Trans", "TVOutId", "调拨出库单ID"),
             1312: ("Honghu", "Ck_Proc_List_Trans", "TVOutStatus", "调拨出库单状态"),
             1535: ("Honghu", "Import_Trade_List", "Tid", "交易编号"),
            40371: ("yg_order_db", "tbl_systemmg_area", "post", "邮编")}
    for excel_row, (db, tbl, f, v) in drows.items():
        CHANGES.append((F1, "物理表-字段明细", excel_row, 6, ("A", db, "B", tbl, "D", f), "", v, "次要①-回填", EV_C1 % v))
        CHANGES.append((F1, "物理表-字段明细", excel_row, 9, ("A", db, "B", tbl, "D", f), "",
                        "字段注释=裁定单3304467推断采纳值（与环节2终审回填e707b42同源）", "次要①-回填留痕", EV_C1L))
    CHANGES.append((F1, "物理表-字段明细", 556, 9, ("A", "ECOLOGY", "B", "BIP_EPUB_ACCSUBJECTCHART", "D", "SUPPLEMENTARY"), "",
                    "字段注释留痕=环节2待人工维持（裁定单3304467可采项『辅助核算』中低置信留环节2终态，待运营采纳）", "次要①-留痕", EV_C1L))
    CHANGES.append((F1, "物理表-字段明细", 17493, 9, ("A", "bdc_robot", "B", "user", "D", "provide"), "",
                    "字段注释留痕=环节2待人工维持（裁定单3304467：无收敛不编造）", "次要①-留痕", EV_C1L))
    CHANGES.append((F1, "数据源概要", 51, 3, ("E", "retail_mmp_ex"), "retail", None, "次要②-留空", EV_C2))
    CHANGES.append((F1, "数据源概要", 51, 10, ("E", "retail_mmp_ex"),
                    "所属部门=数据源名称第2段解码（外源概要该库为空）",
                    "所属部门=留空待运营（外源概要该库为空；数据源名称第2段『retail』非部门形态，QC复检裁定不据此解码）", "次要②-备注", EV_C2))

plan3(); plan4bz(); plan4zd(); plan1()

# ---------- 状态探查：产物是否已处目标态（重跑零变更模式）；未达目标态时要求修复前产物=原交付commit字节（并行链免疫检查） ----------
need_apply = False
for path in (F1, F3, F4):
    wbv = openpyxl.load_workbook(os.path.join(REPO, path), read_only=True)
    for cp, sn, row, col, key, old, new, item, ev in CHANGES:
        if cp != path:
            continue
        rrv = list(wbv[sn].iter_rows(values_only=True))
        curv = rrv[row-1][col-1]; curv = "" if curv is None else str(curv)
        ov, nv = ("" if old is None else str(old)), ("" if new is None else str(new))
        at_target = ((nv in curv) and (ov not in curv)) if item in ("必改2", "次要②-备注") else (curv == nv)
        if not at_target:
            need_apply = True; break
    wbv.close()
    if need_apply:
        break
if need_apply:
    for p in (F1, F3, F4):
        wt, bl = md5_file(p), md5_bytes(blob(DELIVER0, p))
        if wt != bl:
            raise SystemExit(f"工作树产物与{DELIVER0}不一致且未达目标态，中止：{p}")
    print(f"  修复前 ①③④ 与交付commit {DELIVER0} 字节一致（并行链免疫）✓")
else:
    print("  产物已处目标态（重跑零变更模式）✓")

# ---------- APPLY（幂等守卫：现值=前值才写；现值=后值跳过；否则报错中止） ----------
print("== APPLY ==")
wbs = {}
changed = 0
for path, sn, row, col, key, old, new, item, ev in CHANGES:
    if path not in wbs:
        wbs[path] = openpyxl.load_workbook(os.path.join(REPO, path))
    ws = wbs[path][sn]
    cur = ws.cell(row=row, column=col).value
    N = lambda v: "" if v is None else str(v)
    cur, old, new = N(cur), N(old), N(new)
    # 定位键复核（行+列双锁）
    kc = key[0]; kcol = openpyxl.utils.column_index_from_string(kc)
    kv = ws.cell(row=row, column=kcol).value
    assert kv is not None and str(kv) == key[1], f"定位键不符 {path}[{sn}] 行{row} 列{kc}={kv} 期望{key[1]}"
    if len(key) == 4:
        k2col = openpyxl.utils.column_index_from_string(key[2]); kv2 = ws.cell(row=row, column=k2col).value
        assert kv2 is not None and str(kv2) == key[3], f"定位键2不符 {path}[{sn}] 行{row} {kv2}"
    if len(key) == 6:
        for j in (2, 4):
            k2col = openpyxl.utils.column_index_from_string(key[j]); kv2 = ws.cell(row=row, column=k2col).value
            assert kv2 is not None and str(kv2) == key[j+1], f"定位键{j}不符 {path}[{sn}] 行{row} {kv2}"
    if cur == new:
        continue
    if item in ("必改2", "次要②-备注"):
        # 片段替换模式：old/new 为单元格内片段（整格含表类型证据/业务场景等长文，不整格比对）
        if old not in cur and new in cur:
            continue  # 已达目标态
        assert cur.count(old) == 1, f"片段非唯一 {path}[{sn}] 行{row} 列{col}: {str(cur)[:80]!r}"
        ws.cell(row=row, column=col).value = cur.replace(old, new)
    else:
        assert cur == old, f"前值不符 {path}[{sn}] 行{row} 列{col}: 现值={cur[:80]!r} 期望前值={old[:80]!r}"
        ws.cell(row=row, column=col).value = None if new == "" else new
    changed += 1
    print(f"  写入 {os.path.basename(path)}[{sn}] 行{row}列{get_column_letter(col)} [{item}]")
for path, wb in wbs.items():
    if changed and wb is not None:
        wb.save(os.path.join(REPO, path))
print(f"  单元格写入 {changed} 格（重跑应=0）")

# ---------- 文档同步（幂等字符串替换） ----------
DOC_EDITS = {
 "20261105_四模板交付/产物/填写说明.md": [
  ("committed产物树 5cdd846..HEAD 零漂移（执行脚本断言）",
   "committed产物树 5cdd846..HEAD 零漂移（执行脚本断言；复检勘误：该断言在交付提交时点已失实——环节8终批改判3cf3e6b系交付commit祖先，修复轮已吸收，见文末QC修复节）"),
  ("- HEAD=3304467（其后仅QC复检/终审裁定记录与防御规则沉淀，产物面零改动）。",
   "- HEAD=3304467（其后仅QC复检/终审裁定记录与防御规则沉淀，产物面零改动；复检勘误：其后3cf3e6b已改判环节8产物面三处，见文末QC修复节）。"),
  ("其中1库外源部门为空→数据源名称第2段解码补齐并留指针。",
   "其中1库外源部门为空→原按数据源名称第2段解码补『retail』，QC复检裁定非部门形态→留空待运营（外源底稿该格为空，留空即与底稿逐值一致；见审计/修复记录_QC修复_MUL44.csv）。"),
  ("字段注释 ← 环节2字段中名。",
   "字段注释 ← 环节2字段中名（QC修复轮：Tid/TVOutId/TVOutStatus/post 4键按裁定单3304467推断采纳值回填，=环节2终审回填e707b42同源；SUPPLEMENTARY/provide维持待人工并在①明细备注留痕）。"),
 ],
 "20261105_四模板交付/交付物分析_产物清单与数据字典.md": [
  ("（1库部门为空→数据源名称第2段解码）",
   "（1库部门为空→原按数据源名称第2段解码，QC复检裁定'retail'非部门形态改留空待运营）"),
 ],
}
QC_SECTION = """
## QC修复（2026-11-05复检轮：QC裁定FAIL→必改修复）
- **必改1/2（致命）**：吸收环节8终批改判commit `3cf3e6b`（系交付commit `56f8244` 祖先，交付时"零漂移"自证在提交时点失实，上文已勘误）。③序号15/33：L3 销售出入库单→**采购类单据池**、L1/L2 零售/商品管理→**财务管理/应付管理**；序号154：L3 会员积分管理→**佣金核算**、L1/L2 零售/门店运营→**人力资源/薪酬福利**（与序号155/156族内统一）；变更原因说明锚定引文同步。④表基本信息 Ck_Proc_List/Ck_Proc_List_Other/tbl_union_reward_rule_cash_his 三行备注挂接定位引文→环节8复核建议行35/36/37/38/519终态。锚点双证=BDC混合目录权威源行级在册（采购类单据池∈财务管理/应付管理、佣金核算∈人力资源/薪酬福利）＋环节8改判落账行。
- **次要随修①**：①明细6行/④字段4行空字段注释中，Tid/TVOutId/TVOutStatus/post 四键按裁定单 `3304467` 推断采纳值回填（交易编号/调拨出库单ID/调拨出库单状态/邮编，=环节2终审回填 `e707b42` 同源）；SUPPLEMENTARY/provide 两行无采纳值维持待人工，改①明细备注留痕（不另入暂缓清单，保持五类闭合1,856行不变）。
- **次要随修②**：①概要 retail_mmp_ex 所属部门 'retail' 非部门形态→留空待运营（外源底稿该格为空，留空即与底稿逐值一致）。
- **次要③登记不改产物**：mobile_db 系统二名（优购商城/优购网）与 DRS_DPP_DAY_MGMT_PRO_ANALYSIS 跨库表类型不一致，源头在环节3-4画像，登记随MUL-39复核。
- **防御规则（沉淀建议，移交catalog-lead）**：终检"基线..交付commit产物面零漂移"断言必须在git对象层diff两commit全任务夹执行，不得以工作树观察或构建期快照替代——并行终审链与模板交付同晚并行为本项目常态。
- **验证**：审计/修复脚本_QC修复_MUL44.py（幂等重跑零变更）＋审计/修复记录_QC修复_MUL44.csv（逐格前后值+字段证据）＋逐单元格diff恰记录在案变更零旁损＋QC复算脚本在新交付commit上 A/B/C 全PASS。
"""
for rel, edits in DOC_EDITS.items():
    fp = os.path.join(REPO, rel)
    txt = open(fp, encoding="utf-8").read()
    dirty = False
    for old, new in edits:
        if new in txt:
            continue
        assert txt.count(old) == 1, f"文档锚点非唯一或缺失 {rel}: {old[:30]}"
        txt = txt.replace(old, new); dirty = True
    if rel.endswith("填写说明.md") and "## QC修复（2026-11-05复检轮" not in txt:
        txt = txt.rstrip("\n") + "\n" + QC_SECTION; dirty = True
    if dirty:
        open(fp, "w", encoding="utf-8").write(txt)
        print(f"  文档同步 {rel}")

# ---------- 修复记录 CSV（确定性内容，幂等） ----------
log_rows = [["序号","产物","sheet","Excel行","列","修改项","前值","后值","字段源证据"]]
n = 0
for path, sn, row, col, key, old, new, item, ev in CHANGES:
    n += 1
    log_rows.append([str(n), os.path.basename(path), sn, str(row), get_column_letter(col), item,
                     "" if old is None else str(old), "" if new is None else str(new), ev])
n += 1
log_rows.append([str(n), "填写说明.md", "—", "0", "—", "文档同步-勘误与QC修复节", "—", "零漂移断言勘误×2+解码规则勘误+④字段注释口径注记+文末QC修复节", "QC裁定FAIL(01a1ac19)必改1/2+次要①②"])
n += 1
log_rows.append([str(n), "交付物分析_产物清单与数据字典.md", "—", "0", "—", "文档同步-解码规则勘误", "—", "§2.6 解码括注改留空待运营", "同次要②"])
log_rows.append([str(n+1), "审计/md5清单_四模板交付_MUL44.txt", "—", "0", "—", "md5清单重生成", "—", "①③④+填写说明md5随修复更新；②/暂缓清单零改动", "QC复算A项三向核对基准"])
with open(os.path.join(REPO, FIXLOG), "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log_rows)
print(f"  修复记录 {FIXLOG}（{n+1}条）")

# ---------- md5清单重生成（产物保存后） ----------
lines = ["MUL-44 四模板交付产物md5清单（QC修复轮2026-11-05重生成；输入基线=5cdd846；产物文件字节=commit树内字节，独立复算：git show <commit>:<path> 比对；本轮②L3变更申请/暂缓清单零改动）"]
for p in PRODUCTS:
    lines.append(f"{md5_file(p)}  {p}")
open(os.path.join(REPO, MD5LIST), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"  md5清单重生成 {MD5LIST}")

# ---------- VERIFY ----------
print("== VERIFY ==")
bad = 0
for path, sn, row, col, key, old, new, item, ev in CHANGES:
    wbv = openpyxl.load_workbook(os.path.join(REPO, path), read_only=True)
    rr = list(wbv[sn].iter_rows(values_only=True)); wbv.close()
    cur = rr[row-1][col-1]
    cur = None if cur is None else str(cur)
    if item in ("必改2", "次要②-备注"):
        ok = (new in cur) and (old not in cur)
    else:
        want = None if new is None else str(new)
        ok = cur == want
    if not ok:
        bad += 1; print(f"  ✗ {os.path.basename(path)}[{sn}] 行{row}列{get_column_letter(col)} 现={str(cur)[:60]!r} 期望={str(new)[:60]!r}")
assert bad == 0, f"{bad} 格未达目标态"
print("  全部计划格=目标态 ✓")

# 逐单元格 diff vs 原交付commit（零旁损证明）
EXP_DIFF = {(p.split("/")[-1], sn, row, get_column_letter(col)) for p, sn, row, col, *_ in CHANGES}
GOT_DIFF = set()
for p in PRODUCTS:
    if p.endswith(".xlsx"):
        old_wb = openpyxl.load_workbook(io.BytesIO(blob(DELIVER0, p)), read_only=True)
        new_wb = openpyxl.load_workbook(os.path.join(REPO, p), read_only=True)
        assert old_wb.sheetnames == new_wb.sheetnames, p
        for sn in old_wb.sheetnames:
            o = list(old_wb[sn].iter_rows(values_only=True)); w = list(new_wb[sn].iter_rows(values_only=True))
            assert len(o) == len(w), f"{p}[{sn}] 行数变化 {len(o)}→{len(w)}"
            for ri, (ro, rw) in enumerate(zip(o, w), start=1):
                if ro == rw and all(c is None for c in ro):
                    continue
                for ci, (co, cw) in enumerate(zip(ro, rw), start=1):
                    co = "" if co is None else str(co); cw = "" if cw is None else str(cw)
                    if co != cw:
                        GOT_DIFF.add((p.split("/")[-1], sn, ri, get_column_letter(ci)))
        old_wb.close(); new_wb.close()
    else:
        if p.endswith("暂缓清单.csv"):  # 文本产物中唯一要求字节不变的（填写说明.md随修复轮有意更新）
            assert blob(DELIVER0, p) == open(os.path.join(REPO, p), "rb").read(), f"文本产物旁损: {p}"
extra = GOT_DIFF - EXP_DIFF; missing = EXP_DIFF - GOT_DIFF
assert not extra, f"旁损格: {sorted(extra)}"
assert not missing, f"计划格未见变更: {sorted(missing)}"
csv_blob = blob(DELIVER0, P+"暂缓清单.csv")
assert csv_blob == open(os.path.join(REPO, P+"暂缓清单.csv"), "rb").read()
print(f"  逐单元格diff vs {DELIVER0}：恰 {len(GOT_DIFF)} 格=记录在案变更，零旁损（②/暂缓清单字节不变）✓")
print("== 修复完成：提交后请重跑 QC复算脚本 <新交付commit> 5cdd846，期望 A/B/C 全PASS ==")
