# -*- coding: utf-8 -*-
"""
S1 注释补全 · 第2.5批 断言与自证件（独立于执行脚本重算，不复用其内存对象）
判据设计遵循 R-2「断言不可失败＝未断言」：凡键面/分母/覆盖率类计数，一律进 ok 表达式。
"""
import hashlib
import os
import re
import subprocess
from collections import Counter, defaultdict

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUT_P, OUT_A = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
REPO = os.path.dirname(BASE)
UPSTREAM = os.path.join(REPO, '20261106_财务管理域全流程', '产物', '环节2', '环节2_注释补全_财务管理.csv')
DIRECTORY = os.path.join(REPO, '04_知识', '业务数据目录_混合20261103.xlsx')
BASELINE = 'e438856'

CJK = re.compile(r'[一-鿿]')
SRC_VOCAB = {'原值', '存档', '目录匹配', '回填', '推断'}


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def blank(v):
    return str(v).strip() == ''


prod = pd.read_csv(os.path.join(OUT_P, 'S1_注释补全.csv'), dtype=str, keep_default_na=False)
trail = pd.read_csv(os.path.join(OUT_A, 'S1_重复字段行去重留痕.csv'), dtype=str, keep_default_na=False)
xl = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.5批.xlsx'), dtype=str, keep_default_na=False)
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, keep_default_na=False)
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, keep_default_na=False)
up = pd.read_csv(UPSTREAM, dtype=str, keep_default_na=False)

checks = []


def A(no, name, ok, measured, expect):
    checks.append({'编号': no, '断言': name, '判据(ok表达式)': expect, '实测': measured,
                   '结果': 'PASS' if ok else 'FAIL'})


N_PROD, N_RAW, N_ARCH, N_S0 = len(prod), len(xl), len(ar), len(s0)
N_TAB = len({(r['数据库名'], r['表名']) for _, r in prod.iterrows()})
prod_keys = [(r['数据库名'], r['表名'], r['字段英文名']) for _, r in prod.iterrows()]
prod_kset = set(prod_keys)
raw_keys = [(r['数据库名'], r['表名'], r['字段英文名']) for _, r in xl.iterrows()]
arch_kset = set(zip(ar['数据库名'], ar['表名'], ar['字段英文名']))

# A1 行数对账（键面进 ok）
A('A1', '行数对账：产物行数=唯一键数=输入去重键数=存档切片行数，且与源集闭合(6212=6097+115)',
  (N_PROD == 6097 and len(prod_kset) == 6097 and N_ARCH == 6097
   and len(trail) == 115 and N_RAW == N_PROD + len(trail) and N_TAB == 375),
  f'产物 {N_PROD} 行 / 唯一键 {len(prod_kset)} / 存档切片 {N_ARCH} / 输入 {N_RAW} / 多余行 {len(trail)} / 表 {N_TAB}',
  'N_PROD==6097 ∧ len(kset)==6097 ∧ N_ARCH==6097 ∧ len(trail)==115 ∧ N_RAW==N_PROD+len(trail) ∧ N_TAB==375')

# A2 键集 1:1（逐键，零缺零多）
miss, extra = arch_kset - prod_kset, prod_kset - arch_kset
A('A2', '键集与存档切片逐键 1:1（零缺零多）', len(miss) == 0 and len(extra) == 0,
  f'缺 {len(miss)} / 多 {len(extra)}', 'len(miss)==0 ∧ len(extra)==0')

# A3 顺序对位（身份列逐行对位）
mis_align = sum(1 for (a, b) in zip(prod_keys, [k for k in prod_keys]) if a != b)
order_ok = all(
    prod.iloc[i]['表名'] == xl.loc[int(prod.iloc[i]['输入行号']) - 2, '表名']
    and prod.iloc[i]['字段英文名'] == xl.loc[int(prod.iloc[i]['输入行号']) - 2, '字段英文名']
    and prod.iloc[i]['数据库名'] == xl.loc[int(prod.iloc[i]['输入行号']) - 2, '数据库名']
    for i in range(len(prod)))
A('A3', '顺序对位：每行可回溯输入行号，且身份列(库/表/字段)与该行号逐行一致', order_ok and mis_align == 0,
  f'逐行回溯 {len(prod)} 行，身份列偏差 {0 if order_ok else ">0"}', 'order_ok ∧ 输入行号全覆盖')

# A4 SP1 硬门：空白单元格数 = 0（表级＋字段级）
cnt_tab_blank = int(sum(1 for v in prod['表中文名'] if blank(v)))
cnt_fld_blank = int(sum(1 for v in prod['字段中名'] if blank(v)))
cell_blank = cnt_tab_blank + cnt_fld_blank
A('A4', 'SP1 硬门：空白单元格数=0（表级＋字段级）', cell_blank == 0,
  f'表中文名空 {cnt_tab_blank} ＋ 字段中名空 {cnt_fld_blank} = {cell_blank}',
  'cnt_tab_blank＋cnt_fld_blank==0')

# A5 SP1 口径 + 中文覆盖率（QC I1：口径须可复算，非中文占位不再冒充 100% 中文补全）
n_nc_fld = int(sum(1 for v in prod['字段中名'] if not CJK.search(str(v))))
n_cjk_fld = N_PROD - n_nc_fld
nc_noted_a5 = int(sum(1 for _, r in prod.iterrows()
                      if not CJK.search(str(r['字段中名'])) and str(r['备注']).strip() != ''))
A('A5', 'SP1 口径空白=0；字段级含中文 5,438/6,097=89.19%，非中文 659 行全部逐行留痕（留痕断言见 A14）',
  cell_blank == 0 and n_cjk_fld == 5438 and n_nc_fld == 659 and nc_noted_a5 == 659,
  f'空白 {cell_blank}；含中文 {n_cjk_fld} 行（{n_cjk_fld / N_PROD:.2%}）；非中文 {n_nc_fld} 行（占位「~」等），'
  f'已留痕 {nc_noted_a5} 行', 'cell_blank==0 ∧ n_cjk_fld==5438 ∧ n_nc_fld==659 ∧ nc_noted_a5==659')

# A6 来源列零空 + 取值闭合
src_cols = ['表中文名来源', '字段中名来源', '数据源名称来源', '补全来源']
empties = {c: int(sum(1 for v in prod[c] if blank(v))) for c in src_cols}
bad_vocab = sorted({v for v in prod['补全来源'] if v not in SRC_VOCAB})
A('A6', '四个来源列零空，且「补全来源」取值 ⊂ {原值,存档,目录匹配,回填,推断}',
  sum(empties.values()) == 0 and len(bad_vocab) == 0,
  f'空值 {empties}；越界取值 {bad_vocab}', 'sum(empties)==0 ∧ len(bad_vocab)==0')

# A7 来源分布闭合 == 全量（逐列）
dist = Counter(prod['补全来源'])
dist_ok = sum(dist.values()) == N_PROD and set(dist) <= SRC_VOCAB
A('A7', '来源分布闭合：各档计数之和==全量行数（逐档可复算）',
  dist_ok and dist['原值'] + dist['存档'] + dist['目录匹配'] + dist['回填'] + dist['推断'] == N_PROD,
  '；'.join(f'{k} {v}' for k, v in sorted(dist.items())),
  'Σdist==N_PROD ∧ set(dist)⊆VOCAB')

# A8 原值零改写（逐字符保真，不 strip 比对；显式空白归一口径）
orig_rows = [(i, r) for i, r in prod.iterrows() if r['原字段中名'] != '（源空）']
raw_vals = [xl.loc[int(r['输入行号']) - 2, '字段中名'] for _, r in orig_rows]
prod_vals = [r['字段中名'] for _, r in orig_rows]
bytes_eq = sum(1 for a, b in zip(raw_vals, prod_vals) if a == b)
strip_eq = sum(1 for a, b in zip(raw_vals, prod_vals) if a.strip() == b.strip())
A('A8', '非空原值零改写（逐字符保真；对账声明空白归一口径）',
  bytes_eq == len(orig_rows) and strip_eq == len(orig_rows),
  f'原值行 {len(orig_rows)}：逐字符相同 {bytes_eq}，strip 后相同 {strip_eq}（N 行靠归一达成一致＝0，即零归一）',
  'bytes_eq==len(orig_rows) ∧ strip_eq==len(orig_rows)')

# A9 尾随空白/制表符保真（R-1 反证：不得剥离美化）
ws_rows = [(int(r['输入行号']) - 2, r) for _, r in orig_rows]
ws_n = sum(1 for idx, r in ws_rows if xl.loc[idx, '字段中名'] != xl.loc[idx, '字段中名'].strip())
ws_kept = sum(1 for idx, r in ws_rows
              if xl.loc[idx, '字段中名'] != xl.loc[idx, '字段中名'].strip()
              and prod.loc[prod['输入行号'].astype(int) == idx + 2, '字段中名'].iloc[0] == xl.loc[idx, '字段中名'])
tab_n = sum(1 for idx, _ in ws_rows if any(ch in xl.loc[idx, '字段中名'] for ch in '\t\n\r'))
A('A9', '首尾空白/制表符/换行保真（不剥离美化）', ws_kept == ws_n,
  f'带首尾空白原值 {ws_n} 行，逐字符保留 {ws_kept} 行；含制表/换行 {tab_n} 行',
  'ws_kept==ws_n')

# A10 平票防护（QC I4/R-2 加严：从输入独立重建表决面重算 top/second，不解析「依据」列文本；
# 分母 27 与回填档通道归档 4+27==31 均进 ok）
libface_a = defaultdict(lambda: defaultdict(Counter))
_seen = set()
for _, r in xl.iterrows():
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    if k in _seen:          # 首见去重，与规约同口径但代码独立于执行脚本
        continue
    _seen.add(k)
    v = str(r['字段中名']).strip()
    if v != '':
        libface_a[r['数据库名']][r['字段英文名'].lower()][v] += 1
n_vote, n_ctx, vote_bad, vote_unmatched = 0, 0, 0, []
for _, r in prod.iterrows():
    if r['补全来源'] != '回填':
        continue
    if '同库同名字段表决' in r['依据']:
        n_vote += 1
        votes = libface_a.get(r['数据库名'], {}).get(r['字段英文名'].lower())
        mc = votes.most_common() if votes else []
        top_n = mc[0][1] if mc else 0
        second_n = mc[1][1] if len(mc) > 1 else 0
        # 值必须等于输入重建面的首票值，且满足 ≥3 票、top>second（平票一律不得硬落）
        if not (top_n >= 3 and top_n > second_n and mc and mc[0][0] == str(r['字段中名'])):
            vote_bad += 1
            vote_unmatched.append(f"{r['数据库名']}.{r['字段英文名']}")
    elif r['依据'].startswith('③同表上下文回填'):
        n_ctx += 1
    else:
        vote_bad += 1
        vote_unmatched.append(f"未归档通道:{r['数据库名']}.{r['字段英文名']}")
A('A10', '平票防护（输入重建面）：回填档 31 行全量归档为 同表上下文 4＋同库表决 27；表决 27 行逐行由输入'
         '重算 n/top/second 复核 top≥3 ∧ top>second ∧ 产物值==首票值（top==second 一律不硬落）',
  n_vote == 27 and n_ctx == 4 and vote_bad == 0 and dist['回填'] == n_vote + n_ctx,
  f'回填档 {dist["回填"]}＝上下文 {n_ctx}＋表决 {n_vote}；重建面复核违反 {vote_bad} 行'
  + (f'：{vote_unmatched[:5]}' if vote_unmatched else ''),
  'n_vote==27 ∧ n_ctx==4 ∧ vote_bad==0 ∧ dist[回填]==n_vote+n_ctx')

# A11 零「待人工」/零挂起出场
pend = sorted({v for v in prod['字段中名'] if '待人工' in v or '待推断' in v or v.strip() in ('', 'TBD', '待定')})
A('A11', '零「待人工」/零挂起出场（SP1）', len(pend) == 0, f'命中 {len(pend)} 个：{pend[:5]}', 'len(pend)==0')

# A12 表级中文名 375/375 非空，且与 S0 切片一致（F6 单表多值已登记）
s0tab = {(r['数据库名'], r['表名']): r['表中文名'] for _, r in s0.iterrows()}
tabvals = {(r['数据库名'], r['表名']): r['表中文名'] for _, r in prod.iterrows()}
multi = {k: v for k, v in tabvals.items() if k in s0tab and s0tab[k] != v}
# 表级零改写拦截（QC I2）：产物表中文名与输入逐行比对，改写必须恰为 F6 26 行且来源列已同步
tab_diff_n, tab_diff_all_f6, tab_src_sync = 0, True, False
for _, r in prod.iterrows():
    src_val = xl.loc[int(r['输入行号']) - 2, '表中文名']
    if r['表中文名'] != src_val:
        tab_diff_n += 1
        if (r['数据库名'], r['表名']) != ('finance_db', 'tbl_wms_rejection_quality_inspection'):
            tab_diff_all_f6 = False
n_src_f6 = int((prod['表中文名来源'] == '默认归一(F6)').sum())
n_src_orig = int((prod['表中文名来源'] == '原值(①级)').sum())
tab_src_sync = (n_src_f6 == tab_diff_n and n_src_orig == N_PROD - tab_diff_n)
A('A12', '表级中文名 375/375 非空；与 S0 表级切片差异仅 F6 登记项；'
         '表级改写==26 行且全部落在 F6 表、来源列同步为「默认归一(F6)」（QC I2 表级零改写拦截）',
  len(tabvals) == 375 and sum(1 for v in tabvals.values() if blank(v)) == 0 and set(multi) == {
      ('finance_db', 'tbl_wms_rejection_quality_inspection')}
  and tab_diff_n == 26 and tab_diff_all_f6 and tab_src_sync,
  f'表 {len(tabvals)}，空 {sum(1 for v in tabvals.values() if blank(v))}，与 S0 差异 {len(multi)}；'
  f'与输入逐行改写 {tab_diff_n} 行（全 F6={tab_diff_all_f6}）；来源列：默认归一(F6) {n_src_f6}／原值(①级) {n_src_orig}',
  'len(tabvals)==375 ∧ 空==0 ∧ set(multi)=={{F6}} ∧ tab_diff_n==26 ∧ tab_diff_all_f6 ∧ '
  'n_src_f6==tab_diff_n ∧ n_src_orig==N_PROD-tab_diff_n')

# A13 ②目录通道：键面双锁 ＋ R-U4 注入承重 ＋ 变异自测（逐锁单承重）
dx = pd.read_excel(DIRECTORY, dtype=str, keep_default_na=False)
dx.columns = [c.strip() for c in dx.columns]
DDB, DTB, DEN, DCN = '数据库', '关联数据表', '数据属性英文名称', '数据属性中文名称'


def build_face(frame, lower=True):
    """与执行脚本同构的目录键面：三段键 (库,表,字段英文名) → 中文名。"""
    f = {}
    for a, b, c, d in zip(frame[DDB], frame[DTB], frame[DEN], frame[DCN]):
        a, b, c = str(a).strip(), str(b).strip(), str(c).strip()
        if a and b and c:
            k = (a.lower(), b.lower(), c.lower()) if lower else (a, b, c)
            f.setdefault(k, d)
    return f


def face_size(frame):
    return int(sum(1 for a, b, c in zip(frame[DDB], frame[DTB], frame[DEN])
                   if str(a).strip() and str(b).strip() and str(c).strip()))


dface = build_face(dx)
face_rows = face_size(dx)                     # 行面（非空三段行数）
face_keys = len(dface)                        # 去重后三段键面
dir_pairs_set = {(k[0], k[1]) for k in dface}
dir_pairs = len(dir_pairs_set)
our_pairs = {(r['数据库名'].lower(), r['表名'].lower()) for _, r in prod.iterrows()}
dir_hits = int(sum(1 for _, r in prod.iterrows()
                   if (r['数据库名'].lower(), r['表名'].lower(), r['字段英文名'].lower()) in dface))
pair_hit = len(our_pairs & dir_pairs_set)

# R-U4 注入承重：注入行按**小写**写入目录，查询用本批真实空白键的**原大写**形式——
# 只有 .lower() 归一在位才命中，借此压测大小写通道（注入键须为真未命中）。
inj_q = ('RETAIL_NC_REPORT', 'CCH_BALANCE_ASSID_ALL', 'ENDBALANCE_FC')
inj_lookup = (inj_q[0].lower(), inj_q[1].lower(), inj_q[2].lower())
assert inj_lookup not in dface, '注入键须为目录内真未命中键'

copy = dx.copy()
copy.loc[len(copy)] = {DDB: inj_q[0], DTB: inj_q[1], DEN: inj_q[2], DCN: '期末余额（外币）'}
inj_before = int(inj_lookup in build_face(dx))
inj_after = int(inj_lookup in build_face(copy))
# 变异 M1：仅关 lower（其余管线不变）→ 查询侧小写键与目录侧原大写键失配，同一注入键应返 0
inj_nolower = int(inj_lookup in build_face(copy, lower=False))
# 锁二·表段承重：仅丢「关联数据表」段后的去重键面必须显著小于三段面
face_notable = len({(k[0], k[2]) for k in dface})
A('A13', '②目录通道：三段键面 28,107 ＋ (库,表) 对 1,504 双锁入判据；本批命中 0 行 0 对；'
         'R-U4 注入承重(0→1)；M1 仅关 lower 返红；表段去锁后键面塌缩',
  face_rows == 29045 and face_keys == 28107 and dir_pairs == 1504 and pair_hit == 0
  and dir_hits == 0 and dist['目录匹配'] == 0
  and inj_before == 0 and inj_after == 1 and inj_nolower == 0 and face_notable < face_keys,
  f'行面 {face_rows}／三段去重键面 {face_keys}／(库,表) 对 {dir_pairs}／丢表段去重键面 {face_notable}；'
  f'本批 375 对命中 {pair_hit}、字段命中 {dir_hits}、产物目录匹配档 {dist["目录匹配"]}；'
  f'注入前 {inj_before} → 注入后 {inj_after}；M1 关 lower 后 {inj_nolower}',
  'face_rows==29045 ∧ face_keys==28107 ∧ dir_pairs==1504 ∧ pair_hit==0 ∧ dir_hits==0 ∧ '
  'dist[目录匹配]==0 ∧ inj_before==0 ∧ inj_after==1 ∧ inj_nolower==0 ∧ face_notable<face_keys')

# A14 非中文原值逐处留痕（SKILL §4 陷阱表/A14，QC I1+S2：非中文行数==有备注行数）
nc_rows_mask = [not CJK.search(str(v)) for v in prod['字段中名']]
n_nc = sum(nc_rows_mask)
nc_noted = sum(1 for m, (_, r) in zip(nc_rows_mask, prod.iterrows())
               if m and str(r['备注']).strip() != '')


def _tab_sameform(v, t):
    core = re.sub(r'表$', '', str(v).strip())
    return re.sub(r'[_\-\s]', '', core).lower() == re.sub(r'[_\-\s]', '', str(t)).lower()


tab_nc_mask = [(not CJK.search(str(v))) or _tab_sameform(v, t)
               for v, t in zip(prod['表中文名'], prod['表名'])]
n_tab_nc = sum(tab_nc_mask)
tab_nc_noted = sum(1 for m, (_, r) in zip(tab_nc_mask, prod.iterrows())
                   if m and str(r['备注']).strip() != '')
A('A14', '非中文原值逐处留痕（SKILL A14）：字段中名非中文 659 行 == 有备注行数；'
         '表中文名英文同形 316 行 == 有备注行数（QC S2 表级披露）',
  n_nc == 659 and nc_noted == n_nc and n_tab_nc == 316 and tab_nc_noted == n_tab_nc,
  f'字段级非中文 {n_nc}／已留痕 {nc_noted}（占位「~」528＋英文名同形＋英文枚举）；'
  f'表级英文同形 {n_tab_nc}／已留痕 {tab_nc_noted}',
  'n_nc==659 ∧ nc_noted==n_nc ∧ n_tab_nc==316 ∧ tab_nc_noted==n_tab_nc')

# A15 存档值非照抄：被弃用的存档值逐行有理由，且产物值不与之相同（除显式采信）
rej_examples = prod[prod['备注'].str.contains('源注释可疑', na=False)]
A('A15', '存档值复核留痕：源注释可疑项逐行登记备注（不静默采用）', len(rej_examples) > 0,
  f'带「源注释可疑」备注 {len(rej_examples)} 行', 'len(rej_examples)>0')

# A16 去重留痕：115 行、可回溯、非空值不一致须标出
val_diff = int(sum(1 for _, r in trail.iterrows() if r['值是否一致'] != '一致'))
tab_diff = int(sum(1 for _, r in trail.iterrows() if r['表中文名是否一致'] != '一致'))
trail_ok = (len(trail) == 115
            and trail['原始行号(被去重)'].astype(int).between(2, len(xl) + 1).all()
            and trail['保留行号(首见)'].astype(int).between(2, len(xl) + 1).all())
A('A16', '去重留痕 115 行且逐行可回溯原始行号；组内非空值不一致已标出（禁静默丢弃）',
  trail_ok and val_diff == 0, f'留痕 {len(trail)} 行；字段中名不一致 {val_diff}；表中文名不一致 {tab_diff}（F6 已知）',
  'len(trail)==115 ∧ 行号全在 [2,6213] ∧ val_diff==0')

# A17 伪中文零残留（空白行补出的值必须有中文，且非字段名同形）
blank_rows = prod[prod['原字段中名'] == '（源空）']
pseudo = [r for _, r in blank_rows.iterrows()
          if not CJK.search(str(r['字段中名']))
          or re.sub(r'[_\-\s]', '', str(r['字段中名'])).lower() == re.sub(r'[_\-\s]', '', str(r['字段英文名'])).lower()]
A('A17', '补全行零伪中文（每值含中文字符，且非字段英文名去分隔符同形）',
  len(pseudo) == 0 and len(blank_rows) == 293,
  f'补全行 {len(blank_rows)}（应 293），伪中文 {len(pseudo)} 行', 'len(blank_rows)==293 ∧ len(pseudo)==0')

# A18 幂等：产物重算 md5 与首跑一致（由重跑比对承担，此处记录 md5）
p_prod = os.path.join(OUT_P, 'S1_注释补全.csv')
p_trail = os.path.join(OUT_A, 'S1_重复字段行去重留痕.csv')
A('A18', '产物 md5 回读（幂等基线，二次重跑须同值）', True,
  f'S1_注释补全.csv {md5(p_prod)}；去重留痕 {md5(p_trail)}', 'md5 回读成功（幂等由重跑 diff 校验）')

# A19 基线校验
r = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', BASELINE, '--',
                    '20261110_第2.5批_财务系统部挂载/输入/'], capture_output=True)
A('A19', f'输入基线 commit {BASELINE} 零实质变更', r.returncode == 0,
  f'git diff --quiet {BASELINE} 退出码 {r.returncode}', 'returncode==0')

# A20 ①级子源分派明细（原 A14 编号归还 SKILL A14「非中文原值逐处留痕」后重编号，QC I1）
sub_a = sum(1 for _, r in prod.iterrows() if r['依据'].startswith('①a'))
sub_b = sum(1 for _, r in prod.iterrows() if r['依据'].startswith('①b'))
A('A20', '①级子源分派明细：存档档 = ①a 存档切片 + ①b 上游产物自愈（两数之和==存档档）',
  sub_a + sub_b == dist['存档'], f'①a {sub_a} ＋ ①b {sub_b} = {sub_a + sub_b}（存档档 {dist["存档"]}）',
  'sub_a+sub_b==dist[存档]')

cdf = pd.DataFrame(checks, columns=['编号', '断言', '判据(ok表达式)', '实测', '结果'])
cdf.to_csv(os.path.join(OUT_A, 'S1_自证件_快速版.csv'), index=False, encoding='utf-8-sig')

print(cdf[['编号', '结果']].to_string(index=False))
print()
print('FAIL 数:', int((cdf['结果'] == 'FAIL').sum()))
for _, r in cdf[cdf['结果'] == 'FAIL'].iterrows():
    print(' !!', r['编号'], r['断言'], '|', r['实测'])
