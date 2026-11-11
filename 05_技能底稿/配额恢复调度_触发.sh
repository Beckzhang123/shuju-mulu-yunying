#!/bin/bash
# 每日 00:05 配额恢复调度触发（javis 定时任务调用）
cd /home/knodo/catalog-workspace
multica issue create \
  --title "［配额恢复调度］$(date +%m-%d) 预算制恢复（MUL-346首跑+P0生产链）" \
  --description-file 05_技能底稿/配额恢复调度_每日单模板.md \
  --assignee catalog-lead --priority urgent --status todo \
  --output json >> 03_审计/配额恢复调度_触发日志.jsonl 2>&1
