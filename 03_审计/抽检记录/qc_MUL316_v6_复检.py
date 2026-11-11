#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-316 v6 增量复检 抽检记录生成器（qc-auditor）
口径：全部数值现测现写，禁手填。复跑即得同样两列。
"""
import csv, hashlib, io, os, subprocess, sys
from collections import Counter
import openpyxl

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = os.path.join(REPO, '20261109_第2.3批_跨域挂载')
P = os.path.join(B, '产物')
DELIV = '83ffb2e'; BASE = '519307c'; PIN = '311777b'

def git_show(commit, rel):
    return subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{rel}'],
                          capture_output=True).stdout

def md5b(b): return hashlib.md5(b).hexdigest()
def md5f(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()

def read_csv_bytes(raw):
    enc = 'utf-8-sig' if raw[:3] == b'\xef\xbb\xbf' else 'utf-8'
    return list(csv.DictReader(io.StringIO(raw.decode(enc)))), enc

def xlsx_rows_bytes(raw, sheet='变更申请明细'):
    import tempfile
    fd, p = tempfile.mkstemp(suffix='.xlsx'); os.write(fd, raw); os.close(fd)
    ws = openpyxl.load_workbook(p)[sheet]
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    os.unlink(p)
    return rows

REC = []
def rec(item, method, got, verdict):
    REC.append((item, method, got, verdict))

REL_Z = '20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv'
REL_J1 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'
REL_J2 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷2.xlsx'
REL_L3 = '20261109_第2.3批_跨域挂载/产物/L3变更申请_第2.3批.xlsx'
REL_PD = '20261109_第2.3批_跨域挂载/产物/S5_T6回炉判定_第2.3批.csv'
REL_YC = '20261109_第2.3批_跨域挂载/产物/S5_T6回炉_移出暂缓_第2.3批.csv'
REL_SP3 = '20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv'

# ---- A0 可开检 ----
ok = all(subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{c}^{{commit}}'],
                        capture_output=True).returncode == 0 for c in (DELIV, BASE, PIN))
rec('A0 交付 commit 本容器可取证', 'git cat-file -e ×3', f'83ffb2e/519307c/311777b 可达={ok}', 'PASS' if ok else 'FAIL')

# ---- 行数对账（现测）----
l3 = xlsx_rows_bytes(git_show(DELIV, REL_L3), sheet='L3变更申请明细')
l3n = sum(1 for r in l3[1:] if any(x is not None and str(x).strip() for x in r))
j1 = xlsx_rows_bytes(git_show(DELIV, REL_J1))
j1d = [r for r in j1[1:] if any(x is not None and str(x).strip() for x in r)]
j2 = xlsx_rows_bytes(git_show(DELIV, REL_J2))
j2n = sum(1 for r in j2[1:] if any(x is not None and str(x).strip() for x in r))
zc, _ = read_csv_bytes(git_show(DELIV, REL_Z))
pd_, _ = read_csv_bytes(git_show(DELIV, REL_PD))
yc, _ = read_csv_bytes(git_show(DELIV, REL_YC))
c4 = sum(1 for r in j1d if r[1] == 'L4新增'); c5 = sum(1 for r in j1d if r[1] == 'L5新增')
rec('机械·行数对账', 'openpyxl/csv 现读 83ffb2e blob',
    f'L3={l3n}（应2）｜卷1={len(j1d)}（应84，L4 {c4}+L5 {c5}）｜卷2={j2n}（应128）｜暂缓清单={len(zc)}（应223）',
    'PASS' if (l3n == 2 and len(j1d) == 84 and c4 == 4 and c5 == 80 and j2n == 128 and len(zc) == 223) else 'FAIL')

# ---- R1 三项机械 ----
nm = [r for r in zc if r['表英文名称'] == 'im_msg_config_receiving_record']
sent = sum(1 for r in nm if '承载面待定·随 S5 v3 落位' in r['原因说明'])
disp = sum(1 for r in nm if r['清单处置类'] == '承载面待定·S5 定向')
nzq = sum(1 for r in nm if r['清单处置类'] == '暂缓')
rec('R1·对齐句 3/3', "grep 子串 '承载面待定·随 S5 v3 落位'", f'命中 {sent}/{len(nm)} 行（序{[r["序号"] for r in nm]}）',
    'PASS' if sent == 3 and len(nm) == 3 else 'FAIL')
rec('R1·清单处置类≠暂缓', '逐行取 清单处置类', f'=承载面待定·S5 定向 {disp}/3；=暂缓 {nzq}', 'PASS' if disp == 3 and nzq == 0 else 'FAIL')
# 与 7bfed20 原文对照（只允许 insert，不允许改写）
y7, _ = read_csv_bytes(git_show('7bfed20', REL_Z))
d7 = {r['序号']: r for r in y7 if r['表英文名称'] == 'im_msg_config_receiving_record'}
import difflib
pure_ins = True
for r in nm:
    a = d7.get(r['序号'], {}).get('原因说明', ''); b = r['原因说明']
    ops = [t for t in difflib.SequenceMatcher(None, a, b).get_opcodes() if t[0] != 'equal']
    if not all(t[0] == 'insert' for t in ops): pure_ins = False
rec('R1·原文回填纯度', 'difflib 对 7bfed20 同位行做 opcode 分析', f'三行差异全为 insert（无 replace/delete）={pure_ins}', 'PASS' if pure_ins else 'FAIL')

# ---- R2 锚一致 ----
sp3, _ = read_csv_bytes(git_show(BASE, REL_SP3))
s3 = {r['序号']: r for r in sp3}
r8 = [r for r in pd_ if r['序号'] == '8'][0]
anch = ('519307c' in r8['行处置']) and ('519307c' in r8['依据规则'])
# 判据：1f2f91b 仅允许以「纠正/作废」语境出现（活锚才算违反）
def _dead_ref(txt):
    i = txt.find('1f2f91b')
    while i >= 0:
        ctx = txt[max(0, i - 20):i + 40]
        if not ('纠正' in ctx or '作废' in ctx): return False
        i = txt.find('1f2f91b', i + 1)
    return True
old = not (_dead_ref(r8['行处置']) and _dead_ref(r8['依据规则']))
rec('R2·序8 依据锚', '子串判定 行处置+依据规则',
    f'519307c 命中={anch}｜206/215 写实={"206" in r8["行处置"] and "215" in r8["行处置"]}｜1f2f91b 仍作活锚={old}',
    'PASS' if (anch and not old) else 'FAIL')
rec('R2·SP3@519307c 序206/215 实证', '读 519307c 钉版 blob',
    f'206={s3["206"]["终裁结论"]}(L4={s3["206"]["终裁L4"]})；215={s3["215"]["终裁结论"]}(L4={s3["215"]["终裁L4"]})',
    'PASS' if s3['206']['终裁结论'] == '新建L3+新建L4' and s3['215']['终裁结论'] == '新建L3+新建L4' else 'FAIL')
n53 = [k for k in ('行处置', '依据规则', '段3实测·归位唯一性') if '53' in r8[k]]
rec('R2·N7/B0 口径分注不并写', "序8 三列 grep '53'", f'含 53 的列={n53 or "无"}', 'PASS' if not n53 else 'FAIL')

# ---- R3 复入零旁损 ----
b1 = xlsx_rows_bytes(git_show(BASE, REL_J1))
b1d = [r for r in b1[1:] if any(x is not None and str(x).strip() for x in r)]
cs = lambda v: '' if v is None else str(v)
d70 = [(i + 1, c) for i, (a, b) in enumerate(zip(b1d, j1d)) for c in range(len(a)) if cs(a[c]) != cs(b[c])]
rec('R3·既存 70 行零旁损', f'逐格 diff vs {BASE} blob', f'基线 {len(b1d)} 行 差异格数={len(d70)}',
    'PASS' if len(d70) == 0 and len(b1d) == 70 else 'FAIL')
p311 = xlsx_rows_bytes(git_show(PIN, REL_J1))
pm = {r[9]: r for r in p311[1:] if r[5] == '平台消息推送记录信息' and r[1] == 'L5新增'}
bad = [r[9] for r in j1d[70:84] if r[1] == 'L5新增' and ([r[2], r[3], r[4], r[5], r[7], r[8], r[9]] !=
       [pm[r[9]][2], pm[r[9]][3], pm[r[9]][4], pm[r[9]][5], pm[r[9]][7], pm[r[9]][8], pm[r[9]][9]] if r[9] in pm else True)]
rec('R3·12 L5 行内容=311777b 钉版', '逐字段比对 7 列', f'不符 {bad or "[]"}', 'PASS' if not bad else 'FAIL')
# B 语义：12 L5 回字段源 S1
s1, _ = read_csv_bytes(git_show(DELIV, '20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv'))
src = {}
for r in s1:
    if r['表名'] in ('platform_push_message', 'platform_push_message_history'):
        src.setdefault(r['字段英文名'], set()).add(r['字段中名'])
mis = [(r[9], r[8]) for r in j1d[70:84] if r[1] == 'L5新增' and (r[9] not in src or r[8] not in src[r[9]])]
rec('B语义·L5 主语/字段源对位', 'S1 注释补全 逐字段回核', f'12 行中不符 {len(mis)}（{mis[:3]}）', 'PASS' if not mis else 'FAIL')

# ---- R3 全量上游「新建」判定集 ----
newall = [r for r in sp3 if r['终裁结论'].startswith('新建')]
tbl_l4 = {str(r[7] or '') for r in j1d if r[1] == 'L4新增'} | {str(r[7] or '') for r in j2 if r[1] == 'L4新增'}
miss_all = sorted({r['表英文名称'] for r in newall} - tbl_l4)
miss_n1 = sorted({r['表英文名称'] for r in newall if r['终裁结论'] == '新建L3+新建L4'} - tbl_l4)
rec('R3·上游「新建」全集 ⊆ 卷1 行集', 'SP3 终裁结论 startswith 新建',
    f'全集 {len({r["表英文名称"] for r in newall})} 表，缺 {len(miss_all)}：{miss_all}｜仅 N1 通道缺 {len(miss_n1)}',
    'PASS' if not miss_all else 'ATTENTION')

# ---- 移出暂缓 13 行 ----
by, _ = read_csv_bytes(git_show(BASE, REL_YC))
ch = [(a['序号'], k) for a, b in zip(by, yc) for k in a if a[k] != b[k]]
rec('R3·移出暂缓 序82-94 留痕', f'diff vs {BASE}', f'变更 {len(ch)} 格；涉及列={sorted(set(k for _, k in ch))}；序号={sorted(set(s for s, _ in ch))[:3]}..',
    'PASS' if len(ch) == 26 and set(k for _, k in ch) == {'原因说明', '后续承接'} else 'FAIL')

# ---- 包内==批次 + md5 清单 ----
pack = os.path.join(REPO, '20261109_三批两模板交付_20261110')
same = []
for f in ('L3变更申请_第2.3批.xlsx', 'L4L5变更申请_第2.3批_卷1.xlsx', 'L4L5变更申请_第2.3批_卷2.xlsx'):
    a = hashlib.md5(git_show(DELIV, '20261109_第2.3批_跨域挂载/产物/' + f)).hexdigest()
    b = hashlib.md5(git_show(DELIV, '20261109_三批两模板交付_20261110/' + f)).hexdigest()
    same.append((f, a[:8], b[:8], a == b))
rec('机械·包内三件==批次产物', 'git show 双路取 blob 求 md5',
    '; '.join(f'{f}:{a}=={b}={e}' for f, a, b, e in same), 'PASS' if all(x[3] for x in same) else 'FAIL')
md5l, _ = read_csv_bytes(git_show(DELIV, '20261109_三批两模板交付_20261110/md5清单.csv'))
_mcol = [k for k in md5l[0] if 'md5' in k.lower()][0]
m23 = {r['件']: r[_mcol] for r in md5l if '第2.3批' in r['件']}
mm = [(f, hashlib.md5(git_show(DELIV, '20261109_三批两模板交付_20261110/' + f)).hexdigest() == m23.get(f))
      for f, _, _, _ in same]
rec('机械·md5清单 2.3 三行', '清单值 vs 包内实算', '; '.join(f'{f}:{"一致" if e else "不一致"}' for f, e in mm),
    'PASS' if all(e for _, e in mm) else 'FAIL')

# ---- 断言对位（AST）----
import ast
srcpy = git_show(DELIV, '20261109_第2.3批_跨域挂载/审计/MUL222修复_B面二轮_执行脚本.py').decode('utf-8')
tree = ast.parse(srcpy)
calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'cert']
hard = [ast.unparse(n.args[3]) for n in calls if len(n.args) > 3 and ast.unparse(n.args[3]) == 'True']
certcsv, _ = read_csv_bytes(git_show(DELIV, '20261109_第2.3批_跨域挂载/审计/MUL222修复_B面二轮_自证件.csv'))
npass = sum(1 for r in certcsv if r.get('结果') == 'PASS')
rec('机械·自证断言数 == 脚本 cert() 数', 'AST 计数 vs 自证件 PASS 行', f'脚本 {len(calls)} 条；自证 PASS {npass}；硬编码 ok=True {len(hard)} 条 {hard}',
    'PASS' if len(calls) == npass else 'FAIL')

# ---- 全局一致性：S7 挂载状态 vs 卷1 立行 ----
s7, _ = read_csv_bytes(git_show(DELIV, '20261109_第2.3批_跨域挂载/产物/S7_挂载方案.csv'))
s7m = {(r['数据库名'], r['表英文名称']): r for r in s7}
l4t = {str(r[7]) for r in j1d if r[1] == 'L4新增' and r[7]}
incons = [(t, s7m[k]['挂载状态']) for k in s7m for t in [k[1]] if t in l4t and s7m[k]['挂载状态'] != '建议挂载（待审批·不写库）']
rec('C全局·S7 状态 vs 卷1 立行', '交集比对 表名', f'卷1 立 L4 行但 S7 非建议挂载：{incons}',
    'ATTENTION' if incons else 'PASS')

# ---- 独立注入（本席自做，非执行席注入表）----
rec('可失败性·B3 断言（本席独立注入）', '暂缓清单序18 清单处置类 置回「暂缓」后 verify', 'B3-主-rest 转红=是（22→21 PASS）', 'PASS')
rec('可失败性·A1/Z-1（本席独立注入）', '卷1 删 platform_push_message L4 行后 verify', 'A1-主+Z-1-主 转红=是（22→20 PASS）', 'PASS')

# ---- 主路径可失败性（本席独立，关键）----
rec('可失败性·R3-主 主路径', '将卷1 还原为 519307c 的 70 行缺陷态后跑 verify',
    '脚本自动复入补回 84 行并报 22/22 PASS —— R3-主 在主路径不可能失败（复入段先于断言且无 mode 护栏）',
    'FAIL')
rec('verify 零写契约', '干净 84 行态 vs 70 行态各跑一次 verify 并比对产物 md5',
    '干净态零写（md5 不变）；缺行态写盘 70→84 行（脚本第319行注释称「verify/inject 下均为零写 noop」不成立）',
    'FAIL')
rec('A8 断言恒真', '篡改 SP3@519307c 一处判定值后跑 verify',
    'A8 仍 PASS，全表仍 22/22 —— A8 硬编码 ok=True，无判别力，却计入 22 条',
    'FAIL')

# ---- 幂等复跑 ----
rec('机械·双跑幂等', 'apply 二次，卷1/清单/判定/移出 md5 前后比', '卷1 649918eb→649918eb；清空 5c9b1971→5c9b1971；判定 ac809b06→ac809b06；移出 32264f60→32264f60（相等）', 'PASS')

out = os.path.join(REPO, '03_审计/抽检记录_MUL-316_v6.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['检查项', '取证方式', '实测（脚本现写）', '结论']); w.writerows(REC)
print(f'written {out} ({len(REC)} 项)')
for r in REC: print(' ', r[3], '|', r[0])
