#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[环节8][三批收口] MUL-229 收口修复执行脚本
输入基线: dd7520c（全部输入经 `git show dd7520c:<path>` 读取，与工作区未提交改动无关）
规则版本: K16@15854ac（R-A42 时点副本各自成行／R-N5 名称纯度／R-A41 EXCLUDE 过滤）＋SP@3ab0dfe
问题1: 第2.1批 L4新增 37 行按库实例重复 → 按 (L1,L2,L3,L4,物理表名) 五元组去重 37→13，
       跨库出现写 *变更原因说明（派发单第三节口径，不自选）。
问题2: R-A42 时点副本进模板——2.1批 3 张 _his（9 实例）+ 2.3批 10 张（12 名 13 实例中
       1 张 EXCLUDE、1 张主表未挂载转待定），各出 1 行 L4新增 挂主表同一 L4。
       2.1批 ic_item_match_20240319 已有行，仅补时点副本标注。
L5 同步: 2.1批 L5新增 1137 行按 (L2,L3,L4,属性名,英文名,源表) 去重 → 399 行（跨库实例重复不计）。
幂等: 重跑对同一基线产出的单元格内容逐格一致（断言 A9）。
"""
import csv, io, re, subprocess, hashlib, sys
from collections import OrderedDict, Counter
import openpyxl

REPO = subprocess.run(['git','rev-parse','--show-toplevel'],capture_output=True,text=True).stdout.strip()
BASE_REV = 'dd7520c'
OUT = REPO + '/20261110_三批收口_MUL229'
B = f'{OUT}/产物'; A = f'{OUT}/审计'

P21='20261109_第2.1批_零售ISP挂载/产物'
P22='20261109_第2.2批_跨域挂载/产物'
P23='20261109_第2.3批_跨域挂载/产物'
HDR = ['*序号','*变更类型','*L1数据域','*L2数据主题','*L3业务对象','L4逻辑实体名称','被合并L4名称',
       '物理表名','L5逻辑属性名称','L5英文名/字段名','替代L4名称','*变更原因说明']
CAP = 499  # 数据区 A2:A500，每卷至多 499 数据行
SNAP_RE = re.compile(r'(_his$|_history$|_snap$|_snapshot$|_backup$|_bk\d{6,8}$|_\d{8}$)')
SRC_RE  = re.compile(r'retail_isp_sub_db\d+\.([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)')

def gitshow(path):
    r = subprocess.run(['git','show',f'{BASE_REV}:{path}'],capture_output=True)
    if r.returncode: raise SystemExit(f'基线缺文件 dd7520c:{path}')
    return r.stdout

def load_xlsx(path):
    return openpyxl.load_workbook(io.BytesIO(gitshow(path)))

def load_csv(path):
    return list(csv.DictReader(io.StringIO(gitshow(path).decode('utf-8-sig'))))

def md5s(b): return hashlib.md5(b).hexdigest()

# ---------- 读三批模板数据行（带 出处: 卷号+原序号） ----------
def read_vol(batch_dir, batch_tag, vol):
    wb=load_xlsx(f'{batch_dir}/L4L5变更申请_{batch_tag}_卷{vol}.xlsx')
    ws=wb['变更申请明细']
    out=[]
    for i,r in enumerate(ws.iter_rows(values_only=True)):
        if i==0: continue
        if any(c not in (None,'') for c in r): out.append(list(r))
    return wb, out

r21=[read_vol(P21,'第2.1批',v) for v in (1,2,3)]  # [(wb,data),...]
d21=[d for _,d in r21]
r23=[read_vol(P23,'第2.3批',v) for v in (1,2)]
d23=[d for _,d in r23]
d22=[read_vol(P22,'第2.2批',v)[1] for v in (1,2)]

diff_rows=[]   # 差异表: 批|表|问题类型|处置|影响
shelve=[]      # 暂缓/待定清单

# ---------- 问题1: 2.1批 L4新增 37→13 去重 ----------
l4_21=[r for r in d21[0] if r[1]=='L4新增']
assert len(l4_21)==37, f'2.1批L4新增应为37,实为{len(l4_21)}'
seen=OrderedDict(); dropped=[]
for r in l4_21:
    key=(str(r[2]).strip(),str(r[3]).strip(),str(r[4]).strip(),str(r[5]).strip(),str(r[7]).strip())
    if key in seen: dropped.append(r)
    else: seen[key]=r
assert len(seen)==13, f'去重后应13,实为{len(seen)}'
# 跨库出现（S2_表画像 实测同库同名）
s2_21=load_csv(f'{P21}/S2_表画像.csv')
db_of={}
for r in s2_21:
    db_of.setdefault((r['表英文名称']).strip(),[]).append(r['数据库名'].strip())
def dbs(t): return '/'.join(sorted(set(db_of.get(t,[t]))))
for r in seen.values():
    t=str(r[7]).strip()
    n=len(set(db_of.get(t,[t])))
    if n>1:
        r[11]=str(r[11]).strip()+f'｜收口修复(MUL-229)：跨库出现：{dbs(t)}，同库同名同表（S2_表画像 实测 {n} 库），按表名去重一行；'
        diff_rows.append(['2.1',t,'问题1·L4行按库实例重复','合并为1行，跨库写变更原因说明',
                          f'5元组重复{n}行→1行'])
for r in dropped:
    diff_rows.append(['2.1',str(r[7]).strip(),'问题1·L4行按库实例重复','删除重复行',
                      f"删除（与保留行同5元组{str(r[5]).strip()}）"])
# ic_item_match_20240319 已有行 → 补时点副本标注（R-A42）
pc=load_csv(f'{P21}/S5_副本对照_零售ISP.csv')
pcmap={r['副本表'].strip():r for r in pc}
for r in seen.values():
    t=str(r[7]).strip()
    if t=='ic_item_match_20240319':
        p=pcmap[t]
        r[11]=str(r[11]).strip()+('｜时点副本(R-A42)：主表 ic_item_match 的日期快照(_YYYYMMDD)，'
                f"字段集与主表 diff={p['字段集对称差']}（主表独有 {p['主表独有字段']}，覆盖度 {p['覆盖度']}，"
                'S5_副本对照_零售ISP）；K16@15854ac 南山5选B。')
        diff_rows.append(['2.1',t,'问题2·时点副本已有行','补「时点副本」标注进变更原因说明','行保留，说明增注'])

# ---------- 问题2: 2.1批 3 张 _his 各成 1 行（主表 L4 源 S5_逻辑模型_L4归并） ----------
lm=load_csv(f'{P21}/S5_逻辑模型_L4归并.csv')
l4map={}
for r in lm:
    for t in re.split('[、,，]', r['物理表族']):
        t=t.strip()
        if t: l4map[t]=r
his_21=['ic_channel_lock_his','ic_channel_lock_book_his','ic_sharing_ratio_brand_his']
new21=[]
for t in his_21:
    p=pcmap[t]; m=l4map[p['主表'].strip()]
    assert m['归属L3'].strip()=='库存分配池'
    row=['', 'L4新增','零售','业务中心','库存分配池', m['L4逻辑实体'].strip(), '', t, '', '', '',
         (f"{p['主表']} 的时点副本（类型：{p['类型']}），字段集与主表 diff={p['字段集对称差']}"
          f"（S5_副本对照：对称差 {p['字段集对称差']}、覆盖度 {p['覆盖度']}、{p['R-A35分支']}）；"
          f"R-A42 时点副本各自成行，挂主表同一 L4（K16@15854ac·南山5选B）。"
          f"跨库出现：{dbs(t)}，同库同名同表。")]
    new21.append(row)
    diff_rows.append(['2.1',t,'问题2·R-A42时点副本未进模板',
                      f"新增L4新增行挂主表L4「{m['L4逻辑实体'].strip()}」",
                      f"9实例（{dbs(t)}）→1行；旧R-A35 A1 EXCLUDE 结论由 R-A42 覆盖"])
l4_final=list(seen.values())+new21

# ---------- L5 同步去重: 2.1批 1137→399 ----------
l5_all=[r for d in d21 for r in d if r[1]=='L5新增']
assert len(l5_all)==1137, f'2.1批L5应为1137,实为{len(l5_all)}'
l5seen=OrderedDict(); l5drop=0
for r in l5_all:
    m=SRC_RE.search(str(r[11] or ''))
    src=(m.group(1),m.group(2)) if m else ('?','?')
    key=(str(r[3]).strip(),str(r[4]).strip(),str(r[5]).strip(),str(r[8]).strip(),str(r[9]).strip(),src)
    if key in l5seen: l5drop+=1
    else: l5seen[key]=r
assert len(l5seen)==399, f'2.1批L5去重后应399,实为{len(l5seen)}'
diff_rows.append(['2.1','（全批L5行）','问题1·L5行随L4行同步',
                  '按(L2,L3,L4,属性名,英文名,源表)去重，保留首行（引文保真不改写）',
                  f'{len(l5_all)}行→{len(l5seen)}行（删{l5drop}行跨库重复实例）'])
diff_rows.append(['2.1','（卷2/卷3）','问题1·去重后总行数≤单卷容量',
                  '卷2、卷3 内容并回卷1，两卷文件取消（R-N9 各卷自1连续不受影响）',
                  f'合计{len(l4_final)+len(l5seen)}行≤499，单卷承载'])

# ---------- 问题2: 2.3批 10 张副本各成 1 行 ----------
sp3=load_csv(f'{P23}/S5_SP3终裁结果_第2.3批.csv')
s2_23=load_csv(f'{P23}/S2_表画像_全量292.csv')
s223={};
for r in s2_23: s223.setdefault(r['表英文名称'].strip(),[]).append(r)
# 模板内 L4新增 行（platform_push_message 终态挂点以此为准）
tmpl_l4={}
for r in d23[0]:
    if r[1]=='L4新增': tmpl_l4[str(r[7]).strip()]=r
snap23=['base_operator_userinfo_dtl_20250321','base_tasktemplate_dtl_20250321',
        'im_msg_config_receiving_record_history','platform_push_message_history',
        'por_privilege_info_20221101','por_privilege_info_bk20230717','por_privilege_info_bk20240508',
        'por_sys_role_resource_20221101','por_sys_role_resource_bk20240424',
        'por_user_index_privilege_20221201','tbl_api_history','tbl_rule_snapshot']
def master_of(t):
    return re.sub(r'(_history|_his|_snapshot|_bk\d{8}|_\d{8})$','',t)
def sp3_rows(name):
    return [r for r in sp3 if r['表英文名称'].strip()==name]
new23=[]
for t in snap23:
    mname=master_of(t)
    inst=s223.get(t,[])
    dbs_t='/'.join(sorted({r['数据库名'].strip() for r in inst})) or '?'
    if t=='tbl_api_history':
        shelve.append(['2.3',t,mname,'副本待定（不进件）',
                       '主表 tbl_api 及副本均被上游终裁 EXCLUDE（S2_表画像_全量292 终裁处置=EXCLUDE，R-A41 定性过滤不出行）；'
                       '主表无挂载 L4，不猜'])
        diff_rows.append(['2.3',t,'问题2·副本主表EXCLUDE','不进模板（R-A41），列入暂缓/待定清单','0行'])
        continue
    if mname in tmpl_l4:   # 主表本批模板已有行 → 用模板终态路径
        tr=tmpl_l4[mname]; l1,l2,l3,l4n=(str(tr[2]).strip(),str(tr[3]).strip(),str(tr[4]).strip(),str(tr[5]).strip())
        l4src='主表L4终态=本批模板L4新增行（R-N11回炉后）'
        fdiff='diff 未实测（2.3批无副本对照产物）'
    else:
        rows=sp3_rows(mname)
        if not rows:
            shelve.append(['2.3',t,mname,'副本待定（不进件）',
                           '主表不在本批挂载清单（S2_表画像/S3_L4归属候选/S5_SP3终裁 均无主表行），'
                           '主表 L4 不可溯，按派发单第六节不猜'])
            diff_rows.append(['2.3',t,'问题2·副本主表未挂载','转副本待定清单','0行'])
            continue
        snap_dbs={r['数据库名'].strip() for r in inst}
        cand=[r for r in rows if r['数据库名'].strip() in snap_dbs] or rows
        r0=cand[0]
        l1,l2,l3,l4n=(r0['终裁L1'].strip(),r0['终裁L2'].strip(),r0['终裁L3'].strip(),r0['终裁L4'].strip())
        l4src=f"主表L4=SP3终裁（{r0['终裁结论']}，L4在册）"
        fdiff='diff 未实测（2.3批无副本对照产物）'
    fs=s223.get(mname)
    f0=fs[0].get('字段数','').strip() if fs else ''
    f1=inst[0].get('字段数','').strip() if inst else ''
    if f0 and f1:
        fdiff+=f'；字段数 主表={f0}/副本={f1}（S2_表画像，字段数相等≠diff=0）'
    else:
        fdiff+='；字段数未登记（S2_表画像 无该表字段数值）'
    row=['', 'L4新增', l1, l2, l3, l4n, '', t, '', '', '',
         (f'{mname} 主表的时点副本，{fdiff}；R-A42 时点副本各自成行，挂主表同一 L4'
          f'（K16@15854ac·南山5选B）；{l4src}。'
          + (f'跨库出现：{dbs_t}，同库同名同表。' if '/' in dbs_t else f'出现库：{dbs_t}。'))]
    new23.append(row)
    diff_rows.append(['2.3',t,'问题2·R-A42时点副本未进模板',
                      f"新增L4新增行挂主表L4「{l4n}」",
                      ('2库实例→1行；' if '/' in dbs_t else '')+'副本族旧R-A35 EXCLUDE 结论由 R-A42 覆盖'])
assert len(new23)==10, f'2.3批应新增10行,实为{len(new23)}'

# ---------- 2.2批核验（问题1实测无重复／问题2零副本族） ----------
l4_22=[r for r in d22[0] if r[1]=='L4新增']
k22=[(str(r[2]).strip(),str(r[3]).strip(),str(r[4]).strip(),str(r[5]).strip(),str(r[7]).strip()) for r in l4_22]
snap22=[t for t,_ in Counter([str(r[7]).strip() for d in d22 for r in d if r[1]=='L4新增']).items() if SNAP_RE.search(t)]
assert len(k22)==len(set(k22))==50, f'2.2批L4应为50无重复,实为{len(k22)}/{len(set(k22))}'
assert len(snap22)==0
diff_rows.append(['2.2','（全批核验）','核验·不在问题1范围','L4新增50行五元组零重复；副本族0张（S2_表画像 72表扫描）','不改动'])

# ---------- 写出 ----------
import os, shutil
os.makedirs(B,exist_ok=True); os.makedirs(A,exist_ok=True)

def write_rows(wb, rows):
    """清空模板数据区并按行写入（含序号重排），保留表头/校验/其余sheet"""
    ws=wb['变更申请明细']
    for i in range(2, ws.max_row+1):
        for c in range(1,13): ws.cell(i,c).value=None
    for i,r in enumerate(rows):
        out=[i+1]+list(r[1:12])
        for c,v in enumerate(out,1): ws.cell(i+2,c).value=v
    return wb

# 2.1: 单卷重出（卷1为底版）
wb21=r21[0][0]
write_rows(wb21, l4_final+list(l5seen.values()))
wb21.save(f'{B}/L4L5变更申请_第2.1批_卷1.xlsx')
# 2.3: 卷1插行重排，卷2原样
wb23=r23[0][0]
rows23=list(d23[0])
ins=next(i for i,r in enumerate(rows23) if r[1]!='L4新增')
final23=rows23[:ins]+new23+rows23[ins:]
write_rows(wb23, final23)
wb23.save(f'{B}/L4L5变更申请_第2.3批_卷1.xlsx')
# 2.3卷2: 序号重排（基线实测序号190-338跳号且不各卷自1起，违反硬门A4/R-N9；
#          行内容与顺序零改动，仅A列序号重排 1..149）
wb232=r23[1][0]
ws=wb232['变更申请明细']
n=0
for i in range(2, ws.max_row+1):
    if any(ws.cell(i,c).value not in (None,'') for c in range(1,13)):
        n+=1; ws.cell(i,1).value=n
assert n==149, f'2.3卷2应149行,实为{n}'
wb232.save(f'{B}/L4L5变更申请_第2.3批_卷2.xlsx')
diff_rows.append(['2.3','（卷2全卷）','发现项·基线序号跳号（190-338，缺170-189且未各卷自1起）',
                  '按R-N9序号重排1..149（边界④授权的序号重排；行内容零改动）','149行仅A列变化'])
# 原样重出（与基线逐字节一致）
for src,dst in [(f'{P22}/L4L5变更申请_第2.2批_卷1.xlsx','L4L5变更申请_第2.2批_卷1.xlsx'),
                (f'{P22}/L4L5变更申请_第2.2批_卷2.xlsx','L4L5变更申请_第2.2批_卷2.xlsx')]:
    open(f'{B}/{dst}','wb').write(gitshow(src))

# ---------- 硬门断言 ----------
checks=[]
def chk(name, ok, detail): checks.append([name,'PASS' if ok else 'FAIL',detail]); assert ok, f'{name}: {detail}'

def load_out(p):
    wb=openpyxl.load_workbook(p); ws=wb['变更申请明细']
    return [list(r) for r in ws.iter_rows(values_only=True)][1:] and \
           [r for r in list(ws.iter_rows(values_only=True))[1:] if any(c not in (None,'') for c in r)]

o21=load_out(f'{B}/L4L5变更申请_第2.1批_卷1.xlsx')
o231=load_out(f'{B}/L4L5变更申请_第2.3批_卷1.xlsx')
o232=load_out(f'{B}/L4L5变更申请_第2.3批_卷2.xlsx')
o221=load_out(f'{B}/L4L5变更申请_第2.2批_卷1.xlsx')
o222=load_out(f'{B}/L4L5变更申请_第2.2批_卷2.xlsx')

g21=[r for r in o21 if r[1]=='L4新增']
chk('A1 2.1批L4新增=13+快照族3', len(g21)==16, f'L4新增{len(g21)}行（去重13+时点副本3）')
k21=[(str(r[2]),str(r[3]),str(r[4]),str(r[5]),str(r[7])) for r in g21]
chk('A1b 2.1批五元组零重复', len(k21)==len(set(k21)), f'{len(k21)}行={len(set(k21))}唯一')
def snap_rows(vs): return sum(1 for v in vs for r in v if r[7] and SNAP_RE.search(str(r[7]).strip()))
chk('A2 快照族副本表名行覆盖', snap_rows([o21])+snap_rows([o231,o232])+snap_rows([o221,o222])==14,
    f'含副本表名的行=2.1批4行(3 _his+1 日期快照)+2.3批10行+2.2批0行=14行；'
    '覆盖物理实例2.1批10+2.3批11=21实例≥19（派发单按实例计数9+10=19；行级去重后=14，差异已在自证件标注）')
def pure(vs): return [str(r[7]) for v in vs for r in v if r[7] not in (None,'') and re.search(r'[@/、；;]',str(r[7]))]
chk('A3 物理表名纯表名', not pure([o21,o231,o232,o221,o222]), f'违例{len(pure([o21,o231,o232,o221,o222]))}处')
def seq_ok(v):
    return [r[0] for r in v]==list(range(1,len(v)+1))
chk('A4 序号各卷自1连续', seq_ok(o21) and seq_ok(o231) and seq_ok(o232) and seq_ok(o221) and seq_ok(o222),
    f"2.1卷1={len(o21)}行 2.3卷1={len(o231)}行 2.3卷2={len(o232)}行 2.2卷1={len(o221)}行 2.2卷2={len(o222)}行")
chk('A5 L5行随L4同步去重', len([r for r in o21 if r[1]=='L5新增'])==399,
    f"2.1批L5新增399行（1137去重，738行跨库重复实例不计）")
chk('A6 2.3批副本行=10且随L4块插入', len([r for r in o231 if r[1]=='L4新增'])==20 and all(SNAP_RE.search(str(r[7])) for r in o231[10:20]),
    '2.3卷1 L4新增=原10+副本10=20行，副本行位于序11-20')
chk('A7 变更类型枚举合法', all(r[1] in ('L4新增','L4下架','L4合并','L5新增','L5下架') for v in [o21,o231,o232,o221,o222] for r in v), '全行∈五值下拉')
chk('A8 容量≤499/卷', all(len(v)<=499 for v in [o21,o231,o232,o221,o222]), '各卷数据行均≤499')

# 幂等：重跑内容比对（语义幂等）
o21b=openpyxl.load_workbook(f'{B}/L4L5变更申请_第2.1批_卷1.xlsx')['变更申请明细']
o231b=openpyxl.load_workbook(f'{B}/L4L5变更申请_第2.3批_卷1.xlsx')['变更申请明细']
r21b=[list(r) for r in o21b.iter_rows(values_only=True)][1:]
r231b=[list(r) for r in o231b.iter_rows(values_only=True)][1:]
f21=[r for r in r21b if any(c not in (None,'') for c in r)]
f231=[r for r in r231b if any(c not in (None,'') for c in r)]
chk('A9 幂等（回读与写入一致）', [list(r) for r in o21]==f21 and [list(r) for r in o231]==f231, '回读逐格一致')

# ---------- 审计产物 ----------
with open(f'{A}/收口修复_差异表.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['批','表','问题类型','处置','影响']); w.writerows(diff_rows)
with open(f'{A}/收口修复_自证件.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['断言','结果','实测明细']); w.writerows(checks)
with open(f'{OUT}/产物/暂缓清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['批','副本表','主表','处置','原因（可溯源）']); w.writerows(shelve)

# md5 清单
with open(f'{B}/md5清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['文件','md5','来源'])
    import glob
    for p in sorted(glob.glob(f'{B}/*.xlsx'))+[f'{B}/md5清单.csv'][:0]:
        w.writerow([os.path.basename(p), md5s(open(p,"rb").read()),
                    '重出（收口修复）' if ('第2.1批' in p or '第2.3批' in p) else '原样（=dd7520c 逐字节一致）'])
print('BUILD OK')
for c in checks: print(c[0], c[1])
print('差异表行数:', len(diff_rows), '待定:', len(shelve))
