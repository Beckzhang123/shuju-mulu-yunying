#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""webReader 服务端抓取的 markdown → 规范 Word（图片全部下载嵌入）"""
import json, os, re, sys, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crawler import fetch_image, count_docx_media, REF_DOCX, WORK

def md_to_docx(md_path, item, method="webReader 服务端抓取"):
    work_dir = os.path.dirname(os.path.abspath(md_path))
    md = open(md_path, encoding="utf-8").read()
    media_dir = os.path.join(work_dir, "media")
    os.makedirs(media_dir, exist_ok=True)
    urls = []
    def collect(m):
        u = m.group(2).strip()
        if u.startswith("http") and u not in urls:
            urls.append(u)
        return m.group(0)
    re.sub(r'!\[([^\]]*)\]\(([^)\s]+)[^)]*\)', collect, md)
    ok, fail = 0, 0
    for i, u in enumerate(urls):
        got = fetch_image(u, item["url"], media_dir, i)
        if got:
            ok += 1
            md = md.replace(u, f"media/{got}")
        else:
            fail += 1
            md = md.replace(u, f"media/{got}" if got else f"『图片下载失败：{u}』")
    header = (f"---\ntitle: \"{item['name']}（{item['type']}网页存档）\"\n---\n\n"
              f"# {item['name']}（{item['type']}网页存档）\n\n"
              f"| 项目 | 内容 |\n|---|---|\n"
              f"| 来源 URL | {item['url']} |\n"
              f"| 页面类型 | {item['type']} |\n"
              f"| 所属分类 | {item['cat']} / {item['sub']} |\n"
              f"| 文章简介 | {item.get('note','')} |\n"
              f"| 抓取时间 | {time.strftime('%Y-%m-%d %H:%M')} |\n"
              f"| 抓取方式 | {method}（完整正文 markdown + 图片全部嵌入） |\n\n---\n\n"
              f"## 正文（全文照录）\n\n")
    out_md = os.path.join(work_dir, "doc.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(header + md + f"\n\n---\n\n*存档说明：自动化流水线 {time.strftime('%Y-%m-%d')} 生成；图片 {ok} 张嵌入、{fail} 张下载失败。*\n")
    docx = os.path.join(WORK, "tmp_out.docx")
    cmd = ["pandoc", out_md, "-f", "markdown", "-t", "docx",
           "--resource-path", work_dir, "-o", docx]
    if os.path.exists(REF_DOCX):
        cmd += ["--reference-doc", REF_DOCX]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"pandoc: {r.stderr[:400]}")
    if r.stderr.strip():
        print("  pandoc warn:", r.stderr.strip()[:160], flush=True)
    return docx, ok, fail, len(md)

if __name__ == "__main__":
    md_path, manifest_path, iid = sys.argv[1], sys.argv[2], sys.argv[3]
    items = json.load(open(manifest_path, encoding="utf-8"))
    item = [i for i in items if i["id"] == iid][0]
    docx_tmp, ok, fail, tlen = md_to_docx(md_path, item)
    # 移到正式输出位
    from crawler import out_docx_path
    dest = out_docx_path(item)
    os.replace(docx_tmp, dest)
    n = count_docx_media(dest)
    rec = {"id": iid, "name": item["name"], "url": item["url"], "status": "OK",
           "text_len": tlen, "imgs": ok, "img_fail": fail, "imgs_docx": n,
           "docx": dest, "docx_size": os.path.getsize(dest), "method": "webReader"}
    with open(os.path.join(WORK, "results.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"[{iid}] {item['name']} → OK via webReader ({tlen}字 图{ok}嵌入{fail}失败 docx内{n}) {dest}")
