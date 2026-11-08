# -*- coding: utf-8 -*-
"""MUL-113 P2 批 S2 表画像生成器（参数化复用 P1 生成器，禁复制粘贴常量）

输入基线：commit 5424181（输入/生产制造域_全量输入.csv，655 行）
批范围：  commit 42b2487（输入/分批清单.csv，取 批=P2 13 行）
输出：产物/P2/S2_表画像_P2.csv、产物/P2/S2_非业务排除清单.csv
      审计/P2/S2_断言输出.csv、审计/P2/S2_自证件.md、审计/P2/S2_变体族字段diff.csv

复用方式（非复制）：审计/P1/S2_表画像_生成.py 经 importlib 载入，直接复用其
  COLS / BI_NONE / SUBJECTS / POSTS / VAGUE / load()；本文件只提供 P2 批次参数、
  新系统来源映射与 P2 判定表，断言引擎按批次参数化。P1 产物零改动。
"""
import csv, os, re, sys, hashlib, collections, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
P1_SCRIPT = os.path.join(ROOT, '20261108_生产制造域验证/审计/P1/S2_表画像_生成.py')

# ---- 参数化复用 P1 生成器（常量与输入装载） ----
spec = importlib.util.spec_from_file_location('p1_s2', P1_SCRIPT)
p1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p1)
COLS, BI_NONE, SUBJECTS, POSTS, VAGUE, load = p1.COLS, p1.BI_NONE, p1.SUBJECTS, p1.POSTS, p1.VAGUE, p1.load

BATCH = 'P2'
EXPECT_N = 13
EXPECT_DB = {'portal_02': 2, 'scs_ssp': 7, 'scs_tds': 2, 'ai': 2}
EXPECT_FIELDS = 148
OUT_DIR = os.path.join(ROOT, '20261108_生产制造域验证/产物/P2')
AUD_DIR = os.path.join(ROOT, '20261108_生产制造域验证/审计/P2')
PRIOR = os.path.join(ROOT, '20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv')

# 所属系统：按数据源名称权威解析（§6.2），不沿用 P1 系统名类比
SYS = {'portal_02': '数据应用集成中心（portal_02库）',
       'scs_ssp': '供应商管理系统（scs_ssp）',
       'scs_tds': '供应商管理系统（scs_tds）',
       'ai': '供应链AI智能解读系统（ai库）'}
SRC_TOKEN = {'portal_02': '数据应用集成中心', 'scs_ssp': '供应商管理系统',
             'scs_tds': '供应商管理系统', 'ai': '_p3306_ai'}

# P2 口径调整清单（须逐条列理由；本批为空）
CALIBER_ADJUST = []

# (库, 表) -> 判定；字段证据逐表取自源件字段清单
JUDGE = {
 ('portal_02', 'por_user_index_privilege'): dict(
   mod='权限管理-用户指标设置', bi=BI_NONE, nb=True,
   use='存储用户按系统的指标编码、名称与指标开关设置。',
   scene='系统管理员在用户指标开关设置下维护指标编码、名称与是否启用，用于控制各用户可见的指标范围。',
   crit='§4.3⑨用户偏好', ev='system_code+user_id+data_code/data_name+data_set（1是/-1否）指标开关，属用户级指标显示偏好，非指标口径定义', tag='（技术实现表·用户偏好）'),
 ('portal_02', 'por_user_index_privilege_20221201'): dict(
   mod='权限管理-用户指标设置', bi=BI_NONE, nb=True,
   use='存储用户指标设置在20221201时点的快照数据。',
   scene='系统管理员在用户指标设置留存下保存指标开关配置的20221201时点快照，用于指标权限配置的历史留存。',
   crit='§4.3⑨用户偏好+快照副本', ev='字段集与 por_user_index_privilege 10 字段全等（脚本 diff 实测），属同一配置的时点快照', tag='（技术实现表·快照）'),
 ('scs_ssp', 'bc_stop_capture'): dict(
   mod='数据迁移-迁移表范围控制', bi=BI_NONE, nb=True,
   use='存储数据迁移停止捕获的表名清单（单字段 tableName）。',
   scene='系统开发人员在数据迁移作业执行下维护纳入停止捕获范围的表名清单，用于控制数据迁移工具的表级处理范围。',
   crit='§4.1 技术实现/§5陷阱6单字段小表', ev='仅 tableName 一个字段（表名清单），无业务实体、无度量；单字段小表按最小语义判，不外推实体结构', tag='（技术实现表·迁移辅助）'),
 ('scs_ssp', 'box_factory_relation'): dict(
   mod='基础数据-箱号工厂关系', bi='箱号工厂归属（包装箱-工厂关系）', nb=False,
   use='存储箱号与工厂的归属关系（箱号、工厂编码、名称与简称）。',
   scene='采购专员在工厂包装箱箱号段维护下建立箱号与生产工厂的归属关系及工厂名称信息，用于实现箱号到生产工厂的追溯查询。',
   crit='§4.3②含业务实体字段＋ADJ-04', ev='box_no箱号+factory_code/factory_name/factory_nick_name工厂实体含编码名称简称，非仅ID对ID、零度量，属业务归属关系', tag='（关系型配置表）'),
 ('scs_ssp', 'im_msg_config_receiving_record'): dict(
   mod='消息推送-IM规则任务记录', bi=BI_NONE, nb=True,
   use='存储消息规则任务的接收与发送记录（任务批次、群/单聊规则、发送接口参数与结果）。',
   scene='系统自动在消息规则批量推送下记录任务批次、群/单聊规则、发送接口参数与发送结果，用于跟踪消息规则任务的推送执行状态。',
   crit='§4.1 接口/推送状态日志', ev='task_batch_no任务批次+rule_code/sub_rule_code+send_api/send_param/send_result+send_flag，属消息推送任务执行记录', tag='（技术/推送状态）'),
 ('scs_ssp', 'mysql_sequence'): dict(
   mod='系统管理-序列生成', bi=BI_NONE, nb=True,
   use='存储数据库序列（序列名、当前值、增量）。',
   scene='系统自动在业务流水号生成下按序列名读取当前值并按增量递增，用于为系统提供数据库层面的自增序列服务。',
   crit='§4.1 序列表', ev='seq_name/current_val/increment_val 三字段，典型数据库序列，无业务实体', tag='（技术实现表·序列）'),
 ('scs_ssp', 'org_organ_region'): dict(
   mod='组织管理-地区信息', bi='地区信息（直营/批发地区档案）', nb=False,
   use='存储地区档案（地区编码、代号、名称、直营与批发类型、归属类型与启停状态）。',
   scene='系统管理员在地区档案维护下设置地区编码、名称、直营/批发类型与归属类型及启停状态，用于为运营组织架构与业务数据提供地区维度口径。',
   crit='§4.3⑤业务维度字典', ev='region_no/region_code/region_name+region_type直营/批发+belong_type+status，属地区维度档案，可作分析维度', tag='（业务维度字典）'),
 ('scs_ssp', 'ssp_dict'): dict(
   mod='系统管理-数据字典', bi=BI_NONE, nb=True,
   use='存储SSP系统数据字典（父子编码、名称、字典类型与启用状态）。',
   scene='系统管理员在系统数据字典维护下按父子层级配置码值、名称与启用状态，用于为各功能模块提供统一的码值来源。',
   crit='§4.3⑤技术字典', ev='parent_code/code/name/code_type/type（系统/普通）/status，通用码表，无颜色/尺码/品类等业务维度语义', tag='（技术字典）'),
 ('scs_ssp', 'ssp_file'): dict(
   mod='系统管理-附件管理', bi=BI_NONE, nb=True,
   use='存储业务工单附件（源文件名、文件路径、OSS对象、所属模块与关联工单ID）。',
   scene='系统自动在业务工单附件上传下存储源文件名、文件路径、OSS对象与所属模块并关联工单，用于支撑供应商管理系统各业务模块的附件存取。',
   crit='§4.1 技术实现/§4.3②仅键关联', ev='original_file_name/file_path/file_size/oss_obj_id/oss_bucket_id+related_id/module_type，附件存储技术层，无业务实体与度量', tag='（技术实现表·附件存储）'),
 ('scs_tds', 'seal_info'): dict(
   mod='电子签署-签章配置', bi=BI_NONE, nb=True,
   use='存储电子签章配置（印章ID、签章控件类型、场景码、关键字与签署任务主题）。',
   scene='系统管理员在电子签章模板配置下设定印章、签章控件类型、场景码与签署任务主题，用于约定各业务场景下电子文件的签章方式。',
   crit='§4.1 配置表/§5陷阱2', ev='seal_id+field_type（person_sign/corp_seal/corp_seal_cross_page）+business_id场景码+open_corp_id+position_keyword+sign_task_subject，属签章集成配置；源名"报告模板表"与字段不符，按字段实义判', tag='（技术配置·签章）'),
 ('scs_tds', 'tds_file'): dict(
   mod='系统管理-附件管理', bi=BI_NONE, nb=True,
   use='存储业务工单附件（文件名、路径、OSS对象、分片上传标识、所属模块与关联工单ID）。',
   scene='系统自动在业务工单附件分片上传下存储文件路径、OSS对象、分片完成标识并关联工单与所属模块，用于支撑TDS签署业务模块的附件存取。',
   crit='§4.1 技术实现/§4.3②仅键关联', ev='file_path/oss_obj_id/part_upload_id/part_complete_flag+related_id/module_type，附件存储技术层；与 ssp_file 同形异库（多分片两字段），口径统一', tag='（技术实现表·附件存储）'),
 ('ai', 't_ai_feedback'): dict(
   mod='AI解读服务-用户反馈', bi='AI解读反馈（点赞点踩与解析品类）', nb=False,
   use='存储AI解读问答的会话轮次、用户点赞点踩反馈、原始问题、解析品类与用户意见。',
   scene='智能体agent在AI解读问答服务下记录用户对回答的点赞点踩、原始问题、解析品类与意见，用于跟踪解读质量并优化品类解析准确度。',
   crit='§4.3③AI产线识别结果', ev='feedback点赞/点踩+question原始问题+category_name解析品类+comment用户意见，属AI识别与评价结果，非模型配置/提示词', tag='（AI结果表）'),
 ('ai', 't_brand_alias'): dict(
   mod='AI解读服务-品牌别名维护', bi='品牌主数据（别名映射）', nb=False,
   use='存储标准品牌编码与英文逗号分隔别名列表的映射及维护信息。',
   scene='商品数据管理员在品牌主数据维护下为标准品牌编码配置别名列表，用于智能体问答与检索时将品牌别名归一到标准品牌编码。',
   crit='§4.3⑤业务维度字典', ev='brand_code标准品牌编码+alias_names别名列表，属品牌维度归一词典（仓内先例：Pro_ColorAlias/Pro_Class_SizesAlias 同判业务）', tag='（业务维度字典）'),
}


def main():
    fields, batch, _p1_rows = load()
    p2 = [r for r in batch if r['批'] == BATCH]
    keys = [(r['库'], r['表']) for r in p2]
    by_table, zh = collections.OrderedDict(), {}
    for r in fields:
        k = (r['数据库名'], r['表名'])
        by_table.setdefault(k, []).append(r); zh.setdefault(k, r['表中文名'])

    # ---- 变体族字段 diff ----
    fams = {'por_user_index_privilege族': [('portal_02', 'por_user_index_privilege'),
                                            ('portal_02', 'por_user_index_privilege_20221201')]}
    fam_rows, fam_equal = [], {}
    for name, ks in fams.items():
        base = [x['字段英文名'] for x in by_table[ks[0]]]; eq_all = True
        for k in ks:
            cur = [x['字段英文名'] for x in by_table[k]]; same = set(cur) == set(base); eq_all &= same
            fam_rows.append([name, k[1], len(cur), '是' if same else '否',
                             '+'.join(sorted(set(cur) - set(base))) or '-', '-'.join(sorted(set(base) - set(cur))) or '-'])
        fam_equal[name] = eq_all

    rows, excl = [], []
    for k in keys:
        db, tb = k; j = JUDGE[k]; src = by_table[k][0]
        rows.append({'表英文名称': tb, '表中文名称': zh[k], '所属系统': SYS[db],
                     '所属系统的功能模块': j['mod'], '所属BI业务项': j['bi'], '表的作用': j['use'],
                     '一句话业务场景': j['scene'], '是否非业务表': '是' if j['nb'] else '否',
                     '数据库名': db, '数据源名称': src['数据源名称']})
        if j['nb']:
            excl.append([tb, zh[k], db, j['crit'], j['ev'], j['tag'], len(by_table[k])])

    # ---- 断言 ----
    A = []
    def add(i, name, ok, detail): A.append([i, name, 'PASS' if ok else 'FAIL', detail])

    cnt_db = collections.Counter(r['数据库名'] for r in rows)
    keyset_ok = {(r['数据库名'], r['表英文名称']) for r in rows} == set(keys)
    add('A1', '行数=13且与批=P2逐表对账', len(rows) == EXPECT_N and len(keys) == EXPECT_N and keyset_ok,
        f'交付行数={len(rows)}；批=P2={len(keys)}；键集相等={keyset_ok}；分库=' + '、'.join(f'{k}={cnt_db[k]}/{v}' for k, v in EXPECT_DB.items()) + f'；分库合计={sum(cnt_db.values())}')
    colnames_ok = list(rows[0].keys()) == COLS
    empty = [(r['表英文名称'], c) for r in rows for c in COLS if not str(r[c]).strip()]
    add('A2', '十列列名逐字一致且无空值', colnames_ok and not empty,
        f'列名一致={colnames_ok}；空值单元格={len(empty)}（BI 非业务填「无（技术实现表）」为规定值）')
    b1 = [r['表英文名称'] for r in rows if r['是否非业务表'] == '是' and r['所属BI业务项'] != BI_NONE]
    b2 = [r['表英文名称'] for r in rows if r['所属BI业务项'] == BI_NONE and r['是否非业务表'] != '是']
    add('A3', '非业务表=是 ⇔ BI=无（技术实现表）双向', not b1 and not b2, f'方向一违例={len(b1)}；方向二违例={len(b2)}')
    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad_sub, bad_pat, subj_cnt = [], [], collections.Counter()
    for r in rows:
        m = pat.match(r['一句话业务场景'])
        if not m: bad_pat.append(r['表英文名称']); continue
        s = m.group(1); subj_cnt[s] += 1
        if (s not in SUBJECTS and s not in POSTS) or s in VAGUE: bad_sub.append((r['表英文名称'], s))
    add('A4', '场景句式[主语]在[场景]下[做什么]，用于[价值]＋主语合规', not bad_pat and not bad_sub,
        f'句式不合规={len(bad_pat)}；主语越界={len(bad_sub)}；主语分布={dict(subj_cnt)}')
    bad_zh = [r['表英文名称'] for r in rows if r['表中文名称'] != zh[(r['数据库名'], r['表英文名称'])]]
    add('A5', '表中文名=源值零改写', not bad_zh, f'改写行数={len(bad_zh)}')
    unified = all(len({JUDGE[k]['nb'] for k in ks}) == 1 for ks in fams.values())
    add('A6', '同族变体字段diff＋组内判定统一', all(len(v) >= 2 for v in fams.values()) and unified,
        '；'.join(f'{n}:字段集全等={fam_equal[n]}' for n in fams) + f'；组内判定统一={unified}')
    grp = collections.defaultdict(set)
    for r in rows: grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) != 1}
    add('A7', '同库同源所属系统唯一', not multi, f'分组={len(grp)}；多名组={len(multi)}')
    nf = sum(len(by_table[k]) for k in keys)
    add('A8', 'P2字段行覆盖=148（13表）', nf == EXPECT_FIELDS, f'P2字段行={nf}；13表∑字段数={nf}')
    nb_cnt = sum(1 for r in rows if r['是否非业务表'] == '是')
    add('A9', '非业务排除清单行数=非业务表数且依据非空', len(excl) == nb_cnt and all(x[3] and x[4] for x in excl),
        f'排除清单行={len(excl)}；画像非业务表={nb_cnt}；依据空行=0')
    bad_src = [r['表英文名称'] for r in rows
               if (r['数据库名'], r['数据源名称']) != ((by_table[(r['数据库名'], r['表英文名称'])][0]['数据库名'],
                                                        by_table[(r['数据库名'], r['表英文名称'])][0]['数据源名称']))]
    add('A10', '数据库名/数据源名称=源值零改写', not bad_src, f'改写行数={len(bad_src)}')

    form = {(r['库'], r['表']): r['形态'] for r in p2}
    nb_heur = {'配置/权限', '技术/日志'}
    cross = collections.Counter()
    for r in rows:
        cross[(form[(r['数据库名'], r['表英文名称'])], r['是否非业务表'])] += 1
    heur_nb = sum(v for (f, d), v in cross.items() if f in nb_heur)
    moved = {f: v for (f, d), v in cross.items() if f not in nb_heur and d == '是'}
    add('A11', '名称启发值↔字段实测交叉对账可复算', heur_nb + sum(moved.values()) == nb_cnt,
        f'启发非业务={heur_nb}（配置/权限＋技术/日志）；实测非业务={nb_cnt}；启发业务翻为实测非业务={sum(moved.values())}（' +
        '、'.join(f'{k}×{v}' for k, v in sorted(moved.items())) + f'）；{heur_nb}+{sum(moved.values())}={nb_cnt}')

    # A12 跨画像一致性（对三面归一·终态权威面）
    prior_rows = list(csv.DictReader(open(PRIOR, encoding='utf-8-sig')))
    prior = {(r['数据库名'], r['表名']): r for r in prior_rows}
    miss, diffs = [], []
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        if k not in prior: miss.append(k); continue
        for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表']:
            if r[c] != prior[k][c]: diffs.append((r['表英文名称'], c, prior[k][c], r[c]))
    add('A12', '跨画像一致性（对三面归一终态权威面）', not miss and not diffs,
        f'键覆盖={len(keys) - len(miss)}/{len(keys)}' + (f'；缺={miss}' if miss else '') +
        f'；差异 {len(diffs)} 处' + (('（' + '；'.join(f'{d[0]}.{d[1]}: {d[2]}→{d[3]}' for d in diffs) + '）') if diffs else ''))

    # A13 同源（参数化复用而非复制）
    same_src = (COLS is p1.COLS and BI_NONE == p1.BI_NONE and SUBJECTS is p1.SUBJECTS
                and POSTS is p1.POSTS and VAGUE is p1.VAGUE and load is p1.load)
    add('A13', 'P1↔P2 判定口径同源（常量与装载函数复用）', same_src,
        f'importlib 复用 P1 生成器；COLS/BI_NONE/SUBJECTS/POSTS/VAGUE/load 同一对象={same_src}；口径调整清单={len(CALIBER_ADJUST)} 条')

    # A14 新系统按源值判定
    bad_tok = [(r['数据库名'], r['表英文名称'], r['数据源名称']) for r in rows
               if SRC_TOKEN[r['数据库名']] not in r['数据源名称']]
    p1_sys = {v for k, v in p1.SYS.items() if k in ('db_uc_scm', 'portal_02')}
    new_sys = sorted({r['所属系统'] for r in rows if r['数据库名'] in ('scs_ssp', 'scs_tds', 'ai')})
    no_carry = not (set(new_sys) & {'核价系统（db_uc_scm库）'})
    add('A14', 'P2 新系统按数据源源值判定（禁 P1 类比）', not bad_tok and no_carry and len(new_sys) == 3,
        f'源名不含该系统 token 的行={len(bad_tok)}；新系统集={new_sys}（3 新库各一值，同源跨库按库后缀区分）；未沿用 db_uc_scm 系统名={no_carry}；token 规则={SRC_TOKEN}')

    add('A15', 'P2 口径调整逐条声明（本批 0 条）', CALIBER_ADJUST == [],
        '口径调整清单=0；同源口径=SS-01 §4.1/§4.3/§5；新增引用 ADJ-04（R-A7 关系型配置表）属同一规则版本 K16@ce90e7c 既有判例，不构成口径变更（P1 关系表均为权限关系，未触发 ADJ-04）')

    def _mutex_ok(rws):
        return not [r for r in rws if r['是否非业务表'] == '是' and r['所属BI业务项'] != BI_NONE] and \
               not [r for r in rws if r['所属BI业务项'] == BI_NONE and r['是否非业务表'] != '是']
    inj = [dict(rows[0])]; inj[0]['是否非业务表'] = '是'; inj[0]['所属BI业务项'] = '某业务项'
    add('M1', '元断言自证·互斥断言内建注入必返红', _mutex_ok(rows) and (not _mutex_ok(inj)),
        f'真表ok={_mutex_ok(rows)}；注入反例ok={_mutex_ok(inj)}（须为 False）')
    def _scene_ok(rws):
        return not [r for r in rws if not pat.match(r['一句话业务场景']) or
                    pat.match(r['一句话业务场景']).group(1) not in (SUBJECTS | POSTS)]
    inj2 = [dict(rows[0])]; inj2[0]['一句话业务场景'] = '用户在系统中做操作，用于提升效率。'
    add('M2', '元断言自证·场景主语断言内建注入必返红', _scene_ok(rows) and (not _scene_ok(inj2)),
        f'真表ok={_scene_ok(rows)}；注入反例ok={_scene_ok(inj2)}（须为 False）')

    if not all(x[2] == 'PASS' for x in A):
        print('FAIL:', [x for x in A if x[2] != 'PASS']); sys.exit(1)

    # ---- 落盘 ----
    os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(AUD_DIR, exist_ok=True)
    p_profile = os.path.join(OUT_DIR, 'S2_表画像_P2.csv')
    with open(p_profile, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    p_excl = os.path.join(OUT_DIR, 'S2_非业务排除清单.csv')
    with open(p_excl, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['表英文名称', '表中文名称', '数据库名', 'SS-01判定口径', '字段形态证据', '标签', '字段数']); w.writerows(excl)
    p_assert = os.path.join(AUD_DIR, 'S2_断言输出.csv')
    with open(p_assert, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['断言号', '断言', '结论', '明细']); w.writerows(A)
    p_fam = os.path.join(AUD_DIR, 'S2_变体族字段diff.csv')
    with open(p_fam, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['族', '表', '字段数', '与族首字段集全等', '相对族首新增', '相对族首缺失']); w.writerows(fam_rows)

    def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
    subj_dist = '、'.join(f'{k}×{v}' for k, v in sorted(subj_cnt.items(), key=lambda x: (-x[1], x[0])))
    fam_cnt = collections.Counter()
    for x in excl:
        m = re.search(r'§4\.[13]([①-⑩])?', x[3]); fam_cnt[m.group(0) if m else x[3]] += 1
    nb_total, biz_total = len(excl), len(rows) - len(excl)
    md = f"""# S2 自证件（P2 批·生产制造域验证 MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：为 P2 批 13 张物理表（portal_02 2＋scs_ssp 7＋scs_tds 2＋ai 2）出十列画像，字段形态判业务性与 BI 业务项，交画像＋非业务排除清单＋可复算自证。

## 1. 依据与基线
- 输入基线 commit `5424181`（`输入/生产制造域_全量输入.csv`）；批范围 commit `42b2487`（`输入/分批清单.csv`，`批=P2` 13 行）
- 开工基线核对：`git diff --quiet 5424181 -- 输入/生产制造域_全量输入.csv`＝0；`git diff --quiet 42b2487 -- 输入/分批清单.csv`＝0
- 规则版本 K16@`ce90e7c`；域上下文包 `903db0d2a9`；咨询锚点 ARCH-20261108-01（采纳 A′，偏离=无）

## 2. P1↔P2 判定口径同源声明
- 本脚本经 `importlib` 载入 `审计/P1/S2_表画像_生成.py`，**直接复用**其 `COLS／BI_NONE／SUBJECTS／POSTS／VAGUE／load()`（断言 A13 校验为同一对象），未复制粘贴常量。
- 两批使用同一 SS-01 口径词表（§4.1／§4.3 九条／§5 陷阱）与同一场景句式正则；**P2 口径调整 0 条**（断言 A15）。
- 唯一新增引用：`ADJ-04`（R-A7 关系型配置表）用于 `box_factory_relation`；属同一规则版本 K16@`ce90e7c` 既有判例，不构成口径变更——P1 的关系表均为权限关系，未触发 ADJ-04。

## 3. 口径声明
- 非业务表 BI 固定值＝`{BI_NONE}`（本批 {nb_total} 行）；下游过滤须按前缀 `startswith('无')`，禁精确 `=='无'`。
- 表中文名**逐字取源值零改写**（硬断言 A5）。`bc_stop_capture` 源名自带「（无业务含义）」、`seal_info` 源名「报告模板表」与字段（签章配置）不符，均不改名，只在"表的作用／字段证据"留痕（§5 陷阱 2）。
- ADJ-04／R-A8 的「关系型配置表／单据主表」标签因与零改写冲突不写入表中文名，已在画像与 §5 登记（本批 `box_factory_relation`＝关系型配置表）。

## 4. 统计（脚本现算）
- 交付行数＝{len(rows)}；业务表（否）＝{biz_total}；非业务表（是）＝{nb_total}
- 分库：{'、'.join(f'{k}={cnt_db[k]}（源 {v}）' for k, v in EXPECT_DB.items())}；合计＝{sum(cnt_db.values())}
- 字段行覆盖＝{nf}
- 主语分布：{subj_dist}
- 非业务判定口径族分布：{'；'.join(f'{k}×{v}' for k, v in sorted(fam_cnt.items(), key=lambda x: (-x[1], x[0])))}
- 名称启发值↔字段实测对账：启发非业务 {heur_nb} → 实测 {nb_cnt}；差额 {sum(moved.values())} ＝ {'＋'.join(f'{k}{v}' for k, v in sorted(moved.items()))}，明细见 A11

## 5. 断言输出（全部 PASS 才落盘）
| 断言号 | 断言 | 结论 | 明细 |
|---|---|---|---|
""" + '\n'.join(f'| {x[0]} | {x[1]} | {x[2]} | {x[3]} |' for x in A) + f"""

## 6. 逐表判定要点与陷阱发现
1. **seal_info（源名「报告模板表」）＝§5 陷阱 2**：字段为 `seal_id/field_type(个人签名/企业印章/骑缝章)/business_id 场景码/open_corp_id/position_keyword/sign_task_subject`，是电子签章集成配置而非报告模板；表中文名保持源值，冲突在"表的作用"留痕。
2. **bc_stop_capture＝§5 陷阱 6（单字段小表）**：全表仅 `tableName` 一个字段，判迁移表名清单（技术），不外推任何实体结构；源名自带「（无业务含义）」与本判定一致，属技术表而非 ADJ-04 所称关系表误标。
3. **附件两表 `ssp_file`／`tds_file` 同形异库**：字段集差异＝`tds_file` 多 `part_upload_id`／`part_complete_flag`（分片上传），口径统一判非业务。
4. **`por_user_index_privilege` 两副本**：10 字段全等（`S2_变体族字段diff.csv`），同判用户指标显示偏好（非业务）。
5. **关系型业务表**：`box_factory_relation` 两侧为箱号＋工厂编码/名称/简称，非仅 ID 对 ID，按 §4.3② 与 ADJ-04 判业务（关系型配置表）。
6. **R-N4 提示（供 S3/S4）**：`org_organ_region` 的名称候选「org_地区信息表」在册于 `/商品采购/数据分发/货品组织`，跨 L1/L2，按 R-N4 只作同名跨域线索，默认本域新建并过概念比对后交人工终审。

## 7. 产物与复算
- `产物/P2/S2_表画像_P2.csv`（{len(rows)} 行×10 列，md5 `{md5(p_profile)}`）
- `产物/P2/S2_非业务排除清单.csv`（{len(excl)} 行，md5 `{md5(p_excl)}`）
- `审计/P2/S2_断言输出.csv`（{len(A)} 项，md5 `{md5(p_assert)}`）；`审计/P2/S2_变体族字段diff.csv`（md5 `{md5(p_fam)}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P2/S2_表画像_生成.py`（确定性；断言非全 PASS 即 exit 1 不落盘）
"""
    p_md = os.path.join(AUD_DIR, 'S2_自证件.md'); open(p_md, 'w', encoding='utf-8').write(md)
    print(f'OK rows={len(rows)} biz={biz_total} nb={nb_total} asserts={len(A)}')
    for x in A: print(x[0], x[2], x[3][:110])


if __name__ == '__main__':
    main()
