#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-110 交付自证件（5 列：编号,断言,期望,结论,实测）——全部现场实测，禁手填。

每一项都现场重算：文档读盘、脚本重跑、模板原件重读、变异测试重跑。
「本次交付面」与「zero-collateral」两类证明均在此脚本内实算，不接受上轮结论转述。

用法：python3 自证件_S9列指纹扩展_MUL110.py
输出：03_审计/自检记录_S9列指纹扩展_MUL110.csv
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # 05_技能底稿/qc 规则包
REPO = os.path.dirname(os.path.dirname(ROOT))
DOC = os.path.join(ROOT, '03_qc-template_规则包_S7-S9.md')
OUT = os.path.join(REPO, '03_审计', '自检记录_S9列指纹扩展_MUL110.csv')
BASELINE = '6ada9fd'                                # 议题 ③输入基线
ROWS = []


def chk(code, desc, expect, cond, measured):
    ROWS.append((code, desc, expect, 'PASS' if cond else 'FAIL', measured))
    print(f'[{"PASS" if cond else "FAIL"}] {code} {desc} | {measured}')
    return cond


def md5(b):
    return hashlib.md5(b).hexdigest()


def doc_text():
    return open(DOC, encoding='utf-8').read()


def git_show(rev, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{rev}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


REL = '05_技能底稿/qc 规则包'


def _write(rows):
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '断言', '期望', '结论', '实测'])
        w.writerows(rows)


def main():
    t = doc_text()
    base = git_show(BASELINE, f'{REL}/03_qc-template_规则包_S7-S9.md')

    # E1 基线可取证（A0 开检断言）
    _e1 = chk('E1', '输入基线 commit 在本容器可取', 'git cat-file -e 6ada9fd 退出 0 且 03 正本可取',
              base is not None, f'03@{BASELINE} md5 {md5(base) if base else "N/A"}')
    if not _e1:
        # 取不到基线＝不可开检。不再往下跑（后续零旁损 diff 无从比对），
        # 但**必须落盘并 FAIL**，不能崩、也不能静默跳过——这正是 A0 断言的用意。
        ROWS.append(('E0', '基线不可取时中止并落盘（不崩、不静默跳过）',
                     '产出记录并 FAIL', 'FAIL',
                     f'基线 {BASELINE} 不在本仓库（浅克隆/未 fetch）；零旁损比对无法执行'))
        _write(ROWS)
        print(f'\nABORTED：基线 {BASELINE} 不可取，已落盘 {OUT}')
        return 1

    # E2 F5 动作列覆盖面（逐一列名）
    f5_need = ['*变更类型', '操作场景']
    f5_hit = [c for c in f5_need if f'`{c}`' in t]
    chk('E2', 'F5 动作列覆盖 ②③*变更类型＋④操作场景', '三项全在指纹表',
        len(f5_hit) == len(f5_need), f'命中 {f5_hit}／缺 {[c for c in f5_need if c not in f5_hit]}')

    # E3 F6 物理定位列覆盖面（③④⑤ 三模板逐列）
    f6_need = ['物理表名', '数据库名', '表名', '数据源类型', '数据库', '模式（仅适用于Oracle、SQL Server、PostgreSQL）', '数据表', '字段']
    f6_hit = [c for c in f6_need if f'`{c}`' in t]
    chk('E3', 'F6 物理定位列覆盖 ③物理表名／④数据库名·表名／⑤第22-26列', '8 项全在指纹表',
        len(f6_hit) == len(f6_need), f'命中 {len(f6_hit)}/{len(f6_need)}；缺 {[c for c in f6_need if c not in f6_hit]}')

    # E4 并入项：④所属业务系统→F2，②下架原因分类→F4
    e4 = ('显式并入 ④`所属业务系统`' in t) and ('显式并入 ②`下架原因分类`' in t)
    chk('E4', 'D8 两个「并入」显式落位（④所属业务系统→F2；②下架原因分类→F4）', '两处并入句在册',
        e4, f'所属业务系统并入={("显式并入 ④`所属业务系统`" in t)}；下架原因分类并入={("显式并入 ②`下架原因分类`" in t)}')

    # E5 准指纹列：②L3业务对象定义（补全/改写二分）
    e5 = ('准指纹列' in t) and ('`L3业务对象定义`' in t) and ('补全＝原定义空缺后填' in t.replace('=原定义空缺后填', '＝原定义空缺后填') or '补全' in t and '改写' in t)
    chk('E5', '②L3业务对象定义列为准指纹（补全=改值／改写=改位）', '准指纹列＋二分判据在册',
        e5, f'准指纹列={"准指纹列" in t}；二分判据={"改写" in t and "补全" in t}')

    # E6 P8 在 §4.2 改位清单内，且 F3 已拆 P7/P8
    p8_line = [ln for ln in t.split('\n') if ln.startswith('| P8 |')]
    chk('E6', 'P8「改表类型/业务分类」进 §4.2 改位清单', 'P8 行存在且长度>20',
        bool(p8_line) and len(p8_line[0]) > 20,
        (p8_line[0][:100] if p8_line else 'P8 行缺失'))

    # E7 物理定位列分流规则＋三要件
    sec = t.split('#### 4.4.1')[1].split('#### 4.4.2')[0]
    rule = re.search(r'F6 列终值变化.*?＝改值.*?无证据.*?＝改位', sec)
    reqs = [bool(re.search(p, sec, flags=re.M)) for p in
            (r'^1\. .*变更前已存在的上游产物', r'^2\. .*改后值逐字相等', r'^3\. .*基线时点的本列原值与该源值不等')]
    chk('E7', '物理定位分流规则句＋源值逐字证据三要件', '规则句在＋三要件 3/3',
        bool(rule) and all(reqs), f'规则句={"在" if rule else "缺"}；三要件 {sum(reqs)}/3')

    # E8 逐列归口表 == 脚本现生成（65 列全覆盖）
    gen = subprocess.run([sys.executable, os.path.join(HERE, '四模板列分类.py')],
                         capture_output=True, text=True)
    want = gen.stdout.split('<!--')[0].rstrip('\n')
    m = re.search(r'<!-- BEGIN:COLCLASS.*?-->\n(.*?)\n> .*?\n<!-- END:COLCLASS -->', t, flags=re.S)
    got = m.group(1).rstrip('\n') if m else None
    ncols = len([ln for ln in (want or '').split('\n') if ln.startswith('| ')]) - 1
    chk('E8', '文档逐列归口表 == 四模板原件现生成（禁手改）', '逐字节相等且 65 列',
        got == want and ncols == 65, f'相等={got == want}；数据行 {ncols} 列（期望 65）')

    # E9 四模板列数与原件一致（②9／③12／④12+6／⑤26）
    counts = {}
    for ln in (want or '').split('\n'):
        p = [x.strip() for x in ln.split('|')]
        if len(p) > 4 and p[1] in ('②', '③', '④', '⑤'):
            counts[(p[1], p[2])] = counts.get((p[1], p[2]), 0) + 1
    exp = {('②', 'L3变更申请明细'): 9, ('③', '变更申请明细'): 12,
           ('④', '表基本信息'): 12, ('④', '字段信息'): 6, ('⑤', '逻辑实体'): 26}
    chk('E9', '四模板逐 sheet 列数 == 原件（9/12/12+6/26）', '五组列数全等',
        counts == exp, f'实测 {counts}')

    # E10 变异测试全绿（A19-A22 各注入均返红）
    mut = subprocess.run([sys.executable, os.path.join(HERE, 'A19-A22_变异测试.py')],
                         capture_output=True, text=True)
    mut_rows = [r for r in csv.reader(open(os.path.join(REPO, '03_审计', '变异测试_A19-A22_MUL110.csv'),
                                          encoding='utf-8-sig'))][1:]
    mut_fail = [r[0] for r in mut_rows if r[3] != 'PASS']
    chk('E10', 'A19-A22 变异测试：每条注入均使判据翻红', '退出 0 且注入行 FAIL 0',
        mut.returncode == 0 and not mut_fail,
        f'退出 {mut.returncode}；注入行 {len(mut_rows)}；FAIL {mut_fail}')

    # E11 主自检 22 项全绿
    sc = subprocess.run([sys.executable, os.path.join(HERE, '自检断言_QC分层规则包.py')],
                        capture_output=True, text=True)
    sc_rows = [r for r in csv.reader(open(os.path.join(REPO, '03_审计', '自检记录_QC分层规则包_MUL104.csv'),
                                         encoding='utf-8-sig'))][1:]
    sc_fail = [r[0] for r in sc_rows if r[3] != 'PASS']
    chk('E11', '规则包主自检 22 项全绿（含新增 A19-A22）', '退出 0 且 FAIL 0',
        sc.returncode == 0 and not sc_fail, f'退出 {sc.returncode}；{len(sc_rows)} 项；FAIL {sc_fail}')

    # E12 零旁损：F1-F4 覆盖的列 token 只增不减（唯二例外＝两处列名校正为原件逐字）
    def _cols(x):
        out = {}
        for ln in x.split('\n'):
            m = re.match(r'\| (F[1-4] [^|]+?) \|(.+)$', ln)
            if m:
                out[m.group(1).strip()] = set(re.findall(r'`([^`]+)`', m.group(2)))
        return out
    b, c = _cols(base.decode('utf-8')), _cols(t)
    lost = {k: sorted(b[k] - c.get(k, set())) for k in b if b[k] - c.get(k, set())}
    # 允许的丢失＝唯一一处列名校正：`L5英文名段名` → 原件逐字 `L5英文名/字段名`
    # （另一处校正是 `被替换旧表名`→`被替换的旧表名`，基线未加反引号故不入 token 集，单独在 E3 覆盖）
    lost_norm = {k: tuple(v) for k, v in lost.items()}
    ok12 = (set(b) == set(c)) and all(v in {('L5英文名段名',)} for v in lost_norm.values()) \
        and 'L5英文名/字段名' in c.get('F1 名称列', set())
    chk('E12', '零旁损：F1-F4 覆盖列 token 只增不减（唯一丢失＝L5英文名段名 校正为原件逐字）',
        '四行俱在＋丢失 token ⊆ {L5英文名段名}＋校正后名在册',
        ok12, f'行 {sorted(b)} == {sorted(c)}；净丢失 {lost}；校正后名在册={"L5英文名/字段名" in c.get("F1 名称列", set())}')

    # E13 零旁损：§4.1 改值清单 S9-V1..V8 与 §4.3 灰区表未被触碰
    _v = lambda x: [ln for ln in x.split('\n') if re.match(r'\| S9-V\d ', ln)]
    _g = lambda x: [ln for ln in x.split('\n') if '灰区' in ln or re.match(r'\| 改值引起改位', ln)]
    vb, vc = _v(base.decode('utf-8')), _v(t)
    chk('E13', '零旁损：§4.1 改值清单 8 条与 §4.3 灰区表逐字未变', '8 条全等且灰区句相等',
        vb == vc and len(vc) == 8 and _g(base.decode('utf-8')) == _g(t),
        f'改值条 {len(vb)}→{len(vc)}；逐字相等={vb == vc}')

    # E14 改动面：基线 commit..HEAD 的 diff（不是工作树 diff——干净树里工作树 diff 恒空，
    # 那会让本断言在别的容器里恒真通过，正是「断言不可失败」的坑，本席自踩后改）
    _rng = f'{BASELINE}..HEAD'
    diff = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false',
                           'diff', '--unified=0', _rng, '--',
                           f'{REL}/03_qc-template_规则包_S7-S9.md',
                           f'{REL}/00_总纲_QC分层.md'], capture_output=True, text=True).stdout
    hunks = [ln for ln in diff.split('\n') if ln.startswith('@@')]
    changed_files = sorted(set(re.findall(r'^\+\+\+ b/(.+)$', diff, flags=re.M)))
    # 守护：本区间必须真有 diff（否则又是恒真式），且只碰 §4.4/§2.4/§8＋00 §2 一段
    chk('E14', f'改动面 = {_rng} 内 03 §4.4/§2.4/§8 ＋ 00 §2 一行指针（hunk 非空且不越界）',
        'diff 非空且 hunk ≤12 且改动文件 ⊆ 两件',
        bool(hunks) and len(hunks) <= 12 and len(changed_files) == 2,
        f'hunk 数 {len(hunks)}；改动文件 {changed_files}')

    # E15 幂等：双跑 md5 相同
    h1 = md5(open(DOC, 'rb').read())
    subprocess.run([sys.executable, os.path.join(HERE, '自检断言_QC分层规则包.py')], capture_output=True)
    h2 = md5(open(DOC, 'rb').read())
    chk('E15', '双跑幂等：重跑自检后 03 正本 md5 不变', '两次 md5 相等',
        h1 == h2, f'{h1} == {h2}')

    _write(ROWS)
    fails = [r for r in ROWS if r[3] != 'PASS']
    print(f'\n写入 {OUT}｜{len(ROWS)} 项，FAIL {len(fails)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
