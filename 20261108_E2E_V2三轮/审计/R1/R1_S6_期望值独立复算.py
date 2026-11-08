# -*- coding: utf-8 -*-
"""R1-S6 期望值独立复算（E2E-V2 · 承 S5 三权分立）
只读原始输入，产出与产物分文件的期望面。运行期禁止读取 产物/R1/S6_*（open 钩子硬闸）。
修复 V1 R1-S6 缺陷：①人工判据角色逐行披露 ②BASIC_ID 披露句逐行可验证（不再对不适用行套用）。
输入基线：S5 审校件 @79f2240；S3-4 @13f09be；批清单 @c6d34cb；规则 K16@49db911。
"""
import builtins
import collections
import csv
import hashlib
import os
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
BASE_S5 = "79f2240"
BASE_S34 = "13f09be"
BASE_BATCH = "c6d34cb"
MOUNT_XLSX = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"

_BLOCKED = []
_ORIG = builtins.open


def _guard(file, mode="r", *a, **kw):
    p = os.path.abspath(str(file))
    if os.path.abspath(PROD) in p and re.search(r"[/\\]S6_", p):
        _BLOCKED.append(p)
        raise RuntimeError(f"期望复算禁读产物（防回填）：{p}")
    return _ORIG(file, mode, *a, **kw)


builtins.open = _guard
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


for rel, commit in [("产物/R1/S5_L3匹配_财务管理.csv", BASE_S5), ("产物/R1/S5_键索引_财务管理.csv", BASE_S5),
                    ("产物/R1/S34_L4归并表_财务管理.csv", BASE_S34),
                    ("产物/R1/S12_画像_财务管理.csv", BASE_S34),
                    ("产物/R1/S12_补全面_财务管理.csv", BASE_S34),
                    ("输入/R1_批清单.csv", BASE_BATCH)]:
    _ok, _why = baseline_zero_drift(rel, commit)
    check(_ok, "A0", f"输入基线 @{commit} 零漂移：{rel}"
          + (f"｜{_why}" if (_why.startswith('已知例外') or not _ok) else ""))

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = list(csv.DictReader(open(f"{TASK}/输入/R1_批清单.csv", encoding="utf-8-sig")))
fld = collections.defaultdict(set)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fld[(r["表名"].strip(), r["数据库名"].strip())].add(r["字段英文名"].strip().lower())

check(len(prof) == 56 and len(s34) == 56 and len(batch) == 56, "A1",
      f"画像/S34/批清单 各 56 行（{len(prof)}/{len(s34)}/{len(batch)}）")

L4 = {(r["表英文名称"], r["数据库名"]): r["归属候选L4"] for r in s34}
ROLE = {(r["表英文名称"], r["数据库名"]): r["内容角色"] for r in s34}
HUM = {(r["表英文名称"], r["数据库名"]): (r["人工判据标记"] == "人工判据") for r in s34}
DEC = {(r["表英文名称"], r["数据库名"]): r["决策（三选一）"] for r in s34}

# S5 簇 → 表级 L3/通道
L3T, CHT = {}, {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" not in x:
            continue
        t, db = x.strip().split("@")
        L3T[(t.strip(), db.strip())] = r["匹配结论L3对象"]
        CHT[(t.strip(), db.strip())] = r["匹配通道"]
check(len(L3T) == 56, "A2", f"S5 簇展开到表级 56 键（{len(L3T)}）")

# 挂载域环节8 人工裁决源行计数
wb = openpyxl.load_workbook(MOUNT_XLSX, read_only=True)
ws = wb["人工裁决"]
h = [str(x) for x in next(ws.iter_rows(values_only=True))]
mrow = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r])) for r in ws.iter_rows(values_only=True)]
wb.close()
RUL = collections.Counter((r["库名"].lower(), r["表名"].lower()) for r in mrow)
check(len(mrow) > 0, "A3", f"挂载域环节8 人工裁决源行装载 {len(mrow)} 行")

ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    l3 = L3T[k]
    l4 = L4[k]
    path = f"财务管理/费用管理/{l3}"
    sug = f"复核确认后挂接至L4「{l4}」（新建候选，待数据 Owner 审批）"
    n = RUL.get((db.lower(), t.lower()), 0)
    pre = f"挂载域环节8 人工裁决（{n} 源行：人工裁决·无候选·最高0分）"
    bid = any("basic_id" in x for x in fld.get(k, ()))
    role_tag = "人工判据（S3-4 人工裁定，非机器判定）" if HUM[k] else "机器判定"
    role_ev = (f"BASIC_ID={'是' if bid else '否'}；本行判据来源={role_tag}；"
               + ("basic_id 证据成立（本表含 BASIC_ID 字段）" if bid else "本表无 BASIC_ID 字段，不作 basic_id 证据引用"))
    for item, val in [("表中文名", cn), ("候选L4", l4), ("候选L4路径", path),
                      ("命中通道", "链承接（环节7 属性级归属）"), ("建议", sug), ("同名预检", pre),
                      ("判定角色", role_tag), ("角色证据", role_ev)]:
        ROWS.append([i, f"{db}.{t}", t, db, item, val])

check(len(ROWS) == 56 * 8, "A4", f"期望面 {len(ROWS)} 行 = 56 表 × 8 项")
check(not _BLOCKED, "A5", f"防回填硬闸：读取产物 S6_* 次数={len(_BLOCKED)}（必须 0）")
n_hum = sum(1 for p in prof if HUM[(p["表英文名称"], p["数据库名"].strip())])
check(n_hum == 10, "A6", f"人工判据行 {n_hum}（必须 10，与 QC A7 覆盖面一致）")
n_rep_bid = sum(1 for p in prof if ROLE[(p["表英文名称"], p["数据库名"].strip())] == "报表观测"
                and any("basic_id" in x for x in fld[(p["表英文名称"], p["数据库名"].strip())]))
check(n_rep_bid == 15, "A7", f"报表观测 20 表中含 BASIC_ID {n_rep_bid} 表（15/20，逐行分述）")

OUT = f"{AUD}/R1_S6_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "表名", "库名", "比对项", "期望值"])
    w.writerows(ROWS)
with open(f"{AUD}/R1_S6_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}; md5={md5(OUT)[:8]}")
sys.exit(1 if bad else 0)
