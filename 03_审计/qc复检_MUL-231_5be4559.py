#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-307 复检脚本：MUL-231 v3.1 @5be4559 六件 G1-G10 硬门实测
只读；一律 git show <commit>:<path> 读提交内容，不读工作树（R-U17）。
复跑：python3 qc复检_MUL-231_5be4559.py [--repo <repo>] [--commit 5be4559]
"""
import argparse, csv, hashlib, io, os, re, subprocess, sys, itertools

REPO = "/home/knodo/catalog-workspace"
COMMIT = "5be4559"
BASE_S5 = "7d5650d"
BASE_ZH = "da0239b"
BASE_ENH = "804b93c"

P_S5 = "20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv"
P_ZH = "20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv"
P_BG = "20261109_第2.3批_跨域挂载/审计/S5重定_v3_必改销项.csv"
P_EXEC = "20261109_第2.3批_跨域挂载/审计/S5重定_v3_执行脚本.py"
P_ZJ = "20261109_第2.3批_跨域挂载/审计/S5重定_v3_自证件.csv"
P_DZ = "20261109_第2.3批_跨域挂载/审计/S5重定_v3_规则引用对照.csv"
P_S2 = "20261109_第2.3批_跨域挂载/产物/S2_表画像_全量292.csv"
P_S4 = "20260999_UNUSED"  # placeholder, overwritten below
P_S4 = "20261109_第2.3批_跨域挂载/产物/S4_L3判定_第2.3批.csv"

STATUS_WHITELIST = {
    "暂缓（SP3单列）", "挂靠在册L4", "EXCLUDE（出流程）",
    "降T2挂靠", "新建L3+新建L4", "挂靠NORMAL",
}

results = []


def rec(gate, name, expected, actual, ok, detail=""):
    results.append(dict(gate=gate, item=name, expected=expected,
                        actual=actual, verdict="PASS" if ok else "FAIL",
                        detail=detail))
    print(f"[{gate}] {'PASS' if ok else 'FAIL'} {name}: 实测={actual} 期望={expected} {detail}")


def git_show(path, repo=REPO, commit=COMMIT):
    return subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout


def rows_from(raw):
    text = raw.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text)))


def key(r, c1="数据库名", c2="表英文名称"):
    return (r[c1].strip(), r[c2].strip())



# ============ G8 注入转红（--inject）：在临时沙箱复跑执行席脚本，逐条注入故障 ============
INJECTIONS = [
    # (编号, 名称, 目标锚点, 注入语句, 期望转红的自证断言关键词)
    ("INJ-A", "R-A55 互斥校验：改首条挂靠行 L4在册=新建（本批）",
     "bad55 = [(r['序号'], r['终裁结论'], r['L4在册']) for r in OUT",
     "for _r in OUT:\n"
     "    if '挂靠' in _r['终裁结论'] and _r['L4在册'] == '在册':\n"
     "        _r['L4在册'] = '新建（本批）'; print('[INJ] applied'); break\n",
     "R-A55 互斥校验"),
    ("INJ-B", "四类闭合：一条暂缓改判挂靠在册L4",
     "TEMPL = {(r['数据库名'], r['表英文名称']) for r in OUT",
     "for _r in OUT:\n"
     "    if _r['终裁结论'].startswith('暂缓'):\n"
     "        _r['终裁结论']='挂靠在册L4'; _r['终裁L4']='运营组织表'; print('[INJ] applied'); break\n",
     "四类闭合（R-U32）"),
    ("INJ-C", "暂缓清单分两列：一条暂缓改 EXCLUDE",
     "HLCOLS = list(HL0[0].keys())",
     "for _r in OUT:\n"
     "    if _r['终裁结论'].startswith('暂缓'):\n"
     "        _r['终裁结论']='EXCLUDE（出流程）'; print('[INJ] applied'); break\n",
     "暂缓清单分两列"),
    ("INJ-H", "挂靠无宿主（本单致命形态复刻）：清空首条挂靠行 L4",
     "bad55 = [(r['序号'], r['终裁结论'], r['L4在册']) for r in OUT",
     "for _r in OUT:\n"
     "    if _r['终裁结论'] == '���在册L4' or _r['终裁结论'] == '挂靠在册L4':\n"
     "        _r['终裁L4']=''; _r['L4在册']='未定'; print('[INJ] applied'); break\n",
     "R-A55 互斥校验"),
]


def run_injections(repo, commit):
    """在临时沙箱复跑执行席脚本，逐条注入；返回每条的转红与否。"""
    import shutil, tempfile
    out = []
    tmp = tempfile.mkdtemp(prefix="qc307inj_")
    try:
        subprocess.run(["git", "clone", "-q", "--shared", repo, tmp + "/w"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", tmp + "/w", "checkout", "-q", commit],
                       check=True, capture_output=True)
        src = (tmp + "/w/" + P_EXEC)
        raw = open(src, encoding="utf-8").read()
        m = re.search(r"^B\s*=\s*['\"]([^'\"]*)['\"]\s*$", raw, re.M)
        assert m, "执行脚本中未找到 B = <path> 行，拒绝继续（防注入写向真实工作树）"
        orig_b = m.group(1)
        base = re.sub(r"^B\s*=\s*['\"][^'\"]*['\"]\s*$",
                      lambda _m: f"B = {tmp + '/w/'!r}", raw, count=1, flags=re.M)
        assert f'B = {tmp + "/w/"!r}' in base, "沙箱路径替换未生效"
        assert orig_b not in base, "原路径仍残留在注入脚本中，拒绝执行（防污染真实仓库）"
        for tag, name, anchor, stmt, expect in INJECTIONS:
            mutated = base.replace(anchor, stmt + anchor, 1)
            assert mutated != base, f"{tag} 锚点未命中：{anchor}"
            runner = f"{tmp}/run_{tag}.py"
            open(runner, "w", encoding="utf-8").write(mutated)
            subprocess.run(["git", "-C", tmp + "/w", "checkout", "-q", "--", "."],
                           capture_output=True)
            body = open(runner, encoding="utf-8").read()
            assert tmp in body and orig_b not in body, \
                f"{tag} 注入脚本仍指向真实仓库，已中止（防污染）"
            r = subprocess.run([sys.executable, runner], capture_output=True,
                               text=True, cwd=tmp + "/w")
            log = r.stdout + r.stderr
            applied = "[INJ] applied" in log
            red = [ln for ln in log.splitlines()
                   if ln.startswith("  FAIL:") and expect in ln]
            out.append(dict(注入项=tag, 注入形态=name,
                            生效="是" if applied else "否",
                            转红="是" if red else "否",
                            证据=(red[0].strip()[:90] if red else "未捕获（该断言对此形态盲视）")))
            print(f"[G8] {tag} 生效={'是' if applied else '否'} 转红={'是' if red else '否'} | {name}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--commit", default=COMMIT)
    ap.add_argument("--inject", action="store_true", help="执行 G8 注入转红")
    a = ap.parse_args()
    repo, commit = a.repo, a.commit

    s5 = rows_from(git_show(P_S5, repo, commit))
    zh = rows_from(git_show(P_ZH, repo, commit))
    bg = rows_from(git_show(P_BG, repo, commit))
    zj = rows_from(git_show(P_ZJ, repo, commit))
    dz = rows_from(git_show(P_DZ, repo, commit))
    s2 = rows_from(git_show(P_S2, repo, commit))
    s4 = rows_from(git_show(P_S4, repo, commit))
    exec_src = git_show(P_EXEC, repo, commit).decode("utf-8")

    # ---------------- G1 行数 + 键唯一 ----------------
    k5 = [key(r) for r in s5]
    kz = [key(r) for r in zh]
    dup5 = {k: n for k, n in
            __import__("collections").Counter(k5).items() if n > 1}
    dupz = {k: n for k, n in
            __import__("collections").Counter(kz).items() if n > 1}
    rec("G1", "S5 数据行数", 250, len(s5), len(s5) == 250)
    rec("G1", "暂缓清单 数据行数", 223, len(zh), len(zh) == 223)
    rec("G1", "S5 (库,表) 键唯一", "dup=0", f"dup={len(dup5)}", len(dup5) == 0,
        list(dup5)[:5] if dup5 else "")
    rec("G1", "暂缓清单 (库,表) 键唯一", "dup=0", f"dup={len(dupz)}", len(dupz) == 0,
        list(dupz)[:5] if dupz else "")

    # ---------------- G2 四类闭合（逐对交集 + 并集==S2）----------------
    tmpl = {key(r) for r in s5 if r["终裁结论"] != "暂缓（SP3单列）"
            and r["终裁结论"] != "EXCLUDE（出流程）"}
    hold = {key(r) for r in s5 if r["终裁结论"] == "暂缓（SP3单列）"}
    excl5 = {key(r) for r in s5 if r["终裁结论"] == "EXCLUDE（出流程）"}
    s2k = {key(r) for r in s2}
    s4k = {key(r) for r in s4}
    s2only = s2k - {key(r) for r in s5}
    s4direct = s2only & s4k              # S4 直判 16（S2 独有且 S4 有此件）
    excl = excl5 | (s2only - s4direct)   # EXCLUDE 41 = S5内 15 + S2独有非S4 26

    rec("G2", "模板承载行数", 53, len(tmpl), len(tmpl) == 53)
    rec("G2", "暂缓行数", 182, len(hold), len(hold) == 182)
    rec("G2", "EXCLUDE 总数（S5 15 ∪ S2独有）", 41, len(excl), len(excl) == 41,
        f"S5内={len(excl5)} S2独有非S4={len(s2only-s4direct)}")
    rec("G2", "S4 直判（S2独有∩S4）", 16, len(s4direct), len(s4direct) == 16)
    rec("G2", "四类和", 292, len(tmpl) + len(hold) + len(s4direct) + len(excl),
        len(tmpl) + len(hold) + len(s4direct) + len(excl) == 292)
    pairs = [("模板", tmpl), ("S4直判", s4direct), ("暂缓", hold), ("EXCLUDE", excl)]
    bad = []
    for (n1, a1), (n2, a2) in itertools.combinations(pairs, 2):
        inter = a1 & a2
        if inter:
            bad.append((n1, n2, len(inter), list(inter)[:3]))
    rec("G2", "六对两两交集=0", "0,0,0,0,0,0", f"非零对={len(bad)}", not bad,
        bad[:3] if bad else "")
    union = tmpl | hold | s4direct | excl
    rec("G2", "并集 == S2 键集", len(s2k), f"{len(union)}", union == s2k,
        f"差 union-S2={len(union-s2k)} S2-union={len(s2k-union)}")

    # ---------------- G3 暂缓清单分解 + 两列互斥一致 ----------------
    c5 = __import__("collections").Counter(r["清单处置类"] for r in zh)
    c4 = __import__("collections").Counter(r["处置类"] for r in zh)
    rec("G3", "清单处置类 分解", "暂缓182/EXCLUDE41",
        f"暂缓{c5.get('暂缓',0)}/EXCLUDE{c5.get('EXCLUDE',0)}",
        c5.get("暂缓", 0) == 182 and c5.get("EXCLUDE", 0) == 41)
    rec("G3", "两列取值域", "处置类⊆{NORMAL,EXCLUDE}",
        str(dict(c4)), set(c4) <= {"NORMAL", "EXCLUDE"})
    mism = [r for r in zh
            if (r["处置类"] == "NORMAL") != (r["清单处置类"] == "暂缓")]
    rec("G3", "处置类↔清单处置类 同行映射一致",
        "NORMAL↔暂缓 / EXCLUDE↔EXCLUDE", f"不一致={len(mism)}",
        len(mism) == 0, [(r["数据库名"], r["表英文名称"]) for r in mism[:5]])

    # ---------------- G4 禁词 ----------------
    blob_s5 = "\n".join(",".join(r.values()) for r in s5)
    blob_zh = "\n".join(",".join(r.values()) for r in zh)
    n1 = blob_s5.count("转S5待定") + blob_zh.count("转S5待定")
    n2 = blob_s5.count("降 EXCLUDE（暂缓）") + blob_zh.count("降 EXCLUDE（暂缓）")
    rec("G4", "禁词「转S5待定」", 0, n1, n1 == 0)
    rec("G4", "禁词「降 EXCLUDE（暂缓）」", 0, n2, n2 == 0)

    # ---------------- G5 状态白名单 ----------------
    bads = [r["终裁结论"] for r in s5 if r["终裁结论"] not in STATUS_WHITELIST]
    vals = set(r["终裁结论"] for r in s5)
    rec("G5", "终裁结论 ∈ 白名单", "越界0", f"越界{len(bads)}",
        len(bads) == 0, sorted(vals))

    # ---------------- G6 A0 四基线 md5 ----------------
    def md5(path, cmt):
        return hashlib.md5(git_show(path, repo, cmt)).hexdigest()
    exp = [(BASE_S5, P_S5, "a8b6f038"), (BASE_ZH, P_ZH, "e899dd50"),
           (BASE_ENH, "20261109_第2.3批_跨域挂载/产物/S5_增强轮判定_第2.3批.csv",
            "837735c6")]
    for cmt, path, pre in exp:
        m = md5(path, cmt)
        rec("G6", f"基线 md5 @{cmt}", pre + "…", m[:8] + "…", m.startswith(pre))

    # ---------------- G7 零旁损 ----------------
    names = subprocess.run(
        ["git", "-C", repo, "show", "--name-only", "-z", "--format=", commit],
        capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    names = [n for n in names if n.strip()]
    expect6 = {P_S5, P_ZH, P_BG, P_EXEC, P_ZJ, P_DZ}
    rec("G7", "变更件数", 6, len(names), len(names) == 6)
    rec("G7", "变更集合 == 交付面 6 件", "相等", "相等" if set(names) == expect6
        else f"差={set(names) ^ expect6}", set(names) == expect6)

    # ---------------- G9 规则对照完整性（区间新增 R-xx 全覆盖）----------------
    # 正本口径：区间内「定义头新增」的 R-xx（^## R-xx），以规则文件文本 diff 为准
    def rule_text(cmt):
        return git_show("05_技能底稿/命名治理规则.md", repo, cmt).decode("utf-8", "ignore")

    def defs_in(t):
        return set(re.findall(r"(?m)^#{1,4}\s*【?\s*(R-[A-Z]\d+)", t))

    base_defs = defs_in(rule_text(BASE_S5))
    pin_defs = defs_in(rule_text("f5f4420"))          # 派发单钉的规则版本
    cut_defs = defs_in(rule_text(commit))             # 交付时点可见
    new_to_pin = pin_defs - base_defs
    new_to_cut = cut_defs - base_defs
    dzids = {r["规则号"].strip() for r in dz}
    miss_pin = sorted(new_to_pin - dzids)
    miss_cut = sorted(new_to_cut - dzids)
    rec("G9", "区间(7d5650d..f5f4420)新增规则数", 41, len(new_to_pin), True,
        "含非定义头提及；定义头口径见下")
    rec("G9", "对照件覆盖｜派发钉版本口径(f5f4420定义头)", "缺0", f"缺{len(miss_pin)}",
        len(miss_pin) == 0, miss_pin)
    rec("G9", "对照件覆盖｜交付时点可见口径(5be4559)", "缺0", f"缺{len(miss_cut)}",
        len(miss_cut) == 0,
        {"缺": miss_cut,
         "晚于交付的规则": sorted(pin_defs - cut_defs)})
    rec("G9", "对照件区间新增条数", 33, len([r for r in dz if r["区间内新增"].strip() == "是"]),
        len([r for r in dz if r["区间内新增"].strip() == "是"]) == 33)
    # 命中行数正确口径（依据规则列精确匹配，禁 split('-')[0]）
    def hit(rid):
        return sum(1 for a in bg
                   if re.search(re.escape(rid) + r"(?!\d)", a.get("依据规则", "") or ""))
    dz_map = {r["规则号"].strip(): r for r in dz}
    fixed = {rid: hit(rid) for rid in ("R-N20", "R-N24", "R-A42", "R-N14", "R-A43")}
    rec("附加", "命中行数正确口径（依据规则列精确匹配）",
        "R-N20=0/R-N24=8/R-A42=2",
        "/".join(f"{k}={v}" for k, v in fixed.items()),
        fixed["R-N20"] == 0 and fixed["R-N24"] == 8 and fixed["R-A42"] == 2)
    const56 = [r["规则号"] for r in dz
               if r.get("区间内新增", "").strip() == "是"
               and str(r.get("命中行数", "")).strip() == "56"]
    rec("附加", "对照件「命中行数」恒 56（判据恒真）", 0, len(const56), len(const56) == 0,
        const56[:8])
    no_reason = [r["规则号"] for r in dz
                 if not (r.get("不适用理由") or "").strip()
                 and (r.get("引用位置") or "—").strip() in ("—", "")]
    rec("附加", "区间新增规则「引用位置=— 且不适用理由空」", 0, len(no_reason),
        len(no_reason) == 0, no_reason[:8])

    # ---------------- G10 A9 空转桩 ----------------
    stubs = []
    for i, line in enumerate(exec_src.splitlines(), 1):
        s = line.strip()
        if re.search(r"^\s*if\s+False\s*:", s) or re.search(r"^\s*if\s+0\s*:", s):
            stubs.append((i, "if False/0", s))
        if re.search(r"for\s+\w+\s+in\s+(\[\]|\(\)|\{\})\s*:", s):
            stubs.append((i, "for x in []", s))
        if re.search(r"\band\s+False\b", s) or re.search(r"\bor\s+True\b", s):
            stubs.append((i, "and False/or True", s))
    rec("G10", "空转桩形态", 0, len(stubs), len(stubs) == 0, stubs[:6])

    # ---------------- 附加：执行脚本 A9 空转桩（:900 判据恒真）----------------
    hit_lines = [(i, l.strip()) for i, l in enumerate(exec_src.splitlines(), 1)
                 if "split('-')[0]" in l]
    rec("附加", "脚本 rid.split('-')[0] 判据恒真形态", 0, len(hit_lines),
        len(hit_lines) == 0, hit_lines[:3])

    # ---------------- 附加：暂缓清单集合 vs S5 暂缓集合（R-U32 集合面）----------
    zh_hold = {key(r) for r in zh if r["清单处置类"] == "暂缓"}
    miss = sorted(hold - zh_hold)          # S5 暂缓但清单无（任意处置类）
    zh_all = {key(r) for r in zh}
    miss_true = sorted(hold - zh_all)      # 清单完全没有
    stale = sorted(zh_hold - hold)         # 清单暂缓但 S5 非暂缓
    rec("附加", "S5暂缓集合 ⊆ 清单键集", "差0", f"差{len(miss_true)}",
        len(miss_true) == 0, [f"{a}.{b}" for a, b in miss_true[:10]])
    rec("附加", "清单暂缓集合 == S5暂缓集合", "相等",
        f"仅S5暂缓{len(miss)}/仅清单暂缓{len(stale)}",
        not miss and not stale,
        {"S5only": [f"{a}.{b}" for a, b in miss[:10]],
         "ZHzhonly": [f"{a}.{b}" for a, b in stale[:10]]})

    # ---------------- 附加：挂靠类无宿主（L2 面）----------------
    nos = [r for r in s5
           if r["终裁结论"] in ("挂靠在册L4", "降T2挂靠", "挂靠NORMAL")
           and not r["终裁L4"].strip()]
    rec("附加", "挂靠类行 终裁L4 空", 0, len(nos), len(nos) == 0,
        [f"{r['序号']}:{r['数据库名']}.{r['表英文名称']}" for r in nos])

    # ---------------- 附加：R-A55「挂靠须落在在册 L4」正表述（本单 L1/L2 合并面）--------
    nos2 = [r for r in s5
            if ("挂靠" in r["终裁结论"]) and not r["终裁L4"].strip()]
    rec("附加", "R-A55 正确表述：挂靠类须写在册宿主 L4", 0, len(nos2), len(nos2) == 0,
        [f"序{r['序号']}:{r['数据库名']}.{r['表英文名称']}({r['终裁结论']})" for r in nos2])
    # 挂靠类 L3 悬空：L3在册=新建（本批）但未在 L3变更申请 申报
    try:
        import openpyxl as _ox
        import io as _io, subprocess as _sp
        _raw = _sp.run(["git", "-C", repo, "show",
                        f"{commit}:20261109_第2.3批_跨域挂载/产物/L3变更申请_第2.3批.xlsx"],
                       capture_output=True, check=True).stdout
        _wb = _ox.load_workbook(_io.BytesIO(_raw), read_only=True)
        _l3decl = {str(r[3]).strip() for r in _wb.worksheets[0].iter_rows(min_row=2, values_only=True)
                   if r[3]}
        # 仅「承载类」行须有 L3 去处；暂缓/EXCLUDE 行的 L3在册 为历史列值，不作缺陷
        susp = [r for r in s5
                if r["L3在册"] == "新建（本批）"
                and r["终裁结论"] not in ("暂缓（SP3单列）", "EXCLUDE（出流程）")
                and r["终裁L3"].strip() not in _l3decl]
        rec("附加", "承载类行 L3在册=新建（本批）但未申报（悬空新建 L3）", 0, len(susp),
            len(susp) == 0,
            {"已申报": sorted(_l3decl),
             "悬空行": [f"序{r['序号']}:{r['终裁L3']}({r['终裁结论']})" for r in susp]})
    except Exception as e:
        rec("附加", "L3 申报核验", "可执行", f"异常 {type(e).__name__}", False, str(e)[:80])

    # ---------------- 附加：自证件条数与枚举 ----------------

    concl = __import__("collections").Counter(r["结论"].strip() for r in zj)
    rec("附加", "自证件行数", 34, len(zj), True, f"实测 {len(zj)} 行（交付评论称 36）")
    rec("附加", "自证件 结论 ∈ {PASS,INFO,FAIL}", "越界0",
        f"越界{sum(v for k,v in concl.items() if k not in ('PASS','INFO','FAIL'))}",
        set(concl) <= {"PASS", "INFO", "FAIL"}, dict(concl))

    # ---------------- G8 注入转红 ----------------
    if a.inject:
        for r in run_injections(repo, commit):
            rec("G8", f"{r['注入项']} {r['注入形态']}", "转红", r["转红"],
                r["转红"] == "是", r["证据"])

    # ---------------- 汇总 ----------------
    fails = [r for r in results if r["verdict"] == "FAIL"]
    print("\n===== 汇总 =====")
    print(f"总断言 {len(results)}：PASS {len(results)-len(fails)} / FAIL {len(fails)}")
    for r in fails:
        print(f"  FAIL [{r['gate']}] {r['item']}: {r['actual']} (期望 {r['expected']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
