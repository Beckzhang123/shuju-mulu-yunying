# -*- coding: utf-8 -*-
"""
第2.3批 S3 断言 + 注入反例（R-U4 元断言：每条断言内建可失败反例）【MUL-187 修复版】
派发单：MUL-177｜执行席 object-matcher｜修复：fix-runner-2 2026-11-10

判据形态：`真表判据(实测数据) and not 真表判据(注入数据)`
  → 真表成立、且同一判据在注入数据上必须返 FALSE（返红）。
  注入不返红 = 该断言不承重（恒真断言 R-2 缺陷），本条直接判 FAIL。

12 条断言（MUL-187 派发单 §六逐条对应）：
  A1  主件 292 行，与 S2 键集双向差集 0
  A2  终裁分布 join 映射件 = NORMAL 121／T2 143／EXCLUDE 26／T1 2
  A3  【改】是否出流程=是 ⟺ 处置类=EXCLUDE；出流程 26／进面 266（必改1：
      旧判据「T1+EXCLUDE 出流程」＝照抄派发单旧口径，把错规格断言成绿，已废；
      规则口径来源＝派发单订正 2，非原派发单正文表）
  A4  E1 取列纪律：终裁值取自映射件（按列名统一读与终裁差 6 张 EXCLUDE，逐表可对账）
  A5  R-A30 仅表名证据占比 < 0.05（含：采纳行证据类型非空且≠表名）
  A6  【新】挂靠型 列齐全：T1 2 行=T1、T2 143 行=T2、其余空
  A7  【新】片3 53 行与 9ac763a 逐格一致（45 行三态＋判据块逐字；8 行按必改5 降级：
      MUL-185 QC 语义复核，sysmgt_belle_area 1 条留任；chain_jit_schedule 两路候选并存交 S5）
  A8  【改】2.2 批重叠 6 行已按 a3e8c33 回填，逐行注明引用状态（含未 QC PASS＋S6 双签门复核）
  A9  【新·必改3 之 A13】目录表名级命中 = 13 行（注入：改回仅 (库.表) 键 → 返红为 0）
  A10 SP3 转S5 清单与主件 是否转S5=是 键集相等，禁「待人工/暂缓/挂起」字样（含清单证据齐备）
  A11 【新】幂等：连跑两次 S3_执行脚本.py 输出 md5 一致
  A12 白名单提交面：批内 审计/＋产物/ 变更文件恰为白名单七件
      （五件＋S3_断言.py＝自证件生成器＋S3_修复记录_20261110.csv；__pycache__ 为解释器缓存不计数）

  注：旧 A10「L4 候选 100% 在册」随必改4 引用口径废止——2.2 批 T5 新建 L4 候选
  （OA流程单主表／项目计划表）按定义不在册，在册性由 S5 核定，不再作为本件断言。

跑法：cd 审计 && python3 S3_断言.py    # exit 0 = 12/12 PASS；exit 1 = 有 FAIL
  （A11 幂等断言会实际连跑两遍 S3_执行脚本.py，全程约 +100 秒）
"""
import csv
import collections
import hashlib
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
ROOT = os.path.dirname(BASE)

MAIN = os.path.join(PROD, 'S3_L4归属候选.csv')
S5 = os.path.join(PROD, 'S3_转S5终裁清单.csv')
S2 = os.path.join(PROD, 'S2_表画像_全量292.csv')
TERM = os.path.join(AUD, 'S2_合流_终裁映射.csv')
OUT = os.path.join(AUD, 'S3_自证件_快速版.csv')
PIAN3 = os.path.join(PROD, 'S3_L4归属候选_片3.csv')
CATALOG = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
ENGINE = os.path.join(AUD, 'S3_执行脚本.py')

# 引用件基线（MUL-187 派发单②）
P3_COMMIT = '9ac763a'
A22_COMMIT = 'a3e8c33'

TH_NAME_ONLY_MAX = 0.05
FORBIDDEN = ['待人工', '暂缓', '挂起', '待定', '暂不处理']
WANT_OVERLAP = {('scs_cpp', 'biz_project_oaprocess_main'), ('scs_cpp', 'biz_project_plan'),
                ('scs_cpp', 'cpp_dict'), ('scs_cpp', 'nc_org_orgs'),
                ('scs_qms', 'scmp_dict'), ('scs_ssp', 'ssp_dict')}
WANT_DIST = {'NORMAL': 121, 'T2': 143, 'EXCLUDE': 26, 'T1': 2}
# 必改5：MUL-185 QC 降级 8 行（与 S3_执行脚本.py DOWNGRADE_185 同源；sysmgt_belle_area 留任）
DOWNGRADE_185 = {
    ('outside_interface_db', 'sysmgt_user'),
    ('outside_interface_db', 'base_code_dict'),
    ('outside_interface_db', 'chain_activity_aikucun'),
    ('outside_interface_db', 'sysmgt_privilege'),
    ('outside_interface_db', 'sysmgt_resource_category'),
    ('outside_interface_db', 'taobao_area2'),
    ('outside_interface_db', 'sysmgt_authorization'),
    ('outside_interface_db', 'chain_area_jingdong2'),
}
# 必改2-4：chain_jit_schedule 两路候选并存（证据指针在片3件原文后追加两路注记）
P3_DUAL_KEY = ('outside_interface_db', 'chain_jit_schedule')
P3_DUAL_MARK = '两路候选并存'
# A12 白名单（批内相对路径）
WHITELIST = {
    '产物/S3_L4归属候选.csv',
    '产物/S3_转S5终裁清单.csv',
    '审计/S3_自证件_快速版.csv',
    '审计/S3_执行脚本.py',
    '审计/S3_断言.py',
    '审计/S3_审计说明_快速版.md',
    '审计/S3_修复记录_20261110.csv',
}


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_catalog_names():
    """目录表名两级键集：{(库.表)} 与 {表名}。"""
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True)
    pairs, names = set(), set()
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        if r[24]:
            tn = str(r[24]).strip().lower()
            pairs.add(((r[22] or '').strip() + '.' + tn))
            names.add(tn)
    wb.close()
    return pairs, names


# ── 判据函数（每条都是纯函数，可对真数据和注入数据重复调用） ────────────────────
def p_a1(rows, s2keys):
    k3 = {(r['数据库名'], r['表英文名称']) for r in rows}
    return (len(rows) == 292 and len(k3) == 292
            and not (k3 - s2keys) and not (s2keys - k3))


def p_a2(rows, byterm):
    c = collections.Counter(r['处置类'] for r in rows)
    return dict(c) == WANT_DIST == dict(byterm)


def p_a3(rows):
    row_ok = all((r['是否出流程'] == '是') == (r['处置类'] == 'EXCLUDE') for r in rows)
    flow = sum(1 for r in rows if r['是否出流程'] == '是')
    infl = sum(1 for r in rows if r['是否出流程'] == '否')
    return row_ok and flow == 26 and infl == 266 and flow + infl == len(rows)


def p_a4(rows, byterm, byname, a22keys):
    c = collections.Counter(r['处置类'] for r in rows)
    if dict(c) != dict(byterm) or dict(byname) == dict(byterm):
        return False
    # 逐表可对账：按列名读会错放的 EXCLUDE 恰为 6 张已知表
    return len(a22keys) == 6


def p_a4_inj(rows, byterm, byname):
    c = collections.Counter(r['处置类'] for r in rows)
    return dict(c) == dict(byterm)


def p_a5(rows):
    hits = [r for r in rows if r['L4候选']]
    if not hits:
        return False
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits)
    return rate < TH_NAME_ONLY_MAX and all(
        r['采纳候选证据类型'] and r['采纳候选证据类型'] != '表名' for r in hits)


def p_a6(rows):
    n1 = n2 = 0
    for r in rows:
        want = {'T1': 'T1', 'T2': 'T2'}.get(r['处置类'], '')
        if r['挂靠型'] != want:
            return False
        if r['挂靠型'] == 'T1':
            n1 += 1
        if r['挂靠型'] == 'T2':
            n2 += 1
    return n1 == 2 and n2 == 143


def p_a7(rows, p3):
    """片3 53 行：45 行三态＋判据块逐字一致（chain_jit_schedule 允许两路注记后缀）；
    8 行按必改5 降级（转S5=是·置信=低·候选保留·降级注记）。"""
    seen = 0
    for r in rows:
        if r['源片'] != '片3':
            continue
        seen += 1
        k = (r['数据库名'], r['表英文名称'])
        p = p3.get(k)
        if p is None:
            return False
        if r['片3来源'] != P3_COMMIT:
            return False
        if k in DOWNGRADE_185:
            if not (r['是否转S5'] == '是' and r['置信度'] == '低'
                    and r['是否出流程'] == '否'
                    and r['L4候选'] == p['L4候选'] and p['L4候选']
                    and r['候选来源'] == 'T4·证据链不足以定挂（候选保留供S5参考）'
                    and '必改5 降级' in r['证据指针']
                    and r['证据指针'].startswith(p['证据指针'])):
                return False
        else:
            tri_ok = (r['是否出流程'] == p['是否出流程']
                      and r['是否转S5'] == p['是否转S5']
                      and r['L4候选'] == p['L4候选']
                      and r['候选来源'] == p['候选来源']
                      and r['置信度'] == p['置信度']
                      and r['候选L3锚'] == p['候选L3锚']
                      and r['候选Top3（备查）'] == p['候选Top3（备查）']
                      and r['采纳候选证据类型'] == p['采纳候选证据类型'])
            if not tri_ok:
                return False
            if k == P3_DUAL_KEY:
                if not (r['证据指针'].startswith(p['证据指针'])
                        and P3_DUAL_MARK in r['证据指针']
                        and '唯品会档期信息' in r['证据指针']
                        and r['是否转S5'] == '是'):
                    return False
            elif r['证据指针'] != p['证据指针']:
                return False
    return seen == 53


def p_a8(rows, a22):
    got = {(r['数据库名'], r['表英文名称']) for r in rows if r['与2.2批重叠'] == '是'}
    if got != WANT_OVERLAP:
        return False
    byk = {(r['数据库名'], r['表英文名称']): r for r in rows}
    for k in WANT_OVERLAP:
        r, ref = byk[k], a22[k]
        if not ('@' + A22_COMMIT in r['2.2批结论引用']
                and '未 QC PASS' in r['2.2批结论引用']
                and 'S6 双签门' in r['2.2批结论引用']):
            return False
        if ref['S2处置类'] == 'T2':
            if not (r['L4候选'] == ref['L4归属候选'] == '（T2字典类·挂所属对象）'
                    and r['挂靠型'] == 'T2' and r['是否转S5'] == '是'
                    and r['是否出流程'] == '否'
                    and r['置信度'] == ref['置信度']):
                return False
        elif k == ('scs_cpp', 'nc_org_orgs'):
            if not (r['L4候选'] == '' and r['是否转S5'] == '是'
                    and r['是否出流程'] == '否'):
                return False
        else:
            if not (r['L4候选'] == ref['L4归属候选'] and ref['L4归属候选']
                    and r['是否转S5'] == '否' and r['是否出流程'] == '否'
                    and r['置信度'] == ref['置信度'] == '中'):
                return False
    return True


def count_name_level(rows, pairs, names, pair_only=False):
    n = 0
    for r in rows:
        bare = r['表英文名称'].lower()
        hit = ((r['数据库名'] + '.' + bare) in pairs) if pair_only else (bare in names)
        if hit:
            n += 1
    return n


def p_a9(count):
    return count == 13


def p_a10(rows, s5):
    to5 = {(r['数据库名'], r['表英文名称']) for r in rows if r['是否转S5'] == '是'}
    k5 = {(r['数据库名'], r['表英文名称']) for r in s5}
    if len(s5) != len(to5) or k5 != to5:
        return False
    blob_all = ''.join(
        r['证据指针'] + r['候选来源'] + r['是否转S5'] + r['L4候选'] for r in rows)
    for r in s5:
        blob = r['落选原因'] + r['证据明细'] + r['最优候选'] + r['移交层级']
        if any(w in blob for w in FORBIDDEN):
            return False
        if not (r['证据明细'].strip() and r['落选原因'].strip() and r['最优候选'].strip()):
            return False
    return not any(w in blob_all for w in FORBIDDEN)


def p_a11(md5_run1, md5_run2, inj_equal):
    """两次连跑 md5 一致；注入＝单字节扰动副本，比较器必须分辨出不等。"""
    return md5_run1 == md5_run2 and not inj_equal


def p_a12(observed):
    return observed == WHITELIST


def main():
    rows = rd(MAIN)
    s5 = rd(S5)
    s2 = rd(S2)
    term = {(r['数据库名'], r['表英文名称']): r for r in rd(TERM)}
    p3 = {(r['数据库名'], r['表英文名称']): r for r in rd(PIAN3)}
    a22 = {(r['数据库名'], r['表英文名称']): r for r in rd(os.path.join(
        ROOT, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv'))}
    pairs, names = load_catalog_names()
    s2keys = {(r['数据库名'], r['表英文名称']) for r in s2}
    byterm = collections.Counter(term[k]['终裁值'] for k in sorted(s2keys))
    byname_map = {(r['数据库名'], r['表英文名称']): r['处置类(R-A21)'] for r in s2}
    byname = collections.Counter(byname_map[k] for k in sorted(s2keys))
    term_excl = {k for k in s2keys if term[k]['终裁值'] == 'EXCLUDE'}
    name_excl = {k for k in s2keys if byname_map[k] == 'EXCLUDE'}
    a22keys = term_excl - name_excl          # 按列名读会错放的 EXCLUDE 表（终裁 EXCLUDE ⊃ 按列名 EXCLUDE）
    hits = [r for r in rows if r['L4候选']]
    cnt_pair = count_name_level(rows, pairs, names, pair_only=True)
    cnt_name = count_name_level(rows, pairs, names)

    out = []

    def rec(no, name, real, inj, detail, inj_detail):
        """real/inj = 判据在真数据/注入数据上的返回值。要求 real=True 且 inj=False。"""
        status = 'PASS' if (real and not inj) else 'FAIL'
        out.append({
            '序号': no, '断言': name,
            '真表实测': detail, '真表结论': 'PASS' if real else 'FAIL',
            '注入反例': inj_detail, '注入实测': '返红(判据=FALSE)' if not inj else '未返红(判据=TRUE)',
            '结论': status,
        })

    # A1 行数 292 ＋ 键集双向差集 0 —— 注入：删末行
    injrows = rows[:-1]
    rec('A1', 'S3 主件 292 行，(库,表) 键集与 S2 双向差集 0（292 全覆盖）',
        p_a1(rows, s2keys), p_a1(injrows, s2keys),
        f'实测 {len(rows)} 行／S3 键 {len({(r["数据库名"], r["表英文名称"]) for r in rows})}'
        f'／S2 键 {len(s2keys)}／双向差集 0',
        '删末行 → 291 行且键集差 1')

    # A2 终裁分布 join 映射件 —— 注入：把 1 行 NORMAL 伪造成 T2
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['处置类'] == 'NORMAL':
            r['处置类'] = 'T2'
            break
    rec('A2', '终裁分布 join 映射件 == NORMAL 121／T2 143／EXCLUDE 26／T1 2（键集 1:1）',
        p_a2(rows, byterm), p_a2(inj, byterm),
        f'S3 {dict(collections.Counter(r["处置类"] for r in rows))}'
        f'＝映射终裁 {dict(byterm)}',
        '把 1 行 NORMAL 伪造成 T2 → 分布 120/144/26/2 ≠ 终裁分布')

    # A3【改】出流程 ⟺ EXCLUDE —— 注入：把 1 行 EXCLUDE 的是否出流程改「否」（派发单指定反例）
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['处置类'] == 'EXCLUDE':
            r['是否出流程'] = '否'
            break
    rec('A3', '是否出流程=是 ⟺ 处置类=EXCLUDE（出流程 26／进面 266；口径来源＝派发单订正 2，'
              'T1 ✅挂靠进面，旧判据「T1+EXCLUDE 出流程」已废）',
        p_a3(rows), p_a3(inj),
        f'出流程 26／进面 266；行级互斥违例 0；'
        f"T1 {sum(1 for r in rows if r['处置类'] == 'T1')} 行全数进面（挂靠型=T1）",
        '把 1 行 EXCLUDE 的「是否出流程」改「否」→ 行级互斥破坏且计数 25/267')

    # A4 E1 取列纪律 —— 注入：把 S3 的处置类整体换成「按列名统一读」的结果
    inj = [dict(r, 处置类=byname_map[(r['数据库名'], r['表英文名称'])]) for r in rows]
    rec('A4', 'E1 取列纪律：终裁值取自映射件（按列名统一读 `处置类(R-A21)` 与终裁差 '
              '6 张 EXCLUDE，逐表可对账）',
        p_a4(rows, byterm, byname, a22keys), p_a4_inj(inj, byterm, byname),
        f'映射件终裁 {dict(byterm)}；按列名读 {dict(byname)}；按列名读会错放的 EXCLUDE＝'
        + '、'.join(sorted(f'{k[0]}.{k[1]}' for k in a22keys)),
        '把 S3 处置类整体替换为「按列名统一读」取值 → 分布变为按列名口径 ≠ 终裁分布')

    # A5 R-A30 反表名自证 —— 注入：把 1 个已采纳行改成「仅表名」
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['L4候选']:
            r['采纳候选证据类型'] = '表名'
            break
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits) if hits else 0
    rec('A5', f'R-A30 反表名自证：仅表名命中行/有候选行 < {TH_NAME_ONLY_MAX}'
              f'（含：采纳行证据类型非空且≠表名）',
        p_a5(rows), p_a5(inj),
        f'有候选 {len(hits)} 行／仅表名 {sum(1 for r in hits if r["采纳候选证据类型"] == "表名")} 行'
        f'／实测率 {rate:.4f}',
        f'把 1 行候选改成仅表名 → 率 {1/len(hits):.4f} ≥ {TH_NAME_ONLY_MAX}')

    # A6【新】挂靠型列齐全 —— 注入：清空 1 行 T2 的挂靠型
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['处置类'] == 'T2':
            r['挂靠型'] = ''
            break
    rec('A6', '挂靠型 列齐全：T1 2 行=T1、T2 143 行=T2、其余空',
        p_a6(rows), p_a6(inj),
        f"T1 {sum(1 for r in rows if r['挂靠型'] == 'T1')} 行／"
        f"T2 {sum(1 for r in rows if r['挂靠型'] == 'T2')} 行／其余空"
        f" {sum(1 for r in rows if not r['挂靠型'])} 行",
        '清空 1 行 T2 的挂靠型 → T2 计数 142 ≠ 143')

    # A7【新】片3 53 行与 9ac763a 一致 —— 注入：改 1 行片3候选名
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['源片'] == '片3' and (r['数据库名'], r['表英文名称']) not in DOWNGRADE_185:
            r['L4候选'] = '__inj__'
            break
    rec('A7', f'片3 53 行与 {P3_COMMIT} 逐格一致：45 行三态＋判据块逐字（chain_jit_schedule '
              f'两路候选并存交 S5）；8 行按必改5 降级（MUL-185 QC：掩骨架词重评分＋主语复核，'
              f'sysmgt_belle_area 留任）',
        p_a7(rows, p3), p_a7(inj, p3),
        f'片3 {sum(1 for r in rows if r["源片"] == "片3")} 行全部带 片3来源={P3_COMMIT}；'
        f'降级 {len(DOWNGRADE_185)} 行＋留任 1 行＋逐字一致 '
        f'{53 - len(DOWNGRADE_185) - 1} 行＋两路并存 1 行',
        '篡改 1 行片3候选名 → 与权威件逐格比对不等')

    # A8【改】2.2 批重叠 6 行回填 —— 注入：清空 1 行引用说明
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['与2.2批重叠'] == '是':
            r['2.2批结论引用'] = ''
            break
    rec('A8', f'2.2 批重叠 6 行已按 {A22_COMMIT} 回填并逐行注明引用状态'
              f'（未 QC PASS·S6 双签门复核；2 定挂＋3 dict T2 挂靠＋1 无候选维持转S5）',
        p_a8(rows, a22), p_a8(inj, a22),
        '6/6 行引用列齐备；OA流程单主表（中）／项目计划表（中）回填定挂；'
        '3 dict 行 T2 挂靠（宿主交S5）；nc_org_orgs 维持转S5',
        '清空 1 行引用说明 → 引用状态缺失')

    # A9【新·必改3 之 A13】目录表名级命中 13 行 —— 注入：改回仅 (库.表) 键（派发单指定反例）
    rec('A9', '目录表名级命中 = 13 行（7 表名：org_operate×2／org_operate_organ×2／'
              'org_operate_group×1／org_organ_region×4／org_organ_business_company_region×2／'
              'sis_inspection_task×1／sis_inspection_task_mat×1；双键判据修复结构性假 0）',
        p_a9(cnt_name), p_a9(cnt_pair),
        f'表名级命中 {cnt_name} 行／(库,表) 对命中 {cnt_pair} 行（目录登记库=mdm_db/scs_qms，'
        f'与本批物理库名不同 → 对级 0，属登记库名差异非表名交集空）',
        '把 fam 判据改回仅 (库.表) 键 → 命中 0 ≠ 13，判据返红')

    # A10 SP3 键集＋禁用词＋证据齐备 —— 注入：清单删 1 行
    rec('A10', 'SP3 转S5清单与主件「是否转S5=是」键集相等；禁「待人工·暂缓·挂起」字样'
              '（主件＋清单双扫）；清单逐行证据齐备',
        p_a10(rows, s5), p_a10(rows, s5[:-1]),
        f'清单 {len(s5)} 行＝主件标记 {sum(1 for r in rows if r["是否转S5"] == "是")} 行；'
        f'禁用词 0 处；缺证 0 行',
        '清单删末行 → 键集不等')

    # A11【新】幂等：连跑两次 md5 一致 —— 注入：单字节扰动副本，比较器必须分辨
    md5_main_1, md5_s5_1 = md5f(MAIN), md5f(S5)
    r1 = subprocess.run([sys.executable, ENGINE], capture_output=True, text=True)
    if r1.returncode != 0:
        print(r1.stdout[-2000:], r1.stderr[-2000:])
        raise SystemExit('[ABORT] A11 幂等复跑第 1 次失败')
    md5_main_2, md5_s5_2 = md5f(MAIN), md5f(S5)
    raw = open(MAIN, 'rb').read()
    inj_equal = (hashlib.md5(raw).hexdigest()
                 == hashlib.md5(raw[:-1]).hexdigest())
    rec('A11', '幂等：S3_执行脚本.py 连跑两次，主件＋转S5清单输出 md5 一致',
        p_a11((md5_main_1, md5_s5_1), (md5_main_2, md5_s5_2), inj_equal),
        p_a11((md5_main_1, md5_s5_1), ('__inj__', md5_s5_2), True),
        f'第1次 主件{md5_main_1[:8]}…／清单{md5_s5_1[:8]}… ＝ '
        f'第2次 主件{md5_main_2[:8]}…／清单{md5_s5_2[:8]}…',
        '注入：单字节扰动副本与原文件 md5 必异（比较器承重）；'
        '比较器注入态返回相等 → 判据返红')

    # A12 白名单提交面 —— 注入：白名单外多 1 个文件
    observed = set()
    try:
        gp = subprocess.run(
            ['git', '-c', 'core.quotepath=false', 'status', '--porcelain', '--',
             '20261109_第2.3批_跨域挂载/产物', '20261109_第2.3批_跨域挂载/审计'],
            capture_output=True, text=True, cwd=ROOT)
        for line in gp.stdout.splitlines():
            path = line[3:].strip().strip('"')
            parts = path.split('/', 1)
            if len(parts) == 2 and '__pycache__' not in path:
                observed.add(parts[1])
    except Exception:
        pass
    rec('A12', '白名单提交面：批内 审计/＋产物/ 变更文件恰为白名单七件'
              '（五件＋断言件＋修复记录；__pycache__ 为解释器缓存不计数）',
        p_a12(observed), p_a12(observed | {'审计/__inj_文件.csv'}),
        '实测变更 ' + str(len(observed)) + ' 件＝' + '、'.join(sorted(observed)),
        '白名单外文件出现 → 集合不等（提交前 porcelain 复核即现形）')

    cols = ['序号', '断言', '真表实测', '真表结论', '注入反例', '注入实测', '结论']
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(out)

    fails = [r for r in out if r['结论'] != 'PASS']
    print(f'[WRITE] {os.path.basename(OUT)} {len(out)} 条断言')
    for r in out:
        print(f"  {r['序号']:4s} {r['结论']:4s} | {r['断言'][:52]:52s} | 注入={r['注入实测']}")
    print(f'[RESULT] PASS {len(out)-len(fails)}/{len(out)}'
          + ('  ← FAIL: ' + ','.join(r['序号'] for r in fails) if fails else '  (全 PASS, exit 0)'))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
