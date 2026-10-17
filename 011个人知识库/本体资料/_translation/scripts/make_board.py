# -*- coding: utf-8 -*-
"""步骤6：生成 38 个单元看板 _translation/board/<ID>.json + 预处理报告.md。
看板字段严格按规范：id/title/dir/input/input_kind/pages/chunks/output_docx/qa。
路径约定：input/chunks[].file 相对 _translation/；dir/output_docx 用绝对路径。
"""
import os, sys, json, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import UNITS, BY_ID, WORK, BOARD, STATE

TR = os.path.dirname(WORK)  # _translation/


def quality(avg, ocr):
    if ocr:
        return "OCR补齐"
    if avg >= 1500:
        return "好"
    if avg >= 800:
        return "中"
    return "低（注意核对）"


def main():
    state = json.load(open(STATE, encoding="utf-8"))
    os.makedirs(BOARD, exist_ok=True)
    rows, scanned, anomalies = [], [], []

    for u in UNITS:
        uid = u["id"]
        wd = os.path.join(WORK, uid)
        st = state["extract"].get(uid, {})
        src = os.path.join(wd, "source.md")

        # ---- input / chunks ----
        if u["is_zip"]:
            sections = state["fhir"]["sections"]
            inputs = [f"work/{uid}/{s['file']}" for s in sections]
            chunks = [{"id": f"{uid}-{i:02d}", "file": f"work/{uid}/{s['file']}",
                       "pages": 1, "status": "ready", "words": s["words"]}
                      for i, s in enumerate(sections, 1)]
            pages = len(sections)
            kind = "source"
        elif os.path.exists(src):
            inputs = [f"work/{uid}/source.md"]
            chunks = [{"id": f"{uid}-01", "file": f"work/{uid}/source.md",
                       "pages": st.get("pages", u["pages_expected"]), "status": "ready"}]
            pages = st.get("pages", u["pages_expected"])
            kind = "source"
        elif st.get("chunks"):
            inputs = [f"work/{uid}/{c['file']}" for c in st["chunks"]]
            chunks = [{"id": f"{uid}-{i:02d}", "file": f"work/{uid}/{c['file']}",
                       "pages": c["pages"], "status": "ready"}
                      for i, c in enumerate(st["chunks"], 1)]
            pages = st["pages"]
            kind = "extract"
        else:
            inputs = [f"work/{uid}/extract.txt"]
            chunks = [{"id": f"{uid}-01", "file": f"work/{uid}/extract.txt",
                       "pages": st.get("pages", 0), "status": "ready"}]
            pages = st.get("pages", 0)
            kind = "extract"

        out_docx = os.path.join(u["dir"], os.path.splitext(u["file"])[0] + "（中文全译）.docx")
        board = {
            "id": uid, "title": u["title"], "dir": u["dir"],
            "input": inputs, "input_kind": kind, "pages": pages,
            "chunks": chunks, "output_docx": out_docx,
            "qa": {"status": "pending"},
        }
        with open(os.path.join(BOARD, f"{uid}.json"), "w", encoding="utf-8") as f:
            json.dump(board, f, ensure_ascii=False, indent=2)

        ocr = bool(st.get("ocr"))
        if u["is_zip"]:
            q = "source 抽取，良好"
        else:
            q = quality(st.get("avg_chars", 0), ocr)
        rows.append({
            "id": uid, "title": u["title"], "pages": pages, "kind": kind,
            "nchunks": len(chunks), "ocr": ocr, "quality": q,
            "avg": st.get("avg_chars", "-"), "group": u["group"],
        })
        if ocr:
            scanned.append(f"{uid} {u['title']}：混合型（原生文本层保留 + {st.get('ocr_pages')} 页图表 OCR 补齐，"
                           f"OCR 页带 [OCR] 标记，原生提取备份为 extract.native.txt）")
        if st.get("engine", "").startswith("PyPDF2"):
            anomalies.append(f"{uid}：pdfplumber 打开失败（startxref 指针异常），已退回 PyPDF2 提取，文本质量正常")
        if u["pages_expected"] and st.get("pages") and st["pages"] != u["pages_expected"]:
            anomalies.append(f"{uid}：实际页数 {st['pages']} 与预期 {u['pages_expected']} 不符")

    # ================= 报告 =================
    n_total = len(UNITS)
    n_chunks_total = sum(r["nchunks"] for r in rows)
    n_src = sum(1 for r in rows if r["kind"] == "source" and r["id"] != "U31")
    n_extract = sum(1 for r in rows if r["kind"] == "extract")
    # 磁盘上的 extract 分块文件（含 source 单元的兜底分块）
    n_chunked_units, n_chunk_files = 0, 0
    for u in UNITS:
        cs = [x for x in os.listdir(os.path.join(WORK, u["id"]))
              if re.fullmatch(r"chunk-\d+\.txt", x)] if not u["is_zip"] else []
        if cs:
            n_chunked_units += 1
            n_chunk_files += len(cs)
    rep = []
    rep.append("# 本体资料库翻译工程 · 预处理报告\n")
    rep.append(f"> 生成时间：2026-10-16 ｜ 单元总数：{n_total} ｜ 总块数：{n_chunks_total} ｜ "
               f"扫描件/OCR 单元：{len(scanned)} ｜ source 源文件单元：{n_src}（另含 U31 FHIR 叙事抽取）"
               f" ｜ 纯提取单元：{n_extract}\n")
    rep.append("## 一、单元总表\n")
    rep.append("| ID | 单元 | 页数 | 输入类型 | 块数 | OCR | 文本质量 |")
    rep.append("|---|---|---|---|---|---|---|")
    for r in rows:
        rep.append(f"| {r['id']} | {r['title']} | {r['pages']} | {r['kind']} | {r['nchunks']} | "
                   f"{'是' if r['ocr'] else '否'} | {r['quality']} |")
    rep.append("")
    rep.append("## 二、分块明细（>85 页单元，每块 ≤80 页，边界尽量取章节起始页）\n")
    rep.append("| ID | 总页数 | 块划分 |")
    rep.append("|---|---|---|")
    for u in UNITS:
        st = state["extract"].get(u["id"], {})
        cs = st.get("chunks")
        if cs:
            rep.append(f"| {u['id']} | {st['pages']} | " +
                       "、".join(f"{c['file']}（第 {c['from']}–{c['to']} 页，{c['pages']} 页）" for c in cs) + " |")
    rep.append("")
    rep.append("## 三、扫描件与 OCR 清单\n")
    if scanned:
        rep.extend(f"- {s}" for s in scanned)
    else:
        rep.append("- 无（全库 37 份 PDF 均有原生文本层）")
    rep.append("")
    rep.append("- 判据：平均字符/页 < 300 或 低文本页（<200 字符）占比 > 50%。仅 U24 命中（幻灯片型 PDF，"
               "图表页无文本层）；按混合策略处理：原生文本页保留，无文本页 OCR 补齐。OCR 工具链 pdftoppm(300dpi) + tesseract(-l eng) 可用。")
    rep.append("")
    rep.append("## 四、FHIR U31 选材清单\n")
    rep.append(f"- 来源：`03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/HL7-FHIR/FHIR R5 完整规范包 fhir-spec.zip`"
               f"（8.3 万文件，仅按需流式解压 10 个 HTML，未整包解压）")
    rep.append(f"- 总量：{len(state['fhir']['sections'])} 节 / {state['fhir']['total_words']} 词（预算 30000 词内）\n")
    rep.append("| 节 | 文件 | 页面 | 词数 |")
    rep.append("|---|---|---|---|")
    for i, s in enumerate(state["fhir"]["sections"], 1):
        rep.append(f"| 第 {i} 节 | work/U31/{s['file']} | {s['member']} | {s['words']} |")
    rep.append("")
    rep.append("## 五、source 源文件（02-基础设施，翻译优先使用）\n")
    rep.append("| ID | 源文件 | 处理方式 |")
    rep.append("|---|---|---|")
    for u in UNITS:
        sp = state["extract"].get(u["id"], {}).get("source_prepared")
        if sp:
            rep.append(f"| {u['id']} | {sp['from']} | {sp['how']} → work/{u['id']}/source.md |")
    rep.append("")
    rep.append("- 说明：W3C 七项的 PDF 为本地排版转制，旁边保留官方 source 源文件；md 直接复制，html 经 pandoc 转 gfm。"
               "对应单元看板 input_kind=source，以 source.md 为准，extract.txt/chunk-*.txt 作为页码对照与兜底。")
    rep.append("")
    rep.append("## 六、异常项与注意事项\n")
    if anomalies:
        rep.extend(f"- {a}" for a in anomalies)
    else:
        rep.append("- 无致命异常；37 份 PDF 实际页数与 README 索引全部一致。")
    rep.append("- U24（ACTUS EDM）为幻灯片型 PDF，20 页 OCR 补齐文本质量一般（图表截图小字号），"
               "翻译时对 [OCR] 标记页按风格指南第 0.3 条以译注说明，不得跳过。")
    rep.append("- OCR 页标记格式为 `===== [原文第 N 页] [OCR] =====`（build_docx 的页码对照正则不识别该后缀，"
               "组装时如需页码对照渲染，请先去掉 [OCR] 后缀）。")
    rep.append("- U31 各节文件带 `===== [第 X 节] =====` 节标记（非页码标记），构建 docx 时按普通行处理。")
    rep.append("- 分块边界规则：目标页 ±12 页窗口内取章节起始页（章/编号节/大写标题），无匹配回退整页边界。")
    rep.append("")
    rep.append("## 七、产物清单\n")
    rep.append("- 提取稿：`_translation/work/<ID>/extract.txt`（37 份，带页标记）")
    rep.append("- 分块：`_translation/work/<ID>/chunk-NN.txt`（磁盘共 "
               f"{n_chunked_units} 单元 {n_chunk_files} 块；其中 U11/U15/U16 为 source 单元的页码对照兜底块，"
               f"看板输入块合计 {n_chunks_total}）")
    rep.append("- 源文件：`_translation/work/<ID>/source.md`（7 单元）")
    rep.append("- FHIR 叙事：`_translation/work/U31/01-*.md` 至 `10-*.md`（10 节）")
    rep.append("- 统计：`_translation/提取统计.tsv`；状态：`_translation/work/_state.json`")
    rep.append("- 看板：`_translation/board/<ID>.json`（38 份）")
    rep.append("- 脚本：`_translation/scripts/`（units / extract_all / ocr_scan / chunk_and_source / fhir_extract / make_board）")
    with open(os.path.join(TR, "预处理报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    print(f"board: {n_total} json -> {BOARD}")
    print(f"report -> {os.path.join(TR, '预处理报告.md')}")
    print(f"units={n_total} chunks={n_chunks_total} scanned={len(scanned)} "
          f"source_units={n_src}+U31 extract_units={n_extract}")


if __name__ == "__main__":
    main()
