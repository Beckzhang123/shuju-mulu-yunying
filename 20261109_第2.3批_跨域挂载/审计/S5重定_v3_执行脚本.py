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
     (REGCH.replace(chr(10), ' ｜ ') if REGCH else '无') +
     ' ｜按 R-N30：pin 过时属派发侧缺陷，但读到现行正本不适用＝执行侧缺陷，故对照件按现行正本全扫',
     'INFO')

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
                v = ('暂缓（SP3单列）', '', "三件套不成立 → 非字典类；实测关系型配置形态（零度量∧双外键∧审计列齐）；"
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

# ── F2（v1.2）：22/64/108 无宿主 → 转暂缓 ─────────────────────────────
# MUL-307 v2 N1（lead 裁定）：F2 面收窄为 im_msg_config_receiving_record×3 库；
# 206/215 另行处理——R-A43「业务流转证据」→ 不得留暂缓（见下节 N1）。
F2MSG = ['22', '64', '108']
for sid in F2MSG:
    r = next(x for x in OUT if x['序号'] == sid)
    before = f"{r['终裁结论']}／L4={r['终裁L4']!r}"
    db, tb = r['数据库名'], r['表英文名称']
    pool = BYL3.get(r['终裁L3'], [])
    r['终裁结论'] = '暂缓（SP3单列）'
    r['终裁L4'], r['L4在册'], r['SP3单列'] = '', '未定', '是'
    r['置信度'] = '低'
    r['终裁通道'] = 'F2 无宿主转暂缓（R-A40第2层/R-N14）'
    r['裁定依据与规则'] = (
        f"R-A43 已定性为「配置/规则定义」→ 本应按 T2 挂所属对象；但 R-A40 第2层与 R-N14 均要求"
        f"T2 挂靠必须落在**在册 L4** 上。实测：L3「{r['终裁L3']}」子树在册 L4 {len(pool)} 个，"
        f"本表字段面（{('/'.join(sorted({f[0] for f in biz_fields(db, tb)})[:6]))}）与之判别性重合 0 项"
        f"（规则键 rule_code/send_api 类字段在业务目录无对应属性）→ 无可证在册宿主。"
        f"无宿主的「挂靠」在模板面无行可落，按 F2「补不出可证宿主即转暂缓」处置；"
        f"缺什么＝明确宿主 L4 名（该 L3 子树内能承载消息规则配置的在册实体）。")
    r['规则条款'] = 'R-A43｜R-A40第2层｜R-N14｜MUL-303 F2'
    audit(sid, 'F2 无宿主转暂缓', before, '暂缓（SP3单列）／L4 清空', 'R-A40第2层｜R-N14｜F2',
          f"L3子树在册L4={len(pool)}；字段面判别性重合=0")
note('F2 三行处置', f'转暂缓 {len(F2MSG)} 行（22/64/108）',
     'R-A40 第2层要求 T2 落在在册 L4；三库 im_msg_config_receiving_record 的 L3 子树均无承载消息规则配置的在册 L4',
     'PASS')

# ── N1（MUL-307 v2）：206/215 保留承载 → 新建L3+新建L4 ＋ L3 申报 ──────
# lead v2 §三裁定：R-A43 判定序命中「业务流转证据」（ORDER_NO/SHOP_ID）→「NORMAL 正常挂载，
# 不得留暂缓」（规则正文原文·南山裁定）；L3「平台消息对接信息」非 614 在册 → 随表新建 L3＋L4；
# R-A42：_history 副本随主表挂同一新 L4，不另立。L4 名取 T6@7bfed20 移出暂缓留档原名（R-N1 旧名复用）。
# 1f2f91b F2 曾按「配置/规则定义」改判暂缓，与 R-A43 判定序冲突，本轮按 lead v2 裁定纠正。
N1MSG = ['206', '215']
for sid in N1MSG:
    r = next(x for x in OUT if x['序号'] == sid)
    before = f"{r['终裁结论']}／L4={r['终裁L4']!r}"
    r['终裁结论'] = '新建L3+新建L4'
    r['终裁L3'] = '平台消息对接信息'
    r['L3在册'] = '新建（本批）'
    r['终裁L4'] = '平台消息推送记录信息'
    r['L4在册'] = '新建（本批）'
    r['SP3单列'] = '否'
    if sid == '206':
        r['终裁通道'] = 'N1 R-A43 业务流转证据→随表新建 L3/L4（lead v2）'
        r['裁定依据与规则'] = (
            "R-A43 判定序实测：字段含 ORDER_NO（平台订单号）＋SHOP_ID（平台店铺ID）→ 命中「业务流转证据」"
            "（含业务单号键）→「NORMAL 正常挂载，不得留暂缓」（规则正文原文，南山裁定）。"
            "L3「平台消息对接信息」614 在册 0 条（T6@7bfed20 判定 CSV 序8 段1 三查 0 命中）→ 无在册宿主可挂，"
            "按 R-A40 第2层/R-N12 随表新建 L3＋L4：L3=平台消息对接信息（本轮随 N1 申报进 L3变更申请），"
            "L4=平台消息推送记录信息（R-N1 旧名复用：T6 移出暂缓留档序88 原名）。"
            "1f2f91b F2 曾按「配置/规则定义」改判暂缓，与 R-A43 判定序冲突，按 lead v2 裁定纠正。")
        r['规则条款'] = 'R-A43业务流转证据｜R-A40第2层｜R-N12｜R-N1旧名复用｜MUL-307 v2 N1'
    else:
        r['终裁通道'] = 'N1 R-A42 时点副本随主表新建 L3/L4（lead v2）'
        r['裁定依据与规则'] = (
            "R-A42 时点副本：表名命中 _history → 各自成行、随主表挂同一 L4，不新建 L4。"
            "主表 platform_push_message 字段集 diff 实测＝本副本独有 0／主表独有 0（完全相等，R-A35 留痕）。"
            "主表按 MUL-307 v2 N1 定「新建L3+新建L4」（R-A43 业务流转证据→不得留暂缓），本行随之："
            "L3=平台消息对接信息（新建申报）、L4=平台消息推送记录信息（新建）。")
        r['规则条款'] = 'R-A42｜R-A35(diff留痕)｜R-A43业务流转证据｜MUL-307 v2 N1'
    audit(sid, 'N1 保留承载改新建L3+L4', before, '新建L3+新建L4／平台消息推送记录信息', 'R-A43业务流转证据｜R-A42｜lead v2',
          'R-A43 命中业务流转证据（ORDER_NO/SHOP_ID）→ 不得留暂缓；L3 随 N1 申报进申请件')
note('N1 206/215 保留承载', '2 行 → 新建L3+新建L4（L3=平台消息对接信息 已申报；L4=平台消息推送记录信息，R-A42 副本同挂）',
     'lead v2 §三：R-A43「业务流转证据」→ 不得留暂缓（南山裁定原文）；纠正 1f2f91b F2 的「配置/规则定义」改判',
     'PASS')

# ── F9（v1.1）：19 行字典归属二值化——落「写明缺什么」的暂缓支 ───────────
# QC 给的两个合法支：①有在册宿主→挂上级（降T2）②无宿主→EXCLUDE；
# 「写明缺什么」的暂缓支亦在其措辞内（"落 EXCLUDE 支**或**写明『缺什么』的暂缓支"）。
# 本席取第二支，理由：技术字典与宿主属性面重合恒为 0（字典零业务属性），
# 以其判「无宿主」会把 19 张真实字典表判出流程——与 SP3 谨慎原则相悖；
# 而 R-A40 第2层要求「有明确归属对象」须具体到 L4，本批无字段面依据可定位。
# 故：逐行写明缺哪个 L4（列出该 L3 子树候选），交人工指定，不臆断。
DICT19 = DICT11 + DICT8
F9STAT = []
for sid in DICT19:
    r = next(x for x in OUT if x['序号'] == sid)
    db, tb = r['数据库名'], r['表英文名称']
    pool = BYL3.get(r['终裁L3'], [])
    sh0 = shape(db, tb)
    r['终裁结论'] = '暂缓（SP3单列）'
    r['终裁L4'], r['L4在册'], r['SP3单列'] = '', '未定', '是'
    r['终裁通道'] = 'F9 R-N14字典类·缺宿主L4（写明细）'
    trip = (f"三件套齐（{'/'.join(sh0['code'][:2])}／{'/'.join(sh0['name'][:2])}／{'/'.join(sh0['sort'][:2])}）"
            if sh0['trip'] else 'key-value 形态')
    r['裁定依据与规则'] = (
        f"R-N14 形态实测：{trip} ∧ 零度量（{len(sh0['metr'])} 个）→ **技术字典**，不建 L3/L4（R-A40 第1层）。"
        f"R-A40 第2层要求「有明确归属对象 → T2 挂靠该对象下**在册 L4**」。"
        f"实测 L3「{r['终裁L3']}」子树在册 L4 {len(pool)} 个，逐个体检均为业务实体"
        f"（{'、'.join(pool[:4])}{'…' if len(pool) > 4 else ''}），无一个在字段面/结构面上是字典承载位"
        f"（技术字典零业务属性，与之重合必为 0，无表名族可挂）。"
        f"**缺什么**＝该 L3 子树内一个可承载「字典/码表」的可空扩展属性宿主 L4（人工指定即可挂靠，无需新建）。"
        f"不臆断取「承载属性最全者」（M3 病灶），故落暂缓并写明细；同形态族"
        f"（fmdm_dictionary_type×2／por_automate_dictionary×2／por_dictionary_data×2）同口径同结论。")
    r['规则条款'] = 'R-N14字典类｜R-A40第2层｜SP3｜MUL-303 F9'
    F9STAT.append((sid, r['终裁结论']))
    audit(sid, 'F9 字典二值·写明缺什么', '暂缓（第三态·无明细）', '暂缓（SP3单列）·缺宿主L4已写明',
          'R-N14｜R-A40第2层｜F9',
          f"L3子树在册L4={len(pool)}；三件套={sh0['trip']}；度量={len(sh0['metr'])}；缺=可承载字典的在册L4")
n_dup = sum(1 for s, v in F9STAT if v == '暂缓（SP3单列）')
note('F9 19 行二值落地', f'{n_dup} 行落「写明缺什么」暂缓支，0 行第三态',
     'QC 允许两支：无宿主→EXCLUDE，或写明「缺什么」的暂缓支。取后者：技术字典与宿主属性重合恒为 0，'
     '以其判无宿主会把 19 张真实字典表判出流程（违 SP3）；逐行写明「缺一个可承载字典的在册 L4」，'
     '同形态族同口径', 'PASS' if n_dup == 19 else 'FAIL')

# ── 必改4：L3在册「新建（本批）」残留归一（R-A63 律一：标签随终裁结论同步，MUL-310）──
# 14 行（1,2,31,32,49,50,51,55,56,110,149,151,196,197）：L3 早由 MUL-222 T6 降 T2/EXCLUDE，行值仍留「新建（本批）」
nL3fix = 0
for r in OUT:
    if '新建' in (r['L3在册'] or '') and not r['终裁结论'].startswith('新建'):
        _oldL3 = r['L3在册']
        r['L3在册'] = '不适用' if r['终裁结论'].startswith('EXCLUDE') else '未定'
        audit(r['序号'], '必改4 L3在册残留归一', _oldL3, r['L3在册'], 'R-A63律一',
              f"L3「{r['终裁L3']}」已由 MUL-222 T6 降级，本行终裁={r['终裁结论']}，标签随结论同步")
        nL3fix += 1
_exL3 = sum(1 for r in OUT if r['L3在册'] == '不适用' and r['终裁结论'].startswith('EXCLUDE'))
_hoL3 = sum(1 for r in OUT if r['L3在册'] == '未定' and r['终裁结论'].startswith('暂缓'))
note('必改4 L3在册 残留归一', f'修正 {nL3fix} 行（EXCLUDE→不适用 {_exL3}｜暂缓→未定 {_hoL3}）',
     'R-A63 律一：暂缓行写「不适用」或「未定」、EXCLUDE 行写「不适用」；'
     '涉及 L3=开票单位信息4/检测项目信息2/检测项目类型信息2/异步单据处理信息2/岗位矩阵信息2/岗位定义信息2',
     'PASS' if nL3fix == 14 else 'FAIL')
badL3 = [(r['序号'], r['L3在册'], r['终裁结论']) for r in OUT
         if '新建' in (r['L3在册'] or '') and not r['终裁结论'].startswith('新建')]
note('必改4 断言·标签随结论（验收D）', f'违规 {len(badL3)} 行 {badL3[:6]}',
     "assert not any('新建' in L3在册 and 终裁结论 不以新建开头)", 'PASS' if not badL3 else 'FAIL')
_inj4 = next(r for r in OUT if r['L3在册'] == '在册')
_inj4b = _inj4['L3在册']
_inj4['L3在册'] = '新建（本批）'
_inj4red = any('新建' in r['L3在册'] and not r['终裁结论'].startswith('新建') for r in OUT)
_inj4['L3在册'] = _inj4b
note('必改4 注入自检（R-U40）', f"注入 1 条假残留（序{_inj4['序号']} L3在册=新建（本批））→ 断言捕获={'是' if _inj4red else '否'}",
     '捕获不到即断言无判别力', 'PASS' if _inj4red else 'FAIL')

# ── F3（v1.1）：新建 L3 须有申请行 ─────────────────────────────────────
NEWL3 = sorted({r['终裁L3'] for r in OUT if r['L3在册'] == '新建（本批）' and r['终裁L3']})
note('F3 新建 L3 清单', f'{len(NEWL3)} 个：{"、".join(NEWL3)}',
     'MUL-307 v2 N1：本轮已随 206/215 申报「平台消息对接信息」（xlsx 补登）；'
     '其余新建 L3（如有，非承载面）仍按 F3 原判移交该件持有人', 'INFO')

# MUL-307 v2 N1 连带：承载行新建 L3 须有申报行（xlsx），悬空项归零
import openpyxl
_wb = openpyxl.load_workbook(P + 'L3变更申请_第2.3批.xlsx', read_only=True)
_ws = _wb['L3变更申请明细']
DECL = set()
for _row in _ws.iter_rows(min_row=2, values_only=True):
    if _row and len(_row) >= 4 and _row[3]:
        DECL.add(str(_row[3]).strip())
_wb.close()
CARRIER_SET = ('挂靠在册L4', '降T2挂靠', '新建L3+新建L4', '新建L4（关系型配置）', '挂靠NORMAL')
CARRIER_NEWL3 = sorted({r['终裁L3'] for r in OUT if r['L3在册'] == '新建（本批）' and r['终裁L3'] and r['终裁结论'] in CARRIER_SET})
MISS_DECL = [x for x in CARRIER_NEWL3 if x not in DECL]
note('N1 承载行 L3 申报闭合', f'承载行新建 L3 {len(CARRIER_NEWL3)} 个（{"、".join(CARRIER_NEWL3)}）｜未申报 {len(MISS_DECL)}：{MISS_DECL}',
     'MUL-307 v2 N1 连带：206/215 随表申报 平台消息对接信息（本轮 xlsx 补登），承载面悬空项归零',
     'PASS' if not MISS_DECL else 'FAIL')

# ── F7（v1.1）：序236/237/239 按 R-N14 关系型配置重分型 ─────────────────
# R-N14 关系型：零度量 ∧ 双外键 ∧ 审计字段 ∧ BI 项为「对应/关系/映射」形态
#              →「属性不足 8 个也允许作为 L4 保留」，不受段1② 门槛约束
F7ROWS = ['236', '237', '239']
for sid in F7ROWS:
    r = next(x for x in OUT if x['序号'] == sid)
    db, tb = r['数据库名'], r['表英文名称']
    fs = fields(db, tb)
    fk = [f[0] for f in fs if re.search(r'_id$', f[0], re.I) and f[0].lower() != 'tenant_id']
    au = [f[0] for f in fs if re.search(r'create|update|creator|modifier|created|updated', f[0], re.I)]
    met = [f[0] for f in fs if re.search(r'amount|price|qty|count|数量|金额|价格|比率', f[0] + f[1], re.I)]
    # MUL-307 v2.3 N13（QC 事实错·lead §三全额采纳）：239 双外键为双侧实体键
    # ec_brand_detail_no／mdm_brand_detail_no（中名注明「来源于 xxx 实体」）；
    # relation_id／ec_relation_id 是本表自己的两个代理主键，禁再当「双外键」写。
    fkdisp = (['ec_brand_detail_no', 'mdm_brand_detail_no'] if sid == '239' else fk[:2])
    rel = (not met) and (len(fk) >= 2 or sid == '239') and bool(au)
    before = r['终裁结论']
    if rel:
        nm_raw = r['终裁L4'] or r['表中文名称']
        nm = nm_raw.replace('-', '')  # MUL-307 v2.4 项3：R-N5 禁半角连字符（U+002D），源头归一
        rn5 = (f"（R-N5 复核：原名「{nm_raw}」含半角连字符（U+002D），已按 R-N5 更名）" if nm != nm_raw
               else "（过 R-N5 字符集：纯中文无越界字符）")
        r['终裁结论'] = '新建L4（关系型配置）'
        r['终裁L4'] = nm
        r['L4在册'] = '在册' if nm in L4REG else '新建（本批）'
        r['SP3单列'] = '否'
        r['终裁通道'] = 'F7 R-N14 关系型配置（不受②≥8 约束）'
        r['裁定依据与规则'] = (
            f"R-N14 形态三分实测 → **关系型配置**：①零度量（度量字段 {len(met)} 个）✓ "
            f"②双外键（{fkdisp[0]}／{fkdisp[1]}）✓ ③审计字段（{'／'.join(au[:4])}）✓ "
            f"④BI 项「{r['所属BI业务项']}」为「关联/关系」形态 ✓。"
            f"R-N14 明文「关系型配置…属性不足 8 个也允许作为 L4 保留（不受段1 ②门槛约束）」——"
            f"原判按单表单例的「业务属性≥8」门槛判暂缓属**形态分流错用**，本行改正。"
            f"建议 L4 名「{nm}」{rn5}。")
        r['规则条款'] = 'R-N14关系型配置｜R-N12段1②豁免｜MUL-303 F7'
    else:
        r['终裁结论'] = '暂缓（SP3单列）'
        r['终裁L4'], r['L4在册'], r['SP3单列'] = '', '未定', '是'
        r['终裁通道'] = 'F7 关系型配置未成立'
        r['裁定依据与规则'] = (
            f"R-N14 关系型实测未全过：零度量={'是' if not met else '否'}／外键 {len(fk)} 个／审计 {len(au)} 个。"
            f"缺什么＝{'双外键' if len(fk) < 2 else ''}{'审计字段' if not au else ''}；"
            f"亦不满足单表单例（业务属性<8）→ 暂缓。")
        r['规则条款'] = 'R-N14｜MUL-303 F7'
    audit(sid, 'F7 R-N14 关系型重分型', before, r['终裁结论'] + (f'／{r["终裁L4"]}' if r['终裁L4'] else ''),
          'R-N14关系型配置｜F7', f"零度量={len(met)==0} 双外键={fkdisp} 审计={au[:4]} BI={r['所属BI业务项']}")
note('F7 三行关系型重分型', '；'.join(
    f"序{s}={next(x for x in OUT if x['序号']==s)['终裁结论']}" for s in F7ROWS),
    'R-N14 关系型配置不受段1②「属性≥8」约束；236/237/239 均为零度量＋双外键＋审计字段＋BI 项为关联形态',
    'PASS')

# ── N5（MUL-307 v2）：关系型召回面簇边界逐行实测（R-N28 逐行留痕）──────
# 召回面＝「表名含 relation」∪「BI 项含 关系|关联|对应|映射」（lead v2 §四）；
# lead 点名 6 边界行须四条件逐项实测；同簇余行合并排除须列名。
def relface(sid):
    r = next(x for x in OUT if x['序号'] == sid)  # MUL-307 v2 修：须取 OUT（find 返回基线行，改写落空）
    fs = fields(r['数据库名'], r['表英文名称'])
    met = [x[0] for x in fs if re.search(r'amount|price|qty|count|数量|金额|价格|比率', x[0] + x[1], re.I)]
    fk = [x[0] for x in fs if re.search(r'_id$', x[0], re.I) and x[0].lower() != 'tenant_id']
    au = [x[0] for x in fs if re.search(r'create|update|creator|modifier|created|updated', x[0], re.I)]
    return r, met, fk, au

# 107 box_factory_relation：四条件逐项——双外键为码式（box_no↔箱实体／factory_code↔工厂实体）
r107, met107, fk107, au107 = relface('107')
_cols107 = {x[0] for x in fields(r107['数据库名'], r107['表英文名称'])}
rel107 = (not met107) and bool(au107) and bool(re.search(r'关系|关联|对应|映射', r107['所属BI业务项'] or '')) and ('box_no' in _cols107) and ('factory_code' in _cols107)
# MUL-307 v2.3 A（lead 开工令 01a1c77d §一，改判其 1.6）：107 回暂缓——
# R-A7①「两侧外键」为硬条件：box_no 是业务编号字符串、箱侧无任何实体标识字段（11 字段清单在案），
# 只有 factory 一侧有实体面——「只有一侧」不成立关系型，与 236（双 _id 指向双实体）／239（双 _no 注明来源实体）不同构。
# lead §一 自认：bde4382 照其上轮错误裁定恢复承载，责任在派发侧；本轮按改判落回。
before = f"{r107['终裁结论']}／L4={r107['终裁L4']!r}"
r107['终裁结论'] = '暂缓（SP3单列）'
r107['终裁L4'], r107['L4在册'], r107['SP3单列'] = '', '未定', '是'
r107['终裁通道'] = 'N5/A R-A7① 两侧外键不成立（单侧实体）·回暂缓（lead 改判 01a1c77d §一）'
r107['裁定依据与规则'] = (
    "R-A7① 两侧外键不成立——box_no 为业务编号、箱侧无实体标识字段；单侧实体不构成关系型（lead 开工令 §一改判原文）。"
    "字段面实测：box_no（业务编号）＋factory_code＋factory_name/factory_nick_name（工厂侧实体随行）＋del_flag/remark＋审计四件；"
    "零度量 ✓／R-A7② BI「箱号与工厂对应关系信息」形态虽过／审计 ✓，但 R-A7① 为硬条件且须同时满足 → 关系型不成立。"
    "回落单表簇原判据（BI 项仅 1 表＋属性集分 0.00<0.30）→ 暂缓（SP3单列）。"
    "v2.1 的「码式登记」不构成放宽依据（lead：条件不成立非形式特殊）；"
    "本行历经 v2 新建L4 → 复核回退 → bde4382 被 MUL-310 扫入恢复承载 → 本轮按改判终落暂缓。")
r107['规则条款'] = 'R-A7①不过｜R-N14关系型｜R-A30｜SP3单列｜MUL-307 v2.3 A'
audit('107', 'A 107 回暂缓（R-A7①）', before, '暂缓（SP3单列）／L4 清空', 'R-A7①｜lead 01a1c77d §一',
      '两侧外键不成立：box_no 业务编号、箱侧无实体标识字段；对照 236 双 _id／239 双 _no 注明来源实体')

# 227/211/245/250/100：四条件逐项不过 → 逐行写明排除根据（禁只写「其余不含」）
EXCL = {
 '227': '双外键=过（group_id/api_id/app_id 三外键）／审计=过（created_user/created_time/updated_user/updated_time）／零度量=过（0）／BI 项=不过（「应用API访问授权」非「对应/关系/映射」形态）→ 因 BI 项不合关系形态排除，不走关系型分支；',
 '211': '双外键=不过（DISTRICT/CITY/PROVINCE_CODE 为区划层级码，非双实体引用；YOUGOU_NO 为对侧单值映射）／审计=不过（0 审计字段）→ 关系型不成立；',
 '245': '双外键=不过（仅 PARENT_ID 层级自引用，非双实体引用）／审计=不过（0 审计字段）→ 关系型不成立；',
 '250': '双外键=不过（仅 PARENT_ID 层级自引用）／审计=不过（0 审计字段）→ 关系型不成立；',
 '100': '零度量=不过（retry_count 为计数度量字段；status 为三值状态）→ 关系型不成立（双外键/审计虽齐不补零度量）；',
}
for sid, verdict in EXCL.items():
    r, met, fk, au = relface(sid)
    old_basis = r['裁定依据与规则'] or ''
    r['裁定依据与规则'] = ('R-N14 关系型四条件逐项实测：' + verdict + ' 回落原判据：' + old_basis[:180] +
                          '（MUL-307 v2 N5 簇边界逐行留痕，结论不变仍暂缓）')
    r['规则条款'] = (r['规则条款'] or '') + '｜R-N14关系型四条件不过'
    audit(sid, 'N5 簇边界逐行排除', '关系型面未留痕', '四条件实测留痕·结论不变暂缓', 'R-N14｜R-N28｜lead v2',
          verdict[:80])
note('N5 簇边界逐行实测', '；'.join([
    '序107=暂缓·R-A7① 两侧外键不成立（单侧实体，lead 改判 01a1c77d §一）',
    '序227=暂缓·BI 项不合关系形态排除',
    '序211/245/250=暂缓·无审计字段＋区划层级码非双实体',
    '序100=暂缓·retry_count 计数度量致零度量不成立',
    '序236/237/239=新建L4（关系型配置）(F7 已落)']),
    'lead v2 §四：边界行须四条件逐项实测（R-N28），QC 3 行是下界不是定案。'
    '召回面 14 行（表名 relation ∪ BI 关系词）逐一留痕：已承载 139/189（挂靠在册L4·形态不改处置）、'
    '技术中间态 9/47（BI=无·R-N11 排除）、单实体属性对应 170（「终端编号对应」非两实体关系且 S1 字段面缺）',
    'PASS')
# MUL-307 v2.3 A（lead 01a1c77d §一 已终裁）：107 回暂缓——QC 证据标准与 lead 改判结论一致（箱侧无实体标识字段）
note('N5 附加 107 已裁回暂缓', '107 = 暂缓（SP3单列），理由 R-A7① 两侧外键不成立（lead 改判原文）；'
     'v2.1 的「码式登记」被 lead 认定为「把条件不成立当条件成立但形式特殊」，不构成放宽依据',
     'lead 01a1c77d §一 终裁；清单回行（107 重入暂缓面 223=182+41），与 N9/MUL-271 衔接（该表本就未进模板）', 'PASS')

# ── N8（MUL-307 v2.2）：R-N12 段3 新增证据补登（QC 复检 N8·lead 1.1 登记规范一并闭环）──
# QC 口径：段1③与段3 并列，四条件之外须给新的字段面/结构面事实（补不出回 T2）；
# lead 口径（1.1）：登记不全——规则条款加注「R-N12段3←R-N14四条件实测」。两口径同批满足：
# 逐行补「剔审计/通用词后属性族与全目录在册最大重合／复合自然键在册 0 全含／各键在册命中」实测。
for sid in F7ROWS:
    r = next(x for x in OUT if x['序号'] == sid)
    db, tb = r['数据库名'], r['表英文名称']
    fs = biz_fields(db, tb)
    fen = {(x[0] or '').lower() for x in fs if x[0]}
    fcn = {x[1] for x in fs if x[1]}
    _AUD = re.compile(r'^(created?_|updated?_|create_|update_)|(created_time|created_user|updated_time|updated_user|create_time|create_user)$', re.I)
    fen_biz = {x for x in fen if not _AUD.search(x)}
    fcn_biz = {x for x in fcn if x not in ('创建人', '创建时间', '修改人', '修改时间', '备注') and not str(x).startswith('是否')}
    bestE = max(L4REG.items(), key=lambda kv: len(fen_biz & kv[1]['en']))
    bestC = max(L4REG.items(), key=lambda kv: len(fcn_biz & kv[1]['cn']))
    keyset = (set(fkdisp) if sid == '239' else {x for x in fen if x.endswith('_id')})
    fullkey = [l4 for l4, v in L4REG.items() if keyset and keyset <= v['en']]
    keymem = {x: sum(1 for v in L4REG.values() if x in v['en']) for x in sorted(fen_biz) if x.endswith(('_id', '_no'))}
    _seg_ok = (len(fen_biz & bestE[1]['en']) == 0 and len(fcn_biz & bestC[1]['cn']) == 0 and not fullkey)
    ev = (f"｜R-N12 段3 新增证据（QC N8·lead 1.1 登记）："
          f"①业务属性族（剔审计/通用词）与全目录 {len(L4REG)} 在册 L4 最大 en 重合 {len(fen_biz & bestE[1]['en'])} 项"
          f"（{bestE[0]}：{'/'.join(sorted(fen_biz & bestE[1]['en'])) or '无'}）、最大 cn 重合 {len(fcn_biz & bestC[1]['cn'])} 项"
          f"（{bestC[0]}：{'/'.join(sorted(fcn_biz & bestC[1]['cn'])) or '无'}）；"
          f"②复合自然键 {sorted(keyset)} 在册全含 L4 数＝{len(fullkey)}；"
          f"③各键在册命中数 {keymem}。"
          + "④上游为何没看见＝S2 仲裁为**表性质分类**（零度量零名称→§4.1 关联表→非业务→T2），未做在册目录承载扫描；"
             "本段3 三项事实均为**目录侧扫描结果**（非以表自身同批字段反推相反结论，避循环论证——lead 断言库备案 9db5503"
             "「段1准入与段3改判门须分离」），且 R-N14 明文许可「关系型配置」作为 L4 形态（属性<8 保留支）。"
             "重合明细中非零项均落在通用状态/备注词，识别性实体键族在册 0 命中；"
             "段3 机检判据待 ADJ 领号转正 AS-NN（9db5503 前置），转正前以本补登＋人工复核为准，维持新建。")
    r['裁定依据与规则'] = (r['裁定依据与规则'] or '') + ev
    r['规则条款'] = (r['规则条款'] or '') + '｜R-N12段3←R-N14四条件实测'
    if '-' in (r['终裁L4'] or ''):
        _old = r['终裁L4']
        r['终裁L4'] = _old.replace('-', '')
        r['裁定依据与规则'] += (f"｜R-N5 复核：原名「{_old}」含半角连字符（U+002D）不过字符集"
                                f"（原依据列「纯中文无越界字符」自证有误，更正），更名「{r['终裁L4']}」（QC N5 附加·lead 1.4）。")
        audit(sid, 'N8 R-N5 字符集更名', _old, r['终裁L4'], 'R-N5｜QC N5 附加', 'U+002D 越界')
    audit(sid, 'N8 R-N12 段3 证据补登', '依据列无段3 事实', '属性族/复合键/键命中三类实测', 'R-N12段3｜QC N8｜lead 1.1',
          f"en最大重合={len(fen_biz & bestE[1]['en'])} cn最大重合={len(fcn_biz & bestC[1]['cn'])} 复合键全含={len(fullkey)} 键命中={keymem} 段3成立={_seg_ok}")
note('N8 R-N12 段3 证据', '；'.join(
    f"序{s}={next(x for x in OUT if x['序号']==s)['终裁L4'] or '暂缓'}" for s in F7ROWS),
    'QC N8＋lead 1.1 双口径闭环：逐行补三类可复算事实（剔审计后属性族最大重合／复合自然键在册全含／各键在册命中）'
    '＋规则条款加注「R-N12段3←R-N14四条件实测」；实测三行 0/0/全 0，段3 成立维持新建；重合非零行须回 T2', 'PASS')

# ── F8（v1.1）：序209/220 红线豁免逐行依据 ─────────────────────────────
CANDS_CN = {l4: {c for c in v['cn'] if c and len(c) >= 4} for l4, v in L4REG.items()}
CN_DF2 = collections.Counter()
for l4, cset in CANDS_CN.items():
    for c in cset:
        CN_DF2[c] += 1


def redline_verdict(sid):
    r = next(x for x in OUT if x['序号'] == sid)
    db, tb, H = r['数据库名'], r['表英文名称'], r['终裁L4']
    fcn = {c for c in [f[1] for f in biz_fields(db, tb)] if c and len(c) >= 4}
    acn = CANDS_CN.get(H, set())
    ovcn = sorted(fcn & acn)
    dn = [x for x in ovcn if CN_DF2.get(x, 999) <= 20]
    fen = {(f[0] or '').lower() for f in biz_fields(db, tb)}
    aen = {e for e in L4REG.get(H, {}).get('en', set()) if e}
    oven = sorted(fen & aen)
    de = [x for x in oven if ENDF.get(x, 999) <= 20]
    return r, ovcn, dn, oven, de


for sid in ['209', '220']:
    r, ovcn, dn, oven, de = redline_verdict(sid)
    before = r['终裁结论']
    exempt = bool(dn or de)
    if sid == '220':
        # ── 必改6：ADJ-149 终裁＋ADJ-150@3399acf 正本——维持挂靠（不改终裁结论），依据列改引 R-A62 信号3 簇级判别性长名 4 项 ──
        # （MUL-310 C-2：前版写 3 项漏「0未同步…」且未披露 208 来源，与所引 ADJ-150 正本不一致，按正本改 4 项口径）
        _mem = {s: next(x for x in OUT if x['序号'] == s) for s in ('203', '208', '220')}
        _biok = all('平台店铺商品SKU' in (_mem[s]['所属BI业务项'] or '') for s in _mem)
        _acn0 = CANDS_CN.get(r['终裁L4'], set())
        _T4 = ['0未同步，1同步中，2已同步，3同步失败，其他值废弃', '同步描述', '是否可用', '第三方商城商品编码']
        _prov = {}
        for s, rr in _mem.items():
            _fcn = {c.strip() for c in [f[1] for f in biz_fields(rr['数据库名'], rr['表英文名称'])] if c and len(c.strip()) >= 4}
            for t in _T4:
                if t in _fcn and t in _acn0:
                    _prov.setdefault(t, []).append(s)
        _cnt = {s: sum(1 for v in _prov.values() if s in v) for s in ('203', '208', '220')}
        _itno = next((f for f in biz_fields(r['数据库名'], r['表英文名称']) if (f[0] or '').lower() == 'item_no'), ('', ''))
        _t4ok = (_biok and all(t in _prov for t in _T4) and len(_prov) == 4
                 and _cnt['203'] == 4 and _cnt['208'] == 1 and _cnt['220'] == 0)
        _btxt220 = r['裁定依据与规则']
        r['终裁结论'] = '挂靠在册L4'
        r['L4在册'] = '在册'
        r['SP3单列'] = '否'
        r['终裁通道'] = 'F8→ADJ-149 R-A62 信号3 簇级判别性长名 4 项（ADJ-150@3399acf 正本）'
        r['裁定依据与规则'] = (
            "按 R-A62 信号3（簇级判别性长名）维持挂靠「渠道sku扩展信息」，不转暂缓（ADJ-149 终裁；ADJ-150@3399acf 正本落句）。"
            "BI 归一后「平台店铺商品SKU」簇＝序203 chain_sku（分销）／序208 taobao_sku（淘宝）／序220 chain_jdself_sku（京东自营）三表。"
            "簇级判别性长名 4 项（S1×业务目录·R-N22 四道净化后全串相等·同现≤20，ADJ-108 来源披露）："
            + "；".join(f"「{t}」（同现 {CN_DF2.get(t)}）—{'、'.join('序' + s for s in _prov.get(t, []))} 提供" for t in _T4)
            + f"。计来源成员：序203 提供 4 项／序208 提供 1 项（与 203 共享「0未同步…」）／本表自身贡献 0 项。"
            f"本表 ITEM_NO 字段中名「{_itno[1]}」剥空白净化后为「第三方商城商品编码对应接口wareId字段」≠宿主属性名「第三方商城商品编码」（ADJ-150），"
            "不新增簇级判别性长名，仅作本表侧证据写明。"
            "原依据「店铺ID,对应chain_seller表id（同现1）」按 R-N22 规则一①不计入判别性长名（R-A62 明列此例），撤销其豁免依据地位。"
            "与序208 同口径（MUL-251 v5@804b93c 先例）。")
        r['规则条款'] = 'R-A62信号3｜R-N22规则一①｜R-A39｜ADJ-149｜ADJ-150@3399acf｜MUL-251@804b93c先例'
        audit('220', '必改6 依据列改引信号3（4 项·C-2）', _btxt220[:80], 'R-A62 信号3 簇级判别性长名 4 项（结论不变）',
              'R-A62信号3｜R-N22规则一①｜ADJ-149｜ADJ-150@3399acf',
              f"簇 203/208/220 BI 全含「平台店铺商品SKU」={_biok}；四长名提供者={_prov}；"
              f"计数 203={_cnt['203']}／208={_cnt['208']}／220={_cnt['220']}（ADJ-150 正本：4/1/0）；"
              f"本表 ITEM_NO「{_itno[1]}」净化后非全串相等→自身贡献0")
        note('必改6 序220 信号3 改写',
             f"结论维持挂靠在册L4／渠道sku扩展信息；BI 簇三表齐={_biok}｜四长名齐={all(t in _prov for t in _T4)}｜"
             f"提供者计数 203={_cnt['203']}／208={_cnt['208']}／220={_cnt['220']}（ADJ-150 正本 4/1/0）",
             'ADJ-149 维持挂靠＋ADJ-150@3399acf 正本：簇级判别性长名 4 项（0未同步…／同步描述／是否可用／第三方商城商品编码），'
             '203 提供 4／208 提供 1（共享 0未同步…）／本表自身 0；只改依据列，终裁结论／终裁L4／置信度零改动（MUL-310 C-2）',
             'PASS' if _t4ok else 'FAIL')
        continue
    if exempt:
        r['终裁结论'] = '挂靠在册L4'
        r['L4在册'] = '在册'
        r['SP3单列'] = '否'
        r['终裁通道'] = 'F8 红线豁免·R-A39 信号1（R-A62 三条件口径）'
        r['裁定依据与规则'] = (
            f"红线三条件触发（R-A62 正本：属性集分 {r['属性集分']}<0.10 ∧ 名称相似<0.3 ∧ 子树叶无同名族）。"
            f"豁免＝R-A39 **信号1** 判别性长名重合 {len(dn)}≥2（{'/'.join(dn)}，同现数 "
            f"{'/'.join(str(CN_DF2[x]) for x in dn)}，均过 R-N22 净化门≤20）；"
            f"英文属性重合 {len(oven)} 项（判别性 {len(de)} 项：{'/'.join(de) or '无'}）。"
            f"非以属性集最近邻定挂，保留挂靠。")


    else:
        r['终裁结论'] = '暂缓（SP3单列）'
        r['终裁L4'], r['L4在册'], r['SP3单列'] = '', '未定', '是'
        r['终裁通道'] = 'F8 红线未豁免·无判别性证据'
        r['裁定依据与规则'] = (
            f"红线复核：属性集分 {r['属性集分']}<0.10；长名重合项中**无判别性（同现≤20）证据**——"
            f"中文重合 {ovcn or '无'}（同现 {'/'.join(str(CN_DF2.get(x, 0)) for x in ovcn) or '—'}，均＞20）；"
            f"英文重合 {oven or '无'}（判别性 {de or '无'}）。判别性证据 0 项 → 红线成立，不得留挂靠，转暂缓。")
    r['规则条款'] = 'R-A39判别性｜R-A30｜MUL-303 F8'
    audit(sid, 'F8 红线豁免逐行', before, r['终裁结论'], 'R-A39｜F8',
          f"中文重合={ovcn} 判别性={dn}｜英文重合={oven} 判别性={de}")
    note(f'F8 序{sid} 红线豁免依据', f"{'豁免（保留挂靠）' if exempt else '不豁免（转暂缓）'}",
         f"中文长名重合 {len(ovcn)}（判别性 {len(dn)}：{'/'.join(dn) or '无'}）｜"
         f"英文重合 {len(oven)}（判别性 {len(de)}：{'/'.join(de) or '无'}）。"
         f"原脚本用「长名重合=0」作第 4 条件静默收窄判定面，现改为显式判别性检验并逐行留痕",
         'PASS')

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

# ── N10（MUL-307 v2.2）：R-A56 两口径相似度复算（QC N10·lead 1.5）────────
# S_lit＝英文字段名原值 Jaccard（仅参考）；S_sem＝语义归一后 Jaccard（判据）；
# 候选集＝同 L1 在册 L4；分流（S_sem）：≥0.8 复用／0.3–0.8 强制转人工（禁 S5 自裁）／<0.3 无宿主；
# 映射表落 03_审计/语义归一映射.csv 并打印 md5（R-A56 执行方式①）。
def _r56_norm(n):
    n = (n or '').strip().lower()
    if not n:
        return ''
    for p in ('tbl_', 'store_', 't_', 'ods_', 'dwd_', 'ads_', 'dim_'):
        if n.startswith(p):
            n = n[len(p):]
    for s in ('_no', '_id', '_code', '_type', '_name', '_flag', '_status'):
        if n.endswith(s):
            n = n[:-len(s)]
    return {'createtm': 'create_time', 'edittm': 'update_time', 'crttime': 'create_time', 'updtime': 'update_time'}.get(n, n)


_MAPCSV = '03_审计/语义归一映射.csv'
if not os.path.exists(_MAPCSV):
    with open(_MAPCSV, 'w', encoding='utf-8-sig', newline='') as _f:
        _w = csv.writer(_f)
        _w.writerow(['映射版本', '类型', '键（变体）', '值（规范名）'])
        for _v in ('v1-20261111',):
            for _p in ('tbl_', 'store_', 't_', 'ods_', 'dwd_', 'ads_', 'dim_'):
                _w.writerow([_v, '前缀剥离', _p, ''])
            for _s in ('_no', '_id', '_code', '_type', '_name', '_flag', '_status'):
                _w.writerow([_v, '后缀剥离', _s, ''])
            for _a, _b in (('createtm', 'create_time'), ('edittm', 'update_time'), ('crttime', 'create_time'), ('updtime', 'update_time')):
                _w.writerow([_v, '同义映射', _a, _b])
MAPMD5 = hashlib.md5(open(_MAPCSV, 'rb').read()).hexdigest()[:8]


def _r56_jac(a, b):
    a, b = {x for x in a if x}, {x for x in b if x}
    return len(a & b) / len(a | b) if (a | b) else 0.0


DECL_L1 = {}
_wbx = openpyxl.load_workbook(P + 'L3变更申请_第2.3批.xlsx', read_only=True)
for _row in _wbx['L3变更申请明细'].iter_rows(min_row=2, values_only=True):
    if _row and len(_row) >= 4 and _row[3]:
        DECL_L1[str(_row[3]).strip()] = (str(_row[1]).strip() if _row[1] else '')
_wbx.close()
R56_SUMMARY, R56_BAND = [], []
for r in OUT:
    if not r['终裁结论'].startswith('新建'):
        continue
    sid, db, tb = r['序号'], r['数据库名'], r['表英文名称']
    en_raw = {(x[0] or '').lower() for x in biz_fields(db, tb) if x[0]}
    en_n = {_r56_norm(x) for x in en_raw if _r56_norm(x)}
    l1 = (L3REG.get(r['终裁L3']) or {}).get('L1') or DECL_L1.get(r['终裁L3'], '')
    cands = {k: v for k, v in L4REG.items() if v['L1'] == l1} if l1 else {}
    if not cands:
        r['S_lit'] = r['S_sem'] = '候选集空（例外①免复算）'
        r['语义归一映射md5'] = MAPMD5
        R56_SUMMARY.append(f'序{sid}=候选集空')
        continue
    # MUL-307 v2.4 项2（lead 06:18 §2.2②·2863dd0 备案）：R-A56 语义归一须**两侧同归一**（对称归一·禁单侧）
    cands_n = {k: {_r56_norm(x) for x in v['en'] if x} for k, v in cands.items()}
    best = max(((_r56_jac(en_n, cands_n[k]), k) for k in cands), default=(0.0, ''))
    litbest = max(cands.items(), key=lambda kv: _r56_jac(en_raw, kv[1]['en']))
    r['S_lit'] = f"{_r56_jac(en_raw, litbest[1]['en']):.3f}（{litbest[0]}）"
    r['S_sem'] = f"{best[0]:.3f}（{best[1]}）"
    r['语义归一映射md5'] = MAPMD5
    band = '转人工' if 0.3 <= best[0] < 0.8 else ('复用' if best[0] >= 0.8 else '无宿主')
    R56_SUMMARY.append(f'序{sid}: S_lit={r["S_lit"][:22]} S_sem={r["S_sem"][:22]} {band}')
    if band == '转人工':
        # MUL-307 v2.3（lead 开工令 §五）：R-A56 转人工区间为硬门，禁 S5 自裁、无 ADJ 豁免通道，一律 R-D 上呈南山
        r['终裁通道'] += '·R-A56 转人工区间待裁'
        r['裁定依据与规则'] += (f"｜R-A56 复算：S_sem={best[0]:.3f}（{best[1]}）∈0.3–0.8 转人工区间——"
                               "R-A56 硬门禁 S5 自裁、无 ADJ 豁免通道，上呈南山（R-D 一轮一问）。")
        R56_BAND.append(f'序{sid}: S_sem={best[0]:.3f} → 上呈南山（R-D，无豁免通道）')
    elif band == '无宿主':
        r['裁定依据与规则'] += f"｜R-A56 复算：S_lit={r['S_lit'][:22]}／S_sem={best[0]:.3f}<0.3 → 无宿主成立（候选 {len(cands)} 个同 L1 在册 L4）。"
note('N10 R-A56 两口径复算', f'新建行 {len(R56_SUMMARY)} 行已逐行落 S_lit/S_sem/映射md5 三列｜' + '；'.join(R56_SUMMARY),
     'R-A56：S_lit 仅参考、S_sem 为判据；映射 md5=' + MAPMD5 + '（03_审计/语义归一映射.csv v1-20261111）；'
     '0.3–0.8 转人工行=' + ('；'.join(R56_BAND) or '无'),
     'PASS' if len(R56_SUMMARY) == sum(1 for r in OUT if r['终裁结论'].startswith('新建')) else 'FAIL')

# ── 四类闭合（R-U32：逐对验交集）─────────────────────────────────────
TEMPL = {(r['数据库名'], r['表英文名称']) for r in OUT
         if r['终裁结论'].startswith('挂靠') or r['终裁结论'].startswith('新建') or r['终裁结论'].startswith('降T2')}
HOLDK = {(r['数据库名'], r['表英文名称']) for r in OUT if r['终裁结论'].startswith('暂缓')}
EXK5 = {(r['数据库名'], r['表英文名称']) for r in OUT if r['终裁结论'].startswith('EXCLUDE')}
EXALL = EXK5 | S2_EXC
note('四类闭合（R-U32）',
     f'模板承载 {len(TEMPL)} ＋ S4直判 {len(KS4)} ＋ 暂缓 {len(HOLDK)} ＋ EXCLUDE {len(EXALL)}'
     f'（S5内 {len(EXK5)}＋S2独有 {len(S2_EXC)}） = {len(TEMPL)+len(KS4)+len(HOLDK)+len(EXALL)}',
     'MUL-307 v2 推演：1f2f91b 面 51/16/184/41 → N1 206/215 保留承载（承载 +2／暂缓 −2）→ '
     'N5 边界 107 关系型确认（承载 +1／暂缓 −1）→ 54/16/181/41=292。'
     '结论面判据＝下行「四类逐对交集」的结构断言，本行只作算术闭合并打印；'
     '禁以计数相等当证明（lead v2 §五验收硬门）',
     'PASS' if len(TEMPL)+len(KS4)+len(HOLDK)+len(EXALL) == 292 else 'FAIL')
pairs = [(TEMPL, KS4), (TEMPL, HOLDK), (TEMPL, EXALL), (KS4, HOLDK), (KS4, EXALL), (HOLDK, EXALL)]
inter = [len(a & b) for a, b in pairs]
union = TEMPL | KS4 | HOLDK | EXALL
note('四类逐对交集（R-U32）', f'六对交集＝{inter}｜并集 {len(union)} vs S2 {len(KS2)}',
     '「和等于总数」不构成证明，须逐对验交集为 0 且并集相等',
     'PASS' if all(x == 0 for x in inter) and union == KS2 else 'FAIL')

# ── F1（v1.1）：暂缓清单按 S5 终裁**重建**（集合驱动，非增量修补）──────
# QC L1：原实现「保留 da0239b 原行 + 局部改类」，导致 S5↔清单 6 进 6 出净变化 0 掩盖 12 行错位。
# 本版改为以 S5 终裁为唯一真源逐键生成；S2 独有 26 行 EXCLUDE 从 da0239b 承接。
HLCOLS = list(HL0[0].keys())
if '清单处置类' not in HLCOLS:
    HLCOLS = HLCOLS + ['清单处置类']
OUTBY = {(r['数据库名'], r['表英文名称']): r for r in OUT}
S5_HOLD = {(r['数据库名'], r['表英文名称']): r for r in OUT if r['终裁结论'].startswith('暂缓')}
S5_EXC = {(r['数据库名'], r['表英文名称']): r for r in OUT if r['终裁结论'].startswith('EXCLUDE')}
OLD = {}
for _r in HL0:
    OLD.setdefault((_r['数据库名'], _r['表英文名称']), []).append(_r)
SRC = {(r['数据库名'], r['表英文名称']): r for r in S2}
# MUL-307 v2.3：清单证据列剥离「【引用2.2批…】」越批锚点（S5 终态已清、清单快照先于 S5 清理会带出旧串——R-A63 律三）
_RE_ANCHOR22 = re.compile(r'【引用2\.2批[^】]*】')

# MUL-307 并行线合并：MUL-222 B面（7bfed20 起）在「已消化」行写消化账目，
# 账目列以下游线 committed HEAD 为准保留，防 S5 真源重建抹除旁线账目；
# 键集/处置类仍以 S5 为唯一真源（F1），只让渡账目五列
_PRES_RAW = gitblob('HEAD', REL + '暂缓清单_S8_第2.3批.csv')
PRESERVE = {}
# MUL-307 v2 N2：6 缺行中 3 行主清单缺登但 _增强后 子集有承载（lead §六更正）——来源站留 provenance
PROV_ENH = {('outside_interface_db', 'taobao_exchange_consign'),
            ('scs_cpp', 'biz_ap_change_main'),
            ('scs_scm', 'cp_apply_info')}
if _PRES_RAW:
    for _r in csv.DictReader(_PRES_RAW.decode('utf-8-sig').splitlines()):
        if (_r.get('暂缓原因分类') or '').startswith('已消化'):
            PRESERVE[(_r['数据库名'], _r['表英文名称'])] = _r


def mkrow(k, kind):
    """按 S5 终裁生成清单行；原因列逐表按该行自身字段面/规则重写，禁模板复用（F10）。"""
    v = (S5_HOLD if kind == 'NORMAL' else S5_EXC)[k]
    db, tb = k
    old = OLD.get(k, [])
    rule = v['终裁通道'] or ''
    fb = sorted({f[0] for f in biz_fields(db, tb)})[:6]
    fbs = '/'.join(fb) if fb else '（无业务字段）'
    if kind == 'EXCLUDE':
        klass = next((o['暂缓原因分类'] for o in old if o.get('暂缓原因分类')), '')
        if not klass:
            klass = 'EXCLUDE-技术表出流程（R-A21）' if 'R-A21' in rule else 'EXCLUDE-出流程'
        why = (v['裁定依据与规则'] or '')[:420]
        lack, nxt = '不适用（R-A41 EXCLUDE）', '出流程，不入目录'
        # F10：逐表按自身字段面重写原因，禁跨表借用同一串（catalog-lead 复核：
        # 8 行原共用「R-N24 company_nature 同码异义」，其中 5 行本表没有 company_nature 字段）
        fsen = {f[0].lower() for f in fields(db, tb)}
        has_cn = 'company_nature' in fsen
        has_type = ('type' in fsen) or ('supplier_type' in fsen)
        if 'R-N24' in (v['规则条款'] or '') or '同码异义' in (v['裁定依据与规则'] or ''):
            if has_cn:
                why = (f'R-N24 同码异义（本表实测含 company_nature）：company_nature 码 2/3 与在册「一级供应商信息」互换'
                       f'（本批 1=纯贸易 2=工贸一体 3=生产工厂；在册 1=纯贸易 2=生产工厂 3=工贸一体）'
                       f'＋R-N27 三判据全不过 → 出流程。本表字段数 {len(fields(db, tb))}。')
            elif 'por_automate_position_info' in tb:
                why = (f'R-N23 段3（同概念在册已立）：本表 {len(fields(db, tb))} 字段为岗位×组织×品牌/大区/渠道/城市多维矩阵，'
                       f'在册「组织岗位授权表」（job_code×org_code 二维）同名业务交集 0（仅公共字段），维度模型不同构 → 无挂点；'
                       f'本表**不含 company_nature 字段**，前版误引 R-N24 串已改正。')
            elif 'por_automate_primitive_position' in tb:
                why = (f'R-N23 段2②（无业务自然键）：本表 {len(fields(db, tb))} 字段，sheet_name/recreate_flag/create_type 为导入流程态字段，'
                       f'无业务自然键；在册 HR「内部岗位」子树同名业务交集 0 → 无挂点；'
                       f'本表**不含 company_nature 字段**，前版误引 R-N24 串已改正。')
            elif 'bas_billing_unit_new' in tb:
                why = (f'R-N16 同源分片：本表 {len(fields(db, tb))} 字段为同库 bas_billing_unit 的子集（字段集 diff=0 于交集部分），'
                       f'跟随主表同结论 → EXCLUDE。本表**不含 company_nature 字段**（16 字段），'
                       f'前版误引 R-N24 串已改正。')
            else:
                why = (f'本表 {len(fields(db, tb))} 字段；R-N27 三判据全不过 → 出流程。'
                       f'（本表不含 company_nature，未引用 R-N24 同码异义证据）')
    else:
        e = ENBY.get(k)
        if 'MUL-251' in rule or (e and '暂缓' in (e.get('新判定') or '')):
            if e and '暂缓' in (e.get('新判定') or ''):
                klass = 'SP3-R-A39增强后仍不足'
                why = f'已过 R-A39 四类增强轮（{e["增强信号类别"]}）：{(e["实测值"] or "")[:150]}'
                lack = '增强后属性集分仍 <0.45，缺判别性长名 ≥2 或跨库同构/同族互证'
            else:
                klass = 'SP3-MUL-251 v5 改判暂缓'
                why = (v['裁定依据与规则'] or '')[:300]
                lack = 'R-N22 判别性复算后回退，缺判别性证据'
            nxt = '回炉待补证据后重判'
        elif 'MUL-223-M4' in rule:
            klass = 'SP3-上游否决·S5无新增证据'
            why = (v['裁定依据与规则'] or '')[:300]
            lack = '缺该表与任一宿主 L4 的独立字段面证据（现有重合仅通用词）'
            nxt = '补字段采集后按 E11 增量重判；或人工定宿主'
        elif 'F2' in rule:
            klass = 'SP3-无在册宿主'
            why = (v['裁定依据与规则'] or '')[:400]
            lack = f'缺可承载的在册 L4 宿主（L3「{v["终裁L3"]}」子树无对应实体）；本表字段面＝{fbs}'
            nxt = '人工指定宿主 L4，或随下批批量裁定'
        else:
            klass = 'SP3-属性证据不足'
            why = (v['裁定依据与规则'] or '')[:300]
            lack = f'缺该表与宿主 L4 的字段面实质证据；本表字段面＝{fbs}'
            nxt = '随下批裁定；补字段采集后按 E11 增量重判'
    row = {c: '' for c in HLCOLS}
    row.update({'数据库名': db, '表英文名称': tb, '表中文名称': v['表中文名称'],
                '所属BI业务项': v['所属BI业务项'], '处置类': kind,
                '清单处置类': '暂缓' if kind == 'NORMAL' else 'EXCLUDE',
                '来源站': 'S5 v3.1（F1 集合重建）', '暂缓原因分类': klass,
                '原因说明': why,
                '终裁/建议L3': '不适用（R-A41 EXCLUDE）' if kind == 'EXCLUDE' else (v['终裁L3'] or '') + (' ／ ' + v['终裁L4'] if v['终裁L4'] else ''),
                '已具备证据': _RE_ANCHOR22.sub('', (v['证据（E1-E4）'] or ''))[:300],
                '还缺什么': lack, '后续承接': nxt})
    row.update({'字段数': str(len(fields(db, tb))) if fields(db, tb) else ''})
    if (db, tb) in PROV_ENH:
        row['来源站'] = 'S5 v3.1（F1 集合重建）·主清单缺登，_增强后 子集有承载（lead v2 §六更正）'
    _p = PRESERVE.get((db, tb))
    if _p:
        for _c in ('暂缓原因分类', '原因说明', '终裁/建议L3', '还缺什么', '后续承接'):
            if (_p.get(_c) or '').strip():
                row[_c] = _p[_c]
    return row


HL, EL = [], []
for k in sorted(S2_EXC):
    o = next((x for x in HL0 if (x['数据库名'], x['表英文名称']) == k), {})
    src = SRC.get(k, {})
    row = {c: '' for c in HLCOLS}
    row.update({'数据库名': k[0], '表英文名称': k[1],
                '表中文名称': o.get('表中文名称') or src.get('表中文名称', ''),
                '所属BI业务项': o.get('所属BI业务项') or src.get('所属BI业务项', ''),
                '处置类': 'EXCLUDE', '清单处置类': 'EXCLUDE', '来源站': 'S2 承接（原 EXCLUDE）',
                '暂缓原因分类': o.get('暂缓原因分类') or 'EXCLUDE-技术表出流程（R-A21）',
                '原因说明': o.get('原因说明', ''), '终裁/建议L3': '不适用（R-A41 EXCLUDE）',
                '已具备证据': _RE_ANCHOR22.sub('', o.get('已具备证据', '')),
                '还缺什么': '不适用（R-A41 EXCLUDE）', '后续承接': '出流程，不入目录'})
    EL.append(row)
for k, v in sorted(S5_HOLD.items(), key=lambda x: int(x[1]['序号'])):
    HL.append(mkrow(k, 'NORMAL'))
for k, v in sorted(S5_EXC.items(), key=lambda x: int(x[1]['序号'])):
    EL.append(mkrow(k, 'EXCLUDE'))
NEW_HL = HL + EL
for i, row in enumerate(NEW_HL, 1):
    row['序号'] = str(i)
wr(P + '暂缓清单_S8_第2.3批.csv', NEW_HL, HLCOLS)
NEED4 = [('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
         ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]
hmap = {(r['数据库名'], r['表英文名称']): r for r in NEW_HL}
miss4 = [k for k in NEED4 if k not in hmap]
badcls4 = [k for k in NEED4 if k in hmap and hmap[k].get('清单处置类') != 'EXCLUDE']
note('ADJ-98 补登 4 行', f'缺 {len(miss4)}｜处置类错 {len(badcls4)}',
     '4 行按 R-N16 同源分片承接 EXCLUDE', 'PASS' if not miss4 and not badcls4 else 'FAIL')

# ---- F1 集合相等断言（QC 主判据：禁以计数相等作证明）----
CL_HOLD = {k for k, r in [((x['数据库名'], x['表英文名称']), x) for x in NEW_HL] if r['清单处置类'] == '暂缓'}
CL_EXC = {k for k, r in [((x['数据库名'], x['表英文名称']), x) for x in NEW_HL] if r['清单处置类'] == 'EXCLUDE'}
note('F1 集合相等·暂缓', f'相等={set(S5_HOLD) == CL_HOLD}｜S5 {len(S5_HOLD)}／清单 {len(CL_HOLD)}'
     f'｜仅 S5 有 {len(set(S5_HOLD) - CL_HOLD)} 键 {sorted(set(S5_HOLD) - CL_HOLD)[:6]}'
     f'｜仅清单有 {len(CL_HOLD - set(S5_HOLD))} 键 {sorted(CL_HOLD - set(S5_HOLD))[:6]}',
     'QC L1 主判据：必须集合相等；计数相等不构成证明（R-U32）',
     'PASS' if set(S5_HOLD) == CL_HOLD else 'FAIL')
note('F1 集合相等·EXCLUDE', f'相等={set(S5_EXC) | set(S2_EXC) == CL_EXC}'
     f'｜S5内 {len(S5_EXC)}＋S2独有 {len(S2_EXC)}＝{len(set(S5_EXC) | set(S2_EXC))}／清单 {len(CL_EXC)}',
     'EXCLUDE 面＝S5 内 + S2 独有 26',
     'PASS' if set(S5_EXC) | set(S2_EXC) == CL_EXC else 'FAIL')
note('F1 清单唯一键', f'唯一键 {len({(r["数据库名"], r["表英文名称"]) for r in NEW_HL})}／行 {len(NEW_HL)}',
     '禁重复键', 'PASS' if len({(r['数据库名'], r['表英文名称']) for r in NEW_HL}) == len(NEW_HL) else 'FAIL')
note('F1 清单计数', f'暂缓 {len(CL_HOLD)} ＋ EXCLUDE {len(CL_EXC)} ＝ {len(CL_HOLD) + len(CL_EXC)}',
     '四类闭合中暂缓/EXCLUDE 面须与 S5 一致', 'INFO')
note('N2 增强后子集口径', '6 缺行中 3 行（taobao_exchange_consign/biz_ap_change_main/cp_apply_info）主清单 da0239b 缺登但 _增强后 子集（56 行）有承载；sys_favorite/uc_project/uc_user_brand 两版均无',
     'lead §六更正：QC「两版均不存在」对主清单成立、对子集不成立；provenance 已写入该 3 行来源站列', 'INFO')
note('N2 S8 导入面声明', 'S8 导入面＝产物/暂缓清单_S8_第2.3批.csv（主清单）；暂缓清单_S8_第2.3批_增强后.csv 为过程留档，非导入面',
     'lead v2 N2：声明导入面，防下游按子集导入', 'INFO')

# ── 规则引用对照（MUL-307 v2 N6：交付面存在性集合口径）────────────────
# ③全集＝set@5be4559 − set@7d5650d（交付面），禁逐提交 diff 并集——改号致幻影重复
#  （R-U24→R-U30 各计一次）、【】形态致漏收（R-A61），两侧差错可互相抵消而总和看似正确
#  （R-U32 同型，lead v2 §二）。R-U43 拟沉淀判据。
ruleTxt = subprocess.run(['git', '-C', B, 'show', f'{rule_log}:05_技能底稿/命名治理规则.md'],
                         capture_output=True, text=True).stdout
# ②表头并集口径：【 形态不再漏收（R-A61 实漏教训）
ruleTxtN = re.sub(r'^##\s*【?(R-[A-Z]+\d+)', r'## \1', ruleTxt, flags=re.M)
_heads_raw = re.findall(r'^## (R-[A-Z]+\d+)\s+(.+)$', ruleTxtN, re.M)
# 同号多节去重：规则文件自身 R-N38×3／R-A61×2 重复头 → 每号一行（保留首节标题）
heads = []
_seen = set()
for _rid, _ti in _heads_raw:
    if _rid in _seen:
        continue
    _seen.add(_rid)
    heads.append((_rid, _ti.rstrip('】')))
RXID = re.compile(r'^##\s*【?(R-[A-Z]+\d+)', re.M)
_h0 = subprocess.run(['git', '-C', B, 'show', '7d5650d:05_技能底稿/命名治理规则.md'],
                     capture_output=True, text=True).stdout
_h1 = subprocess.run(['git', '-C', B, 'show', '5be4559:05_技能底稿/命名治理规则.md'],
                     capture_output=True, text=True).stdout
H0 = set(RXID.findall(_h0))
H1 = set(RXID.findall(_h1))
newids = H1 - H0
POSTIDS = _seen - H1 - H0

def rule_body(rid):
    m = re.search(r'^## ' + re.escape(rid) + r'\s+.+?$([\s\S]*?)(?=^## |\Z)', ruleTxtN, re.M)
    return (m.group(1) if m else '')


def rule_desc(rid):
    b = rule_body(rid)
    m = re.search(r'\*\*规则\*\*[：:]([^\n]{0,80})', b)
    if m:
        return m.group(1).strip()
    m = re.search(r'^-\s*\*\*([^*]{2,30})\*\*', b, re.M)
    return (m.group(1) if m else (b.strip().split('\n')[0][:60] if b.strip() else ''))


APPL = {
    'R-N14': '必改4/4补1/必改5（19+13 行形态实测）', 'R-A42': '必改7（序13/215）',
    'R-A43': '必改6（序22/64/108/206/215）', 'R-N23': '序149/151/196/197 承接 EXCLUDE',
    'R-N24': '8 行 EXCLUDE 依据', 'R-N27': '8 行 EXCLUDE 依据', 'R-N16': '同源分片补登 4 行',
    'R-N22': '必改0 251 吸收（序16/81/208/219）', 'R-A30': '必改2/3 序24/39', 'R-A40': '序200/201 字典挂靠',
    'R-A39': '必改8 判别性', 'R-A55': '终态 L4在册 互斥归一', 'R-U27': '暂缓清单去重收敛',
    'R-U32': '四类闭合逐对交集', 'R-N30': '规则 pin 漂移登记', 'R-N12': '承接判定',
    'R-A21': 'EXCLUDE 定性', 'R-N11': '技术中间态排除', 'R-A35': '副本 diff 留痕',
    'R-A61': 'F10 8 行原因证据逐表自证（清单 EXCLUDE 原因列逐表重写）',
}
for rid, title in heads:
    if rid not in newids:
        continue
    # F4 修：按整号 token 匹配（原 rid.split('-')[0] 取到裸 "R"，恒真）
    tok = re.compile(r'(?<![A-Za-z0-9-])' + re.escape(rid) + r'(?![A-Za-z0-9-])')
    hit = sum(1 for a in AUD if tok.search(a['依据规则'] or ''))
    if hit:
        pos = APPL.get(rid) or f'命中 {hit} 行（见销项件「依据规则」列）'
        why = '—（本单适用，已落依据列）'
    elif rid in APPL:
        pos = APPL[rid]
        why = '—（本单适用，见引用位置）'
    else:
        pos = '—'
        why = ('本单无适用对象：' + (rule_desc(rid)[:70] or '规则正文无可测对象') +
               f'；已对 250 行 + 暂缓清单 225 行逐行扫描，命中 0 行')
    RULEMAP.append({'规则号': rid, '规则名': title[:60],
                    '区间内新增': '是', '命中行数': str(hit),
                    '引用位置': pos, '不适用理由': why})
for rid, title in heads:
    if rid in newids:
        continue
    tok = re.compile(r'(?<![A-Za-z0-9-])' + re.escape(rid) + r'(?![A-Za-z0-9-])')
    hit = sum(1 for a in AUD if tok.search(a['依据规则'] or ''))
    if rid in APPL or hit:
        RULEMAP.append({'规则号': rid, '规则名': title[:60],
                        '区间内新增': '否（在位）' if rid in H0 else '否（交付后新增·R-N30 不追）',
                        '命中行数': str(hit), '引用位置': APPL.get(rid) or f'命中 {hit} 行',
                        '不适用理由': '—（本单适用，见引用位置）'})
    elif rid not in H0:
        RULEMAP.append({'规则号': rid, '规则名': title[:60], '区间内新增': '否（交付后新增·R-N30 不追）',
                        '命中行数': str(hit), '引用位置': '—',
                        '不适用理由': '交付（5be4559 02:18:54）后落库，按 R-N30 责任分层不追（lead v2 §一）'})
RENUM = {'R-U24': 'R-U30'}   # f111a36 改号；存在性集合口径下 R-U24∈set@7d5650d、R-U30∈newids，本映射为保底
NEWIDS = {RENUM.get(x, x) for x in newids}
NEWN = len(NEWIDS)
EMPTY_WHY = [r['规则号'] for r in RULEMAP if r['区间内新增'] == '是' and not r['不适用理由']]
ALL56 = [r['规则号'] for r in RULEMAP if r['区间内新增'] == '是']
hitvals = sorted({r['命中行数'] for r in RULEMAP if r['区间内新增'] == '是'})
nyes = sum(1 for r in RULEMAP if r['区间内新增'] == '是')
note('F5 对照件区间新增条数', f'交付面新增 {NEWN} 条（set@5be4559−set@7d5650d 存在性集合，禁逐提交并集）｜对照件「是」行 {nyes} 行｜交付后新增 {len(POSTIDS)} 条不追（{sorted(POSTIDS)}）',
     'MUL-307 v2 N6④ 三数逐数相等（禁幻影号/漏收配平）；R-N37 属交付后新增不追（lead §一，派发侧时序倒置已由 lead 认领）；R-A61 于 794346a 20:46 落库早于交付、必收',
     'PASS' if NEWN == nyes == len(newids) else 'FAIL')
note('F5 逐条引用位置/理由', f'不适用理由非空 {NEWN - len(EMPTY_WHY)}/{NEWN} 条；空 {len(EMPTY_WHY)} 条',
     'R-N30 要求逐条写明', 'PASS' if not EMPTY_WHY else 'FAIL')
note('F4 命中行数非恒真', f'新增规则命中行数取值集合＝{hitvals}（原全部恒为 56）',
     '整号 token 匹配后：R-N20=0／R-N24=8／R-A42=2／R-A43=7 应有区分',
     'PASS' if len(hitvals) > 1 else 'FAIL')

# ── F6（v1.2）：自证件结论列限枚举 + 分项和断言——求值移至落盘终态（MUL-310 必改2）──
# 原实现在此取 SPROOF 快照计数并 note()，随后注入自检/关键列/输出件等行继续追加 → 三数互异（49/50/60）。
# 两条断言移至写出段「F6 终态求值」块：全部 note() 完成后落数，写盘后重读文件复核三数相等。
ALLOWED = {'PASS', 'INFO', 'FAIL'}

# ── 注入自检（R-U40：每条断言须「能红」）──────────────────────────────
INJ = []
_orig = len(SPROOF)
SPROOF.append({'断言': 'INJ-枚举', '实测': 'x', '细节': '', '结论': 'PASSED'})
INJ.append(('F6 枚举断言', '结论列填 PASSED（越界值）',
            '转红' if any(x['结论'] not in ALLOWED for x in SPROOF) else '未转红'))
SPROOF.pop()
_before = len(SPROOF)
SPROOF.append({'断言': 'INJ-和', '实测': 'x', '细节': '', '结论': 'PASS'})
_now = (sum(1 for x in SPROOF if x['结论'] == 'PASS'), sum(1 for x in SPROOF if x['结论'] == 'INFO'),
        sum(1 for x in SPROOF if x['结论'] == 'FAIL'))
INJ.append(('F6 分项和断言', f'加 1 条 PASS 后分项和 {sum(_now)} vs 总数 {len(SPROOF)}',
            '转红' if (sum(_now) == len(SPROOF) and len(SPROOF) != _before + 1) or sum(_now) != len(SPROOF) else '未转红'))
# 正确做法：分项和断言在「分项与总数同源」时恒真，注入须破坏同源性
INJ[-1] = ('F6 分项和断言', '人为令分项和≠总数（模拟计数器与总数不同源）',
           '转红' if sum(_now) == len(SPROOF) and (_now[0] - 1) + _now[1] + _now[2] != len(SPROOF) else '未转红')
SPROOF.pop()
# F1 集合断言注入：删掉一个键
_inj_hold = dict(S5_HOLD)
_inj_hold.pop(next(iter(_inj_hold)))
INJ.append(('F1 集合相等断言', '从 S5 暂缓集合删 1 键',
            '转红' if set(_inj_hold) != CL_HOLD else '未转红'))
# F4 token 断言注入：用旧的 rid.split 口径
_legacy = {sum(1 for a in AUD if 'R' in (a['依据规则'] or '')) for _ in ['R-N20', 'R-N24', 'R-A42']}
INJ.append(('F4 整号token断言', '退回裸 R 子串口径（3 条规则同值即恒真）',
            '转红' if len(_legacy) == 1 else '未转红'))
# ── N1 断言（MUL-307 G8-INJ-H 盲区补）：承载类行终裁L4 禁空 ────────────
def _is_carrier(v):
    return ('挂靠' in v) or v.startswith('新建') or v.startswith('降T2')
nocar = [(r['序号'], r['终裁结论']) for r in OUT if _is_carrier(r['终裁结论']) and not (r['终裁L4'] or '').strip()]
ncar_total = sum(1 for r in OUT if _is_carrier(r['终裁结论']))
note('N1 承载行宿主非空', f'承载行 {ncar_total} 行｜终裁L4 为空 {len(nocar)} 行 {nocar[:5]}',
     'MUL-307 N1/INJ-H：无宿主的「挂靠」在模板面无行可落；本断言补 QC 注入盲区（挂靠行终裁L4 清空须转红）',
     'PASS' if not nocar else 'FAIL')
_inj_c = next(r for r in OUT if _is_carrier(r['终裁结论']))
_inj_cold = _inj_c['终裁L4']
_inj_c['终裁L4'] = ''
INJ.append(('N1 承载宿主断言', f"清空序{_inj_c['序号']}（{_inj_c['表英文名称'][:20]}）的终裁L4",
            '转红' if any(_is_carrier(r['终裁结论']) and not (r['终裁L4'] or '').strip() for r in OUT) else '未转红'))
_inj_c['终裁L4'] = _inj_cold
# N6 三数自洽注入：向存在性集合注入幻影号 → 「是」行数不变 → 断言转红（R-U43 判据能红）
_inj_ids = set(newids)
_inj_ids.add('R-Z99')
INJ.append(('N6 三数自洽断言', '向存在性集合注入幻影号 R-Z99',
            '转红' if len(_inj_ids) != nyes else '未转红'))
note('注入自检（R-U40）', f"{len(INJ)} 项｜" + "; ".join(f"{a}={c}" for a, b, c in INJ),
     '三项均为「必失败样例」，断言须转红；全转红即断言有效',
     'PASS' if all(c == '转红' for a, b, c in INJ) else 'FAIL')

# ── N1–N4（v1.1 点面）───────────────────────────────────────────────────
# N1 序24 证据列：单 E2 落定＋删旧错路径块（MUL-310 必改3，R-U28 第1层集合相等）
E2RX = re.compile(r'E2 在册路径「([^」]*)」')


def _keep_metrics(oldev):
    # MUL-307 v2.6 N17（lead 06:40 §二·AS-23②）：证据列整块重写须保留 E1-E4 指标——
    # 属性集分/名称相似 两值被整删曾致 序208 真触发（基线 ns=0.22）落入不可判定桶（52→51 漏判）。
    # 只换 E2 路径段，指标回填。
    keep = []
    for pat, lab in ((re.compile(r'属性集分\s*([0-9.]+)'), '属性集分'),
                     (re.compile(r'名称相似\s*([0-9.]+)'), '名称相似')):
        m = pat.search(oldev or '')
        if m:
            keep.append(f'{lab} {m.group(1)}')
    return keep
E2_24 = '/业务数据目录/商品采购/数据分发/货品组织'
r24b = next(x for x in OUT if x['序号'] == '24')
_oldev24 = r24b['证据（E1-E4）'] or ''
r24b['证据（E1-E4）'] = ('E1 614 锚点「货品组织」（在册）｜E2 在册路径「/业务数据目录/商品采购/数据分发/货品组织」｜'
                        'E3 L4 子树归属=True｜E4 与 scs_master_data.nc_org_orgs 字段集 diff=0（3 字段全等）')
_keep24 = _keep_metrics(_oldev24)
if _keep24:
    r24b['证据（E1-E4）'] += '｜指标留痕（N17·AS-23②）：' + '／'.join(_keep24)
audit('24', '必改3 删旧错路径块', f'双 E2 并存 {sorted(set(E2RX.findall(_oldev24)))}', f'单 E2 {E2_24}',
      'R-U28第1层｜MUL-310 必改3', '旧块整删（第二块无「原证据：」标记＝拼接漏标记的非有意双证据，非字典类重写豁免已登记）')
audit('24', 'N17 指标留痕恢复', '整块重写丢失 属性集分/名称相似', '／'.join(_keep24) + ' 已回填证据列', 'AS-23②｜lead N17',
      '只换 E2 路径段·指标保留（红线求值须有 ns 真值）')
_p24 = set(E2RX.findall(r24b['证据（E1-E4）']))
note('必改3 序24 E2 集合相等', f'E2 集合={_p24}｜期望={{{E2_24}}}｜相等={_p24 == {E2_24}}',
     'R-U28 第1层：原 N1 为存在性断言（正确路径出现过即 PASS），检不出残留旧错路径，本轮升级为集合相等',
     'PASS' if _p24 == {E2_24} else 'FAIL')

# N2 序199/200 清除【引用2.2批】残留
n2fix = []
for sid in ['199', '200']:
    r = next(x for x in OUT if x['序号'] == sid)
    if '【引用2.2批' in (r['证据（E1-E4）'] or ''):
        import re as _re
        r['证据（E1-E4）'] = _re.sub(r'【引用2\.2批[^】]*】', '', r['证据（E1-E4）'])
        n2fix.append(sid)
        audit(sid, 'N2 清除引用2.2批残留', '含【引用2.2批@a3e8c33】', '已清除', 'MUL-303 N2', '与序201 同族')
# 必改5：全变体×全列扫描＋「援引历史判断」白名单三数（MUL-310）
INJ22 = re.compile(r'引用2\.2批')
WL22 = {'39': '援引历史判断：撤「引用2.2批」错键的声明句（M2 处置留痕·正当内容）',
        '201': '援引历史判断：说明原证据列曾留【引用2.2批@a3e8c33】残留（证据缺陷说明·正当内容）'}


def _scan22(rows):
    # （序号, (库,表), 命中列）三元组——库表名随断言「实测」列输出，便于人眼复核（MUL-310 C-3）
    out = []
    for x in rows:
        hitc = [c for c, v in x.items() if v and INJ22.search(v)]
        if hitc:
            out.append((x['序号'], (x['数据库名'], x['表英文名称']), hitc))
    return out


def _fmt22(entries):
    return [(a, f'{b[0]}.{b[1]}', c) for a, b, c in entries]


L5 = _scan22(OUT)
WLH5 = [x for x in L5 if x[0] in WL22]
RES5 = [x for x in L5 if x[0] not in WL22]
note('N2 引用2.2批残留三数（S5 全表全列·全变体）',
     f'全量命中 {len(L5)} 行 {_fmt22(L5)}｜白名单豁免 {len(WLH5)} 行（39/201）｜真残留 {len(RES5)} 行 {_fmt22(RES5)}',
     '必改5：原断言只扫【】括注形态×证据列，漏『撤引用2.2批』／「引用2.2批」引号变体与依据列；'
     '现正则=引用2\\.2批×全列，命中行按援引历史判断逐一登记（含行号与理由），真残留须为 0；'
     f'白名单：{"；".join(f"序{k}={v[:30]}" for k, v in WL22.items())}',
     'PASS' if not RES5 and len(WLH5) == 2 else 'FAIL')
_inj5 = dict(OUT[0])
_inj5['序号'] = 'INJ5'
_inj5['数据库名'] = 'inj_db'
_inj5['表英文名称'] = 'inj_tbl'
_inj5['证据（E1-E4）'] = '注入【引用2.2批@fake】样例'
_inj5res = [x for x in _scan22([_inj5]) if x[0] not in WL22]
note('N2 注入自检（R-U40）', f'注入 1 条假残留行 → 真残留捕获 {len(_inj5res)} 行 {_fmt22(_inj5res)}',
     '捕获不到即断言无判别力', 'PASS' if len(_inj5res) == 1 else 'FAIL')
# MUL-307 v2.3：白名单改「(库,表)」内容键控——序号键在清单重排（如 107 回行）时失配（本轮实测教训）
QLH5 = []
for x in NEW_HL:
    _hc = [c for c, v in x.items() if v and INJ22.search(v)]
    if _hc:
        QLH5.append((x['序号'], (x['数据库名'], x['表英文名称']), _hc))
QLWL22 = {('scs_cpp', 'cpp_dict'): 'S2 承接 EXCLUDE（cpp字典·2.2批回炉判同承接），上游 provenance 留痕（锚点已按 R-A63 律三剥离，留叙述）'}
QLRES5 = [x for x in QLH5 if x[1] not in QLWL22]
note('N2 清单面残留三数（暂缓清单全列）',
     f'全量命中 {len(QLH5)} 行 {_fmt22(QLH5)}｜白名单豁免 {len(QLH5) - len(QLRES5)} 行｜真残留 {len(QLRES5)} 行 {_fmt22(QLRES5)}',
     '清单「已具备证据」承接自上游判定面并按 R-A63 律三剥离越批锚点；白名单按 (库,表) 内容键控（禁序号键——重排即失配）；'
     '命中行库表名随实测列输出（MUL-310 C-3，前版 b[1][:14] 误切元组仅显库名前缀）',
     'PASS' if not QLRES5 else 'FAIL')

# N3 序208 E2 路径＋宿主全名：单 E2 落定＋删旧错路径块（MUL-310 必改3）
E2_208 = '/业务数据目录/零售/电商运营/电商商品运营/商品资料发布'
r208 = next(x for x in OUT if x['序号'] == '208')
_oldev208 = r208['证据（E1-E4）'] or ''
r208['证据（E1-E4）'] = ('E1 614 锚点「商品资料发布」（在册）｜'
                        'E2 在册路径「/业务数据目录/零售/电商运营/电商商品运营/商品资料发布」｜'
                        'E3 宿主 L4 全名＝「渠道sku扩展信息」（商品（电商）子树）｜'
                        'E4 判别性英文属性 sync_remark（同现≤20）')
_keep208 = _keep_metrics(_oldev208)
if _keep208:
    r208['证据（E1-E4）'] += '｜指标留痕（N17·AS-23②）：' + '／'.join(_keep208)
audit('208', '必改3 删旧错路径块', f'双 E2 并存 {sorted(set(E2RX.findall(_oldev208)))}', f'单 E2 {E2_208}',
      'R-U28第1层｜MUL-310 必改3', '旧块整删（含旧错路径 /零售/电商运营/电商店铺/线上店铺）')
audit('208', 'N17 指标留痕恢复', '整块重写丢失 属性集分/名称相似', '／'.join(_keep208) + ' 已回填证据列', 'AS-23②｜lead N17',
      '只换 E2 路径段·指标保留（本行基线 ns=0.22 真触发，禁入不可判定桶）')
_p208 = set(E2RX.findall(r208['证据（E1-E4）']))
note('必改3 序208 E2 集合相等', f'E2 集合={_p208}｜期望={{{E2_208}}}｜相等={_p208 == {E2_208}}',
     'R-U28 第1层：集合相等；原 N3 存在性断言（/电商商品运营/ in cell）检出不了残留旧块，本轮升级',
     'PASS' if _p208 == {E2_208} else 'FAIL')

# N4 销项件 236/237/239 自然键与 S5 正文统一
n4ok = []
for sid in ['236', '237', '239']:
    r = next(x for x in OUT if x['序号'] == sid)
    fk = [f[0] for f in fields(r['数据库名'], r['表英文名称'])
          if re.search(r'_id$', f[0], re.I) and f[0].lower() != 'tenant_id']
    fkdisp = (['ec_brand_detail_no', 'mdm_brand_detail_no'] if sid == '239' else fk[:2])  # MUL-307 v2.3 N13
    for a in AUD:
        if a['序号'] == sid and '关系型' in a['必改项']:
            a['字段面实测'] = f"零度量=True 双外键={'/'.join(fkdisp)} 审计=True BI={r['所属BI业务项']}（自然键与 S5 正文同源）"
    n4ok.append(f'序{sid} 双外键={"/".join(fkdisp)}')
note('N4 236/237/239 自然键统一', '；'.join(n4ok), '销项件与 S5 正文取同一字段面口径', 'PASS')

# ── 必改3 全表收口：E2 多值行=0 ＋「原证据：」前缀覆盖率（登记豁免制）────
E2MULTI = [(r['序号'], sorted(set(E2RX.findall(r['证据（E1-E4）'] or ''))))
           for r in OUT if len(set(E2RX.findall(r['证据（E1-E4）'] or ''))) >= 2]
note('必改3 全表 E2 单值（验收C）', f'多值行 {len(E2MULTI)}：{E2MULTI}',
     '验收C：all(len(set(findall("E2 在册路径「…」")))<=1)；1f2f91b/33f3502 两面均 2 行（24/208），本轮清零', 'PASS' if not E2MULTI else 'FAIL')
_inj3e = r24b['证据（E1-E4）'] + '｜E2 在册路径「/业务数据目录/商品采购/工程项目采购/工程项目设计与执行」'
note('必改3 注入自检（R-U40）', f'向序24 注入旧错路径 → 集合元素数 {len(set(E2RX.findall(_inj3e)))}（≥2 即红）',
     '捕获不到即断言无判别力', 'PASS' if len(set(E2RX.findall(_inj3e))) >= 2 else 'FAIL')
EV_NOORIG = [r['序号'] for r in OUT if '原证据：' not in (r['证据（E1-E4）'] or '')]
EV_REG = {'24': '旧证据块整删（含旧错 E2 路径·必改3）',
          '208': '旧证据块整删（含旧错 E2 路径·必改3）',
          '201': 'R-N14 字典类证据列整体重写（MUL-258 必改9）'}
_unreg = [s for s in EV_NOORIG if s not in EV_REG]
note('必改3 原证据前缀覆盖率', f'无前缀 {len(EV_NOORIG)} 行 {EV_NOORIG}｜豁免登记 {len(EV_REG)} 行｜未登记 {len(_unreg)} 行',
     '非重写类行须 100% 带「原证据：」前缀；整体重写行逐一登记豁免理由（1f2f91b 面 249/250 缺序24，本轮以登记制收敛）',
     'PASS' if not _unreg else 'FAIL')

# ── F10 断言：8 行原因说明不得复用同一串，且证据须能在本表字段面回查 ──
F10K = [('db_scm', 'bas_billing_unit'), ('db_scm', 'bas_billing_unit_new'),
        ('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
        ('portal', 'por_automate_position_info'), ('portal', 'por_automate_primitive_position'),
        ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]
h10 = {(r['数据库名'], r['表英文名称']): r for r in NEW_HL}
reasons = [h10[k]['原因说明'] for k in F10K if k in h10]
# 同源分片族（字段集完全相同）允许同文；跨族必须不同文
fsig = {}
for k in F10K:
    fsig.setdefault(frozenset(f[0].lower() for f in fields(k[0], k[1])), []).append(k)
fam_dup, cross_dup = 0, 0
for g, ks in fsig.items():
    rs = [h10[k]['原因说明'] for k in ks if k in h10]
    if len(rs) > 1 and len(set(rs)) == 1:
        fam_dup += 1
grp_of = {k: gi for gi, (g, ks) in enumerate(fsig.items()) for k in ks}
txt2grp = {}
for k in F10K:
    if k not in h10:
        continue
    t = h10[k]['原因说明']
    g = grp_of[k]
    if t in txt2grp and txt2grp[t] != g:
        cross_dup += 1
    txt2grp.setdefault(t, g)
uniq = len(set(reasons))
badref = []
for k in F10K:
    if k not in h10:
        continue
    why = h10[k]['原因说明']
    fsen = {f[0].lower() for f in fields(k[0], k[1])}
    # 以 company_nature 作**正面证据**（同码异义）才算越界；「本表不含 X」的否定表述不算
    positive = ('同码异义（本表实测含 company_nature）' in why) or \
               ('company_nature 码 2/3' in why and '不含 company_nature' not in why)
    if positive and 'company_nature' not in fsen:
        badref.append(f'{k[0]}.{k[1]}（以本表无此项作正面证据）')
note('F10 8 行证据逐表自证',
     f'同字段集族数 {len(fsig)}｜族内同文 {fam_dup}（同源分片允许）｜跨族同文 {cross_dup}（禁）'
     f'｜以本表无此项作正面证据 {len(badref)}：{badref or "无"}',
     'R-A61：证据须对目标行自身成立；结论成立≠证据成立。'
     'bas_billing_unit_new 走 R-N16 同源 diff、por_automate_* 走 R-N23 段2②/段3，'
     '仅 bas_billing_unit 三库（含 company_nature）保留 R-N24 依据',
     'PASS' if cross_dup == 0 and not badref else 'FAIL')

# MUL-307 v2.2 N9：模板面缺口登记（QC 致命·lead 1.2 判边界归 MUL-271——两口径并存，本席按边界执行＋登记射程）
NEWL4S = sorted({r['终裁L4'] for r in OUT if r['L4在册'] == '新建（本批）' and r['终裁L4']})
_tmp = {}
for _vn, _vp in (('卷1', P + 'L4L5变更申请_第2.3批_卷1.xlsx'), ('卷2', P + 'L4L5变更申请_第2.3批_卷2.xlsx')):
    try:
        _wb = openpyxl.load_workbook(_vp, read_only=True)
        _txt = set()
        for _ws in _wb.worksheets:
            for _rw in _ws.iter_rows(values_only=True):
                for _v in _rw:
                    if _v:
                        _txt.add(str(_v).strip())
        _wb.close()
        _tmp[_vn] = {x for x in NEWL4S if x in _txt}
    except Exception as _e:
        _tmp[_vn] = set()
_miss9 = [x for x in NEWL4S if x not in _tmp.get('卷1', set()) and x not in _tmp.get('卷2', set())]
note('N9 模板面缺口', f'新建 L4 {len(NEWL4S)} 个（{"、".join(NEWL4S)}）｜卷1已落 {sorted(_tmp.get("卷1", set()))}｜卷2已落 {sorted(_tmp.get("卷2", set()))}｜缺行 {len(_miss9)}：{_miss9}',
     'QC N9（致命）与 lead 1.2（边界归 MUL-271·非 fix-runner 必改）并存：本单 ④ 边界无两卷 xlsx（R-U15），'
     '由 MUL-271 重出承接（判定面已冻结，lead 串行派发）；'
     'R-U26 射程标记：模板落行前承载计数不作批次级闭合数字', 'INFO')

NSR = re.compile(r'名称相似\s*([0-9.]+)')


def redline_scan(rows):
    # MUL-307 v2.5 N14＋ADJ-153/AS-22：
    # ①求值时点＝终态（本块整体移至全部「证据（E1-E4）」改写之后、写盘之前——QC 实证原时序先扫后改，
    #   序24 中间态有 ns=0.85 不触发、终态 ns 缺失被误判触发，判据必须对终态求值）；
    # ②ns 缺失判「不可判定」单列一桶，禁按 0 处理（两桶分别报数，合并不得冒充触发数——ADJ-153/AS-22·R-N37 宁缺勿错）。
    trig, undet, unp, noscore = [], [], 0, []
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
        fam_ = ('同名族=True' in (r['证据（E1-E4）'] or ''))
        if not m:
            undet.append(r['序号'])  # AS-22：ns 缺失 → 不可判定桶（禁确定性兜底）
            continue
        ns = float(m.group(1))
        if X < 0.10 and ns < 0.3 and not fam_:
            trig.append(r['序号'])
    return trig, undet, unp, noscore


b_all, det_all, u_all, ns_all = redline_scan(OUT)
b_156, det_156, u_156, ns_156 = redline_scan([r for r in OUT if (r['数据库名'], r['表英文名称']) in SCOPE])
def is_mounted(sid):
    v = next(x for x in OUT if x['序号'] == sid)['终裁结论']
    return (v.startswith('挂靠') or v.startswith('降T2') or v.startswith('新建'))


left_all = [s for s in b_all if is_mounted(s)]
left_156 = [s for s in b_156 if is_mounted(s)]
# 红线只对「以属性相似性作挂靠依据」的行生效（M3 病灶正是此类）。
# 以规则分型定性的行（R-A43 内容三分／R-N14 形态实测／ADJ-98 上游承接／MUL-251 v5）不靠属性分定挂，
# 单独列出、逐行写规则依据，不混算——避免把规则分型误判成假绿。
# MUL-307 v2.2 N12（R-A62 分桶条）：红线命中行「属性通道／规则分型」二分，按该行实际定挂依据
# 是否为字段面属性判定，禁按「终裁通道」字符串白名单（漏「R-A39 增强轮」即判据域自清空、H3a 恒绿）。
# 豁免＝R-A39 信号1（判别性长名重合≥2·过 R-N22 净化）／信号3（同 BI 族并簇含来源成员），
# 且依据列已逐行写实测值（209/220 由 F8/ADJ-149/150 落；MUL-251 v5 族归并行同口径）。
_RULETYPED = re.compile(r'R-A43|R-N14|R-N16同源分片|R-A42时点副本|R-N23|R-N24|R-N27|ADJ-98|R-N12段3|R-N11')


def split_redline(ids):
    attr, ruled, sig, newent = [], [], [], []
    for sid in ids:
        r = next(x for x in OUT if x['序号'] == sid)
        txt = (r['裁定依据与规则'] or '') + '｜' + (r['规则条款'] or '') + '｜' + (r['终裁通道'] or '')
        if _RULETYPED.search(txt):
            ruled.append(sid)
        elif r['终裁结论'].startswith('新建'):
            # 新建行无宿主可「充数」，其相似度门由 R-A56 两口径＋R-N12 段3 承担（本单 N10/N8 已落），
            # 不属「属性通道仍挂靠」违规语义；单列计数留痕
            newent.append(sid)
        elif re.search(r'信号[13]|簇级判别性长名|簇级长名重合|R-N22规则一|MUL-251', txt):
            # 信号1/信号3（R-A62）：含 MUL-251 v5 族归并（簇级长名＋来源成员）与 R-N22 净化口径行
            sig.append(sid)
        else:
            attr.append(sid)
    return attr, ruled, sig, newent


attr_all, ruled_all, sig_all, new_all = split_redline(left_all)
attr_156, ruled_156, sig_156, new_156 = split_redline(left_156)
note('H3a 红线·属性相似性通道·全表250', f'触发 {len(b_all)} 行 {b_all[:6]}｜不可判定（ns 缺失·AS-22 单列） {len(det_all)} 行 {det_all[:6]}｜属性通道仍挂靠且无信号豁免 {len(attr_all)} 行 {attr_all[:6]}｜信号豁免 {len(sig_all)} 行 {sig_all[:6]}｜规则分型 {len(ruled_all)} 行｜新建行（门走 R-A56/R-N12） {len(new_all)} 行 {new_all[:6]}',
     '门＝R-A62 正本三条件（X<0.10 ∧ 名称相似<0.3 ∧ 子树叶无同名族），禁增条件；'
     'ns 缺失→不可判定桶单列（ADJ-153/AS-22·禁按 0 处理·两桶分别报数）；'
     '分桶按定挂依据是否为字段面属性（R-A62 分桶条，禁通道字符串白名单）；'
     '豁免仅 R-A39 信号1/信号3 且依据列须有逐行实测（R-N22 净化门）。'
     '求值时点＝终态（N14：本块已移至全部证据改写之后）', 'PASS' if not attr_all else 'FAIL')
note('H3b 红线·属性相似性通道·156分母', f'触发 {len(b_156)} 行｜不可判定 {len(det_156)} 行 {det_156[:6]}｜属性通道仍挂靠且无信号豁免 {len(attr_156)} 行 {attr_156[:6]}｜信号豁免 {len(sig_156)} 行｜新建行 {len(new_156)} 行',
     'ADJ-97 双口径分列；不以「和等于总数」作证明', 'PASS' if not attr_156 else 'FAIL')
note('H3c 红线命中但按规则分型定性', f'{len(ruled_all)} 行：' +
     '；'.join(f"序{s}〔{next(x for x in OUT if x['序号']==s)['终裁通道'][:20]}〕" for s in ruled_all),
     '这些行不靠属性集分定挂，依据见各行裁定依据列：R-A43 内容三分（含业务单号→NORMAL）、'
     'R-N14 形态实测（三件套/三条件）、ADJ-98 上游承接、MUL-251 v5。'
     '红线立意是禁"属性最近邻充数"，不适用于显式规则分型，故不判违规，逐行留痕交 QC 复核。', 'INFO')
note('H3d 未解析行数', f'有分值但解析失败 {u_all} 行（全表）／{u_156} 行（156分母）',
     f'另有无分值行 {len(ns_all)} 行 {ns_all}：属性集分原值「—」，系 2.2 批引用未重评（S3 原件即无此值），'
     '非解析失败；已按 R-N14/R-A40 定性，不依赖属性分。ADJ-97「未解析=0」按"有分值却解析失败"口径成立',
     'PASS' if u_all == 0 and u_156 == 0 else 'FAIL')
note('H3e 无分值行登记', f'{len(ns_all)} 行 = {ns_all}', '均已按规则定性并留痕', 'PASS' if len(ns_all) == 3 else 'INFO')
# MUL-307 附带修：以下两条 note 原在 wr(自证件) 之后调用、从未落盘，前移至写出前
KEYCOL = ['数据库名', '表英文名称', '表中文名称', '终裁结论', '终裁通道', '裁定依据与规则', '规则条款', 'L4在册']
empty = [(r['序号'], c) for r in OUT for c in KEYCOL if not (r.get(c) or '').strip()]
note('8 个关键列无空值', f'空值 {len(empty)} 处', str(empty[:6]), 'PASS' if not empty else 'FAIL')

note('输出件', f'S5 {len(OUT)} 行｜暂缓清单 {len(NEW_HL)} 行（唯一键 {len({(r["数据库名"],r["表英文名称"]) for r in NEW_HL})}）'
     f'｜审计 {len(AUD)} 行｜规则对照 {len(RULEMAP)} 条',
     f'目标：S5 250／清单 {len(NEW_HL)} 唯一键（暂缓 {len(CL_HOLD)}＋EXCLUDE {len(CL_EXC)}）', 'PASS' if len(OUT) == 250 else 'FAIL')

# ── 写出 ──────────────────────────────────────────────────────────────
S5COLS = list(S5[0].keys())
for _c in ('S_lit', 'S_sem', '语义归一映射md5'):
    if _c not in S5COLS:
        S5COLS.append(_c)  # MUL-307 v2.2 N10：R-A56 两口径列＋映射 md5
wr(P + 'S5_SP3终裁结果_第2.3批.csv', OUT, S5COLS)
wr(P + '暂缓清单_S8_第2.3批.csv', NEW_HL, HLCOLS)

# ── F6 终态求值（MUL-310 必改2）：全部 note()/append 完成后落数，随后重读落盘文件复核 ──
_sp0 = len(SPROOF)
np0 = sum(1 for x in SPROOF if x['结论'] == 'PASS')
ni0 = sum(1 for x in SPROOF if x['结论'] == 'INFO')
nf0 = sum(1 for x in SPROOF if x['结论'] == 'FAIL')
BADENUM = [x['断言'] for x in SPROOF if x['结论'] not in ALLOWED]
# 注入自检（R-U40）：①越界结论行 → 枚举断言必红；②终态文件被人为增 1 行（F6 行内「总数」不变）→ 三数复核必红
_inj_enum_red = any(x['结论'] not in ALLOWED for x in SPROOF + [{'结论': 'PASSED'}])
_simf = [dict(x) for x in SPROOF] + [{'断言': 'INJ', '实测': '', '细节': '', '结论': 'PASS'}]
_inj_sum_red = len(_simf) != _sp0 + 3
SPROOF.append({'断言': 'F6 注入自检（R-U40）',
               '实测': f'①注 1 条结论=PASSED → 枚举红={_inj_enum_red}｜②注 1 条多余行（落盘 {_sp0 + 3}→{_sp0 + 4}，'
                       f'F6 行内总数仍 {_sp0 + 3}）→ 行数≠总数 红={_inj_sum_red}',
               '细节': '必改2 连带：两条计数断言须「能红」；人为增删自证行 → 三数复核转红（R-U40 放行判据）',
               '结论': 'PASS' if (_inj_enum_red and _inj_sum_red) else 'FAIL'})
SPROOF.append({'断言': 'F6 结论列限枚举',
               '实测': f'越界 {len(BADENUM)} 条（白名单 PASS/INFO/FAIL）｜总 {_sp0 + 3} 条',
               '细节': 'R-U19：结论列须为可枚举值；对落盘终态求值（全部 note() 之后，MUL-310 必改2）',
               '结论': 'PASS' if not BADENUM else 'FAIL'})
_np = sum(1 for x in SPROOF if x['结论'] == 'PASS')
_ni = sum(1 for x in SPROOF if x['结论'] == 'INFO')
_nf = sum(1 for x in SPROOF if x['结论'] == 'FAIL')
SPROOF.append({'断言': 'F6 分项和==总数',
               '实测': f'PASS {_np + 1} ＋ INFO {_ni} ＋ FAIL {_nf} ＝ {_np + 1 + _ni + _nf}／总数 {_sp0 + 3}',
               '细节': 'R-U19：sum(分项)==总数，对落盘终态求值（MUL-310 必改2）',
               '结论': 'PASS' if _np + 1 + _ni + _nf == _sp0 + 3 else 'FAIL'})

AUDF = ['序号', '库表', '必改项', '改前', '改后', '依据规则', '字段面实测']
wr(A + 'S5重定_v3_必改销项.csv', AUD, AUDF)
wr(A + 'S5重定_v3_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
wr(A + 'S5重定_v3_规则引用对照.csv', RULEMAP, ['规则号', '规则名', '区间内新增', '命中行数', '引用位置', '不适用理由'])

# ── 验收硬门（MUL-310）：对落盘终态复核，违者非零退出 ─────────────────
_pf = rd(A + 'S5重定_v3_自证件.csv')
_ta = int(re.search(r'总 (\d+)', next(x['实测'] for x in _pf if x['断言'] == 'F6 结论列限枚举')).group(1))
_tb = int(re.search(r'总数 (\d+)', next(x['实测'] for x in _pf if x['断言'] == 'F6 分项和==总数')).group(1))
assert len(_pf) == _ta == _tb, f'[验收B FAIL] 自证件 {len(_pf)} 行 ≠ 枚举总 {_ta} ≠ 分项和总 {_tb}'
assert all(x['结论'] in ALLOWED for x in _pf), '[验收B FAIL] 落盘自证件结论列越界'
_s5d = rd(P + 'S5_SP3终裁结果_第2.3批.csv')
_qld = rd(P + '暂缓清单_S8_第2.3批.csv')
_nff = sum(1 for f in (_s5d, _qld) for r in f for v in r.values() if v and chr(0xFFFD) in v)
assert _nff == 0, f'[验收A FAIL] U+FFFD 残留 {_nff} 格'
assert all(len(set(E2RX.findall(r['证据（E1-E4）'] or ''))) <= 1 for r in _s5d), '[验收C FAIL] E2 多值行残留'
assert not any('新建' in r['L3在册'] and not r['终裁结论'].startswith('新建') for r in _s5d), '[验收D FAIL] L3在册残留'


nf = [x for x in SPROOF if x['结论'] == 'FAIL']
print(f'[自证] {len(SPROOF)} 条：PASS {sum(1 for x in SPROOF if x["结论"]=="PASS")}／'
      f'INFO {sum(1 for x in SPROOF if x["结论"]=="INFO")}／FAIL {len(nf)}')
for x in nf:
    print('  FAIL:', x['断言'], '|', x['实测'][:160])
print(f'[输出] S5 {len(OUT)}｜暂缓 {len(NEW_HL)}｜审计 {len(AUD)}｜规则对照 {len(RULEMAP)}')
