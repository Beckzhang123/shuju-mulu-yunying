/*
 * 数据工作台 V2.0 · 页面侧 agent 客户端
 *
 * 由 build.mjs 内联进 ui/app.html 的最后一个 <script>。职责：
 *   1. 和父窗口（DSH 面板插件）握手，确认 8 个 AI 助手已接到真实 DSH agent；
 *   2. 把页面聊天请求发给真实 agent，并把流式输出写回聊天气泡；
 *   3. 与 Host 同步「域数据」（流程/资源/助理/自动化/AI 任务），
 *      让 agent 的工具改动实时回到页面，页面上的手工改动也回写给 agent。
 *
 * 没有父窗口（单独打开 app.html）或 ?e2e=1 时保持原有的演示脚本回复。
 */
(function () {
  if (window.__wbAgentInstalled) return;
  window.__wbAgentInstalled = true;

  var AGENT = window.__wbAgent = {
    ready: false,
    e2e: false,
    rev: 0,
    seq: 0,
    waiters: {},
    lastPushed: '',
    active: null,
    synced: false,
    timer: null,
  };

  // 演示/确定性测试模式：45 条 spec 用例要求 AI 面板保持页面内置脚本。
  // 宿主在面板 srcdoc 的 <head> 里注入 window.__WB_AGENT_OFF=1 时关闭真实 agent 接管
  // （注意这里不能出现字面量 script 结束标签，否则会把内联脚本提前截断）。
  if (window.__WB_AGENT_OFF) return;

  var DOMAIN_KEYS = ['templateId', 'workflow', 'matched', 'published', 'publishedAuto', 'proposal',
    'batch', 'resources', 'assistants', 'activeAssistant', 'automations', 'aiTasks'];

  function post(message) {
    message.__dshwb = 1;
    try { if (parent && parent !== window) parent.postMessage(message, '*'); } catch (error) { /* standalone */ }
  }

  function http(method, path, body) {
    return new Promise(function (resolve, reject) {
      var id = 'h' + (++AGENT.seq);
      AGENT.waiters[id] = { resolve: resolve, reject: reject };
      post({ kind: 'http', id: id, request: { method: method, path: path, body: body } });
    });
  }

  AGENT.http = http;

  function domainSnapshot() {
    var domain = {};
    DOMAIN_KEYS.forEach(function (key) { domain[key] = state[key]; });
    var tpl = (DATA.templates || []).filter(function (t) { return t.id === state.templateId; })[0];
    var nodes = wfNodes();
    var resources = 0;
    nodes.forEach(function (node) { resources += (node.resources || []).length; });
    domain.meta = {
      templateId: state.templateId,
      templateName: tpl ? tpl.name : state.templateId,
      groups: state.workflow.length,
      nodes: nodes.length,
      gates: nodes.filter(function (node) { return isGateNode(node); }).length,
      resources: resources,
      templates: (DATA.templates || []).map(function (t) { return { id: t.id, name: t.name }; }),
    };
    return domain;
  }

  function applyDomain(domain) {
    if (!domain || typeof domain !== 'object') return;
    DOMAIN_KEYS.forEach(function (key) {
      if (Object.prototype.hasOwnProperty.call(domain, key) && domain[key] !== undefined) state[key] = domain[key];
    });
    render();
  }

  function pushDomain() {
    if (!AGENT.ready) return;
    var snapshot = domainSnapshot();
    var serialized = JSON.stringify(snapshot);
    if (serialized === AGENT.lastPushed) return;
    AGENT.lastPushed = serialized;
    http('POST', '/state', { baseRev: AGENT.rev, domain: snapshot, origin: 'ui' }).then(function (response) {
      if (response.status === 200 && response.json && response.json.ok) {
        AGENT.rev = response.json.rev;
      } else if (response.status === 409 && response.json && response.json.domain) {
        AGENT.rev = response.json.rev;
        AGENT.lastPushed = '';
        applyDomain(response.json.domain);
        toast('页面数据已被 agent 更新，已同步到最新版本', 'warn');
      }
    }).catch(function () { /* store offline: keep local */ });
  }

  function pullDomain() {
    if (!AGENT.ready) return;
    http('GET', '/state').then(function (response) {
      if (response.status === 200 && response.json) {
        AGENT.rev = response.json.rev || 0;
        if (response.json.domain) {
          applyDomain(response.json.domain);
          AGENT.lastPushed = JSON.stringify(domainSnapshot());
        } else if (!AGENT.synced) {
          pushDomain();
        }
        AGENT.synced = true;
      }
    }).catch(function () { /* keep page state */ });
  }

  var PAGE_TITLE = {
    workbench: '工作台', tasks: '流程库', automations: '自动化任务', assistants: '助理库',
    skills: '技能库', knowledge: '知识库', tools: '工具库', models: '模型库',
  };

  function pageContext(page) {
    var nodes = wfNodes();
    var matched = nodes.filter(function (node) { return node.matched; }).length;
    var res = state.resources || {};
    var lines = [
      '【页面】' + (PAGE_TITLE[page] || page) + '（数据工作台 V2.0）',
      '【页面现状】流程 ' + state.templateId + '：' + state.workflow.length + ' 个 L5 / ' + nodes.length +
        ' 个节点 / ' + nodes.filter(function (node) { return isGateNode(node); }).length + ' 道人工门；已匹配 ' + matched + '/' + nodes.length + '。',
      '【资源】技能 ' + (res.skills || []).length + ' · 知识 ' + (res.knowledge || []).length +
        ' · 工具 ' + (res.tools || []).length + ' · 模型 ' + (res.models || []).length +
        '；自动化任务 ' + (state.automations || []).length + ' 条；助理 ' + (state.assistants || []).length + ' 位。',
    ];
    if (page === 'assistants' && state.activeAssistant) {
      var active = (state.assistants || []).filter(function (a) { return a.id === state.activeAssistant; })[0];
      if (active) lines.push('【当前助理】' + active.id + ' · ' + active.name + '（' + active.status + '）');
    }
    return lines.join('\n');
  }

  function agentTurn(page, text) {
    if (AGENT.active) { toast('上一个 agent 回合还在执行，请稍候', 'warn'); return; }
    pushUser(page, text);
    refreshChat(page);
    var bubble = { role: 'ai', text: '', typing: true };
    state.chats[page].push(bubble);
    refreshChat(page);
    AGENT.active = { page: page, bubble: bubble, text: '' };
    var prompt = pageContext(page) + '\n【用户请求】' + text +
      '\n\n请优先调用 wb_* 工具真实执行这次请求；执行完用一两句话说明改了什么、在页面上哪里能看到。只解释不需要执行时直接回答。';
    post({ kind: 'prompt', page: page, assistantId: state.activeAssistant || '', text: prompt });
  }

  function finishTurn(error) {
    if (!AGENT.active) return;
    var active = AGENT.active;
    AGENT.active = null;
    active.bubble.typing = false;
    if (error) {
      active.bubble.text = '⚠️ agent 执行失败：' + error + '\n（可再次发送重试）';
    } else if (!active.bubble.text) {
      active.bubble.text = '（agent 本轮没有返回文本，请到对应页面核对数据是否已更新）';
    }
    refreshChat(active.page);
  }

  function onMessage(event) {
    var data = event.data;
    if (!data || typeof data !== 'object' || data.__dshwb === 1) return;
    if (data.kind === 'hello-ack') {
      if (data.e2e) { AGENT.e2e = true; return; }
      AGENT.ready = !!data.ok;
      if (AGENT.ready) {
        toast('8 个 AI 助手已接入 DSH agent（真实执行模式）', 'ok');
        pullDomain();
      }
      return;
    }
    if (data.kind === 'http') {
      var waiter = AGENT.waiters[data.id];
      if (waiter) { delete AGENT.waiters[data.id]; waiter.resolve({ status: data.status, json: data.json }); }
      return;
    }
    if (data.kind === 'agent-delta') {
      if (!AGENT.active) return;
      AGENT.active.bubble.typing = false;
      AGENT.active.text = data.text || AGENT.active.text;
      AGENT.active.bubble.text = data.text || AGENT.active.bubble.text;
      refreshChat(AGENT.active.page);
      if (data.done) finishTurn(data.error || null);
      return;
    }
    if (data.kind === 'probe-result') {
      var pr = AGENT.probeResolver;
      AGENT.probeResolver = null;
      if (pr) pr.resolve(data.out);
      return;
    }
    if (data.kind === 'state') {
      if (data.rev && data.rev !== AGENT.rev) {
        AGENT.rev = data.rev;
        AGENT.lastPushed = '';
        pullDomain();
      }
      return;
    }
    if (data.kind === 'ui') {
      var action = data.action || {};
      if (action.route && PAGE_TITLE[action.route]) {
        state.route = action.route;
        render();
        toast('已定位到「' + PAGE_TITLE[action.route] + '」', 'ok');
      }
    }
  }

  AGENT.probeResolver = null;
  AGENT.probe = function (preset) {
    return new Promise(function (resolve) {
      AGENT.probeResolver = { resolve: resolve };
      post({ kind: 'probe', preset: preset || null });
      setTimeout(function () { if (AGENT.probeResolver) { AGENT.probeResolver = null; resolve({ error: 'probe timeout' }); } }, 180000);
    });
  };

  window.addEventListener('message', onMessage);
  post({ kind: 'hello' });

  setTimeout(function () { if (!AGENT.ready && !AGENT.e2e) { try { toast('独立预览模式：AI 对话为内置演示脚本', 'warn'); } catch (error) { /* booting */ } } }, 1600);

  AGENT.timer = setInterval(function () { try { pushDomain(); } catch (error) { /* booting */ } }, 1200);

  function intercept(name, page) {
    var original = window[name];
    if (typeof original !== 'function') return;
    window[name] = function (arg) {
      if (!AGENT.ready) return original.apply(this, arguments);
      agentTurn(page, typeof arg === 'string' ? arg : String(arg == null ? '' : arg));
      return undefined;
    };
  }
  intercept('sendWorkbench', 'workbench');
  intercept('sendTaskAi', 'tasks');
  intercept('sendAutoAi', 'automations');
  intercept('sendAsAi', 'assistants');

  var originalResource = window.sendResource;
  if (typeof originalResource === 'function') {
    window.sendResource = function (lib, text) {
      if (!AGENT.ready) return originalResource.apply(this, arguments);
      agentTurn(lib, text);
      return undefined;
    };
  }
})();
