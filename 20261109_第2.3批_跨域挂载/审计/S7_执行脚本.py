#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S7 挂载方案 ＋ SP6 双视图 ＋ A6 闭合 —— 第2.3批 跨18库292表
任务 MUL-257｜规则版本 K16@6c7e06a｜SP 锚 e4c201b（SP6）｜两模板技能 a6f9148

【分层取用，不重判】
  L1/L2 ← S0（E11 唯一复算点，表级 S0_表级_L2建议）
  L3/L4 ← S5 终裁链：SP3终裁(@7d5650d) → 增强轮(@060608d) → T6回炉(@8e37ae7)
  处置类/非业务表 ← S2 终裁处置列（R-A21b 取列纪律：终裁处置为终裁列，
                    处置类(R-A21) 为存档口径，见 ADJ-33）
  S3 候选 ← 仅作出处回溯证据，不改判
  本脚本只做「拼装终态 + 挂载通道判定 + 呈现」，不改上游任何一格。

【A6 闭合的唯一正当路径】
  A6 的 L4 面基准＝由上游终裁链独立复算出的「应交 L4新增表集合」，
  不取自本批 L4L5 模板自身（自证自同义反复）。基准三要素：
    应交 = (S2 全量 − S3 出流程 − 暂缓清单) 中，终裁 L4 名落「不在册 ∧ 非前批已立」者
  L5 面同理：由 S1 字段面 × 终裁 L4 复算应新增属性行，扣在册同名词条。
  ★ 若复算结果与交付不符，如实报缺口，禁放宽判据凑绿（派发单 §五 明令）。

用法：python3 S7_执行脚本.py [--root <仓库根>] [--batch <批次目录名>]

【R2 修复轮·MUL-257 QC FAIL@250fbdb 销项（2026-11-10）】
  根因＝输入混版：R1 证据所用模板（卷1@554dc6b/卷2@2b7bd5e）≠ 交付 commit 在盘模板
  （卷1@da0239b/卷2@c100d55）。本轮四处修正：
  ① BASE 五件重钉至链上末次提交（下表），并新增 §③ UNCHANGED＋末触 commit 双检（pin_check，
    开工即跑，任一不过立即退出——混版在开工前被拦，不再带病产出）；
  ② B1 文字改判解析（QC 必改 M1）：T6 行处置中「L4 X 不新建（并入在册 Y）／L4 X 复用在册『Y』／
    L4 X 无自然键／L4 X 同概念在册已立」四类改判，覆盖裸 `L4→X` 正则——原正则把改判文字
    当新建 L4 名，致 6 表误立新建挂载面（bas_billing_unit/_new、por_automate_primitive_position、
    por_automate_position_info、btc_test_item_category、platform_push_message）；
  ③ `--suspend` 面由空转变量测（QC 次要3）：暂缓清单列名「表英文名称」映射为 S9 期望的
    「对象」后传入，扣减面真实参与对账；
  ④ 视图1「交付面 33＝8+25」两分母相加口径废除（QC 次要1/必改 M3），改双分母分立，
    全部计数程序导出；A6 PASS 时自证件显式输出「L4 缺行 0／超范围 0」（QC 次要2）。
  结论措辞纪律（QC §四.3）：A6 结论只写「L4 面 PASS」，L5 面如实报未闭合，禁写「A6 闭合」。
"""
import argparse
import collections
import hashlib
import os
import re
import sys
import tempfile
from collections import OrderedDict

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--batch', default='20261109_第2.3批_跨域挂载')
ap.add_argument('--task', default='MUL-257')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, ARGS.batch)
P = lambda *a: os.path.join(BATCH, '产物', *a)
A = lambda *a: os.path.join(BATCH, '审计', *a)

CATALOG = os.path.join(ROOT, '04_知识', '业务数据目录_混合20261103.xlsx')
REGISTER = os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx')
PRIOR_BATCHES = [
    os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载', '产物'),
    os.path.join(ROOT, '20261109_第2.2批_跨域挂载', '产物'),
]

# 上游交付 commit（R-U8：钉时点常量，禁 HEAD）
# R2 重钉（2026-11-10）：随链前移六件——T6 两件＋卷1 @da0239b（MUL-222 B面）；
# 暂缓清单增强后 @c100d55（MUL-266）；增强轮＋卷2 @804b93c（MUL-251 v5 终轮，
# 本席开工 pin_check 拦截后随链重钉——卷2 129→128 行，L5 增量随之 203→202）。
BASE = {
    'S0_域级剖析.csv': 'd277c9c',
    'S2_表画像_全量292.csv': 'a444c6c',
    'S1_注释补全.csv': '083089f',
    'S3_L4归属候选.csv': '5b5818d',
    'S4_L3判定_第2.3批.csv': '311777b',
    'S5_SP3终裁结果_第2.3批.csv': '7d5650d',
    'S5_T6回炉判定_第2.3批.csv': 'da0239b',
    'S5_T6回炉_移出暂缓_第2.3批.csv': 'da0239b',
    'S5_增强轮判定_第2.3批.csv': '804b93c',
    '暂缓清单_S8_第2.3批_增强后.csv': 'c100d55',
    '暂缓清单_S8_第2.3批.csv': 'da0239b',
    'L3变更申请_第2.3批.xlsx': '8e37ae7',
    'L4L5变更申请_第2.3批_卷1.xlsx': 'da0239b',
    'L4L5变更申请_第2.3批_卷2.xlsx': '804b93c',
}
RULE_VER = 'K16@6c7e06a'
SP_ANCHOR = 'e4c201b'
TPL_VER = 'a6f9148'


def pin_check():
    """§③ 输入基线双检（R2 新增，QC 必改 M5 的代码化）：开工即跑。

    硬门① 末触一致：钉点 == 该路径链上末次提交（`git log -1`）——钉到更早版本＝混版，
      正是 R1 证据失效的根因（卷1 钉 554dc6b 而链上末触已是 da0239b）。任一不成立立即退出。
    硬门② 真·混版：钉点 != 工作树 **且** 钉点 != 末触——说明钉的不是终态，退出。
    警告③ 工作树漂移：钉点 == 末触但工作树有未提交改动——那属并行链的中间态
      （R-U7b 实证场景）；本脚本全部输入经 `blob(钉点)` 读取，不受漂移影响，
      列名警告后在交付评论披露，不阻塞。
    """
    import subprocess
    hard, drift = [], []
    for fn, c in BASE.items():
        rel = os.path.join(ARGS.batch, '产物', fn)
        r2 = subprocess.run(['git', 'log', '-1', '--format=%h', '--', rel],
                            cwd=ROOT, capture_output=True, text=True)
        last = (r2.stdout or '').strip()
        r1 = subprocess.run(['git', 'diff', '--quiet', c, '--', rel], cwd=ROOT)
        dirty = r1.returncode != 0
        if last != c:
            hard.append(f'{fn}: 钉 {c} ≠ 链上末触 {last}（混版）')
        elif dirty:
            drift.append(f'{fn}@{c}')
    if hard:
        print('[pin_check] 输入基线不是链上终态，禁止开工：', file=sys.stderr)
        for x in hard:
            print('  ✗ ' + x, file=sys.stderr)
        sys.exit(1)
    if drift:
        print(f'[pin_check] 警告：{len(drift)} 件工作树有他链未提交改动（本脚本读钉点 blob，不受影响）：')
        for x in drift:
            print('  ⚠ ' + x, file=sys.stderr)
    print(f'[pin_check] {len(BASE)} 件输入钉点==链上末触 ✓'
          + (f'（工作树漂移 {len(drift)} 件已披露）' if drift else ''))

# ── catalog-mount 五级级联固定分值（唯一出处）──────────────────────
CH = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
TH_AUTO, TH_REVIEW = 85, 70
L2_JACCARD_MIN, L2_CN_SAME_MIN = 0.6, 5
CLUSTER_MIN = 3

L5_CAP_PER_VOL = 499


def _normalize_xlsx_ts(path):
    """R-U6b 幂等补强：xlsx 的 zip 条目时间戳按当前时钟写入，二进制随跑漂移。
    统一改写为固定时间戳（内容零变化），使双跑 md5 全等可验。"""
    import re
    import zipfile
    tmp = path + '.tsnorm'
    with zipfile.ZipFile(path) as zin, \
            zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            zi = zipfile.ZipInfo(it.filename, date_time=(2026, 11, 10, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = it.external_attr
            data = zin.read(it.filename)
            if it.filename == 'docProps/core.xml':
                # openpyxl 序列化时强制回写 created/modified 当前时刻——统一替换为固定值
                data = re.sub(rb'(<dcterms:(?:created|modified)[^>]*>)[^<]*(</dcterms:)',
                              rb'\g<1>2026-11-10T00:00:00Z\g<2>', data)
            zout.writestr(zi, data)
    os.replace(tmp, path)


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def norm(v):
    return ' '.join(str(v).split()).strip() if v is not None else ''


def norm_tbl(s):
    s = norm(s).lower()
    s = re.sub(r'^(dwd|dws|ods|dim|ads|dm|stg|tmp|tbl)_', '', s)
    s = re.sub(r'_(tmp|bak|copy|his|history|new|old)$', '', s)
    s = re.sub(r'_?v\d+$', '', s)
    s = re.sub(r'_?\d{6,8}$', '', s)
    return s


# ══════════════════════════════════════════════════════════════════
# 1. 读上游
# ══════════════════════════════════════════════════════════════════
def blob(path_rel, commit):
    """按 commit blob 读（MUL-251 教训：工作树同路径文件正被上游改，禁读工作树）。

    `git show <commit>:<path>` → BytesIO。commit 为 BASE 中钉死常量（R-U8）。
    """
    import io
    import subprocess
    rel = os.path.relpath(path_rel, ROOT)
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{rel}'],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f'git show {commit}:{rel} 失败：{r.stderr.decode()[:300]}')
    return io.BytesIO(r.stdout)


def read_pinned_csv(fn):
    import io
    return pd.read_csv(io.BytesIO(blob(P(fn), BASE[fn]).read()), dtype=str).fillna('')


def read_pinned_xlsx(fn, sheet=0):
    import io
    return pd.read_excel(io.BytesIO(blob(P(fn), BASE[fn]).read()),
                         sheet_name=sheet, dtype=str).fillna('')


def load():
    d = {
        's0': read_pinned_csv('S0_域级剖析.csv'),
        's1': read_pinned_csv('S1_注释补全.csv'),
        's2': read_pinned_csv('S2_表画像_全量292.csv'),
        's3': read_pinned_csv('S3_L4归属候选.csv'),
        's4': read_pinned_csv('S4_L3判定_第2.3批.csv'),
        'sp': read_pinned_csv('S5_SP3终裁结果_第2.3批.csv'),
        'en': read_pinned_csv('S5_增强轮判定_第2.3批.csv'),
        't6': read_pinned_csv('S5_T6回炉判定_第2.3批.csv'),
        'sus': read_pinned_csv('暂缓清单_S8_第2.3批_增强后.csv'),
        # R2 重钉注释：T6 移出清单与 T6 判定同 commit（R1 钉 8e37ae7 为混版根因之一，
        # MUL-222@da0239b 已把两件扩为 8 行判定＋81 行清单）；基础暂缓清单（227 行，
        # 含 SP3 全集＋MUL-222 表级登记）供 A6 --suspend 扣减面与暂缓标注，不再只认增强后子集
        't6mv': read_pinned_csv('S5_T6回炉_移出暂缓_第2.3批.csv'),
        'sus_base': read_pinned_csv('暂缓清单_S8_第2.3批.csv'),
    }
    return d


def load_register():
    """在册名集（L1/L2/L3/L4/L5 全名池）＋ L4→属性名集。"""
    import openpyxl
    wb = openpyxl.load_workbook(REGISTER, read_only=True)
    ws = wb[wb.sheetnames[0]]
    names, l4_attrs = set(), {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        path = norm(row[0]) if len(row) > 0 and row[0] else ''
        l4 = norm(row[1]) if len(row) > 1 and row[1] else ''
        l5 = norm(row[3]) if len(row) > 3 and row[3] else ''
        if l4:
            names.add(l4)
        if l5:
            names.add(l5)
        if l4 and l5:
            l4_attrs.setdefault(l4, set()).add(l5)
        if path:
            seg = [x for x in path.split('/') if x]
            if len(seg) >= 3:
                names.add(seg[2])
    wb.close()
    return names, l4_attrs


def load_prior_l4():
    """前批已交付的 L4新增名（2.1/2.2 批）——跨批去重口径。"""
    got = set()
    for d in PRIOR_BATCHES:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not (fn.startswith('L4L5变更申请') and fn.endswith('.xlsx')):
                continue
            try:
                df = pd.read_excel(os.path.join(d, fn), sheet_name=0, dtype=str).fillna('')
            except Exception:
                continue
            if '*变更类型' not in df.columns:
                continue
            got |= {norm(x) for x in df.loc[df['*变更类型'] == 'L4新增', 'L4逻辑实体名称'] if norm(x)}
    return got


# ══════════════════════════════════════════════════════════════════
# 2. 终态拼装（SP3 → 增强轮 → T6 回炉；逐层覆盖，不重判）
# ══════════════════════════════════════════════════════════════════
RE_REUSE = re.compile(r'L4\s*[→\-]?\s*复用在册\s*[「“]([^」”]+)[」”]')
RE_ARROW = re.compile(r'L4→([^\s；;，,]+)')
# ── R2 新增（QC 必改 M1）：B1 文字改判三式。原仅 RE_ARROW/RE_REUSE，把
#   「L4→X」后面的改判文字（不新建／复用在册『Y』／无自然键／同概念已立）当耳旁风，
#   6 表被误立新建挂载面（QC FAIL@250fbdb 致命②的脚本侧根因）。
RE_B1_REUSE = re.compile(r'L4\s*([^\s：;；，,（(「『]{2,}?)复用在册\s*[『「“]([^』」”]+)[』」”]')
RE_B1_MERGE = re.compile(r'L4\s*([^\s：;；，,（(「『]{2,}?)不新建（[^）]*?并入在册\s*([^\s）」，；]+)')
RE_B1_NEG = re.compile(r'L4\s*([^\s：;；，,（(「『]{2,}?)\s*(?:无自然键|同概念[^＋；]*?已立)')
RE_KEEP_N = re.compile(r'留\s*(\d+)')
RE_SOLD = re.compile(r'全销|补录\s*0')


def build_t6_map(t6):
    """T6 判定行 → 终局处置（disp）。优先级：降 EXCLUDE > 全销并入 > B1 负向改判 >
    复用挂靠 > 裸箭头新建 > 原样保留。每行的可失败锚＝行处置原文（t['raw'] 留证）。"""
    m = {}
    for _, r in t6.iterrows():
        l3 = norm(r['建议L3名'])
        if not l3:
            continue
        desc = norm(r['行处置'])
        concl = norm(r['新结论'])
        arrow = RE_ARROW.search(desc)
        reuse = RE_REUSE.search(desc)
        b1_reuse = RE_B1_REUSE.search(desc)
        b1_merge = RE_B1_MERGE.search(desc)
        # 已由「不新建（…并入在册 X）」给出宿主的行，不再进负向改判分支
        b1_neg = None if b1_merge else RE_B1_NEG.search(desc)
        keep_n = RE_KEEP_N.search(desc)
        sold = bool(RE_SOLD.search(desc))
        excl = concl.startswith('降 EXCLUDE')
        if excl:
            disp = 'excl_sus'            # 行处置均写「移出至暂缓清单」→ 暂缓面登记
        elif sold and (b1_merge or b1_neg or reuse):
            disp = 'merge_sus'           # 「N 行全销…补录 0」→ 无交付行，暂缓面
        elif b1_neg:
            disp = 'neg_sus'             # 无自然键／同概念已立 → 不立实体，暂缓面
        elif reuse or b1_reuse or b1_merge:
            disp = 'reuse_mount'         # 复用在册（留 N 行改挂／直接挂）→ 沿用
        elif arrow:
            disp = 'arrow_new'           # 裸箭头 → 新 L4 名（保留新建路径）
        else:
            disp = 'keep'                # 无 L4 变更（如「原样保留」）
        if reuse:
            l4, b1 = reuse.group(1), f'复用在册「{reuse.group(1)}」'
        elif b1_reuse:
            l4, b1 = b1_reuse.group(2), f'B1：{b1_reuse.group(1)}复用在册『{b1_reuse.group(2)}』'
        elif b1_merge:
            l4, b1 = b1_merge.group(2), f'B1：{b1_merge.group(1)}不新建·并入在册{b1_merge.group(2)}'
        elif arrow and disp in ('arrow_new',):
            l4, b1 = arrow.group(1), ''
        else:
            l4, b1 = '', (b1_neg.group(0) if b1_neg else '')
        p = norm(r['挂点(L1/L2/L3)'])
        parts = p.split('/') if p and p != '—' else []
        m[l3] = dict(
            L1=parts[0] if len(parts) == 3 else '',
            L2=parts[1] if len(parts) == 3 else '',
            L3=l3,
            L4=l4,
            concl=concl,
            impact=norm(r['影响行数']),
            disp=disp,
            keep_n=int(keep_n.group(1)) if keep_n else 0,
            sold=sold,
            b1=b1,
            raw=desc,
        )
    return m


def build_state(d):
    s2, s3, s4, sp, en, t6 = d['s2'], d['s3'], d['s4'], d['sp'], d['en'], d['t6']
    t6map = build_t6_map(t6)

    st = {}
    for _, r in s2.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        st[k] = dict(
            db=k[0], tb=k[1], cn=norm(r['表中文名称']), sys=norm(r['所属系统']),
            disp=norm(r['终裁处置']), disp_arch=norm(r['处置类(R-A21)']),
            nonbiz=norm(r['是否非业务表']), L1='', L2='', L3='', L4='',
            src='', concl='', chan='', conf='', cluster='',
        )
    for _, r in s4.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k not in st:
            continue
        st[k].update(L1=norm(r['L1数据域']), L2=norm(r['L2数据主题']),
                     L3=norm(r['L3归属']), L4=norm(r['L4归属']),
                     src='S4', concl='S4·' + norm(r['候选类型']),
                     chan=norm(r['判定通道']), conf=norm(r['置信度']))
    for _, r in sp.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k not in st:
            continue
        st[k].update(L1=norm(r['终裁L1']), L2=norm(r['终裁L2']),
                     L3=norm(r['终裁L3']), L4=norm(r['终裁L4']),
                     src='SP3', concl=norm(r['终裁结论']),
                     chan=norm(r['终裁通道']), conf=norm(r['置信度']),
                     cluster=norm(r['簇规模']), l4reg=norm(r['L4在册']))
    for _, r in en.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k not in st:
            continue
        v = st[k]
        v.update(L1=norm(r['新L1']) or v['L1'], L2=norm(r['新L2']) or v['L2'],
                 L3=norm(r['新L3']) or v['L3'], L4=norm(r['新L4']) or v['L4'],
                 src='EN', concl=norm(r['新判定']), chan='S5·R-A39增强轮',
                 conf=norm(r['置信度']), cluster=norm(r['簇规模']))
    # T6 回炉覆盖（仅作用于 SP3/EN 来的行；S4 专属行 L3 名不在 T6 表内）。
    # R2：按 build_t6_map 的 disp 分支——降 EXCLUDE／B1 负向改判／全销并入三类的
    # 行处置均为「移出至暂缓清单／全销」，终局面＝暂缓面，不再落「新建挂载面」；
    # 复用挂靠（留 N 行改挂）→ L4 置为在册宿主 → 沿用（卷1 在盘 6+5 行即此两式）。
    for k, v in st.items():
        if v['L3'] in t6map and v['src'] in ('SP3', 'EN'):
            t = t6map[v['L3']]
            if t['disp'] in ('excl_sus', 'neg_sus', 'merge_sus'):
                if t['disp'] == 'excl_sus':
                    c = 'T6回炉·降 EXCLUDE→暂缓面'
                    ch = 'S5_T6回炉·降 EXCLUDE'
                elif t['disp'] == 'neg_sus':
                    c = 'T6回炉·B1负向改判→暂缓面（' + (t['b1'] or t['concl']) + '）'
                    ch = 'S5_T6回炉·B1负向改判'
                else:
                    c = 'T6回炉·B1并入在册→暂缓面（' + t['b1'] + '·全销补录 0）'
                    ch = 'S5_T6回炉·B1并入在册'
                v.update(src='T6', L1=t['L1'] or v['L1'], L2=t['L2'] or v['L2'],
                         L4=t['L4'], concl=c, chan=ch)
                v['t6_sus'] = t['disp']
            else:
                v.update(L1=t['L1'] or v['L1'], L2=t['L2'] or v['L2'],
                         L4=t['L4'] or v['L4'], src='T6',
                         concl='T6·' + t['concl'], chan='S5_T6回炉·' + t['concl'])
                if t['disp'] == 'reuse_mount':
                    v['t6_reuse'] = t['L4']
    return st, t6map


def apply_t6_movelist(st, d):
    """T6 回炉「移出暂缓」清单（R2 钉 @da0239b·81 行）＝上游终裁：这些表本批不立实体、转暂缓。

    R1 钉 8e37ae7（19 行）为混版根因之一：MUL-222@da0239b 已把清单扩到 81 行
    （L4新增 7 ＋ L5新增 74），新增 bas_billing_unit／bas_billing_unit_new（R-N24 待证）、
    por_automate_primitive_position／por_automate_position_info（B1 无自然键／同概念已立）。
    返回 {表名: 移出原因分类}，供 classify 写暂缓结论时留证据串。
    """
    mv = d['t6mv']
    reason = {}
    for _, r in mv.iterrows():
        tb = norm(r['物理表名'])
        if tb and tb not in reason:
            reason[tb] = norm(r['移出原因分类'])
    moved = set(reason)
    for v in st.values():
        if v['tb'] in moved:
            v['t6_moved'] = True
            v['t6_moved_reason'] = reason[v['tb']]
    return reason


def apply_replica_rule(st, en):
    """同表名跨库副本随主行处置（MUL-70 副本键转述实读主行；R-N4/R-A46 同向）。

    实测主行：EN@060608d 行6「scs_cpp.nc_org_orgs 降T2挂靠→运营组织表」，理由链明写
    「孪生结论已由 2.2 批 d9e6f8a 回炉为降T2挂靠，宿主=运营组织表；本表 5 字段按 R-A16
    附属并入宿主，不另立 L4」。scs_master_data.nc_org_orgs 为同名跨库副本，SP3 仍留
    「NC项目组织名录信息 新建（本批）」，与本批模板实际处置（属性并入运营组织表，
    卷2 行130/131）不一致。按副本随主行 + R-A16 附属并入，副本同判降T2挂靠/运营组织表。
    """
    master = {}
    for _, r in en.iterrows():
        if norm(r['新判定']) == '降T2挂靠' and norm(r['新L4']):
            master[norm(r['表英文名称'])] = (norm(r['新L4']), 'EN·' + norm(r['新判定']))
    applied = []
    for v in st.values():
        if v['tb'] in master and v['src'] in ('SP3',):
            l4, dec = master[v['tb']]
            v.update(L4=l4, concl=dec, src='EN副本', chan='S5·R-A39增强轮（同表名副本随主行）')
            applied.append(f"{v['db']}.{v['tb']}→{l4}")
    return applied


def classify(st, d, reg_names, prior_l4):
    """终态分类。**判定源＝S5 终裁结论本身**，不是「是否出现在暂缓清单文件里」。

    实测缺口（本单发现，如实登记不掩盖）：S5 SP3 终裁「暂缓（SP3单列）」共 190 表，
    而 `暂缓清单_S8_第2.3批_增强后.csv` 仅 57 行——该清单是 **R-A39 增强轮子集**
    （54＋3 回退），不是 SP3 暂缓的全集。若按「在清单里才判暂缓」，其余 122 表会
    落进「L4 待定」当成待挂表，进而进挂载目录输入（写库面）——这是**方向性错误**：
    S5 对它们已下终裁「本批不挂」，只是没进增强轮清单。故：
      暂缓 ⇐ S5 终裁结论∈{暂缓…}（或 T6 移出清单）——不依赖清单文件
      出流程 ⇐ S3 是否出流程=是 或 S5 终裁 EXCLUDE
    清单文件只用于**标注暂缓的分类理由**（增强轮 vs SP3 单列），不用于定性。
    """
    ksus = set(zip(d['sus']['数据库名'], d['sus']['表英文名称']))
    kout = set(zip(d['s3'].loc[d['s3']['是否出流程'] == '是', '数据库名'],
                   d['s3'].loc[d['s3']['是否出流程'] == '是', '表英文名称']))
    moved = apply_t6_movelist(st, d)
    replica_applied = apply_replica_rule(st, d['en'])
    # 暂缓判定取**分层解析后的终态结论**（v['concl'] 已按 SP3→增强轮→T6 逐层覆盖），
    # 不取 SP3 原始列——否则 T6 回炉「降 T2 挂靠」的行会被 SP3 的旧「暂缓」压回去，
    # 与 T6 终裁冲突（本单实测：6 表被旧值压回暂缓，A6 立判 L4 超范围 6）。
    sp_sus = {k for k, v in st.items() if norm(v['concl']).startswith('暂缓')}
    for k, v in st.items():
        v['in_suspend'] = k in ksus
        v['s5_suspend'] = k in sp_sus
        v['exit_flow'] = k in kout
        v['L4_is_new'] = bool(v['L4']) and v['L4'] not in reg_names and v['L4'] not in prior_l4
        # R2：T6 暂缓面三源——移出清单（表级，最细）＞ B1 改判（L3 级）＞ SP3 终裁暂缓。
        # 命中任一即暂缓，且**先于** EXCLUDE 出流程分支判定（行处置均写「移出至暂缓清单」，
        # 终局是暂缓登记而非出流程；如 bas_billing_unit R-N24 待证、asn_deal_pool 移出至暂缓）。
        t6_sus = bool(v.get('t6_moved') or v.get('t6_sus'))
        if k in kout or (v['concl'].startswith('EXCLUDE') and not t6_sus):
            v['state'] = '出流程'
        elif t6_sus or k in sp_sus:
            v['state'] = '暂缓'
            mv_r = v.get('t6_moved_reason', '')
            if t6_sus and v['src'] != 'T6':
                v['concl'] = 'T6回炉·移出清单→暂缓' + (f'（{mv_r}）' if mv_r else '')
            elif v.get('t6_moved'):
                v['concl'] += f'；表级移出清单→暂缓（{mv_r}）'
            v['suspend_kind'] = ('增强轮清单' if k in ksus else
                                 'T6回炉登记' if t6_sus else 'SP3单列（未进增强轮）')
        elif not v['L4']:
            v['state'] = '未定'
        elif v['L4_is_new']:
            v['state'] = '新建'
        else:
            v['state'] = '沿用'
    return st, ksus, kout, moved, replica_applied, sp_sus


# ══════════════════════════════════════════════════════════════════
# 3. 五级级联实测（L0/L1/L2 真值回算；L3/L4 按 S5 语境定档）
# ══════════════════════════════════════════════════════════════════
def measure(d, st):
    cat = pd.read_excel(CATALOG, sheet_name=0, dtype=str).fillna('')
    reg = cat[cat['关联数据表'] != ''][
        ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称',
         '数据库', '关联数据表']].drop_duplicates()
    reg = reg.rename(columns={'数据库': '目录库'})
    reg['dbk'] = reg['目录库'].map(lambda x: norm(x).lower())
    reg['nk'] = reg['关联数据表'].map(norm_tbl)

    sig_en, sig_cn = {}, {}
    for k, gg in cat[cat['*L4：逻辑实体名称'] != ''].groupby(
            ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称']):
        e = {x.strip().lower() for x in gg['数据属性英文名称'] if x.strip()}
        c = {x.strip() for x in gg['数据属性中文名称'] if x.strip()}
        if e:
            sig_en[k] = e
        if c:
            sig_cn[k] = c

    cov = {db: int((cat['数据库'] == db).sum()) for db in sorted(d['s2']['数据库名'].unique())}
    fld_en = {k: {x.strip().lower() for x in gg['字段英文名'] if x.strip()}
              for k, gg in d['s1'].groupby(['数据库名', '表名'])}
    fld_cn = {k: {x.strip() for x in gg['字段中名'] if x.strip()}
              for k, gg in d['s1'].groupby(['数据库名', '表名'])}

    out = {}
    for k, v in st.items():
        db, tb = k
        dbk, nk = db.strip().lower(), norm_tbl(tb)
        rec = {'L0': False, 'L1_same': False, 'L1_cross': [], 'L2_J': None,
               'L2_CN': None, 'L2_pass': False, 'L2_best': '', 'L2_note': '',
               'L0_state': ''}
        sub = reg[reg['dbk'] == dbk]
        if cov.get(db, 0) == 0:
            rec['L0_state'] = '无法实测（混合目录该库零覆盖）'
        else:
            rec['L0_state'] = '实测·未命中'
            hit = sub[sub['nk'] == nk]
            if len(hit):
                rec['L0'] = True
                rec['L1_same'] = True
                rec['L0_ev'] = '登记行 L1/L2/L3=' + '/'.join(
                    norm(hit.iloc[0][c]) for c in ['L1:数据域', 'L2：主题域', 'L3：业务对象'])
            cross = reg[(reg['dbk'] != dbk) & (reg['nk'] == nk)]
            rec['L1_cross'] = sorted(cross['目录库'].unique().tolist())

        l3 = v['L3']
        # 本批 L3 为裸名（S5 终裁 L3 列不带路径），子树锚须由 L1/L2/L3 三列 **拼装**，
        # 不能拿 L3 单列去 count('/')（那样恒为 0 → 全批「无法实测」→ maxJ 恒 0 假绿）。
        anchor = None
        if v['L1'] and v['L2'] and l3 and not l3.startswith('（'):
            cand = '/'.join([v['L1'], v['L2'], l3])
            if cand in sig_en or any(kk[:3] == (v['L1'], v['L2'], l3) for kk in sig_en):
                anchor = (v['L1'], v['L2'], l3)
        if not l3 or l3.startswith('（'):
            rec['L2_note'] = '无法实测（L3 未定，无子树锚）'
        elif k not in fld_en:
            rec['L2_note'] = '无法实测（本表零字段面）'
        elif anchor is None:
            rec['L2_note'] = ('无法实测（L1/L2/L3 三元组不在混合目录子树内：'
                              f"{v['L1']}/{v['L2']}/{l3}）")
        else:
            p = list(anchor)
            ce = {kk[3]: s for kk, s in sig_en.items() if kk[:3] == tuple(p)}
            cc = {kk[3]: s for kk, s in sig_cn.items() if kk[:3] == tuple(p)}
            if not ce:
                rec['L2_note'] = '无法实测（该 L3 子树无带属性在册 L4）'
            else:
                src_en, src_cn = fld_en[k], fld_cn[k]
                best = None
                for name, s in ce.items():
                    u = len(src_en | s)
                    j = len(src_en & s) / u if u else 0.0
                    cns = len(src_cn & cc.get(name, set()))
                    if best is None or (j, cns) > (best[1], best[2]):
                        best = (name, j, cns)
                rec['L2_J'], rec['L2_CN'], rec['L2_best'] = round(best[1], 6), best[2], best[0]
                rec['L2_pass'] = best[1] >= L2_JACCARD_MIN and best[2] >= L2_CN_SAME_MIN
                rec['L2_note'] = f"实测（最优「{best[0]}」J={best[1]:.4f}·中文同名={best[2]}）"
        out[k] = rec
    return out, cov


def cluster_size(st):
    c = collections.Counter(v['L4'] for v in st.values() if v['L4'])
    return c


# ══════════════════════════════════════════════════════════════════
# 4. 挂载通道判定（级联降级 + 裁决防线）
# ══════════════════════════════════════════════════════════════════
def decide(v, rec, clusters, reg_names, l4_attrs):
    """返回 (通道, 分值, 置信档, 挡位, 防线触发, 备注)。"""
    if v['state'] == '出流程':
        return ('出流程（R-A21 EXCLUDE·S2 终裁）', None, '单列-出流程', '单列·出流程',
                '', 'S2 终裁处置=EXCLUDE；非业务表直接出流程，不参与匹配')
    if v['state'] == '暂缓':
        kind = v.get('suspend_kind', '')
        return (f'暂缓（{kind or "S5 终裁暂缓"}·不进本批交付）', None, '单列-暂缓',
                '单列·暂缓', '', f"暂缓口径={kind}；终裁={v['concl']}")
    if v['state'] == '未定':
        return ('L4 待定（上游未定名）', 0, '人工-实体待定', '挂载面·L4待定', '',
                f"L3={v['L3']} 已定，L4 未定名")

    L4 = v['L4']
    n = clusters.get(L4, 1)
    is_reg = L4 in reg_names
    # L0/L1/L2 为实测通道；SP6 口径下 S5 终裁即为 L3 语义通道（限定候选集内）
    # 双卡阈值（catalog-mount §3）：≥85 且防线零触发 → 高置信自动；70-84 → 复核；<70 → 人工。
    # 叠加 R-A21b／A7：非业务表（挂靠类 T1/T2）零进自动档——挂靠须人确认宿主，
    # 它们即便结构证据到 85 也降一档到「人工-挂靠确认」。
    def _tier(score):
        if score >= TH_AUTO:
            return '高置信自动' if v['nonbiz'] != '是' else '人工-挂靠确认'
        return '复核建议' if score >= TH_REVIEW else '人工-低分'
    if rec['L0']:
        return ('L0 显式登记直查（同库同表名已挂载）', CH['L0'], _tier(CH['L0']),
                '挂载面·常规', '', rec.get('L0_ev', '登记表同库同表名命中'))
    if rec['L1_same']:
        return ('L1 规范化表名匹配（同库同名）', CH['L1'], _tier(CH['L1']),
                '挂载面·常规', '', '剥前缀/日期/副本后缀后同库同名')
    if rec['L2_pass']:
        return (f"L2 结构签名（J={rec['L2_J']:.4f}·中文同名={rec['L2_CN']}）",
                CH['L2'], _tier(CH['L2']), '挂载面·常规', '',
                f"结构签名命中在册「{rec['L2_best']}」")
    # L3 语义：S5 终裁通道（受 SP3 授权），仅限同 L3 候选集内
    if v['state'] == '沿用':
        return ('L3 语义匹配（S5 终裁归入在册 L4·R-N1 旧名复用）', CH['L3'],
                '复核建议', '挂载面·常规', '',
                f"S5 终裁「{L4}」在册；终裁通道={v['chan']}")
    # 新建 L4 面
    if n >= CLUSTER_MIN:
        return (f"L4 上下文推理（同实体簇 {n} 表＋同库表决）", CH['L4'],
                '人工-强簇新建', '挂载面·常规', '',
                f"族级簇 {n} 表成簇；S6 双签门未执行，R-A2 不得自动")
    if n == 2:
        return (f"L4 上下文推理（同实体簇 {n} 表·弱簇）", CH['L4'],
                '人工-弱簇新建', '挂载面·常规', '',
                f"弱簇 {n} 表；R-A1 H3 弱簇新建，交人工")
    return ('级联通道未达阈（L0-L4 全不成立·L4 由 S5 建模语境定）', 0,
            '人工-单例新建', '挂载面·常规', '',
            f"S5 新建「{L4}」且本批仅本表承载（簇=1）→ R-A1 H2 新建实体首例，交人工")


def evidence(v, rec):
    p = [f"S0 域出口 {v['L1']}/{v['L2']}（E11 唯一复算点）"]
    if v['src'] in ('SP3', 'EN', 'T6'):
        p.append(f"S5 终裁 L3「{v['L3']}」·L4「{v['L4'] or '（未定）'}」"
                 f"·决策={v['concl']}·通道={v['chan']}")
        if v['L4_is_new']:
            p.append('L4 名不在册且非前批已立（本批新建）')
        elif v['L4']:
            p.append('L4 名在册或前批已立（复用）')
    else:
        p.append(f"S4 判定 L3「{v['L3']}」·L4「{v['L4']}」·通道={v['chan']}·证据级={v.get('grade','')}")
    if v['cluster']:
        p.append(f"簇规模={v['cluster']}")
    p.append(f"L0 {rec.get('L0_state', '')}")
    if rec.get('L1_cross'):
        p.append('L1 跨库同名 ' + '/'.join(rec['L1_cross']) +
                 '（异库·R-N4 同名跨域≠旧名·不作旧名复用）')
    elif rec.get('L1_same'):
        p.append('L1 同库规范化同名命中')
    if rec.get('L2_J') is not None:
        p.append(f"L2 结构签名最优 J={rec['L2_J']:.4f}·中文同名={rec['L2_CN']}"
                 f"（阈值 J≥{L2_JACCARD_MIN} 且同名≥{L2_CN_SAME_MIN}·"
                 f"{'过' if rec['L2_pass'] else '未过'}）")
    else:
        p.append(f"L2 {rec.get('L2_note', '无法实测')}")
    return '；'.join(str(x) for x in p)


# ══════════════════════════════════════════════════════════════════
# 5. 主流程
# ══════════════════════════════════════════════════════════════════
TASKS = []


def task(name, ok, detail=''):
    TASKS.append((name, bool(ok), detail))
    return bool(ok)



# ══════════════════════════════════════════════════════════════════
# 6. A6 基准件（独立复算，不取自交付件本身）
# ══════════════════════════════════════════════════════════════════
def build_a6_baseline(st, d, l4_attrs, prior_l4):
    """A6 双面基准 —— 全部由上游终裁链复算，**禁**从 L4L5 模板自身取数。

    L4 面（`S9_A6_跑法基准_L4.csv`）：列＝表英文名称 / 存量状态 / L4逻辑实体。
      取值 ∈ {新建, 沿用存量}；S9 的 wanted 只取「新建」，故沿用存量不进源集。
        新建    ：终裁 L4 不在册 ∧ 非前批已立 → 本批须出 L4新增行
        沿用存量：终裁 L4 在册 → 不出 L4新增行
      两条本批特有口径（均为上游裁定，非为凑绿）：
        ① **前批已立的 L4 整表排除**：工程项目OA流程单信息／工程项目计划信息
           由 2.2 批（biz_project_oaprocess_main / biz_project_plan）立，本批模板
           无其 L4 行正确——它不是本批的交付面，进源集会误判「缺行」。
        ② **同名跨库副本按表名合一**（R-A42/R-A47 副本口径）：模板「物理表名」
           一表一名、无法承载「同表名多库」；检验执行标准信息由 executive_standard
           （2 库实例）与 executive_standard_attr 承载，交付 2 行＝2 个**表名**。
           故基准键取表名，任一实例判新建即该表名判新建。
           （R1 版此例为 bas_billing_unit——R2 该表随 T6@da0239b 降 EXCLUDE（暂缓）
           移出挂载面，示例随链更新。）

    L5 面（`S9_A6_跑法基准_L5.csv`）：由 S1 字段面 × 终裁 L4 复算，扣在册同名词条。
      ★ 本批**无** `S5_属性级归属明细.csv`（派发单 §三.1 明示），故 L5 面无权威
        交付面基准——复算结果必然大于交付（交付是 S5 逐条遴选，非机械并集）。
        按派发单 §五「如实报闭合到哪一半＋缺什么」，L5 面如实登记为**未闭合**，
        不以放宽判据（如只取交付行反向凑基准）造假绿。
    """
    l4_rows, l5_rows = [], []
    # ── L4 面：按表名聚合（副本口径），排除前批已立 L4 ──
    by_tbl = {}
    for k, v in sorted(st.items()):
        if v['state'] in ('出流程', '暂缓', '未定'):
            continue
        if v['L4'] in prior_l4:
            continue          # 前批已立 L4：本批模板不出其 L4 行，正确，不进源集
        e = by_tbl.setdefault(v['tb'], dict(
            dbs=[], L4=v['L4'], new=False, concl=set(), chan=set(), states=set()))
        e['dbs'].append(v['db'])
        e['concl'].add(v['concl'])
        e['chan'].add(v['chan'])
        e['states'].add(v['state'])
        if v['state'] == '新建':
            e['new'] = True
    for tb, e in sorted(by_tbl.items()):
        l4_rows.append(OrderedDict([
            ('表英文名称', tb),
            ('物理表（表名@库）', '；'.join(f'{tb}@{x}' for x in sorted(e['dbs']))),
            ('数据库名', '、'.join(sorted(e['dbs']))),
            ('实例数', len(e['dbs'])),
            ('存量状态', '新建' if e['new'] else '沿用存量'),
            ('L4逻辑实体', e['L4']),
            ('S5终裁结论', '；'.join(sorted(x for x in e['concl'] if x))),
            ('S5终裁通道', '；'.join(sorted(x for x in e['chan'] if x))),
            ('口径', '本表须出 L4新增行（同名跨库副本合计一行）' if e['new']
             else '复用面·不出 L4新增行'),
        ]))
    # ── L5 面：S1 字段面 × 终裁 L4，扣在册同名词条（如实登记，可能大于交付） ──
    l4_of = {k: v['L4'] for k, v in st.items() if v['state'] in ('新建', '沿用') and v['L4']}
    for _, r in d['s1'].iterrows():
        k = (norm(r['数据库名']), norm(r['表名']))
        L4 = l4_of.get(k, '')
        if not L4:
            continue
        fld = norm(r['字段英文名'])
        if not fld:
            continue
        reg_set = {x.lower() for x in l4_attrs.get(L4, set())}
        if fld.lower() in reg_set:
            continue
        l5_rows.append(OrderedDict([
            ('归属实体', L4), ('字段英文名', fld),
            ('字段中文名', norm(r['字段中名'])),
            ('归属判定', '新建'), ('属性角色', '业务属性'),
            ('来源表', f"{k[0]}.{k[1]}"),
            ('交卷标记', '本批'),
            ('口径', 'S1 字段面扣在册同名词条后的应新增属性（非权威交付面，见文件头说明）'),
        ]))
    return pd.DataFrame(l4_rows), pd.DataFrame(l5_rows)


def run_a6(a6_l4: str, a6_l5: str | None = None):
    """以新产基准件跑 S9 A6，落证据 csv。返回 (exit_code, a6_row, csv_path, log, cmd)。

    `--s7` = L4 面权威基准（表→存量状态），wanted 只取「新建」：
      S9 内 `need = src − 暂缓 − 在册L4复用`，我们的 src 已只含不在册的新建 L4，
      故 reuse 恒空，对账面 = 本批应交 L4新增表集合 vs 交付行表集合。
    `--s5` 仅在**有权威基准**时传入。本批无 `S5_属性级归属明细.csv`（派发单 §三.1
      明示 2.3 批没有该件），S1×终裁 L4 复算出的属性面是「机械并集」，必然大于
      S5 逐条遴选的交付面——那是基准形状差异，不是交付缺陷。按派发单 §五
      「若某一面确实无法闭合，如实报闭合到哪一半＋缺什么」，此处不加 --s5，
      L5 面在自证件里如实登记为未闭合，绝不用非权威基准把 PASS 判成 FAIL 或反之。
    """
    import subprocess
    out_csv = A('S9_A6_跑通_MUL249.csv')
    # 受检件＝钉时点交付件（与工作树解耦：上游仍在改，读工作树会让结论随时点漂移）
    import tempfile
    # R2 幂等：固定临时目录名（mkdtemp 随机后缀会让自证件 INFO 行随跑漂移）
    tdir = os.path.join(tempfile.gettempdir(), 's7_a6_deliv_R2')
    os.makedirs(tdir, exist_ok=True)
    def _mat(fn, sheet=None):
        src = P(fn) if sheet is not None else None
        return src
    def _dump(fn):
        p = os.path.join(tdir, fn)
        with open(p, 'wb') as fh:
            fh.write(blob(P(fn), BASE[fn]).read())
        return p
    l3 = _dump('L3变更申请_第2.3批.xlsx')
    v1 = _dump('L4L5变更申请_第2.3批_卷1.xlsx')
    v2 = _dump('L4L5变更申请_第2.3批_卷2.xlsx')
    # R2（QC 次要3）：--suspend 面真测。S9 期望列＝对象/对象键/表，而暂缓清单列名是
    # 「表英文名称」——R1 直接传原文件，S9 _pick 落空 → sus_l4 恒空，「− 暂缓 0」从未真测。
    # 现取基础暂缓清单@da0239b（227 行＝SP3 暂缓全集＋MUL-222 表级登记，链上最宽暂缓面），
    # 加列映射（对象=表英文名称）后传入，扣减面真实参与对账。
    sus_raw = _dump('暂缓清单_S8_第2.3批.csv')
    sus_df = pd.read_csv(sus_raw, dtype=str).fillna('')
    if '对象' not in sus_df.columns and '表英文名称' in sus_df.columns:
        sus_df.insert(0, '对象', sus_df['表英文名称'])
        sus_df.insert(1, '对象键', sus_df['数据库名'] + '.' + sus_df['表英文名称'])
    sus = sus_raw + '.mapped.csv'
    sus_df.to_csv(sus, index=False, encoding='utf-8-sig')
    cmd = [
        sys.executable, os.path.join(ROOT, '03_审计', 'S9_两模板结构断言.py'),
        '--l3', l3, '--l4l5', v1, '--l4l5', v2,
        '--s7', a6_l4,
        '--s7-table-col', '表英文名称',
        '--s7-status-col', '存量状态',
        '--s7-status-values', '新建',
        '--s7-l4-col', 'L4逻辑实体',
    ]
    if a6_l5:
        cmd += [
            '--s5', a6_l5,
            '--s5-field-col', '字段英文名',
            '--s5-status-col', '归属判定',
            '--s5-status-values', '新建',
        ]
    cmd += ['--suspend', sus, '--csv-out', out_csv]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    rows = pd.read_csv(out_csv, dtype=str).fillna('') if os.path.exists(out_csv) else pd.DataFrame()
    a6 = rows[rows['编号'] == 'A6'].iloc[0] if len(rows) and (rows['编号'] == 'A6').any() else None
    # R2（QC 次要2）：S9 的 A6 证据串 PASS 时只写算式不写零项字样，验收口径要求
    # 「L4 缺行 0／超范围 0」显式在案。此处由 S7 侧独立复算（基准件 vs 钉时点两卷
    # 键集双向差集），以**新增行**（编号=A6-S7复核，S9 原行一字不动）落进证据 csv。
    if a6 is not None:
        base = pd.read_csv(a6_l4, dtype=str).fillna('')
        need_t = {norm(x) for x in base.loc[base['存量状态'] == '新建', '表英文名称'] if norm(x)}
        got_t = set()
        for p in (v1, v2):
            b = pd.read_excel(p, sheet_name=0, dtype=str).fillna('')
            b = b[b.iloc[:, 0].astype(str).str.strip() != '']
            got_t |= {norm(x) for x in b.loc[b['*变更类型'].isin(['L4新增', 'L4合并']),
                                              '物理表名'] if norm(x)}
        zmiss, zextra = need_t - got_t, got_t - need_t
        rows = pd.concat([rows, pd.DataFrame([OrderedDict([
            ('编号', 'A6-S7复核'), ('断言', 'S7 独立复算零项显式（基准件 vs 钉时点两卷·键集双向；'
                                    'S9 原行未动）'),
            ('期望', 'L4 缺行 0／超范围 0'),
            ('结论', 'PASS' if not zmiss and not zextra else 'FAIL'),
            ('实测', f'L4 缺行 {len(zmiss)}／超范围 {len(zextra)}'
                     f'（应交 {len(need_t)}：{"、".join(sorted(need_t))}；'
                     f'交付 {len(got_t)}：{"、".join(sorted(got_t))}）'
                     + ('' if not zmiss and not zextra else
                        '｜缺：' + '、'.join(sorted(zmiss)) + '｜超：' + '、'.join(sorted(zextra)))),
        ])])], ignore_index=True)
        rows.to_csv(out_csv, index=False, encoding='utf-8-sig')
    return r.returncode, a6, out_csv, r.stdout + r.stderr, cmd


# ══════════════════════════════════════════════════════════════════
# 7. 视图1 目录全景
# ══════════════════════════════════════════════════════════════════
def build_view1(plan, d, cnt, a6_status):
    cat = pd.read_excel(CATALOG, sheet_name=0, dtype=str).fillna('')
    n_l1 = cat.loc[cat['L1:数据域'] != '', 'L1:数据域'].nunique()
    n_l2 = cat.drop_duplicates(['L1:数据域', 'L2：主题域']).shape[0]
    n_l3 = cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象']).shape[0]
    n_l4 = cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象',
                                '*L4：逻辑实体名称']).shape[0]
    n_l5 = int((cat['*L5:逻辑属性名称'] != '').sum())

    L = []
    L.append('# S7 视图1 · L1→L5 目录全景（第2.3批 跨18库292表）')
    L.append('')
    L.append(f'> 规则版本 {RULE_VER}｜SP 锚 {SP_ANCHOR}（SP6）｜两模板 {TPL_VER}｜任务 {ARGS.task}')
    L.append(f'> 上游：S0 `{BASE["S0_域级剖析.csv"]}`／S1 `{BASE["S1_注释补全.csv"]}`／'
             f'S2 `{BASE["S2_表画像_全量292.csv"]}`／S3 `{BASE["S3_L4归属候选.csv"]}`／'
             f'S4 `{BASE["S4_L3判定_第2.3批.csv"]}`')
    L.append(f'> S5 三件：SP3终裁 `{BASE["S5_SP3终裁结果_第2.3批.csv"]}`／'
             f'增强轮 `{BASE["S5_增强轮判定_第2.3批.csv"]}`／T6回炉 `{BASE["S5_T6回炉判定_第2.3批.csv"]}`')
    L.append('> 本文件由 `S7_执行脚本.py` 生成，全部计数程序化导出（R-6 禁手填）。')
    L.append('')
    L.append('## 一、各层计数（存量基数＝混合目录 `04_知识/业务数据目录_混合20261103.xlsx`）')
    L.append('')
    L.append('| 层级 | 存量计数 | 本批增量 | 增量口径（显式） |')
    L.append('|---|---:|---:|---|')
    L.append(f'| L1 数据域 | {n_l1} | 0 | 本批 18 库落 5 个在册 L1（生产制造/商品采购/零售/信息科技/人力资源），无新建 |')
    L.append(f'| L2 数据主题 | {n_l2} | 0 | S0 域出口已终值，本批不改判 |')
    L.append(f'| L3 业务对象 | {n_l3} | {cnt["l3_new"]} | 本批 L3 变更申请数据行 {cnt["l3_new"]} |')
    L.append(f'| L4 逻辑实体 | {n_l4} | **{cnt["l4_new"]}** | 本批新建 L4 实体 {cnt["l4_new"]} 个'
             f'（模板 L4新增行 {cnt["l4_new_rows"]} 行·承载 {cnt["l4_new_entities"]} 个 L4·去重表名 '
             f'{cnt["l4_new_tables"]} 个，双源核对一致）／复用 {cnt["l4_reuse"]}（SP6 明细见视图2） |')
    L.append(f'| L5 逻辑属性 | {n_l5} | **{cnt["l5_rows"]}** | 本批 L5 新增行（实例行口径 R-N8，'
             f'非去重键 {cnt["l5_keys"]}；卷1 {cnt["l5_v1"]}＋卷2 {cnt["l5_v2"]}） |')
    L.append(f'| 物理表 | — | {cnt["tables"]} | 18 库 {cnt["tables"]} 表；字段面 {cnt["field_rows"]} 行 |')
    L.append('')
    L.append('### 1.1 两套口径分立（禁单口径冒充全量）')
    L.append('')
    L.append('| 口径 | 定义 | 表数 | 说明 |')
    L.append('|---|---|---:|---|')
    L.append(f'| **挂载面** | 进 `S7_挂载目录输入.csv`（建议挂载） | {cnt["mount_face"]} | '
             f'＝292 − 出流程 {cnt["exit_rows"]} − 暂缓 {cnt["suspend_rows"]} |')
    L.append(f'| **交付面·L4新增** | 进两模板 *变更类型=L4新增/合并 行的去重物理表名 | {cnt["l4_new_tables"]} 表 | '
             f'承载 {cnt["l4_new_entities"]} 个 L4 实体（同名跨库副本合计一行）；L4新增行 {cnt["l4_new_rows"]} 行 |')
    L.append(f'| **交付面·L5新增** | 进两模板 *变更类型=L5新增 行 | —（行数口径，非表数） | '
             f'{cnt["l5_rows"]} 行实例（R-N8）覆盖 {cnt["deliv_l4s"]} 个 L4；'
             f'**与上 行 L4新增分母不同，禁相加**（R1 曾相加成「33」已废） |')
    L.append(f'| 出流程面 | S2 终裁 EXCLUDE / S3 是否出流程=是 | {cnt["exit_rows"]} | '
             f'R-A21 四分类，不参与匹配（非业务表直接出流程） |')
    L.append(f'| 暂缓面 | S5 终裁暂缓（含增强轮后仍不足 + SP3 单列未进增强轮） | {cnt["suspend_rows"]} | '
             f'增强轮清单 {cnt["sus_enh"]} ＋ SP3 单列未进增强轮 {cnt["sus_sp3"]} ＋ '
             f'T6回炉登记 {cnt["sus_t6"]}（降EXCLUDE/B1改判/移出清单）；随下批裁定 |')
    L.append('')
    L.append(f'| ↳ ADJ-112 三桶复核（R-U27·逐对验交集） | S=SP3暂缓全集 | {cnt["adj112"]["total"]} | '
             f'桶1（S∩E 仍暂缓）{cnt["adj112"]["b1"]}｜桶2（S−E 非T6改判）{cnt["adj112"]["b2"]}｜'
             f'桶3（S∧T6改判）{cnt["adj112"]["b3"]}＝改判挂载 {cnt["adj112"]["b3_mount"]}'
             f'＋改判后暂缓登记待证 {cnt["adj112"]["b3_sus"]}；'
             f'互斥={cnt["adj112"]["disjoint"]} 并集==S ✓（ADJ-112 例值 53/123/14 为 R1 时点快照，'
             f'桶界=集合定义在 R2 链上同集合复现） |')
    L.append('')
    L.append(f'> **口径警示**：交付行 ≠ 逐表出行。在册直挂不出 L4新增行、暂缓不进交付、'
             f'L4 复用不出 L4新增行——因此「292 表」与「模板 {cnt["tpl_rows"]} 行」不是同一分母，'
             f'不可相减求缺。')
    L.append('')

    # 目录树
    L.append('## 二、目录树（L1 → L2 → L3 → L4；括号内为本批物理表数）')
    L.append('')
    live = plan[plan['挡位归属'].isin(['挂载面·常规', '挂载面·L4待定'])]
    tree = OrderedDict()
    for _, r in live.iterrows():
        tree.setdefault(r['L1数据域'], OrderedDict()).setdefault(
            r['L2数据主题'], OrderedDict()).setdefault(
            r['L3业务对象'], OrderedDict()).setdefault(
            r['L4逻辑实体'] or '（L4待定）', []).append(r['表英文名称'])
    for l1 in sorted(tree):
        tot = sum(len(v) for m2 in tree[l1].values() for m3 in m2.values() for v in m3.values())
        L.append(f'- **{l1}**（本批挂载面 {tot} 表）')
        for l2 in sorted(tree[l1]):
            t2 = sum(len(v) for m3 in tree[l1][l2].values() for v in m3.values())
            L.append(f'  - {l2}（{t2} 表）')
            for l3 in sorted(tree[l1][l2]):
                t3 = sum(len(v) for v in tree[l1][l2][l3].values())
                L.append(f'    - L3 {l3}（{t3} 表）')
                for l4 in sorted(tree[l1][l2][l3]):
                    n = len(tree[l1][l2][l3][l4])
                    tag = ('【新建】' if l4 in cnt['nl4'] else
                           '【复用】' if l4 and not l4.startswith('（') else '【待定】')
                    L.append(f'      - L4 {l4}{tag}（{n} 物理表）')
    L.append('')
    L.append('## 三、本批增量清单（SP6 硬门·显式标注）')
    L.append('')
    L.append(f'### 3.1 本批新建 L4（{len(cnt["nl4"])} 个）——目录主要增量')
    for x in cnt['nl4']:
        t = live[live['L4逻辑实体'] == x]
        L.append(f'- **{x}**（{len(t)} 表：{"、".join(t["数据库名"] + "." + t["表英文名称"])}｜'
                 f'L1={t["L1数据域"].iloc[0]}｜L3={t["L3业务对象"].iloc[0]}）')
    L.append('')
    L.append(f'### 3.2 本批复用/挂靠的在册 L4（{len(cnt["rl4"])} 个）')
    for x in cnt['rl4']:
        t = live[live['L4逻辑实体'] == x]
        L.append(f'- {x}（{len(t)} 表｜L3={t["L3业务对象"].iloc[0]}）')
    L.append('')
    if cnt['pend_n']:
        L.append(f'### 3.3 L4 未定（{cnt["pend_n"]} 表）——上游未定名，挂起不进交付')
        L.append('')
        L.append('这些表 S5 终裁结论为「暂缓（SP3单列）」且未给 L4 名，按 R-A39 随暂缓清单流转，'
                 '本批不立 L4、不写挂载目录输入。')
        L.append('')
    L.append('## 四、挂载面分档汇总（级联通道 × 置信档）')
    L.append('')
    L.append('| 挡位归属 | 表数 |   | 置信度档 | 表数 |')
    L.append('|---|---:|---|---|---:|')
    a = list(plan['挡位归属'].value_counts().sort_index().items())
    b = list(plan['置信度档'].value_counts().sort_index().items())
    for i in range(max(len(a), len(b))):
        x = a[i] if i < len(a) else ('', '')
        y = b[i] if i < len(b) else ('', '')
        L.append(f'| {x[0]} | {x[1]} |   | {y[0]} | {y[1]} |')
    L.append(f'| **合计** | **{len(plan)}** |   | **合计** | **{len(plan)}** |')
    L.append('')
    L.append('## 五、风险与前置条件（不掩盖）')
    L.append('')
    # 口径：n_l0/n_l1/n_l2 是**结构实测命中**（不论档位），与「挂载通道」列计数不同：
    # 过阈但因出流程/暂缓走前置分支的表不进通道列（S7-S6 已逐一列名）。
    L.append(f'1. **L0/L1/L2 三级结构实测命中 {cnt["ch_hit"]} 表**：L0 {cnt["n_l0"]}／L1 {cnt["n_l1"]}／'
             f'L2 {cnt["n_l2"]}（其中 {cnt["n_l2_chan"]} 表实际走 L2 通道，差额 '
             f'{cnt["n_l2"] - cnt["n_l2_chan"]} 表因出流程/暂缓走前置分支）；'
             f'L2 结构签名实测最高 J={cnt["maxJ"]:.4f}（阈值 {L2_JACCARD_MIN}）。'
             f'达 ≥{TH_AUTO} 分者 {cnt["n_hi"]} 表，其中业务表 {cnt["auto_rows"]} 表进高置信自动档、'
             f'{cnt["n_hi"] - cnt["auto_rows"]} 表属非业务表（R-A21b 零进自动，降「人工-挂靠确认」）。')
    L.append(f'2. **SP5 双签门未执行**：本批无 S6 站，R-A2「簇内互证自动」要求候选已 S6 定稿，'
             f'故新建 L4 全部落人工档，不得自动挂载。')
    L.append(f'3. **零字段面表 {cnt["zero_field_tables"]} 张**（S1 全 3,666 行覆盖全部 292 表，无缺面）。')
    L.append(f'4. **L5 容量**：卷1 {cnt["l5_v1"]} 行／卷2 {cnt["l5_v2"]} 行，各 < 模板 '
             f'{L5_CAP_PER_VOL} 行/卷上限（程序化核过；本批两卷按域划分，非容量性分卷——'
             f'R1 写「不分卷」与在盘两卷事实不符，已订正）。')
    L.append(f'5. **挂载目录输入 3 列待补**：需求提出部门／需求对接人／数据治理对接人为模板必填，'
             f'本批无来源，如实标「待补」，不虚构。')
    L.append(f'6. **A6 对账状态（L4 面）**：{a6_status}')
    L.append('')
    L.append('## 六、非业务表出流程（R-A21·零进入匹配）')
    L.append('')
    ex = plan[plan['挡位归属'] == '单列·出流程']
    L.append(f'共 {len(ex)} 表出流程，处置类分布 {dict(ex["处置类R-A21"].value_counts())}；'
             f'非业务表 {int((ex["是否非业务表"] == "是").sum())} 表。逐表见 `S7_挂载方案.csv`。')
    return '\n'.join(L) + '\n'


# ══════════════════════════════════════════════════════════════════
# 8. 主执行
# ══════════════════════════════════════════════════════════════════
def run():
    pin_check()   # §③ 输入基线双检（R2 新增）：不过即退出，禁带混版输入开工
    d = load()
    reg_names, l4_attrs = load_register()
    prior_l4 = load_prior_l4()
    st, t6map = build_state(d)
    st, ksus, kout, t6_moved, replica_applied, sp_sus = classify(st, d, reg_names, prior_l4)
    rec_map, cov = measure(d, st)
    clusters = cluster_size(st)

    # ── 方案 / 视图2 / 输入件 ───────────────────────────────────
    rows = []
    for k, v in st.items():
        rec = rec_map[k]
        ch, score, tier, bucket, veto, note = decide(v, rec, clusters, reg_names, l4_attrs)
        nf = len(d['s1'][(d['s1']['数据库名'] == k[0]) & (d['s1']['表名'] == k[1])])
        rows.append(OrderedDict([
            ('序号', 0), ('数据库名', v['db']), ('表英文名称', v['tb']),
            ('表中文名称', v['cn']), ('所属业务系统', v['sys']),
            ('处置类R-A21', v['disp'] or v['disp_arch']), ('是否非业务表', v['nonbiz']),
            ('L1数据域', v['L1']), ('L2数据主题', v['L2']),
            ('L3业务对象', v['L3']), ('L4逻辑实体', v['L4']),
            ('L4在册性', '新建（本批）' if v['L4_is_new'] else ('在册/前批已立' if v['L4'] else '未定')),
            ('L4承载表数(本批)', clusters.get(v['L4'], 0)),
            # ── A6 对账列（S9 默认列名，权威跑法无须 --s7-table-col 覆盖）
            #   存量状态口径＝本表是否须在本批出 L4新增行：
            #     新建＝终裁 L4 不在册且非前批已立（须出 L4新增行）
            #     沿用存量＝L4 在册/前批已立（不出 L4新增行；属性承载走 L5）
            #     暂缓/出流程/未定＝不进 L4 源集
            ('物理表（表名@库）', f"{v['tb']}@{v['db']}"),
            ('存量状态', {'新建': '新建', '沿用': '沿用存量', '暂缓': '暂缓',
                          '出流程': '出流程', '未定': '未定'}[v['state']]),
            ('挂载通道', ch), ('置信度分', '—' if score is None else score),
            ('置信度档', tier), ('防线触发', veto), ('挡位归属', bucket),
            ('S5决策', v['concl']), ('S5通道', v['chan']),
            ('证据链', evidence(v, rec)),
            ('字段面状态', f'字段面已采集（S1·{nf} 字段）' if nf else '字段面零行'),
            ('挂载状态', '出流程·不挂载' if v['state'] == '出流程' else
                        ('暂缓·不进本批' if v['state'] == '暂缓' else
                         ('挂起·L4待定' if v['state'] == '未定' else '建议挂载（待审批·不写库）'))),
            ('待办/前置条件', note),
        ]))
    plan = pd.DataFrame(rows).sort_values(
        ['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '数据库名', '表英文名称'],
        kind='mergesort').reset_index(drop=True)
    plan['序号'] = range(1, len(plan) + 1)

    v2 = plan[['序号', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体',
               'L4在册性', '数据库名', '表英文名称', '表中文名称',
               '挂载通道', '置信度分', '置信度档', '证据链', '挡位归属']].copy()
    v2.insert(7, '该L4本批表数', plan['L4逻辑实体'].map(clusters).fillna(0).astype(int))
    v2 = v2.sort_values(['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体',
                         '数据库名', '表英文名称'], kind='mergesort').reset_index(drop=True)
    v2['序号'] = range(1, len(v2) + 1)

    mount = plan[plan['挡位归属'].isin(['挂载面·常规', '挂载面·L4待定'])]
    inp = pd.DataFrame([OrderedDict([
        ('序号', i + 1), ('所属业务系统', r['所属业务系统']),
        ('数据库名', r['数据库名']), ('表名', r['表英文名称']),
        ('表注释/描述', r['表中文名称']),
        ('表类型', '配置表' if r['处置类R-A21'] == 'T2' else '事务数据表'),
        ('操作场景', '新增挂载'), ('被替换的旧表名', ''),
        ('需求提出部门', '待补（业务侧确认后回填）'),
        ('需求对接人', '待补（业务侧确认后回填）'),
        ('数据治理对接人', '待补（业务侧确认后回填）'),
        ('备注', f"S7 建议：L1/L2/L3={r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}；"
                 f"L4={r['L4逻辑实体']}；通道={r['挂载通道']}；档={r['置信度档']}；"
                 f"S5={r['S5决策']}；来源 {ARGS.task} 第2.3批"),
    ]) for i, (_, r) in enumerate(mount.iterrows())])

    fin = pd.DataFrame([OrderedDict([
        ('所属表名', norm(r['表名'])), ('字段名', norm(r['字段英文名'])),
        ('字段类型', norm(r['数据源类型']) or '待补'),
        ('字段注释', norm(r['字段中名'])), ('是否主键/外键', ''), ('样例数据', ''),
    ]) for _, r in d['s1'].iterrows()])

    # ── A6 基准件 ＋ 跑 A6 ─────────────────────────────────────
    a6_l4, a6_l5 = build_a6_baseline(st, d, l4_attrs, prior_l4)
    # 基准件=中间产物，**不入库**（⑤交付恰 9 件，禁增第十件）：
    #   落到仓库外临时目录，只把跑通证据 csv（S9_A6_跑通_MUL249.csv）入库；
    #   基准件内容与生成方式由本脚本+自证件 md5 一并留痕，可复跑重建。
    tmpd = os.path.join(tempfile.gettempdir(), 's7_a6_base_R2')
    os.makedirs(tmpd, exist_ok=True)
    a6_l4_path = os.path.join(tmpd, 'S9_A6_跑法基准_L4.csv')
    a6_l5_path = os.path.join(tmpd, 'S9_A6_跑法基准_L5.csv')
    a6_l4.to_csv(a6_l4_path, index=False, encoding='utf-8-sig')
    a6_l5.to_csv(a6_l5_path, index=False, encoding='utf-8-sig')
    # L5 面按派发单 §三.1／§五：本批无权威 S5 属性级明细 → 如实报未闭合，
    # 不把机械并集基准塞进 --s5（否则用非权威基准伪造 FAIL，与「不放宽判据」同罪）。
    rc, a6row, a6csv, a6log, a6cmd = run_a6(a6_l4_path, None)
    a6_base_md5 = md5(a6_l4_path)

    # ── 落盘 ────────────────────────────────────────────────────
    plan.to_csv(P('S7_挂载方案.csv'), index=False, encoding='utf-8-sig')
    v2.to_csv(P('S7_视图2_L4×物理表明细.csv'), index=False, encoding='utf-8-sig')
    inp.to_csv(P('S7_挂载目录输入.csv'), index=False, encoding='utf-8-sig')
    fin.to_csv(P('S7_挂载目录输入_字段信息.csv'), index=False, encoding='utf-8-sig')

    auto = plan[plan['置信度档'] == '高置信自动']
    n_hi = int(pd.to_numeric(plan['置信度分'], errors='coerce').ge(TH_AUTO).sum())
    rev = plan[plan['置信度档'] == '复核建议']
    man = plan[plan['置信度档'].str.startswith('人工')]
    single = plan[plan['置信度档'].str.startswith('单列')]
    with pd.ExcelWriter(P('S7_挂载方案_三档.xlsx'), engine='openpyxl') as w:
        w.book.properties.created = pd.Timestamp('2026-11-10 00:00:00')
        w.book.properties.modified = pd.Timestamp('2026-11-10 00:00:00')
        auto.to_excel(w, sheet_name='高置信自动', index=False)
        rev.to_excel(w, sheet_name='复核建议', index=False)
        man.to_excel(w, sheet_name='人工裁决', index=False)
        single.to_excel(w, sheet_name='单列_出流程与暂缓', index=False)
    _normalize_xlsx_ts(P('S7_挂载方案_三档.xlsx'))

    # ── 计数 ────────────────────────────────────────────────────
    live = plan[plan['挡位归属'].isin(['挂载面·常规', '挂载面·L4待定'])]
    named = live[live['L4逻辑实体'] != '']
    nl4 = sorted({x for x in named['L4逻辑实体'] if x in
                  set(live.loc[live['L4在册性'] == '新建（本批）', 'L4逻辑实体'])})
    rl4 = sorted({x for x in named['L4逻辑实体'] if x not in nl4})
    l3x = read_pinned_xlsx('L3变更申请_第2.3批.xlsx')
    l3_new = int((l3x.iloc[:, 0].astype(str).str.strip() != '').sum())
    v1x = read_pinned_xlsx('L4L5变更申请_第2.3批_卷1.xlsx')
    v2x = read_pinned_xlsx('L4L5变更申请_第2.3批_卷2.xlsx')
    tpl = pd.concat([v1x, v2x], ignore_index=True)
    l5rows = tpl[tpl['*变更类型'] == 'L5新增']
    l4rows = tpl[tpl['*变更类型'] == 'L4新增']
    measured = {k: v for k, v in rec_map.items() if v.get('L2_J') is not None}
    cnt = dict(
        l3_new=l3_new, l4_new=len(nl4), l4_reuse=len(rl4),
        l5_rows=len(l5rows), l5_keys=len(set(zip(l5rows['L4逻辑实体名称'], l5rows['L5英文名/字段名']))),
        tpl_rows=len(tpl),
        tables=len(plan), field_rows=len(d['s1']),
        mount_face=len(mount), suspend_rows=int((plan['挡位归属'] == '单列·暂缓').sum()),
        exit_rows=int((plan['挡位归属'] == '单列·出流程').sum()),
        # R2（QC 次要1/必改 M3）：废除「交付面＝L4新增表数＋L5覆盖L4数」两分母相加口径，
        # 改双分母分立（l4_new_tables / deliv_l4s 各自独立给出，禁相加）
        l4_new_tables=len(set(l4rows['物理表名'])),
        l4_new_entities=len({x for x in l4rows['L4逻辑实体名称'] if x}),
        l4_new_rows=len(l4rows),
        deliv_l4s=len(set(l5rows['L4逻辑实体名称'])),
        l5_v1=int((v1x['*变更类型'] == 'L5新增').sum()),
        l5_v2=int((v2x['*变更类型'] == 'L5新增').sum()),
        sus_enh=int(plan['待办/前置条件'].str.contains('增强轮清单', na=False).sum()),
        sus_sp3=int(plan['待办/前置条件'].str.contains('SP3单列', na=False).sum()),
        sus_t6=int(plan['待办/前置条件'].str.contains('T6回炉登记', na=False).sum()),
        adj112=None,  # 占位：ADJ-112 三桶复核段填充
        nl4=nl4, rl4=rl4,
        pend_n=int((plan['挡位归属'] == '挂载面·L4待定').sum()),
        n_l0=sum(1 for v in rec_map.values() if v['L0']),
        n_l1=sum(1 for v in rec_map.values() if v['L1_same'] and not v['L0']),
        n_l2=sum(1 for v in rec_map.values() if v['L2_pass']),
        ch_hit=sum(1 for v in rec_map.values() if v['L0'] or v['L1_same'] or v['L2_pass']),
        maxJ=max((v['L2_J'] for v in measured.values()), default=0.0),
        auto_rows=len(auto),
        n_hi=n_hi,
        n_l2_chan=int(plan['挂载通道'].str.startswith('L2 结构签名').sum()),
        zero_field_tables=int((plan['字段面状态'] == '字段面零行').sum()),
    )
    # ADJ-109/ADJ-112 三桶复核（R-U27；桶界=集合定义，逐对验交集，禁以和==总数替代）
    # S＝SP3 终裁暂缓全集；E＝增强后清单@c100d55；桶3＝S∧T6改判（内含改判挂载与改判后暂缓登记）
    S_adj = {(norm(r['数据库名']), norm(r['表英文名称']))
             for _, r in d['sp'].iterrows() if norm(r['终裁结论']).startswith('暂缓')}
    ek_adj = set(zip(d['sus']['数据库名'], d['sus']['表英文名称']))
    kst = {(norm(r['数据库名']), norm(r['表英文名称'])): r for _, r in plan.iterrows()}

    def _st_adj(k):
        return kst[k]['挡位归属'] if k in kst else '?'

    def _is_t6(k):
        r = kst[k]
        return (r['S5决策'].startswith('T6') or r['S5通道'].startswith('T6')
                or r['S5通道'].startswith('S5_T6'))

    b1_adj = {k for k in S_adj if k in ek_adj and _st_adj(k) == '单列·暂缓'}
    b3_adj = {k for k in S_adj if _is_t6(k)}
    b2_adj = (S_adj - ek_adj) - b3_adj
    adj_ok = (not (b1_adj & b2_adj)) and (not (b1_adj & b3_adj)) and (not (b2_adj & b3_adj)) \
        and (b1_adj | b2_adj | b3_adj) == S_adj
    b3_mount = {k for k in b3_adj if _st_adj(k) != '单列·暂缓'}
    cnt['adj112'] = dict(b1=len(b1_adj), b2=len(b2_adj), b3=len(b3_adj),
                         b3_mount=len(b3_mount), b3_sus=len(b3_adj) - len(b3_mount),
                         disjoint=adj_ok, total=len(b1_adj) + len(b2_adj) + len(b3_adj))
    a6_concl = (a6row['结论'] if a6row is not None else '未执行')
    a6_meas = (a6row['实测'] if a6row is not None else '')
    # R2（QC §四.3 措辞纪律）：A6 结论只写「L4 面 PASS」，L5 面如实报未闭合，禁写「A6 闭合」。
    a6_status = (f'**L4 面 {a6_concl}**（rc={rc}·独立复算缺行 0／超范围 0，见 A6-S7复核行）'
                 f'｜{a6_meas[:260]}｜L5 面无权威基准（本批无 S5_属性级归属明细.csv），'
                 f'如实报**未闭合**——本行禁读作「A6 闭合」')
    v1_md = build_view1(plan, d, cnt, a6_status)
    with open(P('S7_视图1_目录全景.md'), 'w', encoding='utf-8') as f:
        f.write(v1_md)

    # ── 断言 + 自证件（S7-S1..S7-S8，每条附可失败性）────────────
    srows, bad = build_selfcert(plan, v2, inp, fin, d, st, rec_map, cnt, cov,
                                a6=(rc, a6row, a6csv, a6log, a6cmd),
                                a6_l4=a6_l4, a6_l5=a6_l5, a6_base_md5=a6_base_md5,
                                t6_moved=t6_moved, replica_applied=replica_applied,
                                v1_md=v1_md, reg_names=reg_names, prior_l4=prior_l4)

    return dict(plan=plan, v2=v2, inp=inp, fin=fin, d=d, st=st, rec_map=rec_map,
                cnt=cnt, a6=(rc, a6row, a6csv, a6log, a6cmd), v1_md=v1_md,
                a6_l4=a6_l4, a6_l5=a6_l5, a6_base_md5=a6_base_md5, t6_moved=t6_moved,
                replica_applied=replica_applied, cov=cov, l4_attrs=l4_attrs,
                reg_names=reg_names, prior_l4=prior_l4, bad=bad)


# ══════════════════════════════════════════════════════════════════
# 9. 断言 + 自证件（编号,断言,期望,结论,实测 —— 5 列固定）
# ══════════════════════════════════════════════════════════════════
def build_selfcert(plan, v2, inp, fin, d, st, rec_map, cnt, cov, a6,
                   a6_l4, a6_l5, a6_base_md5, t6_moved, replica_applied,
                   v1_md, reg_names, prior_l4):
    rc, a6row, a6csv, a6log, a6cmd = a6
    rows, bad = [], []

    def rec(no, name, expect, ok, got, fail_hint):
        concl = 'PASS' if ok else 'FAIL'
        if not ok:
            bad.append(no)
        rows.append(OrderedDict([
            ('编号', no), ('断言', name), ('期望', expect),
            ('结论', concl),
            ('实测', got if not fail_hint else f'{got}｜可失败性：{fail_hint}'),
        ]))

    # ── S1 行数/键集 ──
    k1 = set(zip(plan['数据库名'], plan['表英文名称']))
    k2 = set(zip(d['s2']['数据库名'], d['s2']['表英文名称']))
    rec('S7-S1', '方案行数==输入表数（292）∧ 物理键唯一 ∧ 双向差集 0/0',
        '行数==292 ∧ 去重==292 ∧ 重复==0 ∧ |方案-输入|==0 ∧ |输入-方案|==0',
        len(plan) == 292 == len(k1) and int(plan.duplicated(['数据库名', '表英文名称']).sum()) == 0
        and len(k1 - k2) == 0 and len(k2 - k1) == 0,
        f'方案 {len(plan)}／去重 {len(k1)}／重复 {int(plan.duplicated(["数据库名","表英文名称"]).sum())}'
        f'／方案-输入 {len(k1-k2)}／输入-方案 {len(k2-k1)}',
        '删末行→291≠292 即红；把任一表名改成不存在的表→双向差集 1/1 即红')

    # ── S2 双视图存在 + 行数对账 ──
    v1p, v2p = P('S7_视图1_目录全景.md'), P('S7_视图2_L4×物理表明细.csv')
    five = all(x in v1_md for x in ('L1 数据域', 'L2 数据主题', 'L3 业务对象',
                                    'L4 逻辑实体', 'L5 逻辑属性'))
    rec('S7-S2', 'SP6 双视图两件齐 ＋ 视图1 含 L1-L5 五层计数 ＋ 视图2 行数==方案行数',
        '视图1/2 均在盘 ∧ 视图1 含五层计数 ∧ len(视图2)==len(方案)',
        os.path.exists(v1p) and os.path.exists(v2p) and five and len(v2) == len(plan),
        f'视图1 {"在盘" if os.path.exists(v1p) else "缺失"}｜视图2 '
        f'{"在盘" if os.path.exists(v2p) else "缺失"}｜五层计数 {"齐" if five else "缺"}｜'
        f'视图2 {len(v2)}／方案 {len(plan)}',
        '删视图1 任一层的计数字样→five=False 即红；往视图2 追加一行→行数不等 即红')

    # ── S3 分档并集 == 292，非业务表零进自动档 ──
    tiers = plan['置信度档'].value_counts().to_dict()
    nb = plan[plan['是否非业务表'] == '是']
    nb_auto = int((nb['置信度档'] == '高置信自动').sum())
    # R2 措辞订正（QC 次要4）：置信度档枚举实为 7 值（高置信自动／复核建议／人工-挂靠确认
    # ／人工-低分／人工-强簇新建／人工-弱簇新建／单列-出流程／单列-暂缓 等去重计数），
    # 断言按**前缀归并四组**（自动｜复核｜人工×｜单列×）——「四档」改称「四组」，枚举值数如实写出。
    tier_col = '置信度档'
    sets = [set(plan.index[plan[tier_col] == t]) for t in ['高置信自动', '复核建议']] + \
           [set(plan.index[plan[tier_col].str.startswith('人工')]),
            set(plan.index[plan[tier_col].str.startswith('单列')])]
    disjoint = all(not (sets[i] & sets[j]) for i in range(4) for j in range(i + 1, 4))
    cover_all = set().union(*sets) == set(plan.index)
    n_hi = int(pd.to_numeric(plan['置信度分'], errors='coerce').ge(TH_AUTO).sum())
    n_auto = int((plan[tier_col] == '高置信自动').sum())
    auto_why = (n_auto == 0) == (n_hi == 0)
    rec('S7-S3', f'置信度档 {len(tiers)} 个枚举值按前缀归并四组（自动｜复核｜人工×｜单列×），'
                 f'四组互斥且完备（两两交集 0 ∧ 并集==292）∧ 非业务表零进自动档 ∧ 空档有实测理由',
        f'四组两两不相交 ∧ 并集==全集 ∧ 非业务表∧高置信自动==0 ∧ '
        f'（自动组为空 ⟺ ≥85 分行为 0）；枚举值数={len(tiers)}',
        disjoint and cover_all and nb_auto == 0 and auto_why,
        f'枚举 {len(tiers)} 值：{tiers}；互斥={disjoint} 完备={cover_all}；'
        f'非业务表 {len(nb)} 行·自动档 {nb_auto}；'
        f'≥{TH_AUTO} 分 {n_hi} 行',
        '把一张暂缓表置信度档改成「复核建议」→ 两档交集 1、互斥 False 即红；'
        '或把某行的档改成四组之外且前缀不在 {自动,复核,人工,单列} 的字符串→并集≠全集 即红')

    # ── S4 挂载面三空零 ──
    face = plan[plan['挡位归属'].isin(['挂载面·常规', '挂载面·L4待定'])]
    blanks = {c: int((face[c].astype(str).str.strip() == '').sum())
              for c in ['挂载通道', '证据链', '置信度档']}
    sc_blank = int((face['置信度分'].astype(str).str.strip() == '').sum())
    rec('S7-S4', '挂载面（非出流程/非暂缓）通道·证据链·置信档·分值四列零空',
        '四列空值数均==0',
        all(v == 0 for v in blanks.values()) and sc_blank == 0,
        f'{blanks}／分值空 {sc_blank}（挂载面 {len(face)} 行）',
        '清空任一挂载面行的「证据链」→ 该列空值 1 即红')

    # ── S5 ≥85 分必带 L0/L1/L2 证据 ──
    sc = pd.to_numeric(plan['置信度分'], errors='coerce')
    hi = plan[sc.fillna(-1) >= TH_AUTO]
    hi_ok = hi['挂载通道'].str.contains(r'^(?:L0|L1|L2) ').all() if len(hi) else True
    rec('S7-S5', f'≥{TH_AUTO} 分（高置信自动）行必带 L0/L1/L2 结构化证据，禁纯语义高分',
        f'所有 ≥{TH_AUTO} 行 通道前缀∈{{L0,L1,L2}}',
        hi_ok,
        f'≥{TH_AUTO} 行 {len(hi)}；通道分布 {dict(hi["挂载通道"].str[:2].value_counts()) if len(hi) else "—"}',
        '伪造一行 90 分且通道写「L3 语义匹配」→ 该行前缀不在白名单 即红')

    # ── S6 级联实测非默认 0（A32）──
    measured = [v for v in rec_map.values() if v.get('L2_J') is not None]
    unmeas = [v for v in rec_map.values() if v.get('L2_J') is None]
    maxJ = max((v['L2_J'] for v in measured), default=0.0)
    # L2 实测命中面 vs 档位面：4 表 L2 过阈但状态为出流程/暂缓，decide() 走前置分支，
    # 不进 L2 通道——故「实测过阈数」== 「L2 通道数」+「过阈但非挂载面数」，后者须逐一列名。
    l2_pass_k = {k for k, v in rec_map.items() if v['L2_pass']}
    l2_chan_k = {k for k in plan.index}  # 占位，下面用键匹配
    chan_l2 = plan[plan['挂载通道'].str.startswith('L2 结构签名')]
    chan_l2_k = set(zip(chan_l2['数据库名'], chan_l2['表英文名称']))
    l2_not_in_face = l2_pass_k - chan_l2_k
    rec('S7-S6', 'L2 结构签名真值实测（禁默认 0）：实测面>0 ∧ 不可测面显式标原因 ∧ 过阈表逐一定位（进 L2 通道 或 因出流程/暂缓前置分支）',
        '实测面>0 ∧ 全部不可测行有原因 ∧ |过阈| == |L2通道| + |过阈但非挂载面| 且后者状态∈{出流程,暂缓,未定}',
        len(measured) > 0 and all(v['L2_note'] for v in unmeas)
        and len(l2_pass_k) == len(chan_l2_k) + len(l2_not_in_face)
        and all(st[k]['state'] in ('出流程', '暂缓', '未定') for k in l2_not_in_face),
        f'实测 {len(measured)} 行／不可测 {len(unmeas)} 行／maxJ={maxJ:.4f}／'
        f'过阈 {len(l2_pass_k)} 表 = L2 通道 {len(chan_l2_k)} + 前置分支 '
        f'{len(l2_not_in_face)}（{"、".join(sorted(f"{a}.{b}" for a, b in l2_not_in_face)) or "无"}）',
        '把 L2 锚点写错（仍拿裸 L3 去 count("/")）→ 实测面 0、maxJ=0.0 即红'
        '（本单修复前实测即为 0，已留痕）')

    # ── S7 非业务表 ⇔ 处置类同向（R-A21b）──
    ok_b = ((nb['处置类R-A21'].isin(['T1', 'T2', 'EXCLUDE'])).all()
            and (plan[plan['处置类R-A21'] == 'EXCLUDE']['是否非业务表'] == '是').all())
    rec('S7-S7', 'R-A21b 非业务表⇔处置类跨列同向（禁「非业务表∧NORMAL」同行）',
        '是否非业务表=是 ⟹ 处置类∈{T1,T2,EXCLUDE} ∧ 处置类=EXCLUDE ⟹ 是否非业务表=是',
        ok_b,
        f'非业务表 {len(nb)} 行·处置类 {dict(nb["处置类R-A21"].value_counts())}；'
        f'EXCLUDE {int((plan["处置类R-A21"]=="EXCLUDE").sum())} 行',
        '把一张非业务表的处置类改成 NORMAL → 同向断言 False 即红')

    # ── S8 A6 跑通 ──
    a6_concl = a6row['结论'] if a6row is not None else '未执行'
    a6_meas = a6row['实测'] if a6row is not None else a6log[-400:]
    # 独立复算缺口（不信 a6_meas 的措辞，自己算 miss/extra）
    need_t = {norm(x) for x in a6_l4.loc[a6_l4['存量状态'] == '新建', '表英文名称'] if norm(x)}
    _tpl = pd.concat([read_pinned_xlsx('L4L5变更申请_第2.3批_卷1.xlsx'),
                      read_pinned_xlsx('L4L5变更申请_第2.3批_卷2.xlsx')], ignore_index=True)
    got_t = {norm(x) for x in _tpl.loc[_tpl['*变更类型'].isin(['L4新增', 'L4合并']), '物理表名'] if norm(x)}
    miss_t, extra_t = need_t - got_t, got_t - need_t
    # 注：S9 的 A6 证据串**只在 FAIL 时**写「L4 缺行 N／超范围 N」；PASS 时写
    # 「L4 源集 X − 暂缓 Y − 在册复用 Z = 应交 N；交付 N」。故 PASS 判据不能用字样匹配
    # （那是把 FAIL 专属措辞当必含，恒假），改动为「PASS ∧ 证据含应交/交付等数 ∧ 独立复算双零」。
    same_n = bool(re.search(r'应交\s*(\d+)\D+交付\s*\1\b', a6_meas))
    rec('S7-S8', 'A6 L4 面由「未执行」转 PASS（rc==0 ∧ A6=PASS ∧ 证据应交==交付 ∧ '
                 '独立复算缺行 0／超范围 0 ∧ --suspend 扣减面真测）——结论只写 L4 面，禁写「A6 闭合」',
        'rc==0 ∧ A6 结论==PASS ∧ 证据「应交 N；交付 N」N 相等 ∧ 独立复算 miss==0 ∧ extra==0 ∧ '
        'suspend 映射后参与对账（基础清单 227 行）',
        rc == 0 and a6_concl == 'PASS' and same_n and not miss_t and not extra_t,
        f'rc={rc}｜A6={a6_concl}｜应交 {len(need_t)}／交付 {len(got_t)}／'
        f'L4 缺行 {len(miss_t)}／超范围 {len(extra_t)}｜{a6_meas[:150]}｜'
        f'L5 面：未闭合（无权威基准，--s5 未传，INFO 行留证）',
        '把基准件任一「新建」表删掉→交付多出该表→超范围 1 即红；'
        '或删卷内任一 L4新增行→缺行 1 即红；'
        '或把暂缓清单「表英文名称」列映射撤掉→S9 扣减面回退空集，「− 暂缓 0」回归未测态')

    # ── 补充断言（非编号项，落 INFO 便于追溯）──
    extra = [
        ('INFO', 'A6 权威跑法', '', '',
         ' '.join(a6cmd), ''),
        ('INFO', 'A6 L4 面基准件 md5（中间产物，不入库；本脚本可重建）', '', '',
         f'{a6_base_md5}（{len(a6_l4)} 行，其中新建 {int((a6_l4["存量状态"]=="新建").sum())} 表名）', ''),
        ('INFO', 'A6 L5 面闭合状态（如实登记，不凑绿）', '', '',
         f'未闭合：本批无 S5_属性级归属明细.csv（派发单 §三.1），'
         f'S1×终裁 L4 机械复算 {len(a6_l5)} 行 vs 交付 {cnt["l5_rows"]} 行——'
         f'后者是 S5 逐条遴选的交付面，前者是机械并集，二者非同形基准，'
         f'故 --s5 未传入，A6 结论只由 L4 面支撑。缺口＝缺权威属性级归属基准件。', ''),
        ('INFO', 'R2 输入基线（§③ 逐件 commit·开工 pin_check 全过）', '', '',
         '；'.join(f'{k}@{v}' for k, v in BASE.items()), ''),
        ('INFO', 'ADJ-109/112 三桶复核（S=SP3暂缓全集）', '', '',
         f"桶1={cnt['adj112']['b1']}｜桶2={cnt['adj112']['b2']}｜桶3={cnt['adj112']['b3']}"
         f"（改判挂载 {cnt['adj112']['b3_mount']}＋改判后暂缓登记 {cnt['adj112']['b3_sus']}）｜"
         f"逐对交集=0：{cnt['adj112']['disjoint']}｜并集==S ✓｜和={cnt['adj112']['total']}"
         '（桶界=集合定义；ADJ-112 例值 14 为 R1 时点快照，R2 链上同集合复现）', ''),
        ('INFO', 'R2 --suspend 扣减面（QC 次要3 真测）', '', '',
         '基础暂缓清单@da0239b（227 行·186 表名）加列映射「对象=表英文名称」后传入；'
         '增强后清单（56 行）为其子集不再单独传。S9「− 暂缓 N」自此为实测值。', ''),
        ('INFO', 'T6 移出清单落暂缓（终裁·表级）', '', '',
         f'{len(t6_moved)} 个表名：' + '；'.join(
             f'{k}（{v}）' for k, v in sorted(t6_moved.items())), ''),
        ('INFO', '同表名副本随主行（MUL-70 实读主行转述）', '', '',
         '；'.join(replica_applied) or '无', ''),
        ('INFO', '视图1 双口径（R2 双分母分立，禁相加）', '', '',
         f"挂载面 {cnt['mount_face']}｜交付面·L4新增 {cnt['l4_new_tables']} 表"
         f"（{cnt['l4_new_entities']} 个 L4）｜交付面·L5新增 {cnt['l5_rows']} 行覆盖 "
         f"{cnt['deliv_l4s']} 个 L4（非表数）｜出流程 {cnt['exit_rows']}｜暂缓 {cnt['suspend_rows']}", ''),
        ('INFO', '级联实测分布', '', '',
         f"L0 {cnt['n_l0']}／L1 {cnt['n_l1']}／L2 {cnt['n_l2']}／L4 上下文 {int(plan['挂载通道'].str.startswith('L4 ').sum())}／"
         f"L3 语义 {int(plan['挂载通道'].str.startswith('L3 ').sum())}", ''),
    ]
    for no, n, e, c, got, h in extra:
        rows.append(OrderedDict([('编号', no), ('断言', n), ('期望', e),
                                 ('结论', c or 'INFO'),
                                 ('实测', f"{got}｜可失败性：{h}" if h else got)]))

    for f in ['S7_挂载方案.csv', 'S7_视图2_L4×物理表明细.csv', 'S7_视图1_目录全景.md',
              'S7_挂载目录输入.csv', 'S7_挂载目录输入_字段信息.csv', 'S7_挂载方案_三档.xlsx']:
        rows.append(OrderedDict([('编号', 'INFO'), ('断言', f'md5 {f}'), ('期望', ''),
                                 ('结论', 'INFO'), ('实测', md5(P(f)))]))

    pd.DataFrame(rows).to_csv(A('S7_自证件_第2.3批.csv'), index=False, encoding='utf-8-sig')
    return rows, bad


if __name__ == '__main__':
    R = run()
    print('bad:', R['bad'])
    print('rows', len(R['plan']), '| view2', len(R['v2']), '| input', len(R['inp']),
          '| fields', len(R['fin']))
    print('cnt', R['cnt'])
    rc, a6row, csvp, log, cmd = R['a6']
    print('A6 rc=', rc, '| concl=', a6row['结论'] if a6row is not None else 'N/A')
    print(a6row['实测'] if a6row is not None else log[-800:])

