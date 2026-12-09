'use strict';

/**
 * 静态底库访问层（构建期由 scripts/import-registry.mjs + scripts/import-catalog-xlsx.mjs 生成）。
 *
 * 只做「读」：资源库呈现技能 / 知识 / 模板 / 模型 / 工具五类；
 * 另有助理 / 流程 / 命令由助理库、任务库、工作台各自消费，
 * 以及 19 个任务节点、5 条流程链、4 道门。所有面板都从这里取数，
 * 用户的增删改由 overlay.cjs 叠加（见 overlay.effectiveResources）。
 */

const raw = require('../dataset/registry.cjs');

const KIND_ORDER = ['skill', 'flow', 'tool', 'model', 'knowledge', 'template', 'assistant', 'command'];

/** 资源库保留这五类（V6：模板回归，作为节点产出的格式契约）。 */
const LIBRARY_KINDS = ['skill', 'knowledge', 'template', 'model', 'tool'];

/** 已清退的类别：规范 / 配置。 */
const RETIRED_KINDS = ['convention', 'config'];

const KIND_LABEL = {
  skill: '技能',
  flow: '流程',
  tool: '工具',
  model: '模型',
  knowledge: '知识',
  template: '模板',
  assistant: '助理',
  command: '命令',
};

/**
 * 复用范围标签（Excel 口径：专用 / 通用）。
 *   dedicated 专用 → 绑定当前流程，不跨流程复用
 *   general   通用 → 可被任意编排引用
 */
const SCOPE_LABEL = { dedicated: '专用', general: '通用', unmarked: '未标记' };

const ID_PREFIX_KIND = [
  [/^TL-\d+$/i, 'tool'],
  [/^KN-\d+$/i, 'knowledge'],
  [/^TP-[A-Za-z0-9]+$/i, 'template'],
  [/^gate-\d+$/i, 'gate'],
  [/^SLOT-\d+$/i, 'model'],
  [/^sk-/i, 'skill'],
  [/^chain-/i, 'flow'],
  [/^CM-ASSISTANT$/i, 'assistant'],
  [/^agent-/i, 'assistant'],
];

const resourcesByKind = new Map();
const idIndex = new Map();
for (const r of raw.resources || []) {
  if (RETIRED_KINDS.includes(r.kind)) continue; // 清退类别不进底库
  if (!resourcesByKind.has(r.kind)) resourcesByKind.set(r.kind, []);
  resourcesByKind.get(r.kind).push(r);
  if (!idIndex.has(r.id)) idIndex.set(r.id, []);
  idIndex.get(r.id).push(r);
}

const nodeById = new Map((raw.nodes || []).map((n) => [n.id, n]));
const gateById = new Map((raw.gates || []).map((g) => [g.id, g]));
const flowById = new Map((raw.flows || []).map((f) => [f.id, f]));

/* ------------------------------------------------------------------ 查询 - */

function listKinds() {
  return KIND_ORDER.filter((kind) => resourcesByKind.has(kind)).map((kind) => ({
    kind,
    label: KIND_LABEL[kind] || kind,
    count: resourcesByKind.get(kind).length,
  }));
}

/** 资源库可见的类别：技能 / 知识 / 模型 / 工具。 */
function libraryKinds() {
  return LIBRARY_KINDS.filter((kind) => resourcesByKind.has(kind)).map((kind) => ({
    kind,
    label: KIND_LABEL[kind] || kind,
    count: resourcesByKind.get(kind).length,
  }));
}

/** 某类别是否在资源库范围内。 */
function isLibraryKind(kind) {
  return LIBRARY_KINDS.includes(String(kind || ''));
}

/** 资源库范围内的全部资源（技能 + 知识 + 模板 + 模型 + 工具）。 */
function libraryResources() {
  return LIBRARY_KINDS.flatMap((kind) => resourcesByKind.get(kind) || []);
}

/**
 * 复用范围三态：
 *   'dedicated' 标记了「专用」
 *   'general'   标记了「通用」
 *   'unmarked'  没有做任何标记
 *
 * 底库缺字段时按 id 推断：CM-ASSISTANT 与编排链为专用，其余按资源自身声明。
 */
function scopeStateOf(resource) {
  if (!resource) return 'unmarked';
  if (resource.scope === 'dedicated' || resource.scope === 'general') return resource.scope;
  if (resource.scope === 'unmarked') return 'unmarked';
  if (resource.scopeType === '专用') return 'dedicated';
  if (resource.scopeType === '通用') return 'general';
  if (resource.scopeLabel === '专用') return 'dedicated';
  if (resource.scopeLabel === '通用') return 'general';
  return 'unmarked';
}

/**
 * 归属两态（用户口径）：
 *   公共 public  = 标记了「通用」
 *   私有 private = 标记了「专用」+ 没有做任何标记
 */
function accessOf(resource) {
  return scopeStateOf(resource) === 'general' ? 'public' : 'private';
}

/** 归属标签。 */
function accessLabelOf(resource) {
  return accessOf(resource) === 'public' ? '公共' : '私有';
}

/** 复用范围标签（兼容旧调用）。 */
function scopeLabelOf(resource) {
  const state = scopeStateOf(resource);
  if (state === 'unmarked') return '未标记';
  return SCOPE_LABEL[state];
}

/** 某类别下按归属分组的计数（工作台两级选择器用）。 */
function accessCounts(kind) {
  const pool = kind ? resourcesByKind.get(kind) || [] : libraryResources();
  const out = { private: 0, public: 0 };
  for (const r of pool) out[accessOf(r)] += 1;
  return out;
}

/** 某类别下按归属分组的资源清单。 */
function resourcesByAccess(kind, access) {
  const pool = kind ? resourcesByKind.get(kind) || [] : libraryResources();
  return pool.filter((r) => accessOf(r) === access);
}

/** 某类别下按归属分组的计数（资源库筛选器用）。 */
function scopeCounts(kind) {
  const pool = kind ? resourcesByKind.get(kind) || [] : libraryResources();
  const out = { dedicated: 0, general: 0, unmarked: 0 };
  for (const r of pool) out[scopeStateOf(r)] += 1;
  return out;
}

/**
 * 模型槽位：SLOT-1..SLOT-4（通用大语言模型 / 判别式小模型 / 确定性规则引擎 / 向量模型）。
 * 槽位是稳定 id，key 是语义槽，工作台按槽位分配模型。
 */
function modelSlots() {
  return (resourcesByKind.get('model') || [])
    .slice()
    .sort((a, b) => String(a.slot || a.id).localeCompare(String(b.slot || b.id)))
    .map((r) => ({
      id: r.slot || r.id,
      key: r.key || '',
      label: r.slotLabel || r.label,
      modelName: r.modelName || '',
      scope: scopeStateOf(r),
      scopeLabel: scopeLabelOf(r),
      access: accessOf(r),
      accessLabel: accessLabelOf(r),
      duty: r.duty || '',
      seededStatus: r.seededStatus || 'active',
      resource: r,
    }));
}

/** L5 任务树（Excel 任务库口径）：4 个 L5 任务 × 各自节点。 */
function l5Tasks() {
  const raw0 = raw.l5Tasks || [];
  if (raw0.length) return raw0.map((g) => ({ ...g }));
  // 无 l5Tasks 时按节点自带的 l5 分组回退
  const groups = [];
  for (const n of nodes()) {
    const l5 = n.l5 || 'L5-1';
    let g = groups.find((x) => x.id === l5);
    if (!g) {
      g = { id: l5, name: n.l5Name || l5, nodes: [] };
      groups.push(g);
    }
    g.nodes.push(n.id);
  }
  return groups;
}

function resources(kind) {
  if (!kind || kind === 'all') {
    return KIND_ORDER.flatMap((k) => resourcesByKind.get(k) || []);
  }
  return resourcesByKind.get(kind) || [];
}

function keyOf(resource) {
  return resource ? `${resource.kind}:${resource.id}` : '';
}

function parseKey(key) {
  const text = String(key || '');
  const at = text.indexOf(':');
  if (at < 0) return { kind: '', id: text };
  return { kind: text.slice(0, at), id: text.slice(at + 1) };
}

function byId(kind, id) {
  const list = resourcesByKind.get(kind) || [];
  return list.find((r) => r.id === id) || null;
}

function get(key) {
  const { kind, id } = parseKey(key);
  return byId(kind, id);
}

/** 把任意标识（sk-09 / TL-17 / KN-19 / 模型键）解析成资源；找不到返回 null。 */
function resolveAny(id) {
  const text = String(id || '').trim();
  if (!text) return null;
  if (text.includes(':')) {
    const hit = get(text);
    if (hit) return hit;
  }
  const exact = idIndex.get(text);
  if (exact && exact.length) return exact[0];
  // 前缀兜底：源仓库存在 id 漂移（sk-04-object-entity-matching → sk-05-…），按编号前缀匹配
  for (const [known, list] of idIndex) {
    if (known === text) return list[0];
    if (known.startsWith(text + '-')) return list[0];
  }
  return null;
}

function nodes() {
  return (raw.nodes || []).slice().sort((a, b) => a.seq - b.seq);
}

function node(id) {
  return nodeById.get(String(id || '')) || null;
}

function gates() {
  return (raw.gates || []).slice();
}

function gate(id) {
  return gateById.get(String(id || '')) || null;
}

function flows() {
  return (raw.flows || []).slice();
}

/** 任务链：总链置顶，其余按 L5 序号。节点解析成完整节点对象。 */
function chains() {
  const list = (raw.flows || []).map((flow) => ({
    ...flow,
    isMaster: flow.id === 'chain-mount-pipeline',
    nodes: (flow.nodes || []).map((id) => nodeById.get(id)).filter(Boolean),
    gates: (flow.gates || []).map((id) => gateById.get(id)).filter(Boolean),
  }));
  return list.sort((a, b) => {
    if (a.isMaster !== b.isMaster) return a.isMaster ? -1 : 1;
    return String(a.l5 || '').localeCompare(String(b.l5 || ''));
  });
}

function chain(id) {
  return chains().find((c) => c.id === String(id || '')) || null;
}

/** 某条链所属 L5：总链返回 null。 */
function chainL5(id) {
  const flow = flowById.get(String(id || ''));
  return flow ? flow.l5 || null : null;
}

/* ------------------------------------------------------------ 反向引用 - */

let reverseCache = null;

/**
 * 反向索引：资源 key → 引用它的任务节点 / 资源。
 * 数据源：nodes[].skills/tools/knowledge/models；resources[].refs（文档内标识）。
 */
function reverseIndex() {
  if (reverseCache) return reverseCache;
  const index = new Map();
  const touch = (key) => {
    if (!index.has(key)) index.set(key, { nodes: [], resources: [] });
    return index.get(key);
  };
  for (const n of raw.nodes || []) {
    const ids = [].concat(n.skills || [], n.tools || [], n.knowledge || [], n.models || []);
    for (const id of ids) {
      const hit = resolveAny(id);
      if (!hit) continue;
      const entry = touch(keyOf(hit));
      if (!entry.nodes.includes(n.id)) entry.nodes.push(n.id);
    }
    for (const gateId of [n.gate].filter(Boolean)) {
      const hit = gateById.get(gateId);
      if (!hit) continue;
      const entry = touch(`gate:${gateId}`);
      if (!entry.nodes.includes(n.id)) entry.nodes.push(n.id);
    }
  }
  for (const r of raw.resources || []) {
    if (RETIRED_KINDS.includes(r.kind)) continue;
    for (const ref of r.refs || []) {
      const hit = resolveAny(ref);
      if (!hit) continue;
      const entry = touch(keyOf(hit));
      const from = keyOf(r);
      if (!entry.resources.includes(from)) entry.resources.push(from);
    }
  }
  reverseCache = index;
  return index;
}

function usedBy(key) {
  return reverseIndex().get(String(key || '')) || { nodes: [], resources: [] };
}

/** 某资源的引用统计（去重后节点数），列表排序用。 */
function refCount(key) {
  const entry = usedBy(key);
  return entry.nodes.length + entry.resources.length;
}

/* ---------------------------------------------------------------- 检索 - */

function textOf(resource) {
  return [
    resource.label,
    resource.description,
    resource.id,
    resource.fn,
    (resource.stations || []).join(' '),
    resource.doc || '',
  ]
    .filter(Boolean)
    .join('\n')
    .toLowerCase();
}

function search(query, options) {
  const opts = options || {};
  const q = String(query || '').trim().toLowerCase();
  const pool = resources(opts.kind);
  if (!q) return pool.slice(0, opts.limit || 200);
  const budget = opts.limit || 200;
  const scored = [];
  for (const r of pool) {
    const label = String(r.label || '').toLowerCase();
    const id = String(r.id || '').toLowerCase();
    let score = 0;
    if (id === q || label === q) score += 100;
    else if (label.startsWith(q) || id.startsWith(q)) score += 60;
    else if (label.includes(q) || id.includes(q)) score += 30;
    const text = textOf(r);
    const at = text.indexOf(q);
    if (at >= 0) score += 12 + Math.min(20, Math.round(q.length / 3));
    if (score > 0) scored.push({ resource: r, score });
  }
  scored.sort((a, b) => b.score - a.score || String(a.resource.label).localeCompare(String(b.resource.label), 'zh'));
  return scored.slice(0, budget).map((x) => x.resource);
}

/* ------------------------------------------------------------ 资源细节 - */

/** 文档视图：{ title, format, body, sourcePath } */
function docOf(resource) {
  if (!resource) return null;
  return {
    title: resource.docTitle || '档案',
    format: resource.docFormat || 'markdown',
    body: resource.doc || '',
    sourcePath: resource.sourcePath || '',
  };
}

const CHIP_RE = /\b(sk-[a-z0-9-]+|chain-[a-z0-9-]+|TL-\d{1,2}|KN-\d{1,2}|TP-[A-Za-z0-9]+|SLOT-\d{1,2}|CM-ASSISTANT|gate-[1-4])\b/gi;

/** 从一段文本里抽出可跳转的资源标识（保持出现顺序、去重）。 */
function identifiersIn(text) {
  const found = [];
  const seen = new Set();
  for (const match of String(text || '').matchAll(CHIP_RE)) {
    const id = match[0];
    const key = id.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    const hit = resolveAny(id);
    if (hit) found.push({ id, key: keyOf(hit), kind: hit.kind, label: hit.label });
  }
  return found;
}

/** 节点用到的全部资源（技能/工具/知识/模型 + 门），去重并保持稳定顺序。 */
function nodeResources(nodeId) {
  const n = node(nodeId);
  if (!n) return [];
  const out = [];
  const seen = new Set();
  const push = (id, kindHint) => {
    const hit = resolveAny(kindHint ? `${kindHint}:${id}` : id) || resolveAny(id);
    if (!hit) return;
    const key = keyOf(hit);
    if (seen.has(key)) return;
    seen.add(key);
    out.push(hit);
  };
  (n.skills || []).forEach((id) => push(id));
  (n.tools || []).forEach((id) => push(id));
  (n.knowledge || []).forEach((id) => push(id));
  (n.models || []).forEach((id) => push(id));
  return out;
}

/* ---------------------------------------------------------------- 统计 - */

function stats() {
  const counts = {};
  for (const kind of KIND_ORDER) {
    const n = (resourcesByKind.get(kind) || []).length;
    if (n) counts[kind] = n;
  }
  const docBytes = (raw.resources || []).reduce((sum, r) => sum + String(r.doc || '').length, 0);
  return {
    kinds: counts,
    resources: (raw.resources || []).length,
    nodes: (raw.nodes || []).length,
    chains: (raw.flows || []).length,
    gates: (raw.gates || []).length,
    docChars: docBytes,
    generatedAt: raw.meta ? raw.meta.generatedAt : '',
    sourceRoot: raw.meta ? raw.meta.sourceRoot : '',
  };
}

module.exports = {
  raw,
  KIND_ORDER,
  KIND_LABEL,
  LIBRARY_KINDS,
  RETIRED_KINDS,
  SCOPE_LABEL,
  listKinds,
  libraryKinds,
  isLibraryKind,
  libraryResources,
  scopeOf: scopeStateOf,
  scopeStateOf,
  scopeLabelOf,
  scopeCounts,
  accessOf,
  accessLabelOf,
  accessCounts,
  resourcesByAccess,
  modelSlots,
  l5Tasks,
  resources,
  byId,
  get,
  keyOf,
  parseKey,
  resolveAny,
  nodes,
  node,
  gates,
  gate,
  flows,
  chains,
  chain,
  chainL5,
  usedBy,
  refCount,
  reverseIndex,
  search,
  docOf,
  identifiersIn,
  nodeResources,
  stats,
};
