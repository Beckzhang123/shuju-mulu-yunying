'use strict';

/**
 * 助理库引擎。
 *
 * 定位：一个助理 = 四维档案
 *   identity   身份与定位（是谁、干什么、服务谁、什么边界外不做）
 *   duties     核心职责（一条职责 = 一件可独立验收的事）
 *   boundaries 分工边界（与谁协作、交接物、越界即停）
 *   discipline 工作纪律（永远不做的事、必须留痕的事、红线）
 *
 * 流程与任务库同构：AI 出草案 → 人工逐条审核 → 发布生效。
 *   1. draftAssistant(source)：本机骨架生成一版四维草案（命中主题则复用既有席位语义）；
 *   2. requestPrompt(source)：生成可复制的 AI 提示词（AI 交互的载体）；
 *   3. importProfile(payload)：粘贴 AI 产出的 JSON → 规范化草案；
 *   4. reviewItem / updateItem / addItem / removeItem：逐条审核与编辑；
 *   5. publishProfile(draftId)：全部审核通过后写入 overlay（kind='assistant'），
 *      生效后可在工作台右侧「助理」列被选中编排。
 *
 * 浏览器用 localStorage；Node 单测用内存后端（__setBackend）。
 */

const overlay = require('./overlay.cjs');

const ASSISTANTLIB_KEY = 'dgp-workspace/assistantlib/v1';
const MAX_DRAFTS = 40;

const DIMENSIONS = [
  { key: 'identity', label: '身份与定位', hint: '是谁、服务谁、在流程中占什么位置' },
  { key: 'duties', label: '核心职责', hint: '一条 = 一件可独立验收的事' },
  { key: 'boundaries', label: '分工边界', hint: '与谁协作、交接什么、越界即停' },
  { key: 'discipline', label: '工作纪律', hint: '永远不做、必须留痕、不可越过的红线' },
];

const DIMENSION_KEYS = DIMENSIONS.map((d) => d.key);

const STATUS_TONE = { pending: 'neutral', approved: 'success', rejected: 'danger' };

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
  return { version: 1, drafts: {} };
}

function store() {
  if (!cache) cache = readJSON(ASSISTANTLIB_KEY, emptyStore());
  if (!cache.drafts) cache.drafts = {};
  return cache;
}

function persist() {
  return writeJSON(ASSISTANTLIB_KEY, store());
}

function nowStamp() {
  return new Date().toISOString();
}

function makeId(prefix) {
  const rand = Math.random().toString(36).slice(2, 8);
  return `${prefix}-${Date.now().toString(36)}-${rand}`;
}

function slugify(text) {
  const out = String(text || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9\u4e00-\u9fa5]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40);
  return out || '';
}

/* -------------------------------------------------------------- 规范化 - */

function normalizeItem(dimension, source, index) {
  const raw = source || {};
  const text = typeof raw === 'string' ? raw : String(raw.text || raw.content || raw.item || '');
  return {
    id: String(raw.id || `${dimension}-${index + 1}`),
    dimension,
    text: text.trim(),
    status: 'pending',
    note: '',
  };
}

function normalizeDimension(dimension, value) {
  const list = Array.isArray(value)
    ? value
    : value && typeof value === 'object'
      ? Object.entries(value).map(([text, detail]) => ({ text, detail }))
      : value
        ? [value]
        : [];
  return list.map((item, index) => normalizeItem(dimension, item, index));
}

/**
 * 把任意来源规范化为四维草案。
 * 支持形状：{ label, identity, duties, boundaries, discipline }，
 * 也接受 { profile: {...} } 包裹。
 */
function normalizeProfile(input, meta = {}) {
  const raw = (input && input.profile && typeof input.profile === 'object' ? input.profile : input) || {};
  const label = String(meta.label || raw.label || raw.name || '未命名助理');
  const items = [];
  for (const dim of DIMENSIONS) {
    items.push(...normalizeDimension(dim.key, raw[dim.key]));
  }
  return {
    id: meta.id || makeId('adraft'),
    label,
    description: String(meta.description || raw.description || raw.summary || ''),
    category: String(meta.category || raw.category || ''),
    model: String(meta.model || raw.model || ''),
    scope: ['dedicated', 'general', 'unmarked'].includes(String(meta.scope || raw.scope || '').trim())
      ? String(meta.scope || raw.scope).trim()
      : 'unmarked',
    origin: meta.origin || raw.origin || 'local',
    source: String(meta.source || raw.source || ''),
    status: 'review',
    createdAt: meta.createdAt || nowStamp(),
    updatedAt: nowStamp(),
    items,
  };
}

/* ------------------------------------------------------------------ 生成 - */

/** 主题骨架：命中则按主题铺一版四维草案，否则用通用骨架。 */
const TOPICS = [
  {
    id: 'mount-lead',
    label: '挂载总编排',
    match: ['挂载', '总编排', '总智能体', '主编排'],
    profile: {
      category: '业务数据目录',
      identity: ['业务数据目录挂载总智能体，负责整链 4 个 L5 任务 19 个节点的一次成型交付', '对外承接任务并对最终交付物负责'],
      duties: ['按 L4 → L5 → S 节点推进，识别当前应执行哪一步', '在决策点凑齐签署人并停在门前等待', '把每个节点的产出物落到批次工作区'],
      boundaries: ['控制面判定入口强度、派工与签字校验，不越权替代业务裁决', '执行面只做检索与写盘，不代替人做结论'],
      discipline: ['四道门永不跳过', 'S17 上线发布永远双签且不自动执行', '执行层工具禁止出卡'],
    },
  },
  {
    id: 'qc-reviewer',
    label: '质检复核',
    match: ['质检', '复核', '验收', '审查'],
    profile: {
      category: '质量',
      identity: ['方案质检复核者，只对规则与证据负责，不对业务决策负责'],
      duties: ['按五条机械规则加官方校验逐条检查导入清单', '定位失败项并给出最小修复建议', '复跑质检直至全绿'],
      boundaries: ['不为了让规则通过而修改判定口径', '不替业务 Owner 做取舍决策'],
      discipline: ['修复只做最小改动', '每条结论必须附证据', '发现问题先记录再动手'],
    },
  },
];

const GENERIC_PROFILE = {
  category: '',
  identity: ['待明确的角色定位：说明这个助理是谁、服务谁、承担什么结果'],
  duties: ['待明确的第一项职责：一件能独立验收的事', '待明确的第二项职责：产出物与验收口径写清'],
  boundaries: ['待明确的协作对象与交接物', '待明确的越界条件：什么情况必须停下并交给人'],
  discipline: ['待明确的红线：永远不做的动作', '待明确的留痕要求：结论必须落到可复核的证据'],
};

/** 本机骨架生成一版四维草案。 */
function draftAssistant(source, opts = {}) {
  const text = String(source || '').trim();
  const topic = TOPICS.find((item) => item.match.some((word) => text.toLowerCase().includes(word)));
  const skeleton = topic ? topic.profile : GENERIC_PROFILE;
  const label = opts.label || (topic ? topic.label : titleOf(text));
  const draft = normalizeProfile(
    {
      label,
      category: skeleton.category,
      description: opts.description || text,
      identity: skeleton.identity,
      duties: skeleton.duties,
      boundaries: skeleton.boundaries,
      discipline: skeleton.discipline,
    },
    { origin: 'local', source: text },
  );
  return draft;
}

function titleOf(text) {
  const trimmed = String(text || '').trim();
  if (!trimmed) return '未命名助理';
  return trimmed.length > 20 ? `${trimmed.slice(0, 20)}…` : trimmed;
}

/**
 * 粘贴 AI 产出的 JSON → 草案。失败返回 { error }。
 */
function importProfile(payload, meta = {}) {
  let data = payload;
  if (typeof payload === 'string') {
    try {
      data = JSON.parse(payload);
    } catch (err) {
      return { error: `JSON 解析失败：${err.message}` };
    }
  }
  if (!data || typeof data !== 'object') return { error: '助理档案必须是对象' };
  const draft = normalizeProfile(data, { ...meta, origin: 'pasted' });
  if (!draft.items.length) return { error: '档案里没有任何条目' };
  return draft;
}

/* ------------------------------------------------------------------ 审核 - */

function allItems(draft) {
  return (draft && draft.items) || [];
}

function draftStats(draft) {
  const list = allItems(draft);
  const byDimension = {};
  for (const dim of DIMENSIONS) {
    const bucket = list.filter((item) => item.dimension === dim.key);
    byDimension[dim.key] = {
      total: bucket.length,
      approved: bucket.filter((item) => item.status === 'approved').length,
      rejected: bucket.filter((item) => item.status === 'rejected').length,
      pending: bucket.filter((item) => item.status === 'pending').length,
    };
  }
  return {
    items: list.length,
    approved: list.filter((item) => item.status === 'approved').length,
    rejected: list.filter((item) => item.status === 'rejected').length,
    pending: list.filter((item) => item.status === 'pending').length,
    byDimension,
  };
}

/** 逐条审核：通过 / 驳回 / 退回待审。 */
function reviewItem(draftId, itemId, status) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const item = draft.items.find((entry) => entry.id === itemId);
  if (!item) return { ok: false, error: '条目不存在' };
  if (!['approved', 'rejected', 'pending'].includes(status)) return { ok: false, error: '审核状态非法' };
  item.status = status;
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 整维审核。 */
function reviewDimension(draftId, dimension, status) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  if (!DIMENSION_KEYS.includes(dimension)) return { ok: false, error: '维度不存在' };
  for (const item of draft.items) {
    if (item.dimension === dimension) item.status = status;
  }
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 改条目正文 / 备注。 */
function updateItem(draftId, itemId, patch) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const item = draft.items.find((entry) => entry.id === itemId);
  if (!item) return { ok: false, error: '条目不存在' };
  const next = patch || {};
  if (next.text !== undefined) item.text = String(next.text).trim();
  if (next.note !== undefined) item.note = String(next.note);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 增条目到某维度末尾。 */
function addItem(draftId, dimension, text) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  if (!DIMENSION_KEYS.includes(dimension)) return { ok: false, error: '维度不存在' };
  const bucket = draft.items.filter((item) => item.dimension === dimension);
  const created = normalizeItem(dimension, { text: String(text || '') }, bucket.length);
  let id = created.id;
  let n = 2;
  while (draft.items.some((item) => item.id === id)) id = `${created.id}-${n++}`;
  created.id = id;
  draft.items.push(created);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, item: created, stats: draftStats(draft) };
}

/** 删条目。 */
function removeItem(draftId, itemId) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const index = draft.items.findIndex((item) => item.id === itemId);
  if (index < 0) return { ok: false, error: '条目不存在' };
  draft.items.splice(index, 1);
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/** 改草案元信息（名称 / 分类 / 绑定模型 / 简介）。 */
function updateDraft(draftId, patch) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const next = patch || {};
  if (next.label !== undefined) draft.label = String(next.label).trim();
  if (next.description !== undefined) draft.description = String(next.description);
  if (next.category !== undefined) draft.category = String(next.category);
  if (next.model !== undefined) draft.model = String(next.model);
  if (next.scope !== undefined) {
    const state = String(next.scope || '').trim() || 'unmarked';
    draft.scope = ['dedicated', 'general', 'unmarked'].includes(state) ? state : 'unmarked';
  }
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, stats: draftStats(draft) };
}

/* ------------------------------------------------------------------ 发布 - */

/** 校验：四维都要有通过审核的条目。 */
function validateDraft(draft) {
  const issues = [];
  const stats = draftStats(draft);
  for (const dim of DIMENSIONS) {
    const bucket = stats.byDimension[dim.key];
    if (!bucket.total) issues.push({ level: 'error', code: dim.key, message: `${dim.label}还没有内容` });
    else if (bucket.approved === 0) issues.push({ level: 'error', code: dim.key, message: `${dim.label}没有通过审核的条目` });
  }
  if (!String(draft.label || '').trim()) issues.push({ level: 'error', code: 'label', message: '助理名称不能为空' });
  return { ok: !issues.some((i) => i.level === 'error'), issues };
}

/**
 * 发布生效：必须逐条审完（无 pending），且四维都至少有一条通过。
 * 写入 overlay.added（kind='assistant'），此后在工作台助理列可见。
 */
function publishDraft(draftId) {
  const draft = store().drafts[draftId];
  if (!draft) return { ok: false, error: '草案不存在' };
  const stats = draftStats(draft);
  if (stats.pending > 0) return { ok: false, error: `还有 ${stats.pending} 条未审核` };
  if (stats.approved === 0) return { ok: false, error: '没有通过审核的条目' };
  const verdict = validateDraft(draft);
  if (!verdict.ok) return { ok: false, error: verdict.issues.find((i) => i.level === 'error').message, issues: verdict.issues };

  const approvedText = (dimension) =>
    draft.items.filter((item) => item.dimension === dimension && item.status === 'approved').map((item) => item.text);

  const identity = approvedText('identity');
  const duties = approvedText('duties');
  const boundaries = approvedText('boundaries');
  const discipline = approvedText('discipline');

  const id = slugify(draft.id.replace(/^adraft-/, '')) || makeId('asst');
  const finalId = overlay.effectiveGet(`assistant:${id}`) ? `${id}-${Date.now().toString(36).slice(-4)}` : id;

  const doc = [
    `# ${draft.label}`,
    '',
    draft.description ? `- **简介**：${draft.description}` : '',
    draft.category ? `- **分类**：${draft.category}` : '',
    draft.model ? `- **绑定模型**：${draft.model}` : '',
    '',
    '## 身份与定位',
    '',
    ...identity.map((line) => `- ${line}`),
    '',
    '## 核心职责',
    '',
    ...duties.map((line) => `- ${line}`),
    '',
    '## 分工边界',
    '',
    ...boundaries.map((line) => `- ${line}`),
    '',
    '## 工作纪律',
    '',
    ...discipline.map((line) => `- ${line}`),
    '',
  ]
    .filter((line) => line !== '')
    .join('\n');

  const result = overlay.publishAssistant({
    id: finalId,
    label: draft.label,
    description: draft.description,
    category: draft.category,
    role: identity[0] || draft.description || '',
    model: draft.model,
    scope: draft.scope || 'unmarked',
    duties,
    boundaries,
    discipline,
    doc,
  });
  if (!result.ok) return { ok: false, error: result.error };

  draft.status = 'published';
  draft.publishedKey = result.key;
  draft.publishedAt = nowStamp();
  draft.updatedAt = nowStamp();
  persist();
  return { ok: true, draft, key: result.key, resource: result.resource };
}

/** 下架已发布助理（只允许下架本库发布的）。 */
function unpublishProfile(key) {
  const result = overlay.unpublishAssistant(String(key || '').replace(/^assistant:/, ''));
  if (!result.ok) return result;
  return { ok: true };
}

/* ------------------------------------------------------------ 草案 CRUD - */

function saveDraft(draft) {
  const data = store();
  const next = draft && draft.id ? draft : normalizeProfile(draft || {});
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

/* ------------------------------------------------------- 已发布助理读取 - */

/** 已发布助理（overlay 中的 assistant）清单，按发布时间倒序。 */
function listPublished() {
  return overlay
    .effectiveResources('assistant')
    .filter((item) => item.added)
    .map((item) => ({
      key: `assistant:${item.id}`,
      id: item.id,
      label: item.label,
      description: item.description || '',
      category: item.category || '',
      model: item.model || '',
      scope: item.scope || 'unmarked',
      scopeLabel: item.scopeLabel || (item.scope === 'general' ? '通用' : item.scope === 'dedicated' ? '专用' : '未标记'),
      duties: item.duties || [],
      boundaries: item.boundaries || [],
      discipline: item.discipline || [],
      publishedAt: item.publishedAt || 0,
    }))
    .sort((a, b) => (b.publishedAt || 0) - (a.publishedAt || 0));
}

function getPublished(id) {
  const key = `assistant:${String(id || '').replace(/^assistant:/, '')}`;
  return listPublished().find((item) => item.key === key) || null;
}

/* ----------------------------------------------------------- AI 交互提示 - */

/**
 * 给对话里的 AI 的提示词：把「一句话需求」变成四维档案 JSON。
 */
function requestPrompt(source, opts = {}) {
  const text = String(source || '').trim();
  return [
    '请把下面这个助理需求写成一份四维档案，输出 JSON（不要多余解释）：',
    '',
    `助理：${text}`,
    opts.category ? `分类：${opts.category}` : '',
    opts.model ? `绑定模型：${opts.model}` : '',
    '',
    'JSON 契约：',
    '{',
    '  "label": "助理名称",',
    '  "description": "一句话简介",',
    '  "category": "分类",',
    '  "identity": ["身份与定位：是谁、服务谁、承担什么结果"],',
    '  "duties": ["核心职责 1：做什么 + 产出物", "核心职责 2"],',
    '  "boundaries": ["分工边界 1：与谁协作、交接什么", "越界即停的条件"],',
    '  "discipline": ["工作纪律 1：永远不做的动作", "必须留痕的要求"]',
    '}',
    '',
    '要求：',
    '1. 四个维度都必须非空，每个维度 2–4 条；',
    '2. 每条只写一件事，能独立验收；',
    '3. 分工边界要写清协作对象与交接物；',
    '4. 工作纪律写红线与留痕，不写口号；',
    '5. 输出必须是可直接解析的 JSON。',
  ]
    .filter(Boolean)
    .join('\n');
}

module.exports = {
  ASSISTANTLIB_KEY,
  DIMENSIONS,
  DIMENSION_KEYS,
  STATUS_TONE,
  TOPICS,
  __setBackend,
  draftAssistant,
  importProfile,
  normalizeProfile,
  requestPrompt,
  draftStats,
  validateDraft,
  saveDraft,
  getDraft,
  listDrafts,
  removeDraft,
  reviewItem,
  reviewDimension,
  updateItem,
  updateDraft,
  addItem,
  removeItem,
  publishDraft,
  unpublishProfile,
  listPublished,
  getPublished,
};
