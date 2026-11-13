// 数据目录协作体系知识页 → AI数据资产目录分类的重挂接映射（v2.4）
// 挂接原则：条目归入 AI 目录 L4 分类框；知识页保留原版本锚与同步源
import { KNOW_CONTENT } from './platform';

export interface MountEntry {
  id: string; name: string; frame: string;
  points: string[]; source: string; updated: string; origin: string;
}
const K = (id: string, name: string, frame: string, origin: string): MountEntry => {
  const c = KNOW_CONTENT[id] || { updated: '—', source: '—', points: [] };
  return { id, name, frame, points: c.points, source: c.source, updated: c.updated, origin };
};
const SYS = (id: string, name: string, frame: string, points: string[], origin: string): MountEntry =>
  ({ id, name, frame, points, source: origin, updated: '2026-11-13', origin });

// 框定义：训练侧=训练数据集；推理侧=事实数据[结构化/非结构化/关系]、事理模型[本体目录/提示词目录]、推理结果[行动/内容/决策建议]
export const FRAMES = {
  train: [{ key: '训练数据集', entries: () => TRAIN }],
  fact: [
    { key: '结构化数据', entries: () => FACT_STRUCT },
    { key: '非结构化数据', entries: () => FACT_UNSTRUCT },
    { key: '关系数据', entries: () => FACT_REL },
  ],
  model: [
    { key: '本体目录', entries: () => MODEL_ONTO },
    { key: '提示词目录', entries: () => MODEL_PROMPT },
  ],
  infer: [
    { key: 'AI执行的行动', entries: () => INFER_ACTION },
    { key: 'AI生成的内容', entries: () => INFER_CONTENT },
    { key: 'AI给出的决策建议', entries: () => INFER_ADVICE },
  ],
} as const;

// —— 训练数据集 ——
const TRAIN: MountEntry[] = [
  K('evals-golden', '黄金集（评测资产化）', '训练数据集', '04_知识/evals/黄金集/'),
  K('K19', '吞吐基线数据点（D1-D4实测）', '训练数据集', '04_知识/吞吐基线表_V1.md'),
  SYS('corpus-adjud', '裁定语料（164条裁定→规则对）', '训练数据集', ['裁定台账164条：问题/结论/沉淀规则三元组', '决策卡黄金集GS-D01~D05（六段卡few-shot）', '可用于裁定预筛模型SFT/COT训练'], '05_技能底稿/裁定台账.csv'),
];
// —— 事实数据 ——
const FACT_STRUCT: MountEntry[] = [
  K('K01', '目录锚点（614权威源）', '结构化数据', '04_知识/百丽目录锚点.txt'),
  K('K03', '表画像基准（591表）', '结构化数据', '表画像v2终版_20261103.xlsx'),
  K('K04', '混合目录（存量+增强47,375行）', '结构化数据', '业务数据目录_混合20261103.xlsx'),
  K('K05', '词根词典（8域776条）', '结构化数据', '04_知识/词根词典/'),
  K('K06', '补全成品（56,654行）', '结构化数据', '需要挂载表_元数据补全_20261103.xlsx'),
];
const FACT_UNSTRUCT: MountEntry[] = [
  K('domain-pack', '域上下文包（5域Chunk）', '非结构化数据', '04_知识/域上下文包/'),
  SYS('docs-097', '体系架构与指挥手册文档集', '非结构化数据', ['097目录：架构详解/指挥手册/控制论分析/热升级方案', '知识页→Chunk化后供Agent按域检索', '与域包同构：11键结构'], '097人机协同平台/'),
];
const FACT_REL: MountEntry[] = [
  SYS('bo-graph', '业务对象本体图谱（关系事实/GraphRAG）', '关系数据', ['683对象×1188边（Ontos平台 belle_bo_catalog）', '506条证据关系（dev+prod）', '供L3锚点语义检索与关系推理'], 'Ontos平台/业务对象本体图谱'),
  SYS('mount-rel', '混合目录L1-L5挂载关系', '关系数据', ['物理表→L4→L3→L1五级挂载关系47,375行', '与本体图谱同源锚定（K04关系面）'], '业务数据目录_混合20261103'),
];
// —— 事理模型 ——
const MODEL_ONTO: MountEntry[] = [
  K('K16', '规则正本（六族158条·治理本体）', '本体目录', '05_技能底稿/命名治理规则.md'),
  K('K02', 'BI口径本体（华为方法论）', '本体目录', 'bi_口径材料.txt'),
  SYS('l3-list', '百丽业务对象L3清单（453对象）', '本体目录', ['L1×9/L2×51/L3×453实测口径', '与614权威源同源', 'AI目录L3锚点的本体态锚面'], 'K01锚点本体面'),
];
const MODEL_PROMPT: MountEntry[] = [
  K('K14', '质检三包（操作规程）', '提示词目录', '05_技能底稿/qc 规则包/'),
  K('K18', '断言库（AS-01~23判据）', '提示词目录', '05_技能底稿/断言库/README.md'),
  SYS('dispatch-tpl', '派发单/台前发单模板', '提示词目录', ['任务书标准段V1.3（前置咨询/边界核对）', '批次委托发单V1（stage链级联）'], '05_技能底稿/tasks/'),
];
// —— 推理结果 ——
const INFER_ACTION: MountEntry[] = [
  SYS('mul-orders', 'multica建单记录（stage链）', 'AI执行的行动', ['母单+13子任务stage链式建单', '每单派发单随单·台账留痕', '任务库可查实况'], '任务中心发布引擎'),
  SYS('fix-runs', '修复执行记录（按单返工）', 'AI执行的行动', ['fix-runner按质检清单逐条返工', 'git diff T3白名单对账零越权', '幂等重跑零变更'], '03_审计/修复记录'),
];
const INFER_CONTENT: MountEntry[] = [
  SYS('profile-out', '表画像产出（591表十列）', 'AI生成的内容', ['业务412/非业务179判定', '十列画像质检PASS'], '表画像v2'),
  SYS('fill-out', '补全产出（56,654行带来源）', 'AI生成的内容', ['四级优先级补全', '来源列100%标注'], '元数据补全S1'),
  SYS('mount-out', '挂载方案与派发单', 'AI生成的内容', ['五级级联评分方案（三档分sheet）', '人工待办清单48项', '派发单md5留痕'], '任务中心S7/S8'),
];
const INFER_ADVICE: MountEntry[] = [
  SYS('adj-ledger', '裁定台账（164条决策建议）', 'AI给出的决策建议', ['问题/涉及表/结论/沉淀规则闭环', 'R-D2拍板即落规则', '同类问题机器直判率10.1%→100%'], '05_技能底稿/裁定台账.csv'),
  SYS('sim-cards', '沙盘问题卡（P1-P9风险预警）', 'AI给出的决策建议', ['同源互证/死线不足/带外预警', '每卡带规则出处（R-U30/SP7/K19）'], '任务中心沙盘引擎'),
  SYS('dec-cards', '决策卡回执（IM互动卡）', 'AI给出的决策建议', ['S17六段卡·回一个字母', '只改述不改判', '回执即沉淀规则+1'], '驾驶舱IM互动卡片'),
];

export const MOUNT_COUNT = TRAIN.length + FACT_STRUCT.length + FACT_UNSTRUCT.length + FACT_REL.length
  + MODEL_ONTO.length + MODEL_PROMPT.length + INFER_ACTION.length + INFER_CONTENT.length + INFER_ADVICE.length;
