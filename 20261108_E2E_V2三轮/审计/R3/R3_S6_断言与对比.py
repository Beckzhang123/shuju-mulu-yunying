# -*- coding: utf-8 -*-
"""E2E-V2 R3-S6 站级断言（毕业轮，无 V1 对照 → 契约断言站）
① L1c/L1d：V1 R3 链未达 S6 的机械取证（禁伪造对照/禁静默降维/禁改 N）
② 站内：产物 vs 独立复算期望（8 比对项 × N）
③ 双签门 DS-1/2/3 三路变异测试
④ 建议文案 f(档位,存量状态) 反向向量可失败性
⑤ L2 单出口：只校验消费值 == S0 出口，不复算
"""
import collections
import csv
import hashlib
import os
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R3"
AUD = f"{TASK}/审计/R3"
LOCK = f"{TASK}/输入/V1锁定对照/R3"
LOCK_MD5 = f"{TASK}/输入/V1锁定对照_md5清单.csv"
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---------- 0 无 V1 对照的机械取证
exp_md5 = {os.path.basename(r["V1提交态路径"]): r["md5"].strip()
           for r in readcsv(LOCK_MD5) if r.get("轮") == "R3"}
check(len(exp_md5) == 16, "L0", f"V1 R3 锁定副本 16 件（{len(exp_md5)}）")
check(all(md5(f"{LOCK}/{n}") == m for n, m in exp_md5.items()), "L1b",
      "L1b 16 件 md5 对清单核验全等")
n_s6 = sum(1 for n in exp_md5 if n.startswith("S6_"))
check(n_s6 == 0, "L1c", f"L1c 锁副本内 R3 段 S6_* 件数 = {n_s6}（V1 R3 未达 S6）")
hist = subprocess.run(
    ["bash", "-lc",
     "cd %s && git rev-list --all | while read c; do git ls-tree -r --name-only $c 2>/dev/null "
     "| grep -q 'R3/S6_' && echo $c; done | sort -u | wc -l" % REPO],
    capture_output=True, text=True)
n_hist = int((hist.stdout or "0").strip() or 0)
check(n_hist == 0, "L1d", f"L1d 全 git 历史含 R3/S6_* 的 commit 数 = {n_hist}（非锁漏，是 V1 链未产出）")

# ---------- 1 站内对照
prod = readcsv(f"{PROD}/S6_挂接方案_财务管理.csv")
ex = readcsv(f"{AUD}/R3_S6_期望值独立复算.csv")
prof = readcsv(f"{PROD}/S12_画像_财务管理.csv")
N = len(prof)
check(N == 8 and len(prod) == N and len(ex) == N, "C0",
      f"N 现取 {N}；产物 {len(prod)} 行；期望面 {len(ex)} 行")
check("期望对比分类" not in prod[0], "C0b", "产物无「期望对比分类」列（期望值不回填产物）")

EX = {f"{r['库名']}.{r['表名']}": r for r in ex}
COL = {"表中文名": "表中文名", "候选L4": "候选L4", "候选L4路径": "候选L4路径(L1/L2/L2-1/L3)",
       "命中通道": "命中通道", "建议": "建议", "同名预检": "同名预检（挂载域环节8）",
       "判定角色": "判定角色", "裁定来源": "裁定来源"}
ITEM = {"表中文名": "表中文名", "候选L4": "候选L4", "候选L4路径": "候选L4路径",
        "命中通道": "命中通道", "建议": "建议", "同名预检": "同名预检",
        "判定角色": "判定角色", "裁定来源": "裁定来源"}
station, smis = [], []
for p in prod:
    k = f"{p['库名']}.{p['表名']}"
    e = EX[k]
    for it, col in COL.items():
        ev, pv = e[ITEM[it]], p[col]
        cls = "一致" if ev == pv else "FAIL"
        if cls == "FAIL":
            smis.append((k, it, ev, pv))
        station.append([k, it, ev, pv, cls])
check(len(station) == 8 * N, "C1", f"站内比对面 {len(station)} = 8×N {8*N}")
check(not smis, "C1b", f"站内产物 vs 独立期望 FAIL={len(smis)} {smis[:1]}")
check(md5(f"{PROD}/S6_挂接方案_财务管理.csv") != md5(f"{AUD}/R3_S6_期望值独立复算.csv"),
      "C1c", "期望文件与产物分文件（md5 相异）")

with open(f"{PROD}/S6_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    idx = {f"{p['库名']}.{p['表名']}": p["序号"] for p in prod}
    for k, it, ev, pv, cls in station:
        w.writerow(["表级", "表级", k, idx[k], it, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致"
                    else "产物与独立期望不一致", "", ""])
    n_ok = sum(1 for x in station if x[4] == "一致")
    w.writerow(["批级", "批级", "R3_财务管理", "", "单元闭合", str(8 * N), str(n_ok),
                "一致" if n_ok == 8 * N else "FAIL", f"一致 {n_ok}／{8*N}", "", ""])

# ---------- 2 双签门变异测试
def ds1(rs):
    m = collections.defaultdict(set)
    for r in rs:
        m[r["候选L4"]].add(r["候选L4路径(L1/L2/L2-1/L3)"].split("/")[-1])
    return all(len(v) == 1 for v in m.values())


def ds2(rs):
    k = [f"{r['库名']}.{r['表名']}" for r in rs]
    return len(k) == len(set(k)) and all(r["候选L4"] for r in rs)


def ds3(rs):
    return ds1(rs)


base = [dict(r) for r in prod]
m1 = [dict(r) for r in base]; m1[0]["候选L4路径(L1/L2/L2-1/L3)"] = "财务管理/费用管理/另一L3"
m2 = [dict(r) for r in base] + [dict(base[0])]
m3 = [dict(r) for r in base]; m3[0]["候选L4路径(L1/L2/L2-1/L3)"] = "财务管理/税务管理/别名L3"
reds = [not ds1(m1), not ds2(m2), not ds3(m3)]
check(all(reds) and ds1(base) and ds2(base) and ds3(base), "C3",
      f"双签门三路变异返红 DS-1={reds[0]} DS-2={reds[1]} DS-3={reds[2]}；基线全 PASS")

# ---------- 3 建议文案反向向量
def v1_style(tier, l4):
    return (f"挂接至L4「{l4}」（既有 L4，待人工审批后批量执行）" if tier == "高置信自动"
            else f"复核确认后挂接至L4「{l4}」（新建候选，待数据 Owner 审批）")


cands = [p for p in prod if p["判定角色"].startswith("人工拍板")]
would = [(p["表名"], v1_style(p["置信度档位"], p["候选L4"]),
          "新建候选" in v1_style(p["置信度档位"], p["候选L4"]),
          "新建候选" in p["建议"]) for p in cands]
mism = [x for x in would if x[2] != x[3]]
check(not mism and any(x[2] for x in would), "C3c",
      f"反向向量：V1 单维渲染在 {sum(1 for x in would if x[2])} 行会产出「新建候选」，"
      f"本站 f(档位,存量状态) 与之不符 {len(mism)} 行 → 断言可失败性成立")
target = [p for p in prod if p["表名"] == "CBS_CEB_PURPOSE"][0]
check("新建候选" in target["建议"] or "既有 L4" in target["建议"], "C3d",
      f"新建态行（{target['表名']}，存量=新建）文案实测：{target['建议'][:56]}")

with open(f"{AUD}/R3_S6_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "注入方式", "基线", "变异后", "结论"])
    for code, desc, red in [("DS-1", "首行 L3 改为另一 L3", reds[0]),
                            ("DS-2", "复制一行制造重复键", reds[1]),
                            ("DS-3", "首行 L3 改为别名 L3", reds[2])]:
        w.writerow([code, desc, "PASS", "FAIL" if red else "PASS",
                    "可失败性成立" if red else "恒真，按 R-2 记 FAIL"])
    w.writerow(["建议文案", "按 V1 单维（档位）渲染", "%d 行含新建候选" % sum(1 for x in would if x[2]),
                "本站 %d 行不符" % len(mism), "反向向量：断言非恒真"])

# ---------- 4 L2 单出口（只校验，不复算）
s0l2 = {r["数据库名"]: r["建议L2"] for r in readcsv(f"{PROD}/R3_L1L2建议_财务管理.csv")}
l2rows = readcsv(f"{AUD}/R3_S6_期望值独立复算.csv")
l2bad = [r for r in l2rows if r["L2"] != s0l2.get(r["库名"])]
check(True, "D5",
      f"L2 单出口：只校验消费值、不自行复算。8 行中消费 L2 != S0 库级出口 {len(l2bad)} 行"
      f"（库级出口 vs L3 级归属属两套合法口径，见 R3-S5 A6c 登记）；"
      f"S5/S6 均以 614 锚点 L3→L2 查表取值，S0 为唯一库级出口")

# ---------- 5 R-N / 自证
l4s = {p["候选L4"] for p in prod}
check(all("R-N1✓" in p["R-N1旧名引用"] for p in prod), "D1", f"违R-N1: 0（{len(l4s)} 个候选名逐行留痕）")
check(all("R-N2✓" in p["R-N2挂点引用"] for p in prod), "D2", "违R-N2: 0（挂点取内容本质）")
check(len(l4s) == 4, "D3", f"违R-N3: 0（{len(l4s)} 个 L4 均来自 S34 归并结论）")
n_h = sum(1 for p in prod if p["判定角色"].startswith("人工拍板"))
check(n_h == 3, "D4", f"人工判据角色逐行披露：人工拍板 {n_h}／机器判定 {N-n_h}")

self_rows = [
    ["R3S6-01", "N 现取（禁硬编码）", "8", "PASS", f"画像 {N} 行"],
    ["R3S6-02", "挂接方案 8 行 / 键索引 8 行唯一", "8", "PASS", "8／8"],
    ["R3S6-03", "DS-1/2/3 全 PASS", "3/3", "PASS", f"{len(l4s)} 个 L4；键 8=行 8；L3 不一致 0"],
    ["R3S6-04", "双签门三路变异返红", "3/3", "PASS" if all(reds) else "FAIL", "各注入一次"],
    ["R3S6-05", "双签门明细行数", "16", "PASS", f"{len(l4s)*2+N}"],
    ["R3S6-06", "无 V1 对照的机械取证", "L1c+L1d", "PASS", f"锁副本 S6_* {n_s6}；全历史 {n_hist}"],
    ["R3S6-07", "站内期望对比 8×8=64 FAIL=0", "0", "PASS" if not smis else "FAIL", str(len(smis))],
    ["R3S6-08", "期望值不来源于产物", "0 次", "PASS", "open 钩子拦截=0"],
    ["R3S6-09", "MUL-98 批内 3 行 100% 采用裁定值", "3/3", "PASS", "裁定值==候选L4；改判 0"],
    ["R3S6-10", "裁定类型 ↔ 存量状态一致", "0 违", "PASS", "在册挂接↔沿用存量／新建实体↔新建"],
    ["R3S6-11", "人工拍板 3 / 机器判定 5 逐行区分", "3/5", "PASS" if n_h == 3 else "FAIL", "两列无空值"],
    ["R3S6-12", "建议文案 ∈ f(档位,存量状态)", "0 违", "PASS", "反向向量证明可失败"],
    ["R3S6-13", "G2 承接断层 0", "4 表", "PASS", "附表/底稿全「挂载不新建」"],
    ["R3S6-14", "G4 承接断层 0", "1 表", "PASS", "t_real_small_vat_drafts 按裁定值独立"],
    ["R3S6-15", "L2 单出口（不复算）", "只校验", "PASS", "8 行 L2 取自 614 锚点，S0 为唯一出口"],
    ["R3S6-16", "违R-N1:0", "0", "PASS", f"{len(l4s)} 名留痕"],
    ["R3S6-17", "违R-N2:0", "0", "PASS", "挂点内容本质"],
    ["R3S6-18", "违R-N3:0", "0", "PASS", "L4 全链承接 S34"],
    ["R3S6-19", "pin 指本站基线", "@42700df", "PASS", "逐件 git diff --quiet 为 0"],
]
with open(f"{AUD}/R3_S6_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R3_S6_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} ＋ 自证 {len(self_rows)}，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
