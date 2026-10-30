# -*- coding: utf-8 -*-
"""
split_chapters.py — 把研究报告 md 拆为 word工程/chapters/ 章节稿并重编号
原结构：## 0.摘要 / ## 1..10.十问十章 / ## 附录A、附录B
新结构：# 第1章 研究概述（原摘要）… # 第11章（原第10章）+ 附录A/B（附录模式）
交叉引用同步 +1：第X章 / 本报告X.Y / 表X.Y / 节X.Y / 详见X.Y / 见X.Y 等仅限上下文锚定模式
"""
import os, re, sys

SRC = '/workspace/AI数据资产目录研究成果/高质量数据集/【研究】高质量数据集深度研究报告.md'
OUT_DIR = '/workspace/AI数据资产目录研究成果/高质量数据集/word工程/chapters'
APPA = '/workspace/AI数据资产目录研究成果/高质量数据集/word工程/appendix_a.md'
APPB = '/workspace/AI数据资产目录研究成果/高质量数据集/word工程/appendix_b.md'
os.makedirs(OUT_DIR, exist_ok=True)

text = open(SRC, encoding='utf-8').read()
lines = text.split('\n')

# ---- 1. 定位块：文档头 / 章 / 附录 ----
chap_starts = []   # (idx, old_no, title)
app_starts = []    # (idx, letter, full_title)
for i, ln in enumerate(lines):
    m = re.match(r'^## (\d+)\.\s*(.+)$', ln)
    if m:
        chap_starts.append((i, int(m.group(1)), m.group(2).strip()))
    m2 = re.match(r'^## (附录 [AB])：?\s*(.*)$', ln)
    if m2:
        app_starts.append((i, m2.group(1).replace(' ', ''), m2.group(2).strip()))

assert len(chap_starts) == 11, chap_starts   # 0..10
assert len(app_starts) == 2, app_starts

def block(start, end):
    return lines[start:end]

# ---- 2. 交叉引用重编号（白名单锚定：仅本报告自引用；源资料章节引用不动）----
# 摸底结论：文中"建设指南第 7 章""医院案例第 3 章"等指源资料，必须保留；
# 需 +1 的仅：①本报告 X / 本报告第X章 ②附录B"（第 X 章方法）"③"详见表 X.Y"④"详见 X.Y"⑤"（第 X.Y 节）"
def bump_wrap(num):
    head = int(num.split('.')[0])
    if 0 <= head <= 10:
        return str(head + 1) + num[len(num.split('.')[0]):]
    return num

def bump_head(m):
    return bump_wrap(m.group(0))

def renumber_segment(seg_lines):
    out = []
    for s in seg_lines:
        s = re.sub(r'(本报告第\s?)(\d+)(\s?章)', lambda m: m.group(1) + bump_wrap(m.group(2)) + m.group(3), s)
        s = re.sub(r'(本报告\s?)(\d+(?:\.\d+)*)(/\d+(?:\.\d+)*)?',
                   lambda m: m.group(1) + bump_wrap(m.group(2)) + (('/' + bump_wrap(m.group(3)[1:])) if m.group(3) else ''), s)
        s = re.sub(r'(（第\s?)(\d+(?:\.\d+)?)(\s?章方法）)', lambda m: m.group(1) + bump_wrap(m.group(2)) + m.group(3), s)
        s = re.sub(r'(（第\s?)(\d+\.\d+)(\s?节）)', lambda m: m.group(1) + bump_wrap(m.group(2)) + m.group(3), s)
        s = re.sub(r'(详见表\s?)(\d+\.\d+)', lambda m: m.group(1) + bump_wrap(m.group(2)), s)
        s = re.sub(r'(详见\s?)(\d+\.\d+)(?!\d)', lambda m: m.group(1) + bump_wrap(m.group(2)), s)
        out.append(s)
    return out

# ---- 3. 拆章文件 ----
CH_TITLES = {
    0: '研究概述',
    1: '高质量数据集是什么',
    2: '诞生背景：技术与政策双轮驱动',
    3: '为什么会诞生：TRIZ根因树分析',
    4: '能解决什么问题：痛点功能映射',
    5: '没有可行吗：IFR理想解推演',
    6: '一定要建设吗：分层必要性论证',
    7: '不建设会怎么样：四维代价推演',
    8: '怎么建设：标准化的方法论体系',
    9: '跟企业数据资产目录有何关系',
    10: '对AI数据资产目录建设的启示与借鉴',
}

def transform_chapter(old_no, seg):
    """## N. T → # 第N+1章 T；### N.M → ## (N+1).M；#### N.M.K → ### (N+1).M.K"""
    new_no = old_no + 1
    out = []
    for ln in seg:
        m = re.match(r'^## \d+\.\s*(.+)$', ln)
        if m:
            out.append('# 第%d章 %s' % (new_no, m.group(1).strip()))
            continue
        m = re.match(r'^### (\d+)\.(\d+)\s*(.*)$', ln)
        if m and int(m.group(1)) == old_no:
            out.append('## %d.%s %s' % (new_no, m.group(2), m.group(3).strip()))
            continue
        m = re.match(r'^#### (\d+)\.(\d+)\.(\d+)\s*(.*)$', ln)
        if m and int(m.group(1)) == old_no:
            out.append('### %d.%s.%s %s' % (new_no, m.group(2), m.group(3), m.group(4).strip()))
            continue
        out.append(ln)
    return out

report = []
for k, (idx, old_no, title) in enumerate(chap_starts):
    end = chap_starts[k + 1][0] if k + 1 < len(chap_starts) else app_starts[0][0]
    seg = block(idx, end)
    # 去尾部 --- 分隔线
    while seg and re.match(r'^-{3,}\s*$', seg[-1].strip()):
        seg.pop()
    seg = transform_chapter(old_no, seg)
    seg = renumber_segment(seg)
    fname = 'ch%02d_%s.md' % (old_no + 1, CH_TITLES[old_no][:12].replace(':', '').replace('：', ''))
    path = os.path.join(OUT_DIR, fname)
    open(path, 'w', encoding='utf-8').write('\n'.join(seg).strip() + '\n')
    report.append((fname, len(seg)))

# ---- 4. 附录 ----
for k, (idx, letter, title) in enumerate(app_starts):
    end = app_starts[k + 1][0] if k + 1 < len(app_starts) else len(lines)
    seg = block(idx, end)
    while seg and re.match(r'^-{3,}\s*$', seg[-1].strip()):
        seg.pop()
    out = []
    for ln in seg:
        m = re.match(r'^## 附录 ([AB])：?\s*(.*)$', ln)
        if m:
            out.append('# 附录%s %s' % (m.group(1), m.group(2).strip()))
            continue
        m = re.match(r'^### (A|B)\.(\d+)\s*(.*)$', ln)
        if m:
            out.append('## %s.%s %s' % (m.group(1), m.group(2), m.group(3).strip()))
            continue
        out.append(ln)
    seg = renumber_segment(out)
    # 附录B 内含"第 3 章方法"等引用已在 renumber 中处理
    dest = APPA if letter == '附录A' else APPB
    open(dest, 'w', encoding='utf-8').write('\n'.join(seg).strip() + '\n')

print('拆章完成：')
for fn, n in report:
    print('  %s (%d行)' % (fn, n))
print('  appendix_a.md / appendix_b.md')
