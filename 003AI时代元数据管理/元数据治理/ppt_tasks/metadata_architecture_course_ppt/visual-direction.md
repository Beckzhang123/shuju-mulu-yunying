# Visual direction

## Status

- DRAFT / LOCKED: LOCKED
- Confirmed by: Claude + user via chat (Build Mode selected)
- Confirmed at: 2026-09-15

## Visual thesis

一套面向数据治理工程师的培训课件，需要在"专业可信"与"易学易记"之间取得平衡。视觉上采用沉稳的深蓝主色建立专业感，天蓝作为结构色引导阅读顺序，橙色专门用于标记"失真风险/关键变形点"——让学员在每一页都能本能地找到"危险在哪里"。图形语言以清晰的横向/纵向流程图为骨架，避免复杂装饰，保证培训师投屏讲解时后排也能看清。

## Theme Lock

- Version: 1.0
- Status: ACTIVE
- User-confirmed at: 2026-09-15
- Forbidden patterns:
  - 禁止使用 3D 效果、阴影装饰、渐变背景
  - 禁止单页超过 4 个要点或满屏文字
  - 禁止使用无法渲染的中文字体（如 Aptos/Consolas 用于正文）
  - 禁止使用占位图、占位数据

## Resolved theme record

- Source: Build Mode manual theme via `C` dict + `Noto Sans CJK SC`
- Resolved-theme file: theme-lock.yaml
- Seed: n/a (manual)
- `pptx-designer` version: 1.0.0b11
- Imported module path: pptx_designer.Presentation, pptx_designer.tools.*

## Design system

- Mood and audience fit: 企业内部培训、专业、结构化、信息密度中高
- Colors:
  - paper #F5F7FA: 页面底色
  - white #FFFFFF: 卡片/内容块底色
  - ink #1E3A5F: 主标题、深色强调
  - muted #5F6B7A: 正文、辅助说明
  - accent #4A90D9: 结构流程、节点、章节色
  - warn #F5A623: 失真风险、变形点、警告高亮
  - success #5CB85C: 正确实践、通过标识
  - rule #D0D8E0: 分隔线、轻边框
- Typography and fallback:
  - 中文主字体：Noto Sans CJK SC（系统中已安装）
  - 字号阶梯：标题 24-28pt，副标题 12-14pt，正文 12-14pt，注释 9-10pt
  - 粗体用于标题、关键词、卡片标题
- Grid, margins, and spacing:
  - 16:9 画布 13.333 × 7.5 英寸
  - 左右边距 0.72 英寸，顶部标题区占 1.4 英寸，底部页脚区 0.35 英寸
  - 内容区：x 0.72–12.61，y 1.55–6.9
  - 卡片间距 0.3 英寸
- Image treatment: 不使用外部图片，全部用矢量几何图形和图标化节点
- Chart / diagram language: 统一流程节点（圆角矩形/矩形），箭头连接，风险点用橙色小圆/橙色文字标注
- Variance / motion / density:
  - Variance: 中低（封面、章节页、对比页略有变化，流程页保持统一结构）
  - Motion: 低（不使用动画）
  - Density: 中（流程图页信息较多，概念页留白充分）

## Page anchors and whitespace purpose

- 每页左上角放置章节徽章 + 主标题，形成稳定的视觉锚点
- 标题下方 0.2 英寸处放置主色强调线，明确内容区起点
- 右侧/下方留白用于讲师激光笔指示和观众视觉休息

## Forbidden patterns

- 渐变背景
- 3D/阴影装饰元素
- 单页超过 4 个无分组要点
- 使用非中文字体渲染中文正文
- 占位图与未经验证的数据
