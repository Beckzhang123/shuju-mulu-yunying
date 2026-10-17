# -*- coding: utf-8 -*-
"""交接文档的本地制作与机械检查；不运行WPS，不认证设计或模型能力。
用法：当前隔离Python 制作与校验.py [--package]
只在本文件所在交接目录生成合并MD/HTML/报告/清单；原归档和安装技能只读。
"""
import argparse
import ast
import copy
import hashlib
import html
import json
import re
import runpy
import shutil
import sys
import zipfile
from pathlib import Path
import mistune
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
BASE = ROOT / 'source_v2_1' / 'ZhangBaili_PPT'
ARCHIVE = ROOT.parent / 'ZhangBaili_PPT_v2.1_设计能力与证据包.zip'
SKILL = Path(r'C:\Users\15585\.workbuddy\skills\ZhangBaili_PPT')
SHA = '919756024e3c0266412b8cea515ac3ab9c600e5fb74b26bd2bdb82d024710bd8'
DOCS = ['01_完整经验与执行手册.md', '02_GLM启动指令与四代理任务书.md', '03_门禁检查表_模板与能力测验.md', '04_证据索引与版本边界.md']
EXTRA_DOCS = ['README_先读我.md']
VERSION = '1.2'
SUP = {
    'comparison_verification.json': 'references/evidence_v2_2/comparison_verification.json',
    'tool_regression.json': 'references/evidence_v2_2/tool_regression.json',
    'reusable_readback.json': 'references/evidence_v2_2/reusable_readback.json',
    'comparison_design_contract.json': 'references/evidence_v2_2/comparison_design_contract.json',
    'repair_native_effects.py': 'scripts/repair_native_effects.py',
    'wps_saved_readback.py': 'scripts/wps_saved_readback.py',
    'native_effects_example.json': 'assets/native_effects_example.json',
}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def save_json(name, obj):
    (ROOT/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def resource_checks():
    assert sha(ARCHIVE) == SHA, '原包哈希不一致，停止'
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None, 'ZIP CRC错误'
        members = [n for n in z.namelist() if not n.endswith('/')]
        assert len(members) == 30
        for n in members:
            extracted = ROOT/'source_v2_1'/n
            assert extracted.read_bytes() == z.read(n), '解包副本与原包不一致: '+n
    manifest = json.loads((BASE/'manifest_v2.json').read_text(encoding='utf-8'))
    assert manifest['version'] == '2.1.0'
    assert len(manifest['files']) == 29, '原manifest资源成员数量不符'
    for row in manifest['files']:
        p = BASE/row['path']
        assert p.is_file() and sha(p) == row['sha256'], row['path']
    supplement = ROOT/'supplement_v2_2'
    supplement.mkdir(exist_ok=True)
    copied = []
    for dst, rel in SUP.items():
        src, target = SKILL/rel, supplement/dst
        if not target.exists():
            shutil.copy2(src, target)
        assert sha(src) == sha(target), '补充副本与源不一致: '+dst
        copied.append({'file': str(target.relative_to(ROOT)), 'source': str(src), 'sha256': sha(src)})
    return {'archive_sha256': SHA, 'archive_members': len(members), 'manifest_verified': len(manifest['files']), 'crc_ok': True, 'supplement': copied}

def validator_tests():
    v = runpy.run_path(str(BASE/'scripts/design_plan_validator.py'))['validate']
    pp = BASE/'assets/page_plan_p12.json'
    plan = json.loads(pp.read_text(encoding='utf-8'))
    tests = []
    def test(name, obj, expected, base=None):
        result = v(obj, base)
        passed = result['delivery_status'] == expected
        tests.append({'case': name, 'expected_delivery': expected, 'actual_delivery': result['delivery_status'], 'contract_status': result['contract_status'], 'error_count': len(result.get('errors', [])), 'pass': passed, 'path_hash_check': base is not None})
        assert passed, (name, result)
        return result
    result = test('unknown_core_edge', plan, 'BLOCKED', pp.parent)
    test('empty', {}, 'FAIL')
    p = copy.deepcopy(plan); p['nodes'] = 'invalid'; test('malformed_nodes', p, 'FAIL')
    p = copy.deepcopy(plan); p['checks'] = {k:'PASS' for k in p['checks']}; test('bare_pass', p, 'FAIL')
    p = copy.deepcopy(plan); p['master'] = {}; test('invalid_master', p, 'FAIL')
    p = copy.deepcopy(plan); p['source_inventory'] = []; p['coverage']['expected_items'] = 0; test('zero_inventory', p, 'FAIL')
    p = copy.deepcopy(plan); p['edges'][0]['to'] = 'missing_node'; test('unknown_node_ref', p, 'FAIL')
    test('nonobject_root', [], 'FAIL')
    p = copy.deepcopy(plan); p['unresolved'] = []
    for edge in p['edges']:
        edge['status'], edge['evidence_level'] = 'CONFIRMED', 'E2'
    for k in p['checks']:
        p['checks'][k] = {'status':'PASS', 'executed':True, 'covered_items':1, 'method':'测试夹具中的自报方法', 'result':'自报通过不得认证', 'evidence_refs':['native12']}
    test('self_reported_pass_cannot_certify', p, 'UNKNOWN')
    return {'scope':'本轮内存变异测试；只有原合同基线执行本地路径/哈希检查，其余为结构测试；未改原合同，不运行WPS', 'baseline_result':result, 'tests':tests, 'all_pass':all(x['pass'] for x in tests)}

def resolve(obj, expr):
    for part in expr.split('.'):
        m = re.fullmatch(r'([A-Za-z_][A-Za-z0-9_]*)(?:\[(\d+)\])?', part)
        assert m, f'无法解析键表达式: {expr} / {part}'
        key, idx = m.group(1), m.group(2)
        assert isinstance(obj, dict) and key in obj, f'归档缺键: {expr} / {key}'
        obj = obj[key]
        if idx is not None:
            assert isinstance(obj, list) and int(idx) < len(obj), f'归档索引越界: {expr}[{idx}]'
            obj = obj[int(idx)]
    return obj

# (claim_id, 归档文件, 键路径, 期望值, 必须出现在文档中的字面量)
CLAIMS = [
 ('C01','references/evidence_v2/evidence_index.json','native_scope.source_pages',36,'source_pages=36'),
 ('C02','references/evidence_v2/evidence_index.json','native_scope.top_level',1716,'1716'),
 ('C03','references/evidence_v2/evidence_index.json','native_scope.recursive',1961,'1961'),
 ('C04','references/evidence_v2/evidence_index.json','native_scope.masters',3,'masters=3'),
 ('C05','references/evidence_v2/evidence_index.json','native_scope.layouts',33,'33'),
 ('C06','references/evidence_v2/compact_summary.json','documents[0].counts.ooxml_shape_records_recursive_including_groups',1966,'1966'),
 ('C07','references/evidence_v2/compact_summary.json','documents[0].counts.shape_tags.sp',1705,'sp1705'),
 ('C08','references/evidence_v2/compact_summary.json','documents[0].counts.shape_tags.cxnSp',180,'cxnSp180'),
 ('C09','references/evidence_v2/compact_summary.json','documents[0].counts.shape_tags.grpSp',41,'grpSp41'),
 ('C10','references/evidence_v2/compact_summary.json','documents[0].counts.shape_tags.pic',32,'pic32'),
 ('C11','references/evidence_v2/reconciliation.json','connection_coverage.total_cxnSp',180,'180'),
 ('C12','references/evidence_v2/reconciliation.json','connection_coverage.both_endpoints_bound',98,'98'),
 ('C13','references/evidence_v2/reconciliation.json','connection_coverage.only_start_bound',6,'6仅起点'),
 ('C14','references/evidence_v2/reconciliation.json','connection_coverage.only_end_bound',10,'10仅终点'),
 ('C15','references/evidence_v2/reconciliation.json','connection_coverage.neither_bound',66,'66'),
 ('C16','references/evidence_v2/reconciliation.json','connection_coverage.at_least_one_endpoint_bound',114,'114'),
 ('C17','references/evidence_v2/reconciliation.json','raw_counts.ooxml_minus_wps_recursive',5,'5个嵌套组容器'),
 ('C18','references/evidence_v2/reconciliation.json','result.verified_difference_pages',[4,5,6,8,34],'p34/id74'),
 ('C19','references/evidence_v2/reconciliation.json','result.wps_only_shape_ids',[],'wps_only为空'),
 ('C20','references/evidence_v2/compact_summary.json','p12_regression_case.counts.wps_top_level',60,'顶层60'),
 ('C21','references/evidence_v2/compact_summary.json','p12_regression_case.counts.wps_recursive',62,'递归62'),
 ('C22','references/evidence_v2/compact_summary.json','p12_regression_case.counts.cxnSp',20,'cxnSp20'),
 ('C23','references/evidence_v2/compact_summary.json','p12_regression_case.actual_relationship_chain.slide','ppt/slides/slide12.xml','slide12'),
 ('C24','references/evidence_v2/compact_summary.json','p12_regression_case.actual_relationship_chain.layout','ppt/slideLayouts/slideLayout17.xml','layout17'),
 ('C25','references/evidence_v2/compact_summary.json','p12_regression_case.actual_relationship_chain.master','ppt/slideMasters/slideMaster2.xml','master2'),
 ('C26','references/evidence_v2/compact_summary.json','p12_regression_case.actual_relationship_chain.theme','ppt/theme/theme2.xml','theme2'),
 ('C27','references/evidence_v2/compact_summary.json','p12_regression_case.color_roles.stage_main_fill.value','00B050','00B050'),
 ('C28','references/evidence_v2/compact_summary.json','p12_regression_case.color_roles.stage_shadow.alpha_opacity_fraction',0.19,'0.19'),
 ('C29','references/evidence_v2/compact_summary.json','p12_regression_case.color_roles.stage_shadow.transparency_fraction',0.81,'0.81'),
 ('C30','references/evidence_v2/compact_summary.json','p12_regression_case.color_roles.stage_shadow.transforms_in_order[1].val','19000','19000'),
 ('C31','references/evidence_v2/compact_summary.json','p12_regression_case.color_roles.stage_shadow.blur_pt',5,'blur_pt5'),
 ('C32','references/evidence_v2/compact_summary.json','p12_regression_case.three_d.wps_native_crosscheck.Depth',0,'Depth=0'),
 ('C33','references/evidence_v2/compact_summary.json','p12_regression_case.three_d.wps_native_crosscheck.Visible',-1,'Visible=-1'),
 ('C34','references/evidence_v2/compact_summary.json','p12_regression_case.explicit_shadow_scope.ids_with_nonempty_explicit_effectLst',['167','168','169','170','171'],'["167","168","169","170","171"]'),
 ('C35','references/evidence_v2/compact_summary.json','documents[1].counts.pages',8,'8页'),
 ('C36','references/evidence_v2/compact_summary.json','documents[1].counts.slide_layouts',13,'13版式'),
 ('C37','references/evidence_v2/compact_summary.json','documents[2].counts.pages',126,'126'),
 ('C38','references/evidence_v2/compact_summary.json','documents[2].counts.ooxml_shape_records_recursive_including_groups',15370,'15370'),
 ('C39','references/evidence_v2/compact_summary.json','documents[2].counts.slide_layouts',9,'9版式'),
 ('C40','references/evidence_v2/ablation_results.json','copy_baseline.changed_pixels',0,'changed_pixels=0'),
 ('C41','references/evidence_v2/ablation_results.json','variants[0].stage_roi_vs_source.total_pixels',162450,'162450'),
 ('C42','references/evidence_v2/ablation_results.json','variants[0].content_area_vs_source.total_pixels',1939200,'1939200'),
 ('C43','references/evidence_v2/ablation_results.json','variants[1].stage_roi_vs_source.changed_percent',72.862419,'72.862419'),
 ('C44','references/evidence_v2/ablation_results.json','variants[2].stage_roi_vs_source.changed_percent',23.279163,'23.279163'),
 ('C45','references/evidence_v2/ablation_results.json','variants[3].stage_roi_vs_source.changed_percent',23.974146,'23.974146'),
 ('C46','references/evidence_v2/ablation_results.json','variants[4].stage_roi_vs_source.changed_percent',73.100646,'73.100646'),
 ('C47','references/evidence_v2/ablation_results.json','variants[1].full_page_vs_source.changed_percent',5.715808,'5.715808'),
 ('C48','references/evidence_v2/ablation_results.json','variants[2].full_page_vs_source.changed_percent',1.833574,'1.833574'),
 ('C49','references/evidence_v2/ablation_results.json','prior_experiment.status','INVALID_BASELINE','INVALID_BASELINE'),
 ('C50','references/evidence_v2/ablation_results.json','evidence_level','E3','E3'),
 ('C51','references/evidence_v2/page_plan_validation.json','contract_status','PASS','contract_status=PASS'),
 ('C52','references/evidence_v2/page_plan_validation.json','delivery_status','BLOCKED','delivery_status=BLOCKED'),
 ('C53','references/evidence_v2/visual_review.json','reviewed_source_pages_with_retained_detail',[1,12,13,15,24,26,34,36],'p1、p12、p13、p15、p24、p26、p34、p36'),
 ('C54','references/evidence_v2/visual_review.json','full_deck_review.detailed_visual_review_status','PARTIAL','PARTIAL'),
 ('C55','manifest_v2.json','version','2.1.0','2.1.0'),
]

def claims_checks():
    cache = {}
    def load(rel):
        if rel not in cache: cache[rel] = json.loads((BASE/rel).read_text(encoding='utf-8'))
        return cache[rel]
    docs = '\n'.join((ROOT/n).read_text(encoding='utf-8') for n in DOCS + ['05_修复清单与交付状态.md'] if (ROOT/n).is_file())
    plan = json.loads((BASE/'assets/page_plan_p12.json').read_text(encoding='utf-8'))
    sem = json.loads((BASE/'references/evidence_v2/semantic_pages.json').read_text(encoding='utf-8'))
    rel = json.loads((BASE/'references/evidence_v2/release_checks.json').read_text(encoding='utf-8'))
    srt = json.loads((BASE/'references/evidence_v2/saved_roundtrip_validation.json').read_text(encoding='utf-8'))
    rows = []
    for cid, relpath, expr, expected, token in CLAIMS:
        actual = resolve(load(relpath), expr)
        assert actual == expected, f'{cid} 归档值不符 {expr}: {actual!r} != {expected!r}'
        assert token in docs, f'{cid} 文档缺少字面量 {token}（对应 {expr}）'
        rows.append({'claim': cid, 'source': relpath, 'key': expr, 'value': actual, 'doc_token': token})
    extra = [
        {'claim': 'C56', 'source': 'assets/page_plan_p12.json', 'key': 'len(source_inventory)/len(nodes)/len(edges)/len(checks)/coverage.expected_items',
         'value': [len(plan['source_inventory']), len(plan['nodes']), len(plan['edges']), len(plan['checks']), plan['coverage']['expected_items']], 'doc_token': '62来源、62节点、7关系、9检查'},
        {'claim': 'C57', 'source': 'assets/page_plan_p12.json', 'key': 'edges[id=e232]',
         'value': {k: plan['edges'][5][k] for k in ('id','from','to','status','evidence_level')}, 'doc_token': '232仅191起点绑定'},
    ]
    e232 = [e for e in plan['edges'] if e['id'] == 'e232'][0]
    assert [len(plan['source_inventory']), len(plan['nodes']), len(plan['edges']), len(plan['checks']), plan['coverage']['expected_items']] == [62, 62, 7, 9, 62]
    assert (e232['status'], e232['evidence_level'], e232['from'], e232['to']) == ('INFERRED', 'D', 'n191', 'n192')
    binds = {}
    def walk(o):
        if isinstance(o, dict):
            if 'begin_shape_id' in o: binds[str(o.get('shape_id') or o.get('connector_id') or o.get('id') or binds.get('_last','?'))] = o
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(sem)
    found = {}
    def walk2(o):
        if isinstance(o, dict):
            if 'begin_shape_id' in o and 'end_shape_id' in o:
                found[str(o.get('connector_id') or o.get('line_id') or o.get('name') or len(found))] = (o['begin_shape_id'], o['end_shape_id'], o.get('evidence_level'), o.get('binding_evidence_level'))
            for v in o.values(): walk2(v)
        elif isinstance(o, list):
            for v in o: walk2(v)
    walk2(sem)
    assert (174, 190) in [v[:2] for v in found.values()], '语义账本缺少217的174→190端点'
    assert (191, None) in [v[:2] for v in found.values()], '语义账本缺少232的191→null端点'
    levels = {v[0]: v for v in found.values()}
    assert any(v[0] == 191 and v[3] == 'E1' and v[2] == 'D' for v in found.values()), '232缺binding=E1/edge=D的分层记录'
    for row in extra:
        assert row['doc_token'] in docs, f"{row['claim']} 文档缺少字面量 {row['doc_token']}"
    rows += extra
    rows.append({'claim': 'C58', 'source': 'references/evidence_v2/semantic_pages.json', 'key': 'begin/end_shape_id',
                 'value': sorted({str(v[:2]) for v in found.values()}), 'doc_token': '174→190'})
    rows.append({'claim': 'C59', 'source': 'references/evidence_v2/saved_roundtrip_validation.json', 'key': 'saved_render_checks[].page/…exact_pixels',
                 'value': [[c['page'], c['saved_roundtrip_exact_pixels']] for c in srt['saved_render_checks']], 'doc_token': '两份文稿各第1页'})
    assert all(c['page'] == 1 and c['saved_roundtrip_exact_pixels'] for c in srt['saved_render_checks'])
    rows.append({'claim': 'C60', 'source': 'references/evidence_v2/saved_roundtrip_validation.json', 'key': 'active_master_layout_media count/byte_identical',
                 'value': [len(srt['active_master_layout_media']), all(m['byte_identical'] for m in srt['active_master_layout_media'])], 'doc_token': '6项存在且字节一致'})
    assert len(srt['active_master_layout_media']) == 6
    rows.append({'claim': 'C61', 'source': 'references/evidence_v2/release_checks.json', 'key': 'validator_regressions case/delivery',
                 'value': [[r['case'], r['delivery_status']] for r in rel['validator_regressions']],
                 'doc_token': 'unknown_core_edge'})
    assert [r['delivery_status'] for r in rel['validator_regressions']] == ['BLOCKED'] + ['FAIL'] * 7 + ['UNKNOWN']
    rec = json.loads((BASE/'references/evidence_v2/reconciliation.json').read_text(encoding='utf-8'))
    ei = json.loads((BASE/'references/evidence_v2/evidence_index.json').read_text(encoding='utf-8'))
    cs = json.loads((BASE/'references/evidence_v2/compact_summary.json').read_text(encoding='utf-8'))
    extra2 = [
        ('C62', 'p12 counts.both_bound_cxnSp', cs['p12_regression_case']['counts']['both_bound_cxnSp'], '双端13'),
        ('C63', 'p12 counts.one_bound_cxnSp', cs['p12_regression_case']['counts']['one_bound_cxnSp'], '单端2'),
        ('C64', 'p12 counts.unbound_cxnSp', cs['p12_regression_case']['counts']['unbound_cxnSp'], '未绑定5'),
        ('C65', 'documents[0].counts.shape_tags.graphicFrame', cs['documents'][0]['counts']['shape_tags']['graphicFrame'], 'graphicFrame8'),
        ('C66', 'documents[1].counts.slide_masters', cs['documents'][1]['counts']['slide_masters'], '1母版'),
        ('C67', 'pages[11].text_objects', ei['pages'][11]['text_objects'], '文字37'),
        ('C68', 'len(unused_or_changed_media)', len(srt['unused_or_changed_media']), '另6项未使用媒体'),
        ('C69', 'differences[0].xml_only[0].id', rec['differences'][0]['xml_only'][0]['id'], 'p4/id79'),
    ]
    expected2 = {'C62': 13, 'C63': 2, 'C64': 5, 'C65': 8, 'C66': 1, 'C67': 37, 'C68': 6, 'C69': '79'}
    for cid, key, value, token in extra2:
        assert value == expected2[cid], f'{cid} 取值不符: {value!r}'
        assert token in docs, f'{cid} 文档缺少字面量 {token}（对应 {key}）'
        rows.append({'claim': cid, 'source': '按键取值', 'key': key, 'value': value, 'doc_token': token})
    return {'scope': '文档字面量与归档JSON逐条对账；只覆盖本表列出的具体命题，不等于全书事实自动证明',
            'claim_count': len(rows), 'all_match': True, 'claims': rows}


def build_entry_files():
    """从02派生可整段粘贴的指令与可分别派发的任务书，避免手抄漂移。"""
    text = (ROOT/'02_GLM启动指令与四代理任务书.md').read_text(encoding='utf-8')
    blocks = re.findall(r'```text\n(.*?)\n```', text, re.S)
    titles = re.findall(r'^## ([一二三四五六七八九十]+)、(.+)$', text, re.M)
    assert len(blocks) == 5, '02的text代码块应为5段，实际%d' % len(blocks)
    roles = ['主控启动指令', 'A 原生与结构取证', 'B 业务语义建模', 'C 视觉设计与批评', 'D 独立质量审计']
    header = ('# 主控启动指令（整段复制）\n\n> 本文件由 `制作与校验.py` 从 `02_GLM启动指令与四代理任务书.md` 派生，请勿手改；改内容请改02后重新生成。\n\n')
    (ROOT/'附_主控启动指令_可直接粘贴.md').write_text(header + '```text\n' + blocks[0].strip() + '\n```\n', encoding='utf-8')
    lines = ['# 四代理任务书（可分别派发）\n',
             '> 本文件由 `制作与校验.py` 从 `02_GLM启动指令与四代理任务书.md` 派生，请勿手改；改内容请改02后重新生成。\n',
             '> 派单前先由主控填好上下文表（绝对路径、SHA256、页面范围、唯一报告路径、只读边界），再把对应整段发给该代理。四份不要合并给同一个代理。\n']
    for role, block in zip(roles[1:], blocks[1:]):
        lines += ['## ' + role + '\n', '```text', block.strip(), '```', '']
    (ROOT/'附_四代理任务书_可分别派发.md').write_text('\n'.join(lines), encoding='utf-8')
    return {'roles': roles, 'source': '02_GLM启动指令与四代理任务书.md',
            'output_sha256': {n: sha(ROOT/n) for n in ['附_主控启动指令_可直接粘贴.md', '附_四代理任务书_可分别派发.md']}}


def markdown_checks():
    results=[]
    checked_docs=DOCS+(['05_修复清单与交付状态.md'] if (ROOT/'05_修复清单与交付状态.md').exists() else [])+[n for n in EXTRA_DOCS if (ROOT/n).is_file()]+[n for n in ['附_主控启动指令_可直接粘贴.md','附_四代理任务书_可分别派发.md','验包_核对清单.py'] if (ROOT/n).is_file()]
    for name in checked_docs:
        text=(ROOT/name).read_text(encoding='utf-8')
        assert text.count('```')%2 == 0, '代码围栏未闭合: '+name
        if name.endswith('.py'): continue
        tables=[]; ncols=None
        in_code=False
        for line_no,line in enumerate(text.splitlines(),1):
            if line.startswith('```'):
                in_code=not in_code
            if in_code: continue
            if line.startswith('|') and line.endswith('|'):
                cols=len(re.split(r'(?<!\\)\|',line))-2
                if ncols is None: ncols=cols
                assert cols==ncols, f'{name}:{line_no} 表列数不一致 {cols}/{ncols}'
                tables.append(line_no)
            else: ncols=None
        results.append({'file':name,'sha256':sha(ROOT/name),'characters':len(text),'lines':len(text.splitlines()),'table_rows':len(tables),'headings':len(re.findall(r'^#{1,6} ',text,re.M))})
    joined='\n'.join((ROOT/x).read_text(encoding='utf-8') for x in DOCS)
    refs=set(re.findall(r'\bSRC\d{2}\b',joined))
    sup=set(re.findall(r'\bSUP\d{2}\b',joined))
    index=(ROOT/DOCS[-1]).read_text(encoding='utf-8')
    for token in refs|sup:
        assert '| '+token+' |' in index, '未声明材料: '+token
    main=(ROOT/DOCS[0]).read_text(encoding='utf-8')
    chapter_nums=[int(n) for n in re.findall(r'^## (\d+)\.',main,re.M)]
    assert chapter_nums == list(range(17)), chapter_nums
    check=(ROOT/DOCS[2]).read_text(encoding='utf-8')
    ck=set(re.findall(r'\bCK\d{2}\b',check)); ex=set(re.findall(r'\bEX\d{2}\b',check))
    assert ck=={f'CK{i:02d}' for i in range(1,49)}
    assert ex=={f'EX{i:02d}' for i in range(1,13)}
    for i in range(10):
        assert f'| G{i} ' in main and f'| G{i} ' in check
    ast_count=0; json_count=0
    for p in list(BASE.rglob('*.py'))+list((ROOT/'supplement_v2_2').glob('*.py'))+[Path(__file__)]:
        ast.parse(p.read_text(encoding='utf-8')); ast_count+=1
    for p in list(BASE.rglob('*.json'))+list((ROOT/'supplement_v2_2').glob('*.json')):
        json.loads(p.read_text(encoding='utf-8')); json_count+=1
    return {'documents':results,'src_ids':sorted(refs),'supplement_ids':sorted(sup),'chapters':chapter_nums,'checklist_items':len(ck),'calibration_questions':len(ex),'ast_checked':ast_count,'json_parsed':json_count,'scope':'仅结构与引用ID存在性；不是逐命题真实性自动证明'}

def build_readers():
    order=[DOCS[1], DOCS[0], DOCS[2], DOCS[3]]
    parts=['# ZhangBaili_PPT｜一次性投喂GLM的完整交接材料\n\n> 这是可迁移的工作方法、工具入口与证据标准，不是模型永久训练或已验收能力证明。先执行接手确认，报告实际已读范围；v2.1主线与v2.2增量分开。\n\n阅读顺序：启动与任务书 → 完整经验 → 检查表和测验 → 证据索引。\n']
    if (ROOT/'README_先读我.md').is_file():
        parts.append('\n\n---\n\n<!-- 文件边界：README_先读我.md -->\n\n'+(ROOT/'README_先读我.md').read_text(encoding='utf-8'))
    for name in order:
        parts.append('\n\n---\n\n<!-- 文件边界：'+name+' -->\n\n'+(ROOT/name).read_text(encoding='utf-8'))
    combined=''.join(parts)
    (ROOT/'00_一次性投喂GLM_完整合并版.md').write_text(combined,encoding='utf-8')
    md=mistune.create_markdown(plugins=['table','strikethrough'])
    sections=[]; nav=[]
    read_docs=EXTRA_DOCS+DOCS+(['05_修复清单与交付状态.md'] if (ROOT/'05_修复清单与交付状态.md').exists() else [])
    for i,name in enumerate(read_docs):
        soup=BeautifulSoup(md((ROOT/name).read_text(encoding='utf-8')),'html.parser')
        for j,h in enumerate(soup.select('h1,h2,h3')):
            h['id']=f'doc{i}-h{j}'
            if h.name in ('h1','h2'):
                nav.append(f'<a class="{h.name}" href="#{h["id"]}">{html.escape(h.get_text())}</a>')
        for table in soup.select('table'):
            wrap=soup.new_tag('div',attrs={'class':'table-scroll'}); table.wrap(wrap)
        sections.append('<section class="chapter">'+str(soup)+'</section>')
    css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f5f6f5;color:#202420;font:16px/1.85 "Microsoft YaHei","Sarasa Gothic SC",sans-serif}aside{position:fixed;top:0;left:0;width:292px;height:100vh;padding:26px 22px;background:#17251c;color:#fff;overflow:auto}aside strong{display:block;font-size:20px;line-height:1.5;margin-bottom:18px}aside .tag{font-size:12px;color:#b4deb3}nav a{display:block;color:#d6ded8;text-decoration:none;font-size:13px;padding:5px 0;line-height:1.55}nav a:hover{color:#7bdf7c}nav a.h1{font-weight:bold;color:#fff;margin-top:18px}nav a.h2{padding-left:12px}main{margin-left:292px;padding:44px 5vw 90px;max-width:1600px}.hero{padding:34px;background:#fff;border-left:6px solid #00b900;margin-bottom:28px}.hero h1{font-size:34px;line-height:1.45;margin:0 0 12px}.hero p{color:#58635b}.actions{display:flex;gap:10px;flex-wrap:wrap}.actions a{background:#edf7ed;color:#1c6126;text-decoration:none;border:1px solid #c8dfc9;padding:8px 14px;border-radius:4px;font-size:14px}.map{display:block;width:100%;height:auto;border:1px solid #e2e8e2;margin:24px 0}.chapter{background:#fff;padding:28px 38px;margin-top:28px;border-radius:8px;overflow:hidden}h1,h2,h3,h4{scroll-margin-top:20px;line-height:1.55}h1{font-size:28px}h2{font-size:24px;margin-top:42px;padding-top:16px;border-top:1px solid #e2e8e2}h3{font-size:19px;color:#24692b;margin-top:30px}p,li{overflow-wrap:anywhere}blockquote{margin:18px 0;padding:10px 20px;background:#f0f6f0;border-left:3px solid #83c583;color:#4e5c50}code{font:13px/1.6 Consolas,monospace;background:#f0f3f0;padding:2px 4px;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#17251c;color:#e7f3e8;padding:20px;border-radius:5px}pre code{background:none;color:inherit;padding:0}.table-scroll{overflow-x:auto;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.65}th,td{border:1px solid #dce3dc;padding:10px 12px;vertical-align:top;min-width:90px;overflow-wrap:anywhere}th{background:#edf5ed;text-align:left}tr:nth-child(even) td{background:#fafcfa}footer{margin-top:32px;font-size:13px;color:#697369}@media(max-width:920px){aside{position:static;width:auto;height:auto;max-height:340px}main{margin:0;padding:20px 16px}.chapter{padding:20px}.hero{padding:22px}.hero h1{font-size:27px}}@media print{aside,.actions{display:none}body{background:#fff;font-size:11pt}main{margin:0;padding:0;max-width:none}.chapter{padding:0;border:none}h2{break-after:avoid}tr,pre{break-inside:avoid}.hero{border-left:4px solid #00b900}.map{max-height:700px;object-fit:contain}}'''
    template='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ZhangBaili_PPT｜设计能力迁移手册</title><style>'+css+'</style></head><body><aside><div class="tag">证据驱动 · 本地离线阅读</div><strong>ZhangBaili_PPT<br>设计能力迁移手册</strong><nav>'+''.join(nav)+'</nav></aside><main><header class="hero"><h1>把一次设计经验，交接成<br>可复现、可质疑、可验收的能力</h1><p>以v2.1归档为主线，分开事实、规范与v2.2增量。包含主控＋四专责、十道门禁、精修动作、原生失败恢复与陌生业务测验。</p><div class="actions"><a href="00_一次性投喂GLM_完整合并版.md" download>下载一次性投喂版</a><a href="附_主控启动指令_可直接粘贴.md" download>下载主控指令</a><a href="02_GLM启动指令与四代理任务书.md" download>下载启动任务书</a><a href="交接包_机械核验.json" download>查看机械核验</a><a href="验包_核对清单.py" download>下载验包脚本</a></div></header><img class="map" alt="四代理协作与质量门禁总图" src="四代理协作与质量门禁总图.png">'+''.join(sections)+'<footer>本交接包不代表全36页设计验收，不保证单次输入永久训练模型；PPT/GLM用户验收仍需真实执行。</footer></main></body></html>'
    (ROOT/'交接手册_阅读版.html').write_text(template,encoding='utf-8')
    soup=BeautifulSoup(template,'html.parser')
    ids=[t['id'] for t in soup.select('[id]')]
    assert len(ids)==len(set(ids)), 'HTML重复锚点'
    for a in soup.select('a[href^="#"]'):
        assert a['href'][1:] in ids, '无效锚点'
    return {'combined_characters':len(combined),'combined_lines':len(combined.splitlines()),'html_anchors':len(ids),'offline':True,'html_rendering_visual_acceptance':'NOT_CLAIMED_BY_SCRIPT','output_sha256':{name:sha(ROOT/name) for name in ['00_一次性投喂GLM_完整合并版.md','交接手册_阅读版.html','四代理协作与质量门禁总图.png','README_先读我.md','附_主控启动指令_可直接粘贴.md','附_四代理任务书_可分别派发.md']}}

def browser_checks():
    """真实Chromium检查DOM几何/导航/离线资源；不截屏、不声称人工视觉验收。"""
    from playwright.sync_api import sync_playwright
    from urllib.parse import unquote
    target = ROOT/'交接手册_阅读版.html'
    records = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            version = browser.version
            page = browser.new_page()
            errors, external = [], []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('request', lambda req: external.append(req.url) if req.url.startswith(('http://','https://')) else None)
            expected_chapters=len(EXTRA_DOCS)+len(DOCS)+(1 if (ROOT/'05_修复清单与交付状态.md').is_file() else 0)
            for width, height in [(1440,1000),(1280,800),(768,1024),(390,844)]:
                page.set_viewport_size({'width':width,'height':height})
                page.goto(target.as_uri(), wait_until='load')
                page.evaluate('document.fonts.ready')
                result = page.evaluate('''() => {
                    const root=document.documentElement;
                    const chapters=[...document.querySelectorAll('.chapter')];
                    return {
                        viewport_width:innerWidth, document_width:root.scrollWidth,
                        horizontal_overflow:root.scrollWidth>innerWidth+1,
                        images:[...document.images].map(i=>({source:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0})),
                        clipped_chapters:chapters.filter(e=>e.scrollWidth>e.clientWidth+1).length,
                        chapter_count:chapters.length,
                        local_links:[...document.querySelectorAll('a[href]:not([href^="#"])')].map(a=>a.getAttribute('href')),
                        navigation_count:document.querySelectorAll('nav a').length,
                        scrollable_tables:[...document.querySelectorAll('.table-scroll')].filter(e=>e.scrollWidth>e.clientWidth+1).length
                    };
                }''')
                for rel in result['local_links']:
                    assert (ROOT/unquote(rel)).is_file(), '本地下载链接失效: '+rel
                assert not result['horizontal_overflow'], '页面横向溢出: '+str(width)
                assert result['clipped_chapters']==0, '章节被横向裁切: '+str(width)
                assert all(x['loaded'] for x in result['images']), '总图未加载'
                assert result['chapter_count']==expected_chapters, '阅读版缺章节'
                links=page.locator('nav a')
                links.last.click()
                page.wait_for_function('location.hash.length>1')
                result['last_navigation_target']=page.evaluate('location.hash')
                result['last_navigation_target_exists']=page.evaluate('!!document.getElementById(decodeURIComponent(location.hash.slice(1)))')
                assert result['last_navigation_target_exists']
                result['viewport_height']=height
                records.append(result)
            assert not errors, errors
            assert not external, '离线页出现外联请求'
        finally:
            browser.close()
    report={'status':'PASS_DOM_LAYOUT_ONLY','html_sha256':sha(target),'browser':'Chromium '+version,'viewports':records,'page_errors':errors,'external_requests':external,'screenshot_written':False,'visual_acceptance':'UNKNOWN_NOT_PERFORMED','limits':['检查DOM几何、导航、资源与页面异常，不等于逐屏视觉阅读','表格在窄屏允许容器内横向滚动','未做目标读者复述或审美偏好实验']}
    save_json('阅读版_布局核验.json',report)
    return report


def package():
    assert (ROOT/'05_修复清单与交付状态.md').exists(), '缺交付状态'
    # 精确白名单，目录中新出现的文件不会被递归带入发布包。
    with zipfile.ZipFile(ARCHIVE) as z:
        files=[ROOT/'source_v2_1'/n for n in z.namelist() if not n.endswith('/')]
    files += [ROOT/'supplement_v2_2'/name for name in SUP]
    names=EXTRA_DOCS+DOCS+['00_一次性投喂GLM_完整合并版.md','附_主控启动指令_可直接粘贴.md','附_四代理任务书_可分别派发.md','05_修复清单与交付状态.md','交接手册_阅读版.html','四代理协作与质量门禁总图.png','source_snapshot.json','制作与校验.py','验包_核对清单.py','交接包_机械核验.json']
    layout_path=ROOT/'阅读版_布局核验.json'
    assert layout_path.is_file(), '缺阅读版布局报告，先运行--browser'
    layout=json.loads(layout_path.read_text(encoding='utf-8'))
    assert layout['status']=='PASS_DOM_LAYOUT_ONLY', '阅读版布局未通过'
    assert layout['html_sha256']==sha(ROOT/'交接手册_阅读版.html'), '阅读版布局检查已过期，先重跑--browser'
    expected={(1440,1000),(1280,800),(768,1024),(390,844)}
    assert {(r['viewport_width'],r['viewport_height']) for r in layout['viewports']}==expected, '布局检查视口覆盖不全'
    assert not layout['page_errors'] and not layout['external_requests']
    expected_chapters=len(EXTRA_DOCS)+len(DOCS)+(1 if (ROOT/'05_修复清单与交付状态.md').is_file() else 0)
    for r in layout['viewports']:
        assert not r['horizontal_overflow'] and r['clipped_chapters']==0
        assert r['chapter_count']==expected_chapters and r['last_navigation_target_exists']
        assert r['images'] and all(i['loaded'] for i in r['images'])
    names.append('阅读版_布局核验.json')
    mechanical=json.loads((ROOT/'交接包_机械核验.json').read_text(encoding='utf-8'))
    assert mechanical['build_script_sha256']==sha(Path(__file__)), '机械检查脚本身份已变化，重跑检查'
    for row in mechanical['documents']['documents']:
        assert row['sha256']==sha(ROOT/row['file']), '正文检查已过期: '+row['file']
    for name, digest in mechanical['reader']['output_sha256'].items():
        assert sha(ROOT/name)==digest, '阅读载体身份已变化: '+name
    files += [ROOT/n for n in names]
    assert all(p.is_file() for p in files)
    rows=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)]
    save_json('交接包_manifest.json',{'name':'ZhangBaili_PPT_GLM迁移手册','version':VERSION,'source_archive_sha256':SHA,'scope':'经验与协议交接，非能力验收','files':rows,'excludes':['用户源PPT及母版','原始截图','外部巨型OOXML','未选定中间文件','发布结果.json（包外记录）']})
    files.append(ROOT/'交接包_manifest.json')
    out=ROOT.parent/('ZhangBaili_PPT_GLM完整能力迁移包_v'+VERSION+'.zip')
    if out.exists(): raise FileExistsError('不覆盖既有发布包: '+str(out))
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(files): z.write(p,'ZhangBaili_PPT_GLM交接/'+p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(files) == len(set(z.namelist())), 'ZIP成员数或唯一性不一致'
        for p in files:
            assert z.read('ZhangBaili_PPT_GLM交接/'+p.relative_to(ROOT).as_posix())==p.read_bytes()
        saved=json.loads(z.read('ZhangBaili_PPT_GLM交接/交接包_manifest.json'))
        for row in saved['files']:
            data=z.read('ZhangBaili_PPT_GLM交接/'+row['path'])
            assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'], 'ZIP manifest不匹配: '+row['path']
    result={'archive':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'members':len(files),'all_member_bytes_match':True,'source_archive_unchanged':sha(ARCHIVE)==SHA}
    save_json('发布结果.json',result)
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--package',action='store_true');ap.add_argument('--browser',action='store_true');args=ap.parse_args()
    report={'version':VERSION,'scope':'本轮交接文件机械检查，非PPT审美或GLM能力验收','source':resource_checks(),'validator':validator_tests(),'claims':claims_checks()}
    report['entry_files']=build_entry_files()
    report['documents']=markdown_checks()
    report['reader']=build_readers()
    report['build_script_sha256']=sha(Path(__file__))
    # 先写机械报告，首轮浏览器检查才有真实可访问的本地下载目标。
    save_json('交接包_机械核验.json',report)
    if args.browser:
        layout=browser_checks()
        report['browser']={'status':layout['status'],'report':'阅读版_布局核验.json','html_sha256':layout['html_sha256']}
        save_json('交接包_机械核验.json',report)
    print(json.dumps({'source_ok':True,'validator_cases':len(report['validator']['tests']),'claims_verified':report['claims']['claim_count'],'checklist_items':report['documents']['checklist_items'],'combined_characters':report['reader']['combined_characters']},ensure_ascii=False))
    if args.package: print(json.dumps(package(),ensure_ascii=False,indent=2))

if __name__=='__main__':
    sys.dont_write_bytecode=True
    main()
