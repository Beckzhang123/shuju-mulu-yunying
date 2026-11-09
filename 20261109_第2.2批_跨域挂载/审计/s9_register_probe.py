#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从在册快照取一个含白名单外字符（连字符等）的在册名，供冒烟验证 R-N5 豁免。"""
import re
import sys
from pathlib import Path


def _load_s9(reg_path: Path):
    root = reg_path.parent.parent.parent          # 04_知识/平台四目录/x.xlsx → 仓库根
    while not (root / "03_审计" / "S9_两模板结构断言.py").exists():
        root = root.parent
    sys.path.insert(0, str(root))
    import importlib.util
    spec = importlib.util.spec_from_file_location("s9", root / "03_审计" / "S9_两模板结构断言.py")
    s9 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s9)
    return s9


def pick_hyphen_name(reg_path: Path) -> str:
    s9 = _load_s9(reg_path)
    names, _ = s9.load_register(reg_path)
    clean = re.compile(r"^[一-龥A-Za-z0-9_]+-[一-龥A-Za-z0-9_]+$")
    for n in sorted(names):
        if 4 <= len(n) <= 30 and clean.match(n):
            return n
    raise SystemExit("在册快照中未找到含连字符的名称——R-N5 豁免路径无法实证")
