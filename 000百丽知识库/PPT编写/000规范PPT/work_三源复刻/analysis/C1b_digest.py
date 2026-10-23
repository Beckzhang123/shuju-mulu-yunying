# -*- coding: utf-8 -*-
"""C1b 评审辅助：按页打印 A事实/B语义/合同/指标 摘要（只读，不改任何源文件）
用法: python3 analysis/C1b_digest.py 19 20 21 ...
"""
import json, sys, os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(f"{W}/analysis/A_源1_facts.json", encoding="utf-8"))
B = json.load(open(f"{W}/analysis/B_源1b_relations.json", encoding="utf-8"))
M = json.load(open(f"{W}/renders/源1全/指标.json", encoding="utf-8"))

def g(o, *ks, default=None):
    for k in ks:
        if o is None: return default
        o = o.get(k) if isinstance(o, dict) else None
    return o if o is not None else default

for arg in sys.argv[1:]:
    n = int(arg); p = f"p{n}"
    ap, bp = A["pages"][p], B["pages"][p]
    ct = json.load(open(f"{W}/contract/源1_page_plan_p{n}.json", encoding="utf-8"))
    print("=" * 30, p, f"diff={M.get(str(n))}%", "=" * 30)
    print("[layout]", ap.get("layout_name"), "| theme_chain:", ap.get("theme_chain"))
    print("[counts]", json.dumps(ap.get("counts"), ensure_ascii=False))
    print("[cxn_bindings]", json.dumps(ap.get("cxn_bindings"), ensure_ascii=False))
    print("[contract.claim]", ct.get("claim", "")[:300])
    print("[contract.primary_relation]", ct.get("primary_relation"))
    for u in ct.get("unknowns", []) if isinstance(ct.get("unknowns"), list) else []:
        print("  [contract.U]", str(u)[:300])
    print("[B.page_type]", g(B, "page_type_distribution", p, default=""))
    print("[B.edges]", len(bp.get("edges", [])))
    for e in bp.get("edges", []):
        print(f"  {e['edge_id']} {e['from_obj']}({e['from_shape']}) --{e['verb']}--> {e['to_obj']}({e['to_shape']})"
              f" cxn={e.get('connector_shape_id')} {e.get('direction')} {e.get('status')} | {e.get('note','')[:110]}")
    print("[B.reading_path]", str(bp.get("reading_path"))[:400])
    print("[B.must_preserve]", json.dumps(bp.get("must_preserve"), ensure_ascii=False)[:500])
    print("[B.misread_risks]", json.dumps(bp.get("misread_risks"), ensure_ascii=False)[:600])
    for u in bp.get("unknowns", []): print("  [B.U]", str(u)[:400])
    print("[key_objects]")
    for k in ap.get("key_objects", []):
        ln = k.get("ln") or {}
        print(f"  id{k['id']} {k.get('prst') or k.get('element')} ({k.get('abs_x_pt')},{k.get('abs_y_pt')},{k.get('abs_w_pt')}x{k.get('abs_h_pt')})"
              f" fill={k.get('fill_rgb')} raw={str(k.get('fill_raw'))[:60]} ln={ln.get('rgb')} w={ln.get('w_emu')}"
              f" rot={k.get('rot')} flip={k.get('flipH')}/{k.get('flipV')} grp={k.get('group_ids')}"
              f" 3d={k.get('has_scene3d')}/{k.get('has_sp3d')} name={k.get('name','')[:24]}")
    print("[special_shapes]")
    for k in ap.get("special_shapes", []):
        ln = k.get("ln") or {}
        st, en = g(k, "stCxn"), g(k, "endCxn")
        print(f"  id{k['id']} {k.get('element','').replace('p:','')} {k.get('prst')} ({k.get('abs_x_pt')},{k.get('abs_y_pt')},{k.get('abs_w_pt')}x{k.get('abs_h_pt')})"
              f" fill={k.get('fill_rgb')} ln={ln.get('rgb')} w={ln.get('w_emu')} rot={k.get('rot')} flip={k.get('flipH')}/{k.get('flipV')}"
              f" st={st and st.get('id')} end={en and en.get('id')} cls={k.get('binding_class')} grp={k.get('group_ids')}"
              f" dash={k.get('ln_dash') or g(ln,'dash')} adj={[a.get('fmla') for a in (k.get('adj') or [])][:2]}")
    print("[top_level_objects]", " | ".join(f"{o['id']}:{o.get('prst') or o.get('kind')}" for o in ap.get("top_level_objects", [])))
    print()
