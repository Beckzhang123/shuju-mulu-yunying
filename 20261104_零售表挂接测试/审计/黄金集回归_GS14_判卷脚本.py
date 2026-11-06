# -*- coding: utf-8 -*-
"""GS-14 判卷：回归产物 vs 黄金标准产物@077b314 逐行/逐字符 diff（零模型调用）

说明：环节6 执行脚本为纯核验器（只有读入，无生成 OUT）——环节6 概念模型为
模型撰写的 MD，不存在可再生的脚本生成路径。因此本项回归面＝
(1) 17 断言复跑全绿（证据存在性/铁律结构，见 自检日志.txt）；
(2) 基线产物 MD 与回归存档逐行逐字符同一（md5 三方：git blob/工作树/回归存档）。
不产生模型措辞再生差异；如需 deepseek 文风比对，属防线③另立样本，不在 GS-14 判卷面。
"""
import hashlib
import subprocess

ROOT = "/home/knodo/catalog-workspace"
BASE = "077b314"
OLD = "02_产物/环节6_概念模型_零售.md"
GOLD = f"{ROOT}/20261104_零售表挂接测试/产物/环节6_概念模型_零售.md"
NEW = f"{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS14_回归产物_环节6_概念模型_零售.md"

blob_bytes = subprocess.check_output(["git", "-C", ROOT, "show", f"{BASE}:{OLD}"])
open("/tmp/gs/gold_from_blob.md", "wb").write(blob_bytes)


def md5(b):
    return hashlib.md5(b).hexdigest()


g = open(GOLD, "rb").read()
n = open(NEW, "rb").read()

print(f"golden  md5={md5(g)}  bytes={len(g)}")
print(f"regress md5={md5(n)}  bytes={len(n)}")
print(f"blob@{BASE} md5={md5(blob_bytes)}  bytes={len(blob_bytes)}")
tri = len({md5(g), md5(n), md5(blob_bytes)}) == 1
print(f"md5 三方一致（git blob@{BASE} / 工作树黄金 / 回归存档）={'YES' if tri else 'NO'}")

gl = g.decode("utf-8").splitlines()
nl = n.decode("utf-8").splitlines()
print(f"\n行数 golden={len(gl)} reg={len(nl)}")
diff_lines = 0
for i in range(max(len(gl), len(nl))):
    a = gl[i] if i < len(gl) else "<EOF>"
    b = nl[i] if i < len(nl) else "<EOF>"
    if a != b:
        diff_lines += 1
        print(f"  L{i + 1} golden={a!r}")
        print(f"       reg   ={b!r}")

chars = sum(1 for a, b in zip(g, n) if a != b) + abs(len(g) - len(n))
print(f"\n逐行差异={diff_lines}/{max(len(gl), len(nl))}  逐字符差异={chars}/{max(len(g), len(n))}")
print("== 逐行 diff = 0：回归存档与黄金标准产物同一 ==" if diff_lines == 0 else "!! 存在差异")
raise SystemExit(0 if (tri and diff_lines == 0) else 1)
