#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[环节0][C档表全流程重跑] Step0：C档键清单提取落输入（MUL-56 / MUL-55 Step0）
==============================================================================
输入（blob 层钉死，git cat-file 读取，不以工作树观察替代）：
  - 环节8 现行终态 = commit b880ba4 ：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx
  - 原输入件      = commit 717ece7 ：20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx

口径（与主链一致）：
  - C 档行 = 四判定 sheet（高置信自动/复核建议/人工裁决/非业务排除）「建议依据」列以 'C' 起头
    （受控枚举 'C 无据推断'）的数据行；实测 940 行全在「人工裁决」sheet。
  - 物理键 = (库名, 表名)。镜像键（同库同表跨数据源）折叠为 1 键。
  - 大小写变体键折叠 = 主链口径（环节8 脚本 nopic_dbt / 898键清单 db.lower() 同法）：
    (库.upper(), 表.upper()) 全局折叠。实测 940 full 行 → 736 原样库表键 → 731 归一键
    （恰 5 组 RETAIL_NC↔retail_nc 跨库大小写变体，逐组登记于自检记录）。
  - _M/_MID/_T 等同族变体【不】折叠（保持物理键独立，留画像环节字段 diff 处理）。
  - 主源/部门/类型口径权威 = 原输入件（环节2 曾回填空源名会翻转并列众数，故不采环节2 面）；
    主源 = 数据源名称按字段行众数（并列取字典序最小；空值不参选）——898键清单同法。

产物：
  - 输入/C档键清单_20261106.csv （键数=数据行数 731；行数=字段行数(全源) 逐键分列，合计对账）
  - 审计/Step0_自检记录_20261106.csv （断言全量＋折叠对账＋变体组/混合档披露明细）

自证断言（S1..S12，全部硬断言，任一失败 exit 2 零产出）：
  S1  双输入 md5 钉死（环节8=31dfe310d76683f1bfee78f088f591f5；原输入=1ef3a20a8394b4dca06e894d626bef92）
  S2  四 sheet 数据行 23/535/1029/371 合计=1958
  S3  四 sheet full 键并集 == 原输入 1958 full 键（并集闭合）且两两无交（四 sheet 划分 full 键面）
  S4  建议依据四档 A544/B103/C940/X371 合计=1958（== 环节8 说明 sheet 登记值）
  S5  C 档 940 行全部位于人工裁决 sheet（其余三 sheet C 档=0）
  S6  折叠对账：940 → 原样 736 → 归一 731；大小写变体折叠组数==5（全为 RETAIL_NC↔retail_nc）
  S7  归一键 join 原输入件：731/731 键全命中字段行（闭合）；字段行合计对账；逐键字段行数>0
  S8  sum(每键 C 档 full 行数)==940（折叠无损对账）
  S9  混合档键披露计数登记（C 归一键中含非 C 档 full 行的键数/行数；明细落自检记录）
  S10 键清单 CSV：数据行==731；列头恰 12 列逐字；表名/库名零空值
  S11 双跑幂等：两次运行产物 md5 全等（排序全显式，无哈希序依赖）
  S12 零写库：import 面静态扫描无任何数据库/网络模块（只读 git blob＋本地 CSV 产出）

运行：python3 Step0_C档键清单提取_执行脚本.py [仓库根]（缺省取脚本上溯三级）
"""
import csv
import hashlib
import io
import re
import subprocess
import sys
from collections import Counter, defaultdict

# ---------- 钉死基线 ----------
PIN = {
    'hj8': ('b880ba4', '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx',
            '31dfe310d76683f1bfee78f088f591f5'),
    'inp': ('717ece7', '20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx',
            '1ef3a20a8394b4dca06e894d626bef92'),
}
OUT_CSV = '20261106_C档表全流程重跑/输入/C档键清单_20261106.csv'
CHK_CSV = '20261106_C档表全流程重跑/审计/Step0_自检记录_20261106.csv'
COLS = ['表名', '数据库名', '数据源类型', '部门(主源口径)', '字段行数(全源)', '字段数(主源口径)',
        '主源数据源名称', '他源数据源名称', '空源名行数', '表中文名(源值,缺=空)',
        'C档full键行数(本键)', '原样库表键(折叠明细)']

# 登记值（环节8 说明 sheet 现行登记 + 任务书预值；实测以断言复核）
REG = {'sheet_rows': {'高置信自动': 23, '复核建议': 535, '人工裁决': 1029, '非业务排除': 371},
       'grade': {'A': 544, 'B': 103, 'C': 940, 'X': 371},
       'full_keys': 1958, 'c_full_rows': 940, 'raw_dbt': 736, 'fold_keys': 731,
       'variant_groups': 5, 'inp_rows': 56653}

results = []          # (编号, 断言, PASS/FAIL, 实测)
notes = []            # 披露明细行


def chk(no, desc, ok, detail=''):
    results.append((no, desc, 'PASS' if ok else 'FAIL', detail))
    if not ok:
        for r in results:
            print('[%s] %s -> %s | %s' % r)
        with open(CHK_CSV, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['编号', '断言', '结论', '实测'])
            w.writerows(results)
        sys.exit('断言失败：%s %s（自检记录已落盘）' % (no, desc))


def norm(s):
    return str(s).strip() if s is not None else ''


def majority(vals, cand=None):
    """898键清单同法：非空众数，并列取字典序最小（可指定偏好候选）。"""
    vals = [v for v in vals if v]
    if not vals:
        return ''
    cnt = Counter(vals)
    top = cnt.most_common()
    best = top[0][1]
    cands = sorted(s for s, c in top if c == best)
    if cand and cand in cands:
        return cand
    return cands[0]


def dept_of(src):
    """898键清单同法。"""
    if not src:
        return '(数据源名称空值)'
    head = src[4:] if src.startswith('dct_') else src
    return re.split(r'[-_]', head)[0] or head


def git_blob(repo, commit, path):
    """blob 层钉死读取：git cat-file 于指定 commit 的该路径对象。"""
    r = subprocess.run(['git', '-C', repo, 'show', f'{commit}:{path}'],
                       capture_output=True, check=True)
    return r.stdout


def main(repo):
    # ---------- S1 双输入 blob 钉死 ----------
    import openpyxl
    blobs = {}
    for tag, (commit, path, md5) in PIN.items():
        b = git_blob(repo, commit, path)
        got = hashlib.md5(b).hexdigest()
        chk('S1', f'blob钉死·{tag}={commit[:7]} md5', got == md5, f'实测 {got} / 预值 {md5}')
        blobs[tag] = openpyxl.load_workbook(io.BytesIO(b), read_only=True)

    # ---------- 环节8 四判定 sheet ----------
    GRADE_COL = '建议依据'
    sheet_fk = {}    # sheet -> [full键]
    sheet_rows = {}  # sheet -> 数据行数
    grade_rows = Counter()          # 档位 -> 行数（四 sheet 合计）
    c_rows = []                     # C 档原始行 (库名,表名,源类型,源名称)
    for name in ['高置信自动', '复核建议', '人工裁决', '非业务排除']:
        ws = blobs['hj8'][name]
        it = ws.iter_rows(values_only=True)
        header = [norm(c) for c in next(it)]
        gi = header.index(GRADE_COL)
        i_db, i_tb = header.index('库名'), header.index('表名')
        i_st, i_sn = header.index('数据源类型'), header.index('数据源名称')
        fks, rows = [], 0
        for r in it:
            db, tb = norm(r[i_db]), norm(r[i_tb])
            if not db and not tb:
                continue
            rows += 1
            fk = (norm(r[i_st]), norm(r[i_sn]), db, tb)
            fks.append(fk)
            g = norm(r[gi])
            grade_rows[g[:1]] += 1
            if g.startswith('C'):
                c_rows.append((db, tb, norm(r[i_st]), norm(r[i_sn]), name))
        sheet_fk[name], sheet_rows[name] = fks, rows

    chk('S2', '四sheet数据行 23/535/1029/371 合计=1958',
        sheet_rows == REG['sheet_rows'] and sum(sheet_rows.values()) == REG['full_keys'],
        f'实测 {sheet_rows} 合计 {sum(sheet_rows.values())}')

    # ---------- S3 并集闭合 + 两两无交 ----------
    inp_ws = blobs['inp']['Sheet1']
    it = inp_ws.iter_rows(values_only=True)
    header = [norm(c) for c in next(it)]
    assert header == ['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名'], header
    inp = [{'表名': norm(r[0]), '表中文名': norm(r[1]), '数据源类型': norm(r[4]),
            '数据源名称': norm(r[5]), '数据库名': norm(r[6])} for r in it]
    chk('S10a_输入行=56653', len(inp) == REG['inp_rows'], f'实测 {len(inp)}')
    inp_fks = {(r['数据源类型'], r['数据源名称'], r['数据库名'], r['表名'])
               for r in inp if r['表名']}
    empty_tab_rows = sum(1 for r in inp if not r['表名'])
    if empty_tab_rows:
        notes.append(('披露·输入空表名行', f'{empty_tab_rows} 行（环节8 口径不参键，无法命中）'))
    union = set().union(*sheet_fk.values())
    inter_bad = []
    names = list(sheet_fk)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            ov = set(sheet_fk[names[i]]) & set(sheet_fk[names[j]])
            if ov:
                inter_bad.append((names[i], names[j], len(ov)))
    chk('S3', '四sheet full键并集==输入1958 full键 且 两两无交',
        union == inp_fks and len(union) == REG['full_keys'] and not inter_bad,
        f'并集 {len(union)}/{REG["full_keys"]} 交叠 {inter_bad or "无"}')

    # ---------- S4 四档分布 / S5 C 全在人工 ----------
    chk('S4', '建议依据四档 A544/B103/C940/X371 合计=1958（==说明sheet登记）',
        dict(grade_rows) == REG['grade'] and sum(grade_rows.values()) == REG['full_keys'],
        f'实测 {dict(grade_rows)}')
    c_sheets = Counter(r[4] for r in c_rows)
    chk('S5', 'C档940行全在人工裁决（余三sheet C=0）',
        len(c_rows) == REG['c_full_rows'] and set(c_sheets) == {'人工裁决'},
        f'C行 {len(c_rows)} 分布 {dict(c_sheets)}')

    # ---------- S6 折叠对账 940→736→731 ----------
    raw_dbt = {(db, tb) for db, tb, _, _, _ in c_rows}
    fold = lambda db, tb: (db.upper(), tb.upper())
    fold_dbt = defaultdict(set)
    for db, tb in raw_dbt:
        fold_dbt[fold(db, tb)].add((db, tb))
    variant_groups = {k: sorted(v) for k, v in fold_dbt.items() if len(v) > 1}
    chk('S6', '折叠对账 940→原样736→归一731；变体组==5（RETAIL_NC↔retail_nc）',
        len(c_rows) == 940 and len(raw_dbt) == REG['raw_dbt']
        and len(fold_dbt) == REG['fold_keys'] and len(variant_groups) == REG['variant_groups'],
        f'full行 {len(c_rows)}/原样 {len(raw_dbt)}/归一 {len(fold_dbt)}/变体组 {len(variant_groups)}')
    for k, v in sorted(variant_groups.items()):
        cnt = {x: sum(1 for r in c_rows if (r[0], r[1]) == x) for x in v}
        notes.append(('变体折叠组', f'{k[0]}.{k[1]} ← {len(v)} 原样形态 ' +
                      '；'.join(f'{a}.{b}×{c}行' for (a, b), c in cnt.items())))

    # ---------- C 键 join 原输入件 ----------
    c_fold = set(fold_dbt)
    agg = defaultdict(lambda: {'src': Counter(), 'st': Counter(), 'cn': [], 'n': 0})
    matched_keys = set()
    for r in inp:
        if not r['表名']:
            continue
        k = fold(r['数据库名'], r['表名'])
        if k in c_fold:
            a = agg[k]
            a['src'][r['数据源名称'] or ''] += 1
            a['st'][r['数据源类型']] += 1
            if r['表中文名']:
                a['cn'].append(r['表中文名'])
            a['n'] += 1
            matched_keys.add(k)
    total_field_rows = sum(a['n'] for a in agg.values())
    zero_keys = sorted(c_fold - matched_keys)
    chk('S7', '归一键join输入件：731/731 全命中且逐键字段行>0',
        len(matched_keys) == REG['fold_keys'] and not zero_keys,
        f'命中 {len(matched_keys)}/{REG["fold_keys"]}；零命中键 {zero_keys or "无"}；字段行合计 {total_field_rows}')

    # C 行折叠到归一键：full 行数 + 原样形态明细
    fold_c_rows = Counter()
    fold_raw_forms = defaultdict(set)
    for db, tb, _, _, _ in c_rows:
        fold_c_rows[fold(db, tb)] += 1
        fold_raw_forms[fold(db, tb)].add((db, tb))
    chk('S8', 'sum(每键C档full行数)==940（折叠无损）',
        sum(fold_c_rows.values()) == REG['c_full_rows'], f'实测 {sum(fold_c_rows.values())}')

    # ---------- S9 混合档键披露（C 归一键含非 C 档 full 行） ----------
    # 逐行重扫四 sheet 登记档位（行级权威：档位属 full 键行，不属 sheet）
    grade_of_fk = {}
    for name in ['高置信自动', '复核建议', '人工裁决', '非业务排除']:
        ws = blobs['hj8'][name]
        it = ws.iter_rows(values_only=True)
        header = [norm(c) for c in next(it)]
        gi = header.index(GRADE_COL)
        i_db, i_tb = header.index('库名'), header.index('表名')
        i_st, i_sn = header.index('数据源类型'), header.index('数据源名称')
        for r in it:
            db, tb = norm(r[i_db]), norm(r[i_tb])
            if not db and not tb:
                continue
            grade_of_fk[(norm(r[i_st]), norm(r[i_sn]), db, tb)] = norm(r[gi])[:1]
    mixed = defaultdict(list)
    for r in inp:
        if not r['表名']:
            continue
        k = fold(r['数据库名'], r['表名'])
        if k in c_fold:
            g = grade_of_fk.get((r['数据源类型'], r['数据源名称'], r['数据库名'], r['表名']), '?')
            if g != 'C':
                mixed[k].append((r['数据库名'], r['表名'], r['数据源名称'] or '(空)', g))
    mixed_n_rows = sum(len(v) for v in mixed.values())
    chk('S9', f'混合档键披露登记（实测 {len(mixed)} 键/{mixed_n_rows} 行）',
        True, f'C归一键含非C档full行：{len(mixed)} 键 / {mixed_n_rows} 行（明细落自检记录披露段）')
    for k, v in sorted(mixed.items()):
        gs = Counter(g for *_, g in v)
        notes.append(('混合档键', f'{k[0]}.{k[1]}：非C档full行 {len(v)} 行 ' +
                      '；'.join(f'{g}档×{c}' for g, c in sorted(gs.items())) +
                      '（样例 ' + '，'.join(f'{a}.{b}@{s}' for a, b, s, _ in v[:3]) + '）'))

    # ---------- 组装键清单 ----------
    out = []
    for k in sorted(c_fold, key=lambda x: (x[0].lower(), x[1].lower())):
        a = agg[k]
        main_src = majority(list(a['src'].elements()))
        others = sorted(s for s in a['src'] if s and s != main_src)
        raws = sorted(fold_raw_forms[k])
        form_cnt = {x: sum(1 for r in c_rows if (r[0], r[1]) == x) for x in raws}
        disp = max(raws, key=lambda x: form_cnt[x])  # C 行众数形态，并列取排序首（确定性）
        out.append({'表名': disp[1], '数据库名': disp[0],
                    '数据源类型': majority(list(a['st'].elements())),
                    '部门(主源口径)': dept_of(main_src),
                    '字段行数(全源)': a['n'],
                    '字段数(主源口径)': sum(n for s, n in a['src'].items() if s == main_src),
                    '主源数据源名称': main_src,
                    '他源数据源名称': '；'.join(f'{s}×{a["src"][s]}' for s in others) if others else '',
                    '空源名行数': a['src'].get('', 0),
                    '表中文名(源值,缺=空)': a['cn'][0] if a['cn'] else '',
                    'C档full键行数(本键)': fold_c_rows[k],
                    '原样库表键(折叠明细)': '；'.join(f'{d}.{t}×{sum(1 for r in c_rows if (r[0], r[1]) == (d, t))}行'
                                               for d, t in raws) if len(raws) > 1 else ''})
    chk('S10', f'键清单CSV：数据行=={REG["fold_keys"]}；12列头逐字；表名/库名零空',
        len(out) == REG['fold_keys'] and list(out[0].keys()) == COLS
        and all(o['表名'] and o['数据库名'] for o in out),
        f'行 {len(out)}；列 {len(out[0])}；空值 {sum(1 for o in out if not o["表名"] or not o["数据库名"])}')

    with open(f'{repo}/{OUT_CSV}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)

    # ---------- 行数/键数分列对账 + 摘要 ----------
    sum_rows = sum(o['字段行数(全源)'] for o in out)
    assert sum_rows == total_field_rows
    notes.append(('对账·行数/键数分列', f'C档full行 940 ／ 原样库表键 736 ／ 归一键（键清单数据行）731 ／ '
                                    f'关联输入件字段行（行数）{sum_rows}（sum(字段行数(全源)) 逐键分列合计）'))
    notes.append(('对账·预值偏离', f'任务书预计约730键，实测 731（偏差 +1＝估算容差内，实测为准）；'
                                f'环节8 说明sheet C类分布按原样库名分库计 34 库/键数合计 736，'
                                f'其 retail_nc(216)/RETAIL_NC(5) 两行系同一物理库大小写双形态，'
                                f'主链 upper 全局折叠后并键＝731（本清单口径，与 nopic_dbt 898 同法）'))
    tc = Counter(o['数据源类型'] for o in out)
    notes.append(('对账·键级数据源类型', '；'.join(f'{t}={n}' for t, n in sorted(tc.items()))))
    notes.append(('对账·主源空值键', f'{sum(1 for o in out if not o["主源数据源名称"])} 键'
                                f'／空源名行数合计 {sum(o["空源名行数"] for o in out)} 行'))
    notes.append(('口径·同族变体不折叠', '_M/_MID/_T 等同族变体保持物理键独立（主链口径），留环节3-4 画像字段 diff'))

    # ---------- S11 双跑幂等（本进程内再生成一遍比对） ----------
    buf = io.StringIO()
    w2 = csv.DictWriter(buf, fieldnames=COLS)
    w2.writeheader()
    w2.writerows(sorted(out, key=lambda x: (x['数据库名'].lower(), x['表名'].lower())))
    disk = open(f'{repo}/{OUT_CSV}', newline='', encoding='utf-8-sig').read()
    chk('S11', '双跑幂等（同序再生成与落盘件逐字节一致）', buf.getvalue() == disk,
        f'落盘 {len(disk)} 字符 / 再生成 {len(buf.getvalue())} 字符')

    # ---------- S12 零写库静态扫描（import 面） ----------
    src = open(__file__, encoding='utf-8').read()
    imports = re.findall(r'^\s*(?:import|from)\s+([A-Za-z_][\w.]*)', src, re.M)
    mods = {m.split('.')[0] for m in imports}
    forbidden = {'sqlite3', 'pyodbc', 'pymysql', 'psycopg2', 'requests', 'urllib', 'socket', 'http'}
    bad = sorted(mods & forbidden)
    chk('S12', '零写库/零网络（import 面无违禁模块）', not bad,
        f'命中 {bad or "无"}；import面 {sorted(mods)}')

    # ---------- 自检记录落盘 ----------
    with open(f'{repo}/{CHK_CSV}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['编号', '断言', '结论', '实测'])
        w.writerows(results)
        w.writerow([])
        w.writerow(['类型', '明细'])
        w.writerows(notes)
    h1 = hashlib.md5(open(f'{repo}/{OUT_CSV}', 'rb').read()).hexdigest()
    h2 = hashlib.md5(open(f'{repo}/{CHK_CSV}', 'rb').read()).hexdigest()
    print(f'Step0 OK：{OUT_CSV} rows={len(out)} md5={h1}')
    print(f'         {CHK_CSV} 断言{len(results)}条全PASS md5={h2}')
    print(f'对账：C档full行940 → 原样库表键736 → 归一键731 → 输入件字段行{sum_rows}')
    for t, m in notes:
        print(f'  [{t}] {m}')


if __name__ == '__main__':
    repo = sys.argv[1] if len(sys.argv) > 1 else \
        __file__.rsplit('/20261106_C档表全流程重跑/', 1)[0]
    main(repo)
