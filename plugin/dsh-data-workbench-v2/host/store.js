/**
 * Domain store shared by the Host routes and the per-preset tool plugins.
 *
 * The browser (iframe app) owns the UI; this module owns *domain data* so real
 * DSH agents can act on the same 数据工作台 as the user. A single Node module
 * instance is imported by every mount (top-level row + one row per preset), so
 * the singleton below is the shared source of truth and no cordis service is
 * provided inside preset realms (that would trip the isolate-realm check).
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { homedir } from 'node:os';

const DOMAIN_KEYS = [
  'templateId', 'workflow', 'matched', 'published', 'publishedAuto', 'proposal', 'batch',
  'resources', 'assistants', 'activeAssistant', 'automations', 'aiTasks', 'meta'
];

const store = {
  rev: 0,
  updatedAt: 0,
  domain: null,
  origin: null,
  audit: [],
  listeners: new Set(),
  writing: null
};

export function statePath() {
  const home = process.env.DSH_HOME || join(homedir(), '.dsh');
  return join(home, 'storages', 'data-workbench-v2', 'state.json');
}

function restore() {
  try {
    const raw = readFileSync(statePath(), 'utf8');
    const saved = JSON.parse(raw);
    if (saved && typeof saved.rev === 'number' && saved.domain && typeof saved.domain === 'object') {
      store.rev = saved.rev;
      store.updatedAt = saved.updatedAt || 0;
      store.domain = saved.domain;
    }
  } catch { /* first boot: no state yet */ }
}

function persist() {
  if (store.writing) return;
  store.writing = setTimeout(() => {
    store.writing = null;
    try {
      const file = statePath();
      mkdirSync(dirname(file), { recursive: true });
      writeFileSync(file, JSON.stringify({ rev: store.rev, updatedAt: store.updatedAt, domain: store.domain }));
    } catch (error) {
      console.error('[data-workbench] persist failed:', error && error.message);
    }
  }, 150);
}

export function getState() {
  return { rev: store.rev, updatedAt: store.updatedAt, domain: store.domain };
}

export function hasDomain() {
  return store.domain != null;
}

function emit(payload) {
  for (const listener of store.listeners) {
    try { listener(payload); } catch { /* a dead SSE socket must not break mutations */ }
  }
}

export function subscribe(listener) {
  store.listeners.add(listener);
  return () => store.listeners.delete(listener);
}

function normalize(domain) {
  if (domain == null || typeof domain !== 'object' || Array.isArray(domain)) {
    throw new Error('domain 必须是对象');
  }
  const out = {};
  for (const key of DOMAIN_KEYS) if (Object.hasOwn(domain, key)) out[key] = domain[key];
  if (!out.resources || typeof out.resources !== 'object') {
    throw new Error('domain.resources 缺失');
  }
  if (!Array.isArray(out.workflow)) throw new Error('domain.workflow 缺失');
  return out;
}

/** Whole-domain replace, posted by the app after a user edit. */
export function replaceDomain(domain, origin = 'ui') {
  store.domain = normalize(domain);
  store.rev += 1;
  store.updatedAt = Date.now();
  store.origin = origin;
  persist();
  emit({ type: 'state', rev: store.rev, origin });
  return store.rev;
}

/** Reset to "no domain yet" (test/bootstrap); an optional seed is accepted. */
export function resetDomain(seed) {
  store.domain = seed == null ? null : normalize(seed);
  store.rev += 1;
  store.updatedAt = Date.now();
  store.origin = 'reset';
  persist();
  emit({ type: 'state', rev: store.rev, origin: 'reset' });
  return store.rev;
}

/** Read-modify-write used by agent tools. */
export function mutateDomain(origin, fn) {
  if (!store.domain) throw new Error('工作台数据尚未初始化：请先在 DSH 侧边栏打开「数据工作台 V2.0」面板，再让我操作。');
  const result = fn(store.domain);
  store.rev += 1;
  store.updatedAt = Date.now();
  store.origin = origin;
  persist();
  emit({ type: 'state', rev: store.rev, origin });
  return result;
}

/** UI navigation / highlight requests raised by tools (consumed by the app). */
export function emitUi(action) {
  emit({ type: 'ui', action });
}

export function pushAudit(entry) {
  store.audit.unshift({ at: new Date().toISOString(), ...entry });
  if (store.audit.length > 200) store.audit.length = 200;
}

export function getAudit(limit = 20) {
  return store.audit.slice(0, limit);
}

restore();
