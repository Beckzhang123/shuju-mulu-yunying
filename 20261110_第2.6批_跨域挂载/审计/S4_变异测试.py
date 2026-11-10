#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 变异测试：逐项注入缺陷，确认对应断言转红（R-U9 非恒真 / R-U12 逐锁变异）。
每例跑完自动复原，最终回归基线全绿。
"""
import csv, os, shutil, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import S4_自证 as V


def mutate(path, fn):
    bak = path + ".mutbak"
    shutil.copy2(path, bak)
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    fn(rows)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    return bak


def run():
    V.RES.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        V.main()
    return {r["断言编号"]: r["结论"] for r in V.RES}


CASES = [
    ("M1 SP3状态越界", V.P_MAIN, lambda rs: rs[0].update({"SP3状态": "转S5待定"}), ["A3", "A4"]),
    ("M2 主表删一行", V.P_MAIN, lambda rs: rs.pop(), ["A1", "A2"]),
    ("M3 篡改继承面 L3 值", V.P_INH,
     lambda rs: [r.update({"本批S4_L3判定": "被篡改"}) for r in rs
                 if r["一致性"] == "同向·沿袭" and r["前批L3"] not in ("—", "")][:1], ["A9"]),
    ("M4 主表注入禁词", V.P_MAIN, lambda rs: rs[0].update({"判定依据": "转S5待定"}), ["A5"]),
    ("M5 T5 四原则改恒真串", V.P_T5, lambda rs: rs[0].update({"四原则Y/N": "恒真串"}), ["A23"]),
    ("M6 T5 候选名词中截断", V.P_T5, lambda rs: rs[0].update({"候选L3名称": "鞋类商品扩展属"}), ["A22"]),
    ("M7 T5 目录证明弱化", V.P_T5, lambda rs: rs[0].update({"目录不覆盖证明": "无同名节点"}), ["A24"]),
    ("M8 S5 清单漏一行", V.P_S5, lambda rs: rs.pop(), ["A6"]),
    ("M9 继承面本批新拟", V.P_MAIN,
     lambda rs: [r.update({"L3判定": "本批自拟新对象", "L3判定通道": "本批新拟"})
                 for r in rs if r["表英文名称"] == "tbl_api_group"], ["A10"]),
    ("M10 SP2 人工上呈注入", V.P_T5, lambda rs: [r.update({"人工上呈": "1"}) for r in rs[:3]], ["A12"]),
]


def main():
    base = run()
    nfail = sum(1 for v in base.values() if v != "PASS")
    print(f"基线：{len(base)} 条断言，FAIL {nfail}")
    if nfail:
        print("  基线非全绿，变异测试无意义：", {k: v for k, v in base.items() if v != "PASS"})
        return 1
    bad = 0
    for name, path, fn, expect in CASES:
        bak = mutate(path, fn)
        res = run()
        hit = [k for k in expect if res.get(k) == "FAIL"]
        ok = len(hit) == len(expect)
        bad += 0 if ok else 1
        print(f"  {'✓' if ok else '✗'} {name:<22} 期望红 {expect}  实测红 {hit}")
        shutil.move(bak, path)
    res = run()
    reg = sum(1 for v in res.values() if v != "PASS")
    print(f"\n复原后：FAIL {reg}（应为 0）")
    print(f"变异矩阵：{len(CASES)} 例，转红 {len(CASES)-bad}／{len(CASES)}，"
          f"{'全部通过' if bad == 0 and reg == 0 else '存在未转红或未复原'}")
    return 0 if (bad == 0 and reg == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
