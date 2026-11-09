#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""两模板收敛复检断言（2026-11-09）
可复跑：python3 20261109_交付模板收敛为两模板/审计/复检断言_两模板收敛.py
退出码 0=全绿，非 0=有 FAIL。
"""
import hashlib, json, os, subprocess, sys

ROOT = "/home/knodo/catalog-workspace"
os.chdir(ROOT)
results = []

def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS" if cond else "FAIL"), "|", name, "|", detail)

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

# 1. 模板现行清单：2 在用 + 3 废弃
mpath = "04_知识/官方模板原件/00_模板现行状态.md"
m = open(mpath, encoding="utf-8").read()
check("清单存在", os.path.exists(mpath), mpath)
for f in ["业务目录L3变更申请模版.xlsx", "业务目录L4L5变更申请模版.xlsx"]:
    check(f"在用原件在位: {f}", os.path.exists("04_知识/官方模板原件/" + f))
for f in ["数据资产盘点_输入模板.xlsx", "业务表挂载目录输入模版.xlsx", "逻辑实体导入模板_20261102141357.xlsx"]:
    check(f"废弃件仍归档: {f}", os.path.exists("04_知识/官方模板原件/" + f))
check("清单写明3件废弃", m.count("已废弃") >= 1 and "数据资产盘点_输入模板.xlsx" in m and "业务表挂载目录输入模版.xlsx" in m and "逻辑实体导入模板_20261102141357.xlsx" in m)

# 2. 技能正文：两模板为交付面，三件标注废弃
sk = open("05_技能底稿/skills/bdc-template-filling/SKILL.md", encoding="utf-8").read()
check("SKILL 标题/范围=两模板", "两模板填写" in sk and "业务目录L3变更申请" in sk and "业务目录L4L5变更申请" in sk)
check("SKILL 明示三件废弃", "已废弃" in sk and "不得再填" in sk)
check("SKILL 产物契约仅两件", "业务目录L3变更申请_<域>" in sk and "业务目录L4L5变更申请_<域>" in sk)
check("SKILL 无旧四模板产物契约", "①数据资产盘点_输入_填充" not in sk and "④业务表挂载目录输入}.xlsx" not in sk)

dg = open("05_技能底稿/skills/bdc-official-rules-digest/SKILL.md", encoding="utf-8").read()
check("digest 收敛两模板", "两模板质检对照" in dg and "已废弃" in dg)
check("digest 挂载输入不再作为校验项", "不再是交付物" in dg)

tf = open("05_技能底稿/agents/template-formatter.md", encoding="utf-8").read()
check("template-formatter 指令=两模板", "两模板" in tf and "已废弃" in tf and "四模板的直接可用填写件" not in tf)

# 3. 架构图：文本层无“四模板”，有“两模板”，版本 V3.3
ex = json.load(open("04_知识/体系架构图/数据目录协作体系_详细架构图.excalidraw", encoding="utf-8"))
texts = [e.get("text", "") for e in ex["elements"] if e.get("type") == "text"]
joined = "\n".join(texts)
check("架构图无四模板字样", "四模板" not in joined)
check("架构图有两模板字样", joined.count("两模板") >= 3, f"count={joined.count('两模板')}")
check("架构图版本 V3.3", "V3.3" in joined)
from PIL import Image
im = Image.open("04_知识/体系架构图/数据目录协作体系_详细架构图.png")
check("PNG 已重出（>=10000px 宽）", im.size[0] >= 10000, str(im.size))

# 4. 资源编目
import openpyxl
wb = openpyxl.load_workbook("数据目录重构资源编目.xlsx")
ws = wb["工作流库"]
s8 = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] == "S8"][0]
check("编目 S8=两模板制备", s8[1] == "两模板制备" and "L4L5" in str(s8[4]), str(s8[:5]))
ws = wb["技能库"]
s6 = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] == "S06"][0]
check("编目 S06 名称/简介收敛", "两模板" in str(s6[1]) + str(s6[3]))
ws = wb["助理库"]
a10 = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[1] == "template-formatter"][0]
check("编目 A10 两模板", "两模板" in str(a10[3]))

# 5. 云端双层同步（content_hash / instructions 逐字节）
def run(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.stdout

skills = {
    "15f7f1ca-be98-4850-8030-14ccad84e4b6": "05_技能底稿/skills/bdc-template-filling/SKILL.md",
    "954ac17b-60ac-49f3-b5ae-771172f8bec1": "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md",
    "2fa034da-a963-4bd0-84ee-d8544b15e5a8": "05_技能底稿/skills/human-adjudication-list/SKILL.md",
    "79596ee0-8750-457d-b33d-7fa3d8498cfd": "05_技能底稿/skills/verification-skill-template/SKILL.md",
}
for sid, path in skills.items():
    out = run(f"multica skill get {sid} --output json 2>/dev/null")
    try:
        ch = json.loads(out).get("content_hash", "")
    except Exception:
        ch = ""
    check(f"云端技能同步 {os.path.basename(os.path.dirname(path))}", ch == sha(path), ch[:12] + " vs " + sha(path)[:12])

agents = {
    "a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f": "05_技能底稿/agents/catalog-lead.md",
    "fbf86c30-18c9-4490-834b-dc1102a1cffd": "05_技能底稿/agents/template-formatter.md",
}
for aid, path in agents.items():
    out = run(f"multica agent get {aid} --output json 2>/dev/null")
    try:
        ci = json.loads(out).get("instructions", "")
    except Exception:
        ci = ""
    check(f"云端助理同步 {os.path.basename(path)}", ci == open(path, encoding="utf-8").read().rstrip("\n"), f"cloud={len(ci)} chars")

fails = [r for r in results if not r[1]]
print("\nTOTAL", len(results), "PASS", len(results) - len(fails), "FAIL", len(fails))
sys.exit(1 if fails else 0)
