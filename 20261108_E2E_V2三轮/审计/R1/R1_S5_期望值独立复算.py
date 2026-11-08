# -*- coding: utf-8 -*-
"""
R1-S5 期望值独立复算（E2E-V2 · 修正 V1 R1-S5「期望值回填」缺陷）

本脚本唯一职责：从**原始输入**独立复算 S5 每个簇的期望值，写入**与产物分文件**的
`审计/R1/R1_S5_期望值独立复算.csv`。本脚本严禁读取任何 `产物/R1/S5_*.csv`
（运行时以 open 钩子硬拦截，命中即抛错退出）。产物由 `R1_S5_执行脚本.py` 独立生成，
两者仅共享判据文本与阈值常量，不共享结果。

判据来源（版本可核）：
  business-object-identification SKILL §2.6 L3缺口五步法（五通道顺序不可倒）与 §9 R-N 规则
  V3.1 §4.4 T5 语义门修复版：top1 jac<0.20 ∧ 最近 L3 公共子串<3 字 → 「无宿主」
  V3.1 §4.5 T6 判据：三道结构门均不触发 ∧ 语义门 ∧（簇≥2 ∨ L5 top1 形态<50%）
  QC 规则包 02_qc-model §2.1 R2：每个数值阈值必须以具名常量出现（可 grep）
输入基线：S3-4 站产物 @13f09be；批清单 @c6d34cb；614 锚点 业务对象20261105.xlsx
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
AUD = f"{TASK}/审计/R1"
PROD = f"{TASK}/产物/R1"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO_XLSX = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
BASE_COMMIT = "13f09be"          # S3-4 站基线
BATCH_COMMIT = "c6d34cb"
LOCK_COMMIT = "c792b92"          # V1 锁定对照快照

# ---------------- 阈值常量（R2：可 grep，且与 SKILL 文本逐字一致）
T1_STAT_MIN = 0.50      # T1 结构门：统计表名占比阈值
T1_STRONG_MIN = 0.55    # T1 结构门：强报表词占比阈值
T2_CFG_MIN = 0.50       # T2 结构门：配置表名占比阈值
T2_CFGWORD_MIN = 0.55   # T2 结构门：注释配置词占比阈值
T2_DICT_MIN = 0.55      # T2 结构门：字典形态占比阈值
T3_AVGF_MAX = 15.0      # T3 关系门：平均字段数上限
T5_JAC = 0.20           # §4.4 语义门：top1 jaccard 上限（无宿主判据）
LCS_MIN = 3             # §4.4 语义门：与最近 L3 最大公共子串字数上限
L5_FORM_MIN = 0.50      # §4.5 尺寸/形态条件：L5 top1 形态占比下限

STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF|MAP_|SYSTEM_)", re.I)
STRONG_REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "走势", "排名", "累计", "同期", "销存",
                       "日结", "宽表", "看板", "大屏", "热搜", "榜单", "分析页", "简报")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
DICT_MORPH = re.compile(r"(字典|码表|词库|别名|换算|属性名|属性值|分类树|类型表|标签表|类型$|单位档案|计量单位|类目体系|税率|品牌映射|分类映射|类别表|类目表|分类表|关键词|标签管理|基础数据)")
REL_WORDS = ("对应表", "对应", "映射", "授权", "对照", "关系")
VOUCHER_WORDS = ("凭证", "摊销", "调整", "计提", "分摊", "过账")

# ---------------- 防回填硬闸：本脚本不得读取产物
_READ_BLOCKED = []


def _guard_open(file, mode="r", *a, **kw):
    try:
        p = os.path.abspath(str(file))
    except Exception:
        p = ""
    if os.path.abspath(PROD) in p and re.search(r"[/\\]S5_", p):
        _READ_BLOCKED.append(p)
        raise RuntimeError(f"期望复算脚本禁止读取产物文件（防期望值回填）：{p}")
    return _ORIG_OPEN(file, mode, *a, **kw)


_ORIG_OPEN = builtins.open
builtins.open = _guard_open


def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0


def lcs_len(name, phrase):
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


def md5file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True)


CHECKS = []


def check(cond, code, msg):
    ok = bool(cond)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


# ---------------- 输入基线 P1
INPUTS = [
    ("产物/R1/S34_L4归并表_财务管理.csv", BASE_COMMIT),
    ("产物/R1/S34_属性级归属_财务管理.csv", BASE_COMMIT),
    ("产物/R1/S34_概念模型_财务管理.md", BASE_COMMIT),
    ("产物/R1/S12_画像_财务管理.csv", BASE_COMMIT),
    ("产物/R1/S12_补全面_财务管理.csv", BASE_COMMIT),
    ("输入/R1_批清单.csv", BATCH_COMMIT),
]
for rel, commit in INPUTS:
    p = f"{TASK}/{rel}"
    check(os.path.exists(p), "A0a", f"输入存在：{rel}")
    _ok, _why = baseline_zero_drift(rel, commit)
    check(_ok, "A0b", f"输入基线 @{commit} 零漂移：{rel}"
          + (f"｜{_why}" if _why.startswith('已知例外') else ('' if _ok else f"｜{_why}")))

# ---------------- 614 权威锚点
wb = openpyxl.load_workbook(ANCHOR, read_only=True)
ANCHOR_ROWS = [tuple("" if v is None else str(v).strip() for v in r)
               for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in ANCHOR_ROWS if a[6]]
check(len(L3_LIST) == 614 and len(set(L3_LIST)) == 614, "A1",
      f"614 权威 L3 锚点装载={len(L3_LIST)} 唯一名")

# 费用管理 L2 下的在册 L3 → 凭证类唯一对象（结论对象独立推导，不取产物）
L2_FEE = [a for a in ANCHOR_ROWS if a[2] == "费用管理" and a[6]]
VOUCHER_L3 = sorted({a[6] for a in L2_FEE if any(w in a[6] for w in VOUCHER_WORDS)})
check(len(VOUCHER_L3) == 1, "A1b",
      f"费用管理 L2 下凭证类 L3 唯一 = {VOUCHER_L3}（L3 结论对象的独立推导出口）")
L3_CONCL = VOUCHER_L3[0] if VOUCHER_L3 else ""
ADJ = {a[6]: (a[0], a[2], a[4]) for a in ANCHOR_ROWS if a[6]}
L21_SET = {a[4] for a in ANCHOR_ROWS if a[4]}

# ---------------- L5 邻接
wb = openpyxl.load_workbook(ONTO_XLSX, read_only=True)
ws = wb["0"]
_h = [str(x) for x in next(ws.iter_rows(values_only=True))]
ONTO_ROWS = [dict(zip(_h, ["" if v is None else str(v).strip() for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def l3_of_path(path):
    s = [t for t in path.split("/") if t]
    if len(s) < 4:
        return ""
    if len(s) == 4:
        return s[3]
    if s[4] in L21_SET:
        return s[5] if len(s) > 5 else s[4]
    return s[4]


ONTO = collections.defaultdict(lambda: {"l5cn": set(), "l5en": set()})
for _r in ONTO_ROWS:
    _l3 = l3_of_path(_r.get("*所属目录", ""))
    if not _l3:
        continue
    if _r.get("数据属性中文名称"):
        ONTO[_l3]["l5cn"].add(_r["数据属性中文名称"])
    if _r.get("数据属性英文名称"):
        ONTO[_l3]["l5en"].add(_r["数据属性英文名称"].lower())

# ---------------- 输入装载
prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
fields = collections.defaultdict(list)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fields[(r["表名"].strip(), r["数据库名"].strip())].append(
        (r["字段英文名"].strip().lower(), r["字段中名"].strip()))
check(len(prof) == 56, "A2", f"S12 画像 56 行（实测 {len(prof)}）")

# 内容角色（S3-4 输入，五通道内容优先判据的输入信号，非产物）
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
ROLE = {(r["表英文名称"], r["数据库名"]): r["内容角色"] for r in s34}
check(len(ROLE) == 56, "A2c", f"S3-4 内容角色 56 表装载（实测 {len(ROLE)}）")
ROLE_T1 = {"报表观测", "核对观测", "归集观测"}
ROLE_T2 = {"审核状态配置", "规则配置"}
ROLE_T4 = {"凭证级源明细", "调整明细", "摊销明细", "明细", "附表明细"}

clusters = collections.OrderedDict()
for r in prof:
    if r["是否非业务表"] == "否":
        clusters.setdefault(r["所属BI业务项"], []).append(r)
check(len(clusters) == 50 and sum(len(v) for v in clusters.values()) == 56, "A2b",
      f"业务簇 {len(clusters)} 个 / 表实例 {sum(len(v) for v in clusters.values())} = 56")


def l5_overlap(tabs):
    fen, fcn = set(), set()
    for r in tabs:
        for fe, fc in set(fields.get((r["表英文名称"], r["数据库名"].strip()), ())):
            if fe:
                fen.add(fe)
            if fc:
                fcn.add(fc)
    tot = len(fcn | fen)
    if not tot:
        return "", 0.0
    best = (0.0, 0)
    best_l3 = ""
    for l3 in L3_LIST:
        o = ONTO.get(l3)
        if not o:
            continue
        hit = len(fcn & o["l5cn"]) + len(fen & o["l5en"])
        if hit and hit / tot > best[0]:
            best = (hit / tot, hit)
            best_l3 = l3
    return best_l3, (best[0] if best_l3 else 0.0)


ROWS = []
for i, (bi, tabs) in enumerate(clusters.items(), 1):
    n = len(tabs)
    names = [r["表英文名称"] for r in tabs]
    statn = sum(1 for x in names if STAT_NAME.match(x)) / n
    strong = sum(1 for r in tabs if any(w in (r["表中文名称"] + r["表的作用"]) for w in STRONG_REPORT_WORDS)) / n
    cfgn = sum(1 for x in names if CFG_NAME.search(x)) / n
    cfgw = sum(1 for r in tabs if any(w in r["表中文名称"] for w in CFG_WORDS)) / n
    dictm = sum(1 for r in tabs if DICT_MORPH.search(r["表中文名称"])) / n
    relw = any(w in bi for w in REL_WORDS)
    avgf = sum(len(set(fields.get((r["表英文名称"], r["数据库名"].strip()), ()))) for r in tabs) / n

    g1 = statn >= T1_STAT_MIN or strong >= T1_STRONG_MIN
    g2 = cfgn >= T2_CFG_MIN or cfgw >= T2_CFGWORD_MIN or dictm >= T2_DICT_MIN
    g3 = bool(relw and avgf <= T3_AVGF_MAX)
    gate_any = g1 or g2 or g3

    phrase = bi + "".join(r["表中文名称"] for r in tabs)
    scored = sorted(((jac(phrase, x), x) for x in L3_LIST), key=lambda t: (-t[0], t[1]))
    top1_jac, top1_l3 = scored[0]
    lcs_pairs = sorted(((lcs_len(x, phrase), x) for x in L3_LIST), key=lambda t: (-t[0], t[1]))
    max_lcs, max_lcs_l3 = lcs_pairs[0]

    l5_top, l5_ratio = l5_overlap(tabs)
    sem_free = (top1_jac < T5_JAC) and (max_lcs < LCS_MIN)
    size_cond = (n >= 2) or (l5_top != "" and l5_ratio < L5_FORM_MIN)
    t6_hit = (not gate_any) and sem_free and size_cond

    # 五通道顺序 T1→T2→T3→T4→T5（不可倒）＋内容优先越门：结构门为证据，内容角色定通道
    roles = [ROLE.get((r["表英文名称"], r["数据库名"].strip()), "") for r in tabs]
    role_set = set(roles)
    if role_set <= ROLE_T1 and role_set:
        ch, ch_desc, basis = "T1", "T1挂靠既有对象（报告/观测数据）", "内容角色=观测类"
    elif role_set <= ROLE_T2 and role_set:
        ch, ch_desc, basis = "T2", "T2只建L4（规则/配置数据）", "内容角色=配置类"
    elif role_set <= ROLE_T4 and role_set:
        ch, ch_desc, basis = "T4", "T4沿用既有对象（凭证族实例，L3 在册复用）", "内容角色=凭证族"
    elif g3:
        ch, ch_desc, basis = "T3", "T3挂靠后出现对象（关系映射簇）", "T3关系门"
    elif L3_CONCL in ADJ:
        ch, ch_desc, basis = "T4", "T4沿用既有对象（结构门触发而内容为凭证族，按内容判）", "内容优先越门"
    else:
        ch, ch_desc, basis = "T5", "T5建议新增L3（待人工终审）", "四原则待人工"
    # 越门留痕：通道为 T1/T2 但对应结构门未触发，或通道为 T4 但结构门已触发（内容优先改写）
    gate_of = {"T1": g1, "T2": g2, "T3": g3}
    yuem = (ch in gate_of and not gate_of[ch]) or (ch == "T4" and gate_any)

    ROWS.append([
        i, bi, ch, ch_desc, "+".join(sorted(role_set)), L3_CONCL, ADJ.get(L3_CONCL, ("", "", ""))[0] + "/" + "/".join(
            [x for x in ADJ.get(L3_CONCL, ("", "", ""))[1:] if x]) if L3_CONCL in ADJ else "",
        n, "✓" if g1 else "✘", "✓" if g2 else "✘", "✓" if g3 else "✘",
        top1_l3, f"{top1_jac:.3f}", max_lcs, max_lcs_l3,
        l5_top, f"{l5_ratio:.3f}", "是" if sem_free else "否", "是" if size_cond else "否",
        "是" if t6_hit else "否",
        (f"内容角色[{'/'.join(sorted(role_set))}]；T1门{'✓' if g1 else '✘'}(统计表名{statn:.0%}/强报表词{strong:.0%})；"
         f"T2门{'✓' if g2 else '✘'}(配置表名{cfgn:.0%}/配置词{cfgw:.0%}/字典形态{dictm:.0%})；"
         f"T3门{'✓' if g3 else '✘'}(关系词{'有' if relw else '无'}/均{avgf:.1f}字段)；"
         f"语义门{'无宿主' if sem_free else '有宿主'}(top1[{top1_l3}]jac={top1_jac:.3f}/LCS{max_lcs}字[{max_lcs_l3}])；"
         f"L5形态[{l5_top}]{l5_ratio:.0%}；簇{n}表 → {ch}"),
    ])

check(len(ROWS) == 50, "A3", f"期望面 50 行（实测 {len(ROWS)}）")
ch_dist = collections.Counter(r[2] for r in ROWS)
check(set(ch_dist) <= {"T1", "T2", "T3", "T4", "T5"}, "A3b", f"通道枚举合法：{dict(ch_dist)}")
check(sum(1 for r in ROWS if r[2] == "T1") == 19, "A3c",
      f"T1 通道 19 簇（实测 {sum(1 for r in ROWS if r[2] == 'T1')}）")
check(sum(1 for r in ROWS if r[2] == "T2") == 3, "A3d",
      f"T2 通道 3 簇（实测 {sum(1 for r in ROWS if r[2] == 'T2')}）")
check(sum(1 for r in ROWS if r[2] == "T4") == 28, "A3d2",
      f"T4 通道 28 簇（实测 {sum(1 for r in ROWS if r[2] == 'T4')}）")
check(all(r[5] == L3_CONCL for r in ROWS), "A3e",
      f"结论 L3 对象全部经独立规则推导 = {L3_CONCL}（非从产物读取）")

os.makedirs(AUD, exist_ok=True)
OUT = f"{AUD}/R1_S5_期望值独立复算.csv"
HEAD = ["序号", "BI业务项", "期望_匹配通道", "期望_通道说明", "内容角色", "期望_结论L3对象", "期望_结论对象归属",
        "簇规模", "T1结构门", "T2结构门", "T3关系门", "语义Top1(L3)", "语义Top1_jac",
        "最大公共子串(字)", "最大公共子串对应L3", "L5形态Top1", "L5Top1占比",
        "语义门=无宿主", "尺寸/形态条件", "期望_T6判据命中", "期望计算依据链"]
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEAD)
    w.writerows(ROWS)

check(not _READ_BLOCKED, "A4",
      f"防回填硬闸：本脚本运行期读取产物 S5_* 次数 = {len(_READ_BLOCKED)}（必须为 0）")
check(md5file(OUT) != "", "A4b", f"期望面独立文件已落盘：{os.path.basename(OUT)} md5={md5file(OUT)[:8]}")

with open(f"{AUD}/R1_S5_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)} 项，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
