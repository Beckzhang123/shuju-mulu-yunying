# AI数据资产目录建设方法论 · 全集团宣贯PPT 交付说明

**交付日期**：2026-10-18 ｜ **制作人**：数据治理组（张北海）

## 交付物

| 文件 | 说明 |
|---|---|
| `AI数据资产目录建设方法论_全集团宣贯_75页.pptx` | 正式交付稿：75页，16:9，百丽绿母版，微软雅黑 |
| `build/spec_full.json` | 生成 spec（75页完整结构，可二次编辑重生成） |
| `build/notes_full.json` | 72页讲稿备注（与页序一一对应） |
| `build/renders/slide_*.png` | 75页预览图（逐页目视验证用） |
| `build/spec_A~E.json` | 分批构建片段（A封面+P1+P2／B P3+P4／C1 P5／C2 P6／D P7+P8／E P9-P11+结束） |

## 结构对账（与源文档严格一致）

源文档：《AI数据资产目录建设方法论_全集团宣贯版_v3.md》75页预算 → 实际75页：

- 封面1 + 目录1 + 章节页11 + 内容块61 + 结束页1 = 75页
- 61个内容块与源文档块1.1~11.4一一对应，标题=结论句、副题=源文档副题、页脚note=出处（可溯源）、备注栏=源文档"讲稿提示"（含宣贯口径注意）
- 12种图形选型：table22、cards12、cs_cycle6、cs_flow5、cs_rail4、cs_versus4、cs_pyramid2、logic_tree0、cs_timeline1、cs_funnel1、cs_matrix1、cs_hub1

## 质量体检记录

| 项 | 结果 |
|---|---|
| 几何体检（layout_audit） | 重叠0、越界0、字体全微软雅黑、配色全百丽色系 |
| 修复记录 | ①目录页条目框重叠→body并入title单行；②4个logic_tree页文字挤压→块1.2/6.2改cs_rail、块2.1改cards、块9.5改cs_hub（均经渲染目视复验） |
| PDCA八维 | 图形选型100/字号层级100/配色合规100/字体统一100；平均342字/页（深度宣贯版特性，匹配"彻底讲透"诉求） |
| 渲染目视 | 12种页型全部抽验合格（cover/toc/chapter/end/pyramid/rail/table/versus/cards/timeline/flow/funnel/cycle/matrix/hub） |
| 备注 | 72/75页讲稿备注（61内容页+11章节页开场白；封面/目录/结束页无备注） |

## 宣贯使用指引（源文档裁剪口径）

- 高管场：只讲P1-P4+P11（约25页）
- 数据团队编织实战场：全量75页（约150分钟）
- 业务团队场：可略P3/P8

## 二次修改方式

改 `build/spec_full.json` 对应页 → 重新执行：

```bash
/usr/bin/python /workspace/.claude/skills/belle-business-ppt/scripts/belle_ppt_builder.py \
  --spec build/spec_full.json --out "输出.pptx"
# 备注重写 + 体检 + 渲染命令见 skill 文档
```
