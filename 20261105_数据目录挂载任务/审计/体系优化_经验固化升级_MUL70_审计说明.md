# 体系优化：MUL-28~67 经验固化升级 审计说明（MUL-70·南山委托 2026-11-06）

体系类任务不建独立任务夹（MUL-19 口径）；本说明落共享审计目录，评论留痕为正本。

## 1. 修订台账（底稿修订计数：修订 6 件＋新建 2 件＋索引 1 行）

| # | 落点 | 动作 | 内容 |
|---|---|---|---|
| 1 | 05_技能底稿/agents/catalog-lead.md | 追加 1 块 3 条 | 台前直执例外（MUL-19 例例外延·3003 表标注先例 01a1aedc）／时限压缩标准档 90→30（裁仪式面不裁硬门＋失败快报 T-5，先例 01a1ae8c）／预判类问询口径（区间＋假设＋数据面依据，先例 L3/L4 预判 230~238） |
| 2 | 05_技能底稿/agents/qc-auditor.md | 追加 1 块 2 条 | 裁定钉 commit hash（PASS @<hash>）／交付后修订增量复检（范围声明先行＋对已 PASS 基版逐格 diff 恰 N 行零旁损；先例 MUL-67 b994352→e40fc8f 并行） |
| 3 | 05_技能底稿/agents/mount-matcher.md | 追加 1 条 | 副本键/挂起键转述必须实读主行终态（先例 MUL-67 e40fc8f retail_nc 5 键：4 升级/1 排除） |
| 4 | 05_技能底稿/agents/template-formatter.md | 追加 1 条 | 同上（填写件面，双选项不代裁决） |
| 5 | 05_技能底稿/skills/scope-diff-tagger/SKILL.md | 新建 | 附件范围差集标注 skill：精确（库,表）匹配零归一、同名异库两档标签、重复组诊断（同任务内重复/双采集任务 21 组）、双口径计数汇报模板、台前直执合规清单、硬断言 4 条；经验源=3003 表标注（MUL-28 评论 01a1aedc）＋双采集 21 组导出 |
| 6 | 05_技能底稿/skills/bdc-template-filling/SKILL.md | §1 追加 ⑤ 分支 | 逻辑实体导入件：官方模板 26 列/数据行 3 起/必填三列/枚举留空红线/行粒度=实体×属性×字段/同名预检/无终锚整 L4 暂缓桶＋行级暂缓两桶分列；断言五条；先例 51e796c（223 L4/11,397 行四硬门全绿）；MUL-69 human-adjudication-list 实读确认不覆盖本分支，故落本技能 |
| 7 | 04_知识/画像三面分层与全覆盖对账_V1.0.md | 新建 | 三面分层（主链593/扩范围898/C档重跑731、重叠726、并集=1,496=环节2键全集双向断言）；同名跨库折叠三口径（1,496/1,226/1,222，本容器对输入件 56,653 行独立复算一致 2026-11-06）；"交付物行数≠覆盖面"教训（MUL-55 必改④链：90 新建 L4 引用无③申请） |
| 8 | 04_知识/README.md | 索引 +1 行 | 上件登记 |
| 9 | 05_技能底稿/通用执行纪律.md | 追加 3 条 | 任务书计数串程序化导出（MUL-67 86/18/1/39/8/42 配对错位，作者之责）／冲突断言取零改写（MUL-67 ≤40字 vs 零改写裁定先例 01a1aef1）／范围/覆盖类问询三步答复模板（双口径→三桶→证据落点） |
| 10 | 数据目录重构资源编目.xlsx | 10 格 | 技能库 S06 核心条款追加（逻辑实体导入件分支）＋S09 新行（scope-diff-tagger）＋知识库 K10 新行（画像三面分层与全覆盖对账）；逐格 diff=恰 10 格零旁损（vs HEAD 实测） |

## 2. 双层同步证据（P0，全部清零）

| 对象 | 云端端点 | 仓库 md5（8ch） | 云端 md5（8ch） | 结果 |
|---|---|---|---|---|
| catalog-lead.md | agent update a26a1fa5 | afa7013b | afa7013b | ZERO-DIFF |
| qc-auditor.md | agent update 66d99b2a | 6c988a5c | 6c988a5c | ZERO-DIFF |
| mount-matcher.md | agent update ce9ba0f9 | a5036eda | a5036eda | ZERO-DIFF |
| template-formatter.md | agent update fbf86c30 | dbcea0ca | dbcea0ca | ZERO-DIFF |
| bdc-template-filling | skill update 15f7f1ca | a30e071a | a30e071a | ZERO-DIFF |
| scope-diff-tagger | skill create 241063c1-1bed-4ebe-9119-5a5d7678eb52 | 24ddd2da | 24ddd2da | ZERO-DIFF |

云端技能挂载：scope-diff-tagger → catalog-lead＋qc-auditor（agent skills add ×2，additive 不替换既有挂载；先例 MUL-69 双端挂载口径）。逐文件 diff 仓库==云端逐字节全等（agent 指令端点不保留尾随换行，仓库底稿随云归一无尾随换行——cbfa19b 口径）。

## 3. 并行链共存与幂等

- 白名单点名暂存恰 11 件（本说明在内），禁 git add -A/.（并行 MUL-69 链 8f69e1e/8cef5ea 本轮运行中途落库，开工时其 S08 为未提交 WIP，编目构建即以 HEAD 版为底本+仅本任务 10 格，提交前后均零混入；实测 git diff 编目=恰 10 格）。
- 幂等口径：本轮修订均为一次追加/新建，无破坏性改写；重跑前以本表逐件 diff 为零变更基准（已追加块含（MUL-70 南山委托沉淀/固化）标记可识别，重跑不重复追加）。
- 零写库：全程无平台业务库写入。
- 对外通道：commit 落共享真源仓库 catalog-workspace（本容器 git cat-file 可取即交付自证成立）；GitHub 收官 push 由 catalog-lead 统一执行（角色分工）。

## 4. 输入基线（P1）

- agents/各文件与通用执行纪律.md @ `bffb473`（开工实读，re-fetch 复核）；升级方案_四模板交付编排 @ `8933708`；资源编目.xlsx 开工时点=@`7b79414`（MUL-69 未落库时点，其落库后改以新 HEAD 为底本重建，diff 面仍恰本任务 10 格）；3003 标注留痕=MUL-28 评论 01a1aedc（2026-11-06 03:17Z）；MUL-67 全链=01a1aed5 评论流（01a1aee4/01a1aef0/01a1aef1/01a1aef5/01a1aeff）。
- 任务书逐项执行核对：A①②③（catalog-lead 3 条）✓／A②（qc-auditor）✓／A③（mount-matcher+template-formatter）✓／B④（scope-diff-tagger 新 skill）✓／B⑤（逻辑实体导入件分支）✓／C⑥（知识文档+README）✓／D⑦（纪律 3 条）✓／E⑧（双层清零＋编目＋commit＋审计）✓。清单外未自行扩大范围。
