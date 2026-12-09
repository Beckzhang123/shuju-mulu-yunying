import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

/**
 * src/dataset/registry.json（由 scripts/import-registry.mjs 从
 * /Users/apple/catalog-mount-agent 生成底库，再由 scripts/import-catalog-xlsx.mjs
 * 以 Excel《业务数据目录挂载工作流资源目录导入.xlsx》为权威口径覆盖名称/类型/简介，
 * 并按 V6 设计把「模板 TP-*」重新纳入底库作为节点产出的格式契约）的结构与口径校验。
 *
 * 期望由「工作台数据内容设计 DETAIL.md + 源仓库 app/terms.py / gates.md / tools.py
 * + Excel 资源目录」共同决定；对源仓库里真实存在的旧编号残留（unresolvedRefs）保持宽容，
 * 对权威口径（节点、门、工具层级、模型绑定）保持严格。
 */

const __dirname = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const registryFile = join(__dirname, '..', 'src', 'dataset', 'registry.json');
const registry = JSON.parse(readFileSync(registryFile, 'utf8'));
const cjs = require('../src/dataset/registry.cjs');

const byKind = (k) => registry.resources.filter((r) => r.kind === k);
const byId = (id) => registry.resources.find((r) => r.id === id);
const skillSet = new Set(byKind('skill').map((r) => r.id));
const toolSet = new Set(byKind('tool').map((r) => r.id));
const flowSet = new Set(byKind('flow').map((r) => r.id));
const KNSet = new Set(byKind('knowledge').map((r) => r.id));
const RETIRED_KINDS = ['convention', 'config'];
const TPSet = new Set(byKind('template').map((r) => r.id));
const nodeById = Object.fromEntries(registry.nodes.map((n) => [n.id, n]));
const unresolvedSet = new Set(registry.meta.unresolvedRefs.map((u) => u.ref));
const HEX24 = /^[0-9a-f]{24}$/;

const SKILL_IDS = [
  'sk-01-intake-scope', 'sk-02-metadata-enrich', 'sk-03-scenario-analysis',
  'sk-04-mount-confirm', 'sk-05-object-entity-matching', 'sk-06-concept-model',
  'sk-07-plan-compare', 'sk-08-decision-card', 'sk-09-document-gen',
  'sk-10-rule-qc', 'sk-11-defect-fix', 'sk-12-acceptance-review',
  'sk-13-release-readback', 'sk-14-retrospect-knowledge', 'decision-card',
];
const FLOW_IDS = [
  'chain-mount-pipeline', 'chain-L5-1-mount-task', 'chain-L5-2-plan-build',
  'chain-L5-3-acceptance', 'chain-L5-4-release',
];
const NODE_LABELS = {
  S1: '挂载任务接收', S2: '元数据补全', S3: '表使用场景分析', S4: '挂载任务确定',
  S5: '逻辑实体匹配', S6: '业务对象匹配', S7: '概念模型构建', S8: '挂载方案分析',
  S9: '挂载决策获取', S10: '挂载方案生成', S11: '变更申请填写', S12: '导入清单填写',
  S13: '挂载方案质检', S14: '挂载方案修复', S15: '挂载方案验收', S16: '挂载操作申请',
  S17: '挂载操作审批', S18: '系统上线发布', S19: '知识库更新迭代',
};

test('registry.json 与 registry.cjs 可读且深一致', () => {
  for (const k of ['meta', 'kinds', 'resources', 'nodes', 'flows', 'gates', 'layers']) {
    assert.ok(registry[k], `顶层 ${k} 存在`);
  }
  assert.deepEqual(cjs, registry, 'registry.cjs 与 registry.json 内容一致');
});

test('meta: schemaVersion=2，counts 与 resources 自洽', () => {
  assert.equal(registry.meta.schemaVersion, 2);
  for (const k of Object.keys(registry.meta.counts)) {
    assert.equal(registry.meta.counts[k], byKind(k).length, `counts.${k}`);
  }
  assert.equal(
    registry.resources.length,
    Object.values(registry.meta.counts).reduce((a, b) => a + b, 0),
    'counts 合计等于资源总数',
  );
});

test('kinds: 8 类按 1-8 排序，全部命中有资源（规范/配置已清退，模板已回归）', () => {
  assert.equal(Object.keys(registry.kinds).length, 8);
  assert.deepEqual(
    Object.values(registry.kinds).map((k) => k.order),
    [1, 2, 3, 4, 5, 6, 7, 8],
  );
  assert.deepEqual(
    Object.values(registry.kinds).map((k) => k.label),
    ['技能', '任务', '工具', '模型', '知识', '模板', '助理', '命令'],
  );
  for (const r of registry.resources) assert.ok(registry.kinds[r.kind], `kind ${r.kind} 已声明`);
});

test('resource id 全局唯一且格式合规', () => {
  const ids = registry.resources.map((r) => r.id);
  assert.equal(new Set(ids).size, ids.length);
  for (const id of ids) {
    assert.match(id, /^[A-Za-z][A-Za-z0-9-]{1,63}$/, `id: ${id}`);
    assert.ok(!id.includes(' '), `id 无空格: ${id}`);
  }
});

test('技能 15 项：编号、字段（中文名/描述/版本/license/来源路径/文档哈希）齐备', () => {
  assert.deepEqual(byKind('skill').map((r) => r.id), SKILL_IDS);
  for (const id of SKILL_IDS) {
    const s = byId(id);
    assert.ok(s.label, `${id} 有中文名`);
    assert.ok(s.description, `${id} 有描述`);
    assert.match(s.docHash, HEX24, `${id} docHash`);
    assert.match(s.sourcePath, /^skills\/.+SKILL\.md$/, `${id} sourcePath`);
    assert.ok(Array.isArray(s.stations), `${id} stations 为数组`);
    assert.ok(Array.isArray(s.gates), `${id} gates 为数组`);
  }
  // 源仓库 sk-04-mount-confirm 的 frontmatter 无 version/license（导入器如实留空并记入 meta.notes）
  const verGaps = byKind('skill').filter((s) => !s.version).map((s) => s.id);
  const licGaps = byKind('skill').filter((s) => !s.license).map((s) => s.id);
  assert.ok(
    verGaps.length === 0 || (verGaps.length === 1 && verGaps[0] === 'sk-04-mount-confirm'),
    `缺 version 的仅可为已知源缺口: ${verGaps.join(',')}`,
  );
  assert.deepEqual(licGaps, verGaps, 'lic/version 缺漏一致');
  // 站号纠正：V6 以 Excel 中文名为准，label 不再带 S# 前缀，站号改由 stations 表达
  assert.equal(byId('sk-04-mount-confirm').label, '挂载任务确定');
  assert.ok(byId('sk-04-mount-confirm').stations.includes('S4'), 'sk-04 覆盖站含 S4');
  for (const s of byKind('skill')) {
    const m = s.label.match(/^S(\d+)/);
    if (m && s.stations.length) {
      const minStation = Math.min(...s.stations.map((x) => parseInt(x.slice(1), 10)));
      assert.equal(parseInt(m[1], 10), minStation, `${s.id} H1 站号与覆盖站一致`);
    }
  }
});

test('节点 19 个：S1..S19 顺序、标签、L5 归属、技能站映射（含重编号后口径）', () => {
  assert.deepEqual(registry.nodes.map((n) => n.id), Object.keys(NODE_LABELS));
  registry.nodes.forEach((n, i) => {
    assert.equal(n.seq, i + 1, `${n.id} seq`);
    assert.equal(n.label, NODE_LABELS[n.id], `${n.id} label`);
    assert.ok(Array.isArray(n.skills), `${n.id} skills 数组`);
    for (const s of n.skills) assert.ok(skillSet.has(s), `${n.id} 技能 ${s} 可解析`);
  });
  const l5 = (s) => nodeById[s].l5;
  for (const s of ['S1', 'S2', 'S3', 'S4']) assert.equal(l5(s), 'L5-1');
  for (const s of ['S5', 'S6', 'S7', 'S8', 'S9', 'S10', 'S11', 'S12']) assert.equal(l5(s), 'L5-2');
  for (const s of ['S13', 'S14', 'S15']) assert.equal(l5(s), 'L5-3');
  for (const s of ['S16', 'S17', 'S18', 'S19']) assert.equal(l5(s), 'L5-4');
  // 技能站（terms.py STATION_SKILLS 权威口径）
  assert.deepEqual(nodeById.S1.skills, ['sk-01-intake-scope']);
  assert.deepEqual(nodeById.S4.skills, ['sk-04-mount-confirm']);
  assert.deepEqual(nodeById.S5.skills, ['sk-05-object-entity-matching']);
  assert.deepEqual(nodeById.S6.skills, ['sk-05-object-entity-matching']);
  assert.deepEqual(nodeById.S7.skills, ['sk-06-concept-model']);
  assert.deepEqual(nodeById.S8.skills, ['sk-07-plan-compare']);
  assert.deepEqual(nodeById.S10.skills, ['sk-07-plan-compare']);
  assert.deepEqual(nodeById.S9.skills, ['sk-08-decision-card']);
  assert.deepEqual(nodeById.S11.skills, ['sk-09-document-gen']);
  assert.deepEqual(nodeById.S12.skills, ['sk-09-document-gen']);
  assert.deepEqual(nodeById.S15.skills, ['sk-12-acceptance-review']);
  assert.deepEqual(nodeById.S16.skills, ['sk-13-release-readback']);
  assert.deepEqual(nodeById.S17.skills, ['sk-13-release-readback']);
  assert.deepEqual(nodeById.S18.skills, ['sk-13-release-readback']);
  assert.deepEqual(nodeById.S19.skills, ['sk-14-retrospect-knowledge']);
  // 反向映射
  assert.deepEqual(byId('sk-13-release-readback').stations, ['S16', 'S17', 'S18']);
  assert.deepEqual(byId('sk-05-object-entity-matching').stations, ['S5', 'S6']);
  assert.deepEqual(byId('decision-card').stations, []);
});

test('四道门：位置、签署人、永不自动口径与 gates.md 一致', () => {
  assert.deepEqual(registry.gates.map((g) => [g.id, g.node]), [
    ['gate-1', 'S4'], ['gate-2', 'S9'], ['gate-3', 'S15'], ['gate-4', 'S17'],
  ]);
  const gateById = Object.fromEntries(registry.gates.map((g) => [g.id, g]));
  for (const gid of ['gate-1', 'gate-4']) {
    assert.equal(gateById[gid].policy, 'never', `${gid} 永不自动`);
    assert.match(gateById[gid].rule, /人工签署/);
  }
  for (const gid of ['gate-2', 'gate-3']) {
    assert.equal(gateById[gid].policy, 'conditional', `${gid} 条件自动`);
    assert.match(gateById[gid].rule, /审计/);
  }
  assert.deepEqual(gateById['gate-1'].signers, ['数据 Owner']);
  assert.deepEqual(gateById['gate-4'].signers, ['数据 Owner', '数据治理专员']);
  // 门与节点互指 + 文档哈希同一源文件
  for (const g of registry.gates) {
    assert.equal(nodeById[g.node].gate, g.id, `${g.id} 与节点互指`);
    assert.equal(g.sourcePath, 'skills/shared/gates.md');
    assert.match(g.docHash, HEX24);
    assert.equal(g.docHash, registry.gates[0].docHash, '同源于 gates.md 哈希一致');
  }
});

test('人工站：S4/S9/S15 单人、S17 双签、S18 人工执行上架', () => {
  for (const s of ['S4', 'S9', 'S15']) {
    assert.ok(nodeById[s].human.decision, `${s} 有决策说明`);
    assert.deepEqual(nodeById[s].human.signers, ['数据 Owner']);
  }
  assert.ok(nodeById.S4.human.decision.startsWith('挂载任务确定'), 'S4 决策以挂载任务确定开头');
  assert.equal(nodeById.S9.human.decision, '挂载决策');
  assert.equal(nodeById.S15.human.decision, '挂载方案验收');
  assert.deepEqual(nodeById.S17.human.signers, ['数据 Owner', '数据治理专员']);
  assert.ok(nodeById.S18.humanExec, 'S18 人工执行说明存在');
  for (const s of ['S1', 'S2', 'S3', 'S5', 'S19']) {
    assert.equal(nodeById[s].human, null, `${s} 非人工站`);
  }
});

test('任务 5 项：总编排 + 4 个 L5，节点/门区间正确', () => {
  assert.deepEqual(registry.flows.map((f) => f.id), FLOW_IDS);
  const flowById = Object.fromEntries(registry.flows.map((f) => [f.id, f]));
  const range = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => `S${from + i}`);
  assert.deepEqual(flowById['chain-mount-pipeline'].nodes, range(1, 19));
  assert.equal(flowById['chain-mount-pipeline'].gates.length, 4);
  assert.deepEqual(flowById['chain-L5-1-mount-task'].nodes, range(1, 4));
  assert.deepEqual(flowById['chain-L5-2-plan-build'].nodes, range(5, 12));
  assert.deepEqual(flowById['chain-L5-3-acceptance'].nodes, range(13, 15));
  assert.deepEqual(flowById['chain-L5-4-release'].nodes, range(16, 19));
  for (const f of registry.flows) {
    assert.ok(f.l5 === null || /^L5-\d$/.test(f.l5), `${f.id} l5`);
    for (const s of f.skills) {
      assert.ok(
        skillSet.has(s) || unresolvedSet.has(s),
        `${f.id} 技能引用 ${s} 可解析或在未解析表中`,
      );
    }
  }
  const gateById = Object.fromEntries(registry.gates.map((g) => [g.id, g]));
  for (const f of registry.flows) {
    for (const gid of f.gates) {
      assert.ok(gateById[gid], `${f.id} 门 ${gid} 存在`);
      assert.ok(f.nodes.includes(gateById[gid].node), `${f.id} 的 ${gid} 落于其节点区间`);
    }
  }
});

test('工具 TL-01..TL-17 + cm-cli：层位、能级、描述、哈希齐备', () => {
  const tools = byKind('tool');
  assert.ok(tools.length >= 17, `工具至少 17 项，实际 ${tools.length}`);
  for (let i = 1; i <= 17; i++) {
    const tl = byId(`TL-${String(i).padStart(2, '0')}`);
    assert.ok(tl, `TL-${String(i).padStart(2, '0')} 存在`);
    assert.ok(['E0', 'E1', 'E2', 'E3'].includes(tl.level), `${tl.id} 能级`);
    for (const l of tl.layers) assert.ok(['entry', 'control', 'execution'].includes(l), `${tl.id} 层位 ${l}`);
    assert.ok(tl.description, `${tl.id} 有描述`);
    assert.match(tl.docHash, HEX24, `${tl.id} docHash`);
  }
  // TL-14 不在 terms.py LAYER_ALLOWED 任何白名单（E3 人工导入提交），层位如实为空
  assert.equal(byId('TL-14').level, 'E3');
  assert.deepEqual(byId('TL-14').layers, []);
  const cmCli = byId('cm-cli');
  if (cmCli) {
    assert.equal(cmCli.level, 'E3');
    assert.deepEqual(cmCli.layers, [], 'cm-cli 属于人工 CLI，不挂执行层白名单');
  }
  assert.deepEqual(byId('TL-15').layers.sort(), ['control', 'entry']);
  assert.deepEqual(byId('TL-16').layers.sort(), ['control', 'entry']);
  assert.deepEqual(byId('TL-17').layers, ['execution']);
});

test('模型 4 槽位 SLOT-1..SLOT-4：Excel 口径标签、模型名、节点绑定', () => {
  const models = byKind('model');
  assert.deepEqual(models.map((m) => [m.id, m.label]), [
    ['SLOT-1', '通用大语言模型'],
    ['SLOT-2', '判别式小模型'],
    ['SLOT-3', '确定性规则引擎'],
    ['SLOT-4', '向量模型'],
  ]);
  // V6 槽位制：key 与节点绑定用的 key 一一对应，Excel 不暴露 env 键名
  const KEYS = ['general', 'discriminative', 'rules', 'embedding'];
  assert.deepEqual(models.map((m) => m.key), KEYS);
  for (const m of models) {
    assert.ok(m.modelName && m.modelName.length > 0, `${m.id} 有模型标识`);
    assert.ok(m.type && m.type.length > 0, `${m.id} 有类型标签`);
    assert.equal(m.slot, m.id, `${m.id} slot 与 id 一致`);
  }
  assert.equal(byId('SLOT-1').modelName, 'deepseek-v4.1-flash-1017');
  assert.equal(byId('SLOT-2').modelName, 'jev-1.13');
  assert.equal(byId('SLOT-4').modelName, 'Qwen3-Embedding-0.6B');
  assert.equal(byId('SLOT-3').modelName, '自研代码（app/rules_impl.py、app/matcher.py）');
  // 节点模型绑定（app/models.py NODE_MODEL 的 key 为 general/discriminative/embedding/rules）
  const MODEL_KEYS = new Set(KEYS);
  for (let i = 1; i <= 19; i++) {
    const n = nodeById[`S${i}`];
    assert.ok(Array.isArray(n.models), `S${i} models 数组`);
    for (const m of n.models) assert.ok(MODEL_KEYS.has(m), `S${i} 模型 ${m} 是合法 key`);
  }
  assert.deepEqual(nodeById.S17.models, [], 'S17 零模型');
  assert.ok(nodeById.S5.models.includes('rules'), 'S5（业务对象匹配）走确定性规则引擎');
  assert.equal(nodeById.S9.models.length, 2, 'S9 是模型用量最大的节点（2 个模型）');
});

test('知识 42 项 KN-01..KN-42：id 大写、标题、来源路径', () => {
  const expected = Array.from({ length: 42 }, (_, i) => `KN-${String(i + 1).padStart(2, '0')}`);
  assert.deepEqual(byKind('knowledge').map((r) => r.id), expected);
  for (const id of expected) {
    const k = byId(id);
    assert.ok(k.title, `${id} 标题`);
    // V6：源仓库知识 YAML（knowledge/kn-NN.yaml）与 Excel 新增条目（catalog/KN-NN.md）并存
    assert.match(k.sourcePath, /^(knowledge\/kn-\d{2}\.yaml|catalog\/KN-\d{2}\.md)$/, `${id} sourcePath`);
    assert.match(k.docHash, HEX24, `${id} docHash`);
    assert.ok(Array.isArray(k.tags), `${id} tags 数组`);
  }
});

test('模板 21 项：TP-01..TP-20 + TP-XLSX，作为节点产出的格式契约', () => {
  const tpls = byKind('template');
  assert.equal(tpls.length, 21);
  assert.deepEqual(
    tpls.map((r) => r.id).sort(),
    [...Array.from({ length: 20 }, (_, i) => `TP-${String(i + 1).padStart(2, '0')}`), 'TP-XLSX'].sort(),
  );
  for (const t of tpls) {
    assert.ok(t.label || t.title, `${t.id} 有展示名`);
    assert.ok(t.sourcePath, `${t.id} 有来源路径`);
  }
  // 节点按模板挂产出：每个节点的 templates 必须是合法 TP 编号
  for (const n of registry.nodes) {
    assert.ok(Array.isArray(n.templates), `${n.id} templates 数组`);
    for (const t of n.templates) assert.ok(TPSet.has(t), `${n.id} 模板 ${t} 可解析`);
  }
  // 19 个节点里 15 个挂了产出模板，S8/S14/S15/S17 四个门位节点不产出单据
  const bound = registry.nodes.filter((n) => n.templates.length);
  assert.equal(bound.length, 15, '挂产出模板的节点数');
  const unbound = registry.nodes.filter((n) => !n.templates.length).map((n) => n.id);
  assert.deepEqual(unbound, ['S8', 'S14', 'S15', 'S17']);
});

test('规范 / 配置 两类已清退：不进底库、不留引用', () => {
  for (const kind of RETIRED_KINDS) {
    assert.deepEqual(byKind(kind), [], `${kind} 已清退`);
    assert.ok(!registry.kinds[kind], `kinds 表无 ${kind}`);
    assert.equal(registry.meta.counts[kind], undefined, `counts 无 ${kind}`);
  }
  assert.equal(byId('conv-gates'), undefined, '规范条目不再可解析');
  assert.equal(byId('cfg-model-env'), undefined, '配置条目不再可解析');
  for (const r of registry.resources) {
    for (const ref of r.refs || []) {
      assert.ok(!/^TP-\d{1,2}$/.test(ref), `${r.kind}:${r.id} 的 TP 引用须走 templates 字段`);
    }
  }
});

test('助理 4 项：Excel 权威 CM-ASSISTANT + 3 个遗留助理', () => {
  const assts = byKind('assistant');
  assert.equal(assts.length, 4);
  assert.deepEqual(
    assts.map((a) => a.id).sort(),
    ['CM-ASSISTANT', 'asst-control-plane', 'asst-execution-plane', 'asst-mount-agent'].sort(),
  );
  const labels = assts.map((a) => a.label);
  assert.ok(labels.includes('业务数据目录挂载助理'));
  assert.ok(labels.includes('业务数据目录挂载智能体'));
  assert.ok(labels.includes('控制面智能体'));
  assert.ok(labels.includes('执行面智能体'));
  for (const a of assts) {
    assert.equal(a.category, '业务数据目录', `${a.id} 类别`);
    assert.ok(a.role || a.description, `${a.id} 有角色说明`);
    assert.ok(Array.isArray(a.layers) && a.layers.length > 0, `${a.id} 有层位`);
  }
  // Excel 口径助理不绑死具体模型名（槽位由节点侧决定）
  assert.equal(byId('CM-ASSISTANT').model, '', 'CM-ASSISTANT 模型由槽位决定，不写死');
  // 遗留助理沿用源仓库的具体模型
  assert.equal(byId('asst-mount-agent').model, 'deepseek-v4.1-flash-1017');
});

test('命令 6 项：4 条用户触发词 + 2 条系统事件', () => {
  const cmds = byKind('command');
  assert.equal(cmds.length, 6);
  const userCmds = cmds.filter((c) => c.id.startsWith('cmd-'));
  const evts = cmds.filter((c) => c.id.startsWith('evt-'));
  assert.equal(userCmds.length, 4);
  assert.equal(evts.length, 2);
  for (const c of userCmds) {
    assert.equal(c.handler, 'chain-mount-pipeline');
    assert.ok(flowSet.has(c.handler), 'handler 指向真实任务');
    assert.ok(c.trigger, `${c.id} 有触发词`);
  }
  const evtById = Object.fromEntries(evts.map((e) => [e.id, e]));
  assert.equal(evtById['evt-inbox-enqueue'].handler, 'TL-15');
  assert.equal(evtById['evt-timer-due'].handler, 'TL-16');
});



test('三层工具白名单：入口/控制/执行与 terms.py LAYER_ALLOWED 一致', () => {
  const L = registry.layers;
  assert.deepEqual(L.entry.items, ['TL-15', 'TL-16']);
  assert.deepEqual(L.control.items, ['TL-01', 'TL-02', 'TL-03', 'TL-04', 'TL-13', 'TL-15', 'TL-16']);
  const exec = L.execution.items.filter((t) => t.startsWith('TL-'));
  assert.deepEqual(
    exec,
    ['TL-05', 'TL-06', 'TL-07', 'TL-08', 'TL-09', 'TL-10', 'TL-11', 'TL-12', 'TL-17'],
  );
  const extras = L.execution.items.filter((t) => !t.startsWith('TL-'));
  assert.deepEqual(extras, [], '执行层仅 TL 白名单，cm-cli 不列入');
  for (const [name, lyr] of Object.entries(L)) {
    assert.equal(lyr.label, name === 'entry' ? '入口层' : name === 'control' ? '控制层' : '执行层');
    for (const it of lyr.items) {
      assert.ok(toolSet.has(it), `${name} 层位项 ${it} 是工具`);
    }
  }
});

test('未解析引用：只包括源仓库旧编号残留，且反指正确', () => {
  const unresolved = registry.meta.unresolvedRefs;
  assert.ok(Array.isArray(unresolved));
  assert.ok(unresolved.length >= 8, `unresolved 至少 8 条，实际 ${unresolved.length}`);
  for (const u of unresolved) {
    assert.ok(['knowledge', 'skill'].includes(u.kind), `unresolved 类型: ${u.ref}`);
    assert.ok(!skillSet.has(u.ref) && !KNSet.has(u.ref) && !TPSet.has(u.ref), `${u.ref} 确未解析`);
    assert.ok(u.usedBy.length > 0, `${u.ref} 有引用方`);
  }
  const byRef = Object.fromEntries(unresolved.map((u) => [u.ref, u]));
  // V6：源仓库原本缺的 KN-21/24/25/26 已由 Excel 补齐，底库能解析，不再是未解析项
  for (const id of ['KN-21', 'KN-24', 'KN-25', 'KN-26']) {
    assert.ok(KNSet.has(id), `${id} 已由 Excel 补齐并可解析`);
    assert.equal(byRef[id], undefined, `${id} 不再出现在未解析表`);
  }
  // 旧编号技能名引用（重编号前的 sk-04..sk-13 旧名）仍在未解析表里
  assert.ok(byRef['sk-04-object-entity-matching'], '旧名 sk-04-object-entity-matching 在表中');
  assert.ok(byRef['sk-13-retrospect-knowledge'], '旧名 sk-13-retrospect-knowledge 在表中');
  const ids = unresolved.map((u) => u.ref);
  assert.equal(new Set(ids).size, ids.length, '未解析引用条目唯一');
});

test('任务库数据结构与 registry 自洽（重复导入一致性由 --check 模式保证）', () => {
  // 每个资源都能按其 kind 的展示需要找到 label/title/name 之一
  for (const r of registry.resources) {
    const name = r.label || r.title || r.name;
    assert.ok(name, `${r.kind}:${r.id} 有展示名`);
  }
  // 门之间 docHash 同源一致性（规范已清退）
  assert.equal(registry.gates[0].docHash, registry.gates[3].docHash);
});