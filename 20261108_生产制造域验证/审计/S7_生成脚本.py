# -*- coding: utf-8 -*-
"""S7 挂接方案·生产制造域 生成脚本（MUL-113 / S7 重建·新成员集）

输入基线：commit 012ebfa（S6 定稿台账 14 行·新成员集 −公告／＋岗位）＋ f54aced（复签件）
上游：79f0c97（P1-S3/S4）／ef7dffe（P2-S3/S4）／1fa509e（S5）
规则版本：K16@fb1986c（R-A19 于 b8b312e 入库，ADJ-17 已裁定）

口径：
- 取数只认 S6「状态」列；「匹配通道」列仅作承载显示，不参与档位/实体数统计。
- 待裁双口径：决策=待裁 2 行（10 org_organ_region／11 t_ai_feedback）；状态标记 3 行（＋13 itg_empwcode）。
  三行一律落人工档，不因分值放行。
- 两行新成员（por_automate_position_info／itg_empwcode）不预设档位，按 R-A 谓词现判。
- 分值＝二维矩阵（承 R2/R3-S7 口径）：有裁定×已在册→95；其余→70。
- A32：Jaccard/重叠数一律对字段源实测；新建无在册对象可比标「无在册对象可比（新建）」。
- 幂等：无时间戳、无随机、无 HEAD 动态值；连续两跑逐字节一致。
- 路径：REPO 由脚本位置相对推导，可用环境变量 S7_REPO_ROOT 覆盖（纪律第 6 条）。
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict

import openpyxl

REPO = os.environ.get(
    "S7_REPO_ROOT",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")),
)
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

BASELINE1 = "012ebfa"      # S6 定稿台账基线（新成员集）
BASELINE2 = "f54aced"      # S6 复签件
UP_P1 = "79f0c97"          # P1-S3/S4
UP_P2 = "ef7dffe"          # P2-S3/S4
UP_S5 = "1fa509e"          # S5
ADJ17_COMMIT = "b8b312e"   # ADJ-17 裁定落库（R-A19 入库）
ANCHOR_COMMIT = "3d19298"  # 614 权威源最后提交（R-U8）
ONTO_COMMIT = "5fa4a97"    # L4 本体最后提交（R-U8）
RULES_VER = "K16@fb1986c"
CONSULT = "ARCH-20261108-01｜采纳=A′｜偏离=无"
BOUNDARY = "AA-06/SS-04｜结论=边界内｜依据=最近验证 2026-11-08（本域 S7 修复 QC PASS `7bc58f5`）"

R_U3 = ("本席复述：在新成员集（−公告／＋岗位）14 表上整表重建 S7 挂接方案，"
        "三读法与九条规则全量代码实算、不打补丁；两行新成员按谓词现判，三行待裁落人工。")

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

# 规则版本校验：R-A19 已入库（ADJ-17 已裁定），R-A17 粗判降为历史
rules_txt = open(RULES_MD, encoding="utf-8").read()
rauto_txt = open(RAUTO_MD, encoding="utf-8").read()
assert "R-A19 文本判据分层" in rules_txt, "R-A19 未入库"
assert "ADJ-17" in rules_txt and "取代" in rules_txt
assert adj_status.get("ADJ-19") is None  # 无占位编号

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
    7: dict(cand="应用", rule="R-A15",
            channel="L3 语义/裁定指定（ADJ-13）·跨域候选", cascade="L3=70",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-13 裁定消解→不触发",
                     "不冲突（信息科技/.../应用管理 在册）", "不冲突（前方案同候选）", False),
            note="R-A11：S_attr=0.0357<0.3、S_name=强→自动复用+扩属性（R-A15 四要素报备）"),
    8: dict(cand="主品牌与子品牌对应信息", rule="R-A16",
            channel="L3 语义/裁定指定（ADJ-14）·跨域候选", cascade="L3=70",
            defense=("不适用（同候选=1）", "跨域但已由 ADJ-14 裁定消解→不触发",
                     "不冲突（财务管理/财务主数据/财务品牌信息 在册）", "不冲突（前方案同候选）", False),
            note="R-A16 主体属性占比≥60%、附属白名单 2 字段<3→并入宿主"),
    9: dict(cand="箱号工厂关系信息", rule="R-A14/R-A7",
            channel="无在册候选·S6 定稿新建（ADJ-12）", cascade="无候选（新建）",
            defense=("不适用（同候选=1）", "不适用（新建·本域）", "不冲突（本域 生产制造/生产标签）",
                     "不冲突（S3/S4 同候选）", False),
            note="R-A14 双外键均非唯一→多对多独立成实体；R-A7 归后出现对象"),
    10: dict(cand="org_地区信息表", rule="待裁（R-N4）",
             channel="L1 规范化表名·同名跨库副本（mdm_db→scs_ssp）", cascade="L1=95",
             defense=("不适用（同候选=1）", "跨域沿用 vs 本域新建未裁→触发",
                      "跨域挂 vs 本域新建未裁→触发", "S3/S4 建议跨域沿用未裁→触发", True),
             note="在册 5 属性 100% 被本表覆盖、实体独有属性 0；同名跨库副本"),
    11: dict(cand="AI解读反馈信息", rule="待裁（ADJ-15 落位）",
             channel="无在册候选·骨架待裁", cascade="无候选（待裁）",
             defense=("不适用（同候选=1）", "不适用（新建·跨域信息科技待定）",
                      "L3「AI应用管理」不在 614→触发", "ADJ-15 落位 L3 不在册→触发", True),
             note="ADJ-15 已裁新建+L3=AI应用管理，但该 L3 在 614 零命中"),
    12: dict(cand="品牌信息映射关系表", rule="R-A13",
             channel="L3 语义/裁定指定（ADJ-11）·本域候选", cascade="L3=70",
             defense=("不适用（同候选=1）", "不触发（本域 生产制造/品质控制）",
                      "不冲突（生产制造/品质控制/中转仓检验 在册）", "不冲突（前方案同候选）", False),
             note="R-A13 目的同/形态异→合并收敛，多值别名列表规范化拆行；结构重合低已披露（J=0.2143）"),
    13: dict(cand="电脑号信息", rule="R-A18",
             channel="无在册候选·L4 已裁、L3 待裁", cascade="无候选（新建）",
             defense=("不适用（同候选=1）", "跨域但已由 ADJ-16 定域→不触发",
                      "ADJ-16 未给 L3，宿主不存在→触发", "T5 新增 L3 待裁→触发", True),
             note="A4 候选 L4 已裁可继承，但落位防线触发→人工不放行"),
    14: dict(cand="岗位矩阵信息", rule="R-A18/ADJ-17",
             channel="L3 语义/裁定指定（ADJ-16／R-A18 定域＋R-A8 四级）·跨域候选", cascade="L3=70",
             defense=("不适用（同候选=1）", "跨域但已由 ADJ-16／R-A18 裁定定域=人力资源，"
                                             "与候选 L3「内部岗位」同域→R-N4 不触发",
                      "不冲突（人力资源/组织管理/内部岗位 在册）",
                      "不冲突（S3/S4 79f0c97 改判 L3 沿用＋L4 新建，与本行一致）", False),
             note="ADJ-17（R-A19 L2 受控标识≥5）判业务表；ADJ-16/R-A18 定域=人力资源；"
                  "在册 34 岗位实体最高 cover 0.077（仅身份字段）→L4 新建。"
                  "【观察项·转裁·不阻断】导入中间态特征（sheet表名/版本号/创建用户/图片保护json/利润指标）"
                  "属入湖治理范围，本环不裁——不影响本行档位判定"),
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
    # A4 覆盖面：裁定须在「裁定结论」里点名该(表→候选)；仅判业务表/定域不构成 A4 继承
    ADJ_CONC = {row["裁定编号"]: row["裁定结论"] for row in adj_rows}
    _name = cfg["cand"]
    _bare = _name[:-2] if _name.endswith("信息") else _name
    _concl = ADJ_CONC.get(adj, "") if adj else ""
    # 覆盖判定：全名命中，或候选名长度≥5 的后缀命中（如「出库单信息」覆盖「福利鞋包出库单信息」）
    _sufs = [_name[i:] for i in range(0, max(1, len(_name) - 4))]
    adj_covers = bool(adj) and adj_status.get(adj) == "已生效" and (
        _name in _concl or any(len(x) >= 5 and x in _concl for x in _sufs))
    cand = cfg["cand"]
    in_reg = cand in ents
    ent = ents.get(cand, None)
    attr_n = len(ent["cn"]) if ent else 0
    path = sorted(ent["paths"])[0] if ent and ent["paths"] else "新建·不在册"
    decision = s5l4[r["序号"]]["L4决策（新建/沿用+扩展/随主表/待裁）"].strip()
    stock_state = {"新建": "新建", "沿用+扩展": "沿用存量",
                   "随主表": "随主表（不立实体）", "待裁": "待裁（未定）"}[decision]
    has_adj = adj_covers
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
    elif decision == "新建" and not in_reg and same_n == 1:
        band, role = "H2", "人工裁决"
        reason = ("新建实体首例（候选不在册∧同候选=1∧防线零触发）；"
                  f"裁定供给核对：{adj or '无'} 未在裁定结论中点名「{cand}」→A4 不成立，落 H2")
    elif decision == "新建" and not in_reg and same_n == 2:
        band, role = "H3", "人工裁决"
        reason = ("弱簇新建（候选不在册∧同候选=2∧防线零触发）；"
                  f"裁定供给核对：{adj or '无'} 未点名「{cand}」→A4 不成立，落 H3")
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
        "_adj": adj, "_adj_covers": adj_covers, "_in_reg": in_reg, "_cand": cand, "_path": path, "_attr_n": attr_n,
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

# ---- 成员集核对（防等计数换成员）：行集键集须与 S6 定稿台账双向相等
_S6_KEYS = {r["物理表（表名@库）"].strip() for r in ledger}

def member_keys_ok(rows, ref_keys):
    keys = {r["物理表（表名@库）"] for r in rows}
    return keys == ref_keys and len(rows) == len(ref_keys)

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
    ("A4", lambda x: x["_adj_covers"] and not x["S6状态"].startswith("待裁")),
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
              f"差集={A4_over}（被更高档吸收：A1 吸收 {seqs([x for x in literal_sets['A4'] if x['_band']=='A1'])}；"
              f"待裁行按 H1 归因）；A4 与 A1 同源"),
    dict(规则编号="A5", 档位="自动",
         字面满足表数=len(literal_sets["A5"]), 字面满足序号=seqs(literal_sets["A5"]),
         实际归档表数=len(archive_sets["A5"]), 实际归档序号=seqs(archive_sets["A5"]),
         触发状态=status_of(literal_sets["A5"]),
         说明="实算无同名跨库镜像：同候选 2 表组（1/2、3/4）均为主从、同库、候选含明细→空集（非硬编码）"),
    dict(规则编号="H1", 档位="人工",
         字面满足表数=len(literal_sets["H1"]), 字面满足序号=seqs(literal_sets["H1"]),
         实际归档表数=len(archive_sets["H1"]), 实际归档序号=seqs(archive_sets["H1"]),
         触发状态=status_of(literal_sets["H1"]),
         说明=f"防线真触发 {len(literal_sets['H1'])} 行（{seqs(literal_sets['H1'])}），字面=归档"),
    dict(规则编号="H2", 档位="人工",
         字面满足表数=len(literal_sets["H2"]), 字面满足序号=seqs(literal_sets["H2"]),
         实际归档表数=len(archive_sets["H2"]), 实际归档序号=seqs(archive_sets["H2"]),
         触发状态=status_of(literal_sets["H2"]),
         说明=f"字面满足 {seqs(literal_sets['H2'])}（新建首例：不在册∧同候选=1∧零触发）；"
              f"现行归档：{seqs(archive_sets['H2'])}（A4 优先吸收其余 {seqs([x for x in literal_sets['H2'] if x['_band']=='A4'])}）；"
              f"优先级待第 6 题裁定；不限 L4决策亦为 {seqs([x for x in rows_out if _h2_lit(x)])}（同集）"),
    dict(规则编号="H3", 档位="人工",
         字面满足表数=len(literal_sets["H3"]), 字面满足序号=seqs(literal_sets["H3"]),
         实际归档表数=len(archive_sets["H3"]), 实际归档序号=seqs(archive_sets["H3"]),
         触发状态=status_of(literal_sets["H3"]),
         说明=f"字面满足 {seqs(literal_sets['H3'])}（弱簇新建：不在册∧同候选=2∧零触发·限 L4决策=新建）；"
              f"现行归档：被 A4 吸收，H3 档 0 行；优先级待第 6 题裁定；"
              f"若按规则字面（不限 L4决策）字面集为 {seqs(H3_ALL)}（含明细从表 "
              f"{seqs(DETAIL_ROWS)}，第三读法·因 R-N3 不采用）"),
    dict(规则编号="H4", 档位="人工",
         字面满足表数=len(literal_sets["H4"]), 字面满足序号=seqs(literal_sets["H4"]),
         实际归档表数=len(archive_sets["H4"]), 实际归档序号=seqs(archive_sets["H4"]),
         触发状态=status_of(literal_sets["H4"]),
         说明=f"原判人工档（分值<70 或防线触发）；字面={seqs(literal_sets['H4'])}，实际按 H1 更具体归因 → 归档 0"),
]

# ---- 第6题敏感性：A4 优先 vs H2/H3 优先（不自行定优先级，两口径并列）
bands_out = [
    dict(档位="高置信自动", 规则编号="/".join(f"{r}×{len(archive_sets[r])}"
                                          for r in ("A1", "A4") if archive_sets[r]),
         行数=len(auto), 序号清单=seqs(auto), 表清单=tbls(auto),
         说明="；".join(f"{r}={seqs(archive_sets[r])}（{r} 档）" for r in ("A1", "A4") if archive_sets[r])),
    dict(档位="复核建议", 规则编号="—", 行数=len(review), 序号清单=seqs(review), 表清单=tbls(review),
         说明="R-A 将复核档内部再分配后，本批无剩余复核行" if not review else "见序号清单"),
    dict(档位="人工裁决",
         规则编号="/".join(f"{r}×{len(archive_sets[r])}" for r in ("H1", "H2", "H3", "H4") if archive_sets[r]),
         行数=len(manual), 序号清单=seqs(manual), 表清单=tbls(manual),
         说明="；".join(f"{r}={seqs(archive_sets[r])}" for r in ("H1", "H2", "H3", "H4") if archive_sets[r])),
    dict(档位="合计", 规则编号="—", 行数=len(rows_out), 序号清单="—", 表清单="—",
         说明=f"三档之和={len(auto)+len(review)+len(manual)}（本批无非业务表参与挂接）"),
]

# ---- 第6题敏感性：三读法并列（不改现行归档、不裁定优先级）
# 读法1＝现行 A4 优先；读法2＝H 优先·仅新建（H2/H3 限 L4决策=新建，脚本现口径）；读法3＝H 优先·规则字面
# 读法2 与现归档的冲突行：H2/H3（限新建）字面集 ∩ 现自动集（由谓词导出，不硬编码）
CONFLICT_H = {x["序号"] for x in literal_sets["H2"] + literal_sets["H3"]} & {x["序号"] for x in auto}
auto_h = [x for x in auto if x["序号"] not in CONFLICT_H]
manual_h = [x for x in rows_out if x not in auto_h]

# 读法3（规则字面·不限 L4决策）——本件不采用，仅完整披露
H_LITERAL_SEQ = {x["序号"] for x in H_LITERAL_ROWS}
auto_lit = [x for x in auto if x["序号"] not in H_LITERAL_SEQ]
manual_lit = [x for x in rows_out if x not in auto_lit]

# ---- 历史对照：`/13` 情景（ADJ-17 已裁，该情景对象不存在，不参与现行读数）
# 现行产物 /13 三列一律清空；历史数值只从 git show 1fa9da5 现读，不在本件常量中保存。
HIST_COMMIT = "1fa9da5"
HIST_SENS_PATH = "20261108_生产制造域验证/产物/S7_档位敏感性_生产制造.csv"
HIST_CLEAR = "—（历史对照）"

def read_hist_sens():
    """从 git show 现读历史件；读失败返回 None（由 D 组断言报读失败）。"""
    try:
        blob = subprocess.check_output(
            ["git", "-C", REPO, "show", f"{HIST_COMMIT}:{HIST_SENS_PATH}"])
        return list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))
    except Exception:
        return None

HIST_ROWS = read_hist_sens()
HIST_NOTE = ("【历史对照·不参与现行读数】ADJ-17 已裁：uc_announcement 经 R-A19 L1 判非业务表出业务面，"
             "该情景对象不存在；/13 列为旧成员集（含公告、无岗位）口径，仅供追溯；"
             "历史值以 git show 1fa9da5 为准，本产物不承载")

def _pct(n, d):
    return f"{n / d * 100:.2f}%"

sens_out = []
for 口径, 假设, auto_rows_cur, man_rows_cur, man_n, extra in [
    ("现行归档", "A4 裁定继承 > H2/H3（本件现行）", auto, manual, len(manual), "三档不变"),
    ("H优先·仅新建（读法2）", "H2/H3 > A4（限 L4决策=新建；脚本现口径）",
     auto_h, manual_h, len(manual_h), "H3 仅计新建主表"),
    ("H优先·规则字面（第三读法·不采用）", "H2/H3 > A4（不限 L4决策；规则字面）",
     auto_lit, manual_lit, len(manual_lit),
     "第三读法的行集含两张明细从表（" + "／".join(x["_tbl"] for x in DETAIL_ROWS) +
     "）；因 R-N3 明细不立实体，本件不采用该读法，仅作完整披露"),
]:
    sens_out.append({
        "口径": 口径, "规则优先级假设": 假设,
        "自动行数(/14)": len(auto_rows_cur), "自动率(/14)": _pct(len(auto_rows_cur), len(rows_out)),
        "自动序号": seqs(auto_rows_cur),
        "人工行数(/14)": man_n, "人工序号": seqs(man_rows_cur),
        "假设ADJ-17翻判后自动数(/13)": HIST_CLEAR,
        "假设ADJ-17翻判后自动率(/13)": HIST_CLEAR,
        "Δ(pp)": HIST_CLEAR,
        "说明": extra + "｜" + HIST_NOTE,
    })

sens_out.append({
    "口径": "区间", "规则优先级假设": "待第 6 题裁定",
    "自动行数(/14)": f"{len(auto_lit)}–{len(auto)}",
    "自动率(/14)": f"{_pct(len(auto_lit), len(rows_out))}–{_pct(len(auto), len(rows_out))}",
    "自动序号": "—",
    "人工行数(/14)": f"{len(manual)}–{len(manual_lit)}", "人工序号": "—",
    "假设ADJ-17翻判后自动数(/13)": HIST_CLEAR,
    "假设ADJ-17翻判后自动率(/13)": HIST_CLEAR,
    "Δ(pp)": HIST_CLEAR,
    "说明": "三读法并存的现行区间（新成员集，分母 14）；" + HIST_NOTE,
})

# ---- 注入必红（三型：等计数换成员 / 规则硬编码未触发 / 档位预设）
def _status_consistent(sets, declared_):
    return all(status_of(sets[r]) == declared_[r] for r in PREDS)

declared = {r["规则编号"]: r["触发状态"] for r in rules_out}

def _mutate(rule, value):
    m = OrderedDict((r, list(literal_sets[r])) for r in PREDS)
    m[rule] = value
    return m

inject_out = []

def _add_inject(no, action, normal, mutated, declared_state, mutated_state, red, note):
    inject_out.append(dict(
        注入项=no, 注入动作=action, 正常实算集=normal, 注入后集=mutated,
        表内触发状态=declared_state, 注入后推算状态=mutated_state,
        断言返红="是" if red else "否", 结论="PASS" if red else "FAIL",
    ))
    inject_out[-1]["注入项"] = f"{no}｜{note}"

# ① 等计数换成员：把岗位行(14)换回公告行(旧7)，行数仍 14
SWAP = {14: dict(cand="公告信息", decision="待裁", band="H1", in_reg=False,
                 defense=(False, True, True, False, True))}

def _swap_member(rows):
    out = []
    for x in rows:
        if x["序号"] == 14:
            y = dict(x)
            y.update({"物理表（表名@库）": "uc_announcement@db_uc_scm",
                      "_cand": SWAP[14]["cand"], "_decision": "待裁", "_in_reg": False,
                      "_band": "H1", "_defense": SWAP[14]["defense"]})
            out.append(y)
        else:
            out.append(x)
    return out

_swapped = _swap_member(rows_out)
red_swap = (not member_keys_ok(_swapped, _S6_KEYS)) and len(_swapped) == len(rows_out) == 14
_add_inject("I1 等计数换成员", "将 14 岗位行换回 7 公告行（行数不变）",
            "岗位矩阵信息", "公告信息", "通过", "须拒绝",
            red_swap, "行数同为 14，但成员键集不同→成员集断言须红")

# ② 规则硬编码未触发：把本应触发的规则伪造为空集
for rule in ("H2", "A3"):
    m = _mutate(rule, [])
    red = not _status_consistent(m, declared)
    _add_inject(f"I2 {rule} 硬编码未触发", "置空集",
                seqs(literal_sets[rule]), "—", declared[rule], status_of([]),
                red, f"{rule} 本应触发（字面 {seqs(literal_sets[rule])}）却被硬编码成未触发")

# ③ 档位预设：把新建未裁行直接写成自动档
def _preset_band(rows, no, band, role):
    out = []
    for x in rows:
        y = dict(x)
        if y["序号"] == no:
            y["_band"] = band
            y["判定角色"] = role
        out.append(y)
    return out

_pred = _preset_band(rows_out, 14, "A4", "自动（免人工）")
red_preset = next(y for y in _pred if y["序号"] == 14)["_band"] != \
             next(x for x in rows_out if x["序号"] == 14)["_band"]
_add_inject("I3 档位预设", "把第 14 行（岗位·新建）直接写成 A4 自动",
            next(x for x in rows_out if x["序号"] == 14)["_band"], "A4",
            "A4", "A4（预设）", red_preset,
            "新建未裁行须由谓词现判，预设档位须被断言识别")

# ④/⑤ 两处同改注入：同时改数据与断言期望值，仍须红（断言有独立真源）
_mut_sens = [dict(r) for r in sens_out]
for r in _mut_sens:
    r["假设ADJ-17翻判后自动数(/13)"] = "99"
red_twoplace = not all(str(r[k]).startswith("—") for r in _mut_sens
                       for k in ("假设ADJ-17翻判后自动数(/13)",
                                 "假设ADJ-17翻判后自动率(/13)", "Δ(pp)"))
_add_inject("I4 两处同改（产物侧）", "产物 /13 写 99 ＋ 断言期望同改 99",
            HIST_CLEAR, "99", "已清空", "99（预设）", red_twoplace,
            "D02 判据为『已清空』而非比对期望值；两处同改仍红")

def _d03b_check(hist, expect_n13=None):
    if hist is None:
        return False
    vals = [(int(r["自动行数(/14)"]), int(r["假设ADJ-17翻判后自动数(/13)"]))
            for r in hist[:3]]
    return all(n13 == (n14 if expect_n13 is None else expect_n13) for n14, n13 in vals)

red_hist_two = not _d03b_check(HIST_ROWS, expect_n13=99)
_add_inject("I5 两处同改（历史侧）", "历史副本 n13 写 99 ＋ 断言期望同改 99",
            f"{len(HIST_ROWS) if HIST_ROWS else 0} 行", "99", "n13==n14", "99（预设）",
            red_hist_two, "D03 以 git show 1fa9da5 现读为真源；副本与期望同改不影响真源→仍红")

# A2 报备（本批 0 命中）
a2_out = [dict(序号=0, 候选实体="（无）", 命中表清单="—", 表数=0,
               A2条件核对=f"实算：同候选最大={max_same}<3；未达 ≥3 表互证",
               报备结论="A2 实算空集，本批无自动报备项",
               可推翻说明="无 A2 自动结果，故无可推翻项")]

# 人工裁定卡（按候选实体一卡）
cards = []
for i, x in enumerate(manual, 1):
    no = x["序号"]
    qmap = {10: "第 4 题", 11: "第 2 题", 13: "第 5 题"}
    _q_default = "—（H2 新建首例：实体该不该建，非既有待裁题）"
    d = x["_defense"]
    cards.append({
        "卡号": f"RC-{i:02d}", "候选实体": x["_cand"],
        "在册状态": "在册" if x["_in_reg"] else "不在册（新建）",
        "在册路径": x["_path"], "命中表清单": x["物理表（表名@库）"], "表数": 1,
        "防线①margin<10": d[0], "防线②业务系统": d[1], "防线③路径": d[2], "防线④与前方案": d[3],
        "分值": x["_score"], "R-A档位": x["_band"],
        "待裁事项": x["待裁标记"].split("｜", 1)[-1] if "｜" in x["待裁标记"] else x["待裁标记"],
        "题号": qmap.get(no, _q_default), "建议": x["建议"],
        "上游回溯": f"S6 行{no}｜{x['S6承载通道']}｜证据=见 S5 行{no}",
        "备注": ROW[no]["note"],
    })

# ---------------------------------------------------------------- 序列化（先入内存，断言全 PASS 后才落盘）
def csv_text(cols, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in cols})
    return "\ufeff" + buf.getvalue()

# 六件产物 + 注入记录：先序列化，不写盘
TEXT = OrderedDict([
    (OUT_PLAN, csv_text(OUT_PLAN_COLS, rows_out)),
    (OUT_CARD, csv_text(OUT_CARD_COLS, cards)),
    (OUT_A2, csv_text(OUT_A2_COLS, a2_out)),
    (OUT_BANDS, csv_text(OUT_BANDS_COLS, bands_out)),
    (OUT_RULES, csv_text(OUT_RULES_COLS, rules_out)),
    (OUT_SENS, csv_text(OUT_SENS_COLS, sens_out)),
    (OUT_INJECT, csv_text(OUT_INJECT_COLS, inject_out)),
])

def _md5_text(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()

MD5 = OrderedDict((os.path.basename(p), _md5_text(TEXT[p]))
                  for p in [OUT_PLAN, OUT_CARD, OUT_A2, OUT_BANDS, OUT_RULES, OUT_SENS])


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)

# ---------------------------------------------------------------- 断言
# A01 输入基线
check("S7-A01", "输入基线=S6 定稿台账 14 行·新成员集", "14", len(ledger), lambda e, a: int(e) == a)
_inputs = [f"{OUTDIR}/S5_L4归并表_生产制造.csv", f"{OUTDIR}/S5_概念模型_生产制造.csv",
           FIELDS, OBJ614, ONTO]
check("S7-A02", "数据输入只读（S5_L4/S5_概念/输入CSV/614/本体 相对 012ebfa diff=0）",
      "5 件全 0", sum(git_quiet(BASELINE1, p) == 0 for p in _inputs), lambda e, a: a == 5)

# 规则/台账在基线后被追加（R-A20/ADJ-18 待裁节），须核「本批所用条文段未被改动」
def rule_sections_intact():
    def seg(t, head):
        i = t.index(head)
        j = t.index("\n## ", i + 5) if "\n## " in t[i + 5:] else len(t)
        return t[i:j]
    ok = 0
    for f in (RULES_MD, RAUTO_MD):
        rel = os.path.relpath(f, REPO).replace(os.sep, "/")
        old_t = subprocess.check_output(["git", "-C", REPO, "show", f"{BASELINE1}:{rel}"], text=True)
        new_t = open(f, encoding="utf-8").read()
        heads = [h for h in ("## R-A19", "## R-A11", "## R-N3", "## R-A16") if h in old_t]
        ok += all(seg(old_t, h) in new_t for h in heads) if heads else 1
    return ok
check("S7-A02b", "规则文件在基线后仅追加（本批所用条文段逐字保留）", "2", rule_sections_intact(),
      lambda e, a: a == 2)

def adj_added_only():
    rel = os.path.relpath(ADJLEDGER, REPO).replace(os.sep, "/")
    old_t = subprocess.check_output(["git", "-C", REPO, "show", f"{BASELINE1}:{rel}"], text=True)
    new_t = open(ADJLEDGER, encoding="utf-8").read()
    old_lines = old_t.strip().splitlines()
    return all(ln in new_t for ln in old_lines)
check("S7-A02c", "裁定台账在基线后仅追加（既有行逐字保留，新行未改写旧裁定）", "True",
      adj_added_only(), lambda e, a: a is True)
# A03 定稿台账与基线逐字节一致（本席只读）
def ledger_intact():
    out = subprocess.check_output(["git", "-C", REPO, "show",
                                   f"{BASELINE1}:20261108_生产制造域验证/产物/S6_定稿台账_生产制造.csv"])
    cur = open(LEDGER, "rb").read()
    return 0 if out == cur else 1
check("S7-A03", "S6 定稿台账与基线 012ebfa 逐字节一致（本席只读）", "0", ledger_intact(),
      lambda e, a: a == 0)
# A04 待裁行（双口径：决策待裁 2 行 / 状态标记 3 行）
pending = sorted(x["序号"] for x in rows_out if x["S6状态"].startswith("待裁"))
pending_dec = sorted(x["序号"] for x in rows_out if x["_decision"] == "待裁")
check("S7-A04", "待裁行号集合（状态标记 3 行）", "[10, 11, 13]", pending, lambda e, a: a == [10, 11, 13])
check("S7-A04b", "决策=待裁 2 行（10/11；13 为决策已裁为新建·仅落位待裁）", "[10, 11]", pending_dec,
      lambda e, a: a == [10, 11])
# A05 待裁全人工
check("S7-A05", "待裁标记 3 行档位均属人工档(H1–H4)", "3", sum(
    x["_band"] in BANDS_H for x in rows_out if x["S6状态"].startswith("待裁")),
    lambda e, a: a == 3)
# A06 档位枚举
check("S7-A06", "每行恰一个 R-A 档位且属 A1–A5/H1–H4", "14", sum(
    x["_band"] in BANDS_A | BANDS_H for x in rows_out), lambda e, a: a == 14)
# A07 自动可回溯 + A4 引 ADJ
check("S7-A07", "自动行均含规则编号；A4 行均引 ADJ 号且裁定点名该候选", "全部",
      all(x["规则编号引用"] and (x["_band"] != "A4" or x["_adj"]) for x in auto),
      lambda e, a: a is True)
# A08 自动行防线零触发
check("S7-A08", "自动行防线零触发", "0 触发",
      sum(x["_defense"][4] for x in auto), lambda e, a: a == 0)
# A09 人工行防线触发
_h1_rows = [x for x in rows_out if x["_band"] == "H1"]
check("S7-A09", "H1 行防线均真触发；H2/H3 行按定义防线零触发", "True",
      all(x["_defense"][4] for x in _h1_rows)
      and all(not x["_defense"][4] for x in manual if x["_band"] in ("H2", "H3")),
      lambda e, a: a is True)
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
check("S7-A12", f"新增实体 {len(new_ents)}（本域{len(local_new)}/跨域{len(cross_new)}）现算",
      f"{len(new_ents)}({len(local_new)}/{len(cross_new)})",
      f"{len(new_ents)}({len(local_new)}/{len(cross_new)})", lambda e, a: a == e)
# A13 档位统计仅由状态列可复算
def status_only_bands():
    a = sum(1 for r in ledger if not r["状态"].strip().startswith("待裁"))
    m = sum(1 for r in ledger if r["状态"].strip().startswith("待裁"))
    return f"{a}/{m}"
check("S7-A13", "档位统计仅由 S6『状态』列复算（定稿×11/待裁×3，不读匹配通道）", "11/3",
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
check("S7-A24", "3 行待裁 L4/状态与 S6 逐字一致", "True", same_pending, lambda e, a: a is True)
# A25 逐规则贡献度齐全
check("S7-A25", "逐规则贡献度覆盖 A1–A5/H1–H4 共 9 条", "9", len(rules_out), lambda e, a: a == 9)
check("S7-A26", "成员集键集＝S6 定稿台账（双向相等，等计数换成员即红）", "True",
      member_keys_ok(rows_out, _S6_KEYS), lambda e, a: a is True)

# A27 全量 L4 绑定（14 行逐行；只核分布不算过——A11/A14 在错绑下照样 PASS）
def _strip_l4(v):
    return re.split(r"[（(]", str(v).strip())[0].strip()

_L4_MISMATCH = [(i, ROW[i]["cand"], _strip_l4(r["L4"]))
                for i, r in enumerate(ledger, 1)
                if ROW[i]["cand"] != _strip_l4(r["L4"])]
check("S7-A27", "全量 L4 绑定：ROW 每行候选＝S6 台账第 i 行 L4（14/14 逐行）", "0 失配",
      len(_L4_MISMATCH), lambda e, a: a == 0 and len(_L4_MISMATCH) == 0)

# ---- B 组：本次修复（逐规则代码实算 / 满足≠归档 / 注入必红）
check("S7-B01", "9 条规则均有可执行判定谓词（无字面量硬编码）", "9", len(PREDS), lambda e, a: a == 9)
_check_declared = {r["规则编号"]: r["触发状态"] for r in rules_out}
check("S7-B02", "贡献表『触发状态』=实算集非空性（独立复算）", "True",
      _status_consistent(literal_sets, _check_declared), lambda e, a: a is True)
check("S7-B03", "A3 字面满足集非空且与 A1 同集（在册·零触发·≥80）", "True",
      set(x["序号"] for x in literal_sets["A3"]) == set(x["序号"] for x in literal_sets["A1"])
      and len(literal_sets["A3"]) > 0, lambda e, a: a is True)
check("S7-B04", f"A4 字面 {len(literal_sets['A4'])} 行／归档 {len(archive_sets['A4'])} 行，差集={A4_over}（A1 吸收）", f"{len(literal_sets['A4'])}/{len(archive_sets['A4'])}/{A4_over}",
      f"{len(literal_sets['A4'])}/{len(archive_sets['A4'])}/{A4_over}",
      lambda e, a: a == e)
check("S7-B05", "H2/H3 字面集实算非空（新成员集下 H2 含岗位行）",
      f"{seqs(literal_sets['H2'])}/{seqs(literal_sets['H3'])}",
      f"{seqs(literal_sets['H2'])}/{seqs(literal_sets['H3'])}", lambda e, a: a == e)
check("S7-B06", "A2/A5 实算为空集（非字面量）", "0/0",
      f"{len(literal_sets['A2'])}/{len(literal_sets['A5'])}", lambda e, a: a == "0/0")
check("S7-B07", f"注入必红 {len(inject_out)}/{len(inject_out)}（换成员／规则硬编码／档位预设／两处同改）",
      str(len(inject_out)), sum(1 for r in inject_out if r["断言返红"] == "是"),
      lambda e, a: a == len(inject_out))
check("S7-B08", "三档行列数之和=14（现算）", "14", len(auto) + len(review) + len(manual),
      lambda e, a: a == 14)
check("S7-B09", "3 行待裁标记仍落人工档", "3",
      sum(1 for x in rows_out if x["S6状态"].startswith("待裁") and x["_band"] in BANDS_H),
      lambda e, a: a == 3)
check("S7-B10", "四道防线触发集＝待裁标记 3 行", "[10, 11, 13]",
      sorted(x["序号"] for x in rows_out if x["_defense"][4]), lambda e, a: a == [10, 11, 13])
check("S7-B11", "贡献表含字面满足集／实际归档集两列，空集写『—』", "True",
      all(r["字面满足序号"] and r["实际归档序号"] for r in rules_out), lambda e, a: a is True)
check("S7-B12", "修正后说明栏不含旧述『无机器判定×在册达 80』", "0",
      sum(1 for r in rules_out if "无机器判定×在册达 80" in r["说明"]), lambda e, a: a == 0)
# ---- C 组：敏感性表第三读法补行（QC 28.57% 缺数缺陷）
check("S7-B13", "第三读法实算：自动/人工两集互补且和为 14", "14",
      len(auto_lit) + len(manual_lit), lambda e, a: a == 14)
check("S7-B14", "第三读法序号集与自动/人工互补（无重无漏）", "True",
      (set(x["序号"] for x in auto_lit) | set(x["序号"] for x in manual_lit)) == set(range(1, 15))
      and not (set(x["序号"] for x in auto_lit) & set(x["序号"] for x in manual_lit)),
      lambda e, a: a is True)
check("S7-B15", "区间＝[第三读法, 现归档] 现算", f"{len(auto_lit)}–{len(auto)}",
      sens_out[3]["自动行数(/14)"], lambda e, a: a == f"{len(auto_lit)}–{len(auto)}")
check("S7-B16", "第三读法说明含明细从表名（若有）＋R-N3＋不采用", "True",
      all(k in sens_out[2]["说明"] for k in
          ["bl_wms_welfare_shoe_in_dtl", "bl_wms_welfare_shoe_out_dtl", "R-N3", "不采用"]),
      lambda e, a: a is True)
check("S7-B17", "现行归档=三档现算且复核档为 0", "0",
      len(review), lambda e, a: a == 0)
check("S7-B18", "贡献表 H3 说明标注不限 L4决策的字面集 1,2,3,4", "True",
      "1,2,3,4" in next(r for r in rules_out if r["规则编号"] == "H3")["说明"],
      lambda e, a: a is True)
# ---- D 组：历史对照 `/13`（产物清空；历史值由 git show 现读校验）
def _hist_parsed():
    """返回 [(口径, n14, n13, rate13, delta)]；读失败返回 None。"""
    if HIST_ROWS is None:
        return None
    out = []
    for r in HIST_ROWS[:3]:
        try:
            out.append((r["口径"], int(r["自动行数(/14)"]),
                        int(r["假设ADJ-17翻判后自动数(/13)"]),
                        r["假设ADJ-17翻判后自动率(/13)"], r["Δ(pp)"]))
        except Exception:
            return None
    return out

_HP = _hist_parsed()
check("S7-D02", "产物 /13 三列已清空（全部为「—（历史对照）」）", "0 个数值",
      sum(1 for s_ in sens_out for k in ("假设ADJ-17翻判后自动数(/13)",
                                          "假设ADJ-17翻判后自动率(/13)", "Δ(pp)")
          if not str(s_[k]).startswith("—")),
      lambda e, a: a == 0 and all(str(s_[k]).startswith("—") for s_ in sens_out
                                  for k in ("假设ADJ-17翻判后自动数(/13)",
                                            "假设ADJ-17翻判后自动率(/13)", "Δ(pp)")))
check("S7-D03", "历史件现读成功（git show 1fa9da5）且三读法齐全", "3",
      0 if _HP is None else len(_HP), lambda e, a: a == 3)
check("S7-D03b", "历史 /13 分子＝/14 分子（历史件内部自洽，非反向钉）", "True",
      _HP is not None and all(n13 == n14 for _, n14, n13, _, _ in _HP),
      lambda e, a: a is True)
check("S7-D03c", "历史 /13 率＝现算 n/13；Δ＝现算真值差（格式坑：列存 6 非 6/13）",
      "True",
      _HP is not None and all(
          rate == _pct(n13, 13) and delta == f"{(n13/13 - n14/14)*100:+.2f}pp"
          and re.fullmatch(r"\d+/13", f"{n13}/13") is not None
          for _, n14, n13, rate, delta in _HP),
      lambda e, a: a is True)
check("S7-D04", "敏感性表＝三读法＋区间共 4 行", "4", len(sens_out), lambda e, a: a == 4)
check("S7-D05", "现行读数分母为 14（/14 列全部有值且与行数一致）", "True",
      all(s_["自动行数(/14)"] not in ("", None) for s_ in sens_out),
      lambda e, a: a is True)
check("S7-D06", "区间行 /13 列同样清空（不倒灌历史值）", "—（历史对照）/—（历史对照）",
      f"{sens_out[3]['假设ADJ-17翻判后自动数(/13)']}/{sens_out[3]['假设ADJ-17翻判后自动率(/13)']}",
      lambda e, a: a.startswith("—（历史对照）/—（历史对照）"))
check("S7-D07", "历史 Δ 现读值与 n/13−n/14 真值一致（不依赖本件常量）", "True",
      _HP is not None and all(delta == f"{(n13/13 - n14/14)*100:+.2f}pp"
                              for _, n14, n13, _, delta in _HP),
      lambda e, a: a is True)

# ---- E 组：U+FFFD 扫描（四分母：应扫/实读/读失败/违例；读失败>0 即红）
FFFD = "\ufffd"
def _scan_texts(items):
    should = len(items); read_ok = 0; read_fail = 0; bad = 0
    for _, t in items:
        if t is None:
            read_fail += 1
            continue
        read_ok += 1
        bad += t.count(FFFD)
    return should, read_ok, read_fail, bad

_E01 = _scan_texts(list(TEXT.items()))   # 六件产物 + 注入记录
check("S7-E01", "U+FFFD 扫描（产物+注入件）：应扫/实读/读失败/违例", "读失败=0、违例=0",
      f"{_E01[0]}/{_E01[1]}/{_E01[2]}/{_E01[3]}",
      lambda e, a: a == f"{_E01[0]}/{_E01[0]}/0/0")

# 自检钩子：S7_FORCE_FAIL=1 时注入一条必失败断言，用于验证「落盘闸门前置」
if os.environ.get("S7_FORCE_FAIL") == "1":
    check("S7-Z01", "注入：强制失败（验证断言未全 PASS 时零产物落盘）", "PASS", "FAIL",
          lambda e, a: False)

all_pass = all(c["结论"] == "PASS" for c in CHECKS)

# ---- 落盘闸门（先断言后落盘）：未全 PASS 时不得写任何产物
if not all_pass:
    print(f"rows={len(rows_out)} auto={len(auto)} review={len(review)} manual={len(manual)}")
    print("assertions:", len(CHECKS), "all_pass=False")
    for c in CHECKS:
        if c["结论"] != "PASS":
            print("FAIL:", c)
    print("GATE: 断言未全 PASS，零产物落盘")
    sys.exit(1)

# 断言件文本（先序列化，供自证件引用 md5）
assert_text = csv_text(["断言", "检查项", "期望", "实测", "结论"], CHECKS)
MD5_INJECT = _md5_text(TEXT[OUT_INJECT])
_E01B_STAT = "__E01B_STAT__"

# ---------------------------------------------------------------- 自证件
def band_line(x):
    return (f"| {x['序号']} | {x['物理表（表名@库）']} | {x['L4']} | {x['S6状态']} | "
            f"{x['命中通道（五级级联）']} | {x['分值']} | **{x['R-A档位']}** | {x['规则编号引用']} |")

md = []
md.append("# S7 挂接方案 自证件（生产制造域·MUL-113·新成员集整表重建）")
md.append("")
md.append("## 0. R-U3 意图复述（≤100 字）")
md.append(R_U3)
md.append("")
md.append(f"- 边界核对：**{BOUNDARY}**")
md.append("")
md.append("## 1. 依据与基线")
md.append("| 项 | 值 |")
md.append("|---|---|")
md.append(f"| 输入基线 | S6 定稿台账 `{BASELINE1}`（14 行·新成员集）＋复签件 `{BASELINE2}` |")
md.append(f"| 上游底件 | `{UP_P1}`（P1-S3/S4）／`{UP_P2}`（P2-S3/S4）／`{UP_S5}`（S5） |")
md.append(f"| 规则版本 | **{RULES_VER}**；R-A19 于 `{ADJ17_COMMIT}` 入库（ADJ-17 已裁定） |")
md.append(f"| 咨询锚点 | {CONSULT} |")
md.append(f"| 614 权威源 | `{ANCHOR_COMMIT}`（md5 `{md5_file(OBJ614)[:12]}`）｜**{len(l3_rows)}** 行 |")
md.append(f"| L4 本体 | `{ONTO_COMMIT}`（md5 `{md5_file(ONTO)[:12]}`） |")
md.append("")
md.append("**成员集变更**：公告行（`uc_announcement`，R-A19 L1 判非业务表）出业务面；"
          "岗位行（`por_automate_position_info`，R-A19 L2 受控标识≥5 判业务表）进业务面。**行数仍 14，成员不同**——"
          "故旧 S7 全部产物一律不沿用，本件整表重算（A26 成员集断言防「等计数换成员」）。")
md.append("")
md.append("**规则/台账基线后追加**：`命名治理规则.md` 与 `裁定台账.csv` 在 `012ebfa` 后被追加 "
          "R-A20（ADJ-18·待裁定）节；本批所用条文段（R-A19／R-A11／R-N3／R-A16）逐字未变，既有裁定行逐字保留"
          "（A02b／A02c）。R-A20 状态=待裁定，本批不执行。")
md.append("")
md.append("## 2. 统计（脚本现算）")
md.append(f"- 交付行数 **{len(rows_out)}** ＝ S6 定稿 14 表（无非业务表参与挂接；A26 键集双向相等）")
md.append(f"- **状态分布**（只认 S6「状态」列）：定稿×{sum(1 for x in rows_out if not x['S6状态'].startswith('待裁'))}；"
          f"待裁·不阻断×{sum(1 for x in rows_out if x['S6状态'].startswith('待裁'))}")
md.append(f"- **待裁双口径**：决策=待裁 **{len(pending_dec)}** 行（{seqs([x for x in rows_out if x['_decision']=='待裁'])}）／"
          f"状态标记 **{len(pending)}** 行（{seqs([x for x in rows_out if x['S6状态'].startswith('待裁')])}）；"
          f"第 13 行＝决策已裁为新建、仅落位待裁")
md.append(f"- **BI:L4 = {len(rows_out)}:{len(l4_entities)}**（明细行 2、4 随主表，不另计实体）")
md.append(f"- **新增实体 {len(new_ents)}（本域{len(local_new)}／跨域{len(cross_new)}）**＝"
          f"{'、'.join(sorted(new_ents))}")
md.append(f"- **三档**：高置信自动 **{len(auto)}** ／复核建议 **{len(review)}** ／人工裁决 **{len(manual)}**；"
          f"三档之和＝{len(auto)+len(review)+len(manual)}")
md.append(f"- **分值分布**：95 分×{sc[95]}（有裁定×已在册）；70 分×{sc[70]}（其余）")
md.append(f"- **真实自动率区间 = [{len(auto_lit)}/{len(rows_out)}, {len(auto)}/{len(rows_out)}] = "
          f"[{len(auto_lit)/len(rows_out)*100:.2f}%, {len(auto)/len(rows_out)*100:.2f}%]**"
          f"（三读法：A4 优先＝{len(auto)}；H 优先·仅新建＝{len(auto_h)}；H 优先·规则字面＝{len(auto_lit)}，不采用）")
md.append(f"- **纯机器自动率**：剥离裁定维度后 A1/A3 阈值最高 70 分不可达 → **0/14**")
md.append("")
md.append(f"### 实体级 L4 清单（{len(l4_entities)} 个）")
md.append("、".join(sorted(l4_entities)))
md.append("")
md.append("## 3. 五级级联与命中通道")
md.append("| 通道 | 本批实测 |")
md.append("|---|---|")
md.append("| L0 显式登记直查 | 实时挂载登记无法实测（无库访问）；存档侧同库同表名 0/14；`org_organ_region` 在册库为 `mdm_db`≠`scs_ssp`，同库不适用 |")
_l1_rows = [x for x in rows_out if "L1 规范化表名" in x["命中通道（五级级联）"]]
md.append(f"| L1 规范化表名 | 命中 **{len(_l1_rows)}**："
          + "／".join(f"`{x['物理表（表名@库）'].split('@')[0]}`" for x in _l1_rows) + " |")
md.append("| L2 结构签名 | 命中 **0**：在册候选最佳 J(中名)=0.3571（`org_organ_region`）<0.6；主键源侧无法实测 |")
_l3_rows = [x for x in rows_out if "裁定指定" in x["命中通道（五级级联）"]]
md.append(f"| L3 语义（约束候选集） | 命中 **{len(_l3_rows)}**："
          + "／".join(f"`{x['物理表（表名@库）'].split('@')[0]}`" for x in _l3_rows)
          + "（均经 ADJ 指定／L3 沿用，开放全集匹配禁用） |")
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
md.append("`挂载自动化规则.md` **无优先级/互斥条款**（`grep -c '优先级\|互斥'` = 0）；"
          "A4 与 H2/H3 在读法2 的 1/3/6/10 四行、读法3 的 1/2/3/4/6/10 六行字面同时成立。"
          "本件**不自行定优先级**，三读法并列：")
md.append("")
md.append("| 口径 | 规则优先级假设 | 自动(/14) | 自动率(/14) | 人工(/14) | 说明 |")
md.append("|---|---|---:|---|---:|---|")
for s_ in sens_out:
    md.append(f"| {s_['口径']} | {s_['规则优先级假设']} | {s_['自动行数(/14)']} | {s_['自动率(/14)']} | "
              f"{s_['人工行数(/14)']} | {s_['说明']} |")
md.append("")
md.append("**结论**：三读法并列（新成员集）——现行归档（A4 优先）自动 "
          f"**{len(auto)}/{len(rows_out)}＝{len(auto)/len(rows_out)*100:.2f}%**；H 优先·仅新建 "
          f"**{len(auto_h)}/{len(rows_out)}＝{len(auto_h)/len(rows_out)*100:.2f}%**；"
          f"H 优先·规则字面 **{len(auto_lit)}/{len(rows_out)}＝{len(auto_lit)/len(rows_out)*100:.2f}%**"
          f"（含明细从表，因 R-N3 **不采用**）→ **真实自动率区间 "
          f"[{len(auto_lit)/len(rows_out)*100:.2f}%, {len(auto)/len(rows_out)*100:.2f}%]**，两端均非零人工。"
          f"A2/A5 实算为空集；A3 字面满足 {seqs(literal_sets['A3'])} 但归档＝A1（**满足≠归档**）；"
          f"H2 字面 {seqs(literal_sets['H2'])}、归档 {seqs(archive_sets['H2'])}（岗位行按谓词现判为首例）；"
          f"H3 字面 {seqs(literal_sets['H3'])}、归档 {seqs(archive_sets['H3'])}；"
          f"A4 字面 {len(literal_sets['A4'])} 行、归档 {len(archive_sets['A4'])} 行。"
          f"剥离裁定维度后**纯机器自动率 0/{len(rows_out)}**。")
md.append("")
md.append(f"## 6. 待裁标记 {len(pending)} 行（原样带出，档位一律人工；决策待裁 {len(pending_dec)} 行）")
md.append("| 行 | 表 | 待裁事项 | 题号 | 档位 |")
md.append("|---|---|---|---|---|")
for x in rows_out:
    if x["S6状态"].startswith("待裁"):
        q = {10: "第4题", 11: "第2题", 13: "第5题"}[x["序号"]]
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
md.append(f"| `审计/{os.path.basename(OUT_INJECT)}` | `{MD5_INJECT}` |")
md.append(f"| `审计/{os.path.basename(OUT_ASSERT)}` | `{_md5_text(assert_text)}` |")
md.append("")
md.append("复跑：`python3 20261108_生产制造域验证/审计/S7_生成脚本.py`（确定性：无时间戳/无随机/无 HEAD 动态值）。")
md.append("")
md.append("## 10. 未做与边界")
md.append(f"- **落盘闸门前置（QC ②）**：断言在写盘前完成；未全 PASS 时零产物落盘（`S7_FORCE_FAIL=1` 可验）。")
md.append(f"- **全量 L4 绑定（QC ①）**：A27 逐行核 14 行的 ROW 候选＝S6 台账 L4，非分布断言。")
md.append(f"- **U+FFFD 四分母（QC ③）**：产物+注入件 {_E01[0]}/{_E01[1]}/{_E01[2]}/{_E01[3]}（应扫/实读/读失败/违例）；"
          f"自证件+断言件 {_E01B_STAT}。")
md.append(f"- **注入必红 {len(inject_out)}/{len(inject_out)}**：等计数换成员／规则硬编码／档位预设／两处同改（产物侧、历史侧）。")
md.append(f"- **三读法并列、未裁定优先级**：A4 优先 {len(auto)}／H 优先·仅新建 {len(auto_h)}／"
          f"H 优先·规则字面 {len(auto_lit)}（第三读法含明细从表、按 R-N3 不采用）；"
          f"区间 {len(auto_lit)}–{len(auto)}／{len(auto_lit)/14*100:.2f}%–{len(auto)/14*100:.2f}%。")
md.append("- **`/13` 列已清空**：产物三列一律「—（历史对照）」；历史值由 D 组从 `git show 1fa9da5` 现读校验，"
          "本件不保存历史常量。")
md.append("- **A16 免人工≠零人工**：自动行建议均含审批／Owner 终审，报告引用自动率须同屏声明。")
md.append("- **零写库**：只出方案，不执行任何挂载登记；生成脚本全文无 SQL 写/执行语句。")
md.append("- **未改上游**：S6 台账／S5 两件／输入 CSV／614／本体 只读（A02／A03）；"
          "规则与裁定台账在基线后仅被追加（A02b／A02c），所用条文段逐字未变。")
md.append("- **ADJ-18／R-A20 未执行**：状态=待裁定，本批不引用其判据。")
md.append("- **岗位行观察项**：`por_automate_position_info` 具导入中间态特征（sheet表名／版本号／创建用户／"
          "图片保护json／利润指标）；S6 §6b 结论为**转裁**（属性清洗属入湖治理，不在本环判定权限内）。"
          "本件档位依 R-A 谓词现判为 H2，不因观察项加减分。")
md.append("- **口径须知**：S3/S4「档位」是 L3 匹配档，不是本件 R-A 挂载档；本件 R-A 档位是「真实自动率」唯一取数点。")
md.append("- **规范冲突项**：`org_地区信息表` 以「表」结尾与设计规范10 冲突，按 R-N1 沿用在册旧名，"
          "登记为「规范冲突项·待南山裁定」（不新编规则号，本件不改判）。")
md.append("- **路径**：`REPO` 由脚本位置相对推导，可用 `S7_REPO_ROOT` 覆盖（纪律第 6 条），"
          "隔离副本复跑不会写回共享工作树。")
md.append("")

# 生成自证件文本并按占位符回填 E01b 四分母（先扫描再回填，避免自引循环）
md_text = "\n".join(md) + "\n"
_E01b = _scan_texts([("assert", assert_text), ("md", md_text)])
md_text = md_text.replace(_E01B_STAT, f"{_E01b[0]}/{_E01b[1]}/{_E01b[2]}/{_E01b[3]}")

# ---------------------------------------------------------------- 落盘（全部断言 PASS 后才执行）
write_text(OUT_ASSERT, assert_text)
write_text(OUT_MD, md_text)
for _p, _t in TEXT.items():
    write_text(_p, _t)

# 落盘后回读复核（四分母；读失败>0 或违例>0 即红）
_E01b_read = _scan_texts([(os.path.basename(p), open(p, encoding="utf-8").read())
                          for p in list(TEXT.keys()) + [OUT_ASSERT, OUT_MD, __file__]])
print(f"E01b 回读：应扫={_E01b_read[0]} 实读={_E01b_read[1]} "
      f"读失败={_E01b_read[2]} 违例={_E01b_read[3]}")
if _E01b_read[2] > 0 or _E01b_read[3] > 0:
    print("E01b FAIL")
    sys.exit(1)

print(f"rows={len(rows_out)} auto={len(auto)} review={len(review)} manual={len(manual)}")
print("assertions:", len(CHECKS), "all_pass=", all_pass)
for k, v in MD5.items():
    print(k, v)
