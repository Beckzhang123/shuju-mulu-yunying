# MUL-69 审计说明 · 人工拍板清单skill沉淀（human-adjudication-list）＋四模板编排挂接

委托：南山 2026-11-06（MUL-69，死线 05:10Z）。执行：mount-matcher（MUL-67 清单作者，语境第一手）。

## 交付五件

1. **skill 底稿**：`05_技能底稿/skills/human-adjudication-list/SKILL.md`（目录命名循既有 skills/ 惯例，frontmatter 仿 bdc-template-filling）。内容覆盖任务书七要素：触发条件（四模板交付后仍存人工终审面即触发、随四模板交付物一起输出）；输入契约（裁决辅助包六批/环节8挂起面/权威画像/键清单四件＋P1 基线 git diff --quiet 钉法）；列规范（10列＋六类白话模板＋批注回复格式「同意N号/改挂/并档〔主行〕」）；语言红线（术语括注一次为限/每行具体到表名与候选名/缺中文名如实标注禁编造/≤40字与零改写冲突取零改写）；断言组（键面双向相等不折叠/六类逐键一致/建议零冲突/画像零改写/幂等双跑md5）；**全量复检13项**（南山03:26批示「仔细检查，不要缺漏」后增设，全文写入§8）；教训三条（①副本键建议必须实读主行终态再转述——retail_nc 5键初版「随主行暂不挂」误导：4主行已升级待挂新L4、1主行已判非业务排除；②折叠键展开736−233−304=199＝194＋5副本；③大小写同族键互异）。
2. **四模板编排挂接**：`05_技能底稿/升级方案_四模板交付编排_V1.0.md` 末尾新增「§8 随行交付物：人工拍板清单」（触发/负责人/断言引用 skill），**纯追加6行零删改**（git diff 8933708..工作树实测：无一行删除/修改），既有§1-§7未动（最小改动要求满足）。
3. **云端双层同步（P0）**：`multica skill import --file human-adjudication-list.zip`（本地档案通道，frontmatter 取 name/description）→ 云端对象 **human-adjudication-list**（id `2fa034da-a963-4bd0-84ee-d8544b15e5a8`，status=created 2026-11-06T04:13:04Z）；agent 挂载按编排归属两端 additive `add`：**mount-matcher**（保留既有 catalog-mount）＋**template-formatter**（保留既有 bdc-template-filling）。**逐文件 diff 仓库底稿==云端对象：`skill get --with-content` 回读 content 与仓库 SKILL.md 逐字符相等（3957字符，diff 清零），内容 md5 4b937de448e4**——差异清零后才回帖交付（P0 机制）。
4. **资源编目登记**：`数据目录重构资源编目.xlsx` 技能库新增行 **S08 人工拍板清单制作/human-adjudication-list**（编号顺延 S07→S08、列结构未改，全 sheet 逐格对拍：其余四 sheet 与基线 bffb473 逐格相等，技能库唯一差异=恰新增1行）。
5. **审计三件**：本说明＋`审计/自检与验证脚本_人工拍板清单skill_MUL69.py`＋`审计/自检记录_人工拍板清单skill_MUL69.csv`（B1-B7）。

## 输入基线（P1，开工 re-fetch 复核）

拍板清单@`e40fc8f`｜裁决辅助包@`7374f1c`｜环节8重跑审计说明@`cceefeb`｜四模板交付编排V1.0@`8933708`｜资源编目@`bffb473`｜通用执行纪律@`bffb473`。开工逐一 `git diff --quiet` 零漂移；其中编排与编目两件同时为本任务交付面——交付后核对口径=**纯增量**（编排仅追加§8零删改；编目全sheet逐格相等唯技能库+1行S08），4件纯输入交付后仍零漂移（自检B6）。

## 断言（自检记录 B1-B7，全 PASS）

| 号 | 检查项 | 结果 |
|---|---|---|
| B1 | 云端SKILL.md==仓库底稿逐字符相等（diff清零） | PASS（3957字符==3957字符，md5 4b937de448e4） |
| B2 | 云端对象在册且 name/description==底稿frontmatter | PASS（id=2fa034da…） |
| B3 | 挂载两端在册且保留既有技能 | PASS（mount-matcher 2项含 catalog-mount；template-formatter 2项含 bdc-template-filling） |
| B4 | 编排§8在册（触发/负责人/断言三要素＋技能名引用） | PASS（新增1节，既有§1-§7未动） |
| B5 | 编目S08行在册（编号顺延/5列结构不变/8→9行） | PASS |
| B6 | 输入基线P1：4件纯输入零漂移＋2件交付面纯增量 | PASS（4件零漂移；编排+6行零删改；编目技能库8→9恰新增S08） |
| B7 | 自检记录幂等（脚本双跑 CSV md5 全等） | PASS |

## 幂等

自检脚本双跑（间隔重执行）CSV md5 全等＝`68027b27ac3a84e5240582b82665742e`（脚本内对云端为只读操作，可重复执行；B7 以 B1-B6 全 PASS 为前提）。

## 纪律

开工首步 re-fetch 任务书（rev1 无修订）；白名单点名暂存恰6件（SKILL.md＋编排md＋编目xlsx＋审计3件），`git status --porcelain` 复核后提交；零写库（本次无判定面改动，纯技能/配置沉淀）；mention 链接 ID 经 `multica agent list` 实查（qc-auditor=66d99b2a…、catalog-lead=a26a1fa5…）。
