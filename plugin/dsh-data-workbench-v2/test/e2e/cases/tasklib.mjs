/** TC-26 ~ TC-29 流程库（任务库）；TC-43 AI 任务库。 */
import { sleep } from '../lib/harness.mjs';
import { goto } from './util.mjs';

async function expandAll(ui, max = 80) {
  for (let i = 0; i < max; i += 1) {
    const clicked = await ui.frame.evaluate(() => {
      const c = document.querySelector('.belle-tree .belle-chev:not(.open)');
      if (!c) return 0;
      c.click();
      return 1;
    });
    if (!clicked) return;
    await sleep(45);
  }
}

async function clickRow(ui, name) {
  const ok = await ui.frame.evaluate((nm) => {
    const rows = [...document.querySelectorAll('.belle-tree .belle-row')];
    const row = rows.find((r) => (r.querySelector('.belle-name')?.textContent || '').trim().startsWith(nm));
    if (!row) return null;
    row.click();
    return (row.querySelector('.belle-name')?.textContent || '').trim();
  }, name);
  if (!ok) throw new Error(`流程树未找到节点：${name}`);
  await sleep(180);
  return ok;
}

async function activeTab(ui, tab) {
  await ui.click(`[data-action="belle-tab"][data-tab="${tab}"]`);
  await sleep(180);
}

export const CASES = [
  {
    id: 'TC-26', title: '流程库：六项计数、默认选中与可见', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'tasks');
      t.eq(await ui.count('.belle-count-box'), 6, '六项计数');
      const nums = await ui.frame.evaluate(() =>
        [...document.querySelectorAll('.belle-count-box b')].map((b) => Number((b.textContent || '').replace(/\D/g, ''))));
      t.eq(nums, [10, 61, 255, 438, 4, 19], 'L1–L5 与任务节点计数');
      const s = await ui.state();
      t.eq(s.belleSelected, '10.5.1.4.1', '默认选中');
      t.ok(await ui.exists('.belle-row.sel'), '选中行有 active 态');
      const visible = await ui.frame.evaluate(() => {
        const box = document.querySelector('.belle-tree');
        const row = document.querySelector('.belle-row.sel');
        if (!box || !row) return null;
        const b = box.getBoundingClientRect();
        const r = row.getBoundingClientRect();
        return r.top >= b.top - 1 && r.bottom <= b.bottom + 1;
      });
      t.eq(visible, true, '选中行在视口内');
    },
  },
  {
    id: 'TC-27', title: '逐级下钻：L1→L5 名称与面包屑同步', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'tasks');
      await expandAll(ui);
      const chain = ['预算与OTB', '数据管理', '数据架构管理', '业务数据目录管理', '挂载任务确定'];
      let crumbs = 0;
      for (const name of chain) {
        await clickRow(ui, name);
        t.includes(await ui.text('.task-title'), name, `详情标题：${name}`);
        const path = await ui.text('.belle-path').catch(() => '');
        t.includes(path, name, `面包屑含：${name}`);
        const count = await ui.count('.belle-crumb');
        t.ok(count >= crumbs, `面包屑随层级增加：${name}`);
        crumbs = count;
      }
      const s = await ui.state();
      t.eq(s.belleSelected, '10.5.1.4.1', '最终选中挂载任务确定');
    },
  },
  {
    id: 'TC-28', title: '搜索 3 条 L5、SOP 4 份与空态', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'tasks');
      await ui.type('#belle-search', '挂载');
      await sleep(320);
      t.eq(await ui.count('.belle-result'), 3, '搜索「挂载」3 条');
      const levels = await ui.frame.evaluate(() =>
        [...document.querySelectorAll('.belle-result .belle-result-top')].map((x) => (x.textContent || '').trim().charAt(0)));
      t.eq(levels, ['L', 'L', 'L'], '结果均为 L5 流程节点');
      await ui.click('.belle-result');
      await sleep(200);
      t.ok((await ui.text('.task-title')).length > 0, '点击搜索结果可定位');
      await ui.type('#belle-search', '');
      await sleep(280);
      await expandAll(ui);
      await clickRow(ui, '业务数据目录管理');
      await activeTab(ui, 'sop');
      t.eq(await ui.count('.sop-card'), 4, 'SOP 4 份');
      await clickRow(ui, '预算与OTB');
      await activeTab(ui, 'sop');
      t.includes(await ui.bodyText(), '该节点暂无 SOP 文档', '空态文案');
    },
  },
  {
    id: 'TC-29', title: '任务节点抽屉：S9 第二道门 → 工作台 L4-MOUNT', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'tasks');
      await expandAll(ui);
      await clickRow(ui, '挂载方案生成');
      const task = await ui.frame.evaluate(() => {
        const b = [...document.querySelectorAll('.belle-task')].find((x) => (x.textContent || '').includes('决策'));
        if (!b) return null;
        b.click();
        return { code: b.dataset.task, text: (b.textContent || '').trim() };
      });
      t.ok(task, '存在 S9 任务节点按钮');
      await sleep(260);
      t.includes(await ui.drawerTitle(), 'S9', '抽屉标题含节点编号');
      const body = await ui.text('#modal-root');
      t.includes(body, '第二道门', '抽屉说明人工门');
      await ui.click('#modal-root [data-action="belle-open-wb"]');
      await sleep(300);
      const s = await ui.state();
      t.eq(s.route, 'workbench', '跳到工作台');
      t.eq(s.templateId, 'L4-MOUNT', '载入 L4-MOUNT');
    },
  },
  {
    id: 'TC-43', title: 'AI 任务库：3 张卡、自然语言生成、进工作台', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'tasks');
      t.eq(await ui.count('.ai-task-item'), 3, '初始 3 张任务卡');
      await ui.type('#ai-task-input', '门店补货任务');
      await ui.click('[data-action="ai-task-generate"]');
      await sleep(320);
      t.eq(await ui.count('.ai-task-item'), 4, '生成后 4 张');
      t.includes(await ui.text('.ai-task-item'), '门店补货任务', '任务卡名称');
      t.includes(await ui.text('.ai-task-item'), 'AI 生成', 'AI 生成标记');
      await ui.click('.ai-task-item');
      await sleep(280);
      const s = await ui.state();
      t.eq(s.route, 'workbench', '点击任务卡进工作台');
    },
  },
];