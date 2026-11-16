#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assemble_v2.py —— V2.0对比叙事版 A6装配：六件上游 → spec_v2.json
纪律（V1四轮修复经验固化）：
  ① "_key"内嵌页键 + final循环逐页title断言（防装配错位）
  ② 文字一律从 text_layout_v2.json 原文索引提取，禁转录
  ③ Z3铁律：spec 不传 note（页脚零文字行）；closure 上结论条、口径/note 进备注列
  ④ page=逻辑页码（仅P2-P21）
  ⑤ P14 曲线 builder 无原生类型 → body_type=cards 承载旁挂双卡（曲线后处理自绘，见 61 报告）
"""
import json, sys
from pathlib import Path

BASE = Path("/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程")
TL = json.loads((BASE / "text_layout_v2.json").read_text(encoding="utf-8"))
P = {p["no"]: p for p in TL["pages"]}
ORDER = TL["physical_order"]
assert ORDER == ["P1","S0","P2","P3","P4","P5","P6","S1","P7","P8","P9","P10","P11","P12",
                 "P13","P14","P15","S2","P16","P17","P18","P19","P20","P21","P22"], "physical_order 与设计合同§一不符"

def blocks(no, zone_prefix=None, levels=None):
    out = []
    for b in P[no].get("blocks", []):
        if zone_prefix and not b["zone"].startswith(zone_prefix):
            continue
        if levels and b["level"] not in levels:
            continue
        out.append(b)
    return out

def texts(no, zone_prefix=None, levels=None):
    return [b["text"] for b in blocks(no, zone_prefix, levels)]

spec_pages = []

# ---------- P1 封面（母版p1） ----------
p = P["P1"]
agenda = texts("P1", "三段议程条")
sub_full = texts("P1", "副标+meta槽", levels=["subtitle"])[0]
segs = sub_full.split("｜")
spec_pages.append({
    "_key": "P1", "type": "cover",
    "title": texts("P1", "主标题槽", levels=["display_cover"])[0],
    "subtitle": segs[0],
    "meta": "\n".join(segs[1:]),
})

# ---------- S0/S1/S2 目录（母版p3复用，段高亮由后处理按 no 判定） ----------
def toc_page(no):
    items = []
    for b in blocks(no, "三段条目", levels=["toc_item"]):
        head, sep, body = b["text"].partition("｜")
        it = {"title": head}
        if sep and body:
            it["body"] = body
        items.append(it)
    assert len(items) == 3, f"{no} 目录条目数 {len(items)}"
    return {"_key": no, "type": "toc", "title": "目录", "items": items}

for n in ("S0", "S1", "S2"):
    spec_pages.append(toc_page(n))

# ---------- P2/P9/P17 cs_versus（对比转化族） ----------
def versus_page(no):
    p = P[no]
    def side(pref):
        labs = texts(no, pref, levels=["label"])
        bods = texts(no, pref, levels=["body"])
        return {"title": labs[0] if labs else pref, "items": bods}
    mid = texts(no, "中心菱形", levels=["label"])
    return {"_key": no, "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_versus",
            "data": {"bad": side("左"), "good": side("右"), "mid": mid[0] if mid else "VS"}}

for n in ("P2", "P9", "P17"):
    spec_pages.append(versus_page(n))

# ---------- P3 cs_timeline（死线夜7节点） ----------
def p3():
    p = P["P3"]
    steps = []
    for i in range(1, 8):
        ts = texts("P3", f"节点{i}·时间戳") or texts("P3", f"节点{i}·转折")
        ev = texts("P3", f"节点{i}·事件")
        steps.append({"title": ts[0] if ts else "", "body": ev[0] if ev else (ts[0] if ts else "")})
    assert len(steps) == 7
    return {"_key": "P3", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_timeline", "data": {"steps": steps}}

spec_pages.append(p3())

# ---------- P4/P7 cs_flow（镜像对） ----------
def p4():
    p = P["P4"]
    steps = []
    for i in range(1, 9):
        name = texts("P4", f"节点{i}·名")[0]
        who = texts("P4", f"节点{i}·靠人")[0]
        steps.append({"title": name, "body": who})
    return {"_key": "P4", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_flow", "data": {"steps": steps}}

def p7():
    p = P["P7"]
    steps = []
    for z in ("接活端", "工序·摸清底细", "工序·补上含义", "工序·判分类与归位",
              "工序·方案与表格", "工序·机器检查", "送检端"):
        pref = "下泳道·" + z
        t = texts("P7", pref, levels=["label", "label_sub"])
        steps.append({"title": t[0].split("\n")[0], "body": "\n".join(t[0].split("\n")[1:]) if "\n" in t[0] else ""})
    return {"_key": "P7", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_flow", "data": {"steps": steps}}

spec_pages.append(p4())
spec_pages.append(p7())

# ---------- P5/P8/P10/P15/P16/P18/P21 cards ----------
def p5():
    p = P["P5"]
    items = []
    for i in range(1, 7):
        head = texts("P5", f"格{i}·名头")[0]
        body = texts("P5", f"格{i}·现场")[0]
        items.append({"title": head, "body": body})
    return {"_key": "P5", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "numbered": False, "data": {"items": items}}

def p8():
    p = P["P8"]
    items = []
    for i in range(1, 7):
        pill = texts("P8", f"行{i}")[0] if texts("P8", f"行{i}·{['前台','指挥','工序专员','质检','修理工','机动'][i-1]}pill") else None
        pill = texts("P8", f"行{i}·{['前台','指挥','工序专员','质检','修理工','机动'][i-1]}pill")[0]
        duty = texts("P8", f"行{i}·职责条")[0]
        items.append({"title": pill.replace("\n", " · "), "body": duty})
    return {"_key": "P8", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 1, "numbered": False, "data": {"items": items}}

def p10():
    p = P["P10"]
    items = []
    for i in range(1, 4):
        name = texts("P10", f"通道{i}·名")[0]
        plain = texts("P10", f"通道{i}·白话")[0]
        items.append({"title": name, "body": plain})
    return {"_key": "P10", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 1, "numbered": False, "data": {"items": items}}

def p15():
    p = P["P15"]
    names = ["1", "2", "3", "4"]
    items = []
    for i, tag in zip(range(1, 5), ["开局", "快", "省", "稳"]):
        num = texts("P15", f"数字卡{i}·数字")[0]
        mean = texts("P15", f"数字卡{i}·含义")[0]
        items.append({"title": f"{num}｜{tag}", "body": mean})
    return {"_key": "P15", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 4, "numbered": False, "data": {"items": items}}

def p16():
    p = P["P16"]
    items = []
    for i in range(1, 4):
        gain = texts("P16", f"行{i}·获得感句")[0]
        old = texts("P16", f"行{i}·以前chip")[0]
        new = texts("P16", f"行{i}·现在chip")[0]
        items.append({"title": gain, "body": old + "\n" + new})
    return {"_key": "P16", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 1, "numbered": False, "data": {"items": items}}

def p18():
    p = P["P18"]
    items = []
    for i, name in ((1, "可控"), (2, "可查"), (3, "可算")):
        pill = texts("P18", f"行{i}·{name}pill")[0]
        mech = texts("P18", f"行{i}·机制")[0]
        ev = texts("P18", f"行{i}·证据")[0]
        items.append({"title": pill, "body": mech + "\n" + ev})
    return {"_key": "P18", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 1, "numbered": False, "data": {"items": items}}

def p21():
    p = P["P21"]
    items = []
    for i in range(1, 5):
        q = texts("P21", f"四问格{i}·问")[0]
        s = texts("P21", f"四问格{i}·打分")[0]
        items.append({"title": q, "body": s})
    claim = texts("P21", "主张条", levels=["display_claim"])[0]
    items.append({"title": "主张", "body": claim.replace("\n", "，")})
    return {"_key": "P21", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 2, "numbered": False, "data": {"items": items}}

for fn in (p5, p8, p10, p15, p16, p18, p21):
    spec_pages.append(fn())

# ---------- P6 cs_funnel ----------
def p6():
    p = P["P6"]
    stages = []
    for i in range(1, 4):
        head = texts("P6", f"硬伤{i}·名头")[0]
        plain = texts("P6", f"硬伤{i}·白话")[0]
        stages.append({"title": head, "value": plain})
    return {"_key": "P6", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_funnel", "data": {"stages": stages}}

spec_pages.append(p6())

# ---------- P11/P19/P20 cs_flow ----------
def p11():
    p = P["P11"]
    steps = [{"title": texts("P11", "起点块·名")[0], "body": texts("P11", "起点块·小注")[0]}]
    for i, name in ((1, "一"), (2, "二"), (3, "三"), (4, "四")):
        n = texts("P11", f"关卡{name}·名")[0]
        w = texts("P11", f"关卡{name}·白话")[0]
        steps.append({"title": n, "body": w})
    steps.append({"title": texts("P11", "终点块")[0], "body": "过关才可见"})
    return {"_key": "P11", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_flow", "data": {"steps": steps}}

def p19():
    p = P["P19"]
    steps = []
    for i in range(1, 8):
        n = texts("P19", f"七步·{i}名")[0]
        w = texts("P19", f"七步·{i}白话")[0]
        steps.append({"title": n, "body": w})
    return {"_key": "P19", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_flow", "data": {"steps": steps}}

def p20():
    p = P["P20"]
    steps = []
    for i, name in ((1, "备数段"), (2, "质量段"), (3, "资产段")):
        n = texts("P20", f"段{i}·{name}·名")[0]
        d = texts("P20", f"段{i}·{name}·职责")[0]
        steps.append({"title": n, "body": d})
    return {"_key": "P20", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_flow", "data": {"steps": steps}}

for fn in (p11, p19, p20):
    spec_pages.append(fn())

# ---------- P12 cs_timeline（升级时间线+登记卡） ----------
def p12():
    p = P["P12"]
    steps = []
    n1 = texts("P12", "时间线·节点1")
    steps.append({"title": n1[0] if n1 else "批次停摆发生", "body": ""})
    steps.append({"title": texts("P12", "时间线·节点2·名")[0], "body": texts("P12", "时间线·节点2·白话")[0]})
    steps.append({"title": texts("P12", "时间线·节点3·名")[0], "body": texts("P12", "时间线·节点3·白话")[0]})
    cards = [texts("P12", f"登记卡{i}")[0] for i in range(1, 5)]
    return {"_key": "P12", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cs_timeline",
            "data": {"steps": steps, "cards": cards}}

spec_pages.append(p12())

# ---------- P13 table（六行对照，核心页） ----------
def p13():
    p = P["P13"]
    headers = [texts("P13", "列头·毛病列")[0], texts("P13", "列头·治法列")[0], texts("P13", "列头·效果列")[0]]
    rows = []
    for i in range(1, 7):
        rows.append([texts("P13", f"行{i}·毛病")[0], texts("P13", f"行{i}·治法")[0], texts("P13", f"行{i}·效果")[0]])
    return {"_key": "P13", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "table", "data": {"headers": headers, "rows": rows}}

spec_pages.append(p13())

# ---------- P14 cards（旁挂双卡；曲线后处理自绘——builder无原生曲线，61报告声明） ----------
def p14():
    p = P["P14"]
    items = [
        {"title": texts("P14", "旁挂卡1·数字", levels=["display_num"])[0],
         "body": texts("P14", "旁挂卡1·小注")[0]},
        {"title": texts("P14", "旁挂卡2·数字", levels=["display_num"])[0],
         "body": texts("P14", "旁挂卡2·小注")[0]},
    ]
    return {"_key": "P14", "type": "content", "title": p["title"], "sub": p.get("subtitle", ""),
            "body_type": "cards", "cols": 1, "numbered": False, "data": {"items": items}}

spec_pages.append(p14())

# ---------- P22 结尾（母版p429） ----------
p = P["P22"]
spec_pages.append({
    "_key": "P22", "type": "end",
    "title": texts("P22", "落版主张槽", levels=["display"])[0],
    "sub": texts("P22", "署名槽", levels=["subtitle"])[0],
})

# ---------- 排序 + 逐页断言（V1教训①防错位） ----------
by_key = {pg["_key"]: pg for pg in spec_pages}
assert len(by_key) == 25, f"_key 唯一性: {len(by_key)} != 25"
missing = [n for n in ORDER if n not in by_key]
assert not missing, f"缺页 {missing}"
final = []
for no in ORDER:
    pg = dict(by_key[no])
    pg.pop("_key")
    expect = P[no]["title"]
    if pg["type"] == "toc":
        assert pg["title"] == "目录", no
    else:
        assert pg["title"] == expect, f"错位 {no}: {pg['title'][:20]} != {expect[:20]}"
    if pg["type"] == "content":
        pg["page"] = int(no[1:])
    final.append(pg)

assert len(final) == 25
(BASE / "spec_v2.json").write_text(
    json.dumps({"pages": final}, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec_v2.json 写出：", len(final), "页")
for i, pg in enumerate(final, 1):
    print(f"  {i:>2} {ORDER[i-1]:<3} {pg['type']:<8} {pg.get('body_type',''):<12} {pg.get('title','')[:36]}")
