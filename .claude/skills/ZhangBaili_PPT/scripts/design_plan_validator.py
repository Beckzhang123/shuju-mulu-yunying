# -*- coding: utf-8 -*-
"""Validate an explicit semantic/visual design contract, never certify aesthetics.
CLI: 2 = invalid/failed, 3 = unknown/blocked/manual review needed. No automated delivery certification.
Every PASS needs an executed check, evidence artifact and a nonempty result.
"""
import argparse, json, hashlib
from pathlib import Path

RELATIONS={'sequence','contains','parallel','maps_to','converges','feedback','depends_on','scope','compare','supports','decision','transforms'}
VERDICTS={'PASS','FAIL','UNKNOWN','NOT_APPLICABLE'}
LEVELS={'E1','E2','E3','E4','D'}
REQUIRED=('content','relationships','native_objects','master_inheritance','overflow','thumbnail','grayscale','reading_path','counterexample')
EVIDENCE_LEVELS={'E0':'未验证/历史错误','E1':'文件或WPS属性事实','E2':'双通道或渲染交叉核对','E3':'受控效果消融','E4':'新内容迁移且经用户阅读验证','D':'设计推断'}

def _validate(plan,base_dir=None):
    errors=[];unknown=[];blocking=[];warnings=[]
    def need(ok,msg):
        if not ok:errors.append(msg)
    if not isinstance(plan,dict):return {'contract_status':'FAIL','delivery_status':'FAIL','errors':['顶层须为object'],'unknown':[],'blocking':[]}
    def objs(name):
        v=plan.get(name,[])
        if not isinstance(v,list) or any(not isinstance(x,dict) for x in v):
            errors.append(name+'须为对象数组');return []
        return v
    def refs(value,label,known=None):
        ok=isinstance(value,list) and bool(value) and all(isinstance(x,str) and x.strip() for x in value)
        need(ok,label+'缺少有效证据引用')
        if ok and known is not None:
            for x in value:need(x in known,label+'引用不存在: '+x)
        return ok
    for k,title in [('claim','核心信息'),('audience','受众'),('use_context','使用场景')]:need(isinstance(plan.get(k),str) and bool(plan[k].strip()),'缺少'+title)
    master=plan.get('master',{})
    need(isinstance(master,dict) and bool(master.get('source')) and bool(master.get('layout')),'缺少真实母版来源/版式')
    if base_dir is not None and isinstance(master,dict) and master.get('source'):
        mp=Path(master['source']);mp=mp if mp.is_absolute() else Path(base_dir)/mp
        need(mp.is_file(),'母版来源文件不存在')
    if plan.get('unresolved'):blocking.append('仍有显式未解决事项')
    need(plan.get('primary_relation') in RELATIONS,'整体关系类型未知')
    artifacts=objs('evidence_artifacts');art_ids=[a.get('id') for a in artifacts]
    need(bool(artifacts),'缺少证据文件清单')
    need(all(isinstance(x,str) and x for x in art_ids) and len(art_ids)==len(set(map(str,art_ids))),'证据ID为空或重复')
    known_art=set(x for x in art_ids if isinstance(x,str))
    for a in artifacts:
        need(bool(a.get('path')),'证据文件缺少路径')
        if base_dir is not None and isinstance(a.get('path'),str):
            path=Path(a['path']);path=path if path.is_absolute() else Path(base_dir)/path
            need(path.is_file(),'证据文件不存在: '+str(path))
            if path.is_file() and a.get('sha256'):need(hashlib.sha256(path.read_bytes()).hexdigest()==a['sha256'],'证据哈希不一致: '+a['id'])
    inv=objs('source_inventory');source_ids=[x.get('id') for x in inv]
    need(bool(inv),'缺少来源覆盖/省略清单')
    need(all(isinstance(x,str) and x for x in source_ids) and len(source_ids)==len(set(map(str,source_ids))),'来源ID为空或重复')
    known_src=set(x for x in source_ids if isinstance(x,str))
    coverage=plan.get('coverage',{})
    need(isinstance(coverage,dict) and isinstance(coverage.get('expected_items'),int),'缺少来源清单预期数量')
    if isinstance(coverage,dict):
        need(coverage.get('expected_items')==len(inv),'来源数量与预期不一致')
        refs(coverage.get('evidence_refs'),'覆盖清单',known_art)
    nodes=objs('nodes');ids=[n.get('id') for n in nodes]
    need(bool(nodes),'缺少节点')
    need(all(isinstance(x,str) and x for x in ids) and len(ids)==len(set(map(str,ids))),'节点ID为空或重复')
    known_nodes=set(x for x in ids if isinstance(x,str))
    used_sources=set()
    for n in nodes:
        need(bool(n.get('label')) and bool(n.get('role')),'节点缺少内容或角色')
        if refs(n.get('source_refs'),'节点'+str(n.get('id')),known_src):used_sources.update(n['source_refs'])
    edges=objs('edges')
    need(bool(edges),'缺少关系；并列关系也须显式编码')
    for e in edges:
        label=str(e.get('from'))+'→'+str(e.get('to'))
        need(e.get('from') in known_nodes and e.get('to') in known_nodes,'关系端点不存在: '+label)
        need(e.get('relation') in RELATIONS,'关系类型未知: '+label)
        if refs(e.get('source_refs'),'关系'+label,known_src):used_sources.update(e['source_refs'])
        need(e.get('evidence_level') in LEVELS,'关系证据等级不合法: '+label)
        if e.get('evidence_level')=='E3':errors.append('消融不能证明业务关系: '+label)
        if e.get('evidence_level')=='E4':refs(e.get('user_feedback_refs'),'E4用户反馈'+label,known_art)
        if e.get('conflict'):blocking.append('关系证据冲突: '+label)
        if e.get('critical') and e.get('from') not in plan.get('reading_path',[]):unknown.append('核心关系起点未入阅读路径: '+label)
        if e.get('critical') and e.get('to') not in plan.get('reading_path',[]):unknown.append('核心关系终点未入阅读路径: '+label)
        need(isinstance(e.get('critical'),bool),'关系须声明是否核心: '+label)
        need(e.get('status') in {'CONFIRMED','UNRESOLVED','INFERRED'},'关系须声明确认状态: '+label)
        refs(e.get('evidence_refs'),'关系'+label,known_art)
        if e.get('status')!='CONFIRMED' or e.get('evidence_level')=='D':
            unknown.append('关系尚未确证: '+label)
            if e.get('critical',True):blocking.append('核心未知关系: '+label)
    for item in inv:
        sid=item.get('id');decision=item.get('decision')
        need(decision in {'kept','omitted'},'来源缺少保留/省略决策: '+str(sid))
        refs(item.get('evidence_refs'),'来源'+str(sid),known_art)
        if decision=='kept':need(sid in used_sources,'保留来源没有映射到节点或关系: '+str(sid))
        if decision=='omitted':
            need(bool(item.get('reason')),'省略来源缺少理由: '+str(sid))
            if item.get('critical',True):blocking.append('关键内容被省略: '+str(sid))
            elif not item.get('approved'):unknown.append('省略尚未批准: '+str(sid))
    for k in ['reading_path','focus_ids']:
        v=plan.get(k,[]);need(isinstance(v,list) and bool(v),'缺少'+k)
        if isinstance(v,list):
            for x in v:need(x in known_nodes,k+'含未知节点: '+str(x))
    encs=objs('encodings');need(bool(encs),'缺少联合视觉编码')
    for enc in encs:
        channels=enc.get('channels',[])
        need(bool(enc.get('meaning')) and bool(enc.get('scope')),'编码缺少语义/适用范围')
        need(isinstance(channels,list) and bool(channels),'编码缺少通道')
        if enc.get('critical',True) and isinstance(channels,list):need(bool(set(channels)-{'color'}),'关键语义不得仅靠颜色')
    checks=plan.get('checks',{})
    if not isinstance(checks,dict):errors.append('checks须为object');checks={}
    for k in REQUIRED:
        c=checks.get(k)
        if c is None:unknown.append('未完成检查: '+k);continue
        if not isinstance(c,dict):errors.append('检查'+k+'必须含状态与执行证据，不能仅写PASS');continue
        state=c.get('status');need(state in VERDICTS,'检查状态不合法: '+k)
        if state=='FAIL':errors.append('检查失败: '+k)
        if state=='UNKNOWN':unknown.append('未完成检查: '+k)
        if state=='NOT_APPLICABLE':
            need(bool(c.get('reason')),'不适用须附理由: '+k)
            if k in ('content','relationships','native_objects','master_inheritance'):errors.append('关键检查不得免验: '+k)
        if state=='PASS':
            need(c.get('executed') is True,'检查未执行却写PASS: '+k)
            need(isinstance(c.get('covered_items'),int) and c['covered_items']>0,'检查缺少非零覆盖数量: '+k)
            need(bool(c.get('method')) and bool(c.get('result')),'检查缺少方法或结果: '+k)
            refs(c.get('evidence_refs'),'检查'+k,known_art)
    if base_dir is None:warnings.append('未提供base_dir，未校验证据路径/哈希；仅完成结构校验')
    unknown.append('必须独立核对来源完整性、证据内容和实际执行；自报数量与PASS标签不能自证')
    return {'schema':'design-contract-validation-v2.2','contract_status':'FAIL' if errors else 'PASS','delivery_status':'FAIL' if errors else ('BLOCKED' if blocking else 'UNKNOWN'),'errors':errors,'blocking':blocking,'unknown':unknown,'warnings':warnings,'notice':'本校验器只检查合同结构与明确冲突，不具有交付认证权限。没有任何分支自动产生审美/业务/用户验收通过。需独立核对原生对象、原始来源、实际渲染与用户反馈。'}

def validate(plan,base_dir=None):
    try:
        return _validate(plan,base_dir)
    except (TypeError,ValueError,KeyError,OSError) as exc:
        return {'schema':'design-contract-validation-v2.2','contract_status':'FAIL','delivery_status':'FAIL','errors':['字段类型或路径不合法: '+str(exc)],'blocking':[],'unknown':[],'notice':'输入错误不视为通过；未进行审美或业务认证。'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('plan');ap.add_argument('--out');a=ap.parse_args()
    p=Path(a.plan);result=validate(json.loads(p.read_text(encoding='utf8')),p.parent)
    s=json.dumps(result,ensure_ascii=False,indent=2)
    if a.out:Path(a.out).write_text(s,encoding='utf8')
    print(s)
    return 2 if result['delivery_status']=='FAIL' else 3
if __name__=='__main__':raise SystemExit(main())
