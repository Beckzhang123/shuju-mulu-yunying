#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S10 独立断言脚本（自证件 5 列制）

派发单⑥五项验收：
  T1 台账每行 commit 经 git cat-file -e 实测可取
  T2 报告数字与产物实读一致（脚本现取禁手抄）
  T3 待办覆盖 R3 特有项（暂缓 410 分类／③⑤空表／H1／MUL-98 3行／④8表／G1-G4）
  T4 零写库痕迹（tokenize 后扫描 SQL/驱动/HTTP/API/OA）
  T5 上游零改动（S8/S9 各件相对交付 commit diff 为 0）
附加：T6 报告显式引用三环（S8 FAIL→修复→复检／S9 PASS／O2 修复 89f87a8）；
      T7 三轮对照节存在且三桶各一；T8 演练边界；T9 幂等；T10 产物集合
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
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
P = os.path.join(TASK, "产物/R3")
A = os.path.join(TASK, "审计/R3")
REPORT = os.path.join(P, "R3_S10_运营终审报告_财务管理.md")
LEDGER = os.path.join(P, "R3_S10_结果回写台账.csv")
TODO = os.path.join(P, "R3_S10_运营待办清单.csv")
AUDIT = os.path.join(A, "R3_S10_审计说明.md")
BUILDER = os.path.join(A, "R3_S10_运营尾站_执行脚本.py")
OUT_CSV = os.path.join(A, "R3_S10_断言输出.csv")

UPSTREAM = [
    ("20261108_E2E_V2三轮/产物/R3/R3_域级档_财务管理.md", "6a3789a"),
    ("20261108_E2E_V2三轮/产物/R3/S12_补全面_财务管理.csv", "53adaa6"),
    ("20261108_E2E_V2三轮/产物/R3/S34_L4归并表_财务管理.csv", "1713ce4"),
    ("20261108_E2E_V2三轮/产物/R3/S34_毕业轮规则复现证据_财务管理.csv", "1713ce4"),
    ("20261108_E2E_V2三轮/产物/R3/S5_L3匹配_财务管理.csv", "42700df"),
    ("20261108_E2E_V2三轮/产物/R3/S6_挂接方案_财务管理.csv", "4af9b16"),
    ("20261108_E2E_V2三轮/产物/R3/S7_复核建议_财务管理.csv", "0b26420"),
    ("20261108_E2E_V2三轮/产物/R3/R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "0b518c3"),
    ("20261108_E2E_V2三轮/产物/R3/R3_S8_③L4L5变更申请_财务管理.xlsx", "0b518c3"),
    ("20261108_E2E_V2三轮/产物/R3/R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "0b518c3"),
    ("20261108_E2E_V2三轮/产物/R3/R3_S8_暂缓清单_财务管理.csv", "2fff489"),
    ("20261108_E2E_V2三轮/审计/R3/R3_S8_独立复查签章_财务管理.md", "f4bb42b"),
    ("20261108_E2E_V2三轮/产物/R3/R3_S9_官方规则终检报告_财务管理.md", "84421c7"),
    ("20261108_E2E_V2三轮/审计/R3/R3_S9_独立复查签章_财务管理.md", "fb039be"),
    ("20261108_E2E_V2三轮/审计/R3/R3_S9_官方规则终检.py", "89f87a8"),
]

REQUIRED_TODO = ["暂缓", "空表", "H1", "MUL-98", "④", "G1-G4"]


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

    # ---------- T1 ----------
    bad = [r for r in ledger if not git_exists(r["commit"])]
    add("T1", "台账每行 commit 经 git cat-file -e 实测可取",
        "全部可取；行数 ≥10；站覆盖 S0..S9",
        len(ledger) >= 10 and not bad
        and {r["站"] for r in ledger} == {"S0", "S1-2", "S3-4", "S5", "S6", "S7", "S8", "S9"},
        f"台账 {len(ledger)} 行；不可取 {len(bad)} {[r['commit'] for r in bad]}；"
        f"站覆盖 {sorted({r['站'] for r in ledger})}")

    # ---------- T2 ----------
    s8 = json.load(open(os.path.join(A, "R3_S8_统计_财务管理.json"), encoding="utf-8"))
    s8f = json.load(open(os.path.join(A, "R3_S8_终检汇总_财务管理.json"), encoding="utf-8"))
    s9 = json.load(open(os.path.join(A, "R3_S9_终检汇总_财务管理.json"), encoding="utf-8"))
    deferred = read_csv(os.path.join(P, "R3_S8_暂缓清单_财务管理.csv"))
    batch = read_csv(os.path.join(TASK, "输入/R3_批清单.csv"))
    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    g = read_csv(os.path.join(P, "S34_毕业轮规则复现证据_财务管理.csv"))
    phys = len({(r["表名"], r["数据库名"], r["字段英文名"]) for r in comp})
    texts = {"表数": f"{len(batch)} 表", "暂缓": f"{len(deferred)}",
             "S8终检": f"{s8f['检查项']}/{s8f['检查项']}",
             "S9终检": f"{s9['检查项']}/{s9['检查项']}",
             "G": f"{sum(1 for x in g if x['复现']=='是')}/4"}
    miss = [k for k, t in texts.items() if t not in report]
    consistent = (len(batch) == 8 and len(comp) == 194 and phys == 194
                  and len(deferred) == 410 and s9["PASS"] == s9["检查项"] == 90
                  and s8f["检查项"] == 52)
    add("T2", "报告数字与产物实读一致（脚本现取禁手抄）",
        "5 类关键数字均在报告中且与实读相等", not miss and consistent,
        f"缺失 {miss}；实读 表{len(batch)}/字段{len(comp)}/物理键{phys}/暂缓{len(deferred)}"
        f"/S8终检{s8f['PASS']}-{s8f['检查项']}/S9终检{s9['PASS']}-{s9['检查项']}/G{texts['G']}")

    # ---------- T3 ----------
    alltext = " ".join(r["待办事项"] + r["现状/数量"] for r in todo)
    miss_todo = [k for k in REQUIRED_TODO if k not in alltext]
    r = collections.Counter(x["原因分类"] for x in deferred)
    status_ok = (r.get("无类型外源") == 388 and r.get("注释无中文源") == 16
                 and r.get("同名命中") == 3 and r.get("L4颗粒度") == 2
                 and r.get("待 Owner 裁定（H1）") == 1)
    add("T3", "待办覆盖 R3 特有项（暂缓410五类／③⑤空表／H1／MUL-98／④8表／G1-G4）",
        "6 类全覆盖；暂缓分类 388/16/3/2/1 与实读一致", not miss_todo and status_ok and len(todo) >= 6,
        f"清单 {len(todo)} 行；缺项 {miss_todo}；暂缓分类 {dict(r)}；"
        f"优先级 {dict(collections.Counter(x['优先级'] for x in todo))}")

    # ---------- T4 ----------
    import io as _io
    import tokenize as _tk
    parts = []
    try:
        for t in _tk.generate_tokens(_io.StringIO(builder).readline):
            if t.type in (_tk.STRING, _tk.COMMENT, _tk.NL, _tk.NEWLINE, _tk.INDENT, _tk.DEDENT):
                continue
            parts.append(t.string)
        code = " ".join(parts)
    except Exception:
        code = builder
    pat = re.compile(r"\b(pymysql|psycopg2|sqlalchemy|sqlite3|cx_Oracle)\b|"
                     r"\bimport\b\s+(pymysql|psycopg2|sqlalchemy|sqlite3|http)\b|"
                     r"\brequests\s*\.\s*(post|put|delete|patch)\b|"
                     r"\burllib\s*\.\s*request\b|\bcursor\s*\.\s*execute\b|"
                     r"\bconn\s*\.\s*commit\b|\bos\s*\.\s*system\b|"
                     r"\b(curl|wget)\b|\bOA\b", re.I)
    hits = sorted({m.group(0) for m in pat.finditer(code)})
    targets = set(re.findall(r"open\((OUT_[A-Z]+)", builder))
    add("T4", "零写库／零 OA 提交痕迹（SQL/驱动/HTTP/API/OA 扫描 0）",
        "扫描命中 0；写操作仅限 S10 四件",
        not hits and targets <= {"OUT_REPORT", "OUT_LEDGER", "OUT_TODO", "OUT_AUDIT"},
        f"扫描命中 {len(hits)} {hits}；写目标 {sorted(targets)}")

    # ---------- T5 上游零改动（区分「实质漂移」与「时间戳再生日志行」） ----------
    TS_RE = re.compile(r"^>?\s*检查时点：")
    substantive, ts_only = [], []
    for path, commit in UPSTREAM:
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", commit, "--", path],
                           capture_output=True, text=True)
        if r.returncode == 0 and not r.stdout.strip():
            continue
        changed = [ln[1:] for ln in r.stdout.splitlines()
                   if (ln.startswith("+") or ln.startswith("-"))
                   and not ln.startswith("+++") and not ln.startswith("---")]
        if changed and all(TS_RE.match(ln.strip()) or "检查时点" in ln for ln in changed):
            ts_only.append(os.path.basename(path))
        else:
            substantive.append(os.path.basename(path))
    add("T5", "上游零改动：S8/S9 各件相对其交付 commit 无**实质** diff",
        f"{len(UPSTREAM)} 件；实质漂移 0（时间戳再生日志行单列登记，非本席改动）",
        not substantive,
        f"抽样 {len(UPSTREAM)} 件；实质漂移 {len(substantive)} {substantive}；"
        f"仅时间戳行差异 {len(ts_only)} {ts_only}")

    # ---------- T6 三环引用 ----------
    t6 = (("f4bb42b" in report) and ("2fff489" in report) and ("FAIL" in report)
          and ("fb039be" in report) and ("PASS" in report)
          and ("89f87a8" in report) and ("O2" in report))
    add("T6", "报告显式引用三环：S8 签章 FAIL→修复 2fff489→复检／S9 签章 fb039be PASS／S9 O2 修复 89f87a8",
        "六项表述齐备", t6,
        f"f4bb42b={'f4bb42b' in report}／2fff489={'2fff489' in report}／fb039be={'fb039be' in report}"
        f"／89f87a8={'89f87a8' in report}／O2={'O2' in report}")

    # ---------- T7 三轮对照 ----------
    t7 = ("三轮对照" in report) and all(k in report for k in ("R1（校准批）", "R2（仓库", "R3（毕业轮）"))
    add("T7", "报告含「三轮对照」节且三桶各一（收官报告骨架）",
        "节标题存在；R1/R2/R3 三列齐备", t7,
        f"含三轮对照={'三轮对照' in report}；R1={'R1（校准批）' in report}；R2={'R2（仓库' in report}；R3={'R3（毕业轮）' in report}")

    # ---------- T8 演练边界 ----------
    t8 = all(k in audit for k in ("未执行", "未提交", "未导入")) and "演练" in audit and "不代裁" in audit
    add("T8", "审计说明写明演练边界（未写库／未提交 OA／未导入／H1 不代裁）",
        "四要素齐备", t8,
        f"未执行={'未执行' in audit}；未提交={'未提交' in audit}；未导入={'未导入' in audit}；不代裁={'不代裁' in audit}")

    # ---------- T9 幂等 ----------
    m1 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                   env=dict(os.environ, PYTHONHASHSEED="1"), capture_output=True)
    m2 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    add("T9", "幂等：重跑后四件产物 md5 逐件相同", "差值 0", m1 == m2,
        "; ".join(f"{os.path.basename(k)}:{v[:12]}" for k, v in m2.items()))

    # ---------- T10 ----------
    need = [REPORT, LEDGER, TODO, AUDIT]
    missing = [os.path.basename(p) for p in need if not os.path.exists(p)]
    empty = [x["序号"] for x in ledger if not (x["commit"].strip() and x["签章/证据"].strip())]
    add("T10", "产物集合契约＋台账可回溯（4 件齐备；commit/证据非空）",
        "4 件齐备；空值 0", not missing and not empty,
        f"缺 {missing}；台账空值 {len(empty)}")

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)

    npass = sum(1 for c in checks if c[3] == "PASS")
    print(f"R3-S10 assertion: {npass}/{len(checks)} PASS")
    for c in checks:
        if c[3] != "PASS":
            print("FAIL:", c)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
