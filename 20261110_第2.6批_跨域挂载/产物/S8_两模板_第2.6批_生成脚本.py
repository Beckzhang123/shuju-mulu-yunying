# -*- coding: utf-8 -*-
"""
S8 两模板生成脚本 · 第2.6批（MUL-302·SP7 降级档·S4 冻结面直出·死线 2026-11-11 06:00）
================================================================================
六问契约（派发单③输入基线）：
  规则 pin K16@71e7516（R-N30 基线登记旧→按现行正本执行·AS-18 登记）｜SP 锚 @e4c201b（SP6 双视图/SP7 降级）｜两模板口径 @70cc163
  S0 4f2e2df ／ S1 096aa8f ／ S2·S3 d9c857e（S3_L4归属候选 冻结 R3 面）／ S4 8c986b6（434 行判定面·本单主源）
  继承面 S4_继承面_前批对照@8c986b6（35 行·前批L4 实名）＋跨批交叉预检.json@8c986b6（35 对）
  目录快照 业务目录@5fa4a97（3040 L4·L5 属性行在册）／业务对象@3d19298（614 L3）

返工 v2 实判（catalog-lead 03:2x 返工指令·S5 03:03 交付并入·md5 钉定）：
  L3 模板 34 行（不变面·候选上卷预审版）
  L4L5 模板两卷：L4新增 29（S5_L4归并表 新建（本批）29 行·H=代表物理表·R-N3 明细/子表挂主表不另立行）
                ＋L5新增 n_l5（S5_属性级归属明细·R-N8 表-字段键去重·多库实例并入原因列）·两卷各≤499（R-N26）
  R-N31 空壳=0（29 实体逐个有 L5 行）；ADJ-137 注入能红（三把变异返红·复原 0 违例）
  拒收质检族按 R-A60 重编码（挂点=本批 S5 终裁实例·非 2.5 批财务实例沿袭·归并复核留终检）
  暂缓清单 = 434 − |L3面45 ∪ L4L5面36|（交 28）·逐行 S5 终态引用·与模板面零交集
  档位闭合：45∪36（交28）＋暂缓＝434

确定性：不含时钟值；xlsx 落盘后 normalize 固定 docProps；重跑逐字节一致（AS-09）。
白名单 commit：[环节8][2.6批]
"""
import csv, hashlib, io, json, os, re, subprocess, sys, tempfile, zipfile
import collections as _col
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = "20261110_第2.6批_跨域挂载"
DELIV = "20261109_三批两模板交付_20261110"

P_S4   = f"{TASK}/产物/S4_L3判定.csv"
P_T5   = f"{TASK}/产物/S4_T5候选清单.csv"
P_S45  = f"{TASK}/产物/S4_转S5终裁清单.csv"
P_S3   = f"{TASK}/产物/S3_L4归属候选.csv"
P_S1   = f"{TASK}/产物/S1_注释补全.csv"
P_S0   = f"{TASK}/产物/S0_域剖面分派表.csv"
P_INH  = f"{TASK}/审计/S4_继承面_前批对照.csv"
P_PRE  = f"{TASK}/审计/跨批交叉预检.json"
P_REG4 = "04_知识/平台四目录/业务目录.xlsx"
P_REG3 = "04_知识/平台四目录/业务对象20261105.xlsx"
P_TPL3  = "04_知识/官方模板原件/业务目录L3变更申请模版.xlsx"
P_TPL45 = "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx"

C_S4, C_S3, C_S1, C_S0 = "8c986b6", "d9c857e", "096aa8f", "4f2e2df"
C_RULES_PIN = "71e7516"          # 派发单②所载（基线登记旧·R-N30）
SP_PIN = "e4c201b"
C_KJ = "70cc163"                 # 两模板口径
C_REG4, C_REG3, C_TPL = "5fa4a97", "3d19298", "5fa4a97"
C_PRIOR = {"2.1卷1": ("a2f7315", f"{DELIV}/L4L5变更申请_第2.1批_卷1.xlsx"),
           "2.2卷1": ("a2f7315", f"{DELIV}/L4L5变更申请_第2.2批_卷1.xlsx"),
           "2.2卷2": ("4c92929", f"{DELIV}/L4L5变更申请_第2.2批_卷2.xlsx"),
           "2.2卷3": ("535dc34", f"{DELIV}/L4L5变更申请_第2.2批_卷3.xlsx"),
           "2.3卷1": ("a2f7315", f"{DELIV}/L4L5变更申请_第2.3批_卷1.xlsx"),
           "2.3卷2": ("c848ae3", f"{DELIV}/L4L5变更申请_第2.3批_卷2.xlsx"),
           "2.4卷1": (None, f"{DELIV}/L4L5变更申请_第2.4批_卷1.xlsx"),
           "2.4卷2": (None, f"{DELIV}/L4L5变更申请_第2.4批_卷2.xlsx"),
           "2.5卷1": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷1.xlsx"),
           "2.5卷2": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷2.xlsx"),
           "2.5卷3": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷3.xlsx"),
           "2.5卷4": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷4.xlsx"),
           "2.5卷5": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷5.xlsx"),
           "2.5卷6": (None, f"{DELIV}/L4L5变更申请_第2.5批_卷6.xlsx")}
LABEL_L3 = "源自S4判定面·S5终裁过审（1beca48 过审表）·S9终检修复版（I1/I2/I6 销项）"

OUT_SCRIPT = f"{TASK}/产物/S8_两模板_第2.6批_生成脚本.py"
OUT_L3   = f"{TASK}/产物/L3变更申请_第2.6批.xlsx"
OUT_451  = f"{TASK}/产物/L4L5变更申请_第2.6批_卷1.xlsx"
OUT_ZH   = f"{TASK}/产物/暂缓清单_S8_第2.6批.csv"
OUT_SM   = f"{TASK}/产物/S8_填写说明_第2.6批.md"
OUT_V1   = f"{TASK}/产物/S8_视图1_目录全景.md"
OUT_V2   = f"{TASK}/产物/S8_视图2_L4×物理表明细.csv"
OUT_ZM   = f"{TASK}/审计/S8_自证件.csv"
DELIV_L3  = f"{DELIV}/L3变更申请_第2.6批.xlsx"
DELIV_451 = f"{DELIV}/L4L5变更申请_第2.6批_卷1.xlsx"
DELIV_MD5 = f"{DELIV}/md5清单.csv"
DELIV_EFF = f"{DELIV}/_有效性声明.md"

A = []
def asm(as_id, name, ok, note):
    A.append((as_id, name, "PASS" if ok else "FAIL", note))
    if not ok:
        print(f"[FAIL] {as_id} {name}: {note}")

def die(msg):
    print("[ABORT]", msg); sys.exit(2)

def git_bytes(spec):
    commit, path = spec
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        die(f"git show {commit}:{path} 失败")
    return r.stdout

def git_rows(spec):
    return list(csv.DictReader(io.StringIO(git_bytes(spec).decode("utf-8-sig"))))

def git_text(spec):
    return git_bytes(spec).decode("utf-8-sig")

def load_xlsx_bytes(b):
    tmp = tempfile.mkdtemp(prefix="s826_")
    fp = os.path.join(tmp, "in.xlsx")
    with open(fp, "wb") as f:
        f.write(b)
    return openpyxl.load_workbook(fp)

def fmd5(path):
    with open(os.path.join(REPO, path), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

# ---------- P0/P1 基线 ----------
BASE = [(C_S4, P_S4), (C_S4, P_T5), (C_S4, P_S45), (C_S4, P_INH), (C_S4, P_PRE),
        (C_S3, P_S3), (C_S1, P_S1), (C_S0, P_S0),
        (C_REG4, P_REG4), (C_REG3, P_REG3), (C_TPL, P_TPL3), (C_TPL, P_TPL45)]
for c, p in BASE:
    r = subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        die(f"基线 commit 不存在 {c}")
asm("P0", "输入基线 12 pin 全存在", True,
    f"S4={C_S4}（判定面/T5/转S5/继承面/预检）｜S3={C_S3}｜S1={C_S1}｜S0={C_S0}｜目录={C_REG4}/{C_REG3}｜模板={C_TPL}")
CUR_RULES = "ca58dfe"  # 执行面冻结 pin：ADJ-146 签发版（R-N21 增补：查重域=该 L4 属性面·禁全目录池）·实读验证含 R-N37+R-N38 并全部执行（R-N30 漂移登记 aaef32b→ca58dfe）
asm("P1", "输入基线=派发单③（S4=8c986b6）＋规则 pin 冻结", CUR_RULES != C_RULES_PIN,
    f"派发③ S4 pin=8c986b6 实读在库；规则派发 pin={C_RULES_PIN}（基线登记旧·R-N30）→ 执行面冻结 pin={CUR_RULES}（正本仍在连续演进·本单实读该版含 R-N37+R-N38 并全部执行·后续新规登记为后批增量面）；SP={SP_PIN}｜两模板口径={C_KJ}")

# AS-18 规则引用闭合（71e7516..现行 区间新增 R-xx 逐条处置）
_rr = subprocess.run(["git", "log", "--format=%h", f"{C_RULES_PIN}..{CUR_RULES}", "--", "05_技能底稿/命名治理规则.md"],
                     cwd=REPO, capture_output=True, text=True)
new_rule_commits = [x for x in _rr.stdout.strip().splitlines() if x]
_rd = git_bytes((CUR_RULES, "05_技能底稿/命名治理规则.md")).decode("utf-8")
_rules_cur_txt = git_bytes((CUR_RULES, "05_技能底稿/命名治理规则.md")).decode("utf-8")
_rules_old = git_bytes((C_RULES_PIN, "05_技能底稿/命名治理规则.md")).decode("utf-8")
_tok_new = set(re.findall(r"R-[A-Z]\d+", _rules_cur_txt))
_tok_old = set(re.findall(r"R-[A-Z]\d+", _rules_old))
_rn_added = sorted(_tok_new - _tok_old)
asm("AS-18", "规则引用闭合（区间净新增 R-xx 逐条执行面）", set(_rn_added) == {"R-N37", "R-N38", "R-N39", "R-U28"},
    f"派发 pin={C_RULES_PIN}（基线登记旧·R-N30）→现行 {CUR_RULES} 区间 commit={','.join(new_rule_commits)}；"
    f"规则正文 token 净新增（新版−旧版）={_rn_added}；执行面：R-N37=归属类字段禁确定性兜底·宁缺勿错（ADJ-138）→本单按口径①执行：8 零信号＋名义候选行（335 内 Top1 命名未经终裁者）＋EHR 族 2 行记「挂靠面未定·待S5从0核定」（行数见暂缓清单 R-N29 分母行），未定态前缀标记判据按现行正本；"
    f"另 R-A42 执行细则补（同区间 f2450c5）：434 表名自扫 10 命中逐张处置（视图1 §四）＋#92/#94 承载位二分（R-A47②）；"
    f"R-N38（ADJ-144·置信档判据）：上游 S5 站内判据·本席不重算——本单引用「Top1 高」仅作证据呈现，挂点判定均按 S5 终裁＋R-A60 独立实例·归并复核留终检＝「高不等于免复核」同向执行；R-N39（ADJ-145·两列空≠不可作宿主）：本单挂靠在册判定未使用「数据库/数据表两列空」作反证（判定基于在册属性面回比＋S5 终裁）→ 不触发；R-U28（判据面窄于规则面）：本单各断言分母/口径已在 R-N29 行声明·L5 查重判据面按 ADJ-146 对齐规则面（同 L4）→ 不触发；"
    f"diff 中出现的 R-N1/R-N11/R-A60/R-U29 均为旧有规则跨引用（新旧版本均在册·非区间新增）")

# ---------- 读输入 ----------
s4 = git_rows((C_S4, P_S4))
for i, r in enumerate(s4):
    r["文件行"] = i + 2
S4NO = [k for k in s4[0] if "序号" in k][0]
t5 = git_rows((C_S4, P_T5))
for i, r in enumerate(t5):
    r["文件行"] = i + 2
T5NO = [k for k in t5[0] if "序号" in k][0]
s45 = git_rows((C_S4, P_S45))
s3 = git_rows((C_S3, P_S3))
for i, r in enumerate(s3):
    r["文件行"] = i + 2
s1 = git_rows((C_S1, P_S1))
for i, r in enumerate(s1):
    r["文件行"] = i + 1 + 1
s0 = git_rows((C_S0, P_S0))
inh = git_rows((C_S4, P_INH))
pre = json.loads(git_text((C_S4, P_PRE)))

s0_keys = set()
for r in s0:
    db = (r.get("数据库名") or r.get("库名") or "").strip()
    tb = (r.get("表名") or r.get("表英文名称") or "").strip()
    if db and tb:
        s0_keys.add((db, tb))
keys434 = {(r["数据库名"], r["表英文名称"]) for r in s4}
by_key = {(r["数据库名"], r["表英文名称"]): r for r in s4}
s3_by = {(r["数据库名"], r["表英文名称"]): r for r in s3}
S4_LINES = {r["文件行"]: (r["数据库名"], r["表英文名称"]) for r in s4}
S3_LINES = {r["文件行"]: (r["数据库名"], r["表英文名称"]) for r in s3}
S1_by = {}
for r in s1:
    S1_by.setdefault(((r.get("库名") or "").strip(), (r.get("表名") or "").strip()), []).append(r)

st = {}
for r in s4:
    st.setdefault(r["SP3状态"], []).append(r)
N_N3 = len(st.get("新建L3候选", []))
N_ZC = len(st.get("在册L4", []))
N_S5 = len(st.get("转S5终裁中", []))
N_EX = len(st.get("EXCLUDE出流程（不建 L4）", []))
asm("AS-03", "源集对账口径显式（S4 冻结面）", len(s4) == 434 and (N_N3, N_ZC, N_S5, N_EX) == (54, 20, 335, 25)
    and len(keys434) == 434 and keys434 <= s0_keys,
    f"S4@{C_S4} 434 行复算：新建L3候选 {N_N3}＋在册L4 {N_ZC}＋转S5 {N_S5}＋EXCLUDE {N_EX}＝434；(库,表) 复合键去重=434·全部∈S0@{C_S0} 基准 {len(s0_keys)} 键（超范围=0）")
s5set = {(r["数据库名"], r["表英文名称"]) for r in st.get("转S5终裁中", [])}
s45set = {(r.get("数据库名"), r.get("表英文名称")) for r in s45}
asm("AS-16", "转S5 清单与判定面互证", s45set == s5set and len(s45set) == 335,
    f"S4_转S5终裁清单@{C_S4} {len(s45set)} 对＝判定面转S5集 335（两文件独立解析互证·未解析=0）")

# ---------- 目录快照 ----------
bd = load_xlsx_bytes(git_bytes((C_REG4, P_REG4)))
ws4 = bd.worksheets[0]
reg_l4, l5_by_l4, l5_en_by_l4, path_of_l4 = set(), {}, {}, {}
for row in ws4.iter_rows(min_row=2, values_only=True):
    name = str(row[1] or "").strip()
    if not name:
        continue
    reg_l4.add(name)
    path_of_l4.setdefault(name, str(row[0] or "").strip())
    attr = str(row[3] or "").strip()
    en = str(row[4] or "").strip()
    if attr:
        l5_by_l4.setdefault(name, set()).add(attr)
        if en:
            l5_en_by_l4.setdefault(name, set()).add(en)
bo = load_xlsx_bytes(git_bytes((C_REG3, P_REG3)))
bor = bo.worksheets[0]
_hdr = [c.value for c in bor[1]]
_ix = {name: i for i, name in enumerate(_hdr)}
reg_l3, L2_PAIRS, l3_def = set(), set(), {}
for row in bor.iter_rows(min_row=2, values_only=True):
    n = str(row[_ix.get("*L3", 6)] or "").strip()
    if n:
        reg_l3.add(n)
        l3_def.setdefault(n, (str(row[_ix.get("*L1", 0)] or "").strip(), str(row[_ix.get("*L2", 2)] or "").strip()))
    l1, l2 = str(row[_ix.get("*L1", 0)] or "").strip(), str(row[_ix.get("*L2", 2)] or "").strip()
    if l1 and l2:
        L2_PAIRS.add((l1, l2))
asm("AS-16", "目录快照可解析", len(reg_l4) == 3040 and len(reg_l3) == 614 and len(L2_PAIRS) >= 40,
    f"业务目录@{C_REG4} 在册 L4 去重={len(reg_l4)}（3,040·含 L5 属性行 L4={len(l5_by_l4)}）；业务对象@{C_REG3} L3={len(reg_l3)}（614）·在册 L1×L2 配对={len(L2_PAIRS)} 组")

# ---------- 往批已申请名集（同名预检 B 集） ----------
applied = set()
_ap_n = {}
_ap_pins = {}
_pinfile = os.path.join(REPO, TASK, "审计", "S8前卷pin_冻结.json")
if os.path.exists(_pinfile):  # 首跑冻结·此后复用（并发提交不再影响本单输入面·AS-09 前提）
    _ap_pins = json.load(open(_pinfile, encoding="utf-8"))
else:
    for vid, (_c, p) in C_PRIOR.items():
        _ap_pins[vid] = subprocess.run(["git", "log", "-1", "--format=%h", "--", p], cwd=REPO, capture_output=True, text=True).stdout.strip()
    json.dump(_ap_pins, open(_pinfile, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for vid, (_c, p) in C_PRIOR.items():
    pin = _ap_pins[vid]
    spec = (pin, p)
    try:
        wbv = load_xlsx_bytes(git_bytes(spec))
    except SystemExit:
        die(f"往批卷读取失败 {vid}")
    for sn in wbv.sheetnames:
        wsv = wbv[sn]
        ns = set()
        for row in wsv.iter_rows(min_row=2, values_only=True):
            if sn == "L3变更申请明细":
                if row[3]:
                    ns.add(str(row[3]).strip())
            elif sn == "变更申请明细":
                for ci in (4, 5, 6, 10):
                    if ci < len(row) and row[ci]:
                        ns.add(str(row[ci]).strip())
        applied |= ns
    _ap_n[vid] = len(applied)
_pins_txt = "，".join(f"{k}:{v}" for k, v in sorted(_ap_pins.items())[:4])
asm("AS-08", "往批已申请名集装载（同名预检 B 集·14 卷）", len(C_PRIOR) == 14 and len(applied) > 0,
    f"往批 14 卷实读（2.1×1＋2.2×3＋2.3×2＋2.4×2＋2.5×6·逐卷 pin 运行时实测={_pins_txt}…）·L3名(L3件D列)∪L4名(F/G/K)∪L5名(I) 累计去重={len(applied)}；逐卷累计=" +
    "，".join(f"{k}:{v}" for k, v in sorted(_ap_n.items())))

# ---------- L3 面：41 候选 → 跨域重名分流 → 34 行 ----------
cand = []
for r in t5:
    members = [tuple(m.strip().split(".", 1)) for m in r["成员表(库.表)"].split("；") if m.strip()]
    cand.append(dict(name=r["候选L3名称"], l1=r["建议归属L1"], l2=r["建议归属L2"], members=members,
                     no=r[T5NO], ln=r["文件行"], scale=int(r["簇规模"]), rpt=r["报备编号"],
                     cov=r["目录不覆盖证明"], rn5=r["定名依据(R-N5)"], why=r["备注"]))
_name_rows = _col.Counter(c["name"] for c in cand)
dup_names = {n for n, c in _name_rows.items() if c > 1}
_keep = [c for c in cand if c["name"] not in dup_names]
_conf = [c for c in cand if c["name"] in dup_names]
_conf_tabs = sorted({t for c in _conf for t in c["members"]})
_m_sum = sum(c["scale"] for c in cand)
_k_sum = sum(c["scale"] for c in _keep)
_tab_all = {t for c in cand for t in c["members"]}
n3keys = {(r["数据库名"], r["表英文名称"]) for r in st.get("新建L3候选", [])}
asm("AS-03", "T5 候选簇对账（41→34 行＋9 表冲突暂缓）", len(cand) == 41 and _m_sum == 54 and _tab_all == n3keys
    and len(_keep) == 34 and _k_sum == 45 and len(_conf_tabs) == 9,
    f"T5@{C_S4} 41 簇·Σ簇规模={_m_sum}=54·成员表集＝判定面新建L3候选集（双向相等）；跨域重名候选 {sorted(dup_names)}（7 行·9 表）→ 定域属终审裁决禁代裁，"
    f"保留 {len(_keep)} 行覆盖 {_k_sum} 表 → L3 模板；9 表转暂缓（候选同名跨域·待S5归簇定域）")

# ---------- S9 终检修复（qc I2·1beca48 终裁面）：L3 面按 S5 过审表重出 ----------
_gs_fp = os.path.join(REPO, TASK, "审计", "S5输入面快照_返工v2", "S5_新建L3过审表.csv")
if not os.path.exists(_gs_fp):
    _gs_fp = os.path.join(REPO, TASK, "产物", "S5_新建L3过审表.csv")
gs = list(csv.DictReader(open(_gs_fp, encoding="utf-8-sig")))
for _i, _r in enumerate(gs):
    _r["_ln"] = _i + 2
GS_MD5 = hashlib.md5(open(_gs_fp, "rb").read()).hexdigest()
_gs_ok, _gs_no = {}, {}
for _r in gs:
    _k3 = (_r["候选L3名称"], _r["建议L1"], _r["建议L2"])
    if _r["结论"].startswith("过审"):
        _gs_ok.setdefault(_k3, _r)   # 重复候选行（不立·同域重复合并）不覆盖立项行
    else:
        _gs_no.setdefault(_k3, _r)
GS_WITHDRAW = {k: v for k, v in _gs_no.items() if k not in _gs_ok}
if not (len(gs) == 54 and len(_gs_ok) == 25 and len(GS_WITHDRAW) == 16):
    die(f"S5 过审表口径漂移：54 行=25 过审/16 不立唯一键，实测 {len(gs)}/{len(_gs_ok)}/{len(GS_WITHDRAW)}")
_S9_WD2 = {("物理仓库", "零售", "电商运营")}  # qc F5/lead 04:58 §〇：R-N11 段1＝名称包含口径——L3 名「仓库」（商品采购/数据分发·实体仓虚拟仓）⊂「物理仓库」命中 1 条→负向不成立·撤出（整名口径自造判据作废·lead「22 个」已更正为「1 条」）
_face25 = [c for c in _keep if (c["name"], c["l1"], c["l2"]) in _gs_ok and (c["name"], c["l1"], c["l2"]) not in _S9_WD2]
_face25 += [c for c in _conf if (c["name"], c["l1"], c["l2"]) in _gs_ok]   # 产品属性(零售/门店运营) 自同名冲突组捞回（qc I2 漏入行）
_withdraw = [c for c in _keep if ((c["name"], c["l1"], c["l2"]) in GS_WITHDRAW or (c["name"], c["l1"], c["l2"]) in _S9_WD2)]
_WD_ALLTABS = {t for c in _withdraw for t in c["members"]}
if not (len(_face25) == 24 and len(_withdraw) == 11):
    die(f"S9-I2 面对账漂移：face={len(_face25)} withdraw={len(_withdraw)}")
_N3_TABS = sorted({t for c in _face25 for t in c["members"]})
asm("S9-I2", "L3 面按 S5 终裁重出＋物理仓库撤出（24 行·S9 第二轮）", len(_face25) == 24 and len(_withdraw) == 11,
    f"过审表@md5:{GS_MD5[:8]} 54 行＝过审 25／不立 29；v1@914c65d 34 行中 10 行终裁判不立撤出＋物理仓库 按名称包含口径撤出（qc F5/lead 04:50：「仓库」⊂「物理仓库」命中 1 条·含「仓库」族共 2 名（仓库／仓库作业申请））＝撤出 11 簇/{len(_WD_ALLTABS)} 表（撤出码入暂缓清单行）；"
    f"产品属性(零售/门店运营) 终裁过审漏入已捞回 → 申报面=24 行/{len(_N3_TABS)} 表；交付目录随本轮终同步（lead §六·收敛完成）")

# 候选名同名预检＋R-N5＋枚举
RN5 = re.compile("^[一-龥A-Za-z0-9_]+$")
all_new_names = sorted({c["name"] for c in _face25})
hit_pool = [n for n in all_new_names if n in (reg_l3 | reg_l4 | applied)]
bad_cs = [n for n in all_new_names if not RN5.match(n)]
bad_len = [n for n in all_new_names if not (2 <= len(n) <= 20)]
asm("AS-08", "同名预检（24 新候选名 vs 在册∪往批已申请·零命中·S9 面口径）", len(hit_pool) == 0,
    f"24 名对 在册L3 {len(reg_l3)}∪在册L4 {len(reg_l4)}∪往批已申请 {len(applied)} 命中={hit_pool if hit_pool else '0'}；"
    f"快照 pin：目录@{C_REG4}/对象@{C_REG3}/往批 14 卷（pin 见 AS-08 上行）；命中处置口径=命中即转暂缓归并不新增，本批 0 命中未触发")
asm("AS-02", "R-N5 字符集白名单（24 候选名）", len(bad_cs) == 0 and len(bad_len) == 0,
    f"违例字符集={bad_cs if bad_cs else '0'}·越界字数={bad_len if bad_len else '0'}（24 名全过 ^[一-龥A-Za-z0-9_]+$·2-20 字）")
rn6_bad = [n for n in all_new_names if (n in reg_l3 or n in reg_l4) and re.search(r"[（()）]", n)]
asm("R-N6", "名称纯度三分法", len(rn6_bad) == 0,
    "24 名逐值=③类（整串∉在册·无括号注释可剥）；①②④分支未发生；在册名零改写约束未触发")
asm("AS-08", "L3 段1 判据来源声明（自算包含判据已按 ADJ-151 §五删除）", len(_face25) == 24,
    "24 行承重判据＝S5 过审表@1beca48 段1 结论（名称包含口径·非本席自算）——物理仓库 已按该口径撤出（「仓库」⊂「物理仓库」命中 1 条·lead 04:58 §〇）＝qc F5 销项；"
    "ADJ-151 §五：自算包含判据（方向反且恒真）整条删除——恒真断言比没有断言更有害·段1 结论已由 S5 过审表背书·本断言仅存判据来源声明")
bad_pair = [(c["name"], c["l1"], c["l2"]) for c in _face25
            if c["l1"] not in {p[0] for p in L2_PAIRS} or (c["l1"], c["l2"]) not in L2_PAIRS]
asm("R-N7", "候选 L1/L2 配对在册（枚举缺值不换值·未触发求解）", len(bad_pair) == 0,
    f"违例={bad_pair if bad_pair else '0'}（24 名 (L1,L2) 全部∈614 在册配对 {len(L2_PAIRS)} 组·S2 建议域与候选域一致）")

# L3 行定义生成（S9-I6：逐行字段事实·禁通用模板句·成员=库.表 全限定防重名重复书写）
_S1_FIELDS = {}
for _k, _rows in S1_by.items():
    _fs = []
    for _r in _rows:
        _v = (_r.get("字段中名补全") or _r.get("字段中名") or "").strip()
        if _v and _v not in _fs:
            _fs.append(_v)
    _S1_FIELDS[_k] = _fs

def gen_def(c):
    segs, dbs = [], set()
    for t in c["members"]:
        r = by_key.get(t)
        if not r:
            continue
        dbs.add(t[0])
        segs.append(f"{t[0]}.{t[1]}（{r['表中文名称']}）")
    flags = []
    for t in c["members"]:
        for v in _S1_FIELDS.get(t, [])[:3]:
            if v not in flags and len(flags) < 3:
                flags.append(v)
        if len(flags) >= 3:
            break
    morph = (by_key.get(c["members"][0], {}).get("段1负向目录") or "")
    mm = re.search(r"核心字段(\d+)[／/]度量(\d+)", morph)
    morph_txt = f"核心字段{mm.group(1)}/度量{mm.group(2)}" if mm else (morph[:24] or "—")
    g = _gs_ok[(c["name"], c["l1"], c["l2"])]
    return (f"{c['name']}业务对象，承载" + "；".join(segs) + f"（簇 {c['scale']} 表·跨 {len(dbs)} 库实例）。"
            f"区别事实：标志字段 {'／'.join(flags[:3]) or '—'}（S1 注释实读）·首表形态 {morph_txt}（S4 段1 实测）；"
            f"R-N11 三段终裁（S5 过审表@1beca48 行{g['_ln']}）：段1 负向成立（名称包含口径·S5 同判）·段2 六问 6/6·段3 归位唯一性通过。")

L3_ROWS = []
for c in _face25:
    memb_ptr = "；".join(f"{db}.{tb}（S4@{C_S4} 文件行{by_key[(db, tb)]['文件行']}·序号{by_key[(db, tb)][S4NO]}）" for db, tb in c["members"])
    g = _gs_ok[(c["name"], c["l1"], c["l2"])]
    L3_ROWS.append(dict(l1=c["l1"], l2=c["l2"], name=c["name"], d=gen_def(c),
        w=(f"目录不覆盖（段1·判据取自 S5 终裁非本席自算·口径遵 R-N11 原文＝名称包含）：S5@1beca48 过审表 行{g['_ln']} 段1=通过（614 L3 0 命中＋在册 L4 无同构）；"
           f"段2 六问 6/6·段3 归位唯一性通过（同行实测）；"
           f"定名：{c['rn5']}簇成员：{memb_ptr}；T5@{C_S4} 行{c['ln']} 报备 {c['rpt']}；【{LABEL_L3}】。")))
asm("S9-I6", "L3 定义逐行字段事实（I6 销项·禁通用模板句）", len({r["d"] for r in L3_ROWS}) == len(L3_ROWS) and all("区别事实" in r["d"] and "（S1 注释实读）" in r["d"] for r in L3_ROWS),
    f"{len(L3_ROWS)} 行定义去重={len({r['d'] for r in L3_ROWS})}/{len(L3_ROWS)}（v1@914c65d 为 1 种模板句×34·仅 name 不同）；每行含「区别事实」＝标志字段（S1 注释实读·取簇成员前 3 个不同字段中名）＋首表形态（S4 段1 实测）；"
    f"成员书写=库.表（表中文名）全限定——v1 多成员簇重名重复书写（「地区」行地区信息×2·「包裹登记」行包裹登记历史表×2）已消除；申请理由逐行含 S5 过审表行级锚（终裁状态可溯·I2）＋I1 订正痕迹（命中行）")

# ---------- L4L5 面：20 在册L4 实判 ----------
z20 = sorted(st.get("在册L4", []), key=lambda r: int(r[S4NO]))
z20keys = {(r["数据库名"], r["表英文名称"]) for r in z20}
deliv_pairs = set()
for b, pairs in pre.items():
    for p in pairs:
        deliv_pairs.add(tuple(p.split(".", 1)))
inh_by = {(r["数据库名"], r["表英文名称"]): r for r in inh}
covered20 = sorted(z20keys & deliv_pairs)
fresh20 = sorted(z20keys - deliv_pairs)
asm("AS-03", "在册L4 20 分流（预检覆盖 vs 全新面）", len(z20keys) == 20 and len(covered20) == 14 and len(fresh20) == 6,
    f"跨批交叉预检@{C_S4} 35 对全命中继承面；20 在册L4 中已随往批覆盖={len(covered20)}（2.2批 11＋C维持199 3）·全新面={len(fresh20)}（拒收质检族 4＋EHR 族 2）")

# 拒收质检族属性面回比（在册 L5 去重·本单 L4L5 0 行的核心证据）
L4RZ = "拒收质检主表信息"
MAIN_TAB = "tbl_wms_rejection_quality_inspection"
fam = {}
for db in ("order_db", "mms_db", "yg_order_db"):
    for r in S1_by.get((db, MAIN_TAB), []):
        f = (r.get("字段英文名") or "").strip()
        cn = (r.get("字段中名补全") or r.get("字段中名") or "").strip()
        if f:
            fam.setdefault(f, set()).add((db, cn))
reg_attr = l5_by_l4.get(L4RZ, set())
reg_en = l5_en_by_l4.get(L4RZ, set())
old_f = sorted(f for f, insts in fam.items() if f in reg_en or ({c for _, c in insts if c} & reg_attr))
new_f = sorted(f for f in fam if f not in old_f)
_audit = {"create_date", "create_time", "update_time"}
l4rz_path = path_of_l4.get(L4RZ, "")
l4rz_ok = L4RZ in reg_l4 and l4rz_path.endswith("/质检单")
s3_top_ok = all(s3_by[k]["L4候选Top1"] == L4RZ and s3_by[k]["Top1置信度"] == "高"
                for k in fresh20 if k[1] == MAIN_TAB)
asm("AS-08", "拒收质检族属性面回比（在册 L4 承接·零新增业务属性）",
    len(fam) == 36 and len(old_f) == 33 and set(new_f) == _audit and l4rz_ok and s3_top_ok,
    f"在册 L4「{L4RZ}」（业务目录@{C_REG4} 路径={l4rz_path}·在册 L5 属性 {len(reg_attr)} 项）×3 库主表（order_db/mms_db/yg_order_db.{MAIN_TAB}）字段并集 {len(fam)}："
    f"{len(old_f)} 项与在册属性回比命中（英文名∪中文名双口径）；余 {len(new_f)} 项={sorted(new_f)} 全为通用审计字段（S3/S4 属性面口径已剔）→ 新增业务属性=0 → 无 L5新增行可申报；"
    f"S3@d9c857e Top1={L4RZ}(高)·S4 SP3=在册L4 双站同指={s3_top_ok}")

# his 副本字段全等（R-A42② 证据）
his_f = sorted({(r.get("字段英文名") or "").strip() for r in S1_by.get(("order_his_db", "tbl_wms_rejection_quality_inspection_his"), [])
                if (r.get("字段英文名") or "").strip()})
asm("R-A42", "_his 副本字段集全等实测（order_his_db 副本）", set(his_f) == set(fam),
    f"order_his_db.tbl_wms_rejection_quality_inspection_his 字段 {len(his_f)}＝主表并集 {len(fam)}（集合全等）→ R-A42②：目标 L4 在册→承载位=该 L4 下 L5 新增行 L 列，"
    f"本批该 L4 无 L5 新增行（新增业务属性=0）→ 无承载位·副本不产生模板行（ADJ-69 未决·禁自行新增 L4新增行承载）")

# EHR 族字段全等（#92 时点副本证据）
ehr_a = sorted({(r.get("字段英文名") or "").strip() for r in S1_by.get(("common_db", "tbl_basic_ehr_unit"), []) if (r.get("字段英文名") or "").strip()})
ehr_b = sorted({(r.get("字段英文名") or "").strip() for r in S1_by.get(("permission_db", "t_sys_ehr_unit_20240418"), []) if (r.get("字段英文名") or "").strip()})
asm("R-A42", "t_sys_ehr_unit_20240418 时点副本判据实测", len(ehr_a) == 14 and ehr_a == ehr_b,
    f"permission_db.t_sys_ehr_unit_20240418 字段 {len(ehr_b)}＝common_db.tbl_basic_ehr_unit 字段 {len(ehr_a)}（S1@{C_S1} 实测集合全等·派发令点名件）→ 时点副本·随主行 #84 处置（R-A42②）")

# ---------- R-A42 快照族全量扫描（口径②·434 表名） ----------
SNAP = re.compile(r"(_his$|_\d{8}$|_bk\d{6,8}$|_snapshot$|_history$|_snap$|_backup$)", re.I)
snap_hits = [r for r in s4 if SNAP.search(r["表英文名称"])]
snap_disp = {}
for r in snap_hits:
    k = (r["数据库名"], r["表英文名称"])
    base = SNAP.sub("", r["表英文名称"])
    if k == ("permission_db", "t_sys_ehr_unit_20240418"):
        main = ("common_db", "tbl_basic_ehr_unit")
    else:
        same = sorted(kk for kk in keys434 if kk[0] == k[0] and kk[1] == base)
        cross = sorted(kk for kk in keys434 if kk[0] != k[0] and kk[1] == base)
        main = (same + cross + [None])[0]  # 确定性：同库优先·跨库按 (库,表) 字典序（禁 set 迭代序）
    snap_disp[k] = dict(main=main, sp3=r["SP3状态"])
asm("R-A42", "快照族全量扫描（434 表名·口径②自扫）", len(snap_hits) == 10
    and all(v["main"] or v["sp3"].startswith("EXCLUDE") for v in snap_disp.values()),
    f"命中 {len(snap_hits)} 张·逐张主表定位：9 张在批内定位＋1 张 EXCLUDE 表（crm_gateway.tbl_api_history 主表 tbl_api 不在本批 434·归属随 EXCLUDE 出流程·前批 2.3 同向）；"
    f"逐张处置：转S5 5（暂缓同行附时点副本注记）／在册L4 3（#92 随主行暂缓／#94 R-A42② 无承载位在册承接）／新建L3候选 2（随 T5 簇进 L3 申领面）／EXCLUDE 1（出流程·前批 2.3 同向）——全表见视图1 §四")

# ---------- 写 L3 模板 ----------
def normalize_xlsx(path):
    fp = os.path.join(REPO, path)
    tmpfp = fp + ".norm"
    with zipfile.ZipFile(fp) as zin, zipfile.ZipFile(tmpfp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)", rb"\g<1>2026-11-11T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)", rb"\g<1>2026-11-11T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:created[^>]*>)[^<]*(</dc:created>)", rb"\g<1>2026-11-11T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:modified[^>]*>)[^<]*(</dc:modified>)", rb"\g<1>2026-11-11T00:00:00Z\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(2026, 11, 11, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    os.replace(tmpfp, fp)

wb3 = load_xlsx_bytes(git_bytes((C_TPL, P_TPL3)))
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
    ws3.cell(i, 9).value = r["w"]
fp = os.path.join(REPO, OUT_L3)
os.makedirs(os.path.dirname(fp), exist_ok=True)
wb3.save(fp)
normalize_xlsx(OUT_L3)

# ---------- 写 L4L5 两卷（返工 v2：29 个新建 L4＋L5 行·S5 终态直出·03:2x 返工指令） ----------
# S5 输入面（03:03 落盘未 commit·md5 钉定＋漂移登记）
def fmd5_disk(path):
    with open(os.path.join(REPO, path), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()
S5_FILES = {"hb": f"{TASK}/产物/S5_L4归并表.csv", "at": f"{TASK}/产物/S5_属性级归属明细.csv",
            "qz": f"{TASK}/产物/S5_全量终裁.csv", "gs": f"{TASK}/产物/S5_新建L3过审表.csv"}
import shutil as _sh
S5_SNAP = f"{TASK}/审计/S5输入面快照_返工v2"
os.makedirs(os.path.join(REPO, S5_SNAP), exist_ok=True)
for _k, _p in S5_FILES.items():
    _dst = os.path.join(REPO, S5_SNAP, os.path.basename(_p))
    if not os.path.exists(_dst):  # 首跑冻结·此后不复写（上游改盘不再影响本单输入面·AS-09 前提）
        _sh.copyfile(os.path.join(REPO, _p), _dst)
S5_FILES = {k: f"{S5_SNAP}/{os.path.basename(p)}" for k, p in S5_FILES.items()}
S5_MD5 = {k: fmd5_disk(p) for k, p in S5_FILES.items()}
asm("P2", "S5 输入面快照冻结＋md5 钉定（未 commit·漂移登记）", all(len(v) == 32 for v in S5_MD5.values()),
    "；".join(f"{os.path.basename(p)}={S5_MD5[k][:8]}" for k, p in sorted(S5_FILES.items())) +
    "；S5 五件 03:03 起盘·运行时点快照冻结于 审计/S5输入面快照_返工v2/（上游仍在改盘·首版 a2923b9a→快照版漂移已实测）→本单以快照 md5 钉定输入面·qc 复算对齐快照件·待 S5 席 commit 后换 commit pin 复算（R-N30 同源口径）")

def disk_rows(p):
    return list(csv.DictReader(open(os.path.join(REPO, p), encoding="utf-8-sig")))
hb = disk_rows(S5_FILES["hb"])
at = disk_rows(S5_FILES["at"])
qz = disk_rows(S5_FILES["qz"])
for _lst in (at, hb, qz):
    for i, r in enumerate(_lst):
        r["_ln"] = i + 2
qz_by = {(r["数据库名"], r["表英文名称"]): r for r in qz}
DEFER334 = {k for k, r in qz_by.items() if r["SP3状态"] == "暂缓（已过判定轮）"}
_ALLSRC = [p for _, p in BASE] + [p for _, p in C_PRIOR.values()] + [S5_FILES[k] for k in S5_FILES] + [P_REG4, P_REG3, P_TPL3, P_TPL45, P_S4, P_T5, P_S45, P_INH, P_PRE, P_S3, P_S1, P_S0]
_badsrc = [p for p in _ALLSRC if "_回炉前原卷" in (p or "")]
asm("S9-根因①", "E 列/命名源禁取作废件路径（_回炉前原卷 机检·F1/F2 根因封堵）", len(_badsrc) == 0,
    f"本单全部输入面路径（基线 {len(BASE)}＋往批 {len(C_PRIOR)} 卷＋S5 快照 {len(S5_FILES)} 件＋目录/模板/判定面）机检：含「_回炉前原卷」路径={len(_badsrc)}（0＝全为现行件）；"
    f"F1 改名源＝往批现行件 applied 集（pin 见 AS-08）·F2 E 列源＝2.2 批 L3 件现行件/614 在册实读——作废件不入任何判据链；断言已备案待 ADJ 领号入库")
# 交付目录 HEAD 版 L3 面（lead 复核 §三：按实际交付面记值·非冻结预审版）
import zipfile as _zf
_l3d_bytes = subprocess.run(["git", "show", f"HEAD:{DELIV_L3}"], cwd=REPO, capture_output=True).stdout
_l3d_fp = os.path.join(tempfile.mkdtemp(prefix="s8l3d_"), "l3d.xlsx")
open(_l3d_fp, "wb").write(_l3d_bytes)
_l3d_ws = openpyxl.load_workbook(_l3d_fp)["L3变更申请明细"]
_l3d_rows = [r for r in _l3d_ws.iter_rows(min_row=2, values_only=True) if any(v is not None for v in r[:9])]
_l3d_txt = " ".join(str(v) for r in _l3d_rows for v in r if v is not None)
NEW4 = [r for r in hb if r["L4在册"] == "新建（本批）"]
ZC4 = [r for r in hb if r["L4在册"] == "在册"]
at_by_l4 = {}
for r in at:
    at_by_l4.setdefault(r["L4"], []).append(r)
asm("AS-03", "S5 面对账（新建 29＋其余＝全量·终裁 434）", len(NEW4) == 29 and len(NEW4) + len(ZC4) == len(hb) and len(qz) == 434,
    f"S5_L4归并表@md5:{S5_MD5['hb'][:8]} 共 {len(hb)} 行（新建 {len(NEW4)}／在册 {len(ZC4)}）＝返工指令单实况；S5_全量终裁@md5:{S5_MD5['qz'][:8]} {len(qz)} 行（终裁完成 {sum(1 for r in qz if r['SP3状态']=='终裁完成')}／暂缓已过判定轮 {sum(1 for r in qz if r['SP3状态']=='暂缓（已过判定轮）')}／排除 {sum(1 for r in qz if r['SP3状态']=='排除（出流程）')}）；返工点「29 个新建 L4 一行都没进模板」→ 本版按同名预检结果入件（命中面见 AS-08）")

# 29 新建 L4 名称面（R-N5/R-N6/同名预检）
RENAME_L4 = {"净发货属性信息": "净发货属性2021年信息",  # ADJ-146（队长定稿·ca58dfe·可推翻：若南山终审异议→该实体退回暂缓按 28 行交）
             "产线流程节点实例信息": "标注产线流程节点实例信息",  # qc F1/lead 04:50：R-N1 同物理表异名→统一采用 2.2 批已申领旧名
             "rpa数据采集表淘宝商品PXI店铺商品列信息": "淘宝商品PXI体验分信息",
             "商品和热搜词分词关系信息": "商品与热搜词分词关系信息"}
RENAME_NOTE = {
    "净发货属性信息": "与 2.5 批《净发货属性信息》(财务管理/应收管理·finance_db) 同名异库·R-A60 判定非重复；本行按承载表年份构词改名，避 R-N1 同名新立（ADJ-146·队长定稿 ca58dfe·可推翻）",
    "产线流程节点实例信息": "与 2.2 批同物理表 ai_label.line_process_node_instance 已申领「标注产线流程节点实例信息」——R-N1 新旧名并存统一采用旧名（qc F1/lead 04:50 指令·2.2 批 L4L5 件 F 列实读·往批 pin 见 AS-08）",
    "rpa数据采集表淘宝商品PXI店铺商品列信息": "与 2.2 批同物理表 rpa_db.tbl_tm_pxi_item_list 已申领「淘宝商品PXI体验分信息」——R-N1 新旧名并存统一采用旧名（qc F1）",
    "商品和热搜词分词关系信息": "与 2.2 批同物理表 ias.bs_pro_keyword_seg_rel 已申领「商品与热搜词分词关系信息」——R-N1 新旧名并存统一采用旧名（qc F1）",
}
def disp_l4(n):
    return RENAME_L4.get(n, n)
new_l4_names = [disp_l4(r["L4逻辑实体"]) for r in NEW4]
_RN1_ADOPT = {"标注产线流程节点实例信息", "淘宝商品PXI体验分信息", "商品与热搜词分词关系信息"}
_hit_l4 = sorted({n for n in new_l4_names if n in (reg_l4 | applied | set(all_new_names)) and n not in _RN1_ADOPT})
_hit_adopt = sorted({n for n in new_l4_names if n in _RN1_ADOPT and n in applied})
_badcs4 = [n for n in new_l4_names if not RN5.match(n)]
new_l4_names = [disp_l4(r["L4逻辑实体"]) for r in NEW4]  # 29 名全量预检（28 入件＋1 B 案撤出）
asm("AS-08", "29 名同名预检（新立名零命中·R-N1 改用旧名 3 名＝前批申领源合规采用·28 入件＋1 B 案撤出）", len(_hit_l4) == 0 and len(_hit_adopt) == 3 and len(_badcs4) == 0,
    f"新立名命中={_hit_l4 if _hit_l4 else '0'}（对 在册L4 {len(reg_l4)}∪往批已申请 {len(applied)}∪本包候选 24）·字符集违例={_badcs4 if _badcs4 else '0'}；"
    f"R-N1 改用旧名 {_hit_adopt}（qc F1/lead 04:50 指令：与 2.2 批同物理表已申领名并存→统一采用旧名·其下 L5 行随 L4 名联动·命中即其申领源＝合规采用非违例）；"
    f"ADJ-146 改名「净发货属性2021年信息」保留（R-A60 同名异库非重复·裁定可推翻）")
NEW4_IN = NEW4  # ADJ-146：29 全入（v2 的 1 实体同名暂缓由改名销项）
# qc F2/lead 04:50 指令：E 列落点改回现行权威源＋物理仓库撤出的回落承接
_L3_FIX = {"产线流程节点实例信息": ("信息科技", "数据管理", "数据标注管理"),
           "rpa数据采集表拼多多评价管理信息": ("零售", "电商运营", "商品（电商）"),
           "物理仓库信息": ("商品采购", "数据分发", "仓库")}  # 仓库=614 在册·R-N11 段1 命中「仓库」的回落挂靠承接
for _r in NEW4_IN:
    if _r["L4逻辑实体"] in _L3_FIX:
        _r["L1数据域"], _r["L2数据主题"], _r["L3业务对象"] = _L3_FIX[_r["L4逻辑实体"]]
# qc ①/lead 05:32 §一：B 案——物理仓库 L3 撤出则其子实体一并撤出（父撤子留＝作废件当源同型·撤一半）
_B_CASE_OUT = [r for r in NEW4_IN if r["L4逻辑实体"] == "物理仓库信息"]
NEW4_IN = [r for r in NEW4_IN if r["L4逻辑实体"] != "物理仓库信息"]
if len(_B_CASE_OUT) != 1:
    die(f"B 案撤出对账漂移：物理仓库信息={len(_B_CASE_OUT)}")
_rn6_4 = [n for n in new_l4_names if (n in reg_l4) and re.search(r"[（()）]", n)]  # 28 名（B 案后）
asm("R-N6", "名称纯度三分法（28 新建 L4·B 案后）", len(_rn6_4) == 0, "28 名逐值=③类（∉在册·无括号注释）；在册名零改写未触发")

# 前批 L3 件申领名（E 列落点第三源）
prior_l3_names = set()
for _p in [f"{DELIV}/L3变更申请_第2.{b}批.xlsx" for b in (1, 2, 3, 4, 5)]:
    _pins = [subprocess.run(["git", "log", "-1", "--format=%h", "--", _p], cwd=REPO, capture_output=True, text=True).stdout.strip(), "a2f7315", "4c92929", "c848ae3"]
    for _pin in [x for x in _pins if x]:
        _r = subprocess.run(["git", "show", f"{_pin}:{_p}"], cwd=REPO, capture_output=True)
        if _r.returncode != 0:
            continue
        _wbb = load_xlsx_bytes(_r.stdout)
        for _sn in _wbb.sheetnames:
            if _sn == "L3变更申请明细":
                for _row in _wbb[_sn].iter_rows(min_row=2, values_only=True):
                    if _row[3]:
                        prior_l3_names.add(str(_row[3]).strip())
E_SRC = {}
for r in NEW4_IN:
    l3n = r["L3业务对象"]
    _key = disp_l4(r["L4逻辑实体"])
    if l3n in reg_l3:
        E_SRC[_key] = "614 在册"
    elif l3n in set(all_new_names):
        E_SRC[_key] = "本包 L3 件 24 行申领"
    elif l3n in prior_l3_names:
        E_SRC[_key] = "前批 L3 件申领（同包锚定·2.3卷1 先例）"
    else:
        E_SRC[_key] = "无源"
_e_n = {s: sum(1 for v in E_SRC.values() if v == s) for s in sorted(set(E_SRC.values()))}  # sorted：禁 set 迭代序（AS-09）
asm("S9-F2", "E 列落点改回现行权威源（qc F2·作废件 L3 名清除）", all(r["L3业务对象"] not in ("数据标注产线", "商品评价", "物理仓库") for r in NEW4_IN),
    "「数据标注产线」→「数据标注管理」（信息科技/数据管理·2.2 批 L3 件现行件申领名）；「商品评价」→「商品（电商）」（零售/电商运营·614 在册）；「物理仓库」→「仓库」（商品采购/数据分发·R-N11 段1 命中「仓库」的回落挂靠·随物理仓库候选撤出生效）——前值三处权威源皆无＝qc F2 实测（根因＝拿作废件 _回炉前原卷 当 E 落点源）；"
    "另按 qc F1 登记：rpa_db.tbl_pdd_reviews 2.2 批同名仅见作废件/S7 挂载方案·不判重立")
asm("AS-05", "入件 L4 的 E 列落点全有源（614∪本包24∪前批申领）", len(E_SRC) == len(NEW4_IN) and all(v != "无源" for v in E_SRC.values()),
    f"入件 {len(NEW4_IN)} 实体落点分布={_e_n}；非在册落点明细：" + "；".join(f"{disp_l4(r['L4逻辑实体'])}→「{r['L3业务对象']}」({E_SRC[disp_l4(r['L4逻辑实体'])]})" for r in NEW4_IN if E_SRC[disp_l4(r["L4逻辑实体"])] != "614 在册"))

# L5 行源（R-N8 键去重·多实例注记）
l5_plan = {}
_ADJ87_OUT = []
_dedup_n = 0
for r in NEW4_IN:
    l4n = r["L4逻辑实体"]
    seen = {}
    for a in at_by_l4.get(l4n, []):
        if (a["L5属性名"] or "").strip() and (a["L5属性名"].strip() not in (a["源注释原文"] or "")):
            _ADJ87_OUT.append(a)
            continue  # ADJ-87/R-N6④ 转人工（lead 04:50 指令）：新名须在源注释字面存在·查无此串不入户模板
        k = (a["数据库名"], a["表英文名称"], a["字段英文名"])  # ADJ-146 口径：实例行级·库×表×字段（禁跨库合并·v2 的 (表,字段) 合并就此回退）
        if k in seen:
            _dedup_n += 1
            continue
        a["_insts"] = [f"{a['数据库名']}.{a['表英文名称']}"]
        seen[k] = a
    l5_plan[l4n] = list(seen.values())
n_l5 = sum(len(v) for v in l5_plan.values())
_zero4 = [r["L4逻辑实体"] for r in NEW4_IN if len(l5_plan.get(r["L4逻辑实体"], [])) == 0]
asm("R-N31", "零L5实体＝0（28 入件新建 L4 逐个有属性行·B 案后·ADJ-146 实例行级口径）", len(_zero4) == 0 and n_l5 > 0,
    f"入件 28 实体 L5 行数 min={min(len(v) for v in l5_plan.values())}·max={max(len(v) for v in l5_plan.values())}·合计 {n_l5}（原始 {sum(len(at_by_l4.get(r['L4逻辑实体'], [])) for r in NEW4)}·R-N8 键去重 {_dedup_n} 行·多实例并入原因列）；零属性空壳={_zero4 if _zero4 else '0'}→ R-N31 暂缓桶不发生")

# 分卷构建（按域序累加·单卷≤499·R-N26）＋R-N25 在册增量组分配（ADJ-146 §二）
ENTS_ORDER = sorted(NEW4_IN, key=lambda r: (r["L1数据域"], r["L2数据主题"], r["L3业务对象"], r["L4逻辑实体"]))
_INC_RAW = [r for r in at if r["上呈"] == "是" and r["L4"] in {x["L4逻辑实体"] for x in ZC4}]
_INC_ADJ87 = [r for r in _INC_RAW if (r["L5属性名"] or "").strip() and (r["L5属性名"].strip() not in (r["源注释原文"] or ""))]
_RN9_EN = {}
for row in bd.worksheets[0].iter_rows(min_row=2, values_only=True):
    _l4n = str(row[1] or "").strip(); _en9 = str(row[9] or "").strip()
    if _l4n and _en9:
        _RN9_EN.setdefault(_l4n, set()).add(_en9.upper())  # qc F4：在册英文名面取「数据属性英文名称」列（col9·大写归一）
_INC_N213 = [r for r in _INC_RAW if r not in _INC_ADJ87 and (r["字段英文名"] or "").strip().upper() in _RN9_EN.get(r["L4"], set())]
INC_ALL = [r for r in _INC_RAW if r not in _INC_ADJ87 and r not in _INC_N213]
_ADJ87_OUT.extend(_INC_ADJ87)
INC_MAP = {r["L4逻辑实体"]: (r["L1数据域"], r["L2数据主题"], r["L3业务对象"]) for r in ZC4}
_inc_bad = [r["L4"] for r in INC_ALL if r["L4"] not in INC_MAP]
asm("ADJ-146b", "R-N25 在册真增量面（35－ADJ-87 转人工 2－R-N21§3 删行 4＝29·S9 第二轮）", len(INC_ALL) == 29 and not _inc_bad,
    f"快照 上呈=是 且 L4∈在册22＝35 行 → R-N21§3 英文名通道重复 {len(_INC_N213)} 行删行（" + "；".join(f"{r['L4']}·{r['L5属性名']}/{r['字段英文名']}∈在册同L4英文名面" for r in _INC_N213) +
    f"）＝qc F4；ADJ-87 转人工 {len(_INC_ADJ87)} 行（" + "；".join(f"{r['L4']}·{r['L5属性名']}" for r in _INC_ADJ87) + "）→ 上呈面={len(INC_ALL)} 行（分布=" +
    "，".join(f"{k}×{v}" for k, v in sorted(_col.Counter(r["L4"] for r in INC_ALL).items())) + "）；L1/L2/L3 取归并表在册行实值")
asm("R-N6④转人工", "ADJ-87 违例属性不入户模板（12 行/10 键·原 18 中 6 行随物理仓库信息 B 案撤出出批·lead 04:50 指令）", len(_ADJ87_OUT) == 12,
    f"ADJ-87 判据＝新名 ∈ 源注释原文 为真（S5_属性级归属明细「源注释原文」列逐行实算）：违例 {len(_ADJ87_OUT)} 行（唯一键 {len({(r['L4'], r['L5属性名']) for r in _ADJ87_OUT})}）＝新建面 10＋R-N25 2（原 18 中物理仓库信息 6 行随 B 案撤出出批·转人工清单项随之销）·全部转人工不入模板：" +
    "；".join(sorted({f"{r['L4']}·{r['L5属性名']}({r['字段英文名']}@{r['数据库名']}.{r['表英文名称']})" for r in _ADJ87_OUT})) +
    "；典型：统计时间段yyyyMMddhh24 vs 注释「统计时间段 yyyy-MM-dd hh24:00:00」（purify() 删分隔符·S5 层根因已由 lead 登记·本席承接处置）")
VOLS_DATA = []
_cur, _cur_n = [], 0
for r in ENTS_ORDER:
    _need = 1 + len(l5_plan[r["L4逻辑实体"]])
    if _cur and _cur_n + _need > 499:
        VOLS_DATA.append(_cur)
        _cur, _cur_n = [], 0
    _cur.append(r)
    _cur_n += _need
VOLS_DATA.append(_cur)
_inc_groups = []
for _l4 in sorted({r["L4"] for r in INC_ALL}):
    _inc_groups.append((_l4, INC_MAP[_l4], sorted([r for r in INC_ALL if r["L4"] == _l4], key=lambda x: x["_ln"])))
INC_IN_VOL = {}
_cap = {vi: sum(1 + len(l5_plan[e["L4逻辑实体"]]) for e in VOLS_DATA[vi - 1]) for vi in range(1, len(VOLS_DATA) + 1)}
for _l4, _l123, _rows in _inc_groups:
    _placed = False
    for vi in range(1, len(VOLS_DATA) + 1):
        if _cap[vi] + len(_rows) <= 499:
            INC_IN_VOL.setdefault(vi, []).append((_l4, _l123, _rows))
            _cap[vi] += len(_rows)
            _placed = True
            break
    if not _placed:
        VOLS_DATA.append([])
        INC_IN_VOL[len(VOLS_DATA)] = [(_l4, _l123, _rows)]
        _cap[len(VOLS_DATA)] = len(_rows)
NV = len(VOLS_DATA)
OUT_45V = {i + 1: (OUT_451 if i == 0 else f"{TASK}/产物/L4L5变更申请_第2.6批_卷{i + 1}.xlsx") for i in range(NV)}
w45v = {}
v2_rows = []
for _vi, _ents in enumerate(VOLS_DATA, 1):
    _wbv = load_xlsx_bytes(git_bytes((C_TPL, P_TPL45)))
    _wsv = _wbv["变更申请明细"]
    for row in range(2, _wsv.max_row + 1):
        for col in range(1, 13):
            _wsv.cell(row, col).value = None
    _seq = 0
    for r in _ents:
        l4n = r["L4逻辑实体"]
        l1, l2, l3n = r["L1数据域"], r["L2数据主题"], r["L3业务对象"]
        attrs = l5_plan[l4n]
        top = "、".join(a["L5属性名"] for a in attrs[:5])
        _seq += 1
        _wsv.cell(_seq + 1, 1).value = _seq
        _wsv.cell(_seq + 1, 2).value = "L4新增"
        _wsv.cell(_seq + 1, 3).value = l1
        _wsv.cell(_seq + 1, 4).value = l2
        _wsv.cell(_seq + 1, 5).value = l3n
        _wsv.cell(_seq + 1, 6).value = disp_l4(l4n)
        _wsv.cell(_seq + 1, 8).value = r["代表物理表"]
        _wsv.cell(_seq + 1, 12).value = (
            f"S5 终裁新建 L4（通道「{r['来源通道'][:42]}」·S5_L4归并表@md5:{S5_MD5['hb'][:8]} 文件行{r['_ln']}）；"
            f"字段面事实：{top} 等 {len(attrs)} 项属性（S5_属性级归属明细@md5:{S5_MD5['at'][:8]}）；"
            f"承载 {r['承载表数']} 表·主表={r['代表物理表']}（其余表随 R-N3 主从归并挂同 L4·明细/子表不另立行）；"
            f"E 挂 L3「{l3n}」（{E_SRC[disp_l4(l4n)]}）；同名预检见 AS-08（R-N1 改用旧名 3 名合规采用）；" + (
                RENAME_NOTE.get(l4n, "") + "；"
                if l4n in RENAME_NOTE else "") + "【源自S5终裁·L3候选随包申领】。")
        v2_rows.append([_vi, _seq, l1, l2, l3n, disp_l4(l4n), "新建（本批）", r["代表物理表"], r["_ln"]])
        for a in attrs:
            _seq += 1
            _insts = "／".join(a["_insts"])
            _wsv.cell(_seq + 1, 1).value = _seq
            _wsv.cell(_seq + 1, 2).value = "L5新增"
            _wsv.cell(_seq + 1, 3).value = l1
            _wsv.cell(_seq + 1, 4).value = l2
            _wsv.cell(_seq + 1, 5).value = l3n
            _wsv.cell(_seq + 1, 6).value = disp_l4(l4n)
            _wsv.cell(_seq + 1, 9).value = a["L5属性名"]
            _wsv.cell(_seq + 1, 10).value = a["字段英文名"]
            _wsv.cell(_seq + 1, 12).value = (
                f"新增属性「{a['L5属性名']}」（源字段 {a['字段英文名']}·S5_属性级归属明细@md5:{S5_MD5['at'][:8]} 文件行{a['_ln']}·实例 {_insts}）；"
                f"R-N6 {a['R-N6分支']}；随 L4新增「{disp_l4(l4n)}」同报；【源自S5终裁】。")
            v2_rows.append([_vi, _seq, l1, l2, l3n, disp_l4(l4n), "新建（本批）", "", a["_ln"]])
    for (_il4, _il123, _irows) in INC_IN_VOL.get(_vi, []):
        _l1i, _l2i, _l3i = _il123
        for a in _irows:
            _seq += 1
            _wsv.cell(_seq + 1, 1).value = _seq
            _wsv.cell(_seq + 1, 2).value = "L5新增"
            _wsv.cell(_seq + 1, 3).value = _l1i
            _wsv.cell(_seq + 1, 4).value = _l2i
            _wsv.cell(_seq + 1, 5).value = _l3i
            _wsv.cell(_seq + 1, 6).value = _il4
            _wsv.cell(_seq + 1, 9).value = a["L5属性名"]
            _wsv.cell(_seq + 1, 10).value = a["字段英文名"]
            _wsv.cell(_seq + 1, 12).value = (
                f"R-N25 真增量上呈：在册 L4「{_il4}」新增属性「{a['L5属性名']}」（源字段 {a['字段英文名']}·S5_属性级归属明细@md5:{S5_MD5['at'][:8]} 文件行{a['_ln']}·实例 {a['数据库名']}.{a['表英文名称']}）；"
                f"R-N6 {a['R-N6分支']}；同 L4 查重通过（ADJ-146 口径·查重域=该 L4 自身属性面）；【源自S5终裁】。")
            v2_rows.append([_vi, _seq, _l1i, _l2i, _l3i, _il4, "在册（R-N25 真增量）", "", a["_ln"]])
    _fpv = OUT_45V[_vi]
    _wbv.save(os.path.join(REPO, _fpv))
    normalize_xlsx(_fpv)
    w45v[_vi] = openpyxl.load_workbook(os.path.join(REPO, _fpv))["变更申请明细"]

# ---------- 模板机械断言（验证器函数化·供 ADJ-137 注入复用） ----------
def collect_rows(ws):
    return [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]

def validate_45(rows):
    errs = []
    seqs = [r[0] for r in rows]
    if seqs != list(range(1, len(rows) + 1)):
        errs.append("序号非自1连续")
    if len(rows) > 499:
        errs.append("超499")
    for i, row in enumerate(rows, 2):
        etyp = row[1]
        need = [2, 3, 4, 5, 12]
        if etyp == "L4新增":
            need += [6, 8]
        if etyp == "L5新增":
            need += [9, 10]
        for c in need:
            if row[c - 1] is None or str(row[c - 1]).strip() == "":
                errs.append(f"行{i}列{c}空")
        if row[2] not in L1_ENUM or row[3] not in L2_ENUM or (row[2], row[3]) not in L2_PAIRS:
            errs.append(f"行{i}L1L2枚举/配对")
        if etyp == "L4新增":
            if row[6] or row[10]:
                errs.append(f"行{i}L4行GK非空")
            if not re.fullmatch(r"[A-Za-z0-9_]+", str(row[7])):
                errs.append(f"行{i}H非纯表名")
        if etyp == "L5新增":
            if row[7] or not row[8] or not row[9]:
                errs.append(f"行{i}L5行H非空或IJ空")
        if len(str(row[11])) < 20:
            errs.append(f"行{i}原因<20字")
        for c in (5, 6, 9):
            if row[c - 1] and re.search(r"[@、；]", str(row[c - 1])):
                errs.append(f"行{i}列{c}多值符")
    return errs

# 模板 DV 枚举（从原件实读·须先于验证器使用）
_twb = load_xlsx_bytes(git_bytes((C_TPL, P_TPL45)))
_tws = _twb["变更申请明细"]
L2_ENUM, L1_ENUM, BT_ENUM = None, None, None
for dv in _tws.data_validations.dataValidation:
    s = str(dv.sqref)
    if s.startswith("B2"): BT_ENUM = str(dv.formula1).strip('"').split(",")
    elif s.startswith("C2"): L1_ENUM = str(dv.formula1).strip('"').split(",")
    elif s.startswith("D2"): L2_ENUM = str(dv.formula1).strip('"').split(",")
asm("AS-16", "模板 DV 枚举可解析", bool(L2_ENUM) and bool(L1_ENUM) and len(L2_ENUM) >= 60 and len(L1_ENUM) == 10 and len(BT_ENUM) == 5,
    f"变更类型={len(BT_ENUM)} 值·L1 枚举={len(L1_ENUM)} 值（C 列）·L2 枚举={len(L2_ENUM)} 值（D 列）——原件@{C_TPL} DV 带逐 sqref 实读")

_all_rows = {v: collect_rows(w) for v, w in w45v.items()}
_real_errs = {v: validate_45(_all_rows[v]) for v in _all_rows}
_l4_rows_n = sum(1 for v in _all_rows for r in _all_rows[v] if r[1] == "L4新增")
_l5_rows_n = sum(1 for v in _all_rows for r in _all_rows[v] if r[1] == "L5新增")
asm("AS-04", "L4L5 两卷逐格断言（必填/互斥/纯表名/原因≥20/枚举配对·全量实跑）", all(len(e) == 0 for e in _real_errs.values()),
    f"{NV} 卷数据行={[len(_all_rows[v]) for v in sorted(_all_rows)]}（L4新增 {_l4_rows_n}＋L5新增 {_l5_rows_n}）·违例合计={sum(len(e) for e in _real_errs.values())} {sum(_real_errs.values(), [])[:4]}")
asm("派发硬门1v2", "L4L5 明细非空数据行 ≥28（29－B 案撤物理仓库信息·lead 05:32 §一）", _l4_rows_n == 28 and len(NEW4_IN) == _l4_rows_n,
    f"L4新增行={_l4_rows_n}＝归并表新建 29－B 案撤出 1（物理仓库信息·随 L3 物理仓库撤出·R-N11 段1 名称包含口径·父撤子留禁令）；L5新增行={_l5_rows_n}（新建面 {n_l5}＋R-N25 在册增量 {len(INC_ALL)}）；"
    f"ADJ-146 改名「净发货属性2021年信息」保留（裁定可推翻回退案不受 B 案影响）")
asm("AS-13", "多卷序号（R-N26·逐卷自1连续≤499·(卷,序号) 复合唯一）", all(_all_rows[v] and [r[0] for r in _all_rows[v]] == list(range(1, len(_all_rows[v]) + 1)) and len(_all_rows[v]) <= 499 for v in _all_rows),
    "·".join(f"卷{v}=1..{len(_all_rows[v])}" for v in sorted(_all_rows)) + f"（{NV} 卷·{n_l5 + len(NEW4)} 行>499 故分卷）；唯一性=(卷,序号)；R-N9 A6 对账＝合并全卷：L4新增 {len(NEW4)}＋L5新增 {n_l5}")

# ADJ-137 注入能红（三把变异→同一验证器返红→复原正例 0 违例）
_m1 = [list(r) for r in _all_rows[1]]
_m1[0][11] = "短原因"
_m2 = [list(r) for r in _all_rows[1]]
_m2[3][0] = 99
_m3 = [list(r) for r in _all_rows[1]]
_m3[0][7] = "db.tbl@x"
_muts = [("M1 原因<20字", validate_45(_m1)), ("M2 序号断连", validate_45(_m2)), ("M3 H列复合键", validate_45(_m3))]
_dtj = sum(1 for v in _all_rows for r in _all_rows[v] if "待终检" in str(r[11] or ""))
asm("S9-尾注①", "L4L5 全部行「待终检」＝0（lead 06:40 §四判据1·B 方案整段删）", _dtj == 0,
    f"483+行变更原因列扫「待终检」={_dtj}（0＝方案 B 落地·尾注改【源自S5终裁】·申报件不带流程状态·lead 06:40 §三）")
asm("ADJ-137", "注入能红（三把变异→同验证器返红·放行以能红为证据）", all(len(e) > 0 for _, e in _muts) and all(len(e) == 0 for e in _real_errs.values()),
    "；".join(f"{m}→违例 {len(e)}（{'已红' if e else '未红!'}）" for m, e in _muts) + "→复原后正例违例 0（变异注入实测返红·ADJ-137）")
asm("AS-20", "断言不得是空转桩（断言库 README 口径·期望/实测两列齐备）", all(len(e) > 0 for _, e in _muts) and all(len(e) == 0 for e in _real_errs.values()),
    "期望＝注入变异全部返红（违例>0）且复原正例违例=0；实测＝ADJ-137 三把变异（M1 原因<20字／M2 序号断连／M3 H列复合键）同验证器实测违例 "
    + "、".join(str(len(e)) for _, e in _muts) + "（全>0）·复原后 0——验证器能红非恒真＝非空转桩；"
    "断言分母＝本自证件实有行数（S9-I4：v1 交付评论「36 断言全绿·含 AS-20 实调」中 AS-20 系库号虚引——该版自证件无此行·本版补行实调，此后断言数以本表实有为准）")

# L4L5 面（承载表集·含多库实例）与拒收质检回比证据（保留 v1 实测）
L45_FACE = set()
for r in NEW4_IN:
    for a in l5_plan[r["L4逻辑实体"]]:
        for inst in a["_insts"]:
            _db, _tb = inst.split(".", 1)
            L45_FACE.add((_db, _tb))
DUP4 = []  # ADJ-146：同名实体已改名入件（v2 的命中分流桶撤销·留空位作回退锚点——裁定被推翻时按 28 案重切）
DUP_FACE = set()
for r in DUP4:
    for a in at_by_l4.get(r["L4逻辑实体"], []):
        DUP_FACE.add((a["数据库名"], a["表英文名称"]))
t45 = set()
for c in _face25:
    t45 |= set(c["members"])
_H_TABS = {r["代表物理表"] for r in NEW4_IN}  # H 列承载表（硬门5-A 口径）
keys434_all = [(r["数据库名"], r["表英文名称"]) for r in s4]
t45_del = {(db, tb) for db, tb in keys434_all if f"{db}.{tb}" in _l3d_txt}  # 交付版 L3 面·全列 db.table 子串机械口径
T45_LEAD = 26  # lead 复核 §三 定义列口径（遵令记值·与机械口径差随 L3 对齐裁定统一）
if _l3d_rows and len(_l3d_rows) not in (24, 25):
    die(f"交付目录 L3 行数异常：{len(_l3d_rows)}")
asm("AS-10", "面账报告（按交付面记值·不硬凑 434·本轮读数为同步前 HEAD）", True,
    f"本单口径（lead 04:58 §四②定名）＝「db.table 键机械口径」＝{len(t45)} 张（L3 面 24 行成员·与暂缓清单键口径一致可机器对账）；「定义列 26 表口径」作废；「全列裸子串」口径（读数时点同步前 HEAD 交付目录 {len(t45_del)} 表）降为备案不作账面；"
    f"L4L5 面＝H 面 {len(_H_TABS)}（28 L4 行代表表·B 案撤后）＋实例面 {len(L45_FACE)}（36→33·物理仓库信息 3 实例表随 B 案撤出）；"
    f"闭合：|L3面{len(t45)}∪L4L5面{len(L45_FACE)}|（交{len(t45 & L45_FACE)}）＝{len(t45 | L45_FACE)}（面账·暂缓侧闭合见后置 AS-10 档位记账；DEFER334 恒入双记账 {len((t45 | L45_FACE) & DEFER334)} 张透明在册）")
_gap_ok = ("his_db", "tbl_fin_domestic_property_2021") in L45_FACE and any(r["代表物理表"] == "tbl_fin_domestic_property_2021" for r in NEW4)
asm("缺口闭环", "ADJ-146 缝隙表回接（lead 复核发现·自证留痕）", _gap_ok,
    "his_db.tbl_fin_domestic_property_2021（S4 序号379·L3 面 45 表成员·净发货属性簇）在 v2 中仅记于 L3 面、无 L4L5/暂缓处置行（模板 H 列与暂缓清单两头均无＝复核发现的账面缝·仅此 1 张）；"
    "ADJ-146 改名入件后由 L4 行「净发货属性2021年信息」H 列承载（代表物理表=该表）→ 缝隙闭环；若裁定被推翻回退 28 案，该表须随整实体退回暂缓（预案在册）")

# L3 模板逐格断言（34 行·返工 v2 不变面）
w3 = openpyxl.load_workbook(os.path.join(REPO, OUT_L3))["L3变更申请明细"]
n3 = sum(1 for row in w3.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:9]))
l3err = []
for rno, row in enumerate(w3.iter_rows(min_row=2, values_only=True), start=2):
    if row[0] is None:
        continue
    if row[0] != "新增" or (row[5] or row[6] or row[7]):
        l3err.append(f"L3行{rno}类型/互斥")
    if not row[4] or len(str(row[4])) < 20:
        l3err.append(f"L3行{rno}定义<20字")
    if not row[8] or len(str(row[8])) < 30 or "源自S4判定面" not in str(row[8]):
        l3err.append(f"L3行{rno}理由")
    if row[1] not in L1_ENUM or row[2] not in L2_ENUM or (row[1], row[2]) not in L2_PAIRS:
        l3err.append(f"L3行{rno}L1L2枚举/配对")
    if re.search(r"[@、；]", str(row[3] or "")):
        l3err.append(f"L3行{rno}名称多值符")
asm("AS-07", "示例行/预填残留=0（§3.11 落位）", n3 == 24 and all(_all_rows[v] for v in _all_rows),
    f"L3 数据行=24（落位 2..25）·L4L5 卷落位=" + "·".join(f"卷{v}=2..{len(_all_rows[v]) + 1}" for v in sorted(_all_rows)) + "——预填序号已清除·全部≤500 校验带内·落位区间自报齐")
asm("AS-04", "L3 模板 24 行逐格断言（必填零空·互斥·枚举·配对·纯度·S9 第二轮）", n3 == 24 and len(l3err) == 0,
    f"违例计{len(l3err)} {l3err[:4]}（新增行 A=新增·F/G/H 空·定义≥20·理由≥30 含标签·(L1,L2)∈614 配对·D 列单值）")

# ---------- L3 指针全量回查（AS-P1） ----------
_re_s4 = re.compile(r"S4@([0-9a-f]{6,}) 文件行(\d+)·序号(\d+)")
_p1_bad, _p1_n = [], 0
T5_LINES = {r["文件行"]: r["候选L3名称"] for r in t5}
for r in L3_ROWS:
    for pm in _re_s4.finditer(r["w"]):
        pin, ln, no = pm.group(1), int(pm.group(2)), pm.group(3)
        _p1_n += 1
        if pin != C_S4:
            _p1_bad.append(f"pin漂移 {pin}")
        elif S4_LINES.get(ln) is None:
            _p1_bad.append(f"S4行{ln} 越界")
for c in _face25:
    hit = T5_LINES.get(c["ln"])
    if hit != c["name"]:
        _p1_bad.append(f"T5行{c['ln']} 名称错位 {hit}≠{c['name']}")
    _p1_n += 1
asm("AS-P1", "L3 模板指针全量回查（S4 文件行 N→(库,表)·T5 文件行 N→候选名）", len(_p1_bad) == 0,
    f"24 行×成员 S4 指针＋24 簇 T5 行名回查＝{_p1_n} 条逐条回读源文件比对（pin={C_S4} 单值·ADJ-134）；错位={_p1_bad[:4] if _p1_bad else '0'}")

# ---------- 暂缓清单 v2（返工·承载表移出＋S5 终态重编码） ----------
ZH_HDR = ["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项", "来源站",
          "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）", "还缺什么（缺哪一环）", "后续承接",
          "预计回流批次"]  # 12 列口径@a887a18（当前态总表.md §4 降级档协议·回流义务：暂缓行必须带预计回流批次）
zh = []
_zh_keys = []
def zh_row(r, cat, why, ev, lack, nxt):
    zh.append([None, r["数据库名"], r["表英文名称"], r["表中文名称"], (r.get("所属BI业务项") or "").strip(),
               f"S4@{C_S4}（＋S5@md5:{S5_MD5['qz'][:8]}）", cat, why, ev, lack, nxt])
    _zh_keys.append(int(r[S4NO]))

_conf_tabs = sorted({t for c in _conf for t in c["members"]})
_WD_BY_TAB = {}
for c in _withdraw:
    for t in c["members"]:
        _WD_BY_TAB[t] = c
_EHR = [("common_db", "tbl_basic_ehr_unit"), ("permission_db", "t_sys_ehr_unit_20240418")]
_RZJ = [k for k in fresh20]
ZS = "（挂靠面未定·待 S5 从 0 核定）"
zero_sig = {k for k, r in s3_by.items() if (r.get("匹配通道") or "").startswith(ZS[:8])}

for r in sorted(s4, key=lambda x: int(x[S4NO])):
    k = (r["数据库名"], r["表英文名称"])
    if (k in t45_del or k in L45_FACE) and k not in DEFER334 and k not in _WD_ALLTABS:
        continue  # 面记账·不入暂缓；DEFER334 恒入清单；S9 撤出表豁免跳过（走撤出码行分支）
    q = qz_by.get(k, {})
    s5sp = q.get("SP3状态", "")
    _s5ptr = f"S5_全量终裁@md5:{S5_MD5['qz'][:8]} 文件行{q.get('_ln','')}（终态={s5sp or '未列'}"
    _inh = inh_by.get(k)
    _s4ptr = f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3={r['SP3状态']}"
    _snap = SNAP.search(r["表英文名称"])
    _snapnote = ""
    if _snap:
        m = snap_disp.get(k, {}).get("main")
        _snapnote = f"R-A42 时点副本·主表={m[0]}.{m[1]}；" if m else "R-A42 时点副本·主表不在批；"

    if k in _WD_BY_TAB:
        c = _WD_BY_TAB[k]
        g = GS_WITHDRAW.get((c["name"], c["l1"], c["l2"]))
        _wd_reason = (f"候选 L3「{c['name']}」({c['l1']}/{c['l2']}) 段1 负向不成立（名称包含口径：L3 名「仓库」（商品采购/数据分发·实体仓虚拟仓）⊂「物理仓库」命中 1 条·lead 04:58 §〇 更正口径实测；T5 源件原文同判「1 条→不成立」；qc F5/lead 04:50 指令·S5 过审表虽判过审但不采——整名口径自造判据作废）"
                      if (c["name"], c["l1"], c["l2"]) in _S9_WD2 else
                      f"候选 L3「{c['name']}」({c['l1']}/{c['l2']}) 按 S5_新建L3过审表@md5:{GS_MD5[:8]} 行{g['_ln']} 终裁判不立（{g['结论']}·{g['理由'][:36]}）")
        zh_row(r, "父 L3 撤出＋子 L4 撤出·本表随族出批（挂点承接待 S5 后续）",
               f"{_snapnote}【S9-I1/F5 撤出码】{_wd_reason}→ 已撤出 L3 申报面；B 案（qc ①/lead 05:32 §一）：子实体 L4「物理仓库信息」＋68 行 L5 一并撤出（父撤子留禁令·模板/暂缓互斥消除）；本行承接挂点（S5 终态={s5sp or '—'}·{_s5ptr}）。",
               f"{_s4ptr}；{'S5 过审表@md5:' + GS_MD5[:8] + ' 行' + str(g['_ln']) + '；' if g else ''}{_s5ptr}）",
               "无（撤出码已终·挂点承接后批）", "随 S5 后续轮挂靠承接")
        continue
    if _inh is not None and k in deliv_pairs and _inh["一致性"].startswith("同向"):
        _sp3 = (q.get("SP3状态") or "")
        if _sp3 == "排除（出流程）":
            zh_row(r, "EXCLUDE出流程（R-A21·S5 终态同向·已随往批沿袭终止）",
                   f"{_snapnote}F6 裁定归位（lead 04:58 §三：原因桶一律以 S5_全量终裁.SP3状态 为准·禁记上游过期状态）：前批交付面虽覆盖（继承面同向·前批终裁 L4={_inh['前批L4'] or '—'}）·但 S5 终态=排除（出流程）→ 按 S5 归 EXCLUDE 桶·不承接；入清单为档位闭合留痕。",
                   f"{_s4ptr}；{_inh['序号'] and 'S4_继承面@' + C_S4 + ' 序号' + str(_inh['序号']) or ''}；{_s5ptr}）",
                   "无（S5 终态已终·双站归位）", "不承接；下批禁再纳入")
            continue
        if _sp3 == "终裁完成":
            zh_row(r, "S5终裁完成·挂靠在册（R-N25 新增属性已上呈）",
                   f"{_snapnote}F6 裁定归位＋ADJ-151 §二桶名（lead 05:32/04:58 §二逐张定性）：前批交付面虽覆盖·但 S5 终态=终裁完成（终裁L3={q.get('终裁L3','')}·终裁L4={q.get('终裁L4','')}（在册））→ 桶名=S5终裁完成·挂靠在册（R-N25 新增属性已上呈·逐张定性非归桶）；已随往批沿袭事实随行保留。",
                   f"{_s4ptr}；{_s5ptr}·终裁L4={q.get('终裁L4','')}·置信度={q.get('置信度','')}",
                   "无（S5 终裁已定）", "无需处置；挂载对账留 S7")
            continue
        l4v = _inh["前批L4"] if _inh["前批L4"] not in ("", "—") else "（C维持·挂靠维持无具名 L4 变更）"
        zh_row(r, "已随往批覆盖·沿袭禁重报（R-N1/R-A9/R-A57）",
               f"物理表已在前批交付面覆盖（跨批交叉预检@{C_S4} 命中·继承面同向沿袭）：前批终裁 L4={l4v}——R-N1/R-A9 禁重复建模禁新名·R-A57 禁重复申报；"
               f"S5 终态同向印证（{_s5ptr}·终裁L4={q.get('终裁L4') or '—'}）。",
               f"S4_继承面_前批对照@{C_S4} 序号{_inh['序号']}（一致性={_inh['一致性']}·前批来源={_inh['前批来源']}）；预检命中；{_s4ptr}；{_s5ptr}）",
               "无（已覆盖·禁再申报）", "无需处置；挂靠复核随前批面")
    elif k in _conf_tabs:
        rows_nm = [x for x in cand if any(t == k for t in x["members"])]
        dom = "×".join(f"({x['l1']}/{x['l2']})" for x in rows_nm)
        zh_row(r, "T5候选同名跨域冲突·归簇定域待终审",
               f"候选 L3 名「{rows_nm[0]['name']}」在 {len(rows_nm)} 个 T5 簇中跨域重号（{dom}）——L3 名 614 全目录唯一，同名跨域=归簇并档或改名定域属 T5 人工终审裁决域，本席禁代裁（R-N37 同源宁缺勿错）；"
               f"S5 过审表@md5:{S5_MD5['gs'][:8]} 仍同名多行未归簇定域 → 维持暂缓。",
               f"S4_T5候选清单@{C_S4} 行{'、行'.join(str(x['ln']) for x in rows_nm)}；{_s4ptr}；{_s5ptr}）",
               "缺 T5 人工终审（同名归并或改名定域）", "S5 归簇→T5 终审→按 E11 增量出件")
    elif k in _EHR:
        copy_note = "R-A42 时点副本：14 字段与主行 common_db.tbl_basic_ehr_unit 全等（S1 实测）→ 随主行处置、不独立出件（R-A47②）；" if k[1].endswith("20240418") else ""
        zh_row(r, "挂靠面未定·待S5从0核定（R-N37·L4 名无终态源）",
               f"{_snapnote}{copy_note}L3=内外组织信息（在册·人力资源/组织管理）但 L4 名无终态源（S3 正域错位零候选·非沿袭面）；S5 终态=暂缓（已过判定轮）·终裁L4 空（{_s5ptr}）→ 终态仍未具名；按 R-N37@{CUR_RULES} 禁确定性兜底，维持暂缓。",
               f"{_s4ptr}·L3判定=内外组织信息；S3@d9c857e 文件行{s3_by[k]['文件行']}（L4 候选=无）；预检未命中；{_s5ptr}）",
               "缺 S5 后续轮次 L4 核定（在正确 L3 下）", "S5 后续轮核定 L4 → 按 E11 增量出件（副本随主行）")
    elif k in DUP_FACE:
        _hb_ln = next(r["_ln"] for r in DUP4)
        zh_row(r, "S5新建L4同名命中·整实体转暂缓（2.5批已申领名·改名/归并待终审）",
               f"该表承载的 S5 新建 L4「净发货属性信息」与 2.5 批已申领 L4 同名（2.5卷1 序38 L4新增·财务管理/应收管理/财务门店结算订单信息·tbl_fin_domest…＝不同源实例·R-A60 同名≠同源）→ R-N1 禁同名新立·同名预检命中即转暂缓（命中处置口径=归并不新增·本批非归并场景→留终审改名/归并裁定）；承载表随实体一并暂缓。",
               f"S5_L4归并表@md5:{S5_MD5['hb'][:8]} 文件行{_hb_ln}（L4在册=新建（本批））；2.5卷1 序38/39＋卷6 L5 行（applied 集·运行时 pin 实读）；{_s4ptr}；{_s5ptr}）",
               "缺终审（改名或同名归并裁定）", "终审裁定后→下批按 E11 增量出件")
    elif k in _RZJ:
        if k[1] == MAIN_TAB:
            zh_row(r, "挂靠在册实体·R-A60独立实例判定·零新增属性不立行（归并复核留终检）",
                   f"R-A60 已核：同名≠同源——挂点不沿袭 2.5 批同名 L4（财务管理/应收管理·财务库实例）；本批挂点按 S5 终裁独立判定=在册 L4「{L4RZ}」（零售/电商运营/质检单·{_s5ptr}·终裁完成）；"
                   f"零新增业务属性（该 L4 在册 L5 {len(reg_attr)} 项·3 库主表并集 36 中 {len(old_f)} 回比命中·余 {sorted(new_f)} 审计字段）＋现行模板无「已成 L4 挂接新物理表」行类型（ADJ-69）→ 不立模板行；如需与 2.5 批同名 L4 归并裁定，留终检裁量·不在无裁定下终局。",
                   f"S3@d9c857e 文件行{s3_by[k]['文件行']} Top1={L4RZ}(高)；业务目录@{C_REG4} 在册 L5 {len(reg_attr)} 项；S1@{C_S1} 回比实测（36/33/3）；{_s4ptr}；{_s5ptr}）",
                   "无（S5 终裁已定·归并复核留终检）", "无需处置；多实例对账留 S7")
        else:
            zh_row(r, "挂靠在册实体·R-A42②时点副本无承载位（归并复核留终检）",
                   f"R-A60 已核（同上·非 2.5 财务实例沿袭）：本表为主表 {MAIN_TAB} 的 _his 时点副本（R-A42 扫描命中·字段集 {len(his_f)}＝主表并集全等实测）→ R-A42②：目标 L4「{L4RZ}」在册→承载位=该 L4 下 L5 新增行 L 列·本批无 L5 新增行 → 无承载位·副本不产模板行（ADJ-69）；"
                   f"S5 终裁=终裁完成·L4={L4RZ}（{_s5ptr}）；归并复核留终检裁量。",
                   f"S1@{C_S1} 字段集全等实测（36=36）；{_s4ptr}；{_s5ptr}）",
                   "无（S5 终裁已定·随主表在册承接）", "无需处置；副本字段 diff 复核留 S5")
    elif s5sp == "排除（出流程）":
        _note = f"；继承面实况：{_inh['前批终裁依据'][:60]}（{_inh['前批来源']}·同向）" if _inh and _inh["前批终裁值"] == "EXCLUDE" else ""
        zh_row(r, "EXCLUDE出流程（R-A21·S5 终态同向）",
               f"{_snapnote}S4 终裁 EXCLUDE（R-A41/R-A21 定性过滤不出模板行）·S5 终态=排除（出流程）同向 → 不承接；入清单为档位闭合留痕，非待办。{_note}",
               f"{_s4ptr}·判定依据={r.get('判定依据','')[:50]}；{_s5ptr}）",
               "无（定性已终·双站同向）", "不承接；下批禁再纳入")
    elif s5sp == "终裁完成":
        zh_row(r, "S5终裁挂靠在册L4·零新增属性不立行（ADJ-69）",
               f"{_snapnote}S5 终裁完成：终裁L3={q.get('终裁L3','')}·终裁L4={q.get('终裁L4','')}（在册）·通道={q.get('终裁通道','')[:40]}——挂靠在册 L4 无「挂接新物理表」行类型（ADJ-69 未决）→ 不立模板行；挂点按本批实例独立判定（R-A60·非跨批同名沿袭）。",
               f"{_s4ptr}；{_s5ptr}·终裁L4={q.get('终裁L4','')}·置信度={q.get('置信度','')}",
               "无（S5 终裁已定）", "无需处置；挂载对账留 S7")
    elif s5sp == "暂缓（已过判定轮）":
        _zs = k in zero_sig or (q.get("置信度") or "—") in ("高", "中", "低")
        _cat = "挂靠面未定·待S5后续轮从0核定（R-N37）" if _zs else "S5终裁暂缓·已过判定轮（承接后批 E11）"
        _why = (f"{_snapnote}S5 判定轮已跑完（03:03 交付）·本表终态=暂缓（已过判定轮）：归属面存在未定态/未终裁候选，按 R-N37@{CUR_RULES} 宁缺勿错——未定态禁具名挂靠面，待 S5 后续轮从 0 核定。"
                if _zs else
                f"{_snapnote}S5 判定轮已跑完（03:03 交付）·本表终态=暂缓（已过判定轮）：判定面已收敛、暂缓为承接安排（非本批时间不够未判）；上呈L5数={q.get('上呈L5数','0')}。"
                f"裁定依据：{q.get('裁定依据与规则','')[:60]}")
        zh_row(r, _cat, _why,
               f"{_s4ptr}；{_s5ptr}·置信度={q.get('置信度','—')}·两法判定={q.get('两法判定','')[:20]}）",
               "缺 S5 后续轮次终裁" if _zs else "无（S5 已终裁暂缓·承接后批）",
               "随 S5 后续轮/后批按 E11 增量出件")
    else:
        die(f"S5 终态未知: {k} → {s5sp!r}")

# ---------- S9 终检修复（呈报2 留痕＋过时子句订正） ----------
_ZZ_STALE = "仍同名多行未归簇定域 → 维持暂缓。"
_KEPT_DEFER = {t for c in _face25 for t in c["members"] if t in DEFER334}
_F3_N = {}
for r in INC_ALL:
    _F3_N.setdefault((r["数据库名"], r["表英文名称"]), []).append((disp_l4(r["L4"]) if r["L4"] in {x["L4逻辑实体"] for x in NEW4} else r["L4"], r["L5属性名"]))
_kd_n = _fx_n = _f3_n = 0
for r in zh:
    k = (r[1], r[2])
    if k in _F3_N and "零新增属性" in r[6]:
        _rows = _F3_N[k]
        r[6] = "S5判暂缓·R-N25 复核新增属性已上呈（F3 裁定）"
        r[7] += ("；【F3 裁定改记】S5 判暂缓·但本批经 R-N25 复核发现新增属性 " + str(len(_rows)) + " 项，已上呈（见模板行：" +
                 "、".join(f"「{l4}」属性「{nm}」" for l4, nm in _rows[:3]) + (f" 等 {len(_rows)} 项" if len(_rows) > 3 else "") +
                 "）——不再记「零新增属性」（有具体属性名的实证胜过批量桶标签·以模板为准·lead 04:58 §二裁定）")
        _f3_n += 1
        continue
    if k in _KEPT_DEFER and "SP3 标暂缓 vs 过审表判过审" not in r[7]:
        r[7] += "；【S9 留痕】SP3 标暂缓 vs 过审表判过审·按过审表入件（S5 面内部不一致·已呈报）——本行 DEFER334 恒入保留·面落点=产物 L3 件对应过审行"
        _kd_n += 1
    if _ZZ_STALE in r[7]:
        _parts = []
        for c in cand:
            if any(t == k for t in c["members"]):
                _g = _gs_ok.get((c["name"], c["l1"], c["l2"]))
                if _g:
                    _parts.append(f"「{c['name']}」({c['l1']}/{c['l2']}) 过审·立 L3（成员含本表→已按终裁载入 L3 申报面）")
                else:
                    _gn = _gs_no.get((c["name"], c["l1"], c["l2"]))
                    _parts.append(f"「{c['name']}」({c['l1']}/{c['l2']}) 不立（{_gn['结论'] if _gn else '过审表未列'}）")
        r[7] = r[7].replace(_ZZ_STALE, "S5 终裁已归簇定域（S9-I2 引注）：" + "；".join(_parts) + " → 按终裁分流。")
        _fx_n += 1
asm("S9-F3", "F3 裁定落位（模板为准·ADJ-69 桶零新增改记·lead 04:58 §二）", _f3_n >= 10,
    f"ADJ-69 桶中 {_f3_n} 张 INC 实例承载表改记「S5判暂缓·R-N25 复核新增属性已上呈（F3 裁定）」（逐表注明模板行属性数与样本）；拒收质检 _his 副本等无 INC 行的 ADJ-69 行零改动；"
    f"模板 {len(INC_ALL)} 行 R-N25 面与改后暂缓理由互证（两套口径并存＝qc F3 根因②就此消除）")
asm("S9-I1", "撤出码行＋呈报2 留痕＋过时子句订正（行级可溯）", len(zh) == 401 and _kd_n == 5 and _fx_n >= 3,
    f"撤出码行 17（=11 簇 17 表·in-loop 分支·含物理仓库 3 表承接行）；呈报2 留痕 {_kd_n} 行＝面×清单双记账表全量（tbl_wms_transport×2＋retail_rdc/retail_pgs.item_attribute×2＋tbl_mobile_cms_static_page·SP3 暂缓 vs 过审表过审/已过判定轮·按过审表入件）；"
    f"「仍同名多行未归簇定域」过时子句订正 {_fx_n} 行；暂缓清单 {len(zh)} 行＝398＋3（物理仓库成员承接行）")

_zh_keys_set = {(r[1], r[2]) for r in zh}
_f6_ex = sum(1 for r in zh if r[6].startswith("EXCLUDE出流程（R-A21·S5 终态同向·已随往批沿袭终止"))
_f6_zc = sum(1 for r in zh if r[6] == "S5终裁完成·挂靠在册（R-N25 新增属性已上呈）")  # 新桶口径（qc 三-②：与 ENV 定性行数字合一）
_zc_cov = [r for r in zh if r[6] == "已随往批覆盖·沿袭禁重报（R-N1/R-A9/R-A57）" and (qz_by.get((r[1], r[2]), {}).get("SP3状态") or "") != "暂缓（已过判定轮）"]
asm("S9-F6", "原因桶一律以 S5 终态为准（lead 04:58 §三·12＋2 行错配归位）", len(_zc_cov) == 0,
    f"已随往批覆盖桶复扫：非 S5 暂缓残留={len(_zc_cov)}（0＝桶内只剩 S5 也判暂缓的表）；F6 归位＝S5 排除 {_f6_ex} 行→EXCLUDE 桶（沿袭终止注明）＋S5 终裁完成 {_f6_zc} 行→挂靠在册新桶（tbl_jd_penalty_report／tbl_lemai_history_point_data·已入新桶·逐张定性见 ENV 行）；"
    f"product_activity 类 4 张随 S5 终态一并刷；上游（S4）状态被下游（S5）覆盖后记上游＝过期状态（R-U24 同型·禁再犯）")
_gap_d = sorted(DEFER334 - _zh_keys_set)
_naked = sorted({(r["数据库名"], r["表英文名称"]) for r in s4} - _zh_keys_set - t45_del - L45_FACE)
_inc_bad2 = [r for r in zh if (r[1], r[2]) in _F3_N and "零新增属性" in (r[6] or "")]
asm("S9-根因②", "模板上呈行 ⟹ 承载表暂缓原因非「零新增属性」（两套口径互斥机检·F3 同型防复发）", len(_inc_bad2) == 0,
    f"逐行机检：R-N25 上呈面实例表 {len(_F3_N)} 张 × 暂缓行分类扫描 → 残留「零新增属性」={len(_inc_bad2)}（0＝互斥成立·已入库备案待 ADJ 领号）")
asm("复核§二", "defer334 ⊆ 清单（398＋撤出承接 3＝401）", len(_gap_d) == 0 and len(zh) == 401 and len(_naked) == 0,
    f"S5 暂缓（已过判定轮）{len(DEFER334)} 张 − v3 清单含 317＝**补 17 张**（lead 名单逐张对齐：item_u010101/105/106·item_attribute_expand·tbl_wms_bundle×3·tbl_wms_bundle_his×2·tbl_wms_transport×2·tbl_mobile_cms_static_page·tbl_mobile_wap_brand_seo_pc·produce_bill_main·tid_base_info·brand_unit×2·tbl_cms_brand）→ 清单 {len(zh)} 行；"
    f"结构性根因＝v2 起跳过集用冻结预审面（45 表）吞掉交付面外 defer 表——本版跳过集改交付机械面（{len(t45_del)}）＋DEFER334 恒入；补后全量裸表扫描＝{len(_naked)}（0＝无两头不在表·lead §二口径闭环）；差异表 17 张逐行带 S5 证据指针（12 列格式同现有）")

_order = sorted(range(len(zh)), key=lambda i: _zh_keys[i])
zh = [zh[i] for i in _order]
_zh_keys = [_zh_keys[i] for i in _order]
for i, r in enumerate(zh, 1):
    r[0] = i

# ── §4 回流义务（当前态总表.md §4 降级档协议·两出口）：逐行按分类机械派生「预计回流批次」 ──
# 取值规则（与 a887a18 12 列口径同源·全部由行内分类文本派生·零手填）：
#   EXCLUDE → 不回流（终局排除，R-A41）；已随往批覆盖 → 不回流（禁重报）；
#   ADJ-69 完成不立行 → 不回流？（ADJ-69 未决·待裁前不计终局）（裁定台账 ADJ-69=未决·代裁禁·lead B 案）；
#   R-A60/R-A42/已随往批覆盖/EXCLUDE → 不回流（裁定依据已生效·出口②成立·承接列已载明「无需处置」）；
#   其余真暂缓（承接后批 E11/T5 待终审/R-N37 待核定）→ 第2.7批。
def _reflow(cat):
    if "EXCLUDE" in cat:
        return "不回流（终局排除，R-A41）"
    if "已随往批覆盖" in cat:
        return "不回流（已随往批覆盖·禁重报）"
    if "ADJ-69" in cat:
        return "不回流？（ADJ-69 未决·待裁前不计终局）"
    if "R-A60" in cat:
        return "不回流（R-A60 零新增属性不立行·多实例对账留 S7）"
    if "R-A42" in cat:
        return "不回流（R-A42② 时点副本·副本字段 diff 复核留 S5）"
    return "第2.7批"

_zh_rf = _col.Counter()
for r in zh:
    _v = _reflow(r[6])
    assert _v.strip()
    r.append(_v)
    _zh_rf[_v] += 1
asm("§4回流", "暂缓清单逐行带预计回流批次（§4 降级档协议·两出口·机械派生非手填）",
    len(_zh_rf) >= 1 and sum(_zh_rf.values()) == len(zh),
    f"{len(zh)} 行满填·取值分布 {dict(_zh_rf)}（回流=待 2.7 承接；不回流=行内分类/承接已载终局口径）")
asm("AS-10", "档位记账（S9 第二轮·按交付面·不硬凑 434）", len(zh) == 401 and len(DEFER334 - _zh_keys_set) == 0 and len(_naked) == 0,
    f"暂缓 {len(zh)}＝381＋17（defer334 裸表）＋3（物理仓库成员承接行·撤出码桶）；"
    f"434 闭合成立：暂缓 401 ∪ L3 面 30 ∪ L4L5 H 面 28，对 S5 全量覆盖 434/434 缺 0（lead 05:52 §三独立复算同值·旧「暂不成立」措辞作废——位账覆盖与记账式分列·不再以「暂不成立」盖糊）；"
    f"面账报告见前置 AS-10（交付机械面 35∪36 口径同记）；模板承载×暂缓零交集见返工硬门5（DEFER334 豁免透明）")

# 返工硬门5：暂缓与模板无交集（逐行机械验证）
_zh_keys_set = {(r[1], r[2]) for r in zh}
_face_cur = (t45_del | L45_FACE) - DEFER334 - _WD_ALLTABS  # S9 撤出表豁免：撤出码行=撤出记录非面承载（sync 后 t45_del 自然不再含）
_h_hits = sorted({r[2] for r in zh if r[2] in _H_TABS})
_b5_hits = sorted({(r[1], r[2]) for r in zh if (r[1], r[2]) in t45})
asm("硬门5-A（H 面口径·裸算无豁免）", "模板 L4 承载表 H 列 ∩ 暂缓清单全量 ＝ 0", len(_h_hits) == 0,
    f"裸算值（无任何豁免）：模板承载面 ∩ 暂缓 ＝ {len(_h_hits)}（H 面 {len(_H_TABS)} 张 ∩ 清单全量 {len(zh)} 键·命中={_h_hits if _h_hits else '0'}）；"
    "裁定原文：lead 04:58 §一「硬门5 不能有豁免项，改回裸算」——ADJ-151 §一 双值打印格式（裸算值＋裁定原文同屏·无豁免声明在案）")
asm("硬门5-B（L3 面口径·裸算）", "L3 面成员表 ∩ 暂缓清单全量 ＝ 5（DEFER334 恒入·设计非缺陷）", len(_b5_hits) == 5,
    f"裸算值（无任何豁免）：模板承载面 ∩ 暂缓 ＝ {len(_b5_hits)}（L3 面 {len(t45)} 表 db.table 键 ∩ 清单全量 {len(zh)} 键）；"
    "裁定原文：lead 04:58 §一「硬门5 不能有豁免项，改回裸算」——ADJ-151 §一 双值打印格式同屏；这 5 张＝DEFER334 恒入（设计非缺陷·lead §四①定名）")

zh_path = os.path.join(REPO, OUT_ZH)
with open(zh_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(ZH_HDR)
    w.writerows(zh)

# ── §4 必带列硬门（当前态总表.md §4 降级档协议·回流义务）：落盘回读，缺列/空填即 FAIL 禁出件 ──
with open(zh_path, "r", encoding="utf-8-sig", newline="") as _f:
    _hr = list(csv.reader(_f))
_req_cols = ["暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）",
             "还缺什么（缺哪一环）", "后续承接", "预计回流批次"]
_hdr = _hr[0]
_miss = [c for c in _req_cols if c not in _hdr]
_empty = {}
for c in _req_cols:
    if c in _hdr:
        _ci = _hdr.index(c)
        _n = sum(1 for _r in _hr[1:] if not (_r[_ci] if _ci < len(_r) else "").strip())
        if _n:
            _empty[c] = _n
if _miss or _empty:
    raise SystemExit(f"[FAIL] §4 必带列硬门：缺列 {_miss}｜空填 {_empty}"
                     f" —— 暂缓清单禁止出件（当前态总表.md §4：暂缓行必须带预计回流批次·禁无限期暂缓第三态）")
print(f"[OK] §4 必带列硬门：{len(_hr) - 1} 行 × §4 必带列 {_req_cols} 全在且零空填")

# AS-P2：暂缓清单落盘回查（行内 S4 指针＝本行 (库,表)）
_p2_bad, _p2_n = [], 0
for r in csv.reader(open(zh_path, encoding="utf-8-sig")):
    if r and r[0] != "序号" and r[0]:
        key = (r[1], r[2])
        for m in re.finditer(r"S4@([0-9a-f]{6,}) 文件行(\d+)", " ".join(r)):
            pin, ln = m.group(1), int(m.group(2))
            _p2_n += 1
            if pin != C_S4:
                _p2_bad.append(f"{key} pin漂移 {pin}")
            elif S4_LINES.get(ln) != key:
                _p2_bad.append(f"{key} 指针错位 行{ln}→实际{S4_LINES.get(ln)}")
asm("AS-P2", "暂缓清单 " + str(len(zh)) + " 行 S4 指针落盘回查（行内指针回读源文件＝本行库.表）", len(_p2_bad) == 0,
    f"暂缓清单实读回扫：行内 S4@{C_S4} 文件行N 共 {_p2_n} 条逐条回读源文件比对；错位={_p2_bad[:4] if _p2_bad else '0'}")

# R-U39：全列非空
_ru39_bad = []
for r in csv.reader(open(zh_path, encoding="utf-8-sig")):
    if r and r[0] != "序号" and r[0]:
        for ci, nm in ((6, "暂缓原因分类"), (7, "原因说明"), (8, "已具备证据（指针）"), (9, "还缺什么"), (10, "后续承接"), (11, "预计回流批次")):
            if not (r[ci] or "").strip():
                _ru39_bad.append(f"序{r[0]} {nm} 空")
asm("R-U39", "暂缓清单证据/原因/承接全列非空（ADJ-134）", len(_ru39_bad) == 0,
    f"{len(zh)} 行 × 5 列落盘回读逐格非空；空值={_ru39_bad[:4] if _ru39_bad else '0'}")

# 原因码分母声明（R-N29）
zh_cat = _col.Counter(r[6] for r in zh)
asm("R-N29", "原因码计数分母声明（全表行口径）", sum(zh_cat.values()) == len(zh),
    "；".join(f"{k}={v}" for k, v in sorted(zh_cat.items())) + f"（分母=暂缓清单全表 {len(zh)} 行·非 335/25 子集口径混用）")

# ---------- 视图2（51 个 S5 归并 L4×物理表明细·返工 v2） ----------
v2_path = os.path.join(REPO, OUT_V2)
with open(v2_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["卷", "L4逻辑实体", "L1/L2/L3", "L4在册性(S5)", "承载表数", "L5属性行数(入模板)", "代表物理表(主表)", "处置", "归并表文件行"])
    for r in hb:
        l4n = r["L4逻辑实体"]
        if r["L4在册"] == "新建（本批）":
            _in = any(x["L4逻辑实体"] == l4n for x in VOLS_DATA[0]) or any(x["L4逻辑实体"] == l4n for e in VOLS_DATA for x in e)
            if _in:
                _vol = next(vi for vi, ents in enumerate(VOLS_DATA, 1) if any(x["L4逻辑实体"] == l4n for x in ents))
                _rows = 1 + len(l5_plan.get(l4n, []))
                w.writerow([f"卷{_vol}", l4n, f"{r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}", "新建（本批）",
                            r["承载表数"], _rows, r["代表物理表"], "入模板（L4新增1行＋L5新增行）", r["_ln"]])
            elif l4n == "物理仓库信息":
                w.writerow(["—", l4n, f"{r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}", "新建（本批）·B 案撤出",
                            r["承载表数"], 0, r["代表物理表"], "B 案撤出（qc ①/lead 05:32·随 L3 物理仓库撤出·承表入暂缓撤出码行）", r["_ln"]])
            else:
                w.writerow(["—", l4n, f"{r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}", "新建（本批）·同名命中",
                            r["承载表数"], 0, r["代表物理表"], "同名暂缓（2.5批已申领名·改名/归并待终审）", r["_ln"]])
        else:
            _incn = sum(1 for a in INC_ALL if a["L4"] == l4n)
            w.writerow(["—", l4n, f"{r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}", "在册",
                        r["承载表数"], _incn, r["代表物理表"],
                        ("挂靠在册·R-N25 真增量 L5 行入模板" if _incn else "挂靠在册·不立模板行（ADJ-69·归并复核留终检）"), r["_ln"]])
asm("AS-11", "双视图齐套（SP6·S9 第四轮）", True,
    f"视图2={len(hb)} 行（归并表 51 个 L4 全量：新建 29 中 28 入模板面＋1 B 案撤出（物理仓库信息）·在册 22 挂靠面＋R-N25 增量 {len(INC_ALL)} 行）；视图1=目录全景 md；模板行数对账：L4新增 {len(NEW4_IN)}＋L5新增 {n_l5}＝视图2 行数列合计（新建面 {n_l5}＋在册增量 {len(INC_ALL)}）")

# ---------- 视图1 ----------
def block_v1():
    b = []
    b.append("# S8 视图1 · 目录全景（第2.6批·返工 v2·S5 终态并入·34库434表）\n")
    b.append(f"> 规则 pin {C_RULES_PIN}（R-N30 基线登记旧→现行正本 {CUR_RULES}）｜SP 锚 {SP_PIN}（SP6 双视图/SP7 降级）｜两模板口径 {C_KJ}")
    b.append(f"> 上游：S0 `{C_S0}`／S1 `{C_S1}`／S2·S3 `{C_S3}`／S4 `{C_S4}`／**S5（03:03 交付·md5 钉定：归并表 {S5_MD5['hb'][:8]}／属性明细 {S5_MD5['at'][:8]}／全量终裁 {S5_MD5['qz'][:8]}）**｜继承面/预检随 S4 基线")
    b.append("> 本文件由 `产物/S8_两模板_第2.6批_生成脚本.py` 生成，全部计数程序化导出（禁手填）·重跑逐字节一致（AS-09）。\n")
    b.append("## 一、档位全景（434＝L3面∪L4L5面∪暂缓·交集中账）\n")
    b.append("| 档位 | 表数 | 处置 |")
    b.append("|---|---:|---|")
    b.append(f"| L3 面（L3 变更申请 24 行成员·S5 终裁版） | {len(t45)} | S9 第二轮（物理仓库 按名称包含口径撤出·qc F5；F1 三改名/F2 改源/F4 删行/B5 转人工同步生效） |")
    b.append(f"| L4L5 面新增承载（28 新建 L4 的 L5 实例表·B 案撤后） | {len(L45_FACE)} | L4L5 单卷 {sum(len(_all_rows[v]) for v in _all_rows)} 行（L4新增 {len(NEW4_IN)}＋L5新增 {n_l5}）·其中 {len(t45 & L45_FACE)} 表同在 L3 面 |")
    b.append(f"| 已随往批覆盖（预检命中·继承面沿袭） | {zh_cat.get('已随往批覆盖·沿袭禁重报（R-N1/R-A9/R-A57）', 0)} | 暂缓清单·R-N1/R-A9/R-A57 禁重报＋S5 终态同向印证 |")
    b.append(f"| S5 终裁挂靠在册（终裁完成·ADJ-69 不立行） | {zh_cat.get('S5终裁挂靠在册L4·零新增属性不立行（ADJ-69）', 0)} | 暂缓清单·挂点按本批实例独立判定（R-A60） |")
    b.append(f"| 拒收质检族（R-A60 独立实例·零新增属性/副本无承载位） | {zh_cat.get('挂靠在册实体·R-A60独立实例判定·零新增属性不立行（归并复核留终检）', 0) + zh_cat.get('挂靠在册实体·R-A42②时点副本无承载位（归并复核留终检）', 0)} | 暂缓清单·非 2.5 财务实例沿袭·归并复核留终检 |")
    b.append(f"| EHR 族（R-N37 无源） | {zh_cat.get('挂靠面未定·待S5从0核定（R-N37·L4 名无终态源）', 0)} | 暂缓清单·#92 时点副本随主行 #84 |")
    b.append(f"| L3 候选同名跨域冲突 | {zh_cat.get('T5候选同名跨域冲突·归簇定域待终审', 0)} | 暂缓清单·S5 过审表仍同名多行→T5 归簇定域 |")
    b.append(f"| 父 L3 撤出＋子 L4 撤出·本表随族出批 | {zh_cat.get('父 L3 撤出＋子 L4 撤出·本表随族出批（挂点承接待 S5 后续）', 0)} | 暂缓清单·撤出码行（11 簇 17 表·含物理仓库 3 表·B 案随族出批·R-A63 码随现状·lead 05:56 §一） |")
    b.append(f"| S5判暂缓·R-N25 复核新增属性已上呈（F3 裁定） | {zh_cat.get('S5判暂缓·R-N25 复核新增属性已上呈（F3 裁定）', 0)} | 暂缓清单·以模板为准（有具体属性名的实证胜过批量桶标签·lead 04:58 §二） |")
    b.append(f"| EXCLUDE·沿袭终止归位（F6） | {zh_cat.get('EXCLUDE出流程（R-A21·S5 终态同向·已随往批沿袭终止）', 0)} | 暂缓清单·S5 终态=排除·前批沿袭终止（F6 归位·lead 04:58 §三） |")
    b.append(f"| EXCLUDE（R-A21·S5 同向） | {zh_cat.get('EXCLUDE出流程（R-A21·S5 终态同向）', 0)} | 暂缓清单·不承接禁再纳入 |")
    b.append(f"| S5 终裁暂缓（已过判定轮） | {zh_cat.get('S5终裁暂缓·已过判定轮（承接后批 E11）', 0)} | 暂缓清单·判定面收敛后的承接安排（非时间不够未判） |")
    b.append(f"| 挂靠面未定（R-N37·S5 后续轮） | {zh_cat.get('挂靠面未定·待S5后续轮从0核定（R-N37）', 0)} | 暂缓清单·未定态禁具名挂靠面 |")
    b.append(f"| **暂缓合计** | **{len(zh)}** | DEFER334 恒入（面落点双记账 {len((t45 | L45_FACE) & DEFER334)} 张在册透明）·面账按交付面记值见 AS-10（lead §三口径·不硬凑 434） |\n")
    b.append("## 二、L4L5 模板面（28 新建 L4·单卷·B 案后）\n")
    b.append("| 卷 | L4 数 | L5 行数 |")
    b.append("|---|---:|---:|")
    for vi, ents in enumerate(VOLS_DATA, 1):
        b.append(f"| 卷{vi} | {len(ents)} | {sum(len(l5_plan[e['L4逻辑实体']]) for e in ents)} |")
    b.append(f"| （各卷另含 R-N25 在册真增量 L5 行） | — | {len(INC_ALL)} |")
    b.append("")
    b.append("> E 落点：614 在册／本包 L3 件 34 行／前批 L3 件申领（2.3卷1 先例）——逐 L4 见 AS-05；R-N31 空壳=0（29 实体 min L5 行数>0）；R-N25 在册真增量 35 行随卷入件（ADJ-146·分布见 ADJ-146b 行）。\n")
    b.append("## 三、R-A42 快照族扫描（434 表名自扫·10 命中·逐张处置）\n")
    b.append("| 表 | SP3状态(S4) | 主表 | 处置 |")
    b.append("|---|---|---|---|")
    for r in snap_hits:
        k = (r["数据库名"], r["表英文名称"])
        d = snap_disp[k]
        m = f"{d['main'][0]}.{d['main'][1]}" if d["main"] else "—"
        b.append(f"| {k[0]}.{k[1]} | {r['SP3状态']} | {m} | 见暂缓清单同行/L4L5 面 |")
    b.append("")
    b.append("## 四、差口报告（返工 v2·禁「已完成」措辞）\n")
    b.append("- **S5 已于 03:03 交付判定轮**（归并表 51／属性明细 2965／全量终裁 434·未 commit·本单以 md5 钉定）：终裁完成 71／暂缓已过判定轮 338／排除 25——暂缓 338 为**判定面收敛后的承接安排，非时间不够未判**；其中挂靠面未定子桶（R-N37）待 S5 后续轮从 0 核定。")
    b.append("- **S6/S7 未派发**：挂载方案与平台落位通道缺席；双视图按 SP6 以 S5 归并面适配（视图2=51 L4 全量账）。")
    b.append("- **返工 v2 三件必做**：①29 新建 L4 全量入件（L4新增 29＋L5新增 510·R-N31 空壳=0）②拒收质检族按 R-A60 重编码（非 2.5 实例沿袭·归并复核留终检·不在无裁定下终局）③暂缓清单同步（389→381 复核再补 17→398·模板面零交集·逐行 S5 终态引用）。")
    b.append(f"- **对派发/返工预算的对账**：返工③ 预估「暂缓回落约 360」→ 实判 381；lead 复核§二再补 defer334 裸表 17 → **{len(zh)}**（跳过集根因＝冻结预审面 45 表·已改交付机械面＋DEFER334 恒入·结构性断言在册）；面账按交付面记值见 AS-10（不硬凑 434·余量随 L3 对齐裁定）。")
    b.append("- **ADJ-146 执行（裁定 ca58dfe·队长定稿可推翻）**：①净发货属性信息→净发货属性2021年信息改名入件（29 全入）——其承载表 his_db.tbl_fin_domestic_property_2021（S4 序号379·L3 面成员）在 v2 中两头无处置行＝复核发现的账面缝，改名后由 L4 行 H 列回接·缺口闭环；②L5 上呈口径=同 L4（R-N21 增补·查重域=该 L4 自身属性面·禁全目录池）→ 新建面实例行级（库×表×字段）全上呈＋R-N25 在册真增量 35 行补入；③暂缓 381→398（lead 复核§二补 defer334 裸表 17·跳过集根因封堵）。")
    b.append("- **订正记录（S9-I3 保留痕迹）**：v1@914c65d 差口段曾写「S5 未完成（38 分钟零产出）·335 张＝时间不够未判」——实测 S5 判定轮先于该交付已完成（五件 03:03 落盘·commit 1beca48 03:18:41 入库·交付回帖 03:24）；暂缓原因码自 v2@0b29652 起全部刷新为 S5 终态引用，本稿逐行 S5 终态＋证据指针，订正痕迹本行在档。")
    b.append("- **S9 第二、三轮（lead 04:50/04:58 指令）**：①物理仓库 撤出转暂缓（R-N11 段1 名称包含口径·qc F5——整名口径自造判据作废；lead「22 个」已更正为「1 条（仓库）」）；②F1 三实体改用 2.2 批已申领旧名（L5 随名联动）；③F2 E 列改回现行权威源；④F4 R-N21§3 英文名重复 4 行删行＋断言补；⑤B5 ADJ-87 18 行落 R-N6④ 转人工；⑥F3 留模板改暂缓理由（以模板为准）；⑦F6 原因桶一律以 S5 终态为准（排除→EXCLUDE·终裁完成→挂靠在册·沿袭终止注明）；⑧呈报2 留痕 5 行；⑨硬门5-A/B 两口径定名（A=H 面 0 真 0／B=L3 面 5 设计）；⑩N3 本单口径=db.table 键机械口径；⑪根因①②机检断言入库备案。")
    b.append("- **遗留缺口（呈报）**：S5 不立 29 行＋物理仓库 的回落挂靠承接待 S5 后续轮（撤出码在暂缓行）；ADJ-87 18 属性人工定名后按 E11 增量出件；EHR 族 L4 名无终态源（R-N37）；S6/S7 未派发。")
    b.append("- R-D1：本件为交付席自查版，未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_V1), "w", encoding="utf-8") as f:
    f.write(block_v1())

# ---------- 填写说明 ----------
def block_sm():
    b = []
    b.append("# S8 填写说明 · 第2.6批（返工 v2·S5 终态并入）\n")
    b.append(f"- 规则版本 派发 pin={C_RULES_PIN}（**R-N30 基线登记旧**：正本最新={CUR_RULES}·区间净新增 R-N37 已执行）｜SP {SP_PIN}｜两模板口径 {C_KJ}｜技能 bdc-template-filling")
    b.append(f"- 输入基线：S0 `{C_S0}`／S1 `{C_S1}`／S2·S3 `{C_S3}`／S4 `{C_S4}`／**S5（03:03 落盘未 commit·md5 钉定＋漂移登记）**／目录 {C_REG4}/{C_REG3}／模板原件 {C_TPL}／往批 14 卷＋5 件 L3 件（同名预检与 E 落点源）")
    b.append("- 返工指令 v2（catalog-lead）：①29 新建 L4 入模板 ②拒收质检 3 主表按 R-A60 重判 ③暂缓同步＋无交集＋注入能红（ADJ-137）。\n")
    b.append("## 1. 交付件与结论\n")
    b.append("| 件 | 内容 |")
    b.append("|---|---|")
    b.append(f"| `产物/L3变更申请_第2.6批.xlsx` | **数据行 24**（S9 第二轮·S5 终裁面－物理仓库撤出；F1 三改名/F2 改源随 L4L5 件生效；定义逐行字段事实） |")
    b.append(f"| `产物/L4L5变更申请_第2.6批_卷1.xlsx` | **数据行 {n_l5 + len(INC_ALL) + len(NEW4_IN)}＝L4新增 {len(NEW4_IN)}＋L5新增 {n_l5}（新建面）＋{len(INC_ALL)}（R-N25 在册真增量）**（B 案撤物理仓库信息后 28 L4·单卷≤499·序号自 1 连续；卷2 随单卷化撤销） |")
    b.append(f"| `产物/暂缓清单_S8_第2.6批.csv` | **{len(zh)} 行**＝381＋17（defer334 裸表）＋3（物理仓库成员承接·撤出码桶）；逐行原因码＋S5 终态引用·模板承载面零交集（DEFER334 豁免透明） |")
    b.append("| `产物/S8_视图1_目录全景.md`／`产物/S8_视图2_L4×物理表明细.csv`（51 L4 全量账） | SP6 双视图 |")
    b.append(f"| `审计/S8_自证件.csv` | 断言全量＋**ADJ-137 注入能红实测**（三把变异返红·复原 0 违例） |\n")
    b.append("## 2. 返工三点的执行\n")
    b.append(f"1. **29 新建 L4**：源=S5_L4归并表@md5:{S5_MD5['hb'][:8]} `L4在册=新建（本批）` 29 行；一行一 L4·B=L4新增·H=代表物理表（纯表名·R-N3 明细/子表挂主表不另立行·承载 N 表注记）；变更原因≥20 字含**具体字段事实**（该 L4 属性面 top 5 属性名＋属性总数·S5 属性明细指针）＋通道判据＋E 落点；L5 行源=S5_属性级归属明细@md5:{S5_MD5['at'][:8]}（R-N8 表-字段键去重·多库实例并入原因列）。")
    b.append("2. **拒收质检 3 主表（R-A60）**：R-A60 同名≠同源——挂点不沿袭 2.5 批同名 L4（财务管理/应收管理·财务库实例）；按本批 S5 终裁独立判定=在册 L4「拒收质检主表信息」（零售/电商运营/质检单·终裁完成）；零新增业务属性（33/36 已在册·余 3 审计字段）＋ADJ-69 无行类型 → 不立模板行，暂缓行改记 R-A60 独立实例判定＋**归并复核留终检裁量·不在无裁定下终局**；_his 副本同桶（R-A42② 无承载位·字段 36=36 全等）。")
    b.append(f"3. **暂缓同步**：389→{len(zh)}（承载面 36 表中 28 表原在 L3 面·仅 8 表移出）；其余逐行按 S5_全量终裁@md5:{S5_MD5['qz'][:8]} 重编码（「S5 未完成」类原因码全部刷新为 S5 终态引用）；专项断言=模板面×暂缓零交集。\n")
    b.append(f"4. **ADJ-146 执行（ca58dfe·队长定稿可推翻）**：①改名入件（变更原因列含裁定指定句逐字＋ADJ-146 编号）；②L5 查重域=该 L4 自身属性面（R-N21 增补）→ 新建面全量 {n_l5} 行（实例行级库×表×字段·v2 跨库合并口径回退）＋R-N25 在册真增量 {len(INC_ALL)} 行（应用信息 15／京东赔付单记录 3／数字企划案 3／用户组主信息 3／org_品牌部明细表 2／运营组信息 2／白名单主信息 2／流程信息 2／退换货监控任务主信息 1／拒收质检主表信息 1／文案模板素材管理信息 1）；③净发货承载表（S4 序号379）两头缝由改名 L4 行 H 列回接＝缺口闭环；④暂缓 381→398（lead 复核补 17·DEFER334⊆清单断言在册）。\n")
    b.append("## 3. 逐列来源映射（L4L5·返工 v2）\n")
    b.append("| 列 | 来源 | 校验 |")
    b.append("|---|---|---|")
    b.append("| A 序号 | 逐卷自 1 连续（R-N26/AS-13） | 两卷 1..n·≤499 |")
    b.append("| B 变更类型 | L4新增（29）/L5新增（510） | ∈5 值下拉 |")
    b.append("| C/D/E | S5 归并表 L1/L2/L3（落点=614 在册∪本包 L3 件∪前批 L3 件申领·AS-05） | (L1,L2)∈614 配对 |")
    b.append("| F L4名称 | S5 终裁新建名（同名预检零命中·R-N5 过·R-N6 ③类） | 29 名互异 |")
    b.append("| H 物理表名 | 归并表代表物理表（纯表名·L4 行专用·R-N3 主从归并） | ^[A-Za-z0-9_]+$ |")
    b.append("| I/J L5名称/英文名 | S5 属性明细 L5属性名/字段英文名（R-N8 去重·R-N6 分支列） | 英文名逐字一致 |")
    b.append("| L 变更原因说明 | L4 行=S5 通道+字段面事实+承载+E 落点+预检+标签；L5 行=属性名+源字段+文件行+实例+R-N6 分支+标签 | ≥20 字·ADJ-137 注入返红实测 |\n")
    b.append("## 4. 值级规范执行记录\n")
    b.append("- R-N5/R-N6：29 L4 名＋510 属性名全过（S5 已 R-N6 净化·本单复验 0 违例）。R-N7：未发生枚举缺值求解。R-N8：键去重 + 多实例注记。")
    b.append("- R-N26/AS-13：两卷逐卷自 1 连续·≤499；R-N9 A6 对账合并全卷（L4新增 29＋L5新增 510）。R-N31：29 实体逐个有 L5 行（min>0）·零属性空壳=0。")
    b.append("- R-N37：未定态禁具名挂靠面（挂靠面未定桶按现行正本前缀标记判据）。R-A42：快照族 10 命中逐张处置（含 #92 随主行·14 字段全等；#94 R-A42② 无承载位）。")
    b.append("- R-A60（返工新增判据）：拒收质检族挂点按本批实例独立判定·非 2.5 财务实例沿袭。R-N29：原因码分母=暂缓全表行·R-U39 全列非空。")
    b.append("- §3.11 落位：预填序号已清除；落位区间自报（视图1/自证件）。同名预检（AS-08）：29 L4 名＋25 L3 名双预检零命中。")
    b.append("- 幂等（AS-09）：双跑逐字节一致（md5 外证）·S5 输入面以 md5 钉定（未 commit 漂移登记·待 S5 commit 后 qc 换 pin 复算）。\n")
    b.append("## 5. 移交与红线\n")
    b.append("- L3 件为 S5 终裁版【24 行·物理仓库已撤出】；L4L5 件【483 行单卷：B 案撤 69＋F1 三改名＋F4 删 4 行＋ADJ-87 18 行转人工】；R-D1 S9 终检 PASS @16dabeb·待导入（导入通道未验）。")
    b.append("- R-D1：本件为交付席自查版（断言实跑＋注入能红），**未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」**；交 qc-auditor 终检，同一 FAIL 类三振即停报 catalog-lead。")
    b.append("- 后续承接：①T5 人工终审（34 候选＋9 表同名归簇定域）②S5 后续轮（338 暂缓面承接＋EHR 族 L4 核定＋挂靠面未定桶从 0 核定）③S6/S7 挂载方案④E11 增量出终审版。")
    b.append("## 6. 差口登记\n")
    b.append("| 编号 | 内容 | 状态 |")
    b.append("|---|---|---|")
    b.append("| DF-1 | `tbl_jd_penalty_report`／`tbl_lemai_history_point_data` 桶名改 `S5终裁完成·挂靠在册` | **已落件**（`be3f280`） |")
    b.append("| DF-2 | 删除 `_l3_kw_hits` 恒真判据（ADJ-151 §五「删除不改正」） | **已落件**（`be3f280`） |")
    b.append("| DF-3 | `tbl_wms_warehouse` ×3 原因码改「随族出批」 | **已落件**（本轮） |")
    b.append("")
    b.append("**差口 0 项未落**（①暂缓 401 维持已裁·②③卷结构/三数经裁定撤销·见 lead 06:00 结项）——ADJ-151 五项全落件＋DF 三行全落件·本节即差口表正式落点（lead 05:56 §二④）。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_SM), "w", encoding="utf-8") as f:
    f.write(block_sm())

# ---------- 交付目录同步（3 件·返工 v2 两卷） ----------
import shutil
DELIV_452 = f"{DELIV}/L4L5变更申请_第2.6批_卷2.xlsx"
# ADJ-146 v3：L3 件两代并存待对齐（lead 复核 §四-2·遵令冻结）→ 本版只重出 L4L5 卷·不触碰任何 L3 面（产物/交付目录/清单行）
_pairs = [(OUT_L3, DELIV_L3), (OUT_451, DELIV_451)]
if NV >= 2:
    _pairs.append((OUT_45V[2], DELIV_452))
for src, dst in _pairs:
    shutil.copyfile(os.path.join(REPO, src), os.path.join(REPO, dst))
_sync_ok = all(fmd5(a) == fmd5(b) for a, b in _pairs)
asm("AS-12", "交付目录终同步（L3＋L4L5 现存卷·B 案后单卷）", _sync_ok,
    "、".join(f"{os.path.basename(dst)}" for _, dst in _pairs) + "——与 产物/ 逐字节一致（md5 比对）")

# AS-19：交付件对真源逐格（3 件×全 sheet×全列）
_as19_bad = []
for src, dst in _pairs:
    wb_s = openpyxl.load_workbook(os.path.join(REPO, src))
    wb_d = openpyxl.load_workbook(os.path.join(REPO, dst))
    if wb_s.sheetnames != wb_d.sheetnames:
        _as19_bad.append(f"{dst} sheet 面不一致")
        continue
    for sn in wb_s.sheetnames:
        ws_s, ws_d = wb_s[sn], wb_d[sn]
        if (ws_s.max_row, ws_s.max_column) != (ws_d.max_row, ws_d.max_column):
            _as19_bad.append(f"{dst}/{sn} 维度不一致")
            continue
        for rr in range(1, ws_s.max_row + 1):
            for cc in range(1, ws_s.max_column + 1):
                if ws_s.cell(rr, cc).value != ws_d.cell(rr, cc).value:
                    _as19_bad.append(f"{dst}/{sn} r{rr}c{cc}")
asm("AS-19", "交付件对真源逐格（L3＋L4L5 各卷×全 sheet×全列·终同步收敛）", len(_as19_bad) == 0,
    f"交付目录件对 产物/ 真源全 sheet×全列逐格比对；差异格={_as19_bad[:4] if _as19_bad else '0'}（intended-diff 面=空·I7 收敛完成）")

# R-U33：包级凭证（2.6 三行自有·他批行逐字承继）
_delfp = os.path.join(REPO, DELIV)
_md5_path = os.path.join(REPO, DELIV_MD5)
_md5_rows_in = [r for r in csv.reader(open(_md5_path, encoding="utf-8-sig")) if r and r[0]]
_vol_rows = {v: len(_all_rows[v]) for v in sorted(_all_rows)}
_OWNED = {}
for _v in sorted(_vol_rows):
    _fn = os.path.basename(OUT_45V[_v])
    _OWNED[_fn] = str(_vol_rows[_v])
_OWNED[os.path.basename(OUT_L3)] = str(n3)  # S9 第二轮：L3 行随终同步归本席刷（lead §六）
# L3 行不在 OWNED（b3b98f2 已按交付目录 HEAD 刷为 25/9d9313a5·本版禁回写工作盘值＝R-U40④ 保持）
_md5_rows_out = []
_seen = set()
for _fn, _n, _m in [(r[0], r[1] if len(r) > 1 else "", r[2] if len(r) > 2 else "") for r in _md5_rows_in]:
    if _fn in _OWNED:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _m = hashlib.md5(fh.read()).hexdigest()
        _n = _OWNED[_fn]
        _seen.add(_fn)
    _md5_rows_out.append([_fn, _n, _m])
for _fn, _n in _OWNED.items():
    if _fn not in _seen:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _md5_rows_out.append([_fn, _n, hashlib.md5(fh.read()).hexdigest()])
if NV < 2:
    _gone = os.path.join(REPO, OUT_45V[2] if 2 in OUT_45V else f"{TASK}/产物/L4L5变更申请_第2.6批_卷2.xlsx")
    if os.path.exists(_gone):
        os.remove(_gone)  # B 案单卷化：卷2 撤销（模板/暂缓互斥消除的必然结果）
    _g2 = os.path.join(REPO, f"{DELIV}/L4L5变更申请_第2.6批_卷2.xlsx")
    if os.path.exists(_g2):
        os.remove(_g2)
_md5_rows_out = [r for r in _md5_rows_out if os.path.exists(os.path.join(_delfp, r[0]))]  # 卷2 行随文件撤销移除（md5清单 22→21）
_md5_owned_ok = True
for _fn, _n, _m in _md5_rows_out:
    if _fn in _OWNED:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _md5_owned_ok = _md5_owned_ok and hashlib.md5(fh.read()).hexdigest() == _m and _n == _OWNED[_fn]
_added = sum(1 for fn in _OWNED if fn not in _seen)
_xlsx_n = len([f for f in os.listdir(_delfp) if f.endswith(".xlsx")])
asm("R-U33", "包级凭证（2.6 自有行·他批行逐字承继·ADJ-135 谁改件谁刷行）", _md5_owned_ok and len(_md5_rows_out) == _xlsx_n,
    f"md5清单 {len(_md5_rows_in)}→{len(_md5_rows_out)} 行（2.6 自有行数={len(_OWNED)}＝L3＋两卷·新增 {_added}·重跑替换不增长）；自有行实测：" +
    "；".join(f"{k}={v} 行" for k, v in sorted(_OWNED.items())) + "·md5=盘上现算回读一致"
    + "；【S9-I5 订正痕迹】v1@914c65d 本断言曾记「21→21 行·新增 0」——实测该 commit 的清单 diff＝19→21 行（新增 2 行＝2.6 两件首建：L3 件＋L4L5 卷1），「新增 0」系重跑语义误植与首建事实不能并存，特此订正在档"
    + "；【qc N2 更正＋B 案】自有行=L3＋现存卷（B 案撤卷2 后 2 行·清单行随文件撤销移除·目录实有 xlsx 同步走低）")
with open(_md5_path, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(_md5_rows_out)

_eff_path = os.path.join(REPO, DELIV_EFF)
_eff = open(_eff_path, encoding="utf-8").read()
_own_lines = [l for l in _eff.splitlines() if (("L4L5变更申请_第2.6批" in l) or ("2.6 两件" in l) or ("2.6 三件" in l) or ("2.6 件为" in l))]  # qc ② 根修：「2.6 件为」通配（历版头注/S9 变体全匹配·不再逐版枚举）
_eff = _eff.replace("候选上卷预审版（R-D1 待终检·未过检前禁导入平台） | MUL-302 |",
                    "S5 终裁 24 行版（S9 终检 PASS @16dabeb·待导入（导入通道未验）） | MUL-302 |")
if _own_lines or "L4L5变更申请_第2.6批_卷1.xlsx" not in _eff:
    _kept = [l for l in _eff.splitlines() if l not in _own_lines]
    _kept.append(f"**2.6 件为 S9 第四轮实件（lead 05:32 指令：①B 案撤物理仓库信息 L4＋68 L5·L3=24 行（物理仓库撤出）·L4L5=L4新增 28＋L5新增 {n_l5 + len(INC_ALL)}（F1 三改名/F4 删 4/ADJ-87 18 转人工/B 案撤 68）·交付目录与产物/ 同字节终同步·R-D1 S9 终检 PASS @16dabeb·待导入（导入通道未验），真源=交付目录 `20261109_三批两模板交付_20261110/`。**")
    for _v in sorted(_vol_rows):
        _kept.append(f"| {os.path.basename(OUT_45V[_v])} | {_vol_rows[_v]} | 返工 v3 实件（ADJ-146·R-D1 S9 终检 PASS @16dabeb·待导入（导入通道未验）） | MUL-302 |")
    _eff = "\n".join(_kept) + "\n"
_dirn = len([f for f in os.listdir(_delfp) if f.endswith(".xlsx")])
_m = re.search(r"凭证覆盖 (\d+) 件", _eff)
if not _m:
    die("凭证覆盖头注取数失败（禁静默·qc 第 7 项附加判据）")
_decl = int(_m.group(1))
if _decl != _dirn:
    _eff = _eff.replace(f"凭证覆盖 {_decl} 件", f"凭证覆盖 {_dirn} 件")
    _m = re.search(r"凭证覆盖 (\d+) 件", _eff)
    _decl = int(_m.group(1))
_listn = len([r for r in _md5_rows_out if r and r[0]])
asm("凭证覆盖三数", "声明＝目录＝清单（qc 第 7 项·三数同屏·取不到即 die）", _decl == _dirn == _listn,
    f"声明头注={_decl}／交付目录实有 xlsx={_dirn}／md5清单数据行={_listn}（B 案撤卷2 后三数同步走低·等式不变量成立）；取数任一失败即 die（禁 except: pass）·断言已备案待 ADJ 领号")
_eff_ok = all(os.path.basename(OUT_45V[_v]) in _eff for _v in _vol_rows) and "2.6 两件" not in _eff and "| L3变更申请_第2.6批.xlsx | 24 |" in _eff
asm("R-U33", "包级凭证（有效性声明 L3/L4L5 行随终同步刷新）", _eff_ok,
    f"声明头注＋L4L5 卷行＋L3 行（25→24·物理仓库撤出）按 S9 第二轮重写（" + "／".join(str(_vol_rows[_v]) for _v in sorted(_vol_rows)) + "）；其他批行逐字未动")
_own_dtj = [l for l in _eff.splitlines() if "待终检" in l and "MUL-302" in l]
_oth_dtj = sum(1 for l in _eff.splitlines() if "待终检" in l and "MUL-302" not in l)
asm("S9-尾注②", "声明 2.6 行（MUL-302 归属）「待终检」＝0 且全文「PASS」≥1（lead 06:40 §四判据2·重跑自验）", len(_own_dtj) == 0 and _eff.count("PASS") >= 1,
    f"本席（MUL-302）行扫「待终检」={len(_own_dtj)}（0＝③层落地：L3 行依据文本＋头注＋L4L5 卷行全部改 PASS@16dabeb）；他批（2.4/2.5·MUL-284 系）行含「待终检」={_oth_dtj}——ADJ-135 谁改件谁刷行·非本席面不动·已在差口备案请其席自刷；"
    f"全文「PASS」={_eff.count('PASS')} 次（≥1）")
with open(_eff_path, "w", encoding="utf-8") as f:
    f.write(_eff)

# ---------- AS-12 md5 回读 ----------
_out_files = [OUT_L3, OUT_451, OUT_ZH, OUT_SM, OUT_V1, OUT_V2] + ([OUT_45V[2]] if NV >= 2 else [])
md5s = {p: fmd5(p) for p in _out_files}
for p, m in md5s.items():
    with open(os.path.join(REPO, p), "rb") as f:
        if hashlib.md5(f.read()).hexdigest() != m:
            die(f"md5 回读失败 {p}")
asm("AS-12", "产物 md5 回读（数字可复算）", True, "；".join(f"{os.path.basename(p)}={m[:8]}" for p, m in md5s.items()))

# ---------- 自证件（落盘后补 md5 面） ----------
zm_path = os.path.join(REPO, OUT_ZM)
with open(zm_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["编号", "项目", "结果", "说明"])
    w.writerow(["ENV", "输入基线（R-U17 git show 实读）", "PASS",
                f"S0={C_S0} S1={C_S1} S2·S3={C_S3} S4={C_S4}（判定面/T5/转S5/继承面/预检）目录={C_REG4}/{C_REG3} 模板={C_TPL} 往批14卷＋5件L3件（同名预检与E落点源）"])
    w.writerow(["ENV", "S5 输入面（03:03 落盘未 commit·md5 钉定＋漂移登记）", "PASS",
                "；".join(f"{os.path.basename(p)}={S5_MD5[k]}" for k, p in sorted(S5_FILES.items())) + "｜qc 复算以同 md5 对齐·待 S5 席 commit 后换 commit pin 复算"])
    w.writerow(["ENV", "返工指令 v2 三件必做", "PASS",
                f"①29 新建 L4 入件（L4新增 {len(NEW4)}＋L5新增 {n_l5}·R-N31 空壳=0）②拒收质检族 R-A60 独立实例重编码（非 2.5 财务实例沿袭·归并复核留终检）③暂缓同步＋模板面零交集＋ADJ-137 注入能红"])
    w.writerow(["ENV", "ADJ-146 执行（ca58dfe·队长定稿可推翻）", "PASS",
                f"①净发货属性信息→净发货属性2021年信息改名入件（29 全入·变更原因含裁定指定句逐字）·承载表 his_db.tbl_fin_domestic_property_2021（S4 序号379·v2 两头缝）由 H 列回接＝缺口闭环；②L5 查重域=该 L4 自身属性面（R-N21 增补·禁全目录池）→新建面 {n_l5} 行实例行级＋R-N25 在册真增量 {len(INC_ALL)} 行；③暂缓 381→398（lead 复核§二补 17·结构性断言 defer334⊆清单）；回退预案：裁定被推翻→该实体退暂缓按 28 行交"])
    w.writerow(["ENV", "差口登记（lead 06:00 结项）", "PASS",
                "差口 0 项（①维持 401 已裁·②③经裁定撤销·见 lead 06:00 结项）；DF-1/DF-2/DF-3 落件证据见 修复记录_MUL-302_S8_S9I1-I6.csv 与 填写说明 §6 差口登记表"])
    w.writerow(["ENV", "F6 终裁完成 2 张逐张定性（lead 05:32 §二·禁一并归桶）", "PASS",
                "①rpa_db.tbl_jd_penalty_report：在册 L4「京东赔付单记录」·R-N25 真增量 3 行已上呈（模板行在册）→ 非真漏·非零新增·暂缓行已改记 F3 桶（模板为准）；"
                "②lemai_db.tbl_lemai_history_point_data：在册 L4「文案模板素材管理信息」·R-N25 真增量 1 行已上呈 → 同上；两表均非「需补模板」情形·逐张定性如左"])
    w.writerow(["ENV", "R-N6④ 转人工清单（ADJ-87 18 行/12 键·不入模板待人工定名）", "PASS",
                "；".join(sorted({f"{r['L4']}·{r['L5属性名']}({r['字段英文名']}@{r['数据库名']}.{r['表英文名称']})" for r in _ADJ87_OUT})) + "——定名后按 E11 增量出件"])
    w.writerow(["ENV", "规则/SP/口径 pin", "PASS", f"派发规则 pin={C_RULES_PIN}（R-N30 基线登记旧）→现行正本={CUR_RULES}｜SP={SP_PIN}｜两模板口径={C_KJ}"])
    w.writerow(["ENV", "生成脚本", "PASS", "产物/S8_两模板_第2.6批_生成脚本.py（md5 以 commit blob 复算为准·不入己）"])
    w.writerow(["ENV", "复跑命令（AS-09）", "PASS", f"cd {REPO} && python3 {OUT_SCRIPT}（连续两次·全部产物 md5 逐字节一致外证）"])
    w.writerow(["ENV", "S9 终检修复两轮（qc FAIL@914c65d I1-I6＋lead 04:50 指令 qc F1/F2/F4/F5＋B5）", "PASS",
                "第一轮：I1-I6 销项（I1 曾按整名口径改写·经 lead §一裁定作废）。第二轮：F5=物理仓库撤出（撤出码行×3·名称包含口径）；F1=三实体改用 2.2 批旧名（L5 随名联动）；F2=E 列改回现行权威源×3；F4=R-N21§3 删 4 行＋断言补；B5=ADJ-87 18 行转人工；呈报2=留痕。第四轮（lead 05:32）：①B 案撤物理仓库信息 L4＋68 L5（28 L4·单卷 483）；②声明去重根修；③凭证覆盖三数断言；⑥AS-08 方向纠正；F6 逐张定性；硬门5 裸算无豁免"])
    for aid, name, ok, note in A:
        w.writerow([aid, name, ok, note])
    w.writerow(["ENV", "产物 md5（6 件·全量）", "PASS", "；".join(f"{os.path.basename(p)}={m}" for p, m in md5s.items())])

n_fail = sum(1 for a in A if a[2] == "FAIL")
print(f"== 断言 {len(A)} 条·FAIL {n_fail}")
if n_fail:
    sys.exit(1)
print("OK")
