'use strict';

/**
 * 助理库：四维档案工作台。
 *
 * 左：助理列表（我的助理 / 底库席位 / 待审草案）；右：四维档案编辑器。
 * 流程与任务库同构：AI 出草案 → 人工逐条审核 → 发布生效。
 *   身份与定位 / 核心职责 / 分工边界 / 工作纪律
 */
const React = require('react');
const { h, useToast } = require('./base.cjs');
const S = require('./shell.cjs');
const overlay = require('../engine/overlay.cjs');
const registry = require('../engine/registry.cjs');
const nav = require('./nav.cjs');
const assistantlib = require('../engine/assistantlib.cjs');
const workbench = require('../engine/workbench.cjs');

const CSS = [
  '.al-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:2px 0 14px;font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.al-dim{margin:18px 0 10px;}',
  '.al-dimHead{display:flex;align-items:center;gap:8px;margin:0 0 8px;}',
  '.al-dimHead::after{content:"";flex:1;height:0.5px;background:var(--dsw-alias-border-l3);}',
  '.al-dimTitle{font-size:13px;font-weight:600;color:var(--dsw-alias-label-primary);}',
  '.al-dimHint{font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.al-item{border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;padding:10px 12px;margin-bottom:8px;}',
  '.al-item[data-status="approved"]{border-color:color-mix(in srgb, var(--dsw-alias-state-success-primary) 45%, var(--dsw-alias-border-l3));}',
  '.al-item[data-status="rejected"]{border-color:color-mix(in srgb, var(--dsw-alias-state-error-primary) 45%, var(--dsw-alias-border-l3));opacity:0.75;}',
  '.al-itemTop{display:flex;align-items:flex-start;gap:8px;}',
  '.al-itemBody{flex:1;min-width:0;}',
  '.al-itemText{font-size:13px;line-height:20px;color:var(--dsw-alias-label-primary);}',
  '.al-itemActions{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;}',
  '.al-empty{padding:14px;border-radius:12px;border:0.5px dashed var(--dsw-alias-border-l3);font-size:12px;line-height:20px;color:var(--dsw-alias-label-tertiary);margin-bottom:10px;}',
  '.al-prompt{font-size:12px;line-height:20px;color:var(--dsw-alias-label-secondary);background:var(--dsw-alias-interactive-bg-hover);border-radius:10px;padding:10px 12px;white-space:pre-wrap;max-height:260px;overflow:auto;}',
  '.al-input{width:100%;box-sizing:border-box;border:0.5px solid var(--dsw-alias-border-l3);border-radius:10px;background:var(--dsw-alias-surface-primary);color:var(--dsw-alias-label-primary);font:inherit;font-size:12px;line-height:19px;padding:8px 10px;resize:vertical;}',
  '.al-actions{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0;}',
].join('');

const STATUS_TONE = { pending: 'neutral', approved: 'success', rejected: 'danger' };
const STATUS_TEXT = { pending: '待审核', approved: '已通过', rejected: '已驳回' };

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

/* ------------------------------------------------------------ 条目卡片 - */

function ItemCard({ item, onReview, onRemove, onSaveText }) {
  const [editing, setEditing] = React.useState(false);
  const [text, setText] = React.useState(item.text);

  const save = () => {
    onSaveText(text);
    setEditing(false);
  };

  return h(
    'div',
    { className: 'al-item', 'data-status': item.status },
    h(
      'div',
      { className: 'al-itemTop' },
      h(
        'span',
        { className: 'al-itemBody' },
        editing
          ? h('textarea', {
              className: 'al-input',
              value: text,
              rows: 3,
              onChange: (event) => setText(event.target.value),
              'aria-label': '条目内容',
            })
          : h('span', { className: 'al-itemText' }, item.text || '（空条目）'),
        item.note ? h('div', { className: 'al-dimHint' }, `备注：${item.note}`) : null,
      ),
      h(S.Badge, { tone: STATUS_TONE[item.status] || 'neutral' }, STATUS_TEXT[item.status] || '待审核'),
    ),
    h(
      'div',
      { className: 'al-itemActions' },
      h(S.OutlineButton, { size: 'sm', onClick: () => onReview('approved') }, '通过'),
      h(S.OutlineButton, { size: 'sm', onClick: () => onReview('rejected') }, '驳回'),
      editing
        ? h(S.OutlineButton, { size: 'sm', onClick: save }, '保存')
        : h(S.OutlineButton, { size: 'sm', onClick: () => setEditing(true) }, '编辑'),
      h(S.OutlineButton, { size: 'sm', danger: true, onClick: onRemove }, '删除'),
    ),
  );
}

/* -------------------------------------------------------- 档案编辑器 - */

function DraftEditor({ draft, refresh, pushToast }) {
  const stats = assistantlib.draftStats(draft);
  const [prompt, setPrompt] = React.useState('');
  const [payload, setPayload] = React.useState('');

  const act = (result, okText) => {
    if (result && result.ok === false) {
      pushToast(result.error || '操作失败', 'error');
      return false;
    }
    if (okText) pushToast(okText);
    refresh();
    return true;
  };

  const review = (itemId, status) => act(assistantlib.reviewItem(draft.id, itemId, status), status === 'approved' ? '已通过' : '已驳回');
  const reviewDimension = (dimension, status) =>
    act(assistantlib.reviewDimension(draft.id, dimension, status), '整维已审');

  const addItem = (dimension) => {
    const text = window.prompt ? window.prompt(`新增「${dimension}」条目`) : '';
    if (!text) return;
    act(assistantlib.addItem(draft.id, dimension, text), '已新增');
  };

  const buildPrompt = () => {
    const text = assistantlib.requestPrompt(draft.source || draft.description || draft.label, {
      category: draft.category,
      model: draft.model,
    });
    setPrompt(text);
    if (copyText(text)) pushToast('提示词已复制，去对话里让 AI 出档案');
  };

  const importPayload = () => {
    if (!payload.trim()) {
      pushToast('先粘贴 AI 产出的 JSON', 'error');
      return;
    }
    const imported = assistantlib.importProfile(payload, { label: draft.label });
    if (imported.error) {
      pushToast(imported.error, 'error');
      return;
    }
    imported.id = draft.id;
    assistantlib.saveDraft(imported);
    pushToast('已导入 AI 产出，记得逐条审核');
    refresh();
  };

  const publish = () => {
    const result = assistantlib.publishDraft(draft.id);
    if (!result.ok) {
      pushToast(result.error || '发布失败', 'error');
      return;
    }
    pushToast(`已发布：${result.key}`);
    refresh();
  };

  return h(
    React.Fragment,
    null,
    h(S.DetailTitle, { title: draft.label }, h(S.Badge, { tone: 'warn' }, '待审草案')),
    h(
      'div',
      { className: 'al-meta' },
      h('span', null, `${stats.approved}/${stats.items} 条已通过`),
      stats.pending ? h('span', null, `${stats.pending} 条待审`) : null,
      stats.rejected ? h('span', null, `${stats.rejected} 条驳回`) : null,
      draft.category ? h('span', null, draft.category) : null,
    ),
    h(
      S.FieldGroup,
      null,
      h(S.InlineEditRow, { label: '名称', value: draft.label, placeholder: '助理名称', onSave: (value) => act(assistantlib.updateDraft(draft.id, { label: value }), '已保存') }),
      h(S.InlineEditRow, { label: '简介', value: draft.description, multiline: true, placeholder: '一句话说明这个助理做什么', onSave: (value) => act(assistantlib.updateDraft(draft.id, { description: value }), '已保存') }),
      h(S.InlineEditRow, { label: '分类', value: draft.category, placeholder: '例如：质量', onSave: (value) => act(assistantlib.updateDraft(draft.id, { category: value }), '已保存') }),
      h(S.InlineEditRow, { label: '绑定模型', value: draft.model, placeholder: '例如：deepseek-v4.1-flash-1017', onSave: (value) => act(assistantlib.updateDraft(draft.id, { model: value }), '已保存') }),
      h(
        S.FieldRow,
        { label: '归属' },
        h(
          S.ChipBar,
          {
            groups: [
              { id: 'unmarked', label: '私有（未标记）' },
              { id: 'dedicated', label: '私有（专用）' },
              { id: 'general', label: '公共（通用）' },
            ],
            value: draft.scope || 'unmarked',
            onChange: (next) => act(assistantlib.updateDraft(draft.id, { scope: next }), '已保存'),
          },
        ),
      ),
    ),
    h(
      S.SectionTitle,
      null,
      'AI 交互',
      h(S.OutlineButton, { size: 'sm', onClick: buildPrompt }, '生成提示词'),
    ),
    prompt
      ? h(
          'div',
          { style: { marginTop: '8px' } },
          h('div', { className: 'al-prompt' }, prompt),
          h(
            'div',
            { className: 'al-itemActions' },
            h(S.OutlineButton, { size: 'sm', onClick: () => copyText(prompt) }, '复制'),
            h(S.OutlineButton, { size: 'sm', onClick: () => setPrompt('') }, '收起'),
          ),
        )
      : h('div', { className: 'al-empty' }, '点「生成提示词」→ 复制到对话里让 AI 出四维档案 → 把 AI 的 JSON 粘到下面。'),
    h(
      'div',
      { style: { marginTop: '10px' } },
      h('textarea', {
        className: 'al-input',
        rows: 5,
        placeholder: '把 AI 产出的 JSON 粘到这里',
        value: payload,
        onChange: (event) => setPayload(event.target.value),
        'aria-label': 'AI 产出',
      }),
      h(
        'div',
        { className: 'al-itemActions' },
        h(S.OutlineButton, { size: 'sm', onClick: importPayload }, '导入 AI 产出'),
      ),
    ),
    ...assistantlib.DIMENSIONS.map((dim) => {
      const bucket = draft.items.filter((item) => item.dimension === dim.key);
      const dimStats = stats.byDimension[dim.key];
      return h(
        'div',
        { className: 'al-dim', key: dim.key },
        h(
          'div',
          { className: 'al-dimHead' },
          h('span', { className: 'al-dimTitle' }, dim.label),
          h('span', { className: 'al-dimHint' }, dim.hint),
          dimStats && dimStats.total ? h(S.Badge, { tone: 'neutral' }, `${dimStats.approved}/${dimStats.total}`) : null,
        ),
        bucket.length
          ? bucket.map((item) =>
              h(ItemCard, {
                key: item.id,
                item,
                onReview: (status) => review(item.id, status),
                onRemove: () => act(assistantlib.removeItem(draft.id, item.id), '已删除'),
                onSaveText: (value) => act(assistantlib.updateItem(draft.id, item.id, { text: value }), '已保存'),
              }),
            )
          : h('div', { className: 'al-empty' }, '这一维度还没有条目。'),
        h(
          'div',
          { className: 'al-itemActions' },
          h(S.OutlineButton, { size: 'sm', onClick: () => addItem(dim.key) }, '新增条目'),
          bucket.length ? h(S.OutlineButton, { size: 'sm', onClick: () => reviewDimension(dim.key, 'approved') }, '整维通过') : null,
          bucket.length ? h(S.OutlineButton, { size: 'sm', onClick: () => reviewDimension(dim.key, 'rejected') }, '整维驳回') : null,
        ),
      );
    }),
    h(
      'div',
      { className: 'al-actions' },
      h(S.PrimaryButton, { onClick: publish, disabled: stats.pending > 0 }, '发布生效'),
      stats.pending ? h(S.OutlineButton, { onClick: () => pushToast('还有条目没审完', 'error') }, '待审未清') : null,
      h(S.OutlineButton, { onClick: () => nav.go({ panel: 'workbench' }) }, '去工作台编排'),
    ),
  );
}

/* ------------------------------------------------------- 已发布助理视图 - */

function PublishedView({ item, refresh, pushToast }) {
  const resource = overlay.effectiveGet(item.key);
  const plans = workbench
    .listPlans()
    .filter((plan) => plan.bindings.some((bind) => bind.kind === 'assistant' && bind.id === item.id));

  const unpublish = () => {
    const result = assistantlib.unpublishProfile(item.id);
    if (!result.ok) {
      pushToast(result.error || '下架失败', 'error');
      return;
    }
    pushToast('已下架');
    refresh();
  };

  return h(
    React.Fragment,
    null,
    h(S.DetailTitle, { title: item.label }, h(S.Badge, { tone: 'success' }, '已发布')),
    h(
      'div',
      { className: 'al-meta' },
      h('span', null, item.id),
      item.category ? h('span', null, item.category) : null,
      item.model ? h('span', null, `模型：${item.model}`) : null,
      h('span', null, `发布于 ${S.when(item.publishedAt)}`),
    ),
    h(S.SectionTitle, null, '身份与定位'),
    h('ul', { className: 'tl-out' }, (item.identity || []).map((line, index) => h('li', { key: index }, line))),
    h(S.SectionTitle, null, '核心职责'),
    h('ul', { className: 'tl-out' }, (item.duties || []).map((line, index) => h('li', { key: index }, line))),
    h(S.SectionTitle, null, '分工边界'),
    h('ul', { className: 'tl-out' }, (item.boundaries || []).map((line, index) => h('li', { key: index }, line))),
    h(S.SectionTitle, null, '工作纪律'),
    h('ul', { className: 'tl-out' }, (item.discipline || []).map((line, index) => h('li', { key: index }, line))),
    h(S.SectionTitle, null, `被使用的自动化编排（${plans.length}）`),
    plans.length
      ? h(
          'div',
          { className: 'as-usage' },
          plans.map((plan) =>
            h(
              'button',
              {
                key: plan.id,
                type: 'button',
                className: 'as-planRow',
                onClick: () => nav.go({ panel: 'workbench', planId: plan.id }),
              },
              h('div', { className: 'as-planBody' }, h('div', { className: 'as-planTitle' }, plan.name)),
              h(S.Badge, { tone: 'neutral' }, '打开'),
            ),
          ),
        )
      : h('p', { className: 'al-dimHint' }, '还没有编排使用这个助理。'),
    h(
      'div',
      { className: 'al-actions' },
      h(S.PrimaryButton, { onClick: () => nav.go({ panel: 'workbench', prefill: { assistants: [item.id] } }) }, '在工作台编排'),
      h(S.OutlineButton, { danger: true, onClick: unpublish }, '下架'),
    ),
    void resource,
  );
}

/* ------------------------------------------------------------ 底库席位 - */

function CatalogView({ resource }) {
  const layers = Array.isArray(resource.layers) ? resource.layers : [];
  return h(
    React.Fragment,
    null,
    h(S.DetailTitle, { title: resource.label }, h(S.Badge, { tone: 'neutral' }, '底库席位')),
    h(
      'div',
      { className: 'al-meta' },
      h('span', null, resource.id),
      resource.category ? h('span', null, resource.category) : null,
      resource.model ? h('span', null, `模型：${resource.model}`) : null,
      layers.length ? h('span', null, `装配层：${layers.join(' · ')}`) : null,
    ),
    h(S.SectionTitle, null, '角色'),
    h('p', { className: 'al-itemText' }, resource.role || '（未登记角色）'),
    h(S.SectionTitle, null, '说明'),
    h('p', { className: 'al-dimHint' }, '底库席位由数据集维护，需要按你的四维标准重写时，复制一份到我的助理里再改。'),
    h(
      'div',
      { className: 'al-actions' },
      h(
        S.PrimaryButton,
        {
          onClick: () => {
            const draft = assistantlib.draftAssistant(`${resource.label}（复制）`, { label: `${resource.label} 副本` });
            assistantlib.saveDraft(draft);
            nav.go({ panel: 'assistants', draftId: draft.id });
          },
        },
        '复制为我的助理草案',
      ),
    ),
  );
}

/* ---------------------------------------------------------------- 主体 - */

function Manager() {
  const [tab, setTab] = React.useState('published');
  const [selected, setSelected] = React.useState('');
  const [query, setQuery] = React.useState('');
  const [toastView, pushToast] = useToast();
  const [, refresh] = React.useState(0);
  const [navTarget] = nav.useNav('assistants');

  const force = () => refresh((n) => n + 1);

  React.useEffect(() => {
    if (!navTarget) return;
    if (navTarget.draftId) {
      setTab('drafts');
      setSelected(navTarget.draftId);
    } else if (navTarget.key) {
      setTab('published');
      setSelected(navTarget.key);
    }
  }, [navTarget && navTarget.seq]);

  const published = assistantlib.listPublished();
  const drafts = assistantlib.listDrafts();
  const catalog = registry.resources('assistant');

  const newDraft = () => {
    const draft = assistantlib.draftAssistant('新助理');
    assistantlib.saveDraft(draft);
    setTab('drafts');
    setSelected(draft.id);
    pushToast('已建草案，点「生成提示词」让 AI 出档案');
  };

  const q = query.trim().toLowerCase();
  const match = (text) => !q || String(text || '').toLowerCase().includes(q);

  const rows = [];
  if (tab === 'published') {
    for (const item of published) {
      if (!match(item.label) && !match(item.id)) continue;
      rows.push({
        key: item.key,
        title: item.label,
        meta: [item.id, item.category, `${(item.duties || []).length} 职责`],
        active: selected === item.key,
        onClick: () => setSelected(item.key),
      });
    }
  } else if (tab === 'drafts') {
    for (const draft of drafts) {
      if (!match(draft.label)) continue;
      const stats = assistantlib.draftStats(draft);
      rows.push({
        key: draft.id,
        title: draft.label,
        meta: [draft.origin === 'pasted' ? 'AI 导入' : '本机生成', `${stats.approved}/${stats.items} 已审`],
        active: selected === draft.id,
        onClick: () => setSelected(draft.id),
      });
    }
  } else {
    for (const resource of catalog) {
      if (!match(resource.label)) continue;
      rows.push({
        key: `assistant:${resource.id}`,
        title: resource.label,
        meta: [resource.id, resource.category, (resource.layers || []).join(' · ')],
        active: selected === `assistant:${resource.id}`,
        onClick: () => setSelected(`assistant:${resource.id}`),
      });
    }
  }

  let detail = null;
  if (tab === 'published') {
    const item = published.find((entry) => entry.key === selected) || published[0] || null;
    if (item) {
      const full = { ...item, identity: (overlay.effectiveGet(item.key) || {}).duties ? item.identity : item.identity };
      detail = h(PublishedView, { item: full, refresh: force, pushToast });
    }
  } else if (tab === 'drafts') {
    const draft = drafts.find((entry) => entry.id === selected) || drafts[0] || null;
    if (draft) detail = h(DraftEditor, { draft, refresh: force, pushToast });
  } else {
    const resource = catalog.find((entry) => `assistant:${entry.id}` === selected) || catalog[0] || null;
    if (resource) detail = h(CatalogView, { resource });
  }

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
          title: '助理库',
          subtitle: '四维档案：身份与定位 / 核心职责 / 分工边界 / 工作纪律。AI 出草案，人逐条审核，发布后才生效。',
          actions: [
            h(S.PrimaryButton, { key: 'new', onClick: newDraft }, '新建助理草案'),
            h(S.OutlineButton, { key: 'workbench', onClick: () => nav.go({ panel: 'workbench' }) }, '去工作台'),
          ],
        }),
        h(S.ChipBar, {
          groups: [
            { id: 'published', label: `我的助理 ${published.length}` },
            { id: 'drafts', label: `待审草案 ${drafts.length}` },
            { id: 'catalog', label: `底库席位 ${catalog.length}` },
          ],
          value: tab,
          onChange: (next) => {
            setTab(next);
            setSelected('');
          },
        }),
        h(S.SearchTools, { value: query, onChange: setQuery, placeholder: '搜索助理' }),
        h(S.RowList, {
          rows,
          empty: tab === 'published' ? '还没有发布助理。点「新建助理草案」开始。' : tab === 'drafts' ? '还没有待审草案' : '底库没有席位',
          onEmptyAction: tab === 'drafts' ? null : newDraft,
        }),
      ),
    ),
    detail ? h(S.Detail, null, detail) : h(S.Detail, null, h('div', { className: 'ws-empty' }, h('div', { className: 'ws-emptyText' }, '暂无内容'))),
    toastView,
  );
}

module.exports = { Manager, CSS };
