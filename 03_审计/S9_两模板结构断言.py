#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S9 两模板结构断言（P0·MUL-163）

依据：MUL-163 派发单（catalog-lead 20:40 拆件重派）＋两模板收敛@70cc163
     ＋K16 命名治理 R-N5@f47abfc＋bdc-official-rules-digest §1/§2/§4
     ＋bdc-template-filling §1/§3/§5

定位：交付闸门的**机械面**（结构断言）。语义面（主语/BI 命名/场景句维度）
      不由本脚本承担，仍由 qc-auditor 以人工判定承担（R-D1 第③条：写者不能自证）。

判据全部取自**模板原件**（`04_知识/官方模板原件/`），不硬编码列号——
原件改版后本脚本自动跟随（E11 事实回潮防御：固化列号前先回原件）。

断言集
  A1  两件齐套       L3变更申请＋L4L5变更申请两件均存在且 sheet/表头与原件逐字一致；
                     检出四/五件（①盘点/④挂载输入/⑤逻辑实体导入）**不作为通过依据**
  A2  必填非空       `*` 前缀列逐行非空
  A3  容量 499       数据行 ≤ DV 容量（带实测 sqref，如 B2:B500）且 B/C/D 校验带均在
  A4  R-N5 字符集    逻辑名称列只含 中文/英文/数字/下划线（引用在册名保真豁免）
  A5  名称纯度       名称列禁 `@` `、` `/` `；` 全/半角括号；物理表名列另禁 `.` 与空格
                     （R-N6① 在册名引用豁免·ADJ-42：整串∈在册 ∧ 含禁用字符 →
                      判豁免、模板原样保真、记观察项；整串在册时禁剥＝改写在册名）
  A5B 名称唯一        同一 (L4逻辑实体名称, L5英文名/字段名) 在同一交付面只许出现一次
                     —— 模板 §5「一属性一行」；跨卷合并计，按差异面分类计数
  A5C 跨列一致       L3业务对象在权威 L3 源里的 L1/L2 父级 == 本行填入的 L1/L2
                     （R-N7 配套硬约束：禁以「凑下拉」换值制造 L2×L3 矛盾·ADJ-44）
  A6  行数对账       L4/L5 行数与上游方案键集双向闭合（交付 ⊎ 暂缓 == 源集）
  增补（--no-extra 可关）
  B1  条件必填       变更类型 × 列互斥（L4新增必填物理表名／L4合并必填被合并／L5新增必填英文名…）
  B2  枚举          变更类型/L1/L2 逐行 ∈ 原件下拉；L1×L2 配对 ∈ 在册（--register）
  B3  示例行=0
  B4  序号连续唯一    L4L5 序号自 1 连续、不重号

退出码
  0 = PASS（全部已启用断言执行且全 PASS）
  1 = FAIL（≥1 断言 FAIL）
  2 = 未执行完（缺交付件／缺对账基准／无法读原件）——**不是 PASS**

用法
  python3 03_审计/S9_两模板结构断言.py --dir <任务夹/产物>
  python3 03_审计/S9_两模板结构断言.py --l3 <xlsx> --l4l5 <xlsx> \
      --s7 <S7_挂接方案.csv> --s5 <S5_属性级归属明细.csv> --suspend <暂缓清单.csv>
  python3 03_审计/S9_两模板结构断言.py --l3 ... --l4l5 ... --expect-l4 6 --expect-l5 0
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

try:
    import openpyxl
except ImportError:  # pragma: no cover
    sys.exit("需要 openpyxl：pip install openpyxl")

CJK = "一-龥"
PURE_LOGIC_NAME = re.compile(r"^[%sA-Za-z0-9_]+$" % CJK)
PURE_TABLE_NAME = re.compile(r"^[A-Za-z0-9_$]+$")

# 非名称占位值：这些不是"被填的名称"，而是"本批无此类变更"的声明式占位，
# 其字符（全角括号等）不构成名称纯度违例。**记观察项留痕，不判 FAIL**
# ——否则修完星号匹配会把「（无新增）」的行直接转成假 FAIL（MUL-163 M1）。
PLACEHOLDER_VALUES = {"（无新增）", "(无新增)", "无新增", "—", "——", "-", "－", "无", "不适用", "/"}
PLACEHOLDER_RE = re.compile(r"^[（(]?\s*(无新增|无|不适用|待定|待补)\s*[）)]?$")

# 名称纯度：派发单「禁 @ 、 / ； 全角括号」（半角同禁，字符单独标出）
BANNED_CHARS = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]

# R-N5 适用面**只到 L4 逻辑实体名称**——K16 正本《命名治理规则》R-N5「【逻辑实体名称】
# （L4 名称）……适用面：S5 L4 归并候选命名、S6、S7 挂载方案候选实体名、S8 两模板
# （L4L5 变更申请）L4 名称列」。L3 业务对象名、L5 逻辑属性名**不在** R-N5 射程，
# 其字符集违规归 A5 名称纯度（模板 §3.3）判，不在此重复计。
RN5_HEADERS = ["L4逻辑实体名称", "被合并L4名称", "替代L4名称"]
# 全部名称列（A5 名称纯度适用面＝模板 §3.3「每格只放该列本体的单个纯值」）
LOGIC_NAME_HEADERS = [
    "L3业务对象名称", "变更后名称",
    "L3业务对象", "L4逻辑实体名称", "被合并L4名称", "L5逻辑属性名称", "替代L4名称",
]
TABLE_NAME_HEADER = "物理表名"

# 变更类型 → 条件必填列（取值以原件《填写说明》为准）
COND_REQUIRED = {
    "L4新增": ["L4逻辑实体名称", "物理表名"],
    "L4合并": ["L4逻辑实体名称", "被合并L4名称", "物理表名"],
    "L4下架": ["L4逻辑实体名称"],
    "L5新增": ["L4逻辑实体名称", "L5逻辑属性名称", "L5英文名/字段名"],
    "L5下架": ["L4逻辑实体名称", "L5逻辑属性名称"],
    "新增": ["L3业务对象名称", "L3业务对象定义"],
    "修改": ["L3业务对象名称", "变更后名称"],
    "下架": ["L3业务对象名称", "下架原因分类", "下架原因说明"],
}
# 变更类型 → 必须为空的列（互斥面）
COND_FORBIDDEN = {
    "新增": ["变更后名称", "下架原因分类", "下架原因说明"],
    "L4新增": ["被合并L4名称", "替代L4名称"],
    "L5新增": ["被合并L4名称", "替代L4名称"],
}

DEPRECATED_MARKERS = ("数据资产盘点", "业务表挂载目录输入", "逻辑实体导入")


def norm(v) -> str:
    """单元格 → 去空白字符串；None/空/纯空白 → ''。"""
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s in ("None", "nan") else s


def to_int(v):
    s = norm(v)
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "04_知识" / "官方模板原件").is_dir():
            return p
    return start


class Template:
    """官方模板原件：表头、必填列、下拉枚举、校验带容量。"""

    def __init__(self, path: Path, sheet: str | None = None):
        self.path = path
        self.wb = openpyxl.load_workbook(path)
        self.sheet = sheet or self.wb.sheetnames[0]
        ws = self.wb[self.sheet]
        self.ws = ws
        self.headers = [norm(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
        # 去掉尾部 None 列
        while self.headers and not self.headers[-1]:
            self.headers.pop()
        self.ncols = len(self.headers)
        self.col = {h: i for i, h in enumerate(self.headers)}
        self.required = [h for h in self.headers if h.startswith("*")]
        self.enums: dict[str, list[str]] = {}
        self.dv_sqref: dict[str, str] = {}
        self._read_dv()

    def _read_dv(self):
        ws = self.ws
        for dv in ws.data_validations.dataValidation:
            formula = (dv.formula1 or "").strip()
            if not formula.startswith('"'):
                continue
            values = [x.strip() for x in formula.strip('"').split(",") if x.strip()]
            for rng in str(dv.sqref).split():
                m = re.match(r"^([A-Z]+)\d+:([A-Z]+)(\d+)$", rng)
                if not m:
                    continue
                c1, c2, r2 = m.group(1), m.group(2), int(m.group(3))
                i1 = openpyxl.utils.column_index_from_string(c1)
                i2 = openpyxl.utils.column_index_from_string(c2)
                self.dv_sqref[rng] = rng
                for i in range(i1, i2 + 1):
                    if i - 1 < self.ncols:
                        self.enums[self.headers[i - 1]] = values
                        self.dv_sqref[self.headers[i - 1]] = rng

    @property
    def capacity(self) -> int:
        """DV 覆盖的最大数据行数（sqref 末行 − 表头行）。"""
        best = 0
        for rng in self.dv_sqref.values():
            m = re.search(r":([A-Z]+)(\d+)$", rng)
            if m:
                best = max(best, int(m.group(2)))
        return best - 1 if best else 0

    def cap_sqref(self, headers) -> list[str]:
        out, seen = [], set()
        for h in headers:
            s = self.dv_sqref.get(h)
            if s and s not in seen:
                seen.add(s)
                out.append(s)
        return out


class Book:
    """待检交付件。"""

    def __init__(self, path: Path):
        self.path = path
        self.wb = openpyxl.load_workbook(path)
        self.sheet = None
        self.headers: list[str] = []
        self.rows: list[dict] = []      # 数据行，含 __row__ 原 Excel 行号
        self.raw_max_row = 0

    def bind(self, sheet: str):
        self.sheet = sheet
        ws = self.wb[sheet]
        self.raw_max_row = ws.max_row
        hdr = [norm(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
        while hdr and not hdr[-1]:
            hdr.pop()
        self.headers = hdr
        # 去星号视图：两模板的名称列在表头里带 `*`（`*L3业务对象名称`／`*L3业务对象`），
        # 按光名匹配会一格都匹配不上——不是少判一格，是整列静默漏判（MUL-163 M1）。
        self.bare = [h.lstrip("*").strip() for h in hdr]
        year_col = hdr.index("*序号") if "*序号" in hdr else -1
        for rno, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            cells = [norm(c) for c in (list(row) + [None] * len(hdr))[: len(hdr)]]
            # 数据行判据：除 *序号 外的任一列非空（模板原件预填 1..20 序号不算数据行）
            if not any(v for i, v in enumerate(cells) if i != year_col):
                continue
            rec = {h: (cells[i] if i < len(cells) else "") for i, h in enumerate(hdr)}
            rec["__row__"] = rno
            self.rows.append(rec)
        return self

    def resolve(self, names) -> list[str]:
        """逻辑列名 → 实际表头（去前导星号后比对，保持表头原序）。"""
        want = {n.lstrip("*").strip() for n in names}
        return [h for h, b in zip(self.headers, self.bare) if b in want]

    def col_values(self, header: str) -> list[tuple[int, str]]:
        return [(r["__row__"], r.get(header, "")) for r in self.rows]

    @property
    def dv_sqrefs(self) -> list[str]:
        ws = self.wb[self.sheet]
        return [str(dv.sqref) for dv in ws.data_validations.dataValidation]


class Result:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, code, assertion, expect, verdict, measured, core=True):
        self.rows.append(OrderedDict(
            编号=code, 断言=assertion, 期望=expect, 结论=verdict, 实测=measured, 核心=("核心" if core else "增补"),
        ))

    @property
    def failed(self):
        return [r for r in self.rows if r["结论"] == "FAIL"]

    @property
    def unexecuted(self):
        return [r for r in self.rows if r["结论"] == "未执行"]

    @property
    def na(self):
        return [r for r in self.rows if r["结论"] == "不适用"]

    @property
    def passed(self):
        return [r for r in self.rows if r["结论"] == "PASS"]

    @property
    def checked(self):
        """真正检过的断言数（PASS＋FAIL）——分母不含不适用/未执行。"""
        return [r for r in self.rows if r["结论"] in ("PASS", "FAIL")]

    def verdict(self) -> str:
        if self.failed:
            return "FAIL"
        if self.unexecuted:
            return "未执行完"
        if not self.checked:
            # 一条都没真检过就报 PASS 等于没开检（M3）
            return "未执行完"
        return "PASS"


# ---------------------------------------------------------------- 断言实现

def assert_pair(result: Result, l3: Book | None, l4: Book | None, tpl3: Template, tpl4: Template,
                scan_dir: Path | None, n_l4: int = 1):
    """A1 两件齐套（四/五件不作为通过依据）。"""
    problems, evidence = [], []
    for label, book, tpl in (("L3变更申请", l3, tpl3), ("L4L5变更申请", l4, tpl4)):
        if book is None:
            problems.append(f"{label}缺失")
            continue
        evidence.append(f"{label}={book.path.name}")
        if book.sheet != tpl.sheet:
            problems.append(f"{label} sheet≠原件（{book.sheet}≠{tpl.sheet}）")
        elif book.headers != tpl.headers:
            diff = [f"第{i+1}列 {a or '空'}≠{b or '空'}"
                    for i, (a, b) in enumerate(zip(book.headers + [""] * 9, tpl.headers + [""] * 9)) if a != b][:3]
            problems.append(f"{label} 表头≠原件逐字：{'；'.join(diff)}")
        else:
            evidence.append(f"{label} 表头 {len(tpl.headers)} 列逐字一致")
    if n_l4 > 1:
        evidence.append(f"L4L5 分 {n_l4} 卷交付，**每卷均受全套断言**（旧版只判首卷＝卷2 静默漏检）")

    deprecated = []
    if scan_dir and scan_dir.is_dir():
        for p in sorted(scan_dir.glob("*.xlsx")):
            if "_自证夹具" in p.name or p.name.startswith("~$"):
                continue
            if any(k in p.name for k in DEPRECATED_MARKERS):
                deprecated.append(p.name)
    if deprecated:
        evidence.append(f"检出历史模板 {len(deprecated)} 件（①/④/⑤：{'、'.join(deprecated)}）——**不构成两模板齐套依据**")

    result.add("A1", "两件齐套：L3变更申请＋L4L5变更申请均存在，sheet 与表头逐字对齐原件",
               "两件均存在 ∧ sheet 同名 ∧ 表头逐字一致",
               "PASS" if not problems else "FAIL",
               "；".join(evidence) if not problems else "；".join(problems + evidence))


def assert_required(result: Result, book: Book, tpl: Template, tag: str):
    """A2 `*` 前缀列逐行非空。"""
    headers = [h for h in tpl.required if h in book.headers]
    empties = []
    for h in headers:
        bad = [(r["__row__"], "") for r in book.rows if not norm(r.get(h))]
        if bad:
            empties.append(f"{h} 空 {len(bad)} 行（行号 {'/'.join(str(x[0]) for x in bad[:5])}）")
    result.add("A2", f"{tag} 必填非空：`*` 前缀列逐行非空",
               f"空值行数=0（列：{'、'.join(headers)}）",
               "PASS" if not empties else "FAIL",
               f"数据行 {len(book.rows)}；必填列 {len(headers)}；" + ("零空" if not empties else "；".join(empties)))


def assert_capacity(result: Result, book: Book, tpl: Template, tag: str):
    """A3 容量 499（判据只落在「数据行 ≤ 499」，sqref 实测留痕）。

    DV 保留与否**不作 FAIL**：派发单的判据是「数据行 >499 → FAIL（校验带实测
    B2:B500／C2:C500／D2:D500）」，即用原件校验带量容量；而交付件是否原样保留
    DV 属导入端体验，openpyxl 重写即丢失、与本批数据质量无关——记为观察项，
    免得把「工具链特征」冒充成「交付缺陷」（噪声 FAIL 会掩盖真缺陷）。
    """
    cap = tpl.capacity
    probe = [h for h in ("*变更类型", "*L1数据域", "*L2数据主题") if h in tpl.headers]
    sqrefs = tpl.cap_sqref(probe) or list(tpl.dv_sqref.values())
    n = len(book.rows)
    problems = []
    if cap == 0:
        problems.append("原件无 DV 校验带（无法判定容量）")
    elif cap != 499:
        problems.append(f"原件 DV 容量={cap}≠499（原件已改版，需复核准入）")
    if n > cap:
        problems.append(f"数据行 {n} > 容量 {cap}（超 {n - cap} 行）")
    obs = ("交付件未保留 DV 校验带（openpyxl 重写特征，观察项非 FAIL）"
           if not book.dv_sqrefs else f"交付件保留 DV {len(book.dv_sqrefs)} 条")
    result.add("A3", f"{tag} 容量 499：数据行 ≤ 原件 DV 容量",
               f"数据行 ≤ {cap or 499}（原件校验带实测 sqref）",
               "PASS" if not problems else "FAIL",
               f"原件容量 {cap}（实测 sqref {'／'.join(sqrefs)}）；数据行 {n}；{obs}"
               + ("" if not problems else "；✗ " + "；".join(problems)))


def _is_placeholder(v: str) -> bool:
    s = v.strip()
    return s in PLACEHOLDER_VALUES or bool(PLACEHOLDER_RE.match(s))


def assert_charset(result: Result, book: Book, tag: str, register: set[str] | None):
    """A4 R-N5 字符集（**只判 L4 逻辑实体名称**；在册名保真豁免）。

    适用集为空 → 「不适用」，不是 PASS：一块没检过的面报绿，会把 PASS 数抬成虚数（M3）。
    """
    headers = book.resolve(RN5_HEADERS)
    bad, exempt, placeholders, checked = [], set(), [], 0
    for h in headers:
        for rno, v in book.col_values(h):
            if not v:
                continue
            if _is_placeholder(v):
                placeholders.append(f"{h}行{rno}「{v}」")
                continue
            checked += 1
            if PURE_LOGIC_NAME.match(v):
                continue
            if register and (v in register):
                exempt.add(v)
                continue
            bad.append(f"{h}行{rno}「{v}」")

    if not headers:
        result.add("A4", f"{tag} R-N5 字符集：L4 逻辑实体名称只含中文/英文/数字/下划线",
                   "适用列存在（R-N5 只判 L4 名称列）", "不适用",
                   f"本模板无 L4 名称列（受检列：无）——R-N5 不适用，非 PASS")
        return

    m = len(bad)
    measured = (f"受检列 {len(headers)}：{'、'.join(headers)}；受检值 {checked} 个；"
                f"违例 {m} 个" + (f"（{'；'.join(bad[:6])}{'…' if m > 6 else ''}）" if m else "")
                + f"；在册名豁免 {len(exempt)} 个"
                + (f"；占位值豁免 {len(placeholders)} 个（{'；'.join(placeholders[:3])}）" if placeholders else ""))
    result.add("A4", f"{tag} R-N5 字符集：L4 逻辑实体名称只含中文/英文/数字/下划线",
               "白名单外字符=0（在册名＋占位值豁免）；受检值>0",
               "PASS" if (m == 0 and checked > 0) else ("FAIL" if m else "不适用"), measured)


def assert_purity(result: Result, book: Book, tag: str, register: set[str] | None = None):
    """A5 名称纯度（禁 @ 、 / ； 全/半角括号；物理表名另禁点号与空格）。

    列名按**去星号后**比对：两模板名称列表头带 `*`，按光名匹配会整列漏判（M1）。
    证据行必须给「实际受检列＋受检格数」——0 格报 PASS 从输出上看不出来（M1/M3）。
    R-N6①（ADJ-42·裁定台账）：逻辑名称列整串∈在册 ∧ 含禁用字符 → 判豁免、
    模板原样保真、记观察项（在册名禁剥改写，R-N5）；豁免**只射程逻辑名称列**，
    物理表名列不适用（表名无在册名概念）。
    """
    headers = book.resolve(LOGIC_NAME_HEADERS)
    hits, placeholders, exempt, checked = [], [], [], 0
    for h in headers:
        for rno, v in book.col_values(h):
            if not v:
                continue
            if _is_placeholder(v):
                placeholders.append(f"{h}行{rno}「{v}」")
                continue
            checked += 1
            found = [c for c in BANNED_CHARS if c in v]
            if not found:
                continue
            if register and (v in register):
                exempt.append(f"{h}行{rno}「{v}」")
                continue
            hits.append(f"{h}行{rno}「{v}」含 {'、'.join(found)}")

    table_hits, table_checked = [], 0
    table_cols = book.resolve([TABLE_NAME_HEADER])
    for h in table_cols:
        for rno, v in book.col_values(h):
            if not v or _is_placeholder(v):
                continue
            table_checked += 1
            found = [c for c in BANNED_CHARS if c in v]
            if "." in v or any(c.isspace() for c in v):
                found.append("." if "." in v else "空格")
            if found:
                table_hits.append(f"行{rno}「{v}」含 {'、'.join(dict.fromkeys(found))}")
            elif not PURE_TABLE_NAME.match(v):
                table_hits.append(f"行{rno}「{v}」非 [A-Za-z0-9_$]")

    total = len(hits) + len(table_hits)
    cols_desc = "、".join(headers) or "无"
    measured = (f"受检列 {len(headers)}：{cols_desc}；受检格 {checked} 个；违例 {len(hits)} 个"
                f"｜物理表名列 {len(table_cols)}：受检 {table_checked} 格；违例 {len(table_hits)} 个"
                f"；数据行 {len(book.rows)}"
                + (f"；占位值豁免 {len(placeholders)} 个" if placeholders else "")
                + (f"；在册名豁免 {len(exempt)} 个（R-N6①·观察项，非 FAIL）："
                   + "；".join(exempt[:4]) + ("…" if len(exempt) > 4 else "") if exempt else "")
                + ("" if total == 0 else "；✗ " + "；".join((hits + table_hits)[:8])
                   + ("…" if total > 8 else "")))
    result.add("A5", f"{tag} 名称纯度：名称列禁 `@` `、` `/` `；` 全角括号，物理表名为纯表名",
               "违例格数=0（逻辑名称列＋物理表名列；在册名引用按 R-N6① 豁免并记观察项）",
               "PASS" if (total == 0 and checked > 0) else ("FAIL" if total else "不适用"), measured)


def _load_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k.strip() if k else k: norm(v) for k, v in row.items()} for row in csv.DictReader(f)]


def _pick(row: dict, *names):
    for n in names:
        if n in row and row[n]:
            return row[n]
    return ""


def _pure_table(v: str) -> str:
    return v.split("@")[0].strip()


def assert_unique(result: Result, books: list["Book"]) -> None:
    """A5B 名称唯一：同一 (L4, L5英文名) 只许一行（模板 §5「一属性一行」）。

    跨卷合并后同键多行，按差异面分三类，判级不同（见下「定档口径」）：
      ①仅来源注记不同（除 `*变更原因说明` 外全同）→ 该 L4 收编了多张物理表，每张表各出
        一行同一属性；**判观察项不判 FAIL**（在册目录本身即按「表-属性」存储，见下）；
      ②中文名不一致（英文名同、L5 中文名不同）→ 同一字段两个中文名，**判 FAIL**；
      ③其它列不一致（L1/L2/L3 不同）→ **判 FAIL**。
    把①当②③会要求执行席删掉合法的多表承载行；把②③当①会放过真命名冲突。
    """
    if not books:
        result.add("A5B", "L4L5 名称唯一：同一(L4,L5英文名)只一行", "存在交付面",
                   "不适用", "无交付件", core=False)
        return
    NOTE_COL = "*变更原因说明"
    buckets: dict[tuple[str, str], list[tuple[str, int, dict]]] = {}
    checked = 0
    for b in books:
        h4, h5 = b.resolve(["L4逻辑实体名称"]), b.resolve(["L5英文名/字段名"])
        if not h4 or not h5:
            continue
        h4, h5 = h4[0], h5[0]
        for r in b.rows:
            if _normtype(r.get("*变更类型")) != "L5新增":
                continue
            k = (norm(r.get(h4)), norm(r.get(h5)))
            if not k[0] or not k[1]:
                continue
            checked += 1
            buckets.setdefault(k, []).append((b.path.name, r["__row__"], r))

    if checked == 0:
        result.add("A5B", "L4L5 名称唯一：同一(L4,L5英文名)只一行", "受检 L5新增行 > 0",
                   "不适用", "受检 L5新增行 0（无 L4 名称/英文名列或全非 L5新增）——非 PASS",
                   core=False)
        return

    def body(r: dict, skip=()) -> tuple:
        return tuple(sorted((k, norm(v)) for k, v in r.items()
                            if k not in ("__row__", "*序号", *skip)))

    prov_only, cn_diff, other = [], [], []
    for k, v in sorted(buckets.items()):
        if len(v) <= 1:
            continue
        cn_col = "L5逻辑属性名称" if "L5逻辑属性名称" in v[0][2] else None
        if len({body(r) for _, _, r in v}) == 1:
            prov_only.append((k, v))
        elif len({body(r, (NOTE_COL,)) for _, _, r in v}) == 1:
            prov_only.append((k, v))
        elif cn_col and len({norm(r.get(cn_col)) for _, _, r in v}) > 1 \
                and len({body(r, (NOTE_COL, cn_col)) for _, _, r in v}) == 1:
            cn_diff.append((k, v))
        else:
            other.append((k, v))

    # 定档口径（2026-11-10 MUL-208 实测）：
    #   中文名不一致／其它列不一致 = **无歧义的缺陷**，判 FAIL——同一实体同一字段给了两个
    #   中文名（或两个 L1/L2/L3），导入端只能静默取一，等于把命名冲突丢给平台。
    #   仅来源注记不同 = **口径未定**，不判 FAIL：在册 `业务目录.xlsx` 本身按「表-属性」存储
    #   （实测 3,040 实体中 493 个存在同实体内同名字段、共 5,300 行），即多表承载同一���体时
    #   同名字段重复是**在册常态**。L5 行不填物理表名，故「同 L4 同字段多行」是设计允许
    #   还是重复申请，需 ADJ 裁定，不由质检单方定判（禁自造规则）。
    #
    # 2026-11-10 04:20 catalog-lead 定档修订（MUL-199 复验）：
    #   ①「仅来源注记不同」= **观察项·本轮不合并**。S8 曾据此把 407 行并入、L5 由 758 降为
    #     343，属**反向抉择**（把「待裁」当「已裁」），已裁定回退 758 实例口径（见 ADJ-45/R-N8）。
    #   ②「中文名不一致」仍是 FAIL，且**不得以合并求解**——S1 实测 8 组皆为不同表的不同字段
    #     （如 brand_unit_name：brand_publicize_annual=品牌部名称，其余4表=经营品牌部名称），
    #     合并会丢「表-字段」对应，而 L5 行不填物理表名、导入端无从还原。
    #   ③本断言只报告分组，**不作合并指令**；合并与否走 ADJ。
    #
    # 2026-11-10 04:24 catalog-lead ADJ-45 终裁（MUL-199）：「中文名不一致」改判
    #   **观察项·口径不符（ADJ-45）**，不再判 FAIL。R-U5 记录：
    #   - 改前判据：同 (L4,英文名) 跨行中文名不一致 → FAIL（隐含**合并/唯一属性语义**）；
    #   - 改后判据：同键异名组照旧**全量检出、逐组列明**，但结论降为观察项（不计 FAIL）；
    #   - 原判据为何不成立：交付口径已由 04:20/04:24 裁定回退为 **758 实例行**（一表一字段
    #     一行、各表保 S1 原名＝引用保真）；本批 4 组冲突经 lead 逐条回查 S1 原文，根因＝
    #     **源系统注释固有差异**（全部「来源=存档(①级)」原值，S1/S8 均未改写），合并语义
    #     判据与实例口径裁定相抵触，故 FAIL 归属不成立；
    #   - 证伪反例：`S8_ADJ呈报_L5同字段多表清单.csv` 152 组逐字对齐 S1（抽验通过）——
    #     组内差异皆可溯源至 S1 存档原值，非填写缺陷；
    #   - 处置：呈报 ADJ-45，晨间人工裁定是否在目录侧统一中文名（命名治理题，非交付缺陷）。
    #   - 「其它列不一致」（同键归属/英文名错乱）仍判 FAIL，不在本豁免射程。
    conflicts = len(cn_diff) + len(other)
    redundant_c = sum(len(v) - 1 for lst in (cn_diff, other) for _, v in lst)
    redundant_p = sum(len(v) - 1 for _, v in prov_only)
    # 措辞按判定分开：`其它列不一致` 才是「缺陷」，`中文名不一致` 已降观察项（ADJ-45），
    # 若仍合成一句「判定缺陷 N 组」会与新结论自相矛盾（改判后残留语义词，QC 会读错）。
    ev = (f"受检 L5新增行 {checked}（{len(books)} 件合并）；(L4,英文名) 去重后 {len(buckets)} 键；"
          f"**判定缺陷 {len(other)} 组**（其它列不一致；多余行 {sum(len(v)-1 for _,v in other)}）"
          f"／**待裁口径 {len(cn_diff)} 组**（中文名不一致，ADJ-45）")
    if prov_only:
        ev += (f"；观察项（非 FAIL·待 ADJ）：仅来源注记不同 {len(prov_only)} 组（多余行 {redundant_p}）"
               f"——同一实体同一字段在 N 张物理表各出一行，在册目录本身即按「表-属性」存储，"
               f"是否需合并或补物理表名以区分，属口径裁定")
    if cn_diff:
        samp = []
        for k, v in cn_diff[:3]:
            names = sorted({norm(r.get("L5逻辑属性名称", "")) for _, _, r in v})
            samp.append(f"[中文名不一致]{k[0]}/{k[1]}×{len(v)}"
                        f"（{'｜'.join(names[:3])}；{v[0][0]}#{'/#'.join(str(x[1]) for x in v[:4])}）")
        ev += (f"；观察项·口径不符（ADJ-45，非 FAIL）：中文名不一致 {len(cn_diff)} 组——"
               f"根因＝源注释固有差异（S1 存档①级原值保真未改写），处置＝呈报 ADJ-45 晨间人工裁；"
               "✗ " + "；".join(samp))
    if other:
        samp = []
        for k, v in other[:3]:
            samp.append(f"[其它列不一致]{k[0]}/{k[1]}×{len(v)}")
        ev += "；✗ " + "；".join(samp[:4])
    if conflicts == 0:
        verdict = "PASS"
    elif other:
        verdict = "FAIL"          # 其它列不一致（归属错乱等）仍为真缺陷
    else:
        verdict = "观察项·口径不符（ADJ-45）"   # 仅中文名不一致：源注释固有差异，呈报晨裁
    result.add("A5B", "L4L5 名称唯一：同一(L4,L5英文名)不得有两个不同中文名/归属（模板 §5 一属性一行）",
               "同键异名组数=0（跨卷合并计；中文名不一致按 ADJ-45 记观察项）",
               verdict, ev, core=False)



def assert_cross_col(result: Result, books: list["Book"], l3map: dict[str, tuple[str, str]] | None) -> None:
    """A5C 跨列一致：行内 L1/L2 == 该行 L3 在权威源里的父级。

    R-N7（ADJ-44）配套硬约束的直接落地：为了让值落进模板下拉而改 L2，会把该行
    L2 与 L3 的在册父级拆开——两列各自都「在册」，合起来却描述两个业务域。
    B2 只看单列枚举、A6 只看行数，都抓不到这类矛盾，必须单列一条。
    """
    if not l3map:
        result.add("A5C", "L4L5 跨列一致：L1/L2 与 L3 在册父级相符", "权威 L3 源可读",
                   "未执行", "未提供/无法读取权威 L3 源（--register-l3），本断言未执行——不得据此判 PASS")
        return
    hits, checked, unknown = [], 0, set()
    for b in books:
        h3s, h1s, h2s = (b.resolve(["*L3业务对象"]), b.resolve(["*L1数据域"]),
                         b.resolve(["*L2数据主题"]))
        if not (h3s and h1s and h2s):
            continue
        h3, h1, h2 = h3s[0], h1s[0], h2s[0]
        for r in b.rows:
            l3 = norm(r.get(h3))
            if not l3:
                continue
            if l3 not in l3map:
                unknown.add(l3)
                continue
            checked += 1
            want = l3map[l3]
            got = (norm(r.get(h1)), norm(r.get(h2)))
            if got != want:
                hits.append(f"{b.path.name}#{r['__row__']}「{l3}」填 {got[0]}/{got[1]}，在册父级 {want[0]}/{want[1]}")
    if checked == 0:
        result.add("A5C", "L4L5 跨列一致：L1/L2 与 L3 在册父级相符", "可判定的 L3 行>0",
                   "不适用", f"可判定行 0（L3 全部不在权威源：{sorted(unknown)[:5]}）——非 PASS")
        return
    ev = (f"受检行 {checked} 个（L3 ∈ 权威源）；违例 {len(hits)} 个"
          + (f"；L3 不在权威源 {len(unknown)} 个（不计入判定：{sorted(unknown)[:4]}）" if unknown else "")
          + ("" if not hits else "；✗ " + "；".join(hits[:6])))
    result.add("A5C", "L4L5 跨列一致：行内 L1/L2 == L3 在权威源的父级（禁换值造跨列矛盾）",
               "违例行数=0 ∧ 受检行>0", "PASS" if not hits else "FAIL", ev)


def _normtype(v: str) -> str:
    """把交付件的变更类型归一成原件值，并记下「原件外写法」。

    实测（生产制造域 202608 四模板件）：L4L5 侧写 `新增L4`／`新增L5（扩属性）`（词序颠倒＋括注），
    L3 侧写 `新增L3`——**都不是原件下拉值**（原件＝`L4新增`／`L5新增`／`新增`）。
    归一后仍要 A2B 报「原件外写法」，不能归一就算过——那会把真缺陷洗掉。

    L3 必须双向归一（`新增L3`／`L3新增` → `新增`）：否则类型写作「新增L3」时
    COND_REQUIRED 一个键都命中不了，B1 静默零受检位报 PASS（MUL-163 M2）。

    **动词必须原样保留，只翻转词序**（MUL-163 M5）：上一版 L4/L5 侧无条件拼「新增」、
    L3 侧把三种动词一并压成「新增」，于是 `下架L4→L4新增`（下架行被当新增去查物理表名，
    假 FAIL，且 A6 把下架行算进「L4新增/合并」交付集，可顶替真实缺行）、`修改L3→新增`。
    改后 L3 三动词各自保留（本就在原件三值内）；L4/L5 翻成 `L4下架` 等，
    `修改L4→L4修改` 不在原件五值内 → 落 A2B 报原件外写法，是正确行为，不为它加键。
    """
    s = re.sub(r"[（(].*?[）)]", "", v).strip()
    m = re.match(r"^(新增|修改|下架)(L[345])$", s)        # 新增L3 / 下架L4 / 修改L5
    if m:
        verb, lv = m.group(1), m.group(2)
        return verb if lv == "L3" else lv + verb
    m = re.match(r"^(L[345])(新增|修改|下架)$", s)        # L3新增 / L4新增
    if m:
        return m.group(2) if m.group(1) == "L3" else s
    return s


def _split_status(values: str) -> list[str]:
    return [x.strip() for x in re.split(r"[,，]", values) if x.strip()]


def assert_recon(result: Result, l3: Book, l4: Book, args, books4: list["Book"] | None = None,
                 register_l4: set[str] | None = None) -> None:
    """A6 行数对账：交付 ⊎ 暂缓 == 上游源集（键集双向）。

    分卷交付必须**合并全部卷**再对账，否则卷2 的行不参与比对、缺行与重复都可能漏判。
    另扣「已在册 L4 复用」：那些表不需要 L4新增行（模板 §填写说明「L4新增＝新业务对象
    纳入管理」），把它们算进应交集会把正确交付判成缺行（MUL-208 实测 3 行 org_organ_region
    /tbl_lemai_history_point_data/user 均属此形态）。
    """
    books = books4 if books4 else [l4]
    types = [(_normtype(r.get("*变更类型")), r) for b in books for r in b.rows]
    delivered_l4 = [r for t, r in types if t in ("L4新增", "L4合并")]
    delivered_l5 = [r for t, r in types if t == "L5新增"]
    l5_keys = [k for k in ((norm(r.get("L4逻辑实体名称")), norm(r.get("L5英文名/字段名")))
                           for r in delivered_l5) if k[0] and k[1]]

    sus_l4, sus_l5 = set(), set()
    if args.suspend:
        for r in _load_csv(Path(args.suspend)):
            obj = _pick(r, "对象", "对象键", "表")
            if not obj:
                continue
            sus_l4.add(_pure_table(obj))
            sus_l5.add(_pure_table(obj))

    s7_based = bool(args.s7)
    s5_based = bool(args.s5)
    count_based = args.expect_l4 is not None or args.expect_l5 is not None

    if not (s7_based or s5_based or count_based):
        result.add("A6", "L4/L5 行数与上游方案行数可对账",
                   "键集双向闭合 或 计数相等（需提供 --s7/--s5 或 --expect-l4/--expect-l5）",
                   "未执行", "未提供任何对账基准（--s7/--s5/--expect-*），本断言未执行——不得据此判 PASS")
        return

    problems, evidence = [], []
    evidence.append(f"对账面＝{len(books)} 卷合并（{'、'.join(b.path.name for b in books)}）")

    # --- L4 面
    if s7_based:
        wanted = _split_status(args.s7_status_values)
        src = set()
        tbl2l4: dict[str, str] = {}
        for r in _load_csv(Path(args.s7)):
            status = _pick(r, args.s7_status_col, "存量状态", "L4决策")
            key = _pure_table(_pick(r, args.s7_table_col, "物理表（表名@库）", "物理表名", "表"))
            l4n = _pick(r, args.s7_l4_col, "L4逻辑实体", "L4逻辑实体名称")
            if key and l4n:
                tbl2l4[key] = l4n
            if status not in wanted:
                continue
            if key:
                src.add(key)
        got = {norm(r.get(TABLE_NAME_HEADER)) for r in delivered_l4 if norm(r.get(TABLE_NAME_HEADER))}
        reuse = {t for t in src if register_l4 and tbl2l4.get(t) in register_l4}
        need = src - sus_l4 - reuse
        miss, extra = sorted(need - got), sorted(got - src)
        evidence.append(
            f"L4 源集 {len(src)}（{args.s7_status_col}∈{'/'.join(wanted)}）"
            f"− 暂缓 {len(src & sus_l4)} − 在册L4复用 {len(reuse)} = 应交 {len(need)}；交付 {len(got)}")
        if reuse:
            evidence.append("在册复用表（不出 L4新增行）："
                            + "、".join(f"{t}→{tbl2l4.get(t)}" for t in sorted(reuse)[:6]))
        if miss:
            problems.append(f"L4 缺行 {len(miss)}：{'、'.join(miss[:6])}")
        if extra:
            problems.append(f"L4 超范围 {len(extra)}：{'、'.join(extra[:6])}")
    elif args.expect_l4 is not None:
        n, e = len(delivered_l4), args.expect_l4
        evidence.append(f"L4 计数法 交付 {n} vs 期望 {e}")
        if n != e:
            problems.append(f"L4 行数 {n} ≠ 上游 {e}（差 {n - e}）")

    # --- L5 面
    if s5_based:
        wanted5 = _split_status(args.s5_status_values)
        src: Counter = Counter()
        per: Counter = Counter()
        for p5 in args.s5:
            for r in _load_csv(Path(p5)):
                status = _pick(r, args.s5_status_col, "归属判定")
                role = _pick(r, "属性角色")
                if status not in wanted5:
                    continue
                if args.s5_role and role and role != args.s5_role:
                    continue
                ent = _pick(r, "归属实体")
                fld = _pick(r, args.s5_field_col, "字段英文名")
                if ent and fld:
                    # 分卷对账源是「全量 758 行 × 各卷自己的交卷标记」——同一键在每卷各计一遍，
                    # 逐卷累加会把 758 算成 1516。取各卷计数的**最大值**即「按实例行取并集」：
                    # 同一键在 N 张表各一实例，源侧该键计数是 N（不是 2N）。
                    per[(p5, ent, fld)] += 1
        for (_p, ent, fld), n in per.items():
            src[(ent, fld)] = max(src.get((ent, fld), 0), n)
        # R-N8（ADJ-45）：L5 口径＝**实例行**（一表一字段一行），同键多行是设计要求，
        # 故对账必须用**多重集**（Counter）比，不能用 set——用 set 会把合法的实例行
        # 当作重复申请判红，方向与裁定相反。
        src_tables = {t for t, _ in src}
        if sus_l5:
            src_tables -= sus_l5
        need = Counter({k: n for k, n in src.items() if k[0] in src_tables}) \
            if isinstance(src, Counter) else Counter({k: 1 for k in src if k[0] in src_tables})
        got = Counter(l5_keys)
        miss = need - got
        extra = got - need
        evidence.append(f"L5 源集 {sum(need.values())} 实例行／{len(need)} 键"
                        f"（归属判定∈{'/'.join(wanted5)}"
                        f"{'∧属性角色=' + args.s5_role if args.s5_role else ''}）；"
                        f"交付 {sum(got.values())} 实例行／{len(got)} 键（R-N8 实例行口径·多重集对账）")
        if miss:
            problems.append(f"L5 缺行 {sum(miss.values())}："
                            + "、".join(f"{a}/{b}×{n}" for (a, b), n in list(miss.items())[:6]))
        if extra:
            problems.append(f"L5 超范围 {sum(extra.values())}："
                            + "、".join(f"{a}/{b}×{n}" for (a, b), n in list(extra.items())[:6]))
    elif args.expect_l5 is not None:
        n, e = len(l5_keys), args.expect_l5
        evidence.append(f"L5 计数法 交付实例行 {n}（R-N8 口径＝实例行，非去重键 {len(set(l5_keys))}）vs 期望 {e}")
        if n != e:
            problems.append(f"L5 实例行 {n} ≠ 上游 {e}（差 {n - e}）")

    result.add("A6", "L4/L5 行数与上游方案行数可对账（交付 ⊎ 暂缓 == 源集）",
               "键集双向差集=∅（缺行=0 ∧ 超范围=0）",
               "PASS" if not problems else "FAIL",
               "；".join(evidence) + ("" if not problems else "；✗ " + "；".join(problems)))


def assert_cond(result: Result, book: Book, tpl: Template, tag: str):
    """B1 条件必填与外斥（变更类型 × 列）。

    受检位=0 **不得报 PASS**：那意味着「一行都没查」却给了绿灯（MUL-163 M2）。
    落「不适用」并在证据里写明受检位，使 0 位与真检过区分得开。
    """
    problems, checked, unknown = [], 0, set()
    if "*变更类型" not in book.headers:
        result.add("B1", f"{tag} 条件必填互斥", "存在 *变更类型 列", "FAIL", "缺 *变更类型 列", core=False)
        return
    for r in book.rows:
        # 归一后再查条件位（真实件有「新增L4」「新增L3」词序颠倒写法；写法缺陷由 A2B 单独计，
        # 不因此放过条件必填面——两面各判各的，免得一个 FAIL 掩盖另一个）
        raw = r.get("*变更类型")
        t, rno = _normtype(raw), r["__row__"]
        if t not in COND_REQUIRED and rno and raw:
            unknown.add(raw)
        if t in COND_REQUIRED:
            for h in COND_REQUIRED[t]:
                col = book.resolve([h])
                if not col:
                    continue
                checked += 1
                if not norm(r.get(col[0])):
                    problems.append(f"行{rno}[{t}] {col[0]} 空")
        if t in COND_FORBIDDEN:
            for h in COND_FORBIDDEN[t]:
                col = book.resolve([h])
                if col and norm(r.get(col[0])):
                    problems.append(f"行{rno}[{t}] {col[0]} 应为空实为「{norm(r.get(col[0]))[:14]}」")

    if checked == 0 and not problems:
        result.add("B1", f"{tag} 条件必填互斥：新增/修改/下架与 L4/L5 五类各自条件列齐、禁填列空",
                   "受检条件位 > 0", "不适用",
                   f"受检必填位 0 个（数据行 {len(book.rows)}；未识别的变更类型取值 "
                   f"{sorted(unknown) if unknown else '无'}）——一行未查，不适用，非 PASS",
                   core=False)
        return
    result.add("B1", f"{tag} 条件必填互斥：新增/修改/下架与 L4/L5 五类各自条件列齐、禁填列空",
               "违例行数=0 ∧ 受检位>0", "PASS" if not problems else "FAIL",
               f"受检必填位 {checked} 个；违例 {len(problems)}"
               + (f"；未识别类型 {sorted(unknown)}" if unknown else "")
               + ("" if not problems else "：" + "；".join(problems[:6])), core=False)


def assert_enum(result: Result, book: Book, tpl: Template, tag: str, pairs: set | None):
    """B2 枚举逐行 ∈ 原件下拉；L1×L2 配对 ∈ 在册。

    变更类型不在本断言判——它由 A2B 单列判（同一缺陷不重复计 FAIL）。

    **R-N7（ADJ-44）在册值豁免**：值 ∈ 下拉 但 ∈ 在册（词典滞后），且该行 L3 的
    在册父级与本行 L1/L2 一致时判豁免、记观察项——禁「以近义值替换下拉外册内值」。
    豁免要成立必须同时满足两条，缺一不可（只满足「值在册」而无 L3 父级背书＝无人证）；
    父级一致性由 A5C 单列全量判，这里只认「该行配对被在册支持」。
    """
    problems, evidence = [], []
    for h in ("*L1数据域", "*L2数据主题"):
        allowed = tpl.enums.get(h)
        if not allowed or h not in book.headers:
            continue
        bad, exempt = [], []
        for r in book.rows:
            v = norm(r.get(h))
            if not v or v in allowed:
                continue
            if _rn7_supported(r, book, pairs):
                exempt.append((r["__row__"], v))
            else:
                bad.append((r["__row__"], v))
        evidence.append(f"{h} 允许 {len(allowed)} 值／越界 {len(bad)}"
                        + (f"／R-N7 在册豁免 {len(exempt)}" if exempt else ""))
        if bad:
            problems.append(f"{h} 越界 {len(bad)} 行：" + "、".join(f"行{a}「{b}」" for a, b in bad[:5]))
        if exempt:
            distinct = sorted({v for _, v in exempt})
            evidence.append("R-N7 观察项（在册配对面成立·原值保真·非 FAIL）："
                            + "、".join(f"「{v}」×{sum(1 for _, x in exempt if x == v)}" for v in distinct[:4])
                            + f"（行 {'/'.join(str(r) for r, _ in exempt[:6])}{'…' if len(exempt) > 6 else ''}）")
    if pairs and "*L1数据域" in book.headers and "*L2数据主题" in book.headers:
        bad = [(r["__row__"], norm(r.get("*L1数据域")), norm(r.get("*L2数据主题"))) for r in book.rows
               if norm(r.get("*L1数据域")) and norm(r.get("*L2数据主题"))
               and (norm(r.get("*L1数据域")), norm(r.get("*L2数据主题"))) not in pairs]
        evidence.append(f"L1×L2 配对 在册 {len(pairs)} 组／违例 {len(bad)}")
        if bad:
            problems.append(f"L1×L2 不配对 {len(bad)} 行：" + "、".join(f"行{a}「{b1}/{b2}」" for a, b1, b2 in bad[:5]))
    result.add("B2", f"{tag} 枚举逐行∈原件下拉清单（禁抽样）＋L1×L2 配对∈在册",
               "越界行数=0（R-N7 在册配对面豁免并记观察项）∧ 不配对行数=0",
               "PASS" if not problems else "FAIL",
               "；".join(evidence) + ("" if not problems else "；✗ " + "；".join(problems)),
               core=False)


def _rn7_supported(row: dict, book: Book, pairs: set | None) -> bool:
    """R-N7 豁免前提（逐字对规则）：值 ∈ 在册 ∧ 其父级配对 ∈ 在册。

    在册集用 「L1×L2 配对表」推出：`l2 ∈ {p[1] for p in pairs}` ∧ `(l1,l2) ∈ pairs`。
    只看「单列 ∈ 下拉」不够——换值求解的特征正是「新值在册、配对也在册，但与 L3 分属两域」；
    那类矛盾由 A5C 全量判，这里只负责「这个跨册值本身是否是合法在册值」。
    """
    if not pairs:
        return False
    h1s, h2s = book.resolve(["*L1数据域"]), book.resolve(["*L2数据主题"])
    if not (h1s and h2s):
        return False
    l1, l2 = norm(row.get(h1s[0])), norm(row.get(h2s[0]))
    if not l1 or not l2:
        return False
    return (l1, l2) in pairs and l2 in {p[1] for p in pairs}


def assert_example_rows(result: Result, book: Book, tag: str):
    """B3 示例行=0。

    R-U5 改断言留痕（2026-11-10·catalog-lead，MUL-137 2.3 批 S9 闸门）：
      ①改前判据：整行单元格拼接后 `re.search(r"示例|demo|test|样例", joined, re.I)`
        —— 子串匹配、**不限列**。
      ②改后判据：只对**名称类列**（表中文名/字段中文名/物理表名/英文名/L3·L4·L5 名称列）
        做**整串等值**匹配示例标记（`示例`/`demo`/`test`/`样例` 及 `<示例>`/`[示例]` 包裹形式），
        不匹配普通业务名里的子串。
      ③原判据为何不成立：子串匹配把合法物理表名 `btc_test_item`、字段英文名
        `test_item_no`／`test_item_name` 判成"示例行"——英语 /test/ 是"检测"的常见词根，
        百丽品质控制域真实存在该命名族。实证：2.3 批 `311777b` 交付件 B3 报 2 行(L3)+8 行(L4L5)，
        逐格复算 **10 处命中全部为 `test` 子串误报、真示例行 0**；
        2.1/2.2 批因表名不含 test 而未暴露（同一脚本对两批均 PASS）。
      ④可用什么反例证伪：造一行 `物理表名=test_item_no`（真业务表）应 PASS；
        造一行 `L3业务对象名称=示例` 或 `物理表名=demo_table` 应 FAIL。
    见 20261109_第2.3批_跨域挂载/审计/B3_断言缺陷修复_MUL137.md
    """
    # 名称类列＝表头含「名称/英文名/表名/字段名」且**不含** 定义/说明/原因/理由/分类。
    # 反例：`L3业务对象定义` 含 "L3" 却是定义列（旧版按 l3 前缀匹配会把它当名称列、把正文判成示例）。
    NAME_TOK = ("名称", "英文名", "中文名", "表名", "字段名")
    NONNAME_TOK = ("定义", "说明", "原因", "理由", "分类", "原则")
    # 示例标记：整串匹配（允许 <示例> / [示例] / 【示例】 包裹）
    EXACT = re.compile(r"^[<\[【(（]?\s*(示例|样例|演示|demo|example|test)\s*[>\]】)）]?$", re.I)
    # 中文名称列的前缀式：示例表 / 示例_xxx / 样例字段（"示例"不是正常业务名开头）
    PREFIX_CN = re.compile(r"^[<\[【(（]?\s*(示例|样例|演示)\s*([_\-\s]|[一-龥])", re.I)
    # 英文名称列的 demo/example 前缀式（"test_" 不适用：英语 test- 是"检测"常见词根，
    # 百丽品质控制域实证存在 btc_test_item / test_item_no 等真实业务名）
    PREFIX_EN = re.compile(r"^[<\[【(（]?\s*(demo|example)\s*[_\-\s]", re.I)
    EN_NAME_HINT = ("英文名", "英文名称", "english", "en_name", "表名", "字段名")
    hits = []
    for r in book.rows:
        for k, v in r.items():
            if k == "__row__":
                continue
            key = norm(k).lower()
            if not any(tok in key for tok in NAME_TOK):
                continue
            if any(tok in key for tok in NONNAME_TOK):
                continue
            s = norm(v)
            if not s:
                continue
            is_en = any(tok in key for tok in EN_NAME_HINT)
            if EXACT.match(s):
                hits.append(r["__row__"]); break
            if is_en and PREFIX_EN.match(s):
                hits.append(r["__row__"]); break
            if not is_en and PREFIX_CN.match(s):
                hits.append(r["__row__"]); break
    result.add("B3", f"{tag} 示例行清零", "名称类列的整串不得为示例标记（示例/样例/demo/test/example）",
               "PASS" if not hits else "FAIL",
               f"命中行 {len(hits)}" + (f"：{'/'.join(map(str, hits[:8]))}" if hits else "（零命中）"), core=False)


def assert_serial(result: Result, book: Book, tag: str):
    """B4 序号连续唯一（仅 L4L5；L3 模板原件本就无 *序号 列）。"""
    if "*序号" not in book.headers:
        result.add("B4", f"{tag} 序号自 1 连续递增、全表不重号",
                   "存在 *序号 列（L3 模板原件无此列→不适用）",
                   "不适用", f"本模板无 *序号 列（原件同名 sheet 亦无）——不适用，非 FAIL", core=False)
        return
    seq, bad = [], []
    for r in book.rows:
        n = to_int(r.get("*序号"))
        if n is None:
            bad.append(f"行{r['__row__']} 非整数「{norm(r.get('*序号'))}」")
        else:
            seq.append((r["__row__"], n))
    nums = [n for _, n in seq]
    dup = sorted({x for x in nums if nums.count(x) > 1})
    if dup:
        bad.append(f"重号 {dup[:5]}")
    if nums and nums != list(range(1, len(nums) + 1)):
        bad.append(f"非 1..{len(nums)} 连续（首={nums[0]} 末={nums[-1]}）")
    result.add("B4", f"{tag} 序号自 1 连续递增、全表不重号", "序号序列 == 1..N",
               "PASS" if not bad else "FAIL",
               f"数据行 {len(book.rows)}；序号 {len(nums)} 个" + ("" if not bad else "；✗ " + "；".join(bad[:5])),
               core=False)


def assert_type_literal(result: Result, book: Book, tpl: Template, tag: str):
    """A2B 变更类型必须逐字取原件下拉值（防「新增L4」类词序颠倒写法蒙混）。"""
    h = "*变更类型"
    if h not in book.headers:
        result.add("A2B", f"{tag} 变更类型取字规范", "存在 *变更类型 列", "FAIL", "缺 *变更类型 列")
        return
    allowed = tpl.enums.get(h, [])
    bad = [(r["__row__"], norm(r.get(h))) for r in book.rows
           if norm(r.get(h)) and norm(r.get(h)) not in allowed]
    distinct = sorted({v for _, v in bad})
    result.add("A2B", f"{tag} 变更类型逐字∈原件下拉（禁词序颠倒/括注变体）",
               f"值 ∈ {allowed}",
               "PASS" if not bad else "FAIL",
               f"越界 {len(bad)} 行；非原件写法 {len(distinct)} 种："
               + ("、".join(f"「{v}」×{sum(1 for _, x in bad if x == v)}" for v in distinct[:5]) if distinct else "无")
               + (f"（行号 {'/'.join(str(r) for r, _ in bad[:8])}）" if bad else ""))


# ---------------------------------------------------------------- 装载与发现

def discover(folder: Path):
    """发现交付件：L3 一件；L4L5 **多卷全收**（卷1/卷2…）。

    旧实现 `l4 = l4 or p` 只认第一件，卷2 被静默丢弃——3.5 小时跑批里
    「卷2 322 行从未进入任何断言」却每轮都报 PASS，是本类闸门最坏的失效形态：
    覆盖面缺一半而绿灯照旧。交付件按文件名排序，保证复跑顺序确定。
    """
    l3 = None
    l4s: list[Path] = []
    deprecated = []
    for p in sorted(folder.glob("*.xlsx")):
        if p.name.startswith("~$"):
            continue
        n = p.name
        if "L4L5变更申请" in n:
            l4s.append(p)
        elif "L3变更申请" in n:
            l3 = l3 or p
        elif any(k in n for k in DEPRECATED_MARKERS):
            deprecated.append(p)
    return l3, l4s, deprecated


def load_register(path: Path):
    """在册名集（L3/L4/L5）与 L1×L2 配对集。"""
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb[wb.sheetnames[0]]
    names, pairs = set(), set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = norm(row[0]) if len(row) > 0 else ""
        l4 = norm(row[1]) if len(row) > 1 else ""
        l5 = norm(row[3]) if len(row) > 3 else ""
        if l4:
            names.add(l4)
        if l5:
            names.add(l5)
        if d:
            seg = [x for x in d.split("/") if x]
            if len(seg) >= 3:
                names.add(seg[2])
                pairs.add((seg[1], seg[2]))
    wb.close()
    return names, pairs


def load_auth_l3(path: Path) -> set[str]:
    """权威 L3 源快照（业务对象20261105.xlsx，`*L3`＝第 7 列）→ 在册名集补源。

    业务目录.xlsx 是**派生目录**，部分在册 L3 名（如「商品（电商）」）只在权威源。
    口径与 S8 填写件同源（lead 03:15 钉死：L3 取第 7 列，非路径段）。
    """
    return set(load_auth_l3_map(path))


def load_auth_l3_map(path: Path) -> dict[str, tuple[str, str]]:
    """权威 L3 源 → {L3: (L1, L2)}（第 1／3／7 列，ADJ-44 行 116-120 口径）。

    A5C 需要的是**父级**而非仅名字：只看单列枚举是否在册，抓不到「L2 与 L3 分属两域」
    这类跨列矛盾（MUL-208 换值即此形态）。
    """
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb[wb.sheetnames[0]]
    out: dict[str, tuple[str, str]] = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 6 and row[6] and str(row[6]).strip():
            out.setdefault(norm(str(row[6]).strip()),
                           (norm(row[0]) if len(row) > 0 else "", norm(row[2]) if len(row) > 2 else ""))
    wb.close()
    return out


def _abort_with_evidence(args, root: Path, reason: str) -> int:
    """开检前就失败时，仍落一条证据（可审计），退出码恒 2（阻断）。

    这类失败不可能给 PASS，故安全；但「零证据的阻断」事后无法回溯，一并留痕。
    """
    res = Result()
    res.add("A0", "开检前置：模板原件可读", "原件目录存在且可解析", "未执行", reason)
    emit(res, args, root)
    return 2


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="S9 两模板结构断言（MUL-163 P0）")
    ap.add_argument("--l3", help="《业务目录L3变更申请》交付件 xlsx")
    ap.add_argument("--l4l5", action="append",
                    help="《业务目录L4L5变更申请》交付件 xlsx（可重复：分卷交付须逐卷给齐）")
    ap.add_argument("--dir", help="交付目录（自动发现两件；四/五件不作通过依据）")
    ap.add_argument("--template-dir", help="官方模板原件目录（默认 04_知识/官方模板原件）")
    ap.add_argument("--register", default="__auto__", help="在册目录快照 xlsx（用于 R-N5 豁免与 L1×L2 配对）；--no-register 关闭")
    ap.add_argument("--no-register", action="store_true")
    ap.add_argument("--register-l3", default="__auto__",
                    help="权威 L3 源 xlsx（*L3＝第7列；补入在册名集供 R-N5/R-N6① 豁免）；默认自动发现 04_知识/平台四目录/业务对象20261105.xlsx")
    ap.add_argument("--s7", help="上游挂接方案 csv（L4 键集对账）")
    ap.add_argument("--s7-table-col", default="物理表（表名@库）")
    ap.add_argument("--s7-status-col", default="存量状态")
    ap.add_argument("--s7-status-values", default="新建,随主表（不立实体）")
    ap.add_argument("--s7-l4-col", default="L4逻辑实体",
                    help="S7 的 L4 列名（用于扣掉「已在册 L4 复用」的表，那些表不出 L4新增行）")
    ap.add_argument("--s5", action="append",
                    help="上游属性级归属明细 csv（L5 键集对账；可重复，分卷对账源须逐卷给齐）")
    ap.add_argument("--s5-field-col", default="字段英文名")
    ap.add_argument("--s5-status-col", default="归属判定")
    ap.add_argument("--s5-status-values", default="新建,扩展")
    ap.add_argument("--s5-role", default="业务属性", help="L5 只对账该属性角色（空串=不过滤）")
    ap.add_argument("--suspend", help="暂缓清单 csv（交付⊎暂缓==源集）")
    ap.add_argument("--expect-l4", type=int, help="L4 行数期望（无上游 csv 时的计数法）")
    ap.add_argument("--expect-l5", type=int, help="L5 行数期望（无上游 csv 时的计数法）")
    ap.add_argument("--no-extra", action="store_true", help="关闭增补断言 B1-B4")
    ap.add_argument("--csv-out", default=None, help="断言输出 csv 路径")
    ap.add_argument("--md-out", default=None, help="报告 md 路径")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    root = find_repo_root(Path(__file__).resolve())
    tdir = Path(args.template_dir) if args.template_dir else root / "04_知识" / "官方模板原件"
    if not tdir.is_dir():
        print(f"[未执行完] 模板原件目录不存在：{tdir}", file=sys.stderr)
        return _abort_with_evidence(args, root, f"模板原件目录不存在：{tdir}")

    try:
        tpl3 = Template(tdir / "业务目录L3变更申请模版.xlsx")
        tpl4 = Template(tdir / "业务目录L4L5变更申请模版.xlsx")
    except Exception as e:  # noqa: BLE001
        print(f"[未执行完] 读取模板原件失败：{e}", file=sys.stderr)
        return _abort_with_evidence(args, root, f"读取模板原件失败：{e}")

    l3_path = Path(args.l3) if args.l3 else None
    l4_paths: list[Path] = [Path(x) for x in args.l4l5] if args.l4l5 else []
    scan_dir = Path(args.dir) if args.dir else None
    deprecated = []
    if args.dir:
        d3, d4s, deprecated = discover(Path(args.dir))
        l3_path = l3_path or d3
        l4_paths = l4_paths or d4s

    book3 = None
    if l3_path and l3_path.exists():
        book3 = Book(l3_path).bind(tpl3.sheet)
    books4 = [Book(p).bind(tpl4.sheet) for p in l4_paths if p.exists()]
    book4 = books4[0] if books4 else None

    result = Result()
    assert_pair(result, book3, book4, tpl3, tpl4, scan_dir, len(books4))

    if book3 is None or book4 is None:
        # 两件不齐：后续断言无法执行，按未执行完退出（不是 PASS）
        result.add("A2", "必填非空", "—", "未执行", "两件不齐，基线断言未执行")
        result.add("A3", "容量 499", "—", "未执行", "两件不齐")
        result.add("A4", "R-N5 字符集", "—", "未执行", "两件不齐")
        result.add("A5", "名称纯度", "—", "未执行", "两件不齐")
        result.add("A6", "行数对账", "—", "未执行", "两件不齐")
        emit(result, args, root)
        return 2   # 两件不齐＝未执行完（exit 2，一律按阻断；不作通过依据）

    register, pairs = None, None
    l3_map = None
    reg_path = None
    if not args.no_register:
        if args.register and args.register != "__auto__":
            reg_path = Path(args.register)
        else:
            cand = root / "04_知识" / "平台四目录" / "业务目录.xlsx"
            reg_path = cand if cand.exists() else None
    if reg_path and reg_path.exists():
        register, pairs = load_register(reg_path)
        l3_path_reg = Path(args.register_l3) if args.register_l3 != "__auto__" \
            else root / "04_知识" / "平台四目录" / "业务对象20261105.xlsx"
        if l3_path_reg.exists():
            l3_map = load_auth_l3_map(l3_path_reg)
            register = register | set(l3_map)
            if not args.quiet:
                print(f"在册名集补源（权威 L3）：{l3_path_reg}（{len(l3_map)} 条 L3→L1/L2）")

    for tag, book, tpl in [("L3", book3, tpl3)] + [(f"L4L5·{b.path.stem.split('_')[-1]}", b, tpl4)
                                                   for b in books4]:
        assert_required(result, book, tpl, tag)
        assert_type_literal(result, book, tpl, tag)
        assert_capacity(result, book, tpl, tag)
        assert_charset(result, book, tag, register)
        assert_purity(result, book, tag, register)

    assert_recon(result, book3, book4, args, books4, register)
    assert_unique(result, books4)
    assert_cross_col(result, books4, l3_map)

    if not args.no_extra:
        for tag, book, tpl in [("L3", book3, tpl3)] + [(f"L4L5·{b.path.stem.split('_')[-1]}", b, tpl4)
                                                       for b in books4]:
            assert_cond(result, book, tpl, tag)
            assert_enum(result, book, tpl, tag, pairs)
            assert_example_rows(result, book, tag)
            assert_serial(result, book, tag)

    return emit(result, args, root, reg_path)


def emit(result: Result, args, root: Path, reg_path=None) -> int:
    """落盘断言输出并打印结论。返回**闸门应使用的退出码**。

    落盘纪律（MUL-163 M6）：**默认不写仓库**。
      - 给了 `--csv-out` → 写到该路径；
      - 没给 → 只打印，不落盘（stderr 告警）。
    `--md-out` 同理。
    先前的默认值是「写回仓库固定文件名」，形状与自证件返库同一类；且 `root` 在
    仓库外会退化成**脚本文件自身路径**，拼出的 `…/S9.py/03_审计/x.csv` 永不可写，
    于是静默不落盘却照常 exit 0 PASS——门禁出结论、证据却是空的（最坏形态）。
    故：**证据没写成 = 未开检**，退出码强制 2，不允许以 PASS 收场。
    """
    v = result.verdict()
    wrote, problems = [], []

    def _dump_csv(path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "结论", "实测", "核心"])
            w.writeheader()
            w.writerows(result.rows)

    if args.csv_out:
        csv_out = Path(args.csv_out)
        try:
            _dump_csv(csv_out)
            wrote.append(csv_out)
        except OSError as e:
            problems.append(f"--csv-out 写入失败：{csv_out}（{e}）")
    else:
        csv_out = None
        problems.append("未提供 --csv-out：断言输出**不落盘**（防返库的默认行为），本次不产出证据文件")

    md_out = None
    if args.md_out:
        md_out = Path(args.md_out)

    if not args.quiet:
        print(f"{'编号':<5}{'结论':<7}{'核心':<5}断言")
        for r in result.rows:
            print(f"{r['编号']:<5}{r['结论']:<7}{r['核心']:<5}{r['断言'][:44]}")
            if r["结论"] != "PASS":
                print(f"      ✗ {r['实测'][:180]}")
        print(f"\n断言 {len(result.rows)} 条：真检 {len(result.checked)}"
              f"（PASS {len(result.passed)}／FAIL {len(result.failed)}）"
              f"｜不适用 {len(result.na)}（不计入 PASS）｜未执行 {len(result.unexecuted)}  →  {v}")
        if result.na:
            print("  不适用：" + "、".join(f"{r['编号']}" for r in result.na))
        if reg_path:
            print(f"在册快照：{reg_path}")
        print(f"断言输出：{csv_out if csv_out else '（未落盘：需 --csv-out）'}")

    if md_out is not None:
        lines = ["# S9 两模板结构断言 · 运行报告", "",
                 f"- 结论：**{v}**",
                 f"- 断言 {len(result.rows)} 条：真检 {len(result.checked)}"
                 f"（PASS {len(result.passed)}／FAIL {len(result.failed)}）"
                 f"｜不适用 {len(result.na)}｜未执行 {len(result.unexecuted)}", "",
                 "> 「不适用」＝该断言的适用集为空（如 L3 模板无 L4 名称列、无 *序号 列、"
                 "受检位 0），**不计入 PASS**；与「未执行」（缺基准）分开单列。", "",
                 "| 编号 | 类型 | 结论 | 断言 | 实测 |", "|---|---|---|---|---|"]
        for r in result.rows:
            lines.append(f"| {r['编号']} | {r['核心']} | {r['结论']} | {r['断言']} | {r['实测'][:160]} |")
        try:
            md_out.parent.mkdir(parents=True, exist_ok=True)
            md_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
            wrote.append(md_out)
        except OSError as e:
            problems.append(f"--md-out 写入失败：{md_out}（{e}）")

    # ---- 落盘回执与结论 ----
    for w in wrote:
        print(f"证据已落盘：{w}", file=sys.stderr if args.quiet else sys.stdout)
    if problems:
        for msg in problems:
            print(f"[证据告警] {msg}", file=sys.stderr)
    # 证据没落成，就不能以 PASS 收场：门禁出结论而证据为空，等于未开检。
    if not wrote:
        print("[未开检] 本次未产出任何证据文件，结论不作数（退出码 2）", file=sys.stderr)
        return 2
    return 0 if v == "PASS" else (1 if v == "FAIL" else 2)


if __name__ == "__main__":
    sys.exit(main())
