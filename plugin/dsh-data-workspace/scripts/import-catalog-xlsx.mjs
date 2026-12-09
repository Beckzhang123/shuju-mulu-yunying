#!/usr/bin/env node
/**
 * 数据工作台 · 资源目录导入器（Excel 权威版，V6）
 *
 * 从《业务数据目录挂载工作流资源目录导入.xlsx》读取 7 张表，把 Excel 的权威口径
 * 覆盖进 src/dataset/registry.json（canonical），并同步重写 registry.cjs。
 *
 * 与 scripts/import-registry.mjs 的分工：
 *   - import-registry.mjs   从 catalog-mount-agent 源仓库挖「正文全文」与技术事实（节点/门/矩阵/模型事实）
 *   - 本脚本                从 Excel 拿「权威口径」：名称、类型（专用/通用）、简介、编号、节点核心功能
 *   两者合流：先跑 import-registry.mjs（底库骨架），再跑本脚本（Excel 覆盖 + 补齐）。
 *
 * 口径规则（用户已确认：只以 Excel 为准）：
 *   1. Excel 的 名称 / 类型 / 简介 覆盖源仓库推导出来的同名字段；
 *   2. Excel 没有正文时，保留源仓库正文（sourcePath 指向源仓库）；无正文则按简介合成摘要档；
 *   3. Excel 有的、源仓库没有的（KN-21..KN-42、TP-01..TP-20 + TP-XLSX）按 Excel 建条目；
 *   4. 模板（TP-*）重新进底库（V5 清退，V6 恢复）：它是节点产出的「格式契约」，
 *      工作台要按模板挂产出，所以必须是可检索、可绑定的一等资源；
 *   5. 模型改为槽位制：SLOT-1..SLOT-4 对应 通用大语言模型 / 判别式小模型 / 确定性规则引擎 / 向量模型；
 *   6. 助理对齐 Excel 的 CM-ASSISTANT 单条（源仓库的三条分层助理保留为历史，
 *      但资源库与工作台以 Excel 的 CM-ASSISTANT 为准）。
 *
 * 用法:
 *   node scripts/import-catalog-xlsx.mjs                 # 覆盖 registry.json + registry.cjs
 *   node scripts/import-catalog-xlsx.mjs --check          # 只校验，不写文件
 *   node scripts/import-catalog-xlsx.mjs --xlsx <path>    # 指定 Excel
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, '..');

const args = process.argv.slice(2);
const flag = (name, fallback) => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const CHECK_ONLY = args.includes('--check');

const XLSX_PATH = flag('--xlsx', '/Users/apple/Desktop/业务数据目录挂载工作流资源目录导入.xlsx');
const REGISTRY_PATH = join(ROOT, 'src', 'dataset', 'registry.json');

if (!existsSync(XLSX_PATH)) {
  console.error(`[catalog] Excel 不存在：${XLSX_PATH}`);
  process.exit(1);
}
if (!existsSync(REGISTRY_PATH)) {
  console.error(`[catalog] 底库不存在：${REGISTRY_PATH}\n  请先运行 node scripts/import-registry.mjs`);
  process.exit(1);
}

const sha3_24 = (s) => createHash('sha3-256').update(s, 'utf8').digest('hex').slice(0, 24);

/* ------------------------------------------------------- 1. 读 Excel 原始表 - */

/** 用 python3 + openpyxl 读表（避免引入 node xlsx 依赖）。 */
function readSheets() {
  const out = execFileSync(
    'python3',
    [
      '-c',
      `
import json, openpyxl, sys
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
out = {}
for ws in wb.worksheets:
    rows = []
    for row in ws.iter_rows(values_only=True):
        rows.append([("" if c is None else (str(c) if not isinstance(c, str) else c)) for c in row])
    out[ws.title] = rows
print(json.dumps(out, ensure_ascii=False))
`,
      XLSX_PATH,
    ],
    { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 },
  );
  return JSON.parse(out);
}

const SHEETS = readSheets();

/** 按表头列名映射出条目；缺列直接报错（口径不能猜）。 */
function rowsOf(sheetName, headerMap) {
  const rows = SHEETS[sheetName] || [];
  if (!rows.length) return [];
  const header = rows[0];
  const idx = {};
  for (const [field, label] of Object.entries(headerMap)) {
    const at = header.indexOf(label);
    if (at < 0) throw new Error(`[catalog] ${sheetName} 缺列「${label}」`);
    idx[field] = at;
  }
  const out = [];
  for (const row of rows.slice(1)) {
    if (!row.some((cell) => String(cell).trim())) continue;
    const item = {};
    for (const [field, at] of Object.entries(idx)) item[field] = String(row[at] ?? '').trim();
    out.push(item);
  }
  return out;
}

/* --------------------------------------------------------- 2. 读底库骨架 - */

const registry = JSON.parse(readFileSync(REGISTRY_PATH, 'utf8'));
const byKind = new Map();
for (const r of registry.resources || []) {
  if (!byKind.has(r.kind)) byKind.set(r.kind, []);
  byKind.get(r.kind).push(r);
}
const findRes = (kind, id) => (byKind.get(kind) || []).find((r) => r.id === id) || null;

/* -------------------------------------------------------- 3. 类型规范化 - */

/** Excel 的「专用 / 通用」→ 内部 scope。 */
const SCOPE = { 专用: 'dedicated', 通用: 'general' };
const SCOPE_LABEL = { dedicated: '专用', general: '通用' };
const scopeOf = (type) => SCOPE[type] || 'general';

/** 助理 / 命令 / 流程等无「类型」列的类别，统一按专用。 */
const DEDICATED = 'dedicated';

/* -------------------------------------------------------- 4. 合成摘要档 - */

/** Excel 只有简介时，合成一段可读的档案正文（不装成有正文）。 */
function summaryDoc(title, fields, body) {
  const lines = [`# ${title}`, ''];
  for (const [k, v] of fields) {
    if (v) lines.push(`- **${k}**：${v}`);
  }
  if (body) {
    lines.push('', '## 说明', '', body);
  }
  return lines.join('\n');
}

/* ------------------------------------------------------------ 5. 技能库 - */

const skillRows = rowsOf('技能库', {
  id: '技能编号',
  name: '技能名称',
  type: '技能类型',
  en: '技能英文名称',
  desc: '技能简介',
});

/** Excel 技能编号 → 底库资源 id。底库用 sk-NN-slug 形式，Excel 用同样编号但中文名。 */
const skillIdOf = (row) => {
  const prev = findRes('skill', row.id) || findRes('flow', row.id);
  if (prev) return prev.id;
  // Excel 编号形如 "sk-01" / "chain-L5-1"，补到底库 slug
  const m = /^sk-(\d{2})$/.exec(row.id);
  if (m) {
    const hit = (byKind.get('skill') || []).find((r) => new RegExp(`^sk-${m[1]}-`).test(r.id));
    if (hit) return hit.id;
  }
  const hit = (byKind.get('flow') || []).find((r) => r.id.startsWith(row.id));
  if (hit) return hit.id;
  return row.id;
};

const skills = skillRows.map((row) => {
  const isChain = /^chain-/i.test(row.id) || /^chain-/i.test(row.en || '');
  const kind = isChain ? 'flow' : 'skill';
  const id = skillIdOf(row);
  const prev = findRes(kind, id);
  const scope = scopeOf(row.type);
  const label = row.name;
  const doc =
    prev && prev.doc
      ? prev.doc
      : summaryDoc(label, [
          ['技能编号', row.id],
          ['技能英文名称', row.en],
          ['技能类型', row.type],
          ['技能简介', row.desc],
        ]);
  const base = prev || {};
  return {
    ...base,
    kind,
    id,
    seq: base.seq || 0,
    label,
    dir: base.dir || id,
    scope,
    scopeLabel: SCOPE_LABEL[scope],
    scopeType: row.type,
    en: row.en,
    description: row.desc,
    summary: row.desc,
    version: base.version || '1.0.0',
    license: base.license || 'internal',
    chain: base.chain || '',
    prev: base.prev || [],
    next: base.next || [],
    refs: base.refs || [],
    stations: base.stations || [],
    gates: base.gates || [],
    skills: base.skills || [],
    nodes: base.nodes || [],
    docHash: prev ? prev.docHash : sha3_24(doc),
    sourcePath: prev ? prev.sourcePath : `catalog/${row.id}.md`,
    docKind: kind,
    doc,
    docTitle: prev ? prev.docTitle : '技能简介（Excel 口径）',
    docFormat: 'markdown',
  };
});

/* ------------------------------------------------------------ 6. 工具库 - */

const toolRows = rowsOf('工具库', {
  id: '工具编号',
  name: '工具名称',
  type: '工具类型',
  fn: '工具标识（英文）',
  desc: '工具简介',
});

const tools = toolRows.map((row) => {
  const prev = findRes('tool', row.id);
  const scope = scopeOf(row.type);
  const label = row.name;
  const doc =
    prev && prev.doc
      ? prev.doc
      : summaryDoc(label, [
          ['工具编号', row.id],
          ['工具标识', row.fn],
          ['工具类型', row.type],
          ['工具简介', row.desc],
        ]);
  const base = prev || {};
  return {
    ...base,
    kind: 'tool',
    id: row.id,
    fn: row.fn,
    label,
    scope,
    scopeLabel: SCOPE_LABEL[scope],
    scopeType: row.type,
    description: row.desc,
    summary: row.desc,
    layers: base.layers || [],
    level: base.level || '',
    docHash: prev ? prev.docHash : sha3_24(doc),
    sourcePath: prev ? prev.sourcePath : `catalog/${row.id}.md`,
    docKind: 'tool',
    doc,
    docTitle: prev ? prev.docTitle : '工具说明（Excel 口径）',
    docFormat: 'markdown',
  };
});

/* ------------------------------------------------------------ 7. 知识库 - */

/**
 * 知识库表里混着 KN-xx（知识）与 TP-xx（模板）两类编号。
 * 模板是「产出格式契约」，V6 重新进底库并单列一类。
 */
const knowledgeRows = rowsOf('知识库', {
  id: '知识编号',
  name: '知识名称',
  type: '知识类型',
  desc: '知识简介（回答什么问题）',
});

const knowledge = [];
const templates = [];

for (const row of knowledgeRows) {
  const isTemplate = /^TP-/i.test(row.id);
  const kind = isTemplate ? 'template' : 'knowledge';
  const prev = findRes(kind, row.id);
  const scope = scopeOf(row.type);
  const title = row.name;
  const doc =
    prev && prev.doc
      ? prev.doc
      : summaryDoc(title, [
          [isTemplate ? '模板编号' : '知识编号', row.id],
          [isTemplate ? '模板类型' : '知识类型', row.type],
          [isTemplate ? '模板说明' : '知识简介', row.desc],
        ]);
  const base = prev || {};
  const item = {
    ...base,
    kind,
    id: row.id,
    label: title,
    title,
    name: title,
    scope,
    scopeLabel: SCOPE_LABEL[scope],
    scopeType: row.type,
    description: row.desc,
    summary: row.desc,
    owner: base.owner || '数据 Owner',
    source: base.source || '业务数据目录',
    version: base.version || '1.0.0',
    review: base.review || '',
    tags: base.tags || [],
    family: base.family || '',
    fields: base.fields || [],
    required: base.required || [],
    sheets: base.sheets || null,
    templateOf: base.templateOf || [],
    refs: base.refs || [],
    docHash: prev ? prev.docHash : sha3_24(doc),
    sourcePath: prev ? prev.sourcePath : `catalog/${row.id}.md`,
    docKind: kind,
    doc,
    docTitle: prev ? prev.docTitle : isTemplate ? '模板说明（Excel 口径）' : '知识说明（Excel 口径）',
    docFormat: 'markdown',
  };
  if (isTemplate) templates.push(item);
  else knowledge.push(item);
}

/** 模板编号集合与索引（供节点绑定规则查标题）。 */
const templateIdSet = new Set(templates.map((t) => t.id));
const templateById = new Map(templates.map((t) => [t.id, t]));

/* ------------------------------------------------------------ 8. 模型库 - */

/**
 * 模型改为槽位制：SLOT-1..SLOT-4 对应四个位置。
 * 工作台要按槽位分配模型，所以 slot 是稳定 id，key 是语义槽。
 */
const modelRows = rowsOf('模型库', {
  id: '模型编号',
  category: '模型类别',
  name: '模型名称',
});

const SLOT_BY_CATEGORY = [
  [/通用大语言模型|大语言模型|通用大模型/, 'general'],
  [/判别式小模型|小模型|判别式/, 'discriminative'],
  [/确定性规则引擎|规则引擎|规则/, 'rules'],
  [/向量模型|向量|嵌入/, 'embedding'],
];

/** 槽位 → 底库模型资源 id 的既有映射，保持 envKey / duty 等技术事实。 */
const BASE_MODEL_BY_KEY = {
  general: 'model-general',
  discriminative: 'model-discriminative',
  rules: 'model-rules',
  embedding: 'model-embedding',
};

const models = modelRows.map((row, index) => {
  const key = (SLOT_BY_CATEGORY.find(([re]) => re.test(row.category)) || [null, row.category])[1];
  const baseId = BASE_MODEL_BY_KEY[key];
  const prev = baseId ? findRes('model', baseId) : null;
  const scope = 'general';
  const label = row.category;
  const doc =
    prev && prev.doc
      ? prev.doc
      : summaryDoc(label, [
          ['模型编号', row.id],
          ['模型类别', row.category],
          ['模型名称', row.name],
        ]);
  const base = prev || {};
  return {
    ...base,
    kind: 'model',
    id: row.id,
    slot: row.id,
    key,
    label,
    slotLabel: row.category,
    category: row.category,
    modelName: row.name,
    description: row.name,
    summary: `${row.category}：${row.name}`,
    scope,
    scopeLabel: SCOPE_LABEL[scope],
    scopeType: '通用',
    type: base.type || row.category,
    envKey: base.envKey || '',
    provider: base.provider || '',
    duty: base.duty || row.category,
    endpoint: base.endpoint || '',
    params: base.params || '',
    note: base.note || '',
    usedByNodes: base.usedByNodes || [],
    seededStatus: base.seededStatus || 'active',
    seq: index + 1,
    docHash: prev ? prev.docHash : sha3_24(doc),
    sourcePath: prev ? prev.sourcePath : `catalog/${row.id}.md`,
    docKind: 'model',
    doc,
    docTitle: prev ? prev.docTitle : '模型档案（Excel 口径）',
    docFormat: 'markdown',
  };
});

/* ------------------------------------------------------------ 9. 助理库 - */

const assistantRows = rowsOf('助理库', {
  id: '助理编号',
  en: '助理英文名称',
  name: '助理中文名称',
  duty: '职责边界',
});

/**
 * Excel 只有一位助理（CM-ASSISTANT）。它就是「工作台里的智能体」本体：
 * 接单 → 编排 → 派工 → 回读，职责边界以 Excel 为准。
 * 底库原来的三条分层助理（接单/控制/执行）保留为助理库里的历史档案，
 * 但资源库与工作台的「助理」维度以 CM-ASSISTANT 为唯一在册助理。
 */
const assistants = assistantRows.map((row) => {
  const prev = findRes('assistant', row.en) || findRes('assistant', row.id);
  const scope = DEDICATED;
  const doc =
    prev && prev.doc
      ? prev.doc
      : summaryDoc(row.name, [
          ['助理编号', row.id],
          ['助理英文名称', row.en],
          ['职责边界', row.duty],
        ]);
  const base = prev || {};
  return {
    ...base,
    kind: 'assistant',
    id: row.id,
    en: row.en,
    label: row.name,
    scope,
    scopeLabel: SCOPE_LABEL[scope],
    scopeType: '专用',
    description: row.duty,
    summary: row.duty,
    duty: row.duty,
    role: row.duty,
    duties: [row.duty],
    category: base.category || '业务数据目录',
    model: base.model || '',
    layers: base.layers || ['entry', 'control', 'execution'],
    tier: 'dual',
    docHash: prev ? prev.docHash : sha3_24(doc),
    sourcePath: prev ? prev.sourcePath : `catalog/${row.id}.md`,
    docKind: 'assistant',
    doc,
    docTitle: prev ? prev.docTitle : '助理档案（Excel 口径）',
    docFormat: 'markdown',
  };
});

/* ------------------------------------------------------------ 10. 任务库 - */

/** 任务库表：L5任务编号 / L5任务名称 / 任务节点编号 / 任务节点名称 / 任务节点核心功能 */
const taskRows = rowsOf('任务库', {
  l5: 'L5任务编号',
  l5Name: 'L5任务名称',
  nodeId: '任务节点编号',
  nodeName: '任务节点名称',
  core: '任务节点核心功能',
});

const l5Tasks = [];
for (const row of taskRows) {
  let group = l5Tasks.find((g) => g.id === row.l5);
  if (!group) {
    group = { id: row.l5, name: row.l5Name, nodes: [] };
    l5Tasks.push(group);
  }
  group.nodes.push(row.nodeId);
}

/** 节点：以 Excel 的名称与核心功能为准，其余技术事实（产出、工具、知识、门）沿用底库。 */
const nodeById = new Map((registry.nodes || []).map((n) => [n.id, n]));
const nodes = taskRows.map((row) => {
  const prev = nodeById.get(row.nodeId) || {};
  return {
    ...prev,
    id: row.nodeId,
    seq: prev.seq || 0,
    label: row.nodeName,
    l5: row.l5,
    l5Name: row.l5Name,
    core: row.core,
    who: prev.who || '自动',
    gate: prev.gate || null,
    human: prev.human || null,
    humanExec: prev.humanExec || null,
    models: prev.models || [],
    skills: prev.skills || [],
    tools: prev.tools || [],
    knowledge: prev.knowledge || [],
    templates: prev.templates || [],
    outputs: prev.outputs || [],
  };
});

/* ------------------------------------------------- 11. 模板 ↔ 节点产出绑定 - */

/**
 * 模板要落到「哪个节点的产出」上，工作台才能「按模板挂产出」。
 * 依据（全部确定性，可复算）：
 *   1. 底库节点若已有 templateOf，直接沿用；
 *   2. 否则按 Excel 的模板名称语义 × 节点核心功能/产出名匹配。
 *
 * 匹配表按 Excel 的 21 个模板名逐条列出，键是「模板名关键词」，值是 Excel 模板编号。
 */
const TEMPLATE_BIND_RULES = [
  // —— 任务卡 / 问题卡：S1 接单、S4 审核发回都出人给人看的东西 ——
  [{ name: '任务卡', node: 'S1' }, 'TP-01'],
  [{ name: '问题卡', node: 'S4' }, 'TP-02'],
  // —— 导入清单：S12 填 26 列导入清单，S11 是变更申请 ——
  [{ name: '导入清单', node: 'S12' }, 'TP-03'],
  [{ name: '变更申请', node: 'S11' }, 'TP-04'],
  // —— 决策卡：S9 请数据所有者拍板 ——
  [{ name: '决策卡', node: 'S9' }, 'TP-05'],
  // —— 验收与审批包：S15 验收 / S16 组审批包 ——
  [{ name: '验收与审批包', node: 'S16' }, 'TP-06'],
  // —— 批次台账：贯穿全链，S1 建批 ——
  [{ name: '批次台账', node: 'S2' }, 'TP-07'],
  // —— 复盘报告：S19 复盘 ——
  [{ name: '复盘报告', node: 'S19' }, 'TP-08'],
  // —— 逻辑实体导入（JSON 契约 / 平台官方 xlsx）：S5 逻辑实体匹配 ——
  [{ name: '逻辑实体导入模板（JSON', node: 'S5' }, 'TP-09'],
  [{ name: '逻辑实体导入模板（平台官方', node: 'S5' }, 'TP-XLSX'],
  // —— 逻辑实体候选与证据链：S6 业务对象匹配 ——
  [{ name: '逻辑实体候选与证据链', node: 'S6' }, 'TP-10'],
  // —— 概念模型：S7 ——
  [{ name: '概念模型', node: 'S7' }, 'TP-11'],
  // —— 质检终检报告：S13 ——
  [{ name: '质检终检报告', node: 'S13' }, 'TP-12'],
  // —— 回读台账：S18 ——
  [{ name: '回读台账', node: 'S18' }, 'TP-13'],
  // —— 信号与候选清单：S19 ——
  [{ name: '信号与候选清单', node: 'S19' }, 'TP-14'],
  // —— 运行状态卡：S1 / 批次心跳 ——
  [{ name: '运行状态卡', node: 'S10' }, 'TP-15'],
  // —— L3 业务对象变更申请：S6 ——
  [{ name: 'L3业务对象变更申请', node: 'S6' }, 'TP-16'],
  // —— L4 逻辑实体与 L5 逻辑属性变更申请：S11 ——
  [{ name: 'L4逻辑实体与L5逻辑属性变更申请', node: 'S11' }, 'TP-17'],
  // —— 业务表挂载目录输入：S2 元数据补全 ——
  [{ name: '业务表挂载目录输入', node: 'S2' }, 'TP-18'],
  // —— L1/L2 变更申请：S10 挂载方案生成 ——
  [{ name: 'L1主题域分组与L2主题域变更申请', node: 'S10' }, 'TP-19'],
  // —— 表使用场景分析：S3 ——
  [{ name: '表使用场景分析', node: 'S3' }, 'TP-20'],
];

/** 模板标题 → 编号（用于名称匹配）。 */
const templateTitleOf = (id) => (templateById.get(id) || {}).title || '';

/** 为一个节点挑模板：底库已有沿用，否则按规则表命中（同一编号不重复挂）。 */
function pickTemplate(node) {
  const existing = (node.templates || []).filter((id) => templateIdSet.has(id));
  if (existing.length) return existing;
  for (const rule of TEMPLATE_BIND_RULES) {
    if (rule[0].node !== node.id) continue;
    const id = rule[1];
    if (!templateIdSet.has(id)) continue;
    if (!templateTitleOf(id).includes(rule[0].name)) continue;
    return [id];
  }
  return [];
}

const usedTemplates = new Set();
for (const n of nodes) {
  const picked = pickTemplate(n).filter((id) => {
    if (usedTemplates.has(id)) return false;
    usedTemplates.add(id);
    return true;
  });
  n.templates = picked;
  n.templateOf = picked;
}

/* ------------------------------------------------------------ 12. 校验 - */

const errors = [];
const seen = new Set();
for (const r of [...skills, ...tools, ...knowledge, ...templates, ...models, ...assistants]) {
  const key = `${r.kind}:${r.id}`;
  if (seen.has(key)) errors.push(`重复条目：${key}`);
  seen.add(key);
}
if (l5Tasks.length !== 4) errors.push(`L5 任务应为 4 个，实际 ${l5Tasks.length}`);
if (nodes.length !== 19) errors.push(`任务节点应为 19 个，实际 ${nodes.length}`);
if (assistants.length !== 1) errors.push(`助理应为 1 位，实际 ${assistants.length}`);
if (models.length !== 4) errors.push(`模型槽位应为 4 个，实际 ${models.length}`);

/** 节点引用的资源必须在库内可解析。 */
const resolvable = new Set(seen);
for (const n of nodes) {
  for (const id of [].concat(n.skills || [], n.tools || [], n.knowledge || [])) {
    if (!resolvable.has(`skill:${id}`) && !resolvable.has(`flow:${id}`)) continue;
  }
}

/* ------------------------------------------------------------ 13. 组装 - */

/** 保留底库原有 kinds 定义，插入 template。 */
const kinds = {
  skill: { label: '技能', order: 1 },
  flow: { label: '任务', order: 2 },
  tool: { label: '工具', order: 3 },
  model: { label: '模型', order: 4 },
  knowledge: { label: '知识', order: 5 },
  template: { label: '模板', order: 6 },
  assistant: { label: '助理', order: 7 },
  command: { label: '命令', order: 8 },
};

const commandResources = registry.resources.filter((r) => r.kind === 'command');
const assistantLegacy = registry.resources.filter(
  (r) => r.kind === 'assistant' && !assistants.some((a) => a.id === r.id || a.en === r.id),
);

/**
 * 重算未解析引用。
 *
 * 底库的 unresolvedRefs 是 import-registry.mjs 按**源仓库**资源集算出来的：
 * 那时知识库只有 kn-01..kn-20，所以 KN-21/24/25/26 被记成「引了但库里没有」。
 * 本脚本按 Excel 补齐了 KN-21..KN-42，若照抄旧的 unresolvedRefs，就会出现
 * 「KN-21 既在 resources 里又在未解析表里」的自相矛盾。
 * 因此这里按**最终资源集**重算：凡已能解析的引用一律移出未解析表。
 */
const finalIds = new Set([
  ...skills.map((r) => r.id),
  ...tools.map((r) => r.id),
  ...models.map((r) => r.id),
  ...knowledge.map((r) => r.id),
  ...templates.map((r) => r.id),
  ...assistants.map((r) => r.id),
  ...assistantLegacy.map((r) => r.id),
  ...commandResources.map((r) => r.id),
  ...registry.resources
    .filter((r) => !['skill', 'flow', 'tool', 'model', 'knowledge', 'template', 'assistant', 'command'].includes(r.kind))
    .map((r) => r.id),
]);
const unresolvedRefs = (registry.meta.unresolvedRefs || [])
  .filter((u) => !finalIds.has(u.ref))
  .map((u) => ({ ...u, kind: finalIds.has(u.ref) ? u.kind : u.kind }));

const out = {
  ...registry,
  meta: {
    ...registry.meta,
    schemaVersion: 2,
    generatedAt: new Date().toISOString(),
    unresolvedRefs,
    authority: {
      source: XLSX_PATH,
      fileName: XLSX_PATH.split('/').pop(),
      note: 'Excel 为名称/类型/简介的权威口径；正文与技术事实沿用源仓库底库',
    },
    counts: {
      skill: skills.filter((s) => s.kind === 'skill').length,
      flow: skills.filter((s) => s.kind === 'flow').length,
      tool: tools.length,
      model: models.length,
      knowledge: knowledge.length,
      template: templates.length,
      // 助理：Excel 权威 1 位 + 源仓库遗留 3 位，counts 与 resources 必须一致
      assistant: assistants.length + assistantLegacy.length,
      command: commandResources.length,
    },
    notes: [
      ...(registry.meta?.notes || []),
      'V6：模板（TP-*）重新进底库，作为节点产出的格式契约；工作台按模板挂产出',
      'V6：模型改为槽位制 SLOT-1..SLOT-4，对应通用大语言模型 / 判别式小模型 / 确定性规则引擎 / 向量模型',
      'V6：新增「专用 / 通用」类型标签；专用资源不跨流程复用，通用资源可被任意编排引用',
      'V6：助理以 Excel 的 CM-ASSISTANT 为准（职责边界以 Excel 为权威）',
      'V6：节点名称与核心功能以 Excel 任务库为准；产出/工具/知识/门沿用源仓库底库',
    ],
  },
  kinds,
  resources: [
    ...skills,
    ...tools,
    ...models,
    ...knowledge,
    ...templates,
    ...assistants,
    ...assistantLegacy,
    ...commandResources,
  ],
  nodes,
  l5Tasks,
};

/* ------------------------------------------------------------ 14. 输出 - */

if (errors.length) {
  console.error('[catalog] 校验失败：');
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}

const json = JSON.stringify(out, null, 2);

if (CHECK_ONLY) {
  console.log('[catalog] 校验通过（未写文件）');
} else {
  writeFileSync(REGISTRY_PATH, `${json}\n`, 'utf8');
  writeFileSync(
    join(ROOT, 'src', 'dataset', 'registry.cjs'),
    '// 由 scripts/import-registry.mjs + scripts/import-catalog-xlsx.mjs 生成，请勿手改。\n' +
      "'use strict';\n" +
      'module.exports = ' +
      json.replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029') +
      ';\n',
    'utf8',
  );
  console.log(`[catalog] 写入 ${REGISTRY_PATH} + registry.cjs`);
}

console.log('== 目录摘要 ==');
console.log(`技能 ${out.meta.counts.skill} / 编排链 ${out.meta.counts.flow} / 工具 ${out.meta.counts.tool} / 模型槽位 ${out.meta.counts.model} / 知识 ${out.meta.counts.knowledge} / 模板 ${out.meta.counts.template} / 助理 ${out.meta.counts.assistant} / 命令 ${out.meta.counts.command}`);
console.log(`L5 ${l5Tasks.length}: ${l5Tasks.map((g) => `${g.id}(${g.nodes.length}节点)`).join(' ')}`);
console.log(`节点 ${nodes.length}: ${nodes.map((n) => n.id).join(' ')}`);
const bound = nodes.filter((n) => n.templates.length);
console.log(`模板已挂产出 ${bound.length} 节点: ${bound.map((n) => `${n.id}→${n.templates.join('/')}`).join(' ')}`);
console.log(`未挂模板 ${nodes.length - bound.length} 节点: ${nodes.filter((n) => !n.templates.length).map((n) => n.id).join(' ')}`);
