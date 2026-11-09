#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-172 QC 破坏性注入实测（Q3 动态 / Q4 崩溃原子化 / Q5 元断言可返红 / Q9 证伪反例）

每条实测都在 /tmp 的**隔离副本**里做，绝不改仓内文件；脚本自检副本与工作树双清。
用法：cd /home/knodo/catalog-workspace && python3 03_审计/qc注入实测_MUL-172.py
输出：03_审计/抽检记录_MUL-172.csv（逐条注入点/实测输出/结论）
"""
import csv
import hashlib
import os
import shutil
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
BATCH = "20261109_第2.2批_跨域挂载"
FIX = "1c8b8cb"
BASE = "ccf1e52"
WORK = "/tmp/qc172_inject"
RESULT = REPO + "/03_审计/抽检记录_MUL-172.csv"


def md5(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def fresh(name, script_rev=FIX):
    """隔离副本：从工作树复制产物/证据件，脚本按指定版本覆写，清 pycache。"""
    dst = os.path.join(WORK, name)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(os.path.join(REPO, BATCH), dst)
    shutil.rmtree(os.path.join(dst, "审计", "__pycache__"), ignore_errors=True)
    with open(os.path.join(dst, "审计", "S2_执行脚本.py"), "wb") as f:
        f.write(subprocess.run(["git", "show", "%s:%s/审计/S2_执行脚本.py" % (script_rev, BATCH)],
                               cwd=REPO, capture_output=True, check=True).stdout)
    return dst


def patch(dst, rel, old, new):
    p = os.path.join(dst, rel)
    s = open(p, encoding="utf-8").read()
    assert s.count(old) == 1, "%s 锚点命中 %d 次（须唯一）" % (rel, s.count(old))
    open(p, "w", encoding="utf-8").write(s.replace(old, new))


def run(dst):
    r = subprocess.run([sys.executable, "S2_执行脚本.py"], cwd=os.path.join(dst, "审计"),
                       capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def cert_rows(dst):
    p = os.path.join(dst, "审计", "S2_自证件_快速版.csv")
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def n_pass(dst):
    p = os.path.join(dst, "审计", "S2_自证件_快速版.csv")
    with open(p, encoding="utf-8-sig") as f:
        return sum(1 for l in f if l.rstrip("\r\n").endswith(",PASS"))


RECORDS = []


def rec(qid, probe, inj, observed, verdict):
    RECORDS.append({"检查项": qid, "探针": probe, "注入点/手法": inj,
                     "自证件实测（原文）": observed, "结论": verdict})
    print("[%s] %s —— %s" % (verdict, qid, probe))


# ---------- Q3-M1-①：非业务∧NORMAL（用 etcloud.sms，非 fix-runner 的 ai_label.organization） ----------
d = fresh("m1a")
patch(d, "审计/S2_画像数据_跨域.py",
      '  "EXCLUDE", "财务管理/税务管理/税务申报信息",',
      '  "NORMAL", "财务管理/税务管理/税务申报信息",')
rc, out, err = run(d)
rows = {r["断言ID"]: r for r in cert_rows(d)}
a4b = rows["A4b"]
rec("Q3-M1①", "A4b 可返红（etcloud.sms EXCLUDE→NORMAL）",
    "S2_画像数据_跨域.py etcloud.sms 终裁 EXCLUDE→NORMAL（造 非业务∧NORMAL）",
    "exit=%d ｜ A4b: 实测=%s 期望=%s 结论=%s ｜ A20=%s" % (
        rc, a4b["实测值"], a4b["阈值/期望"], a4b["结论"], rows["A20"]["结论"]),
    "PASS" if rc == 1 and a4b["结论"] == "FAIL" and "非业务∧NORMAL 1" in a4b["实测值"] else "FAIL")

# ---------- Q3-M1-②：业务∧EXCLUDE（用 retail_pgs.assignment_info，非 fix-runner 的 rpa_db.tbl_jd_penalty_report） ----------
d = fresh("m1b")
patch(d, "审计/S2_画像数据_跨域.py",
      '  "NORMAL", "零售/门店运营/练货信息",',
      '  "EXCLUDE", "零售/门店运营/练货信息",')
rc, out, err = run(d)
rows = {r["断言ID"]: r for r in cert_rows(d)}
a4b2 = rows["A4b2"]
rec("Q3-M1②", "A4b2 可返红（retail_pgs.assignment_info NORMAL→EXCLUDE）",
    "S2_画像数据_跨域.py retail_pgs.assignment_info 终裁 NORMAL→EXCLUDE（造 业务∧EXCLUDE）",
    "exit=%d ｜ A4b2: 实测=%s 期望=%s 结论=%s ｜ A20=%s" % (
        rc, a4b2["实测值"], a4b2["阈值/期望"], a4b2["结论"], rows["A20"]["结论"]),
    "PASS" if rc == 1 and a4b2["结论"] == "FAIL" and a4b2["实测值"] == "业务∧EXCLUDE 1" else "FAIL")

# ---------- Q4-M2-①：真实病理（数据已变＋断言后段崩溃），位置 A11c 之后（非 fix-runner 的 A1–A4 段） ----------
d = fresh("m2a")
patch(d, "审计/S2_画像数据_跨域.py",
      "记录申报RPA接收短信的发送方、接收方、短信内容与接收时间（消息接收日志表）",
      "记录申报RPA接收短信的发送方、接收方、短信内容与接收时间（消息接收日志表·QC注入改动）")
patch(d, "审计/S2_执行脚本.py",
      '    # A12 BI 不得写成 BI 系统/系统名',
      '    raise RuntimeError("MUL-172 QC 注入：A11c 之后断言后段强制崩溃")\n\n    # A12 BI 不得写成 BI 系统/系统名')
prod_md5 = md5(os.path.join(d, "产物", "S2_表画像.csv"))
rc, out, err = run(d)
prod_after = md5(os.path.join(d, "产物", "S2_表画像.csv"))
txt = open(os.path.join(d, "审计", "S2_自证件_快速版.csv"), encoding="utf-8-sig").read().strip()
rec("Q4-M2①", "崩溃原子化：产物已变＋断言后段崩溃 → 自证件零 PASS",
    "①数据改动（sms 表的作用加后缀）使产物 md5 变；②S2_执行脚本.py A11c 之后 raise RuntimeError",
    "exit=%d ｜ 产物 md5 %s→%s（已变）｜ PASS 行数=%d ｜ 自证件原文=%s" % (
        rc, prod_md5[:16], prod_after[:16], n_pass(d), txt.replace("\n", " ⏎ ")),
    "PASS" if rc == 2 and n_pass(d) == 0 and prod_md5 != prod_after
    and "ABORT" in txt and "RuntimeError" in txt else "FAIL")

# ---------- Q4-M2-②：SyntaxError（画像数据模块） ----------
d = fresh("m2b")
with open(os.path.join(d, "审计", "S2_画像数据_跨域.py"), "a", encoding="utf-8") as f:
    f.write("\nthis is not valid python!!!\n")
rc, out, err = run(d)
txt = open(os.path.join(d, "审计", "S2_自证件_快速版.csv"), encoding="utf-8-sig").read().strip()
rec("Q4-M2②", "SyntaxError 崩溃同样转 ABORT",
    "S2_画像数据_跨域.py 末尾追加非法 Python 语句",
    "exit=%d ｜ PASS 行数=%d ｜ 自证件原文=%s" % (rc, n_pass(d), txt.replace("\n", " ⏎ ")),
    "PASS" if rc == 2 and n_pass(d) == 0 and "SyntaxError" in txt else "FAIL")

# ---------- Q5-①：元断言组被掏空（A4b 注入点去掉）→ A20 须 FAIL ----------
d = fresh("meta1")
patch(d, "审计/S2_执行脚本.py",
      '        ("A4b", a4b_fail, ev_rows, inj4b),',
      '        ("A4b", a4b_fail, ev_rows, ev_rows),   # QC 注入：该组不改值，注入应不返红')
rc, out, err = run(d)
rows = {r["断言ID"]: r for r in cert_rows(d)}
rec("Q5-①", "A20 非恒真：某组注入不返红时 A20 转 FAIL",
    "a20_groups 中 A4b 组的注入样本替换为真��（注入不返红）",
    "exit=%d ｜ A4b=%s ｜ A20=%s ｜ A20 实测=%s" % (
        rc, rows["A4b"]["结论"], rows["A20"]["结论"], rows["A20"]["实测值"]),
    "PASS" if rc == 1 and rows["A20"]["结论"] == "FAIL" and "A4b 真表ok=True 注入返红=False" in rows["A20"]["实测值"] else "FAIL")

# ---------- Q5-②：门禁本体被改成恒假 → A20 必须抓住 ----------
d = fresh("meta2")
patch(d, "审计/S2_执行脚本.py",
      '''    def a4b2_fail(rows):
        return bool([r for r in rows if r["是否非业务表"] == "否" and r["终裁处置类"] == "EXCLUDE"])''',
      '''    def a4b2_fail(rows):
        return False   # QC 注入：门禁恒假（永不返红）''')
rc, out, err = run(d)
rows = {r["断言ID"]: r for r in cert_rows(d)}
rec("Q5-②", "A20 能抓住「门禁恒假」——复刻 M1 病根",
    "a4b2_fail() 改为 return False（结构上永不返红）",
    "exit=%d ｜ A4b2=%s（恒真不报）｜ A20=%s ｜ A20 实测=%s" % (
        rc, rows["A4b2"]["结论"], rows["A20"]["结论"], rows["A20"]["实测值"]),
    "PASS" if rc == 1 and rows["A4b2"]["结论"] == "PASS" and rows["A20"]["结论"] == "FAIL" else "FAIL")

# ---------- Q5-③：ev_inj 唯一命中校验（命中 0 / 命中 2） ----------
d = fresh("meta3")
patch(d, "审计/S2_执行脚本.py",
      '    inj4b = ev_inj(("ai_label", "organization"), {"终裁处置类": "NORMAL"})',
      '    inj4b = ev_inj(("ai_label", "organization_NOT_EXIST"), {"终裁处置类": "NORMAL"})')
rc, out, err = run(d)
txt = open(os.path.join(d, "审计", "S2_自证件_快速版.csv"), encoding="utf-8-sig").read().strip()
rec("Q5-③a", "ev_inj 命中 0 → 抛错转 ABORT（禁静默跳过）",
    "注入点键改为不存在的 ai_label.organization_NOT_EXIST",
    "exit=%d ｜ PASS 行数=%d ｜ 自证件原文=%s" % (rc, n_pass(d), txt.replace("\n", " ⏎ ")),
    "PASS" if rc == 2 and n_pass(d) == 0 and "命中 0" in txt else "FAIL")

d = fresh("meta4")
patch(d, "审计/S2_执行脚本.py",
      '    inj4b = ev_inj(("ai_label", "organization"), {"终裁处置类": "NORMAL"})',
      '    ev_rows.insert(0, dict(next(x for x in ev_rows if (x["数据库名"], x["表英文名称"]) == ("ai_label", "organization"))))\n'
      '    inj4b = ev_inj(("ai_label", "organization"), {"终裁处置类": "NORMAL"})')
rc, out, err = run(d)
txt = open(os.path.join(d, "审计", "S2_自证件_快速版.csv"), encoding="utf-8-sig").read().strip()
rec("Q5-③b", "ev_inj 命中 2 → 抛错转 ABORT",
    "在 ev_inj 调用前向 ev_rows 插入一条重复的 ai_label.organization",
    "exit=%d ｜ PASS 行数=%d ｜ 自证件原文=%s" % (rc, n_pass(d), txt.replace("\n", " ⏎ ")),
    "PASS" if rc == 2 and n_pass(d) == 0 and "命中 2" in txt else "FAIL")

# ---------- Q9-③：旧版（ccf1e52）同注入的证伪反例 ----------
d = fresh("old_m1", script_rev=BASE)
# 副本里放回 ccf1e52 时代的三件，才能观察「旧 PASS 自证件是否被留存」的真实 md5 走向
for rel in ("产物/S2_表画像.csv", "审计/S2_判定证据_逐表.csv", "审计/S2_自证件_快速版.csv"):
    with open(os.path.join(d, rel), "wb") as f:
        f.write(subprocess.run(["git", "show", "%s:%s/%s" % (BASE, BATCH, rel)],
                               cwd=REPO, capture_output=True, check=True).stdout)
patch(d, "审计/S2_画像数据_跨域.py",
      '  "EXCLUDE", "财务管理/税务管理/税务申报信息",',
      '  "NORMAL", "财务管理/税务管理/税务申报信息",')
cert_before = md5(os.path.join(d, "审计", "S2_自证件_快速版.csv"))
rc, out, err = run(d)
cert_after = md5(os.path.join(d, "审计", "S2_自证件_快速版.csv"))
ev_after = md5(os.path.join(d, "审计", "S2_判定证据_逐表.csv"))
rows = {r["断言ID"]: r for r in cert_rows(d)}
errline = [l for l in err.strip().splitlines() if l.strip().startswith(("KeyError", "RuntimeError"))]
rec("Q9-③", "旧版同注入＝崩溃且旧 PASS 自证件留存（缺陷实证）",
    "ccf1e52 版脚本＋三件复原到 ccf1e52 态＋etcloud.sms→NORMAL",
    "exit=%d ｜ %s ｜ 自证件 md5 %s→%s（未变＝旧 PASS 件留存）｜ 证据件已变 %s ｜ A4b 仍报 %s ｜ PASS 行数=%d" % (
        rc, errline[-1] if errline else "-", cert_before[:16], cert_after[:16],
        "是" if ev_after != "d9ee4901a19aba86675e654cb744baa1" else "否",
        rows["A4b"]["结论"], n_pass(d)),
    "PASS" if rc == 1 and cert_before == cert_after == "247de0c969b6d44a9a495b5e1fe18260"
    and rows["A4b"]["结论"] == "PASS"
    and any("KeyError: 8" in l for l in errline) else "FAIL")

# ---------- 收尾：工作树未被污染 ----------
# 只断言本单的 S2 靶面：同批 S0 文件另有并发链在改（实测 21:33–21:37 有他人写入），
# 把它算进「我的边界」会得出与事实相反的结论。靶面五件全 clean 才证明注入未落仓。
TARGETS = ["%s/产物/S2_表画像.csv" % BATCH,
           "%s/审计/S2_判定证据_逐表.csv" % BATCH,
           "%s/审计/S2_自证件_快速版.csv" % BATCH,
           "%s/审计/S2_执行脚本.py" % BATCH,
           "%s/审计/S2_画像数据_跨域.py" % BATCH]
dirty = subprocess.run(["git", "status", "--porcelain", "--"] + TARGETS,
                       cwd=REPO, capture_output=True, text=True).stdout.strip()
rec("边界", "实测后 S2 靶面五件工作树 clean（注入未落仓）",
    "git status --porcelain -- <S2 产物/证据件/自证件/执行脚本/画像数据>",
    "脏文件数=%d%s" % (len(dirty.splitlines()) if dirty else 0,
                    "" if not dirty else "：%s" % dirty.replace("\n", " ｜ ")),
    "PASS" if not dirty else "FAIL")

with open(RESULT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["检查项", "探针", "注入点/手法", "自证件实测（原文）", "结论"])
    w.writeheader()
    w.writerows(RECORDS)

n_ok = sum(1 for r in RECORDS if r["结论"] == "PASS")
print("-" * 78)
print("注入实测 %d 条：PASS %d ／ FAIL %d → %s" % (len(RECORDS), n_ok, len(RECORDS) - n_ok,
                                              "全部通过" if n_ok == len(RECORDS) else "存在 FAIL"))
print("记录：%s" % RESULT)
shutil.rmtree(WORK, ignore_errors=True)
sys.exit(0 if n_ok == len(RECORDS) else 1)
