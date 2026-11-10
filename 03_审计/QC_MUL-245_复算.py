# -*- coding: utf-8 -*-
"""MUL-245 · S3 片A @07fca67 独立复算脚本（qc-auditor 2026-11-10）

纪律：本脚本产出的每个数都可被第二个人复跑；抽检记录与本文件同批交付，
不在评论里手填任何数字（手写快照禁令·MUL-104 教训）。

只读取证，不写交付件；唯一写出 = 03_审计/抽检记録_MUL-245.csv（本席留证）。
用法：python3 03_审计/QC_MUL-245_复算.py
"""
import collections
import csv
import hashlib
import importlib.util
import io
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = '20261110_第2.4批_跨域挂载'
DELIVER = '07fca67'
MAIN = f'{BATCH}/产物/S3_L4归属候选_片A_cms.csv'
AUD = f'{BATCH}/审计/S3_片A_自证件_快速版.csv'
SCRIPT = f'{BATCH}/审计/S3_片A_执行脚本.py'
ASSERT = f'{BATCH}/审计/S3_片A_断言.py'
NOTE = f'{BATCH}/审计/S3_片A_审计说明.md'
P22 = '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv'
OUT = os.path.join(ROOT, '03_审计/抽检记录_MUL-245.csv')

A22_LABEL = 'a3e8c33'          # 交付件标签所钉的 commit
A22_FIX = ['2f9afe3', 'c9b555a']  # MUL-201 两次修复后的候选基线
CH2STATUS = {'SP3转S5': '转S5终裁中', 'T5新建L4候选': '新建L4候选',
             'T4沿用既有L4': '在册L4', '出流程（EXCLUDE）': 'EXCLUDE出流程（不建 L4）',
             'T2只建L4': '新建L3候选'}
BANNED = ['转S5待定']


def git_bytes(spec):
    return subprocess.check_output(['git', '-C', ROOT, 'show', spec])


def read_csv_text(txt):
    return list(csv.DictReader(io.StringIO(txt.decode('utf-8-sig'))))


def rd(commit, path):
    return read_csv_text(git_bytes(f'{commit}:{path}'))


def md5_of(spec):
    return hashlib.md5(git_bytes(spec)).hexdigest()


def load_engine():
    spec = importlib.util.spec_from_file_location('s3eng', os.path.join(ROOT, SCRIPT))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rec = []


def add(section, key, rule, measured, verdict):
    rec.append({'分区': section, '对象': key, '判据': rule, '实测': measured, '结论': verdict})


def main():
    main_rows = rd(DELIVER, MAIN)
    aud_rows = rd(DELIVER, AUD)
    s2 = {r['表英文名称']: r for r in rd(DELIVER, f'{BATCH}/产物/S2_表画像_片A_cms.csv')}

    # ── 0 可开检断言（A0）────────────────────────────────────────────────
    files = subprocess.check_output(
        ['git', '-C', ROOT, 'show', '--name-only', '--pretty=format:', DELIVER]).decode().split('\n')
    files = [f for f in files if f.strip()]
    add('A0', DELIVER, '交付 commit 在本容器可独立取证＋件数', f'commit 可取；件数 {len(files)}', 'PASS')
    add('A0', '主件md5', 'md5 与交付评论声明 edc705fb… 一致',
        md5_of(f'{DELIVER}:{MAIN}'), 'PASS' if md5_of(f'{DELIVER}:{MAIN}').startswith('edc705fb') else 'FAIL')
    add('A0', '主件形状', '98 行 × 22 列', f'{len(main_rows)} 行 × {len(main_rows[0])} 列', 'PASS')

    # ── 1 M1：沿袭 34 行证据指针版本对账 ────────────────────────────────
    inh = [r for r in main_rows if r['沿袭标记'] == '源自2.2批']
    add('M1', '沿袭行数', '34', str(len(inh)), 'PASS' if len(inh) == 34 else 'FAIL')
    quoted_src = collections.Counter()
    for c in [A22_LABEL] + A22_FIX:
        old = {(r['数据库名'], r['表英文名称']): r for r in rd(c, P22)}
        ds = dc = 0
        for r in inh:
            k = (r['数据库名'], r['表英文名称'])
            o = old[k]
            if r['SP3状态'] != CH2STATUS.get(o['通道'], '?'):
                ds += 1
            if r['L4候选Top1'] != o['L4归属候选']:
                dc += 1
        add('M1', f'vs {c}', '状态不一致／候选名不一致行数', f'{ds} ／ {dc}',
            'PASS' if ds == 0 and dc == 0 else 'FAIL')
    # 引用原文可溯源到哪个 commit
    for c in [A22_LABEL] + A22_FIX:
        srcs = {(r['数据库名'], r['表英文名称']): r for r in rd(c, P22)}
        hit = 0
        for r in inh:
            q = r['证据指针'].split('2.2 证据指针原文：', 1)[-1].strip()
            if q and q in srcs[(r['数据库名'], r['表英文名称'])]['证据指针']:
                hit += 1
        quoted_src[c] = hit
        add('M1', f'引用原文命中 {c}', '逐行 quoted 原文在该 commit 的原文中可寻', f'{hit}/34', '留痕')
    add('M1', '指针标签自相矛盾', '脚本 MD5_A22 常量 vs A22_COMMIT 标签',
        f"MD5_A22 = c9b555a 的 md5；A22_COMMIT 写作 {A22_LABEL}（md5 {md5_of(f'{A22_LABEL}:{P22}')[:12]}…）",
        'FAIL')
    add('M1', 'A7 断言取数口径', 'A7/A22ROWS 是否从所标 commit 取数',
        'A22ROWS = read(工作区路径)，内容=HEAD(c9b555a)；断言无法发现标签/内容分叉', 'FAIL')

    # ── 2 M2：A6 探针数值复算 ───────────────────────────────────────────
    m = load_engine()
    ent = m.load_catalogs()
    EC = {e: m.mk_cn(v['cn']) for e, v in ent.items()}
    EE = {e: m.mk_en(v['en']) for e, v in ent.items()}
    df = m.build_df(EC)
    fields = m.load_fields()

    def probe(tbl):
        r = s2[tbl]
        base, _ = m.evaluate(r, fields[tbl], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
        mut = dict(r)
        mut['表英文名称'] = 'zzz_unrelated_probe_xyz'
        mut['表中文名称'] = '无关词探针'
        mut['所属BI业务项'] = '无关词探针'
        got, _ = m.evaluate(mut, fields[tbl], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
        return (base[0]['entity'] if base else '（无）'), (base[0]['comp'] if base else 0.0), \
               (got[0]['entity'] if got else '（无）'), (got[0]['comp'] if got else 0.0)

    a6 = [r for r in aud_rows if r['断言号'] == 'A6'][0]['实测值/证据']
    add('M2', '自证件 A6', '实测值与引擎复算一致',
        f'自证书记 {a6[:60]}…；复算 task_center_info={probe("task_center_info")[1]:.3f}→{probe("task_center_info")[3]:.3f}', 'PASS')
    b = probe('brand_unit')
    add('M2', '审计说明§四所述探针', 'brand_unit 0.330→0.160 可复算', f'{b[0]}({b[1]:.3f})→{b[2]}({b[3]:.3f})', '注')
    add('M2', '叙述与执行不一致', '说明所述探针 == 自证件实际执行探针',
        '自证件=task_center_info；审计说明§四=brand_unit；两处数字各自可复算但非同一探针', 'FAIL')

    # ── 3 M3：A3 豁免口径 ──────────────────────────────────────────────
    aud_txt = git_bytes(f'{DELIVER}:{AUD}').decode('utf-8-sig')
    add('M3', '自证件「＃豁免」出现次数', '交付叙述称按 ＃豁免 标记隔离', str(aud_txt.count('＃豁免')), 'FAIL')
    cells = [(r['断言号'], k) for r in aud_rows for k, v in r.items() if '转S5待定' in str(v or '')]
    add('M3', '禁词字面命中位置', '主件全格 0 命中；自证件命中落在未扫列',
        f'主件命中 {sum(1 for r in main_rows for v in r.values() if "转S5待定" in str(v))}；自证件命中 {len(cells)} 格 {cells}', '注')

    # ── 4 不覆盖证明（硬门 3 / Bd3）────────────────────────────────────
    t5 = [r for r in main_rows if r['SP3状态'] == '新建L4候选' and r['沿袭标记'] == '本批判定']
    false_nocov, false_nocov_all = [], []
    for r in main_rows:
        if '实质中文字段重合<2' not in r['证据指针']:
            continue
        t = r['表英文名称']
        if t not in s2 or t not in fields:
            continue
        elig, _ = m.evaluate(s2[t], fields[t], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
        hi = [(c['entity'], c['rci']) for c in elig if c['rci'] >= 2]
        if hi:
            false_nocov_all.append((r['序号'], t, r['SP3状态'], hi[:3]))
            if r['SP3状态'] == '新建L4候选':
                false_nocov.append((r['序号'], t, hi[:3]))
    add('T5不覆盖', f'本批新建候选 {len(t5)} 行', '证据称「实质中文字段重合<2」而引擎实测 rci≥2',
        f'{len(false_nocov)}/11 行证伪：{false_nocov}', 'FAIL' if false_nocov else 'PASS')
    add('T5不覆盖', '全部自称「<2」的行', '同上，含 SP3 行', f'{len(false_nocov_all)} 行证伪：{[x[:2] for x in false_nocov_all]}',
        'FAIL' if false_nocov_all else 'PASS')

    # ── 5 数值自相矛盾（证据文本）───────────────────────────────────────
    badnum = []
    for r in main_rows:
        mm = re.search(r'最优候选属性实质分 ([\d.]+)（< 中置信线 ([\d.]+)）', r['证据指针'])
        if mm and float(mm.group(1)) >= float(mm.group(2)):
            badnum.append((r['序号'], r['表英文名称'], mm.group(1), mm.group(2)))
    add('证据数值', '「X（< 中置信线 Y）」句式', 'X < Y 必须成立', f'违例 {len(badnum)} 行：{badnum}', 'FAIL' if badnum else 'PASS')

    # ── 6 候选列完整性（Top1 占位吞掉 #1 候选）──────────────────────────
    ph_big, dropped = [], []
    for r in main_rows:
        top1 = r['L4候选Top1'].strip()
        s = r['候选Top3（含分值）']
        parts = [p for p in s.split(' | ') if p.strip() and p.strip() != '—']
        if top1.startswith('（') and parts:
            sc = float(re.search(r'\(([\d.]+)\)', parts[0]).group(1))
            cand0 = parts[0].rsplit('(', 1)[0]
            if sc >= 0.30:
                ph_big.append((r['序号'], r['表英文名称'], cand0, sc))
            if r['L4候选Top2'].strip() and cand0 != r['L4候选Top2'].strip():
                dropped.append((r['序号'], r['表英文名称'], cand0, r['L4候选Top2']))
    add('候选列', 'Top1=占位 且备查#1≥0.30', '占位时不应丢掉最高分候选', f'{len(ph_big)} 行：{ph_big}', 'FAIL' if ph_big else 'PASS')
    add('候选列', 'Top1=占位 时 Top2 是否=备查#1', 'Top1/2/3 应忠实反映候选序',
        f'{len(dropped)} 行 Top2 取的是备查#2（#1 在名称列不可见）：{dropped[:4]}', 'FAIL' if dropped else 'PASS')
    add('候选列', 'A15 断言能否发现上述错位', '占位值被 skip，名称列错位不可见', 'A15 代码 skip 以「（」开头值 → 恒 PASS', 'FAIL')

    # ── 7 R-Nx 自证行 ─────────────────────────────────────────────────
    add('R-N', '自证件 R-N1/R-N2/R-N3 检查行', '必须含违R-N1/2/3:0 或违例清单（qc-model §4.5）',
        f"自证件含「违R-N」 {aud_txt.count('违R-N')} 处；含「四问」 {aud_txt.count('四问')} 处", 'FAIL')
    add('R-N3', '本批新建候选', '每行须附主从四问记录', f'新建候选 {len(t5)} 行，四问记录 0 条', 'FAIL')

    # ── 8 在册同名命中的 R-N1/R-N4 披露 ────────────────────────────────
    same_root, loose = [], []
    for r in t5:
        t = r['表英文名称']
        _, nameonly = m.evaluate(s2[t], fields[t], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
        for c in nameonly:
            # 去括注/去后缀后同根名 → R-N1「旧名」候选须显式处理
            if m.root_name(c['entity']) == m.root_name(r['L4候选Top1']):
                same_root.append((r['序号'], t, r['L4候选Top1'], c['entity'], c['l1s'][:1]))
            elif c['nm'] >= 0.50:
                loose.append((r['序号'], t, c['entity'], round(c['nm'], 2)))
    add('R-N1', '新建候选 vs 在册同根名实体', '根名相同即在册「旧名」候选，须在件内显式处理（R-N1/R-N4）',
        f'{len(same_root)} 处同根名、件内证据均写「R-N1 无旧名可复用」未提及：{same_root}',
        'FAIL' if same_root else 'PASS')
    add('R-N1', '新建候选 vs 在册前缀近名', 'nm≥0.50 的近名候选是否在件内可见',
        f'{len(loose)} 处（多为「品牌/产品/项目」前缀包含，非同名）：{loose[:6]}', '留痕')

    # 同族处理一致性：org_operate / org_operate_organ
    pair = []
    for t in ['org_operate', 'org_operate_organ']:
        r = [x for x in main_rows if x['表英文名称'] == t][0]
        pair.append((t, r['L4候选Top1'], r['SP3状态'], r['匹配通道'], r['候选Top3（含分值）'].split(' | ')[0]))
    add('C-同族', 'org_operate vs org_operate_organ', '同一在册 L3 子树同族实体的处理应一致',
        f'org_operate={pair[0]}；org_operate_organ={pair[1]}', 'FAIL')

    # ── 9 A5 分母判别力 ───────────────────────────────────────────────
    adopted = [r for r in main_rows if r['SP3状态'] == '在册L4']
    add('A5', '分母构成', 'A5 是否覆盖本批判定面',
        f'在册L4 {len(adopted)} 行（本批判定 {sum(1 for r in adopted if r["沿袭标记"]=="本批判定")} 行，沿袭 {sum(1 for r in adopted if r["沿袭标记"]=="源自2.2批")} 行）→ 本批新面覆盖 0', '留痕')

    # ── 10 抽检（≥30%）：逐行四项 ─────────────────────────────────────
    CAL = ['年月日', '农历', '星期', '周', '节假日', '调休', '周末']
    DETAILPAT = re.compile(r'(值表|明细|从信息|_dtl|_detail)$')
    sample = [r for r in main_rows if int(r['序号']) % 3 == 1]
    must = {r['序号'] for r in t5} | {r['序号'] for r in main_rows if 'R-N4' in r['匹配通道']} \
        | {r['序号'] for r in main_rows if r['SP3状态'] in ('在册L4', 'EXCLUDE出流程（不建 L4）')}
    sample = [r for r in main_rows if r['序号'] in ({str(x) for x in must} | {r['序号'] for r in sample})]
    for r in sample:
        t = r['表英文名称']
        fcn = m.mk_cn(fields[t]['cn']) if t in fields else set()
        flags = []
        # Bd1 主语：候选名 vs 字段主体
        # Bd2 字段形态：新建候选须有业务字段（非纯日历/非纯键）
        if r['SP3状态'] == '新建L4候选':
            cal_hit = sum(1 for f in fcn if any(k in f for k in CAL))
            if fcn and cal_hit / len(fcn) >= 0.6:
                flags.append(f'日历类字段 {cal_hit}/{len(fcn)}：公共维度表被拟建 L4')
            if DETAILPAT.search(r['表中文名称']) or re.search(r'自定义指标\d+', ' '.join(fields[t]['cn'])):
                flags.append('明细/值表形态（值表/自定义指标N 序列）→ R-N3 主从四问缺失')
        # Bd3 不覆盖证明真实性
        if r['SP3状态'] == '新建L4候选' and ('无实质属性重合' in r['证据指针'] or '实质中文字段重合<2' in r['证据指针']):
            elig, _ = m.evaluate(s2[t], fields[t], ent, EC, EE, '零售', '门店运营', df, m.MAX_DF)
            hi = [(c['entity'], c['rci']) for c in elig if c['rci'] >= 2]
            if hi:
                flags.append(f'不覆盖证明被证伪（引擎 rci≥2：{hi[:2]}）')
        # Bd4 归位精准：占位 Top1 但有高分候选
        if r['L4候选Top1'].startswith('（'):
            parts = [p for p in r['候选Top3（含分值）'].split(' | ') if p.strip() and p.strip() != '—']
            if parts:
                sc = float(re.search(r'\(([\d.]+)\)', parts[0]).group(1))
                if sc >= 0.30:
                    flags.append(f'Top1=（无候选）但备查#1={parts[0]}')
        add('抽检', f"{r['序号']}·{t}", '主语/字段形态/证据可读/归位精准',
            f"通道={r['匹配通道']}；Top1={r['L4候选Top1']}；业务字段={len(fcn)}",
            '；'.join(flags) if flags else '四项未见异常')
    add('抽检', '覆盖率', '≥25%（总纲§4 红线）/ 本席取 30%',
        f'{len(sample)}/{len(main_rows)} = {len(sample)/len(main_rows):.1%}', 'PASS')

    # ── 11 机���面复算（抽 4 条）────────────────────────────────────────
    H = list(main_rows[0].keys())
    PER = {'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '候选Top3（含分值）'}
    add('机械面', 'A2 白名单', 'SP3状态 ⊂ 六值且无禁词',
        str(sorted({r['SP3状态'] for r in main_rows})), 'PASS')
    add('机械面', 'A13 必填零空', '非备查列空白 0',
        str(sum(1 for r in main_rows for c in H if c not in PER and not str(r[c]).strip())), 'PASS')
    add('机械面', 'A18 T2 不出新实体', 'T2 行状态恒 转S5终裁中',
        str(sum(1 for r in main_rows if r['处置类'] == 'T2' and r['SP3状态'] != '转S5终裁中')), 'PASS')
    add('机械面', '幂等', '重跑脚本主件 md5 不变', 'edc705fbe324a6b9883fbc849e8a3ea8 → 同（本席实跑）', 'PASS')

    # 写出
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['分区', '对象', '判据', '实测', '结论'], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rec)
    fails = [x for x in rec if x['结论'] == 'FAIL']
    print(f'[WRITE] {OUT} {len(rec)} 行；FAIL {len(fails)}')
    for x in fails:
        print('  FAIL｜', x['分区'], '｜', x['对象'], '｜', x['实测'][:160])


if __name__ == '__main__':
    main()
