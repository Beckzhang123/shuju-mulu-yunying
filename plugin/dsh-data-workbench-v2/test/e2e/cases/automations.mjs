/** TC-13 ~ TC-15 自动化任务；TC-44 自动化 AI 管理员。 */
import { sleep } from '../lib/harness.mjs';
import { goto, attach, applyProposal, matchResources, publish } from './util.mjs';

async function publishBaseline(ui) {
  await attach(ui, { indexes: [0, 1] });
  await applyProposal(ui);
  await matchResources(ui);
  await publish(ui);
}

const statCards = (ui) => ui.frame.evaluate(() => [...document.querySelectorAll('.stat-card')].map((c) => ({
  label: c.querySelector('.stat-top').textContent.replace(/\s+/g, ' ').trim(),
  value: c.querySelector('.stat-value').textContent.replace(/\s+/g, ' ').trim(),
})));

export const CASES = [
  {
    id: 'TC-13', title: '发布后统计 4 / 3 / 97.9% / 1', tags: ['smoke'],
    async run({ ui, t }) {
      await publishBaseline(ui);
      await goto(ui, 'automations');
      const cards = await statCards(ui);
      t.eq(cards.length, 4, '4 张统计卡');
      t.eq(cards[0], { label: '自动化实例', value: '4' }, '实例 4');
      t.eq(cards[1], { label: '运行中', value: '3' }, '运行中 3');
      t.eq(cards[2], { label: '平均成功率', value: '97.9%' }, '平均成功率 97.9%');
      t.eq(cards[3], { label: '需要关注', value: '1' }, '需要关注 1');
      t.eq(await ui.count('tr[data-action="auto-open"]'), 4, '表格 4 行');
    },
  },
  {
    id: 'TC-14', title: '启动/暂停按钮状态与联动', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'automations');
      const init = await ui.state();
      t.ok(await ui.frame.evaluate(() => document.querySelector('[data-action="auto-start"][data-id="A-001"]').disabled), '运行中实例启动置灰');
      t.ok(await ui.frame.evaluate(() => document.querySelector('[data-action="auto-pause"][data-id="A-003"]').disabled), '已暂停实例暂停置灰');
      t.ok(await ui.exists('[data-action="auto-open"][data-id="A-001"]'), '每个实例有详情');
      await ui.click('[data-action="auto-pause"][data-id="A-001"]');
      await sleep(250);
      const s = await ui.state();
      const a1 = s.automations.find((a) => a.id === 'A-001');
      t.eq(a1.status, '已暂停', 'A-001 已暂停');
      t.eq(a1.next, '—', '下次运行置空');
      const cards = await statCards(ui);
      t.eq(cards[1].value, String(init.automations.filter((a) => a.status === '运行中').length - 1), '运行中计数 -1');
      await ui.click('[data-action="auto-start"][data-id="A-001"]');
      await sleep(250);
      const s2 = await ui.state();
      t.eq(s2.automations.find((a) => a.id === 'A-001').status, '运行中', '再次启动恢复');
    },
  },
  {
    id: 'TC-15', title: '实例详情 → 立即运行', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'automations');
      await ui.click('tr[data-action="auto-open"][data-id="A-001"]');
      await sleep(250);
      const title = await ui.drawerTitle();
      t.includes(title, '业务数据目录挂载', '详情抽屉标题');
      await ui.click('[data-action="auto-run"]');
      await sleep(3400);
      const s = await ui.state();
      const a1 = s.automations.find((a) => a.id === 'A-001');
      t.ok(a1.runs && a1.runs.length >= 1, '台账新增记录');
      t.eq(a1.runs[0].status, '成功', '最新记录成功');
      t.eq(a1.lastRun, '刚刚', '上次运行显示刚刚');
      t.eq(await ui.toast(), '运行完成：全部节点通过', 'Toast');
    },
  },
  {
    id: 'TC-44', title: '自动化 AI 管理员：统计/启停', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'automations');
      const root = '.chat-card.auto-ai';
      await ui.chat(root, '统计运行状态', { wait: 1200 });
      let reply = await ui.lastAi(root);
      t.includes(reply, '实例', '统计回复');
      await ui.chat(root, '暂停 A-001', { wait: 1200 });
      let s = await ui.state();
      t.eq(s.automations.find((a) => a.id === 'A-001').status, '已暂停', 'AI 暂停生效');
      await ui.chat(root, '启动 A-001', { wait: 1200 });
      s = await ui.state();
      t.eq(s.automations.find((a) => a.id === 'A-001').status, '运行中', 'AI 启动生效');
      t.eq(await ui.count('tr[data-action="auto-open"] .auto-actions [data-action="auto-start"]'), 3, '每行都有启动按钮');
      t.eq(await ui.count('tr[data-action="auto-open"] .auto-actions [data-action="auto-pause"]'), 3, '每行都有暂停按钮');
      reply = await ui.lastAi(root);
      t.ok(!!reply, 'AI 有回复');
    },
  },
];
