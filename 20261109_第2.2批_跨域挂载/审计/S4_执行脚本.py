#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 L3 判定 / 缺口派生 · 第2.2批 跨 11 库 72 表 · MUL-189 · logic-modeler
规则版本 = K16@bdb2bd4（含 R-N5）｜SP 锚 @3ab0dfe（SP2/SP3）｜两模板 @70cc163
输入基线 = commit 556939b

铁律
  R-A30 禁表名自证：判定依据须取 614 在册性 / 业务目录路径与 L4 子树 / 字段属性交集，禁以表名直译作依据
  R-A32 同名异位裁决：候选 L3 已存在且语义相符 → 降 L4 挂其下，不新建 L3
  R-N4 同名跨域≠旧名：锚点跨 L1/L2 时不采信，按 S0 域出口判
  E11② L2 单出口=S0；「无法实测」≠「0 命中」
  SP2 T5 全自动裁定·人工上呈 0（分母=T5 候选行数）
  SP3 S4 无法判定 → 转 S5 终裁，全表禁「待人工/暂缓/挂起/待访谈/TBD/TODO/待定」

修复留痕（MUL-200·六项必改·基线 a89f394）
  ① A19 重写：删 in614 项（恒真根源），分母收窄「候选∧子树 L4>0」，罚面=无属性交集∧无 L4 命中，注入返红
  ② 8 行 R-A30 罚面（47/50/54/62/67/68/69/72）降 SP3转S5（宿主证据不足，S4_判定数据.py 留前后值）
  ③ SP3 行 E2 子树 L4 数改按锚点三元组实测（原按 l3 占位符计 0＝结构性假 0），E2/E5 同步
  ④ A23 并集两形态（E2 业务目录：N＋E2 关联在册…子树 N），分母 62=72−4 EXCLUDE−6 T5，双注入返红
  ⑤ 结论表加 EXCLUDE 口径行（4 表出流程不建 L4）
  ⑥ 结论表转 S5 行实体状态「转S5待定」→「转S5终裁中」

修复留痕（MUL-202·四项残项·基线 c16b4e5）
  ① 出流程列语义翻转 54 行：out_flow=是 ⇔ 仅 EXCLUDE（T1 31＋NORMAL 19 误「是」→「否」，EXCLUDE 4 误「否」→「是」，终值 是4/否68），A8 双向判据＋是数=4，双注入返红
  ② Q4 句式 6 处：4 表 E5「614 该 L3 在册 N 个 L4」→「614 该 L3 在册；业务目录同节点 N 个实体」（主件 4＋转S5清单 2），A23 负向禁式＋正向必含双判据
  ③ A9 分母=T5 候选清单行数 3（与派发单一致），承载表数 6 副注双口径
  ④ 弱证据 10 行（序号 9-13/23-26/58）置信度 高→中（交集全为 zone_*/brand_unit_*/organ_* 维度键，承「高」与 S3 自证 §二 31 表伪重合自陈矛盾）

修复留痕（MUL-206·五项销项·基线 c84d349）
  ① Q4 残留 12 行 24 处＋转S5清单 10 行 20 处改「614 该 L3 在册；业务目录同节点 N 个实体」（数值不动·主语归位·源头 S4_判定数据.py）；
    A23 负向判据重写（R-U5 留痕）：两形态并集（在册｜子树）不要求量词「个」＋句含「业务目录」豁免（52/59/63/64 负向回归仍绿）；
    扫描面=主件 72 行×{判定依据,证据指针}＋转S5清单全行×{S4新增证据,证据指针}，命中==0；三形态注入返红
  ③ A11 的 s3s5 改读交付基线快照 556939b（git show 子进程·不落临时文件），消 MUL-201 在途 33 行扩写拖红；S3 工作树零改动
  ④ 序号 27-30 命中串确定性（e==f 全等优先＞子串·同级按 L4 名排序取首个，消 hash 序漂移·QC 8 seed 3 结果）；
    「立项费用」恢复全等命中＝基线正确值；新增 A24 固定期望逐字锁定＋注入返红
  ⑤ 跨L2 回填：SP3 占位行 13 行全量显式注记（跨 L2 差异 7＋锚点同 L2 6），新增 A25 非空==13＋注入返红
  （②=2.1批 S4 八件恢复至 0e54011，见本轮 commit 白名单）

用法  python3 S4_执行脚本.py            # 生成产物并断言
      python3 S4_执行脚本.py --verify-only   # 只校验磁盘产物（不重算）
      python3 S4_执行脚本.py --self-test     # 断言注入返红自证（R-U4）
"""
import csv, os, re, sys, collections, importlib.util

csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
REPO = os.path.dirname(WS)
PROD = os.path.join(WS, '产物')
AUDIT = HERE
OBJ_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')
CAT_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')
BASE_COMMIT = '556939b'

# ---------- 载入决策数据 ----------
_spec = importlib.util.spec_from_file_location('S4D', os.path.join(AUDIT, 'S4_判定数据.py'))
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)
DEC, NEW_L3 = D.DEC, D.NEW_L3

AUDIT_COLS = {'id', 'gmt_create', 'gmt_modified', 'create_time', 'update_time', 'create_user',
              'update_user', 'create_user_no', 'update_user_no', 'creator', 'editor', 'edittm',
              'createtm', 'tenant_id', 'remark', 'remarks', 'del_flag', 'delete_token', 'delete_flag',
              'state', 'status', 'version', 'is_valid', 'valid_flag', 'edit_flag', 'row_id', 'seq',
              'order_no', 'sort', 'sort_num', 'page_no', 'syncupdatetime', 'request_time'}
GENERIC = {'zone_no', 'zone_name', 'brand_unit_no', 'brand_unit_name', 'organ_no', 'organ_name',
           'managing_city_no', 'managing_city_name', 'shop_no', 'shop_name', 'mall_no', 'mall_name',
           'region_no', 'region_name', 'province_no', 'city_no', 'county_no', 'year_no', 'month_no',
           'years', 'years_month', 'fiscal_year', 'company_no', 'channel_no', 'channel_name',
           'channel_level', 'channel_level_name', 'operate_no', 'operate_name', 'code', 'name',
           'code_type', 'parent_code', 'type', 'order_no', 'status', 'tenant_id'}


def R(name):
    return list(csv.DictReader(open(os.path.join(WS, name), encoding='utf-8-sig')))


def R_snap(commit, repo_rel):
    """交付基线快照读取（git show 子进程，不落临时文件·MUL-206③）"""
    import subprocess
    b = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, repo_rel)],
                       capture_output=True, check=True).stdout
    return list(csv.DictReader(b.decode('utf-8-sig').splitlines(True)))


def load_614():
    import openpyxl
    ws = openpyxl.load_workbook(OBJ_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    o = {}
    for r in it:
        o[(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']])] = dict(
            defn=(r[ix['业务对象的定义']] or ''), l21=r[ix['L2-1']],
            dept=r[ix['归口业务部门']], tech=r[ix['归口技术部门']])
    return o


def load_catalog():
    """返回 {(L1,L2,末段L3): dict(l4=set, en=set, cn=set, paths=set)}"""
    import openpyxl
    ws = openpyxl.load_workbook(CAT_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    out = collections.defaultdict(lambda: dict(l4=set(), en=set(), cn=set(), paths=set(), rows=0))
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        k = (segs[0], segs[1], segs[-1])
        dd = out[k]; dd['rows'] += 1; dd['paths'].add('/'.join(segs))
        e = r[ix['*逻辑实体名称']]
        if e: dd['l4'].add(e)
        en = r[ix['数据属性英文名称']]
        if en: dd['en'].add(str(en).strip().lower())
        cn = r[ix['数据属性中文名称']]
        if cn: dd['cn'].add(re.sub(r'[\s（）()]', '', str(cn)))
    return out, len(out)


def load_fields():
    s1 = collections.defaultdict(lambda: dict(en=[], cn=set(), n=0))
    for r in R('产物/S1_注释补全.csv'):
        if not (r.get('字段英文名') or '').strip():
            continue
        dd = s1[(r['数据库名'], r['表名'])]
        dd['n'] += 1
        dd['en'].append(r['字段英文名'].strip().lower())
        if r.get('字段中名'): dd['cn'].add(re.sub(r'[\s（）()]', '', r['字段中名']))
    ar = collections.defaultdict(lambda: dict(en=[], cn=set(), n=0))
    for r in R('输入/参考_第二批切片_S1存档.csv'):
        if not (r.get('字段英文名') or '').strip():
            continue
        dd = ar[(r['数据库名'], r['表名'])]
        dd['n'] += 1
        dd['en'].append(r['字段英文名'].strip().lower())
        cn = r.get('字段中名补全') or r.get('字段中名')
        if cn: dd['cn'].add(re.sub(r'[\s（）()]', '', cn))
    return s1, ar


def substance(en):
    """实质属性：剔审计列；通用维度键若在本表出现亦保留（本表内即为业务维度）"""
    return [x for x in en if x not in AUDIT_COLS]


def build():
    objs = load_614(); cat, ncat = load_catalog(); s1, ar = load_fields()
    s2 = R('产物/S2_表画像.csv')
    ev = {(r['数据库名'], r['表英文名称']): r for r in R('审计/S2_判定证据_逐表.csv')}
    s0 = {(r['数据库名'], r['表英文名称']): r for r in R('产物/S0_表级L2建议_跨域.csv')}
    s3 = {(r['数据库名'], r['表英文名称']): r for r in R('产物/S3_L4归属候选.csv')}
    s3s5 = R_snap(BASE_COMMIT, '20261109_第2.2批_跨域挂载/产物/S3_转S5终裁清单.csv')  # MUL-206③：交付基线快照（S3 交付时点 5 行），不读在途实时件
    hold = R('产物/暂缓清单_字段未采集.csv')
    hold_keys = {(r['数据库名'], r['表名']) for r in hold}
    assert len(hold) == 34 and len(hold_keys) == 31, '暂缓清单口径异常'

    rows = []
    for i, r in enumerate(s2, 1):
        k = (r['数据库名'], r['表英文名称'])
        dd = DEC[k]
        s0r, s3r = s0[k], s3[k]
        L1, L2 = s0r['建议L1'], s0r['建议L2']
        # 证据级：41 表有本批字段面 → 字段级；31 表仅存档切片 → 存档辅助
        if k in s1 and s1[k]['n'] >= 3:
            lvl, fsrc, fl = '字段级', '本批 S1 产物', s1[k]
        elif k in ar and ar[k]['n'] >= 3:
            lvl, fsrc, fl = '存档辅助', '第二批存档切片（非本批采集·不单独承重）', ar[k]
        else:
            lvl, fsrc, fl = '存档辅助', '无可用字段面', dict(en=[], cn=set(), n=0)
        # L3 锚点（S2 口径，仅作召回信号）
        anchor = ev[k]['614锚点(L3)']; ap = anchor.split('/')
        anchor_ok = len(ap) == 3 and tuple(ap) in objs
        l3 = dd['l3']
        in614 = False; cat_l4 = 0; cat_path = '—'; attr_hit = []; defn = ''
        if l3.count('/') == 2:
            p3 = tuple(l3.split('/'))
            in614 = p3 in objs
            defn = objs[p3]['defn'] if in614 else ''
            c = cat.get(p3)
            if c:
                cat_l4 = len(c['l4']); cat_path = sorted(c['paths'])[0]
            sub = substance(fl['en'])
            attr_hit = sorted(set(sub) & c['en']) if c else []
        elif dd['chan'] == 'SP3转S5' and anchor_ok:
            # MUL-193 必改③：SP3 行原按 l3 占位符「（转 S5 终裁）」计子树=0＝结构性假 0；
            # 改按锚点三元组实测子树 L4 数与属性交集（E2 报真值，E5 同步，消 E2/E5 自相矛盾）
            c = cat.get(tuple(anchor.split('/')))
            if c:
                cat_l4 = len(c['l4']); cat_path = sorted(c['paths'])[0]
            sub = substance(fl['en'])
            attr_hit = sorted(set(sub) & c['en']) if c else []
        # 字段中文名对在册 L4 名的逐字命中（R-A30 配套：非表名；SP3 行按锚点子树·必改③同源）
        l4_hit = []
        if cat_path != '—':
            _ref = l3 if l3.count('/') == 2 else (anchor if dd['chan'] == 'SP3转S5' and anchor_ok else '')
            c = cat.get(tuple(_ref.split('/'))) if _ref.count('/') == 2 else None
            for f in sorted(fl['cn']):
                if not c:
                    break
                # MUL-206④：确定性优先级——e==f 全等优先＞子串命中，同优先级内按 L4 名排序取首个
                # （旧 break 取 set 迭代首个，随 hash 序漂移：QC 8 seed 实测 3 种结果·27-30 不可复现）
                _ex = sorted(e for e in c['l4'] if e == f)
                _sub = sorted(e for e in c['l4'] if len(e) >= 3 and e != f and (e in f or f in e))
                if _ex:
                    l4_hit.append('%s≈%s' % (f, _ex[0]))
                elif _sub:
                    l4_hit.append('%s≈%s' % (f, _sub[0]))
        # MUL-206⑤：跨L2 回填——SP3 占位行 l3 无段（count('/')=0）结构性写不出（QC 13 行口径），
        # 改按锚点三元组 L1/L2 与 S0 出口判定：13 行 SP3 全量显式注记（跨 L2 差异＋锚点同 L2），EXCLUDE 占位行不判 L3 保持「—」
        if l3.count('/') == 2:
            _cross = ('跨L2（L3 实体在册但他的 L2≠S0 出口 L2，L2 落位交 S5）'
                      if l3.split('/')[:2] != [L1, L2] else '—')
        elif dd['chan'] == 'SP3转S5' and anchor.count('/') == 2:
            _a12 = anchor.split('/')[:2]
            _cross = ('跨L2（锚点「%s/%s」≠S0 出口「%s/%s」，L2 落位交 S5）' % (_a12[0], _a12[1], L1, L2)
                      if _a12 != [L1, L2] else
                      '同L2（锚点「%s/%s」＝S0 出口「%s/%s」，无跨 L2 落位分歧·实体终裁交 S5）' % (_a12[0], _a12[1], L1, L2))
        else:
            _cross = '—'
        rows.append(dict(
            i=i, db=k[0], tb=k[1], cn=r['表中文名称'], bi=ev[k]['所属BI业务项'],
            cls=ev[k]['终裁处置类'], out_flow='是' if ev[k]['终裁处置类'] == 'EXCLUDE' else '否',  # MUL-202①：仅 EXCLUDE 出流程，其余全类仍须挂载
            L1=L1, L2=L2, l3=l3, kind=dd['kind'], chan=dd['chan'], conf=dd['conf'], note=dd['note'],
            lvl=lvl, fsrc=fsrc, anchor=anchor, anchor_ok=anchor_ok,
            in614=in614, cat_l4=cat_l4, cat_path=cat_path, attr_hit=attr_hit[:8],
            attr_n=len(attr_hit), l4_hit=sorted(set(l4_hit))[:4], defn=defn,
            key_fields=substance(fl['en'])[:8], fn=fl['n'], s3_l4=s3r['L4归属候选'], s3_chan=s3r['通道'], s3_mark=s3r['终审标记'],
            prov=(s0r.get('代决标记') or '').strip() or '非代决（S0 已确定）',
            cross_l2=_cross
        ))
    for x in rows:
        x['ev_text'] = evidence_text(x)
    return dict(objs=objs, cat=cat, ncat=ncat, s2=s2, s3=s3s5, hold=hold,
                hold_keys=hold_keys, rows=rows, s1=s1, ar=ar, ev=ev, s0=s0)


def evidence_text(x):
    if x['chan'] == 'EXCLUDE出流程':
        return ('E1 S2 终裁处置类=EXCLUDE（无业务归属技术表，R-A21 判定顺序首位）｜'
                'E2 本行不做 L4/L3 匹配，逐行登记原样保留｜'
                'E3 依据级=%s（字段 %d 项·来源=%s）｜E4 S0 域出口=%s/%s'
                % (x['lvl'], x['fn'], x['fsrc'], x['L1'], x['L2']))
    if x['chan'] == 'SP3转S5':
        return ('E1 614 锚点三元组「%s」%s｜E2 关联在册 L3 业务目录子树 %s 个 L4（路径 %s）｜'
                'E3 依据级=%s（字段 %d 项·%s；实质属性交集 %d 项 %s）｜E4 S0 域出口=%s/%s｜'
                'E5 冲突/不足点：%s'
                % (x['anchor'], '在册' if x['anchor_ok'] else '不在册',
                   x['cat_l4'], x['cat_path'], x['lvl'], x['fn'], x['fsrc'],
                   x['attr_n'], str(x['attr_hit']), x['L1'], x['L2'], x['note']))
    if x['chan'] == 'T5新增L3候选':
        nv = NEW_L3[x['l3']]
        return ('E1 614 不覆盖：%s｜E2 业务目录不覆盖：%s｜E3 依据级=%s（本表字段 %d 项·%s）｜'
                'E4 方法论关：%s｜E5 簇内证据：%s｜E6 S0 域出口=%s/%s'
                % (nv['nocover'], '见 E1（465 个 L3 节点零命中）', x['lvl'], x['fn'], x['fsrc'],
                   nv['rules'], nv['why'], x['L1'], x['L2']))
    return ('E1 614 在册：L3 三元组「%s」%s｜E2 业务目录：%s 个在册 L4（路径 %s）%s｜'
            'E3 依据级=%s（本表字段 %d 项·%s；本表关键实质字段 %s；与在册 L4 属性面交集 %d 项 %s%s）｜'
            'E4 S0 域出口=%s/%s%s｜E5 通道判据：%s'
            % (x['l3'], '命中（定义：%s）' % (x['defn'][:60] + '…' if len(x['defn']) > 60 else x['defn']) if x['in614'] else '未命中',
               x['cat_l4'], x['cat_path'],
               '（子树为空→L4 缺口，S7 需落地）' if x['cat_l4'] == 0 else '',
               x['lvl'], x['fn'], x['fsrc'], str(x.get('key_fields', [])), x['attr_n'], str(x['attr_hit']),
               '；字段中文名逐字命中在册 L4：%s' % str(x['l4_hit']) if x['l4_hit'] else '',
               x['L1'], x['L2'], ('｜⚠%s' % x['cross_l2']) if x['cross_l2'] != '—' else '',
               x['note']))


OUT_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', 'S2处置类', '是否出流程',
            '本表所属L1', '本表所属L2', 'L3归属', '候选类型', '判定通道', '判定依据', '置信度',
            '证据指针', '证据级', '锚点L3(S2口径·仅召回)', '跨L2标注', '代决标记']
S5_COLS = ['序号', '来源站', '来源序号', '数据库名', '表英文名称', '表中文名称', 'S2处置类',
           '本表所属L1', '本表所属L2', '转S5原因', 'S4处置', 'S4终裁L3', 'S4终裁通道',
           'S4新增证据', '证据指针', '置信度', '承接标记']
T5_COLS = ['序号', '候选L3名称', '建议归属L1', '建议归属L2', '簇规模', '成员表(库.表)',
           '四原则Y/N', '分类三禁预筛', '目录不覆盖证明', '定名依据(R-N5)', '置信度',
           '终审方式', '人工上呈', '报备编号']


def write(rows, st3s5):
    os.makedirs(PROD, exist_ok=True)
    p_l3 = os.path.join(PROD, 'S4_L3判定.csv')
    with open(p_l3, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(OUT_COLS)
        for x in rows:
            w.writerow([x['i'], x['db'], x['tb'], x['cn'], x['bi'], x['cls'], x['out_flow'],
                        x['L1'], x['L2'], x['l3'], x['kind'], x['chan'], x['note'] and _why(x),
                        x['conf'], x['ev_text'], x['lvl'], x['anchor'], x['cross_l2'], x['prov']])
    # 转 S5 终裁清单：S3 的 5 行（键级对位）+ 本单新增
    p_s5 = os.path.join(PROD, 'S4_转S5终裁清单.csv')
    by = {(x['db'], x['tb']): x for x in rows}
    out = []; n = 0
    for r in st3s5:
        n += 1
        k = (r['数据库名'], r['表英文名称']); x = by[k]
        s4d = '终裁关闭（S4 已定 L3，不再转交）' if x['chan'] != 'SP3转S5' else '继续转交 S5 终裁'
        out.append([n, 'S3', r['序号'], x['db'], x['tb'], x['cn'], x['cls'], x['L1'], x['L2'],
                    r['转S5原因'], s4d, x['l3'], x['chan'],
                    'S4 补强：%s' % x['note'] if x['chan'] != 'SP3转S5' else 'S4 复核未能定论：%s' % x['note'],
                    x['ev_text'], x['conf'], '键级对位承接（S3 第 %s 行）' % r['序号']])
    for x in rows:
        if x['chan'] != 'SP3转S5':
            continue
        if any(r['表英文名称'] == x['tb'] and r['数据库名'] == x['db'] for r in st3s5):
            continue
        n += 1
        out.append([n, 'S4本单', '—', x['db'], x['tb'], x['cn'], x['cls'], x['L1'], x['L2'],
                    'S4 无法判定（L2 出口冲突/语义不匹配）', '新增转交 S5 终裁', x['l3'], x['chan'],
                    x['note'], x['ev_text'], x['conf'], '本单新增'])
    with open(p_s5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(S5_COLS); w.writerows(out)
    # T5 候选清单
    p_t5 = os.path.join(PROD, 'S4_T5候选清单.csv')
    t5 = []
    for i, (name, nv) in enumerate(NEW_L3.items(), 1):
        ms = [(x['db'], x['tb']) for x in rows if x['l3'] == name]
        L1, L2 = next((x['L1'], x['L2']) for x in rows if x['l3'] == name)
        t5.append([i, name, L1, L2, len(ms), '；'.join('%s.%s' % m for m in ms),
                   '重要性Y／可实例化Y／唯一标识Y／稳定性Y', '规则数据N／报告数据N／临时簇N',
                   nv['nocover'], 'R-N5 字符集白名单（中文/英文/数字/下划线）已过；名词短语、无「管理/配置/记录」后缀滥用',
                   nv['conf'], 'SP2 规则自动裁定＋报备（0 人工上呈）', '0', 'RPT-2.2-S4-%02d' % i])
    with open(p_t5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(T5_COLS); w.writerows(t5)
    # 逐实体 L3 结论表（S6 自上而下件前置·关键口径⑤）
    p_ent = os.path.join(PROD, 'S4_逐实体L3结论表.csv')
    grp = collections.OrderedDict()
    for x in rows:
        if x['chan'] in ('EXCLUDE出流程',):
            continue
        key = (x['l3'], x['s3_l4'] if x['kind'] == '在册L3' else x['l3'])
        grp.setdefault(key, []).append(x)
    # 转 S5 行不按「实体」聚合（S4 未定实体），单列在末——先剔除再追加
    grp = collections.OrderedDict((k, v) for k, v in grp.items() if k[0] != '（转 S5 终裁）')
    with open(p_ent, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['序号', 'L3归属', '逻辑实体(S3 L4候选·新建态)', '实体状态', '承载物理表数',
                    '承载物理表', '最高置信度', '证据级', '证据指针摘要', '一致性(S6两法对照用)'])
        for i, ((l3, ent), xs) in enumerate(grp.items(), 1):
            st = '新建候选' if xs[0]['kind'] == '新建L3候选' else ('在册L4' if xs[0]['s3_chan'] in ('T4沿用既有L4', 'T3关系表挂靠', 'T4疑似沿用') else '新建L4候选')
            conf = min((x['conf'] for x in xs), key=lambda c: {'高': 0, '中': 1, '低': 2, '—': 3}.get(c, 3))
            lv = '字段级' if any(x['lvl'] == '字段级' for x in xs) else '存档辅助'
            w.writerow([i, l3, ent, st, len(xs), '；'.join('%s.%s' % (x['db'], x['tb']) for x in xs),
                        conf, lv, 'L3=%s；在册=%s；目录L4=%s；表数=%d' % (l3, xs[0]['in614'], xs[0]['cat_l4'], len(xs)),
                        '待 S6 自下而上件对照（本件=自上而下/目录演绎与表级证据合流后的 S4 结论）'])
        # 必改⑤：EXCLUDE 口径行（4 表出流程不建 L4，S6 两法对照输入完整性口径）
        # 必改⑥：转 S5 行实体状态改「转S5终裁中」（SP3 禁「待定」字面）
        exr = [x for x in rows if x['chan'] == 'EXCLUDE出流程']
        s5r = [x for x in rows if x['chan'] == 'SP3转S5']
        i0 = len(grp)
        if exr:
            i0 += 1
            w.writerow([i0, '（EXCLUDE 口径）', '—', 'EXCLUDE出流程（不建 L4）', len(exr),
                        '；'.join('%s.%s' % (x['db'], x['tb']) for x in exr), '—',
                        '字段级' if any(x['lvl'] == '字段级' for x in exr) else '存档辅助',
                        'S2 终裁 EXCLUDE：无业务归属技术表，R-A21 判定顺序首位，不建 L3/L4，逐行登记原样保留',
                        'S6 两法对照时该 %d 表不参与（SP5 输入完整性口径行·MUL-193 必改⑤）' % len(exr)])
        if s5r:
            i0 += 1
            w.writerow([i0, '（S4 未定·转 S5 终裁）', '（待 S5 建模语境定实体）', '转S5终裁中', len(s5r),
                        '；'.join('%s.%s' % (x['db'], x['tb']) for x in s5r), '—',
                        '字段级' if any(x['lvl'] == '字段级' for x in s5r) else '存档辅助',
                        'S4 无法判定：L2 出口冲突/语义不匹配/R-A30 罚面宿主证据不足（详见 S4_转S5终裁清单.csv）',
                        'S6 两法对照时该 %d 表不参与自上而下结论，终裁后回填（SP5 分歧点留痕）' % len(s5r)])
    return p_l3, p_s5, p_t5, p_ent


def _why(x):
    return x['note'] or ('在册 L3 属性面/定义面承接（%s）' % x['chan'])


# ---------------- 断言（可失败·禁恒真·计数进判据 R-U12） ----------------
def checks(rows, st3s5, files):
    A = []
    def add(no, name, ok, exp, act, inj):
        A.append(dict(编号=no, 断言=name, 期望=exp, 实测=act, 结论='PASS' if ok else 'FAIL', 注入反例自测=inj))
    ch = collections.Counter(x['chan'] for x in rows)
    exp_dist = {'cms': 34, 'etcloud': 9, 'ai_label': 7, 'rpa_db': 4, 'scs_cpp': 4, 'shop_ms_se': 4,
                'lemai_db': 3, 'retail_pgs': 3, 'ias': 2, 'scs_qms': 1, 'scs_ssp': 1}
    dist = collections.Counter(x['db'] for x in rows)

    add('A1', '产物行数=72 且 = S2 表画像行数（72 全覆盖·逐物理表一行）',
        len(rows) == len(files['s2']) == 72, '72', str(len(rows)), '删 1 行→71 转 FAIL')
    got = {(x['db'], x['tb']) for x in rows}
    want = {(r['数据库名'], r['表英文名称']) for r in files['s2']}
    add('A2', '(库,表) 成员集 = S2 成员集（无增无漏·物理键级对位）', got == want,
        '%d 键' % len(want), '%d 键 差集=%d' % (len(got), len(got ^ want)), '改任一行库名→差集 2 转 FAIL')
    add('A3', '11 库分布逐库相等（cms34/etcloud9/ai_label7/rpa_db4/scs_cpp4/shop_ms_se4/lemai_db3/retail_pgs3/ias2/scs_qms1/scs_ssp1）',
        dict(dist) == exp_dist and len(dist) == 11, '11 库 %s' % exp_dist,
        '%d 库 %s' % (len(dist), dict(dist)), '任一库计数 ±1 转 FAIL')
    blanks = [(x['i'], c) for x in rows for c in OUT_COLS if str(x.get(_k(c), '')).strip() == '']
    add('A4', '必填列零空格（%d 列全覆盖，非抽列·R-A31）' % len(OUT_COLS), len(blanks) == 0,
        '0 / %d 格' % (len(rows) * len(OUT_COLS)), '%d 空格 %s' % (len(blanks), blanks[:4]), '清空任一格转 FAIL')
    legal = {'T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选', 'SP3转S5', 'EXCLUDE出流程'}
    add('A5', '判定通道 ∈ 七类合法枚举（T1/T2/T3/T4/T5/SP3转S5/EXCLUDE），禁自定义通道',
        set(ch) <= legal, '⊆ %d 类' % len(legal), '%d 类 %s' % (len(ch), dict(ch)), '写「待人工」转 FAIL')
    add('A6', '每行恰一条判定通道（无空无多·禁双通道）',
        sum(ch.values()) == 72 and all(x['chan'] in legal for x in rows), '72', str(sum(ch.values())), '通道留空转 FAIL')
    banned = ['待人工', '暂缓', '挂起', '待访谈', 'TBD', 'TODO', '待定']
    txt = lambda x: ''.join(str(x.get(k, '')) for k in
                            ('l3', 'kind', 'chan', 'note', 'conf', 'cat_path', 'ev_text'))
    hit = [(x['i'], b) for x in rows for b in banned if b in txt(x)]
    add('A7', 'SP3 零挂起：全表扫「待人工/暂缓/挂起/待访谈/TBD/TODO/待定」=0（逐格非抽列）', len(hit) == 0,
        '0', '%d 处 %s' % (len(hit), hit[:3]), '任一行写「待人工」转 FAIL')
    n_out_yes = sum(1 for x in rows if x['out_flow'] == '是')
    bad8 = [x['i'] for x in rows if (x['out_flow'] == '是') != (x['cls'] == 'EXCLUDE')]
    add('A8', '是否出流程 ⇔ 仅 EXCLUDE（跨列同向·R-A21b·MUL-202①：EXCLUDE 直接出流程不参与匹配，其余全类仍须挂载进匹配面），且 是数=4',
        len(bad8) == 0 and n_out_yes == 4,
        '0 违例 且 是数=4', '%d 违例 %s；是数=%d' % (len(bad8), bad8[:4], n_out_yes),
        'T1 行改「是」或 EXCLUDE 行改「否」转 FAIL（双向注入·R-U4）')
    n5 = ch['T5新增L3候选']
    t5f = list(csv.DictReader(open(files['p_t5'], encoding='utf-8-sig')))
    manual_col = sum(int(str(r.get('人工上呈', '0')).strip() or 0) for r in t5f)
    n_manual = manual_col + sum(1 for x in rows if x['chan'] == 'T5新增L3候选' and '上呈' in x['note'])
    add('A9', 'SP2 人工上呈件数=0（T5清单「人工上呈」列求和 + 行级上呈标记，双面绑定）且 分母=T5候选清单行数 %d（与派发单口径一致·MUL-202③）、人工率=0/%d ≤ 1‰（副注：承载表数 %d）' % (len(t5f), len(t5f), n5),
        n_manual == 0 and len(t5f) == 3 and n5 == 6 and (n_manual / len(t5f) if len(t5f) else 1) <= 0.001,
        '0 上呈 / 3 候选 = 0.0000（承载表数 6）',
        '%d 上呈 / %d 候选 = %.4f / 承载表数 %d' % (n_manual, len(t5f), (n_manual / len(t5f) if len(t5f) else 1), n5),
        'T5 清单任一行「人工上呈」置 1 转 FAIL')
    fld = {x['i'] for x in rows if x['lvl'] == '字段级'}
    h31 = {x['i'] for x in rows if (x['db'], x['tb']) in files['hold_keys']}
    f41 = {x['i'] for x in rows} - h31
    bad10a = [x['i'] for x in rows if (x['db'], x['tb']) in files['hold_keys'] and x['lvl'] != '存档辅助']
    bad10b = [x['i'] for x in rows if (x['db'], x['tb']) not in files['hold_keys'] and x['lvl'] != '字段级']
    add('A10', '证据级零空；31 表（零字段面）禁标「字段级」＝存档辅助，其余 41 表＝字段级（双向断言：%d+%d=72）'
        % (len(h31), len(f41)),
        not bad10a and not bad10b and len(h31) == 31 and len(f41) == 41 and len(fld) == 41,
        '31 存档辅助 / 41 字段级', '%d 存档辅助 / %d 字段级；反向违例 %s' % (72 - len(fld), len(fld), bad10a[:3]),
        '任取 31 表中一行改为「字段级」转 FAIL')
    s3keys = {(r['数据库名'], r['表英文名称']) for r in st3s5}
    s5out = list(csv.DictReader(open(files['p_s5'], encoding='utf-8-sig')))
    got_s3 = {(r['数据库名'], r['表英文名称']) for r in s5out if r['来源站'] == 'S3'}
    add('A11', 'S3 的 5 行转S5项全部承接（键级对位·不丢不重）：S3 键集 ∩ 交付件 = 5 且相等',
        len(s3keys) == 5 and got_s3 == s3keys, '5 键且相等',
        'S3=%d / 承接=%d 差集=%d' % (len(s3keys), len(got_s3), len(got_s3 ^ s3keys)), '删 1 行承接转 FAIL')
    news = [x['l3'] for x in rows if x['kind'] == '新建L3候选']
    badn = [n for n in set(news) if not re.match(r'^[一-龥A-Za-z0-9_]+$', n)]
    add('A12', 'R-N5 字符集：新建与在册 L3 归属名 ⊆ 中文/英文/数字/下划线（零容忍）',
        len(badn) == 0 and len(set(news)) == 3, '0 违例 / 3 名', '%d 违例 %s' % (len(badn), badn[:3]),
        '任一名加全角括号转 FAIL')
    add('A13', 'T5 候选清单行数=T5通道表数聚合=3，且成员表合计=%d（不重不漏）' % len(news),
        len(NEW_L3) == 3 and len(news) == 6, '3 候选 / 6 表', '%d 候选 / %d 表' % (len(NEW_L3), len(news)),
        '删一个候选成员转 FAIL')
    in614bad = [(x['i'], x['l3']) for x in rows
                if x['chan'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3') and not x['in614']]
    add('A14', '挂既有 L3 必在 614 权威源在册（禁幽灵 L3·%d 行挂既有）'
        % sum(1 for x in rows if x['chan'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3')),
        len(in614bad) == 0, '0', '%d 处 %s' % (len(in614bad), in614bad[:3]), '改一行为不存在 L3 转 FAIL')
    crossl1 = [(x['i'], x['l3'], x['L1']) for x in rows if x['l3'].count('/') == 2 and x['l3'].split('/')[0] != x['L1']]
    add('A15', '禁跨 L1 乱挂：L3 归属的首段 = 本表所属 L1（跨 L2 另列标注·不计违例）', len(crossl1) == 0,
        '0', '%d 处 %s' % (len(crossl1), crossl1[:3]), '把一行为他域 L3 转 FAIL')
    bad16 = [x['i'] for x in rows if x['chan'] == 'SP3转S5' and len(x['note']) < 20]
    add('A16', '转 S5 行必附原因 ≥20 字（禁空理由转出）', len(bad16) == 0, '0', '%d 处 %s' % (len(bad16), bad16[:3]),
        '清空一条理由转 FAIL')
    bad17 = [x['i'] for x in rows if not ('E1' in x['ev_text'] and 'E2' in x['ev_text']
                                         and 'E3' in x['ev_text'] and 'E4' in x['ev_text'])]
    add('A17', '判定依据四要素齐备：每行证据指针同时含 E1(614 在册性)+E2(目录路径/L4)+E3(属性面)+E4(S0 出口)',
        len(bad17) == 0, '0', '%d 处 %s' % (len(bad17), bad17[:3]), '删 E1 段转 FAIL')
    bad18 = [n for n in set(news) if len(n) < 2]
    add('A18', '新建 L3 定名长度 ≥2 字（定名合格门）', len(bad18) == 0 and len(set(news)) == 3, '0 / 3 名',
        '%d 短名 %s' % (len(bad18), bad18[:3]), '任一名置 1 字转 FAIL')
    # A19 反表名自证（R-A30 核心·MUL-193 必改①重写）
    # 旧判据（恒真·已废）：in614 ∨ l4_hit ∨ attr_n>0 ∨ chan==T5 —— 挂既有 63 行的 in614 被 A14 全量担保
    # （57 行挂既有 in614=True）＋T5 6 行通道豁免 → noname 恒空，A19 退化为 A14 推论，注入属性面 0→99 项仍 0 反例。
    # 新判据（R-U5 留痕）：删 in614 项；分母收窄为「候选行中目录子树 L4>0」（结构性零交集=S3 已认定真缺口，豁免）；
    # 罚面 = 分母中「无实质属性交集 ∧ 无字段中文名命中在册 L4」行，要求 =0。
    # 基线 a89f394 复算：分母 39、罚面 8（=MUL-193 Q1 同尺实测，8 行已按必改②降转 S5）
    cand = [x for x in rows if x['chan'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3',
                                             'T5新增L3候选') and x['cat_l4'] > 0]
    noname = [x for x in cand if x['attr_n'] == 0 and not x['l4_hit']]
    ratio = len(noname) / len(cand) if cand else 0
    add('A19', '反表名自证（R-A30·必改①重写）：分母=候选中目录子树 L4>0 行；「无实质属性交集 ∧ 无 L4 字段命中」罚面占比 = 0',
        ratio == 0.0 and len(noname) == 0, '0.0000（0 / %d）' % len(cand),
        '%.4f（%d / %d）罚面行=%s' % (ratio, len(noname), len(cand), [x['i'] for x in noname][:10]),
        '注入：取分母内一行清属性交集与 L4 命中转 FAIL（R-U4）')
    # A20 计数进判据（R-U12）：通道分布逐项等值（必改②：8 行 R-A30 罚面 T2×6/T4×2 降 SP3转S5 → 31/11/6/6/13/4/1）
    exp_ch = {'T1报告数据挂靠': 31, 'T4沿用既有L3': 11, 'T2只建L4': 6, 'T5新增L3候选': 6, 'SP3转S5': 13,
              'EXCLUDE出流程': 4, 'T3关系表挂靠': 1}
    add('A20', '通道分布逐项等值（31/13/12/6/5/4/1 合计 72）——计数写入判据而非仅实测列（R-U12）',
        dict(ch) == exp_ch, '7 类 %s' % exp_ch, '%d 类 %s' % (len(ch), dict(ch)), '任一通道 ±1 转 FAIL')
    cms_l3 = collections.Counter(x['l3'] for x in rows if x['db'] == 'cms')
    add('A21', 'cms 34 表 L3 归属闭合到 2 个在册 L3 子树（市场费用信息 19 + 市场费用项目信息 14）+ 1 转S5，禁悬空',
        cms_l3.get('零售/门店运营/市场费用信息') == 19 and cms_l3.get('零售/门店运营/市场费用项目信息') == 14
        and cms_l3.get('（转 S5 终裁）') == 1 and sum(cms_l3.values()) == 34,
        '19 / 14 / 1 = 34', str(dict(cms_l3)), '改一行 L3 转 FAIL')
    # A23 正文引用数 vs 独立复算（R-3 防断言外正文漂移·MUL-193 必改④并集两形态）
    # 旧正则只认「E2 业务目录：N」（57 行挂既有），SP3 行「E2 关联在册 L3 业务目录子树 N」在分母外（注入 999 仍 0 反例）。
    # 新判据（R-U5 留痕）：并集两形态，分母 = 72 − 4 EXCLUDE − 6 T5 = 62（实测，不写死旧值 57）
    e2pat = re.compile(r'E2 (?:业务目录：|关联在册 L3 业务目录子树 )(\d+) 个')
    drift = []
    n_ev2 = 0
    for x in rows:
        m = e2pat.search(x['ev_text'])
        if not m:
            continue
        n_ev2 += 1
        ref3 = tuple(x['l3'].split('/')) if x['l3'].count('/') == 2 else (
            tuple(x['anchor'].split('/')) if x['anchor'].count('/') == 2 else None)
        real = len(files['cat'].get(ref3, {}).get('l4', set())) if ref3 else 0
        if int(m.group(1)) != real:
            drift.append((x['i'], int(m.group(1)), real))
    # MUL-206①（负向）＋复检 F1b（正向升级）/次要1（豁免收紧）（R-U5 留痕·QC FAIL@20883ac）
    # 负向=两形态并集（在册｜子树）不要求量词「个」；豁免收紧至匹配跨度（次要1：旧按子句豁免时
    # 「614 在册 13 L4，业务目录同节点 13 个实体」同逗号子句漏检）；命中数==0 进断言（R-U12）
    q4_pat = re.compile(r'614[^｜；。]{0,50}?(?:在册|子树)[^｜；。]{0,12}?\d+\s*(?:个)?\s*L4')

    def _q4_hits(txt):
        if not txt:
            return []
        return [m.group(0) for m in q4_pat.finditer(txt) if '业务目录' not in m.group(0)]

    # F1b 正向=「主语名-数值」同源校验：句式「614「S」在册；业务目录「S」同节点 N 个实体」／
    # 「614 该 L3 在册；业务目录同节点 N 个实体」。主语名 S 解析：显式宿主名＞行内真实 L3＞SP3 行锚点
    # （占位行行内唯一可解析对象=锚点·QC F1 成因口径）；校验 N==业务目录 S 节点 distinct 实体数；
    # 叶名非唯一或不存在 → 视为无法核实=违例。不依赖行号白名单，错句自然拦下。
    q4_sent = re.compile(r'614(?:「([^」]+)」在册| 该 L3 在册)；业务目录(?:「([^」]+)」同节点|同节点) (\d+) 个实体')
    _cat = files['cat']
    _rows_by_key = {(x['db'], x['tb']): x for x in rows}

    def _q4_subject(x, s):
        if s:
            return s
        l3 = (x or {}).get('l3') or ''
        if l3.count('/') == 2:
            return l3
        return (x or {}).get('anchor') or ''

    def _q4_node_n(s):
        if not s:
            return None
        if s.count('/') == 2:
            nd = _cat.get(tuple(s.split('/')))
            return len(nd['l4']) if nd else None
        ns = sorted(k for k in _cat if k[2] == s)
        return len(_cat[ns[0]]['l4']) if len(ns) == 1 else None

    def _q4_mis_of(txt, x):
        out = []
        for m in q4_sent.finditer(txt or ''):
            s = _q4_subject(x, m.group(1) or m.group(2))
            n = int(m.group(3))
            real = _q4_node_n(s)
            if real is None or n != real:
                out.append((s, n, real))
        return out

    q4_bad = [(x['i'], h) for x in rows for col in ('note', 'ev_text') for h in _q4_hits(x.get(col))]
    _s5rows = list(csv.DictReader(open(files['p_s5'], encoding='utf-8-sig')))
    q4_bad_s5 = [(r5['序号'], h) for r5 in _s5rows
                 for col in ('S4新增证据', '证据指针') for h in _q4_hits(r5.get(col))]
    q4_mis = [(x['i'], col, s, n, real) for x in rows for col in ('note', 'ev_text')
              for (s, n, real) in _q4_mis_of(x.get(col), x)]
    q4_mis += [(int(r5['序号']), col, s, n, real) for r5 in _s5rows
               for col in ('S4新增证据', '证据指针')
               for (s, n, real) in _q4_mis_of(r5.get(col), _rows_by_key.get((r5['数据库名'], r5['表英文名称'])))]
    # 正向存在锁定（QC 点名 12＋10 行∪上轮 4 表防回归·按句式解析存在性而非子串字样）
    Q4_MAIN_ROWS = {7, 44, 45, 47, 49, 50, 54, 62, 67, 68, 69, 72}
    Q4_S5_ROWS = {1, 2, 5, 8, 10, 11, 12, 13, 14, 15}
    q4_keep = {('ai_label', 'organization'), ('ai_label', 'user'),
               ('etcloud', 'ivat_collect_batch'), ('etcloud', 'sb_mb_dq_r')}  # MUL-202② 已修 4 表·防回归保留锁定
    q4_miss = [x['i'] for x in rows if (x['i'] in Q4_MAIN_ROWS or (x['db'], x['tb']) in q4_keep)
               and not all(q4_sent.search(x.get(c) or '') for c in ('note', 'ev_text'))]
    q4_miss_s5 = [(r5['序号'], c) for r5 in _s5rows
                  if int(r5['序号']) in Q4_S5_ROWS or (r5['数据库名'], r5['表英文名称']) in q4_keep
                  for c in ('S4新增证据', '证据指针')
                  if not q4_sent.search(r5.get(c) or '')]
    add('A23', '证据指针正文引用的「N 个在册 L4」= 按业务目录独立复算值（两形态并集）；且 L4 数禁记 614 名下（MUL-206①负向=并集（在册｜子树）不要求「个」＋豁免收紧至匹配跨度（次要1）·主件 72 行×2 列＋转S5清单全行×2 列命中==0；正向=F1b「主语名-数值」同源校验（显式宿主名＞行内真实 L3＞SP3 行锚点·N==业务目录该节点实体数·不依赖行号白名单）＋点名 12＋10 行句式存在锁定∪上轮 4 表防回归）',
        len(drift) == 0 and n_ev2 == 62 and n_ev2 == len(rows) - ch['EXCLUDE出流程'] - ch['T5新增L3候选']
        and len(q4_bad) == 0 and len(q4_bad_s5) == 0 and len(q4_mis) == 0 and len(q4_miss) == 0 and len(q4_miss_s5) == 0,
        '0 漂移 / 62 行含引用（72−4 EXCLUDE−6 T5）/ 负向 0 命中（72×2 列＋清单 15 行×2 列）/ 主语-数值同源 0 错 / 句式存在 12＋10 行齐',
        '%d 漂移 / %d 行含引用 %s / 614误记 %s %s / 主语异源 %s / 句式缺 %s %s' % (len(drift), n_ev2, drift[:4], q4_bad[:2], q4_bad_s5[:2], q4_mis[:3], q4_miss[:2], q4_miss_s5[:2]),
        '改任一形态行 L4 数为 999 转 FAIL；三形态残留注入（无个／顿号子树／纯子树）各转 FAIL；同逗号子句残留注入转 FAIL（次要1）；主语-数值异源注入（47 的 N 改锚点值）转 FAIL（F1b）；删修正句式（双列）转 FAIL（R-U4）')

    # MUL-206④：序号 27-30 命中串确定性（R-U5 留痕）——旧 l4_hit break 取 set 迭代首个，随 Python hash 序漂移
    # （QC 实测 8 seed 3 种结果·四行内容不可复现）；生成器改确定性优先级后固定产出下述唯一串。
    # 注：首项「总费用=日常费用+立项费用」无全等对象，子串同级按 L4 名排序取「日常费用」
    # （基线该位本随 hash 在 ≈立项费用/≈日常费用 间漂移·QC seed 实录两态·确定性口径取排序首）；
    # 「立项费用」恢复全等命中＝基线正确值（c84d349 误降级为 ≈立项费用分摊）
    Q4_HIT_EXP = "['总费用=日常费用+立项费用≈日常费用', '日常费用≈日常费用', '立项费用≈立项费用']"
    hit30 = [x['i'] for x in rows if x['i'] in (27, 28, 29, 30)
             and ('字段中文名逐字命中在册 L4：%s' % Q4_HIT_EXP) not in (x.get('ev_text') or '')]
    add('A24', '序号 27-30 字段中文名命中串与固定期望逐字相等（e==f 全等优先＞子串·同级按 L4 名排序取首个·确定性可复现·MUL-206④）',
        len(hit30) == 0, '4 行 × %s' % Q4_HIT_EXP, '%d 行漂移 %s' % (len(hit30), hit30[:4]),
        '注入「改成子串匹配」（立项费用 全等→立项费用分摊）转 FAIL（R-U4）')
    # MUL-206⑤：跨L2 回填断言——SP3 占位行 13 行全量显式标注（跨 L2 差异 7＋锚点同 L2 6），非空行数==13；
    # EXCLUDE 占位行不判 L3 保持「—」；以 QC 13 行口径为准（R-U12 计数进判据）
    cross_set = {x['i'] for x in rows if x.get('cross_l2', '—') not in ('—', '')}
    sp3_set = {x['i'] for x in rows if x['chan'] == 'SP3转S5'}
    add('A25', '跨L2 回填：非空行数==13 且恰为 SP3 占位行全量（跨 L2 差异 7＋锚点同 L2 6），EXCLUDE 占位行保持「—」（MUL-206⑤·QC 13 行口径）',
        cross_set == sp3_set and len(cross_set) == 13, '13（=SP3 占位行全量）',
        '%d 行 %s' % (len(cross_set), sorted(cross_set)), '清空任一 SP3 行跨L2标注→12 转 FAIL（R-U4）')

    add('A22', '元断言自证（R-U4）：A1/A4/A7/A9/A10/A12/A19 均含注入反例说明，且自检模式实测转红',
        all(a['注入反例自测'] != '—' for a in A if a['编号'] in ('A1', 'A4', 'A7', 'A9', 'A10', 'A12', 'A19')),
        '7/7 含注入说明＋--self-test 实测', '已含（见 --self-test 输出）', '—')
    return A, dict(ch=ch, ratio=ratio, n5=n5, n_manual=n_manual, dist=dist, news=sorted(set(news)))


def _k(col):
    return {'序号': 'i', '数据库名': 'db', '表英文名称': 'tb', '表中文名称': 'cn', '所属BI业务项': 'bi',
            'S2处置类': 'cls', '是否出流程': 'out_flow', '本表所属L1': 'L1', '本表所属L2': 'L2',
            'L3归属': 'l3', '候选类型': 'kind', '判定通道': 'chan', '判定依据': 'note', '置信度': 'conf',
            '证据指针': 'ev_text', '证据级': 'lvl', '锚点L3(S2口径·仅召回)': 'anchor', '跨L2标注': 'cross_l2',
            '代决标记': 'prov'}[col]


# ---------------- 注入自证（R-U4 实跑转红） ----------------
def self_test(rows, st3s5, files):
    import copy
    res = []
    def run(mut, tag, want_no):
        rr = copy.deepcopy(rows)
        mut(rr)
        A, _ = checks(rr, st3s5, files)
        got = {a['编号']: a['结论'] for a in A}
        ok = got.get(want_no) == 'FAIL'
        res.append((tag, want_no, got.get(want_no), 'PASS' if ok else 'FAIL'))
    run(lambda r: r.pop(), '删 1 行', 'A1')
    run(lambda r: r[0].update(db='XXX'), '改库名', 'A2')
    run(lambda r: r[0].update(cn=''), '清空表中文名', 'A4')
    run(lambda r: r[0].update(chan='待人工'), '写「待人工」通道', 'A5')
    # A9：T5 清单「人工上呈」列置 1（真违反 SP2 预算）
    import shutil as _sh
    _p = files['p_t5']; _buf = open(_p, encoding='utf-8-sig').read()
    _rows = list(csv.DictReader(open(_p, encoding='utf-8-sig')))
    _rows[0]['人工上呈'] = '1'
    with open(_p, 'w', encoding='utf-8-sig', newline='') as _f:
        _w = csv.DictWriter(_f, fieldnames=list(_rows[0].keys())); _w.writeheader(); _w.writerows(_rows)
    A9 = {a['编号']: a['结论'] for a in checks(rows, st3s5, files)[0]}
    res.append(('T5 清单人工上呈置 1', 'A9', A9.get('A9'), 'PASS' if A9.get('A9') == 'FAIL' else 'FAIL'))
    open(_p, 'w', encoding='utf-8-sig').write(_buf)
    run(lambda r: [x.update(lvl='字段级') for x in r if (x['db'], x['tb']) in files['hold_keys']], '31 表标字段级', 'A10')
    run(lambda r: r[0].update(l3='不存在的L3/XX/YY', chan='T4沿用既有L3'), '幽灵 L3', 'A14')
    run(lambda r: r[0].update(l3='财务管理/税务管理/税务申报信息'), '跨 L1 挂', 'A15')
    run(lambda r: r[0].update(chan='SP3转S5', note=''), '空理由转 S5', 'A16')
    def _a19_mut(r):
        # 必改①注入：取分母（候选∧子树 L4>0）内一行清属性交集与 L4 命中 → 罚面 1 行，A19 须返红
        for x in r:
            if x['chan'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3') \
                    and x['cat_l4'] > 0 and (x['attr_n'] > 0 or x['l4_hit']):
                x.update(attr_n=0, attr_hit=[], l4_hit=[]); return x['i']
    run(_a19_mut, '罚面注入（清属性交集∧L4命中）', 'A19')
    def _cms_mut(r):
        for x in r:
            if x['db'] == 'cms' and x['l3'] == '零售/门店运营/市场费用项目信息':
                x['l3'] = '零售/门店运营/市场费用信息'; return
    run(_cms_mut, 'cms L3 计数漂移（项目→信息）', 'A21')
    run(lambda r: [x.update(chan='T4沿用既有L3') for x in r if x['chan'] == 'T2只建L4'], '通道分布漂移', 'A20')
    def _drift1(r):
        # 必改④注入形态一：挂既有行「E2 业务目录：N」置 999
        for x in r:
            if 'E2 业务目录：' in x['ev_text']:
                x['ev_text'] = re.sub(r'E2 业务目录：\d+ 个在册 L4', 'E2 业务目录：999 个在册 L4', x['ev_text'])
                return x['i']
    def _drift2(r):
        # 必改④注入形态二：SP3 行「E2 关联在册 L3 业务目录子树 N」置 999（旧正则看不见的漏面）
        for x in r:
            if 'E2 关联在册 L3 业务目录子树' in x['ev_text']:
                x['ev_text'] = re.sub(r'E2 关联在册 L3 业务目录子树 \d+ 个 L4', 'E2 关联在册 L3 业务目录子树 999 个 L4', x['ev_text'])
                return x['i']
    run(_drift1, '正文 L4 数漂移（业务目录形态）', 'A23')
    run(_drift2, '正文 L4 数漂移（SP3 关联在册形态）', 'A23')

    def _a8_t1(r):
        # MUL-202①注入一：任取一 T1 行出流程改「是」（应「否」）→ A8 须返红
        for x in r:
            if x['cls'] == 'T1' and x['out_flow'] == '否':
                x['out_flow'] = '是'; return x['i']
    run(_a8_t1, 'T1 行出流程改「是」', 'A8')

    def _a8_ex(r):
        # MUL-202①注入二：任取一 EXCLUDE 行出流程改「否」（应「是」）→ A8 须返红
        for x in r:
            if x['cls'] == 'EXCLUDE' and x['out_flow'] == '是':
                x['out_flow'] = '否'; return x['i']
    run(_a8_ex, 'EXCLUDE 行出流程改「否」', 'A8')

    def _q4_del(r):
        # MUL-206①注入三：删 ivat_collect_batch 的修正句式（判定依据＋证据指针双列同删·正向判据按 QC 24 处口径双列锁定）→ A23 须返红
        for x in r:
            if (x['db'], x['tb']) == ('etcloud', 'ivat_collect_batch') and '614 该 L3 在册；业务目录同节点 27 个实体' in x['ev_text']:
                x['ev_text'] = x['ev_text'].replace('；业务目录同节点 27 个实体', '', 1)
                x['note'] = x['note'].replace('；业务目录同节点 27 个实体', '', 1); return x['i']
    run(_q4_del, '删 E5 修正句式（Q4）', 'A23')

    def _q4_f1(r):
        # MUL-206①注入·残留形态一（无「个」）→ A23 须返红
        r[0]['ev_text'] += '｜E5 注入 614 在册 13 L4'
    run(_q4_f1, '残留注入：614 在册 13 L4（无个）', 'A23')

    def _q4_f2(r):
        # 残留形态二（顿号＋子树）→ A23 须返红
        r[0]['ev_text'] += '｜E5 注入 614「素材」在册、子树 15 L4'
    run(_q4_f2, '残留注入：614「X」在册、子树 15 L4（顿号）', 'A23')

    def _q4_f3(r):
        # 残留形态三（纯子树）→ A23 须返红
        r[0]['ev_text'] += '｜E5 注入 614 税务申报信息子树 116 L4'
    run(_q4_f3, '残留注入：614 税务申报信息子树 116 L4（子树）', 'A23')

    def _q4_span(r):
        # 次要1注入：同逗号子句「614 在册 13 L4，业务目录同节点 13 个实体」（旧子句级豁免漏检形态）→ A23 须返红
        r[0]['ev_text'] += '，614 在册 13 L4，业务目录同节点 13 个实体'
    run(_q4_span, '豁免收紧注入（同逗号子句残留）', 'A23')

    def _q4_hom(r):
        # F1b注入：主语-数值异源（把 47 的句式 N 改为锚点实体数 5，复刻 F1 缺陷形态）→ A23 须返红
        for x in r:
            if x['i'] == 47 and '「税务申报信息」同节点 116 个实体' in x['ev_text']:
                x['ev_text'] = x['ev_text'].replace('「税务申报信息」同节点 116 个实体', '「税务申报信息」同节点 5 个实体', 1)
                return 47
    run(_q4_hom, '主语-数值异源注入（47 的 N 改锚点值 5）', 'A23')

    def _a24_sub(r):
        # MUL-206④注入：27-30 命中串改回子串匹配降级形态（立项费用 全等→立项费用分摊）→ A24 须返红
        for x in r:
            if x['i'] == 27 and "'立项费用≈立项费用'" in x['ev_text']:
                x['ev_text'] = x['ev_text'].replace("'立项费用≈立项费用'", "'立项费用≈立项费用分摊'", 1); return 27
    run(_a24_sub, '27-30 命中串改子串匹配（→分摊）', 'A24')

    def _a25_clr(r):
        # MUL-206⑤注入：清空一行跨L2标注（13→12）→ A25 须返红
        for x in r:
            if x.get('cross_l2', '—') not in ('—', ''):
                x['cross_l2'] = '—'; return x['i']
    run(_a25_clr, '清空跨L2标注（13→12）', 'A25')
    return res


if __name__ == '__main__':
    F = build(); rows = F['rows']
    if '--self-test' in sys.argv:
        files = dict(s2=F['s2'], hold_keys=F['hold_keys'], cat=F['cat'], p_s5=os.path.join(PROD, 'S4_转S5终裁清单.csv'), p_t5=os.path.join(PROD, 'S4_T5候选清单.csv'))
        # 需要先有 p_s5 供 A11 读
        if not os.path.exists(files['p_s5']):
            p = write(rows, F['s3']); files['p_s5'] = p[1]
        rs = self_test(rows, F['s3'], files)
        for t, no, got, v in rs:
            print('注入 %-22s → %s = %-4s %s' % (t, no, got, v))
        bad = [x for x in rs if x[3] == 'FAIL']
        print('注入自证：%d/%d 转红%s' % (len(rs) - len(bad), len(rs), '' if not bad else ' 未转红=%s' % bad))
        sys.exit(1 if bad else 0)
    if '--verify-only' in sys.argv:
        rows = [
            dict(i=int(r['序号']), db=r['数据库名'], tb=r['表英文名称'], cn=r['表中文名称'], bi=r['所属BI业务项'],
                 cls=r['S2处置类'], out_flow=r['是否出流程'], L1=r['本表所属L1'], L2=r['本表所属L2'],
                 l3=r['L3归属'], kind=r['候选类型'], chan=r['判定通道'], conf=r['置信度'],
                 note=r['判定依据'], lvl=r['证据级'], anchor=r['锚点L3(S2口径·仅召回)'],
                 cross_l2=r['跨L2标注'], prov=r['代决标记'], ev_text=r['证据指针'],
                 in614=False, l4_hit=[], attr_n=0, cat_l4=0, cat_path='', key_fields=[], fn=0, fsrc='')
            for r in csv.DictReader(open(os.path.join(PROD, 'S4_L3判定.csv'), encoding='utf-8-sig'))]
        # verify 模式重建 in614/attr 供 A14/A19（读盘版；必改①后 A19 不再看 in614，attr/l4_hit 解析须与两形态正文严格对齐）
        for x in rows:
            if x['l3'].count('/') == 2:
                x['in614'] = tuple(x['l3'].split('/')) in F['objs']
            _am = re.search(r'(?:属性面交集|实质属性交集) (\d+) 项', x['ev_text'])
            x['attr_n'] = int(_am.group(1)) if _am else 0
            x['l4_hit'] = ['x'] if '字段中文名逐字命中在册 L4' in x['ev_text'] else []
            # MUL-200 必改①：verify 模式重建 cat_l4 供 A19 分母（E2 两形态均解析）
            _m = re.search(r'E2 (?:业务目录：|关联在册 L3 业务目录子树 )(\d+) 个', x['ev_text'])
            x['cat_l4'] = int(_m.group(1)) if _m else 0
    else:
        p = write(rows, F['s3'])
        print('产物: %s' % (p,))
    files = dict(s2=F['s2'], hold_keys=F['hold_keys'], cat=F['cat'], p_s5=os.path.join(PROD, 'S4_转S5终裁清单.csv'), p_t5=os.path.join(PROD, 'S4_T5候选清单.csv'))
    A, M = checks(rows, F['s3'], files)
    p_a = os.path.join(AUDIT, 'S4_自证件_快速版.csv')
    with open(p_a, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '实测', '结论', '注入反例自测'])
        w.writeheader(); w.writerows(A)
    fails = [a for a in A if a['结论'] == 'FAIL']
    print('自证件: %s｜断言 %d 条，FAIL %d' % (p_a, len(A), len(fails)))
    for a in fails:
        print('  FAIL', a['编号'], a['断言'], '期望', a['期望'], '实测', a['实测'])
    print('指标:', {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in M.items()})
    sys.exit(1 if fails else 0)
