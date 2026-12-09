'use strict';

/**
 * 自动化任务面板：把两类自动化任务并到一个列表。
 *
 *   宿主定时任务  来自 `ctx.remote.schedule.catalog()`，存在 Host 侧，有真正的定时器、
 *                  投递记录与执行历史；本面板只读 + 发起一次立即运行。
 *   工作台成品    来自工作台已发布的编排（localStorage），是「节点 × 资源 × 助理」的
 *                  绑定快照；可删除、可导出契约，但没有定时器。
 *
 * 面板版式沿用宿主「自动化任务」页：左列列表 / 右列详情 / 底部操作条。
 */
const React = require('react');
const { h, useToast } = require('./base.cjs');
const S = require('./shell.cjs');
const auto = require('../engine/automations.cjs');
const workbench = require('../engine/workbench.cjs');

const CSS = [
  '.am-source{display:inline-flex;align-items:center;gap:4px;padding:1px 7px;border-radius:9px;font-size:10px;line-height:15px;border:0.5px solid var(--dsw-alias-border-l3);color:var(--dsw-alias-label-secondary);}',
  '.am-source[data-source="host"]{color:var(--dsw-alias-state-business-primary);border-color:color-mix(in srgb, var(--dsw-alias-state-business-primary) 40%, var(--dsw-alias-border-l3));}',
  '.am-statRow{display:flex;gap:16px;flex-wrap:wrap;padding:0 0 12px;font-size:12px;color:var(--dsw-alias-label-tertiary);}',
  '.am-statRow b{color:var(--dsw-alias-label-primary);font-weight:600;}',
  '.am-note{font-size:12px;line-height:19px;color:var(--dsw-alias-label-tertiary);padding:10px 12px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;margin-bottom:12px;}',
  '.am-pre{font-family:var(--dsw-alias-font-mono, ui-monospace, SFMono-Regular, Menlo, monospace);font-size:11px;line-height:17px;color:var(--dsw-alias-label-secondary);white-space:pre-wrap;word-break:break-all;}',
].join('');

const SOURCE_LABEL = { host: '宿主定时', local: '工作台成品' };

const STATUS_TEXT = {
  active: '生效中',
  paused: '已暂停',
  ended: '已结束',
  published: '已发布',
};

/** 下载 JSON 契约到本地文件。 */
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

/**
 * 宿主定时任务的远端适配层。
 *
 * `deps` 由宿主注入：{ catalog, run }。缺任何一项时，宿主部分整体降级为
 * 「不可用」——这是远程权限被拒时的正常表现，面板不因此崩溃。
 */
function useHostTasks(deps, reloadToken) {
  const [state, setState] = React.useState({ status: 'loading', tasks: [], error: null });
  React.useEffect(() => {
    let alive = true;
    if (!deps || typeof deps.catalog !== 'function') {
      setState({ status: 'unavailable', tasks: [], error: null });
      return () => {
        alive = false;
      };
    }
    setState((prev) => ({ ...prev, status: 'loading' }));
    Promise.resolve()
      .then(() => deps.catalog())
      .then((result) => {
        if (!alive) return;
        if (result && result.ok) setState({ status: 'ready', tasks: result.value || [], error: null });
        else setState({ status: 'error', tasks: [], error: (result && result.error && result.error.code) || 'unknown' });
      })
      .catch((err) => {
        if (!alive) return;
        setState({ status: 'error', tasks: [], error: (err && err.message) || 'unknown' });
      });
    return () => {
      alive = false;
    };
  }, [deps, reloadToken]);
  return state;
}

/* ------------------------------------------------------------- 详情面板 - */

function DetailBody({ item, tab, onRun, onDelete, onExport, busy }) {
  if (!item) return null;
  const detail = item.detail || {};
  const isHost = item.source === 'host';

  const overview = h(
    React.Fragment,
    null,
    h(
      S.DetailTitle,
      { title: item.title },
      h(S.Badge, { tone: item.statusTone || 'neutral' }, STATUS_TEXT[item.status] || item.status),
      h('span', { className: 'am-source', 'data-source': item.source }, SOURCE_LABEL[item.source] || item.source),
    ),
    h(S.SectionTitle, null, '触发规则'),
    h(
      S.FieldGroup,
      null,
      h(S.FieldRow, { label: '规则' }, h(S.ValueFace, null, item.rule)),
      h(S.FieldRow, { label: '投递目标' }, h(S.ValueFace, null, item.target)),
      h(S.FieldRow, { label: '下次触发' }, h(S.ValueFace, null, item.next)),
      h(S.FieldRow, { label: '最近一次' }, h(S.ValueFace, null, item.last)),
    ),
    h(S.SectionTitle, null, '内容'),
    h(S.FieldGroup, null, h(S.FieldRow, { label: '提示词 / 节点' }, h(S.ValueFace, null, item.prompt || '—'))),
    isHost && detail.involvedSessionIds && detail.involvedSessionIds.length
      ? h(
          S.FieldGroup,
          null,
          h(S.FieldRow, { label: '关联会话' }, h(S.ValueFace, null, `${detail.involvedSessionIds.length} 个`)),
        )
      : null,
    !isHost
      ? h(
          S.SectionTitle,
          null,
          '节点绑定',
        )
      : null,
    !isHost
      ? h(
          S.FieldGroup,
          null,
          workbench.publishedSummary(detail).map((node) =>
            h(
              S.FieldRow,
              { key: node.nodeId, label: node.nodeId },
              h(
                S.ValueFace,
                null,
                [
                  node.resources.length ? `资源 ${node.resources.length}` : null,
                  node.assistants.length ? `助理 ${node.assistants.length}` : null,
                ]
                  .filter(Boolean)
                  .join(' · ') || '未绑定',
              ),
            ),
          ),
        )
      : null,
    h(
      S.SaveFooter,
      {
        left: isHost
          ? '宿主定时任务由 Host 侧维护，此处只读。'
          : '工作台成品没有定时器，可导出契约或删除。',
        right: h(
          React.Fragment,
          null,
          isHost
            ? h(
                S.PrimaryButton,
                { onClick: () => onRun(item), disabled: busy || item.status !== 'active' },
                '立即运行',
              )
            : null,
          !isHost
            ? h(S.OutlineButton, { onClick: () => onExport(item) }, '导出契约')
            : null,
          !isHost
            ? h(S.OutlineButton, { danger: true, onClick: () => onDelete(item) }, '删除')
            : null,
        ),
      },
    ),
  );

  const raw = h(
    React.Fragment,
    null,
    h(S.DetailTitle, { title: '原始数据' }),
    h(S.SectionTitle, null, '宿主条目 / 已发布快照'),
    h(S.FieldGroup, null, h(S.FieldRow, { label: 'JSON' }, h('span', { className: 'am-pre' }, JSON.stringify(detail, null, 2)))),
  );

  return tab === 'raw' ? raw : overview;
}

/* --------------------------------------------------------------- 主面板 - */

function Manager({ host }) {
  const [toastView, pushToast] = useToast();
  const [source, setSource] = React.useState('all');
  const [query, setQuery] = React.useState('');
  const [selected, setSelected] = React.useState(null);
  const [tab, setTab] = React.useState('overview');
  const [busy, setBusy] = React.useState(false);
  const [reloadToken, setReloadToken] = React.useState(0);
  const [published, setPublished] = React.useState(() => workbench.listPublished());

  const hostState = useHostTasks(host, reloadToken);

  const refreshLocal = React.useCallback(() => {
    setPublished(workbench.listPublished());
  }, []);

  React.useEffect(() => {
    const timer = setInterval(refreshLocal, 4000);
    return () => clearInterval(timer);
  }, [refreshLocal]);

  const items = React.useMemo(() => auto.merge(hostState.tasks, published), [hostState.tasks, published]);
  const visible = React.useMemo(() => auto.filter(items, { source, query }), [items, source, query]);
  const counts = React.useMemo(() => auto.stats(items), [items]);

  // 选中项带来源，避免 host / local 的 id 撞车。
  const selectedItem = React.useMemo(() => {
    if (!selected) return null;
    const found = items.find((item) => item.id === selected.id && item.source === selected.source);
    return found || null;
  }, [items, selected]);

  const pick = (item) => {
    setSelected({ id: item.id, source: item.source });
    setTab('overview');
  };

  const runHost = async (item) => {
    if (!host || typeof host.run !== 'function') {
      pushToast('宿主未开放运行接口', 'error');
      return;
    }
    setBusy(true);
    try {
      const result = await host.run(item.id);
      if (result && result.ok) {
        pushToast('已投递到队列', 'info');
        setReloadToken((n) => n + 1);
      } else {
        const code = result && result.error && result.error.code;
        pushToast(code === 'schedule_execution_pending' ? '上一次运行尚未结束' : '运行失败', 'error');
      }
    } catch (err) {
      pushToast(`运行失败：${(err && err.message) || '未知错误'}`, 'error');
    } finally {
      setBusy(false);
    }
  };

  const removeLocal = (item) => {
    const result = workbench.removePublished(item.id);
    if (result.ok) {
      pushToast('已删除', 'info');
      refreshLocal();
      setSelected(null);
    } else {
      pushToast(result.error || '删除失败', 'error');
    }
  };

  const exportContract = (item) => {
    const publishedTask = workbench.getPublished(item.id);
    if (!publishedTask) {
      pushToast('自动化任务不存在', 'error');
      return;
    }
    const text = JSON.stringify(workbench.contract(publishedTask), null, 2);
    const ok = download(`${item.title || 'automation'}.json`, text);
    pushToast(ok ? '契约已导出' : '导出失败', ok ? 'info' : 'error');
  };

  const chipGroups = [
    { id: 'all', label: `全部 ${counts.total}` },
    { id: 'host', label: `宿主定时 ${counts.host}` },
    { id: 'local', label: `工作台成品 ${counts.local}` },
  ];

  const rows = visible.map((item) => ({
    key: `${item.source}:${item.id}`,
    icon: item.source === 'host' ? h(S.ClockIcon) : h(S.ChevronIcon, { open: true }),
    title: item.title,
    meta: [item.rule, item.target, item.next],
    end: h(S.Badge, { tone: item.statusTone || 'neutral' }, STATUS_TEXT[item.status] || item.status),
    active: Boolean(selected) && selected.id === item.id && selected.source === item.source,
    onClick: () => pick(item),
  }));

  return h(
    S.Page,
    null,
    h(
      S.PageScroll,
      null,
      h(
        S.PageContent,
        null,
        h(
          S.PageHeading,
          {
            title: '自动化任务',
            subtitle: '宿主定时任务与工作台已发布成品并到一个列表',
            actions: h(
              S.OutlineButton,
              {
                onClick: () => {
                  refreshLocal();
                  setReloadToken((n) => n + 1);
                },
              },
              '刷新',
            ),
          },
        ),
        h(
          'div',
          null,
          h(
            'div',
            { className: 'am-statRow' },
            h('span', null, '生效中 ', h('b', null, counts.active)),
            h('span', null, '已发布 ', h('b', null, counts.published)),
            h('span', null, '已暂停 ', h('b', null, counts.paused)),
            h('span', null, '已结束 ', h('b', null, counts.ended)),
          ),
          h(S.ChipBar, { groups: chipGroups, value: source, onChange: setSource }),
          h(S.SearchTools, { value: query, onChange: setQuery, placeholder: '搜索任务名、规则或目标' }),
          hostState.status === 'unavailable'
            ? h(
                'div',
                { className: 'am-note' },
                '当前身份没有宿主定时任务的读取权限，列表只显示工作台已发布的成品。',
              )
            : null,
          hostState.status === 'error'
            ? h('div', { className: 'am-note' }, '宿主定时任务读取失败，点「刷新」可重试。')
            : null,
          h(S.RowList, {
            rows,
            empty: source === 'host' ? '还没有宿主定时任务' : '还没有已发布的自动化任务',
            emptyIcon: h(S.ClockIcon),
            emptyActionLabel: '去工作台发布',
            onEmptyAction: source === 'local' ? () => pushToast('请到「工作台」发布一个自动化任务', 'info') : undefined,
          }),
        ),
      ),
    ),
    selectedItem
      ? h(
          S.Detail,
          {
            tabs: [
              { id: 'overview', label: '概览' },
              { id: 'raw', label: '原始数据' },
            ],
            active: tab,
            onTab: setTab,
            onClose: () => setSelected(null),
          },
          h(DetailBody, {
            item: selectedItem,
            tab,
            busy,
            onRun: runHost,
            onDelete: removeLocal,
            onExport: exportContract,
          }),
        )
      : null,
    toastView,
  );
}

module.exports = { Manager, Panel: Manager, CSS };
