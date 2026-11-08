# -*- coding: utf-8 -*-
"""S5 断言可失败性实证（A15/MUL-34 沉淀）：逐条注入反例，确认断言非恒真式。
用法：python3 审计/S5_可失败性实证.py   （退出码 0 = 全部注入均被捕获）
"""
import importlib.util, copy, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "S5_概念模型与L4归并_生成脚本.py")
spec = importlib.util.spec_from_file_location("s5", GEN)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
B = m.build()
m.build = lambda: B          # G1 组另测；此处只测判定面
BASE_FAIL = {c[0] for c in m.run_checks(B) if c[1] == "FAIL"}
assert not BASE_FAIL, f"基线本身不绿，实证无意义：{BASE_FAIL}"


def pick(B, tbl):
    return next(r for r in B["_merge"] if r["物理表（表名@库）"].startswith(tbl + "@"))


def _swap_back(B):
    """把岗位表行换回公告表行——行数仍 14，检验成员集断言能否拦住。"""
    rows = B["_merge"]
    k = next(i for i, r in enumerate(rows) if r["物理表（表名@库）"].startswith("por_automate_position_info@"))
    rows[k] = dict(rows[k])
    rows[k]["物理表（表名@库）"] = "uc_announcement@db_uc_scm"
    rows[k]["目标L4（主题词+后缀）"] = "公告信息（骨架·待裁）"


MUT = [
    ("M1 明细虚标新增实体", lambda B: pick(B, "bl_wms_welfare_shoe_in_dtl").update({"是否新增实体": "是"}), {"C9", "C9c", "C10"}),
    ("M2 真 N:1（两 L3 挂同一 L4）", lambda B: pick(B, "org_organ_region").update({"目标L4（主题词+后缀）": "工作地"}), {"C2"}),
    ("M3 关系类型写归属", lambda B: B["_model"][0].update({"关系类型": "归属"}), {"C3"}),
    ("M4 扩展不标可空", lambda B: [r.update({"可空性": "按在册约束"}) for r in B["_attr"] if r["归属判定"] == "扩展"], {"C7"}),
    ("M5 ADJ 点名扩展缺项", lambda B: pick(B, "por_edcp_brand_main").update({"扩展属性清单（Nullable）": "白名单上限份数"}), {"C8"}),
    ("M6 待裁擅自补结论", lambda B: pick(B, "org_organ_region").update({"L4决策（新建/沿用+扩展/随主表/待裁）": "新建", "是否新增实体": "是"}), {"C6", "C6c", "C6d"}),
    ("M7 沿用目标不在册", lambda B: pick(B, "uc_application").update({"目标L4（主题词+后缀）": "应用程序"}), {"C5"}),
    ("M8 少一行", lambda B: B["_merge"].pop(5), {"B1", "B2", "B3"}),
    ("M9 少一字段归属", lambda B: B["_attr"].pop(3), {"D1", "D2"}),
    ("M10 字段数篡改", lambda B: pick(B, "itg_dutylevel").update({"字段数": "99"}), {"D6b"}),
    ("M11 键索引少一行", lambda B: B["_keys"].pop(), {"B5"}),
    ("M12 空单元格", lambda B: pick(B, "bl_wms_welfare_shoe_in").update({"依据摘要": ""}), {"B7"}),
    ("M13 序号断号", lambda B: B["_merge"][2].update({"序号": 99}), {"B2"}),
    ("M14 判定越界取值", lambda B: B["_attr"][0].update({"归属判定": "猜的"}), {"D5"}),
    ("M15 关系基数留空", lambda B: B["_model"][0].update({"基数建议（终审交人工）": ""}), {"F1"}),
    ("M16 概念模型截半", lambda B: B.__setitem__("_model", B["_model"][:5]), {"C4", "F3"}),
    # ---- 本单（13→14 delta）新增 ----
    ("M17 保留行改一格（delta 契约）", lambda B: pick(B, "itg_dutylevel").update({"依据摘要": "改过了"}), {"I3"}),
    ("M18 第 14 行擅自指定 L3", lambda B: pick(B, "itg_empwcode").update({"归属L3（上游S3/S4）": "IT资源管理"}), {"I3"}),
    ("M19 第 14 行决策被降格为待裁", lambda B: pick(B, "itg_empwcode").update(
        {"L4决策（新建/沿用+扩展/随主表/待裁）": "待裁", "是否新增实体": "未定"}), {"C6", "I4c"}),
    ("M20 第 14 行判据A 伪造 Y", lambda B: pick(B, "itg_empwcode").update({"归并三判据A（同一L3）": "Y"}), {"C6g"}),
    ("M21 电脑号信息混进 L3 路径", lambda B: pick(B, "itg_empwcode").update(
        {"结论对象归属（L1/L2/L2-1）": "信息科技/电脑号信息"}), {"I5b.电脑号信息"}),
    ("M22 第 14 行待裁标记被抹", lambda B: pick(B, "itg_empwcode").update({"待裁标记": "—"}), {"C6c", "C6d"}),
    # ---- S5 第五次增量（等计数换成员：公告出、岗位进） ----
    ("M23 岗位表 L4 改名", lambda B: pick(B, "por_automate_position_info").update(
        {"目标L4（主题词+后缀）": "别的名字"}), {"C9", "I4"}),
    ("M24 岗位表 L3 被改回『待裁』", lambda B: pick(B, "por_automate_position_info").update(
        {"归属L3（上游S3/S4）": "待裁"}), {"I4e"}),
    ("M25 岗位表被误标待裁", lambda B: pick(B, "por_automate_position_info").update(
        {"待裁标记": "待裁·不阻断｜x"}), {"C6c", "C6d", "I4f"}),
    ("M26 保留行被改写", lambda B: pick(B, "uc_application").update({"依据摘要": "改过"}), {"I3"}),
    ("M27 **等计数换成员**（岗位换回公告，行数仍14）", _swap_back, {"I2a", "I2b", "C9", "D6"}),
]

ok = True
for name, fn, expect in MUT:
    Bm = copy.deepcopy(B)
    fn(Bm)
    got = {c[0] for c in m.run_checks(Bm) if c[1] == "FAIL"} - BASE_FAIL
    hit = bool(got & expect)
    ok &= hit
    print(f"{'PASS' if hit else 'FAIL'}  {name:34s} 期望{ sorted(expect) } 实测{ sorted(got) }")
print(f"\n合计 {len(MUT)} 项注入，{sum(1 for _ in MUT)} 项应全部被捕获 -> {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
