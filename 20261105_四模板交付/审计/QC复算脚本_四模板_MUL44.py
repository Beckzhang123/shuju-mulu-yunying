# -*- coding: utf-8 -*-
"""MUL-44 QC复算脚本（qc-auditor，2026-11-05）：复现FAIL证据并供复检重跑。

用法（仓库根 /home/knodo/catalog-workspace 下）：
    python3 20261105_四模板交付/审计/QC复算脚本_四模板_MUL44.py [交付commit=56f8244] [基线commit=5cdd846]

复算三件事（全部git对象层取数，免疫工作树波动）：
  A. 六产物 md5 = 交付commit树内字节 = md5清单（三向核对）
  B. ③变更申请明细191行 的 L3/L1/L2 相对【基线】与【交付commit时点HEAD】环节8的两套锚定，
     输出相对终态的过期行（期望恰3行：序号16/34/155）
  C. ④表基本信息 3行（Ck_Proc_List/Ck_Proc_List_Other/tbl_union_reward_rule_cash_his）
     备注挂接定位引文与交付commit时点环节8现值的漂移
复检（fix-runner修复后）：重跑本脚本，B/C应输出零过期/零漂移，且六产物md5与新一轮交付commit树一致。
"""
import subprocess, sys, io, re, csv, hashlib
import openpyxl

DELIVER = sys.argv[1] if len(sys.argv) > 1 else "56f8244"
BASE = sys.argv[2] if len(sys.argv) > 2 else "5cdd846"
REPO = "/home/knodo/catalog-workspace"
HJ8 = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
P3 = "20261105_四模板交付/产物/③L4L5变更申请.xlsx"
P4 = "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx"

def blob(rev, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git show 失败 {rev}:{path}")
    return r.stdout

def sheet(path_or_bytes, sn):
    wb = openpyxl.load_workbook(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes, read_only=True)
    rows = list(wb[sn].iter_rows(values_only=True)); wb.close()
    hdr = rows[0]
    return hdr, rows[1:]   # 行1=表头（高置信自动/复核建议实测无banner行）

def last_slot(path):
    seg = str(path).split("｜")[-1].strip()
    m = re.search(r"只建L4（挂靠\s*(.+)）\s*$", seg)
    return m.group(1).strip() if m else seg.split("/")[-1].strip()

# A. md5 三向
print("== A 产物md5三向 ==")
ok = True
for line in blob(DELIVER, "20261105_四模板交付/审计/md5清单_四模板交付_MUL44.txt").decode().splitlines():
    if len(line.split()) != 2 or not re.fullmatch(r"[0-9a-f]{32}", line.split()[0]):
        continue
    md5, rel = line.split()
    b = blob(DELIVER, rel)
    got = hashlib.md5(b).hexdigest()
    tag = "OK" if got == md5 else "MISMATCH"
    ok &= (got == md5)
    print(f"  {tag} {md5} {rel}")
print("  A结论:", "PASS" if ok else "FAIL")

# B. ③ 锚定：基线 vs 交付commit时点HEAD
def anchor_map(rev):
    amap = {}
    for sn in ("高置信自动", "复核建议"):
        _, rows = sheet(blob(rev, HJ8), sn)
        for r in rows:
            amap.setdefault(str(r[5]), set()).add(str(r[6]))
    return amap

def anchors(amap, cand):
    ps = amap.get(cand, set())
    if not ps: return None
    slots = {last_slot(p) for p in ps}
    return slots.pop() if len(slots) == 1 else None

amap_base, amap_head = anchor_map(BASE), anchor_map(DELIVER)
h3, rows3 = sheet(blob(DELIVER, P3), "变更申请明细")
I3 = {n: i for i, n in enumerate(h3)}
print("== B ③191行锚定 相对终态（交付commit时点环节8） ==")
stale = 0
for r in rows3:
    if all(c is None for c in r): continue
    n = str(r[I3["L4逻辑实体名称"]]); l3 = str(r[I3["*L3业务对象"]])
    ah = anchors(amap_head, n)
    if ah and ah != l3:
        stale += 1
        print(f"  过期: 序号{r[I3['*序号']]} {n} 交付L3={l3} / 终态L3={ah} (L1/L2={r[I3['*L1数据域']]}/{r[I3['*L2数据主题']]})")
print(f"  B结论: 过期锚定 {stale} 行（期望0；本次质检实测3行=FAIL证据）")

# C. ④ 3行备注引文 vs HEAD环节8现值
print("== C ④备注挂接定位引文漂移 ==")
targets = {"Ck_Proc_List", "Ck_Proc_List_Other", "tbl_union_reward_rule_cash_his"}
head_paths = {}
for sn in ("高置信自动", "复核建议"):
    hdr, rows = sheet(blob(DELIVER, HJ8), sn)
    for r in rows:
        if str(r[1]) in targets:
            head_paths.setdefault(str(r[1]), set()).add(str(r[6]))
h4, rows4 = sheet(blob(DELIVER, P4), "表基本信息")
I4 = {n: i for i, n in enumerate(h4)}
drift = 0
for r in rows4:
    if all(c is None for c in r): continue
    t = str(r[I4["表名"]])
    if t not in targets: continue
    bz = str(r[I4["备注"]])
    cited = {c.strip() for c in re.findall(r"→「[^」]*」([^；]+)", bz) if c.strip()}
    cur = {p.strip() for p in head_paths[t]}
    bad = cited - cur
    if bad:
        drift += 1
        print(f"  漂移: {t} 备注引文={bad} / 环节8现值={cur}")
print(f"  C结论: 引文漂移 {drift} 行（期望0；本次质检实测3行=FAIL证据）")
print("== 汇总:", "PASS" if (ok and stale == 0 and drift == 0) else "FAIL", "==")
