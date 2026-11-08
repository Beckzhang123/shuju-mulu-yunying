# -*- coding: utf-8 -*-
"""
S6 复签席独立复算（logic-modeler）
MUL-113 生产制造域验证 · S6 双签定稿

**独立性声明**：本脚本不 import、不调用、不复制执笔席（object-matcher）任何生成脚本；
所有期望值均由本席从上游底件（S3/S4 8a17c04+ef7dffe、S5 55f670e）**独立重算**，
不复用执笔席的中间结论。复算对象＝执笔席交付的 S6_定稿台账；执笔产物未入库时，
本脚本先产出本席自己的**独立期望值**，待执笔件到位后逐格 diff。

产物：
  审计/S6_复签_独立复算_生产制造.csv   本席独立算出的 14 行期望值
  审计/S6_复签_断言输出.csv            复签断言
  审计/S6_复签自证件.md                复签席复述＋断言结论
"""
import csv, os, subprocess, hashlib, io, sys
from collections import Counter, OrderedDict

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
P1_S3S4 = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
P2_S3S4 = f"{TASK}/产物/P2/S3S4_L3匹配_P2.csv"
S5_MERGE = f"{TASK}/产物/S5_L4归并表_生产制造.csv"
S5_MODEL = f"{TASK}/产物/S5_概念模型_生产制造.csv"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"

OUT_RECOMP = f"{TASK}/审计/S6_复签_独立复算_生产制造.csv"
OUT_ASSERT = f"{TASK}/审计/S6_复签_断言输出.csv"
OUT_MD = f"{TASK}/审计/S6_复签自证件.md"

# 基线常量（blob md5，二进制读；text=True 会做换行规范化导致漂移）
BASE = [
    ("8a17c04", "20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv", "8848c175fcdc66853460c596ae926484"),
    ("ef7dffe", "20261108_生产制造域验证/产物/P2/S3S4_L3匹配_P2.csv", "af3a9f6ffbd3d9b0ed989f3109faaa03"),
    ("55f670e", "20261108_生产制造域验证/产物/S5_L4归并表_生产制造.csv", "deafa068a88ebc2df06673fd9af84af7"),
    ("55f670e", "20261108_生产制造域验证/产物/S5_概念模型_生产制造.csv", "6722a90f951ac8e55283db88b940b2b5"),
]
RULE_COMMIT = "fb1986c"          # 派发单指定；注意该版含「R-A17 补充·待裁」节，本批不适用
EXPECT_ROWS, EXPECT_BI, EXPECT_L4 = 14, 14, 12
EXPECT_NEW, EXPECT_DTL, EXPECT_KEEP, EXPECT_PEND_DEC = 5, 2, 4, 3
EXPECT_PEND_MARK = 4
EXPECT_PEND_ROWS = ["7", "11", "12", "14"]   # 派发单指定：4 行待裁原样带出
# 禁读件（本单白名单明确）
BANNED = ["36e3b94", "4a54719", "a313bf3"]


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True)


def blob_md5(c, p):
    return hashlib.md5(subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"],
                                      capture_output=True).stdout).hexdigest()


def file_md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def rd(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def recompute():
    """从上游底件独立算出 S6 定稿台账的期望值（不复用执笔席任何逻辑）"""
    s3 = {}
    for tag, p in (("P1", P1_S3S4), ("P2", P2_S3S4)):
        for r in rd(p):
            t = r["物理表（表名@库）"].split("@")[0]
            s3[t] = dict(batch=tag, seq=int(r["序号"]), bi=r["BI业务项"],
                         l3=r["匹配结论L3对象"], l3full=r["结论对象归属（L1/L2/L2-1）"],
                         chan=r["匹配通道"], tier=r["证据链分级"][:1])
    s5 = {}
    for r in rd(S5_MERGE):
        t = r["物理表（表名@库）"].split("@")[0]
        s5[t] = dict(seq=int(r["序号"]), bi=r["BI业务项"], l3=r["归属L3（上游S3/S4）"],
                     l3full=r["结论对象归属（L1/L2/L2-1）"], l4=r["目标L4（主题词+后缀）"],
                     dec=r["L4决策（新建/沿用+扩展/随主表/待裁）"], newent=r["是否新增实体"],
                     pend=r["待裁标记"], batch=r["批次"])
    out = []
    for t in s3:                      # 以 S3/S4 为行轴（14 表全集）
        a, b = s3[t], s5[t]
        pend = b["pend"].startswith("待裁·不阻断")
        out.append(OrderedDict([
            ("行号（对齐S5）", b["seq"]),
            ("物理表（表名@库）", t + "@" + ("db_uc_scm" if t in
                {"bl_wms_welfare_shoe_in", "bl_wms_welfare_shoe_in_dtl", "bl_wms_welfare_shoe_out",
                 "bl_wms_welfare_shoe_out_dtl", "itg_dutylevel", "itg_worksite", "uc_announcement",
                 "uc_application", "itg_empwcode"} else
                {"por_edcp_brand_main": "portal_02", "box_factory_relation": "scs_ssp",
                 "org_organ_region": "scs_ssp", "t_ai_feedback": "ai", "t_brand_alias": "ai"}.get(t, "?"))),
            ("批次", a["batch"]),
            ("BI业务项", a["bi"]),
            ("L3", a["l3"].split("（")[0]),
            ("L3归属路径（L1/L2/L2-1）", a["l3full"]),
            ("L4", b["l4"]),
            ("L4决策", b["dec"]),
            ("是否新增实体", b["newent"]),
            ("状态", "待裁·不阻断" if pend else "已定稿"),
            ("上游S3S4回溯", f"{a['batch']}-第{a['seq']}行"),
            ("上游S5回溯", f"第{b['seq']}行"),
            ("上游匹配通道", a["chan"]),
            ("上游证据分级", a["tier"]),
        ]))
    out.sort(key=lambda r: r["行号（对齐S5）"])   # 按 S5 行序输出，与上游台账同序便于逐行核
    return out, s3, s5


CHECKS = []


def ck(code, ok, msg):
    CHECKS.append((code, "PASS" if ok else "FAIL", msg))


def run_z(exp, s3, s5):
    """核心复算断言（Z 组）——全部从上游独立算，不看执笔席中间值"""
    # 基线
    for i, (c, p, want) in enumerate(BASE, 1):
        got = blob_md5(c, p)
        ck(f"Z1.{i}", got == want, f"基线 {c} {os.path.basename(p)} md5｜期望={want[:12]} 实测={got[:12]}")
        ck(f"Z1.{i}b", git("diff", "--quiet", c, "--", p).returncode == 0,
           f"工作树对 {c} 的 {os.path.basename(p)} 无变更")
    # 行数与键集
    # 注意：exp 的「行轴」应恒等于 S3S4 的 14 表；若执笔件丢/多行，由 Z3 单独报，
    # 其余断言全部**按物理表定位**而非按行号，避免一处缺失把全组拖红（噪声掩盖真因）。
    ck("Z2", len(exp) == EXPECT_ROWS, f"14 表全集｜实测={len(exp)}")
    ck("Z2b", set(s3) == set(s5), f"S3/S4 与 S5 键集一致｜差集={set(s3)^set(s5) or '无'}")
    ck("Z3", {r["物理表（表名@库）"].split("@")[0] for r in exp} == set(s3),
       "复算行轴＝S3/S4 14 表（无漏无增）")
    # 分布（按物理表定位，不依赖行序）
    dec = Counter(r["L4决策"] for r in exp)
    ck("Z4", dec["新建"] == EXPECT_NEW and dec["随主表"] == EXPECT_DTL
       and dec["沿用+扩展"] == EXPECT_KEEP and dec["待裁"] == EXPECT_PEND_DEC,
       f"决策分布 新建{dict(dec).get('新建')}／随主表{dict(dec).get('随主表')}／"
       f"沿用+扩展{dict(dec).get('沿用+扩展')}／待裁{dict(dec).get('待裁')} "
       f"（期望 {EXPECT_NEW}/{EXPECT_DTL}/{EXPECT_KEEP}/{EXPECT_PEND_DEC}）")
    ck("Z4b", sum(dec.values()) == EXPECT_ROWS, f"分项和={sum(dec.values())} = 14")
    new = [r for r in exp if r["是否新增实体"] == "是"]
    ck("Z5", len(new) == EXPECT_NEW, f"新增实体 {len(new)}（期望 {EXPECT_NEW}）")
    # 待裁双口径
    pend_mark = [r for r in exp if r["状态"] == "待裁·不阻断"]
    ck("Z6", len(pend_mark) == EXPECT_PEND_MARK,
       f"待裁标记 {len(pend_mark)} 行（期望 {EXPECT_PEND_MARK}）")
    pend_rows = [r["上游S5回溯"].replace("第", "").replace("行", "") for r in pend_mark]
    ck("Z6b", sorted(pend_rows, key=int) == EXPECT_PEND_ROWS,
       f"待裁行号＝{sorted(pend_rows,key=int)}（派发单指定 {EXPECT_PEND_ROWS}）")
    pend_tabs = sorted(r["物理表（表名@库）"].split("@")[0] for r in pend_mark)
    ck("Z6b2", pend_tabs == sorted(["uc_announcement", "org_organ_region", "t_ai_feedback", "itg_empwcode"]),
       f"待裁表集（按表名核，抗行号漂移）＝{pend_tabs}")
    ck("Z6c", dec["待裁"] == EXPECT_PEND_DEC,
       f"决策='待裁' 仅 {dec['待裁']} 行；第 14 行决策=新建属「仅落位待裁」，不重复计")
    r14 = next(r for r in exp if r["上游S5回溯"] == "第14行")
    ck("Z6d", r14["L4决策"] == "新建" and r14["是否新增实体"] == "是" and r14["状态"] == "待裁·不阻断",
       f"第14行 形态B：决策={r14['L4决策']} 新增={r14['是否新增实体']} 状态={r14['状态']}")
    # BI:L4
    bi = len({r["BI业务项"] for r in exp})
    l4 = len({r["L4"].split("（")[0] for r in exp if r["L4决策"] != "随主表"})
    ck("Z7", (bi, l4) == (EXPECT_BI, EXPECT_L4) and bi != l4,
       f"BI:L4 = {bi}:{l4} ≠ 1:1")
    # 双向回溯完整性
    bad = [r["物理表（表名@库）"] for r in exp
           if not r["上游S3S4回溯"] or not r["上游S5回溯"]]
    ck("Z8", not bad, f"双向回溯字段齐备｜缺={bad or '无'}")
    # 回溯指针真实可达（逐行回底件核）
    broken = []
    for r in exp:
        t = r["物理表（表名@库）"].split("@")[0]
        n3 = int(r["上游S3S4回溯"].split("-第")[1].replace("行", ""))
        n5 = int(r["上游S5回溯"].replace("第", "").replace("行", ""))
        if s3[t]["seq"] != n3 or s5[t]["seq"] != n5:
            broken.append((t, n3, n5))
    ck("Z8b", not broken, f"回溯指针可回到底件实际行号｜断链={broken or '无'}")
    # 不直接重构上游：状态只有两值
    ck("Z9", {r["状态"] for r in exp} <= {"已定稿", "待裁·不阻断"},
       f"状态取值域｜实测={sorted({r['状态'] for r in exp})}")
    # L4→L3 单射（同一 L4 不得挂两个 L3）
    e2l = {}
    for r in exp:
        e2l.setdefault(r["L4"].split("（")[0], set()).add(r["L3"])
    viol = {k: v for k, v in e2l.items() if len(v) > 1}
    ck("Z10", not viol, f"L4→L3 单射（禁 N:1）｜违例={viol or '无'}")
    # 命名：不得以「表」结尾（规范10）；但**在册沿用名**（R-N1 旧名优先）豁免——
    # 豁免集从 614 在册实体名实读，不硬编码（实测在册 3040 名中 410 个以「表」结尾，
    # 规范10 与在册目录本身冲突，只能按 R-N1 让位于旧名，并在冲突清单登记）。
    import pandas as pd
    onreg = set(pd.read_excel(f"{REPO}/04_知识/平台四目录/业务目录.xlsx")["*逻辑实体名称"]
                .astype(str).str.strip())
    viol_name = [r["L4"].split("（")[0] for r in exp
                 if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] not in onreg]
    ck("Z10b", not viol_name, f"L4 命名不以「表」结尾（在册沿用名豁免，豁免集实读 614）｜违例={viol_name or '无'}")
    exempt = sorted({r["L4"].split("（")[0] for r in exp
                     if r["L4"].split("（")[0].endswith("表") and r["L4"].split("（")[0] in onreg})
    ck("Z10c", True, f"规范10 豁免清单（在册旧名，R-N1）：{exempt}")
    return CHECKS


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader(); w.writerows(rows)


def main():
    exp, s3, s5 = recompute()
    write_csv(OUT_RECOMP, exp)
    checks = run_z(exp, s3, s5)
    with open(OUT_ASSERT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["断言号", "结果", "说明"]); w.writerows(checks)
    nfail = sum(1 for c in checks if c[1] == "FAIL")
    for c in checks:
        if c[1] == "FAIL":
            print("FAIL", c[0], c[2])
    print(f"复签独立复算：{len(checks)} 项，{len(checks)-nfail} PASS，{nfail} FAIL")
    print("独立复算 md5:", file_md5(OUT_RECOMP))
    return nfail


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
