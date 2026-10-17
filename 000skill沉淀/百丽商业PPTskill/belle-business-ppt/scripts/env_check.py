#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
env_check.py —— 百丽商业PPT skill 环境自检与安装助手

用途：
1. `--check`  自检当前环境（Python / 依赖包 / 母版 / 模型），给缺失项输出安装命令
2. `--path`   打印本skill 的绝对路径（供其他脚本引用）
3. `--deps`   一键安装缺失依赖（自动选可用镜像源）

**跨平台**：自动识别 Windows / macOS / Linux，Python 解释器路径不写死。
"""

import os
import sys
import re
import json
import shutil
import subprocess
import platform

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)          # .../belle-business-ppt
ASSETS = os.path.join(SKILL_DIR, "assets")
MASTER = os.path.join(ASSETS, "百丽母版.pptx")

IS_WIN = platform.system() == "Windows"

# ==================== 依赖清单 ====================
# (import 名, pip 包名, 用途, 是否必需)
DEPS = [
    ("pptx", "python-pptx", "生成与解析 pptx", True),
    ("PIL", "Pillow", "预览渲染出图", True),
    ("pptx", None, None, None),              # 占位会被跳过
    ("fitz", "PyMuPDF", "PDF 解析（可选）", False),
    ("yaml", "PyYAML", "读取 frontmatter（可选）", False),
    ("cv2", "opencv-python", "视频抽帧（可选）", False),
    ("numpy", "numpy", "数值计算", True),
]

REQUIRED_DEPS = [
    ("pptx", "python-pptx", "生成与解析 pptx"),
    ("PIL", "Pillow", "预览渲染出图"),
    ("numpy", "numpy", "数值计算"),
]

# 可选依赖（安装后有额外能力）
OPTIONAL_DEPS = [
    ("fitz", "PyMuPDF", "PDF 文档解析"),
    ("cv2", "opencv-python", "视频抽帧 OCR"),
    ("numpy", "numpy", "数值计算"),
    ("lxml", "lxml", "更稳的 XML 操作"),
]

PIP_MIRRORS = [
    ("阿里云（国内快）", "https://mirrors.aliyun.com/pypi/simple/"),
    ("清华", "https://pypi.tuna.tsinghua.edu.cn/simple/"),
    ("官方", ""),
]


def py_ver():
    return "%d.%d.%d" % sys.version_info[:3]


def has(mod):
    try:
        __import__(mod)
        return True
    except Exception:
        return False


def pick_python():
    """挑一个可用的 python：优先本脚本正在运行的解释器，其次 PATH 里的。"""
    cands = [sys.executable]
    for name in ("python3", "python"):
        p = shutil.which(name)
        if p:
            cands.append(p)
    for c in cands:
        if c and os.path.exists(c):
            return c
    return sys.executable


def check(verbose=True):
    items = []

    # 1. Python
    items.append({
        "name": "Python 解释器",
        "ok": True,
        "detail": "%s（%s）%s" % (py_ver(), platform.system(),
                                   " 32位" if sys.maxsize < 2 ** 32 else " 64位"),
    })

    # 2. 必需依赖
    miss = []
    for mod, pkg, use in REQUIRED_DEPS:
        ok = has(mod)
        items.append({"name": pkg, "ok": ok, "detail": "必需 — %s" % use})
        if not ok:
            miss.append(pkg)

    # 3. 母版
    m_ok = os.path.exists(MASTER)
    m_size = os.path.getsize(MASTER) / 1024 / 1024 if m_ok else 0
    items.append({
        "name": "百丽母版",
        "ok": m_ok,
        "detail": "%.1f MB" % m_size if m_ok else "缺失（应为 assets/百丽母版.pptx）",
    })

    # 4. 可选依赖
    opt_miss = []
    for mod, pkg, use in OPTIONAL_DEPS:
        if pkg in miss:
            continue
        ok = has(mod)
        if not ok:
            opt_miss.append(pkg)
    items.append({
        "name": "可选依赖",
        "ok": True,
        "detail": ("齐全" if not opt_miss else "缺：" + ", ".join(opt_miss)),
    })

    # 5. 其他技能文件
    for f in ("belle_ppt_builder.py", "consulting_shapes.py",
              "layout_audit.py", "preview_render.py", "pdca_eval.py"):
        p = os.path.join(HERE, f)
        items.append({
            "name": f,
            "ok": os.path.exists(p),
            "detail": "脚本" if os.path.exists(p) else "缺失",
        })

    # 6. 跨平台注意
    if not IS_WIN:
        items.append({
            "name": "平台适配",
            "ok": True,
            "detail": "当前非 Windows，脚本本身跨平台；"
                      "但母版字体「微软雅黑」需系统装有，否则会回退字体",
        })

    if verbose:
        print("=" * 62)
        print("百丽商业PPT skill · 环境自检")
        print("=" * 62)
        for it in items:
            print("[%s] %-22s %s" % ("OK" if it["ok"] else "!!",
                                      it["name"], it["detail"]))
        print("-" * 62)
        print("SKILL_DIR = %s" % SKILL_DIR)
        print("PYTHON    = %s" % pick_python())
        if miss:
            print("-" * 62)
            print("缺少必需依赖，安装命令：")
            print("  %s -m pip install %s" % (pick_python(), " ".join(miss)))
            print("或运行：python scripts/env_check.py --deps")
        print("=" * 62)

    return items, miss, opt_miss


def install_deps(mirror_index=0):
    """安装缺失依赖，自动尝试镜像。"""
    items, miss, opt_miss = check(verbose=False)
    target = list(miss) + list(opt_miss)
    if not target:
        print("依赖齐全，无需安装。")
        return 0
    py = pick_python()
    name, url = PIP_MIRRORS[mirror_index % len(PIP_MIRRORS)]
    cmd = [py, "-m", "pip", "install"]
    if url:
        cmd += ["-i", url]
    cmd += ["--timeout", "60", "--retries", "2"] + target
    print("[%s] 安装：%s" % (name, " ".join(target)))
    print("命令：%s" % " ".join(cmd))
    try:
        r = subprocess.run(cmd)
        return r.returncode
    except Exception as e:
        print("安装失败：%s" % e)
        # 换下一个镜像重试
        if mirror_index + 1 < len(PIP_MIRRORS):
            print("尝试下一个镜像源…")
            return install_deps(mirror_index + 1)
        return 1


def print_paths():
    py = pick_python()
    print("SKILL_DIR=%s" % SKILL_DIR)
    print("SCRIPTS=%s" % HERE)
    print("MASTER=%s" % MASTER)
    print("PYTHON=%s" % py)
    print()
    print("# bash 用法：")
    print('PY="%s"' % py)
    print('SK="%s"' % SKILL_DIR)


def selftest():
    """跑一遍图形库自检 + 生成器导入。"""
    errs = []
    try:
        sys.path.insert(0, HERE)
        import consulting_shapes as CS
        bad = CS.self_test(verbose=False)
        if bad:
            errs.append("图形库自检失败：%s" % bad)
    except Exception as e:
        errs.append("图形库导入失败：%s" % e)
    try:
        import belle_ppt_builder as B
        if len(getattr(B, "CS_FUNCS", {})) < 14:
            errs.append("生成器只接入 %d 种图形，应为 14"
                        % len(getattr(B, "CS_FUNCS", {})))
    except Exception as e:
        errs.append("生成器导入失败：%s" % e)
    return errs


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "--check"
    if arg == "--path":
        print_paths()
    elif arg == "--deps":
        sys.exit(install_deps())
    elif arg == "--selftest":
        errs = selftest()
        if errs:
            for e in errs:
                print("[!!] %s" % e)
            sys.exit(1)
        print("[OK] 全部自检通过")
    else:
        _, miss, _ = check()
        sys.exit(1 if miss else 0)