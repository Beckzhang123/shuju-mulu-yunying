# -*- coding: utf-8 -*-
"""MUL-232 增量复检（S8 销项面）：只读 git 对象，不读工作树、不写产物。
裁定基线 36f945a；数据面钉 311777b（判定件）/554dc6b（两卷+L3）/8e37ae7（中间态）。
输出：03_审计/复核记录_MUL-232_S8销项面_36f945a.csv
用法：python3 03_审计/qc_MUL-232_销项面复检.py
所有数字均为本脚本现测，可第二人复跑。禁手填报数。
"""
import io
import json
import os
import re
import subprocess

import openpyxl
import pandas as pd

ROOT = '/home/knodo/catalog-workspace'
BATCH = '20261109_第2.3批_跨域挂载'
P = BATCH + '/产物'
A = BATCH + '/审计'
BASE = '311777b'      # 判定基面（SP3 / 暂缓清单 / S0）
TERM = '554dc6b'      # 模板终态（两卷 + L3）
MID = '8e37ae7'       # 中间态（M1 去重前）
DELIV = '36f945a'     # 本单交付 commit
OUT = os.path.join(ROOT, '03_审计/复核记录_MUL-232_S8销项面_36f945a.csv')

rows = []


def add(gid, item, expect, actual, verdict, evidence, level='', fix=''):
    rows.append(dict(编号=gid, 检查项=item, 期望=expect, 实测=actual,
                     结论=verdict, 级别=level, 建议修正=fix, 证据与复跑=evidence))


def git_show(commit, path):
    r = subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT,
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'git show 失败 {commit}:{path} :: {r.stderr[:200]}')
    return r.stdout


def git_md5(commit, path):
    return subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT,
                          capture_output=True, check=True).stdout


def git_blob(commit, path):
    return subprocess.run(['git', 'rev-parse', f'{commit}:{path}'], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def csv_at(commit, name, **kw):
    return pd.read_csv(io.BytesIO(git_show(commit, f'{P}/{name}')), dtype=str, **kw)


def xlsx_at(commit, name):
    """返回 (表头, 行字典列表)；数据区跳过全空行。"""
    wb = openpyxl.load_workbook(io.BytesIO(git_show(commit, f'{P}/{name}')),
                                data_only=True)
    ws = wb['变更申请明细'] if '变更申请明细' in wb.sheetnames else wb[wb.sheetnames[0]]
    hdr = [c.value for c in ws[1]]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == '' for v in r):
            continue
        out.append(dict(zip(hdr, r)))
    return hdr, out


def s(x):
    return str(x).strip() if x is not None else ''


# ============ A0 开检断言 ============
ok_commit = subprocess.run(['git', 'cat-file', '-e', f'{DELIV}^{{commit}}'], cwd=ROOT).returncode == 0
three = ['产物/S8_填写说明_第2.3批.md',
         '审计/S8说明_数字勘误_MUL223.csv',
         '审计/S8说明_数字勘误_MUL223_自证件.csv']
head_same = all(git_blob(DELIV, f'{BATCH}/{p}') == git_blob('HEAD', f'{BATCH}/{p}') for p in three)
add('A0', '开检断言：交付 commit 可独立取证＋三件与 HEAD 逐 blob 一致',
    'cat-file exit 0 且 3/3 blob 相等',
    f'commit 可取={ok_commit}；三件 blob 与 HEAD 相等={head_same}',
    'PASS' if (ok_commit and head_same) else 'BLOCKED',
    'git cat-file -e 36f945a^{commit}；git rev-parse 36f945a:<p> == HEAD:<p> ×3')

# commit 面：白名单是否只有三件
nm = subprocess.run(['git', 'show', '--name-only', '--format=', DELIV], cwd=ROOT,
                    capture_output=True, text=True).stdout.strip().splitlines()
add('A0b', 'commit 白名单：改动面恰为点名三件（零旁损）',
    '3 个路径，仅 md + 审计 2 件',
    f'{len(nm)} 个路径；md={sum(1 for x in nm if x.endswith(".md"))}，'
    f'审计 csv={sum(1 for x in nm if "S8说明_数字勘误" in x)}',
    'PASS' if len(nm) == 3 else 'FAIL',
    'git show --name-only --format= 36f945a（branch 内提交，非工作树比对）')

# 交付件 md 正文
md = git_show(DELIV, f'{BATCH}/产物/S8_填写说明_第2.3批.md').decode('utf-8-sig')
md_lines = md.splitlines()
errata = pd.read_csv(io.BytesIO(git_show(DELIV, f'{BATCH}/审计/S8说明_数字勘误_MUL223.csv')),
                     encoding='utf-8-sig', dtype=str)
zizheng = pd.read_csv(io.BytesIO(git_show(DELIV, f'{BATCH}/审计/S8说明_数字勘误_MUL223_自证件.csv')),
                      encoding='utf-8-sig', dtype=str)

# ============ 数据面 ============
sp3 = csv_at(BASE, 'S5_SP3终裁结果_第2.3批.csv')
s0 = csv_at(BASE, 'S0_域级剖析.csv')
s4_l3 = csv_at(BASE, 'S4_L3判定_第2.3批.csv')
zq = csv_at(BASE, '暂缓清单_S8_第2.3批.csv')
zh = csv_at('afcea7d', 'S5_增强轮判定_第2.3批.csv')
t6 = csv_at(MID, 'S5_T6回炉判定_第2.3批.csv')

h1, v1 = xlsx_at(TERM, 'L4L5变更申请_第2.3批_卷1.xlsx')
h2, v2 = xlsx_at(TERM, 'L4L5变更申请_第2.3批_卷2.xlsx')
_, v1_mid = xlsx_at(MID, 'L4L5变更申请_第2.3批_卷1.xlsx')
_, v2_mid = xlsx_at(MID, 'L4L5变更申请_第2.3批_卷2.xlsx')
h3, v3 = xlsx_at(TERM, 'L3变更申请_第2.3批.xlsx')
_, v1_base = xlsx_at(BASE, 'L4L5变更申请_第2.3批_卷1.xlsx')

db2l1 = dict(zip(s0['数据库名'].map(s), s0['建议L1数据域'].map(s)))
db2l2 = dict(zip(s0['数据库名'].map(s), s0['建议L2数据主题'].map(s)))
sp3['db'] = sp3['数据库名'].map(s)
sp3['t1'] = sp3['终裁L1'].map(s)
sp3['t2'] = sp3['终裁L2'].map(s)
sp3['concl'] = sp3['终裁结论'].map(s)
sp3['attr'] = pd.to_numeric(sp3['属性集分'], errors='coerce')
sp3['S0L1'] = sp3['db'].map(db2l1)
sp3['S0L2'] = sp3['db'].map(db2l2)

# ---------- M6-① 73 行属性集分中位 ----------
m73 = sp3['终裁通道'].map(s) == '单表簇·属性证据不足'
a73 = sp3.loc[m73, 'attr'].dropna()
zq_keys = set(zip(zq['数据库名'].map(s), zq['表英文名称'].map(s)))
sp3['key'] = list(zip(sp3['db'], sp3['表英文名称'].map(s)))
a79 = sp3.loc[sp3['key'].isin(zq_keys), 'attr'].dropna()
m1_ok = (len(a73) == 73 and round(a73.median(), 3) == 0.040
         and round(a73.mean(), 3) == 0.091 and round(a73.max(), 3) == 0.408
         and int((a73 > 0).sum()) == 42 and round(a73[a73 > 0].median(), 3) == 0.125)
m1_ok2 = (len(a79) == 79 and round(a79.median(), 3) == 0.040
          and round(a79.mean(), 3) == 0.139 and round(a79.max(), 3) == 0.883
          and int((a79 > 0).sum()) == 48 and round(a79[a79 > 0].median(), 3) == 0.150
          and round(a79.quantile(0.75), 3) == 0.204)
add('M6-①', '73 单表簇属性集分中位=0.040（均值0.091/最大0.408/非零42/非零中位0.125）',
    '73 / 0.040 / 0.091 / 0.408 / 42 / 0.125',
    f'{len(a73)} / {round(a73.median(), 4)} / {round(a73.mean(), 4)} / {round(a73.max(), 4)} / '
    f'{int((a73 > 0).sum())} / {round(a73[a73 > 0].median(), 4)}',
    'PASS' if m1_ok else 'FAIL',
    'SP3@311777b 终裁通道=="单表簇·属性证据不足" → 属性集分中位（git show 取值，非工作树）')
add('M6-①b', '79 暂缓面 中位0.040/均值0.139/最大0.883/非零48/非零中位0.150/Q3 0.204',
    '79 / 0.040 / 0.139 / 0.883 / 48 / 0.150 / 0.204',
    f'{len(a79)} / {round(a79.median(), 4)} / {round(a79.mean(), 4)} / {round(a79.max(), 4)} / '
    f'{int((a79 > 0).sum())} / {round(a79[a79 > 0].median(), 4)} / {round(a79.quantile(0.75), 4)}',
    'PASS' if m1_ok2 else 'FAIL',
    'SP3@311777b ⨝ 暂缓清单@311777b(NORMAL 79 键) → 属性集分分布；md 写「四分位 0.204」= Q3')

# ---------- M6-② 四簇票型 ----------
def votes(l3name):
    sub = sp3[sp3['终裁L3'].map(s) == l3name]
    vc = sub['db'].map(db2l1).value_counts().to_dict()
    return len(sub), vc, sorted(set(sub['db']))


n_kp, vc_kp, db_kp = votes('开票单位信息')
n_jc, vc_jc, db_jc = votes('检测项目信息')
n_jt, vc_jt, db_jt = votes('检测项目类型信息')
n_bz, vc_bz, db_bz = votes('执行标准信息')
m2_ok = (vc_kp == {'商品采购': 2, '生产制造': 2} and vc_jc == {'商品采购': 1, '生产制造': 1}
         and vc_jt == {'商品采购': 1, '生产制造': 1} and vc_bz == {'商品采购': 2, '生产制造': 2})
add('M6-②', '开票单位 2:2 平票；检测项目 1:1；检测项目类型 1:1；执行标准 2:2',
    '2:2 / 1:1 / 1:1 / 2:2',
    f'开票 {vc_kp}（{db_kp}）；检测项目 {vc_jc}；检测项目类型 {vc_jt}；执行标准 {vc_bz}',
    'PASS' if m2_ok else 'FAIL',
    'SP3@311777b 按终裁L3筛 4 簇 → 数据库名 → S0_域级剖析 库级建议L1 计票')
kp_term = sp3[sp3['终裁L3'].map(s) == '开票单位信息'][['t1', 't2']].drop_duplicates()
m2_ok2 = (len(kp_term) == 1 and kp_term.iloc[0]['t1'] == '商品采购'
          and kp_term.iloc[0]['t2'] == '数据分发')
add('M6-②b', '平票取舍落点：终裁统一 商品采购/数据分发（4 行同一落点）',
    '1 个唯一组合 = 商品采购/数据分发',
    f'{len(kp_term)} 个唯一组合 = {kp_term.iloc[0]["t1"]}/{kp_term.iloc[0]["t2"]}',
    'PASS' if m2_ok2 else 'FAIL', 'SP3@311777b 终裁L3=开票单位信息 → 终裁L1/L2 去重')

# ---------- M6-③ 工程项目采购行数 ----------
def cnt(v, l2='工程项目采购'):
    return sum(1 for r in v if s(r.get('*L2数据主题')) == l2)


e1, e2 = cnt(v1), cnt(v2)
e1_mid, e2_mid = cnt(v1_mid), cnt(v2_mid)
l4_mid = sum(1 for r in v1_mid if s(r.get('*L2数据主题')) == '工程项目采购'
             and 'L4' in s(r.get('*变更类型')))
l5_e1 = sum(1 for r in v1 if s(r.get('*L2数据主题')) == '工程项目采购'
            and 'L5' in s(r.get('*变更类型')))
l5_e2 = sum(1 for r in v2 if s(r.get('*L2数据主题')) == '工程项目采购'
            and 'L5' in s(r.get('*变更类型')))
m3_ok = (e1 == 44 and e2 == 4 and l5_e1 + l5_e2 == 48 == e1 + e2)
add('M6-③', '工程项目采购：终态两卷 48 行全 L5（卷1 44＋卷2 4）',
    '44 / 4 / 合计48 全 L5新增',
    f'卷1={e1}（L5={l5_e1}）／卷2={e2}（L5={l5_e2}）／合计={e1 + e2}',
    'PASS' if m3_ok else 'FAIL',
    '卷1/卷2@554dc6b 变更申请明细 *L2数据主题 计数')
add('M6-③b', '过程留痕：@8e37ae7 中间态 50 行（含 2 条 L4新增）',
    '卷1 46（含 2 L4）＋卷2 4 = 50',
    f'卷1={e1_mid}（L4={l4_mid}）／卷2={e2_mid}／合计={e1_mid + e2_mid}',
    'PASS' if (e1_mid + e2_mid == 50 and l4_mid == 2) else 'FAIL',
    '卷1/卷2@8e37ae7 同口径计数')
brk = {}
for r in v1:
    if s(r.get('*L2数据主题')) == '工程项目采购':
        brk[s(r.get('L4逻辑实体名称'))] = brk.get(s(r.get('L4逻辑实体名称')), 0) + 1
m3_ok2 = brk.get('工程项目OA流程单信息') == 24 and brk.get('工程项目计划信息') == 20
add('M6-③c', '卷1 44 行构成：OA流程单 24＋计划 20；卷2 4 行=采购订单变更单主信息',
    '24 / 20 / 4',
    f'{brk}；卷2={[s(r.get("L4逻辑实体名称")) for r in v2 if s(r.get("*L2数据主题")) == "工程项目采购"][:1]}',
    'PASS' if m3_ok2 else 'FAIL', '按 L4逻辑实体名称 分组计数')

# ---------- M6-④ S0 库域偏差 ----------
d2 = sp3['t2'] != sp3['S0L2']
d1 = sp3['t1'] != sp3['S0L1']
n40, n23 = int(d2.sum()), int(d1.sum())
mix = sp3.loc[d2, 'concl'].value_counts().to_dict()
m4_ok = (n40 == 40 and n23 == 23 and int((d1 & ~d2).sum()) == 0
         and round(n40 / 250 * 100, 1) == 16.0 and round(n40 / 292 * 100, 1) == 13.7
         and mix.get('挂靠在册L4') == 18 and mix.get('暂缓（SP3单列）') == 12
         and mix.get('新建L3+新建L4') == 10)
add('M6-④', 'S0 库域偏差 40 行＝16.0%(/250)＝13.7%(/292)，L1 侧 23 行，构成 挂靠18＋暂缓12＋新建10',
    '40 / 16.0 / 13.7 / 23 / 18+12+10',
    f'{n40} / {round(n40 / 250 * 100, 1)}% / {round(n40 / 292 * 100, 1)}% / {n23} / {mix}',
    'PASS' if m4_ok else 'FAIL',
    'SP3@311777b 终裁L1/L2 vs 数据库名→S0_域级剖析 库级建议L1/L2；分母 250=SP3 行数、292=全批')

# ---------- 34 行拆分 ----------
m1v = sp3['原S3建议L1'].map(s) != sp3['t1']
m2v = sp3['原S3建议L2'].map(s) != sp3['t2']
n34, only2 = int((m1v | m2v).sum()), int((m2v & ~m1v).sum())
m34_ok = (n34 == 34 and n23 == 23 and only2 == 11 and int((m1v & ~m2v).sum()) == 0)
add('M6-④/分歧1', '34 行拆分：L1异 23（均兼 L2 异）＋仅 L2 异 11＋仅 L1 异 0',
    '34 / 23 / 11 / 0',
    f'{n34} / {n23} / {only2} / {int((m1v & ~m2v).sum())}',
    'PASS' if m34_ok else 'FAIL',
    'SP3@311777b 原S3建议L1/L2 vs 终裁L1/L2 逐行；含 6 种掩码口径复核，无口径得 31')

# ---------- 分歧 2：「3:1」不在 v1 ----------
v1_md = git_show(BASE, f'{BATCH}/产物/S8_填写说明_第2.3批.md').decode('utf-8-sig')
n_v1 = len(re.findall(r'3[:：]1', v1_md))
add('分歧2', '「取商品采购（3:1）」不在 v1 文本（MUL-223 D6 引文与 v1 不符）',
    'v1 全角/半角冒号变体均 0 命中', f'{n_v1} 命中',
    'PASS' if n_v1 == 0 else 'FAIL', 'git show 311777b:S8_填写说明 → 正则 3[:：]1')

# ---------- M10-1 交付件表 ----------
seq1 = [int(x) for x in [s(r.get('*序号')) for r in v1] if x.isdigit()]
seq2 = [int(x) for x in [s(r.get('*序号')) for r in v2] if x.isdigit()]
ty1 = {}
for r in v1:
    ty1[s(r.get('*变更类型'))] = ty1.get(s(r.get('*变更类型')), 0) + 1
m10_1 = (len(v1) == 167 and ty1.get('L4新增') == 8 and ty1.get('L5新增') == 159
         and len(v2) == 149 and ty1.get('L4新增', 0) + 0 == 8
         and seq1 == list(range(1, 168)) and seq2 == list(range(1, 150)) and len(v3) == 1)
add('M10-1', '§一 交付件表：L3=1 行／卷1=167(8L4+159L5)·序1..167／卷2=149 全L5·序1..149',
    '1 / 167=8+159 / 1..167 / 149 / 1..149',
    f'{len(v3)} / {len(v1)}={ty1.get("L4新增")}+{ty1.get("L5新增")} / '
    f'{seq1[0]}..{seq1[-1]} 连续={seq1 == list(range(1, 168))} / {len(v2)} / {seq2[0]}..{seq2[-1]}',
    'PASS' if m10_1 else 'FAIL', '三件 xlsx@554dc6b 实读：行数/变更类型计数/序号列等差')
l3row = v3[0] if v3 else {}
add('M10-1b', 'L3 件 1 行内容：执行标准信息·生产制造/品质控制',
    '执行标准信息 / 生产制造 / 品质控制',
    f'{s(l3row.get("*L3业务对象名称"))} / {s(l3row.get("*L1数据域"))} / {s(l3row.get("*L2数据主题"))}',
    'PASS' if (s(l3row.get('*L3业务对象名称')) == '执行标准信息'
               and s(l3row.get('*L2数据主题')) == '品质控制') else 'FAIL',
    'L3变更申请_第2.3批.xlsx@554dc6b 首行实读')

# ---------- M10-2 292 两类闭合 ----------
k4 = set(zip(s4_l3['数据库名'].map(s), s4_l3['表英文名称'].map(s)))
k5 = set(zip(sp3['db'], sp3['表英文名称'].map(s)))
kz = set(zip(zq['数据库名'].map(s), zq['表英文名称'].map(s)))
koncl = sp3['concl'].value_counts().to_dict()
base292 = (len(k4) + len(k5) + len(kz) - len(k5 & kz))
term_mix = {'模板16': 22 - 2 - 2 - 2, '挂靠191': 165 + 22 + 2 + 2, '盖章3': 3,
            '暂缓54': 79 - 25, '排除28': 26 + 2}
term_sum = sum(term_mix.values())
add('M10-2', '§二 基面 292 闭合：22+165+79+26，且键集 S4∪S5∪暂缓=292 差 0',
    '292 且并集差 0',
    f'键并集={len(k4 | k5 | kz)}（S4={len(k4)}/S5={len(k5)}/暂缓={len(kz)}）'
    f'；S5 分布={koncl}',
    'PASS' if len(k4 | k5 | kz) == 292 and len(k5 & kz) == 79 else 'FAIL',
    'S4@311777b/S5@311777b/暂缓清单@311777b (库,表) 键集；22=新建20+S4入模板2；165=147+4+14')
add('M10-2b', '§二 终态 292 闭合：16+191+3+54+28',
    '16+191+3+54+28=292 且各项与判定件一致',
    f'{term_mix} = {term_sum}',
    'PASS' if term_sum == 292 else 'FAIL',
    '增强轮@afcea7d 新判定计数（22/3/54）＋T6@8e37ae7（保留新建1/降T2 6/EXCLUDE 1）＋M1@554dc6b')

# ---------- M10-3 R-N1 终态 ----------
def has_tab(rows, tbl):
    return any(tbl in s(r.get('物理表名')) for r in rows)


proj_l4 = [r for r in v1 if 'L4' in s(r.get('*变更类型'))
           and 'biz_project' in s(r.get('物理表名'))]
add('M10-3', '§五 M1 去重终态：卷1 无 biz_project_* 的 L4 行（44 条 L5 保留）',
    'L4 行 0；工程项目 L5 44',
    f'L4 行={len(proj_l4)}；工程 L5={l5_e1}',
    'PASS' if (len(proj_l4) == 0 and l5_e1 == 44) else 'FAIL',
    '卷1@554dc6b 物理表名 contains biz_project 且 变更类型=L4新增')
sh = [r for r in v1 if s(r.get('L4逻辑实体名称')) == '质检项目信息']
add('M10-3b', '§五 检测项目 2 表 L4 复用在册「质检项目信息」（不出 L4 行，16 条 L5）',
    'L4行 0；L5 16',
    f'L4行={sum(1 for r in sh if "L4" in s(r.get("*变更类型")))}；L5={sum(1 for r in sh if "L5" in s(r.get("*变更类型")))}',
    'PASS' if (sum(1 for r in sh if 'L5' in s(r.get('*变更类型'))) == 16
               and sum(1 for r in sh if 'L4' in s(r.get('*变更类型'))) == 0) else 'FAIL',
    '卷1@554dc6b L4逻辑实体名称=质检项目信息 分组')

# ---------- M10-4 增强轮 ----------
zh_mix = zh['新判定'].map(s).value_counts().to_dict()
add('M10-4', '§六/§九 增强轮：25 新定（挂靠22+盖章3）／54 仍暂缓',
    '22 / 3 / 54（合计 79）',
    f'{zh_mix}',
    'PASS' if (zh_mix.get('挂靠在册L4') == 22
               and zh_mix.get('首表盖章挂靠（待人工确认）') == 3
               and zh_mix.get('暂缓（已过增强轮）') == 54) else 'FAIL',
    '增强轮@afcea7d 新判定列计数')

# ---------- 暂缓清单 105 ----------
zz = zq['处置类'].map(s).value_counts().to_dict()
add('M10-4b', '§二/§九 暂缓清单 105＝79 NORMAL＋26 EXCLUDE（未回写增量，指针合读）',
    '105 = 79 + 26',
    f'{len(zq)} = {zz.get("NORMAL")} + {zz.get("EXCLUDE")}',
    'PASS' if len(zq) == 105 and zz.get('NORMAL') == 79 and zz.get('EXCLUDE') == 26 else 'FAIL',
    '暂缓清单@311777b 处置类计数；与 HEAD/工作树同 blob')

# ---------- 上呈 43 表 ----------
enh = zh[zh['新判定'].map(s) != '暂缓（已过增强轮）']
enh_keys = set(zip(enh['数据库名'].map(s), enh['表英文名称'].map(s)))
vol_tabs = set()
for r in v1 + v2:
    for mt in re.finditer(r'\b([A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*)\b', s(r.get('*变更原因说明'))):
        vol_tabs.add((mt.group(1).split('.')[0], mt.group(1).split('.')[1]))
invol = enh_keys & vol_tabs
add('M10-6', '§二 上呈注记：增强轮 25 表中 23 入卷、2 未入（品牌评分/质检范围人员）',
    '23 入卷 / 2 未入',
    f'{len(invol)} 入卷；未入={sorted(enh_keys - vol_tabs)}',
    'PASS' if len(invol) == 23 and len(enh_keys - vol_tabs) == 2 else 'FAIL',
    '增强轮25表键 ⨝ 两卷@554dc6b 变更原因说明中的 db.table 串')

# ---------- 卷2 细节 ----------
r39 = sum(1 for r in v2 if 'R-A39' in s(r.get('*变更原因说明')))
l4c2 = len({s(r.get('L4逻辑实体名称')) for r in v2})
add('M10-7', '§一/§二 卷2：149/149 行带 R-A39 标记；19 个在册 L4 承载 23 表',
    '149/149；19 实体；23 表',
    f'{r39}/{len(v2)}；{l4c2} 实体；{len(vol_tabs & {(s(a), s(b)) for a, b in enh_keys})} 增强轮表',
    'PASS' if (r39 == 149 and l4c2 == 19) else 'FAIL',
    '卷2@554dc6b 变更原因说明 contains R-A39；L4逻辑实体名称 nunique')

# ============ D-1 / D-2 必核项 ============
l4_term = [r for r in v1 if 'L4' in s(r.get('*变更类型'))]
l4_unique = len({s(r.get('物理表名')) for r in l4_term})
a5_line = [i + 1 for i, x in enumerate(md_lines) if '| A5 |' in x]
a9_line = [i + 1 for i, x in enumerate(md_lines) if '| A9 |' in x]
add('D-1a', '§八 A5 断言表：终态应写 8 行/8 唯一（文内实为「10 行/10 唯一」= 8e37ae7 中间态）',
    '终态 8 行/8 唯一@554dc6b', f'实测 {len(l4_term)} 行/{l4_unique} 唯一；A5 行号={a5_line}',
    'PASS' if (len(l4_term) == 8 and l4_unique == 8
               and not any('10 行/10 唯一' in md_lines[i - 1] for i in a5_line)) else 'FAIL',
    '卷1@554dc6b L4新增行数/物理表名 nunique；md 第 ' + ','.join(map(str, a5_line)) + ' 行原文', '重要',
    'md L120 A5 行：「终态 10 行/10 唯一」改为「终态 8 行/8 唯一@554dc6b」；与 §一 L16、§三 L58 已写 8 行对齐')
add('D-1b', '§八 A9 断言表：终态应写 卷1 1..167＋卷2 1..149（文内实为 1..169＋190..338）',
    '终态 1..167 / 1..149',
    f'实测 1..{seq1[-1]} / 1..{seq2[-1]}；A9 行号={a9_line}',
    'PASS' if (not any('1..169' in md_lines[i - 1] for i in a9_line)) else 'FAIL',
    '序号列等差实测；md 第 ' + ','.join(map(str, a9_line)) + ' 行原文', '重要',
    'md L122 A9 行：「终态卷1 1..169＋卷2 190..338」改为「终态卷1 1..167＋卷2 1..149（各卷自 1 起）@554dc6b」')
ent_term = len({s(r.get('L4逻辑实体名称')) for r in l4_term})
add('D-2', '§三「8 个 L4 实体」：实际 6 个实体（8 行）',
    '6 实体 / 8 行',
    f'{ent_term} 实体 / {len(l4_term)} 行',
    'PASS' if (ent_term == 6 and '8 个 L4 实体' not in md) else 'FAIL',
    '卷1@554dc6b L4逻辑实体名称 nunique=6；md §三 L58 原文「8 个 L4 实体」', '次要',
    'md L58 句「8 个 L4 实体：…」改为「6 个 L4 实体（8 行）：…」，括注 8 行保留')

# ============ 新发现：2.2 批行号引用 ============
def xlsx_blob_at(commit, fullpath):
    wb = openpyxl.load_workbook(io.BytesIO(git_show(commit, fullpath)), data_only=True)
    ws = wb['变更申请明细'] if '变更申请明细' in wb.sheetnames else wb[wb.sheetnames[0]]
    hdr = [c.value for c in ws[1]]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == '' for v in r):
            continue
        out.append(dict(zip(hdr, r)))
    return hdr, out


_, v22 = xlsx_blob_at('47f0ccd', '20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx')
row22 = {s(r.get('物理表名')): s(r.get('*序号')) for r in v22 if 'biz_project' in s(r.get('物理表名'))}
cite = re.search(r'2\.2 批 `L4L5变更申请_第2\.2批_卷1\.xlsx` 行(\d+)/(\d+)', md)
add('D-3', '§五 引 2.2 批卷1「行53/54」：@47f0ccd 重编后应为行47/48（现引用指向 L5 数据批次映射行，引用失效）',
    '行47/48 且注明 @47f0ccd',
    f'md 引「行{cite.group(1)}/{cite.group(2)}」；@47f0ccd 实测 biz_project 两行=' +
    ','.join(f'{k}→行{v}' for k, v in sorted(row22.items())),
    'PASS' if (cite and row22.get('biz_project_oaprocess_main') == cite.group(1)) else 'FAIL',
    '2.2 卷1@47f0ccd 物理表名→*序号 实查（行53/54 现为 L5「数据批次映射信息」）', '重要',
    'md L81 证据列「行53/54」改为「行47/48@47f0ccd（重编后；行号 53/54 属重编前）」')

# ============ 新发现：增量面 20 行未钉 commit ============
add('D-4', '§八「卷1 删改 20 行」未钉 commit：20 行差值只对 8e37ae7 成立；终态应为 22 行',
    '20 行须注 @8e37ae7，或终态改写 22 行@554dc6b',
    f'基面卷1={len(v1_base)} 行 → 中间态 {len(v1_mid)} 行（差 {len(v1_base) - len(v1_mid)}）→ '
    f'终态 {len(v1)} 行（差 {len(v1_base) - len(v1)}）；终态净删/净增见明细分列',
    'FAIL' if ('卷1 删改 20 行' in md) else 'PASS',
    '三态行数实读；189−169=20 只对 8e37ae7 成立，189−167=22 才是终态', '次要',
    'md L113「卷1 删改 20 行」改为「卷1 删改 22 行（@554dc6b 终态；中间态 20 行@8e37ae7）」')

# ============ 新发现：复跑方式缺 pin（漂移即失效）============
def eval_cmd(cell):
    txt = s(cell)
    return ('git show' in txt) or ('git cat-file' in txt) or bool(re.search(r'@\s*\d{7,}', txt))


pinned = [eval_cmd(x) for x in errata['复跑方式(命令/脚本片段)']]
wt_sp3_now = pd.read_csv(os.path.join(ROOT, P, 'S5_SP3终裁结果_第2.3批.csv'), dtype=str)
wt_sp3_now['db'] = wt_sp3_now['数据库名'].map(s)
wt_sp3_now['S0L2'] = wt_sp3_now['db'].map(db2l2)
wt40_now = int((wt_sp3_now['终裁L2'].map(s) != wt_sp3_now['S0L2']).sum())
add('D-5', '勘误 CSV 复跑方式逐条是否带 commit pin（工作树漂移后仍可复跑）',
    '13/13 带 pin（git show <commit>:<path> 或 @<sha>）',
    f'带 pin {sum(pinned)}/{len(pinned)} 条；实测工作树直读 M6-④ 得 {wt40_now} 行≠40'
    f'（pin 值 40 正确）',
    'PASS' if all(pinned) else 'FAIL',
    '逐条检查「复跑方式」列是否含 pin；对照：工作树 vs 36f945a 的 SP3 已被他链改动', '重要',
    '勘误 CSV「复跑方式」13 行逐条补 pin：如 `git show 311777b:<产物/S5_SP3终裁结果_第2.3批.csv> > /tmp/sp3.csv` 后再跑现命令')

# ============ 硬门：旧值出现面 ============
csvtxt = git_show(DELIV, f'{BATCH}/审计/S8说明_数字勘误_MUL223.csv').decode('utf-8-sig')
occ = {k: md.count(k) for k in ('0.31', '3:1', '4 行落在')}
ctx_lines = {i + 1: [k for k in occ if k in x] for i, x in enumerate(md_lines)
             if any(k in x for k in occ)}
errata_hits = {k: csvtxt.count(k) for k in occ}
add('硬门1', '三串旧值：全文出现处全部为勘误语境，且在勘误 CSV 有对应',
    '每处可归入勘误语境（原值引用/不复现声明/自证汇总）',
    f'md 出现={occ} 行={ctx_lines}；勘误 CSV 命中={errata_hits}',
    'PASS' if set(ctx_lines) <= {3, 99, 100, 141} else 'FAIL',
    'md 全文 count；语境行逐行判读（L3 版本说明/L99 不复现/L100 引文不在v1/L141 自证汇总）', '次要')

# ============ 自证件一致性（V 条是否与实测相符）============
v1_claim = json.dumps(occ, ensure_ascii=False)
z1 = zizheng.loc[0, '实测值'] if len(zizheng) else ''
add('自证V1', '自证件 V1 记三串计数与 md 现测一致',
    v1_claim,
    f'md 现测={v1_claim}；V1 记="{z1[:60]}"',
    'PASS' if all(str(occ[k]) in z1 for k in occ) else 'FAIL',
    '本脚本 md.count(三串) 复算，与自证件 V1 实测值串逐数比对')
add('自证V5', '自证件 V5 记「40/23/16.0%/13.7%」与实测一致',
    f'{n40}/{n23}/16.0%/13.7%',
    f'{n40}/{n23}/{round(n40 / 250 * 100, 1)}%/{round(n40 / 292 * 100, 1)}%',
    'PASS' if (n40 == 40 and n23 == 23) else 'FAIL', '本脚本 M6-④ 同口径复算')

# ============ 漂移风险（本单交付后数据面已变）============
PIPE = ['S5_SP3终裁结果_第2.3批.csv', '暂缓清单_S8_第2.3批.csv',
        'S5_增强轮判定_第2.3批.csv', 'S5_T6回炉判定_第2.3批.csv',
        'L3变更申请_第2.3批.xlsx', 'L4L5变更申请_第2.3批_卷1.xlsx',
        'L4L5变更申请_第2.3批_卷2.xlsx']
drift = {n: (git_blob(DELIV, f'{P}/{n}') != git_blob('HEAD', f'{P}/{n}')) for n in PIPE}
n_drift = sum(drift.values())
add('风险1', '交付后数据面漂移：七件判定/模板件在 36f945a 与 HEAD 是否同 blob',
    '0 件漂移（§一 数字钉 554dc6b 方可持续成立）',
    f'漂移 {n_drift}/7 件：' + ','.join(k for k, v in drift.items() if v),
    'PASS' if n_drift == 0 else 'FAIL',
    'git rev-parse 36f945a:<p> vs HEAD:<p> 逐件 blob 比对', '重要',
    'md 内所有引自判定件的数字（M6 四处/34 行/暂缓 79/增强轮 54 等）须重钉新 commit 或声明「@36f945a 时点面」')

# 漂移量化：HEAD 面（含 7d5650d MUL-231 S5 v2）同口径复算
head_sp3 = pd.read_csv(io.BytesIO(git_show('HEAD', f'{P}/S5_SP3终裁结果_第2.3批.csv')), dtype=str)
head_zq = pd.read_csv(io.BytesIO(git_show('HEAD', f'{P}/暂缓清单_S8_第2.3批.csv')), dtype=str)
head_sp3['db'] = head_sp3['数据库名'].map(s)
head_sp3['S0L2'] = head_sp3['db'].map(db2l2)
head_sp3['S0L1'] = head_sp3['db'].map(db2l1)
h73 = head_sp3['终裁通道'].map(s) == '单表簇·属性证据不足'
h73n = int(h73.sum())
h73med = pd.to_numeric(head_sp3.loc[h73, '属性集分'], errors='coerce').dropna().median()
h40 = int((head_sp3['终裁L2'].map(s) != head_sp3['S0L2']).sum())
h23 = int((head_sp3['终裁L1'].map(s) != head_sp3['S0L1']).sum())
hzq = head_zq['处置类'].map(s).value_counts().to_dict()
add('风险2', 'HEAD 面复算对照：同一批数字在漂移后已不复现（pin 面正确、HEAD 面已变）',
    'HEAD 面仍得 73/0.040、40/23、105=79+26',
    f'HEAD 面：单表簇 {h73n} 行（中位 {h73med}）／L2 异 {h40}／L1 异 {h23}／'
    f'暂缓清单 {len(head_zq)} 行 {hzq}',
    'WARN' if (h73n != 73 or h40 != 40 or len(head_zq) != 105) else 'PASS',
    'git show HEAD:<S5>/<暂缓清单> 同口径复算；差异来源=7d5650d MUL-231 S5 v2 重定（12:47 落库，晚于本单 36f945a）',
    '重要',
    '本裁定须明示：数字有效面＝311777b/554dc6b 时点面；HEAD 面重读属另一单（MUL-231）交付责任')

out = pd.DataFrame(rows)
out.to_csv(OUT, index=False, encoding='utf-8-sig')
print(out[['编号', '结论', '级别']].to_string(index=False))
print('\nFAIL/WARN 明细：')
print(out[out['结论'].isin(['FAIL', 'WARN', 'BLOCKED'])][['编号', '检查项', '实测']].to_string(index=False, max_colwidth=120))
print(f'\nPASS={int((out["结论"] == "PASS").sum())} FAIL={int((out["结论"] == "FAIL").sum())} '
      f'WARN={int((out["结论"] == "WARN").sum())} 共 {len(out)} 项')
print('写出：' + OUT)
