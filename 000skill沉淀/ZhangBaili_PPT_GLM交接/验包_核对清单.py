# -*- coding: utf-8 -*-
"""独立验包：只用本目录内的清单核对文件字节，不依赖原归档、安装技能或WPS。

用法：任意 Python3 执行 `python 验包_核对清单.py`
输出：逐文件PASS/FAIL汇总；退出码0表示清单内全部一致，1表示存在缺失或哈希不符。
边界：只证明随包文件与清单一致，不认证PPT设计、审美或模型能力。
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / '交接包_manifest.json'
DOC_ORDER = ['01_完整经验与执行手册.md', '02_GLM启动指令与四代理任务书.md',
             '03_门禁检查表_模板与能力测验.md', '04_证据索引与版本边界.md',
             '05_修复清单与交付状态.md']


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if not MANIFEST.is_file():
        print('FAIL 缺少交接包_manifest.json，无法核对')
        return 1
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    failures = []
    for row in manifest['files']:
        path = ROOT / row['path']
        if not path.is_file():
            failures.append((row['path'], 'missing'))
            continue
        size = path.stat().st_size
        if size != row['bytes']:
            failures.append((row['path'], f'size {size}!={row["bytes"]}'))
            continue
        digest = sha256(path)
        if digest != row['sha256']:
            failures.append((row['path'], f'sha256 {digest[:12]}!={row["sha256"][:12]}'))
    listed = {row['path'] for row in manifest['files']}
    unlisted = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*')
                      if p.is_file() and '__pycache__' not in p.parts
                      and p.relative_to(ROOT).as_posix() not in listed
                      and p.name != Path(__file__).name
                      and p.name != '发布结果.json')
    combined = ROOT / '00_一次性投喂GLM_完整合并版.md'
    coverage = []
    if combined.is_file():
        text = combined.read_text(encoding='utf-8')
        for name in DOC_ORDER:
            title = (ROOT / name).read_text(encoding='utf-8').splitlines()[0]
            coverage.append((name, title.lstrip('# ').strip() in text))
        coverage = [c for c in coverage if not c[1]]
        if coverage:
            failures.append(('00_一次性投喂GLM_完整合并版.md', '缺少章节标题: ' + str(coverage)))
    report = {
        'manifest_version': manifest.get('version'),
        'files_checked': len(manifest['files']),
        'files_failed': len(failures),
        'unlisted_files_present': unlisted,
        'combined_doc_coverage_ok': not coverage,
        'scope': '仅核对随包文件与清单字节一致；不认证设计、审美、原生保存或模型能力',
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if failures:
        for path, why in failures:
            print('FAIL', path, why)
        return 1
    print('PASS 清单内全部文件字节一致')
    return 0


if __name__ == '__main__':
    sys.exit(main())