/** TC-04 ~ TC-21 工作台：模版、资料接入、AI 提案、匹配、发布、节点编辑、对话意图。 */
import { sleep } from '../lib/harness.mjs';
import { openTemplatesModal, pickTemplate, attach, applyProposal, matchResources, publish, resetWorkflow, saveNodeEditor } from './util.mjs';

const nodesOf = (s) => s.workflow.flatMap((g) => g.nodes);

export const CASES = [
  {
    id: 'TC-04', title: '工作台默认数据 4/19/4/0', tags: ['smoke'],
    async run({ ui, t }) {
      const s = await ui.state();
      t.eq(s.templateId, 'L4-MOUNT', '默认模版');
      const st = await ui.stats();
      t.eq(st.groups, 4, '4 个 L5');
      t.eq(st.nodes, 19, '19 个节点');
      t.eq(st.gates, 4, '4 道人工门');
      t.eq(st.matched, 0, '0 个节点已配资源');
      t.eq(await ui.count('.stepline .step'), 5, '步骤条 5 步');
      t.eq((await ui.text('.stepline .step.active')).replace(/^\d+/, ''), '接入资料', '步骤条第 2 步为当前');
      t.eq(await ui.count('.stepline .step.done'), 1, '仅第 1 步完成');
    },
  },
  {
    id: 'TC-05', title: '选择任务：数据质量稽核', tags: ['smoke'],
    async run({ ui, t }) {
      await openTemplatesModal(ui);
      t.eq(await ui.modalTitle(), '选择任务', '弹窗标题');
      t.eq(await ui.count('.tpl-card'), 3, '3 张任务卡');
      const mount = await ui.text('.tpl-card[data-id="L4-MOUNT"]');
      t.includes(mount, '4 个 L5', '挂载模版 4 个 L5');
      t.includes(mount, '19 个节点', '挂载模版 19 个节点');
      t.includes(mount, '4 道门', '挂载模版 4 道门');
      const dq = await ui.text('.tpl-card[data-id="L4-DQ"]');
      t.includes(dq, '3 个 L5', '质量模版 3 个 L5');
      t.includes(dq, '9 个节点', '质量模版 9 个节点');
      t.includes(dq, '3 道门', '质量模版 3 道门');
      const metric = await ui.text('.tpl-card[data-id="L4-METRIC"]');
      t.includes(metric, '2 个 L5', '指标模版 2 个 L5');
      t.includes(metric, '6 个节点', '指标模版 6 个节点');
      await ui.click('.tpl-card[data-id="L4-DQ"]');
      await sleep(250);
      const st = await ui.stats();
      t.eq([st.groups, st.nodes, st.gates], [3, 9, 3], '切到质量模版 3/9/3');
      const card = await ui.text('.outline-tpl .tpl-meta');
      t.includes(card, '3 个 L5', '左栏任务卡同步 3 个 L5');
      t.includes(card, '3 道门', '左栏任务卡同步 3 道门');
      const s = await ui.state();
      t.eq(s.batch, null, '切换任务后对话/批次重置');
      t.ok(s.chats.workbench.length <= 2, '对话重置');
    },
  },
  {
    id: 'TC-06', title: '切回业务数据目录挂载恢复 4/19/4', tags: ['smoke'],
    async run({ ui, t }) {
      await pickTemplate(ui, 'L4-DQ');
      await pickTemplate(ui, 'L4-MOUNT');
      const st = await ui.stats();
      t.eq([st.groups, st.nodes, st.gates], [4, 19, 4], '恢复 4/19/4');
      t.eq((await ui.text('.stepline .step.active')).replace(/^\d+/, ''), '接入资料', '步骤条回到第 2 步');
    },
  },
  {
    id: 'TC-07', title: '接入资料：不选文件时拦截', tags: ['smoke'],
    async run({ ui, t }) {
      await ui.click('[data-action="wb-attach-open"]');
      await sleep(200);
      t.eq(await ui.modalTitle(), '接入资料', '弹窗标题');
      await ui.click('[data-action="wb-attach-confirm"]');
      await sleep(200);
      t.eq(await ui.toast(), '请至少选择 1 份资料', 'Toast 提示');
      t.includes(await ui.toastKind(), 'warn', 'Toast 为警告样式');
      t.eq(await ui.modalTitle(), '接入资料', '弹窗未关闭');
    },
  },
  {
    id: 'TC-08', title: '接入 2 份资料 → 分析消息 + 3 条建议', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      t.eq(await ui.count('.msg.user .msg-file'), 2, '用户消息带 2 个文件 Chip');
      t.eq(await ui.count('.proposal-item'), 3, '3 条建议');
      const s = await ui.state();
      t.eq(s.batch && s.batch.label, '销售域 · 128 张表 · 2 份资料', '批次标签');
      t.ok(s.proposal && s.proposal.applied === false, '建议待应用');
      const label = await ui.text('.batch-chip');
      t.includes(label, '128 张表', '页面展示批次信息');
    },
  },
  {
    id: 'TC-09', title: '应用建议：19→21 节点，门仍 4 道', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      const s = await ui.state();
      const ids = nodesOf(s).map((n) => n.id);
      t.eq(ids.length, 21, '节点 19→21');
      t.ok(ids.includes('S1A'), '新增 S1A');
      t.ok(ids.includes('S7A'), '新增 S7A');
      t.eq(s.workflow.flatMap((g) => g.nodes).filter((n) => n.gate && n.gate.type !== 'manual').length, 4, '人工门仍 4 道');
      const st = await ui.stats();
      t.eq(st.matched, 0, '新增节点未配资源 0/21');
      t.eq(await ui.count('.stepline .step.done'), 3, '步骤 3 完成');
      t.eq((await ui.text('.stepline .step.active')).replace(/^\d+/, ''), '匹配资源', '步骤 4 为当前');
      t.eq(await ui.toast(), 'AI 建议已写入工作流', 'Toast');
    },
  },
  {
    id: 'TC-10', title: '自动匹配资源 21/21 · 136 项', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      await matchResources(ui);
      const st = await ui.stats();
      t.eq(st.matched, st.nodes, '全部节点已配资源');
      t.eq(st.nodes, 21, '节点 21');
      t.eq(st.resources, 136, '资源 136 项');
      t.gt(await ui.count('.node .chip:not(.empty)'), 20, '节点出现资源 Chip');
      t.eq(await ui.count('.stepline .step.done'), 4, '步骤 4 完成');
      t.eq((await ui.text('.stepline .step.active')).replace(/^\d+/, ''), '发布上线', '步骤 5 为当前');
      t.eq(await ui.toast(), '资源匹配完成', 'Toast');
    },
  },
  {
    id: 'TC-11', title: '发布弹窗默认值', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      await matchResources(ui);
      await ui.click('[data-action="wb-publish"]');
      await sleep(300);
      t.eq(await ui.modalTitle(), '发布为自动化任务', '弹窗标题');
      t.eq(await ui.frame.evaluate(() => document.getElementById('pub-name').value), '业务数据目录挂载 · 自动化批次', '默认名称');
      t.eq(await ui.frame.evaluate(() => document.getElementById('pub-freq').value), '每周一', '默认频率');
      t.eq(await ui.frame.evaluate(() => document.getElementById('pub-time').value), '09:00', '默认时间');
      t.eq(await ui.frame.evaluate(() => document.getElementById('pub-notify').value), '飞书卡片', '默认通知');
    },
  },
  {
    id: 'TC-12', title: '确认发布 → 新自动化实例', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      await matchResources(ui);
      await publish(ui);
      const s = await ui.state();
      t.eq(s.automations.length, 4, '实例 3→4');
      const first = s.automations[0];
      t.eq(first.name, '业务数据目录挂载 · 自动化批次', '新实例名称');
      t.eq(first.nodes, '21 个节点 · 136 项资源', '节点/资源数');
      t.eq(first.status, '运行中', '状态运行中');
      t.eq(first.lastRun, '尚未运行', '尚未运行');
      const btn = await ui.text('[data-action="wb-goto-auto"]');
      t.includes(btn, '已发布 · 查看自动化', '按钮变为已发布');
      await ui.click('[data-action="wb-goto-auto"]');
      await sleep(250);
      t.eq((await ui.state()).route, 'automations', '跳转自动化任务页');
    },
  },
  {
    id: 'TC-16', title: '节点编辑：名称/核心功能/人工门', tags: ['smoke'],
    async run({ ui, t }) {
      await ui.click('.node[data-node="S1"]');
      await sleep(250);
      t.eq(await ui.modalTitle(), '编辑任务节点', '编辑弹窗');
      await saveNodeEditor(ui, { name: '接单与范围界定（改）', core: '测试核心功能描述', gate: 'single', output: '测试产出物' });
      const st = await ui.stats();
      t.eq(st.gates, 5, '人工门 4→5');
      t.includes(await ui.text('.node[data-node="S1"]'), '接单与范围界定（改）', '卡片名称更新');
      t.eq(await ui.toast(), '节点已更新', 'Toast');
    },
  },
  {
    id: 'TC-17', title: '添加节点：编号 +1 且未配资源', tags: ['smoke'],
    async run({ ui, t }) {
      await ui.click('[data-action="wb-add-node"]');
      await sleep(250);
      t.eq(await ui.modalTitle(), '添加任务节点', '添加弹窗');
      t.eq(await ui.frame.evaluate(() => document.getElementById('n-id').value), 'S20', '编号为最大数字 +1');
      await saveNodeEditor(ui, { name: '测试新增节点', core: '新增节点核心功能', gate: '', output: '新增产出' });
      const s = await ui.state();
      t.eq(nodesOf(s).length, 20, '节点 19→20');
      const st = await ui.stats();
      t.eq(st.matched, 0, '新节点未配资源');
      t.eq(await ui.count('.node .chip.empty'), 20, '全部未配资源节点显示「未配资源」Chip');
      t.eq(s.published, false, '发布状态重置');
    },
  },
  {
    id: 'TC-18', title: '删除节点并重算统计', tags: ['smoke'],
    async run({ ui, t }) {
      await ui.click('.node[data-node="S2"] .node-tools .del');
      await sleep(200);
      await ui.click('#confirm-ok');
      await sleep(250);
      const st = await ui.stats();
      t.eq(st.nodes, 18, '节点 19→18');
      t.ok(!(await ui.exists('.node[data-node="S2"]')), '节点卡片消失');
    },
  },
  {
    id: 'TC-19', title: '重置工作流', tags: ['smoke'],
    async run({ ui, t }) {
      await attach(ui, { indexes: [0, 1] });
      await applyProposal(ui);
      await matchResources(ui);
      await resetWorkflow(ui);
      const s = await ui.state();
      t.eq(nodesOf(s).length, 19, '节点恢复 19');
      t.eq((await ui.stats()).matched, 0, '匹配清空 0/19');
      t.eq(s.batch, null, '资料批次清空');
      t.eq(s.proposal, null, 'AI 建议清空');
      t.eq(s.chats.workbench.length, 1, '对话恢复初始');
    },
  },
  {
    id: 'TC-20', title: '对话：检查流程完整性', tags: ['smoke'],
    async run({ ui, t }) {
      const before = await ui.state();
      await ui.chat('.chat-card.wb-ai', '帮我检查流程完整性', { wait: 900 });
      const reply = await ui.lastAi('.chat-card.wb-ai');
      t.includes(reply, '4 道人工门', '回复人工门数量');
      t.includes(reply, 'S4', '提到 S4');
      t.includes(reply, 'S9', '提到 S9');
      t.includes(reply, 'S15', '提到 S15');
      t.includes(reply, 'S17', '提到 S17');
      t.notIncludes(reply, 'S18', '人工门列表不含 S18');
      const after = await ui.state();
      t.eq(nodesOf(after).length, nodesOf(before).length, '状态未改变');
    },
  },
  {
    id: 'TC-21', title: '对话：销售域 128 张表', tags: ['smoke'],
    async run({ ui, t }) {
      await ui.chat('.chat-card.wb-ai', '这批是销售域 128 张表，请据此修正流程', { wait: 900 });
      const s = await ui.state();
      t.ok(s.batch && String(s.batch.label).includes('128 张表'), '批次标签出现 128 张表');
      const reply = await ui.lastAi('.chat-card.wb-ai');
      t.includes(reply, '128 张表', 'AI 回复复述范围');
      t.includes(reply, '流程头部', 'AI 回复写入流程头部');
      t.eq(s.templateId, 'L4-MOUNT', '流程不变');
      t.eq(nodesOf(s).length, 19, '节点数不变');
    },
  },
];
