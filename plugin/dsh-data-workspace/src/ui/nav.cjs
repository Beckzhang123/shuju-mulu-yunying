'use strict';

/**
 * 跨面板跳转总线：任一资源 chip / "查看任务节点" 等处调用 nav.go(target)，
 * 由各面板自行消费（目标面板需要已挂载）。target 形如：
 *   { panel: 'resources', kind?: 'skill', key: 'skill:sk-01-intake-scope' }
 *   { panel: 'tasklib', draftId?: 'draft-xxx', flowId?: 'flow-xxx', nodeId?: 'S13' }
 *   { panel: 'workbench', planId?: 'plan-xxx' } / { panel: 'workbench', prefill: { assistants: [...] } }
 */

const React = require('react');

let current = null;
let seq = 0;
const subs = new Set();
let selectPanel = null;

function bind(go) {
  selectPanel = typeof go === 'function' ? go : null;
}

function go(target) {
  if (!target || !target.panel) return;
  current = { ...target, seq: ++seq };
  subs.forEach((fn) => {
    try {
      fn();
    } catch (err) {
      /* 单个订阅者异常不影响其他 */
    }
  });
  if (selectPanel) selectPanel(target.panel);
}

/** 读取并清除一条只属于本面板的目标（避免重复消费）。 */
function take(panel) {
  if (current && current.panel === panel) {
    const target = current;
    current = null;
    return target;
  }
  return null;
}

function peek(panel) {
  return current && current.panel === panel ? current : null;
}

/** 面板内订阅：返回 [target, clear] */
function useNav(panel) {
  const [target, setTarget] = React.useState(() => peek(panel));
  React.useEffect(() => {
    const listener = () => setTarget(peek(panel));
    subs.add(listener);
    listener();
    return () => subs.delete(listener);
  }, [panel]);
  const clear = React.useCallback(() => {
    if (current && current.panel === panel) current = null;
  }, [panel]);
  return [target, clear];
}

module.exports = { bind, go, take, peek, useNav };