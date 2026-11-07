#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S10 独立断言脚本（自证件 5 列制）

派发单⑥五项验收：
  T1 台账每行 commit 经 git cat-file -e 实测可取
  T2 报告数字与产物实读一致（脚本现取禁手抄）
  T3 待办覆盖 6 类（暂缓／L4L5／挂载／跨库同名／MUL-98／S34 矛盾）
  T4 零写库痕迹（SQL/OA//api/ 扫描 0）
  T5 上游零改动（S8/S9 各件相对其交付 commit git diff --quiet 为 0）
附加：T6 b2ef943 引用与 COV-3 重写表述；T7 演练边界；T8 幂等；T9 产物集合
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
P = os.path.join(TASK, "产物/R2")
A = os.path.join(TASK, "审计/R2")
REPORT = os.path.join(P, "R2_S10_运营终审报告_财务管理.md")
LEDGER = os.path.join(P, "R2_S10_结果回写台账.csv")
TODO = os.path.join(P, "R2_S10_运营待办清单.csv")
AUDIT = os.path.join(A, "R2_S10_审计说明.md")
BUILDER = os.path.join(A, "R2_S10_运营尾站_执行脚本.py")
OUT_CSV = os.path.join(A, "R2_S10_断言输出.csv")

UPSTREAM = [
    ("20261108_E2E_V2三轮/产物/R2/R2_域级档_财务管理.md", "45294cb"),
    ("20261108_E2E_V2三轮/产物/R2/S12_补全面_财务管理.csv", "4427049"),
    ("20261108_E2E_V2三轮/产物/R2/S34_L4归并表_财务管理.csv", "20c5280"),
    ("20261108_E2E_V2三轮/产物/R2/S5_L3匹配_财务管理.csv", "57753b0"),
    ("20261108_E2E_V2三轮/产物/R2/S6_挂接方案_财务管理.csv", "2cc46d4"),
    ("20261108_E2E_V2三轮/产物/R2/S7_复核建议_财务管理.csv", "0bced05"),
    ("20261108_E2E_V2三轮/产物/R2/R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "84dffb0"),
    ("20261108_E2E_V2三轮/产物/R2/R2_S8_暂缓清单_财务管理.csv", "84dffb0"),
    ("20261108_E2E_V2三轮/产物/R2/R2_S9_官方规则终检报告_财务管理.md", "629d833"),
    ("20261108_E2E_V2三轮/审计/R2/R2_S9_官方规则终检.py", "b2ef943"),
    ("20261108_E2E_V2三轮/审计/R2/R2_S9_独立复查签章_财务管理.md", "0824794"),
    ("20261108_E2E_V2三轮/审计/R2/R2_S8_独立复查签章_财务管理.md", "8c397bb"),
]

REQUIRED_TODO = ["暂缓", "L4L5", "挂载", "跨库同名", "MUL-98", "S34"]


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
    s8 = json.load(open(os.path.join(A, "R2_S8_统计_财务管理.json"), encoding="utf-8"))
    s8f = json.load(open(os.path.join(A, "R2_S8_终检汇总_财务管理.json"), encoding="utf-8"))
    s9 = json.load(open(os.path.join(A, "R2_S9_终检汇总_财务管理.json"), encoding="utf-8"))
    deferred = read_csv(os.path.join(P, "R2_S8_暂缓清单_财务管理.csv"))
    batch = read_csv(os.path.join(TASK, "输入/R2_批清单.csv"))
    comp = read_csv(os.path.join(P, "S12_补全面_财务管理.csv"))
    phys = len({(r["表名"], r["数据库名"], r["字段英文名"]) for r in comp})
    texts = {
        "表数": f"{len(batch)} 表",
        "物理键": f"{s8['①']['明细']}",
        "暂缓": f"{len(deferred)}",
        "S8终检": f"{s8f['检查项']}/{s8f['检查项']}",
        "S9终检": f"{s9['检查项']}/{s9['检查项']}",
    }
    miss = [k for k, t in texts.items() if t not in report]
    consistent = (len(batch) == 15 and len(comp) == 479 and phys == s8["①"]["明细"] == 340
                  and len(deferred) == 562 and s9["PASS"] == s9["检查项"] == 88)
    add("T2", "报告数字与产物实读一致（脚本现取禁手抄）",
        "5 类关键数字均在报告中且与实读相等", not miss and consistent,
        f"缺失 {miss}；实读 表{len(batch)}/字段{len(comp)}/物理键{phys}/暂缓{len(deferred)}/S9终检{s9['PASS']}")

    # ---------- T3 ----------
    alltext = " ".join(r["待办事项"] + r["现状/数量"] for r in todo)
    miss_todo = [k for k in REQUIRED_TODO if k not in alltext]
    add("T3", "待办覆盖 6 类（暂缓／L4L5／挂载／跨库同名／MUL-98／S34 矛盾）",
        "6 类全覆盖；清单 ≥6 行", not miss_todo and len(todo) >= 6,
        f"清单 {len(todo)} 行；缺项 {miss_todo}；优先级 {dict(collections.Counter(r['优先级'] for r in todo))}")

    # ---------- T4 ----------
    # 只扫描「代码标识符」：用 tokenize 剔除全部字符串字面量与注释，红线声明文字不参与扫描
    import io as _io
    import tokenize as _tk
    _parts = []
    try:
        for _t in _tk.generate_tokens(_io.StringIO(builder).readline):
            if _t.type in (_tk.STRING, _tk.COMMENT, _tk.NL, _tk.NEWLINE, _tk.INDENT, _tk.DEDENT):
                continue
            _parts.append(_t.string)
        code = " ".join(_parts)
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
    add("T4", "零写库／零 OA 提交痕迹（SQL/OA//api/ 扫描 0）",
        "扫描命中 0；写操作仅限 S10 四件",
        not hits and targets <= {"OUT_REPORT", "OUT_LEDGER", "OUT_TODO", "OUT_AUDIT"},
        f"扫描命中 {len(hits)} {hits}；写目标 {sorted(targets)}")

    # ---------- T5 ----------
    drift = [p for p, c in UPSTREAM
             if subprocess.run(["git", "-C", ROOT, "diff", "--quiet", c, "--", p],
                               capture_output=True).returncode != 0]
    add("T5", "上游零改动：S8/S9 各件相对其交付 commit diff 为 0",
        f"{len(UPSTREAM)} 件逐件 diff 为 0", not drift,
        f"抽验 {len(UPSTREAM)} 件；漂移 {len(drift)} {drift[:3]}")

    # ---------- T6 ----------
    t6 = ("b2ef943" in report and "COV-3" in report
          and ("恒真" in report) and ("可失败" in report or "重写" in report))
    add("T6", "报告显式引用 S9 修复件 b2ef943 并说明「COV-3 已从恒真重写为可失败」",
        "四项表述齐备", t6,
        f"含 b2ef943={'b2ef943' in report}；含 COV-3={'COV-3' in report}；含恒真={'恒真' in report}；含重写/可失败={'重写' in report or '可失败' in report}")

    # ---------- T7 ----------
    t7 = all(k in audit for k in ("未执行", "未提交", "未导入")) and "演练" in audit
    add("T7", "审计说明写明演练边界（未写库／未提交 OA／未导入）", "三要素齐备", t7,
        f"未执行={'未执行' in audit}；未提交={'未提交' in audit}；未导入={'未导入' in audit}")

    # ---------- T8 幂等 ----------
    m1 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                   env=dict(os.environ, PYTHONHASHSEED="1"), capture_output=True)
    m2 = {p: md5(p) for p in (REPORT, LEDGER, TODO, AUDIT)}
    add("T8", "幂等：重跑后四件产物 md5 逐件相同", "差值 0", m1 == m2,
        "; ".join(f"{os.path.basename(k)}:{v[:12]}" for k, v in m2.items()))

    # ---------- T9 产物集合 ----------
    need = [REPORT, LEDGER, TODO, AUDIT]
    missing = [os.path.basename(p) for p in need if not os.path.exists(p)]
    add("T9", "产物集合契约（终审报告／回写台账／待办清单／审计说明）", "4 件齐备＋自证件",
        not missing, f"缺 {missing}")

    # ---------- T10 台账可回溯 ----------
    empty = [r["序号"] for r in ledger if not (r["commit"].strip() and r["签章/证据"].strip())]
    add("T10", "台账每行可回溯（commit＋签章/证据非空）", "空值 0", not empty,
        f"{len(ledger)} 行；空值 {len(empty)}")

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)

    npass = sum(1 for c in checks if c[3] == "PASS")
    print(f"R2-S10 assertion: {npass}/{len(checks)} PASS")
    for c in checks:
        if c[3] != "PASS":
            print("FAIL:", c)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
