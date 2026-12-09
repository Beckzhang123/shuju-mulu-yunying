'use strict';

/**
 * 工作台：三列编排台（V6）。
 *
 *   左列  任务库的任务流 + L5 任务树：挑一条任务流作为编排底座
 *   中列  资源（技能/知识/工具）· 模板（产出格式契约）· 模型槽位 对齐横向任务节点
 *   右列  助理对齐横向任务节点 + 编排流程（模拟测试 / 补足细节 / 发布）
 *
 * 顶部条：一句话需求（plan.request）——这是「智能化工作流搭建」的入口。
 * 需求定意图，选流只是脚手架。
 *
 * 编排闭环：
 *   写需求 → 选任务流 → 自动编排（补齐资源/模板/槽位/助理）
 *   → AI 模拟测试 → 补足细节 → 复测 → 人工确认 → 发布为自动化任务
 *
 * 三层绑定模型：
 *   资源层  技能 / 知识 / 工具 ——「怎么做」
 *   模板层  模板                ——「做成什么样」
 *   槽位层  SLOT-1..4          ——「用什么脑子做」
 */

const React = require('react');
const { h, useToast } = require('./base.cjs');
const S = require('./shell.cjs');
const overlay = require('../engine/overlay.cjs');
const registry = require('../engine/registry.cjs');
const tasklib = require('../engine/tasklib.cjs');
const workbench = require('../engine/workbench.cjs');
const nav = require('./nav.cjs');

const CSS = [
  '.wb-page{display:flex;flex-direction:column;height:100%;min-height:0;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);}',
  '.wb-topbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:10px 16px;border-bottom:0.5px solid var(--dsw-alias-border-l4);flex:none;}',
  '.wb-topTitle{font-size:14px;font-weight:600;color:var(--dsw-alias-label-primary);}',
  '.wb-topHint{font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.wb-topStatus{display:inline-flex;align-items:center;gap:6px;margin-left:auto;}',
  '.wb-topPlanName{font-size:12px;color:var(--dsw-alias-label-secondary);}',
  '.wb-request{display:flex;align-items:center;gap:10px;padding:10px 16px;border-bottom:0.5px solid var(--dsw-alias-border-l4);flex:none;}',
  '.wb-requestLabel{font-size:12px;color:var(--dsw-alias-label-tertiary);flex:none;}',
  '.wb-requestInput{flex:1;min-width:0;height:32px;padding:0 12px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:16px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font:inherit;font-size:13px;outline:0;transition:border-color .12s ease;}',
  '.wb-requestInput:focus{border-color:var(--dsw-alias-state-business-primary);}',
  '.wb-requestInput::placeholder{color:var(--dsw-alias-label-tertiary);}',
  '.wb-col{display:flex;flex-direction:column;min-height:0;min-width:0;}',
  '.wb-body{display:flex;flex:1;min-height:0;}',
  '.wb-flows{flex:0 0 252px;border-right:0.5px solid var(--dsw-alias-border-l4);}',
  '.wb-matrix{flex:1 1 auto;}',
  '.wb-side{flex:0 0 340px;border-left:0.5px solid var(--dsw-alias-border-l4);}',
  '.wb-scroll{flex:1;min-height:0;overflow:auto;scrollbar-width:thin;}',
  '.wb-inner{padding:16px 16px 40px;display:flex;flex-direction:column;gap:12px;}',
  '.wb-headRow{display:flex;align-items:center;gap:8px;flex-wrap:wrap;}',
  '.wb-colTitle{font-size:13px;font-weight:600;color:var(--dsw-alias-label-primary);}',
  '.wb-colHint{font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.wb-row{display:flex;align-items:flex-start;gap:8px;width:100%;padding:8px;border:0;border-radius:10px;background:transparent;text-align:left;cursor:pointer;font:inherit;color:inherit;}',
  '.wb-row:hover{background:var(--dsw-alias-interactive-bg-hover);}',
  '.wb-row[data-active="true"]{background:var(--dsw-alias-interactive-bg-hover);}',
  '.wb-rowBody{flex:1;min-width:0;}',
  '.wb-rowTitle{font-size:13px;line-height:19px;color:var(--dsw-alias-label-primary);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}',
  '.wb-rowMeta{font-size:11px;line-height:16px;color:var(--dsw-alias-label-tertiary);}',
  '.wb-empty{font-size:12px;line-height:20px;color:var(--dsw-alias-label-tertiary);padding:10px 2px;}',
  '.wb-node{border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;padding:10px 12px;margin-bottom:8px;}',
  '.wb-nodeHead{display:flex;align-items:center;gap:8px;flex-wrap:wrap;}',
  '.wb-nodeTitle{font-size:13px;font-weight:500;color:var(--dsw-alias-label-primary);}',
  '.wb-nodeCore{font-size:12px;line-height:19px;color:var(--dsw-alias-label-secondary);margin-top:4px;}',
  '.wb-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;margin-top:8px;}',
  '@media (max-width:1400px){.wb-grid{grid-template-columns:minmax(0,1fr);}}',
  '.wb-colHead{font-size:11px;line-height:16px;color:var(--dsw-alias-label-tertiary);margin-bottom:4px;}',
  '.wb-chipList{display:flex;flex-wrap:wrap;gap:4px;}',
  '.wb-chip{display:inline-flex;align-items:center;gap:4px;padding:2px 4px 2px 8px;border-radius:10px;background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-primary);font-size:11px;line-height:17px;max-width:100%;}',
  '.wb-chip[data-missing="true"]{color:var(--dsw-alias-state-error-primary);}',
  '.wb-chip[data-scope="dedicated"]{background:color-mix(in srgb, var(--dsw-alias-state-warn-primary) 16%, transparent);}',
  '.wb-chip[data-layer="slot"]{background:color-mix(in srgb, var(--dsw-alias-state-business-primary) 14%, transparent);}',
  '.wb-chipX{display:inline-flex;align-items:center;justify-content:center;width:14px;height:14px;border:0;border-radius:50%;background:transparent;color:var(--dsw-alias-label-secondary);font-size:11px;line-height:1;cursor:pointer;flex:none;}',
  '.wb-chipX:hover{color:var(--dsw-alias-label-primary);}',
  '.wb-chipMeta{font-size:10px;line-height:14px;color:var(--dsw-alias-label-tertiary);}',
  '.wb-addRow{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px;}',
  '.wb-addBtn{border:0.5px dashed var(--dsw-alias-border-l3);border-radius:9px;background:transparent;color:var(--dsw-alias-label-tertiary);font-size:11px;line-height:16px;padding:2px 7px;cursor:pointer;font-family:inherit;}',
  '.wb-addBtn:hover{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);}',
  '.wb-scopeTabs{display:flex;gap:4px;margin-top:6px;}',
  '.wb-scopeTab{border:0.5px solid var(--dsw-alias-border-l3);border-radius:9px;background:transparent;color:var(--dsw-alias-label-secondary);font-size:11px;line-height:16px;padding:3px 9px;cursor:pointer;font-family:inherit;}',
  '.wb-scopeTab[data-active="true"]{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);background:color-mix(in srgb, var(--dsw-alias-state-business-primary) 12%, transparent);font-weight:600;}',
  '.wb-scopeHint{font-size:10px;line-height:15px;color:var(--dsw-alias-label-tertiary);margin-top:4px;}',
  '.wb-pickList{display:flex;flex-direction:column;gap:3px;margin-top:4px;max-height:168px;overflow:auto;}',
  '.wb-pickItem{display:flex;align-items:center;gap:6px;width:100%;text-align:left;border:0.5px solid transparent;border-radius:8px;background:transparent;color:var(--dsw-alias-label-primary);font-size:11px;line-height:17px;padding:3px 7px;cursor:pointer;font-family:inherit;}',
  '.wb-pickItem:hover{background:var(--dsw-alias-interactive-bg-hover);border-color:var(--dsw-alias-border-l3);}',
  '.wb-pickName{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}',
  '.wb-pickTag{flex:none;font-size:10px;line-height:14px;color:var(--dsw-alias-label-tertiary);}',
  '.wb-pickItem[data-readonly="true"]{cursor:default;}',
  '.wb-pickItem[data-readonly="true"]:hover{background:transparent;border-color:transparent;}',
  '.wb-poolTable{display:flex;flex-direction:column;gap:4px;margin-top:4px;}',
  '.wb-poolRow{display:flex;align-items:center;gap:4px;}',
  '.wb-poolKind{flex:0 0 44px;font-size:11px;line-height:17px;color:var(--dsw-alias-label-secondary);}',
  '.wb-poolCell{flex:1;border:0.5px solid var(--dsw-alias-border-l3);border-radius:8px;background:transparent;color:var(--dsw-alias-label-secondary);font-size:11px;line-height:17px;padding:3px 6px;cursor:pointer;font-family:inherit;text-align:center;}',
  '.wb-poolCell:hover{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);}',
  '.wb-poolCell[data-access="private"]{background:color-mix(in srgb, var(--dsw-alias-state-warn-primary) 10%, transparent);}',
  '.wb-poolCell[data-access="public"]{background:color-mix(in srgb, var(--dsw-alias-state-business-primary) 10%, transparent);}',
  '.wb-issue{border:0.5px solid var(--dsw-alias-border-l3);border-radius:10px;padding:8px 10px;margin-bottom:6px;}',
  '.wb-issue[data-level="error"]{border-color:color-mix(in srgb, var(--dsw-alias-state-error-primary) 45%, var(--dsw-alias-border-l3));}',
  '.wb-issue[data-level="warn"]{border-color:color-mix(in srgb, var(--dsw-alias-state-warn-primary) 45%, var(--dsw-alias-border-l3));}',
  '.wb-issueMsg{font-size:12px;line-height:19px;color:var(--dsw-alias-label-primary);}',
  '.wb-issueFix{font-size:11px;line-height:17px;color:var(--dsw-alias-label-tertiary);margin-top:3px;}',
  '.wb-step{display:flex;align-items:flex-start;gap:8px;font-size:12px;line-height:19px;color:var(--dsw-alias-label-secondary);padding:3px 0;}',
  '.wb-stepDot{flex:none;width:16px;height:16px;border-radius:50%;border:0.5px solid var(--dsw-alias-border-l3);display:inline-flex;align-items:center;justify-content:center;font-size:10px;color:var(--dsw-alias-label-tertiary);margin-top:2px;}',
  '.wb-step[data-state="done"]{color:var(--dsw-alias-label-primary);}',
  '.wb-step[data-state="done"] .wb-stepDot{border-color:var(--dsw-alias-state-success-primary);color:var(--dsw-alias-state-success-primary);}',
  '.wb-step[data-state="active"] .wb-stepDot{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);}',
  '.wb-stat{display:flex;justify-content:space-between;gap:8px;font-size:12px;line-height:20px;color:var(--dsw-alias-label-secondary);}',
  '.wb-stat b{font-weight:600;color:var(--dsw-alias-label-primary);}',
  '.wb-full{width:100%;justify-content:center;}',
  '.wb-groupHead{display:flex;align-items:center;gap:8px;margin:14px 0 6px;}',
  '.wb-groupTitle{font-size:12px;font-weight:600;color:var(--dsw-alias-label-secondary);}',
  '.wb-l5Head{display:flex;align-items:center;gap:6px;margin:10px 0 4px;padding:0 4px;}',
  '.wb-l5Title{font-size:12px;font-weight:600;color:var(--dsw-alias-label-secondary);}',
  '.wb-l5Node{display:flex;align-items:center;gap:6px;padding:3px 8px;border-radius:8px;font-size:11px;line-height:17px;color:var(--dsw-alias-label-tertiary);cursor:pointer;}',
  '.wb-l5Node:hover{background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-primary);}',
  '.wb-l5NodeId{flex:none;font-weight:600;color:var(--dsw-alias-label-secondary);}',
  '.wb-l5Node[data-gate="true"]{color:var(--dsw-alias-state-warn-primary);}',
  '.wb-slotRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;}',
  '.wb-slotName{color:var(--dsw-alias-label-secondary);}',
  '.wb-modelName{color:var(--dsw-alias-label-tertiary);font-size:10px;}',
  '@media (max-width:1180px){.wb-flows{flex:0 0 210px;}.wb-side{flex:0 0 290px;}}',
  '@media (max-width:900px){.wb-page{flex-direction:column;overflow:auto;}.wb-body{flex-direction:column;overflow:visible;}.wb-flows,.wb-side{flex:0 0 auto;border:0;border-bottom:0.5px solid var(--dsw-alias-border-l4);}.wb-scroll{overflow:visible;}}',
].join('');

const STEP_FLOW = [
  { id: 'request', label: '写清一句话需求' },
  { id: 'flow', label: '选一条任务流作为底座' },
  { id: 'compose', label: '自动编排：补齐资源 / 模板 / 槽位 / 助理' },
  { id: 'test', label: 'AI 模拟测试：逐节点体检' },
  { id: 'repair', label: '补足细节：自动修可修的问题' },
  { id: 'confirm', label: '人工确认' },
  { id: 'publish', label: '发布为自动化任务' },
];

const STATUS_TONE = { draft: 'neutral', composed: 'info', testing: 'warn', ready: 'success', published: 'success' };
const STATUS_TEXT = { draft: '草稿', composed: '已编排', testing: '测试中', ready: '可发布', published: '已发布' };

function download(filename, text) {
  if (typeof document === 'undefined') return false;
  try {
    const blob = new Blob([text], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => URL.revokeObjectURL(url), 2000);
    return true;
  } catch {
    return false;
  }
}

/* ------------------------------------------------------------- 左：任务流 - */

/**
 * 左列：任务流（底库链 + 已入库流程）+ L5 任务树。
 * L5 树是 Excel 任务库口径（4 个 L5 任务 × 19 个节点），点节点即定位到编排里的该节点。
 */
function FlowColumn({ flows, l5Tree, selectedFlowId, activeNodeId, onPickFlow, onNewPlan, onPickNode }) {
  const [query, setQuery] = React.useState('');
  const q = query.trim().toLowerCase();
  const rows = flows.filter((flow) => !q || `${flow.title} ${flow.id}`.toLowerCase().includes(q));

  return h(
    'div',
    { className: 'wb-col wb-flows' },
    h(
      'div',
      { className: 'wb-scroll' },
      h(
        'div',
        { className: 'wb-inner' },
        h('div', { className: 'wb-headRow' }, h('span', { className: 'wb-colTitle' }, '任务流')),
        h('div', { className: 'wb-colHint' }, '左列：任务库的任务流 + L5 任务树'),
        h(S.SearchTools, { value: query, onChange: setQuery, placeholder: '搜索任务流' }),
        h(S.OutlineButton, { className: 'wb-full', onClick: onNewPlan }, '新建编排'),
        h('div', { style: { height: '8px' } }),
        rows.length
          ? rows.map((flow) =>
              h(
                'button',
                {
                  key: flow.id,
                  type: 'button',
                  className: 'wb-row',
                  'data-active': flow.id === selectedFlowId,
                  onClick: () => onPickFlow(flow),
                },
                h(
                  'span',
                  { className: 'wb-rowBody' },
                  h('span', { className: 'wb-rowTitle' }, flow.title),
                  h('span', { className: 'wb-rowMeta' }, `${flow.stats.nodes} 节点 · ${flow.stats.decisions} 决策点`),
                ),
                flow.origin === 'user' ? h(S.Badge, { tone: 'info' }, '自建') : null,
              ),
            )
          : h('div', { className: 'wb-empty' }, '没有匹配的任务流'),
        h('div', { className: 'wb-groupHead' }, h('span', { className: 'wb-groupTitle' }, 'L5 任务树')),
        h('div', { className: 'wb-colHint' }, '4 个 L5 任务 · 19 个任务节点'),
        l5Tree.map((task) =>
          h(
            'div',
            { key: task.id },
            h('div', { className: 'wb-l5Head' }, h('span', { className: 'wb-l5Title' }, `${task.id} ${task.name}`)),
            task.nodes.map((node) =>
              h(
                'div',
                {
                  key: node.id,
                  className: 'wb-l5Node',
                  'data-gate': node.gate ? 'true' : undefined,
                  title: node.core,
                  onClick: () => onPickNode(node.id),
                },
                h('span', { className: 'wb-l5NodeId' }, node.id),
                h('span', null, node.title),
                node.templates.length ? h('span', { className: 'wb-chipMeta' }, node.templates.join('/')) : null,
              ),
            ),
          ),
        ),
      ),
    ),
  );
}

/* --------------------------------------------------------- 中：资源矩阵 - */

/**
 * 两级资源选择器（V7）：第一级选归属（私有 / 公共），第二级选具体资源名。
 *
 *   私有 = 标记了「专用」+ 没有做任何标记的资源
 *   公共 = 标记了「通用」的资源
 *
 * pools: { private: [...], public: [...] }，每项 { id, label, scopeLabel? }
 */
function ScopePicker({ pools, boundIds, onPick, onClose, emptyText, readonly, access: accessProp, onAccessChange }) {
  const [accessLocal, setAccessLocal] = React.useState(pools.private.length ? 'private' : 'public');
  const access = accessProp || accessLocal;
  const setAccess = (key) => {
    setAccessLocal(key);
    if (onAccessChange) onAccessChange(key);
  };
  const list = (pools[access] || []).filter((item) => !boundIds.includes(item.id));
  return h(
    'div',
    { className: 'wb-picker' },
    h(
      'div',
      { className: 'wb-scopeTabs' },
      ['private', 'public'].map((key) =>
        h(
          'button',
          {
            key,
            type: 'button',
            className: 'wb-scopeTab',
            'data-active': access === key ? 'true' : undefined,
            onClick: () => setAccess(key),
          },
          `${key === 'private' ? '私有' : '公共'}（${(pools[key] || []).length}）`,
        ),
      ),
    ),
    h(
      'div',
      { className: 'wb-scopeHint' },
      access === 'private'
        ? '私有：标记了「专用」或没有做标记的资源，只服务本编排。'
        : '公共：标记了「通用」的资源，可跨编排复用。',
    ),
    list.length
      ? h(
          'div',
          { className: 'wb-pickList' },
          list.map((item) =>
            h(
              readonly
                ? 'div'
                : 'button',
              {
                key: item.id,
                ...(readonly
                  ? { className: 'wb-pickItem', 'data-readonly': 'true' }
                  : { type: 'button', className: 'wb-pickItem', onClick: () => onPick(item) }),
              },
              h('span', { className: 'wb-pickName' }, item.label),
              item.scopeLabel && item.scopeLabel !== '未标记'
                ? h('span', { className: 'wb-pickTag' }, item.scopeLabel)
                : null,
            ),
          ),
        )
      : h('div', { className: 'wb-empty' }, emptyText || '这一类下暂无可选资源'),
    h(
      'div',
      { className: 'wb-addRow' },
      h('button', { type: 'button', className: 'wb-addBtn', onClick: onClose }, '收起'),
    ),
  );
}

/**
 * 节点块：一个任务节点 × 三层绑定（资源层 / 模板层 / 槽位层）+ 助理。
 */
function NodeBlock({ row, slots, onBind, onUnbind, onAssignSlot, onUnassignSlot }) {
  const { node } = row;
  const [picking, setPicking] = React.useState('');

  const pool = (kind) => {
    if (kind === 'assistant') return workbench.assistantPool();
    if (kind === 'model') return workbench.modelPool();
    return workbench.resourcePool(kind);
  };

  const chip = (item, kind) =>
    h(
      'span',
      {
        key: `${kind}:${item.id}`,
        className: 'wb-chip',
        'data-missing': item.missing ? 'true' : undefined,
        'data-scope': item.scope === 'dedicated' ? 'dedicated' : undefined,
      },
      h('span', null, item.label),
      item.scope === 'dedicated' ? h('span', { className: 'wb-chipMeta' }, '专用') : null,
      h(
        'button',
        {
          type: 'button',
          className: 'wb-chipX',
          'aria-label': `移除 ${item.label}`,
          onClick: () => onUnbind(node.id, kind, item.id),
        },
        '×',
      ),
    );

  const renderGroup = (kind, title) => {
    const group = row.resources.find((item) => item.kind === kind);
    if (!group) return null;
    return h(
      'div',
      { key: kind },
      h('div', { className: 'wb-colHead' }, title),
      group.items.length
        ? h('div', { className: 'wb-chipList' }, group.items.map((item) => chip(item, kind)))
        : h('div', { className: 'wb-empty' }, '未绑定'),
      h(
        'div',
        { className: 'wb-addRow' },
        h(
          'button',
          {
            type: 'button',
            className: 'wb-addBtn',
            onClick: () => setPicking(picking === kind ? '' : kind),
          },
          picking === kind ? '收起' : '+ 绑定',
        ),
      ),
      picking === kind
        ? h(ScopePicker, {
            pools: pool(kind),
            boundIds: group.items.map((bound) => bound.id),
            onPick: (item) => {
              onBind(node.id, kind, item.id);
              setPicking('');
            },
            onClose: () => setPicking(''),
          })
        : null,
    );
  };

  const assistantGroup = row.assistants || [];
  const slotRow = (row.slots || []).filter((item) => item.assigned);

  return h(
    'div',
    { className: 'wb-node' },
    h(
      'div',
      { className: 'wb-nodeHead' },
      h('span', { className: 'wb-nodeTitle' }, node.id),
      h('span', { className: 'wb-nodeTitle' }, node.title),
      h(S.Badge, { tone: node.gate ? 'warn' : 'neutral' }, node.who),
      node.gate ? h(S.Badge, { tone: 'warn' }, '决策点') : null,
    ),
    node.core ? h('div', { className: 'wb-nodeCore' }, node.core) : null,
    h(
      'div',
      { className: 'wb-grid' },
      h('div', null, renderGroup('skill', '技能（怎么做）'), renderGroup('knowledge', '知识（依据什么）')),
      h('div', null, renderGroup('tool', '工具（调什么）'), renderGroup('template', '模板（做成什么样）')),
    ),
    h(
      'div',
      { style: { marginTop: '8px' } },
      h('div', { className: 'wb-colHead' }, '模型（用什么脑子做）'),
      slotRow.length
        ? h(
            'div',
            { className: 'wb-chipList' },
            slotRow.map((item) => {
              const slot = slots.find((s) => s.id === item.id);
              return h(
                'span',
                { key: item.id, className: 'wb-chip', 'data-layer': 'slot' },
                h('span', { className: 'wb-slotName' }, `${item.id} ${slot ? slot.label : ''}`.trim()),
                h('span', { className: 'wb-modelName' }, item.modelName || ''),
                h(
                  'button',
                  {
                    type: 'button',
                    className: 'wb-chipX',
                    'aria-label': `撤销 ${item.id}`,
                    onClick: () => onUnassignSlot(node.id, item.id),
                  },
                  '×',
                ),
              );
            }),
          )
        : h('div', { className: 'wb-empty' }, '未分配模型'),
      h(
        'div',
        { className: 'wb-addRow' },
        h(
          'button',
          {
            type: 'button',
            className: 'wb-addBtn',
            onClick: () => setPicking(picking === 'model' ? '' : 'model'),
          },
          picking === 'model' ? '收起' : '+ 绑定模型',
        ),
      ),
      picking === 'model'
        ? h(ScopePicker, {
            pools: pool('model'),
            boundIds: slotRow.map((item) => item.id),
            onPick: (item) => {
              onAssignSlot(node.id, item.id);
              setPicking('');
            },
            onClose: () => setPicking(''),
            emptyText: '这一类下暂无可选模型',
          })
        : null,
    ),
    h(
      'div',
      { style: { marginTop: '8px' } },
      h('div', { className: 'wb-colHead' }, '助理（谁来做 / 谁签字）'),
      assistantGroup.length
        ? h('div', { className: 'wb-chipList' }, assistantGroup.map((item) => chip(item, 'assistant')))
        : h('div', { className: 'wb-empty' }, '未绑定助理'),
      h(
        'div',
        { className: 'wb-addRow' },
        h(
          'button',
          {
            type: 'button',
            className: 'wb-addBtn',
            onClick: () => setPicking(picking === 'assistant' ? '' : 'assistant'),
          },
          picking === 'assistant' ? '收起' : '+ 绑定助理',
        ),
      ),
      picking === 'assistant'
        ? h(ScopePicker, {
            pools: pool('assistant'),
            boundIds: assistantGroup.map((item) => item.id),
            onPick: (item) => {
              onBind(node.id, 'assistant', item.id);
              setPicking('');
            },
            onClose: () => setPicking(''),
            emptyText: '这一类下暂无可选助理',
          })
        : null,
    ),
    node.outputs.length ? h('div', { className: 'wb-nodeCore' }, `产出：${node.outputs.join('、')}`) : null,
    node.gate ? h('div', { className: 'wb-nodeCore' }, `决策点：${node.gate.label}｜${node.gate.rule}`) : null,
  );
}

function MatrixColumn({ plan, slots, onBind, onUnbind, onAssignSlot, onUnassignSlot }) {
  if (!plan || !plan.nodes.length) {
    return h(
      'div',
      { className: 'wb-col wb-matrix' },
      h(
        'div',
        { className: 'wb-scroll' },
        h(
          'div',
          { className: 'wb-inner' },
          h('div', { className: 'wb-headRow' }, h('span', { className: 'wb-colTitle' }, '任务节点对齐')),
          h(
            'div',
            { className: 'wb-colHint' },
            '中列：资源 / 模板 / 槽位对齐横向任务节点；右列：助理对齐横向任务节点',
          ),
          h('div', { className: 'wb-empty' }, '在左侧挑一条任务流，节点会铺到这里。'),
        ),
      ),
    );
  }

  const resourceRows = workbench.resourceMatrix(plan);
  const assistantRows = workbench.assistantMatrix(plan);
  const slotRows = workbench.slotMatrix(plan);
  const merged = plan.nodes.map((node, index) => ({
    node,
    resources: resourceRows[index] ? resourceRows[index].resources : [],
    assistants: assistantRows[index] ? assistantRows[index].assistants : [],
    slots: slotRows[index] ? slotRows[index].slots : [],
  }));

  return h(
    'div',
    { className: 'wb-col wb-matrix' },
    h(
      'div',
      { className: 'wb-scroll' },
      h(
        'div',
        { className: 'wb-inner' },
        h('div', { className: 'wb-headRow' }, h('span', { className: 'wb-colTitle' }, '任务节点对齐')),
        h('div', { className: 'wb-colHint' }, '每个任务节点绑三层：资源（技能/知识/工具）· 模板（产出契约）· 槽位（模型）'),
        merged.map((row) =>
          h(NodeBlock, {
            key: row.node.id,
            row,
            slots,
            onBind,
            onUnbind,
            onAssignSlot,
            onUnassignSlot,
          }),
        ),
      ),
    ),
  );
}

/* ------------------------------------------------- 资源池（私有 / 公共） - */

const POOL_KINDS = [
  { kind: 'skill', label: '技能' },
  { kind: 'knowledge', label: '知识' },
  { kind: 'tool', label: '工具' },
  { kind: 'template', label: '模板' },
  { kind: 'model', label: '模型' },
  { kind: 'assistant', label: '助理' },
];

/** 资源池总览：每一类按「私有 / 公共」两级陈列，点开可看具体资源名。 */
function PoolPanel() {
  const [open, setOpen] = React.useState(null);

  const poolsOf = (kind) => {
    if (kind === 'assistant') return workbench.assistantPool();
    if (kind === 'model') return workbench.modelPool();
    return workbench.resourcePool(kind);
  };

  return h(
    'div',
    null,
    h('div', { className: 'wb-groupHead' }, h('span', { className: 'wb-groupTitle' }, '资源池（私有 / 公共）')),
    h('div', { className: 'wb-colHint' }, '编排时先选归属，再从该归属下选具体资源名'),
    h(
      'div',
      { className: 'wb-poolTable' },
      POOL_KINDS.map((entry) => {
        const pools = poolsOf(entry.kind);
        return h(
          'div',
          { key: entry.kind, className: 'wb-poolRow' },
          h('span', { className: 'wb-poolKind' }, entry.label),
          ['private', 'public'].map((access) =>
            h(
              'button',
              {
                key: access,
                type: 'button',
                className: 'wb-poolCell',
                'data-access': access,
                onClick: () =>
                  setOpen(open && open.kind === entry.kind && open.access === access ? null : { kind: entry.kind, access }),
              },
              `${access === 'private' ? '私有' : '公共'} ${(pools[access] || []).length}`,
            ),
          ),
        );
      }),
    ),
    open
      ? h(ScopePicker, {
          pools: poolsOf(open.kind),
          boundIds: [],
          onPick: () => {},
          onClose: () => setOpen(null),
          emptyText: '这一类下暂无可选资源',
          readonly: true,
          access: open.access,
          onAccessChange: (access) => setOpen({ kind: open.kind, access }),
        })
      : null,
  );
}

/* -------------------------------------------------------- 右：测试与发布 - */

function SideColumn({ plan, onCompose, onTest, onRepair, onPublish, onDelete, published, pushToast }) {
  const latest = plan && plan.tests && plan.tests[0];
  const errors = latest ? latest.errors : 0;
  const warnings = latest ? latest.warnings : 0;
  const canPublish = Boolean(latest && errors === 0);
  const usedSlots = plan ? workbench.modelsInPlan(plan) : [];

  const stepState = (id) => {
    if (!plan) return '';
    if (id === 'request') return plan.request ? 'done' : 'active';
    if (id === 'flow') return plan.nodes.length ? 'done' : '';
    if (id === 'compose') return plan.bindings.length ? 'done' : plan.nodes.length ? 'active' : '';
    if (id === 'test') return latest ? 'done' : plan.bindings.length ? 'active' : '';
    if (id === 'repair') {
      if (!latest) return '';
      if (errors > 0) return 'active';
      return 'done';
    }
    if (id === 'confirm') return canPublish ? 'active' : '';
    if (id === 'publish') return plan.status === 'published' ? 'done' : '';
    return '';
  };

  const doPublish = () => {
    if (!plan) return;
    const result = onPublish();
    if (result && result.ok === false) {
      pushToast(result.error || '发布失败', 'error');
      return;
    }
    pushToast('已发布为自动化任务');
  };

  return h(
    'div',
    { className: 'wb-col wb-side' },
    h(
      'div',
      { className: 'wb-scroll' },
      h(
        'div',
        { className: 'wb-inner' },
        h(PoolPanel),
        h('div', { className: 'wb-headRow' }, h('span', { className: 'wb-colTitle' }, '编排流程')),
        h(
          'div',
          null,
          STEP_FLOW.map((step, index) =>
            h(
              'div',
              { key: step.id, className: 'wb-step', 'data-state': stepState(step.id) },
              h('span', { className: 'wb-stepDot' }, String(index + 1)),
              h('span', null, step.label),
            ),
          ),
        ),
        h('div', { className: 'wb-groupHead' }, h('span', { className: 'wb-groupTitle' }, '动作')),
        h(
          S.PrimaryButton,
          { className: 'wb-full', onClick: onCompose, disabled: !plan || !plan.nodes.length },
          '自动编排',
        ),
        h(S.OutlineButton, { className: 'wb-full', onClick: onTest, disabled: !plan || !plan.nodes.length }, 'AI 模拟测试'),
        h(S.OutlineButton, { className: 'wb-full', onClick: onRepair, disabled: !latest }, '补足细节'),
        h(S.OutlineButton, { className: 'wb-full', onClick: doPublish, disabled: !canPublish }, '发布为自动化任务'),
        plan && plan.publishedId
          ? h(S.OutlineButton, { className: 'wb-full', danger: true, onClick: onDelete }, '删除编排')
          : null,
        usedSlots.length
          ? h(
              'div',
              null,
              h('div', { className: 'wb-groupHead' }, h('span', { className: 'wb-groupTitle' }, '用到的模型')),
              usedSlots.map((slot) =>
                h(
                  'div',
                  { key: slot.id, className: 'wb-stat' },
                  h('span', null, `${slot.id} ${slot.label}`),
                  h('b', null, `${slot.nodes.length} 个节点`),
                ),
              ),
              h('div', { className: 'wb-colHint' }, usedSlots.map((slot) => slot.modelName).join(' / ')),
            )
          : null,
        h('div', { className: 'wb-groupHead' }, h('span', { className: 'wb-groupTitle' }, '体检')),
        latest
          ? h(
              'div',
              null,
              h('div', { className: 'wb-stat' }, h('span', null, '错误'), h('b', null, String(errors))),
              h('div', { className: 'wb-stat' }, h('span', null, '警告'), h('b', null, String(warnings))),
              h('div', { className: 'wb-stat' }, h('span', null, '节点'), h('b', null, String(latest.nodeCount))),
              h('div', { className: 'wb-stat' }, h('span', null, '绑定'), h('b', null, String(latest.bindingCount))),
              h('div', { className: 'wb-stat' }, h('span', null, '槽位'), h('b', null, String(latest.slotCount))),
            )
          : h('div', { className: 'wb-empty' }, '还没有测试记录'),
        latest && latest.issues.length
          ? h(
              'div',
              null,
              h(
                'div',
                { className: 'wb-groupHead' },
                h('span', { className: 'wb-groupTitle' }, `问题（${latest.issues.length}）`),
              ),
              latest.issues.map((issue, index) =>
                h(
                  'div',
                  { key: `${issue.code}-${index}`, className: 'wb-issue', 'data-level': issue.level },
                  h('div', { className: 'wb-issueMsg' }, issue.message),
                  h('div', { className: 'wb-issueFix' }, issue.fix),
                ),
              ),
            )
          : null,
        h(
          'div',
          { className: 'wb-groupHead' },
          h('span', { className: 'wb-groupTitle' }, `已发布自动化任务（${published.length}）`),
        ),
        published.length
          ? published.map((item) =>
              h(
                'div',
                { key: item.id, className: 'wb-stat' },
                h('span', null, item.name),
                h('b', null, S.when(item.publishedAt)),
              ),
            )
          : h('div', { className: 'wb-empty' }, '还没有发布'),
        published.length
          ? h(
              S.OutlineButton,
              {
                className: 'wb-full',
                onClick: () => {
                  const ok = download(
                    `${published[0].name || 'automation'}.json`,
                    JSON.stringify(workbench.contract(published[0]), null, 2),
                  );
                  pushToast(ok ? '已导出契约' : '导出失败', ok ? 'info' : 'error');
                },
              },
              '导出契约',
            )
          : null,
      ),
    ),
  );
}

/* ---------------------------------------------------------------- 主体 - */

function Manager() {
  const [planId, setPlanId] = React.useState('');
  const [flowId, setFlowId] = React.useState('');
  const [activeNodeId, setActiveNodeId] = React.useState('');
  const [toastView, pushToast] = useToast();
  const [, refresh] = React.useState(0);
  const [navTarget] = nav.useNav('workbench');

  const force = () => refresh((n) => n + 1);

  const plans = workbench.listPlans();
  const published = workbench.listPublished();
  const flows = tasklib.listFlows();
  const l5Tree = tasklib.l5TaskTree();
  const slots = registry.modelSlots();

  React.useEffect(() => {
    if (!navTarget) return;
    if (navTarget.planId) {
      const found = workbench.getPlan(navTarget.planId);
      if (found) {
        setPlanId(found.id);
        return;
      }
    }
    if (navTarget.prefill && Array.isArray(navTarget.prefill.assistants) && navTarget.prefill.assistants.length) {
      /* 从助理库跳来：开一条新编排并把该助理绑到所有节点 */
      const created = workbench.createPlan({ name: '新编排' });
      const flow = tasklib.listFlows()[0];
      if (flow) {
        workbench.updatePlan(created.id, { flowId: flow.id });
        const filled = workbench.getPlan(created.id);
        for (const node of filled.nodes) {
          for (const assistantId of navTarget.prefill.assistants) {
            workbench.bind(filled.id, node.id, 'assistant', assistantId);
          }
        }
      }
      setPlanId(created.id);
      force();
      pushToast('已开好编排并挂上这个助理');
    }
  }, [navTarget && navTarget.seq]);

  const plan = plans.find((item) => item.id === planId) || plans[0] || null;

  React.useEffect(() => {
    if (plan) setFlowId(plan.flowId);
  }, [plan && plan.id]);

  const setRequest = (text) => {
    if (!plan) return;
    workbench.updatePlan(plan.id, { request: text });
    force();
  };

  const pickFlow = (flow) => {
    if (!plan || plan.flowId !== flow.id) {
      const created = workbench.createPlan({ flowId: flow.id, name: `${flow.title} 自动化` });
      setPlanId(created.id);
      setFlowId(flow.id);
      force();
      pushToast('已按这条任务流开好编排');
      return;
    }
    setFlowId(flow.id);
  };

  const newPlan = () => {
    const created = workbench.createPlan({ name: '新编排' });
    setPlanId(created.id);
    setFlowId('');
    force();
    pushToast('已新建编排，去左列挑一条任务流');
  };

  const compose = () => {
    if (!plan) return;
    const result = workbench.autoCompose(plan.id);
    if (!result.ok) {
      pushToast(result.error || '自动编排失败', 'error');
      return;
    }
    force();
    pushToast(
      `自动编排完成：补齐 ${result.added.resources} 项资源、${result.added.assistants} 个助理、${result.added.slots} 个模型槽位`,
    );
  };

  const test = () => {
    if (!plan) return;
    const result = workbench.simulate(plan.id);
    if (!result.ok) {
      pushToast(result.error || '测试失败', 'error');
      return;
    }
    force();
    const record = result.test;
    pushToast(
      record.errors
        ? `模拟测试发现 ${record.errors} 个错误、${record.warnings} 个警告`
        : `模拟测试通过（${record.warnings} 个警告）`,
      record.errors ? 'error' : 'info',
    );
  };

  const repair = () => {
    if (!plan) return;
    const result = workbench.repair(plan.id);
    if (!result.ok) {
      pushToast(result.error || '补足失败', 'error');
      return;
    }
    force();
    pushToast(result.fixed.length ? `已补足 ${result.fixed.length} 处` : '没有可自动补足的问题');
  };

  const publish = () => {
    if (!plan) return { ok: false, error: '没有编排' };
    return workbench.publish(plan.id, { confirmed: true });
  };

  const remove = () => {
    if (!plan) return;
    const result = workbench.removePlan(plan.id);
    if (!result.ok) {
      pushToast(result.error || '删除失败', 'error');
      return;
    }
    setPlanId('');
    force();
    pushToast('已删除编排');
  };

  const bind = (nodeId, kind, id) => {
    if (!plan) return;
    const result = workbench.bind(plan.id, nodeId, kind, id);
    if (!result.ok) {
      pushToast(result.error || '绑定失败', 'error');
      return;
    }
    force();
  };

  const unbind = (nodeId, kind, id) => {
    if (!plan) return;
    const result = workbench.unbind(plan.id, nodeId, kind, id);
    if (!result.ok) {
      pushToast(result.error || '解绑失败', 'error');
      return;
    }
    force();
  };

  const assignSlot = (nodeId, slotId) => {
    if (!plan) return;
    const result = workbench.assignSlot(plan.id, nodeId, slotId);
    if (!result.ok) {
      pushToast(result.error || '分配槽位失败', 'error');
      return;
    }
    force();
  };

  const unassignSlot = (nodeId, slotId) => {
    if (!plan) return;
    const result = workbench.unassignSlot(plan.id, nodeId, slotId);
    if (!result.ok) {
      pushToast(result.error || '撤销槽位失败', 'error');
      return;
    }
    force();
  };

  return h(
    'div',
    { className: 'wb-page' },
    h('style', { 'data-wb': 'style' }, CSS),
    h(
      'div',
      { className: 'wb-topbar' },
      h('span', { className: 'wb-topTitle' }, '工作台'),
      h('span', { className: 'wb-topHint' }, '把任务流、资源、助理编排成一条可发布的自动化任务'),
      plan
        ? h(
            'span',
            { className: 'wb-topStatus' },
            h(S.Badge, { tone: STATUS_TONE[plan.status] || 'neutral' }, STATUS_TEXT[plan.status] || plan.status),
            h('span', { className: 'wb-topPlanName' }, plan.name),
          )
        : null,
    ),
    plan
      ? h(
          'div',
          { className: 'wb-request' },
          h('span', { className: 'wb-requestLabel' }, '一句话需求'),
          h('input', {
            className: 'wb-requestInput',
            value: plan.request || '',
            placeholder: '例如：把这批 30 张业务表挂到业务数据目录，产出变更申请和导入清单两张单据',
            'aria-label': '一句话需求',
            onChange: (event) => setRequest(event.target.value),
          }),
        )
      : null,
    h(
      'div',
      { className: 'wb-body' },
      h(FlowColumn, {
        flows,
        l5Tree,
        selectedFlowId: flowId,
        activeNodeId,
        onPickFlow: pickFlow,
        onNewPlan: newPlan,
        onPickNode: setActiveNodeId,
      }),
      h(MatrixColumn, { plan, slots, onBind: bind, onUnbind: unbind, onAssignSlot: assignSlot, onUnassignSlot: unassignSlot }),
      h(SideColumn, {
        plan,
        published,
        pushToast,
        onCompose: compose,
        onTest: test,
        onRepair: repair,
        onPublish: publish,
        onDelete: remove,
      }),
    ),
    toastView,
  );
}

module.exports = { Manager, CSS };
