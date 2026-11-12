#!/usr/bin/env bash
# bind_and_verify.sh — 发布后绑定到本空间并验证（防"发布≠可用"再犯）
set -e
AUTH=$(python3 -c "
import sys; sys.path.insert(0,'/plugins/javis/skills/app-developer/scripts')
import os; os.environ.setdefault('JAVIS_PLUGIN_BASE_ROOT','/plugins')
from _common import get_auth_token; print(get_auth_token())")
BASE=$(python3 -c "
import sys; sys.path.insert(0,'/plugins/javis/skills/app-developer/scripts')
import os; os.environ.setdefault('JAVIS_PLUGIN_BASE_ROOT','/plugins')
from _common import get_base_url; print(get_base_url())")
WS=${JAVIS_WORKSPACE_ID:?}; APP_ID=${1:?用法: bind_and_verify.sh <appId> [slug]}
SLUG=${2:-data-gov-platform}
echo "→ 绑定 $APP_ID → 工作空间 $WS"
curl -s -X POST "$BASE/api/v1/workspaces/$WS/apps" -H "Authorization: Bearer $AUTH" -H "Content-Type: application/json" -d "{\"appId\":\"$APP_ID\"}" | head -c 200; echo
echo "→ 验证 avail 与路由"
curl -s "$BASE/api/v1/workspaces/$WS/apps" -H "Authorization: Bearer $AUTH" | grep -o "\"slug\":\"$SLUG\".\{0,120\}" | grep -o "USABLE" && echo "✅ avail=USABLE"
curl -s -o /dev/null -w "路由 http=%{http_code} (200=可用)\n" -L "$BASE/apps/$SLUG/workspaces/$WS/" -H "Authorization: Bearer $AUTH"
