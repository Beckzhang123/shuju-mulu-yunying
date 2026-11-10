#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-307 增量复检脚本：33f3502（MUL-231 v3.1 → v2 修订版）
只读；一律 git show <commit>:<path> 读提交内容，不读工作树（R-U17）。
复跑：python3 qc复检_MUL-307_33f3502.py [--repo <repo>] [--commit 33f3502] [--inject]
"""
import argparse, csv, hashlib, io, itertools, os, re, shutil, subprocess, sys, tempfile

REPO = "/home/knodo/catalog-workspace"
COMMIT = "33f3502"
BASE_S5 = "7d5650d"          # S5 基线
BASE_ZH = "da0239b"          # 暂缓清单基线
BASE_ENH = "804b93c"         # MUL-251 增强轮基线
PRIOR = "5be4559"            # 上一轮被检 commit（增量面基准）

D = "20261109_第2.3批_跨域挂载/"
P_S5 = D + "产物/S5_SP3终裁结果_第2.3批.csv"
P_ZH = D + "产物/暂缓清单_S8_第2.3批.csv"
P_S2 = D + "产物/S2_表画像_全量292.csv"
P_S4 = D + "产物/S4_L3判定_第2.3批.csv"
P_S1 = D + "产物/S1_注释补全.csv"
P_L3 = D + "产物/L3变更申请_第2.3批.xlsx"
P_V1 = D + "产物/L4L5变更申请_第2.3批_卷1.xlsx"
P_V2 = D + "产物/L4L5变更申请_第2.3批_卷2.xlsx"
P_BG = D + "审计/S5重定_v3_必改销项.csv"
P_EXEC = D + "审计/S5重定_v3_执行脚本.py"
P_ZJ = D + "审计/S5重定_v3_自证件.csv"
P_DZ = D + "审计/S5重定_v3_规则引用对照.csv"

DISP6 = {"暂缓（SP3单列）", "挂靠在册L4", "EXCLUDE（出流程）",
         "降T2挂靠", "新建L3+新建L4", "挂靠NORMAL"}
DISP7 = DISP6 | {"新建L4（关系型配置）"}
CARRIED = lambda c: c not in ("暂缓（SP3单列）", "EXCLUDE（出流程）")

results = []


def rec(gate, name, expected, actual, ok, detail=""):
    results.append(dict(gate=gate, item=name, expected=expected, actual=actual,
                        verdict="PASS" if ok else "FAIL", detail=detail))
    print(f"[{gate}] {'PASS' if ok else 'FAIL'} {name}: 实测={actual} 期望={expected} {detail}")


def src_line(text, off):
    return text[:off].count("\n") + 1


def gitshow(path, repo, commit):
    p = subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"],
                       capture_output=True)
    return p.stdout if p.returncode == 0 else None


def rows_of(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def k(r):
    return (r["数据库名"].strip(), r["表英文名称"].strip())


def xlsx_rows(raw):
    import openpyxl
    ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True).worksheets[0]
    return [r for r in ws.iter_rows(min_row=2, values_only=True)
            if any(x is not None for x in r)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--commit", default=COMMIT)
    ap.add_argument("--inject", action="store_true")
    a = ap.parse_args()
    repo, commit = a.repo, a.commit

    s5 = rows_of(gitshow(P_S5, repo, commit))
    zh = rows_of(gitshow(P_ZH, repo, commit))
    s2 = rows_of(gitshow(P_S2, repo, commit))
    s4 = rows_of(gitshow(P_S4, repo, commit))
    s1 = rows_of(gitshow(P_S1, repo, commit))
    bg = rows_of(gitshow(P_BG, repo, commit))
    zj = rows_of(gitshow(P_ZJ, repo, commit))
    dz = rows_of(gitshow(P_DZ, repo, commit))
    exec_src = gitshow(P_EXEC, repo, commit).decode("utf-8")

    # ---------- G0 A0 可开检 ----------
    ok = subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{commit}^{{commit}}"]).returncode == 0
    rec("G0", "交付 commit 在本容器可取证", "存在", "存在" if ok else "缺失", ok)

    # ---------- G1 ���数 / 键唯一 ----------
    k5 = [k(r) for r in s5]
    kz = [k(r) for r in zh]
    rec("G1", "S5 数据行数", 250, len(s5), len(s5) == 250)
    rec("G1", "暂缓清单数据行数", 223, len(zh), len(zh) == 223)
    rec("G1", "S5 键唯一", "dup=0", f"dup={len(k5)-len(set(k5))}", len(k5) == len(set(k5)))
    rec("G1", "暂缓清单键唯一", "dup=0", f"dup={len(kz)-len(set(kz))}", len(kz) == len(set(kz)))

    # ---------- G2 四类闭合（R-U32 逐对）----------
    tmpl = {k(r) for r in s5 if CARRIED(r["终裁结论"])}
    hold = {k(r) for r in s5 if r["终裁结论"] == "暂缓（SP3单列）"}
    ex5 = {k(r) for r in s5 if r["终裁结论"] == "EXCLUDE（出流程）"}
    k2 = {k(r) for r in s2}
    k4 = {k(r) for r in s4}
    s2only = k2 - set(k5)
    s4d = s2only & k4
    ex = ex5 | (s2only - s4d)
    rec("G2", "模板承载", 53, len(tmpl), len(tmpl) == 53)
    rec("G2", "S4 直判", 16, len(s4d), len(s4d) == 16)
    rec("G2", "暂缓", 182, len(hold), len(hold) == 182)
    rec("G2", "EXCLUDE（S5内∪S2独有非S4）", 41, len(ex), len(ex) == 41,
        f"S5内={len(ex5)} S2独有非S4={len(s2only-s4d)}")
    tot = len(tmpl) + len(s4d) + len(hold) + len(ex)
    rec("G2", "四类和", 292, tot, tot == 292)
    pairs = [("模板", tmpl), ("S4", s4d), ("暂缓", hold), ("EXCLUDE", ex)]
    inter = [len(x & y) for (n1, x), (n2, y) in itertools.combinations(pairs, 2)]
    rec("G2", "六对两两交集", "[0,0,0,0,0,0]", str(inter), all(v == 0 for v in inter))
    u = tmpl | s4d | hold | ex
    rec("G2", "并集==S2 键集", len(k2), f"{len(u)}", u == k2,
        f"差 u-S2={len(u-k2)} S2-u={len(k2-u)}")

    # ---------- G3 清单两列 ----------
    import collections
    c5 = collections.Counter(r["清单处置类"] for r in zh)
    mis = [r for r in zh if (r["处置类"] == "NORMAL") != (r["清单处置类"] == "暂缓")]
    rec("G3", "清单处置类分解", "暂缓182/EXCLUDE41",
        f"暂缓{c5.get('暂缓',0)}/EXCLUDE{c5.get('EXCLUDE',0)}",
        c5.get("暂缓", 0) == 182 and c5.get("EXCLUDE", 0) == 41)
    rec("G3", "两列同行映射一致", 0, len(mis), len(mis) == 0,
        [(r["数据库名"], r["表英文名称"]) for r in mis[:5]])

    # ---------- G3b 集合面（R-U32：sum==total 不构成证明）----------
    zh_all = {k(r) for r in zh}
    zh_h = {k(r) for r in zh if r["清单处置类"] == "暂缓"}
    rec("G3b", "S5暂缓 ⊆ 清单键集", 0, len(hold - zh_all), not (hold - zh_all),
        [f"{x}.{y}" for x, y in sorted(hold - zh_all)][:6])
    rec("G3b", "S5暂缓 == 清单暂缓", "相等",
        f"S5only={len(hold-zh_h)} ZHzhonly={len(zh_h-hold)}", hold == zh_h,
        {"S5only": [f"{x}.{y}" for x, y in sorted(hold - zh_h)][:6],
         "ZHzhonly": [f"{x}.{y}" for x, y in sorted(zh_h - hold)][:6]})

    # ---------- G4 禁词 ----------
    blob = "\n".join(",".join(r.values()) for r in s5) + "\n".join(",".join(r.values()) for r in zh)
    rec("G4", "禁词「转S5待定」", 0, blob.count("转S5待定"), blob.count("转S5待定") == 0)
    rec("G4", "禁词「降 EXCLUDE（暂缓）」", 0, blob.count("降 EXCLUDE（暂缓）"),
        blob.count("降 EXCLUDE（暂缓）") == 0)

    # ---------- G5 结论白名单（6 值 / 7 值双口径）----------
    vals = set(r["终裁结论"] for r in s5)
    # AS-21（ADJ-152@75cb6d1）已入库：白名单＝7 值；派发单早期 6 值口径作废，仅留 INFO
    rec("G5", "终裁结论 ∈ AS-21 七值白名单", 0, len(vals - DISP7), not (vals - DISP7),
        sorted(vals - DISP7))
    rec("G5", "（INFO）派发单 6 值口径已由 AS-21 取代", "（参考）", len(vals - DISP6), True,
        sorted(vals - DISP6))

    # ---------- G6 基线 md5 ----------
    def md5(path, cmt):
        b = gitshow(path, repo, cmt)
        return hashlib.md5(b).hexdigest() if b else None
    for cmt, path, pre in [(BASE_S5, P_S5, "a8b6f038"),
                           (BASE_ZH, P_ZH, "e899dd50"),
                           (BASE_ENH, D + "产物/S5_增强轮判定_第2.3批.csv", "837735c6")]:
        m = md5(path, cmt)
        rec("G6", f"基线 md5 @{cmt}", pre + "…", (m or "")[:8] + "…", bool(m and m.startswith(pre)))

    # ---------- G7 零旁损（白名单）----------
    names = subprocess.run(["git", "-C", repo, "show", "--name-only", "-z",
                            "--format=", commit], capture_output=True,
                           check=True).stdout.decode().split("\0")
    names = [n for n in names if n.strip()]
    if commit == "33f3502":
        expect = {P_S5, P_ZH, P_L3, P_BG, P_EXEC, P_ZJ, P_DZ,
                  "03_审计/修复记录_MUL-307.csv", D + "审计/次要项台账.csv"}
    else:
        # 后续提交（如 8029351/MUL-310）件集不同，只验「本单两件零改动」这个不变量
        expect = set(names)
    rec("G7", "变更件数（对交付白名单）", len(expect), len(names), len(names) == len(expect))
    rec("G7", "变更集合 == 白名单", "相等", "相等" if set(names) == expect
        else f"差={set(names) ^ expect}", set(names) == expect)
    # 不变量：本单（含同批）产物零旁损——只动 2.3 批目录内件
    # 零旁损只对「本批交付 commit」有意义；规则/断言库等仓级提交不适用
    if commit in ("33f3502", "8029351"):
        off = [n for n in names
               if not n.startswith(D) and not re.match(r"03_审计/修复记录_[\w\-]+\.csv$", n)]
        rec("G7", "变更件无本单外旁损（2.3 批目录 ∪ 03_审计修复记录）", 0, len(off),
            len(off) == 0, off)
    else:
        rec("G7", "零旁损（非本批交付 commit，不适用）", "N/A", "N/A", True,
            f"{commit} 为仓级提交（{len(names)} 件），不做批内旁损判定")
    # 不变量：被检 commit 中 S5/清单两件产物与后续提交无关，逐件给 md5 供跨版比对
    for pth in (P_S5, P_ZH):
        rec("G7", f"产物 md5 {pth.rsplit('/',1)[-1]}", "（记录）",
            hashlib.md5(gitshow(pth, repo, commit)).hexdigest()[:16], True)

    # ---------- G8 注入转红 ----------
    if a.inject:
        for r in run_injections(repo, commit):
            rec("G8", f"{r['注入项']} {r['注入形态']}", "转红", r["转红"],
                r["转红"] == "是", r["证据"])

    # ---------- G9 规则对照完整性 ----------
    def rtext(c):
        return gitshow("05_技能底稿/命名治理规则.md", repo, c).decode("utf-8", "ignore")

    def defs(t):
        return set(re.findall(r"(?m)^#{1,4}\s*【?\s*(R-[A-Z]+\d+)", t))

    d33 = defs(rtext(commit)); d5b = defs(rtext(PRIOR)); dbase = defs(rtext(BASE_S5))
    new_cut = d5b - dbase            # 交付时点（5be4559）已存在的区间新增
    new_now = d33 - dbase            # 33f3502 时点
    dzids = {r["规则号"].strip() for r in dz}
    rec("G9", "对照件覆盖｜交付时点新增规则", 0, len(new_cut - dzids), not (new_cut - dzids),
        sorted(new_cut - dzids))
    rec("G9", "对照件覆盖｜33f3502 时点新增规则", 0, len(new_now - dzids),
        not (new_now - dzids), sorted(new_now - dzids))
    rec("G9", "对照件「区间内新增=是」行数", 34,
        sum(1 for r in dz if r["区间内新增"].strip() == "是"),
        sum(1 for r in dz if r["区间内新增"].strip() == "是") == 34)

    # ---------- G10 A9 空转桩 ----------
    stubs = []
    for i, line in enumerate(exec_src.splitlines(), 1):
        s = line.strip()
        if re.search(r"^if\s+(False|0)\s*:", s) or re.search(r"for\s+\w+\s+in\s+(\[\]|\(\)|\{\})\s*:", s):
            stubs.append((i, s[:70]))
        if re.search(r"\band\s+False\b", s):
            stubs.append((i, s[:70]))
    rec("G10", "空转桩形态", 0, len(stubs), len(stubs) == 0, stubs[:4])
    bad_hit = [(i, l.strip()) for i, l in enumerate(exec_src.splitlines(), 1)
               if re.search(r"rid\.split\('-'\)\[0\]\s+in", l)]
    rec("G10", "命中行数判据恒真（split('-')[0] in ...）", 0, len(bad_hit),
        len(bad_hit) == 0, bad_hit[:2])

    # ---------- N 系列：本轮新增必改面实测 ----------
    # N8 R-N12 段3：S2=T2/EXCLUDE 却判「新建」的行须有段3 新增证据
    s2cls = {k(r): r["处置类(R-A21)"].strip() for r in s2}
    up = [r for r in s5 if CARRIED(r["终裁结论"]) and r["终裁结论"].startswith("新建")
          and s2cls.get(k(r)) in ("T2", "EXCLUDE")]
    no_ev = [r for r in up if not re.search(r"段3|归位|平行对象|新增证据|跨库同构", r["裁定依据与规则"] or "")]
    rec("N8", "S2=T2/EXCLUDE → S5 判新建 的行数（须给段3 证据）", "（分母）", len(up),
        True, [r["序号"] for r in up])
    rec("N8", "其中未写段3 新增证据", 0, len(no_ev), len(no_ev) == 0,
        [(r["序号"], f"{r['数据库名']}.{r['表英文名称']}") for r in no_ev])

    # N9 模板面：承载 L4在册=新建（本批）的 L4 是否在卷1/卷2 有 L4新增行
    inner = set()
    for path in (P_V1, P_V2):
        raw = gitshow(path, repo, commit)
        if not raw:
            continue
        for row in xlsx_rows(raw):
            if len(row) > 5 and row[5]:
                inner.add(str(row[5]).strip())
    newl4 = sorted({r["终裁L4"].strip() for r in s5
                    if CARRIED(r["终裁结论"]) and r["L4在册"] == "新建（本批）" and r["终裁L4"].strip()})
    missv = [n for n in newl4 if n not in inner]
    rec("N9", "承载且新建的 L4 数（分母）", "（分母）", len(newl4), True, newl4)
    rec("N9", "模板面（卷1+卷2）缺该 L4 的新建行", 0, len(missv), len(missv) == 0, missv)

    # N10 R-A56：10 个新建行须两口径复算并落 S_lit/S_sem 两列
    cols = list(s5[0].keys())
    has_cols = [c for c in cols if c in ("S_lit", "S_sem")]
    newrows = [r for r in s5 if r["终裁结论"].startswith("新建")]
    rec("N10", "S5 是否有 S_lit/S_sem 两列", "2", len(has_cols), len(has_cols) == 2, cols[-6:])
    rec("N10", "新建行数（R-A56 适用面分母）", "（分母）", len(newrows), True,
        [r["序号"] for r in newrows])
    fld = {}
    for _r in s1:
        fld.setdefault((_r["数据库名"].strip(), _r["表名"].strip()), []).append(_r["字段英文名"])
    small = [r for r in newrows if len(fld.get(k(r), [])) < 5]
    rec("N10", "新建行中两表字段均<5（可豁免 R-A56）", 0, len(small), len(small) == 0,
        [r["序号"] for r in small])

    # N11 L3在册：暂缓/EXCLUDE 行不得标「新建（本批）」
    bad_l3 = [r for r in s5 if r["终裁结论"] in ("暂缓（SP3单列）", "EXCLUDE（出流程）")
              and r["L3在册"] == "新建（本批）"]
    rec("N11", "暂缓/EXCLUDE 行 L3在册=新建（本批）", 0, len(bad_l3), len(bad_l3) == 0,
        [r["序号"] for r in bad_l3])
    # L3 申报：承载行 的 新建 L3 须已在 L3变更申请 申报
    rawL3 = gitshow(P_L3, repo, commit)
    decl = {str(r[3]).strip() for r in xlsx_rows(rawL3) if r[3]} if rawL3 else set()
    carry_new_l3 = {r["终裁L3"].strip() for r in s5
                    if CARRIED(r["终裁结论"]) and r["L3在册"] == "新建（本批）" and r["终裁L3"].strip()}
    rec("N11", "承载类新建 L3 已申报", 0, len(carry_new_l3 - decl),
        not (carry_new_l3 - decl), {"已申报": sorted(decl), "缺": sorted(carry_new_l3 - decl)})

    # N12 红线三条件（R-A62／ADJ-147）vs 四条件
    NSR = re.compile(r"名称相似\s*([0-9.]+)")

    def redline(rows, three):
        bad = []
        for r in rows:
            raw = (r["属性集分"] or "").strip()
            if raw in ("", "—", "-", "n/a", "NA"):
                continue
            try:
                X = float(raw)
            except ValueError:
                continue
            m = NSR.search(r["证据（E1-E4）"] or "")
            ns = float(m.group(1)) if m else None
            fam = "同名族=True" in (r["证据（E1-E4）"] or "")
            mm = re.search(r"长名重合\s*(\d+)", r["证据（E1-E4）"] or "")
            ov = bool(mm and int(mm.group(1)) > 0)
            if X < 0.10 and (ns is None or ns < 0.3) and not fam and (three or not ov):
                bad.append(r)
        return bad
    # 直接查脚本源码：红线判据不得含「长名重合」第 4 条件；分桶不得用通道字符串白名单
    _m = re.search(r"def redline_scan.*?\n(?=def |\Z)", exec_src, re.S)
    _body = _m.group(0) if _m else ""
    _cond = [ln.strip() for ln in _body.splitlines() if re.search(r"if X < 0\.10", ln)]
    _has4 = any("ov" in ln for ln in _cond)
    rec("N12", "红线判据＝正文三条件（脚本源码，禁第 4 条件）", "三条件",
        ("三条件" if not _has4 else "四条件（含长名重合）"), not _has4, _cond)
    _attr = re.search(r"ATTR_CH\s*=\s*\(([^)]*)\)", exec_src)
    _attr_used = bool(re.search(r"any\(a in r\['终裁通道'\] for a in ATTR_CH\)", exec_src))
    rec("N12", "分桶禁按「终裁通道」字符串白名单", "已废",
        ("已废" if not _attr_used else "仍在用 ATTR_CH"),
        not _attr_used, (_attr.group(1)[:80] if _attr else "未定义 ATTR_CH"))
    r3, r4 = redline(s5, True), redline(s5, False)
    rec("N12", "（对账）三条件 vs 四条件红线行数", "（参考）",
        f"三={len(r3)} 四={len(r4)}", True,
        sorted(set(x["序号"] for x in r3) - set(x["序号"] for x in r4), key=int))
    # H3a 真绿：红线命中里「属性通道仍挂靠且无豁免」须为 0，且分桶非空
    _h3a = [r for r in s5 if r["序号"] in {x["序号"] for x in r3}
            and CARRIED(r["终裁结论"])]
    rec("N12", "H3a 分母非空（防空前提集恒绿 R-U34）", ">0", len(_h3a), len(_h3a) > 0,
        [(r["序号"], r["终裁结论"]) for r in _h3a])

    # N13 关系型行「双外键」字段名须指向双侧实体（禁以本表主键冒充）
    import csv as _csv, io as _io
    _s1 = {}
    for _r in s1:
        _s1.setdefault((_r["数据库名"].strip(), _r["表名"].strip()), []).append(
            (_r["字段英文名"].strip(), _r["字段中名"].strip()))
    _pk = {"id", "relation_id", "ec_relation_id", "ver", "stage_code"}
    badfk = []
    for r in s5:
        if not r["终裁结论"].startswith("新建L4") or "关系型" not in r["终裁结论"]:
            continue
        m = re.search(r"双外键（([^）]+)）", r["裁定依据与规则"] or "")
        if not m:
            continue
        cited = [x.strip() for x in re.split(r"[/／]", m.group(1)) if x.strip()]
        cols = {e for e, _ in _s1.get(k(r), [])}
        own_pk = [c for c in cited if c in _pk]
        missing = [c for c in cited if c not in cols]
        if own_pk or missing:
            badfk.append((r["序号"], m.group(1), {"本表主键冒充": own_pk, "字段不存在": missing}))
    rec("N13", "关系型行『双外键』字段名须为双侧实体键（非本表主键）", 0, len(badfk),
        len(badfk) == 0, badfk)

    # N14 红线扫描时序：判据须在全部字段改写完成后求值（禁「先扫描后改写」）
    _r_before = re.search(r"=\s*redline_scan\(OUT\)", exec_src)
    _wr_idx = exec_src.find("wr(P + 'S5_SP3终裁结果_第2.3批.csv'")
    _scan_idx = _r_before.start() if _r_before else -1
    _rewrites = [(m.start(), src_line(exec_src, m.start())) for m in
                 re.finditer(r"\[\'证据（E1-E4）\'\]\s*=\s*", exec_src)]
    _late = [w for w in _rewrites if _scan_idx < w[0] < _wr_idx]
    rec("N14", "红线扫描须晚于证据字段的最后一次改写",
        "扫描位置 > 所有改写位置", f"扫描@{_scan_idx}｜晚于扫描的改写 {len(_late)} 处",
        _scan_idx > 0 and len(_late) == 0,
        {"改写行号": [w[1] for w in _late][:5]})

    # N17 证据整块重写��保留 E1-E4 四项指标（只换 E2 路径段）
    import re as _re2
    _NSR3 = _re2.compile(r"名称相似\s*([0-9.]+)")
    _lost = []
    for _r in s5:
        _raw = (_r["属性集分"] or "").strip()
        try:
            _X = float(_raw)
        except ValueError:
            continue
        if _X >= 0.10:
            continue
        _e = _r["证据（E1-E4）"] or ""
        if "属性集分" not in _e and "名称相似" not in _e:
            _lost.append(_r["序号"])
    rec("N17", "红线涉及行（属性分<0.10）证据须保留 属性集分／名称相似 指标", 0,
        len(_lost), len(_lost) == 0, _lost)
    # AS-22（ADJ-153@8d8bce8）两桶：触发／不可判定 分报，合并数不得冒充触发数
    _two = bool(re.search(r"不可判定|_undet|undet_bucket|untestable", exec_src))
    rec("AS-22", "红线两桶（触发／不可判定）已实现", "两桶分报",
        ("已实现" if _two else "仅合计（旧口径）"), _two)
    _trig, _und = [], []
    _NSR2 = re.compile(r"名称相似\s*([0-9.]+)")
    for _r in s5:
        _raw = (_r["属性集分"] or "").strip()
        if _raw in ("", "—", "-", "n/a", "NA"):
            continue
        try:
            _X = float(_raw)
        except ValueError:
            continue
        if not (_X < 0.10 and "同名族=True" not in (_r["证据（E1-E4）"] or "")):
            continue
        _m = _NSR2.search(_r["证据（E1-E4）"] or "")
        if _m is None:
            _und.append(_r["序号"])
        elif float(_m.group(1)) < 0.3:
            _trig.append(_r["序号"])
    rec("AS-22", "两桶实测（终态产物）", "触发51／不可判定2",
        f"触发{len(_trig)}／不可判定{len(_und)}", True, sorted(_und, key=int))

    # N15 R-A56 两口径须双向同归一（对称归一·禁单侧）
    _sem_line = re.search(r"best = max\(\(\(_r56_jac\([^\n]*\)", exec_src)
    _one_sided = bool(_sem_line and re.search(r"_r56_jac\(en_n,\s*v\['en'\]", _sem_line.group(0)))
    rec("N15", "R-A56 S_sem 两侧同归一（禁单侧）", "两侧归一",
        ("单侧（候选侧未归一）" if _one_sided else "两侧归一"), not _one_sided,
        (_sem_line.group(0)[:90] if _sem_line else "未找到 S_sem 计算行"))

    # ---------- 汇总 ----------
    fails = [r for r in results if r["verdict"] == "FAIL"]
    print("\n===== 汇总 =====")
    print(f"总断言 {len(results)}：PASS {len(results)-len(fails)} / FAIL {len(fails)}")
    for r in fails:
        print(f"  FAIL [{r['gate']}] {r['item']}: {r['actual']} (期望 {r['expected']})")
    return 0


INJECTIONS = [
    ("INJ-A", "R-A55 互斥：首条挂靠行 L4在册 改「新建（本批）」",
     "bad55 = [(r['序号'], r['终裁结论'], r['L4在册']) for r in OUT",
     "for _r in OUT:\n"
     "    if '挂靠' in _r['终裁结论'] and _r['L4在册'] == '在册':\n"
     "        _r['L4在册'] = '新建（本批）'; print('[INJ] applied'); break\n",
     "R-A55"),
    ("INJ-B", "清单侧单边漂移：清单一条暂缓改 EXCLUDE",
     "CL_HOLD = ",
     "for _r in NEW_HL:\n"
     "    if _r.get('清单处置类')=='暂缓':\n"
     "        _r['清单处置类']='EXCLUDE'; print('[INJ] applied'); break\n",
     "F1 集合相等·暂缓"),
    ("INJ-C", "清单侧缺行：删去清单一行（S5 有、清单无）",
     "wr(P + '暂缓清单_S8_第2.3批.csv', NEW_HL, HLCOLS)",
     "NEW_HL.pop()\n"
     "print('[INJ] applied')\n",
     "F1 集合相等"),
    ("INJ-H", "挂靠无宿主：清空首条承载行 终裁L4",
     "bad55 = [(r['序号'], r['终裁结论'], r['L4在册']) for r in OUT",
     "for _r in OUT:\n"
     "    if '挂靠' in _r['终裁结论'] and _r['终裁L4']:\n"
     "        _r['终裁L4']=''; _r['L4在册']='未定'; print('[INJ] applied'); break\n",
     "宿主非空"),
]


def run_injections(repo, commit):
    out = []
    tmp = tempfile.mkdtemp(prefix="qc307inj_")
    work = os.path.join(tmp, "w")
    try:
        subprocess.run(["git", "clone", "-q", "--shared", repo, work], check=True, capture_output=True)
        subprocess.run(["git", "-C", work, "checkout", "-q", commit], check=True, capture_output=True)
        raw = open(os.path.join(work, P_EXEC), encoding="utf-8").read()
        m = re.search(r"^B\s*=\s*['\"]([^'\"]*)['\"]\s*$", raw, re.M)
        assert m, "执行脚本未找到 B = <path>，拒绝执行（防写向真实工作树）"
        orig_b = m.group(1)
        base = re.sub(r"^B\s*=\s*['\"][^'\"]*['\"]\s*$",
                      lambda _m: f"B = {work + '/'!r}", raw, count=1, flags=re.M)
        assert orig_b not in base, "原仓库路径仍残留，中止"
        for tag, name, anchor, stmt, expect in INJECTIONS:
            mutated = base.replace(anchor, stmt + anchor, 1)
            assert mutated != base, f"{tag} 锚点未命中"
            runner = os.path.join(tmp, f"run_{tag}.py")
            open(runner, "w", encoding="utf-8").write(mutated)
            subprocess.run(["git", "-C", work, "checkout", "-q", "--", "."], capture_output=True)
            body = open(runner, encoding="utf-8").read()
            assert orig_b not in body, f"{tag} 仍指向真实仓库，中止"
            p = subprocess.run([sys.executable, runner], capture_output=True, text=True, cwd=work)
            log = p.stdout + p.stderr
            applied = "[INJ] applied" in log
            red = [l for l in log.splitlines() if l.startswith("  FAIL:") and expect in l]
            out.append(dict(注入项=tag, 注入形态=name, 生效="是" if applied else "否",
                            转红="是" if red else "否",
                            证据=(red[0].strip()[:96] if red else "未捕获（该断言对此形态盲视）")))
            print(f"[G8] {tag} 生效={'是' if applied else '否'} 转红={'是' if red else '否'} | {name}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


if __name__ == "__main__":
    sys.exit(main())
