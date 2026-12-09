// Live integration: a page AI assistant must drive a real DSH agent turn and change the domain store.
import { bootHost, openPanel, resolvePuppeteer, CHROME, sleep } from './lib/harness.mjs';

const run = async () => {
  const host = await bootHost();
  const puppeteer = resolvePuppeteer();
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
    defaultViewport: { width: 1600, height: 1000 },
  });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 240)));
  page.on('console', (m) => { if (m.type() === 'error') console.log('[console.error]', m.text().slice(0, 240)); });

  const frame = await openPanel(page, host.url);
  await frame.waitForFunction(() => !!(window.__wbAgent && (window.__wbAgent.ready || window.__wbAgent.e2e)), { timeout: 60000 });
  const ready = await frame.evaluate(() => ({ ready: window.__wbAgent.ready, e2e: window.__wbAgent.e2e }));
  console.log('bridge state', JSON.stringify(ready));
  if (!ready.ready) throw new Error('agent bridge not ready — the assistants would fall back to the demo script');

  // start from a clean shared store so the assertion proves this turn changed it
  const reset = await frame.evaluate(async () => window.__wbAgent.http('POST', '/reset', {}));
  console.log('reset', JSON.stringify(reset && { status: reset.status, rev: reset.json && reset.json.rev }));
  await sleep(600);

  // navigate to the automations page like a user would
  const clicked = await frame.evaluate(() => {
    const el = document.querySelector('button[data-action="nav-route"][data-route="automations"]');
    if (!el) return false;
    el.click();
    return true;
  });
  if (!clicked) throw new Error('automations nav entry missing');
  await sleep(400);

  const before = await frame.evaluate(() => state.automations.map((a) => ({ id: a.id, name: a.name, status: a.status })));
  console.log('automations before', JSON.stringify(before));
  const target = before.find((a) => a.status === '已暂停') || before[0];

  const prompt = `启动自动化任务「${target.name}」（${target.id}）`;
  const input = '.chat-card.auto-ai form[data-chat="automations"] .chat-input';
  await frame.waitForSelector(input, { visible: true });
  await frame.type(input, prompt);
  await frame.evaluate((sel) => { document.querySelector(sel).closest('form').requestSubmit(); }, input);

  const deadline = Date.now() + 240000;
  let settled = null;
  let stable = 0;
  let lastSeen = '';
  let storeStatus = '';
  while (Date.now() < deadline) {
    await sleep(1000);
    settled = await frame.evaluate(() => {
      const chat = state.chats.automations || [];
      const typing = chat.some((m) => m.typing);
      const last = [...chat].reverse().find((m) => m.role === 'ai' && !m.typing);
      return { typing, lastText: last ? String(last.text).slice(0, 1200) : '', statuses: state.automations.map((x) => `${x.id}:${x.status}`) };
    }).catch((error) => ({ evaluateError: String(error) }));
    const store = await frame.evaluate(async () => {
      const res = await window.__wbAgent.http('GET', '/state');
      const domain = res && res.json && (res.json.domain || res.json.state);
      return ((domain || {}).automations || []).map((a) => `${a.id}:${a.status}`).join('|');
    }).catch(() => '');
    storeStatus = store || storeStatus;
    const text = (settled && settled.lastText) || '';
    stable = text && text === lastSeen && settled && !settled.typing ? stable + 1 : 0;
    lastSeen = text;
    if (stable >= 2 && storeStatus.includes('运行中')) break;
  }
  settled = { ...(settled || {}), storeStatus };
  console.log('chat settled', JSON.stringify(settled && { typing: settled.typing, lastText: settled.lastText.slice(0, 600), statuses: settled.statuses }, null, 2));

  const after = await frame.evaluate(() => state.automations.map((a) => ({ id: a.id, status: a.status })));
  const changed = after.find((a) => a.id === target.id);
  await sleep(2500);
  const storeRaw = await frame.evaluate(async () => {
    const res = await window.__wbAgent.http('GET', '/state');
    return res;
  }).catch((e) => ({ error: String(e) }));
  const storeDomain = storeRaw && storeRaw.json && (storeRaw.json.domain || storeRaw.json.state || storeRaw.json);
  console.log('after', JSON.stringify(after), '| target', JSON.stringify(changed));
  console.log('store keys', JSON.stringify(Object.keys(storeDomain || {})).slice(0, 300));
  console.log('store automations', JSON.stringify((((storeDomain || {}).automations) || []).map((a) => `${a.id}:${a.status}`)));

  const pass = !!settled && !!settled.lastText && changed && changed.status === '运行中';
  console.log(pass ? 'LIVE PASS' : 'LIVE FAIL');

  const log = host.log();
  console.log('--- HOST LOG (filtered) ---');
  console.log(log.split('\n').filter((l) => /wb-debug|data-workbench|llm|error|preset/i.test(l)).slice(-30).join('\n'));
  await browser.close();
  await host.stop();
  process.exit(pass ? 0 : 1);
};

run().catch((error) => { console.error(error); process.exit(1); });