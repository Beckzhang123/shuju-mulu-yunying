// Probe: compare a preset session vs a default session — does a turn produce assistant text?
import { bootHost, openPanel, resolvePuppeteer, CHROME } from './lib/harness.mjs';

const run = async () => {
  const host = await bootHost();
  const puppeteer = resolvePuppeteer();
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
    defaultViewport: { width: 1440, height: 900 },
  });
  const page = await browser.newPage();
  page.on('console', (m) => { if (m.type() === 'error') console.log('[page console.error]', m.text().slice(0, 300)); });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 300)));

  const frame = await openPanel(page, host.url);
  const ready = await frame.evaluate(() => !!(window.__wbAgent && window.__wbAgent.ready));
  console.log('bridge ready:', ready, '| e2e flag:', await frame.evaluate(() => !!window.__wbAgent.e2e));

  const report = [];
  for (const preset of ['wb-workbench', null]) {
    const out = await frame.evaluate((p) => window.__wbAgent.probe(p), preset);
    report.push(out);
    console.log('--- probe', preset || '(default)', '---');
    console.log(JSON.stringify(out, null, 2).slice(0, 3000));
  }

  const log = host.log();
  console.log('--- HOST LOG (filtered) ---');
  console.log(log.split('\n').filter((l) => /wb-debug|data-workbench|llm|error|preset/i.test(l)).slice(-50).join('\n'));
  await browser.close();
  await host.stop();
};

run().catch((error) => { console.error(error); process.exit(1); });