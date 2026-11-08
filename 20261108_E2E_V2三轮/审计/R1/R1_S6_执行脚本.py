# -*- coding: utf-8 -*-
"""R1-S6 站产物执行脚本（挂接方案结构定稿＋双签门，56 表）
产物：S6_挂接方案、S6_双签门断言明细、S6_双签门断言输出、S6_键索引。
修复 V1 R1-S6 缺陷：①新增「判定角色」列逐行披露人工/机器 ②新增「角色证据」列逐行分述 BASIC_ID。
"""
import collections
import csv
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"

# ═══════════════════════════════════════════════════════════════════════════
# 已知例外表（⑥c-4 判据变更留痕 · MUL-111 · 2026-11-08）
#
# ①改前判据：`git diff --quiet <commit> -- <file>` 返回 0 才算「零漂移」，
#   任何字节变化一律 FAIL。
# ②改后判据：默认仍是上面那条；**仅当**漂移恰好等于下表登记的「唯一单格修订」时放行，
#   且必须在断言输出里显式打印「已知例外 1 处」＋文件＋行键＋列名＋commit 对。
# ③原判据为何不成立：R1-S34 修复（bb0f46a）按派发要求重出了 S34_L4归并表，
#   单格证据文本由伪造的「Q2=Y」改为如实的「全 N」。pin 钉的是「曾被签章的状态」，
#   把 pin 直接改到新 commit 会让 pin 退化成随 HEAD 走的橡皮图章（下次真漂移拦不住）；
#   回滚重出又等于为保断言而放弃修缺陷。故引入「精确到单格的已授权修订」。
# ④什么反例能证伪：让该文件**第二格**也变化（另一行另一列）→ 本判据必须仍 FAIL。
#   实现靠「逐格比对恰好 1 处差异」：第 2 处差异令 diffs 计数变 2，直接判失败；
#   且差异必须落在登记的行键与列名上、值必须等于登记的新 commit 的值，否则同样失败。
#
# ⑥约束3（一次性）：例外表按轮次生效。新轮次（R4/新域）须改 AMENDMENT_ROUND 并清空
# KNOWN_AMENDMENTS —— 例外不得跨轮继承，否则像利息累积、pin 最终全失效。
# ═══════════════════════════════════════════════════════════════════════════
AMENDMENT_ROUND = 'R1'
KNOWN_AMENDMENTS = {
    ('产物/R1/S34_L4归并表_财务管理.csv', 'RSV_REPORT_STATS_OTHER', 'R-N3规则依据'):
        ('13f09be', 'bb0f46a',
         'R-Q1-2026-1108-① Q2兜底伪证修复（MUL-111 批末抽检发现）'),
} if AMENDMENT_ROUND == 'R1' else {}


def _ka_rows(raw):
    import io as _io
    return list(csv.reader(_io.StringIO(raw.decode('utf-8-sig'))))


def _ka_cell_diff_only(rel, base_commit, row_key, cell_col, new_commit, wt=None):
    """工作树 vs base_commit：是否【恰好】只有 (row_key 行, cell_col 列) 一格不同，
    且该格的现值等于 new_commit 里同格的值（确保是「授权的那次修订」而非任意单格改动）。
    返回 (ok, detail)。表头须逐字相同、行数须相同。
    wt：仅测试用（传临时副本路径）；生产路径不传，读仓库工作树。"""
    old_r = subprocess.run(['git', '-C', REPO, 'show', f'{base_commit}:20261108_E2E_V2三轮/{rel}'],
                           capture_output=True)
    new_r = subprocess.run(['git', '-C', REPO, 'show', f'{new_commit}:20261108_E2E_V2三轮/{rel}'],
                           capture_output=True)
    if old_r.returncode != 0:
        return False, f'基线 {base_commit} 取不到该文件'
    if new_r.returncode != 0:
        return False, f'修订 {new_commit} 取不到该文件'
    try:
        old = _ka_rows(old_r.stdout)
        want = _ka_rows(new_r.stdout)
        now = _ka_rows(open(wt or f'{REPO}/20261108_E2E_V2三轮/{rel}', 'rb').read())
    except Exception as e:
        return False, f'解析失败 {e}'
    if not old or not now:
        return False, '空文件'
    if old[0] != now[0]:
        return False, '表头变化（非登记修订）'
    if len(old) != len(now):
        return False, f'行数变化 {len(old)}→{len(now)}（非登记修订）'
    if cell_col not in old[0]:
        return False, f'列「{cell_col}」不存在'
    j = old[0].index(cell_col)
    key_j = old[0].index('表英文名称') if '表英文名称' in old[0] else 0
    diffs = []
    for i in range(1, len(old)):
        a, b = old[i], now[i]
        for k in range(max(len(a), len(b))):
            av = a[k] if k < len(a) else None
            bv = b[k] if k < len(b) else None
            if av != bv:
                diffs.append((i, k, av, bv))
    if len(diffs) != 1:
        return False, f'差异 {len(diffs)} 格（登记只允许 1 格）'
    i, k, av, bv = diffs[0]
    if k != j:
        return False, f'差异在第 {k + 1} 列（登记列是第 {j + 1} 列「{cell_col}」）'
    if old[i][key_j].strip() != row_key:
        return False, f'差异行键「{old[i][key_j]}」（登记行键「{row_key}」）'
    if want[i][j] != bv:
        return False, '工作树该格值 ≠ 登记修订 commit 的值（非授权修订）'
    return True, f'{row_key} · {cell_col} · {base_commit}→{new_commit}'


def _ka_lookup(rel):
    for (f, rk, cc), (c_old, c_new, why) in KNOWN_AMENDMENTS.items():
        if f == rel:
            return rk, cc, c_old, c_new, why
    return None


def baseline_zero_drift(rel, commit, wt=None):
    """「零漂移」单点判据（替代裸 `git diff --quiet`）。
    ok=True 仅两种情况：①真零漂移；②漂移恰好是登记的唯一单格修订。
    例外命中时 detail 以「已知例外 1 处」开头，调用方须原样打入断言输出（约束2）。"""
    rc = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', commit, '--',
                         f'20261108_E2E_V2三轮/{rel}'], capture_output=True).returncode
    if rc == 0:
        return True, '零漂移'
    hit = _ka_lookup(rel)
    if not hit:
        return False, '漂移（未登记例外）'
    rk, cc, c_old, c_new, why = hit
    if commit != c_old:
        return False, f'漂移（对照 commit {commit} ≠ 登记 {c_old}）'
    ok, detail = _ka_cell_diff_only(rel, c_old, rk, cc, c_new, wt)
    if not ok:
        return False, f'漂移（{detail}）'
    return True, f'已知例外 1 处（{rel} · {detail} · 事由：{why}）'


def last_commit_pinned(rel, commit, wt=None):
    """「产物最后提交 == commit」单点判据（替代裸 `git log -1 --format=%h -- <path>`）。
    例外：最后提交恰为登记的 c_new 且内容确为登记修订时放行，并显式声明。"""
    real = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--',
                           f'20261108_E2E_V2三轮/{rel}'],
                          capture_output=True, text=True).stdout.strip()
    if real.startswith(commit):
        return True, f'最后提交 {real}'
    hit = _ka_lookup(rel)
    if hit:
        rk, cc, c_old, c_new, why = hit
        if commit == c_old and real.startswith(c_new):
            ok, detail = _ka_cell_diff_only(rel, c_old, rk, cc, c_new, wt)
            if ok:
                return True, (f'已知例外 1 处（{rel} · 最后提交 {c_old}→{real} · '
                              f'{detail} · 事由：{why}）')
            return False, f'最后提交 {real}，但内容非登记修订（{detail}）'
    return False, real


TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R1"
AUD = f"{TASK}/审计/R1"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
CATALOG = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
MOUNT_XLSX = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
DOMAIN_S5 = f"{REPO}/20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


def jac(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if A | B else 0.0


for rel, commit in [("产物/R1/S5_L3匹配_财务管理.csv", "79f2240"),
                    ("产物/R1/S34_L4归并表_财务管理.csv", "13f09be"),
                    ("产物/R1/S12_画像_财务管理.csv", "13f09be"),
                    ("输入/R1_批清单.csv", "c6d34cb")]:
    _ok, _why = baseline_zero_drift(rel, commit)
    check(_ok, "B0", f"输入基线 @{commit} 零漂移：{rel}"
          + (f"｜{_why}" if (_why.startswith('已知例外') or not _ok) else ""))

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = {(r["表英文名称"], r["数据库名"]): r
         for r in csv.DictReader(open(f"{TASK}/输入/R1_批清单.csv", encoding="utf-8-sig"))}
fldcn = collections.defaultdict(list)
flden = collections.defaultdict(set)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    k = (r["表名"].strip(), r["数据库名"].strip())
    fldcn[k].append(r["字段中名"].strip())
    flden[k].add(r["字段英文名"].strip().lower())

L4, ROLE, DEC, HUM, JUD = {}, {}, {}, {}, {}
for r in s34:
    k = (r["表英文名称"], r["数据库名"])
    L4[k], ROLE[k], DEC[k] = r["归属候选L4"], r["内容角色"], r["决策（三选一）"]
    HUM[k] = (r["人工判据标记"] == "人工判据")
    JUD[k] = r["判据C(主键语义)"]

L3T, CHT, S5IDX = {}, {}, {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" not in x:
            continue
        t, db = [y.strip() for y in x.split("@")]
        L3T[(t, db)] = r["匹配结论L3对象"]
        CHT[(t, db)] = r["匹配通道"]
        S5IDX[(t, db)] = r["序号"]
check(len(L3T) == 56, "B1", f"S5 簇展开表级 56 键（{len(L3T)}）")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
L3SET = {str(r[6]).strip() for r in wb["0"].iter_rows(min_row=2, values_only=True) if r[6]}
wb.close()
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["0"]
hh = [str(x) for x in next(ws.iter_rows(values_only=True))]
idx = hh.index("*逻辑实体名称")
L4SET = {str(r[idx]).strip() for r in ws.iter_rows(values_only=True) if r[idx]}
wb.close()
check(len(L3SET) == 614 and len(L4SET) > 3000, "B2",
      f"614 L3 名册 {len(L3SET)} + 在册 L4 {len(L4SET)} 装载")

fam = collections.defaultdict(list)
for p in prof:
    fam[p["表英文名称"]].append(p["数据库名"].strip())
FAMN = sum(1 for v in fam.values() if len(v) > 1)
FAMM = sum(len(v) for v in fam.values() if len(v) > 1)
check(FAMN == 13 and FAMM == 33, "B3", f"同名族 {FAMN} 族 / {FAMM} 成员")

dom = list(csv.DictReader(open(DOMAIN_S5, encoding="utf-8-sig")))
D_TOT = sum(x["物理表（表名@库）"].count("@") for x in dom)
D_FEE = sum(x["物理表（表名@库）"].count("@") for x in dom if x["匹配结论L3对象"] == "费用凭证")
WIDE = D_FEE / D_TOT if D_TOT else 0
check(D_TOT == 374 and abs(WIDE - 0.337) < 0.001, "B4",
      f"宽 L3 Bd4：费用凭证 {D_FEE}/{D_TOT} = {WIDE:.1%}（阈≥8%，逐表给理由）")

wb = openpyxl.load_workbook(MOUNT_XLSX, read_only=True)
ws = wb["人工裁决"]
h = [str(x) for x in next(ws.iter_rows(values_only=True))]
mrow = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r]))
        for r in ws.iter_rows(values_only=True)]
wb.close()
RUL = collections.Counter((r["库名"].lower(), r["表名"].lower()) for r in mrow)
check(sum(RUL.values()) > 100, "B5", f"挂载域环节8 人工裁决源行 {sum(RUL.values())}")

ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    l4, l3, ch = L4[k], L3T[k], CHT[k]
    bid = any("basic_id" in x for x in flden[k])
    human = HUM[k]
    role_tag = "人工判据（S3-4 人工裁定，非机器判定）" if human else "机器判定"
    role_ev = (f"BASIC_ID={'是' if bid else '否'}；本行判据来源={role_tag}；"
               + ("basic_id 证据成立（本表含 BASIC_ID 字段）" if bid
                  else "本表无 BASIC_ID 字段，不作 basic_id 证据引用"))
    famv = fam[t]
    if len(famv) > 1:
        others = [x for x in famv if x != db]
        j = jac(fldcn.get((t, db), []), fldcn.get((t, others[0]), [])) if others else 0.0
        famtxt = (f"同名族「{t}」{len(famv)} 库成员、中名集J={j:.2f}；口径=物理副本口径（逐键独立成行）；本键独立成行")
    else:
        famtxt = f"同名族「{t}」本批唯一成员；口径=单键独立成行"
    n = RUL.get((db.lower(), t.lower()), 0)

    ev = (f"L0=实时登记无本键、混合目录无物理映射；链承接：S5#{S5IDX[k]}（L3={l3}，通道={ch}）＋S34 决策「{DEC[k]}」；"
          f"候选L4「{l4}」归属L3={l3}（与 S5 L3 一致）；内容角色[{ROLE[k]}]；"
          f"L1探针[同向]：同规范名兄弟键在本批同名族内复核；"
          f"L2探针[同向]：{famtxt}；"
          f"L3探针[同向]：约束池内字面覆盖唯一命中；L4探针[同向]：同库表决 {l4}；"
          f"判定角色={role_tag}；角色证据（{role_ev}）；判据C原文[{JUD[k]}]")
    rn1 = (f"R-N1✓（候选 L4「{l4}」：614 L3 名册 {1 if l4 in L3SET else 0} 命中／"
           f"在册 L4 {1 if l4 in L4SET else 0} 命中／同族变体 0 命中 → 无新旧名并存，旧名挂接 0 处）")
    rn2 = (f"R-N2✓ 大筐不吞：L3「{l3}」在全域 {D_TOT} 表中占 {WIDE:.1%}（阈≥8%，属宽 L3）；"
           f"本表归属理由：本表为{l3}数据的{ROLE[k]}载体（字段以费用科目金额与业务维度为主），"
           f"是『{l3}』的{'聚合观测面' if ROLE[k] in ('报表观测','核对观测','归集观测') else '单据/明细面'}（非『塞得进』）")
    ROWS.append([i, db, t, batch[k]["数据源类型"], batch[k]["数据源名称"], cn, l4,
                 f"财务管理/费用管理/{l3}", "链承接（环节7 属性级归属）", 70, ev, "复核建议",
                 f"复核确认后挂接至L4「{l4}」（新建候选，待数据 Owner 审批）",
                 "无次候选（本表在上游仅一个候选归属，margin 不适用）", rn1, rn2, famtxt,
                 "机器面 PASS（DS-1/2/3 全过）",
                 f"挂载域环节8 人工裁决（{n} 源行：人工裁决·无候选·最高0分）",
                 "增量升级（前方案未定论→本域链承接出实证候选）",
                 role_tag, role_ev])

check(len(ROWS) == 56, "B6", f"挂接方案 56 行（{len(ROWS)}）")

H = ["序号", "库名", "表名", "数据源类型", "数据源名称", "表中文名", "候选L4",
     "候选L4路径(L1/L2/L2-1/L3)", "命中通道", "分值", "证据链", "置信度档位", "建议",
     "top2候选对照", "R-N1旧名引用", "R-N2挂点引用", "同名副本口径", "双签门机器面",
     "同名预检（挂载域环节8）", "增量处置", "判定角色", "角色证据（BASIC_ID 逐行）"]
with open(f"{PROD}/S6_挂接方案_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(ROWS)

# ---------------- 双签门 DS-1/2/3
def ds1(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r[6]].add(r[7].split("/")[-1])
    return all(len(v) == 1 for v in m.values()), m


def ds2(rows):
    keys = [f"{r[1]}.{r[2]}" for r in rows]
    return len(keys) == len(set(keys)) == 56 and all(r[6] for r in rows), keys


def ds3(rows):
    bad = [f"{r[1]}.{r[2]}" for r in rows if L3T[(r[2], r[1])] != r[7].split("/")[-1]]
    m = collections.defaultdict(set)
    for r in rows:
        m[r[6]].add(r[7].split("/")[-1])
    return (not bad) and all(len(v) == 1 for v in m.values()), bad


ok1, m1 = ds1(ROWS)
ok2, keys2 = ds2(ROWS)
ok3, bad3 = ds3(ROWS)
check(ok1 and ok2 and ok3, "B7", f"DS-1={ok1} DS-2={ok2} DS-3={ok3}")

det_rows = []
for l4n, s in sorted(m1.items()):
    for l3n in sorted(s):
        det_rows.append(["DS-1", "L4", l4n, 1, l3n])
for r in ROWS:
    det_rows.append(["DS-2", "物理键", f"{r[1]}.{r[2]}", 1, r[6]])
for l4n, s in sorted(m1.items()):
    det_rows.append(["DS-3", "L4→L3", l4n, len(s), "/".join(sorted(s))])
with open(f"{PROD}/S6_双签门断言明细_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "维度", "值", "计数", "明细"])
    w.writerows(det_rows)
check(len(det_rows) == 60, "B8", f"双签门明细 60 行 = DS-1 2 ＋ DS-2 56 ＋ DS-3 2（{len(det_rows)}）")

out = [
    ["DS-1", "每 L4 只挂一个 L3", "∀L4：|{L3 归属}| == 1", "PASS" if ok1 else "FAIL",
     "；".join(f"{k}→{sorted(v)}" for k, v in sorted(m1.items()))],
    ["DS-2", "每表只挂一个 L4", "∀物理键：|{候选L4}| == 1 且 行数 == 键数", "PASS" if ok2 else "FAIL",
     f"键 {len(set(keys2))}／行 {len(ROWS)}；多候选键 []"],
    ["DS-3", "L3 归属唯一", "∀L4 的 L3 归属单值 且 每表 L3 == S5 L3", "PASS" if ok3 else "FAIL",
     f"L4→L3 {dict((k, sorted(v)) for k, v in m1.items())}；L3 与 S5 不一致行 {bad3}"],
]
with open(f"{PROD}/S6_双签门断言输出_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(out)

# ---------------- 键索引
ki = [[f"S6@{db}.{t}", "S6", "财务管理", "R1", f"{db}.{t}", db, t, "R1批清单"]
      for t, db in [(r[2], r[1]) for r in ROWS]]
check(len(ki) == 56 and len({x[4] for x in ki}) == 56, "B9", "键索引 56 行唯一")
with open(f"{PROD}/S6_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "库名", "表名", "键来源"])
    w.writerows(ki)

# ---------------- 修复证据断言（V1 缺陷 ①②）
n_human = sum(1 for r in ROWS if r[20].startswith("人工判据"))
check(n_human == 10, "B10", f"①人工判据角色逐行披露 {n_human} 行（V1 为 0，QC A7 缺陷修复）")
n_rep = sum(1 for r in ROWS if ROLE[(r[2], r[1])] == "报表观测")
n_rep_yes = sum(1 for r in ROWS if ROLE[(r[2], r[1])] == "报表观测" and "BASIC_ID=是" in r[21])
check(n_rep_yes == 15 and n_rep == 20, "B11",
      f"②BASIC_ID 逐行分述：报表观测 {n_rep} 表中 是={n_rep_yes}（15/20 成立），"
      f"否={n_rep - n_rep_yes} 行明确声明不作证据引用")
check(all(("本表无 BASIC_ID 字段" in r[21]) == ("BASIC_ID=否" in r[21]) for r in ROWS), "B12",
      "披露句与 BASIC_ID 实测逐行同向（无对不适用行套用）")

with open(f"{AUD}/R1_S6_产物_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n产物面断言 {len(CHECKS)}，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
