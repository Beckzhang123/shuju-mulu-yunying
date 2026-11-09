# -*- coding: utf-8 -*-
"""
MUL-173 / MUL-170 E11 并回·增量独立复算（qc-auditor 自撰，不复用执行者判据）

判据全部从 git 对象取数（不读脏工作树），覆盖 Q1–Q4/Q6 与三项报备。
用法：python3 03_审计/qc复算_MUL-170_a444c6c.py    # exit 0 = 全 PASS
"""
import csv, io, os, re, subprocess, sys, collections, hashlib

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.3批_跨域挂载/'
MERGED = B + '产物/S2_表画像_全量292.csv'
MAP = B + '审计/S2_合流_终裁映射.csv'
SELF = B + '审计/S2_合流_自证件.csv'
NOTE = B + '审计/S2_合流_审计说明.md'
S1, S2, S3 = (B + '产物/S2_表画像_片%d.csv' % i for i in (1, 2, 3))

OLD, NEW = 'dfd0275', 'a444c6c'
SLICE_BASE = {'1': '4bbe80d', '2': 'c03d582', '3': 'c155766'}
INPUT_BASE = '0dcfcaa'

JUDGED = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
          '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
          '处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由',
          '分类器R-A21', '所属系统置信度', '所属系统证据', '字段数', '终裁处置',
          '备注']  # 20 列：除 仲裁依据 外的全部列

KEYS11 = ['db_uc_new.bas_photo_maintence', 'db_uc_scm.uc_user_online',
          'db_uc_scm.bl_wms_welfare_shoe_out', 'db_uc_scm.itg_dutylevel',
          'portal.por_edcp_brand_main', 'portal_02.por_edcp_brand_main',
          'portal.por_privilege_info_bk20230717', 'portal_02.por_privilege_info_bk20230717',
          'portal.por_privilege_info_20221101', 'portal.por_privilege_info_bk20240508',
          'portal.por_user_index_privilege_20221201']

MD5_MAP = '3ce1ddb85df99515dc2b8605dcd4d32f'
MD5_SELF = '964028ceb32612db27cd95ef134de37a'
MD5_MERGED = 'ac0f35988fd57890bbe7452f7448e633'
DIST = {'NORMAL': 121, 'T2': 143, 'EXCLUDE': 26, 'T1': 2}

R = []


def rec(q, name, ok, detail):
    R.append((q, name, 'PASS' if ok else 'FAIL', detail))
    print('[%s] %-4s %s\n        %s' % ('PASS' if ok else 'FAIL', q, name, detail))
    return ok


def git(*a, **kw):
    p = subprocess.run(['git'] + list(a), cwd=REPO, capture_output=True, **kw)
    return p


def blob(rev, path):
    p = git('show', '%s:%s' % (rev, path))
    if p.returncode != 0:
        raise SystemExit('git show 失败 %s:%s %s' % (rev, path, p.stderr[:300]))
    return p.stdout


def rows_of(rev, path):
    txt = blob(rev, path).decode('utf-8-sig')
    rd = csv.DictReader(io.StringIO(txt))
    rs = list(rd)
    return rs, list(rd.fieldnames)


def md5b(b):
    return hashlib.md5(b).hexdigest()


def main():
    ok_all = True

    # ---------- A0 开检断言 ----------
    ok_all &= rec('A0', '交付 commit 本容器可取且为 HEAD 祖先',
                  git('cat-file', '-e', NEW + '^{commit}').returncode == 0
                  and git('merge-base', '--is-ancestor', NEW, 'HEAD').returncode == 0,
                  '%s 可取；merge-base --is-ancestor %s HEAD rc=0' % (NEW, NEW))
    par = git('rev-list', '--parents', '-n1', NEW).stdout.decode().split()
    ok_all &= rec('A0', '实测直接父提交', len(par) == 2 and par[1].startswith('deed311'),
                  'a444c6c 直接父 = %s（交付评论写 f84f84b，实测为祖先而非父；按派发单不作 FAIL）' % par[1][:12])

    # ---------- Q1 白名单 ----------
    ns = git('-c', 'core.quotepath=false', 'show', '--name-status', '--format=', NEW
             ).stdout.decode().strip().splitlines()
    files = [l.split('\t', 1) for l in ns if l.strip()]
    allowed = {MERGED, NOTE}
    got = {(f[1], f[0]) for f in files}
    ok_all &= rec('Q1', '白名单恰 2 件（合流件 M ＋ 审计说明 M）',
                  len(files) == 2 and len(got) == 2
                  and all(p in allowed and st == 'M' for p, st in got),
                  'git show --name-status a444c6c → %s' % sorted((st, os.path.basename(p)) for p, st in got))
    ok_all &= rec('Q1', '映射件/自证件字节未变故不入 commit＝正确行为',
                  MAP not in {p for p, _ in got} and SELF not in {p for p, _ in got}
                  and md5b(blob(OLD, MAP)) == md5b(blob(NEW, MAP))
                  and md5b(blob(OLD, SELF)) == md5b(blob(NEW, SELF)),
                  '两件均不在 commit 内，且 dfd0275 与 a444c6c 版本字节相同')

    # ---------- Q2 delta 逐格 ----------
    ro, ho = rows_of(OLD, MERGED)
    rn, hn = rows_of(NEW, MERGED)
    ok_all &= rec('Q2', '行数 292 / 列数 21 / 列序逐字相同', len(ro) == len(rn) == 292 and ho == hn and len(hn) == 21,
                  'dfd0275 %d 行 %d 列；a444c6c %d 行 %d 列；表头逐字相等=%s'
                  % (len(ro), len(ho), len(rn), len(hn), ho == hn))
    ok_all &= rec('Q2', '行序不变（逐行键序列相等）',
                  [(r['数据库名'], r['表英文名称']) for r in ro] == [(r['数据库名'], r['表英文名称']) for r in rn],
                  '292 行键序列逐位置相等')
    diffs = []
    for i, (a, b) in enumerate(zip(ro, rn)):
        for c in hn:
            if a[c] != b[c]:
                diffs.append((i, a['数据库名'] + '.' + a['表英文名称'], c, a[c], b[c]))
    ok_all &= rec('Q2', '变化格数恰 11 / 涉及行恰 11 / 列集合恰 {仲裁依据}',
                  len(diffs) == 11 and len({d[1] for d in diffs}) == 11 and {d[2] for d in diffs} == {'仲裁依据'},
                  '格=%d 行=%d 列=%s' % (len(diffs), len({d[1] for d in diffs}), sorted({d[2] for d in diffs})))
    judged_hits = [d for d in diffs if d[2] in JUDGED]
    ok_all &= rec('Q2', '20 判定列零格变动（含 备注）',
                  len(judged_hits) == 0,
                  '判定列面 %d 列；判定列命中变动 %d 格' % (len(JUDGED), len(judged_hits)))
    ok_all &= rec('Q2', '涉及 11 键与派发单清单逐字相符',
                  {d[1] for d in diffs} == set(KEYS11),
                  '缺失=%s 多余=%s' % (sorted(set(KEYS11) - {d[1] for d in diffs}),
                                       sorted({d[1] for d in diffs} - set(KEYS11))))

    # ---------- Q3 来源忠实性 ----------
    s2rows, _ = rows_of(SLICE_BASE['2'], S2)
    s2m = {(r['数据库名'], r['表英文名称']): r for r in s2rows}
    nm = {(r['数据库名'], r['表英文名称']): r for r in rn}
    q3 = []
    for k in KEYS11:
        db, t = k.split('.', 1)
        a = nm[(db, t)]['仲裁依据']
        b = s2m[(db, t)]['仲裁依据']
        q3.append((k, a == b, a, b))
    ok_all &= rec('Q3', '11 格新值逐字等于 c03d582 片2 同键值（== 比较）',
                  all(x[1] for x in q3),
                  '%d/11 相等；不等键=%s' % (sum(1 for x in q3 if x[1]), [x[0] for x in q3 if not x[1]]))

    # 语义落点（解释性证据，不替代 Q3）
    def txt(k):
        db, t = k.split('.', 1)
        return nm[(db, t)]['仲裁依据']

    adj31 = ['portal.por_privilege_info_bk20230717', 'portal_02.por_privilege_info_bk20230717',
             'portal.por_user_index_privilege_20221201', 'portal.por_privilege_info_20221101',
             'portal.por_privilege_info_bk20240508']
    ok_all &= rec('Q3', '语义落点·ADJ-31/R-A35 族 5 行已改为「已裁」且「提 QC 裁」残留 0',
                  all('〔ADJ-31/R-A35 已裁：字段全等维持 EXCLUDE，R-A34a 抬升撤销〕' in txt(k) for k in adj31)
                  and all('提 QC 裁' not in txt(k) for k in adj31),
                  '5/5 含已裁句；提 QC 裁 残留 %d' % sum('提 QC 裁' in txt(k) for k in adj31))
    n3 = ['db_uc_new.bas_photo_maintence', 'db_uc_scm.uc_user_online']
    ok_all &= rec('Q3', '语义落点·N3 两行含「本行不适用 R-A34b」',
                  all('本行不适用 R-A34b' in txt(k) for k in n3),
                  '2/2 命中')
    d1 = {'portal.por_edcp_brand_main': '财务品牌信息', 'portal_02.por_edcp_brand_main': '财务品牌信息',
          'db_uc_scm.bl_wms_welfare_shoe_out': '出库管理', 'db_uc_scm.itg_dutylevel': '内部职位'}
    ok_all &= rec('Q3', '语义落点·D1–D4 四行 L3 名各自到位',
                  all(('L3＝' + v) in txt(k) for k, v in d1.items()),
                  '4/4：' + '、'.join('%s→%s' % (k.split('.')[-1], v) for k, v in d1.items()))

    # ---------- Q4 判定面零漂移 ----------
    m_old, m_new = blob(OLD, MAP), blob(NEW, MAP)
    s_old, s_new = blob(OLD, SELF), blob(NEW, SELF)
    ok_all &= rec('Q4', '映射件 md5＝3ce1ddb8… 且与 dfd0275 版逐字节相同',
                  md5b(m_new) == MD5_MAP and m_old == m_new,
                  'md5=%s；字节相同=%s；长度 %d/%d' % (md5b(m_new), m_old == m_new, len(m_old), len(m_new)))
    ok_all &= rec('Q4', '自证件 md5＝964028ce… 且与 dfd0275 版逐字节相同',
                  md5b(s_new) == MD5_SELF and s_old == s_new,
                  'md5=%s；字节相同=%s' % (md5b(s_new), s_old == s_new))
    ok_all &= rec('Q4', '合流件 md5＝ac0f3598…（＝派发单预判值）',
                  md5b(blob(NEW, MERGED)) == MD5_MERGED,
                  'md5=%s' % md5b(blob(NEW, MERGED)))
    mp, _ = rows_of(NEW, MAP)
    dist = collections.Counter(r['终裁值'] for r in mp)
    ok_all &= rec('Q4', '独立重算终裁分布＝NORMAL 121／T2 143／EXCLUDE 26／T1 2',
                  dict(dist) == DIST and len(mp) == 292,
                  '实测 %s；映射件行数 %d' % (dict(dist), len(mp)))
    for i in ('1', '2', '3'):
        path = B + '产物/S2_表画像_片%s.csv' % i
        ok_all &= rec('Q4', '三片零触碰 · 片%s（基线 %s）' % (i, SLICE_BASE[i]),
                      git('rev-parse', '%s:%s' % (SLICE_BASE[i], path)).stdout
                      == git('rev-parse', '%s:%s' % (NEW, path)).stdout,
                      'blob 同：%s' % git('rev-parse', '%s:%s' % (NEW, path)).stdout.decode().strip()[:12])
    ok_all &= rec('Q4', '输入基线 0dcfcaa diff rc=0',
                  git('diff', '--quiet', INPUT_BASE, '--', B + '输入/').returncode == 0,
                  'git diff --quiet %s -- %s输入/ → rc=0' % (INPUT_BASE, B))

    # ---------- Q6 编码卫生 ----------
    raw = blob(NEW, MERGED)
    txt_all = raw.decode('utf-8-sig')
    ok_all &= rec('Q6', 'UTF-8 with BOM / U+FFFD 0 / 纯 LF',
                  raw[:3] == b'\xef\xbb\xbf' and '�' not in txt_all
                  and raw.count(b'\r\n') == 0 and raw.count(b'\r') == 0,
                  'BOM=%s；U+FFFD=%d；CRLF=%d；裸 CR=%d；总行 %d'
                  % (raw[:3] == b'\xef\xbb\xbf', txt_all.count('�'),
                     raw.count(b'\r\n'), raw.count(b'\r'), txt_all.count('\n')))

    # ---------- 报备项 1–3（不计 FAIL） ----------
    uca = [r for r in rn if r['数据库名'] == 'db_uc_scm' and r['表英文名称'] == 'uc_application'][0]['仲裁依据']
    rec('B1', '报备① uc_application L3 遗留原样保留（本单未越界改）',
        'IT产品构建和管理/应用管理（应用/应用系统）' in uca,
        '合流件仍为原串；uc_application 不在 11 键中（%s）' % ('未变动' if 'db_uc_scm.uc_application' not in {d[1] for d in diffs} else 'ERROR'))
    paren = {k: txt(k).count('））') for k in ('db_uc_scm.bl_wms_welfare_shoe_out', 'db_uc_scm.itg_dutylevel')}
    src_paren = {k: s2m[(k.split('.')[0], k.split('.', 1)[1])]['仲裁依据'].count('））') for k in paren}
    # 结构判据（非目视）：「））」不是多打的括号，而是「（标准单据主表：…（内层括注））」的嵌套收尾。
    # 判据：净差 0、深度不为负、且删掉末尾任一「）」后立刻失衡。三条任一不成立才算缺陷。
    def nested_close(s):
        s = s.rstrip()
        d, mn = 0, 0
        for ch in s:
            if ch == '（':
                d += 1
            elif ch == '）':
                d -= 1
                mn = min(mn, d)
        if not (d == 0 and mn >= 0 and s.endswith('））')):
            return False
        cut = s.rfind('）')
        t = s[:cut] + s[cut + 1:]
        d2 = sum(1 if c == '（' else -1 if c == '）' else 0 for c in t)
        return d2 != 0        # 删一个右括号后必须失衡，才证明两个括号各自闭合了一段
    struct = {k: nested_close(txt(k)) for k in paren}
    allp = [r['仲裁依据'] or '' for r in rn]
    unbalanced = [r['数据库名'] + '.' + r['表英文名称'] for r in rn
                  if sum(1 if c == '（' else -1 if c == '）' else 0 for c in (r['仲裁依据'] or '')) != 0]
    rec('B2', '报备② 两行「））」＝正确嵌套收尾（非瑕疵）：净差0·深度非负·删任一「）」即失衡·全表括号不平衡0行',
        paren == src_paren and sum(paren.values()) == 2 and all(struct.values())
        and all('））' not in x or nested_close(x) for x in allp) and not unbalanced,
        '合流件 %s；c03d582 源件 %s；嵌套结构判据=%s；全表 292 行括号不平衡=%d 行'
        % (paren, src_paren, struct, len(unbalanced)))

    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx'), data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}
    data = [r for r in it if r]
    L1 = {(r[ix['*L1']] or '').strip() for r in data if r[ix['*L1']]}
    L2 = {(r[ix['*L2']] or '').strip() for r in data if r[ix['*L2']]}
    L3 = {(r[ix['*L3']] or '').strip() for r in data if r[ix['*L3']]}
    PATH3 = {((r[ix['*L1']] or '').strip(), (r[ix['*L2']] or '').strip(), (r[ix['*L3']] or '').strip())
             for r in data if r[ix['*L3']]}
    PATHS = {'/'.join(p) for p in PATH3 if all(p)}
    claims = []
    for r in rn:
        for m in re.finditer(r'L3(?:＝|「)([^」]*)', r['仲裁依据'] or ''):
            claims.append((r['数据库名'] + '.' + r['表英文名称'], m.group(1)))

    def l3_name(s):
        """取 L3 声称的末段名：去 ／L4＝… 尾、去（614 在册…）类括注，再取括号外最后一个 / 之后的段。"""
        s = s.split('／L4')[0]
        s = re.sub(r'（(?:614|在册)[^（）]*）\s*$', '', s).strip()
        depth, last = 0, -1
        for i, ch in enumerate(s):
            if ch == '（':
                depth += 1
            elif ch == '）':
                depth = max(0, depth - 1)
            elif ch == '/' and depth == 0:
                last = i
        return s[last + 1:].strip()

    hit = [c for c in claims if l3_name(c[1]) in L3]
    rec('B3', '报备③ L3 声称 7 处 / 末段名字面口径（含尾部括注）命中 6 处',
        len(claims) == 7 and len(hit) == 6,
        '声称 %d 处、命中 %d 处；未命中=%s；614 *L3 共 %d 名、*L1 共 %d 名'
        % (len(claims), len(hit),
           [(c[0], l3_name(c[1])) for c in claims if l3_name(c[1]) not in L3], len(L3), len(L1)))

    # 三口径对照：字面 6/7 是唯一未去括注的那一处造成的，语义口径为 7/7。
    # 留痕须连口径一起写，否则复核者按语义口径复算得 7/7 会误判自己算错。
    def l3_semantic(s):
        """末段名去全部尾部括注（不限于 614/在册 类），再取括号外最后一个 / 之后的段。"""
        s = s.split('／L4')[0].strip()
        while s.endswith('）'):
            d, cut = 0, None
            for i in range(len(s) - 1, -1, -1):
                if s[i] == '）':
                    d += 1
                elif s[i] == '（':
                    d -= 1
                    if d == 0:
                        cut = i
                        break
            if cut is None:
                break
            s = s[:cut].rstrip()
        d, last = 0, -1
        for i, ch in enumerate(s):
            if ch == '（':
                d += 1
            elif ch == '）':
                d -= 1
            elif ch == '/' and d == 0:
                last = i
        return s[last + 1:].strip()

    hit_sem = [c for c in claims if l3_semantic(c[1]) in L3]
    hit_path = [c for c in claims if '/'.join(x for x in re.sub(r'（[^（）]*）', '', c[1]).split('/') if x) in PATHS]
    rec('B3', '报备③ 三口径对照：字面 6/7、末段名去括注 7/7、全路径严格 2/7',
        len(hit) == 6 and len(hit_sem) == 7 and len(hit_path) == 2,
        '字面 %d/7（未命中＝%s）；去括注 %d/7；全路径 %d/7'
        % (len(hit), [c[0] for c in claims if l3_name(c[1]) not in L3],
           len(hit_sem), len(hit_path)))

    rec('B3', '报备③ 补充·por_automate_position_info×2 的「内部岗位」在册（上轮误报）',
        '内部岗位' in L3 and '内部职位' in L3,
        '内部岗位 in *L3=%s；内部职位 in *L3=%s' % ('内部岗位' in L3, '内部职位' in L3))

    # 口径订正（MUL-170-01）：uc_application 的病灶**不是** L1 命名错 ——
    # `应用管理` 本身在册（信息科技/IT产品构建和管理/应用管理），`IT产品构建和管理` 是 L2。
    # 真病灶两处：①两段式缺 L1 段 ②末尾括注「（应用/应用系统）」挂的是另一条 L3（信息科技/运维管理/应用系统）。
    ok_uc = ('应用管理' in L3
             and 'IT产品构建和管理' in L2
             and 'IT产品构建和管理' not in L1
             and ('信息科技', 'IT产品构建和管理', '应用管理') in PATH3
             and ('信息科技', '运维管理', '应用系统') in PATH3)
    rec('B3', '报备③ 补充·uc_application 病灶＝缺 L1 段＋括注挂他条 L3（非 L1 命名错）',
        ok_uc,
        '应用管理 in *L3=%s；IT产品构建和管理 in *L2=%s / in *L1=%s；'
        '正确全路径 信息科技/IT产品构建和管理/应用管理 在册=%s；括注所指 信息科技/运维管理/应用系统 在册=%s'
        % ('应用管理' in L3, 'IT产品构建和管理' in L2, 'IT产品构建和管理' in L1,
           ('信息科技', 'IT产品构建和管理', '应用管理') in PATH3,
           ('信息科技', '运维管理', '应用系统') in PATH3))

    # ---------- delta 逐格原值落盘 ----------
    out = os.path.join(REPO, '03_审计', 'qc复算_MUL-170_a444c6c_delta.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['行号0基', '键', '列', '前值_dfd0275', '新值_a444c6c', '片2_c03d582值', '新值==片2'])
        for i, k, c, oa, na in diffs:
            db, t = k.split('.', 1)
            w.writerow([i, k, c, oa, na, s2m[(db, t)][c], na == s2m[(db, t)][c]])

    # ---------- 汇总落盘 ----------
    total = len(R)
    passed = sum(1 for x in R if x[2] == 'PASS')
    with open(os.path.join(REPO, '03_审计', 'qc复算_MUL-170_a444c6c.csv'),
              'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['检查项', '名称', '结果', '说明'])
        for x in R:
            w.writerow(x)
        w.writerow(['TOTAL', '合计', '%d/%d PASS' % (passed, total), '落盘时间戳见文件 mtime'])
    print('\nTOTAL %d/%d PASS | delta 明细 → 03_审计/qc复算_MUL-170_a444c6c_delta.csv' % (passed, total))
    print('ALL', 'PASS' if ok_all else 'FAIL')
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
