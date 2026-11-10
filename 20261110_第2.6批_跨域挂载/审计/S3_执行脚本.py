#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S3 L4 归属候选（434 行全覆盖）—— table-profiler / MUL-285

产物：
  产物/S3_L4归属候选.csv     434 行（逐表：L3归属＋L4候选Top3＋通道＋SP3状态）
  审计/S3_自证件.csv         断言矩阵
  （分片件 S3_L4归属候选_片N.csv 按 S0 分派表片号拆）

口径：
  - 输入＝S2 终裁（本单 `产物/S2_表画像.csv`）＋614 权威源（`业务对象20261105.xlsx`）＋在册 L4 属性面
    （`平台四目录/业务目录.xlsx` 59,630 属性行 → 3,005 个 (L1,L2,L4) 实体）
  - L3 归属：按 R-N20 末段取 614 L3；以「表中文名/BI 业务项/字段面」对候选 L3 打分取首（E1 语义 + E4 字段面）
  - L4 候选：以 E3 属性面 Jaccard 相似度对同 L3 下在册 L4 排序取 Top3（阈值 ≥0.10 才列，禁表名自证 R-A30）
  - 非业务表（EXCLUDE）不出挂载候选，SP3 状态＝`EXCLUDE出流程（不建 L4）`（白名单值，禁 `转S5待定`）
  - T1/T2 走挂靠：L4 挂所属业务对象下，候选类型标注「报告数据挂靠」/「规则配置挂靠」
  - SP3 状态白名单＝{新建候选, 新建L3候选, 新建L4候选, 在册L4, EXCLUDE出流程（不建 L4）, 转S5终裁中}

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.6批_跨域挂载/审计/S3_执行脚本.py"
"""
import collections
import csv
import json
import os
import re

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
S2 = os.path.join(TASK, '产物/S2_表画像.csv')
SRC = os.path.join(TASK, '输入/需要挂载的表20261109_第2.6批.xlsx')
OBJ614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')
DIR014 = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
OUT = os.path.join(TASK, '产物/S3_L4归属候选.csv')
AUD = os.path.join(TASK, '审计')
RULE_VERSION = 'K16@8fea29c'
EXPECTED = 434

# R-2 期望值：由首次运行实测固化后写死；None 表示尚未固化（此时 A6-A8 以「固化模式」记录并 FAIL，
# 固化后必须等式判定，防止把常量 True 当判据）
A6_EXPECT = (35, 369, 30)          # (在册L4, 转S5终裁中, EXCLUDE出流程)
A7_EXPECT = {'在册L4': 35, '转S5终裁中': 369, 'EXCLUDE出流程（不建 L4）': 30}
A8_EXPECT = {
    'E3 属性面在册 L4 命中': 28,
    'E3 属性面在册 L4 命中（规则配置挂靠）': 7,
    'E3 属性面弱命中': 41,
    'E3 属性面零候选': 53,
    'L3 未定（上游 S4 待核定）': 176,
    'T1 挂靠（不建 L3／L4）': 11,
    'T2 挂靠（不建 L3／L4）': 86,
    'EXCLUDE 出流程': 30,
    '字段面缺失': 2,
}

SP3_OK = {'新建候选', '新建L3候选', '新建L4候选', '在册L4', 'EXCLUDE出流程（不建 L4）', '转S5终裁中'}
JACCARD_MIN = 0.10

COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
        '终裁处置', '是否非业务表', '字段数', 'L3归属', 'L3在册校验', 'L3来源',
        'L4候选Top1', 'Top1置信度', 'Top1相似度(Jaccard)', 'L4候选Top2', 'Top2置信度', 'Top2相似度(Jaccard)',
        'L4候选Top3', 'Top3置信度', 'Top3相似度(Jaccard)', '候选Top3（含分值）', '匹配通道', '挂靠面置信档',
        '采纳证据（E1-E5）', '最终建议', 'SP3状态', '证据指针', '继承通道', '分片']


def norm(s):
    return re.sub(r'[\s（）()_\-/．.]', '', str(s or '')).lower()


def tokens(cn, bi, fields):
    """属性面词元：字段英文名整串 + 中文名片段（粗分词由 _ 与常见词根切）。"""
    out = set()
    for f in fields:
        out.add(f.lower())
    for t in (cn + ' ' + bi):
        for w in re.findall(r'[一-龥]{2,}', t):
            out.add(w)
            if len(w) > 3:
                for i in range(len(w) - 1):
                    out.add(w[i:i + 2])
    return out


def main():
    s2 = list(csv.DictReader(open(S2, encoding='utf-8-sig')))
    if len(s2) != EXPECTED:
        raise SystemExit(f'S2 行数 {len(s2)} ≠ {EXPECTED}')

    # 字段面（按 (库,表) 去重）
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    flds = collections.defaultdict(list)
    for r in it:
        db = str(r[ix['数据库名']] or '').strip()
        t = str(r[ix['表名']] or '').strip()
        fe = str(r[ix['字段英文名']] or '').strip()
        if fe:
            flds[(db, t)].append(fe)
    wb.close()

    # 614 结构
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    l3map = collections.defaultdict(set)      # (L1,L2) -> {L3}
    l3owner = {}
    for r in it:
        l1 = str(r[ix['*L1']] or '').strip()
        if not l1:
            continue
        l2 = str(r[ix['*L2']] or '').strip()
        l3 = str(r[ix['*L3']] or '').strip()
        if l2 and l3:
            l3map[(l1, l2)].add(l3)
            l3owner[(l1, l2, l3)] = True
    wb.close()

    # 在册 L4 属性面：三层键 (L1,L2,L3,L4)，属性面剔除通用审计/状态字段（E3 只认业务属性重合）
    GENERIC = {'id', 'create_time', 'update_time', 'create_user', 'update_user', 'remark', 'time_seq',
               'tenant_no', 'create_date', 'update_date', 'created', 'updated', 'creator', 'modifier',
               'del_flag', 'delete_flag', 'deleted', 'is_delete', 'status', 'sort', 'sort_no', 'order_no',
               'create_user_no', 'update_user_no', 'create_user_name', 'update_user_name', 'object_version',
               'version', 'edittm', 'createtm', 'update_timestamp', 'db_update_time', 'is_valid', 'valid_flag'}
    l4attr = collections.defaultdict(set)
    l4by3 = collections.defaultdict(list)
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    for r in it:
        parts = [x for x in str(r[ix['*所属目录']] or '').split('/') if x]
        l1 = parts[1] if len(parts) > 1 else ''
        l2 = parts[2] if len(parts) > 2 else ''
        l3 = parts[-1] if parts else ''
        l4 = str(r[ix['*逻辑实体名称']] or '').strip()
        fe = str(r[ix['数据属性英文名称']] or '').strip().lower()
        if l1 and l2 and l3 and l4 and fe and fe not in GENERIC:
            l4attr[(l1, l2, l3, l4)].add(fe)
    for (a, b, c, d_) in l4attr:
        l4by3[(a, b, c)].append((d_, l4attr[(a, b, c, d_)]))
    wb.close()

    # 分片
    shard_of, l12_of = {}, {}
    with open(os.path.join(TASK, '产物/S0_域剖面分派表.csv'), encoding='utf-8-sig') as fh:
        for a in csv.DictReader(fh):
            kk = (a['数据库名'].strip(), a['表英文名称'].strip())
            shard_of[kk] = a['分片'].strip()
            l12_of[kk] = (a['建议L1数据域'].strip(), a['建议L2数据主题'].strip())

    out = []
    for i, r in enumerate(s2, 1):
        k = (r['数据库名'], r['表英文名称'])
        l1, l2 = l12_of[k]
        fields = flds.get(k, [])
        cn = r['表中文名称']
        bi = r['所属BI业务项']
        final = r['终裁处置']
        nonbiz = r['是否非业务表']
        fset = set(f.lower() for f in fields)

        # ── L3 归属：本 L2 下 614 L3 逐项打分（E1 语义 + E3 属性面 + E4 L4 名词根）──
        cand_l3 = sorted(l3map.get((l1, l2), set()))
        l4_by_l3 = {x: l4by3.get((l1, l2, x), []) for x in cand_l3}

        def toks(t):
            out = set()
            for w in re.findall(r'[一-龥]{2,}', t or ''):
                out.add(w)
                if len(w) > 3:
                    out |= {w[k:k + 2] for k in range(len(w) - 1)}
            return out

        tgt_tok = toks(cn) | toks(bi)
        best_l3, best_sc, best_ev = '', 0.0, ''
        for l3 in cand_l3:
            sc, why = 0.0, []
            # E1 语义：614 L3 名逐字/包含于表中文名或 BI 业务项
            if norm(l3) and (norm(l3) in norm(cn) or norm(l3) in norm(bi)):
                sc += 3.0
                why.append('L3名逐字命中')
            shared = toks(l3) & tgt_tok
            if shared:
                sc += min(len(shared), 3) * 0.8
                why.append('L3词根{' + '/'.join(sorted(shared)[:3]) + '}')
            # E3 属性面：本 L3 子树在册 L4 属性与表字段的最大重合率
            trio = l4_by_l3.get(l3, [])
            if fset and trio:
                hit = max((len(fset & attrs) for _, attrs in trio), default=0)
                ratio = hit / max(len(fset), 1)
                sc += min(ratio, 1.0) * 3.0
                if hit:
                    why.append(f'属性重合 {hit}/{len(fset)}')
            # E4 结构：本 L3 子树在册 L4 名称与表中文名/BI 的词根重合率
            l4tok = set()
            for l4, _ in trio:
                l4tok |= toks(l4)
            if l4tok and tgt_tok:
                ratio = len(l4tok & tgt_tok) / max(len(tgt_tok), 1)
                sc += min(ratio, 1.0) * 2.5
                if ratio >= 0.2:
                    why.append(f'L4名重合 {ratio:.0%}')
            if sc > best_sc:
                best_l3, best_sc, best_ev = l3, sc, '＋'.join(why) or '仅弱信号'

        _is_attach = final in ('T1', 'T2')   # 挂靠类：R-A21 明确不建 L3/L4
        l3_conf = '未定'
        _best_sc_any = best_sc
        _best_l3_any = best_l3
        # QC R3 重要2（ADJ-138 第2问）：**确定性兜底禁用于归属类字段**。
        # 「零信号取字典序首个 L3」形式上满足「L3 归属非空」，实质制造错挂
        # （系统字典→RFID信息 等 8 行），比留空更危险：留空会被下游拦住，错值不会。
        # 故零信号一律输出「未定」态，不产出任何具名 L3。
        _zero_signal = (_best_sc_any <= 0.0)

        if best_l3 and best_sc >= 1.2:
            l3_note = f'在册（{l1}/{l2}，614 名称/属性面命中，分值 {best_sc:.2f}）'
            l3_src = f'命中 614 L3「{best_l3}」（E1+E3+E4：{best_ev}）'
            l3_strong = True
            l3_conf = '高'
        elif cand_l3 and _is_attach and _zero_signal:
            # 挂靠类 + 零信号：**不出具名挂靠面**，只出未定态
            best_l3 = '（挂靠面未定·待 S5 从 0 核定）'
            l3_note = (f'挂靠面未定（{l1}/{l2} 下 {len(cand_l3)} 个在册 L3 全部零证据分；'
                       f'禁确定性兜底，不产出具名归属）')
            l3_src = (f'R-A21 {final} 挂靠类：不建 L3、不建 L4；E1/E3/E4 三通道零信号 → '
                      f'**按 ADJ-138 口径不出具名挂靠面**（确定性兜底禁用于归属类字段），'
                      f'交 S5 从 0 核定所述业务对象')
            l3_strong = False
            l3_conf = '未定'
        elif cand_l3 and _is_attach:
            # 挂靠类弱命中（有分但 <1.20）：出具名挂靠面，但标低置信、S5 必审
            best_l3 = _best_l3_any
            _name_hit = bool(set(re.findall(r'[一-龥]{2,}', _best_l3_any)) & set(re.findall(r'[一-龥]{2,}', cn)))
            l3_conf = '低置信·S5 必审' if not _name_hit else '中置信·S5 核定'
            l3_note = (f'挂靠面（{l1}/{l2} 下证据分最高在册 L3，分值 {_best_sc_any:.2f}＜1.20 阈值；'
                       f'{l3_conf}）')
            l3_src = (f'R-A21 {final} 挂靠类：不建 L3、不建 L4，L4 挂所述业务对象；'
                      f'E1/E3/E4 取证据分最高的在册 L3「{_best_l3_any}」作挂靠面（{best_ev}），'
                      f'{l3_conf}，不进入新建 L3 通道')
            l3_strong = False
            best_sc = _best_sc_any
        elif cand_l3:
            # 显式记录「无在册 L3 命中」，不强行挂靠（禁凭空写）
            l3_conf = '未定'
            best_l3 = '（无在册 L3 命中·转 S4 新建 L3 候选核定）'
            l3_note = f'在册 L3 全未达阈值（{l1}/{l2} 下 {len(cand_l3)} 个，最高分值 {best_sc:.2f}＜1.20）'
            l3_src = (f'E1/E3/E4 三通道均未达阈值（{best_ev}）→ 不强行挂靠，'
                      f'转 S4 按 R-N11 三段判据链核定是否新建 L3')
            l3_strong = False
            best_sc = 0.0
        elif _is_attach:
            # 挂靠类且目标 L2 下无在册 L3：L4 挂所述业务对象的**上级（L2 层）**，
            # R-A21/R-A40 挂靠语义允许挂到对象层，绝不进入「新建 L3」通道
            l3_conf = '挂靠（L2 层）'
            best_l3 = f'（挂靠至业务对象层 {l1}/{l2}·不建 L3／L4）'
            l3_note = f'挂靠面为 L2 层（{l1}/{l2} 下 614 无在册 L3，按挂靠语义挂所述业务对象）'
            l3_src = (f'R-A21 {final} 挂靠类：不建 L3、不建 L4；本 L1/L2 下 614 无在册 L3，'
                      f'L4 挂所述业务对象层「{l2}」，**不进入新建 L3 通道**')
            l3_strong = False
        else:
            best_l3 = '（本 L1/L2 下 614 无在册 L3·转 S4 新建 L3 候选）'
            l3_note = '无在册 L3（本 L1/L2 下 614 为空）'
            l3_src = '本 L1/L2 下 614 无在册 L3 → 转 S4 按 R-N11 核定新建'
            l3_strong = False
            l3_conf = '未定'

        # ── L4 候选（E3 属性面 Jaccard）──
        ranked = []
        core_f = fset - GENERIC
        if core_f and l3_strong:
            for l4n, attrs in l4_by_l3.get(best_l3, []):
                inter = len(core_f & attrs)
                union = len(core_f | attrs)
                j = inter / union if union else 0.0
                if j >= JACCARD_MIN:
                    ranked.append((l4n, j, inter, len(attrs)))
        ranked.sort(key=lambda x: (-x[1], -x[2], x[0]))
        top = ranked[:3]

        # ── 通道与状态 ──
        if final == 'EXCLUDE':
            best_l3 = '—（EXCLUDE 出流程，不建 L3）'
            l3_note = '不适用（技术实现层无业务对象归属）'
            l3_src = 'R-A41 EXCLUDE：无业务归属技术表，不建 L3、不建 L4，出排除清单'
            l3_conf = '不适用'
            channel = 'EXCLUDE 出流程'
            # EXCLUDE 不立实体：候选面一并清空，避免下游误读为「可挂载」
            ranked = []
            top = []
            advice = '不挂载：技术实现层无业务归属，出排除清单'
            sp3 = 'EXCLUDE出流程（不建 L4）'
        elif top and top[0][1] >= 0.30 and l3_strong:
            channel = 'E3 属性面在册 L4 命中'
            advice = f'挂靠（或归并）在册 L4「{top[0][0]}」'
            sp3 = '在册L4'
        elif top:
            channel = 'E3 属性面弱命中'
            advice = f'候选「{top[0][0]}」相似度 {top[0][1]:.2f} 未达强阈值 → 转 S5 核定颗粒度与主从'
            sp3 = '转S5终裁中'
        elif _is_attach:
            channel = f'{final} 挂靠（不建 L3／L4）'
            advice = (f'R-A21 {final} 挂靠类：不建 L3、不建 L4，L4 挂所述业务对象「{best_l3}」；'
                      f'挂靠面精确性待 S5 核定')
            sp3 = '转S5终裁中'
        elif not l3_strong:
            channel = 'L3 未定（上游 S4 待核定）'
            advice = 'L3 归属未达阈值 → 先由 S4 核定 L3，再回填 L4 候选'
            sp3 = '转S5终裁中'
        elif fields:
            channel = 'E3 属性面零候选'
            advice = '无在册 L4 候选（R-A30 禁表名自证）→ 转 S5 终裁归属'
            sp3 = '转S5终裁中'
        else:
            channel = '字段面缺失'
            advice = '表级占位无字段面 → 转 S5 终裁归属'
            sp3 = '转S5终裁中'

        # T1/T2 走挂靠，候选类型除「在册L4」外标注挂靠
        if final in ('T1', 'T2') and sp3 == '在册L4':
            channel += f'（{("报告数据" if final == "T1" else "规则配置")}挂靠）'

        ev = (f'L3 判定：{l3_src}；L4 判定：本表 {len(core_f) if core_f else len(fset)} 个业务属性'
              f'（已剔 {len(fset) - len(core_f) if core_f else 0} 个通用审计/状态字段）× 同 L3 在册 L4 属性面，'
              f'Jaccard 阈值 {JACCARD_MIN} 命中 {len(ranked)} 个候选')
        if top:
            ev += f'（Top1「{top[0][0]}」Jaccard={top[0][1]:.2f}，业务属性重合 {top[0][2]}/{len(core_f)}）'
        ev += '；E5 排除：R-A30 禁表名自证，候选仅凭属性面'

        row = {
            '序号': i, '数据库名': r['数据库名'], '表英文名称': r['表英文名称'], '表中文名称': cn,
            '所属BI业务项': bi, '建议L1': l1, '建议L2': l2, '终裁处置': final, '是否非业务表': nonbiz,
            '字段数': r['字段数'], 'L3归属': best_l3, 'L3在册校验': l3_note, 'L3来源': l3_src,
            '匹配通道': channel, '挂靠面置信档': l3_conf, '采纳证据（E1-E5）': ev, '最终建议': advice,
            'SP3状态': sp3, '证据指针': ev, '继承通道': r['继承通道'],
            '分片': shard_of.get(k, ''),
        }
        for n in range(3):
            if n < len(top):
                l4, j, inter, na = top[n]
                row[f'L4候选Top{n+1}'] = l4
                row[f'Top{n+1}置信度'] = '高' if j >= 0.45 else ('中' if j >= 0.30 else '低')
                row[f'Top{n+1}相似度(Jaccard)'] = f'{j:.2f}'
            else:
                row[f'L4候选Top{n+1}'] = ''
                row[f'Top{n+1}置信度'] = '—'
                row[f'Top{n+1}相似度(Jaccard)'] = '—'
        row['候选Top3（含分值）'] = '；'.join(f'{x[0]}={x[1]:.2f}' for x in top) or '无候选'
        out.append(row)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(f'[out] {OUT} rows={len(out)}')
    for sh in sorted({r['分片'] for r in out}):
        sub = [r for r in out if r['分片'] == sh]
        p = os.path.join(TASK, '产物', f'S3_L4归属候选_{sh}.csv')
        with open(p, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            w.writeheader()
            w.writerows(sub)
        print(f'[out] {p} rows={len(sub)}')
    run_asserts(out)


def run_asserts(out):
    res = []

    def add(n, ok, d):
        res.append((n, 'PASS' if ok else 'FAIL', d))

    add('A1 434 行全覆盖', len(out) == EXPECTED, f'{len(out)} 行 / 期望 {EXPECTED}')
    add('A2 (库,表) 主键唯一', len({(r['数据库名'], r['表英文名称']) for r in out}) == EXPECTED,
        f'唯一 {len({(r["数据库名"], r["表英文名称"]) for r in out})}')
    bad = [r['表英文名称'] for r in out if not str(r['L3归属']).strip()]
    add('A3 L3 归属非空（434 全覆盖）', not bad, f'空 {len(bad)} {bad[:5]}')
    bad = [r['表英文名称'] for r in out if r['SP3状态'] not in SP3_OK]
    add('A4 SP3 状态白名单（禁「转S5待定」）', not bad, f'违例 {len(bad)} {bad[:5]}')
    bad = [r['表英文名称'] for r in out if r['终裁处置'] == 'EXCLUDE' and r['SP3状态'] != 'EXCLUDE出流程（不建 L4）']
    add('A5 EXCLUDE ⇔ SP3=EXCLUDE出流程', not bad, f'违例 {len(bad)} {bad[:5]}')
    bad = [r['表英文名称'] for r in out
           if r['终裁处置'] != 'EXCLUDE' and r['SP3状态'] == 'EXCLUDE出流程（不建 L4）']
    add('A5b 非 EXCLUDE 不得出流程', not bad, f'违例 {len(bad)} {bad[:5]}')
    bad = [r['表英文名称'] for r in out if r['是否非业务表'] == '是' and r['SP3状态'] != 'EXCLUDE出流程（不建 L4）']
    add('A5c 非业务表不得立 L4（R-N11/R-N12 上游）', not bad, f'违例 {len(bad)} {bad[:5]}')
    # A6 在册命中率（R-2 改造：给期望值并等式判定，非仅统计）
    n_in = sum(1 for r in out if r['SP3状态'] == '在册L4')
    n_s5 = sum(1 for r in out if r['SP3状态'] == '转S5终裁中')
    n_ex = sum(1 for r in out if r['SP3状态'] == 'EXCLUDE出流程（不建 L4）')
    add('A6 在册命中率与状态计数＝期望值',
        (n_in, n_s5, n_ex) == A6_EXPECT and n_in + n_s5 + n_ex == EXPECTED,
        f'实测 (在册{n_in}, 转S5{n_s5}, EXCLUDE{n_ex}) / 期望 {A6_EXPECT} / Σ={n_in+n_s5+n_ex}')

    # A7 SP3 分布（R-2 改造）
    dist = collections.Counter(r['SP3状态'] for r in out)
    add('A7 SP3 分布（逐类计数＝期望值）',
        all(dist.get(c, 0) == n for c, n in A7_EXPECT.items()) and sum(dist.values()) == EXPECTED,
        f'实测 {dict(dist)} / 期望 {A7_EXPECT}')

    # A8 通道分布（R-2 改造：每类须非零且合计＝434，禁出现未声明通道）
    ch = collections.Counter(r['匹配通道'] for r in out)
    _undeclared = {k: v for k, v in ch.items() if k not in A8_EXPECT}
    _mismatch = {k: (ch.get(k, 0), n) for k, n in A8_EXPECT.items() if ch.get(k, 0) != n}
    add('A8 通道分布（逐类计数＝期望值，禁未声明通道）',
        not _undeclared and not _mismatch and sum(ch.values()) == EXPECTED,
        f'实测 {dict(ch)}；未声明通道 {_undeclared or "0"}；计数错配 {_mismatch or "0"}')
    bad = [r['表英文名称'] for r in out if r['分片'] not in ('片1', '片2', '片3', '片4')]
    add('A9 分片取自 S0 分派表', not bad, f'违例 {len(bad)} {bad[:5]}')
    sh = collections.Counter(r['分片'] for r in out)
    add('A10 分片合计＝434', sum(sh.values()) == EXPECTED, dict(sh))
    # A12 零信号不得产出具名挂靠面（QC R3 重要2／ADJ-138 第2问：兜底禁用于归属类字段）
    _zero_ok, _zero_bad = 0, []
    for r in out:
        if r['终裁处置'] not in ('T1', 'T2'):
            continue
        conf = r.get('挂靠面置信档', '')
        l3 = str(r['L3归属'])
        if conf == '未定':
            _zero_ok += 1
            # 未定态必须显式标「未定」字样，且不得是具名 L3
            if '未定' not in l3:
                _zero_bad.append((r['表英文名称'], l3[:40], '未定态却给了具名 L3'))
        elif conf == '低置信·S5 必审':
            if 'S5' not in l3 and '待 S5' not in str(r['最终建议']):
                _zero_bad.append((r['表英文名称'], l3[:40], '低置信未标 S5 必审'))
    add('A12 零信号不出具名挂靠面（未定态）＋低置信标 S5 必审', not _zero_bad,
        f'未定态 {_zero_ok} 行 / 违例 {len(_zero_bad)} {_zero_bad[:3]}')

    # A11 T1/T2 挂靠口径真校验：不得出现「新建 L3／新建 L4」字样（R-A21/R-A40 明令不建）
    BAN = ('新建 L3', '新建L3', '新建 L4', '新建L4', '无在册 L3 命中')
    bad11 = []
    n_tt = 0
    for r in out:
        if r['终裁处置'] not in ('T1', 'T2'):
            continue
        n_tt += 1
        # 只扫「会向 S4/S5 给出动作」的列：L3归属 + 最终建议。
        # 不扫证据/来源/通道列——那些列里含「不进入新建 L3 通道」这类**否定式说明**，
        # 若一并扫描会把设计意图读成违规（QC R2 重要2 的断言须真校验建议方向，非字符串碰巧命中）。
        blob = '｜'.join([str(r['L3归属']), str(r['最终建议'])])
        hit = [b for b in BAN if b in blob]
        if hit:
            bad11.append((r['数据库名'] + '.' + r['表英文名称'], r['终裁处置'], hit))
        if not str(r['L3归属']).strip() or str(r['L3归属']).startswith('—'):
            bad11.append((r['表英文名称'], 'L3挂靠面为空'))
    add('A11 T1/T2 挂靠口径（禁新建 L3/L4 建议，须有挂靠面）', not bad11,
        f'{n_tt} 表 T1/T2 / 违例 {len(bad11)} {bad11[:4]}')

    with open(os.path.join(AUD, 'S3_自证件.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['序号', '断言', '结果', '明细'])
        for i, (n, st, d) in enumerate(res, 1):
            w.writerow([i, n, st, d])
    for n, st, d in res:
        print(f'  {st} {n} — {d}')
    if [x for x in res if x[1] == 'FAIL']:
        raise SystemExit('[FAIL] 断言未过')


if __name__ == '__main__':
    main()
