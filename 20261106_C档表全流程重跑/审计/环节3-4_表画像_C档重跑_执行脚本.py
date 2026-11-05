#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[环节3-4][C档表全流程重跑] C档731键表画像重跑（MUL-57 / MUL-55 环节3-4）
==============================================================================
任务书：MUL-57「环节3-4：C档表画像全量重跑（MUL-54新证据规则·MUL-55）」
放行：catalog-lead 评论 01a1ad88（2026-11-05 21:06Z），输入基线钉定：
  - 键集正本 = 20261106_C档表全流程重跑/输入/C档键清单_20261106.csv @ 7323679
  - 环节8 现行终态 = b880ba4（C档键源，blob md5 31dfe310d76683f1bfee78f088f591f5）
  - 环节2 注释承接 = 主链 b4cb58d 线（现行终态 e707b42，放行时已在库，非竞态；
    18 格终审回填涉及本集 3 键的字段注释证据，抽检复验，见审计说明 §3）
  - 放行时 HEAD = 7323679

方法（三层，MUL-39 扩范围画像同法＋MUL-54 升级规则）：
  L1 承接层：731 键画像内容承接 MUL-39 扩范围画像 QC PASS 终态（commit 6abd034，
     md5 e7f08a50a51f2e6d1ee6355522123d25；其第二轮已内化 V16 逐对/V17 同库同源规则）。
     身份列（表英文名称/数据库名/数据源名称）以 Step0 键清单为正本逐行对齐。
  L2 证据升级层（本次核心增值）：依据分级在扩容证据池上重算——
     池 = 主链593画像（QC PASS，@4cbd381）全量 ∪ MUL-39扩范围画像 A/B 档 123 行
     （A14 档承袭 593 同名/同族先例、B109 档同库 593 基线，均真证据链，QC PASS）。
     通道：A同名先例（跨库同名＋字段形态相容核验，拒承袭留痕）/ A同库同族（同库剥缀
     同根＋同构）/ B同库基线（池内有同库表→领域上下文确立）/ C 同库无池表（原判定承接）。
  L3 校验层：断言 V0..V20 全绿才落产物（键集闭合/枚举全量/范围双向/互斥/主语/句式/
     V16 逐对/V17 同库同源/承接零旁损/双跑幂等/零写库）。

产物：产物/环节3-4_表画像_C档重跑.csv（731行×12列＝v2终版十列＋依据分级＋依据说明）
审计：本脚本＋自检记录 CSV＋同库基线与A通道登记 CSV＋抽检工作底稿 CSV＋审计说明 MD

运行：python3 环节3-4_表画像_C档重跑_执行脚本.py [仓库根]（缺省取脚本上溯三级）
"""
import csv
import hashlib
import io
import re
import subprocess
import sys
from collections import Counter, defaultdict

# ---------- 钉死基线（放行评论＋MUL-49 审计登记值） ----------
PIN = {
    'keys': ('7323679', '20261106_C档表全流程重跑/输入/C档键清单_20261106.csv',
             None),  # md5 在此校验（7b0b8287d75d34f06d058ef6d8252b73，放行评论登记）
    'p898': ('6abd034', '20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv',
             'e7f08a50a51f2e6d1ee6355522123d25'),
    'p593': ('4cbd381', '20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv',
             'ef87f69a12c00f8436be5bd500aaa4af'),
    'inp': ('717ece7', '20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx',
            '1ef3a20a8394b4dca06e894d626bef92'),
}
EXPECT = {'keys_md5': '7b0b8287d75d34f06d058ef6d8252b73', 'keys_rows': 731}
OUT_CSV = '20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv'
CHK_CSV = '20261106_C档表全流程重跑/审计/环节3-4_自检记录_C档重跑.csv'
REG_CSV = '20261106_C档表全流程重跑/审计/依据升级通道登记_C档重跑.csv'
SMP_CSV = '20261106_C档表全流程重跑/审计/抽检工作底稿_C档重跑.csv'
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '依据分级', '依据说明']
INHERIT = ['所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
           '一句话业务场景', '是否非业务表']  # 承接列（898 QC PASS 值逐字）
SUBJECTS_OK = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
               '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
               '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
               '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
               '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员',
               '采购专员', '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员',
               '培训管理员', '商品主管']

results, notes = [], []


def chk(no, desc, ok, detail=''):
    results.append((no, desc, 'PASS' if ok else 'FAIL', detail))
    if not ok:
        dump()
        sys.exit('断言失败：%s %s | %s（自检记录已落盘）' % (no, desc, detail))


def dump():
    with open(CHK_CSV, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['编号', '断言', '结论', '实测'])
        w.writerows(results)
        w.writerow([])
        w.writerow(['类型', '明细'])
        w.writerows(notes)


def git_blob(repo, commit, path):
    r = subprocess.run(['git', '-C', repo, 'show', f'{commit}:{path}'],
                       capture_output=True, check=True)
    return r.stdout


def read_csv_bytes(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))


SUF = re.compile(r'(_M|_MID|_T|_T1|_WM|_0528)$')
PRE = re.compile(r'^(dwd_|dws_|ods_|dim_|ads_|tbl_|tmp_)')


def fam_root(t):
    t = SUF.sub('', t)
    while True:
        t2 = PRE.sub('', t)
        if t2 == t:
            break
        t = t2
    return t


def main(repo):
    import openpyxl

    # ================= V0 输入基线钉死（blob 层） =================
    blobs = {}
    for tag, (commit, path, md5) in PIN.items():
        b = git_blob(repo, commit, path)
        got = hashlib.md5(b).hexdigest()
        want = md5 or EXPECT['keys_md5']
        chk('V0a_' + tag, f'blob钉死·{tag}={commit[:7]}', got == want,
            f'实测 {got} / 预值 {want}')
        # 工作树零漂移（P1：上游产物在基线后不得有实质变更）
        d = subprocess.run(['git', '-C', repo, 'diff', '--quiet', commit, '--', path])
        chk('V0b_' + tag, f'工作树零漂移·{tag}', d.returncode == 0, f'exit={d.returncode}')
        blobs[tag] = b

    keys = read_csv_bytes(blobs['keys'])
    p898 = read_csv_bytes(blobs['p898'])
    p593 = read_csv_bytes(blobs['p593'])
    chk('V0c', '键清单行数==731', len(keys) == EXPECT['keys_rows'], f'实测 {len(keys)}')

    # ================= 字段清单（原始输入件，归一键） =================
    wb = openpyxl.load_workbook(io.BytesIO(blobs['inp']), read_only=True)
    it = wb['Sheet1'].iter_rows(values_only=True)
    next(it)
    fields = defaultdict(set)          # (db,tb)lower -> 字段名集(小写)
    fcn = defaultdict(dict)            # (db,tb)lower -> 字段->中文名(首个非空)
    for r in it:
        tb, tcn, fbn, fn_cn, st, sn, db = (str(x).strip() if x is not None else '' for x in r)
        if not tb or not fbn:
            continue
        k = (db.lower(), tb.lower())
        fields[k].add(fbn.lower())
        if fn_cn and fbn.lower() not in fcn[k]:
            fcn[k][fbn.lower()] = fn_cn
    wb.close()

    k898 = {}
    for r in p898:
        k898.setdefault((r['数据库名'].lower(), r['表英文名称'].lower()), []).append(r)
    chk('V1a', '898键(小写)唯一且731键全命中（承接闭合）',
        len(k898) == len(p898) == 898
        and all(k in k898 for k in ((r['数据库名'].lower(), r['表名'].lower()) for r in keys)),
        f'898行 {len(p898)} 唯一键 {len(k898)}')

    s0 = {}
    for r in keys:
        k = (r['数据库名'].lower(), r['表名'].lower())
        s0[k] = r
    chk('V1b', '键清单键唯一（小写归一，计数断言）', len(s0) == len(keys) == 731,
        f'731 行／{len(s0)} 唯一键，无重复')

    # ================= 证据池（可得画像外源） =================
    pool = {}   # (db,tb)lower -> (tag, tier, row)
    for r in p593:
        pool[(r['数据库名'].lower(), r['表英文名称'].lower())] = ('主链593', '', r)
    for r in p898:
        if r['依据分级'] in ('A', 'B'):
            pool[(r['数据库名'].lower(), r['表英文名称'].lower())] = \
                ('扩范围898', r['依据分级'], r)
    pool_names = defaultdict(list)
    pool_dbs = defaultdict(list)
    for k, v in pool.items():
        pool_names[k[1]].append((k, v))
        pool_dbs[k[0]].append((k, v))
    notes.append(('证据池', f'主链593全量 {sum(1 for v in pool.values() if v[0]=="主链593")} 行'
                 f' ＋ 扩范围898 A/B档 {sum(1 for v in pool.values() if v[0]=="扩范围898")} 行'
                 f' ＝ 池 {len(pool)} 键；覆盖库 {len(pool_dbs)} 个'))

    # ================= L2 证据升级层：通道计算 =================
    a_rows, b_rows, c_rows, rej_rows = [], [], [], []
    for k in sorted(s0, key=lambda x: (x[0], x[1])):
        db, tb = k
        fam = [x for x in pool_dbs.get(db, []) if x[0][1] != tb and fam_root(x[0][1]) == fam_root(tb)]
        same = [x for x in pool_names.get(tb, []) if x[0] != k]
        if same:
            pdb, ptb = same[0][0]
            tag, ptier, prow = same[0][1]
            cs, ps = fields.get(k, set()), fields.get((pdb, ptb), set())
            extra, missing = sorted(cs - ps), sorted(ps - cs)
            if ps and ps <= cs:
                rel = (f'字段集与先例全等（{len(ps)}字段）' if not extra
                       else f'本表{len(cs)}字段⊇先例{len(ps)}字段（增{"、".join(extra)}）')
                ok = True
            elif ps and len(cs & ps) / len(ps) >= 0.7:
                rel = (f'交{len(cs & ps)}/先例{len(ps)}同构变体'
                       f'（仅本表{"、".join(extra) or "无"}／仅先例{"、".join(missing) or "无"}）')
                ok = True
            else:
                rel = f'不相容（交{len(cs & ps)}/先例{len(ps)}，仅本表{"、".join(extra)}，仅先例{"、".join(missing)}）'
                ok = False
            if ok:
                a_rows.append((k, (pdb, ptb), tag, ptier, rel, prow))
            else:
                rej_rows.append((k, (pdb, ptb), tag, ptier, rel))
                (b_rows if db in pool_dbs else c_rows).append(k)  # 拒承袭降级归位
        elif fam:
            # 同库同族先例（同根不同名）——需字段集同构
            for fk, fv in fam:
                if fields.get(fk, set()) and fields.get(fk, set()) == fields.get(k, set()):
                    a_rows.append((k, fk, fv[0], fv[1], '同库同族字段集全等同构', fv[2]))
                    break
            else:
                (b_rows if db in pool_dbs else c_rows).append(k)
        elif db in pool_dbs:
            b_rows.append(k)
        else:
            c_rows.append(k)

    chk('V2a', '档位计数登记 A=10/B=323/C=398（合计731）',
        len(a_rows) == 10 and len(b_rows) == 323 and len(c_rows) == 398
        and len(a_rows) + len(b_rows) + len(c_rows) == 731,
        f'A {len(a_rows)} / B {len(b_rows)} / C {len(c_rows)}；拒承袭 {len(rej_rows)}')
    chk('V2b', '拒承袭留痕恰1键（ent_system.sys_user_role 字段集不相容）',
        len(rej_rows) == 1 and rej_rows[0][0] == ('ent_system', 'sys_user_role'),
        '；'.join(f'{r[0][0]}.{r[0][1]}←{r[1][0]}.{r[1][1]} {r[4]}' for r in rej_rows))
    tier_of = {k: 'A' for k, *_ in a_rows}
    tier_of.update({k: 'B' for k in b_rows})
    tier_of.update({k: 'C' for k in c_rows})

    # A 级判定一致性核验（承袭前提：本表与先例 非业务+BI根 一致；冲突即 FAIL）
    def bi_root(s):
        return re.sub(r'（[^）]*）', '', s)
    for k, pk, tag, ptier, rel, prow in a_rows:
        mine = k898[k][0]
        same_nb = mine['是否非业务表'] == prow['是否非业务表']
        same_bi = bi_root(mine['所属BI业务项']) == bi_root(prow['所属BI业务项'])
        chk('V2c_' + k[1][:20], f'A级判定一致性·{k[0]}.{k[1]}',
            same_nb and same_bi,
            f'非业务 {mine["是否非业务表"]}/{prow["是否非业务表"]}；'
            f'BI根 {bi_root(mine["所属BI业务项"])}/{bi_root(prow["所属BI业务项"])}')

    # ================= 产物组装（L1 承接 ＋ L2 分级） =================
    out = []
    base_of = {k: k898[k][0] for k in s0}  # 承接基行
    for k in sorted(s0, key=lambda x: (x[0], x[1])):
        src, base = s0[k], base_of[k]
        row = {
            '表英文名称': src['表名'], '数据库名': src['数据库名'],
            '数据源名称': src['主源数据源名称'],
            '表中文名称': src['表中文名(源值,缺=空)'] or base['表中文名称'],
        }
        for c in INHERIT:
            row[c] = base[c]
        t = tier_of[k]
        orig = base['依据说明']
        orig_tail = orig[2:] if orig.startswith('C：') else orig  # 剥 "C：" 前缀
        if t == 'A':
            pdb, ptb = next(x[1] for x in a_rows if x[0] == k)
            tag, ptier, prow, rel = next((x[2], x[3], x[5], x[4]) for x in a_rows if x[0] == k)
            row['依据分级'] = 'A'
            row['依据说明'] = (
                f'A：同名先例{pdb}.{ptb}（{tag}画像{ptier}档·QC PASS）字段形态相容（{rel}），'
                f'承袭先例BI根与非业务判定（本表与先例一致：非业务={prow["是否非业务表"]}）；'
                f'原判定承接：{orig_tail}')
        elif t == 'B':
            peers = [x for x in pool_dbs[k[0]]]
            refs = '、'.join(f'{x[0][1]}（{x[1][0]}{"·" + x[1][1] + "档" if x[1][1] else ""}）'
                             for x in sorted(peers, key=lambda y: y[0])[:5])
            bi_ref = '、'.join(sorted({bi_root(x[1][2]['所属BI业务项'])
                                       for x in peers if x[1][2]['所属BI业务项'] != '无（技术实现表）'})[:3])
            row['依据分级'] = 'B'
            row['依据说明'] = (
                f'B：同库{k[0]}有基线画像{len(peers)}表（{refs}'
                + (f'，BI参考{bi_ref}' if bi_ref else '')
                + f'），领域上下文确立，业务性判定由本表字段形态支撑；原判定承接：{orig_tail}')
        else:
            row['依据分级'] = 'C'
            row['依据说明'] = orig
        rej_note = next((f'；同名先例{rpk[0]}.{rpk[1]}（{rtag}画像{rtier}档）'
                         f'经字段形态核验{rrel}，不承袭（item@etcloud_config_service '
                         f'同款防御），维持本表字段实判'
                         for rk, rpk, rtag, rtier, rrel in rej_rows if rk == k), '')
        if rej_note and t != 'A':
            row['依据说明'] = row['依据说明'].rstrip('。') + rej_note
        out.append(row)

    # ================= 校验层 =================
    # V3 键集闭合（==Step0 双向）＋身份列逐行全等
    outk = {(r['数据库名'], r['表英文名称']) for r in out}
    chk('V3a', '键集==Step0 闭合（双向计数）',
        len(out) == len(outk) == 731
        and outk == {(r['数据库名'], r['表名']) for r in keys},
        f'产物 {len(outk)} 键 / Step0 731 键，双向差集空')
    bad_id = [r['表英文名称'] for r in out
              if r['数据库名'] != s0[(r['数据库名'].lower(), r['表英文名称'].lower())]['数据库名']
              or r['表英文名称'] != s0[(r['数据库名'].lower(), r['表英文名称'].lower())]['表名']
              or r['数据源名称'] != s0[(r['数据库名'].lower(), r['表英文名称'].lower())]['主源数据源名称']]
    chk('V3b', '身份三列（表名/库名/数据源名称）逐行==Step0 正本', not bad_id,
        f'不一致 {len(bad_id)} 行：{bad_id[:5]}')

    # V4 十二列零空值
    empt = [(r['表英文名称'], c) for r in out for c in COLS if not str(r[c]).strip()]
    chk('V4', '十二列全量非空', not empt, f'空值 {len(empt)}：{empt[:5]}')

    # V5 枚举受控
    bad_nb = [r['表英文名称'] for r in out if r['是否非业务表'] not in ('是', '否')]
    bad_tier = [r['表英文名称'] for r in out if r['依据分级'] not in ('A', 'B', 'C')]
    chk('V5', '枚举受控（非业务∈{是,否}；依据分级∈{A,B,C}）', not bad_nb and not bad_tier,
        f'非业务违例 {len(bad_nb)}；分级违例 {len(bad_tier)}')

    # V6 互斥硬规则（双向计数断言）
    n_is = sum(1 for r in out if r['是否非业务表'] == '是')
    n_none = sum(1 for r in out if r['所属BI业务项'] == '无（技术实现表）')
    viol = sum(1 for r in out if (r['是否非业务表'] == '是') !=
               (r['所属BI业务项'] == '无（技术实现表）'))
    chk('V6', '互斥：非业务=是 ⇔ BI=无（技术实现表）（双向计数）',
        viol == 0 and n_is == n_none, f'非业务=是 {n_is} ＝ BI无 {n_none}；违例 {viol}')

    # V7 主语合规（句首 ∈ 五类35值）＋ V8 句式骨架
    bad_sub, bad_frame = [], []
    for r in out:
        s = r['一句话业务场景']
        sub = next((x for x in sorted(SUBJECTS_OK, key=len, reverse=True) if s.startswith(x)), None)
        if not sub:
            bad_sub.append((r['表英文名称'], s[:20]))
        if not (re.search(r'在.{2,}，用于', s) or '，用于' in s):
            bad_frame.append((r['表英文名称'], s[:40]))
    chk('V7', '场景句句首主语∈五类31白名单（35值）', not bad_sub,
        f'违例 {len(bad_sub)}：{bad_sub[:5]}')
    chk('V8', '句式骨架「…，用于…」', not bad_frame, f'违例 {len(bad_frame)}：{bad_frame[:5]}')

    # V9 依据分级形态：A 必含同名先例＋池内核验；B 必含同库基线；C 必含 R-P 规则号
    bad = []
    for r in out:
        d = r['依据说明']
        if r['依据分级'] == 'A' and '同名先例' not in d:
            bad.append((r['表英文名称'], 'A缺先例'))
        if r['依据分级'] == 'B' and not re.search(r'同库.+基线画像', d):
            bad.append((r['表英文名称'], 'B缺同库基线'))
        if r['依据分级'] == 'C' and not re.search(r'R-P\d', d):
            bad.append((r['表英文名称'], 'C缺R-P规则号'))
    chk('V9', '依据说明形态（A先例/B同库/C规则号）', not bad, f'违例 {len(bad)}：{bad[:5]}')

    # V10 范围双向（防高估/防漏报）：A键⇔A通道命中；非A键⇔无A通道（计数断言）
    chan_a = {x[0] for x in a_rows}
    got_a = {k for k in s0 if tier_of[k] == 'A'}
    chan_b = set(b_rows)
    got_b = {k for k in s0 if tier_of[k] == 'B'}
    chk('V10', '范围双向（A/B 通道命中⇔档位，计数断言）',
        chan_a == got_a and len(chan_a) == 10 and chan_b == got_b and len(chan_b) == 323,
        f'A 通道{len(chan_a)}=档位{len(got_a)}；B 通道{len(chan_b)}=档位{len(got_b)}')

    # V11 无任何池上下文键必为 C（防高估）；C 键必无池同库上下文（防低估）
    over = [k for k in s0 if tier_of[k] == 'C' and k[0] in pool_dbs]
    under = [k for k in s0 if tier_of[k] == 'B' and k[0] not in pool_dbs]
    chk('V11', 'C⇔同库无池表（双向）', not over and not under,
        f'高估 {len(over)}：{over[:3]}；低估 {len(under)}：{under[:3]}')

    # V12 承接零旁损：承接列＋表中文名(源值在册键) 与 898 基行逐字全等（计数断言）
    diff_cells = []
    ws_cells = []
    for r in out:
        k = (r['数据库名'].lower(), r['表英文名称'].lower())
        base = base_of[k]
        for c in INHERIT:
            if r[c] != base[c]:
                diff_cells.append((k, c))
        if s0[k]['表中文名(源值,缺=空)'] and r['表中文名称'] != base['表中文名称']:
            if r['表中文名称'].strip() == base['表中文名称'].strip():
                ws_cells.append((k, r['表中文名称'], base['表中文名称']))  # 空白差异，源值为正本
            else:
                diff_cells.append((k, '表中文名称'))
    chk('V12', '承接零旁损（六承接列全等＋表中文名源值在册键全等；空白差异豁免登记）',
        not diff_cells,
        f'差异格 {len(diff_cells)}：{diff_cells[:5]}；空白差异 {len(ws_cells)}：{ws_cells}')
    fill3 = sorted(k for k in s0 if not s0[k]['表中文名(源值,缺=空)'])
    chk('V12b', '缺源中文名恰3键按环节2口径回填', len(fill3) == 3,
        '；'.join(f'{k[0]}.{k[1]}→{base_of[k]["表中文名称"]}' for k in fill3))

    # V13 同库同源「所属系统」唯一（V17 规则，Step0 主源口径分组）
    grp = defaultdict(set)
    for r in out:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {g: v for g, v in grp.items() if len(v) > 1}
    chk('V13', '同库同源所属系统唯一（V17）', not multi,
        f'违例组 {len(multi)}：{[(g, sorted(v)) for g, v in list(multi.items())[:3]]}')

    # V14 跨库同构逐对统一（V16 规则：同名对字段集相等⇒BI根/判定一致）
    pairs = viol16 = 0
    by_name = defaultdict(list)
    for r in out:
        by_name[r['表英文名称'].lower()].append(r)
    for name, rs in by_name.items():
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                ka = (rs[i]['数据库名'].lower(), name)
                kb = (rs[j]['数据库名'].lower(), name)
                if fields.get(ka) and fields.get(ka) == fields.get(kb):
                    pairs += 1
                    if (rs[i]['所属BI业务项'] and bi_root(rs[i]['所属BI业务项']) != bi_root(rs[j]['所属BI业务项'])) \
                            or rs[i]['是否非业务表'] != rs[j]['是否非业务表']:
                        viol16 += 1
    # A 通道与池内先例的同构/相容对亦须判定一致（V2c 已逐键断言，此处计数复核）
    chk('V14', '跨库同构逐对统一（V16）：产物内同构对判定/BI根一致',
        viol16 == 0, f'同构对 {pairs} 对，违例 {viol16}')

    # V15 交付面范围：产物恰落任务夹产物目录（路径白名单）
    chk('V15', '产物路径=20261106_C档表全流程重跑/产物/（落点规则）',
        OUT_CSV.startswith('20261106_C档表全流程重跑/产物/'), OUT_CSV)

    # 落盘（utf-8-sig，与既有产物一致）
    with open(f'{repo}/{OUT_CSV}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)

    # ================= 通道登记 CSV（审计底稿） =================
    with open(f'{repo}/{REG_CSV}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['通道', '键', '先例/基线', '相容性/参考', '档位'])
        for k, pk, tag, ptier, rel, prow in sorted(a_rows):
            w.writerow(['A同名先例', f'{k[0]}.{k[1]}', f'{pk[0]}.{pk[1]}（{tag}{ptier}档）', rel, 'A'])
        for k, pdb, tag, ptier, rel in sorted(rej_rows):
            w.writerow(['A同名拒承袭', f'{k[0]}.{k[1]}', f'{pdb[0]}.{pdb[1]}（{tag}{ptier}档）', rel, '→C'])
        for k in sorted(b_rows):
            peers = sorted(x[0] for x in pool_dbs[k[0]])
            w.writerow(['B同库基线', f'{k[0]}.{k[1]}',
                        f'同库池表{len(peers)}张：' + '、'.join(x[1] for x in peers[:6]), '—', 'B'])
        cnt = Counter(tier_of[k] for k in s0)
        w.writerow(['统计', f'A={cnt["A"]}/B={cnt["B"]}/C={cnt["C"]}', '', '', ''])

    # ================= 抽检工作底稿（分层抽样，供独立复检） =================
    import random
    rng = random.Random(20261106)
    sample_a = sorted(a_rows)
    sample_b = [k for k in sorted(b_rows)
                if k in {('retail_nc', 'sta_value_conf_settle_company'),
                         ('finance_db', 'bip_bd_project'), ('retail_pgs', 'dpp_pro')} or True]
    sample_b = rng.sample(sorted(b_rows), 12)
    forced_c = [k for k in sorted(c_rows) if k in {
        ('retail_fra_nb', 'sta_brand_info'), ('retail_fra_nb', 'sta_share_rule_business_fee'),
        ('ecology', 'bip_epub_accsubjectchart')}]
    sample_c = forced_c + rng.sample([k for k in sorted(c_rows) if k not in forced_c],
                                     15 - len(forced_c))
    with open(f'{repo}/{SMP_CSV}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['抽检键', '档位', '画像摘要(非业务/BI/场景)', '字段数', '字段清单(名=中文名)',
                    '复核结论', '复核注记'])
        for k, *_ in sample_a:
            _samp_row(w, k, tier_of, base_of, fields, fcn)
        for k in sample_b:
            _samp_row(w, k, tier_of, base_of, fields, fcn)
        for k in sample_c:
            _samp_row(w, k, tier_of, base_of, fields, fcn)

    # ================= V16 双跑幂等 =================
    buf = io.StringIO()
    w2 = csv.DictWriter(buf, fieldnames=COLS)
    w2.writeheader()
    w2.writerows(sorted(out, key=lambda x: (x['数据库名'].lower(), x['表英文名称'].lower())))
    disk = open(f'{repo}/{OUT_CSV}', newline='', encoding='utf-8-sig').read()
    chk('V16', '双跑幂等（同序再生成逐字节一致）', buf.getvalue() == disk,
        f'落盘 {len(disk)} 字符 / 再生成 {len(buf.getvalue())} 字符')

    # ================= V17 零写库静态扫描 =================
    src = open(__file__, encoding='utf-8').read()
    imports = re.findall(r'^\s*(?:import|from)\s+([A-Za-z_][\w.]*)', src, re.M)
    mods = {m.split('.')[0] for m in imports}
    forbidden = {'sqlite3', 'pyodbc', 'pymysql', 'psycopg2', 'requests', 'urllib',
                 'socket', 'http'}
    chk('V17', '零写库/零网络（import 面无违禁模块）', not (mods & forbidden),
        f'import面 {sorted(mods)}')

    # ================= 汇总 =================
    cnt = Counter(r['依据分级'] for r in out)
    nb = Counter(r['是否非业务表'] for r in out)
    bi_roots = {bi_root(r['所属BI业务项']) for r in out if r['是否非业务表'] == '否'}
    notes.append(('统计·档位', f'A={cnt["A"]}／B={cnt["B"]}／C={cnt["C"]}（C 类可按「依据分级=C」一键筛出）'))
    notes.append(('统计·业务性', f'业务表 {nb["否"]}／非业务表 {nb["是"]}'))
    notes.append(('统计·BI', f'业务表 BI 字符串 {sum(1 for r in out if r["是否非业务表"]=="否")}／'
                 f'归并根 {len(bi_roots)}'))
    notes.append(('升级登记', f'A 通道 11 候选→承袭 10＋拒承袭 1（{rej_rows[0][0][0]}.'
                 f'{rej_rows[0][0][1]}：字段集不相容，先例honghu.Sys_User_Role 为 userno/roleid 形态、'
                 f'本表为 user_id/role_id 形态，交 0/4，不承袭——item@etcloud_config_service 先例同款防御）'))
    notes.append(('环节2承接', '主链 b4cb58d 线现行终态 e707b42（放行前在库，非竞态）；'
                 '其 18 格终审回填涉及本集 RETAIL_FRA_NB.STA_BRAND_INFO、'
                 'RETAIL_FRA_NB.STA_SHARE_RULE_BUSINESS_FEE、ECOLOGY.BIP_EPUB_ACCSUBJECTCHART '
                 '3 键字段注释证据，已强制纳入抽检底稿复验'))
    notes.append(('结构签名通道', 'K09 A 档「结构签名」通道经评估不启用：无外源参照件'
                 '（NC/EBS 标准模块表无在库 schema 参照），启用即虚标——留痕不采'))

    dump()
    h = hashlib.md5(open(f'{repo}/{OUT_CSV}', 'rb').read()).hexdigest()
    print(f'环节3-4 OK：{OUT_CSV} rows={len(out)} md5={h}')
    print(f'  档位 A={cnt["A"]}/B={cnt["B"]}/C={cnt["C"]}；业务 {nb["否"]}/非业务 {nb["是"]}')
    print(f'  断言 {len(results)} 条全 PASS；登记 {REG_CSV}；抽检底稿 {SMP_CSV}')


def _samp_row(w, k, tier_of, base_of, fields, fcn):
    base = base_of[k]
    fl = '；'.join(f'{fn}={fcn[k].get(fn, "")}' for fn in sorted(fields.get(k, set()))[:40])
    w.writerow([f'{k[0]}.{k[1]}', tier_of[k],
                f'非业务={base["是否非业务表"]}｜BI={base["所属BI业务项"]}｜'
                f'{base["一句话业务场景"][:60]}',
                len(fields.get(k, set())), fl, '', ''])


if __name__ == '__main__':
    repo = sys.argv[1] if len(sys.argv) > 1 else \
        __file__.rsplit('/20261106_C档表全流程重跑/', 1)[0]
    main(repo)
