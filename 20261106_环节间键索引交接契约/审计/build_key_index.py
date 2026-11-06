#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_key_index.py — 按键索引构建器（契约 v1.0 · E10 落地件）

用法：
  python3 审计/build_key_index.py                      # 全量重建（按 key_spec_v1.json）
  python3 审计/build_key_index.py --only 环节7@数据目录挂载
  python3 审计/build_key_index.py --list               # 列出登记产物与索引
  python3 审计/build_key_index.py --summary 产物/...    # 只读摘要（等价 slice_read --stats）

输出（落 审计/索引/）：
  <产物id>__<索引名>.idx.jsonl.gz   每行 {"k":人读键,"h":键sha1前12,"o":出现序位,"s":sheet,"r":行号}
  <产物id>__<索引名>.meta.json      基线 md5/行数/键数/多值对账/解析错误 等
  索引清单.json                     本次构建总账（构建时间、产物体量、索引体量、异常计数）
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keytool as K


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=None)
    ap.add_argument("--only", default=None, help="只建某个产物 id")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out", default=None, help="索引输出目录（默认 审计/索引）")
    args = ap.parse_args(argv)

    spec = K.load_spec(args.spec)
    if args.list:
        for a in spec["artifacts"]:
            names = ",".join(i["name"] for i in a["indexes"])
            print(f'{a["id"]:<24} {a["format"]:<5} indexes=[{names}]  {a["path"]}')
        return 0

    out_dir = Path(args.out) if args.out else K.INDEX_DIR
    t0 = time.time()
    results = []
    for art in K.artifacts(spec, args.only):
        if not (K.REPO / art["path"]).exists():
            print(f'SKIP {art["id"]}: 文件不存在 {art["path"]}', file=sys.stderr)
            continue
        for idx in art["indexes"]:
            m = K.build_index(art, idx, spec, out_dir=out_dir)
            results.append(m)
            flags = []
            if m["parse_errors"]:
                flags.append(f'parse_errors={m["parse_errors"]}')
            if m["multi_count_mismatch"]:
                flags.append(f'multi_mismatch={m["multi_count_mismatch"]}')
            if m["empty_key_rows"] and idx.get("required"):
                flags.append(f'empty_keys={m["empty_key_rows"]}')
            print(f'{art["id"]:<24} {idx["name"]:<16} rows={m["rows"]:<7} keys={m["keys"]:<7} '
                  f'loc={m["locators"]:<7} maxocc={m["max_occurrence"]:<3} '
                  f'idx={Path(m["index_file"]).stat().st_size/1024:.0f}KB {" ".join(flags)}')

    total_idx = sum(Path(K.THIS_DIR.parent / m["index_file"]).stat().st_size for m in results)
    total_src = sum(m["size"] for m in results)
    manifest = {
        "contract_version": K.CONTRACT_VERSION,
        "builder": K.BUILDER_VERSION,
        "built_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "elapsed_s": round(time.time() - t0, 2),
        "index_count": len(results),
        "artifact_count": len({m["artifact_id"] for m in results}),
        "source_bytes": total_src,
        "index_bytes": total_idx,
        "index_ratio": round(total_idx / total_src, 4) if total_src else None,
        "indexes": [{k: m[k] for k in ("artifact_id", "index_name", "grain", "path", "rows",
                                       "keyed_rows", "keys", "locators", "max_occurrence",
                                       "empty_key_rows", "empty_key_documented", "empty_key_undocumented",
                                       "degraded_key_rows", "parse_errors",
                                       "multi_declared_cells", "multi_count_mismatch", "sheet",
                                       "header_row", "index_file", "index_md5", "md5")}
                    for m in results],
    }
    mp = out_dir / "索引清单.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f'\n{len(results)} 个索引 / {manifest["artifact_count"]} 个产物；'
          f'源 {total_src/1024/1024:.1f}MB → 索引 {total_idx/1024/1024:.1f}MB '
          f'(压缩比 {manifest["index_ratio"]:.3f})；用时 {manifest["elapsed_s"]}s')
    print(f'清单：{mp.relative_to(K.REPO)}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
