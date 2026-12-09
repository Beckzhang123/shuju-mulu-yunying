'use strict';

/**
 * 生成工作台演示页：demo/工作台演示_V7.html
 *
 * 页面里的每一步结果都来自真实引擎（autoCompose / simulate / repair / publish），
 * 不在浏览器里重写一遍业务规则——演示页只负责把引擎算出来的东西摆出来。
 */

const fs = require('fs');
const path = require('path');

const wb = require('../src/engine/workbench.cjs');
const tasklib = require('../src/engine/tasklib.cjs');
const registry = require('../src/engine/registry.cjs');
const overlay = require('../src/engine/overlay.cjs');

const OUT_DIR = path.join(__dirname, '..', 'demo');
const OUT_FILE = path.join(OUT_DIR, '工作台演示_V7.html');

function labelOf(kind, id) {
  const resource = registry.byId(kind, id);
  if (resource) return resource.label || resource.id;
  return id;
}

function scopeOf(kind, id) {
  const resource = registry.byId(kind, id);
  return resource ? registry.scopeStateOf(resource) : 'unmarked';
}

function accessOf(kind, id) {
  const resource = registry.byId(kind, id);
  return resource ? registry.accessOf(resource) : 'private';
}

/** 两级资源池：私有（专用 + 未标记） / 公共（通用）。 */
function poolOf(kind) {
  const out = { private: [], public: [] };
  for (const item of overlay.effectiveResources(kind)) {
    const scope = registry.scopeStateOf(item);
    const access = registry.accessOf(item);
    out[access].push({ id: item.id, label: item.label || item.id, scope, scopeLabel: registry.scopeLabelOf(item), access });
  }
  return out;
}

/** 跑一遍真实引擎，把每一步的状态快照收集起来。 */
function collect() {
  const flow = tasklib.getFlow('chain-mount-pipeline');
  const plan = wb.createPlan({
    flowId: flow.id,
    name: '业务数据目录挂载 · 自动化',
    request: '把这批 30 张业务表挂到业务数据目录，产出变更申请和导入清单两张单据',
  });

  const compose = wb.autoCompose(plan.id);
  const test1 = wb.simulate(plan.id);
  const repair = wb.repair(plan.id);
  const test2 = wb.simulate(plan.id);

  const after = wb.getPlan(plan.id);
  const nodes = after.nodes.map((node) => {
    const bindings = after.bindings.filter((item) => item.nodeId === node.id);
    const group = (kind) =>
      bindings
        .filter((item) => item.kind === kind)
        .map((item) => ({
          id: item.id,
          label: labelOf(kind, item.id),
          scope: scopeOf(kind, item.id),
          access: accessOf(kind, item.id),
        }));
    return {
      id: node.id,
      title: node.title,
      core: node.core,
      who: node.who,
      groupId: node.groupId,
      groupTitle: node.groupTitle,
      gate: node.gate,
      outputs: node.outputs,
      declaredTemplates: node.templates,
      declaredModels: node.models,
      resources: {
        skill: group('skill'),
        knowledge: group('knowledge'),
        tool: group('tool'),
        template: group('template'),
      },
      assistants: group('assistant'),
      slots: after.slots
        .filter((item) => item.nodeId === node.id)
        .map((item) => ({ id: item.slot, modelName: item.modelName })),
    };
  });

  const slotDefs = registry.modelSlots().map((slot) => ({
    id: slot.id,
    label: slot.label,
    modelName: slot.modelName,
    key: slot.key,
    scope: slot.scope,
    access: slot.access,
  }));

  const pools = {
    skill: poolOf('skill'),
    knowledge: poolOf('knowledge'),
    tool: poolOf('tool'),
    template: poolOf('template'),
    model: poolOf('model'),
    assistant: poolOf('assistant'),
  };
  const poolCounts = {};
  for (const [kind, pool] of Object.entries(pools)) {
    poolCounts[kind] = { private: pool.private.length, public: pool.public.length };
  }

  const l5Tree = tasklib.l5TaskTree().map((task) => ({
    id: task.id,
    name: task.name,
    nodes: task.nodes.map((node) => ({
      id: node.id,
      title: node.title,
      core: node.core,
      gate: node.gate,
      templates: node.templates,
      models: node.models,
      outputs: node.outputs,
    })),
  }));

  const flows = tasklib.listFlows().map((item) => ({
    id: item.id,
    title: item.title,
    source: item.source,
    level: item.level,
    origin: item.origin,
    nodeCount: item.stats.nodes,
    decisionCount: item.stats.decisions,
  }));

  return {
    meta: {
      generatedAt: new Date().toISOString(),
      source: '业务数据目录挂载工作流资源目录导入.xlsx',
      flowId: flow.id,
      flowTitle: flow.title,
    },
    plan: {
      id: after.id,
      name: after.name,
      request: after.request,
      status: after.status,
    },
    nodes,
    slotDefs,
    pools,
    poolCounts,
    l5Tree,
    flows,
    steps: {
      compose: {
        added: compose.added,
        summary: `补齐 ${compose.added.resources} 项资源、${compose.added.assistants} 个助理、${compose.added.slots} 个模型槽位`,
      },
      test1: test1.test,
      repair: {
        fixed: repair.fixed,
        summary: `自动补足 ${repair.fixed.length} 处`,
      },
      test2: test2.test,
    },
    catalog: {
      counts: registry.stats().kinds,
      stats: registry.stats(),
      assistants: wb.listAssistants().map((item) => ({ id: item.id, label: item.label, tier: item.tier, duties: item.duties })),
    },
  };
}

const CSS = fs.readFileSync(path.join(__dirname, '..', 'src', 'ui', 'workbench.cjs'), 'utf8');

/* 取插件里那份 CSS 字面量（保持演示页与插件同款皮肤） */
function pluginCss() {
  const match = CSS.match(/const CSS = \[([\s\S]*?)\]\.join\(''\);/);
  if (!match) return '';
  return match[1]
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line.startsWith("'"))
    .map((line) => line.replace(/^'/, '').replace(/',?$/, ''))
    .join('');
}

function build(data) {
  const css = pluginCss();
  const json = JSON.stringify(data);

  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>数据工作台 · 智能化工作流搭建演示（V7）</title>
<style>
:root{
  --dsw-alias-bg-base:#ffffff;--dsw-alias-label-primary:#1b1b1f;--dsw-alias-label-secondary:#4a4a55;--dsw-alias-label-tertiary:#8a8a96;
  --dsw-alias-border-l3:#dcdce4;--dsw-alias-border-l4:#ececf1;
  --dsw-alias-interactive-bg-hover:#f3f3f7;
  --dsw-alias-state-business-primary:#3b5bdb;--dsw-alias-state-error-primary:#d64545;--dsw-alias-state-warn-primary:#c9821c;--dsw-alias-state-success-primary:#2f9e44;
}
@media (prefers-color-scheme: dark){
  :root{--dsw-alias-bg-base:#141416;--dsw-alias-label-primary:#ececf1;--dsw-alias-label-secondary:#b6b6c2;--dsw-alias-label-tertiary:#7d7d8a;
  --dsw-alias-border-l3:#33333d;--dsw-alias-border-l4:#26262e;--dsw-alias-interactive-bg-hover:#202028;
  --dsw-alias-state-business-primary:#748ffc;--dsw-alias-state-error-primary:#ff8787;--dsw-alias-state-warn-primary:#ffd43b;--dsw-alias-state-success-primary:#69db7c;}
}
*{box-sizing:border-box;}
body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:13px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);}
${css}
.wb-demoBar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:8px 16px;border-bottom:0.5px solid var(--dsw-alias-border-l4);font-size:12px;color:var(--dsw-alias-label-tertiary);background:var(--dsw-alias-interactive-bg-hover);}
.wb-demoBar b{color:var(--dsw-alias-label-primary);}
.wb-btn{border:0.5px solid var(--dsw-alias-border-l3);border-radius:8px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font:inherit;font-size:12px;padding:4px 10px;cursor:pointer;}
.wb-btn:hover{border-color:var(--dsw-alias-state-business-primary);}
.wb-btn[data-on="true"]{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);}
.wb-badge{display:inline-flex;align-items:center;padding:1px 7px;border-radius:9px;font-size:11px;background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-secondary);}
.wb-badge[data-tone="error"]{background:color-mix(in srgb,var(--dsw-alias-state-error-primary) 16%,transparent);color:var(--dsw-alias-state-error-primary);}
.wb-badge[data-tone="warn"]{background:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 18%,transparent);color:var(--dsw-alias-state-warn-primary);}
.wb-badge[data-tone="ok"]{background:color-mix(in srgb,var(--dsw-alias-state-success-primary) 16%,transparent);color:var(--dsw-alias-state-success-primary);}
.wb-badge[data-tone="info"]{background:color-mix(in srgb,var(--dsw-alias-state-business-primary) 16%,transparent);color:var(--dsw-alias-state-business-primary);}
.wb-toast{position:fixed;left:50%;transform:translateX(-50%);bottom:26px;background:var(--dsw-alias-label-primary);color:var(--dsw-alias-bg-base);padding:8px 16px;border-radius:20px;font-size:12px;z-index:99;}
</style>
</head>
<body>
<div class="wb-demoBar">
  <b>数据工作台 · 智能化工作流搭建演示</b>
  <span>数据源：业务数据目录挂载工作流资源目录导入.xlsx</span>
  <span id="wb-cats"></span>
  <span id="wb-gen"></span>
  <button class="wb-btn" id="wb-replay">回放完整闭环</button>
</div>
<div id="root"></div>
<script>
const DATA = ${json};
</script>
<script>
(function(){
  const { nodes, plan, slotDefs, pools, poolCounts, l5Tree, flows, steps, catalog } = DATA;
  const el = (tag, attrs, ...kids) => {
    const node = document.createElement(tag);
    if (attrs) for (const [k, v] of Object.entries(attrs)) {
      if (v === undefined || v === null || v === false) continue;
      if (k === 'class') node.className = v;
      else if (k === 'style') node.setAttribute('style', v);
      else if (k === 'text') node.textContent = v;
      else if (k.startsWith('on')) node.addEventListener(k.slice(2).toLowerCase(), v);
      else node.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat()) {
      if (kid === null || kid === undefined || kid === false) continue;
      node.appendChild(typeof kid === 'string' ? document.createTextNode(kid) : kid);
    }
    return node;
  };

  const state = {
    request: plan.request,
    stage: 'compose',
    test: null,
    published: false,
    open: new Set(['S1']),
    pick: null,          // { nodeId, kind, access } —— 两级选择器当前打开位置
    extra: {},           // { nodeId: { kind: [id, ...] } } —— 演示里手动补绑的资源
  };

  const root = document.getElementById('root');
  let toastTimer = null;
  function toast(msg) {
    const old = document.querySelector('.wb-toast');
    if (old) old.remove();
    const node = el('div', { class: 'wb-toast', text: msg });
    document.body.appendChild(node);
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => node.remove(), 2200);
  }

  document.getElementById('wb-cats').textContent =
    '底库：技能 ' + catalog.counts.skill + ' · 知识 ' + catalog.counts.knowledge + ' · 工具 ' + catalog.counts.tool +
    ' · 模板 ' + catalog.counts.template + ' · 助理 ' + catalog.counts.assistant;
  document.getElementById('wb-gen').textContent = '生成于 ' + DATA.meta.generatedAt.slice(0, 16).replace('T', ' ');

  const POOL_KINDS = ['skill', 'knowledge', 'tool', 'template', 'model', 'assistant'];
  const POOL_LABEL = {
    skill: '技能', knowledge: '知识', tool: '工具',
    template: '模板', model: '模型', assistant: '助理',
  };

  function poolInspector(kind) {
    const pool = pools[kind] || { private: [], public: [] };
    const access = state.pick.access;
    const list = pool[access] || [];
    return el('div', null,
      el('div', { class: 'wb-scopeTabs' },
        ['private', 'public'].map((key) =>
          el('button', {
            class: 'wb-scopeTab', 'data-active': access === key ? 'true' : undefined,
            onclick: () => { state.pick = { nodeId: '__pool__', kind, access: key }; render(); },
            text: (key === 'private' ? '私有' : '公共') + '（' + ((pool[key] || []).length) + '）',
          }))),
      el('div', { class: 'wb-scopeHint', text: access === 'private'
        ? '私有：标记了「专用」或没有做标记的资源，只服务本编排。'
        : '公共：标记了「通用」的资源，可跨编排复用。' }),
      list.length
        ? el('div', { class: 'wb-pickList' }, list.map((item) =>
            el('div', { class: 'wb-pickItem', 'data-readonly': 'true' },
              el('span', { class: 'wb-pickName', text: item.label }),
              item.scopeLabel && item.scopeLabel !== '未标记'
                ? el('span', { class: 'wb-pickTag', text: item.scopeLabel }) : null)))
        : el('div', { class: 'wb-empty', text: '这一类下暂无可选资源' }));
  }

  const STEP_FLOW = [
    { id: 'request', label: '写清一句话需求' },
    { id: 'flow', label: '选一条任务流作为底座' },
    { id: 'compose', label: '自动编排：补齐资源 / 模板 / 槽位 / 助理' },
    { id: 'test', label: 'AI 模拟测试：逐节点体检' },
    { id: 'repair', label: '补足细节：自动修可修的问题' },
    { id: 'confirm', label: '人工确认' },
    { id: 'publish', label: '发布为自动化任务' },
  ];

  function stepState(id) {
    if (id === 'request') return 'done';
    if (id === 'flow') return 'done';
    if (id === 'compose') return state.stage === 'compose' ? 'active' : 'done';
    if (id === 'test') return state.test ? 'done' : '';
    if (id === 'repair') return state.stage === 'repair' ? 'active' : (state.test && state.test.fixed ? 'done' : '');
    if (id === 'confirm') return state.test && state.test.errors === 0 ? 'active' : '';
    if (id === 'publish') return state.published ? 'done' : '';
    return '';
  }

  function chip(item, tone) {
    return el('span', { class: 'wb-chip', 'data-scope': item.scope === 'dedicated' ? 'dedicated' : undefined },
      el('span', { text: item.label }),
      item.scope === 'dedicated' ? el('span', { class: 'wb-chipMeta', text: '专用' }) : null,
      tone ? el('span', { class: 'wb-chipMeta', text: tone }) : null);
  }

  /* 两级选择器：先选归属（私有 / 公共），再选具体资源名。 */
  function scopePicker(nodeId, kind, boundIds) {
    const cur = state.pick;
    if (!cur || cur.nodeId !== nodeId || cur.kind !== kind) return null;
    const pool = pools[kind] || { private: [], public: [] };
    const access = cur.access;
    const list = (pool[access] || []).filter((item) => !boundIds.includes(item.id));
    return el('div', null,
      el('div', { class: 'wb-scopeTabs' },
        ['private', 'public'].map((key) =>
          el('button', {
            class: 'wb-scopeTab', 'data-active': access === key ? 'true' : undefined,
            onclick: () => { state.pick = { nodeId, kind, access: key }; render(); },
            text: (key === 'private' ? '私有' : '公共') + '（' + ((pool[key] || []).length) + '）',
          }))),
      el('div', { class: 'wb-scopeHint', text: access === 'private'
        ? '私有：标记了「专用」或没有做标记的资源，只服务本编排。'
        : '公共：标记了「通用」的资源，可跨编排复用。' }),
      list.length
        ? el('div', { class: 'wb-pickList' }, list.map((item) =>
            el('button', {
              class: 'wb-pickItem',
              onclick: () => {
                const bucket = state.extra[nodeId] || (state.extra[nodeId] = {});
                const list2 = bucket[kind] || (bucket[kind] = []);
                if (!list2.includes(item.id)) list2.push(item.id);
                state.pick = null; render();
              },
            },
              el('span', { class: 'wb-pickName', text: item.label }),
              item.scopeLabel && item.scopeLabel !== '未标记'
                ? el('span', { class: 'wb-pickTag', text: item.scopeLabel }) : null)))
        : el('div', { class: 'wb-empty', text: '这一类下暂无可选资源' }));
  }

  function group(nodeId, kind, title, items) {
    const bound = items.map((item) => item.id);
    const extraIds = ((state.extra[nodeId] || {})[kind]) || [];
    const extraItems = extraIds.map((id) => {
      const hit = ((pools[kind] || {}).private || []).concat((pools[kind] || {}).public || []).find((item) => item.id === id);
      return hit || { id, label: id, scope: 'unmarked' };
    });
    const all = items.concat(extraItems);
    const isOpen = state.pick && state.pick.nodeId === nodeId && state.pick.kind === kind;
    return el('div', null,
      el('div', { class: 'wb-colHead', text: title }),
      all.length
        ? el('div', { class: 'wb-chipList' }, all.map((item) => chip(item)))
        : el('div', { class: 'wb-empty', text: '未绑定' }),
      el('div', { class: 'wb-addRow' },
        el('button', {
          class: 'wb-addBtn',
          onclick: () => {
            state.pick = isOpen ? null : { nodeId, kind, access: ((pools[kind] || {}).private || []).length ? 'private' : 'public' };
            render();
          },
          text: isOpen ? '收起' : '+ 绑定',
        })),
      scopePicker(nodeId, kind, bound.concat(extraIds)));
  }

  function nodeBlock(node) {
    const assigned = new Map(node.slots.map((item) => [item.id, item.modelName]));
    const open = state.open.has(node.id);
    return el('div', { class: 'wb-node' },
      el('div', { class: 'wb-nodeHead' },
        el('span', { class: 'wb-nodeTitle', text: node.id }),
        el('span', { class: 'wb-nodeTitle', text: node.title }),
        el('span', { class: 'wb-badge', text: node.who }),
        node.gate ? el('span', { class: 'wb-badge', 'data-tone': 'warn', text: '决策点' }) : null,
        el('button', {
          class: 'wb-addBtn', style: 'margin-left:auto',
          onclick: () => { if (open) state.open.delete(node.id); else state.open.add(node.id); render(); },
          text: open ? '收起' : '展开',
        })),
      node.core ? el('div', { class: 'wb-nodeCore', text: node.core }) : null,
      open ? el('div', null,
        el('div', { class: 'wb-grid' },
          el('div', null,
            group(node.id, 'skill', '技能（怎么做）', node.resources.skill),
            group(node.id, 'knowledge', '知识（依据什么）', node.resources.knowledge)),
          el('div', null,
            group(node.id, 'tool', '工具（调什么）', node.resources.tool),
            group(node.id, 'template', '模板（做成什么样）', node.resources.template))),
        el('div', { style: 'margin-top:8px' },
          el('div', { class: 'wb-colHead', text: '模型（用什么脑子做）' }),
          el('div', { class: 'wb-slotRow' }, slotDefs.map((slot) =>
            el('span', { class: 'wb-chip', 'data-layer': 'slot' },
              el('span', { class: 'wb-slotName', text: slot.id + ' ' + slot.label }),
              el('span', { class: 'wb-modelName', text: assigned.get(slot.id) || '未分配' })))),
          el('div', { class: 'wb-addRow' },
            el('button', {
              class: 'wb-addBtn',
              onclick: () => {
                const isOpen = state.pick && state.pick.nodeId === node.id && state.pick.kind === 'model';
                state.pick = isOpen ? null : { nodeId: node.id, kind: 'model', access: ((pools.model || {}).private || []).length ? 'private' : 'public' };
                render();
              },
              text: (state.pick && state.pick.nodeId === node.id && state.pick.kind === 'model') ? '收起' : '+ 绑定模型',
            })),
          scopePicker(node.id, 'model', slotDefs.filter((slot) => assigned.get(slot.id)).map((slot) => slot.id))),
        el('div', { style: 'margin-top:8px' },
          el('div', { class: 'wb-colHead', text: '助理（谁来做 / 谁签字）' }),
          node.assistants.length
            ? el('div', { class: 'wb-chipList' }, node.assistants.map((item) => chip(item)))
            : el('div', { class: 'wb-empty', text: '未绑定助理' }),
          el('div', { class: 'wb-addRow' },
            el('button', {
              class: 'wb-addBtn',
              onclick: () => {
                const isOpen = state.pick && state.pick.nodeId === node.id && state.pick.kind === 'assistant';
                state.pick = isOpen ? null : { nodeId: node.id, kind: 'assistant', access: ((pools.assistant || {}).private || []).length ? 'private' : 'public' };
                render();
              },
              text: (state.pick && state.pick.nodeId === node.id && state.pick.kind === 'assistant') ? '收起' : '+ 绑定助理',
            })),
          scopePicker(node.id, 'assistant', node.assistants.map((item) => item.id))),
        node.outputs.length ? el('div', { class: 'wb-nodeCore', text: '产出：' + node.outputs.join('、') }) : null,
        node.gate ? el('div', { class: 'wb-nodeCore', text: '决策点：' + node.gate.label + '｜' + node.gate.rule }) : null,
      ) : null);
  }

  function leftColumn() {
    return el('div', { class: 'wb-col wb-flows' },
      el('div', { class: 'wb-scroll' },
        el('div', { class: 'wb-inner' },
          el('div', { class: 'wb-headRow' }, el('span', { class: 'wb-colTitle', text: '任务流' })),
          el('div', { class: 'wb-colHint', text: '左列：任务库的任务流 + L5 任务树' }),
          el('button', { class: 'wb-row', 'data-active': 'true', style: 'margin-top:6px' },
            el('span', { class: 'wb-rowBody' },
              el('span', { class: 'wb-rowTitle', text: DATA.meta.flowTitle }),
              el('span', { class: 'wb-rowMeta', text: nodes.length + ' 节点 · 3 决策点' })),
            el('span', { class: 'wb-badge', 'data-tone': 'info', text: '底库链' })),
          flows.filter((f) => f.id !== DATA.meta.flowId).map((f) =>
            el('div', { class: 'wb-row' },
              el('span', { class: 'wb-rowBody' },
                el('span', { class: 'wb-rowTitle', text: f.title }),
                el('span', { class: 'wb-rowMeta', text: f.nodeCount + ' 节点' })))),
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: 'L5 任务树' })),
          el('div', { class: 'wb-colHint', text: '4 个 L5 任务 · 19 个任务节点' }),
          l5Tree.map((task) =>
            el('div', null,
              el('div', { class: 'wb-l5Head' }, el('span', { class: 'wb-l5Title', text: task.id + ' ' + task.name })),
              task.nodes.map((n) =>
                el('div', {
                  class: 'wb-l5Node', 'data-gate': n.gate ? 'true' : undefined, title: n.core,
                  onclick: () => { state.open.add(n.id); render(); },
                },
                  el('span', { class: 'wb-l5NodeId', text: n.id }),
                  el('span', { text: n.title }),
                  n.templates.length ? el('span', { class: 'wb-chipMeta', text: n.templates.join('/') }) : null
                )
              )
            )
          )
        )
      )
    );
  }

  function middleColumn() {
    return el('div', { class: 'wb-col wb-matrix' },
      el('div', { class: 'wb-scroll' },
        el('div', { class: 'wb-inner' },
          el('div', { class: 'wb-headRow' }, el('span', { class: 'wb-colTitle', text: '任务节点对齐' })),
          el('div', { class: 'wb-colHint', text: '每个任务节点绑三层：资源（技能/知识/工具）· 模板（产出契约）· 槽位（模型）' }),
          nodes.map(nodeBlock))));
  }

  function rightColumn() {
    const test = state.test;
    const issues = test ? test.issues : [];
    return el('div', { class: 'wb-col wb-side' },
      el('div', { class: 'wb-scroll' },
        el('div', { class: 'wb-inner' },
          el('div', { class: 'wb-headRow' }, el('span', { class: 'wb-colTitle', text: '资源池（私有 / 公共）' })),
          el('div', { class: 'wb-colHint', text: '编排时先选归属，再从该归属下选具体资源名' }),
          el('div', { class: 'wb-poolTable' }, POOL_KINDS.map((kind) =>
            el('div', { class: 'wb-poolRow' },
              el('span', { class: 'wb-poolKind', text: POOL_LABEL[kind] }),
              el('button', {
                class: 'wb-poolCell', 'data-access': 'private',
                onclick: () => { state.pick = { nodeId: '__pool__', kind, access: 'private' }; render(); },
                text: '私有 ' + poolCounts[kind].private,
              }),
              el('button', {
                class: 'wb-poolCell', 'data-access': 'public',
                onclick: () => { state.pick = { nodeId: '__pool__', kind, access: 'public' }; render(); },
                text: '公共 ' + poolCounts[kind].public,
              })))),
          state.pick && state.pick.nodeId === '__pool__' ? poolInspector(state.pick.kind) : null,
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '编排流程' })),
          el('div', null, STEP_FLOW.map((step, index) =>
            el('div', { class: 'wb-step', 'data-state': stepState(step.id) },
              el('span', { class: 'wb-stepDot', text: String(index + 1) }),
              el('span', { text: step.label })))),
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '动作' })),
          el('button', { class: 'wb-btn wb-full', onclick: () => { state.stage = 'compose'; state.test = null; toast(steps.compose.summary); render(); }, text: '① 自动编排' }),
          el('button', { class: 'wb-btn wb-full', style: 'margin-top:6px', onclick: () => { state.stage = 'test'; state.test = steps.test1; toast('模拟测试：' + steps.test1.errors + ' 错误 / ' + steps.test1.warnings + ' 警告'); render(); }, text: '② AI 模拟测试' }),
          el('button', { class: 'wb-btn wb-full', style: 'margin-top:6px', onclick: () => { state.stage = 'repair'; state.test = steps.test2; toast(steps.repair.summary); render(); }, text: '③ 补足细节' }),
          el('button', { class: 'wb-btn wb-full', style: 'margin-top:6px', onclick: () => { state.published = true; toast('已发布为自动化任务：' + plan.name); render(); }, text: '④ 发布为自动化任务' }),
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '体检' })),
          test
            ? el('div', null,
              el('div', { class: 'wb-stat' }, el('span', { text: '错误' }), el('b', { text: String(test.errors) })),
              el('div', { class: 'wb-stat' }, el('span', { text: '警告' }), el('span', { class: 'wb-stat' }, el('b', { text: String(test.warnings) }))),
              el('div', { class: 'wb-stat' }, el('span', { text: '节点' }), el('b', { text: String(test.nodeCount) })),
              el('div', { class: 'wb-stat' }, el('span', { text: '绑定' }), el('b', { text: String(test.bindingCount) })),
              el('div', { class: 'wb-stat' }, el('span', { text: '槽位' }), el('b', { text: String(test.slotCount) })))
            : el('div', { class: 'wb-empty', text: '还没有测试记录' }),
          issues.length ? el('div', null,
            el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '问题（' + issues.length + '）' })),
            issues.map((issue, index) =>
              el('div', { class: 'wb-issue', 'data-level': issue.level },
                el('div', { class: 'wb-issueMsg', text: issue.message }),
                el('div', { class: 'wb-issueFix', text: issue.fix })))) : null,
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '补足记录' })),
          steps.repair.fixed.length
            ? el('div', null, steps.repair.fixed.map((text) => el('div', { class: 'wb-step', 'data-state': 'done' },
              el('span', { class: 'wb-stepDot', text: '✓' }), el('span', { text: text }))))
            : el('div', { class: 'wb-empty', text: '没有可自动补足的问题' }),
          el('div', { class: 'wb-groupHead' }, el('span', { class: 'wb-groupTitle', text: '已发布自动化任务（' + (state.published ? 1 : 0) + '）' })),
          state.published
            ? el('div', { class: 'wb-stat' }, el('span', { text: plan.name }), el('b', { text: '已发布' }))
            : el('div', { class: 'wb-empty', text: '还没有发布' }))));
  }

  function render() {
    root.innerHTML = '';
    root.appendChild(el('div', { class: 'wb-page' },
      el('div', { class: 'wb-topbar' },
        el('span', { class: 'wb-topTitle', text: '工作台' }),
        el('span', { class: 'wb-topHint', text: '把任务流、资源、助理编排成一条可发布的自动化任务' }),
        el('span', { class: 'wb-topStatus' },
          el('span', { class: 'wb-badge', 'data-tone': state.published ? 'ok' : 'info', text: state.published ? '已发布' : '可发布' }),
          el('span', { class: 'wb-topPlanName', text: plan.name }))),
      el('div', { class: 'wb-request' },
        el('span', { class: 'wb-requestLabel', text: '一句话需求' }),
        el('input', {
          class: 'wb-requestInput', value: state.request,
          'aria-label': '一句话需求',
          oninput: (event) => { state.request = event.target.value; },
          placeholder: '例如：把这批 30 张业务表挂到业务数据目录，产出变更申请和导入清单两张单据',
        })),
      el('div', { class: 'wb-body' }, leftColumn(), middleColumn(), rightColumn())));
  }

  document.getElementById('wb-replay').addEventListener('click', async () => {
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    state.stage = 'compose'; state.test = null; state.published = false; render();
    await wait(500); toast(steps.compose.summary);
    await wait(1200); state.stage = 'test'; state.test = steps.test1; render();
    await wait(1200); toast('模拟测试：' + steps.test1.errors + ' 错误 / ' + steps.test1.warnings + ' 警告');
    await wait(1400); state.stage = 'repair'; state.test = steps.test2; render();
    await wait(1200); toast(steps.repair.summary);
    await wait(1400); state.published = true; render();
    await wait(600); toast('已发布为自动化任务');
  });

  render();
})();
</script>
</body>
</html>
`;
}

function main() {
  const data = collect();
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(OUT_FILE, build(data), 'utf8');
  process.stdout.write(
    'wrote ' + OUT_FILE + '\n' +
    '  nodes=' + data.nodes.length +
    ' compose=' + JSON.stringify(data.steps.compose.added) +
    ' test1=' + data.steps.test1.errors + 'E/' + data.steps.test1.warnings + 'W' +
    ' repaired=' + data.steps.repair.fixed.length +
    ' test2=' + data.steps.test2.errors + 'E/' + data.steps.test2.warnings + 'W\n',
  );
}

main();
