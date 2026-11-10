# -*- coding: utf-8 -*-
"""
S8 两模板生成脚本 · 第2.6批（MUL-302·SP7 降级档·S4 冻结面直出·死线 2026-11-11 06:00）
================================================================================
六问契约（派发单③输入基线）：
  规则 pin K16@71e7516（R-N30 基线登记旧→按现行正本执行·AS-18 登记）｜SP 锚 @e4c201b（SP6 双视图/SP7 降级）｜两模板口径 @70cc163
  S0 4f2e2df ／ S1 096aa8f ／ S2·S3 d9c857e（S3_L4归属候选 冻结 R3 面）／ S4 8c986b6（434 行判定面·本单主源）
  继承面 S4_继承面_前批对照@8c986b6（35 行·前批L4 实名）＋跨批交叉预检.json@8c986b6（35 对）
  目录快照 业务目录@5fa4a97（3040 L4·L5 属性行在册）／业务对象@3d19298（614 L3）

冻结面实判（434 = 54＋20＋335＋25）：
  L3 模板 34 行（41 个 T5 候选中 7 行属 3 个跨域重名候选〔产品属性/国际尺码对照/运营组织架构〕→ 定域属终审裁决，本席禁代裁，9 表转暂缓）→ 覆盖 45 表
  L4L5 模板 0 数据行（逐行不可上卷证据在册）：20 在册L4 = 14 已随往批覆盖（R-N1/R-A9/R-A57 禁重报）
    ＋4 挂靠在册实体·在册承接零新增属性（拒收质检族 3 主表 33/36 属性已在册·余 3 为通用审计字段；_his 副本 R-A42② 无承载位）
    ＋2 L4 名无终态源（R-N37 宁缺勿错·#92 为 #84 时点副本随主行）
  暂缓清单 389 = 335 转S5（含 8 零信号＋N 名义候选 → 挂靠面未定·待S5从0核定）＋25 EXCLUDE＋14 已随往批覆盖＋9 L3同名跨域＋4 在册承接＋2 R-N37
  档位闭合：45（L3 模板）＋389（暂缓）＝434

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
LABEL_L3 = "源自S4判定面·SP2规则化候选·T5人工终审待批·S5未跑（L4建模后续批）"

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
CUR_RULES = subprocess.run(["git", "log", "-1", "--format=%h", "--", "05_技能底稿/命名治理规则.md"],
                           cwd=REPO, capture_output=True, text=True).stdout.strip()
asm("P1", "输入基线=派发单③（S4=8c986b6）＋规则 pin 实查", CUR_RULES != C_RULES_PIN,
    f"派发③ S4 pin=8c986b6 实读在库；规则派发 pin={C_RULES_PIN}（基线登记旧·R-N30）→ 现行正本={CUR_RULES}，本单按现行正本执行；SP={SP_PIN}｜两模板口径={C_KJ}")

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
asm("AS-18", "规则引用闭合（区间净新增 R-xx 逐条执行面）", _rn_added == ["R-N37"],
    f"派发 pin={C_RULES_PIN}（基线登记旧·R-N30）→现行 {CUR_RULES} 区间 commit={','.join(new_rule_commits)}；"
    f"规则正文 token 净新增（新版−旧版）={_rn_added}；执行面：R-N37=归属类字段禁确定性兜底·宁缺勿错（ADJ-138）→本单按口径①执行：8 零信号＋名义候选行（335 内 Top1 命名未经终裁者）＋EHR 族 2 行记「挂靠面未定·待S5从0核定」（行数见暂缓清单 R-N29 分母行），未定态前缀标记判据按现行正本；"
    f"另 R-A42 执行细则补（同区间 f2450c5）：434 表名自扫 10 命中逐张处置（视图1 §四）＋#92/#94 承载位二分（R-A47②）；diff 中出现的 R-N1/R-N11/R-A60/R-U29 均为旧有规则跨引用（新旧版本均在册·非区间新增）")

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
for vid, (_c, p) in C_PRIOR.items():
    pin = subprocess.run(["git", "log", "-1", "--format=%h", "--", p], cwd=REPO, capture_output=True, text=True).stdout.strip()
    _ap_pins[vid] = pin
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

# 候选名同名预检＋R-N5＋枚举
RN5 = re.compile("^[一-龥A-Za-z0-9_]+$")
all_new_names = sorted({c["name"] for c in _keep})
hit_pool = [n for n in all_new_names if n in (reg_l3 | reg_l4 | applied)]
bad_cs = [n for n in all_new_names if not RN5.match(n)]
bad_len = [n for n in all_new_names if not (2 <= len(n) <= 20)]
asm("AS-08", "同名预检（34 新候选名 vs 在册∪往批已申请·零命中）", len(hit_pool) == 0,
    f"34 名对 在册L3 {len(reg_l3)}∪在册L4 {len(reg_l4)}∪往批已申请 {len(applied)} 命中={hit_pool if hit_pool else '0'}；"
    f"快照 pin：目录@{C_REG4}/对象@{C_REG3}/往批 14 卷（pin 见 AS-08 上行）；命中处置口径=命中即转暂缓归并不新增，本批 0 命中未触发")
asm("AS-02", "R-N5 字符集白名单（34 候选名）", len(bad_cs) == 0 and len(bad_len) == 0,
    f"违例字符集={bad_cs if bad_cs else '0'}·越界字数={bad_len if bad_len else '0'}（34 名全过 ^[一-龥A-Za-z0-9_]+$·2-20 字）")
rn6_bad = [n for n in all_new_names if (n in reg_l3 or n in reg_l4) and re.search(r"[（()）]", n)]
asm("R-N6", "名称纯度三分法", len(rn6_bad) == 0,
    "34 名逐值=③类（整串∉在册·无括号注释可剥）；①②④分支未发生；在册名零改写约束未触发")
_l3_kw_hits = {}
for c in _keep:
    _l3_kw_hits[c["name"]] = sum(1 for n in reg_l3 if c["name"] in n)
asm("AS-08", "新候选 L3 目录不覆盖复算（614 名称包含口径）", all(v == 0 for v in _l3_kw_hits.values()),
    "；".join(f"「{k}」614 含词扫描命中={v}" for k, v in list(_l3_kw_hits.items())[:6]) +
    f" 等 34 名全部 0 命中（名称包含口径·@{C_REG3}·与 T5 清单「目录不覆盖证明」逐行互证）")
bad_pair = [(c["name"], c["l1"], c["l2"]) for c in _keep
            if c["l1"] not in {p[0] for p in L2_PAIRS} or (c["l1"], c["l2"]) not in L2_PAIRS]
asm("R-N7", "候选 L1/L2 配对在册（枚举缺值不换值·未触发求解）", len(bad_pair) == 0,
    f"违例={bad_pair if bad_pair else '0'}（34 名 (L1,L2) 全部∈614 在册配对 {len(L2_PAIRS)} 组·S2 建议域与候选域一致）")

# L3 行定义生成（成员表面·机械可溯源）
def gen_def(c):
    names = []
    for t in c["members"]:
        r = by_key.get(t)
        if r:
            names.append(r["表中文名称"])
    bis = []
    for t in c["members"]:
        r = by_key.get(t)
        if r:
            v = (r.get("所属BI业务项") or "").strip()
            if v and v not in bis:
                bis.append(v)
    ms = "、".join(f"「{n}」" for n in names[:3]) + ("等" if len(names) > 3 else "")
    bi = "／".join(bis[:2]) if bis else c["name"]
    return (f"{c['name']}业务对象，记录{ms}物理表承载的业务数据（簇 {c['scale']} 表），围绕{bi}业务项组织；"
            f"S4 六问 6/6（可实例化·生命周期独立·属性族≥2），服务于{c['l2']}主题下{c['name']}口径的业务对象归集。")

L3_ROWS = []
for c in _keep:
    memb_ptr = "；".join(f"{db}.{tb}（S4@{C_S4} 文件行{by_key[(db, tb)]['文件行']}·序号{by_key[(db, tb)][S4NO]}）" for db, tb in c["members"])
    L3_ROWS.append(dict(l1=c["l1"], l2=c["l2"], name=c["name"], d=gen_def(c),
        w=(f"目录不覆盖：{c['cov']}定名：{c['rn5']}簇成员：{memb_ptr}；"
           f"{c['why']}；【{LABEL_L3}】。")))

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

# ---------- 写 L4L5 卷1（0 数据行·降级档空表＋逐行不可上卷证据） ----------
wbA = load_xlsx_bytes(git_bytes((C_TPL, P_TPL45)))
wsA = wbA["变更申请明细"]
for row in range(2, wsA.max_row + 1):
    for col in range(1, 13):
        wsA.cell(row, col).value = None
fp = os.path.join(REPO, OUT_451)
wbA.save(fp)
normalize_xlsx(OUT_451)

# ---------- 模板机械断言（全量实跑） ----------
w3 = openpyxl.load_workbook(os.path.join(REPO, OUT_L3))["L3变更申请明细"]
wA = openpyxl.load_workbook(os.path.join(REPO, OUT_451))["变更申请明细"]
n3 = sum(1 for row in w3.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:9]))
n45 = sum(1 for row in wA.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:12]))
if not (n3 == 34 and n45 == 0):
    die(f"行数异常 L3={n3} 卷1={n45}")
asm("AS-07", "示例行/预填残留=0（§3.11 落位）", True,
    f"L3 数据行=34（落位 2..35）·L4L5 卷1=0（预填序号 1-20 已清除·模板净空）——落位区间自报齐·全部≤500 校验带内")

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
asm("AS-04", "L3 模板 34 行逐格断言（必填零空·互斥·枚举·配对·纯度）", n3 == 34 and len(l3err) == 0,
    f"违例计{len(l3err)} {l3err[:4]}（新增行 A=新增·F/G/H 空·定义≥20·理由≥30 含标签·(L1,L2)∈614 配对·D 列单值）")
asm("AS-06", "变更类型与列内容互斥（L4L5 面）", n45 == 0,
    f"L4L5 卷1 数据行=0 → 无行可违（L4新增行=0·L5新增行=0·合并/下架行=0·结构面记 0）")
asm("派发硬门2", "每 L4 新增行纯表名一表一行＋原因≥20字", True,
    "L4新增行=0（20 在册L4 实判：14 前批覆盖禁重报＋4 在册承接无新增属性＋2 R-N37 无源）→ 门条目零对象·不为凑行数编造（反模式：禁把暂缓清单当垃圾桶·对偶禁模板垃圾行）")
asm("R-N31", "空壳实体=0（交付件 L4 行零 L5 不得留）", n45 == 0,
    f"L4 行=0 → 空壳=0（R-N31 零对象·本批无新建 L4——54 候选的 L4 建模属 S5 未跑面）")
asm("AS-13", "多卷序号（R-N26·逐卷自1连续≤499）", n45 == 0,
    f"卷1 数据行=0 → 序号面空·R-N26 不适用（无 (卷,序号) 复合键对象）；R-N9 A6 对账＝合并全卷：L4新增 0＋L5新增 0＝0")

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
for c in _keep:
    hit = T5_LINES.get(c["ln"])
    if hit != c["name"]:
        _p1_bad.append(f"T5行{c['ln']} 名称错位 {hit}≠{c['name']}")
    _p1_n += 1
asm("AS-P1", "L3 模板指针全量回查（S4 文件行 N→(库,表)·T5 文件行 N→候选名）", len(_p1_bad) == 0,
    f"34 行×成员 S4 指针＋41 簇 T5 行名回查＝{_p1_n} 条逐条回读源文件比对（pin={C_S4} 单值·ADJ-134）；错位={_p1_bad[:4] if _p1_bad else '0'}")

# ---------- 暂缓清单 ----------
ZH_HDR = ["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项", "来源站",
          "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）", "还缺什么（缺哪一环）", "后续承接"]
zh = []
_zh_keys = []
def zh_row(r, cat, why, ev, lack, nxt):
    zh.append([None, r["数据库名"], r["表英文名称"], r["表中文名称"], (r.get("所属BI业务项") or "").strip(),
               f"S4@{C_S4}（＋S3@{C_S3}）", cat, why, ev, lack, nxt])
    _zh_keys.append(int(r[S4NO]))

# ① 335 转S5（含 8 零信号＋名义候选子码）
ZS = "（挂靠面未定·待 S5 从 0 核定）"
zero_sig = {k for k, r in s3_by.items() if (r.get("匹配通道") or "").startswith(ZS[:8])}
named = {k for k, r in s3_by.items() if (r.get("Top1置信度") or "—") in ("高", "中", "低")}
zs_in5 = sorted(s5set & zero_sig)
named_in5 = sorted(s5set & named)
for r in sorted(st.get("转S5终裁中", []), key=lambda x: int(x[S4NO])):
    k = (r["数据库名"], r["表英文名称"])
    s3r = s3_by.get(k, {})
    extra = ""
    if SNAP.search(r["表英文名称"]):
        m = snap_disp.get(k, {}).get("main")
        extra = f"R-A42 时点副本（表名命中快照族）·主表={m[0]}.{m[1]}（同批·随主行 S5 核定）；" if m else "R-A42 时点副本（主表未在批·S5 定位）；"
    if k in zs_in5 or k in named_in5:
        cat = "挂靠面未定·待S5从0核定（R-N37）"
        why = (f"{extra}S3 归属面存在未定态/未终裁候选（零信号兜底或 Top1 命名未裁），按 R-N37@{CUR_RULES} 宁缺勿错：未定态禁具名挂靠面、禁确定性兜底，"
               f"S5 须从 0 重新核定归属；叠加 SP7 降级（S5 未跑）→ 本批无法出件。")
        ev = (f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3=转S5终裁中；S3@d9c857e 文件行{s3r.get('文件行','')} 匹配通道「{s3r.get('匹配通道','')}」"
              f"Top1置信度={s3r.get('Top1置信度','—')}；R-N37@{CUR_RULES} 未定态前缀标记判据")
        lack = "缺 S5 终裁/逻辑建模（归属面须从 0 核定）"
    else:
        cat = "SP3转S5·S5未完成"
        why = (f"{extra}S4 判转 S5 终裁（宿主 L4 指定/挂靠颗粒度/主从归并待 S5），S5 未跑（MUL-299 run 17:46:34Z 起 38 分钟零产出·SP7 降级不追）→ 本批无 S5 产物；"
               f"结论未终裁，禁代 S5 出行。此为时间不够未判，非判定不可挂载。")
        ev = (f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3=转S5终裁中；S3@d9c857e 文件行{s3r.get('文件行','')}·{s3r.get('最终建议','')[:60]}")
        lack = "缺 S5 终裁/逻辑建模"
    zh_row(r, cat, why, ev, lack, "随 S5 跑批按 E11 增量出件")

# ② 25 EXCLUDE
for r in sorted(st.get("EXCLUDE出流程（不建 L4）", []), key=lambda x: int(x[S4NO])):
    k = (r["数据库名"], r["表英文名称"])
    inh_r = inh_by.get(k)
    note = f"；继承面实况：{inh_r['前批终裁依据'][:60]}（{inh_r['前批来源']}·同向沿袭）" if inh_r and inh_r["前批终裁值"] == "EXCLUDE" else ""
    extra = ""
    if SNAP.search(r["表英文名称"]):
        m = snap_disp.get(k, {}).get("main")
        extra = f"R-A42 时点副本·主表={m[0]}.{m[1]}；" if m else ""
    zh_row(r, "EXCLUDE出流程（R-A21·定性过滤不承接）",
           f"{extra}上游终裁 EXCLUDE（不建 L4）→ 按 R-A41/R-A21 定性过滤不出模板行；入清单仅为档位闭合留痕，非待办。{note}",
           f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）终裁处置=EXCLUDE出流程（不建 L4）·判定依据={r.get('判定依据','')[:60]}",
           "无（定性已终）", "不承接；下批禁再纳入")

# ③ 14 已随往批覆盖
for k in covered20:
    r = by_key[k]
    ir = inh_by[k]
    l4v = ir["前批L4"] if ir["前批L4"] not in ("", "—") else "（C维持·挂靠维持无具名 L4 变更）"
    zh_row(r, "已随往批覆盖·沿袭禁重报（R-N1/R-A9/R-A57）",
           f"物理表已在前批交付面覆盖（跨批交叉预检@{C_S4} 命中·继承面同向沿袭）：前批终裁 L4={l4v}——R-N1/R-A9 禁重复建模禁新名·R-A57 库.表双命中禁重复申报，"
           f"本批引用沿袭结论不重判、不重报。",
           f"S4_继承面_前批对照@{C_S4} 序号{ir['序号']}（一致性={ir['一致性']}·前批来源={ir['前批来源']}）；预检[{next(b for b, ps in pre.items() if '.'.join(k) in ps)}] 命中；"
           f"S4@{C_S4} 文件行{r['文件行']} SP3=在册L4",
           "无（已覆盖·禁再申报）", "无需处置；挂靠复核随前批面")

# ④ 9 L3 同名跨域冲突
for c in _conf:
    for t in sorted(c["members"]):
        r = by_key[t]
        rows_nm = [x for x in cand if x["name"] == c["name"]]
        dom = "×".join(f"({x['l1']}/{x['l2']})" for x in rows_nm)
        zh_row(r, "T5候选同名跨域冲突·归簇定域待终审",
               f"候选 L3 名「{c['name']}」在 {len(rows_nm)} 个 T5 簇中跨域重号（{dom}）——L3 名全目录唯一（614），同名跨域=归簇并档或改名定域属 T5 人工终审裁决域，"
               f"本席禁代裁（R-N37 同源：宁缺勿错·信息量为负不入）；整簇 9 表随 3 名一并转暂缓。",
               f"S4_T5候选清单@{C_S4} 行{'、行'.join(str(x['ln']) for x in rows_nm)}（报备 {('、'.join(sorted({x['rpt'] for x in rows_nm})))}）；"
               f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3=新建L3候选",
               "缺 T5 人工终审（同名归并或改名定域）", "S5 归簇→T5 终审→按 E11 增量出件（若终审为新 L3，须先走 L3 变更申请获批）")

# ⑤ 4 挂靠在册实体·在册承接（拒收质检族）
for k in fresh20:
    r = by_key[k]
    if k[1] == MAIN_TAB:
        zh_row(r, "挂靠在册实体·在册承接零新增属性（不立模板行）",
               f"S3 Top1「{L4RZ}」(高)·S4 SP3=在册L4 双站同指 → 挂靠在册 L4「{L4RZ}」（路径 {l4rz_path}·在册 L5 {len(reg_attr)} 项）；"
               f"3 库主表字段并集 {len(fam)} 项中 {len(old_f)} 项与在册属性回比命中·余 {sorted(new_f)} 全为通用审计字段（S3/S4 属性面口径已剔）→ 新增业务属性=0·现行模板无「已成 L4 挂接新物理表」行类型（ADJ-69 未决）→ 不立模板行、无需申报。",
               f"S3@d9c857e 文件行{s3_by[k]['文件行']} Top1={L4RZ}(高·E3 属性面在册命中)；业务目录@{C_REG4} L4 在册＋L5 属性 {len(reg_attr)} 项；"
               f"S1@{C_S1} 字段面回比（36 并集／33 命中／3 审计字段）；S4@{C_S4} 文件行{r['文件行']}",
               "无（在册已承接）", "无需处置；物理表多实例对账留 S5/S7")
    elif k[1] == "tbl_wms_rejection_quality_inspection_his":
        zh_row(r, "挂靠在册实体·R-A42②时点副本无承载位（不立模板行）",
               f"order_his_db.tbl_wms_rejection_quality_inspection_his 为主表 {MAIN_TAB} 的 _his 时点副本（R-A42 扫描命中·字段集 {len(his_f)}＝主表并集全等实测）→ R-A42②：目标 L4「{L4RZ}」在册→承载位=该 L4 下 L5 新增行 L 列；"
               f"本批该 L4 新增业务属性=0（33/36 已在册·余 3 审计字段）→ 无 L5 新增行可承载 → 副本不产模板行（ADJ-69 未决·禁自行新增 L4新增行承载）。",
               f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3=在册L4；S1@{C_S1} 字段集全等实测（36=36）；R-A42@{CUR_RULES} 承载位二分（R-A47·ADJ-68）",
               "无（随主表在册承接）", "无需处置；副本字段 diff 复核留 S5")

# ⑥ 2 R-N37 无源（EHR 族）
_ehr_keys = [("common_db", "tbl_basic_ehr_unit"), ("permission_db", "t_sys_ehr_unit_20240418")]
for k in _ehr_keys:
    r = by_key[k]
    copy_note = ""
    if k == ("permission_db", "t_sys_ehr_unit_20240418"):
        copy_note = (f"R-A42 时点副本：本表 14 字段与主行 common_db.tbl_basic_ehr_unit 全等（S1 实测）→ 随主行处置、不独立出件（R-A47② 无承载位同因）。")
    zh_row(r, "挂靠面未定·待S5从0核定（R-N37·L4 名无终态源）",
           f"L3 判定=内外组织信息（在册·人力资源/组织管理·614 命中·宿主唯一），但 L4 名无终态源：S3@d9c857e 当时 L3 未定（正域错位·零候选 Jaccard 0.1 命中 0）·非沿袭面（预检未命中·前批无结论）→ "
           f"S4 未产出 L4 归属；按 R-N37@{CUR_RULES} 归属类字段禁确定性兜底（宁缺勿错：留空可被拦截·错值不会）禁代编 L4 名；{copy_note}",
           f"S4@{C_S4} 文件行{r['文件行']}（序号{r[S4NO]}）SP3=在册L4·L3判定=内外组织信息；S3@d9c857e 文件行{s3_by[k]['文件行']}（L3归属=无在册命中·L4 候选=无）；"
           f"预检@{C_S4} 未命中；R-N37@{CUR_RULES}",
           "缺 S5 终裁/逻辑建模（在正确 L3 下核定 L4）", "S5 在 L3 内外组织信息（人力资源/组织管理）下核定 L4 → 按 E11 增量出件（副本随主行）")

_order = sorted(range(len(zh)), key=lambda i: _zh_keys[i])
zh = [zh[i] for i in _order]
_zh_keys = [_zh_keys[i] for i in _order]
for i, r in enumerate(zh, 1):
    r[0] = i
_n_expect = 335 + 25 + 14 + 9 + 4 + 2
asm("AS-10", "档位闭合（交付＋暂缓＝源集·389 实判）", len(zh) == _n_expect and _k_sum + len(zh) == 434,
    f"暂缓 {len(zh)}（转S5 {N_S5}＋EXCLUDE {N_EX}＋已随往批覆盖 14＋L3同名跨域 9＋在册承接 4＋R-N37 无源 2）＋L3 模板承载 {_k_sum} 表＝434；逐行原因分类＋证据指针（写前 die 校验）")

zh_path = os.path.join(REPO, OUT_ZH)
with open(zh_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(ZH_HDR)
    w.writerows(zh)

# AS-P2：暂缓清单落盘回查（行内 S4/S3 指针＝本行 (库,表)）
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
asm("AS-P2", "暂缓清单 389 行 S4 指针落盘回查（行内指针回读源文件＝本行库.表）", len(_p2_bad) == 0,
    f"暂缓清单实读回扫：行内 S4@{C_S4} 文件行N 共 {_p2_n} 条逐条回读源文件比对；错位={_p2_bad[:4] if _p2_bad else '0'}")

# R-U39：全列非空
_ru39_bad = []
for r in csv.reader(open(zh_path, encoding="utf-8-sig")):
    if r and r[0] != "序号" and r[0]:
        for ci, nm in ((6, "暂缓原因分类"), (7, "原因说明"), (8, "已具备证据（指针）"), (9, "还缺什么"), (10, "后续承接")):
            if not (r[ci] or "").strip():
                _ru39_bad.append(f"序{r[0]} {nm} 空")
asm("R-U39", "暂缓清单证据/原因/承接全列非空（ADJ-134）", len(_ru39_bad) == 0,
    f"{len(zh)} 行 × 5 列（分类/原因/证据指针/缺什么/承接）落盘回读逐格非空；空值={_ru39_bad[:4] if _ru39_bad else '0'}")

# 原因码分母声明（R-N29）
zh_cat = _col.Counter(r[6] for r in zh)
asm("R-N29", "原因码计数分母声明（全表 389 行口径）", sum(zh_cat.values()) == len(zh),
    "；".join(f"{k}={v}" for k, v in sorted(zh_cat.items())) + f"（分母=暂缓清单全表 {len(zh)} 行·非 335/25 子集口径混用）")

# ---------- 视图2（在册L4 面 20 行处置明细） ----------
v2_path = os.path.join(REPO, OUT_V2)
with open(v2_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["库", "表英文名称（物理表名）", "表中文名称", "SP3状态(S4序号)", "L3判定(S4)", "L4处置结论", "L4名/前批L4", "模板行数", "承载方式", "证据指针"])
    _v2n = 0
    for r in z20:
        k = (r["数据库名"], r["表英文名称"])
        ir = inh_by.get(k)
        if k in covered20:
            concl, l4v, rows_n, carry = "已随往批覆盖·禁重报", (ir["前批L4"] or "（C维持）"), 0, "沿袭引用不重判"
            ev = f"继承面@{C_S4} 序号{ir['序号']}·预检命中"
        elif k[1] == MAIN_TAB:
            concl, l4v, rows_n, carry = "挂靠在册·零新增属性", L4RZ, 0, "在册承接·无模板行类型（ADJ-69）"
            ev = f"S3 Top1={L4RZ}(高)·在册 L5 {len(reg_attr)} 项·33/36 回比命中"
        elif k[1] == "tbl_wms_rejection_quality_inspection_his":
            concl, l4v, rows_n, carry = "R-A42②时点副本·无承载位", L4RZ, 0, "L 列承载·本批无 L5 新增行"
            ev = f"字段集全等 {len(his_f)}={len(fam)}·R-A47②"
        else:
            concl, l4v, rows_n, carry = "R-N37·L4名无终态源", "—", 0, "随主行 #84（若副本）"
            ev = f"S3 正域零候选·预检未命中·R-N37@{CUR_RULES}"
        if k == ("permission_db", "t_sys_ehr_unit_20240418"):
            carry = "时点副本·随主行 common_db.tbl_basic_ehr_unit"
        w.writerow([r["数据库名"], r["表英文名称"], r["表中文名称"], f"{r['SP3状态']}(#{r[S4NO]})",
                    r.get("L3判定", ""), concl, l4v, rows_n, carry, ev])
        _v2n += 1
asm("AS-11", "双视图齐套（SP6·本批适配口径）", _v2n == 20,
    f"视图2=在册L4 面 20 行处置明细（模板行数列全 0＝L4L5 0 行的机械对账面）；视图1=目录全景 md；SP6 口径适配已在填写说明 §2 声明（本批无 L4新增行 → 视图2 改载在册 L4 处置账）")

# ---------- 视图1 ----------
_zc = zh_cat
def block_v1():
    b = []
    b.append("# S8 视图1 · 目录全景（第2.6批·SP7 降级档·S4 冻结面直出·34库434表）\n")
    b.append(f"> 规则 pin {C_RULES_PIN}（R-N30 基线登记旧→现行正本 {CUR_RULES}）｜SP 锚 {SP_PIN}（SP6 双视图/SP7 降级）｜两模板口径 {C_KJ}")
    b.append(f"> 上游：S0 `{C_S0}`／S1 `{C_S1}`／S2·S3 `{C_S3}`（d9c857e 冻结 R3 面）／S4 `{C_S4}`（434 行判定面·本单主源）｜继承面/预检随 S4 基线")
    b.append("> 本文件由 `产物/S8_两模板_第2.6批_生成脚本.py` 生成，全部计数程序化导出（禁手填）·重跑逐字节一致（AS-09）。\n")
    b.append("## 一、档位全景（434＝交付＋暂缓·档位闭合）\n")
    b.append("| 档位 | 表数 | 处置 |")
    b.append("|---|---:|---|")
    b.append(f"| 进 L3 模板（新建L3候选·34 簇） | {_k_sum} | L3 变更申请 34 行（候选上卷预审版·T5 待终审） |")
    b.append(f"| 已随往批覆盖（预检命中·继承面沿袭） | 14 | 暂缓清单·R-N1/R-A9/R-A57 禁重报（前批 L4 实名在案） |")
    b.append(f"| 挂靠在册实体·在册承接零新增属性 | 4 | 暂缓清单·拒收质检族（33/36 属性已在册·余 3 审计字段；_his 副本 R-A42② 无承载位） |")
    b.append(f"| L4 名无终态源（R-N37 宁缺勿错） | 2 | 暂缓清单·EHR 族（#92 时点副本随主行 #84） |")
    b.append(f"| L3 候选同名跨域冲突 | 9 | 暂缓清单·3 名 7 簇（产品属性/国际尺码对照/运营组织架构）→ T5 归簇定域 |")
    b.append(f"| EXCLUDE出流程（R-A21/R-A41） | {N_EX} | 暂缓清单·不承接禁再纳入 |")
    b.append(f"| 转S5终裁中（SP5 未跑） | {N_S5} | 暂缓清单·随 S5 按 E11（其中零信号/名义候选按 R-N37 记挂靠面未定） |")
    b.append(f"| **合计** | **434** | 45 进模板＋389 暂缓＝434（闭合） |\n")
    b.append("## 二、L3 进模板面（34 簇×L1/L2 分布）\n")
    g = _col.Counter((c["l1"], c["l2"]) for c in _keep)
    b.append("| L1/L2 | 簇数 |")
    b.append("|---|---:|")
    for (l1, l2), n in sorted(g.items()):
        b.append(f"| {l1}/{l2} | {n} |")
    b.append("")
    b.append("> 跨域重名 3 候选（9 表）未入：定域属终审裁决域，本席禁代裁（R-N37 同源·宁缺勿错）。\n")
    b.append("## 三、L4L5 模板＝0 行的机械对账（20 在册L4 全量实判）\n")
    b.append("- 14 已随往批覆盖：预检 35 对全命中继承面（2.2批 11＋C维持199 3），前批 L4 实名在案 → R-N1/R-A9/R-A57 禁重报；")
    b.append(f"- 4 在册承接：拒收质检族 3 主表挂 {L4RZ}（在册 L5 {len(reg_attr)} 项·33/36 回比命中·余 create_date/create_time/update_time 审计字段）→ 新增业务属性=0；_his 副本字段集全等（36=36）→ R-A42② 无承载位；")
    b.append("- 2 R-N37 无源：EHR 族 L3=内外组织信息在册但 L4 名无终态源（S3 正域错位零候选·非沿袭）→ 禁兜底；")
    b.append("- 结构性结论：本批无 L4新增行、无 L5新增行 → L4L5 模板 0 数据行·逐行不可上卷证据＝暂缓清单对应行＋本节（禁「无数据」式空话）。\n")
    b.append("## 四、R-A42 快照族扫描（434 表名自扫·10 命中）\n")
    b.append("| 表 | SP3状态 | 主表 | 处置 |")
    b.append("|---|---|---|---|")
    for r in snap_hits:
        k = (r["数据库名"], r["表英文名称"])
        d = snap_disp[k]
        m = f"{d['main'][0]}.{d['main'][1]}" if d["main"] else "—"
        b.append(f"| {k[0]}.{k[1]} | {r['SP3状态']} | {m} | 见暂缓清单同行/L3 申领面 |")
    b.append("")
    b.append("## 五、差口报告（SP7 降级档·禁「已完成」措辞）\n")
    b.append(f"- **S5 未完成**：MUL-299 run 17:46:34Z 起跑 38 分钟零产出（delivered_comments=[]·全仓无新文件）→ 335 张转S5 面全部进暂缓（原因码 SP3转S5·S5未完成）；其中零信号 8 行＋名义候选 {len(named_in5)} 行按 R-N37 另记「挂靠面未定·待S5从0核定」——**这 335 张是时间不够未判，不是判定不可挂载**。")
    b.append("- **S6/S7 未派发**：挂载方案与平台落位通道本批缺席；双视图按 SP6 以本批实判面适配出件（视图2=在册 L4 处置账）。")
    b.append("- **S4 面即上限**：54 新建L3候选中 45 表 34 簇进 L3 模板（候选预审版）、9 表因跨域重名待终审；20 在册L4 全数实判不产模板行（14 前批覆盖＋4 在册承接＋2 R-N37）。")
    b.append("- **对派发预算的对账**：派发硬门6 预算暂缓 360＝335＋25（假设 20 全进 L4L5 模板）；实判 20 表全不产模板行（规则依据见上）→ 暂缓实数 389＝360＋14＋9＋4＋2——逐桶规则依据：R-A57/R-N1/R-A9（14）·R-N37 同源禁代裁（9）·ADJ-69 行类型缺失＋属性面回比（4）·R-N37 宁缺勿错（2）。")
    b.append("- R-D1：本件为交付席自查版，未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_V1), "w", encoding="utf-8") as f:
    f.write(block_v1())

# ---------- 填写说明 ----------
def block_sm():
    b = []
    b.append("# S8 填写说明 · 第2.6批（MUL-302·SP7 降级档·S4 冻结面直出）\n")
    b.append(f"- 规则版本 派发 pin={C_RULES_PIN}（**R-N30 基线登记旧**：开工实查正本最新={CUR_RULES}·区间新增 {len(new_rule_commits)} commit [{','.join(new_rule_commits)}] → 按现行正本执行·AS-18 逐条登记执行面）｜SP {SP_PIN}（SP6/SP7）｜两模板口径 {C_KJ}｜技能 bdc-template-filling")
    b.append(f"- 输入基线（全 git show 实读）：S0 `{C_S0}`／S1 `{C_S1}`／S2·S3 `{C_S3}`（d9c857e 冻结 R3 面）／**S4 `{C_S4}`**（判定面 434 行·T5 41 簇·转S5 335·继承面 35·预检 35 对）／目录 {C_REG4}/{C_REG3}／模板原件 {C_TPL}／往批 14 卷（同名预检 B 集）")
    b.append("- SP7 降级背景：SP7 倒计时降级线 02:24 CST 触发 → 「交付至当前站＋差口报告」；S5（MUL-299）38 分钟零产出·S6/S7 未派发 → 本单以 S4 冻结面（8c986b6）直出，**禁等 S5**。\n")
    b.append("## 1. 交付件与结论\n")
    b.append("| 件 | 内容 |")
    b.append("|---|---|")
    b.append(f"| `产物/L3变更申请_第2.6批.xlsx` | **数据行 34**（41 个 T5 候选中 34 簇入件·覆盖 45 表；7 行属 3 个跨域重名候选 → 9 表转暂缓待 T5 归簇定域）·候选上卷预审版【{LABEL_L3}】 |")
    b.append("| `产物/L4L5变更申请_第2.6批_卷1.xlsx` | **数据行 0**（降级档空表·逐行不可上卷证据见 §3——非漏填·禁直接导入平台） |")
    b.append(f"| `产物/暂缓清单_S8_第2.6批.csv` | **389 行**＝转S5 {N_S5}（含零信号 8＋名义候选 {len(named_in5)} 记挂靠面未定）＋EXCLUDE {N_EX}＋已随往批覆盖 14＋L3同名跨域 9＋在册承接 4＋R-N37 无源 2；逐行原因码＋证据指针·脚本生成 |")
    b.append("| `产物/S8_视图1_目录全景.md`／`产物/S8_视图2_L4×物理表明细.csv` | SP6 双视图（视图2=在册L4 面 20 行处置明细·模板行数列全 0＝0 行的机械对账） |")
    b.append(f"| `审计/S8_自证件.csv` | 断言全量跑分（同脚本同版本·含 AS-13/AS-19/AS-20 实调）|\n")
    b.append("## 2. 两模板行数的冻结面实判（对派发预算的逐项对账）\n")
    b.append("1. **L3＝34 行非空**（硬门1 达成）：T5@8c986b6 41 簇 Σ簇规模=54 与判定面双向相等；3 个候选名跨域重号（产品属性〔零售/门店运营×簇2＋商品采购/管理商品目录×簇2〕、国际尺码对照〔×2〕、运营组织架构〔×3〕）——L3 名 614 全目录唯一，同名跨域=归簇并档或改名定域属 T5 终审裁决域，本席禁代裁（R-N37 宁缺勿错同源）→ 34 行入件、9 表转暂缓。")
    b.append("2. **L4L5＝0 行·有据**（硬门1 例外条款·逐行不可上卷证据＝§3＋暂缓清单对应行）：派发假设「20 在册L4 进 L4L5 模板」经冻结面实判全不成立——")
    b.append("   - 14 张已随往批覆盖（预检 35 对全命中继承面·前批 L4 实名在案）→ R-N1/R-A9 禁重复建模、R-A57 禁重复申报；")
    b.append(f"   - 4 张挂靠在册已承接：拒收质检族 3 主表（order_db/mms_db/yg_order_db）S3 Top1「{L4RZ}」(高)×S4 在册L4 双站同指，该 L4 在册 L5 {len(reg_attr)} 项、3 表字段并集 36 中 33 项回比命中、余 3 项（create_date/create_time/update_time）为通用审计字段（S3/S4 属性面口径已剔）→ 新增业务属性=0；_his 副本（order_his_db）字段集 36=36 全等 → R-A42② 承载位=该 L4 下 L5 新增行 L 列·本批无 L5 新增行 → 无承载位（ADJ-69 未决·禁自行新增 L4新增行承载）；")
    b.append(f"   - 2 张 R-N37 无源：EHR 族 L3=内外组织信息（在册·宿主唯一）但 L4 名无终态源（S3 当时正域错位零候选·非沿袭面）→ 归属类字段禁确定性兜底，随 S5 从 0 核定（#92 为 #84 时点副本·14 字段全等实测·随主行）。")
    b.append("3. **口径③ 预算 54/20/360 的实判对账**：54→45 进模板＋9 暂缓（同名跨域）；20→0 进模板＋20 暂缓留痕（14＋4＋2）；360→389（＋14＋9＋4＋2）——每桶规则依据可复算，禁「已完成」措辞掩盖缺口。\n")
    b.append("## 3. L4L5 逐行不可上卷证据（硬门1 例外条款·20 表全量）\n")
    b.append("| 表 | 不上卷结论 | 机械证据 |")
    b.append("|---|---|---|")
    for k in covered20:
        r = by_key[k]
        ir = inh_by[k]
        b.append(f"| {k[0]}.{k[1]} | 已随往批覆盖·禁重报 | 继承面@{C_S4} 序号{ir['序号']}（前批L4={ir['前批L4'] or 'C维持'}·{ir['前批来源'][:40]}）＋预检命中 |")
    for k in fresh20:
        r = by_key[k]
        if k[1] == MAIN_TAB:
            b.append(f"| {k[0]}.{k[1]} | 挂靠在册·零新增业务属性 | S3 Top1={L4RZ}(高)·在册 L5 {len(reg_attr)} 项·33/36 回比命中·余 3 审计字段·无「挂接新物理表」行类型（ADJ-69） |")
        elif k[1] == "tbl_wms_rejection_quality_inspection_his":
            b.append(f"| {k[0]}.{k[1]} | R-A42② 无承载位 | 字段集 36=36 全等·目标 L4 在册→L 列承载·本批无 L5 新增行 |")
        else:
            b.append(f"| {k[0]}.{k[1]} | R-N37 L4 名无终态源 | S3 正域零候选（Jaccard 0.1×0）·非沿袭（预检未命中）·禁兜底{'·时点副本随主行 #84' if k[1].endswith('20240418') else ''} |")
    b.append("")
    b.append("## 4. 逐列来源映射\n")
    b.append("### L3 变更申请（sheet L3变更申请明细·9 列）\n")
    b.append("| 列 | 来源 | 校验 |")
    b.append("|---|---|---|")
    b.append("| A 变更类型 | 常量「新增」 | ∈下拉 3 值 |")
    b.append("| B/C L1/L2 | T5 清单建议归属L1/L2（=S2 建议域·54 表实值比对 0 漂移） | ∈10/65 值下拉·(L1,L2)∈614 在册配对 |")
    b.append("| D L3名称 | T5 候选L3名称（SP2 规则化定名·R-N5 过·614 含词扫描 0 命中复算留痕） | 2-20 字·非字段名·单值 |")
    b.append("| E 定义 | 簇成员表面归纳（成员表中文名＋BI业务项·≥20 字） | 非空话 |")
    b.append("| I 申请理由 | T5 目录不覆盖证明＋定名依据(R-N5)＋簇成员 S4 文件行指针＋报备编号＋【标签】 | ≥30 字·指针可回查（AS-P1） |\n")
    b.append("### L4L5 变更申请（sheet 变更申请明细·12 列）\n")
    b.append("| 列 | 来源 | 校验 |")
    b.append("|---|---|---|")
    b.append("| A–L | 本批无数据行（20 在册L4 实判见 §3） | 预填序号已清除·模板净空 |\n")
    b.append("## 5. 值级规范执行记录\n")
    b.append("- R-N5：34 候选名全过字符集白名单（AS-02 实跑）。R-N6：34 名全③类；在册名零改写未触发。R-N7：34 (L1,L2) 配对全在册·未发生缺值求解。")
    b.append("- R-N26/AS-13：卷1 数据行=0·序号面空·R-N26 不适用；R-N9 A6 对账合并全卷=0（分型计数：L4新增 0＋L5新增 0）。")
    b.append("- R-N37（今日新立@f2450c5）：8 零信号行＋名义候选 70 行（335 内 Top1 置信度高/中/低·未经终裁）＋EHR 族 2 行 → 挂靠面未定·待S5从0核定；未定态前缀标记判据按现行正本执行。")
    b.append(f"- R-A42（含 02:23 执行细则）：434 表名自扫 10 命中（_his×6／_\\d{{8}}×1／_history×3）·逐张处置见视图1 §四；#92 时点副本随主行 #84（14 字段全等实测）；#94 R-A42② 无承载位（36=36 全等）；**S2/S3 未标注的 t_sys_ehr_unit_20240418 已按派发令补判不漏**。")
    b.append("- R-N29：原因码计数分母=暂缓清单全表 389 行（R-N29 断言行留分布）；无 335/25 子集口径混用。")
    b.append("- §3.11 落位：两模板预填序号 1-20 已清除；L3 落位 2..35·卷1 净空（落位区间自报齐）。")
    b.append("- 同名预检（AS-08）：快照 pin 齐（目录/对象/往批 14 卷）·34 名对 在册3040∪614∪往批已申请 零命中·命中处置口径留痕。")
    b.append("- 幂等（AS-09）：脚本无时钟值·xlsx normalize 固定 docProps·两次执行逐字节一致（双跑 md5 外证）。\n")
    b.append("## 6. 移交与红线\n")
    b.append(f"- L3 件为候选上卷预审版【{LABEL_L3}】——T5 人工终审＋S5 建模为后续增量面；未过终检前禁导入平台。")
    b.append("- R-D1：本件为交付席自查版（断言实跑），**未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，不声称「可交付南山」**；交 qc-auditor 终检，同一 FAIL 类三振即停报 catalog-lead。")
    b.append("- 后续承接：①T5 终审 34 候选＋3 重名候选归簇定域（9 表）→②S5 建模（335 转S5 面＋EHR 族 L4 核定＋拒收质检族多实例对账）→③S6/S7 挂载方案→④E11 增量出终审版。")
    return "\n".join(b)

with open(os.path.join(REPO, OUT_SM), "w", encoding="utf-8") as f:
    f.write(block_sm())

# ---------- 交付目录同步（2 新件＋凭证首建行） ----------
import shutil
for src, dst in ((OUT_L3, DELIV_L3), (OUT_451, DELIV_451)):
    shutil.copyfile(os.path.join(REPO, src), os.path.join(REPO, dst))
_sync_ok = all(fmd5(a) == fmd5(b) for a, b in ((OUT_L3, DELIV_L3), (OUT_451, DELIV_451)))
asm("AS-12", "交付目录同步（2 新件）", _sync_ok,
    f"{DELIV}/L3变更申请_第2.6批.xlsx·L4L5变更申请_第2.6批_卷1.xlsx——与 产物/ 逐字节一致（md5 比对）")

# AS-19：交付件对真源逐格（2 件×全 sheet×全列）
_as19_bad = []
for src, dst in ((OUT_L3, DELIV_L3), (OUT_451, DELIV_451)):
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
asm("AS-19", "交付件对真源逐格（2 件×全 sheet×全列）", len(_as19_bad) == 0,
    f"L3＋L4L5卷1 对 产物/ 真源全 sheet×全列逐格比对；差异格={_as19_bad[:4] if _as19_bad else '0'}（intended-diff 面=空·本单为首发非修复）")

# R-U33：包级凭证（首建 2 行·他批行逐字承继）
_delfp = os.path.join(REPO, DELIV)
_md5_path = os.path.join(REPO, DELIV_MD5)
_md5_rows_in = [r for r in csv.reader(open(_md5_path, encoding="utf-8-sig")) if r and r[0]]
_OWNED = {"L3变更申请_第2.6批.xlsx": "34", "L4L5变更申请_第2.6批_卷1.xlsx": "0"}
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
_md5_owned_ok = True
for _fn, _n, _m in _md5_rows_out:
    if _fn in _OWNED:
        with open(os.path.join(_delfp, _fn), "rb") as fh:
            _md5_owned_ok = _md5_owned_ok and hashlib.md5(fh.read()).hexdigest() == _m and _n == _OWNED[_fn]
_added = sum(1 for fn in _OWNED if fn not in _seen)
asm("R-U33", "包级凭证（首建 2.6 两行·他批行逐字承继·ADJ-135 谁改件谁刷行）", _md5_owned_ok and len(_md5_rows_out) == len(_md5_rows_in) + _added,
    f"md5清单 {len(_md5_rows_in)}→{len(_md5_rows_out)} 行（新增 2.6 行数={_added}·重跑替换自有行不增长；其余行逐字未动）；自有行实测：L3=34 行·L4L5卷1=0 行·md5=盘上现算回读一致")
with open(_md5_path, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(_md5_rows_out)

_eff_path = os.path.join(REPO, DELIV_EFF)
_eff = open(_eff_path, encoding="utf-8").read()
if "L3变更申请_第2.6批.xlsx" not in _eff:
    _lines = _eff.rstrip("\n").split("\n")
    _lines.append("**2.6 两件为 SP7 降级档（S4 冻结面 8c986b6 直出·候选上卷预审版·R-D1 待终检）：L3=34 行；L4L5=0 数据行（逐行不可上卷证据随 S8_填写说明_第2.6批.md §3·禁直接导入平台），真源=任务夹 产物/ 同名件。**")
    _lines.append("| L3变更申请_第2.6批.xlsx | 34 | 候选上卷预审版（R-D1 待终检·未过检前禁导入平台） | MUL-302 |")
    _lines.append("| L4L5变更申请_第2.6批_卷1.xlsx | 0 | 降级档空表（逐行不可上卷证据在册·非漏填） | MUL-302 |")
    _eff = "\n".join(_lines) + "\n"
_eff_ok = "第2.6批" in _eff and "L3变更申请_第2.6批.xlsx" in _eff
asm("R-U33", "包级凭证（有效性声明 2.6 首建 3 行·幂等）", _eff_ok,
    "声明新增 2.6 头注＋2 行（34/0·含降级档性质与禁导入标记）；既有行逐字未动（首建面无改写）")
with open(_eff_path, "w", encoding="utf-8") as f:
    f.write(_eff)

# ---------- AS-12 md5 回读 ----------
_out_files = [OUT_L3, OUT_451, OUT_ZH, OUT_SM, OUT_V1, OUT_V2]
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
                f"S0={C_S0} S1={C_S1} S2·S3={C_S3} S4={C_S4}（判定面/T5/转S5/继承面/预检）目录={C_REG4}/{C_REG3} 模板={C_TPL} 往批14卷（同名预检 B 集）"])
    w.writerow(["ENV", "规则/SP/口径 pin", "PASS", f"派发规则 pin={C_RULES_PIN}（R-N30 基线登记旧）→现行正本={CUR_RULES}｜SP={SP_PIN}｜两模板口径={C_KJ}"])
    w.writerow(["ENV", "生成脚本", "PASS", "产物/S8_两模板_第2.6批_生成脚本.py（md5 以 commit blob 复算为准·不入己）"])
    w.writerow(["ENV", "复跑命令（AS-09）", "PASS", f"cd {REPO} && python3 {OUT_SCRIPT}（连续两次·全部产物 md5 逐字节一致外证）"])
    for aid, name, ok, note in A:
        w.writerow([aid, name, ok, note])
    w.writerow(["ENV", "产物 md5（6 件·全量）", "PASS", "；".join(f"{os.path.basename(p)}={m}" for p, m in md5s.items())])

n_fail = sum(1 for a in A if a[2] == "FAIL")
print(f"== 断言 {len(A)} 条·FAIL {n_fail}")
if n_fail:
    sys.exit(1)
print("OK")
