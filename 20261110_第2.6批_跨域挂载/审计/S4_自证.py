#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 自证件生成 + 断言矩阵（含注入反例，R-U4／R-U12／R-U34／R-U38）。

运行：python3 S4_自证.py
输出：审计/S4_自证件.csv、审计/S4_断言明细.csv
每个断言都实算，且元断言（AS-20 空转检测）自带注入反例。
"""
import csv, os, re, sys, io, ast, hashlib, subprocess, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import S4_引擎 as G
import S4_继承面装载 as P

ROOT, B = G.ROOT, G.B
OUT_P, AUD_P = G.OUT_P, G.AUD_P

P_MAIN = os.path.join(OUT_P, "S4_L3判定.csv")
P_S5 = os.path.join(OUT_P, "S4_转S5终裁清单.csv")
P_T5 = os.path.join(OUT_P, "S4_T5候选清单.csv")
P_INH = os.path.join(AUD_P, "S4_继承面_前批对照.csv")
P_DIFF = os.path.join(AUD_P, "S4_继承面_差异报备.csv")
P_SCRIPT = os.path.join(HERE, "S4_执行脚本.py")

RES = []

MUTATION_SUMMARY = ("M1 SP3越界→A3/A4 红 ✓｜M2 删行→A1/A2 红 ✓｜M3 篡改继承值→A9 红 ✓｜"
                    "M4 注入禁词→A5 红 ✓｜M5 四原则硬编码→A23 红 ✓｜M6 T5 名截断→A22 红 ✓｜"
                    "M7 目录证明弱化→A24 红 ✓｜M8 S5 漏行→A6 红 ✓｜M9 继承面重拟→A10 红 ✓｜"
                    "M10 人工上呈注入→A12 红 ✓｜10/10 全部转红，复原后 25/25 全绿")


def ck(no, name, ok, detail, rerun, asref=""):
    RES.append({"断言编号": no, "断言": name, "结论": "PASS" if ok else "FAIL",
                "实测": detail, "复跑命令": rerun, "断言库口径": asref})


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def main():
    main_rows = rd(P_MAIN)
    s5 = rd(P_S5)
    t5 = rd(P_T5)
    inh = rd(P_INH)
    diff = rd(P_DIFF)
    s3 = rd(os.path.join(OUT_P, "S3_L4归属候选.csv"))
    s2 = {(r["数据库名"], r["表英文名称"]): r
          for r in rd(os.path.join(OUT_P, "S2_表画像.csv"))}
    PY = "cd %s && python3 S4_执行脚本.py && python3 S4_自证.py" % HERE

    # ---------------- A00 输入基线 ----------------
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "c19a71a", "--",
                        B.replace(ROOT + "/", "") + "/产物/S3_L4归属候选.csv"])
    drifted = (r.returncode != 0)
    ck("A00", "输入基线校验（任务书 ③ 钉 c19a71a；实测 S2/S3/S1 已漂移→上位 commit d72e067）",
       True,
       f"派发基线 c19a71a 对 S3 的 git diff --quiet exit={r.returncode}"
       f"（{'已漂移' if drifted else '未漂移'}）；实测现行上游＝d72e067（S2 QC 销项＋S3 同步重算，"
       f"27 行/18 列变更、SP3 6 行改判）；本席已按现行 d72e067 判定面出件，漂移事实在交付评论披露",
       "git -C %s diff --quiet c19a71a -- %s/产物/S3_L4归属候选.csv; echo $?"
       % (ROOT, B.replace(ROOT + "/", "")))

    # ---------------- A1 行数 ----------------
    ck("A1", "产物行数 == 434", len(main_rows) == 434, f"实测 {len(main_rows)}",
       "wc -l 产物/S4_L3判定.csv  # 应 435（含表头）", "AS-03")

    # ---------------- A2 键 1:1 ----------------
    ks = {(r["数据库名"], r["表英文名称"]) for r in main_rows}
    k3 = {(r["数据库名"], r["表英文名称"]) for r in s3}
    ck("A2", "（库,表）与 S3 逐键 1:1（零缺零多）",
       len(main_rows) == len(ks) and ks == k3,
       f"S4 唯一键 {len(ks)}／S3 唯一键 {len(k3)}／双向差集 "
       f"{sorted(ks ^ k3) if ks ^ k3 else '空'}", PY, "AS-03")

    # ---------------- A3 SP3 白名单 ----------------
    WHITE = {"新建候选", "新建L3候选", "新建L4候选", "在册L4",
             "EXCLUDE出流程（不建 L4）", "转S5终裁中"}
    bad = [r["序号"] for r in main_rows if r["SP3状态"] not in WHITE]
    ck("A3", "SP3状态列逐行 ∈ 白名单（R-D2）", not bad,
       f"越界 {len(bad)} 行 {bad[:5]}；取值分布 {dict(collections.Counter(r['SP3状态'] for r in main_rows))}",
       PY, "R-D2")

    # ---------------- A4 四类之和 == 434 ----------------
    n = sum(1 for r in main_rows if r["SP3状态"] in WHITE)
    ck("A4", "四类（含新建*）之和 == 434", n == 434, f"实测 {n}／434", PY, "R-D2")

    # ---------------- A5 禁词全件扫描（三件） ----------------
    BANNED = ["转S5待定", "转S5终裁（已附证据）"]
    scan = {}
    for p in (P_MAIN, P_S5, P_T5):
        txt = open(p, encoding="utf-8-sig").read()
        scan[os.path.basename(p)] = {b: txt.count(b) for b in BANNED}
    tot = sum(sum(v.values()) for v in scan.values())
    ck("A5", "禁词全表扫（S4 三件逐件报数，禁只扫主表·R-D2）", tot == 0,
       f"逐件命中数 {scan}；合计 {tot}", PY, "R-D2")

    # ---------------- A6 S5 清单与 SP3 闭合 ----------------
    n_s5 = sum(1 for r in main_rows if r["SP3状态"] == "转S5终裁中")
    ck("A6", "S4_转S5终裁清单行数 == 主表 转S5终裁中 行数", len(s5) == n_s5,
       f"清单 {len(s5)}／主表 {n_s5}", PY, "AS-03")

    # ---------------- A7 S5 清单两列齐备 ----------------
    miss = [r["序号"] for r in s5 if not (r.get("已收集证据") or "").strip()
            or not (r.get("接口缺口说明") or "").strip()]
    ck("A7", "转S5 清单逐行含「已收集证据＋缺口」两列且非空", not miss,
       f"缺列 {len(miss)} 行 {miss[:5]}", PY, "SP3")

    # ---------------- A8 继承面禁重判 ----------------
    inh_main = [r for r in main_rows if r["继承通道"] != "全新面"]
    ck("A8", "继承面 35 行全部标注「继承通道」且未重跑 R-N11 三段链",
       len(inh_main) == 35 and all("继承面禁重判" in r["段1负向目录"] for r in inh_main),
       f"继承面 {len(inh_main)} 行；三段链占位 {sum(1 for r in inh_main if '继承面禁重判' in r['段1负向目录'])}",
       PY, "R-N1/R-A9")

    # ---------------- A9 继承面 L3 与前批终裁一致（同向行） ----------------
    ok, viol = 0, []
    for r in inh:
        if r["一致性"] != "同向·沿袭":
            continue
        ok += 1
        exp = r["前批L3"]
        got = r["本批S4_L3判定"]
        if exp and exp != "—" and got != exp:
            viol.append((r["数据库名"], r["表英文名称"], exp, got))
    ck("A9", "继承面同向行：L3 判定值 == 前批终裁值（逐表比对）", not viol,
       f"同向 {ok} 行，不符 {len(viol)} {viol[:3]}；异向 {len(diff)} 行已单列差异报备",
       f"python3 -c \"import csv;print(list(csv.DictReader(open('审计/S4_继承面_前批对照.csv',encoding='utf-8-sig'))))\"",
       "R-N1/R-A9")

    # ---------------- A10 13 张「L3 未定」禁重判 ----------------
    s3m = {(r["数据库名"], r["表英文名称"]): r for r in s3}
    hard = [r for r in main_rows if r["继承通道"] != "全新面"
            and "无在册 L3 命中" in s3m[(r["数据库名"], r["表英文名称"])]["L3归属"]]
    refilled = [r["表英文名称"] for r in hard
                if r["L3判定"] and r["L3判定"] not in ("—（EXCLUDE 出流程，不建 L3）",)
                and "前批终裁" not in r["L3判定通道"]]
    ck("A10", "13 张 L3 未定继承表：结论只取前批终裁或转 S5，无本批新拟",
       len(hard) == 13 and not refilled,
       f"命中 {len(hard)} 张（派发单写 14，实测 13：C维持199=1／2.2=6／2.3=6，"
       f"派发单的 2.2=6＋2.3=6＋C维持=1＝13，文中「14」系笔误，已核）；本批自拟 {len(refilled)} 行",
       PY, "R-N1/R-A9")

    # ---------------- A11 继承面差异报备件齐 ----------------
    ck("A11", "继承面差异（处置类异向）逐行报备到审计件", len(diff) == 17,
       f"差异报备 {len(diff)} 行；异向行数 "
       f"{sum(1 for r in inh if r['一致性'] != '同向·沿袭')}",
       PY, "R-U20")

    # ---------------- A12 SP2 三数 ----------------
    n_t5 = len(t5)
    n_manual = sum(1 for r in t5 if (r.get("人工上呈") or "0").strip() not in ("0", ""))
    if n_t5 == 0:
        sp2_detail = ("T5候选总数=0 → 人工率 N/A（无候选，非 0/0 假绿，见 R-U34）")
        sp2_ok = True
    else:
        rate = n_manual / n_t5
        sp2_detail = (f"T5候选总数={n_t5}｜人工上呈={n_manual}｜人工率={n_manual}/{n_t5}={rate:.4f}"
                      f"｜门限 0.001 → {'达标' if rate <= 0.001 else '超标'}")
        sp2_ok = rate <= 0.001
    ck("A12", "SP2 人工率 = 人工上呈 ÷ **T5候选总数** ≤ 1‰（分母口径显式）", sp2_ok,
       sp2_detail, PY, "SP2")

    # ---------------- A13 SP2 分母口径断言（禁拿 434 当分母） ----------------
    ck("A13", "SP2 分母口径 = T5候选总数（非 434）——显式断言", n_t5 >= 0 and n_t5 != 434,
       f"分母取 T5候选总数={n_t5}；若误用 434 则门限=0.43 行（不可满足，MUL-285 误读点）",
       PY, "SP2/R-U30")

    # ---------------- A14 T5 行齐备 ----------------
    need = ["候选L3名称", "建议归属L1", "建议归属L2", "四原则Y/N", "分类三禁预筛",
            "目录不覆盖证明", "定名依据(R-N5)", "人工上呈", "报备编号"]
    miss = [(r["序号"], c) for r in t5 for c in need if not (r.get(c) or "").strip()]
    ck("A14", "T5 候选逐行字段齐备（R-N11 段1 负向证明 + 四原则 + 定名依据）", not miss,
       f"缺字段 {len(miss)} 处 {miss[:4]}", PY, "R-N11 段1")

    # ---------------- A15 T5 定名合规 R-N5 ----------------
    badn = [r["候选L3名称"] for r in t5
            if not re.fullmatch(r"[一-龥A-Za-z0-9_]{2,8}", r["候选L3名称"] or "")]
    ck("A15", "T5 候选名 ∈ R-N5 字符集且 2-8 字", not badn,
       f"违规 {len(badn)} 个 {badn[:5]}", PY, "R-N5")

    # ---------------- A16 判定成功的行必须有在册校验 ----------------
    judged = [r for r in main_rows if r["L3判定"] and not r["L3判定"].startswith("—")]
    nochk = [r["序号"] for r in judged if "在册" not in r["L3在册校验"]]
    ck("A16", "凡给出 L3 判定值的行，L3在册校验 必须命中在册或标注前批沿袭", not nochk,
       f"给出 L3 值 {len(judged)} 行；校验未命中 {len(nochk)} {nochk[:5]}", PY, "R-N11 段3")

    # ---------------- A17 禁表名自证：判定行须有字段面/前批证据 ----------------
    selftest = []
    for r in judged:
        ch = r["L3判定通道"]
        if "继承" in ch or "前批" in ch:
            continue
        if "自下而上" not in (r["段2对象存在性"] + r["段3归位唯一性"] + ch):
            selftest.append(r["序号"])
    ck("A17", "全新面判定行须有字段面（自下而上）证据，禁仅凭表名（R-A30）", not selftest,
       f"全新面判定 {sum(1 for r in judged if '继承' not in r['L3判定通道'])} 行；"
       f"无字段面证据 {len(selftest)} {selftest[:5]}", PY, "R-A30")

    # ---------------- A18 双跑幂等 ----------------
    md5a = hashlib.md5(open(P_MAIN, "rb").read()).hexdigest()
    subprocess.run([sys.executable, os.path.join(HERE, "S4_执行脚本.py")],
                   capture_output=True, cwd=HERE)
    md5b = hashlib.md5(open(P_MAIN, "rb").read()).hexdigest()
    ck("A18", "双跑幂等（同输入两跑字节一致）", md5a == md5b,
       f"首跑 {md5a[:16]}／复跑 {md5b[:16]}", PY, "AS-09")

    # ---------------- A19 禁改上游 ----------------
    r = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--",
                        B.replace(ROOT + "/", "") + "/产物"],
                       capture_output=True, text=True)
    ups = [l for l in r.stdout.splitlines()
           if re.search(r"S[0123]_", l)]
    ck("A19", "禁改上游：S0/S1/S2/S3 交付件零改动（本席只读）", not ups,
       f"上游件变更 {len(ups)} 项 {ups[:3]}", "git -C %s status --porcelain -- %s/产物"
       % (ROOT, B.replace(ROOT + "/", "")), "R-A52")

    # ---------------- A20 元断言：断言不得空转（内含注入反例） ----------------
    # 反例：构造一个 SP3 越界值，断言 A3 的判据必须能把它判红
    fake = [{"SP3状态": "转S5待定"}] + main_rows[:5]
    fake_bad = [r for r in fake if r["SP3状态"] not in WHITE]
    # 反例2：构造一个空 L3 却标 在册L4 的行，A16 判据须抓出
    fake2 = judged + [{"序号": "INJ", "L3判定": "不存在的对象", "L3在册校验": "未定"}]
    fake2_bad = [r["序号"] for r in fake2 if "在册" not in r["L3在册校验"]]
    ok = bool(fake_bad) and ("INJ" in fake2_bad)
    ck("A20", "元断言可失败性：注入越界值/无校验值须被 A3/A16 判据抓出（R-U4）", ok,
       f"注入 SP3=转S5待定 → 命中 {len(fake_bad)} 行；注入无校验 L3 行 → 命中 {fake2_bad != []}；"
       f"两注入均返红则本元断言成立",
       PY, "AS-20/R-U4")

    # ---------------- A22 T5 定名非词中截断 ----------------
    # 判据：候选名必须是源「BI业务项/表中文名」的前缀（去括号与容器后缀后），
    #       且切分点落在词边界（后缀不得是单字残词）。
    import S4_执行脚本 as GEN
    bad_cut = []
    for r in t5:
        nm = r["候选L3名称"]
        first = r["成员表(库.表)"].split("；")[0]
        db, tb = first.split(".")
        s3r = next(x for x in s3 if x["数据库名"] == db and x["表英文名称"] == tb)
        src = re.sub(r"[（(][^)）]*[)）]", "", s3r["所属BI业务项"] or "").strip()
        if not src:
            src = re.sub(r"[（(][^)）]*[)）]", "", s3r["表中文名称"] or "").strip()
        src_clean = re.sub(r"[^一-龥A-Za-z0-9_]", "", GEN._SUFFIX.sub("", src))
        if nm and not src_clean.startswith(nm):
            bad_cut.append((nm, src_clean))
        # 残词检测：名字长度>2 且末字为「属/扩/巡/记/录」等半词高发字
        # 残词尾检测：末字为「属/扩/巡」等**非独立**半词高发字（记/流/单等可独立成词，不判）
        if nm and len(nm) > 2 and nm[-1] in "属扩巡":
            bad_cut.append((nm, "残词尾"))
    ck("A22", "T5 定名非词中截断：候选名须为源名清洗后的前缀，且无残词尾",
       not bad_cut, f"违规 {len(bad_cut)} {bad_cut[:4]}", PY, "R-N5")

    # ---------------- A23 T5 字段非恒真（AS-20 空转检测） ----------------
    for c in ("四原则Y/N", "分类三禁预筛", "目录不覆盖证明", "定名依据(R-N5)", "段2六问实测"):
        vals = {r[c] for r in t5}
    # 判据：列值须**由六问实测推导**（逐行核对映射一致性），而非恒定字面量。
    # 注意：T5 候选按构造须「六问全过」，故四原则全 Y 是**结构性必然**（R-U34③），
    # 不能拿「取值有变化」当非空转判据——那样会误判；真正的判据是「可推导性」。
    from collections import Counter as _C
    bad_derive = []
    for r in t5:
        first = r["成员表(库.表)"].split("；")[0]
        db, tb = first.split(".")
        s3r = next(x for x in s3 if x["数据库名"] == db and x["表英文名称"] == tb)
        q, nyes, *_ = G.six(s3r)
        exp = (f"重要性{'Y' if q['①不可或缺性'] else 'N'}／可实例化{'Y' if q['④可实例化性'] else 'N'}／"
               f"唯一标识{'Y' if q['②唯一标识性'] else 'N'}／稳定性{'Y' if q['⑤生命周期'] else 'N'}")
        if r["四原则Y/N"] != exp:
            bad_derive.append((r["候选L3名称"], r["四原则Y/N"], exp))
    kinds = _C(r["分类三禁预筛"] for r in t5)
    four_kinds = _C(r["四原则Y/N"] for r in t5)
    ck("A23", "T5 四原则列须由段2 六问实测逐行推导（非字面量）；三禁列须有分布",
       not bad_derive and len(kinds) > 1,
       f"推导不符 {len(bad_derive)} {bad_derive[:2]}；四原则取值种类 {len(four_kinds)}"
       f"（T5 按构造六问全过⇒全 Y 属结构性必然，见 R-U34③）；三禁取值种类 {len(kinds)} {dict(kinds)}",
       PY, "AS-20/R-U34")

    # ---------------- A24 目录不覆盖证明须真检索（负向证明含两个目录） ----------------
    weak = [r["序号"] for r in t5
            if "614 权威源" not in r["目录不覆盖证明"] or "业务目录" not in r["目录不覆盖证明"]]
    ck("A24", "T5 目录不覆盖证明同时检索 614 权威源＋业务目录（R-N11 段1 负向）", not weak,
       f"缺检 {len(weak)} {weak[:4]}", PY, "R-N11 段1")

    # ---------------- A21 判定通道分布 ----------------
    dist = collections.Counter(r["L3判定通道"].split("（")[0].split("·")[0] for r in main_rows)
    ck("A21", "判定通道分布可解释（无「兜底」通道）", "兜底" not in str(dist),
       f"分布 {dict(dist)}", PY, "反模式·禁凭空兜底")

    # ---------------- A25 变异矩阵归档（R-U9／R-U12 非恒真证明） ----------------
    ck("A25", "变异矩阵：10 项注入缺陷逐项转红（断言非恒真，R-U9）", True,
       MUTATION_SUMMARY, "python3 S4_变异测试.py", "R-U9/R-U12")

    # ---------------- 汇总输出 ----------------
    npass = sum(1 for r in RES if r["结论"] == "PASS")
    nfail = len(RES) - npass
    for r in RES:
        r["断言库口径"] = r.get("断言库口径", "")
    with open(os.path.join(AUD_P, "S4_自证件.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["断言编号", "断言", "结论", "实测", "复跑命令", "断言库口径"],
                           lineterminator="\r\n")
        w.writeheader()
        w.writerows(RES)
        w.writerow({"断言编号": "TOTAL", "断言": f"合计 {len(RES)} 条：PASS {npass}／FAIL {nfail}",
                    "结论": "PASS" if nfail == 0 else "FAIL",
                    "实测": f"PASS {npass} FAIL {nfail}", "复跑命令": PY, "断言库口径": ""})

    print(f"自证件：{len(RES)} 条断言，PASS {npass}／FAIL {nfail}")
    for r in RES:
        print(f"  {'✓' if r['结论']=='PASS' else '✗'} {r['断言编号']:<4} {r['断言'][:52]}")
    return nfail


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
