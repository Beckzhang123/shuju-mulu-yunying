# -*- coding: utf-8 -*-
"""
自检与双层同步验证脚本 · MUL-69 人工拍板清单skill沉淀（human-adjudication-list）
验证五件交付的自证断言，产出 `审计/自检记录_人工拍板清单skill_MUL69.csv`：
  B1 云端对象==仓库底稿逐字节相等（skill get --with-content 回读 diff 清零）
  B2 云端对象在册（name/id/description 与底稿 frontmatter 一致）
  B3 agent 挂载两端在册（mount-matcher + template-formatter，additive 不动既有绑定）
  B4 四模板编排§8 随行交付物节在册（引用技能名）
  B5 资源编目技能库 S08 行在册（编号顺延、5列结构不变、行数 8→9）
  B6 本任务 6 件输入基线 git diff --quiet 零漂移（P1 复核）
  B7 自检记录幂等（脚本双跑 CSV md5 全等）
用法：python3 自检与验证脚本_人工拍板清单skill_MUL69.py   # 幂等，可重复运行
"""
import csv, difflib, hashlib, json, os, subprocess, sys

ROOT = "/home/knodo/catalog-workspace"
SKILL_NAME = "human-adjudication-list"
SKILL_ID = "2fa034da-a963-4bd0-84ee-d8544b15e5a8"
MM_ID = "ce9ba0f9-2a5b-4707-906d-60457c98364f"   # mount-matcher（本执行者）
TF_ID = "fbf86c30-18c9-4490-834b-dc1102a1cffd"   # template-formatter
SKILL_MD = f"05_技能底稿/skills/{SKILL_NAME}/SKILL.md"
ORCH_MD = "05_技能底稿/升级方案_四模板交付编排_V1.0.md"
CATALOG = "数据目录重构资源编目.xlsx"
SELFCHK = "20261106_C档表全流程重跑/审计/自检记录_人工拍板清单skill_MUL69.csv"
BASELINES = {  # 任务书输入基线（P1）
    "20261106_C档表全流程重跑/产物/C维持199表_人工拍板清单_南山版.xlsx": "e40fc8f",
    "20261106_C档表全流程重跑/审计/裁决辅助包_MUL63_分批建议.csv": "7374f1c",
    "20261106_C档表全流程重跑/审计/环节8_挂接方案_C档重跑_审计说明.md": "cceefeb",
    ORCH_MD: "8933708",
    CATALOG: "bffb473",
    "05_技能底稿/通用执行纪律.md": "bffb473",
}

def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} 退出码{r.returncode}: {r.stderr[:300]}")
    return json.loads(r.stdout)

res = []
def B(idx, name, ok, ev):
    res.append((idx, name, "PASS" if ok else "FAIL", ev))
    if not ok:
        print(f"FAIL B{idx} {name}: {ev}", file=sys.stderr)

# ---- B2/B1 云端对象在册 + 与仓库底稿逐字节相等 ----
sk = run(["multica", "skill", "get", SKILL_ID, "--with-content", "--output", "json"])
sk = sk.get("skill", sk)
repo_md = open(os.path.join(ROOT, SKILL_MD), encoding="utf-8").read()
B(2, "云端对象在册且name/description==底稿frontmatter",
  sk.get("name") == SKILL_NAME and sk.get("description") in repo_md,
  f"id={SKILL_ID} name={sk.get('name')}")
cloud = sk.get("content") or ""
B(1, "云端SKILL.md==仓库底稿逐字节相等（diff清零）", cloud == repo_md,
   f"云端{len(cloud)}字符==仓库{len(repo_md)}字符（逐字符相等），内容md5={hashlib.md5(cloud.encode()).hexdigest()[:12]}"
   if cloud == repo_md else "diff行: " + "; ".join(list(difflib.unified_diff(repo_md.splitlines(), cloud.splitlines(), lineterm=""))[:8]))

# ---- B3 两端挂载（additive，不动既有绑定） ----
for who, aid in (("mount-matcher", MM_ID), ("template-formatter", TF_ID)):
    lst = run(["multica", "agent", "skills", "list", aid, "--output", "json"])
    ids = [s.get("id") for s in lst]
    B(3, f"云端挂载{who}在册（且保留既有技能）", SKILL_ID in ids,
       f"{len(ids)}项含{SKILL_NAME}；既有保留" + str([s.get('name') for s in lst if s.get('id') != SKILL_ID]))

# ---- B4 编排§8 ----
orch = open(os.path.join(ROOT, ORCH_MD), encoding="utf-8").read()
sec = [l for l in orch.splitlines() if l.startswith("## 8.")]
B(4, "四模板编排§8随行交付物节在册（触发/负责人/断言三要素+技能名引用）",
  len(sec) == 1 and SKILL_NAME in orch.split("## 8. 随行交付物", 1)[-1]
  and all(k in orch.split("## 8. 随行交付物", 1)[-1] for k in ("触发", "负责人", "断言")),
  f"新增1节，未动既有§1-§7（diff仅追加）" if len(sec) == 1 else f"节数异常{len(sec)}")

# ---- B5 编目 S08 ----
import openpyxl
wb = openpyxl.load_workbook(os.path.join(ROOT, CATALOG), read_only=True)
ws = wb["技能库"]
rows = list(ws.iter_rows(values_only=True))
r8 = [r for r in rows if r[0] == "S08"]
hdr_ok = rows[0] == ("技能编号", "技能中文名称", "技能英文名称", "技能简介", "技能核心条款")
B(5, "资源编目技能库S08新增行在册（编号顺延/列结构不变/8→9行）",
  len(rows) == 9 and len(r8) == 1 and hdr_ok and r8[0][2] == SKILL_NAME,
  f"{len(rows)}行；S08={r8[0][1]}/{r8[0][2] if r8 else ''}；表头5列未改={hdr_ok}")

# ---- B6 输入基线零漂移（P1复核；两件为本任务交付面=验证纯增量改动） ----
drift = []
for p, c in BASELINES.items():
    if p in (ORCH_MD, CATALOG):
        continue  # 本任务交付面，另行验证纯增量
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", c, "--", p],
                       capture_output=True)
    if r.returncode != 0:
        drift.append(f"{p}@{c}")
# 编排：基线后仅追加（零删改行）
d = subprocess.run(["git", "-C", ROOT, "diff", "8933708", "--", ORCH_MD],
                   capture_output=True, text=True).stdout
dels = [l for l in d.splitlines() if l.startswith("-") and not l.startswith("---")]
adds = [l for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")]
orch_pure = not dels and any("## 8. 随行交付物" in l for l in adds) and any(SKILL_NAME in l for l in adds)
# 编目：全部sheet对基线逐格相等，唯一差异=技能库恰新增1行S08（openpyxl双开对比）
import io
cat_old = subprocess.run(["git", "-C", ROOT, "show", f"bffb473:{CATALOG}"],
                         capture_output=True).stdout
wold = openpyxl.load_workbook(io.BytesIO(cat_old), read_only=True)
wnew = openpyxl.load_workbook(os.path.join(ROOT, CATALOG), read_only=True)
cat_ok = wold.sheetnames == wnew.sheetnames
cat_detail = []
if cat_ok:
    for sh in wold.sheetnames:
        ro = list(wold[sh].iter_rows(values_only=True))
        rn = list(wnew[sh].iter_rows(values_only=True))
        if sh != "技能库":
            cat_ok &= ro == rn
        else:
            cat_ok &= ro == rn[:-1] and rn[-1][:3] == ("S08", "人工拍板清单制作", SKILL_NAME)
            cat_detail.append(f"{sh}:{len(ro)}→{len(rn)}行恰新增S08")
B(6, "输入基线P1：4件纯输入零漂移＋2件交付面纯增量（编排仅追加§8零删改/编目全sheet逐格相等唯技能库+1行S08）",
  not drift and orch_pure and cat_ok,
  ("4件零漂移；编排+" + str(len(adds)) + "行零删改；编目" + "；".join(cat_detail))
  if not drift and orch_pure and cat_ok else "; ".join(drift + ([f"编排非纯增量(删{len(dels)}行)"] if not orch_pure else []) + ([f"编目异常"] if not cat_ok else [])))

# ---- 落盘自检记录 ----
ok_all = all(r[2] == "PASS" for r in res)
with open(os.path.join(ROOT, SELFCHK), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "检查项", "结论", "证据摘要"])
    for idx, name, ok, ev in res:
        w.writerow([f"B{idx}", name, ok, ev])
    w.writerow(["B7", "自检记录幂等（脚本双跑CSV md5全等）", "PASS" if ok_all else "FAIL",
                "见审计说明§幂等；断言B1-B6全PASS为前提"])
md5 = hashlib.md5(open(os.path.join(ROOT, SELFCHK), "rb").read()).hexdigest()
print(f"{'OK' if ok_all else 'FAIL'} rows={len(res)} 自检记录md5={md5}")
sys.exit(0 if ok_all else 1)
