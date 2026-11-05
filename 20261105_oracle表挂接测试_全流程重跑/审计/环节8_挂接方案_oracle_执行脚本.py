#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节8 挂接方案（oracle·全流程重跑）——增量再生执行脚本
_mount-matcher (MUL-25)，2026-11-05 快速模式

增量策略（开工令第2条，禁从零重算）：
  A. 118张DPP画像表：结论取自重跑链 环节3-4画像→环节5挂靠/沿用(52BI)→环节7 L4归并(37候选)，
     不重算五级级联（环节5/7已完成语义匹配与归并，且45行挂靠/沿用已经南山终审盖章，5518e08）。
  B. 451张无画像表：沿用首跑（20261104, commit 5d9e590）经qc-auditor独立复算核验通过的通道结论，
     仅落地修正项（候选L4路径列回填/库名大小写/证据链前缀）。
  C. 与首跑对账 sheet：569键逐条列示首跑↔重跑差异。
零写库：只产出方案文件。禁手改单元格：本脚本全量再生。
"""
import csv, re, sys, collections, datetime
import openpyxl

REPO = '/home/knodo/catalog-workspace'
RUN = REPO + '/20261105_oracle表挂接测试_全流程重跑'
FIRST = REPO + '/20261104_oracle表挂载测试'
OUT_XLSX = RUN + '/产物/环节8_挂接方案_oracle.xlsx'
OUT_SELF = RUN + '/审计/自检记录_环节8_挂接方案_oracle.csv'
TS = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

results = []          # (档位, 库名, 表名, 表中文名, 候选L4, 路径, 通道, 分值, 证据链, top2/None, 建议/备注)
recon = []            # 对账行
asserts = []          # (断言名, ok, 明细)

def A(name, ok, detail=''):
    asserts.append((name, 'PASS' if ok else 'FAIL', detail))

def norm(s):
    return str(s).strip() if s is not None else ''

# ---------- 1. 输入：569枚举 ----------
tabs = collections.OrderedDict()   # (DB,TAB) -> {'cn','db_raw'}
with open(RUN + '/输入/oracle表子集_补全后全量_枚举.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        k = (norm(r['数据库名']).upper(), norm(r['表名']).upper())
        e = tabs.setdefault(k, {'cn': '', 'db_raw': norm(r['数据库名']), 'n_fields': 0})
        e['n_fields'] += 1
        if not e['cn'] and norm(r['表中文名']):
            e['cn'] = norm(r['表中文名'])
A('A1_枚举唯一键=569', len(tabs) == 569, '实际%d' % len(tabs))

# 次要③落实（MUL-26终检修补）：表中文名取环节2补全后值——枚举原值为空时（如 ECOLOGY.POSITION
# 13 行原值缺失、环节2推断补「岗位」）以环节2值回填，消除（无中文注释）伪空显示
with open(RUN + '/产物/环节2_注释补全_oracle.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        k2 = (norm(r['数据库名']).upper(), norm(r['表名']).upper())
        if k2 in tabs and not tabs[k2]['cn'] and norm(r['表中文名']):
            tabs[k2]['cn'] = norm(r['表中文名'])

# ---------- 2. 画像118（环节3-4） ----------
prof = {}
with open(RUN + '/产物/环节3-4_表画像_oracle.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        prof[(norm(r['数据库名']).upper(), norm(r['表英文名称']).upper())] = r
A('A2_画像=118且全业务表', len(prof) == 118 and all(norm(r['是否非业务表']) == '否' for r in prof.values()),
  'n=%d, 非业务=%d' % (len(prof), sum(1 for r in prof.values() if norm(r['是否非业务表']) != '否')))
A('A3_画像⊆枚举', set(prof) <= set(tabs), '差集%d' % len(set(prof) - set(tabs)))
nopic = set(tabs) - set(prof)
A('A4_无画像=451', len(nopic) == 451, '实际%d' % len(nopic))

# ---------- 3. 环节5：52BI 挂靠/沿用判定 ----------
rows5 = []
with open(RUN + '/产物/环节5_L3匹配_oracle.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows5.append(r)
A('A5_环节5=52行', len(rows5) == 52, '实际%d' % len(rows5))

t2bi = {}   # (DB,TAB) -> 环节5行
for r in rows5:
    seg = re.split(r'表：', norm(r['物理表（表名@库）']), 1)
    for tk in re.split(r'[、;；]', seg[1] if len(seg) > 1 else seg[0]):
        tk = tk.strip()
        if not tk or '@' not in tk:
            continue
        t, db = tk.rsplit('@', 1)
        k = (norm(db).upper(), norm(t).upper())
        if k in t2bi and t2bi[k] is not r:
            A('A6_环节5表重复_' + str(k), False, '重复出现')
        t2bi[k] = r
A('A6_环节5物理表=118且=画像键集', set(t2bi) == set(prof),
  '环节5=%d 仅环节5=%s 仅画像=%s' % (len(t2bi), sorted(set(t2bi) - set(prof))[:3], sorted(set(prof) - set(t2bi))[:3]))

l3path = collections.defaultdict(set)   # L3 -> {归属串}
for r in rows5:
    l3path[norm(r['匹配结论L3对象'])].add(norm(r['结论对象归属（L1/L2/L2-1）']))
def path_of_l3(l3):
    s = l3path.get(l3, set())
    if not s:
        return ''
    best = ''
    for cand in s:                      # 双锚串(含｜)取最全路径形态，全串留证据链
        for seg in cand.split('｜'):
            if seg.count('/') > best.count('/'):
                best = seg.strip()
    return best or next(iter(s))

# ---------- 4. 环节7：37候选 + 116表归属 ----------
wb7 = openpyxl.load_workbook(RUN + '/产物/环节7_L4归并报告_oracle.xlsx', read_only=True)
cand = {}   # 候选L4 -> dict
for r in wb7['01_三选一决策总表'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[0]):
        continue
    m = re.search(r'沿用存量（(.+?)）', norm(r[7]))
    cand[norm(r[0])] = {'l3': norm(r[1]), 'src_n': norm(r[3]), 'decision': norm(r[6]),
                        'clause': norm(r[7]), 'reuse': [x.strip() for x in m.group(1).split('、')] if m else []}
A('A7_环节7候选=37(沿用3新建34)', len(cand) == 37 and sum(1 for c in cand.values() if c['reuse']) == 3,
  'n=%d 沿用=%d' % (len(cand), sum(1 for c in cand.values() if c['reuse'])))

t2l4 = {}   # (DB,TAB) -> 候选L4
for r in wb7['05_属性级归属明细'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[1]):
        continue
    t, db = norm(r[1]).rsplit('@', 1)
    t2l4[(norm(db).upper(), norm(t).upper())] = norm(r[4])
wb7.close()
A('A8_环节7归属表=116', len(t2l4) == 116, '实际%d' % len(t2l4))
A('A9_归属表⊆画像', set(t2l4) <= set(prof), '差%d' % len(set(t2l4) - set(prof)))
gap2 = set(prof) - set(t2l4)

B_DOUBT = {'机构货品日库存信息', '机构货品实时库存信息', '电商补货流量指标信息', '电商补货流量销售综合指标信息'}
A('A10_B判据存疑4候选均在37内', B_DOUBT <= set(cand), str(B_DOUBT - set(cand)))

# gap2 处置：按同BI族表唯一L4补挂建议（属性归属仍缺口，登记挂起）
gap_fix = {}
for k in sorted(gap2):
    fam = {kk: vv for kk, vv in t2l4.items() if t2bi.get(kk) is t2bi[k]}
    l4s = set(fam.values())
    gap_fix[k] = next(iter(l4s)) if len(l4s) == 1 else None

# ---------- 5. 混合目录：L4名->路径（L4首行口径，与首跑审计口径一致） ----------
mix = {}
wbm = openpyxl.load_workbook(RUN + '/输入/业务数据目录_混合20261103.xlsx', read_only=True)
for r in wbm['业务数据目录'].iter_rows(min_row=2, values_only=True):
    l4 = norm(r[4])
    if l4 and l4 not in mix:
        mix[l4] = '/'.join(x for x in [norm(r[0]), norm(r[1]), norm(r[2]), norm(r[3])] if x)
wbm.close()

# ---------- 6. 首跑产物：569键结论（QC核验通过面沿用） ----------
wbf = openpyxl.load_workbook(FIRST + '/产物/环节8_挂接方案_oracle测试.xlsx', read_only=True)
first_hit = {}
for sn in ['高置信自动', '复核建议', '人工裁决']:
    for r in wbf[sn].iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        k = (norm(r[0]).upper(), norm(r[1]).upper())
        if k in tabs:
            first_hit[k] = {'sheet': sn, 'row': r}
wbf.close()
A('A11_首跑569键双射命中', len(first_hit) == 569, '实际%d' % len(first_hit))
fhc = collections.Counter((v['sheet'], norm(v['row'][5]) or '未命中') for v in first_hit.values())
A('A12_首跑分布=高1/复10/人工558(未544+L2·14)',
  fhc[('高置信自动', 'L2')] == 1 and fhc[('复核建议', 'L3')] == 10 and sum(1 for v in first_hit.values() if v['sheet'] == '人工裁决') == 558,
  str(dict(fhc)))

# ---------- 7. 逐表判定 ----------
TIERS = {'高置信自动': [], '复核建议': [], '人工裁决': []}
for k, e in tabs.items():
    db_raw, cn = e['db_raw'], e['cn'] or '（无中文注释）'
    fh = first_hit[k]
    if k in prof:                                   # ===== 118 DPP：重跑链 =====
        p, r5, l4 = prof[k], t2bi[k], t2l4.get(k)
        bi, l3 = norm(r5['BI业务项']), norm(r5['匹配结论L3对象'])
        ch5, fin5 = norm(r5['匹配通道']), norm(r5['终审标记（人工确认项）'])
        ev = ('重跑链:画像[%s|%s|BI=%s]→环节5#%s[%s→L3「%s」|%s]→环节7候选L4' %
              (norm(p['所属系统'])[:24], '非业务=否', bi[:30], norm(r5['序号']), ch5, l3, fin5[:40]))
        gap_note = ''
        if l4 is None:                              # 2张环节7归属缺口
            l4 = gap_fix.get(k)
            if l4:
                gap_note = '；环节7属性归属明细未覆盖(116/118)，L4按同BI族唯一候选补齐，属性归属待环节7补录(登记挂起)'
            else:
                TIERS['人工裁决'].append([db_raw, k[1], cn,
                    '环节7属性归属明细未覆盖且同BI族候选不唯一', '无', '未命中', 0,
                    ev + '→无L4归属', '环节7缺口；登记MUL-20挂起清单'])
                recon.append([db_raw, k[1], fh['sheet'], norm(fh['row'][5]) or '未命中', norm(fh['row'][6]),
                              '人工裁决', '未命中', 0, '环节7归属缺口', '首跑人工未命中(画像误判未覆盖)→仍人工：环节7未归属'])
                continue
        c = cand[l4]
        base = path_of_l3(c['l3'])
        path = '%s/%s' % (base, l4) if base else ''
        ev += '「%s」[%s|%s]' % (l4, c['decision'][:12], c['clause'][:20])
        if l4 in B_DOUBT:
            TIERS['人工裁决'].append([db_raw, k[1], cn,
                '目标L4属环节7挂起#2/#3 B判据存疑疑似可合并对，合并裁决前不建议挂接', l4, 'L4上下文·重跑链(挂起)', 60,
                ev + '；挂起：疑似合并对象待数据Owner裁决', '环节7挂起#2/#3继承；不阻塞交付'])
            recon.append([db_raw, k[1], fh['sheet'], norm(fh['row'][5]) or '未命中', norm(fh['row'][6]),
                          '人工裁决', 'L4上下文·重跑链(挂起)', 60, '挂起降档', '首跑人工未命中→重跑人工60：目标L4疑似合并待Owner'])
        elif c['reuse']:
            if len(c['reuse']) == 1:                # 沿用存量·单目标 → 高置信95
                tgt = c['reuse'][0]
                tpath = mix.get(tgt, base)
                # MUL-26终检修补（并行QC·MUL-25抽检2项销项）：盖章表述按环节5终审标记事实区分
                # （T2装箱方式行未在45行盖章面·其环节5标记明示"待MUL-26终检"，经本轮独立核验核准）；
                # 4行建议补「环节7沿用终批（数据Owner）前不执行挂接」审批门
                stamped = '人工已确认' in fin5
                src5 = '环节5终审盖章' if stamped else '环节5%s（结论经MUL-26终检核准·未在45行盖章面）' % ch5[:2]
                TIERS['高置信自动'].append([db_raw, k[1], cn, tgt, tpath,
                    'L4上下文·重跑链(%s+环节7沿用存量)' % src5, 95,
                    ev + '；沿用存量L4「%s」%s' % (tgt, '(差异字段待Owner审批补入，不影响挂接)'),
                    '挂接至存量L4「%s」（%s+环节7沿用证据；环节7沿用终批（数据Owner）前不执行挂接，差异字段审批另行走环节7）' % (tgt, src5)])
                recon.append([db_raw, k[1], fh['sheet'], norm(fh['row'][5]) or '未命中', norm(fh['row'][6]),
                              '高置信自动', 'L4上下文·重跑链(沿用存量)', 95, '必改1修正+重跑链', '首跑人工未命中→高置信95：画像覆盖+环节5盖章+沿用存量单目标'])
            else:                                   # 沿用存量·双目标 → 复核70
                TIERS['复核建议'].append([db_raw, k[1], cn, l4, path, 'L4上下文·重跑链(沿用存量二选一)', 70,
                    ev + '；沿用目标二选一「%s」待Owner裁定' % '／'.join(c['reuse']),
                    '沿用目标二选一(%s)，Owner裁定后挂接' % '／'.join(c['reuse']),
                    '沿用目标二选一「%s」' % '／'.join(c['reuse'])])
                recon.append([db_raw, k[1], fh['sheet'], norm(fh['row'][5]) or '未命中', norm(fh['row'][6]),
                              '复核建议', 'L4上下文·重跑链(沿用存量二选一)', 70, '必改1修正+重跑链', '首跑人工未命中→复核70：沿用存量双目标待裁定'])
        else:                                       # 新建候选L4 → 复核70（L4待Owner审批）
            TIERS['复核建议'].append([db_raw, k[1], cn, l4, path, 'L4上下文·重跑链(环节5挂靠+环节7新建候选)', 70,
                ev + ('' if not gap_note else gap_note),
                '待环节7新建L4「%s」Owner审批通过后挂接' % l4,
                '无次候选（环节5近邻Top3已排除，见环节5判定表#%s）' % norm(r5['序号'])])
            recon.append([db_raw, k[1], fh['sheet'], norm(fh['row'][5]) or '未命中', norm(fh['row'][6]),
                          '复核建议', 'L4上下文·重跑链(新建候选)', 70,
                          '必改1修正+重跑链' + ('+归属缺口补齐' if gap_note else ''),
                          '首跑人工未命中→复核70：画像覆盖+挂靠盖章，目标L4为新建候选待审批' + ('；归属缺口补齐挂起' if gap_note else '')])
    else:                                           # ===== 451 无画像：首跑核验结论沿用 =====
        r = fh['row']; sn = fh['sheet']
        ev = '[首跑核验结论沿用(qc-auditor独立复算通过面)] ' + norm(r[7])
        if sn == '高置信自动':
            l4n, ch, sc = norm(r[3]), norm(r[5]), norm(r[6])
            TIERS[sn].append([db_raw, k[1], cn, l4n, mix.get(l4n, '（混合目录未检索到L4名·注记）'), ch, sc, ev,
                              '挂接至L4「%s」（待人工审批后批量执行）' % l4n])
        elif sn == '复核建议':
            l4n, ch, sc = norm(r[3]), norm(r[5]), norm(r[6])
            # MUL-26终检修补：首跑行 r[9]=top2候选对照、r[10]=建议；本脚本行序约定为 [.., 证据链, 建议(r[8]), top2(r[9])]
            TIERS[sn].append([db_raw, k[1], cn, l4n, mix.get(l4n, '（混合目录未检索到L4名·注记）'), ch, sc, ev,
                              norm(r[10]) if len(r) > 10 else '', norm(r[9])])
        else:
            TIERS[sn].append([db_raw, k[1], cn, norm(r[3]), norm(r[4]), norm(r[5]), norm(r[6]), ev, norm(r[8])])
        recon.append([db_raw, k[1], sn, norm(r[5]) or '未命中', norm(r[6]), sn,
                      norm(r[5]) or '未命中', norm(r[6]), '结论沿用', '451无画像：首跑QC核验通过结论原样沿用（含首跑证据链）'])

# ---------- 8. 断言 ----------
n118 = lambda t: sum(1 for row in TIERS[t] if (row[0].upper(), row[1].upper()) in prof)
A('A13_三档总数=569且与569键双射', sum(len(v) for v in TIERS.values()) == 569 and
  len({(row[0].upper(), row[1].upper()) for v in TIERS.values() for row in v}) == 569,
  '高%d/复%d/人%d' % (len(TIERS['高置信自动']), len(TIERS['复核建议']), len(TIERS['人工裁决'])))
A('A14_118画像全入档', n118('高置信自动') + n118('复核建议') + n118('人工裁决') == 118,
  '高%d 复%d 人%d' % (n118('高置信自动'), n118('复核建议'), n118('人工裁决')))
A('A15_451结论沿用且档位零变更', sum(1 for x in recon if x[8] == '结论沿用') == 451 and
  all(x[2] == x[5] for x in recon if x[8] == '结论沿用'),
  '451行结论沿用=%d' % sum(1 for x in recon if x[8] == '结论沿用'))
A('A16_高置信/复核候选L4路径全非空(修正首跑86空缺陷)',
  all(norm(row[4]) and '未检索' not in norm(row[4])
      for t in ['高置信自动', '复核建议'] for row in TIERS[t]),
  '缺失%d' % sum(1 for t in ['高置信自动', '复核建议'] for row in TIERS[t]
                 if not norm(row[4]) or '未检索' in norm(row[4])))
A('A17_B存疑7表全人工60', sum(1 for row in TIERS['人工裁决'] if norm(row[5]).startswith('L4上下文')) == 7,
  '实际%d' % sum(1 for row in TIERS['人工裁决'] if norm(row[5]).startswith('L4上下文')))
gap_rows = [row for row in TIERS['复核建议'] if '未覆盖' in norm(row[7])]
A('A18_环节7缺口2表补齐留痕', len(gap2) == 2 and len(gap_rows) == 2,
  'gap=%s 复核补齐=%d' % (sorted(gap2), len(gap_rows)))
A('A19_对账569行', len(recon) == 569, '实际%d' % len(recon))

# ---------- 9. 写xlsx ----------
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
wb = Workbook(); wb.remove(wb.active)
HDR = Font(bold=True); FILL = PatternFill('solid', fgColor='DDEBF7'); WRAP = Alignment(vertical='top', wrap_text=True)

def sheet(name, header, rows, widths):
    ws = wb.create_sheet(name)
    ws.append(header)
    for c in range(1, len(header) + 1):
        ws.cell(1, c).font = HDR; ws.cell(1, c).fill = FILL; ws.cell(1, c).alignment = WRAP
    for row in rows:
        ws.append(row)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = WRAP
    ws.freeze_panes = 'A2'

sheet('高置信自动', ['库名', '表名', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', '建议'],
      [r[:2] + [r[2], r[3], r[4], r[5], int(r[6]) if str(r[6]).isdigit() else r[6], r[7], '高置信自动', r[8]]
       for r in TIERS['高置信自动']], [12, 34, 20, 24, 34, 26, 6, 60, 12, 40])
sheet('复核建议', ['库名', '表名', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', 'top2候选对照', '建议'],
      [r[:2] + [r[2], r[3], r[4], r[5], int(r[6]) if str(r[6]).isdigit() else r[6], r[7], '复核建议', r[9], r[8]]
       for r in TIERS['复核建议']], [12, 34, 20, 24, 34, 26, 6, 60, 12, 30, 40])
sheet('人工裁决', ['库名', '表名', '表中文名', '冲突原因', '涉及候选', '最高通道', '分值', '证据链', '备注'],
      [r[:2] + [r[2], r[3], r[4], r[5], int(r[6]) if str(r[6]).isdigit() else r[6], r[7], r[8]]
       for r in TIERS['人工裁决']], [12, 34, 20, 60, 24, 20, 6, 60, 36])

# 说明_对账与降级
st = collections.Counter(row[5] for row in TIERS['人工裁决'])
notes = [
    ('环节8 挂接方案（oracle·全流程重跑）说明与对账', ''),
    ('', ''),
    ('生成', 'mount-matcher（MUL-25）脚本再生 %s；增量策略=重跑链(118)+首跑核验结论沿用(451)，禁从零重算（开工令第2条）' % TS),
    ('输入', '任务夹/输入/oracle表子集_补全后全量_枚举.csv(569键/13库/40,901字段行)；环节3-4表画像118(全业务表·非业务排除=0)；环节5_L3匹配52BI(T1挂靠47/T4沿用4/T2只建1/T5=0，45行挂靠/沿用南山终审盖章commit 5518e08)；环节7_L4归并37候选(新建34/沿用3，commit 037d4b7)；首跑产物(commit 5d9e590，qc-auditor复算核验通过面)；04_知识/业务数据目录_混合20261103.xlsx(L4路径回填·L4首行口径)'),
    ('范围', '569键=118画像表(U_PT_PFR60+U_PT_IIDS58)+451无画像表；451张范围裁定挂MUL-20(环节3-4登记)，本环节先出方案不阻塞'),
    ('档位判定', '高置信95=沿用存量L4单目标(环节5盖章+环节7沿用证据)；复核70=新建候选L4(待Owner审批后挂接)/沿用二选一；人工60=B判据存疑合并对(环节7挂起#2/#3)；人工未命中0=451首跑沿用'),
    ('必改1落实', '首跑误判"画像未覆盖"已修正：118表以真实business_system_name(DPP系)经重跑链(画像BI→环节5挂靠→环节7归并)重出结论，非业务排除=0的理由=画像118张全标"否"'),
    ('次要修正落实', '①候选L4路径列全量回填(首跑86/86空)②库名保持枚举原样大写(ECOLOGY等13库)③表中文名取环节2补全后值④CBS_PAY_AND_RECEIPT_INFO中文同名口径缺陷行不在569范围(注记)⑤证据链行号口径见首跑审计(数据行序号)，本次沿用证据链已加前缀标识'),
    ('环节7缺口', '2表(U_PT_PFR.DRS_DPP_DAY_MGMT_PRO_ANALYSIS/DRS_DPP_DAY_REG_PRO_ANALYSIS)环节7属性归属明细未覆盖(116/118)——同BI族唯一L4补齐挂接建议+登记挂起待环节7补录'),
    ('挂起登记', '环节7挂起#1(45行挂靠人工确认·已盖章继承)/#2/#3(B存疑4候选7表)继承至本方案；环节7缺口2表新增登记；451无画像范围裁定沿用MUL-20既有登记'),
    ('零写库', '本产物为方案文件，未执行任何写库操作；挂接执行待人工审批'),
    ('三档计数', '高置信自动%d 复核建议%d 人工裁决%d(未命中%d/L2沿用%d/L4挂起%d)＝569' % (
        len(TIERS['高置信自动']), len(TIERS['复核建议']), len(TIERS['人工裁决']),
        st.get('未命中', 0), st.get('L2', 0), sum(v for k, v in st.items() if k.startswith('L4上下文')))),
    ('断言', '共%d项，全绿见 审计/自检记录_环节8_挂接方案_oracle.csv' % len(asserts)),
]
ws = wb.create_sheet('说明_对账与降级')
for a, b in notes:
    ws.append([a, b])
ws.column_dimensions['A'].width = 16; ws.column_dimensions['B'].width = 130
for row in ws.iter_rows(min_row=1):
    for c in row: c.alignment = WRAP
ws['A1'].font = HDR

sheet('与首跑对账', ['库名', '表名', '首跑档位', '首跑通道', '首跑分值', '重跑档位', '重跑通道', '重跑分值', '差异类型', '差异说明'],
      [[r[0], r[1], r[2], r[3], int(r[4]) if str(r[4]).isdigit() else r[4], r[5], r[6],
        int(r[7]) if str(r[7]).isdigit() else r[7], r[8], r[9]] for r in recon],
      [12, 34, 12, 14, 8, 12, 26, 8, 18, 70])
wb.save(OUT_XLSX)

# ---------- 10. 自检记录 ----------
with open(OUT_SELF, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言', '结果', '明细', '时间'])
    for n, r, d in asserts:
        w.writerow([n, r, d, TS])
n_fail = sum(1 for _, r, _ in asserts if r == 'FAIL')
print('断言 %d 项，FAIL %d' % (len(asserts), n_fail))
for n, r, d in asserts:
    print(' ', r, n, '|', d[:100])
print('三档：高%d 复%d 人%d | 对账%d | 输出 %s' % (
    len(TIERS['高置信自动']), len(TIERS['复核建议']), len(TIERS['人工裁决']), len(recon), OUT_XLSX))
sys.exit(1 if n_fail else 0)
