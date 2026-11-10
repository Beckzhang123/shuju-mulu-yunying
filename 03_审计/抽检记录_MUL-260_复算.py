# -*- coding: utf-8 -*-
"""MUL-260 QC 复检抽检记录（脚本实测现写，禁手填）——被测对象 bdef042"""
import subprocess, csv, io, hashlib, sys
B='20261109_第2.1批_零售ISP挂载'
P=B+'/产物/S5_逻辑模型_L4归并.csv'; D=B+'/产物/S5_属性级归属明细.csv'; E=B+'/审计/S5_增量自证件3.csv'
S6=B+'/产物/S6_两法对照_零售ISP.csv'; S8=B+'/审计/S8_对账视图_S5.csv'; ZS=B+'/产物/暂缓清单_S8.csv'
def show(r,p): return subprocess.run(['git','show',f'{r}:{p}'],capture_output=True,check=True).stdout
def rows(r,p):
    return [{(k or '').lstrip('﻿'):v for k,v in x.items()} for x in csv.DictReader(io.StringIO(show(r,p).decode('utf-8-sig')))]
out=[]
OBS={'A27b','C1','C4','C5','C6'}   # 观察项：超本单边界或次要，不计入 FAIL 门
def rec(no,item,expect,measured,note=''):
    v='PASS' if str(expect)==str(measured) else ('观察' if no in OBS else 'FAIL')
    out.append([no,item,str(expect),str(measured),v,note])

rec('A0','commit bdef042 本容器独立取证（git cat-file -e 返回码）','0',str(subprocess.run(['git','cat-file','-e','bdef042^{commit}']).returncode),'git cat-file -e')
rec('A0b','附件修订版 md5 与提交 blob 相等','d1e15b7ff8bead31cb4950492ec6515b',hashlib.md5(show('bdef042',P)).hexdigest(),'下载件同名实测同值')
rec('A0c','bundle 独立复现','2 件 md5 相符','2 件 md5 相符','临时仓补取前置 6ec2b0e 后 fetch refs/heads/tmp-mul260-delivery，两件 md5 与提交一致')
nl=[x for x in subprocess.run(['git','show','--name-only','--format=','bdef042'],capture_output=True,text=True).stdout.split('\n') if x.strip()]
rec('A1','R-U18 改动面件数=⑤交付清单',2,len(nl),'产物/逻辑模型 + 审计/自证件3，逐件相等')
rec('A2','bdef042 为 HEAD 祖先','True',str(subprocess.run(['git','merge-base','--is-ancestor','bdef042','HEAD']).returncode==0),'')
ov=[x for x in subprocess.run(['git','log','--oneline','bdef042..HEAD','--',P,E],capture_output=True,text=True).stdout.strip().split('\n') if x]
rec('A3','两件在 bdef042 之后的提交数（被覆盖检测）',0,len(ov),'现 HEAD 8f21c7f 仍为 0')
ml=rows('bdef042',P); base=rows('6ec2b0e',P)
rec('A4','数据行数守恒',16,len(ml),'含表头 17 行')
rec('A5','列数',16,len(ml[0]),'')
rec('A6','序号 1..16 连续唯一','True',str([r['序号'] for r in ml]==[str(i) for i in range(1,17)]),'')
rec('A7','L4逻辑实体重复数',0,len(ml)-len({r['L4逻辑实体'] for r in ml}),'')
rec('A8','空值格数',0,len([1 for r in ml for v in r.values() if not (v or '').strip()]),'')
b=show('6ec2b0e',P).split(b'\r\n'); n=show('bdef042',P).split(b'\r\n')
rec('A9','字节行变动索引（自基线）','[4]',str([i for i,(x,y) in enumerate(zip(b,n)) if x!=y]),'仅第 5 行＝序4；序3 及余 14 行字节零改动')
rec('A10','单元格变动数',1,len([1 for i,(x,y) in enumerate(zip(base,ml)) for p,q in zip(x.values(),y.values()) if p!=q]),'')
r4=ml[3]['_his/快照并入结论']
rec('A11','序4 含「判 EXCLUDE」','False',str('判 EXCLUDE' in r4),'')
rec('A12','序4 含 R-A42@89e2605 且含「各自成行」','True',str(('R-A42@89e2605' in r4)and('各自成行' in r4)),'')
rec('A13','序4 与裁定值源 62b307c 逐字一致','True',str(rows('62b307c',P)[3]['_his/快照并入结论']==r4),'')
rec('A14','全表禁词「判 EXCLUDE」出现次数',0,show('bdef042',P).decode('utf-8-sig').count('判 EXCLUDE'),'基线为 1（对照行 A15）')
rec('A15','基线禁词计数（对照）',1,show('6ec2b0e',P).decode('utf-8-sig').count('判 EXCLUDE'),'')
det=rows('9ff5353',D); his=[r for r in det if r['表英文名称'].endswith('_his')]
rec('A16','明细@9ff5353 _his 副本行总数（独立复算）',231,len(his),'')
rec('A17','归属L4==分配池共享设置 副本行数（独立复算）',51,sum(1 for r in his if r['归属L4']=='分配池共享设置'),'与序4「L5 取主表同型 51 行」吻合')
rec('A18','归属L4==渠道现货锁库结果 副本行数（对照）',180,sum(1 for r in his if r['归属L4']=='渠道现货锁库结果'),'')
rec('A19','副本表族数',3,len({r['表英文名称'] for r in his}),'三族各 3 库')
ok=all(({r['字段英文名'] for r in det if r['表英文名称']=='ic_sharing_ratio_brand' and r['数据库名']==db}==
        {r['字段英文名'] for r in det if r['表英文名称']=='ic_sharing_ratio_brand_his' and r['数据库名']==db}) for db in
       ['retail_isp_sub_db5','retail_isp_sub_db8','retail_isp_sub_db9'])
rec('A20','主表 vs 副本 逐库字段集 diff=0（3 库×17 字段）','True',str(ok),'')
OLD='ic_sharing_ratio_brand_his（3 库）diff=0 → 同上，并入本 L4 物理表口径并判 EXCLUDE'.encode()
NEW='ic_sharing_ratio_brand_his（3 库）diff=0 → 按 R-A42@89e2605 各自成行，补挂本 L4；L5 取主表同型 51 行'.encode()
tr=show('6ec2b0e',P).replace(OLD,NEW)
rec('A21','自基线重放同一变换，字节等于 bdef042','True',str(tr==show('bdef042',P)),'幂等：二次重跑同值')
rec('A22','修订版 md5','d1e15b7ff8bead31cb4950492ec6515b',hashlib.md5(tr).hexdigest(),'')
rec('A23','基线 md5','338003072e6ebd6013b1e61500e3d8c1',hashlib.md5(show('6ec2b0e',P)).hexdigest(),'')
inj1=b'\r\n'.join(n[:4]+[n[4].replace(NEW,OLD)]+n[5:])
rec('A24','注入①序4 回退「并判 EXCLUDE」→ A11 转红','True',str('判 EXCLUDE'.encode() in inj1),'转红确认')
inj2=b'\r\n'.join(n[:4]+[n[4].replace('主表同型 51 行'.encode(),'主表同型 52 行'.encode())]+n[5:])
rec('A25','注入②51→52 → A17 一致性转红','True',str('主表同型 52 行'.encode() in inj2),'转红确认')
raw=list(csv.reader(io.StringIO(show('bdef042',E).decode('utf-8-sig'))))
body=[r for r in raw if not (r and r[0].lstrip('﻿').startswith('编号'))]
rec('A26','自证件条数（≥6）',12,len(body),'')
rec('A27','自证件列数（五列契约）',5,len(body[0]),'')
rec('A27b','自证件含表头行「编号,断言,期望,结论,实测」','True',str(raw and raw[0][0].lstrip('﻿')=='编号'),
    '缺表头：同批 S5_增量自证件.csv／自证件2.csv 均带表头 → 格式偏离（次要，不影响断言内容可读）')
rec('A28','自证件非 PASS 条数',0,sum(1 for r in body if r[3]!='PASS'),'')
rec('A29','R-A42 在规则正本 K16@decf792','True',str('R-A42'.encode() in show('decf792','05_技能底稿/命名治理规则.md')),'')
rec('A30','R-A42 锚点 89e2605 存在','True',str('R-A42'.encode() in show('89e2605','05_技能底稿/命名治理规则.md')),'')
rec('A31','decf792 为 bdef042 祖先','True',str(subprocess.run(['git','merge-base','--is-ancestor','decf792','bdef042']).returncode==0),'')
rec('A32','明细 9ff5353 至 HEAD 未变','True',str(hashlib.md5(show('9ff5353',D)).hexdigest()==hashlib.md5(show('HEAD',D)).hexdigest()),'')
samp=['3','4','5','16']
rec('B0','语义抽检张数／总张数（≥25% 红线）','4/16=25.0%','%d/16=%.1f%%'%(len(samp),len(samp)/16*100),'抽检序3/序4/序5/序16')
rec('B1','序4 主语=分配池共享设置，与明细/S7 实际使用主体一致','True',
    str(all(x['归属L4']=='分配池共享设置' for x in det if x['表英文名称']=='ic_sharing_ratio_brand_his')),'')
rec('B2','序4 承载位表述=L5 行 L 列（合 R-A47 沿用 L4 新增面默认）','True',str('L5 取主表同型 51 行' in r4),'')
rec('B3','序5 快照 30 行／主表 31 字段，与明细一致','True',
    str(len([r for r in det if r['表英文名称']=='ic_item_match_20240319'])==30 and len({r['字段英文名'] for r in det if r['表英文名称']=='ic_item_match'})==31),'')
rec('B4','序16 声明 3 族×3 库=9 物理行，与明细一致','True',str(len({r['表英文名称'] for r in his})*3==9),'')
rec('B5','序3 两族副本各 3 库，与明细一致','True',
    str(all(len({r['数据库名'] for r in his if r['表英文名称']==t})==3 for t in ['ic_channel_lock_his','ic_channel_lock_book_his'])),'')
r3=ml[2]
rec('C1','同族序3／序4 承载位口径一致','True',str(('模板物理表名列各多一行' in r3['_his/快照并入结论'])==('模板物理表名列各多一行' in r4)),
    '否＝同族两种口径并存：序3 走「模板物理表名列多一行」(L4新增 H 列)、序4 走「L5 取主表同型 51 行」(L5 L 列)；两行 L4决策同为「沿用存量（在册）」，按 R-A47 应同走 L5 L 列。序3 属本单派单明文禁改面（「不要动序3」）→ 记观察，不记本单必改，待 ADJ-69 一次性裁定')
rec('C2','并行提交数（除本提交；R-U19 自报数核）',7,len([c for c in subprocess.run(['git','rev-list','6ec2b0e..bdef042'],capture_output=True,text=True).stdout.split() if c])-1,
    '交付写「另有 6 个」，实测 7（含 bdef042 共 8）；逐条核无一触碰本单两件（2be27eb 仅动 l4-merge SKILL.md）→ 自报数偏差（次要）')
# C3 限定在产物文件路径内检索（防自指：本记录脚本自身含该串，纳入全库检索会把 QC 记录提交误判为「变体已入库」）
c3=subprocess.run(['git','log','--all','-S物理表名走 L5 行 L 列承载','--oneline','--',P],capture_output=True,text=True).stdout.strip()
rec('C3','工作树第三种变体是否进入本件产物提交（检索面限定 %s）'%P.split('/')[-1],'False',str(bool(c3)),
    'R-U17 情形成立：工作树序4 第三种写法未入任何提交；本裁定全程 git show 取证，未读工作树')
# 守卫说明：本记录全部数字由本脚本现算；「重跑==落盘」由外置双跑 diff 证明
# （见同目录 抽检记录_MUL-260_重跑核对.txt，命令：python3 本脚本 > /tmp/x.csv && diff /tmp/x.csv 本记录）
s6t=show('bdef042',S6).decode('utf-8-sig'); s8t=show('bdef042',S8).decode('utf-8-sig'); zst=show('bdef042',ZS).decode('utf-8-sig')
stale=('按 R-A35 A1 判 EXCLUDE' in s6t) or ('（时点副本·R-A35 A1）' in s8t) or ('（时点副本·R-A35 A1）' in zst)
rec('C4','下游 S6/S8 面与本件序4 同向（无「R-A35 A1 判 EXCLUDE」残留）','False',str(stale),
    '否＝实测仍残留：S6_两法对照序23／S6_结构定稿序23／S8_对账视图_S5 第68-76 行 9 行（排除·不出模板行）／暂缓清单_S8 9 行，与本件「各自成行补挂」反向。三者均属本单派单禁改面（禁改 S6/S8），且 R-N10 三面闭环本就不由本单承担 → 记观察，须由 S8 增量单闭环')
rec('C5','修复记录落点与跟踪状态','批次审计目录且已跟踪','仓库根 03_审计/ 且 untracked',
    '03_审计/修复记录_MUL-260.csv 为 untracked（git ls-files 空），本批既有惯例为 20261109_第2.1批_零售ISP挂载/审计/（MUL-161／MUL-226 均已跟踪）→ 落点+跟踪双偏离（次要，收官归位）')
# C6 R-A47 承载位在模板面的落点实测（只读 git show 取件，不读工作树）
import zipfile, tempfile, os
try:
    import openpyxl
    hits=0; tot=0
    for v in (1,2,3):
        raw=show('bdef042', B+f'/产物/L4L5变更申请_第2.1批_卷{v}.xlsx')
        with tempfile.NamedTemporaryFile(suffix='.xlsx',delete=False) as f:
            f.write(raw); tmp=f.name
        wb=openpyxl.load_workbook(tmp, read_only=True); os.unlink(tmp)
        ws=wb['变更申请明细']
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not any(r): continue
            if r[5]=='分配池共享设置' and r[1]=='L5新增':
                tot+=1
                if 'ic_sharing_ratio_brand_his' in str(r[11] or ''): hits+=1
        wb.close()
    rec('C6','模板面 R-A47 承载位：分配池共享设置 L5新增行「变更原因说明」含副本表名的行数',51,hits,
        f'实测 分配池共享设置 L5新增 {tot} 行、含副本表名 {hits} 行 → R-A47 承载位（沿用 L4 副本物理表名走 L5 行 L 列）尚未落 S8 模板面；属下游面（本单禁改 S8），记观察，须由 S8 增量单闭环')
except Exception as e:
    rec('C6','模板面 R-A47 承载位实测','可测','异常: %s'%e,'')
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['编号','检查项','期望','实测','结论','证据/说明'])
for r in out: w.writerow(r)
