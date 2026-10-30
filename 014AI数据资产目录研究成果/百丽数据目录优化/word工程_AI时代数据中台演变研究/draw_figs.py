#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""报告主图两幅：①里程碑时间线 1980-2030 ②价值重心演变曲线"""
from PIL import Image, ImageDraw, ImageFont

FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
f_t = ImageFont.truetype(FB, 30)
f_m = ImageFont.truetype(FB, 20)
f_s = ImageFont.truetype(FR, 17)
f_xs = ImageFont.truetype(FR, 15)

# ============ 图 1：里程碑时间线 ============
W, H = 1720, 980
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
d.text((W/2, 36), '数据中台与数据平台演进里程碑（1980—2030）', font=f_t, fill=(30,30,30), anchor='mm')

# 主轴
y0 = 470
d.line([80, y0, W-80, y0], fill=(90,90,90), width=4)
d.polygon([W-80, y0-10, W-64, y0, W-80, y0+10], fill=(90,90,90))
# 年份刻度
for yr, x in [(1980,110),(1990,300),(2000,490),(2010,680),(2015,775),(2020,870),(2023,927),(2025,957),(2028,1030),(2030,1075)]:
    d.line([x, y0-8, x, y0+8], fill=(90,90,90), width=2)
    d.text((x, y0+24), str(yr), font=f_s, fill=(90,90,90), anchor='mm')

# 四幕底色带
bands = [(110, 680, (245,245,240), '奠基期 1980-2009\n数仓·BI'),
         (680, 927, (232,245,233), '中台时代 2010-2023\n数据湖·中台兴衰'),
         (927, 1100, (227,238,252), '转型期 2023-2026\nAI重构·语义层'),
         (1100, 1640, (252,238,227), '未来节点 2027-2030\n语义·智能（预测）')]
for x1, x2, c, label in bands:
    d.rectangle([x1, 120, x2, 840], fill=c)
    d.text(((x1+x2)/2, 140), label, font=f_m, fill=(80,80,80), anchor='mm', align='center')

# 上下交错事件
events_up = [
    (150, '1980s-90s', 'Inmon 数仓之父·CIF\nKimball 维度建模·星型', 0),
    (360, '2010±', 'Hadoop 数据湖\n原始数据规模化', 0),
    (775, '2015', '阿里"大中台小前台"\n中台元年', 0),
    (927, '2023.3', '阿里 1+6+N\n彻底拆中台', 0),
    (1170, '2027*', '语义优先者准确率+80%\n（Gartner 预测）', 0),
    (1600, '2030*', '语义层=关键基础设施\n（预测）', 0),
]
events_dn = [
    (255, '2000s', 'BI/ETL 工具链成熟\n（Cognos/Informatica）', 0),
    (830, '2019-2020', 'Data Mesh 去中心化\nDatabricks Lakehouse', 0),
    (950, '2024.8', 'Gartner 宣判"中台将亡"\n数智基建取代·2028 50%过时', 0),
    (1000, '2024.10', 'Agentic AI 居 2025 趋势首位', 0),
    (1065, '2026.4', '"中台已死，语义层重塑"\n（爱分析判词）', 0),
    (1260, '2028*', 'Gartner：50% 旧平台过时\n（预测）', 0),
    (1470, '2029*', '显式建模决策快 80%\n信任高 5 倍（预测）', 0),
]
for x, yr, txt, _ in events_up:
    d.line([x, y0, x, y0-90], fill=(0,120,60), width=2)
    d.polygon([x-5, y0-90, x+5, y0-90, x, y0-100], fill=(0,120,60))
    d.text((x, y0-200), yr, font=f_m, fill=(0,100,50), anchor='mm')
    d.text((x, y0-140), txt.split('\n')[0], font=f_s, fill=(40,40,40), anchor='mm')
    d.text((x, y0-118), txt.split('\n')[1] if '\n' in txt else '', font=f_xs, fill=(90,90,90), anchor='mm')
for x, yr, txt, _ in events_dn:
    d.line([x, y0, x, y0+90], fill=(30,90,170), width=2)
    d.polygon([x-5, y0+90, x+5, y0+90, x, y0+100], fill=(30,90,170))
    d.text((x, y0+200), yr, font=f_m, fill=(20,70,140), anchor='mm')
    d.text((x, y0+140), txt.split('\n')[0], font=f_s, fill=(40,40,40), anchor='mm')
    d.text((x, y0+162), txt.split('\n')[1] if '\n' in txt else '', font=f_xs, fill=(90,90,90), anchor='mm')

d.text((W/2, 930), '* 标注为预测性节点（Gartner/行业预测）；中国线（阿里）与国际线（数仓→湖→湖仓→语义层）交汇于 2024 Gartner 宣判',
       font=f_xs, fill=(110,110,110), anchor='mm')
img.save('/workspace/AI数据资产目录研究成果/百丽数据目录优化/word工程_AI时代数据中台演变研究/build/fig_milestone.png', dpi=(200,200))
print('图1完成', img.size)

# ============ 图 2：价值重心演变 ============
W2, H2 = 1560, 940
img2 = Image.new('RGB', (W2, H2), 'white')
d2 = ImageDraw.Draw(img2)
d2.text((W2/2, 36), '数据中台价值重心演变（2015—2030）：从厚管道到薄语义', font=f_t, fill=(30,30,30), anchor='mm')

# 坐标系
x_l, x_r, y_t, y_b = 130, 1460, 100, 780
d2.line([x_l, y_b, x_r, y_b], fill=(90,90,90), width=3)
d2.line([x_l, y_t, x_l, y_b], fill=(90,90,90), width=3)
for yr in [2015, 2018, 2021, 2024, 2027, 2030]:
    x = x_l + (yr-2015)/(2030-2015)*(x_r-x_l)
    d2.line([x, y_b, x, y_b+8], fill=(90,90,90), width=2)
    d2.text((x, y_b+26), str(yr), font=f_s, fill=(90,90,90), anchor='mm')
d2.text((x_l-40, (y_t+y_b)/2), '价\n值\n重\n心', font=f_m, fill=(90,90,90), anchor='mm')

def px(yr): return x_l + (yr-2015)/(2030-2015)*(x_r-x_l)
def py(v): return y_b - v/100*(y_b-y_t-20)

# 五条价值曲线
curves = [
    ('存储与计算集成', [(2015,80),(2018,92),(2021,88),(2024,62),(2027,40),(2030,28)], (150,150,150)),
    ('ETL/批加工管道', [(2015,75),(2018,90),(2021,70),(2024,38),(2027,20),(2030,12)], (185,120,60)),
    ('数据治理/资产目录', [(2015,35),(2018,55),(2021,72),(2024,80),(2027,84),(2030,82)], (37,84,160)),
    ('语义层/本体', [(2015,8),(2018,12),(2021,22),(2024,48),(2027,74),(2030,88)], (0,130,65)),
    ('AI 智能供给（Agent 编排/推理）', [(2015,2),(2018,4),(2021,10),(2024,36),(2027,66),(2030,85)], (160,60,150)),
]
for name, pts, col in curves:
    xy = [(px(a), py(b)) for a, b in pts]
    d2.line(xy, fill=col, width=4)
    for p in xy:
        d2.ellipse([p[0]-4, p[1]-4, p[0]+4, p[1]+4], fill=col)
    d2.text((xy[-1][0]-14, xy[-1][1]), name, font=f_s, fill=col, anchor='rm')

# 关键交叉点标注
d2.ellipse([px(2024)-8, py(48)-8, px(2024)+8, py(48)+8], outline=(200,30,30), width=3)
d2.text((px(2024), py(48)-26), '2024 语义层反超 ETL\n（Gartner 宣判点）', font=f_s, fill=(180,20,20), anchor='mm', align='center')

# 三个时代分区注释
for x1, x2, label, col in [(x_l, px(2020), '复用降本期（2015-2020）\n价值=省钱：一次建设多方复用', (140,140,140)),
                            (px(2020), px(2026), '治理信任期（2020-2026）\n价值=可信：AI供数的质量口径', (37,84,160)),
                            (px(2026), x_r, '语义协议期（2026-2030，预测）\n价值=连接：语义契约的网络效应', (0,130,65))]:
    d2.line([x1, y_t+30, x2, y_t+30], fill=col, width=3)
    d2.text(((x1+x2)/2, y_t+62), label, font=f_xs, fill=col, anchor='mm', align='center')

d2.text((W2/2, 890), '曲线为价值重心示意（基于 Gartner 成熟度曲线与厂商动向定性刻画，非市场规模数据）；2030 段为预测',
        font=f_xs, fill=(110,110,110), anchor='mm')
img2.save('/workspace/AI数据资产目录研究成果/百丽数据目录优化/word工程_AI时代数据中台演变研究/build/fig_value_curves.png', dpi=(200,200))
print('图2完成', img2.size)
