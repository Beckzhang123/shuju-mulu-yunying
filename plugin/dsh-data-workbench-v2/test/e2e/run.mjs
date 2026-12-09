#!/usr/bin/env node
/**
 * Acceptance runner.
 *
 * Boots an isolated DSH web host with this plugin linked into its `e2e`
 * profile, opens the real sidebar entry and runs the spec's end-to-end cases
 * (docs/spec.md §11.2, TC-01 … TC-45) inside the embedded application.
 *
 *   node test/e2e/run.mjs                 # all cases, one round
 *   node test/e2e/run.mjs --rounds 3      # the acceptance three-round run
 *   node test/e2e/run.mjs --only TC-01,TC-05
 *   node test/e2e/run.mjs --keep-open     # leave the host running for poking
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { bootHost, openPanel, makeUi, makeAssert, resolvePuppeteer, CHROME, sleep } from './lib/harness.mjs';
import { CASES } from './cases/index.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..', '..');
const reportDir = join(root, 'test', 'reports');
mkdirSync(reportDir, { recursive: true });

const argv = process.argv.slice(2);
const argOf = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 && argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[i + 1] : fallback;
};
const rounds = Number(argOf('rounds', '1'));
const only = (argOf('only', '') || '').split(',').map((s) => s.trim()).filter(Boolean);
const keepOpen = argv.includes('--keep-open');
const port = Number(argOf('port', '7789'));
const failuresToKeep = 400;

const selected = only.length ? CASES.filter((c) => only.includes(c.id)) : CASES;
if (!selected.length) {
  console.error(`no cases matched ${only.join(',')}`);
  process.exit(2);
}

const puppeteer = resolvePuppeteer();
const host = await bootHost({ port });
console.log(`host ready on ${host.url.replace(/token=.*/, 'token=***')} (log ${host.logPath})`);

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
  defaultViewport: { width: 1440, height: 900 },
});
const page = await browser.newPage();
const consoleErrors = [];
page.on('pageerror', (e) => consoleErrors.push(`pageerror: ${e.message}`));
page.on('console', (m) => {
  if (m.type() !== 'error') return;
  const t = m.text();
  if (/favicon|Failed to load resource: *net::ERR/.test(t)) return;
  consoleErrors.push(`console.error: ${t.slice(0, 400)}`);
});

const results = [];
let frame = await openPanel(page, host.url);
console.log(`panel ready: ${selected.length} cases × ${rounds} round(s)`);

async function reset() {
  await page.reload({ waitUntil: 'domcontentloaded' });
  await sleep(200);
  frame = await openPanel(page, await page.evaluate(() => location.href));
}

/** The acceptance three-round run varies window size and case order (data path). */
const VIEWPORTS = [
  { width: 1440, height: 900 },
  { width: 1280, height: 800 },
  { width: 1040, height: 900 },
];
function seededShuffle(list, seed) {
  const out = list.slice();
  let s = seed * 2654435761 % 4294967296;
  for (let i = out.length - 1; i > 0; i -= 1) {
    s = (s * 1103515245 + 12345) % 2147483648;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

for (let round = 1; round <= rounds; round += 1) {
  const viewport = VIEWPORTS[(round - 1) % VIEWPORTS.length];
  await page.setViewport(viewport);
  const order = round === 1 ? selected : seededShuffle(selected, round);
  console.log(`\n--- round ${round}/${rounds} · viewport ${viewport.width}×${viewport.height} · order ${round === 1 ? 'spec' : 'shuffled'} ---`);
  for (const testCase of order) {
    const started = Date.now();
    const entry = { round, viewport, id: testCase.id, title: testCase.title, status: 'passed', ms: 0, error: null, consoleErrors: [] };
    try {
      await reset();
      const ui = makeUi(frame);
      const t = makeAssert(testCase.id);
      await testCase.run({ ui, t, page, frame });
      entry.ms = Date.now() - started;
    } catch (error) {
      entry.status = 'failed';
      entry.ms = Date.now() - started;
      entry.error = error && error.stack ? error.stack.split('\n').slice(0, 6).join('\n') : String(error);
      try {
        const shot = join(reportDir, `fail-r${round}-${testCase.id}.png`);
        await page.screenshot({ path: shot });
        entry.screenshot = shot;
        const body = await frame.evaluate(() => document.body.innerText.slice(0, 1500)).catch(() => '');
        entry.bodyText = body;
      } catch { /* best effort */ }
    }
    entry.consoleErrors = consoleErrors.splice(0, failuresToKeep);
    results.push(entry);
    const icon = entry.status === 'passed' ? 'PASS' : 'FAIL';
    console.log(`${icon} r${round} ${entry.id} ${testCase.title} ${entry.ms}ms`);
    if (entry.status === 'failed') console.log((entry.error || '').split('\n').map((l) => `     ${l}`).join('\n'));
  }
}

const passed = results.filter((r) => r.status === 'passed').length;
const failed = results.length - passed;
const report = {
  generatedAt: new Date().toISOString(),
  host: { dshHome: host.logPath, port },
  rounds,
  total: results.length,
  passed,
  failed,
  results,
};
writeFileSync(join(reportDir, `round-${new Date().toISOString().replace(/[:.]/g, '-')}.json`), JSON.stringify(report, null, 2));
writeFileSync(join(reportDir, 'latest.json'), JSON.stringify(report, null, 2));

console.log(`\n${passed}/${results.length} passed, ${failed} failed (${rounds} round(s))`);
const failedByCase = new Map();
for (const r of results.filter((x) => x.status === 'failed')) {
  const cur = failedByCase.get(r.id) || { title: r.title, rounds: [] };
  cur.rounds.push(r.round);
  failedByCase.set(r.id, cur);
}
if (failedByCase.size) {
  console.log('\nfailed cases:');
  for (const [id, v] of failedByCase) console.log(`  ${id} ${v.title} (rounds ${v.rounds.join(',')})`);
  // show the first failure per case for quick triage
  for (const [id] of failedByCase) {
    const first = results.find((r) => r.id === id && r.status === 'failed');
    console.log(`\n--- ${id} ---\n${first.error}`);
  }
}

if (keepOpen) {
  console.log(`\nhost kept open: ${host.url}`);
  process.exit(failed ? 1 : 0);
}

await browser.close();
await host.stop();
process.exit(failed ? 1 : 0);