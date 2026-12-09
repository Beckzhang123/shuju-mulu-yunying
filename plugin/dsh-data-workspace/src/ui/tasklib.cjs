'use strict';

/**
 * 任务库 · 流程拆解工作台。
 *
 * 作用：把一个复杂任务，通过与 AI 交互，拆成 L4 → L5 → S 节点的可重复执行流程，
 * 并在关键节点设置决策点（门）。AI 负责想细，人负责审核。
 *
 * 左：流程库（我的流程 / 底库流程 / 待审草案）；右：拆解工作台（逐节点审核）或流程只读视图。
 */
const React = require('react');
const { h, useToast } = require('./base.cjs');
const S = require('./shell.cjs');
const overlay = require('../engine/overlay.cjs');
const registry = require('../engine/registry.cjs');
const nav = require('./nav.cjs');
const tasklib = require('../engine/tasklib.cjs');

const CSS = [
  '.tl-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:2px 0 14px;font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.tl-note{font-size:12px;line-height:19px;color:var(--dsw-alias-label-tertiary);margin:2px 0 12px;}',
  '.tl-group{margin:18px 0 8px;}',
  '.tl-groupHead{display:flex;align-items:center;gap:8px;margin:0 0 8px;}',
  '.tl-groupHead::after{content:"";flex:1;height:0.5px;background:var(--dsw-alias-border-l3);}',
  '.tl-groupId{font-size:12px;font-weight:600;color:var(--dsw-alias-label-secondary);}',
  '.tl-groupTitle{font-size:13px;color:var(--dsw-alias-label-primary);}',
  '.tl-groupGoal{font-size:12px;color:var(--dsw-alias-label-tertiary);margin:0 0 8px;}',
  '.tl-card{border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;padding:11px 12px;margin-bottom:8px;background:transparent;}',
  '.tl-card[data-status="approved"]{border-color:color-mix(in srgb, var(--dsw-alias-state-success-primary) 45%, var(--dsw-alias-border-l3));}',
  '.tl-card[data-status="rejected"]{border-color:color-mix(in srgb, var(--dsw-alias-state-error-primary) 45%, var(--dsw-alias-border-l3));opacity:0.72;}',
  '.tl-cardTop{display:flex;align-items:flex-start;gap:9px;}',
  '.tl-seq{flex:none;min-width:30px;height:24px;padding:0 6px;border-radius:8px;display:inline-flex;align-items:center;justify-content:center;font-size:11px;font-weight:600;background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-secondary);}',
  '.tl-cardBody{flex:1;min-width:0;}',
  '.tl-title{font-size:13px;line-height:20px;color:var(--dsw-alias-label-primary);}',
  '.tl-core{font-size:12px;line-height:19px;color:var(--dsw-alias-label-tertiary);margin-top:3px;}',
  '.tl-tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;}',
  '.tl-actions{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;}',
  '.tl-gateBox{margin-top:8px;padding:8px 10px;border-radius:10px;background:color-mix(in srgb, var(--dsw-alias-state-warn-primary) 10%, transparent);font-size:12px;line-height:19px;color:var(--dsw-alias-label-secondary);}',
  '.tl-gateBox b{color:var(--dsw-alias-state-warn-primary);}',
  '.tl-out{margin:6px 0 0;padding-left:16px;font-size:12px;line-height:19px;color:var(--dsw-alias-label-tertiary);}',
  '.tl-edit{margin-top:10px;padding-top:10px;border-top:0.5px solid var(--dsw-alias-border-l3);}',
  '.tl-prompt{font-size:12px;line-height:20px;color:var(--dsw-alias-label-secondary);background:var(--dsw-alias-interactive-bg-hover);border-radius:10px;padding:10px 12px;white-space:pre-wrap;max-height:220px;overflow:auto;}',
  '.tl-empty{padding:14px;border-radius:12px;border:0.5px dashed var(--dsw-alias-border-l3);font-size:12px;line-height:20px;color:var(--dsw-alias-label-tertiary);}',
  '.tl-back{display:inline-flex;align-items:center;gap:4px;margin:0 0 12px;padding:0;border:0;background:transparent;color:var(--dsw-alias-label-secondary);font:inherit;font-size:12px;cursor:pointer;}',
  '.tl-back:hover{color:var(--dsw-alias-label-primary);}',
  '.tl-chip{display:inline-flex;align-items:center;gap:4px;padding:3px 9px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:999px;background:transparent;color:var(--dsw-alias-label-secondary);font-size:12px;line-height:18px;cursor:pointer;font-family:inherit;}',
  '.tl-chip:hover{border-color:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-state-business-primary);}',
].join('');

const STATUS_TONE = { pending: 'neutral', approved: 'success', rejected: 'danger' };
const STATUS_TEXT = { pending: '待审核', approved: '已通过', rejected: '已驳回' };
const WHO_OPTIONS = ['自动', '人·单签', '人·双签'];

function whoTone(who) {
  const text = String(who || '');
  if (text.includes('双签')) return 'danger';
  if (text.includes('人')) return 'warn';
  return 'neutral';
}

function gateTone(node) {
  if (!node || !node.gate) return null;
  const signers = (node.gate.signers || []).length;
  return signers > 1 ? 'danger' : 'warn';
}

function copyText(text) {
  try {
    if (typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text);
      return true;
    }
  } catch (_) {
    /* 忽略 */
  }
  return false;
}

/* ------------------------------------------------------------ 节点卡片 - */

function NodeCard({ draft, group, node, onReview, onOpenEditor, onMove, editing, editor }) {
  const isGate = Boolean(node.gate);
  return h(
    'div',
    { className: 'tl-card', 'data-status': node.status },
    h(
      'div',
      { className: 'tl-cardTop' },
      h('span', { className: 'tl-seq' }, node.id),
      h(
        'span',
        { className: 'tl-cardBody' },
        h('span', { className: 'tl-title' }, node.title),
        node.core ? h('span', { className: 'tl-core' }, node.core) : null,
        h(
          'span',
          { className: 'tl-tags' },
          h(S.Badge, { tone: whoTone(node.who) }, node.who || '自动'),
          h(S.Badge, { tone: STATUS_TONE[node.status] || 'neutral' }, STATUS_TEXT[node.status] || '待审核'),
          isGate ? h(S.Badge, { tone: gateTone(node) }, node.gate.label || '决策点') : null,
          (node.skills || []).slice(0, 3).map((id) => {
            const hit = registry.resolveAny(id);
            return hit ? h(S.Badge, { key: id }, hit.label) : null;
          }),
        ),
      ),
    ),
    isGate
      ? h(
          'div',
          { className: 'tl-gateBox' },
          h('b', null, `${node.gate.label || '决策点'}`),
          node.gate.rule ? ` · ${node.gate.rule}` : '',
          (node.gate.signers || []).length ? ` · 签署：${node.gate.signers.join('、')}` : '',
        )
      : null,
    (node.outputs || []).length
      ? h('ul', { className: 'tl-out' }, node.outputs.map((output, index) => h('li', { key: index }, output)))
      : null,
    h(
      'div',
      { className: 'tl-actions' },
      h(S.OutlineButton, { size: 'sm', onClick: () => onReview(node, 'approved') }, '通过'),
      h(S.OutlineButton, { size: 'sm', onClick: () => onReview(node, 'rejected') }, '驳回'),
      h(S.OutlineButton, { size: 'sm', onClick: () => onOpenEditor(node) }, editing ? '收起' : '编辑'),
      h(S.OutlineButton, { size: 'sm', onClick: () => onMove(node, 'up') }, '上移'),
      h(S.OutlineButton, { size: 'sm', onClick: () => onMove(node, 'down') }, '下移'),
    ),
    editing ? editor : null,
  );
}

/* ---------------------------------------------------------- 节点编辑器 - */

function NodeEditor({ draft, group, node, onClose }) {
  const [who, setWho] = React.useState(node.who || '自动');
  const [gate, setGate] = React.useState(Boolean(node.gate));
  const [gateLabel, setGateLabel] = React.useState((node.gate && node.gate.label) || '决策点');
  const [gateRule, setGateRule] = React.useState((node.gate && node.gate.rule) || '');
  const [signers, setSigners] = React.useState(((node.gate && node.gate.signers) || []).join('、'));
  const [outputs, setOutputs] = React.useState((node.outputs || []).join('、'));
  const [core, setCore] = React.useState(node.core || '');

  const save = () => {
    tasklib.updateNode(draft.id, group.id, node.id, {
      core,
      who,
      outputs: outputs.split(/[、,，;；\n]/).map((item) => item.trim()).filter(Boolean),
      gate: gate ? { label: gateLabel, rule: gateRule, signers: signers.split(/[、,，;；\n]/).map((item) => item.trim()).filter(Boolean) } : null,
    });
    onClose();
  };

  return h(
    'div',
    { className: 'tl-edit' },
    h(S.InlineEditRow, { label: '节点名', value: node.title, placeholder: '未命名节点', onSave: (value) => tasklib.updateNode(draft.id, group.id, node.id, { title: value }) }),
    h(S.InlineEditRow, { label: '核心动作', value: core, multiline: true, placeholder: '这一步具体做什么', onSave: setCore }),
    h(
      'div',
      { className: 'ws-fieldRow' },
      h('span', { className: 'ws-fieldLabel' }, '谁做'),
      h(
        'span',
        { className: 'ws-fieldBody' },
        h(
          'span',
          { className: 'ws-chips' },
          WHO_OPTIONS.map((option) =>
            h(
              'button',
              {
                key: option,
                type: 'button',
                className: 'ws-chip',
                'data-active': who === option,
                onClick: () => setWho(option),
              },
              option,
            ),
          ),
        ),
      ),
    ),
    h(
      'div',
      { className: 'ws-fieldRow' },
      h('span', { className: 'ws-fieldLabel' }, '决策点'),
      h(
        'span',
        { className: 'ws-fieldBody' },
        h(
          'span',
          { className: 'ws-chips' },
          h('button', { type: 'button', className: 'ws-chip', 'data-active': gate, onClick: () => setGate(true) }, '设'),
          h('button', { type: 'button', className: 'ws-chip', 'data-active': !gate, onClick: () => setGate(false) }, '不设'),
        ),
      ),
    ),
    gate
      ? h(
          React.Fragment,
          null,
          h(S.InlineEditRow, { label: '决策点名', value: gateLabel, placeholder: '如：决策点一', onSave: setGateLabel }),
          h(S.InlineEditRow, { label: '放行条件', value: gateRule, placeholder: '满足什么才能往下走', onSave: setGateRule }),
          h(S.InlineEditRow, { label: '签署人', value: signers, placeholder: '多人用、分隔', onSave: setSigners }),
        )
      : null,
    h(S.InlineEditRow, { label: '产出物', value: outputs, placeholder: '多个用、分隔', onSave: setOutputs }),
    h(
      'div',
      { className: 'tl-actions' },
      h(S.PrimaryButton, { onClick: save }, '保存节点'),
      h(S.OutlineButton, { onClick: onClose }, '取消'),
    ),
  );
}

/* ------------------------------------------------------------ 拆解工作台 - */

function DraftDetail({ draft, onRefresh, onOpenFlow, onDelete }) {
  const [toast, pushToast] = useToast();
  const [editing, setEditing] = React.useState('');
  const [showPrompt, setShowPrompt] = React.useState(false);
  const [importText, setImportText] = React.useState('');
  const [importOpen, setImportOpen] = React.useState(false);
  const stats = tasklib.draftStats(draft);

  const review = (node, status) => {
    const group = draft.l5.find((item) => item.nodes.some((n) => n.id === node.id));
    tasklib.reviewNode(draft.id, group.id, node.id, status);
    onRefresh();
  };

  const move = (group, node, dir) => {
    tasklib.moveNode(draft.id, group.id, node.id, dir);
    onRefresh();
  };

  const remove = (group, node) => {
    tasklib.removeNode(draft.id, group.id, node.id);
    setEditing('');
    onRefresh();
  };

  const add = (group) => {
    const result = tasklib.addNode(draft.id, group.id, { id: `S${group.nodes.length + 1}`, title: '新节点', core: '' });
    if (result.ok) {
      onRefresh();
      setEditing(result.draft.l5.find((g) => g.id === group.id).nodes.slice(-1)[0].id);
    }
  };

  const publish = () => {
    const result = tasklib.publishDraft(draft.id);
    if (!result.ok) {
      pushToast(result.error || '入库失败', 'error');
      return;
    }
    pushToast('已入库，可在「我的流程」里查看');
    onRefresh();
    onOpenFlow(result.flow.id);
  };

  const prompt = tasklib.requestPrompt(draft.source || draft.title);

  return h(
    S.Detail,
    { onClose: onDelete },
    h(S.DetailTitle, { title: draft.title }, h(S.Badge, { tone: 'warn' }, '待审核草案')),
    h(
      'div',
      { className: 'tl-meta' },
      h('span', null, draft.level || 'L4'),
      h('span', null, `${stats.nodes} 个节点`),
      h('span', null, `${stats.decisions} 个决策点`),
      h('span', null, `已审 ${stats.approved + stats.rejected}/${stats.nodes}`),
      h(S.Badge, { tone: draft.origin === 'pasted' ? 'success' : 'neutral' }, draft.origin === 'pasted' ? 'AI 拆解' : '本机骨架'),
    ),
    draft.source ? h('div', { className: 'tl-note' }, `原始任务：${draft.source}`) : null,
    h(
      'div',
      { className: 'tl-actions' },
      h(S.OutlineButton, { size: 'sm', onClick: () => setShowPrompt(!showPrompt) }, showPrompt ? '收起拆解请求' : '生成拆解请求'),
      h(S.OutlineButton, { size: 'sm', onClick: () => setImportOpen(true) }, '粘贴 AI 拆解结果'),
      h(
        S.OutlineButton,
        {
          size: 'sm',
          onClick: () => {
            if (copyText(prompt)) pushToast('拆解请求已复制，去对话里让 AI 拆');
            else {
              setShowPrompt(true);
              pushToast('浏览器不允许自动复制，请手动选中下方文本复制');
            }
          },
        },
        '复制拆解请求',
      ),
      h(S.PrimaryButton, { size: 'sm', onClick: publish, disabled: stats.pending > 0 }, '审核通过后入库'),
    ),
    showPrompt
      ? h(
          'div',
          { style: { marginTop: '10px' } },
          h('div', { className: 'tl-prompt' }, prompt),
        )
      : null,
    draft.l5.map((group) =>
      h(
        'div',
        { key: group.id, className: 'tl-group' },
        h(
          'div',
          { className: 'tl-groupHead' },
          h('span', { className: 'tl-groupId' }, group.id),
          h('span', { className: 'tl-groupTitle' }, group.title),
        ),
        group.goal ? h('div', { className: 'tl-groupGoal' }, group.goal) : null,
        h(
          'div',
          { className: 'tl-actions', style: { margin: '0 0 8px' } },
          h(S.OutlineButton, { size: 'sm', onClick: () => { tasklib.reviewGroup(draft.id, group.id, 'approved'); onRefresh(); } }, '整组通过'),
          h(S.OutlineButton, { size: 'sm', onClick: () => { tasklib.reviewGroup(draft.id, group.id, 'rejected'); onRefresh(); } }, '整组驳回'),
          h(S.OutlineButton, { size: 'sm', onClick: () => add(group) }, '加节点'),
        ),
        group.nodes.map((node) =>
          h(NodeCard, {
            key: node.id,
            draft,
            group,
            node,
            onReview: (target, status) => review(target, status),
            onOpenEditor: (target) => setEditing(editing === target.id ? '' : target.id),
            onMove: (target, dir) => {
              const owner = draft.l5.find((item) => item.nodes.some((n) => n.id === target.id));
              if (owner) move(owner, target, dir);
            },
            editing: editing === node.id,
            editor: h(NodeEditor, {
              draft,
              group,
              node,
              onClose: () => {
                setEditing('');
                onRefresh();
              },
            }),
          }),
        ),
      ),
    ),
    h(
      'div',
      { className: 'tl-actions', style: { marginTop: '14px' } },
      h(S.OutlineButton, { size: 'sm', danger: true, onClick: onDelete }, '删除草案'),
    ),
    h(
      S.FormDialog,
      {
        open: importOpen,
        title: '粘贴 AI 拆解结果',
        subtitle: '把对话里 AI 给的 JSON 粘进来，覆盖当前草案的节点结构（审核状态会重置）',
        confirmText: '导入并替换',
        onCancel: () => setImportOpen(false),
        onConfirm: () => {
          const result = tasklib.importDraft(importText, { source: draft.source, level: draft.level });
          if (result.error) {
            pushToast(result.error, 'error');
            return;
          }
          const target = draft;
          result.id = target.id;
          result.createdAt = target.createdAt;
          tasklib.saveDraft(result);
          pushToast('已导入，请重新逐节点审核');
          setImportOpen(false);
          onRefresh();
        },
      },
      h('textarea', {
        className: 'ws-instruction',
        rows: 10,
        value: importText,
        placeholder: '{ "title": "...", "l5": [ { "id": "L5-1", "title": "...", "nodes": [ ... ] } ] }',
        onChange: (event) => setImportText(event.target.value),
      }),
    ),
    toast,
  );
}

/* ------------------------------------------------------------ 流程只读 - */

function FlowDetail({ flow, onRefresh, onDelete, onOpenNode }) {
  const [toast, pushToast] = useToast();
  const groups = flow.l5 || [];
  return h(
    S.Detail,
    { onClose: onDelete },
    h(S.DetailTitle, { title: flow.title }, h(S.Badge, { tone: flow.origin === 'catalog' ? 'neutral' : 'success' }, flow.origin === 'catalog' ? '底库流程' : '我的流程')),
    h(
      'div',
      { className: 'tl-meta' },
      h('span', null, flow.level || 'L4'),
      h('span', null, `${flow.stats ? flow.stats.nodes : 0} 个节点`),
      h('span', null, `${flow.stats ? flow.stats.decisions : 0} 个决策点`),
      flow.publishedAt ? h('span', null, `入库于 ${String(flow.publishedAt).slice(0, 10)}`) : null,
    ),
    flow.source ? h('div', { className: 'tl-note' }, flow.source) : null,
    groups.map((group) =>
      h(
        'div',
        { key: group.id, className: 'tl-group' },
        h(
          'div',
          { className: 'tl-groupHead' },
          h('span', { className: 'tl-groupId' }, group.id),
          h('span', { className: 'tl-groupTitle' }, group.title),
        ),
        group.goal ? h('div', { className: 'tl-groupGoal' }, group.goal) : null,
        group.nodes.map((node) =>
          h(
            'div',
            { key: node.id, className: 'tl-card' },
            h(
              'div',
              { className: 'tl-cardTop' },
              h('span', { className: 'tl-seq' }, node.id),
              h(
                'span',
                { className: 'tl-cardBody' },
                h('span', { className: 'tl-title' }, node.title),
                node.core ? h('span', { className: 'tl-core' }, node.core) : null,
                h(
                  'span',
                  { className: 'tl-tags' },
                  h(S.Badge, { tone: whoTone(node.who) }, node.who || '自动'),
                  node.gate ? h(S.Badge, { tone: gateTone(node) }, node.gate.label || '决策点') : null,
                ),
              ),
            ),
            node.gate
              ? h(
                  'div',
                  { className: 'tl-gateBox' },
                  h('b', null, `${node.gate.label || '决策点'}`),
                  node.gate.rule ? ` · ${node.gate.rule}` : '',
                  (node.gate.signers || []).length ? ` · 签署：${node.gate.signers.join('、')}` : '',
                )
              : null,
            (node.outputs || []).length
              ? h('ul', { className: 'tl-out' }, node.outputs.map((output, index) => h('li', { key: index }, output)))
              : null,
            h(
              'div',
              { className: 'tl-actions' },
              h(S.OutlineButton, { size: 'sm', onClick: () => onOpenNode(node, group) }, '看节点'),
            ),
          ),
        ),
      ),
    ),
    flow.origin === 'user'
      ? h(
          'div',
          { className: 'tl-actions', style: { marginTop: '14px' } },
          h(
            S.OutlineButton,
            {
              size: 'sm',
              danger: true,
              onClick: () => {
                tasklib.removeFlow(flow.id);
                pushToast('已删除流程');
                onRefresh();
              },
            },
            '删除流程',
          ),
        )
      : null,
    toast,
  );
}

function NodeDetail({ node, group, flow, onBack }) {
  const related = registry.nodeResources(node.id);
  return h(
    S.Detail,
    null,
    h('button', { type: 'button', className: 'tl-back', onClick: onBack }, `← 返回${flow.title}`),
    h(S.DetailTitle, { title: `${node.id} ${node.title}` }),
    h(
      'div',
      { className: 'tl-meta' },
      h('span', null, group.id),
      h(S.Badge, { tone: whoTone(node.who) }, node.who || '自动'),
      node.gate ? h(S.Badge, { tone: gateTone(node) }, node.gate.label || '决策点') : null,
    ),
    h(S.SectionTitle, null, '核心动作'),
    h('div', { className: 'tl-core' }, node.core || '—'),
    (node.outputs || []).length
      ? h(
          React.Fragment,
          null,
          h(S.SectionTitle, null, '产出物'),
          h('ul', { className: 'tl-out' }, node.outputs.map((output, index) => h('li', { key: index }, output))),
        )
      : null,
    related.length
      ? h(
          React.Fragment,
          null,
          h(S.SectionTitle, null, `使用资源（${related.length}）`),
          h(
            'div',
            { className: 'tl-tags' },
            related.map((item) => {
              const key = registry.keyOf(item);
              const hit = overlay.effectiveGet(key);
              return h(
                'button',
                {
                  key,
                  type: 'button',
                  className: 'tl-chip',
                  onClick: () => {
                    if (!hit || !registry.isLibraryKind(hit.kind)) return;
                    nav.go({ panel: 'resources', kind: hit.kind, key });
                  },
                },
                item.label,
              );
            }),
          ),
        )
      : null,
  );
}

/* ---------------------------------------------------------------- 主体 - */

function Manager() {
  const [tab, setTab] = React.useState('drafts');
  const [selected, setSelected] = React.useState('');
  const [selectedType, setSelectedType] = React.useState('draft');
  const [openNode, setOpenNode] = React.useState(null);
  const [version, setVersion] = React.useState(0);
  const [toast, pushToast] = useToast();
  const [newOpen, setNewOpen] = React.useState(false);
  const [newText, setNewText] = React.useState('');
  const [navTarget] = nav.useNav('tasklib');

  const refresh = () => setVersion((value) => value + 1);

  React.useEffect(() => {
    if (!navTarget) return;
    if (navTarget.draftId) {
      setTab('drafts');
      setSelectedType('draft');
      setSelected(navTarget.draftId);
      setOpenNode(null);
    } else if (navTarget.flowId) {
      const flow = tasklib.getFlow(navTarget.flowId);
      setTab(flow && flow.origin === 'user' ? 'my' : 'catalog');
      setSelectedType('flow');
      setSelected(navTarget.flowId);
      setOpenNode(null);
    } else if (navTarget.nodeId) {
      const owner = tasklib.listFlows().find((item) => (item.l5 || []).some((group) => group.nodes.some((node) => node.id === navTarget.nodeId)));
      if (owner) {
        setTab(owner.origin === 'user' ? 'my' : 'catalog');
        setSelectedType('flow');
        setSelected(owner.id);
        const group = owner.l5.find((item) => item.nodes.some((node) => node.id === navTarget.nodeId));
        const node = group.nodes.find((item) => item.id === navTarget.nodeId);
        setOpenNode({ flow: owner, group, node });
      }
    }
  }, [navTarget && navTarget.seq]);

  const drafts = tasklib.listDrafts();
  const flows = tasklib.listFlows();
  const myFlows = flows.filter((item) => item.origin === 'user');
  const catalogFlows = flows.filter((item) => item.origin === 'catalog');

  const rows = tab === 'drafts'
    ? drafts.map((draft) => {
        const stats = tasklib.draftStats(draft);
        return {
          key: draft.id,
          title: draft.title,
          meta: [draft.level || 'L4', `${stats.nodes} 节点`, `${stats.decisions} 决策点`, `待审 ${stats.pending}`],
          active: selectedType === 'draft' && selected === draft.id,
          onClick: () => {
            setSelectedType('draft');
            setSelected(draft.id);
            setOpenNode(null);
          },
        };
      })
    : (tab === 'my' ? myFlows : catalogFlows).map((flow) => ({
        key: flow.id,
        title: flow.title,
        meta: [flow.level || 'L4', `${flow.stats.nodes} 节点`, `${flow.stats.decisions} 决策点`, flow.origin === 'catalog' ? '底库' : '已入库'],
        active: selectedType === 'flow' && selected === flow.id,
        onClick: () => {
          setSelectedType('flow');
          setSelected(flow.id);
          setOpenNode(null);
        },
      }));

  const currentDraft = selectedType === 'draft' ? tasklib.getDraft(selected) : null;
  const currentFlow = selectedType === 'flow' ? tasklib.getFlow(selected) : null;

  const createDraft = () => {
    const draft = tasklib.decompose(newText);
    tasklib.saveDraft(draft);
    setNewOpen(false);
    setNewText('');
    setTab('drafts');
    setSelectedType('draft');
    setSelected(draft.id);
    refresh();
    pushToast('已生成草案骨架，请逐节点审核');
  };

  return h(
    S.Page,
    null,
    h('style', { 'data-tl': 'style' }, CSS),
    h(
      S.PageScroll,
      null,
      h(
        S.PageContent,
        null,
        h(S.PageHeading, {
          title: '任务库',
          subtitle: '流程拆解工作台：复杂任务拆成 L4 → L5 → 节点，AI 出颗粒度，人做审核与拍板。',
          actions: h(S.PrimaryButton, { onClick: () => setNewOpen(true) }, '新建拆解'),
        }),
        h(S.ChipBar, {
          groups: [
            { id: 'drafts', label: `待审草案 ${drafts.length}` },
            { id: 'my', label: `我的流程 ${myFlows.length}` },
            { id: 'catalog', label: `底库流程 ${catalogFlows.length}` },
          ],
          value: tab,
          onChange: (next) => {
            setTab(next);
            setOpenNode(null);
          },
        }),
        h(S.RowList, {
          rows,
          empty: tab === 'drafts' ? '还没有拆解草案，点「新建拆解」开始' : '暂无流程',
          emptyIcon: h(S.ClockIcon),
          onEmptyAction: () => setNewOpen(true),
        }),
      ),
    ),
    openNode
      ? h(NodeDetail, {
          node: openNode.node,
          group: openNode.group,
          flow: openNode.flow,
          onBack: () => setOpenNode(null),
        })
      : currentDraft
        ? h(DraftDetail, {
            draft: currentDraft,
            onRefresh: refresh,
            onOpenFlow: (flowId) => {
              setTab('my');
              setSelectedType('flow');
              setSelected(flowId);
            },
            onDelete: () => {
              tasklib.removeDraft(currentDraft.id);
              setSelected('');
              refresh();
            },
          })
        : currentFlow
          ? h(FlowDetail, {
              flow: currentFlow,
              onRefresh: refresh,
              onDelete: () => {
                setSelected('');
                refresh();
              },
              onOpenNode: (node, group) => setOpenNode({ node, group, flow: currentFlow }),
            })
          : null,
    h(
      S.FormDialog,
      {
        open: newOpen,
        title: '新建拆解',
        subtitle: '写下要拆的复杂任务，先出骨架草案；再让 AI 细化，逐节点审核后入库',
        confirmText: '生成草案',
        confirmDisabled: !newText.trim(),
        onCancel: () => setNewOpen(false),
        onConfirm: createDraft,
      },
      h('textarea', {
        className: 'ws-instruction',
        rows: 6,
        value: newText,
        placeholder: '例如：把集团流程的 L4 业务数据目录管理拆成 L5 的 4 个任务、S1–S19 的 19 个节点，并在关键节点设置决策点',
        onChange: (event) => setNewText(event.target.value),
      }),
    ),
    toast,
  );
}

module.exports = { Manager, CSS };
