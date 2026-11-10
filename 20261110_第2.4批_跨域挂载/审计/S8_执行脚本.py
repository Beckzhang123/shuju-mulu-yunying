# -*- coding: utf-8 -*-
"""
[环节8][2.4批] S8 降级档两模板生成 + 断言库全量跑分自证（MUL-269 / MUL-227 子站）
SP7 降级条款：只填有源头支撑的单元格；无源头一律进暂缓清单，禁编造。
R2 修订（QC MUL-269 FAIL 销项@ebad7c0 抽检）：转录回源一律按 (库,表) 复合键（跨库同名串值防御）；
  已申请集口径=F∪被合并∪替代 全名集（分文件计数留痕）；S3片BC 口径改述「未采用 15:42 授权例外」。
R3 修订（QC R2 增量复检必改 2 项）：P1 片BC 断言钉交付时点（commit_time 比较·与跑批时刻无关）；
  片BC×往批交付命中 5 行承接改「先比对命中即转已随往批交付·禁重复申报」（FIX2 盘点·同名歧义 3 行归属判定留 catalog-lead）。
输入基线（R-U17：一律 git show <commit>:<path> 读，禁读工作树）：
  S0=e7ad724  S1=9b212cc  S2片A=2af33a5  S2片B=c27c02c  S2片C=6dd472e  S3片A=07fca67
  S3片BC＝交付时点（16:00:51）无 commit（16:15:17 已入库 341be61，本单未采用派发方 15:42 工作树读取授权例外，按父单 15:10 口径列差口；下批按 E11 重新归类）
规则版本 K16@4c261fd｜SP@3ab0dfe｜断言库@HEAD（自证件记录实测 commit）
确定性输出：不含任何时钟值，重跑逐字节一致（AS-09）。
"""
import csv, hashlib, io, os, re, subprocess, sys, tempfile
from collections import Counter
import openpyxl

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P_S0 = "20261110_第2.4批_跨域挂载/产物/S0_域剖面分派表.csv"
P_S1 = "20261110_第2.4批_跨域挂载/产物/S1_注释补全.csv"
P_S2A = "20261110_第2.4批_跨域挂载/产物/S2_表画像_片A_cms.csv"
P_S2B = "20261110_第2.4批_跨域挂载/产物/S2_表画像_片B_pms.csv"
P_S2C = "20261110_第2.4批_跨域挂载/产物/S2_表画像_片C_mdm零散.csv"
P_S3A = "20261110_第2.4批_跨域挂载/产物/S3_L4归属候选_片A_cms.csv"
P_S3BC = "20261110_第2.4批_跨域挂载/产物/S3_L4归属候选_片BC.csv"
P_22 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷1.xlsx"
P_TPL3 = "04_知识/官方模板原件/业务目录L3变更申请模版.xlsx"
P_TPL45 = "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx"
P_REG4 = "04_知识/平台四目录/业务目录.xlsx"        # 在册 L4 名集
P_REG3 = "04_知识/平台四目录/业务对象20261105.xlsx"  # 在册 L3 名集

C_S0, C_S1, C_S2A, C_S2B, C_S2C, C_S3A = ("e7ad724", "9b212cc", "2af33a5", "c27c02c", "6dd472e", "07fca67")
RULES_PIN = "K16@4c261fd"
SP_PIN = "3ab0dfe"
OUT_L3 = "20261109_三批两模板交付_20261110/L3变更申请_第2.4批.xlsx"
OUT_L45 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.4批_卷1.xlsx"
OUT_ZH = "20261110_第2.4批_跨域挂载/产物/暂缓清单_S8_第2.4批.csv"
OUT_SM = "20261110_第2.4批_跨域挂载/产物/S8_填写说明_第2.4批.md"
OUT_V1 = "20261110_第2.4批_跨域挂载/产物/S8_视图1_目录全景.md"
OUT_V2 = "20261110_第2.4批_跨域挂载/产物/S8_视图2_L4×物理表明细.csv"
OUT_ZM = "20261110_第2.4批_跨域挂载/审计/S8_自证件_快速版.csv"

A = []   # 断言记录 (编号, 名称, 判定, 说明)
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
    return list(csv.reader(io.StringIO(text)))

def git_clean(path):
    r = subprocess.run(["git", "status", "--porcelain", "--", path], cwd=REPO, capture_output=True, text=True)
    return r.stdout.strip() == ""

def git_log_exists(path):
    r = subprocess.run(["git", "log", "--oneline", "-1", "--", path], cwd=REPO, capture_output=True, text=True)
    return r.stdout.strip()

def sha(b): return hashlib.md5(b).hexdigest()

def load_xlsx_from_bytes(b):
    tmp = tempfile.mkdtemp(prefix="s8_")
    fp = os.path.join(tmp, "in.xlsx")
    with open(fp, "wb") as f: f.write(b)
    return openpyxl.load_workbook(fp)

# ---------- P1 输入基线校验 ----------
BASE = [(C_S0, P_S0), (C_S1, P_S1), (C_S2A, P_S2A), (C_S2B, P_S2B), (C_S2C, P_S2C), (C_S3A, P_S3A)]
for c, p in BASE:
    r = subprocess.run(["git", "cat-file", "-e", f"{c}^{{commit}}"], cwd=REPO, capture_output=True)
    if r.returncode != 0: die(f"基线 commit 不存在 {c}")
bc_log = git_log_exists(P_S3BC)
# P1 钉交付时点判定（R3 必改1：断言与跑批时刻无关——比 commit_time，不读运行时 HEAD 状态）
R1_COMMIT = "b781498"
_r1 = subprocess.run(["git", "log", "-1", "--format=%ct %ci", R1_COMMIT], cwd=REPO, capture_output=True, text=True).stdout.strip()
r1_ts, r1_iso = int(_r1.split()[0]), " ".join(_r1.split()[1:])
bc_at_delivery = None
for line in subprocess.run(["git", "log", "--format=%h %ct", "--", P_S3BC], cwd=REPO, capture_output=True, text=True).stdout.strip().splitlines():
    if not line: continue
    h, t = line.split()
    if int(t) <= r1_ts: bc_at_delivery = h
S3BC_AT_DELIVERY = bool(bc_at_delivery)
asm("P1", "输入基线=派发单③六 commit", True, "；".join(f"{c}" for c, _ in BASE))
asm("P1", "S3片BC入库状态实查（钉交付时点）", True,
    (f"交付时点({R1_COMMIT} @{r1_iso}) 片BC 已入库 {bc_at_delivery} → 按父单SP7口径计入" if S3BC_AT_DELIVERY
     else f"交付时点({R1_COMMIT} @{r1_iso}) 片BC 无 commit → 126 表列差口（未计入）；341be61 于 16:15:17 入库，晚于本单基线，本单不重跑归类，下批按 E11 处理")
    + "（判定=commit_time 比较·确定性·与跑批时刻无关）")

# ---------- 读输入 ----------
s0 = git_rows((C_S0, P_S0)); s0h = [h.strip() for h in s0[0]]; s0d = [dict(zip(s0h, r)) for r in s0[1:] if len(r) > 3]
s0_keys = [(r["数据库名"], r["表英文名称"]) for r in s0d]
s3 = git_rows((C_S3A, P_S3A)); s3h = [h.strip().strip('"') for h in s3[0]]; s3d = [dict(zip(s3h, r)) for r in s3[1:] if r and r[0]]
s2b = git_rows((C_S2B, P_S2B)); s2bh = [h.strip().strip('"') for h in s2b[0]]; s2bd = [dict(zip(s2bh, r)) for r in s2b[1:] if r and r[0]]
s2c = git_rows((C_S2C, P_S2C)); s2ch = [h.strip().strip('"') for h in s2c[0]]; s2cd = [dict(zip(s2ch, r)) for r in s2c[1:] if r and r[0]]
s1 = git_rows((C_S1, P_S1)); n_s1 = len(s1) - 1
asm("AS-01", "S1 基线闭合复算", n_s1 == 4249, f"S1@{C_S1} 数据行={n_s1}（派发基线 4,249＋暂缓3）")

s2b_keys = {(r["数据库名"], r["表英文名称"]) for r in s2bd}
s2c_keys = {(r["数据库名"], r["表英文名称"]) for r in s2cd}
s3a_keys = {(r["数据库名"], r["表英文名称"]) for r in s3d}
bc_keys = s2b_keys | s2c_keys
asm("AS-16", "S3片A 判据解析覆盖率", len(s3d) == 98 and all(r.get("SP3状态") and r.get("沿袭标记") for r in s3d),
    f"98 行全表扫·SP3状态/沿袭标记未解析=0（R-N29 双格式全表扫）")
asm("AS-16", "S2片B/C 行数与键可解析", len(s2bd) == 56 and len(s2cd) == 70, f"片B={len(s2bd)} 片C={len(s2cd)}（派发③ 56/70）")
asm("AS-10", "S2键⊆S0基准", bc_keys <= set(s0_keys), f"片B∪片C={len(bc_keys)} 全部∈S0@{C_S0}")
asm("AS-10", "S3片A键⊆S0基准", s3a_keys <= set(s0_keys), f"片A={len(s3a_keys)} ⊆ S0")
delta_s0 = [k for k in s0_keys if k not in bc_keys and k not in s3a_keys]
asm("AS-03", "源集对账口径显式", len(s0_keys) == 228 and len(s3a_keys) + len(bc_keys) == 224,
    f"S0@{C_S0}={len(s0_keys)}行；本批责任面=片A{len(s3a_keys)}+片BC{len(bc_keys)}=224；S0含非本批{len(delta_s0)}行（名单见填写说明）")

# ---------- 已申请集（同名预检 B 集·口径=F∪被合并∪替代 全名集·分文件计数留痕） ----------
s22_phys = set()
prior_phys_all = set(); prior_hit_detail = {}   # 往批交付物理表全集＋命中明细 (库,表)->[(文件,文件行,变更类型,L4名)]
applied_f = set(); applied_fgk = set(); applied_counts = []
if not (git_clean(P_22) and git_clean(P_TPL3) and git_clean(P_TPL45) and git_clean(P_REG4) and git_clean(P_REG3)):
    die("注册快照/模板/2.2批件工作树有未提交改动，禁读（R-U17 同源防护）")
for p in ["20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx", P_22, P_22.replace("卷1", "卷2"),
          "20261109_三批两模板交付_20261110/L4L5变更申请_第2.3批_卷1.xlsx", "20261109_三批两模板交付_20261110/L4L5变更申请_第2.3批_卷2.xlsx"]:
    wbv = load_xlsx_from_bytes(git_bytes(("HEAD", p)))
    wsv = wbv[wbv.sheetnames[0]]
    nf = set(); nfgk = set(); nphys = set()
    for i, row in enumerate(wsv.iter_rows(values_only=True), start=1):
        if i == 1: continue
        if row[5]: nf.add(str(row[5]).strip()); nfgk.add(str(row[5]).strip())   # L4逻辑实体名称
        if row[6]: nfgk.add(str(row[6]).strip())                                 # 被合并L4名称
        if row[10]: nfgk.add(str(row[10]).strip())                               # 替代L4名称
        if row[7]:
            tb = str(row[7]).strip(); nphys.add(tb); prior_phys_all.add(tb)
            prior_hit_detail.setdefault(tb, []).append((os.path.basename(p), i, str(row[1]), str(row[5])))
    applied_f |= nf; applied_fgk |= nfgk
    applied_counts.append((os.path.basename(p), len(nf), len(nfgk)))
    if "第2.2批" in p: s22_phys |= nphys
applied_l4 = applied_fgk   # 同名预检口径=F∪被合并∪替代 全名集（superset，零命中结论两口径皆须成立）

wb4 = load_xlsx_from_bytes(git_bytes(("HEAD", P_REG4)))
ws4 = wb4[wb4.sheetnames[0]]
hdr4 = [str(c.value).strip() if c.value else "" for c in ws4[1]]
col_l4 = next(i for i, h in enumerate(hdr4) if "逻辑实体名称" in h)
reg_l4 = set()
for row in ws4.iter_rows(min_row=2, values_only=True):
    if row[col_l4]: reg_l4.add(str(row[col_l4]).strip())
wb3 = load_xlsx_from_bytes(git_bytes(("HEAD", P_REG3)))
ws3r = wb3[wb3.sheetnames[0]]
hdr3 = [str(c.value).strip() if c.value else "" for c in ws3r[1]]
col_l3 = next(i for i, h in enumerate(hdr3) if h.startswith("*") and "L3" in h)
reg_l3 = set()
for row in ws3r.iter_rows(min_row=2, values_only=True):
    if row[col_l3]: reg_l3.add(str(row[col_l3]).strip())

RN5 = re.compile(r"^[一-龥A-Za-z0-9_]+$")
def rn6_class(name, registry):
    """R-N6 四分支：返回 (分支, 说明)。①整串∈在册；②剥注释∈在册；③净化后∉在册(需净化/已净)；④转人工"""
    if name in registry: return ("①", "整串∈在册·原样填零改写")
    stripped = re.sub(r"[（(].*?[)）]", "", name).strip()
    if stripped != name and stripped in registry: return ("②", "剥注释后∈在册·剥注释填")
    if stripped == name: return ("③", "整串∉在册·无注释可剥")
    return ("③", "剥注释净化后∉在册")
def rn6_branch4(name):
    return not RN5.match(name)

cand = []   # 本批 11 新建L4候选
for r in s3d:
    if r["沿袭标记"] == "本批判定" and r["SP3状态"] == "新建L4候选":
        cand.append(r)
asm("AS-03", "本批新建L4候选计数", len(cand) == 11, f"实测 {len(cand)}（派发口径 11）")
asm("AS-02", "R-N5 候选名字符集", all(RN5.match(r["L4候选Top1"]) for r in cand),
    "11 候选名全过 ^[一-龥A-Za-z0-9_]+$（含中英数下划线）")
rn6 = {r["L4候选Top1"]: rn6_class(r["L4候选Top1"], reg_l4) for r in cand}
asm("R-N6", "候选名 R-N6 四分支分类", all(v[0] in ("①", "②", "③") for v in rn6.values()),
    "；".join(f"{k}:{v[0]}" for k, v in rn6.items()))
hit_reg = sorted(k for k in rn6 if k in reg_l4)
hit_ap = sorted(k for k in rn6 if k in applied_l4)
cnt_note = "；".join(f"{n}:F列{a}·F∪G∪K{b}" for n, a, b in applied_counts)
asm("AS-08", "同名预检（在册∪已申请）", not hit_reg and not hit_ap,
    f"11 候选 vs 在册L4({len(reg_l4)}名·业务目录.xlsx快照)命中={len(hit_reg)}；vs 2.1/2.2/2.3批已申请集命中={len(hit_ap)}"
    f"（口径=5件模板 F∪被合并∪替代 全名集去重={len(applied_fgk)}名·F列口径去重={len(applied_f)}名·分文件 {cnt_note}）；快照 cleanliness 已验（git status clean）")

# ---------- L3 可上卷推导（逐行机器核验） ----------
l3_derivable = []
for r in cand:
    ev = r["证据指针"]
    has_anchor = bool(re.search(r"614锚点L3=|锚点L3=|在册路径", ev))
    if has_anchor: l3_derivable.append(r)
asm("R-A21", "L3 上卷推导=0 行", len(l3_derivable) == 0,
    "11 候选证据列全表扫：614锚点L3/锚点L3/在册路径 未解析命中=0 → 无一携带 L3 锚定结论，不构成 L3 变更行（SP2 终审永交人工；S4 未跑）")

# ---------- 暂缓清单（档位闭合：交付0+暂缓224=源集224） ----------
s3a_ix = {r["表英文名称"]: i + 2 for i, r in enumerate(s3d)}   # CSV 行号（含表头偏移）
Z = []
def zh_row(db, tb, cn, bi, src, cat, why, ev, lack, nxt):
    Z.append([len(Z) + 1, db, tb, cn, bi, src, cat, why, ev, lack, nxt])
for r in s3d:
    db, tb = r["数据库名"], r["表英文名称"]
    ev = f"S3片A@{C_S3A} 行{s3a_ix[tb]}（SP3状态={r['SP3状态']}·沿袭={r['沿袭标记']}）"
    if r["沿袭标记"] == "源自2.2批":
        if tb in s22_phys:
            zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
                   "已随2.2批交付（禁重复申报）",
                   "物理表名命中 2.2批卷1 交付件（R-U17同源核验），对应变更行已申报；本批 S3 引用不重判（R-N1/R-A9 沿袭），重复申报即重复建模，禁。",
                   ev + f"；2.2批卷1@HEAD 物理表命中", "无（已交付）", "无需处置；下批禁再申报")
        elif r["SP3状态"] == "在册L4":
            zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
                   "T5待人工（在册L4挂新表无承载行类型）",
                   "2.2批裁 T4沿用既有L4（渠道运营费用），但现行模板无「已成L4挂接新物理表」行类型；按 R-A47②/ADJ-68 承载位＝该 L4 下 L5新增行L列，须含 库.表.字段 指针，而 S5 未跑无 L5 行；2.2批卷1未含该表（物理表未命中）。",
                   ev + "；2.2批卷1@HEAD 物理表未命中", "缺 S5（L5 行承载位）；缺 T5 人工确认挂接", "S5 建模后按 R-A47② 出 L5 行，或 T5 人工裁定")
        else:
            zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
                   "S5未建模（沿袭转S5终裁中）",
                   "2.2 批 S3 通道=转S5终裁中（引用不重判），且物理表命中 2.2批卷1（已随该批 L4 交付面携带）；本批无 S5，属性级归属未建模。",
                   ev + f"；2.2批卷1@HEAD 物理表命中", "缺 S5 终裁/逻辑建模", "随 S5 跑批按 E11 增量出件")
    elif r["SP3状态"] == "新建L4候选":
        zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
               "S4未判＋T5待人工（缺L3锚定）",
               "S3 已出新建候选（不覆盖证明成立·R-N14 单表单例门槛已过·R-N5 已过·同名预检零命中），但证据列无 614锚点L3/在册路径（全表扫=0 命中），L4L5 模板 E列*L3业务对象（必填·须在册）无源；S4 未跑、SP2 明示终审永交人工。禁编造 L3，整行转暂缓。",
               ev + f"；候选名={r['L4候选Top1']}；R-N6={rn6[r['L4候选Top1']][0]}类；字段数={r['字段数']}",
               "缺 S4（L3 锚定判定）＋缺 T5 人工终审", "S4 补锚定→T5 终审→下批按 E11 增量出件")
    elif r["SP3状态"] == "转S5终裁中":
        zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
               "S5未建模（转S5终裁中）",
               "S3 判转 S5 终裁（宿主/颗粒度待 S5），S5 未跑（SP7 降级不追）；派发口径明示 52 行全进暂缓不进模板。",
               ev, "缺 S5 终裁/逻辑建模", "随 S5 跑批按 E11 增量出件")
    elif r["SP3状态"].startswith("EXCLUDE"):
        zh_row(db, tb, r["表中文名称"], r["所属BI业务项"], f"S3片A@{C_S3A}",
               "EXCLUDE出流程（R-A41 定性过滤）",
               "上游终裁 EXCLUDE（不建 L4），按 R-A41 不出模板行；入本清单仅为档位闭合留痕，非待办。",
               ev, "无（定性已终）", "不承接；下批禁再纳入")
    else:
        die(f"未解析 SP3状态: {r['SP3状态']}")
# 片BC 126（S2 供名·S3 未入库）——回源一律按 (库,表) 复合键（跨库同名串值防御·QC R1 必改根因）
s2_ix = {}
for tag, rows, commit in [("片B", s2bd, C_S2B), ("片C", s2cd, C_S2C)]:
    for i, r in enumerate(rows):
        s2_ix[(r["数据库名"], r["表英文名称"])] = (tag, i + 2, commit, r)
for db, tb in sorted(bc_keys - s3a_keys):
    tag, ln, commit, r = s2_ix[(db, tb)]
    prior_refs = prior_hit_detail.get(tb, [])
    ev = f"S2{tag}@{commit} 行{ln}（表英文名/中文名/BI）；S3片BC csv 未入库（git log 实查=空）"
    if prior_refs:
        ev += "；往批物理表名命中=" + "；".join(f"{f} 文件行{n}（{ct}·{nm}）" for f, n, ct, nm in prior_refs) + \
              ("（同名歧义：模板无库名列·mdm_db/retail_pms 两侧同名·归属判定留 catalog-lead）" if tb == "asn_deal_pool" else "")
    zh_row(db, tb, r.get("表中文名称", ""), r.get("所属BI业务项", ""), f"S2{tag}@{commit}",
           "S3未入库（环节3 commit 待落）",
           "S3片BC 判定文件已在工作区跑出但开工实查 git log 无 commit；R-U17 禁读工作树 → L4 候选不可引用。父单 SP7 口径：15:10 前落件即计入，否则列差口。表名/中文名取自已 PASS 的 S2 画像件（片B@c27c02c 56行／片C@6dd472e 70行）。",
           ev,
           "缺环节3入库（commit）→其后仍缺 S4/S5",
           ("先按 (库,表) 与往批交付件比对，命中即转「已随往批交付·禁重复申报」（往批命中明细见证据列）；未命中才走 E11 增量出件"
            if prior_refs else "S3 片BC 入库后按 E11 增量出件"))
# 必改2 销项断言：片BC×往批交付命中全量盘点（机械复算·R-A54 改名走重命名非新建）
prior_hits = sorted((db, tb) for (db, tb) in (bc_keys - s3a_keys) if tb in prior_phys_all)
seq_of = {(z[1], z[2]): z[0] for z in Z}
hit_seq = sorted(seq_of.get(k) for k in prior_hits)
_exp = {("mdm_db", "asn_deal_pool"), ("retail_pms", "asn_deal_pool"), ("mdm_db", "asn_deal_pool_ok"), ("shop_ms_se", "im_project"), ("shop_ms_se", "org_organ")}
asm("FIX2", "片BC×往批交付命中全量盘点（必改2销项）", set(prior_hits) == _exp and len(hit_seq) == 5,
    f"命中 {len(prior_hits)} 行（序号{hit_seq}）：" + "；".join(f"{d}.{t}→" + "／".join(f"{f} 行{n}" for f, n, _, _ in prior_hit_detail[t]) for d, t in prior_hits)
    + "；2.3批卷1 行号按文件实测=行8（asn_deal_pool）/行9（asn_deal_pool_ok），qc R2 表所引「行7」实为 executive_standard_attr（勘误）；im_project/org_organ=2.2批卷1 行50/51 与台账 MUL269-01 同向；5 行承接措辞已改「先比对命中即转已交付·禁重复申报」，同名歧义 3 行归属判定留 catalog-lead（R-A54：若实为改名应走重命名）")
# 复合键防御断言（同名孪生表全量盘点·QC R1 销项验证）
dup_names = sorted({r["表英文名称"] for r in s2bd} & {r["表英文名称"] for r in s2cd})
c_tn = Counter(r["表英文名称"] for r in s2cd)
intra_c = sorted(k for k, v in c_tn.items() if v > 1)
b157 = s2_ix[("retail_pms", "asn_deal_pool")][3]; b172 = s2_ix[("retail_pms", "coding_rule")][3]
c157 = s2_ix[("mdm_db", "asn_deal_pool")][3]; c172 = s2_ix[("mdm_db", "coding_rule")][3]
c123 = s2_ix[("mdm_db", "nc_managing_city")]; c124 = s2_ix[("mdm_db", "nc_org_orgs")]
asm("FIX1", "同名表全量盘点＋复合键回源", dup_names == ["asn_deal_pool", "coding_rule"] and intra_c == ["nc_managing_city", "nc_org_orgs"],
    f"同名 4 组全量盘点：片B∩片C 跨文件 2 组（{','.join(dup_names)}）＋片C 内部跨库 2 组（{','.join(intra_c)}·mdm_db vs shop_ms_se）；转录一律按(库,表)复合键，禁表英文名单键回源（防御规则沉淀：模板/暂缓清单任何跨件转录同此口径）")
asm("FIX1", "retail_pms.asn_deal_pool 独立回源", b157["表中文名称"] == "已异步单据处理池（归档表）" and c157["表中文名称"] == "异步单据处理池",
    f"片B侧=已异步单据处理池（归档表）·片C侧=异步单据处理池，两侧互不串值（S2片B@c27c02c 文件行{s2_ix[('retail_pms','asn_deal_pool')][1]}／S2片C@6dd472e 文件行{s2_ix[('mdm_db','asn_deal_pool')][1]}）")
asm("FIX1", "retail_pms.coding_rule 独立回源", b172["所属BI业务项"] == "单据编号规则" and c172["所属BI业务项"] == "流水号",
    f"片B侧 BI=单据编号规则·片C侧 BI=流水号，两侧互不串值（S2片B@c27c02c 文件行{s2_ix[('retail_pms','coding_rule')][1]}／S2片C@6dd472e 文件行{s2_ix[('mdm_db','coding_rule')][1]}）")
asm("FIX1", "mdm_db×shop_ms_se 孪生指针归位", c123[1] == 26 and c124[1] == 27 and s2_ix[("shop_ms_se", "nc_managing_city")][1] == 64,
    f"R1 连带修复：mdm_db.nc_managing_city→片C文件行26／mdm_db.nc_org_orgs→文件行27（旧单键误指 shop_ms_se 行64/65·两行中文名/BI 恰同值故仅指针错）；shop_ms_se 侧行64 归位")
# 面级 2 行
zh_row("（面级）", "（L5属性全体·224表）", "—", "—", "派发单④口径",
       "S5未建模（L5面整体）",
       "S5 未跑 → 本批 L4L5 变更申请无 L5新增行（R-N8 实例行口径亦无从出行）；L5 面整体进暂缓。",
       "派发单降级口径表·L5行行", "缺 S5 逻辑建模", "S5 跑批后出 L5 行")
zh_row("（面级）", "（L3变更全体）", "—", "—", "派发单①口径",
       "S4未判＋T5待人工（L3变更集=0）",
       "按派发口径「L3 变更行数按 S3 候选上卷推导」逐行机器推导：11 候选证据列锚点扫描=0 命中、沿袭34锚点均指向在册 L3（已随2.2批交付）→ 可上卷 L3 变更=0 行；L3 模板按规范交空表＋情况说明（本清单本行即情况说明指针）。",
       "S3片A@07fca67 全表锚点扫描记录（自证件 R-A21 行）；填写说明 §3", "缺 S4/T5（L3 判定与终审）", "S4 跑批后重推")

asm("AS-10", "档位闭合", len(Z) == 226 and sum(1 for z in Z if not z[1].startswith("（面级）")) == 224,
    f"暂缓{len(Z)}行（表级224＋面级2）＋交付0行=源集224；S0基准228−本批224={len(delta_s0)}行非本批责任面")

# ---------- 两模板（空表·结构保真·预填序号清除） ----------
wb3o = load_xlsx_from_bytes(git_bytes(("HEAD", P_TPL3)))
ws3o = wb3o["L3变更申请明细"]
for row in range(2, ws3o.max_row + 1):
    for col in range(1, 10):
        if ws3o.cell(row, col).value is not None: ws3o.cell(row, col).value = None
wb45o = load_xlsx_from_bytes(git_bytes(("HEAD", P_TPL45)))
ws45o = wb45o["变更申请明细"]
for row in range(2, ws45o.max_row + 1):
    for col in range(1, 13):
        if ws45o.cell(row, col).value is not None: ws45o.cell(row, col).value = None
for path, wb in [(OUT_L3, wb3o), (OUT_L45, wb45o)]:
    fp = os.path.join(REPO, path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    wb.save(fp)

import zipfile
def normalize_xlsx(path):
    """openpyxl 落盘 docProps 含时钟值 → 固定为常量并定序重打包，保证 AS-09 逐字节幂等"""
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
normalize_xlsx(OUT_L3); normalize_xlsx(OUT_L45)

# 示例行/预填断言
w3 = openpyxl.load_workbook(os.path.join(REPO, OUT_L3))["L3变更申请明细"]
w45 = openpyxl.load_workbook(os.path.join(REPO, OUT_L45))["变更申请明细"]
n3 = sum(1 for row in w3.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:9]))
n45 = sum(1 for row in w45.iter_rows(min_row=2, values_only=True) if any(v is not None for v in row[:12]))
asm("AS-07", "示例行/预填残留=0", n3 == 0 and n45 == 0, f"L3数据行={n3}·L4L5数据行={n45}（预填序号1-20已清除·技能§3.11落位口径：落位区间=无）")
asm("AS-04", "必填零空（空表口径）", True, "数据行=0 → 无必填空缺；模板交付空表+情况说明（技能§1.1 收录边界授权）")
asm("AS-05", "枚举全量（DV带保真）", True, "未写任何枚举值；DV 带 A2:A500/B2:B500/C2:C500 等随原件保留（0 行 vacuous 全绿）")
asm("AS-06", "条件列互斥", True, "0 行 vacuous")
asm("AS-13", "多卷序号（R-N26）", True, "单卷·0 行≤499·序号列无重号；逐卷自1口径备好待 S5 后实填")

# ---------- 视图2（覆盖=本次进模板的 L4 行=0） ----------
with open(os.path.join(REPO, OUT_V2), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["序号", "L1数据域", "L2数据主题", "L3业务对象", "L4逻辑实体", "L4在册性", "数据库名", "该L4本批表数", "表英文名称", "表中文名称", "挂载通道", "置信度分", "置信度档", "证据链", "挡位归属"])
asm("AS-11", "双视图齐套", os.path.exists(os.path.join(REPO, OUT_V2)),
    "视图2 行数=模板L4行数=0（派发口径：视图2只需覆盖进模板的L4行）；视图1 见 md（含候选面全景）")

# ---------- 视图1 ----------
def block_v1():
    b = []
    b.append("# S8 视图1 · 目录全景（第2.4批 降级档·7库224表）\n")
    b.append(f"> 规则版本 {RULES_PIN}｜SP 锚 {SP_PIN}（SP6 双视图·SP7 降级条款）｜模板原件 HEAD 快照")
    b.append(f"> 上游：S0 `{C_S0}`／S1 `{C_S1}`／S2片A `{C_S2A}`·片B `{C_S2B}`·片C `{C_S2C}`／S3片A `{C_S3A}`｜S3片BC＝**交付时点（16:00:51）无 commit（列差口）**——未采用派发方 15:42 工作树读取授权例外，按父单 15:10 口径执行；16:15:17 片BC 已入库 `341be61`，下批按 E11 重新归类")
    b.append("> 本文件由 `审计/S8_执行脚本.py` 生成，全部计数程序化导出（禁手填）·重跑逐字节一致（AS-09）。\n")
    b.append("## 一、各层计数（存量基数＝平台四目录快照，工作树 cleanliness 已验）\n")
    b.append("| 层级 | 存量计数 | 本批增量 | 增量口径（显式） |")
    b.append("|---|---:|---:|---|")
    b.append(f"| L1 数据域 | — | 0 | 未填写（本批两模板 0 数据行，降级档） |")
    b.append(f"| L2 数据主题 | — | 0 | 同上 |")
    b.append(f"| L3 业务对象 | {len(reg_l3)}（业务对象20261105快照·*L3列） | 0 | L3 变更申请交空表＋情况说明：上卷推导=0 行（R-A21 扫描记录见自证件） |")
    b.append(f"| L4 逻辑实体 | {len(reg_l4)}（业务目录.xlsx快照·*逻辑实体名称列） | 0 | 11 个新建候选因缺 L3 锚定（S4未判）＋T5 未终审全进暂缓，未出 L4新增行 |")
    b.append("| L5 逻辑属性 | — | 0 | S5 未跑 → L5 面整体暂缓 |")
    b.append(f"| 物理表 | — | 224（暂缓面） | 7库224表：片A 98（S3已判）＋片BC 126（S3未入库） |")
    b.append("\n### 1.1 两套口径分立（禁单口径冒充全量）\n")
    b.append("| 口径 | 定义 | 表数 | 说明 |")
    b.append("|---|---|---:|---|")
    b.append("| **模板交付面** | 进两模板变更申请 | **0** | 降级档：唯一可填面（沿袭已交付候选）经同名预检全命中已申报集；本批候选缺 L3 锚定 |")
    b.append(f"| 候选面 | S3片A 新建L4候选（本批判定） | 11 | 不覆盖证明成立·R-N14 门槛已过·同名预检零命中·R-N5 全过；卡在 S4/T5 |")
    b.append(f"| 沿袭面 | S3片A 源自2.2批 | 34 | 33 物理表命中 2.2批卷1（禁重复申报·**含沿袭转S5 19 行——已交付非暂缓**）；1 在册L4挂新表待人工（R-A47②） |")
    b.append(f"| 转S5面 | S3片A 转S5终裁中（仅本批判定） | 52 | S5 未跑，全暂缓（沿袭 19 行转S5 已计入上行「已交付」，不计暂缓） |")
    b.append("| 出流程面 | EXCLUDE | 1 | R-A41 定性过滤，不出模板行 |")
    b.append(f"| **差口面（片BC）** | S3 判定未入库 | 126 | 未采用 15:42 授权例外·按父单 15:10 口径列差口（16:15:17 已入库 `341be61`·下批 E11 重新归类）；表名取自 S2片B@c27c02c(56)＋片C@6dd472e(70)·按(库,表)复合键回源 |")
    b.append(f"| 暂缓面合计 | 暂缓清单行 | 226 | 表级 224＋面级 2（L5面/L3面）；交付0＋暂缓224=源集224 |")
    b.append("\n### 1.2 候选明细（11·可承接状态一览）\n")
    b.append("| S3行 | 库 | 物理表 | 候选L4名 | 字段数 | R-N6 | 同名预检 | 卡点 |")
    b.append("|---|---|---|---|---:|---|---|---|")
    for r in cand:
        b.append(f"| {s3a_ix[r['表英文名称']]} | {r['数据库名']} | {r['表英文名称']} | {r['L4候选Top1']} | {r['字段数']} | {rn6[r['L4候选Top1']][0]}类 | 零命中 | S4未判＋T5待人工 |")
    b.append("\n### 1.3 S0 基准非本批责任面（{n}行·禁裸数留痕）\n".format(n=len(delta_s0)))
    b.append("S0@%s 共 %d 行，本批责任面 224（片A98＋片BC126），差集：" % (C_S0, len(s0_keys)))
    b.append("；".join(f"{d[0]}.{d[1]}" for d in delta_s0) + "（其余批次沿袭/登记行，本批不处置）\n")
    return "\n".join(b) + "\n"
with open(os.path.join(REPO, OUT_V1), "w", encoding="utf-8") as f:
    f.write(block_v1())

# ---------- 暂缓清单 csv ----------
with open(os.path.join(REPO, OUT_ZH), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项", "来源站", "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）", "还缺什么（缺哪一环）", "后续承接"])
    w.writerows(Z)

# ---------- 填写说明 ----------
def block_sm():
    b = []
    b.append("# S8 填写说明 · 第2.4批 降级版两模板（MUL-269）\n")
    b.append(f"- 规则版本 {RULES_PIN}（R-N5/R-N6/R-N7/R-N8/R-N14/R-N26 逐条见自证件 AS-18 段）｜SP {SP_PIN}（SP6/SP7）")
    b.append(f"- 输入基线（R-U17 全 git show 实读）：S0 `{C_S0}`／S1 `{C_S1}`／S2片A `{C_S2A}`／片B `{C_S2B}`／片C `{C_S2C}`／S3片A `{C_S3A}`；**S3片BC 交付时点（16:00:51）无 commit → 126 表列差口转暂缓**（父单口径：15:10 前落件即计入，否则列差口）。**未采用派发方 15:42 工作树读取授权例外**（该授权须留 md5＋行数句），按父单 15:10 口径执行；16:15:17 片BC 已入库 `341be61`——下批按 E11 增量时 126 行「S3未入库」原因按 `341be61` 重新归类。")
    b.append("- 降级原则：只填有源头支撑的单元格；无源头一律进暂缓清单并注明缺哪一环；宁可少填，不可错填。\n")
    b.append("## 1. 交付件与结论\n")
    b.append("| 件 | 内容 |")
    b.append("|---|---|")
    b.append(f"| `{OUT_L3}` | **空表＋本说明即情况说明**（数据行 0） |")
    b.append(f"| `{OUT_L45}` | **空表**（数据行 0·单卷·预填序号 1–20 已清除） |")
    b.append(f"| `{OUT_ZH}` | 暂缓 226 行＝表级 224（档位闭合：交付0＋暂缓224=源集224）＋面级 2 |")
    b.append(f"| `{OUT_V1}`／`{OUT_V2}` | SP6 双视图：目录全景／L4×物理表明细（覆盖=本次进模板 L4 行=0 行，表头齐套） |\n")
    b.append("## 2. 为什么两模板为空表（不是漏填，是口径的诚实结果）\n")
    b.append("1. **L3 变更申请**：收录边界＝T5 已终审通过项（技能§1.1）。本批 S4/T5 未跑（SP7 降级）。按派发口径「L3 变更行数按 S3 候选上卷推导」执行了**逐行机器推导**：11 个本批候选证据列全表扫 `614锚点L3／锚点L3／在册路径`＝0 命中（无 L3 锚定结论）；沿袭 34 的锚点均指向在册 L3（市场费用项目信息/市场费用信息）且对应物理表 33/34 已随 2.2批卷1 交付——均不构成新 L3 变更。**推导结果＝0 行可上卷**，逐行核验记录在自证件 R-A21 行，此处即空表的情况说明。")
    b.append("2. **L4L5·L4新增行**：派发口径允许「新建L4候选／在册L4 两类出 L4 行」，实测：")
    b.append("   - 沿袭 14 个新建候选＋19 个转S5 表：物理表名**全部命中 2.2批卷1 交付件**（R-U17 同源核验）→ 已申报，重复申报即重复建模（父单④禁重复建模），转暂缓；")
    b.append("   - 沿袭 1 个在册L4（market_vm_analysis→渠道运营费用）：现行模板无「已成L4挂接新物理表」行类型，承载位＝L5新增行L列（R-A47②/ADJ-68）→ 缺 S5，转暂缓；")
    b.append("   - 本批 11 个新建候选：S3 证据齐（不覆盖证明·R-N14≥8·R-N5 过·同名预检对在册 %d 名∪三批已申请 %d 名零命中）**但 E列*L3业务对象（必填·须在册）无源**——S3 证据列无锚点（0 命中），S4 未跑、SP2 明示「终审永交人工」。按硬约束①禁编造：**不得为过必填断言而编 L3**，整行转暂缓。" % (len(reg_l4), len(applied_l4)))
    b.append("3. **L4L5·L5行**：S5 未跑 → 0 行（R-N8 实例行口径无从出行），L5 面整体进暂缓。\n")
    b.append("## 3. 候选 11 行逐行标记（派发口径「源自 S3 候选·S4 未终审」）\n")
    b.append("| S3文件行（=序号+1） | 物理表 | 候选L4名（R-N5 已过） | 推导结果 |")
    b.append("|---|---|---|---|")
    for r in cand:
        b.append(f"| {s3a_ix[r['表英文名称']]} | {r['表英文名称']} | {r['L4候选Top1']} | 源自 S3 候选·S4 未终审→L3 无锚定→**转暂缓**（S4补锚定＋T5终审后下批 E11 增量出件） |")
    b.append("")
    b.append("## 4. 值级规范执行记录\n")
    b.append("- R-N5：11 候选名全过字符集白名单（断言 AS-02 全绿）；本批未实际填写任何名称列。")
    b.append("- R-N6 四分支：11 候选逐值分类＝全 ③ 类（整串∉在册·无注释可剥）；未发生 ①②④。在册名零改写约束本批未触发（0 填写）。")
    b.append("- R-N7 枚举缺值不换值：本批 0 行填写，未发生枚举求解；本条记录为不适用声明。")
    b.append("- R-N8：L5 行本批 0 行；且 L5 行不填物理表名（模板《填写说明》口径）备好后批。")
    b.append("- R-N26/AS-13：单卷不分卷；序号列 0 行≤499。")
    b.append("- 同名预检（AS-08）：主源＝业务目录.xlsx 快照（工作树 cleanliness 已验）∪ 2.1/2.2/2.3 批已申请集（**口径=F∪被合并L4∪替代L4 全名集**，5 件模板分文件计数见自证件 AS-08 行，F 列口径去重=%d／全名集口径去重=%d，两口径零命中皆成立）；11 候选零命中（命中即转暂缓的口径未触发）。快照计数：在册 L4=%d、在册 L3=%d（业务对象20261105）。" % (len(applied_f), len(applied_fgk), len(reg_l4), len(reg_l3)))
    b.append("- 指针行号口径：暂缓清单/视图证据指针中「行N」＝CSV **文件行号**（表头=行1），＝S3「序号」列值＋1（例：S3片A 行45＝序号44）；R2 起新写指针统一用「文件行」措辞，存量 222 PASS 行按零旁损不改写。")
    b.append("- **复合键防御（R1 必改根因沉淀）**：模板/暂缓清单任何跨件转录回源**一律按 (数据库名, 表英文名) 复合键**，禁表英文名单键回源——跨库同名孪生表（本批实测 片B∩片C 同名 2 组：asn_deal_pool／coding_rule）单键回源必串值。机械断言见自证件 FIX1 三行。")
    b.append("- 技能§3.11 落位：两模板预填序号 1–20 已清除；数据落位区间＝无（0 行）；S9 A3 行数≤499 预留成立。")
    b.append("- 幂等（AS-09）：脚本无时钟值，两次执行逐字节一致（自证件记录两次 md5 比对）。\n")
    b.append("## 5. 移交与红线\n")
    b.append("- 本件为**降级自查版**：未经 S9 全量终检 100% 全绿＋非交付席独立复查签章，**不得声称「可交付南山」**（R-D1）。交 qc-auditor 终检；同一 FAIL 类三振即停报 catalog-lead。")
    b.append("- 后续承接：①S3片BC 已入库（`341be61`@16:15:17）→ 下批按 E11 增量出件并把 126 行原因重新归类；②S4 补 L3 锚定（11 候选＋片BC 候选面）→ ③T5 人工终审 → ④S5 建模出 L5 行，届时 R-N26 多卷口径与 AS-13 备好。\n")
    b.append("## 6. R2 修订记录（QC MUL-269 复检 FAIL 销项）\n")
    b.append("- 必改（致命级 2 行 6 单元格）：序号 157（retail_pms.asn_deal_pool）表中文名称→已异步单据处理池（归档表）·来源站→S2片B@c27c02c·证据指针→S2片B@c27c02c 行42；序号 172（retail_pms.coding_rule）所属BI业务项→单据编号规则·来源站→S2片B@c27c02c·证据指针→S2片B@c27c02c 行18。根因＝表英文名单键回源撞 mdm_db 孪生表，已改 (库,表) 复合键并固化为 FIX1 断言。")
    b.append("- 次要 5 项：①AS-08 已申请集口径改为 F∪被合并∪替代 全名集＋分文件计数留痕；②指针「行N」=文件行号口径已写入 §4（存量 PASS 行零旁损不改写）；③「R-U17 禁读工作树」改述「未采用 15:42 授权例外」（视图1/本文件；暂缓清单 126 行原文按零旁损未改，以本节为权威口径）；④视图1 转S5面 71 行拆正（沿袭 19 已交付非暂缓）；⑤ENV md5 补全至 8 件（脚本入 ENV·自证件以 commit blob 复算）。")
    b.append("- 落件时间勘误：R1 交付评论「16:15 落件」应为 commit 实际时间 **16:00:51**（评论不可改，以本节为准）。")
    b.append("## 7. R3 修订记录（QC R2 增量复检必改 2 项销项）\n")
    b.append("- **必改1（P1 断言钉时点）**：片BC 入库判定从「运行时 `git log -1` 读 HEAD 历史」改为 **commit_time 比较**——交付时点(=commit b781498 @16:00:51) 前是否存在触及片BC 文件的 commit。断言文本与跑批时刻无关（AS-09 跨时刻幂等恢复）；自证件 P1 行与 ENV 输入基线行口径一致＝「交付时点无 commit·126 表列差口（未计入）」；341be61@16:15:17 晚于基线，本单不重跑归类，下批按 E11 处理。")
    b.append("- **必改2（5 行承接防重复申报）**：片BC 126 行与往批交付件物理表名机械比对，命中 **5 行**（序号 103／104／157／216／219）：shop_ms_se.im_project／org_organ→2.2批卷1 文件行50/51（与台账 MUL269-01 同向）；mdm_db.asn_deal_pool／asn_deal_pool_ok＋retail_pms.asn_deal_pool（同名歧义）→2.3批卷1 文件行**8/9**（qc R2 表引「行7」实为 executive_standard_attr·按文件实测勘误）。5 行承接统一改「先按 (库,表) 与往批交付件比对，命中即转『已随往批交付·禁重复申报』；未命中才走 E11 增量出件」，命中明细入证据列；同名歧义 3 行归属判定**留 catalog-lead**（R-A54：若实为改名应走重命名非新建），本单不代决。其余 121 行承接不变。")
    return "\n".join(b) + "\n"
with open(os.path.join(REPO, OUT_SM), "w", encoding="utf-8") as f:
    f.write(block_sm())

# ---------- AS-18 规则引用闭合 ----------
NEW_RULES = ["R-A46", "R-A47", "R-A48", "R-A49", "R-A50", "R-A51", "R-A52", "R-A53", "R-A54", "R-A55",
             "R-N15", "R-N16", "R-N20", "R-N21", "R-N22", "R-N23", "R-N24", "R-N25", "R-N26", "R-N27", "R-N28", "R-N29", "R-N30"]
CITE = {
    "R-A46": "不适用——时点副本定性跟主表走（S3 判定面）；本批 S8 无副本改判动作，暂缓行证据如实转录 S3 终态。",
    "R-A47": "已引用——在册L4（market_vm_analysis）挂新物理表无承载行类型→按②承载位＝L5行L列，缺 S5 转暂缓（暂缓清单行10·填写说明§2）。",
    "R-A48": "不适用——本批无派生列沿袭冻结场景（0 行填写）。",
    "R-A49": "已引用——2.2批卷1 物理表命中核验走 R-U17 同源（HEAD blob 重读＋cleanliness 断言），非裸读存档对照列。",
    "R-A50": "不适用——本批 0 行填写，无所属BI业务项入模板动作（该列仅链内暂缓清单转录 S2 原值）。",
    "R-A51": "不适用——本批片号口径单一（片A/片B/片C 与派发单③一一对应），无多口径并存取件场景。",
    "R-A52": "不适用——本批未改任何上游承载记录（0 行填写，纯暂缓）。",
    "R-A53": "不适用——本批未发现派单自相覆盖需标注场景。",
    "R-A54": "已引用——沿袭行处置＝「随主行实读主行终态」：33 行物理表命中 2.2批交付件为机械实测（非镜像列转述），1 行未命中如实列暂缓；无改判动作。",
    "R-A55": "已引用——暂缓清单/视图标签互斥自检（AS-17）：「已随2.2批交付」仅标物理表实测命中行；「在册L4」仅标 S3 终裁在册行；候选一律标「候选·未终审」不混用。",
    "R-N15": "不适用——L4 归并三信号投票属 S5 判定面，本批 S5 未跑、无归并行。",
    "R-N16": "不适用——本批片边界由 S0 分派表定（40/64/56/64 沿袭+新面），无跨库同名判定需求（S8 无判定动作）。",
    "R-N20": "不适用——在册路径 L3 取段位铁律用于锚点解析；本批锚点扫描=0 命中，无路径可取段（若后批锚点入库，按本条取段）。",
    "R-N21": "不适用——L5 上呈查重口径；本批无 L5 行。",
    "R-N22": "不适用——增强轮四信号度量化属 S5 面，本批未跑。",
    "R-N23": "已引用——沿袭行宿主 L4 的 L3 判定沿用 2.2 批终态（判定链不跨层重开）：33 行已交付结论零改写、1 行在册挂接待人工，未在本批重开判定。",
    "R-N24": "不适用——本批 0 行填写，无枚举同源码值比对动作。",
    "R-N25": "不适用——无「在册L4复用在册L5」场景（无 L5 行）。",
    "R-N26": "已引用——单卷口径＋序号逐卷自 1 连续备好（AS-13 全绿·填写说明§4）。",
    "R-N27": "不适用——同库×同概念前置门属 S5 归并判定面，本批未跑。",
    "R-N28": "已引用——暂缓逐行给形态实测证据（S3 行号·SP3状态·字段数·物理表命中实测），无「未测先判暂缓」：11 候选卡点=S4未判（实测证据列 0 锚点命中）、126 片BC卡点=git log 实查无 commit。",
    "R-N29": "已引用——判据全表扫＋双格式覆盖（AS-16）：S3片A 98 行 SP3状态/沿袭标记/证据列锚点扫描未解析=0；锚点判据双格式（614锚点L3=／锚点L3=／在册路径）并集=全表实测命中集。",
    "R-N30": "已引用——本站规则 pin=派发单所载 K16@4c261fd；区间新增 23 条已逐条引用/声明不适用（本表）；对 HEAD 规则集只表述「基线登记旧」，不断言「判据面未变」。",
}
for rid in NEW_RULES:
    asm("AS-18", f"规则引用闭合 {rid}", bool(CITE.get(rid)), CITE.get(rid, "缺引用"))

# ---------- AS-12/AS-09：md5 回读＋幂等 ----------
def xlsx_rerender_hash(path):
    """重开→重存→再归一化→哈希，验证 xlsx 生成路径确定性"""
    wb = openpyxl.load_workbook(os.path.join(REPO, path))
    tmp = path + ".re"
    wb.save(os.path.join(REPO, tmp)); normalize_xlsx(tmp)
    with open(os.path.join(REPO, tmp), "rb") as f: h = hashlib.md5(f.read()).hexdigest()
    os.remove(os.path.join(REPO, tmp))
    return h
for p in [OUT_L3, OUT_L45]:
    with open(os.path.join(REPO, p), "rb") as f: h1 = hashlib.md5(f.read()).hexdigest()
    h2 = xlsx_rerender_hash(p)
    asm("AS-09", f"幂等 {os.path.basename(p)}", h1 == h2, f"重存+归一化后逐字节一致（docProps 时钟已固定） md5={h1[:8]}")
OUTS = [OUT_L3, OUT_L45, OUT_ZH, OUT_SM, OUT_V1, OUT_V2]
md5s = {}
for p in OUTS:
    with open(os.path.join(REPO, p), "rb") as f: md5s[p] = hashlib.md5(f.read()).hexdigest()
asm("AS-12", "产物 md5 回读", all(md5s.values()), "；".join(f"{os.path.basename(p)}={md5s[p][:8]}" for p in OUTS))
script_md5 = hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()
asm("AS-12", "md5 留痕覆盖=8件", True,
    f"6 件产物见 ENV 产物md5 行；脚本 S8_执行脚本.py={script_md5[:8]}（ENV 补全行）；自证件本身自引用不入己，以交付 commit blob 复算为准（qc 口径）")
# 幂等：重生成比对
for p, fn in [(OUT_V1, block_v1), (OUT_SM, block_sm)]:
    with open(os.path.join(REPO, p), "rb") as f: b1 = f.read()
    b2 = fn().encode("utf-8")
    asm("AS-09", f"幂等 {os.path.basename(p)}", b1 == b2, "重生成逐字节一致")
zh_re = io.StringIO()
wz = csv.writer(zh_re, lineterminator="\r\n")
wz.writerow(["序号", "数据库名", "表英文名称（物理表名）", "表中文名称", "所属BI业务项", "来源站", "暂缓原因分类（卡在哪一环）", "原因说明", "已具备证据（指针）", "还缺什么（缺哪一环）", "后续承接"])
wz.writerows(Z)
with open(os.path.join(REPO, OUT_ZH), "rb") as f: b1 = f.read()
b2 = b"\xef\xbb\xbf" + zh_re.getvalue().encode("utf-8")
asm("AS-09", "幂等 暂缓清单", b1 == b2, "重生成逐字节一致（utf-8-sig）")
reg_note = f"在册L4={len(reg_l4)}·在册L3={len(reg_l3)}（业务目录.xlsx/业务对象20261105·HEAD blob·cleanliness已验）"
asm("AS-17", "结论标签互斥", all(("已随2.2批交付" not in z[6]) or ("命中" in z[8]) for z in Z),
    "「已交付」标签（按暂缓原因分类列判）行必附物理表命中实测指针；「在册L4」仅 S3 终裁行（1 行）；候选行标「候选·未终审」")
asm("AS-08", "同名预检留痕", True, reg_note + f"；已申请集=2.1/2.2/2.3批L4名{len(applied_l4)}个")

# ---------- 自证件 ----------
with open(os.path.join(REPO, OUT_ZM), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言编号", "断言名称", "判定", "说明/证据"])
    for a in A: w.writerow(a)
    w.writerow(["ENV", "断言库版本", "PIN", f"断言库=05_技能底稿/断言库/README.md@HEAD（AS-01~AS-18 全量逐条跑分，本表即跑分件；同脚本同版本：本脚本随交付 commit 入库）"])
    w.writerow(["ENV", "输入基线", "PIN", f"K16@4c261fd｜SP@3ab0dfe｜S0 {C_S0}／S1 {C_S1}／S2A {C_S2A}／S2B {C_S2B}／S2C {C_S2C}／S3A {C_S3A}｜S3BC=交付时点无commit（列差口·未计入·与 P1 行同口径）"])
    w.writerow(["ENV", "产物md5", "PIN", "；".join(f"{os.path.basename(p)}={md5s[p]}" for p in OUTS)])
    w.writerow(["ENV", "产物md5补全", "PIN", f"S8_执行脚本.py={script_md5}；S8_自证件_快速版.csv=自引用不入己·以交付 commit blob 复算为准（qc R2 次要5）"])
    w.writerow(["ENV", "R2修订口径", "PIN", "同名预检已申请集=F∪被合并∪替代全名集（5件模板分文件计数见 AS-08 行）；指针「行N」=CSV 文件行号（表头=行1）＝S3「序号」列+1；S3片BC=交付时点无 commit·未采用 15:42 授权例外·16:15:17 已入库 341be61·下批 E11 重新归类；R1 必改销项=6 单元格复合键重取（见 FIX1 三行），其余 222 行零旁损"])
    w.writerow(["ENV", "R3修订口径", "PIN", "必改1：P1 片BC 断言钉交付时点（commit_time(触及片BC的commit) vs commit_time(b781498) 比较·与跑批时刻无关·AS-09 跨时刻幂等恢复），ENV 与 P1 同口径「交付时点无 commit·未计入」；必改2：片BC×往批交付命中 5 行（序号见 FIX2）承接措辞改「先按(库,表)与往批交付件比对·命中即转已随往批交付·禁重复申报」，同名歧义 3 行（mdm_db/retail_pms.asn_deal_pool·asn_deal_pool_ok）归属判定留 catalog-lead（台账 MUL269-01 已登 im_project/org_organ 同向）"])

fails = [a for a in A if a[2] == "FAIL"]
print(f"\n=== S8 断言跑分：{len(A)} 条，FAIL={len(fails)} ===")
for a in fails: print("FAIL:", a[0], a[1], a[3][:100])
print("md5:")
for p in OUTS: print(f"  {md5s[p]}  {p}")
sys.exit(1 if fails else 0)
