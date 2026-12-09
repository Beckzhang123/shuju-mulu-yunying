'use strict';

/**
 * 用户改动层（overlay）与组装蓝图存储。
 *
 * 静态底库 = registry.cjs（构建期生成，只读）；
 * 用户改动 = edits（字段）/ docs（正文）/ added（新增）/ removed（墓碑）/ snapshots（快照）。
 * 有效资源 = added ∪ (底库 − removed) 再叠加 edits/docs。
 *
 * 浏览器用 localStorage；Node 单测用内存后端（__setBackend）。
 */

const registry = require('./registry.cjs');

const OVERLAY_KEY = 'dgp-workspace/overlay/v1';
const ASSEMBLY_KEY = 'dgp-workspace/assemblies/v1';
const LEGACY_KEYS = ['dgp-workspace/v4', 'dgp-workspace/v3', 'dgp-workspace/v2', 'dgp-workspace/v1'];
const MAX_DOC = 400 * 1024;
const MAX_ASSEMBLIES = 100;
const SNAPSHOT_LIMIT = 10;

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

function __setBackend(next) {
  backend = next || detectBackend();
  cache = null;
  assemblyCache = null;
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

function emptyOverlay() {
  return { version: 1, edits: {}, docs: {}, added: {}, removed: {}, snapshots: {} };
}

let cache = null;

function loadOverlay() {
  if (cache) return cache;
  const data = readJSON(OVERLAY_KEY, null) || emptyOverlay();
  cache = {
    version: 1,
    edits: data.edits && typeof data.edits === 'object' ? data.edits : {},
    docs: data.docs && typeof data.docs === 'object' ? data.docs : {},
    added: data.added && typeof data.added === 'object' ? data.added : {},
    removed: data.removed && typeof data.removed === 'object' ? data.removed : {},
    snapshots: data.snapshots && typeof data.snapshots === 'object' ? data.snapshots : {},
  };
  return cache;
}

function persist() {
  const data = loadOverlay();
  return writeJSON(OVERLAY_KEY, data);
}

function reset() {
  cache = null;
  assemblyCache = null;
  const overlay = emptyOverlay();
  writeJSON(OVERLAY_KEY, overlay);
  return overlay;
}

/** 载入时清理旧版本（三中心 v1–v4）本地数据，不动 overlay 自身。 */
function migrate() {
  let removed = 0;
  for (const key of LEGACY_KEYS) {
    try {
      if (backend.getItem(key) != null) {
        backend.removeItem(key);
        removed += 1;
      }
    } catch {
      /* 忽略 */
    }
  }
  return removed;
}

/* -------------------------------------------------------------- 有效资源 - */

const EDITABLE_FIELDS = new Set([
  'label',
  'description',
  'version',
  'license',
  'feature',
  'fn',
  'level',
  'layers',
  'modelName',
  'provider',
  'duty',
  'endpoint',
  'note',
  'keys',
  'category',
  'role',
  'trigger',
  'handler',
  'stations',
  'docTitle',
  'scope',
  'scopeType',
  'scopeLabel',
  'owner',
  'family',
  'notes',
  'summary',
]);

let effectiveCache = null;

function applyOverlay(base, overlay) {
  const key = registry.keyOf(base);
  const out = { ...base };
  const edit = overlay.edits[key];
  if (edit) {
    for (const [field, value] of Object.entries(edit)) {
      if (EDITABLE_FIELDS.has(field)) out[field] = value;
    }
  }
  const doc = overlay.docs[key];
  if (doc) {
    out.doc = doc.body;
    if (doc.title) out.docTitle = doc.title;
    out.docEdited = true;
  }
  out.edited = Boolean(edit || doc);
  return out;
}

function effectiveResources(kind) {
  const overlay = loadOverlay();
  const base = registry.resources(kind);
  const list = [];
  for (const r of base) {
    if (overlay.removed[registry.keyOf(r)]) continue;
    list.push(applyOverlay(r, overlay));
  }
  for (const [key, r] of Object.entries(overlay.added)) {
    if (kind && kind !== 'all' && r.kind !== kind) continue;
    list.push(applyOverlay({ ...r, added: true }, overlay));
  }
  return list;
}

function effectiveGet(key) {
  const overlay = loadOverlay();
  const parsed = registry.parseKey(key);
  const base = registry.get(key);
  if (base) {
    if (overlay.removed[key]) return null;
    return applyOverlay(base, overlay);
  }
  const added = overlay.added[key];
  if (!added) return null;
  return applyOverlay({ ...added, added: true }, overlay);
}

function isEdited(key) {
  const overlay = loadOverlay();
  return Boolean(overlay.edits[key] || overlay.docs[key]);
}

function isRemoved(key) {
  return Boolean(loadOverlay().removed[key]);
}

function isAdded(key) {
  return Boolean(loadOverlay().added[key]);
}

/* ---------------------------------------------------------------- 校验 - */

const ID_PATTERN = /^[a-z0-9][a-z0-9._-]{2,63}$/;
const LEVELS = ['E0', 'E1', 'E2', 'E3'];
const LAYERS = ['entry', 'control', 'execution'];

function pushIssue(list, level, code, message, fix) {
  list.push({ level, code, message, fix: fix || '' });
}

/** 资源级校验：保存前执行，error 拦截写入，warn 提示但不拦。 */
function validate(resource, candidate) {
  const issues = [];
  const r = candidate || resource;
  if (!r) return { ok: false, issues: [pushIssue(issues, 'error', 'missing', '资源不存在')] && issues };
  const label = String(r.label || '').trim();
  if (!label) pushIssue(issues, 'error', 'label', '名称不能为空');
  if (label.length > 120) pushIssue(issues, 'error', 'label', '名称不能超过 120 字');

  if (r.kind === 'tool') {
    if (r.level && !LEVELS.includes(r.level)) pushIssue(issues, 'error', 'level', `能级必须是 ${LEVELS.join(' / ')}`);
    const badLayer = (r.layers || []).filter((x) => !LAYERS.includes(x));
    if (badLayer.length) pushIssue(issues, 'error', 'layer', `层位只能是 ${LAYERS.join(' / ')}`);
  }
  if (r.kind === 'model' && !String(r.modelName || '').trim()) {
    pushIssue(issues, 'warn', 'model', '模型键名为空，导出时会用占位符');
  }
  if (r.scope && !['dedicated', 'general', 'unmarked'].includes(String(r.scope))) {
    pushIssue(issues, 'error', 'scope', '复用范围只能是专用（dedicated）、通用（general）或未标记（unmarked）');
  }
  if (r.kind === 'template' && !String(r.title || r.label || '').trim()) {
    pushIssue(issues, 'error', 'title', '模板名称不能为空');
  }

  const doc = String(r.doc || '');
  if (doc.length > MAX_DOC) pushIssue(issues, 'error', 'doc-size', `文档超过 ${Math.round(MAX_DOC / 1024)}KB 上限`);
  if (r.kind === 'skill' || r.kind === 'flow') {
    const required = ['## 链位置', '## 关键约束', '## 输入', '## 输出', '## 什么时候停', '## 卡在哪'];
    const missing = required.filter((h) => !doc.includes(h));
    if (missing.length === required.length) {
      pushIssue(issues, 'warn', 'sections', '正文缺少标准六段（链位置/关键约束/输入/输出/什么时候停/卡在哪）');
    } else if (missing.length) {
      pushIssue(issues, 'warn', 'sections', `正文缺少：${missing.map((x) => x.replace('## ', '')).join('、')}`);
    }
    if (!/^---\s*\n[\s\S]*?name:\s*\S+/m.test(doc) && !doc.includes('name:')) {
      pushIssue(issues, 'warn', 'frontmatter', '技能头缺少 name 字段');
    }
  }
  const unknown = registry
    .identifiersIn(doc)
    .filter(() => false); // 预留：后续可对未解析标识做提示
  if (unknown.length) pushIssue(issues, 'warn', 'refs', '正文含未入库的资源标识');
  return { ok: !issues.some((i) => i.level === 'error'), issues };
}

/* -------------------------------------------------------------- 写操作 - */

function snapshot(key, before) {
  const overlay = loadOverlay();
  const list = overlay.snapshots[key] || [];
  list.push({ at: Date.now(), resource: before });
  overlay.snapshots[key] = list.slice(-SNAPSHOT_LIMIT);
}

function edit(key, patch) {
  const before = effectiveGet(key);
  if (!before) return { ok: false, error: '资源不存在' };
  const clean = {};
  for (const [field, value] of Object.entries(patch || {})) {
    if (EDITABLE_FIELDS.has(field)) clean[field] = value;
  }
  /* 复用范围三态联动：scope 与中文标签必须一致，避免出现「专用 + 通用」这种自相矛盾的记录 */
  if ('scope' in clean) {
    const state = String(clean.scope || '').trim() || 'unmarked';
    clean.scope = state;
    clean.scopeType = state === 'dedicated' ? '专用' : state === 'general' ? '通用' : '';
    clean.scopeLabel = state === 'dedicated' ? '专用' : state === 'general' ? '通用' : '未标记';
  }
  const next = { ...before, ...clean };
  const verdict = validate(next, next);
  if (!verdict.ok) return { ok: false, error: verdict.issues.find((i) => i.level === 'error').message, issues: verdict.issues };
  snapshot(key, before);
  const overlay = loadOverlay();
  overlay.edits[key] = { ...(overlay.edits[key] || {}), ...clean };
  persist();
  effectiveCache = null;
  return { ok: true, issues: verdict.issues };
}

function saveDoc(key, body, title) {
  const before = effectiveGet(key);
  if (!before) return { ok: false, error: '资源不存在' };
  const text = String(body == null ? '' : body);
  if (text.length > MAX_DOC) return { ok: false, error: `文档超过 ${Math.round(MAX_DOC / 1024)}KB 上限` };
  const next = { ...before, doc: text, docTitle: title || before.docTitle };
  const verdict = validate(next, next);
  if (!verdict.ok) return { ok: false, error: verdict.issues.find((i) => i.level === 'error').message, issues: verdict.issues };
  snapshot(key, before);
  const overlay = loadOverlay();
  overlay.docs[key] = { body: text, title: title || before.docTitle || '', at: Date.now() };
  persist();
  return { ok: true, issues: verdict.issues };
}

function resetDoc(key) {
  const overlay = loadOverlay();
  if (!overlay.docs[key]) return { ok: true };
  delete overlay.docs[key];
  persist();
  return { ok: true };
}

function addResource(input) {
  const kind = String((input && input.kind) || '').trim();
  const id = String((input && input.id) || '').trim();
  if (!registry.isLibraryKind(kind)) return { ok: false, error: '资源库支持技能、知识、模板、模型、工具五类' };
  if (!ID_PATTERN.test(id)) return { ok: false, error: '标识需为小写字母/数字开头的 3–64 位（可含 . _ -）' };
  const key = `${kind}:${id}`;
  const overlay = loadOverlay();
  if (registry.get(key) || overlay.added[key]) return { ok: false, error: '同类型下标识已存在' };
  const scopeState = ['dedicated', 'general', 'unmarked'].includes(String(input.scope || '').trim())
    ? String(input.scope).trim()
    : 'unmarked';
  const resource = {
    kind,
    id,
    label: String(input.label || id),
    description: String(input.description || ''),
    scope: scopeState,
    scopeType: scopeState === 'dedicated' ? '专用' : scopeState === 'general' ? '通用' : '',
    scopeLabel: scopeState === 'dedicated' ? '专用' : scopeState === 'general' ? '通用' : '未标记',
    doc: String(input.doc || ''),
    docTitle: kind === 'skill' ? '技能全文（SKILL.md）' : '档案',
    docFormat: 'markdown',
    sourcePath: '',
    added: true,
  };
  const verdict = validate(resource, resource);
  if (!verdict.ok) return { ok: false, error: verdict.issues.find((i) => i.level === 'error').message, issues: verdict.issues };
  overlay.added[key] = resource;
  if (overlay.removed[key]) delete overlay.removed[key];
  persist();
  return { ok: true, key, issues: verdict.issues };
}

/**
 * 发布助理（助理库专用通道）。
 *
 * 助理不属于资源库四类（技能/知识/模型/工具），但已发布的助理必须能被
 * 工作台取用并导出，因此走 overlay.added 的独立入口：
 * kind='assistant'，与底库助理同等出现在 effectiveResources('assistant') 里。
 */
function publishAssistant(profile) {
  const input = profile || {};
  const id = String(input.id || '').trim();
  if (!ID_PATTERN.test(id)) return { ok: false, error: '标识需为小写字母/数字开头的 3–64 位（可含 . _ -）' };
  const key = `assistant:${id}`;
  if (registry.get(key)) return { ok: false, error: '与底库助理标识重名' };
  const label = String(input.label || '').trim();
  if (!label) return { ok: false, error: '助理名称不能为空' };
  const overlay = loadOverlay();
  const list = (input.duties || []).map((item) => String(item));
  const scopeState = ['dedicated', 'general', 'unmarked'].includes(String(input.scope || '').trim())
    ? String(input.scope).trim()
    : 'unmarked';
  const resource = {
    kind: 'assistant',
    id,
    label,
    description: String(input.description || ''),
    category: String(input.category || ''),
    role: String(input.role || ''),
    model: String(input.model || ''),
    duties: list,
    scope: scopeState,
    scopeType: scopeState === 'dedicated' ? '专用' : scopeState === 'general' ? '通用' : '',
    scopeLabel: scopeState === 'dedicated' ? '专用' : scopeState === 'general' ? '通用' : '未标记',
    boundaries: (input.boundaries || []).map((item) => String(item)),
    discipline: (input.discipline || []).map((item) => String(item)),
    doc: String(input.doc || ''),
    docTitle: '助理档案',
    docFormat: 'markdown',
    sourcePath: '',
    added: true,
    publishedAt: Date.now(),
  };
  overlay.added[key] = resource;
  if (overlay.removed[key]) delete overlay.removed[key];
  persist();
  effectiveCache = null;
  return { ok: true, key, resource };
}

/** 下架已发布助理（底库助理不可下架）。 */
function unpublishAssistant(id) {
  const key = `assistant:${String(id || '').trim()}`;
  if (registry.get(key)) return { ok: false, error: '底库助理不可下架' };
  const overlay = loadOverlay();
  if (!overlay.added[key]) return { ok: false, error: '助理不存在' };
  delete overlay.added[key];
  persist();
  effectiveCache = null;
  return { ok: true };
}

function removeResource(key) {
  const overlay = loadOverlay();
  if (!registry.isLibraryKind(registry.parseKey(key).kind)) return { ok: false, error: '该类别不在资源库范围内' };
  if (!registry.get(key) && !overlay.added[key]) return { ok: false, error: '资源不存在' };
  const added = overlay.added[key] || null;
  if (added) delete overlay.added[key];
  overlay.removed[key] = { at: Date.now(), added };
  persist();
  return { ok: true };
}

function restoreResource(key) {
  const overlay = loadOverlay();
  const tombstone = overlay.removed[key];
  if (!tombstone) return { ok: false, error: '该资源没有被删除' };
  if (tombstone.added) overlay.added[key] = tombstone.added;
  delete overlay.removed[key];
  persist();
  return { ok: true };
}

/** 回收站：已删除资源清单（含本地新增资源的原始数据，便于恢复）。 */
function removedList() {
  const overlay = loadOverlay();
  return Object.keys(overlay.removed)
    .map((key) => {
      const tombstone = overlay.removed[key] || {};
      const source = tombstone.added || registry.get(key) || {};
      const parsed = registry.parseKey(key);
      return {
        key,
        kind: source.kind || parsed.kind,
        label: source.label || key,
        at: tombstone.at || 0,
      };
    })
    .sort((a, b) => b.at - a.at);
}

function history(key) {
  const overlay = loadOverlay();
  return (overlay.snapshots[key] || []).slice().reverse();
}

function rollback(key, index) {
  const overlay = loadOverlay();
  const list = overlay.snapshots[key] || [];
  const at = list.length - 1 - Number(index || 0);
  if (at < 0 || at >= list.length) return { ok: false, error: '快照不存在' };
  const before = effectiveGet(key);
  const snapshotEntry = list[at];
  const target = snapshotEntry.resource;
  delete overlay.edits[key];
  delete overlay.docs[key];
  const editPatch = {};
  for (const field of EDITABLE_FIELDS) {
    if (JSON.stringify(target[field]) !== JSON.stringify(before ? before[field] : undefined)) {
      editPatch[field] = target[field];
    }
  }
  if (Object.keys(editPatch).length) overlay.edits[key] = editPatch;
  if (target.doc !== undefined && before && target.doc !== before.doc) {
    overlay.docs[key] = { body: target.doc, title: target.docTitle || '', at: Date.now() };
  }
  if (before) snapshot(key, before);
  persist();
  return { ok: true };
}

function clearOverlay() {
  cache = null;
  writeJSON(OVERLAY_KEY, emptyOverlay());
  return { ok: true };
}

/* ------------------------------------------------------------ 组装蓝图 - */

let assemblyCache = null;

function loadAssemblies() {
  if (assemblyCache) return assemblyCache;
  const data = readJSON(ASSEMBLY_KEY, null);
  assemblyCache = {
    version: 1,
    list: data && Array.isArray(data.list) ? data.list : [],
  };
  return assemblyCache;
}

function persistAssemblies() {
  return writeJSON(ASSEMBLY_KEY, loadAssemblies());
}

function slugify(text) {
  return String(text || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9\u4e00-\u9fa5-]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40);
}

function emptyAssembly(name) {
  return {
    id: '',
    name: String(name || '未命名智能体').slice(0, 80),
    persona: '',
    summary: '',
    assistants: [],
    skills: [],
    flows: [],
    nodes: [],
    tools: [],
    knowledge: [],
    models: { general: 'CM_LLM_GENERAL', small: 'CM_LLM_SMALL', embed: 'CM_LLM_EMBED' },
    commands: [],
    discipline: { gates4: true, dualSign: ['S17'], autoNever: ['S17'], execToolBan: true },
    createdAt: 0,
    updatedAt: 0,
    source: 'manual',
  };
}

function assemblyList() {
  return loadAssemblies()
    .list.slice()
    .sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
}

function assemblyGet(id) {
  return loadAssemblies().list.find((a) => a.id === String(id || '')) || null;
}

function assemblyCreate(input) {
  const data = loadAssemblies();
  if (data.list.length >= MAX_ASSEMBLIES) return { ok: false, error: `最多保存 ${MAX_ASSEMBLIES} 份蓝图` };
  const now = Date.now();
  const base = emptyAssembly(input && input.name);
  const assembly = { ...base, ...(input || {}) };
  const slug = slugify(assembly.name) || 'assembly';
  let id = slug;
  let n = 2;
  while (data.list.some((a) => a.id === id)) id = `${slug}-${n++}`;
  assembly.id = id;
  assembly.createdAt = now;
  assembly.updatedAt = now;
  data.list.push(assembly);
  if (!persistAssemblies()) return { ok: false, error: '本地存储已满，请先导出或删除旧蓝图' };
  return { ok: true, assembly };
}

function assemblyUpdate(id, patch) {
  const data = loadAssemblies();
  const index = data.list.findIndex((a) => a.id === String(id || ''));
  if (index < 0) return { ok: false, error: '蓝图不存在' };
  const next = { ...data.list[index], ...(patch || {}), id: data.list[index].id, updatedAt: Date.now() };
  data.list[index] = next;
  persistAssemblies();
  return { ok: true, assembly: next };
}

function assemblyRemove(id) {
  const data = loadAssemblies();
  const before = data.list.length;
  data.list = data.list.filter((a) => a.id !== String(id || ''));
  if (data.list.length === before) return { ok: false, error: '蓝图不存在' };
  persistAssemblies();
  return { ok: true };
}

function assemblyDuplicate(id) {
  const source = assemblyGet(id);
  if (!source) return { ok: false, error: '蓝图不存在' };
  return assemblyCreate({ ...source, name: `${source.name} 副本` });
}

/* ---------------------------------------------------------------- 统计 - */

function stats() {
  const overlay = loadOverlay();
  const bytes = (backend.getItem(OVERLAY_KEY) || '').length + (backend.getItem(ASSEMBLY_KEY) || '').length;
  return {
    edits: Object.keys(overlay.edits).length,
    docs: Object.keys(overlay.docs).length,
    added: Object.keys(overlay.added).length,
    removed: Object.keys(overlay.removed).length,
    snapshots: Object.keys(overlay.snapshots).length,
    assemblies: loadAssemblies().list.length,
    bytes,
    limit: 5 * 1024 * 1024,
  };
}

module.exports = {
  OVERLAY_KEY,
  ASSEMBLY_KEY,
  __setBackend,
  reset,
  migrate,
  effectiveResources,
  effectiveGet,
  isEdited,
  isRemoved,
  isAdded,
  validate,
  edit,
  saveDoc,
  resetDoc,
  addResource,
  removeResource,
  publishAssistant,
  unpublishAssistant,
  restoreResource,
  history,
  rollback,
  clearOverlay,
  oldSnapshots: history,
  removedList,
  slugify,
  emptyAssembly,
  assemblyList,
  assemblyGet,
  assemblyCreate,
  assemblyUpdate,
  assemblyRemove,
  assemblyDuplicate,
  stats,
  ID_PATTERN,
  LEVELS,
  LAYERS,
};