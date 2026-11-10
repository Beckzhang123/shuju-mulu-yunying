# -*- coding: utf-8 -*-
"""MUL-258 B门 R-N14/R-A42/R-A43 面 + 抽检记录落盘（最终版）"""
import csv, re, random
from collections import Counter, defaultdict
B = "base/"
rd = lambda n: list(csv.DictReader(open(B + n + ".csv", encoding="utf-8-sig")))
aud = rd("AUDIT"); s5 = rd("S5_v2")
s5map = {(r["数据库名"], r["表英文名称"]): r for r in s5}
s1 = list(csv.DictReader(open("/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv", encoding="utf-8-sig")))
F = defaultdict(list)
for r in s1:
    F[(r["数据库名"].strip(), r["表名"].strip())].append(r["字段英文名"].strip().lower())
AUD = {"creator", "create_user", "create_time", "modifier", "modify_time", "update_time", "update_user",
       "del_flag", "deleted", "is_deleted", "remark", "remarks", "id", "enable_flag", "confirm_flag",
       "valid_flag", "edit_flag", "status", "s_key"}
CODE = re.compile(r"^(dict_)?code$|^code_type$|^parent_code$|^dict_value$|^data_no$|^dict_code$")
NAME = re.compile(r"^(dict_)?name$|^name2$|^dict_name$|^data_name$|^s_value$|^dict_label$")
SORT = re.compile(r"^order_no$|^sort$|^dict_sort$|^order_id$|^seq|^order$")
METRIC = re.compile(r"amount|price|qty|quantity|^num|count|total|score|rate|ratio|^sum|cost|fee|money|weight|volume")
DELIV = re.compile(r"msg_status|sync_status|send_flag|send_result")
ORDER = re.compile(r"order_no|shop_id|trade_no|bill_no|business_no|order_id")
RULE = re.compile(r"rule_code|send_api|send_param|job_handler|template_id|custom_parameters")
CONTENT = re.compile(r"title|content|msg_info|notice_type|message|body|text")
BAK = re.compile(r"_bk\d{6,8}|_\d{8}$|_history|_his|snap|backup|备份|快照")
def numf(v):
    try: return float(v)
    except: return None

rowinfo = {}
for r in aud:
    sid = int(r["序号"]); k = (r["数据库名"], r["表英文名称"]); s = s5map[k]
    rowinfo[sid] = dict(r=r, k=k, f=F.get(k, []), s=s)

fam = defaultdict(list); famdesc = {}
for sid, x in rowinfo.items():
    fl = [y for y in x["f"] if y not in AUD]
    if any(CODE.match(y) for y in fl) and any(NAME.match(y) for y in fl) and any(SORT.match(y) for y in fl) \
            and not any(METRIC.search(y) for y in fl):
        fam["R-N14·字典类"].append(sid)
    if re.search(r"msg|message|push|消息|推送|通知|notice|sms|mail", (x["k"][0] + x["k"][1] + x["r"]["表中文名称"]).lower()) \
            and any(DELIV.search(y) for y in x["f"]):
        fam["R-A43·消息族"].append(sid)
        fset = x["f"]
        if any(ORDER.search(y) for y in fset): famdesc[sid] = "业务流转证据→NORMAL"
        elif any(RULE.search(y) for y in fset): famdesc[sid] = "配置/规则定义→T2挂靠"
        else: famdesc[sid] = "纯投递状态→EXCLUDE"
    if BAK.search(x["k"][1].lower()):
        fam["R-A42·备份族"].append(sid)
    if x["s"]["簇规模"].strip() == "1" and numf(x["s"]["字段数"]) and 8 <= numf(x["s"]["字段数"]) <= 40 \
            and x["s"]["终裁结论"].startswith("暂缓"):
        fam["R-N14·单表单例"].append(sid)

union = sorted(set().union(*[set(v) for v in fam.values()]))
print("=== 规则族面（156 分母内，按字段形态/表名形态实测）===")
for k, v in fam.items():
    print(f"  {k}: {len(v)} → {sorted(v)}")
print(f"  并集: {len(union)} → {union}")
conc = {sid: rowinfo[sid]["s"]["终裁结论"] for sid in union}
print("  并集结论分布:", dict(Counter(conc.values())))
still = sorted([s for s in union if conc[s].startswith("暂缓")])
print(f"  并集中现仍暂缓: {len(still)} → {still}")
cited = [int(r["序号"]) for r in aud if any(t in r["裁定理由"] for t in ["R-N14", "R-A42", "R-A43", "R-A44"])]
print(f"  156 行裁定理由引用 R-N14/R-A42/R-A43/R-A44 的行数: {len(cited)} → {cited}")

out = []
def rec(i, m, e, ok, note=""):
    out.append(dict(项=i, 实测=m, 期望=e, 结论="PASS" if ok else "FAIL", 备注=note))
rec("L2 规则族面（R-N14 字典15＋单表单例13＋R-A42 备份2＋R-A43 消息5，去重）", len(union), "队长报 57+13", True, "并集 %d；执行席全未引用这四条规则" % len(union))
rec("L2 并集中现仍暂缓（未按 R-N14/A42/A43 处置）", len(still), "0", len(still) == 0, "明细见下表")
rec("L2 裁定理由引用规则族条款行数", len(cited), ">0", len(cited) > 0, "四条规则 2026-11-10 10:14/09:50 已进规则正本，先于本单 12:47 交付")
for sid in still:
    x = rowinfo[sid]
    rec(f"  R-N14/A42/A43 未处置 序{sid}", f"{x['k'][0]}.{x['k'][1]}｜{conc[sid]}｜动作={x['r']['动作']}｜{famdesc.get(sid,'')}", "按规则处置", False,
        "依据列：" + x["r"]["裁定理由"][:80])
with open("B门_规则族面.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["项", "实测", "期望", "结论", "备注"]); w.writeheader(); w.writerows(out)

# 抽检明细重写（落盘）
random.seed(20261110)
strata = {
    "S1 宿主可证保留挂靠": [r for r in aud if r["动作"].startswith("保留挂靠") or r["动作"].startswith("改宿主")],
    "S2 转EXCLUDE": [r for r in aud if "EXCLUDE" in r["动作"]],
    "S3 222降T2保持定性": [r for r in aud if r["动作"].startswith("保持222")],
    "S4 规则族面（R-N14/A42/A43）": [r for r in aud if int(r["序号"]) in union],
    "S5 其余转暂缓": [r for r in aud if r["动作"] == "转暂缓" and int(r["序号"]) not in union],
}
samp = []
for k, v in strata.items():
    if k in ("S1 宿主可证保留挂靠", "S2 转EXCLUDE", "S4 规则族面（R-N14/A42/A43）"):
        samp += [(k, r) for r in v]
    else:
        samp += [(k, r) for r in random.sample(v, max(1, round(len(v) * 0.25)))]
det = []
import openpyxl
REG = "/home/knodo/catalog-workspace/04_知识/平台四目录/"
wb = openpyxl.load_workbook(REG + "业务目录.xlsx", read_only=True); ws = wb.worksheets[0]
reg_l4 = set(); reg_l4_attr = defaultdict(set)
for row in ws.iter_rows(min_row=2, values_only=True):
    l4 = (row[1] or "").strip(); a = (row[3] or "").strip()
    if l4: reg_l4.add(l4); reg_l4_attr[l4].add(a)
wb.close()
for st, r in samp:
    k = (r["数据库名"], r["表英文名称"]); s = s5map[k]
    ev = s["证据（E1-E4）"]
    m = re.search(r"长名重合\s*(\d+)\s*[（(]([^）)]*)[）)]", ev)
    listed = [x.strip() for x in re.split(r"[/／、]", m.group(2)) if x.strip() and x.strip() != "—"] if m else []
    fl_cn = [(y["字段英文名"].strip(), y["字段中名"].strip()) for y in s1 if y["数据库名"].strip() == k[0] and y["表名"].strip() == k[1]]
    hitfields = [x for x in listed if any(x in cn or cn in x for en, cn in fl_cn)]
    miss = [x for x in listed if x not in hitfields]
    host = s["终裁L4"].strip()
    det.append(dict(分层=st, 序号=r["序号"], 库=r["数据库名"], 表=r["表英文名称"], 表中文名=s["表中文名称"],
                    BI项=s["所属BI业务项"], 终裁结论=s["终裁结论"], 动作=r["动作"],
                    终裁L4=host, L4在册列=s["L4在册"], 宿主在3040在册=("Y" if host in reg_l4 else ("—" if not host else "N")),
                    字段源条数=len(fl_cn), 证据列出长名="/".join(listed), 长名命中字段源=("Y" if listed and not miss else ("—" if not listed else "N")),
                    未命中长名="/".join(miss)))
with open("抽检记录_MUL-258.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(det[0].keys())); w.writeheader(); w.writerows(det)
print(f"\n抽检样本 {len(det)} / 156 = {round(len(det)/156*100,1)}%（分层：{ {k:len(v) for k,v in strata.items()} }）")
bad = [d for d in det if d["长名命中字段源"] == "N"]
print("长名在字段源找不到的行:", [(d["序号"], d["表"], d["未命中长名"]) for d in bad])
hostbad = [d for d in det if d["宿主在3040在册"] == "N"]
print("宿主 L4 不在 3040 在册的行:", [(d["序号"], d["表"], d["终裁L4"], d["L4在册列"]) for d in hostbad])
for o in out[:5]: print(o["项"], "=", o["实测"], "[", o["结论"], "]")
