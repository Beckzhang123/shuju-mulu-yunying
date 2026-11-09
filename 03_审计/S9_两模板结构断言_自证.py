#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S9 两模板结构断言 · 自证（可失败性实证）

职责：证明 `S9_两模板结构断言.py` 的**每条断言都能红**——不是"跑通就算对"，
      而是逐条注入一个针对性反例、断言它确实翻成 FAIL，且**只翻它自己**
      （旁边断言不该跟着翻；跟着翻说明断言之间串了，覆盖边界是模糊的）。

方法：
  1. 由原件现场生成一份**干净基线**（两模板＋上游两份 csv），跑到全 PASS；
  2. 逐条注入单点反例 → 重跑 → 断言该编号转 FAIL；
  3. 每条记录：注入手法／期望编号／实测编号／是否只翻本条。

退出码：0 = 全部注入均按预期转红且互不串扰；1 = 有断言打不红或串了；
       2 = 无法执行（缺原件等）。

干净基线**不接受手写**：每次都由本脚本从 `04_知识/官方模板原件/` 现生成，
落系统临时目录、跑完即删——留证表里的每个数都能被第二个人重跑出来。
"""
from __future__ import annotations

import argparse
import csv
import io
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ASSERT_SCRIPT = HERE / "S9_两模板结构断言.py"
ROOT = HERE.parent
TPL_DIR = ROOT / "04_知识" / "官方模板原件"

TAG = "T"  # 夹具标识


# ---------------------------------------------------------------- 干净基线

def _fill(ws, rows):
    """从第 2 行起逐行写入，并把其余空白行清掉。

    原件预置了 20 行空白（L4L5 还预填了序号 1..20），直接 `append` 会落到
    第 22 行之后——夹具的行号就与注入动作对不上。这里按固定起点写、其余清空，
    保证「第 N 个数据行」在夹具里可预期。
    """
    maxr = ws.max_row
    for i, vals in enumerate(rows):
        for c, v in enumerate(vals, start=1):
            ws.cell(row=2 + i, column=c).value = v
    for r in range(2 + len(rows), maxr + 1):
        for c in range(1, ws.max_column + 1):
            ws.cell(row=r, column=c).value = None


def build_clean(workdir: Path):
    """从原件现生成一份结构上完全合规的两件套＋上游 csv。"""
    l3 = workdir / "业务目录L3变更申请_自证夹具.xlsx"
    l4 = workdir / "业务目录L4L5变更申请_自证夹具.xlsx"

    wb = openpyxl.load_workbook(TPL_DIR / "业务目录L3变更申请模版.xlsx")
    _fill(wb["L3变更申请明细"], [[
        "新增", "零售", "渠道管理", f"{TAG}渠道档案信息",
        f"记录{TAG}渠道的基础档案，含渠道编码、名称与归属组织等业务含义与范围说明",
        None, None, None,
        f"因{TAG}渠道纳入统一治理，需在业务目录登记该业务对象，供后续实体挂载引用"]])
    wb.save(l3)

    wb = openpyxl.load_workbook(TPL_DIR / "业务目录L4L5变更申请模版.xlsx")
    _fill(wb["变更申请明细"], [
        [1, "L4新增", "零售", "渠道管理", f"{TAG}渠道档案信息",
         f"{TAG}渠道基础信息", None, f"{TAG}_channel_base", None, None, None,
         f"新建逻辑实体承载{TAG}渠道基础档案，物理表{TAG}_channel_base 一表一行派生"],
        [2, "L4新增", "零售", "渠道管理", f"{TAG}渠道档案信息",
         f"{TAG}渠道基础信息", None, f"{TAG}_channel_ext", None, None, None,
         f"{TAG}渠道扩展表随主实体归位，按一表一行拆行登记"],
        [3, "L5新增", "零售", "渠道管理", f"{TAG}渠道档案信息",
         f"{TAG}渠道基础信息", None, None, f"{TAG}渠道编码", "channel_code", None,
         f"新建实体的自有业务属性，物理源字段逐字一致，随实体同批申请"],
    ])
    wb.save(l4)

    s7 = workdir / "S7_挂接方案_自证夹具.csv"
    _write_csv(s7, ["序号", "物理表（表名@库）", "存量状态"],
               [[1, f"{TAG}_channel_base@db_x", "新建"],
                [2, f"{TAG}_channel_ext@db_x", "新建"]])
    s5 = workdir / "S5_属性级归属明细_自证夹具.csv"
    _write_csv(s5, ["表名", "字段英文名", "归属实体", "属性角色", "归属判定"],
               [[f"{TAG}_channel_base", "channel_code", f"{TAG}渠道基础信息", "业务属性", "新建"]])
    sus = workdir / "暂缓清单_自证夹具.csv"
    _write_csv(sus, ["序号", "对象", "原因分类"], [])
    return l3, l4, s7, s5, sus


def _write_csv(path: Path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- 跑断言

def run(l3: Path, l4: Path, s7: Path | None, s5: Path | None, sus: Path | None, expect_l4=None):
    """调断言脚本，返回 (退出码, 编号→结论 dict)。"""
    cmd = [sys.executable, str(ASSERT_SCRIPT), "--l3", str(l3), "--l4l5", str(l4),
           "--csv-out", str(l3.parent / "_断言输出_自证.csv"), "--quiet",
           "--template-dir", str(TPL_DIR)]
    if s7:
        cmd += ["--s7", str(s7)]
    if s5:
        cmd += ["--s5", str(s5)]
    if sus:
        cmd += ["--suspend", str(sus)]
    if expect_l4 is not None:
        cmd += ["--expect-l4", str(expect_l4)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = l3.parent / "_断言输出_自证.csv"
    # 同一编号在 L3/L4L5 两趟里各出一行，按「任一 FAIL 即 FAIL；
    # 否则任一 PASS 即 PASS；全不适用才算不适用」归并——不能取首行，
    # 否则 L3 的「不适用」会把 L4L5 的「PASS」盖掉（B4 正是这种）。
    seen: dict[str, list[str]] = {}
    if out.exists():
        with open(out, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                seen.setdefault(row["编号"], []).append(row["结论"])
    verdicts = {}
    for code, vals in seen.items():
        if "FAIL" in vals:
            verdicts[code] = "FAIL"
        elif "PASS" in vals:
            verdicts[code] = "PASS"
        elif "未执行" in vals:
            verdicts[code] = "未执行"
        else:
            verdicts[code] = "不适用"
    return proc.returncode, verdicts, proc.stderr


def patch_workbook(path: Path, sheet_idx: int, mutate):
    """打开 → 按 mutate(ws) 改 → 存回。"""
    wb = openpyxl.load_workbook(path)
    ws = wb[wb.sheetnames[sheet_idx]]
    mutate(ws)
    wb.save(path)


def _header_index(ws, name):
    for i, c in enumerate(next(ws.iter_rows(min_row=1, max_row=1, values_only=True)), start=1):
        if c and str(c).strip() == name:
            return i
    raise KeyError(name)


def _nrows(ws):
    """有效数据行数（除序号外任一列非空）。"""
    n = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if any(c not in (None, "") for c in r[1:]):
            n += 1
    return n


# ---------------------------------------------------------------- 注入表

def injections(workdir: Path, base):
    """返回 [(编号, 手法说明, 施加函数(工作目录)->None)] —— 每条只破坏一个面。"""
    l3b, l4b, s7b, s5b, susb = base

    def copy_pair(newdir: Path):
        newdir.mkdir(parents=True, exist_ok=True)
        d = {}
        for k, p in (("l3", l3b), ("l4", l4b), ("s7", s7b), ("s5", s5b), ("sus", susb)):
            q = newdir / p.name
            shutil.copy2(p, q)
            d[k] = q
        return d

    def inj_pair(d):
        # A1：两件不齐——删掉 L4L5 件
        d["l4"].unlink()

    def inj_header(d):
        # A1：表头改一个字（把「*L3业务对象」改成「*L3业务对象名」）
        def m(ws):
            j = _header_index(ws, "*L3业务对象")
            ws.cell(row=1, column=j).value = "*L3业务对象名"
        patch_workbook(d["l4"], 0, m)

    def inj_required(d):
        # A2：清掉一条必填（*申请理由）
        def m(ws):
            j = _header_index(ws, "*申请理由")
            ws.cell(row=2, column=j).value = None
        patch_workbook(d["l3"], 0, m)

    def inj_type_literal(d):
        # A2B：把变更类型改成词序颠倒写法（B1 走归一化，不该跟着翻）
        def m(ws):
            j = _header_index(ws, "*变更类型")
            ws.cell(row=2, column=j).value = "新增L4"
        patch_workbook(d["l4"], 0, m)

    def inj_capacity(d):
        # A3：灌到 500 数据行（>499）。填充行序号按下标递增，
        # 否则重复序号会把 B4 一起打红——那是夹具造出来的串扰，不是断言重叠。
        def m(ws):
            jseq = _header_index(ws, "*序号")
            last = [ws.cell(row=2, column=c).value for c in range(1, 13)]
            for r in range(5, 502):
                for c, v in enumerate(last, start=1):
                    ws.cell(row=r, column=c).value = v
                ws.cell(row=r, column=jseq).value = r - 1
        patch_workbook(d["l4"], 0, m)

    def inj_charset(d):
        # A4：L4 名塞连字符——R-N5 禁、A5 名称纯度不禁，故只翻 A4
        def m(ws):
            j = _header_index(ws, "L4逻辑实体名称")
            ws.cell(row=2, column=j).value = f"{TAG}渠道-基础信息"
        patch_workbook(d["l4"], 0, m)

    def inj_purity(d):
        # A5：L5 属性名塞斜杠多值挤格（A4 不看 L5 列，故只翻 A5）
        def m(ws):
            j = _header_index(ws, "L5逻辑属性名称")
            ws.cell(row=4, column=j).value = f"{TAG}渠道编码/{TAG}渠道名称"
        patch_workbook(d["l4"], 0, m)

    def inj_purity_table(d):
        # A5（物理表名分支）：写成 表名@库 复合键。
        # 已知并允许的连带：A6 的键集取自「物理表名」列，键一变必然对不上——
        # 这是判据本身的重叠，不是断言串扰。
        def m(ws):
            j = _header_index(ws, "物理表名")
            ws.cell(row=2, column=j).value = f"{TAG}_channel_base@db_x"
        patch_workbook(d["l4"], 0, m)

    def inj_recon(d):
        # A6：删掉一张 L4 的交付行并重排序号 → 上游有、暂缓无 → 缺行
        # （重排序号是为了把 B4 的连带降掉，只留 A6 单点）
        def m(ws):
            ws.delete_rows(3)
            j = _header_index(ws, "*序号")
            for i, r in enumerate(range(2, 5)):
                ws.cell(row=r, column=j).value = i + 1
        patch_workbook(d["l4"], 0, m)

    def inj_cond(d):
        # B1：L5新增行清掉 L5英文名
        def m(ws):
            j = _header_index(ws, "L5英文名/字段名")
            ws.cell(row=4, column=j).value = None
        patch_workbook(d["l4"], 0, m)

    def inj_enum(d):
        # B2：L2 改成不在册值
        def m(ws):
            j = _header_index(ws, "*L2数据主题")
            ws.cell(row=2, column=j).value = f"{TAG}不存在的主题"
        patch_workbook(d["l4"], 0, m)

    def inj_example(d):
        # B3：插入一整行"示例"（其余列全合法，使 A2/A2B/B1/B2/B4 不受牵连；
        # 行数变化必然带 A6，故本用例不带上游 csv 跑——A6 记未执行而非 FAIL）
        def m(ws):
            j = lambda n: _header_index(ws, n)  # noqa: E731
            ws.cell(row=5, column=j("*序号")).value = 4
            ws.cell(row=5, column=j("*变更类型")).value = "L4新增"
            ws.cell(row=5, column=j("*L1数据域")).value = "零售"
            ws.cell(row=5, column=j("*L2数据主题")).value = "渠道管理"
            ws.cell(row=5, column=j("*L3业务对象")).value = f"{TAG}渠道档案信息"
            ws.cell(row=5, column=j("L4逻辑实体名称")).value = f"{TAG}渠道基础信息"
            ws.cell(row=5, column=j("物理表名")).value = f"{TAG}_channel_third"
            ws.cell(row=5, column=j("*变更原因说明")).value = "示例行：本行仅用于演示模板填法，交付前必须删除"
        patch_workbook(d["l4"], 0, m)

    def inj_serial(d):
        # B4：序号跳号
        def m(ws):
            j = _header_index(ws, "*序号")
            ws.cell(row=3, column=j).value = 99
        patch_workbook(d["l4"], 0, m)

    # --- L3 侧注入（MUL-163 M4：此前 13 条注入全在 L4L5 侧，
    #     L3 的 A5/B1 从未被验过「能否返红」——正是 R-U4 记过的教训）
    def inj_purity_l3(d):
        # A5（L3 主名称列）：`*L3业务对象名称` 塞全角括号。
        # 该列在表头带 `*`，正是 M1 漏检的那一格；注入到此可证明星号解析已修好。
        def m(ws):
            j = _header_index(ws, "*L3业务对象名称")
            ws.cell(row=2, column=j).value = f"{TAG}客户档案（主数据）"
        patch_workbook(d["l3"], 0, m)

    def inj_cond_l3(d):
        # B1（L3 分支）：类型写 `新增L3`（原件外写法）＋清空条件必填 `L3业务对象定义`。
        # M2 前这个组合零受检位 → 假 PASS；M2 后必须转红。
        def m(ws):
            ws.cell(row=2, column=_header_index(ws, "*变更类型")).value = "新增L3"
            ws.cell(row=2, column=_header_index(ws, "L3业务对象定义")).value = None
        patch_workbook(d["l3"], 0, m)

    # --- M5 守卫用例（MUL-163）：这类注入**不期望转红**，而是要证明修好之后
    #     合法语义不再被误伤。旧 _normtype 把动词吞了，`下架L4`被当成新增去查物理表名。
    def inj_down4_b1(d):
        # 单行「下架L4」（词序颠倒）只填 L4名称、不填物理表名——下架本就不需要。
        # 旧版：B1 假 FAIL「行2[L4新增] 物理表名 空」；修复后：B1 PASS。
        def m(ws):
            for r in range(2, ws.max_row + 1):
                for c in range(1, ws.max_column + 1):
                    ws.cell(row=r, column=c).value = None
            for c, v in {1: 1, 2: "下架L4", 3: "零售", 4: "渠道管理",
                         5: f"{TAG}渠道档案信息", 6: f"{TAG}渠道基础信息",
                         12: "该逻辑实体不再使用，业务已并入其他实体，申请下架并保留历史数据"}.items():
                ws.cell(row=2, column=c).value = v
        patch_workbook(d["l4"], 0, m)

    def inj_down4_a6(d):
        # 同一份「下架L4」数据看 A6：旧版把下架行算进「L4新增/合并」交付集（交付 1），
        # 修复后交付 0。用 --expect-l4 0 作基准，A6 应为 PASS。
        inj_down4_b1(d)

    # (期望编号, 手法, 施加函数, 无上游跑法, 允许的连带编号)
    return [
        ("A1", "删掉 L4L5 件（两件不齐）", inj_pair, False, set()),
        ("A1", "表头改一字（L3业务对象→L3业务对象名）", inj_header, False, set()),
        ("A2", "清空一条 *申请理由", inj_required, False, set()),
        ("A2B", "变更类型写成 新增L4（词序颠倒）", inj_type_literal, False, set()),
        ("A3", "L4L5 灌到 500 数据行（>499）", inj_capacity, True, set()),
        ("A4", "L4 名塞连字符（R-N5 禁／A5 不禁）", inj_charset, False, set()),
        ("A5", "L5 属性名塞斜杠多值挤格", inj_purity, False, set()),
        ("A5", "物理表名写成 表名@库（物理表名分支）", inj_purity_table, False, {"A6"}),
        ("A6", "删一条 L4 交付行并重排序号", inj_recon, False, set()),
        ("B1", "L5新增行清空 L5英文名", inj_cond, False, {"A6"}),
        ("B2", "L2 改成不在册主题", inj_enum, False, set()),
        ("B3", "插入一整行「示例」", inj_example, True, set()),
        ("B4", "序号跳号（2→99）", inj_serial, False, set()),
        ("A5", "L3 主名称列塞全角括号（星号列，M1 漏检面）", inj_purity_l3, False, set()),
        ("B1", "L3 类型写 新增L3＋清空 L3业务对象定义（M2 零受检位面）", inj_cond_l3, False, {"A2B"}),
        # M5 守卫：期望「不红」（flag=guard），并给出 A6 计数基准
        # A2B 连带是**正确行为**：`下架L4` 本就是原件外写法，取字规范面独立成立，
        # 与「B1 不再假 FAIL」不矛盾——故声明为允许旁路。
        ("B1", "守卫·下架L4 只填L4名不填物理表名（旧版假FAIL）", inj_down4_b1, True, {"A2B"}, "guard", None),
        ("A6", "守卫·下架L4 不得算进L4新增/合并交付集（旧版交付1）", inj_down4_a6, True, {"A2B"}, "guard", 0),
    ], copy_pair


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="S9 两模板结构断言 · 自证（可失败性实证）")
    ap.add_argument("--out", default=None,
                    help="自证留证 csv 落点。默认写回 03_审计/；做「缺陷版反向复跑」时"
                         "**必须**传临时路径，否则旧版结果会覆盖仓库里的正式留证（M6 同源坑）。")
    args = ap.parse_args(argv)

    if not TPL_DIR.is_dir():
        print(f"[无法执行] 模板原件目录不存在：{TPL_DIR}", file=sys.stderr)
        return 2

    tmp = Path(tempfile.mkdtemp(prefix="s9_selftest_"))
    rows = []
    try:
        base = build_clean(tmp)
        code, verdicts, base_err = run(*base)
        clean_ok = code == 0 and all(v == "PASS" for v in verdicts.values())
        print(f"[基线] 退出码 {code}｜{len(verdicts)} 条编号"
              f"｜非 PASS：{[k for k, v in verdicts.items() if v != 'PASS'] or '无'}")
        if not clean_ok:
            print("基线本身不干净——注入实证无意义，先修基线。", file=sys.stderr)
            for k, v in verdicts.items():
                if v != "PASS":
                    print(f"  {k} = {v}", file=sys.stderr)
            return 2

        inj, copy_pair = injections(tmp, base)
        for i, case in enumerate(inj, start=1):
            expect, how, fn, no_upstream, allowed_side = case[:5]
            mode = case[5] if len(case) > 5 else "red"
            expect_l4 = case[6] if len(case) > 6 else None
            d = copy_pair(tmp / f"case{i:02d}")
            fn(d)
            s7 = d["s7"] if (d["s7"].exists() and not no_upstream) else None
            s5 = d["s5"] if not no_upstream else None
            sus = d["sus"] if not no_upstream else None
            code, v, err = run(d["l3"], d["l4"], s7, s5, sus, expect_l4=expect_l4)
            if code == 2 and not v:
                # 闸门自己判「未开检」（如证据未落盘）——这条必须冒泡，不能被夹具吞掉
                print(f"[case{i:02d}] 闸门退出码 2：{err.strip()[-300:]}", file=sys.stderr)
            turned = {k for k, val in v.items() if val == "FAIL"}
            got = v.get(expect, "未产出")
            if mode == "guard":
                # 守卫用例：该断言**不该红**。红了说明修复没生效（误伤仍在），
                # 其余编号也不该被带红。
                hit = got == "PASS"
                side = sorted(turned)
                # 与 red 用例同一套豁免规则：声明过的连带不算串扰
                unexpected = sorted(set(side) - allowed_side)
                exp_txt = f"{expect}=PASS"
            else:
                hit = got == "FAIL"
                # 期望编号之外还翻红的＝旁路。声明过的连带不算串扰（判据本身有重叠，
                # 如物理表名一改 A6 的键集必然对不上）；未声明的旁路一律记为串扰。
                side = sorted(turned - {expect})
                unexpected = sorted(set(side) - allowed_side)
                exp_txt = f"{expect}=FAIL"
            rows.append(dict(
                编号=expect, 注入手法=how, 期望=exp_txt,
                实测=got,
                判定="PASS" if (hit and not unexpected) else "FAIL",
                旁路转红=(",".join(side) if side else "无"),
                串扰=(",".join(unexpected) if unexpected else "无"),
                退出码=code,
            ))

        # 输出
        out = Path(args.out) if args.out else HERE / "S9_两模板结构断言_自证.csv"
        with open(out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["编号", "注入手法", "期望", "实测", "判定", "旁路转红", "串扰", "退出码"])
            w.writeheader()
            w.writerows(rows)

        ok = all(r["判定"] == "PASS" for r in rows)
        for r in rows:
            mark = "✓" if r["判定"] == "PASS" else "✗"
            print(f"{mark} {r['编号']:<4}{r['实测']:<8}旁路={r['旁路转红']:<12}串扰={r['串扰']:<6}{r['注入手法']}")
        print(f"\n注入 {len(rows)} 条｜按预期转红 {sum(1 for r in rows if r['判定']=='PASS')}"
              f"｜未转红或有串扰 {sum(1 for r in rows if r['判定']=='FAIL')}  →  {'PASS' if ok else 'FAIL'}")
        print(f"留证：{out}")

        # 断言覆盖自检：脚本产出的每个编号都必须被注入过（否则有断言从未证明可红）
        covered = {r["编号"] for r in rows}
        produced = set(verdicts)
        never = sorted(produced - covered)
        if never:
            print(f"\n⚠ 未被注入覆盖的编号：{'、'.join(never)}（这些断言尚未证明可失败）", file=sys.stderr)
            ok = False
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
