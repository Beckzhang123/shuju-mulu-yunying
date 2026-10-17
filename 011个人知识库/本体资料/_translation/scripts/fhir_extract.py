# -*- coding: utf-8 -*-
"""步骤5：FHIR U31 定界。
从 fhir-spec.zip（约 8.3 万文件，只按需解压单文件）抽取核心叙事页正文
→ work/U31/NN-<slug>.md，每文件一节，带 `===== [第 X 节] =====` 标记。
选材（index/overview/executive-summary/introduction/security/privacy/clinsummary 类）：
  index / summary(执行摘要) / overview / overview-dev / overview-clinical /
  overview-arch / overview-patient / security / secpriv-module(安全与隐私) / clinicalsummary-module
总量 ≤ 30000 词；超限则降级为 executive-summary + overview + introduction(dev) 三件。
"""
import os, sys, json, re, subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import BY_ID, WORK, STATE

ZIP = BY_ID["U31"]["pdf"]
WORD_BUDGET = 30000

# (zip member, 输出文件名, 中文节名)
PAGES = [
    ("fhir-spec/site/index.html",               "01-welcome.md",                  "欢迎页"),
    ("fhir-spec/site/summary.html",             "02-executive-summary.md",        "执行摘要"),
    ("fhir-spec/site/overview.html",            "03-overview.md",                 "总览"),
    ("fhir-spec/site/overview-dev.html",        "04-introduction-developer.md",   "开发者导论"),
    ("fhir-spec/site/overview-clinical.html",   "05-introduction-clinical.md",    "临床导论"),
    ("fhir-spec/site/overview-arch.html",       "06-introduction-architect.md",   "架构师导论"),
    ("fhir-spec/site/overview-patient.html",    "07-introduction-patient.md",     "患者导论"),
    ("fhir-spec/site/security.html",            "08-security.md",                 "安全"),
    ("fhir-spec/site/secpriv-module.html",      "09-security-privacy-module.md",  "安全与隐私模块"),
    ("fhir-spec/site/clinicalsummary-module.html", "10-clinical-summary-module.md", "临床摘要模块"),
]
FALLBACK = {"fhir-spec/site/summary.html", "fhir-spec/site/overview.html",
            "fhir-spec/site/overview-dev.html"}


def zip_read(member):
    r = subprocess.run(["unzip", "-p", ZIP, member], capture_output=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"unzip failed: {member}: {r.stderr.decode()[:120]}")
    return r.stdout


def cell_text(td):
    return " ".join(td.get_text(" ", strip=True).split()).replace("|", "\\|")


def emit_table(tbl, out):
    rows = []
    for tr in tbl.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False) or tr.find_all(["td", "th"])
        if cells:
            rows.append([cell_text(c) for c in cells])
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    out.append("| " + " | ".join(rows[0] + [""] * (ncol - len(rows[0]))) + " |")
    out.append("|" + "---|" * ncol)
    for r in rows[1:]:
        out.append("| " + " | ".join(r + [""] * (ncol - len(r))) + " |")
    out.append("")


def emit_list(ul, out, ordered=False):
    for i, li in enumerate(ul.find_all("li", recursive=False), 1):
        bullet = f"{i}. " if ordered else "- "
        out.append(bullet + " ".join(li.get_text(" ", strip=True).split()))
    out.append("")


def walk(el, out):
    from bs4 import BeautifulSoup, Tag
    for c in el.find_all(recursive=False):
        if not isinstance(c, Tag):
            continue
        name = c.name.lower()
        cls = c.get("class") or []
        if name in ("script", "style", "nav", "iframe", "form", "img", "hr"):
            continue
        if name == "p":
            if c.get("id") == "publish-box":       # 每页重复的版本横幅，略去
                continue
            t = " ".join(c.get_text(" ", strip=True).split())
            if t:
                out.append(t + "\n")
        elif name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            t = " ".join(c.get_text(" ", strip=True).split())
            if t:
                out.append("#" * int(name[1]) + " " + t + "\n")
        elif name == "pre":
            txt = c.get_text()
            if txt.strip():
                out.append("```\n" + txt.rstrip() + "\n```\n")
        elif name in ("ul", "ol"):
            emit_list(c, out, ordered=(name == "ol"))
        elif name == "table":
            emit_table(c, out)
        elif name == "blockquote":
            t = " ".join(c.get_text(" ", strip=True).split())
            if t:
                out.append("> " + t + "\n")
        elif name in ("div", "section", "article", "span", "figure"):
            walk(c, out)
        else:
            t = " ".join(c.get_text(" ", strip=True).split())
            if t:
                out.append(t + "\n")


def convert(html_bytes):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html_bytes, "lxml")
    main = soup.find("div", class_="col-12")
    if main is None:
        main = soup.body
    out = []
    walk(main, out)
    return "\n".join(out).strip()


def main():
    wd = os.path.join(WORK, "U31")
    os.makedirs(wd, exist_ok=True)
    results, total_words = [], 0
    doc_no = 0
    for member, fname, zh in PAGES:
        md = convert(zip_read(member))
        w = len(md.split())
        if total_words + w > WORD_BUDGET and member not in FALLBACK:
            print(f"SKIP (预算): {member} ({w} 词)")
            continue
        doc_no += 1
        path = os.path.join(wd, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"===== [第 {doc_no} 节] =====\n\n")
            f.write(f"> 原文：{member} ｜ 来源：hl7.org/fhir（FHIR R5 v5.0.0）｜ 节名：{zh}\n\n")
            f.write(md + "\n")
        total_words += w
        results.append({"file": fname, "section": zh, "member": member, "words": w})
        print(f"{fname}: {zh} ({w} 词) <- {member}")
    print(f"合计 {doc_no} 节，{total_words} 词（预算 {WORD_BUDGET}）")
    state = json.load(open(STATE, encoding="utf-8"))
    state["fhir"] = {"sections": results, "total_words": total_words,
                     "budget": WORD_BUDGET, "zip": ZIP}
    json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
