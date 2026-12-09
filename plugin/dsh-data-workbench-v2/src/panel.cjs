'use strict';

/**
 * 数据工作台 V2.0 · 主面板
 *
 * 整个应用是一份自包含的单文件 HTML（内联 CSS + 原生 JS，零外部请求），
 * 与《功能规格说明书 V1.0》附录 A–G 的内置数据一致。这里把它放进一个
 * 填满主面板的 iframe：
 *   - srcDoc 隔离，应用的 html/body 样式与宿主 shell 互不污染；
 *   - 宿主 CSP 允许内联脚本（已实测），应用可直接运行；
 *   - 应用自身负责滚动（100vh），所以这里只需要给出准确的像素高度。
 */
const React = require('react');
const APP_HTML = require('./generated/app-html.cjs');

/**
 * 面板代码跑在浏览器里，读不到宿主 env；由宿主 /api/mode 告知是否启用真实 agent。
 * 关闭时注入 window.__WB_AGENT_OFF，让页面的 45 条确定性用例走内置演示脚本。
 */
const APP_HTML_AGENT_OFF = APP_HTML.replace('<head>', '<head><script>window.__WB_AGENT_OFF=1</script>');
const { WorkbenchV2Icon } = require('./icon.cjs');

const h = React.createElement;

const HOST_STYLE = {
  position: 'relative',
  width: '100%',
  height: '100%',
  minHeight: 0,
  overflow: 'hidden',
  background: '#f2f5fb',
};

const FRAME_BASE = {
  width: '100%',
  border: '0',
  display: 'block',
  background: '#f2f5fb',
  colorScheme: 'light',
};

/** 主面板：把单文件应用塞进一个恰好填满可用高度的 iframe。 */
function WorkbenchV2Panel() {
  const hostRef = React.useRef(null);
  const [height, setHeight] = React.useState(0);
  const [frameHtml, setFrameHtml] = React.useState(null);

  React.useEffect(() => {
    let alive = true;
    fetch('/plugins/data-workbench/api/mode', { cache: 'no-store' })
      .then((res) => (res.ok ? res.json() : null))
      .then((mode) => {
        if (alive) setFrameHtml(mode && mode.agent === false ? APP_HTML_AGENT_OFF : APP_HTML);
      })
      .catch(() => { if (alive) setFrameHtml(APP_HTML); });
    return () => { alive = false; };
  }, []);

  React.useLayoutEffect(() => {
    const el = hostRef.current;
    if (!el) return undefined;

    const measure = () => {
      const rect = el.getBoundingClientRect();
      // 主面板通常已是满高；若父级没有撑开，就退回「铺满到窗口底部」。
      const available = Math.max(
        Math.round(rect.height),
        Math.round(window.innerHeight - Math.max(rect.top, 0)),
      );
      setHeight((prev) => (prev === available ? prev : available));
    };

    measure();
    let observer = null;
    if (typeof ResizeObserver === 'function') {
      observer = new ResizeObserver(measure);
      observer.observe(el);
    }
    window.addEventListener('resize', measure);
    const raf = typeof requestAnimationFrame === 'function' ? requestAnimationFrame(measure) : 0;
    return () => {
      if (observer) observer.disconnect();
      window.removeEventListener('resize', measure);
      if (raf) cancelAnimationFrame(raf);
    };
  }, []);

  return h(
    'div',
    { ref: hostRef, className: 'dsh-data-workbench-v2', style: HOST_STYLE },
    height > 0 && frameHtml
      ? h('iframe', {
          key: 'app',
          className: 'dsh-data-workbench-v2-frame',
          title: '数据工作台V2.1',
          srcDoc: frameHtml,
          style: Object.assign({}, FRAME_BASE, { height: height + 'px' }),
          allow: 'clipboard-write',
        })
      : null,
  );
}

module.exports = { WorkbenchV2Panel, WorkbenchV2Icon };
