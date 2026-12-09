'use strict';

/**
 * 任务库引擎（流程拆解工作台）。
 *
 * 定位：把一个复杂任务，通过「AI 拆解 → 人工审核 → 入库」三步，沉淀成
 * 一条可重复执行、可审核、可复用的任务流程（层级：L4 业务流程 → L5 任务 → S 节点，
 * 并在关键节点设置决策点）。
 *
 * 两条来源：
 *   1. 本机骨架生成（decompose）：按主题词命中既有节点骨架，快速给出一版草案；
 *   2. 粘贴 AI 拆解结果（normalizeDraft）：把对话里 AI 产出的 JSON 草案规范化入库。
 *
 * 两种来源都只产生「草案」，必须经人工逐节点审核（通过 / 驳回）才能 publish 入库。
 *
 * 浏览器用 localStorage；Node 单测用内存后端（__setBackend）。
 */

const registry = require('./registry.cjs');

const TASKLIB_KEY = 'dgp-workspace/tasklib/v1';
const MAX_DRAFTS = 50;
const MAX_FLOWS = 50;

/* ------------------------------------------------------------------ 存储 - */

function createMemoryBackend() {
  const map = new Map();
  return {
    get length() {
      return map.size;
    },
    key(i) {
      return Array.from(map.keys())[i] || null;
    },
    getItem(k) {
      return map.has(k) ? map.get(k) : null;
    },
    setItem(k, v) {
      map.set(k, String(v));
    },
    removeItem(k) {
      map.delete(k);
    },
    clear() {
      map.clear();
    },
  };
}

let fallback = createMemoryBackend();

function detectBackend() {
  try {
    if (typeof localStorage !== 'undefined' && localStorage) return localStorage;
  } catch {
    /* 隐私模式等 */
  }
  return fallback;
}

let backend = detectBackend();
let cache = null;

function __setBackend(next) {
  backend = next || detectBackend();
  cache = null;
}

function readJSON(key, fallbackValue) {
  try {
    const text = backend.getItem(key);
    if (!text) return fallbackValue;
    const parsed = JSON.parse(text);
    return parsed && typeof parsed === 'object' ? parsed : fallbackValue;
  } catch {
    return fallbackValue;
  }
}

function writeJSON(key, value) {
  try {
    backend.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function emptyStore() {
  return { version: 1, drafts: {}, flows: {} };
}

function store() {
  if (!cache) cache = readJSON(TASKLIB_KEY, emptyStore());
  if (!cache.drafts) cache.drafts = {};
  if (!cache.flows) cache.flows = {};
  return cache;
}

function persist() {
  writeJSON(TASKLIB_KEY, store());
}

function nowStamp() {
  return new Date().toISOString();
}

function makeId(prefix) {
  const rand = Math.random().toString(36).slice(2, 8);
  return `${prefix}-${Date.now().toString(36)}-${rand}`;
}

/* -------------------------------------------------------------- 骨架与规则 - */

/**
 * 主题词 → 既有节点骨架。命中即复用真实节点（含门 / 产出 / 技能），
 * 未命中则退回通用拆解骨架。
 */
const TOPICS = [
  {
    id: 'mount-catalog',
    label: 'L4 业务数据目录管理',
    match: ['挂载', '业务数据目录', '数据目录', 'catalog', 'l4'],
    chain: 'chain-mount-pipeline',
  },
  {
    id: 'qc-plan',
    label: '方案质检与验收',
    match: ['质检', '验收', '质量检查', 'qc'],
    chain: 'chain-L5-3-acceptance',
  },
];

/**
 * 通用拆解骨架：任何复杂业务任务都落到这 6 步，AI 与人都在这个骨架上改。
 * 每步给出「做什么 / 谁做 / 产出什么」，其中两步是决策点。
 */
const GENERIC_SKELETON = [
  {
    id: 'L5-1',
    title: '受理与界定',
    goal: '把一句话需求变成范围清晰、可执行的一批对象',
    nodes: [
      {
        id: 'S1',
        title: '接单与范围界定',
        core: '识别输入、圈定范围、标出越界与缺失项',
        who: '自动',
        outputs: ['范围底稿', '缺项清单'],
      },
      {
        id: 'S2',
        title: '输入质量检查',
        core: '按必填项分级校验输入质量，不达标的先问清楚',
        who: '自动',
        outputs: ['质量门禁结论'],
      },
      {
        id: 'S3',
        title: '范围确认（决策点一）',
        core: 'Owner 拍板范围边界：按底稿接单或退回补料',
        who: '人·单签',
        gate: { label: '决策点一', rule: '范围未确认不得进入方案设计', signers: ['任务发起人'] },
        outputs: ['范围确认结论'],
      },
    ],
  },
  {
    id: 'L5-2',
    title: '方案设计',
    goal: '给出可执行的方案，并标出必须人工裁决的分歧',
    nodes: [
      {
        id: 'S4',
        title: '方案生成',
        core: '按统一模板产出方案候选，字段只增不删',
        who: '自动',
        outputs: ['方案稿'],
      },
      {
        id: 'S5',
        title: '方案评审（决策点二）',
        core: '在候选方案之间做取舍，争议点必须留痕',
        who: '人·单签',
        gate: { label: '决策点二', rule: '方案未拍板不得进入执行', signers: ['业务 Owner'] },
        outputs: ['拍板结论'],
      },
    ],
  },
  {
    id: 'L5-3',
    title: '执行与质检',
    goal: '按方案落地并给出可复算的证据',
    nodes: [
      { id: 'S6', title: '执行落地', core: '按方案逐步执行，产出物落指定位置', who: '自动', outputs: ['落地产物'] },
      { id: 'S7', title: '自检质检', core: '按规则核对产物：闭合、缺项、越权', who: '自动', outputs: ['质检报告'] },
    ],
  },
  {
    id: 'L5-4',
    title: '验收与复盘',
    goal: '人工验收并把结果沉淀回可复用资产',
    nodes: [
      {
        id: 'S8',
        title: '人工验收（决策点三）',
        core: '按验收清单逐项确认，通过或退回修复',
        who: '人·单签',
        gate: { label: '决策点三', rule: '验收未过不得上线', signers: ['验收人'] },
        outputs: ['验收结论'],
      },
      { id: 'S9', title: '复盘与沉淀', core: '把偏差写回规范与知识，供下一次复用', who: '自动', outputs: ['复盘记录'] },
    ],
  },
];

/** 关键词打分：取节点标题里出现在原文中的词片段数。 */
function scoreNode(node, source) {
  const text = String(source || '');
  if (!text) return 0;
  const terms = [];
  const label = String(node.label || '');
  for (let len = 2; len <= 4; len += 1) {
    for (let i = 0; i + len <= label.length; i += 1) {
      const term = label.slice(i, i + len);
      if (text.includes(term)) terms.push(term);
    }
  }
  return terms.length;
}

/* ------------------------------------------------------------------ 规范化 - */

function normalizeWho(who) {
  const text = String(who || '').trim();
  if (!text) return '自动';
  if (text.includes('双签')) return '人·双签';
  if (text.includes('人') || text.includes('手动') || text.includes('执行')) return '人·单签';
  return '自动';
}

function normalizeGate(gate) {
  if (!gate) return null;
  if (typeof gate === 'string') return { label: gate, rule: '', signers: [] };
  return {
    label: String(gate.label || gate.name || '决策点'),
    rule: String(gate.rule || gate.policy || ''),
    signers: Array.isArray(gate.signers) ? gate.signers.map(String) : [],
  };
}

function normalizeNode(node, index) {
  const source = node || {};
  return {
    id: String(source.id || `S${index + 1}`),
    title: String(source.title || source.label || source.name || `节点 ${index + 1}`),
    core: String(source.core || source.description || source.detail || ''),
    who: normalizeWho(source.who || source.owner),
    gate: normalizeGate(source.gate || source.decision),
    outputs: Array.isArray(source.outputs) ? source.outputs.map(String) : [],
    skills: Array.isArray(source.skills) ? source.skills.map(String) : [],
    tools: Array.isArray(source.tools) ? source.tools.map(String) : [],
    knowledge: Array.isArray(source.knowledge) ? source.knowledge.map(String) : [],
    templates: Array.isArray(source.templates) ? source.templates.map(String) : [],
    models: Array.isArray(source.models) ? source.models.map(String) : [],
    status: 'pending',
    note: '',
  };
}

/**
 * 把任意来源（AI JSON / 本机生成）规范化为草案。
 * 支持两种形状：{ l5: [{ id, title, nodes: [] }] } 或 { nodes: [] }（单层）。
 */
function normalizeDraft(input, meta = {}) {
  const raw = input || {};
  const groups = Array.isArray(raw.l5) && raw.l5.length ? raw.l5 : null;
  const l5 = groups
    ? groups.map((group, gi) => ({
        id: String(group.id || `L5-${gi + 1}`),
        title: String(group.title || group.name || `任务 ${gi + 1}`),
        goal: String(group.goal || group.purpose || ''),
        nodes: (Array.isArray(group.nodes) ? group.nodes : []).map(normalizeNode),
      }))
    : [
        {
          id: 'L5-1',
          title: String(raw.l5Title || '任务'),
          goal: String(raw.goal || ''),
          nodes: (Array.isArray(raw.nodes) ? raw.nodes : []).map(normalizeNode),
        },
      ];
  const stamp = nowStamp();
  return {
    id: meta.id || makeId('draft'),
    title: String(meta.title || raw.title || '未命名拆解'),
    source: String(meta.source || raw.source || ''),
    level: String(meta.level || raw.level || 'L4'),
    origin: meta.origin || raw.origin || 'local',
    status: 'review',
    createdAt: meta.createdAt || stamp,
    updatedAt: stamp,
    l5,
  };
}

/* ------------------------------------------------------------------ 生成 - */

/** 本机骨架生成：命中主题就复用真实节点，否则用通用骨架。 */
function decompose(source, opts = {}) {
  const text = String(source || '').trim();
  const topic = TOPICS.find((item) => item.match.some((word) => text.toLowerCase().includes(word)));
  if (topic) {
    const chain = registry.chain(topic.chain);
    if (chain) {
      const groups = [];
      for (const node of chain.nodes) {
        const l5 = node.l5 || 'L5-1';
        let group = groups.find((item) => item.id === l5);
        if (!group) {
          group = { id: l5, title: l5Title(l5), goal: '', nodes: [] };
          groups.push(group);
        }
        group.nodes.push(
          normalizeNode(
            {
              id: node.id,
              title: node.label,
              core: node.core || '',
              who: node.who,
              gate: node.gate
                ? { label: (registry.gate(node.gate) || {}).label || node.gate, rule: (registry.gate(node.gate) || {}).rule || '', signers: (registry.gate(node.gate) || {}).signers || [] }
                : null,
              outputs: node.outputs || [],
              skills: node.skills || [],
              tools: node.tools || [],
              knowledge: node.knowledge || [],
              templates: node.templates || [],
              models: node.models || [],
            },
            group.nodes.length,
          ),
        );
      }
      return normalizeDraft(
        { title: opts.title || topic.label, level: opts.level || 'L4', l5: groups },
        { title: opts.title || topic.label, source: text, origin: 'local', level: opts.level || 'L4' },
      );
    }
  }
  return normalizeDraft(
    { title: opts.title || titleOf(text), level: opts.level || 'L4', l5: GENERIC_SKELETON },
    { title: opts.title || titleOf(text), source: text, origin: 'local', level: opts.level || 'L4' },
  );
}

function l5Title(id) {
  const flow = registry.chains().find((item) => item.l5 === id);
  return flow ? flow.label.replace(/^L5-\d\s*/, '') : '任务';
}

function titleOf(text) {
  const trimmed = String(text || '').trim();
  if (!trimmed) return '未命名拆解';
  return trimmed.length > 24 ? `${trimmed.slice(0, 24)}…` : trimmed;
}

/**
 * 粘贴 AI 拆解结果：接受 JSON 字符串或对象，规范化后返回草案。
 * 解析失败返回 { error }。
 */
function importDraft(payload, meta = {}) {
  let data = payload;
  if (typeof payload === 'string') {
    try {
      data = JSON.parse(payload);
    } catch (err) {
      return { error: `JSON 解析失败：${err.message}` };
    }
  }
  if (!data || typeof data !== 'object') return { error: '草案必须是对象' };
  const groups = Array.isArray(data.l5) ? data.l5 : null;
  const nodes = Array.isArray(data.nodes) ? data.nodes : null;
  if (!groups && !nodes) return { error: '草案缺 l5 或 nodes 字段' };
  const draft = normalizeDraft(data, { ...meta, origin: 'pasted' });
  if (!draft.l5.some((group) => group.nodes.length)) return { error: '草案里没有任何节点' };
  return draft;
}

/* ------------------------------------------------------------------ 审核 - */

function allNodes(draft) {
  const list = [];
  for (const group of draft.l5) {
    for (const node of group.nodes) list.push({ group, node });
  }
  return list;
}

function draftStats(draft) {
  const list = allNodes(draft);
  return {
    nodes: list.length,
    decisions: list.filter((item) => item.node.gate).length,
    approved: list.filter((item) => item.node.status === 'approved').length,
    rejected: list.filter((item) => item.node.status === 'rejected').length,
    pending: list.filter((item) => item.node.status === 'pending').length,
  };
}

/** 逐节点审核：通过 / 驳回 / 退回待审。 */
function reviewNode(draftId, l5Id, nodeId, status) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  const node = group && group.nodes.find((item) => item.id === nodeId);
  if (!node) return { ok: false, error: '节点不存在' };
  if (!['approved', 'rejected', 'pending'].includes(status)) return { ok: false, error: '审核状态非法' };
  node.status = status;
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 改节点：标题 / 核心 / 谁做 / 决策点 / 产出。 */
function updateNode(draftId, l5Id, nodeId, patch) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  const node = group && group.nodes.find((item) => item.id === nodeId);
  if (!node) return { ok: false, error: '节点不存在' };
  const next = patch || {};
  if (next.title !== undefined) node.title = String(next.title);
  if (next.core !== undefined) node.core = String(next.core);
  if (next.who !== undefined) node.who = normalizeWho(next.who);
  if (next.gate !== undefined) node.gate = normalizeGate(next.gate);
  if (next.outputs !== undefined) node.outputs = Array.isArray(next.outputs) ? next.outputs.map(String) : [];
  if (next.note !== undefined) node.note = String(next.note);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 增节点：插到 afterId 之后（同组末尾则追加）。 */
function addNode(draftId, l5Id, node, afterId) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  let group = draft.l5.find((item) => item.id === l5Id);
  if (!group) {
    group = { id: l5Id, title: `${l5Id} 任务`, goal: '', nodes: [] };
    draft.l5.push(group);
  }
  const index = afterId ? group.nodes.findIndex((item) => item.id === afterId) : group.nodes.length - 1;
  const created = normalizeNode(node, group.nodes.length);
  if (group.nodes.some((item) => item.id === created.id)) created.id = `${created.id}b`;
  group.nodes.splice(index + 1, 0, created);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 移节点：dir = 'up' | 'down'。 */
function moveNode(draftId, l5Id, nodeId, dir) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  if (!group) return { ok: false, error: '任务组不存在' };
  const index = group.nodes.findIndex((item) => item.id === nodeId);
  if (index < 0) return { ok: false, error: '节点不存在' };
  const target = dir === 'up' ? index - 1 : index + 1;
  if (target < 0 || target >= group.nodes.length) return { ok: false, error: '已在边界' };
  const [node] = group.nodes.splice(index, 1);
  group.nodes.splice(target, 0, node);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 改任务组（标题 / 目标）。 */
function updateGroup(draftId, l5Id, patch) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  if (!group) return { ok: false, error: '任务组不存在' };
  if (patch && patch.title !== undefined) group.title = String(patch.title);
  if (patch && patch.goal !== undefined) group.goal = String(patch.goal);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 删节点。 */
function removeNode(draftId, l5Id, nodeId) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  if (!group) return { ok: false, error: '任务组不存在' };
  const index = group.nodes.findIndex((item) => item.id === nodeId);
  if (index < 0) return { ok: false, error: '节点不存在' };
  group.nodes.splice(index, 1);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 改草案元信息（标题 / 来源描述）。 */
function updateDraft(draftId, patch) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const next = patch || {};
  if (next.title !== undefined) draft.title = String(next.title);
  if (next.source !== undefined) draft.source = String(next.source);
  if (next.level !== undefined) draft.level = String(next.level);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 整体审核：把某个任务组整体通过或整体驳回。 */
function reviewGroup(draftId, l5Id, status) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const group = draft.l5.find((item) => item.id === l5Id);
  if (!group) return { ok: false, error: '任务组不存在' };
  for (const node of group.nodes) node.status = status;
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/* ------------------------------------------------------------------ 入库 - */

/**
 * 入库：必须逐节点审完（无 pending），被驳回的节点不进库。
 * 入库后成为一条流程，可在任务库里被引用与复用。
 */
function publishDraft(draftId) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const stats = draftStats(draft);
  if (stats.pending > 0) return { ok: false, error: `还有 ${stats.pending} 个节点未审核` };
  if (stats.approved === 0) return { ok: false, error: '没有通过审核的节点' };
  const flow = {
    id: makeId('flow'),
    title: draft.title,
    source: draft.source,
    level: draft.level,
    origin: draft.origin,
    publishedAt: nowStamp(),
    l5: draft.l5.map((group) => ({
      id: group.id,
      title: group.title,
      goal: group.goal,
      nodes: group.nodes.filter((node) => node.status === 'approved').map((node) => ({ ...node, status: 'approved' })),
    })),
  };
  const data = store();
  data.flows[flow.id] = flow;
  if (Object.keys(data.flows).length > MAX_FLOWS) {
    const oldest = Object.values(data.flows).sort((a, b) => String(a.publishedAt).localeCompare(String(b.publishedAt)))[0];
    if (oldest) delete data.flows[oldest.id];
  }
  draft.status = 'approved';
  draft.publishedFlowId = flow.id;
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, flow, draft };
}

function removeFlow(flowId) {
  const data = store();
  if (!data.flows[flowId]) return { ok: false, error: '流程不存在' };
  delete data.flows[flowId];
  persist();
  return { ok: true };
}

/* ------------------------------------------------------------ 草案 CRUD - */

function saveDraft(draft) {
  const data = store();
  const next = draft && draft.id ? draft : normalizeDraft(draft || {});
  next.updatedAt = nowStamp();
  data.drafts[next.id] = next;
  if (Object.keys(data.drafts).length > MAX_DRAFTS) {
    const oldest = Object.values(data.drafts).sort((a, b) => String(a.createdAt).localeCompare(String(b.createdAt)))[0];
    if (oldest && oldest.id !== next.id) delete data.drafts[oldest.id];
  }
  persist();
  return next;
}

function getDraft(id) {
  return store().drafts[id] || null;
}

function listDrafts() {
  return Object.values(store().drafts).sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
}

function removeDraft(id) {
  const data = store();
  if (!data.drafts[id]) return { ok: false, error: '草案不存在' };
  delete data.drafts[id];
  persist();
  return { ok: true };
}

/* ------------------------------------------------------------ 流程读取 - */

/** 参考流程（底库链）+ 已入库流程（人工审核通过）。 */
function listFlows() {
  const catalog = registry.chains().map((chain) => ({
    id: chain.id,
    title: chain.label,
    source: chain.description || '',
    level: 'L4',
    origin: 'catalog',
    l5: groupChain(chain),
    stats: { nodes: chain.nodes.length, decisions: chain.gates.length },
  }));
  const user = Object.values(store().flows).map((flow) => ({
    ...flow,
    origin: 'user',
    stats: {
      nodes: flow.l5.reduce((sum, group) => sum + group.nodes.length, 0),
      decisions: flow.l5.reduce((sum, group) => sum + group.nodes.filter((node) => node.gate).length, 0),
    },
  }));
  return catalog.concat(user);
}

function groupChain(chain) {
  const groups = [];
  for (const node of chain.nodes) {
    const l5 = node.l5 || 'L5-1';
    let group = groups.find((item) => item.id === l5);
    if (!group) {
      group = { id: l5, title: l5Title(l5), goal: '', nodes: [] };
      groups.push(group);
    }
    const gate = node.gate ? registry.gate(node.gate) : null;
    group.nodes.push({
      id: node.id,
      title: node.label,
      core: node.core || '',
      who: node.who || '自动',
      gate: gate ? { label: gate.label, rule: gate.rule, signers: gate.signers || [] } : null,
      outputs: node.outputs || [],
      skills: node.skills || [],
      tools: node.tools || [],
      knowledge: node.knowledge || [],
      templates: node.templates || [],
      models: node.models || [],
      status: 'approved',
      note: '',
    });
  }
  return groups;
}

function getFlow(id) {
  return listFlows().find((flow) => flow.id === id) || null;
}

/**
 * L5 任务树（Excel 任务库口径）：4 个 L5 任务 × 各自节点。
 * 工作台左列用它做「任务流」导航，编排的节点链就是从这里取的。
 */
function l5TaskTree() {
  const tasks = registry.l5Tasks();
  const flow = getFlow('chain-mount-pipeline') || registry.chain('chain-mount-pipeline');
  const nodes = new Map();
  for (const node of (flow && flow.nodes) || []) {
    nodes.set(node.id, node);
  }
  const out = [];
  for (const task of tasks) {
    const group = {
      id: task.id,
      name: task.name || task.title || task.id,
      nodes: (task.nodes || []).map((nodeId) => {
        const node = nodes.get(nodeId) || registry.node(nodeId);
        return {
          id: nodeId,
          title: (node && node.label) || nodeId,
          core: (node && node.core) || '',
          who: (node && node.who) || '自动',
          gate: (node && node.gate) || null,
          outputs: (node && node.outputs) || [],
          templates: (node && node.templates) || [],
          models: (node && node.models) || [],
        };
      }),
    };
    out.push(group);
  }
  return out;
}

/* ------------------------------------------------------------ 拆解请求 - */

/**
 * 给人看的「拆解请求」：把任务描述 + 期望的 JSON 契约拼成一段可复制的文本，
 * 交给对话里的 AI 去真正拆。
 */
function requestPrompt(source, opts = {}) {
  const text = String(source || '').trim();
  return [
    '请把下面这个复杂任务拆成可重复执行的任务流程，输出 JSON（不要多余解释）：',
    '',
    `任务：${text}`,
    `层级：${opts.level || 'L4'}`,
    '',
    'JSON 契约：',
    '{',
    '  "title": "流程名",',
    '  "level": "L4",',
    '  "l5": [',
    '    { "id": "L5-1", "title": "子任务名", "goal": "这一步要达成什么",',
    '      "nodes": [',
    '        { "id": "S1", "title": "节点名", "core": "这个节点具体做什么",',
    '          "who": "自动 | 人·单签 | 人·双签",',
    '          "gate": { "label": "决策点名称", "rule": "放行条件", "signers": ["签署人"] },',
    '          "outputs": ["产出物"], "skills": ["技能 id"] }',
    '      ] }',
    '  ]',
    '}',
    '',
    '要求：',
    '1. 节点粒度到「一件事能独立验收」，不要合并；',
    '2. 关键决策点用 gate 标出，写清放行条件与签署人；',
    '3. 每个节点写清 core 与产出物；',
    '4. 输出必须是可直接解析的 JSON。',
  ].join('\n');
}

module.exports = {
  TASKLIB_KEY,
  GENERIC_SKELETON,
  TOPICS,
  __setBackend,
  decompose,
  importDraft,
  normalizeDraft,
  requestPrompt,
  draftStats,
  saveDraft,
  getDraft,
  listDrafts,
  removeDraft,
  reviewNode,
  reviewGroup,
  updateNode,
  updateGroup,
  updateDraft,
  removeNode,
  addNode,
  moveNode,
  publishDraft,
  listFlows,
  getFlow,
  l5TaskTree,
  removeFlow,
};
