// Matrix E2E: every one of the 8 page AI assistants must drive a real DSH agent
// turn that calls a wb_* tool and changes the shared domain store.
import { bootHost, openPanel, resolvePuppeteer, CHROME, sleep } from './lib/harness.mjs';

const STR = (v) => JSON.stringify(v);
let TS = '0';

const CASES = [
  {
    page: 'workbench', chat: 'workbench', selector: '.chat-card.wb-ai',
    prompt: null, // built at run time with a unique suffix
    check: (d) => STR(d.workflow || '').includes('E2E-节点-' + TS),
    what: 'workflow 里出现改后的节点名',
  },
  {
    page: 'tasks', chat: 'tasks', selector: '.chat-card.task-ai',
    prompt: '请调用 wb_update_node 工具，把节点 S17 的人工门改成单签（gateType=single），改完告诉我结果。',
    check: (d, p) => {
      const gate = (dom) => {
        for (const g of (dom.workflow || [])) {
          for (const n of (g.nodes || [])) {
            if (String(n.id).toUpperCase() === 'S17' || String(n.name).includes('S17')) {
              if (n.gate && typeof n.gate === 'object') return String(n.gate.label || n.gate.type || '');
              return String(n.gate || n.gateType || '');
            }
          }
        }
        return '';
      };
      return gate(d) === '单签' && gate(p) !== '单签';
    },
    what: 'S17 的人工门变成单签',
  },
  {
    page: 'automations', chat: 'automations', selector: '.chat-card.auto-ai',
    prompt: null, // built at run time: start a paused instance
    check: (d, p) => {
      const before = new Set((p.automations || []).filter((a) => a.status === '运行中').map((a) => a.id));
      return (d.automations || []).some((a) => a.status === '运行中' && !before.has(a.id));
    },
    what: '至少一条自动化任务变成运行中',
  },
  {
    page: 'assistants', chat: 'assistants', selector: '.chat-card.as-ai',
    prompt: null, // built at run time: attach a skill to AS-META
    check: (d, p) => {
      const skills = (dom) => {
        const a = (dom.assistants || []).find((x) => x.id === 'AS-META');
        return STR((a && (a.skills || a.resources)) || '');
      };
      return skills(d) !== skills(p) && skills(d).includes('sk-');
    },
    what: 'AS-META 挂上了技能',
  },
  {
    page: 'skills', chat: 'skills', selector: '.chat-card.lib-chat',
    prompt: '请调用 wb_resource_op 工具创建技能库条目：lib=skills, op=create, fields={name:"E2E-技能", type:"脚本", desc:"矩阵测试创建"}。创建完告诉我编号。',
    check: (d) => ((d.resources || {}).skills || []).some((x) => String(x.name).includes('E2E-技能-' + TS)),
    what: '技能库出现 E2E-技能',
  },
  {
    page: 'knowledge', chat: 'knowledge', selector: '.chat-card.lib-chat',
    prompt: '请调用 wb_resource_op 工具创建知识库条目：lib=knowledge, op=create, fields={name:"E2E-知识", desc:"矩阵测试创建"}。创建完告诉我编号。',
    check: (d) => ((d.resources || {}).knowledge || []).some((x) => String(x.name).includes('E2E-知识-' + TS)),
    what: '知识库出现 E2E-知识',
  },
  {
    page: 'tools', chat: 'tools', selector: '.chat-card.lib-chat',
    prompt: '请调用 wb_resource_op 工具创建工具库条目：lib=tools, op=create, fields={name:"E2E-工具", desc:"矩阵测试创建"}。这是普通工具，不是高危工具，请直接创建并告诉我编号。',
    check: (d) => ((d.resources || {}).tools || []).some((x) => String(x.name).includes('E2E-工具-' + TS)),
    what: '工具库出现 E2E-工具',
  },
  {
    page: 'models', chat: 'models', selector: '.chat-card.lib-chat',
    prompt: '请调用 wb_resource_op 工具创建模型库槽位：lib=models, op=create, fields={name:"E2E-模型", desc:"矩阵测试创建"}。创建完告诉我编号。',
    check: (d) => ((d.resources || {}).models || []).some((x) => String(x.name).includes('E2E-模型-' + TS)),
    what: '模型库出现 E2E-模型',
  },
];

const run = async () => {
  TS = String(Date.now()).slice(-6);
  const host = await bootHost();
  const puppeteer = resolvePuppeteer();
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'],
    defaultViewport: { width: 1600, height: 1000 },
  });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 200)));

  const frame = await openPanel(page, host.url);
  await frame.waitForFunction(() => !!(window.__wbAgent && (window.__wbAgent.ready || window.__wbAgent.e2e)), { timeout: 60000 });
  const ready = await frame.evaluate(() => ({ ready: window.__wbAgent.ready }));
  if (!ready.ready) throw new Error('agent bridge not ready');

  const getDomain = async () => {
    const res = await frame.evaluate(async () => window.__wbAgent.http('GET', '/state'));
    return (res && res.json && (res.json.domain || res.json.state)) || {};
  };
  // pristine snapshot: captured from a clean boot, used to reseed between cases
  const pristine = await (async () => {
    for (let i = 0; i < 30; i += 1) {
      try {
        const res = await frame.evaluate(async () => window.__wbAgent.http('GET', '/state'));
        const d = res && res.json && res.json.domain;
        if (d && Array.isArray(d.workflow) && d.workflow.length) return d;
      } catch { /* retry */ }
      await sleep(1000);
    }
    return null;
  })();
  if (!pristine) throw new Error('domain store not initialised by the app');
  const resetStore = async () => {
    await frame.evaluate(async (seed) => window.__wbAgent.http('POST', '/reset', { domain: seed }), pristine);
    await sleep(900);
  };

  const results = [];
  for (const c of CASES.filter((c) => !process.env.ONLY || process.env.ONLY.split(',').includes(c.page))) {
    const label = c.page + ' · ' + c.chat;
    try {
      await resetStore();
      // navigate
      const clicked = await frame.evaluate((route) => {
        const el = document.querySelector(`button[data-action="nav-route"][data-route="${route}"]`);
        if (!el) return false;
        el.click();
        return true;
      }, c.page);
      if (!clicked) throw new Error('nav entry missing');
      await sleep(500);

      let prompt = c.prompt;
      if (c.page === 'workbench') {
        prompt = `请调用 wb_update_node 工具，把当前流程里的第一个节点名称改成「E2E-节点-${TS}」，改完告诉我结果。`;
      } else if (c.page === 'skills') {
        prompt = `请调用 wb_resource_op 工具创建技能库条目：lib=skills, op=create, fields={name:"E2E-技能-${TS}", type:"脚本", desc:"矩阵测试创建"}。创建完告诉我编号。`;
      } else if (c.page === 'knowledge') {
        prompt = `请调用 wb_resource_op 工具创建知识库条目：lib=knowledge, op=create, fields={name:"E2E-知识-${TS}", desc:"矩阵测试创建"}。创建完告诉我编号。`;
      } else if (c.page === 'tools') {
        prompt = `请调用 wb_resource_op 工具创建工具库条目：lib=tools, op=create, fields={name:"E2E-工具-${TS}", desc:"矩阵测试创建"}。这是普通工具，不是高危工具，请直接创建并告诉我编号。`;
      } else if (c.page === 'models') {
        prompt = `请调用 wb_resource_op 工具创建模型库槽位：lib=models, op=create, fields={name:"E2E-模型-${TS}", desc:"矩阵测试创建"}。创建完告诉我编号。`;
      } else if (c.page === 'automations') {
        const d = await getDomain();
        const target = (d.automations || []).find((a) => a.status === '已暂停') || (d.automations || [])[0];
        prompt = `请调用 wb_automation_action 工具，action=start，taskId=${target.id}，启动自动化任务「${target.name}」，改完告诉我结果。`;
      } else if (c.page === 'assistants') {
        const d = await getDomain();
        const meta = (d.assistants || []).find((x) => x.id === 'AS-META') || {};
        const attached = STR(meta.skills || meta.resources || '');
        const skill = ((d.resources || {}).skills || []).find((x) => x.id && !attached.includes(x.id))
          || ((d.resources || {}).skills || [])[0];
        prompt = `请调用 wb_assistant_resources 工具，把技能「${skill.name}」（${skill.id}）挂到助理 AS-META 上，attach=true。`;
      }

      const input = `${c.selector} form[data-chat="${c.chat}"] .chat-input`;
      try {
        await frame.waitForSelector(input, { visible: true, timeout: 15000 });
      } catch (error) {
        const diag = await frame.evaluate(() => ({
          route: state.route,
          hasLibChat: !!document.querySelector('.chat-card.lib-chat'),
          forms: [...document.querySelectorAll('form[data-chat]')].map((f) => f.dataset.chat),
        })).catch(() => ({}));
        throw new Error('chat selector missing: ' + JSON.stringify(diag));
      }
      const sendPrompt = async (promptText) => {
        for (let attempt = 0; attempt < 3; attempt += 1) {
          await frame.click(input, { clickCount: 3 }).catch(() => {});
          await frame.type(input, promptText);
          await frame.evaluate((sel) => { document.querySelector(sel).closest('form').requestSubmit(); }, input);
          for (let i = 0; i < 10; i += 1) {
            await sleep(400);
            const seen = await frame.evaluate((chat) => {
              const list = (state.chats || {})[chat] || [];
              const users = list.filter((m) => m.role === 'user');
              return users.length ? String(users[users.length - 1].text || '') : '';
            }, c.chat).catch(() => '');
            if (seen.includes(promptText.slice(0, 12))) return;
          }
        }
      };
      await sendPrompt(prompt);

      const started = Date.now();
      const deadline = started + 180000;
      let domainOk = false;
      let reply = '';
      let errored = '';
      let lastText = '';
      while (Date.now() < deadline) {
        await sleep(1500);
        const d = await getDomain();
        domainOk = c.check(d, pristine);
        const info = await frame.evaluate((chat) => {
          const list = (state.chats || {})[chat] || [];
          const last = [...list].reverse().find((m) => m.role === 'ai' && !m.typing);
          return {
            typing: list.some((m) => m.typing),
            text: last ? String(last.text) : '',
          };
        }, c.chat).catch(() => ({ typing: false, text: '' }));
        reply = info.text || reply;
        if (reply.startsWith('⚠️')) errored = reply.slice(0, 200);
        if (domainOk && reply && !info.typing && info.text === lastText) break;
        lastText = info.text;
      }
      const pass = domainOk && !!reply && !errored;
      results.push({ page: c.page, pass, domainOk, ms: Date.now() - started, what: c.what, reply: reply.slice(0, 160), errored });
      console.log(`${pass ? 'PASS' : 'FAIL'} ${label} (${Date.now() - started}ms) domain=${domainOk} reply=${reply.slice(0, 80).replace(/\n/g, ' ')}${errored ? ' ERROR=' + errored : ''}`);
    } catch (error) {
      results.push({ page: c.page, pass: false, error: String(error).slice(0, 300) });
      console.log(`FAIL ${label} threw ${String(error).slice(0, 240)}`);
    }
  }

  const passed = results.filter((r) => r.pass).length;
  try {
    const { mkdirSync, writeFileSync } = await import('node:fs');
    mkdirSync('test/reports', { recursive: true });
    writeFileSync('test/reports/matrix.json', JSON.stringify({ at: new Date().toISOString(), passed, total: results.length, results }, null, 2));
  } catch { /* report is best effort */ }
  console.log(`\nMATRIX ${passed}/${results.length} PASS`);
  console.log(JSON.stringify(results, null, 2));

  if (passed < results.length) {
    const log = host.log();
    console.log('--- HOST LOG (tail) ---');
    console.log(log.split('\n').slice(-40).join('\n'));
  }
  await browser.close();
  await host.stop();
  process.exit(passed === results.length ? 0 : 1);
};

run();
