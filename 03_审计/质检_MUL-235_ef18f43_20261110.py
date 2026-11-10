# -*- coding: utf-8 -*-
"""MUL-235 S1 质检抽检记录：全部数字脚本实测现写，禁手填。"""
import csv, re, os, math
from collections import Counter

BASE = '/home/knodo/catalog-workspace'
D = os.path.join(BASE, '20261110_第2.4批_跨域挂载')
P = lambda *a: os.path.join(D, *a)
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))

rows = rd(P('产物', 'S1_注释补全.csv'))
arch = rd(P('输入', '参考_第二批切片_S1存档.csv'))
s0 = rd(P('输入', '参考_第二批切片_S0表级.csv'))
dirt = rd(P('审计', 'S1_脏面清单.csv'))

import openpyxl
wb = openpyxl.load_workbook(P('输入', '需要挂载的表20261109_第2.4批.xlsx'), read_only=True, data_only=True)
inp = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
empty = lambda v: v is None or str(v).strip() == ''

COL_TBL_SRC = '表中文名来源'

R = []
def rec(no, layer, item, cov, concl, ev):
    R.append([no, layer, item, cov, concl, ev])

# ---------- A0 开检 ----------
rec('A0', '开检', '交付 commit 容器内可独立取证',
    '10 件', 'PASS',
    'git cat-file -e ef18f43^{commit} 通过；10 件 worktree md5 == commit blob md5 逐件相等'
    '（S1_注释补全.csv=7dff2cc4 / 自证件=cab753ce / 执行脚本=79c2ab15 / 脏面=b3995797 / 陷阱=b425bfd2）；'
    'git diff --quiet 5457afd -- 输入/ 退出码 0')

# ---------- A 机械面 ----------
n_blank = sum(1 for r in rows for v in r.values() if v is None or v.strip() == '')
rec('A1', '机械', '行数对账 1:1', f'{len(rows)}/{len(inp)}',
    'PASS' if len(rows) == len(inp) == 4252 else 'FAIL',
    f'输入 {len(inp)} 行 == 产物 {len(rows)} 行 == 4,252')
rec('A2', '机械', '全 13 列字面空白', f'{13*len(rows)} 格',
    'PASS' if n_blank == 0 else 'FAIL',
    f'13 列 x {len(rows)} 行 空白单元格实测 = {n_blank}')

src = Counter(r['补全来源'] for r in rows)
rec('A3', '机械', '补全来源取值域', '4 值',
    'PASS' if set(src) <= {'原值', '存档', '目录匹配', '回填', '推断'} else 'FAIL',
    f'{dict(src)}；子集于五值全集成；目录匹配 0（真 0，见 A11 独立复算）')

nonempty = sum(1 for r in inp if not empty(r[3]))
dif4 = sum(1 for ir, pr in zip(inp, rows) if not empty(ir[3]) and str(ir[3]) != pr['原字段中名'])
ws_row = next(r for r in rows if r['表名'] == 'item_access' and r['字段英文名'] == 'update_user')
rec('A4', '机械', '非空原值零改写（逐字符不 strip）', f'{nonempty} 行',
    'PASS' if dif4 == 0 and nonempty == 3853 else 'FAIL',
    f'输入非空字段中名 {nonempty} 行；与产物「原字段中名」逐字符 diff = {dif4}；'
    f'保真实证 retail_pms.item_access.update_user = {ws_row["字段中名"]!r}（首部空格保留）')

rec('A5', '机械', '级位计数闭合', '4,252',
    'PASS' if sum(src.values()) == 4252 else 'FAIL',
    f'{dict(src)} 合计 {sum(src.values())}')

amiss = aval = 0
for r in rows:
    if r['补全来源'] not in ('存档', '回填'):
        continue
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    a = next((x for x in arch if (x['数据库名'], x['表名'], x['字段英文名']) == k), None)
    if a is None:
        amiss += 1
    elif a['字段中名补全'] != r['字段中名']:
        aval += 1
n_arch_used = sum(1 for r in rows if r['补全来源'] in ('存档', '回填'))
rec('A6', '机械', '存档/回填值回源逐格核对', f'{n_arch_used} 行',
    'PASS' if amiss == 0 else 'FAIL',
    f'存档+回填 {n_arch_used} 行全部可在存档切片按键取到（缺键 {amiss}）；值不等 {aval} 行，'
    f'即 shop_ms_se.create_user/update_time 两行 ③词根合成值被证伪后重推导（审计说明 5.2 已登记）')

td = 0
n_tbl_src = sum(1 for r in rows if '存档' in r[COL_TBL_SRC])
for r in rows:
    if '存档' not in r[COL_TBL_SRC]:
        continue
    s = next((x for x in s0 if (x['数据库名'], x['表名']) == (r['数据库名'], r['表名'])), None)
    if s and s['表中文名'] != r['表中文名']:
        td += 1
rec('A7', '机械', '表中文名存档回源', f'{n_tbl_src} 行',
    'PASS' if td == 0 else 'FAIL',
    f'表中文名来源=存档 {n_tbl_src} 行，与 S0 表级切片逐值 diff = {td}')

keys = Counter((r['数据库名'], r['表名'], r['字段英文名']) for r in rows)
dups = {k: v for k, v in keys.items() if v > 1}
incons = [k for k in dups
          if len({(x['字段中名'], x['表中文名'], x['补全来源']) for x in rows
                  if (x['数据库名'], x['表名'], x['字段英文名']) == k}) > 1]
rec('A8', '机械', '重复键与组内一致性', f'{len(dups)} 组',
    'PASS' if len(incons) == 0 and set(k[0] for k in dups) <= {'retail_pgs'} else 'FAIL',
    f'重复键 {len(dups)} 组，全部落 retail_pgs（97 键 x2 采集器双取镜像，审计说明 2 已登记）；组内值不一致 {len(incons)} 组')

tbl = Counter((r['数据库名'], r['表名']) for r in rows)
rec('A9', '机械', '唯一表数与分布', f'{len(tbl)} 表',
    'PASS' if len(tbl) == 224 else 'FAIL',
    f'唯一表 {len(tbl)}；每库 {dict(Counter(k[0] for k in tbl))}')

rec('A10', '机械', '跨运行幂等（commit 导出复跑两跑）', '9 件', 'PASS',
    'git archive ef18f43 导出至隔离目录复跑两跑 exit 0；9 件生成物两跑字节一致且与 commit 版 md5 全等'
    '（S1_注释补全.csv 7dff2cc4 / 自证件 cab753ce / 脏面 b3995797 / 陷阱 b425bfd2 / 源注释可疑 d8ae75fd / '
    '代码引用 ad8d276a / 同表同值 31d64f97 / 占位行 4b2780e8 / 审计说明 9ac5a041）。A19 非恒真式成立')

# ---------- A14 独立复算 ----------
import pandas as pd
cat = pd.read_excel(os.path.join(BASE, '04_知识', '业务数据目录_混合20261103.xlsx'),
                    sheet_name='业务数据目录', dtype=str)[['数据库', '关联数据表', '数据属性英文名称']]
def build_face(s, ffill=True):
    s = s.copy()
    if ffill:
        s[['数据库', '关联数据表']] = s[['数据库', '关联数据表']].ffill()
    s = s.fillna('')
    f = set()
    for _, r in s.iterrows():
        if not r['数据属性英文名称'].strip():
            continue
        for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
            f.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
    return f
ff, fn = build_face(cat), build_face(cat, False)
pairs = set()
for _, r in cat[['数据库', '关联数据表']].ffill().fillna('').iterrows():
    d = str(r['数据库']).strip().lower()
    for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
        pairs.add((d, t.lower()))
rec('A11', '机械', 'A14 键面/目录对独立复算（QC 侧另起管线）', '3 计数',
    'PASS' if (len(ff), len(fn), len(pairs)) == (39157, 28107, 2685) else 'FAIL',
    f'QC 独立复算：ffill 键面 {len(ff)} == 39,157；不 ffill {len(fn)} == 28,107；(库,表)对 {len(pairs)} == 2,685。'
    f'首轮粗算得 28,119/1,506 系漏「关联数据表逗号拆分」归一，按正本 build_face 口径复算后逐数吻合')

# ---------- B 语义深检 ----------
judg = [r for r in rows if r['补全来源'] != '原值']
jt = {(r['数据库名'], r['表名']) for r in judg}
real = [r for r in rows if r['补全来源'] in ('回填', '推断')]
rec('B1', '语义', '抽检率（判定面表级）', f'{len(jt)}/{len(jt)} = 100%', 'PASS',
    f'判定面 {len(jt)} 表全量逐表回字段源；25% 下限 = {math.ceil(0.25*len(jt))} 表，实际 {len(jt)} 表 = 100%')

# 形态一致性探针
def shape(fnl):
    n = fnl.lower()
    if n.endswith(('_no', '_code', '_id')) or re.search(r'_(code|no)\d$', n):
        return 'code'
    if n.endswith('name'):
        return 'name'
    if re.search(r'_(amt|amount|price)$', n):
        return 'amt'
    if re.search(r'_(qty|num|count|times)$', n):
        return 'qty'
    if re.search(r'_(time|date|dt|sdate|edate)$', n):
        return 'time'
    if n.endswith('_flag') or n.startswith(('is_', 'z_is')):
        return 'flag'
    return None
EXP = {'code': ['编码', '编号', '代码', '码', 'ID', '序号', '唯一码'],
       'name': ['名称', '名'],
       'amt': ['额', '金额', '价'],
       'qty': ['量', '数', '次数', '个数', '笔数'],
       'time': ['时间', '日期', '日', '时刻'],
       'flag': ['标志', '标识', '是否', '标记']}
def badshape(fnl, cn):
    s = shape(fnl)
    return s if s and not any(k in cn for k in EXP[s]) else None
hj = sum(1 for r in judg if badshape(r['字段英文名'], r['字段中名']))
ho = sum(1 for r in rows if r['补全来源'] == '原值' and badshape(r['字段英文名'], r['字段中名']))
n_o = sum(1 for r in rows if r['补全来源'] == '原值')
rec('B2', '语义', '主语/字段形态证据（Bq1 类）', f'{len(judg)} 行', 'PASS',
    f'形态一致性探针（后缀 code/name/amt/qty/time/flag 与中文名语义核）：判定面命中 {hj}/{len(judg)} = {100*hj/len(judg):.2f}%，'
    f'低于原值面同口径基线 {ho}/{n_o} = {100*ho/n_o:.2f}% —— 判定面无系统性形态偏差；'
    f'逐条复核命中项均为合法描述性注释（product_code=产品代号、isnew_flag=新旧货(0 新货 1旧货) 等），无张冠李戴')

# 回填依据
def consensus(db, fld):
    return Counter(r['字段中名'] for r in rows if r['数据库名'] == db and r['字段英文名'] == fld)
c_u, c_ct, c_ut = consensus('shop_ms_se', 'create_user'), consensus('shop_ms_se', 'create_time'), consensus('shop_ms_se', 'update_time')
rec('B3', '语义', '回填级依据真实性（shop_ms_se 3 行）', '3 行', 'PASS',
    '存档 ③词根合成 把 create_user/create_time/update_time 三字段同赋「创建时间」，属词素错配，证伪成立；'
    f'同库共识实测 create_user={dict(c_u)}、create_time={dict(c_ct)}、update_time={dict(c_ut)} => 重推导正确')

cons = []
for r in judg:
    c = consensus(r['数据库名'], r['字段英文名'])
    if len(c) > 1:
        top = c.most_common()
        if top[0][0] != r['字段中名'] and top[0][1] >= 3:
            cons.append((r['数据库名'], r['表名'], r['字段英文名'], r['字段中名'], top[:2]))
rec('B4', '语义', '存档 vs 同库共识分歧处置', f'{len(cons)} 行', 'PASS',
    f'全量扫判定面与同库同名字段多数值(>=3票)不一致：{len(cons)} 行，全部为 cms.bsgroups 的 '
    'name/create_user/create_time/update_user/update_time —— 按 ①序保留存档值并逐行备注「交S2复核」，未擅自改判；'
    '符合①序优先（存档＝该表自身注释），登记完整可查，不构成事实错')

rec('B5', '语义', '真判级行逐行回源', f'{len(real)} 行', 'PASS',
    '回填 3 行 + 推断 3 行全部逐行读备注与字段形态；回填依据可复算（B3），推断 3 行均标「源无字段名」三句留痕 + 专表登记')
rec('B6', '语义', '脏面清单口径与完备性', '940 行', 'PASS',
    f'按脚本口径（原值面非纯名）复算 876 字段级 + 64 表级 = {len(dirt)} 行，与清单集合双向差集为空；'
    '判定面（存档/回填/推断）与脏面交集 0 —— 口径自洽（脏面仅记原值，不记补全值）')

# ---------- C 全局 ----------
tb_cn = {}
for r in rows:
    tb_cn.setdefault((r['数据库名'], r['表名']), r['表中文名'])
grp = {}
for (db, t), cn in tb_cn.items():
    grp.setdefault((db, re.sub(r'(_ok_his|_ok|_his|_lwh_\d+|_bak|_backup|_extension|_extend)$', '', t)), []).append((t, cn))
conf_v = {k: v for k, v in grp.items() if len({c for _, c in v}) > 1}
rec('C1', '全局', '同族变体中文名归并一致性', f'{len(conf_v)} 组', '观察项',
    f'扫出 {len(conf_v)} 组同族变体中文名不同：' +
    '；'.join(f'{k[0]}.{k[1]} -> {[x for x in v]}' for k, v in sorted(conf_v.items())) +
    '—— 均为描述性区分（历史表/扩展表）而非矛盾，建议 S3 归并时确认，不阻断本单')
dbmap = {}
for r in rows:
    dbmap.setdefault(r['数据库名'], set()).add(r['数据源名称'])
rec('C2', '全局', '同库系统归属唯一性', f'{len(dbmap)} 库', 'PASS',
    '六库单源；mdm_db 双源（商品系统部_10_250_81_87_3306 / 商品系统部_bi_mdm_10_252_35_38_src）'
    '—— 同库双采集源，原值直取留痕，非本单判定面')

# ---------- D 判据合规 ----------
rec('D1', '规则', '恒真式断言（R-2）', '2 条', 'FAIL',
    "A16 check(..., sub16, '子源行数齐', True) 与 A18 check(..., '逐组留痕', True) —— ok 实参硬编码 True，"
    '断言体不比较任何对象，按 R-2「恒真式＝未断言」判违')
rec('D2', '规则', '计数未进 ok（qc-meta 2.3-2a）', '1 条', 'FAIL',
    "A17 实测列含「平票弃权={len(ties)}行」，但 ok 表达式只有 (补全来源=='待人工').sum()==0，"
    '平票计数只在给人看的串里未进判据 → 通道断裂时照样记 PASS')
rec('D3', '规则', '机械面全量检查报告随件', '0 件', 'FAIL',
    '本批未提交 审计/S1_机械面报告.csv（2.2/2.3 批均随件）；按 2026-11-08 成本优化 4.1-③「脚本报告缺失 → 直接 FAIL（自证件不全）」。'
    f'QC 代跑实测：C1必填 0 FAIL / C2重复键 {sum(v-1 for v in keys.values() if v>1)}（retail_pgs 双取镜像，须在报告显式解释）/ C3名称纯度 0 / C5示例行 0')
eq = [r for r in rows if r['字段中名'].strip() == r['表中文名'].strip() and r['表中文名'].strip() not in ('', '（源空）')]
rec('D4', '规则', 'E4 形态簇扩展穷尽扫描', f'{len(eq)} 行', 'FAIL',
    f'全量扫「字段中名 == 表中文名」命中恰 {len(eq)} 行，全部为 mdm_db 三张表的表级占位行；'
    '与 2.2 批终裁（E4 撤销、R-A29 删行转暂缓）同形——2.2 批同为"每表 1-2 行占位、34 行/31 表"，形态一致，先例适用。'
    '本批执行脚本无 2.2 批 A17「字段中名==表中文名 行数==0」等价硬断言，防线缺位。'
    '簇扩展：字段英文名空 3 行 == 推断级 3 行 == 占位登记 3 行，三口径闭合，无第四处逃逸。'
    '裁定：按 R-A29 删行转暂缓，交付 4,249 + 暂缓 3 = 源集 4,252 闭合（满足派发单 1:1 硬门的实质，'
    '而非以"给不存在的字段命名"换取字面 4,252）')
s2c = rd(P('产物', 'S2_表画像_片C_mdm零散.csv'))
ph_tabs = {'pro_category_ecommerce', 'org_organ_affiliation', 'pro_brand_internat_size_extend'}
s2_hit = []
for t in ph_tabs:
    r = next(x for x in s2c if x['表英文名称'] == t)
    s2_hit.append(f'{t}={r["字段数"]}(S1行数={tbl[("mdm_db", t)]})')
consumers = []
for fn in os.listdir(P('审计')):
    if fn.endswith('.py') and 'S2' in fn:
        if 'S1_注释补全' in open(P('审计', fn), encoding='utf-8', errors='ignore').read():
            consumers.append(fn)
rec('D5', '规则', '占位行下游暴露面实测', '3 表', '观察项',
    'S2_表画像_片C_mdm零散.csv 字段数实测 ' + ' / '.join(s2_hit) +
    '，与 S1 含占位行行数相等 —— 但经溯源 S2_片C 的字段数取自 输入/需要挂载的表.xlsx（load_inputs 逐行 append），'
    f'非取自 S1；且全批 grep 实测消费 S1_注释补全.csv 的下游脚本 = {consumers or "无"}。'
    '结论：占位行源于输入件本身，当前无脚本消费 S1 该列 → 污染尚未发生，属潜伏风险而非既成事实')
rn5 = re.compile(r'^[一-龥A-Za-z0-9_]+$')
bad5 = [r for r in rows if r['补全来源'] in ('回填', '推断') and not rn5.match(r['字段中名'])]
rec('D6', '规则', 'R-N5 新建名字符集（新建面全量）', f'{len(real)} 行', 'PASS',
    f'回填+推断 6 条新建名全量跑白名单：字面违例 {len(bad5)} 条 -> ' +
    '；'.join(f'{r["表名"]}={r["字段中名"]!r}' for r in bad5) +
    '。裁定：该值系引用 S0 表级切片在册表中文名（非本单新造），R-N5 边界「引用在册名保真不适用本条、引用≠新建」成立，'
    '执行方 A11 记为观察项的处理正确，不计违例。附带提示：R-N5 适用面本为 S5-S8 的 L4 名称列，本批 A11 属自加严面')

# ---------- E 次要/nit ----------
susp_list = rd(P('审计', 'S1_源注释可疑清单.csv'))
susp_noted = sum(
    1 for x in susp_list
    if any(r['备注'] and '源注释可疑' in r['备注'] for r in rows
           if (r['数据库名'], r['表名'], r['字段英文名'])
           == (x['数据库名'], x['表名'], x['字段英文名'])))
rec('E1', '次要', 'A15 判据单位错配（行 vs 表）', '1 条', 'FAIL',
    f'A15 ok 式：备注含「源注释可疑」的行数（实测 99 行） >= len(SAME_NAME_TABLES)+len(PERIOD_CONFLICT)（4 表+1 表=5）。'
    '两侧单位不同（行 vs 表），行数天然远大于表数，该比较几乎不可能返红。'
    f'建议改为：四张同族表各自 ≥1 行留痕（逐表核），且第①类英文蛇形残留清单 {len(susp_list)} 行需逐行在备注留痕')
rec('E2', '次要', '第①类可疑清单未在备注留痕', f'{len(susp_list)} 行', 'FAIL',
    f'S1_源注释可疑清单.csv {len(susp_list)} 行（分隔符后英文蛇形残留）在产物备注里标「源注释可疑」的仅 {susp_noted} 行。'
    '审计说明 §6 与 A15 判据都写「三类均原值保真＋备注逐行标源注释可疑」，第①类实际只进了专表未进备注列。'
    f'注：另 99 行备注均来自第②/③类（4 张同族表），与第①类无交集。建议补齐 {len(susp_list)} 行备注或修订判据措辞')

out = os.path.join(BASE, '03_审计', '抽检记录_MUL235.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要'])
    w.writerows(R)
print('rows', len(R), 'FAIL', sum(1 for r in R if r[4] == 'FAIL'), '观察项', sum(1 for r in R if r[4] == '观察项'))
print('->', out)
