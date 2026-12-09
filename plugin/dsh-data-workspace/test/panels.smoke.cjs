'use strict';

/**
 * 面板冒烟测试：用 jsdom + react-dom 把五个面板各渲染一遍，
 * 断言不抛异常且关键文案出现。React 从 /tmp/dwtest/node_modules 解析。
 */
const path = require('path');
const Module = require('module');

const REACT_ROOT = '/tmp/dwtest/node_modules';
const originalResolve = Module._resolveFilename;
Module._resolveFilename = function resolve(request, ...rest) {
  if (request === 'react' || request.startsWith('react/')) {
    return originalResolve.call(this, path.join(REACT_ROOT, request), ...rest);
  }
  return originalResolve.call(this, request, ...rest);
};

const { JSDOM } = require(path.join(REACT_ROOT, 'jsdom'));

const dom = new JSDOM('<!doctype html><html><body><div id="root"></div></body></html>', {
  url: 'http://127.0.0.1/',
  pretendToBeVisual: true,
});
global.window = dom.window;
global.document = dom.window.document;
try {
  Object.defineProperty(global, 'navigator', { value: dom.window.navigator, configurable: true });
} catch {
  /* Node 已内置 navigator */
}
global.HTMLElement = dom.window.HTMLElement;
global.Node = dom.window.Node;
global.MutationObserver = dom.window.MutationObserver;
global.getComputedStyle = dom.window.getComputedStyle;
global.requestAnimationFrame = (fn) => setTimeout(fn, 0);
global.cancelAnimationFrame = (id) => clearTimeout(id);
global.IS_REACT_ACT_ENVIRONMENT = true;

const React = require(path.join(REACT_ROOT, 'react'));
const ReactDOMClient = require(path.join(REACT_ROOT, 'react-dom/client'));

const ROOT = path.resolve(__dirname, '..');
const panels = [
  { id: 'resources', file: 'src/ui/resources.cjs', expect: ['资源库'] },
  { id: 'tasklib', file: 'src/ui/tasklib.cjs', expect: ['任务库'] },
  { id: 'assistants', file: 'src/ui/assistants.cjs', expect: ['助理库'] },
  { id: 'workbench', file: 'src/ui/workbench.cjs', expect: ['工作台', '任务流', '资源池（私有 / 公共）'] },
  { id: 'automations', file: 'src/ui/automations.cjs', expect: ['自动化任务', '宿主定时', '工作台成品'] },
];

const { act } = require(path.join(REACT_ROOT, 'react-dom/test-utils'));

let failed = 0;

async function renderPanel(panel) {
  const mod = require(path.join(ROOT, panel.file));
  const Panel = mod.Panel || mod.Manager || mod;
  const container = document.createElement('div');
  document.body.appendChild(container);
  const root = ReactDOMClient.createRoot(container);
  await act(async () => {
    root.render(React.createElement(Panel));
  });
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, 30));
  });
  const text = container.textContent || '';
  const missing = panel.expect.filter((word) => !text.includes(word));
  if (missing.length) {
    failed += 1;
    console.log(`✗ ${panel.id}：缺少文案 ${missing.join('、')}｜实际前 200 字：${text.slice(0, 200).replace(/\s+/g, ' ')}`);
  } else {
    console.log(`✓ ${panel.id}：渲染成功（${text.length} 字）`);
  }
  await act(async () => {
    root.unmount();
  });
  container.remove();
}

/** 工作台专项：资源池两级选择器要能点开并列出资源名。 */
async function checkScopePicker() {
  const mod = require(path.join(ROOT, 'src/ui/workbench.cjs'));
  const Panel = mod.Panel || mod.Manager || mod;
  const container = document.createElement('div');
  document.body.appendChild(container);
  const root = ReactDOMClient.createRoot(container);
  await act(async () => {
    root.render(React.createElement(Panel));
  });
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, 30));
  });

  const buttons = Array.from(container.querySelectorAll('.wb-poolCell'));
  const privateCell = buttons.find((b) => (b.textContent || '').startsWith('私有'));
  if (!privateCell) {
    failed += 1;
    console.log('✗ workbench：资源池没有「私有」入口');
  } else {
    await act(async () => {
      privateCell.dispatchEvent(new dom.window.MouseEvent('click', { bubbles: true }));
    });
    const picks = container.querySelectorAll('.wb-pickItem');
    const tabs = Array.from(container.querySelectorAll('.wb-scopeTab')).map((t) => t.textContent);
    if (!picks.length) {
      failed += 1;
      console.log('✗ workbench：点开私有后没有列出资源名');
    } else {
      console.log(`✓ workbench：两级选择器可用（${tabs.join(' / ')}，私有 ${picks.length} 项）`);
    }
  }

  await act(async () => {
    root.unmount();
  });
  container.remove();
}

(async () => {
  for (const panel of panels) {
    try {
      await renderPanel(panel);
    } catch (err) {
      failed += 1;
      console.log(`✗ ${panel.id}：${err && err.stack ? err.stack.split('\n').slice(0, 6).join('\n') : err}`);
    }
  }
  try {
    await checkScopePicker();
  } catch (err) {
    failed += 1;
    console.log(`✗ workbench 选择器：${err && err.stack ? err.stack.split('\n').slice(0, 6).join('\n') : err}`);
  }
  console.log(failed ? `\n${failed} 个面板失败` : '\n全部面板通过');
  process.exit(failed ? 1 : 0);
})();
