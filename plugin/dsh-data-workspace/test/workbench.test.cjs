'use strict';

/**
 * 工作台 + 助理库引擎测试。
 *
 * 覆盖：
 *   助理库：四维草案生成 → 逐条审核 → 发布生效 → 下架
 *   工作台：选任务流 → 自动编排 → 模拟测试 → 补足细节 → 复测 → 发布为自动化任务
 */

const test = require('node:test');
const assert = require('node:assert/strict');

const overlay = require('../src/engine/overlay.cjs');
const assistantlib = require('../src/engine/assistantlib.cjs');
const workbench = require('../src/engine/workbench.cjs');
const tasklib = require('../src/engine/tasklib.cjs');

function fresh() {
  overlay.__setBackend(null);
  overlay.clearOverlay();
  assistantlib.__setBackend(null);
  workbench.__setBackend(null);
  tasklib.__setBackend(null);
}

/* ---------------------------------------------------------------- 助理库 - */

test('助理库：草案生成四维条目，维度齐全', () => {
  fresh();
  const draft = assistantlib.draftAssistant('挂载总编排');
  const stats = assistantlib.draftStats(draft);
  assert.equal(stats.items > 0, true);
  for (const dim of assistantlib.DIMENSIONS) {
    assert.equal(stats.byDimension[dim.key].total > 0, true, `${dim.key} 应该有条目`);
  }
  assert.equal(stats.pending, stats.items);
});

test('助理库：逐条审核通过后才能发布，发布后进入有效助理集合', () => {
  fresh();
  const draft = assistantlib.draftAssistant('质检复核');
  assistantlib.saveDraft(draft);

  const early = assistantlib.publishDraft(draft.id);
  assert.equal(early.ok, false);
  assert.ok(early.error.includes('未审核'));

  for (const item of draft.items) {
    assistantlib.reviewItem(draft.id, item.id, 'approved');
  }
  const published = assistantlib.publishDraft(draft.id);
  assert.equal(published.ok, true, published.error);
  assert.ok(published.key.startsWith('assistant:'));

  const list = assistantlib.listPublished();
  assert.equal(list.length, 1);
  assert.equal(list[0].duties.length > 0, true);
  assert.equal(overlay.effectiveGet(published.key).label, draft.label);
});

test('助理库：驳回的条目不算通过，四维缺一不可', () => {
  fresh();
  const draft = assistantlib.draftAssistant('通用助理');
  assistantlib.saveDraft(draft);
  const rejected = draft.items.find((item) => item.dimension === 'discipline');
  assistantlib.reviewItem(draft.id, rejected.id, 'rejected');
  for (const item of draft.items) {
    if (item.dimension !== 'discipline') assistantlib.reviewItem(draft.id, item.id, 'approved');
  }
  const result = assistantlib.publishDraft(draft.id);
  assert.equal(result.ok, false);
  assert.ok(
    result.error.includes('工作纪律') || result.error.includes('未审核'),
    `错误信息应指出工作纪律未通过：${result.error}`,
  );
});

test('助理库：AI 产出 JSON 可导入为草案', () => {
  fresh();
  const payload = JSON.stringify({
    label: '导入的助理',
    description: '从 AI 产出导入',
    identity: ['身份一', '身份二'],
    duties: ['职责一'],
    boundaries: ['边界一'],
    discipline: ['纪律一'],
  });
  const imported = assistantlib.importProfile(payload, { label: '导入的助理' });
  assert.ok(!imported.error, imported.error);
  assert.equal(imported.items.length, 5);
  const bad = assistantlib.importProfile('not json');
  assert.ok(bad.error);
});

test('助理库：下架已发布助理', () => {
  fresh();
  const draft = assistantlib.draftAssistant('可下架助理');
  assistantlib.saveDraft(draft);
  for (const item of draft.items) assistantlib.reviewItem(draft.id, item.id, 'approved');
  const published = assistantlib.publishDraft(draft.id);
  assert.equal(published.ok, true);
  const id = published.resource.id;
  assert.equal(assistantlib.unpublishProfile(id).ok, true);
  assert.equal(assistantlib.listPublished().length, 0);
});

/* ---------------------------------------------------------------- 工作台 - */

test('工作台：按任务流建编排，横向铺出任务节点', () => {
  fresh();
  const flows = tasklib.listFlows();
  assert.ok(flows.length > 0);
  const flow = flows.find((item) => item.id === 'chain-mount-pipeline') || flows[0];
  const plan = workbench.createPlan({ flowId: flow.id });
  assert.equal(plan.nodes.length > 0, true);
  assert.equal(plan.flowTitle, flow.title);
  assert.equal(workbench.getPlan(plan.id).nodes.length, plan.nodes.length);
});

test('工作台：自动编排补齐资源与助理', () => {
  fresh();
  const flow = tasklib.listFlows().find((item) => item.id === 'chain-mount-pipeline');
  const plan = workbench.createPlan({ flowId: flow.id });
  const composed = workbench.autoCompose(plan.id);
  assert.equal(composed.ok, true);
  assert.equal(composed.added.resources > 0, true);
  assert.equal(composed.added.assistants > 0, true);

  const resourceRows = workbench.resourceMatrix(plan);
  assert.equal(resourceRows.length, plan.nodes.length);
  const assistantRows = workbench.assistantMatrix(plan);
  assert.equal(assistantRows.length, plan.nodes.length);
});

test('工作台：模拟测试发现缺资源，补足细节后可复测通过', () => {
  fresh();
  const flow = tasklib.listFlows().find((item) => item.id === 'chain-mount-pipeline');
  const plan = workbench.createPlan({ flowId: flow.id });

  const first = workbench.simulate(plan.id);
  assert.equal(first.ok, true);
  assert.equal(first.test.errors > 0, true, '没编排就应当有错误');

  workbench.autoCompose(plan.id);
  const second = workbench.simulate(plan.id);
  assert.equal(second.test.errors, 0, `应当无错误：${JSON.stringify(second.test.issues)}`);
  assert.equal(workbench.getPlan(plan.id).status, 'ready');
});

test('工作台：未测试或测试有错时不能发布，测试通过并确认后可发布', () => {
  fresh();
  const flow = tasklib.listFlows().find((item) => item.id === 'chain-mount-pipeline');
  const plan = workbench.createPlan({ flowId: flow.id });

  const noTest = workbench.publish(plan.id, { confirmed: true });
  assert.equal(noTest.ok, false);

  workbench.simulate(plan.id);
  const withErrors = workbench.publish(plan.id, { confirmed: true });
  assert.equal(withErrors.ok, false);
  assert.ok(withErrors.error.includes('错误'));

  workbench.autoCompose(plan.id);
  workbench.simulate(plan.id);
  const noConfirm = workbench.publish(plan.id, {});
  assert.equal(noConfirm.ok, false);

  const published = workbench.publish(plan.id, { confirmed: true });
  assert.equal(published.ok, true, published.error);
  assert.equal(workbench.listPublished().length, 1);
  const contract = workbench.contract(published.published);
  assert.equal(contract.schema, 'dgp.automation/v2');
  assert.equal(contract.nodes.length, plan.nodes.length);
});

test('工作台：绑定与解绑资源、助理', () => {
  fresh();
  const flow = tasklib.listFlows().find((item) => item.id === 'chain-mount-pipeline');
  const plan = workbench.createPlan({ flowId: flow.id });
  const nodeId = plan.nodes[0].id;
  const result = workbench.bind(plan.id, nodeId, 'skill', 'sk-01-intake-scope');
  assert.equal(result.ok, true);
  assert.equal(workbench.bind(plan.id, nodeId, 'skill', 'sk-01-intake-scope').ok, false);
  assert.equal(workbench.bind(plan.id, nodeId, 'assistant', 'asst-mount-agent').ok, true);
  assert.equal(workbench.bind(plan.id, 'nope', 'skill', 'sk-01-intake-scope').ok, false);
  assert.equal(workbench.unbind(plan.id, nodeId, 'skill', 'sk-01-intake-scope').ok, true);
  assert.equal(workbench.unbind(plan.id, nodeId, 'skill', 'sk-01-intake-scope').ok, false);
});

test('工作台：已发布助理可以参与编排与模拟', () => {
  fresh();
  const draft = assistantlib.draftAssistant('质检复核');
  assistantlib.saveDraft(draft);
  for (const item of draft.items) assistantlib.reviewItem(draft.id, item.id, 'approved');
  const published = assistantlib.publishDraft(draft.id);
  assert.equal(published.ok, true);
  assert.equal(workbench.listAssistants().some((item) => item.id === published.resource.id), true);
});

/* ---------------------------------------------------- 私有 / 公共 两级口径 - */

test('范围口径：通用=公共，专用与未标记=私有', () => {
  const registry = require('../src/engine/registry.cjs');
  assert.equal(registry.scopeStateOf({ scope: 'general' }), 'general');
  assert.equal(registry.scopeStateOf({ scope: 'dedicated' }), 'dedicated');
  assert.equal(registry.scopeStateOf({}), 'unmarked');
  assert.equal(registry.scopeStateOf({ scopeType: '通用' }), 'general');
  assert.equal(registry.scopeStateOf({ scopeLabel: '专用' }), 'dedicated');
  assert.equal(registry.accessOf({ scope: 'general' }), 'public');
  assert.equal(registry.accessOf({ scope: 'dedicated' }), 'private');
  assert.equal(registry.accessOf({}), 'private');
  assert.equal(registry.accessLabelOf({}), '私有');
  assert.equal(registry.accessLabelOf({ scope: 'general' }), '公共');
});

test('两级资源池：每个类别都按私有/公共分组，且不重不漏', () => {
  fresh();
  const registry = require('../src/engine/registry.cjs');
  for (const kind of ['skill', 'knowledge', 'template', 'model', 'tool']) {
    const pool = workbench.resourcePool(kind);
    const all = pool.private.concat(pool.public);
    assert.equal(all.length, overlay.effectiveResources(kind).length, `${kind} 分组后数量应一致`);
    for (const item of pool.private) assert.equal(item.access, 'private', `${kind}/${item.id} 应在私有`);
    for (const item of pool.public) assert.equal(item.access, 'public', `${kind}/${item.id} 应在公共`);
    assert.equal(new Set(all.map((item) => item.id)).size, all.length, `${kind} 分组不应重复`);
  }
});

test('两级助理池：专用与未标记进私有，通用进公共', () => {
  fresh();
  const pool = workbench.assistantPool();
  assert.equal(pool.private.length > 0, true);
  assert.equal(pool.private.concat(pool.public).length, workbench.listAssistants().length);
  for (const item of pool.private) {
    assert.equal(item.scope !== 'general', true, `${item.id} 未标记通用，不该进公共`);
  }
});

test('两级模型池：槽位按私有/公共分组', () => {
  fresh();
  const pool = workbench.modelPool();
  assert.equal(pool.private.length + pool.public.length, require('../src/engine/registry.cjs').modelSlots().length);
  for (const item of pool.public) assert.equal(item.access, 'public');
});

test('改复用范围：scope 与中文标签联动，未标记归私有', () => {
  fresh();
  const registry = require('../src/engine/registry.cjs');
  const key = `skill:${registry.resources('skill')[0].id}`;
  overlay.edit(key, { scope: 'general' });
  assert.equal(overlay.effectiveGet(key).scopeLabel, '通用');
  assert.equal(registry.accessOf(overlay.effectiveGet(key)), 'public');
  overlay.edit(key, { scope: 'unmarked' });
  assert.equal(overlay.effectiveGet(key).scopeLabel, '未标记');
  assert.equal(registry.accessOf(overlay.effectiveGet(key)), 'private');
});
