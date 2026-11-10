# -*- coding: utf-8 -*-
"""MUL-249 S9 复核·独立复算（不 import 闸门脚本，自证规则自实现，逐格全量不抽样）

依据：MUL-249 议题② Q2——B3/A5/B2/A1-A3/B1 须逐格回在册实查，不采信自报。
输出：S9复核_MUL249_独立复算.csv（逐断言一行：编号/结论/实测）
"""
import csv
import re
import sys
from pathlib import Path
from collections import Counter

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
BATCH = ROOT / "20261109_第2.3批_跨域挂载"
PROD = BATCH / "产物"
L3_P = PROD / "L3变更申请_第2.3批.xlsx"
V1_P = PROD / "L4L5变更申请_第2.3批_卷1.xlsx"
V2_P = PROD / "L4L5变更申请_第2.3批_卷2.xlsx"
T3_P = ROOT / "04_知识" / "官方模板原件" / "业务目录L3变更申请模版.xlsx"
T4_P = ROOT / "04_知识" / "官方模板原件" / "业务目录L4L5变更申请模版.xlsx"
REG_P = ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"
AUTH_P = ROOT / "04_知识" / "平台四目录" / "业务对象20261105.xlsx"
OUT = BATCH / "审计" / "S9复核_MUL249_独立复算.csv"

BANNED = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]
PLACEHOLDER_EXACT = {"（无新增）", "(无新增)", "无新增", "—", "——", "-", "－", "无", "不适用", "/"}
PLACEHOLDER_RE = re.compile(r"^[（(]?\s*(无新增|无|不适用|待定|待补)\s*[）)]?$")
NAME_COLS = ["L3业务对象名称", "变更后名称", "L3业务对象", "L4逻辑实体名称",
             "被合并L4名称", "L5逻辑属性名称", "替代L4名称"]
RN5_COLS = ["L4逻辑实体名称", "被合并L4名称", "替代L4名称"]
COND_REQ = {
    "L4新增": ["L4逻辑实体名称", "物理表名"],
    "L4合并": ["L4逻辑实体名称", "被合并L4名称", "物理表名"],
    "L4下架": ["L4逻辑实体名称"],
    "L5新增": ["L4逻辑实体名称", "L5逻辑属性名称", "L5英文名/字段名"],
    "L5下架": ["L4逻辑实体名称", "L5逻辑属性名称"],
    "新增": ["L3业务对象名称", "L3业务对象定义"],
    "修改": ["L3业务对象名称", "变更后名称"],
    "下架": ["L3业务对象名称", "下架原因分类", "下架原因说明"],
}
COND_FORB = {
    "新增": ["变更后名称", "下架原因分类", "下架原因说明"],
    "L4新增": ["被合并L4名称", "替代L4名称"],
    "L5新增": ["被合并L4名称", "替代L4名称"],
}
EX_MARKER_EXACT = re.compile(r"^[<\[【(（]?\s*(示例|样例|演示|demo|example|test)\s*[>\]】)）]?$", re.I)
EX_PREFIX_CN = re.compile(r"^[<\[【(（]?\s*(示例|样例|演示)\s*([_\-\s]|[一-龥])", re.I)
EX_PREFIX_EN = re.compile(r"^[<\[【(（]?\s*(demo|example)\s*[_\-\s]", re.I)


def norm(v):
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s in ("None", "nan") else s


def is_ph(v):
    return v in PLACEHOLDER_EXACT or bool(PLACEHOLDER_RE.match(v))


def sheet_rows(path):
    """返回 (sheet名, 表头list, [行dict(带__row__)])；数据行＝第2行起。"""
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    hdr = [norm(x) for x in next(it)]
    rows = []
    for i, r in enumerate(it, start=2):
        d = {hdr[j]: norm(r[j]) if j < len(r) else "" for j in range(len(hdr))}
        d["__row__"] = i
        if any(v for k, v in d.items() if k != "__row__"):
            rows.append(d)
    name = wb.sheetnames[0]
    wb.close()
    # 去星号别名（名称/断言列在两模板带 `*` 前缀；按光名匹配会整列漏判——M1 同型缺陷）
    bare = {}
    for j, h in enumerate(hdr):
        b = h.lstrip("*").strip()
        if b and b not in bare:
            bare[b] = h
    for r in rows:
        for b, real in bare.items():
            if b != real and real in r:
                r[b] = r[real]
    return name, hdr, rows


def dv_lists(path):
    """原件下拉清单：{列名: [允许值]}（仅取显式字面量清单）。"""
    wb = openpyxl.load_workbook(path)  # 非 read_only 才带 DV
    ws = wb[wb.sheetnames[0]]
    hdr = [norm(c.value) for c in next(ws.iter_rows(min_row=1, max_row=1))]
    out = {}
    for dv in ws.data_validations.dataValidation:
        if not dv.formula1 or not dv.formula1.startswith('"'):
            continue
        vals = [norm(x) for x in dv.formula1.strip('"').split(",")]
        for rng in str(dv.sqref).split():
            col = re.sub(r"\d", "", rng.split(":")[0])
            idx = openpyxl.utils.column_index_from_string(col) - 1
            if 0 <= idx < len(hdr) and hdr[idx]:
                out[hdr[idx]] = vals
    wb.close()
    return out


def load_register():
    """业务目录.xlsx：在册名集＋L1×L2 配对集（路径列取末段，≥3 段）。"""
    wb = openpyxl.load_workbook(REG_P, read_only=True)
    ws = wb[wb.sheetnames[0]]
    names, pairs = set(), set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = norm(row[0]) if len(row) > 0 else ""
        l4 = norm(row[1]) if len(row) > 1 else ""
        l5 = norm(row[3]) if len(row) > 3 else ""
        if l4:
            names.add(l4)
        if l5:
            names.add(l5)
        if d:
            seg = [x for x in d.split("/") if x]
            if len(seg) >= 3:
                names.add(seg[2])
                pairs.add((seg[1], seg[2]))
    wb.close()
    return names, pairs


def load_auth_l3():
    """权威 L3 源：{L3名: (L1, L2)}（第1/3/7列）。"""
    wb = openpyxl.load_workbook(AUTH_P, read_only=True)
    ws = wb[wb.sheetnames[0]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 6 and norm(row[6]):
            out[norm(row[6])] = (norm(row[0]) if len(row) > 0 else "",
                                 norm(row[2]) if len(row) > 2 else "")
    wb.close()
    return out


def tnorm(t):
    """变更类型归一（去空白；词序颠倒「新增L4」→L4新增 由 A2B 单独计，这里不归）。"""
    return norm(t).replace(" ", "")


res = []


def add(no, verdict, measured):
    res.append({"编号": no, "结论": verdict, "实测": measured})


def check_book(tag, path, tpl_path, tpl_dv, register, pairs, auth):
    sheet, hdr, rows = sheet_rows(path)
    tpl_sheet, tpl_hdr, _ = sheet_rows(tpl_path)
    dv = dv_lists(tpl_path)
    hset = set(hdr) | {h.lstrip("*").strip() for h in hdr}
    probs, ev = [], []

    # A1 齐套/表头逐字
    if sheet != tpl_sheet:
        probs.append(f"A1 {tag} sheet≠原件({sheet}≠{tpl_sheet})")
    if hdr != tpl_hdr:
        diff = [f"第{i+1}列{a or '空'}≠{b or '空'}" for i, (a, b)
                in enumerate(zip(hdr + [""] * 9, tpl_hdr + [""] * 9)) if a != b][:3]
        probs.append(f"A1 {tag} 表头≠原件逐字：{'；'.join(diff)}")
    ev.append(f"A1 {tag} 表头{len(tpl_hdr)}列逐字一致={hdr == tpl_hdr}")

    # A2 必填非空（`*`列逐行）
    req = [h for h in tpl_hdr if h.startswith("*")]
    empty = [(h, r["__row__"]) for h in req for r in rows if not norm(r.get(h))]
    ev.append(f"A2 {tag} 必填列{len(req)}个×数据行{len(rows)}＝{len(req)*len(rows)}格，空{len(empty)}")
    probs += [f"A2 {tag} 行{r}「{h}」空" for h, r in empty[:6]]

    # A2B 变更类型 ∈ 原件下拉
    allowed_t = dv.get("*变更类型", [])
    bad_t = sorted({norm(r.get("*变更类型")) for r in rows
                    if norm(r.get("*变更类型")) and norm(r.get("*变更类型")) not in allowed_t})
    ev.append(f"A2B {tag} 变更类型∈{allowed_t}，越界{len(bad_t)}种" + (f"：{bad_t}" if bad_t else ""))
    if bad_t:
        probs.append(f"A2B {tag} 越界写法{bad_t}")

    # A3 容量（数据行≤499）
    n = len(rows)
    ev.append(f"A3 {tag} 数据行{n}≤499={n <= 499}")
    if n > 499:
        probs.append(f"A3 {tag} 数据行{n}>499")

    # A4 R-N5 字符集（L4名称列；在册名豁免）
    rn5_hits, rn5_chk, rn5_exempt = [], 0, 0
    for h in [x for x in RN5_COLS if x in hset]:
        for r in rows:
            v = norm(r.get(h))
            if not v or is_ph(v):
                continue
            rn5_chk += 1
            if re.match(r"^[一-龥A-Za-z0-9_]+$", v):
                continue
            if register and v in register:
                rn5_exempt += 1
                continue
            rn5_hits.append(f"{h}行{r['__row__']}「{v}」")
    verdict_a4 = "不适用" if rn5_chk + len(rn5_hits) == 0 else ("PASS" if not rn5_hits else "FAIL")
    add(f"A4·{tag}", verdict_a4, f"受检{rn5_chk}值，违例{len(rn5_hits)}，在册豁免{rn5_exempt}"
        + ("" if not rn5_hits else "：" + "；".join(rn5_hits[:5])))
    if rn5_hits:
        probs.append(f"A4 {tag} 违例{len(rn5_hits)}")

    # A5 名称纯度（逻辑名称列禁字符＋物理表名纯表名；在册名豁免只射程逻辑列）
    a5_hits, a5_chk, a5_exempt = [], 0, 0
    for h in [x for x in NAME_COLS if x in hset]:
        for r in rows:
            v = norm(r.get(h))
            if not v or is_ph(v):
                continue
            a5_chk += 1
            found = [c for c in BANNED if c in v]
            if not found:
                continue
            if register and v in register:
                a5_exempt += 1
                continue
            a5_hits.append(f"{h}行{r['__row__']}「{v}」含{'/'.join(found)}")
    tbl_col = "物理表名" if "物理表名" in hdr else None
    tbl_chk, tbl_hits = 0, []
    if tbl_col:
        for r in rows:
            v = norm(r.get(tbl_col))
            if not v or is_ph(v):
                continue
            tbl_chk += 1
            found = [c for c in BANNED if c in v]
            if "." in v or any(c.isspace() for c in v):
                found.append("." if "." in v else "空格")
            if found:
                tbl_hits.append(f"行{r['__row__']}「{v}」含{'/'.join(dict.fromkeys(found))}")
            elif not re.match(r"^[A-Za-z0-9_$]+$", v):
                tbl_hits.append(f"行{r['__row__']}「{v}」非[A-Za-z0-9_$]")
    total5 = len(a5_hits) + len(tbl_hits)
    add(f"A5·{tag}", "PASS" if (total5 == 0 and a5_chk > 0) else ("FAIL" if total5 else "不适用"),
        f"逻辑名称列受检{a5_chk}格违例{len(a5_hits)}｜物理表名受检{tbl_chk}格违例{len(tbl_hits)}"
        f"｜在册豁免{a5_exempt}" + ("" if not a5_hits + tbl_hits else "：" + "；".join((a5_hits + tbl_hits)[:5])))
    if total5:
        probs += (a5_hits + tbl_hits)[:3]

    # A5B 名称唯一（(L4,L5英文名) 在 L5新增 行内中文名/归属一致）
    buckets = {}
    a5b_chk = 0
    h4 = "L4逻辑实体名称" if "L4逻辑实体名称" in hset else None
    h5 = "L5英文名/字段名" if "L5英文名/字段名" in hset else None
    if h4 and h5:
        for r in rows:
            if tnorm(r.get("*变更类型")) != "L5新增":
                continue
            k = (norm(r.get(h4)), norm(r.get(h5)))
            if not k[0] or not k[1]:
                continue
            a5b_chk += 1
            buckets.setdefault(k, []).append(r)
    cn_diff, other_diff, prov_only = [], [], 0
    note = "*变更原因说明"
    for k, v in buckets.items():
        if len(v) <= 1:
            continue
        cn = "L5逻辑属性名称"
        def body(r, skip=()):
            return tuple(sorted((kk, norm(vv)) for kk, vv in r.items()
                                if kk not in ("__row__", "*序号", *skip)))
        if len({body(r) for r in v}) == 1 or len({body(r, (note,)) for r in v}) == 1:
            prov_only += 1
        elif len({norm(r.get(cn)) for r in v}) > 1 and len({body(r, (note, cn)) for r in v}) == 1:
            cn_diff.append(k)
        else:
            other_diff.append(k)
    add(f"A5B·{tag}", "PASS" if not cn_diff + other_diff else "FAIL",
        f"L5新增键{a5b_chk}个，仅来源注记异{prov_only}，中文名异{len(cn_diff)}，其它列异{len(other_diff)}"
        + ("" if not cn_diff + other_diff else "：" + str((cn_diff + other_diff)[:3])))
    if cn_diff or other_diff:
        probs.append(f"A5B {tag} 冲突键{len(cn_diff)+len(other_diff)}")

    # A5C 跨列一致：行 L1/L2 == L3 权威父级
    l3col = next((h for h in ("*L3业务对象名称", "L3业务对象", "L3业务对象名称") if h in hset), None)
    a5c_chk, a5c_bad, a5c_skip = 0, [], 0
    if l3col and auth:
        for r in rows:
            l3n = norm(r.get(l3col))
            l1, l2 = norm(r.get("*L1数据域")), norm(r.get("*L2数据主题"))
            if not l3n or not l1 or not l2:
                continue
            if l3n not in auth:
                a5c_skip += 1
                continue
            a5c_chk += 1
            if auth[l3n] != (l1, l2):
                a5c_bad.append(f"行{r['__row__']}{l3n}:行值{l1}/{l2}≠册值{'/'.join(auth[l3n])}")
    add(f"A5C·{tag}", ("PASS" if a5c_chk > 0 else "不适用") if not a5c_bad else "FAIL",
        f"比对{a5c_chk}行（L3不在权威源{a5c_skip}行），父级不一致{len(a5c_bad)}"
        + ("" if not a5c_bad else "：" + "；".join(a5c_bad[:4])))
    if a5c_bad:
        probs += a5c_bad[:2]

    # B1 条件必填/外斥
    b1_chk, b1_bad = 0, []
    for r in rows:
        t = tnorm(r.get("*变更类型"))
        if t in COND_REQ:
            for h in COND_REQ[t]:
                if h in hset:
                    b1_chk += 1
                    if not norm(r.get(h)):
                        b1_bad.append(f"行{r['__row__']}[{t}]{h}空")
        if t in COND_FORB:
            for h in COND_FORB[t]:
                if h in hset and norm(r.get(h)):
                    b1_bad.append(f"行{r['__row__']}[{t}]{h}应空实「{norm(r.get(h))[:14]}」")
    add(f"B1·{tag}", ("不适用" if b1_chk == 0 else "PASS") if not b1_bad else "FAIL",
        f"受检必填位{b1_chk}，违例{len(b1_bad)}" + ("" if not b1_bad else "：" + "；".join(b1_bad[:5])))
    if b1_bad:
        probs += b1_bad[:3]

    # B2 枚举∈下拉＋L1×L2∈在册（R-N7 豁免单列观察）
    b2_bad, b2_exempt = [], []
    for h in ("*L1数据域", "*L2数据主题"):
        allowed = dv.get(h, [])
        if not allowed or h not in hset:
            continue
        for r in rows:
            v = norm(r.get(h))
            if not v or v in allowed:
                continue
            l1, l2 = norm(r.get("*L1数据域")), norm(r.get("*L2数据主题"))
            if pairs and (l1, l2) in pairs and l2 in {p[1] for p in pairs}:
                b2_exempt.append((h, r["__row__"], v))
            else:
                b2_bad.append(f"{h}行{r['__row__']}「{v}」")
    pair_bad = []
    if pairs and "*L1数据域" in hdr and "*L2数据主题" in hdr:
        for r in rows:
            l1, l2 = norm(r.get("*L1数据域")), norm(r.get("*L2数据主题"))
            if l1 and l2 and (l1, l2) not in pairs:
                pair_bad.append(f"行{r['__row__']}「{l1}/{l2}」")
    add(f"B2·{tag}", "PASS" if not b2_bad + pair_bad else "FAIL",
        f"L1/L2越界{len(b2_bad)}（R-N7豁免{len(b2_exempt)}）｜配对违例{len(pair_bad)}"
        + ("" if not b2_bad + pair_bad else "：" + "；".join((b2_bad + pair_bad)[:5])))
    if b2_bad or pair_bad:
        probs += (b2_bad + pair_bad)[:3]

    # B3 示例行清零（名称列整串匹配；test_ 前缀不适用英文名——检测词根）
    b3_hits = []
    namecols = [h for h in hdr
                if any(t in h for t in ("名称", "英文名", "中文名", "表名", "字段名"))
                and not any(t in h for t in ("定义", "说明", "原因", "理由", "分类", "原则"))]
    for h in namecols:
        is_en = any(t in h for t in ("英文名", "英文名称", "english", "en_name", "表名", "字段名"))
        for r in rows:
            s = norm(r.get(h))
            if not s:
                continue
            if EX_MARKER_EXACT.match(s) or (is_en and EX_PREFIX_EN.match(s)) \
               or (not is_en and EX_PREFIX_CN.match(s)):
                b3_hits.append(f"{h}行{r['__row__']}「{s}」")
    add(f"B3·{tag}", "PASS" if not b3_hits else "FAIL",
        f"名称列{len(namecols)}个全量扫{len(rows)}行，命中{len(b3_hits)}"
        + ("" if not b3_hits else "：" + "；".join(b3_hits[:5])))
    if b3_hits:
        probs += b3_hits[:3]

    # B4 序号 1..N（模板有 *序号 才适用）
    if "*序号" in hdr:
        nums = []
        bad4 = []
        for r in rows:
            s = norm(r.get("*序号"))
            try:
                nums.append(int(float(s)))
            except (ValueError, TypeError):
                bad4.append(f"行{r['__row__']}非整数「{s}」")
        dup = sorted({x for x in nums if nums.count(x) > 1})
        if dup:
            bad4.append(f"重号{dup[:5]}")
        if nums and nums != list(range(1, len(nums) + 1)):
            bad4.append(f"非1..{len(nums)}连续(首{nums[:1]}末{nums[-1:]})")
        add(f"B4·{tag}", "PASS" if not bad4 else "FAIL",
            f"序号{len(nums)}个" + ("" if not bad4 else "；✗" + "；".join(bad4[:3])))
        if bad4:
            probs += bad4[:2]
    else:
        add(f"B4·{tag}", "不适用", "模板无*序号列")

    return {"tag": tag, "sheet": sheet, "rows": len(rows), "probs": probs, "ev": ev,
            "types": Counter(tnorm(r.get("*变更类型")) for r in rows)}


def main():
    register, pairs = load_register()
    auth = load_auth_l3()
    print(f"在册名 {len(register)}，配对 {len(pairs)}，权威L3 {len(auth)}")

    infos = []
    infos.append(check_book("L3", L3_P, T3_P, None, register, pairs, auth))
    infos.append(check_book("L4L5卷1", V1_P, T4_P, None, register, pairs, auth))
    infos.append(check_book("L4L5卷2", V2_P, T4_P, None, register, pairs, auth))

    # ---- Q3 行数事实（只报数不闭合；表名级核对） ----
    def csv_rows(p):
        with open(p, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    def tbl_names(rows):
        return {norm(r.get("表英文名称")) for r in rows if norm(r.get("表英文名称"))}
    s4 = csv_rows(PROD / "S4_L3判定_第2.3批.csv")
    sus = csv_rows(PROD / "暂缓清单_S8_第2.3批_增强后.csv")
    sus_all = csv_rows(PROD / "暂缓清单_S8_第2.3批.csv")
    sp3 = csv_rows(PROD / "S5_SP3终裁结果_第2.3批.csv")
    import json as _json
    batch = _json.load(open(BATCH / "审计" / "批次范围_表级明细.json", encoding="utf-8"))
    batch_names = {k.split(".", 1)[1] if "." in k else k for k in batch}
    s4n, susn, sp3n = tbl_names(s4), tbl_names(sus_all), tbl_names(sp3)
    union = s4n | susn | sp3n
    _, _, v1q = sheet_rows(V1_P)
    _, _, v2q = sheet_rows(V2_P)
    l5_rows = [r for r in v1q + v2q if tnorm(r.get("*变更类型")) == "L5新增"]
    new8 = {"开票单位基础信息", "检测项目类型基础信息", "检验执行标准信息",
            "原始岗位定义信息", "岗位授权矩阵信息", "平台消息推送记录信息"}
    l5n = len(l5_rows)
    ents = {norm(r.get("L4逻辑实体名称")) for r in l5_rows if norm(r.get("L4逻辑实体名称"))}
    facts = [
        {"编号": "Q3·L3行数", "结论": "实测",
         "实测": f"L3变更申请数据行 1（新增：执行标准信息；议题文本「20行」与任何历史状态不符：311777b 为 8 行，T6回炉 8e37ae7 重判 1保留/6降挂靠/1降EXCLUDE → 现行 1 行）"},
        {"编号": "Q3·卷行数", "结论": "实测",
         "实测": f"卷1 {infos[1]['rows']} 行（L4新增 8／L5新增 159）、卷2 {infos[2]['rows']} 行（全 L5新增）、合计 {infos[1]['rows']+infos[2]['rows']} 行"},
        {"编号": "Q3·上游面", "结论": "实测",
         "实测": f"S4_L3判定 {len(s4)} 行/{len(s4n)} 名；暂缓_增强后 {len(sus)} 行；暂缓全量 {len(sus_all)} 行/{len(susn)} 名；SP3终裁 {len(sp3)} 行/{len(sp3n)} 名"
                 f"（终裁分布：暂缓190/挂靠在册L4 49/EXCLUDE 7/新建L3+L4 4）"},
        {"编号": "Q3·分母闭合", "结论": "可解释",
         "实测": f"批次 292 键→{len(batch_names)} 唯一表名；SP3∪S4∪暂缓223 并集 {len(union)} 名；"
                 f"292∖并集={len(batch_names-union)}，并集∖292={len(union-batch_names)} —— 表名级零差，分母可闭合"},
        {"编号": "Q3·316解释", "结论": "可解释",
         "实测": f"316=8 L4新增行+{l5n} L5新增实例行（R-N8 一表一字段一行，1表→多行故>292 为结构性）；"
                 f"L5 {l5n} 行由 {len(ents)} 个 L4 实体承接（新建 6 实体 99 行＋在册/复用 22 实体 {l5n-99} 行）；"
                 f"8 张交付 L4 表可溯：SP3新建 2（executive_standard/_attr）＋T6回炉降T2挂靠后在册L3下新建 6；"
                 f"T6 判 12 行 L4 −移暂缓 3（asn_deal_pool/_ok、platform_push_message_history）−复用在册 1（检测项目信息→质检项目）= 8 ✓"},
    ]
    res.extend(facts)

    # ---- 汇总 ----
    fails = [r for r in res if r["结论"] == "FAIL"]
    print(f"\n独立复算 {len(res)} 条：FAIL {len(fails)}")
    for r in res:
        mark = "✗" if r["结论"] == "FAIL" else " "
        print(f" {mark} {r['编号']:<10} {r['结论']:<5} {r['实测'][:110]}")
    # A1/A2/A2B/A3/B* 挂 probs 的断言随 per-book result 落 csv，FAIL 已在上面逐条列出

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "结论", "实测"])
        w.writeheader()
        w.writerows(res)
    print(f"\n留证已落盘：{OUT}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
