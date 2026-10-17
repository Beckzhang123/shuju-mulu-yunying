# -*- coding: utf-8 -*-
"""Native WPS transfer test; hypothetical workflow, not actual Belle policy.
Clone the user's base file, keep content layout 6 and create native objects.
"""
import argparse,json,hashlib,shutil,datetime,zipfile,posixpath
from pathlib import Path
import win32com.client as win32
from lxml import etree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parent
BASE=Path(r'E:\百丽经验\百丽风格PPT\PPT模板\2026年PPT基础模版.pptx')
OUT=ROOT/'transfer_example_v3'
DEST=OUT/'百丽原生母版_双路汇聚迁移试验.pptx'
G='00B900';D='008B00';L='E2F3DF';T='153725';M='526557';B='EEF3F7';O='AA541D'
NODES={};LOG=[]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rgb(s):r,g,b=bytes.fromhex(s);return r+256*g+65536*b

def text(s,value,size=18,bold=False,color=T,align=2):
    tf=s.TextFrame;tf.AutoSize=0;tf.WordWrap=-1
    tf.MarginLeft=9;tf.MarginRight=9;tf.MarginTop=6;tf.MarginBottom=6;tf.VerticalAnchor=3
    tr=tf.TextRange;tr.Text=value;tr.Font.Name='微软雅黑';tr.Font.NameFarEast='微软雅黑';tr.Font.Size=size;tr.Font.Bold=-1 if bold else 0;tr.Font.Color.RGB=rgb(color)
    tr.ParagraphFormat.Alignment=align;tr.ParagraphFormat.SpaceBefore=0;tr.ParagraphFormat.SpaceAfter=0
    return s

def box(sl,key,x,y,w,h,label='',fill=None,color=T,size=18,kind=1,bold=False,line=None,role='content'):
    s=sl.Shapes.AddShape(kind,x,y,w,h);s.Name=key
    if fill:s.Fill.Solid();s.Fill.ForeColor.RGB=rgb(fill)
    else:s.Fill.Visible=0
    if line:s.Line.Visible=-1;s.Line.ForeColor.RGB=rgb(line);s.Line.Weight=1
    else:s.Line.Visible=0
    if label:text(s,label,size,bold,color)
    NODES[key]=s;LOG.append({'key':key,'id':s.Id,'label':label,'role':role})
    return s

def label(sl,key,x,y,w,h,value,size=16,color=M,bold=False,align=1):
    s=sl.Shapes.AddTextbox(1,x,y,w,h);s.Name=key;text(s,value,size,bold,color,align)
    s.TextFrame.MarginLeft=0;s.TextFrame.MarginRight=0;s.TextFrame.MarginTop=0;s.TextFrame.MarginBottom=0
    NODES[key]=s;LOG.append({'key':key,'id':s.Id,'label':value,'role':'annotation'})
    return s

def link(sl,key,a,b,fromsite=4,tosite=2,style=1,color=D,dashed=False):
    s=sl.Shapes.AddConnector(style,0,0,100,100);s.Name=key
    s.ConnectorFormat.BeginConnect(NODES[a],fromsite);s.ConnectorFormat.EndConnect(NODES[b],tosite)
    s.Line.ForeColor.RGB=rgb(color);s.Line.Weight=1.5;s.Line.EndArrowheadStyle=2
    if dashed:s.Line.DashStyle=4
    LOG.append({'key':key,'id':s.Id,'role':'relation','from':a,'to':b,'bound':True})
    return s

def chain(sl,key,points,color=D,dashed=False):
    ids=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        s=sl.Shapes.AddLine(a[0],a[1],b[0],b[1]);s.Name=key+'_'+str(i)
        s.Line.ForeColor.RGB=rgb(color);s.Line.Weight=1.3
        if dashed:s.Line.DashStyle=4
        if i==len(points)-2:s.Line.EndArrowheadStyle=2
        ids.append(s.Id)
    LOG.append({'key':key,'ids':ids,'role':'relation','bound':False,'points':points,'evidence':'explicit geometry; requires visual tracking'})

def main():
    global BASE,OUT,DEST
    ap=argparse.ArgumentParser(description='原生百丽母版迁移试验，业务内容为虚构示例')
    ap.add_argument('--template',required=True);ap.add_argument('--out-dir',required=True);a=ap.parse_args()
    BASE=Path(a.template).resolve();OUT=Path(a.out_dir).resolve();DEST=OUT/'百丽原生母版_双路汇聚迁移试验.pptx'
    OUT.mkdir(exist_ok=True)
    if DEST.exists():raise RuntimeError('拒绝覆盖既有迁移样页')
    source_hash=sha(BASE);shutil.copy2(BASE,DEST)
    app=win32.Dispatch('kwpp.Application');engine=str(app.Path)
    if 'wps' not in engine.lower():raise RuntimeError('未确认WPS')
    p=app.Presentations.Open(str(DEST),ReadOnly=False,WithWindow=False)
    report={'created':datetime.datetime.now().isoformat(),'source':str(BASE),'source_hash':source_hash,'engine':engine,'example_status':'HYPOTHETICAL_NOT_USER_ACCEPTED','native_master_method':'byte-copy base and retain original slide5/customLayout6','nodes':LOG}
    try:
        for i in range(p.Slides.Count,0,-1):
            if i!=5:p.Slides(i).Delete()
        sl=p.Slides(1)
        for i in range(sl.Shapes.Count,0,-1):sl.Shapes(i).Delete()
        sl.FollowMasterBackground=-1;sl.DisplayMasterShapes=-1
        sl.Export(str(OUT/'native_background.png'),'PNG',1920,1080)
        label(sl,'claim',34,22,890,39,'退货数据标准：业务与系统对齐，确认后再发布',25,T,True)
        label(sl,'context',36,65,880,27,'迁移试验 · 虚构业务示例，非百丽现行流程；阶段条为导航，不表示职责泳道',13,M)
        for i,(x,w,t) in enumerate([(38,219,'1  双源梳理'),(254,223,'2  差异对齐'),(474,223,'3  标准确认'),(694,227,'4  发布与变更')]):
            s=box(sl,'stage'+str(i+1),x,104,w,33,t,'00B050','FFFFFF',16,51 if i==0 else 52,True,'FFFFFF','navigation')
            s.Shadow.Visible=-1;s.Shadow.Blur=5;s.Shadow.Size=101;s.Shadow.OffsetX=0;s.Shadow.OffsetY=0;s.Shadow.Transparency=.81;s.Shadow.ForeColor.RGB=rgb(D)
            s.ThreeD.Visible=-1;s.ThreeD.Depth=0;s.ThreeD.PresetMaterial=8;s.ThreeD.PresetLighting=13;s.ThreeD.SetPresetCamera(19)
        box(sl,'input_zone',39,174,252,239,fill='F6FBF4',role='container')
        label(sl,'input_label',57,185,216,25,'输入｜保留两种视角',17,T,True)
        box(sl,'business',57,223,215,65,'业务口径\r退货条件 · 原因分类',L,T,16,5,False,role='input')
        box(sl,'system',57,334,215,65,'系统记录\r订单状态 · 入库记录',L,T,16,5,False,role='input')
        label(sl,'anchor',333,183,222,40,'同一退货单\r作为匹配锚点',15,M,False,2)
        box(sl,'align',335,274,220,72,'对齐退货对象\r与关键字段',D,'FFFFFF',19,5,True,role='action')
        decision=box(sl,'decision',609,276,95,70,'一致？',L,T,15,4,True,D,'decision')
        decision.TextFrame.MarginLeft=0;decision.TextFrame.MarginRight=0;decision.TextFrame.WordWrap=0
        box(sl,'confirm',750,278,170,66,'确认标准清单',D,'FFFFFF',18,5,True,role='action')
        box(sl,'publish',750,374,170,47,'发布可用目录',D,'FFFFFF',18,5,True,role='action')
        link(sl,'input_business', 'business','align',style=2)
        link(sl,'input_system', 'system','align',style=2)
        link(sl,'to_decision','align','decision')
        link(sl,'yes_confirm','decision','confirm')
        link(sl,'confirm_publish','confirm','publish',3,1)
        label(sl,'yes',711,276,28,23,'是',14,D,True)
        chain(sl,'rework',[(656.5,276),(656.5,252),(445,252),(445,274)],O,True)
        label(sl,'rework_text',510,226,215,22,'否：补充规则与映射',14,O)
        chain(sl,'change_feedback',[(835,421),(835,434),(445,434),(445,346)],D,True)
        label(sl,'feedback_text',508,407,210,24,'变更：返回差异对齐',14,D)
        box(sl,'result_band',39,453,881,38,'交付物  /  对象定义 · 字段映射 · 责任人 · 版本号',B,T,17,1,True,role='deliverable')
        # Preserve the native footer brand area; explain encodings in the review report, not on top of the logo.
        report['layout']={'name':sl.CustomLayout.Name,'index':sl.CustomLayout.Index,'master':sl.Design.Name,'follow_master':sl.FollowMasterBackground,'display_master_shapes':sl.DisplayMasterShapes}
        report['shape_count']=sl.Shapes.Count
        report['bound_connectors']=[];report['text_bounds']=[]
        for i in range(1,sl.Shapes.Count+1):
            s=sl.Shapes(i)
            if s.Connector==-1:
                cf=s.ConnectorFormat
                report['bound_connectors'].append({'id':s.Id,'begin':cf.BeginConnected,'end':cf.EndConnected,'begin_id':cf.BeginConnectedShape.Id if cf.BeginConnected else None,'end_id':cf.EndConnectedShape.Id if cf.EndConnected else None})
            if s.HasTextFrame and s.TextFrame.HasText:
                tr=s.TextFrame.TextRange
                report['text_bounds'].append({'id':s.Id,'name':s.Name,'text':tr.Text,'shape':[s.Left,s.Top,s.Width,s.Height],'text_bound':[tr.BoundLeft,tr.BoundTop,tr.BoundWidth,tr.BoundHeight],'overflow':tr.BoundLeft<s.Left-.2 or tr.BoundTop<s.Top-.2 or tr.BoundLeft+tr.BoundWidth>s.Left+s.Width+.2 or tr.BoundTop+tr.BoundHeight>s.Top+s.Height+.2})
        p.Save();sl.Export(str(OUT/'迁移试验_原生渲染.png'),'PNG',1920,1080)
        report['source_unchanged']=sha(BASE)==source_hash;report['output_hash']=sha(DEST)
        report['checks']={'native_text_bounds':'PASS' if not any(x['overflow'] for x in report['text_bounds']) else 'FAIL','human_reading':'UNKNOWN','user_acceptance':'UNKNOWN'}
        im=Image.open(OUT/'迁移试验_原生渲染.png');im.convert('L').save(OUT/'迁移试验_灰度.png');im.resize((480,270)).save(OUT/'迁移试验_缩略.png')
        (OUT/'transfer_native_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        print(json.dumps({'source_unchanged':report['source_unchanged'],'layout':report['layout'],'count':report['shape_count'],'overflow':[x['name'] for x in report['text_bounds'] if x['overflow']],'output':str(DEST)},ensure_ascii=False),flush=True)
    finally:p.Close()
if __name__=='__main__':main()
