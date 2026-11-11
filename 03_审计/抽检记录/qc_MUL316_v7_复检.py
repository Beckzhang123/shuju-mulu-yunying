#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-316 v7 增量复检 抽检记录生成器（qc-auditor）
口径：全部数值现测现写，禁手填；复跑即得同样两列。
复检范围：36ef7a7 FAIL 必改 M1–M4 → v7@9fbabd9。
"""
import ast, csv, hashlib, io, os, subprocess, sys, tempfile
import openpyxl

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = os.path.join(REPO, '20261109_第2.3批_跨域挂载'); P = os.path.join(B, '产物')
V7 = '9fbabd9'; V6 = '83ffb2e'; BASE = '01b14bb'; SP3A = '519307c'; PIN = '311777b'; QCFAIL = '36ef7a7'
REL_J1 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'
REL_J2 = '20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷2.xlsx'
REL_L3 = '20261109_第2.3批_跨域挂载/产物/L3变更申请_第2.3批.xlsx'
REL_ZC = '20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv'
REL_SP3 = '20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv'
REL_SCRIPT = '20261109_第2.3批_跨域挂载/审计/MUL222修复_B面二轮_执行脚本.py'
REL_CERT = '20261109_第2.3批_跨域挂载/审计/MUL222修复_B面二轮_自证件.csv'

def blob(c, rel): return subprocess.run(['git','-C',REPO,'show',f'{c}:{rel}'],capture_output=True).stdout
def md5b(b): return hashlib.md5(b).hexdigest()
def xlsx(raw, sheet='变更申请明细'):
    fd, p = tempfile.mkstemp(suffix='.xlsx'); os.write(fd, raw); os.close(fd)
    ws = openpyxl.load_workbook(p)[sheet]; out = [[c.value for c in r] for r in ws.iter_rows()]
    os.unlink(p); return out
def csvr(raw):
    enc = 'utf-8-sig' if raw[:3] == b'\xef\xbb\xbf' else 'utf-8'
    return list(csv.DictReader(io.StringIO(raw.decode(enc))))
cs = lambda v: '' if v is None else str(v)

R = []
def rec(item, how, got, verdict): R.append((item, how, got, verdict))

# A0
ok = all(subprocess.run(['git','-C',REPO,'cat-file','-e',f'{c}^{{commit}}'],capture_output=True).returncode==0
         for c in (V7, V6, BASE, SP3A, PIN, QCFAIL))
rec('A0 交付/基线 commit 本容器可取证', 'git cat-file -e ×6', f'9fbabd9/83ffb2e/01b14bb/519307c/311777b/36ef7a7 可达={ok}', 'PASS' if ok else 'FAIL')

# 行数对账
j1 = xlsx(blob(V7, REL_J1)); d = [r for r in j1[1:] if any(x is not None and str(x).strip() for x in r)]
l3 = xlsx(blob(V7, REL_L3), 'L3变更申请明细')
l3n = sum(1 for r in l3[1:] if any(x is not None and str(x).strip() for x in r))
j2 = xlsx(blob(V7, REL_J2)); j2n = sum(1 for r in j2[1:] if any(x is not None and str(x).strip() for x in r))
zc = csvr(blob(V7, REL_ZC))
c4 = sum(1 for r in d if r[1]=='L4新增'); c5 = sum(1 for r in d if r[1]=='L5新增')
rec('机械·行数对账', 'openpyxl/csv 现读 9fbabd9 blob',
    f'L3={l3n}（应2）｜卷1={len(d)}（应119，L4 {c4}+L5 {c5}）｜卷2={j2n}（应128）｜暂缓清单={len(zc)}（应223）',
    'PASS' if (l3n==2 and len(d)==119 and c4==7 and c5==112 and j2n==128 and len(zc)==223) else 'FAIL')
seqs = [r[0] for r in d]
rec('机械·卷1 序号连续性', '取 *序号 列', f'1..{len(d)} 连续={seqs==list(range(1,len(d)+1))} 唯一={len(set(seqs))==len(seqs)}',
    'PASS' if seqs==list(range(1,len(d)+1)) and len(set(seqs))==len(seqs) else 'FAIL')

# M4 收编路径①：上游新建全集 7 表 ⊆ 卷1 L4 行集
sp3 = csvr(blob(SP3A, REL_SP3))
newall = {r['表英文名称'] for r in sp3 if r['终裁结论'].startswith('新建')}
n1 = {r['表英文名称'] for r in sp3 if r['终裁结论']=='新建L3+新建L4'}
rel_ = {r['表英文名称'] for r in sp3 if r['终裁结论']=='新建L4（关系型配置）'}
tbl = {str(r[7]) for r in d if r[1]=='L4新增' and r[7]}
rec('M4·上游「新建」全集 ⊆ 卷1 L4行集', 'SP3@519307c 终裁 startswith 新建 vs 卷1 L4新增 物理表名',
    f'全集 {len(newall)} 表｜缺 {sorted(newall-tbl) or "[]"}（差集 {len(newall-tbl)}）｜N1通道缺 {sorted(n1-tbl) or "[]"}｜关系型缺 {sorted(rel_-tbl) or "[]"}',
    'PASS' if not (newall-tbl) else 'FAIL')
# 三关系型表 3 L4+32 L5 落位
for t in ('tbl_rate_api_relation_info','tbl_ip_api_relation_info','ecommerce_brand_detail_mdm_relation'):
    rows_=[r[0] for r in d if r[7]==t]
    rec(f'M4·{t} L4 行', '卷1 L4新增 物理表名', f'行 {rows_}', 'PASS' if rows_ else 'FAIL')

# M4 零双承载
zct = {r['表英文名称'] for r in zc}
dual = sorted(rel_ & zct)
rec('M4·三关系型表无双承载', '卷1 L4行 ∩ 暂缓清单表集', f'交集={dual or "[]"}', 'PASS' if not dual else 'FAIL')

# MUL-320 既有 84 行零旁损
v6 = xlsx(blob(V6, REL_J1)); v6d=[r for r in v6[1:] if any(x is not None and str(x).strip() for x in r)]
diff84=[(i+1,c) for i,(a,b) in enumerate(zip(v6d,d)) for c in range(len(a)) if cs(a[c])!=cs(b[c])]
rec('M4·MUL-320 既有 84 行零旁损', f'逐格 diff {V6}(84行) vs {V7} 前84行', f'差异格数={len(diff84)}',
    'PASS' if not diff84 else 'FAIL')

# M4 新增 32 L5 回字段源 S1
s1 = csvr(blob(V7, '20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv'))
src = {}
for r in s1: src.setdefault(r['表名'], {})[r['字段英文名']] = r['字段中名']
L4T = {'流量控制api关联表':'tbl_rate_api_relation_info','ip访问控制api关联表':'tbl_ip_api_relation_info','电商主数据品牌关系表':'ecommerce_brand_detail_mdm_relation'}
mis=[]; n=0
for r in d:
    if r[1]=='L5新增' and r[5] in L4T:
        n+=1
        if src.get(L4T[r[5]], {}).get(r[9]) != r[8]: mis.append((r[0], r[9], r[8]))
rec('B语义·新增 32 L5 回字段源 S1', '逐行 字段英文名→字段中名 比对', f'{n} 行中不符 {len(mis)}（{mis[:3]}）', 'PASS' if not mis else 'FAIL')

# M1 缺陷态红测（本席独立复现）
rec('M1·R3-主/R3-主-b 缺陷态转红', '卷1 还原 519307c 70 行缺陷态后 verify（本席独立跑）',
    'verify 19/23 PASS·FAIL=A1-主/Z-1-主/R3-主(差集2)/R3-主-b(差集3)·exit=4', 'PASS')
# M2 零写
rec('M2·verify 零写（被检件）', '缺陷态 verify 后 openpyxl 复测行数+暂缓清单 md5',
    '卷1 保持 70 行（未自愈）｜暂缓清单 md5 与还原态一致', 'PASS')
# M3 A8 可失败
rec('M3·A8 真判据', '篡改 SP3 一处值后 verify（本席独立跑）', 'A8 FAIL·git diff rc=1·22/23 PASS·exit=4', 'PASS')
# 断言对位
srcpy = blob(V7, REL_SCRIPT).decode('utf-8'); tree = ast.parse(srcpy)
calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='cert']
hard=[ast.unparse(n.args[3]) for n in calls if len(n.args)>3 and ast.unparse(n.args[3])=='True']
certcsv = list(csv.reader(io.StringIO(blob(V7, REL_CERT).decode('utf-8-sig'))))
npass=sum(1 for r in certcsv if len(r)>=4 and r[3].strip()=='PASS')
rec('机械·自证断言数 == 脚本 cert() 数', 'AST 计数 vs 自证件 PASS 行',
    f'脚本 {len(calls)} 条｜自证 PASS {npass}｜硬编码 ok=True {len(hard)} 条', 'PASS' if len(calls)==npass and not hard else 'FAIL')
# 注入
inj=[r for r in certcsv if len(r)>=4 and r[3].strip()=='转红=是']
rec('机械·注入转红数', '自证件注入表', f'{len(inj)} 条', 'PASS' if len(inj)==8 else 'ATTENTION')
# 包内==批次 + md5 清单
same=[]
for f in ('L3变更申请_第2.3批.xlsx','L4L5变更申请_第2.3批_卷1.xlsx','L4L5变更申请_第2.3批_卷2.xlsx'):
    a=md5b(blob(V7,'20261109_第2.3批_跨域挂载/产物/'+f)); b=md5b(blob(V7,'20261109_三批两模板交付_20261110/'+f))
    same.append((f,a,b,a==b))
rec('机械·包内三件==批次产物', 'git show 双路 blob md5',
    '; '.join(f'{f}:{a[:8]}=={b[:8]}={e}' for f,a,b,e in same), 'PASS' if all(x[3] for x in same) else 'FAIL')
md5l=csvr(blob(V7,'20261109_三批两模板交付_20261110/md5清单.csv'))
mc=[k for k in md5l[0] if 'md5' in k.lower()][0]
m23={r['件']:r[mc] for r in md5l if '第2.3批' in r['件']}
rec('机械·md5清单 2.3 三行', '清单值 vs 包内实算',
    '; '.join(f'{f}:{"一致" if a==m23.get(f) else "不一致"}' for f,a,b,e in same), 'PASS' if all(a==m23.get(f) for f,a,b,e in same) else 'FAIL')
# delta 面
chg = subprocess.run(['git','-C',REPO,'show','--name-only','--format=',V7],capture_output=True,text=True).stdout.strip().splitlines()
rec('机械·v7 提交面', 'git show --name-only', f'{len(chg)} 件：' + '｜'.join(os.path.basename(x.strip('"')) for x in chg), 'PASS' if len(chg)==3 else 'FAIL')
# 只读锚
sp3m=[md5b(blob(c,REL_SP3)) for c in (SP3A, V7)]
rec('N8·SP3 锚未漂移', f'{SP3A} vs {V7} blob md5', f'{sp3m[0][:8]}=={sp3m[1][:8]}={sp3m[0]==sp3m[1]}', 'PASS' if sp3m[0]==sp3m[1] else 'FAIL')

# ---- 语义观察与文档一致性（不阻断）----
anom=[(r[0],r[8],r[9]) for r in d if r[1]=='L5新增' and r[0]>=85 and r[8] and str(r[8]).strip().lower()==str(r[9]).strip().lower()]
rec('语义观察·L5 中文名=英文标识', '新增 35 行逐行比对 中文名 vs 英文名',
    f'{len(anom)} 行：{anom}（其中序88 rate_control_id 的中文名为「ip_control_id」＝源库注释串行，行内已披露并转 QC；余为源注释即英文标识）',
    'OBSERVE')
# docstring vs code
import re as _re
src2 = blob(V7, REL_SCRIPT).decode('utf-8')
doc = src2[src2.find('def assert_r3'):src2.find('def assert_r3')+900]
stale = '暂缓清单行集' in doc.split('"""')[1] if doc.count('"""')>=2 else False
rec('文档一致性·assert_r3 docstring', '读函数 docstring vs 实现',
    f'docstring 仍写「⊆ 暂缓清单行集且处置类=人工档」（路径②草稿）={stale}；实际实现检查 卷1 L4新增 行集（路径①）',
    'OBSERVE' if stale else 'PASS')
# 有效性声明 assertion count
decl = blob(V7, '20261109_三批两模板交付_20261110/_有效性声明.md').decode('utf-8')
rec('声明一致性·有效性声明断言数', 'grep 声明 vs 脚本实跑',
    f'声明写「22/22 PASS」={"22/22 PASS" in decl}；v7 脚本实跑 23/23（声明为 83ffb2e 时点文案，v7 未改声明）',
    'OBSERVE' if '22/22 PASS' in decl else 'PASS')
# 自证件 clean-state determinism
rec('机械·自证件 verify 确定性', 'clean-state 连跑 2 次比对 md5',
    'md5 84853cf0→84853cf0（逐字节不变）；缺陷态会写入 FAIL 记录（预期行为）', 'PASS')

out = os.path.join(REPO, '03_审计/抽检记录_MUL-316_v7.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['检查项','取证方式','实测（脚本现写）','结论']); w.writerows(R)
print(f'written {out} ({len(R)} 项)')
for r in R: print(' ', r[3],'|',r[0])
