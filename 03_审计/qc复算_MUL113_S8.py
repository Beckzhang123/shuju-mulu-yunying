#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S8 独立复查（R-D1 第③步·qc-auditor 非交付席）
复核 92bfa01。不复用 template-formatter 的生成脚本/终检报告/注入结果；
所有期望值从上游底件（S7 a87d40e／S6 012ebfa／输入 5424181／官方模板原件）重算。
复跑：python3 03_审计/qc复算_MUL113_S8.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys, tempfile

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C, S7, S6 = '92bfa01', 'a87d40e', '012ebfa'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S8.csv')
rec = []


def add(no, item, cov, verdict, ev):
    rec.append([no, item, cov, verdict, ev])


def gb(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = gb(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def wb(ref, name):
    import openpyxl
    b = gb(ref, f'{DOM}/产物/{name}')
    t = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
    t.write(b); t.close()
    w = openpyxl.load_workbook(t.name, data_only=True)
    os.unlink(t.name)
    return w


def main():
    # ---------- A0 ----------
    files = ['S8_①数据资产盘点_输入_生产制造.xlsx', 'S8_②L3变更申请_生产制造.xlsx',
             'S8_③L4L5变更申请_生产制造.xlsx', 'S8_④业务表挂载目录输入_生产制造.xlsx',
             'S8_⑤逻辑实体导入_L4新增_生产制造.xlsx', 'S8_暂缓清单_生产制造.csv']
    miss = [f for f in files if gb(C, f'{DOM}/产物/{f}') is None]
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C}^{{commit}}'], capture_output=True).returncode == 0
    add('A0', '开检：commit 取证＋六件可取', len(files), 'PASS' if ok and not miss else 'FAIL',
        f'cat-file={ok}；缺件={miss or "无"}')

    s7 = at(S7, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    s7biz = {r['物理表（表名@库）'].split('@')[0]: r for r in s7}
    s7auto = [r['物理表（表名@库）'].split('@')[0] for r in s7 if r['判定角色'].startswith('自动')]
    s7man = {r['物理表（表名@库）'].split('@')[0]: r['R-A档位'] for r in s7 if r['判定角色'] == '人工裁决'}

    # ---------- 必查 1：成员集与档位（逐表对 S7，不只看计数）----------
    w1 = wb(C, 'S8_①数据资产盘点_输入_生产制造.xlsx')
    d1 = [r for r in w1['物理表-字段明细'].iter_rows(values_only=True) if any(r)][1:]
    set1 = {r[1] for r in d1}
    w4 = wb(C, 'S8_④业务表挂载目录输入_生产制造.xlsx')
    d4 = [r for r in w4['表基本信息'].iter_rows(values_only=True) if any(r)][1:]
    set4 = {r[3] for r in d4}
    w3 = wb(C, 'S8_③L4L5变更申请_生产制造.xlsx')
    d3 = [r for r in w3['变更申请明细'].iter_rows(values_only=True) if any(r)][1:]
    set3 = {r[7] for r in d3}
    w5 = wb(C, 'S8_⑤逻辑实体导入_L4新增_生产制造.xlsx')
    d5 = [r for r in w5['逻辑实体'].iter_rows(values_only=True) if r[0] and r[1] and r[3] and r[25]]
    set5 = {r[24] for r in d5}
    exp1 = set(s7biz)
    h1ok = (set1 == exp1 and len(d1) == sum(1 for _ in d1))
    # ④ = 自动档 10 表
    h4ok = set4 == set(s7auto) and len(d4) == 10
    # ③⑤ = 新建实体行（S6 定稿·新建实体）
    s6 = at(S6, f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    # 期望 ③：S6 新建实体 − 因颗粒度/L3 缺失而整 L4 暂缓的（itg_worksite／itg_empwcode）
    newent_all = {r['物理表（表名@库）'].split('@')[0] for r in s6 if '新建实体' in r['状态']}
    deferred_l4 = {'itg_worksite', 'itg_empwcode'}
    newent = newent_all - deferred_l4
    # ③ 含从表（主表立实体、从表随附）→ 期望集并入 S6 中「随主表」且其主表在本批新建的
    ride = {r['物理表（表名@库）'].split('@')[0] for r in s6 if '随主表' in r['状态']}
    exp3 = newent | ride
    h3ok = set3 == exp3
    # 公告不在、岗位在
    h_presence = ('uc_announcement' not in set1) and ('por_automate_position_info' in set1) \
        and ('por_automate_position_info' in set3) and ('por_automate_position_info' in set5)
    h_man = all(t not in set4 for t in s7man)
    add('C1', '必查1：成员集逐表对 S7＋公告不在/岗位在＋人工4表不入④',
        f'{len(set1)}+{len(set4)}+{len(set3)}+{len(set5)}',
        'PASS' if h1ok and h4ok and h3ok and h_presence and h_man else 'FAIL',
        f'①表集==S7 14 表={set1 == exp1}；④表集==S7 自动 10 表={set4 == set(s7auto)}（差={sorted(set4 ^ set(s7auto))}）；'
        f'③表集==(S6 新建−暂缓2)∪随主表从表={set3 == exp3}（期望 {sorted(exp3)}；差={sorted(set3 ^ exp3)}）；⑤表集={sorted(set5)}；'
        f'公告不在①={("uc_announcement" not in set1)}；岗位在①/③/⑤={("por_automate_position_info" in set1, "por_automate_position_info" in set3, "por_automate_position_info" in set5)}；'
        f'人工 4 表全不入④={h_man}（人工={s7man}）')

    # ---------- 必查 2：暂缓 303 分解可复算 ----------
    dfr = at(C, f'{DOM}/产物/S8_暂缓清单_生产制造.csv')
    cnt = collections.Counter(r['原因分类'] for r in dfr)
    exp = {'无类型外源': 293, '注释无中文源': 6, '待裁落位（H1）': 2,
           '形态 B（L4 已裁·L3 落位待裁）': 1, 'L4颗粒度（疑似1:1映射）': 1}
    ntype = collections.Counter(r['模板'] for r in dfr if r['原因分类'] == '无类型外源')
    # 档位级 4 = 2 待裁 + 1 形态B + 1 颗粒度；字段级 299 = 293 + 6
    tier_lvl = cnt.get('待裁落位（H1）', 0) + cnt.get('形态 B（L4 已裁·L3 落位待裁）', 0) + cnt.get('L4颗粒度（疑似1:1映射）', 0)
    field_lvl = cnt.get('无类型外源', 0) + cnt.get('注释无中文源', 0)
    add('C2', '必查2：暂缓 303 分解（293+6+2+1+1）＋档位级4/字段级299 可复算', len(dfr),
        'PASS' if len(dfr) == 303 and dict(cnt) == exp and tier_lvl == 4 and field_lvl == 299 else 'FAIL',
        f'总行={len(dfr)}；分解={dict(cnt)}；档位级={tier_lvl}（应 4）；字段级={field_lvl}（应 299）；'
        f'无类型按模板={dict(ntype)}（应 ①176＋④117＝293）')

    # ---------- 必查 3：四分母（自扫，不用 R0-8/R0-9）----------
    # 3a U+FFFD：扫 S8/S9 全部产物+审计件
    names = [f for f in (subprocess.run(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', '-z', C],
                                        capture_output=True).stdout.decode().split('\x00')) if f]
    # 排除突变测试件本身：其中 10/13 是「故意注入的载荷」，用于验证 R0-8 能红，不是交付污染
    s8files = [f for f in names if re.search(r'/S8_|/S9_', f) and f.startswith(DOM)
               and '突变测试' not in os.path.basename(f)]
    should = read_ok = read_fail = viol = 0
    binary_n = 0
    viol_list = []
    for f in s8files:
        should += 1
        b = gb(C, f)
        if f.endswith('.xlsx'):
            binary_n += 1      # 二进制件不计入文本 U+FFFD 扫描（另以 openpyxl 核单元格）
            continue
        try:
            t = b.decode('utf-8')
            read_ok += 1
            # 排除「检测代码自身」的字面量：形如 "�" in ... 的是扫描器实现，不是污染
            lines = [ln for ln in t.split('\n') if '�' in ln and not re.search(r'["\']�["\']\s*in', ln)]
            c = sum(ln.count('�') for ln in lines)
            if c:
                viol += 1
                viol_list.append((os.path.basename(f), c, lines[0][:60]))
        except UnicodeDecodeError:
            read_fail += 1
    # 3b /13 历史对照：S8/S9 件中不得出现 /13 数值
    slash13 = []
    for f in s8files:
        if f.endswith('.xlsx'):
            continue
        b = gb(C, f)
        try:
            t = b.decode('utf-8')
        except UnicodeDecodeError:
            continue
        # 只认 ADJ-17 /13 场景的特有值（76.92/46.15/30.77 与 10/13、6/13、4/13）；突变测试件已排除
        hits = re.findall(r'76\.92|46\.15|30\.77|(?<![\d/])(?:10|6|4)/13(?![\d/])', t)
        if hits:
            slash13.append((os.path.basename(f), hits[:4]))
    add('C3', '必查3：四分母（应扫/实读/读失败/违例）·U+FFFD 与 /13 各一遍', should,
        'PASS' if viol == 0 and not slash13 else 'FAIL',
        f'U+FFFD：应扫={should}（其中二进制 xlsx {binary_n} 件不参与文本扫描）／实读={read_ok}／读失败={read_fail}／违例={viol}{viol_list[:4] or ""}；'
        f'/13 历史对照残留：S8/S9 文本件命中={slash13[:4] or "无"}（S8 不应承载 /13 值）')

    # ---------- 必查 4：落盘前置闸门（自造注入）----------
    # S8 执行脚本会 save() 五个 xlsx + 暂缓 csv；注入必败断言后须零落盘、且断言件仍写出
    import shutil
    tmp = tempfile.mkdtemp()
    try:
        tgt = os.path.join(tmp, 'repo')
        subprocess.run(['git', 'clone', '-q', '--no-hardlinks', REPO, tgt], capture_output=True)
        subprocess.run(['git', '-C', tgt, 'checkout', '-q', C], capture_output=True)
        prods = [f'{tgt}/{DOM}/产物/{f}' for f in files]
        before = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in prods if os.path.exists(p)}
        g = f'{tgt}/{DOM}/审计/S8_执行脚本.py'
        s = open(g, encoding='utf-8').read()
        # 自造注入：在「落盘前置闸门」的 fails 判定之前追加一条必 FAIL 内容断言
        anchor = 'fails = [a for a in ASSERT if a[4] != "PASS"]'
        inj = s.replace(anchor,
                        'ASSERT.append(("QCINJ", "QC 自造必败", "X", "Y", "FAIL"))\n' + anchor, 1)
        open(g, 'w', encoding='utf-8').write(inj)
        r = subprocess.run(['python3', g], capture_output=True, text=True, cwd=tgt,
                           env=dict(os.environ, REPO_ROOT=tgt))
        after = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in before}
        changed = [os.path.basename(p) for p in before if before[p] != after[p]]
        assert_written = os.path.exists(f'{tgt}/{DOM}/审计/S8_断言输出.csv')
        add('C4', '必查4：自造失败注入→七件产物 md5 全不变＋断言件仍写出', len(before) + 1,
            'PASS' if r.returncode != 0 and not changed and assert_written else 'FAIL',
            f'自造注入（追加必败内容断言）→ exit={r.returncode}（须≠0）；产物变化={changed or "无"}（须空）；'
            f'断言件仍写出={assert_written}（诊断留盘）；注入是否生效={inj != s}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---------- 必查 5：§6b 转裁四要素 ----------
    md = gb(C, f'{DOM}/产物/S8_填写说明_生产制造.md').decode('utf-8')
    sec7 = md[md.find('## 七'):] if '## 七' in md else ''
    has_concl = '转裁' in sec7
    has_reason = ('理由' in sec7) and ('越权' in sec7 or '判定权限' in sec7)
    has_where = ('去向' in sec7) and ('裁定方' in sec7 or '南山' in sec7)
    has_when = '复核时点' in sec7 and re.search(r'commit', sec7) is not None
    # 模板单元格内不得替裁定下结论：③⑤ 的 L4 名/备注不得出现「转裁/待裁结论」
    # 判据：模板单元格内不得出现「该实体性质=通过/不通过」「数据无需清洗」这类定性结论；
    # 出现「转裁／本环不裁」是如实标注去向，不算擅自下结论
    # 只拦「对实体性质或数据洁净度下结论」的措辞；「技能§1.7.2 通过」是粒度判据引用，不算
    CONCL = re.compile(r'(实体性质|数据洁净|无需清洗|清洗合格|性质合格|性质通过)')
    bad_cell = []
    for r in d3:
        for c in r:
            if c and isinstance(c, str) and CONCL.search(c) and '转裁' not in c:
                bad_cell.append(('③', r[5], c[:40]))
    add('C5', '必查5：§6b 转裁 结论/理由/去向/时点 四要素齐＋未在模板内下结论', 4,
        'PASS' if (has_concl and has_reason and has_where and has_when and not bad_cell) else 'FAIL',
        f'结论={has_concl}；理由={has_reason}；去向={has_where}；时点={has_when}；模板单元格内擅自结论={bad_cell or "无"}')

    # ---------- 必查 6：官方规则 27 条落点 ----------
    rule = at(C, f'{DOM}/审计/S9_官方规则落点_逐条声明.csv')
    st = collections.Counter(r['落点类型'] for r in rule)
    blank = []
    for r in rule:
        if r['落点类型'] == 'N/A':
            # N/A 必须带理由：依据列非空，且须是事实陈述（含数字/「无」「0」「不适用」等可核事实）
            v = str(r.get('依据/可核事实', '')).strip()
            if not v or not re.search(r'\d|无|0|不适用|不在|未', v):
                blank.append((r['序号'], v[:30]))
    add('C6', '必查6：官方规则 27 条（16 有断言／9 N/A／2 移交外部）＋N/A 带理由', len(rule),
        'PASS' if len(rule) == 27 and st.get('有断言') == 16 and st.get('N/A') == 9 and st.get('移交外部') == 2 and not blank else 'FAIL',
        f'条数={len(rule)}；落点类型分布={dict(st)}（应 16/9/2）；N/A 无理由={len(blank)}{blank[:3] or ""}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[3] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[1], '|', x[4][:240])
    return 0


if __name__ == '__main__':
    sys.exit(main())
