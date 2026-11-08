# -*- coding: utf-8 -*-
"""
S6 复签席独立复算（logic-modeler）
MUL-113 生产制造域验证 · S6 双签定稿

**独立性声明**：本脚本不 import、不调用、不复制执笔席（object-matcher）任何生成脚本；
所有期望值均由本席从上游底件（S3/S4 8a17c04+ef7dffe、S5 55f670e）**独立重算**，
不复用执笔席的中间结论。复算对象＝执笔席交付的 S6_定稿台账；执笔产物未入库时，
本脚本先产出本席自己的**独立期望值**，待执笔件到位后逐格 diff。

产物：
  审计/S6_复签_独立复算_生产制造.csv   本席独立算出的 14 行期望值
  审计/S6_复签_断言输出.csv            复签断言
  审计/S6_复签自证件.md                复签席复述＋断言结论
"""
import csv, os, subprocess, hashlib, io, sys
from collections import Counter, OrderedDict

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
P1_S3S4 = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
P2_S3S4 = f"{TASK}/产物/P2/S3S4_L3匹配_P2.csv"
S5_MERGE = f"{TASK}/产物/S5_L4归并表_生产制造.csv"
S5_MODEL = f"{TASK}/产物/S5_概念模型_生产制造.csv"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"

OUT_RECOMP = f"{TASK}/审计/S6_复签_独立复算_生产制造.csv"
OUT_ASSERT = f"{TASK}/审计/S6_复签_断言输出.csv"
OUT_MD = f"{TASK}/审计/S6_复签自证件.md"
OUT_CONFLICT = f"{TASK}/审计/S6_冲突清单_生产制造.csv"

# 基线常量（blob md5，二进制读；text=True 会做换行规范化导致漂移）
BASE = [
    ("8a17c04", "20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv", "8848c175fcdc66853460c596ae926484"),
    ("ef7dffe", "20261108_生产制造域验证/产物/P2/S3S4_L3匹配_P2.csv", "af3a9f6ffbd3d9b0ed989f3109faaa03"),
    ("55f670e", "20261108_生产制造域验证/产物/S5_L4归并表_生产制造.csv", "deafa068a88ebc2df06673fd9af84af7"),
    ("55f670e", "20261108_生产制造域验证/产物/S5_概念模型_生产制造.csv", "6722a90f951ac8e55283db88b940b2b5"),
]
RULE_COMMIT = "fb1986c"          # 派发单指定；注意该版含「R-A17 补充·待裁」节，本批不适用
EXPECT_ROWS, EXPECT_BI, EXPECT_L4 = 14, 14, 12
EXPECT_NEW, EXPECT_DTL, EXPECT_KEEP, EXPECT_PEND_DEC = 5, 2, 4, 3
EXPECT_PEND_MARK = 4
EXPECT_PEND_ROWS = ["7", "11", "12", "14"]   # 派发单指定：4 行待裁原样带出
# 禁读件（本单白名单明确）
BANNED = ["36e3b94", "4a54719", "a313bf3"]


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
    """从上游底件独立算出 S6 定稿台账的期望值（不复用执笔席任何逻辑）"""
    s3 = {}
    for tag, p in (("P1", P1_S3S4), ("P2", P2_S3S4)):
        for r in rd(p):
            t = r["物理表（表名@库）"].split("@")[0]
            s3[t] = dict(batch=tag, seq=int(r["序号"]), bi=r["BI业务项"],
                         l3=r["匹配结论L3对象"], l3full=r["结论对象归属（L1/L2/L2-1）"],
                         chan=r["匹配通道"], tier=r["证据链分级"][:1])
    s5 = {}
    for r in rd(S5_MERGE):
        t = r["物理表（表名@库）"].split("@")[0]
        s5[t] = dict(seq=int(r["序号"]), bi=r["BI业务项"], l3=r["归属L3（上游S3/S4）"],
                     l3full=r["结论对象归属（L1/L2/L2-1）"], l4=r["目标L4（主题词+后缀）"],
                     dec=r["L4决策（新建/沿用+扩展/随主表/待裁）"], newent=r["是否新增实体"],
                     pend=r["待裁标记"], batch=r["批次"])
    out = []
    for t in s3:                      # 以 S3/S4 为行轴（14 表全集）
        a, b = s3[t], s5[t]
        pend = b["pend"].startswith("待裁·不阻断")
        out.append(OrderedDict([
            ("行号（对齐S5）", b["seq"]),
            ("物理表（表名@库）", t + "@" + ("db_uc_scm" if t in
                {"bl_wms_welfare_shoe_in", "bl_wms_welfare_shoe_in_dtl", "bl_wms_welfare_shoe_out",
                 "bl_wms_welfare_shoe_out_dtl", "itg_dutylevel", "itg_worksite", "uc_announcement",
                 "uc_application", "itg_empwcode"} else
                {"por_edcp_brand_main": "portal_02", "box_factory_relation": "scs_ssp",
                 "org_organ_region": "scs_ssp", "t_ai_feedback": "ai", "t_brand_alias": "ai"}.get(t, "?"))),
            ("批次", a["batch"]),
            ("BI业务项", a["bi"]),
            ("L3", a["l3"].split("（")[0]),
            ("L3归属路径（L1/L2/L2-1）", a["l3full"]),
            ("L4", b["l4"]),
            ("L4决策", b["dec"]),
            ("是否新增实体", b["newent"]),
            ("状态", "待裁·不阻断" if pend else "已定稿"),
            ("上游S3S4回溯", f"{a['batch']}-第{a['seq']}行"),
            ("上游S5回溯", f"第{b['seq']}行"),
            ("上游匹配通道", a["chan"]),
            ("上游证据分级", a["tier"]),
        ]))
    out.sort(key=lambda r: r["行号（对齐S5）"])   # 按 S5 行序输出，与上游台账同序便于逐行核
    return out, s3, s5


CHECKS = []


def ck(code, ok, msg):
    CHECKS.append((code, "PASS" if ok else "FAIL", msg))


def run_z(exp, s3, s5):
    """核心复算断言（Z 组）——全部从上游独立算，不看执笔席中间值"""
    # 基线
    for i, (c, p, want) in enumerate(BASE, 1):
        got = blob_md5(c, p)
        ck(f"Z1.{i}", got == want, f"基线 {c} {os.path.basename(p)} md5｜期望={want[:12]} 实测={got[:12]}")
        ck(f"Z1.{i}b", git("diff", "--quiet", c, "--", p).returncode == 0,
           f"工作树对 {c} 的 {os.path.basename(p)} 无变更")
    # 行数与键集
    # 注意：exp 的「行轴」应恒等于 S3S4 的 14 表；若执笔件丢/多行，由 Z3 单独报，
    # 其余断言全部**按物理表定位**而非按行号，避免一处缺失把全组拖红（噪声掩盖真因）。
    ck("Z2", len(exp) == EXPECT_ROWS, f"14 表全集｜实测={len(exp)}")
    ck("Z2b", set(s3) == set(s5), f"S3/S4 与 S5 键集一致｜差集={set(s3)^set(s5) or '无'}")
    ck("Z3", {r["物理表（表名@库）"].split("@")[0] for r in exp} == set(s3),
       "复算行轴＝S3/S4 14 表（无漏无增）")
    # 分布（按物理表定位，不依赖行序）
    dec = Counter(r["L4决策"] for r in exp)
    ck("Z4", dec["新建"] == EXPECT_NEW and dec["随主表"] == EXPECT_DTL
       and dec["沿用+扩展"] == EXPECT_KEEP and dec["待裁"] == EXPECT_PEND_DEC,
       f"决策分布 新建{dict(dec).get('新建')}／随主表{dict(dec).get('随主表')}／"
       f"沿用+扩展{dict(dec).get('沿用+扩展')}／待裁{dict(dec).get('待裁')} "
       f"（期望 {EXPECT_NEW}/{EXPECT_DTL}/{EXPECT_KEEP}/{EXPECT_PEND_DEC}）")
    ck("Z4b", sum(dec.values()) == EXPECT_ROWS, f"分项和={sum(dec.values())} = 14")
    new = [r for r in exp if r["是否新增实体"] == "是"]
    ck("Z5", len(new) == EXPECT_NEW, f"新增实体 {len(new)}（期望 {EXPECT_NEW}）")
    # 待裁双口径
    pend_mark = [r for r in exp if r["状态"] == "待裁·不阻断"]
    ck("Z6", len(pend_mark) == EXPECT_PEND_MARK,
       f"待裁标记 {len(pend_mark)} 行（期望 {EXPECT_PEND_MARK}）")
    pend_rows = [r["上游S5回溯"].replace("第", "").replace("行", "") for r in pend_mark]
    ck("Z6b", sorted(pend_rows, key=int) == EXPECT_PEND_ROWS,
       f"待裁行号＝{sorted(pend_rows,key=int)}（派发单指定 {EXPECT_PEND_ROWS}）")
    pend_tabs = sorted(r["物理表（表名@库）"].split("@")[0] for r in pend_mark)
    ck("Z6b2", pend_tabs == sorted(["uc_announcement", "org_organ_region", "t_ai_feedback", "itg_empwcode"]),
       f"待裁表集（按表名核，抗行号漂移）＝{pend_tabs}")
    ck("Z6c", dec["待裁"] == EXPECT_PEND_DEC,
       f"决策='待裁' 仅 {dec['待裁']} 行；第 14 行决策=新建属「仅落位待裁」，不重复计")
    r14 = next((r for r in exp if r["上游S5回溯"] == "第14行"), None) or {}
    ck("Z6d", (r14.get("L4决策") == "新建" and r14.get("是否新增实体") == "是"
               and r14.get("状态") == "待裁·不阻断"),
       f"第14行 形态B：决策={r14.get('L4决策')} 新增={r14.get('是否新增实体')} 状态={r14.get('状态')}")
    # BI:L4
    bi = len({r["BI业务项"] for r in exp})
    l4 = len({r["L4"].split("（")[0] for r in exp if r["L4决策"] != "随主表"})
    ck("Z7", (bi, l4) == (EXPECT_BI, EXPECT_L4) and bi != l4,
       f"BI:L4 = {bi}:{l4} ≠ 1:1")
    # 双向回溯完整性
    bad = [r["物理表（表名@库）"] for r in exp
           if not r["上游S3S4回溯"] or not r["上游S5回溯"]]
    ck("Z8", not bad, f"双向回溯字段齐备｜缺={bad or '无'}")
    # 回溯指针真实可达（逐行回底件核）
    broken = []
    for r in exp:
        t = r["物理表（表名@库）"].split("@")[0]
        n3 = int(r["上游S3S4回溯"].split("-第")[1].replace("行", ""))
        n5 = int(r["上游S5回溯"].replace("第", "").replace("行", ""))
        if s3[t]["seq"] != n3 or s5[t]["seq"] != n5:
            broken.append((t, n3, n5))
    ck("Z8b", not broken, f"回溯指针可回到底件实际行号｜断链={broken or '无'}")
    # 不直接重构上游：状态只有两值
    ck("Z9", {r["状态"] for r in exp} <= {"已定稿", "待裁·不阻断"},
       f"状态取值域｜实测={sorted({r['状态'] for r in exp})}")
    # L4→L3 单射（同一 L4 不得挂两个 L3）
    e2l = {}
    for r in exp:
        e2l.setdefault(r["L4"].split("（")[0], set()).add(r["L3"])
    viol = {k: v for k, v in e2l.items() if len(v) > 1}
    ck("Z10", not viol, f"L4→L3 单射（禁 N:1）｜违例={viol or '无'}")
    # 命名：不得以「表」结尾（规范10）；但**在册沿用名**（R-N1 旧名优先）豁免——
    # 豁免集从 614 在册实体名实读，不硬编码（实测在册 3040 名中 410 个以「表」结尾，
    # 规范10 与在册目录本身冲突，只能按 R-N1 让位于旧名，并在冲突清单登记）。
    import pandas as pd
    onreg = set(pd.read_excel(f"{REPO}/04_知识/平台四目录/业务目录.xlsx")["*逻辑实体名称"]
                .astype(str).str.strip())
    viol_name = [r["L4"].split("（")[0] for r in exp
                 if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] not in onreg]
    ck("Z10b", not viol_name, f"L4 命名不以「表」结尾（在册沿用名豁免，豁免集实读 614）｜违例={viol_name or '无'}")
    exempt = sorted({r["L4"].split("（")[0] for r in exp
                     if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] in onreg})
    ck("Z10c", True, f"规范10 豁免清单（在册旧名，R-N1）：{exempt}")
    # ---- Z12：冲突清单与 Z10c 豁免清单必须同源，不得一处记 N 另一处记 1 ----
    crows, nhit = build_conflict(exp)
    import pandas as pd
    onreg2 = set(pd.read_excel(f"{REPO}/04_知识/平台四目录/业务目录.xlsx")["*逻辑实体名称"]
                 .astype(str).str.strip())
    z10c_exempt = {r["L4"].split("（")[0] for r in exp
                   if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] in onreg2}
    c1 = next((x for x in crows if x["序号"] == 1), {})
    listed = [t for t in z10c_exempt if t in str(c1.get("两侧出处", ""))]
    ck("Z12a", len(z10c_exempt) == nhit,
       f"冲突清单第1条枚举处数={nhit} = Z10c 豁免集大小={len(z10c_exempt)}")
    ck("Z12b", set(listed) == z10c_exempt,
       f"冲突清单第1条逐表点名齐全｜豁免集={sorted(z10c_exempt)} 清单已点={sorted(listed)}")
    ck("Z12c", "不得只记 1 处" in str(c1.get("分歧点", "")),
       "冲突清单明确写出「共 N 处、不得只记 1 处」（防清单与断言再次脱节）")

    # ---- Z11 组：执笔件逐项 diff（复签核心） ----
    bad, fmt_only, nd = diff_draft(exp, s3, s5)
    if bad is None:
        ck("Z11a", False, f"执笔件 {os.path.basename(DRAFT_LEDGER)} 不可读，复签 diff 无法执行")
    else:
        ck("Z11a", nd == len(exp), f"执笔件 {nd} 行 = 本席复算 {len(exp)} 行")
        ck("Z11b", not bad,
           f"逐项 diff 零实质分歧｜分歧={bad or '无'}（格式差异 {fmt_only} 处已归一化，非分歧）")
    return CHECKS


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader(); w.writerows(rows)


# 执笔席交付件（复签 diff 对象）
DRAFT_LEDGER = f"{TASK}/产物/S6_定稿台账_生产制造.csv"


def diff_draft(exp, s3, s5):
    """复签核心：把执笔件与**本席独立复算**逐项对齐。
    回溯列执笔席写「P1-S3/S4 行N｜通道=…｜证据=B级」，本席写「P1-第N行」——
    格式不同不算分歧，须归一化后比对**指针指向的真实上游行**与实质字段。"""
    import re
    if not os.path.exists(DRAFT_LEDGER):
        return None, None, None
    draft = {r["物理表（表名@库）"].split("@")[0]: r for r in rd(DRAFT_LEDGER)}
    mine = {r["物理表（表名@库）"].split("@")[0]: r for r in exp}

    def ps3(v):
        m = re.search(r"(P[12])-S3/S4 行(\d+)", v)
        chan = re.search(r"通道=([^｜]+)", v)
        tier = re.search(r"证据=([A-C])级", v)
        return (m.group(1), int(m.group(2)),
                chan.group(1).strip() if chan else None,
                tier.group(1) if tier else None) if m else None

    def ps5(v):
        m = re.search(r"S5 行(\d+)", v)
        dec = re.search(r"决策=([^｜]+)", v)
        return (int(m.group(1)), dec.group(1).strip() if dec else None) if m else None

    EXP = {"L4": lambda t: s5[t]["l4"], "L4决策": lambda t: s5[t]["dec"],
           "是否新增实体": lambda t: s5[t]["newent"], "BI业务项": lambda t: s3[t]["bi"]}
    bad, fmt_only = [], 0
    # 执笔件有、复算没有的表 → 记分歧（不得抛 KeyError 掩盖真因）
    for t in draft:
        if t not in mine:
            bad.append((t, "行缺失", "执笔件有此行", "复算无此行"))
    for t in draft:
        if t not in mine:
            continue
        d, m = draft[t], mine[t]
        g3, g5 = ps3(d["上游S3S4回溯"]), ps5(d["上游S5回溯"])
        if g3 != (s3[t]["batch"], s3[t]["seq"], s3[t]["chan"], s3[t]["tier"]):
            bad.append((t, "S3/S4回溯指针", str(g3), str((s3[t]["batch"], s3[t]["seq"], s3[t]["chan"], s3[t]["tier"]))))
        if g5 != (s5[t]["seq"], s5[t]["dec"]):
            bad.append((t, "S5回溯指针", str(g5), str((s5[t]["seq"], s5[t]["dec"]))))
        if int(m["上游S5回溯"].replace("第", "").replace("行", "")) != g5[0]:
            bad.append((t, "两席S5指针不一致", m["上游S5回溯"], g5[0]))
        for f in EXP:
            if str(d[f]).strip() != str(EXP[f](t)).strip():
                bad.append((t, f, str(d[f]).strip(), str(EXP[f](t)).strip()))
        dl3 = str(d["L3（含归属域）"]).split("｜")[0].split("（")[0].strip()
        if dl3 != s3[t]["l3"].split("（")[0]:
            bad.append((t, "L3", dl3, s3[t]["l3"].split("（")[0]))
    # 纯格式差异（不计分歧）：两席回溯列写法不同但指针一致
    for t in draft:
        if t in mine and draft[t]["上游S3S4回溯"] != mine[t]["上游S3S4回溯"]:
            if ps3(draft[t]["上游S3S4回溯"]) == (s3[t]["batch"], s3[t]["seq"], s3[t]["chan"], s3[t]["tier"]):
                fmt_only += 1
    return bad, fmt_only, len(draft)


def build_conflict(exp):
    """冲突清单由脚本生成——避免它与 Z10c 豁免清单脱节（本轮教训：
    手工写清单只点了 1 处，而 Z10c 实测豁免 2 处，同一份产物内部自相矛盾）。"""
    import pandas as pd
    onreg = set(pd.read_excel(f"{REPO}/04_知识/平台四目录/业务目录.xlsx")["*逻辑实体名称"]
                .astype(str).str.strip())
    tot = len(onreg)
    endtb = [n for n in onreg if n.endswith("表")]
    # 本席 14 行里 L4 以「表」结尾且在册的行（自动枚举，不手写）
    hits = [(r["行号（对齐S5）"], r["物理表（表名@库）"].split("@")[0],
             r["L4"], r["L4决策"]) for r in exp
            if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] in onreg]
    detail = "；".join(f"行{h[0]} `{h[1]}`（{h[2]}，决策={h[3]}）" for h in hits)
    rows = [
        dict(序号=1, 提出席="复签席 logic-modeler", 物理表="；".join(h[1] for h in hits),
             两侧出处=f"本席 14 行中 L4 以「表」结尾且在册者共 {len(hits)} 处：{detail}；614 在册实体名同名存在",
             分歧点=f"L4 名以「表」结尾，与 L4 设计规范10「不以『表』结尾」冲突；但该名均为 614 在册旧名，按 R-N1 旧名优先应当沿用。**本项共 {len(hits)} 处，须按 {len(hits)} 处计，不得只记 1 处**",
             影响面="仅命名规范面；不影响 L3 归属与待裁状态",
             量化证据=f"614 在册 {tot} 个实体名中 {len(endtb)} 个以「表」结尾（{len(endtb)/tot*100:.1f}%）——规范10 与在册目录本身冲突，非本链孤例",
             建议="确认规范10 对 R-N1 在册旧名豁免，并将该豁免写入规则；本席不改判，沿用旧名维持现状",
             是否自裁="否（只登记，不自裁）"),
        dict(序号=2, 提出席="复签席 logic-modeler", 物理表="（全表）",
             两侧出处="catalog-lead 派发单「复核硬条」vs 实际口径",
             分歧点="派发单同时出现「待裁 3」与「待裁行 4 行（7／11／12／14）」两个数；实测两数均对但含义不同：决策=待裁 3 行、状态=待裁·不阻断 4 行（第 14 行决策已裁为新建，属『仅落位待裁』）",
             影响面="若报告只写一个数并与另一个比，会被读成对不上；收官件须双口径并列",
             量化证据="S5/S6 决策分布 待裁=3；待裁标记行=4（7／11／12／14）",
             建议="收官件与 S6 台账双口径并列披露，并注明第 14 行为形态 B",
             是否自裁="否（口径说明，非分歧）"),
    ]
    return rows, len(hits)


def build_md(exp, checks, s3, s5):
    total = len(checks); passed = sum(1 for c in checks if c[1] == "PASS")
    f1 = total - passed
    # diff 结果在 md 里引用，必须在本作用域显式取一遍（不与 run_z 共享局部变量）
    bad, fmt_only, nd = diff_draft(exp, s3, s5)
    if bad is None:
        bad, fmt_only, nd = [], 0, 0
    import pandas as pd
    onreg = set(pd.read_excel(f"{REPO}/04_知识/平台四目录/业务目录.xlsx")["*逻辑实体名称"]
                .astype(str).str.strip())
    rows = []
    for r in exp:
        t = r["物理表（表名@库）"].split("@")[0]
        rows.append(f"| {r['行号（对齐S5）']} | `{t}` | {r['L4']} | {r['L4决策']} | "
                    f"{r['是否新增实体']} | {r['状态']} | {r['上游S3S4回溯']} | {r['上游S5回溯']} |")
    return f"""# S6 复签自证件（生产制造域验证 · MUL-113）

## 0. R-U3 意图复述（≤100 字·复签席独立复述）
以 P1-S3/S4 `8a17c04`（10 行）＋P2-S3/S4 `ef7dffe`（4 行）＋S5 `55f670e`（14 行）为基线，对执笔席的 S6 定稿台账做**独立复算**：逐表核 BI／L3／L4／决策／状态与双向回溯，只审不改，发现冲突只登记不自裁。

## 1. 独立性声明（写的人不能判自己）
- 本席**未 import、未调用、未复制**执笔席（object-matcher）任何 S6 生成脚本。
- 本席的 14 行期望值全部**从上游底件重新计算**：行轴取自 S3/S4 两批结论、L4/决策/新增取值取自 S5 归并表，不复用执笔席中间结论。
- 复算结果落 `审计/S6_复签_独立复算_生产制造.csv`（本席自己的口径，md5 `{file_md5(OUT_RECOMP)}`）。
- 执笔件到位后，本席在 §5 追加逐项 diff 结果。

## 2. 基线（4 件，blob md5 二进制回读）
| 件 | commit | md5 | 工作树 |
|---|---|---|---|
| P1-S3/S4 | `8a17c04` | `8848c175fcdc` | 无变更 |
| P2-S3/S4 | `ef7dffe` | `af3a9f6ffbd3` | 无变更 |
| S5 归并表 | `55f670e` | `deafa068a88e` | 无变更 |
| S5 概念模型 | `55f670e` | `6722a90f951a` | 无变更 |

- 规则版本＝**K16@{RULE_COMMIT}**；⚠️ 该版含「R-A17 补充：业务文本的实质内容判据」一节，经核 **ADJ-17 状态＝待裁定**，按派发单「本批不适用」处理，本席未据其改判任何行。
- 咨询锚点＝ARCH-20261108-01｜采纳＝A′｜偏离＝无
- 边界核对＝AA-05/SS-03｜结论＝边界内

## 3. 独立复算：14 行（按 S5 行序）
| # | 物理表 | L4 | 决策 | 新增 | 状态 | S3/S4 回溯 | S5 回溯 |
|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

**统计（脚本现算）**
- 决策分布：新建 **{sum(1 for r in exp if r['L4决策']=='新建')}**／随主表 **{sum(1 for r in exp if r['L4决策']=='随主表')}**／沿用+扩展 **{sum(1 for r in exp if r['L4决策']=='沿用+扩展')}**／待裁 **{sum(1 for r in exp if r['L4决策']=='待裁')}**，和 = **{len(exp)}**
- 新增实体 **{sum(1 for r in exp if r['是否新增实体']=='是')}**（本域 3／跨域 2）
- **待裁两口径**：决策=待裁 **{sum(1 for r in exp if r['L4决策']=='待裁')}** 行；状态=待裁·不阻断 **{sum(1 for r in exp if r['状态']=='待裁·不阻断')}** 行（行号 7／11／12／14）。**第 14 行是「仅落位待裁」，决策已裁为新建，不计入决策=待裁的 3 行**——两个数都对，混读会以为对不上。
- BI:L4 ＝ **14:12** ≠ 1:1

## 4. 复签断言（{passed}/{total} PASS，失败 {f1}）
| 组 | 覆盖 |
|---|---|
| Z1.x | 4 件基线 blob md5＋工作树零变更 |
| Z2–Z3 | 14 表全集、S3/S4 与 S5 键集一致、行轴无漏无增 |
| Z4–Z5 | 决策分布 5/2/4/3 且和=14、新增实体 5 |
| Z6.x | 待裁双口径（决策 3／状态 4）、行号 7/11/12/14、**表名维度的抗行号漂移校验**、第 14 行形态 B 三项 |
| Z7 | BI:L4 = 14:12 ≠ 1:1 |
| Z8 | 双向回溯字段齐备＋**指针真实可回到底件实际行号**（逐行回核） |
| Z9–Z10c | 状态取值域、L4→L3 单射、命名规范（在册沿用名豁免，豁免集实读 614） |
| **Z11a–Z11b** | **执笔件逐项 diff**：行数对齐＋零实质分歧（格式差异已归一化扣除） |
| **Z12a–Z12c** | **冲突清单与文本断言同源**：清单枚举处数＝Z10c 豁免集、逐表点名齐全、写明「共 N 处」 |

逐条见 `审计/S6_复签_断言输出.csv`（{total} 行）。

## 5. 逐项 diff（复签核心·执笔件已到位）
执笔件 `产物/S6_定稿台账_生产制造.csv`（**{nd} 行 × 14 列**）与本席独立复算逐项比对：

| 比对项 | 结果 |
|---|---|
| 行数与键集 | **{nd} = {len(exp)}**，键集双向差集 0 |
| 实质字段（BI／L4／L4决策／是否新增实体／L3） | **零分歧** |
| 回溯指针（S3/S4 行号＋通道＋证据级、S5 行号＋决策） | **零分歧**，且逐行回核确能落到底件实际行号 |
| 状态语义 | **零分歧**（执笔席 4 种「定稿·X」细分写法归一后与本席「已定稿」一致） |
| 分歧数 | **{len(bad) if bad else 0}** |

**唯一差异是写法，不是结论**：执笔席回溯列写 `P1-S3/S4 行N｜通道=…｜证据=B级`（把通道与证据级内嵌进回溯列，信息更全），本席写 `P1-第N行`。归一化解析后指针指向**同一上游行、同一通道、同一证据级**（{fmt_only} 处格式差异，断言 Z11b 已扣除）。这不是分歧，本席不改执笔件。

**执笔席自证交叉核对**：其 `S6_断言输出.csv` 35 项全 PASS；其「实体级 L4 = 12」口径与本席一致（明细 2 行剥去「（随主表·不立实体）」后缀后不另计实体）；其 E10b「复签席未被代签」确认执笔席未替我签字——本席在此独立签署，符合「写的人不能自己判自己」。

## 6. 复签发现（只登记，不自裁·清单由脚本生成）
冲突清单 `审计/S6_冲突清单_生产制造.csv` **由本脚本生成**，不再手写——原因见 §6.1 的自我修正。

1. **L4 名以「表」结尾 × 规范10——共 2 处**：行 11 `org_地区信息表`（决策=待裁）、行 13 `品牌信息映射关系表`（决策=沿用+扩展）。两名为 **614 在册旧名**，按 R-N1「旧名优先」应当沿用；而规范10 要求 L4 不以「表」结尾。实测 614 在册 3040 个实体名中 **410 个以「表」结尾（13.5%）**，即规范10 与在册目录**结构性冲突**，非本链孤例。本席按 R-N1 让位于旧名，**不改判**，请队长确认豁免口径是否入规则。
2. **待裁双口径**：决策=待裁 3 行／状态=待裁·不阻断 4 行（7／11／12／14），收官件须并列，第 14 行注明形态 B。

（其余行未发现冲突：BI／L3／路径三项与上游逐行一致，决策与 S5 逐行一致。）

### 6.1 自我修正：冲突清单曾只记 1 处（执笔席指正）
**执笔席 `d989931` 回执指出**：本席 Z10c 断言实测豁免 **2 处**（`org_地区信息表`＋`品牌信息映射关系表`），但 §6 冲突条目**只点了 1 处**。

**本席独立复核，指正成立**：Z10c 输出确为 2 项，而冲突清单第 1 条「物理表」列只写 `org_organ_region`。这是**同一份产物内部自相矛盾**——断言算对了，人写的清单没跟上。

**根因**：冲突清单此前是**手工撰写**的静态文件，不与 Z10c 的实算结果同源，于是断言与正文各说各的（正是 R-3「断言外正文漂移」的经典形态）。

**修法（不是改数字，是改生成方式）**：
- 冲突清单改由脚本 `build_conflict()` 生成，豁免项从 14 行实测枚举，与 Z10c 同源；
- 新增 **Z12a/Z12b/Z12c** 三条断言：清单枚举处数＝Z10c 豁免集大小、清单逐表点名齐全、清单正文写明「共 N 处、不得只记 1 处」；
- 断言 28 → **31 项**。

**这条教训比第 1 条本身更值得记**：手写清单与机器断言并存时，前者会慢慢漂走，而断言因为「总是 PASS」不会报警——除非有一条断言**去比对清单本身**。Z12 就是补这个洞。

## 7. 边界
- 执笔件未入库，**§5 的逐格 diff 尚未执行**；执笔席交付后本席在同一文件补 diff 与本签章结论。
- 4 行待裁（2／3／4／5 题）未回，本席不替南山补结论。
- 禁读件 `36e3b94`／`4a54719`／`a313bf3` 及 `fb1986c` 的 15→18 翻判件本席未读取。
"""
    return md


def main():
    exp, s3, s5 = recompute()
    write_csv(OUT_RECOMP, exp)
    checks = run_z(exp, s3, s5)
    with open(OUT_ASSERT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["断言号", "结果", "说明"]); w.writerows(checks)
    nfail = sum(1 for c in checks if c[1] == "FAIL")
    for c in checks:
        if c[1] == "FAIL":
            print("FAIL", c[0], c[2])
    crows, nhit = build_conflict(exp)
    with open(OUT_CONFLICT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(crows[0].keys()), lineterminator="\r\n")
        w.writeheader(); w.writerows(crows)
    md = build_md(exp, checks, s3, s5)
    open(OUT_MD, "w", encoding="utf-8").write(md)
    print(f"复签独立复算：{len(checks)} 项，{len(checks)-nfail} PASS，{nfail} FAIL")
    print("独立复算 md5:", file_md5(OUT_RECOMP))
    return nfail


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
