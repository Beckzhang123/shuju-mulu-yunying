# -*- coding: utf-8 -*-
"""Repair explicitly named native PPTX fills/effects; never overwrite the input.
Requires lxml. Does not call WPS, flatten shapes, or prove rendered appearance.
"""
import argparse
import hashlib
import json
import math
import posixpath
import re
import zipfile
from pathlib import Path
from lxml import etree as E

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
A = '{' + NS['a'] + '}'
R = '{' + NS['r'] + '}'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def color(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9A-Fa-f]{6}', value):
        raise ValueError('颜色必须为六位RGB，不含#')
    return value.upper()


def number(value, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError('数值超出允许范围')
    return value


def part_order(payload):
    """Resolve actual slide order; slideN.xml names are not page indices."""
    rel = E.fromstring(payload['ppt/_rels/presentation.xml.rels'])
    targets = {e.get('Id'): posixpath.normpath(posixpath.join('ppt', e.get('Target')))
               for e in rel if e.get('Type', '').endswith('/slide') and e.get('TargetMode') != 'External'}
    root = E.fromstring(payload['ppt/presentation.xml'])
    return [targets[e.get(R + 'id')] for e in root.findall('p:sldIdLst/p:sldId', NS)]


def insert_before_tags(parent, element, tags):
    index = next((i for i, child in enumerate(parent) if E.QName(child).localname in tags), len(parent))
    parent.insert(index, element)


def apply_gradient(sp, spec):
    start, end = color(spec['start']), color(spec['end'])
    angle = number(spec.get('angle_deg', 0), 0, 360)
    for child in list(sp):
        if E.QName(child).localname in {'solidFill', 'noFill', 'gradFill', 'pattFill', 'blipFill', 'grpFill'}:
            sp.remove(child)
    grad = E.Element(A + 'gradFill', rotWithShape='1')
    stops = E.SubElement(grad, A + 'gsLst')
    for pos, rgb in [('0', start), ('100000', end)]:
        stop = E.SubElement(stops, A + 'gs', pos=pos)
        E.SubElement(stop, A + 'srgbClr', val=rgb)
    E.SubElement(grad, A + 'lin', ang=str(round((angle % 360) * 60000)), scaled='1')
    insert_before_tags(sp, grad, {'ln', 'effectLst', 'effectDag', 'scene3d', 'sp3d', 'extLst'})


def apply_shadow(sp, spec):
    # Refuse a complex effect graph instead of silently destroying it.
    if sp.find('a:effectDag', NS) is not None:
        raise ValueError('目标使用复杂效果图，不能用此修复器替代')
    rgb = color(spec['color'])
    opacity = number(spec.get('opacity', .11), 0, 1)
    blur = number(spec.get('blur_pt', 4), 0, 100)
    distance = number(spec.get('distance_pt', 1.5), 0, 100)
    direction = number(spec.get('direction_deg', 90), 0, 360)
    effect = sp.find('a:effectLst', NS)
    if effect is None:
        effect = E.Element(A + 'effectLst')
        insert_before_tags(sp, effect, {'scene3d', 'sp3d', 'extLst'})
    for old in effect.findall('a:outerShdw', NS):
        effect.remove(old)
    shadow = E.SubElement(effect, A + 'outerShdw', blurRad=str(round(blur * 12700)),
                          dist=str(round(distance * 12700)), dir=str(round((direction % 360) * 60000)),
                          sx='100000', sy='100000', algn='ctr', rotWithShape='0')
    clr = E.SubElement(shadow, A + 'srgbClr', val=rgb)
    E.SubElement(clr, A + 'alpha', val=str(round(opacity * 100000)))
    # Clear only shadow entries in hiddenEffects; retain unrelated metadata/effects.
    for hidden in sp.xpath('./a:extLst/a:ext/*[local-name()="hiddenEffects"]', namespaces=NS):
        for old in hidden.findall('.//a:outerShdw', NS):
            old.getparent().remove(old)


def repair(source, output, spec):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or output.exists():
        raise ValueError('仅允许另存为不存在的新文件，不覆盖源文件或既有稿件')
    if not source.is_file() or source.suffix.lower() != '.pptx' or output.suffix.lower() != '.pptx':
        raise ValueError('输入和输出必须是本地PPTX')
    if not output.parent.is_dir():
        raise ValueError('输出父目录不存在')
    if not isinstance(spec, dict) or not isinstance(spec.get('targets'), list) or not spec['targets']:
        raise ValueError('配置必须提供非空targets数组')
    before = digest(source)
    with zipfile.ZipFile(source) as z:
        payload = {name: z.read(name) for name in z.namelist()}
    original = dict(payload)
    pages = part_order(payload)
    roots, changed, seen = {}, [], set()
    for target in spec['targets']:
        page, name = target.get('page'), target.get('name')
        if type(page) is not int or not 1 <= page <= len(pages) or not isinstance(name, str) or not name:
            raise ValueError('page必须为1-based有效页码，name必须为非空对象名')
        if (page, name) in seen:
            raise ValueError('同一对象重复配置')
        seen.add((page, name))
        if not any(k in target for k in ('gradient', 'shadow')):
            raise ValueError('目标未提供gradient或shadow')
        part = pages[page - 1]
        root = roots.setdefault(part, E.fromstring(payload[part]))
        matches = [s for s in root.findall('.//p:sp', NS)
                   if s.find('p:nvSpPr/p:cNvPr', NS) is not None and s.find('p:nvSpPr/p:cNvPr', NS).get('name') == name]
        if len(matches) != 1:
            raise ValueError('对象名不存在或不唯一: ' + name)
        sp = matches[0].find('p:spPr', NS)
        if sp is None:
            raise ValueError('目标无原生形状属性')
        if 'gradient' in target:
            apply_gradient(sp, target['gradient'])
        if 'shadow' in target:
            apply_shadow(sp, target['shadow'])
        changed.append({'page': page, 'name': name, 'part': part,
                        'properties': [k for k in ('gradient', 'shadow') if k in target]})
    for part, root in roots.items():
        payload[part] = E.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED) as z:
        for name, data in payload.items():
            z.writestr(name, data)
    with zipfile.ZipFile(output) as z:
        intact = all(z.read(k) == v for k, v in original.items() if k not in roots)
        assert intact and z.testzip() is None
    assert digest(source) == before
    return {'status': 'PATCHED_NOT_RENDER_VERIFIED', 'source_sha256': before,
            'output_sha256': digest(output), 'output': str(output), 'targets': changed,
            'source_unchanged': True, 'untargeted_parts_byte_identical': intact,
            'requires': '另起进程运行wps_saved_readback.py，并对照实际渲染检查效果；不自动认证审美'}


def main():
    ap = argparse.ArgumentParser(description='按页码及唯一对象名修复原生渐变/阴影，始终另存')
    ap.add_argument('--source', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--report', required=True)
    args = ap.parse_args()
    report = Path(args.report).resolve()
    if report.exists() or not report.parent.is_dir() or report in {Path(args.source).resolve(), Path(args.output).resolve(), Path(args.spec).resolve()}:
        raise ValueError('报告必须为已存在目录中的独立新文件')
    result = repair(args.source, args.output, json.loads(Path(args.spec).read_text(encoding='utf8')))
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
