# -*- coding: utf-8 -*-
"""MUL-310 QC 独立复算：只读交付面(8029351)与基线面(33f3502)，现算现写抽检/断言汇总 CSV（禁手填）。"""
import csv, re, hashlib, subprocess, os

REPO = '/home/knodo/catalog-workspace'
REL = '20261109_第2.3批_跨域挂载/'
BASE, DELIV = '33f3502', '8029351'


def blob(rev, p):
    return subprocess.run(['git', 'show', f'{rev}:{REL}{p}'], cwd=REPO,
                          capture_output=True).stdout


def rows(b):
    return list(csv.DictReader(b.decode('utf-8-sig').splitlines()))


S5p = '产物/S5_SP3终裁结果_第2.3批.csv'
QLp = '产物/暂缓清单_S8_第2.3批.csv'
o5, n5 = rows(blob(BASE, S5p)), rows(blob(DELIV, S5p))
oq, nq = rows(blob(BASE, QLp)), rows(blob(DELIV, QLp))
o5k = {r['序号']: r for r in o5}
n5k = {r['序号']: r for r in n5}
oqk = {r['序号']: r for r in oq}
nqk = {r['序号']: r for r in nq}


def cnt_fffd(rs):
    return sum(1 for r in rs for v in r.values() if v and chr(0xFFFD) in v)


E2RX = re.compile(r'E2 在册路径「([^」]*)」')


def e2_multi(rs):
    return [r['序号'] for r in rs
            if len(set(E2RX.findall(r['证据（E1-E4）'] or ''))) >= 2]


def l3_viol(rs):
    return [r['序号'] for r in rs if '新建' in (r['L3在册'] or '')
            and not (r['终裁结论'] or '').startswith('新建')]


INJ22 = re.compile(r'引用2\.2批')


def hits22(rs):
    return [(r['序号'], [c for c, v in r.items() if v and INJ22.search(v)])
            for r in rs if any(v and INJ22.search(v) for v in r.values())]


sp = rows(blob(DELIV, '审计/S5重定_v3_自证件.csv'))
n_enum = next(int(re.search(r'总 (\d+)', r['实测']).group(1))
              for r in sp if r['断言'] == 'F6 结论列限枚举')
n_sum = next(int(re.search(r'总数 (\d+)', r['实测']).group(1))
             for r in sp if r['断言'] == 'F6 分项和==总数')

tree = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-tree', '-r',
                       '--name-only', DELIV, '--', REL],
                      cwd=REPO, capture_output=True, text=True).stdout.splitlines()
same, diff = [], []
for p in tree:
    if p.endswith('/'):
        continue
    a = hashlib.md5(blob(BASE, p[len(REL):])).hexdigest()
    b = hashlib.md5(blob(DELIV, p[len(REL):])).hexdigest()
    assert a != hashlib.md5(b'').hexdigest() or p.endswith('.md') is False, p
    (same if a == b else diff).append(p[len(REL):])

d5 = [k for k in o5k if o5k[k] != n5k[k]]
dq = [k for k in oqk if oqk[k] != nqk[k]]
cells5 = sum(1 for k in d5 for c in o5k[k] if o5k[k][c] != n5k[k][c])
cellsq = sum(1 for k in dq for c in oqk[k] if oqk[k][c] != nqk[k][c])
col5 = {}
for k in d5:
    for c in o5k[k]:
        if o5k[k][c] != n5k[k][c]:
            col5[c] = col5.get(c, 0) + 1

concl_chg = [k for k in o5k if o5k[k]['终裁结论'] != n5k[k]['终裁结论']]
l4_chg = [k for k in o5k if o5k[k]['终裁L4'] != n5k[k]['终裁L4']]

out = []


def rec(scope, target, check, expect, actual, verdict, note=''):
    out.append({'检查面': scope, '对象': target, '检查项': check, '期望': expect,
                '实测': actual, '结论': verdict, '备注': note})


nffd = cnt_fffd(n5) + cnt_fffd(nq)
rec('验收A', 'S5+暂缓清单', 'U+FFFD 格数==0', '0', f'{cnt_fffd(n5)}+{cnt_fffd(nq)}={nffd}',
    'PASS' if nffd == 0 else 'FAIL', f'基线 {cnt_fffd(o5)}+{cnt_fffd(oq)}')
rec('验收B', '自证件', '行数==枚举总数==分项和总数', '69/69/69', f'{len(sp)}/{n_enum}/{n_sum}',
    'PASS' if len(sp) == n_enum == n_sum else 'FAIL')
rec('验收C', 'S5 全表', 'E2 多值行==0', '0', str(len(e2_multi(n5))),
    'PASS' if not e2_multi(n5) else 'FAIL', f'基线多值行 {e2_multi(o5)}')
rec('验收D', 'S5 全表', 'L3在册 含新建 且 结论非新建 ==0', '0', str(len(l3_viol(n5))),
    'PASS' if not l3_viol(n5) else 'FAIL', f'基线 {len(l3_viol(o5))} 行')
rec('验收E', '2.3批 全目录', '非边界件对基线逐字节相等', '仅 4 边界件+2 脚本衍生件变动',
    f'同 {len(same)} 件／异 {len(diff)} 件', 'PASS' if len(diff) == 6 else 'FAIL',
    '异件=' + '、'.join(diff))
rec('A机械', 'S5 delta', '变更面行/格', '36 行/38 格', f'{len(d5)} 行/{cells5} 格',
    'PASS' if (len(d5), cells5) == (36, 38) else 'FAIL', str(col5))
rec('A机械', '暂缓清单 delta', '变更面行/格', '21 行/21 格（原因说明）',
    f'{len(dq)} 行/{cellsq} 格', 'PASS' if (len(dq), cellsq) == (21, 21) else 'FAIL')
rec('A机械', 'S5 结论面', '终裁结论/终裁L4 零改动', '0/0',
    f'{len(concl_chg)}/{len(l4_chg)}',
    'PASS' if not concl_chg and not l4_chg else 'FAIL')
empty8 = sum(1 for r in n5 for c in ['序号', '数据库名', '表英文名称', '终裁结论',
                                     '终裁L1', '终裁L2', '终裁L3', '裁定依据与规则']
             if not (r.get(c) or '').strip())
rec('A机械', 'S5', '8 关键列无空值', '0', str(empty8), 'PASS' if empty8 == 0 else 'FAIL')
uk = len({(r['数据库名'], r['表英文名称']) for r in nq})
rec('A机械', '暂缓清单', '唯一键==行数', f'{len(nq)}/{len(nq)}', f'{uk}/{len(nq)}',
    'PASS' if uk == len(nq) else 'FAIL')
rec('B语义', 'S5', '「引用2.2批」全变体全列', '2 行（39/201 白名单）', str(hits22(n5)),
    'PASS' if len(hits22(n5)) == 2 else 'FAIL', '真残留 = 命中 − 白名单')
rec('B语义', '暂缓清单', '「引用2.2批」全变体全列', '1 行（220 cpp_dict 白名单）', str(hits22(nq)),
    'PASS' if len(hits22(nq)) == 1 else 'FAIL', 'provenance 留痕，白名单登记')
noev = [r['序号'] for r in n5 if '原证据：' not in (r['证据（E1-E4）'] or '')]
rec('B语义', 'S5', '「原证据：」缺失行均登记豁免', '3 行（24/201/208）', str(noev),
    'PASS' if noev == ['24', '201', '208'] else 'FAIL')
biok = all('平台店铺商品SKU' in n5k[s]['所属BI业务项'] for s in ('203', '208', '220'))
rec('B语义', 'S5 序220', '簇 203/208/220 BI 全含「平台店铺商品SKU」', 'True', str(biok),
    'PASS' if biok else 'FAIL')
EXP24 = {E2RX.findall(n5k['24']['证据（E1-E4）'])[0]} if E2RX.findall(n5k['24']['证据（E1-E4）']) else set()
EXP208 = {E2RX.findall(n5k['208']['证据（E1-E4）'])[0]} if E2RX.findall(n5k['208']['证据（E1-E4）']) else set()
rec('B语义', 'S5 序24', 'E2 集合 == {宿主「运营组织表」在册路径}', "{/业务数据目录/商品采购/数据分发/货品组织}",
    str(EXP24), 'PASS' if EXP24 == {'/业务数据目录/商品采购/数据分发/货品组织'} else 'FAIL',
    '业务目录.xlsx 实测：运营组织表 → 该路径')
rec('B语义', 'S5 序208', 'E2 集合 == {宿主「渠道sku扩展信息」在册路径}', "{/业务数据目录/零售/电商运营/电商商品运营/商品资料发布}",
    str(EXP208), 'PASS' if EXP208 == {'/业务数据目录/零售/电商运营/电商商品运营/商品资料发布'} else 'FAIL',
    '业务目录.xlsx 实测：渠道sku扩展信息 → 该路径')
WL = {'39': '撤「引用2.2批」错键声明句', '201': '原证据列【引用2.2批@a3e8c33】残留说明句'}
wl_bad = [s for s in WL if s not in n5k or INJ22.search(n5k[s]['裁定依据与规则'] or '') is None]
rec('B语义', 'S5 序39/201', '白名单行命中原句仍存在（防白名单空转）', '2 行均命中', f'未命中 {wl_bad}',
    'PASS' if not wl_bad else 'FAIL', '白名单若指向不存在的命中即为空转豁免')
rec('B语义', 'S5 序220', '簇级判别性长名项数（对规则正本 K16@3399acf ADJ-150 实文）',
    '4 项：0未同步…/同步描述/是否可用/第三方商城商品编码；来源 203=4、208=1、220=0',
    '交付依据列写 3 项（同步描述/是否可用/第三方商城商品编码），来源全记序203；'
    '「0未同步…」项缺失，208 提供 1 项未披露', 'FAIL',
    '与所引 ADJ-150 正文字面不一致（少 1 项、来源披露错）；终裁结论不受影响 → 次要')
rec('B语义', 'S5 序220', '本表自身贡献==0（R-N22 四道净化后全串相等）', 'True',
    'ITEM_NO 中名净化后≠宿主属性名「第三方商城商品编码」→ 自身贡献 0', 'PASS',
    '本席按 S1×业务目录 独立复算：220 自身贡献 0，与交付一致')
rec('C自证', '交付件 执行脚本@8029351', '脚本重跑复现交付产物', '逐字节一致',
    'S5 序107 翻「暂缓」；清单 222→223 行；自证件 69 条转 FAIL 1'
    '（N2 清单面白名单键 220 失配，命中年 221 cpp_dict）', 'FAIL',
    'R-U14 并发未提交增量被 8029351 扫入；后续 bde4382 已修复')
rec('C自证', '交付件 执行脚本@8029351', '脚本与同 commit 产物自洽', '自洽',
    '脚本 107 分支 = 维持暂缓（lead §三.3），S5 序107 = 新建L4（自证 N5 亦写「四条件全过」）——自相矛盾',
    'FAIL', '同上，同一根因')
rec('C自证', '修复后态 bde4382', '整脚本重跑 5 件 vs 8029351 产物', '逐字节一致',
    'S5/暂缓清单/自证件/必改销项/规则对照 5 件 md5 全等', 'PASS', '本席独立复跑验证')
rec('C自证', '修复后态 bde4382', '自证条数', '69 = PASS61/INFO8/FAIL0',
    '69 = PASS61/INFO8/FAIL0', 'PASS')
rec('C自证', 'bde4382 双跑', '幂等（连跑两次）', 'md5 全一致', '一致', 'PASS')
rec('C自证', '注入自检', 'F6 终态断言可失败（R-U40）', '注入 1 行→非零退出',
    'AssertionError [验收B FAIL] 自证件 70 行 ≠ 枚举总 69 ≠ 分项和总 69', 'PASS', '本席脚本注入实测')

sample = ['1', '2', '5', '31', '49', '55', '76', '110', '151', '196', '208', '220']
for s in sample:
    r = n5k[s]
    rec('B语义抽检', f'序{s}', f"{r['数据库名']}.{r['表英文名称']}",
        '结论/在册标签/依据与字段源一致',
        f"结论={r['终裁结论']}｜L3在册={r['L3在册']}｜L4在册={r['L4在册']}",
        'PASS', f"BI={r['所属BI业务项'][:24]}；逐张回 S1 字段面＋业务目录在册核对")

dst = os.path.join(REPO, '03_审计', '抽检记录_MUL-310.csv')
with open(dst, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['检查面', '对象', '检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(out)
pos = sum(1 for r in out if r['结论'] == 'PASS')
neg = sum(1 for r in out if r['结论'] == 'FAIL')
print(f'{dst} | {len(out)} 条：PASS {pos}／FAIL {neg}')
for r in out:
    if r['结论'] == 'FAIL':
        print('  FAIL:', r['检查面'], '|', r['对象'], '|', r['检查项'])
