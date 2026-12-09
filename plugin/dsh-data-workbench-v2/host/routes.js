/**
 * HTTP surface of the workbench Host half.
 *
 *  GET  /plugins/data-workbench/api/config  → { cwd, rev }
 *  GET  /plugins/data-workbench/api/state   → { rev, updatedAt, domain }
 *  POST /plugins/data-workbench/api/state   → whole-domain replace (baseRev guard)
 *  GET  /plugins/data-workbench/api/events  → SSE {type:'state'|'ui', ...}
 *
 * The browser panel is same-origin, so requests carry no auth header; the
 * origin check below only rejects cross-site pages that happen to know the port.
 */
import { getState, replaceDomain, resetDomain, subscribe } from './store.js';

const BASE = '/plugins/data-workbench/api';
const BODY_LIMIT = 8 * 1024 * 1024;

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'content-length': Buffer.byteLength(body)
  });
  res.end(body);
}

function sameOrigin(req) {
  const origin = req.headers.origin;
  if (!origin) return true;
  try {
    const url = new URL(origin);
    return url.host === req.headers.host;
  } catch {
    return false;
  }
}

async function readBody(req) {
  if (req.method !== 'POST' && req.method !== 'PUT') return {};
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > BODY_LIMIT) throw new Error('body too large');
    chunks.push(chunk);
  }
  if (!chunks.length) return {};
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw new Error('invalid json body');
  }
}

export function registerRoutes(ctx, webServer) {
  const disposers = [];

  disposers.push(webServer.register({
    kind: 'exact',
    path: `${BASE}/config`,
    handler: async (req, res) => {
      if (!sameOrigin(req)) return sendJson(res, 403, { ok: false, error: 'cross-origin' });
      sendJson(res, 200, { ok: true, cwd: process.cwd(), rev: getState().rev });
    }
  }));

  disposers.push(webServer.register({
    kind: 'exact',
    path: `${BASE}/mode`,
    handler: async (req, res) => {
      if (!sameOrigin(req)) return sendJson(res, 403, { ok: false, error: 'cross-origin' });
      // 面板运行在浏览器侧，无法读 process.env；由宿主把「是否启用真实 agent」告诉面板。
      const agent = process.env.DSH_DATA_WORKBENCH_AGENT !== 'off';
      sendJson(res, 200, { ok: true, agent });
    }
  }));

  disposers.push(webServer.register({
    kind: 'exact',
    path: `${BASE}/state`,
    handler: async (req, res) => {
      if (!sameOrigin(req)) return sendJson(res, 403, { ok: false, error: 'cross-origin' });
      try {
        if (req.method === 'GET') {
          const state = getState();
          return sendJson(res, 200, { ok: true, rev: state.rev, updatedAt: state.updatedAt, domain: state.domain });
        }
        if (req.method !== 'POST') return sendJson(res, 405, { ok: false, error: 'method not allowed' });
        const body = await readBody(req);
        const current = getState();
        if (current.domain && Number.isFinite(body.baseRev) && body.baseRev < current.rev) {
          return sendJson(res, 409, { ok: false, error: 'conflict', rev: current.rev, domain: current.domain });
        }
        const rev = replaceDomain(body.domain, body.origin || 'ui');
        sendJson(res, 200, { ok: true, rev });
      } catch (error) {
        sendJson(res, 400, { ok: false, error: error && error.message ? error.message : String(error) });
      }
    }
  }));

  disposers.push(webServer.register({
    kind: 'exact',
    path: `${BASE}/reset`,
    handler: async (req, res) => {
      if (req.method !== 'POST') return sendJson(res, 405, { ok: false, error: 'method not allowed' });
      if (!sameOrigin(req)) return sendJson(res, 403, { ok: false, error: 'cross-origin' });
      try {
        const body = await readBody(req);
        const rev = resetDomain(body && body.domain ? body.domain : null);
        sendJson(res, 200, { ok: true, rev });
      } catch (error) {
        sendJson(res, 400, { ok: false, error: error && error.message ? error.message : String(error) });
      }
    }
  }));

  disposers.push(webServer.register({
    kind: 'exact',
    path: `${BASE}/events`,
    handler: (req, res) => {
      if (req.method !== 'GET') return sendJson(res, 405, { ok: false, error: 'method not allowed' });
      res.writeHead(200, {
        'content-type': 'text/event-stream; charset=utf-8',
        'cache-control': 'no-store',
        connection: 'keep-alive',
        'x-accel-buffering': 'no'
      });
      res.write(': connected\n\n');
      const unsubscribe = subscribe((payload) => {
        try {
          res.write(`data: ${JSON.stringify(payload)}\n\n`);
        } catch { /* socket gone */ }
      });
      const heartbeat = setInterval(() => {
        try { res.write(': ping\n\n'); } catch { /* ignore */ }
      }, 25000);
      const close = () => {
        clearInterval(heartbeat);
        unsubscribe();
        res.end();
      };
      req.on('close', close);
      req.on('error', close);
    }
  }));

  ctx.effect(() => () => {
    for (const dispose of disposers) {
      try { dispose(); } catch { /* already gone */ }
    }
  }, 'data-workbench:routes');
}
