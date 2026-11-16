#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_d.py —— 审计D修复复验三查（独立取证：直接抽pptx全量文本+备注，不采信spec自述）
  ① 26禁用词 + 席字变体（任务正则 + 审计`.{0,6}席`口径）清零
  ② 全34页页脚行完整性：句读结尾（出处行豁免）+括号配平+无叠词+无脏句读
  ③ P28"扩到23条"在位 + D项6数字在位 + FAIL-A 12处逐条销项 + FAIL-B 2处
"""
import json, re, sys, hashlib
from pptx import Presentation
from pptx.util import Cm

BASE = "/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程"
PPTX = f"{BASE}/七步法方法论宣贯_V1.0.pptx"

FORBIDDEN = ["智能体","AI员工","席位","Agent","五件套","五要素","三原语","八门","八道","三闸",
             "判带","沿袭","导演口令","导演命令","判停门","省档","AEVFO","事故修法四件套",
             "三横切","直判率","七步曲","七阶段","十二道工序","发布四步","复制标记","复制通道"]
TERMINAL = set("。！？；）」』%‰｜")
PAIRS = [("（","）"),("「","」"),("《","》"),("【","】"),("『","』")]

prs = Presentation(PPTX)
spec = json.load(open(f"{BASE}/spec.json", encoding="utf-8"))

def slide_text(s):
    """返回 (全文本, 页脚文本)——页脚=几何位置在底部左侧的textbox。"""
    full, footer = [], []
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text
            if t.strip():
                full.append(t)
                if sh.top is not None and sh.left is not None and \
                   sh.top >= Cm(17.0) and sh.left <= Cm(5.0):
                    footer.append(t)
    notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    return "\n".join(full), "\n".join(footer), notes

fails, passes = [], []
def check(name, cond, detail=""):
    (passes if cond else fails).append((name, detail))

# ---------- 抽取 ----------
pages_txt, pages_footer, pages_notes = [], [], []
for s in prs.slides:
    f, ft, n = slide_text(s)
    pages_txt.append(f); pages_footer.append(ft); pages_notes.append(n)

all_txt = "\n".join(pages_txt)
all_with_notes = all_txt + "\n" + "\n".join(pages_notes)

# ---------- 查一：禁用词与席字变体 ----------
hits = [w for w in FORBIDDEN if w in all_with_notes]
check("①-26禁用词清零", not hits, f"命中:{hits}")
xi_task = re.findall(r"名席|新席|席编队|15席|11席|3席|1席", all_with_notes)
check("①-任务席字变体正则清零", not xi_task, f"命中:{set(xi_task)}")
xi_any = re.findall(r".{0,6}席", all_with_notes)
check("①-审计`.{0,6}席`全文清零", not xi_any, f"命中:{set(xi_any)}")

# ---------- 查二：页脚行完整性（34页全量） ----------
for i, ft in enumerate(pages_footer, 1):
    if not ft.strip():
        continue  # S0/S1/S2/P1/P34 无页脚note
    for ln in [l for l in ft.split("\n") if l.strip()]:
        issues = []
        if not ln.startswith("出处"):
            if ln[-1] not in TERMINAL:
                issues.append(f"句尾无句读:{ln[-6:]}")
        for o, c in PAIRS:
            if ln.count(o) != ln.count(c):
                issues.append(f"括号失配 {o}{ln.count(o)}/{c}{ln.count(c)}")
        if re.search(r"(.{2,8})：\1", ln):
            issues.append("叠词")
        if re.search(r"。；|；。", ln):
            issues.append("脏句读。；")
        check(f"②-P{i}页脚行完整性", not issues, f"{issues} || {ln[:50]}")

# ---------- 查三：销项账 ----------
def footer_of(p): return pages_footer[p-1]
def txt_of(p): return pages_txt[p-1]
def notes_of(p): return pages_notes[p-1]

# FAIL-A 12处
check("A1-P9 负复利补全", "是负复利，比不做还糟。" in footer_of(9))
check("A2-P14 （BO残片清除+句号收尾", "维护换件的地图。" in footer_of(14) and "（BO" not in footer_of(14))
check("A3-P26 知识库括号配平+规模数字", "12座知识库（含776条词根词典与锚定commit的规则正本等）" in footer_of(26)
      and "6族158条规则｜23条断言｜10件工具｜8类模板" in footer_of(26))
check("A4-P26 发布五步括号配平", "（发布后防线）校验→发布→绑定→USABLE验证→截图留证" in txt_of(26))
check("A5-P27 数字不可平移补全", footer_of(27).count("数字不可平移。") == 2)
check("A6-P27 悬空破折号清除", "单位有效任务成本—｜" not in footer_of(27)
      and not any(l.rstrip().endswith("—") for l in footer_of(27).split("\n"))
      and "单位有效任务成本——试点起步先记基线" in footer_of(27))
check("A7-P28 断言扩到23条", "断言库一夜从12条扩到23条" in footer_of(28))
check("A8-P29 下一步叠词清除", "下一步：下一步" not in footer_of(29) and "下一步：V0.9经审核后" in footer_of(29))
check("A9-P29 过G4-G6后再谈投产", "过G4-G6后再谈投产" in footer_of(29))
check("A10-P29 环节名残括号清除", all(t in txt_of(29) for t in ["挂载","复检","评分"]) and "…）" not in txt_of(29))
check("A11-P32 登记括号闭合", "已修、已预裁或已登记）" in footer_of(32))
check("A12-P33 首批试点候选补全", "（首批试点候选）。" in footer_of(33))
# FAIL-B 2处
check("B1-P18 备注新助理", "新助理上岗说明书" in notes_of(18) and "新席" not in notes_of(18))
check("B2-P29 11名专业助理编队", "11名专业助理" in footer_of(29))
# D项6数字（页面可见文本）
check("D-438/3域", "438个" in txt_of(11) and "3个域" in txt_of(11))
check("D-6族158条", "6族158条规则" in txt_of(26))
check("D-23条断言(静态P26)", "23条断言" in txt_of(26))
check("D-23条断言(增长P28)", "扩到23条" in txt_of(28))
check("D-10件工具", "10件工具" in txt_of(26))
check("D-8类模板", "8类模板" in txt_of(26))
# 全量lint新发现项回归
check("X-P21 阶梯叠词/整链可复跑/1‰终审", "整链可复跑" in footer_of(21) and "1‰以内。" in footer_of(21) and "阶梯：阶梯" not in footer_of(21))
check("X-P22 每次拍板落规则/已尝试的修复", "每次拍板落规则" in footer_of(22) and "已尝试的修复。" in footer_of(22))
check("X-P23 可对账到具体版本", "可对账到具体版本」" in footer_of(23))
check("X-P31 每领域翻译型人才", "每领域至少培养一名翻译型人才。" in footer_of(31))
# 结构回归：34页 + 标题逐页对账 + 页码在位
check("结构-34页", len(prs.slides) == 34)
mism = [i for i, (s, sp) in enumerate(zip(prs.slides, spec["pages"]), 1)
        if sp["title"] not in "\n".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)]
check("结构-标题34/34零错配", not mism, f"错配页:{mism}")
pg = all(str(sp.get("page")) in pages_txt[i-1] for i, sp in enumerate(spec["pages"], 1) if sp.get("page") is not None)
check("结构-29内容页页码在位", pg)

# ---------- 输出 ----------
print(f"PASS {len(passes)} / FAIL {len(fails)}")
for n, d in fails:
    print("  [FAIL]", n, "|", d)
md5 = hashlib.md5(open(PPTX, "rb").read()).hexdigest()
print("md5:", md5)
sys.exit(1 if fails else 0)
