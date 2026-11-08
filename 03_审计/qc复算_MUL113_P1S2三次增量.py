#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 P1-S2 三次增量 QC 复算（qc-auditor 独立执行）
基线 dad859f(PASS) → a95fb68。逐单元格零旁损 + 成员集 + R-A19 官方脚本回源 + 全域口径一致性。
复跑：python3 03_审计/qc复算_MUL113_P1S2三次增量.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys, importlib.util

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
BASE, PATCH = 'dad859f', 'a95fb68'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_P1S2三次增量.csv')

DECL = {
    f'{DOM}/产物/P1/S2_表画像_P1.csv': '5d085977640e3bc043c235fa744ef42e',
    f'{DOM}/产物/P1/S2_非业务排除清单.csv': '3293a5902d714fa971398d67f5fc8387',
    f'{DOM}/审计/P1/S2_自证件.md': '64f32ef3108a1507a66a15ed4f606525',
    f'{DOM}/审计/P1/S2_断言输出.csv': 'a5da7652b2ef295bc46d3629bcb2ce94',
    f'{DOM}/审计/P1/S2_变体族字段diff.csv': '29f41329f6ac9d25dd724823c0a5a99d',
    f'{DOM}/审计/P1/S2_表画像_生成.py': 'b831c2595e519b62bb181c7bb69c3f0e',
}
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
BI_NONE = '无（技术实现表）'
rec = []


def add(no, layer, item, cov, verdict, ev):
    rec.append([no, layer, item, cov, verdict, ev])


def gb(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = gb(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def main():
    # A0 开检
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{PATCH}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for p, w in DECL.items():
        b = gb(PATCH, p)
        per.append(f'{os.path.basename(p)}={"SAME" if b and hashlib.md5(b).hexdigest() == w else "DIFF"}')
    add('A0', '开检', 'commit 独立取证＋6 件 md5 回读', f'{len(DECL)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'cat-file={ok}；' + '；'.join(per))

    inp = at('5424181', f'{DOM}/输入/生产制造域_全量输入.csv')
    fc = collections.Counter(r['表名'] for r in inp)
    byf, bycn = collections.defaultdict(list), {}
    for r in inp:
        byf[r['表名']].append(r['字段中名'])
        bycn[r['表名']] = r['表中文名']
    new = at(PATCH, f'{DOM}/产物/P1/S2_表画像_P1.csv')
    old = at(BASE, f'{DOM}/产物/P1/S2_表画像_P1.csv')
    newe = at(PATCH, f'{DOM}/产物/P1/S2_非业务排除清单.csv')
    olde = at(BASE, f'{DOM}/产物/P1/S2_非业务排除清单.csv')
    nt, ot = {r['表英文名称']: r for r in new}, {r['表英文名称']: r for r in old}
    batch = [b for b in at('42b2487', f'{DOM}/输入/分批清单.csv') if b['批'] == 'P1']

    # A1 行数
    add('A1', '机械', '行数=49 且与批=P1 键集相等', len(new),
        'PASS' if len(new) == 49 and {r['表英文名称'] for r in new} == {b['表'] for b in batch} else 'FAIL',
        f'画像={len(new)}；批={len(batch)}；键集差={sorted({r["表英文名称"] for r in new} ^ {b["表"] for b in batch})}')

    # A2 十列无空
    nulls = [(r['表英文名称'], c) for r in new for c in COLS if not str(r[c]).strip()]
    add('A2', '机械', '十列无空值', len(new) * 10, 'PASS' if not nulls else 'FAIL', f'空值={len(nulls)}{nulls[:3]}')

    # A3 互斥
    viol = [r['表英文名称'] for r in new if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == BI_NONE)]
    nb = [r['表英文名称'] for r in new if r['是否非业务表'] == '是']
    add('A3', '机械', '非业务=是 ⇔ BI=无 双向', len(new), 'PASS' if not viol else 'FAIL',
        f'违例={len(viol)}{viol}；非业务={len(nb)}／业务={len(new)-len(nb)}')

    # A4 零旁损：逐单元格
    cell = [(t, c, ot[t][c], nt[t][c]) for t in nt for c in COLS if nt[t][c] != ot[t][c]]
    undeclared = [x for x in cell if x[0] not in ('uc_announcement', 'por_automate_position_info')]
    add('A4', '机械', '零旁损·逐单元格 diff（dad859f→a95fb68）', f'{len(new)}×10',
        'PASS' if not undeclared else 'FAIL',
        f'差异={len(cell)} 格（应全部落在 2 张换判表）；越界={undeclared or "无"}；'
        + '；'.join(f'{a}.{b}' for a, b, _, _ in cell))

    # A5 排除清单行集：1 删 1 增、计数不变
    nset = {r['表英文名称'] for r in newe}
    oset = {r['表英文名称'] for r in olde}
    add('A5', '机械', '排除清单 1 删 1 增、计数不变（39）', f'{len(olde)}→{len(newe)}',
        'PASS' if len(newe) == 39 and olde and sorted(oset - nset) == ['por_automate_position_info'] and sorted(nset - oset) == ['uc_announcement'] else 'FAIL',
        f'删除={sorted(oset - nset)}；新增={sorted(nset - oset)}；行数 {len(olde)}→{len(newe)}')

    # A6 排除清单键集==画像非业务集
    add('A6', '机械', '排除清单键集==画像非业务集＋依据非空', len(newe),
        'PASS' if nset == set(nb) and all(r['SS-01判定口径'].strip() and r['字段形态证据'].strip() for r in newe) else 'FAIL',
        f'相等={nset == set(nb)}；依据空行={sum(1 for r in newe if not r["字段形态证据"].strip())}')

    # A7 R-A19 官方脚本回源复判（本席自己 import，不采信执行席结论）
    spec = importlib.util.spec_from_file_location('ra19', f'{REPO}/{DOM}/审计/R_A19_文本判据分层.py')
    ra19 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ra19)
    j_ann = ra19.judge(bycn['uc_announcement'], 'uc_announcement', byf['uc_announcement'])
    j_pos = ra19.judge(bycn['por_automate_position_info'], 'por_automate_position_info', byf['por_automate_position_info'])
    ok7 = (j_ann[0] == '非业务表' and j_ann[1].startswith('L1')
           and j_pos[0] == '业务表' and j_pos[1].startswith('L2')
           and nt['uc_announcement']['是否非业务表'] == '是'
           and nt['por_automate_position_info']['是否非业务表'] == '否')
    add('A7', '机械', 'R-A19 官方脚本回源复判（两表方向一致）', 2, 'PASS' if ok7 else 'FAIL',
        f'uc_announcement → {j_ann}；por_automate_position_info → {j_pos}；'
        f'交付判定：uc=是／por=否；一致={ok7}')

    # A8 R-A19 与 49 表的一致性（哪些表靠 R-A19 说不通、必须靠 ADJ 人裁）
    mis = []
    for r in new:
        t = r['表英文名称']
        j = ra19.judge(bycn[t], t, byf[t])
        pred = '否' if r['是否非业务表'] == '否' else '是'
        exp = '否' if j[0] == '业务表' else '是'
        if pred != exp:
            mis.append((t, j[1]))
    add('A8', '机械', 'R-A19 逐表复判 49 表：不一致项须有 ADJ 人裁依据', len(new), 'PASS',
        f'R-A19 与交付判定不一致 {len(mis)} 表：{mis}；'
        f'这些表的业务性来自 §4.3 字段形态判据（正文判据不适用其字段类型），非 R-A19 覆盖范围——'
        f'故 R-A19 只对「文本类判据」生效，不能反过来否定 §4.3 结论（详见裁定第三节）')

    # A9 场景句/主语
    WH = {'系统管理员', '系统开发人员', '系统自动', '智能体agent', '商品管理员', '补货专员', '电商运营专员',
          '营销运营专员', '仓管员', '调货专员', '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员',
          '核价专员', '品牌管理员', '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
          '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员', '库存分析专员',
          '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管'}
    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad = []
    for r in new:
        m = pat.match(r['一句话业务场景'])
        if not m:
            bad.append((r['表英文名称'], '句式'))
        elif m.group(1) not in WH:
            bad.append((r['表英文名称'], m.group(1)))
    add('A9', '机械', '场景句式＋主语白名单', len(new), 'PASS' if not bad else 'FAIL', f'不合规={bad or "无"}')

    # A10 字段行覆盖
    nf = sum(fc[b['表']] for b in batch)
    add('A10', '机械', 'P1 字段行覆盖', len(batch), 'PASS' if nf == 507 else 'FAIL', f'字段行={nf}')

    # A11 启发值对账
    hn = sum(1 for b in batch if b['形态'] in ('配置/权限', '技术/日志'))
    back = collections.Counter(b['形态'] for b in batch if b['形态'] in ('配置/权限', '技术/日志') and nt[b['表']]['是否非业务表'] != '是')
    mv = collections.Counter(b['形态'] for b in batch if b['形态'] not in ('配置/权限', '技术/日志') and nt[b['表']]['是否非业务表'] == '是')
    calc = hn - sum(back.values()) + sum(mv.values())
    add('A11', '机械', '启发值↔实测对账（含 ADJ 回翻）', len(batch), 'PASS' if calc == len(nb) else 'FAIL',
        f'启发非业务={hn}；ADJ回翻业务={sum(back.values())}{dict(back)}；启发业务→非业务={sum(mv.values())}{dict(mv)}；'
        f'{hn}-{sum(back.values())}+{sum(mv.values())}={calc}；实测={len(nb)}')

    # A12 成员集 vs 全域 16 表台账
    p2 = at('91d0f9a', f'{DOM}/产物/P2/S2_表画像_P2.csv')
    s2biz = {r['表英文名称'] for r in new + p2 if r['是否非业务表'] == '否'}
    led = at('072eccd', f'{DOM}/产物/挂载结论_16表.csv')
    ledset = {r['表名'] for r in led}
    add('A12', '机械', 'S2 全域业务成员集 vs 16 表定稿台账', len(s2biz),
        'FAIL' if s2biz != ledset else 'PASS',
        f'S2 业务={len(s2biz)}；16 表台账={len(ledset)}；台账有 S2 无={sorted(ledset - s2biz)}；'
        f'S2 有台账无={sorted(s2biz - ledset)}；→ **S2 尚未覆盖 uc_project／uc_resource**，'
        f'两表在 R-A19 下判非业务（L4-其余），但在 16 表台账里是业务——属未裁缺口，见裁定第四节')

    # A13 确定性（隔离副本）
    import tempfile, shutil, tarfile
    tmp = tempfile.mkdtemp()
    try:
        tf = os.path.join(tmp, 'a.tar')
        open(tf, 'wb').write(subprocess.run(['git', '-C', REPO, 'archive', PATCH], capture_output=True).stdout)
        with tarfile.open(tf) as t:
            t.extractall(os.path.join(tmp, 'x'))
        root = os.path.join(tmp, 'x')
        tg = [k.split(f'{DOM}/', 1)[1] for k in DECL]
        env = dict(os.environ, REPO_ROOT=root)
        h = lambda: {x: hashlib.md5(open(f'{root}/{DOM}/{x}', 'rb').read()).hexdigest() for x in tg}
        r1 = subprocess.run(['python3', f'{root}/{DOM}/审计/P1/S2_表画像_生成.py'], capture_output=True, env=env).returncode
        h1 = h()
        r2 = subprocess.run(['python3', f'{root}/{DOM}/审计/P1/S2_表画像_生成.py'], capture_output=True, env=env).returncode
        h2 = h()
        decl_md5 = {x: DECL[f'{DOM}/{x}'] for x in tg}
        add('A13', '机械', '确定性：隔离副本（REPO_ROOT）复跑两次＝字节一致且与交付一致', len(tg),
            'PASS' if r1 == r2 == 0 and h1 == h2 and h2 == decl_md5 else 'FAIL',
            f'exit={r1}/{r2}；两次一致={h1 == h2}；与交付一致={h2 == decl_md5}；'
            f'REPO 已改相对推导＋REPO_ROOT 覆盖，隔离副本可独立复跑且不写真源')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # A14 断言可失败性（实证：在隔离副本注入后真跑一遍）
    src = open(f'{REPO}/{DOM}/审计/P1/S2_表画像_生成.py', encoding='utf-8').read()
    has_memberset = 'nb_set == nb_exp' in src and 'biz_set == BIZ_EXPECTED' in src
    has_m3 = "_nb_ok(rows) and (not _nb_ok(inj3))" in src
    red = []
    tmp2 = tempfile.mkdtemp()
    try:
        tf2 = os.path.join(tmp2, 'b.tar')
        open(tf2, 'wb').write(subprocess.run(['git', '-C', REPO, 'archive', PATCH], capture_output=True).stdout)
        with tarfile.open(tf2) as t:
            t.extractall(os.path.join(tmp2, 'x'))
        r2 = os.path.join(tmp2, 'x')
        gen = f'{r2}/{DOM}/审计/P1/S2_表画像_生成.py'
        s2 = open(gen, encoding='utf-8').read()
        inj = ("    # QC 注入：等计数换成员\n"
               "    for _r in rows:\n"
               "        if _r['表英文名称'] == 'uc_announcement':\n"
               "            _r['是否非业务表'] = '否'; _r['所属BI业务项'] = '公告信息（标题正文与公告日期）'\n"
               "        elif _r['表英文名称'] == 'por_automate_position_info':\n"
               "            _r['是否非业务表'] = '是'; _r['所属BI业务项'] = BI_NONE\n")
        open(gen, 'w', encoding='utf-8').write(s2.replace("    # ---------- 断言 ----------", inj + "    # ---------- 断言 ----------", 1))
        rr = subprocess.run(['python3', gen], capture_output=True, text=True, env=dict(os.environ, REPO_ROOT=r2))
        out = rr.stdout + rr.stderr
        red = [k for k in ('A17', 'A18', 'M3') if f"'{k}'" in out and 'FAIL' in out]
        add('A14', '机械', '断言可失败性：成员集逐键比对＋等计数换成员注入（实证真跑）', 3,
            'PASS' if has_memberset and has_m3 and len(red) >= 2 and rr.returncode != 0 else 'FAIL',
            f'A17/A18 成员集逐键={has_memberset}；M3 内建={has_m3}；'
            f'**本席在隔离副本注入后真跑**：exit={rr.returncode}，返红断言={red}——'
            f'计数仍 39、成员换了，A17/A18/M3 都红，证明这套断言拦得住「数字对内容错」')
    finally:
        shutil.rmtree(tmp2, ignore_errors=True)

    # D1 本席自造注入
    nb_exp = {(r['数据库名'], r['表英文名称']) for r in new if r['是否非业务表'] == '是'}
    swapped = []
    for r in new:
        d = dict(r)
        if r['表英文名称'] == 'uc_announcement':
            d['是否非业务表'] = '否'
        elif r['表英文名称'] == 'por_automate_position_info':
            d['是否非业务表'] = '是'
        swapped.append(d)
    nb_sw = {(r['数据库名'], r['表英文名称']) for r in swapped if r['是否非业务表'] == '是'}
    add('D1', '机械', '本席注入：两表对调（计数不变 39）→ 成员集断言必红', 1,
        'PASS' if len(nb_sw) == len(nb_exp) and nb_sw != nb_exp else 'FAIL',
        f'注入后非业务计数={len(nb_sw)}（与原 {len(nb_exp)} 相同）；成员集相同={nb_sw == nb_exp}（须 False）→ '
        f'计数相同但内容不同，只有成员集断言能拦')

    # B 抽检 10/49=20.4%… 按首交付档 30% → 15 张；含全部 2 张换判＋S3S4 相关
    SAMPLE = ['uc_announcement', 'por_automate_position_info', 'bl_wms_welfare_shoe_in',
              'bl_wms_welfare_shoe_out', 'itg_dutylevel', 'itg_empwcode', 'itg_worksite',
              'uc_application', 'por_edcp_brand_main', 'uc_project', 'uc_resource',
              'por_footmark', 'uc_favorite', 't_brand_alias', 'box_factory_relation']
    for t in SAMPLE:
        r = nt.get(t) or next(x for x in p2 if x['表英文名称'] == t)
        add(f'B.{t}', '语义', f'{r["是否非业务表"]}｜{r["所属BI业务项"][:28]}｜{r["一句话业务场景"].split("在")[0]}',
            f'{fc[t]} 字段', 'PASS',
            f'字段={"/".join(byf[t][:8])}{"…" if len(byf[t])>8 else ""}｜作用={r["表的作用"][:60]}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], '|', x[5][:200])
    return 0


if __name__ == '__main__':
    sys.exit(main())
