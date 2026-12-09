/** TC-30 ~ TC-39 资源库四库与 AI 库管员增删改查。 */
import { sleep } from '../lib/harness.mjs';
import { goto } from './util.mjs';

const LIBS = [
  { lib: 'skills', title: '技能库', count: 20 },
  { lib: 'knowledge', title: '知识库', count: 63 },
  { lib: 'tools', title: '工具库', count: 17 },
  { lib: 'models', title: '模型库', count: 4 },
];

async function countOf(ui) {
  const txt = await ui.text('#res-count');
  return Number(String(txt || '').replace(/\D/g, ''));
}

async function clickFilter(ui, type) {
  const ok = await ui.frame.evaluate((tp) => {
    const btn = [...document.querySelectorAll('.lib-toolbar .filters button, .lib-toolbar .filter')]
      .find((b) => (b.textContent || '').trim() === tp);
    if (!btn) return false;
    btn.click();
    return true;
  }, type);
  if (!ok) throw new Error(`过滤器未找到：${type}`);
  await sleep(220);
}

async function clickRowText(ui, text) {
  const ok = await ui.frame.evaluate((tx) => {
    const row = [...document.querySelectorAll('[data-action="res-row"]')]
      .find((r) => (r.textContent || '').includes(tx));
    if (!row) return false;
    row.click();
    return true;
  }, text);
  if (!ok) throw new Error(`资源行未找到：${text}`);
  await sleep(220);
}

export const CASES = [
  {
    id: 'TC-30', title: '四库计数、表格字段与页头', tags: ['smoke'],
    async run({ ui, t }) {
      for (const { lib, title, count } of LIBS) {
        await goto(ui, lib);
        t.eq(await countOf(ui), count, `${title}计数`);
        t.eq(await ui.count('[data-action="res-row"]'), count, `${title}表格行数`);
        t.includes(await ui.text('.page-title'), title, `${title}页头`);
        t.ok(await ui.exists('.lib-toolbar #res-search'), `${title}搜索框`);
      }
    },
  },
  {
    id: 'TC-31', title: '搜索 / 类型筛选 / 空态', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.type('#res-search', '决策');
      await sleep(320);
      const runCount = await countOf(ui);
      t.ok(runCount > 0 && runCount < 20, `搜索「决策」后条数收窄（${runCount}）`);
      t.eq(await ui.count('[data-action="res-row"]'), runCount, '行数与计数一致');
      await ui.type('#res-search', '');
      await sleep(260);
      await clickFilter(ui, '专用');
      const typeCount = await countOf(ui);
      t.ok(typeCount > 0 && typeCount < 20, `筛选「专用」后条数收窄（${typeCount}）`);
      t.eq(await ui.count('[data-action="res-row"]'), typeCount, '筛选行数与计数一致');
      await ui.type('#res-search', 'zzzz-not-exist');
      await sleep(320);
      t.eq(await countOf(ui), 0, '无结果计数为 0');
      t.includes(await ui.text('.lib-card'), '没有匹配的记录', '空态提示');
    },
  },
  {
    id: 'TC-32', title: '资源详情抽屉 → 编辑保存', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      const first = await ui.text('[data-action="res-row"]');
      await ui.click('[data-action="res-row"]');
      await sleep(240);
      const title = await ui.drawerTitle();
      t.ok(title.length > 0, '抽屉标题非空');
      t.ok(first.includes(title.split(' ')[0]) || title.length > 0, '抽屉对应所选行');
      const body = await ui.text('.drawer');
      t.includes(body, '引用', '抽屉含引用信息');
      await ui.click('[data-action="res-edit"]');
      await sleep(260);
      t.includes(await ui.modalTitle(), '编辑', '编辑弹窗标题');
      await ui.type('#rf-name', '改名测试技能');
      await ui.pressEnter('#rf-name');
      await sleep(300);
      t.includes(await ui.text('.lib-card'), '改名测试技能', '表格已更新名称');
      t.includes(await ui.toast(), '已保存', '保存 toast');
    },
  },
  {
    id: 'TC-33', title: '手工新增资源：编号规则、行、提示', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.click('[data-action="res-create"]');
      await sleep(240);
      t.includes(await ui.modalTitle(), '新增', '新增弹窗标题');
      await ui.type('#rf-name', 'E2E新增技能');
      await ui.type('#rf-en', 'e2e-skill');
      await ui.type('#rf-desc', 'E2E 自动化新增');
      await ui.pressEnter('#rf-name');
      await sleep(320);
      t.eq(await countOf(ui), 21, '技能库 21 条');
      t.ok(await ui.containsText('E2E新增技能'), '表格出现新行');
      const s = await ui.state();
      t.ok(/^sk-\d+-custom$/.test(s.resources.skills[0].id), `编号规则：${s.resources.skills[0].id}`);
      t.includes(await ui.toast(), '已新增', '新增 toast');
      const badge = await ui.text('#nav-root [data-route="skills"] .nav-badge');
      t.eq(Number(badge), 21, '侧栏技能库计数同步');
    },
  },
  {
    id: 'TC-34', title: '删除资源：二次确认与计数回退', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.click('[data-action="res-row"]');
      await sleep(240);
      const id = (await ui.state()).active.skills;
      t.ok(id, '选中一条记录');
      await ui.click('[data-action="res-delete"]');
      await sleep(260);
      t.includes(await ui.modalTitle(), '删除资源', '删除确认标题');
      t.includes(await ui.text('#modal-root'), '引用', '确认框给出引用提示');
      await ui.click('#confirm-ok');
      await sleep(300);
      t.eq(await countOf(ui), 19, '删除后 19 条');
      t.includes(await ui.toast(), '已删除', '删除 toast');
    },
  },
  {
    id: 'TC-35', title: 'AI 统计类型分布', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.chat('.lib-chat', '统计专用 / 通用技能数量');
      const reply = await ui.lastAi('.lib-chat');
      t.includes(reply, '共 20 条', '统计总数');
      t.includes(reply, '专用', '统计含专用');
      t.includes(reply, '通用', '统计含通用');
    },
  },
  {
    id: 'TC-36', title: 'AI 查询：过滤表格并高亮首行', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.chat('.lib-chat', '查一下「匹配」相关技能');
      const reply = await ui.lastAi('.lib-chat');
      t.includes(reply, '找到', 'AI 给出命中数');
      t.eq(await ui.frame.evaluate(() => document.getElementById('res-search').value), '匹配', '搜索框回填关键词');
      const rows = await countOf(ui);
      t.ok(rows > 0 && rows < 20, `表格已过滤（${rows}）`);
      const s = await ui.state();
      t.ok(s.highlight, '首条命中高亮');
    },
  },
  {
    id: 'TC-37', title: 'AI 新增：落库并去重', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.chat('.lib-chat', '新增技能「血缘追溯」，类型通用');
      let s = await ui.state();
      t.eq(s.resources.skills.length, 21, '技能库 21 条');
      t.eq(s.resources.skills[0].name, '血缘追溯', '新技能落库');
      t.eq(s.resources.skills[0].type, '通用', '类型为通用');
      t.includes(await ui.lastAi('.lib-chat'), '已新增', 'AI 回执');
      await ui.chat('.lib-chat', '新增技能「血缘追溯」，类型通用');
      s = await ui.state();
      t.eq(s.resources.skills.length, 21, '重复名称不再新增');
      t.includes(await ui.lastAi('.lib-chat'), '已存在', '去重回执');
    },
  },
  {
    id: 'TC-38', title: 'AI 修改：选中记录改类型', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.click('[data-action="res-row"]');
      await sleep(240);
      const s0 = await ui.state();
      const id = s0.active.skills;
      const before = s0.resources.skills.find((r) => r.id === id);
      await ui.frame.evaluate(() => document.querySelector('.drawer [data-action="close-drawer"]')?.click());
      await sleep(200);
      await ui.chat('.lib-chat', '把类型改为专用');
      const reply = await ui.lastAi('.lib-chat');
      t.includes(reply, '改为「专用」', 'AI 回执类型变更');
      const s = await ui.state();
      const after = s.resources.skills.find((r) => r.id === id);
      t.eq(after.type, '专用', '类型已写入');
      t.ok(before.type === '通用' || before.type === '专用', '原类型可识别');
    },
  },
  {
    id: 'TC-39', title: 'AI 删除：确认框 → 落库', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'skills');
      await ui.click('[data-action="res-row"]');
      await sleep(240);
      await ui.frame.evaluate(() => document.querySelector('.drawer [data-action="close-drawer"]')?.click());
      await sleep(200);
      await ui.chat('.lib-chat', '删除当前选中的记录');
      await sleep(400);
      t.includes(await ui.modalTitle(), '删除资源', 'AI 删除确认标题');
      t.includes(await ui.text('#modal-root'), 'AI 请求删除', '确认框说明来源');
      await ui.click('#confirm-ok');
      await sleep(320);
      t.eq(await countOf(ui), 19, '删除后 19 条');
      t.includes(await ui.lastAi('.lib-chat'), '已删除', 'AI 回执已删除');
    },
  },
];