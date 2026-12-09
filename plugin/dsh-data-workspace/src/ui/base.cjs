/**
 * 数据工作台 · 基础工具
 *
 * 只保留三面板共用的最小集合：h/cx/fmt、跨面板刷新订阅、toast。
 * 版式与控件全部由 shell.cjs 提供（按宿主「自动化任务」页规格：左列表 + 右详情）。
 */
const React = require('react');
const { useCallback, useEffect, useState } = React;

const h = React.createElement;

/* ---------------------------------------------------------------- store --- */

const listeners = new Set();

function notify() {
  for (const listener of listeners) listener();
}

/**
 * useStore(read?, write?)
 *   const [, refresh] = useStore()                      → 只订阅重渲染
 *   const [value, setValue] = useStore(read, write)      → 读快照 + 写并广播
 * 任一写操作（含别处写入）都会让本组件重渲染。
 */
function useStore(read, write) {
  const [, force] = useState(0);
  useEffect(() => {
    const listener = () => force((n) => n + 1);
    listeners.add(listener);
    return () => listeners.delete(listener);
  }, []);
  const setValue = useCallback(
    (next) => {
      if (write) write(next);
      notify();
    },
    [write],
  );
  return [read ? read() : undefined, setValue];
}

/* ------------------------------------------------------------- formatting - */

const fmt = {
  /** 1234567 → 1,234,567 */
  num(value) {
    const n = Number(value);
    if (!Number.isFinite(n)) return '—';
    return n.toLocaleString('zh-CN');
  },
  /** 毫秒 → 中文时长 */
  ms(value) {
    const n = Number(value);
    if (!Number.isFinite(n) || n < 0) return '—';
    if (n < 1000) return `${Math.round(n)} ms`;
    if (n < 60000) return `${(n / 1000).toFixed(1)} s`;
    if (n < 3600000) return `${(n / 60000).toFixed(1)} min`;
    return `${(n / 3600000).toFixed(2)} h`;
  },
  pct(value, digits = 0) {
    const n = Number(value);
    if (!Number.isFinite(n)) return '—';
    return `${(n * 100).toFixed(digits)}%`;
  },
  text(value, fallback = '—') {
    if (value === null || value === undefined || value === '') return fallback;
    return String(value);
  },
};

function cx(...parts) {
  return parts.filter(Boolean).join(' ');
}

/* ---------------------------------------------------------------- toast --- */

function useToast() {
  const [items, setItems] = useState([]);
  const push = useCallback((message, tone = 'info') => {
    const id = Math.random().toString(36).slice(2);
    setItems((list) => list.concat({ id, message, tone }));
    setTimeout(() => setItems((list) => list.filter((item) => item.id !== id)), 2600);
  }, []);
  const view = h(
    'div',
    { className: 'ws-toastWrap', role: 'status', 'aria-live': 'polite' },
    items.map((item) =>
      h(
        'div',
        {
          key: item.id,
          className: 'ws-toast',
          style: item.tone === 'error' ? { borderColor: 'var(--dsw-alias-state-error-primary)' } : undefined,
        },
        item.message,
      ),
    ),
  );
  return [view, push];
}

module.exports = { h, cx, fmt, notify, useStore, useToast };