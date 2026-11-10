#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""继承面前批终裁装载（R-N1／R-A9／ADV-20261110-06 P0-C）。

判据：
  · **L3 终裁值**取前批终裁（2.2 S5_SP3终裁回填／S7；2.3 S5_SP3终裁结果；C维持 S2S4_挂载判定_v2），
    R-N20 路径取末段归一。
  · **处置类**（EXCLUDE/挂靠/暂缓）取前批终裁列，**不取**本批存档预判列（P0-C 实证：crm_gateway 9 表
    存档=NORMAL／2.3终裁=T2）。
  · 本批 S2/S3 若与前批终裁**同向**→ 直接沿袭；**异向**→ 不静默改判（R-N1／R-A9），
    记「差异报备」并交 S5（SP3），同时回帖报差异。
"""
import csv, os, re, collections

ROOT = "/home/knodo/catalog-workspace"
B = os.path.join(ROOT, "20261110_第2.6批_跨域挂载")
OUT_P = os.path.join(B, "产物")

ANCHORS = {
    "2.2_S7": "970f9cd",
    "2.2_S5": "a07f890",
    "2.3_S5": "7d5650d",
    "C199_S2S4": "6e7b9e5",
    "C199_RA45": "本批最新",
}


def _grab(path, dk, tk, cols, keys):
    out = {}
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return out
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        k = (r.get(dk, ""), r.get(tk, ""))
        if k in keys:
            out[k] = {c: (r.get(c) or "").strip() for c in cols}
    return out


def _lastseg(v):
    v = (v or "").strip()
    if not v or v.startswith("（") or v.startswith("—") or v.startswith("("):
        return ""
    return v.split("/")[-1].strip()


def load(keys):
    S7 = _grab("20261109_第2.2批_跨域挂载/产物/S7_挂载方案.csv", "数据库名", "表英文名称",
               ["处置类R-A21", "L1数据域", "L2数据主题", "L3业务对象", "L4逻辑实体"], keys)
    S5_22 = _grab("20261109_第2.2批_跨域挂载/产物/S5_SP3终裁回填.csv", "数据库名", "表英文名称",
                  ["终裁结论", "终裁L3", "终裁L4"], keys)
    S5_23 = _grab("20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv",
                  "数据库名", "表英文名称",
                  ["终裁结论", "终裁L1", "终裁L2", "终裁L3", "终裁L4", "SP3单列"], keys)
    C199 = _grab("20261109_C维持199表全流程/产物/S2S4_挂载判定_v2.csv", "库", "表",
                 ["形态判定", "候选挂点", "在册", "档位"], keys)
    # 暂缓清单＝暂缓/出流程面的登记件（2.3 增强后为终态，2.2 为全量）
    HOLD23 = _grab("20261109_第2.3批_跨域挂载/产物/暂缓清单_S8_第2.3批.csv",
                   "数据库名", "表英文名称",
                   ["处置类", "暂缓原因分类", "原因说明", "终裁/建议L3"], keys)
    HOLD22 = _grab("20261109_第2.2批_跨域挂载/产物/暂缓清单_S8.csv", "数据库名", "表英文名称",
                   ["暂缓原因分类", "备注"], keys)
    RA45 = _grab("20261110_C维持199_RA45重判/产物/S2_表画像_C维持199_R-A45重判.csv",
                 "数据库名", "表英文名称", ["处置类(R-A21)", "定性依据"], keys)

    out = {}
    for k in keys:
        r = {"L3": "", "L4": "", "disp": "", "l1": "", "l2": "",
             "src": "", "scope": "", "held": False, "basis": ""}

        if k in S5_23:
            x = S5_23[k]
            r.update(L3=_lastseg(x["终裁L3"]), L4=x["终裁L4"], l1=x["终裁L1"], l2=x["终裁L2"],
                     basis=x["终裁结论"], held=(x["SP3单列"] == "是"),
                     src=f"2.3批 S5_SP3终裁结果@{ANCHORS['2.3_S5']}", scope="2.3批")
            r["disp"] = ("EXCLUDE" if x["终裁结论"].startswith("EXCLUDE")
                         else "暂缓" if x["终裁结论"].startswith("暂缓") else "挂靠")
        if k in S5_22:
            x = S5_22[k]
            r.update(L3=_lastseg(x["终裁L3"]) or r["L3"], L4=x["终裁L4"] or r["L4"],
                     basis=x["终裁结论"], src=f"2.2批 S5_SP3终裁回填@{ANCHORS['2.2_S5']}", scope="2.2批")
            r["disp"] = "挂靠"
        if k in S7:
            x = S7[k]
            if not r["L3"]:
                r["L3"] = _lastseg(x["L3业务对象"])
            if not r["disp"]:
                d = x["处置类R-A21"]
                r["disp"] = ("EXCLUDE" if d == "EXCLUDE" else "挂靠")
            r["l1"], r["l2"] = x["L1数据域"], x["L2数据主题"]
            r["L4"] = r["L4"] or x["L4逻辑实体"]
            r["src"] = (r["src"] + "＋" if r["src"] else "") + \
                       f"2.2批 S7_挂载方案@{ANCHORS['2.2_S7']}"
            r["scope"] = r["scope"] or "2.2批"
        if k in HOLD23:
            x = HOLD23[k]
            if not r["L3"]:
                r["L3"] = _lastseg(x["终裁/建议L3"])
            if not r["disp"]:
                r["disp"] = "EXCLUDE" if x["处置类"] == "EXCLUDE" else "暂缓"
            r["held"] = (r["disp"] == "暂缓")
            r["src"] = (r["src"] + "＋" if r["src"] else "") + \
                       "2.3批 暂缓清单_S8@da0239b"
            r["scope"] = r["scope"] or "2.3批"
            r["basis"] = r["basis"] or (x["暂缓原因分类"] + "：" + x["原因说明"][:70])
        if k in HOLD22 and not r["disp"]:
            x = HOLD22[k]
            r["disp"] = "EXCLUDE" if x["暂缓原因分类"].startswith("出流程") else "暂缓"
            r["held"] = (r["disp"] == "暂缓")
            r["src"] = "2.2批 暂缓清单_S8@970f9cd"
            r["basis"] = r["basis"] or x.get("备注", "")[:70]
        if k in C199:
            x, y = C199[k], RA45.get(k, {})
            r["L3"] = r["L3"] or x.get("候选挂点", "")
            r["disp"] = {"EXCLUDE": "EXCLUDE", "T2": "挂靠", "NORMAL": "挂靠", "T1": "挂靠"}.get(
                y.get("处置类(R-A21)", ""), r["disp"] or "挂靠")
            r["src"] = (r["src"] + "＋" if r["src"] else "") + \
                       f"C维持199 S2S4_挂载判定_v2@{ANCHORS['C199_S2S4']}＋R-A45重判"
            r["scope"] = "C维持199"
            r["basis"] = r["basis"] or f"档位={x.get('档位','')}／形态={x.get('形态判定','')}"
        out[k] = r
    return out


# 处置类同向性判据（R-A21 四分类 + 暂缓）
FAMILY = {"NORMAL": "挂靠", "T1": "挂靠", "T2": "挂靠", "挂靠": "挂靠",
          "EXCLUDE": "EXCLUDE", "暂缓": "暂缓"}


def same_direction(prior_disp, cur_disp):
    return FAMILY.get(prior_disp) == FAMILY.get(cur_disp)


def family_of_prior(p):
    """前批终裁的处置族。`held=True`（SP3单列）优先于字面 disp——2.3 批暂缓行的 disp 记 挂靠。

    前批无记录（src 空）→ 返回 None，由调用方走「无记录→SP3」分支，不得默认成「挂靠」。
    """
    if not p.get("src"):
        return None
    if p.get("held"):
        return "暂缓"
    d = p.get("disp", "")
    if d == "EXCLUDE":
        return "EXCLUDE"
    if d == "暂缓":
        return "暂缓"
    return "挂靠"
