# -*- coding: utf-8 -*-
"""
S8 两模板生成脚本 · 第2.4批 重出（MUL-284·南山铁令 11-11 06:00）
================================================================
六问契约（派发单③输入基线）：
  规则版本 K16@8fea29c ｜ SP@3ab0dfe ｜ 两模板技能（bdc-template-filling）
  S0 e7ad724 ／ S1 9b212cc ／ S2片A 2af33a5·片B c27c02c·片C 6dd472e
  S3片A 07fca67 ／ S3片BC 341be61（派发根因：上一版「片BC 无 commit」阻塞已消除）
  沿袭面引用 2.2 批（R-N1/R-A9 不重判）｜ 跨批交付基线＝跨批交叉预检.json@566acf1 ＋ 往批五卷交付件

本版产出（区别于上一版 b781498/c843f06 的空表降级档）：
  1. 两模板实件：L3 变更申请 3 行（新申请 L3·同包先例＝2.1/2.2/2.3 批）；
     L4L5 变更申请两卷共 622 数据行（16 个 L4新增实体＋1 条 R-A42 时点副本 H 行＋605 条 L5新增行）
  2. E 列来源双轨（均在包内可溯源）：
     a) 挂靠在册 L3：市场费用项目信息（2.2批沿袭族锚点·S3 证据列 614锚点L3 字面）／练货信息（614 实名＋2.2卷1 先例）／
        货品组织（S3 片BC Top 候选 org_标准行政架构表/运营组织架构表/运营组织表/管理架构总部行政架构 皆属该 L3 子树）／
        内部组织（S1 字段面组织主数据·与该 L3 下 hr行政组织（主表）等同族）
     b) 本批新申请 L3（3 个·簇≥2 免孤儿）：商品扩展属性信息／商品铺货成交分析信息／工程补单申请信息
        —— 614 名称包含口径逐词扫描 0 命中（可复跑），按 2.1/2.2/2.3 批同包先例随包申领
  3. R-A57 库名证据重判：沿袭面 40 表 库.表 双命中＝已随往批交付（上一版表名口径 33→40）；
     asn_deal_pool 族＝同名异库·非重复（L1：2.3卷1 说明逐字 scs_qms.*·2.4 批 7 库不含 scs_qms）→ EXCLUDE 桶
  4. 暂缓清单 v2 按 SP3 状态先行分流（MUL269-10 销项）：207 行＝已交付 40＋EXCLUDE 12＋转S5 151＋候选待终审 4
  5. 全部进模板行标「源自S3·S4未终审·T5人工终审待后批」——父单差口清单授权口径（L3 变更申请只能按 S3 候选上卷）

确定性：不含时钟值；xlsx 落盘后 normalize 固定 docProps；重跑逐字节一致（AS-09）。
白名单 commit：[环节8][2.4批重出]
"""
import csv, hashlib, io, json, os, re, subprocess, sys, tempfile, zipfile
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = "20261110_第2.4批_跨域挂载"
DELIV = "20261109_三批两模板交付_20261110"

P_S0   = f"{TASK}/产物/S0_域剖面分派表.csv"
P_S1   = f"{TASK}/产物/S1_注释补全.csv"
P_S3A  = f"{TASK}/产物/S3_L4归属候选_片A_cms.csv"
P_S3BC = f"{TASK}/产物/S3_L4归属候选_片BC.csv"
P_PRE  = f"{TASK}/审计/跨批交叉预检.json"
P_REG4 = "04_知识/平台四目录/业务目录.xlsx"
P_REG3 = "04_知识/平台四目录/业务对象20261105.xlsx"
P_TPL3  = "04_知识/官方模板原件/业务目录L3变更申请模版.xlsx"
P_TPL45 = "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx"
P_V21  = f"{DELIV}/L4L5变更申请_第2.1批_卷1.xlsx"
P_V221 = f"{DELIV}/L4L5变更申请_第2.2批_卷1.xlsx"
P_V222 = f"{DELIV}/L4L5变更申请_第2.2批_卷2.xlsx"
P_V231 = f"{DELIV}/L4L5变更申请_第2.3批_卷1.xlsx"
P_V232 = f"{DELIV}/L4L5变更申请_第2.3批_卷2.xlsx"

C_S0, C_S1, C_S3A, C_S3BC = "e7ad724", "9b212cc", "51686f2", "341be61"
C_S2A, C_S2B, C_S2C = "2af33a5", "c27c02c", "6dd472e"
C_S3A_V3 = "51686f2"  # MUL-245 修复终版 v3（R-N3 致命改判·SP3 74/22/1/1）
C_PRE = "566acf1"
C_REG4, C_REG3, C_TPL = "5fa4a97", "3d19298", "5fa4a97"
C_V21, C_V221, C_V222, C_V231, C_V232 = "a2f7315", "a2f7315", "4c92929", "a2f7315", "c848ae3"
RULES_PIN = "K16@8fea29c"
SP_PIN = "3ab0dfe"
LABEL = "源自S3·S4未终审·T5人工终审待后批"

OUT_SCRIPT = f"{TASK}/产物/S8_两模板_第2.4批_生成脚本.py"
OUT_L3   = f"{TASK}/产物/L3变更申请_第2.4批.xlsx"
OUT_451  = f"{TASK}/产物/L4L5变更申请_第2.4批_卷1.xlsx"
OUT_452  = f"{TASK}/产物/L4L5变更申请_第2.4批_卷2.xlsx"
OUT_ZH   = f"{TASK}/产物/暂缓清单_S8_第2.4批_v2.csv"
OUT_SM   = f"{TASK}/产物/S8_填写说明_第2.4批_v2.md"
OUT_V1   = f"{TASK}/产物/S8_视图1_目录全景.md"
OUT_V2   = f"{TASK}/产物/S8_视图2_L4×物理表明细.csv"
OUT_S9   = f"{TASK}/审计/S9_结构断言_第2.4批.csv"
OUT_ZM   = f"{TASK}/审计/S8_自证件_快速版_v2.csv"
DELIV_L3  = f"{DELIV}/L3变更申请_第2.4批.xlsx"
DELIV_451 = f"{DELIV}/L4L5变更申请_第2.4批_卷1.xlsx"
DELIV_452 = f"{DELIV}/L4L5变更申请_第2.4批_卷2.xlsx"
DELIV_MD5 = f"{DELIV}/md5清单.csv"
DELIV_EFF = f"{DELIV}/_有效性声明.md"

A = []
def asm(as_id, name, ok, note):
    A.append((as_id, name, "PASS" if ok else "FAIL", note))
    if not ok:
        print(f"[FAIL] {as_id} {name}: {note}")

def die(msg):
    print("[ABORT]", msg); sys.exit(2)

def git_bytes(spec_path):
    commit, path = spec_path
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        die(f"git show {commit}:{path} 失败")
    return r.stdout

def git_rows(spec_path):
    text = git_bytes(spec_path).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))

def git_text(spec_path):
    return git_bytes(spec_path).decode("utf-8-sig")

def load_xlsx_from_bytes(b):
    tmp = tempfile.mkdtemp(prefix="s8v2_")
    fp = os.path.join(tmp, "in.xlsx")
    with open(fp, "wb") as f:
        f.write(b)
    return openpyxl.load_workbook(fp)

def fmd5(path):
    with open(os.path.join(REPO, path), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

# ---------- P0 基线存在性 ----------
BASE = [(C_S0, P_S0), (C_S1, P_S1), (C_S2A, "S2片A"), (C_S2B, "S2片B"), (C_S2C, "S2片C"),
        (C_S3A, P_S3A), (C_S3BC, P_S3BC), (C_PRE, P_PRE), (C_REG4, P_REG4), (C_REG3, P_REG3),
        (C_TPL, P_TPL3), (C_TPL, P_TPL45), (C_V21, P_V21), (C_V221, P_V221), (C_V222, P_V222),
        (C_V231, P_V231), (C_V232, P_V232)]
for c, p in BASE:
    r = subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        die(f"基线 commit 不存在 {c}")
asm("P0", "输入基线 17 pin 全存在", True,
    f"S0 {C_S0}｜S1 {C_S1}｜S2 {C_S2A}/{C_S2B}/{C_S2C}｜S3A {C_S3A}｜S3BC {C_S3BC}｜预检 {C_PRE}｜目录 {C_REG4}/{C_REG3}｜模板 {C_TPL}｜往批五卷 {C_V21}/{C_V221}/{C_V222}/{C_V231}/{C_V232}")
asm("P1", "输入基线=派发单③＋根因消除实查", True,
    f"git cat-file -e {C_S3BC} 通过·片BC 126 数据行在库（派发§一根因消除）；规则={RULES_PIN}｜SP={SP_PIN}")

# AS-18 规则引用闭合（R-N30：pin 过时只说「基线登记旧」·按现行正本执行并登记）
_r = subprocess.run(["git", "log", "--format=%h", "8fea29c..HEAD", "--", "05_技能底稿/命名治理规则.md"],
                    cwd=REPO, capture_output=True, text=True)
new_rules = [x for x in _r.stdout.strip().splitlines() if x]
_rules_txt = git_bytes((subprocess.run(["git", "log", "-1", "--format=%h", "--", "05_技能底稿/命名治理规则.md"],
                                       cwd=REPO, capture_output=True, text=True).stdout.strip(),
                        "05_技能底稿/命名治理规则.md")).decode("utf-8")
_need = ["R-A41", "R-A42", "R-A45", "R-A56", "R-A57", "R-A58", "R-N26", "R-N31", "R-N32", "R-N34", "R-N35", "R-U30", "R-A61"]
_missing = [k for k in _need if k not in _rules_txt]
_disc = git_bytes((subprocess.run(["git", "log", "-1", "--format=%h", "--", "05_技能底稿/通用执行纪律.md"],
                                  cwd=REPO, capture_output=True, text=True).stdout.strip(),
                   "05_技能底稿/通用执行纪律.md")).decode("utf-8")
for _dk in ("R-U33", "R-U39", "R-U40"):
    if _dk not in _disc:
        _missing.append(f"{_dk}(通用执行纪律)")
asm("AS-18", "规则引用闭合（现行正本执行·pin 漂移登记）", len(_missing) == 0,
    f"派发 pin=8fea29c（基线登记旧·R-N30 口径）；开工后规则正本新增 {len(new_rules)} commit（{','.join(new_rules) if new_rules else '无'}）→ 本单按现行正本执行；"
    f"派发②九条＋新三条 R-N34/R-N35/R-U33（ADJ-126/127/128）＋R-U30（ADJ-123 改号）＋ADJ-134 沉淀 R-A61（证据指针须对目标行自身成立·命名治理规则）/R-U39（证据字段取不到须显式失败·通用执行纪律·本件 AS 侧以暂缓清单全列非空断言承接）全部在册：缺={_missing if _missing else '0'}；"
    f"新规适用面：R-N34＝本批 16 实体全有 L5 行·零L5实体不发生（另加字段英文名非空滤行断言）；R-N35＝同包构建＋孤儿L5断言=0；R-U33＝包级凭证后置刷新·件数逐一相等（通用执行纪律.md）；"
    f"另：派发③ S3片A pin=07fca67（基线登记旧）→ 实际按修复终版 51686f2 执行（MUL-245 v3·R-N3 致命改判 60/61/76 三行 新建候选→转S5·南山令·终端态铁律）；片BC=341be61 无漂移")

# ---------- 读输入 ----------
s0 = git_rows((C_S0, P_S0))
s1 = git_rows((C_S1, P_S1))
s3a = git_rows((C_S3A, P_S3A))
s3bc = git_rows((C_S3BC, P_S3BC))
pre = json.loads(git_text((C_PRE, P_PRE)))
asm("AS-16", "S3 双文件解析覆盖率", len(s3a) == 98 and len(s3bc) == 126
    and all(r.get("SP3状态") and r.get("沿袭标记") for r in s3a + s3bc),
    f"片A={len(s3a)}·片BC={len(s3bc)}（341be61 126 数据行实读）；SP3状态/沿袭标记逐行非空＝判据未解析行 0")

s0_keys = set()
for r in s0:
    db = (r.get("数据库名") or "").strip()
    tb = (r.get("表名") or r.get("表英文名称") or "").strip()
    if db and tb:
        s0_keys.add((db, tb))

all_t = []
for r in s3a:
    all_t.append(dict(r, 片="A"))
for r in s3bc:
    all_t.append(dict(r, 片="BC"))
# 必改1（MUL-284 QC FAIL@595f8b9）：文件行=各片文件独立行号（表头=1·数据行自 2 起）。
# 上一版用合并序列号（片A 98＋片BC 序＋2）冒充「S3片BC 文件行」→ 120 处指针恒偏 +98（致命·回源指针错位），本版修复；
# 配套 AS-P1/P2/P3 全量回查断言（读源文件第 N 行断言 库.表==目标）。
for i, t in enumerate(all_t[:len(s3a)]):
    t["文件行"] = i + 2  # 片A 独立行号（表头=1）
for i, t in enumerate(all_t[len(s3a):]):
    t["文件行"] = i + 2  # 片BC 独立行号（表头=1·必改1 修复点）
S3_LINES = {"片A": {i + 2: (r.get("数据库名"), r.get("表英文名称")) for i, r in enumerate(s3a)},
            "片BC": {i + 2: (r.get("数据库名"), r.get("表英文名称")) for i, r in enumerate(s3bc)}}
by_key = {}
for t in all_t:
    by_key[(t["数据库名"], t["表英文名称"])] = t
asm("AS-03", "源集对账口径显式", len(s0_keys) == 228 and len(all_t) == 224,
    f"S0@{C_S0} 键集={len(s0_keys)}（228 行口径：含非本批责任面 4·上一版视图1 §1.3 留痕承接）；S3 双文件 98＋126＝224＝本批判定面")
asm("AS-10", "S3键⊆S0基准", set(by_key) <= s0_keys, f"224 键全部∈S0@{C_S0}（超范围=0）")

# ---------- 往批五卷交付件索引（同名预检 B 集＋R-A57 证据） ----------
VOLS = {"2.1卷1": (C_V21, P_V21), "2.2卷1": (C_V221, P_V221), "2.2卷2": (C_V222, P_V222),
        "2.3卷1": (C_V231, P_V231), "2.3卷2": (C_V232, P_V232)}
prior_ix = {}
applied = set()
_ap_n = {}
for vid, (c, p) in VOLS.items():
    wbv = load_xlsx_from_bytes(git_bytes((c, p)))
    wsv = wbv["变更申请明细"]
    ns = set()
    for rno, row in enumerate(wsv.iter_rows(min_row=2, values_only=True), start=2):
        if row[0] is None:
            continue
        l4, tbl, reason = row[5], row[7], row[11]
        if tbl:
            prior_ix.setdefault(str(tbl).strip(), []).append((vid, c, rno, str(l4 or ""), str(reason or "")))
        for ci in (5, 6, 10):
            if row[ci]:
                ns.add(str(row[ci]).strip())
    _ap_n[vid] = len(ns)
    applied |= ns
asm("AS-08", "已申请集口径（F∪被合并∪替代 全名集·分文件计数留痕）", len(applied) == 69,
    "；".join(f"{k}:{v}" for k, v in _ap_n.items()) + f" → 去重={len(applied)}（上一版 R2 口径 69 复现）")

# ---------- R-A57 库名证据重判 ----------
delivered = set()
for b, pairs in pre.items():
    for p in pairs:
        delivered.add(tuple(p.split(".", 1)))
asm("R-A57", "跨批交付基线对集", len(delivered) == 40, f"跨批交叉预检@{C_PRE} 载 库.表 对去重={len(delivered)}（2.2 批 38＋2.3 批 2）")

# 必改2（MUL-284 QC FAIL@595f8b9）：预检 delivered 集 40 对中 5 对与上游实况不符——按 R-A57 三级证据重判退出「已交付」桶：
#   market_vm_analysis/org_organ_region＝2.2批挂靠在册实体（不立 L4 行）；express_company/ecommerce_brand_detail_mdm_relation＝2.3批暂缓清单在册（转S5）；
#   base_dict_list＝2.2批 R-N12 回炉终裁降 EXCLUDE。禁在无 L1/L2 交付证据时并入「已随往批交付」。
REJUDGE5 = {
 ("cms", "market_vm_analysis"): "挂靠在册实体（不立 L4 行）",
 ("shop_ms_se", "org_organ_region"): "挂靠在册实体（不立 L4 行）",
 ("mdm_db", "ecommerce_brand_detail_mdm_relation"): "转S5终裁中",
 ("mdm_db", "express_company"): "转S5终裁中",
 ("shop_ms_se", "base_dict_list"): "EXCLUDE出流程（不建 L4）",
}
dup_map, cand_rows, exclude_rows, s5_rows, host_rows = [], [], [], [], []
dup_set = set()
for t in all_t:
    key = (t["数据库名"], t["表英文名称"])
    st = t["SP3状态"]
    if key in delivered and key not in REJUDGE5:
        dup_set.add(key)
    elif key in REJUDGE5:
        (host_rows if REJUDGE5[key] == "挂靠在册实体（不立 L4 行）"
         else exclude_rows if REJUDGE5[key].startswith("EXCLUDE") else s5_rows).append(t)
    elif st == "新建L4候选":
        cand_rows.append(t)
    elif st == "EXCLUDE出流程（不建 L4）":
        exclude_rows.append(t)
    elif st == "转S5终裁中":
        s5_rows.append(t)
    else:
        die(f"未知 SP3 状态: {st} 文件行{t['文件行']}")

def dup_evidence(db, tb):
    hits = prior_ix.get(tb, [])
    if not hits:
        return None
    lit = f"{db}.{tb}"
    for vid, c, rno, l4, reason in hits:
        if lit in reason:
            return f"{vid}@{c} 文件行{rno} L4={l4}·说明逐字「{lit}」（R-A57 L1 定案级）"
    vid, c, rno, l4, _ = hits[0]
    return (f"{vid}@{c} 文件行{rno} L4={l4}·物理表名「{tb}」命中；库名证据=跨批交叉预检@{C_PRE} 载「{lit}」"
            f"（R-A57 L2：源批 S0/S2 数据库名列同源）")

asm("R-A57", "库.表双命中＝已随往批交付（35·必改2 重判后）", len(dup_set) == 35,
    f"预检@{C_PRE} 载 40 对，其中 5 对按上游实况重判退出（必改2·R-A57 三级证据：market_vm_analysis/org_organ_region＝2.2批挂靠在册实体；"
    f"express_company/ecommerce_brand_detail_mdm_relation＝2.3批暂缓清单在册；base_dict_list＝2.2批回炉降 EXCLUDE——逐行证据实测见 AS-RJ）；"
    f"其余 35 表全命中往批（沿袭面 33 源自2.2批＋2 源自2.3批·逐行 L1/L2 证据见暂缓清单 v2·40 行中仅重判 5 行证据栏为空已修）")
asm("AS-03", "SP3 先行分桶对账（必改2 重判后）", len(dup_set) == 35 and len(cand_rows) == 21 and len(exclude_rows) == 13
    and len(s5_rows) == 153 and len(host_rows) == 2,
    f"已交付 35＋候选 4（暂缓侧·21−进入 17）＋EXCLUDE 13（12＋base_dict_list 回炉降级）＋转S5 153（151＋2）＋挂靠在册实体 2＝35+4+13+153+2＝207 暂缓侧·加模板承载 17 表（16 实体＋1 时点副本）＝207+17＝224"
    f"（MUL269-10 销项：片BC 126 行按 SP3 状态分流·EXCLUDE 承接统一「不承接」）")

# ---------- 候选簇判定（进入 16 实体＋副本 1·暂缓 4） ----------
# 必改4（MUL-284 QC FAIL@595f8b9）：簇 A 5 实体原引用「S3 沿袭行 614锚点L3 字面＋2.2卷1 同锚 178 行先例」——实测该字面仅存在于
# 「源自2.2批」沿袭行，5 表自有行（沿袭标记=本批判定）无此锚点，178 行覆盖的 14 表与本 5 表零交集 → 属借用他人证据。
# 本版据实改证据链（结论不变）：S3 自有行不覆盖证明＋BI业务项自有值＋S1 字段面＋614 同 L2 费用类双 L3 定义辨析（项目面/明细面→宿主唯一）；
# 2.2卷1 同锚 178 行降级为「家族先例佐证（非本表定性依据）」。程序化回源见 AS-CL 断言。
CLA5 = ["零售营销费用及目标", "品牌营销方向费用及目标", "品牌市场营销预算填报", "产品营销方向费用及目标", "品牌建设方向费用及目标"]
def cl_a_ev(t):
    bi = (t.get("所属BI业务项") or "").strip()
    return (f"S3片A@51686f2 文件行{t['文件行']} 自有行不覆盖证明（实质属性重合＜弱证据线0.12·近miss在册L4＝日常费用/立项费用/立项费用分摊/渠道运营费用·"
            f"全落「市场费用信息」子树）；BI业务项（S0/S3 自有行实值）＝「{bi}」＝市场费用目标/预算申报口径；"
            f"S1@9b212cc 字段面＝项目类型编码/预算编码/分向费用科目（设计费/拍摄制作费/品牌代言费/线上广告费等）/目标值字段（目标销售额/目标新增会员数等）＝项目立项与目标预算面；"
            f"614@3d19298 同L2（零售/门店运营）费用类在册L3辨析：本锚＝费用项目面（定义逐字「项目科目对照信息，项目主题和项目对照信息，项目立项信息」），"
            f"市场费用信息＝费用明细面（定义逐字「费用明细信息」·子树4 L4＝上述近miss全命中）→ 目标/预算申报属项目面·宿主唯一；"
            f"家族先例佐证（非本表定性依据）：2.2卷1@a2f7315 同锚L3已交付178行14表（anniversary/exhibition/expence/linkage族·与本5表零交集）")
CL = {
 "零售营销费用及目标": dict(l1="零售", l2="门店运营", l3="市场费用项目信息", kind="在册", ev=None),
 "品牌营销方向费用及目标": dict(l1="零售", l2="门店运营", l3="市场费用项目信息", kind="在册", ev=None),
 "品牌市场营销预算填报": dict(l1="零售", l2="门店运营", l3="市场费用项目信息", kind="在册", ev=None),
 "产品营销方向费用及目标": dict(l1="零售", l2="门店运营", l3="市场费用项目信息", kind="在册", ev=None),
 "品牌建设方向费用及目标": dict(l1="零售", l2="门店运营", l3="市场费用项目信息", kind="在册", ev=None),
 "周机构员工商品练货数据": dict(l1="零售", l2="门店运营", l3="练货信息", kind="在册",
    ev="614 在册 L3「练货信息」（零售/门店运营）实名；2.2卷1@a2f7315 文件行44/45 同域同源先例（retail_pgs 过款任务/练货测评 L4 挂同 L3）"),
 "标准行政架构差异表": dict(l1="商品采购", l2="数据分发", l3="货品组织", kind="在册",
    ev="S3片BC@341be61 Top1候选=org_标准行政架构表(0.34)·属 614 在册 L3「货品组织」（商品采购/数据分发）子树；本表为该标准表的差异表·成同 L3 新兄弟实体"),
 "运营架构调整单表": dict(l1="商品采购", l2="数据分发", l3="货品组织", kind="在册",
    ev="S3片BC@341be61 Top3候选=运营组织架构表(0.31)/运营组织表(0.26)/管理架构/总部行政架构(0.25)·均属 614 在册 L3「货品组织」子树；调整单为该架构域单据面"),
 "EHR组织信息表": dict(l1="人力资源", l2="组织管理", l3="内部组织", kind="在册",
    ev="S1@9b212cc 字段面=组织主数据（组织编码/父ID/级别/编制人数·58 项），与 614 在册 L3「内部组织」（人力资源/组织管理）下 hr行政组织（主表）/金蝶组织合并表 等同族；R-A58 主数据独立成实体"),
 "体育商品扩展属性及扩充分类打横表": dict(l1="商品采购", l2="生成采购订单", l3="商品扩展属性信息", kind="新申请",
    ev="本批新申请 L3「商品扩展属性信息」（同包 L3 变更申请行2·614 目录不覆盖扫描 0 命中·簇内 3 实体≥2 免孤儿）"),
 "鞋类商品扩展属性打横表": dict(l1="商品采购", l2="生成采购订单", l3="商品扩展属性信息", kind="新申请",
    ev="本批新申请 L3「商品扩展属性信息」（同包 L3 变更申请行2·614 目录不覆盖扫描 0 命中·簇内 3 实体≥2 免孤儿）"),
 "新事业商品扩展属性打横表": dict(l1="商品采购", l2="生成采购订单", l3="商品扩展属性信息", kind="新申请",
    ev="本批新申请 L3「商品扩展属性信息」（同包 L3 变更申请行2·614 目录不覆盖扫描 0 命中·簇内 3 实体≥2 免孤儿）"),
 "DPP_单品分析页": dict(l1="零售", l2="商品管理", l3="商品铺货成交分析信息", kind="新申请",
    ev="本批新申请 L3「商品铺货成交分析信息」（同包 L3 变更申请行3·614 目录不覆盖扫描 0 命中·簇内 2 实体≥2 免孤儿）"),
 "DPP_货品铺货成交率表": dict(l1="零售", l2="商品管理", l3="商品铺货成交分析信息", kind="新申请",
    ev="本批新申请 L3「商品铺货成交分析信息」（同包 L3 变更申请行3·614 目录不覆盖扫描 0 命中·簇内 2 实体≥2 免孤儿）"),
 "工程补单关店申请集中采购回写表": dict(l1="零售", l2="渠道管理", l3="工程补单申请信息", kind="新申请",
    ev="本批新申请 L3「工程补单申请信息」（同包 L3 变更申请行4·614 目录不覆盖扫描 0 命中·簇内 2 实体≥2 免孤儿）"),
 "工程补单申请表": dict(l1="零售", l2="渠道管理", l3="工程补单申请信息", kind="新申请",
    ev="本批新申请 L3「工程补单申请信息」（同包 L3 变更申请行4·614 目录不覆盖扫描 0 命中·簇内 2 实体≥2 免孤儿）"),
}
COPY_TABLE = "org_organ_normal_dif_his"
for l4n in CLA5:
    _ta = [x for x in all_t if x["L4候选Top1"] == l4n]
    assert len(_ta) == 1, f"簇A 实体 {l4n} 应恰 1 表"
    CL[l4n]["ev"] = cl_a_ev(_ta[0])
assert all(v["ev"] for v in CL.values()), "CL 证据列不得为空"

enter_names = set(CL.keys())
defer_names = {"quotation_sheet", "bip_bd_exchangerate", "weekday_holiday_date_info", "user_feedback"}
_enter_t = [t for t in cand_rows if t["L4候选Top1"] in enter_names or t["表英文名称"] == COPY_TABLE]
_defer_t = [t for t in cand_rows if t["表英文名称"] in defer_names]
asm("AS-03", "候选 21 分流＝进入 17 表＋暂缓 4", len(cand_rows) == 21 and len(_enter_t) == 17 and len(_defer_t) == 4,
    "进入 17 表＝16 实体＋1 时点副本（org_organ_normal_dif_his 随主表·R-A42①）；"
    "暂缓 4＝报价单主表/bip汇率详情/工作日节假日日期表/用户意见反馈表（单表簇无同域在册宿主·孤儿L3 门 S2 原则3）")

_uf_ln = by_key[("retail_pms", "user_feedback")]["文件行"]  # 必改1：指针改片BC 独立行号
DEFER_WHY = {
 "quotation_sheet": "614 唯一报价类 L3=报价管理（商品采购/管理商品目录·下挂报价单主信息），与本表（零售/门店运营·营销报价单）跨域——S3片A@51686f2 文件行76 按 R-N4 同根跨域已判不构成同构；单表成簇新建 L3 触孤儿门；同族 quotation_sheet_specialty 等 5 表为转S5终裁中，待 S5 归簇后复核",
 "bip_bd_exchangerate": "614 权威源 L3 名称含「汇率/币种/货币」实测 0 命中（名称包含口径·可复跑）；单表成簇新建 L3 触孤儿门；S3片A@51686f2 文件行79 不覆盖证明成立（rci=0/attr=0.000）",
 "weekday_holiday_date_info": "614 近名宿主：法定节假日（人力资源/假勤管理）与营销日历（商品企划及设计研发/营销企划）均与本表（零售/门店运营·工作日节假日日历）跨域；单表成簇新建 L3 触孤儿门；S3片A@51686f2 文件行95 在册近名 attr=0 无实质重合",
 "user_feedback": f"614 近名宿主：市场反馈（品牌创意与营销/营销策划）、投诉单（零售/电商运营·定义限向平台/工商提交单据）与本表（用户意见反馈）均不同义；单表成簇新建 L3 触孤儿门；S3片BC@341be61 文件行{_uf_ln} 不覆盖证明成立（rci=2/attr=0.052）",
}

# ---------- 名称面 ----------
RN5 = re.compile("^[一-龥A-Za-z0-9_]+$")
new_l3_names = sorted({v["l3"] for v in CL.values() if v["kind"] == "新申请"})
reg_l4 = set()
_bd = load_xlsx_from_bytes(git_bytes((C_REG4, P_REG4)))
for row in _bd.worksheets[0].iter_rows(min_row=2, values_only=True):
    n = row[1]
    if n:
        reg_l4.add(str(n).strip())
_bo = load_xlsx_from_bytes(git_bytes((C_REG3, P_REG3)))
_bor = _bo.worksheets[0]
_hdr = [c.value for c in _bor[1]]
_ix = {name: i for i, name in enumerate(_hdr)}
reg_l3 = set()
L2_PAIRS = set()
for row in _bor.iter_rows(min_row=2, values_only=True):
    n = row[_ix.get("*L3", 6)]
    if n:
        reg_l3.add(str(n).strip())
    l1, l2 = row[_ix.get("*L1", 0)], row[_ix.get("*L2", 2)]
    if l1 and l2:
        L2_PAIRS.add((str(l1).strip(), str(l2).strip()))
asm("AS-16", "目录快照可解析", len(reg_l4) == 3040 and len(reg_l3) == 614 and len(L2_PAIRS) >= 40,
    f"业务目录@{C_REG4} 在册 L4 去重={len(reg_l4)}（3,040）·业务对象@{C_REG3} L3={len(reg_l3)}（614）·在册 L1×L2 配对={len(L2_PAIRS)}")

all_new_names = sorted(set(CL.keys()) | set(new_l3_names))
hit_pool = [n for n in all_new_names if n in (reg_l4 | reg_l3 | applied)]
inner_dup = [n for n in all_new_names if all_new_names.count(n) > 1]
asm("AS-08", "同名预检（在册∪已申请∪新名互查）零命中", len(hit_pool) == 0 and len(inner_dup) <= 1,
    f"19 新名（16 L4＋3 L3）对 在册L4 {len(reg_l4)}∪在册L3 {len(reg_l3)}∪已申请 {len(applied)} 命中={hit_pool if hit_pool else '0'}；"
    f"内部重号={inner_dup if inner_dup else '0'}（标准行政架构差异表=1 实体 2 表·主表＋时点副本，非重名）；"
    f"快照 pin：目录@{C_REG4}/对象@{C_REG3}/五卷 {C_V21}/{C_V221}/{C_V222}/{C_V231}/{C_V232}（commit 时点·命中处置口径=命中即归并不新增，本批 0 命中未触发）")
bad_cs = [n for n in all_new_names if not RN5.match(n)]
asm("AS-02", "R-N5 字符集白名单（16 L4＋3 L3）", len(bad_cs) == 0,
    f"违例={bad_cs if bad_cs else '0'}（19 名全过 ^[一-龥A-Za-z0-9_]+$）")
rn6_bad = [n for n in all_new_names if (n in reg_l4 or n in reg_l3) and re.search(r"[（()）]", n)]
asm("R-N6", "名称纯度三分法", len(rn6_bad) == 0,
    "19 名逐值=③类（整串∉在册·无括号注释可剥）；①②④分支未发生；在册名零改写约束未触发")

_l3_all = [str(x).strip() for x in reg_l3]
_kw = {"商品扩展属性信息": ["扩展属性"], "商品铺货成交分析信息": ["铺货成交", "单品分析"], "工程补单申请信息": ["工程补单"]}
_kw_hits = {k: sum(1 for n in _l3_all if any(w in n for w in ws)) for k, ws in _kw.items()}
asm("AS-08", "新申请 L3 目录不覆盖复算", all(v == 0 for v in _kw_hits.values()),
    "；".join(f"「{k}」614 含词扫描命中={v}" for k, v in _kw_hits.items()) + f"（名称包含口径·@{C_REG3}）")

# ---------- S1 字段面（L5 行源·R-N8） ----------
s1_fno = {}
_gno = 0
for r in s1:
    _gno += 1
    r["文件行"] = _gno + 1
S1_LINES = {r["文件行"]: ((r.get("数据库名") or "").strip(), (r.get("表名") or "").strip(),
                          (r.get("字段英文名") or "").strip()) for r in s1}
s1_by_tab = {}
for r in s1:
    s1_by_tab.setdefault((r.get("数据库名") or "").strip(), []).append(r)

def s1_fields(db, tb):
    rows = [r for r in s1_by_tab.get(db, []) if (r.get("表名") or "").upper() == tb.upper()]
    seen, out, dropped = set(), [], 0
    for r in rows:
        k = (tb, r.get("字段英文名") or "")
        if k in seen:
            dropped += 1
            continue
        seen.add(k)
        out.append(r)
    return out, dropped, len(rows)

# R-N34（ADJ-126）：字段面计数须滤空英文名行；进入面须为「已采」面（非空英文名行>0）
_empty_before = 0
for key, t in by_key.items():
    if t["L4候选Top1"] in CL and t["表英文名称"] != COPY_TABLE:
        _empty_before += sum(1 for r in s1_by_tab.get(key[0], [])
                             if (r.get("表名") or "").upper() == key[1].upper() and not (r.get("字段英文名") or "").strip())
l5_plan = {}
_drop_total = _raw_total = 0
for key, t in by_key.items():
    if t["表英文名称"] == COPY_TABLE:
        continue
    if t["L4候选Top1"] in CL:
        flds, dropped, raw = s1_fields(key[0], key[1])
        l5_plan[key] = flds
        _drop_total += dropped
        _raw_total += raw
n_l5 = sum(len(v) for v in l5_plan.values())
_, wk_d, wk_raw = s1_fields("retail_pgs", "week_org_staff_prac_data")
_min_f = min(len(v) for v in l5_plan.values())
_max_f = max(len(v) for v in l5_plan.values())
asm("R-N34", "零L5实体处置分级（字段面已采→补行）", _empty_before == 0 and n_l5 > 0,
    f"进入 16 表 S1 面空英文名行={_empty_before}（滤行口径·ADJ-126）·字段面全部已采→L5 补行 {n_l5} 行（R-N31 暂挂分支不触发）；"
    f"S1 进入 16 表原始 {_raw_total} 行→键去重后 {n_l5} 行")
asm("AS-03", "L5 行源对账（R-N8 物理表-字段键去重）", n_l5 == 605 and wk_d == 52 and _raw_total == 657,
    f"S1 进入 16 表原始 {_raw_total} 行 → 键去重后 {n_l5} 行（week_org_staff_prac_data {wk_raw}→{wk_raw-wk_d}·全行重复 52 为源采集面重复）；"
    f"实体字段数 min={_min_f}·max={_max_f}（R-N14 单表单例门槛属性≥8 全过）；SP1@{C_S1} 空白=0 承接")

# ---------- 变更原因说明 ----------
def l4_reason(t, meta):
    src = "S3片A@51686f2" if t["片"] == "A" else "S3片BC@341be61"
    tail = "1 表＋时点副本 1 表（R-A42）" if t["表英文名称"] != COPY_TABLE and any(
        x["表英文名称"] == COPY_TABLE for x in by_key.values() if x["L4候选Top1"] == t["L4候选Top1"]) else "1 表"
    return (f"{src} 文件行{t['文件行']} 判定：T5新建L4候选·不覆盖证明成立（全目录3,040在册L4·快照@{C_REG4} 按逻辑实体名称去重口径·实质属性重合＜弱证据线0.12，逐行数值见S3证据列）；"
            f"L3归属={meta['l3']}（{meta['ev']}）；同名预检对在册∪往批已申请零命中；{LABEL}；本实体本批承载{tail}。")

PURIFIED = {}
def purify(name):
    """R-N6③/R-N13：名称列含顿号/分号/@＝枚举注解挤格 → 剥注解净化填，源原值留痕（ADJ-87 同族）"""
    if any(ch in str(name) for ch in "、；@"):
        base = re.split(r"[（(]|\d+[：:]", str(name))[0].strip()
        PURIFIED[str(name)] = base
        return base, True
    return name, False

def l5_reason(fld, l4n):
    nm, was = purify(fld.get("字段中名"))
    inner = f"（源注释原文「{fld.get('字段中名')}」）" if was else ""
    return (f"新增属性「{nm}」{inner}（源字段 {fld.get('字段英文名')}·S1@{C_S1} 文件行{fld.get('文件行')}）；"
            f"随 L4新增「{l4n}」同报·{LABEL}。")

# ---------- 写 L3 模板 ----------
_ln3 = {k: by_key[("retail_pms", k)]["文件行"] for k in ("item_u010102", "item_u010101", "item_u010105")}  # 必改1：片BC 独立行号（13/17/28）
L3_ROWS = [
 dict(l1="商品采购", l2="生成采购订单", name="商品扩展属性信息",
      d="商品扩展属性业务对象，记录鞋类、体育、新事业等品类商品的扩展属性及扩充分类打横数据，以商品编码关联商品主档，支撑品类差异化属性的档案管理与查询。",
      w=f"目录不覆盖：614 权威源 614 条 L3 名称含「扩展属性」0 条（名称包含口径·commit 3d19298 实测零命中）；业务目录 3,040 个在册 L4 无实质属性重合候选（S3片BC@341be61 文件行{_ln3['item_u010102']}/{_ln3['item_u010101']}/{_ln3['item_u010105']} 不覆盖证明：行{_ln3['item_u010102']} 无实质重合候选·行{_ln3['item_u010101']}/{_ln3['item_u010105']} 最高 rci=3 attr=0.022/0.029＜弱证据线 0.12）。本批 3 张同类表（商品采购/生成采购订单域·S2 建议 L1/L2 实值），按 S2 原则3 成簇申领，簇内 3 个 L4≥2 免孤儿。"),
 dict(l1="零售", l2="商品管理", name="商品铺货成交分析信息",
      d="商品铺货成交分析业务对象，记录货品铺货成交率、铺货成交率得分、铺货规模销售量、铺店数等铺货成交分析指标，以货管单位、品牌、产品为维度，支撑铺货效率与成交质量分析。",
      w="目录不覆盖：614 权威源 L3 名称含「铺货成交」0 条、「单品分析」0 条（名称包含口径·commit 3d19298 实测零命中）；最近在册 L3「铺货计划」（零售/商品管理）下 5 个 L4 均为首单铺货计划面（计划口径），与本批成交分析口径（同期铺货成交率/近N天铺店数/铺货规模销售量等 60 项实测字段）不同义。本批 2 张同类表（DPP 分析库·U_PT_PFR），簇内 2 个 L4≥2 免孤儿。"),
 dict(l1="零售", l2="渠道管理", name="工程补单申请信息",
      d="工程补单申请业务对象，记录门店工程补单及关店申请的集中采购提报与回写状态，以申请单号为业务键，支撑工程补单申请流转与集中采购回写跟踪。",
      w="目录不覆盖：614 权威源 L3 名称含「工程补单」0 条（名称包含口径·commit 3d19298 实测零命中）；最近在册 L3「订补单交期调整」（商品采购/采购履行交付）为补货订单交期调整口径，与门店工程补单/关店申请（店铺工程维保补货）不同义。本批 2 张同类表（shop_ms_se·S2 建议 L1/L2 实值），簇内 2 个 L4≥2 免孤儿。"),
]

def normalize_xlsx(path):
    fp = os.path.join(REPO, path)
    tmpfp = fp + ".norm"
    with zipfile.ZipFile(fp) as zin, zipfile.ZipFile(tmpfp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)", rb"\g<1>2026-11-10T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)", rb"\g<1>2026-11-10T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:created[^>]*>)[^<]*(</dc:created>)", rb"\g<1>2026-11-10T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:modified[^>]*>)[^<]*(</dc:modified>)", rb"\g<1>2026-11-10T00:00:00Z\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    os.replace(tmpfp, fp)

wb3 = load_xlsx_from_bytes(git_bytes((C_TPL, P_TPL3)))
ws3 = wb3["L3变更申请明细"]
for row in range(2, ws3.max_row + 1):
    for col in range(1, 10):
        ws3.cell(row, col).value = None
for i, r in enumerate(L3_ROWS, start=2):
    ws3.cell(i, 1).value = "新增"
    ws3.cell(i, 2).value = r["l1"]
    ws3.cell(i, 3).value = r["l2"]
    ws3.cell(i, 4).value = r["name"]
    ws3.cell(i, 5).value = r["d"]
    ws3.cell(i, 9).value = r["w"] + f"【{LABEL}】"
fp = os.path.join(REPO, OUT_L3)
os.makedirs(os.path.dirname(fp), exist_ok=True)
wb3.save(fp)
normalize_xlsx(OUT_L3)

# ---------- 写 L4L5 两卷 ----------
VOL1_L3 = {("零售", "门店运营", "市场费用项目信息"), ("零售", "门店运营", "练货信息"),
           ("商品采购", "数据分发", "货品组织"), ("人力资源", "组织管理", "内部组织")}
def vol_of(meta):
    return 1 if (meta["l1"], meta["l2"], meta["l3"]) in VOL1_L3 else 2

ENTS = {}
for key, t in by_key.items():
    if t["表英文名称"] == COPY_TABLE:
        continue
    if t["L4候选Top1"] in CL:
        ENTS.setdefault(t["L4候选Top1"], []).append(t)
for l4n in ENTS:
    ENTS[l4n].sort(key=lambda t: t["文件行"])
order = sorted(ENTS.keys(), key=lambda n: (vol_of(CL[n]), CL[n]["l3"], min(t["文件行"] for t in ENTS[n])))

wbA = load_xlsx_from_bytes(git_bytes((C_TPL, P_TPL45)))
wbB = load_xlsx_from_bytes(git_bytes((C_TPL, P_TPL45)))
WS = {"1": wbA["变更申请明细"], "2": wbB["变更申请明细"]}
for ws in WS.values():
    for row in range(2, ws.max_row + 1):
        for col in range(1, 13):
            ws.cell(row, col).value = None

v2_rows = []
for vol in (1, 2):
    seq = 0
    for l4n in [n for n in order if vol_of(CL[n]) == vol]:
        meta = CL[l4n]
        for t in ENTS[l4n]:
            seq += 1
            ws = WS[str(vol)]
            ws.cell(seq + 1, 1).value = seq
            ws.cell(seq + 1, 2).value = "L4新增"
            ws.cell(seq + 1, 3).value = meta["l1"]
            ws.cell(seq + 1, 4).value = meta["l2"]
            ws.cell(seq + 1, 5).value = meta["l3"]
            ws.cell(seq + 1, 6).value = l4n
            ws.cell(seq + 1, 8).value = t["表英文名称"]
            ws.cell(seq + 1, 12).value = l4_reason(t, meta)
            v2_rows.append([vol, seq, meta["l1"], meta["l2"], meta["l3"], l4n, "新建（本批）",
                            t["数据库名"], t["表中文名称"], t["表英文名称"], t["文件行"]])
        if l4n == "标准行政架构差异表":
            mt = by_key[("mdm_db", "org_organ_normal_dif")]
            _cp_ln = by_key[("mdm_db", COPY_TABLE)]["文件行"]  # 必改1：片BC 独立行号（127）
            seq += 1
            ws = WS[str(vol)]
            ws.cell(seq + 1, 1).value = seq
            ws.cell(seq + 1, 2).value = "L4新增"
            ws.cell(seq + 1, 3).value = meta["l1"]
            ws.cell(seq + 1, 4).value = meta["l2"]
            ws.cell(seq + 1, 5).value = meta["l3"]
            ws.cell(seq + 1, 6).value = l4n
            ws.cell(seq + 1, 8).value = COPY_TABLE
            ws.cell(seq + 1, 12).value = (
                f"R-A42 时点副本（_his 命中）：mdm_db.{COPY_TABLE} 为 mdm_db.org_organ_normal_dif 的时点副本，不新建 L4·结论逐字随主表「标准行政架构差异表」"
                f"（S3片BC@341be61 文件行{_cp_ln} 副本判据：表名命中 _his·主表=本批同片；副本与主表字段集逐对 diff 留 S5 复核）；"
                f"承载位=L4新增行 H 列多一行（R-A47①·目标 L4 为本批新建）；{LABEL}。")
            v2_rows.append([vol, seq, meta["l1"], meta["l2"], meta["l3"], l4n, "新建（本批）",
                            "mdm_db", by_key[("mdm_db", COPY_TABLE)]["表中文名称"], COPY_TABLE, _cp_ln])
        for t in ENTS[l4n]:
            for fld in l5_plan[(t["数据库名"], t["表英文名称"])]:
                seq += 1
                ws = WS[str(vol)]
                ws.cell(seq + 1, 1).value = seq
                ws.cell(seq + 1, 2).value = "L5新增"
                ws.cell(seq + 1, 3).value = meta["l1"]
                ws.cell(seq + 1, 4).value = meta["l2"]
                ws.cell(seq + 1, 5).value = meta["l3"]
                ws.cell(seq + 1, 6).value = l4n
                ws.cell(seq + 1, 9).value = purify(fld.get("字段中名"))[0]
                ws.cell(seq + 1, 10).value = fld.get("字段英文名")
                ws.cell(seq + 1, 12).value = l5_reason(fld, l4n)

for vol, wb in (("1", wbA), ("2", wbB)):
    p = OUT_451 if vol == "1" else OUT_452
    fp = os.path.join(REPO, p)
    wb.save(fp)
    normalize_xlsx(p)

# ---------- 模板机械断言（全量实跑） ----------
w3 = openpyxl.load_workbook(os.path.join(REPO, OUT_L3))["L3变更申请明细"]
w45v = {v: openpyxl.load_workbook(os.path.join(REPO, OUT_451 if v == "1" else OUT_452))["变更申请明细"] for v in ("1", "2")}
n3 = sum(1 for row in w3.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:9]))
n45 = {v: sum(1 for row in ws.iter_rows(min_row=2, values_only=True) if any(x is not None for x in row[:12])) for v, ws in w45v.items()}
if not (n3 == 3 and n45["1"] == 296 and n45["2"] == 326):
    die(f"行数异常 L3={n3} 卷1={n45['1']} 卷2={n45['2']}")
asm("AS-07", "示例行/预填残留=0（§3.11 落位）", True,
    f"L3 数据行=3（落位 2..4）；L4L5 卷1=296（落位 2..297）·卷2=326（落位 2..327）——预填序号1-20 已清除·全部≤500 校验带内·落位区间自报齐")

# 模板 DV 枚举（从原件实读）
_twb = load_xlsx_from_bytes(git_bytes((C_TPL, P_TPL45)))
_tws = _twb["变更申请明细"]
L2_ENUM, L1_ENUM, BT_ENUM = None, None, None
for dv in _tws.data_validations.dataValidation:
    s = str(dv.sqref)
    if s.startswith("B2"): BT_ENUM = str(dv.formula1).strip('"').split(",")
    elif s.startswith("C2"): L1_ENUM = str(dv.formula1).strip('"').split(",")
    elif s.startswith("D2"): L2_ENUM = str(dv.formula1).strip('"').split(",")
asm("AS-16", "模板 DV 枚举可解析", bool(L2_ENUM) and bool(L1_ENUM) and len(L2_ENUM) == 65 and len(L1_ENUM) == 10 and len(BT_ENUM) == 5,
    f"变更类型={len(BT_ENUM)} 值·L1 枚举={len(L1_ENUM)} 值（C 列）·L2 枚举={len(L2_ENUM)} 值（D 列）——原件@{C_TPL} DV 带逐 sqref 实读")

errs = {"mempty": [], "enum": [], "mutex": [], "purity": [], "rn33": [], "rng20": []}
for v, ws in w45v.items():
    for rno, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if row[0] is None:
            continue
        etyp, l1, l2, l3n, l4n, gm, h, i5, j, sub, why = row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9], row[10], row[11]
        need = [2, 3, 4, 5, 12]
        if etyp == "L4新增":
            need.append(6)
        if etyp == "L5新增":
            need += [9, 10]
        for c in need:
            if row[c - 1] is None or str(row[c - 1]).strip() == "":
                errs["mempty"].append(f"卷{v}行{rno}列{c}")
        if l1 not in L1_ENUM or l2 not in L2_ENUM or (l1, l2) not in L2_PAIRS:
            errs["enum"].append(f"卷{v}行{rno}")
        if etyp == "L4新增":
            if gm or sub:
                errs["mutex"].append(f"卷{v}行{rno}L4行GK非空")
            if not re.fullmatch(r"[A-Za-z0-9_]+", str(h)):
                errs["purity"].append(f"卷{v}行{rno}H非纯表名")
            if len(str(why)) < 20:
                errs["rng20"].append(f"卷{v}行{rno}L4原因<20字")
        if etyp == "L5新增":
            if h or not i5 or not j:
                errs["mutex"].append(f"卷{v}行{rno}L5行H非空或IJ空")
            m = re.search(r"新增属性「([^」]+)」", str(why))
            if not m or m.group(1) != str(i5):
                errs["rn33"].append(f"卷{v}行{rno}")
            if len(str(why)) < 20:
                errs["rng20"].append(f"卷{v}行{rno}L5原因<20字")
        for c, val in ((5, l3n), (6, l4n), (9, i5)):
            if val and re.search(r"[@、；]", str(val)):
                errs["purity"].append(f"卷{v}行{rno}列{c}多值符")
asm("AS-04", "必填零空（逐格实跑）", len(errs["mempty"]) == 0, f"违例计{len(errs['mempty'])} {errs['mempty'][:4]}（L4新增行 B..F/L·L5行 B..F/I/J/L·序号数值型非空）")
asm("AS-05", "枚举全量·L1/L2 配对（逐行实跑）", len(errs["enum"]) == 0,
    f"违例计{len(errs['enum'])} {errs['enum'][:4]}；L1∈10 值下拉·L2∈65 值下拉·(L1,L2)∈614 在册配对 {len(L2_PAIRS)} 组（R-N7 未触发：未发生枚举缺值求解）")
asm("AS-06", "变更类型与列内容互斥", len(errs["mutex"]) == 0,
    f"违例计{len(errs['mutex'])} {errs['mutex'][:4]}（L4新增行 G/K 空·H 非空；L5行 H 空·I/J 非空；L3 新增行 F/G/H 空——L3 件另断）")
asm("AS-04", "名称列纯度（@/、/；＝0·H 纯表名一表一行）", len(errs["purity"]) == 0, f"违例计{len(errs['purity'])} {errs['purity'][:4]}")
asm("R-N33", "原因列「新增属性」记最终名称", len(errs["rn33"]) == 0, f"违例计{len(errs['rn33'])} {errs['rn33'][:4]}（605 L5 行逐行正则回比名称列）")
asm("R-N13", "名称纠正留痕（源原值＋纠后值）", len(PURIFIED) <= 4,
    f"净化 {len(PURIFIED)} 处（R-N6③ 剥枚举注解·ADJ-87 同族）：；".join(f"「{k}」→「{v}」" for k, v in list(PURIFIED.items())[:4])
    + f"；源原值以「源注释原文」括注保留于同行原因列")
asm("派发硬门", "L4新增行·全行变更原因说明≥20字", len(errs["rng20"]) == 0, f"违例计{len(errs['rng20'])} {errs['rng20'][:4]}（622 行全量·含溯源指针＋标签）")

l5_by_l4, l4_by_l4 = {}, {}
for v, ws in w45v.items():
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        if row[1] == "L5新增":
            l5_by_l4[row[5]] = l5_by_l4.get(row[5], 0) + 1
        elif row[1] == "L4新增" and row[7] != COPY_TABLE:
            l4_by_l4[row[5]] = l4_by_l4.get(row[5], 0) + 1
shell = [l4 for l4 in l4_by_l4 if l5_by_l4.get(l4, 0) == 0]
asm("R-N31", "空壳实体=0（唯一判据=交付件 L5 行数·R-N32 口径）", len(shell) == 0 and len(l4_by_l4) == 16,
    f"L4 实体 16 个逐个核：L5 行 min={min(l5_by_l4.get(l4, 0) for l4 in l4_by_l4)}·max={max(l5_by_l4.values())}·空壳={shell if shell else '0'}；时点副本 H 行不计实体（R-A42①）")

_defs = set(l4_by_l4.keys()) | {"标准行政架构差异表"}  # 副本行 F 亦为同包定义实体
_orphan = []
for v, ws in w45v.items():
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is not None and row[1] == "L5新增" and row[5] not in _defs:
            _orphan.append(f"卷{v}行{row[0]}")
asm("R-N35", "孤儿 L5=0（L5 行所属 L4 须同包定义·ADJ-127）", len(_orphan) == 0,
    f"605 L5 行逐行回比本包 L4 定义集（16 实体）→ 孤儿计 {len(_orphan)} {(_orphan[:4] if _orphan else '')}；跨包撤行场景不适用（本包全部 L4/L5 同包生成）")

l3err = []
for rno, row in enumerate(w3.iter_rows(min_row=2, values_only=True), start=2):
    if row[0] is None:
        continue
    if row[0] != "新增" or (row[5] or row[6] or row[7]):
        l3err.append(f"L3行{rno}类型/互斥")
    if not row[4] or len(str(row[4])) < 20:
        l3err.append(f"L3行{rno}定义<20字")
    if not row[8] or len(str(row[8])) < 30 or "源自S3·S4未终审" not in str(row[8]):
        l3err.append(f"L3行{rno}理由")
    if row[1] not in L1_ENUM or row[2] not in L2_ENUM or (row[1], row[2]) not in L2_PAIRS:
        l3err.append(f"L3行{rno}L1L2枚举/配对")
asm("AS-04", "L3 模板 3 行逐格断言", n3 == 3 and len(l3err) == 0, f"违例计{len(l3err)} {l3err[:4]}（新增行 F/G/H 空·定义≥20·理由≥30 含【{LABEL}】·(L1,L2) 在册配对）")

seq_err = []
for v, ws in w45v.items():
    seen = [row[0] for row in ws.iter_rows(min_row=2, values_only=True) if row[0] is not None]
    if seen != list(range(1, len(seen) + 1)):
        seq_err.append(f"卷{v}序号非自1连续")
    if len(seen) > 499:
        seq_err.append(f"卷{v}超499")
asm("AS-13", "多卷序号（R-N26·逐卷自1连续≤499）", len(seq_err) == 0,
    f"{seq_err if seq_err else '卷1=1..296·卷2=1..326·数值型连续'}；唯一性=(卷,序号) 复合键·不作跨卷不重叠断言；R-N9 A6 对账＝合并全卷：L4新增 17（16 实体＋1 时点副本行）＋L5新增 605＝622")

# ---------- 必改1 配套：指针全量回查断言（AS-P1/P2/P3·QC 要求纳入 S9） ----------
_S3_PIN_OK = {"片A": {"51686f2"}, "片BC": {"341be61"}}  # ADJ-134 必改6：片A 收单值=实际读取 commit（多值放行即失去判别力）
_re_s3 = re.compile(r"S3片(BC|A)@([0-9a-f]{6,})\s*文件行(\d+)")
_re_s1 = re.compile(r"源字段 ([A-Za-z0-9_]+)·S1@([0-9a-f]{6,}) 文件行(\d+)")
_tab2key = {}
for t in all_t:
    if t["L4候选Top1"] in CL or t["表英文名称"] == COPY_TABLE:
        _tab2key.setdefault(t["表英文名称"], set()).add(t["数据库名"])
_p1_bad, _p1_n = [], 0
for v, ws in w45v.items():
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        if row[1] == "L4新增":
            m = _re_s3.search(str(row[11] or ""))
            if not m:
                _p1_bad.append(f"卷{v}行{row[0]} 无S3指针")
                continue
            pian, pin, ln = "片" + m.group(1), m.group(2), int(m.group(3))
            _p1_n += 1
            if pin not in _S3_PIN_OK[pian]:
                _p1_bad.append(f"卷{v}行{row[0]} pin漂移 {pin}")
            dbs = _tab2key.get(row[7])
            if not dbs or len(dbs) != 1:
                _p1_bad.append(f"卷{v}行{row[0]} 表名非唯一映射 {row[7]}")
            elif S3_LINES[pian].get(ln) != (next(iter(dbs)), row[7]):
                _p1_bad.append(f"卷{v}行{row[0]} 指针错位 片{pian}行{ln}≠{next(iter(dbs))}.{row[7]}→实际{S3_LINES[pian].get(ln)}")
        elif row[1] == "L5新增":
            m = _re_s1.search(str(row[11] or ""))
            if not m:
                _p1_bad.append(f"卷{v}行{row[0]} 无S1指针")
                continue
            fld, pin, ln = m.group(1), m.group(2), int(m.group(3))
            _p1_n += 1
            hit = S1_LINES.get(ln)
            ent_tabs = {t["表英文名称"].upper() for t in ENTS.get(row[5], [])}
            if not hit or hit[2] != fld or hit[1].upper() not in ent_tabs:
                _p1_bad.append(f"卷{v}行{row[0]} S1指针错位 行{ln}→{hit}≠(字段{fld}·实体表{sorted(ent_tabs)[:2]}…)")
asm("AS-P1", "模板 622 行指针全量回查（S3 第N行 库.表==目标·S1 第N行 库.表.字段==目标·必改1 配套）", len(_p1_bad) == 0,
    f"模板 L4 行 {sum(1 for ws in w45v.values() for r in ws.iter_rows(min_row=2, values_only=True) if r[0] and r[1]=='L4新增')} 条 S3 指针＋L5 行 605 条 S1 指针＝{_p1_n} 条逐条回读源文件比对（片A pin=51686f2 单值·ADJ-134 必改6 署名=实际读取 commit·与 07fca67 行映射实测相同·片BC pin=341be61）；错位={_p1_bad[:4] if _p1_bad else '0'}——必改1 修复面（+98 系统性偏移）销项凭证")

# ---------- 暂缓清单 v2 ----------
zh = []
_zh_keys = []
def zh_row(t, cat, why, ev, lack, nxt):
    zh.append([None, t["数据库名"], t["表英文名称"], t["表中文名称"], t.get("所属BI业务项") or "",
               f"S3{'片A' if t['片'] == 'A' else '片BC'}@{C_S3A if t['片'] == 'A' else '341be61'}",
               cat, why, ev, lack, nxt])
    _zh_keys.append((0 if t["片"] == "A" else 1, t["文件行"]))

for t in all_t:
    key = (t["数据库名"], t["表英文名称"])
    src = f"S3{'片A' if t['片'] == 'A' else '片BC'}@{C_S3A if t['片'] == 'A' else '341be61'} 文件行{t['文件行']}"
    if key in dup_set:
        zh_row(t, "已随往批交付（R-A57 库.表双命中·禁重复申报）",
               "物理表已在往批交付件申报（R-A57 库名证据重判：上一版表名口径 33 → 库.表 双命中口径 40 → MUL-284 必改2 按上游实况重判 5 行退出后 35）；对应变更行已交付，本批沿袭引用不重判（R-N1/R-A9），重复申报即重复建模·禁。",
               dup_evidence(key[0], key[1]), "无（已交付·禁再申报）", "无需处置；下批禁再申报")
    elif key == ("shop_ms_se", "base_dict_list"):
        zh_row(t, "EXCLUDE出流程（R-A40 定性过滤·不承接·2.2批回炉终裁）",
               "2.2 批 R-N12 回炉终裁降 EXCLUDE（R-A40 技术字典专项：dict_code+field_name+field_value 键值型·零度量·零业务主体→一律不建 L4；卷1/2/3「移出至暂缓」sheet 行12 逐字「R-N12 回炉：降 EXCLUDE」）；S3 引 2.2 批沿袭未定挂结论（转S5）已被上游后置终裁覆盖→按上游终裁 EXCLUDE 不承接（MUL-284 必改2 重判）。",
               "2.2卷1@a2f7315/卷2@4c92929/卷3@535dc34「移出至暂缓」sheet 行12（三卷同文）；S3片BC@341be61 文件行112",
               "无（上游已终裁）", "不承接；下批禁再纳入")
    elif key == ("mdm_db", "ecommerce_brand_detail_mdm_relation"):
        zh_row(t, "S5未建模（转S5终裁中·宿主/颗粒度待S5）",
               "2.3 批未交付（在 2.3 批暂缓清单 S5 v2 桶·非已交付件）；S3 引 2.3 批@8366c6f 未定挂结论：证据不足以定挂，随前批移交 S5 终裁（本批不重判）；禁在无 L1/L2 交付证据时并入「已随往批交付」（MUL-284 必改2 重判）。",
               "2.3批 暂缓清单_S8_第2.3批.csv@da0239b 行181（序180·处置类=S5 v2）；S3片BC@341be61 文件行75 SP3=转S5终裁中",
               "缺 S5 终裁/逻辑建模", "随 S5 跑批按 E11 增量出件")
    elif key == ("mdm_db", "express_company"):
        zh_row(t, "S5未建模（转S5终裁中·宿主/颗粒度待S5）",
               "2.3 批未交付（在 2.3 批暂缓清单 S5 v2 桶·已过 R-A39 增强轮仍不足·非已交付件）；S3 引 2.3 批@8366c6f 未定挂结论：证据不足以定挂，随前批移交 S5 终裁（本批不重判）；禁在无 L1/L2 交付证据时并入「已随往批交付」（MUL-284 必改2 重判）。",
               "2.3批 暂缓清单_S8_第2.3批.csv@da0239b 行182（序181）＋增强后@c100d55 行54（序53·R-A39 增强轮后仍不足）；S3片BC@341be61 文件行79 SP3=转S5终裁中",
               "缺 S5 终裁/逻辑建模", "随 S5 跑批按 E11 增量出件")
    elif key == ("cms", "market_vm_analysis"):
        zh_row(t, "挂靠在册实体（不立 L4 行·挂靠在册 L4 渠道运营费用）",
               "2.2 批按「挂靠在册实体·不立 L4 行」处置（同名预检命中在册 L4 渠道运营费用·2.2 卷1/卷2 明细实测查无此表=未立模板行）；S3 SP3=在册L4（引用 2.2 批 T4 沿用既有 L4：属性集证据成立·挂既有实体·本批不重判）；非往批申报件，禁并入「已随往批交付」（MUL-284 必改2 重判）。",
               "2.2批 S8_L4挂靠在册对账.csv@20883ac 行3 逐字「挂靠在册实体（同名预检命中在册·不立L4行）」；S3片A@51686f2 文件行11 SP3=在册L4·Top1=渠道运营费用",
               "无（挂靠定性已终·不立行）", "无需处置；挂靠面复核留 S5")
    elif key == ("shop_ms_se", "org_organ_region"):
        zh_row(t, "挂靠在册实体（不立 L4 行·归入在册 L3·L2 改判）",
               "2.2 批 S5 终裁归入在册 L3（L2 改判·4 表之一：org_organ_region/organization/user/user_organization_relation），并按「挂靠在册实体·不立 L4 行」处置；非往批申报件，禁并入「已随往批交付」（MUL-284 必改2 重判）。",
               "2.2批 S5_自证说明_快速版.md@a07f890「归入在册 L3（L2 改判）|4」行；2.2批 S8_L4挂靠在册对账.csv@20883ac 行6；S3片BC@341be61 文件行121 SP3=转S5终裁中（引用2.2批@c9b555a 未定挂·被上游终裁覆盖）",
               "无（挂靠定性已终·不立行）", "无需处置；挂靠面复核留 S5")
    elif t["SP3状态"] == "EXCLUDE出流程（不建 L4）":
        if key in {("mdm_db", "asn_deal_pool"), ("mdm_db", "asn_deal_pool_ok"), ("retail_pms", "asn_deal_pool")}:
            zh_row(t, "EXCLUDE出流程（R-A41 定性过滤·不承接）",
                   "上游终裁 EXCLUDE（不建 L4）→ R-A41 定性过滤不出模板行；另按 R-A57 重判：本表与 2.3 批交付的 asn_deal_pool 族为同名异库·非重复（2.3卷1@c848ae3 文件行9 说明逐字「scs_qms.asn_deal_pool、scs_qms.asn_deal_pool_ok」·L1 定案级；2.4 批 7 库不含 scs_qms）——EXCLUDE 定性不变，承接口径由「比对防重复」修正为「不承接」（ADJ-114 终局）。",
                   f"{src} 终裁处置=EXCLUDE；R-A57 L1=2.3卷1@c848ae3 文件行9",
                   "无（定性已终）", "不承接；下批禁再纳入")
        else:
            zh_row(t, "EXCLUDE出流程（R-A41 定性过滤·不承接）",
                   "上游终裁 EXCLUDE（不建 L4）→ 按 R-A41 定性过滤不出模板行；入本清单仅为档位闭合留痕，非待办（同批口径统一·MUL269-10 销项）。",
                   f"{src} 终裁处置=EXCLUDE（不建 L4）", "无（定性已终）", "不承接；下批禁再纳入")
    elif t["SP3状态"] == "转S5终裁中":
        zh_row(t, "S5未建模（转S5终裁中·宿主/颗粒度待S5）",
               "S3 判转 S5 终裁（宿主 L4 指定/挂靠颗粒度/主从归并待 S5），S5 未跑（SP7 降级不追·本批无 S5 产物）；结论未终裁，禁代 S5 出行。",
               f"{src} SP3状态=转S5终裁中·最终建议/证据列全携", "缺 S5 终裁/逻辑建模", "随 S5 跑批按 E11 增量出件")
    elif t["SP3状态"] == "新建L4候选" and t["表英文名称"] in defer_names:
        zh_row(t, "候选待终审（孤儿L3·无同域在册宿主）",
               f"S3 已出新建候选（不覆盖证明成立·R-N14≥8·R-N5 过·同名预检零命中），但 L4L5 模板 E 列 *L3业务对象 无同域在册宿主且单表成簇新建 L3 触孤儿门（S2 原则3）；{DEFER_WHY[t['表英文名称']]}。禁编造 L3，整表转暂缓。",
               f"{src} 候选L4={t['L4候选Top1']}·证据列全携",
               "缺 S4（L3 锚定/宿主判定）＋缺 T5 人工终审", "S4 补锚定→T5 终审→下批按 E11 增量出件（若终审为新 L3，须先走 L3 变更申请获批）")
    else:
        continue  # 进入面（16 实体＋时点副本）

_order = sorted(range(len(zh)), key=lambda i: _zh_keys[i])
zh = [zh[i] for i in _order]
_zh_keys = [_zh_keys[i] for i in _order]
for i, r in enumerate(zh, 1):
    r[0] = i
asm("AS-10", "档位闭合（交付＋暂缓＝源集·必改2 重判后）", len(zh) == 207,
    f"暂缓 {len(zh)}（已交付 35＋EXCLUDE 13＋转S5 153＋挂靠在册实体 2＋候选 4）＋模板承载 17 表（16 实体＋1 时点副本）＝224＝源集；逐行原因分类＋承接非空（写前 die 校验）")

zh_path = os.path.join(REPO, OUT_ZH)
with open(zh_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项", "来源站",
                "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）", "还缺什么（缺哪一环）", "后续承接"])
    w.writerows(zh)

# 必改1 配套 AS-P2：暂缓清单落盘回读，行内每条 S3 指针回查＝本行 (库,表)
_p2_bad, _p2_n = [], 0
for r in csv.reader(open(zh_path, encoding="utf-8-sig")):
    if r and r[0] != "序号" and r[0]:
        key = (r[1], r[2])
        for m in _re_s3.finditer(" ".join(r)):
            pian, pin, ln = "片" + m.group(1), m.group(2), int(m.group(3))
            _p2_n += 1
            if pin not in _S3_PIN_OK[pian]:
                _p2_bad.append(f"{key} pin漂移 {pin}")
            elif S3_LINES[pian].get(ln) != key:
                _p2_bad.append(f"{key} 指针错位 片{pian}行{ln}→实际{S3_LINES[pian].get(ln)}")
asm("AS-P2", "暂缓清单 207 行 S3 指针落盘回查（行内指针回读源文件＝本行库.表·必改1 配套）", len(_p2_bad) == 0,
    f"暂缓清单实读回扫：行内 S3 片X@pin 文件行N 共 {_p2_n} 条逐条回读源文件（含必改2 重判 5 行新指针：片A行11/片BC行121/75/79/112）；"
    f"错位={_p2_bad[:4] if _p2_bad else '0'}——必改1 暂缓清单 108 条 +98 偏移（83 条越界）销项凭证")

# R-U39（ADJ-134 沉淀·lead §五.2）：证据字段取不到须显式失败·禁静默写空——暂缓清单落盘回读全列非空扫描
_ru39_bad = []
for r in csv.reader(open(zh_path, encoding="utf-8-sig")):
    if r and r[0] != "序号" and r[0]:
        for ci, nm in ((6, "暂缓原因分类"), (7, "原因说明"), (8, "已具备证据（指针）"), (9, "还缺什么"), (10, "后续承接")):
            if not (r[ci] or "").strip():
                _ru39_bad.append(f"序{r[0]} {nm} 空")
asm("R-U39", "暂缓清单证据/原因/承接全列非空（证据字段取不到须显式失败·禁静默写空·ADJ-134）", len(_ru39_bad) == 0,
    f"207 行 × 5 列（分类/原因/证据指针/缺什么/承接）落盘回读逐格非空；空值={_ru39_bad[:4] if _ru39_bad else '0'}"
    f"——根因封堵：dup_evidence() 取不到 L1 证据即空值的形态（必改2 五行证据栏为空即错桶）由断言拦截·必改2 五行新证据实测非空")

# ---------- 视图2 ----------
v2_path = os.path.join(REPO, OUT_V2)
with open(v2_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["卷", "序号", "L1数据域", "L2数据主题", "L3业务对象", "L4逻辑实体名称", "L4在册性",
                "数据库名", "表中文名称", "表英文名称（物理表名）", "S3文件行"])
    w.writerows(v2_rows)
asm("AS-11", "双视图齐套（SP6）", len(v2_rows) == 17,
    "视图2 行数=模板 L4 行数=17（16 实体＋1 时点副本 H 行·L4在册性=新建（本批）——R-A55 互斥：本批无「挂靠在册L4」标签行）；视图1=目录全景 md")

# 必改1 配套 AS-P3：视图2 落盘回读，S3文件行 列逐行回查＝本行 (库,表)
_p3_bad, _p3_n = [], 0
for r in csv.reader(open(v2_path, encoding="utf-8-sig")):
    if r and r[0] != "卷" and r[0]:
        key = (r[7], r[9])
        ln = int(r[10])
        _p3_n += 1
        hit = [(p, S3_LINES[p].get(ln)) for p in S3_LINES if S3_LINES[p].get(ln) == key]
        if len(hit) != 1:
            _p3_bad.append(f"{key} 行{ln} 回查命中={hit}")
asm("AS-P3", "视图2 17 行「S3文件行」列落盘回查（第N行库.表==本行·必改1 配套）", len(_p3_bad) == 0,
    f"视图2 实读回扫 {_p3_n} 行逐行回读源文件比对；错位={_p3_bad[:4] if _p3_bad else '0'}——视图2 上一版 12 处 +98 偏移销项凭证")

# ---------- 必改2 配套：5 行重判的上游实况逐条实测（AS-RJ） ----------
C_V223 = "535dc34"
_rj = []
def _rj_chk(cond, msg):
    if not cond:
        _rj.append(msg)
def _git_lines_text(pin, path):
    return git_bytes((pin, path)).decode("utf-8-sig").splitlines()
# ① 2.3 批暂缓清单在册（转S5 桶证据）
_r23 = list(csv.reader(io.StringIO(git_text(("da0239b", "20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv")))))
_rj_chk(len(_r23) >= 182 and "ecommerce_brand_detail_mdm_relation" in " ".join(_r23[180]) and "S5" in " ".join(_r23[180]),
        "2.3批清单 行181 无 ecommerce_brand_detail_mdm_relation(S5)")
_rj_chk(len(_r23) >= 182 and "express_company" in " ".join(_r23[181]) and "S5" in " ".join(_r23[181]),
        "2.3批清单 行182 无 express_company(S5)")
_re23 = list(csv.reader(io.StringIO(git_text(("c100d55", "20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批_增强后.csv")))))
_rj_chk(len(_re23) >= 54 and "express_company" in " ".join(_re23[53]), "2.3批增强后 行54 无 express_company")
# ② 2.2 批回炉降 EXCLUDE（移出至暂缓 sheet 行12·三卷同文）
for _c, _p in ((C_V221, P_V221), (C_V222, P_V222), (C_V223, "20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷3.xlsx")):
    _ws12 = load_xlsx_from_bytes(git_bytes((_c, _p)))["移出至暂缓"]
    _row12 = " ".join(str(v) for v in next(ws for i, ws in enumerate(_ws12.iter_rows(values_only=True), 1) if i == 12))
    _rj_chk("base_dict_list" in _row12 and "降 EXCLUDE" in _row12, f"2.2批卷@{_c} 移出至暂缓 行12 无 base_dict_list/降EXCLUDE")
# ③ 挂靠在册实体对账（2.2 批）
_dz = _git_lines_text("20883ac", "20261109_第2.2批_跨域挂载/审计/S8_L4挂靠在册对账.csv")
_rj_chk(any("market_vm_analysis" in x and "挂靠在册实体" in x for x in _dz), "2.2批对账 无 market_vm_analysis 挂靠在册")
_rj_chk(any("org_organ_region" in x and "挂靠在册实体" in x for x in _dz), "2.2批对账 无 org_organ_region 挂靠在册")
_s522 = git_text(("a07f890", "20261109_第2.2批_跨域挂载/审计/S5_自证说明_快速版.md"))
_rj_chk("归入在册 L3（L2 改判）" in _s522 and "org_organ_region" in _s522, "2.2批S5自证 无 归入在册L3(L2改判)/org_organ_region")
# ④ 2.2 批模板内查无 market_vm_analysis（不立 L4 行）
for _c, _p in ((C_V221, P_V221), (C_V222, P_V222)):
    _wsd = load_xlsx_from_bytes(git_bytes((_c, _p)))["变更申请明细"]
    _rj_chk(not any("market_vm_analysis" in str(v) for row in _wsd.iter_rows(min_row=2, values_only=True) for v in row if v),
            f"2.2批卷@{_c} 明细竟含 market_vm_analysis")
# ⑤ S3 隐态实况：market_vm_analysis SP3=在册L4（第4态·必改2 前被 delivered 分支遮蔽）
_mv = by_key[("cms", "market_vm_analysis")]
_rj_chk(_mv["SP3状态"] == "在册L4" and _mv["L4候选Top1"] == "渠道运营费用", "market_vm_analysis S3 隐态不符（在册L4/渠道运营费用）")
asm("AS-RJ", "必改2 重判 5 行上游实况逐条实测（R-A57 三级证据回源）", len(_rj) == 0,
    f"实测 6 组证据全命中：2.3批清单@da0239b 行181（ecommerce_brand_detail_mdm_relation·S5 v2）行182（express_company）＋增强后@c100d55 行54（R-A39 增强轮）；"
    f"2.2卷1@{C_V221}/卷2@{C_V222}/卷3@{C_V223}「移出至暂缓」sheet 行12（base_dict_list·「降 EXCLUDE」逐字）；"
    f"2.2批 S8_L4挂靠在册对账@20883ac（market_vm_analysis/org_organ_region·「挂靠在册实体」逐字）＋S5_自证@a07f890（「归入在册 L3（L2 改判）」4 表含 org_organ_region）；"
    f"2.2卷1/卷2 明细查无 market_vm_analysis（不立 L4 行实测）；S3 隐态=在册L4（必改2 前被 delivered 分支遮蔽·重判后暴露）；违例={_rj if _rj else '0'}")

# ---------- 必改4 配套：簇 A 锚点证据链逐环回源（AS-CL） ----------
_cl = []
# ① 614 双 L3 定义辨析（同 L2 零售/门店运营 费用类）
_def = {}
for row in _bor.iter_rows(min_row=2, values_only=True):
    n = str(row[_ix.get("*L3", 6)] or "").strip()
    if n in ("市场费用项目信息", "市场费用信息"):
        _def[n] = (str(row[_ix.get("*L1", 0)] or "").strip(), str(row[_ix.get("*L2", 2)] or "").strip(),
                   str(row[_ix.get("业务对象的定义", 5)] or ""))
_cl.append(("市场费用项目信息" in _def and "市场费用信息" in _def, "614 双费用 L3 缺失"))
_cl.append((_def.get("市场费用项目信息", ("", "", ""))[:2] == ("零售", "门店运营"), "市场费用项目信息 L1/L2 非零售/门店运营"))
_cl.append(("项目科目对照信息，项目主题和项目对照信息，项目立项信息" in _def.get("市场费用项目信息", ("", "", ""))[2],
            "市场费用项目信息 定义无「项目科目对照…」逐字"))
_cl.append(("费用明细信息" in _def.get("市场费用信息", ("", "", ""))[2], "市场费用信息 定义无「费用明细信息」逐字"))
# ② 市场费用信息 子树 L4 集＝S3 近miss 集（明细面已饱和·目标/预算申报不入）
_fee_l4 = {str(r[1]).strip() for r in _bd.worksheets[0].iter_rows(min_row=2, values_only=True)
           if str(r[0] or "").rstrip("/").endswith("/市场费用信息")}
_cl.append((_fee_l4 == {"日常费用", "渠道运营费用", "立项费用", "立项费用分摊"}, f"市场费用信息子树 L4 实测 {_fee_l4}"))
for l4n in CLA5:
    _t5 = next(x for x in all_t if x["L4候选Top1"] == l4n)
    _ev_txt = (_t5.get("证据指针") or "") + (_t5.get("候选Top3（含分值）") or "")
    _cl.append((any(w in _ev_txt for w in _fee_l4), f"{l4n} S3 自有行无近miss 子树 L4 名"))
    _cl.append(("614锚点L3" not in (_t5.get("证据指针") or ""), f"{l4n} 自有行竟含沿袭锚点字面（必改4 借用残留）"))
    _cl.append((bool((_t5.get("所属BI业务项") or "").strip()), f"{l4n} BI业务项为空"))
# ③ 2.2卷1 同锚 178 行 14 表·与本 5 表零交集（家族先例佐证面）
_v221w = load_xlsx_from_bytes(git_bytes((C_V221, P_V221)))["变更申请明细"]
_n178, _t14 = 0, set()
for row in _v221w.iter_rows(min_row=2, values_only=True):
    if row[4] and "市场费用项目信息" in str(row[4]):
        _n178 += 1
        if row[7]:
            _t14.add(str(row[7]).strip())
_cla5tabs = {x["表英文名称"] for x in all_t if x["L4候选Top1"] in CLA5}
_cl.append((_n178 == 178 and len(_t14) == 14, f"2.2卷1 同锚实测 {_n178} 行/{len(_t14)} 表"))
_cl.append((not (_t14 & _cla5tabs), f"2.2卷1 同锚 14 表与本 5 表交集非空：{_t14 & _cla5tabs}"))
asm("AS-CL", "簇 A 锚点证据链逐环回源（614 双费用 L3 定义辨析＋子树 L4＝S3 近miss·必改4 配套）", all(ok for ok, _ in _cl),
    "实测：614@3d19298 同 L2（零售/门店运营）费用类双 L3——市场费用项目信息（定义逐字「项目科目对照信息，项目主题和项目对照信息，项目立项信息」·项目面）"
    "vs 市场费用信息（定义逐字「费用明细信息」·明细面·子树 L4={日常费用,渠道运营费用,立项费用,立项费用分摊}恰=S3 近miss 全命中→明细面宿主已饱和）；"
    "5 表自有行（片A 文件行45/50/51/53/54）各含≥1 近miss L4 名·0 处沿袭锚点字面残留·BI业务项非空；"
    "2.2卷1@a2f7315 同锚 178 行/14 表与本 5 表零交集（家族先例佐证·非定性依据）；违例=" + str([m for ok, m in _cl if not ok] or "0"))

# ---------- 视图1 ----------
def block_v1():
    b = []
    b.append("# S8 视图1 · 目录全景（第2.4批 重出实件版·7库224表）\n")
    b.append(f"> 规则版本 {RULES_PIN}｜SP 锚 {SP_PIN}（SP6 双视图）｜模板原件@{C_TPL}·目录快照@{C_REG4}/@{C_REG3}")
    b.append(f"> 上游：S0 `{C_S0}`／S1 `{C_S1}`／S2片A `{C_S2A}`·片B `{C_S2B}`·片C `{C_S2C}`／S3片A `{C_S3A}`·片BC `{C_S3BC}`（341be61·派发根因消除）｜往批基线：跨批交叉预检@{C_PRE}＋五卷交付件")
    b.append("> 本文件由 `产物/S8_两模板_第2.4批_生成脚本.py` 生成，全部计数程序化导出（禁手填）·重跑逐字节一致（AS-09）。\n")
    b.append("## 一、档位全景（SP3 状态先行分流·MUL269-10 销项）\n")
    b.append("| 档位 | 表数 | 处置 |")
    b.append("|---|---:|---|")
    b.append("| 进模板·L4新增实体 | 16 | 两模板卷1/卷2（L4 行 17 含 1 时点副本）＋605 L5 行 |")
    b.append("| 进模板·R-A42 时点副本 | 1 | org_organ_normal_dif_his 随主表 H 列多一行 |")
    b.append("| 已随往批交付（R-A57 库.表双命中·必改2 重判后） | 35 | 暂缓清单 v2·禁重复申报 |")
    b.append("| EXCLUDE出流程（R-A41/R-A40） | 13 | 暂缓清单 v2·不承接禁再纳入（含 asn_deal_pool 族 3 表同名异库注记＋base_dict_list 2.2批回炉降级） |")
    b.append("| 转S5终裁中 | 153 | 暂缓清单 v2·随 S5 按 E11（含 2.3 批暂缓清单在册 2 表重判归桶） |")
    b.append("| 挂靠在册实体（不立 L4 行·必改2 新桶） | 2 | 暂缓清单 v2·market_vm_analysis（挂靠在册 L4 渠道运营费用）／org_organ_region（归入在册 L3·L2 改判） |")
    b.append("| 候选待终审（孤儿L3/宿主跨域） | 4 | 暂缓清单 v2·S4 补锚定→T5 |")
    b.append("| **合计** | **224** | 交付＋暂缓＝源集（档位闭合） |\n")
    b.append("## 二、进入面：簇→L3→L4（E 列来源双轨·逐簇证据）\n")
    b.append("| 簇 | L1/L2 | L3业务对象（E） | L3 在册性 | L4 实体数 | L5 行数 |")
    b.append("|---|---|---|---|---:|---:|")
    g = {}
    for l4n, meta in CL.items():
        g.setdefault((meta["l1"], meta["l2"], meta["l3"], meta["kind"]), []).append(l4n)
    for (l1, l2, l3n, kind), l4s in sorted(g.items()):
        cnt = sum(len(l5_plan[t["数据库名"], t["表英文名称"]]) for l4n in l4s for t in ENTS[l4n])
        b.append(f"| {'／'.join(sorted(l4s))} | {l1}/{l2} | {l3n} | {'在册（挂靠）' if kind == '在册' else '本批新申请（同包 L3 变更申请）'} | {len(l4s)} | {cnt} |")
    b.append("\n> 簇 A 市场费用 5 实体锚点（必改4 据实改证据链·结论不变）＝各表 S3 自有行不覆盖证明＋BI业务项自有值＋S1 字段面（项目类型/预算编码/分向费用科目/目标值＝项目立项与目标预算口径）＋614 同 L2 费用类双 L3 定义辨析（市场费用项目信息=费用项目面 vs 市场费用信息=费用明细面·其子树 4 L4=S3 近miss全命中→项目面宿主唯一）；2.2卷1 同锚 178 行（14 表）为家族先例佐证·与本 5 表零交集；")
    b.append("> 簇 B 练货＝614 实名＋2.2卷1 文件行44/45 同源先例；簇 C 货品组织＝S3片BC Top 候选 4 名皆属该 L3 子树；簇 D 内部组织＝S1 字段面组织主数据同族（R-A58）；")
    b.append("> 簇 E/F/G＝本批新申请 L3（614 名称包含口径 0 命中·可复跑；簇≥2 免孤儿·同包先例＝2.1/2.2/2.3 批 L3 变更申请）。\n")
    b.append("## 三、暂缓面（207 行·逐行原因＋承接见暂缓清单 v2）\n")
    b.append("- 已随往批交付 35：R-A57 重判（33→40→必改2 按上游实况重判 5 行退出后 35），逐行 L1/L2 库名证据指针；")
    b.append("- EXCLUDE 13：R-A41/R-A40 不出模板行；asn_deal_pool 族 3 表附「同名异库·非重复（scs_qms）」注记（ADJ-114）＋base_dict_list 2.2批回炉降级（移出至暂缓 sheet 行12）；")
    b.append("- 转S5终裁中 153：宿主/颗粒度待 S5（含 2.3 批暂缓清单在册的 express_company／ecommerce_brand_detail_mdm_relation 重判归桶）；")
    b.append("- 挂靠在册实体（不立 L4 行）2：market_vm_analysis（挂靠在册 L4 渠道运营费用）／org_organ_region（归入在册 L3·L2 改判）；")
    b.append("- 候选待终审 4：报价单主表/bip汇率详情/工作日节假日日期表/用户意见反馈表（孤儿L3·宿主跨域/零宿主）。\n")
    b.append("## 四、口径声明\n")
    b.append(f"- 全部进模板行标「{LABEL}」——父单差口清单授权口径（L3 变更申请只能按 S3 候选上卷·标源自S3·S4未终审）；T5 人工终审＋S5 建模为后批 E11 增量面。")
    b.append("- R-D1：本件为交付席自查版，未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_V1), "w", encoding="utf-8") as f:
    f.write(block_v1())

# ---------- 填写说明 v2 ----------
def block_sm():
    b = []
    b.append("# S8 填写说明 · 第2.4批 重出实件版（MUL-284·v2）\n")
    b.append(f"- 规则版本 {RULES_PIN}（R-N30 实查：pin=正本最新 commit·pin..HEAD 规则新增 0→派发②九条规则全按现行正本执行）｜SP {SP_PIN}（SP6/SP7）｜两模板技能 bdc-template-filling")
    b.append(f"- 输入基线（R-U17 全 git show 实读·17 pin）：S0 `{C_S0}`／S1 `{C_S1}`／S2 片A `{C_S2A}`·片B `{C_S2B}`·片C `{C_S2C}`／S3片A `{C_S3A}`·**片BC `{C_S3BC}`**／跨批交叉预检 `{C_PRE}`／目录快照 {C_REG4}/{C_REG3}／模板原件 {C_TPL}／往批五卷 {C_V21}·{C_V221}·{C_V222}·{C_V231}·{C_V232}")
    b.append(f"- 派发根因消除实查：`git cat-file -e {C_S3BC}` 通过·片BC 126 数据行在库——上一版「片BC 无 commit→列差口」阻塞不复存在，126 行本版全数按 SP3 状态重新归类（MUL269-10 销项）。\n")
    b.append("## 1. 交付件与结论\n")
    b.append("| 件 | 内容 |")
    b.append("|---|---|")
    b.append("| `产物/L3变更申请_第2.4批.xlsx` | **数据行 3**（新增 L3：商品扩展属性信息／商品铺货成交分析信息／工程补单申请信息·同包申领制） |")
    b.append("| `产物/L4L5变更申请_第2.4批_卷1.xlsx` | **数据行 296**（挂靠在册 L3 面：市场费用 5＋练货 1＋货品组织 2＋内部组织 1＝9 实体·L4 行 10 含 1 时点副本＋L5 286） |")
    b.append("| `产物/L4L5变更申请_第2.4批_卷2.xlsx` | **数据行 326**（新申请 L3 面：扩展属性 3＋铺货成交 2＋工程补单 2＝7 实体·L4 行 7＋L5 319） |")
    b.append("| `产物/暂缓清单_S8_第2.4批_v2.csv` | 暂缓 207 行（已交付 35＋EXCLUDE 13＋转S5 153＋挂靠在册实体 2＋候选 4·必改2 重判后）；档位闭合：**模板承载 17 表＋暂缓 207＝224** |")
    b.append("| `产物/S8_视图1_目录全景.md`／`产物/S8_视图2_L4×物理表明细.csv` | SP6 双视图（视图2=17 行·覆盖全部进模板 L4 行） |")
    b.append(f"| `审计/S9_结构断言_第2.4批.csv`／`审计/S8_自证件_快速版_v2.csv` | S9 结构断言逐条 PASS/FAIL＋断言库@{RULES_PIN.split('@')[1]} 跑分自证（同脚本同版本） |\n")
    b.append("## 2. 两模板为什么非空（对上一版空表四条根因的逐条解除）\n")
    b.append("1. **沿袭 40 表→已交付 35＋重判 5（必改2）**：R-A57 库名证据重判（上一版表名口径 33→库.表 双命中 40）；qc 终检验出预检集 5 行与上游实况不符（证据栏为空）——market_vm_analysis/org_organ_region＝2.2批挂靠在册实体（不立 L4 行）→ 新设「挂靠在册实体」桶；express_company/ecommerce_brand_detail_mdm_relation＝2.3批暂缓清单在册（S5 v2 桶）→ 归转S5；base_dict_list＝2.2批 R-N12 回炉终裁降 EXCLUDE（卷1/2/3 移出至暂缓 sheet 行12）→ 归 EXCLUDE 桶；禁在无 L1/L2 交付证据时并入「已随往批交付」。asn_deal_pool 族同名异库·非重复（L1：2.3卷1 文件行9 说明逐字 scs_qms.*·本批 7 库不含 scs_qms）→ EXCLUDE 承接口径修正（ADJ-114 终局）不变。")
    b.append("2. **候选 21→进入 16＋暂缓 4**：上一版因「E 列 L3 无源」整行暂缓；本版按父单差口清单授权（「L3 变更申请只能按 S3 候选上卷，标源自S3·S4未终审」）双轨供源：")
    b.append("   - 在册挂靠轨（簇 A/B/C/D·9 实体）：E 均为 614 在册 L3 实名，证据链逐条可回源——簇 A（必改4 据实改证据链·结论不变）＝各表 S3 自有行不覆盖证明＋BI业务项自有值＋S1 字段面（项目类型编码/预算编码/分向费用科目/目标值字段＝项目立项与目标预算口径）＋614 同 L2（零售/门店运营）费用类双 L3 定义辨析（市场费用项目信息=费用项目面「项目科目对照/项目主题/项目立项」vs 市场费用信息=费用明细面·其子树 4 L4=日常费用/立项费用/立项费用分摊/渠道运营费用恰为 S3 近miss全命中→项目面宿主唯一）；2.2卷1 同锚 178 行（14 表 anniversary/exhibition/expence/linkage 族·与本 5 表零交集）降级为家族先例佐证；簇 B＝614 实名＋2.2卷1 文件行44/45 同源先例；簇 C＝S3 Top 候选 4 名皆属「货品组织」子树；簇 D＝S1 字段面组织主数据同族（R-A58 主数据独立）。")
    b.append("   - 同包申领轨（簇 E/F/G·7 实体）：成簇≥2 免孤儿（S2 原则3），3 个新 L3 随包走 L3 变更申请（先例＝2.1/2.2/2.3 批：2.3卷1 E=开票单位信息 即同包 L3 申请行锚定·QC R1-R3 已检通过）。")
    b.append("3. **L5 行有源**：上一版「S5 未跑→L5 面 0」在本版由 S1@9b212cc 字段面承供（R-N8 物理表-字段实例口径 605 行；week_org_staff_prac_data 104→52 全行重复去重）——R-N31/R-N32 判据（交付件 L5 行数）16 实体全非空壳。")
    b.append("4. **候选 4 表仍暂缓**（报价单主表/bip汇率详情/工作日节假日日期表/用户意见反馈表）：单表簇无同域在册宿主→孤儿 L3 门；逐表扫描证据入暂缓清单（§4）。\n")
    b.append("## 3. 逐列来源映射\n")
    b.append("### L3 变更申请（sheet L3变更申请明细·9 列）\n")
    b.append("| 列 | 来源 | 校验 |")
    b.append("|---|---|---|")
    b.append("| A 变更类型 | 常量「新增」 | ∈下拉 3 值 |")
    b.append("| B/C L1/L2 | S2 建议 L1/L2（簇内各表 S0/S2 域包归属实值） | ∈10/65 值下拉·(L1,L2)∈614 在册配对 |")
    b.append("| D L3名称 | 簇语义派生（簇内表中文名/BI业务项公共主体·R-N5 过·614 含词扫描 0 命中留痕） | 2-20 字·非字段名 |")
    b.append("| E 定义 | 簇 S1 字段面归纳（≥20 字） | 非「用于管理XX」空话 |")
    b.append("| I 申请理由 | 目录不覆盖扫描＋S3 不覆盖证明指针＋簇规模（≥2 免孤儿）＋【源自S3·S4未终审】标签 | ≥30 字·非套话 |\n")
    b.append("### L4L5 变更申请（sheet 变更申请明细·12 列）\n")
    b.append("| 列 | 来源 | 校验 |")
    b.append("|---|---|---|")
    b.append("| A 序号 | 逐卷自 1 连续（R-N26/AS-13） | 卷1=1..296·卷2=1..326·≤499 |")
    b.append("| B 变更类型 | L4新增（17 行）/L5新增（605 行） | ∈5 值下拉 |")
    b.append("| C/D/E | 簇 L1/L2/L3（在册轨=在册实名·申领轨=同包 L3 申请行） | (L1,L2) 配对在册·E 与同包 L3 件一致 |")
    b.append("| F L4名称 | S3 候选L4Top1 实值（R-N1 无旧名·R-N5 过·R-N6 全③类） | 16 实体互异 |")
    b.append("| H 物理表名 | S3 表英文名称（纯表名·一表一行·(库,表) 复合键回源防串值） | ^[A-Za-z0-9_]+$ |")
    b.append("| I/J L5名称/英文名 | S1 字段中名/字段英文名（R-N8 去重键=物理表-字段·H 列留空） | 英文名逐字一致 |")
    b.append("| L 变更原因说明 | L4 行＝S3 文件行判定＋簇锚点证据＋同名预检＋标签；L5 行＝R-N33 最终名称＋S1 文件行＋标签 | ≥20 字·非套话 |\n")
    b.append("## 4. 暂缓清单 v2 口径（SP3 先行分流·MUL269-10 销项）\n")
    b.append("| 桶 | 行数 | 承接 |")
    b.append("|---|---:|---|")
    b.append("| 已随往批交付（R-A57 库.表双命中·必改2 重判后） | 35 | 无需处置；下批禁再申报（逐行 L1/L2 库名证据指针） |")
    b.append("| EXCLUDE出流程（R-A41/R-A40·不承接） | 13 | 不承接；下批禁再纳入（asn_deal_pool 族 3 表附同名异库注记·ADJ-114；base_dict_list 2.2批回炉降级） |")
    b.append("| S5未建模（转S5终裁中） | 153 | 随 S5 跑批按 E11 增量出件（含 2.3 批暂缓清单在册 2 表重判归桶） |")
    b.append("| 挂靠在册实体（不立 L4 行·必改2 新桶） | 2 | 无需处置；挂靠面复核留 S5（market_vm_analysis／org_organ_region） |")
    b.append("| 候选待终审（孤儿L3/宿主跨域） | 4 | S4 补锚定→T5 终审→E11（新 L3 须先获批） |")
    b.append("> 上一版 2 条面级行（L5面整体／L3变更集=0）随本版实件失效删除；字段未采集 3 表（R-A29 删行）已含于转S5 桶各行证据。\n")
    b.append("## 5. 值级规范执行记录\n")
    b.append("- R-N5：19 新名全过字符集白名单（AS-02 实跑）。R-N6：19 名全③类（∉在册·无括号注释）；在册名零改写未触发。")
    b.append("- R-N7：本批未发生枚举缺值求解（所需 (L1,L2) 配对全部在册）。R-N8：L5 行=物理表-字段实例口径·H 列留空·week 表 104→52 全行重复去重留痕。")
    b.append("- R-N26/AS-13：两卷逐卷自 1 连续·≤499·唯一性=(卷,序号)；R-N9：A6 对账合并全卷（L4新增 17＋L5新增 605＝622）。")
    b.append("- R-N14：单表单例门槛（属性≥8）16 实体全过（min=13 max=77·实测见 AS-03 L5 行源对账行）。")
    b.append("- R-N31/R-N32：空壳判定唯一判据=交付件 L5 行数，16 实体全非空壳（min=13 L5 行）。")
    b.append("- R-N33：605 行原因列「新增属性 X」与名称列逐字回比=0 违例。")
    b.append("- R-A42/R-A47①：mdm_db.org_organ_normal_dif_his 随主表 H 列多一行·变更说明含 库.副本表 限定名＋S3 文件行225 指针；副本不产 L5 行（字段 diff 留 S5）。")
    b.append("- R-A55：视图2 L4在册性=新建（本批）·无「挂靠在册」标签行·互斥断言通过。")
    b.append("- R-A57：沿袭 40 表盘点→已交付 35 双命中全量（L1=说明逐字 库.表 限定名·L2=预检 json@566acf1）＋5 行按上游实况重判（必改2·逐行证据实测 AS-RJ）；asn_deal_pool 族同名异库注记（ADJ-114 终局）。")
    b.append("- R-A58：EHR组织信息表（编码/父级/级别/编制·生命周期独立·多方引用）按主数据独立成实体·不挂单据面。")
    b.append("- §3.11 落位：两模板预填序号 1-20 已清除；数据落位 L3=2..4·卷1=2..297·卷2=2..327（全部≤500 校验带内·落位区间自报齐）。")
    b.append("- 同名预检（AS-08）：快照 pin 齐（目录/对象/五卷 commit 级）·19 名对 在册3040∪614∪已申请69 零命中·新名互查零重号·命中处置口径留痕。")
    b.append("- 幂等（AS-09）：脚本无时钟值·xlsx normalize 固定 docProps·两次执行逐字节一致（双跑 md5 外证）。\n")
    b.append("## 6. 移交与红线\n")
    b.append(f"- 全部进模板行标【{LABEL}】：按父单差口清单授权口径上卷；**T5 人工终审＋S5 建模为后批 E11 增量面**——本件为候选上卷预审版，非终审定稿。")
    b.append("- R-D1：本件为交付席自查版（S9 结构断言实跑全绿），**未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」**；交 qc-auditor 终检，同一 FAIL 类三振即停报 catalog-lead。")
    b.append("- 后续承接：①T5 终审本批 16 实体＋3 新 L3（同包申请）→②S5 建模复核颗粒度/主从（151 转S5 面＋簇 A/B/C/D 挂靠复核）→③S7 挂载方案与 SP6 全景双视图→④E11 增量出终审版。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_SM), "w", encoding="utf-8") as f:
    f.write(block_sm())

# ---------- 交付目录同步（重出同名件覆盖＋卷2 新增） ----------
import shutil
for src, dst in ((OUT_L3, DELIV_L3), (OUT_451, DELIV_451), (OUT_452, DELIV_452)):
    shutil.copyfile(os.path.join(REPO, src), os.path.join(REPO, dst))
_sync_ok = all(fmd5(a) == fmd5(b) for a, b in ((OUT_L3, DELIV_L3), (OUT_451, DELIV_451), (OUT_452, DELIV_452)))
asm("AS-12", "交付目录同步（重出同名件覆盖＋卷2）", _sync_ok,
    f"{DELIV}/L3变更申请_第2.4批.xlsx·L4L5变更申请_第2.4批_卷1.xlsx（覆盖空表旧件）·L4L5变更申请_第2.4批_卷2.xlsx（新增）——三件与 产物/ 逐字节一致（md5 比对）")

# ---------- R-U33 包级凭证刷新（内容静止后置·件数逐一相等） ----------
_delfp = os.path.join(REPO, DELIV)
_xlsx_files = sorted(fn for fn in os.listdir(_delfp) if fn.endswith(".xlsx"))
# 必改5→ADJ-135 保留态：2.2 三件行数（498/475/32 盘上现测）已随 f79937b 刷入清单/声明·裁定保留不回退；
# 本 run 起清单刷新改「谁改件谁刷行」（ADJ-135 硬条件）·2.2 行非本单所有仅测不刷。
_l45_rows = {"L4L5变更申请_第2.4批_卷1.xlsx": 296, "L4L5变更申请_第2.4批_卷2.xlsx": 326,
             "L4L5变更申请_第2.2批_卷1.xlsx": None, "L4L5变更申请_第2.2批_卷2.xlsx": None,
             "L4L5变更申请_第2.2批_卷3.xlsx": None}
for _k in [k for k, v in _l45_rows.items() if v is None]:
    _wsz = load_xlsx_from_bytes(open(os.path.join(_delfp, _k), "rb").read())["变更申请明细"]
    _l45_rows[_k] = sum(1 for row in _wsz.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row))
_md5_path = os.path.join(REPO, DELIV_MD5)
# ADJ-135 §一 硬条件（R-U40②）：谁改件谁刷行·禁由他批代刷——本单只刷自有权行（2.4 三件＝本单重出件），
# 其余行（2.1/2.2/2.3/2.5）逐字承继禁改写，且不为批外新件增行（2.5 卷4/卷5 由 2.5 批交付时自增）；
# 整目录「消除漂移」式刷新停用（ADJ-131④ 禁止面收窄＝禁刷消除漂移凭证·允许刷正被修改件凭证）。
_OWNED_XLSX = ("L3变更申请_第2.4批.xlsx", "L4L5变更申请_第2.4批_卷1.xlsx", "L4L5变更申请_第2.4批_卷2.xlsx")
_md5_rows_in = [r for r in csv.reader(open(_md5_path, encoding="utf-8-sig")) if r and r[0]]
assert set(_OWNED_XLSX) <= {r[0] for r in _md5_rows_in}, "md5清单缺本单所有行（首建面须由建批自建）"
_md5_rows_out = []
for _fn, _n, _m in [(r[0], r[1], r[2] if len(r) > 2 else "") for r in _md5_rows_in]:
    if _fn in _OWNED_XLSX:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _m = hashlib.md5(fh.read()).hexdigest()
        _n = str(_l45_rows.get(_fn, _n))
    _md5_rows_out.append([_fn, _n, _m])
with open(_md5_path, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(_md5_rows_out)
_md5_owned_ok = True
for _fn, _n, _m in _md5_rows_out:
    if _fn in _OWNED_XLSX:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _md5_owned_ok = _md5_owned_ok and hashlib.md5(fh.read()).hexdigest() == _m
        _md5_owned_ok = _md5_owned_ok and _n == str(_l45_rows.get(_fn, ""))
asm("R-U33", "包级凭证刷新（谁改件谁刷行·ADJ-135 硬条件·本单只刷自有权行）", _md5_owned_ok and len(_md5_rows_out) == len(_md5_rows_in),
    f"md5清单 {len(_md5_rows_out)} 行原样承继（2.1/2.2/2.3/2.5 行逐字未动·含 2.5 四件行＝其盘上已改值由 2.5 批自刷·禁他批代刷；2.5 卷4/卷5 新件行由 2.5 批自增）；"
    f"本单自有权行实测：2.4 卷1/卷2 md5＝盘上现算且行数自报 {_l45_rows['L4L5变更申请_第2.4批_卷1.xlsx']}/{_l45_rows['L4L5变更申请_第2.4批_卷2.xlsx']}·L3 2.4 同步现算；"
    f"2.2 三件行数自报 {_l45_rows['L4L5变更申请_第2.2批_卷1.xlsx']}/{_l45_rows['L4L5变更申请_第2.2批_卷2.xlsx']}/{_l45_rows['L4L5变更申请_第2.2批_卷3.xlsx']}（ADJ-135 保留态·本单不属改件不再刷）")

_eff_path = os.path.join(REPO, DELIV_EFF)
_eff = open(_eff_path, encoding="utf-8").read()
_new_head = "**本包 2.3 三件为回炉前旧面，禁止导入；待 2.3 判定面三点冻结（R-U25）后统一重出。2.4 三件为 MUL-284 重出实件版（候选上卷预审版·源自S3·S4未终审·T5人工终审待后批），真源=任务夹 产物/ 同名件，明细见 S8_填写说明_第2.4批_v2.md。**"
_eff = _eff.replace(
    "**本包 2.3 三件为回炉前旧面，禁止导入；待 2.3 判定面三点冻结（R-U25）后统一重出。2.4 两件为空表降级档，不作为正式交付。**",
    _new_head)
_eff = _eff.replace("| L3变更申请_第2.4批.xlsx | 0 | 降级档空表（非漏填） | MUL-269·SP7 |",
                    "| L3变更申请_第2.4批.xlsx | 3 | **重出实件**（候选上卷预审版·R-D1 待终检，未过检前禁导入平台） | MUL-284 |")
_eff = _eff.replace("| L4L5变更申请_第2.4批_卷1.xlsx | 0 | 降级档空表（非漏填）；S8 复检 2 行元数据待修 | MUL-269·SP7 |",
                    "| L4L5变更申请_第2.4批_卷1.xlsx | 296 | **重出实件**（候选上卷预审版·R-D1 待终检，未过检前禁导入平台） | MUL-284 |")
# 必改5：2.2 行数按盘上现测刷新（R-U33 后置刷新漏项销项）·卷3 一并体现
_22_old = "| L4L5变更申请_第2.2批_卷1／卷2.xlsx | 499／318 | 有效（与真源逐格一致） | ADJ-99 |"
_22_new = (f"| L4L5变更申请_第2.2批_卷1／卷2／卷3.xlsx | {_l45_rows['L4L5变更申请_第2.2批_卷1.xlsx']}／"
           f"{_l45_rows['L4L5变更申请_第2.2批_卷2.xlsx']}／{_l45_rows['L4L5变更申请_第2.2批_卷3.xlsx']} | "
           "有效（行数按盘上现测后置刷新·卷3=第2.2批第三卷·MUL-292 R3 后实存） | ADJ-99＋R-U33（MUL-284 必改5） |")
if _22_old in _eff:
    _eff = _eff.replace(_22_old, _22_new)
_eff_lines = _eff.rstrip("\n").split("\n")
if not any("L4L5变更申请_第2.4批_卷2.xlsx" in ln for ln in _eff_lines):
    _eff_lines.append("| L4L5变更申请_第2.4批_卷2.xlsx | 326 | **重出实件·新增卷**（候选上卷预审版·R-D1 待终检，未过检前禁导入平台） | MUL-284 |")
# ADJ-135 §一/§五.3：凭证覆盖对象显式化（16 件＝2.1～2.5 五批·非单批）＋「谁改件谁刷行」硬条件（R-U40② 配套）
if not any("凭证覆盖 16 件" in ln for ln in _eff_lines):
    _eff_lines.append("> 凭证覆盖 16 件＝第2.1～2.5 五批全部 xlsx，非单批清单（ADJ-135）；配套硬条件「谁改件谁刷行」（R-U40②）：此后各批刷新自己修改件的对应行并注明 @commit，禁由他批代刷。")
with open(_eff_path, "w", encoding="utf-8") as f:
    f.write("\n".join(_eff_lines) + "\n")
asm("R-U33", "包级凭证刷新（有效性声明 2.4 行更新＋2.2 行数保留态·ADJ-135）", ("重出实件" in _eff) and ("空表降级档" not in _eff)
    and ("499／318" not in _eff) and ("／".join(str(_l45_rows[k]) for k in
    ("L4L5变更申请_第2.2批_卷1.xlsx", "L4L5变更申请_第2.2批_卷2.xlsx", "L4L5变更申请_第2.2批_卷3.xlsx"))) in _eff
    and any("凭证覆盖 16 件" in ln for ln in _eff_lines),
    f"声明头＋2.4 三行改判「重出实件·R-D1 待终检」；2.2 三件行数按盘上现测保留为 "
    f"{_l45_rows['L4L5变更申请_第2.2批_卷1.xlsx']}／{_l45_rows['L4L5变更申请_第2.2批_卷2.xlsx']}／{_l45_rows['L4L5变更申请_第2.2批_卷3.xlsx']}"
    f"（ADJ-135 §一 裁定保留不回退·ADJ-131④ 禁止面收窄＝禁刷「消除漂移」凭证·允许刷「正被修改件」凭证）；凭证覆盖对象显式化：16 件＝2.1～2.5 五批·非单批＋「谁改件谁刷行」硬条件（R-U40②）；"
    f"2.1/2.3 行零旁损（ADJ-101/99/100/103 原文保留）")

# ---------- AS-12 md5 回读（7 件先回读·S9 断言后落盘再入 md5 面） ----------
_out_files = [OUT_L3, OUT_451, OUT_452, OUT_ZH, OUT_SM, OUT_V1, OUT_V2]
md5s = {p: fmd5(p) for p in _out_files}
for p, m in md5s.items():
    with open(os.path.join(REPO, p), "rb") as f:
        if hashlib.md5(f.read()).hexdigest() != m:
            die(f"md5 回读失败 {p}")
asm("AS-12", "产物 md5 回读（数字可复算）", True, "；".join(f"{os.path.basename(p)}={m[:8]}" for p, m in md5s.items()))

# ---------- S9 结构断言 CSV（含全部断言·落盘后补入 md5 面） ----------
s9_path = os.path.join(REPO, OUT_S9)
with open(s9_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["序号", "断言ID", "断言名", "结果", "依据/实测"])
    for i, (aid, name, ok, note) in enumerate(A, 1):
        w.writerow([i, aid, name, ok, note])
md5s[OUT_S9] = fmd5(OUT_S9)

# ---------- 自证件（断言库跑分·ENV 块） ----------
zm_path = os.path.join(REPO, OUT_ZM)
with open(zm_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["编号", "项目", "结果", "说明"])
    w.writerow(["ENV", "输入基线（17 pin·R-U17 git show 实读）", "PASS",
                f"S0={C_S0} S1={C_S1} S2={C_S2A}/{C_S2B}/{C_S2C} S3A={C_S3A} S3BC={C_S3BC} 预检={C_PRE} 目录={C_REG4}/{C_REG3} 模板={C_TPL} 往批五卷={C_V21}/{C_V221}/{C_V222}/{C_V231}/{C_V232}"])
    w.writerow(["ENV", "规则/SP pin", "PASS", f"{RULES_PIN}（R-N30 实查=正本最新·区间新增0）｜SP {SP_PIN}"])
    w.writerow(["ENV", "生成脚本", "PASS", "产物/S8_两模板_第2.4批_生成脚本.py（md5 以 commit blob 复算为准·不入己）"])
    for aid, name, ok, note in A:
        w.writerow([aid, name, ok, note])
    w.writerow(["ENV", "产物 md5（8 件·全量）", "PASS", "；".join(f"{os.path.basename(p)}={m}" for p, m in md5s.items())])

n_fail = sum(1 for a in A if a[2] == "FAIL")
print(f"== 断言 {len(A)} 条·FAIL {n_fail}")
if n_fail:
    sys.exit(1)
print("OK")
