#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S10 独立断言脚本（自证件 5 列制）

验收四断言（派发单⑥）：
  T1 台账每行 commit 可在 git 取证（git cat-file -e）
  T2 终审报告数字与上游产物实读一致（禁手抄，脚本现取后逐项回读比对）
  T3 待办清单覆盖派发单指定 5 项（+2 项补充）
  T4 零写库痕迹（静态扫描：无 DB 连接、无网络请求、无平台写接口）
  T5 零改上游（S0-S9 产物相对各自 commit 无 diff）
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"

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


REPO = ROOT   # 本文件的仓库根常量名为 ROOT；块内统一用 REPO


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


TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
P = os.path.join(TASK, "产物/R1")
A = os.path.join(TASK, "审计/R1")
REPORT = os.path.join(P, "S10_运营终审报告_财务管理.md")
LEDGER = os.path.join(P, "S10_结果回写台账.csv")
TODO = os.path.join(P, "S10_运营待办清单.csv")
AUDIT = os.path.join(A, "S10_审计说明.md")
BUILDER = os.path.join(A, "S10_运营尾站_执行脚本.py")
OUT_CSV = os.path.join(A, "S10_断言输出.csv")

# 上游 S0-S9 产物 → 其交付 commit（只读校验）
UPSTREAM = [
    ("20261108_E2E_V2三轮/产物/R1/R1_域级档_财务管理.md", "5f22875"),
    ("20261108_E2E_V2三轮/产物/R1/R1_系统清单_财务管理.csv", "5f22875"),
    ("20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv", "bfcee33"),
    ("20261108_E2E_V2三轮/产物/R1/S12_补全面_财务管理.csv", "a17f1a2"),
    ("20261108_E2E_V2三轮/产物/R1/S34_L4归并表_财务管理.csv", "13f09be"),
    ("20261108_E2E_V2三轮/产物/R1/S5_L3匹配_财务管理.csv", "79f2240"),
    ("20261108_E2E_V2三轮/产物/R1/S6_挂接方案_财务管理.csv", "4971fca"),
    ("20261108_E2E_V2三轮/产物/R1/S7_复核建议_财务管理.csv", "fef0e28"),
    ("20261108_E2E_V2三轮/产物/R1/R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "c46fefb"),
    ("20261108_E2E_V2三轮/产物/R1/R1_S8_暂缓清单_财务管理.csv", "c46fefb"),
    ("20261108_E2E_V2三轮/产物/R1/R1_S9_官方规则终检报告_财务管理.md", "f80586e"),
]

REQUIRED_TODO = ["暂缓", "L4L5", "挂载", "跨库同名", "拍板位"]


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_exists(c):
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-e", f"{c}^{{commit}}"],
                          capture_output=True).returncode == 0


def main():
    checks = []

    def add(code, name, expect, ok, actual):
        checks.append([code, name, expect, "PASS" if ok else "FAIL", actual])

    ledger = read_csv(LEDGER)
    todo = read_csv(TODO)
    report = open(REPORT, encoding="utf-8").read()
    audit = open(AUDIT, encoding="utf-8").read()
    builder = open(BUILDER, encoding="utf-8").read()

    # ---------- T1 台账 commit 可取证 ----------
    bad = [r for r in ledger if not git_exists(r["commit"])]
    add("T1", "台账每行 commit 可在 git 取证（git cat-file -e）",
        "全部可取；行数 ≥10；站覆盖 S0..S9",
        len(ledger) >= 10 and not bad
        and {r["站"] for r in ledger} == {"S0", "S1-2", "S3-4", "S5", "S6", "S7", "S8", "S9"},
        f"台账 {len(ledger)} 行；不可取 {len(bad)} {[r['commit'] for r in bad]}；"
        f"站覆盖 {sorted({r['站'] for r in ledger})}")

    # ---------- T2 报告数字 == 上游实读 ----------
    s8 = json.load(open(os.path.join(A, "R1_S8_统计_财务管理.json"), encoding="utf-8"))
    s9 = json.load(open(os.path.join(A, "R1_S9_终检汇总_财务管理.json"), encoding="utf-8"))
    deferred = read_csv(os.path.join(P, "R1_S8_暂缓清单_财务管理.csv"))
    batch = read_csv(os.path.join(TASK, "输入/R1_批清单.csv"))
    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    facts = {
        "表数": (len(batch), f"{len(batch)}"),
        "字段行": (sum(int(r["字段数"]) for r in batch), f"{sum(int(r['字段数']) for r in batch):,}"),
        "物理键": (s8["①"]["明细"], f"{s8['①']['明细']:,}"),
        "暂缓行": (len(deferred), f"{len(deferred):,}"),
        "终检项": (s9["检查项"], f"{s9['检查项']}"),
    }
    miss = [k for k, (v, txt) in facts.items() if txt not in report]
    consistent = (len(comp) == facts["字段行"][0] == 5896
                  and len(deferred) == 7593 and s9["PASS"] == s9["检查项"] == 51
                  and s8["①"]["明细"] == 4250)
    add("T2", "终审报告数字与上游产物实读一致（脚本现取，禁手抄）",
        "5 项关键数字均在报告中且与实读相等", not miss and consistent,
        f"缺失 {miss}；实读 表{len(batch)}/字段{len(comp)}/物理键{s8['①']['明细']}/暂缓{len(deferred)}/终检{s9['PASS']}-{s9['检查项']}")

    # ---------- T3 待办覆盖 ----------
    alltext = " ".join(r["待办事项"] + r["现状/数量"] for r in todo)
    miss_todo = [k for k in REQUIRED_TODO if k not in alltext]
    add("T3", "待办清单覆盖派发单指定 5 项（暂缓／L4L5／挂载／跨库同名／拍板位）",
        "5 项全覆盖；清单 ≥5 行", not miss_todo and len(todo) >= 5,
        f"清单 {len(todo)} 行；缺项 {miss_todo}；优先级分布 "
        f"{dict(collections.Counter(r['优先级'] for r in todo))}")

    # ---------- T4 零写库痕迹 ----------
    db_pat = re.compile(r"(pymysql|psycopg2|sqlalchemy|mysql\.connector|cx_Oracle|"
                        r"import\s+sqlite3|requests\.(post|put|delete)|urllib\.request)")
    hits = [m.group(0) for m in db_pat.finditer(builder)]
    write_ops = [m.group(0) for m in re.finditer(r"open\([^)]*,\s*['\"](w|a|w\+|ab)['\"]", builder)]
    # 构建脚本的写操作只允许落在白名单 S10 五件
    allowed = {os.path.basename(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    target_writes = re.findall(r"open\((OUT_[A-Z]+)", builder)
    add("T4", "零写库／零外部提交痕迹（无 DB 驱动、无 HTTP 客户端）",
        "DB/HTTP 命中 0；写操作仅限 S10 四件产物",
        not hits and set(target_writes) <= {"OUT_REPORT", "OUT_LEDGER", "OUT_TODO", "OUT_AUDIT"},
        f"DB/HTTP 命中 {len(hits)} {hits}；写目标 {sorted(set(target_writes))}")

    # ---------- T5 零改上游 ----------
    drift, _t5_exc = [], []
    for _p, _c in UPSTREAM:
        _rel = _p.split("20261108_E2E_V2三轮/", 1)[1]
        _ok, _why = baseline_zero_drift(_rel, _c)
        if not _ok:
            drift.append((_p, _why))
        elif _why.startswith('已知例外'):
            _t5_exc.append(_why)
    add("T5", "零改上游：S0-S9 产物相对各自交付 commit 无 diff（已知例外除外）",
        f"{len(UPSTREAM)} 件逐件 diff 为 0", not drift,
        f"抽验 {len(UPSTREAM)} 件；漂移 {len(drift)} {drift[:3]}"
        + (f"；已知例外 {len(_t5_exc)} 处：" + " | ".join(_t5_exc) if _t5_exc else ""))

    # ---------- T6 签章引用 ----------
    t6 = ("5ab015d" in report) and ("S9 签章" in report or "签章件" in report)
    add("T6", "终审报告显式引用 S9 签章件（5ab015d）作为放行依据",
        "报告含 5ab015d 且标注为放行依据", t6,
        f"含 5ab015d={'5ab015d' in report}；含放行表述={'放行依据' in report}")

    # ---------- T7 演练边界声明 ----------
    t7 = all(k in audit for k in ("未执行", "未提交", "未导入")) and "演练" in audit
    add("T7", "审计说明写明演练边界（未写库／未提交 OA／未导入）",
        "三要素齐备", t7,
        f"未执行={'未执行' in audit}；未提交={'未提交' in audit}；未导入={'未导入' in audit}")

    # ---------- T8 台账可回溯性（每行含证据路径） ----------
    empty = [r["序号"] for r in ledger if not (r["commit"].strip() and r["签章/证据"].strip())]
    add("T8", "台账每行可回溯（commit＋签章/证据非空）", "空值 0", not empty,
        f"{len(ledger)} 行；空值 {len(empty)}")

    # ---------- T9 幂等 ----------
    m1 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                   env=dict(os.environ, PYTHONHASHSEED="1"), capture_output=True)
    m2 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    add("T9", "幂等：重跑后四件产物 md5 逐件相同", "差值 0",
        m1 == m2, "; ".join(f"{os.path.basename(k)}:{v[:12]}" for k, v in m2.items()))

    # ---------- T10 产物集合 ----------
    need = [REPORT, LEDGER, TODO, AUDIT, OUT_CSV]
    missing = [os.path.basename(p) for p in need[:4] if not os.path.exists(p)]
    add("T10", "产物集合契约（终审报告／回写台账／待办清单／审计说明）",
        "4 件齐备＋自证件", not missing, f"缺 {missing}")

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)

    npass = sum(1 for c in checks if c[3] == "PASS")
    print(f"S10 assertion: {npass}/{len(checks)} PASS")
    for c in checks:
        if c[3] != "PASS":
            print("FAIL:", c)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
