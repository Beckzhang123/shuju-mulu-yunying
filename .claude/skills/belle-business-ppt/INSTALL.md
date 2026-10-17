# 百丽商业PPT skill · 安装说明

一个可复制到**任意智能体 / 任意机器**安装的商业PPT 设计制作技能包。

---

## 一、包内容

```
belle-business-ppt/
├── SKILL.md                              主说明（方法论 + 规范 + 工作流）
├── INSTALL.md                            本文件
├── assets/
│   └── 百丽母版.pptx                8.3MB  百丽官方模板（内置，无需外部依赖）
├── references/
│   └── 官方规范14项与案例库.md    官方课程大纲提炼（14项规范 + 10个案例库）
└── scripts/
    ├── env_check.py                      环境自检 / 一键装依赖 / 路径探测
    ├── belle_ppt_builder.py              主生成器（spec JSON → pptx）
    ├── consulting_shapes.py              14 种咨询级逻辑图形 + 自检
    ├── layout_audit.py                   几何体检（越界/重叠/字体/配色）
    ├── pdca_eval.py                      八维 PDCA 评分
    ├── preview_render.py                 预览渲染（无 Office 也能出图）
    ├── demo_spec.py                      示范内容：商业PPT方法论（39页）
    └── demo_dc_spec.py                   示范内容：数据目录方法论（28页）
```

---

## 二、安装（3 种方式，任选其一）

### 方式 A：复制到技能目录（推荐）

**WorkBuddy / CodeBuddy**
```bash
# 复制整个 belle-business-ppt 文件夹到：
#   Windows: %USERPROFILE%\.workbuddy\skills\
#   macOS/Linux: ~/.workbuddy/skills/
cp -r belle-business-ppt ~/.workbuddy/skills/
```

**Claude Code**
```bash
cp -r belle-business-ppt ~/.claude/skills/
```

**其他支持 SKILL.md 的智能体**：把整个文件夹放进它的 skills 目录即可。
只要它认`SKILL.md` 里的 YAML frontmatter（name / description）就能被识别。

### 方式 B：作为项目内技能

放在项目的 `.claude/skills/` 或 `.workbuddy/skills/` 下，随项目走。

### 方式 C：解压即用（不改智能体配置）

解压后直接命令行调用，不依赖智能体加载：
```bash
python belle-business-ppt/scripts/belle_ppt_builder.py --demo "./输出.pptx"
```

---

## 三、安装后必做：环境自检

```bash
# Windows
python belle-business-ppt\scripts\env_check.py --check

# macOS / Linux
python3 belle-business-ppt/scripts/env_check.py --check
```

输出示例：
```
[OK] Python 解释器        3.13.14（Windows） 64位
[OK] python-pptx           必需 — 生成与解析 pptx
[OK] Pillow必需 — 预览渲染出图
[OK] numpy                 必需 — 数值计算
[OK] 百丽母版8.3 MB
[OK] 可选依赖              齐全
...
```

**若显示 `!!`**，直接一键装依赖（自动选可用镜像，国内走阿里云）：
```bash
python belle-business-ppt/scripts/env_check.py --deps
```

**依赖清单**

| 包 | 必需性 | 用途 |
|---|---|---|
| python-pptx | **必需** | 生成与解析 pptx |
| Pillow | **必需** | 预览渲染出图 |
| numpy | **必需** | 数值计算 |
| PyMuPDF | 可选 | PDF 文档解析 |
| opencv-python | 可选 | 视频抽帧 OCR（配合 video-intelligence 技能） |

> **无需安装 ffmpeg** —— `imageio-ffmpeg` 自带二进制，脚本会自动定位。

---

## 四、验证安装成功

```bash
# 图形库自检（14 种图形逐个校验坐标）
python belle-business-ppt/scripts/consulting_shapes.py
# 期望输出：失败: 无✓

# 跑一遍内置示范（约1 分钟，产出 39 页 pptx）
python belle-business-ppt/scripts/belle_ppt_builder.py --demo "./测试输出.pptx"
# 期望输出：生成成功: ... 39 页
```

两条都通过即安装成功。

---

## 五、日常使用

### 路径变量（避免每次写绝对路径）

```bash
# bash / Git Bash
export SK="$PWD/belle-business-ppt"
export PY="python"        # 或本机 python 绝对路径

# 自动探测版
eval "$(python $SK/scripts/env_check.py --path | grep -E '^(PY|SK)=' | sed 's/^/export /')"
```

### 四条常用命令

```bash
# 生成示范 PPT
$PY $SK/scripts/belle_ppt_builder.py --demo "./输出.pptx"

# 用自己的内容（写 spec JSON）
$PY $SK/scripts/belle_ppt_builder.py --spec "./spec.json" --out "./输出.pptx"

# 几何体检（交付前必做）
$PY $SK/scripts/layout_audit.py "./输出.pptx"

# 预览渲染（无 Office 也能看效果）
$PY $SK/scripts/preview_render.py "./输出.pptx" --outdir "./预览图"
```

### 在智能体里怎么说

- 「用百丽商业PPT做一份 XX 汇报」
- 「把这堆材料做成百丽风格PPT」
- 「用商业PPT专家评审这份PPT的逻辑和排版」

智能体读到 `SKILL.md` 的 description 后会自动加载本技能。

---

## 六、跨平台说明

| 项 | Windows | macOS / Linux |
|---|---|---|
| Python 3.9+ | ✅ | ✅ |
| 依赖安装 | ✅ | ✅ |
| ffmpeg | 自动（内置） | 自动（内置） |
| 字体「微软雅黑」 | 系统自带 | **需自行安装**，否则回退字体 |
| Office 依赖 | 不需要（预览靠自研渲染器） | 不需要 |

**非 Windows 字体建议**：生成后跑一次 `layout_audit.py`，看字体项是否仍为微软雅黑；
若已回退，装微软雅黑字体或在 spec 中改 `FONT`。

---

## 七、可移植性保证

- ✅ **无硬编码绝对路径**：所有内部引用基于 `__file__` 相对定位
- ✅ **自动探测解释器**：`env_check.py` 会找可用的 python
- ✅ **自动选镜像源**：装依赖时按 阿里云 → 清华 → 官方 顺序回退
- ✅ **母版内置**：`assets/百丽母版.pptx` 随包分发，不依赖外部路径
- ✅ **纯 Python**：无编译依赖，Windows/macOS/Linux 通用

---

## 八、目录约定

技能目录名建议保持 `belle-business-ppt`（与 frontmatter 的 `name` 对应），
但**不是强制的**——只要 `SKILL.md` 在位、脚本能通过 `__file__` 找到 `assets/`，改名也能用。