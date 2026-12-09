/** TC-01/02/03 全局壳、导航与面包屑；TC-40 响应式；TC-41 刷新初始态；TC-42 控制台零错误。 */
import { openPanel, makeUi, sleep } from '../lib/harness.mjs';
import { goto, attach, applyProposal, matchResources, publish } from './util.mjs';

export const CASES = [
  {
    id: 'TC-01', title: '首页、品牌与默认工作台', tags: ['smoke'],
    async run({ ui, t }) {
      const nav = await ui.text('#nav-root');
      t.includes(nav, '数据治理工作空间', '侧边栏根节点');
      t.eq(await ui.text('.sidebar .brand-name'), '数据工作台', '侧边栏品牌');
      const s = await ui.state();
      t.eq(s.route, 'workbench', '默认路由');
      t.eq(await ui.text('.page-title'), '工作台', '页面标题');
      t.ok(await ui.exists('.wb-grid'), '工作台三栏容器存在');
      t.ok(await ui.exists('.wb-grid .wb-col'), '工作台列存在');
    },
  },
  {
    id: 'TC-02', title: '根节点/资源库展开与收起、当前页高亮', tags: ['smoke'],
    async run({ ui, t }) {
      let s = await ui.state();
      t.eq(s.nav.root, true, '根节点默认展开');
      t.eq(s.nav.res, true, '资源库默认展开');
      await ui.click('[data-nav="root"]');
      await sleep(150);
      s = await ui.state();
      t.eq(s.nav.root, false, '点击后根节点收起');
      await ui.click('[data-nav="root"]');
      await sleep(150);
      s = await ui.state();
      t.eq(s.nav.root, true, '再次点击后展开');
      for (const r of ['automations', 'workbench', 'assistants']) {
        t.ok(await ui.exists(`#nav-root .nav-children:not(.hide) [data-route="${r}"]`), `含 ${r}`);
      }
      const shown = await ui.count('#nav-root .nav-children:not(.hide) [data-route]');
      t.ok(shown >= 8, `展开后可见 ${shown} 个子项`);
      for (const r of ['tasks', 'skills', 'knowledge', 'tools', 'models']) {
        t.ok(await ui.exists(`#nav-root [data-route="${r}"]`), `子库 ${r}`);
      }
      t.ok(await ui.exists('#nav-root button.nav-item.active[data-route="workbench"]'), '当前页高亮');
    },
  },
  {
    id: 'TC-03', title: '面包屑路径', tags: ['smoke'],
    async run({ ui, t }) {
      const crumb = await ui.text('#crumb');
      t.includes(crumb, '工作空间', '面包屑一级');
      t.includes(crumb, '数据治理工作空间', '面包屑二级');
      t.includes(crumb, '工作台', '面包屑三级');
      await goto(ui, 'skills');
      const res = await ui.text('#crumb');
      t.includes(res, '资源库', '资源页面包屑含资源库');
      t.includes(res, '技能库', '资源页面包屑含技能库');
    },
  },
  {
    id: 'TC-40', title: '响应式 1280 / 1040', tags: ['smoke'],
    async run({ ui, t, page, frame }) {
      for (const width of [1280, 1040]) {
        await page.setViewport({ width, height: 900 });
        await sleep(400);
        await goto(ui, 'workbench', 150);
        const m = await frame.evaluate(() => {
          const de = document.documentElement;
          const cols = getComputedStyle(document.querySelector('.wb-grid')).gridTemplateColumns.split(' ').length;
          const cards = [...document.querySelectorAll('.wb-grid .wb-col')].map((el) => Math.round(el.getBoundingClientRect().width));
          return { inner: window.innerWidth, scrollW: de.scrollWidth, clientW: de.clientWidth, cols, cards };
        });
        t.ok(m.scrollW <= m.clientW + 1, `${width}px 无横向滚动 (${m.scrollW}/${m.clientW})`);
        if (m.inner > 1040) t.eq(m.cols, 3, `${width}px 视口内面板 ${m.inner}px 三栏`);
        else t.eq(m.cols, 2, `${width}px 视口内面板 ${m.inner}px 两栏`);
        // 资源库：表格与 AI 面板不重叠
        await goto(ui, 'skills', 200);
        const box = await frame.evaluate(() => {
          const a = document.querySelector('.lib-table-card, .lib-card, .card.lib-table-card');
          const b = document.querySelector('.lib-chat, .chat-card.lib-chat');
          const r1 = a && a.getBoundingClientRect(); const r2 = b && b.getBoundingClientRect();
          return r1 && r2 ? { overlap: r1.right > r2.left + 1 && r1.left < r2.right - 1 && r1.bottom > r2.top + 1 } : { overlap: false };
        });
        t.ok(!box.overlap, `${width}px 资源表格与 AI 面板不重叠`);
      }
      await page.setViewport({ width: 1440, height: 900 });
    },
  },
  {
    id: 'TC-41', title: '刷新后数据恢复初始', tags: ['smoke'],
    async run({ ui, t, page }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      const s = await ui.state();
      t.gt(s.workflow.flatMap((g) => g.nodes).length, 19, '刷新前节点数已增加');
      await page.reload({ waitUntil: 'domcontentloaded' });
      await sleep(300);
      const url = await page.evaluate(() => location.href);
      const frame = await openPanel(page, url);
      const ui2 = makeUi(frame);
      const s2 = await ui2.state();
      t.eq(s2.batch, null, '刷新后批次清空');
      t.eq(s2.workflow.flatMap((g) => g.nodes).length, 19, '刷新后节点数恢复 19');
      t.eq(s2.automations.length, 3, '刷新后自动化实例恢复 3');
      t.eq(s2.templateId, 'L4-MOUNT', '刷新后模版恢复默认');
    },
  },
  {
    id: 'TC-42', title: '全流程操作后控制台 0 error', tags: ['smoke'],
    async run({ ui, t, frame }) {
      await frame.evaluate(() => {
        window.__errs = [];
        window.addEventListener('error', (e) => window.__errs.push(String(e.message)));
      });
      await attach(ui, { indexes: [0, 1, 2] });
      await applyProposal(ui);
      await matchResources(ui);
      await publish(ui, { name: '控制台巡检批次' });
      for (const r of ['automations', 'assistants', 'tasks', 'skills', 'knowledge', 'tools', 'models', 'workbench']) {
        await goto(ui, r, 150);
      }
      await goto(ui, 'assistants', 200);
      await ui.chat('.chat-card.as-ai', '统计助理状态');
      const errs = await frame.evaluate(() => window.__errs || []);
      t.eq(errs.length, 0, `页面错误 ${JSON.stringify(errs).slice(0, 300)}`);
    },
  },
];
