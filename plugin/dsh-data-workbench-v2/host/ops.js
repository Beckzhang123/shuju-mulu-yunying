/**
 * Domain operations the agent tools call. Each op takes the mutable domain
 * (the same shape the iframe posts) and returns a small JSON-friendly result
 * with a human summary so the model can narrate what it changed.
 */
const LIB_LABEL = { skills: '技能', knowledge: '知识', tools: '工具', models: '模型' };
const LIB_PREFIX = { skills: 'sk-', knowledge: 'KN-', tools: 'TL-', models: 'SLOT-' };
const GATE_LABEL = { single: '单签', dual: '双签', manual: '人工执行' };

function nodesOf(domain) {
  const out = [];
  for (const group of domain.workflow || []) {
    for (const node of group.nodes || []) out.push({ group, node });
  }
  return out;
}

function isGate(node) {
  return !!(node.gate && node.gate.type && node.gate.type !== 'manual');
}

export function flowSummary(domain) {
  const all = nodesOf(domain);
  const nodes = all.map((x) => x.node);
  const resources = nodes.reduce((sum, n) => sum + (n.resources ? n.resources.length : 0), 0);
  return {
    templateId: domain.templateId,
    templateName: (domain.meta && domain.meta.templateName) || domain.templateId,
    groups: (domain.workflow || []).length,
    nodes: nodes.length,
    gates: nodes.filter(isGate).length,
    manual: nodes.filter((n) => n.gate && n.gate.type === 'manual').length,
    matched: nodes.filter((n) => n.resources && n.resources.length).length,
    resources,
    published: !!domain.published,
    publishedAuto: domain.publishedAuto || null,
    automations: (domain.automations || []).length,
    assistants: (domain.assistants || []).length
  };
}

export function statusText(domain) {
  const s = flowSummary(domain);
  const auto = domain.publishedAuto ? `；已发布为自动化 ${domain.publishedAuto}` : '；尚未发布';
  return `流程「${s.templateName}」：${s.groups} 个 L5 · ${s.nodes} 个节点 · ${s.gates} 道人工门（含人工执行 ${s.manual}）· 已配资源 ${s.matched}/${s.nodes} 个节点、共 ${s.resources} 项${auto}。`;
}

export function listNodes(domain) {
  return nodesOf(domain).map(({ group, node }) => ({
    id: node.id,
    name: node.name,
    group: group.id + ' ' + group.name,
    gate: node.gate ? GATE_LABEL[node.gate.type] || node.gate.type : null,
    resources: (node.resources || []).map((r) => (LIB_LABEL[r.kind] || r.kind) + ':' + (r.name || r.id)),
    core: node.core || '',
    outputs: node.outputs || ''
  }));
}

export function resolveNode(domain, ref) {
  const rows = nodesOf(domain);
  if (!ref) return null;
  const key = String(ref).trim();
  const byId = rows.find((x) => x.node.id === key);
  if (byId) return byId;
  const lower = key.toLowerCase();
  const byName = rows.find((x) => (x.node.name || '').includes(key));
  if (byName) return byName;
  const byLoose = rows.find((x) => (x.node.name || '').toLowerCase().includes(lower) || key.includes(x.node.name || ''));
  return byLoose || null;
}

export function getNode(domain, ref) {
  const hit = resolveNode(domain, ref);
  if (!hit) return { ok: false, summary: `没有找到节点「${ref}」，可用 wb_list_nodes 查看节点清单。` };
  return { ok: true, summary: `${hit.node.id} ${hit.node.name}（${hit.group.name}）`, node: { ...hit.node, group: hit.group.id + ' ' + hit.group.name } };
}

export function updateNode(domain, args) {
  const hit = resolveNode(domain, args.nodeId || args.id || args.name);
  if (!hit) return { ok: false, summary: `没有找到节点「${args.nodeId || args.id || args.name}」` };
  const node = hit.node;
  const changed = [];
  if (typeof args.name === 'string' && args.name.trim() && args.name.trim() !== node.name) {
    node.name = args.name.trim().slice(0, 24);
    changed.push('名称');
  }
  if (typeof args.core === 'string' && args.core.trim()) { node.core = args.core.trim(); changed.push('核心动作'); }
  if (typeof args.outputs === 'string' && args.outputs.trim()) { node.outputs = args.outputs.trim(); changed.push('交付物'); }
  if (typeof args.gateType === 'string') {
    const t = args.gateType;
    if (t === 'none' || t === '') node.gate = null;
    else if (['single', 'dual', 'manual'].includes(t)) node.gate = { type: t, label: GATE_LABEL[t] };
    changed.push('人工门');
  }
  return {
    ok: true,
    summary: changed.length ? `已更新节点 ${node.id}「${node.name}」：${changed.join('、')}。` : '没有需要更新的字段。',
    node: { id: node.id, name: node.name, core: node.core, outputs: node.outputs, gate: node.gate }
  };
}

function nextNodeId(domain) {
  const nums = nodesOf(domain)
    .map((x) => parseInt(String(x.node.id).replace(/\D/g, ''), 10))
    .filter((n) => !Number.isNaN(n));
  return 'S' + (Math.max(0, ...nums) + 1);
}

export function addNode(domain, args) {
  if (!args.name || !String(args.name).trim()) return { ok: false, summary: '新增节点需要 name（节点名称）。' };
  const groups = domain.workflow || [];
  if (!groups.length) return { ok: false, summary: '当前工作流没有 L5 分组。' };
  let target = null;
  let afterIdx = null;
  if (args.afterNodeId || args.after) {
    const hit = resolveNode(domain, args.afterNodeId || args.after);
    if (hit) {
      target = hit.group;
      afterIdx = target.nodes.findIndex((n) => n.id === hit.node.id);
    }
  }
  if (!target) {
    if (typeof args.groupId === 'string') target = groups.find((g) => g.id === args.groupId) || null;
    else if (typeof args.groupIndex === 'number') target = groups[args.groupIndex] || null;
    else target = groups[0];
  }
  if (!target) return { ok: false, summary: '没有找到目标 L5 分组，可用 wb_status 查看分组。' };
  const gateType = args.gateType && ['single', 'dual', 'manual'].includes(args.gateType) ? args.gateType : null;
  const node = {
    id: nextNodeId(domain),
    name: String(args.name).trim().slice(0, 24),
    core: args.core || '待补充：该节点的核心动作。',
    outputs: args.outputs || '待补充',
    gate: gateType ? { type: gateType, label: GATE_LABEL[gateType] } : null,
    binding: {},
    resources: [],
    matched: false
  };
  if (afterIdx != null) target.nodes.splice(afterIdx + 1, 0, node);
  else target.nodes.push(node);
  return { ok: true, summary: `已在「${target.id} ${target.name}」${afterIdx != null ? '插入' : '末尾新增'}节点 ${node.id}「${node.name}」（资源未配置）。`, node: { id: node.id, name: node.name, group: target.id + ' ' + target.name } };
}

export function deleteNode(domain, args) {
  const hit = resolveNode(domain, args.nodeId || args.id || args.name);
  if (!hit) return { ok: false, summary: `没有找到节点「${args.nodeId || args.id || args.name}」` };
  hit.group.nodes = hit.group.nodes.filter((n) => n.id !== hit.node.id);
  return { ok: true, summary: `已删除节点 ${hit.node.id}「${hit.node.name}」，当前共 ${nodesOf(domain).length} 个节点。` };
}

function lookup(domain, kind, id) {
  const list = (domain.resources && domain.resources[kind]) || [];
  const found = list.find((r) => r.id === id);
  if (found) return { kind, id: found.id, name: found.name || found.id };
  return null;
}

export function attachResources(domain, args) {
  const hit = resolveNode(domain, args.nodeId || args.id);
  if (!hit) return { ok: false, summary: `没有找到节点「${args.nodeId || args.id}」` };
  const wanted = Array.isArray(args.resources) ? args.resources : [];
  if (!wanted.length) return { ok: false, summary: '请用 resources:[{kind,id}] 给出要挂载的资源，例如 [{"kind":"skills","id":"sk-01"}]。' };
  const node = hit.node;
  node.resources = node.resources || [];
  const added = [];
  const missing = [];
  for (const item of wanted) {
    const kind = item.kind || item.lib;
    const id = item.id || item.resourceId;
    if (!LIB_LABEL[kind]) { missing.push(`${kind}:${id}`); continue; }
    const res = lookup(domain, kind, id);
    if (!res) { missing.push(id); continue; }
    if (node.resources.some((r) => r.kind === kind && r.id === id)) continue;
    node.resources.push(res);
    added.push(`${LIB_LABEL[kind]}:${res.name}`);
  }
  node.matched = node.resources.length > 0;
  const total = nodesOf(domain).filter((x) => x.node.resources && x.node.resources.length).length;
  return {
    ok: true,
    summary: `节点 ${node.id}「${node.name}」已挂载 ${added.length} 项资源${missing.length ? `；未找到：${missing.join('、')}` : ''}。当前全流程 ${total}/${nodesOf(domain).length} 个节点已配资源。`,
    node: { id: node.id, name: node.name, resources: node.resources.map((r) => (LIB_LABEL[r.kind] || r.kind) + ':' + r.name) }
  };
}

function keywordsOf(node) {
  const text = (node.name || '') + ' ' + (node.core || '');
  const out = new Set();
  for (const token of text.split(/[^\u4e00-\u9fa5A-Za-z0-9]+/)) {
    if (token.length >= 2) out.add(token);
  }
  return out;
}

function pickByKeyword(domain, kind, node, limit) {
  const pool = (domain.resources && domain.resources[kind]) || [];
  const words = Array.from(keywordsOf(node));
  const scored = pool.map((res) => {
    const hay = (res.name || '') + ' ' + (res.desc || '') + ' ' + (res.type || '');
    let score = 0;
    for (const w of words) if (hay.includes(w)) score += w.length;
    return { res, score };
  }).filter((x) => x.score > 0).sort((a, b) => b.score - a.score);
  return scored.slice(0, limit).map((x) => ({ kind, id: x.res.id }));
}

export function autoMatch(domain, args) {
  const all = nodesOf(domain);
  const scope = args && (args.nodeId || args.id) ? [resolveNode(domain, args.nodeId || args.id)].filter(Boolean) : all;
  let touched = 0;
  let total = 0;
  for (const { node } of scope) {
    const out = [];
    const b = node.binding || {};
    if (b.skill) out.push({ kind: 'skills', id: b.skill });
    (b.knowledge || []).forEach((id) => out.push({ kind: 'knowledge', id }));
    (b.tools || []).forEach((id) => out.push({ kind: 'tools', id }));
    if (b.model) out.push({ kind: 'models', id: b.model });
    if (!out.length) {
      out.push(...pickByKeyword(domain, 'skills', node, 1));
      out.push(...pickByKeyword(domain, 'knowledge', node, 3));
      out.push(...pickByKeyword(domain, 'tools', node, 2));
      out.push(...pickByKeyword(domain, 'models', node, 1));
    }
    node.resources = out.map((item) => lookup(domain, item.kind, item.id)).filter(Boolean);
    node.matched = node.resources.length > 0;
    total += node.resources.length;
  }
  domain.matched = nodesOf(domain).every((x) => x.node.resources && x.node.resources.length);
  touched = scope.length;
  return { ok: true, summary: `已自动编排 ${touched} 个节点，共绑定 ${total} 项资源；全流程配置完成度 ${nodesOf(domain).filter((x) => x.node.resources && x.node.resources.length).length}/${all.length}。` };
}

function pad(n, width) { return String(n).padStart(width, '0'); }

export function publishFlow(domain, args) {
  if (!(domain.meta && domain.meta.nodes)) return { ok: false, summary: '工作台元数据缺失，请先在面板里刷新一次。' };
  const s = flowSummary(domain);
  const picked = args.frequency || '每周一';
  const time = args.time || '09:00';
  const freq = picked === 'manual' ? '手动触发' : `${picked} ${time}`;
  const next = picked === 'manual' ? '—'
    : picked === '每天' ? `明天 ${time}`
    : picked === '每周一' ? `下周一 ${time}`
    : `下月 1 日 ${time}`;
  const name = (args.name && String(args.name).trim()) || `${s.templateName} · 自动化批次`;
  const today = new Date();
  const createdAt = `${today.getFullYear()}-${pad(today.getMonth() + 1, 2)}-${pad(today.getDate(), 2)}`;
  const auto = {
    id: 'A-' + pad((domain.automations || []).length + 1, 3),
    name,
    source: s.templateName + '（任务）',
    templateId: domain.templateId,
    freq,
    status: '运行中',
    lastRun: '尚未运行',
    lastStatus: '待运行',
    success: '—',
    next,
    nodes: `${s.nodes} 个节点 · ${s.resources} 项资源`,
    createdAt,
    runs: [],
    notify: args.notify || '飞书卡片',
    published: true
  };
  domain.automations = domain.automations || [];
  domain.automations.unshift(auto);
  domain.published = true;
  domain.publishedAuto = auto.id;
  return { ok: true, summary: `已发布为自动化任务 ${auto.id}「${name}」：${freq}，通知 ${auto.notify}，锁定 ${s.groups} 个 L5 / ${s.nodes} 个节点 / ${s.gates} 道人工门。`, auto };
}

export function automationAction(domain, args) {
  const list = domain.automations || [];
  const key = String(args.id || args.automationId || args.name || '').trim();
  const auto = list.find((a) => a.id.toLowerCase() === key.toLowerCase())
    || list.find((a) => (a.name || '').includes(key) || key.includes(a.name || ''));
  if (!auto) return { ok: false, summary: `没有找到自动化任务「${key}」，可用 wb_list_automations 查看清单。` };
  const action = args.action;
  if (action === 'start') {
    auto.status = '运行中';
    if (auto.next === '—') auto.next = '按计划待触发';
    return { ok: true, summary: `已启动 ${auto.id}「${auto.name}」，下次运行：${auto.next}。`, automation: auto };
  }
  if (action === 'pause') {
    auto.status = '已暂停';
    auto.next = '—';
    return { ok: true, summary: `已暂停 ${auto.id}「${auto.name}」，下次运行已清空。`, automation: auto };
  }
  if (action === 'run') {
    auto.lastRun = '刚刚';
    auto.lastStatus = '成功';
    if (auto.success === '—') auto.success = '100%';
    auto.runs = auto.runs || [];
    auto.runs.unshift({ time: '刚刚', status: '成功', duration: '模拟 2.6s', nodes: '全部节点', note: '由 AI 助手在演示环境触发' });
    return { ok: true, summary: `已触发 ${auto.id}「${auto.name}」手动运行，台账记录：成功 / 全部节点。`, automation: auto };
  }
  return { ok: false, summary: 'action 只支持 start / pause / run。' };
}

export function listAutomations(domain) {
  return (domain.automations || []).map((a) => ({ id: a.id, name: a.name, status: a.status, freq: a.freq, next: a.next, lastStatus: a.lastStatus, success: a.success }));
}

export function findAssistant(domain, ref) {
  const list = domain.assistants || [];
  const key = String(ref || '').trim();
  return list.find((a) => a.id === key)
    || list.find((a) => a.en === key || (a.name || '').includes(key) || key.includes(a.name || ''))
    || null;
}

export function assistantResources(domain, args) {
  const a = findAssistant(domain, args.assistantId || args.id || args.name);
  if (!a) return { ok: false, summary: `没有找到助理「${args.assistantId || args.id || args.name}」` };
  const addSkills = args.addSkills || args.skills || [];
  const addKnowledge = args.addKnowledge || args.knowledge || [];
  const removeSkills = args.removeSkills || [];
  const removeKnowledge = args.removeKnowledge || [];
  const notes = [];
  for (const id of addSkills) {
    const res = lookup(domain, 'skills', id);
    if (res && !a.skills.includes(id)) { a.skills.push(id); notes.push('+技能 ' + res.name); }
  }
  for (const id of addKnowledge) {
    const res = lookup(domain, 'knowledge', id);
    if (res && !a.knowledge.includes(id)) { a.knowledge.push(id); notes.push('+知识 ' + res.name); }
  }
  if (removeSkills.length) { const before = a.skills.length; a.skills = a.skills.filter((x) => !removeSkills.includes(x)); if (before !== a.skills.length) notes.push('解除技能 ' + removeSkills.join('/')); }
  if (removeKnowledge.length) { const before = a.knowledge.length; a.knowledge = a.knowledge.filter((x) => !removeKnowledge.includes(x)); if (before !== a.knowledge.length) notes.push('解除知识 ' + removeKnowledge.join('/')); }
  return { ok: true, summary: notes.length ? `助理「${a.name}」${notes.join('；')}。当前挂接技能 ${a.skills.length}、知识 ${a.knowledge.length}。` : `助理「${a.name}」没有变化（技能 ${a.skills.length} / 知识 ${a.knowledge.length}）。`, assistant: { id: a.id, name: a.name, skills: a.skills, knowledge: a.knowledge } };
}

export function listResources(domain, args) {
  const lib = args.lib;
  if (!LIB_LABEL[lib]) return { ok: false, summary: 'lib 只支持 skills / knowledge / tools / models。' };
  const q = (args.query || '').trim();
  const rows = (domain.resources[lib] || []).filter((r) => !q || (r.name || '').includes(q) || (r.id || '').includes(q) || (r.desc || '').includes(q));
  return { ok: true, summary: `${LIB_LABEL[lib]}库匹配 ${rows.length} 条${q ? `（关键词「${q}」）` : ''}。`, rows: rows.slice(0, 30).map((r) => ({ id: r.id, name: r.name, type: r.type || r.category || '', desc: r.desc || '' })), total: (domain.resources[lib] || []).length };
}

function nextResourceId(domain, lib) {
  const prefix = LIB_PREFIX[lib];
  let max = 0;
  for (const r of domain.resources[lib] || []) {
    const m = String(r.id || '').match(/(\d+)/);
    if (m) max = Math.max(max, Number(m[1]));
  }
  if (lib === 'skills') return prefix + pad(max + 1, 2) + '-custom';
  if (lib === 'knowledge') return prefix + pad(max + 1, 2);
  if (lib === 'tools') return prefix + pad(max + 1, 2);
  return prefix + (max + 1);
}

export function resourceOp(domain, args) {
  const lib = args.lib;
  if (!LIB_LABEL[lib]) return { ok: false, summary: 'lib 只支持 skills / knowledge / tools / models。' };
  const list = domain.resources[lib] || (domain.resources[lib] = []);
  const op = args.op || 'create';
  if (op === 'create') {
    const name = (args.fields && args.fields.name) || args.name;
    if (!name || !String(name).trim()) return { ok: false, summary: '新增资源需要名称（fields.name）。' };
    const f = args.fields || {};
    const typeKey = lib === 'models' ? 'category' : 'type';
    const item = {
      id: nextResourceId(domain, lib),
      name: String(name).trim().slice(0, 20),
      [typeKey]: f[typeKey] || f.type || '通用',
      desc: f.desc || '由 AI 助手生成的资源条目，待补充详细说明。'
    };
    if (f.en) item.en = f.en;
    if (f.code) item.code = f.code;
    list.unshift(item);
    return { ok: true, summary: `已在${LIB_LABEL[lib]}库新增 ${item.id}「${item.name}」（${item[typeKey]}）。`, item, total: list.length };
  }
  const id = args.id || (args.fields && args.fields.id);
  const hit = list.find((r) => r.id === id);
  if (!hit) return { ok: false, summary: `${LIB_LABEL[lib]}库里没有 ${id}。` };
  if (op === 'update') {
    const f = args.fields || {};
    const typeKey = lib === 'models' ? 'category' : 'type';
    if (f.name) hit.name = String(f.name).slice(0, 20);
    if (f[typeKey] || f.type) hit[typeKey] = f[typeKey] || f.type;
    if (f.desc) hit.desc = f.desc;
    return { ok: true, summary: `已更新 ${LIB_LABEL[lib]} ${hit.id}「${hit.name}」。`, item: hit };
  }
  if (op === 'delete') {
    domain.resources[lib] = list.filter((r) => r.id !== id);
    return { ok: true, summary: `已删除 ${LIB_LABEL[lib]} ${id}「${hit.name}」，剩余 ${domain.resources[lib].length} 条。` };
  }
  return { ok: false, summary: 'op 只支持 create / update / delete。' };
}

export function createAiTask(domain, args) {
  const text = (args.text || args.prompt || '').trim();
  if (!text) return { ok: false, summary: '请给出任务描述（text）。' };
  const tpl = pickTemplate(domain, text);
  const name = text.length > 18 ? text.slice(0, 18) : text;
  const item = {
    id: 'AI-' + Date.now(),
    name,
    source: 'AI 从流程库匹配 · ' + (tpl ? tpl.name : '业务数据目录挂载流程'),
    template: tpl ? tpl.id : 'L4-MOUNT',
    groups: tpl ? tpl.groups : 0,
    nodes: tpl ? tpl.nodes : 0,
    tag: 'AI 生成'
  };
  domain.aiTasks = domain.aiTasks || [];
  domain.aiTasks.unshift(item);
  return { ok: true, summary: `已生成 AI 任务「${name}」（来源：${item.source}）。`, task: item };
}

function pickTemplate(domain, text) {
  const templates = (domain.meta && domain.meta.templates) || [];
  let id = 'L4-MOUNT';
  if (/质量|稽核|质检/.test(text)) id = 'L4-DQ';
  else if (/指标|口径/.test(text)) id = 'L4-METRIC';
  return templates.find((t) => t.id === id) || templates[0] || null;
}

export function assistantList(domain) {
  return (domain.assistants || []).map((a) => ({ id: a.id, name: a.name, en: a.en, seat: a.seat, status: a.status, skills: a.skills.length, knowledge: a.knowledge.length }));
}
