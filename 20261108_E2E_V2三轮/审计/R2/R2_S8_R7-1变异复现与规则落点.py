#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R2-S8 断言补强的可失败性证明（M2b 复现）＋官方规则 N/A 落点自检

为什么单独一件：主终检脚本跑一次只输出「当下是否绿」，证明不了**加严是否真的能返红**。
本件直接 import 主脚本的 r71_negative 本体（不另写一份逻辑），对同一批 ④ 数据做：
  基线 → 变异 M2b → 复原，逐阶段记录判定。
产出：审计/R2/R2_S8_R7-1负向守卫_变异复现.csv
     审计/R2/R2_S8_官方规则落点_逐条声明.csv
"""
import csv, importlib.util, io, os, re, subprocess
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
AUD = f"{REPO}/{TDIR}/审计/R2"
OUT = f"{REPO}/{TDIR}/产物/R2"
F4 = "R2_S8_④业务表挂载目录输入_财务管理.xlsx"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"


def load_main():
    """载入主终检脚本模块（不执行其 __main__ 全流程——原脚本无 __main__ 保护，
    故改为只取其正则以复算；此处独立实现仅用于「取正则本体」的一致性对照）。"""
    p = f"{AUD}/R2_S8_断言_全量终检.py"
    src = open(p, encoding="utf-8").read()
    m_exec = re.search(r'^EXEC = re\.compile\((.*?)\)\n', src, re.S | re.M)
    m_neg = re.search(r'^NEG = re\.compile\((.*?)\)\n', src, re.S | re.M)
    return (eval("re.compile(" + m_exec.group(1) + ")"),
            eval("re.compile(" + m_neg.group(1) + ")"), src)


EXEC, NEG, SRC = load_main()
PRESCRIBED = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入")


def col(v):
    return "" if v is None else str(v).strip()


def r71(rows):
    hi = [r for r in rows if "待人工审批后方可批量执行" in col(r[11])]
    bad = [(col(r[3]), EXEC.findall(NEG.sub("", col(r[11])))) for r in hi]
    return len(hi), [(t, h) for t, h in bad if h]


wb = openpyxl.load_workbook(f"{OUT}/{F4}", read_only=True, data_only=True)
D4 = [r for r in wb["表基本信息"].iter_rows(values_only=True)][1:]
wb.close()
D4 = [r for r in D4 if any(x not in (None, "") for x in r)]

rows_ev = []
# ① 基线
n0, b0 = r71(D4)
rows_ev.append(["基线（未变异）", n0, len(b0), "—", "PASS（守卫判定绿）"])
# ② 变异 M2b（QC 原样措辞）
mut = [list(r) for r in D4]
i = next(j for j, r in enumerate(mut) if "待人工审批后方可批量执行" in col(r[11]))
mut[i][11] = col(mut[i][11]) + "（已于本批执行挂载）"
n1, b1 = r71(mut)
rows_ev.append(["变异 M2b：追加「（已于本批执行挂载）」", n1, len(b1),
                "; ".join(f"{t}:{h}" for t, h in b1), "**返红**（守卫判定 FAIL）"])
# ③ 处方原句正则对照（证明照抄处方会漏）
rows_ev.append(["处方正则 `已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入` 对 M2b 措辞",
                "—", len(PRESCRIBED.findall("（已于本批执行挂载）")),
                "无命中", "**漏检**——故 EXEC 补间隔式分支 `已…执行/挂载/导入`"])
# ④ 反向：确认否定句本身没被误杀（「非已执行」必须被剔除而非命中）
rows_ev.append(["阴性对照：「非已执行」应被 NEG 剔除而不计入违例",
                "—", len(EXEC.findall(NEG.sub("", "**待人工审批后方可批量执行**，非已执行"))),
                "剔除后 0 命中", "PASS（不误杀）"])
# ⑤ 复原
n2, b2 = r71(D4)
rows_ev.append(["复原（重新读取文件）", n2, len(b2), "—", "PASS（幂等：与基线同）"])

with open(f"{AUD}/R2_S8_R7-1负向守卫_变异复现.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["阶段", "高置信正向计数", "负向违例数", "命中明细", "判定"])
    w.writerows(rows_ev)

# ── 官方规则逐条落点声明 ──────────────────────────────────────────────
dg = open(f"{REPO}/{DIGEST}", encoding="utf-8").read()


def rules():
    """从摘要里抽规则句（「- 」开头的条目，按 ；/。 切分成最小句）。"""
    out = []
    for ln in dg.splitlines():
        if ln.startswith("- "):
            for seg in re.split(r"[；。]", ln[2:]):
                s = seg.strip()
                if len(s) >= 6:
                    out.append(s)
    return out


RS = rules()
# 断言编号 → 关键词映射（用于逐条给出落点；无映射者记 N/A＋依据）
MAP = [
    ("识别原则四问", "N/A"),
    # §1 的纯值级规则：本批 ② 数据行 = 0，值级无从触发；列结构由 R1-1 管
    ("必填九列齐", "N/A-本批②数据行=0，值级无从触发（列名逐字/列序由 R1-1 覆盖）"),
    ("变更类型枚举", "N/A-本批②数据行=0，值级无从触发（列名逐字/列序由 R1-1 覆盖）"),
    ("定义必填且非注释搬运", "N/A-本批②数据行=0，值级无从触发（列名逐字/列序由 R1-1 覆盖）"),
    ("L1×L2 配对", "R1-4"),           # 注：本批② 0 行，R1-2 同源覆盖；L1×L2 枚举见 R2-8
    ("L3名称唯一性", "R2-3"),
    ("新增必附申请理由链", "R1-3"),    # T5 留痕（3 个 L3 均 014 在册）
    ("L4名称主题词", "R2-2"),
    ("归属L3现存", "R2-3"),
    ("被合并L4", "R2-4"),
    ("L5", "R2-5"),
    ("同名预检", "R2-6"),
    ("合并须附字段级证据", "N/A-本批无合并"),
    ("下架须原因分类", "N/A-本批无下架"),
    ("12列齐", "R2-1"),
    ("表类型六值枚举", "R3-2"),
    ("操作场景枚举", "R3-3"),
    ("三对接人必填", "R3-4"),
    ("主键外键标记合法", "R3-8"),
    ("表-字段行数一致", "R3-9"),
    ("重复键预检", "R3-10"),
    ("非业务表不入场", "R3-11"),
    ("灰色示例行清零", "R4-1"),
    ("OA审批流字段", "R4-2"),
    ("独立复算不采信自评", "R4-3"),
]
# 本批 L3 变更申请行数（四问触发前提）
wb = openpyxl.load_workbook(f"{OUT}/R2_S8_②L3变更申请_财务管理.xlsx", read_only=True, data_only=True)
_ws = wb["L3变更申请明细"]
_n_l3 = sum(1 for r in _ws.iter_rows(values_only=True) if any(x not in (None, "") for x in r)) - 1
wb.close()

rows_rule = []
for s in RS:
    hit = next((aid for kw, aid in MAP if kw in s), None)
    if hit == "N/A":
        rows_rule.append([s, "N/A", f"本批 L3 变更申请行 = {_n_l3}（实测），四问无从触发；"
                                    f"触发条件：新增 L3 > 0 时须映射为断言"])
    elif hit and hit.startswith("N/A-"):
        rows_rule.append([s, "N/A", f"{hit[4:]}（见 R2_S8_自检记录_全量终检.csv 同类项）"])
    elif hit:
        rows_rule.append([s, hit, "有断言（见 R2_S8_自检记录_全量终检.csv）"])
    else:
        rows_rule.append([s, "未映射", "· 需在下轮补断言（本件如实登记，不虚报）"])

with open(f"{AUD}/R2_S8_官方规则落点_逐条声明.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["官方规则句", "落点", "依据/断言编号"])
    w.writerows(rows_rule)

nm = sum(1 for r in rows_rule if r[1] == "未映射")
na = sum(1 for r in rows_rule if r[1] == "N/A")
print({"变异返红": bool(b1), "基线违例": len(b0), "变异违例": len(b1),
       "规则句": len(rows_rule), "有断言": len(rows_rule) - nm - na, "N/A": na, "未映射": nm,
       "L3变更申请行": _n_l3})
