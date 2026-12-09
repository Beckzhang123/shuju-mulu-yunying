'use strict';

/**
 * 侧边栏图标：16×16 SVG，跟随 currentColor，描边风格与宿主图标一致。
 */
const React = require('react');

const h = React.createElement;

function WorkbenchV2Icon({ size }) {
  const px = size || 16;
  return h(
    'svg',
    {
      width: px,
      height: px,
      viewBox: '0 0 16 16',
      fill: 'none',
      stroke: 'currentColor',
      strokeWidth: 1.4,
      strokeLinecap: 'round',
      strokeLinejoin: 'round',
      'aria-hidden': true,
      focusable: false,
    },
    [
      h('rect', { key: 'a', x: 1.8, y: 2.2, width: 5.2, height: 4, rx: 1.1 }),
      h('rect', { key: 'b', x: 9, y: 2.2, width: 5.2, height: 4, rx: 1.1 }),
      h('rect', { key: 'c', x: 1.8, y: 8.2, width: 12.4, height: 5.6, rx: 1.3 }),
      h('path', { key: 'd', d: 'M4.3 11h3.1M4.3 13.1h6' }),
    ],
  );
}

module.exports = { WorkbenchV2Icon };
