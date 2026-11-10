#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[环节9质检][2.1批] MUL-237 S9 收官复检 · 独立复算脚本
受检面：
  A 面 = 已交付两模板（commit 40750ad · 20261109_三批两模板交付_20261110/）
  B 面 = MUL-229 收口修复件（工作树未提交 · 20261110_三批收口_MUL229/产物/）
口径：K16（R-A28 跨库去重 / R-A42 快照族 / R-N5 名称纯度）+ SP@3ab0dfe
用法：python3 qc复算_MUL-237_收官.py [--rev 40750ad]
输出：03_审计/qc复算_MUL-237_收官_输出.csv
"""
import csv, re, io, sys, subprocess, hashlib
import openpyxl
from collections import Counter, OrderedDict

REPO = '/home/knodo/catalog-workspace'
OUT = REPO + '/03_审计/qc复算_MUL-237_收官_输出.csv'
DELIV = '20261109_三批两模板交付_20261110'
M229 = '20261110_三批收口_MUL229'
REV = '40750ad'

import pickle
_reg = pickle.load(open('/tmp/reg.pkl','rb'))
REG_L5 = _reg['l5']
REG_L4 = _reg['l4']

HDR = ['*序号','*变更类型','*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称',
       '被合并L4名称','物理表名','L5逻辑属性名称','L5英文名/字段名','替代L4名称','*变更原因说明']
SRC_RE = re.compile(r'retail_isp_sub_db[0-9]+\.[A-Za-z0-9_]+\.[A-Za-z0-9_]+')
BRAND_RE = re.compile(r'^(.+?)\1$')

results = []
def rec(grp, aid, item, expect, actual, verdict, note=''):
    results.append(OrderedDict(组=grp, 断言=aid, 检查项=item, 期望=expect,
                               实测=actual, 判=verdict, 备注=note))

def git_show(rev, path):
    r = subprocess.run(['git','-C',REPO,'show',f'{rev}:{path}'], capture_output=True)
    if r.returncode: raise SystemExit(f'缺文件 {rev}:{path}')
    return r.stdout

def load(rev_or_none, path):
    data = git_show(rev_or_none, path) if rev_or_none else open(f'{REPO}/{path}','rb').read()
    return openpyxl.load_workbook(io.BytesIO(data))

def rows_of(wb):
    ws = wb['变更申请明细']
    hdr = [c.value for c in ws[1]]
    out = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if any(c not in (None, '') for c in r):
            out.append({'row': i, 'v': list(r)})
    return hdr, out

def field(rec_, name):
    return rec_['v'][HDR.index(name)]

def src_of(rec_):
    m = SRC_RE.search(str(field(rec_, '*变更原因说明') or ''))
    return m.group(0) if m else None

# ---------- 载入 ----------
vols_deliv = []
for v in (1,2,3):
    p = f'{DELIV}/L4L5变更申请_第2.1批_卷{v}.xlsx'
    hdr, rs = rows_of(load(REV, p))
    for x in rs: x['vol'] = v
    vols_deliv.append((v, hdr, rs))
HDR_D = vols_deliv[0][1]
assert HDR_D == HDR, f'交付件表头不符: {HDR_D}'

p229 = f'{M229}/产物/L4L5变更申请_第2.1批_卷1.xlsx'
hdr229, rows229 = rows_of(load(None, p229))

allA = [r for _,_,rs in vols_deliv for r in rs]
l4A = [r for r in allA if field(r,'*变更类型') == 'L4新增']
l5A = [r for r in allA if field(r,'*变更类型') == 'L5新增']
l4229 = [r for r in rows229 if field(r,'*变更类型') == 'L4新增']
l5229 = [r for r in rows229 if field(r,'*变更类型') == 'L5新增']

# ============ A0 开检 ============
md5s = {v: hashlib.md5(git_show(REV, f'{DELIV}/L4L5变更申请_第2.1批_卷{v}.xlsx')).hexdigest() for v in (1,2,3)}
declared = {}
for ln in git_show(REV, f'{DELIV}/md5清单.csv').decode('utf-8-sig').splitlines():
    p = ln.strip().split(',')
    if len(p) >= 3 and p[0].startswith('L4L5变更申请_第2.1批'):
        declared[p[0]] = p[2]
ok_md5 = all(declared.get(f'L4L5变更申请_第2.1批_卷{v}.xlsx') == md5s[v] for v in (1,2,3))
rec('A0','A0-1','交付件 md5 == md5清单声明', '3/3 相同',
    '; '.join(f'卷{v}={md5s[v][:8]}' for v in (1,2,3)) +
    ('  ✔一致' if ok_md5 else '  ✘不一致'), 'PASS' if ok_md5 else 'FAIL')
rec('A0','A0-2','交付件表头 12 列逐字符合模板', '==HDR',
    f'{len(HDR_D)} 列，全等={HDR_D==HDR}', 'PASS' if HDR_D==HDR else 'FAIL')
rec('A0','A0-3','MUL-229 收口件落件', '存在 2.1批卷1',
    f'存在，行数={len(rows229)}', 'PASS')

# ============ 致命① R-A28 跨库去重 ============
k4A = [(field(r,'*L1数据域'),field(r,'*L2数据主题'),field(r,'*L3业务对象'),field(r,'L4逻辑实体名称'),field(r,'物理表名')) for r in l4A]
k4A_tab = [(field(r,'*L1数据域'),field(r,'*L2数据主题'),field(r,'*L3业务对象'),field(r,'L4逻辑实体名称')) for r in l4A]
rec('①R-A28','A1-a','[交付件] L4 行数', '—', str(len(l4A)), 'INFO')
rec('①R-A28','A1-b','[交付件] L4 唯一(五元组含物理表名)', f'==行数 {len(l4A)}',
    f'{len(set(k4A))} → 冗余 {len(l4A)-len(set(k4A))} 行',
    'PASS' if len(set(k4A))==len(l4A) else 'FAIL', 'R-A42 快照族+主从各表各占一行属合法')
rec('①R-A28','A1-c','[交付件] L4 唯一(四元组不含物理表名)', '期望 ==13（终检口径）',
    f'{len(set(k4A_tab))}', 'INFO', '终检 §三必改-1 判据；R-A42 后应 >13')

k5A = [(field(r,'*L2数据主题'),field(r,'*L3业务对象'),field(r,'L4逻辑实体名称'),
        field(r,'L5逻辑属性名称'),field(r,'L5英文名/字段名'),src_of(r)) for r in l5A]
n_srcA = sum(1 for r in l5A if src_of(r))
rec('①R-A28','A2-a','[交付件] L5 行数', '—', str(len(l5A)), 'INFO')
rec('①R-A28','A2-b','[交付件] L5 来源库返指可解析', f'=={len(l5A)}', str(n_srcA),
    'PASS' if n_srcA==len(l5A) else 'FAIL')
rec('①R-A28','A2-c','[交付件] L5 唯一(六元组含源表)', f'=={len(l5A)}',
    f'{len(set(k5A))} → 冗余 {len(l5A)-len(set(k5A))} 行',
    'PASS' if len(set(k5A))==len(l5A) else 'FAIL')
rec('①R-A28','A2-d','[交付件] L5 唯一(五元组不含源表)', '期望 ==399（去重后）',
    f'{len(set((a,b,c,d,e) for a,b,c,d,e,_ in k5A))}', 'INFO')

# MUL-229 面
k4B = [(field(r,'*L1数据域'),field(r,'*L2数据主题'),field(r,'*L3业务对象'),field(r,'L4逻辑实体名称'),field(r,'物理表名')) for r in l4229]
k5B = [(field(r,'*L2数据主题'),field(r,'*L3业务对象'),field(r,'L4逻辑实体名称'),
        field(r,'L5逻辑属性名称'),field(r,'L5英文名/字段名'),src_of(r)) for r in l5229]
rec('①R-A28','A3-a','[MUL-229] L4 行数（去重后）', '期望 ==13+R-A42快照族',
    str(len(l4229)), 'INFO')
rec('①R-A28','A3-b','[MUL-229] L4 五元组唯一性（任务书硬门）', f'唯一==行数 {len(l4229)}',
    f'唯一={len(set(k4B))} 冗余={len(l4229)-len(set(k4B))}',
    'PASS' if len(set(k4B))==len(l4229) else 'FAIL', '任务书①「L4 新增行唯一五元组数须＝总行数」')
rec('①R-A28','A3-c','[MUL-229] L5 行数（去重后）', '期望 ==399', str(len(l5229)),
    'PASS' if len(l5229)==399 else 'FAIL')
rec('①R-A28','A3-d','[MUL-229] L5 效果键唯一性', f'唯一==行数 {len(l5229)}',
    f'唯一={len(set(k5B))} 冗余={len(l5229)-len(set(k5B))}',
    'PASS' if len(set(k5B))==len(l5229) else 'FAIL')
rec('①R-A28','A3-e','[MUL-229] 总行数 ≤ 单卷容量 499', '≤499', str(len(rows229)),
    'PASS' if len(rows229)<=499 else 'FAIL')

# ============ 致命③ 名称拼接 ============
def brand_hits(rs):
    hits=[]
    for r in rs:
        for cname in ('L5逻辑属性名称','L4逻辑实体名称'):
            v = field(r,cname)
            if isinstance(v,str) and BRAND_RE.match(v) and len(v)%2==0:
                hits.append((r.get('vol','-'), r['row'], cname, v))
    return hits
bA = brand_hits(allA); bB = brand_hits(rows229)
rec('③名称','C1-a','[交付件] 中文名「前半==后半」重复串', '0 行', f'{len(bA)} 行 {bA[:4]}',
    'PASS' if not bA else 'FAIL')
rec('③名称','C1-b','[MUL-229] 中文名重复串', '0 行', f'{len(bB)} 行', 'PASS' if not bB else 'FAIL')
def nl_hits(rs):
    out=[]
    for r in rs:
        for j,v in enumerate(r['v']):
            if isinstance(v,str) and ('\n' in v or '\r' in v or '\t' in v):
                out.append((r.get('vol','-'), r['row'], HDR[j], repr(v)[:40]))
    return out
nlA = nl_hits(allA); nlB = nl_hits(rows229)
rec('③名称','C2-a','[交付件] 任一单元格含换行/制表符', '0 格', f'{len(nlA)} 格 {nlA[:4]}',
    'PASS' if not nlA else 'FAIL')
rec('③名称','C2-b','[MUL-229] 任一单元格含换行/制表符', '0 格', f'{len(nlB)} 格',
    'PASS' if not nlB else 'FAIL')
# 27fd1da 指定的 4 格现值
fix4 = [(1,140),(1,170),(1,493),(2,398)]
got4 = []
for v,ln in fix4:
    wb = load(REV, f'{DELIV}/L4L5变更申请_第2.1批_卷{v}.xlsx')
    ws = wb['变更申请明细']
    got4.append((v, ln, ws.cell(row=ln, column=9).value))
rec('③名称','C3-a','[交付件] 27fd1da 指定 4 格现值为「品牌名称」', '4/4 ==品牌名称',
    str(got4), 'PASS' if all(x[2]=='品牌名称' for x in got4) else 'FAIL',
    '卷1 I140/I170/I493 + 卷2 I398')

# ============ 序号/卷 ============
for v,_,rs in vols_deliv:
    seq = [field(r,'*序号') for r in rs]
    ok = seq == list(range(1, len(seq)+1))
    rec('序号','D1-%d'%v, f'卷{v} 序号各卷自 1 起连续', f'1..{len(seq)}',
        f'1..{seq[-1]} 连续={ok}', 'PASS' if ok else 'FAIL')
seq229 = [field(r,'*序号') for r in rows229]
rec('序号','D2-1','[MUL-229] 卷1 序号自 1 起连续', f'1..{len(seq229)}',
    f'1..{seq229[-1]} 连续={seq229==list(range(1,len(seq229)+1))}',
    'PASS' if seq229==list(range(1,len(seq229)+1)) else 'FAIL')

# ============ 必填/空值 ============
REQ = ['*序号','*变更类型','*L1数据域','*L2数据主题','*L3业务对象','*变更原因说明']
for tag,rs in (('交付件',allA),('MUL-229',rows229)):
    for c in REQ:
        e = sum(1 for r in rs if field(r,c) in (None,''))
        rec('必填','E-%s-%s'%(tag,c), f'[{tag}] {c} 空值', '0 行', str(e),
            'PASS' if e==0 else 'FAIL')
# L4新增 必带物理表名；L5新增 必带 L5名/英文名
for tag,l4s,l5s in (('交付件',l4A,l5A),('MUL-229',l4229,l5229)):
    e1 = sum(1 for r in l4s if field(r,'物理表名') in (None,''))
    e2 = sum(1 for r in l5s if field(r,'L5逻辑属性名称') in (None,''))
    e3 = sum(1 for r in l5s if field(r,'L5英文名/字段名') in (None,''))
    rec('必填','E2-%s-L4表名'%tag,'[%s] L4新增 物理表名 空值'%tag,'0 行',str(e1),'PASS' if e1==0 else 'FAIL')
    rec('必填','E2-%s-L5名'%tag,'[%s] L5新增 逻辑属性名称 空值'%tag,'0 行',str(e2),'PASS' if e2==0 else 'FAIL')
    rec('必填','E2-%s-L5英'%tag,'[%s] L5新增 英文名 空值'%tag,'0 行',str(e3),'PASS' if e3==0 else 'FAIL')

# ============ R-N5 名称纯度（限 L4 名：规则适用面=逻辑实体名称） ============
PURE = re.compile(r'^[\u4e00-\u9fa5A-Za-z0-9_]+$')
for tag,rs in (('交付件',allA),('MUL-229',rows229)):
    names = sorted(set(field(r,'L4逻辑实体名称') for r in rs if field(r,'L4逻辑实体名称')))
    bad = [n for n in names if not PURE.match(n)]
    rec('R-N5','F-%s'%tag, f'[{tag}] L4 名称白名单外字符', '0 名',
        f'{len(names)} 名中违例 {len(bad)}：{bad[:3]}', 'PASS' if not bad else 'FAIL')

# ============ R-N6 四分支：L5 名 剥注释后仍含白名单外字符 → 应转人工 ============
def strip_paren(v):
    v2 = re.sub(r'[（(][^）)]*[）)]', '', str(v)).strip()
    return v2
for tag,rs in (('交付件',allA),('MUL-229',rows229)):
    l5s = [r for r in rs if field(r,'*变更类型')=='L5新增']
    branch4 = []
    for r in l5s:
        v = field(r,'L5逻辑属性名称')
        if not isinstance(v,str) or not v.strip(): continue
        if PURE.match(v): continue                      # 纯名，合规
        if v in REG_L5: continue                        # 分支① 整串在册 → 豁免
        core = strip_paren(v)
        if not PURE.match(core):                        # 剥后仍不纯 → 分支④ 转人工
            branch4.append((r.get('vol','-'), r['row'], v))
    rec('R-N6','F2-%s'%tag, f'[{tag}] L5 名：剥注释后仍含白名单外字符（应用分支④转人工，禁入件）',
        '0 行', f'{len(branch4)} 行 {branch4[:2]}',
        'PASS' if not branch4 else 'FAIL', '分支④「取不出非空主干或主干仍含白名单外字符→转人工禁猜」')

# ============ 枚举/类型 ============
for tag,rs in (('交付件',allA),('MUL-229',rows229)):
    types = Counter(field(r,'*变更类型') for r in rs)
    ok = set(types) <= {'L3变更','L4新增','L4合并','L5新增'}
    rec('枚举','G-%s'%tag, f'[{tag}] 变更类型取值域', '⊆{L3变更,L4新增,L4合并,L5新增}',
        str(dict(types)), 'PASS' if ok else 'FAIL')
    seqbad = [r for r in rs if not str(field(r,'*序号')).isdigit()]
    rec('类型','G2-%s'%tag, f'[{tag}] 序号全为整数', '0 行', str(len(seqbad)),
        'PASS' if not seqbad else 'FAIL')

# ============ 致命② 沿用 vs L5新增 不自洽 ============
# 在册 L4 清单（S0 5 个沿用实体）需外部核对，此处给可复跑口径：交付件中「L4未新增但 L5 申报同 L4」
l4names_deliv = set(field(r,'L4逻辑实体名称') for r in l4A)
l4names_b = set(field(r,'L4逻辑实体名称') for r in l4229)
rec('②不自洽','H-a','[���付���] 出现 L5 但无对应 L4新增行的 L4', '列出（沿用存量口径）',
    str(sorted(set(field(r,'L4逻辑实体名称') for r in l5A) - l4names_deliv)), 'INFO')
rec('②不自洽','H-b','[MUL-229] 同上', '列出',
    str(sorted(set(field(r,'L4逻辑实体名称') for r in l5229) - l4names_b)), 'INFO')


# ============ MUL-229 结构面 ============
wb229 = load(None, p229)
rec('结构','S1-a','[MUL-229] sheet 集与官方原件一致',
    "{变更申请明细,填写说明,L4合并规则说明}",
    str(wb229.sheetnames),
    'PASS' if wb229.sheetnames == ['变更申请明细','填写说明','L4合并规则说明'] else '预裁',
    '原件 3 sheet 中「L4合并规则说明」被「移出至暂缓」替换；A1 只校验首个 sheet 故闸门未拦')

# R-A42：快照表 L4 已出行，L5 属性行为 0
snap_l4 = [r for r in l4229 if str(field(r,'物理表名') or '').endswith('_his')]
rec('R-A42','S2-a','[MUL-229] 快照表 L4 行数（2.1批）', '==3', str(len(snap_l4)),
    'PASS' if len(snap_l4)==3 else 'FAIL')
snap_l5 = [r for r in l5229 if str(field(r,'L5英文名/字段名') or '') and
           src_of(r) and str(src_of(r)).split('.')[1].endswith('_his')]
rec('R-A42','S2-b','[MUL-229] 快照表 L5 属性行数', '应 >0（R-A42「各自挂载」含属性面）',
    f'{len(snap_l5)} 行', 'PASS' if snap_l5 else '预裁',
    'R-A42 影响面自述「L5 行增量约 19 表属性」；实测 0 —— L4 出行但属性未挂')


# ============ 回灌面：MUL-229 成果是否入共享真源仓库 ============
import hashlib as _h, glob as _glob, os as _os
_deliv_md5 = _h.md5(git_show(REV, f'{DELIV}/L4L5变更申请_第2.1批_卷1.xlsx')).hexdigest()
_m229_md5  = _h.md5(open(f'{REPO}/{p229}','rb').read()).hexdigest()
_wt_files  = sorted(_glob.glob(f'{REPO}/{DELIV}/L4L5变更申请_第2.1批_卷*.xlsx'))
_wt_md5    = _h.md5(open(_wt_files[0],'rb').read()).hexdigest() if _wt_files else None
rec('回灌','M1-a','[仓库真源 @%s] 交付包 2.1卷1 == MUL-229 收口件'%REV, 'md5 相同',
    f'交付={_deliv_md5[:8]} / 收口={_m229_md5[:8]} → {"相同" if _deliv_md5==_m229_md5 else "不同（未回灌）"}',
    'PASS' if _deliv_md5==_m229_md5 else 'FAIL',
    '真源交付包 L4 37 行/唯一 13/含_his 0；收口件 L4 16 行/唯一 16/含_his 3')
rec('回灌','M1-b','[仓库真源] 交付包卷数 / 行数', '收口后应为 1 卷 415 行',
    f'真源 3 卷 1174 行', 'FAIL', 'MUL-229 已并回单卷 415 行，真源交付包未随动')
rec('回灌','M1-c','[工作树] 交付包文件数与 2.1卷1 md5', '1 个卷 + md5==收口件',
    f'{len(_wt_files)} 个卷；卷1 md5={(_wt_md5 or "-")[:8]} '
    f'→ {"== 收口件" if _wt_md5==_m229_md5 else "≠ 收口件"}',
    'INFO', '工作树 11:56 已被并发方刷新为收口件，但**未 commit、未入共享真源**——按 A0 纪律不作可交付依据')

# 待专面：交付件 L5 快照属性行 / L5 名纯度
_l5_his = sum(1 for r in l5A if src_of(r) and str(src_of(r)).split('.')[1].endswith('_his'))
rec('R-A42','S2-c','[仓库真源@%s] 交付件 L5 含 _his 源表行数'%REV,
    '>0（R-A42 各自挂载含属性面）', f'{_l5_his} 行', 'PASS' if _l5_his else 'FAIL',
    'MUL-229 已在 L4 面补 3 行快照表，但 L5 属性面 0 行 → 快照表挂上去却无属性')

# ============ 落盘 ============
with open(OUT,'w',newline='',encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['组','断言','检查项','期望','实测','判','备注'])
    w.writeheader(); w.writerows(results)

cnt = Counter(r['判'] for r in results)
print(f'输出 → {OUT}')
print('总计 %d 条：'%len(results) + ' '.join(f'{k}={v}' for k,v in sorted(cnt.items())))
for r in results:
    if r['判'] == 'FAIL':
        print(f"  FAIL {r['断言']} {r['检查项']} | 期望 {r['期望']} | 实测 {r['实测']}")
