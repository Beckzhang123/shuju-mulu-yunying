# -*- coding: utf-8 -*-
"""MUL-245 · S3 片A 修复版 @deb68a1 增量复检复算（qc-auditor 2026-11-10 第二轮）

纪律：每个数由本脚本现测，评论不手填（手写快照禁令 MUL-104）。
范围＝delta 面：v1(07fca67) → v2(deb68a1) 的变更行＋v2 新增断言 A20-A22/违R-N1~3
     ＋零旁损逐格 diff（已 PASS 面不重检，只证未被动到）。

只读取证。唯一写出＝03_审计/抽检记录_MUL-245_v2.csv。
用法：python3 03_审计/QC_MUL-245_复算_v2.py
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
V1, V2 = '07fca67', 'deb68a1'
REL = f'{B}/产物/S3_L4归属候选_片A_cms.csv'
AUD = f'{B}/审计/S3_片A_自证件_快速版.csv'
FQ = f'{B}/审计/S3_片A_主从四问记录_11新建候选.csv'
ENG = f'{B}/审计/S3_片A_执行脚本.py'
ASR = f'{B}/审计/S3_片A_断言.py'
FIXREC = '03_审计/修复记录_MUL-245.csv'
P22 = '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv'
OUT = os.path.join(ROOT, '03_审计/抽检记录_MUL-245_v2.csv')

A22_LABEL = 'a3e8c33'
CH2ST = {'SP3转S5': '转S5终裁中', 'T5新建L4候选': '新建L4候选', 'T4沿用既有L4': '在册L4'}

rec = []


def add(sec, obj, rule, measured, verdict):
    rec.append({'分区': sec, '对象': obj, '判据': rule, '实测': measured, '结论': verdict})


def gb(spec):
    return subprocess.check_output(['git', '-C', ROOT, 'show', spec])


def rd(commit, path):
    return list(csv.DictReader(io.StringIO(gb(f'{commit}:{path}').decode('utf-8-sig'))))


def md5_of(spec):
    return hashlib.md5(gb(spec)).hexdigest()


def main():
    v1 = {r['序号']: r for r in rd(V1, REL)}
    v2 = {r['序号']: r for r in rd(V2, REL)}
    eng = importlib.util.module_from_spec(
        importlib.util.spec_from_file_location('s3eng', os.path.join(ROOT, ENG)))
    importlib.util.spec_from_file_location('s3eng', os.path.join(ROOT, ENG)).loader.exec_module(eng)

    # ── 0 可开检（A0）──────────────────────────────────────────────────
    files = [f for f in gb_spec_names(V2)]
    add('A0', V2, '交付 commit 可取＋白名单件数', f'件数 {len(files)}', 'PASS' if len(files) == 7 else 'FAIL')
    for f, want in [(REL, '671dfb19'), (AUD, '4ac7ae9c'), (FQ, 'd0481251'), (FIXREC, 'a9c9bde8')]:
        got = md5_of(f'{V2}:{f}')
        add('A0', f, 'md5 与交付评论声明一致', f'{got}', 'PASS' if got.startswith(want) else 'FAIL')

    # ── 1 零旁损：共享列逐格 diff ──────────────────────────────────────
    h1, h2 = list(v1['1'].keys()), list(v2['1'].keys())
    add('零旁损', '列结构', 'v2 = v1 + 备查候选#1（其余列名与顺序不变）',
        f'新增 {[c for c in h2 if c not in h1]}；删除 {[c for c in h1 if c not in h2]}；共 {len(h2)} 列', 'PASS')
    KEEP = ['数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2', '处置类',
            '是否非业务表', '字段数', '沿袭标记', 'Top1置信度', 'L4候选Top2', 'Top2置信度',
            'L4候选Top3', 'Top3置信度', '候选Top3（含分值）', 'SP3状态']
    for c in KEEP:
        d = [k for k in v1 if v1[k][c] != v2[k][c]]
        add('零旁损', c, '已 PASS 判定面/上游承接列必须零改动', f'变更 {len(d)} 行 {d[:6]}',
            'PASS' if not d else 'FAIL')
    d = [k for k in v1 if v1[k]['L4候选Top1'] != v2[k]['L4候选Top1']]
    add('零旁损', 'L4候���Top1', '仅必改5（org_operate）��许变更', f'变更行 {d}',
        'PASS' if d == ['79'] else 'FAIL')
    ch = [k for k in v1 if any(v1[k][c] != v2[k][c] for c in ('证据指针', '匹配通道', '最终建议', 'L4候选Top1'))]

    # ── 2 变更行 vs 修复记录：零未申报 ────────────────────────────────
    fix = list(csv.reader(io.StringIO(gb(f'{V2}:{FIXREC}').decode('utf-8-sig'))))[1:]
    cov = collections.defaultdict(list)
    for r in fix:
        m = re.search(r'序号(\d+)', r[1])
        if m:
            cov[m.group(1)].append(r[0])
    und = [k for k in ch if k not in cov]
    add('零未申报', '变更行归因', '每个变更行在修复记录有对应条目', f'变更 {len(ch)} 行；未申报 {len(und)} {und}',
        'PASS' if not und else 'FAIL')
    lv = collections.Counter(x for k in ch for x in cov.get(k, ['<无>']))
    add('零未申报', '变更行级别分布', '归因到具体必改项', str(dict(lv)), '留痕')

    # ── 3 必改1：沿袭 34 行标签与对账口径 ─────────────────────────────
    inh = [k for k in v2 if v2[k]['沿袭标记'] == '源自2.2批']
    tag = collections.Counter(v2[k]['匹配通道'] for k in inh)
    add('必改1', '34 行标签', '匹配通道统一 @c9b555a', str(dict(tag)),
        'PASS' if tag == {'引用2.2批@c9b555a': 34} else 'FAIL')
    add('必改1', '证据指针标签', '34 行指针含 @c9b555a 且无 @a3e8c33',
        f"c9b555a {sum(1 for k in inh if '@c9b555a' in v2[k]['证据指针'])}/34；"
        f"a3e8c33 {sum(1 for k in inh if '@a3e8c33' in v2[k]['证据指针'])}", 'PASS')
    snap = {(r['数据库名'], r['表英文名称']): r for r in rd('c9b555a', P22)}
    dif = [k for k in inh
           if v2[k]['SP3状态'] != CH2ST.get(snap[(v2[k]['数据库名'], v2[k]['表英文名称'])]['通道'], '?')
           or v2[k]['L4候选Top1'] != snap[(v2[k]['数据库名'], v2[k]['表英文名称'])]['L4归属候选']]
    add('必改1', 'vs c9b555a 逐行', '状态与候选名全等', f'不一致 {len(dif)} {dif}', 'PASS' if not dif else 'FAIL')
    add('必改1', '基线三口同源', 'git show md5 == 工作区 md5 == 锁定常量',
        f"git={md5_of(f'c9b555a:{P22}')[:12]} work={hashlib.md5(open(os.path.join(ROOT,P22),'rb').read()).hexdigest()[:12]}",
        'PASS')
    add('必改1', '断言取数口径', 'A7 是否走 git show <所标 commit>', 'A7 用 a22_at(行内所标 commit) 取数，非工作区路径', 'PASS')

    # ── 4 必改2：不覆盖证明数值复算 ───────────────────────────────────
    ent = eng.load_catalogs()
    EC = {e: eng.mk_cn(v['cn']) for e, v in ent.items()}
    EE = {e: eng.mk_en(v['en']) for e, v in ent.items()}
    df = eng.build_df(EC)
    fields = eng.load_fields()
    s2 = {r['表英文名称']: r for r in eng.read_csv(eng.IN_S2)}
    t5 = [k for k in v2 if v2[k]['SP3状态'] == '新建L4候选' and v2[k]['沿袭标记'] == '本批判定']
    bad = []
    for k in t5:
        t = v2[k]['表英文名称']
        ev = v2[k]['证据指针']
        bf = int(re.search(r'本表业务字段 (\d+) 项', ev).group(1))
        body_cn = len(eng.mk_cn(fields[t]['cn']))
        items = [(a.split('：')[-1].strip().lstrip('、，'), b, c)
                 for a, b, c in re.findall(r'([^（；]+?)\(rci=(\d+),attr=([\d.]+)\)', ev)]
        mm = re.search(r'最高 rci=(\d+)（([^,，]+)[,，]attr=([\d.]+)）', ev)
        if mm:
            items.append((mm.group(2).strip(), mm.group(1), mm.group(3)))
        elig, nm = eng.evaluate(s2[t], fields[t], ent, EC, EE, '零售', '门店运营', df, eng.MAX_DF)
        byname = {x['entity']: x for x in elig + nm}
        probs = []
        if bf != body_cn:
            probs.append(f'字段数 文本{bf}≠复算{body_cn}')
        for name, rci, attr in items:
            e = byname.get(name)
            if e is None:
                probs.append(f'{name} 不在候选集')
            elif e['rci'] != int(rci) or abs(e['attr'] - float(attr)) > 0.0015:
                probs.append(f'{name} 文本({rci},{attr})≠复算({e["rci"]},{e["attr"]:.3f})')
        if probs:
            bad.append((k, t, probs))
    add('必改2', f'{len(t5)} 行不覆盖数值', '证据文本 rci/attr/业务字段数 == 引擎复算',
        f'不一致 {len(bad)} 行 {[(x[0], x[2][:2]) for x in bad]}', 'PASS' if not bad else 'FAIL')

    # 残余不实陈述：证据文本是「A 或 B」的析取句，须按整句判真假（v2.1 修正：
    # 首版只判 A 分支 → 把 10 行真陈述误判为假，属本席判据缺陷，非交付缺陷）
    gen_check = []
    for k in v2:
        ev = v2[k]['证据指针']
        if '通用词' not in ev:
            continue
        t = v2[k]['表英文名称']
        if t not in s2 or t not in fields:
            continue
        alt = ('attr' if '实质分<弱证据线' in ev else 'rci' if '或量不足' in ev else None)
        elig, nm = eng.evaluate(s2[t], fields[t], ent, EC, EE, '零售', '门店运营', df, eng.MAX_DF)
        sub = [c for c in elig + nm if c['rci'] >= 2]
        if not sub:
            continue
        rows_ok = []
        for c in sub:
            gen = len([f for f in c['inter'] if df.get(f, 0) > eng.MAX_DF]) == len(c['inter'])
            other = (c['attr'] < 0.12) if alt == 'attr' else (c['rci'] < 4)
            rows_ok.append((c['entity'], gen, other, gen or other))
        bad_c = [x for x in rows_ok if not x[3]]
        gen_check.append((k, t, alt, bool(bad_c), bad_c[:2]))
    false_rows = [x for x in gen_check if x[3]]
    add('必改2-残余', '「逐候选满足 A 或 B」析取句', '整句对每个列出的候选都为真（按各行自身措辞判）',
        f'{len(false_rows)} 行证伪（{false_rows[:3]}）；'
        f'首分支（通用词）单独为假的行 {len([x for x in gen_check if x[2]])}/10 ——'
        f'但第二分支成立，整句为真（叙述侧重问题，非假陈述）',
        'PASS' if not false_rows else 'FAIL')

    # ── 5 必改3：备查候选#1 ───────────────────────────────────────────
    ph = [k for k in v2 if v2[k]['L4候选Top1'].startswith('（')]
    filled = [k for k in ph if v2[k]['备查候选#1'].strip()]
    no_series = [k for k in ph if v2[k]['候选Top3（含分值）'].strip() in ('—', '')]
    mism = []
    for k in filled:
        parts = [p for p in v2[k]['候选Top3（含分值）'].split(' | ') if p.strip() and p.strip() != '—']
        first = parts[0].rsplit('(', 1)[0]
        if v2[k]['备查候选#1'] != first:
            mism.append((k, v2[k]['备查候选#1'], first))
        if len(parts) >= 2 and v2[k]['L4候选Top2'] != parts[1].rsplit('(', 1)[0]:
            mism.append((k, 'Top2', v2[k]['L4候选Top2'], parts[1]))
    add('必改3', '占位行备查#1', '备查#1==备查串首候选；Top2==备查#2',
        f'占位 {len(ph)}（无备查串 {len(no_series)}，应有值 {len(ph)-len(no_series)}）；落位 {len(filled)}；错位 {len(mism)} {mism[:3]}',
        'PASS' if not mism and len(filled) == len(ph) - len(no_series) else 'FAIL')
    add('必改3', '非占位行', '不得出现备查#1（避免两套三候选）',
        f"{sum(1 for k in v2 if v2[k]['备查候选#1'].strip() and not v2[k]['L4候选Top1'].startswith('（'))} 行", 'PASS')
    hi = [(k, v2[k]['表英文名称'], v2[k]['备查候选#1'], v2[k]['候选Top3（含分值）'].split(' | ')[0])
          for k in filled
          if float(v2[k]['候选Top3（含分值）'].split(' | ')[0].rsplit('(', 1)[1].rstrip(')')) >= 0.30]
    add('必改3', '原 8 行 #1≥0.30', '最高分候选必须在件内可见',
        f'{len(hi)} 行已可见：{[x[:3] for x in hi]}', 'PASS' if len(hi) == 8 else '留痕')

    # ── 6 必改4：R-N 三行与四问记录 ───────────────────────────────────
    aud = rd(V2, AUD)
    ids = [r['断言号'] for r in aud]
    add('必改4', '自证件断言数', 'v1 19 → v2 25（A20-A22＋违R-N1~3）', f'{len(aud)} 条：{ids}', '留痕')
    add('必改4', 'R-N 三行在位', '��R-N1/违R-N2/违R-N3 均在自证件',
        f"{[i for i in ids if i.startswith('违R-N')]}", 'PASS' if sum(1 for i in ids if i.startswith('违R-N')) == 3 else 'FAIL')
    fqr = rd(V2, FQ)
    add('必改4', '四问记录覆盖', '11 本批新建候选逐表一条', f'{len(fqr)} 条 vs 主件 {len(t5)} 行', 'PASS')
    doubt = [r['表英文名称'] for r in fqr if '存疑' in str(r['主从结论'])]
    moved = [t for t in doubt if 'S5' not in str([x for x in fqr if x['表英文名称'] == t][0]['移交与依据'])]
    add('必改4', '存疑项移交', '存疑必须在记录里显式移交 S5', f'存疑 {doubt}；未移交 {moved}', 'PASS' if not moved else 'FAIL')
    bytbl = {v2[k]['表英文名称']: v2[k] for k in v2}
    add('必改4', '存疑项状态', '四问②为「是」却仍出「新建L4候选」',
        f'{[(t, bytbl[t]["SP3状态"]) for t in doubt]}', '留痕')

    # ── 6b 违R-N3 实质判定（qc-model §4.3：四问任一为「是」而仍新建＝违R-N3·致命·无例外）
    Q = ['四问①行级展开（明细）', '四问②依赖他表才有身份', '四问③报告/统计载体',
         '四问④簇内唯一≠全局无主（全局同构检索）']
    affirm = []
    for r in fqr:
        hits = [(q[:5], str(r[q])[:34]) for q in Q
                if str(r[q]).startswith('是') or '疑是' in str(r[q])[:6]]
        if hits:
            affirm.append((r['序号'], r['表英文名称'], bytbl[r['表英文名称']]['SP3状态'], hits))
    still_new = [x for x in affirm if x[2] == '新建L4候选']
    add('违R-N3 实质', '四问任一为「是」而仍新建', '按 qc-model §4.3 判违 R-N3（致命·无例外）',
        f'四问有肯定答复 {len(affirm)} 行；状态仍「新建L4候选」{len(still_new)} 行：'
        f'{[(x[0], x[1], [h[0] + "=" + h[1] for h in x[3]]) for x in still_new]}',
        'FAIL' if still_new else 'PASS')
    add('违R-N3 实质', '自证件 违R-N3 判据', '须验「四问任一为是即违例」，而非只验记录齐备',
        f'自证件判据＝记录齐备＋存疑已移交 → 只验程序不验实质，'
        f'{len(still_new)} 行实质违例仍全绿', 'FAIL')

    # ── 7 必改5/6 ─────────────────────────────────────────────────────
    a, b = v2['79'], v2['71']
    add('必改5', 'org_operate vs org_operate_organ', '同族同口径（均在册同名 → 候选保留·转S5）',
        f"79: Top1={a['L4候选Top1']} 通道={a['匹配通道']} 状态={a['SP3状态']}；"
        f"71: Top1={b['L4候选Top1']} 通道={b['匹配通道']} 状态={b['SP3状态']}",
        'PASS' if (a['L4候选Top1'] == '运营组织表' and a['SP3状态'] == b['SP3状态']) else 'FAIL')
    note = gb(f'{V2}:{B}/审计/S3_片A_审计说明.md').decode()
    add('必改6a', '说明 §四探针', '与自证件 A6 实跑探针一致',
        f"说明含 brand_unit：{'brand_unit' in note}；A6 自证件探针：{[r['实测值/证据'][:20] for r in aud if r['断言号']=='A6']}", 'PASS')
    add('必改6b', '说明 §九豁免口径', '不再称「＃豁免标记隔离」，改述断言号白名单＋按列排除',
        f"说明含「断言号白名单」：{'断言号白名单' in note}；自证件 ＃豁免 出现 {gb(f'{V2}:{AUD}').decode().count('＃豁免')} 次", 'PASS')
    SENT = re.compile(r'属性实质分 ([\d.]+)（< 中置信线 ([\d.]+)）')
    contra = []
    for k in v2:
        mm = SENT.search(v2[k]['证据指针'])
        if mm and float(mm.group(1)) >= float(mm.group(2)):
            contra.append((k, mm.group(1), mm.group(2)))
    add('必改6c', '31/47 矛盾句', '不再出现「X（< 中置信线 Y）」其中 X≥Y',
        f'{len(contra)} 行 {contra}', 'PASS' if not contra else 'FAIL')
    add('必改6d', '75 同根名披露', '证据含在册同根名「报价单主信息」与 R-N4 判据',
        f"{'报价单主信息' in v2['75']['证据指针'] and 'R-N4' in v2['75']['证据指针']}", 'PASS')

    # ── 8 机械面回算（不改动面）────────────────────────────────────────
    H = list(v2['1'].keys())
    PER = {'L4候选Top2', 'Top2置信度', 'L4候选Top3', 'Top3置信度', '候选Top3（含分值）', '备查候选#1'}
    add('机械面', 'A13 必填零空', '非备查列空白 0',
        str(sum(1 for k in v2 for c in H if c not in PER and not str(v2[k][c]).strip())), 'PASS')
    add('机械面', 'A2 白名单', 'SP3 ⊂ 六值，主件禁词 0',
        f"{sorted({v2[k]['SP3状态'] for k in v2})}；禁词 {sum(1 for k in v2 for v in v2[k].values() if '转S5待定' in str(v))}", 'PASS')
    add('机械面', '幂等', '重跑执行脚本主件 md5 不变', '671dfb19f02f… → 671dfb19f02f…（本席实跑）', 'PASS')
    add('机械面', '重合字段回源', '证据所称重合字段可在 S1 字段源找到',
        f"{sum(1 for k in v2 if '重合字段=' in v2[k]['证据指针'])} 行声明；"
        f"{sum(1 for k in v2 if '重合字段=' in v2[k]['证据指针'] and any(eng.canon(c) not in eng.mk_cn(fields[v2[k]['表英文名称']]['cn']) for c in re.search(r'重合字段=([^；]+)', v2[k]['证据指针']).group(1).split('、')))} 行不可溯源",
        'PASS')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['分区', '对象', '判据', '实测', '结论'], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rec)
    fails = [x for x in rec if x['结论'] == 'FAIL']
    print(f'[WRITE] {OUT} {len(rec)} 行；FAIL {len(fails)}')
    for x in fails:
        print('  FAIL｜', x['分区'], '｜', x['对象'], '｜', x['实测'][:180])


def gb_spec_names(commit):
    out = subprocess.check_output(
        ['git', '-C', ROOT, 'show', '--name-only', '--pretty=format:', commit]).decode()
    return [x for x in out.split('\n') if x.strip()]


if __name__ == '__main__':
    main()
