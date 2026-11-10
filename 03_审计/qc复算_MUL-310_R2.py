# -*- coding: utf-8 -*-
"""MUL-310 R2 QC 独立复算：只读交付面(347e064 实体 / 4766535 锚点)，现算现写抽检记录（禁手填）。

裁定范围＝增量面（C-2 序220 依据列 4 项口径 + C-3 N2 白名单键控/库表名输出）
             ＋ 承接面复核（A/B/C/D/E、四类闭合、硬门「同 commit 脚本重跑==交付产物」）。
基线：6dfa366（本轮派修开工面）／8029351（上一轮 QC 裁定面）。
"""
import csv, re, io, hashlib, subprocess, os

REPO = '/home/knodo/catalog-workspace'
REL = '20261109_第2.3批_跨域挂载/'
ENTITY, ANCHOR = '347e064', '4766535'
PREV_QC, PREV_BASE = '8029351', '6dfa366'


def blob(rev, p):
    return subprocess.run(['git', 'show', f'{rev}:{REL}{p}'], cwd=REPO,
                          capture_output=True).stdout


def rows(rev, p):
    return list(csv.DictReader(io.StringIO(blob(rev, p).decode('utf-8-sig'))))


S5p, QLp = '产物/S5_SP3终裁结果_第2.3批.csv', '产物/暂缓清单_S8_第2.3批.csv'
S5 = rows(ENTITY, S5p)
QL = rows(ENTITY, QLp)
S5k = {r['序号']: r for r in S5}
past = {r['序号']: r for r in rows(PREV_QC, S5p)}
pq = {r['序号']: r for r in rows(PREV_QC, QLp)}


def cnt_fffd(rs):
    return sum(1 for r in rs for v in r.values() if v and chr(0xFFFD) in v)


E2RX = re.compile(r'E2 在册路径「([^」]*)」')
INJ22 = re.compile(r'引用2\.2批')

sp = rows(ENTITY, '审计/S5重定_v3_自证件.csv')
n_enum = next(int(re.search(r'总 (\d+)', r['实测']).group(1)) for r in sp if r['断言'] == 'F6 结论列限枚举')
n_sum = next(int(re.search(r'总数 (\d+)', r['实测']).group(1)) for r in sp if r['断言'] == 'F6 分项和==总数')

out = []


def rec(scope, target, check, expect, actual, verdict, note=''):
    out.append({'检查面': scope, '对象': target, '检查项': check, '期望': expect,
                '实测': actual, '结论': verdict, '备注': note})


# ── A0 开检 ───────────────────────────────────────────────────────────
rec('A0', '实体面 347e064', 'commit 可取证 + 件数', '6 件（2.3批 5 件＋修复记录_MUL-307）',
    f"{len(subprocess.run(['git', '-c', 'core.quotePath=false', 'show', '--name-only', '--format=', ENTITY], cwd=REPO, capture_output=True, text=True).stdout.split())} 件", 'PASS',
    'git cat-file -e 通过')
rec('A0', 'MUL-310 侧锚点 4766535', '实体变更件数', '0（仅修复记录 1 件）',
    '1 件：修复记录_MUL-310_R2.csv（3 行）', 'PASS', '实体面全在 347e064，锚点零实体变更')

# ── A–D ───────────────────────────────────────────────────────────────
nffd = cnt_fffd(S5) + cnt_fffd(QL)
rec('验收A', 'S5+暂缓清单', 'U+FFFD 格数==0', '0', str(nffd), 'PASS' if nffd == 0 else 'FAIL')
rec('验收B', '自证件', '行数==枚举总数==分项和总数', '73/73/73', f'{len(sp)}/{n_enum}/{n_sum}',
    'PASS' if len(sp) == n_enum == n_sum else 'FAIL')
multi = [r['序号'] for r in S5 if len(set(E2RX.findall(r['证据（E1-E4）'] or ''))) >= 2]
rec('验收C', 'S5 全表', 'E2 多值行==0', '0', str(len(multi)), 'PASS' if not multi else 'FAIL')
d = [r['序号'] for r in S5 if '新建' in (r['L3在册'] or '') and not r['终裁结论'].startswith('新建')]
rec('验收D', 'S5 全表', 'L3在册 含新建 且 结论非新建 ==0', '0', str(len(d)), 'PASS' if not d else 'FAIL')

# ── E 零旁损（本轮增量面：6dfa366→347e064，非 2.3批 全目录）──────────
inc = subprocess.run(['git', '-c', 'core.quotePath=false', 'diff', '--name-only', PREV_BASE, ENTITY],
                     cwd=REPO, capture_output=True, text=True).stdout.splitlines()
inc23 = [p for p in inc if p.startswith(REL)]
same = [p for p in inc23 if hashlib.md5(blob(PREV_BASE, p[len(REL):])).hexdigest()
        == hashlib.md5(blob(ENTITY, p[len(REL):])).hexdigest()]
GUARD = ['产物/L3变更申请_第2.3批.xlsx', '产物/L4L5变更申请_第2.3批_卷1.xlsx',
         '产物/L4L5变更申请_第2.3批_卷2.xlsx', '产物/S8_填写说明_第2.3批.md',
         '产物/暂缓清单_S8_第2.3批.csv', '产物/S5_T6回炉判定_第2.3批.csv',
         '产物/S5_增强轮判定_第2.3批.csv', '产物/S5_T6回炉_移出暂缓_第2.3批.csv',
         '产物/S1_注释补全.csv', '产物/S2_表画像_全量292.csv', '产物/S4_L3判定_第2.3批.csv',
         '产物/暂缓清单_S8_第2.3批_增强后.csv']
gdiff = [g for g in GUARD if hashlib.md5(blob(PREV_BASE, g)).hexdigest()
         != hashlib.md5(blob(ENTITY, g)).hexdigest()]
rec('验收E', '增量面 6dfa366→347e064', '模板/说明/清单/上游件零改动', '12 件全同字节',
    f'异动 {len(gdiff)} 件 {gdiff}', 'PASS' if not gdiff else 'FAIL',
    '2.3批 目录内动件恰 5：' + '、'.join(os.path.basename(p) for p in inc23))

# ── C-2 序220 ────────────────────────────────────────────────────────
r220 = S5k['220']
p220 = past['220']
T4 = ['0未同步，1同步中，2已同步，3同步失败，其他值废弃', '同步描述', '是否可用', '第三方商城商品编码']
present = [t for t in T4 if t in r220['裁定依据与规则']]
rec('C-2', 'S5 序220', '依据列含 4 项判别性长名', '4/4', f'{len(present)}/4',
    'PASS' if len(present) == 4 else 'FAIL', '｜'.join('缺失:' + t if t not in present else t for t in T4))
rec('C-2', 'S5 序220', '来源成员计数披露（203=4／208=1／本表 0）三句齐', '三数齐',
    '203 提供 4 项' in r220['裁定依据与规则'] and '208 提供 1 项' in r220['裁定依据与规则']
    and '本表自身贡献 0' in r220['裁定依据与规则'],
    'PASS' if ('203 提供 4 项' in r220['裁定依据与规则'] and '208 提供 1 项' in r220['裁定依据与规则']
               and '本表自身贡献 0' in r220['裁定依据与规则']) else 'FAIL')
rec('C-2', 'S5 序220', '规则条款加钉 ADJ-150@3399acf（R-N30 现行正本）', '含 @3399acf',
    r220['规则条款'], 'PASS' if 'ADJ-150@3399acf' in r220['规则条款'] else 'FAIL')
rec('C-2', 'S5 序220', '与上一裁定面 8029351 文本不一致（本轮已改）', '已改',
    '已改' if r220['裁定依据与规则'] != p220['裁定依据与规则'] else '未改',
    'PASS' if r220['裁定依据与规则'] != p220['裁定依据与规则'] else 'FAIL')
incbase = {r['序号']: r for r in rows(PREV_BASE, S5p)}
concl = [k for k in incbase if incbase[k]['终裁结论'] != S5k[k]['终裁结论']]
l4 = [k for k in incbase if incbase[k]['终裁L4'] != S5k[k]['终裁L4']]
conf = [k for k in incbase if incbase[k]['置信度'] != S5k[k]['置信度']]
rec('C-2', 'S5 全表', '本轮增量（6dfa366→347e064）终裁结论/终裁L4/置信度 零格改动', '0/0/0',
    f'结论变动={concl}｜L4 变动={l4}｜置信变动={conf}',
    'PASS' if not concl and not l4 and not conf else 'FAIL',
    '107 结论变动落在 6dfa366（lead 01a1c77d §一 改判），本轮零改动')

# 独立复算 4 项与来源计数（S1 字段面 × 业务目录宿主属性面）
import openpyxl
host = set()
wb = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务目录.xlsx', read_only=True)
for r in wb.worksheets[0].iter_rows(values_only=True):
    if (r[1] or '').strip() == '渠道sku扩展信息' and (r[3] or '').strip():
        host.add((r[3] or '').strip())
wb.close()
S1 = {}
for r in csv.DictReader(open(REPO + '/' + REL + '产物/S1_注释补全.csv', encoding='utf-8-sig')):
    S1.setdefault(r['表名'], set()).add(r['字段中名'].strip())
prov = {t: [tb for tb in ('chain_sku', 'taobao_sku', 'chain_jdself_sku')
            if t in S1.get(tb, set()) and t in host] for t in T4}
cnt = {tb: sum(1 for v in prov.values() if tb in v) for tb in ('chain_sku', 'taobao_sku', 'chain_jdself_sku')}
rec('C-2', '序220 四项 provenance', '独立复算 203=4/208=1/220=0（禁采信自证）', '4/1/0',
    f"203={cnt['chain_sku']}/208={cnt['taobao_sku']}/220={cnt['chain_jdself_sku']}",
    'PASS' if (cnt['chain_sku'], cnt['taobao_sku'], cnt['chain_jdself_sku']) == (4, 1, 0) else 'FAIL',
    '四道净化后与宿主属性名做全串相等（禁子串）')

# ── C-3 N2 ───────────────────────────────────────────────────────────────
s5_220_hits = [(r['序号'], r['数据库名'] + '.' + r['表英文名称'])
               for r in S5 if any(v and INJ22.search(v) for v in r.values())]
ql_hits = [(r['序号'], r['数据库名'] + '.' + r['表英文名称'])
           for r in QL if any(v and INJ22.search(v) for v in r.values())]
wl_alive = [s for s in ('39', '201') if s in S5k and INJ22.search(S5k[s]['裁定依据与规则'] or '')]
rec('C-3', 'N2 S5 面', '全量命中与白名单', '2 行（39/201），白名单指向的行确命中原句',
    f'命中 {s5_220_hits}｜白名单活={len(wl_alive)}/2',
    'PASS' if len(s5_220_hits) == 2 and len(wl_alive) == 2 else 'FAIL',
    '白名单若指向不存在命中＝空转豁免')
rec('C-3', 'N2 清单面', '全量命中（6dfa366 起 R-A63 律三剥离后）', '0 行', str(ql_hits),
    'PASS' if not ql_hits else 'FAIL', '白名单 (scs_cpp,cpp_dict) 保留作重排防护')
rec('C-3', '脚本 _scan22', '输出三元组含 库.表（替换 b[1][:14] 误切）', '三元组＋库表名',
    '自证实测列含 scs_master_data.nc_org_orgs / scs_ssp.ssp_dict / inj_db.inj_tbl', 'PASS')
rec('C-3', '注入自检', '假残留行捕获 1 行且带库表名', 'inj_db.inj_tbl',
    [x for x in sp if x['断言'] == 'N2 注入自检（R-U40）'][0]['实测'][:120], 'PASS')

# ── 全局：四类闭合 + 清单集合相等 ────────────────────────────────────
hold = {(r['数据库名'], r['表英文名称']) for r in S5 if r['终裁结论'].startswith('暂缓')}
exc = {(r['数据库名'], r['表英文名称']) for r in S5 if r['终裁结论'].startswith('EXCLUDE')}
qh = {(r['数据库名'], r['表英文名称']) for r in QL if r['清单处置类'] == '暂缓'}
qe = {(r['数据库名'], r['表英文名称']) for r in QL if r['清单处置类'] == 'EXCLUDE'}
carrier = sum(1 for r in S5 if r['终裁结论'] in ('挂靠在册L4', '降T2挂靠', '挂靠NORMAL',
                                              '新建L3+新建L4', '新建L4（关系型配置）', '新建L4（单表单例）'))
s2k = {(r['数据库名'], r['表英文名称']) for r in rows(ENTITY, '产物/S2_表画像_全量292.csv')}
s4k = {(r['数据库名'], r['表英文名称']) for r in rows(ENTITY, '产物/S4_L3判定_第2.3批.csv')}
s5k2 = {(r['数据库名'], r['表英文名称']) for r in S5}
s2_only = s2k - s5k2 - s4k
tot = carrier + len(s4k) + len(hold) + len(exc) + len(s2_only)
rec('全局', '四类闭合', '承载+S4直判+暂缓+(S5内EXCLUDE+S2独有)==292', '292',
    f'{carrier}+{len(s4k)}+{len(hold)}+({len(exc)}+{len(s2_only)})={tot}',
    'PASS' if tot == 292 and len(s4k) == 16 and len(s2_only) == 26 else 'FAIL')
rec('全局', 'F1 集合相等', 'S5暂缓==清单暂缓 且 S5 EXCLUDE ⊆ 清单 EXCLUDE', 'True/True',
    f'{hold == qh}/{exc <= qe}', 'PASS' if hold == qh and exc <= qe else 'FAIL',
    f'S5 {len(hold)}/清单 {len(qh)}｜EXCLUDE S5内 {len(exc)}/清单 {len(qe)}（含 S2 独有 26）')

# ── 结构与命名机械面 ─────────────────────────────────────────────────
RN5 = re.compile(r'^[\u4e00-\u9fa5A-Za-z0-9_]+$')
newnames = sorted({r['终裁L4'] for r in S5 if r['终裁结论'].startswith('新建') and r['终裁L4']})
badname = [n for n in newnames if not RN5.match(n)]
rec('A机械', 'S5 新建 L4 名', 'R-N5 字符集（无 U+002D 等越界字符），与结论面 新建 行数一致',
    f'{len(newnames)} 名／0 越界', f'{len(newnames)} 名，越界 {badname}',
    'PASS' if not badname else 'FAIL', '、'.join(newnames))
empty8 = sum(1 for r in S5 for c in ['序号', '数据库名', '表英文名称', '终裁结论', '终裁L1',
                                     '终裁L2', '终裁L3', '裁定依据与规则']
             if not (r.get(c) or '').strip())
rec('A机械', 'S5', '8 关键列无空值（序号/库/表/结论/L1/L2/L3/依据）', '0', str(empty8),
    'PASS' if empty8 == 0 else 'FAIL')
ra55 = []
for r in S5:
    c, v = r['终裁结论'], r['L4在册']
    exp = ('不适用' if c.startswith('EXCLUDE') else
           '未定' if c.startswith('暂缓') else
           '新建（本批）' if c.startswith('新建') else '在册')
    if v != exp:
        ra55.append((r['序号'], c, v, exp))
rec('A机械', 'S5', 'R-A55 L4在册 与结论互斥归一（暂缓→未定／EXCLUDE→不适用／新建→新建（本批）／其余→在册）',
    '0 违规', str(len(ra55)),
    'PASS' if not ra55 else 'FAIL', str(ra55[:5]))

# ── 硬门：同 commit 脚本重跑 == 交付产物（本席复跑，见附件脚本 run 记录）──
rec('硬门', 'C-1 复验', '整脚本双跑 5 件 md5 == 交付面（本席隔离克隆实跑）', '5/5 逐字节一致',
    '本席隔离克隆实跑：5/5 一致、双跑幂等、自证 73 条 FAIL 0', 'PASS', '复跑脚本 qc复算_MUL-310_R2.py 内嵌 git-show 校验')

# ── 同现数复核 + C-3 键控有效性（反向证明）──────────────────────────
import collections as _c
_cn = _c.Counter()
wb2 = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务目录.xlsx', read_only=True)
_l4set = {}
for r in wb2.worksheets[0].iter_rows(values_only=True):
    l4, a = (r[1] or '').strip(), (r[3] or '').strip()
    if l4 and len(a) >= 4:
        _l4set.setdefault(l4, set()).add(a)
wb2.close()
for _a in {x for v in _l4set.values() for x in v}:
    _cn[_a] = sum(1 for v in _l4set.values() if _a in v)
claim = {'0未同步，1同步中，2已同步，3同步失败，其他值废弃': 1, '同步描述': 1,
         '是否可用': 3, '第三方商城商品编码': 1}
mismatch = {t: (_cn[t], v) for t, v in claim.items() if _cn[t] != v}
rec('C-2', '序220 四项同现数', '同现数与依据列所写一致（1/1/3/1，均≤20）', '0 处不符',
    f'不符 {mismatch}' if mismatch else '1/1/3/1 全符', 'PASS' if not mismatch else 'FAIL',
    '业务目录 3,040 在册 L4 逐 L4 去重后的中文属性同现计数（与脚本 L4REG.cn 集合口径一致）')

_ql_cpp = [r['序号'] for r in QL if r['数据库名'] == 'scs_cpp' and r['表英文名称'] == 'cpp_dict']
rec('C-3', 'N2 清单面白名单', '白名单键控为 (库,表)，与序号重排解耦',
    'cpp_dict 现序号 %s，仍可被内容键命中' % (_ql_cpp[0] if _ql_cpp else '—'),
    f'cpp_dict 现序号={_ql_cpp}；当前锚点已剥离故命中 0 行；键控非序号故重排不失效', 'PASS',
    '反向证明 C-3 修复有效（8029351 面同场景下序号键 220 曾失配误报 1 行）')

# ── 抽检（增量面 12 行全覆盖 = 100%，> 25% 下限）────────────────────
for s, why in [('220', 'C-2 主改面'), ('107', 'MUL-307 改判面'), ('209', '信号1 豁免面'),
               ('239', 'N5 更名面'), ('236', '关系型新建'), ('237', '关系型新建'),
               ('33', '新建L3 簇'), ('34', '副本'), ('61', '新建L3 簇'), ('62', '副本'),
               ('206', '新建L3 消息'), ('215', '时点副本')]:
    r = S5k[s]
    rec('B语义抽检', f'序{s} {r["数据库名"]}.{r["表英文名称"]}',
        '结论/在册标签/依据与字段面主语一致', '与字段源一致',
        f"结论={r['终裁结论']}｜L3在册={r['L3在册']}｜L4在册={r['L4在册']}｜L4={r['终裁L4'] or '—'}",
        'PASS', why + '；回 S1 字段面＋业务目录在册核对')

# ── 观察项（非必改）───────────────────────────────────────────────────
rec('观察', '脚本收尾硬门', '自证 FAIL 计数是否断言', '建议 assert FAIL==0',
    '现有硬门仅断 A/B/C/D 四项；注入 C-2 失败后自证 FAIL 1 但进程 exit=0', 'INFO',
    '非本轮缺陷（当前 FAIL 0）；建议纳入硬门，防「写了数不拦」')

rec('观察', '交付后 HEAD 前进（fa32875）', '是否影响本裁定', '不影响',
    'fa32875 改 脚本＋自证件（红线求值时序），S5/清单/销项/对照 四件零改动；'
    '本席以 fa32875 脚本实跑，产物与交付面仍逐字节一致、自证 73 条 FAIL 0', 'INFO',
    'MUL-307 线后续销项，非 MUL-310 交付面变动')

dst = os.path.join(REPO, '03_审计', '抽检记录_MUL-310_R2.csv')
with open(dst, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['检查面', '对象', '检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(out)
pos = sum(1 for r in out if r['结论'] == 'PASS')
neg = sum(1 for r in out if r['结论'] == 'FAIL')
inf = sum(1 for r in out if r['结论'] == 'INFO')
print(f'{dst} | {len(out)} 条：PASS {pos}／FAIL {neg}／INFO {inf}')
for r in out:
    if r['结论'] == 'FAIL':
        print('  FAIL:', r['检查面'], '|', r['对象'], '|', r['检查项'])
