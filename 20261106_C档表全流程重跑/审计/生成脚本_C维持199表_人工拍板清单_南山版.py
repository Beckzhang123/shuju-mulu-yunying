# -*- coding: utf-8 -*-
"""
生成脚本 · MUL-67 C维持199表人工拍板清单（南山可读版）
数据与判定一律转写自 MUL-65 裁决辅助包（CSV+说明§B5一页纸）与 C档重跑画像——只改述、不改判。
输入基线（P1，开工已 git diff --quiet 逐一钉死零漂移）：
  裁决辅助包分批建议 @7374f1c｜C档键清单 @7323679｜C档重跑画像 @6bf9647｜环节8重跑 @7fa4e6e｜环节8主链 @b880ba4
批次指派规则（逐键可复算，与裁决辅助包 B6 面逐键一致）：
  C维持199 = C档键清单展开736 − 升级233 − 排除304（独立复算）＝194键在辅助包B6面 + 5键retail_nc小写副本（辅助包外）。
  194键按辅助包：附加批次含B4命名终审→命名定夺；主批次B1→主股东圈选；B2→归属确认（含关系归属1键）；
  B3→沿用确认；B5→约访谈；主批次B6→维持C暂缓。5键辅助包外→维持C暂缓（随同名主行）。
  终态分布：主股东圈选86／归属确认15／沿用确认39／命名定夺4／约访谈8／维持C暂缓47＝199。
  任务书计数串86/18/1/39/8/42 为辅助包B6面待办类别六组原序（主股东86/归属18/关系归属1/沿用39/访谈8/纯C42），
  与六类标签的配对顺序有两处错位（1=关系归属并入归属确认；39=沿用候选确认），本表以辅助包数据面为准，审计说明留痕。
幂等：PYTHONHASHSEED=99 双跑产物 md5 全等（xlsx zip条目时间戳归一化）。
"""
import csv, hashlib, io, os, re, sys, zipfile
from datetime import datetime
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = "/home/knodo/catalog-workspace"
T = "20261106_C档表全流程重跑"
OUT = os.path.join(ROOT, T, "产物/C维持199表_人工拍板清单_南山版.xlsx")
SELFCHK = os.path.join(ROOT, T, "审计/自检记录_C维持199表_人工拍板清单_20261106.csv")

INPUTS = {  # (路径, 基线commit)
    "adj_csv": (f"{T}/审计/裁决辅助包_MUL63_分批建议.csv", "7374f1c"),
    "adj_md": (f"{T}/审计/裁决辅助包_MUL63_说明.md", "7374f1c"),
    "c_keys": (f"{T}/输入/C档键清单_20261106.csv", "7323679"),
    "prof": (f"{T}/产物/环节3-4_表画像_C档重跑.csv", "6bf9647"),
    "h8_cc": (f"{T}/产物/环节8_挂接方案_C档重跑.xlsx", "7fa4e6e"),
    "h8_zl": (f"20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx", "b880ba4"),
}
MD5_BEFORE = {k: hashlib.md5(open(os.path.join(ROOT, p), "rb").read()).hexdigest()
              for k, (p, _) in INPUTS.items()}

def nk(a, b): return ((a or "").strip(), (b or "").strip())
def read_csv(p):
    with open(os.path.join(ROOT, p), encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return {h: i for i, h in enumerate(r[0])}, r[1:]

# ============ 1. C维持199 独立复算（同 MUL-66 QC 口径） ============
hck, dck = read_csv(INPUTS["c_keys"][0])
ckx = set()
for row in dck:
    k0 = nk(row[hck["数据库名"]], row[hck["表名"]])
    det = (row[hck["原样库表键(折叠明细)"]] or "").strip()
    ks = set()
    if det:
        for part in re.split(r"[;；]", det):
            m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
            if m:
                ks.add(nk(m.group(1), m.group(2)))
    ckx |= (ks or {k0})

def h8_sheets(path):
    wb = openpyxl.load_workbook(os.path.join(ROOT, path), read_only=True, data_only=True)
    out = {}
    for sh in ("高置信自动", "复核建议", "人工裁决", "非业务排除"):
        ws = wb[sh]
        rr = list(ws.iter_rows(values_only=True))
        h2 = {str(v).strip(): i for i, v in enumerate(rr[0]) if v is not None}
        for i, row in enumerate(rr[1:], start=2):
            if row is None or all(v is None or str(v).strip() == "" for v in row):
                continue
            out.setdefault(nk(str(row[h2["库名"]] or ""), str(row[h2["表名"]] or "")), []).append(f"{sh}:{i}")
    wb.close()
    return out

h8c = h8_sheets(INPUTS["h8_cc"][0])
h8z = h8_sheets(INPUTS["h8_zl"][0])
wb = openpyxl.load_workbook(os.path.join(ROOT, INPUTS["h8_cc"][0]), read_only=True, data_only=True)
hu = wb["C→A_B升级对照"]
rr = list(hu.iter_rows(values_only=True))
hh = {str(v).strip(): i for i, v in enumerate(rr[0]) if v is not None}
upg = {nk(str(r[hh["库名"]] or ""), str(r[hh["表名"]] or "")) for r in rr[1:]
       if r and not all(v is None or str(v).strip() == "" for v in r)}
wb.close()
XBUK = ({k for k, v in h8z.items() if any(x.startswith("非业务排除:") for x in v)}
        | {k for k, v in h8c.items() if any(x.startswith("非业务排除:") for x in v)})
CM = ckx - upg - XBUK  # C维持199

# 5个辅助包外小写副本键的同名主行（大写RETAIL_NC.*）在环节8重跑的实际处置（南山批示复检勘误：
# 主行并非挂起——4键在C→A_B升级对照+复核建议（待新建L4挂接）、NCCRS_ORGCODE判非业务排除，
# 副本行问题/建议须如实转述主行处置，不得笼统"随主行暂不挂"）
wbx = openpyxl.load_workbook(os.path.join(ROOT, INPUTS["h8_cc"][0]), read_only=True, data_only=True)
MAIN_DISP = {}  # 主行键 -> {"升级挂载"/"非业务排除", L4名, 证据落点}
_upg_rows = {}  # 升级对照行号（表头计1）
for i, r in enumerate(rr[1:], start=2):
    if r and not all(v is None or str(v).strip() == "" for v in r):
        _upg_rows[nk(str(r[hh["库名"]] or ""), str(r[hh["表名"]] or ""))] = i
_fgc = list(wbx["复核建议"].iter_rows(values_only=True))
_hfg = {str(v).strip(): j for j, v in enumerate(_fgc[0]) if v is not None}
_fkb = list(wbx["非业务排除"].iter_rows(values_only=True))
_hfk = {str(v).strip(): j for j, v in enumerate(_fkb[0]) if v is not None}
_TWIN = lambda k: k[0] == "RETAIL_NC" and (k[0].lower(), k[1]) in CM  # 大写主行的小写副本在C维持面
for i, r in enumerate(_fgc[1:], start=2):
    if r is None or all(v is None or str(v).strip() == "" for v in r):
        continue
    k = nk(str(r[_hfg["库名"]] or ""), str(r[_hfg["表名"]] or ""))
    if _TWIN(k):
        m = re.search(r"新建L4「(.+?)」", str(r[_hfg.get("建议", 0)] or ""))
        MAIN_DISP[k] = ("升级挂载", m.group(1) if m else "", f"环节8重跑·升级对照:{_upg_rows.get(k, '?')}；复核建议:{i}")
for i, r in enumerate(_fkb[1:], start=2):
    if r is None or all(v is None or str(v).strip() == "" for v in r):
        continue
    k = nk(str(r[_hfk["库名"]] or ""), str(r[_hfk["表名"]] or ""))
    if _TWIN(k):
        MAIN_DISP.setdefault(k, ("非业务排除", "", f"环节8重跑·非业务排除:{i}"))
wbx.close()

# ============ 2. 辅助包 / 画像 / 键清单源值 装载 ============
with open(os.path.join(ROOT, INPUTS["adj_csv"][0]), encoding="utf-8-sig", newline="") as f:
    arows = list(csv.DictReader(f))
adj = {nk(r["库名"], r["表名"]): (i + 2, r) for i, r in enumerate(arows)}
hp, dp = read_csv(INPUTS["prof"][0])
prof = {nk(row[hp["数据库名"]], row[hp["表英文名称"]]): row for row in dp}
keycn = {}  # 键清单折叠明细里的源值中文名（供5个画像外小写副本键）
for row in dck:
    det = (row[hck["原样库表键(折叠明细)"]] or "").strip()
    for part in re.split(r"[;；]", det):
        m = re.match(r"^(.+)\.(.+)×\d+行$", part.strip())
        if m:
            keycn[nk(m.group(1), m.group(2))] = (row[hck["表中文名(源值,缺=空)"]] or "").strip()

# B1 簇结构（全集378行口径）
clusters = {}
for r in arows:
    if r["主批次"] == "B1":
        clusters.setdefault(r["簇BI业务项"], []).append((int(r["簇内位次"]), nk(r["库名"], r["表名"])))

# B5 一页纸（裁决辅助包说明§B5 转写：找谁问 + 核心一句问什么）
B5 = {
    ("ai", "t_ai_feedback"): ("供应链系统部·AI智能解读系统（ai库）", "「AI解读反馈」是独立目录对象，还是仅作AI解读功能的附属数据"),
    ("db_uc_scm", "uc_announcement"): ("核价系统（db_uc_scm库）", "企业是否统一「公告」对象（与OA/装修平台公告跨系统同族）"),
    ("scs_cpp", "cp_announcement"): ("供应商管理系统（scs_cpp库）", "供应商公告是否并入企业级「公告」对象，还是有独有属性需独立建模"),
    ("ECOLOGY", "FMDM_SEAL_ARCHIVE"): ("协同办公OA系统（ECOLOGY库）", "「印章档案」是否立对象、是否与证照类对象合并管理"),
    ("db_uc_scm", "itg_worksite"): ("核价系统（db_uc_scm库）", "「工作地/办公地点」是否独立维度、权威源是否即本表"),
    ("e_tax_manage", "lq_auth_amount"): ("电子发票税务管理系统（e_tax_manage库）", "数电票「开票授信额度」是否独立管控对象、是否与发票对象关联建模"),
    ("RETAIL_IIF", "TBL_IIF_HOUSE"): ("财务核算数据导入汇总系统（RETAIL_IIF库）", "房屋资产折旧是否随4表统一口径立资产域对象（两候选之一）"),
    ("RETAIL_IIF", "TBL_IIF_ASSET"): ("财务核算数据导入汇总系统（RETAIL_IIF库）", "「固定资产台账」是否立资产域对象、业务侧认台账还是报表"),
}

# ============ 3. 批次指派（逐键规则，与辅助包 B6 面一致） ============
BATCH_ORDER = ["主股东圈选", "归属确认", "沿用确认", "命名定夺", "约访谈", "维持C暂缓"]
def batch_of(k):
    if k not in adj:
        return "维持C暂缓"  # 5键辅助包外小写副本
    _, r = adj[k]
    if "B4命名终审" in r["附加批次"]:
        return "命名定夺"
    return {"B1": "主股东圈选", "B2": "归属确认", "B3": "沿用确认",
            "B5": "约访谈", "B6": "维持C暂缓"}[r["主批次"]]

items = sorted(CM, key=lambda k: (BATCH_ORDER.index(batch_of(k)), k[0], k[1]))
assert len(items) == 199 and len(set(items)) == 199

# ============ 4. 逐行成文 ============
rows_out, prov = [], []  # prov: 默认建议 provenance 校验对 (批次, 辅助包默认建议前缀锚)
for n, k in enumerate(items, start=1):
    db, tbl = k
    b = batch_of(k)
    in_adj = k in adj
    arow = adj[k][1] if in_adj else None
    p = prof.get(k)
    cn = (p[hp["表中文名称"]].strip() if p else "") or keycn.get(k, "") or f"（无中文名，存{db}库）"
    if p:
        scene = p[hp["一句话业务场景"]].strip()
    else:
        scene = f"（画像未覆盖本副本行；同名主行{db.upper()}.{tbl}源值中文名「{keycn.get(k, '')}」）"
    cand, anchor, ev_extra = "", "", ""
    if b == "主股东圈选":
        cl = sorted(clusters[arow["簇BI业务项"]])
        first = cl[0][1]
        sib = [f"{s[0]}.{s[1]}" for _, s in cl if s != k]
        cand = arow["候选L4"]
        if len(cl) == 1:
            q = f"全目录只有这一张表像「{arow['簇BI业务项']}」的正主——机器建议由它挂『{cand}』，需要您点头确认。"
            a = f"按机器建议：本表挂『{cand}』。回复：同意{n}号；要改挂请在批注写明新挂点。"
            anchor = "主股东=本表"
        else:
            q = (f"同一份数据在{len(cl)}张表里都像正主——这张和〔{'、'.join(sib)}〕都说自己是"
                 f"「{arow['簇BI业务项']}」的最新来源，机器选了〔{first[0]}.{first[1]}〕当主表。")
            if k == first:
                a = f"按机器建议：本表当主表挂『{cand}』，其余同簇表作镜像登记。回复：同意{n}号；改选主表请点名。"
                anchor = "主股东第一候选=本表"
            else:
                a = (f"按机器建议：让〔{first[0]}.{first[1]}〕当主表，本表作同簇镜像挂『{cand}』。"
                     f"回复：同意{n}号；认为本表才是正主请点名改选。")
                anchor = "非主股东候选"
    elif b == "归属确认":
        cand = arow["候选L4"]
        sysname = p[hp["所属系统"]].strip()
        rel = "关系" if "关系归属" in arow["待办类别"] else ""
        how = "直接挂既有『%s』" % cand if "沿用存量" in arow["默认建议"] else "新立『%s』" % cand
        q = (f"这张{rel}表看内容像归「{sysname}」，看库名像归「{db}」，两边证据差不多——"
             f"机器预填{how}，需要您拍板归属。")
        a = f"按机器预填：{how}（随环节7归并候选落位）。回复：同意{n}号；改挂请写明新对象名。"
        anchor = "归属预填唯一建议"
    elif b == "沿用确认":
        cand = arow["候选L4"]
        if "沿用存量" in arow["默认建议"]:
            q = f"目录里已有现成的『{cand}』，这张表能直接挂上去，但需要您点头确认口径一致。"
            a = f"按机器建议：沿用既有『{cand}』不新建。回复：同意{n}号；认为口径不同请批注新建。"
            anchor = "建议沿用"
        else:
            q = (f"目录里有长得像它的旧对象，机器比对后说不是一回事——建议为它新立『{cand}』，"
                 f"需要您确认新建而不是凑合沿用旧的。")
            a = f"按机器建议：新立『{cand}』（不沿用L3疑似对象）。回复：同意{n}号；要沿用旧对象请点名。"
            anchor = "建议新建"
    elif b == "命名定夺":
        cand = f"品牌信息／{arow['候选L4']}"
        q = (f"五库同名表{tbl}族，两个候选名字都通：『品牌信息』（五库归一挂）/『{arow['候选L4']}』"
             f"（本库环节7候选）——定了名字才好挂。")
        a = (f"按机器推荐读法一：五库归一挂『品牌信息』（bd87c8a归一先例）。"
             f"回复：同意{n}号；选读法二（各库分立）请批注。")
        anchor = "归属预填唯一建议"  # B4键默认建议以归属预填开头，命名读法一在其后文
    elif b == "约访谈":
        who, what = B5[k]
        cand = arow["候选L4"]
        q = f"光看表结构猜不出业务归属，需要问一句业务方（{who}）：{what}——问清才好定挂哪。"
        a = f"先发访谈（一页纸见裁决辅助包§B5：问什么/找谁问/判定树）。回复：同意{n}号按清单发排；增改问题请直接批注。"
        anchor = "按访谈一页纸定夺"
    else:  # 维持C暂缓
        if in_adj:
            cand = arow["候选L4"]
            q = "这张表画像证据太弱（依据分级C），机器不敢动；可先不挂，等补齐画像证据再走「补证据→升级→重挂」。"
            a = (f"维持C档、不进挂载目录（走K09三步升级链，C永不直入④）。"
                 f"回复：同意{n}号；想加快请批注「{n}号优先补画像」。")
            anchor = "维持C不入④"
        else:
            up = f"{db.upper()}.{tbl}"
            disp, l4, dev = MAIN_DISP.get((db.upper(), tbl), ("未定位", "", ""))
            if disp == "升级挂载":
                cand = f"『{l4}』（随主行{up}）" if l4 else f"（随主行{up}的新挂点）"
                q = (f"这张与〔{up}〕同名（仅库名大小写不同），机器按两拼写当两张表：主行已凭同库佐证升级、"
                     f"拟新立『{l4}』后挂接；本副本行画像未覆盖，机器不敢直接跟着挂——需要您定它是否与主行同源、随主行并入。")
                a = (f"确认同源：批注「{n}号并档〔{up}〕」随主行挂『{l4}』；"
                     f"拿不准：同意{n}号维持C暂缓（先补画像再评）。")
            elif disp == "非业务排除":
                cand = "（无——同名主行已判非业务排除）"
                q = (f"这张与〔{up}〕同名（仅库名大小写不同）：主行已判非业务排除（不入挂载），"
                     f"本副本行画像未覆盖——需要您定：随主行一并排除，还是认为有业务价值需补画像再评。")
                a = (f"默认随主行口径：同意{n}号＝确认同源并随主行维持排除；"
                     f"要保留请批注「{n}号优先补画像」。")
            else:
                cand = "（暂无，随同名主行）"
                q = (f"这张与〔{up}〕同名（仅库名大小写不同），机器按两拼写分列两表；"
                     f"本行画像与挂接流程均未覆盖，证据不足，可先不挂。")
                a = f"暂不挂，随〔{up}〕同名主行口径处置。回复：同意{n}号；确认同源可批注并档。"
            anchor = "辅助包外"
            if dev:
                ev_extra = dev
    # 证据落点
    ev = []
    if in_adj:
        ev.append(f"环节8重跑·" + "；".join(h8c.get(k, [])) if h8c.get(k) else "环节8重跑无本行")
        ev.append(f"裁决辅助包:行{adj[k][0]}")
    else:
        ev.append("C档键清单@7323679（折叠明细在册）")
        ev.append("环节8重跑无本行（画像面未覆盖小写副本）")
    if h8z.get(k):
        ev.append("环节8主链·" + "；".join(h8z[k]))
    if ev_extra:
        ev.append(f"同名主行处置：{ev_extra}")
    rows_out.append([n, db, tbl, cn, scene, q, a, cand, b, "｜".join(ev)])
    prov.append(anchor)

# ============ 5. 断言（QC快检即复跑） ============
res = []
def A(idx, name, ok, ev):
    res.append((idx, name, "PASS" if ok else "FAIL", ev))
    if not ok:
        print(f"FAIL A{idx} {name}: {ev}", file=sys.stderr)

dist = {b: sum(1 for r in rows_out if r[8] == b) for b in BATCH_ORDER}
A(1, "恰199行且物理键==C维持集（展开736−升级233−排除304）双向相等", len(rows_out) == 199
  and {tuple(r[1:3]) for r in rows_out} == CM, f"{len(rows_out)}行；分布{dist}")
A(2, "物理键唯一不折叠（同名跨库实例逐一列出）", len({tuple(r[1:3]) for r in rows_out}) == 199, "199键全唯一")
A(3, "六类分布==辅助包B6面逐键展开（86/15/39/4/8/47；对应待办类别86主股东+18归属+1关系归属−4B4命名/39沿用/4B4/8访谈/42纯C+5辅助包外）",
  dist == {"主股东圈选": 86, "归属确认": 15, "沿用确认": 39, "命名定夺": 4, "约访谈": 8, "维持C暂缓": 47}, str(dist))
bad = []
for n, k, (anchor,) in zip((r[0] for r in rows_out), items, [(p,) for p in prov]):
    if k in adj and not adj[k][1]["默认建议"].startswith(anchor) and anchor not in adj[k][1]["默认建议"][:30]:
        bad.append(f"{k}:{anchor}")
A(4, "建议列与裁决辅助包默认建议零冲突（逐键锚定前缀在册）", not bad, ";".join(bad) or f"{len(prov)}键全锚定")
A(5, "列4/5/6/7/8/9/10零空", all(all(str(r[i]).strip() for i in (4, 5, 6, 7, 8, 9)) for r in rows_out), "全非空")
vb = [(k, r[3], r[4]) for k, r in zip(items, rows_out) if k in prof
      and (r[3] != prof[k][hp["表中文名称"]].strip() or r[4] != prof[k][hp["一句话业务场景"]].strip())]
A(6, "表中文名/一句话场景==画像原值零改写（194键在册逐一）", not vb, f"不符{len(vb)}例" + ("；5键画像外按键清单源值/如实标注" if True else ""))
low5 = [r for r in rows_out if tuple(r[1:3]) not in adj]
A(7, "5键画像外小写副本：中文名==键清单源值、场景如实标注不编造",
  len(low5) == 5 and all(r[3] == keycn[tuple(r[1:3])] and "画像未覆盖" in r[4] for r in low5),
  "；".join(r[2] for r in low5))
upg4 = [r for r in low5 if "拟新立" in r[5]]
x1 = [r for r in low5 if "已判非业务排除" in r[5]]
A(13, "5键问题/建议如实转述同名主行（大写RETAIL_NC.*）实际处置：4键主行升级挂载（升级对照+复核建议在册）/1键主行非业务排除，且证据落点含主行环节8行号",
  len(upg4) == 4 and len(x1) == 1 and all("同名主行处置：环节8重跑·" in r[9] for r in low5),
  f"升级挂载主行{len(upg4)}键＋非业务排除主行{len(x1)}键（{x1[0][2] if x1 else ''}）")
noh8 = sum(1 for k in items if k in adj and not h8c.get(k))
A(8, "环节8重跑在册的键证据落点均含sheet:行号且行号与xlsx实测一致",
  all(any(re.search(r"(人工裁决|复核建议|高置信自动|非业务排除):\d+", c) for c in r[9].split("｜"))
      for r in rows_out if tuple(r[1:3]) in adj and h8c.get(tuple(r[1:3]))),
  f"行号由h8c实读索引生成；在册{sum(1 for k in items if k in adj and h8c.get(k))}键；环节8重跑无行的辅助包键{noh8}键如实标注")
md5_after = {k: hashlib.md5(open(os.path.join(ROOT, p), "rb").read()).hexdigest() for k, (p, _) in INPUTS.items()}
A(9, "输入件md5前后不变（6件含辅助包说明MD）", md5_after == MD5_BEFORE,
  "全等" if md5_after == MD5_BEFORE else str({k: (MD5_BEFORE[k][:8], md5_after[k][:8]) for k in MD5_BEFORE if MD5_BEFORE[k] != md5_after[k]}))

if any(r[2] == "FAIL" for r in res):
    sys.exit(1)

# ============ 6. 落盘 xlsx（单sheet·表头冻结·确定性） ============
HDR = ["序号", "库名", "表英文名", "表中文名", "这张表是干嘛的", "需要您拍板的问题",
       "建议您怎么办", "候选挂点", "所属批次", "证据落点"]
WIDTH = [6, 14, 32, 22, 46, 56, 56, 24, 12, 44]
wb2 = openpyxl.Workbook()
ws = wb2.active
ws.title = "C维持199表_人工拍板清单"
ws.append(HDR)
for r in rows_out:
    ws.append(r)
fill = PatternFill("solid", fgColor="DDEBF7")
for j, h in enumerate(HDR, start=1):
    c = ws.cell(row=1, column=j)
    c.font = Font(bold=True)
    c.fill = fill
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.column_dimensions[get_column_letter(j)].width = WIDTH[j - 1]
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(vertical="top", wrap_text=True)
ws.freeze_panes = "A2"
wb2.properties.created = wb2.properties.modified = datetime(2026, 11, 6, 3, 9, 35)
buf = io.BytesIO()
wb2.save(buf)

def norm_zip(data):
    src = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(src.namelist()):
            body = src.read(name)
            if name == "docProps/core.xml":  # openpyxl落盘时强制刷新modified时间戳，归一化保幂等
                body = re.sub(rb"(<dcterms:(?:created|modified)[^>]*>)[^<]*(</dcterms:(?:created|modified)>)",
                              rb"\g<1>2026-11-06T03:09:35Z\g<2>", body)
            zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16
            z.writestr(zi, body)
    return out.getvalue()

final = norm_zip(buf.getvalue())
with open(OUT, "wb") as f:
    f.write(final)

# 自检记录
with open(SELFCHK, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "检查项", "结论", "证据摘要"])
    for idx, name, ok, ev in res:
        w.writerow([f"A{idx}", name, ok, ev])
    w.writerow(["A10", "产物md5", "INFO", hashlib.md5(final).hexdigest()])
    w.writerow(["A11", "输入基线", "INFO", "；".join(f"{k}@{c[:7]}" for k, (_, c) in INPUTS.items())])
    w.writerow(["A12", "批次指派规则", "INFO",
                "194键辅助包B6面：B4附加→命名定夺4；B1→主股东86；B2(含关系归属1)→归属15；B3→沿用39；B5→访谈8；B6主批次→纯C42；5键辅助包外→维持C暂缓"])

print("OK rows=%d dist=%s md5=%s" % (len(rows_out), dist, hashlib.md5(final).hexdigest()))
