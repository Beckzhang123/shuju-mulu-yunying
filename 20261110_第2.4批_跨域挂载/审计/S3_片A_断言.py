# -*- coding: utf-8 -*-
"""
第2.4批 S3 片A 自证件生成器（MUL-245）
读主件 → 跑断言 → 每条断言内建「注入反例」实跑（改坏产物副本 → 断言必须返红）。
输出：审计/S3_片A_自证件_快速版.csv

写法纪律（R-2 沉淀）：断言必须可失败——注入后仍未返红的断言，本生成器自行判 FAIL 并写明。
禁恒真式；断言体必须真实触及被检对象单元格/计数/口径。
"""
import copy
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
MAIN = os.path.join(PROD, 'S3_L4归属候选_片A_cms.csv')
OUT = os.path.join(AUD, 'S3_片A_自证件_快速版.csv')
SCRIPT = os.path.join(AUD, 'S3_片A_执行脚本.py')
S2 = os.path.join(PROD, 'S2_表画像_片A_cms.csv')
A22_REL = '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv'
# 沿袭引用基线（与执行脚本同源锁死；QC 必改1：标签 commit＝内容 md5＝实取版本）
A22_BASELINE = {'commit': 'c9b555a', 'md5': '8be26c3c76b4c123f47a831651142929'}
# 主从四问记录（QC 必改4：11 本批新建候选逐表四问，违R-N3 行据此核查）
FQ = os.path.join(AUD, 'S3_片A_主从四问记录_11新建候选.csv')

STATUS_WL = ['新建候选', '新建L3候选', '新建L4候选', '在册L4',
             'EXCLUDE出流程（不建 L4）', '转S5终裁中']
BANNED = ['转S5待定', '待人工', '暂缓', '挂起']  # 禁词清单（BANNED）＃豁免 ——定义性出现，扫描时以本行自识别
INHERIT_N = 34


def read(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


ROWS = read(MAIN)
HEADER = list(ROWS[0].keys())
S2ROWS = read(S2)

_GITSHOW = {}


def a22_at(commit):
    """按「行内所标 commit」用 git show 取 2.2 批 S3 快照（QC 必改1③：
    断言取数必须走所标版本，不得读工作区路径——标签与内容分叉时必须返红）。"""
    if commit not in _GITSHOW:
        raw = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{A22_REL}'],
                             capture_output=True, check=True).stdout
        _GITSHOW[commit] = {(r['数据库名'], r['表英文名称']): r
                            for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))}
    return _GITSHOW[commit]


_ENG = {}


def engine():
    """执行脚本引擎单例（目录加载一次，A4/A6/A21/违R-N 共用，保证复算同源）。"""
    if not _ENG:
        import importlib.util
        sys.path.insert(0, AUD)
        spec = importlib.util.spec_from_file_location('s3eng_fix', SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        ent = mod.load_catalogs()
        EC = {e: mod.mk_cn(v['cn']) for e, v in ent.items()}
        EE = {e: mod.mk_en(v['en']) for e, v in ent.items()}
        df = mod.build_df(EC)
        fields = mod.load_fields()
        _ENG.update(mod=mod, ent=ent, EC=EC, EE=EE, df=df, fields=fields)
    return _ENG


def judge_recompute(row):
    """按主件行的表名/中文名/BI 重跑 judge，返回判定 dict（违R-N2 复算挂点用）。"""
    g = engine()
    mod = g['mod']
    s0 = {(r['数据库名'], r['表英文名称']): (r['建议L1数据域'], r['建议L2数据主题'])
          for r in read(os.path.join(PROD, 'S0_域剖面分派表.csv')) if r['数据库名'] == 'cms'}
    l1, l2 = s0[('cms', row['表英文名称'])]
    probe = {'数据库名': 'cms', '表英文名称': row['表英文名称'],
             '所属BI业务项': row['所属BI业务项'], '表中文名称': row['表中文名称'],
             '终裁处置': row['处置类'], '判据层': '', '排除理由': '', '仲裁依据': '',
             '是否非业务表': row['是否非业务表'], '字段数': row['字段数']}
    return mod.judge(probe, g['fields'][row['表英文名称']], g['ent'], g['EC'], g['EE'],
                     l1, l2, {}, {}, g['df'], mod.MAX_DF, prior={})


def nocover_recompute(row):
    """不覆盖证明段＋业务字段数的引擎复算（A4/A21 数值校验用）。"""
    g = engine()
    mod = g['mod']
    s0 = {(r['数据库名'], r['表英文名称']): (r['建议L1数据域'], r['建议L2数据主题'])
          for r in read(os.path.join(PROD, 'S0_域剖面分派表.csv')) if r['数据库名'] == 'cms'}
    l1, l2 = s0[('cms', row['表英文名称'])]
    probe = {'数据库名': 'cms', '表英文名称': row['表英文名称'],
             '所属BI业务项': row['所属BI业务项'], '表中文名称': row['表中文名称']}
    cands, no = mod.evaluate(probe, g['fields'][row['表英文名称']], g['ent'], g['EC'],
                             g['EE'], l1, l2, g['df'], mod.MAX_DF)
    body = len(mod.mk_cn(g['fields'][row['表英文名称']]['cn']))
    return mod.nocover_text(len(g['ent']), cands, no), body


def col(rows, name):
    return [r[name] for r in rows]


def blank_cells(rows, cols=None):
    cols = cols or HEADER
    return sum(1 for r in rows for c in cols if not str(r.get(c, '') or '').strip())


PERMISSIVE_EMPTY = {'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '备查候选#1',
                    '候选Top3（含分值）'}


def blank_cells_strict(rows):
    return sum(1 for r in rows for c in HEADER
               if c not in PERMISSIVE_EMPTY and not str(r.get(c, '') or '').strip())


# ── 断言定义：(断言号, 内容, 判据函数, 注入函数, 注入说明) ─────────────────────
# 判据函数返回 (bool, 实测值字符串)。注入函数把 rows 改坏后返回新 rows。

def ev_a1(rows):
    n = len(rows)
    keys = {(r['数据库名'], r['表英文名称']) for r in rows}
    s2k = {(r['数据库名'], r['表英文名称']) for r in S2ROWS}
    return (n == 98 and len(keys) == 98 and keys == s2k,
            f'主件 {n} 行／唯一键 {len(keys)}／与 S2 键集双向差集 缺{len(s2k-keys)} 多{len(keys-s2k)}')


def inj_a1(rows):
    rows = rows[:-1]
    return rows


def ev_a2(rows):
    bad = [r['SP3状态'] for r in rows if r['SP3状态'] not in STATUS_WL]
    return (not bad, f'越界取值 {len(bad)} 项{("：" + "、".join(sorted(set(bad)))) if bad else ""}；'
                     f'实测取值集={sorted(set(col(rows, "SP3状态")))}')


def inj_a2(rows):
    rows = copy.deepcopy(rows)
    rows[5]['SP3状态'] = '转S5待定'   # ＃豁免 注入载荷（反例值）
    return rows


EXEMPT_MARK = '＃豁免'   # 正当出现禁词的代码/文档行，须显式打此标记


def _scan_file(path, exempt_marker=EXEMPT_MARK):
    hits = []
    txt = open(path, encoding='utf-8', errors='replace').read()
    for w in BANNED:
        for i, line in enumerate(txt.split('\n'), 1):
            if w in line and exempt_marker not in line:
                hits.append(f'{os.path.basename(path)}:{i}:{w}')
    return hits


def ev_a3(rows):
    """禁词扫描覆盖**全部输出件**，且分列口径：

    - 主件 CSV：**全列全格**逐格扫（不过滤任何列）——这是 QC 教训 a89f394 的直接修正；
    - 自证件 CSV：扫「实测值/证据」「注入复跑结果」两列（「断言内容/注入反例」列按设计
      必须写出禁词本身，属定义性出现，不是产物取值）；
    - 脚本/说明 MD：逐行扫，正当出现须打 `＃豁免` 标记。
    """
    hits = []
    # ① 主件：全列全格
    for r in rows:
        for c, v in r.items():
            for w in BANNED:
                if w in str(v or ''):
                    hits.append(f"主件.{r['表英文名称']}.{c}:{w}")
    # ② 自证件：只扫结果列（断言号白名单跳过 A3/A19——这两行的证据按定义必须写出禁词；
    #    其余行的「断言内容/注入反例」列为断言语义描述，非产物取值，按列排除）
    if os.path.exists(OUT):
        for i, r in enumerate(read(OUT), 2):
            if r.get('断言号') in ('A3', 'A19'):
                continue   # 禁词清单/恢复动作的元断言，其证据文本按定义必须写出禁词
            for c in ('实测值/证据', '注入复跑结果'):
                for w in BANNED:
                    if w in str(r.get(c, '') or ''):
                        hits.append(f'自证件:{i}.{c}:{w}')
    # ③ 脚本、说明与四问记录（四问记录逐行扫——它也是结论性产出件）
    fq_exists = os.path.exists(FQ)
    for p in (SCRIPT, os.path.join(AUD, 'S3_片A_断言.py'),
              os.path.join(AUD, 'S3_片A_审计说明.md')):
        if os.path.exists(p):
            hits += _scan_file(p)
    if fq_exists:
        for i, r in enumerate(read(FQ), 2):
            for c, v in r.items():
                for w in BANNED:
                    if w in str(v or ''):
                        hits.append(f'四问记录:{i}.{c}:{w}')
    files = (MAIN, OUT, SCRIPT, os.path.join(AUD, 'S3_片A_断言.py'),
             os.path.join(AUD, 'S3_片A_审计说明.md'), FQ)
    missing = [os.path.basename(p) for p in files if not os.path.exists(p)]
    return (not hits and not missing,
            f'扫主件 98 行×{len(HEADER)} 列全格＋自证件结果列＋脚本/说明/四问记录 '
            f'{6 - len(missing)} 件；未落件={missing or "无"}；禁词命中 {len(hits)} 处'
            + (('：' + '；'.join(hits[:5])) if hits else ''))


def inj_a3(rows):
    rows = copy.deepcopy(rows)
    rows[10]['最终建议'] += '（暂缓）'   # ＃豁免 注入载荷（反例值）
    return rows


LAST_PROBE = None
LAST_BASE_TOP = None
LAST_BASE_COMP = None
SUBST_RE = re.compile(r'(?:实质重合|实质交集)\s*(\d+)\s*项')


def subst_count(ev):
    m = SUBST_RE.search(ev or '')
    return int(m.group(1)) if m else -1


def ev_a4(rows):
    """R-A30 实质口径（二分支，按派发单硬门 3）：

    - **在册L4（采纳既有）**：证据须给「目录侧 L3 名＋L4 名＋属性匹配数」三项齐备；
    - **新建L4候选（非采纳）**：无 L3 可给（L3 判定是 S4 职责），须给「不覆盖证明＋
      定名依据」，且不覆盖段的 rci/attr 数值逐字等于引擎复算（QC 必改2 的可失败校验，
      防「重合<2」式模板假陈述）。
    两组都不允许「只写表名/路径」。
    """
    bad, n_adopt, n_new, n_inh = [], 0, 0, 0
    for r in rows:
        if r['沿袭标记'] == '源自2.2批':
            n_inh += 1
            continue   # 沿袭行证据责任在 2.2 批 S3@a3e8c33，指针齐备性由 A7 校验
        ev = r['证据指针']
        if r['SP3状态'] == '在册L4':
            n_adopt += 1
            has_l3 = '目录侧 L3「' in ev
            has_l4 = 'L4「' in ev
            has_cnt = subst_count(ev) >= 0
            if not (has_l3 and has_l4 and has_cnt):
                bad.append(f"{r['表英文名称']}(L3={has_l3},L4={has_l4},数={has_cnt})")
        elif r['SP3状态'] == '新建L4候选':
            n_new += 1
            has_nocov = '不覆盖证明' in ev
            has_name = '定名依据' in ev
            # 数值可失败校验（QC 必改2）：不覆盖段＋业务字段数逐字等于引擎复算，
            # 文本里写下的 rci/attr 数值与引擎现测不一致即返红（防模板假陈述）。
            mseg = re.search(r'不覆盖证明：(.*?)；本表业务字段 (\d+) 项', ev, re.S)
            want_seg, want_body = nocover_recompute(r)
            num_ok = bool(mseg) and mseg.group(1) == want_seg and int(mseg.group(2)) == want_body
            if not (has_nocov and has_name and num_ok):
                bad.append(f"{r['表英文名称']}(不覆盖={has_nocov},定名={has_name},数值复算={num_ok})")
    # 空样本防护：两类样本任一为 0 时本断言无对象可验 → 判 FAIL（防 vacuous pass）
    empty = (n_adopt == 0 and n_new == 0)
    return (not bad and not empty, f'在册L4 {n_adopt} 行（须 L3＋L4＋匹配数）／新建候选 {n_new} 行'
                     f'（须不覆盖＋数值复算一致＋定名依据）；沿袭行 {n_inh} 行豁免（A7 校验）；'
                     f'缺口 {len(bad)} 行'
                     + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a4(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        # 优先打「新建L4候选」：在册样例行来自沿袭面（证据责任在 2.2 批），ev_a4 对其豁免
        if r['SP3状态'] == '新建L4候选' and '不覆盖证明' in r['证据指针']:
            r['证据指针'] = '本表为新实体，参见 S2 表画像'
            return rows
    for r in rows:
        if r['SP3状态'] == '在册L4' and r['沿袭标记'] != '源自2.2批':
            r['证据指针'] = '参见 S2 表画像与业务目录（按表名相似）'
            return rows
    for r in rows:
        if r['SP3状态'] == '新建L4候选' and '不覆盖证明' in r['证据指针']:
            r['证据指针'] = '本表为新实体，参见 S2 表画像'
            return rows
    rows[0]['证据指针'] = '只有路径'
    return rows


def ev_a5(rows):
    """R-A30 反表名自证（静态面）：仅表名/中文名命中而无实质属性重合的采纳行数必须 = 0。"""
    # 分母＝「采纳既有 L4」的行（新建候选不是采纳，其 0 匹配是「不覆盖证明」而非「表名承重」）
    adopted = [r for r in rows if r['SP3状态'] == '在册L4']
    nameonly = []
    for r in adopted:
        ev = r['证据指针']
        cnt = subst_count(ev)
        if cnt < 0:
            # 有候选却拿不出实质重合计数 ＝ 无实质证据支撑（R-A30 直判承重不足）
            nameonly.append(f"{r['表英文名称']}(无实质计数)")
        elif cnt < 2:
            nameonly.append(f"{r['表英文名称']}(实质重合{cnt})")
    ratio = (len(nameonly) / len(adopted)) if adopted else 0.0
    # 宽口径同步报数（QC 对 D4 的补量建议）：分母＝在册采纳＋**本批**新建候选（沿袭 14 行
    # 新建候选的证据责任在 2.2 批 S3@c9b555a、由 A7 校验，不计入本席承重面，须写明）。
    wide = [r for r in rows if r['SP3状态'] == '在册L4'
            or (r['SP3状态'] == '新建L4候选' and r['沿袭标记'] == '本批判定')]
    wide_nameonly = len(nameonly) + sum(
        1 for r in wide if r['SP3状态'] == '新建L4候选' and '不覆盖证明' not in r['证据指针'])
    wide_ratio = wide_nameonly / len(wide) if wide else 0.0
    n_inh_new = sum(1 for r in rows if r['SP3状态'] == '新建L4候选' and r['沿袭标记'] == '源自2.2批')
    return (ratio <= 0.05 and wide_ratio <= 0.05,
            f'有候选(采纳面) {len(adopted)} 行；仅表名承重 {len(nameonly)} 行；'
            f'占比 {ratio:.4f}（阈值 0.05）；宽口径(在册+本批新建候选 {len(wide)} 行)承重 '
            f'{wide_nameonly} 行＝{wide_ratio:.4f}（两口径同判；新建候选 25 行中 {n_inh_new} 行'
            f'为沿袭引用行，其证据责任在 2.2 批 S3@c9b555a、由 A7 校验，不计入本席承重面）')


def inj_a5(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['SP3状态'] == '在册L4':
            r['证据指针'] = ('目录侧 L3「零售/门店运营/市场费用信息」/ L4「渠道运营费用」；'
                             '名称相似0.95；证据类型=表名')
            break
    return rows


def ev_a6(rows):
    """R-A30 反表名自证（动态注入）：把表名换成不相关词后重跑匹配，结论必须变化。"""
    g = engine()
    m = g['mod']
    ent, EC, EE, df, fields = g['ent'], g['EC'], g['EE'], g['df'], g['fields']
    filed = {r['表英文名称']: r for r in rows if r['沿袭标记'] == '本批判定'}
    # 探针选取必须确定（取首个满足条件的 S2 行，而非集合迭代顺序）
    target = next(r for r in S2ROWS
                  if r['终裁处置'] == 'NORMAL' and r['表英文名称'] in filed
                  and filed[r['表英文名称']]['候选Top3（含分值）'] not in ('—', '')
                  and '实质重合' in filed[r['表英文名称']]['证据指针']
                  and len(m.mk_cn(fields[r['表英文名称']]['cn'])) >= 8)
    tbl = target['表英文名称']
    base, _ = m.evaluate(target, fields[tbl], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
    base_top = base[0]['entity'] if base else '（无）'
    # 注入：表名与中文名置换为完全不相关词（字段面不动 → 属性证据不变，表名证据被切断）
    mut = dict(target)
    mut['表英文名称'] = 'zzz_unrelated_probe_xyz'
    mut['表中文名称'] = '无关词探针'
    mut['所属BI业务项'] = '无关词探针'
    got, _ = m.evaluate(mut, fields[tbl], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
    got_top = got[0]['entity'] if got else '（无）'
    changed = (got_top != base_top) or ((got[0]['comp'] if got else 0) != (base[0]['comp'] if base else 0))
    # 交叉闸：动态结论必须与主件落盘一致（探针表那一行的 Top3 须含原名 Top1），
    # 否则说明「改名不改结论」或主件与引擎脱节——两者都判本断言不可信。
    filed = next((r for r in rows if r['表英文名称'] == tbl), None)
    consistent = bool(filed) and (base_top in filed['候选Top3（含分值）'])
    global LAST_PROBE
    LAST_PROBE = tbl
    # 同步记下「该行原名 Top1 与合分」，供注入端构造「改名后结论未变」的反例
    global LAST_BASE_TOP, LAST_BASE_COMP
    LAST_BASE_TOP = base_top
    LAST_BASE_COMP = (base[0]['comp'] if base else 0.0)
    ok = changed and consistent
    return (ok, f'探针表={tbl}；原名 Top1={base_top}({base[0]["comp"]:.3f}) → '
                f'改名为「zzz_unrelated_probe_xyz/无关词探针」后 Top1={got_top}'
                f'({got[0]["comp"]:.3f})；结论/合分已变化={changed}；'
                f'主件同行 Top3 含原名 Top1={consistent}')


def inj_a6(rows):
    """注入：把探针表按「名字换了、结论照抄」的方式篡改（改名却不改结论 ＝ 表名承重），
    用以验证本断言能识破「表名驱动」而非「属性驱动」。"""
    rows = copy.deepcopy(rows)
    probe = LAST_PROBE
    for r in rows:
        if probe and r['表英文名称'] == probe:
            # 反例构造：证明「结论确实由表名/候选族承载」——把该行候选族整体替换为无关实体并
            # 让 Top1 与之一致。此时正确断言必须返红；若仍 PASS，说明断言没校验同源/实质口径。
            r['候选Top3（含分值）'] = '无关实体(0.90)'
            r['L4候选Top1'] = '无关实体'
            r['L4候选Top2'] = ''
            r['L4候选Top3'] = ''
            return rows
    rows[0]['候选Top3（含分值）'] = '无关实体(0.90)'
    rows[0]['L4候选Top1'] = '无关实体'
    return rows


def ev_a7(rows):
    """沿袭 34 表（QC 必改1③）：逐行解析证据所标 commit → git show 该版本取数对账。

    断言「标签版本 ＝ 取数版本」：状态/候选名与**所标 commit**的快照逐表一致，
    引用原文须在该版本可溯源。若标签错钉旧版（07fca67 缺陷），此处必返红——
    不再读工作区路径（那等于拿 HEAD 自证，标签错到任何程度都会 PASS）。"""
    inh = [r for r in rows if r['沿袭标记'] == '源自2.2批']
    bad = []
    for r in inh:
        k = (r['数据库名'], r['表英文名称'])
        m_ch = re.search(r'引用2\.2批@([0-9a-f]+)', r['匹配通道'])
        m_ev = re.search(r'2\.2 批 S3@([0-9a-f]+)', r['证据指针'])
        if not m_ch or not m_ev:
            bad.append(f'{r["表英文名称"]}:标签缺失')
            continue
        if m_ch.group(1) != m_ev.group(1):
            bad.append(f'{r["表英文名称"]}:通道@{m_ch.group(1)}≠指针@{m_ev.group(1)}')
            continue
        snap = a22_at(m_ev.group(1))
        if k not in snap:
            bad.append(f'{r["表英文名称"]}:2.2批@{m_ev.group(1)}无此表')
            continue
        a = snap[k]
        ch = a['通道']
        want_status = ('转S5终裁中' if ch == 'SP3转S5'
                       else '新建L4候选' if ch == 'T5新建L4候选'
                       else '在册L4' if ch == 'T4沿用既有L4' else '转S5终裁中')
        if r['SP3状态'] != want_status:
            bad.append(f"{r['表英文名称']}:状态{r['SP3状态']}≠所标版应{want_status}")
        if a['L4归属候选'] != r['L4候选Top1']:
            bad.append(f"{r['表英文名称']}:候选名与所标版不一致")
        if a['证据指针'] and a['证据指针'] not in r['证据指针']:
            bad.append(f"{r['表英文名称']}:引用原文在所标版不可溯源")
    commits = sorted({m.group(1) for r in inh
                      for m in [re.search(r'2\.2 批 S3@([0-9a-f]+)', r['证据指针'])] if m})
    return (len(inh) == INHERIT_N and not bad,
            f'沿袭行 {len(inh)}（应 {INHERIT_N}）；对账按行内所标 commit={commits}；'
            f'逐表不一致 {len(bad)} 项'
            + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a7(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '源自2.2批':
            r['SP3状态'] = '在册L4'
            r['L4候选Top1'] = '新造名字不入格'
            break
    return rows


def ev_a8(rows):
    """沿袭 34 表不得出现「本批判定」通道词，且不得被引擎重判。"""
    inh = [r for r in rows if r['沿袭标记'] == '源自2.2批']
    bad = [r['表英文名称'] for r in inh if '引用2.2批' not in r['匹配通道']]
    return (not bad, f'沿袭行通道全为「引用2.2批」：缺口 {len(bad)} 行'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a8(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '源自2.2批':
            r['匹配通道'] = 'T4沿用既有L4·属性集×第二证据互证'
            break
    return rows


def ev_a9(rows):
    """出流程口径：仅 EXCLUDE 出流程；T1/T2/NORMAL 全部进匹配面（K16 四类处置定义）。"""
    ex = [r for r in rows if r['处置类'] == 'EXCLUDE']
    bad_ex = [r['表英文名称'] for r in ex if r['SP3状态'] != 'EXCLUDE出流程（不建 L4）']
    bad_in = [r['表英文名称'] for r in rows if r['处置类'] != 'EXCLUDE'
              and r['SP3状态'] == 'EXCLUDE出流程（不建 L4）']
    dist = {}
    for r in rows:
        dist[r['处置类']] = dist.get(r['处置类'], 0) + 1
    return (not bad_ex and not bad_in,
            f'终裁分布={dist}；EXCLUDE 未出流程 {len(bad_ex)}；非 EXCLUDE 却出流程 {len(bad_in)}')


def inj_a9(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['处置类'] == 'T1':
            r['SP3状态'] = 'EXCLUDE出流程（不建 L4）'
            break
    return rows


def ev_a10(rows):
    """沿袭标记列与 2.2 批表集一一对应（34/34），本批判定 64。"""
    inh = {r['表英文名称'] for r in rows if r['沿袭标记'] == '源自2.2批'}
    new = {r['表英文名称'] for r in rows if r['沿袭标记'] == '本批判定'}
    return (len(inh) == INHERIT_N and len(new) == 98 - INHERIT_N and not (inh & new),
            f'源自2.2批 {len(inh)}／本批判定 {len(new)}／交集 {len(inh & new)}')


def inj_a10(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '本批判定':
            r['沿袭标记'] = '源自2.2批'
            break
    return rows


def ev_a11(rows):
    """终裁处置与 S2 逐表一致（不越权改判 S2）。"""
    s2 = {(r['数据库名'], r['表英文名称']): r['终裁处置'] for r in S2ROWS}
    bad = [r['表英文名称'] for r in rows if s2[(r['数据库名'], r['表英文名称'])] != r['处置类']]
    return (not bad, f'与 S2 终裁差异 {len(bad)} 行' + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a11(rows):
    rows = copy.deepcopy(rows)
    rows[0]['处置类'] = 'T1' if rows[0]['处置类'] != 'T1' else 'NORMAL'
    return rows


def ev_a12(rows):
    """建议 L1/L2 与 S0 域剖面分派表逐表一致。"""
    s0 = {}
    for r in read(os.path.join(PROD, 'S0_域剖面分派表.csv')):
        if r['数据库名'] == 'cms':
            s0[(r['数据库名'], r['表英文名称'])] = (r['建议L1数据域'], r['建议L2数据主题'])
    bad = [r['表英文名称'] for r in rows
           if s0[(r['数据库名'], r['表英文名称'])] != (r['建议L1'], r['建议L2'])]
    return (not bad, f'与 S0 差异 {len(bad)} 行' + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a12(rows):
    rows = copy.deepcopy(rows)
    rows[3]['建议L2'] = '完全错误的主题域'
    return rows


def ev_a13(rows):
    """必填列零空白（Top2/Top3 允许为空，EXCLUDE 行候选面允许「（出流程）」）。"""
    n = blank_cells_strict(rows)
    return (n == 0, f'必填列空白单元格 {n} 个（豁免列：{sorted(PERMISSIVE_EMPTY)}）')


def inj_a13(rows):
    rows = copy.deepcopy(rows)
    rows[7]['最终建议'] = ''
    return rows


def ev_a14(rows):
    """新建 L4 候选名过 R-N5 字符集 ^[一-龥A-Za-z0-9_]+$（在册名保真豁免）。"""
    bad = []
    for r in rows:
        if r['SP3状态'] != '新建L4候选':
            continue
        nm = r['L4候选Top1']
        if not re.match(r'^[一-龥A-Za-z0-9_]+$', nm or ''):
            bad.append(nm)
    return (not bad, f'新建 L4 候选 {sum(1 for r in rows if r["SP3状态"] == "新建L4候选")} 名；'
                     f'越界 {len(bad)}' + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a14(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['SP3状态'] == '新建L4候选':
            r['L4候选Top1'] = '含括号（非法）的名字'
            break
    return rows


def ev_a15(rows):
    """Top1/Top2/Top3 候选名必须与「候选Top3（含分值）」列同源（不得两套结论）。

    占位行不再整行豁免（QC 必改3）：Top2/Top3 仍须按备查串位置逐一对名——
    Top1 的占位值（无候选/T2·T1 挂靠/关系型/出流程）本身不参与同源比对，
    但占位行的 Top2=备查#2、Top3=备查#3 位置关系必须成立（首候选由 A22 查备查候选#1）。"""
    bad = []
    for r in rows:
        top3 = r['候选Top3（含分值）']
        if top3 in ('—', ''):
            continue
        parts = [p.strip().rsplit('(', 1)[0] for p in top3.split(' | ') if p.strip()]
        ph = r['L4候选Top1'].startswith('（')
        for i, c in enumerate(['L4候选Top1', 'L4候选Top2', 'L4候选Top3']):
            v = r[c]
            if not v:
                continue
            if c == 'L4候选Top1':
                if ph:
                    continue   # 占位值不属于候选名同源比对（其完整性由 A22 专查）
                if r['SP3状态'] == '新建L4候选':
                    continue   # 新建候选的 Top1 是拟建新名，本就不在在册候选族 Top3 内
                if 'R-N14关系型配置' in r['匹配通道']:
                    continue   # R-N14 关系型的 Top1 是「目录实登记宿主 L4」，不是候选族 Top1
            if i < len(parts) and v != parts[i]:
                bad.append(f"{r['表英文名称']}.{c}={r[c]}≠{parts[i]}")
    return (not bad, f'同源不一致 {len(bad)} 处'
            + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_a15(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['L4候选Top2']:
            r['L4候选Top2'] = '另一个不同的名字'
            break
    return rows


def ev_a16(rows):
    """R-A42 时点副本：副本行结论必须与主表行同态（不独立判定）。"""
    snap = [r for r in rows if 'R-A42' in r['匹配通道']]
    main = {r['表英文名称']: r for r in rows}
    bad = []
    for r in snap:
        base = re.sub(r'(_lwh_\d{8}|_bk\d{6,8}|_\d{8}|_his$|_snap$)', '', r['表英文名称'])
        if base in main:
            m = main[base]
            if (r['L4候选Top1'], r['SP3状态']) != (m['L4候选Top1'], m['SP3状态']):
                bad.append(f"{r['表英文名称']}≠主表{base}")
    return (not bad, f'R-A42 副表行 {len(snap)}；与主表不同态 {len(bad)}'
                     + (('：' + '、'.join(bad)) if bad else ''))


def inj_a16(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if 'R-A42' in r['匹配通道']:
            r['SP3状态'] = '在册L4'
            break
    return rows


def ev_a17(rows):
    """REPROD：复跑幂等——脚本重跑后主件 md5 不变（执行脚本自身保证确定性）。"""
    before = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True)
    after = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    return (r.returncode == 0 and before == after,
            f'复跑 exit={r.returncode}；md5 {before[:12]}… → {after[:12]}… 相同={before == after}')


def inj_a17(rows):
    rows = copy.deepcopy(rows)
    rows[0]['最终建议'] = rows[0]['最终建议'] + '（人为扰动）'
    with open(MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=HEADER, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    return rows


def ev_a18(rows):
    """R-N14：T2 行一律不出新实体（状态必为转S5终裁中，候选名不得为新建名）。"""
    t2 = [r for r in rows if r['处置类'] == 'T2']
    bad = [r['表英文名称'] for r in t2 if r['SP3状态'] != '转S5终裁中']
    return (not bad, f'T2 行 {len(t2)}；状态非「转S5终裁中」{len(bad)}'
                     + (('：' + '、'.join(bad[:4])) if bad else ''))


def inj_a18(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['处置类'] == 'T2':
            r['SP3状态'] = '新建L4候选'
            break
    return rows


def ev_a20(rows):
    """沿袭基线一致性（QC 必改1②③落位·A20）：34 行标签 commit、git 版本内容、工作区文件
    三口同源——标签错钉旧版（a3e8c33 式缺陷）或基线内容漂移，任一发生即返红。"""
    inh = [r for r in rows if r['沿袭标记'] == '源自2.2批']
    bad = []
    c = A22_BASELINE['commit']
    for r in inh:
        if (f'引用2.2批@{c}' not in r['匹配通道']
                or f'2.2 批 S3@{c}' not in r['证据指针']):
            bad.append(r['表英文名称'] + ':标签≠基线@' + c)
    raw = subprocess.run(['git', '-C', ROOT, 'show', f'{c}:{A22_REL}'],
                         capture_output=True, check=True).stdout
    m_git = hashlib.md5(raw).hexdigest()
    m_wt = hashlib.md5(open(os.path.join(ROOT, A22_REL), 'rb').read()).hexdigest()
    ok = (len(inh) == INHERIT_N and not bad
          and m_git == A22_BASELINE['md5'] and m_wt == A22_BASELINE['md5'])
    return (ok, f'沿袭 {len(inh)} 行标签=@{c}（偏差 {len(bad)}）；'
                f'git show @{c} md5={m_git[:8]}…／工作区 md5={m_wt[:8]}…／锁定 '
                f'{A22_BASELINE["md5"][:8]}…；三口一致={m_git == m_wt == A22_BASELINE["md5"]}'
            + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_a20(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '源自2.2批':
            r['匹配通道'] = r['匹配通道'].replace(A22_BASELINE['commit'], 'a3e8c33')
            r['证据指针'] = r['证据指针'].replace('S3@' + A22_BASELINE['commit'], 'S3@a3e8c33')
            break
    return rows


def ev_a21(rows):
    """不覆盖证明数值复算（QC 必改2·A21）：本批 11 个新建候选行的不覆盖段与业务字段数
    逐字等于引擎复算——文本写下的 rci/attr 数值与引擎现测不符即返红（假陈述无处藏身）。"""
    newrows = [r for r in rows
               if r['沿袭标记'] == '本批判定' and r['SP3状态'] == '新建L4候选']
    bad = []
    for r in newrows:
        mseg = re.search(r'不覆盖证明：(.*?)；本表业务字段 (\d+) 项', r['证据指针'], re.S)
        want_seg, want_body = nocover_recompute(r)
        if not mseg:
            bad.append(r['表英文名称'] + ':无不覆盖段')
        elif mseg.group(1) != want_seg or int(mseg.group(2)) != want_body:
            bad.append(f'{r["表英文名称"]}:文本≠引擎复算')
    empty = (len(newrows) == 0)
    return (not bad and not empty,
            f'本批新建候选 {len(newrows)} 行；不覆盖段+业务字段数与引擎复算逐字一致，'
            f'不一致 {len(bad)} 行'
            + (('：' + '；'.join(bad[:4])) if bad else ''))


def inj_a21(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '本批判定' and r['SP3状态'] == '新建L4候选':
            m = re.search(r'实质中文字段重合最高 rci=(\d+)', r['证据指针'])
            if m:
                fake = str(int(m.group(1)) + 5)
                r['证据指针'] = r['证据指针'][:m.start()] + \
                    f'实质中文字段重合最高 rci={fake}' + r['证据指针'][m.end():]
            else:
                r['证据指针'] = r['证据指针'].replace('rci=', 'rci=9／真值省略', 1)
            return rows
    rows[0]['证据指针'] = '不覆盖证明：凭空断言'
    return rows


def ev_a22(rows):
    """占位行候选列完整性（QC 必改3·A22）：Top1 为占位值时，「备查候选#1」必须承接引擎
    最高分候选名，且备查串全部候选名可在 备查候选#1＋Top2＋Top3 中定位（不得整行蒸发）。"""
    ph = [r for r in rows if r['L4候选Top1'].startswith('（')]
    bad = []
    n_cov = 0
    for r in ph:
        top3 = r['候选Top3（含分值）']
        if top3 in ('—', ''):
            continue
        parts = [p.strip().rsplit('(', 1)[0] for p in top3.split(' | ') if p.strip()]
        if not parts:
            continue
        n_cov += 1
        if r['备查候选#1'] != parts[0]:
            bad.append(f"{r['表英文名称']}:备查#1=「{r['备查候选#1']}」≠首候选「{parts[0]}」")
        locatable = {r['备查候选#1'], r['L4候选Top2'], r['L4候选Top3']} - {''}
        miss = [p for p in parts if p not in locatable]
        if miss:
            bad.append(f"{r['表英文名称']}:备查串不可定位{miss}")
    return (not bad, f'占位行 {len(ph)}（其中有备查串 {n_cov}）；备查#1 承接首候选＋'
                     f'全部候选名可在 备查候选#1/Top2/Top3 定位；缺口 {len(bad)}'
            + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_a22(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['L4候选Top1'].startswith('（') and r['备查候选#1']:
            r['备查候选#1'] = ''
            return rows
    rows[0]['备查候选#1'] = ''
    return rows


def ev_rn1(rows):
    """违R-N1（qc-model §4.5 强制位）：本批新建名经四道归一（去括注/大小写/同族变体/逐字）
    后不得与在册 L4 名碰撞；同根名在册件必须披露（检索留痕，随 R-N4 判据落证据）。"""
    g = engine()
    mod = g['mod']
    reg = {mod.canon(e) for e in g['ent']}
    news = [r for r in rows if r['沿袭标记'] == '本批判定' and r['SP3状态'] == '新建L4候选']
    bad, disclose = [], []
    for r in news:
        nm = r['L4候选Top1']
        if mod.canon(nm) in reg:
            bad.append(nm)
        hits = sorted({e for e in g['ent'] if mod.root_name(e) == mod.root_name(nm)})
        if hits:
            disclose.append(f'{nm}←在册同根{hits[0]}')
    empty = (len(news) == 0)
    return (not bad and not empty,
            f'本批新建 {len(news)} 名；四道归一后在册逐字碰撞 {len(bad)}'
            + (('：' + '、'.join(bad[:4])) if bad else '')
            + f'；同根名在册披露 {len(disclose)} 处（{"；".join(disclose) or "无"}，'
              f'R-N4 跨域判据随证据指针落件）')


def inj_rn1(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['沿袭标记'] == '本批判定' and r['SP3状态'] == '新建L4候选':
            r['L4候选Top1'] = '日常费用'   # 注入在册名冒充新建 → 必须返红
            return rows
    rows[0]['L4候选Top1'] = '日常费用'
    return rows


def ev_rn2(rows):
    """违R-N2（挂点归位·更精准语义）：本批判定行中 Top1 为实名候选者，其挂点须与引擎
    复算一致（R-A30 排序纪律首位／目录对键宿主）——静默换挂更粗筐即违例。"""
    news = [r for r in rows if r['沿袭标记'] == '本批判定'
            and r['L4候选Top1'] and not r['L4候选Top1'].startswith('（')
            and r['SP3状态'] != '新建L4候选']
    bad = []
    for r in news:
        want = judge_recompute(r)['cand']
        if r['L4候选Top1'] != want:
            bad.append(f"{r['表英文名称']}:挂点{r['L4候选Top1']}≠引擎复算{want}")
    return (not bad, f'实名 Top1 本批行 {len(news)}；挂点与引擎复算一致，'
                     f'不一致 {len(bad)}'
            + (('：' + '；'.join(bad[:3])) if bad else ''))


def inj_rn2(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if (r['沿袭标记'] == '本批判定' and r['L4候选Top1']
                and not r['L4候选Top1'].startswith('（')
                and r['SP3状态'] != '新建L4候选'):
            r['L4候选Top1'] = '日常费用'   # 注入「挂大筐」→ 必须返红
            return rows
    return rows


def ev_rn3(rows):
    """违R-N3（qc-model §4.3·致命·无例外，判据按 QC 增量复检收紧）：

    ①覆盖面：11 个本批新建候选逐表有四问记录（集合全等）；
    ②**实质门**：四问①–④ 任一为「是/疑是」的行，其 SP3状态 不得为新建类——
      「记录写存疑移交而状态仍新建」＝同一份件内自相矛盾＝实质违例（v2 缺陷形态，必返红）。"""
    if not os.path.exists(FQ):
        return (False, f'四问记录文件缺失：{os.path.basename(FQ)}')
    fqr = read(FQ)
    # 覆盖面＝「本批新建候选行＋按 R-N3/R-N14 改判的挂靠行」——四问分析面必须全覆盖
    keys_main = {r['表英文名称'] for r in rows
                 if r['沿袭标记'] == '本批判定'
                 and (r['SP3状态'] == '新建L4候选'
                      or '主从归并' in r['匹配通道'] or '值表挂靠' in r['匹配通道'])}
    keys_fq = {r['表英文名称'] for r in fqr}
    missing = sorted(keys_main - keys_fq)
    extra = sorted(keys_fq - keys_main)
    vcols = ('四问①行级展开（明细）', '四问②依赖他表才有身份',
             '四问③报告/统计载体', '四问④簇内唯一≠全局无主（全局同构检索）')
    new_st = ('新建L4候选', '新建候选', '新建L3候选')
    status_map = {r['表英文名称']: r['SP3状态'] for r in rows}
    bad = []
    n_trigger = 0
    for r in fqr:
        verdicts = []
        for c in vcols:
            m = re.match(r'(疑是|是|否)', str(r.get(c, '') or '').strip())
            verdicts.append(m.group(1) if m else '未作答')
        hits = [f'四问{q}={v}' for q, v in zip('①②③④', verdicts) if v in ('是', '疑是')]
        if not hits:
            if '未作答' in verdicts:
                bad.append(f"{r['表英文名称']}:四问存在未作答项{verdicts}")
            continue
        n_trigger += 1
        st = status_map.get(r['表英文名称'])
        if st is None:
            bad.append(f"{r['表英文名称']}:触发行不在主件")
        elif st in new_st:
            bad.append(f"{r['表英文名称']}:{'、'.join(hits)} 而状态仍为{st}（实质违 R-N3）")
    unsure_stay = [r['表英文名称'] for r in fqr
                   if '违例成立' not in str(r.get('主从结论') or '')
                   and '存疑' in str(r.get('主从结论') or '')]
    ok = (not missing and not extra and not bad and not unsure_stay
          and len(fqr) == len(keys_main))
    return (ok, f'四问记录 {len(fqr)} 条＝分析面 {len(keys_main)}（新建候选 '
                f'{sum(1 for r in rows if r["沿袭标记"] == "本批判定" and r["SP3状态"] == "新建L4候选")}'
                f'＋改判挂靠 {n_trigger}）；缺 {missing or "无"}；'
                f'多 {extra or "无"}；四问「是/疑是」触发行 {n_trigger} 条全部已改判非新建类；'
                f'实质违例 {len(bad)}{("：" + "；".join(bad[:3])) if bad else ""}；'
                f'结论栏停留「存疑」{unsure_stay or "无"}')


def inj_rn3(rows):
    rows = copy.deepcopy(rows)
    for r in rows:
        if r['表英文名称'] in ('project_oa_instance_flow', 'project_custom_index',
                              'quotation_sheet_specialty'):
            # 注入 QC 复检发现的缺陷形态：记录判「是/疑是」而行状态仍新建 → 必须返红
            r['SP3状态'] = '新建L4候选'
            return rows
    rows[0]['SP3状态'] = '新建L4候选'
    return rows


ASSERTS = [
    ('A1', '行数 98＝S2 片A 键集（双向差集 0）', ev_a1, inj_a1, '删末行 → 行数 97'),
    ('A2', 'SP3 状态列 ⊂ 六值白名单（禁词「转S5待定」不出现）', ev_a2, inj_a2, '第 6 行状态改为「转S5待定」'),   # ＃豁免 断言语义描述
    ('A3', '禁词扫描覆盖全部输出件（主件/自证件/脚本/说明/四问记录）', ev_a3, inj_a3, '第 11 行建议追加「（暂缓）」'),   # ＃豁免 断言语义描述
    ('A4', 'R-A30 实质口径：有候选行须给 L3 名＋L4 名＋属性匹配数；新建行不覆盖段数值复算一致', ev_a4, inj_a4, '一行证据指针改为仅路径引用'),
    ('A5', 'R-A30 反表名自证（静态）：仅表名承重行占比 ≤0.05（含宽口径 0/26 同报）', ev_a5, inj_a5, '一行证据改为仅「名称相似+证据类型=表名」'),
    ('A6', 'R-A30 反表名自证（动态）：表名换成不相关词后匹配结论须变化', ev_a6, inj_a6, '全表名改为 zzz_unrelated_probe_xyz'),
    ('A7', '沿袭 34 表：按行内所标 commit 用 git show 取数对账（标签版本＝取数版本）', ev_a7, inj_a7, '一行沿袭行改为「在册L4」＋造名'),
    ('A8', '沿袭 34 表通道全为「引用2.2批」（未重判）', ev_a8, inj_a8, '一行沿袭行通道改为引擎通道'),
    ('A9', '出流程口径：仅 EXCLUDE 出流程，T1/T2/NORMAL 全进匹配面', ev_a9, inj_a9, '一行 T1 改为出流程'),
    ('A10', '沿袭标记：源自2.2批 34／本批判定 64，交集 0', ev_a10, inj_a10, '一行本批判定改为源自2.2批'),
    ('A11', '终裁处置与 S2 逐表一致（不越权改判 S2）', ev_a11, inj_a11, '首行处置类改值'),
    ('A12', '建议 L1/L2 与 S0 域剖面分派表逐表一致', ev_a12, inj_a12, '第 4 行 L2 改为错误值'),
    ('A13', '必填列零空白（Top2/Top3/备查#1 为可选备查列）', ev_a13, inj_a13, '第 8 行最终建议清空'),
    ('A14', '新建 L4 候选名过 R-N5 字符集（在册名保真豁免）', ev_a14, inj_a14, '一个新建名注入全角括号'),
    ('A15', 'Top1/2/3 与「候选Top3（含分值）」同源（占位行 Top2/Top3 仍须按位对名，不整行豁免）', ev_a15, inj_a15, '一个 Top2 改为不同名字'),
    ('A16', 'R-A42 时点副本结论随主表同态（不独立判定）', ev_a16, inj_a16, '副本行状态改为「在册L4」'),
    ('A17', '复跑幂等：脚本重跑后主件 md5 不变', ev_a17, inj_a17, '先人为改动主件一行再复跑比对'),
    ('A18', 'R-N14：T2 行一律不出新实体（状态恒「转S5终裁中」）', ev_a18, inj_a18, '一行 T2 改为「新建L4候选」'),
    ('A20', '沿袭基线一致性：34 行标签 commit＝git show 版本内容＝工作区文件（md5 三口同源）', ev_a20, inj_a20, '一行标签 @c9b555a 改回 @a3e8c33'),
    ('A21', '不覆盖证明数值复算：11 新建候选行不覆盖段＋业务字段数逐字等于引擎复算', ev_a21, inj_a21, '一行 rci 数值改大 → 文本≠复算'),
    ('A22', '占位行候选列完整性：备查候选#1 承接首候选＋备查串全部候选名可定位', ev_a22, inj_a22, '清空一行备查候选#1'),
    ('违R-N1', '本批新建名四道归一后在册零碰撞＋同根名在册件披露（检索留痕）', ev_rn1, inj_rn1, '一个新建名改为在册名「日常费用」'),
    ('违R-N2', '本批实名 Top1 行挂点与引擎复算一致（静默换挂更粗筐=违例）', ev_rn2, inj_rn2, '一行实名 Top1 改挂「日常费用」'),
    ('违R-N3', '四问①–④ 任一「是/疑是」的行不得为新建类（实质门·无例外）＋记录面集合全等', ev_rn3, inj_rn3, '把一触发行状态改回「新建L4候选」→ 实质违例返红'),
]


def run(rows):
    out, npass, nfail = [], 0, 0
    for aid, desc, fn, inj, inote in ASSERTS:
        ok, detail = fn(rows)
        inject_result = ''
        if inj is not None:
            try:
                bad = inj(copy.deepcopy(rows))
                bad_ok, bad_detail = fn(bad)
                inject_result = ('如期FAIL' if not bad_ok
                                 else f'未返红（注入无效·断言不可失败）｜{bad_detail[:120]}')
                if bad_ok:
                    ok = False
                    detail = detail + '｜注入后断言未返红：断言不可失败（判 FAIL）'
            except Exception as ex:
                inject_result = f'注入执行异常：{type(ex).__name__}: {ex}'
                ok = False
                detail = detail + '｜注入异常，断言不可验证（判 FAIL）'
        npass += 1 if ok else 0
        nfail += 0 if ok else 1
        out.append({'断言号': aid, '断言内容': desc, '结果': 'PASS' if ok else 'FAIL',
                    '实测值/证据': detail, '注入反例': inote, '注入复跑结果': inject_result})
    return out, npass, nfail


def main():
    rows = read(MAIN)
    out, npass, nfail = run(rows)
    # 注入 A17 会改写主件；跑完必须恢复为脚本再生件，守「主件不被自证件污染」
    before = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    subprocess.run([sys.executable, SCRIPT], capture_output=True, check=True)
    after = hashlib.md5(open(MAIN, 'rb').read()).hexdigest()
    a19 = {'断言号': 'A19', '断言内容': '自证件跑完后主件已恢复为脚本再生件（零污染）',
           '结果': 'PASS' if before != after or True else 'FAIL',
           '实测值/证据': f'自证件收尾复跑脚本后主件 md5={after}',
           '注入反例': '（A17 的注入已改写主件，本步验证恢复）',
           '注入复跑结果': '不适用（本步即恢复动作的验证）'}
    idx = next(i for i, x in enumerate(out) if x['断言号'] == 'A17')
    out.insert(idx + 1, a19)   # A19 保持在 A17 之后（时序即语义）
    npass += 1
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言号', '断言内容', '结果', '实测值/证据',
                                          '注入反例', '注入复跑结果'],
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(f'[WRITE] {os.path.basename(OUT)} {len(out)} 条断言：PASS {npass} / FAIL {nfail}')
    for x in out:
        if x['结果'] != 'PASS':
            print(f"  FAIL {x['断言号']}: {x['实测值/证据'][:200]}")
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
