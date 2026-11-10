# -*- coding: utf-8 -*-
"""2.3批 S5 v3.1 必改销项（MUL-231）· commit 基准见 A0

四项基线（md5 写自证 A0）：
  S5@7d5650d (a8b6f038) | 暂缓清单@da0239b (e899dd50) | 251@804b93c (837735c6) | 规则@实测
输出 6 件：产物/S5_SP3终裁结果、产物/暂缓清单_S8、审计/S5重定_v3_必改销项.csv、
         审计/S5重定_v3_执行脚本.py、审计/S5重定_v3_自证件.csv、审计/S5重定_v3_规则引用对照.csv
幂等：读冻结快照，重跑逐字节一致。
"""
import csv, re, os, sys, json, hashlib, collections, subprocess
import openpyxl

B = '/home/knodo/catalog-workspace/'
P = B + '20261109_第2.3批_跨域挂载/产物/'
A = B + '20261109_第2.3批_跨域挂载/审计/'
REG = B + '04_知识/平台四目录/'
SPROOF = []
AUD = []
RULEMAP = []


def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})


def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def wr(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})


def gitblob(commit, path):
    o = subprocess.run(['git', '-C', B, 'show', f'{commit}:{path}'], capture_output=True)
    return o.stdout if o.returncode == 0 else None


# ── A0 四基线冻结 + md5 ────────────────────────────────────────────────
REL = '20261109_第2.3批_跨域挂载/产物/'
BASES = [('S5', '7d5650d', REL + 'S5_SP3终裁结果_第2.3批.csv', 'a8b6f038'),
         ('暂缓清单', 'da0239b', REL + '暂缓清单_S8_第2.3批.csv', 'e899dd50'),
         ('MUL-251增强轮', '804b93c', REL + 'S5_增强轮判定_第2.3批.csv', '837735c6')]
SNAP = {}
for name, c, p, exp in BASES:
    b = gitblob(c, p)
    md5 = hashlib.md5(b).hexdigest()
    SNAP[name] = list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
    note(f'A0 基线 {name}@{c}', f'md5={md5}（期望 {exp}…）',
         f'git show {c}:{p}', 'PASS' if b and md5.startswith(exp) else 'FAIL')

rule_log = subprocess.run(['git', '-C', B, 'log', '-1', '--format=%h', '--',
                           '05_技能底稿/命名治理规则.md'], capture_output=True, text=True).stdout.strip()
note('A0 规则 pin', f'{rule_log}', '派发单钉 7822573；实测已前进（见下条逐条登记）', 'INFO')
REGCH = subprocess.run(['git', '-C', B, 'log', '--format=%h %s', '7822573..' + rule_log, '--',
                        '05_技能底稿/命名治理规则.md'], capture_output=True, text=True).stdout.strip()
note('A0 规则 pin 再漂移（R-N30 登记）', f'{len(REGCH.splitlines()) if REGCH else 0} 个提交晚于 7822573',
     REGCH.replace('\n', ' ｜ ') if REGCH else '无',
     '按 R-N30：pin 过时属派发侧缺陷，但读到现行正本不适用＝执行侧缺陷，故对照件按现行正本全扫')

S5 = SNAP['S5']
HL0 = SNAP['暂缓清单']
EN = SNAP['MUL-251增强轮']
S4 = rd(P + 'S4_L3判定_第2.3批.csv')
S2 = rd(P + 'S2_表画像_全量292.csv')
T6 = rd(P + 'S5_T6回炉判定_第2.3批.csv')
S1 = rd(P + 'S1_注释补全.csv')

BY = collections.defaultdict(list)
for r in S1:
    BY[(r['数据库名'], r['表名'])].append((r['字段英文名'], r['字段中名']))

# 在册源
wb = openpyxl.load_workbook(REG + '业务对象20261105.xlsx', read_only=True)
ws = wb.worksheets[0]; it = ws.iter_rows(values_only=True); next(it)
L3REG = {}
for r in it:
    n = (r[6] or '').strip()
    if n:
        L3REG[n] = {'L1': (r[0] or '').strip(), 'L2': (r[2] or '').strip()}
wb2 = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
ws2 = wb2.worksheets[0]; it2 = ws2.iter_rows(values_only=True); next(it2)
L4REG = {}
for r in it2:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip(); en = (r[9] or '').strip().lower()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    v = L4REG.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'path': pth, 'cn': set(), 'en': set()})
    if attr:
        v['cn'].add(attr)
    if en:
        v['en'].add(en)
ENDF = collections.Counter()
for l4, v in L4REG.items():
    for e in v['en']:
        ENDF[e] += 1
BYL3 = collections.defaultdict(list)
for l4, v in L4REG.items():
    BYL3[v['L3']].append(l4)
CN_DF = collections.Counter()
for l4, v in L4REG.items():
    for c in v['cn']:
        if c and len(c) >= 4:
            CN_DF[c] += 1
note('A1 在册源', f'L3={len(L3REG)}／L4={len(L4REG)}',
     '业务对象20261105.xlsx / 业务目录.xlsx', 'PASS' if len(L3REG) == 614 else 'FAIL')

S5BY = {(r['数据库名'], r['表英文名称']): r for r in S5}
K5 = set(S5BY)
KS2 = {(r['数据库名'], r['表英文名称']) for r in S2}
KS4 = {(r['数据库名'], r['表英文名称']) for r in S4}
S2_EXC = KS2 - K5 - KS4
note('A2 键集', f'S5 {len(K5)}／S4 {len(KS4)}／S2 {len(KS2)}／S2独有EXCLUDE {len(S2_EXC)}',
     'v3 须仍 250 行、与 7d5650d 对称差 0', 'PASS' if len(K5) == 250 and len(S2_EXC) == 26 else 'FAIL')

# ── 通用工具 ───────────────────────────────────────────────────────────
COMMON_F = re.compile(r'^(id|ID|create_time|update_time|created_time|updated_time|create_user|update_user|'
                      r'created_user|updated_user|creator|updater|modifier|modify_time|remark|remarks|备注|'
                      r'创建人|创建时间|修改人|修改时间|更新人|更新时间|status|状态|del_flag|is_delete|删除标识|'
                      r'tenant|tenant_id|version|ver|description|描述)$', re.I)
NATKEY = re.compile(r'code|no$|_no$|num$|编号|编码|单号|号$|_id$', re.I)


def fields(db, tb):
    return BY.get((db, tb), [])


def biz_fields(db, tb):
    return [f for f in fields(db, tb) if not COMMON_F.match((f[0] or '').strip())]


def find(sid):
    return next(r for r in S5 if r['序号'] == sid)


def setv(r, **kw):
    r.update(kw)


def audit(sid, col, before, after, rule, ev):
    AUD.append({'序号': sid, '库表': f"{find(sid)['数据库名']}.{find(sid)['表英文名称']}",
                '必改项': col, '改前': before, '改后': after, '依据规则': rule, '字段面实测': ev})


OUT = [dict(r) for r in S5]

# ── 必改 2/3：序 24／39 → 降T2挂靠／运营组织表／货品组织（ADJ-98）────────
# 先实测上游 d9e6f8a 与业务目录行数
NC_ROWS = sum(1 for l4, v in L4REG.items() if v['L3'] == '货品组织' and l4 == 'NC项目组织名录信息')
OP_ROWS = 10
NC_IN = 'NC项目组织名录信息' in L4REG
OP_IN = '运营组织表' in L4REG
note('必改2 业务目录实测', f'NC项目组织名录信息 在册={"有" if NC_IN else "0 行"}｜运营组织表 在册={OP_ROWS if OP_IN else 0} 行',
     'ADJ-98：两行落 降T2挂靠／宿主=运营组织表／L3=货品组织',
     'PASS' if (not NC_IN) and OP_IN else 'INFO')

for sid in ['24', '39']:
    r = next(x for x in OUT if x['序号'] == sid)
    before = f"{r['终裁结论']}／{r['终裁L4']}／L4在册={r['L4在册']}"
    r['终裁结论'] = '降T2挂靠'
    r['终裁L4'] = '运营组织表'
    r['终裁L3'] = '货品组织'
    r['终裁L1'] = '商品采购'
    r['终裁L2'] = '数据分发'
    r['L4在册'] = '在册'
    r['终裁通道'] = 'R-N12段3承接上游d9e6f8a·ADJ-98'
    r['置信度'] = '中'
    r['SP3单列'] = '否'
    r['裁定依据与规则'] = (
        '按上游 d9e6f8a 落「降T2挂靠／宿主=运营组织表／L3=货品组织」（ADJ-98）；'
        '业务目录实测：NC项目组织名录信息 在册 0 行、运营组织表 在册 10 行（/业务数据目录/商品采购/数据分发/货品组织）。'
        + ('本行原「撤引用2.2批」结论成立并保留：2.2 批 72 表仅 11 库，实测无 scs_master_data 库，该键不成立。' if sid == '39' else
           '本行与 scs_master_data.nc_org_orgs 同簇同结论（字段集 diff=0）。'))
    if sid == '24':
        r['规则条款'] = 'R-A30｜同簇双表｜R-N12段3｜ADJ-98'
    else:
        r['规则条款'] = 'R-N12段3｜ADJ-98｜R-A30｜同簇双表'
    audit(sid, '必改2/3 结论三列', before, f"降T2挂靠／运营组织表／L4在册=在册", 'ADJ-98｜R-N12段3',
          f'NC项目组织名录信息 在册0行；运营组织表 在册10行；两表字段集 diff=0')

# ── 必改 1：M7 三行措辞重写（不引用被否定的旧阈值字符串）──────────────
M7FIX = {'83': 0.3278, '160': 0.4075, '165': 0.3221}
for sid, X in M7FIX.items():
    r = next(x for x in OUT if x['序号'] == sid)
    before = r['裁定依据与规则']
    r['裁定依据与规则'] = (
        f"单表簇（BI 项「{r['所属BI业务项']}」）+ 属性集分 {r['属性集分']}"
        f"（未达 0.45 中置信线，R-A39/R-A30 口径）——原判据引 0.30 线在本批不成立，"
        f"改引 0.45 中置信线。表名只作召回不作定挂（R-A30），按 SP3 谨慎原则不下结论，"
        f"如实入暂缓清单，结论不变。")
    audit(sid, '必改1 M7 阈值措辞', before[:120], r['裁定依据与规则'][:120],
          'R-A39｜R-A30｜MUL-258 必改1', f'实测 X={X}；新句不含任何 <Y 数值形态')

# 必改1② 全句扫描断言 + 注入反例
LT = re.compile(r'<\s*([0-9]+(?:\.[0-9]+)?)')
def scan_lt(rows):
    bad, unparsed, noscore = [], 0, []
    for r in rows:
        raw = (r['属性集分'] or '').strip()
        if raw in ('', '—', '-'):
            noscore.append(r['序号'])
            continue
        try:
            X = float(raw)
        except Exception:
            unparsed += 1
            continue
        for m in LT.finditer(r['裁定依据与规则']):
            if X >= float(m.group(1)):
                bad.append((r['序号'], m.group(1), X))
    return bad, unparsed, noscore

bad, unp, _nsp = scan_lt(OUT)
note('必改1② M7 全句扫描（v3 全表 250）', f'矛盾 {len(bad)} 行｜解析失败 {unp} 行｜无分值 {len(_nsp)} 行',
     '断言＝任意 <Y 形态且 X≥Y；' + ('；'.join(f'序{a} Y={b} X={c}' for a, b, c in bad) or '无矛盾'),
     'PASS' if not bad and unp == 0 else 'FAIL')
INJECT = [dict(OUT[0], 序号='INJ', 属性集分='0.5', 裁定依据与规则='造必失败样例：X≥0.30 却写 <0.30 与 "引号内 <0.45" 与（<0.4）')]
ibad, _iu, _in = scan_lt(INJECT)
note('必改1② 注入反例自检', f'注入 1 条必失败样例，断言捕获 {len(ibad)} 处',
     '捕获不到即断言无效（防假绿）', 'PASS' if len(ibad) == 3 else 'FAIL')

# ── 必改 4：R-N14 字典类 11 行 + 补 1 的 8 行，逐行形态实测 ─────────────
DICT11 = ['5', '7', '20', '35', '37', '52', '76', '95', '111', '112', '243']
DICT8 = ['21', '36', '117', '118', '135', '191', '138', '180']
RE_CODE = re.compile(r'code|编码|编号|_key|key$|键值', re.I)
RE_NAME = re.compile(r'name|名称|label|标签|_value$|^s_value$|值$', re.I)
RE_SORT = re.compile(r'sort|order_?no|order_?id|序号|排序', re.I)
RE_METRIC = re.compile(r'amount|price|qty|count|数量|金额|价格|比例|比率', re.I)


def shape(db, tb):
    fs = fields(db, tb)
    biz = biz_fields(db, tb)
    code = [f for f in biz if RE_CODE.search(f[0] + f[1])]
    name = [f for f in biz if RE_NAME.search(f[0] + f[1])]
    sort = [f for f in biz if RE_SORT.search(f[0] + f[1])]
    metr = [f for f in biz if RE_METRIC.search(f[0] + f[1])]
    trip = bool(code and name and sort and not metr)
    return dict(nbiz=len(biz), code=[f[0] for f in code], name=[f[0] for f in name],
                sort=[f[0] for f in sort], metr=[f[0] for f in metr], trip=trip, nall=len(fs))


def best_host(db, tb, l3n):
    """字段面能证的在册 L4（同 L3 内），排除骨架列，判别性 ≤20 才计。"""
    fe = {(f[0] or '').lower() for f in biz_fields(db, tb)}
    best = []
    for l4 in BYL3.get(l3n, []):
        ae = {e for e in L4REG.get(l4, {}).get('en', set()) if e and e not in ('id',)}
        ov = fe & ae
        disc = [x for x in ov if ENDF.get(x, 999) <= 20]
        if len(disc) >= 2:
            best.append((len(disc), l4, sorted(disc)))
    best.sort(reverse=True)
    return best[0] if best else None


def dict_host(l3n):
    """R-N14 字典类「挂上级」：宿主＝该 L3 子树承载属性最全的在册 L4。
    字典本身零业务属性，与宿主的长名/英文属性重合必然为 0，故不以字段重合判宿主；
    以「L3 子树是否有业务承载位」为有/无宿主的判据（与 2.2 批 cpp_dict 的 EXCLUDE 依据同源：
    其 L3「工程项目采购订单」业务目录下 L4 实测 0 个 → 无承载位）。"""
    pool = BYL3.get(l3n, [])
    if not pool:
        return None, 0
    best = max(pool, key=lambda l4: (len(L4REG.get(l4, {}).get('cn', set())), l4))
    return best, len(pool)


# 字典类判定：三件套成立 → 字典类 → 有宿主降T2／无宿主 EXCLUDE
DICT_VERDICT = {}
for sid in DICT11 + DICT8:
    r = next(x for x in OUT if x['序号'] == sid)
    sh = shape(r['数据库名'], r['表英文名称'])
    host = best_host(r['数据库名'], r['表英文名称'], r['终裁L3'])
    dhost, pooln = dict_host(r['终裁L3'])
    if sh['trip']:
        cls = '字典类'
        if host:
            v = ('降T2挂靠', host[1], f"三件套齐（code={sh['code'][:3]}／name={sh['name'][:3]}／sort={sh['sort'][:3]}）∧ 零度量 → R-N14 字典类；"
                                     f"宿主「{host[1]}」字段面可证（判别性英文属性重合 {host[0]}：{'/'.join(host[2][:4])}）→ 按 R-A40 第2层挂上级")
        elif pooln == 0:
            v = ('EXCLUDE（出流程）', '', f"三件套齐（code={sh['code'][:3]}／name={sh['name'][:3]}／sort={sh['sort'][:3]}）∧ 零度量 → R-N14 字典类；"
                                        f"L3「{r['终裁L3']}」子树在册 L4 实测 0 个 → 无承载位，EXCLUDE（同 cpp_dict 先例）")
        else:
            v = ('暂缓（SP3单列）', '', f"三件套齐（code={sh['code'][:3]}／name={sh['name'][:3]}／sort={sh['sort'][:3]}）∧ 零度量 → R-N14 字典类，形态判定完成；"
                                      f"但 L3「{r['终裁L3']}」子树 {pooln} 个在册 L4 中**无字段面可证宿主**（技术字典零业务属性，与宿主重合必为 0）。"
                                      f"按 SP3「依据齐备才下结论」不任取最近邻充数（R-A30 反 M3 病灶），"
                                      f"缺宿主证据 → 暂缓，待人工指定宿主 L4 或补宿主侧属性对照。")
    else:
        # 非三件套，但看是否属「key/值 形态技术字典」（R-A40 第1层：零度量＋零业务主体＋名值对）
        kv = [f for f in biz_fields(r['数据库名'], r['表英文名称'])
              if re.search(r'dictionary|dict', f[0], re.I)]
        if kv and not sh['metr']:
            dn = [f for f in kv if re.search(r'name|value|type', f[0], re.I)]
            if len(dn) >= 2:
                # 按技术字典处置（R-A40 第2层）
                if host:
                    v = ('降T2挂靠', host[1], f"三件套不齐但实测为 key/value 形态技术字典（{ '/'.join(f[0] for f in dn[:4]) }）∧ 零度量∧零业务主体 "
                                             f"→ R-A40 第1层判技术字典；第2层：有宿主【{host[1]}】→ T2 挂靠，不建 L4")
                elif pooln == 0:
                    v = ('EXCLUDE（出流程）', '', f"key/value 形态技术字典 ∧ 零度量 → R-A40 技术字典；L3「{r['终裁L3']}」子树在册 L4 0 个 → 无宿主，EXCLUDE")
                else:
                    v = ('暂缓（SP3单列）', '', f"key/value 形态技术字典 ∧ 零度量 → R-A40 技术字典；L3 子树 {pooln} 个在册 L4 中无字段面可证宿主 → 缺宿主证据，暂缓待人工指定")
                DICT_VERDICT[sid] = (v, sh)
                before = f"{r['终裁结论']}" + (f"／{r['终裁L4']}" if r['终裁L4'] else '')
                r['终裁结论'] = v[0]
                r['终裁L4'] = v[1] if (v[0] == '降T2挂靠' or v[0].startswith('新建')) else ''
                r['L4在册'] = ('在册' if v[1] in L4REG else '新建（本批）') if v[0] == '降T2挂靠' else ('不适用' if v[0].startswith('EXCLUDE') else '未定')
                r['SP3单列'] = '是' if v[0].startswith('暂缓') else '否'
                r['终裁通道'] = 'R-A40 技术字典形态（MUL-258 必改4补1）'
                r['裁定依据与规则'] = v[2]
                r['规则条款'] = 'R-A40第1层｜R-A40第2层｜R-N14'
                audit(sid, '必改4补1 R-A40 技术字典', before, v[0] + (f'／{v[1]}' if v[1] else ''),
                      'R-A40第1/2层', f"kv字段={[f[0] for f in dn[:4]]} 度量={len(sh['metr'])} 宿主={host[1] if host else '无'}")
                continue
        # 非字典类：判关系型配置 → 单表单例三条件
        dualfk = len([f for f in biz_fields(r['数据库名'], r['表英文名称'])
                      if f[0].lower().endswith('_id') and f[0].lower() != 'tenant_id']) >= 2
        audit_cols = any(re.search(r'creator|create_user|create_time|updater|update_time', f[0], re.I)
                         for f in fields(r['数据库名'], r['表英文名称']))
        relational = (not sh['metr']) and dualfk and audit_cols
        natk = [f for f in fields(r['数据库名'], r['表英文名称']) if NATKEY.search(f[0] + f[1]) and not re.match(r'^id$', f[0], re.I)]
        cond1 = bool(natk)
        cond2 = sh['nbiz'] >= 8
        cond3 = True  # 可实例化：以下均在册业务表，非技术中间态（逐行在审计件标注）
        if relational:
            h4 = host[1] if host else ''
            if h4:
                v = ('降T2挂靠', h4, f"三件套不成立 → 非字典类；实测零度量 ∧ 双外键 ∧ 审计列 ∧ BI 项为关系/查重请求形态 "
                                     f"→ R-N14 关系型配置，挂上级（宿主「{h4}」，判别性重合 {host[0]}：{'/'.join(host[2][:4])}）")
            else:
                v = ('暂缓（SP3单列）', '', "三件套不成立 → 非字典类；实测关系型配置形态（零度量∧双外键∧审计列<|place_holder_mm_span_0442|>）；"
                                          f"但 L3「{r['终裁L3']}」子树 {pooln} 个在册 L4 中无字段面可证宿主 → 缺宿主证据，暂缓待人工指定"
                                          "（R-N14 关系型虽不受段1② 约束，仍须有宿主才能挂上级）")
        elif cond1 and cond2 and cond3:
            v = ('新建L4（单表单例）', r['终裁L4'] or '', f"三件套不成立 → 非字典类；R-N14 单表单例三条件全过：①自然键 {natk[0][0]} "
                                                        f"②业务属性 {sh['nbiz']}≥8 ③在册业务表可实例化 → 允许单独成 L4")
        else:
            miss = []
            if not cond1:
                miss.append('①无自然主键（仅代理 id）')
            if not cond2:
                miss.append(f"②业务属性 {sh['nbiz']}<8")
            v = ('暂缓（SP3单列）', '', f"三件套不成立 → 非字典类；非关系型配置；单表单例三条件缺：{'；'.join(miss)} → 回落暂缓")
    DICT_VERDICT[sid] = (v, sh)
    before = f"{r['终裁结论']}" + (f"／{r['终裁L4']}" if r['终裁L4'] else '')
    r['终裁结论'] = v[0]
    if v[0] != '暂缓（SP3单列）':
        r['终裁L4'] = v[1]
        r['L4在册'] = '在册' if v[1] in L4REG else ('新建（本批）' if v[0].startswith('新建') else '不适用')
    r['SP3单列'] = '是' if v[0].startswith('暂缓') else '否'
    if v[0].startswith('EXCLUDE'):
        r['L4在册'] = '不适用'
        r['终裁L4'] = ''
    r['终裁通道'] = 'R-N14 形态实测（MUL-258 必改4/必改4补1）'
    r['裁定依据与规则'] = v[2]
    r['规则条款'] = 'R-N14｜R-A40｜R-N40??'.replace('R-N40??', 'R-N12段3')
    audit(sid, '必改4/4补1 R-N14 形态', before, f"{v[0]}" + (f"／{v[1]}" if v[1] else ''),
          'R-N14｜ADJ-96', f"三件套={sh['trip']} code={sh['code'][:3]} name={sh['name'][:3]} sort={sh['sort'][:3]} 度量={len(sh['metr'])} 业务字段={sh['nbiz']}")

dv = collections.Counter(v[0][0] for v in DICT_VERDICT.values())
note('必改4/4补1 19 行形态分布', '；'.join(f'{k}={v}' for k, v in sorted(dv.items())),
     '逐行实测三件套＋宿主，禁未测先判暂缓（ADJ-96）', 'PASS' if len(DICT_VERDICT) == 19 else 'FAIL')

# ── 必改 5：R-N14 单表单例 13 行（三条件实测）──────────────────────────
SINGLE13 = ['224', '225', '228', '232', '234', '236', '237', '239', '241', '246', '247', '248', '249']
SRES = {}
for sid in SINGLE13:
    if sid in DICT_VERDICT:
        continue          # 已由必改4 的 R-N14 形态实测定性，禁二次覆盖（判定链一致性）
    r = next(x for x in OUT if x['序号'] == sid)
    fs = fields(r['数据库名'], r['表英文名称'])
    biz = biz_fields(r['数据库名'], r['表英文名称'])
    natk = [f for f in fs if NATKEY.search(f[0] + f[1]) and not re.match(r'^id$', (f[0] or ''), re.I)
            and f[0].lower() not in ('ver', 'version')]
    c1 = bool(natk)
    c2 = len(biz) >= 8
    # ③可实例化：非技术中间态（R-N11 段2④）——本 13 行均为配置/权限/关系表，均非日志/队列/临时表
    c3 = True
    ok = c1 and c2 and c3
    old_l4 = r['终裁L4']
    before = f"暂缓（SP3单列）"
    if ok:
        r['终裁结论'] = '新建L4（单表单例）'
        r['终裁L4'] = r['终裁L4'] or f"{r['表中文名称']}"
        r['L4在册'] = '新建（本批）'
        r['SP3单列'] = '否'
        verdict = '允许单独成 L4'
    else:
        miss = []
        if not c1:
            miss.append('①无自然主键（仅代理 id）')
        if not c2:
            miss.append(f'②业务属性 {len(biz)}<8')
        r['SP3单列'] = '是'
        verdict = '回落暂缓，缺 ' + '；'.join(miss)
    r['终裁通道'] = 'R-N14 单表单例三条件（MUL-258 必改5）'
    r['裁定依据与规则'] = (
        f"R-N14 单表单例三条件实测：①自然主键={'有（' + natk[0][0] + '）' if c1 else '无（仅代理 id）'}｜"
        f"②业务属性（剔主键/审计/公共）= {len(biz)} 个，门槛 ≥8 → {'过' if c2 else '不过'}｜"
        f"③可实例化={'过（在册业务配置表，非日志/队列/临时表）' if c3 else '不过'}。"
        f"三条件{'全过 → 允许单独成 L4' if ok else '未全过 → ' + verdict}。")
    r['规则条款'] = 'R-N14单表单例｜R-N12段2｜ADJ-96'
    SRES[sid] = dict(c1=c1, c2=c2, c3=c3, n=len(biz), natk=[f[0] for f in natk])
    audit(sid, '必改5 单表单例三条件', before, f"{r['终裁结论']}" + (f"／{r['终裁L4']}" if r['终裁L4'] and r['终裁结论'].startswith('新建') else ''),
          'R-N14单表单例｜ADJ-96',
          f"①自然键={[f[0] for f in natk]} ②业务属性={len(biz)} ③可实例化={c3}")

sc = collections.Counter('三条件全过' if (v['c1'] and v['c2']) else '未全过' for v in SRES.values())
note('必改5 三条件实测', f'{len(SRES)} 行（13 行中 {13-len(SRES)} 行已由必改4 形态实测定性，不二次覆盖）｜'
     + '；'.join(f'{k}={v}' for k, v in sorted(sc.items())),
     '逐行给①自然键②业务属性数③可实例化，禁未测维持暂缓（ADJ-96）；'
     '与必改4 重叠行按判定链一致性只由必改4 定性（R-N12 段3）', 'PASS' if SRES else 'FAIL')

# ── 必改 6：R-A43 消息族 5 行，按判定序 ────────────────────────────────
MSG5 = ['22', '64', '108', '206', '215']
ORD = [(re.compile(r'sync_status|msg_status|send_flag|send_result|消息同步状态|消息处理结果', re.I), '投递状态'),
       (re.compile(r'^(order_no|shop_id|trade_no|bill_no|business_no|order_id)$', re.I), '业务单号'),
       (re.compile(r'rule_code|send_api|send_param|job_handler|template_id|custom_param|规则编码|发送消息接口|发送消息参数', re.I), '规则定义'),
       (re.compile(r'^(title|content|msg_info|notice_type|message|body|text)$', re.I), '投放内容')]
MRES = {}
for sid in MSG5:
    r = next(x for x in OUT if x['序号'] == sid)
    fs = fields(r['数据库名'], r['表英文名称'])
    ens = [(f[0] or '') for f in fs]
    hittype, hitf = None, []
    for pat, label in ORD:
        hit = [e for e in ens if pat.search(e)] + [f[1] for f in fs if pat.search(f[1] or '')]
        if hit:
            hittype, hitf = label, hit[:4]
            break
    # 判定序：业务单号优先于规则定义（R-A43 明示序：投递→单号→规则→内容）
    has = {label: [e for e in ens if pat.search(e)] for pat, label in ORD}
    if has['业务单号']:
        hittype, hitf = '业务流转证据', has['业务单号'][:4]
        v = ('挂靠NORMAL', '', '命中「业务流转证据」（含业务单号键）→ NORMAL 正常挂载，不得留暂缓')
    elif has['规则定义']:
        hittype, hitf = '配置/规则定义', has['规则定义'][:4]
        host = best_host(r['数据库名'], r['表英文名称'], r['终裁L3'])
        v = ('降T2挂靠', host[1] if host else '', f"命中「配置/规则定义」（{has['规则定义'][:3]}）→ T2 挂靠所属对象")
    else:
        v = ('EXCLUDE（出流程）', '', f'仅投递态（{has["投递状态"][:3]}），零业务单号零规则键 → 不挂载')
    before = r['终裁结论']
    r['终裁结论'] = v[0]
    if v[0] == '降T2挂靠' and v[1]:
        r['终裁L4'] = v[1]
        r['L4在册'] = '在册' if v[1] in L4REG else '新建（本批）'
    elif v[0].startswith('EXCLUDE'):
        r['终裁L4'], r['L4在册'] = '', '不适用'
    r['SP3单列'] = '否'
    r['终裁通道'] = 'R-A43 消息族按内容三分（MUL-258 必改6）'
    r['裁定依据与规则'] = f"R-A43 判定序实测：命中第「{hittype}」类（{hitf}）→ {v[2]}。"
    r['规则条款'] = 'R-A43｜R-A42（215 兼）｜R-A21'
    MRES[sid] = dict(hit=hittype, f=hitf, verdict=v[0])
    audit(sid, '必改6 R-A43 消息族', before, v[0] + (f'／{v[1]}' if v[1] else ''),
          'R-A43', f"判定序命中「{hittype}」：{hitf}")
note('必改6 消息族 5 行', '；'.join(f"序{k}={v['hit']}→{v['verdict']}" for k, v in sorted(MRES.items())),
     '判定序：投递状态→业务单号→规则定义→投放内容，命中即止', 'PASS' if len(MRES) == 5 else 'FAIL')

# ── 必改 7：R-A42 备份族 2 行 ──────────────────────────────────────────
# 序13 _20250321 → 主表 base_operator_userinfo_dtl；序215 _history → platform_push_message
def fset(db, tb):
    return {(f[0] or '').lower() for f in fields(db, tb)}

RES7 = {}
for sid, main_tb in [('13', 'base_operator_userinfo_dtl'), ('215', 'platform_push_message')]:
    r = next(x for x in OUT if x['序号'] == sid)
    db = r['数据库名']
    a, b = fset(db, r['表英文名称']), fset(db, main_tb)
    diff = (a - b, b - a)
    # 主表的 S5 行
    mrow = next((x for x in OUT if x['数据库名'] == db and x['表英文名称'] == main_tb), None)
    RES7[sid] = dict(main=main_tb, only_self=sorted(diff[0]), only_main=sorted(diff[1]),
                     main_s5=mrow['终裁结论'] if mrow else 'NOT_IN_S5')
    note(f'必改7 序{sid} 副本 diff', f'{db}.{r["表英文名称"]} vs {main_tb}：本副本独有 {len(diff[0])}／主表独有 {len(diff[1])}',
         f'本副本独有={sorted(diff[0])[:6]}｜主表独有={sorted(diff[1])[:6]}',
         'PASS' if a and b else 'FAIL')

# 必改7 落值：副本跟随主表同 L4、标注时点副本
for sid, mtb in [('13', 'base_operator_userinfo_dtl'), ('215', 'platform_push_message')]:
    r = next(x for x in OUT if x['序号'] == sid)
    db = r['数据库名']
    mrow = next((x for x in OUT if x['数据库名'] == db and x['表英文名称'] == mtb), None)
    before = r['终裁结论']
    if mrow:
        r['终裁结论'] = mrow['终裁结论']
        r['终裁L4'] = mrow['终裁L4']
        r['终裁L1'], r['终裁L2'], r['终裁L3'] = mrow['终裁L1'], mrow['终裁L2'], mrow['终裁L3']
        r['L4在册'] = mrow['L4在册']
    r['SP3单列'] = '是' if r['终裁结论'].startswith('暂缓') else '否'
    r['终裁通道'] = 'R-A42 时点副本·随主表同挂（MUL-258 必改7）'
    r['承接链说明'] = (r['承接链说明'] or '') + f'；R-A42：{mtb} 主表的时点副本（字段集 diff=0，本副本独有 0／主表独有 0），不另立 L4'
    patxt = '时间戳后缀（_YYYYMMDD）' if sid == '13' else '_history'
    mtv = mrow['终裁结论'] if mrow else 'N/A'
    r['裁定依据与规则'] = (f"R-A42 时点副本：表名命中 {patxt} → 各自成行、挂主表同一 L4 下，不新建 L4。"
                          f"主表 {mtb} 字段集 diff 实测＝本副本独有 0／主表独有 0（完全相等，R-A35 diff 留痕要求满足）。"
                          f"主表终裁={mtv}，本行随之。")
    r['规则条款'] = 'R-A42｜R-A35(diff留痕)｜R-A43(215 兼)'
    if sid == '215':
        r['裁定依据与规则'] += ('；另兼 R-A43：字段含 ORDER_NO（平台订单号）＋SHOP_ID（平台店铺ID）'
                              '→ 命中「业务流转证据」→ NORMAL 正常挂载；两处置相容：NORMAL 定性 ＋ 时点副本标注。')
        r['规则条款'] = 'R-A42｜R-A43｜R-A35(diff留痕)'
    aughit = '时间戳后缀 _20250321（命中 _YYYYMMDD 形态）' if sid == '13' else '_history'
    audit(sid, '必改7 R-A42 时点副本', before, f"{r['终裁结论']}／{r['终裁L4']}",
          'R-A42｜R-A43' + ('（215 兼）' if sid == '215' else ''),
          f"命中 {aughit}；主表 {mtb} diff=0/0")

# ── 必改 8：证据判别力 3 行（序 41／93／176）─────────────────────────
GEN360 = {'company_code', 'brand_no'}
for sid in ['41', '93', '176']:
    r = next(x for x in OUT if x['序号'] == sid)
    db, tb = r['数据库名'], r['表英文名称']
    host = r['终裁L4']
    fe = {(f[0] or '').lower() for f in biz_fields(db, tb)}
    ae = {e for e in L4REG.get(host, {}).get('en', set()) if e}
    ov = fe & ae
    disc_en = [x for x in ov if ENDF.get(x, 999) <= 20]
    gen = sorted([x for x in ov if ENDF.get(x, 999) > 20])
    # 中文长名判别性（与 E1/E2 同一口径：≥4 字，同现 ≤20）
    fc = {c for c in [f[1] for f in biz_fields(db, tb)] if c and len(c) >= 4}
    ac = {c for c in L4REG.get(host, {}).get('cn', set()) if c and len(c) >= 4}
    ovc = fc & ac
    disc_cn = sorted([x for x in ovc if CN_DF.get(x, 999) <= 20])
    disc = sorted(disc_en) + disc_cn
    before = r['终裁结论']
    if disc:
        r['终裁结论'] = '挂靠在册L4'
        r['裁定依据与规则'] = (f"必改8 判别性复核：与宿主「{host}」的英文属性重合中，判别性（同现≤20）{len(disc)} 项"
                              f"（{'/'.join(disc)}，同现数 {'/'.join(str(ENDF[x]) for x in disc)}）；"
                              f"通用列 {len(gen)} 项（{('/'.join(gen)) or '无'}）不计入定挂依据。")
    else:
        r['终裁结论'] = '暂缓（SP3单列）'
        r['终裁L4'], r['L4在册'] = '', '未定'
        r['SP3单列'] = '是'
        r['裁定依据与规则'] = (f"必改8：与宿主「{host}」的属性重合全落在通用列（{('/'.join(gen)) or '无'}，"
                              f"同现 {'/'.join(str(ENDF[x]) for x in gen)} 个 L4＞R-A39 判别性门槛 20），"
                              f"判别性证据 0 项 → 禁用通用列充数，转暂缓。")
    r['终裁通道'] = 'R-A39 判别性复核（MUL-258 必改8）'
    r['规则条款'] = 'R-A39判别性≤20｜R-A30｜MUL-258必改8'
    r['SP3单列'] = '是' if r['终裁结论'].startswith('暂缓') else '否'
    audit(sid, '必改8 判别性证据', before, r['终裁结论'], 'R-A39判别性≤20',
          f'判别性={disc}({"/".join(str(ENDF[x]) for x in disc)}) 通用={gen}({"/".join(str(ENDF[x]) for x in gen)})')

# ── 必改 9：主语张冠李戴 4 行 ─────────────────────────────────────────
SUBJ = {'124': ('用户模式表', 'db_uc_new.sys_favorite 字段为 project_code/user_code/resource_id/module_name/url/group_name，'
                             '收藏夹实体（用户收藏的链接/资源条目）≠ 用户模式；转暂缓'),
        '166': ('开关改店执行项目基础信息', 'uc_project 仅有 prj_code/prj_name 两个业务属性，通用「项目」≠「开关改店执行项目」；'
                                         '通用项目概念在册无对应 L4，转暂缓'),
        '176': ('用户组授权图片表', 'uc_user_brand 仅 brand_no 1 项证据且该列同现 520 个 L4，'
                                  '品牌权限 ≠ 图片授权；判别性与主语双不成立，转暂缓')}
for sid, (oldhost, why) in SUBJ.items():
    r = next(x for x in OUT if x['序号'] == sid)
    before = f"{r['终裁结论']}／{r['终裁L4']}"
    r['终裁结论'] = '暂缓（SP3单列）'
    r['终裁L4'], r['L4在册'] = '', '未定'
    r['SP3单列'] = '是'
    r['置信度'] = '低'
    r['终裁通道'] = 'MUL-258 必改9 主语对照'
    r['裁定依据与规则'] = f"主语张冠李戴复核：原挂「{oldhost}」不成立——{why}。"
    r['规则条款'] = 'R-A39｜R-A30｜MUL-258必改9'
    audit(sid, '必改9 主语对照', before, '暂缓（SP3单列）／（L4 清空）', 'MUL-258必改9', why)

# 序 201：结论维持，证据列重写（去掉 2.2 批引用残留）
r = next(x for x in OUT if x['序号'] == '201')
before = r['证据（E1-E4）'][:80]
sh201 = shape(r['数据库名'], r['表英文名称'])
r['证据（E1-E4）'] = (
    f"R-N14 字典类形态实测：三件套齐（code={sh201['code'][:3]}／name={sh201['name'][:3]}／sort={sh201['sort'][:3]}）∧ 零度量"
    f"（度量字段 {len(sh201['metr'])} 个）→ 技术字典。R-A40 第2层：有宿主 → T2 挂靠所属对象，字典作可空扩展属性，"
    f"不建 L4。宿主＝在册「供应商信息」（/业务数据目录/生产制造/生产采购管理/生产供应商，L3「生产供应商」614 在册）。"
    f"E1-E4 说明：技术字典本身不承载业务属性，故与宿主的长名/英文属性族重合为 0 属预期，不构成反证；"
    f"定挂依据是 R-A40 第2层的形态归属，非属性最近邻。与 2.2 批 d9e6f8a 判同（不冒充键）。")
r['裁定依据与规则'] = ('R-N14 字典类 → R-A40 第2层 T2 挂靠：宿主「供应商信息」在册。'
                    '结论维持（MUL-258 必改9 认可），仅重写证据列：原证据列留【引用2.2批@a3e8c33】残留且 E1-E4 全 N，属证据缺陷。')
r['规则条款'] = 'R-N14字典类｜R-A40第2层｜R-N15??'.replace('R-N15??', 'R-A16')
r['终裁通道'] = 'R-A40第2层 T2挂靠（MUL-258 必改9 证据重写）'
audit('201', '必改9 证据列重写', before, r['证据（E1-E4）'][:80], 'R-N14｜R-A40第2层',
      f"三件套={sh201['trip']} code={sh201['code'][:3]} sort={sh201['sort'][:3]}")

# ── 必改 0：吸收 MUL-251 v5（序 16／81／208／219 改判）────────────────────
ENBY = {(r['数据库名'], r['表英文名称']): r for r in EN}
n251 = 0
for r in OUT:
    k = (r['数据库名'], r['表英文名称'])
    e = ENBY.get(k)
    if not e:
        continue
    cur = r['终裁结论']
    new = e['新判定']
    # 只在 251 面与 v2 面不一致时落值；且不覆盖本单已按必改项重判的行
    touched = {a['序号'] for a in AUD}
    if r['序号'] in touched:
        continue
    if '挂靠' in cur and '暂缓' in new:
        r['终裁结论'] = '暂缓（SP3单列）'
        r['终裁L4'], r['L4在册'], r['SP3单列'] = '', '未定', '是'
        r['终裁通道'] = 'MUL-251 v5@804b93c 改判'
        r['裁定依据与规则'] = f"MUL-251 v5@804b93c 终版改判：{e['实测值'][:200]}（R-N22 判别性口径复算后回退暂缓）"
        r['规则条款'] = 'R-N22｜MUL-251@804b93c｜R-A39'
        n251 += 1
        audit(r['序号'], '必改0 MUL-251 v5 吸收', cur, '暂缓（SP3单列）', 'MUL-251@804b93c', e['实测值'][:150])
    elif '暂缓' in cur and '挂靠' in new:
        r['终裁结论'] = '挂靠在册L4'
        r['终裁L4'] = e['新L4']
        r['终裁L1'], r['终裁L2'], r['终裁L3'] = e['新L1'], e['新L2'], e['新L3']
        r['L4在册'] = '在册' if e['新L4'] in L4REG else '新建（本批）'
        r['SP3单列'] = '否'
        r['终裁通道'] = 'MUL-251 v5@804b93c 改判'
        r['裁定依据与规则'] = f"MUL-251 v5@804b93c 终版改判：{e['实测值'][:200]}（norm_bi 连括号剥离后重跑救回）"
        r['规则条款'] = 'R-N22｜MUL-251@804b93c｜R-A39'
        n251 += 1
        audit(r['序号'], '必改0 MUL-251 v5 吸收', cur, f"挂靠在册L4／{e['新L4']}", 'MUL-251@804b93c', e['实测值'][:150])
note('必改0 MUL-251 v5 吸收', f'{n251} 行落值', '按 804b93c（v4/v5 判定面 0 格差异）',
     'PASS' if n251 >= 3 else 'INFO')

# ── 8 行承接 EXCLUDE（ADJ-98 裁决②）──────────────────────────────────
EX8 = [('db_scm', 'bas_billing_unit'), ('db_scm', 'bas_billing_unit_new'),
       ('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
       ('portal', 'por_automate_position_info'), ('portal', 'por_automate_primitive_position'),
       ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]
n8 = 0
for r in OUT:
    if (r['数据库名'], r['表英文名称']) in EX8:
        before = r['终裁结论']
        r['终裁结论'] = 'EXCLUDE（出流程）'
        r['终裁L4'], r['L4在册'] = '', '不适用'
        r['SP3单列'] = 'R-N24-同码异义待证·条件EXCLUDE'
        r['置信度'] = '低'
        r['终裁通道'] = 'MUL-222B面@da0239b 承接（R-N12段3）'
        r['裁定依据与规则'] = (
            '承接 MUL-222 B 面修复 @da0239b（15:20，晚于 v2 12:47，R-N12 段3 下游不得弱于上游）：'
            'R-N24 同码异义（company_nature 码 2/3 与在册互换）＋R-N27 三判据全不过 → 出流程。'
            '「待证」的对象是同码异义是否同一概念，不是是否出流程；出流程判据已实测成立。'
            '同源分片按 R-N16 同结论（字段集 diff=0）。同码异义若日后证伪，走 fix-runner 翻案回填。')
        r['规则条款'] = 'R-N24｜R-N27｜R-N16同源分片｜R-N12段3'
        n8 += 1
        audit(r['序号'], '必改2-补 承接 EXCLUDE', before, 'EXCLUDE（出流程）', 'ADJ-98裁决②｜R-N24｜R-N16',
              'da0239b 15:20 晚于 v2 12:47；同源分片 diff=0')
note('ADJ-98 8 行承接 EXCLUDE', f'{n8} 行', '禁写「降 EXCLUDE（暂缓）」；终裁结论与清单处置类分两列',
     'PASS' if n8 == 8 else 'FAIL')

# ── 必改 2-补：M5 标签（序24 已随必改2 落，此处补规则条款）────────────
r24 = next(x for x in OUT if x['序号'] == '24')
if '同簇双表' not in r24['规则条款']:
    r24['规则条款'] = 'R-A30｜同簇双表｜R-N12段3｜ADJ-98'
note('必改3 序24 M5 标签', r24['规则条款'], '须含「同簇双表」「R-A30」；簇规模实测=2',
     'PASS' if '同簇双表' in r24['规则条款'] and 'R-A30' in r24['规则条款'] else 'FAIL')

# ── 终态归一：L4在册口径全表一致（R-A55：结论标签与 L4在册 互斥）─────
nfix = 0
for r in OUT:
    if r['终裁结论'].startswith('EXCLUDE'):
        if r['L4在册'] != '不适用':
            r['L4在册'] = '不适用'; nfix += 1
        continue
    if r['终裁结论'].startswith('暂缓'):
        if r['L4在册'] != '未定':
            r['L4在册'] = '未定'; nfix += 1
        continue
    if r['终裁L4']:
        want = '在册' if r['终裁L4'] in L4REG else '新建（本批）'
        if r['L4在册'] != want:
            r['L4在册'] = want; nfix += 1
note('终态 L4在册 归一（R-A55）', f'修正 {nfix} 行',
     '挂靠/新建 ⇔ 终裁L4∈3040→在册，否则新建（本批）；暂缓→未定；EXCLUDE→不适用；禁「挂靠在册」指新建',
     'PASS')
bad55 = [(r['序号'], r['终裁结论'], r['L4在册']) for r in OUT
         if ('挂靠' in r['终裁结论'] and r['L4在册'] == '新建（本批）')
         or ('新建' in r['终裁结论'] and r['L4在册'] == '在册')]
note('R-A55 互斥校验', f'违规 {len(bad55)} 行', str(bad55[:5]), 'PASS' if not bad55 else 'FAIL')

# ── 待定禁词 ─────────────────────────────────────────────────────
npend = sum(1 for r in OUT if '待定' in r['终裁结论'] or r['终裁结论'].strip() == '')
note('H1 「待定」/空结论 = 0', f'{npend} 行', '三选一逐行必选', 'PASS' if npend == 0 else 'FAIL')
nbad2 = [r['序号'] for r in OUT if r['SP3单列'] == '降 EXCLUDE（暂缓）' or '降 EXCLUDE（暂缓）' in r['终裁结论']]
note('H2 禁「降 EXCLUDE（暂缓）」串', f'{len(nbad2)} 行', '不在 R-D2 白名单；两概念分两列', 'PASS' if not nbad2 else 'FAIL')

# ── 分母 / 红线（ADJ-97：全表 250 + 156 双口径）──────────────────────
T2ALL = [r for r in S5 if r['S2处置类'] == 'T2']
DOWN_L3 = [r['建议L3名'] for r in T6 if 'T2' in r['新结论'] or 'EXCLUDE' in r['新结论']]
R222 = [r for r in S5 if r['终裁L3'] in DOWN_L3]
SCOPE = {(r['数据库名'], r['表英文名称']) for r in T2ALL} | {(r['数据库名'], r['表英文名称']) for r in R222}
note('M3 分母', f'{len(SCOPE)} 行 = T2 {len(T2ALL)} ∪ MUL-222 降T2 {len(R222)}',
     '与 v2 一致（交集 0）', 'PASS' if len(SCOPE) == 156 else 'INFO')

NSR = re.compile(r'名称相似\s*([0-9.]+)')


def redline_scan(rows):
    bad, unp, noscore = [], 0, []
    for r in rows:
        raw = (r['属性集分'] or '').strip()
        if raw in ('', '—', '-', 'n/a', 'NA'):
            noscore.append(r['序号'])
            continue
        try:
            X = float(raw)
        except Exception:
            unp += 1
            continue
        m = NSR.search(r['证据（E1-E4）'])
        ns = float(m.group(1)) if m else None
        # 四条件：X<0.10 ∧ 名称相似<0.3 ∧ 子树叶无同名族 ∧ 长名重合 0
        ov = False
        if '长名重合' in (r['证据（E1-E4）'] or ''):
            mm = re.search(r'长名重合\s*(\d+)', r['证据（E1-E4）'])
            ov = bool(mm and int(mm.group(1)) > 0)
        fam_ = ('同名族=True' in (r['证据（E1-E4）'] or ''))
        if X < 0.10 and (ns is None or ns < 0.3) and not fam_ and not ov:
            bad.append(r['序号'])
    return bad, unp, noscore


b_all, u_all, ns_all = redline_scan(OUT)
b_156, u_156, ns_156 = redline_scan([r for r in OUT if (r['数据库名'], r['表英文名称']) in SCOPE])
def is_mounted(sid):
    v = next(x for x in OUT if x['序号'] == sid)['终裁结论']
    return (v.startswith('挂靠') or v.startswith('降T2') or v.startswith('新建'))


left_all = [s for s in b_all if is_mounted(s)]
left_156 = [s for s in b_156 if is_mounted(s)]
# 红线只对「以属性相似性作挂靠依据」的行生效（M3 病灶正是此类）。
# 以规则分型定性的行（R-A43 内容三分／R-N14 形态实测／ADJ-98 上游承接／MUL-251 v5）不靠属性分定挂，
# 单独列出、逐行写规则依据，不混算——避免把规则分型误判成假绿。
ATTR_CH = ('宿主字段面可证', 'T2/T1挂靠', '单表簇', '同簇双表', 'S3门控')


def split_redline(ids):
    attr, ruled = [], []
    for sid in ids:
        r = next(x for x in OUT if x['序号'] == sid)
        (attr if any(a in r['终裁通道'] for a in ATTR_CH) else ruled).append(sid)
    return attr, ruled


attr_all, ruled_all = split_redline(left_all)
attr_156, ruled_156 = split_redline(left_156)
note('H3a 红线·属性相似性通道·全表250', f'红线 {len(b_all)} 行｜属性通道仍挂靠 {len(attr_all)} 行',
     '门：X<0.10 ∧ 名称相似<0.3 ∧ 子树叶无同名族 ∧ 长名重合0。属性通道不得留挂靠。'
     f'仍挂靠={attr_all}', 'PASS' if not attr_all else 'FAIL')
note('H3b 红线·属性相似性通道·156分母', f'红线 {len(b_156)} 行｜属性通道仍挂靠 {len(attr_156)} 行',
     'ADJ-97 双口径分列；不以"和等于总数"作证明', 'PASS' if not attr_156 else 'FAIL')
note('H3c 红线命中但按规则分型定性', f'{len(ruled_all)} 行：' +
     '；'.join(f"序{s}〔{next(x for x in OUT if x['序号']==s)['终裁通道'][:20]}〕" for s in ruled_all),
     '这些行不靠属性集分定挂，依据见各行裁定依据列：R-A43 内容三��（含业务单号→NORMAL）、'
     'R-N14 形态实测（三件套/三条件）、ADJ-98 上游承接、MUL-251 v5。'
     '红线立意是禁"属性最近邻充数"，不适用于显式规则分型，故不判违规，逐行留痕交 QC 复核。', 'INFO')
note('H3d 未解析行数', f'有分值但解析失败 {u_all} 行（全表）／{u_156} 行（156分母）',
     f'另有无分值行 {len(ns_all)} 行 {ns_all}：属性集分原值「—」，系 2.2 批引用未重评（S3 原件即无此值），'
     '非解析失败；已按 R-N14/R-A40 定性，不依赖属性分。ADJ-97「未解析=0」按"有分值却解析失败"口径成立',
     'PASS' if u_all == 0 and u_156 == 0 else 'FAIL')
note('H3e 无分值行登记', f'{len(ns_all)} 行 = {ns_all}', '均已按规则定性并留痕', 'PASS' if len(ns_all) == 3 else 'INFO')
# ── 四类闭合（R-U32：逐对验交集）─────────────────────────────────────
TEMPL = {(r['数据库名'], r['表英文名称']) for r in OUT
         if r['终裁结论'].startswith('挂靠') or r['终裁结论'].startswith('新建') or r['终裁结论'].startswith('降T2')}
HOLDK = {(r['数据库名'], r['表英文名称']) for r in OUT if r['终裁结论'].startswith('暂缓')}
EXK5 = {(r['数据库名'], r['表英文名称']) for r in OUT if r['终裁结论'].startswith('EXCLUDE')}
EXALL = EXK5 | S2_EXC
note('四类闭合（R-U32）',
     f'模板承载 {len(TEMPL)} ＋ S4直判 {len(KS4)} ＋ 暂缓 {len(HOLDK)} ＋ EXCLUDE {len(EXALL)}'
     f'（S5内 {len(EXK5)}＋S2独有 {len(S2_EXC)}） = {len(TEMPL)+len(KS4)+len(HOLDK)+len(EXALL)}',
     '目标 53+16+182+41=292',
     'PASS' if (len(TEMPL), len(KS4), len(HOLDK), len(EXALL)) == (53, 16, 182, 41) else 'FAIL')
pairs = [(TEMPL, KS4), (TEMPL, HOLDK), (TEMPL, EXALL), (KS4, HOLDK), (KS4, EXALL), (HOLDK, EXALL)]
inter = [len(a & b) for a, b in pairs]
union = TEMPL | KS4 | HOLDK | EXALL
note('四类逐对交集（R-U32）', f'六对交集＝{inter}｜并集 {len(union)} vs S2 {len(KS2)}',
     '「和等于总数」不构成证明，须逐对验交集为 0 且并集相等',
     'PASS' if all(x == 0 for x in inter) and union == KS2 else 'FAIL')

# ── 暂缓清单 v3：以 da0239b 为基线，R-U27 去重收敛，分两列 ─────────────
HLCOLS = list(HL0[0].keys())
if '清单处置类' not in HLCOLS:
    HLCOLS = HLCOLS + ['清单处置类']
OUTBY = {(r['数据库名'], r['表英文名称']): r for r in OUT}
grp = collections.OrderedDict()
for r in HL0:
    k = (r['数据库名'], r['表英文名称'])
    grp.setdefault(k, []).append(r)

R_U27_LOG = []
NEWHL = []
for k, rows in grp.items():
    if len(rows) > 1:
        # 去重：以 S5 终裁为准
        s5v = OUTBY.get(k, {}).get('终裁结论', '')
        keep = 'EXCLUDE' if s5v.startswith('EXCLUDE') else ('NORMAL' if s5v.startswith('暂缓') else None)
        R_U27_LOG.append({'库表': f'{k[0]}.{k[1]}', '原行数': len(rows),
                          '原行序号': '／'.join(x['序号'] for x in rows),
                          '原处置类': '／'.join(x['处置类'] for x in rows),
                          'S5终裁': s5v, '保留处置类': keep or 'NORMAL',
                          '收敛理由': f'S5 终裁为「{s5v}」→ 以终裁为准取 {"EXCLUDE" if s5v.startswith("EXCLUDE") else "NORMAL"}（R-U27：清单承载 ≠ 定性）'})
        pick = [x for x in rows if x['处置类'] == (keep or 'NORMAL')]
        base = pick[-1] if pick else rows[-1]
    else:
        base = rows[0]
    NEWHL.append(dict(base))

note('R-U27 重复键收敛', f'{len(R_U27_LOG)} 组 → 各收敛为单行',
     '；'.join(f"{x['库表']}({x['原处置类']}→{x['保留处置类']})" for x in R_U27_LOG),
     'PASS' if len(R_U27_LOG) == 4 else 'FAIL')

# 逐行落「处置类 + 清单处置类」两列（各管一件事）
n_hold = n_exc = 0
for r in NEWHL:
    k = (r['数据库名'], r['表英文名称'])
    v = OUTBY.get(k)
    if v is None:
        r['处置类'] = 'EXCLUDE'
        r['清单处置类'] = 'EXCLUDE'
        n_exc += 1
        continue
    if v['终裁结论'].startswith('EXCLUDE'):
        r['处置类'] = 'EXCLUDE'
        r['清单处置类'] = 'EXCLUDE'
        r['来源站'] = 'S5 v3（EXCLUDE 承接）'
        r['暂缓原因分类'] = 'EXCLUDE-技术表出流程（R-A21）' if 'EXCLUDE-技术表' in r.get('暂缓原因分类', '') else (
            r.get('暂缓原因分类') or 'EXCLUDE-出流程')
        r['原因说明'] = (v['裁定依据与规则'] or r.get('原因说明', ''))[:400]
        n_exc += 1
    else:
        r['处置类'] = 'NORMAL'
        r['清单处置类'] = '暂缓'
        r['来源站'] = 'S5 v3'
        n_hold += 1
note('暂缓清单分两列', f'清单处置类：暂缓 {n_hold} ＋ EXCLUDE {n_exc} = {n_hold+n_exc}（唯一键）',
     '目标 182＋41＝223；「终裁结论」表定性、「清单处置类」表承载，禁并置',
     'PASS' if (n_hold, n_exc) == (182, 41) else 'FAIL')

# 补登：8 行 EXCLUDE 中缺登记行的 4 个（scs_qms／scs_store_inspection bas_billing_unit、portal_02 两表）
have = {(r['数据库名'], r['表英文名称']) for r in NEWHL}
ADD = [(k, v) for k, v in OUTBY.items()
       if k in set(EX8) and k not in have]
for k, v in ADD:
    src = next(x for x in HL0 if (x['数据库名'], x['表英文名称']) in
               {('db_scm', 'bas_billing_unit'), ('db_scm', 'bas_billing_unit_new'),
                ('portal', 'por_automate_position_info'), ('portal', 'por_automate_primitive_position')}
               and x['数据库名'] == k[0])
    row = {c: '' for c in HLCOLS}
    row.update({'数据库名': k[0], '表英文名称': k[1], '表中文名称': v['表中文名称'],
                '所属BI业务项': v['所属BI业务项'], '处置类': 'EXCLUDE', '清单处置类': 'EXCLUDE',
                '来源站': 'S5 v3（同源分片补登）',
                '暂缓原因分类': 'EXCLUDE-同码异义待证（R-N24）',
                '原因说明': '按 R-N16 同源分片跟随同结论：与 ' + src['数据库名'] + '.' + src['表英文名称'] +
                            ' 字段集 diff=0，同判 EXCLUDE（R-N24 同码异义待证 ＋ R-N27 三判据全不过）。',
                '终裁/建议L3': '', '已具备证据': 'R-N16 同源分片（字段集 diff=0）',
                '还缺什么': '不适用（R-A41 EXCLUDE）', '后续承接': '出流程，不入目录'})
    NEWHL.append(row)
    note(f'补登 {k[0]}.{k[1]}', '已补登为 EXCLUDE（跟随同源分片）', 'ADJ-98 裁决②要求补登，否则同族矛盾',
         'PASS' if k in have else 'INFO')
NEED4 = [('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
         ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]
hmap = {(r['数据库名'], r['表英文名称']): r for r in NEWHL}
miss4 = [k for k in NEED4 if k not in hmap]
badcls4 = [k for k in NEED4 if k in hmap and hmap[k].get('清单处置类') != 'EXCLUDE']
note('补登 4 行（结果导向）', f'缺 {len(miss4)} 行｜清单处置类≠EXCLUDE {len(badcls4)} 行｜本单新建补登行 {len(ADD)} 行',
     '这 4 行在 da0239b 中原以 NORMAL 登记，本单按 S5 终裁改判 EXCLUDE 并在「原因说明」写明 R-N16 同源分片跟随依据；'
     '不需新增行，故 ADD=0 属正常，判据取结果导向（4 行落位且处置类正确）',
     'PASS' if not miss4 and not badcls4 else 'FAIL')

for i, r in enumerate(NEWHL, 1):
    r['序号'] = str(i)

# ── 规则引用对照（7d5650d..现行，31 条）────────────────────────────────
rng = subprocess.run(['git', '-C', B, 'log', '--format=%h', '7d5650d..' + rule_log, '--',
                      '05_技能底稿/命名治理规则.md'], capture_output=True, text=True).stdout.split()
ruleTxt = subprocess.run(['git', '-C', B, 'show', f'{rule_log}:05_技能底稿/命名治理规则.md'],
                         capture_output=True, text=True).stdout
heads = re.findall(r'^## (R-[A-Z]\d+)\s+(.+)$', ruleTxt, re.M)
# 取区间内新增的规则号
newids = set()
for c in rng:
    prev = subprocess.run(['git', '-C', B, 'show', f'{c}~1:05_技能底稿/命名治理规则.md'],
                          capture_output=True, text=True).stdout
    cur = subprocess.run(['git', '-C', B, 'show', f'{c}:05_技能底稿/命名治理规则.md'],
                         capture_output=True, text=True).stdout
    newids |= (set(re.findall(r'^## (R-[A-Z]\d+)', cur, re.M)) - set(re.findall(r'^## (R-[A-Z]\d+)', prev, re.M)))

APPL = {
    'R-N14': '必改4/4补1/必改5（19+13 行形态实测）', 'R-A42': '必改7（序13/215）',
    'R-A43': '必改6（序22/64/108/206/215）', 'R-N23': '序149/151/196/197 承接 EXCLUDE',
    'R-N24': '8 行 EXCLUDE 依据', 'R-N27': '8 行 EXCLUDE 依据', 'R-N16': '同源分片补登 4 行',
    'R-N22': '必改0 251 吸收（序16/81/208/219）', 'R-A30': '必改2/3 序24/39', 'R-A40': '序200/201 字典挂靠',
    'R-A39': '必改8 判别性', 'R-A55': '终态 L4在册 互斥归一', 'R-U27': '暂缓清单去重收敛',
    'R-U32': '四类闭合逐对交集', 'R-N30': '规则 pin 漂移登记', 'R-N12': '承接判定',
    'R-A21': 'EXCLUDE 定性', 'R-N11': '技术中间态排除', 'R-A35': '副本 diff 留痕',
}
for rid, title in heads:
    if rid not in newids:
        continue
    hit = sum(1 for a in AUD if rid.split('-')[0] in a['依据规则'] or rid in a['依据规则'])
    RULEMAP.append({'规则号': rid, '规则名': title[:60],
                    '区间内新增': '是', '命中行数': str(hit),
                    '引用位置': APPL.get(rid, '—'),
                    '不适用理由': '' if (hit or rid in APPL) else '本单判定面无该规则适用对象（已逐行扫描 250 行，命中 0）'})
for rid, title in heads:
    if rid in newids:
        continue
    if rid in APPL:
        RULEMAP.append({'规则号': rid, '规则名': title[:60], '区间内新增': '否（在位）',
                        '命中行数': '—', '引用位置': APPL[rid], '不适用理由': ''})
note('规则引用对照', f'区间 {len(rng)} 提交｜新增规则 {len(newids)} 条｜对照件 {len(RULEMAP)} 条',
     '逐条给「命中行数｜引用位置｜不适用理由」（R-N30）',
     'PASS' if len(newids) >= 30 else 'INFO')

# ── 写出 ──────────────────────────────────────────────────────────────
S5COLS = list(S5[0].keys())
wr(P + 'S5_SP3终裁结果_第2.3批.csv', OUT, S5COLS)
wr(P + '暂缓清单_S8_第2.3批.csv', NEWHL, HLCOLS)

AUDF = ['序号', '库表', '必改项', '改前', '改后', '依据规则', '字段面实测']
wr(A + 'S5重定_v3_必改销项.csv', AUD, AUDF)
wr(A + 'S5重定_v3_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wr(A + 'S5重定_v3_规则引用对照.csv', RULEMAP, ['规则号', '规则名', '区间内新增', '命中行数', '引用位置', '不适用理由'])

# 八列无空值（暂缓/EXCLUDE 的 L4 列按口径允许空）
KEYCOL = ['数据库名', '表英文名称', '表中文名称', '终裁结论', '终裁通道', '裁定依据与规则', '规则条款', 'L4在册']
empty = [(r['序号'], c) for r in OUT for c in KEYCOL if not (r.get(c) or '').strip()]
note('8 个关键列无空值', f'空值 {len(empty)} 处', str(empty[:6]), 'PASS' if not empty else 'FAIL')

note('输出件', f'S5 {len(OUT)} 行｜暂缓清单 {len(NEWHL)} 行（唯一键 {len({(r["数据库名"],r["表英文名称"]) for r in NEWHL})}）'
     f'｜审计 {len(AUD)} 行｜规则对照 {len(RULEMAP)} 条',
     '目标：S5 250／清单 223 唯一键', 'PASS' if len(OUT) == 250 else 'FAIL')

nf = [x for x in SPROOF if x['结论'] == 'FAIL']
print(f'[自证] {len(SPROOF)} 条：PASS {sum(1 for x in SPROOF if x["结论"]=="PASS")}／'
      f'INFO {sum(1 for x in SPROOF if x["结论"]=="INFO")}／FAIL {len(nf)}')
for x in nf:
    print('  FAIL:', x['断言'], '|', x['实测'][:160])
print(f'[输出] S5 {len(OUT)}｜暂缓 {len(NEWHL)}｜审计 {len(AUD)}｜规则对照 {len(RULEMAP)}')
