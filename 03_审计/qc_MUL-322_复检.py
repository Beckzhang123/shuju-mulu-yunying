#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-322 六问契约 QC 复检（qc-auditor）——全表实测现写，禁手填报数。

裁定对象：commit 426f3e5（R3；R2 基版 8294c17）
证据面一律取 **git 冻结快照**（git show / git archive），不读可能被他席并发修订的工作树。
产出：03_审计/抽检记录_MUL-322.csv
运行：cd /home/knodo/catalog-workspace && python3 03_审计/qc_MUL-322_复检.py
"""
import csv
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

REPO = "/home/knodo/catalog-workspace"
COMMIT = "426f3e5"
R2 = "8294c17"
BATCH = "20261110_第2.5批_财务系统部挂载"
AUDREL = BATCH + "/审计"
OUT = os.path.join(REPO, "03_审计", "抽检记录_MUL-322.csv")
FILES = ["S9_结构断言_第2.5批.py", "S9_结构断言_第2.5批.csv",
         "S9_AS18_规则全集对照.csv", "修复记录_MUL-318.csv"]
SELF = {"S9_结构断言_第2.5批.py", "S9_结构断言_第2.5批.csv",
        "S9_AS18_规则全集对照.csv", "S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv"}
RF = ["05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"]
RULE_RE = re.compile(r"^(?:#+\s*)?(?:【)?(R-[A-Z]+\d+)")
ROWS = []


def add(item, verdict, evidence):
    ROWS.append((item, verdict, evidence))


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=REPO, capture_output=True)


def blob(commit, path):
    return subprocess.check_output(["git", "show", "%s:%s" % (commit, path)], cwd=REPO)


def blob_md5(commit, path):
    return hashlib.md5(blob(commit, path)).hexdigest()


def instances(commit):
    out = {}
    for f in RF:
        lst = []
        for i, line in enumerate(blob(commit, f).decode("utf-8").splitlines(), 1):
            m = RULE_RE.match(line)
            if not m:
                continue
            rid = m.group(1)
            seg = re.split(r"】", line, 1)[0]
            seg = re.sub(r"^#+\s*", "", seg).strip().lstrip("【").strip()
            seg = re.sub(r"^" + re.escape(rid) + r"\s*", "", seg).strip().strip(" ·—-：:")
            lst.append((i, rid, seg))
        out[f] = lst
    return out


def main():
    # 冻结快照
    tmp = tempfile.mkdtemp(prefix="qc322_")
    arc = git("archive", COMMIT, BATCH).stdout
    tarfile.open(fileobj=io.BytesIO(arc)).extractall(tmp)
    fbase = os.path.join(tmp, BATCH)
    faud = os.path.join(fbase, "审计")
    fpy = os.path.join(faud, "S9_结构断言_第2.5批.py")

    try:
        # A0 开检断言
        r = git("cat-file", "-e", COMMIT + "^{commit}")
        add("A0 commit 本容器可取证", "PASS" if r.returncode == 0 else "FAIL",
            "git cat-file -e %s rc=%d" % (COMMIT, r.returncode))
        changed = [l for l in git("-c", "core.quotePath=false", "show", "--name-only", "--format=", COMMIT).stdout.decode().splitlines() if l.strip()]
        add("A0 点名提交文件集", "PASS" if len(changed) == 4 else "FAIL",
            "%d 件：%s" % (len(changed), "；".join(os.path.basename(x) for x in changed)))
        for fn in FILES:
            add("A0 md5@%s %s" % (COMMIT, fn), "PASS", blob_md5(COMMIT, AUDREL + "/" + fn))

        # G1 引用面全载体（冻结快照）
        surf = []
        for root, dirs, files in os.walk(fbase):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in sorted(files):
                if not fn.endswith((".py", ".csv", ".md")) or fn in SELF:
                    continue
                p = os.path.join(root, fn)
                try:
                    surf.append((os.path.relpath(p, fbase), open(p, encoding="utf-8-sig").read()))
                except (UnicodeDecodeError, OSError):
                    continue
        hits = {}
        for lab, txt in surf:
            for i, line in enumerate(txt.splitlines(), 1):
                for rid in ("R-U33", "R-U34", "R-U35"):
                    if rid in line:
                        hits.setdefault(rid, []).append("%s:%d" % (lab, i))
        add("G1 引用面件数≥70", "PASS" if len(surf) >= 70 else "FAIL", "自动反推 %d 件" % len(surf))
        for rid in ("R-U33", "R-U34", "R-U35"):
            add("G1 %s 命中成员" % rid, "PASS" if hits.get(rid) else "FAIL",
                "%d 处：%s" % (len(hits.get(rid, [])), "、".join(hits.get(rid, []))))

        # 对照件
        rows = list(csv.reader(io.StringIO(blob(COMMIT, AUDREL + "/S9_AS18_规则全集对照.csv").decode("utf-8-sig"))))
        data = [r for r in rows[1:] if r and r[0] != ""]

        # G2 三条改判「是」+ 文件:行号
        for rid in ("R-U33", "R-U34", "R-U35"):
            rr = [r for r in data if r[0] == rid]
            ok = bool(rr) and rr[0][3] == "是" and ":" in rr[0][4]
            add("G2 %s 分类=是+位置" % rid, "PASS" if ok else "FAIL",
                "|".join(rr[0][3:5]) if rr else "缺行")

        # G3 need 实例报
        head, pin = instances("8f6f482"), instances("8fea29c")
        pinids = {x[1] for f in RF for x in pin[f]}
        need = [(f, ln, rid, ttl) for f in RF for ln, rid, ttl in head[f] if rid not in pinids]
        uniq = sorted({x[2] for x in need})
        multi = sorted({x[2] for x in need if sum(1 for y in need if y[2] == x[2]) > 1})
        add("G3 实例/唯一ID/多实例", "PASS" if (len(need), len(uniq), multi) == (17, 15, ["R-A61", "R-U30"]) else "FAIL",
            "实例 %d／唯一 ID %d／多实例 %s" % (len(need), len(uniq), multi))
        add("G3 对照件数据行", "PASS" if len(data) == 17 else "FAIL",
            "%d 行（+说明行 %d）" % (len(data), len(rows) - 1 - len(data)))
        okrow = sum(1 for (f, ln, rid, ttl), rr in zip(need, data)
                    if rr[0] == rid and rr[1] == f and rr[2] == ttl)
        add("G3 17 行逐格=规则源标题/源文件", "PASS" if okrow == 17 else "FAIL", "逐格相等 %d/17" % okrow)
        ttls = {rid: sorted({ttl for _f, _l, r, ttl in need if r == rid}) for rid in multi}
        add("G3 同号异义标题互异", "PASS" if all(len(v) == 2 for v in ttls.values()) else "FAIL",
            "；".join("%s: %s" % (k, " ≠ ".join(v)) for k, v in ttls.items()))

        # G4 注入打真引用（冻结副本双跑）
        outs, md5s = [], []
        for _ in range(2):
            outs.append(subprocess.run([sys.executable, fpy, "--pin", "8fea29c", "--head-ref", "8f6f482"],
                                       cwd=REPO, capture_output=True, text=True).stdout)
            md5s.append((hashlib.md5(open(os.path.join(faud, "S9_结构断言_第2.5批.csv"), "rb").read()).hexdigest(),
                         hashlib.md5(open(os.path.join(faud, "S9_AS18_规则全集对照.csv"), "rb").read()).hexdigest()))
        inj = [l for l in outs[0].splitlines() if "注入门" in l]
        asm = [l for l in outs[0].splitlines() if l.startswith("断言 ")]
        ok_inj = bool(inj) and "['R-U33', 'R-U34', 'R-U35']" in inj[0] and "['R-U33', 'R-U34']" in inj[0] and "3→2" in inj[0]
        add("G4 注入前后 cited 3→2 返红", "PASS" if ok_inj else "FAIL", inj[0] if inj else "无注入门输出")
        add("G4 断言 29 条 FAIL 0", "PASS" if asm and "29" in asm[0] and "FAIL 0" in asm[0] else "FAIL", asm[0] if asm else "无")
        add("G4 双跑幂等（冻结副本）", "PASS" if md5s[0] == md5s[1] else "FAIL",
            "断言件 %s／对照件 %s" % (md5s[0][0], md5s[0][1]))
        add("G4 冻结副本复现交付 md5", "PASS" if md5s[0] == (blob_md5(COMMIT, AUDREL + "/S9_结构断言_第2.5批.csv"),
                                                           blob_md5(COMMIT, AUDREL + "/S9_AS18_规则全集对照.csv")) else "FAIL",
            "复跑 vs git blob：%s / %s" % (md5s[0][0], md5s[0][1]))

        # A机械：静态调用点/执行行/零旁损
        src = blob(COMMIT, AUDREL + "/S9_结构断言_第2.5批.py").decode("utf-8")
        static = len(re.findall(r"^\s*asm\(", src, re.M))
        exec_rows = len(list(csv.reader(io.StringIO(blob(COMMIT, AUDREL + "/S9_结构断言_第2.5批.csv").decode("utf-8-sig"))))[1:])
        add("A 断言数==锚定 asm 真调用", "PASS" if exec_rows == static - 1 + 5 else "FAIL",
            "静态 %d 点，AS-03 循环×5 → 执行 %d；断言件数据行 %d" % (static, static - 1 + 5, exec_rows))
        d = git("diff", "--unified=0", R2, COMMIT, "--", AUDREL + "/S9_结构断言_第2.5批.csv").stdout.decode()
        minus = [l for l in d.splitlines() if l.startswith("-") and not l.startswith("---")]
        plus = [l for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")]
        changed_ids = sorted({l[1:].split(",", 1)[0] for l in minus + plus})
        add("A 断言件零旁损", "PASS" if changed_ids == ["AS-18", "AS-18Y"] else "FAIL",
            "delta 恰 %s（-%d/+%d 行）" % (changed_ids, len(minus), len(plus)))
        hunks = [l for l in git("diff", "--unified=0", R2, COMMIT, "--", AUDREL + "/S9_结构断言_第2.5批.py")
                 .stdout.decode().splitlines() if l.startswith("@@")]
        in_range = all(53 <= int(re.search(r"-(\d+)", h).group(1)) <= 299 for h in hunks)
        add("A 判据件 .py 改动全落 AS-18 区", "PASS" if in_range else "FAIL",
            "%d hunk，旧文件行界 53-299" % len(hunks))
        own = [l for l in git("-c", "core.quotePath=false", "diff", "--name-only", COMMIT + "^", COMMIT).stdout.decode().splitlines() if l.strip()]
        add("A 边界：本提交仅 4 件、产物零改动", "PASS" if len(own) == 4 and not any("/产物/" in n for n in own) else "FAIL",
            "%d 件：%s" % (len(own), "；".join(os.path.basename(n) for n in own)))
        rng = [l for l in git("-c", "core.quotePath=false", "diff", "--name-only", R2, COMMIT).stdout.decode().splitlines() if l.strip()]
        add("OBS 评论 T3「git diff --name-only 8294c17..426f3e5 恰 4 件」", "OBS",
            "该区间实含中间 QC/他批提交，现测 %d 件；本提交自身（^..）才恰 4 件——白名单实质成立，但 T3 所写命令输出不可复跑，建议改 git show --name-only" % len(rng))

        # 观察项：R-A60 措辞（426f3e5 冻结面）
        def keys(p):
            return {(r.get("数据库名", ""), r.get("表英文名称", ""))
                    for r in csv.DictReader(open(p, encoding="utf-8-sig"))}
        k25 = keys(os.path.join(fbase, "产物", "S2_表画像.csv"))
        k22 = keys(os.path.join(REPO, "20261109_第2.2批_跨域挂载", "产物", "S2_表画像.csv"))
        inter = k25 & k22
        add("OBS R-A60「无跨批同名表比对场景」措辞", "OBS",
            "2.5∩2.2 同名(库,表) %d 张（均 etcloud）：%s——分类「否」不受影响，理由字面与实物有出入，建议下轮改「本批未做跨批同源归并判定」" %
            (len(inter), "、".join("%s.%s" % x for x in sorted(inter))))

        nf = sum(1 for x in ROWS if x[1] == "FAIL")
        with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["检查项", "判定", "证据（本脚本实测现写）"])
            w.writerows(ROWS)
        print("QC_MUL-322 检查 %d 项，FAIL %d，OBS %d" % (len(ROWS), nf, sum(1 for x in ROWS if x[1] == "OBS")))
        for x in ROWS:
            print(" %-4s %s | %s" % (x[1], x[0], x[2][:140]))
        print("→", OUT)
        return 1 if nf else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
