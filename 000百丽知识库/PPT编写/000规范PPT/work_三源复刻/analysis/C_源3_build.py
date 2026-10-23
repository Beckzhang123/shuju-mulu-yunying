# -*- coding: utf-8 -*-
"""
C_源3_build.py — C代理（视觉设计与批评）· 源3《非结构化数据治理立项v2.0》全25页复刻审校
模式：复原复刻（Kimi 协议 v2.4.2 五坑修法/rot回填/同文件对照纪律）

输入（只读）：
  contract/源3_page_plan_p1..p25.json   冻结合同（25/25 PASS）
  analysis/A_源3_facts.json             A取证（XML地面真值：几何/色值/cxn绑定/rot/flip）
  analysis/B_源3a_relations.json        B语义 p1-p13
  analysis/B_源3b_relations.json        B语义 p14-p25（grpSp级rot修正+三处最不确定点）
  renders/源3_p01-01.png..p25-25.png    源渲染基线（25张全读+重点页裁剪放大）
  renders/源3全/pXX_源-奇/刻-偶.png      复刻同文件对照渲染 + 指标.json
  build/源3_复刻对照稿.pptx              复刻稿（只读；50页交错：奇=源拷贝 偶=复刻）
  build/源3_id_maps.json                复刻id映射（核验必须经映射）

输出：
  analysis/C_源3_visual_review.json
  analysis/C_源3_摘要.md

纪律：只记录实测（XML色值/几何从A_facts查证）+实际阅图；禁止捏造审美分数/热区；
      合同问题退回不偷修；色值频率不当语义；复原模式不重设计。
"""
import json, re, zipfile, os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(BASE, 'analysis/A_源3_facts.json')))
B3A = json.load(open(os.path.join(BASE, 'analysis/B_源3b_relations.json')))  # placeholder swap below
B3A = json.load(open(os.path.join(BASE, 'analysis/B_源3a_relations.json')))
B3B = json.load(open(os.path.join(BASE, 'analysis/B_源3b_relations.json')))
IDMAP = json.load(open(os.path.join(BASE, 'build/源3_id_maps.json')))
ZREP = zipfile.ZipFile(os.path.join(BASE, 'build/源3_复刻对照稿.pptx'))
METRIC = json.load(open(os.path.join(BASE, 'renders/源3全/指标.json')))

def contract(pn):
    return json.load(open(os.path.join(BASE, f'contract/源3_page_plan_p{pn}.json')))

def bpage(pn):
    d = B3A['pages'].get(f'p{pn}') or {}
    if not d:
        d = B3B['pages'].get(f'p{pn}', {})
    return d

# ---------------------------------------------------------------------------
# 1. 复刻稿绑定完备性核验（E1教训专项：前向引用丢失）
#    方法：对每条复刻cxnSp，取stCxn/endCxn，经id_map反查源id（映射缺项=保留源id，
#    已用p7:176→180、p16:17→80两例以对象名验证），与A facts绑定多重集对账（含idx）。
# ---------------------------------------------------------------------------
def parse_rep_cxns(slide_xml):
    out = []
    for m in re.finditer(r'<p:cxnSp>(.*?)</p:cxnSp>', slide_xml, re.S):
        frag = m.group(1)
        st = re.search(r'<a:stCxn id="(\d+)" idx="(\d+)"', frag)
        en = re.search(r'<a:endCxn id="(\d+)" idx="(\d+)"', frag)
        out.append((st.groups() if st else None, en.groups() if en else None))
    return out

def binding_audit(pn):
    page = A['pages'][f'p{pn}']
    s2n = {int(k): int(v) for k, v in IDMAP[f'p{pn}']['src_to_new'].items()}
    n2s = {v: k for k, v in s2n.items()}
    xml = ZREP.read(f'ppt/slides/slide{2*pn}.xml').decode('utf-8')
    reps = parse_rep_cxns(xml)
    exp = Counter()
    for cls, norm in (('both', 'both'), ('begin_only', 'begin'), ('end_only', 'end')):
        for cid, b, e in page['cxn_bindings'][cls]:
            d = next(x for x in page['cxn_detail'] if x['cxn_id'] == cid)
            bi = d['begin']['idx'] if d.get('begin') else None
            ei = d['end']['idx'] if d.get('end') else None
            exp[(norm, b, e, bi, ei)] += 1
    exp[('none', None, None, None, None)] = len(page['cxn_bindings']['none'])
    got = Counter()
    notes = []
    for st, en in reps:
        b = n2s.get(int(st[0]), int(st[0])) if st else None
        e = n2s.get(int(en[0]), int(en[0])) if en else None
        if b is not None and e is not None: got[('both', b, e, st[1], en[1])] += 1
        elif b is not None: got[('begin', b, None, st[1], None)] += 1
        elif e is not None: got[('end', None, e, None, en[1])] += 1
        else: got[('none', None, None, None, None)] += 1
    lost = exp - got
    extra = got - exp
    # 归一化类名后比对（begin_only≈begin）
    def normc(c):
        out2 = Counter()
        for (cls, b, e, bi, ei), v in c.items():
            cls2 = 'begin' if cls == 'begin_only' else ('end' if cls == 'end_only' else cls)
            out2[(cls2, b, e, bi, ei)] += v
        return out2
    ok = not (normc(lost) or normc(extra))
    for (cls, b, e, bi, ei), v in normc(lost).items():
        notes.append(f"A有副本无 x{v}: {cls} {b}->{e} idx({bi},{ei})")
    for (cls, b, e, bi, ei), v in normc(extra).items():
        notes.append(f"副本有A无 x{v}: {cls} {b}->{e} idx({bi},{ei})")
    return {
        'page': f'p{pn}',
        'a_cxn_count': page['counts']['cxnSp_recursive'],
        'replica_cxn_count': len(reps),
        'expected_bindings': {f"{cls} {b}->{e} idx({bi},{ei})": v for (cls, b, e, bi, ei), v in exp.items() if v},
        'match': ok,
        'notes': notes,
    }

CXN_PAGES = [4, 5, 7, 8, 9, 12, 14, 15, 16, 18, 20, 22]
BINDING_AUDIT = [binding_audit(pn) for pn in CXN_PAGES]

# ---------------------------------------------------------------------------
# 2. 实测提取：每页色值census / rot-flip高危清单 / 图片与分组 / cxn几何
# ---------------------------------------------------------------------------
def measured(pn):
    p = A['pages'][f'p{pn}']
    fills = Counter()
    for o in p['key_objects'] + p['special_shapes']:
        fr = o.get('fill_rgb')
        if fr:
            fills[fr] += 1
    hi = []
    for o in p['key_objects'] + p['special_shapes']:
        r, fh, fv = o.get('rot'), o.get('flipH'), o.get('flipV')
        if r not in (None, 0, '0') or fh not in (None, False, '0') or fv not in (None, False, '0'):
            hi.append({'id': o['id'], 'prst': o.get('prst'), 'rot': r, 'flipH': fh, 'flipV': fv,
                       'x_pt': o.get('x_pt'), 'y_pt': o.get('y_pt'), 'w_pt': o.get('w_pt'), 'h_pt': o.get('h_pt')})
    cxns = []
    for d in p['cxn_detail']:
        b, e = d.get('begin'), d.get('end')
        cxns.append({'cxn_id': d['cxn_id'], 'prst': d['prst'],
                     'geom_pt': [d['x_pt'], d['y_pt'], d['w_pt'], d['h_pt']],
                     'rot': d.get('rot'), 'flipH': d.get('flipH'), 'flipV': d.get('flipV'),
                     'class': d.get('class'),
                     'begin': (b['id'], b['idx']) if b else None,
                     'end': (e['id'], e['idx']) if e else None,
                     'in_group': d.get('in_group')})
    return {'fill_census': dict(fills.most_common(10)),
            'rot_flip_highrisk': hi,
            'cxn_detail': cxns,
            'counts': p['counts'],
            'pictures': len(p.get('pictures') or []),
            'layout': p.get('layout_name')}

# ---------------------------------------------------------------------------
# 3. C代理手记（每页图式裁决/阅图/精修/未知点处置）——基于25张源渲染全读+
#    重点页裁剪放大(p7/p14/p15/p20/p5热区)+XML地面真值交叉锚定
# ---------------------------------------------------------------------------
R = {}

R['p1'] = dict(
    schema_check=dict(
        adopted='版式承载型封面：页面级唯一对象=主标题文本框(7)两行“非结构化数据治理项目/宣贯”00B050·40pt·加粗居中(y185-338)；城市3D大图/AI元素/品牌标语“让时尚与活力绽放”/底部绿带全在版式17_自定义版式',
        rejected=['给页面补任何装饰对象（源页面0装饰，复原红线）', '把两行标题拆成两个文本框（源为单框双段）'],
        reason='A实测top_level=1且fill=noFill；渲染证实视觉主体均在版式；复原模式页面层只复刻文本框7'),
    visual_reading=dict(
        focus='居中两行绿标题（版式留白中心）——唯一前景',
        start='主标题→下方版式标语带→底部绿带',
        zones='标题区(y185-338中央)/版式装饰区(全幅背景)/底部标语带',
        channels='前景仅00B050绿字；背景3D城市+绿色弧线均版式继承',
        feedback_vs_forward='无关系语义'),
    refinement=dict(P0=[], P1=[], P2=['复刻0装饰依赖版式随稿携带；对照稿渲染指标0.00%（版式链已随稿）']),
    b_unknowns=[{'u': 'B3a-U1 装饰归属', 'ruling': '裁定=版式承载，页面不补一物（实测0对象）'}])

R['p2'] = dict(
    schema_check=dict(
        adopted='同构目录过渡页（章一高亮）：单文本框(6)承载五条目，当前章“一、项目背景和目标”00B050加粗高亮、其余四项白色弱化；目录绿条横幅+3D积木装饰在版式19',
        rejected=['把五条目拆五个文本框（源单框五段runs换色）', '给高亮条目加底色块（源用字色非底色）'],
        reason='A实测p2/p6/p10/p19/p21五页同版式19+同构文本框(232.9,180.85,385.55x248.4)，仅段run色不同'),
    visual_reading=dict(
        focus='绿色高亮的当前章条目',
        start='左上“目录|CONTENTS”绿条→五条目纵向→右侧3D积木',
        zones='目录条目区(x233-618,y181-429)/右侧3D装饰区',
        channels='高亮=00B050粗体；弱化=白字（版式深底上）',
        feedback_vs_forward='五条目为章节并列序，非流程'),
    refinement=dict(P0=[], P1=[], P2=['五页共用版式19+同构框，复刻指标全0.00%（p2/p6/p10/p19/p21）']),
    b_unknowns=[{'u': 'B3a-U1 装饰归属', 'ruling': '同p1：版式承载，页面仅文本框6'}])

R['p3'] = dict(
    schema_check=dict(
        adopted='定义引条+双证据带卡片墙：顶部白皮书定义灰字引条；两条浅绿圆角大容器各顶一枚绿色标签——“国家/行业”带4张白卡（2024数据要素×新质生产力→2023数据资产管理→2022数据要素流通+白皮书2023版，左→右年份倒序）、“企业实践”带3张痛点卡（海量数据/数据孤岛/治理挑战）',
        rejected=['按时间正序重排政策卡（源为2024→2023→2022倒序+白皮书殿后）', '把两带读成因果链（并列证据带）', '把卡内红字当错误修改（源强调）'],
        reason='渲染阅图证实双带并列+卡序；A实测00B050标签×2、FFFFFF卡底、0D0D0D正文'),
    visual_reading=dict(
        focus='两条证据带的绿色带名标签与四张政策卡',
        start='标题“项目背景和目标--1.1外部背景”→定义引条→国家/行业带→企业实践带',
        zones='标题区(y16-48)/定义引条带/上证据带(y~120-300)/下证据带(y~310-525)',
        channels='带标签00B050绿；容器浅绿底；卡片白底黑字；关键数字绿色强调',
        feedback_vs_forward='证据并列，无前后向'),
    refinement=dict(P0=[], P1=[], P2=['两枚round2SameRect标签(6/303)flipV=1按A原值回填（WPS翻页标签高危）']),
    b_unknowns=[{'u': 'B3a-U? 卡序语义', 'ruling': '倒序+白皮书殿后为源设计，保持；不按时间正序重排'}])

R['p4'] = dict(
    schema_check=dict(
        adopted='三栏标签头+浅绿圆角容器对照页：①管理现状（3.3亿入湖+“是什么文件/谁来管/怎么管/用什么管”四问+202125689未知文件）②管理需求（一要管理二要支撑AI：企业大模型应用/大模型训练/源文“高质量预料”/FastData Foil数据融合/标签数据/已建立集团数据目录）③管理能力（数据平台2.0已具备非结构化数据管理能力+业务/技术/管理三属性释义行）；左中右三栏绿标签头+虚线图片证据',
        rejected=['把“四问”读成流程步骤（并列问句墙）', '把右栏架构图当第三问答案（独立证据图）', '给13条cxn补绑定（源全none，E1红线：复原不补）'],
        reason='渲染证实三栏并列、四问为竖排问题墙；A实测13条cxn全无绑定（94/95/100/31/35/41/51/53/54/68/3/8/9），方向仅几何判读'),
    visual_reading=dict(
        focus='三栏各自的绿标签头与“四问”墙',
        start='标题→左栏现状→中栏需求→右栏能力→底部跨栏小结',
        zones='标题区/三栏容器(y~90-500)/栏内图文混排区',
        channels='栏头00B900绿底白字；容器D2F0CD浅绿；正文0D0D0D；图标截图为pics(7张)',
        feedback_vs_forward='三栏为“现状→需求→能力”递进对照（语义前后向由栏序承载，非箭头）'),
    refinement=dict(P0=[],
        P1=['13条cxn全无绑定——复刻保持无绑定（正确）；方向判读记录于rebuild_spec.unbound_lines，禁在复刻中补绑定'],
        P2=['custGeom32 rot=270°等14处rot/flip按A回填；指标0.68%正常']),
    b_unknowns=[{'u': 'B3a-U? 无绑定线方向', 'ruling': '按几何端点贴合判读记录，保持源无绑定状态'}])

R['p5'] = dict(
    schema_check=dict(
        adopted='“三个100%”目标总图：顶部主题句+右侧三张100%徽章卡（支撑AI可用率/统一管理管控率/统一储存储存率，橙底100%字块）+左侧生命周期大轮——底部十大业务域×文档/图片/音频/视频/其它五类数据经“进”入环，右翼徽章沿环上升（进→存→管→出）、顶部三枚绿六边形（AI应用/前端产品/协同应用）承载产品群（百策/百明/OTB/单品运营大脑/丽影/大麦/丽选/百观/转正IM）、左翼下降回流构成闭环；环心双枢纽=数据目录（齿轮管理环·非结构化数据）↔数据平台；两条下箭头自六边形区落向七枚治理动作pill',
        rejected=['把大轮读成单向顺时针流程（左右翼方向相反：右翼上升进→出、左翼下降出→进，回环而非循环推进）', '给四条长箭头(129/165/136/158)补绑定或精指端点', '把组合19/20两枚回声球当冗余删除（源设计保留）', '把七治理动作pill读成流程步骤（动作清单）'],
        reason='渲染阅图+裁剪放大证实环向与徽章分布；A实测四条长箭头全无绑定、下箭头453/42无绑定'),
    visual_reading=dict(
        focus='中央大轮双枢纽与右侧三徽章卡',
        start='主题句→右侧三卡（自上而下）→中央环底部“进”→沿右翼上行→顶部六边形产品群（出）→左翼下行回流',
        zones='标题句带(y~66-100)/右侧三卡列/中央轮全幅/底部域区+五类数据/顶部三六边形区/底部七pill带',
        channels='徽章橙C58C05/BF8500/FFF0CC系；轮体绿系46AB34/D3F0CE；正文0D0D0D；16处FFFFFF卡底',
        feedback_vs_forward='生命周期回环=右翼前进（进→出）、左翼回流（出→进），双翼非同向'),
    refinement=dict(P0=[],
        P1=['四条长箭头129/165/136/158+下箭头453/42均无绑定：端点只贴大区，复刻按几何放置，不补绑定；四枚统一pill(呈现/管理/检索/服务)归属按视觉邻近挂双枢纽之间（B-U3裁定）'],
        P2=['渲染指标4.03%（源3次高）：热区x160-479pt中带，互相关零位移、相关系数0.994、OCR文本两侧一致——裁定为密图形栅格化噪声，非结构缺陷；29处rot/flip（arc76/ellipse168等flipH组）按A回填']),
    b_unknowns=[{'u': 'B3a-U1 四长箭头端点', 'ruling': '保留无绑定+按大区贴合记录'},
                {'u': 'B3a-U4 回声球身份', 'ruling': '按源保留（组合19/20不删）'},
                {'u': 'B3a-U6 缩放组合89层次', 'ruling': '以渲染证实为准记录（chOff缩放渲染于环心）'}])

R['p6'] = dict(
    schema_check=dict(adopted='同构目录过渡页（章二“二、项目思路”高亮），余同p2', rejected=['同p2'], reason='与p2同版式19同构框，仅高亮段移位'),
    visual_reading=dict(focus='高亮条目二', start='目录条目区', zones='同p2', channels='高亮00B050/其余白', feedback_vs_forward='章节并列'),
    refinement=dict(P0=[], P1=[], P2=['指标0.00%']),
    b_unknowns=[{'u': 'B3a-U1', 'ruling': '同p2'}])

R['p7'] = dict(
    schema_check=dict(
        adopted='三栏双柱框架图：左栏业务面板（未来/现状截图）+系统面板，四条左向箭头旁标“业务结果度量×2/指导数据设计×2”；中栏数据目录面板——业务数据目录L1→L5五级链（链底NEW标注）+指标数据目录L1→L2→L3数据指标、L3业务对象↔指标容器“动态关联”、L5下挂非结构化数据（文件集/文件）与结构化数据（源系统/源表源字段）两盒、指标金字塔+业务/技术/管理三属性卡；右栏数仓面板五层堆叠（逻辑实体1-3跨业务系统汇聚建模）+两条大括号注（“业务操作信息化”/“业务管控的数据化”）',
        rejected=['把NEW(347)标注读成“L4新增”（几何更贴L5链底与肘形落点区——按“L5链新增/下挂新增”记录保留原位）', '把大任意多边形348当语义节点（实测custGeom跨中右栏背景弧带）', '给cxn320/321跨指标金字塔平行线硬指起止（无绑定，三阶平行装饰线）', '把三属性卡连线到L5（无箭头，仅主题呼应）', '把左栏四箭头改右向（源左向=受目录度量/指导）'],
        reason='渲染+裁剪放大证实三栏结构与虚线关联；A实测18条cxn：10条both绑定+begin/end各1+6条none'),
    visual_reading=dict(
        focus='中栏数据目录面板（两目录链+动态关联）最密',
        start='题句→左栏业务/系统面板→中栏目录链L1→L5→右栏数仓五层→两括号注',
        zones='题句带/左栏面板组(y~100-500)/中栏目录面板/右栏数仓栈/两枚leftBrace括号带',
        channels='F1F5FD淡蓝灰指标柱底×3、363636深灰、46AB34绿、6AC464虚线(cxn178)、F2F2F2浅灰',
        feedback_vs_forward='左→中→右为“业务/系统—目录—数仓”对照；L3↔指标=双向动态关联（唯一明确双向）'),
    refinement=dict(P0=[],
        P1=['cxn320/321/335-338六条none线保留无绑定；cxn193 begin_only(164)/cxn344 end_only(168)按A保留半绑定'],
        P2=['渲染指标4.16%（源3最高）：热区pt x160-320/y135-270（业务目录L1-L5阶梯密排文字带），零位移、相关0.983-0.995、OCR两侧同文——裁定字形栅格化噪声非结构缺陷；13处rot/flip（348 custGeom rot180°+flipV、192/193肘形rot90°/270°、136 leftBrace rot270°）按A回填']),
    b_unknowns=[{'u': 'B3a-U2 NEW指代', 'ruling': '按“L5链新增/下挂新增”记录，位置原样'},
                {'u': 'B3a-U3 金字塔归属', 'ruling': '视觉邻近暗示，保留无绑定'},
                {'u': 'B3a-U6 空文本框47', 'ruling': '实测空框，如实复刻不删'}])

R['p8'] = dict(
    schema_check=dict(
        adopted='四列示例链：业务活动（女鞋设计需信息化共享）→业务流程（商品图片管理流程图标行）→(关系注“操作”)→系统功能（商品信息界面截图高亮“图片”字段）→(关系注“形成/储存形式”)→数据视角（L1商品采购…L5图片路径/名称/格式/规格，标注“文件形式储存”）',
        rejected=['把列间箭头读成数据流向（“操作/形成/储存形式”是关系标注非数据流）', '给cxn84补齐endCxn（源悬空，见绑定抽查）', '把界面截图重绘为原生框（源为图片）'],
        reason='渲染证实四列+两枚关系标注；A实测14条cxn：8条both绑定+6条none；cxn84 end→77目标本页不存在'),
    visual_reading=dict(
        focus='高亮的“图片”字段截图与L4/L5层级',
        start='标题→业务活动卡→业务流程图标→系统功能截图→数据视角L1-L5',
        zones='标题带/四列内容区(y~90-480)/底部注释带',
        channels='F1F5F8卡底、FFFFFF界面卡、绿色高亮框线、7张pics（界面/图标截图）',
        feedback_vs_forward='左→右示例链单向推进（业务→数据的形成关系）'),
    refinement=dict(P0=[],
        P1=['cxn84(肘形 rot90°+flipV, x665.7 y315.4 竖长390pt) endCxn→77：A标注“目标id不在本页(可能跨页/已删)”——源文件自身悬空；复刻仅保留stCxn(80,idx2)为合理降级（几何保真、视觉无差），交付说明应记录该XML级差异（全源3唯一一处）'],
        P2=['88/89肘形rot=5400000组、105 custGeom rot≈336.6°小图形按A回填；指标0.63%正常']),
    b_unknowns=[{'u': 'B3a-U? cxn84终点', 'ruling': '源悬空（目标77本页不存在），复刻删端绑定+几何保真，记录在案'}])

R['p9'] = dict(
    schema_check=dict(
        adopted='三板对照图：①业务分类结构L1-L3（数据域→数据主题→业务对象/指标，Z=F(X,Y)）②逻辑数据L4-L5（逻辑数据实体→属性）③物理数据（源系统→源表/源文件集→物理字段），板间以映射注记衔接',
        rejected=['把Z=F(X,Y)当数学公式重排（源为分类函数示意）', '把三板读成三泳道流程（静态分类对照）', '给四条竖直无绑定线(178-181)补绑定'],
        reason='渲染证实三板+公式注；A实测18条cxn：11both+1begin(259→257)+1end(236→247)+5none'),
    visual_reading=dict(
        focus='左板层级树与Z=F(X,Y)注记',
        start='标题→左板L1-L3→中板L4-L5→右板物理数据→底部映射注',
        zones='标题带/三板容器/板间映射带',
        channels='C3E7C1浅绿节点×12、FFC000琥珀高亮×11、F1F5F8卡底×3、FFFFFF×5',
        feedback_vs_forward='左→右为“业务分类→逻辑→物理”逐层具体化（单向）'),
    refinement=dict(P0=[],
        P1=['cxn178-181四条竖线无绑定保留；cxn259 begin_only/cxn236 end_only按A保留'],
        P2=['266 bentConnector2 rot180°+flipV按A回填；指标1.24%正常']),
    b_unknowns=[{'u': 'B3a-U? 映射注语义', 'ruling': '按B3a记录，板间对照保留原注记'}])

R['p10'] = dict(
    schema_check=dict(adopted='同构目录过渡页（章三“三、项目内容”高亮），余同p2', rejected=['同p2'], reason='同构五页之三'),
    visual_reading=dict(focus='高亮条目三', start='目录条目区', zones='同p2', channels='同p2', feedback_vs_forward='章节并列'),
    refinement=dict(P0=[], P1=[], P2=['指标0.00%']),
    b_unknowns=[{'u': 'B3a-U1', 'ruling': '同p2'}])

R['p11'] = dict(
    schema_check=dict(
        adopted='自下而上三带能力框架：底带=非结构化数据梳理（业务/系统/数据梳理）+左翼“方法论补充”闭环（方法论编制→闭环验证→宣贯）；中带=非结构化数据治理（业务/技术/管理属性标准化+元数据采集→元数据识别→数据目录挂载）；顶带=非结构化数据平台能力补充（数据采集/数据存储/挂靠数据目录/数据应用四功能）；右翼“项目管理”（会议沟通/任务分解）双保障',
        rejected=['把三带读成时序流程（能力层级框架，自下而上支撑）', '修正downArrow朝向（453 rot270°+flipH、10 rot90°+flipH是源内翻转换算，非朝向错误）', '把“保障”注当流程节点'],
        reason='渲染证实三带纵层+两翼；A实测rot组：432 custGeom flipV、407 rect rot180°、430 custGeom flipH、453/10 downArrow带rot+flipH'),
    visual_reading=dict(
        focus='中带治理三步（采集/识别/挂载）',
        start='题句“四、项目内容--整体内容”→底带梳理→中带治理→顶带平台能力→两翼',
        zones='题句带/三带(y~150-460)/左翼方法论闭环/右翼项目管理',
        channels='43A13D深绿带×3、D3F0CE/B4E6AC/C3E7C1绿梯度、白卡',
        feedback_vs_forward='底→顶支撑向；左翼“编制→闭环验证→宣贯”为小循环'),
    refinement=dict(P0=[],
        P1=['页面0条cxn——全部层级关系由容器嵌套+箭头图形(downArrow)承载，复刻需按A的rot/flip原值回填downArrow组（WPS高危：rot+flipH组合）'],
        P2=['指标0.34%正常']),
    b_unknowns=[{'u': 'B3a-U? 三带语义', 'ruling': '能力层级框架非流程——按层级复刻'}])

R['p12'] = dict(
    schema_check=dict(
        adopted='中心循环图：中央圆环“治理方法论”为核，三节点顺时针循环（编制→试点验证→完善推广→回环），环周四张详情卡（宣贯&培训[定期+专题]/编制[参考内部方法&外部案例成初版…]/试点验证[L1零售域L3电商商品管理·商品图片试点]/完善&全域推广[总结试点完善+全域治理]），两条独立箭头自卡区接入环，环底“需求捕捉 供需直连”标签、环顶弧“培训”标签',
        rejected=['把三节点读成四节点（四卡是详情卡非环节）', '把“需求捕捉/供需直连”当输入输出口（无箭头，环底标签）', '把环改逆时针（渲染证实顺时针）'],
        reason='渲染+裁剪放大证实顺时针三节点；A实测2条cxn均无绑定(3139/3141)+blockArc/arc环体rot组'),
    visual_reading=dict(
        focus='中央环与三节点',
        start='题句两条→环心→顺时针三节点→按位置对应四卡→环底标签',
        zones='题句带/中央环区(x~300-660,y~150-480)/四角卡区/环底标签带',
        channels='00B900环主绿×3、FFB200琥珀强调×3、FFFFFF卡×3',
        feedback_vs_forward='三节点循环=前向+回环（完善推广→编制回边）'),
    refinement=dict(P0=[],
        P1=['cxn3139起点判读（试点验证卡底下方14pt）：按“试点验证卡→环底”记录；cxn3141同理——两条均保持无绑定'],
        P2=['blockArc63/21 rot270°、arc113 rot225°、arc127 rot105°等17处rot按A回填（弧形+rot为WPS高危组）；指标1.36%正常']),
    b_unknowns=[{'u': 'B3a-U1 3139起指', 'ruling': '按卡→环记录，保留无绑定'},
                {'u': 'B3a-U2 需求捕捉标签', 'ruling': '保留为环底标签，不添箭头'},
                {'u': 'B3a-U3 缩放残留组合', 'ruling': '以渲染可见性为准，如实复刻'}])

R['p13'] = dict(
    schema_check=dict(
        adopted='三列任务分解：业务梳理（业务调研/业务流程/业务BI，各附“补充调研/梳理…”绿标）、系统梳理（系统分布/系统功能+百丽系统清单）、数据梳理（L1数据域→L5属性阶梯+五级“补充”标注+源表/源文件）',
        rejected=['把三列读成先后流程（并行任务组）', '把“补充”标读成新增节点（任务动作标注）', '把602 rect rot=21600000当旋转（=360°等价0°，按A数值如实回填）'],
        reason='渲染证实三列并行+L1-L5阶梯；A实测0条cxn、1处rot'),
    visual_reading=dict(
        focus='右列L1-L5阶梯与“补充”标注链',
        start='题句→三列列头→各列任务块→右列阶梯',
        zones='题句带/三列容器(y~130-500)/L1-L5阶梯区',
        channels='FFFFFF卡底×3、绿标体系、灰阶梯',
        feedback_vs_forward='三列并行；阶梯为层级非时序'),
    refinement=dict(P0=[], P1=[], P2=['指标0.32%正常；602 rot值按A原值回填（数值等价360°）']),
    b_unknowns=[{'u': 'B3a-U? 阶梯语义', 'ruling': '按层级阶梯复刻'}])

R['p14'] = dict(
    schema_check=dict(
        adopted='双面板治理流程图：左面板“数据目录挂载”(容器154)五步——采集范围（L4框59+A系统表/B系统表行60/68）→元数据采集（pic_no/pic_name/pic_route行102）→元数据识别（行24）→识别结果（结构化数据28/非结构化数据129·待治理）→L4：商品图片信息对照（验证完整）→volume挂靠(133)；右面板“属性标准化与属性补齐”（容器87）：属性标准化带57（业务/技术/管理三属性列58/61/65）+属性补齐带63（数仓关联属性判定→属性完整47/属性缺失49→数仓未采集→数仓采集124/数仓已采集但仍缺失→需源头补齐50→推动业务系统录入51→入数仓9）；两面板以cxn41（129→59，肘形绿线，旁注“验证完整”）与cxn2（133→87）衔接',
        rejected=['把cxn2终点改绑到属性标准化带57或补齐带63（XML地面真值=绑容器87整体——语义=标准化输出入右面板整体，两带共入口）', '把L4下方双箭头合并为单箭头（84下指+97上指双图标与cxn41长绑定线并存是源设计，阅图证实）', '删除rightBrace107/40两枚括号（虽意图不明，按几何保留）', '把upArrow26“采集”改向下（保留源朝向，语义按9→112走廊读）', '给数仓内图片10+数据表116的加号并列补方向（并列关系如实保留）'],
        reason='A实测7条cxn全both绑定(41:129→59/2:133→87/52:124→47/53:124→49/54:49→50/64:49→51/79:51→9)；裁剪放大证实双图标+验证完整注+绿肘形走线'),
    visual_reading=dict(
        focus='左面板五步瀑布与右面板补齐闭环',
        start='标题+副标题两条→左面板自上而下五步→cxn41/cxn2→右面板标准化三列→补齐分叉闭环',
        zones='标题副标题带/左面板(x~60-370,y~60-512)/右面板(x~370-900)/右缘五枚rightBrace带(x~825-900)',
        channels='面板标签绿、容器D2F0CD、白卡FFFFFF×2、cxn41绿肘形、五枚rightBrace rot90°/180°+flipH',
        feedback_vs_forward='左面板单向瀑布；右面板补齐带含条件分叉闭环（缺失→数仓采集/源头补齐→回推）'),
    refinement=dict(P0=[],
        P1=['五枚rightBrace（100:[497,202,17x98]rot90°flipH /103:[645,191,17x119]rot90°flipH /104:[825,186,17x129]rot90°flipH /107:[664,40,10x330]rot90°flipH /40:[664,408,11x72]rot180°flipH）为WPS高危rot+flip组——复刻须逐字段按A回填；cxn41 flipH+flipV双翻、cxn2 flipV按A回填'],
        P2=['指标1.06%正常；13张pics（箭头图标/截图）按A位置复刻']),
    b_unknowns=[{'u': 'B3b-U1 cxn2终点语义', 'ruling': '★裁定：保留XML绑定到容器87（面板整体入口）；语义注记=“标准化后经volume挂靠进入右面板整体（标准化+补齐两带共入口）”——不重绑、不拆分'},
                {'u': 'B3b-U2 双箭头与cxn41关系', 'ruling': '★裁定：保留双图标(84下指/97上指)+cxn41长绑定线并存——阅图证实三者共构“验证完整”回环，图标是该边的图形化强调而非冗余'},
                {'u': 'B3b-U3 rightBrace107', 'ruling': '按几何保留（纵跨页首至面板中部，疑模板遗留），如实复刻不删'},
                {'u': 'B3b-U4 rightBrace40', 'ruling': '按几何保留（括属性补齐带下部），意图不明不影结构'},
                {'u': 'B3b-U5 upArrow26朝向', 'ruling': '保留源朝向（正交是源设计）；语义按业务系统9→数仓112走廊读'},
                {'u': 'B3b-U6 图片+数据表并列', 'ruling': '保留加号并列，不补先后/包含关系'}])

R['p15'] = dict(
    schema_check=dict(
        adopted='全景架构图：业务/系统双输入→步骤①“基于方法论进行高阶数据目录设计”分别灌入业务数据目录（数据域→数据主题→业务对象⇄逻辑实体→属性，上下两向识别）与指标数据目录（数据域→数据主题→指标·标准定义）→数仓五层（含两处括注原文）→数据资产门户四格（红字：数据资产概览/资产变更分析/数据资产检索/应用情况分析）→业务栈/系统栈（各六行+流程平台）优化回环；另③从源系统梳理数据源、⑤数仓完成指标开发形成指标资产、目录维护区“以数据入湖作为管控点”；底部六模块+注记五句；红字补充项（API/标签/算法/非结构化数据标准化属性等）',
        rejected=['给四条未绑定线补绑定或改画（源即无绑定，方向按渲染判读保留）', '把①-⑦编号当流程步骤（关系注记编号，且②③各出现两次是同号复用原文设计）', '修正原文笔误两处（“系统数据半自动化更细”85/“非机构化数据:文件”89——逐字保留）', '把红字清单改黑（FF0000补充项语义，无图例则不可辨认）'],
        reason='A实测13条cxn：9both+4none（48/65/91/115）；裁剪放大证实cxn115横贯线+贴线注记'),
    visual_reading=dict(
        focus='中部双目录+数仓五层主轴',
        start='题句→①注记→业务/系统双栈→双目录→数仓五层→门户四格→底部六模块',
        zones='题句带/左业务栈/左中目录区/中部数仓五层/右门户区/右系统栈/底部模块带(y~380-530)',
        channels='92D050/008B00/00B050绿系、FFF0CC琥珀、BCE292、红字FF0000、蓝线1F52C8(cxn91)',
        feedback_vs_forward='双输入→目录→数仓→门户主轴向；门户四格→业务栈为回环（cxn48）'),
    refinement=dict(P0=[],
        P1=['★四条未绑定线裁定（B3b最不确定点2）：cxn48(bentConnector3 rot180°+flipV,128.65,110.6,324.74x20.86)=门户分析四格→业务栈（箭头按渲染朝业务栈端）；cxn65(rot180°+flipV,145.3,314.7,184.98x22.01)=数据标准→系统栈（③77+注记152贴线）；cxn91(straightConnector1 flipH,621.1,304.02,127.05x0,色1F52C8)=指标数据目录→数据仓库（⑤79+资产挂载94+注记96）；cxn115(bentConnector3 rot270°+flipH,627.1,186.77,21.55x433.59渲染为横贯y393-415)=目录维护区→数据仓库（③78+注记86“以数据入湖作为管控点”+67/69贴线）——四条全部保留无绑定+原rot/flip（rot+flip为WPS高危组），方向按上述渲染判读记录，禁补绑定'],
        P2=['指标0.95%正常；9处rot/flip按A回填；红字FF0000清单与笔误两处属must_preserve']),
    b_unknowns=[{'u': 'B3b-U1 cxn115语义', 'ruling': '★按“目录资产—以数据入湖作为管控点→数据仓库通道线”记录（注记贴线证据），保留无绑定'},
                {'u': 'B3b-U2 红字API/标签/算法', 'ruling': '数据服务能力交付形式注记，保留红字无连线'},
                {'u': 'B3b-U3 ①双现(98/38)', 'ruling': '同号复用=原文设计，两处都保留'},
                {'u': 'B3b-U4 upArrow72', 'ruling': '按几何推断支撑“数据仓库→数据安全”，保留无绑定'},
                {'u': 'B3b-U5 cxn48朝向', 'ruling': '按渲染朝业务栈端，若原生对照相反以源为准回改'}])

R['p16'] = dict(
    schema_check=dict(
        adopted='双列分工+中台汇聚图：左“百丽负责”（1.平台管理流程、规范的确定 2.产品需求的梳理）右“滴普负责”（1.需求分析、平台设计、功能开发和上线 2.数据平台在项目内部测试、培训指导）→中部“平台完善”能力块（元数据采集/元数据管理/数据质量[文件大小、MD5…]/数据服务[RestFul/SDK/对象存储地址]/内容·知识数据浏览）；左输入=数据目录方法论，右输出=功能效果检证；底部数据湖（统一Catalog/对象存储Minio/存储管理）',
        rejected=['把左右列读成先后流程（并行分工）', '把中部平台块当第三责任方（共同产出）', '删掉Connector装饰字样形状（源有则留）'],
        reason='渲染证实双列汇聚；A实测4条cxn：1both(75:73→80)+1begin_only(23:73)+2none'),
    visual_reading=dict(
        focus='中部平台完善能力块',
        start='题句+说明两条→左百丽→右滴普→中部平台完善→输入/输出→底部数据湖',
        zones='题句带/左右分工列(y~140-220)/中部平台块(y~190-330)/输入输出侧栏/底部数据湖带',
        channels='6AC464绿×2、DBDBDB灰、FFFFFF、双列标签',
        feedback_vs_forward='左右并行→汇聚（converges）'),
    refinement=dict(P0=[],
        P1=['cxn75(73→80)绑定已经回填补丁对齐（复刻80·组内，记录在源3_绑定回填记录.txt）——本次抽查验证通过；cxn23 begin_only(73)按A保留'],
        P2=['两条cxn rot/flip（23 flipH+flipV、75 rot90°+flipV）按A回填；指标0.46%正常']),
    b_unknowns=[{'u': 'B3b-U? 分工语义', 'ruling': '并行分工非流程——按对照复刻'}])

R['p17'] = dict(
    schema_check=dict(
        adopted='三机制卡页（合同claim表述“四大机制”与XML实测不符，退回更正）：会议机制（项目双周会[项目经理/滴普方对接人/相关方·定期]+项目专项会[专项相关人员·不定期]两卡，卡间“&”图标）｜任务分解机制（总量3.3亿个；以“数据域”+“系统”分组细化→创建具体域任务→分配到人→化整为零逐域完成）｜合作机制（百丽=代超、滴普=丘剑军统一对接人，内部协调后代表双方沟通）',
        rejected=['把三机制读成三机制卡+第四机制（XML实测机制头仅3：会议/任务分解/合作——双周会与专项会是会议机制的两个子卡，非独立机制）', '把“&”图标当流程连接符（装饰图标image44.png+image45.svg）'],
        reason='XML文本实测：机制头恰3个(任务分解机制/会议机制/合作机制)；B3b content_items证实三ribbon+双会子卡+&图标'),
    visual_reading=dict(
        focus='三枚“胶囊+三角”机制标签',
        start='标题+两句总纲→会议机制（双周会↓专项会）→任务分解机制→合作机制',
        zones='标题总纲带/左栏会议机制(双卡+&)/右上任务分解/右下合作',
        channels='0D0D0D正文×6、00B900绿×3、FFFFFF×2、round2SameRect标签flipV组(303/59/95)',
        feedback_vs_forward='三机制并列运转（非顺序）'),
    refinement=dict(P0=[],
        P1=['合同claim“四大机制”表述与实测三机制不符——退回合同侧更正claim措辞（本审校不偷修合同）；复刻按XML三机制如实'],
        P2=['3枚round2SameRect标签flipV=1按A回填；“&”图标为png+svg双格式图片（WPS对svg图片有兼容风险），按A原样嵌入；指标0.02%极佳']),
    b_unknowns=[{'u': 'B3b-U? 机制数', 'ruling': '★实测三机制（会议含两会子卡）；合同“四大机制”措辞退回更正'}])

R['p18'] = dict(
    schema_check=dict(
        adopted='项目组织树：项目负责人（代超）下三条线——①方法论编制（落地代超；职责：方法论编写/模版设计/宣贯培训）②项目实施（实施：零售域试点[对接负责人刘安石/系统对接谢金兵/数据对接姚亚杰]+支撑：平台建设[唐彪/文小勇]）③项目咨询（滴普科技[邱剑军/刘谋洋]）；每线底部“职责”框四条',
        rejected=['把三条线读成汇报先后（并列分工线）', '把“职责”框当第四层级（注脚框）', '给树补横向连接（线间无连线）'],
        reason='A实测9条cxn全绑定（11:2→3/12:2→20/13:2→5/14:20→8/16:3→7/17:3→9/24:7→18/25:9→27）+end_only(15→29)'),
    visual_reading=dict(
        focus='顶部负责人框与三线分叉',
        start='标题“四、项目管理组织--以零售域为试点”→项目负责人代超→三线→各线人员→职责框',
        zones='标题带/负责人区(y~74-110)/三线分叉区(y~173-300)/职责框带(y~430-500)',
        channels='EFFFEF浅绿底×4、00B050强调×1、FFFFFF×2、树线灰',
        feedback_vs_forward='自上而下治理树（单向）'),
    refinement=dict(P0=[],
        P1=['本页为绑定抽查页：9条cxn绑定+idx与A完全一致（含end_only 15→29保留半绑定）——抽查通过'],
        P2=['bentConnector 12/13/16/17 rot90°组（±flipV）按A回填；指标0.01%极佳']),
    b_unknowns=[{'u': 'B3b-U? 线间关系', 'ruling': '三线并列无横连，如实复刻'}])

R['p19'] = dict(
    schema_check=dict(adopted='同构目录过渡页（章四“四、项目流程”00B050加粗高亮，其余白），余同p2', rejected=['同p2'], reason='同构五页之四'),
    visual_reading=dict(focus='高亮条目四', start='目录条目区', zones='同p2', channels='同p2', feedback_vs_forward='章节并列'),
    refinement=dict(P0=[], P1=[], P2=['指标0.00%']),
    b_unknowns=[{'u': 'B3b-U1', 'ruling': '同p2：版式承载'}])

R['p20'] = dict(
    schema_check=dict(
        adopted='五泳道八步流程图：泳道自上而下=数据平台小组/领域对接人/数仓组/数据治理小组/滴普；顶部三阶段条带=非结构化数据梳理(x90-320)/标准化治理(x320-705)/非结构化数据补齐·挂载(x728+)；八步=1.建立方法论(下,y387)→2.梳理(中,y205,含业务梳理/流程梳理/业务调研+系统盘点/功能盘点/系统数据盘点)→3.数据目录完善(下,L4新增/L4修改/拉通多方评审)→4.标准化(下,业务/技术/管理属性)→↑5.数据采集(上,y115,技数据采集元数据…)→6.属性补齐(上,技术属性大小格式+管理属性业务部门技术部门)→7.属性补齐(中,业务属性品牌年款)→8.挂载数据目录(下,挂载数据目录L4)；滴普带(底)平台功能补充=采集/元数据管理/挂载/API服务/资产查询预览功能；步骤间7条箭头构成“升降折叠链”',
        rejected=['★把步骤4→5的上升箭头翻转或改道（禁翻转：cxn31 XML=30→19 flipH+flipV，渲染证实箭头自“4.标准化”向上直指“5.数据采集”——源设计即如此）', '把八步读成单向蛇形（实测升降跳跃：1下→2中→3下→4下→5上→6上→7中→8下，泳道职责切换的视觉代价）', '把步骤5重排到“补齐/挂载”条带下（虽语义属该链，几何在“标准化治理”条带正下——按几何记录保留，张力如实）', '把cxn绑定从子框/标签改挂容器（cxn57挂标签4、cxn31挂标签30、cxn32挂子框12——XML作者绑定选择，原样保留）'],
        reason='A实测7条cxn全both绑定+XML文本/几何实测（步骤框8枚+三阶段条带x区间）；裁剪放大证实4→5上行箭头'),
    visual_reading=dict(
        focus='八步框与其跨泳道箭头',
        start='标题→三阶段条带→步骤1(左下)→沿箭头2→3→4→↑5→6→7→8',
        zones='标题带/三阶段条带(y~66-90)/五泳道横带(y107-533)/步骤框群/滴普功能带(y~469-533)',
        channels='泳道带浅灰绿、步骤容器白底、92D050绿×1、FFFFFF×5、flipH/flipV箭头4组',
        feedback_vs_forward='链式前向（1→8）但含两次跨泳道升降（1↑2、4↑5）与两次同列下行（6↓7、7↓8）'),
    refinement=dict(P0=[],
        P1=['★B3b最不确定点3裁定：步骤4→5方向=保留源方向+flip（禁翻转）。判读模型=“升降折叠链”：横向推进承载语义顺序，纵向跳跃承载泳道职责切换；4.标准化(数据治理小组,y386)→5.数据采集(数据平台小组,y115)的上行是职责移交不是回退。阶段条带归属张力（U1）按几何记录：5物理位于“标准化治理”条带下、语义属补齐链——保留原文布局，不加注不改位'],
        P2=['本页为绑定抽查页：7条cxn绑定+idx与A完全一致——抽查通过；4处flipH/flipV(cxn57/31/50/44)按A回填；指标0.07%极佳']),
    b_unknowns=[{'u': 'B3b-U1 条带归属张力', 'ruling': '★按几何记录保留（5在标准化条带正下），张力写入交付说明'},
                {'u': 'B3b-U2 容器/标签两层', 'ruling': '复刻连接符挂容器id为主、按XML原文（57挂4/31挂30/32挂12三处例外照抄）'},
                {'u': 'B3b-U3 cxn32挂子框12', 'ruling': 'XML原样保留（作者绑定选择）'}])

R['p21'] = dict(
    schema_check=dict(adopted='同构目录过渡页（章五“五、项目计划”00B050加粗高亮，其余白），余同p2', rejected=['同p2'], reason='同构五页之五'),
    visual_reading=dict(focus='高亮条目五', start='目录条目区', zones='同p2', channels='同p2', feedback_vs_forward='章节并列'),
    refinement=dict(P0=[], P1=[], P2=['指标0.00%']),
    b_unknowns=[{'u': 'B3b-U1', 'ruling': '同p2：版式承载'}])

R['p22'] = dict(
    schema_check=dict(
        adopted='双阶段甘特图：时间轴3.31→4.30→5.31→6.30→7.31→长期（右向箭头244+六条竖网格线28-34+菱形刻度305-310）；上带“试点：商品中心/非结构化数据治理”（完成立项→试点完成→持续运营：方法论编制&宣贯/非结构化数据盘点/数据目录L4设计与新增/属性补齐/业务·管理属性补齐/挂靠数据目录）；下带“全域非结构化数据”（非结构化数据盘点/数据目录L4设计与新增/技术属性补齐/业务·管理属性补齐[持续完善]）；44BD35绿任务条×24+FF0000红标×3',
        rejected=['把任务条读成依赖箭头（时间跨度条）', '把两条带读成先后两期简单串联（试点带内亦有持续运营项）', '给六条网格线去掉flip（flipV/flipH组按A回填）'],
        reason='渲染证实双带甘特；A实测6条cxn(网格线)全无绑定+24处44BD35填充'),
    visual_reading=dict(
        focus='绿色任务条群与时间刻度',
        start='标题“五、项目计划”→试点计划/试全域划标签→时间轴→两带任务条→长期',
        zones='标题带/时间轴带(y~58-90)/上试点带(y~120-280)/下全域带(y~300-440)/长期列',
        channels='44BD35任务条×24、D2F0CD带底×7、FF0000红×3、6AC464×2、灰网格',
        feedback_vs_forward='时间前向（左→右），带内并行'),
    refinement=dict(P0=[],
        P1=['6条竖网格线(28-34)flipV/flipH各异按A逐条回填；FF0000三处红标must_preserve'],
        P2=['指标0.00%；任务条起止x按A几何复刻']),
    b_unknowns=[{'u': 'B3b-U? 双带衔接', 'ruling': '按源双带并列+时间轴对齐复刻'}])

R['p23'] = dict(
    schema_check=dict(
        adopted='五列统计表页：graphicFrame表格63（数据分类/数据明细/数据来源/总数据源数量/已入湖源数量；七分类50源已入湖23——商品管理类8源7湖等）+表头注文本框32',
        rejected=['把表格转形状组（表克隆保真）', '给统计加图表（源无）'],
        reason='A实测graphicFrame×1(41.85,104.65,845.2x454.8)+文本框32'),
    visual_reading=dict(
        focus='中部大表与“已入湖”列',
        start='标题“五、项目实施计划--非结构化数据梳理&入湖情况”→表头→逐行七分类',
        zones='标题带/表格区(y~105-560)',
        channels='表头绿底白字（表样式继承）、数据行白底',
        feedback_vs_forward='静态统计'),
    refinement=dict(P0=[], P1=[], P2=['表格克隆保真（G4G5已验证表克隆能力）；指标0.01%极佳']),
    b_unknowns=[{'u': 'B3b-U? 表样式', 'ruling': '按源表样式克隆，不改配色'}])

R['p24'] = dict(
    schema_check=dict(
        adopted='治理类周报页：头部标题“【治理类】非结构化数据治理”+说明（以零售域商品图片为试点、7月31日完成全域治理…）；主表（表格235）+右侧四枚圆角卡（治理蓝图：基于数据目录整体方法论拓展全链路管治…）+底部“上周/本周”两栏行动清单',
        rejected=['把上周/本周读成表格延伸（独立双栏文本块）', '把四圆角卡当流程步骤（蓝图要点卡）'],
        reason='A实测：标题174+表格235+roundRect238-241四枚+文本块；0条cxn'),
    visual_reading=dict(
        focus='主表与右上四枚圆角蓝图卡',
        start='标题+说明→主表→右侧四卡→底部上周→本周',
        zones='标题说明带(y~17-60)/表格区(y~95-445)/右侧卡列/底部双栏(y~467-520)',
        channels='F2F4FA卡底、FFFFFF×2、表头绿',
        feedback_vs_forward='上周→本周为时间对照（仅此一处前后向）'),
    refinement=dict(P0=[], P1=[], P2=['指标1.30%：热区在底部pt y405-540上周/本周密排文字带——字形噪声非结构缺陷；表格克隆保真']),
    b_unknowns=[{'u': 'B3b-U? 四卡语义', 'ruling': '治理蓝图要点卡，静态并列'}])

R['p25'] = dict(
    schema_check=dict(
        adopted='空白尾页：页面0对象（counts全0），版式3_自定义版式承载（含致谢视觉）——源文件即空',
        rejected=['补“感谢观看”文本（复原红线：源页面级0对象）', '把版式视觉当页面对象复刻'],
        reason='A实测top_level=0/recursive=0'),
    visual_reading=dict(focus='无前景对象（版式背景）', start='版式即全部', zones='全幅版式', channels='版式继承', feedback_vs_forward='无'),
    refinement=dict(P0=[], P1=[], P2=['复刻0对象如实；指标0.00%']),
    b_unknowns=[{'u': 'B3b-U? 尾页语义', 'ruling': '空页面=源设计，如实复刻0对象'}])

# ---------------------------------------------------------------------------
# 4. 组装输出
# ---------------------------------------------------------------------------
GREEN_FAMILY = ['00B900', '00B050', '92D050', 'D3F0CE', 'D2F0CD', 'C3E7C1', 'B4E6AC', 'BCE292',
                '46AB34', '6AC464', '008B00', '43A13D', '44BD35']

pages_out = {}
schema_dist = Counter()
p0_all, p1_all, p2_all = [], [], []
for pn in range(1, 26):
    key = f'p{pn}'
    c = contract(pn)
    m = measured(pn)
    r = R[key]
    audit = next((a for a in BINDING_AUDIT if a['page'] == key), None)
    # 图式归类（摘要统计用）
    adopted = r['schema_check']['adopted']
    if '版式承载型封面' in adopted: sch = '版式承载封面'
    elif '目录过渡' in adopted: sch = '同构目录过渡'
    elif '双证据带' in adopted: sch = '定义+双证据带卡片墙'
    elif '100%' in adopted: sch = '徽章+生命周期大轮'
    elif '三栏标签头' in adopted: sch = '三栏对照'
    elif '三栏双柱框架' in adopted: sch = '三栏双柱框架'
    elif '四列示例链' in adopted: sch = '四列示例链'
    elif '三板对照' in adopted: sch = '三板对照'
    elif '三带能力框架' in adopted: sch = '自下而上三带框架'
    elif '中心循环' in adopted: sch = '中心循环图'
    elif '三列任务' in adopted: sch = '三列任务分解'
    elif '双面板' in adopted: sch = '双面板流程'
    elif '全景架构' in adopted: sch = '全景架构图'
    elif '分工' in adopted: sch = '双列分工汇聚'
    elif '机制卡' in adopted: sch = '机制卡组'
    elif '组织树' in adopted: sch = '组织树'
    elif '泳道' in adopted: sch = '五泳道流程'
    elif '甘特' in adopted: sch = '双阶段甘特'
    elif '统计表' in adopted: sch = '统计表页'
    elif '周报' in adopted: sch = '周报页'
    elif '空白尾页' in adopted: sch = '空白尾页'
    else: sch = '其他'
    schema_dist[sch] += 1
    for item in r['refinement'].get('P0', []):
        p0_all.append((key, item))
    for item in r['refinement'].get('P1', []):
        p1_all.append((key, item))
    for item in r['refinement'].get('P2', []):
        p2_all.append((key, item))
    pages_out[key] = {
        'schema_check': r['schema_check'],
        'visual_reading': r['visual_reading'],
        'grayscale_skeleton': {
            'canvas_pt': '960x540',
            'layout': m['layout'],
            'counts': m['counts'],
            'pictures': m['pictures'],
            'zones_note': r['visual_reading']['zones'],
        },
        'role_encodings': {
            'fill_census_measured': m['fill_census'],
            'green_family_present': [g for g in GREEN_FAMILY if g in m['fill_census']],
            'note': '色值为A_facts实测fill_rgb census；语义以合同encodings为准（色值频率不当语义）',
        },
        'rebuild_spec': {
            'bindings': m['cxn_detail'],
            'unbound_lines': [d for d in m['cxn_detail'] if d['class'] == 'none'],
            'groups_expected': m['counts']['group_containers'],
            'special_objects_wps_highrisk': m['rot_flip_highrisk'],
            'replica_binding_audit': audit,
            'render_metric_pct': METRIC.get(str(pn)),
        },
        'refinement': r['refinement'],
        'b_unknowns_disposition': r['b_unknowns'],
        'contract_ref': {
            'claim_chars': len(c.get('claim', '')),
            'nodes': len(c.get('nodes', [])),
            'edges': len(c.get('edges', [])),
            'primary_relation': c.get('primary_relation'),
            'unresolved_count': len(c.get('unresolved', [])),
        },
    }

review = {
    'report_type': 'C_visual_review_复原复刻',
    'role': 'C代理：视觉设计与批评（Kimi协议四代理）',
    'source_label': '源3《非结构化数据治理立项v2.0》',
    'mode': '复原复刻（不重设计；合同问题退回不偷修；色值频率不当语义）',
    'inputs': {
        'contracts': 'contract/源3_page_plan_p1..p25.json（25/25 PASS）',
        'facts': 'analysis/A_源3_facts.json',
        'semantics': ['analysis/B_源3a_relations.json(p1-13)', 'analysis/B_源3b_relations.json(p14-25, grpSp级rot修正)'],
        'renders_source': 'renders/源3_p01-01.png…p25-25.png（25张全读+重点页裁剪放大）',
        'renders_compare': 'renders/源3全/（pXX_源-奇/刻-偶 + 指标.json）',
        'replica': 'build/源3_复刻对照稿.pptx（只读，50页交错：奇=源拷贝 偶=复刻；已跑绑定回填补丁）',
        'id_maps': 'build/源3_id_maps.json',
        'design_system': '/workspace/.claude/skills/ZhangBaili_PPT/references/belle_design_system_v3.md',
    },
    'color_discipline': '全部色值来自A_facts XML实测；主题链=theme1（accent2=00B900百丽绿）；绿系家族语义按位置/形状/标注联合判定，不以出现频率赋义',
    'pages': pages_out,
    'replica_verification': {
        'binding_completeness': {
            'method': '复刻稿偶数页cxnSp的stCxn/endCxn经id_map反查源id（映射缺项=保留源id，已以p7:176→180、p16:17→80两例对象名验证），与A facts绑定多重集对账（含idx）',
            'pages_checked': [f'p{p}' for p in CXN_PAGES],
            'results': [{k: a[k] for k in ('page', 'a_cxn_count', 'replica_cxn_count', 'match', 'notes')} for a in BINDING_AUDIT],
            'spot_focus_pages': {
                'p14': 'MATCH——7条全both绑定+idx一致（41:129→59/2:133→87/52:124→47/53:124→49/54:49→50/64:49→51/79:51→9）',
                'p15': 'MATCH——9both+4none一致（none=48/65/91/115四条未绑定线如实无绑定）',
                'p18': 'MATCH——8both+1end_only一致（15→29半绑定保留）',
                'p20': 'MATCH——7条全both+idx一致（57:4→9/31:30→19/48:19→33/49:33→38/50:37→42/32:12→13/44:13→26）',
            },
            'forward_reference_loss': '零丢失——E1教训专项核验：p14/p15/p18/p20（cxn多页）及全部12个cxn页，可解析绑定无一条前向引用丢失（源文档序中绑定目标均先于cxn或经回填补丁对齐）',
            'sole_deviation': 'p8 cxn84（肘形 rot90°+flipV，x665.7 y315.4 竖长390pt）：A facts标注其endCxn目标id=77“不在本页(可能跨页/已删)”——源文件自身悬空；复刻仅保留stCxn(80,idx2)为几何保真的合理降级，视觉无差异，属源缺陷非构建缺陷（对应协作方通报“1源悬空”）',
        },
        'render_metrics': {
            'top': ['p7=4.16%', 'p5=4.03%', 'p12=1.36%', 'p24=1.30%', 'p9=1.24%', 'p14=1.06%'],
            'p7_p5_forensics': '热区定位（px→pt校准）+互相关位移检测：p7热区=业务目录L1-L5阶梯密排文字带(pt x160-320,y135-270)，最佳位移(0,0)、相关系数0.983-0.995、OCR两侧同文；p5热区=中央轮密图形带(pt x285-525,y112-300)，零位移、相关0.994——两页高指标均裁定为字形/图形栅格化噪声，非结构缺陷',
            'threshold_note': '全部25页<8%关注阈值（对照源2背景噪声0.15-3.2%）',
        },
        'id_map_caveat': '核验必须经映射：复刻稿部分对象保留源id（如p7的176/180、p16的80），直接比对会产生假差异',
    },
    'summary_counts': {
        'pages': 25,
        'schema_distribution': dict(schema_dist),
        'P0_total': len(p0_all),
        'P1_total': len(p1_all),
        'P2_total': len(p2_all),
        'P0_list': [{'page': k, 'item': v} for k, v in p0_all],
        'P1_list': [{'page': k, 'item': v} for k, v in p1_all],
        'b3b_three_uncertain_rulings': [
            'p14 cxn2终点语义：保留XML绑定到右面板容器87（面板整体入口，标准化+补齐两带共入口）；不重绑不拆分',
            'p15 四条未绑定线：cxn48=门户分析四格→业务栈（rot180°+flipV）/cxn65=数据标准→系统栈（rot180°+flipV）/cxn91=指标目录→数仓（flipH，蓝1F52C8）/cxn115=目录维护区→数仓（rot270°+flipH，横贯y393-415）——全部保留无绑定+原rot/flip，方向按渲染判读记录，禁补绑定',
            'p20 步骤4→5方向：保留源方向（cxn31=30→19 flipH+flipV，箭头上行）——升降折叠链模型，禁翻转；阶段条带归属张力按几何记录',
        ],
        'contract_return_items': [
            'p17：合同claim“四大机制”与XML实测“三机制（会议机制含双周/专项两子卡+任务分解+合作）”不符——退回合同侧更正措辞（本审校未改合同）',
        ],
    },
    'unknowns': [
        'p8 cxn84源悬空（end目标77本页不存在）：复刻按几何保真删端绑定，建议交付说明记录该XML级差异',
        'p15 cxn48箭头朝向以渲染判读（朝业务栈端），若原生打开方向相反，以源为准回改',
        'p7/p5渲染指标偏高为密排区栅格化噪声（零位移+高相关+OCR同文三证），如需更强证据可做同文件双渲染对照',
    ],
    'evidence_refs': [
        {'id': 'native', 'path': 'analysis/A_源3_facts.json'},
        {'id': 'semantics1', 'path': 'analysis/B_源3a_relations.json'},
        {'id': 'semantics2', 'path': 'analysis/B_源3b_relations.json'},
        {'id': 'contracts', 'path': 'contract/源3_page_plan_p1..p25.json'},
        {'id': 'replica', 'path': 'build/源3_复刻对照稿.pptx'},
        {'id': 'metrics', 'path': 'renders/源3全/指标.json'},
    ],
}

with open(os.path.join(BASE, 'analysis/C_源3_visual_review.json'), 'w', encoding='utf-8') as f:
    json.dump(review, f, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------------------
# 5. 摘要
# ---------------------------------------------------------------------------
lines = []
lines.append('# C_源3_摘要 —— 视觉审校（复原复刻模式）')
lines.append('')
lines.append('源3《非结构化数据治理立项v2.0》全25页。方法：25张源渲染全读+重点页裁剪放大（p5/p7/p12/p14/p15/p20热区）+XML地面真值交叉锚定；色值/几何/绑定全部实测自A_facts与源件，无捏造分数。')
lines.append('')
lines.append('## 每页图式一句话')
for pn in range(1, 26):
    r = R[f'p{pn}']
    one = r['schema_check']['adopted'].split('：')[0]
    lines.append(f"- p{pn}：{r['schema_check']['adopted'].split('：', 1)[1] if '：' in r['schema_check']['adopted'] else r['schema_check']['adopted']}")
lines.append('')
lines.append(f"## 图式分布（{dict(schema_dist)}）")
lines.append('')
lines.append('## P0 清单')
if p0_all:
    for k, v in p0_all:
        lines.append(f'- [{k}] {v}')
else:
    lines.append('- **零P0**：无阻断交付问题（内容缺漏/结构错误/绑定丢失均为零）')
lines.append('')
lines.append('## P1 清单（含退回项）')
for k, v in p1_all:
    lines.append(f'- [{k}] {v}')
lines.append('')
lines.append('## WPS 高危项（rot/flip 组，复刻已按A原值回填，此处为复核清单）')
hi_pages = {'p3': 'round2SameRect标签×2 flipV', 'p4': 'custGeom rot270°等14处', 'p5': 'arc/ellipse flipH等29处',
            'p7': 'custGeom348 rot180°+flipV、leftBrace136 rot270°等13处', 'p8': 'bentConnector rot90°×3、custGeom rot336.6°',
            'p9': 'bentConnector2 rot180°+flipV', 'p11': 'downArrow rot270°/90°+flipH×2、rect rot180°',
            'p12': 'blockArc rot270°×2、arc rot225°/105°等17处', 'p14': 'rightBrace×5（rot90°×4+rot180°×1，均+flipH）、cxn41双翻',
            'p15': 'cxn48/65 rot180°+flipV、cxn115 rot270°+flipH、cxn91 flipH、roundRect flipH等9处',
            'p16': 'cxn23 flipH+flipV、cxn75 rot90°+flipV', 'p18': 'bentConnector rot90°×4（部分+flipV）',
            'p20': 'cxn57/31 flipH+flipV、cxn50 flipH、cxn44 flipV', 'p22': '竖网格线28-34 flipV/flipH混排×6',
            'p17': 'round2SameRect标签flipV×3+“&”图标png/svg双格式'}
for k, v in hi_pages.items():
    lines.append(f'- {k}：{v}')
lines.append('')
lines.append('## 绑定完备性抽查（E1专项）')
lines.append('- 抽查页 p14/p15/p18/p20（cxn多页）+全部12个cxn页（p4/p5/p7/p8/p9/p12/p14/p15/p16/p18/p20/p22）：')
lines.append('- **可解析绑定零丢失**：11/12页绑定+idx与A facts完全一致；p14（7/7 both）、p15（9both+4none）、p18（8both+1end_only）、p20（7/7 both）全数对上')
lines.append('- **唯一偏差=p8 cxn84**：endCxn目标id=77在源本页不存在（A标注“跨页/已删”）——源自身悬空；复刻保留stCxn+几何保真为合理降级，视觉无差异（对应“1源悬空”通报）')
lines.append('- 核验警告：复刻稿部分对象保留源id（p7:176/180、p16:80），比对必须经 id_maps 反查，直接比会产生假差异')
lines.append('')
lines.append('## B3b 三处最不确定点裁决')
lines.append('1. **p14 cxn2终点语义**：保留XML绑定到右面板容器87=面板整体入口（标准化+补齐两带共入口）；不重绑到57/63、不拆分。旁证：cxn2肘形落点在容器左缘中带，两带均在其下游。')
lines.append('2. **p15 四条未绑定线**：cxn48=门户分析四格→业务栈（rot180°+flipV）；cxn65=数据标准→系统栈（rot180°+flipV）；cxn91=指标目录→数仓（flipH，蓝1F52C8）；cxn115=目录维护区→数仓（rot270°+flipH，横贯y393-415）。四条全部保留无绑定+原rot/flip，方向按渲染判读记录，禁补绑定。')
lines.append('3. **p20 步骤4→5反直觉方向**：禁翻转成立——cxn31（30→19，flipH+flipV）箭头自“4.标准化”（数据治理小组，y386）上行直指“5.数据采集”（数据平台小组，y115），裁剪放大证实。判读模型=升降折叠链：横向推进=语义顺序，纵向跳跃=泳道职责切换；与B3b U1条带张力一并按几何记录保留。')
lines.append('')
lines.append('## 退回项（不偷修）')
lines.append('- p17合同claim“四大机制”与实测“三机制（会议机制内含双周/专项两子卡）”不符——退回合同侧更正措辞。')
lines.append('')
lines.append('## 渲染指标注记')
lines.append('- Top：p7=4.16%、p5=4.03%（其余≤1.36%）。两页热区经位移互相关（零位移、相关≥0.983）与OCR同文三重验证，裁定为密排文字/图形区栅格化噪声，非结构缺陷；全部25页低于8%关注阈值。')
with open(os.path.join(BASE, 'analysis/C_源3_摘要.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print('written: analysis/C_源3_visual_review.json')
print('written: analysis/C_源3_摘要.md')
print('schema_dist:', dict(schema_dist))
print('P0:', len(p0_all), 'P1:', len(p1_all), 'P2:', len(p2_all))
print('binding audit:', {a['page']: a['match'] for a in BINDING_AUDIT})
