#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R3-S1-2 独立断言脚本（自证件 5 列制：编号,断言,期望,结论,实测）

不复用构建脚本中间量；双跑 md5（PYTHONHASHSEED 0/1）；全部从源/批清单/期望面重新计算。
输出：审计/R3/R3_S12_自证件_断言输出.csv ＋ .md（两件同源）
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl


# 补样 delta（幂等）：断言前确保批清单已 append（防基线包并发复位）
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("_appendmod", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "R2R3_补样_append.py"))
_appendmod = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_appendmod)

ROOT = "/home/knodo/catalog-workspace"
BASE = os.path.join(ROOT, "20261107_E2E三轮测试")
BATCH = os.path.join(BASE, "输入/R3_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
SAN = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
EXPECT = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
S0_SYS = os.path.join(BASE, "产物/R3/R2_系统清单_财务管理.csv")
PROF = os.path.join(BASE, "产物/R3/S12_画像_财务管理.csv")
CMP = os.path.join(BASE, "产物/R3/S12_期望对比报告_财务管理.csv")
KIDX = os.path.join(BASE, "产物/R3/S12_键索引_财务管理.csv")
EVID = os.path.join(BASE, "审计/R3/R3_S12_判定证据底稿.csv")
PREREG = os.path.join(BASE, "产物/R3/S12_替身关联BI预登记_财务管理.csv")
BUILDER = os.path.join(BASE, "审计/R3/R3_S12_执行脚本.py")
OUT_CSV = os.path.join(BASE, "审计/R3/R3_S12_自证件_断言输出.csv")
OUT_MD = os.path.join(BASE, "审计/R3/R3_S12_自证件_断言输出.md")

SUBJECTS = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
            '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
            '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
            '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
            '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
            '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
            '商品主管']
COMPARE_COLS = ["表英文名称", "表中文名称", "所属系统", "所属BI业务项", "表的作用",
                "是否非业务表", "数据库名", "依据分级"]
METRIC = re.compile(r'(量|数|额|率|金额|销量|销售|占比|比|score|qty|amt|rate)', re.I)
DATE = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类|品牌|供应商|会员|客户|订单|'
                    r'仓库|部门|组织|机构|城市|地区|区域|国家|币种|单位|款|仓)', re.I)
STATUS = re.compile(r'(状态|flag|status|标识|标记)', re.I)
STOP = set('用于 场景 进行 按 与 及 各 在 中 下 的 了 和 对 将 为 等 后 前 上 至 从'.split())


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bi_root(bi):
    return re.sub(r"（[^（）]*）", "", bi or "").strip()


def main():
    _appendmod.ensure(BATCH, _appendmod.R3_ADD)
    checks = []

    def add(code, name, expect, ok, actual):
        checks.append([code, name, expect, "PASS" if ok else "FAIL", actual])

    batch = read_csv(BATCH)
    bkeys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    prof = read_csv(PROF)
    pkeys = [(x["表英文名称"], x["数据库名"]) for x in prof]
    exp = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(EXPECT)}
    cmp_rows = read_csv(CMP)
    kidx = read_csv(KIDX)

    # 源字段
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    fields = collections.defaultdict(set)
    fmeta = collections.defaultdict(list)
    ds = collections.defaultdict(collections.Counter)
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        k = (r[0], r[6])
        if k in set(bkeys):
            fields[k].add(r[2])
            fmeta[k].append((r[2], r[3]))
            ds[k][r[5]] += 1
    wb.close()

    # ---------- A0 双跑 md5 ----------
    mds = {}
    for seed in ("0", "1"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                       env=env, capture_output=True)
        mds[seed] = [(md5(p), os.path.basename(p)) for p in (PROF, CMP, KIDX, EVID, PREREG)]
    idem = mds["0"] == mds["1"]
    md5_txt = "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"])
    add("A0", "开检：双跑 md5 全等（PYTHONHASHSEED 0/1）",
        "5 件产物 md5 逐一相同", idem, md5_txt + f"；两次一致={idem}")

    # ---------- A1 行数对账 ----------
    a1 = len(prof) == len(bkeys) == 9 and set(pkeys) == set(bkeys)
    add("A1", "行数对账：产物==批清单==上游基线",
        "三数相等（9）且双向差集空",
        a1, f"产物 {len(prof)} / 批清单 {len(bkeys)} / 期望面命中 {sum(1 for k in pkeys if k in exp)}；"
            f"双向差集 {sorted(set(pkeys) ^ set(bkeys))}")

    # ---------- A2 零空值 ----------
    ten = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
           "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
    empty = [(x["表英文名称"], c) for x in prof for c in ten if not (x[c] or "").strip()]
    add("A2", "零空值：十列全量非空", "空格 0",
        not empty, f"{len(prof)} 行 × {len(ten)} 列；空格 {len(empty)} {empty[:3]}")

    # ---------- A3 键唯一 ----------
    dup = [k for k, v in collections.Counter(pkeys).items() if v > 1]
    a3 = len(pkeys) == len(set(pkeys)) == 9 and not dup
    add("A3", "键唯一：物理键集合==行数", "重复 0",
        a3, f"{len(prof)} 行 / {len(set(pkeys))} 唯一键；重复 {len(dup)}")

    # ---------- A4 枚举受控 ----------
    v6_bad = [x["表英文名称"] for x in prof if x["是否非业务表"] not in ("是", "否")]
    vg_bad = [x["表英文名称"] for x in prof if x["依据分级"] not in ("A", "B", "C")]
    add("A4", "枚举受控：是否非业务表/依据分级", "违例 0",
        not v6_bad and not vg_bad,
        f"是否非业务表违例 {len(v6_bad)}；依据分级违例 {len(vg_bad)}；"
        f"值域 {sorted({x['是否非业务表'] for x in prof})}/{sorted({x['依据分级'] for x in prof})}")

    # ---------- A5 引用完整 ----------
    not_in_batch = [k for k in pkeys if k not in set(bkeys)]
    add("A5", "引用完整：产物键逐行回指批清单", "未命中 0",
        not not_in_batch, f"未命中 {len(not_in_batch)} {not_in_batch[:3]}")

    # ---------- A6 范围双向 ----------
    add("A6", "范围双向：产物键集==批清单键集", "超范围 0；缺口 0",
        set(pkeys) == set(bkeys) and len(pkeys) == 9,
        f"超范围 {len(set(pkeys) - set(bkeys))}；缺口 {len(set(bkeys) - set(pkeys))}")

    # ---------- A7 判定证据底稿完整 ----------
    ev = read_csv(EVID)
    ev_keys = {(x["表英文名称"], x["数据库名"]) for x in ev}
    ev_ok = (len(ev) == 9 and ev_keys == set(bkeys)
             and all(x["BI根名"] and x["字段总数"] for x in ev))
    add("A7", "判定证据底稿完整（Bq2/Bq3/Bq4 回源载体）",
        "9 行且键集==批清单；BI根名/字段数字段非空",
        ev_ok, f"底稿 {len(ev)} 行；键集一致={ev_keys == set(bkeys)}；空值 {sum(1 for x in ev if not x['BI根名'])}")

    # ---------- P1 替身关联 BI 预登记 ----------
    pre = read_csv(PREREG)
    in_batch = [x for x in pre if x["是否R3批内"] == "是"]
    out_batch = [x for x in pre if x["是否R3批内"] == "否"]
    pre_ok = (len(pre) == 3 and len(in_batch) == 3 and len(out_batch) == 0
              and all(x["画像层BI业务项"] for x in pre)
              and all("预登记·非判定" in x["说明"] for x in pre)
              and all((x["键(表@库)"].split("@")[0], x["键(表@库)"].split("@")[1]) in exp for x in pre))
    add("P1", "替身关联 3 表画像层 BI 预登记（S5/S6 前置证据，非判定）",
        "3 行（批内 3，行15 补样后转批内）；BI 非空；均可在 585 画像回源；标注非判定",
        pre_ok, f"预登记 {len(pre)} 行；批内 {len(in_batch)}／批外 {len(out_batch)}；"
                f"BI 空 {sum(1 for x in pre if not x['画像层BI业务项'])}")

    # ---------- V6 互斥 ----------
    v6 = [x["表英文名称"] for x in prof
          if (x["是否非业务表"] == "是") != (x["所属BI业务项"] == "无（技术实现表）")]
    add("V6", "互斥：非业务=是 ⇔ BI=无（技术实现表）", "双向无一例外",
        not v6, f"违例 {len(v6)} {v6[:3]}")

    # ---------- V16 逐对同构统一 ----------
    fam = collections.defaultdict(list)
    for k in pkeys:
        fam[k[0]].append(k)
    v16 = []
    pairs = iso_pairs = 0
    for n, ks in fam.items():
        if len(ks) < 2:
            continue
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                pairs += 1
                if fields[a] == fields[b]:
                    iso_pairs += 1
                    ra = bi_root(next(x["所属BI业务项"] for x in prof if (x["表英文名称"], x["数据库名"]) == a))
                    rb = bi_root(next(x["所属BI业务项"] for x in prof if (x["表英文名称"], x["数据库名"]) == b))
                    na = next(x["是否非业务表"] for x in prof if (x["表英文名称"], x["数据库名"]) == a)
                    nb = next(x["是否非业务表"] for x in prof if (x["表英文名称"], x["数据库名"]) == b)
                    if ra != rb or na != nb:
                        v16.append((a, b, ra, rb))
    add("V16", "跨库同构逐对统一（BI 根名+业务性）", "同构对违例 0",
        not v16, f"同名对 {pairs}；同构对 {iso_pairs}；违例 {len(v16)} {v16[:2]}")

    # ---------- V17 同库同源系统唯一 ----------
    grp = collections.defaultdict(set)
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        primary = sorted(ds[k].items(), key=lambda t: (-t[1], t[0]))[0][0]
        grp[(x["数据库名"], primary)].add(x["所属系统"])
    v17 = {k: v for k, v in grp.items() if len(v) > 1}
    add("V17", "同库同源系统唯一（主源驱动多名须留痕）", "多名组 0（或已留痕）",
        not v17, f"分组 {len(grp)}；多名组 {len(v17)} {list(v17)[:2]}；"
                 f"主源驱动多名须留痕（见 S0 双名并存登记）")

    # ---------- Bq1 主语 ----------
    bad_subj = [(x["表英文名称"], x["一句话业务场景"][:12]) for x in prof
                if not any(x["一句话业务场景"].startswith(s) for s in SUBJECTS)]
    subj_dist = collections.Counter(
        next((s for s in SUBJECTS if x["一句话业务场景"].startswith(s)), "OTHER") for x in prof)
    add("Bq1", "主语五类硬规范", "违例 0；白名单岗位",
        not bad_subj, f"违例 {len(bad_subj)}；分布 {dict(subj_dist)}")

    # ---------- Bq2 BI 命名 ----------
    syswords = ("系统", "平台", "BI系统", "主题域")
    bad_bi = []
    for x in prof:
        bi = x["所属BI业务项"]
        k = (x["表英文名称"], x["数据库名"])
        names = x["表中文名称"] + " " + " ".join(c for _, c in fmeta[k] if c)
        toks = set()
        for seg in re.findall(r"[一-鿿]{2,}", re.sub(r"[（）]", "|", bi)):
            for i in range(len(seg) - 1):
                toks.add(seg[i:i + 2])
        toks = {t for t in toks if t not in ("信息", "数据", "明细", "记录", "业务", "财务")}
        if any(w in bi for w in syswords) or not any(t in names for t in toks):
            bad_bi.append((x["表英文名称"], bi))
    add("Bq2", "BI 命名规范（名词短语·非系统名·字段/表名可佐证）", "违例 0",
        not bad_bi, f"核查 {len(prof)}；违例 {len(bad_bi)} {bad_bi[:3]}")

    # ---------- Bq3 非业务判定字段形态证据 ----------
    bad_biz = []
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        names = [c for _, c in fmeta[k] if c]
        m = sum(1 for c in names if METRIC.search(c))
        d = sum(1 for c in names if DATE.search(c))
        e = sum(1 for c in names if ENTITY.search(c))
        s = sum(1 for c in names if STATUS.search(c))
        # 技能 §4.2：含金额/数量/日期/状态流转/业务主体 → 业务表（四类信号任一组合即可）
        business_shape = (m >= 1) or (s >= 1 and e >= 1) or (d >= 1 and e >= 1)
        # 技能 §4.1 业务维度字典（可作分析维度，判业务表）：极小字典且维度名可举
        flds = fmeta[k]
        has_name = any(("名" in c or "name" in (f or "").lower()) for f, c in flds)
        has_key = any((f or "").upper() == "ID" or "编码" in c or "code" in (f or "").lower()
                      for f, c in flds)
        dim_dict = (len(flds) <= 5 and has_name and has_key
                    and bool(re.search(r"(用途|类型|分类|方式|类别|维度|性质)$", x["表中文名称"])))
        business_shape = business_shape or dim_dict
        if x["是否非业务表"] == "否" and not business_shape:
            bad_biz.append((x["表英文名称"], m, d, e, s))
    add("Bq3", "非业务判定须字段形态证据", "业务表均有 度量/状态流转/日期+主体 形态证据；违例 0",
        not bad_biz, f"业务表 {sum(1 for x in prof if x['是否非业务表']=='否')}；证据不足 {len(bad_biz)} {bad_biz[:2]}")

    # ---------- Bq4 场景句维度可回源 ----------
    bad_dim = []
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        names = x["表中文名称"] + " " + " ".join(c for _, c in fmeta[k] if c)
        toks = set()
        for seg in re.findall(r"[一-鿿]{2,}", x["一句话业务场景"]):
            for i in range(len(seg) - 1):
                toks.add(seg[i:i + 2])
        hit = [t for t in toks if t in names and t not in STOP]
        if len(hit) < 3:
            bad_dim.append((x["表英文名称"], len(hit)))
    add("Bq4", "场景句维度可回源（句内≥3 个二字词命中字段/表中文名）", "违例 0",
        not bad_dim, f"核查 {len(prof)}；违例 {len(bad_dim)} {bad_dim[:3]}")

    # ---------- K1 键索引守恒 ----------
    k_s1 = {(r["表英文名称"], r["数据库名"]) for r in kidx if r["面"] == "S1"}
    k_s2 = {(r["表英文名称"], r["数据库名"]) for r in kidx if r["面"] == "S2"}
    new_keys = {r["表英文名称"] + "@" + r["数据库名"] for r in kidx if r["键来源"] == "未登记新增"}
    reg = {(r["表英文名称"], r["数据库名"]) for r in kidx if r["键来源"].startswith("登记新增")}
    k1 = (k_s1 == set(bkeys) and k_s2 == set(bkeys)
          and not new_keys and not reg and len(kidx) == 18)
    add("K1", "键守恒：S1/S2 面键集 ⊆ 批清单键集 ∪ 已登记新增",
        "S1/S2 面各 9 键==批清单；登记新增 0；未登记新增 0",
        k1, f"S1 面 {len(k_s1)} / S2 面 {len(k_s2)} / 批清单 {len(bkeys)}；"
            f"登记新增 {len(reg)}；未登记新增 {len(new_keys)}；索引行 {len(kidx)}")

    # ---------- C1 同族归并一致 ----------
    add("C1", "同族归并一致（BI 根名+业务性）", "同名族根名分裂 0",
        not v16, f"与 V16 同源：同名族 {sum(1 for n, ks in fam.items() if len(ks) > 1)} 组；违例 {len(v16)}")

    # ---------- D1 对比分类完整 ----------
    cls = collections.Counter(r["分类"] for r in cmp_rows)
    compared = [r for r in cmp_rows if r["范围"] == "比对列"]
    d1 = (len(compared) == 9 * len(COMPARE_COLS) and cls.get("③FAIL", 0) == 0
          and cls.get("①known-diff", 0) == 0)
    add("D1", "期望面对比三级分类完整", "比对单元 72 全分类；FAIL=0；known-diff=0",
        d1, f"比对单元 {len(compared)}；分类 {dict(cls)}")

    # ---------- I2 E11 零旁损 ----------
    def git_clean(commit, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                              capture_output=True).returncode == 0
    c1 = git_clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
    c2 = git_clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
    import io as _io
    _old = subprocess.run(["git", "-C", ROOT, "show",
                           "fec24fd:20261107_E2E三轮测试/输入/R3_批清单.csv"],
                          capture_output=True, text=True)
    _orows = list(csv.reader(_io.StringIO(_old.stdout)))[1:]
    _nrows = list(csv.reader(open(BATCH, encoding="utf-8-sig")))[1:]
    _append_ok = (len(_orows) == 8 and len(_nrows) == 9 and _nrows[:8] == _orows)
    add("I2", "E11 只读零旁损＋批清单 append-only",
        "期望面/源零漂移；批清单前 8 行对 fec24fd 逐行一致，新增 1 行",
        c1 and c2 and _append_ok,
        f"画像@6ab0e78={c1}；源@4884c9b={c2}；前8行一致={_nrows[:8] == _orows}；批行 {len(_nrows)}")

    # ---------- 输出 ----------
    all_pass = all(c[3] == "PASS" for c in checks)
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)
    L = ["# R3-S1-2 自证件（断言输出·5 列制）", "",
         "- 站：S1-2（十列表画像＋BI 业务项·replay 对比）｜域：财务管理｜批次：R3",
         "- 规则版本：K16@49db911｜断言库版本：acf8399",
         "- 输入基线：R3_批清单 @fec24fd（8 表）｜源 @4884c9b｜期望面 @6ab0e78（E11 只读）",
         f"- 总判定：**{'PASS' if all_pass else 'FAIL'}**（{sum(1 for c in checks if c[3]=='PASS')}/{len(checks)}）",
         "", "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for c in checks:
        L.append("| " + " | ".join(str(x).replace("|", "／") for x in c) + " |")
    L.append("")
    L.append("双跑 md5（PYTHONHASHSEED=0）：" + md5_txt)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"总判定 {'PASS' if all_pass else 'FAIL'} ({sum(1 for c in checks if c[3]=='PASS')}/{len(checks)})")
    for c in checks:
        print(f"  {c[0]} {c[3]} | {c[1]} | {c[4]}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
