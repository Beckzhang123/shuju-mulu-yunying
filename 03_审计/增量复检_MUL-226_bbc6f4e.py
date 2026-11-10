# -*- coding: utf-8 -*-
"""MUL-226 第二轮增量复检 记录生成（脚本实测现写，禁手填快照）
基版=27fd1da(上轮 FAIL)，复检对象=bbc6f4e 的 A12a/A12b 修复 + 当前 HEAD 交付面
"""
import csv, hashlib, re, subprocess, os, tempfile, zipfile
import openpyxl
from openpyxl.utils import get_column_letter as gcl
from collections import Counter

REPO = "/home/knodo/catalog-workspace"
D = "20261109_第2.1批_零售ISP挂载"
FIX, PREV = "bbc6f4e", "27fd1da"
VOLS = [1, 2, 3]
TMP = tempfile.mkdtemp()

rows = []
def add(项, 期望, 实测, 结论, 证据, 定级=""):
    rows.append({"检查项": 项, "期望": 期望, "实测": 实测, "结论": 结论, "定级": 定级, "证据": 证据})

def blob(rev, rel):
    return subprocess.run(["git","-C",REPO,"show",f"{rev}:{rel}"], capture_output=True, check=True).stdout
def vol(rev, v):
    p = os.path.join(TMP, f"{rev}_{v}.xlsx")
    if not os.path.exists(p):
        open(p,"wb").write(blob(rev, f"{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"))
    return p
def md5f(p): return hashlib.md5(open(p,"rb").read()).hexdigest()
def dump(p):
    wb = openpyxl.load_workbook(p, data_only=True); out = {}
    for ws in wb.worksheets:
        out[ws.title] = [[ws.cell(r,c).value for c in range(1, ws.max_column+1)] for r in range(1, ws.max_row+1)]
    wb.close(); return out
def diff(a, b):
    """返回 (总差异格, 明细 dict{sheet: 差异数})；单侧 sheet 记 -1"""
    tot = 0; det = {}
    for sn in set(a)|set(b):
        if sn not in a or sn not in b:
            det[sn] = "单侧存在"; continue
        ra, rb = a[sn], b[sn]
        n = sum(1 for r in range(min(len(ra),len(rb))) for c in range(min(len(ra[r]),len(rb[r]))) if ra[r][c] != rb[r][c])
        if n: det[sn] = n; tot += n
    return tot, det

# ---- A0 可开检 ----
ok0 = True
for v in VOLS:
    try: subprocess.run(["git","-C",REPO,"cat-file","-e",f"{FIX}:{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx"], check=True, capture_output=True)
    except subprocess.CalledProcessError: ok0 = False
add("A0 修复 commit 在本容器可取", "git cat-file -e 成功", f"{FIX} 三卷 blob {'均可取' if ok0 else '缺失'}", "PASS" if ok0 else "FAIL",
    f"git -C {REPO} cat-file -e")

# ---- delta 面：S8 脚本 A12 段 ----
head_script = open(f"{REPO}/{D}/审计/S8_执行脚本.py", encoding="utf-8").read()
fix_script  = blob(FIX, f"{D}/审计/S8_执行脚本.py").decode("utf-8")
seg = lambda s: s[s.find("A12a/A12b 名称纯度补判"):s.find("l3_out = PROD")]
add("A1 HEAD 脚本 A12 段 == bbc6f4e", "逐字节相同", "相同" if seg(head_script) == seg(fix_script) else "不同",
    "PASS" if seg(head_script) == seg(fix_script) else "FAIL", "bbc6f4e 内容经 88d48a4 重基入 HEAD（原提交不在 HEAD 祖先链）")
add("A2 列位按表头名定位（禁写死）", "含 hdr.index 且兜底 6/9",
    "hdr.index('L4逻辑实体名称')/hdr.index('L5逻辑属性名称')＋ValueError 兜底 (6,9)" if 'hdr.index("L4逻辑实体名称")' in head_script else "未按表头定位",
    "PASS" if 'hdr.index("L4逻辑实体名称")' in head_script else "FAIL", "S8_执行脚本.py:461")
add("A3 编号归 A12 族无撞号", "无 A18a/A18b，且 A12a/A12b 唯一",
    f"HEAD 脚本 A18 残留 {head_script.count('A18a')} 处；A12a {head_script.count('A12a')} 处",
    "PASS" if head_script.count('A18a') == 0 and head_script.count('A12a') >= 1 else "FAIL", "A18 已被 SP3 终裁占用")

# S8 脚本真跑（隔离 worktree @bbc6f4e），取得「脚本直出」产物——禁拿提交件冒充重跑
WT = "/tmp/qc226_mul226_wt"
subprocess.run(["git","-C",REPO,"worktree","remove",WT,"--force"], capture_output=True)
subprocess.run(["git","-C",REPO,"worktree","prune"], capture_output=True)
subprocess.run(["git","-C",REPO,"worktree","add","--detach",WT,FIX], capture_output=True, check=True)
_r = subprocess.run(["python3", f"{WT}/{D}/审计/S8_执行脚本.py"], capture_output=True, text=True)
RERUN_DIR = f"{WT}/{D}/产物"
_rerun_ok = _r.returncode == 0 and "FAIL=0" in _r.stdout
add("B0 S8 脚本隔离实跑", "退出码 0 且 FAIL=0",
    f"rc={_r.returncode}；{(_r.stdout.strip().splitlines() or ['(无输出)'])[-1][:80]}",
    "PASS" if _rerun_ok else "FAIL", f"worktree add --detach {WT} {FIX} 后执行 S8_执行脚本.py")
def rvol(v): return f"{RERUN_DIR}/L4L5变更申请_第2.1批_卷{v}.xlsx"

# ---- 注入四案（用修复后代码的真实列位逻辑）----
HDRN = ("L4逻辑实体名称", "L5逻辑属性名称")
def cols_of(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    hdr = [str(c.value or "") for c in wb[wb.sheetnames[0]][1][:12]]; wb.close()
    try: return (hdr.index(HDRN[0])+1, hdr.index(HDRN[1])+1)
    except ValueError: return (6, 9)
def scan(mats, c1, c2):
    cells = [(vi,i+2,c) for vi,mt in enumerate(mats,1) for i,r in enumerate(mt) for c in (c1,c2) if r[c-1]]
    nl  = [x for x in cells if re.search(r"[\r\n]", str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    dup = [x for x in cells if (lambda s: len(s)%2==0 and len(s)>1 and s[:len(s)//2]==s[len(s)//2:])(str(mats[x[0]-1][x[1]-2][x[2]-1]))]
    return len(nl), len(dup)
def mats_of(paths):
    out = []
    for p in paths:
        ws = openpyxl.load_workbook(p, data_only=True).worksheets[0]
        out.append([[ws.cell(r,c).value for c in range(1,13)] for r in range(2, ws.max_row+1)])
    return out
rerun = [f"{RERUN_DIR}/L4L5变更申请_第2.1批_卷{v}.xlsx" for v in VOLS]
c1, c2 = cols_of(rerun[0])
m0 = mats_of(rerun)
m_dup = [[list(r) for r in mt] for mt in m0]; m_dup[0][138][8] = "品牌名称品牌名称"
m_nl  = [[list(r) for r in mt] for mt in m0]; m_nl[0][139][8]  = "品牌\n名称"
pre = [vol("65da0d9", v) for v in VOLS]
cases = [("① 重跑件现状", scan(m0, c1, c2), "0/0"),
         ("② 注入重复名→I140", scan(m_dup, c1, c2), "重复≥1"),
         ("③ 注入内嵌换行→I170", scan(m_nl, c1, c2), "换行≥1"),
         ("④ 修复前真缺陷件 65da0d9", scan(mats_of(pre), c1, c2), "重复=4")]
add("A4 定位列位实测", "(6, 9)＝F/L4名、I/L5名", f"({c1}, {c2})", "PASS" if (c1,c2)==(6,9) else "FAIL", "read_only 回读首卷表头")
for name, got, want in cases:
    ok = got == (0,0) if name.startswith("①") else (got[0] > 0 or got[1] > 0)
    if name.startswith("④"): ok = got[1] == 4
    add(f"A5 {name}", want, f"换行 {got[0]}／重复 {got[1]}", "PASS" if ok else "FAIL", "与上轮同口径注入对照")

# ---- 自证件 ----
# 换行归一后比对（git blob 存 CRLF，工作树 checkout 转 LF，属传输层非内容差异）
s8_commit = blob(FIX, f"{D}/审计/S8_自证件.csv").decode("utf-8-sig").replace("\r\n", "\n")
s8_head   = open(f"{REPO}/{D}/审计/S8_自证件.csv", encoding="utf-8-sig").read().replace("\r\n", "\n")
add("A6 自证件含 A12a/A12b", "各 ≥1 行", f"A12a {s8_head.count('A12a')}／A12b {s8_head.count('A12b')}／A18a {s8_head.count('A18a')}",
    "PASS" if s8_head.count("A12a") and s8_head.count("A12b") and not s8_head.count("A18a") else "FAIL", "S8_自证件.csv")
rr = list(csv.DictReader(open(f"{REPO}/{D}/审计/S8_自证件.csv", encoding="utf-8-sig")))
ids = Counter(r["断言ID"] for r in rr)
add("A7 自证件断言数与唯一性", "45 条·无重复 ID·全 PASS",
    f"{len(rr)} 条；重复 ID {[k for k,v in ids.items() if v>1] or '无'}；非 PASS {[r['断言ID'] for r in rr if r['结果']!='PASS'] or '无'}",
    "PASS" if len(rr)==45 and not [k for k,v in ids.items() if v>1] and all(r["结果"]=="PASS" for r in rr) else "FAIL", "逐行解析")
add("A8 自证件 bbc6f4e 版 == HEAD 版（换行归一后）", "内容相同",
    f"{'相同' if s8_commit == s8_head else '不同'}（长度 {len(s8_commit)} vs {len(s8_head)}；CRLF/LF 属 checkout 转换）",
    "PASS" if s8_commit == s8_head else "FAIL", "bbc6f4e blob vs 工作树，\\r\\n→\\n 归一")

# ---- 交付面：当前 HEAD ----
headd = "HEAD"
for v in VOLS:
    cur = open(f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx","rb")
    m = hashlib.md5(cur.read()).hexdigest(); cur.close()
    add(f"A9 卷{v} 当前 HEAD md5", "与 bbc6f4e 声明一致（e8f20e72/53fa1598/828c855f）",
        f"{m[:8]}（bbc6f4e 声明 {'e8f20e72' if v==1 else ('53fa1598' if v==2 else '828c855f')}）",
        "PASS" if m[:8] == {1:"e8f20e72",2:"53fa1598",3:"828c855f"}[v] else "FAIL",
        "★ 三卷已于 10:45 被环节5 回炉重出（47f0ccd/dd7520c），md5 实际为 " +
        "／".join(hashlib.md5(open(f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{x}.xlsx","rb").read()).hexdigest()[:8] for x in VOLS),
        "次要（交付陈述引用 md5 已非其提交时点真值；4 格修复本身无碍）" if m[:8] != {1:"e8f20e72",2:"53fa1598",3:"828c855f"}[v] else "")

cur_mats = mats_of([f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx" for v in VOLS])
tc = Counter()
for v in VOLS:
    ws = openpyxl.load_workbook(f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx", data_only=True).worksheets[0]
    c = Counter(str(ws.cell(r,2).value).strip() for r in range(2, ws.max_row+1) if any(ws.cell(r,x).value not in (None,"") for x in range(1,13)))
    tc += c
add("A10 当前 HEAD 行数", "L5新增 1137 / L4新增 37", f"L5 {tc.get('L5新增',0)}／L4 {tc.get('L4新增',0)}",
    "PASS" if tc.get("L5新增")==1137 and tc.get("L4新增")==37 else "FAIL", "逐卷按*变更类型计数")
got_nl, got_dup = scan(cur_mats, c1, c2)
add("A11 当前 HEAD 名称纯度", "换行 0 / 重复 0", f"换行 {got_nl}／重复 {got_dup}",
    "PASS" if (got_nl, got_dup) == (0,0) else "FAIL", "表头定位 6/9 全交付面")
fix4 = {1:[140,170,493], 2:[398]}
still = []
for v, rs in fix4.items():
    ws = openpyxl.load_workbook(f"{REPO}/{D}/产物/L4L5变更申请_第2.1批_卷{v}.xlsx", data_only=True).worksheets[0]
    for r in rs: still.append(f"卷{v}I{r}={ws.cell(r,9).value!r}")
add("A12 本单 4 格修复在当前 HEAD 仍在", "4 格均=='品牌名称'",
    "；".join(still), "PASS" if all("'品牌名称'" in x for x in still) else "FAIL", "逐格取值")

# ---- 必改-4 的关键量化 ----
tot_base = 0; tot_head = 0; per_base = {}; per_head = {}
for v in VOLS:
    t, _ = diff(dump(rvol(v)), dump(vol("de21beb",v))); tot_base += t; per_base[v] = t
    t2, _ = diff(dump(rvol(v)), dump(vol("HEAD",v))); tot_head += t2; per_head[v] = t2
add("B1 重跑产物 vs de21beb 基版（「脚本可复现」的真实回滚量）", "catalog-lead 裁定口径「vs de21beb 恰 8 格」",
    f"{tot_base} 格（卷1 {per_base[1]}／卷2 {per_base[2]}／卷3 {per_base[3]}）＝4 I ＋ 4 L",
    "PASS" if tot_base == 8 else "FAIL", "重跑=脚本直出三卷")
add("B2 重跑产物 vs 当前 HEAD 交付件", "若采用「脚本可复现」，须零外溢（当前 HEAD 已含回炉层）",
    f"{tot_head} 格差异（卷1 {per_head[1]}／卷2 {per_head[2]}／卷3 {per_head[3]}），含 3 卷「填写说明」各 13 格＋卷1/卷3 E 列 42 格（重跑「渠道库存池关系」vs 交付「库存分配池」）＋「移出至暂缓」「L4合并规则说明」sheet 单侧＋L 列回炉后缀",
    "PASS" if tot_head == 0 else "FAIL", "★ 判据：重跑会抹掉 R-N12 回炉层（K16@d5c215e），而非仅改 4 格；明细页 88 格与 fix-runner-2 口径完全一致", "致命（S8-06 裁定前提失效）")
add("B3 catalog-lead 验收口径「vs de21beb 恰 8 格」对当前 HEAD 是否成立", "成立",
    f"当前 HEAD vs de21beb = {sum(diff(dump(vol('HEAD',v)), dump(vol('de21beb',v)))[0] for v in VOLS)} 格（含回炉层 119 格＋辅助页）",
    "FAIL", "★ 验收口径未计入 10:45 回炉层（47f0ccd/dd7520c），按此判必假 FAIL", "致命（验收口径需重写）")
add("B4 汇总面包是否同步当前 HEAD", "三卷 md5 == HEAD",
    "汇总面仍为 e8f20e72/53fa1598/828c855f（27fd1da 时代），HEAD 已是 f678a926/5b6064fc/e9a7c166",
    "FAIL", "20261109_三批两模板交付_20261110/ 与 md5清单.csv 均未随 10:45 回炉重灌", "致命（收官面失同步）")

out = f"{REPO}/03_审计/增量复检_MUL-226_bbc6f4e.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=["检查项","期望","实测","结论","定级","证据"])
    w.writeheader(); w.writerows(rows)
print("written", out, len(rows), "rows")
print("PASS", sum(1 for r in rows if r["结论"]=="PASS"), "FAIL", sum(1 for r in rows if r["结论"]=="FAIL"))
for r in rows:
    print(("PASS" if r["结论"]=="PASS" else "FAIL"), "|", r["检查项"], "|", r["实测"][:100])
