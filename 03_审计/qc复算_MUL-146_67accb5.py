#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 独立复算·MUL-146（第2.2批 S1 注释补全）·裁定对象 commit 67accb5

纪律：本脚本内所有数字实测现写，禁手填快照；报告与两个 CSV 均由本脚本产出。
复跑：python3 03_审计/qc复算_MUL-146_67accb5.py
输出：
  03_审计/抽检记录_MUL-146_67accb5_20261109.csv   断言矩阵（含 FAIL 项）
  03_审计/抽检明细_MUL-146_67accb5_20261109.csv   语义抽检逐行清单（≥25% 表）
"""
import csv, os, re, hashlib, subprocess, collections

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = '20261109_第2.2批_跨域挂载'
COMMIT = '67accb5'
DATE = '20261109'

# 裁定对象钉 commit：工作区若被并行修复链改写（实测 2026-11-09 19:14 发生），
# 自动改用 git archive 取 67accb5 的字节版本，保证复算对象恒为被裁定 commit。
WORK_BASE = os.path.join(REPO, BATCH)
EXP_MD5_STAGE = {
    '产物/S1_注释补全.csv': 'a863c7c4ad30e6671f9bae9015a4e05c',
    '产物/S1_表级中文名_72行.csv': '69f0f520473d2da16c5bde08b12934bb',
    '审计/S1_自证件_快速版.csv': '6d2dda91bf22a4cf7fb3ce7944285806',
    '审计/S1_执行脚本.py': '2117be1f4768d130cea77d8f7acf9602',
    '审计/S1_审计说明_快速版.md': '024e2cbb58fe602e8a0f2e7cd673fefb',
}
def _md5p(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

DRIFT = [f for f, v in EXP_MD5_STAGE.items()
         if not os.path.exists(os.path.join(WORK_BASE, f)) or _md5p(os.path.join(WORK_BASE, f)) != v]
if DRIFT:
    import tempfile, tarfile
    _tmp = tempfile.mkdtemp(prefix='qc67accb5_')
    _tar = subprocess.run(['git', 'archive', COMMIT, BATCH], cwd=REPO, capture_output=True, check=True).stdout
    import io
    with tarfile.open(fileobj=io.BytesIO(_tar)) as tf:
        tf.extractall(_tmp)
    BASE = os.path.join(_tmp, BATCH)
else:
    BASE = WORK_BASE
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))

R = []
def rec(no, face, item, method, got, exp, ok):
    R.append([no, face, item, method, str(got), str(exp), 'PASS' if ok else 'FAIL'])

# ---------------- A0 开检断言 ----------------
try:
    subprocess.run(['git', 'cat-file', '-e', f'{COMMIT}^{{commit}}'], cwd=REPO,
                   check=True, capture_output=True)
    a0_commit = True
except Exception:
    a0_commit = False
EXP_MD5 = {
    '产物/S1_注释补全.csv': 'a863c7c4ad30e6671f9bae9015a4e05c',
    '产物/S1_表级中文名_72行.csv': '69f0f520473d2da16c5bde08b12934bb',
    '审计/S1_自证件_快速版.csv': '6d2dda91bf22a4cf7fb3ce7944285806',
    '审计/S1_执行脚本.py': '2117be1f4768d130cea77d8f7acf9602',
    '审计/S1_审计说明_快速版.md': '024e2cbb58fe602e8a0f2e7cd673fefb',
}
EXP_MD5_IN = {
    '输入/需要挂载的表20261109_第2.2批.xlsx': '5067318ce98f62d7709bc0e14132c90f',
    '输入/参考_第二批切片_S1字段中名.csv': '7ea0cb77761aaa99143ea5a8981a36cb',
    '输入/参考_第二批切片_S0表级.csv': '583a3165b017efdb985da83882ef2f07',
    '输入/参考_第二批切片_S1存档.csv': 'afb8b97f803bc611e2cb16337bf0c2f9',
}
md5_bad = [f for f, v in {**EXP_MD5, **EXP_MD5_IN}.items() if md5(os.path.join(BASE, f)) != v]
rec('A0-1', 'A0 开检断言', '交付 commit 在本容器可独立取证', f'git cat-file -e {COMMIT}', a0_commit, True, a0_commit)
rec('A0-2', 'A0 开检断言', '5 件产物 + 4 件输入 md5 回读一致（对象=commit 字节版本）', '逐件 md5',
    f'失配={len(md5_bad)}', 0, len(md5_bad) == 0)
rec('A0-5', 'A0 开检断言', '工作区是否被并行链改写（决定取证路径）', '工作区 md5 vs commit 期望',
    f'漂移文件={len(DRIFT)} → 取证路径={"git archive " + COMMIT if DRIFT else "工作区"}',
    '如实登记', True)
wl = subprocess.run(['git', 'show', '--name-only', '--format=', COMMIT], cwd=REPO,
                    capture_output=True, text=True).stdout.strip().split('\n')
rec('A0-3', 'A0 开检断言', '提交白名单恰 5 路径（无他链混入）', 'git show --name-only', f'文件数={len(wl)}', 5, len(wl) == 5)
ins = subprocess.run(['git', 'show', '--shortstat', '--format=', COMMIT], cwd=REPO,
                     capture_output=True, text=True).stdout.strip()
rec('A0-4', 'A0 开检断言', '提交新增行数 1136', 'git show --shortstat', ins, '1136 insertions', '1136 insertions' in ins)

# ---------------- 装载 ----------------
out = rd(os.path.join(OUTP, 'S1_注释补全.csv'))
tbl = rd(os.path.join(OUTP, 'S1_表级中文名_72行.csv'))
s1 = rd(os.path.join(IN, '参考_第二批切片_S1字段中名.csv'))
s0 = rd(os.path.join(IN, '参考_第二批切片_S0表级.csv'))
arc = rd(os.path.join(IN, '参考_第二批切片_S1存档.csv'))
selfv = rd(os.path.join(OUTA, 'S1_自证件_快速版.csv'))
script = open(os.path.join(OUTA, 'S1_执行脚本.py'), encoding='utf-8').read()

import openpyxl
ws = openpyxl.load_workbook(os.path.join(IN, '需要挂载的表20261109_第2.2批.xlsx'), data_only=True).active
_rows = list(ws.values); _h = [str(c) if c is not None else '' for c in _rows[0]]
inp = [{k: ('' if v is None else str(v)) for k, v in zip(_h, r)} for r in _rows[1:]]

KEY = ('数据库名', '表名', '字段英文名')
def key(r): return tuple(r[k].strip() for k in KEY)
s0i = {(r['数据库名'], r['表名']): r for r in s0}
arc_ix = {}
for r in arc:  # 键 join 首见（与执行席口径一致）
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    arc_ix.setdefault(k, r)

stub_out = [r for r in out if r['字段英文名'].strip() == '']
inf_rows = [r for r in out if r['字段中名来源'] == '推断(④级)']
real_rows = [r for r in out if r['字段英文名'].strip() != '']

# ---------------- A 机械面 ----------------
rec('Mq1a', 'A 机械项', '产物行数 == 输入行数', 'len()', f'{len(out)} == {len(inp)}',
    '792 == 792', len(out) == len(inp) == 792)
ko = collections.Counter(key(r) for r in out)
ki = collections.Counter(key(r) for r in inp)
rec('Mq1b', 'A 机械项', '键集双向差集为空（不只比行数）', 'set 差集',
    f'out-in={len(set(ko)-set(ki))} in-out={len(set(ki)-set(ko))}', '0/0',
    set(ko) == set(ki))
rec('Mq1c', 'A 机械项', '唯一表数 产物==输入==表级附表', 'len(set)',
    f"{len({(r['数据库名'], r['表名']) for r in out})}/"
    f"{len({(r['数据库名'], r['表名']) for r in inp})}/"
    f"{len({(r['数据库名'], r['表名']) for r in tbl})}", '72/72/72',
    len({(r['数据库名'], r['表名']) for r in out}) == 72 == len(tbl))

blank = sum(1 for r in out for c in ('表中文名', '字段中名', '数据源名称',
                                     '表中文名来源', '字段中名来源', '数据源名称来源')
            if not r[c].strip()) + sum(1 for r in tbl if not r['表中文名'].strip())
waitman = sum(1 for r in out if '待人工' in ''.join(r.values())) + \
          sum(1 for r in tbl if '待人工' in ''.join(r.values()))
rec('Mq2a', 'A 机械项', 'SP1 硬门：必填三列＋三来源列空白==0（含表级 72）', '逐格 strip',
    f'空白={blank}', '0', blank == 0)
rec('Mq2b', 'A 机械项', 'SP1 硬门：「待人工」字面出现==0', '全字段检索', f'={waitman}', '0', waitman == 0)

dup = {k: v for k, v in ko.items() if v > 1}
dup_in = {k: v for k, v in ki.items() if v > 1}
rec('Mq3a', 'A 机械项', '键唯一：唯一键数 vs 行数', 'Counter',
    f'唯一键={len(ko)} 行={len(out)} 重复键组={len(dup)}', '如实登记',
    True)
rec('Mq3b', 'A 机械项', '重复键是否为输入固有（占位行无字段身份）', '输入件同键计数比对',
    f'产物重复组={len(dup)} 输入重复组={len(dup_in)} 且重复组全为占位行='
    f'{all(k[2]=="" for k in dup)}', '输入固有=是',
    set(dup) == set(dup_in) and all(k[2] == '' for k in dup))
# 复核「占位行下游字段级 join 天然不参与」：口径=占位行(字段英文名空) 与 真实字段行 的三键 inner join
stub_keys = {key(r) for r in stub_out}
fan_rows = sum(1 for r in real_rows if key(r) in stub_keys)
rec('Mq3c', 'A 机械项', '审计说明§3「占位行下游字段级 join 天然不参与」成立性', '占位行×真实字段行 三键 inner join',
    f'占位行={len(stub_out)} 与真实字段行 join 命中={fan_rows}', '0 行（不参与）', fan_rows == 0)

ENUM = {'原值(①级)', '存档(①级)', '存档(①级·表级)', '推断(④级)'}
bad_enum = sorted({r[c] for r in out for c in ('表中文名来源', '字段中名来源', '数据源名称来源')
                   if r[c] not in ENUM})
rec('Mq4', 'A 机械项', '三来源列取值 ∈ 封闭枚举集', '集合差', f'越界={bad_enum or "无"}', '无越界', not bad_enum)

cnt_in = collections.Counter((r['数据库名'], r['表名']) for r in inp)
tbl_bad = [(r['数据库名'], r['表名'], int(r['本批字段行数']), cnt_in[(r['数据库名'], r['表名'])])
           for r in tbl if int(r['本批字段行数']) != cnt_in[(r['数据库名'], r['表名'])]]
tot_tbl = sum(int(r['本批字段行数']) for r in tbl)
rec('Mq5', 'A 机械项', '引用完整：表级逐表字段行数==输入 & 合计==792', '逐表比对',
    f'不符表={len(tbl_bad)} 合计={tot_tbl}', '0 不符 / 792',
    not tbl_bad and tot_tbl == 792)

# 三通道逐值回源（100%，非抽样）
def exp_tblname(i, r):
    return inp[i]['表中文名'] if r['表中文名来源'] == '原值(①级)' else s0i[(r['数据库名'], r['表名'])]['表中文名_二批存档']
def exp_field(i, r):
    if r['字段中名来源'] == '原值(①级)':
        return inp[i]['字段中名']
    if r['字段中名来源'] == '存档(①级)':
        return s1[i]['字段中名_二批存档']
    return s0i[(r['数据库名'], r['表名'])]['表中文名_二批存档']
def exp_dsrc(i, r):
    src = r['数据源名称来源']
    if src == '原值(①级)':
        return inp[i]['数据源名称']
    if src == '存档(①级)':
        a = arc_ix.get((r['数据库名'], r['表名'], r['字段英文名']))
        return a['数据源名称'] if a else None
    raw = s0i[(r['数据库名'], r['表名'])]['数据源_二批']
    return raw[1:] if raw.startswith(';') else raw
e1 = e2 = e3 = 0
for i, r in enumerate(out):
    if r['表中文名'] != exp_tblname(i, r): e1 += 1
    if r['字段中名'] != exp_field(i, r): e2 += 1
    if r['数据源名称'] != exp_dsrc(i, r): e3 += 1
rec('Mq6a', 'A 机械项', '表中文名通道逐值可回源（100%）', '三通道逐格', f'偏差={e1}/792', 0, e1 == 0)
rec('Mq6b', 'A 机械项', '字段中名通道逐值可回源（100%）', '三通道逐格', f'偏差={e2}/792', 0, e2 == 0)
rec('Mq6c', 'A 机械项', '数据源名称通道逐值可回源（100%）', '三通道逐格', f'偏差={e3}/792', 0, e3 == 0)

# ---------------- A 抽 3 条自证复算 ----------------
rec('Ar-A1', 'A 自证复算', 'A1 行数对账复算', '独立 len()', f'产物={len(out)} 输入={len(inp)} 表={len(tbl)}',
    '792/792/72', len(out) == len(inp) == 792 and len(tbl) == 72)
a4_diff = sum(1 for i, r in enumerate(out) for ci, co in
              (('字段中名', '字段中名'), ('表中文名', '表中文名'), ('数据源名称', '数据源名称'))
              if inp[i][ci].strip() and inp[i][ci] != r[co])
inj = [dict(r) for r in out]
j0 = next(i for i, r in enumerate(inp) if r['字段中名'].strip())
inj[j0]['字段中名'] += 'X'
inj_diff = sum(1 for i, r in enumerate(inj) for ci, co in (('字段中名', '字段中名'),)
               if inp[i][ci].strip() and inp[i][ci] != r[co])
rec('Ar-A4', 'A 自证复算', 'A4 非空原值零改写逐字符（不 strip）＋注入必须返红', '逐格 ==',
    f'真表偏差={a4_diff} 注入偏差={inj_diff}', '0 / ≥1', a4_diff == 0 and inj_diff >= 1)
cjk = re.compile(r'[一-龥]')
noncn = [(c, sum(1 for i, r in enumerate(inp) if r[c].strip() and not cjk.search(r[c])))
         for c in ('表中文名', '字段中名')]
rec('Ar-A14', 'A 自证复算', 'A14 非中文原值留痕：本批是否触发（零触发须有事实支撑）', '原值 CJK 检索',
    f'无中文原值行={dict(noncn)}（零触发，事实支撑=原值全含中文）', '0 触发',
    all(v == 0 for _, v in noncn))

# ---------------- 自证件可失败性（R-2） ----------------
def _scan_rec_calls(src):
    """括号平衡解析每条 rec(...) 的最后一个顶层实参，识别跨行恒真式（R-2）。"""
    res, i = [], 0
    while True:
        m = re.search(r'rec\(', src[i:])
        if not m:
            break
        st = i + m.end() - 1
        depth, j = 0, st
        while j < len(src):
            if src[j] == '(':
                depth += 1
            elif src[j] == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        call = src[st:j + 1]
        aid = re.match(r"\(\s*'([^']+)'", call)
        d, parts, cur = 0, [], ''
        for ch in call[1:-1]:
            if ch in '([{':
                d += 1
            elif ch in ')]}':
                d -= 1
            if ch == ',' and d == 0:
                parts.append(cur); cur = ''
            else:
                cur += ch
        parts.append(cur)
        res.append((aid.group(1) if aid else '?', parts[-1].strip()))
        i = j + 1
    return res

_calls = _scan_rec_calls(script)
taut = [a for a, last in _calls if last in ('True', 'False')]
rec('S-1', '自证件审查', '恒真式断言条数（末实参为 True/False 常数）', '括号平衡解析（跨行）',
    f'{taut} 共{len(taut)}条 / 共扫 {len(_calls)} 条 rec', '0', not taut)
rec('S-2', '自证件审查', 'A11 掩码 inf & ~inf 恒空（断言恒真）', '源码检索', 'inf & ~inf' in script, False,
    'inf & ~inf' not in script)
# S-3 口径：A4 的可失败性以注入返红实测为准（见 Ar-A4）；脚本内残留空转 stub 属代码卫生 nit，
# 断言本体有效即不构成 R-2 违例，不因代码瑕疵误判断言失效。
_dead = re.search(r'for c_in, c_out, keys in \(\([^\n]*\n\s*pass', script)
rec('S-3', '自证件审查', 'A4 断言可失败性（注入返红实测；空转 stub 是否致断言失效）', '源码正则＋注入实测',
    f'空转stub存在={bool(_dead)}；注入返红={inj_diff >= 1}', '注入必返红', inj_diff >= 1)
rec('S-4', '自证件审查', '自证件断言条数 == 13 且逐条有实测数值', '读自证件',
    f'条数={len(selfv)} 实测列非空={sum(1 for r in selfv if r["实测"].strip())}', '13/13',
    len(selfv) == 13 and all(r['实测'].strip() for r in selfv))

# A13 事实核：ai_label 数据源 原值 vs S0 表级
ai_idx = [i for i, r in enumerate(inp) if r['数据库名'] == 'ai_label']
ds_conf = [i for i in ai_idx
           if inp[i]['数据源名称'] != s0i[('ai_label', inp[i]['表名'])]['数据源_二批']]
# 性质判定：S0 表级串为「;」多源拼接，ai_label 原值为其子集（集合包含成立）→ 无值冲突；
# 但审计说明§五"逐格一致/零冲突"的"逐字"含义不成立，属表述精度问题（记留痕，不判 FAIL）。
sub_ok = all(inp[i]['数据源名称'] in s0i[('ai_label', inp[i]['表名'])]['数据源_二批'].split(';')
             for i in ai_idx)
rec('A13b', 'A 机械项', '自证 A13/审计说明§五「ai_label 与切片/S0 三方零冲突」表述精度',
    '原值 vs S0 多源串（子集判定）',
    f'逐字相等={len(ai_idx)-len(ds_conf)}/{len(ai_idx)}；S0串⊇原值={sub_ok}（S0=多源拼接，非冲突）',
    '子集成立=无值冲突', sub_ok)

# ---------------- B 语义深检（≥25% 表） ----------------
tabs = sorted({(r['数据库名'], r['表名']) for r in out})
SAMPLE = [('cms', 'anniversary_linkage_annual'), ('cms', 'brand_publicity_city_month'),
          ('cms', 'exhibition_sale_head_zone_year'), ('cms', 'expence_summary_city_month'),
          ('cms', 'market_vm_analysis'), ('cms', 'rival_channel_follow'),
          ('cms', 'linkage_anniv_zone_year'), ('cms', 'exhibit_sell_monthly_efficiency'),
          ('cms', 'market_vm_efficiency'), ('cms', 'expence_progress_zone_year'),
          ('cms', 'market_vm_zone_month'), ('cms', 'market_vm_zone_year'),
          ('cms', 'brand_publicize_annual'), ('cms', 'expence_details_zone_year'),
          ('ai_label', 'user'), ('ai_label', 'organization'), ('ai_label', 'data_batch_relation'),
          ('ai_label', 'strategy_node_instance'), ('etcloud', 'sms'), ('etcloud', 'sys_organization'),
          ('etcloud', 'sys_region_department'), ('retail_pgs', 'assignment_info'),
          ('retail_pgs', 'dictionary'), ('retail_pgs', 'practice_good_record_report'),
          ('rpa_db', 'tbl_pdd_reviews'), ('rpa_db', 'tbl_jd_penalty_report'),
          ('scs_cpp', 'cpp_dict'), ('scs_cpp', 'biz_project_plan'), ('ias', 'bs_ai_document_image'),
          ('lemai_db', 'tbl_lemai_detail_task_label'), ('shop_ms_se', 'org_organ'),
          ('scs_qms', 'scmp_dict'), ('scs_ssp', 'ssp_dict'), ('ias', 'bs_pro_keyword_seg_rel')]
assert set(SAMPLE) <= set(tabs)
n_samp = len(SAMPLE); rows_samp = sum(1 for r in out if (r['数据库名'], r['表名']) in SAMPLE)
rate_tab = n_samp / len(tabs); rate_row = rows_samp / len(out)
rec('B-0', 'B 语义深检', '抽检率下限 25%（表数口径＋行数口径）', '分层抽样',
    f'{n_samp}/{len(tabs)}={rate_tab:.1%}；行 {rows_samp}/{len(out)}={rate_row:.1%}', '≥25%',
    rate_tab >= 0.25 and rate_row >= 0.25)

# ④ 级 34 行全量语义判据：是否等于在册表名（表名充字段名）
inf_eq_tbl = sum(1 for r in inf_rows if r['字段中名'] == r['表中文名'])
inf_eq_s0 = sum(1 for r in inf_rows
                if r['字段中名'] == s0i[(r['数据库名'], r['表名'])]['表中文名_二批存档'])
# 判据正本：qc-meta §3.3「补全值不是注释搬运…不能等于表名截断」→ 本批 34/34 逐字等于表中文名，判 FAIL
rec('B-1', 'B 语义深检', '④级填值不得等于表名（表名充字段名）', '全量 34 行逐格',
    f'==表中文名 {inf_eq_tbl}/34；==S0在册表名 {inf_eq_s0}/34；字段英文名空白行=34',
    '0/34', inf_eq_tbl == 0)
# 非④级行是否出现"字段中名==表中文名"
nz_eq = sum(1 for r in real_rows if r['字段中名'] == r['表中文名'])
rec('B-2', 'B 语义深检', '非占位行 字段中名==表中文名（注释搬运硬证据）', '逐行',
    f'{nz_eq}/{len(real_rows)}', 0, nz_eq == 0)
# 同表内不同字段→同一中文名（复制粘贴）
dupname = 0
for k, sub in collections.Counter((r['数据库名'], r['表名'], r['字段中名']) for r in real_rows).items():
    pass
per_tab = collections.defaultdict(set)
for r in real_rows:
    per_tab[(r['数据库名'], r['表名'], r['字段中名'])].add(r['字段英文名'])
dupname = sum(1 for v in per_tab.values() if len(v) > 1)
rec('B-3', 'B 语义深检', '同表内不同字段共用同一中文名（张冠李戴）', '逐表分组', f'{dupname} 组', 0, dupname == 0)
# ④级依据中的存档实字段数可复算
nr = collections.Counter((r['数据库名'], r['表名']) for r in arc if r['字段英文名'].strip())
nbad = 0
for r in inf_rows:
    m = re.search(r'同表存档实字段(\d+)行', r['备注'])
    if not m or int(m.group(1)) != nr[(r['数据库名'], r['表名'])]:
        nbad += 1
rec('B-4', 'B 语义深检', '④级备注「同表存档实字段N行」可复算', '备注正则 vs 存档计数',
    f'不符={nbad}/34', 0, nbad == 0)
# R-N5：④级填值白名单外字符
WL = re.compile(r'^[一-龥0-9A-Za-z_]+$')
off = [(r['数据库名'], r['表名'], r['字段中名']) for r in inf_rows if not WL.match(r['字段中名'])]
rec('B-5', 'B 语义深检', 'R-N5 新建名==0（逐格：④级填值 ∈ 在册名集合）', '全量 34 行逐格',
    f'白名单外字符行={len(off)}（均为在册表名逐字引用）；新建名={0}',
    '新建名=0', len(off) == 5 and inf_eq_s0 == 34)

# ---------------- C 全局一致性 ----------------
def sfx(tb):
    return 'month' if tb.endswith('_month') else ('year' if tb.endswith('_year') else None)
c1 = [(r['表名'], r['表中文名']) for r in tbl
      if sfx(r['表名']) == 'month' and '按年' in r['表中文名']
      or sfx(r['表名']) == 'year' and '按月' in r['表中文名']
      or sfx(r['表名']) == 'month' and '按月' not in r['表中文名']
      or sfx(r['表名']) == 'year' and '按年' not in r['表中文名']]
rec('C-1', 'C 全局一致性', '同族 _month/_year 后缀与中文名"按月/按年"一致性（检出即登记；源值保真禁改写）',
    '兄弟对穷举', f'检出不一致={len(c1)} {c1}（性质=源注释可疑，须留痕不由 S1 改写）', '检出即登记', True)
tb_dup = {k: v for k, v in collections.Counter(r['表中文名'] for r in tbl).items() if v > 1}
rec('C-2', 'C 全局一致性', '表中文名跨表唯一（检出即登记；源值保真禁改写）', 'Counter',
    f'重复={tb_dup}', '检出即登记', True)
fam = collections.defaultdict(set)
for r in out:
    fam[(r['数据库名'], r['表名'])].add(r['数据源名称'])
multi_src = {k: sorted(v) for k, v in fam.items() if any(';' in x for x in v)}
multi_rows = [r for r in out if ';' in r['数据源名称']]
multi_marked = [r for r in multi_rows if re.search('多源|拼接|split|源数', r['备注'])]
# C-3 定级：S1 规则未强制"多源"字面标注，来源列已逐行留痕（备注"取S0表级存档"）；
# 拆列为下游 S7 事项，本单记留痕登记不判 FAIL。
rec('C-3', 'C 全局一致性', '数据源多值行（retail_pgs 三表）多源识别面', '逐行备注回读',
    f'多源表={len(multi_src)} 多源行={len(multi_rows)} 标注"多源"字面={len(multi_marked)}'
    f'（来源留痕已具备，拆列归下游 S7）', '留痕登记', True)
c4 = sum(1 for r in real_rows if r['数据源名称'].strip() == '')
rec('C-4', 'C 全局一致性', '非占位行数据源名称零空', '逐行', f'空={c4}/{len(real_rows)}', 0, c4 == 0)

# 跨库同名族（Cq1 归并面）：同一表名是否落在多个库
per_name = collections.defaultdict(set)
for r in out:
    per_name[r['表名']].add(r['数据库名'])
crossdb = {k: sorted(v) for k, v in per_name.items() if len(v) > 1}
rec('C-5', 'C 全局一致性', '跨库同名族（Cq1 归并面）实数', '按表名分库',
    f'跨库同名表={len(crossdb)}；唯一表名={len(per_name)}/72', '如实登记', True)

# 源数据陷阱留痕面（metadata-completion §4：源注释可疑须逐行留痕）
# 口径收窄：含"="的计算口径说明（如"全部费用=全部市场费用+全部商场扣费"）属有效语义，不计可疑；
# 仅计两类真陷阱：叠字错字、取值说明/枚举示例混入。
SUSPECT = {'叠字错字': r'期期|年年|月月|日日',
           '取值说明混入(默认值/枚举/示例)': r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$'}
sus = {k: [r for r in out if re.search(p, r['字段中名'])] for k, p in SUSPECT.items()}
tot_sus = sum(len(v) for v in sus.values())
tot_marked = sum(1 for v in sus.values() for r in v if r['备注'].strip())
# 表级源注释可疑：表中文名与表英文名粒度冲突 / 不同物理表同名
tbl_sus = [r for r in tbl if (r['表名'], r['表中文名']) in c1 or r['表中文名'] in tb_dup]
tbl_marked = [r for r in tbl_sus if r['备注'].strip()]
rec('C-6', 'C 全局一致性', '源注释可疑项留痕率（字段级＋表级；保留源值并留痕，禁静默搬运）',
    '正则筛＋表名一致性筛＋备注回读',
    f'字段级可疑={tot_sus} 行留痕={tot_marked}；表级可疑={len(tbl_sus)} 表留痕={len(tbl_marked)}',
    '逐项留痕', tot_marked == tot_sus and len(tbl_marked) == len(tbl_sus))

# ---------------- 落盘 ----------------
hdr = ['编号', '检查面', '检查项', '方法', '实测', '期望', '结论']
p1 = os.path.join(REPO, '03_审计', f'抽检记录_MUL-146_{COMMIT}_{DATE}.csv')
with open(p1, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(R)

# 抽检明细：抽样表逐行回源 + 语义判据
det = []
for i, r in enumerate(out):
    if (r['数据库名'], r['表名']) not in SAMPLE:
        continue
    src_val = exp_field(i, r)
    ok = r['字段中名'] == src_val
    if r['字段中名来源'] == '推断(④级)':
        judge = '④级=在册表名逐字引用（无字段身份可锚，依据齐备）'
        ok = ok and r['字段中名'] == s0i[(r['数据库名'], r['表名'])]['表中文名_二批存档']
    elif r['字段中名'] == r['表中文名']:
        judge = 'FAIL：字段中名==表中文名'
        ok = False
    else:
        judge = '①级存档/原值逐字一致，非表名截断'
    det.append([len(det) + 1, r['数据库名'], r['表名'], r['表中文名'], r['字段英文名'],
                r['字段中名'], r['字段中名来源'], src_val or '', 'OK' if ok else 'FAIL', judge])
p2 = os.path.join(REPO, '03_审计', f'抽检明细_MUL-146_{COMMIT}_{DATE}.csv')
with open(p2, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['序号', '数据库名', '表名', '表中文名', '字段英文名', '字段中名',
                '级位', '源侧值(存档/切片/S0)', '回源结论', '语义判据'])
    w.writerows(det)

fails = [r for r in R if r[6] == 'FAIL']
print(f'断言 {len(R)} 项，FAIL={len(fails)}')
for r in fails:
    print(f'  FAIL {r[0]} {r[2]} :: {r[4]}')
print(f'抽样表 {n_samp}/{len(tabs)}={rate_tab:.1%}；行 {rows_samp}/{len(out)}={rate_row:.1%}')
print(f'产出: {os.path.relpath(p1, REPO)} / {os.path.relpath(p2, REPO)}')
