/** TC-22 ~ TC-25 助理库；TC-45 助理 AI 管理员。 */
import { sleep } from '../lib/harness.mjs';
import { goto } from './util.mjs';

export const CASES = [
  {
    id: 'TC-22', title: '助理库：4 位助理与四维档案', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'assistants');
      t.eq(await ui.count('.as-item'), 4, '4 位助理');
      const pill = await ui.text('.page-actions .count-pill');
      t.includes(pill, '已发布', '页面计数标签');
      t.includes(pill, '4', '已发布 4 位');
      const dims = await ui.frame.evaluate(() => [...document.querySelectorAll('.as-detail .dim')].map((d) => ({
        head: d.querySelector('.dim-head').textContent.replace(/\s+/g, ' ').trim(),
        items: d.querySelectorAll('li').length,
      })));
      t.eq(dims.map((d) => d.head), ['身份与定位', '核心职责', '分工边界', '工作纪律'], '四维顺序');
      for (const d of dims) t.ok(d.items >= 1, `${d.head} 有内容`);
      for (let i = 0; i < 4; i += 1) {
        await ui.click('.as-item', { index: i });
        await sleep(120);
        const name = await ui.text('.as-detail .profile-name');
        t.ok(!!name, `第 ${i + 1} 位助理可切换`);
        t.eq(await ui.count('.as-detail .dim li'), dims.reduce((a, d) => a + d.items, 0), `${name} 四维条目数一致`);
      }
    },
  },
  {
    id: 'TC-23', title: '挂接资源：技能 20 / 知识 63，已挂接默认勾选', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'assistants');
      const before = await ui.state();
      const as = before.assistants.find((a) => a.id === before.activeAssistant);
      await ui.click('[data-action="as-attach"]');
      await sleep(250);
      t.includes(await ui.modalTitle(), '挂接资源', '挂接弹窗标题');
      t.eq(await ui.count('input[name="as-skill"]'), 20, '技能 20 条');
      t.eq(await ui.count('input[name="as-knowledge"]'), 63, '知识 63 条');
      t.eq(await ui.count('input[name="as-skill"]:checked'), as.skills.length, '技能已挂接默认勾选');
      t.eq(await ui.count('input[name="as-knowledge"]:checked'), as.knowledge.length, '知识已挂接默认勾选');
      const added = await ui.frame.evaluate(() => {
        const el = document.querySelector('input[name="as-skill"]:not(:checked)');
        if (!el) return null;
        el.click();
        return el.value;
      });
      t.ok(!!added, '可勾选新技能');
      await ui.click('[data-action="as-save-attach"]');
      await sleep(250);
      const after = await ui.state();
      const as2 = after.assistants.find((a) => a.id === before.activeAssistant);
      t.eq(as2.skills.length, as.skills.length + 1, '保存后技能 +1');
      t.ok(as2.skills.includes(added), '新技能已写入');
      t.eq(await ui.toast(), '资源挂接已更新', 'Toast');
      const chips = await ui.count('.attach-section .res-chip');
      t.eq(chips, as2.skills.length + as2.knowledge.length, 'Chip 数量与挂接一致');
    },
  },
  {
    id: 'TC-24', title: '解除挂接', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'assistants');
      const before = await ui.state();
      const as = before.assistants.find((a) => a.id === before.activeAssistant);
      t.gt(as.skills.length, 0, '默认有已挂接技能');
      await ui.click('.attach-section .res-chip button[data-action="as-detach"]');
      await sleep(200);
      const after = await ui.state();
      const as2 = after.assistants.find((a) => a.id === before.activeAssistant);
      t.eq(as2.skills.length, as.skills.length - 1, '技能 -1');
      t.eq(await ui.toast(), '已解除挂接', 'Toast');
      t.eq(await ui.count('.attach-section .res-chip'), as2.skills.length + as2.knowledge.length, 'Chip 同步');
    },
  },
  {
    id: 'TC-25', title: '新建助理档案（草稿）', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'assistants');
      await ui.click('[data-action="assistant-new"]');
      await sleep(200);
      const modal = await ui.modalTitle();
      t.includes(modal, '新建助理', '新建弹窗');
      const fill = {
        'an-name': '测试助理 A', 'an-en': 'AS-TEST-A', 'an-intro': '用于验收测试的助理档案。',
        'an-identity': '负责测试场景的身份定位。', 'an-duty': '完成测试职责。',
        'an-boundary': '不处理生产数据。', 'an-discipline': '遵守测试纪律。',
      };
      for (const [id, val] of Object.entries(fill)) {
        if (await ui.exists(`#${id}`)) await ui.type(`#${id}`, val);
      }
      await ui.frame.evaluate(() => {
        const form = document.querySelector('#modal-root form');
        form.requestSubmit();
      });
      await sleep(300);
      const s = await ui.state();
      t.eq(s.assistants.length, 5, '列表新增 5 位');
      const created = s.assistants.find((a) => a.name === '测试助理 A');
      t.ok(!!created, '新助理存在');
      t.eq(created.status, '草稿', '状态为草稿');
      t.eq(s.activeAssistant, created.id, '保存后自动选中');
      const pill = await ui.text('.page-actions .count-pill');
      t.includes(pill, '已发布 4 位助理', '右上已发布 4 位');
      t.includes(pill, '1 份草稿', '右上 1 份草稿');
      t.includes(await ui.text('.as-list .card-head'), '1 份草稿', '列表头 1 份草稿');
    },
  },
  {
    id: 'TC-45', title: '助理 AI 管理员：统计/切换/挂接', tags: ['smoke'],
    async run({ ui, t }) {
      await goto(ui, 'assistants');
      const root = '.chat-card.as-ai';
      await ui.chat(root, '统计助理状态', { wait: 1200 });
      let reply = await ui.lastAi(root);
      t.includes(reply, '助理', '统计回复');
      await ui.chat(root, '给挂载助理挂接 sk-01-intake-scope', { wait: 1200 });
      const s = await ui.state();
      const mount = s.assistants.find((a) => a.id === 'CM-ASSISTANT');
      t.ok(mount.skills.includes('sk-01-intake-scope'), 'AI 挂接生效');
      reply = await ui.lastAi(root);
      t.includes(reply, 'sk-01-intake-scope', 'AI 回复挂接结果');
      await ui.chat(root, '查看业务数据目录挂载助理', { wait: 1200 });
      reply = await ui.lastAi(root);
      t.ok(reply && reply.length > 20, 'AI 返回助理档案摘要');
      t.eq((await ui.state()).activeAssistant, 'CM-ASSISTANT', 'AI 切换助理生效');
    },
  },
];
