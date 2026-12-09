'use strict';

/**
 * 数据工作台 V2.0 · 客户端桥
 *
 * 页面里的 8 个 AI 助手不是脚本回复：本模块把 iframe 里的对话接到真实
 * DSH 会话（每个助手一个 agent preset），并把共享域数据存取代理出去。
 *
 * iframe 是 srcdoc，相对 fetch 不可靠，所以所有 HTTP/SSE 都由父窗口代做：
 *
 *   { __dshwb: 1, kind: 'hello' }                        → hello-ack
 *   { __dshwb: 1, kind: 'http', id, method, path, body } → http 应答
 *   { __dshwb: 1, kind: 'prompt', key, preset, text }    → 流式 agent-delta
 *   { __dshwb: 1, kind: 'stop', key }                    → 取消当前 turn
 *
 * 父窗口 → iframe：
 *
 *   { kind: 'hello-ack', ok, presets, rev, cwd }
 *   { kind: 'http', id, status, json }
 *   { kind: 'agent-delta', key, text, done, error }
 *   { kind: 'state', rev }
 */

const API = '/plugins/data-workbench/api';

/** 4 位已发布助理（助理库）→ 各自的真实 agent preset。 */
const ASSISTANT_PRESET = {
  'CM-ASSISTANT': 'wb-workbench',
  'AS-META': 'wb-knowledge',
  'AS-QC': 'wb-tasks',
  'AS-RELEASE': 'wb-automations',
};

/** 页面级 AI 助手 → preset。 */
const PAGE_PRESET = {
  workbench: 'wb-workbench',
  tasks: 'wb-tasks',
  automations: 'wb-automations',
  assistants: 'wb-assistants',
  skills: 'wb-skills',
  knowledge: 'wb-knowledge',
  tools: 'wb-tools',
  models: 'wb-models',
};

const ALL_PRESETS = Object.values(PAGE_PRESET);

function presetFor(page, assistantId) {
  if (page === 'assistants' && assistantId && ASSISTANT_PRESET[assistantId]) return ASSISTANT_PRESET[assistantId];
  if (assistantId && ASSISTANT_PRESET[assistantId]) return ASSISTANT_PRESET[assistantId];
  return PAGE_PRESET[page] || 'wb-workbench';
}

function pickText(chunk) {
  if (chunk == null) return '';
  if (typeof chunk === 'string') return chunk;
  if (chunk.type === 'text-delta') return chunk.text ?? chunk.delta ?? chunk.textDelta ?? '';
  return chunk.text ?? chunk.delta ?? chunk.textDelta ?? '';
}

function unwrap(entry) {
  if (entry && entry.type === 'event' && entry.event) return entry.event;
  return entry || {};
}

function foldEntries(entries) {
  let live = '';
  let durable = '';
  for (const raw of entries || []) {
    const entry = unwrap(raw);
    const type = entry.type;
    const payload = entry.data || {};
    if (type === 'assistant/message') {
      const message = payload.message || payload.data || {};
      const parts = Array.isArray(message.content) ? message.content : [];
      const text = parts
        .filter((part) => part && part.type !== 'reasoning' && typeof part.text === 'string')
        .map((part) => part.text)
        .join('');
      if (text) durable = text;
    } else if (type === 'assistant/live-chunk' || type === 'assistant/chunk') {
      const chunk = payload.chunk || payload.data || payload;
      const text = pickText(chunk);
      if (text) live += text;
    }
  }
  return durable || live;
}

function durableOf(entries) {
  let durable = '';
  for (const e of entries || []) {
    if (e.type === 'assistant/message') {
      const message = (e.data && (e.data.message || e.data.data)) || {};
      const parts = Array.isArray(message.content) ? message.content : [];
      const text = parts
        .filter((part) => part && part.type !== 'reasoning' && typeof part.text === 'string')
        .map((part) => part.text)
        .join('');
      if (text) durable = text;
    }
  }
  return durable;
}

function snapshotOf(source, fallback) {
  if (!source) return fallback;
  try {
    if (typeof source.getSnapshot === 'function') return source.getSnapshot();
    if (typeof source.snapshot === 'function') return source.snapshot();
    if (source.snapshot !== undefined) return source.snapshot;
  } catch { /* keep fallback */ }
  return fallback;
}

function installBridge(ctx) {
  if (typeof window === 'undefined' || typeof window.addEventListener !== 'function') return () => {};
  if (window.__dshwbBridgeInstalled) return window.__dshwbBridgeInstalledDispose || (() => {});
  window.__dshwbBridgeInstalled = true;

  const sessions = new Map();
  const windows = new Set();
  let cwd = null;
  let cacheReady = false;

  const send = (win, payload) => {
    try { if (win && !win.closed) win.postMessage(payload, '*'); } catch { /* iframe gone */ }
  };

  const broadcast = (payload) => {
    for (const win of windows) send(win, payload);
  };

  const postState = (rev) => {
    broadcast({ kind: 'state', rev });
  };

  const get = async (path) => {
    const response = await fetch(API + path, { cache: 'no-store' });
    const json = await response.json().catch(() => null);
    return { status: response.status, json };
  };

  const ensureCwd = async () => {
    if (cacheReady) return cwd;
    try {
      const { json } = await get('/config');
      cwd = json && json.cwd ? json.cwd : null;
    } catch { cwd = null; }
    cacheReady = true;
    return cwd;
  };

  const ensureSession = async (key, preset) => {
    const existing = sessions.get(key);
    if (existing && existing.sessionId) return existing;
    const dir = await ensureCwd();
    const sessionId = await ctx.sessions.create(dir ? { cwd: dir, agentPreset: preset } : { agentPreset: preset });
    const ref = ctx.sessions.retain(sessionId, { source: 'data-workbench-v2' });
    const binding = await ref.ready;
    const entry = { key, preset, sessionId, ref, binding, text: '', running: false, win: null, offEvent: null, offSession: null };
    // The client session view must be opened before a turn produces live events.
    if (binding.session && typeof binding.session.open === 'function') {
      try { await binding.session.open(); } catch { /* open is idempotent */ }
    }

    const dbg = (...args) => { if (typeof console !== 'undefined') console.log('[wb-debug]', ...args); };

    const turnText = () => {
      const window = snapshotOf(binding.eventSource, null);
      return window && window.entries ? foldEntries(window.entries) : '';
    };

    /**
     * A turn settles in the session before the event window republishes the
     * assistant message, so re-read the window a few times before reporting.
     */
    const finishTurn = (target, attempts = 12) => {
      if (target.finished) return;
      target.finished = true;
      const tick = (left) => {
        const text = turnText();
        if (text) {
          target.text = text;
          send(target.win, { kind: 'agent-delta', key: target.key, text, done: true });
          return;
        }
        if (left <= 0) {
          const s = snapshotOf(binding.session, null);
          const failure = (s && (s.promptError || s.lastAgentError)) || null;
          const message = failure ? String((failure && failure.message) || failure) : '（本轮没有文本输出）';
          dbg('turn-empty', message.slice(0, 200));
          send(target.win, { kind: 'agent-delta', key: target.key, text: message, done: true, error: failure ? message : undefined });
          return;
        }
        setTimeout(() => tick(left - 1), 350);
      };
      tick(attempts);
    };

    const bump = () => {
      const text = turnText();
      const session = snapshotOf(binding.session, null);
      const running = !!(session && session.running);
      if (text && text !== entry.text) {
        entry.text = text;
        if (!entry.finished) send(entry.win, { kind: 'agent-delta', key, text, done: false });
      }
      if (!running && entry.running) {
        entry.running = false;
        finishTurn(entry);
      }
      if (running) entry.running = true;
    };

    if (binding.eventSource && typeof binding.eventSource.subscribe === 'function') {
      entry.offEvent = binding.eventSource.subscribe(bump);
    }
    if (binding.session && typeof binding.session.subscribe === 'function') {
      entry.offSession = binding.session.subscribe(bump);
    }

    try { if (typeof binding.session.rename === 'function') await binding.session.rename('数据工作台 · ' + preset); } catch { /* cosmetic */ }

    entry.finish = () => finishTurn(entry);
    sessions.set(key, entry);
    return entry;
  };

  const probeSession = async (preset) => {
    const dir = await ensureCwd();
    const started = Date.now();
    const out = { preset: preset || '(default)', stages: [] };
    try {
      const sessionId = await ctx.sessions.create(preset ? { cwd: dir, agentPreset: preset } : { cwd: dir });
      out.sessionId = sessionId;
      const ref = ctx.sessions.retain(sessionId, { source: 'data-workbench-v2' });
      const binding = await ref.ready;
      out.stages.push('ready');
      if (typeof binding.session.open === 'function') { await binding.session.open(); out.stages.push('open:' + String(binding.session.openState)); }
      const events = [];
      const offE = binding.eventSource.subscribe(() => {
        const w = snapshotOf(binding.eventSource, null);
        if (w && w.entries) { events.length = 0; for (const e of w.entries) events.push(unwrap(e)); }
      });
      const offS = binding.session.subscribe(() => {});
      const res = await binding.session.prompt([{ type: 'text', text: '只回复四个字：收到完成' }], 'queue');
      out.stages.push('prompt:' + JSON.stringify(res || null).slice(0, 200));
      const deadline = Date.now() + 100000;
      let sawRunning = false;
      while (Date.now() < deadline) {
        await new Promise((r) => setTimeout(r, 500));
        const s = snapshotOf(binding.session, null);
        if (s && s.running) sawRunning = true;
        if (sawRunning && s && !s.running) break;
        if (!sawRunning && Date.now() - started > 40000) break;
      }
      await new Promise((r) => setTimeout(r, 800));
      const s = snapshotOf(binding.session, null);
      out.ms = Date.now() - started;
      out.sawRunning = sawRunning;
      out.promptError = s && s.promptError ? String(s.promptError) : null;
      out.lastAgentError = s && s.lastAgentError ? String(s.lastAgentError.message || s.lastAgentError) : null;
      out.types = events.map((e) => e && e.type);
      out.text = durableOf(events).slice(0, 400);
      out.assistantStream = JSON.stringify(binding.session.assistantStream || null).slice(0, 600);
      out.rawTail = JSON.stringify(events.slice(-6)).slice(0, 2000);
      offE(); offS();
      try { if (typeof binding.session.cancel === 'function') await binding.session.cancel(); } catch { /* idle */ }
      try { if (ref && typeof ref.release === 'function') ref.release(); } catch { /* detached */ }
    } catch (error) {
      out.error = String((error && error.stack) || error);
    }
    return out;
  };

  const handlePrompt = async (win, message) => {
    // One dedicated DSH session per page assistant: the page sends `page` (and
    // `assistantId` on 助理库), the bridge picks that assistant's own preset.
    const page = message.page || message.key || 'workbench';
    const key = message.key || page;
    const preset = message.preset || presetFor(page, message.assistantId);
    const entry = await ensureSession(key, preset);
    entry.win = win;
    entry.text = '';
    entry.running = false;
    entry.finished = false;
    send(win, { kind: 'agent-delta', key: key, text: '', done: false, started: true });
    const content = [{ type: 'text', text: message.text }];
    try {
      const result = await entry.binding.session.prompt(content, 'queue');
      if (result && result.ok === false) {
        entry.finished = true;
        send(win, { kind: 'agent-delta', key: key, text: '', done: true, error: (result.error && result.error.message) || 'prompt 被拒绝' });
        return;
      }
      // Watchdog: if the turn never flips `running` or ends without republishing
      // the assistant message, still settle the bubble instead of hanging.
      setTimeout(() => { if (!entry.finished) entry.finish(); }, 150000);
    } catch (error) {
      entry.finished = true;
      send(win, { kind: 'agent-delta', key: key, text: '', done: true, error: error && error.message ? error.message : String(error) });
    }
  };

  const handleStop = async (message) => {
    const entry = sessions.get(message.key || message.page);
    if (!entry) return;
    try { await entry.binding.session.cancel(); } catch { /* already idle */ }
    entry.running = false;
    send(entry.win, { kind: 'agent-delta', key: entry.key, text: entry.text, done: true, stopped: true });
  };

  const handleHttp = async (win, message) => {
    const request = message.request || {};
    try {
      const response = await fetch(API + (request.path || '/state'), {
        method: request.method || 'GET',
        headers: request.body === undefined ? undefined : { 'content-type': 'application/json' },
        body: request.body === undefined ? undefined : JSON.stringify(request.body),
        cache: 'no-store',
      });
      const json = await response.json().catch(() => null);
      send(win, { kind: 'http', id: message.id, status: response.status, json });
    } catch (error) {
      send(win, { kind: 'http', id: message.id, status: 0, json: { ok: false, error: error && error.message ? error.message : String(error) } });
    }
  };

  const onMessage = (event) => {
    const data = event.data;
    if (!data || data.__dshwb !== 1) return;
    const win = event.source;
    if (!win || typeof win.postMessage !== 'function') return;
    switch (data.kind) {
      case 'hello':
        windows.add(win);
        ensureCwd().then(() => {
          const e2e = /[?&]e2e=1\b/.test(String(window.location && window.location.search || ''));
          send(win, { kind: 'hello-ack', ok: true, e2e, presets: ALL_PRESETS, rev: 0, cwd: cwd || '' });
        });
        break;
      case 'http':
        handleHttp(win, data);
        break;
      case 'prompt':
        handlePrompt(win, data).catch((error) => send(win, { kind: 'agent-delta', key: data.key, text: '', done: true, error: error && error.message ? error.message : String(error) }));
        break;
      case 'probe':
        probeSession(data.preset || null)
          .then((out) => send(win, { kind: 'probe-result', out }))
          .catch((error) => send(win, { kind: 'probe-result', out: { error: String(error) } }));
        break;
      case 'stop':
        handleStop(data);
        break;
      default:
        break;
    }
  };

  window.addEventListener('message', onMessage);

  let source = null;
  try {
    source = new EventSource(API + '/events');
    source.addEventListener('message', (event) => {
      try {
        const payload = JSON.parse(event.data || '{}');
        if (payload.type === 'state') postState(payload.rev);
        else if (payload.type === 'ui') broadcast({ kind: 'ui', action: payload.action });
      } catch { /* heartbeat */ }
    });
  } catch { source = null; }

  const dispose = () => {
    window.removeEventListener('message', onMessage);
    if (source) { try { source.close(); } catch { /* gone */ } }
    for (const entry of sessions.values()) {
      try { entry.offEvent && entry.offEvent(); } catch { /* gone */ }
      try { entry.offSession && entry.offSession(); } catch { /* gone */ }
      try { entry.ref && entry.ref.release(); } catch { /* gone */ }
    }
    sessions.clear();
    windows.clear();
    window.__dshwbBridgeInstalled = false;
    window.__dshwbBridgeInstalledDispose = null;
  };

  window.__dshwbBridgeInstalledDispose = dispose;
  return dispose;
}

module.exports = { installBridge, presetFor, ASSISTANT_PRESET, PAGE_PRESET, ALL_PRESETS };
