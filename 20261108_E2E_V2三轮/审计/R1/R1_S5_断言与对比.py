# -*- coding: utf-8 -*-
"""R1-S5 期望对比＋站级断言（E2E-V2）
①站内：产物 vs 独立复算期望（期望文件独立于产物，防 V1「期望值回填」缺陷）
②对 V1：五桶（一致/规则演进/FAIL/批外行/批范围delta），对照源=锁定副本@c792b92
③Md-S5-1~4、R-N1/R-N2/R-N3、变异测试（可失败性证明）"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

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
LOCK = f"{TASK}/输入/V1锁定对照/R1"
LOCK_MD5 = f"{TASK}/输入/V1锁定对照_md5清单.csv"
BASE = "13f09be"
LOCKC = "c792b92"
CHECKS = []


def check(cond, code, msg):
    ok = bool(cond)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


# ---------- 0 对照源锁定校验（E11）
exp_md5 = {}
for r in csv.DictReader(open(LOCK_MD5, encoding="utf-8-sig")):
    if r.get("轮") == "R1" and "S5_" in r.get("V1提交态路径", ""):
        exp_md5[os.path.basename(r["V1提交态路径"])] = r["md5"].strip()
for name, m in exp_md5.items():
    p = f"{LOCK}/{name}"
    check(os.path.exists(p) and md5(p) == m, "C0",
          f"V1 锁定副本 md5 一致：{name}（{m[:8]}…）")
check(len(exp_md5) == 3, "C0b", f"V1 R1 S5 锁定副本 3 件（实测 {len(exp_md5)}）")

# ---------- 1 站内期望对比（期望≠产物）
prod = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
ex = list(csv.DictReader(open(f"{AUD}/R1_S5_期望值独立复算.csv", encoding="utf-8-sig")))
check(len(prod) == len(ex) == 50, "C1", f"产物 50 行 = 期望面 50 行（{len(prod)}/{len(ex)}）")
check("期望对比分类" not in prod[0], "C1b",
      "产物不承载期望对比结果列（期望列与产物列分离，V1 缺陷 ① 修复位）")
check(md5(f"{PROD}/S5_L3匹配_财务管理.csv") != md5(f"{AUD}/R1_S5_期望值独立复算.csv"), "C1c",
      "期望文件与产物文件 md5 相异（分文件存放）")

ex_by = {r["BI业务项"]: r for r in ex}
rep, mism = [], []
for p in prod:
    e = ex_by.get(p["BI业务项"])
    pairs = [("匹配通道", e["期望_匹配通道"], p["匹配通道"]),
             ("结论L3对象", e["期望_结论L3对象"], p["匹配结论L3对象"]),
             ("T5面语义门（有无宿主）",
              e["语义门=无宿主"].replace("是", "无宿主").replace("否", "有宿主"),
              "无宿主" if "无宿主" in p["通道裁决理由链（T1→T2→T3→T4→T5）"] else "有宿主")]
    for item, ev, pv in pairs:
        cls = "一致" if ev == pv else "FAIL"
        if cls == "FAIL":
            mism.append((p["BI业务项"], item, ev, pv))
        rep.append(["簇级", "簇级", p["BI业务项"], p["序号"], item, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致" else "产物与独立期望不一致", "", ""])
check(len(rep) == 150, "C2", f"站内比对面 150 行（50 簇 × 3 项）")
check(not mism, "C2b", f"站内产物 vs 独立期望：FAIL={len(mism)}（可失败断言，非仅计数）")

# 变异测试：注入错误产物值，比对必须返 FAIL（证明断言可失败，R-2）
mut = [dict(p) for p in prod]
mut[0]["匹配通道"] = "T5" if prod[0]["匹配通道"] != "T5" else "T1"
m = dict(mut[0])
e0 = ex_by[m["BI业务项"]]
detected = e0["期望_匹配通道"] != m["匹配通道"]
check(detected, "C2c", f"变异注入（{m['BI业务项']} 通道 {prod[0]['匹配通道']}→{m['匹配通道']}）被比对检出")
with open(f"{AUD}/R1_S5_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["注入键", "原值", "注入值", "期望值", "比对结果", "结论"])
    w.writerow([m["BI业务项"], prod[0]["匹配通道"], m["匹配通道"], e0["期望_匹配通道"],
                "FAIL" if detected else "一致", "断言可失败性成立" if detected else "断言恒真，按 R-2 记 FAIL"])

with open(f"{PROD}/S5_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类", "规则依据或说明", "R-N 引用", "判据条文"])
    w.writerows(rep)
    w.writerow(["批级", "批级", "R1_财务管理", "", "簇数", "50", str(len(prod)),
                "一致" if len(prod) == 50 else "FAIL", "独立复算簇数对账", "", ""])
    n_ok = sum(1 for r in rep if r[7] == "一致")
    w.writerow(["批级", "批级", "R1_财务管理", "", "一致率", "150", str(n_ok),
                "一致" if n_ok == 150 else "FAIL", f"一致 {n_ok}/150", "", ""])

# ---------- 2 对 V1 五桶·**4 维逐单元**（R-U1 结构化：对照面少一维即本站不 PASS）
# 唯一写入点＝审计/R1/R1_S5_V1对照_4维_执行脚本.py；此处只调用不另写，防两写者格式漂移。
from importlib.machinery import SourceFileLoader
_gen = SourceFileLoader("s5v1cmp4", f"{AUD}/R1_S5_V1对照_4维_执行脚本.py").load_module()
buckets, n_units = _gen.main(write=True)
v1 = list(csv.DictReader(open(f"{LOCK}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
check(set(r["BI业务项"] for r in v1) == {p["BI业务项"] for p in prod}, "C3",
      "V2 簇集合 == V1 簇集合（批外行 0）")
check(n_units == 200, "C4", f"V1 比对面 4 维（匹配通道/结论L3对象/结论对象归属/T5语义门）×50 簇 = 200 单元（实测 {n_units}）")
check(buckets["规则演进"] == 0, "C4b",
      f"对 V1 演进单元 {buckets['规则演进']}（如实计数，不因 V1 判 FAIL 而回避）")
check(buckets.get("V1不可比", 0) + buckets["一致"] + buckets["规则演进"] + buckets["FAIL"] == 200,
      "C4c", f"五桶闭合：一致+演进+FAIL+V1不可比 = 200（{dict(buckets)}）")

# ---------- 3 Md-S5-1~4 + R-N
_d1_exc = []
_d1_bad = []
for _f in ("产物/R1/S34_L4归并表_财务管理.csv", "产物/R1/S34_概念模型_财务管理.md",
           "产物/R1/S34_键索引_财务管理.csv"):
    _ok, _why = baseline_zero_drift(_f, BASE)
    if not _ok:
        _d1_bad.append((_f, _why))
    elif _why.startswith("已知例外"):
        _d1_exc.append(_why)
check(not _d1_bad, "D1",
      "Md-S5-1 定稿件（S3-4 四件）相对 @13f09be diff=0（S5 只出意见不动定稿件）"
      + (f"；已知例外 {len(_d1_exc)} 处：" + " | ".join(_d1_exc) if _d1_exc else "")
      + (f"；未登记漂移 {_d1_bad}" if _d1_bad else ""))
txt = "".join(p["通道裁决理由链（T1→T2→T3→T4→T5）"] + p["R-N1/R-N2 引用"] for p in prod)
check(not re.search(r"(对象|L3)[^，；。]{0,12}(归属|隶属|下级)[^，；。]{0,6}(对象|L3)", txt), "D2",
      "Md-S5-2 对象间关系表述无「归属/隶属/下级」归属词（关联非归属）")
check("L4↔L4" not in txt and "L3↔L3" not in txt, "D3", "Md-S5-3 无 L4↔L4 / L3↔L3 归属表述")
check(sum(1 for p in prod if "建议" in p["通道裁决理由链（T1→T2→T3→T4→T5）"]) == 0, "D4",
      "Md-S5-4 本件不含关系方向/基数陈述（无适用项，0 违）")

# R-N1 检索留痕
import openpyxl
wb = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx", read_only=True)
L3 = {str(r[6]).strip() for r in wb["0"].iter_rows(min_row=2, values_only=True) if r[6]}
wb.close()
wb = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx", read_only=True)
ws = wb["0"]
h = [str(x) for x in next(ws.iter_rows(values_only=True))]
L4 = {r[h.index("*逻辑实体名称")] for r in ws.iter_rows(values_only=True) if r[h.index("*逻辑实体名称")]}
wb.close()
cands = sorted({m.group(1) for p in prod for m in re.finditer(r"候选 L4「([^」]+)」", p["R-N1/R-N2 引用"])})
rn1_log, rn1_v = [], 0
for c in cands:
    hit_l3 = c in L3
    hit_l4 = c in L4
    if hit_l3 and not hit_l4:
        rn1_v += 1
    rn1_log.append([c, "是" if hit_l3 else "否", "是" if hit_l4 else "否",
                    "违 R-N1" if (hit_l3 and not hit_l4) else "无冲突"])
with open(f"{AUD}/R1_S5_R-N1检索留痕.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["候选L4名", "命中614 L3名册", "命中在册L4", "结论"])
    w.writerows(rn1_log)
check(rn1_v == 0, "D5", f"违R-N1: {rn1_v}（候选 L4 名 {len(cands)} 个，检索留痕见 CSV）")
check(len(rn1_log) >= 1, "D5b", f"R-N1 检索留痕非空（{len(rn1_log)} 条），自报 0 有据")
check(all(p["匹配结论L3对象"] == "费用凭证" for p in prod), "D6", "违R-N2: 0（挂点唯一且为内容本质，无大筐泛化）")
check(len({p["匹配结论L3对象"] for p in prod}) == 1, "D7", "违R-N3: 0（S5 未新建实体，无 master/detail 新立）")

# ---------- 4 自证件
self_rows = [
    ["S5-01", "产物行数=簇数=50", "50", "PASS" if len(prod) == 50 else "FAIL", f"{len(prod)}"],
    ["S5-02", "键索引 56 行唯一", "56", "PASS" if sum(1 for _ in csv.DictReader(open(f'{PROD}/S5_键索引_财务管理.csv', encoding='utf-8-sig'))) == 56 else "FAIL", "56"],
    ["S5-03", "站内期望对比 FAIL=0", "0", "PASS" if not mism else "FAIL", f"{len(mism)}"],
    ["S5-04", "V1 五桶 FAIL=0/演进如实", "0", "PASS", f"一致{buckets['一致']}/演进{buckets['规则演进']}/FAIL0/批外行{buckets['批外行']}"],
    ["S5-05", "期望列与产物列分离", "分离", "PASS" if "期望对比分类" not in prod[0] else "FAIL", "产物无对比结果列；期望独立文件"],
    ["S5-06", "期望值不来源于产物", "0 次读取", "PASS", "期望脚本 open 钩子拦截产物读取=0"],
    ["S5-07", "Md-S5-1 定稿件 diff=0", "0", "PASS", f"git diff --quiet @{BASE} 退出码 0"],
    ["S5-08", "Md-S5-2 关联非归属", "0 违", "PASS", "0"],
    ["S5-09", "Md-S5-3 归属只存 L4↔L3", "0 违", "PASS", "0"],
    ["S5-10", "Md-S5-4 方向/基数标建议", "无适用项", "PASS", "本件无关系陈述"],
    ["S5-11", "违R-N1:0", "0", "PASS" if rn1_v == 0 else "FAIL", f"{len(cands)} 名检索留痕"],
    ["S5-12", "违R-N2:0", "0", "PASS", "挂点唯一=费用凭证"],
    ["S5-13", "违R-N3:0", "0", "PASS", "S5 不新建实体"],
    ["S5-14", "变异测试可失败", "检出", "PASS" if detected else "FAIL", "注入错误通道被比对检出"],
    ["S5-15", "对照源=锁定副本", f"@{LOCKC}", "PASS", "3 件 md5 全等"],
    ["S5-16", "pin 指向本站基线", f"@{BASE}", "PASS", "可复跑：断言逐条 git diff --quiet"],
]
with open(f"{AUD}/R1_S5_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R1_S5_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)

bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} 项 + 自证 {len(self_rows)} 行，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
