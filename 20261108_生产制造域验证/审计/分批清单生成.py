#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分批清单生成（MUL-113 · 咨询锚点 ARCH-20261108-01 Q1 答复件）

口径（确定性、可复跑、零判定）：
  源 = 20261108_生产制造域验证/产物/S2_画像预判.csv（62 行，commit 677fd4a）
  P1 = db_uc_scm 全 27 张 + portal_02 22 张
  P2 = portal_02 余 2 张 + scs_ssp 7 + scs_tds 2 + ai 2 = 13 张

portal_02 的 P1/P2 切法（唯一涉选择的一处，规则如下，可复算）：
  1) 同规范名的副本/日期变体组必须同批（防把 R-N1 同名变体拆到两批，
     人为制造跨批同候选——架构师据「跨批同候选=0」下的 A′ 结论会因此失真）。
  2) 在满足 1) 的前提下，取「用户指标设置」变体组（por_user_index_privilege
     ＋ por_user_index_privilege_20221201）入 P2：
     该组恰为 2 张、为低价值配置表，且是 portal_02 里唯一的 2 张同族组，
     一次满足 P2 的 2 张配额而不拆任何其他变体组。
  3) 其余 22 张全部入 P1。
"""
import csv, os, sys

REPO = '/home/knodo/catalog-workspace'
TASK = os.path.join(REPO, '20261108_生产制造域验证')
SRC = os.path.join(TASK, '产物', 'S2_画像预判.csv')
OUT = os.path.join(TASK, '输入', '分批清单.csv')

P2_PORTAL = {'por_user_index_privilege', 'por_user_index_privilege_20221201'}
P2_TAIL_LIBS = {'scs_ssp', 'scs_tds', 'ai'}


def main():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
    assert len(rows) == 62, f'源行数应为 62，实为 {len(rows)}'

    out = []
    for r in rows:
        lib, tab = r['库'], r['表']
        if lib == 'db_uc_scm':
            batch = 'P1'
        elif lib == 'portal_02':
            batch = 'P2' if tab in P2_PORTAL else 'P1'
        elif lib in P2_TAIL_LIBS:
            batch = 'P2'
        else:
            sys.exit(f'未知库 {lib}')
        out.append({
            '批': batch, '库': lib, '表': tab, '中文名': r['中文名'],
            '字段数': r['字段数'], '形态': r['形态'],
            '名称候选': r['候选L4'], '预判标签': r['规则'],
        })

    # 排序：批 → 库（P1 内 db_uc_scm 在前）→ 表名
    liborder = {'db_uc_scm': 0, 'portal_02': 1, 'scs_ssp': 2, 'scs_tds': 3, 'ai': 4}
    out.sort(key=lambda x: (x['批'], liborder[x['库']], x['表']))

    # 断言
    n1 = sum(1 for x in out if x['批'] == 'P1')
    n2 = sum(1 for x in out if x['批'] == 'P2')
    assert (n1, n2) == (49, 13), f'分批计数 FAIL: P1={n1} P2={n2}'
    assert len(out) == 62
    assert len({(x['库'], x['表']) for x in out}) == 62, '表键重复'
    for batch in ('P1', 'P2'):
        sub = [x for x in out if x['批'] == batch]
        assert len(sub) <= 50, f'{batch} 超 50 表'
        # 同规范名变体组不跨批
    import re
    def norm(t):
        return re.sub(r'(_\d{8}|_bk\d{8}|_bak|_tmp|_v\d|_copy)$', '', t.lower())
    seen = {}
    for x in out:
        k = norm(x['表'])
        if k in seen:
            assert seen[k] == x['批'], f'变体组跨批: {k} {seen[k]}/{x["批"]}'
        seen[k] = x['批']

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['批', '库', '表', '中文名', '字段数', '形态', '名称候选', '预判标签'])
        w.writeheader()
        for i, x in enumerate(out, 1):
            x = dict(x); x['序号'] = i
            w.writerow({k: x[k] for k in w.fieldnames})
    print(f'已生成 {OUT}')
    print(f'P1={n1} P2={n2} 合计={len(out)}')


if __name__ == '__main__':
    main()
