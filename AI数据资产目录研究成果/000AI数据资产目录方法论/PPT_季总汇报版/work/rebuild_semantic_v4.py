#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v4：母版结构页强制取用（SKILL v2.4.8）。构建序：母版完整→填封面/目录→追加内容→结尾归位→删说明页→zip清孤儿。"""
import sys; sys.path.insert(0, "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/work")
from build_lib import *
import build_p01_07 as b1, build_p08_12 as b2, build_p13_20 as b3, build_p21_28 as b4
from rebuild_semantic import p4_v2, p10_v2, p11_v2, p15_v2, p16_v2, p17_v2, p24_v2
from rebuild_semantic_v3 import p5_v3, p9_v3, p12_v3, p18_v3, p20_v3, p22_v3, p23_v3, p26_v3

CONTENT = [b1.p3, p4_v2, p5_v3, b1.p6, b1.p7,
           b2.p8, p9_v3, p10_v2, p11_v2, p12_v3,
           b3.p13, b3.p14, p15_v2, p16_v2, p17_v2, p18_v3, b3.p19, p20_v3,
           b4.p21, p22_v3, p23_v3, p24_v2, b4.p25, p26_v3, b4.p27]

TOC = ["01 时代之问：为什么要建",
       "02 总体架构：建什么样的目录",
       "03 编织方法：怎么建（五阶段 × L3 × 门禁）",
       "04 治理与行动：怎么管、怎么参与"]

if __name__ == "__main__":
    import shutil
    shutil.copy(SRC, DECK)
    prs = Presentation(DECK)              # 母版完整8页，新页命名slide9+无冲突
    fill_cover(prs, "AI 数据资产目录建设方法论",
               date="2026 年 10 月",
               subtitle="让 AI 读懂百丽 —— 从面向人的业务记录，到面向 AI 的业务建模")
    sl_toc = prs.slides[2]                # 母版完整序中目录=P3
    for ph in sl_toc.placeholders:
        i = ph.placeholder_format.idx
        if 11 <= i <= 15:
            k = i - 11
            ph.text_frame.clear()
            if k < len(TOC):
                box(ph, [(TOC[k], 18, True, INK)], PP_ALIGN.LEFT)
    for fn in CONTENT:
        fn(prs)                           # 追加25内容页（slide9-33，无命名冲突）
    drop_slides(prs, [2, 4, 5, 6, 7])     # 先删（原序位）：封面2/章节示例/说明/色板/FAQ
    move_last(prs, 3)                     # 后移：删后结尾页在第3位 → 归末位
    prs.save(DECK)
    n = purge_orphans(DECK)               # zip级清孤儿slide部件
    prs2 = Presentation(DECK)
    print(f"v4 built: {len(prs2.slides._sldIdLst)} pages, purged {n} orphans")
    for i in (1, 2, 3, 28):
        sl = prs2.slides[i-1]
        txt = [sh.text_frame.text.strip().replace(chr(10), " ")[:16] for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()][:2]
        print(f"  P{i} [{sl.slide_layout.name}] {txt}")
