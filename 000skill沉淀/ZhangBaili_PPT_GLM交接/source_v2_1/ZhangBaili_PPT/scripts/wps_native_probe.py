# -*- coding: utf-8 -*-
"""WPS-only read-only design evidence. Native values are API values, not rendered pixels.
Source documents are never saved; existing sessions are never closed or Quit.
"""
import argparse, collections, datetime, hashlib, json, os
from pathlib import Path
import win32com.client as win32

ERRORS = collections.Counter()
ERROR_EXAMPLES = {}
CONTEXT = ''

def get(obj, path):
    try:
        value = obj
        for k in path.split('.'):
            value = getattr(value, k)
        if isinstance(value, float):
            return round(value, 6)
        if isinstance(value, (str, bool, int)) or value is None:
            return value
        return str(value)
    except Exception as e:
        key = path + ':' + type(e).__name__
        ERRORS[key] += 1
        ERROR_EXAMPLES.setdefault(key, {'context': CONTEXT, 'detail': str(e)[:300]})
        return None

def props(obj, paths):
    return {p: get(obj, p) for p in paths.split()}

def color(obj):
    d = props(obj, 'Type RGB ObjectThemeColor SchemeColor Brightness TintAndShade')
    v = d.get('RGB')
    d['rgb_hex'] = '#%02X%02X%02X' % (v & 255, (v >> 8) & 255, (v >> 16) & 255) if isinstance(v, int) and v >= 0 else None
    return d

def fill(obj):
    d = props(obj, 'Visible Type Transparency GradientStyle GradientVariant GradientDegree GradientAngle PresetGradientType Pattern')
    try: d['fore'] = color(obj.ForeColor)
    except Exception: d['fore'] = None
    try: d['back'] = color(obj.BackColor)
    except Exception: d['back'] = None
    if d['Type'] == 3:
        try:
            d['stops'] = [dict(props(obj.GradientStops(i), 'Position Transparency'), color=color(obj.GradientStops(i).Color)) for i in range(1, obj.GradientStops.Count + 1)]
        except Exception as e: d['stops_error'] = str(e)
    return d

def color_at(obj, path):
    try:
        v = obj
        for k in path.split('.'): v = getattr(v, k)
        return color(v)
    except Exception as e:
        key = path + ':' + type(e).__name__
        ERRORS[key] += 1
        ERROR_EXAMPLES.setdefault(key, {'context': CONTEXT, 'detail': str(e)[:300]})
        return {'rgb_hex': None, 'property_error': str(e)}

def effect_props(obj, path, fields):
    try:
        v = obj
        for k in path.split('.'): v = getattr(v, k)
        return props(v, fields)
    except Exception as e:
        key = path + ':' + type(e).__name__
        ERRORS[key] += 1
        ERROR_EXAMPLES.setdefault(key, {'context': CONTEXT, 'detail': str(e)[:300]})
        return {'property_error': str(e)}

def font(obj):
    d = props(obj, 'Name NameFarEast NameAscii NameComplexScript Size Bold Italic Underline Shadow Emboss BaselineOffset')
    try: d['color'] = color(obj.Color)
    except Exception: d['color'] = None
    return d

def text(shape):
    if get(shape, 'HasTextFrame') != -1: return None
    tf = shape.TextFrame
    d = props(tf, 'HasText MarginLeft MarginRight MarginTop MarginBottom VerticalAnchor WordWrap AutoSize Orientation')
    if not d['HasText']: return d
    tr = tf.TextRange
    d['text'] = str(tr.Text)
    d['bounds_pt'] = props(tr, 'BoundLeft BoundTop BoundWidth BoundHeight')
    d['font'] = font(tr.Font)
    d['paragraph_format'] = props(tr.ParagraphFormat, 'Alignment SpaceBefore SpaceAfter SpaceWithin LineRuleBefore LineRuleAfter LineRuleWithin BaseLineAlignment')
    d['runs'] = []
    try:
        runs = tr.Runs()
        for i in range(1, runs.Count + 1):
            r = tr.Runs(i, 1)
            d['runs'].append({'text': str(r.Text), 'start': get(r, 'Start'), 'length': get(r, 'Length'), 'font': font(r.Font)})
    except Exception as e: d['runs_error'] = str(e)
    d['paragraphs'] = []
    try:
        for i in range(1, tr.Paragraphs().Count + 1):
            p = tr.Paragraphs(i, 1)
            d['paragraphs'].append({'text': str(p.Text), 'indent': get(p, 'IndentLevel'), 'format': props(p.ParagraphFormat, 'Alignment SpaceBefore SpaceAfter SpaceWithin'), 'bullet': props(p.ParagraphFormat.Bullet, 'Visible Type Character StartValue RelativeSize UseTextColor UseTextFont')})
    except Exception as e: d['paragraphs_error'] = str(e)
    return d

def shape_record(sh, path, z):
    global CONTEXT
    CONTEXT = path
    d = props(sh, 'Id Name Type AutoShapeType Visible Left Top Width Height Rotation HorizontalFlip VerticalFlip ZOrderPosition AlternativeText Title HasTable HasChart HasTextFrame Connector')
    d['path'] = path
    d['index_in_collection'] = z
    d['coordinate_unit'] = 'pt (native API, group coordinate interpretation requires OOXML transform crosscheck)'
    for key, fn in [('fill', lambda: fill(sh.Fill)), ('text', lambda: text(sh))]:
        try: d[key] = fn()
        except Exception as e: d[key] = {'error': str(e)}
    d['line'] = effect_props(sh, 'Line', 'Visible Weight Transparency DashStyle Style BeginArrowheadStyle EndArrowheadStyle BeginArrowheadLength EndArrowheadLength BeginArrowheadWidth EndArrowheadWidth')
    d['line']['fore'] = color_at(sh, 'Line.ForeColor')
    d['shadow'] = effect_props(sh, 'Shadow', 'Visible Type Style Blur OffsetX OffsetY Transparency Size RotateWithShape')
    d['shadow']['fore'] = color_at(sh, 'Shadow.ForeColor')
    d['three_d'] = effect_props(sh, 'ThreeD', 'Visible Depth ExtrusionDirection Perspective RotationX RotationY RotationZ PresetCamera PresetLighting PresetLightingDirection PresetLightingSoftness PresetMaterial BevelTopType BevelTopInset BevelTopDepth BevelBottomType BevelBottomInset BevelBottomDepth ContourWidth LightAngle Z')
    d['glow'] = effect_props(sh, 'Glow', 'Radius Transparency')
    d['glow']['color'] = color_at(sh, 'Glow.Color')
    d['soft_edge'] = get(sh, 'SoftEdge.Radius')
    d['reflection'] = effect_props(sh, 'Reflection', 'Type Transparency Size Blur Offset')
    try: d['adjustments'] = [float(sh.Adjustments(i)) for i in range(1, sh.Adjustments.Count + 1)]
    except Exception as e: d['adjustments_error'] = str(e)
    if d['Connector'] == -1:
        cf = sh.ConnectorFormat
        d['connection'] = props(cf, 'Type BeginConnected EndConnected BeginConnectionSite EndConnectionSite')
        for side in ('Begin', 'End'):
            if d['connection'].get(side+'Connected') == -1:
                d['connection'][side+'ShapeId'] = get(cf, side+'ConnectedShape.Id')
                d['connection'][side+'ShapeName'] = get(cf, side+'ConnectedShape.Name')
    if d['Type'] == 6:
        d['children'] = [shape_record(sh.GroupItems(i), path + '/' + str(sh.GroupItems(i).Id), i) for i in range(1, sh.GroupItems.Count + 1)]
    if d['Type'] in (11, 13):
        d['picture'] = props(sh.PictureFormat, 'CropLeft CropTop CropRight CropBottom Brightness Contrast ColorType TransparentBackground')
    if d['Type'] == 14:
        d['placeholder'] = props(sh.PlaceholderFormat, 'Type')
    if d['HasTable'] == -1:
        tb = sh.Table
        d['table'] = {'rows': tb.Rows.Count, 'columns': tb.Columns.Count, 'cells': []}
        for r in range(1, tb.Rows.Count + 1):
            for c in range(1, tb.Columns.Count + 1):
                cell = tb.Cell(r, c)
                d['table']['cells'].append({'r': r, 'c': c, 'text': text(cell.Shape), 'fill': fill(cell.Shape.Fill)})
    if d['HasChart'] == -1:
        d['chart'] = props(sh.Chart, 'ChartType HasTitle HasLegend')
    return d

def flat(seq):
    for d in seq:
        yield d
        yield from flat(d.get('children', []))

def collection(sl, prefix):
    return [shape_record(sl.Shapes(i), prefix + '/' + str(sl.Shapes(i).Id), i) for i in range(1, sl.Shapes.Count + 1)]

def type_library(app):
    result = {'enums': {}, 'source': 'WPS registered COM type library'}
    try:
        ti = app._oleobj_.GetTypeInfo()
        lib, index = ti.GetContainingTypeLib()
        result['name'] = lib.GetDocumentation(-1)[0]
        result['attributes'] = str(lib.GetLibAttr())
        for i in range(lib.GetTypeInfoCount()):
            t = lib.GetTypeInfo(i)
            attr = t.GetTypeAttr()
            if attr.typekind != 0: continue
            name = lib.GetDocumentation(i)[0]
            if not any(k.lower() in name.lower() for k in ('shape', 'bevel', 'material', 'light', 'camera', 'fill', 'gradient', 'arrow', 'shadow', 'triState')): continue
            e = {}
            for j in range(attr.cVars):
                v = t.GetVarDesc(j)
                e[t.GetNames(v.memid)[0]] = v.value
            result['enums'][name] = e
    except Exception as e: result['error'] = str(e)
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source'); ap.add_argument('--out', required=True)
    ap.add_argument('--pages', default=''); ap.add_argument('--render-dir')
    ap.add_argument('--masters', action='store_true')
    ap.add_argument('--masters-only', action='store_true')
    ap.add_argument('--resume', action='store_true')
    args = ap.parse_args()
    src = str(Path(args.source).resolve())
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(src).read_bytes()).hexdigest()
    app = win32.Dispatch('kwpp.Application')
    session = props(app, 'Name Version Path Build')
    session['HWND'] = None
    session['HWND_note'] = '窗口句柄不是本次证据，避免把绑定方法字符串伪装为句柄'
    if 'wps' not in (session.get('Path') or '').lower(): raise RuntimeError('未确认到WPS程序目录，停止以免混用引擎')
    pres = None; owned = False
    before = []
    for i in range(1, app.Presentations.Count + 1):
        p = app.Presentations(i)
        before.append({'path': p.FullName, 'saved': p.Saved})
        if os.path.normcase(p.FullName) == os.path.normcase(src): pres = p
    if pres is None:
        pres = app.Presentations.Open(src, ReadOnly=True, WithWindow=False)
        owned = True
    result = {'schema': 'wps-native-evidence-v2', 'source': src, 'sha256': digest, 'captured': datetime.datetime.now().isoformat(), 'engine': session, 'session_before': before, 'opened_readonly_by_probe': owned, 'units': 'pt', 'slide_size': props(pres.PageSetup, 'SlideWidth SlideHeight'), 'slide_count': pres.Slides.Count, 'type_library': type_library(app), 'slides': [], 'masters': []}
    selected = ([] if args.masters_only else ([int(x) for x in args.pages.split(',')] if args.pages else list(range(1, pres.Slides.Count + 1))))
    if args.resume and out.exists():
        old = json.loads(out.read_text(encoding='utf8'))
        if old['sha256'] != digest: raise RuntimeError('源文件改变，拒绝续接旧证据')
        result['slides'] = old.get('slides', [])
        result['read_errors_previous'] = old.get('read_errors', [])
        result['resume_note'] = '之前checkpoint未记录的属性失败计数不能追溯；当前对象值中的null仍保留'
    done = {s['page'] for s in result['slides']}
    try:
        for i in selected:
            if i in done: continue
            sl = pres.Slides(i)
            page = {'page': i, 'native': props(sl, 'SlideID Name Layout FollowMasterBackground DisplayMasterShapes'), 'layout': props(sl.CustomLayout, 'Name Index'), 'design': get(sl, 'Design.Name'), 'background': fill(sl.Background.Fill), 'shapes': collection(sl, 'p'+str(i))}
            try:
                page['animation_count'] = sl.TimeLine.MainSequence.Count
            except Exception as e: page['animation_error'] = str(e)
            if args.render_dir:
                rd = Path(args.render_dir); rd.mkdir(parents=True, exist_ok=True)
                dest = rd / ('p%02d.png' % i)
                sl.Export(str(dest), 'PNG', 1920, 1080)
                page['render'] = str(dest)
            result['slides'].append(page)
            result['read_errors'] = [{'property': k, 'count': v, **ERROR_EXAMPLES[k]} for k,v in ERRORS.most_common()]
            print(json.dumps({'page': i, 'top_level': len(page['shapes']), 'recursive_with_groups': len(list(flat(page['shapes'])))}, ensure_ascii=False), flush=True)
            out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        if args.masters or args.masters_only:
            for di in range(1, pres.Designs.Count + 1):
                des = pres.Designs(di); master = des.SlideMaster
                item = {'design': des.Name, 'shapes': collection(master, 'master'+str(di)), 'background': fill(master.Background.Fill), 'layouts': []}
                for li in range(1, master.CustomLayouts.Count+1):
                    lo = master.CustomLayouts(li)
                    item['layouts'].append({'index': li, 'name': lo.Name, 'shapes': collection(lo, 'master%d/layout%d' % (di,li)), 'background': fill(lo.Background.Fill)})
                result['masters'].append(item)
        result['read_errors'] = [{'property': k, 'count': v, **ERROR_EXAMPLES[k]} for k,v in ERRORS.most_common()]
        result['source_hash_after'] = hashlib.sha256(Path(src).read_bytes()).hexdigest()
        result['complete_requested_pages'] = len(result['slides']) == len(selected)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    finally:
        if owned: pres.Close()
        # Never Quit: WPS can share its process with the user's session.
    print(json.dumps({'saved': str(out), 'pages': len(result['slides']), 'property_read_failures': sum(ERRORS.values()), 'source_unchanged': result.get('source_hash_after') == digest}, ensure_ascii=False), flush=True)
if __name__ == '__main__': main()
