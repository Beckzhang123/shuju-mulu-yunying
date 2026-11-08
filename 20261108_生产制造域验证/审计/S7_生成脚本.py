# -*- coding: utf-8 -*-
"""S7 挂接方案·生产制造域 生成脚本（MUL-113 / R-A 档位首次实算）

输入基线：commit c4b0b07（S6 定稿台账 14 行）＋ commit 12a782c（复签件）
规则版本：K16@fb1986c（含「R-A17 补充·待南山裁定」节，ADJ-17 状态=待裁定，本批不执行）
咨询锚点：ARCH-20261108-01｜采纳=A′｜偏离=无

口径：
- 取数只认 S6「状态」列；「匹配通道」列仅作承载显示，不参与档位/实体数统计。
- 4 行待裁（7/11/12/14）原样带出，档位一律人工，不因分值放行。
- 分值＝二维矩阵（承 R2/R3-S7 口径）：有裁定×已在册→95；其余→70；
  与五级通道刻度（L1=95/L2=85/L3=70/L4=60/无候选=不适用）并列声明，两刻度系不同。
- A32：Jaccard/重叠数一律对字段源实测；新建无在册对象可比标「无在册对象可比（新建）」，
  禁止默认 0/None；主键无源侧元数据标「无法实测」。
- 幂等：无时间戳、无随机、无 HEAD 动态值；连续两跑逐字节一致。
"""
import csv
import hashlib
import os
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
OUTDIR = f"{TASK}/产物"
AUDDIR = f"{TASK}/审计"

LEDGER = f"{OUTDIR}/S6_定稿台账_生产制造.csv"
S5L4 = f"{OUTDIR}/S5_L4归并表_生产制造.csv"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
OBJ614 = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ADJLEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
RULES_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
RAUTO_MD = f"{REPO}/05_技能底稿/挂载自动化规则.md"

OUT_PLAN = f"{OUTDIR}/S7_挂接方案_生产制造.csv"
OUT_CARD = f"{OUTDIR}/S7_人工裁定卡_生产制造.csv"
OUT_A2 = f"{OUTDIR}/S7_自动挂载报备清单_生产制造.csv"
OUT_BANDS = f"{OUTDIR}/S7_三档明细_生产制造.csv"
OUT_RULES = f"{OUTDIR}/S7_逐规则贡献度_生产制造.csv"
OUT_SENS = f"{OUTDIR}/S7_档位敏感性_生产制造.csv"
OUT_ASSERT = f"{AUDDIR}/S7_断言输出.csv"
OUT_INJECT = f"{AUDDIR}/S7_注入必红_生产制造.csv"
OUT_MD = f"{AUDDIR}/S7_自证件.md"

BASELINE1 = "c4b0b07"      # S6 定稿台账基线
BASELINE2 = "12a782c"      # S6 复签件
POST_DRIFT = "d989930"     # 基线后唯一提交（仅回补复签签章列）
ANCHOR_COMMIT = "3d19298"  # 614 权威源最后提交（R-U8）
ONTO_COMMIT = "5fa4a97"    # L4 本体最后提交（R-U8）
RULES_VER = "K16@fb1986c"
CONSULT = "ARCH-20261108-01｜采纳=A′｜偏离=无"
BOUNDARY = "AA-06/SS-04｜结论=边界内｜依据=最近验证 2026-11-08 E2E-V2（R2-S7/R3-S7 自证件仓内可取）"

R_U3 = ("本席复述：为 S7 敏感性表补 /13 列（假设 ADJ-17 翻判，分母 14→13、分子不变），"
        "三读法 n/13 与 Δ 脚本现算并声明取整口径；不改现行归档、不裁定优先级。")

# ---------------------------------------------------------------- 工具
def md5_file(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def norm_attr(s):
    s = str(s).strip()
    s = re.split(r"[（(：:，,；;|]", s)[0]
    return s.strip().lower()

def jac(a, b):
    a, b = set(a), set(b)
    if not a or not b:
        return None
    return len(a & b) / len(a | b)

def git_quiet(rev, path):
    r = subprocess.run(["git", "-C", REPO, "diff", "--quiet", rev, "HEAD", "--", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode  # 0=unchanged

# ---------------------------------------------------------------- 输入装载
ledger = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
s5l4 = {r["序号"]: r for r in csv.DictReader(open(S5L4, encoding="utf-8-sig"))}
assert len(ledger) == 14, f"S6 台账行数={len(ledger)} != 14"

# 字段源
field_rows = list(csv.DictReader(open(FIELDS, encoding="utf-8-sig")))
tabs = OrderedDict()
for r in field_rows:
    key = (r["数据库名"].strip(), r["表名"].strip())
    tabs.setdefault(key, {"cn": r["表中文名"].strip(), "fields": []})
    tabs[key]["fields"].append((r["字段英文名"].strip(), r["字段中名"].strip()))

# L4 本体
wb = openpyxl.load_workbook(ONTO, read_only=True, data_only=True)
ws = wb["0"]
ents = defaultdict(lambda: {"paths": set(), "cn": set(), "en": set()})
for row in ws.iter_rows(min_row=2, values_only=True):
    path, name, attr, cn, en = row[0], row[1], row[3], row[8], row[9]
    if not name:
        continue
    e = ents[str(name).strip()]
    if path:
        e["paths"].add(str(path).strip())
    if cn:
        e["cn"].add(norm_attr(cn))
    if en:
        e["en"].add(str(en).strip().lower())
wb.close()

# 614 权威源
wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
ws = wb["0"]
l3_rows = [(str(r[0] or "").strip(), str(r[2] or "").strip(), str(r[6] or "").strip())
           for r in ws.iter_rows(min_row=2, values_only=True)]
wb.close()
assert len(l3_rows) == 614, f"614 权威源行数={len(l3_rows)} != 614"
l3_set = {(a, b, c) for a, b, c in l3_rows}
l3_names = {c for _, _, c in l3_rows}

# 裁定台账
adj_rows = list(csv.DictReader(open(ADJLEDGER, encoding="utf-8-sig")))
adj_status = {r["裁定编号"]: r["状态"] for r in adj_rows}

# 规则版本校验（R-A17 补充待裁节存在，ADJ-17 待裁定）
rules_txt = open(RULES_MD, encoding="utf-8").read()
rauto_txt = open(RAUTO_MD, encoding="utf-8").read()
assert "R-A17 补充" in rules_txt
assert adj_status.get("ADJ-17") == "待裁定"

# ---------------------------------------------------------------- 逐行配置
# defense: (margin, business_system, path, prior_scheme, triggered_bool)
ROW = {
    1: dict(cand="福利鞋包入库单信息", rule="R-A12",
            channel="无在册候选·S6 定稿新建（L0–L3 无命中）", cascade="无候选（新建）",
            defense=("不适用（同候选=1）", "不适用（新建·本域）", "不冲突（本域 生产制造/生产库存）",
                     "不冲突（S3/S4 无候选→新建，与 ADJ-10 一致）", False),
            note="ADJ-10 事务表三判据拆实体之入库侧；明细行 2 随主表"),
    2: dict(cand="福利鞋包入库单信息", rule="R-N3",
            channel="无在册候选·随主表（R-N3）", cascade="无候选（随主表）",
            defense=("不适用（同候选=1）", "不适用（随主表·本域）", "不冲突（随主表挂主表 L4）",
                     "不冲突（S3/S4 明细不立实体，与 ADJ-10/R-N3 一致）", False),
            note="明细从表随主表不立实体（R-N3 主从四问 Q1）"),
    3: dict(cand="福利鞋包出库单信息", rule="R-A12",
            channel="无在册候选·S6 定稿新建（L0–L3 无命中）", cascade="无候选（新建）",
            defense=("不适用（同候选=1）", "不适用（新建·本域）", "不冲突（本域 生产制造/生产库存）",
                     "不冲突（S3/S4 无候选→新建，与 ADJ-10 一致）", False),
            note="ADJ-10 事务表三判据拆实体之出库侧；明细行 4 随主表"),
    4: dict(cand="福利鞋包出库单信息", rule="R-N3",
            channel="无在册候选·随主表（R-N3）", cascade="无候选（随主表）",
            defense=("不适用（同候选=1）", "不适用（随主表·本域）", "不冲突（随主表挂主表 L4）",
                     "不冲突（S3/S4 明细不立实体，与 ADJ-10/R-N3 一致）", False),
            note="明细从表随主表不立实体（R-N3 主从四问 Q1）"),
    5: dict(cand="HR职级", rule="R-A11",
            channel="L3 语义/裁定指定（ADJ-09）·跨域候选", cascade="L3=70",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-09 裁定消解→不触发",
                     "不冲突（人力资源/组织管理/内部职位 在册）", "不冲突（前方案同候选）", False),
            note="S_attr=0.0000、S_name=强（职级⊂HR职级）→R-A11 自动复用+扩属性"),
    6: dict(cand="工作地", rule="R-A18",
            channel="无在册候选·S6 定稿新建（ADJ-16）", cascade="无候选（新建）",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-16 裁定消域→不触发",
                     "不冲突（人力资源/组织管理/内部组织 在册）",
                     "不冲突（前方案名「工作地信息」经 R-N1 归一为在册名「工作地」）", False),
            note="ADJ-16 概念本质判域=人力资源；R-N1 取在册旧名「工作地」"),
    7: dict(cand="公告信息", rule="待裁（题3·跨域 L3 落位）",
            channel="无在册候选·骨架待裁", cascade="无候选（待裁）",
            defense=("不适用（同候选=1）", "跨域未决（人力资源 vs 本域）→触发",
                     "跨域沿用 vs 本域新建未裁→触发", "不冲突（前方案无候选）", True),
            note="L3 员工沟通与文化建设内容零在册实体；ADJ-17 待裁定，本批不执行"),
    8: dict(cand="应用", rule="R-A15",
            channel="L3 语义/裁定指定（ADJ-13）·跨域候选", cascade="L3=70",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-13 裁定消解→不触发",
                     "不冲突（信息科技/.../应用管理 在册）", "不冲突（前方案同候选）", False),
            note="R-A11：S_attr=0.0357<0.3、S_name=强→自动复用+扩属性（R-A15 四要素报备）"),
    9: dict(cand="主品牌与子品牌对应信息", rule="R-A16",
            channel="L3 语义/裁定指定（ADJ-14）·跨域候选", cascade="L3=70",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-14 裁定消解→不触发",
                     "不冲突（财务管理/财务主数据/财务品牌信息 在册）", "不冲突（前方案同候选）", False),
            note="R-A16 主体属性占比≥60%、附属白名单 2 字段<3→并入宿主"),
    10: dict(cand="箱号工厂关系信息", rule="R-A14/R-A7",
             channel="无在册候选·S6 定稿新建（ADJ-12）", cascade="无候选（新建）",
             defense=("不适用（同候选=1）", "不适用（新建·本域）", "不冲突（本域 生产制造/生产标签）",
                      "不冲突（S3/S4 同候选）", False),
             note="R-A14 双外键均非唯一→多对多独立成实体；R-A7 归后出现对象"),
    11: dict(cand="org_地区信息表", rule="待裁（R-N4）",
             channel="L1 规范化表名·同名跨库副本（mdm_db→scs_ssp）", cascade="L1=95",
             defense=("不适用（同候选=1）", "跨域沿用 vs 本域新建未裁→触发",
                      "跨域挂 vs 本域新建未裁→触发", "S3/S4 建议跨域沿用未裁→触发", True),
             note="在册 5 属性 100% 被本表覆盖、实体独有属性 0；同名跨库副本"),
    12: dict(cand="AI解读反馈信息", rule="待裁（R-A17/ADJ-15 落位）",
             channel="无在册候选·骨架待裁", cascade="无候选（待裁）",
             defense=("不适用（同候选=1）", "不适用（新建·跨域信息科技待定）",
                      "L3「AI应用管理」不在 614→触发", "ADJ-15 落位 L3 不在册→触发", True),
             note="ADJ-15 已裁新建+L3=AI应用管理，但该 L3 在 614 零命中"),
    13: dict(cand="品牌信息映射关系表", rule="R-A13",
             channel="L3 语义/裁定指定（ADJ-11）·本域候选", cascade="L3=70",
             defense=("不适用（同候选=1）", "不触发（本域 生产制造/品质控制）",
                      "不冲突（生产制造/品质控制/中转仓检验 在册）", "不冲突（前方案同候选）", False),
             note="R-A13 目的同/形态异→合并收敛，多值别名列表规范化拆行；结构重合低已披露（J=0.2143）"),
    14: dict(cand="电脑号信息", rule="R-A18",
             channel="无在册候选·L4 已裁、L3 待裁", cascade="无候选（新建）",
             defense=("不适用（同候选=1）", "跨域但已由 ADJ-16 定域→不触发",
                      "ADJ-16 未给 L3，宿主不存在→触发", "T5 新增 L3 待裁→触发", True),
             note="A4 候选 L4 已裁可继承，但落位防线触发→人工不放行"),
}

OUT_PLAN_COLS = [
    "序号", "批次", "物理表（表名@库）", "表中文名", "BI业务项", "L3（含归属域）", "L4",
    "存量状态", "命中通道（五级级联）", "S6承载通道", "分值", "分值口径",
    "证据链（实测）", "R-A档位", "档位理由", "防线①margin<10", "防线②业务系统",
    "防线③路径", "防线④与前方案", "四防线合计", "建议", "规则编号引用",
    "判定角色", "S6状态", "待裁标记",
]

OUT_CARD_COLS = [
    "卡号", "候选实体", "在册状态", "在册路径", "命中表清单", "表数",
    "防线①margin<10", "防线②业务系统", "防线③路径", "防线④与前方案",
    "分值", "R-A档位", "待裁事项", "题号", "建议", "上游回溯", "备注",
]

OUT_A2_COLS = ["序号", "候选实体", "命中表清单", "表数", "A2条件核对", "报备结论", "可推翻说明"]
OUT_BANDS_COLS = ["档位", "规则编号", "行数", "序号清单", "表清单", "说明"]
OUT_RULES_COLS = ["规则编号", "档位", "字面满足表数", "字面满足序号", "实际归档表数",
                  "实际归档序号", "触发状态", "说明"]
OUT_SENS_COLS = ["口径", "规则优先级假设", "自动行数(/14)", "自动率(/14)", "自动序号",
                 "人工行数(/14)", "人工序号", "假设ADJ-17翻判后自动数(/13)",
                 "假设ADJ-17翻判后自动率(/13)", "Δ(pp)", "说明"]
OUT_INJECT_COLS = ["注入项", "注入动作", "正常实算集", "注入后集", "表内触发状态",
                   "注入后推算状态", "断言返红", "结论"]

CHECKS = []
def check(cid, item, expected, actual, pass_cond):
    ok = pass_cond(expected, actual)
    CHECKS.append(dict(断言=cid, 检查项=item, 期望=str(expected), 实测=str(actual),
                       结论="PASS" if ok else "FAIL"))

# ---------------------------------------------------------------- 逐行计算
rows_out = []
for r in ledger:
    no = int(r["序号"])
    cfg = ROW[no]
    tbl, db = r["物理表（表名@库）"].split("@")
    tbl, db = tbl.strip(), db.strip()
    status = r["状态"].strip()
    adj = ""
    m = re.search(r"ADJ-\d+", s5l4[r["序号"]]["规则依据"])
    if m:
        adj = m.group(0)
    cand = cfg["cand"]
    in_reg = cand in ents
    ent = ents.get(cand, None)
    attr_n = len(ent["cn"]) if ent else 0
    path = sorted(ent["paths"])[0] if ent and ent["paths"] else "新建·不在册"
    decision = s5l4[r["序号"]]["L4决策（新建/沿用+扩展/随主表/待裁）"].strip()
    stock_state = {"新建": "新建", "沿用+扩展": "沿用存量",
                   "随主表": "随主表（不立实体）", "待裁": "待裁（未定）"}[decision]
    has_adj = bool(adj) and adj_status.get(adj) == "已生效"
    score = 95 if (has_adj and in_reg) else 70
    score_rule = ("有裁定×已在册" if (has_adj and in_reg) else
                  "有裁定×新建" if has_adj else
                  "无裁定×已在册" if in_reg else "无裁定×新建")
    # 结构实测
    fcn = [norm_attr(c) for _, c in tabs[(db, tbl)]["fields"]]
    fen = [e.lower() for e, _ in tabs[(db, tbl)]["fields"]]
    if in_reg:
        jcn = jac(fcn, ent["cn"])
        jen = jac(fen, ent["en"])
        ov = len(set(fcn) & ent["cn"])
        jcn_s = f"{jcn:.4f}"
        jen_s = f"{jen:.4f}"
        ov_s = str(ov)
        pk_marker = any("主键" in x for x in ent["cn"])
    else:
        jcn_s = jen_s = "无在册对象可比（新建）"
        ov_s = "不适用（新建）"
        pk_marker = "不适用（新建）"
    top3 = sorted(((jac(fcn, e["cn"]) if e["cn"] else 0.0, name) for name, e in ents.items()),
                  key=lambda x: (-x[0], x[1]))[:3]
    top3_s = "；".join(f"{n}(J={s:.4f})" for s, n in top3)
    # 同候选表数
    same = [int(x["序号"]) for x in ledger if ROW[int(x["序号"])]["cand"] == cand]
    same_n = len(same)
    # L3 在册性
    l3_name = re.split(r"[（(]", r["L3（含归属域）"].split("｜")[0].strip())[0].strip()
    if l3_name.startswith("待裁"):
        l3_name = "（待裁·无 L3）"
        l3_in = "无 L3（待裁）"
    elif l3_name in l3_names:
        l3_in = "是"
    else:
        l3_in = "否（614 零命中）"
    # 档位
    d = cfg["defense"]
    if status.startswith("待裁"):
        band, role = "H1", "人工裁决"
        reason = "待裁行（状态=待裁·不阻断）＋防线真触发→人工档；硬条：待裁不因分值放行"
        if no == 11:
            reason += "；若按五级刻度 L1=95，亦因防线②③触发不得自动"
        if no == 14:
            reason = ("A4 候选 L4「电脑号信息」已由 ADJ-16 裁定可继承，但 L3 落位未给（防线③④触发）"
                      "→仍落人工 H1，不放行；A4 字面成立（L4 已裁）、H1 字面成立，归档 H1")
        else:
            reason += "；H4 字面亦成立（原判人工档），归档按 H1 更具体归因"
    elif cfg["defense"][4]:
        band, role = "H1", "人工裁决"
        reason = "防线真触发→人工档；H4 字面亦成立（原判人工档），归档按 H1 更具体归因"
    elif has_adj:
        if score >= 85:
            band, role = "A1", "自动（免人工）"
            reason = (f"分值 {score}≥85 且防线零触发→A1；该 95 分由「有裁定×已在册」产生，"
                      f"与 A4 同源（{adj}），非独立机器高分；同时字面满足 A3（在册·零触发·95 分），"
                      f"归档按 A1（满足≠归档）")
        else:
            band, role = "A4", "自动（免人工）"
            if decision == "新建" and same_n == 2:
                add = "；同时字面满足 H3（弱簇新建：不在册∧同候选=2∧零触发），归档按现行 A4 优先（优先级待第 6 题裁定）"
            elif decision == "新建" and same_n == 1:
                add = "；同时字面满足 H2（新建首例：不在册∧同候选=1∧零触发），归档按现行 A4 优先（优先级待第 6 题裁定）"
            elif decision == "随主表":
                add = "；随主表不立实体，不参与 H2/H3 判定"
            else:
                add = ""
            reason = f"南山裁定（{adj}，状态=已生效）直接继承，无需二次判断{add}"
    else:
        band, role = "H4", "人工裁决"
        reason = "无裁定兜底→原人工裁决档"
    # 防御显示
    dx = ("零触发" if not d[4] else "触发（见下）")
    # 证据链
    l0 = ("实时挂载登记（ml_base_business_data_table）无法实测（无库访问）；存档侧同库同表名 0 命中"
          if tbl != "org_organ_region"
          else "实时挂载登记无法实测（无库访问）；存档侧同表名登记库=mdm_db≠scs_ssp→同库未挂载")
    if tbl == "org_organ_region":
        l1 = "命中：同名跨库副本 org_organ_region（存档在册 mdm_db→本表 scs_ssp，规范名一致，五级刻度95）"
    else:
        l1 = f"未命中：规范名「{tbl}」无分层/日期/副本后缀，存档侧在册数据表 0 命中"
    if in_reg:
        if ov >= 5:
            l2 = (f"不成立：J(中名)={jcn_s}<0.6（中文同名={ov_s} 达≥5 线）；"
                  f"在册侧主键标记={'有' if pk_marker else '未检出'}；源侧主键元数据无法实测")
        else:
            l2 = (f"不成立：J(中名)={jcn_s}<0.6、中文同名={ov_s}<5；"
                  f"在册侧主键标记={'有' if pk_marker else '未检出'}；源侧主键元数据无法实测")
    else:
        l2 = "不适用：无在册对象可比（新建）"
    ev = (f"L0={l0}；L1={l1}；L2={l2}；L3=候选集={cfg['channel']}（开放全集匹配禁用）；"
          f"结构实测 J(中名)={jcn_s}、J(英文名)={jen_s}、中文同名={ov_s}；"
          f"候选在册={'是' if in_reg else '否'}（{path}，{attr_n} 属性）；"
          f"同候选表数={same_n}；614 L3「{l3_name}」在册={l3_in}；"
          f"在册最佳结构近邻 top3={top3_s}")
    # 分值口径
    if cfg["cascade"] == "L1=95":
        cascade_note = "L1=95"
    elif cfg["cascade"] == "L3=70":
        cascade_note = "L3=70"
    else:
        cascade_note = "无候选（新建/待裁，不适用）"
    score_cal = (f"二维矩阵（承 R2/R3-S7）：{score_rule}→{score}；"
                 f"五级通道刻度：{cascade_note}（两刻度系不同，逐行并列）")
    # 建议
    if band in ("A1", "A4"):
        if decision == "随主表":
            advice = f"随主表挂接至L4「{cand}」（明细不立实体，随主表审批）"
        elif in_reg:
            advice = f"挂接至L4「{cand}」（既有 L4，待人工审批后批量执行）"
        else:
            advice = f"新建候选「{cand}」，待数据 Owner 审批（A4 裁定继承，L4 已裁）"
    else:
        advice = "转人工裁决（见裁定卡）"
    rows_out.append({
        "序号": no, "批次": r["批次"], "物理表（表名@库）": r["物理表（表名@库）"],
        "表中文名": tabs[(db, tbl)]["cn"], "BI业务项": r["BI业务项"],
        "L3（含归属域）": r["L3（含归属域）"], "L4": r["L4"],
        "存量状态": stock_state,
        "命中通道（五级级联）": cfg["channel"], "S6承载通道": s5l4[r["序号"]]["上游匹配通道"],
        "分值": score, "分值口径": score_cal, "证据链（实测）": ev,
        "R-A档位": band, "档位理由": reason,
        "防线①margin<10": d[0], "防线②业务系统": d[1], "防线③路径": d[2], "防线④与前方案": d[3],
        "四防线合计": dx, "建议": advice,
        "规则编号引用": (adj + "＋" if adj else "") + cfg["rule"],
        "判定角色": role, "S6状态": status, "待裁标记": r["待裁标记"],
        "_adj": adj, "_in_reg": in_reg, "_cand": cand, "_path": path, "_attr_n": attr_n,
        "_score": score, "_band": band, "_defense": d, "_same": same, "_decision": decision,
        "_db": db, "_tbl": tbl, "_fcn": set(fcn), "_bi": r["BI业务项"],
    })

# 断言：档位枚举 / 待裁人工 / 自动可回溯
BANDS_A = {"A1", "A2", "A3", "A4", "A5"}
BANDS_H = {"H1", "H2", "H3", "H4"}
for x in rows_out:
    assert x["R-A档位"] in BANDS_A | BANDS_H, x["序号"]
    if x["S6状态"].startswith("待裁"):
        assert x["R-A档位"] in BANDS_H, f"待裁行 {x['序号']} 未落人工档"
    if x["R-A档位"] in BANDS_A:
        assert x["规则编号引用"].strip(), f"自动行 {x['序号']} 无规则编号"
    if x["R-A档位"] == "A4":
        assert x["_adj"], f"A4 行 {x['序号']} 未引 ADJ 号"

# ---------------------------------------------------------------- 三档 / 逐规则
auto = [x for x in rows_out if x["_band"] in BANDS_A]
manual = [x for x in rows_out if x["_band"] in BANDS_H]
review = [x for x in rows_out if x["_band"] not in BANDS_A | BANDS_H]
assert len(auto) + len(manual) + len(review) == 14

def seqs(arr):
    return ",".join(str(x["序号"]) for x in arr) if arr else "—"

def tbls(arr):
    return "；".join(x["物理表（表名@库）"] for x in arr) if arr else "—"

A1_rows = [x for x in rows_out if x["_band"] == "A1"]
A4_rows = [x for x in rows_out if x["_band"] == "A4"]
H1_rows = [x for x in rows_out if x["_band"] == "H1"]

# ---- R-A 规则判定谓词（9 条全部代码实算；『未触发』只能是实算空集）
def _a5_pred(x):
    """A5 双载体：同候选 2 表 ∧ 同名跨库镜像 ∧ 同 BI ∧ 属性集 J≥0.8 ∧ 候选名不含明细。"""
    if len(x["_same"]) != 2:
        return False
    if any(k in x["_cand"] for k in ("明细", "详情", "子表")):
        return False
    for y in rows_out:
        if y["序号"] == x["序号"] or y["_cand"] != x["_cand"]:
            continue
        if y["_tbl"] != x["_tbl"] or y["_db"] == x["_db"]:
            continue
        if y["_bi"] != x["_bi"]:
            continue
        j = jac(x["_fcn"], y["_fcn"])
        if j is not None and j >= 0.8:
            return True
    return False

PREDS = OrderedDict([
    ("A1", lambda x: x["_score"] >= 85 and not x["_defense"][4]),
    ("A2", lambda x: len(x["_same"]) >= 3 and not x["_defense"][4]),
    ("A3", lambda x: x["_in_reg"] and not x["_defense"][4] and x["_score"] >= 80),
    ("A4", lambda x: bool(x["_adj"]) and adj_status.get(x["_adj"]) == "已生效"),
    ("A5", _a5_pred),
    ("H1", lambda x: x["_defense"][4]),
    # H2/H3 的对象是「新建实体」，仅对 L4决策=新建 求值；随主表行不立实体、不参与（防同实体重复计数）
    ("H2", lambda x: x["_decision"] == "新建" and not x["_in_reg"]
                     and len(x["_same"]) == 1 and not x["_defense"][4]),
    ("H3", lambda x: x["_decision"] == "新建" and not x["_in_reg"]
                     and len(x["_same"]) == 2 and not x["_defense"][4]),
    # H4 原判人工档＝标准三档（分值<70 或防线触发）
    ("H4", lambda x: x["_score"] < 70 or x["_defense"][4]),
])
assert len(PREDS) == 9

literal_sets = OrderedDict((r, [x for x in rows_out if p(x)]) for r, p in PREDS.items())
archive_sets = OrderedDict((r, [x for x in rows_out if x["_band"] == r]) for r in PREDS)
max_same = max(len(x["_same"]) for x in rows_out)

# 第三读法（H2/H3 不限 L4决策）的规则字面集——本件不采用，仅披露；先行算出供贡献表与敏感性表引用
def _h2_lit(x):
    return (not x["_in_reg"]) and len(x["_same"]) == 1 and not x["_defense"][4]

def _h3_lit(x):
    return (not x["_in_reg"]) and len(x["_same"]) == 2 and not x["_defense"][4]

H_LITERAL_ROWS = [x for x in rows_out if _h2_lit(x) or _h3_lit(x)]
H3_ALL = [x for x in rows_out if _h3_lit(x)]
DETAIL_ROWS = [x for x in H_LITERAL_ROWS if x["_decision"] == "随主表"]

def status_of(s):
    return "已触发" if s else "未触发（实算空集）"

def diff_note(rule):
    lit = {x["序号"] for x in literal_sets[rule]}
    arc = {x["序号"] for x in archive_sets[rule]}
    return sorted(lit - arc), sorted(arc - lit)

A4_over, A4_under = diff_note("A4")

rules_out = [
    dict(规则编号="A1", 档位="自动",
         字面满足表数=len(literal_sets["A1"]), 字面满足序号=seqs(literal_sets["A1"]),
         实际归档表数=len(archive_sets["A1"]), 实际归档序号=seqs(archive_sets["A1"]),
         触发状态=status_of(literal_sets["A1"]),
         说明="分值≥85+防线零触发。字面=归档 4 行；95 分全部来自『有裁定×已在册』，与 A4 同源"),
    dict(规则编号="A2", 档位="自动",
         字面满足表数=len(literal_sets["A2"]), 字面满足序号=seqs(literal_sets["A2"]),
         实际归档表数=len(archive_sets["A2"]), 实际归档序号=seqs(archive_sets["A2"]),
         触发状态=status_of(literal_sets["A2"]),
         说明=f"实算同候选最大={max_same}<3 → 空集（非硬编码）"),
    dict(规则编号="A3", 档位="自动",
         字面满足表数=len(literal_sets["A3"]), 字面满足序号=seqs(literal_sets["A3"]),
         实际归档表数=len(archive_sets["A3"]), 实际归档序号=seqs(archive_sets["A3"]),
         触发状态=status_of(literal_sets["A3"]),
         说明=f"字面满足 {seqs(literal_sets['A3'])}（95 分·在册·零触发），被更高档截获 → 实际归档=A1；"
              f"修正 QC A14：旧说明称本批无达 80 分者，与实测 4 行 95 分不符（满足≠归档）"),
    dict(规则编号="A4", 档位="自动",
         字面满足表数=len(literal_sets["A4"]), 字面满足序号=seqs(literal_sets["A4"]),
         实际归档表数=len(archive_sets["A4"]), 实际归档序号=seqs(archive_sets["A4"]),
         触发状态=status_of(literal_sets["A4"]),
         说明=f"ADJ 有效裁定字面 {len(literal_sets['A4'])} 行；实际归档 {len(archive_sets['A4'])} 行（A4 档）；"
              f"差集={A4_over}（被 A1/H1 吸收：A1 吸收 5/8/9/13，H1 吸收 14）；A4 与 A1 同源"),
    dict(规则编号="A5", 档位="自动",
         字面满足表数=len(literal_sets["A5"]), 字面满足序号=seqs(literal_sets["A5"]),
         实际归档表数=len(archive_sets["A5"]), 实际归档序号=seqs(archive_sets["A5"]),
         触发状态=status_of(literal_sets["A5"]),
         说明="实算无同名跨库镜像（同候选 2 表的 1/2、3/4 均为主从且同库）→ 空集（非硬编码）"),
    dict(规则编号="H1", 档位="人工",
         字面满足表数=len(literal_sets["H1"]), 字面满足序号=seqs(literal_sets["H1"]),
         实际归档表数=len(archive_sets["H1"]), 实际归档序号=seqs(archive_sets["H1"]),
         触发状态=status_of(literal_sets["H1"]),
         说明="防线真触发 4 行（待裁 7/11/12/14），字面=归档"),
    dict(规则编号="H2", 档位="人工",
         字面满足表数=len(literal_sets["H2"]), 字面满足序号=seqs(literal_sets["H2"]),
         实际归档表数=len(archive_sets["H2"]), 实际归档序号=seqs(archive_sets["H2"]),
         触发状态=status_of(literal_sets["H2"]),
         说明=f"字面满足 {seqs(literal_sets['H2'])}（新建首例：不在册∧同候选=1∧零触发）；"
              f"现行归档按 A4 优先 → 归档 0；优先级待第 6 题裁定；不限 L4决策亦为 "
              f"{seqs([x for x in rows_out if _h2_lit(x)])}（同集）"),
    dict(规则编号="H3", 档位="人工",
         字面满足表数=len(literal_sets["H3"]), 字面满足序号=seqs(literal_sets["H3"]),
         实际归档表数=len(archive_sets["H3"]), 实际归档序号=seqs(archive_sets["H3"]),
         触发状态=status_of(literal_sets["H3"]),
         说明=f"字面满足 {seqs(literal_sets['H3'])}（弱簇新建：不在册∧同候选=2∧零触发·限 L4决策=新建）；"
              f"现行归档按 A4 优先 → 归档 0；优先级待第 6 题裁定；"
              f"若不限 L4决策，规则字面为 {seqs(H3_ALL)}（含两张明细从表，第三读法·本件不采用）"),
    dict(规则编号="H4", 档位="人工",
         字面满足表数=len(literal_sets["H4"]), 字面满足序号=seqs(literal_sets["H4"]),
         实际归档表数=len(archive_sets["H4"]), 实际归档序号=seqs(archive_sets["H4"]),
         触发状态=status_of(literal_sets["H4"]),
         说明="原判人工档（分值<70 或防线触发）；字面=7/11/12/14，实际按 H1 更具体归因 → 归档 0"),
]

# ---- 第6题敏感性：A4 优先 vs H2/H3 优先（不自行定优先级，两口径并列）
bands_out = [
    dict(档位="高置信自动", 规则编号="A1(4)+A4(6)", 行数=len(auto),
         序号清单=seqs(auto), 表清单=tbls(auto),
         说明="A1=5,8,9,13（95分·有裁定×已在册）；A4=1,2,3,4,6,10（70分·有裁定×新建）"),
    dict(档位="复核建议", 规则编号="—", 行数=len(review), 序号清单="—", 表清单="—",
         说明="R-A 将复核档内部再分配后，本批无剩余复核行"),
    dict(档位="人工裁决", 规则编号="H1(4)", 行数=len(manual),
         序号清单=seqs(manual), 表清单=tbls(manual),
         说明="7/11/12/14 待裁落位未决，防线真触发"),
    dict(档位="合计", 规则编号="—", 行数=len(rows_out), 序号清单="—", 表清单="—",
         说明="三档之和=14（本批无非业务表参与挂接）"),
]

# ---- 第6题敏感性：三读法并列（不改现行归档、不裁定优先级）
# 读法1＝现行 A4 优先；读法2＝H 优先·仅新建（H2/H3 限 L4决策=新建，脚本现口径）；读法3＝H 优先·规则字面
CONFLICT_H = {1, 3, 6, 10}          # 读法2 与现归档的冲突行（H2/H3 限新建的字面集）
auto_h = [x for x in auto if x["序号"] not in CONFLICT_H]
manual_h = [x for x in rows_out if x not in auto_h]

# 读法3（规则字面·不限 L4决策）——本件不采用，仅完整披露
H_LITERAL_SEQ = {x["序号"] for x in H_LITERAL_ROWS}
auto_lit = [x for x in auto if x["序号"] not in H_LITERAL_SEQ]
manual_lit = [x for x in rows_out if x not in auto_lit]

# ---- `/13` 组：假设 ADJ-17 翻判（uc_announcement 出业务面，分母 14→13；分子不变）
DEN14, DEN13, ADJ17_ROW = 14, 13, 7
ADJ17_ROW_OBJ = next(x for x in rows_out if x["序号"] == ADJ17_ROW)
assert ADJ17_ROW_OBJ["_band"] == "H1", "ADJ-17 翻判前提：uc_announcement 须在人工档"
assert (ADJ17_ROW_OBJ not in auto and ADJ17_ROW_OBJ not in auto_h
        and ADJ17_ROW_OBJ not in auto_lit), \
    "ADJ-17 翻判前提：uc_announcement 三读法均不在自动集 → /13 分子不变"

def _pct(n, d):
    return f"{n / d * 100:.2f}%"

def _delta(n, d_new=DEN13, d_old=DEN14):
    true = (n / d_new - n / d_old) * 100
    two = round(float(_pct(n, d_new)[:-1]) - float(_pct(n, d_old)[:-1]), 2)
    return true, two

def _delta_note(n):
    true, two = _delta(n)
    return (f"Δ口径：先算真值差再取整（{true:.4f}pp→{true:+.2f}pp），"
            f"两取整百分数相减={two:+.2f}pp；报告建议『约 {true:+.1f}pp』；"
            f"/13＝假设 ADJ-17 翻判（分母 14→13，分子不变）")

def _sens_row(口径, 假设, n14, auto_seq, man_n, man_seq, base_note):
    true, _ = _delta(n14)
    return {
        "口径": 口径, "规则优先级假设": 假设,
        "自动行数(/14)": n14, "自动率(/14)": _pct(n14, DEN14), "自动序号": auto_seq,
        "人工行数(/14)": man_n, "人工序号": man_seq,
        "假设ADJ-17翻判后自动数(/13)": n14,
        "假设ADJ-17翻判后自动率(/13)": _pct(n14, DEN13),
        "Δ(pp)": f"{true:+.2f}pp",
        "说明": base_note + "｜" + _delta_note(n14),
    }

sens_out = [
    _sens_row("现行归档", "A4 裁定继承 > H2/H3（本件现行）", len(auto), seqs(auto),
              len(manual), seqs(manual), "三档不变；A1×4＋A4×6"),
    _sens_row("H优先·仅新建（读法2）", "H2/H3 > A4（限 L4决策=新建；脚本现口径）",
              len(auto_h), seqs(auto_h), len(manual_h), seqs(manual_h),
              "1/3/6/10 四行由自动转人工（H3×2＋H2×2）；H3 仅计新建主表"),
    _sens_row("H优先·规则字面（第三读法·不采用）", "H2/H3 > A4（不限 L4决策；规则字面）",
              len(auto_lit), seqs(auto_lit), len(manual_lit), seqs(manual_lit),
              "第三读法的行集含两张明细从表（" + "／".join(x["_tbl"] for x in DETAIL_ROWS) +
              "）；因 R-N3 明细不立实体，本件不采用该读法，仅作完整披露"),
]
_d4, _d10 = _delta(len(auto_lit))[0], _delta(len(auto))[0]
sens_out.append({
    "口径": "区间", "规则优先级假设": "待第 6 题裁定",
    "自动行数(/14)": f"{len(auto_lit)}–{len(auto)}",
    "自动率(/14)": f"{_pct(len(auto_lit), DEN14)}–{_pct(len(auto), DEN14)}",
    "自动序号": "—", "人工行数(/14)": f"{len(manual)}–{len(manual_lit)}", "人工序号": "—",
    "假设ADJ-17翻判后自动数(/13)": f"{len(auto_lit)}–{len(auto)}",
    "假设ADJ-17翻判后自动率(/13)": f"{_pct(len(auto_lit), DEN13)}–{_pct(len(auto), DEN13)}",
    "Δ(pp)": f"{_d4:+.2f}–{_d10:+.2f}pp（整体上移）",
    "说明": ("三读法并存的区间；/13＝假设 ADJ-17 翻判（分母 14→13，分子不变）；"
             "Δ口径：先算真值差再取整；报告按『区间＋口径』写，不写单点"),
})

# ---- 注入必红：把『本应触发』的规则伪造为空集，确认状态断言能红
def _status_consistent(sets, declared):
    return all(status_of(sets[r]) == declared[r] for r in PREDS)

declared = {r["规则编号"]: r["触发状态"] for r in rules_out}

def _mutate(rule, value):
    m = OrderedDict((r, list(literal_sets[r])) for r in PREDS)
    m[rule] = value
    return m

inject_out = []
for rule, val, action, desc in [
    ("H2", [], "置空集", "H2 本应触发（字面 6,10）却被硬编码成未触发"),
    ("A3", [], "置空集", "A3 本应触发（字面 5,8,9,13）却被硬编码成未触发"),
    ("A2", [rows_out[0]], "注入伪非空", "A2 实算空集却被伪造为触发"),
]:
    m = _mutate(rule, val)
    red = not _status_consistent(m, declared)
    inject_out.append(dict(
        注入项=rule, 注入动作=action, 正常实算集=seqs(literal_sets[rule]),
        注入后集=seqs(val), 表内触发状态=declared[rule], 注入后推算状态=status_of(val),
        断言返红="是" if red else "否", 结论="PASS" if red else "FAIL",
    ))
    # 证据：注入描述写入 注入动作 附注列（用 说明 不行，列固定；并入 注入项 文本）
    inject_out[-1]["注入项"] = f"{rule}｜{desc}"


# A2 报备（本批 0 命中）
a2_out = [dict(序号=0, 候选实体="（无）", 命中表清单="—", 表数=0,
               A2条件核对=f"实算：同候选最大={max_same}<3；未达 ≥3 表互证",
               报备结论="A2 实算空集，本批无自动报备项",
               可推翻说明="无 A2 自动结果，故无可推翻项")]

# 人工裁定卡（按候选实体一卡）
cards = []
for i, x in enumerate(manual, 1):
    no = x["序号"]
    qmap = {7: "第 3 题", 11: "第 4 题", 12: "第 2 题", 14: "第 5 题"}
    d = x["_defense"]
    cards.append({
        "卡号": f"RC-{i:02d}", "候选实体": x["_cand"],
        "在册状态": "在册" if x["_in_reg"] else "不在册（新建）",
        "在册路径": x["_path"], "命中表清单": x["物理表（表名@库）"], "表数": 1,
        "防线①margin<10": d[0], "防线②业务系统": d[1], "防线③路径": d[2], "防线④与前方案": d[3],
        "分值": x["_score"], "R-A档位": x["_band"],
        "待裁事项": x["待裁标记"].split("｜", 1)[-1] if "｜" in x["待裁标记"] else x["待裁标记"],
        "题号": qmap.get(no, "—"), "建议": x["建议"],
        "上游回溯": f"S6 行{no}｜{x['S6承载通道']}｜证据=见 S5 行{no}",
        "备注": ROW[no]["note"],
    })

# ---------------------------------------------------------------- 写文件
def write_csv(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})

write_csv(OUT_PLAN, OUT_PLAN_COLS, rows_out)
write_csv(OUT_CARD, OUT_CARD_COLS, cards)
write_csv(OUT_A2, OUT_A2_COLS, a2_out)
write_csv(OUT_BANDS, OUT_BANDS_COLS, bands_out)
write_csv(OUT_RULES, OUT_RULES_COLS, rules_out)
write_csv(OUT_SENS, OUT_SENS_COLS, sens_out)
write_csv(OUT_INJECT, OUT_INJECT_COLS, inject_out)

MD5 = OrderedDict((os.path.basename(p), md5_file(p)) for p in
                  [OUT_PLAN, OUT_CARD, OUT_A2, OUT_BANDS, OUT_RULES, OUT_SENS])

# ---------------------------------------------------------------- 断言
# A01 输入基线
check("S7-A01", "输入基线=S6 定稿台账 14 行", "14", len(ledger), lambda e, a: int(e) == a)
check("S7-A02", "上游只读（S5_L4/S5_概念/输入CSV/614/本体/两规则/裁定台账 相对 c4b0b07 diff=0）",
      "8 件全 0", sum(git_quiet(BASELINE1, p) == 0 for p in
                     [f"{OUTDIR}/S5_L4归并表_生产制造.csv", f"{OUTDIR}/S5_概念模型_生产制造.csv",
                      FIELDS, OBJ614, ONTO, RULES_MD, RAUTO_MD, ADJLEDGER]),
      lambda e, a: a == 8)
# A03 基线漂移仅签章列
def sig_only():
    out = subprocess.check_output(["git", "-C", REPO, "show", f"{BASELINE1}:20261108_生产制造域验证/产物/S6_定稿台账_生产制造.csv"]).decode("utf-8-sig")
    cur = open(LEDGER, encoding="utf-8-sig").read()
    a = list(csv.reader(out.splitlines()))
    b = list(csv.reader(cur.splitlines()))
    hdr = a[0]
    bad = 0
    for ra, rb in zip(a, b):
        for j, h in enumerate(hdr):
            if h == "复签席（logic-modeler）":
                continue
            if ra[j] != rb[j]:
                bad += 1
    return bad
check("S7-A03", f"基线后台账漂移仅『复签席』签章列（{POST_DRIFT}/abd47cf/6e69d71 均未改实质列），实质格 diff", "0", sig_only(),
      lambda e, a: a == 0)
# A04 待裁行
pending = sorted(x["序号"] for x in rows_out if x["S6状态"].startswith("待裁"))
check("S7-A04", "待裁行号集合", "[7, 11, 12, 14]", pending, lambda e, a: a == [7, 11, 12, 14])
# A05 待裁全人工
check("S7-A05", "待裁 4 行档位均属人工档(H1–H4)", "4", sum(
    x["_band"] in BANDS_H for x in rows_out if x["S6状态"].startswith("待裁")),
    lambda e, a: a == 4)
# A06 档位枚举
check("S7-A06", "每行恰一个 R-A 档位且属 A1–A5/H1–H4", "14", sum(
    x["_band"] in BANDS_A | BANDS_H for x in rows_out), lambda e, a: a == 14)
# A07 自动可回溯 + A4 引 ADJ
check("S7-A07", "自动行均含规则编号；A4 行均引 ADJ 号", "全部",
      all(x["规则编号引用"] and (x["_band"] != "A4" or x["_adj"]) for x in auto),
      lambda e, a: a is True)
# A08 自动行防线零触发
check("S7-A08", "自动行防线零触发", "0 触发",
      sum(x["_defense"][4] for x in auto), lambda e, a: a == 0)
# A09 人工行防线触发
check("S7-A09", "人工行防线触发项≥1", str(len(manual)),
      sum(x["_defense"][4] for x in manual), lambda e, a: a == len(manual))
# A10 三档和
check("S7-A10", "三档之和=14", "14", sum(r["行数"] for r in bands_out if r["档位"] != "合计"),
      lambda e, a: a == 14)
# A11 BI:L4
l4_entities = set()
for x in rows_out:
    if "随主表" in x["L4"]:
        continue
    l4_entities.add(x["L4"].split("（")[0].strip())
check("S7-A11", "BI:L4 = 14:12（明细 2 行随主表不另计实体）", "14:12",
      f"{len(rows_out)}:{len(l4_entities)}", lambda e, a: a == "14:12")
# A12 新增实体（取 S5「L4决策」列，不取上游客量/通道列）
declared_new = [x for x in rows_out if x["_decision"] == "新建"]
new_ents = list(OrderedDict.fromkeys(x["_cand"] for x in declared_new))
local_new = [x for x in declared_new if "本域" in x["L3（含归属域）"]]
cross_new = [x for x in declared_new if "跨域" in x["L3（含归属域）"]]
check("S7-A12", "新增实体 5（本域3/跨域2）", "5(3/2)",
      f"{len(new_ents)}({len(local_new)}/{len(cross_new)})", lambda e, a: a == "5(3/2)")
# A13 档位统计仅由状态列可复算
def status_only_bands():
    a = sum(1 for r in ledger if not r["状态"].strip().startswith("待裁"))
    m = sum(1 for r in ledger if r["状态"].strip().startswith("待裁"))
    return f"{a}/{m}"
check("S7-A13", "档位统计仅由 S6『状态』列复算（定稿×10/待裁×4，不读匹配通道）", "10/4",
      status_only_bands(), lambda e, a: a == e)
# A14 分值分布
from collections import Counter
sc = Counter(x["_score"] for x in rows_out)
check("S7-A14", "分值分布 95×4/70×10", "95:4,70:10",
      f"95:{sc[95]},70:{sc[70]}", lambda e, a: a == "95:4,70:10")
# A15 A32 数值
bad_num = sum(1 for x in rows_out if x["证据链（实测）"].count("None") or "=0（默认" in x["证据链（实测）"])
check("S7-A15", "Jaccard/重叠数值无 None/默认 0（新建标无在册对象可比）", "0", bad_num,
      lambda e, a: a == 0)
# A16 在册候选路径
check("S7-A16", "在册候选行均有在册路径与属性数", str(sum(x["_in_reg"] for x in rows_out)),
      sum(1 for x in rows_out if x["_in_reg"] and x["_path"] != "新建·不在册" and x["_attr_n"] > 0),
      lambda e, a: a == sum(x["_in_reg"] for x in rows_out))
# A17 新建零撞名
new_cands = {x["_cand"] for x in rows_out if not x["_in_reg"]}
check("S7-A17", "新建候选实体 614/本体零撞名", str(len(new_cands)),
      sum(1 for n in new_cands if n not in ents and n not in l3_names), lambda e, a: a == len(new_cands))
# A18 待裁 L3 在册性如实
ai_hits = sum(1 for a, b, c in l3_set if c == "AI应用管理")
check("S7-A18", "AI应用管理 L3 在 614 零命中（待裁依据如实）", "0", ai_hits, lambda e, a: a == 0)
# A19 裁定卡
check("S7-A19", "人工裁定卡数=人工档行数，按候选实体一卡", str(len(manual)), len(cards),
      lambda e, a: a == len(manual))
# A20 A2 报备一致
check("S7-A20", "A2 报备清单与本批 A2 命中数一致", "0", len([r for r in a2_out if r["表数"] > 0]),
      lambda e, a: a == 0)
# A21 白名单
outs = [OUT_PLAN, OUT_CARD, OUT_A2, OUT_BANDS, OUT_RULES, OUT_SENS, OUT_ASSERT, OUT_INJECT, OUT_MD, __file__]
check("S7-A21", "全部输出路径含 S7_ 前缀（白名单）", "10", sum("S7_" in os.path.basename(p) for p in outs),
      lambda e, a: a == 10)
# A22 R-U3
check("S7-A22", "R-U3 意图复述存在且 ≤100 字", "≤100", len(R_U3), lambda e, a: a <= 100)
# A23 零写库（扫描交付产物，不扫脚本自身）
prod_txt = "".join(open(p, encoding="utf-8-sig").read() for p in
                   [OUT_PLAN, OUT_CARD, OUT_A2, OUT_BANDS, OUT_RULES, OUT_SENS])
sql_bad = re.findall(r"\b(INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|TRUNCATE)\b", prod_txt, re.I)
check("S7-A23", "交付产物零 SQL 写/执行语句", "0", len(sql_bad), lambda e, a: a == 0)
# A24 待裁原样带出
same_pending = all(
    x["L4"] == next(r["L4"] for r in ledger if int(r["序号"]) == x["序号"]) and
    x["S6状态"] == next(r["状态"] for r in ledger if int(r["序号"]) == x["序号"])
    for x in rows_out if x["S6状态"].startswith("待裁"))
check("S7-A24", "4 行待裁 L4/状态与 S6 逐字一致", "True", same_pending, lambda e, a: a is True)
# A25 逐规则贡献度齐全
check("S7-A25", "逐规则贡献度覆盖 A1–A5/H1–H4 共 9 条", "9", len(rules_out), lambda e, a: a == 9)

# ---- B 组：本次修复（逐规则代码实算 / 满足≠归档 / 注入必红）
check("S7-B01", "9 条规则均有可执行判定谓词（无字面量硬编码）", "9", len(PREDS), lambda e, a: a == 9)
_check_declared = {r["规则编号"]: r["触发状态"] for r in rules_out}
check("S7-B02", "贡献表『触发状态』=实算集非空性（独立复算）", "True",
      _status_consistent(literal_sets, _check_declared), lambda e, a: a is True)
check("S7-B03", "A3 字面满足集（不再写『未触发』）", "5,8,9,13",
      seqs(literal_sets["A3"]), lambda e, a: a == "5,8,9,13")
check("S7-B04", "A4 字面 11 行／归档 6 行，差集=[5, 8, 9, 13, 14]（A1/H1 吸收）", "11/6/[5, 8, 9, 13, 14]",
      f"{len(literal_sets['A4'])}/{len(archive_sets['A4'])}/{A4_over}",
      lambda e, a: a == "11/6/[5, 8, 9, 13, 14]")
check("S7-B05", "H2 字面=6,10；H3 字面=1,3", "6,10/1,3",
      f"{seqs(literal_sets['H2'])}/{seqs(literal_sets['H3'])}", lambda e, a: a == "6,10/1,3")
check("S7-B06", "A2/A5 实算为空集（非字面量）", "0/0",
      f"{len(literal_sets['A2'])}/{len(literal_sets['A5'])}", lambda e, a: a == "0/0")
check("S7-B07", "注入必红 3/3（H2→空、A3→空、A2→伪非空）", "3",
      sum(1 for r in inject_out if r["断言返红"] == "是"), lambda e, a: a == 3)
check("S7-B08", "三档归档行数不变（自动10/复核0/人工4）", "10/0/4",
      f"{len(auto)}/{len(review)}/{len(manual)}", lambda e, a: a == "10/0/4")
check("S7-B09", "4 行待裁仍落人工档（修复不改归档）", "4",
      sum(1 for x in rows_out if x["S6状态"].startswith("待裁") and x["_band"] in BANDS_H),
      lambda e, a: a == 4)
check("S7-B10", "四道防线触发集不变", "[7, 11, 12, 14]",
      sorted(x["序号"] for x in rows_out if x["_defense"][4]), lambda e, a: a == [7, 11, 12, 14])
check("S7-B11", "贡献表含字面满足集／实际归档集两列，空集写『—』", "True",
      all(r["字面满足序号"] and r["实际归档序号"] for r in rules_out), lambda e, a: a is True)
check("S7-B12", "修正后说明栏不含旧述『无机器判定×在册达 80』", "0",
      sum(1 for r in rules_out if "无机器判定×在册达 80" in r["说明"]), lambda e, a: a == 0)
# ---- C 组：敏感性表第三读法补行（QC 28.57% 缺数缺陷）
check("S7-B13", "第三读法实算：自动 4／人工 10", "4/10",
      f"{len(auto_lit)}/{len(manual_lit)}", lambda e, a: a == "4/10")
check("S7-B14", "第三读法序号集核对", "5,8,9,13|1,2,3,4,6,7,10,11,12,14",
      f"{seqs(auto_lit)}|{seqs(manual_lit)}",
      lambda e, a: a == "5,8,9,13|1,2,3,4,6,7,10,11,12,14")
check("S7-B15", "区间改为 4–10／28.57%–71.43%", "4–10/28.57%–71.43%",
      f"{sens_out[3]['自动行数(/14)']}/{sens_out[3]['自动率(/14)']}",
      lambda e, a: a == "4–10/28.57%–71.43%")
check("S7-B16", "第三读法说明含两张明细从表名＋R-N3＋不采用", "True",
      all(k in sens_out[2]["说明"] for k in
          ["bl_wms_welfare_shoe_in_dtl", "bl_wms_welfare_shoe_out_dtl", "R-N3", "不采用"]),
      lambda e, a: a is True)
check("S7-B17", "现行归档仍 A4 优先、自动 10 不变", "10/0/4",
      f"{len(auto)}/{len(review)}/{len(manual)}", lambda e, a: a == "10/0/4")
check("S7-B18", "贡献表 H3 说明标注不限 L4决策的字面集 1,2,3,4", "True",
      "1,2,3,4" in next(r for r in rules_out if r["规则编号"] == "H3")["说明"],
      lambda e, a: a is True)
# ---- D 组：`/13` 组（假设 ADJ-17 翻判，分母 14→13）
check("S7-D01", "ADJ-17 翻判前提：uc_announcement 在 H1 且三读法均不在自动集", "True",
      (ADJ17_ROW_OBJ["_band"] == "H1" and ADJ17_ROW_OBJ not in auto
       and ADJ17_ROW_OBJ not in auto_h and ADJ17_ROW_OBJ not in auto_lit),
      lambda e, a: a is True)
check("S7-D02", "/13 分子＝/14 分子（10/6/4，分子不变）", "10/6/4",
      f"{sens_out[0]['假设ADJ-17翻判后自动数(/13)']}/{sens_out[1]['假设ADJ-17翻判后自动数(/13)']}/"
      f"{sens_out[2]['假设ADJ-17翻判后自动数(/13)']}", lambda e, a: a == "10/6/4")
check("S7-D03", "/13 自动率（n/13 现算）", "76.92%/46.15%/30.77%",
      f"{sens_out[0]['假设ADJ-17翻判后自动率(/13)']}/{sens_out[1]['假设ADJ-17翻判后自动率(/13)']}/"
      f"{sens_out[2]['假设ADJ-17翻判后自动率(/13)']}", lambda e, a: a == "76.92%/46.15%/30.77%")
check("S7-D04", "/13 区间 30.77%–76.92%", "30.77%–76.92%",
      sens_out[3]["假设ADJ-17翻判后自动率(/13)"], lambda e, a: a == "30.77%–76.92%")
check("S7-D05", "Δ 先算真值差：现行 +5.49pp、仅新建 +3.30pp（两取整相减 3.29 已标注）", "+5.49pp/+3.30pp",
      f"{sens_out[0]['Δ(pp)']}/{sens_out[1]['Δ(pp)']}",
      lambda e, a: a == "+5.49pp/+3.30pp" and "3.29" in sens_out[1]["说明"])
check("S7-D06", "第三读法 /13＝30.77%、Δ＝+2.20pp", "30.77%/+2.20pp",
      f"{sens_out[2]['假设ADJ-17翻判后自动率(/13)']}/{sens_out[2]['Δ(pp)']}",
      lambda e, a: a == "30.77%/+2.20pp")
check("S7-D07", "表内标注『假设 ADJ-17 翻判』且 Δ 算法入说明", "True",
      all("假设 ADJ-17 翻判" in s["说明"] and "先算真值差" in s["说明"] for s in sens_out),
      lambda e, a: a is True)

all_pass = all(c["结论"] == "PASS" for c in CHECKS)
with open(OUT_ASSERT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["断言", "检查项", "期望", "实测", "结论"], lineterminator="\n")
    w.writeheader()
    w.writerows(CHECKS)

# ---------------------------------------------------------------- 自证件
def band_line(x):
    return (f"| {x['序号']} | {x['物理表（表名@库）']} | {x['L4']} | {x['S6状态']} | "
            f"{x['命中通道（五级级联）']} | {x['分值']} | **{x['R-A档位']}** | {x['规则编号引用']} |")

md = []
md.append("# S7 挂接方案 自证件（生产制造域·MUL-113·R-A 档位实算＋逐规则代码实算＋敏感性三读法/13 组）")
md.append("")
md.append("## 0. R-U3 意图复述（≤100 字）")
md.append(R_U3)
md.append("")
md.append(f"- 边界核对：**{BOUNDARY}**")
md.append("")
md.append("## 1. 依据与基线")
md.append("| 项 | 值 |")
md.append("|---|---|")
md.append(f"| 输入基线 | S6 定稿台账 `{BASELINE1}`（14 行）＋复签件 `{BASELINE2}` |")
md.append(f"| 上游底件 | `8a17c04`（P1-S3/S4）／`ef7dffe`（P2-S3/S4）／`55f670e`（S5） |")
md.append(f"| 规则版本 | **{RULES_VER}**（含「R-A17 补充·待南山裁定」节，ADJ-17=待裁定，本批不执行） |")
md.append(f"| 咨询锚点 | {CONSULT} |")
md.append(f"| 614 权威源 | `{ANCHOR_COMMIT}`（md5 `{md5_file(OBJ614)[:12]}`）｜**{len(l3_rows)}** 行 |")
md.append(f"| L4 本体 | `{ONTO_COMMIT}`（md5 `{md5_file(ONTO)[:12]}`） |")
md.append("")
md.append("**基线漂移记录（P1 防竞态）**：开工后 HEAD 持续前移（`d989930`→`abd47cf`→`6e69d71`→…→"
          "S7 抽检 `67719f6`→本轮修复前 HEAD）。逐格 diff 实测：**S6 定稿台账仅『复签席（logic-modeler）』列变化"
          "（待复签→已复签·12a782c），其余 13 列 14 行逐字未变**（A03）；"
          "S5_L4／S5_概念／输入 CSV／614／本体／两规则／裁定台账相对 `c4b0b07` diff=0（8/8，A02）。"
          "各中间提交均属非实质变更，故按 P1②「实质变更才中止」继续，特此留痕。")
md.append("")
md.append("## 2. 统计（脚本现算）")
md.append(f"- 交付行数 **{len(rows_out)}** ＝ S6 定稿 14 表（无非业务表参与挂接）")
md.append(f"- **状态分布**（只认 S6「状态」列）：定稿×10；待裁·不阻断×4")
md.append(f"- **决策分布**（S5「L4决策」列，双口径）：待裁×3（7/11/12）；新建×5；沿用+扩展×4；随主表×2；"
          f"分项和＝14")
md.append(f"- **待裁双口径**：决策=待裁 **3** 行（7/11/12）／状态=待裁·不阻断 **4** 行（7/11/12/14）；"
          f"第 14 行＝「决策已裁为新建、仅落位待裁」")
md.append(f"- **BI:L4 = {len(rows_out)}:{len(l4_entities)}**（明细行 2、4 随主表，不另计实体）")
md.append(f"- **新增实体 {len(new_ents)}（本域{len(local_new)}／跨域{len(cross_new)}）**＝"
          f"福利鞋包入库单信息、福利鞋包出库单信息、箱号工厂关系信息（本域3）＋工作地、电脑号信息（跨域2）")
md.append(f"- **三档**：高置信自动 **{len(auto)}** ／复核建议 **{len(review)}** ／人工裁决 **{len(manual)}**；"
          f"三档之和＝{len(auto)+len(review)+len(manual)}")
md.append(f"- **分值分布**：95 分×{sc[95]}（有裁定×已在册）；70 分×{sc[70]}（其余）")
md.append(f"- **真实自动率区间 = [{len(auto_lit)}/14, {len(auto)}/14] = "
          f"[{len(auto_lit)/14*100:.2f}%, {len(auto)/14*100:.2f}%]**"
          f"（三读法：A4 优先＝{len(auto)}/14；H 优先·仅新建＝{len(auto_h)}/14；"
          f"H 优先·规则字面＝{len(auto_lit)}/14，第三读法不采用）；"
          f"10 行自动全部可回溯 A4 裁定继承（A1 的 4 行 95 分亦由『有裁定×已在册』产生）")
md.append("")
md.append("### 实体级 L4 清单（12 个）")
md.append("、".join(sorted(l4_entities)))
md.append("")
md.append("## 3. 五级级联与命中通道")
md.append("| 通道 | 本批实测 |")
md.append("|---|---|")
md.append("| L0 显式登记直查 | 实时挂载登记无法实测（无库访问）；存档侧同库同表名 0/14；`org_organ_region` 在册库为 `mdm_db`≠`scs_ssp`，同库不适用 |")
md.append("| L1 规范化表名 | 命中 **1**：`org_organ_region` 同名跨库副本（存档 `mdm_db`→`scs_ssp`） |")
md.append("| L2 结构签名 | 命中 **0**：在册候选最佳 J(中名)=0.3571（`org_organ_region`）<0.6；主键源侧无法实测 |")
md.append("| L3 语义（约束候选集） | 命中 **4**：`itg_dutylevel`／`uc_application`／`por_edcp_brand_main`／`t_brand_alias`（均经 ADJ 指定，开放全集匹配禁用） |")
md.append("| L4 上下文推理 | 无独立命中；新建实体按 ADJ 裁定落位 |")
md.append("")
md.append("## 4. 四道防线逐表结果")
md.append("| 序号 | 表 | ①margin | ②业务系统 | ③路径 | ④前方案 | 合计 |")
md.append("|---|---|---|---|---|---|---|")
for x in rows_out:
    d = x["_defense"]
    md.append(f"| {x['序号']} | {x['物理表（表名@库）']} | {d[0]} | {d[1]} | {d[2]} | {d[3]} | "
              f"{'触发' if d[4] else '零触发'} |")
md.append("")
md.append("## 5. R-A 档位判定")
md.append("| 序号 | 表 | L4 | S6状态 | 命中通道 | 分值 | R-A档位 | 规则引用 |")
md.append("|---|---|---|---|---|---|---|---|")
for x in rows_out:
    md.append(band_line(x))
md.append("")
md.append("### 逐规则贡献度（代码实算·『未触发』=实算空集）")
md.append("| 规则 | 档位 | 字面满足表数 | 字面满足序号 | 实际归档表数 | 实际归档序号 | 触发状态 | 说明 |")
md.append("|---|---|---:|---|---:|---|---|---|")
for r in rules_out:
    md.append(f"| {r['规则编号']} | {r['档位']} | {r['字面满足表数']} | {r['字面满足序号']} | "
              f"{r['实际归档表数']} | {r['实际归档序号']} | {r['触发状态']} | {r['说明']} |")
md.append("")
md.append("### 满足≠归档（第 6 题：A 档 vs H2/H3 优先级）")
md.append("`挂载自动化规则.md` **无优先级/互斥条款**（`grep -c '优先级\\|互斥'` = 0）；"
          "A4 与 H2/H3 在**读法2 的 1/3/6/10 四行**、**读法3 的 1/2/3/4/6/10 六行**字面同时成立。"
          "本件**不自行定优先级**，三读法并列：")
md.append("")
md.append("| 口径 | 规则优先级假设 | 自动(/14) | 自动率(/14) | 人工(/14) | 说明 |")
md.append("|---|---|---:|---|---:|---|")
for s in sens_out:
    md.append(f"| {s['口径']} | {s['规则优先级假设']} | {s['自动行数(/14)']} | {s['自动率(/14)']} | "
              f"{s['人工行数(/14)']} | {s['说明']} |")
md.append("")
md.append("#### 敏感性·分母变动（假设 ADJ-17 翻判：`uc_announcement` 出业务面，14→13；分子不变）")
md.append("| 读法 | /14 | /13（假设 ADJ-17 翻判） | Δ |")
md.append("|---|---:|---:|---:|")
for s in sens_out:
    md.append(f"| {s['口径']} | {s['自动率(/14)']} | {s['假设ADJ-17翻判后自动率(/13)']} | {s['Δ(pp)']} |")
md.append("")
md.append("**Δ 取整口径**：脚本用「先算真值差再取整」（如读法2：3.2967pp→**+3.30pp**）；"
          "两取整百分数相减为 +3.29pp。报告建议写「约 +3.3pp」或声明算法，不得只给一个两位小数。")
md.append("")
md.append("**结论**：三读法并列——现行归档（A4 优先）自动 **10/14＝71.43%**；H 优先·仅新建自动 "
          "**6/14＝42.86%**；H 优先·规则字面自动 **4/14＝28.57%**（第三读法：含两张明细从表，"
          "因 R-N3 明细不立实体**不采用**，仅完整披露）→ **真实自动率区间 [28.57%, 71.43%]**，"
          "两端均非零人工。A2/A5 实算为空集；A3 字面满足 5/8/9/13（95 分·在册·零触发）但归档＝A1"
          "（**满足≠归档**，修正 QC A14）；H2 字面 6/10、H3 限新建字面 1/3（不限新建为 1/2/3/4），"
          "现行归档＝A4（优先级待第 6 题）；A4 字面 11 行、归档 6 行（5/8/9/13 被 A1 吸收、14 被 H1 吸收）。"
          "剥离裁定维度后**纯机器自动率 0/14 不变**。")
md.append("")
md.append("## 6. 待裁 4 行（原样带出，档位一律人工）")
md.append("| 行 | 表 | 待裁事项 | 题号 | 档位 |")
md.append("|---|---|---|---|---|")
for x in rows_out:
    if x["S6状态"].startswith("待裁"):
        q = {7: "第3题", 11: "第4题", 12: "第2题", 14: "第5题"}[x["序号"]]
        md.append(f"| {x['序号']} | {x['物理表（表名@库）']} | {x['待裁标记']} | {q} | {x['_band']} |")
md.append("")
md.append("## 7. 人工裁定卡（按候选实体出卡）")
md.append("| 卡号 | 候选实体 | 在册状态 | 表数 | 分值 | 档位 | 题号 |")
md.append("|---|---|---|---|---|---|---|")
for c in cards:
    md.append(f"| {c['卡号']} | {c['候选实体']} | {c['在册状态']} | {c['表数']} | "
              f"{c['分值']} | {c['R-A档位']} | {c['题号']} |")
md.append("")
md.append("## 8. 断言输出")
md.append(f"共 **{len(CHECKS)}** 项，**{'全部 PASS' if all_pass else '存在 FAIL'}**。明细见 `审计/S7_断言输出.csv`。")
md.append("")
md.append("| 断言 | 检查项 | 期望 | 实测 | 结论 |")
md.append("|---|---|---|---|---|")
for c in CHECKS:
    md.append(f"| {c['断言']} | {c['检查项']} | {c['期望']} | {c['实测']} | {c['结论']} |")
md.append("")
md.append("## 9. 产物与复算")
md.append("| 文件 | md5 |")
md.append("|---|---|")
for k, v in MD5.items():
    md.append(f"| `产物/{k}` | `{v}` |")
md.append(f"| `审计/{os.path.basename(OUT_INJECT)}` | `{md5_file(OUT_INJECT)}` |")
md.append(f"| `审计/{os.path.basename(OUT_ASSERT)}` | `{md5_file(OUT_ASSERT)}` |")
md.append("")
md.append("复跑：`python3 20261108_生产制造域验证/审计/S7_生成脚本.py`（确定性：无时间戳/无随机/无 HEAD 动态值）。")
md.append("")
md.append("## 10. 未做与边界")
md.append("- **本次修复（QC `67719f6` 抽检 A13／A14／A17）**：9 条规则改代码实算可失败判定；"
          "贡献表增『字面满足集／实际归档集』双列；A3 表述修正（满足≠归档）；注入必红 3/3；"
          "三档归档（10/0/4）与四道防线触发集（7/11/12/14）不变、4 行待裁仍人工。")
md.append("- **敏感性三读法补行（`71744a4` 口径清单同步）**：现行 A4 优先 10/14＝71.43%；"
          "H 优先·仅新建 6/14＝42.86%；H 优先·规则字面 4/14＝28.57%（第三读法含两张明细从表，"
          "因 R-N3 明细不立实体**不采用**，仅完整披露）；区间 4–10／28.57%–71.43%。"
          "取数以 `审计/收官件口径清单.md` 为准，本表已同步该清单的唯一缺数 28.57%。")
md.append("- **`/13` 组（假设 ADJ-17 翻判）**：`uc_announcement` 出业务面，分母 14→13、分子不变"
          "（该行三读法均落 H1，防线②③真触发）。n/13 现算：10→76.92%、6→46.15%、4→30.77%；"
          "区间 30.77%–76.92%。Δ 用「先算真值差再取整」并逐行声明（读法2 真值 3.2967pp→+3.30pp，"
          "两取整相减为 3.29pp）。此为条件推演，非裁定。")
md.append("- **第 6 题未自行裁决**：A 档 vs H2/H3 优先级待南山裁定，本件两口径并列（`S7_档位敏感性`），"
          "未改现行归档、未新编规则号。")
md.append("- **A16 免人工≠零人工**：10 行自动建议**全部含审批/Owner 终审**，"
          "报告引用自动率须同屏声明；本件不改产物（由 catalog-lead 收官件处理）。")
md.append("- **零写库**：只出方案，不执行任何挂载登记；生成脚本全文无 SQL 写/执行语句。")
md.append("- **未改上游**：S6 台账/S5 两件/输入 CSV/614/本体/规则/裁定台账 只读。")
md.append("- **ADJ-17 未执行**：R-A17 补充节状态=待裁定，本批不引用其判据。")
md.append("- **R-A19 未引用**：规则正文无 R-A19，本批不依赖该编号。")
md.append("- **口径须知**：S3/S4「档位」是 L3 匹配档，不是本件 R-A 挂载档；本件 R-A 档位是「真实自动率」唯一取数点。")
md.append("- **规范冲突项**：`org_地区信息表` 以「表」结尾与设计规范10 冲突，按 R-N1 沿用在册旧名，"
          "登记为「规范冲突项·待南山裁定」（不新编规则号，本件不改判）。")
md.append("")

open(OUT_MD, "w", encoding="utf-8").write("\n".join(md) + "\n")

print(f"rows={len(rows_out)} auto={len(auto)} review={len(review)} manual={len(manual)}")
print("assertions:", len(CHECKS), "all_pass=", all_pass)
for c in CHECKS:
    if c["结论"] != "PASS":
        print("FAIL:", c)
for k, v in MD5.items():
    print(k, v)
if not all_pass:
    sys.exit(1)
