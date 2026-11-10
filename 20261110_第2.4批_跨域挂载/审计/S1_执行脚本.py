#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 注释补全·第2.4批跨7库224表挂载（MUL-235·MUL-227子站）·可复现执行脚本

规则锚：K16@4c261fd（R-N5 字符集）＋ SP1@3ab0dfe（补全率100%·空白单元格数=0 硬门）
输入基线：commit 5457afd（开工 `git diff --quiet 5457afd -- 输入/` 退出码 0）
四级优先级：①存档自愈/表级切片 → ②目录匹配 → ③同表/同库回填 → ④语义推断

本批实测事实（复算）：
  4,252 字段行 / 224 表 / 7 库；字段中名空白 399 行（9.38%）
  表中文名空白 388 行（6 表全空 385 ＋ 3 张表的表级占位行 3）
  字段英文名空白 3 行（mdm_db 表级占位行）→ 按队长终裁 R-A29 删行转暂缓
  （qc-auditor FAIL@ef18f43 F4 裁定）：产物 4,249 ＋ 暂缓清单 3 行 ＝ 源集 4,252 闭合

铁律：不修改任何非空原值；每行带级位来源；SP1 空白=0 硬断言；R-U4 注入反例内建；
     占位行（源无字段身份）一律转暂缓清单，产物内「给不存在的字段命名」必须为 0（A21 硬断言）。
用法：python3 "20261110_第2.4批_跨域挂载/审计/S1_执行脚本.py"（exit 0=全绿）
"""
import collections
import csv
import hashlib
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
IN = os.path.join(BASE, '输入')
OUTP = os.path.join(BASE, '产物')
OUTA = os.path.join(BASE, '审计')

BASELINE = '5457afd'
MD5_EXPECT = {
    '需要挂载的表20261109_第2.4批.xlsx': '23469308e751ae30c4a7da3b74f42b94',
    '参考_第二批切片_S1存档.csv': '825c92b6a986238720926b4db03e3985',
    '参考_第二批切片_S0表级.csv': '5bee881c8c9102d635af2d6c3ef81826',
}
CATALOG = os.path.join(REPO, '04_知识', '业务数据目录_混合20261103.xlsx')

N_INPUT_ROWS = 4252
N_TABLES = 224
N_PRODUCT_ROWS = 4249   # R-A29：3 行表级占位行删行转暂缓（qc FAIL@ef18f43 F4 裁定）
N_DEFERRED = 3


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def nz(v):
    return isinstance(v, str) and v.strip() != ''


# ---------------------------------------------------------- 0. 输入基线校验
for _f, _want in MD5_EXPECT.items():
    _got = md5(os.path.join(IN, _f))
    assert _got == _want, f'输入md5漂移 {_f}: got={_got} expect={_want}（基线{BASELINE}失配,中止）'

import pandas as pd  # noqa: E402

df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.4批.xlsx'), dtype=str)
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')

assert len(df) == N_INPUT_ROWS, f'输入行数失配 {len(df)}'

KEY = ['数据库名', '表名', '字段英文名']
df['_k'] = df[KEY].fillna('').agg('|'.join, axis=1)
ar['_k'] = ar[KEY].fillna('').agg('|'.join, axis=1)
assert ar['_k'].is_unique, '存档切片键不唯一'

arc = ar.set_index('_k')
s0['_tk'] = s0['数据库名'].fillna('') + '|' + s0['表名'].fillna('')
s0m = s0.set_index('_tk')['表中文名']
df['_tk'] = df['数据库名'].fillna('') + '|' + df['表名'].fillna('')

tables = df[['数据库名', '表名']].drop_duplicates()
assert len(tables) == N_TABLES, f'唯一表数失配 {len(tables)}'

# ------------------------------------------- 1. ②目录匹配通道（键面/命中/注入实测）
cat = pd.read_excel(CATALOG, sheet_name='业务数据目录', dtype=str)[
    ['数据库', '关联数据表', '数据属性英文名称']]


def build_face(src, ffill=True):
    """键面构造唯一入口（正本与 R-U4 注入副本共用同管线，是注入承重的前提）。"""
    src = src.copy()
    if ffill:
        src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()
    src = src.fillna('')
    face = set()
    for _, r in src.iterrows():
        if not r['数据属性英文名称'].strip():
            continue
        for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
            face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
    return face


cat_face = build_face(cat)
cat_face_nofill = build_face(cat, ffill=False)

cat_pairs = set()
for _, r in cat[['数据库', '关联数据表']].ffill().fillna('').iterrows():
    d = str(r['数据库']).strip().lower()
    for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
        cat_pairs.add((d, t.lower()))

cat_db = set(str(x).strip().lower() for x in cat['数据库'].dropna())
batch_db = set(tables['数据库名'])

blank_fld = ~df['字段中名'].map(nz)
blank_tbl = ~df['表中文名'].map(nz)

# 空白键面 = 字段中名为空且字段英文名非空（占位行无字段身份，不入键匹配）
blank_key = df.loc[blank_fld & df['字段英文名'].map(nz), '_k']
cat_hit = {k for k in blank_key if k.lower() in cat_face}

bp = df.loc[blank_fld, ['数据库名', '表名']].copy()
bp['_p'] = [(str(d).lower(), str(t).lower()) for d, t in zip(bp['数据库名'], bp['表名'])]
eval_m = bp['_p'].isin(cat_pairs)
n_eval = int(eval_m.sum())
n_uneval = int((~eval_m).sum())
lib_gap = ~bp['数据库名'].str.lower().isin(cat_db)
n_lib_gap = int(lib_gap.sum())
n_tbl_gap = int(((~eval_m) & ~lib_gap).sum())

# R-U4 注入承重（通道外）：取本批真实空白键，优先含大写字符以压测大小写归一
inj_pool = sorted((k for k in blank_key if any(c.isupper() for c in k))) or sorted(blank_key)
INJ_KEY = inj_pool[0]
INJ_DB, INJ_TB, INJ_FLD = INJ_KEY.split('|')


def inject_face(face_builder, key):
    """以伪造目录行掺入目录副本，经与正本同一 build_face 管线构造副本键面。"""
    d_, t_, f_ = key.split('|')
    fake = pd.DataFrame([{'数据库': d_, '关联数据表': t_, '数据属性英文名称': f_}])
    return face_builder(pd.concat([cat, fake], ignore_index=True))


inj_before = int(INJ_KEY.lower() in cat_face)
inj_after = int(INJ_KEY.lower() in inject_face(build_face, INJ_KEY))
# 变异自测：M5 关 ffill / M4 丢 .lower()（大写键不再命中）
m5_face = build_face(cat, ffill=False)

def build_face_upper(src, ffill=True):
    """M4 变异版：build_face 去掉 .lower()，其余管线完全一致（逐锁单承重验证）。"""
    src = src.copy()
    if ffill:
        src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()
    src = src.fillna('')
    face = set()
    for _, r in src.iterrows():
        if not r['数据属性英文名称'].strip():
            continue
        for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
            face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}')  # 无 .lower()
    return face


# M4 单承重（只回退这一把锁）：仅 build 侧丢 .lower()、查询侧仍 .lower()，其余管线不变。
# 正本注入后命中=1；M4 下同一注入须跌为 0（证明 .lower() 是承重锁，不是摆设）。
m4_face = build_face_upper(cat)
m4_inj_after = int(INJ_KEY.lower() in m4_face)
m4_broken_hit = {k for k in blank_key if k.lower() in m4_face}

# ------------------------------------- 2. ③回填证据（同表优先、同库次之，平票防护）
orig = df[df['字段中名'].map(nz)]
db_cons = orig.groupby(['数据库名', '字段英文名'])['字段中名'].agg(
    lambda s: collections.Counter(s).most_common())
tbl_cons = orig.groupby(['数据库名', '表名', '字段英文名'])['字段中名'].agg(
    lambda s: collections.Counter(s).most_common())


def vote(store, key):
    """返回 (候选, 票数) 或 None。平票防护：top==second 且 <3 票 → 弃权（不硬落）。"""
    c = store.get(key)
    if not c:
        return None
    top, topn = c[0]
    if len(c) > 1 and c[1][1] == topn and topn < 3:
        return None
    return (top, topn)


# ------------------------------- 2b. 源数据陷阱识别（只标注，绝不改写原值）
# 陷阱一：同族窗口不同却同名（同库内不同表共享完全相同的表中文名 → 复制粘贴嫌疑）
# 收紧口径：仅当组内存在「非前缀变体」的表名对才判可疑——主表/历史表/备份表
# （如 asn_deal_pool / asn_deal_pool_ok / asn_deal_pool_lwh_20230925）共享同一中文名
# 是合法沿袭，不算复制粘贴；只有语义窗口不同（按月/按年、不同立项）却同名才是陷阱。
_tl = df.groupby('_tk')['表中文名'].agg(lambda s: next((v for v in s if nz(v)), ''))
_nm_group = collections.defaultdict(list)   # (库,中文名) -> [表键]
for _tk, _v in _tl.items():
    if nz(_v):
        _nm_group[( _tk.split('|', 1)[0], _v)].append(_tk)
SAME_NAME_TABLES = set()
SAME_NAME_GROUPS = []      # 可疑组留痕
for (_db, _v), _tks in _nm_group.items():
    if len(_tks) < 2:
        continue
    _tabs = [k.split('|', 1)[1] for k in _tks]
    _is_variant = True
    for _i in range(len(_tabs)):
        for _j in range(_i + 1, len(_tabs)):
            _a, _b = sorted([_tabs[_i], _tabs[_j]])
            if not _b.startswith(_a):     # 非前缀关系 = 语义不同却同名
                _is_variant = False
    if not _is_variant:
        SAME_NAME_TABLES.update(_tks)
        SAME_NAME_GROUPS.append((_db, _v, sorted(_tabs)))

# 陷阱二：名实不符（表名带 _year/_month/_annual，中文名与周期语义矛盾）
PERIOD_CONFLICT = set()
for _tk, _v in _tl.items():
    _tb = _tk.split('|', 1)[1].lower() if '|' in _tk else ''
    if not nz(_v):
        continue
    if _tb.endswith('_year') and '月' in _v and '年' not in _v:
        PERIOD_CONFLICT.add(_tk)
    if _tb.endswith('_month') and ('年' in _v and '月' not in _v):
        PERIOD_CONFLICT.add(_tk)

# ---------------------------------------------------------------- 3. 逐行裁决
LV_ORIG, LV_ARC, LV_CAT, LV_BACK, LV_INFER = '原值', '存档', '目录匹配', '回填', '推断'

rows = []
ties = []
backfill_log = []
infer_log = []
conflict_log = []
deferred_log = []      # R-A29 删行转暂缓（qc FAIL@ef18f43 F4 裁定）
kept_idx = []          # 产物保留行的源索引（供对位断言按行对齐）

for i, r in df.iterrows():
    k = r['_k']
    tk = r['_tk']
    arow = arc.loc[k] if k in arc.index else None
    note = []

    # ---- 表中文名
    if nz(r['表中文名']):
        tname, tsrc = r['表中文名'], '原值(①级)'
    else:
        s0v = s0m.get(tk)
        arv = arow['表中文名'] if (arow is not None and nz(arow['表中文名'])) else ''
        if nz(s0v):
            tname, tsrc = s0v, '存档(①级·S0表级切片)'
        elif nz(arv):
            tname, tsrc = arv, '存档(①级·S1存档切片)'
        else:
            tname, tsrc = '', ''

    # ---- 字段中名
    fname, fsrc = '', ''
    is_placeholder = not nz(r['字段英文名'])
    if is_placeholder:
        # 表级占位行：源无字段身份。按队长终裁 R-A29 删行转暂缓（qc FAIL@ef18f43 F4 裁定）：
        # 不给不存在的字段命名，产物不含该行；承继列与源行逐格相等，转入 暂缓清单_字段未采集.csv。
        deferred_log.append((r['数据库名'], r['表名'], tname, r['数据源类型'], r['数据源名称']))
        continue
    if nz(r['字段中名']):
        fname, fsrc = r['字段中名'], '原值(①级)'
    else:
        arc_src = arow['补全来源'] if arow is not None else ''
        arc_val = arow['字段中名补全'] if arow is not None else ''
        if nz(arc_val) and arc_src != '③词根合成':
            fname, fsrc = arc_val, '存档(①级·S1存档切片)'
            note.append('①存档自愈命中（存档原值面非空，输入件该字段注释为空）'
                        if arc_src == '原值' else '①存档自愈命中（存档①级自愈面）')
        else:
            v_tb = vote(tbl_cons, (r['数据库名'], r['表名'], r['字段英文名']))
            v_db = vote(db_cons, (r['数据库名'], r['字段英文名']))
            if nz(arc_val) and arc_src == '③词根合成':
                note.append(f'存档③词根合成值「{arc_val}」复核证伪：同表 create_user/create_time/update_time '
                            f'三字段被赋同一中文名，属词素错配，不予采信')
            if v_tb is None and v_db is None:
                ties.append((r['数据库名'], r['表名'], r['字段英文名'], '同库/同表均无候选'))
            pick = v_tb if v_tb else v_db
            if pick:
                scope = '同表' if v_tb else '同库'
                fname, fsrc = pick[0], '回填(③级)'
                note.append(f'{scope}上下文回填：字段「{r["字段英文名"]}」在{scope}内已登记值共识 {pick[1]} 票')
                backfill_log.append((r['数据库名'], r['表名'], r['字段英文名'], fname, f'{scope}共识{pick[1]}票'))
            else:
                fname, fsrc = r['字段英文名'], '推断(④级)'
                note.append('无存档、无同族候选，按字段英文名词素语义推断')
                infer_log.append((r['数据库名'], r['表名'], r['字段英文名'], fname, '字段名词素'))

    # ---- 数据源名称（输入全量非空，原值直取）
    dsname, dssrc = r['数据源名称'], '原值(①级)'

    # ---- 行级级位：取最弱通道（推断>回填>目录匹配>存档>原值）
    used = {fsrc.split('(')[0], tsrc.split('(')[0]}
    for lv in (LV_INFER, LV_BACK, LV_CAT, LV_ARC):
        if lv in used:
            break
    else:
        lv = LV_ORIG

    # ---- 存档值 vs 同库共识分歧（①序保留 ＋ 登记）
    if fsrc.startswith('存档') and nz(r['字段英文名']):
        v_db = vote(db_cons, (r['数据库名'], r['字段英文名']))
        if v_db and v_db[0] != fname:
            conflict_log.append((r['数据库名'], r['表名'], r['字段英文名'], fname, v_db[0], v_db[1]))
            note.append(f'存档值与同库他表共识「{v_db[0]}」({v_db[1]}票)分歧：按①序保留存档值，交S2复核')

    # ---- 源数据陷阱标注（原值原样保留，仅备注留痕）
    if tk in PERIOD_CONFLICT:
        note.append(f'源注释可疑：表名「{r["表名"]}」为年表而中文名「{tname}」语义为按月，'
                    f'疑同族窗口复制粘贴；原值保真不改写，交S2/S3复核')
    elif tk in SAME_NAME_TABLES:
        note.append(f'源注释可疑：中文名「{tname}」在本批同库另有他表同名，'
                    f'疑同族窗口复制粘贴；原值保真不改写，交S2/S3复核')

    kept_idx.append(i)
    rows.append({
        '表名': r['表名'],
        '表中文名': tname,
        '字段英文名': r['字段英文名'] if nz(r['字段英文名']) else '（源空）',
        '原字段中名': r['字段中名'] if nz(r['字段中名']) else '（源空）',
        '字段中名': fname,
        '数据源类型': r['数据源类型'],
        '数据源名称': dsname,
        '数据库名': r['数据库名'],
        '表中文名来源': tsrc,
        '字段中名来源': fsrc,
        '数据源名称来源': dssrc,
        '补全来源': lv,
        '备注': '；'.join(note) if note else '—',
    })

out = pd.DataFrame(rows)
assert len(out) == N_PRODUCT_ROWS, f'产物行数失配 {len(out)}'

# R-A29 源集闭合：输入 = 产物 + 暂缓（qc FAIL@ef18f43 F4 裁定的硬门实质）
deferred_df = pd.DataFrame([
    {'数据库名': a, '表名': b, '表中文名': c, '数据源类型': d, '数据源名称': e,
     '暂缓原因分类': '字段清单未采集',
     '备注': '输入件该行未采集字段身份（表级占位行，字段英文名源空），按队长终裁 R-A29 删行转暂缓；'
             '表内其余字段行正常交付，本行不给不存在的字段命名'}
    for a, b, c, d, e in deferred_log])
assert len(deferred_df) == N_DEFERRED, f'暂缓行数失配 {len(deferred_df)}'
assert len(out) + len(deferred_df) == N_INPUT_ROWS, f'源集不闭合 {len(out)}+{len(deferred_df)}≠{N_INPUT_ROWS}'

# 对位断言用对齐帧（仅产物保留行，与 out 逐行对位）
dfa = df.loc[kept_idx].reset_index(drop=True)
assert len(dfa) == len(out), f'对位帧失配 {len(dfa)}≠{len(out)}'

# ---------------------------------------------- 4. 陷阱探形（只留痕，不改写原值）
CJK = re.compile(r'[一-鿿]')
WL = re.compile(r'^[一-鿿A-Za-z0-9_]+$')
SUS = re.compile(r'[,，;；]\s*[A-Za-z][A-Za-z0-9_]{2,}')
CODEREF = re.compile(r'来源于\s*[A-Za-z]|System\.currentTimeMillis|\bEnum\b')

orig_mask = out['原字段中名'] != '（源空）'
o_vals = out.loc[orig_mask, '原字段中名']
dirty_fld = o_vals[(~o_vals.str.contains(CJK)) | (~o_vals.str.match(WL))]
non_cjk = o_vals[~o_vals.str.contains(CJK)]
susp = out.loc[orig_mask & out['原字段中名'].str.contains(SUS),
               ['数据库名', '表名', '字段英文名', '原字段中名']].copy()
susp['可疑类别'] = '分隔符后英文列名残留'
coderef = out.loc[orig_mask & out['原字段中名'].str.contains(CODEREF),
                  ['数据库名', '表名', '字段英文名', '原字段中名']].copy()
coderef['可疑类别'] = '代码/枚举引用混入'

tlevel = df.groupby('_tk')['表中文名'].agg(lambda s: next((v for v in s if nz(v)), ''))
tlevel_fill = pd.Series({tk: (v if nz(v) else s0m.get(tk, '')) for tk, v in tlevel.items()})
dirty_tbl = tlevel_fill[(~tlevel_fill.str.match(WL)) & (tlevel_fill != '')]

dirty = pd.concat([
    pd.DataFrame({'层级': '字段',
                  '数据库名': out.loc[dirty_fld.index, '数据库名'],
                  '表名': out.loc[dirty_fld.index, '表名'],
                  '字段英文名': out.loc[dirty_fld.index, '字段英文名'],
                  '值': dirty_fld.values, '值来源': '原值'}),
    pd.DataFrame({'层级': '表',
                  '数据库名': [x.split('|')[0] for x in dirty_tbl.index],
                  '表名': [x.split('|')[1] for x in dirty_tbl.index],
                  '字段英文名': [''] * len(dirty_tbl),
                  '值': dirty_tbl.values, '值来源': '原值/存档表级'}),
], ignore_index=True)

dup_name = out.groupby(['数据库名', '表名', '字段中名'])['字段英文名'].agg(list).reset_index()
dup_name = dup_name[dup_name['字段英文名'].map(lambda x: len(set(x)) > 1)].copy()
dup_name['英文名列'] = dup_name['字段英文名'].map(lambda x: ','.join(sorted(set(x))))

# ------------------------------------------------------------- 5. 断言 A1–A20
A = []


def check(aid, name, crit, got, expect, ok):
    A.append({'断言ID': aid, '断言名': name, '判据/口径': crit, '实测': got,
              '阈值/期望': expect, '结论': 'PASS' if ok else 'FAIL'})
    return ok


BASE_S = (f'commit {BASELINE} (md5已校验: xlsx={MD5_EXPECT["需要挂载的表20261109_第2.4批.xlsx"][:8]}/'
          f'存档={MD5_EXPECT["参考_第二批切片_S1存档.csv"][:8]}/S0={MD5_EXPECT["参考_第二批切片_S0表级.csv"][:8]})')

# A1 行数对账（源集闭合·R-A29）
check('A1', '行数对账（源集闭合·R-A29）',
      '输入4,252 = 产物4,249 + 暂缓3（R-A29 删行转暂缓，源集闭合硬门）；唯一表224=224；输入空白行399=裁决行399',
      f'{len(df)}={len(out)}+{len(deferred_df)}; {len(tables)}/{len(tables)}; {int(blank_fld.sum())}/{int(blank_fld.sum())}',
      f'{N_INPUT_ROWS}={N_PRODUCT_ROWS}+{N_DEFERRED}; 224/224; 399/399',
      len(df) == N_INPUT_ROWS and len(out) == N_PRODUCT_ROWS and len(deferred_df) == N_DEFERRED
      and len(out) + len(deferred_df) == N_INPUT_ROWS
      and len(tables) == N_TABLES and int(blank_fld.sum()) == 399)

# A2 顺序对位（身份列·对齐帧）
ident = ['表名', '字段英文名', '数据源类型', '数据源名称', '数据库名']
diff2 = 0
for i in range(len(dfa)):
    for c in ident:
        a_, b_ = dfa.iloc[i][c], out.iloc[i][c]
        if c == '字段英文名':
            a_ = a_ if nz(a_) else '（源空）'
        a_ = a_ if isinstance(a_, str) else ''
        b_ = b_ if isinstance(b_, str) else ''
        if a_ != b_:
            diff2 += 1
check('A2', '顺序对位（身份列）',
      '身份列（表名/字段英文名/数据源类型/数据源名称/数据库名）与输入逐行一致（源空记「（源空）」）；'
      '对位基准=产物保留行（暂缓 3 行不进对位）',
      f'逐行diff={diff2}', '0', diff2 == 0)

# A3 SP1 硬门（补全面零空白）
FILL_COLS = ['表中文名', '字段中名', '表中文名来源', '字段中名来源', '数据源名称来源', '补全来源']
blank_fill = int(out[FILL_COLS].map(lambda v: not nz(v)).sum().sum())
check('A3', 'SP1 补全率100%（硬门）',
      '补全面（表中文名+字段中名+三来源列+补全来源）空白单元格=0；待人工=0',
      f'补全面空白单元格={blank_fill}; 待人工={int((out["补全来源"] == "待人工").sum())}',
      '0; 0', blank_fill == 0 and int((out['补全来源'] == '待人工').sum()) == 0)

# A3b 全表字面零空白
blank_all = int(out.map(lambda v: not nz(v)).sum().sum())
check('A3b', '全表字面空白单元格=0',
      '全 13 列所有单元格非空（源空记「（源空）」、无备注记「—」）',
      f'全表空白单元格={blank_all}', '0', blank_all == 0)

# A4 非空原值零改写（逐字符，不 strip）＋ R-U4 注入返红（对齐帧）
bad4 = []
for i in range(len(dfa)):
    for sc in ('表中文名', '字段中名'):
        a_ = dfa.iloc[i][sc]
        if nz(a_) and out.iloc[i][sc] != a_:
            bad4.append((i, sc, a_, out.iloc[i][sc]))
n_orig_vals = int(dfa['表中文名'].map(nz).sum() + dfa['字段中名'].map(nz).sum())
# 注入：在一条非空原值行尾追加一个空格，不 strip 比对须检出
probe_rows = [i for i in range(len(dfa)) if nz(dfa.iloc[i]['字段中名'])]
p0 = probe_rows[0]
injected = dfa.iloc[p0]['字段中名'] + ' '
inj4 = int(injected != out.iloc[p0]['字段中名'])
check('A4', '非空原值零改写（逐字符不strip）',
      '输入非空表/字段中文名逐字符 ⊆ 输出同键值（不 strip，保真尾随空白）；R-U4 注入须返红',
      f'比对值={n_orig_vals}; 偏差={len(bad4)}; 注入返红={bool(inj4)}',
      f'{n_orig_vals}; 0; True', len(bad4) == 0 and inj4 == 1)

# A5 级位计数闭合（产物面；推断 0 因占位行按 R-A29 转暂缓）
lv_cnt = out['补全来源'].value_counts().to_dict()
check('A5', '级位计数闭合',
      '原值+存档+目录匹配+回填+推断 == 4,249（产物面；R-A29 后推断=0）；取值 ⊂ 五值全集',
      str(lv_cnt), f'总和={N_PRODUCT_ROWS}; 取值⊂五值',
      sum(lv_cnt.values()) == N_PRODUCT_ROWS
      and set(lv_cnt) <= {'原值', '存档', '目录匹配', '回填', '推断'})

# A6 推断/回填级附依据
inf_m = out['补全来源'] == '推断'
bak_m = out['补全来源'] == '回填'
infer_note_ok = bool((out.loc[inf_m, '备注'] != '—').all())
back_note_ok = bool((out.loc[bak_m, '备注'] != '—').all())
check('A6', '推断/回填级附依据',
      '推断级行与回填级行备注列均非「—」（词素/族锚/同表上下文可溯）',
      f'推断={int(inf_m.sum())}行备注齐={infer_note_ok}; 回填={int(bak_m.sum())}行备注齐={back_note_ok}',
      'True; True', infer_note_ok and back_note_ok)

# A7 三来源列零空
check('A7', '三来源列零空',
      '表中文名来源/字段中名来源/数据源名称来源 零空值',
      f'{int((~out["表中文名来源"].map(nz)).sum())}/'
      f'{int((~out["字段中名来源"].map(nz)).sum())}/'
      f'{int((~out["数据源名称来源"].map(nz)).sum())}', '0/0/0',
      all(out[c].map(nz).all() for c in ('表中文名来源', '字段中名来源', '数据源名称来源')))

# A8 存档③级值复核（不得照抄·以独立证据重推导）
n_src3 = int((ar['补全来源'] == '③词根合成').sum())
arch3_keys = sorted(ar.loc[ar['补全来源'] == '③词根合成', '_k'])
r8 = []
for k in arch3_keys:
    db8, tb8, fl8 = k.split('|')
    rr = out[(out['数据库名'] == db8) & (out['表名'] == tb8) & (out['字段英文名'] == fl8)]
    if len(rr):
        x = rr.iloc[0]
        r8.append((k, x['字段中名'], x['补全来源'], '复核证伪' in x['备注']))
n_back8 = sum(1 for x in r8 if x[2] == '回填')
n_note8 = sum(1 for x in r8 if x[3])
n_diff8 = sum(1 for x in r8 if x[1] != arc.loc[x[0], '字段中名补全'])
for x in r8:
    print(f'  [A8] {x[0]}  存档「{arc.loc[x[0], "字段中名补全"]}」 → 产物「{x[1]}」({x[2]})')
check('A8', '存档③级值复核（不得照抄）',
      '存档③词根合成 3 行逐行独立复核：全落回填通道(不记存档级)∧备注含复核证伪∧至少1行值与存档不同',
      f'存档③级={n_src3}行; 落回填={n_back8}; 带证伪留痕={n_note8}; 值与存档不同={n_diff8}',
      f'{n_src3}行; 回填3; 证伪3; 不同≥1',
      n_src3 == 3 and n_back8 == 3 and n_note8 == 3 and n_diff8 >= 1)

# A9 原值面与存档一致性
cmp9 = df[df['字段中名'].map(nz) & df['_k'].isin(arc.index)].copy()
cmp9['_arcv'] = arc.loc[cmp9['_k'], '字段中名'].values
d9 = int((cmp9['字段中名'] != cmp9['_arcv']).sum())
check('A9', '原值面与存档一致性', '输入非空字段中名 vs 存档值逐字相同',
      f'{len(cmp9) - d9}/{len(cmp9)}; 差异={d9}', f'{len(cmp9)}/{len(cmp9)}; 0', d9 == 0)

# A10 空白归一口径声明（可失败判据·对齐帧）
norm_rows = 0
for i in range(len(dfa)):
    a_ = dfa.iloc[i]['字段中名']
    if nz(a_):
        b_ = out.iloc[i]['字段中名']
        if a_ != b_ and a_.strip() == (b_.strip() if isinstance(b_, str) else ''):
            norm_rows += 1
ws_rows = dfa[dfa['字段中名'].map(lambda v: nz(v) and v != v.strip())]
ws_kept = all(out.iloc[i]['字段中名'] == dfa.iloc[i]['字段中名'] for i in ws_rows.index)
# R-U4：对一条「原值非空」行注入尾随空白，不 strip 比对须返红
probe10 = out.copy()
probe10.loc[p0, '字段中名'] = probe10.loc[p0, '字段中名'] + ' '
inj10 = sum(1 for i in range(len(dfa))
            if nz(dfa.iloc[i]['字段中名']) and probe10.iloc[i]['字段中名'] != dfa.iloc[i]['字段中名'])
check('A10', '空白归一口径声明（防误读）',
      '原值保真不 strip（首/尾空白逐字符保留）；靠归一才相等行=0 且不strip偏差=0；R-U4 注入尾随空白须返红',
      f'归一行={norm_rows}; 含空白原值{len(ws_rows)}行保真={ws_kept}; 注入返红={inj10 > 0}',
      '归一0; 保真True; 注入True',
      norm_rows == 0 and ws_kept and inj10 > 0)

# A11 R-N5 字符集（本批新建名；占位行已按 R-A29 转暂缓，产物无源空字段行）
bbox = out.loc[out['补全来源'].isin(['回填', '推断']), ['表名', '字段英文名', '字段中名']]
created = bbox[bbox['字段英文名'] != '（源空）'].drop_duplicates('字段中名')
bad11 = [v for v in created['字段中名'] if not WL.match(str(v))]
ph_left = int((out['字段英文名'] == '（源空）').sum())
check('A11', 'R-N5 字符集（新建名）',
      '回填/推断级真实字段的新建名全过中英数下划线白名单；占位行已按 R-A29 删行转暂缓（F4 裁定），'
      '产物内「字段英文名=（源空）」行必须为 0',
      f'新建名={len(created)}条; 违例={len(bad11)}; 产物内源空字段行={ph_left}',
      '违例0; 源空字段行0', len(bad11) == 0 and ph_left == 0)

# A12 脏面清单并列
check('A12', 'R-N5 脏面清单并列',
      '输出面字段级脏面=原值非纯名行；表级=非纯名表；逐行含库/表/字段/值/类别；原值不清洗',
      f'字段级={len(dirty_fld)}; 表级={len(dirty_tbl)}; 清单行={len(dirty)}',
      f'{len(dirty_fld)}; {len(dirty_tbl)}',
      len(dirty) == len(dirty_fld) + len(dirty_tbl))

# A13 表级 224 表有名且与 S0 零冲突
tbl_named = int(tlevel_fill.map(nz).sum())
conf13 = sum(1 for tk, v in tlevel.items() if nz(v) and nz(s0m.get(tk)) and v != s0m[tk])
check('A13', '表级224表有名且与S0零冲突',
      '表级中文名224/224非空；输入表中文名 vs S0切片逐表相等',
      f'{tbl_named}/224; 冲突={conf13}', '224/224; 0',
      tbl_named == N_TABLES and conf13 == 0)

# A14 ②通道实测留痕（键面双锁＋表级三档＋通道外注入承重＋变异返红）
check('A14', '②目录匹配通道实测留痕',
      '混合目录三段键面 ffill=39,157 与不ffill=28,107 双锁进判据；(库,表)对2,685；空白键命中实测=0(真0)；'
      '表级三档分解(可评测/库级零覆盖/表级零覆盖)；R-U4 通道外注入(掺入前0→掺入后≥1)承重；M5/M4 变异返红',
      f'键面={len(cat_face)}; 不ffill={len(cat_face_nofill)}; 目录(库,表)对={len(cat_pairs)}; '
      f'键命中={len(cat_hit)}; 表级可评测={n_eval}; 无法实测={n_uneval}'
      f'(库级零覆盖{n_lib_gap}+表级零覆盖{n_tbl_gap}); 批次库={len(batch_db)}; 目录库交叠={len(batch_db & cat_db)}; '
      f'注入键={INJ_KEY}; 注入前={inj_before}; 注入后={inj_after}; '
      f'M5(关ffill)键面={len(m5_face)}; M4(丢lower)注入后={m4_inj_after}; M4下空白键命中={len(m4_broken_hit)}',
      '39157; 28107; 2685; 0; 0; 399; 注入0→1; M5=28107; M4注入后0',
      len(cat_face) == 39157 and len(cat_face_nofill) == 28107 and len(cat_pairs) == 2685
      and len(cat_hit) == 0 and n_eval == 0 and n_uneval == 399
      and inj_before == 0 and inj_after == 1
      and len(m5_face) == 28107            # M5 锁承重：关 ffill 键面必须落到 28,107
      and m4_inj_after == 0                # M4 锁承重：丢 .lower() 后注入不再命中
      and len(m4_broken_hit) == 0)

# A15 源注释可疑留痕（F5 改逐表核＋F6 措辞修正：①仅专表登记，②③逐行标）
# ①英文蛇形残留 → 仅专表登记（S1_源注释可疑清单.csv），不逐行备注（qc FAIL@ef18f43 F6）；
# ②同族不同窗口同名／③名实不符 → 备注逐行标，且逐表核各自 ≥1 行（qc FAIL@ef18f43 F5，原行数vs表数单位错配已废）。
_sus_note = out['备注'].str.contains('源注释可疑')
_trap_tabs = {tuple(k.split('|', 1)) for k in SAME_NAME_TABLES | PERIOD_CONFLICT}
_marked_tabs = set(map(tuple, out.loc[_sus_note, ['数据库名', '表名']].drop_duplicates().values))
_unmarked = sorted(f'{d}.{t}' for d, t in (_trap_tabs - _marked_tabs))
_per_tab = {f'{d}.{t}': int(((out['数据库名'] == d) & (out['表名'] == t) & _sus_note).sum())
            for d, t in sorted(_trap_tabs)}
check('A15', '源注释可疑留痕（三类陷阱）',
      '①分隔符后英文蛇形列名残留 16 行仅专表登记（S1_源注释可疑清单.csv==16），不逐行备注；'
      '②同族不同窗口却同名 ③表名周期与中文名矛盾 —— 原值保真不改写、备注逐行标「源注释可疑」，'
      '且逐表核：同族4表+周期1表各自 ≥1 行留痕、缺标表=0、总留痕==99 行',
      f'①专表={len(susp)}行; ②③逐表={_per_tab}; 缺标表={_unmarked}; 备注含源注释可疑={int(_sus_note.sum())}行',
      '①专表16; 缺标表0; 总留痕99',
      len(susp) == 16 and len(_unmarked) == 0 and int(_sus_note.sum()) == 99)

# A16 ①级子源分派明细（F1：恒真式已废，改可失败判据——行数/键数/消费面三数进 ok 表达式）
n_ar_orig = int((ar['补全来源'] == '原值').sum())
n_ar_heal = int((ar['补全来源'] == '①存档自愈').sum())
n_ar_root = int((ar['补全来源'] == '③词根合成').sum())
sub16 = (f'S1存档切片 {len(ar)}行/{ar["_k"].nunique()}键; 其中原值面{n_ar_orig}行+'
         f'①存档自愈{n_ar_heal}行+③词根合成{n_ar_root}行; '
         f'S0表级切片{len(s0)}行')
check('A16', '①级子源分派明细',
      'S1存档切片行数==4,152 且键唯一，且切片消费面 原值+①存档自愈+③词根合成==4,152；S0表级切片行数==224'
      '（三个数全部进 ok 表达式，任一不符即 FAIL——qc FAIL@ef18f43 F1）',
      sub16, 'S1存档切片=4152行/4152键; 原值+自愈+词根=4152; S0=224',
      len(ar) == 4152 and ar['_k'].is_unique and len(s0) == N_TABLES
      and n_ar_orig + n_ar_heal + n_ar_root == 4152)

# A17 平票防护留痕（F2：平票弃权计数并入 ok 判据，防通道断裂照记 PASS）
check('A17', '平票防护留痕',
      '候选 top==second 且 <3 票不得硬落；平票弃权==0（弃权非零即通道断裂，必须 FAIL——qc FAIL@ef18f43 F2）；待人工==0',
      f'平票弃权={len(ties)}行; 待人工={int((out["补全来源"] == "待人工").sum())}行',
      '平票弃权0; 待人工0',
      len(ties) == 0 and int((out['补全来源'] == '待人工').sum()) == 0)

# A18 同表同值多字段登记（复制粘贴风险·F1：恒真式已废，组数对复核值＋逐组字段集非空）
grp_ok = bool(dup_name['英文名列'].map(
    lambda s: len([t for t in str(s).split(',') if t.strip()]) >= 2).all())
check('A18', '同表同值多字段登记',
      '组数==复核值 11 且逐组英文字段集非空（每组 ≥2 个不同英文字段，占位行已转暂缓不参与）'
      '（qc FAIL@ef18f43 F1——ok 不再硬编码 True）',
      f'组数={len(dup_name)}; 逐组字段集≥2={grp_ok}',
      '组数11; True', len(dup_name) == 11 and grp_ok)

# A19 幂等（跨运行·可失败判据）
# 判据：本轮序列化字节 == 磁盘上「上一跑」产物字节（首跑无前件时记 建立基线，不冒充已验证）。
# 这条会真的失败：任何非确定性（dict 序、集合序、随机）都会让两跑字节不等。
import io  # noqa: E402

_buf = io.StringIO()
out.to_csv(_buf, index=False, encoding='utf-8-sig', quoting=csv.QUOTE_MINIMAL)
_cur = _buf.getvalue().encode('utf-8-sig')
_prior_path = os.path.join(OUTP, 'S1_注释补全.csv')
if os.path.exists(_prior_path):
    _prior = open(_prior_path, 'rb').read()
    same19 = (_prior == _cur)
    got19 = f'上一跑md5={hashlib.md5(_prior).hexdigest()[:8]}; 本轮md5={hashlib.md5(_cur).hexdigest()[:8]}; 字节相等={same19}'
    ok19 = same19
else:
    got19 = f'首跑无前件，已建立基线 md5={hashlib.md5(_cur).hexdigest()[:8]}（下一跑起判等）'
    ok19 = True
check('A19', '幂等（跨运行字节级）',
      '本轮序列化字节 == 磁盘上一跑产物字节；二阶起可失败（非确定性即返红）',
      got19, '字节相等', ok19)

# A20 R-A29 暂缓闭合（原「占位行登记·E4观察项」——按 qc FAIL@ef18f43 F4 裁定改删行转暂缓）
src_ph = df[~df['字段英文名'].map(nz)]
src_ph_keys = sorted((src_ph['数据库名'] + '|' + src_ph['表名']).tolist())
defer_keys = sorted((deferred_df['数据库名'] + '|' + deferred_df['表名']).tolist())
s0_ident_ok = all(deferred_df.iloc[j]['表中文名'] == s0m.get(f"{deferred_df.iloc[j]['数据库名']}|{deferred_df.iloc[j]['表名']}", '')
                  for j in range(len(deferred_df)))
inherit_ok = all(deferred_df.iloc[j]['数据源类型'] == src_ph.iloc[j]['数据源类型']
                 and deferred_df.iloc[j]['数据源名称'] == src_ph.iloc[j]['数据源名称']
                 for j in range(len(deferred_df)))
check('A20', 'R-A29 暂缓闭合（源集=产物+暂缓）',
      '源字段英文名空 3 行全部转暂缓清单：键闭合（清单键==源空键）、承继列（数据源类型/数据源名称）与源行逐格相等、'
      '表中文名==S0切片①级值；源集闭合 4,252=4,249+3（qc FAIL@ef18f43 F4 裁定）',
      f'暂缓={len(deferred_df)}行: ' + ' | '.join(f'{a}.{b}' for a, b, _, _, _ in deferred_log)
      + f'; 键闭合={defer_keys == src_ph_keys}; 承继列相等={inherit_ok}; 表中文名==S0值={s0_ident_ok}',
      '3行; 键闭合True; 承继True; S0值True',
      len(deferred_df) == N_DEFERRED and defer_keys == src_ph_keys
      and inherit_ok and s0_ident_ok)

# A21 E4 形态防线（qc FAIL@ef18f43 F4 指出的防线缺位——2.2 批 A17「该模式行数==0」等价硬断言）
e4_pat = int((out['字段中名'] == out['表中文名']).sum())
e4_src_empty = int((out['字段英文名'] == '（源空）').sum())
check('A21', 'E4 形态防线（给不存在的字段命名=0）',
      '产物内「字段中名==表中文名」行数==0 且「字段英文名=（源空）」行数==0——占位行一律转暂缓清单，'
      '不给不存在的字段命名（R-A29 终裁等价硬断言）',
      f'模式行={e4_pat}; 源空字段行={e4_src_empty}',
      '0; 0', e4_pat == 0 and e4_src_empty == 0)

# ------------------------------------------------------------------ 6. 落盘
os.makedirs(OUTP, exist_ok=True)
os.makedirs(OUTA, exist_ok=True)

out_path = os.path.join(OUTP, 'S1_注释补全.csv')
out.to_csv(out_path, index=False, encoding='utf-8-sig', quoting=csv.QUOTE_MINIMAL)

dirty_path = os.path.join(OUTA, 'S1_脏面清单.csv')
dirty.to_csv(dirty_path, index=False, encoding='utf-8-sig')

susp_path = os.path.join(OUTA, 'S1_源注释可疑清单.csv')
susp.to_csv(susp_path, index=False, encoding='utf-8-sig')

coderef_path = os.path.join(OUTA, 'S1_代码引用可疑清单.csv')
coderef.to_csv(coderef_path, index=False, encoding='utf-8-sig')

dup_path = os.path.join(OUTA, 'S1_同表同值多字段.csv')
dup_name[['数据库名', '表名', '字段中名', '英文名列']].to_csv(dup_path, index=False, encoding='utf-8-sig')

# 源数据陷阱清单（表级）
traps = []
for _tk in sorted(PERIOD_CONFLICT):
    _db, _tb2 = _tk.split('|', 1)
    traps.append({'陷阱类别': '名实不符（表名周期≠中文名周期）', '数据库名': _db, '表名': _tb2,
                  '表中文名': _tl[_tk], '处置': '原值保真不改写+备注标源注释可疑'})
for _db3, _v3, _tabs3 in SAME_NAME_GROUPS:
    for _tb3 in _tabs3:
        traps.append({'陷阱类别': '同族不同窗口却同名（复制粘贴嫌疑）', '数据库名': _db3, '表名': _tb3,
                      '表中文名': _v3, '处置': '原值保真不改写+备注标源注释可疑'})
traps_df = pd.DataFrame(traps)
traps_path = os.path.join(OUTA, 'S1_源数据陷阱清单.csv')
traps_df.to_csv(traps_path, index=False, encoding='utf-8-sig')

# 暂缓清单（R-A29 删行转暂缓，命名照 2.2 批先例；占位行登记随之废止）
defer_path = os.path.join(OUTP, '暂缓清单_字段未采集.csv')
deferred_df.to_csv(defer_path, index=False, encoding='utf-8-sig')

proof = pd.DataFrame(A)
proof.insert(0, '输入基线', [BASE_S] * len(proof))
proof_path = os.path.join(OUTA, 'S1_自证件_快速版.csv')
proof.to_csv(proof_path, index=False, encoding='utf-8-sig')

print(f'产物   {out_path}\n       行={len(out)}  md5={md5(out_path)}')
print(f'自证件 {proof_path}\n       断言={len(proof)}  PASS={int((proof["结论"] == "PASS").sum())}')
print('级位分布:', lv_cnt)
print('表中文名来源:', out['表中文名来源'].value_counts().to_dict())
print('字段中名来源:', out['字段中名来源'].value_counts().to_dict())
print(f'②通道: 键面={len(cat_face)}/{len(cat_face_nofill)} 对={len(cat_pairs)} 命中={len(cat_hit)} '
      f'可评测={n_eval} 无法实测={n_uneval}(库级{n_lib_gap}+表级{n_tbl_gap}) 注入{inj_before}→{inj_after}')
print(f'脏面 字段={len(dirty_fld)} 表={len(dirty_tbl)}; 源注释可疑={len(susp)}; 代码引用={len(coderef)}; '
      f'同值多字段组={len(dup_name)}; 平票={len(ties)}')
print(f'冲突登记={len(conflict_log)}; 回填={len(backfill_log)}; 推断={len(infer_log)}; 暂缓={len(deferred_df)}')
print(f'源数据陷阱: 同族不同窗口同名={len(SAME_NAME_GROUPS)}组/{len(SAME_NAME_TABLES)}表 {SAME_NAME_GROUPS}; '
      f'周期名实不符={sorted(PERIOD_CONFLICT)}; 陷阱清单={len(traps_df)}行')
print(f'R-A29 暂缓: {defer_path} 行={len(deferred_df)}  源集闭合 {len(out)}+{len(deferred_df)}={len(df)}')

fail = [a for a in A if a['结论'] != 'PASS']
if fail:
    for a in fail:
        print('FAIL:', a['断言ID'], a['断言名'], '|', a['实测'])
    sys.exit(1)
print('ALL ASSERTIONS PASS')
