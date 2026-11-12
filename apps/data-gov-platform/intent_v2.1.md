# intent_v2.1.md — 数据治理编排平台 v1.0.0 运行不可用事故修复

> Stage 1 工件 ｜ 发起人：张北海 ｜ 2026-11-12 ｜ 类型：生产缺陷回流（SDLC Stage 6 → Stage 1）

## Problem（发起人原话）

"目前根本无法使用"——平台发布成功但运行时不可用，具体报错未知（用户侧未回传截图/控制台）。

## Proposed outcome

平台真实可用：全屏打开即见六模块，模块可切换、数据可读。**且本次交付必须附带运行时验证证据**（本地真实渲染截图），不再"发布成功≠运行成功"。

## Constraints

- 根因未知 → 诊断先行：本地复现平台构建管线（skill 自带 build-panels.mjs）+ 无头浏览器真实渲染
- 已知嫌疑：①panels/dash.tsx 引用 ../views/* 可能超出平台面板编译作用域 ②standalone 根入口 CSS Module/路由 API 与平台运行时不匹配 ③发布 zip 是否包含 views/libs 目录
- 修复后健康样例写进工程 CLAUDE.md；"发布前必须本地渲染验证"固化为铁律（同一错误不犯第二次）

## Open questions

- 平台 standalone 运行时如何加载 index.js（注入哪些全局/模块）——诊断时探明
