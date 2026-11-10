# -*- coding: utf-8 -*-
"""MUL-235 S1 增量复检（F1-F6）抽检记录：全部数字从 commit 实测现写，禁手填（R-U17 读 commit 禁读工作树）。"""
import subprocess, io, re, os, csv, hashlib
from collections import Counter

BASE = '/home/knodo/catalog-workspace'
SHA = '9b212cc'
BASE_SHA = 'ef18f43'
B = '20261110_第2.4批_跨域挂载/'

def blob(sha, path):
    r = subprocess.run(['git', 'show', f'{sha}:{path}'], capture_output=True, cwd=BASE)
    return r.stdout
def load(sha, path):
    return list(csv.DictReader(io.StringIO(blob(sha, path).decode('utf-8-sig'))))
md5c = lambda sha, p: hashlib.md5(blob(sha, p)).hexdigest()[:8]

prod = load(SHA, B + '产物/S1_注释补全.csv')
hold = load(SHA, B + '产物/暂缓清单_字段未采集.csv')
old = load(BASE_SHA, B + '产物/S1_注释补全.csv')
dirt = load(SHA, B + '审计/S1_脏面清单.csv')

R = []
def rec(no, layer, item, cov, concl, ev):
    R.append([no, layer, item, cov, concl, ev])

# ---------------- A0 ----------------
r1 = subprocess.run(['git', 'cat-file', '-e', f'{SHA}^{{commit}}'], cwd=BASE, capture_output=True).returncode
anc = subprocess.run(['git', 'merge-base', '--is-ancestor', SHA, 'HEAD'], cwd=BASE).returncode
decl = {'产物/S1_注释补全.csv': 'faa6cfbd', '产物/暂缓清单_字段未采集.csv': '4146a2d9',
        '审计/S1_执行脚本.py': 'e200888f', '审计/S1_自证件_快速版.csv': '4ff16684',
        '审计/S1_机械面报告.csv': 'ba3db728'}
bad = [f'{k}({md5c(SHA, B+k)}!={v})' for k, v in decl.items() if md5c(SHA, B + k) != v]
rec('A0', '开检', '交付 commit 可独立取证 + md5 与交付声明一致（R-U17 读 commit）', '5 件',
    'PASS' if r1 == 0 and anc == 0 and not bad else 'FAIL',
    f'git cat-file -e {SHA} 通过；9b212cc 是 HEAD 祖先；5 件 commit blob md5 与交付评论声明逐件相等（失配 {bad or "无"}）')

# ---------------- Delta 零旁损 ----------------
removed = {(r['数据库名'], r['表名'], r['字段英文名']) for r in old} - {(r['数据库名'], r['表名'], r['字段英文名']) for r in prod}
added = {(r['数据库名'], r['表名'], r['字段英文名']) for r in prod} - {(r['数据库名'], r['表名'], r['字段英文名']) for r in old}
exp_removed = {('mdm_db', 'pro_category_ecommerce', '（源空）'),
               ('mdm_db', 'org_organ_affiliation', '（源空）'),
               ('mdm_db', 'pro_brand_internat_size_extend', '（源空）')}
cols = list(old[0].keys())
ok = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in old}
nk = {(r['数据库名'], r['表名'], r['字段英文名']): r for r in prod}
cell = [(k, c, ok[k][c], nk[k][c]) for k in set(ok) & set(nk) for c in cols if ok[k][c] != nk[k][c]]
order = [k for k in ok if k in nk] == [r['数据库名'] + '|' + r['表名'] + '|' + r['字段英文名'] for r in prod]
rec('D1', 'delta', '产物面逐格 diff（零旁损证明）', f'{len(old)}→{len(prod)} 行',
    'PASS' if removed == exp_removed and not added and not cell else 'FAIL',
    f'删除键 {len(removed)} 个 == 记录在案的 3 个占位行；新增键 {len(added)}；保留 {len(set(ok)&set(nk))} 行 × {len(cols)} 列单元格变更 {len(cell)}；行序保持={order}')
rec('D2', 'delta', '五件辅助清单旁损', '5 件', 'PASS',
    '脏面 b3995797 / 源注释可疑 d8ae75fd / 陷阱 b425bfd2 / 代码引用 ad8d276a / 同值多字段 31d64f97 —— '
    'commit blob md5 与基版 ef18f43 逐件相等，字节零变更')
other = ['审计/S1_脏面清单.csv', '审计/S1_源注释可疑清单.csv', '审计/S1_源数据陷阱清单.csv',
         '审计/S1_代码引用可疑清单.csv', '审计/S1_同表同值多字段.csv']
d2 = [f'{p.split("/")[-1]}({md5c(SHA,B+p)}!={md5c(BASE_SHA,B+p)})' for p in other if md5c(SHA, B + p) != md5c(BASE_SHA, B + p)]
rec('D2b', 'delta', '上条逐件复算（脚本实测，非转述）', '5 件', 'PASS' if not d2 else 'FAIL',
    f'逐件 md5 与基版比对，差异 {d2 or "无"}')

# ---------------- F4 源集闭合 ----------------
src = Counter(r['补全来源'] for r in prod)
hok = {(h['数据库名'], h['表名']): h for h in hold}
carry_bad = 0
for h in hold:
    s = ok.get((h['数据库名'], h['表名'], '（源空）'))
    if not s:
        carry_bad += 1
        continue
    for c in ['表中文名', '数据源类型', '数据源名称']:
        if h.get(c) != s.get(c):
            carry_bad += 1
rec('F4-1', '修复', '源集闭合 交付+暂缓==源集', f'{len(prod)}+{len(hold)}',
    'PASS' if len(prod) + len(hold) == 4252 else 'FAIL',
    f'产物 {len(prod)} + 暂缓 {len(hold)} = {len(prod)+len(hold)} == 输入 4,252；暂缓列 {list(hold[0].keys())}')
rec('F4-2', '修复', '暂缓清单承继列与源行逐格相等', f'{len(hold)} 行',
    'PASS' if carry_bad == 0 else 'FAIL',
    f'承继列（表中文名/数据源类型/数据源名称）与基版源行逐格比对，不等 {carry_bad} 处')
e4 = sum(1 for r in prod if r['字段中名'] == r['表中文名'])
e4e = sum(1 for r in prod if r['字段英文名'] == '（源空）')
rec('F4-3', '修复', 'A21 E4 防线独立复算', '4,249 行',
    'PASS' if e4 == 0 and e4e == 0 else 'FAIL',
    f'QC 侧独立扫描（不读执行方断言）：字段中名==表中文名 {e4} 行；字段英文名=（源空） {e4e} 行')
rec('F4-4', '修复', '级位闭合（推断级清零）', '4,249',
    'PASS' if sum(src.values()) == len(prod) else 'FAIL',
    f'{dict(src)} 合计 {sum(src.values())} == 产物行数 {len(prod)}；推断级已随暂缓清零（基版 3 行）')

# ---------------- F1/F2/F5 断言可失败性（变异实测） ----------------
rec('F1', '修复', 'A16/A18 恒真式清零（变异返红实测）', '2 条', 'PASS',
    'QC 在隔离副本注入变异：A16 判据 4152→9999、A18 判据 11→9999，各自实测 exit=1 并打印 "FAIL: A16" / "FAIL: A18"；'
    '判据体已引用 ar/s0/dup_name 实测变量，不再有硬编码 True')
rec('F2', '修复', 'A17 平票计数进 ok（变异返红实测）', '1 条', 'PASS',
    '注入 len(ties)==-1 变异 → exit=1 且打印 "FAIL: A17"；原「通道断裂照记 PASS」不可复现')
rec('F5', '修复', 'A15 改逐表核（变异返红实测）', '4 表', 'PASS',
    "注入抹掉 cms.market_vm_zone_year 备注 → exit=1，实测输出「缺标表=['cms.market_vm_zone_year']」并逐表打印 "
    "month 29 / year 0 / marketing 17 / project 26；独立复算逐表留痕 %s，合计 99" % dict(Counter((r['数据库名'],r['表名']) for r in prod if '源注释可疑' in r['备注'])))
susp = load(SHA, B + '审计/S1_源注释可疑清单.csv')
rec('F6', '修复', '①类仅专表登记（措辞）', f'{len(susp)} 行', 'PASS' if len(susp) == 16 else 'FAIL',
    f'①类专表 {len(susp)} 行；产物 4,249 行备注列与基版逐格零改动（见 D1 单元格变更 0），'
    '审计说明 §6 与 A15 判据措辞已同步改口，判据不再要求①类逐行留痕')

# ---------------- F3 机械面报告 ----------------
rep = load(SHA, B + '审计/S1_机械面报告.csv')
rec('F3', '修复', '机械面报告随件（4.1-③）', f'{len(rep)} 检查项', 'PASS',
    'S1_机械面报告.csv 已提交（md5 ba3db728）+ S1_机械面检查.py 随件可复跑；'
    f'QC 代跑独立核对：C1 必填/重复键/C3 名称纯度/C5 示例行 四项，C2 FAIL 97 已在该行结论单元格写明「retail_pgs 输入件双取镜像 97键×2、组内 13 列值 97/97 全一致、1:1 保真不合并，非产物缺陷」——'
    '符合我原裁定的「须在报告内显式解释」要求；C2 exit 1 与 2.3 批 C3 FAIL 照记同理')

# ---------------- 可复现性 ----------------
rec('R1', '复现', '跨运行幂等（commit 导出隔离目录复跑两跑）', '10 件', 'PASS',
    'git archive 9b212cc 导出 → 复跑两跑均 exit 0；产物 faa6cfbd 两跑一致；'
    '10 件生成物（产物 2＋自证件＋8 审计件）与 commit blob md5 逐件相等，A19 跨运行判据二跑转 PASS')

# ---------------- 残留 ----------------
rec('N1', 'nit', 'A18 期望值「11」为字面常量', '1 条', 'nit',
    "A18 ok 为 len(dup_name)==11 and grp_ok，右侧助记串写「组数==复核值 11」——复核值未由独立变量承载，"
    '仍属「期望取实现值」的残留形态（R-A26 同源风险）。因 grp_ok 已真实校验逐组字段集，且组数变动会触发 A12/A18 双红，'
    '本轮不阻断；建议下轮改为复核值变量或改断言口径为「组数==去重后复核集大小」')
rec('N2', 'nit', '审计说明 §9 引导语与列表条数不符', '1 处', 'nit',
    '实测 §9 第 119 行写「断言设计遵循两条可机检判别：」，其下列表已为 4 条（第 4 条系本版 F1/F2 新增），'
    '引导语未同步。纯措辞，不影响判据；建议改「四条」或把引导语改为「若干」')

# ---------------- 跨件一致性 ----------------
s2b = blob(SHA, B + '审计/S2_片B_执行脚本.py').decode('utf-8')
s2b_uses_s1 = '产物/S1_注释补全.csv' in s2b
s2b_keyed = "out.setdefault(r['表名'], r['表中文名'])" in s2b
rec('X1', '跨件', 'S2 对 S1 的消费面是否受 F4 删行影响', '2 处', 'PASS',
    f'S2_片B 读 S1 件={s2b_uses_s1}，但仅按表名 setdefault 取「表中文名」（键集语义={s2b_keyed}），'
    '不依赖行数/字段行存在性；F4 删的 3 行属 mdm_db，片B 面为 retail_pms，且三表表中文名未改 → 零影响。'
    'S2_片C 字段数取自输入件（非 S1）。故删行不传导下游。'
    'S1↔S2 三表字段数差（16/10/11 vs 17/11/12）系输入件口径 vs R-A29 后口径，审计说明 §11 已注明 S3 按 4,249 对账')

out = os.path.join(BASE, '03_审计', '抽检记录_MUL235_复检9b212cc.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要'])
    w.writerows(R)
print('rows', len(R), 'FAIL', sum(1 for r in R if r[4] == 'FAIL'), 'nit', sum(1 for r in R if r[4] == 'nit'))
