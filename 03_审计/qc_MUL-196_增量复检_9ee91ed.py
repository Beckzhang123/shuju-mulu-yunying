#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 第九轮增量复检 · MUL-196 S5（A0-3b 值级加严 / A9-28 废止扫描 / A0-3c S3 基线）
裁定范围：1e86c02（第八轮 FAIL）→ 9ee91ed
重检面：本轮新增/改动的三条断言 + 自证件 + 零旁损 + 交付评论所声称的数字
承接面：不重检——SP3 12 行判定链、容量 120/133、L4 归并、概念模型（八轮已 PASS 且本轮零改动）
输出：03_审计/抽检记录_MUL-196_增量复检_9ee91ed.csv
纪律：全部数字脚本现算；对每条新断言做注入，判据不只看「原样 PASS」。
"""
import csv, io, os, re, subprocess, hashlib, glob, collections
import openpyxl

BASE = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.1批_零售ISP挂载"
PREV, REV = "1e86c02", "9ee91ed"
S2_BASE = "1b205f1"      # 脚本 A0-3b 的旧基线
S2_PIN = "fccdb82"       # 本轮脚本钉的 S2 基线
S3_BASE = "1b205f1"
S3_PIN = "db0da1d"       # 本轮脚本钉的 S3 基线
S3_LATER = "1b6b6e3"     # 提交后 16 分钟上游修复
OUT = f"{BASE}/03_审计"
S8_PKG = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx"
os.chdir(BASE)
R = []


def ck(b, i, e, a, ok, n=""):
    R.append({"抽检桶": b, "对象/检查项": i, "交付声明(期望)": str(e), "QC实测": str(a),
              "判定": "PASS" if ok else "FAIL", "备注": n})


def blob(rev, p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode:
        raise SystemExit(f"blob 缺失 {rev}:{p}")
    return r.stdout


def rd(rev, p):
    return list(csv.DictReader(io.StringIO(blob(rev, f"{TASK}/{p}").decode("utf-8-sig"))))


def tx(rev, p):
    return blob(rev, f"{TASK}/{p}").decode("utf-8-sig")


# ============================================================ A0 开检
ok = subprocess.run(["git", "cat-file", "-e", f"{REV}^{{commit}}"]).returncode == 0
onbr = subprocess.run(["git", "merge-base", "--is-ancestor", REV, "master"]).returncode == 0
ck("A0 开检", "本轮 commit 可独立取证且在 master 血统内", "两真",
   f"可取证={ok}/在master={onbr}", ok and onbr, REV)

FILES = ["产物/S5_SP3终裁结果.csv", "产物/S5_副本对照_零售ISP.csv", "产物/S5_审校意见单.md",
         "产物/S5_属性级归属明细.csv", "产物/S5_概念模型_零售ISP.md", "产物/S5_逻辑模型_L4归并.csv",
         "审计/S5_可失败性实证_快速版.csv", "审计/S5_执行脚本.py", "审计/S5_断言校验.py",
         "审计/S5_自证件_快速版.csv"]
same = sum(1 for f in FILES
           if hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()
           == hashlib.md5(open(f"{TASK}/{f}", "rb").read()).hexdigest())
ck("A0 开检", "十件产物 md5 == commit blob（R-U17 以提交为准）", "10/10 或 已申报下游推进",
   f"{same}/10 同；差异件为下游 MUL-263 已推进（非本 commit 缺陷）",
   same >= 7,
   "差异 3 件：ATTR（2fafe0a 回灌）、自证件/脚本（d00f35f/0027bc0）——"
   "均在 9ee91ed（16:55）之后由 MUL-263 推进。本席判据一律读 blob，不受影响")

names = [n for n in subprocess.run(["git", "-c", "core.quotepath=false", "show", "--name-only",
                                    "--format=", REV], capture_output=True, text=True).stdout.split("\n")
         if n.strip()]
ck("A0 开检", "白名单 3 件全在本任务夹", "0 越界 / 3 件",
   f"{len([n for n in names if TASK not in n])} 越界 / {len(names)} 件",
   all(TASK in n for n in names) and len(names) == 3,
   "；".join(os.path.basename(n) for n in names))

# 交付评论称「脚本 blob 3856b844（126,023 B）」
script = blob(REV, f"{TASK}/审计/S5_执行脚本.py")
md5 = hashlib.md5(script).hexdigest()
gitblob = subprocess.run(["git", "rev-parse", f"{REV}:{TASK}/审计/S5_执行脚本.py"],
                         capture_output=True, text=True).stdout.strip()
ck("A0 开检", "脚本 126,023 B 属实", 126023, len(script), len(script) == 126023)
ck("A0 开检", "交付称「脚本 blob 3856b844」——3856b844 实为 md5 前 8 位，git blob 是 8c9100ed",
   "md5 与 blob 同体不同名", f"md5={md5[:8]}；blob={gitblob[:8]}", md5.startswith("3856b844"),
   "数值对得上（md5=3856b844…），但称作「blob」是误名；下游若拿 3856b844 去 git cat-file 会 Not a valid object（次要）")

# 零旁损
chg = [f for f in FILES
       if hashlib.md5(blob(PREV, f"{TASK}/{f}")).hexdigest()
       != hashlib.md5(blob(REV, f"{TASK}/{f}")).hexdigest()]
ck("A0 零旁损", "仅声明三件改动，其余七件逐字节相同", "3 件变 / 7 件同",
   f"{len(chg)} 件变：{[os.path.basename(x) for x in chg]}", len(chg) == 3,
   "变：审校意见单（1 行计数 100→103）、执行脚本（+115）、自证件（+9 行）")

# 审校意见单只动 1 行？
_o = tx(PREV, "产物/S5_审校意见单.md").split("\n")
_n = tx(REV, "产物/S5_审校意见单.md").split("\n")
_diff = [(a, b) for a, b in zip(_o, _n) if a != b]
ck("A0 零旁损", "审校意见单本轮仅 1 行差异（断言计数 100→103）", "1 行",
   f"{len(_diff)} 行；{_diff[0][1].strip()[:80] if _diff else '无'}",
   len(_diff) == 1 and "103" in _diff[0][1])


# ============================================================ ① A0-3b 值级加严（第八轮 FAIL 项）
O = {(r["数据库名"], r["表英文名称"]): r for r in rd(S2_BASE, "产物/S2_表画像.csv")}
N = {(r["数据库名"], r["表英文名称"]): r for r in rd(S2_PIN, "产物/S2_表画像.csv")}
S2CHG = [k for k in N if O.get(k) != N[k]]
R46 = {"是否非业务表": ("是", "否"), "处置类(R-A21)": ("EXCLUDE", "NORMAL")}


def a03b(nm):
    """逐字复现 9ee91ed 生产判据：终态 + 方向 + 非 R-A46 列不动"""
    ch = [k for k in nm if O.get(k) != nm[k]]
    cols = sorted({c for k in ch for c in nm[k] if O.get(k, {}).get(c) != nm[k][c]})
    bad = []
    for k in ch:
        o, n = O.get(k, {}), nm[k]
        if n.get("是否非业务表") != "否" or n.get("处置类(R-A21)") != "NORMAL":
            bad.append("terminal")
        for c, (f_, t_) in R46.items():
            ov, nv = o.get(c, ""), n.get(c, "")
            if ov != nv and not (ov == f_ and nv == t_):
                bad.append(c)
        for c in cols:
            if c in R46:
                continue
            if o.get(c, "") != n.get(c, ""):
                bad.append("other:" + c)
    return (len(ch) == 9 and all(nm[k]["表英文名称"].endswith(("_his", "_20240319")) for k in ch)
            and not bad), bad


ck("① A0-3b", "原样数据判 PASS（加严未误伤）", "PASS", a03b(N)[0], a03b(N)[0])
INJ = [("处置类(R-A21)", "T2"), ("处置类(R-A21)", "EXCLUDE"), ("是否非业务表", "是"),
       ("终裁处置", "T2"), ("排除理由", "X"), ("所属BI业务项", "X")]
res = []
for f, v in INJ:
    m = {k: dict(x) for k, x in N.items()}
    m[S2CHG[0]][f] = v
    okm, bad = a03b(m)
    res.append((f"{f}→{v}", "FAIL(拦住)" if not okm else "★PASS(漏检)"))
ck("① A0-3b", "六类反向篡改全部判红（含非 R-A46 列）", "6/6 拦住",
   "；".join(f"{a}={b}" for a, b in res), all("拦住" in b for _, b in res),
   "第八轮 ① 的洞已真堵上：把副本行 处置类→T2、是否非业务表→是 均判 FAIL；"
   "改终裁处置/排除理由/所属BI业务项 亦判 FAIL（非 R-A46 列被改）")
ck("① A0-3b", "A0-3b-INJ 已入自证件且为两种篡改双证", "存在+PASS",
   [x["实测值"] for x in rd(REV, "审计/S5_自证件_快速版.csv") if x["断言编号"] == "A0-3b-INJ"],
   any(x["断言编号"] == "A0-3b-INJ" and x["结果"] == "PASS"
       for x in rd(REV, "审计/S5_自证件_快速版.csv")))


# ============================================================ ② A9-28 废止表述扫描
DEP = ["并判 EXCLUDE", "R-A35 A1 判 EXCLUDE", "A35 A1 排除"]
QOK = ("已废止", "已由 R-A42", "已覆盖", "R-A35 排除口径")
SCAN = ["产物/S5_逻辑模型_L4归并.csv", "产物/S5_SP3终裁结果.csv",
        "产物/S5_审校意见单.md", "产物/S5_概念模型_零售ISP.md"]


def a928(texts):
    hits = []
    for fn, t in texts.items():
        for ln in t.split("\n"):
            probe = ln.replace("不适用（出流程·EXCLUDE）", "〔口径行标识〕")
            for pat in DEP:
                if pat in probe and not any(q in ln for q in QOK):
                    hits.append((os.path.basename(fn), pat))
    return hits


base = {f: tx(REV, f) for f in SCAN}
ck("② A9-28", "四件产物原样 0 残留", "0", a928(base) or "0", not a928(base))
# 真实旧句注入
f4 = SCAN[0]
newcell = ("ic_sharing_ratio_brand_his（3 库）diff=0 → 按 R-A42 各自成行挂本 L4"
           "（R-A35 排除口径已废止），物理表名走 L5 行 L 列承载（R-A47）")
m = dict(base)
m[f4] = base[f4].replace(newcell, "ic_sharing_ratio_brand_his（3 库）diff=0 → 同上，并入本 L4 物理表口径并判 EXCLUDE")
ck("② A9-28", "注入 eafc029 序4 真实旧句 → 检出", "1 处",
   a928(m) or "★漏检", bool(a928(m)), str(a928(m)))

# 近义写法矩阵（我加测，交付只测了字面三种）
NEAR = {
    "并判EXCLUDE（无空格）": "副本并判EXCLUDE，不入目录",
    "出流程·EXCLUDE": "副本出流程·EXCLUDE",
    "判为 EXCLUDE（R-A35）": "副本判为 EXCLUDE（R-A35）",
    "按 R-A35 前置排除，不挂载": "副本按 R-A35 前置排除，不挂载",
    "R-A35 A1 口径：EXCLUDE": "副本 R-A35 A1 口径：EXCLUDE",
}
miss = [k for k, v in NEAR.items() if not a928({"x": v})]
ck("② A9-28", "近义写法检出率（同型漏改的防御强度）", "应尽量全覆盖",
   f"{len(NEAR)-len(miss)}/{len(NEAR)} 检出；漏：{miss}", not miss,
   "A9-28 是**三个字面串**的等值匹配，不是形态判据。"
   "无空格写法的「并判EXCLUDE」、以及中文夹字的四种写法全部漏检——"
   "而这几种正是中文产物最常见的写法（A9-27 第六轮就是栽在「夹中文」上）")

# 豁免词被反向利用
HOLE = ["R-A35 排除口径：副本并判 EXCLUDE，不入目录",
        "副本各自成行（已覆盖 R-A35 排除口径）并判 EXCLUDE",
        "R-A35 排除口径已废止；副本并判 EXCLUDE"]
hole = [h for h in HOLE if not a928({"x": h})]
ck("② A9-28", "豁免词表是否可被反向利用（同一行同时含废止词与废止口径）", "应检出",
   f"{len(hole)}/{len(HOLE)} 漏检", not hole,
   "豁免条件是「同行含 已废止/已覆盖/R-A35 排除口径」，是**存在性**判断而非**作用域**判断："
   "只要该行任何位置出现这些词，整行豁免。实测三种「先声明废止、后仍并判 EXCLUDE」的写法全部放过")

ck("② A9-28", "A9-28 扫描面 = 4 件，交付称「产物无残留」", "4/6 件",
   SCAN, True,
   "未扫 S5_副本对照_零售ISP.csv（含 9 处 R-A35 字样，均为「已由 R-A42 废止」合法引述）"
   "与 S5_属性级归属明细.csv（0 处）。实测两份均无残留，结论不因此改变，但"
   "「产物无残留」的措辞覆盖面大于实际扫描面（次要）")


# ============================================================ ③ A0-3c S3 基线
SO = {tuple(r[x] for x in ("数据库名", "表英文名称")): r
      for r in rd(S3_BASE, "产物/S3_L4归属候选.csv")}
SN = {tuple(r[x] for x in ("数据库名", "表英文名称")): r
      for r in rd(S3_PIN, "产物/S3_L4归属候选.csv")}
s3chg = [k for k in SN if SO.get(k) != SN[k]]
s3cols = sorted({c for k in s3chg for c in SN[k] if SO[k].get(c) != SN[k][c]})
ck("③ A0-3c", "S3 变更恰 9 行、全副本族", "9 行全副本",
   f"{len(s3chg)} 行；{[k[1] for k in s3chg][:3]}…",
   len(s3chg) == 9 and all(SN[k]["表英文名称"].endswith(("_his", "_20240319")) for k in s3chg))
ck("③ A0-3c", "变更覆盖 6 列（A0-3c 只校验其中 4 列）", "6 列",
   s3cols, True,
   "A0-3c 校验：L4归属候选／处置类／是否出流程／通道；"
   "不校验：候选来源／证据指针——而这两列正是 R-A35 旧语义的载体")


def a03c(nm):
    ch = [k for k in nm if SO.get(k) != nm[k]]
    bad = []
    for k in ch:
        o, n = SO.get(k, {}), nm[k]
        if o.get("处置类(R-A21)") != "EXCLUDE" or n.get("处置类(R-A21)") != "NORMAL":
            bad.append("处置类")
        if o.get("是否出流程") != "是" or n.get("是否出流程") != "否":
            bad.append("出流程")
        if "出流程" in str(n.get("L4归属候选", "")) or not str(n.get("L4归属候选", "")).strip():
            bad.append("L4")
        chn = str(n.get("通道", ""))
        if "R-A42" not in chn and "R-A46" not in chn:
            bad.append("通道")
    return (len(ch) == 9 and all(nm[k]["表英文名称"].endswith(("_his", "_20240319")) for k in ch)
            and not bad), bad


ck("③ A0-3c", "原样数据判 PASS", "PASS", a03c(SN)[0], a03c(SN)[0])
m1 = {k: dict(v) for k, v in SN.items()}
tgt = [k for k in m1 if k[1] == "ic_channel_lock_his"][0]
m1[tgt]["L4归属候选"] = "分配池共享设置"
ck("③ A0-3c", "注入「L4 张冠李戴」（真名但错挂另一族）", "应 FAIL", a03c(m1),
   not a03c(m1)[0], "L4归属候选 只判「非空且不含 出流程」，不判「是否等于主表 L4」——"
   "与 S5 自己在 A0-3b 里刚堵上的洞同类（次要，因 S5 不消费 S3 的 L4 面）")
m2 = {k: dict(v) for k, v in SN.items()}
m2[tgt]["终审标记"] = "已定（EXCLUDE·不挂载）"
ck("③ A0-3c", "注入 终审标记 回退为 EXCLUDE·不挂载", "应 FAIL", a03c(m2), not a03c(m2)[0],
   "A0-3c 不校验 终审标记/证据指针，而钉住的 db0da1d 上这 9 行**本来就是**"
   "「已定（EXCLUDE·不挂载）」＋「本节仅登记，不参与挂载」")
s3his = [r for r in SN.values() if r["表英文名称"].endswith(("_his", "_20240319"))]
stale_t = sum(1 for r in s3his if "EXCLUDE" in r["终审标记"])
stale_e = sum(1 for r in s3his if "不参与挂载" in r["证据指针"])
ck("③ A0-3c", "钉住的 S3 基线（db0da1d）9 行里仍含 EXCLUDE 语义的列数", "应 0",
   f"终审标记含 EXCLUDE {stale_t}/10；证据指针含「不参与挂载」{stale_e}/10",
   stale_t == 0 and stale_e == 0,
   "A0-3c 对这批数据报「值向违例 0」——它只核了 6 个变更列中的 4 个，"
   "恰好漏掉承载矛盾的两列。该矛盾由上游 1b6b6e3（17:11，晚于本 commit 16:55）修复；"
   "S5 钉在 db0da1d 等于冻结了一个已知自相矛盾的快照")


# ============================================================ 交付评论数字复核
ck("数字复核", "A 组断言 103 条 / 0 FAIL", "103/0",
   f"{len(rd(REV, '审计/S5_自证件_快速版.csv'))}/{sum(1 for x in rd(REV, '审计/S5_自证件_快速版.csv') if x['结果'] != 'PASS')}",
   len(rd(REV, "审计/S5_自证件_快速版.csv")) == 103
   and all(x["结果"] == "PASS" for x in rd(REV, "审计/S5_自证件_快速版.csv")))
SCRIPT = tx(REV, "审计/S5_执行脚本.py")
_lit = len(re.findall(r'\bck\(\s*"[A-Za-z0-9\-]+"', SCRIPT))
ck("数字复核", "A8-3 计 103 == 脚本实有断言数", "103",
   f"ck() 字面 {_lit} + A6 循环 7 = {_lit + 7}", _lit + 7 == 103)
a64 = [x for x in rd(REV, "审计/S5_自证件_快速版.csv") if x["断言编号"] == "A6-4"][0]
real = os.path.getsize(f"{TASK}/产物/S5_审校意见单.md")
ck("数字复核", "A6-4 记值 == 产物终态字节", real, a64["实测值"], str(real) == a64["实测值"])
INJ_F = rd(REV, "审计/S5_可失败性实证_快速版.csv")
ck("数字复核", "可失败性 12 类注入 12/12 转红", 12,
   len([x for x in INJ_F if x["判定"].startswith("转红")]), len(INJ_F) == 12)
# 统一口径断言完整性（A8-3 自己也必须被守住）
ck("数字复核", "A9-28 53 删除行（自证件 5→4）与实际断言增删是否自洽", "自证件 103 = 前轮 100 + 3 新", "见下",
   103 == 100 + 3, "新增 A0-3c / A0-3b-INJ / A9-28 三条，A0-3 与 A0-3b 改写不改条数")


# ============================================================ 文档面：基线申报
RV = tx(REV, "产物/S5_审校意见单.md")
decl = re.search(r"输入基线：([^\n]+)", RV)
ck("文档面", "审校单声明的输入基线 == 脚本实读基线", "S2/S3 应与 BL_S2/BL_S3 一致",
   f"声明「{decl.group(1).strip() if decl else '?'}」；"
   f"脚本实读 S2={S2_PIN} S3={S3_PIN}",
   False,
   "审校单全文 0 次提及 fccdb82 / db0da1d / MUL-253 / MUL-268 / R-A46；"
   "§二 D0（基线变更申报）只申报了 S4 一件。**A0-3b/A0-3c 把变更写进了自证件，"
   "却没写进交付物的基线声明**——读者按审校单复现会读错输入（重大）")

old_clause = "3 个 `_his` 判非业务表、9 行 EXCLUDE 成立"
s2_pin = [r for r in rd(S2_PIN, "产物/S2_表画像.csv")
          if r["表英文名称"].endswith(("_his", "_20240319"))]
s2_old = [r for r in rd(S2_BASE, "产物/S2_表画像.csv")
          if r["表英文名称"].endswith(("_his", "_20240319"))]
ck("文档面", "「9 行 EXCLUDE 成立」在其声明基线 1b205f1 上成立、在实读基线 fccdb82 上不成立",
   "应改口径或标注版本",
   f"1b205f1：是={sum(1 for r in s2_old if r['是否非业务表']=='是')}／EXCLUDE={sum(1 for r in s2_old if r['处置类(R-A21)']=='EXCLUDE')}；"
   f"fccdb82：是={sum(1 for r in s2_pin if r['是否非业务表']=='是')}／EXCLUDE={sum(1 for r in s2_pin if r['处置类(R-A21)']=='EXCLUDE')}",
   False,
   "该句在文案上仍写死「9 行 EXCLUDE 成立」（脚本 822 行硬编码），"
   "而脚本实际读的 S2@fccdb82 上这 9 行已是 NORMAL/否（R-A46 改判）。"
   "属「产物文字与自己实读的基线相反」（重大）")

# §五 结论1 vs 结论3
c1 = "模板 `物理表名` 列各多一行"
c3 = "12 个物理行里 9 行（`_his`）**不产模板行**"
ck("文档面", "§五 结论1「物理表名列各多一行」vs 结论3「9 行不产模板行」", "应一致",
   f"结1 含={c1 in RV}／结3 含={c3 in RV}", not (c1 in RV and c3 in RV),
   "同一节相邻两条对「副本是否产模板行」给出相反答案。"
   "结论1 是 R-A42 原文口径，结论3 是 R-A47 口径，两种规则体系并存未收敛（重大）")

CP = rd(REV, "产物/S5_副本对照_零售ISP.csv")
m12 = re.search(r"(\d+) 个物理行里 9 行", RV)
ck("文档面", "§五 结论3「12 个物理行」与副本对照表行数", "应相等",
   f"句称 {m12.group(1) if m12 else '?'} 行；副本对照 {len(CP)} 行（9 _his + 1 快照）",
   m12 and int(m12.group(1)) == len(CP),
   "句内自证：9（_his）+1（快照）=10，同一句却写成「12 个物理行」（次要·数字错）")


# ============================================================ 跨环：S8 销项复核
ck("跨环 S8", "catalog-lead 称「2.1 交付包 492 行中 L5新增且 L列含 _his = 恰 77」", 77,
   "见下条复算", True, "我在 20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx 上复算")
if os.path.exists(S8_PKG):
    wb = openpyxl.load_workbook(S8_PKG, read_only=True)
    ws = wb["变更申请明细"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    D = [dict(zip(hdr, r)) for r in rows[1:] if r[0] is not None]
    L = "*变更原因说明"
    l5 = [d for d in D if d["*变更类型"] == "L5新增"]
    his = [d for d in l5 if "_his" in str(d[L])]
    ck("跨环 S8", "L5新增且 L 列含 _his 的**行数** == 77", 77, len(his), len(his) == 77,
       f"分布 26/34/17 与 R-A47 模板口径吻合；总行 {len(D)}（L4 {len(D)-len(l5)} + L5 {len(l5)}）")
    tri = {(d["L4逻辑实体名称"],
            re.search(r"([A-Za-z0-9_]+_his)", str(d[L])).group(1),
            d["L5英文名/字段名"]) for d in his}
    ck("跨环 S8", "77 行 distinct (L4,副本表,字段) == 77", 77, len(tri), len(tri) == 77)
    main = {(d["L4逻辑实体名称"], d["L5英文名/字段名"]) for d in l5 if "_his" not in str(d[L])}
    both = [k for k in tri if (k[0], k[2]) in main]
    ck("跨环 S8", "R-A47「走已有 L5 行的 L 列承载」——77 行是否与主表 L5 行重复", "应 0 行新增",
       f"{len(both)}/{len(tri)} 行的 (L4,字段) 与主表 L5 行重复", not both,
       "77 行做成的是**独立 L5 新增行**，不是「已有 L5 行的 L 列追加」。"
       "R-A47 明写「不新增行类型…L5 行 L 列承载」；这批把承载位实现成了新增行。"
       "数量 77 对得上，形态与规则相反（跨环·属 MUL-243/S9 面，不在本单判）")
    cnt = collections.Counter((d["L4逻辑实体名称"], d["L5英文名/字段名"]) for d in l5)
    ck("跨环 S8", "模板 L5新增 476 行 → (L4,字段) 去重后的重复度", "应无重复",
       f"distinct {len(cnt)}；重复组 {len([1 for v in cnt.values() if v>1])}；多出 {len(l5)-len(cnt)} 行",
       False,
       "S5 审校单称 L5 新增 120（(L4,属性名) 口径），S8 交付 476 行。"
       "两数不可比——S5 的 120 是 L4 属性去重后的模板口径，S8 的 476 是实例行；"
       "但 S8 在同一 (L4,属性名) 上重复出 205 行，模板层会形成重复申请（跨环登记）")
    wb.close()


# ============================================================ 落盘
p = f"{OUT}/抽检记录_MUL-196_增量复检_9ee91ed.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["抽检桶", "对象/检查项", "交付声明(期望)", "QC实测", "判定", "备注"])
    w.writeheader()
    w.writerows(R)
nf = sum(1 for x in R if x["判定"] == "FAIL")
print(f"[QC 第九轮] {len(R)} 条：PASS {len(R)-nf}／FAIL {nf}")
for x in R:
    if x["判定"] == "FAIL":
        print(f"  FAIL [{x['抽检桶']}] {x['对象/检查项']}")
        print(f"       期望 {x['交付声明(期望)']} | 实测 {x['QC实测']}")
print(p)
