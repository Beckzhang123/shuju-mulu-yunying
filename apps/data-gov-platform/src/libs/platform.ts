// platform.ts — OPT推理版结构（12A-12E）× 自家体系要素
import { SEATS, SKILLS, KNOWS, WORKFLOWS, RULE_FAMS } from './elements';

// ---------- v1.5: 助理中心三分类 ----------
export const ASSISTANT_CATS: { id: string; name: string; note: string; seats: string[]; subgroups?: { name: string; seats: string[] }[] }[] = [
  { id: 'biz', name: '业务助理', note: '面向业务侧的助理（暂无席位，预留扩展）', seats: [] },
  { id: 'mgmt', name: '管理助理', note: '指挥组：调度·裁决·把关——catalog-lead/architect/vice-lead-quality', seats: ['catalog-lead', 'architect', 'vice-lead-quality'] },
  { id: 'division', name: '分工助理', note: '工序执行·质量闸门·修复·机动·服务（12席）', seats: ['table-profiler', 'meta-completer', 'object-matcher', 'logic-modeler', 'mount-matcher', 'template-formatter', 'qc-auditor', 'qc-2', 'fix-runner', 'fix-runner-2', 'flex-executor-2', 'Mika'],
    subgroups: [
      { name: '工序执行', seats: ['table-profiler', 'meta-completer', 'object-matcher', 'logic-modeler', 'mount-matcher', 'template-formatter'] },
      { name: '质量闸门', seats: ['qc-auditor', 'qc-2'] },
      { name: '修复', seats: ['fix-runner', 'fix-runner-2'] },
      { name: '机动', seats: ['flex-executor-2'] },
      { name: '服务', seats: ['Mika'] },
    ] },
];

// ---------- 席位分组（12B S0-S5两级裁决 → 自家六组，编排泳道用） ----------
export const SEAT_GROUPS: { id: string; name: string; lead: string; desc: string; seats: string[] }[] = [
  { id: 'G0', name: '治理中枢（指挥组）', lead: 'catalog-lead', desc: '任务拆解·专家匹配·技能装配·知识挂载·唯一冲突裁决位', seats: ['catalog-lead', 'architect', 'vice-lead-quality'] },
  { id: 'G1', name: '工序执行组', lead: 'table-profiler', desc: 'S0-S8 产线六道工序专席（判断+交付物）', seats: ['table-profiler', 'meta-completer', 'object-matcher', 'logic-modeler', 'mount-matcher', 'template-formatter'] },
  { id: 'G2', name: '质量闸门组', lead: 'qc-auditor', desc: '独立质检·maker-checker三异（异模型/异上下文/异判据）', seats: ['qc-auditor', 'qc-2'] },
  { id: 'G3', name: '修复组', lead: 'fix-runner', desc: '按质检必改清单逐条返工·只改要求改的', seats: ['fix-runner', 'fix-runner-2'] },
  { id: 'G4', name: '机动组', lead: 'flex-executor-2', desc: '技能包临时授予/收回·G20看板派岗', seats: ['flex-executor-2'] },
  { id: 'G5', name: '服务组', lead: 'Mika', desc: '前台分拣·日报·非生产链服务域', seats: ['Mika'] },
];

// ---------- 技能11域路由入口（12C 两级寻址 → 自家18技能映射） ----------
export interface DomainEntry { id: string; name: string; skills: string[]; note: string }
export const SKILL_DOMAINS: DomainEntry[] = [
  { id: 'D0', name: '治理咨询域', skills: ['system-architecture-design', 'decision-card', 'biz-interview-asking', 'interview-adjudge', 'stage-dispatch-template'], note: '对话/裁定/访谈/发单' },
  { id: 'D1', name: '元数据域', skills: ['metadata-completion', 'scope-diff-tagger'], note: '补全/范围核对' },
  { id: 'D2', name: '数据标准域', skills: ['business-object-identification'], note: '对象判定' },
  { id: 'D3', name: '数据质量域', skills: ['bdc-official-rules-digest', 'verification-skill-template'], note: '平台校验/验证五步' },
  { id: 'D4', name: '数据模型域', skills: ['l4-merge', 'semantic-catalog-match'], note: '实体合并/语义匹配' },
  { id: 'D5', name: '数据集成域', skills: [], note: '预留（对标OPT全域能力面）' },
  { id: 'D6', name: '数据开发域', skills: [], note: '预留' },
  { id: 'D7', name: '主数据域', skills: [], note: '预留' },
  { id: 'D8', name: '数据安全域', skills: [], note: '预留' },
  { id: 'D9', name: '数据资产域', skills: ['table-profile', 'catalog-mount', 'human-adjudication-list', 'bdc-template-filling'], note: '画像/挂载/拍板清单/填表' },
  { id: 'D10', name: '数据生命周期域', skills: [], note: '预留' },
  { id: 'D11', name: '元技能域', skills: ['kongzhilun-methods', 'mention-instant-reply'], note: '方法论/交互' },
];
export const FORM_OF: Record<string, string> = {
  'table-profile': 'SKILL包', 'metadata-completion': 'SKILL包', 'semantic-catalog-match': 'SKILL包',
  'business-object-identification': 'SKILL包', 'l4-merge': 'SKILL包', 'catalog-mount': 'SKILL包',
  'bdc-template-filling': 'SKILL包', 'bdc-official-rules-digest': 'SKILL包', 'human-adjudication-list': 'SKILL包',
  'scope-diff-tagger': 'SKILL包', 'system-architecture-design': 'SKILL包', 'decision-card': '混合',
  'mention-instant-reply': 'SKILL包', 'kongzhilun-methods': 'SKILL包', 'verification-skill-template': 'SKILL包',
  'biz-interview-asking': 'SKILL包', 'interview-adjudge': 'SKILL包', 'stage-dispatch-template': 'CLI命令',
};

// ---------- 知识三层（12D L1/L2/L3 → 自家12知识条分层） ----------
export const KNOW_LAYERS: { id: string; name: string; desc: string; knowIds: string[] }[] = [
  { id: 'L1', name: 'L1 精建层', desc: '深度加工·带版本号与质检记录·结构化检索', knowIds: ['K01', 'K02', 'K03', 'K05', 'K16', 'K18', 'K19'] },
  { id: 'L2', name: 'L2 聚合层', desc: '聚合形态·全文检索·按需挂载', knowIds: ['K04', 'K06', 'K14', 'evals-golden'] },
  { id: 'L3', name: 'L3 私域层', desc: '域注入建设·混合检索·不出客户域', knowIds: ['domain-pack'] },
];
export const KNOW_HEALTH = [
  { id: '活性', value: '83%', line: '≥60%', pass: true, note: '近90天被专家检索引用占比（12D口径）' },
  { id: '时效率', value: '0落后', line: '=0', pass: true, note: '内容版本落后于所依标准的库数' },
  { id: '空库率', value: '0%', line: '=0', pass: true, note: '有效内容为零的库占比' },
];

// ---------- 任务13态收敛9态（12A状态机） ----------
export type TState = '待确认' | '装配中' | '排队' | '执行中' | '等待澄清' | '重试中' | '失败待接管' | '已完成待审定' | '已交付';
export const STATE_FLOW: TState[] = ['待确认', '装配中', '排队', '执行中', '已完成待审定', '已交付'];
export const STATE_COLOR: Record<TState, string> = {
  '待确认': '#ffc94d', '装配中': '#4dd7ff', '排队': '#7d948a', '执行中': '#37e05a',
  '等待澄清': '#ffc94d', '重试中': '#ff9d4d', '失败待接管': '#ff5d5d', '已完成待审定': '#b48cff', '已交付': '#00b900',
};

export interface PTask {
  id: string; name: string; domain: string; tables: number; state: TState; progress: number;
  green: number; yellow: number; red: number; trace: string; deadline: string;
  stations: string[]; note?: string;
}
export const TASKS: PTask[] = [
  { id: 'T-20261112-01', name: '第2.9批·单库290表', domain: '生产制造', tables: 290, state: '执行中', progress: 42, green: 186, yellow: 11, red: 3, trace: 'trc-9f21ab', deadline: '2026-11-14', stations: ['S0', 'S1', 'S2'] },
  { id: 'T-20261112-02', name: '第2.8批·财务291表', domain: '财务', tables: 291, state: '执行中', progress: 67, green: 174, yellow: 9, red: 0, trace: 'trc-4d88c0', deadline: '2026-11-13', stations: ['S2', 'S3', 'S4'] },
  { id: 'T-20261111-03', name: '第2.7批·端到端296表', domain: '跨域', tables: 296, state: '已完成待审定', progress: 100, green: 227, yellow: 11, red: 0, trace: 'trc-77b2e9', deadline: '2026-11-12', stations: ['S5', 'S6', 'S7', 'S8'] },
  { id: 'T-20261110-04', name: '第2.6批·跨域434表', domain: '跨域', tables: 434, state: '已交付', progress: 100, green: 70, yellow: 339, red: 25, trace: 'trc-31aa07', deadline: '2026-11-11', stations: ['S0', 'S1', 'S2', 'S3', 'S4', 'S7', 'S8', 'S9'], note: '终裁70/暂缓339/排除25（三色分流典型样本）' },
  { id: 'T-20261112-05', name: '第3.0批·处女地196表', domain: '跨域', tables: 196, state: '装配中', progress: 8, green: 0, yellow: 0, red: 0, trace: 'trc-c5e610', deadline: '2026-11-16', stations: ['S0'] },
  { id: 'T-20261112-06', name: '元数据补全专项', domain: '信息科技', tables: 62, state: '重试中', progress: 55, green: 40, yellow: 18, red: 4, trace: 'trc-b0f392', deadline: '2026-11-13', stations: ['S1'], note: '同类FAIL第2轮（RETRY-2/3），三轮熔断线在望' },
  { id: 'T-20261112-07', name: '临时字典表清理', domain: '零售', tables: 18, state: '失败待接管', progress: 30, green: 6, yellow: 4, red: 8, trace: 'trc-e17d44', deadline: '2026-11-12', stations: ['S2'], note: '停止报告：断言AS-01连续红·阻塞点=源文件缺中文名列' },
];

// ---------- CLI契约五段式流水（12A → 任务详情审计线） ----------
export interface CliLog { time: string; cmd: string; code: number; msg: string; data: string; trace: string; dur: number; ver: string; who: string }
export const CLI_LOGS: Record<string, CliLog[]> = {
  'T-20261112-01': [
    { time: '11:02:14', cmd: 'orch dispatch create --task 2.9批 --stage 1', code: 0, msg: 'stage chain created, 3 sub-issues', data: '{parent:"iss_9k2", stages:3}', trace: 'trc-9f21ab', dur: 412, ver: '0.8.0', who: 'expert://catalog-lead' },
    { time: '11:04:36', cmd: 'meta complete --source oracle_290 --fill zh', code: 0, msg: '290 tables, 9,134 fields filled', data: '{fill_rate:1.0, source:"存档62%/回填31%/推断7%"}', trace: 'trc-9f21ab', dur: 8821, ver: '1.3.2', who: 'expert://meta-completer' },
    { time: '11:18:02', cmd: 'quality assert --lib AS@A0 --run S1', code: 1, msg: '6 asserts, 1 failed', data: '{AS-01:"FAIL", blank:3, tables:["t_cfg_dict"]}', trace: 'trc-9f21ab', dur: 640, ver: '1.3.2', who: 'expert://qc-auditor' },
    { time: '11:19:40', cmd: 'fix apply --list MUL-401 --scope t_cfg_dict', code: 0, msg: '3 cells patched, zero side-effect', data: '{diff_cells:3, files_touched:1}', trace: 'trc-9f21ab', dur: 205, ver: '1.3.2', who: 'expert://fix-runner' },
  ],
  'T-20261112-07': [
    { time: '09:40:11', cmd: 'profile run --domain 零售 --tables 18', code: 1, msg: '18 tables, 8 blocked', data: '{blocked:8, reason:"缺中文名列(AS-01)"}', trace: 'trc-e17d44', dur: 1980, ver: '1.3.2', who: 'expert://table-profiler' },
    { time: '09:41:02', cmd: 'stop report --rule L2', code: 2, msg: '停滞熔断：同类FAIL×3', data: '{fm:"FM-2.3", retried:3, need:"人工接管"}', trace: 'trc-e17d44', dur: 12, ver: '0.8.0', who: 'expert://catalog-lead' },
  ],
};

// ---------- 1×M×N²×K×C 体系健康五因子（12E） ----------
export const FACTORS = [
  { f: '1', name: '指挥者', value: '1人', metric: '裁决吞吐 2.6条/h', zero: '不会指挥→0', light: 'green' as const },
  { f: 'M', name: '硅基专家', value: '15席', metric: '复核FAIL率 4.2%', zero: '判断质量为零→0', light: 'green' as const },
  { f: 'N²', name: '技能包', value: '18技能', metric: '组合调用率 61%', zero: '50个死包→0', light: 'green' as const },
  { f: 'K', name: '知识质量', value: '12库', metric: '健康度三指标全绿', zero: '库劣质过期→0', light: 'yellow' as const, note: '叙词表层缺位（12A/12D互证）' },
  { f: 'C', name: '比较器', value: '双检异源', metric: '双检差异率→0', zero: '口径不同源→0', light: 'green' as const, note: 'MUL-129教训已闭环' },
];

// ---------- 失败字典/裁定指标 ----------
export const FAIL_DICT = [
  { id: 'FM-1.2', name: '同源互证失效', count: 1, guard: 'V5/R-U30' },
  { id: 'FM-2.3', name: '断言连续红（源缺列）', count: 3, guard: 'AS-01/SP7' },
  { id: 'FM-3.1', name: '范围外键混入', count: 2, guard: 'AS-10' },
  { id: 'FM-4.2', name: '多卷序号断点', count: 1, guard: 'AS-13' },
];
export const ADJ_STATS = { hourly: '2.6条/h', precipitated: 164, machineRate: '10.1%→100%', goldCard: 'G20每2h' };

export const REG_SUM = {
  seats: SEATS.length, skills: SKILLS.length, knows: KNOWS.length,
  rules: RULE_FAMS.reduce((a, b) => a + b.count, 0), stations: WORKFLOWS.length,
};

// ---------- 置信度三段分流（12B） ----------
export const CONF = {
  bands: [
    { id: 'green', range: '>0.8', action: '自动放行（只计数不打扰）', color: '#37e05a' },
    { id: 'yellow', range: '0.6-0.8', action: '复核队列（人机协同）', color: '#ffc94d' },
    { id: 'red', range: '<0.6', action: '拦截（转人工裁决）', color: '#ff5d5d' },
  ],
  thresholds: { metadata: [0.8, 0.6], master: [0.95, 0.75] },
  humanOnly: ['越阈异常', '跨组冲突', '关键人机协同点'],
};

// ---------- v1.4: 统一待办 ----------
export interface Todo { id: string; type: '派单' | '订阅'; title: string; meta: string; due: string; done: boolean }
export const SEED_TODOS: Todo[] = [
  { id: 'td-1', type: '派单', title: '第3.0批·处女地196表 预建S0域级剖析', meta: 'catalog-lead 派发 · 跨域 · 分片3', due: '11-16', done: false },
  { id: 'td-2', type: '派单', title: '第2.8批·财务291表 S3-S4 判定复核', meta: 'object-matcher · 11条QC必改', due: '11-13', done: false },
  { id: 'td-3', type: '派单', title: '元数据补全专项 验收单签署', meta: 'qc-auditor 终检 · 62表', due: '11-13', done: false },
  { id: 'td-4', type: '派单', title: '第2.9批·单库290表 S2画像启动', meta: 'table-profiler · 生产制造域', due: '11-14', done: true },
  { id: 'td-5', type: '订阅', title: '[财务域] 第2.8批进度日报', meta: '订阅源：财务域新批次', due: '每日', done: false },
  { id: 'td-6', type: '订阅', title: '[跨域] 第3.0批裁定动态', meta: '订阅源：跨域新裁定', due: '实时', done: false },
];

// ---------- v1.4: 数据看板 ----------
export const BOARD_PROJECTS = [
  { batch: '2.9批', domain: '生产制造', tables: 290, state: '执行中', progress: 42, deadline: '11-14' },
  { batch: '2.8批', domain: '财务', tables: 291, state: '执行中', progress: 67, deadline: '11-13' },
  { batch: '2.7批', domain: '跨域', tables: 296, state: '待审定', progress: 100, deadline: '11-12' },
  { batch: '2.6批', domain: '跨域', tables: 434, state: '已交付', progress: 100, deadline: '11-11' },
  { batch: '2.5批', domain: '财务系统部', tables: 375, state: '已交付', progress: 100, deadline: '11-10' },
  { batch: '2.4批', domain: '跨域', tables: 224, state: '已交付', progress: 100, deadline: '11-10' },
  { batch: '2.3批', domain: '跨域', tables: 292, state: '已交付', progress: 100, deadline: '11-09' },
  { batch: '2.2批', domain: '跨域', tables: 72, state: '已交付', progress: 100, deadline: '11-09' },
  { batch: '2.1批', domain: '零售ISP', tables: 76, state: '已交付', progress: 100, deadline: '11-09' },
];
export const BOARD_COST = {
  budgetDaily: '1亿 tokens', usedPct: 63, trend: '排产 P0生产60%/P1体系20%/P2回归10%/P3可延10%',
  perTable: '¥0.70/表 → 私有部署(11-11起) ¥0',
  tiers: [
    { name: '重档 122B', seats: '判定/指挥/质检×4席', share: 38 },
    { name: '中档 35B', seats: '工序量产×6席', share: 44 },
    { name: '省档 27B', seats: '修复/机动/交叉×5席', share: 18 },
  ],
  audit: '审计件:交付件 ≈ 1:3（647:~200）',
};
export const BOARD_DEMAND = {
  domains: [{ d: '跨域', n: 1046 }, { d: '财务', n: 666 }, { d: '生产制造', n: 290 }, { d: '零售', n: 76 }],
  trend: '批次表数 76→72→292→224→375→434→296→291→290（九批累计 3,350 表）',
  gap: '需求-交付缺口：196 表（第3.0批处女地在途）｜ 沿袭通道使边际成本递减（表数×5.7 提交数反降）',
};

// ---------- v1.4: IM互动卡片（v2.3 支持 input 型=改参放行） ----------
export interface ImCard {
  id: string; kind: '决策卡' | '风险预警' | '超支预警'; title: string; body: string;
  options?: string[]; advice?: string; level: 'info' | 'warn' | 'danger';
  input?: { placeholder: string };
}
export const SEED_IMCARDS: ImCard[] = [
  { id: 'im-1', kind: '决策卡', title: '第3.0批·196表四族裁定', body: '四族裁定建议：字典族 T2规则挂载｜日志族 EXCLUDE｜业务族 T1挂靠｜孪生族复核。证据：跨族孪生核对3对。', options: ['A 全部采纳', 'B 字典族改T4沿用', 'C 上呈南山终审'], advice: '建议A', level: 'info' },
  { id: 'im-2', kind: '决策卡', title: 'S6双签席位补充裁定', body: '2.8批出现 qc 席位兼任生产面（R-U45），需裁定是否增设 qc-3 专职终检。触发条件：双席在途>6 持续3天。', options: ['A 增设qc-3', 'B 维持双席+平衡路由', 'C 触发式备编'], advice: '建议C（触发式）', level: 'info' },
  { id: 'im-3', kind: '风险预警', title: '🔴 同源互证风险', body: '某编排草案 S6 双签两席同为 Qwen3.5-122B——互证失效（R-U30）。沙盘已拦截，需人工调整席位。', options: ['升级给catalog-lead', '忽略'], level: 'danger' },
  { id: 'im-4', kind: '风险预警', title: '🟡 死线余量不足', body: '第2.8批 K19 估窗 18.7h > 死线余量 12h。建议加分片或顺延一天（SP7 三轮上限）。', options: ['顺延一天', '加分片', '忽略'], level: 'warn' },
  { id: 'im-5', kind: '超支预警', title: '🟡 Token 预算 63%', body: '今日已耗 6,300 万/1 亿。按排产矩阵 P3 可延任务建议转夜间谷时（R-O4）。80% 触发自动停 P3。', options: ['确认转夜间', '忽略'], level: 'warn' },
  { id: 'im-6', kind: '决策卡', title: '改参放行 · S7 挂载方案阈值', body: 'AI 建议 margin<10 转人工的阈值收紧为 <8（本轮 3 表贴边）。人可改参数后放行——回复值将覆盖 AI 调用入参。', input: { placeholder: '输入新阈值，如 8' }, advice: '默认建议 8', level: 'info' },
];

// ---------- v2.1: 知识目录树与内容包（对标数据目录：三层>七类>库） ----------
export interface KnowCat { name: string; libs: string[] }
export const KNOW_TREE: { layer: string; layerName: string; cats: KnowCat[] }[] = [
  { layer: 'L1', layerName: 'L1 精建层', cats: [
    { name: '方法论标准', libs: ['K02', 'K16', 'K18'] },
    { name: '模板库', libs: ['K03'] },
    { name: '通用知识', libs: ['K01', 'K05', 'K19'] },
  ] },
  { layer: 'L2', layerName: 'L2 聚合层', cats: [
    { name: '行业白皮书与行标', libs: ['K14'] },
    { name: '通用知识', libs: ['K04', 'K06'] },
  ] },
  { layer: 'L3', layerName: 'L3 私域层', cats: [
    { name: '企业私域', libs: ['domain-pack', 'evals-golden'] },
  ] },
];
export const KNOW_CONTENT: Record<string, { updated: string; source: string; points: string[] }> = {
  K01: { updated: '2026-11-12', source: '04_知识/百丽目录锚点.txt（614权威源）', points: ['实测口径 L1×9 ｜ L2×51 ｜ L2-1×50 ｜ L3×453', 'README 已注记与旧文档 59/614 口径差异，待上游裁定', '作用：全判定面对齐基准（S3/S4 锚点）'] },
  K02: { updated: '2026-11-12', source: '华为封装版 p32-p47 + 3A p8-p55', points: ['BI=业务要素/业务项的权威口径出处（物理表→BI归纳路径）', 'p45：BI 是 L3 承载的业务信息单元', 'p97：见表画像规则总结引用'] },
  K03: { updated: '2026-11-03', source: '表画像v2终版_20261103.xlsx（591表）', points: ['591 表 × 10 列已质检 PASS', '业务表 412 ｜ 非业务表 179', '零售试点 7 表逐行对账用基准'] },
  K04: { updated: '2026-11-03', source: '业务数据目录_混合20261103.xlsx', points: ['46,443 存档行 + 932 增强行 = 47,375 行 × 27 列', 'L1-L5 层级 + 挂载关系全量', '环节8 L0 显式登记直查源（挂载五级级联 99 分档）'] },
  K05: { updated: '2026-11-12', source: '04_知识/词根词典/（8域CSV）', points: ['8 个 L1 域 776 条词根：财务169/零售154/生产143/人资95/预算92/信科62/商采52/品牌9', '源=在挂快照 59,630 行；频率≥3 且 60% 中文名一致', '源快照更新即幂等重建（SOP：metadata-completion §5.5）'] },
  K06: { updated: '2026-11-03', source: '需要挂载表_元数据补全_20261103.xlsx', points: ['56,654 行 × 10 列（补全后全量）', '补全明细 1,883×7 ｜ 数据库 L1L2 建议 64×7', '新域补全的对账基准 + business_system_name 信号'] },
  K14: { updated: '2026-11-07', source: '05_技能底稿/qc 规则包/（规则版本 K16@acf8399）', points: ['三层结构：A 机械面自证 / B 语义抽检 / C 全局一致', '自证件五列契约：编号/断言/期望/结论/实测', '抽检率下限 25% 任何档不降穿 ｜ 三包分界 qc-meta S0-S2 / qc-model S3-S6 / qc-template S7-S9', 'R-N1/N2/N3 = 固定 FAIL 项（各附首例 fixture）'] },
  K16: { updated: '2026-11-11', source: '05_技能底稿/命名治理规则.md（1,247行/178KB）', points: ['六族 158 条定义段：R-N36 ｜ R-A63 ｜ SP7 ｜ R-D2 ｜ R-O4 ｜ R-U46', '版本锚=K16@commit（派发单必引）', '四层落盘：正本+台账+技能必读节+云端（hash 逐字节相等）', 'R-U22 已三层分离瘦身（原则/判定函数/判例）'] },
  K18: { updated: '2026-11-10', source: '05_技能底稿/断言库/README.md（版本A0）', points: ['AS-01~AS-23 全体系唯一机械面断言正本', 'S8 自证件与 S9 终检同库同版本（灭 MUL-129 口径差）', '防盗门两条：无反例不入库（双转验证）｜ 断言在库≠被执行（须逐条报已调/未调）'] },
  K19: { updated: '2026-11-10', source: '04_知识/吞吐基线表_V1.md', points: ['公式：循环轮次≈2+跨库数/6（同域聚簇×0.6）', '最小窗口≈表数×4min×轮次^0.5/并行席+2h 质检尾', '硬约束：>200表分片≥3 ｜ >2批并行 qc池≥2', '四实测点 D1-D4（76表13h→224表11h）'] },
  'domain-pack': { updated: '2026-11-12', source: '04_知识/域上下文包/（5域JSON+索引）', points: ['5 域 JSON（零售/财务/信科/生产/商采），11 键：锚点/在挂索引/语境词表/域级档/缺口', 'L4 索引 5 CSV 共 2,654 行', '版本号=内容确定性计算（重建幂等）｜ S0 派发/同域共享'] },
  'evals-golden': { updated: '2026-11-11', source: '04_知识/evals/黄金集/', points: ['35 条用例（建集30+滚动扩充：快12/中12/慢6）', 'FAIL 反例 9 条 ｜ 2 份模型切换回归报告（deepseek/qwen）', '触发器=git 监听技能/指令变更自动回归；通过率<100% 不得上线'] },
};

// ---------- v2.1: 自定义助理/技能的存储契约 ----------
export interface CustomAgent {
  id: string; name: string; desc: string; cat: '业务助理' | '管理助理' | '分工助理';
  model: string; skills: string[]; knowledge: string[];
  instructions: string; starters: { label: string; prompt: string }[];
  access: '仅自己' | '整个工作区' | '指定成员'; concurrency: number; custom: true;
}
export interface CustomSkill {
  id: string; name: string; desc: string; domain: string; form: string;
  body: string; files: string[]; version: string; custom: true;
}

// ---------- v2.2: 华为AI数据资产目录框架（理论校正版） ----------
export type L4Type = '训练数据集' | '事实' | '事理模型' | '推理结果';
export type L5Unit = '文件' | 'Chunk' | '字段' | 'Triple' | '单条语义' | '推理实例';
export interface AiAsset {
  id: string; name: string; l4: L4Type; l4sub: string; l5: L5Unit[];
  owner: string; version: string; privacyTag: '公开' | '内部' | '高密';
  admit: { quality: boolean; owner: boolean; privacy: boolean; source: boolean }; // 准入四规则
  links?: string[]; // 推理结果四关联
  audit?: string; updated: string; scale: string;
  points: string[]; source: string;
}
export const AI_L1L2L3: { l1: string; l2: string[]; l3: { name: string; mode: '任务态' | '本体态' }[] }[] = [
  { l1: '数据资源域', l2: ['存量目录', '元数据'],
    l3: [{ name: '目录挂载任务', mode: '任务态' }, { name: '百丽业务对象', mode: '本体态' }, { name: '元数据补全任务', mode: '任务态' }] },
  { l1: '能力与规则域', l2: ['技能资产', '规则与断言'],
    l3: [{ name: '表画像任务', mode: '任务态' }, { name: '挂载事理', mode: '本体态' }, { name: '质检任务', mode: '任务态' }] },
  { l1: '反馈与语义域', l2: ['评测与回流', '域语义'],
    l3: [{ name: '黄金集评测任务', mode: '任务态' }, { name: '域语义模型', mode: '本体态' }] },
];
export const AI_ASSETS: AiAsset[] = [
  { id: 'K04', name: '混合目录（存量+增强）', l4: '事实', l4sub: '结构化事实', l5: ['字段', '文件'],
    owner: 'catalog-lead', version: '20261103', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-03', scale: '47,375行×27列', points: ['46,443 存档 + 932 增强', 'L1-L5 挂载关系全量', '环节8 L0 显式登记直查源'], source: '业务数据目录_混合20261103' },
  { id: 'K06', name: '补全成品', l4: '事实', l4sub: '结构化事实', l5: ['字段'],
    owner: 'meta-completer', version: '20261103', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-03', scale: '56,654行×10列', points: ['补全后全量', '补全明细1,883×7', 'business_system_name 信号源'], source: '需要挂载表_元数据补全' },
  { id: 'K05', name: '词根词典', l4: '事实', l4sub: '结构化事实', l5: ['字段'],
    owner: 'meta-completer', version: '776条-8域', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-12', scale: '8域776条', points: ['财务169/零售154/生产143…', '源快照59,630行幂等重建', 'S1推断通道词典'], source: '词根词典/8域CSV' },
  { id: 'K01', name: '目录锚点（614权威源）', l4: '事实', l4sub: '结构化事实', l5: ['字段'],
    owner: 'catalog-lead', version: '614', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-12', scale: 'L1×9/L2×51/L3×453', points: ['全判定面对齐基准', '与旧口径59/614差异待上游裁定'], source: '百丽目录锚点.txt' },
  { id: 'K03', name: '表画像基准', l4: '事实', l4sub: '结构化事实', l5: ['文件'],
    owner: 'table-profiler', version: 'v2-20261103', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-03', scale: '591表×10列', points: ['业务412/非业务179', '质检PASS对账基准'], source: '表画像v2终版' },
  { id: 'domain-pack', name: '域上下文包', l4: '事实', l4sub: '非结构化事实', l5: ['Chunk', '单条语义'],
    owner: 'architect', version: '内容寻址', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-12', scale: '5域JSON+2654行索引', points: ['11键：锚点/索引/词表/缺口', '版本=内容确定性计算'], source: '域上下文包/' },
  { id: 'evals-golden', name: '黄金集（评测资产化）', l4: '训练数据集', l4sub: '评测集（SFT/COT验证用）', l5: ['文件', '单条语义'],
    owner: 'vice-lead-quality', version: '35用例', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-11', scale: '快12/中12/慢6+反例9', points: ['变更自动回归触发器', '通过率<100%不得上线', '2份模型切换回归报告'], source: 'evals/黄金集/' },
  { id: 'K19', name: '吞吐基线数据点', l4: '训练数据集', l4sub: '实测基线（D1-D4）', l5: ['字段'],
    owner: 'catalog-lead', version: 'V1', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-10', scale: '4实测点', points: ['76表13h→224表11h', '轮次≈2+跨库/6公式源'], source: '吞吐基线表_V1' },
  { id: 'K16', name: '规则正本（六族158条）', l4: '事理模型', l4sub: '命名治理/裁定规则', l5: ['单条语义', 'Triple'],
    owner: 'catalog-lead', version: 'K16@commit', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-11', scale: 'R-N36/R-A63/SP7/R-D2/R-O4/R-U46', points: ['版本锚=commit', '四层落盘hash相等', 'R-U22三层分离样板'], source: '命名治理规则.md' },
  { id: 'K18', name: '断言库（AS-01~23）', l4: '事理模型', l4sub: '机械面判据', l5: ['单条语义'],
    owner: 'qc-auditor', version: 'A0-20261110', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-10', scale: '23条断言', points: ['S8/S9同库同版本', '无反例不入库（双转验证）', '断言在库≠被执行'], source: '断言库/README' },
  { id: 'K14', name: '质检三包规则', l4: '事理模型', l4sub: 'qc-meta/model/template', l5: ['单条语义', '文件'],
    owner: 'qc-auditor', version: 'K16@acf8399', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-07', scale: '三包+总纲', points: ['抽检≥25%不降穿', 'R-N1/2/3固定FAIL项', '自证件五列契约'], source: 'qc 规则包/' },
  { id: 'K02', name: 'BI口径（华为方法论）', l4: '事理模型', l4sub: '业务要素口径', l5: ['单条语义'],
    owner: 'table-profiler', version: 'p32-p47', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: '2026-11-12', scale: '封装版+3A', points: ['BI=业务要素权威口径', '物理表→BI归纳路径'], source: 'bi_口径材料' },
  { id: 'ADJ', name: '裁定台账（164条）', l4: '推理结果', l4sub: '裁定实例', l5: ['推理实例'],
    owner: 'catalog-lead', version: '滚动', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ['来源任务(MUL)', '事理(沉淀规则R-xx)', '行动(规则入库)', '评测(同类直判率)'],
    audit: '可审计：台账钉commit可复跑', updated: '2026-11-11', scale: 'ADJ-01~164',
    points: ['问题/结论/沉淀规则闭环', '拍板→R-D2立即落规则', '同类问题机器直判R-A1~A5'], source: '裁定台账.csv' },
  { id: 'SIM', name: '沙盘预演问题卡', l4: '推理结果', l4sub: '风险预测实例', l5: ['推理实例'],
    owner: 'architect', version: 'P1-P9', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ['来源任务(编排草案)', '事理(K19/R-U30依据)', '行动(调整席位/分片)', '评测(验证门V5/V6/V7)'],
    audit: '可解释：每卡带规则出处', updated: '2026-11-13', scale: '9类预测',
    points: ['同源互证P2(R-U30)', '死线不足P7(SP7)', '带外预警P9(K19实测带)'], source: '任务中心沙盘引擎' },
  { id: 'DECISION', name: '决策卡回执（IM卡）', l4: '推理结果', l4sub: '决策建议实例', l5: ['推理实例'],
    owner: 'Mika', version: 'S17六段卡', privacyTag: '内部',
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ['来源任务(待裁定事项)', '事理(六段卡结构)', '行动(选项A/B/C)', '评测(沉淀规则计数)'],
    audit: '可控：只改述不改判', updated: '2026-11-13', scale: '2张在办',
    points: ['R-D1回一个字母', '回执即沉淀规则+1', '四族裁定/S6增席等实例'], source: '驾驶舱IM卡' },
];
