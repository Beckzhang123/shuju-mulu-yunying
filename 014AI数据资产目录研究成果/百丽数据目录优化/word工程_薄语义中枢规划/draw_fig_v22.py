#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.2 架构图：运行域×治理域×七接口（Pillow 矢量风格位图 1560x1080）"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1560, 1080
BG = (255, 255, 255)
RUN_BG = (232, 245, 233)   # 运行域浅绿
GOV_BG = (227, 238, 252)   # 治理域浅蓝
EDGE = (86, 96, 82)
GOV_EDGE = (74, 96, 132)
INK = (38, 42, 38)
ACC = (0, 153, 68)         # 百丽绿
BLUE = (37, 84, 160)
GRAY = (120, 124, 120)

FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
f_title = ImageFont.truetype(FB, 34)
f_zone = ImageFont.truetype(FB, 30)
f_box = ImageFont.truetype(FB, 24)
f_small = ImageFont.truetype(FR, 20)
f_if = ImageFont.truetype(FB, 21)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

def ctr(xy, wh, text, font, fill=INK, anchor='mm'):
    x, y = xy[0]+wh[0]/2, xy[1]+wh[1]/2
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)

# 标题
d.text((W/2, 44), '薄语义中枢整合架构：运行域 × 治理域 × 七接口', font=f_title, fill=INK, anchor='mm')

# 两域底板
RX, RY, RW, RH = 40, 100, 660, 700
GX, GY, GW, GH = 880, 100, 640, 700
d.rounded_rectangle([RX, RY, RX+RW, RY+RH], 16, fill=RUN_BG, outline=ACC, width=3)
d.rounded_rectangle([GX, GY, GX+GW, GY+GH], 16, fill=GOV_BG, outline=BLUE, width=3)
ctr((RX, RY), (RW, 52), '运行域（工作台跑业务）', f_zone, fill=ACC)
ctr((GX, GY), (GW, 52), '治理域（目录供语义）', f_zone, fill=BLUE)

# 运行域五要素（纵列盒子）
boxes = [
    ('群（协同界面）', '组织群 · 项目群 · 业务流群', '⑥群事件回环 ↺'),
    ('工作台（任务运行）', '任务库九要素 · 三助理 · 状态机', '①映射 ②闸门前送 ④终态'),
    ('技能（能力封装）', 'Skill 库（230 存量＋衍生）', '③b 溯源登记 →'),
    ('知识（运行态快照）', '校验规则 · 29 句话运行版', '③a 首登 →'),
    ('AI（智能供给）', '模型接入 · Agent 双主体 · MCP', '⑦主体登记 →'),
]
bw, bh, gap = 560, 92, 30
x0 = RX + (RW - bw)/2
y = RY + 78
box_mid = {}
for i, (t1, t2, tag) in enumerate(boxes):
    d.rounded_rectangle([x0, y, x0+bw, y+bh], 10, fill='white', outline=EDGE, width=2)
    d.text((x0+22, y+18), t1, font=f_box, fill=INK)
    d.text((x0+22, y+54), t2, font=f_small, fill=GRAY)
    # 右缘接口小签
    tw = d.textlength(tag, font=f_small)
    d.text((x0+bw-16-tw, y+56), tag, font=f_small, fill=ACC)
    box_mid[t1[:2]] = y + bh/2
    y += bh + gap

# 治理域四模块
glist = [
    ('数据资产目录（账本半环）', '登记分级 · 就绪度评级 · 确认转化'),
    ('语义中枢底座', '三层本体集 · 叙词表'),
    ('治理元数据', '权限/用途/脱敏/审计/Agent 登记'),
    ('湖仓底座（超系统）', '账本物化落存 · 变薄后仅存最厚物理层'),
]
gbw, gbh, ggap = 540, 104, 38
gx0 = GX + (GW - gbw)/2
gy = GY + 78
for i, (t1, t2) in enumerate(glist):
    d.rounded_rectangle([gx0, gy, gx0+gbw, gy+gbh], 10, fill='white', outline=GOV_EDGE, width=2)
    d.text((gx0+20, gy+18), t1, font=f_box, fill=INK)
    d.text((gx0+20, gy+56), t2, font=f_small, fill=GRAY)
    gy += gbh + ggap
# FDE 横条
d.rounded_rectangle([gx0, gy, gx0+gbw, gy+70], 10, fill=(255, 246, 224), outline=(196, 138, 24), width=2)
d.text((gx0+20, gy+14), '⑤ 供给对接（组织机制）', font=f_box, fill=(150, 96, 8))
d.text((gx0+20, gy+42), '中台部治理组＝工作台域 FDE，供给担保语义', font=f_small, fill=GRAY)

# 中缝接口箭头（编号①—⑦）
midL, midR = RX+RW, GX
def arrow(y, no, label, to_left=False):
    xc = (midL + midR)/2
    if not to_left:
        d.line([midL+4, y, midR-6, y], fill=INK, width=3)
        d.polygon([midR-6, y-7, midR+2, y, midR-6, y+7], fill=INK)
    else:
        d.line([midR-4, y, midL+6, y], fill=INK, width=3)
        d.polygon([midL+6, y-7, midL-2, y, midL+6, y+7], fill=INK)
    tag = f'{no} {label}'
    tw = d.textlength(tag, font=f_if)
    d.rectangle([xc-tw/2-10, y-17, xc+tw/2+10, y+17], fill='white', outline=GRAY)
    d.text((xc, y), tag, font=f_if, fill=INK, anchor='mm')

# 群回环(⑥)画在运行域内侧
gy_ = box_mid.get('群（协')
y_group = RY + 78 + 46
# ⑥ 群事件回环：工作台→群（域内上行箭头）
d.line([x0+bw+18, RY+78+92+gap+46, x0+bw+18, y_group], fill=ACC, width=3)
d.polygon([x0+bw+11, y_group+8, x0+bw+18, y_group-2, x0+bw+25, y_group+8], fill=ACC)
d.text((x0+bw+30, (y_group+RY+78+92+gap+46)/2), '⑥ 群事件回环', font=f_small, fill=ACC, anchor='lm')

yWT = RY + 78 + bh + gap + bh/2   # 工作台盒中
ySK = RY + 78 + 2*(bh+gap) + bh/2 # 技能
yKN = RY + 78 + 3*(bh+gap) + bh/2 # 知识
yAI = RY + 78 + 4*(bh+gap) + bh/2 # AI
arrow(yWT-28, '①', '映射')
arrow(yWT+26, '②', '前置闸门', to_left=True)
arrow(ySK-6, '③b', 'Skill 溯源', to_left=True)
arrow(yKN+6, '③a', '知识首登', to_left=True)
arrow(yWT+82, '④', '终态回流', to_left=True)
arrow(yAI, '⑦', 'AI 登记', to_left=True)

# 底部注释条
d.rounded_rectangle([40, 826, W-40, 1054], 12, fill=(250, 250, 246), outline=GRAY, width=1)
d.text((64, 852), '七接口 ＝ 六项技术协议（①②③a③b④⑥⑦）＋ 一项组织机制（⑤ FDE 供给担保）', font=f_box, fill=INK)
notes = [
    '① 映射：工作台任务模板 ↔ 目录 L3 锚点，模板级 1:1 外键（V4 体系验收：试点域内 100% 挂接）',
    '② 前置闸门：S/A 放行；B/C 走"引用触发通道"（自动回补工单＋SLA＋受限模式运行）',
    '③a/③b 母本登记：运行态知识首登目录（3a）；衍生 Skill 溯源＋版本映射＋漂移检测（3b）',
    '④ 终态回流：任务完成事件 → 推理结果四步物化 → L4 推理资产 → 确认转化分流（只回目录账本）',
    '⑤ 供给对接（组织机制）：FDE 供给并担保 Skill/知识/数据语义——验收口径＝供给 SLA＋担保覆盖率',
    '⑥ 群事件：终态→群卡片 · 异常→@责任人 · 群内决策回写工作台 ｜ ⑦ AI 登记：Agent 身份/权限/审计挂目录',
    '命题：五要素的有机程度 ＝ 七接口协议的实现度（六技术可机读可审计，⑤为组织担保关系）',
]
yy = 892
for n in notes:
    d.text((64, yy), n, font=f_small, fill=INK)
    yy += 22

img.save('/workspace/AI数据资产目录研究成果/百丽数据目录优化/word工程_薄语义中枢规划/build/fig_arch.png', dpi=(200, 200))
print('图已生成 fig_arch.png', img.size)
