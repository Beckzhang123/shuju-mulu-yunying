# -*- coding: utf-8 -*-
"""
AS-14 / AS-15 差异表留痕断言（实现体·首次入库）
依据：ADJ-88（S9-D1 行号机械回算）／ADJ-89（S9-D2 附页行集相等）
来源缺陷：MUL-250 S9销项复检 预裁 P-1／P-2

用法：
  python3 AS14_AS15_差异表留痕断言.py <差异表.csv> <交付件.xlsx> [--sheet 变更申请明细]

判据：
  AS-14 凡 `行N·序M` 格，断言 N == M + 1（Excel 首行表头，序号 1 落第 2 行）
  AS-15 附页「B1豁免清单」行号集 == 交付件按 R-N6 判据实测的 B1 行集（双向差集均空）
"""
import sys, re, csv, openpyxl

WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')


def strip_annot(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'（[^（）]*）', '', s)
        s = re.sub(r'\([^()]*\)', '', s)
    return s.strip()


def classify(v, regset):
    """R-N6 四分支：LEGAL / B1(整串在册豁免) / B2 / B3 / B4"""
    if v is None or str(v).strip() == '':
        return 'EMPTY'
    v = str(v).strip()
    if WL.match(v):
        return 'LEGAL'
    if v in regset:
        return 'B1'
    st = strip_annot(v)
    if st and st in regset:
        return 'B2'
    if st and WL.match(st):
        return 'B3'
    return 'B4'


def load_reg(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    it = wb['0'].iter_rows(values_only=True)
    next(it)
    return set(str(r[3]).strip() for r in it if r[3])


def as14(diff_rows):
    """行号 == 序号+1"""
    bad = []
    pat = re.compile(r'^行(\d+)·序(\d+)$')
    for r in diff_rows:
        if len(r) < 3:
            continue
        m = pat.match(str(r[2]).strip())
        if not m:
            continue
        excel_row, seq = int(m.group(1)), int(m.group(2))
        if excel_row != seq + 1:
            bad.append((r[0], r[2], excel_row - seq))
    return bad


def as15(diff_rows, xlsx_path, reg_path, sheet='变更申请明细'):
    """附页行集 == 交付件实测 B1 行集"""
    appendix = set()
    for r in diff_rows:
        if r and str(r[0]).startswith('附页·B1豁免清单') and len(r) > 2:
            m = re.match(r'^行(\d+)$', str(r[2]).strip())
            if m:
                appendix.add(int(m.group(1)))
    reg_attr = load_reg(reg_path)
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb[sheet]
    hdr = [c.value for c in ws[1]]
    i_type = hdr.index('*变更类型')
    i_l5 = hdr.index('L5逻辑属性名称')
    measured = set()
    for n, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if row[i_type] and 'L5' in str(row[i_type]) and classify(row[i_l5], reg_attr) == 'B1':
            measured.add(n)
    return appendix, measured


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    diff_csv, xlsx = sys.argv[1], sys.argv[2]
    sheet = '变更申请明细'
    if '--sheet' in sys.argv:
        sheet = sys.argv[sys.argv.index('--sheet') + 1]
    reg = '04_知识/平台四目录/业务目录.xlsx'

    with open(diff_csv, encoding='utf-8-sig') as f:
        diff_rows = list(csv.reader(f))

    bad14 = as14(diff_rows)
    appendix, measured = as15(diff_rows, xlsx, reg, sheet)

    miss = sorted(measured - appendix)
    extra = sorted(appendix - measured)
    ok15 = not miss and not extra

    print(f'AS-14 行号回算: 违例 {len(bad14)} 处 → {"PASS" if not bad14 else "FAIL"}')
    if bad14:
        from collections import Counter
        c = Counter(d for _, _, d in bad14)
        print(f'        偏移量分布: {dict(c)}')
        for x in bad14[:3]:
            print(f'        样例 {x[0]} | {x[1]} | 行-序={x[2]}')
    print(f'AS-15 附页行集: 附页 {len(appendix)} / 实测 {len(measured)} → {"PASS" if ok15 else "FAIL"}')
    if miss:
        print(f'        漏列 {len(miss)}: {miss}')
    if extra:
        print(f'        虚列 {len(extra)}: {extra}')

    return 0 if (not bad14 and ok15) else 1


if __name__ == '__main__':
    sys.exit(main())
