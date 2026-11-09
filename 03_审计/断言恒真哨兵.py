#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言恒真哨兵（MUL-164·B5 体系项）——静态扫 rec(...) 末实参恒真模式，防 A7 类复犯（第3例教训）
用法: python3 03_审计/断言恒真哨兵.py [扫描路径...] [--out 报告.csv]
  缺省扫描=全仓 *.py（排除 .git/__pycache__）；命中只报 WARN 不改文件、不阻塞交付（exit 恒 0）
命中模式: .notna().all() / is not None / and True / or True / == True / 字面 True（限 rec() 末实参子树）
"""
import ast, csv, os, subprocess, sys

PATTERNS = {  # 判定函数: node子树 → 命中模式名
    'notna_all':   lambda n: _has(n, lambda x: isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute)
                                  and x.func.attr == 'all' and isinstance(x.func.value, ast.Call)
                                  and isinstance(x.func.value.func, ast.Attribute) and x.func.value.func.attr == 'notna'),
    'is_not_none': lambda n: _has(n, lambda x: isinstance(x, ast.Compare)
                                  and any(isinstance(o, (ast.Is, ast.IsNot)) for o in x.ops)
                                  and any(isinstance(c, ast.Constant) and c.value is None for c in x.comparators)),
    'and_or_true': lambda n: _has(n, lambda x: isinstance(x, ast.BoolOp)
                                  and any(isinstance(v, ast.Constant) and v.value is True for v in x.values)),
    'eq_true':     lambda n: _has(n, lambda x: isinstance(x, ast.Compare) and any(isinstance(o, ast.Eq) for o in x.ops)
                                  and any(isinstance(c, ast.Constant) and c.value is True for c in x.comparators)),
    'literal_true': lambda n: _has(n, lambda x: isinstance(x, ast.Constant) and x.value is True),
}
LABEL = {'notna_all': '.notna().all()', 'is_not_none': 'is not None', 'and_or_true': 'and/or True',
         'eq_true': '== True', 'literal_true': '字面True'}

def _has(node, pred):        # 子树任一节点命中谓词
    return any(pred(x) for x in ast.walk(node))

def scan_file(path):
    hits = []
    try:
        src = open(path, encoding='utf-8').read()
        tree = ast.parse(src)
    except (SyntaxError, UnicodeDecodeError):
        return hits
    lines = src.splitlines()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'rec' and node.args):
            continue
        last = node.args[-1]                     # 只查末实参（ok 表达式）
        aid = ast.literal_eval(node.args[0]) if isinstance(node.args[0], ast.Constant) else f'L{node.lineno}'
        for key, pred in PATTERNS.items():
            if pred(last):
                hits.append([os.path.relpath(path), str(aid), LABEL[key], node.lineno,
                             lines[node.lineno - 1].strip()[:120] if node.lineno <= len(lines) else ''])
    return hits

def main():
    args = [a for a in sys.argv[1:] if a != '--out']
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    roots = args or ['.']
    head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'nogit'
    rows = []
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in ('.git', '__pycache__')]
            for fn in filenames:
                if fn.endswith('.py'):
                    rows += scan_file(os.path.join(dirpath, fn))
    n_files = 0
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in ('.git', '__pycache__')]
            n_files += sum(1 for fn in filenames if fn.endswith('.py'))
    print(f'恒真哨兵: 扫描{len(roots)}路径 {n_files}个py, rec末实参命中={len(rows)} (HEAD={head})')
    for r in rows:
        print(f'  WARN {r[0]}:{r[3]} rec({r[1]}) 末实参含 {r[2]}')
    if out:
        with open(out, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['扫描路径', 'HEAD', '扫描py数', '命中数'])
            w.writerow([';'.join(roots), head, n_files, len(rows)])
            w.writerow([])
            w.writerow(['文件', '断言ID/锚', '命中模式', '行号', '代码片段'])
            w.writerows(rows or [['（无命中）', '', '', '', '']])
    sys.exit(0)   # 体系项不阻塞交付: 有命中也 exit 0, 命中清单进报告与评论

if __name__ == '__main__':
    main()
