'use strict';

/**
 * 工作台引擎（三列编排台）。
 *
 * 定位：完成「智能化工作流搭建」的场所——
 *   · 资源在这里维护（技能 / 知识 / 模板 / 模型 / 工具，底库 + 本地 overlay）；
 *   · 工作流在这里搭建：挑一条任务流做底座，把已有的资源绑到任务节点上，
 *     再用模板约定产出格式、用模型槽位约定每步用什么模型；
 *   · 编排完成后系统自动跑模拟测试，发现问题补足细节，复测通过后
 *     经确认发布为自动化任务，发布物可复用（任务库可再挂）。
 *
 * 三列数据来源：
 *   左 任务流   → 任务库 listFlows()（底库链 + 已入库流程）
 *   中 资源     → 资源库 overlay.effectiveResources()（技能 / 知识 / 模板 / 模型 / 工具）
 *   右 助理     → 助理库 assistantlib.listPublished() + 底库助理
 *
 * 编排模型（一段编排 = plan）：
 *   plan.flowId / plan.flowTitle  选中的任务流
 *   plan.nodes[]                 横向任务节点（来自任务流）
 *   plan.bindings[]              节点 × 资源 / 助理 的绑定
 *   plan.slots[]                 节点 × 模型槽位 的分配（SLOT-1..SLOT-4）
 *   plan.tests[]                 模拟测试记录
 *   plan.status                  draft → composed → testing → ready → published
 *
 * 浏览器用 localStorage；Node 单测用内存后端（__setBackend）。
 */

const registry = require('./registry.cjs');
const overlay = require('./overlay.cjs');
const assistantlib = require('./assistantlib.cjs');
const tasklib = require('./tasklib.cjs');

const WORKBENCH_KEY = 'dgp-workspace/workbench/v1';
const MAX_PLANS = 40;

/** 可绑到节点上的资源类别（模板 V6 回归）。 */
const RESOURCE_KINDS = ['skill', 'knowledge', 'template', 'model', 'tool'];

/* ------------------------------------------------------------------ 存储 - */

function createMemoryBackend() {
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

let fallback = createMemoryBackend();

function detectBackend() {
  try {
    if (typeof localStorage !== 'undefined' && localStorage) return localStorage;
  } catch {
    /* 隐私模式等 */
  }
  return fallback;
}

let backend = detectBackend();
let cache = null;

function __setBackend(next) {
  backend = next || detectBackend();
  cache = null;
}

function readJSON(key, fallbackValue) {
  try {
    const text = backend.getItem(key);
    if (!text) return fallbackValue;
    const parsed = JSON.parse(text);
    return parsed && typeof parsed === 'object' ? parsed : fallbackValue;
  } catch {
    return fallbackValue;
  }
}

function writeJSON(key, value) {
  try {
    backend.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function emptyStore() {
  return { version: 1, plans: {}, published: {} };
}

function store() {
  if (!cache) cache = readJSON(WORKBENCH_KEY, emptyStore());
  if (!cache.plans) cache.plans = {};
  if (!cache.published) cache.published = {};
  return cache;
}

function persist() {
  return writeJSON(WORKBENCH_KEY, store());
}

function nowStamp() {
  return new Date().toISOString();
}

function makeId(prefix) {
  const rand = Math.random().toString(36).slice(2, 8);
  return `${prefix}-${Date.now().toString(36)}-${rand}`;
}

/* ------------------------------------------------------------ 编排模型 - */

/** 空编排：一条空的横向任务节点链。 */
function emptyPlan(name) {
  return {
    id: makeId('plan'),
    name: String(name || '未命名自动化任务'),
    flowId: '',
    flowTitle: '',
    request: '',
    nodes: [],
    bindings: [],
    slots: [],
    tests: [],
    status: 'draft',
    createdAt: nowStamp(),
    updatedAt: nowStamp(),
  };
}

/** 从任务流生成横向节点列表（取自任务库的流程定义）。 */
function nodesOfFlow(flowId) {
  const flow = tasklib.getFlow(flowId);
  if (!flow) return [];
  const out = [];
  for (const group of flow.l5 || []) {
    for (const node of group.nodes || []) {
      out.push({
        id: node.id,
        title: node.title,
        core: node.core || '',
        who: node.who || '自动',
        groupId: group.id,
        groupTitle: group.title,
        gate: node.gate || null,
        outputs: node.outputs || [],
        templates: node.templates || [],
        models: node.models || [],
      });
    }
  }
  return out;
}

/** 新建编排：绑定一个任务流，自动铺出横向节点。 */
function createPlan(input = {}) {
  const plan = emptyPlan(input.name);
  plan.flowId = String(input.flowId || '');
  plan.flowTitle = String(input.flowTitle || '');
  plan.request = String(input.request || '');
  if (plan.flowId) {
    const flow = tasklib.getFlow(plan.flowId);
    if (flow) {
      plan.flowTitle = flow.title;
      plan.nodes = nodesOfFlow(plan.flowId);
    }
  }
  const data = store();
  data.plans[plan.id] = plan;
  if (Object.keys(data.plans).length > MAX_PLANS) {
    const oldest = Object.values(data.plans).sort((a, b) => String(a.createdAt).localeCompare(String(b.createdAt)))[0];
    if (oldest && oldest.id !== plan.id) delete data.plans[oldest.id];
  }
  persist();
  return plan;
}

function getPlan(id) {
  return store().plans[id] || null;
}

function listPlans() {
  return Object.values(store().plans).sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
}

function removePlan(id) {
  const data = store();
  if (!data.plans[id]) return { ok: false, error: '编排不存在' };
  delete data.plans[id];
  persist();
  return { ok: true };
}

function updatePlan(id, patch) {
  const plan = getPlan(id);
  if (!plan) return { ok: false, error: '编排不存在' };
  const next = patch || {};
  if (next.name !== undefined) plan.name = String(next.name);
  if (next.request !== undefined) plan.request = String(next.request);
  if (next.flowId !== undefined && String(next.flowId) !== plan.flowId) {
    plan.flowId = String(next.flowId);
    const flow = tasklib.getFlow(plan.flowId);
    plan.flowTitle = flow ? flow.title : '';
    plan.nodes = nodesOfFlow(plan.flowId);
    plan.bindings = [];
    plan.slots = [];
  }
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan };
}

/* --------------------------------------------------------------- 绑定 - */

function bindingKey(nodeId, kind, id) {
  return `${nodeId}::${kind}::${id}`;
}

function findBinding(plan, nodeId, kind, id) {
  return plan.bindings.find((item) => item.nodeId === nodeId && item.kind === kind && item.id === String(id)) || null;
}

/** 给某个任务节点绑定一个资源（技能/知识/模板/模型/工具）或一个助理。 */
function bind(planId, nodeId, kind, id) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  if (!plan.nodes.some((node) => node.id === nodeId)) return { ok: false, error: '任务节点不存在' };
  const kindSet = RESOURCE_KINDS.concat(['assistant']);
  if (!kindSet.includes(kind)) return { ok: false, error: '资源类别不支持' };
  if (findBinding(plan, nodeId, kind, id)) return { ok: false, error: '已经绑定过了' };
  const binding = { nodeId, kind, id: String(id), at: Date.now() };
  plan.bindings.push(binding);
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan, binding };
}

/** 解绑。 */
function unbind(planId, nodeId, kind, id) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  const index = plan.bindings.findIndex(
    (item) => item.nodeId === nodeId && item.kind === kind && item.id === String(id),
  );
  if (index < 0) return { ok: false, error: '没有这条绑定' };
  plan.bindings.splice(index, 1);
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan };
}

function bindingsOf(plan, nodeId) {
  return plan.bindings.filter((item) => item.nodeId === nodeId);
}

/** 节点 × 资源的矩阵（工作台中列对齐视图）。 */
function resourceMatrix(plan) {
  const rows = plan.nodes.map((node) => ({
    node,
    resources: RESOURCE_KINDS.map((kind) => ({
      kind,
      label: registry.KIND_LABEL[kind] || kind,
      items: bindingsOf(plan, node.id)
        .filter((item) => item.kind === kind)
        .map((item) => {
          const resource = overlay.effectiveGet(`${kind}:${item.id}`);
          return {
            id: item.id,
            label: resource ? resource.label : item.id,
            scope: registry.scopeLabelOf(resource),
            access: registry.accessOf(resource),
            missing: !resource,
          };
        }),
    })),
  }));
  return rows;
}

/** 节点 × 助理的矩阵（工作台右列对齐视图）。 */
function assistantMatrix(plan) {
  return plan.nodes.map((node) => ({
    node,
    assistants: bindingsOf(plan, node.id)
      .filter((item) => item.kind === 'assistant')
      .map((item) => {
        const resource = overlay.effectiveGet(`assistant:${item.id}`);
        return {
          id: item.id,
          label: resource ? resource.label : item.id,
          scope: registry.scopeStateOf(resource),
          access: registry.accessOf(resource),
          duties: (resource && resource.duties) || [],
          missing: !resource,
        };
      }),
  }));
}

/* ------------------------------------------------------- 模型槽位分配 - */

/**
 * 模型槽位：SLOT-1 通用大语言模型 / SLOT-2 判别式小模型 / SLOT-3 确定性规则引擎 /
 * SLOT-4 向量模型。槽位是稳定 id，编排里记「这个节点用哪个槽位」，
 * 具体模型名由槽位自己带（可改）。
 */
function slotOf(plan, nodeId, slotId) {
  return plan.slots.find((item) => item.nodeId === nodeId && item.slot === slotId) || null;
}

function assignSlot(planId, nodeId, slotId) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  if (!plan.nodes.some((node) => node.id === nodeId)) return { ok: false, error: '任务节点不存在' };
  const slot = registry.modelSlots().find((item) => item.id === slotId);
  if (!slot) return { ok: false, error: '模型槽位不存在' };
  const existing = slotOf(plan, nodeId, slotId);
  if (existing) {
    existing.modelName = slot.modelName;
    existing.at = Date.now();
  } else {
    plan.slots.push({ nodeId, slot: slotId, modelName: slot.modelName, at: Date.now() });
  }
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan };
}

function unassignSlot(planId, nodeId, slotId) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  const index = plan.slots.findIndex((item) => item.nodeId === nodeId && item.slot === slotId);
  if (index < 0) return { ok: false, error: '这个节点没有分配该槽位' };
  plan.slots.splice(index, 1);
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan };
}

/** 节点 × 槽位的矩阵。 */
function slotMatrix(plan) {
  const slots = registry.modelSlots();
  return plan.nodes.map((node) => ({
    node,
    slots: slots.map((slot) => {
      const assigned = slotOf(plan, node.id, slot.id);
      return {
        id: slot.id,
        label: slot.label,
        modelName: assigned ? assigned.modelName : '',
        assigned: Boolean(assigned),
      };
    }),
  }));
}

/** 编排里用到的模型（去重，按槽位序）。 */
function modelsInPlan(plan) {
  const out = [];
  for (const slot of registry.modelSlots()) {
    const used = plan.slots.filter((item) => item.slot === slot.id);
    if (used.length) out.push({ ...slot, nodes: used.map((item) => item.nodeId) });
  }
  return out;
}

/* --------------------------------------------------------- 自动编排 - */

/**
 * 自动编排：按任务流节点的实际依赖自动补齐资源与助理。
 * 规则：
 *   1. 节点自身的技能/工具/知识/模型从底库节点定义带出；
 *   2. 节点声明的模板（产出格式契约）直接挂上；
 *   3. 技能正文里点名的工具与知识一并带入；
 *   4. 决策点节点自动挂一个助理（底库助理优先，未匹配则用已发布助理）；
 *   5. 节点声明的模型槽位按 SLOT 语义落到槽位上。
 */
function autoCompose(planId) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  if (!plan.nodes.length) return { ok: false, error: '先选一条任务流' };
  const added = { resources: 0, assistants: 0, slots: 0 };
  const assistants = listAssistants();

  for (const node of plan.nodes) {
    /* 1. 底库节点依赖 */
    for (const resource of registry.nodeResources(node.id)) {
      if (!RESOURCE_KINDS.includes(resource.kind)) continue;
      if (findBinding(plan, node.id, resource.kind, resource.id)) continue;
      plan.bindings.push({ nodeId: node.id, kind: resource.kind, id: resource.id, at: Date.now(), auto: true });
      added.resources += 1;
    }
    /* 2. 节点声明的模板（产出格式契约） */
    for (const templateId of node.templates || []) {
      if (!registry.byId('template', templateId)) continue;
      if (findBinding(plan, node.id, 'template', templateId)) continue;
      plan.bindings.push({ nodeId: node.id, kind: 'template', id: templateId, at: Date.now(), auto: true });
      added.resources += 1;
    }
    /* 3. 技能正文点名的工具 / 知识 */
    for (const resource of registry.nodeResources(node.id)) {
      if (resource.kind !== 'skill') continue;
      const doc = String(resource.doc || '');
      for (const ref of registry.identifiersIn(doc)) {
        if (!['tool', 'knowledge'].includes(ref.kind)) continue;
        if (findBinding(plan, node.id, ref.kind, ref.id)) continue;
        plan.bindings.push({ nodeId: node.id, kind: ref.kind, id: ref.id, at: Date.now(), auto: true });
        added.resources += 1;
      }
    }
    /* 4. 决策点配助理 */
    if (node.gate) {
      const want = node.who.includes('双签') ? 'dual' : 'single';
      const picked = assistants.find((item) => item.tier === want) || assistants[0];
      if (picked && !bindingsOf(plan, node.id).some((item) => item.kind === 'assistant')) {
        plan.bindings.push({ nodeId: node.id, kind: 'assistant', id: picked.id, at: Date.now(), auto: true });
        added.assistants += 1;
      }
    }
    /* 5. 模型槽位 */
    for (const modelId of node.models || []) {
      const slot = registry.modelSlots().find((item) => item.key === modelId || item.resource.modelName === modelId);
      if (!slot) continue;
      if (slotOf(plan, node.id, slot.id)) continue;
      plan.slots.push({ nodeId: node.id, slot: slot.id, modelName: slot.modelName, at: Date.now(), auto: true });
      added.slots += 1;
    }
  }
  plan.status = plan.status === 'draft' ? 'composed' : plan.status;
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan, added };
}

/** 可选助理清单：底库助理 + 助理库已发布助理。 */
function listAssistants() {
  const published = assistantlib.listPublished();
  const out = published.map((item) => ({
    id: item.id,
    label: item.label,
    origin: 'published',
    tier: 'single',
    scope: item.scope || 'unmarked',
    access: registry.accessOf({ scope: item.scope || 'unmarked' }),
    duties: item.duties || [],
  }));
  for (const item of registry.resources('assistant')) {
    out.push({
      id: item.id,
      label: item.label,
      origin: 'catalog',
      tier: item.id === 'CM-ASSISTANT' || item.id === 'asst-mount-agent' ? 'dual' : 'single',
      scope: registry.scopeStateOf(item),
      access: registry.accessOf(item),
      duties: item.duties || (item.role ? [item.role] : []),
    });
  }
  return out;
}

/**
 * 某个类别的可选资源清单（工作台两级选择器用）。
 * access: 'private' 私有（专用 + 未标记） | 'public' 公共（通用）
 */
function resourcePool(kind) {
  const list = overlay
    .effectiveResources(kind)
    .map((item) => ({
      id: item.id,
      label: item.label,
      scope: registry.scopeStateOf(item),
      scopeLabel: registry.scopeLabelOf(item),
      access: registry.accessOf(item),
    }));
  const out = { private: [], public: [] };
  for (const item of list) out[item.access].push(item);
  return out;
}

/** 助理的可选清单，按私有/公共分组。 */
function assistantPool() {
  const out = { private: [], public: [] };
  for (const item of listAssistants()) out[item.access].push(item);
  return out;
}

/** 模型槽位的可选清单，按私有/公共分组（模型层同样走两级选择）。 */
function modelPool() {
  const out = { private: [], public: [] };
  for (const slot of registry.modelSlots()) {
    out[slot.access].push({
      id: slot.id,
      label: slot.label,
      modelName: slot.modelName,
      scope: slot.scope,
      scopeLabel: slot.scopeLabel,
      access: slot.access,
    });
  }
  return out;
}

/* --------------------------------------------------------- 模拟测试 - */

/**
 * 模拟测试：对整条任务流跑一遍检查，逐节点给出问题与建议。
 * 检查项：
 *   1. 节点没有任何资源 → 无法执行；
 *   2. 节点声明的产出为空 → 不可验收；
 *   3. 决策点没有助理 → 无人可签；
 *   4. 双签节点只有单签助理 → 签署不足；
 *   5. 绑定了已下架资源 → 悬空引用；
 *   6. 依赖缺口：技能正文点名的工具/知识未绑定；
 *   7. 产出有格式但没挂模板 → 产出无契约；
 *   8. 节点没分配模型槽位 → 无推理依据。
 */
function simulate(planId) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  const issues = [];
  const assistants = new Map(listAssistants().map((item) => [item.id, item]));

  for (const node of plan.nodes) {
    const bindings = bindingsOf(plan, node.id);
    const resources = bindings.filter((item) => item.kind !== 'assistant');
    const nodeAssistants = bindings.filter((item) => item.kind === 'assistant');
    const templates = bindings.filter((item) => item.kind === 'template');

    if (!resources.length) {
      issues.push({
        nodeId: node.id,
        level: 'error',
        code: 'no-resource',
        message: `${node.id}「${node.title}」没有绑定任何资源，无法执行`,
        fix: '点「自动编排」补齐依赖，或手动为该节点绑定技能/知识/工具',
      });
    }
    if (!node.outputs.length) {
      issues.push({
        nodeId: node.id,
        level: 'warn',
        code: 'no-output',
        message: `${node.id}「${node.title}」没有声明产出物，验收无据`,
        fix: '在任务流里补上产出物，或改用带产出的节点',
      });
    }
    if (node.outputs.length && !templates.length) {
      issues.push({
        nodeId: node.id,
        level: 'warn',
        code: 'no-template',
        message: `${node.id} 有产出物但没挂模板，产出格式无契约`,
        fix: '为该节点绑定一个模板（产出格式契约）',
      });
    }
    if (!plan.slots.some((item) => item.nodeId === node.id)) {
      issues.push({
        nodeId: node.id,
        level: 'warn',
        code: 'no-slot',
        message: `${node.id} 没有分配模型槽位，推理依据未声明`,
        fix: '为该节点分配一个模型槽位（通用大模型 / 小模型 / 规则引擎 / 向量模型）',
      });
    }
    if (node.gate && !nodeAssistants.length) {
      issues.push({
        nodeId: node.id,
        level: 'error',
        code: 'no-assistant',
        message: `${node.id} 是决策点，但没有助理承接签署`,
        fix: '为该节点绑定一个助理',
      });
    }
    if (node.gate && node.who.includes('双签')) {
      const hasDual = nodeAssistants.some((item) => {
        const assistant = assistants.get(item.id);
        return assistant && assistant.tier === 'dual';
      });
      if (!hasDual) {
        issues.push({
          nodeId: node.id,
          level: 'error',
          code: 'dual-sign',
          message: `${node.id} 要求双签，但没有双签助理`,
          fix: '绑定总编排类助理（CM-ASSISTANT）或把节点改为单签',
        });
      }
    }
    for (const binding of bindings) {
      const resource = overlay.effectiveGet(`${binding.kind}:${binding.id}`);
      if (!resource) {
        issues.push({
          nodeId: node.id,
          level: 'error',
          code: 'dangling',
          message: `${node.id} 绑定的${registry.KIND_LABEL[binding.kind] || binding.kind}「${binding.id}」已不存在`,
          fix: '移除该绑定或重新发布对应资源',
        });
        continue;
      }
      if (binding.kind === 'skill') {
        for (const ref of registry.identifiersIn(resource.doc || '')) {
          if (!['tool', 'knowledge'].includes(ref.kind)) continue;
          if (bindings.some((item) => item.kind === ref.kind && item.id === ref.id)) continue;
          issues.push({
            nodeId: node.id,
            level: 'warn',
            code: `gap-${ref.kind}`,
            message: `${node.id} 的技能「${resource.id}」还引用了未绑定的${registry.KIND_LABEL[ref.kind]}「${ref.id}」`,
            fix: `为 ${node.id} 绑定 ${ref.id}`,
          });
        }
      }
    }
  }

  const errors = issues.filter((item) => item.level === 'error');
  const record = {
    id: makeId('test'),
    at: Date.now(),
    nodeCount: plan.nodes.length,
    bindingCount: plan.bindings.length,
    slotCount: plan.slots.length,
    errors: errors.length,
    warnings: issues.length - errors.length,
    issues,
  };
  plan.tests = [record, ...plan.tests].slice(0, 10);
  plan.status = errors.length ? 'testing' : 'ready';
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan, test: record };
}

/**
 * 补足细节：把测试发现的问题按规则自动修（可自动修的部分）。
 *   1. 缺资源 → 调 autoCompose 补齐；
 *   2. 缺助理 → 从助理清单里补一个；
 *   3. 依赖缺口 → 把引用到的工具/知识绑上；
 *   4. 缺模板 → 按节点模板绑定规则补一个；
 *   5. 缺槽位 → 按节点模型语义补一个槽位。
 * 不可自动修的（悬空引用、产出缺失）只提示，需人工在任务流里改。
 */
function repair(planId) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  const latest = plan.tests[0];
  if (!latest) return { ok: false, error: '还没有测试记录' };
  const before = plan.bindings.length;
  const fixed = [];

  for (const issue of latest.issues) {
    if (issue.code === 'no-resource' || issue.code === 'gap-tool' || issue.code === 'gap-knowledge') {
      const auto = autoCompose(planId);
      if (auto.ok) fixed.push(`${issue.nodeId}：补齐依赖资源`);
      continue;
    }
    if (issue.code === 'no-template') {
      const node = plan.nodes.find((item) => item.id === issue.nodeId);
      const templateId = (node && node.templates && node.templates[0]) || defaultTemplateFor(issue.nodeId);
      if (templateId && !findBinding(plan, issue.nodeId, 'template', templateId)) {
        plan.bindings.push({ nodeId: issue.nodeId, kind: 'template', id: templateId, at: Date.now(), auto: true });
        fixed.push(`${issue.nodeId}：补齐模板「${templateId}」`);
      }
      continue;
    }
    if (issue.code === 'no-slot') {
      const node = plan.nodes.find((item) => item.id === issue.nodeId);
      const slot = pickSlotFor(node);
      if (slot && !slotOf(plan, issue.nodeId, slot.id)) {
        plan.slots.push({ nodeId: issue.nodeId, slot: slot.id, modelName: slot.modelName, at: Date.now(), auto: true });
        fixed.push(`${issue.nodeId}：补齐模型槽位「${slot.id} ${slot.label}」`);
      }
      continue;
    }
    if (issue.code === 'no-assistant' || issue.code === 'dual-sign') {
      const assistants = listAssistants();
      const want = issue.code === 'dual-sign' ? 'dual' : 'single';
      const picked = assistants.find((item) => item.tier === want);
      if (picked && !bindingsOf(plan, issue.nodeId).some((item) => item.kind === 'assistant')) {
        plan.bindings.push({ nodeId: issue.nodeId, kind: 'assistant', id: picked.id, at: Date.now(), auto: true });
        fixed.push(`${issue.nodeId}：补齐助理「${picked.label}」`);
      }
    }
  }
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan, fixed, added: plan.bindings.length - before };
}

/**
 * 节点该用哪个槽位：按节点语义判断。
 *   · 规则引擎性质（预检、质检、校验、判定）→ SLOT-3 确定性规则引擎
 *   · 需要语义理解（匹配、分析、生成、撰写）→ SLOT-1 通用大语言模型
 *   · 需要分类/打分的判断 → SLOT-2 判别式小模型
 *   · 需要相似检索 → SLOT-4 向量模型
 */
const SLOT_RULES = [
  [/质检|校验|预检|规则|对账|检查|判定|规范/, 'SLOT-3'],
  [/检索|搜索|相似|匹配/, 'SLOT-4'],
  [/分类|置信|打分|分级/, 'SLOT-2'],
  [/分析|生成|撰写|方案|理解|归纳/, 'SLOT-1'],
];

function pickSlotFor(node) {
  const slots = registry.modelSlots();
  const text = `${(node && node.core) || ''} ${(node && node.title) || ''}`;
  for (const [re, slotId] of SLOT_RULES) {
    if (!re.test(text)) continue;
    const hit = slots.find((item) => item.id === slotId);
    if (hit) return hit;
  }
  return slots[0] || null;
}

/** 节点没有模板时的兜底：按节点编号映射到底库已挂模板的最近节点。 */
function defaultTemplateFor(nodeId) {
  const node = registry.node(nodeId);
  if (node && node.templates && node.templates.length) return node.templates[0];
  return null;
}

/* --------------------------------------------------------- 发布 - */

/**
 * 发布为自动化任务：必须最近一次模拟测试无 error。
 * 发布产物落在工作台 published 区，并同步登记到任务库（作为可复用流程）。
 */
function publish(planId, options = {}) {
  const plan = getPlan(planId);
  if (!plan) return { ok: false, error: '编排不存在' };
  const latest = plan.tests[0];
  if (!latest) return { ok: false, error: '发布前必须先跑模拟测试' };
  if (latest.errors > 0) return { ok: false, error: `模拟测试还有 ${latest.errors} 个错误，先修复再发布` };
  if (!options.confirmed) return { ok: false, error: '发布需要人工确认' };

  const published = {
    id: makeId('auto'),
    planId: plan.id,
    name: String(options.name || plan.name),
    request: plan.request || '',
    flowId: plan.flowId,
    flowTitle: plan.flowTitle,
    nodes: plan.nodes.map((node) => node.id),
    bindings: plan.bindings.slice(),
    slots: plan.slots.slice(),
    models: modelsInPlan(plan),
    status: 'active',
    publishedAt: Date.now(),
    lastTest: latest,
  };
  const data = store();
  data.published[published.id] = published;
  plan.status = 'published';
  plan.publishedId = published.id;
  plan.updatedAt = nowStamp();
  persist();
  return { ok: true, plan, published };
}

function listPublished() {
  return Object.values(store().published).sort((a, b) => (b.publishedAt || 0) - (a.publishedAt || 0));
}

function getPublished(id) {
  return store().published[id] || null;
}

function removePublished(id) {
  const data = store();
  if (!data.published[id]) return { ok: false, error: '自动化任务不存在' };
  delete data.published[id];
  persist();
  return { ok: true };
}

/** 自动化任务的可读摘要（详情面板用）。 */
function publishedSummary(published) {
  const byNode = new Map();
  for (const binding of published.bindings || []) {
    if (!byNode.has(binding.nodeId)) byNode.set(binding.nodeId, []);
    byNode.get(binding.nodeId).push(binding);
  }
  const slotByNode = new Map();
  for (const slot of published.slots || []) {
    if (!slotByNode.has(slot.nodeId)) slotByNode.set(slot.nodeId, []);
    slotByNode.get(slot.nodeId).push(slot);
  }
  return (published.nodes || []).map((nodeId) => {
    const items = byNode.get(nodeId) || [];
    return {
      nodeId,
      resources: items.filter((item) => item.kind !== 'assistant').map((item) => item.id),
      assistants: items.filter((item) => item.kind === 'assistant').map((item) => item.id),
      templates: items.filter((item) => item.kind === 'template').map((item) => item.id),
      slots: (slotByNode.get(nodeId) || []).map((item) => item.slot),
    };
  });
}

/**
 * 导出自动化任务为 JSON 契约（可归档、可回放）。
 */
function contract(published) {
  return {
    schema: 'dgp.automation/v2',
    generatedAt: new Date().toISOString(),
    name: published.name,
    request: published.request || '',
    flowId: published.flowId,
    flowTitle: published.flowTitle,
    nodes: published.nodes,
    bindings: published.bindings,
    slots: published.slots || [],
    models: published.models || [],
    test: {
      errors: published.lastTest ? published.lastTest.errors : null,
      warnings: published.lastTest ? published.lastTest.warnings : null,
    },
  };
}

module.exports = {
  WORKBENCH_KEY,
  RESOURCE_KINDS,
  __setBackend,
  emptyPlan,
  nodesOfFlow,
  createPlan,
  getPlan,
  listPlans,
  removePlan,
  updatePlan,
  bind,
  unbind,
  bindingsOf,
  resourceMatrix,
  assistantMatrix,
  assignSlot,
  unassignSlot,
  slotMatrix,
  modelsInPlan,
  autoCompose,
  listAssistants,
  resourcePool,
  assistantPool,
  modelPool,
  simulate,
  repair,
  publish,
  listPublished,
  getPublished,
  removePublished,
  publishedSummary,
  contract,
};
