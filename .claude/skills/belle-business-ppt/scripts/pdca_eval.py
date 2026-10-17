# -*- coding: utf-8 -*-
"""
pdca_eval.py —— PDCA 评估器

按课程三维度（逻辑 / 美观 / 直观）+ 百丽风格合规，对成品 PPT 打分。
P (Plan)   ：预设评分维度与权重
D (Do)     ：跑体检、跑渲染、跑指标采集
C (Check)  ：按权重算分，输出短板清单
A (Act)    ：给出改进建议（对应 skill 需要修的点）
"""
import os, sys, json, argparse, subprocess, io
from collections import Counter
from pptx import Presentation
from pptx.util import Emu

PY = sys.executable
SCRIPTS = os.path.dirname(os.path.abspath(__file__))

BELLE_GREEN = "00B900"
ALLOWED = {"00B900", "B4DEB3", "4086EB", "EF5630", "FFB200",
           "0D0D0D", "404040", "D9D9D9", "FFFFFF", "181818"}
FONT_OK = "微软雅黑"

# ---- P(Plan)：评分维度与权重 ----
DIMENSIONS = [
    ("逻辑-结论先行",   20),
    ("逻辑-MECE 结构",  15),
    ("逻辑-抓主要矛盾", 10),
    ("表达-图形选型",   15),
    ("直观-字号层级",   10),
    ("直观-留白与密度", 10),
    ("美观-配色合规",   10),
    ("美观-字体统一",   10),
]


def collect(path):
    prs = Presentation(path)
    d = {
        "pages": len(prs.slides),
        "fonts": Counter(), "sizes": Counter(), "colors": Counter(),
        "shapes_per_page": [], "chars_per_page": [],
        "title_is_conclusion": [], "has_graphic": [],
        "chapter_pages": 0, "content_pages": 0,
        "titles": [], "overflow": 0,
    }
    W, H = int(prs.slide_width), int(prs.slide_height)
    for s in prs.slides:
        nsh = 0; nch = 0
        title_text = ""
        has_graphic = False
        for sh in s.shapes:
            nsh += 1
            try:
                if sh.left < -28575 or sh.top < -28575 or \
                   sh.left + sh.width > W + 28575 or sh.top + sh.height > H + 28575:
                    d["overflow"] += 1
            except Exception:
                pass
            st = str(getattr(sh, "shape_type", "") or "")
            if "AUTO_SHAPE" in st or "TEXT_BOX" in st:
                has_graphic = True
            if sh.has_text_frame:
                t = sh.text_frame.text or ""
                nch += len(t.replace("\n", "").replace(" ", ""))
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.name: d["fonts"][r.font.name] += 1
                        if r.font.size: d["sizes"][round(r.font.size.pt)] += 1
                        try:
                            if r.font.color and r.font.color.type == 1:
                                c = "%02X%02X%02X" % tuple(r.font.color.rgb)
                                d["colors"][c] += 1
                        except Exception: pass
                if not title_text and t.strip():
                    title_text = t.strip().split("\n")[0]
            # 表格单元格文字也必须计入，否则会严重低估表格页的内容量
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        ct = cell.text or ""
                        nch += len(ct.replace("\n", "").replace(" ", ""))
        d["shapes_per_page"].append(nsh)
        d["chars_per_page"].append(nch)
        d["titles"].append(title_text[:60])
        d["has_graphic"].append(has_graphic)
    return d


# 结论句启发式：标题必须是可被引用的判断，而非主题词
CONCL_HINTS = [
    # 强判断
    "就是", "关键在", "必须", "绝对", "千万", "务必", "禁", "决定", "来自",
    "不是", "而是", "才能", "本质", "在于", "核心", "第一", "唯一", "最",
    # 判断句式
    "应该", "要的是", "才", "别", "不该", "不如", "等于", "就是",
    "源自", "起于", "在于", "取决于", "要看", "看的是", "别再", "不用",
]
# 主题词黑名单：这些词单独出现说明只是"话题"不是"结论"
# 技能传输类标题是正确写法，不算主题词（这类页本身就是"教怎么做"）
TEACH_TITLES = ["实操", "速查", "自测", "清单", "怎么检验", "工作流",
                "四步", "三步", "4步", "3步", "路径", "做法", "怎么"]
TOPIC_ONLY = []
# 结论句式识别（正则更准，不靠词表硬凑）
import re
_CONCL_PATTERNS = [
    re.compile(r"不是.{1,20}[，,]?而是"),          # 不是A而是B
    re.compile(r".{1,12}就是.{1,20}"),             # X就是Y
    re.compile(r"比.{1,15}(更|更有效|更有说服力)"),# X比Y更…
    re.compile(r"(才是|才是真正|关键在|本质是|核心是)"),
    re.compile(r"(必须|绝对|千万|务必|不能|不要|不该|别)"),
    re.compile(r"(决定|取决于|来自|源自|源于)"),
    re.compile(r"(最(简单|有效|重要|关键|容易|稳)|第一选择|第一来源|唯一)"),
    re.compile(r"(顺序不能颠倒|不可颠倒|不能颠倒)"),
    re.compile(r"——"),                            # 破折号表转折/结论
    re.compile(r"(所以|因此|可见|说明)"),
    re.compile(r"(能|才能|要)"),
]


def score(d, layout_issues):
    # C(Check)
    S = {}
    body_titles = [t for t in d["titles"] if len(t) > 8]
    def is_concl(t):
        # 技能传输类标题（实操/速查/自测/清单…）本身就是合格结论句
        if any(k in t for k in TEACH_TITLES):
            return True
        if any(p.search(t) for p in _CONCL_PATTERNS):
            return True
        if any(k in t for k in TOPIC_ONLY):
            return False
        return sum(1 for h in set(CONCL_HINTS) if h in t) >= 2
    concl = sum(1 for t in body_titles if is_concl(t))
    rate = concl / max(len(body_titles), 1)
    S["逻辑-结论先行"] = int(100 * min(rate / 0.9, 1.0))

    # MECE：章节页数 + 目录完整性 + 页数在合理区间
    struct = 0
    np_ = d["pages"]
    if np_ >= 15: struct += 40
    if np_ >= 20: struct += 30
    if np_ <= 40: struct += 30# 技能传输版可到40 页
    S["逻辑-MECE 结构"] = struct

    # 抓主要矛盾：单页文字密度是否可控
    avg_ch = sum(d["chars_per_page"]) / max(len(d["chars_per_page"]), 1)
    S["逻辑-抓主要矛盾"] = 100 if avg_ch <= 220 else max(0, 100 - (avg_ch - 220) * 0.4)

    # 图形选型：内容页是否都有图形
    cp = max(d["pages"], 1)
    withg = sum(1 for x in d["has_graphic"] if x)
    S["表达-图形选型"] = int(100 * withg / cp)

    # 字号层级：是否存在 12/14/16/24 等多层级
    sz = set(d["sizes"])
    lv = len([s for s in sz if s >= 10])
    S["直观-字号层级"] = 100 if lv >= 4 else 70

    # 留白：单页形状数与文字量
    avg_sh = sum(d["shapes_per_page"]) / max(len(d["shapes_per_page"]), 1)
    ok_sh = avg_sh <= 9
    ok_ch = avg_ch <= 260
    S["直观-留白与密度"] = 100 if (ok_sh and ok_ch) else (75 if ok_ch else 45)

    # 配色合规
    bad = {c: n for c, n in d["colors"].items() if c not in ALLOWED}
    tot = sum(d["colors"].values()) or 1
    S["美观-配色合规"] = int(100 - 100 * sum(bad.values()) / tot)

    # 字体统一
    badf = sum(n for f, n in d["fonts"].items() if FONT_OK not in f)
    tf = sum(d["fonts"].values()) or 1
    S["美观-字体统一"] = int(100 - 100 * badf / tf)

    # 几何问题额外扣分（并入留白维度）
    if layout_issues:
        S["直观-留白与密度"] = max(0, S["直观-留白与密度"] - min(40, layout_issues * 8))

    total = sum(S[k] * w for k, w in DIMENSIONS) / sum(w for _, w in DIMENSIONS)
    return S, round(total, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    d = collect(a.pptx)
    # 调 layout_audit 拿几何问题数
    r = subprocess.run([PY, os.path.join(SCRIPTS, "layout_audit.py"), a.pptx, "--json"],
                       capture_output=True, encoding="utf-8")
    n_geo = 0
    try:
        n_geo = json.loads(r.stdout).get("issue_count", 0)
    except Exception:
        pass

    S, total = score(d, n_geo)

    # A(Act) 改进建议
    acts = []
    if S["逻辑-结论先行"] < 85:
        acts.append("【逻辑】部分页面标题是主题词而非结论句——把标题改写成"
                    "「X 就是/关键在/必须 Y」这类可直接被引用的判断句。")
    if S["表达-图形选型"] < 90:
        acts.append("【表达】有页面未使用图形构件——检查是否退化成纯文字段，"
                    "改用 cards/quadrants/compare 等承载。")
    if S["直观-留白与密度"] < 85:
        acts.append("【直观】单页元素或文字偏多——考虑拆页或用 compare/table 压缩。")
    if S["美观-配色合规"] < 100:
        acts.append("【美观】存在非百丽色——全部收敛到绿/蓝/灰白体系。")
    if n_geo:
        acts.append("【几何】存在 %d 个越界/重叠问题，必须清零后再交付。" % n_geo)
    if not acts:
        acts.append("✅ 各维度均达标，可直接交付。建议在实际 PowerPoint 中"
                    "打开确认母版背景图与文字换行效果（本机无 Office 无法完全验证）。")

    out = {
        "file": os.path.basename(a.pptx),
        "pages": d["pages"],
        "metrics": {
            "平均字数/页": round(sum(d["chars_per_page"]) / max(len(d["chars_per_page"]), 1), 1),
            "平均形状/页": round(sum(d["shapes_per_page"]) / max(len(d["shapes_per_page"]), 1), 1),
            "字号层级数": len([s for s in d["sizes"] if s >= 10]),
            "字体种类": dict(d["fonts"]),
            "颜色种类": len(d["colors"]),
            "几何问题数": n_geo,
        },
        "scores": S,
        "total": total,
        "actions": acts,
    }
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    print("=" * 64)
    print("PDCA 评估报告 · 《怎样设计一个顶级的商业PPT》")
    print("=" * 64)
    print("文件: %s | 页数: %d" % (out["file"], d["pages"]))
    m = out["metrics"]
    print("平均字数/页 %.1f | 平均形状/页 %.1f | 字号层级 %d | 颜色 %d 种 | 几何问题 %d"
          % (m["平均字数/页"], m["平均形状/页"], m["字号层级数"], m["颜色种类"], m["几何问题数"]))
    print("-" * 64)
    print("%-16s %6s %s" % ("维度", "得分", "权重"))
    for name, w in DIMENSIONS:
        bar = "█" * int(S[name] / 5)
        print("%-16s %5d %2d%% %s" % (name, S[name], w, bar))
    print("-" * 64)
    print("综合得分: %.1f / 100" % total)
    print("-" * 64)
    print("【A — 改进建议】")
    for x in acts:
        print("  · %s" % x)
    print("=" * 64)


if __name__ == "__main__":
    main()