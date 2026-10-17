# -*- coding: utf-8 -*-
"""复刻构建·数据读取层：从源副本按 shape_id 读取对象的地面真值参数。
复刻模式=复原：几何/文字保源，颜色走 A 实测，效果按 A 的 effectLst/scene3d 记录复原。
"""
from pptx import Presentation
from pptx.util import Emu
from lxml import etree

A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P_NS = 'http://schemas.openxmlformats.org/presentationml/2006/main'

class SourceReader:
    """按页索引源对象：几何/文本/字体/填充原始XML/效果原始XML——构建时的地面真值。"""
    def __init__(self, src_path):
        self.prs = Presentation(src_path)
        self.slides = list(self.prs.slides)

    def page(self, idx0):
        return self.slides[idx0]

    def objects(self, idx0):
        """返回该页全部形状（含组内，带 depth/parent），按 spTree 文档序。
        组内成员的 geo() 返回页面绝对坐标（做 chOff/chExt 父组变换）。"""
        out = []
        def walk(shapes, depth=0, parent=None, transforms=None):
            for sh in shapes:
                out.append((sh, depth, parent, transforms or ()))
                if sh.shape_type == 6:
                    # 计算本组的变换链（xfrm: off/ext + chOff/chExt）
                    from pptx.util import Emu
                    gx, gy = Emu(sh.left).pt, Emu(sh.top).pt
                    gw, gh = Emu(sh.width).pt, Emu(sh.height).pt
                    A_ = 'http://schemas.openxmlformats.org/drawingml/2006/main'
                    xf = sh._element.find(f'.//{{{A_}}}xfrm')
                    chOff = xf.find(f'{{{A_}}}chOff') if xf is not None else None
                    chExt = xf.find(f'{{{A_}}}chExt') if xf is not None else None
                    if chOff is not None and chExt is not None:
                        cox, coy = Emu(int(chOff.get('x'))).pt, Emu(int(chOff.get('y'))).pt
                        cw, ch = Emu(int(chExt.get('cx'))).pt, Emu(int(chExt.get('cy'))).pt
                        sx = gw/cw if cw else 1.0
                        sy = gh/ch if ch else 1.0
                        tf = (gx, gy, cox, coy, sx, sy)
                        walk(sh.shapes, depth+1, sh.shape_id, transforms=(transforms or ()) + (tf,))
                    else:
                        walk(sh.shapes, depth+1, sh.shape_id, transforms=transforms)
        walk(self.page(idx0).shapes)
        return out

    def by_id(self, idx0):
        return {t[0].shape_id: t[:3] for t in self.objects(idx0)}

    @staticmethod
    def geo(sh, transforms=()):
        """几何（pt）；组内成员叠加全部父组变换 → 页面绝对坐标。"""
        from pptx.util import Emu
        x, y = Emu(sh.left).pt, Emu(sh.top).pt
        w, h = Emu(sh.width).pt, Emu(sh.height).pt
        for (gx, gy, cox, coy, sx, sy) in reversed(transforms):
            x, y = gx + (x - cox)*sx, gy + (y - coy)*sy
            w, h = w*sx, h*sy
        return {'x': x, 'y': y, 'w': w, 'h': h, 'rot': getattr(sh, 'rotation', 0)}

    @staticmethod
    def text_runs(sh):
        """文字+逐run字体（名/号/色/粗体）——保真复刻文字样式。"""
        if not getattr(sh, 'has_text_frame', False): return []
        runs = []
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                f = r.font
                col = None
                try:
                    if f.color and f.color.type is not None:
                        col = str(f.color.rgb) if f.color.type == 1 else f'theme:{f.color.theme_color}'
                except Exception: pass
                runs.append({'text': r.text, 'name': f.name, 'size': f.size.pt if f.size else None,
                             'bold': f.bold, 'color': col, 'align': str(para.alignment)})
        return runs

    @staticmethod
    def fill_xml(sh):
        """填充原始 XML 字符串（solidFill/gradFill/noFill），供 lxml 原样注入。"""
        spPr = sh._element.find(f'{{{P_NS}}}spPr') if sh._element.tag.startswith(f'{{{P_NS}}}') else sh._element.find(f'{{{A_NS}}}spPr')
        if spPr is None:
            for child in sh._element:
                if etree.QName(child).localname == 'spPr': spPr = child; break
        if spPr is None: return None
        for tag in ('solidFill','gradFill','noFill','blipFill','pattFill','grpFill'):
            el = spPr.find(f'{{{A_NS}}}{tag}')
            if el is not None: return etree.tostring(el)
        return None

    @staticmethod
    def ln_xml(sh):
        """描边原始 XML。"""
        spPr = None
        for child in sh._element:
            if etree.QName(child).localname == 'spPr': spPr = child; break
        if spPr is None: return None
        el = spPr.find(f'{{{A_NS}}}ln')
        return etree.tostring(el) if el is not None else None

    @staticmethod
    def effect_xml(sh):
        """effectLst 原始 XML（阴影/发光等）——Kimi 纪律：按源复原，不发明效果。"""
        spPr = None
        for child in sh._element:
            if etree.QName(child).localname == 'spPr': spPr = child; break
        if spPr is None: return None
        el = spPr.find(f'{{{A_NS}}}effectLst')
        return etree.tostring(el) if el is not None else None

    @staticmethod
    def scene3d_xml(sh):
        """scene3d+sp3d 原始 XML（阶段条材质/光照——Depth=0 非挤出）。"""
        spPr = None
        for child in sh._element:
            if etree.QName(child).localname == 'spPr': spPr = child; break
        if spPr is None: return None
        out = {}
        for tag in ('scene3d','sp3d'):
            el = spPr.find(f'{{{A_NS}}}{tag}')
            if el is not None: out[tag] = etree.tostring(el)
        return out or None

    @staticmethod
    def body_xml(sh):
        """txBody 原始 XML（文字+段落+字号全保真——终极保真通道）。"""
        for child in sh._element:
            if etree.QName(child).localname == 'txBody':
                return etree.tostring(child)
        return None

if __name__ == '__main__':
    sr = SourceReader('/workspace/000百丽知识库/PPT交付/work/复刻_四代理_20261017/evidence/源副本_锁定.pptx')
    # 自检：p12 关键对象读取
    by = sr.by_id(11)
    for sid in (168, 174, 190, 217, 232, 258):
        sh, d, p = by[sid]
        g = sr.geo(sh)
        print(f'id{sid} {sh.name[:16]:16s} x={g["x"]:.0f} y={g["y"]:.0f} w={g["w"]:.0f} h={g["h"]:.0f} '
              f'fill={"有" if sr.fill_xml(sh) else "无"} 效果={"有" if sr.effect_xml(sh) else "无"} 3D={"有" if sr.scene3d_xml(sh) else "无"} 文字={len(sr.text_runs(sh))}run')
