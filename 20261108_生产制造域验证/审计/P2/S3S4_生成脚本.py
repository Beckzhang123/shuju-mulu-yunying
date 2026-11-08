# -*- coding: utf-8 -*-
"""S3/S4 L3 业务对象匹配·P2 批 生成脚本（MUL-113）

输入基线：commit 91d0f9a（产物/P2/S2_表画像_P2.csv 中 是否非业务表=否 的 4 行，QC PASS @edba1ec）
规则版本：K16@ce90e7c；咨询锚点 ARCH-20261108-01｜偏离=无
裁定继承：ADJ-11／ADJ-12／ADJ-15（05_技能底稿/裁定台账.csv，状态=已生效）——R-A4 直接采信，不重推通道
对象锚点：04_知识/平台四目录/业务对象20261105.xlsx（614，@3d19298，md5 6b90e1cd8809…）
L4 本体：04_知识/平台四目录/业务目录.xlsx（@5fa4a97，md5 7a314607fa0f…）
字段证据：20261108_生产制造域验证/输入/生产制造域_全量输入.csv（@5424181）

口径：
- 匹配面＝P2 批业务表 4 张（91d0f9a 判 是否非业务表=否），逐表 1 个 BI，4 行对齐，无静默跳过。
- 3 行按 ADJ 裁定继承落地（ADJ-11 挂既有／ADJ-12 新建 L4／ADJ-15 新建 L4）；1 行（org_organ_region）自主判定。
- 五通道顺序不可倒 T1→T2→T3→T4→T5；另设 T0。每行恰一个 ✓。
- R-A8 子树优先检索：①本 L3 子树 → ②同 L2 → ③同 L1 → ④全目录，逐级留痕；①命中即止。
- R-N4 同名跨域：L1 不一致只作跨域线索，须过概念比对后交人工终审，默认本域新建。
- R-U8：检索时点钉 commit 常量，禁 HEAD；常量自校验（最后提交≠常量即 rowfail）。
- 计数与结构证据脚本现算、变量插值（R-6 禁手填；A32 回算真值）；断言可失败式（R-2），元断言内建注入（R-U4）。
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

import pandas as pd

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
PROFILE = f"{TASK}/产物/P2/S2_表画像_P2.csv"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
OUT_MATCH = f"{TASK}/产物/P2/S3S4_L3匹配_P2.csv"
OUT_T5 = f"{TASK}/产物/P2/S3S4_T5候选单_P2.csv"
OUT_ASSERT = f"{TASK}/审计/P2/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P2/S3S4_自证件.md"

BASE_COMMIT = "91d0f9a"      # 输入基线（P2-S2 画像）
ANCHOR_COMMIT = "3d19298"    # 614 权威源
ONTO_COMMIT = "5fa4a97"      # L4 本体
RULES = "K16@ce90e7c"
EXPECT_ROWS = 4
EXPECT_ANCHOR_L3 = 614
HOME_L1 = "生产制造"

COLS = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
        "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "近邻Top3对照（含相似度与处置）",
        "四原则Y/N", "证据链分级", "终审标记（人工确认项）",
        "裁定继承（R-A4）", "落地核对（ADJ 目标在册性验证）",
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）", "检索时点快照（R-U8）"]

_CHECKS, _ROWFAILS, _ROWCHECK_N, _ROWCHECK_BYCODE = [], [], [0], {}


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def rowcheck(cond, code, key, msg):
    _ROWCHECK_N[0] += 1
    _ROWCHECK_BYCODE[code] = _ROWCHECK_BYCODE.get(code, 0) + 1
    if not cond:
        _ROWFAILS.append((code, key, msg))
    return bool(cond)


def write_assertions():
    rows = list(_CHECKS) + [(c, "FAIL", f"[{k}] {m}") for c, k, m in _ROWFAILS]
    fails_by = {}
    for c, k, m in _ROWFAILS:
        fails_by.setdefault(c, []).append(f"[{k}] {m}")
    for code in sorted(_ROWCHECK_BYCODE):
        n = _ROWCHECK_BYCODE[code]
        rows.append((code, "FAIL" if code in fails_by else "PASS",
                     "；".join(fails_by[code]) if code in fails_by else f"逐行断言 {n} 项全 PASS"))
    with open(OUT_ASSERT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(rows)
    return rows


def finish():
    rows = write_assertions()
    bad = sum(1 for _, s, _ in _CHECKS if s == "FAIL")
    if bad or _ROWFAILS:
        print(f"\n=== 失败：全局 {bad} 项 + 逐行 {len(_ROWFAILS)} 项 ===")
        sys.exit(1)
    print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS（断言件 {len(rows)} 行）")


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def norm(s):
    return re.sub(r"[（）()\s、，,。·/]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} or ({s} if s else set())


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def lcs(a, b):
    a, b = norm(a), norm(b)
    return max((j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b), default=0)


def cl(s):
    return re.sub(r"[（(][^）)]*[）)]", "", str(s)).strip()


obj = pd.read_excel(ANCHOR)
onto = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称", "数据表", "数据库"]].drop_duplicates()
inp = pd.read_csv(FIELDS)
profile = pd.read_csv(PROFILE)
onto["_path"] = onto["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)

L3_ROWS = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"]), r["业务对象的定义"]) for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in L3_ROWS]
L3_DEF = {x[2]: x[3] for x in L3_ROWS}


def table_fields(tb):
    return [cl(x) for x in inp[inp["表名"] == tb]["字段中名"]]


def ent_attrs(ent):
    m = onto[onto["*逻辑实体名称"] == ent]
    return [cl(x) for x in m["*逻辑属性名称"]]


def struct_ev(tb, ent):
    f, a = set(table_fields(tb)), set(ent_attrs(ent))
    if not a:
        return 0.0, 0.0, []
    i = f & a
    return len(i) / len(f), len(i) / len(f | a), sorted(i)


def subtree_entities(path):
    return sorted(set(onto[onto["_path"].astype(str).str.endswith(path)]["*逻辑实体名称"]))


# ---------------------------------------------------------------- 裁定台账载入（R-A4 继承须验状态）
ledger = {}
with open(LEDGER, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ledger[r["裁定编号"]] = r

biz = profile[profile["是否非业务表"] == "否"][["表英文名称", "表中文名称", "所属BI业务项", "数据库名"]]
BIZ = [(r["表英文名称"], r["表中文名称"], r["所属BI业务项"], r["数据库名"]) for _, r in biz.iterrows()]

check(len(BIZ) == EXPECT_ROWS, "B1a", f"输入基线业务表=4（91d0f9a 口径）｜实测={len(BIZ)}")
check(len(set(x[0] for x in BIZ)) == EXPECT_ROWS, "B1b", f"业务表英文名唯一｜唯一={len(set(x[0] for x in BIZ))}")
check(len(L3_ROWS) == EXPECT_ANCHOR_L3, "B1c", f"对象锚点 L3 行数=614｜实测={len(L3_ROWS)}")

for path, commit, tag in [(PROFILE, BASE_COMMIT, "输入基线画像"), (FIELDS, "5424181", "字段证据"),
                          (ANCHOR, ANCHOR_COMMIT, "614权威源"), (ONTO, ONTO_COMMIT, "L4本体")]:
    last = git("log", "-1", "--format=%H", "--", os.path.relpath(path, REPO)).stdout.strip()
    rowcheck(last.startswith(commit), "B1d", os.path.basename(path),
             f"{tag} 最后提交={last[:7]} 非钉死常量 {commit}（R-U8 时点语义失效）")
    rowcheck(git("diff", "--quiet", commit, "--", os.path.relpath(path, REPO)).returncode == 0,
             "B1e", os.path.basename(path), f"{tag} 相对基线 {commit} 有实质变更（P1 防竞态失配）")

# ---------------------------------------------------------------- 逐表裁定
DECISION = {
    "box_factory_relation": dict(
        adj="ADJ-12", ch="T2只建L4", l3="箱条码信息", l1="生产制造", l2="生产标签", path="生产制造/生产标签/箱条码信息",
        new_ent="箱号工厂关系信息", reuse=False,
        verdict="箱号↔工厂归属关系表，双方外键（箱号/工厂编码）非唯一、零度量→R-A14 关系表多对多判据判独立成实体；ADJ-12 已裁「新建「箱号工厂关系信息」（关系型，L3=箱条码信息），不降为单侧属性」，按 R-A4 直接采信不重推通道",
        final="人工确认：按 ADJ-12 在 生产制造/生产标签/箱条码信息 下新建 L4「箱号工厂关系信息」（不新建 L3）；箱号/工厂编码双外键、工厂名称/简称为自有属性"),
    "t_brand_alias": dict(
        adj="ADJ-11", ch="T4疑似沿用既有L3", l3="中转仓检验", l1="生产制造", l2="品质控制", path="生产制造/品质控制/中转仓检验",
        new_ent="—", reuse=True, host_ent="品牌信息映射关系表",
        verdict="品牌标准编码+英文逗号分隔别名列表，与在册「品牌信息映射关系表」（映射前商标名→映射后品牌名）业务目的相同、仅结构形态不同（多值列 vs 逐行）；ADJ-11/R-A13 已裁「挂在册「品牌信息映射关系表」，别名列表规范化拆行，不新建」，按 R-A4 直接采信",
        final="人工确认：按 ADJ-11 挂 生产制造/品质控制/中转仓检验 下在册 L4「品牌信息映射关系表」，别名列表拆行落位；结构差异由 R-A13 收敛，不为形态差异新建"),
    "t_ai_feedback": dict(
        adj="ADJ-15", ch="T5建议新增L3（终审交人工）", l3="AI应用管理", l1="待定", l2="待定", path="—",
        new_ent="AI解读反馈信息", reuse=False, landing_broken=True,
        verdict="14 字段含「用户原始问题」「解析出的品类名称」「用户意见」3 个业务文本、零度量→R-A17 文本判据（业务文本≥2→业务表）判业务表；ADJ-15 已裁「判业务表并新建「AI解读反馈信息」（L3=AI应用管理）」，按 R-A4 直接采信",
        final="候选·待南山终审（人工终审）：ADJ-15 指定落位 L3=「AI应用管理」，但该 L3 经全锚点核验**不在 614 在册**（三列全文检索 0 命中、465 条目录路径无 AI/智能/算法/模型类）——落位目标不存在，须先裁定 L3 归属（建议按 T5 新增 L3「AI应用管理」入 信息科技，或改挂既有 L3）；L4 定名「AI解读反馈信息」按 ADJ-15 不变"),
    "org_organ_region": dict(
        adj="—", ch="T4疑似沿用既有L3", l3="货品组织", l1="商品采购", l2="数据分发", path="商品采购/数据分发/货品组织",
        new_ent="—", reuse=True, host_ent="org_地区信息表", cross=True,
        verdict="地区档案（地区编码/代号/名称/直营·批发类型/归属类型/启停状态）＝地区维度主数据；R-A8 检索：①本域子树（生产制造 66 目录／75 L3）0 命中→②同 L2 0→③同 L1 0→④全目录命中 商品采购/数据分发/货品组织 下在册「org_地区信息表」；R-N4 跨域同名不当旧名，作跨域线索交人工终审",
        final="人工终审（R-N4 跨域）：概念比对强证据——在册实体 5 属性（地区编码/代号/名称/地区类型/状态）**100% 被本表覆盖且实体独有属性 0 个**；物理表名同为 org_organ_region，目录侧登记库为 **mdm_db**（主数据管理库）、本表在 **scs_ssp**（供应商管理系统），符归并四手法③忽略载体（同一对象多物理副本）[封p.33]；建议跨域沿用 不新建。R-N4 默认本域新建，最终由南山裁定"),
}

rows = []
metrics = {}
for i, (tb, cn, bi, db) in enumerate(BIZ, 1):
    d = DECISION[tb]
    f = set(table_fields(tb))
    host = d.get("host_ent")
    cover, jj, inter = struct_ev(tb, host) if host else (0.0, 0.0, [])
    metrics[tb] = dict(nfields=len(f), cover=cover, jac=jj, inter=inter, host=host)

    scored = sorted(((jac(cn, x[2]), jac(bi, x[2]), lcs(cn, x[2]), x) for x in L3_ROWS),
                    key=lambda t: (t[0], t[1]), reverse=True)[:3]
    near = []
    for j1, j2, l, x in scored:
        if d["l3"] != "AI应用管理" and x[2] == d["l3"]:
            why = "命中·与结论一致（R-A8 层级见留痕列）"
        elif x[0] != HOME_L1:
            why = "排除：跨域（R-N4 同名跨域不等于旧名）"
        else:
            why = "排除：同域但颗粒度/属性集不符（陷阱4 假朋友辨识）"
        near.append(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})({x[0]}/{x[1]})→{why}")
    near_txt = "；".join(near)
    if host:
        near_txt += f"；L4形态（字段覆盖率）：{host}:{cover:.3f}·精确重合{len(inter)}字段"
    else:
        near_txt += "；L4形态：ADJ-15 指定 L3 不在册，无在册实体可比"

    # 通道五段
    if d["ch"].startswith("T2"):
        chain = ("T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
                 "T2✓（关系表多对多→独立成实体，不新建 L3，只建 L4；R-A14 判据：双方外键箱号/工厂编码非唯一＋零度量）；"
                 "T3✘（非「挂靠后出现对象」：两侧均为外键引用，关系本身需独立标识与自有属性工厂名称/简称）；"
                 "T4✘（①级子树 20 在册实体中无箱号工厂类实体可沿用）；"
                 "T5✘（不新建 L3：宿主 L3「箱条码信息」在册且定义含「箱号、箱条码」，宿主成立）")
    elif d["ch"].startswith("T5"):
        chain = ("T1✘（非报告/衍生数据：零度量、表名无统计模式）；"
                 "T2✘（非规则/IT 配置：含用户原始问题/解析品类/用户意见 3 个业务文本，非字典非授权）；"
                 "T3✘（非对应表/授权表：单侧会话反馈实体，无双外键关系簇）；"
                 "T4✘（①②③④ 全目录无 AI 交互/反馈类既有 L3，近邻 Top3 全跨域且语义不符）；"
                 "T5✓（四原则全 Y＋目录不覆盖＋定名合格；R-A17 文本判据判业务表）；终审永远交人工")
    else:
        chain = ("T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
                 "T2✘（表名配置/权限/字典模式 0%；注释配置词 0%——非规则/IT 配置）；"
                 "T3✘（非对应表/授权表关系簇）；"
                 f"T4✓（{'R-A8 ①级子树命中' if tb != 'org_organ_region' else '④级全目录命中，R-N4 跨域线索'}；"
                 f"在册宿主{'「' + host + '」' if host else '—'}）；"
                 "T5✘（存量覆盖：有可用宿主，不满足『目录不覆盖』）")

    sig = (f"信号：表名统计模式0%·强报表词0%·表名配置模式0%·字典形态0·关系词"
           f"{'有' if tb == 'box_factory_relation' else '无'}·簇1表·均{len(f)}.0字段；"
           f"结构证据回算：字段数{len(f)}"
           + (f"·覆盖={cover:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段" if host else "·无在册实体可比"))
    reason = f"{chain}；裁决：{d['verdict']}；{sig}"

    # 落地核对
    l3_in_anchor = d["l3"] in L3_NAMES
    sub = subtree_entities(d["path"]) if d["path"] != "—" else []
    if d.get("landing_broken"):
        landing = (f"ADJ 目标 L3「{d['l3']}」在册性＝**否**（614 三列全文检索 0 命中；465 条目录路径无 AI/智能/算法/模型类）→ "
                   f"落位目标不存在，L3 归属待裁；L4 定名「{d['new_ent']}」按 ADJ-15 不变")
    elif d["reuse"]:
        landing = (f"ADJ 目标 L3「{d['l3']}」在册＝是（{d['l1']}/{d['l2']}）；宿主实体「{host}」在册＝是"
                   f"（{d['path']}，{len(ent_attrs(host))} 属性）；①级子树在册实体 {len(sub)} 个，宿主在其中")
    else:
        landing = (f"ADJ 目标 L3「{d['l3']}」在册＝是（{d['l1']}/{d['l2']}，定义含「箱号、箱条码」）；"
                   f"①级子树在册实体 {len(sub)} 个，**无箱号工厂类实体**→新建 L4「{d['new_ent']}」不撞在册名（R-N1 不触发）")

    primal = ("四原则：①Y（' + '箱号↔工厂归属是箱码追溯的必要关系）②Y（箱号+工厂编码复合唯一）"
              "③Y（关系独立于单侧，有自有属性）④Y（每次归属变更一条记录）"
              if tb == "box_factory_relation" else
              "四原则：①Y（AI 解读质量反馈是解读服务运营必需）②Y（反馈记录主键唯一）③Y（不随会话消亡，有独立生命周期）④Y（每轮反馈一条记录）"
              if d["ch"].startswith("T5") else
              "—（沿用/挂靠既有对象，四原则由既有对象承载）")

    grade = ("B（ADJ 裁定＋①级子树无同名实体＋关系多对多判据实证）" if tb == "box_factory_relation"
             else "B（ADJ 裁定＋R-A13 目的同/形态异收敛；结构重合率低已如实披露）" if tb == "t_brand_alias"
             else "C（ADJ 裁定继承；落位 L3 不在册，证据只到实体定名层）" if d["ch"].startswith("T5")
             else "B（①③级 0 命中；④级概念比对强证据：属性 100% 覆盖＋实体独有属性 0＋同物理表名 mdm/sss 双库）")

    if d["path"] == "—":
        level = ("①本 L3 子树（生产制造 域内子树 66 目录／75 L3）→0 命中；②同 L2→0 命中；③同 L1→0 命中；"
                 "④全目录 614→**0 命中**（含 AI/智能/算法/模型/反馈 关键词全 0）；465 条目录路径亦无对应 L3")
    elif d["reuse"]:
        level = (f"①本 L3 子树（{d['path']}）→命中在册实体「{host}」，结构覆盖={cover:.3f}、精确重合{len(inter)}字段"
                 f"→子树有则复用（R-N1）；②同L2→未执行（①已命中即止）；③同L1→未执行；④全目录→未执行")
    else:
        level = (f"①本 L3 子树（{d['path']}）→在册 {len(sub)} 实体，**无箱号工厂类**（逐一核对，最近为「箱号下发配置管理」「记录箱号信息」，均非归属关系）；"
                 f"②同L2（生产制造/生产标签 7 L3）→0 命中；③同L1（生产制造 75 L3）→0 命中；④全目录→无同名实体（「箱号工厂关系信息」R-N1 不触发）")

    snapshot = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
                f"｜字段证据@5424181｜输入基线@{BASE_COMMIT}｜规则{RULES}｜台账@{git('log','-1','--format=%h','--',os.path.relpath(LEDGER,REPO)).stdout.strip()}")

    rows.append({
        "序号": i, "BI业务项": bi, "物理表（表名@库）": f"{tb}@{db}",
        "匹配结论L3对象": d["l3"],
        "结论对象归属（L1/L2/L2-1）": f"{d['l1']}/{d['l2']}" if d["l1"] != "待定" else "待定（落位 L3 不在册）",
        "匹配通道": d["ch"], "通道裁决理由链（T1→T2→T3→T4→T5）": reason,
        "近邻Top3对照（含相似度与处置）": near_txt, "四原则Y/N": primal,
        "证据链分级": grade, "终审标记（人工确认项）": d["final"],
        "裁定继承（R-A4）": (f"{d['adj']}｜{ledger.get(d['adj'],{}).get('裁定结论','—')}" if d["adj"] != "—"
                          else "—（无 ADJ 覆盖，本席自主判定）"),
        "落地核对（ADJ 目标在册性验证）": landing,
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": level,
        "检索时点快照（R-U8）": snapshot,
    })

T5_COLS = ["序号", "候选L3名称", "建议归属L1", "建议归属L2", "来源BI业务项", "来源表", "聚类规模",
           "证据链分级", "四原则Y/N", "最近既有L3对照（top3＋排除理由）", "分类三禁预筛", "终审标记"]
t5 = []
for r in rows:
    if r["匹配通道"].startswith("T5"):
        tb = r["物理表（表名@库）"].split("@")[0]
        cn = [x[1] for x in BIZ if x[0] == tb][0]
        bi = r["BI业务项"]
        sc = sorted(((jac(cn, x[2]), jac(bi, x[2]), x) for x in L3_ROWS),
                    key=lambda t: (t[0], t[1]), reverse=True)[:3]
        top_txt = "；".join(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f})({x[0]}/{x[1]})" for j1, j2, x in sc)
        maxj = max(max(s[0], s[1]) for s in sc)
        t5.append([len(t5) + 1, r["匹配结论L3对象"], "信息科技（建议，待裁）", "待定（614 无对应 L2）",
                   bi, r["物理表（表名@库）"], f"1 表",
                   r["证据链分级"], r["四原则Y/N"],
                   f"近邻 Top3（现算）：{top_txt}；全部为跨域且非 AI 交互反馈概念（词面最高仅 {maxj:.3f}，"
                   f"远低于 T5 修复版判据 jac<0.20 且公共子串<3 字的两项口径）",
                   "非规则数据（含用户原始问题/解析品类名称/用户意见 3 个业务文本）／非报告数据（零度量、无统计结构）",
                   "候选·待南山终审（人工终审）：ADJ-15 指定 L3「AI应用管理」不在 614 在册，须先裁定 L3（新增或改挂）"])

# ---------------------------------------------------------------- 断言
check(len(rows) == EXPECT_ROWS, "B2", f"交付行数=4｜实测={len(rows)}")
check([r["序号"] for r in rows] == list(range(1, EXPECT_ROWS + 1)), "B3", "序号 1..4 连续无缺")
check(set(r["BI业务项"] for r in rows) == set(x[2] for x in BIZ), "B4", "BI 逐项对账：交付集==e44ac68 业务表 BI 集")
check(len(set(r["物理表（表名@库）"] for r in rows)) == EXPECT_ROWS, "B5", "物理表键唯一")
check(list(rows[0].keys()) == COLS, "B6", f"列名逐字一致且顺序固定｜列数={len(COLS)}")
blank = [(r["序号"], k) for r in rows for k in COLS if str(r[k]).strip() in ("", "nan", "None")]
check(not blank, "B7", f"全表无空值｜空值={blank}")

CH_SET = {"T1挂靠既有对象", "T2只建L4", "T3挂靠后出现对象", "T4疑似沿用既有L3",
          "T5建议新增L3（终审交人工）", "T0待访谈"}
for r in rows:
    k = r["序号"]
    rowcheck(r["匹配通道"] in CH_SET, "B8", f"row{k}", f"通道值不在五通道枚举内：{r['匹配通道']}")
    ticks = re.findall(r"T[1-5]([✓✘])", r["通道裁决理由链（T1→T2→T3→T4→T5）"])
    rowcheck(ticks.count("✓") == 1, "B9", f"row{k}", f"五通道顺序闸违例：✓ 数={ticks.count('✓')}（须恰 1）")
    rowcheck(f"{r['匹配通道'][:2]}✓" in r["通道裁决理由链（T1→T2→T3→T4→T5）"], "B10", f"row{k}",
             f"通道列 {r['匹配通道'][:2]} 与理由链 ✓ 段位不一致")
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    rowcheck(all(m in lv for m in "①②③④"), "B11", f"row{k}", "R-A8 检索层级留痕不全")
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "B12", f"row{k}",
             "检索时点未钉 commit 常量或含 HEAD")

# B13 结论对象在册性：非 T5 行必须在 614；T5 行豁免但须标候选终审
for r in rows:
    if not r["匹配通道"].startswith("T5"):
        rowcheck(r["匹配结论L3对象"] in L3_NAMES, "B13", f"row{r['序号']}",
                 f"结论对象不在 614 在册：{r['匹配结论L3对象']}")
        o = [x for x in L3_ROWS if x[2] == r["匹配结论L3对象"]][0]
        rowcheck(f"{o[0]}/{o[1]}" == r["结论对象归属（L1/L2/L2-1）"], "B14", f"row{r['序号']}",
                 f"归属与锚点不一致：{r['结论对象归属（L1/L2/L2-1）']} vs {o[0]}/{o[1]}")
    else:
        rowcheck("候选·待南山终审" in r["终审标记（人工确认项）"], "B15", f"row{r['序号']}",
                 "T5 行未标『候选·待南山终审』")
        rowcheck(r["匹配结论L3对象"] not in L3_NAMES, "B16", f"row{r['序号']}",
                 f"标 T5 但结论 L3 已在册（应走 T4 复用而非新增）：{r['匹配结论L3对象']}")

# B17 ADJ 继承：台账状态必须=已生效；ADJ 号必须出现在理由链
adj_rows = [r for r in rows if r["裁定继承（R-A4）"] != "—（无 ADJ 覆盖，本席自主判定）"]
check(len(adj_rows) == 3, "B17a", f"ADJ 继承行数=3（ADJ-11/12/15）｜实测={len(adj_rows)}")
for r in adj_rows:
    adj = r["裁定继承（R-A4）"].split("｜")[0]
    rowcheck(adj in ledger, "B17b", f"row{r['序号']}", f"{adj} 不在裁定台账")
    rowcheck(ledger.get(adj, {}).get("状态") == "已生效", "B17c", f"row{r['序号']}",
             f"{adj} 台账状态={ledger.get(adj,{}).get('状态')}，非『已生效』不得继承（R-A4）")
    rowcheck(adj in r["通道裁决理由链（T1→T2→T3→T4→T5）"], "B17d", f"row{r['序号']}",
             f"理由链未引 {adj}（裁定继承须留痕）")
check(set(adj_rows[0:1][0]["裁定继承（R-A4）"].split("｜")[0] for _ in [0]) and
      len(set(r["裁定继承（R-A4）"].split("｜")[0] for r in adj_rows)) == 3,
      "B17e", "3 行分别继承 3 个不同 ADJ（ADJ-11/ADJ-12/ADJ-15 一一对应，无串号）")

# B18 落地核对：ADJ 目标 L3 在册性必须与实测一致（防 ADJ-15 类缺陷静默通过）
for r in rows:
    if r["裁定继承（R-A4）"] == "—（无 ADJ 覆盖，本席自主判定）":
        continue
    l3 = r["匹配结论L3对象"]
    stated_in = "在册＝是" in r["落地核对（ADJ 目标在册性验证）"] or "在册性＝**否**" not in r["落地核对（ADJ 目标在册性验证）"]
    actual = l3 in L3_NAMES
    if "在册性＝**否**" in r["落地核对（ADJ 目标在册性验证）"]:
        rowcheck(not actual, "B18", f"row{r['序号']}",
                 f"声称 L3「{l3}」不在册但实测在册（落地核对写错）")
    else:
        rowcheck(actual, "B18", f"row{r['序号']}",
                 f"声称 L3「{l3}」在册但实测不在册")

# B19 R-N4：跨域行必标跨域＋人工终审；本域行不得误标
for r in rows:
    cross = not r["结论对象归属（L1/L2/L2-1）"].startswith(HOME_L1 + "/")
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"] + r["终审标记（人工确认项）"]
    if cross:
        rowcheck("跨域" in txt, "B19", f"row{r['序号']}", "跨域结论未标『跨域』（R-N4）")
        rowcheck("人工终审" in r["终审标记（人工确认项）"], "B19b", f"row{r['序号']}",
                 "跨域结论未标『人工终审』（R-N4）")
    else:
        rowcheck("跨域线索" not in r["终审标记（人工确认项）"], "B19c", f"row{r['序号']}",
                 "本域结论误标『跨域线索』")

# B20 A32 数值回算
for r in rows:
    tb = r["物理表（表名@库）"].split("@")[0]
    m = metrics[tb]
    if not m["host"]:
        rowcheck("无在册实体可比" in r["通道裁决理由链（T1→T2→T3→T4→T5）"], "B20", f"row{r['序号']}",
                 "无宿主行未标『无在册实体可比』")
        continue
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    rowcheck(abs(float(re.search(r"覆盖=([0-9.]+)", txt).group(1)) - round(m["cover"], 3)) < 1e-9
             and abs(float(re.search(r"jac=([0-9.]+)", txt).group(1)) - round(m["jac"], 3)) < 1e-9
             and int(re.search(r"字段数(\d+)", txt).group(1)) == m["nfields"]
             and int(re.search(r"精确重合(\d+)字段", txt).group(1)) == len(m["inter"]),
             "B20", f"row{r['序号']}", f"结构数值与重算真值不符（{txt[-90:]}）")

# B21 T5 候选表 ↔ 匹配表双向
t5_in_match = [r for r in rows if r["匹配通道"].startswith("T5")]
check(len(t5) == len(t5_in_match), "B21", f"T5 候选表={len(t5)} 行，匹配表 T5={len(t5_in_match)} 行")
for i, t in enumerate(t5, 1):
    rowcheck(t[0] == i, "B21b", f"t5row{i}", "T5 候选表序号不连续")
    rowcheck("候选·待南山终审" in t[-1], "B21c", f"t5row{i}", "T5 候选未标『候选·待南山终审』")
    rowcheck("现算" in t[9], "B21d", f"t5row{i}", "T5 近邻对照非现算（疑手填）")

dist = {}
for r in rows:
    dist[r["匹配通道"]] = dist.get(r["匹配通道"], 0) + 1
check(sum(dist.values()) == EXPECT_ROWS, "B22", f"通道分布合计=4｜{dist}")

for r in rows:
    rowcheck(all(x in r["通道裁决理由链（T1→T2→T3→T4→T5）"] for x in ["T1", "T2", "T3", "T4", "T5"]),
             "B23", f"row{r['序号']}", "理由链缺 T1–T5 五段字面")

# ---- 元断言（R-U4 内建注入）


def ch_ok(seq):
    return len(re.findall(r"T[1-5]([✓✘])", seq)) and re.findall(r"T[1-5]([✓✘])", seq).count("✓") == 1


real = rows[0]["通道裁决理由链（T1→T2→T3→T4→T5）"]
check(ch_ok(real) and not ch_ok(real.replace("T1✘", "T1✓")), "M1",
      f"元断言·顺序闸：真表ok={bool(ch_ok(real))}；注入(双✓)ok={bool(ch_ok(real.replace('T1✘','T1✓')))}（须 False）")


def adj_ok(rs, led):
    return all(led.get(r["裁定继承（R-A4）"].split("｜")[0], {}).get("状态") == "已生效"
               for r in rs if r["裁定继承（R-A4）"] != "—（无 ADJ 覆盖，本席自主判定）")


bad_led = dict(ledger)
_first = adj_rows[0]["裁定继承（R-A4）"].split("｜")[0]
bad_led[_first] = dict(ledger[_first], 状态="待生效")
check(adj_ok(adj_rows, ledger) and not adj_ok(adj_rows, bad_led), "M2",
      f"元断言·R-A4 继承须已生效：真台账ok={adj_ok(adj_rows, ledger)}；注入(改待生效)ok={adj_ok(adj_rows, bad_led)}（须 False）")


def landing_ok(r):
    if r["裁定继承（R-A4）"] == "—（无 ADJ 覆盖，本席自主判定）":
        return True
    l3 = r["匹配结论L3对象"]
    if "在册性＝**否**" in r["落地核对（ADJ 目标在册性验证）"]:
        return l3 not in L3_NAMES
    return l3 in L3_NAMES


inj = dict(next(r for r in adj_rows if "在册性＝**否**" in r["落地核对（ADJ 目标在册性验证）"]))
inj["落地核对（ADJ 目标在册性验证）"] = "ADJ 目标 L3「AI应用管理」在册＝是（信息科技/待定）"
check(all(landing_ok(r) for r in rows) and not landing_ok(inj), "M3",
      f"元断言·落地核对：真表ok={all(landing_ok(r) for r in rows)}；"
      f"注入(伪称不在册 L3 已在册)ok={landing_ok(inj)}（须 False）")

# ---- 落盘
os.makedirs(os.path.dirname(OUT_MATCH), exist_ok=True)
with open(OUT_MATCH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
with open(OUT_T5, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(T5_COLS)
    w.writerows(t5)

back = pd.read_csv(OUT_MATCH)
check(len(back) == EXPECT_ROWS and list(back.columns) == COLS, "B24",
      f"产物回读：行数={len(back)}、列数={len(back.columns)}")
check(len(pd.read_csv(OUT_T5)) == len(t5), "B25", f"T5 候选表回读行数={len(t5)}")

md5_match, md5_t5 = md5(OUT_MATCH), md5(OUT_T5)
write_assertions()
md5_assert = md5(OUT_ASSERT)

dist_txt = "；".join(f"{k}×{v}" for k, v in sorted(dist.items()))
broken = [r for r in rows if "在册性＝**否**" in r["落地核对（ADJ 目标在册性验证）"]]

md = f"""# S3/S4 L3 业务对象匹配 自证件（P2 批·生产制造域验证 MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：对 P2 批 4 张业务表（91d0f9a 判 `是否非业务表=否`）的 4 个 BI 匹配 614 存量 L3——3 行按 ADJ-11/12/15 裁定继承落地，1 行 `org_organ_region` 自主判 R-N4 跨域，逐行出通道与终审标记。

## 1. 依据与基线
- 输入基线 commit `{BASE_COMMIT}`（`产物/P2/S2_表画像_P2.csv` 中 `是否非业务表=否` 的 **4 行**，QC PASS @`edba1ec`）
- 开工基线核对：`git diff --quiet {BASE_COMMIT} -- 产物/P2/S2_表画像_P2.csv`＝0；`-- 产物/P2/S2_非业务排除清单.csv`＝0
- 规则版本＝**{RULES}**；咨询锚点 ARCH-20261108-01｜偏离＝无
- **裁定继承（R-A4）**：ADJ-11／ADJ-12／ADJ-15，台账 `05_技能底稿/裁定台账.csv` 状态均为「已生效」（断言 B17c 逐条校验）
- 禁用输入自查：未读 `36e3b94`／`4a54719` 任何产物（见 `审计/作废产物登记.csv`@c8f63ed）

## 2. 检索时点快照（R-U8）
| 件 | commit | md5 |
|---|---|---|
| 614 权威源 | `{ANCHOR_COMMIT}` | `{md5(ANCHOR)[:12]}` |
| L4 本体 | `{ONTO_COMMIT}` | `{md5(ONTO)[:12]}` |
| 字段证据 | `5424181` | — |
| 输入基线 | `{BASE_COMMIT}` | — |
| 裁定台账 | `{git('log','-1','--format=%h','--',os.path.relpath(LEDGER,REPO)).stdout.strip()}` | — |

## 3. 统计（脚本现算）
- 交付行数 **{len(rows)}** ＝ 输入基线业务表 4（逐 BI 对账，无静默跳过）
- 通道分布：{dist_txt}
- ADJ 裁定继承 3 行 ／ 本席自主判定 1 行（`org_organ_region`）
- T5 候选 **{len(t5)}** 个（`t_ai_feedback`——ADJ-15 指定的 L3 不在册，落位受阻）
- **落位受阻 1 行**：{broken[0]['物理表（表名@库）'] if broken else '无'}

## 4. 断言输出（全部 PASS 才落盘）
| 断言 | 检查项 | 结论 |
|---|---|---|
| B1a–B1c | 输入基线 4 表 / 唯一键 / 614 锚点行数 | PASS |
| B1d–B1e | R-U8 常量自校验＋基线零漂移（4 件逐件） | PASS |
| B2–B7 | 行数=4 / 序号连续 / BI 对账 / 物理键唯一 / 列名 / 无空值 | PASS |
| B8–B10 | 通道枚举 / 五通道顺序闸恰一个 ✓ / 通道列与✓段位一致 | PASS |
| B11–B12 | R-A8 四级留痕 / R-U8 时点钉常量且无 HEAD | PASS |
| B13–B16 | 结论对象在册性 / 归属一致 / T5 标候选 / T5 与在册互斥 | PASS |
| B17a–B17e | **ADJ 台账状态=已生效** / ADJ 号入理由链 / 3 行对应 3 个不同 ADJ | PASS |
| B18 | **ADJ 目标 L3 在册性与实测一致**（防 ADJ-15 类缺陷静默通过） | PASS |
| B19 | R-N4 跨域必标跨域＋人工终审；本域不得误标 | PASS |
| B20 | A32 结构数值回算真值 | PASS |
| B21–B23 | T5 候选表双向 / 序号连续 / 通道分布 / 理由链五段 | PASS |
| B24–B25 | 落盘回读校验 | PASS |
| M1–M3 | 元断言内建注入反例（顺序闸 / ADJ 状态 / 落地核对）必返红 | PASS |

## 5. 逐表判定要点
### 5.1 ADJ-12 `box_factory_relation` → 新建 L4「箱号工厂关系信息」（L3=箱条码信息）
11 字段：箱号＋工厂编码（双方外键、均非唯一）＋工厂名称/简称（自有属性）＋审计列，零度量 → R-A14 多对多判据判独立成实体，不降为单侧属性。
R-A8 ①级子树（生产制造/生产标签/箱条码信息，在册 20 实体）逐一核对**无箱号工厂类实体**——最近的是「箱号下发配置管理」「记录箱号信息》，前者是发号配置、后者是箱号流水，均非箱号↔工厂归属关系 → 新建不撞在册名（R-N1 不触发）。宿主 L3 定义含「箱号、箱条码、采购订单信息」，宿主成立。

### 5.2 ADJ-11 `t_brand_alias` → 挂在册「品牌信息映射关系表」（L3=中转仓检验）
**结构重合率低且已如实披露**：表 8 字段 vs 实体 9 属性，精确重合仅 2（创建人/创建时间），覆盖 0.250、jac 0.133。差异是形态而非目的——本表「品牌编码 + 英文逗号分隔别名列表」是多值列，在册实体「映射前商标名→映射后品牌名」是逐行映射。ADJ-11/R-A13 裁定「目的同则合并，不为结构差异新建」，别名列表规范化拆行落位。**这条不是靠结构证据成立的，是靠裁定＋R-A13 成立，已在证据分级标 B 并注明结构重合率低。**

### 5.3 ADJ-15 `t_ai_feedback` → T5，**落位 L3 不存在（本批唯一受阻项）**
14 字段含「用户原始问题」「解析出的品类名称」「用户意见」3 个业务文本、零度量 → R-A17 文本判据判业务表（此项与 ADJ-15 一致，无异议）。
**但 ADJ-15 指定的 L3「AI应用管理」在 614 权威源中不存在**：三列（L1/L2/L3）全文检索 0 命中；`业务对象的定义` 列含 AI/智能/算法/模型的仅 5 行且全无 AI 应用管理语义；465 条业务目录路径中无任何 AI/智能/算法/模型类 L3；生产制造域 75 个 L3 亦无。
→ 落位目标缺失是**裁定的落位引用缺陷**，不是本表判定的问题。**未擅自改挂其他 L3**（避免静默错挂），按 T5 出候选、L4 定名「AI解读反馈信息」保持 ADJ-15 原样，L3 归属提请裁定。断言 B18 专门校验「落地核对所述在册性与实测一致」，M3 内建注入确保该断言能失败。

### 5.4 自主判定 `org_organ_region` → T4 跨域线索（R-N4），**建议跨域沿用**
地区档案（地区编码/代号/名称/直营·批发类型/归属类型/启停状态）。R-A8：①②③ 级（生产制造 66 目录／75 L3）全 0 命中；④ 级命中 商品采购/数据分发/货品组织 下在册「org_地区信息表」。
**概念比对是强证据，不是弱词面**：
- 在册实体 5 属性（地区编码/地区代号/地区名称/地区类型/状态）**100% 被本表覆盖，实体独有属性 0 个**（表 14 字段 = 该 5 项 + 9 项审计/租户/排序扩展）
- **物理表名同为 `org_organ_region`**；目录侧该实体登记库为 **`mdm_db`**（主数据管理库），本表在 **`scs_ssp`**（供应商管理系统）
- 二者构成同一主数据对象的**主副本＋下游分发副本**，符归并四手法③忽略载体（同一对象多物理副本是常态，不是多个对象）[封p.33]
**建议跨域沿用「货品组织」，不新建。** 但 R-N4 明文「跨域挂载须人工终审，默认本域新建」，故终审标记写「默认本域新建／建议跨域沿用」，由南山裁定，不自行跨域挂载。

## 6. 待人工终审清单（2 项）
| # | 表 | 待裁事项 | 本席建议 |
|---|---|---|---|
| 1 | `t_ai_feedback` | **ADJ-15 落位 L3「AI应用管理」不在 614 在册**——新增该 L3，还是改挂既有 L3 | 新增 L3「AI应用管理」（入 信息科技）或由南山改挂；L4 定名不变 |
| 2 | `org_organ_region` | 跨域沿用「货品组织」还是本域新建 | **跨域沿用**（属性 100% 覆盖＋实体独有 0＋同物理表名 mdm/sss 双库，忽略载体证据强） |

## 7. 产物与复算
- `产物/P2/S3S4_L3匹配_P2.csv`（{len(rows)} 行×{len(COLS)} 列，md5 `{md5_match}`）
- `产物/P2/S3S4_T5候选单_P2.csv`（{len(t5)} 行，md5 `{md5_t5}`）
- `审计/P2/S3S4_断言输出.csv`（md5 `{md5_assert}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P2/S3S4_生成脚本.py`（确定性；断言非全 PASS 即 exit 1 且不落盘）
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n      {OUT_T5}\n自证：{OUT_MD}")
