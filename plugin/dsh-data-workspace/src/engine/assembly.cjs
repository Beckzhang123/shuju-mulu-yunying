'use strict';

/**
 * 组装蓝图领域逻辑：成员增删、校验（依赖完备性 + 红线）、预置模板、契约导回。
 * 存储与蓝图 CRUD 在 overlay.cjs；本文件只管「蓝图内容怎么算对」。
 */

const registry = require('./registry.cjs');
const overlay = require('./overlay.cjs');

const SLOTS = ['assistants', 'skills', 'flows', 'nodes', 'tools', 'knowledge', 'commands'];

const SLOT_KIND = {
  assistants: 'assistant',
  skills: 'skill',
  flows: 'flow',
  nodes: 'node',
  tools: 'tool',
  knowledge: 'knowledge',
  commands: 'command',
};

const SLOT_LABEL = {
  assistants: '助理',
  skills: '技能',
  flows: '流程',
  nodes: '任务节点',
  tools: '工具',
  knowledge: '知识',
  commands: '命令',
};

const MODEL_ROLES = [
  { key: 'general', label: '主模型（通用大模型）', env: 'CM_LLM_GENERAL' },
  { key: 'small', label: '判别小模型', env: 'CM_LLM_SMALL' },
  { key: 'embed', label: '向量模型', env: 'CM_LLM_EMBED' },
];

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function empty(name) {
  return overlay.emptyAssembly(name || '未命名智能体');
}

/** 把一个标识解析成画布成员：{slot,id,key,label,resource} 或 null。 */
function resolveMember(slot, idOrKey) {
  const text = String(idOrKey || '').trim();
  if (!text) return null;
  const kind = SLOT_KIND[slot];
  let hit = null;
  if (kind && kind !== 'node') {
    hit = registry.resolveAny(`${kind}:${text}`) || registry.resolveAny(text);
    if (hit && hit.kind !== kind) hit = null;
    /* 已发布助理等本机新增资源不在底库，回落到 overlay 生效视图 */
    if (!hit) {
      const local = overlay.effectiveGet(`${kind}:${text}`);
      if (local && local.kind === kind) hit = local;
    }
  }
  if (!hit && kind === 'node') {
    const node = registry.node(text);
    if (node) return { slot, id: node.id, key: `node:${node.id}`, label: node.label, resource: node };
    return null;
  }
  if (!hit) return null;
  return { slot, id: hit.id, key: registry.keyOf(hit), label: hit.label || hit.title || hit.id, resource: hit };
}

function add(assembly, slot, idOrKey) {
  if (!SLOTS.includes(slot)) return { ok: false, error: '未知槽位' };
  const member = resolveMember(slot, idOrKey);
  if (!member) return { ok: false, error: '资源不存在' };
  const list = assembly[slot] || (assembly[slot] = []);
  if (list.includes(member.id)) return { ok: false, error: '已经在画布里了' };
  list.push(member.id);
  return { ok: true, member };
}

function removeMember(assembly, slot, id) {
  const list = assembly[slot];
  if (!Array.isArray(list)) return { ok: false, error: '未知槽位' };
  const at = list.indexOf(String(id));
  if (at < 0) return { ok: false, error: '不在画布里' };
  list.splice(at, 1);
  return { ok: true };
}

function has(assembly, slot, id) {
  return Array.isArray(assembly[slot]) && assembly[slot].includes(String(id));
}

function members(assembly) {
  const out = [];
  for (const slot of SLOTS) {
    for (const id of assembly[slot] || []) {
      const member = resolveMember(slot, id);
      if (member) out.push(member);
    }
  }
  return out;
}

function counts(assembly) {
  const map = {};
  for (const slot of SLOTS) map[slot] = (assembly[slot] || []).length;
  return map;
}

/** 全部成员引用的资源标识（用于依赖分析）。 */
function referencedIds(assembly) {
  const ids = new Map();
  for (const member of members(assembly)) {
    if (member.slot === 'nodes') {
      for (const resource of registry.nodeResources(member.id)) {
        ids.set(registry.keyOf(resource), resource);
      }
      continue;
    }
    ids.set(member.key, member.resource);
    const doc = String(member.resource.doc || '');
    for (const ref of registry.identifiersIn(doc)) {
      if (ref.kind === 'tool' || ref.kind === 'knowledge' || ref.kind === 'template') {
        if (!ids.has(ref.key)) {
          const hit = registry.get(ref.key);
          if (hit) ids.set(ref.key, hit);
        }
      }
    }
  }
  return ids;
}

const CARD_PATTERN = /(card|receipt|outbox|出卡|回执|发卡)/i;

/**
 * 校验蓝图。
 * errors 阻断导出；warnings 只提示。
 */
function validate(assembly) {
  const errors = [];
  const warnings = [];
  if (!assembly) return { ok: false, errors: [{ code: 'missing', message: '蓝图不存在' }], warnings: [] };
  const name = String(assembly.name || '').trim();
  if (!name) errors.push({ code: 'name', message: '蓝图名称不能为空' });
  if (name.length > 80) errors.push({ code: 'name', message: '蓝图名称不能超过 80 字' });

  const list = members(assembly);
  if (!list.length) errors.push({ code: 'empty', message: '画布还是空的，先从货架加入资源' });

  const missing = [];
  for (const slot of SLOTS) {
    for (const id of assembly[slot] || []) {
      if (!resolveMember(slot, id)) missing.push(`${SLOT_LABEL[slot]} ${id}`);
    }
  }
  if (missing.length) {
    errors.push({ code: 'missing-member', message: `画布里有 ${missing.length} 个成员已不存在：${missing.slice(0, 5).join('、')}` });
  }

  const have = new Set(list.map((m) => m.key));
  for (const slot of ['tools', 'knowledge', 'assistants', 'commands']) {
    for (const id of assembly[slot] || []) {
      const member = resolveMember(slot, id);
      if (member) have.add(member.key);
    }
  }

  /* 红线 1：执行层工具混入出卡能力 */
  for (const id of assembly.tools || []) {
    const tool = registry.get(`tool:${id}`);
    if (!tool) continue;
    const execution = (tool.layers || []).includes('execution');
    if (execution && CARD_PATTERN.test(`${tool.fn || ''} ${tool.label || ''} ${tool.description || ''}`)) {
      errors.push({ code: 'redline-card', message: `执行层工具 ${tool.id} 带出卡能力，违反「执行层禁出卡」` });
    }
  }

  /* 红线 2：S17 双签口径不能丢 */
  const nodes = assembly.nodes || [];
  const discipline = assembly.discipline || {};
  const dual = discipline.dualSign || [];
  if (nodes.includes('S17') && !dual.includes('S17')) {
    errors.push({ code: 'redline-dual', message: '画布含 S17 上线发布，但纪律里没有双签（S17 永不自动）' });
  }
  if (discipline.gates4 && nodes.includes('S17') && Array.isArray(discipline.autoNever) && !discipline.autoNever.includes('S17')) {
    warnings.push({ code: 'dual', message: 'S17 应同时写进「永不自动」清单' });
  }

  /* 依赖完备性：技能/节点引用的工具、知识是否在画布 */
  const gaps = new Map();
  for (const member of list) {
    if (member.slot !== 'skills' && member.slot !== 'nodes') continue;
    const refs =
      member.slot === 'nodes'
        ? registry.nodeResources(member.id).map((r) => ({ kind: r.kind, id: r.id, key: registry.keyOf(r) }))
        : registry.identifiersIn(member.resource.doc || '').filter((r) => ['tool', 'knowledge', 'template'].includes(r.kind));
    for (const ref of refs) {
      if (!['tool', 'knowledge'].includes(ref.kind)) continue;
      if (have.has(ref.key)) continue;
      const bucket = gaps.get(ref.kind) || new Set();
      bucket.add(ref.id);
      gaps.set(ref.kind, bucket);
    }
  }
  for (const [kind, ids] of gaps) {
    warnings.push({
      code: `gap-${kind}`,
      message: `画布成员还引用了 ${ids.size} 个${registry.KIND_LABEL[kind] || kind}未加入：${Array.from(ids).slice(0, 6).join('、')}${ids.size > 6 ? '…' : ''}`,
    });
  }

  if (!String(assembly.persona || '').trim()) warnings.push({ code: 'persona', message: '人设还是空的，导出时会退化成一句简介' });
  for (const role of MODEL_ROLES) {
    if (!(assembly.models || {})[role.key]) warnings.push({ code: `model-${role.key}`, message: `${role.label}没有绑定` });
  }
  if (discipline.dualSign && discipline.dualSign.length && !nodes.includes('S17') && !(assembly.flows || []).length) {
    warnings.push({ code: 'dual-unused', message: '设了双签但画布没有 S17 或任务链' });
  }

  return { ok: errors.length === 0, errors, warnings };
}

/* ------------------------------------------------------------ 预置模板 - */

function idsByPrefix(prefix, kind) {
  return registry
    .resources(kind)
    .filter((r) => String(r.id).startsWith(prefix))
    .map((r) => r.id);
}

function chainMembers(assembly, chainId) {
  const chain = registry.chain(chainId);
  if (!chain) return;
  if (!has(assembly, 'flows', chain.id)) assembly.flows.push(chain.id);
  for (const node of chain.nodes) {
    if (!has(assembly, 'nodes', node.id)) assembly.nodes.push(node.id);
    for (const resource of registry.nodeResources(node.id)) {
      const slot = resource.kind === 'skill' ? 'skills' : resource.kind === 'tool' ? 'tools' : resource.kind === 'knowledge' ? 'knowledge' : resource.kind === 'assistant' ? 'assistants' : null;
      if (!slot) continue;
      if (!has(assembly, slot, resource.id)) assembly[slot].push(resource.id);
    }
  }
  for (const gate of chain.gates || []) {
    if (!(assembly.gates = assembly.gates || []).includes(gate.id)) assembly.gates.push(gate.id);
  }
  addSkillDeps(assembly);
}

/** 把已入画布技能文档里点名的工具/知识补进画布，保证预设开箱即用没有依赖缺口。 */
function addSkillDeps(target) {
  for (const id of (target.skills || []).slice()) {
    const resource = registry.get(`skill:${id}`) || registry.get(`flow:${id}`);
    if (!resource) continue;
    for (const ref of registry.identifiersIn(resource.doc || '')) {
      const slot = ref.kind === 'tool' ? 'tools' : ref.kind === 'knowledge' ? 'knowledge' : null;
      if (slot && !has(target, slot, ref.id)) target[slot].push(ref.id);
    }
  }
}

function presetMount() {
  const a = empty('挂载全流程智能体');
  a.persona =
    '你是业务数据目录挂载智能体的总编排。按《挂载流程》4 个 L5 任务 19 个节点推进：接单定范围 → 补元数据 → 判场景 → 匹配实体对象 → 出方案 → 取决策 → 填清单 → 质检修复 → 验收 → 上线回读 → 复盘。四道门永不跳过，S17 双签，执行层禁出卡。';
  a.summary = '从接单到上线走完整挂载流程，全程可恢复、证据可复算。';
  chainMembers(a, 'chain-mount-pipeline');
  for (const cmd of ['cmd-mount-all', 'cmd-full-run', 'cmd-where-am-i', 'cmd-resume']) if (!has(a, 'commands', cmd)) a.commands.push(cmd);
  for (const id of ['CM-ASSISTANT', 'asst-mount-agent', 'asst-control-plane', 'asst-execution-plane']) {
    if (!has(a, 'assistants', id)) a.assistants.push(id);
  }
  a.models = { general: 'CM_LLM_GENERAL', small: 'CM_LLM_SMALL', embed: 'CM_LLM_EMBED' };
  a.discipline = { gates4: true, dualSign: ['S17'], autoNever: ['S17'], execToolBan: true };
  a.source = 'preset';
  return a;
}

function presetQc() {
  const a = empty('质检修复助手');
  a.persona =
    '你是挂载方案质检助手：只按五条机械规则 + 官方校验查问题，逐条给出证据与修复建议。不为了让规则通过而改判定；修复只做最小改动，重跑质检直至全绿。';
  a.summary = '对导入清单跑五条机械规则与官方校验，定位问题并做最小修复。';
  a.nodes = ['S13', 'S14'];
  a.skills = ['sk-10-rule-qc', 'sk-11-defect-fix'];
  a.tools = ['TL-11', 'TL-17'];
  a.knowledge = ['KN-19', 'KN-20'];
  for (const node of a.nodes) {
    for (const resource of registry.nodeResources(node)) {
      const slot = resource.kind === 'skill' ? 'skills' : resource.kind === 'tool' ? 'tools' : resource.kind === 'knowledge' ? 'knowledge' : null;
      if (slot && !has(a, slot, resource.id)) a[slot].push(resource.id);
    }
  }
  addSkillDeps(a);
  a.models = { general: 'CM_LLM_GENERAL', small: 'CM_LLM_SMALL', embed: null };
  a.discipline = { gates4: true, dualSign: [], autoNever: [], execToolBan: true };
  a.source = 'preset';
  return a;
}

function presetPlan() {
  const a = empty('方案组装助手');
  a.persona =
    '你是挂载方案生成助手：把范围与场景变成可选方案，至少给两个并说清代价；生成 26 列导入清单前先过决策门，拿不到决策就停下等人拍板。';
  a.summary = '实体对象匹配 → 概念模型 → 方案比对 → 决策卡 → 文档生成。';
  chainMembers(a, 'chain-L5-2-plan-build');
  a.models = { general: 'CM_LLM_GENERAL', small: 'CM_LLM_SMALL', embed: null };
  a.discipline = { gates4: true, dualSign: [], autoNever: [], execToolBan: true };
  a.source = 'preset';
  return a;
}

const PRESETS = [
  { id: 'mount', label: '挂载全流程智能体', desc: '整链 19 节点 + 3 助理 + 4 条用户命令，纪律全开', build: presetMount },
  { id: 'qc', label: '质检修复助手', desc: 'S13/S14 + sk-09/sk-10 + TL-11/TL-17，适合先跑通质检', build: presetQc },
  { id: 'plan', label: '方案组装助手', desc: 'L5-2 全段：匹配→概念→方案→决策→清单', build: presetPlan },
];

function preset(id) {
  const found = PRESETS.find((p) => p.id === id);
  return found ? found.build() : null;
}

/* ------------------------------------------------------------ 契约导回 - */

function importContract(text) {
  let data = null;
  try {
    data = typeof text === 'string' ? JSON.parse(text) : text;
  } catch {
    return { ok: false, error: '不是合法的 JSON' };
  }
  if (!data || data.schema !== 'dgp.assembly/v1') return { ok: false, error: '不是组装契约（schema 不匹配）' };
  const src = data.assembly || {};
  const a = empty(src.name || '导入的智能体');
  a.persona = src.persona || '';
  a.summary = src.summary || '';
  a.source = 'imported';
  a.discipline = Object.assign({ gates4: true, dualSign: ['S17'], autoNever: ['S17'], execToolBan: true }, src.discipline || {});
  const slotFor = { assistant: 'assistants', skill: 'skills', flow: 'flows', tool: 'tools', knowledge: 'knowledge', command: 'commands' };
  const skipped = [];
  for (const member of data.members || []) {
    const slot = slotFor[member.kind];
    if (!slot) {
      if (member.kind === 'node') {
        if (!a.nodes.includes(member.id)) a.nodes.push(member.id);
      } else skipped.push(member.id);
      continue;
    }
    const result = add(a, slot, member.id);
    if (!result.ok) skipped.push(member.id);
  }
  for (const model of data.models || []) {
    if (model.role && model.envKey && a.models[model.role] !== model.envKey) a.models[model.role] = model.envKey;
  }
  return { ok: true, assembly: a, skipped };
}

module.exports = {
  SLOTS,
  SLOT_KIND,
  SLOT_LABEL,
  MODEL_ROLES,
  empty,
  resolveMember,
  add,
  removeMember,
  has,
  members,
  counts,
  referencedIds,
  validate,
  PRESETS,
  preset,
  importContract,
};