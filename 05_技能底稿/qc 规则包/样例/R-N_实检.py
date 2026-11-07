#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-N1/R-N2/R-N3 实检器（qc-model §4，规则正本 K16@49db911）。

每次返回一行 5 列自证件：编号=违R-Nn，期望/结论/实测。
三条检查均可失败（R-2）；`--self-test` 逐条注入负样本，证明会返红。

子命令：
  rn1  --candidates <CSV: 新名,旧名>           每行给「本域链新建议名」与「在册旧名」
                                               → 新名≠旧名且旧名在册 = 违 R-N1
  rn2  --rows <CSV: 键,前方案挂点,本域挂点>     两侧不一致且本域未取更精准者 = 违 R-N2
        [--t0 <CSV: 键>]  T0 无宿主清单（合法暂缓，豁免 R-N2）
  rn3  --downgrade <主从配对表xlsx 的 02_降级面清单>
                                              降级面中仍以「拟新建」交付的实体 = 违 R-N3

用法示例：
  python3 R-N_实检.py rn3 --downgrade 20261106_C档表全流程重跑/产物/环节7_主从配对表_C档_v2.xlsx
  python3 R-N_实检.py --self-test
"""
import argparse
import csv
import os
import sys


def emit(code, desc, expect, concl, detail, out=None):
    row = [code, desc, expect, concl, detail]
    print(','.join(row))
    if out:
        write_header = not os.path.exists(out)
        with open(out, 'a', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh)
            if write_header:
                w.writerow(['编号', '断言', '期望', '结论', '实测'])
            w.writerow(row)
    return 0 if concl == 'PASS' else 1


def read_csv(path):
    with open(path, encoding='utf-8-sig') as fh:
        return list(csv.DictReader(fh))


def rn1(path, out=None):
    """R-N1：新旧名并存而采用新名 → 违例。"""
    rows = read_csv(path)
    bad = []
    for r in rows:
        new = (r.get('新名') or '').strip()
        old = (r.get('旧名') or '').strip()
        if old and new and new != old:
            bad.append(f'{new}≠{old}')
    return emit('违R-N1', '新旧名并存是否采用旧名',
                '采用旧名（新名≠旧名即为违例）',
                'PASS' if not bad else 'FAIL',
                f'检查 {len(rows)} 对；违例 {len(bad)} 键 {bad[:5]}' if bad
                else f'检查 {len(rows)} 对；违例 0（全部采用旧名）', out)


def rn2(path, t0_path=None, out=None):
    """R-N2：挂点分歧而取大筐 → 违例；T0 无宿主豁免。"""
    rows = read_csv(path)
    t0 = set()
    if t0_path and os.path.exists(t0_path):
        t0 = {(r.get('键') or '').strip() for r in read_csv(t0_path)}
    bad, exempt = [], []
    for r in rows:
        key = (r.get('键') or '').strip()
        prev = (r.get('前方案挂点') or '').strip()
        cur = (r.get('本域挂点') or '').strip()
        if not (prev and cur) or prev == cur:
            continue
        if key in t0:
            exempt.append(key)
            continue
        # 分歧键须标「更精准」（内容本质侧）；未标即视为可能挂大筐
        if (r.get('采精准') or '').strip().lower() not in ('y', 'yes', '是', '1'):
            bad.append(key)
    return emit('违R-N2', '挂点分歧是否取更精准语义（非大筐）',
                '分歧键标「采精准」或属 T0 豁免；违例 0',
                'PASS' if not bad else 'FAIL',
                f'检查 {len(rows)} 键；分歧未取精准 {len(bad)} 键 {bad[:5]}；'
                f'T0 豁免 {len(exempt)} 键', out)


def rn3(path, out=None):
    """R-N3：主从降级面里仍拟新建的实体 → 违例。"""
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    if '02_降级面清单' not in wb.sheetnames:
        return emit('违R-N3', '明细辅助表是否自立实体', '降级面实体 0 个仍拟新建',
                    '无法判定', f'工作簿缺 sheet 02_降级面清单；实有 {wb.sheetnames}', out)
    ws = wb['02_降级面清单']
    rows = list(ws.iter_rows(values_only=True))
    hdr, data = rows[0], rows[1:]
    i_name = 0                                    # 原候选名（降级前·拟新建）
    i_type = hdr.index('从表类型') if '从表类型' in hdr else None
    i_tgt = hdr.index('现挂载目标') if '现挂载目标' in hdr else None
    bad, n = [], 0
    for r in data:
        if not r or not r[i_name]:
            continue
        n += 1
        # A33 同律：None 不能 str() 成 'None'（那是真值，会骗过 `not tgt`）
        name = ('' if r[i_name] is None else str(r[i_name])).strip()
        ttype = ('' if (i_type is None or r[i_type] is None) else str(r[i_type])).strip()
        tgt = ('' if (i_tgt is None or r[i_tgt] is None) else str(r[i_tgt])).strip()
        # 降级面 = 明细/辅助/核对/调整/预留；这些必须挂载而非新建。
        # 「现挂载目标」为空或仍是「待访谈」= 未落挂载，视作可能自立
        if not tgt or tgt.startswith('无') or tgt == name:
            bad.append(f'{name}({ttype})→{tgt or "空"}')
    return emit('违R-N3', '明细辅助表是否自立实体（主从四问）',
                '降级面实体全部落挂载目标；违例 0',
                'PASS' if not bad else 'FAIL',
                f'检查降级面 {n} 个实体；未落挂载 {len(bad)} 个 {bad[:5]}' if bad
                else f'检查降级面 {n} 个实体；全部已落挂载目标，违例 0', out)


def self_test():
    import tempfile
    ok = True

    def tmpcsv(header, rows):
        fd, p = tempfile.mkstemp(suffix='.csv')
        os.close(fd)
        with open(p, 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        return p

    # R-N1：采用旧名 → PASS；改采新名 → FAIL
    p_ok = tmpcsv(['新名', '旧名'], [['仓库档案信息', '仓库档案信息']])
    p_bad = tmpcsv(['新名', '旧名'], [['仓库档案信息（新）', '仓库档案信息']])
    r1a = rn1(p_ok)
    r1b = rn1(p_bad)
    print(f'[self-test R-N1] 采旧名={r1a}（应 0/PASS）｜采新名={r1b}（应 1/FAIL）')
    ok &= (r1a == 0 and r1b == 1)

    # R-N2：取精准 → PASS；未标精准 → FAIL；T0 豁免 → PASS
    p2 = tmpcsv(['键', '前方案挂点', '本域挂点', '采精准'],
                [['a.b', '全渠道订单管理信息', '仓库档案信息', '是'],
                 ['c.d', '库存管理信息', '质检单信息', '否'],
                 ['e.f', '大筐', '精准', '否']])
    p2_t0 = tmpcsv(['键'], [['e.f']])
    r2a = rn2(p2)
    r2b = rn2(p2, p2_t0)
    print(f'[self-test R-N2] 无T0豁免={r2a}（应 1/FAIL，含c.d与e.f）｜T0豁免e.f={r2b}（应 1/FAIL，仅c.d）')
    ok &= (r2a == 1 and r2b == 1)

    # R-N3：必须用「人造违例」证明能红。
    # 注意：真实 主从配对表_02_降级面清单 是 R-N3 **已应用后**的产物，它 PASS 是对的
    # （148 实体全落挂载），不能拿它当负样本——那会把"规则已生效"误读成"断言恒真"。
    import openpyxl
    fd, p3 = tempfile.mkstemp(suffix='.xlsx')
    os.close(fd)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '02_降级面清单'
    ws.append(['原候选名（降级前·拟新建）', '键数', '主批次', '从表类型', '现挂载目标'])
    ws.append(['费用明细信息', 3, 'B1', '明细', '费用信息'])     # 已落挂载 → 合规
    ws.append(['仓库调整信息', 2, 'B1', '调整', ''])             # 未落挂载 → 应红
    wb.save(p3)
    r3_bad = rn3(p3)
    ws.append(['核对差异信息', 1, 'B1', '核对检验', '核对差异信息'])  # 自指 → 应红
    wb.save(p3)
    r3_bad2 = rn3(p3)
    real = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))),
        '20261106_C档表全流程重跑/产物/环节7_主从配对表_C档_v2.xlsx')
    r3_real = rn3(real) if os.path.exists(real) else None
    print(f'[self-test R-N3] 人造未落挂载={r3_bad}（应 1/FAIL）｜'
          f'人造自指={r3_bad2}（应 1/FAIL）｜真实已应用面={r3_real}（应 0/PASS）')
    ok &= (r3_bad == 1 and r3_bad2 == 1 and r3_real == 0)
    os.unlink(p3)

    for p in (p_ok, p_bad, p2, p2_t0):
        os.unlink(p)
    print(f'[self-test] 结论：{"三条均可失败（非恒真式）" if ok else "★ 有断言未按预期变红"}')
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', nargs='?', choices=['rn1', 'rn2', 'rn3'])
    ap.add_argument('--candidates')
    ap.add_argument('--rows')
    ap.add_argument('--t0')
    ap.add_argument('--downgrade')
    ap.add_argument('--out')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == 'rn1':
        return rn1(a.candidates, a.out)
    if a.cmd == 'rn2':
        return rn2(a.rows, a.t0, a.out)
    if a.cmd == 'rn3':
        return rn3(a.downgrade, a.out)
    ap.error('需子命令 rn1/rn2/rn3 或 --self-test')


if __name__ == '__main__':
    sys.exit(main())
