#!/usr/bin/env python3
"""从 catalog-mount-agent 源仓库提取权威事实（terms/tools/models），输出 JSON。

用法: python3 extract-facts.py <sourceRoot> [<outJson>]
只读导入 app.terms / app.tools / app.models，不写源仓库。
"""
import sys, json, os

def load(source_root):
    sys.path.insert(0, source_root)
    import app.terms as terms
    from app import tools, models
    return terms, tools, models

def todict(v):
    if isinstance(v, dict):
        return {k: todict(x) for k, x in v.items()}
    if isinstance(v, (set, list, tuple)):
        return list(v)
    if isinstance(v, str):
        return v
    return str(v)

def main():
    if len(sys.argv) < 2:
        print("usage: extract-facts.py <sourceRoot> [outJson]", file=sys.stderr)
        return 2
    source_root = os.path.abspath(sys.argv[1])
    terms, tools, models = load(source_root)
    facts = {
        "sourceRoot": source_root,
        "terms": {
            "L5": todict(terms.L5),
            "S": todict(terms.S),
            "STATION_ORDER": todict(terms.STATION_ORDER),
            "STATION_SKILLS": todict(terms.STATION_SKILLS),
            "HUMAN_STATIONS": todict(terms.HUMAN_STATIONS),
            "HUMAN_EXEC_STATIONS": todict(terms.HUMAN_EXEC_STATIONS),
            "L5_STATIONS": todict(terms.L5_STATIONS),
        },
        "tools": {
            "E_LEVEL": todict(tools.E_LEVEL),
            "LAYER_ALLOWED": {k: sorted(v) for k, v in tools.LAYER_ALLOWED.items()},
            "FUNCTIONS": {tid: fn.__name__ for tid, fn in tools.TOOLS.items()},
            "DOCS": {tid: ((fn.__doc__ or "").strip()) for tid, fn in tools.TOOLS.items()},
        },
        "models": {
            "NODE_MODEL": todict(models.NODE_MODEL),
            "MODEL_LABEL": todict(models.MODEL_LABEL),
        },
    }
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/cm_facts.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=1)
    print(f"facts -> {out} ({os.path.getsize(out)} bytes)")
    return 0

if __name__ == "__main__":
    sys.exit(main())