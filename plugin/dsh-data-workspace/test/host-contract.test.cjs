'use strict';

/**
 * 宿主契约集成测试：用宿主真实加载方式跑 client.js，
 * 断言五个面板都注册到 sidebar.panellist 与 main 两个 slot。
 *
 * 加载方式对齐宿主：window.__ModuleLoader__.load({ id, factory })，
 * factory(require) 里 require 是宿主的 makeRequire。
 */
const path = require('path');
const Module = require('module');
const fs = require('fs');
const vm = require('vm');

const REACT_ROOT = '/tmp/dwtest/node_modules';
const originalResolve = Module._resolveFilename;
Module._resolveFilename = function resolve(request, ...rest) {
  if (request === 'react' || request.startsWith('react/')) {
    return originalResolve.call(this, path.join(REACT_ROOT, request), ...rest);
  }
  return originalResolve.call(this, request, ...rest);
};

const ROOT = path.resolve(__dirname, '..');
const BUNDLE = path.join(ROOT, 'client.js');

/* ------------------------------------------------------- 宿主 mock --- */

/** 收集 slot 注册：模拟 ctx.slots.register/inject 的语义。 */
function createSlots() {
  const registries = new Map();
  const injections = new Map();
  const disposers = [];
  return {
    registries,
    injections,
    disposers,
    inject(key, cb) {
      if (!injections.has(key)) injections.set(key, []);
      injections.get(key).push(cb);
      const dispose = cb();
      disposers.push(dispose);
      return dispose;
    },
    register(options, component) {
      const key = options.name;
      if (!registries.has(key)) registries.set(key, []);
      const entry = { options, component };
      registries.get(key).push(entry);
      return () => {
        const list = registries.get(key) || [];
        const index = list.indexOf(entry);
        if (index >= 0) list.splice(index, 1);
      };
    },
    entriesOfSlot(key) {
      return registries.get(key) || [];
    },
  };
}

function createCtx() {
  const slots = createSlots();
  const selected = [];
  const injected = [];
  const ctx = {
    slots,
    layout: {
      selectPanel(id) {
        selected.push(id);
      },
    },
    inject(deps, cb) {
      injected.push(deps);
      const dispose = cb(ctx);
      return dispose;
    },
    effect(fn) {
      return fn();
    },
    reflect: {
      provide() {
        return () => {};
      },
    },
    on() {
      return () => {};
    },
    get() {
      return undefined;
    },
  };
  return { ctx, selected, injected, slots };
}

/* -------------------------------------------------- 加载宿主 bundle --- */

function loadBundle() {
  const source = fs.readFileSync(BUNDLE, 'utf8');
  let registered = null;
  const sandbox = {
    window: {
      __ModuleLoader__: {
        load(entry) {
          registered = entry;
        },
      },
    },
    console,
  };
  sandbox.globalThis = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(source, sandbox, { filename: BUNDLE });
  if (!registered) throw new Error('client.js 未调用 window.__ModuleLoader__.load');
  return registered;
}

/* ------------------------------------------------------------ 断言 --- */

let failures = 0;
function assert(condition, message) {
  if (condition) {
    console.log(`  ✓ ${message}`);
  } else {
    failures += 1;
    console.error(`  ✗ ${message}`);
  }
}

const EXPECTED = [
  { id: 'resources', title: '资源库' },
  { id: 'tasklib', title: '任务库' },
  { id: 'assistants', title: '助理库' },
  { id: 'workbench', title: '工作台' },
  { id: 'automations', title: '自动化任务' },
];

console.log('宿主契约集成测试：加载 client.js 并注册五个面板');

const entry = loadBundle();
assert(entry.id === 'dsh-data-workspace', `包 id = ${entry.id}`);

const { ctx, selected, injected, slots } = createCtx();
const api = entry.factory((spec) => {
  if (spec === 'react' || spec.startsWith('react/')) {
    return require(path.join(REACT_ROOT, spec));
  }
  throw new Error(`client.js 请求了未 mock 的宿主模块：${spec}`);
});

assert(typeof api.apply === 'function', '导出 apply()');
assert(Array.isArray(api.inject), `导出 inject = ${JSON.stringify(api.inject)}`);
assert(
  api.inject.includes('slots') && api.inject.includes('layout'),
  `Cordis inject 声明 slots 与 layout（实际 ${JSON.stringify(api.inject)}）`,
);
assert(Array.isArray(api.MODULES) && api.MODULES.length === 5, `MODULES 数量 = ${(api.MODULES || []).length}`);

api.apply(ctx);

/* sidebar.panellist：五个图标行 */
const panelList = slots.entriesOfSlot('sidebar.panellist');
assert(panelList.length === 5, `sidebar.panellist 注册数 = ${panelList.length}`);
for (const panel of EXPECTED) {
  const found = panelList.find((item) => item.options.id === panel.id);
  assert(Boolean(found), `sidebar.panellist 含 ${panel.id}`);
  if (found) {
    assert(found.options.label() === panel.title, `${panel.id} 标签 = ${found.options.label()}`);
    assert(typeof found.options.order === 'number', `${panel.id} 有 order`);
    assert(typeof found.component === 'function', `${panel.id} 有图标组件`);
  }
}

/* main：五个 keyed 面板 */
const mainList = slots.entriesOfSlot('main');
assert(mainList.length === 5, `main 注册数 = ${mainList.length}`);
for (const panel of EXPECTED) {
  const found = mainList.find((item) => item.options.key === panel.id);
  assert(Boolean(found), `main 含 ${panel.id}`);
  if (found) {
    assert(typeof found.component === 'function', `${panel.id} 有面板组件`);
    assert(found.options.inject && typeof found.options.inject().module === 'object', `${panel.id} inject 提供 module`);
    assert(typeof found.options.inject().go === 'function', `${panel.id} inject 提供 go()`);
  }
}

/* 面板跳转：go() 走 ctx.layout.selectPanel */
const workbenchEntry = mainList.find((item) => item.options.key === 'workbench');
workbenchEntry.options.inject().go('resources');
assert(selected[selected.length - 1] === 'resources', `go('resources') 调用 layout.selectPanel（实际 ${selected.join(',')}）`);

/* 顺序 */
const orders = panelList.map((item) => item.options.order);
assert(
  orders.every((value, index) => index === 0 || value > orders[index - 1]),
  `面板 order 递增（${orders.join(',')}）`,
);

if (failures) {
  console.error(`\n宿主契约集成测试失败：${failures} 项`);
  process.exit(1);
}
console.log('\n宿主契约集成测试通过');
