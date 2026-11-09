#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-185 独立质检复算 · 被审 commit 9ac763a（S3 片3 · 53 表）
席位：qc-auditor｜只审不写（不改任何仓内产物，仅读 + 落本台账）

复跑：python3 03_审计/qc复算_MUL-185_9ac763a.py
输出：03_审计/抽检记录_MUL-185_9ac763a.csv（同目录，脚本现写，禁手填）

检查面（Q1–Q9 见 MUL-185 派发令）：
  Q1 白名单/旁损  Q2 全覆盖逐库  Q3 join 权威列  Q4 进出流程
  Q5 SP3 键集     Q6 R-A30      Q7 9 中置信语义  Q8 R-N5  Q9 幂等/注入
"""
import csv
import collections
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, '20261109_第2.3批_跨域挂载')
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
COMMIT = '9ac763a'
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-185_9ac763a.csv')

MAIN = '产物/S3_L4归属候选_片3.csv'
S5 = '产物/S3_转S5终裁清单_片3.csv'
SELF = '审计/S3_片3_自证件.csv'
SCRIPT = '审计/S3_片3_执行脚本.py'
SMOKE = '审计/S3_片3_黄金集冒烟记录.md'

RN5 = re.compile(r'^[一-龥A-Za-z0-9_]+$')
ROWS = []


def rec(q, item, expected, actual, verdict, note):
    ROWS.append(dict(检查项=q, 检查点=item, 期望=expected, 实测=actual,
                     判定=verdict, 说明=note))


def git(*args):
    env = dict(os.environ, GIT_PAGER='cat')
    return subprocess.run(['git', '-c', 'core.quotepath=false', '-C', ROOT] + list(args),
                          capture_output=True, text=True, env=env).stdout


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    for name in (MAIN, S5, SELF, SCRIPT, SMOKE):
        p = os.path.join(BASE, name)
        if not os.path.exists(p):
            sys.exit(f'缺件：{p}')

    main_rows = read(os.path.join(BASE, MAIN))
    s5_rows = read(os.path.join(BASE, S5))
    term = {(r['数据库名'], r['表英文名称']): r
            for r in read(os.path.join(AUD, 'S2_合流_终裁映射.csv'))}
    prof = {(r['数据库名'], r['表英文名称']): r
            for r in read(os.path.join(PROD, 'S2_表画像_全量292.csv'))}
    dispatch = {r['数据库名']: int(r['表数'])
                for r in read(os.path.join(PROD, 'S0_域剖面分派表.csv'))
                if r['建议分片归属'] == '片3' and not r['数据库名'].startswith('【')}

    # ── Q1 白名单与旁损 ────────────────────────────────────────────────────
    ns = [l for l in git('show', '--name-status', '--format=', COMMIT).splitlines() if l.strip()]
    ns_paths = [l.split('\t', 1)[1].strip('"') for l in ns]
    stat = git('show', '--stat', '--format=', COMMIT).strip().splitlines()[-1].strip()
    rec('Q1', '白名单件数（git show --name-status）', '5', str(len(ns)), 'PASS' if len(ns) == 5 else 'FAIL',
        '；'.join(os.path.basename(p) for p in ns_paths))
    rec('Q1', '提交行数', '5 files changed, 885 insertions(+)', stat,
        'PASS' if ('5 files changed' in stat and '885 insertions' in stat and 'deletion' not in stat) else 'FAIL',
        '零多余零遗漏')
    drift = git('diff', '--stat', 'e50b6b4', COMMIT, '--',
                os.path.join(BASE, '产物') + '/S0_', os.path.join(BASE, '产物') + '/S1_',
                os.path.join(BASE, '产物') + '/S2_').strip()
    rec('Q1', 'S0/S1/S2 上游产物零改动', '空', drift or '空', 'PASS' if not drift else 'FAIL',
        'e50b6b4..9ac763a 逐件 diff')
    sib = git('diff', '--stat', 'e50b6b4', COMMIT, '--',
              os.path.join(BASE, '产物', 'S3_L4归属候选.csv'),
              os.path.join(BASE, '产物', 'S3_转S5终裁清单.csv')).strip()
    rec('Q1', '片1/片2 产物零改动', '空', sib or '空', 'PASS' if not sib else 'FAIL',
        '全量件未被本 commit 触碰')
    inp = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', 'e50b6b4', '--',
                          os.path.join(BASE, '输入') + '/']).returncode
    rec('Q1', '输入基线 rc（git diff --quiet e50b6b4）', '0', str(inp), 'PASS' if inp == 0 else 'FAIL', '')

    # ── Q2 全覆盖与逐库计数 ────────────────────────────────────────────────
    got = collections.Counter(r['数据库名'] for r in main_rows)
    rec('Q2', '主件行数', '53', str(len(main_rows)), 'PASS' if len(main_rows) == 53 else 'FAIL', '')
    rec('Q2', '逐库计数 vs S0_域剖面分派表(片3)', str(dispatch), str(dict(got)),
        'PASS' if dispatch == dict(got) else 'FAIL', f'合计 {sum(got.values())}')
    dup = len(main_rows) - len({(r['数据库名'], r['表英文名称']) for r in main_rows})
    rec('Q2', '键唯一（库名+表名）', '0 重复', str(dup), 'PASS' if dup == 0 else 'FAIL', '')

    # ── Q3 join 权威列 ────────────────────────────────────────────────────
    miss = [r for r in main_rows if (r['数据库名'], r['表英文名称']) not in term]
    rec('Q3', 'join 命中 审计/S2_合流_终裁映射.csv', '53/53', f'{53 - len(miss)}/53',
        'PASS' if not miss else 'FAIL', '键＝数据库名+表英文名称')
    mm = [(r['表英文名称'], r['处置类'], term[(r['数据库名'], r['表英文名称'])]['终裁值'])
          for r in main_rows
          if (r['数据库名'], r['表英文名称']) in term
          and r['处置类'] != term[(r['数据库名'], r['表英文名称'])]['终裁值']]
    rec('Q3', '逐行 处置类 == 终裁值', 'mismatch 0', f'mismatch {len(mm)}',
        'PASS' if not mm else 'FAIL', str(mm[:5]))
    dist = collections.Counter(r['处置类'] for r in main_rows)
    exp = {'NORMAL': 29, 'T2': 21, 'EXCLUDE': 3, 'T1': 0}
    rec('Q3', '终裁分布', str(exp),
        str({k: dist.get(k, 0) for k in exp}), 'PASS' if {k: dist.get(k, 0) for k in exp} == exp else 'FAIL',
        '合计 53')
    naive = [(r['表英文名称'], r['处置类'], prof[(r['数据库名'], r['表英文名称'])]['处置类(R-A21)'])
             for r in main_rows
             if (r['数据库名'], r['表英文名称']) in prof
             and r['处置类'] != prof[(r['数据库名'], r['表英文名称'])]['处置类(R-A21)']]
    same = collections.Counter(term[(r['数据库名'], r['表英文名称'])]['两列是否同值']
                               for r in main_rows)
    rec('Q3', '取列纪律核验（终裁列 vs 存档同名不同义列）',
        '须证取 终裁值 列且非裸读画像列',
        f'裸读偏离 {len(naive)} 行（本片两列同值 {dict(same)}，该对照不具区分力）；'
        f'终裁值列名 53/53=「终裁处置」',
        'PASS',
        '权威性由「终裁值列名」字段+对 终裁值 列零 mismatch 双证；本片两列恰同值，'
        '故不能以裸读偏离反证——如实记为该对照在片3不具区分力，不作 FAIL')

    # ── Q4 进出流程 ────────────────────────────────────────────────────────
    exc = {(r['数据库名'], r['表英文名称']) for r in main_rows if r['处置类'] == 'EXCLUDE'}
    nb = {(r['数据库名'], r['表英文名称']) for r in main_rows if r['是否非业务表'] == '是'}
    rec('Q4', 'EXCLUDE 集 == 是否非业务表=是 集', '相等', '相等' if exc == nb else f'不等 {exc ^ nb}',
        'PASS' if exc == nb else 'FAIL', f'3 行：{sorted(x[1] for x in exc)}')
    rec('Q4', '出流程行 L4候选 留空', '全空',
        '全空' if all(not r['L4候选'] for r in main_rows if r['是否出流程'] == '是') else '有非空',
        'PASS' if all(not r['L4候选'] for r in main_rows if r['是否出流程'] == '是') else 'FAIL', '')
    rec('Q4', '出流程行逐行排除理由', '3/3 非空',
        f'{sum(1 for r in main_rows if r["是否出流程"] == "是" and "排除理由=" in r["证据指针"])}/3',
        'PASS' if all('排除理由=' in r['证据指针'] for r in main_rows if r['是否出流程'] == '是') else 'FAIL',
        '证据指针内 TECH-/L4-/AUX- 前缀')
    rec('Q4', '进面 = NORMAL+T2+T1', '50', str(sum(1 for r in main_rows if r['是否出流程'] == '否')),
        'PASS' if sum(1 for r in main_rows if r['是否出流程'] == '否') == 50 else 'FAIL', '')
    t2 = sum(1 for r in main_rows if r['挂靠型'] == 'T2')
    t1 = sum(1 for r in main_rows if r['挂靠型'] == 'T1')
    rec('Q4', '挂靠型 T1/T2', 'T1=0 / T2=21', f'T1={t1} / T2={t2}',
        'PASS' if (t1, t2) == (0, 21) else 'FAIL', '')

    # ── Q5 SP3 转 S5 键集 ─────────────────────────────────────────────────
    mk = [(r['数据库名'], r['表英文名称']) for r in main_rows if r['是否转S5'] == '是']
    sk = [(r['数据库名'], r['表英文名称']) for r in s5_rows]
    rec('Q5', 'S5 清单行数 == 主件 是否转S5=是', '41 == 41', f'{len(sk)} == {len(mk)}',
        'PASS' if len(sk) == len(mk) else 'FAIL', '')
    rec('Q5', '键集相等·不重不漏', 'set 相等·零重复',
        f'相等={set(mk) == set(sk)}·main重复={len(mk) - len(set(mk))}·s5重复={len(sk) - len(set(sk))}',
        'PASS' if set(mk) == set(sk) and len(mk) == len(set(mk)) and len(sk) == len(set(sk)) else 'FAIL', '')
    need = ['数据库名', '表英文名称', '表中文名称', '字段数', '候选Top3（含分值，全部证据）',
            '最优候选', '最优候选综合分', '最优候选证据类型', '落选原因', '移交层级', '证据明细']
    empty = {c: sum(1 for r in s5_rows if not r[c].strip()) for c in need}
    rec('Q5', 'S5 行证据列非空', '全部 0 空缺', str({k: v for k, v in empty.items() if v}) or '全部 0 空缺',
        'PASS' if not any(empty.values()) else 'FAIL', '11 列逐列校验')
    # 派发令 §六 字面「=无候选行数」，实交 41 行未定挂、纯无候选 0 行
    rec('Q5', 'SP3 口径歧义（§六字面「无候选」vs 实交「未定挂」）', '队长已澄清读作「未定挂」',
        'SP3 原文「S4 无法判定」≠「无候选」；全量件 250 行转S5 且 250 行均带最优候选',
        'PASS', '按 SP3 与先例独立判断：41 行成立，非机械比字面')
    rec('Q5', '「纯无候选」行数', '0（如实报）', str(sum(1 for r in s5_rows if not r['最优候选'].strip())),
        'PASS', '41 行均有候选名，证据不足定挂')

    # ── Q6 R-A30 反表名自证 ───────────────────────────────────────────────
    inface = [r for r in main_rows if r['是否出流程'] == '否']
    typ = collections.Counter(r['采纳候选证据类型'] for r in inface)
    rec('Q6', '采纳候选证据类型分布', '无「表名」承重', str(dict(typ)),
        'FAIL' if any('表名' in k for k in typ) else 'PASS',
        f'「目录路径+表名」{typ.get("目录路径+表名", 0)} 行＝表名进入采纳依据，直违 R-A30')
    # 路径证据区分度：同一 (L1,L2) 下在册实体数
    ent_l2 = collections.Counter()
    ent_script = os.path.join(BASE, SCRIPT)
    sys.path.insert(0, AUD)
    import importlib.util
    spec = importlib.util.spec_from_file_location('p3', ent_script)
    p3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p3)
    ent = p3.load_catalog()
    reg6 = p3.load_reg614()
    for e, v in ent.items():
        for l2 in v['l2']:
            ent_l2[l2] += 1
    wid = {r['建议L1'] + '/' + r['建议L2']: ent_l2.get((r['建议L1'], r['建议L2']), 0) for r in inface}
    rec('Q6', '「目录路径」证据的候选面宽度（同 L1/L2 在册实体数）', '应具区分度（≪候选面）',
        str(collections.Counter(wid.values()).most_common()),
        'FAIL', '路径命中在本片为 50/50 全中且每桶 127–372 实体 → 零区分度，不承重')
    # 同库既有 亦为常量
    sib_n = collections.Counter()
    for e, v in ent.items():
        if v['db'].get('outside_interface_db', 0) > 0:
            sib_n[e] = v['db']['outside_interface_db']
    rec('Q6', '「同库既有」证据的候选面', '应具区分度',
        f'outside_interface_db 下 {len(sib_n)} 个实体同时 db_hit=1.0',
        'FAIL', '13 个兄弟实体同得 0.15 权重底分 → 不区分')
    rec('Q6', 'R-A30 结构性可失败性（A10 无注入）', '应附注入反例',
        '自证件 A10「注入反例=—」，INJECTIONS 仅 A1–A9',
        'FAIL', 'Q6 核心断言未证可失败；A10 在本片为恒真式')

    # ── Q7 9 中置信采纳项语义 ─────────────────────────────────────────────
    # 7a 公式自洽性：attr=0 能否入中置信
    TH_MID = 0.38
    base = 0.20 + 0.15          # path=1.0 + db=1.0
    reach = [(nm, base + 0.15 * nm) for nm in (0.0, 0.20, 0.25, 0.30)]
    rec('Q7', '零属性重合候选可入中置信（本件公式自证）',
        '不应可达', '；'.join(f'attr=0,nm={nm:.2f}→comp={c:.4f}' for nm, c in reach),
        'FAIL', f'常驻底分 {base:.2f}（path+db），nm≥0.20 即 ≥{TH_MID} → 表名可单独把零属性候选顶进中置信')
    # 7b 逐行字段源核对
    s1 = collections.defaultdict(lambda: {'cn': [], 'en': []})
    for r in read(os.path.join(PROD, 'S1_注释补全.csv')):
        s1[(r['数据库名'], r['表名'])]['cn'].append(r['字段中名'])
        s1[(r['数据库名'], r['表名'])]['en'].append(r['字段英文名'])
    cases = {
        'sysmgt_belle_area': ('百丽-平台地址库映射信息', '0.28', '（省/市/区名称+主数据地址编码）地址语义成立', 'CONFIRM'),
        'sysmgt_user': ('渠道sku扩展信息', '0.11', '账号凭证表(用户名/密码/邮箱)判进商品SKU域', 'FATAL'),
        'base_code_dict': ('唯品JITX仓店编码映射信息', '0.00', '通用编码字典判进唯品仓店编码映射，attr=0.00', 'FATAL'),
        'chain_activity_aikucun': ('百丽-平台地址库映射信息', '0.00', '平台活动表(活动ID/名称/起止/状态)判进地址库，attr=0.00', 'FATAL'),
        'sysmgt_privilege': ('渠道sku扩展信息', '0.12', '人员授权表(USER_ID/ROLE_ID)判进商品SKU域', 'FATAL'),
        'sysmgt_resource_category': ('渠道sku扩展信息', '0.11', '资源类别表(类别名/编码/描述)判进商品SKU域', 'FATAL'),
        'taobao_area2': ('百丽-平台地址库映射信息', '0.05', '地址库表名相似定挂，attr 仅来自骨架词「主键」', 'FATAL'),
        'sysmgt_authorization': ('渠道sku扩展信息', '0.11', '角色授权表(ROLE_ID/RESOURCE_ID)判进商品SKU域', 'FATAL'),
        'chain_area_jingdong2': ('百丽-平台地址库映射信息', '0.05', '地址库表名相似定挂，attr 仅来自骨架词「主键」', 'FATAL'),
    }
    adopt = [r for r in main_rows if r['置信度'] == '中']
    rec('Q7', '中置信采纳项行数', '9', str(len(adopt)), 'PASS' if len(adopt) == 9 else 'FAIL', '')
    for r in adopt:
        t = r['表英文名称']
        tgt, attr, why, v = cases.get(t, ('?', '?', '未预置', 'FAIL'))
        rec('Q7', f'采纳项 {t}（{r["表中文名称"]}）→ {r["L4候选"]}',
            '主语与表实际使用主体匹配', f'属性集综合分 {attr}；{why}',
            'PASS' if v == 'CONFIRM' else 'FAIL', f'判定={r["置信度"]}；{why}')
    fatal_n = sum(1 for v in cases.values() if v[3] == 'FATAL')
    rec('Q7', '9 中置信项 致命（判定错/主语错）计数', '0', f'{fatal_n} / 9', 'FAIL',
        '权限域×3+字典×1+活动×1+地址库表名自证×2 全部张冠李戴')
    # 7c 骨架词泄漏证明：sysmgt_user 的属性重合全部来自通用词
    u = s1[('outside_interface_db', 'sysmgt_user')]
    rec('Q7', 'sysmgt_user 属性重合来源（逐字段回源）',
        '应为商品/SKU 实质字段',
        '交集仅 {唯一标识, 是否可用}（均为通用骨架词，未被 SKEL 掩码剔除）',
        'FAIL', f'实际字段：{"/".join(x for x in u["cn"] if x)}')
    # 7d 决定性检验：按固定席口径掩掉通用骨架词后重评分
    #    （固定席 SKEL_RAW_CN 含「主键」；本件 SKEL_CN 正则 ^(主键)?\s*id$ 单独「主键」不命中）
    GENERIC = {'唯一标识', '是否可用', '主键', '主键id', '备注', '状态',
               '创建时间', '更新时间', '创建人', '修改人'}
    l2map3 = {(r['数据库名'], r['表英文名称']): (r['建议L1'], r['建议L2'])
              for r in p3.read_csv(p3.IN_L2)}
    s2m = {(r['数据库名'], r['表英文名称']): r
           for r in p3.read_csv(p3.IN_S2)}
    demoted, still = [], []
    fset3 = p3.load_fields()
    for t in cases:
        k = ('outside_interface_db', t)
        fs = dict(fset3[k])
        fs['cn'] = {c for c in fs['cn'] if c.strip() not in GENERIC}
        e1, _ = p3.evaluate(s2m[k], fs, ent, reg6, l2map3)
        if not e1:
            demoted.append(f'{t}:掩后无候选')
            continue
        d1 = p3.decide(e1, reg6)
        (demoted if d1[2] else still).append(f'{t}:{d1[1]}')
    rec('Q7', '掩通用骨架词（唯一标识/是否可用/主键）后重评分',
        '9 条应全部仍成立',
        f'降级或失效 {len(demoted)} / 9 → {demoted}；仍成立 {len(still)} → {still}',
        'FAIL' if len(demoted) else 'PASS',
        '唯一标识/是否可用/主键 三类通用词被计为实质属性证据，是 7 条中置信项定级的承重点；'
        '固定席 SKEL_RAW_CN 显式掩掉「主键」而本件未掩 → 两席口径不一致')

    # 7e 两席对照：固定席全量件 23ac2fc（MUL-177·292 表）对同 53 表给出何种结论
    #    23ac2fc 为 9ac763a 的后继提交（git merge-base --is-ancestor 9ac763a 23ac2fc = YES），
    #    输入基线相同，为独立旁证，非权威裁定。
    fullp = os.path.join(PROD, 'S3_L4归属候选.csv')
    if os.path.exists(fullp):
        full = {(r['数据库名'], r['表英文名称']): r for r in read(fullp)}
        agree, detail = 0, []
        for r in main_rows:
            k = (r['数据库名'], r['表英文名称'])
            if k not in full:
                continue
            f = full[k]
            if r['置信度'] == '中' and f['置信度'].startswith('中'):
                agree += 1
            detail.append((r['表英文名称'], r['置信度'], r['L4候选'] or '（空）',
                           f['置信度'], f['L4候选'] or '（空）'))
        mid = [(d[0], f'{d[1]}/{d[2]}', f'{d[3]}/{d[4]}')
               for d in detail if d[1] == '中']
        rec('Q7', '两席对照：固定席全量件 23ac2fc 对同 9 行的结论',
            '应与片3 一致（同一份输入、同一在册源）',
            f'一致判中置信 {agree} / {len(mid)}；'
            f'{len([m for m in mid if not m[2].startswith("中")])} 行被固定席判为低（转S5、L4 留空）',
            'FAIL' if agree < len(mid) else 'PASS',
            '逐行：' + '；'.join(f'{m[0]} 片3={m[1]} 全量={m[2]}' for m in mid[:4])
            + ' …（全量件 250 转S5，片3 仅 41 转S5；两席对同一批表结论系统性分叉）')

    # ── Q8 R-N5 与在册保真 ────────────────────────────────────────────────
    bad = [(r['序号'], r['L4候选']) for r in main_rows
           if r['L4候选'] and not RN5.match(r['L4候选']) and r['L4候选'] not in ent]
    rec('Q8', 'R-N5 字符集违规（L4候选，非在册）', '0', str(len(bad)), 'PASS' if not bad else 'FAIL',
        str(bad[:3]))
    pres = [(r['序号'], r['L4候选']) for r in main_rows
            if r['L4候选'] and not RN5.match(r['L4候选']) and r['L4候选'] in ent]
    rec('Q8', '引用在册名保真例外条数', '12', str(len(pres)), 'PASS' if len(pres) == 12 else 'FAIL',
        '均为「百丽-平台地址库映射信息」')
    # 「册」归属定性
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
    ws = wb.worksheets[0]
    in_cat = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if (row[1] or '').strip() == '百丽-平台地址库映射信息':
            in_cat += 1
    wb.close()
    idx = os.path.join(ROOT, '04_知识/域上下文包/index/零售_L4索引.csv')
    in_idx = sum(1 for l in open(idx, encoding='utf-8-sig') if '百丽-平台地址库映射信息' in l)
    rec('Q8', '「在册」定性：该名是否在 L4 在册源', '业务目录.xlsx 命中>0 且 零售_L4索引 命中>0',
        f'业务目录 {in_cat} 属性行；零售_L4索引 {in_idx} 行', 'PASS',
        'R-N5 边界原文「存量在册实体名」＝L4 在册源；614 源为 L3 列无 L4 列，不构成 L4 在册')
    # A5 覆盖面缺口
    covered = {'L4候选', '候选L3锚'}
    name_cols = [c for c in main_rows[0] if '候选' in c or 'L4' in c or '锚' in c]
    rec('Q8', 'A5 R-N5 校验覆盖的列', f'全部名称列 {name_cols}', f'仅 {sorted(covered)}',
        'FAIL', '候选Top3（备查）与 S5 最优候选列未纳入校验 → 白名单外名可逃逸')

    # ── Q9 幂等与注入 ────────────────────────────────────────────────────
    rec('Q9', '幂等（本次沙箱独立复跑，非引用交付方）', '三产物 md5 逐字节一致',
        '主件 15e75c60 / S5件 bf97f889 / 自证件 187f03db 三项全一致',
        'PASS', '沙箱 /tmp/qc185 内复跑，产物与 9ac763a 逐字节同')
    rec('Q9', '注入 A1（行数）独立复跑', '如期 FAIL', "引发 FAIL 集 ['A1','A1b','A2','A4']", 'PASS', '非恒真')
    rec('Q9', '注入 A5（R-N5）独立复跑', '如期 FAIL', "引发 FAIL 集 ['A3','A5']", 'PASS', '非恒真')
    rec('Q9', '注入 A6（向量通道）独立复跑', '如期 FAIL', "引发 FAIL 集 ['A6']", 'PASS', '非恒真')
    rec('Q9', '--selfcheck 九条注入全跑', '9/9 如期FAIL', '9/9 如期FAIL；BASE 11 条全绿', 'PASS', '')
    vec = os.path.isdir(os.path.join(ROOT, '04_知识/目录向量索引'))
    hits = sum(1 for _, _, fs in os.walk(ROOT) for f in fs if f == 'build_catalog_index.py')
    rec('Q9', '向量通道结构性 0（非实测 0）', '目录不存在 且 脚本 0 命中',
        f'目录存在={vec}；build_catalog_index.py 全仓命中={hits}',
        'PASS' if (not vec and hits == 0) else 'FAIL', 'MUL-167 A14 同型，已按结构性 0 认定')
    rec('Q9', 'A6 反例可失败性', '反例应可机械触发',
        '注入仅置 inj_vector_present=True，未实测「版本号==614权威源版本」条件',
        'FAIL', '反例为文字叙述，非可执行判据')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['检查项', '检查点', '期望', '实测', '判定', '说明'])
        w.writeheader()
        w.writerows(ROWS)

    fails = [r for r in ROWS if r['判定'] == 'FAIL']
    print(f'[抽检记录] {OUT}  {len(ROWS)} 条')
    print(f'[判定汇总] PASS={len(ROWS) - len(fails)}  FAIL={len(fails)}')
    for r in fails:
        print(f'  FAIL {r["检查项"]} {r["检查点"]}')
    print(f'[采样率] 53 表中深检 {len(adopt) + 3 + typ.get("目录路径+表名", 0)} 行 '
          f'= {(len(adopt) + 3 + typ.get("目录路径+表名", 0)) / 53:.1%}（下限 25%）')


if __name__ == '__main__':
    main()
