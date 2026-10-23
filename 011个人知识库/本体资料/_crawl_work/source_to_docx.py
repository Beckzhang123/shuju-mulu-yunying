#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本库已有 W3C source 快照 → 规范 Word（供 TR 页面 403 项使用）"""
import json, os, subprocess, sys, time

BASE = "/workspace/011个人知识库/本体资料"
WORK = os.path.join(BASE, "_crawl_work")

JOBS = [
    {"id": "08", "src": "02-本体基础设施/SKOS/Skos Reference (W3C) source.md",
     "fmt": "markdown", "title": "SKOS Simple Knowledge Organization System Reference",
     "out": "02-本体基础设施/SKOS/SKOS Reference_W3C规范网页存档.docx",
     "url": "https://www.w3.org/TR/skos-reference/",
     "name": "SKOS Reference", "type": "W3C规范", "cat": "02-本体基础设施", "sub": "SKOS",
     "note": "文章§三 SKOS Reference；TR页面本网络Cloudflare 403，采用本库 W3C 六项收集时保存的同内容 source 快照（服务端抓取版）全文转换"},
    {"id": "09", "src": "02-本体基础设施/PROV-O/Prov-O The PROV Ontology (W3C) source.html",
     "fmt": "html", "title": "PROV-O: The PROV Ontology",
     "out": "02-本体基础设施/PROV-O/PROV-O_W3C规范网页存档.docx",
     "url": "https://www.w3.org/TR/prov-o/",
     "name": "PROV-O", "type": "W3C规范", "cat": "02-本体基础设施", "sub": "PROV-O",
     "note": "文章§三 PROV-O；TR页面本网络Cloudflare 403，采用本库收集时保存的同内容 source 快照（GitHub REC 快照）全文转换"},
    {"id": "06", "src": "02-本体基础设施/OWL2/Owl 2 Primer (W3C) source.md",
     "fmt": "markdown", "title": "OWL 2 Web Ontology Language Primer (Second Edition)",
     "out": "02-本体基础设施/OWL2/OWL 2 文档集网页存档.docx",
     "url": "https://www.w3.org/TR/owl2-overview/",
     "name": "OWL 2 文档集", "type": "W3C规范", "cat": "02-本体基础设施", "sub": "OWL2",
     "note": "文章§三 OWL 2 Overview；TR页面本网络Cloudflare 403；Overview 为 OWL 2 文档集导航页，本库存档同文档集核心 Primer 全文（98页，内容覆盖 Overview 所引导的全部语言要点并更详尽）"},
]

def main():
    results = open(os.path.join(WORK, "results.jsonl"), "a", encoding="utf-8")
    for job in JOBS:
        src_path = os.path.join(BASE, job["src"])
        if not os.path.exists(src_path):
            print(f"[{job['id']}] 源缺失 {src_path}")
            continue
        wd = os.path.join(WORK, job["id"])
        os.makedirs(wd, exist_ok=True)
        media = os.path.join(wd, "media")
        os.makedirs(media, exist_ok=True)
        raw = open(src_path, encoding="utf-8").read()
        # 下载 md/html 中的远程图片并本地化
        import re as _re
        sys.path.insert(0, WORK)
        from crawler import fetch_image
        urls, idx, okc, failc = [], 0, 0, 0
        if job["fmt"] == "markdown":
            for m in _re.finditer(r'!\[[^\]]*\]\(([^)\s]+)[^)]*\)', raw):
                u = m.group(1)
                if u.startswith("http") and u not in urls:
                    urls.append(u)
        else:
            from bs4 import BeautifulSoup
            from urllib.parse import urljoin
            soup = BeautifulSoup(raw, "lxml")
            for b in soup.find_all("base"):
                b.decompose()  # 防止 base href 干扰本地 media 相对路径
            for img in soup.find_all("img"):
                u = img.get("src") or img.get("data-src")
                if u and not u.startswith("http"):
                    absu = urljoin(job["url"], u)
                    img["src"] = absu          # 重写为绝对路径
                    u = absu
                if u and u.startswith("http") and u not in urls:
                    urls.append(u)
            raw = str(soup)
        for u in urls:
            got = fetch_image(u, job["url"], media, idx)
            if got:
                raw = raw.replace(u, f"media/{got}")
                idx += 1; okc += 1
            else:
                raw = raw.replace(u, f"『图片下载失败：{u}』")
                failc += 1
        header = (f"---\ntitle: \"{job['name']}（W3C 规范网页存档）\"\n---\n\n"
                  f"# {job['name']}（{job['type']}网页存档）\n\n"
                  f"| 项目 | 内容 |\n|---|---|\n"
                  f"| 原文标题 | {job['title']} |\n"
                  f"| 来源 URL | {job['url']} |\n"
                  f"| 页面类型 | {job['type']} |\n"
                  f"| 所属分类 | {job['cat']} / {job['sub']} |\n"
                  f"| 文章简介 | {job['note']} |\n"
                  f"| 抓取时间 | {time.strftime('%Y-%m-%d %H:%M')} |\n"
                  f"| 抓取方式 | 本库存档 source 快照全文转换（图片 {okc} 张嵌入，{failc} 张失败） |\n\n---\n\n"
                  f"## 正文（全文照录）\n\n")
        out_md = os.path.join(wd, "doc.md")
        open(out_md, "w", encoding="utf-8").write(header + raw)
        docx_path = os.path.join(BASE, job["out"])
        cmd = ["pandoc", out_md, "-f", job["fmt"] + ("+raw_html" if job["fmt"] == "markdown" else ""),
               "-t", "docx", "--resource-path", wd, "-o", docx_path,
               "--reference-doc", os.path.join(WORK, "ref.docx")]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            print(f"[{job['id']}] pandoc FAIL {r.stderr[:200]}")
            continue
        if r.stderr.strip():
            print(f"  warn: {r.stderr.strip()[:150]}")
        from crawler import count_docx_media
        n = count_docx_media(docx_path)
        rec = {"id": job["id"], "name": job["name"], "url": job["url"], "status": "OK",
               "text_len": len(raw), "imgs": okc, "img_fail": failc, "imgs_docx": n,
               "docx": docx_path, "docx_size": os.path.getsize(docx_path),
               "method": "本地source快照转换"}
        results.write(json.dumps(rec, ensure_ascii=False) + "\n")
        results.flush()
        print(f"[{job['id']}] {job['name']} → OK ({len(raw)}字 图{okc}/{failc} docx内{n})")

if __name__ == "__main__":
    main()
