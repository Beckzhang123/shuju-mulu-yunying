# -*- coding: utf-8 -*-
"""p12 复刻构建脚本（复原模式）——四代理协议 G4 原生实现。
构建规则依据：Kimi 视觉语义行动手册 §3 图式配方A（p12 双路汇聚与跨阶段回馈）：
  1. 阶段导航层 168-171（homePlate+chevron，00B050，3D材质按源复原）
  2. 双来源拆开（业务/系统盘点两列容器）
  3. 汇聚结构（3.1/3.2→3.3，219/222 相向）
  4. 保留回馈通道（208/212 → 2.3 跨列向左）
  5. 动作与成果角色区分（灰蓝输出框 202-209）
  6. 范围线独立（258/260 无绑定，L1-L3/L1-L5 跨度）
  7. D 边 232：仅起点绑定复原（end 不绑，视觉指向保持）
数据源：源读取器（地面真值）——几何/填充/效果/txBody 全保真注入。
"""
import sys, copy, hashlib
from pathlib import Path
from lxml import etree
sys.path.insert(0, str(Path(__file__).parent))
from 源读取器 import SourceReader, A_NS, P_NS
from 注入工具 import strip_style, source_style_xml, inject_multi, inject_txbody, bind_connector, _spPr
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

BASE = Path(__file__).parent.parent
SRC = BASE/'evidence/源副本_锁定.pptx'
WORK = BASE/'build'

# 依 A/B 证据的 p12 构建清单分类（id → 类别）
CATS = {
    'title':   [166],
    'stage':   [167, 168, 169, 170, 171],           # 阶段条+底衬（167=圆角底块）
    'prep':    [172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184],  # 准备区双列
    'l2col':   [185, 186, 187],                      # 2.1/2.2/2.3
    'l3col':   [188, 189, 190],                      # 3.1/3.3/3.2
    'l4col':   [191, 192, 193, 194, 195],            # 4.1~4.5
    'outputs': [196, 202, 204, 205, 206, 207, 209, 210],  # 输出框（196=L2主题域 210=正向设计注）
    'notes':   [211],                                 # 游离注释（归属歧义，按源位置复原）
    'ranges':  [258, 259, 260, 262],                  # 范围线+标签（无绑定复原）
    'group':   [275],                                 # 组合 274（含272/274连接）
    # 连接器：键=id 值=(begin,end) 真绑定复原；None=按源保持
}
# 连接器绑定表（A 实测；232 终点 None 为 D 边证据保留）
CXN_BIND = {
    197:(173,188), 198:(172,185), 199:(174,194), 200:(189,191), 201:(None,186),
    203:(186,187), 208:(188,187), 212:(190,187), 217:(174,190), 219:(188,189),
    222:(190,189), 232:(191,None), 234:(193,192), 241:(192,194), 246:(194,195),
    270:(None,None), 272:(None,None), 274:(None,None),  # 270/272/274 无绑定（272/274在组内）
    258:(None,None), 260:(None,None),
}
ALL_CXN = sorted(CXN_BIND)

PRST_MAP = {'homePlate': MSO_SHAPE.PENTAGON, 'chevron': MSO_SHAPE.CHEVRON,
            'roundRect': MSO_SHAPE.ROUNDED_RECTANGLE, 'rect': MSO_SHAPE.RECTANGLE,
            'line': None, 'bentConnector3': MSO_CONNECTOR.ELBOW, 'bentConnector4': MSO_CONNECTOR.ELBOW,
            'straightConnector1': MSO_CONNECTOR.STRAIGHT}

def build_p12(sr, tgt_slide, id_map):
    """按 spTree 文档序复原全部对象。id_map: 源id → 新id（供真绑定重指）。"""
    src_objs = sr.by_id(11)
    order = [sh for sh, d, p in sr.objects(11)]  # 文档序=Z序
    id_map = {}
    made = {'shape':0, 'connector':0, 'group':0}
    # 第一遍：非连接器非组（形状+文字）
    # 第二遍：连接器（需端点新 id）
    # 组（275 含 272/274）：组内连接线以普通线复原位置（组展开重建复杂度高，视觉保真即可——记入复刻说明）
    for sh in order:
        sid = sh.shape_id
        tag = etree.QName(sh._element).localname
        if sid == 275:  # 组容器：记录后跳过（组内 272/274 已按独立对象处理？组内对象在 objects() 已展开）
            continue
        if tag == 'cxnSp':
            continue
        prst = None
        prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
        if prstEl is not None: prst = prstEl.get('prst')
        g = sr.geo(sh)
        if prst and prst in PRST_MAP and PRST_MAP[prst] is not None:
            mso = PRST_MAP[prst]
            if prst.startswith('bent') or prst == 'line':
                ns = tgt_slide.shapes.add_connector(MSO_CONNECTOR.ELBOW, Pt(g['x']), Pt(g['y']), Pt(g['x']+g['w']), Pt(g['y']+g['h']))
            else:
                ns = tgt_slide.shapes.add_shape(mso, Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
        elif tag == 'pic':
            continue  # p12 无图片（A 实测 0）
        else:
            ns = tgt_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
        ns.name = f'复刻_{sh.name}'
        ns.rotation = g.get('rot') or 0
        strip_style(ns, source_style_xml(sh))
        # 样式保真注入：填充→描边→效果→3D→txBody
        inject_multi(ns, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh),
                     effect_xml=sr.effect_xml(sh), scene3d=sr.scene3d_xml(sh))
        inject_txbody(ns, sr.body_xml(sh))
        # 几何修正：源 xfrm 可能带 flip
        src_xfrm = sh._element.find(f'.//{{{A_NS}}}xfrm')
        if src_xfrm is not None and (src_xfrm.get('flipH') or src_xfrm.get('flipV')):
            nx = _spPr(ns).find(f'{{{A_NS}}}xfrm')
            if src_xfrm.get('flipH'): nx.set('flipH','1')
            if src_xfrm.get('flipV'): nx.set('flipV','1')
        id_map[sid] = ns.shape_id
        made['shape'] += 1
    # 连接器
    for sh in order:
        sid = sh.shape_id
        if etree.QName(sh._element).localname != 'cxnSp': continue
        if sid in (272, 274):  # 组内连接线：以独立线复原几何（视觉保真）
            pass
        g = sr.geo(sh)
        prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
        prst = prstEl.get('prst') if prstEl is not None else 'straightConnector1'
        ctype = {'bentConnector3': MSO_CONNECTOR.ELBOW, 'bentConnector4': MSO_CONNECTOR.ELBOW,
                 'curvedConnector3': MSO_CONNECTOR.CURVE}.get(prst, MSO_CONNECTOR.STRAIGHT)
        nc = tgt_slide.shapes.add_connector(ctype, Pt(g['x']), Pt(g['y']), Pt(g['x']+g['w']), Pt(g['y']+g['h']))
        nc.name = f'复刻_{sh.name}'
        strip_style(nc, source_style_xml(sh))
        inject_multi(nc, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh))
        # 真绑定：按绑定表（源绑定→新id重指；D边按源保持单端）
        b, e = CXN_BIND.get(sid, (None, None))
        bind_connector(nc, id_map.get(b) if b else None, id_map.get(e) if e else None)
        # 箭头端型按源 ln 复原（注入的 ln_xml 已含 headEnd/tailEnd，无需另设）
        # flip 复原
        src_xfrm = sh._element.find(f'.//{{{A_NS}}}xfrm')
        if src_xfrm is not None and (src_xfrm.get('flipH') or src_xfrm.get('flipV')):
            nx = _spPr(nc).find(f'{{{A_NS}}}xfrm')
            if nx is not None:
                if src_xfrm.get('flipH'): nx.set('flipH','1')
                if src_xfrm.get('flipV'): nx.set('flipV','1')
        id_map[sid] = nc.shape_id
        made['connector'] += 1
    return made, id_map

if __name__ == '__main__':
    sr = SourceReader(str(SRC))
    # 在底稿副本上：p12 后插入复刻页（同版式），构建后另存
    import shutil
    work_file = WORK/'复刻工作稿_p12.pptx'
    shutil.copy(WORK/'制作底稿_4页_字节保真.pptx', work_file)
    prs = Presentation(str(work_file))
    src_slide = list(prs.slides)[0]
    layout = src_slide.slide_layout
    new_slide = prs.slides.add_slide(layout)
    # v2.3.1 纪律：add_slide 后清除全部占位符（标题走 txBody 搬运的复刻对象）
    for ph in list(new_slide.shapes):
        if ph.is_placeholder:
            ph._element.getparent().remove(ph._element)
    made, id_map = build_p12(sr, new_slide, {})
    print(f'p12 复刻构建: {made}')
    print(f'id 映射样例: 168→{id_map.get(168)}, 174→{id_map.get(174)}, 190→{id_map.get(190)}, 217→{id_map.get(217)}, 232→{id_map.get(232)}')
    prs.save(str(work_file))
    print('已保存:', work_file)
