/**
 * E2E harness: boots an isolated DSH web host with the plugin installed,
 * opens the plugin panel and drives the embedded application with puppeteer.
 *
 * The project is driven exactly the way a user would drive it (real DSH shell,
 * real sidebar entry, real iframe), so acceptance here also proves that the
 * plugin — not a hand-opened HTML file — satisfies the spec's acceptance plan.
 */
import { spawn } from 'node:child_process';
import { existsSync, readFileSync, mkdirSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir, tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const APP = '/Applications/DeepSeek Harness.app';
export const PLUGIN_ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
/** Isolated DSH_HOME for acceptance runs; override with DSH_E2E_HOME. */
export const DEFAULT_HOME = process.env.DSH_E2E_HOME || '/tmp/dsh-e2e';

/**
 * Creates (or refreshes) the isolated profile that links this checkout, so the
 * acceptance suite is reproducible on a clean machine:
 *   profiles/e2e/package.json  → deps: link:<plugin root>, bundles: base+web+plugin
 *   profiles/e2e/node_modules/dsh-data-workbench-v2 → symlink to the checkout
 */
/**
 * Isolated acceptance profiles start without the machine's model routing, so a
 * session would fall back to the api-key provider and every turn would fail with
 * "DeepSeek Messages transport failed". Copy the two routing rows the desktop
 * profile already uses (llm-pi-ai provider table + default model) verbatim.
 */
export function modelRoutingRows() {
  const desktopPatch = join(homedir(), '.dsh', 'profiles', 'desktop', 'cordis.patch.yml');
  if (!existsSync(desktopPatch)) return '';
  const text = readFileSync(desktopPatch, 'utf8');
  const parts = text.split(/\n(?=- id: )/);
  const keep = parts.filter((part) => /^- id: (llm-pi-ai|agent-default-model|permission)\b/m.test(part));
  if (!keep.length) return '';
  return '\n' + keep.map((part) => part.trimEnd()).join('\n') + '\n';
}

export function ensureProfile({ home = DEFAULT_HOME, profile = 'e2e', pluginRoot = PLUGIN_ROOT } = {}) {
  const profileDir = join(home, 'profiles', profile);
  const modulesDir = join(profileDir, 'node_modules');
  mkdirSync(modulesDir, { recursive: true });
  const pkg = {
    name: `dsh-profile-${profile}`,
    private: true,
    dependencies: { 'dsh-data-workbench-v2': `link:${pluginRoot}` },
    dsh: { profile: { bundles: ['@deepseek-ai/dsh-base', '@deepseek-ai/dsh-web-app', 'dsh-data-workbench-v2'] } },
  };
  writeFileSync(join(profileDir, 'package.json'), `${JSON.stringify(pkg, null, 2)}\n`);
  // The bundle patch carries the plugin row plus the eight wb-* agent presets.
  // An isolated profile starts empty, so the acceptance host must install the
  // same rows the delivery installs into a user profile.
  const patch = join(profileDir, 'cordis.patch.yml');
  const bundlePatch = readFileSync(join(pluginRoot, 'cordis.patch.yml'), 'utf8');
  const current = existsSync(patch) ? readFileSync(patch, 'utf8') : '';
  const desired = bundlePatch + modelRoutingRows();
  if (current !== desired) writeFileSync(patch, desired);
  const link = join(modulesDir, 'dsh-data-workbench-v2');
  if (!existsSync(link)) symlinkSync(pluginRoot, link, 'dir');
  return { home, profile, profileDir, pluginRoot };
}

export function resolvePuppeteer() {
  const candidates = [
    join(process.cwd(), 'node_modules'),
    '/Users/apple/.dsh/profiles/desktop/node_modules',
    join(process.env.HOME || '/Users/apple', '.dsh/profiles/desktop/node_modules'),
  ];
  for (const root of candidates) {
    const entry = join(root, 'puppeteer-core');
    if (existsSync(entry)) {
      const require = createRequire(join(root, 'noop.js'));
      return require('puppeteer-core');
    }
  }
  throw new Error('puppeteer-core not found; run `npm i -D puppeteer-core@25` or install it into ~/.dsh/profiles/desktop');
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function portInUse(port) {
  try {
    const res = await fetch(`http://127.0.0.1:${port}/`, { signal: AbortSignal.timeout(600) });
    return res.status > 0;
  } catch {
    return false;
  }
}

export async function killPort(port) {
  const { execFileSync } = await import('node:child_process');
  try {
    const out = execFileSync('lsof', ['-ti', `tcp:${port}`, '-sTCP:LISTEN'], { encoding: 'utf8' });
    for (const pid of out.split('\n').map((s) => s.trim()).filter(Boolean)) {
      try { process.kill(Number(pid), 'SIGTERM'); } catch { /* already gone */ }
    }
    await sleep(600);
  } catch { /* nothing listening */ }
}

/**
 * Boots `dsh web` from an isolated DSH_HOME whose `e2e` profile already links
 * this plugin. Returns the tokened URL and a stop() function.
 */
function seedCredentials(home) {
  // The isolated profile needs the model credential of the real user profile,
  // otherwise every assistant turn fails with "no API key". Copy (never link)
  // the store so acceptance runs cannot mutate the user's credentials.
  const source = join(process.env.HOME || '/Users/apple', '.dsh', '.credentials.yaml');
  const target = join(home, '.credentials.yaml');
  try {
    if (existsSync(source) && !existsSync(target)) {
      mkdirSync(home, { recursive: true });
      const text = readFileSync(source);
      writeFileSync(target, text, { mode: 0o600 });
    }
  } catch { /* best effort: demo-mode cases still run without a model */ }
}

export async function bootHost({ home = DEFAULT_HOME, profile = 'e2e', port = 7789 } = {}) {
  await killPort(port);
  ensureProfile({ home, profile });
  // A previous run's persisted domain would leak into this one (renamed nodes,
  // E2E resources, running automations), so every boot starts from fixtures.
  try { rmSync(join(home, 'storages', 'data-workbench-v2'), { recursive: true, force: true }); } catch { /* first boot */ }
  seedCredentials(home);
  const bin = join(APP, 'Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/dsh/lib/bin.js');
  const exe = join(APP, 'Contents/MacOS/DeepSeek Harness');
  const logPath = join(home, `boot-${port}.log`);
  mkdirSync(home, { recursive: true });
  const child = spawn(exe, [bin, '--profile', profile, '--port', String(port), '--no-open'], {
    env: { ...process.env, DSH_HOME: home, ELECTRON_RUN_AS_NODE: '1' },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let log = '';
  const onData = (buf) => { log += String(buf); };
  child.stdout.on('data', onData);
  child.stderr.on('data', onData);
  const deadline = Date.now() + 90_000;
  let url = null;
  while (Date.now() < deadline) {
    const m = log.match(/http:\/\/127\.0\.0\.1:\d+\/\?token=[A-Za-z0-9_-]+/);
    if (m) { url = m[0]; break; }
    if (child.exitCode !== null) break;
    await sleep(400);
  }
  if (!url) {
    child.kill('SIGKILL');
    throw new Error(`dsh web did not become ready on port ${port}.\n--- log ---\n${log.slice(-4000)}`);
  }
  const stop = async () => {
    try { child.kill('SIGTERM'); } catch { /* gone */ }
    await sleep(500);
    await killPort(port);
  };
  return { url, port, logPath, log: () => log, stop };
}

/** Opens the DSH shell, activates the plugin panel and returns the iframe app frame. */
export async function openPanel(page, url, { timeout = 60_000 } = {}) {
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  const ok = await page.waitForFunction(
    (label) => [...document.querySelectorAll('button, [role="button"], a')]
      .some((el) => el.textContent.replace(/\s+/g, ' ').trim() === label),
    { timeout, polling: 200 },
    '数据工作台V2.0',
  ).then(() => true).catch(() => false);
  if (!ok) throw new Error('sidebar entry 数据工作台V2.0 not found — plugin not loaded');
  await page.evaluate((label) => {
    const el = [...document.querySelectorAll('button, [role="button"], a')]
      .find((x) => x.textContent.replace(/\s+/g, ' ').trim() === label);
    el.click();
  }, '数据工作台V2.0');
  const frame = await waitForAppFrame(page, timeout);
  return frame;
}

export async function waitForAppFrame(page, timeout = 60_000) {
  const deadline = Date.now() + timeout;
  while (Date.now() < deadline) {
    const frame = page.frames().find((f) => f !== page.mainFrame() && /srcdoc|data:text\/html/.test(f.url()));
    if (frame) {
      const ready = await frame.evaluate(() => {
        try { return document.readyState === 'complete' && typeof state !== 'undefined' && !!document.querySelector('#view'); } catch { return false; }
      }).catch(() => false);
      if (ready) return frame;
    }
    await sleep(150);
  }
  throw new Error('plugin panel iframe did not become ready');
}

/** Builds the per-case helper API used by the case modules. */
export function makeUi(frame) {
  const norm = (s) => String(s == null ? '' : s).replace(/\s+/g, ' ').trim();

  const ev = (fn, ...args) => frame.evaluate(fn, ...args);

  const ui = {
    frame,
    async text(sel) {
      return ev((s) => {
        const el = document.querySelector(s);
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : null;
      }, sel);
    },
    async count(sel) { return ev((s) => document.querySelectorAll(s).length, sel); },
    async exists(sel) { return ev((s) => !!document.querySelector(s), sel); },
    async state() { return ev(() => JSON.parse(JSON.stringify(state))); },
    async stats() { return ev(() => wfStats()); },
    async toast() {
      return ev(() => {
        const el = document.querySelector('#toast-root .toast span');
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : '';
      });
    },
    async toastKind() {
      return ev(() => {
        const el = document.querySelector('#toast-root .toast');
        return el ? el.className : '';
      });
    },
    async modalTitle() {
      return ev(() => {
        const el = document.querySelector('#modal-root .modal-title');
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : '';
      });
    },
    async drawerTitle() {
      return ev(() => {
        const el = document.querySelector('.drawer .drawer-title');
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : '';
      });
    },
    async click(sel, { index = 0 } = {}) {
      const ok = await ev((s, i) => {
        const el = document.querySelectorAll(s)[i];
        if (!el) return false;
        el.scrollIntoView({ block: 'center' });
        el.click();
        return true;
      }, sel, index);
      if (!ok) throw new Error(`click: no element for ${sel}[${index}]`);
      await sleep(120);
    },
    async clickText(text, { scope = 'body', tag = 'button, [data-action], a, [role=button]' } = {}) {
      const ok = await ev((t, sc, tg) => {
        const root = document.querySelector(sc) || document.body;
        const want = t.replace(/\s+/g, ' ').trim();
        const nodes = [...root.querySelectorAll(tg)];
        const hit = nodes.find((el) => {
          const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join('');
          const all = el.textContent.replace(/\s+/g, ' ').trim();
          return all === want || own.replace(/\s+/g, ' ').trim() === want;
        });
        if (!hit) return false;
        hit.scrollIntoView({ block: 'center' });
        hit.click();
        return true;
      }, text, scope, tag);
      if (!ok) throw new Error(`clickText: no clickable "${text}" under ${scope}`);
      await sleep(120);
    },
    async containsText(text, { scope = 'body' } = {}) {
      return ev((t, sc) => {
        const root = document.querySelector(sc) || document.body;
        return root.textContent.replace(/\s+/g, ' ').includes(t.replace(/\s+/g, ' '));
      }, text, scope);
    },
    async bodyText() { return ev(() => document.body.innerText.replace(/\s+\n/g, '\n').trim()); },
    async type(sel, value) {
      const ok = await ev((s, v) => {
        const el = document.querySelector(s);
        if (!el) return false;
        el.focus();
        el.value = v;
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
        return true;
      }, sel, value);
      if (!ok) throw new Error(`type: no element ${sel}`);
    },
    async pressEnter(sel) {
      await ev((s) => {
        const el = document.querySelector(s);
        if (!el) throw new Error('no element ' + s);
        const form = el.closest('form');
        if (form) form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
        else el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
      }, sel);
      await sleep(120);
    },
    async nav(route) {
      await ui.click(`button.nav-item[data-route="${route}"]`);
      await sleep(200);
    },
    /** Sends a message in the AI chat of the given surface and waits for the reply. */
    async chat(scopeSel, message, { wait = 1600 } = {}) {
      const inputSel = `${scopeSel} .chat-input`;
      await ui.type(inputSel, message);
      await ui.pressEnter(inputSel);
      await sleep(wait);
    },
    async lastAi(scopeSel) {
      return ev((s) => {
        const nodes = [...document.querySelectorAll(`${s} .msg.ai`)];
        const el = nodes[nodes.length - 1];
        return el ? el.textContent.replace(/\s+/g, ' ').trim() : null;
      }, scopeSel);
    },
    async aiCount(scopeSel) { return ev((s) => document.querySelectorAll(`${s} .msg.ai`).length, scopeSel); },
    async screenshot(file) { await frame.page().screenshot({ path: file, fullPage: false }); },
    sleep,
    norm,
  };
  return ui;
}

/** Assertion helpers that produce readable failures. */
export function makeAssert(caseId) {
  const fail = (msg) => { throw new Error(`[${caseId}] ${msg}`); };
  return {
    ok(cond, msg) { if (!cond) fail(msg); },
    eq(actual, expected, what) {
      const a = JSON.stringify(actual);
      const e = JSON.stringify(expected);
      if (a !== e) fail(`${what}: expected ${e}, got ${a}`);
    },
    includes(haystack, needle, what) {
      if (!String(haystack || '').includes(needle)) fail(`${what}: expected to include "${needle}", got "${String(haystack).slice(0, 300)}"`);
    },
    notIncludes(haystack, needle, what) {
      if (String(haystack || '').includes(needle)) fail(`${what}: expected NOT to include "${needle}"`);
    },
    gt(actual, min, what) { if (!(actual > min)) fail(`${what}: expected > ${min}, got ${actual}`); },
  };
}

export { sleep, rmSync, readFileSync, dirname };
