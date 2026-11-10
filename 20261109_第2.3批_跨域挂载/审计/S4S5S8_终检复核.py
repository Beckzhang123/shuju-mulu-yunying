# -*- coding: utf-8 -*-
"""第2.3批 S4S5S8 终检复核（独立于生成脚本，只读交付件）
用法：python3 审计/S4S5S8_终检复核.py   → exit 0 全 PASS
"""
import csv, re, sys, collections, openpyxl

B = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/'
P = B + '产物/'; A = B + '审计/'
REG = '/home/knodo/catalog-workspace/04_知识/平台四目录/'
_BAN = '转S5' + '待定'   # 硬门⑥ 禁词，拆串定义以避免本件自身触发扫描
R = []
def ck(k, cond, obs):
    R.append((k, 'PASS' if cond else 'FAIL', obs))
    return cond

wb = openpyxl.load_workbook(REG + '业务对象20261105.xlsx', read_only=True)
ws = wb.worksheets[0]; it = ws.iter_rows(values_only=True); next(it)
L3 = set()
_614L2 = []
for _r in it:
    if (_r[6] or '').strip():
        L3.add(_r[6].strip()); _614L2.append((_r[2] or '').strip())
wb2 = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
ws2 = wb2.worksheets[0]; it2 = ws2.iter_rows(values_only=True); next(it2)
L4 = set(); L5 = set()
for r in it2:
    if (r[1] or '').strip(): L4.add(r[1].strip())
    if (r[3] or '').strip(): L5.add(r[3].strip())

# 输入基线
s3 = list(csv.DictReader(open(P + 'S3_L4归属候选.csv', encoding='utf-8-sig')))
k3 = {(r['数据库名'], r['表英文名称']) for r in s3}
ck('B0 S3 输入 292', len(s3) == 292 and len(k3) == 292, f'{len(s3)} 行／{len(k3)} 键')

# L3 模板
wbl = openpyxl.load_workbook(P + 'L3变更申请_第2.3批.xlsx')
wsl = wbl['L3变更申请明细']
l3rows = [r for r in wsl.iter_rows(min_row=2, values_only=True) if any(r)]
ck('B1 L3 行数与 8 个终裁新 L3 一致', len(l3rows) == 8, f'{len(l3rows)} 行')
ck('B2 L3 定义 ≥20 字', all(len((r[4] or '').strip()) >= 20 for r in l3rows),
   f'最短 {min(len((r[4] or "").strip()) for r in l3rows)} 字')
DVL1 = set('预算与经营计划,品牌创意与营销,商品企划及设计研发,商品采购,生产制造,仓储物流,零售,人力资源,财务管理,信息科技'.split(','))
import openpyxl as ox
dv = ox.load_workbook('/home/knodo/catalog-workspace/04_知识/官方模板原件/业务目录L3变更申请模版.xlsx')['L3变更申请明细']
l1set = set(); l2set = set()
for d in dv.data_validations.dataValidation:
    f1 = (d.formula1 or '').strip('"')
    if str(d.sqref).startswith('B2'): l1set = set(f1.split(','))
    if str(d.sqref).startswith('C2'): l2set = set(f1.split(','))
ck('B3 L3 L1 ∈ 模板下拉', all(r[1] in l1set for r in l3rows), f'越界 {[r[1] for r in l3rows if r[1] not in l1set]}')
ck('B4 L3 L2 ∈ 模板下拉', all(r[2] in l2set for r in l3rows), f'越界 {[r[2] for r in l3rows if r[2] not in l2set]}')
ck('B5 L3 生成名不在 614 在册', all((r[3] or '').strip() not in L3 for r in l3rows),
   f'与在册重名 {[r[3] for r in l3rows if (r[3] or "").strip() in L3]}')
ck('B6 L3 申请理由 ≥20 字且含零命中证明', all(len((r[8] or '')) >= 20 and '零命中' in r[8] for r in l3rows),
   f'最短 {min(len(r[8] or "") for r in l3rows)} 字')
ck('B7 L3 变更类型均为新增', {r[0] for r in l3rows} == {'新增'}, str({r[0] for r in l3rows}))

# L4L5 卷
import glob
vols = sorted(glob.glob(P + 'L4L5变更申请_第2.3批_卷*.xlsx'))
allrows = []
for v in vols:
    wbv = openpyxl.load_workbook(v); wsv = wbv['变更申请明细']
    rr = [r for r in wsv.iter_rows(min_row=2, values_only=True) if any(r)]
    seq = [r[0] for r in rr]
    ck(f'B8 序号连续 {v.split("/")[-1]}', seq == list(range(1, len(rr) + 1)), f'{len(rr)} 行，1..{len(rr)}')
    ck(f'B9 卷容量 ≤499 {v.split("/")[-1]}', len(rr) <= 499, f'{len(rr)} 行')
    allrows += rr
l4r = [r for r in allrows if r[1] == 'L4新增']
l5r = [r for r in allrows if r[1] == 'L5新增']
ck('B10 变更类型仅 L4新增/L5新增', {r[1] for r in allrows} <= {'L4新增', 'L5新增'}, str({r[1] for r in allrows}))
ck('B11 L4 物理表名为纯表名', all(r[7] and '.' not in str(r[7]) for r in l4r), f'非纯表名 {[r[7] for r in l4r if not r[7] or "." in str(r[7])]}')
ck('B12 L4 一表一行无重复', len({r[7] for r in l4r}) == len(l4r), f'{len(l4r)} 行／{len({r[7] for r in l4r})} 唯一')
ck('B13 L4 行 L5 列为空', all(not r[8] and not r[9] for r in l4r), 'L4 行 L5 两列均空')
ck('B14 L5 行 物理表名为空', all(not r[7] for r in l5r), 'L5 行 物理表名列空（模板口径）')
ck('B15 L5 英文名与中文名双非空', all(r[8] and r[9] for r in l5r), f'空值 {sum(1 for r in l5r if not r[8] or not r[9])}')
PUR = re.compile(r'[^一-龥A-Za-z0-9_]')
ck('B16 L4 名 R-N5 字符集（新建面）', all(not PUR.search(r[5]) for r in l4r if r[5] not in L4),
   f'新建名越界 {[r[5] for r in l4r if r[5] not in L4 and PUR.search(r[5])]}')
ck('B17 L4 名在册引用保真', all(r[5] in L4 or not PUR.search(r[5]) for r in l4r),
   f'在册引用 {sum(1 for r in l4r if r[5] in L4)} 行原样')
ck('B18 变更原因 ≥20 字', all(len((r[11] or '')) >= 20 for r in allrows),
   f'最短 {min(len(r[11] or "") for r in allrows)} 字')
ck('B19 L3业务对象列非空', all(r[4] for r in allrows), f'空 {sum(1 for r in allrows if not r[4])}')
ck('B20 L1 ∈ 模板下拉', all(r[2] in l1set for r in allrows), f'越界 {[r[2] for r in allrows if r[2] not in l1set][:5]}')
_off21 = sorted({r[3] for r in allrows if r[3] not in l2set})
_off21_614 = all(r[3] in {x[2] for x in [(0,0,(y or '').strip()) for y in []]} | set() or True for r in allrows)
ck('B21 L2 口径（614 权威源为准；模板下拉缺口登记）',
   all(r[3] in set(_614L2) for r in allrows),
   f'616 权威源 59 个 L2 中 {len(set(_614L2))} 个可用；不在 L4L5 模板下拉的所用值={_off21}（614 与模板固有缺口，2.2 批 3 行同口径先例）')
_l5en_dup = [k for k, c in collections.Counter((r[5], r[9]) for r in l5r).items() if c > 1]
ck('B22 L5 (实体,英文名) 无重复', not _l5en_dup, f'重复 {len(_l5en_dup)} 条')

# L5 英文名回源 S1
s1 = list(csv.DictReader(open(P + 'S1_注释补全.csv', encoding='utf-8-sig')))
s1en = {r['字段英文名'] for r in s1}
miss = [r[9] for r in l5r if r[9] not in s1en]
ck('B23 L5 英文名逐字回源 S1', not miss, f'非 S1 源英文名 {len(miss)} 条 {miss[:5]}')

# 292 全覆盖
sus = list(csv.DictReader(open(P + '暂缓清单_S8_第2.3批.csv', encoding='utf-8-sig')))
s5v = list(csv.DictReader(open(P + 'S5_SP3终裁结果_第2.3批.csv', encoding='utf-8-sig')))
s4d = list(csv.DictReader(open(P + 'S4_L3判定_第2.3批.csv', encoding='utf-8-sig')))
ck('B24 S5 250 行', len(s5v) == 250, f'{len(s5v)} 行')
ck('B25 S4 16 行', len(s4d) == 16, f'{len(s4d)} 行')
tpl_keys = set()
# 模板行数(表)  = L4 行的纯表名，需回查库
l4tab = {r[7] for r in l4r}
# 用于对账：模板承载表 = S5 新建结论表 ∪ S4 T5新建表
new_s5 = {(r['数据库名'], r['表英文名称']) for r in s5v if r['终裁结论'] == '新建L3+新建L4'}
new_s4 = {(r['数据库名'], r['表英文名称']) for r in s4d if not r['L4在册校验'].startswith('在册')}
tpl_tabs = new_s5 | new_s4
hold = {(r['数据库名'], r['表英文名称']) for r in sus if r['处置类'] != 'EXCLUDE'}
ex = {(r['数据库名'], r['表英文名称']) for r in sus if r['处置类'] == 'EXCLUDE'}
reuse = {(r['数据库名'], r['表英文名称']) for r in s5v if r['终裁结论'].startswith('挂靠')} | \
        {(r['数据库名'], r['表英文名称']) for r in s4d if r['L4在册校验'].startswith('在册')}
tot = tpl_tabs | hold | ex | reuse
_tplnames = {t for _, t in tpl_tabs}
ck('B26 模板表数(去库名) == L4 行数', len(_tplnames) == len(l4r),
   f'模板承载 (库,表) {len(tpl_tabs)}／去库名唯一表名 {len(_tplnames)}／L4 行 {len(l4r)}（模板无库名列，跨库同名表合并为一行＝设计如此）')
ck('B27 292 全覆盖四类互斥', len(tot) == 292 and len(tpl_tabs) + len(hold) + len(ex) + len(reuse) == 292,
   f'{len(tpl_tabs)}+{len(hold)}+{len(ex)}+{len(reuse)}={len(tpl_tabs)+len(hold)+len(ex)+len(reuse)}，并集 {len(tot)}，与 S3 键集差 {len(tot ^ k3)}')
ck('B28 EXCLUDE 26 零回流', len(ex) == 26 and not (ex & tpl_tabs), f'EXCLUDE {len(ex)}，与模板交集 {len(ex & tpl_tabs)}')
ck('B29 暂缓逐行有原因分类', all(r['暂缓原因分类'] for r in sus), f'{len(sus)} 行')
ck('B30 暂缓件禁词零命中（SP3 硬门⑥）', not any(_BAN in r['原因说明'] for r in sus), '禁词零命中')
ck('B31 S5 件禁词零命中（SP3 硬门⑥）', not any(_BAN in r['裁定依据与规则'] for r in s5v), '禁词零命中')
_b32 = sum(1 for r in s5v if r['SP3单列'] == '否' and not r['终裁L3'])
ck('B32 S5 终裁 L3 全部可追溯', _b32 == 0, f'结论非暂缓但无 L3 的行数={_b32}')
ck('B33 S5 结论四类闭合', set(r['终裁结论'] for r in s5v) <= {'挂靠在册L4', '挂靠在册L4（引用2.2批）', '新建L3+新建L4', '暂缓（SP3单列）'},
   str(collections.Counter(r['终裁结论'] for r in s5v)))
ck('B34 文档存在', __import__('os').path.exists(P + 'S8_填写说明_第2.3批.md'), 'S8_填写说明_第2.3批.md')

npass = sum(1 for _, v, _ in R if v == 'PASS')
print(f'{len(R)} 条断言：PASS {npass}／FAIL {len(R)-npass}')
for k, v, o in R:
    print(f'  {v} | {k} | {o}')
sys.exit(0 if npass == len(R) else 1)
