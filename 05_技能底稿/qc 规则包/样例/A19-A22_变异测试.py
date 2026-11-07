#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A19/A20/A21/A22 变异测试（反向注入）——证明新增断言能真红，不是恒真摆设。

做法：不碰仓库正本，在内存里对 03 文本做定点删除/篡改，喂给主脚本的**同一判据函数**
（自检断言_QC分层规则包.py 的 pred_a19/pred_a20/pred_a21），断言必须由 PASS(res) 翻 FALSE。

用法：python3 A19-A22_变异测试.py
输出：审计/变异测试_A19-A22_MUL110.csv（编号,注入,期望,结论,实测）
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # 05_技能底稿/qc 规则包
REPO = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, HERE)

import importlib.util
_spec = importlib.util.spec_from_file_location('selfcheck', os.path.join(HERE, '自检断言_QC分层规则包.py'))
_sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sc)

TM = os.path.join(ROOT, '03_qc-template_规则包_S7-S9.md')
BASE = open(TM, encoding='utf-8').read()
ROWS = []


def mutate(code, name, mutator, pred):
    """注入 → 判据必须翻 FALSE。未翻 FALSE 说明断言对该注入失明（记 FAIL）。"""
    text = mutator(BASE)
    changed = text != BASE
    ok, measured = pred(text)
    verdict = 'PASS' if (changed and not ok) else 'FAIL'
    # 留档：注入必须真改到文本（否则"没变红"只是没注入进去）
    ROWS.append((code, name, '注入后判据翻红', verdict,
                 f'文本已变={changed}；注入后判据={ok}；实测={measured}'))
    print(f'[{"PASS" if verdict == "PASS" else "FAIL"}] {code} {name} | 变红={not ok} | {measured}')
    return verdict == 'PASS'


def _del_line_with(s):
    def f(t):
        return '\n'.join(ln for ln in t.split('\n') if s not in ln)
    return f


def _del_sub(s, repl=''):
    def f(t):
        return t.replace(s, repl, 1)
    return f


def main():
    # 基线：无注入时必须 PASS（否则红绿无意义）
    for code, pred in (('A19', _sc.pred_a19), ('A20', _sc.pred_a20), ('A21', _sc.pred_a21), ('A22', _sc.pred_a22)):
        ok, m = pred(BASE)
        ROWS.append((code, '基线（无注入）', 'PASS', 'PASS' if ok else 'FAIL', m))
        print(f'[{"PASS" if ok else "FAIL"}] {code} 基线 | {m}')

    # A19 三次注入：删 F5 行 / 删 F6 行 / 删 F6 的 ⑤ 列号证据
    mutate('A19-i1', '删掉 F5 动作列整行', _del_line_with('**F5 动作列**'), _sc.pred_a19)
    mutate('A19-i2', '删掉 F6 物理定位列整行', _del_line_with('**F6 物理定位列**'), _sc.pred_a19)
    mutate('A19-i3', 'F6 行删去 ⑤`数据表`列名', _del_sub('／`数据表`／`字段`', '／`字段`'), _sc.pred_a19)

    # A20 三次注入：删 P8 行 / 撤 F3 的 P7-P8 拆分标注
    mutate('A20-i1', '删掉 P8 改位项整行', _del_line_with('| P8 |'), _sc.pred_a20)
    mutate('A20-i2', 'F3 判定列撤去 P7/P8 归属标注', _del_sub('（→**P7**）、④`表类型`（→**P8**，', '、④`表类型`（'), _sc.pred_a20)

    # A21 注入：删分流规则整句 / 删分流句「无证据＝改位」分支 / 逐一删三要件 / 三要件降为两条
    mutate('A21-i1', '删掉分流规则整句', _del_line_with('> F6 列终值变化'), _sc.pred_a21)
    mutate('A21-i2', '分流句删去「无证据＝改位」分支（只留改值半句）',
           _del_sub('；**无证据＝改位**（换挂载目标 P2／新增实体 P5）', ''), _sc.pred_a21)
    mutate('A21-i3', '删掉要件 1（证据源须为变更前已存在的上游产物）',
           _del_sub('1. 证据源是**变更前已存在的上游产物**（路径＋行号在册），不是本次为自圆其说新造的中间件；\n', ''), _sc.pred_a21)
    mutate('A21-i4', '删掉要件 2（改后值逐字相等，禁归一）', _del_line_with('2. 该源值与本列'), _sc.pred_a21)
    mutate('A21-i5', '删掉要件 3（基线时点封口条）', _del_line_with('3. **基线时点的本列原值与该源值不等**'), _sc.pred_a21)
    mutate('A21-i6', '三要件降为两条（删 2 与 3）',
           _del_sub('2. 该源值与本列**改后值逐字相等**（禁归一、禁近义、禁大小写/下划线折算）；\n3. **基线时点的本列原值与该源值不等**——即本次是把笔误改回源值，不是"先把源搬到新位置、再回头补证"。\n', ''), _sc.pred_a21)

    # A22 两次注入：表体改一格（归口被手改）/ 删掉一行（漏列）
    def _tamper_cell(t):
        # 把 F3 的 `表类型` 行归口从 F3 改成 值 —— 典型的"手改绕过分流"
        return t.replace('| ④ | 表基本信息 | 6 | 表类型 | F3 |', '| ④ | 表基本信息 | 6 | 表类型 | 值 |', 1)

    def _drop_row(t):
        return '\n'.join(ln for ln in t.split('\n') if not ln.startswith('| ③ | 变更申请明细 | 8 | 物理表名 |'))

    mutate('A22-i1', '手改表体一格（表类型 F3→值）', _tamper_cell, _sc.pred_a22)
    mutate('A22-i2', '删掉一行（③物理表名＝漏列）', _drop_row, _sc.pred_a22)

    out = os.path.join(REPO, '03_审计', '变异测试_A19-A22_MUL110.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '注入', '期望', '结论', '实测'])
        w.writerows(ROWS)
    fails = [r for r in ROWS if r[3] != 'PASS']
    print(f'\n写入 {out}｜{len(ROWS)} 行，FAIL {len(fails)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
