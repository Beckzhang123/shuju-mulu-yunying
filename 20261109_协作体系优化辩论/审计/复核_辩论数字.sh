#!/usr/bin/env bash
# 辩论纪要 V1.0 数字复算（2026-11-09，基线 02fb89f）
set -u
cd "$(dirname "$0")/../.." || exit 1
echo "总提交: $(git rev-list --count HEAD)"
echo "修复类提交(宽口径): $(git log --format='%s' | grep -cE '修复|复检|复核|重跑|重算|重出|增量')"
echo "修复类提交(窄口径): $(git log --format='%s' | grep -cE '复检|复核|自检|自证')"
echo "唯一R编号: $(grep -rhoE 'R-[A-Z][0-9]+' --include='*.md' --include='*.csv' --include='*.py' . 2>/dev/null | sort -u | wc -l)"
echo "03_审计文件数: $(find 03_审计 -type f | wc -l)"
echo "qc复算脚本: $(ls 03_审计/qc复算_*.py 2>/dev/null | wc -l)"
echo "自证件数: $(find . -name '*自证*' -not -path './.git/*' | wc -l)"
echo "产物文件(排除本辩论夹): $(find . -path '*/产物/*' -type f ! -name '.gitkeep' -not -path './20261109_协作体系优化辩论/*' | wc -l)"
echo "产物csv: $(find . -path '*/产物/*' -type f -name '*.csv' | wc -l)"
echo "产物xlsx: $(find . -path '*/产物/*' -type f -name '*.xlsx' | wc -l)"
echo "九环节残留md: $(grep -rl '九环节' --include='*.md' . 2>/dev/null | grep -v 20261109_协作体系优化辩论 | wc -l)"
echo "双层同步提及md: $(grep -rl '双层同步' --include='*.md' . 2>/dev/null | grep -v 20261109_协作体系优化辩论 | wc -l)"
echo "C6/C8实现行: $(grep -cE "'C6|'C8" 03_审计/机械面全量检查.py)"
