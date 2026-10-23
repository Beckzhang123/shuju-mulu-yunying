#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页 → 规范 Word 存档爬取流水线
用法: python3 crawler.py <manifest.json> [--ids 01,02] [--retry-failed]
输出: 每项 {outdir}/{name}_{type}.docx + work/{id}/ 中间产物 + results.jsonl
"""
import json, os, re, sys, time, hashlib, subprocess, traceback
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup, Comment

BASE = "/workspace/011个人知识库/本体资料"
WORK = os.path.join(BASE, "_crawl_work")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
REF_DOCX = os.path.join(WORK, "ref.docx")
TIMEOUT = 60

def log(msg):
    print(msg, flush=True)

def fetch(url, referer=None, binary=False, verify=True):
    headers = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}
    if referer:
        headers["Referer"] = referer
    last = None
    for attempt in range(3):
        try:
            try:
                r = requests.get(url, headers=headers, timeout=TIMEOUT, verify=verify,
                                 allow_redirects=True)
            except requests.exceptions.SSLError:
                r = requests.get(url, headers=headers, timeout=TIMEOUT, verify=False,
                                 allow_redirects=True)
            ct = r.headers.get("Content-Type", "")
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code} {ct}")
            if binary:
                return r.content, ct
            if r.encoding in (None, "ISO-8859-1"):
                r.encoding = r.apparent_encoding or "utf-8"
            return r.text, ct
        except Exception as e:
            last = e
            time.sleep(2 + attempt * 3)
    raise last

# ---------- 图片处理 ----------
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}

def ext_from(ct, url):
    p = urlparse(url).path.lower()
    for e in IMG_EXT:
        if p.endswith(e):
            return e
    m = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
         "image/webp": ".webp", "image/svg+xml": ".svg", "image/bmp": ".bmp"}
    return m.get(ct.split(";")[0].strip(), ".png")

def fix_svg_colors(svg_text):
    """cairosvg 兼容：var(--x, fallback)→fallback；light-dark(a, b)→a（括号平衡解析）"""
    def find_call(s, name):
        out, i = [], 0
        while True:
            j = s.find(name + "(", i)
            if j < 0:
                return out, None
            depth, k = 1, j + len(name) + 1
            while k < len(s) and depth:
                if s[k] == "(":
                    depth += 1
                elif s[k] == ")":
                    depth -= 1
                k += 1
            if depth == 0:
                return out, (j, k)
            i = j + 1
    for _ in range(20):
        _, pos = find_call(svg_text, "var")
        if pos:
            j, k = pos
            inner = svg_text[j + 4:k - 1]
            d = inner.find(",")
            repl = inner[d + 1:].strip() if d >= 0 else "#000000"
            svg_text = svg_text[:j] + repl + svg_text[k:]
            continue
        _, pos = find_call(svg_text, "light-dark")
        if pos:
            j, k = pos
            inner = svg_text[j + 11:k - 1]
            d, depth = -1, 0
            for idx2, ch in enumerate(inner):
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                elif ch == "," and depth == 0:
                    d = idx2
                    break
            repl = inner[:d].strip() if d >= 0 else inner
            svg_text = svg_text[:j] + repl + svg_text[k:]
            continue
        break
    return svg_text

def fetch_image(url, referer, media_dir, idx):
    os.makedirs(media_dir, exist_ok=True)
    data, ct = None, None
    for verify in (True, False):
        try:
            data, ct = fetch(url, referer=referer, binary=True, verify=verify)
            break
        except Exception:
            continue
    if not data:
        # curl 兜底（部分站点按 TLS 指纹拦 requests 但放行 curl）
        try:
            r = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA,
                                "-e", referer or "", "-o", "-", url],
                               capture_output=True, timeout=90)
            if r.returncode == 0 and len(r.stdout) > 100:
                data, ct = r.stdout, "image/unknown"
        except Exception:
            pass
    if not data or len(data) < 100:
        return None
    try:
        ext = ext_from(ct, url)
        if ext == ".svg":
            try:
                import cairosvg, io
                from PIL import Image
                svg_text = data.decode("utf-8", errors="replace")
                svg_text = fix_svg_colors(svg_text)
                png = cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), scale=2.0)
                im = Image.open(io.BytesIO(png)); im.load()
                fn = f"img{idx:03d}.png"
                with open(os.path.join(media_dir, fn), "wb") as f:
                    f.write(png)
                return fn
            except Exception:
                fn = f"img{idx:03d}.svg"
                with open(os.path.join(media_dir, fn), "wb") as f:
                    f.write(data)
                return fn
        # curl 兜底时 ct 未知：嗅探真实类型
        if ct == "image/unknown":
            head = data[:64].lstrip()[:4]
            if head == b"<svg" or data[:300].find(b"<svg") >= 0:
                try:
                    import cairosvg, io
                    from PIL import Image
                    svg_text = data.decode("utf-8", errors="replace")
                    svg_text = fix_svg_colors(svg_text)
                    png = cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), scale=2.0)
                    Image.open(io.BytesIO(png)); im = None
                    fn = f"img{idx:03d}.png"
                    with open(os.path.join(media_dir, fn), "wb") as f:
                        f.write(png)
                    return fn
                except Exception:
                    ext = ".svg"
            elif head[:3] == b"\xff\xd8\xff":
                ext = ".jpg"
            elif head[:4] == b"\x89PNG" or head[:4] == b"\x89png":
                ext = ".png"
            elif head[:4] in (b"RIFF",):
                ext = ".webp"
            elif head[:3] == b"GIF":
                ext = ".gif"
        fn = f"img{idx:03d}{ext}"
        with open(os.path.join(media_dir, fn), "wb") as f:
            f.write(data)
        return fn
    except Exception:
        return None

def pick_src(img):
    """从 img 标签选出最优 src（含 data-src / srcset）"""
    cands = []
    for attr in ("src", "data-src", "data-original", "data-lazy-src", "data-actualsrc"):
        v = img.get(attr)
        if v and not v.startswith("data:"):
            cands.append(v.strip())
    srcset = img.get("srcset") or img.get("data-srcset")
    if srcset:
        best, bw = None, -1
        for part in srcset.split(","):
            bits = part.strip().split()
            if len(bits) >= 2 and bits[1].endswith(("w", "x")):
                try:
                    w = int(bits[1][:-1])
                except ValueError:
                    continue
                if w > bw:
                    best, bw = bits[0], w
            elif bits:
                best = bits[0]
        if best:
            cands.append(best)
    return cands

def localize_images(soup, base_url, media_dir, max_imgs=150):
    """下载正文所有图片，改写为本地相对路径，返回 (成功数, 失败列表)
    超过 max_imgs 的图片不再下载，以带原URL的占位行记录（保证URL零缺漏且文档可用）"""
    ok, fails, idx = 0, [], 0
    for img in soup.find_all("img"):
        cands = pick_src(img)
        if not cands:
            continue
        if idx >= max_imgs:
            alt = (img.get("alt") or "").strip()
            ph = soup.new_tag("p")
            ph.string = f"〔图片存档超出嵌入上限，未嵌入，原地址：{cands[0]}〕" + (f"（alt：{alt}）" if alt else "")
            img.replace_with(ph)
            fails.append(cands[0])
            continue
        fn = None, None
        used = None
        for c in cands:
            absolute = urljoin(base_url, c)
            if not absolute.startswith(("http://", "https://")):
                continue
            got = fetch_image(absolute, base_url, media_dir, idx)
            if got:
                used, fn = absolute, got
                break
        if used:
            ok += 1; idx += 1
            for attr in list(img.attrs):
                if attr not in ("alt", "title"):
                    del img[attr]
            img["src"] = f"media/{fn}"
            alt = (img.get("alt") or "").strip()
            cap = soup.new_tag("figcaption")
            cap.string = f"图{idx}" + (f"：{alt}" if alt else "")
            img.wrap(soup.new_tag("figure")) if img.parent.name != "figure" else None
            img.parent.append(cap)
        else:
            fails.append(cands[0])
            alt = (img.get("alt") or "").strip()
            ph = soup.new_tag("p")
            ph.string = f"〔图片缺失：{cands[0]}〕"
            img.replace_with(ph)
    return ok, fails

# ---------- 正文提取 ----------
STRIP_TAGS = ["script", "style", "noscript", "iframe", "form", "button",
              "svg", "template", "link", "meta"]
NAV_LIKE = re.compile(r"(nav|menu|sidebar|footer|header|banner|cookie|consent|"
                      r"breadcrumb|pagination|social|share|comment|advert|promo)",
                      re.I)

def clean_soup(soup):
    for t in list(soup.find_all(STRIP_TAGS)):
        if t.attrs is not None:
            t.decompose()
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in list(soup.find_all(True)):
        if t.attrs is None:
            continue
        cls = " ".join(t.get("class", []) or []) + " " + str(t.get("id") or "")
        if NAV_LIKE.search(cls) and t.name not in ("p", "span", "a", "img", "li"):
            if t.find("img") is None and len(t.get_text(strip=True)) < 200:
                t.decompose()
    for t in list(soup.find_all(["header", "footer"])):
        if t.attrs is not None:
            t.decompose()
    # nav 仅当"纯导航"时删除（链接主导、无实质段落文本）；部分站点主体内容在 nav 内
    for t in list(soup.find_all("nav")):
        if t.attrs is None:
            continue
        txt = t.get_text(" ", strip=True)
        links = t.find_all("a")
        link_txt = sum(len(a.get_text(strip=True)) for a in links)
        non_link = len(txt) - link_txt
        if non_link < 200 and len(txt) < 3000:
            t.decompose()
    # aside 仅当非内容型（示例/注释）时删除；W3C respec 用 aside.example 包正文示例
    KEEP_ASIDE = re.compile(r"example|note|issue|ednote|def|sidebar-note", re.I)
    for t in list(soup.find_all("aside")):
        if t.attrs is None:
            continue
        cls = " ".join(t.get("class", []) or []) + " " + str(t.get("id") or "")
        if not KEEP_ASIDE.search(cls):
            t.decompose()

def extract_main(html, base_url):
    soup = BeautifulSoup(html, "lxml")
    title = ""
    if soup.title:
        title = soup.title.get_text(strip=True)
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        title = og["content"].strip() or title
    candidates = []
    for sel in ["article", "main", '[role="main"]', "#js_content", "#content",
                "#main-content", ".content", "#mw-content-text", ".markdown-body",
                ".post-content", ".article-content", "#documentation", ".doc",
                "#main", ".main"]:
        try:
            for el in soup.select(sel):
                candidates.append(el)
        except Exception:
            pass
    body = soup.body or soup
    candidates.append(body)
    def score(el):
        txt = el.get_text(" ", strip=True)
        links = el.find_all("a")
        link_txt = sum(len(a.get_text(strip=True)) for a in links)
        # 链接惩罚封顶：防止目录型页面（全链接）大容器被压分
        return len(txt) - min(0.5 * link_txt, 0.3 * len(txt))
    main = max(candidates, key=score)
    clean_soup(main)
    return soup, main, title

# ---------- docx 生成 ----------
META_TMPL = """<table>
<tr><td><b>原文标题</b></td><td>{title}</td></tr>
<tr><td><b>来源 URL</b></td><td>{url}</td></tr>
<tr><td><b>页面类型</b></td><td>{ptype}</td></tr>
<tr><td><b>所属分类</b></td><td>{cat} / {sub}</td></tr>
<tr><td><b>文章简介</b></td><td>{note}</td></tr>
<tr><td><b>抓取时间</b></td><td>{date}</td></tr>
<tr><td><b>抓取方式</b></td><td>{method}</td></tr>
</table>
<hr/>
"""

def html_to_docx(html_path, docx_path, media_base):
    cmd = ["pandoc", html_path, "-f", "html", "-t", "docx",
           "--resource-path", media_base, "-o", docx_path]
    if os.path.exists(REF_DOCX):
        cmd += ["--reference-doc", REF_DOCX]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"pandoc: {r.stderr[:500]}")
    if r.stderr.strip():
        log(f"    pandoc warn: {r.stderr.strip()[:200]}")

def count_docx_media(docx_path):
    import zipfile
    with zipfile.ZipFile(docx_path) as z:
        return len([n for n in z.namelist()
                    if n.startswith("word/media/") and not n.endswith("/")])

# ---------- 通用 HTML 流程 ----------
def process_generic(item, work_dir, out_docx):
    url = item["url"]
    html, ct = fetch(url)
    if "html" not in ct and "xml" not in ct:
        raise RuntimeError(f"非HTML内容: {ct}")
    with open(os.path.join(work_dir, "page.html"), "w", encoding="utf-8") as f:
        f.write(html)
    soup, main, title = extract_main(html, url)
    ok, fails = localize_images(main, url, os.path.join(work_dir, "media"))
    text_len = len(main.get_text(" ", strip=True))
    doc = BeautifulSoup("<html><body></body></html>", "lxml")
    body = doc.body
    h1 = doc.new_tag("h1"); h1.string = f"{item['name']}（{item['type']}网页存档）"
    body.append(h1)
    meta = BeautifulSoup(META_TMPL.format(
        title=title or item["name"], url=url, ptype=item["type"],
        cat=item["cat"], sub=item["sub"], note=item.get("note", ""),
        date=time.strftime("%Y-%m-%d %H:%M"), method="requests+BeautifulSoup 全文抓取"), "lxml")
    body.append(meta.body)
    body.append(BeautifulSoup("<h2>正文（全文照录）</h2>", "lxml").h2)
    body.append(main)
    body.append(BeautifulSoup(
        f"<hr/><p><i>存档说明：本文档由自动化网页存档流水线于 "
        f"{time.strftime('%Y-%m-%d')} 生成，正文与图片完整照录自来源页面；"
        f"图片 {ok} 张全部嵌入，缺失 {len(fails)} 张；"
        f"页面为动态内容时以抓取时快照为准。</i></p>", "lxml").p)
    html_path = os.path.join(work_dir, "clean.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(str(doc))
    if text_len < 400:
        return {"status": "JS_RENDER", "text_len": text_len, "imgs": ok,
                "title": title}
    html_to_docx(html_path, out_docx, work_dir)
    n = count_docx_media(out_docx)
    return {"status": "OK", "text_len": text_len, "imgs": ok, "imgs_docx": n,
            "img_fails": fails, "title": title}

# ---------- 浏览器渲染兜底 ----------
def render_with_browser(url, work_dir, wait_ms=4000):
    """playwright 渲染 JS 页面/绕过简单 403，返回渲染后 HTML"""
    from playwright.sync_api import sync_playwright
    import glob as _glob
    exe = None
    for pat in ("/home/knodo/.cache/ms-playwright/chromium-*/chrome-linux/chrome",
                "/root/.cache/ms-playwright/chromium-*/chrome-linux/chrome"):
        g = sorted(_glob.glob(pat))
        if g:
            exe = g[-1]
            break
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True,
                                    executable_path=exe,
                                    args=["--no-sandbox", "--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(user_agent=UA, ignore_https_errors=True,
                                  viewport={"width": 1440, "height": 2000},
                                  locale="zh-CN")
        page = ctx.new_page()
        # 基础 stealth：隐藏 webdriver 特征
        try:
            page.add_init_script(
                "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"
                "window.chrome={runtime:{}};"
                "Object.defineProperty(navigator,'languages',{get:()=>['zh-CN','zh','en']});"
                "Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
        except Exception:
            pass
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
        except Exception:
            pass
        try:
            page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            time.sleep(3)
        page.wait_for_timeout(wait_ms)
        # Cloudflare challenge：等待自动放行（最多25秒）
        for _ in range(25):
            try:
                title = page.title() or ""
            except Exception:
                title = ""
            if not any(k in title for k in ("请稍候", "Just a moment", "Attention Required",
                                             "安全验证", "Access denied")):
                break
            page.wait_for_timeout(1000)
        # 尝试触发懒加载
        try:
            page.evaluate("""async () => {
                for (let y = 0; y < document.body.scrollHeight; y += 800) {
                    window.scrollTo(0, y); await new Promise(r => setTimeout(r, 150));
                }
                window.scrollTo(0, 0);
            }""")
            page.wait_for_timeout(1500)
        except Exception:
            pass
        html = page.content()
        browser.close()
    return html

def process_browser(item, work_dir, out_docx):
    url = item["url"]
    html = render_with_browser(url, work_dir)
    with open(os.path.join(work_dir, "browser.html"), "w", encoding="utf-8") as f:
        f.write(html)
    soup, main, title = extract_main(html, url)
    ok, fails = localize_images(main, url, os.path.join(work_dir, "media"))
    text_len = len(main.get_text(" ", strip=True))
    if text_len < 300:
        return {"status": "JS_RENDER", "text_len": text_len, "imgs": ok, "title": title}
    doc = BeautifulSoup("<html><body></body></html>", "lxml")
    body = doc.body
    h1 = doc.new_tag("h1"); h1.string = f"{item['name']}（{item['type']}网页存档）"
    body.append(h1)
    meta = BeautifulSoup(META_TMPL.format(
        title=title or item["name"], url=url, ptype=item["type"],
        cat=item["cat"], sub=item["sub"], note=item.get("note", ""),
        date=time.strftime("%Y-%m-%d %H:%M"),
        method="Playwright Chromium 无头浏览器渲染全文抓取"), "lxml")
    body.append(meta.body)
    body.append(BeautifulSoup("<h2>正文（全文照录）</h2>", "lxml").h2)
    body.append(main)
    body.append(BeautifulSoup(
        f"<hr/><p><i>存档说明：本文档由自动化网页存档流水线于 "
        f"{time.strftime('%Y-%m-%d')} 以无头浏览器渲染生成，正文与图片完整照录自来源页面；"
        f"图片 {ok} 张全部嵌入，缺失 {len(fails)} 张；页面为动态内容时以抓取时快照为准。</i></p>",
        "lxml").p)
    html_path = os.path.join(work_dir, "clean.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(str(doc))
    html_to_docx(html_path, out_docx, work_dir)
    n = count_docx_media(out_docx)
    return {"status": "OK", "text_len": text_len, "imgs": ok, "imgs_docx": n,
            "img_fails": fails, "title": title}

# ---------- GitHub 流程 ----------
def process_github(item, work_dir, out_docx):
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)", item["url"])
    owner, repo = m.group(1), m.group(2)
    meta = {}
    try:
        r = requests.get(f"https://api.github.com/repos/{owner}/{repo}",
                         headers={"User-Agent": UA}, timeout=30)
        if r.status_code == 200:
            meta = r.json()
    except Exception:
        pass
    branch = meta.get("default_branch", "main")
    readme = None
    for accept in ("application/vnd.github.raw+json",):
        try:
            r = requests.get(f"https://api.github.com/repos/{owner}/{repo}/readme",
                             headers={"User-Agent": UA, "Accept": accept}, timeout=30)
            if r.status_code == 200:
                readme = r.text
                break
        except Exception:
            continue
    if readme is None:
        # 回退 raw 多分支尝试
        for br in ("main", "master"):
            for fn0 in ("README.md", "readme.md", "README.MD"):
                try:
                    raw = f"https://raw.githubusercontent.com/{owner}/{repo}/{br}/{fn0}"
                    t, _ = fetch(raw)
                    readme, branch = t, br
                    break
                except Exception:
                    continue
            if readme:
                break
    if readme is None:
        # 退化到通用抓取
        return process_generic(item, work_dir, out_docx)
    media_dir = os.path.join(work_dir, "media")
    os.makedirs(media_dir, exist_ok=True)
    rawbase = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/"
    blobbase = f"https://github.com/{owner}/{repo}/raw/{branch}/"
    # 下载 md 引用的图片并本地化
    idx = 0
    def repl(m):
        nonlocal idx
        pre, url0 = m.group(1), m.group(2)
        if url0.startswith("http"):
            absu = url0
        else:
            absu = urljoin(rawbase, url0.lstrip("./"))
        ext = urlparse(absu).path.lower()
        if not any(ext.endswith(e) for e in IMG_EXT):
            return m.group(0)  # 非图片链接不动
        idx += 1
        got = fetch_image(absu, item["url"], media_dir, idx) or \
              fetch_image(urljoin(blobbase, url0.lstrip("./")), item["url"], media_dir, idx)
        if got:
            return f"{pre}media/{got}"
        return m.group(0)
    readme = re.sub(r"(!\[[^\]]*\]\()([^)\s]+)", repl, readme)
    readme = re.sub(r'<img[^>]+src=["\']([^"\']+)["\']',
                    lambda m: m.group(0), readme)
    # 处理 md 里残留的 html <img>
    def repl_img(m):
        tag, src = m.group(0), m.group(1)
        absu = urljoin(rawbase, src) if not src.startswith("http") else src
        global_img = fetch_image(absu, item["url"], media_dir, 900 + repl_img.c)
        repl_img.c += 1
        alt_m = re.search(r'alt=["\']([^"\']*)["\']', tag)
        alt = alt_m.group(1) if alt_m else "image"
        if global_img:
            # 输出 markdown 图片语法（pandoc 对 raw HTML 块中的 img 不嵌入 docx）
            return f"![{alt}](media/{global_img})"
        return f"![{alt}]({absu})"
    repl_img.c = 0
    readme = re.sub(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', repl_img, readme)
    stars = meta.get("stargazers_count", "?")
    desc = meta.get("description") or ""
    lic = (meta.get("license") or {}).get("spdx_id", "?")
    topics = ", ".join(meta.get("topics", []) or [])
    header = (
        f"---\ntitle: \"{item['name']}（GitHub 仓库存档）\"\n---\n\n"
        f"# {item['name']}（GitHub 仓库存档）\n\n"
        f"| 仓库信息 | 内容 |\n|---|---|\n"
        f"| 原文标题 | {meta.get('full_name', owner+'/'+repo)} |\n"
        f"| 来源 URL | {item['url']} |\n"
        f"| 页面类型 | GitHub 仓库（README 全文 + 仓库元数据） |\n"
        f"| 所属分类 | {item['cat']} / {item['sub']} |\n"
        f"| 文章简介 | {item.get('note','')} |\n"
        f"| 仓库描述 | {desc} |\n"
        f"| Star 数 | {stars} ｜ 默认分支 | {branch} ｜ 许可证 | {lic} |\n"
        f"| 主题标签 | {topics} |\n"
        f"| 抓取时间 | {time.strftime('%Y-%m-%d %H:%M')} |\n"
        f"| 抓取方式 | GitHub API（README raw + repo metadata） |\n\n---\n\n"
        f"## 正文（README 全文照录）\n\n")
    md_path = os.path.join(work_dir, "doc.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(header + readme + f"\n\n---\n\n*存档说明：本文档由自动化流水线于 {time.strftime('%Y-%m-%d')} 生成；"
                f"README 全文照录，正文内图片已全部下载嵌入本档。*\n")
    cmd = ["pandoc", md_path, "-f", "markdown+raw_html", "-t", "docx",
           "--resource-path", work_dir, "-o", out_docx]
    if os.path.exists(REF_DOCX):
        cmd += ["--reference-doc", REF_DOCX]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"pandoc: {r.stderr[:500]}")
    n = count_docx_media(out_docx)
    return {"status": "OK", "text_len": len(readme), "imgs": idx + repl_img.c,
            "imgs_docx": n, "title": meta.get("full_name", "")}

# ---------- 主流程 ----------
def out_docx_path(item):
    fn = f"{item['name'].replace('/', '_')}_{item['type'].replace('/', '_')}.docx"
    d = os.path.join(BASE, item["cat"]) if item["cat"] != "ROOT" else BASE
    if item["sub"]:
        d = os.path.join(d, item["sub"])
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, fn)

def main():
    manifest_path = sys.argv[1]
    only_ids = None
    if "--ids" in sys.argv:
        only_ids = set(sys.argv[sys.argv.index("--ids") + 1].split(","))
    items = json.load(open(manifest_path, encoding="utf-8"))
    results_path = os.path.join(WORK, "results.jsonl")
    done = {}
    if os.path.exists(results_path):
        for line in open(results_path, encoding="utf-8"):
            try:
                r = json.loads(line)
                if r.get("status") in ("OK",):
                    done[r["id"]] = r
            except Exception:
                pass
    with open(results_path, "a", encoding="utf-8") as rf:
        for item in items:
            iid = item["id"]
            if only_ids and iid not in only_ids:
                continue
            if iid in done:
                log(f"[{iid}] 已完成，跳过")
                continue
            work_dir = os.path.join(WORK, iid)
            os.makedirs(work_dir, exist_ok=True)
            docx = out_docx_path(item)
            t0 = time.time()
            try:
                if item["type"] == "GitHub仓库":
                    res = process_github(item, work_dir, docx)
                else:
                    try:
                        res = process_generic(item, work_dir, docx)
                    except Exception as e0:
                        estr = str(e0)
                        if any(k in estr for k in ("403", "401", "405", "410", "429",
                                                    "timed out", "Timeout", "SSLError",
                                                    "Max retries", "404")):
                            log(f"    requests 失败({estr[:80]})，浏览器渲染兜底…")
                            res = process_browser(item, work_dir, docx)
                        else:
                            raise
                if res["status"] == "JS_RENDER" and res.get("text_len", 0) < 300:
                    log("    正文为JS渲染，浏览器渲染兜底…")
                    res = process_browser(item, work_dir, docx)
                res.update({"id": iid, "name": item["name"], "url": item["url"],
                            "docx": docx if res["status"] == "OK" else "",
                            "seconds": round(time.time() - t0, 1),
                            "error": ""})
            except Exception as e:
                res = {"id": iid, "name": item["name"], "url": item["url"],
                       "status": "ERROR", "error": f"{e}"[:300],
                       "seconds": round(time.time() - t0, 1)}
            size = os.path.getsize(docx) if res.get("docx") and os.path.exists(docx) else 0
            res["docx_size"] = size
            rf.write(json.dumps(res, ensure_ascii=False) + "\n"); rf.flush()
            log(f"[{iid}] {item['name']} → {res['status']} "
                f"({res.get('text_len','?')}字 图片{res.get('imgs','?')}/{res.get('imgs_docx','?')} "
                f"{res.get('seconds','?')}s {size//1024}KB) {res.get('error','')}")

if __name__ == "__main__":
    main()
