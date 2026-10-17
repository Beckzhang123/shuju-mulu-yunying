#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集99页 → 百丽风格化改造引擎（结构保留式）
原则：形状/坐标/文字/连接 100% 保留，仅做三层替换：
  1) theme 色板替换（accent1 蓝→百丽绿，54726 处引用一键变色）
  2) srgbClr 直染色值映射（色相规则自动映射：蓝→绿系、红橙→琥珀系、灰黑白保留、浅蓝底→浅绿底）
  3) 字体统一（华文宋体/Times/Arial → 微软雅黑）
不删 <p:style>（源形状依赖 fillRef 取色，是其着色机制——与自建形状场景不同）。
"""
import zipfile, shutil, re, colorsys, os, sys

SRC = "/workspace/AI数据资产目录研究成果/总图集_全部插图_可编辑.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/99-atlas-belle-draft.pptx"

# ---------- 色相规则自动映射 ----------
def to_hex(rgb): return "%02X%02X%02X" % tuple(int(round(c * 255)) for c in rgb)
def to_rgb(h): return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))

# 百丽绿系亮度档（浅→深）与琥珀档
GREEN_LADDER = ["F0FAEB", "EFF9EC", "E8F6E3", "DCF3D3", "D3F0CE", "CDDFC8", "B8E6B0", "A8DFA0", "92D050", "6AC464", "44BD35", "00B900", "008B00", "1E5E20"]
AMBER_LADDER = ["FFF8E8", "FFF0CC", "FFE0A3", "FFD57A", "FFC94F", "FFB200", "E89C00", "CC7136", "A05A20", "7A4A10"]

def luminance(h):
    r, g, b = to_rgb(h)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def hue_of(h):
    r, g, b = to_rgb(h)
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    return hh * 360, ss, vv

def pick_ladder(ladder, L):
    """按亮度在梯中取最近档"""
    best, bd = ladder[0], 9e9
    for c in ladder:
        d = abs(luminance(c) - L)
        if d < bd:
            best, bd = c, d
    return best

def map_color(h):
    """源色 → 百丽色。规则：灰黑白保留；蓝青→绿系；红橙黄(暖)→琥珀系；绿系微调对齐。"""
    H = h.upper()
    r, g, b = to_rgb(H)
    hue, sat, val = hue_of(H)
    L = luminance(H)
    if L > 0.93:                      # 近白
        return "FFFFFF" if L > 0.985 else H
    if sat < 0.12:                    # 灰/黑
        if L > 0.55:                  # 中浅灰 → 保留或蓝灰
            return "52616B" if L < 0.62 else H
        return "0D0D0D" if L < 0.25 else "52616B"
    if 85 <= hue <= 280:              # 蓝/青区 → 绿系
        return pick_ladder(GREEN_LADDER, L)
    if hue < 85 or hue > 330:         # 红/橙区 → 琥珀
        return pick_ladder(AMBER_LADDER, L)
    if 280 < hue <= 330:              # 紫 → 深蓝灰（中性，保留品牌蓝角色）
        return H if sat < 0.5 else "2A669B"
    return pick_ladder(GREEN_LADDER, L)  # 黄绿区 → 绿

# 精确映射表（高频色人工校准，覆盖 ~26000 次中的大头）
EXACT = {
    "E5F6FD": "EFF9EC", "B2E6FB": "D3F0CE", "CCEEFA": "DCF3D3", "D7F2FB": "E8F6E3",
    "E3FFFF": "F0FAEB", "E6FFFF": "F0FAEB", "DFFFFF": "EFF9EC", "E0F4FD": "EFF9EC",
    "E4FFFF": "F0FAEB", "E1F5FE": "EFF9EC", "BDE3FA": "CDDFC8", "A8D8F0": "A8DFA0",
    "4F81BD": "00B900", "C0504D": "FFB200", "9BBB59": "6AC464", "F79646": "FFB200",
    "858384": "52616B",
}
for k in ("231F20", "211F20", "221F20", "222222", "232323", "1D2124", "242424",
          "232020", "212121", "232021", "252525", "23201F", "242122", "1F2124",
          "333333", "2B2B2B", "1A1A1A", "000000"):
    EXACT[k] = "0D0D0D"

# theme 色板替换（Office 经典 → 百丽系）
THEME_MAP = {
    "4F81BD": "00B900",  # accent1 主蓝 → 百丽绿（54726 引用）
    "C0504D": "FFB200",  # accent2 红 → 琥珀
    "9BBB59": "6AC464",  # accent3 黄绿 → 中绿
    "8064A2": "2A669B",  # accent4 紫 → 深蓝
    "4BACC6": "A8DFA0",  # accent5 青 → 浅绿
    "F79646": "FFB200",  # accent6 橙 → 琥珀
}

FONT_MAP = {
    "华文宋体": "微软雅黑", "Times New Roman": "微软雅黑", "Arial": "微软雅黑", "等线": "微软雅黑",
}

def transform_xml(xml, is_slide):
    # 字体替换
    for a, b in FONT_MAP.items():
        xml = xml.replace(f'typeface="{a}"', f'typeface="{b}"')
    # 色值替换：先精确表，后规则
    def repl(m):
        h = m.group(1).upper()
        return '<a:srgbClr val="' + (EXACT.get(h) or map_color(h)) + '"'
    xml = re.sub(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', repl, xml)
    return xml

def transform_theme(xml):
    for a, b in THEME_MAP.items():
        xml = re.sub(r'val="' + a + '"', 'val="' + b + '"', xml)
        xml = re.sub(r'lastClr="' + a + '"', 'lastClr="' + b + '"', xml)
    for a, b in FONT_MAP.items():
        xml = xml.replace(f'typeface="{a}"', f'typeface="{b}"')
    return xml

shutil.copy(SRC, OUT + ".src")
zin = zipfile.ZipFile(OUT + ".src", "r")
zout = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
n_slides = n_other = 0
for item in zin.infolist():
    data = zin.read(item.filename)
    if re.match(r'ppt/slides/slide\d+\.xml$', item.filename):
        data = transform_xml(data.decode("utf-8", "ignore"), True).encode("utf-8")
        n_slides += 1
    elif re.match(r'ppt/theme/theme\d+\.xml$', item.filename):
        data = transform_theme(data.decode("utf-8", "ignore")).encode("utf-8")
        n_other += 1
    elif item.filename.endswith('.xml') or item.filename.endswith('.rels'):
        try:
            txt = data.decode("utf-8", "ignore")
            for a, b in FONT_MAP.items():
                txt = txt.replace(f'typeface="{a}"', f'typeface="{b}"')
            data = txt.encode("utf-8")
        except Exception:
            pass
    zout.writestr(item, data)
zout.close(); zin.close()
os.remove(OUT + ".src")
print(f"done: {OUT}  slides={n_slides} themes={n_other}")
