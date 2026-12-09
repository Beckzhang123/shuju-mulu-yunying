'use strict';

/**
 * 资源库：技能 / 知识 / 模板 / 模型 / 工具（五类目录）。
 * 左列表 + 右详情（正文 / 字段 / 被引用 / 历史），支持编辑、软删除、回收站恢复、新建。
 * 助理、流程、命令由助理库、任务库、工作台各自维护，不在这里出现。
 *
 * V6：模板回归资源库（作为「节点产出格式契约」）；
 *     每条资源带「复用范围」标签（专用 / 通用），列表可按范围筛。
 */
const React = require('react');
const { h, cx, fmt, useStore, useToast } = require('./base.cjs');
const S = require('./shell.cjs');
const overlay = require('../engine/overlay.cjs');
const registry = require('../engine/registry.cjs');
const nav = require('./nav.cjs');
const { DocView } = require('./reader.cjs');

const KIND_ORDER = registry.LIBRARY_KINDS;
const KIND_LABEL = registry.KIND_LABEL;
const SCOPE_LABEL = registry.SCOPE_LABEL;

const EDIT_FIELDS = {
  skill: [
    ['label', '名称'],
    ['description', '说明'],
    ['version', '版本'],
    ['license', '许可'],
    ['scope', '复用范围'],
  ],
  tool: [
    ['label', '名称'],
    ['description', '说明'],
    ['fn', '功能'],
    ['level', '风险层'],
    ['layers', '所属层（逗号分隔）'],
    ['scope', '复用范围'],
  ],
  model: [
    ['label', '名称'],
    ['description', '说明'],
    ['modelName', '模型标识'],
    ['provider', '提供方'],
    ['duty', '分工'],
    ['endpoint', '接入点'],
    ['scope', '复用范围'],
  ],
  knowledge: [
    ['label', '名称'],
    ['description', '说明'],
    ['scope', '适用范围'],
    ['owner', '维护人'],
    ['version', '版本'],
  ],
  template: [
    ['label', '名称'],
    ['description', '说明'],
    ['title', '模板标题'],
    ['scope', '复用范围'],
    ['owner', '维护人'],
    ['version', '版本'],
  ],
};

const TAB_LIST = [
  { id: 'doc', label: '正文' },
  { id: 'fields', label: '字段' },
  { id: 'refs', label: '被引用' },
  { id: 'history', label: '历史' },
];

const CSS = [
  '.rs-meta{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 14px;font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.rs-meta span{display:inline-flex;align-items:center;gap:4px;}',
  '.rs-toolbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 8px;}',
  '.rs-toolbarGap{flex:1;}',
  '.rs-fieldValue{max-width:62%;text-align:right;color:var(--dsw-alias-label-secondary);overflow-wrap:anywhere;}',
  '.rs-refList{display:flex;flex-direction:column;gap:4px;}',
  '.rs-refBtn{display:block;width:100%;padding:8px 0;border:0;border-bottom:0.5px solid var(--dsw-alias-border-l3);background:transparent;text-align:left;cursor:pointer;color:inherit;font:inherit;}',
  '.rs-refBtn:last-child{border-bottom:0;}',
  '.rs-refBtn:hover{color:var(--dsw-alias-state-business-primary);}',
  '.rs-refTitle{font-size:13px;color:var(--dsw-alias-label-primary);}',
  '.rs-refBtn:hover .rs-refTitle{color:var(--dsw-alias-state-business-primary);}',
  '.rs-refMeta{font-size:12px;color:var(--dsw-alias-label-tertiary);margin-top:2px;}',
  '.rs-issue{display:flex;gap:6px;align-items:flex-start;padding:8px 10px;margin:6px 0;border-radius:10px;background:var(--dsw-alias-interactive-bg-hover);font-size:12px;line-height:18px;}',
  '.rs-issue[data-level="error"]{background:color-mix(in srgb, var(--dsw-alias-state-error-primary) 10%, transparent);}',
  '.rs-issue[data-level="warn"]{background:color-mix(in srgb, var(--dsw-alias-state-warn-primary) 12%, transparent);}',
  '.rs-issueTag{flex:none;font-weight:600;}',
  '.rs-histRow{display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:0.5px solid var(--dsw-alias-border-l3);}',
  '.rs-histRow:last-child{border-bottom:0;}',
  '.rs-histBody{flex:1;min-width:0;}',
  '.rs-histText{font-size:13px;}',
  '.rs-histTime{font-size:12px;color:var(--dsw-alias-label-tertiary);margin-top:2px;}',
  '.rs-recycleRow{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:0.5px solid var(--dsw-alias-border-l3);}',
  '.rs-recycleRow:last-child{border-bottom:0;}',
  '.rs-note{font-size:12px;color:var(--dsw-alias-label-tertiary);line-height:19px;margin:4px 0 0;}',
  '.rs-form{display:flex;flex-direction:column;gap:10px;}',
  '.rs-formLabel{font-size:12px;color:var(--dsw-alias-label-secondary);margin-bottom:4px;}',
  '.rs-formInput{width:100%;height:34px;padding:0 10px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:10px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font:inherit;font-size:13px;outline:0;}',
  '.rs-formInput:focus{border-color:var(--dsw-alias-state-business-primary);}',
  '.rs-docEditor{width:100%;min-height:44vh;padding:12px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;line-height:21px;outline:0;resize:vertical;}',
  '.rs-docEditor:focus{border-color:var(--dsw-alias-state-business-primary);}',
  '.rs-editedMark{font-size:12px;color:var(--dsw-alias-state-business-primary);}',
  '@media (max-width:760px){.rs-fieldValue{max-width:55%;}}',
].join('');

function useResourceList(kind, query, access) {
  const q = String(query || '').trim().toLowerCase();
  return overlay.effectiveResources(kind === 'all' ? undefined : kind).filter((resource) => {
    if (!registry.isLibraryKind(resource.kind)) return false; // 资源库只保留五类
    if (access && access !== 'all' && registry.accessOf(resource) !== access) return false;
    if (!q) return true;
    return [resource.label, resource.id, resource.description, resource.doc, resource.title, KIND_LABEL[resource.kind]]
      .filter(Boolean)
      .some((text) => String(text).toLowerCase().includes(q));
  });
}

function refsOf(key) {
  const entry = registry.usedBy(key);
  const overlayKeys = new Set();
  return {
    nodes: entry.nodes.map((id) => registry.node(id)).filter(Boolean),
    resources: entry.resources
      .filter((fromKey) => registry.isLibraryKind(registry.parseKey(fromKey).kind))
      .filter((from) => !overlayKeys.has(from)),
  };
}

function fieldValue(resource, field) {
  if (field === 'layers') return Array.isArray(resource.layers) ? resource.layers.join('、') : '';
  const value = resource[field];
  if (Array.isArray(value)) return value.join('、');
  return value === undefined || value === null ? '' : String(value);
}

function buildDraft(resource) {
  const fields = {};
  for (const [field] of EDIT_FIELDS[resource.kind] || []) fields[field] = fieldValue(resource, field);
  return { fields, doc: resource.doc || '', title: resource.docTitle || '' };
}

function FieldEditor(props) {
  const { label, value, multiline, onChange, options } = props;
  return h(
    'label',
    { className: 'rs-formLabel', style: { display: 'block' } },
    label,
    options
      ? h(
          'select',
          {
            className: 'rs-formInput',
            style: { marginTop: 4 },
            value,
            onChange: (event) => onChange(event.target.value),
          },
          options.map((item) => h('option', { key: item.value, value: item.value }, item.label)),
        )
      : multiline
        ? h('textarea', {
            className: 'ws-inlineArea',
            rows: 3,
            style: { marginTop: 4 },
            value,
            onChange: (event) => onChange(event.target.value),
          })
        : h('input', {
            className: 'rs-formInput',
            style: { marginTop: 4 },
            value,
            onChange: (event) => onChange(event.target.value),
          }),
  );
}

/**
 * 复用范围的可选值（三态）。
 *   general   标记「通用」→ 归入公共
 *   dedicated 标记「专用」→ 归入私有
 *   unmarked  没有做标记  → 归入私有
 */
const SCOPE_OPTIONS = [
  { value: 'general', label: '通用（归入公共，可跨编排复用）' },
  { value: 'dedicated', label: '专用（归入私有，只服务本编排）' },
  { value: 'unmarked', label: '未标记（归入私有）' },
];

function IssueList({ issues }) {
  if (!issues || !issues.length) return null;
  return h(
    'div',
    null,
    issues.map((issue, index) =>
      h(
        'div',
        { key: `${issue.code}-${index}`, className: 'rs-issue', 'data-level': issue.level },
        h('span', { className: 'rs-issueTag' }, issue.level === 'error' ? '错误' : '提示'),
        h('span', null, issue.message, issue.fix ? h('span', { className: 'rs-note' }, `建议：${issue.fix}`) : null),
      ),
    ),
  );
}

function DetailPanel(props) {
  const { resource, tab, onTab, refresh, pushToast, onDeleted, onClose } = props;
  const [editing, setEditing] = React.useState(null);
  const [confirmDelete, setConfirmDelete] = React.useState(false);
  const [confirmReset, setConfirmReset] = React.useState(false);

  React.useEffect(() => {
    setEditing(null);
    setConfirmDelete(false);
    setConfirmReset(false);
  }, [resource ? registry.keyOf(resource) : '']);

  if (!resource || !registry.isLibraryKind(resource.kind)) {
    return h(
      S.Detail,
      { onClose: null },
      h(
        S.DetailTitle,
        { title: '' },
        null,
      ),
      h('div', { className: 'ws-empty' }, h('div', { className: 'ws-emptyText' }, '资源库只保留技能、知识、模型、工具四类，请从左侧选择一项资源查看正文与引用关系')),
    );
  }

  const key = registry.keyOf(resource);
  const fields = EDIT_FIELDS[resource.kind] || [];
  const refs = refsOf(key);
  const issues = editing
    ? overlay.validate(resource, {
        ...resource,
        ...editing.fields,
        ...(resource.kind === 'tool' ? { layers: editing.fields.layers.split(/[,，、\s]+/).filter(Boolean) } : {}),
        doc: editing.doc,
      }).issues
    : [];
  const hasError = issues.some((issue) => issue.level === 'error');

  const startEdit = () => setEditing(buildDraft(resource));

  const save = () => {
    const patch = { ...editing.fields };
    if (resource.kind === 'tool') patch.layers = editing.fields.layers.split(/[,，、\s]+/).filter(Boolean);
    const result = overlay.edit(key, patch);
    if (!result.ok) {
      pushToast((result.issues && result.issues.find((i) => i.level === 'error').message) || '保存失败', 'error');
      return;
    }
    if (editing.doc !== (resource.doc || '')) overlay.saveDoc(key, editing.doc, resource.docTitle || '');
    setEditing(null);
    refresh();
    pushToast('已保存');
  };

  const header = h(
    React.Fragment,
    null,
    h(S.DetailTitle, { title: resource.label }, h(S.Badge, { tone: 'neutral' }, KIND_LABEL[resource.kind] || resource.kind)),
    h(
      'div',
      { className: 'rs-meta' },
      h('span', null, resource.id),
      h('span', null, `归属：${registry.accessLabelOf(resource)}`),
      h('span', null, `标记：${SCOPE_LABEL[registry.scopeStateOf(resource)]}`),
      resource.sourcePath ? h('span', null, resource.sourcePath) : null,
      overlay.isAdded(key) ? h('span', null, '本地新增') : null,
      overlay.isEdited(key) ? h('span', { className: 'rs-editedMark' }, '已修改') : null,
    ),
    h(
      'div',
      { className: 'rs-toolbar' },
      editing
        ? null
        : h(S.OutlineButton, { size: 'sm', onClick: startEdit }, '编辑'),
      editing
        ? h(S.PrimaryButton, { onClick: save, disabled: hasError }, '保存')
        : null,
      editing ? h(S.OutlineButton, { size: 'sm', onClick: () => setEditing(null) }, '取消') : null,
      overlay.isEdited(key) && !editing
        ? h(S.OutlineButton, { size: 'sm', onClick: () => setConfirmReset(true) }, '恢复底库文档')
        : null,
      !editing ? h('span', { className: 'rs-toolbarGap' }) : null,
      !editing ? h(S.OutlineButton, { size: 'sm', danger: true, onClick: () => setConfirmDelete(true) }, '删除') : null,
    ),
    h(IssueList, { issues }),
  );

  let body = null;
  if (tab === 'doc') {
    body = editing
      ? h('textarea', {
          className: 'rs-docEditor',
          value: editing.doc,
          onChange: (event) => setEditing({ ...editing, doc: event.target.value }),
          'aria-label': '正文编辑',
        })
      : h(DocView, { text: resource.doc || '', ctx: { onJump: (nextKey) => { const hit = overlay.effectiveGet(nextKey); if (hit && registry.isLibraryKind(hit.kind)) nav.go({ panel: 'resources', kind: hit.kind, key: nextKey }); } } });
  } else if (tab === 'fields') {
    body = h(
      React.Fragment,
      null,
      editing
        ? h(
            'div',
            { className: 'rs-form' },
            fields.map(([field, label]) =>
              h(FieldEditor, {
                key: field,
                label,
                value: editing.fields[field] || '',
                multiline: field === 'description' || field === 'notes' || field === 'duty' || field === 'role',
                options: field === 'scope' ? SCOPE_OPTIONS : null,
                onChange: (value) => setEditing({ ...editing, fields: { ...editing.fields, [field]: value } }),
              }),
            ),
          )
        : h(
            S.FieldGroup,
            null,
            h(S.FieldRow, { label: '类型' }, h(S.ValueFace, null, KIND_LABEL[resource.kind] || resource.kind)),
            h(S.FieldRow, { label: '标识' }, h(S.ValueFace, null, resource.id)),
            h(S.FieldRow, { label: '归属' }, h(S.ValueFace, null, registry.accessLabelOf(resource))),
            h(S.FieldRow, { label: '复用范围' }, h(S.ValueFace, null, SCOPE_LABEL[registry.scopeStateOf(resource)])),
            fields.map(([field, label]) =>
              h(S.FieldRow, { key: field, label }, h(S.ValueFace, { title: fieldValue(resource, field) }, fieldValue(resource, field) || '—')),
            ),
            h(S.FieldRow, { label: '来源' }, h(S.ValueFace, { title: resource.sourcePath || '本地新增' }, resource.sourcePath || '本地新增')),
          ),
    );
  } else if (tab === 'refs') {
    body = h(
      React.Fragment,
      null,
      h(S.SectionTitle, null, `任务节点引用（${refs.nodes.length}）`),
      refs.nodes.length
        ? h(
            'div',
            { className: 'rs-refList' },
            refs.nodes.map((node) =>
              h(
                'button',
                {
                  key: node.id,
                  type: 'button',
                  className: 'rs-refBtn',
                  onClick: () => nav.go({ panel: 'tasklib', nodeId: node.id }),
                },
                h('div', { className: 'rs-refTitle' }, `${node.id} ${node.label}`),
                h('div', { className: 'rs-refMeta' }, `${node.l5 || '—'} · ${node.who || '自动'}${node.gate ? ` · ${node.gate}` : ''}`),
              ),
            ),
          )
        : h('p', { className: 'rs-note' }, '暂无任务节点引用'),
      h(S.SectionTitle, null, `资源互引（${refs.resources.length}）`),
      refs.resources.length
        ? h(
            'div',
            { className: 'rs-refList' },
            refs.resources.map((fromKey) => {
              const hit = overlay.effectiveGet(fromKey);
              return hit
                ? h(
                    'button',
                    {
                      key: fromKey,
                      type: 'button',
                      className: 'rs-refBtn',
                      onClick: () => nav.go({ panel: 'resources', kind: hit.kind, key: fromKey }),
                    },
                    h('div', { className: 'rs-refTitle' }, hit.label),
                    h('div', { className: 'rs-refMeta' }, `${KIND_LABEL[hit.kind] || hit.kind} · ${hit.id}`),
                  )
                : null;
            }),
          )
        : h('p', { className: 'rs-note' }, '暂无其他资源引用'),
      h('p', { className: 'rs-note' }, '删除被引用的资源时，引用的节点与资源会被自动标记（文档内的标识变为失效引用）。'),
    );
  } else {
    const records = overlay.history(key);
    body = records.length
      ? h(
          'div',
          null,
          records.map((record, index) =>
            h(
              'div',
              { key: `${record.at}-${index}`, className: 'rs-histRow' },
              h(
                'div',
                { className: 'rs-histBody' },
                h('div', { className: 'rs-histText' }, index === 0 ? '编辑前快照' : `历史版本 ${records.length - index}`),
                h('div', { className: 'rs-histTime' }, S.dateText(record.at)),
              ),
              h(S.OutlineButton, {
                size: 'sm',
                onClick: () => {
                  const result = overlay.rollback(key, index);
                  if (result.ok) {
                    refresh();
                    pushToast('已回滚');
                  } else pushToast(result.error || '回滚失败', 'error');
                },
              }, '回滚'),
            ),
          ),
        )
      : h('p', { className: 'rs-note' }, '还没有修改记录。编辑保存后，这里会保留修改前快照。');
  }

  const deleteDialogMessage = refs.nodes.length || refs.resources.length
    ? `该资源被 ${refs.nodes.length} 个任务节点、${refs.resources.length} 个资源引用。删除后这些引用会失效（文档内标识标红）。`
    : '删除后可在回收站恢复。';

  return h(
    S.Detail,
    {
      tabs: TAB_LIST,
      active: tab,
      onTab,
      onClose,
    },
    header,
    body,
    h(S.ConfirmDialog, {
      open: confirmDelete,
      title: '删除资源',
      message: deleteDialogMessage,
      confirmText: '删除',
      danger: true,
      onCancel: () => setConfirmDelete(false),
      onConfirm: () => {
        const result = overlay.removeResource(key);
        setConfirmDelete(false);
        if (result.ok) {
          refresh();
          pushToast('已移入回收站');
          if (onDeleted) onDeleted();
          if (onClose) onClose();
        } else pushToast(result.error || '删除失败', 'error');
      },
    }),
    h(S.ConfirmDialog, {
      open: confirmReset,
      title: '恢复底库文档',
      message: '将丢弃当前文档的本地修改，回到数据工作台里的原始文档。',
      confirmText: '恢复',
      onCancel: () => setConfirmReset(false),
      onConfirm: () => {
        overlay.resetDoc(key);
        setConfirmReset(false);
        refresh();
        pushToast('已恢复底库文档');
      },
    }),
  );
}

function Manager({ kind = 'all', initialKey }) {
  const specKind = kind;
  const [currentKind, setCurrentKind] = React.useState(specKind && registry.isLibraryKind(specKind) ? specKind : 'all');
  const [query, setQuery] = React.useState('');
  const [selectedKey, setSelectedKey] = React.useState(initialKey || '');
  const [tab, setTab] = React.useState('doc');
  const [recycleOpen, setRecycleOpen] = React.useState(false);
  const [creating, setCreating] = React.useState(false);
  const [access, setAccess] = React.useState('all');  const [draft, setDraft] = React.useState({ kind: 'skill', id: '', label: '', description: '' });
  const [, refresh] = useStore();
  const [toastView, pushToast] = useToast();
  const [navTarget] = nav.useNav('resources');

  React.useEffect(() => {
    if (!navTarget) return;
    if (navTarget.kind && registry.isLibraryKind(navTarget.kind) && navTarget.kind !== currentKind) setCurrentKind(navTarget.kind);
    if (navTarget.key) {
      const hit = overlay.effectiveGet(navTarget.key);
      if (hit && registry.isLibraryKind(hit.kind)) {
        setSelectedKey(navTarget.key);
        setTab('doc');
      }
    }
  }, [navTarget && navTarget.seq]);

  React.useEffect(() => {
    if (specKind && specKind !== 'resources' && registry.isLibraryKind(specKind)) setCurrentKind(specKind);
  }, [specKind]);

  const list = useResourceList(currentKind, query, access);
  const resource = selectedKey ? overlay.effectiveGet(selectedKey) : null;
  const removedAll = overlay.removedList().filter((item) => registry.isLibraryKind(item.kind));
  const specs = [{ id: 'all', label: '全部', count: null }].concat(
    registry.libraryKinds().map((item) => ({ id: item.kind, label: KIND_LABEL[item.kind], count: item.count })),
  );
  const accessCounts = registry.accessCounts(currentKind === 'all' ? undefined : currentKind);
  const scopeSpecs = [
    { id: 'all', label: `全部 ${accessCounts.private + accessCounts.public}` },
    { id: 'private', label: `私有 ${accessCounts.private}` },
    { id: 'public', label: `公共 ${accessCounts.public}` },
  ];

  const rows = list.map((item) => {
    const key = registry.keyOf(item);
    const used = registry.refCount(key);
    const scopeOfItem = registry.scopeStateOf(item);
    const accessOfItem = registry.accessOf(item);
    return {
      key,
      title: item.label,
      meta: [
        KIND_LABEL[item.kind] || item.kind,
        item.id,
        accessOfItem === 'public' ? '公共' : '私有',
        scopeOfItem === 'unmarked' ? '未标记' : scopeOfItem === 'dedicated' ? '专用' : '通用',
        used ? `被引用 ${used}` : null,
      ],
      end: overlay.isEdited(key)
        ? h(S.Badge, { tone: 'busy' }, '已改')
        : overlay.isAdded(key)
          ? h(S.Badge, { tone: 'success' }, '新增')
          : accessOfItem === 'public'
            ? h(S.Badge, { tone: 'neutral' }, '公共')
            : h(S.Badge, { tone: 'neutral' }, '私有'),
      active: key === selectedKey,
      onClick: () => {
        setSelectedKey(key);
        setTab('doc');
      },
    };
  });

  return h(
    S.Page,
    null,
    h(
      S.PageScroll,
      null,
      h(
        S.PageContent,
        null,
        h(S.PageHeading, {
          title: '资源库',
          subtitle: '技能、知识、模板、模型、工具五类：正文可读、字段可改、引用可查。每条资源标复用范围（专用只服务本流程 / 通用可跨编排复用）。助理、流程、命令分别在助理库、任务库、工作台维护。',
          actions: [
            h(S.OutlineButton, { key: 'recycle', onClick: () => setRecycleOpen(true) }, `回收站${removedAll.length ? `（${removedAll.length}）` : ''}`),
            h(S.PrimaryButton, { key: 'new', onClick: () => setCreating(true) }, '新建资源'),
          ],
        }),
        h(
          'div',
          null,
          h(S.ChipBar, {
            groups: specs.map((item) => ({ id: item.id, label: item.count ? `${item.label} ${item.count}` : item.label })),
            value: currentKind,
            onChange: (next) => {
              setCurrentKind(next);
            },
          }),
          h(S.ChipBar, {
            groups: scopeSpecs.map((item) => ({ id: item.id, label: item.label })),
            value: access,
            onChange: setAccess,
          }),
          h(S.SearchTools, {
            value: query,
            onChange: setQuery,
            placeholder: '搜索名称、标识、说明或正文',
          }),
          h(S.RowList, {
            rows,
            empty: query ? '没有匹配的资源' : '暂无可展示的资源',
            emptyActionLabel: '清空搜索',
            onEmptyAction: query ? () => setQuery('') : null,
          }),
        ),
      ),
    ),
    h(DetailPanel, {
      resource,
      tab,
      onTab: setTab,
      refresh,
      pushToast,
      onDeleted: () => setSelectedKey(''),
      onClose: () => setSelectedKey(''),
    }),
    h(S.FormDialog, {
      open: creating,
      title: '新建资源',
      subtitle: '本地新增的资源仅保存在当前浏览器，可随时删除。',
      confirmText: '创建',
      confirmDisabled: !draft.id || !draft.label,
      onCancel: () => setCreating(false),
      onConfirm: () => {
        const result = overlay.addResource(draft);
        if (result.ok) {
          setCreating(false);
          setDraft({ kind: 'skill', id: '', label: '', description: '' });
          setCurrentKind(draft.kind);
          setSelectedKey(result.key);
          setTab('doc');
          refresh();
          pushToast('已创建');
        } else pushToast(result.error || '创建失败', 'error');
      },
    },
      h(
        'div',
        { className: 'rs-form' },
        h(
          'label',
          { className: 'rs-formLabel' },
          '类型',
          h(
            'select',
            {
              className: 'rs-formInput',
              style: { marginTop: 4 },
              value: draft.kind,
              onChange: (event) => setDraft({ ...draft, kind: event.target.value }),
            },
            registry.libraryKinds().map((item) => h('option', { key: item.kind, value: item.kind }, item.label)),
          ),
        ),
        h(
          'label',
          { className: 'rs-formLabel' },
          '标识（小写字母/数字开头，3–64 位）',
          h('input', { className: 'rs-formInput', style: { marginTop: 4 }, value: draft.id, onChange: (event) => setDraft({ ...draft, id: event.target.value.trim() }) }),
        ),
        h(
          'label',
          { className: 'rs-formLabel' },
          '名称',
          h('input', { className: 'rs-formInput', style: { marginTop: 4 }, value: draft.label, onChange: (event) => setDraft({ ...draft, label: event.target.value }) }),
        ),
        h(
          'label',
          { className: 'rs-formLabel' },
          '说明',
          h('textarea', { className: 'ws-inlineArea', rows: 3, style: { marginTop: 4 }, value: draft.description, onChange: (event) => setDraft({ ...draft, description: event.target.value }) }),
        ),
        h('p', { className: 'rs-note' }, '创建后在「正文」页签直接填写内容，保存后即可被工作台引用。'),
      ),
    ),
    recycleOpen
      ? h(S.FormDialog, {
          open: true,
          title: '回收站',
          subtitle: '删除的资源可以恢复，恢复后回到原列表与引用关系。',
          confirmText: '关闭',
          confirmDisabled: false,
          onCancel: () => setRecycleOpen(false),
          onConfirm: () => setRecycleOpen(false),
        },
          removedAll.length
            ? h(
                'div',
                null,
                removedAll.map((item) =>
                  h(
                    'div',
                    { key: item.key, className: 'rs-recycleRow' },
                    h(
                      'div',
                      null,
                      h('div', { className: 'rs-refTitle' }, item.label),
                      h('div', { className: 'rs-refMeta' }, `${KIND_LABEL[item.kind] || item.kind} · ${item.at ? S.dateText(item.at) : ''}`),
                    ),
                    h(S.OutlineButton, {
                      size: 'sm',
                      onClick: () => {
                        overlay.restoreResource(item.key);
                        refresh();
                        pushToast('已恢复');
                      },
                    }, '恢复'),
                  ),
                ),
              )
            : h('p', { className: 'rs-note' }, '回收站为空。'),
        )
      : null,
    toastView,
  );
}

module.exports = { Manager, CSS };