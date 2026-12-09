'use strict';

/**
 * 任务库（流程拆解工作台）引擎测试：
 *   骨架生成 / AI 结果导入 / 逐节点审核 / 入库规则 / 流程清单。
 */

const test = require('node:test');
const assert = require('node:assert/strict');

const tasklib = require('../src/engine/tasklib.cjs');

function memoryBackend() {
  const map = new Map();
  return {
    get length() {
      return map.size;
    },
    key(i) {
      return Array.from(map.keys())[i] || null;
    },
    getItem(k) {
      return map.has(k) ? map.get(k) : null;
    },
    setItem(k, v) {
      map.set(k, String(v));
    },
    removeItem(k) {
      map.delete(k);
    },
    clear() {
      map.clear();
    },
  };
}

function fresh() {
  tasklib.__setBackend(memoryBackend());
}

test('骨架生成：命中主题时复用底库真实节点（含决策点）', () => {
  fresh();
  const draft = tasklib.decompose('把集团流程的 L4 业务数据目录管理挂载拆成 19 个节点');
  assert.equal(draft.origin, 'local');
  assert.ok(draft.l5.length >= 4, '应至少 4 个 L5 任务组');
  const nodes = draft.l5.flatMap((group) => group.nodes);
  assert.equal(nodes.length, 19, '挂载链应为 19 个节点');
  const gates = nodes.filter((node) => node.gate);
  assert.equal(gates.length, 4, '应有 4 个决策点');
  assert.ok(gates.every((node) => node.gate.label && node.gate.rule));
});

test('骨架生成：未命中主题时给通用骨架，且带决策点', () => {
  fresh();
  const draft = tasklib.decompose('把一次年度经营复盘做成可重复的流程');
  const nodes = draft.l5.flatMap((group) => group.nodes);
  assert.ok(nodes.length >= 6);
  assert.ok(nodes.some((node) => node.gate), '通用骨架应含决策点');
  assert.ok(draft.l5.length >= 3);
});

test('AI 结果导入：规范化为草案，节点状态待审核', () => {
  fresh();
  const payload = JSON.stringify({
    title: '业务数据目录管理',
    l5: [
      {
        id: 'L5-1',
        title: '挂载任务确定',
        goal: '把 L4 拆成 4 个 L5',
        nodes: [
          { id: 'S1', title: '挂载任务接收', core: '接单', who: '自动', outputs: ['范围底稿'] },
          {
            id: 'S2',
            title: '挂载决策获取',
            core: 'Owner 拍板',
            who: '人·单签',
            gate: { label: '门一', rule: '未拍板不得继续', signers: ['Owner'] },
          },
        ],
      },
    ],
  });
  const result = tasklib.importDraft(payload, { source: '业务数据目录管理' });
  assert.ok(!result.error, result.error);
  assert.equal(result.origin, 'pasted');
  assert.equal(result.l5[0].nodes.length, 2);
  assert.equal(result.l5[0].nodes[0].status, 'pending');
  assert.equal(result.l5[0].nodes[1].gate.label, '门一');
});

test('AI 结果导入：非法 JSON / 空结构给出错误', () => {
  fresh();
  assert.ok(tasklib.importDraft('{不是 JSON').error);
  assert.ok(tasklib.importDraft('{"foo":1}').error);
});

test('审核：逐节点通过后入库，未审完不入库', () => {
  fresh();
  const draft = tasklib.decompose('L4 业务数据目录管理挂载');
  tasklib.saveDraft(draft);

  const early = tasklib.publishDraft(draft.id);
  assert.equal(early.ok, false);
  assert.ok(/未审核/.test(early.error));

  for (const group of draft.l5) {
    for (const node of group.nodes) {
      tasklib.reviewNode(draft.id, group.id, node.id, 'approved');
    }
  }
  const stats = tasklib.draftStats(tasklib.getDraft(draft.id));
  assert.equal(stats.pending, 0);
  assert.equal(stats.approved, 19);

  const published = tasklib.publishDraft(draft.id);
  assert.equal(published.ok, true);
  assert.equal(published.flow.l5.length, draft.l5.length);
  const flowNodes = published.flow.l5.flatMap((group) => group.nodes);
  assert.equal(flowNodes.length, 19);
});

test('审核：驳回的节点不入库', () => {
  fresh();
  const draft = tasklib.decompose('L4 业务数据目录管理挂载');
  tasklib.saveDraft(draft);
  for (const group of draft.l5) {
    for (const node of group.nodes) {
      tasklib.reviewNode(draft.id, group.id, node.id, 'approved');
    }
  }
  const firstGroup = draft.l5[0];
  const dropped = firstGroup.nodes[0];
  tasklib.reviewNode(draft.id, firstGroup.id, dropped.id, 'rejected');
  const published = tasklib.publishDraft(draft.id);
  assert.equal(published.ok, true);
  const ids = published.flow.l5[0].nodes.map((node) => node.id);
  assert.ok(!ids.includes(dropped.id), '被驳回的节点不应入库');
});

test('编辑：节点增删改与上下移动', () => {
  fresh();
  const draft = tasklib.decompose('年度经营复盘流程');
  tasklib.saveDraft(draft);
  const groupId = draft.l5[0].id;
  const before = draft.l5[0].nodes.length;

  const added = tasklib.addNode(draft.id, groupId, { id: 'SX', title: '新节点', core: '补充' }, draft.l5[0].nodes[0].id);
  assert.equal(added.ok, true);
  assert.equal(added.draft.l5[0].nodes.length, before + 1);
  assert.equal(added.draft.l5[0].nodes[1].id, 'SX', '应插到指定节点之后');

  const moved = tasklib.moveNode(draft.id, groupId, 'SX', 'up');
  assert.equal(moved.ok, true);
  assert.equal(moved.draft.l5[0].nodes[0].id, 'SX');

  const edited = tasklib.updateNode(draft.id, groupId, 'SX', {
    core: '改过的核心',
    who: '人·双签',
    gate: { label: '门X', rule: '需双签', signers: ['A', 'B'] },
    outputs: ['产物甲'],
  });
  assert.equal(edited.ok, true);
  const node = edited.draft.l5[0].nodes[0];
  assert.equal(node.core, '改过的核心');
  assert.equal(node.who, '人·双签');
  assert.equal(node.gate.signers.length, 2);
  assert.deepEqual(node.outputs, ['产物甲']);

  const removed = tasklib.removeNode(draft.id, groupId, 'SX');
  assert.equal(removed.ok, true);
  assert.equal(removed.draft.l5[0].nodes.length, before);
});

test('拆解请求：包含任务描述与 JSON 契约，可直接贴给 AI', () => {
  const prompt = tasklib.requestPrompt('把 L4 业务数据目录管理拆成 19 个节点');
  assert.ok(prompt.includes('L4 业务数据目录管理'));
  assert.ok(prompt.includes('"l5"'));
  assert.ok(prompt.includes('"gate"'));
});

test('流程清单：底库流程 + 我的流程合并可见', () => {
  fresh();
  const before = tasklib.listFlows();
  assert.ok(before.some((flow) => flow.origin === 'catalog'));

  const draft = tasklib.decompose('L4 业务数据目录管理挂载');
  tasklib.saveDraft(draft);
  for (const group of draft.l5) {
    for (const node of group.nodes) tasklib.reviewNode(draft.id, group.id, node.id, 'approved');
  }
  tasklib.publishDraft(draft.id);

  const after = tasklib.listFlows();
  const mine = after.filter((flow) => flow.origin === 'user');
  assert.equal(mine.length, 1);
  assert.equal(mine[0].stats.nodes, 19);
  assert.equal(mine[0].stats.decisions, 4);

  assert.equal(tasklib.removeFlow(mine[0].id).ok, true);
  assert.equal(tasklib.listFlows().filter((flow) => flow.origin === 'user').length, 0);
});
