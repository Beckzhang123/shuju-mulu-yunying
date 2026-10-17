# QA 报告 · 批次 D

- 检查时间：2026-10-16
- 检查范围：U09（GFO PartI 草案，90 页，assembled）、U34（LKIF Core 本体论文，21 页）、U35（LKIF 法律本体设计模式论文，21 页，PDF 文件名误标 Hoekstra、实际为 Gangemi 论文）
- 检查工具：python-docx 程序化对账 + 人工语义抽检
- 判定汇总：**U09 PASS ｜ U34 PASS ｜ U35 PASS**（3/3 通过，0 阻塞问题）

---

## 一、检查矩阵

| 检查项 | U09 | U34 | U35 |
|---|---|---|---|
| 1. 看板与产物对账 | PASS | PASS | PASS |
| 2. 页标对账（1→N 连续） | 90/90 连续有序 ✅ | 21/21 连续有序 ✅ | 21/21 连续有序 ✅ |
| 3. 占位符零容忍扫描 | 无真实占位 ✅ | 无 ✅ | 无 ✅ |
| 4. 尾部对账（extract 末 500 字） | 一致 ✅ | 一致 ✅ | 一致 ✅ |
| 5. 准确性抽检（seed=单元号，3 页） | pp.48/60/79 忠实 ✅ | pp.12/17/19 忠实 ✅ | pp.5/11/18 忠实 ✅ |
| 6. 拼接/术语一致性 | p44/45 衔接正常 ✅ | 术语口径与 U35 一致 ✅ | 术语口径与 U34 一致 ✅ |

## 二、看板与产物对账（步骤 1）

| 单元 | board.status | output_docx | 存在 | python-docx 打开 |
|---|---|---|---|---|
| U09 | assembled（两块均已 translated） | `01-顶层本体/GFO/GFO PartI 草案 v1.0.1 (2007)（中文全译）.docx` | ✅ | ✅（1121 段，95,509 字） |
| U34 | translated | `03-行业本体/…/LKIF/LKIF Core 本体论文 (Hoekstra, LOAIT 2008)（中文全译）.docx` | ✅ | ✅（257 段，26,269 字） |
| U35 | translated | `03-行业本体/…/LKIF/LKIF Core 法律领域原则化本体开发 (Hoekstra et al. 2008)（中文全译）.docx` | ✅ | ✅（233 段，20,957 字） |

三者 output_docx 均位于各自 `dir` 指向的源 PDF 目录，命名含"（中文全译）"，符合项目约定。

## 三、页标对账（步骤 2）

- 标记格式统一为 `——— 原文第 N 页 ———`。
- U09：90 个标记，1→90 连续、无缺页、无重复、顺序正确。
- U34：21 个标记，1→21 连续、无缺页、无重复、顺序正确。
- U35：21 个标记，1→21 连续、无缺页、无重复、顺序正确。

## 四、占位符扫描（步骤 3）

扫描 TODO、待补、待译、（略）/（略）/【略】、[TABLE]：

- **U34、U35：零命中。**
- **U09：仅 1 处 "TODO" 命中，经核实为误报**——出现在参考文献 [47]（`Willibald Pschyrembel and Otto Dornblüth … Pschyrembel Klinisches Wörterbuch`，英文文献按惯例保留原文），系作者名 "OttoDorn" 连写后大小写不敏感匹配出 "todo" 子串，非占位符。除此之外零命中。

另注：三单元图片均以 `[图 N：<图注全译>，图见原文档]` 方式处理，图注内容已完整译出，属项目既定的图片处理约定，不计为占位符。

## 五、尾部对账（步骤 4）

- **U09**：extract 末尾为参考文献 [62] ISO TC184/SC4、[63] Wilkerson、[64] Wittgenstein；docx 末 3 段与之一一对应（英文文献保留，正常）。
- **U34**：extract 末尾为 Sowa/Steimann/Uschold×2/Valente 文献条目；docx 末尾逐条对应（英文保留，正常）。
- **U35**：extract 第 21 页为 Figure 11 图注（LegalInformationRealization&Collection CODeP）；docx 末段为该图注的完整中译，语义完整。
- 字量核账：final.zh.md 剔除 Markdown 语法与空白后的纯文本字数（U09 93,308 / U34 24,278 / U35 20,367）与 docx 正文字数同量级且 docx 略多（页标、前置元信息），无内容缺漏迹象。

## 六、准确性抽检（步骤 5，seed=单元号，每单元 3 页）

### U09（seed=9 → 第 48、60、79 页）
- **p48（§11.2 事实与命题）**：role-of/part-of 讨论、plays 依存关系、事实 sui generis、事态与情境理论（infon 译"信息子"）均忠实译出，无漏句；跨页句以"（接上页）"衔接。
- **p60（§17.5.2–17.5.5 各类部分关系）**：`part_S(x,y) =df Set(x)∧Set(y)∧x⊆y` 及 ∀xyuv、∀xy 公理逐字保留；tpart/spart/cpart/matpart/procpart 术语一致（时间体、空间区域、情境体、物质结构）。
- **p79（§19.2.2–19.2.3 与 Sowa 对照）**：物理/抽象范畴、多对多刻画关系、Peirce 第一性/第二性/第三性（独立/相对/中介范畴）语义忠实，引注 [54, p.70] 保留。

### U34（seed=34 → 第 12、17、19 页）
- **p12（角色与行动）**：角色规定性、意向立场脚注（Dennett）内容完整融入正文"脚注 10"；Figure 5 依约定处理。
- **p17（§5 示例与 §6 讨论）**：MinAgeAM 四条 OWL 公理逐字保留；脚注 14（SEAL）、脚注 15（Ontolingua）完整译出；"许可/禁止"道义算子表述准确。
- **p19（参考文献）**：英文条目保留，与 extract 逐条一致（正常）。

### U35（seed=35 → 第 5、11、18 页）
- **p5（法律咨询/规范比较用例）**：SWRL/SPARQL/F-Logic、近似推理、"情境之上的约束的约束"（reification 语境）译法准确；开放结构概念 open-textured concepts 加注原文。
- **p11（CODeP 特化/扩展/组合）**： specializes/expands/composes 三操作定义逐句对应，"向下保守（downward conservative）"表述准确。
- **p18（参考文献）**：英文保留，一致（正常）。

三单元抽检页均语义忠实、无漏句、无编译痕迹，术语首现附英文原词，符合《翻译风格指南》。

## 七、块间拼接与跨单元术语（步骤 6）

### U09 两块组装（chunk-01: 1–44 页，chunk-02: 45–90 页）
- 第 44 页末尾止于"……我们可以表述如下公理："，第 45 页以页码 40 + 公理 `∀x(Pres(x)→∃yz(Proc(y)∧procbd(z,y)∧cpart(x,y))` 起始——与 extract.txt 地面真值的分页位置**逐字一致**，衔接自然。
- 全文（>60 字段落）重复扫描：**零重复**；43–46 页边界带专项扫描：零重复。组装无重叠、无丢段。

### U34/U35 术语口径（两篇为姊妹篇，须一致）
| 英文术语 | U34 译法 | U35 译法 | 一致性 |
|---|---|---|---|
| norm | 规范（17 处，首现"规范（norm）"） | 规范（35 处） | ✅ |
| liability | 责任（3 处，首现"责任（liability）"） | 责任（3 处） | ✅ |
| situation | 情境（34 处） | 情境（20 处） | ✅ |
| reification | ——（源文 0 次，不涉及） | 具体化（10 处，首现附 reification） | ✅ 合规 |
| legal case | ——（源文 0 次，不涉及） | 法律案例（8 处） | ✅ 合规 |
| deontic | 道义（6 处） | ——（源文未用） | ✅ 合规 |

reification/legal case 在 U34 源文中出现 0 次，故 U34 无对应译名不构成口径不一致；两单元共有术语（norm/liability/situation）译法完全统一。

### U35 文件名误标处理
译稿前置部分（第 23 段）含明确译注：**"经与原 PDF 核对，本文实际内容为 Aldo Gangemi 所著 'Design patterns for legal ontology construction'（LOAIT 2008，第 65–85 页），PDF 文件名所标注的作者与主题有误，特此说明。"**——符合本批次任务要求。各页页眉 "Design patterns for legal ontology construction / 82 Aldo Gangemi" 亦与该结论吻合。

## 八、非阻塞观察（供后续批次参考）

1. U35 第 7→8 页页标插在句子中间（"进行具体 ——— 原文第 8 页 ——— 化"）——页标本即标记原始分页位置，属既有约定，不影响阅读与检索。
2. U09 docx（95,509 字）较 final.zh.md（102,712 字符）少约 7K，已核实为 Markdown 语法字符（#/​**/表格线等）剔除所致，非内容缺失。

## 九、结论

| 单元 | 判定 | 问题数 |
|---|---|---|
| U09 | **PASS** | 0 |
| U34 | **PASS** | 0 |
| U35 | **PASS** | 0 |

三个单元看板 qa 字段均已更新为 `{"status": "pass", "issues": [], "checked": "批次D"}`。
