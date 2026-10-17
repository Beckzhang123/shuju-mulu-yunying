# -*- coding: utf-8 -*-
"""Read saved PPTX in a separate Python process via WPS; do not modify it.
Exit 0 means stated mechanical checks only, never aesthetic/user acceptance.
Requires pywin32 and Pillow in the isolated environment.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_get(obj, attr):
    try:
        for item in attr.split('.'):
            obj = getattr(obj, item)
        return obj, None
    except Exception as exc:
        return None, type(exc).__name__


def bounds_check(shape, tolerance=.5):
    tr = shape.TextFrame.TextRange
    rect = [float(shape.Left), float(shape.Top), float(shape.Width), float(shape.Height)]
    bounds = [float(tr.BoundLeft), float(tr.BoundTop), float(tr.BoundWidth), float(tr.BoundHeight)]
    if not all(math.isfinite(n) for n in rect + bounds):
        raise ValueError('无效文字边界')
    outside = (bounds[0] < rect[0] - tolerance or bounds[1] < rect[1] - tolerance or
               bounds[0] + bounds[2] > rect[0] + rect[2] + tolerance or
               bounds[1] + bounds[3] > rect[1] + rect[3] + tolerance)
    return {'id': int(shape.Id), 'name': str(shape.Name), 'text': str(tr.Text),
            'shape_pt': rect, 'text_bound_pt': bounds, 'overflow': outside}


def inspect(path, page, out_dir, required=(), reference=None):
    # Import lazily so --help is usable without launching the application.
    import pythoncom
    import win32com.client as win32
    from PIL import Image, ImageChops
    path, out_dir = Path(path).resolve(), Path(out_dir).resolve()
    if not path.is_file() or not out_dir.is_dir() or path.suffix.lower() != '.pptx':
        raise ValueError('需要已有PPTX与已有输出目录')
    if type(page) is not int or page < 1:
        raise ValueError('页码必须为1-based正整数')
    if reference and not Path(reference).is_file():
        raise ValueError('指定参考图不存在')
    images = [out_dir / f'page_{page:02d}_{kind}.png' for kind in ('color', 'gray', 'thumbnail')]
    if any(p.exists() for p in images):
        raise ValueError('输出图像已存在，使用新的检查目录')
    before = digest(path)
    pythoncom.CoInitialize()
    app = win32.Dispatch('kwpp.Application')
    engine = str(app.Path)
    if 'wps' not in engine.lower():
        raise RuntimeError('应用安装路径未识别为WPS')
    existing = None
    for i in range(1, app.Presentations.Count + 1):
        candidate = app.Presentations(i)
        if str(candidate.FullName).casefold() == str(path).casefold():
            existing = candidate
            break
    if existing is not None:
        # Do not pretend a reused (possibly unsaved) document is a saved-file reopen.
        raise RuntimeError('目标已经在WPS打开。不要关闭用户文档；改用已核哈希的工作区副本执行保存回读')
    app.Presentations.Open(str(path), ReadOnly=True, WithWindow=False)
    deck = None
    for i in range(1, app.Presentations.Count + 1):
        candidate = app.Presentations(i)
        if str(candidate.FullName).casefold() == str(path).casefold():
            deck = candidate
            break
    if deck is None:
        raise RuntimeError('打开后无法按FullName定位演示文稿')
    text_rows, links, errors, groups, rotated = [], [], [], [], []
    try:
        if page > deck.Slides.Count:
            raise ValueError('页码超出范围')
        slide = deck.Slides(page)
        page_count = int(deck.Slides.Count)
        shape_count = int(slide.Shapes.Count)
        for i in range(1, shape_count + 1):
            s = slide.Shapes(i)
            name = str(s.Name)
            if int(s.Type) == 6:
                groups.append(name)
                continue
            rotation, err = safe_get(s, 'Rotation')
            if err:
                errors.append({'name': name, 'field': 'Rotation', 'error': err})
            try:
                if s.HasTextFrame and s.TextFrame.HasText:
                    if rotation is None or abs(float(rotation) % 360) > .001:
                        rotated.append(name)
                    else:
                        text_rows.append(bounds_check(s))
                if s.Connector == -1:
                    f = s.ConnectorFormat
                    links.append({'name': name, 'begin_bound': bool(f.BeginConnected),
                                  'end_bound': bool(f.EndConnected),
                                  'begin_id': int(f.BeginConnectedShape.Id) if f.BeginConnected else None,
                                  'end_id': int(f.EndConnectedShape.Id) if f.EndConnected else None})
            except Exception as exc:
                errors.append({'name': name, 'field': 'text_or_connector', 'error': type(exc).__name__})
        width = 1920
        height = round(width * float(deck.PageSetup.SlideHeight) / float(deck.PageSetup.SlideWidth))
        slide.Export(str(images[0]), 'PNG', width, height)
    finally:
        # Close only the document opened by this invocation. No app access after this.
        deck.Close()
    image = Image.open(images[0]).convert('RGB')
    image.convert('L').save(images[1])
    image.resize((640, round(image.height * 640 / image.width))).save(images[2])
    lookup = {x['name']: x for x in links}
    missing = [name for name in required if name not in lookup]
    unbound = [name for name in required if name in lookup and not (lookup[name]['begin_bound'] and lookup[name]['end_bound'])]
    match = None
    if reference:
        ref = Image.open(reference).convert('RGB')
        match = ref.size == image.size and ImageChops.difference(ref, image).getbbox() is None
    overflow = [r['name'] for r in text_rows if r['overflow']]
    unchanged = digest(path) == before
    failed = bool(overflow or missing or unbound or not unchanged or match is False)
    unresolved = bool(errors or groups or rotated)
    return {'status': 'FAIL' if failed else ('PARTIAL_MECHANICAL_CHECK' if unresolved else 'PASS_MECHANICAL_ONLY'),
            'source': str(path), 'source_sha256': before, 'source_unchanged': unchanged,
            'engine_path': engine, 'saved_file_reopened': True, 'page': page, 'page_count': page_count,
            'top_level_shapes': shape_count, 'text_checks': text_rows, 'text_overflows': overflow,
            'connectors': links, 'required_semantic_links': list(required),
            'missing_semantic_links': missing, 'unbound_semantic_links': unbound,
            'group_text_not_checked': groups, 'rotated_text_not_checked': rotated, 'property_errors': errors,
            'reference_exact_pixels': match, 'renders': [str(p) for p in images],
            'limitations': ['仅检查指定页及顶层非旋转文字', '组内及旋转文字须另作坐标验证',
                            '不检查所有对象互相遮挡', '无参考图时不声称逐像素一致',
                            '图标线段与业务关系必须分开，只验证显式指定的语义连线'],
            'visual_review': 'NOT_EXECUTED_BY_SCRIPT', 'user_acceptance': 'UNKNOWN'}


def main():
    ap = argparse.ArgumentParser(description='以独立进程只读回看保存文件，输出彩色/灰度/缩略图和机械检查')
    ap.add_argument('--source', required=True)
    ap.add_argument('--page', type=int, default=1)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--reference-image')
    ap.add_argument('--semantic-link', action='append', default=[])
    args = ap.parse_args()
    report = Path(args.report).resolve()
    if report.exists() or not report.parent.is_dir() or report == Path(args.source).resolve():
        raise ValueError('报告必须为已存在目录中的独立新文件')
    result = inspect(args.source, args.page, args.out_dir, args.semantic_link, args.reference_image)
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps({k: v for k, v in result.items() if k not in ('text_checks', 'connectors')}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['status'] == 'PASS_MECHANICAL_ONLY' else 2)

if __name__ == '__main__':
    main()
