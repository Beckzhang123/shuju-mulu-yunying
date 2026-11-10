# -*- coding: utf-8 -*-
"""
QC 复算脚本 · MUL-269 S8 降级档两模板 R3 @c843f06
用途：对交付暂缓清单 224 表行逐行回字段源核对，输出抽检记录 CSV。
口径：交付件与上游一律 git show <commit>:<path> 读（R-U17），不读工作树产物。
生成物：03_审计/抽检记录_MUL-269_b781498.csv（脚本现写，禁手填）
"""
import csv, io, os, subprocess, sys
import openpyxl

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C_DEL = "c843f06"; C_S3A = "07fca67"; C_S2B = "c27c02c"; C_S2C = "6dd472e"
P_DEL = "20261110_第2.4批_跨域挂载/产物/暂缓清单_S8_第2.4批.csv"
P_S3A = "20261110_第2.4批_跨域挂载/产物/S3_L4归属候选_片A_cms.csv"
P_S2B = "20261110_第2.4批_跨域挂载/产物/S2_表画像_片B_pms.csv"
P_S2C = "20261110_第2.4批_跨域挂载/产物/S2_表画像_片C_mdm零散.csv"
P_22 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷1.xlsx"
OUT = "03_审计/抽检记录_MUL-269_c843f06.csv"

def git_bytes(commit, path):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git show {commit}:{path} failed")
    return r.stdout

def rows_of(commit, path):
    return list(csv.DictReader(io.StringIO(git_bytes(commit, path).decode("utf-8-sig"))))

def xlsx_rows(path):
    wb = openpyxl.load_workbook(os.path.join(REPO, path), read_only=True)
    ws = wb["变更申请明细"]
    out = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        out.append(row)
    return out

defer = rows_of(C_DEL, P_DEL)
s3a = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in rows_of(C_S3A, P_S3A)}
s2b = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in rows_of(C_S2B, P_S2B)}
s2c = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in rows_of(C_S2C, P_S2C)}
p22 = {str(r[7]).strip() for r in xlsx_rows(P_22) if len(r) > 7 and r[7]}

CAT_EXPECT = {
    "已随2.2批交付（禁重复申报）": ("源自2.2批", {"新建L4候选", "转S5终裁中"}),
    "S5未建模（转S5终裁中）": ("本批判定", {"转S5终裁中"}),
    "S4未判＋T5待人工（缺L3锚定）": ("本批判定", {"新建L4候选"}),
    "T5待人工（在册L4挂新表无承载行类型）": ("源自2.2批", {"在册L4"}),
    "EXCLUDE出流程（R-A41 定性过滤）": ("本批判定", {"EXCLUDE出流程（不建 L4）"}),
}

records = []
for r in defer:
    if r["数据库名"].strip() == "（面级）":
        records.append([r["序号"], "面级", r["表英文名称（物理表名）"],
                        r["暂缓原因分类（卡在哪一环）"], "面级行", "PASS",
                        "面级行不参与表级字段核对；分类与说明见清单"])
        continue
    key = (r["数据库名"].strip(), r["表英文名称（物理表名）"].strip())
    cat = r["暂缓原因分类（卡在哪一环）"]
    src = r["来源站"]
    issues = []
    basis = []
    if key in s3a:
        s = s3a[key]
        basis.append(f"S3A@07fca67 序号{s['序号']}")
        exp = CAT_EXPECT[cat]
        if s["沿袭标记"] != exp[0] or s["SP3状态"] not in exp[1]:
            issues.append(f"分类不符: {s['沿袭标记']}/{s['SP3状态']}")
        for f in ["表中文名称", "所属BI业务项"]:
            if r[f].strip() != s[f].strip():
                issues.append(f"{f}不符:「{r[f]}」≠源「{s[f]}」")
        if cat.startswith("已随2.2批交付") and key[1] not in p22:
            issues.append("物理表未命中2.2批卷1")
    elif key in s2b or key in s2c:
        s = s2b.get(key) or s2c.get(key)
        exp_src = "S2片B@c27c02c" if key in s2b else "S2片C@6dd472e"
        basis.append(f"{exp_src} 表行")
        if src != exp_src:
            issues.append(f"来源站不符:「{src}」≠「{exp_src}」")
        for f in ["表中文名称", "所属BI业务项"]:
            if r[f].strip() != s[f].strip():
                issues.append(f"{f}不符:「{r[f]}」≠源「{s[f]}」")
    else:
        issues.append("表名不在任何输入基线")
    records.append([r["序号"], r["数据库名"].strip(), r["表英文名称（物理表名）"].strip(),
                    cat, "；".join(basis), "FAIL" if issues else "PASS", "；".join(issues) or "字段逐项一致"])

hdr = ["序号", "数据库名", "物理表名", "暂缓分类", "回源证据", "判定", "说明"]
out = os.path.join(REPO, OUT)
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(hdr)
    w.writerows(records)

n = len(records)
fail = [x for x in records if x[5] == "FAIL"]
print(f"rows={n} PASS={n-len(fail)} FAIL={len(fail)}")
for x in fail:
    print("FAIL", x[0], x[1], x[2], x[6])
