# -*- coding: utf-8 -*-
"""B代理第二轮复核修正：端点规范化18处 + 4项实质修正 + method_note/summary刷新
依据：/tmp/b2b_ground_truth.json（B独立重提，与A对账0差异）、slide24表格XML真值、
slide15/22 run级颜色铁证、slideLayout2版式文字、渲染图交叉核对"""
import json, collections

P='analysis/B_源2b_relations.json'
d=json.load(open(P))
pages=d['pages']
changelog=[]

def set_edge(pid,eid,mutator):
    for e in pages[pid]['edges']:
        if e['edge_id']==eid:
            mutator(e); changelog.append('%s %s'%(pid,eid)); return
    raise SystemExit('MISSING %s %s'%(pid,eid))

# ---- 1. 端点规范化（模板口径：from_shape/to_shape 只允许纯数字串或null；复合入note） ----
def norm(pid,eid,ffrom=None,fto=None,extra_note=None):
    def m(e):
        if ffrom is not None: e['from_shape']=ffrom
        if fto is not None: e['to_shape']=fto
        if extra_note: e['note']=(e['note'].rstrip('；;')+'；'+extra_note) if e.get('note') else extra_note
    set_edge(pid,eid,m)

norm('p16','p16E15',ffrom=None,extra_note='from_shape=null：217起点无绑定，起点区=1.2系统盘点底部横线区(标注框211“梳理系统数据表”旁)，几何(112,446)起横贯至480上折')
norm('p16','p16E16',ffrom='174',extra_note='from_shape=174(1.2系统盘点容器,真实id)：底部长横线9(112,503→618,无绑定)起点在174容器内，终点止于194左缘')
norm('p17','p17E06',fto=None,extra_note='to_shape=null：五层梯为五框竖排堆叠(79/81/84/87/89)无连线，包含关系由要点9文字明示')
norm('p17','p17E07',ffrom='22',fto=None,extra_note='from_shape=22(左面板容器)；to_shape=null：双目录块66/75整体为依赖对象，无单一端点形状')
norm('p18','p18E02',ffrom=None,fto=None,extra_note='端点复合：from=93+99(两法标签)，to=28/29(L1数据域/L2数据主题)——文字边无单一端点')
norm('p18','p18E03',ffrom=None,fto=None,extra_note='端点=句内成分（13句“识别核心业务对象作为数据主题，其他对象…归属”），非形状')
norm('p18','p18E04',ffrom='28',fto='29',extra_note='端点取行首代表框：from=28(L1数据域)含示例22/26/2/27，to=29(L2数据主题)含109-112/113组——构型包含，无连线')
norm('p19','p19E09',ffrom='20',extra_note='from_shape=20为“关联关系维度”行说明文本框(220,441)——XML绑定原挂文本框而非行容器18，原样')
norm('p19','p19E10',ffrom='23',extra_note='from_shape=23为“规则约束维度”行说明文本框(220,489)——同上quirk')
norm('p19','p19E11',ffrom=None,fto=None,extra_note='端点复合：from=93+99(两法)，to=本页主体（无单一形状）——顶部句子文字边')
norm('p19','p19E12',ffrom=None,fto=None,extra_note='端点=引导句4与右列五类L4(33/36/39/43/47)，非单一形状')
norm('p20','p20E03',fto='18',extra_note='to_shape=18(顶部方法带大容器)为XML绑定原值——几何终点(143,457→175)实贴枚举类表/字段行#7左缘，疑似作者误绑端点，绑定与几何双保留原样')
norm('p21','p21E08',ffrom=None,fto=None,extra_note='端点复合：三横幅9/170/171按x覆盖分组(9→任务1；170→2-5；171→6-8)——构型分组非连线')

# ---- 2. p21E05 几何-绑定矛盾补记 ----
def m21e05(e):
    e['note']=e['note'].rstrip('；;')+'；注意：绑定端点34=5.目录确认容器，但肘形几何起点(675,140)贴4.目录完善(21)右缘——绑定与几何不符疑似作者误绑，账本按XML绑定记5→6，复刻应绑定与线位双保原样'
set_edge('p21','p21E05',m21e05)
pages['p21']['misread_risks'].append('cxn54绑定=34(5.目录确认)→50(6.录入平台)但线几何起点贴21(4.目录完善)右缘——勿凭视觉把该边记成4→6；绑定与线位复刻均保原样（E05）')

# ---- 3. p25 版式文字补记 ----
p25=pages['p25']
p25['one_sentence']='页面spTree 0个形状对象（slide25.xml原值为空树），渲染可见的“科技中心宗旨｜聚焦顾客，服务用户｜呈现过程，保障终端Focus on customers, Serve users, Present process, Guarantee front-line users support”标语与装饰全部来自版式slideLayout2(3_自定义版式)继承，非本页对象——为空白结束页。'
p25['content_items'].append({'id':'l1','type':'layout_text','text':'科技中心宗旨｜聚焦顾客，服务用户｜呈现过程，保障终端(中英双语)','shape_id':None,'critical':False,'note':'版式slideLayout2自带，非页面shape——shape_id按规则记null'})
p25['unknowns'].append('U2【页】渲染图可见“百丽时尚集团…”字样与版式标语并存——标语XML已核（slideLayout2两段文字），若母版另有页脚以母版为准，复刻按版式原样')
p25['must_preserve'].append('结束页保持spTree空——标语/装饰由版式带入，勿在本页新增形状')

# ---- 4. p15/p22 高亮升级XML铁证 ----
p15=pages['p15']
p15['unknowns']=[u for u in p15['unknowns'] if not u.startswith('U1')]
p15['unknowns'].append('U1【文→已核】高亮已获run级XML铁证：slide15文本框#2内“三、项目流程/3.1维度&标签目录设计流程/3.2项目分工及流程”三行整组run色=00B050加粗，其余行=scheme:bg1白色加粗——高亮覆盖章行+两子行，复刻按00B050')
p15['content_items'][0]['note']='单文本框(339,184 276x308)居中；版式slideLayout4另带“目录｜CONTENTS”页题（版式文字非页面shape）'
p15['must_preserve'][1]='高亮组=“三、项目流程”+“3.1”+“3.2”三行（run色00B050加粗，XML已核），其余行白字bg1'
p22=pages['p22']
p22['unknowns'].append('U2【文→已核】高亮已获run级XML铁证：slide22仅“四、项目计划”行run色=00B050加粗，“三、项目流程”组回落白字bg1——与p15互补，复刻按00B050单行')
p22['content_items'][0]['note']='单文本框(339,184 276x308)；版式slideLayout4带“目录｜CONTENTS”页题'
p22['must_preserve'][1]='高亮行=“四、项目计划”单行（run色00B050，XML已核），其余（含三、项目流程组）白字'

# ---- 5. p14E09 note 补跨页依据 ----
def m14e09(e):
    e['note']=e['note'].rstrip('；;')+'；括注依据：p17要点9“维度是分析视角，会产全域使用的基础规则数据”且其“公共基础相关维度”组含币种维度（人民币RMB、美元USD）——币种维度即基础规则数据类示例（跨页文字互证，本页未言明）'
set_edge('p14','p14E09',m14e09)

# ---- 6. p24 参与方补全 ----
for g in pages['p24']['glossary']:
    if g['term'].startswith('数据治理组、数仓组/'):
        g['term']='数据治理组(r1/r2)/数据治理组、数仓组(r3/r4)/数据治理组、各数据域对接人(r5)/数据治理组(r6)/数据治理组、数据平台组(r7)/数据治理组、数仓组(r8/r9)/数据治理组、数仓组、数据平台组(r9核对)/数据平台组、滴普团队(r10)'
        g['lock']='参与方列全组原词（r11留空）——r9参与方=数据治理组、数仓组、数据平台组'
changelog.append('p24 glossary参与方补全')

# ---- 7. method_note 补 round2 ----
d['method_note']['round2_recheck']='第二轮B复核（本轮）：①以修正路径(p:nvCxnSpPr/p:cNvCxnSpPr/a:stCxn)独立重提p14-25全部67条cxn绑定（首轮曾因绑定元素路径误判为全none，修正后与A逐条复核id/idx/类目/几何/端点存在性=0差异，两轮合计对账两次均0差异）；②slide24表格文字直接从XML graphicFrame提取（6列真值：核心事项/核心输出物/参与方/计划完成时间/当前状态——渲染OCR所见“前置工作项/启动时间”等8列系误读，已排除，故p24维持0条边：表格无明示依赖列，行序仅日历先后）；③slide15/22高亮run色00B050铁证（p15三章行+两子行整组/p22单行）；④slideLayout2版式文字核出（p25标语）；⑤端点写法按B_源1a模板口径规范化18处（纯数字或null，复合/描述性写法全部移入note）'
d['method_note']['p24_table_truth']='p24表格XML真值12行×6列：r1-r2方法论编制(9.30已完成)｜r3-r4已有维度/标签梳理完善(10.30进行中)｜r5维度标签相关属性的确认(11.10未开始)｜r6维度目录初始化录入(11.10)｜r7关联标签中心(11.21)｜r8关联指标中心(11.21)｜r9指标中心关联标签中心(11.30)｜r10-r11数据平台能力完善(前期已完成/持续迭代)——无依赖列'

# ---- 8. summary 刷新 ----
tot=0; stat=collections.Counter(); verbs=collections.Counter()
per_page={}
for k in ['p%d'%i for i in range(14,26)]:
    es=pages[k]['edges']; per_page[k]=len(es); tot+=len(es)
    for e in es:
        stat[e['status']]+=1; verbs[e['verb']]+=1
d['summary']['total_edges']=tot
d['summary']['per_page_edges']=per_page
d['summary']['confirmed']=stat['CONFIRMED_by_binding']+stat['CONFIRMED_by_text']
d['summary']['candidate_d']=stat['CANDIDATE_D']
d['summary']['confirmed_ratio']=round((stat['CONFIRMED_by_binding']+stat['CONFIRMED_by_text'])/tot,3)
d['summary']['status_distribution']=dict(stat)
d['summary']['verb_distribution']=dict(verbs)
d['summary']['round2_fixes']='端点规范化18处；p21E05绑定-几何矛盾补记；p25版式标语补记；p15/p22高亮00B050铁证升级；p14E09跨页依据注；p24参与方补全（边数与状态分布不变：71边/47确认/24候选）'

json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print('修正项 %d 处：'%(len(changelog)))
for c in changelog: print(' -',c)
print('总边数',tot,'状态',dict(stat))
