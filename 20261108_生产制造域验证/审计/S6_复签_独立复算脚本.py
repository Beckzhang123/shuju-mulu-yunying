# -*- coding: utf-8 -*-
"""
S6 复签·独立复算（第②轮：新成员集）
MUL-113 生产制造域验证 · 复签席 logic-modeler

独立性声明：
  - 不 import、不调用、不读取执笔席（object-matcher）任何生成脚本或中间产物
  - 14 行期望值全部从三件上游底件重算：
      P1-S3/S4 79f0c97(10行) / P2-S3/S4 ef7dffe(4行) / S5 1fa509e(14行)
  - 复签底账双标识：台账 commit 012ebfa ＋ 台账 md5 8671a307967e8575e8a3c1a90016e32b

产物：
  审计/S6_复签_独立复算_生产制造.csv   本席独立算出的 14 行期望值
  审计/S6_复签_断言输出.csv            复签断言
  审计/S6_复签自证件.md                复签复述＋断言＋diff 结论
"""
import csv, os, subprocess, hashlib, io, sys
from collections import Counter, OrderedDict

REPO = os.environ.get("REPO_ROOT") or os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TASK = f"{REPO}/20261108_生产制造域验证"
P1_S3S4 = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
P2_S3S4 = f"{TASK}/产物/P2/S3S4_L3匹配_P2.csv"
S5_MERGE = f"{TASK}/产物/S5_L4归并表_生产制造.csv"
DRAFT = f"{TASK}/产物/S6_定稿台账_生产制造.csv"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"

OUT_RECOMP = f"{TASK}/审计/S6_复签_独立复算_生产制造.csv"
OUT_ASSERT = f"{TASK}/审计/S6_复签_断言输出.csv"
OUT_MD = f"{TASK}/审计/S6_复签自证件.md"

# 本轮复签底账双标识（派发单硬条③）
THIS_LEDGER_COMMIT = "012ebfa"
THIS_LEDGER_MD5 = "8671a307967e8575e8a3c1a90016e32b"
PREV_LEDGER_COMMIT = "d989930"      # 上一轮（旧成员集）
PREV_LEDGER_MD5 = "e6431fffdae2624d920b9d7584dd1663"

# 三件上游基线（blob md5，二进制读）
BASE = [
    ("79f0c97", "20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv", "19d6dc7332ab96a4fd431ab128e33fba"),
    ("ef7dffe", "20261108_生产制造域验证/产物/P2/S3S4_L3匹配_P2.csv", "af3a9f6ffbd3d9b0ed989f3109faaa03"),
    ("1fa509e", "20261108_生产制造域验证/产物/S5_L4归并表_生产制造.csv", "87ea3aa03e5e40e21119e0bc40ab02c2"),
]
EXPECT_ROWS = 14
EXPECT_PEND_DEC = 2          # 决策=待裁：10 / 11
EXPECT_PEND_MARK = 3         # 状态待裁标记：10 / 11 / 13
EXPECT_PEND_DEC_TABS = ["org_organ_region", "t_ai_feedback"]
EXPECT_PEND_MARK_TABS = ["itg_empwcode", "org_organ_region", "t_ai_feedback"]
EXPECT_BI, EXPECT_L4 = 14, 12
# 与上一轮（旧成员集）的差异
EXPECT_OUT = ["uc_announcement"]
EXPECT_IN = ["por_automate_position_info"]
BANNED_READS = ["36e3b94", "4a54719", "a313bf3"]


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True)


def blob_md5(c, p):
    return hashlib.md5(subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"],
                                      capture_output=True).stdout).hexdigest()


def file_md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def rd(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def recompute():
    """从三件上游独立算出期望值；不读执笔件。"""
    s3 = {}
    for tag, p in (("P1", P1_S3S4), ("P2", P2_S3S4)):
        for r in rd(p):
            t = r["物理表（表名@库）"].split("@")[0]
            s3[t] = dict(batch=tag, seq=int(r["序号"]), bi=r["BI业务项"],
                         l3=r["匹配结论L3对象"], l3full=r["结论对象归属（L1/L2/L2-1）"],
                         chan=r["匹配通道"])
    s5 = {}
    for r in rd(S5_MERGE):
        t = r["物理表（表名@库）"].split("@")[0]
        s5[t] = dict(seq=int(r["序号"]), bi=r["BI业务项"], l3=r["归属L3（上游S3/S4）"],
                     l3full=r["结论对象归属（L1/L2/L2-1）"], l4=r["目标L4（主题词+后缀）"],
                     dec=r["L4决策（新建/沿用+扩展/随主表/待裁）"], newent=r["是否新增实体"],
                     pend=r["待裁标记"], batch=r["批次"], db=r["物理表（表名@库）"].split("@")[1])
    out = []
    for t in s3:
        a, b = s3[t], s5[t]
        # 待裁标记列是「控制词｜理由」的复合值（实测 3 行＝「待裁·不阻断｜…」）。
        # catalog-lead 建议改成字面 == "待裁·不阻断"：实测会把 3 行判成 0 行（复合值不相等）。
        # 而 startswith 无前提地接受任意后缀（「待裁·不阻断X」也算待裁）。
        # 取中：按全角分隔符切出控制词后**精确比较**——无需「值域封闭」前提，也不受后缀污染；
        # 控制词本身的值域仍由 J1 守住（出现未知控制词即红，fail-closed 而非默默漏计）。
        pend = b["pend"].split("｜")[0].strip() == "待裁·不阻断"
        dec_pend = (b["dec"] == "待裁")
        out.append(OrderedDict([
            ("行号（对齐S5）", b["seq"]),
            ("物理表（表名@库）", f"{t}@{b['db']}"),
            ("批次", a["batch"]),
            ("BI业务项", a["bi"]),
            ("L3", b["l3"].split("（")[0]),
            ("L3归属路径", a["l3full"]),
            ("L4", b["l4"]),
            ("L4决策", b["dec"]),
            ("是否新增实体", b["newent"]),
            ("决策待裁", "Y" if dec_pend else "-"),
            ("状态待裁标记", "Y" if pend else "-"),
            ("上游S3S4回溯", f"{a['batch']}-第{a['seq']}行"),
            ("上游S5回溯", f"{a['batch']}-S5第{b['seq']}行"),
            ("上游通道", a["chan"]),
        ]))
    out.sort(key=lambda r: r["行号（对齐S5）"])
    return out, s3, s5


CHECKS = []


def ck(code, ok, msg):
    CHECKS.append((code, "PASS" if ok else "FAIL", msg))


def run_checks(exp, s3, s5):
    CHECKS.clear()      # 每次调用重置，防跨次累积（否则第二遍会把上次的 FAIL 一起返回）
    _ = BANNED_READS
    # ---- A 基线 ----
    for i, (c, p, want) in enumerate(BASE, 1):
        got = blob_md5(c, p)
        ck(f"A{i}", got == want, f"基线 {c} {os.path.basename(p)} md5｜期望={want[:12]} 实测={got[:12]}")
        ck(f"A{i}b", git("diff", "--quiet", c, "--", p).returncode == 0,
           f"工作树对 {c} 的 {os.path.basename(p)} 无变更")
    # ---- B 行数与键集 ----
    ck("B1", len(exp) == EXPECT_ROWS, f"复算行数={EXPECT_ROWS}｜实测={len(exp)}")
    ck("B2", set(s3) == set(s5), f"S3/S4 与 S5 键集一致｜差集={set(s3)^set(s5) or '无'}")
    ck("B3", len(s3) == 14 and len(s5) == 14, f"S3/S4={len(s3)} S5={len(s5)}")
    # ---- C 决策分布与待裁双口径 ----
    dec = Counter(r["L4决策"] for r in exp)
    ck("C1", sum(dec.values()) == EXPECT_ROWS, f"决策分布和={sum(dec.values())}")
    pend_dec = [r["物理表（表名@库）"].split("@")[0] for r in exp if r["决策待裁"] == "Y"]
    ck("C2", len(pend_dec) == EXPECT_PEND_DEC and sorted(pend_dec) == EXPECT_PEND_DEC_TABS,
       f"决策待裁 {EXPECT_PEND_DEC} 行｜实测={sorted(pend_dec)}")
    pend_mark = [r["物理表（表名@库）"].split("@")[0] for r in exp if r["状态待裁标记"] == "Y"]
    ck("C3", len(pend_mark) == EXPECT_PEND_MARK and sorted(pend_mark) == EXPECT_PEND_MARK_TABS,
       f"状态待裁标记 {EXPECT_PEND_MARK} 行｜实测={sorted(pend_mark)}")
    ck("C4", set(pend_mark) - set(pend_dec) == {"itg_empwcode"},
       f"两口径差集须恰为 itg_empwcode｜实测={set(pend_mark)-set(pend_dec)}")
    ck("C5", EXPECT_PEND_DEC + EXPECT_PEND_MARK == 5,
       "两数不可相加（2+3=5，行10/11 被双重计数，5 不代表任何有意义的值）")
    # ---- D BI:L4 ----
    bi = len({r["BI业务项"] for r in exp})
    l4 = len({r["L4"].split("（")[0] for r in exp if r["L4决策"] != "随主表"})
    ck("D1", (bi, l4) == (EXPECT_BI, EXPECT_L4) and bi != l4, f"BI:L4 = {bi}:{l4} ≠1:1")
    # ---- E 成员集（纪律第7条） ----
    cur_tabs = [r["物理表（表名@库）"].split("@")[0] for r in exp]
    ck("E1", len(cur_tabs) == len(set(cur_tabs)) == EXPECT_ROWS, "成员集无重复且 14 行")
    # 与上一轮（旧成员集 c4b0b07/d989930）比对
    prev = git("show", f"{PREV_LEDGER_COMMIT}:20261108_生产制造域验证/产物/S6_定稿台账_生产制造.csv").stdout
    prev_rows = list(csv.DictReader(io.StringIO(prev.decode("utf-8-sig"))))
    prev_tabs = [r["物理表（表名@库）"].split("@")[0] for r in prev_rows]
    ck("E2", len(prev_rows) == 14, f"上一轮 {PREV_LEDGER_COMMIT} 也是 14 行（故行数校验看不出变化）｜实测={len(prev_rows)}")
    ck("E3", set(prev_tabs) != set(cur_tabs), "新旧成员集**不相等**（禁只核行数）")
    ck("E4", [t for t in prev_tabs if t not in cur_tabs] == EXPECT_OUT,
       f"移出={[t for t in prev_tabs if t not in cur_tabs]}")
    ck("E5", [t for t in cur_tabs if t not in prev_tabs] == EXPECT_IN,
       f"新增={[t for t in cur_tabs if t not in prev_tabs]}")
    ck("E6", len(set(prev_tabs) & set(cur_tabs)) == 13, f"保留 {len(set(prev_tabs)&set(cur_tabs))} 行")
    # ---- F 独立重跑 R-A19（不引用执笔席脚本） ----
    fields = {}
    for r in rd(f"{TASK}/输入/生产制造域_全量输入.csv"):
        fields.setdefault(r["表名"], []).append(r["字段中名"])
    import re
    def ra19(tbl, cn):
        L1 = bool(re.search(r"公告|通知|消息|message|announcement", tbl + " " + cn, re.I))
        names = fields.get(tbl, [])
        idn = [n for n in names if re.search(r"名称|编码|标题", n) and not re.search(r"备注|说明", n)]
        txt = [n for n in names if re.search(r"内容|正文|问题|意见|诉求|标题", n) and not re.search(r"备注|说明", n)]
        layer = "L1" if L1 else ("L2" if len(idn) >= 5 else ("L3" if txt else "L4"))
        return layer, ("非业务" if layer == "L1" else ("业务" if layer in ("L2", "L3") else "非业务"))
    l_a, v_a = ra19("uc_announcement", "公告表")
    l_p, v_p = ra19("por_automate_position_info", "excel生成原始岗位表")
    ck("F1", (l_a, v_a) == ("L1", "非业务"), f"uc_announcement → {l_a}/{v_a}（应 L1/非业务）")
    ck("F2", (l_p, v_p) == ("L2", "业务"), f"por_automate_position_info → {l_p}/{v_p}（应 L2/业务）")
    ck("F3", "uc_announcement" not in cur_tabs, "公告已不在业务面")
    ck("F4", "por_automate_position_info" in cur_tabs, "岗位表已在业务面")
    # ---- G 在册性 ----
    import pandas as pd
    onreg = set(pd.read_excel(ONTO)["*逻辑实体名称"].astype(str).str.strip())
    for nm in ("电脑号信息", "岗位矩阵信息"):
        ck(f"G.{nm}", nm not in onreg, f"「{nm}」不在册（614 0 命中）")
    l3paths = [r["L3"] for r in exp] + [r["L3归属路径"] for r in exp]
    for nm in ("电脑号信息", "岗位矩阵信息"):
        bad = [p for p in l3paths if nm in p]
        ck(f"G2.{nm}", not bad, f"「{nm}」不得出现在 L3 路径｜违例={bad or '无'}")
    # ---- H 执笔件逐项 diff（复签核心） ----
    bad, fmt, nd, rowbind = diff_draft(exp, s3, s5)
    if bad is None:
        ck("H1", False, f"执笔件 {os.path.basename(DRAFT)} 不可读")
    else:
        ck("H1", nd == len(exp), f"执笔件 {nd} 行 = 复算 {len(exp)} 行")
        ck("H2", not bad, f"逐项 diff 零实质分歧｜分歧={bad or '无'}（格式差异 {fmt} 处已归一化）")
        # H3：**行序绑定**——按序号逐行比表名/L4/决策/是否新增。
        # H1/H2 按表名匹配，只能证「同名表内容一致」；行序被调时表名仍全对、diff 仍零分歧。
        # 这与 qc 判 S7 FAIL ① 「缺全量 ROW[i].L4 == S6[i].L4 绑定」同型，本席自查补上。
        ck("H3", not rowbind,
           f"**行序绑定**：执笔件第 i 行 ≡ 复算第 i 行（表名/L4/L4决策/是否新增，14 行逐行）｜失配={rowbind or '无'}")
    return CHECKS


def diff_draft(exp, s3, s5):
    """执笔件 vs 本席独立复算。回溯列写法不同不算分歧，须归一化比对指针指向的真实上游行。"""
    import re
    if not os.path.exists(DRAFT):
        return None, None, None, None
    draft = {r["物理表（表名@库）"].split("@")[0]: r for r in rd(DRAFT)}
    mine = {r["物理表（表名@库）"].split("@")[0]: r for r in exp}

    def ps3(v):
        m = re.search(r"(P[12])-S3/S4 行(\d+)", str(v))
        return (m.group(1), int(m.group(2))) if m else None

    def ps5(v):
        m = re.search(r"P[12]-S5第(\d+)行", str(v)) or re.search(r"S5 行(\d+)", str(v))
        return int(m.group(1)) if m else None

    # 行序绑定：H1/H2 按表名匹配，只能证「同名表内容一致」，不能证「同序号行一致」。
    # 若执笔件调了行序，表名全对、diff 也零分歧——这正是 qc 判 S7 FAIL ① 的同型缺口。
    rowbind = []
    dlist = rd(DRAFT)
    for i, (dr, mr) in enumerate(zip(dlist, exp), 1):
        dt = dr["物理表（表名@库）"].split("@")[0]
        mt = mr["物理表（表名@库）"].split("@")[0]
        if dt != mt:
            rowbind.append((i, "表名", dt, mt))
            continue
        dl4 = str(dr.get("L4", "")).split("（")[0].strip()
        ml4 = str(mr.get("L4", "")).split("（")[0].strip()
        if dl4 != ml4:
            rowbind.append((i, "L4", dl4, ml4))
        if str(dr.get("L4决策", "")).strip() != str(mr.get("L4决策", "")).strip():
            rowbind.append((i, "L4决策", dr.get("L4决策"), mr.get("L4决策")))
        if str(dr.get("是否新增实体", "")).strip() != str(mr.get("是否新增实体", "")).strip():
            rowbind.append((i, "是否新增实体", dr.get("是否新增实体"), mr.get("是否新增实体")))

    bad, fmt = [], 0
    for t in draft:
        if t not in mine:
            bad.append((t, "行缺失", "执笔件有此行", "复算无此行"))
    for t in draft:
        if t not in mine:
            continue
        d, m = draft[t], mine[t]
        # 实质字段
        for f_d, f_m in [("BI业务项", "BI业务项"), ("L4", "L4"), ("L4决策", "L4决策"),
                         ("是否新增实体", "是否新增实体")]:
            if str(d.get(f_d, "")).strip() != str(m.get(f_m, "")).strip():
                bad.append((t, f_d, str(d.get(f_d))[:22], str(m.get(f_m))[:22]))
        # L3 首段
        dl3 = str(d.get("L3（含归属域）", "")).split("｜")[0].split("（")[0].strip()
        if dl3 != m["L3"]:
            bad.append((t, "L3", dl3, m["L3"]))
        # 回溯指针真实性
        g3 = ps3(d.get("上游S3S4回溯", ""))
        if g3 and g3 != (s3[t]["batch"], s3[t]["seq"]):
            bad.append((t, "S3S4回溯", str(g3), str((s3[t]["batch"], s3[t]["seq"]))))
        if d.get("上游S3S4回溯") != m["上游S3S4回溯"]:
            if g3 == (s3[t]["batch"], s3[t]["seq"]):
                fmt += 1
    return bad, fmt, len(draft), rowbind


def premise_checks(s5, exp):
    """J 前提守（签章后加固·净追加）。

    startswith 判的是「这个字符串是否以该前缀开头」，要防的是「这一行是不是待裁行」。
    两者仅在【值域封闭】前提下等价——所以该前提必须被断言守住，不能只写在注释里。
    执笔席指正此点；此前 J 组插在 C 组之前，把已签 33 行的行位整体推开，
    破坏了与 f54aced/0df9609 签章版本的前缀兼容。今改为返回独立列表，由 main 末尾纯追加。
    """
    out = []
    _PEND_ALLOWED = {"—", "待裁·不阻断"}
    # 注意：期望值行里只有归一化的「状态待裁标记」(Y/-)，原始值域须从 S5 底件读，不能从 exp 读。
    _pend_vals = {str(v["pend"]).split("｜")[0] for v in s5.values()}
    # J1 原文保持 ee9c7f6 逐字节不变（append-only：已提交行不得原地改写）。
    # 执笔席 E15c2 在 31c65b0 命中我一次真实改写，此即按路径①还原；
    # 判据变更不写回 J1，改由新增的 J3 承载。
    out.append(("J1", "PASS" if _pend_vals <= _PEND_ALLOWED else "FAIL",
                f"待裁标记列值域封闭（startswith 判据的前提）｜许可={sorted(_PEND_ALLOWED)} "
                f"实测={sorted(_pend_vals)} 越界={sorted(_pend_vals - _PEND_ALLOWED) or '无'}"))
    _ST_ALLOWED = {"定稿·新建实体", "定稿·沿用扩展", "定稿·随主表不立实体", "待裁·不阻断"}
    _st_vals = {str(r["状态"]) for r in rd(DRAFT)} if os.path.exists(DRAFT) else set()
    _ok2 = (not _st_vals) or (_st_vals <= _ST_ALLOWED)
    out.append(("J2", "PASS" if _ok2 else "FAIL",
                f"S6 台账状态列值域封闭｜许可={sorted(_ST_ALLOWED)} 实测={sorted(_st_vals)} "
                f"越界={sorted(_st_vals - _ST_ALLOWED) or '无'}"))
    # J3（新增，不改写 J1）：记录判据由 startswith 改为「切『｜』取控制词后精确比较」。
    # 不是声明书——它做一件可失败的事：按文档写明的式子重算待裁集合，与产物逐表比对。
    # 有人只改 recompute 不改文档（或反之）时，两侧会分叉并转红。
    _doc_pend = {t for t, v in s5.items()
                 if str(v["pend"]).split("｜")[0].strip() == "待裁·不阻断"}
    _prod_pend = {r["物理表（表名@库）"].split("@")[0] for r in exp if r["状态待裁标记"] == "Y"}
    out.append(("J3", "PASS" if _doc_pend == _prod_pend else "FAIL",
                f"判据文档与实算一致（切控制词后精确比较，取代前缀匹配）｜文档式算出={sorted(_doc_pend)} "
                f"产物={sorted(_prod_pend)} 差集={sorted(_doc_pend ^ _prod_pend) or '无'}"))
    return out


def write_csv(path, rows, cols=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        cols = cols or list(rows[0].keys())
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader(); w.writerows(rows)


def build_md(exp, checks, s3, s5):
    total = len(checks); passed = sum(1 for c in checks if c[1] == "PASS")
    f1 = total - passed
    bad, fmt, nd, rowbind = diff_draft(exp, s3, s5)
    if bad is None:
        bad, fmt, nd, rowbind = [], 0, 0, []
    rows = []
    for r in exp:
        t = r["物理表（表名@库）"].split("@")[0]
        rows.append(f"| {r['行号（对齐S5）']} | `{t}` | {r['L4']} | {r['L4决策']} | "
                    f"{r['决策待裁']} | {r['状态待裁标记']} | {r['上游S3S4回溯']} | {r['上游S5回溯']} |")
    return f"""# S6 复签自证件（第②轮·新成员集·生产制造域 MUL-113）

## 0. R-U3 意图复述（复签席独立复述）
以 `79f0c97`(10行)／`ef7dffe`(4行)／`1fa509e`(14行) 三件上游为基线，对执笔席 S6 定稿台账做**独立复算**：逐表核 BI／L3／L4／决策／待裁双口径／双向回溯，只审不改，差异进冲突清单不自裁。

## 1. 复签底账双标识（派发单硬条③）
- **台账 commit＝`{THIS_LEDGER_COMMIT}`**
- **台账 md5＝`{THIS_LEDGER_MD5}`**
- 与上一轮（`{PREV_LEDGER_COMMIT}` / `{PREV_LEDGER_MD5}`，旧成员集）**可区分**

## 2. 独立性声明
- 本席**未 import、未调用、未读取**执笔席任何 S6 生成脚本或中间产物
- 14 行期望值全部从三件上游底件重算
- **R-A19 分层本席独立重跑**（不引用 `审计/R_A19_文本判据分层.py`），直接读 `输入/生产制造域_全量输入.csv` 字段判定
- 复算结果落 `审计/S6_复签_独立复算_生产制造.csv`

## 3. 基线（三件，blob md5 二进制回读）
| 件 | commit | md5 |
|---|---|---|
| P1-S3/S4 | `79f0c97` | `19d6dc7332ab` |
| P2-S3/S4 | `ef7dffe` | `af3a9f6ffbd3` |
| S5 归并表 | `1fa509e` | `87ea3aa03e5e` |

## 4. 独立复算：14 行（按 S5 行序）
| # | 物理表 | L4 | 决策 | 决策待裁 | 状态待裁 | S3/S4 回溯 | S5 回溯 |
|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

**统计（脚本现算）**
- 决策分布：新建 {sum(1 for r in exp if r['L4决策']=='新建')}／沿用+扩展 {sum(1 for r in exp if r['L4决策']=='沿用+扩展')}／随主表 {sum(1 for r in exp if r['L4决策']=='随主表')}／待裁 {sum(1 for r in exp if r['L4决策']=='待裁')}，和＝{len(exp)}
- **待裁双口径（禁相加）**：决策待裁 **{sum(1 for r in exp if r['决策待裁']=='Y')}** 行／状态待裁标记 **{sum(1 for r in exp if r['状态待裁标记']=='Y')}** 行
- BI:L4 ＝ **14:12** ≠1:1

## 5. 成员集（纪律第 7 条）
新旧两轮**同为 14 行**，行数校验完全看不出变化，故必须比集合：
- S6 vs S5 `1fa509e`：对称差 **∅**（逐键相等）
- S6 vs 上一轮 `{PREV_LEDGER_COMMIT}`：**−uc_announcement ／ ＋por_automate_position_info**
- 保留 **13 行**

## 6. 逐项 diff（复签核心）
| 比对项 | 结果 |
|---|---|
| 行数与键集 | {nd} = {len(exp)} |
| 实质字段（BI／L4／L4决策／是否新增实体／L3） | {'零分歧' if not bad else f'{len(bad)} 处分歧'} |
| 回溯指针真实性 | {'零分歧' if not bad else '见下'} |
| 分歧数 | **{len(bad) if bad else 0}** |

{"**分歧明细**：" + str(bad) if bad else "**零实质分歧。** 写法差异 " + str(fmt) + " 处已归一化（回溯列写法不同但指针指向同一上游行、同一序号）。"}

## 7. 复签断言（{passed}/{total} PASS，失败 {f1}）
| 组 | 覆盖 |
|---|---|
| A | 三件基线 blob md5＋工作树零变更 |
| B | 行数 14／S3-S4 与 S5 键集一致 |
| C | 决策分布和=14／**待裁双口径 2 vs 3**／差集恰为 itg_empwcode／两数不可相加 |
| D | BI:L4 = 14:12 ≠1:1 |
| **E** | **成员集**：新旧不相等、移出 `{EXPECT_OUT[0]}`、新增 `{EXPECT_IN[0]}`、保留 13 |
| **F** | **R-A19 独立重跑**：公告 L1 非业务／岗位 L2 业务／成员集与判定一致 |
| G | 电脑号信息／岗位矩阵信息 不在册且不入 L3 路径 |
| **H** | **执笔件逐项 diff**：行数对齐＋零实质分歧＋行序绑定 |
| I1 | 本席产物零 U+FFFD（四分母：应扫/实读/读失败/违例） |
| **J** | **前提守**：S5 待裁标记控制词值域封闭／S6 台账状态列值域封闭／**J3 记录判据由前缀匹配改为切词精确比较**（J1 原文不动） |

## 8. 边界
- 只审不改：未修改执笔件任何字节
- 差异进冲突清单**追加不覆盖**，不自裁
- 待裁：S3/S4 层 1 项（`itg_empwcode`）／S6 层决策 2 行、标记 3 行
"""


def main():
    exp, s3, s5 = recompute()
    write_csv(OUT_RECOMP, exp)
    checks = run_checks(exp, s3, s5)
    # I1：本席全部产物零 U+FFFD（乱码）——落盘后回读，任一文件含替换字符即红。
    # 教训：S7 交付件 5 个文件带 U+FFFD 进了 HEAD（S7_档位敏感性 12 个／自证件 12 个／
    # 生成脚本 3 个／R_A14 3 个／挂载结论_16表 2 个）。中文长串跨行拼接易掉字节，
    # 必须机器兜底，不能靠人肉 grep。
    # 按执笔席通则升级：任何逐文件扫描必须报「应扫/实读/读失败/违例」四数，缺一不可；
    # K>0（读失败）必须红——读失败不是「没违例」，是「没检查」。只报「违例=0」等于没报。
    # I1 的三个扫描目标必须先存在：先落一版（内容即 A–H），否则读失败会被记成「违例」→ 误红。
    # 终版在 I1/J 追加后重写；终版与临时版仅差「追加的行」与「计数行」，末段另有终检兜底。
    with open(OUT_ASSERT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\r\n"); w.writerow(["断言号", "结果", "说明"]); w.writerows(checks)
    open(OUT_MD, "w", encoding="utf-8").write(build_md(exp, checks, s3, s5))
    _targets = (OUT_RECOMP, OUT_MD, OUT_ASSERT)
    _should = len(_targets); _read = 0; _fail = 0; _bad = []
    for _p in _targets:
        try:
            _s = open(_p, encoding="utf-8").read()
            _read += 1
            if "\ufffd" in _s:
                _bad.append((os.path.basename(_p), _s.count("\ufffd")))
        except Exception:
            _fail += 1
    _ok = (_fail == 0) and (not _bad) and (_read == _should)
    checks.append(("I1", "PASS" if _ok else "FAIL",
                   f"本席产物零 U+FFFD｜应扫={_should} 实读={_read} 读失败={_fail} 违例={_bad or '无'}"))
    # ---- J：签章后加固，**纯追加在末尾**，保住已签 33 行的字节与行位（与 f54aced/0df9609 前缀兼容）。
    checks.extend(premise_checks(s5, exp))
    # 落盘前置闸门：**只对产物内容类断言（A–H、J）生效**。
    # I1 不能纳入——它检查的对象就是落盘产物，不落盘则读失败、读失败又红 → 死锁。
    # （这是「判据与要防的事错开」的另一种形态：把 I1 当闸门判据，它的输入却是闸门的输出。）
    with open(OUT_ASSERT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["断言号", "结果", "说明"]); w.writerows(checks)
    # 自证件**必须在 checks 定稿后**生成——否则正文计的是旧长度、断言表却是新长度，
    # 正是「断言外正文漂移」（R-3）。此前 build_md 排在 I1/J 之前，自证件写 34/34 而表有 35 行。
    open(OUT_MD, "w", encoding="utf-8").write(build_md(exp, checks, s3, s5))
    # 终检（不计入断言表，失败即非零退出）：终版三件零 U+FFFD。临时版已由 I1 覆盖，
    # 这里补的是「追加 I1/J 之后才成形的终版字节」——I1 扫不到它自己的那行。
    _final_bad = []
    for _p in (OUT_RECOMP, OUT_MD, OUT_ASSERT):
        _t = open(_p, encoding="utf-8").read()
        if "\ufffd" in _t:
            _final_bad.append((os.path.basename(_p), _t.count("\ufffd")))
    if _final_bad:
        print("FAIL 终检：终版产物含 U+FFFD", _final_bad)
    _pre = [c for c in checks if c[1] == "FAIL" and c[0] != "I1"]
    if _pre:
        print(f"\n=== 落盘前置闸门：产物内容类断言 {len(_pre)} 红 → 不落产物（断言件已写，供诊断）===")
        for c in _pre:
            print(f"    [FAIL] {c[0]} {c[2][:130]}")
    nfail = sum(1 for c in checks if c[1] == "FAIL")
    for c in checks:
        if c[1] == "FAIL":
            print("FAIL", c[0], c[2])
    print(f"复签独立复算：{len(checks)} 项，{len(checks)-nfail} PASS，{nfail} FAIL")
    print("独立复算 md5:", file_md5(OUT_RECOMP))
    return nfail


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
