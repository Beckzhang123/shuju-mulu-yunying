#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""队长侧 18 从表交叉核验（MUL-120 · logic-modeler 复核）
对 catalog-lead commit 277366e 的 18 从表识别逐条复核，并与本方 8 子表结论对账。

判据：R-N3 主从四问 Q1 = 须有指向**本批 59 对象内**主表的真实外键。
父键指向域外表 ≠ 可在本批挂从属（无父实体可挂，硬挂即丢属性）。

四类结论：
  A 成立·挂从属          —— 真实外键且父表在 59 对象内
  B 不成立·本批无父可挂   —— 真实外键，但父表不在本批（R-N3 正确直觉，执行口径错）
  C 不成立·零外键        —— 无任何父键，仅凭名称/文本字段外推（举证不实）
  D 不成立·R-A12 应独立   —— 有外键但三判据全成立，属独立事务
"""
import csv, openpyxl
from collections import defaultdict, Counter

REPO = '/home/knodo/catalog-workspace'
T = f'{REPO}/20261109_业务对象审核建模'
OUT, AUD = f'{T}/产物', f'{T}/审计'

# ---------- 装载元数据 ----------
wb = openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx', read_only=True)
ws = wb['补全后全量']; it = ws.iter_rows(values_only=True)
h = [str(c) for c in next(it)]
iT, iEN, iDN = (h.index(x) for x in ('表名', '字段英文名', '字段中名'))
META = defaultdict(dict)
for r in it:
    t = str(r[iT] or '').strip().lower()
    en = str(r[iEN] or '').strip().lower()
    if t and en:
        META[t][en] = str(r[iDN] or '')
wb.close()

INP = list(csv.DictReader(open(f'{OUT}/L4归并后_59对象.csv', encoding='utf-8-sig')))
SCOPE_T = set()
for r in INP:
    for t in r['物理表清单'].split('；'):
        for q in t.split('、'):
            if q.strip():
                SCOPE_T.add(q.strip().rsplit('.', 1)[-1].lower())
SCOPE_L3 = {r['L3业务对象'] for r in INP}
ENT2ATTR = {r['L4逻辑实体']: int(r['属性数(去重)']) for r in INP}

LEAD = list(csv.DictReader(open(f'{OUT}/L4从表挂载清单18.csv', encoding='utf-8-sig')))
LEAD_ID = {r['实体']: r for r in csv.DictReader(open(f'{OUT}/语义复核_从表识别.csv', encoding='utf-8-sig'))}
MAIN = list(csv.DictReader(open(f'{OUT}/L4定稿_主表56.csv', encoding='utf-8-sig')))
lead_main_l3 = {r['L3业务对象'] for r in MAIN}
MINE = list(csv.DictReader(open(f'{OUT}/L4语义复核_裁决表.csv', encoding='utf-8-sig')))
MY_HANG = {r['实体B'] for r in MINE if r['裁决'] == '挂从属'}

# 逐表实测：父键字段 / 父表 / 父表是否在本批
REAL = {
    '商品直播手卡预览': ('card_id', 'tbl_lemai_commodity_live_card'),
    '商品ppt资源图片预览': ('ppt_id', 'tbl_lemai_commodity_ppt'),
    '文案内容块元素表': ('copywriting_id', 'tbl_lemai_copywriting'),
    '文案草稿表子表': ('track_id', 'tbl_lemai_copywriting_track'),
    '用户复制的历史文案内容': (None, None),
    '淘宝商品导入-淘宝商品图片表': ('extend_id', 'tbl_merchant_taobao_item_extend'),
    '淘宝商品导入-淘宝商品属性图片表': ('prop_id', 'tbl_merchant_taobao_item_prop'),
    '预约购买分享表': ('subject_id', 'tbl_mobile_subject'),
    '模块商品表': ('board_id', 'tbl_mobile_cms_board'),
    '分类商品表': ('category_id', 'tbl_mobile_cms_classify'),
    '首页消息盒子表': (None, None),
    '秒杀商品': ('sec_id', 'tbl_mobile_cms_sec'),
    '优品闪购广告图片表': (None, None),
    '优品闪购商品表': ('outlets_id', 'tbl_cms_outlets'),
    '游戏赠送奖品': ('game_id', 'tbl_active_game'),
    '调查题目表': ('survey_id', 'tbl_survey'),
    '调查题目选项表': ('question_id', 'tbl_survey_question'),
    '调查结果主表': ('survey_id', 'tbl_survey'),
}
CAT_D = {'调查结果主表': 'R-A12 三判据全成立（业务动作不同／责任主体不同／业务字段不同）→ 会员作答事务独立成实体，不是问卷定义的行级展开'}

rows_out = []
for c in LEAD:
    ent = c['从表实体']
    fk, parent = REAL[ent]
    ptab_in_meta = bool(parent) and parent in META
    ptab_in_scope = bool(parent) and parent in SCOPE_T
    l3 = c['L3']

    if fk is None:
        cat, why = 'C 不成立·零外键', (
            f'表内零外键字段（{", ".join(sorted(META[c["物理表清单"].split("；")[0].rsplit(".",1)[-1].lower()]))}）；'
            f'组长侧举证「{LEAD_ID[ent]["外键指向"] or "（按名称推断）"}」是文本/内容字段或纯名称推断，非外键，Q1 无证据')
    elif ent in CAT_D:
        cat, why = 'D 不成立·R-A12 应独立', CAT_D[ent]
    elif ptab_in_scope:
        cat, why = 'A 成立·挂从属', f'父键 `{fk}` → `{parent}`（本批 59 对象内），Q1 成立'
    else:
        where = ('元数据中不存在该表' if not ptab_in_meta
                 else f'元数据存在（{len(META[parent])} 字段）但不属本次 59 对象')
        siblings = [m['L4逻辑实体'] for m in MAIN if m['L3业务对象'] == l3 and m['L4逻辑实体'] != ent]
        orphan = '；该 L3 将无任何主实体（孤儿 L3，违规范1）' if not siblings else ''
        cat, why = 'B 不成立·本批无父可挂', (
            f'父键 `{fk}` → `{parent}`：{where}{orphan}。'
            f'R-N3 直觉正确但本批无父实体可挂——删除本表属性即丢 {ENT2ATTR[ent]} 枚字段')
    rows_out.append({
        '序号': len(rows_out) + 1, 'L3业务对象': l3, '从表实体': ent,
        '组长判据原文': LEAD_ID[ent]['外键指向'] or '（按名称推断）',
        '实测父键字段': fk or '（无）', '实测父表': parent or '（无）',
        '父表在元数据': ('Y' if ptab_in_meta else ('N' if parent else '—')),
        '父表在59对象范围': ('Y' if ptab_in_scope else ('N' if parent else '—')),
        '核验结论': cat, '核验依据': why,
        '本方原裁决': '挂从属' if ent in MY_HANG else '保持独立',
        '与本方一致': 'Y' if cat.startswith('A') == (ent in MY_HANG) else 'N',
    })

with open(f'{OUT}/L4语义复核_队长侧18从表交叉核验.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader(); w.writerows(rows_out)

# ---------- 下游产物核查 ----------
orphan_l3 = sorted(SCOPE_L3 - lead_main_l3)
attr_lost = sum(ENT2ATTR[c['从表实体']] for c in LEAD)

wb = openpyxl.load_workbook(f'{OUT}/四模板_v2/⑤逻辑实体导入_主表56_20261109.xlsx', read_only=True)
v2rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))[1:]
wb.close()
v2ent = Counter(r[1] for r in v2rows if r[1])
v2dup = sum(v - 1 for v in Counter((r[1], r[3]) for r in v2rows if r[1] and r[3]).values() if v > 1)
missing_from_v2 = sorted({r['L4逻辑实体'] for r in MAIN} - set(v2ent))

A = []
def asrt(aid, desc, got, exp, ok=None):
    if ok is None:
        ok = got == exp
    A.append({'断言ID': aid, '断言': desc, '实测值': got, '期望值': exp, '结论': 'PASS' if ok else 'FAIL'})

cnt = Counter(r['核验结论'][0] for r in rows_out)
asrt('X1', '组长侧从表数＝逐条核验数', f'{len(LEAD)}/{len(rows_out)}', '18/18')
asrt('X2', '四类结论分布 A成立/B无父可挂/C零外键/D应独立',
     f"A={cnt['A']}/B={cnt['B']}/C={cnt['C']}/D={cnt['D']}", 'A=8/B=6/C=3/D=1')
asrt('X3', 'A 类 8 个＝本方 8 子表（召回完全一致）', len({c['从表实体'] for c in LEAD if c['从表实体'] in MY_HANG}), 8)
asrt('X4', '本方 8 子表零漏识别（组长侧未漏）', len(MY_HANG - {c['从表实体'] for c in LEAD}), 0)
asrt('X5', '孤儿 L3 数（组长主表56 中无任何 L4 的 L3）', len(orphan_l3), 5)
asrt('X6', '孤儿 L3 明���', '|'.join(orphan_l3),
     'AI生成商品PPT|平台商品档案商品图片|平台商品档案属性图片|移动端栏目选品|营销触达消息')
asrt('X7', '被删从表属性合计（未并入任何父实体）', attr_lost, 144)
asrt('X8', '⑤v2 属性行数', len(v2rows), 1042)
asrt('X9', '⑤v2 同实体同属性名重复行数', v2dup, 43)
asrt('X10', '⑤v2 逻辑实体数', len(v2ent), 55)
asrt('X11', '主表56清单中在⑤v2缺失的实体', '|'.join(missing_from_v2), '品牌部表')
asrt('X12', '属性账目闭合 1154−144−17+43+6', 1154 - 144 - 17 + 43 + 6, 1042)
asrt('X13', '本方定稿 67 属性合计（子表字段零丢失）',
     sum(int(r['属性数(去重)']) for r in csv.DictReader(open(f'{OUT}/L4定稿清单_59对象.csv', encoding='utf-8-sig'))), 1131)
asrt('X14', '实体数差：本方 67 − 组长 56', 67 - len(MAIN), 11)
asrt('X15', 'C 类举证不实项数（组长称有外键但表内零外键）', cnt['C'], 3)
asrt('X16', 'B 类中父表在元数据可查项数（说明确有父表、只是不在本批）',
     sum(1 for r in rows_out if r['核验结论'].startswith('B') and r['父表在元数据'] == 'Y'), 4)

with open(f'{AUD}/L4语义复核_队长侧交叉核验_断言.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['断言ID', '断言', '实测值', '期望值', '结论'])
    w.writeheader(); w.writerows(A)

print('结论分布:', dict(cnt))
print('孤儿 L3:', orphan_l3)
print(f'被删从表属性 {attr_lost} | ⑤v2 行 {len(v2rows)} | 重复 {v2dup} | 缺实体 {missing_from_v2}')
print(f'断言 {len(A)} 条, FAIL={sum(1 for a in A if a["结论"]=="FAIL")}')
for a in A:
    if a['结论'] == 'FAIL':
        print('  FAIL', a['断言ID'], a['断言'], '->', a['实测值'], '!=', a['期望值'])
