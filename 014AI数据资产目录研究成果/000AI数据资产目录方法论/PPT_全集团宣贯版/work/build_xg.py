#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全集团宣贯版 75 页总装：母版结构页(v2.4.8) + 11章61块"""
import sys, shutil; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_全集团宣贯版/work")
from xg_lib import *
import build_xg_a as A, build_xg_b as B, build_xg_c as C

TOC5 = ["①② 认识与价值 —— 是什么、为什么（P3-14）",
        "③ 关系篇 —— 三套目录、衔接机制、V1.0 继承（P15-20）",
        "④-⑧ 编织方法 —— 总纲·操作·L3·L4/L5·门禁（P21-58）",
        "⑨⑩ 载体与治理 —— 六载体、三板斧、消费遥测（P59-69）",
        "⑪ 行动篇 —— 必问十答、三件事、一句话带走（P70-74）"]

if __name__ == "__main__":
    shutil.copy(SRC, DECK)
    prs = Presentation(DECK)
    fill_cover(prs, "AI 数据资产目录建设方法论",
               date="2026 年 10 月",
               subtitle="全集团知识体系培训 · 宣贯版 —— 从认识、价值、架构到编织、治理、行动")
    sl_toc = prs.slides[2]
    for ph in sl_toc.placeholders:
        i = ph.placeholder_format.idx
        if 11 <= i <= 15:
            k = i - 11
            ph.text_frame.clear()
            if k < len(TOC5):
                box(ph, [(TOC5[k], 15, True, INK)], PP_ALIGN.LEFT)
    for fn in (A.ch1, A.ch2, A.ch3, A.ch4, A.ch5, B.ch6, C.ch7, C.ch8, C.ch9, C.ch10, C.ch11):
        fn(prs)
    drop_slides(prs, [2, 4, 5, 6, 7])
    move_last(prs, 3)
    prs.save(DECK)
    n = purge_orphans(DECK)
    prs2 = Presentation(DECK)
    print(f"宣贯版 built: {len(prs2.slides._sldIdLst)} pages, purge {n}")
    for i in (1, 2, 3, 4, 74, 75):
        sl = prs2.slides[i-1]
        txt = [sh.text_frame.text.strip().replace(chr(10), " ")[:20] for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()][:1]
        print(f"  P{i} [{sl.slide_layout.name}] {txt}")
