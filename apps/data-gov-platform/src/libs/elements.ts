// elements.ts — 要素注册表（源自 数据/elements.json registry-20261112，与容器版同源）
export interface Seat { id: string; name: string; role: string; tier: string; model: string; skills: string[] }
export interface Model { id: string; tier: string; use: string }
export interface Skill { id: string; name: string; station: string[]; out: string }
export interface Know { id: string; name: string; version: string; scale: string }
export interface RuleFam { id: string; name: string; count: number; anchor: string }
export interface Assert { id: string; name: string }
export interface Tool { id: string; name: string; use: string }
export interface Tpl { id: string; name: string; cols: number; required: boolean }
export interface KRef { id: string; version: string }
export interface WF {
  id: string; name: string; seats: string[]; dual?: boolean; skills: string[];
  knowledge: KRef[]; rules: string[]; tools: string[]; tier: string; duration_min: number; outputs: string;
}

export const SEATS: Seat[] = [
  { id: 'catalog-lead', name: '正队长·判定面总控', role: '指挥', tier: '重', model: 'Qwen3.5-122B-A10B', skills: ['system-architecture-design', 'scope-diff-tagger', 'decision-card', 'mention-instant-reply'] },
  { id: 'architect', name: '副队长①·执行面', role: '指挥', tier: '重', model: 'Qwen3.5-122B-A10B', skills: ['system-architecture-design', 'decision-card'] },
  { id: 'vice-lead-quality', name: '副队长②·质量修复面', role: '指挥', tier: '中', model: 'Qwen3.6-35B-A3B', skills: [] },
  { id: 'table-profiler', name: '工序专员·画像', role: '专员', tier: '中', model: 'Qwen3.6-35B-A3B', skills: ['table-profile'] },
  { id: 'meta-completer', name: '工序专员·补全', role: '专员', tier: '中', model: 'Qwen3.6-35B-A3B', skills: ['metadata-completion'] },
  { id: 'object-matcher', name: '工序专员·判定', role: '专员', tier: '重', model: 'Qwen3.5-122B-A10B', skills: ['business-object-identification', 'semantic-catalog-match'] },
  { id: 'logic-modeler', name: '工序专员·建模', role: '专员', tier: '中', model: 'Qwen3.6-35B-A3B', skills: ['l4-merge'] },
  { id: 'mount-matcher', name: '工序专员·挂载', role: '专员', tier: '中', model: 'Qwen3.6-35B-A3B', skills: ['catalog-mount', 'human-adjudication-list'] },
  { id: 'template-formatter', name: '工序专员·填表', role: '专员', tier: '中', model: 'Qwen3.6-35B-A3B', skills: ['bdc-template-filling'] },
  { id: 'qc-auditor', name: '质检员①·首席', role: '质检', tier: '重', model: 'Qwen3.5-122B-A10B', skills: ['bdc-official-rules-digest', 'scope-diff-tagger'] },
  { id: 'qc-2', name: '质检员②·交叉', role: '质检', tier: '省', model: 'Qwen3.8-27B', skills: ['bdc-official-rules-digest', 'scope-diff-tagger'] },
  { id: 'fix-runner', name: '修理工①', role: '修复', tier: '省', model: 'Qwen3.8-27B', skills: [] },
  { id: 'fix-runner-2', name: '修理工②', role: '修复', tier: '省', model: 'Qwen3.8-27B', skills: [] },
  { id: 'flex-executor-2', name: '机动席②', role: '机动', tier: '省', model: 'Qwen3.8-27B', skills: [] },
  { id: 'Mika', name: '前台幕僚长', role: '前台', tier: '重', model: 'Qwen3.5-122B-A10B', skills: ['mention-instant-reply'] },
];
export const MODELS: Model[] = [
  { id: 'Qwen3.5-122B-A10B', tier: '重', use: '判定/指挥/质检' },
  { id: 'Qwen3-235B-A22B-2507', tier: '重旗舰', use: '纯深度推理' },
  { id: 'Qwen3.6-35B-A3B', tier: '中', use: '量产并发10' },
  { id: 'Qwen3.8-27B', tier: '省', use: '精确执行/交叉终检' },
  { id: 'Qwen2.5-32B-Instruct', tier: '中稳健', use: '批量画像/规则执行' },
  { id: 'Qwen2.5-VL-32B-AWQ', tier: '视觉', use: '截图核验' },
  { id: 'Qwen3-Embedding-0.6B', tier: '非对话', use: 'S3向量索引' },
  { id: 'Qwen3-Reranker-0.6B', tier: '非对话', use: 'S3召回精排' },
  { id: 'StartLux-Decision-v1.1', tier: '裁定试点', use: '裁定卡预筛' },
];
export const SKILLS: Skill[] = [
  { id: 'table-profile', name: '表画像', station: ['S0', 'S2'], out: '十列画像' },
  { id: 'metadata-completion', name: '补中文名', station: ['S1'], out: '12列CSV' },
  { id: 'semantic-catalog-match', name: '语义匹配(召回)', station: ['S3'], out: 'top-k候选+证据链' },
  { id: 'business-object-identification', name: '业务对象判定', station: ['S3', 'S4'], out: '四件套' },
  { id: 'l4-merge', name: '实体合并', station: ['S5', 'S6'], out: 'L4对比报告' },
  { id: 'catalog-mount', name: '挂载定位', station: ['S7'], out: '挂接方案三sheet' },
  { id: 'bdc-template-filling', name: '填标准表', station: ['S8'], out: '两模板填写件' },
  { id: 'bdc-official-rules-digest', name: '平台校验速查', station: ['S9'], out: '终检报告' },
  { id: 'human-adjudication-list', name: '写拍板清单', station: ['S7'], out: '人工拍板清单' },
  { id: 'scope-diff-tagger', name: '范围核对', station: ['台前'], out: '范围标注件' },
  { id: 'system-architecture-design', name: '队伍设计', station: ['体系'], out: '架构报告' },
  { id: 'decision-card', name: '决策卡', station: ['裁定'], out: '六段卡+回字母' },
  { id: 'mention-instant-reply', name: '点名秒回', station: ['IM'], out: '单轮闭环' },
  { id: 'kongzhilun-methods', name: '控制论方法卡', station: ['方法论'], out: '23卡路由' },
  { id: 'verification-skill-template', name: '验证五步', station: ['验证'], out: '验证报告' },
  { id: 'biz-interview-asking', name: '业务访谈提问', station: ['S3前'], out: '访谈记录' },
  { id: 'interview-adjudge', name: '访谈归纳挂载', station: ['S3/S7桥'], out: '访谈挂载行' },
  { id: 'stage-dispatch-template', name: '台前发单', station: ['发单'], out: 'stage链建单' },
];
export const KNOWS: Know[] = [
  { id: 'K01', name: '目录锚点', version: '614', scale: 'L1×9/L2×51/L3×453' },
  { id: 'K02', name: 'BI口径材料', version: '华为封装p32-47', scale: '权威出处' },
  { id: 'K03', name: '表画像基准', version: 'v2-20261103', scale: '591表×10列' },
  { id: 'K04', name: '混合目录', version: '20261103', scale: '47,375行×27列' },
  { id: 'K05', name: '词根词典', version: '776条-8域', scale: '源快照59,630行' },
  { id: 'K06', name: '补全成品', version: '20261103', scale: '56,654行×10列' },
  { id: 'K14', name: '质检三包', version: 'K16@commit', scale: 'qc-meta/model/template' },
  { id: 'K16', name: '规则正本', version: 'K16@commit', scale: '158条定义段' },
  { id: 'K18', name: '断言库', version: 'A0-20261110', scale: 'AS-01~23' },
  { id: 'K19', name: '吞吐基线', version: 'V1', scale: '轮次≈2+跨库/6' },
  { id: 'domain-pack', name: '域上下文包', version: '内容寻址', scale: '5域JSON+2654行索引' },
  { id: 'evals-golden', name: 'evals黄金集', version: '35用例', scale: '变更自动回归' },
];
export const RULE_FAMS: RuleFam[] = [
  { id: 'R-N', name: '命名归位族', count: 36, anchor: 'K16@commit' },
  { id: 'R-A', name: '挂载裁定族', count: 63, anchor: 'K16@commit' },
  { id: 'SP', name: '工序强化族', count: 7, anchor: 'S1-S7逐条' },
  { id: 'R-D', name: '交付红线族', count: 2, anchor: '死线铁律' },
  { id: 'R-O', name: '成本优化族', count: 4, anchor: '执行规范' },
  { id: 'R-U', name: '通用纪律族', count: 46, anchor: '通用执行纪律.md' },
];
export const ASSERTS: Assert[] = [
  { id: 'AS-01', name: '补全率100%' }, { id: 'AS-02', name: '名称字符集' },
  { id: 'AS-03', name: '行数对账' }, { id: 'AS-04', name: '必填零空' },
  { id: 'AS-05', name: '枚举全量' }, { id: 'AS-06', name: '条件互斥' },
  { id: 'AS-07', name: '示例行清零' }, { id: 'AS-08', name: '同名预检留痕' },
  { id: 'AS-09', name: '幂等重跑' }, { id: 'AS-10', name: '范围双向' },
  { id: 'AS-11', name: '双视图对账' }, { id: 'AS-12', name: 'md5回读' },
  { id: 'AS-13', name: '多卷序号连续' }, { id: 'AS-14', name: '差异行号回算' },
  { id: 'AS-15', name: '豁免清单双向' }, { id: 'AS-16', name: '判据解析覆盖' },
  { id: 'AS-17', name: '结论标签互斥' }, { id: 'AS-18', name: '规则引用闭合' },
  { id: 'AS-19', name: '对真源逐格' }, { id: 'AS-20', name: '断言不空转' },
  { id: 'AS-21', name: '终裁7值闭合' }, { id: 'AS-22', name: '缺失值两桶' },
  { id: 'AS-23', name: '判据对终态求值' },
];
export const TOOLS: Tool[] = [
  { id: 'T01', name: 'multica CLI', use: '任务总线' },
  { id: 'T02', name: '工程仓库git', use: '产物真源' },
  { id: 'T03', name: 'Python3+pandas', use: '断言执行底座' },
  { id: 'T04', name: 'Workflow Handoff', use: 'in_review自动派检' },
  { id: 'T05', name: 'Autopilot', use: '定时触发' },
  { id: 'T06', name: 'Javis env-var', use: '凭证灾备' },
  { id: 'T07', name: '机械面全量检查', use: '八类机械检查' },
  { id: 'T08', name: '键索引切片', use: '大件切片' },
  { id: 'T09', name: '域上下文包', use: '同域共享包' },
  { id: 'T10', name: '飞书直投', use: '停摆上报' },
];
export const TPLS: Tpl[] = [
  { id: 'TPL-L3', name: 'L3变更申请', cols: 9, required: true },
  { id: 'TPL-L4L5', name: 'L4L5变更申请', cols: 12, required: true },
  { id: 'TPL-DISPATCH', name: '派发单V1.3', cols: 0, required: true },
  { id: 'TPL-STAGE', name: '台前发单V1', cols: 0, required: false },
  { id: 'TPL-CARD', name: '决策卡六段', cols: 0, required: false },
  { id: 'TPL-SELF', name: '自证件5列', cols: 5, required: false },
  { id: 'TPL-NOTARY', name: '公证件三件套', cols: 0, required: false },
  { id: 'TPL-6Q', name: '六问契约', cols: 0, required: false },
];
const k = (id: string, version: string): KRef => ({ id, version });
export const WORKFLOWS: WF[] = [
  { id: 'S0', name: '域级表剖析', seats: ['table-profiler'], skills: ['table-profile'], knowledge: [k('domain-pack', '内容寻址'), k('K01', '614')], rules: ['Mq0-1~3'], tools: ['T09'], tier: '中', duration_min: 30, outputs: '批次范围底稿' },
  { id: 'S1', name: '元数据补全', seats: ['meta-completer'], skills: ['metadata-completion'], knowledge: [k('K05', '776条'), k('K06', '20261103')], rules: ['SP1', 'AS-01'], tools: ['T03'], tier: '中', duration_min: 60, outputs: '12列补全件' },
  { id: 'S2', name: '表画像', seats: ['table-profiler'], skills: ['table-profile'], knowledge: [k('K03', 'v2'), k('K02', 'p32-47')], rules: ['九条甄别', 'R-A21b'], tools: [], tier: '中', duration_min: 60, outputs: '十列表画像' },
  { id: 'S3', name: '实体归属L4', seats: ['object-matcher'], skills: ['semantic-catalog-match', 'business-object-identification'], knowledge: [k('K04', '20261103')], rules: ['R-A37', 'R-A38'], tools: [], tier: '重', duration_min: 90, outputs: 'S3判定件' },
  { id: 'S4', name: '对象归属L3', seats: ['object-matcher'], skills: ['business-object-identification'], knowledge: [k('K01', '614')], rules: ['T1-T6通道', 'R-N1/N2/N3', 'SP2', 'SP3'], tools: [], tier: '重', duration_min: 90, outputs: 'L4建模+转S5清单' },
  { id: 'S5', name: '建模专家会审', seats: ['logic-modeler'], skills: ['l4-merge'], knowledge: [k('K04', '20261103')], rules: ['R-N15三判据', 'R-N12三段门', 'SP4打回'], tools: [], tier: '中', duration_min: 90, outputs: '挂接匹配件' },
  { id: 'S6', name: '双法互证', seats: ['object-matcher', 'logic-modeler'], dual: true, skills: ['l4-merge'], knowledge: [k('K16', 'commit')], rules: ['SP5', 'R-U45异源', 'Md-S5-1~4'], tools: [], tier: '重×2', duration_min: 45, outputs: '两法对照+结构定稿' },
  { id: 'S7', name: '定挂载方案', seats: ['mount-matcher'], skills: ['catalog-mount', 'human-adjudication-list'], knowledge: [k('K04', '20261103')], rules: ['五级级联', 'margin<10转人工', 'SP6'], tools: [], tier: '中', duration_min: 90, outputs: '11列挂载方案' },
  { id: 'S8', name: '填两张导入表', seats: ['template-formatter'], skills: ['bdc-template-filling'], knowledge: [k('官方模板原件', '现行口径')], rules: ['值级16条', 'AS-13/19/20', 'R-A26-34'], tools: [], tier: '中', duration_min: 45, outputs: '两模板填写件' },
  { id: 'S9', name: '全量质检', seats: ['qc-auditor', 'qc-2'], dual: true, skills: ['bdc-official-rules-digest'], knowledge: [k('K14', 'K16@commit'), k('K18', 'A0')], rules: ['R-D1', '抽检≥25%', '断言库K18同版本全量跑分', '列指纹F1-F6'], tools: ['T07'], tier: '重+省', duration_min: 120, outputs: '终检报告' },
  { id: 'S10', name: '交付检查', seats: ['catalog-lead'], skills: [], knowledge: [], rules: ['终审回写台账'], tools: ['T01'], tier: '重', duration_min: 30, outputs: '交付包核验' },
  { id: 'S11', name: '复检返工', seats: ['fix-runner', 'fix-runner-2'], skills: [], knowledge: [], rules: ['SP7三轮上限', 'R-U6四件套', 'T3白名单'], tools: [], tier: '省', duration_min: 60, outputs: '补正件' },
  { id: 'S12', name: '复检裁定', seats: ['qc-auditor', 'qc-2'], skills: [], knowledge: [], rules: ['终裁7值枚举'], tools: [], tier: '重', duration_min: 30, outputs: '裁定书' },
];
export const REDLINES = [
  { id: 1, name: '零写库', desc: '一切结论留证据可复查，不直写平台' },
  { id: 2, name: '闸门异源', desc: 'R-U30/R-U45：干活的不自验，双签两席不同模型' },
  { id: 3, name: 'T5终审人工', desc: '新建对象终审永远人工，人工率≤1‰' },
  { id: 4, name: '断言不空转', desc: '断言在库≠被执行，出件必逐条报已调/未调' },
  { id: 5, name: '拍板落规则', desc: 'R-D2：拍板不落规则等于白拍' },
];
export const DOMAINS = ['零售', '财务', '生产制造', '信息科技', '商品采购', '跨域'];
export const SEAT_MAP: Record<string, Seat> = Object.fromEntries(SEATS.map(s => [s.id, s]));
export const SKILL_MAP: Record<string, Skill> = Object.fromEntries(SKILLS.map(s => [s.id, s]));
export const KNOW_MAP: Record<string, Know> = Object.fromEntries(KNOWS.map(x => [x.id, x]));
export const KNOWN_KNOWS = [...KNOWS.map(x => x.id), '官方模板原件'];
export const WF_MAP: Record<string, WF> = Object.fromEntries(WORKFLOWS.map(w => [w.id, w]));
export const REG_COUNTS = {
  seats: SEATS.length, models: MODELS.length, skills: SKILLS.length, knowledge: KNOWS.length,
  rules: RULE_FAMS.reduce((a, b) => a + b.count, 0), assertions: ASSERTS.length,
  tools: TOOLS.length, templates: TPLS.length, workflows: WORKFLOWS.length,
};
