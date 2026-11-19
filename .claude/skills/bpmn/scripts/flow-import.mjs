// flow-import.mjs — 流程定义(JSON) → 规范泳道 BPMN + Mermaid 双格式
// 并入自 bl 32图生产线（2026-11-18/19）验证过的配方：
//   规范短名 / 四类语义修复 / 阶段自动分箱 / FULL:全文留档 / 分号全角化
//
// 输入 flow JSON 格式（详见 references/flow-import.md）：
//   { code, name, roles: [], activities: [{id, name, role, type, next: []}] }
//   type ∈ start|end|task|decision|approval|system
// 导出函数均可单测；CLI 入口在 bpmn-tool.mjs 的 import-flow 命令。
import { layoutModel, validateModel, lintModel } from './lib.mjs';

const _ASCII = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ';

// ---- 规范短名：切参数段→去Step/编号前缀→去判定前缀→ASCII词边界截断 ----
export function shortName(name, limit = 12, gwLimit = 14) {
  const isGw = limit === gwLimit; // caller passes gw limit via limit arg
  const cap = limit;
  let n = String(name || '').trim();
  for (const sep of ['（', '(', '：', ':', '，', '、', '→', '/', '；', ';']) {
    const i = n.indexOf(sep);
    if (i >= 3 && i < n.length) { n = n.slice(0, i); break; }
  }
  n = n.replace(/Step[\d.\-A-Za-z]*\s*/g, '');
  n = n.replace(/^[A-Z]+\d+\s*/, '');
  if (n.startsWith('判定')) n = n.slice(2);
  n = n.trim().replace(/[。。，、；;]+$/, '');
  if (n.length > cap) n = n.slice(0, cap).replace(new RegExp(`[${_ASCII}]+$`), '').trim();
  return n || String(name || '').slice(0, cap);
}

export function gwName(name) {
  let s = shortName(name, 14);
  if (!/[？?！]$/.test(s)) s += '？';
  return s;
}

// ---- 四类语义修复（返回修复报告；不改原文案——全文进 FULL: documentation） ----
export function applyFixes(model) {
  const acts = {};
  for (const a of model.activities) acts[a.id] = { ...a, next: [...(a.next || [])] };
  // 度表随修复演进重算——插入的网关必须被后续阶段看见（旧表会把新网关误判孤岛）
  const degrees = () => {
    const hasIn = new Set(), hasOut = new Set();
    for (const a of Object.values(acts)) for (const n of a.next || []) { hasOut.add(a.id); hasIn.add(n); }
    return { hasIn, hasOut };
  };
  const fixes = { gateways: [], timers: [], annotations: [], demoted: [], synthStart: null };

  // ① 隐式分裂：非网关节点多后继 → 插显式 XOR 网关
  for (const a of Object.values(acts)) {
    if (!['decision', 'approval'].includes(a.type) && (a.next || []).length > 1) {
      const gid = `GX_${a.id}`;
      acts[gid] = { id: gid, name: `${shortName(a.name)}？`, role: a.role, type: 'decision', next: a.next, inserted: true };
      a.next = [gid];
      fixes.gateways.push({ from: a.id, gateway: gid, branches: acts[gid].next.length });
    }
  }
  // ② 孤岛（无入无出）：→ 文本注释挂靠（同角色文档序最近活动；可 attach 显式指定）
  let { hasIn, hasOut } = degrees();
  for (const a of Object.values(acts)) {
    const isolated = !hasIn.has(a.id) && !hasOut.has(a.id) && a.type !== 'start';
    if (!isolated) continue;
    const target = a.attach && acts[a.attach] ? a.attach
      : (model.activities.find((o) => o.id !== a.id && o.role === a.role && !acts[o.id]?.inserted) || model.activities.find((o) => o.id !== a.id))?.id;
    if (!target) continue;
    fixes.annotations.push({ id: a.id, attach: target, text: `${a.name}（旁挂：由「${shortName(acts[target].name, 16)}」调用）` });
    delete acts[a.id];
    for (const o of Object.values(acts)) o.next = (o.next || []).filter((n) => n !== a.id);
  }
  // ③ 定时入口：无入非 start 任务 → 前置 timerStartEvent（timer 节点自身豁免，保幂等）
  ({ hasIn } = degrees());
  for (const a of Object.values(acts)) {
    if (!hasIn.has(a.id) && !['start', 'timer_start'].includes(a.type) && !fixes.annotations.some((x) => x.id === a.id)) {
      const tid = `TS_${a.id}`;
      acts[tid] = { id: tid, name: `定时触发：${shortName(a.name)}`, role: a.role, type: 'timer_start', next: [a.id], inserted: true };
      fixes.timers.push({ timer: tid, before: a.id });
    }
  }
  // ④ 起点降级：有入边的 start 实为回流误标 → task
  ({ hasIn } = degrees());
  for (const a of Object.values(acts)) {
    if (a.type === 'start' && hasIn.has(a.id)) { a.type = 'task'; fixes.demoted.push(a.id); }
  }
  // ⑤ 起点保障：从全部起点做可达性——不可达的原生活动链（如唯一start被回流降级成环）
  //    由合成入口事件接管（有定时支路也不豁免主链）
  ({ hasIn } = degrees());
  if (Object.keys(acts).length) {
    const reach = new Set();
    const q = Object.values(acts).filter((a) => ['start', 'timer_start'].includes(a.type)).map((a) => a.id);
    q.forEach((id) => reach.add(id));
    while (q.length) {
      const cur = q.shift();
      for (const n of acts[cur]?.next || []) if (acts[n] && !reach.has(n)) { reach.add(n); q.push(n); }
    }
    const orphan = model.activities.find((o) => acts[o.id] && !reach.has(o.id));
    if (orphan) {
      const sid = 'ST_syn';
      acts[sid] = { id: sid, name: `发起：${shortName(model.name || '流程', 8)}`, role: acts[orphan.id]?.role || (model.roles || [])[0] || '', type: 'start', next: [orphan.id], inserted: true };
      fixes.synthStart = [sid, orphan.id];
    }
  }
  const roles = [];
  for (const a of model.activities) { if (a.role && !roles.includes(a.role)) roles.push(a.role); }
  for (const r of model.roles || []) if (!roles.includes(r)) roles.push(r);
  return { ...model, activities: Object.values(acts), roles, fixes };
}

// ---- 阶段自动分箱：BFS最短路深度 → K 分位（K=4，节点<9 取3） ----
export function autoPhases(model) {
  const acts = model.activities;
  const K = acts.length >= 9 ? 4 : 3;
  const names = K === 4 ? ['受理与发起', '执行与流转', '判定与复核', '交付与收尾'] : ['受理与发起', '执行与流转', '交付与收尾'];
  const depth = new Map(acts.map((a) => [a.id, 0]));
  const seen = new Set(acts.filter((a) => a.type === 'start' || a.type === 'timer_start' || !(a.next || []).length === false).map((a) => a.id));
  // 起点=无入或start族
  const hasIn = new Set();
  for (const a of acts) for (const n of a.next || []) hasIn.add(n);
  const queue = acts.filter((a) => !hasIn.has(a.id)).map((a) => a.id);
  queue.forEach((id) => seen.add(id));
  while (queue.length) {
    const cur = queue.shift();
    const node = acts.find((a) => a.id === cur);
    for (const n of node?.next || []) {
      if (acts.some((a) => a.id === n) && !seen.has(n)) { seen.add(n); depth.set(n, (depth.get(cur) || 0) + 1); queue.push(n); }
    }
  }
  let maxd = 0; for (const v of depth.values()) maxd = Math.max(maxd, v);
  const out = new Map();
  for (const a of acts) out.set(a.id, names[Math.min(K - 1, Math.floor((depth.get(a.id) || 0) * K / (maxd + 1)))]);
  return { phaseOf: out, names };
}

// ---- BPMN XML 语义层（短名入 name；全文/阶段入 documentation） ----
const escXml = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export function toBpmnXml(model) {
  const { activities: acts, roles, fixes } = model;
  const { phaseOf } = autoPhases(model);
  const tagOf = (t) => ({ start: 'startEvent', timer_start: 'startEvent', end: 'endEvent', decision: 'exclusiveGateway', approval: 'exclusiveGateway', system: 'serviceTask' }[t] || 'task');
  const flows = [];
  for (const a of acts) for (const n of a.next || []) if (acts.some((x) => x.id === n)) flows.push([a.id, n]);
  const fid = new Map(flows.map(([s, t], i) => [`${s}→${t}`, `SF${i + 1}`]));
  const P = ['<?xml version="1.0" encoding="UTF-8"?>',
    `<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" id="Defs_${escXml(model.code || 'Flow')}" targetNamespace="http://bpmn.io/schema/bpmn">`,
    '  <bpmn:collaboration id="Collab_1">',
    `    <bpmn:participant id="Pool_1" name="${escXml(model.name)}" processRef="Proc_1"/>`,
    '  </bpmn:collaboration>',
    '  <bpmn:process id="Proc_1" isExecutable="false">', '    <bpmn:laneSet id="LS_1">'];
  roles.forEach((r, i) => {
    P.push(`      <bpmn:lane id="Lane_${i}" name="${escXml(r)}">`);
    for (const a of acts) if (a.role === r) P.push(`        <bpmn:flowNodeRef>${a.id}</bpmn:flowNodeRef>`);
    P.push('      </bpmn:lane>');
  });
  P.push('    </bpmn:laneSet>');
  for (const a of acts) {
    const gw = ['decision', 'approval'].includes(a.type);
    P.push(`    <bpmn:${tagOf(a.type)} id="${a.id}" name="${escXml(`${a.id}·${gw ? gwName(a.name) : shortName(a.name)}`)}">`);
    P.push(`      <bpmn:documentation>PHASE:${phaseOf.get(a.id) || ''}</bpmn:documentation>`);
    if (a.name && a.name !== shortName(a.name)) P.push(`      <bpmn:documentation>FULL:${escXml(a.name)}</bpmn:documentation>`);
    if (a.type === 'timer_start') P.push(`      <bpmn:timerEventDefinition id="Td_${a.id}"/>`);
    for (const [s, t] of flows) if (t === a.id) P.push(`      <bpmn:incoming>${fid.get(`${s}→${t}`)}</bpmn:incoming>`);
    for (const n of a.next || []) if (fid.has(`${a.id}→${n}`)) P.push(`      <bpmn:outgoing>${fid.get(`${a.id}→${n}`)}</bpmn:outgoing>`);
    P.push(`    </bpmn:${tagOf(a.type)}>`);
  }
  for (const [s, t] of flows) P.push(`    <bpmn:sequenceFlow id="${fid.get(`${s}→${t}`)}" sourceRef="${s}" targetRef="${t}"/>`);
  for (const an of fixes?.annotations || []) {
    P.push(`    <bpmn:textAnnotation id="TA_${an.id}">`, `      <bpmn:text>${escXml(an.text)}</bpmn:text>`, '    </bpmn:textAnnotation>');
    P.push(`    <bpmn:association id="AS_${an.id}" sourceRef="TA_${an.id}" targetRef="${an.attach}"/>`);
  }
  P.push('  </bpmn:process>', '</bpmn:definitions>');
  return P.join('\n') + '\n';
}

// ---- Mermaid 输出（ProcessOn 验证过的泳道配方；分号全角化） ----
const escMmd = (s) => String(s ?? '').replace(/"/g, "'").replace(/\n/g, ' ').replace(/;/g, '；');
const MMD_STYLE = {
  start: 'fill:#ecfdf5,stroke:#10b981,color:#0f172a', end: 'fill:#ecfdf5,stroke:#10b981,color:#0f172a',
  timer_start: 'fill:#eff6ff,stroke:#3b82f6,color:#0f172a',
  task: 'fill:#ffffff,stroke:#10b981,color:#0f172a', decision: 'fill:#fffbeb,stroke:#f59e0b,color:#0f172a',
  approval: 'fill:#fef2f2,stroke:#ef4444,color:#0f172a', system: 'fill:#eff6ff,stroke:#3b82f6,color:#0f172a',
};
const LANE_FILLS = ['#f8fafc', '#f0fdf4', '#f8fafc', '#ecfdf5', '#f8fafc', '#f0fdf4'];

export function toMermaid(model) {
  const acts = model.activities;
  const L = ['flowchart LR'];
  model.roles.forEach((r, i) => {
    L.push(`  subgraph L${i}["${escMmd(r)}"]`, '    direction LR');
    for (const a of acts) if (a.role === r) {
      const gw = ['decision', 'approval'].includes(a.type);
      const lbl = `${a.id}·${escMmd(gw ? gwName(a.name) : shortName(a.name))}`;
      if (['start', 'end', 'timer_start'].includes(a.type)) L.push(`    ${a.id}(["${lbl}"])`);
      else if (gw) L.push(`    ${a.id}{"${lbl}"}`);
      else if (a.type === 'system') L.push(`    ${a.id}[("${lbl}")]`);
      else L.push(`    ${a.id}["${lbl}"]`);
    }
    L.push('  end');
  });
  for (const a of acts) for (const n of a.next || []) if (acts.some((x) => x.id === n)) L.push(`  ${a.id} --> ${n}`);
  model.roles.forEach((_, i) => L.push(`  style L${i} fill:${LANE_FILLS[i % LANE_FILLS.length]},stroke:#cbd5e1`));
  for (const a of acts) L.push(`  style ${a.id} ${MMD_STYLE[a.type] || MMD_STYLE.task}`);
  for (const e of model.exceptions || []) L.push(`  %% 异常[${e.id || ''}]: ${escMmd(String(e.trigger || '')).slice(0, 40)}`);
  return L.join('\n') + '\n';
}

// ---- 一站式：flow JSON → 修复+分箱 → BPMN(layout) + Mermaid + 闸门报告 ----
export async function importFlow(flowJson, opts = {}) {
  const model = applyFixes({ ...flowJson, activities: flowJson.activities.map((a) => ({ ...a })) });
  const semXml = toBpmnXml(model);
  const laidXml = opts.noLayout ? semXml : await layoutModel(semXml, { rebuild: true });
  const bpmnXml = laidXml || semXml;
  const v = await validateModel(bpmnXml);
  const l = await lintModel(bpmnXml);
  return {
    model, bpmnXml, mermaid: toMermaid(model),
    report: {
      fixes: model.fixes,
      phases: autoPhases(model).names,
      nodes: model.activities.length,
      lanes: model.roles.length,
      validateOk: v.ok, validateMsg: v.ok ? 'VALID' : [...v.missing, ...v.overlaps].slice(0, 3).join(';'),
      lintOk: l.length === 0, lintMsg: l.slice(0, 3).join(';'),
    },
  };
}
