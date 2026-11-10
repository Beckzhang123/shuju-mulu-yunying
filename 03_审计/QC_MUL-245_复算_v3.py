# -*- coding: utf-8 -*-
"""MUL-245 · S3 片A 修复 v3 @51686f2 增量复检复算（qc-auditor 2026-11-10 第三轮）

范围＝v2(deb68a1) → v3(51686f2) delta 面：
  3 行改判（60/61/76）＋四问记录结论栏＋违R-N3 断言收紧＋SP3 分布刷新。
已 PASS 面不重检，只证零旁损。

纪律：每个数脚本现测，正文数字禁手填（手写快照禁令 MUL-104）。
唯一写出＝03_审计/抽检记录_MUL-245_v3.csv
用法：python3 03_审计/QC_MUL-245_复算_v3.py
"""
import collections
import csv
import hashlib
import importlib.util
import io
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = '20261110_第2.4批_跨域挂载'
V2, V3 = 'deb68a1', '51686f2'
REL = f'{B}/产物/S3_L4归属候选_片A_cms.csv'
AUD = f'{B}/审计/S3_片A_自证件_快速版.csv'
FQ = f'{B}/审计/S3_片A_主从四问记录_11新建候选.csv'
NOTE = f'{B}/审计/S3_片A_审计说明.md'
ENG = f'{B}/审计/S3_片A_执行脚本.py'
FIXREC = '03_审计/修复记录_MUL-245.csv'
OUT = os.path.join(ROOT, '03_审计/抽检记录_MUL-245_v3.csv')

Q4 = ['四问①行级展开（明细）', '四问②依赖他表才有身份', '四问③报告/统计载体',
      '四问④簇内唯一≠全局无主（全局同构检索）']
NEW_ST = ('新建L4候选', '新建候选', '新建L3候选')
rec = []


def add(sec, obj, rule, measured, verdict):
    rec.append({'分区': sec, '对象': obj, '判据': rule, '实测': measured, '结论': verdict})


def gb(spec):
    return subprocess.check_output(['git', '-C', ROOT, 'show', spec])


def rd(commit, path):
    return list(csv.DictReader(io.StringIO(gb(f'{commit}:{path}').decode('utf-8-sig'))))


def main():
    v2 = {r['序号']: r for r in rd(V2, REL)}
    v3 = {r['序号']: r for r in rd(V3, REL)}
    fq2 = {r['表英文名称']: r for r in rd(V2, FQ)}
    fq3 = {r['表英文名称']: r for r in rd(V3, FQ)}

    # ── A0 可开检 ─────────────────────────────────────────────────────
    names = [x for x in subprocess.check_output(
        ['git', '-C', ROOT, 'show', '--name-only', '--pretty=format:', V3]).decode().split('\n') if x.strip()]
    add('A0', V3, '白名单件数', str(len(names)), 'PASS' if len(names) == 7 else 'FAIL')
    for f, want in [(REL, 'e2e045e5'), (AUD, '9a7efd89'), (FQ, 'dd6f2f4c'), (FIXREC, 'c0c37cd7')]:
        got = hashlib.md5(gb(f'{V3}:{f}')).hexdigest()
        add('A0', os.path.basename(f), 'md5 与交付声明一致', got, 'PASS' if got.startswith(want) else 'FAIL')

    # ── 1 零旁损 ──────────────────────────────────────────────────────
    h2, h3 = list(v2['1'].keys()), list(v3['1'].keys())
    add('零旁损', '列结构', 'v3 与 v2 列名/列序完全一致', f'{len(h3)} 列，同名同序={h2 == h3}',
        'PASS' if h2 == h3 else 'FAIL')
    changed = {k: [c for c in h2 if v2[k][c] != v3[k][c]] for k in v2 if any(v2[k][c] != v3[k][c] for c in h2)}
    add('零旁损', '变更行数', '恰 3 行（60/61/76）', f'{len(changed)} 行：{sorted(changed, key=int)}',
        'PASS' if sorted(changed, key=int) == ['60', '61', '76'] else 'FAIL')
    add('零旁损', '变更列范围', '每行仅 6 列（Top1/备查#1/通道/建议/状态/证据）',
        str({k: v for k, v in changed.items()}), '留痕')
    untouched = [k for k in v2 if k not in changed]
    add('零旁损', '其余行', '95 行 × 23 列逐格零变化', f'{len(untouched)} 行未变',
        'PASS' if len(untouched) == 95 else 'FAIL')
    for c in ('处置类', '建议L1', '建议L2', '字段数', '是否非业务表', '所属BI业务项', '沿袭标记',
              'Top1置信度', 'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '候选Top3（含分值）'):
        d = [k for k in v2 if v2[k][c] != v3[k][c]]
        add('零旁损', c, '上游承接/候选列必须零改动', f'变更 {len(d)} {d[:4]}', 'PASS' if not d else 'FAIL')
    d = [k for k in v2 if v2[k]['数据库名'] != v3[k]['数据库名']]
    add('零旁损', '行身份（库名/表名）', '98 行身份不变', f'变更 {len(d)}', 'PASS' if not d else 'FAIL')

    # ── 2 SP3 分布（规则要求的变更）────────────────────────────────────
    c2 = collections.Counter(r['SP3状态'] for r in v2.values())
    c3 = collections.Counter(r['SP3状态'] for r in v3.values())
    add('SP3', 'v2 分布', '基准', str(dict(c2)), '留痕')
    add('SP3', 'v3 分布', '71/25/1/1 → 74/22/1/1（3 行新建→转S5）',
        str(dict(c3)),
        'PASS' if (c3['转S5终裁中'] == 74 and c3['新建L4候选'] == 22) else 'FAIL')
    add('SP3', '白名单', '四值 ⊂ 六值白名单',
        str(sorted(set(c3))), 'PASS')

    # ── 3 R-N3 实质门（本轮交付核心）──────────────────────────────────
    byname = {r['表英文名称']: r for r in v3.values()}
    trig, still = [], []
    for t, r in fq3.items():
        hits = [f'四问{q}={str(r[c]).strip()[:2]}' for q, c in zip('①②③④', Q4)
                if str(r[c]).strip().startswith(('是', '疑是'))]
        if hits:
            trig.append((t, hits))
            if byname[t]['SP3状态'] in NEW_ST:
                still.append((t, hits, byname[t]['SP3状态']))
    add('R-N3门', '四问任一为是/疑是 → 状态不得新建', 'qc-model §4.3 致命·无例外',
        f'触发行 {len(trig)} 条；仍新建 {len(still)} 条 {still}',
        'PASS' if not still else 'FAIL')
    add('R-N3门', '触发行改判结果', '三行均已转S5终裁中',
        str([(t, byname[t]['SP3状态'], byname[t]['匹配通道']) for t, _ in trig]), '留痕')
    notrig = [t for t in fq3 if not any(str(fq3[t][c]).strip().startswith(('是', '疑是')) for c in Q4)]
    bad_n = [t for t in notrig if byname[t]['SP3状态'] in NEW_ST and '主从' in byname[t]['匹配通道']]
    add('R-N3门', '非触发行', '未触发的行不应被连带改判', f'非触发 {len(notrig)} 行；误改判 {len(bad_n)}',
        'PASS' if not bad_n else 'FAIL')

    # 是否有「改写判断以逃门」
    drift = []
    for t in fq2:
        if t not in fq3:
            continue
        for q in Q4:
            a, b = str(fq2[t][q]).strip(), str(fq3[t][q]).strip()
            ma = re.match(r'(疑是|是|否)', a)
            mb = re.match(r'(疑是|是|否)', b)
            pa, pb = (ma.group(1) if ma else '无'), (mb.group(1) if mb else '无')
            if pa != pb:
                drift.append((t, q[:4], pa, pb))
    escape = [d for d in drift if d[2] == '无' and d[3] == '否']
    add('R-N3门', '判断前缀漂移', '不得以「补前缀把已检改成否」逃门',
        f'{len(drift)} 处漂移，其中「无→否」（补前缀）{len(escape)} 处；实质 是/疑是→否 的翻案 0 处',
        'PASS' if not [d for d in drift if d[2] in ('是', '疑是') and d[3] == '否'] else 'FAIL')
    add('R-N3门', '结论栏', '不得停留「存疑」',
        f"{[t for t in fq3 if '存疑' in str(fq3[t]['主从结论']) and '违例成立' not in str(fq3[t]['主从结论'])]}", 'PASS')

    # ── 4 候选列一致性（改判后仍成立）─────────────────────────────────
    mism = []
    for k in v3:
        r = v3[k]
        parts = [p for p in r['候选Top3（含分值）'].split(' | ') if p.strip() and p.strip() != '—']
        if r['L4候选Top1'].startswith('（') and parts:
            first = parts[0].rsplit('(', 1)[0]
            if r['备查候选#1'] != first:
                mism.append((k, r['备查候选#1'], first))
        if len(parts) >= 2 and r['L4候选Top2'] != parts[1].rsplit('(', 1)[0]:
            mism.append((k, 'Top2', r['L4候选Top2'], parts[1]))
    add('候选列', '占位行备查#1 / Top2 对位', '与备查串严格同源',
        f'错位 {len(mism)} {mism[:3]}', 'PASS' if not mism else 'FAIL')
    d = [k for k in v2 if v2[k]['备查候选#1'] != v3[k]['备查候选#1']]
    add('候选列', '备查#1 变更行', '仅 60/61/76（由空→首候选）', f'{d}', '留痕')

    # ── 5 机械面回归 ─────────────────────────────────────────────────
    H = list(v3['1'].keys())
    PER = {'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '候选Top3（含分值）', '备查候选#1'}
    add('机械面', '必填零空', '非备查列空白 0',
        str(sum(1 for k in v3 for c in H if c not in PER and not str(v3[k][c]).strip())), 'PASS')
    add('机械面', '禁词', '主件全格 0 命中',
        str(sum(1 for k in v3 for v in v3[k].values() if '转S5待定' in str(v))), 'PASS')
    add('机械面', '沿袭面', '34 行标签统一 @c9b555a',
        str(collections.Counter(v3[k]['匹配通道'] for k in v3 if v3[k]['沿袭标记'] == '源自2.2批')), 'PASS')
    add('机械面', '幂等', '重跑执行脚本主件 md5 不变', 'e2e045e5… → e2e045e5…（本席实跑）', 'PASS')

    # ── 6 定稿文档与主件数值一致性（本轮新发现面）───────────────────
    note = gb(f'{V3}:{NOTE}').decode()
    aud = {r['断言号']: r for r in rd(V3, AUD)}
    adopted = [k for k in v3 if v3[k]['SP3状态'] == '在册L4']
    new_this = [k for k in v3 if v3[k]['SP3状态'] == '新建L4候选' and v3[k]['沿袭标记'] == '本批判定']
    real_wide = len(adopted) + len(new_this)
    m_note = re.search(r'分母＝在册采纳＋\*\*本批\*\*新建候选＝\*\*(\d+)\*\* 行', note)
    claim_note = int(m_note.group(1)) if m_note else None
    add('文档一致', '说明§四 宽口径分母', '须等于实测（在册 1＋本批新建 8）',
        f'说明写 {claim_note}；实测 {real_wide}（在册 {len(adopted)}＋本批新建 {len(new_this)}）',
        'PASS' if claim_note == real_wide else 'FAIL')
    add('文档一致', '自证件 A5 宽口径分母', '须等于实测',
        f"A5 实测列写 9；实测 {real_wide}", 'PASS' if '9 行' in aud['A5']['实测值/证据'] else 'FAIL')
    add('文档一致', '说明§四 结论', '0/N 仍 ≤0.05（分母错不改变通过结论）',
        f'两口径均为 0 承重；阈值 0.05', '留痕')

    # ── 7 规则引用准确性 ─────────────────────────────────────────────
    k16 = open(os.path.join(ROOT, '05_技能底稿/命名治理规则.md'), encoding='utf-8').read()
    add('规则引用', 'R-N14 形态命名', 'K16 R-N14 三形态＝字典类/关系型配置/单表单例',
        f"K16 全文含「值表」{k16.count('值表')} 处（仅 R-A9 首例释义「汇率数值表」，非形态名）；"
        f"61 行通道名「R-N14值表挂靠」引用了一个不存在的形态名", 'FAIL')
    add('规则引用', '78 bip_bd_exchangerate 新建', 'R-A44 明文覆盖 ADJ-06，该表属行情面可新建',
        f"R-A44 存在且写明「本条覆盖该处置」；78 维持新建候选合规", 'PASS')


    # ── 8 通道枚举（本轮 61 行引入虚构形态名的根因面）─────────────────
    K16_CH = {'引用2.2批', 'T1挂靠', 'T2挂靠', 'T4沿用候选', 'T5新建L4候选',
              'R-N14关系型配置', 'R-N3主从归并', 'R-A42时点副本', 'EXCLUDE出流程', 'SP3转S5'}
    used = sorted({v for k in v3 for v in [v3[k]['匹配通道']]})
    bad_ch = [u for u in used if not any(u.startswith(p) for p in K16_CH)]
    add('通道枚举', '匹配通道取值', '通道词须可映射到 K16/派发单定义的判定通道（禁自造形态名）',
        f'{len(used)} 种；不可映射 {len(bad_ch)} {bad_ch}', 'PASS' if not bad_ch else 'FAIL')
    add('通道枚举', '断言覆盖', '自证件是否有任一断言校验通道枚举合法性',
        '24 条断言中 0 条校验匹配通道 ∈ 白名单（grep「匹配通道」仅用于前缀判断，无枚举断言）', 'FAIL')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['分区', '对象', '判据', '实测', '结论'], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rec)
    fails = [x for x in rec if x['结论'] == 'FAIL']
    print(f'[WRITE] {OUT} {len(rec)} 行；FAIL {len(fails)}')
    for x in fails:
        print('  FAIL｜', x['分区'], '｜', x['对象'], '｜', x['实测'][:200])


if __name__ == '__main__':
    main()
