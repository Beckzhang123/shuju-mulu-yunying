#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slice_read.py — 按键取片读取器（契约 v1.0 · E10 受控读取唯一入口）

用法：
  # 单键
  python3 审计/slice_read.py --artifact 环节8@数据目录挂载 --index-name auto \
      --key "Honghu | Ck_Kuc_Area_Pd_List_Yc | dct_电商系统部_10_242_1_3_p1433_honghu"
  # 批键（每行一个键，display 形式或单分量原值）
  python3 审计/slice_read.py --artifact 环节7@数据目录挂载 --index-name candidate --keys-file keys.txt
  # 只看索引摘要（不读产物）
  python3 审计/slice_read.py --artifact 环节7@数据目录挂载 --index-name field --stats

退出码：0=全部命中；2=有键未命中（stderr 打 MISSING 行，stdout 仍输出已命中行）。
红线：--limit 默认 50、硬上限 500；超限即截断并在 stderr 声明（禁止把整表灌入上下文）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keytool as K

HARD_LIMIT = 500


def resolve_meta(spec: dict, artifact_id: str, index_name: str) -> Path:
    art = K.artifact_by_id(spec, artifact_id)
    p = K.INDEX_DIR / f"{K._safe(art['id'])}__{index_name}.meta.json"
    if not p.exists():
        raise SystemExit(f"索引件不存在：{p.name}；先跑 审计/build_key_index.py --only {artifact_id}")
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", help="产物 id（key_spec 登记名）")
    ap.add_argument("--index-name", default="field")
    ap.add_argument("--meta", help="直接指定 .meta.json 路径（优先于 --artifact）")
    ap.add_argument("--key", action="append", default=[], help="可重复")
    ap.add_argument("--keys-file")
    ap.add_argument("--cols", help="逗号分隔的输出列；默认全列")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--format", choices=["csv", "jsonl", "table"], default="csv")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args(argv)

    spec = K.load_spec()
    meta_path = Path(args.meta) if args.meta else resolve_meta(spec, args.artifact, args.index_name)
    reader = K.IndexReader(meta_path)
    meta = reader.meta

    if args.stats:
        print(json.dumps({k: meta[k] for k in ("artifact_id", "index_name", "grain", "rows", "keys",
                                               "locators", "max_occurrence", "empty_key_rows",
                                               "empty_key_documented", "degraded_key_rows",
                                               "parse_errors", "multi_count_mismatch",
                                               "path", "md5", "header_row", "key_roles", "key_columns")},
                         ensure_ascii=False, indent=1))
        return 0

    keys = list(args.key)
    if args.keys_file:
        keys += [l.strip() for l in Path(args.keys_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not keys:
        ap.error("至少给一个 --key 或 --keys-file（只读摘要请用 --stats）")

    limit = max(1, min(args.limit, HARD_LIMIT))
    art = K.artifact_by_id(spec, meta["artifact_id"])
    idx_spec = [i for i in art["indexes"] if i["name"] == meta["index_name"]][0]

    locators, found, missing = [], [], []
    for k in keys:
        hits = reader.find(k)
        (locators.extend(hits) if hits else missing.append(k))
        if hits:
            found.append((k, len(hits)))

    cols = [c.strip() for c in args.cols.split(",")] if args.cols else None
    rows, truncated = K.slice_rows(art, idx_spec, locators, cols=cols, limit=limit)

    if args.format == "jsonl":
        for r in rows:
            print(json.dumps(r, ensure_ascii=False))
    elif args.format == "table":
        if rows:
            hdr = list(rows[0].keys())
            print(" | ".join(hdr))
            print("-|-".join("-" * min(len(h), 20) for h in hdr))
            for r in rows:
                print(" | ".join(str(r.get(h, "")) for h in hdr))
    else:
        if rows:
            import csv as _csv
            w = _csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)

    for k in missing:
        print(f"MISSING\t{k}", file=sys.stderr)
    if truncated:
        print(f"TRUNCATED\t已输出 {len(rows)} 行（--limit {limit}），其余行未展开", file=sys.stderr)
    print(f"# slice: artifact={meta['artifact_id']} index={meta['index_name']} "
          f"keys={len(keys)} hit_keys={len(found)} missing={len(missing)} rows={len(rows)} "
          f"limit={limit}", file=sys.stderr)
    return 0 if not missing else 2


if __name__ == "__main__":
    sys.exit(main())
