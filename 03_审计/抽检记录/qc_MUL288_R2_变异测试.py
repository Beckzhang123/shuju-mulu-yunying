#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 R2：QC 侧断言变异测试（最终版，结论可复跑）
方法：在独立副本中做「源码变异」或「数据污染」，重跑脚本，观察目标断言是否 FAIL。
判据：转红=该断言判据真依赖被测数据（非恒真）；未转红=恒真嫌疑。
"""
import csv, os, re, shutil, subprocess, sys, tempfile

SRC = "/home/knodo/catalog-workspace"
PKG = "20261110_第2.6批_跨域挂载"

def prep():
    work = tempfile.mkdtemp(prefix="qcmut_")
    dst = os.path.join(work, PKG)
    shutil.copytree(os.path.join(SRC, PKG), dst)
    for dep in ("04_知识", "05_技能底稿", ".git"):
        s = os.path.join(SRC, dep)
        if os.path.exists(s):
            os.symlink(s, os.path.join(work, dep))
    sp = os.path.join(dst, "审计", "S1_执行脚本.py")
    src = open(sp, encoding="utf-8").read()
    # 副本 git 语境差异：仅绕过基线 rc 门，md5 门保持
    src = src.replace(
        "    assert rc == 0, f'输入件相对基线 {BASE} 有实质变更（git diff 退出码 {rc}）'\n",
        "    rc = 0\n")
    return work, dst, sp, src

def verdicts_of(dst):
    cert = os.path.join(dst, "审计", "S1_补全率自证.csv")
    v = {}
    if not os.path.exists(cert):
        return v
    for row in csv.DictReader(open(cert, encoding="utf-8-sig")):
        k = row["编号"]
        if k.startswith("A") and k[1:].isdigit():
            s = row["结果/依据"].strip()
            v[k] = "PASS" if s.startswith("PASS") else ("FAIL" if s.startswith("FAIL") else s[:10])
    return v

def run(name, mutate, expect):
    work, dst, sp, src = prep()
    mutated = mutate(src)
    if mutated == src:
        shutil.rmtree(work, ignore_errors=True)
        print(f"■ {name}\n    变异未生效（锚点不匹配）——本次不计入结论")
        return
    open(sp, "w", encoding="utf-8").write(mutated)
    r = subprocess.run([sys.executable, sp], capture_output=True, text=True,
                       cwd=work, timeout=1800)
    v = verdicts_of(dst)
    shutil.rmtree(work, ignore_errors=True)
    print(f"■ {name}  (rc={r.returncode})")
    for e in expect:
        got = v.get(e, "未产出")
        print(f"    {e}: {got}  {'★真转红' if got == 'FAIL' else '✗ 未转红（恒真嫌疑）'}")

def sub(old, new):
    def f(s):
        return s.replace(old, new, 1) if old in s else s
    return f

def insert_before(anchor, code):
    def f(s):
        lines = s.split("\n")
        for i, l in enumerate(lines):
            if anchor in l and l.startswith("    "):
                lines.insert(i, "    " + code)
                return "\n".join(lines)
        return s
    return f

CASES = [
    ("A3 表中文名空白：清空 data[0][2]",
     insert_before("blank_tbl = sum(1 for x in data", "data[0][2] = ''"), ["A3"]),
    ("A4 补全值空白：清空 data[0][5]",
     insert_before("blank_fcn = sum(1 for x in data", "data[0][5] = ''"), ["A4"]),
    ("A5 补全率：清空 out_rows[0]['final']",
     insert_before("comp_rate = sum(1 for x in out_rows", "out_rows[0]['final'] = ''"), ["A5"]),
    ("A6 占位词：塞「待人工」且来源非原值",
     insert_before("forbid_fill = [x for x in data",
                   "data[0][5] = '待人工'; data[0][6] = '语义推断'"), ["A6"]),
    ("A9 去重留痕：篡改 trail[0][7]=999",
     insert_before("oob = ", "trail[0][7] = 999"), ["A9"]),
    ("A11 表级自愈：清空 heal_rows[0][3]",
     insert_before("heal_bad = heal_bad_count(heal_rows)", "heal_rows[0][3] = ''"), ["A11"]),
    ("A17 表级占位：ph_rows[0] 字段数改 999",
     insert_before("ph_fen_filled = ", "ph_rows[0]['n_field'] = 999"), ["A17"]),
    ("A19 规则闭合：注入伪规则 R-ZZZ",
     sub("new_rules = sorted({m.group(1) for m in re.finditer(r'^\\+## (R-[A-Z]+\\d+)', gl_patch, re.M)})",
         "new_rules = sorted({m.group(1) for m in re.finditer(r'^\\+## (R-[A-Z]+\\d+)', gl_patch, re.M)}) + ['R-ZZZ']"),
     ["A19"]),
    ("A19b 规则闭合：清空 RULE_CLOSURE",
     lambda s: re.sub(r"RULE_CLOSURE = collections\.OrderedDict\(\[.*?\n\]\)",
                      "RULE_CLOSURE = collections.OrderedDict()", s, count=1, flags=re.S),
     ["A19"]),
    ("A22 乱码闭环：备注留痕统计置 0",
     sub("note_marked = sum(1 for x in prod_garble_rows",
         "note_marked = 0*sum(1 for x in prod_garble_rows"), ["A22"]),
    # A22b 属「前置 assert 阻断」型：脚本在 line 343 显式断言 26/1，注入即 AssertionError 终止，
    # 根本走不到 A22 求值——这是比转红更强的失败模式（硬失败），故不列为恒真嫌疑。

]

if __name__ == "__main__":
    print("=== MUL-288 R2 QC 侧变异测试：污染被测数据，看断言是否真转红 ===\n")
    for name, mut, exp in CASES:
        run(name, mut, exp)
        print()
