# Image2 Editable PPT Skill

将演示文稿大纲、参考图片、截图或 PDF 转换为高还原度、分层可编辑的 PowerPoint，并通过严格的预览确认、图层拆解和视觉 QA 流程交付。

## 核心特点

- 先生成整套页面预览图，用户只需完成一次视觉确认
- 确认后连续完成拆解、背景清理、图标提取、PPTX 构建和视觉 QA
- 文本、流程图、形状和图标尽可能保持可编辑
- 支持逐页参考图还原和统一的跨页视觉检查
- 内置两种风格：电子杂志 x 电子墨水、瑞士国际主义
- 强制交付门禁：规定文件缺失时不得宣称完成

## 安装

推荐使用 Skills CLI：

```bash
npx skills add phzforever/image2-editable-ppt-skill -g
```

也可以手动安装：

```bash
git clone https://github.com/phzforever/image2-editable-ppt-skill.git
cp -R image2-editable-ppt-skill/image2-editable-ppt ~/.codex/skills/
```

安装后重新打开 Codex，使用 `$image2-editable-ppt` 调用。

## 使用示例

```text
请使用 $image2-editable-ppt，把下面的大纲制作成 15 页可编辑 PPT。
先提供整套预览图供我一次确认，确认后不要中断，持续完成拆解、PPTX 构建和 QA，直到所有交付门禁通过。
```

## 工作流

1. 锁定输入来源、页数和风格
2. 生成并确认全部页面预览图
3. 逐页结构化拆解
4. 生成干净背景并提取高清图标
5. 构建分层可编辑 PPTX
6. 渲染成图并与确认稿逐页对比
7. 修正字体、图标、位置和还原度问题
8. 通过确定性交付门禁后输出最终文件

完整规范见 [`image2-editable-ppt/SKILL.md`](image2-editable-ppt/SKILL.md)。

## License

MIT
