# -*- coding: utf-8 -*-
"""WPS-only effect ablation on a byte-copy of the source, not InsertFromFile.
The prior experiment is retained and invalidated: insertion changed the theme.
Never save the source, close existing user documents, Quit, or kill WPS.
"""
import argparse, json, hashlib, shutil, datetime
from pathlib import Path
import win32com.client as win32
from PIL import Image, ImageChops, ImageStat, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SOURCE = Path(r'C:\Users\15585\Desktop\数据目录方法论.pptx')
RUN = ROOT / 'ablation_v2'
DEST = RUN / '第12页_WPS原生效果对照_保留母版.pptx'
STAGES = (168,169,170,171)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def walk(shapes):
    for i in range(1, shapes.Count + 1):
        s = shapes(i); yield s
        if s.Type == 6: yield from walk(s.GroupItems)

def safe(o, path):
    try:
        for k in path.split('.'): o=getattr(o,k)
        return round(o,5) if isinstance(o,float) else o
    except Exception: return None

def snapshot(sl):
    rows=[]
    for s in walk(sl.Shapes):
        r={k:safe(s,k) for k in ['Id','Type','AutoShapeType','Left','Top','Width','Height','Rotation','Connector']}
        r['text']=str(s.TextFrame.TextRange.Text) if s.HasTextFrame else ''
        r['fill']={k:safe(s,'Fill.'+k) for k in ['Visible','Type','ForeColor.RGB','Transparency']}
        if s.Connector==-1:
            r['connection']={k:safe(s,'ConnectorFormat.'+k) for k in ['BeginConnected','EndConnected','BeginConnectedShape.Id','EndConnectedShape.Id','BeginConnectionSite','EndConnectionSite']}
        rows.append(r)
    return rows

def effects(s):
    return {k:safe(s,k) for k in ['ThreeD.Visible','ThreeD.PresetMaterial','ThreeD.PresetLighting','Shadow.Visible','Shadow.Blur','Shadow.Size','Shadow.Transparency','Line.Visible','Line.Weight']}

def compare(a,b):
    if a.size!=b.size: return {'same_size':False,'exact':False}
    diff=ImageChops.difference(a,b)
    px=list(diff.get_flattened_data())
    count=sum(x!=(0,0,0) for x in px)
    return {'same_size':True,'exact':count==0,'total_pixels':a.width*a.height,'changed_pixels':count,'changed_percent':round(100*count/(a.width*a.height),6),'max_channel_gt_2':sum(max(x)>2 for x in px),'mean_abs_channel':round(sum(ImageStat.Stat(diff).mean)/3,6),'bbox':diff.getbbox()}

def main():
    global SOURCE,RUN,DEST
    ap=argparse.ArgumentParser(description='仅适用本次源稿p12的四阶段条受控实验')
    ap.add_argument('--source',required=True);ap.add_argument('--reference-image',required=True);ap.add_argument('--out-dir',required=True)
    args=ap.parse_args();SOURCE=Path(args.source).resolve();RUN=Path(args.out_dir).resolve();DEST=RUN/'第12页_WPS原生效果对照_保留母版.pptx'
    if DEST.exists(): raise RuntimeError('拒绝覆盖既有实验；选择新的运行目录')
    RUN.mkdir(exist_ok=True)
    original_hash=sha(SOURCE)
    shutil.copy2(SOURCE,DEST)
    app=win32.Dispatch('kwpp.Application')
    engine={k:safe(app,k) for k in ['Name','Path','Build','Version']}
    if 'wps' not in str(engine['Path']).lower(): raise RuntimeError('无法确认WPS引擎')
    p=None
    result={'schema':'native-effect-ablation-v2','created':datetime.datetime.now().isoformat(),'source':str(SOURCE),'source_sha256':original_hash,'engine':engine,'destination':str(DEST),'method':'byte copy source; native deletion/duplication; only four stage bars varied','evidence_level':'E3','variants':[],'status':'IN_PROGRESS','prior_experiment':{'status':'INVALID_BASELINE','reason':'InsertFromFile into blank presentation remapped theme, body fills and master changed','folder':'..'}}
    def persist(): (RUN/'ablation_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    persist()
    try:
        p=app.Presentations.Open(str(DEST),ReadOnly=False,WithWindow=False)
        p.Slides(12).Export(str(RUN/'source_copy_p12.png'),'PNG',1920,1080)
        ref=Image.open(args.reference_image).convert('RGB')
        result['copy_baseline']=compare(ref,Image.open(RUN/'source_copy_p12.png').convert('RGB'))
        persist()
        if not result['copy_baseline']['exact']: raise RuntimeError('完整副本基线与已记录源渲染不一致，停止实验')
        for i in range(p.Slides.Count,0,-1):
            if i!=12: p.Slides(i).Delete()
        p.PageSetup.FirstSlideNumber=12
        p.Slides(1).Export(str(RUN/'retained_p12.png'),'PNG',1920,1080)
        result['single_page_baseline']=compare(ref,Image.open(RUN/'retained_p12.png').convert('RGB'))
        persist()
        if not result['single_page_baseline']['exact']: raise RuntimeError('缩减页数后基线不一致，停止实验')
        for _ in range(4):
            r=p.Slides(1).Duplicate();r.MoveTo(p.Slides.Count)
        labels=['原稿完整保留','仅关闭阶段条三维材质光照','仅关闭阶段条阴影','仅关闭阶段条白描边','同时关闭三者']
        for i,label in enumerate(labels,1):
            sl=p.Slides(i);before=snapshot(sl);stage_map={}
            for s in walk(sl.Shapes):
                if s.Id in STAGES: stage_map[s.Id]=s
            if len(stage_map)!=4: raise RuntimeError('四个阶段条ID不完整')
            edits=[]
            for sid,s in stage_map.items():
                before_effects=effects(s)
                if i in (2,5): s.ThreeD.Visible=0
                if i in (3,5): s.Shadow.Visible=0
                if i in (4,5): s.Line.Visible=0
                edits.append({'id':sid,'before':before_effects,'after':effects(s)})
            image=RUN/f'variant_{i}.png';sl.Export(str(image),'PNG',1920,1080)
            entry={'variant':i,'label':label,'changed_scope':'stage-bars 168/169/170/171 only','native_text_geometry_fill_connections_unchanged':before==snapshot(sl),'edits':edits,'image':image.name}
            im=Image.open(image).convert('RGB')
            entry['full_page_vs_source']=compare(ref,im)
            # Exclude automatic footer page field; compare all meaningful page content.
            entry['content_area_vs_source']=compare(ref.crop((0,0,1920,1010)),im.crop((0,0,1920,1010)))
            entry['stage_roi_vs_source']=compare(ref.crop((85,115,1890,205)),im.crop((85,115,1890,205)))
            result['variants'].append(entry);persist()
        p.Save()
        result['derivative_sha256']=sha(DEST)
        result['source_sha256_after']=sha(SOURCE)
        result['source_unchanged']=result['source_sha256_after']==original_hash
        result['status']='PASS_EXPERIMENT_PROTOCOL' if all(v['native_text_geometry_fill_connections_unchanged'] for v in result['variants']) and result['source_unchanged'] else 'FAIL'
        result['limits']=['Only four p12 stage bars were tested; not full-deck aesthetic validation.','Full-page diffs may include automatic page numbers; use stage ROI for effect attribution.','Pixel change is sensitivity, not similarity/beauty/attention score.','Read-back and pixel difference establish implemented effect, not human preference.']
        contact=Image.new('RGB',(1920,850),'white');dr=ImageDraw.Draw(contact)
        font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',24)
        for n,v in enumerate(result['variants']):
            dr.text((24,n*170+8),f"{n+1}. {v['label']} | 阶段区变化像素 {v['stage_roi_vs_source']['changed_percent']:.3f}%",font=font,fill='#163B2B')
            im=Image.open(RUN/v['image']).convert('RGB')
            contact.paste(im.crop((85,115,1890,205)),(55,n*170+56))
        contact.save(RUN/'原生效果对照_有效基线.png')
        persist()
        print(json.dumps({'status':result['status'],'source_unchanged':result['source_unchanged'],'baseline':result['copy_baseline'],'variants':[{'label':v['label'],'geometry_fill_connections_unchanged':v['native_text_geometry_fill_connections_unchanged'],'roi_change':v['stage_roi_vs_source']['changed_percent']} for v in result['variants']]},ensure_ascii=False),flush=True)
    except Exception as exc:
        result['status']='FAILED';result['error']=str(exc);result['source_sha256_after']=sha(SOURCE);persist();raise
    finally:
        if p is not None: p.Close()
        # Do not read app after closing the last own document; no Quit.
if __name__=='__main__':main()
