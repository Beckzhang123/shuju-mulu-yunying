# 导入与使用

## 导入到 Multica 工作区

```bash
multica skill import mention-instant-reply.zip
```

导入后可在 `multica skill list` 中确认，并绑定到需要的 agent。

## 目录结构

```
mention-instant-reply/
├── SKILL.md
└── references/
    └── import-and-use.md
```

## 适用与不适用

**适用**
- 飞书 / Lark / Slack 等群聊中被 @ 后需要单轮内给出完整回复
- 被要求自我介绍、汇报结论、打包交付文件
- 多 agent 同群、多人可见的公开房间

**不适用**
- 需要长时间后台任务并分多轮汇报的场景（本技能强调单轮闭环）
- 涉及需要人工审批后才能外发的敏感文件（应先走审批，再上传）

## 与其他技能的关系

- 交付物是 skill 包时，同时遵循目标仓库的 skill 目录规范
- 涉及权限边界、裁决链时，先查对应体系技能（如 system-architecture-design 的权责条款）
- 涉及平台操作（附件上传、skill import）时查 multica-platform

## 可裁剪项

- 第 3 节三段式骨架：如果群内已有固定汇报模板，替换为团队模板
- 第 6 节反模式表：按团队踩过的坑增删
- 第 8 节示例：替换为本团队的真实对话样例，便于模型对齐语气
