#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""keytool.py — 环节间键索引共用库（契约 v1.0）

用途：把九环节产物的「键元组 → 行位置」映射固化为可复跑的索引件，
供 build_key_index.py（建索引）/ slice_read.py（按键取片）/ 断言脚本共用。

设计要点（与 产物/01_环节间键索引交接契约_v1.md 一一对应）：
- 键元组按「角色名」组织（db/table/field/datasource/bi/object/candidate/l1..l5/…），
  不同环节只声明自己产物的键角色，不共享脆弱的位置语义。
- 一个产物可挂多个命名索引（主键索引＋外键索引），例如环节5 同时有「BI簇」与「物理表」两个索引。
- 多值单元格（`5表：a@x、b@y`）在建索引时展开为多条 key→同一行，展开数须与声明数一致。
- 复合单元格两种风格并存（`表@库` 与 `库.表`），由 composite_styles 统一解析——这是实测口径漂移点。
- 行位置：CSV=文件行号（表头=1）；XLSX=工作表行号（1基）；MD=文件行号。
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
from pathlib import Path

CONTRACT_VERSION = "v1.0"
BUILDER_VERSION = "keytool/1.0"
KEY_SEP = "\x1f"
DISPLAY_SEP = " | "
NULL_TOKEN = "<NULL>"

THIS_DIR = Path(__file__).resolve().parent
REPO = THIS_DIR.parents[1]
DEFAULT_SPEC = THIS_DIR.parent / "产物" / "key_spec_v1.json"
INDEX_DIR = THIS_DIR / "索引"

# 多值单元格分隔符实测集合：挂载域用「、」，财务域混用「；」，半角 ; 与 ， 一并兜底
DEFAULT_MULTI_DELIMS = ["、", "；", ";", "，", ","]
# 多值单元格数量前缀实测：`5表：a@x、b@y`
MULTI_PREFIX_RE = re.compile(r"^\s*\d+\s*表\s*[：:]\s*")


# ---------------------------------------------------------------- spec

def load_spec(path=None) -> dict:
    p = Path(path) if path else DEFAULT_SPEC
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def artifacts(spec: dict, only: str | None = None) -> list[dict]:
    items = spec["artifacts"]
    if only:
        items = [a for a in items if a["id"] == only or a["path"] == only]
    return items


def artifact_by_id(spec: dict, aid: str) -> dict:
    for a in spec["artifacts"]:
        if a["id"] == aid:
            return a
    raise KeyError(f"spec 未登记产物：{aid}")


# ---------------------------------------------------------------- values

def norm_cell(v) -> str:
    if v is None:
        return ""
    s = str(v)
    return re.sub(r"\s+", " ", s).strip()


def split_multi(raw: str, delims=None) -> list[str]:
    """按实测分隔符集合切分多值单元格；兼容数量前缀。"""
    s = norm_cell(raw)
    if not s:
        return []
    s = MULTI_PREFIX_RE.sub("", s)
    delims = delims or DEFAULT_MULTI_DELIMS
    # 先按所有分隔符统一切换到「、」再切，避免顺序歧义
    for d in delims:
        if d != "、":
            s = s.replace(d, "、")
    return [x.strip() for x in s.split("、") if x.strip()]


def parse_composite(raw: str, style: str, styles: dict) -> dict:
    """复合单元格 → 角色字典。解析失败返回 {'_error': 原值}。"""
    s = norm_cell(raw)
    cfg = styles[style]
    sep = cfg["sep"]
    parts = cfg["parts"]
    from_right = cfg.get("from", "left") == "right"
    if sep not in s:
        return {"_error": s}
    chunks = s.rsplit(sep, 1) if from_right else s.split(sep, 1)
    if len(chunks) != len(parts):
        return {"_error": s}
    return {role: chunk.strip() for role, chunk in zip(parts, chunks)}


def role_values(row: dict, idx_spec: dict, styles: dict, allow_null: tuple = ()) -> list[dict]:
    """把一行的单元格展开成若干「角色→值」字典（多值列做笛卡尔展开）。"""
    base: dict = {}
    multi_groups: list[list[dict]] = []
    for colspec in idx_spec["columns"]:
        raw = row.get(colspec["col"], "")
        comp = colspec.get("composite")
        multis = colspec.get("multi")
        if multis:
            items = split_multi(raw, multis.get("delimiters"))
            if not items:
                return []
            parsed = []
            for it in items:
                p = parse_composite(it, comp["style"], styles) if comp else {colspec["roles"][0]: it}
                parsed.append(p)
            multi_groups.append(parsed)
        else:
            v = norm_cell(raw)
            if not v:
                if set(colspec["roles"]) <= set(allow_null):
                    base.update({r: NULL_TOKEN for r in colspec["roles"]})
                    continue
                return []
            base.update(parse_composite(v, comp["style"], styles) if comp else {colspec["roles"][0]: v})
    combos = [base]
    for group in multi_groups:
        combos = [{**c, **g} for c in combos for g in group]
    return combos


def key_tuple(combo: dict, key_roles: list[str], allow_null: tuple = ()) -> tuple | None:
    """键元组。allow_null 中的角色缺失时以哨兵 <NULL> 占位（键降级但仍可取），
    其余角色缺失即判空键（按 null_policy 处理）。"""
    vals = []
    for r in key_roles:
        v = combo.get(r)
        if v is None or str(v).strip() == "":
            if r in allow_null:
                vals.append(NULL_TOKEN)
                continue
            return None
        vals.append(str(v).strip())
    return tuple(vals)


def key_str(t: tuple) -> str:
    return KEY_SEP.join(t)


def key_display(t: tuple) -> str:
    return DISPLAY_SEP.join(t)


def key_hash(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def parse_user_key(text: str, key_roles: list[str]) -> str:
    """用户输入键（display 形式或单分量原值）→ 内部键串。"""
    s = text.strip()
    if DISPLAY_SEP in s:
        parts = [p.strip() for p in s.split(DISPLAY_SEP)]
    elif "|" in s:
        parts = [p.strip() for p in s.split("|")]
    else:
        parts = [s]
    if len(parts) == 1 and len(key_roles) > 1:
        # 允许用户只给一个分量（如单列索引）
        return key_str(tuple(parts))
    if len(parts) != len(key_roles):
        raise ValueError(f"键分量数 {len(parts)} ≠ 键角色数 {len(key_roles)}（{key_roles}）：{text!r}")
    return key_str(tuple(parts))


# ---------------------------------------------------------------- readers

def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _buffer_rows(gen, n=12):
    buf = []
    for item in gen:
        buf.append(item)
        if len(buf) >= n:
            break
    return buf


def _csv_gen(path: Path, encoding: str):
    with open(path, encoding=encoding, newline="") as f:
        for line_no, cells in enumerate(csv.reader(f), start=1):
            yield line_no, cells


def _xlsx_gen(path: Path, sheet: str):
    import openpyxl  # 延迟导入：仅 xlsx 产物需要

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[sheet]
        for row_no, cells in enumerate(ws.iter_rows(values_only=True), start=1):
            yield row_no, list(cells)
    finally:
        wb.close()


def _md_gen(path: Path):
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            yield line_no, line


def _md_table_gen(path: Path, header_signature: list[str]):
    """只产出「表头包含全部签名列」的那张 markdown 表的数据行。"""
    started = False
    header: list[str] = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            s = line.strip()
            is_table = s.startswith("|") and s.endswith("|")
            if not started:
                if not is_table:
                    continue
                cells = _split_md(s)
                if all(any(c == sig for c in cells) for sig in header_signature):
                    started, header = True, cells
                continue
            if not is_table:
                break
            cells = _split_md(s)
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue  # 分隔行
            yield line_no, cells
    if not started:
        raise ValueError(f"未找到签名表头 {header_signature}：{path}")


def _split_md(line: str) -> list[str]:
    body = line.strip().strip("|")
    return [c.strip().replace("\\|", "|") for c in body.split("|")]


def detect_header(buffered, signature: list[str]) -> tuple[int, list[str]]:
    """在缓冲行中找表头行：签名列全部命中，取最早；找不到即报错（禁静默降级）。"""
    for row_no, cells in buffered:
        names = [norm_cell(c) for c in cells]
        if all(sig in names for sig in signature):
            return row_no, names
    raise ValueError(f"表头签名未命中：{signature}；前若干行={[c[:6] for _, c in buffered]}")


def open_artifact(art: dict, index_spec: dict):
    """返回 (rows_iter, header_row, header_cells)。

    rows_iter 产出 (row_no, dict[列名→值])，已剔除表头行、空行、分隔行。
    """
    path = REPO / art["path"]
    fmt = art["format"]
    sheet = index_spec.get("sheet")
    sig = index_spec.get("signature") or [c["col"] for c in index_spec["columns"]]
    if fmt == "csv":
        enc = art.get("encoding", "utf-8-sig")
        gen = _csv_gen(path, enc)
        buffered = _buffer_rows(gen)
        header_row, header = (art["header_row"], [norm_cell(c) for c in dict(buffered)[art["header_row"]]]) \
            if art.get("header_row") else detect_header(buffered, sig)
        if norm_cell(header[0]).startswith("﻿"):
            header[0] = header[0].lstrip("﻿")

        def rows():
            for row_no, cells in _csv_gen(path, enc):
                if row_no <= header_row:
                    continue
                yield row_no, _map_row(header, cells)
    elif fmt == "xlsx":
        gen = _xlsx_gen(path, sheet)
        buffered = _buffer_rows(gen)
        if art.get("header_row") and sheet in art["header_row"]:
            header_row = art["header_row"][sheet]
            header = [norm_cell(c) for c in dict(buffered)[header_row]]
        else:
            header_row, header = detect_header(buffered, sig)

        def rows():
            for row_no, cells in _xlsx_gen(path, sheet):
                if row_no <= header_row:
                    continue
                if all(c is None or norm_cell(c) == "" for c in cells):
                    continue
                yield row_no, _map_row(header, cells)
    elif fmt == "md":
        header_row = None
        # 用第一张命中签名的表：先探测表头行（供 build 记录），数据行由 _md_table_gen 产出
        with open(path, encoding="utf-8") as f:
            for line_no, line in enumerate(f, start=1):
                s = line.strip()
                if s.startswith("|") and s.endswith("|"):
                    cells = _split_md(s)
                    if all(any(c == sig_col for c in cells) for sig_col in sig):
                        header_row, header = line_no, cells
                        break
        if header_row is None:
            raise ValueError(f"md 表头签名未命中：{sig}")

        def rows():
            for row_no, cells in _md_table_gen(path, sig):
                yield row_no, _map_row(header, cells)
    else:
        raise ValueError(f"不支持的格式：{fmt}")
    return rows(), header_row, header


def _map_row(header: list[str], cells) -> dict:
    d = {}
    for i, name in enumerate(header):
        if not name:
            continue
        d[name] = cells[i] if i < len(cells) else None
    return d


def artifact_md5(art: dict) -> str:
    return file_md5(REPO / art["path"])


# ---------------------------------------------------------------- build

def build_index(art: dict, idx_spec: dict, spec: dict, out_dir: Path | None = None) -> dict:
    out_dir = Path(out_dir) if out_dir else INDEX_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    styles = spec["composite_styles"]
    roles = idx_spec["key_roles"]
    rows, header_row, header = open_artifact(art, idx_spec)

    counters: dict[str, int] = {}
    lines = []
    n_rows = n_emitted = n_empty = n_parse_err = n_multi_mismatch = 0
    n_empty_documented = 0
    null_policy = idx_spec.get("null_policy") or {}
    ev_col = null_policy.get("evidence_col")
    marker = null_policy.get("marker")
    allow_null = tuple(null_policy.get("allow_null_roles") or ())
    mode = null_policy.get("mode", "reject")
    n_degraded = 0
    n_keyed_rows = 0
    multi_declared = 0
    for row_no, row in rows:
        n_rows += 1
        combos = role_values(row, idx_spec, styles, allow_null)
        if any(c.get("multi") for c in idx_spec["columns"]):
            # 声明数量 vs 实际展开数量核对（多值列口径漂移的机械防线）
            for c in idx_spec["columns"]:
                if not c.get("multi"):
                    continue
                declared = row.get(c["col"])
                m = re.match(r"^\s*(\d+)\s*表\s*[：:]", norm_cell(declared))
                if m:
                    multi_declared += 1
                    if int(m.group(1)) != len(split_multi(declared, c["multi"].get("delimiters"))):
                        n_multi_mismatch += 1
        if not combos:
            n_empty += 1
            if ev_col and marker and marker in norm_cell(row.get(ev_col)):
                n_empty_documented += 1
            continue
        row_keyed = False
        for combo in combos:
            if any(k.startswith("_error") for k in combo):
                n_parse_err += 1
                continue
            t = key_tuple(combo, roles, allow_null)
            if t is None:
                n_empty += 1
                if ev_col and marker and marker in norm_cell(row.get(ev_col)):
                    n_empty_documented += 1
                continue
            if allow_null and any(x == NULL_TOKEN for x in t):
                n_degraded += 1
            ks = key_str(t)
            occ = counters.get(ks, 0)
            counters[ks] = occ + 1
            n_emitted += 1
            row_keyed = True
            lines.append({"k": key_display(t), "h": key_hash(ks), "o": occ, "s": idx_spec.get("sheet"), "r": row_no})
        if row_keyed:
            n_keyed_rows += 1

    meta = {
        "contract_version": CONTRACT_VERSION,
        "builder": BUILDER_VERSION,
        "artifact_id": art["id"],
        "stage": art.get("stage"),
        "domain": art.get("domain"),
        "index_name": idx_spec["name"],
        "grain": idx_spec["grain"],
        "path": art["path"],
        "format": art["format"],
        "sheet": idx_spec.get("sheet"),
        "header_row": header_row,
        "header": header,
        "key_roles": roles,
        "key_columns": [c["col"] for c in idx_spec["columns"]],
        "rows": n_rows,
        "keyed_rows": n_keyed_rows,
        "locators": n_emitted,
        "keys": len(counters),
        "max_occurrence": max(counters.values()) if counters else 0,
        "empty_key_rows": n_empty,
        "empty_key_documented": n_empty_documented,
        "empty_key_undocumented": n_empty - n_empty_documented,
        "degraded_key_rows": n_degraded,
        "null_policy_mode": mode,
        "parse_errors": n_parse_err,
        "multi_declared_cells": multi_declared,
        "multi_count_mismatch": n_multi_mismatch,
        "md5": artifact_md5(art),
        "size": (REPO / art["path"]).stat().st_size,
    }
    stem = f"{_safe(art['id'])}__{idx_spec['name']}"
    idx_path = out_dir / f"{stem}.idx.jsonl.gz"
    # mtime=0：gzip 头不写时间戳，保证同一输入重建出字节相同的索引件（md5 可复核）
    import io
    with open(idx_path, "wb") as raw, \
            gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=9, mtime=0) as gz, \
            io.TextIOWrapper(gz, encoding="utf-8", newline="\n") as f:
        for obj in lines:
            f.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
    meta["index_file"] = str(idx_path.relative_to(THIS_DIR.parent))
    meta["index_md5"] = file_md5(idx_path)
    meta_path = out_dir / f"{stem}.meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["_meta_path"] = str(meta_path)
    return meta


def _safe(s: str) -> str:
    return re.sub(r"[^\w一-鿿.@-]+", "_", s)


# ---------------------------------------------------------------- read

class IndexReader:
    """一次载入索引件（脚本内存，不占 agent 上下文），按键取行位置。"""

    def __init__(self, meta_path: Path | str):
        self.meta_path = Path(meta_path)
        self.meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
        self.by_hash: dict[str, list[dict]] = {}
        self.display: dict[str, str] = {}
        with gzip.open(THIS_DIR.parent / self.meta["index_file"], "rt", encoding="utf-8") as f:
            for line in f:
                o = json.loads(line)
                self.by_hash.setdefault(o["h"], []).append({"o": o["o"], "s": o["s"], "r": o["r"]})
                self.display.setdefault(o["h"], o["k"])

    @property
    def key_roles(self) -> list[str]:
        return self.meta["key_roles"]

    def find(self, text_key: str) -> list[dict]:
        ks = parse_user_key(text_key, self.key_roles)
        return self.by_hash.get(key_hash(ks), [])

    def all_hashes(self) -> list[str]:
        return list(self.by_hash.keys())

    def locator_count(self) -> int:
        return sum(len(v) for v in self.by_hash.values())


def meta_paths(index_dir: Path | None = None) -> list[Path]:
    d = Path(index_dir) if index_dir else INDEX_DIR
    return sorted(d.glob("*.meta.json"))


def slice_rows(art: dict, index_spec: dict, locators: list[dict], cols: list[str] | None = None,
               limit: int = 50):
    """按行位置回读原始产物，返回 (rows, truncated)。"""
    want: dict[str, set[int]] = {}
    for loc in locators:
        want.setdefault(loc["s"] or "", set()).add(loc["r"])
    out = []
    truncated = False
    # 复用 open_artifact 的读法：md 无 sheet 概念
    if art["format"] == "md":
        iter_specs = [index_spec]
    else:
        iter_specs = [index_spec]
    for isp in iter_specs:
        rows, header_row, header = open_artifact(art, isp)
        sheet_key = isp.get("sheet") or ""
        rows_wanted = want.get(sheet_key, set())
        if not rows_wanted:
            continue
        for row_no, row in rows:
            if row_no not in rows_wanted:
                continue
            if limit and len(out) >= limit:
                truncated = True
                break
            if cols:
                d = {c: row.get(c) for c in cols}
                d["_row"] = row_no
                d["_sheet"] = isp.get("sheet")
            else:
                d = dict(row)
                d["_row"] = row_no
                d["_sheet"] = isp.get("sheet")
            out.append(d)
    return out, truncated


def coverage(upstream: IndexReader, downstream: IndexReader) -> dict:
    """上游键全集对下游的覆盖率（键集合层面，不比对行内容）。"""
    up = set(upstream.by_hash)
    down = set(downstream.by_hash)
    missing = sorted(up - down)
    return {
        "upstream_keys": len(up),
        "downstream_keys": len(down),
        "covered": len(up & down),
        "missing": len(missing),
        "missing_samples": [upstream.display.get(h, h) for h in missing[:5]],
    }
