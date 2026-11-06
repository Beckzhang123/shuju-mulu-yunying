# -*- coding: utf-8 -*-
"""MUL-76 冒烟R3·自检断言脚本（MUL-46 复现；技能§4全项，独立于执行脚本从源产物重算）
【R3 适配·四处，断言名与语义不变】拷贝自 审计/冒烟/冒烟_自检断言脚本.py@7768cf9：
  1) OUT/AUD 改道 → 审计/冒烟_R3/（重跑输出 + R3 审计落盘，禁覆写 MUL-46 存档）；
  2) §4-7 交付自证：MUL-46 原断言 HEAD==ad1baba（当时自报基线=HEAD）；R3 时点 HEAD 已前移（预期），
     等价实现=逐件输入基线清洁校验（任务书②给定 四模板@56f8244·零售上游@c65a17e·04_知识@1d6ea75
     ·存档@7768cf9 共 20 件 git diff --quiet 逐件清洁）＋ R3 执行 HEAD 留痕；
  3) §4-8 幂等：二跑对象改为本目录 冒烟_R3_执行脚本.py（原脚本 OUT 直写存档目录，禁触发），
     并叠加 PYTHONHASHSEED=99 跨种子二跑（MUL-55 先例口径）；
  4) 落盘文件名 R3 化。
输出：审计/冒烟_R3/自检记录_四模板冒烟_R3_MUL76.csv + md5清单_四模板冒烟_R3.txt
断言不可失败=未断言：任一FAIL即非零退出。
"""
import csv, hashlib, io, os, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
OUT = f"{REPO}/20261105_四模板交付/审计/冒烟_R3/重跑输出"
AUD = f"{REPO}/20261105_四模板交付/审计/冒烟_R3"
BASELINE = "ad1baba4e1719f83070c1b7f199b0756ea3722c8"  # MUL-46 历史基线（留痕用）
R3_BASELINES = [  # 任务书②给定（MUL-76 派发评论 2026-11-06 08:18Z）：逐件 (基线commit, 路径)
    ("56f8244", "20261105_四模板交付/输入/业务目录L3变更申请模版.xlsx"),
    ("56f8244", "20261105_四模板交付/输入/业务目录L4L5变更申请模版.xlsx"),
    ("56f8244", "20261105_四模板交付/输入/业务表挂载目录输入模版.xlsx"),
    ("56f8244", "20261105_四模板交付/输入/数据资产盘点_输入模板.xlsx"),
    ("c65a17e", "20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"),
    ("c65a17e", "20261104_零售表挂接测试/产物/环节7_L4归并报告_零售.xlsx"),
    ("c65a17e", "20261104_零售表挂接测试/产物/环节8_挂接方案_零售.xlsx"),
    ("c65a17e", "20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv"),
    ("1d6ea75", "04_知识/业务数据目录_混合20261103.xlsx"),
    ("1d6ea75", "04_知识/需要挂载表_元数据补全_20261103.xlsx"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/①数据资产盘点_输入_填充.xlsx"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/②L3变更申请.xlsx"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/③L4L5变更申请.xlsx"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/④业务表挂载目录输入.xlsx"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/填写说明.md"),
    ("7768cf9", "20261105_四模板交付/产物/冒烟/暂缓清单.csv"),
    ("7768cf9", "20261105_四模板交付/审计/冒烟/冒烟_执行脚本.py"),
    ("7768cf9", "20261105_四模板交付/审计/冒烟/冒烟_自检断言脚本.py"),
    ("7768cf9", "20261105_四模板交付/审计/冒烟/自检记录_四模板冒烟_MUL46.csv"),
    ("7768cf9", "20261105_四模板交付/审计/冒烟/md5清单_四模板冒烟.txt"),
]
TABLE = "Import_Trade_List"
SIX = {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"}
FIVE_CLS = {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"}
RESULTS = []

def chk(name, ok, evidence):
    RESULTS.append((name, "PASS" if ok else "FAIL", evidence))
    if not ok:
        print("FAIL:", name, "|", evidence)

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()

def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True, check=True).stdout.strip()

# ---- 源侧重算（独立复算，不复用执行脚本变量） ----
with open(f"{REPO}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv", encoding="utf-8-sig") as f:
    hj2 = [r for r in csv.reader(f) if r and r[0] == TABLE]
n_src = len(set(r[6] for r in hj2))
n_uniq = len(set(r[2] for r in hj2))

wb = openpyxl.load_workbook(f"{REPO}/20261104_零售表挂接测试/产物/环节8_挂接方案_零售.xlsx", read_only=True)
n_hc = sum(1 for r in wb["高置信自动"].iter_rows(values_only=True) if r and r[1] == TABLE)
n_rv = sum(1 for r in wb["复核建议"].iter_rows(values_only=True) if r and r[1] == TABLE)
wb.close()
wb = openpyxl.load_workbook(f"{REPO}/20261104_零售表挂接测试/产物/环节7_L4归并报告_零售.xlsx", read_only=True)
dec = [(i, row) for i, row in enumerate(wb["01_三选一决策总表"].iter_rows(values_only=True), 1) if i >= 4 and row and row[0]]
wb.close()
n_itl_cand = sum(1 for _, r in dec if "Import_Trade_List" in str(r[2]))
# 决策列=r[6]，整值开头匹配『新建』（"沿用存量（…不新建）"不含新建通道）
n_new_itl = sum(1 for _, r in dec if "Import_Trade_List" in str(r[2]) and str(r[6]).strip().startswith("新建"))
with open(f"{REPO}/20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv", encoding="utf-8-sig") as f:
    n_t5 = len([r for r in list(csv.reader(f))[1:] if r])
wb = openpyxl.load_workbook(f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx", read_only=True)
mix_n = sum(1 for r in wb["业务数据目录"].iter_rows(min_row=2, values_only=True) if r and r[3])
l4set = set(str(r[4]).strip() for r in wb["业务数据目录"].iter_rows(min_row=2, values_only=True) if r and r[4])
wb.close()

# ---- 产物读取 ----
F1, F2, F3, F4 = (f"{OUT}/{n}" for n in ["①数据资产盘点_输入_填充.xlsx", "②L3变更申请.xlsx",
                                          "③L4L5变更申请.xlsx", "④业务表挂载目录输入.xlsx"])
w1, w2, w3, w4 = (openpyxl.load_workbook(p) for p in (F1, F2, F3, F4))
def data_rows(ws, skip=1):
    return [r for r in list(ws.iter_rows(values_only=True))[skip:] if any(c is not None and str(c) != "" for c in r)]
d_gy, d_mx = data_rows(w1["数据源概要"]), data_rows(w1["物理表-字段明细"])
d_l3 = data_rows(w2["L3变更申请"])
d_l45 = data_rows(w3["L4L5变更申请"])
d_tb, d_fd = data_rows(w4["表基本信息"]), data_rows(w4["字段信息"])
with open(f"{OUT}/暂缓清单.csv", encoding="utf-8-sig") as f:
    defer = list(csv.DictReader(f))

# §4-1 必填列（*）零空（暂缓转出不计）
ok1 = all(r[4] is not None and str(r[4]).strip() != "" for r in d_mx) and \
      all(str(r[5]).strip() != "" for r in d_tb) and len(d_tb) == 1 and \
      all(str(r[0]).strip() != "" and str(r[8]).strip() != "" for r in d_l3 + d_l45)
chk("必填列零空（①明细字段类型*空行=0且其26行全在暂缓；④表类型*非空；②③空表无必填空行）",
    ok1 and len(d_mx) == 0 and len(defer_all := defer) >= 52,
    f"①明细数据行={len(d_mx)}(暂缓无类型外源类={sum(1 for d in defer if d['原因分类']=='无类型外源')})；④表类型={d_tb[0][5]!r}")

# §4-2 枚举零越界（表类型∈六值；L1/L2：本批无L3/L4数据行=空真，仍显式核对）
ok2 = d_tb[0][5] in SIX and all(d in FIVE_CLS for d in (x["原因分类"] for x in defer))
chk("枚举零越界（表类型∈六值；暂缓分类∈五类；L1/L2配对本批无数据行=空真）",
    ok2, f"表类型={d_tb[0][5]}∈六值；暂缓分类集={sorted(set(x['原因分类'] for x in defer))}")

# §4-3 行数对账（源侧独立复算）
ok3 = (len(d_gy) == n_src == 2 and len(d_mx) + sum(1 for d in defer if d['模板'].startswith('①') ) == len(hj2)
       and len(d_l3) == 0 and len(d_l45) == 0 and n_new_itl == 0
       and len(d_tb) == n_hc + n_rv == 1
       and len(d_fd) + sum(1 for d in defer if d['模板'].startswith('④')) == len(hj2))
chk("行数对账（①概要=环节2实例数2；①明细0+暂缓26=环节2该表26行；②=本任务T5消费0；③=该表新建{n}−暂缓0；④表基本信息=高置信0+复核1；④字段信息0+暂缓26=26）",
    ok3, f"环节2该表{len(hj2)}行/{n_uniq}唯一字段/{n_src}实例；高置信{n_hc}+复核{n_rv}；该表候选{n_itl_cand}项新建{n_new_itl}；T5存在{n_t5}行(本任务0消费)；暂缓合计{len(defer)}")

# §4-4 示例行=0（数据行扫描灰行标记；说明类sheet为文档非填写行，不在扫描范围）
MARK = ["示例", "样例表", "R2", "XX表", "待填", "TODO", "占位", "略"]
scan = [c for rows in (d_gy, d_tb) for r in rows for c in r if c and any(m in str(c) for m in MARK)]
chk("示例行=0（四模板数据sheet逐格扫描灰行标记）", len(scan) == 0 and all(len(x) == 0 for x in (d_mx, d_l3, d_l45, d_fd)),
    f"标记命中={scan}；空数据sheet=①明细/②/③/④字段信息")

# §4-5 同名预检执行留痕（sheet存在+备用源规模+探针复算+命中处置）
pcrows = list(w3["同名预检留痕"].iter_rows(values_only=True))
pcall = "".join(str(c) for r in pcrows for c in r if c is not None)
pc = {str(r[0]): str(r[1]) for r in pcrows if r and r[0]}
probe_hit = sum(1 for n in l4set if n == "主订单信息")
ok5 = ("备用源" in pcall and f"实测{mix_n}数据行" in pc.get("本冒烟比对源", "")
       and f"命中{probe_hit}行" in pc.get("机制自证·正向探针", "") and probe_hit > 0
       and "命中0行" in pc.get("机制自证·反向探针", "")
       and "命中0" in pc.get("同名命中处置", "") and sum(1 for d in defer if d["原因分类"] == "同名命中") == 0
       and "014平台导出目录快照" in pc.get("主源", "") and "G-1" in pc.get("主源", ""))
chk("同名预检执行留痕（源快照+规模+正/反向探针+命中处置；主源缺位已登记G-1）",
    ok5, f"备用源{mix_n}行；『主订单信息』L4列命中{probe_hit}；同名命中类暂缓=0；待检名称=0（③空表）")

# §4-6 暂缓清单完备（五类机制+逐行原因与来源指针）
ok6 = (len(defer) == 54 and all(x["原因"] and x["来源指针"] for x in defer)
       and sum(1 for x in defer if x["原因分类"] == "无类型外源") == 52
       and sum(1 for x in defer if x["原因分类"] == "存量变更") == 2)
chk("暂缓清单完备（54行=无类型外源52+存量变更2；逐行原因+来源指针非空；跨链冲突/同名命中/人工档本批0行已在对账说明登记）",
    ok6, f"分类计数={ {c: sum(1 for x in defer if x['原因分类']==c) for c in set(x['原因分类'] for x in defer)} }")

# §4-7 交付自证（R3 适配：原=HEAD==ad1baba；R3=逐件输入基线清洁+HEAD留痕）
def clean_of(base, path):
    r = subprocess.run(["git", "-C", REPO, "diff", "--quiet", base, "--", path], capture_output=True)
    return r.returncode == 0
head = git("rev-parse", "HEAD")
inputs_clean = not git("diff", "HEAD", "--stat", "--", "20261104_零售表挂接测试", "04_知识")
base_results = [(b, p, clean_of(b, p)) for b, p in R3_BASELINES]
n_clean = sum(1 for _, _, ok in base_results if ok)
products = ["①数据资产盘点_输入_填充.xlsx", "②L3变更申请.xlsx", "③L4L5变更申请.xlsx",
            "④业务表挂载目录输入.xlsx", "暂缓清单.csv", "填写说明.md"]
md5s = {p: md5(f"{OUT}/{p}") for p in products}
ok7 = n_clean == len(R3_BASELINES) and inputs_clean and all(len(v) == 32 for v in md5s.values())
chk("交付自证（基线commit真实且输入路径清洁；6产物md5回读；对账数字均源侧独立复算）",
    ok7, f"输入基线清洁{n_clean}/{len(R3_BASELINES)}（四模板@56f8244×4+零售上游@c65a17e×4+04_知识@1d6ea75×2+存档@7768cf9×10，逐件git diff --quiet）；"
         f"R3执行HEAD={head[:12]}（MUL-46基线{BASELINE[:7]}已前移=预期，非FAIL项）；工作树上游路径diff清洁={bool(inputs_clean)}；md5见清单文件")

# §4-8 幂等（执行脚本重跑→字节一致；R3：二跑对象=本目录R3执行脚本+PYTHONHASHSEED=99跨种子）
before = dict(md5s)
env99 = dict(os.environ, PYTHONHASHSEED="99")
r = subprocess.run([sys.executable, f"{AUD}/冒烟_R3_执行脚本.py"], capture_output=True, text=True, env=env99)
after = {p: md5(f"{OUT}/{p}") for p in products}
chk("幂等（重跑零变更：执行脚本二跑后6产物md5逐一相同）",
    r.returncode == 0 and before == after,
    f"二跑md5全同（二跑PYTHONHASHSEED=99跨种子）" if before == after else f"漂移={ {k for k in before if before[k]!=after[k]} }")

# ---- 落盘 ----
fails = [x for x in RESULTS if x[1] != "PASS"]
with open(f"{AUD}/自检记录_四模板冒烟_R3_MUL76.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["断言（技能§4）", "结果", "证据"])
    w.writerows(RESULTS)
    w.writerow(["合计", f"{len(RESULTS)-len(fails)}/{len(RESULTS)} PASS", "任一FAIL=未断言，禁止交付"])
with open(f"{AUD}/md5清单_四模板冒烟_R3.txt", "w", encoding="utf-8", newline="") as f:
    f.write(f"# MUL-76 冒烟R3重跑产物md5清单（MUL-46基线commit {BASELINE}；R3执行HEAD {head}；存档基准7768cf9，逐件对照见 md5对照表_重跑vs7768cf9.csv）\n")
    for p in products:
        f.write(f"{md5s[p]}  审计/冒烟_R3/重跑输出/{p}\n")
    f.write(f"# 源侧复算：环节2该表{len(hj2)}行/{n_uniq}唯一字段/{n_src}实例；环节8高置信{n_hc}+复核{n_rv}；该表新建通道{n_new_itl}；T5清单{n_t5}行；备用源{mix_n}行\n")

print(f"ASSERT {len(RESULTS)-len(fails)}/{len(RESULTS)} PASS")
for n, s, e in RESULTS:
    print(f"[{s}] {n} :: {str(e)[:120]}")
sys.exit(1 if fails else 0)
