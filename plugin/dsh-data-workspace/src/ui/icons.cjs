/**
 * 数据工作台 · 图标
 *
 * 侧边栏图标必须渲染成 16×16 的 SVG 并跟随 currentColor（与宿主图标风格一致）。
 */
const React = require('react');

const h = React.createElement;

function frame(children, size) {
  return h(
    'svg',
    {
      width: size || 16,
      height: size || 16,
      viewBox: '0 0 16 16',
      fill: 'none',
      stroke: 'currentColor',
      strokeWidth: 1.4,
      strokeLinecap: 'round',
      strokeLinejoin: 'round',
      'aria-hidden': true,
      focusable: false,
    },
    children,
  );
}

/** 资源库：叠层卡片 */
function ResourcesIcon({ size }) {
  return frame(
    [
      h('rect', { key: 'a', x: 1.8, y: 1.8, width: 8.4, height: 8.4, rx: 1.4 }),
      h('path', { key: 'b', d: 'M4.6 4.6h4.8M4.6 7.2h3.2' }),
      h('path', { key: 'c', d: 'M5.6 10.2v4.2M3.5 12.3h4.2' }),
    ],
    size,
  );
}

/** 任务库：串联节点 */
function ChainsIcon({ size }) {
  return frame(
    [
      h('circle', { key: 'a', cx: 3.6, cy: 8, r: 1.9 }),
      h('circle', { key: 'b', cx: 8, cy: 4.2, r: 1.9 }),
      h('circle', { key: 'c', cx: 8, cy: 11.8, r: 1.9 }),
      h('path', { key: 'd', d: 'M5.2 6.9 6.6 5.4M5.2 9.1l1.4 1.5M8 6.1v3.8' }),
    ],
    size,
  );
}

/** 助理库：四维档案的执行主体 */
function AssistantsIcon({ size }) {
  return frame(
    [
      h('circle', { key: 'a', cx: 8, cy: 5.2, r: 2.5 }),
      h('path', { key: 'b', d: 'M3.2 13.2c.6-2.4 2.5-3.7 4.8-3.7s4.2 1.3 4.8 3.7' }),
      h('path', { key: 'c', d: 'M12.4 3.4h2.2' }),
      h('path', { key: 'd', d: 'M12.4 6.2h2.2' }),
    ],
    size,
  );
}

/** 工作台：三列编排（任务流 / 资源 / 助理） */
function WorkshopIcon({ size }) {
  return frame(
    [
      h('rect', { key: 'a', x: 1.8, y: 9, width: 5, height: 5, rx: 1.2 }),
      h('rect', { key: 'b', x: 9.2, y: 9, width: 5, height: 5, rx: 1.2 }),
      h('rect', { key: 'c', x: 5.5, y: 2, width: 5, height: 5, rx: 1.2 }),
      h('path', { key: 'd', d: 'M8 7v1.2M4.3 9V8h7.4v1' }),
    ],
    size,
  );
}

/** 自动化任务：时钟 + 闪电（定时与成品合流） */
function AutomationIcon({ size }) {
  return frame(
    [
      h('circle', { key: 'a', cx: 8, cy: 8, r: 5.6 }),
      h('path', { key: 'b', d: 'M8 4.9V8l2.2 1.4' }),
      h('path', { key: 'c', d: 'M10.4 11.1 9.6 14' }),
    ],
    size,
  );
}

module.exports = {
  AssistantsIcon,
  ResourcesIcon,
  ChainsIcon,
  WorkshopIcon,
  AutomationIcon,
  frame,
};