/**
 * Real work tools for the eight 数据工作台 assistants.
 *
 * Every preset row mounts this same package with `{ role: 'tools', assistant }`
 * inside its own agent scope, so each assistant gets exactly its own tool
 * instances over the one shared domain store (see host/store.js).
 */
import { getState, mutateDomain, emitUi, pushAudit } from './store.js';
import * as ops from './ops.js';

const TIMEOUT = 20000;

function textRender(value) {
  const summary = value && typeof value.summary === 'string' ? value.summary : '';
  const detail = value && typeof value.detail === 'string' ? value.detail : '';
  const body = [summary, detail].filter(Boolean).join('\n\n');
  return [{ type: 'text', text: body || JSON.stringify(value ?? {}, null, 2) }];
}

function define(name, description, parameters, run) {
  return {
    name,
    description,
    parameters,
    timeoutMs: TIMEOUT,
    output: {
      schema: { type: 'object', additionalProperties: true },
      render: (args, value) => textRender(value)
    },
    async execute(args, exec) {
      return run(args || {}, exec);
    }
  };
}

const P = (props, required = []) => ({
  type: 'object',
  properties: props,
  ...(required.length ? { required } : {}),
  additionalProperties: true
});

function detailRows(rows) {
  return rows.map((r) => '· ' + Object.entries(r).map(([k, v]) => `${k}=${Array.isArray(v) ? v.join('|') : v ?? ''}`).join(' ')).join('\n');
}

function withDomain(fn) {
  try {
    return mutateDomain('agent', fn);
  } catch (error) {
    return { ok: false, summary: error.message };
  }
}

function readDomain(fn) {
  const state = getState();
  if (!state.domain) return { ok: false, summary: '工作台数据尚未初始化：请先在侧边栏打开「数据工作台 V2.0」面板（打开一次即完成初始化）。' };
  return fn(state.domain);
}

export function registerWorkbenchTools(ctx, tools, assistantId) {
  const assistant = assistantId || 'workbench';
  const audit = (tool, args, result) => pushAudit({ assistant, tool, args, ok: !!(result && result.ok !== false), summary: result && result.summary });

  const defs = [
    define('wb_status',
      '读取数据工作台当前流程状态：任务名、L5 分组数、节点数、人工门数、资源匹配进度、自动化发布情况。回答任何流程问题前先调用它。',
      P({}),
      async () => {
        const out = readDomain((d) => ({ ok: true, ...ops.flowSummary(d), summary: ops.statusText(d) }));
        audit('wb_status', {}, out);
        return out;
      }),

    define('wb_list_nodes',
      '列出当前工作流的所有任务节点（节点 ID、名称、所属 L5、人工门类型、已挂资源、核心动作、交付物）。',
      P({}),
      async () => {
        const out = readDomain((d) => {
          const rows = ops.listNodes(d);
          return { ok: true, nodes: rows, total: rows.length, summary: `共 ${rows.length} 个节点。`, detail: detailRows(rows.map((r) => ({ id: r.id, name: r.name, group: r.group, gate: r.gate || '无', resources: r.resources }))) };
        });
        audit('wb_list_nodes', {}, out);
        return out;
      }),

    define('wb_get_node',
      '读取单个节点的完整定义（核心动作、交付物、人工门、绑定资源）。nodeId 可传节点 ID（如 S17）或名称关键词。',
      P({ nodeId: { type: 'string', description: '节点 ID 或名称关键词' } }, ['nodeId']),
      async (args) => {
        const out = readDomain((d) => ops.getNode(d, args.nodeId));
        audit('wb_get_node', args, out);
        return out;
      }),

    define('wb_update_node',
      '修改节点定义：名称、核心动作、交付物、人工门类型（single 单签 / dual 双签 / manual 人工执行 / none 去掉门）。只传需要改的字段。',
      P({
        nodeId: { type: 'string', description: '节点 ID 或名称关键词' },
        name: { type: 'string', description: '新名称（≤24 字）' },
        core: { type: 'string', description: '核心动作描述' },
        outputs: { type: 'string', description: '交付物' },
        gateType: { type: 'string', enum: ['single', 'dual', 'manual', 'none'], description: '人工门类型' }
      }, ['nodeId']),
      async (args) => {
        const out = withDomain((d) => ops.updateNode(d, args));
        audit('wb_update_node', args, out);
        return out;
      }),

    define('wb_add_node',
      '在工作流中新增任务节点。可指定插入位置（afterNodeId）、目标 L5（groupId 或 groupIndex）、人工门类型。',
      P({
        name: { type: 'string', description: '节点名称（≤24 字）' },
        core: { type: 'string', description: '核心动作' },
        outputs: { type: 'string', description: '交付物' },
        afterNodeId: { type: 'string', description: '插到该节点之后；省略则追加到 L5 末尾' },
        groupId: { type: 'string', description: '目标 L5 ID' },
        groupIndex: { type: 'number', description: '目标 L5 序号（从 0 开始）' },
        gateType: { type: 'string', enum: ['single', 'dual', 'manual'], description: '人工门类型，省略则无门' }
      }, ['name']),
      async (args) => {
        const out = withDomain((d) => ops.addNode(d, args));
        audit('wb_add_node', args, out);
        return out;
      }),

    define('wb_delete_node',
      '删除任务节点（仅当用户明确要求删除时使用；人工门节点删除前必须提醒用户）。',
      P({ nodeId: { type: 'string', description: '节点 ID 或名称关键词' } }, ['nodeId']),
      async (args) => {
        const out = withDomain((d) => ops.deleteNode(d, args));
        audit('wb_delete_node', args, out);
        return out;
      }),

    define('wb_attach_resources',
      '给节点挂载资源库条目。resources 为 [{kind,id}]，kind 取 skills / knowledge / tools / models，id 需真实存在于资源库（可先用 wb_list_resources 查）。',
      P({
        nodeId: { type: 'string', description: '节点 ID 或名称关键词' },
        resources: {
          type: 'array',
          description: '要挂载的资源列表',
          items: {
            type: 'object',
            properties: {
              kind: { type: 'string', enum: ['skills', 'knowledge', 'tools', 'models'] },
              id: { type: 'string' }
            },
            required: ['kind', 'id'],
            additionalProperties: true
          }
        }
      }, ['nodeId', 'resources']),
      async (args) => {
        const out = withDomain((d) => ops.attachResources(d, args));
        audit('wb_attach_resources', args, out);
        return out;
      }),

    define('wb_auto_match',
      '一键自动编排资源：按节点绑定的技能/知识/工具/模型补齐资源；没有绑定的节点按名称与描述做关键词匹配。用户说「匹配资源 / 自动编排」时调用。',
      P({ nodeId: { type: 'string', description: '只编排单个节点时传该节点；省略则全流程' } }),
      async (args) => {
        const out = withDomain((d) => ops.autoMatch(d, args));
        audit('wb_auto_match', args, out);
        return out;
      }),

    define('wb_publish_flow',
      '把当前流程发布为自动化任务实例（锁定节点与人工门，生成运行频率）。人工门不会被绕过。',
      P({
        name: { type: 'string', description: '自动化任务名称' },
        frequency: { type: 'string', enum: ['每周一', '每天', '每月1日', 'manual'], description: '触发频率' },
        time: { type: 'string', description: '执行时间 HH:MM，默认 09:00' },
        notify: { type: 'string', enum: ['飞书卡片', '钉钉卡片', '不通知'], description: '通知方式' }
      }),
      async (args) => {
        const out = withDomain((d) => ops.publishFlow(d, args));
        audit('wb_publish_flow', args, out);
        return out;
      }),

    define('wb_list_automations',
      '列出自动化任务实例（ID、名称、启停状态、频率、下次运行、上次结果）。',
      P({}),
      async () => {
        const out = readDomain((d) => {
          const rows = ops.listAutomations(d);
          return { ok: true, automations: rows, total: rows.length, summary: `共 ${rows.length} 个自动化实例。`, detail: detailRows(rows) };
        });
        audit('wb_list_automations', {}, out);
        return out;
      }),

    define('wb_automation_action',
      '启停或手动触发自动化任务：action 取 start / pause / run。',
      P({
        id: { type: 'string', description: '自动化任务 ID（如 A-002）或名称' },
        action: { type: 'string', enum: ['start', 'pause', 'run'] }
      }, ['id', 'action']),
      async (args) => {
        const out = withDomain((d) => ops.automationAction(d, args));
        audit('wb_automation_action', args, out);
        return out;
      }),

    define('wb_assistant_resources',
      '给助理库中的某位助理挂接或解除技能/知识（id 来自资源库）。',
      P({
        assistantId: { type: 'string', description: '助理 ID 或名称' },
        addSkills: { type: 'array', items: { type: 'string' } },
        addKnowledge: { type: 'array', items: { type: 'string' } },
        removeSkills: { type: 'array', items: { type: 'string' } },
        removeKnowledge: { type: 'array', items: { type: 'string' } }
      }, ['assistantId']),
      async (args) => {
        const out = withDomain((d) => ops.assistantResources(d, args));
        audit('wb_assistant_resources', args, out);
        return out;
      }),

    define('wb_list_resources',
      '查询技能库/知识库/工具库/模型库条目（可按关键词过滤）。lib 取 skills / knowledge / tools / models。',
      P({
        lib: { type: 'string', enum: ['skills', 'knowledge', 'tools', 'models'] },
        query: { type: 'string', description: '名称或描述关键词' }
      }, ['lib']),
      async (args) => {
        const out = readDomain((d) => {
          const result = ops.listResources(d, args);
          if (result.rows) result.detail = detailRows(result.rows);
          return result;
        });
        audit('wb_list_resources', args, out);
        return out;
      }),

    define('wb_resource_op',
      '增删改资源库条目。op 取 create / update / delete；lib 取 skills / knowledge / tools / models；fields 传 {name,type/category,desc,en,code}。',
      P({
        lib: { type: 'string', enum: ['skills', 'knowledge', 'tools', 'models'] },
        op: { type: 'string', enum: ['create', 'update', 'delete'] },
        id: { type: 'string', description: 'update/delete 时的资源 ID' },
        fields: { type: 'object', additionalProperties: true, description: '资源字段' }
      }, ['lib', 'op']),
      async (args) => {
        const out = withDomain((d) => ops.resourceOp(d, args));
        audit('wb_resource_op', args, out);
        return out;
      }),

    define('wb_create_ai_task',
      '在流程库「AI 任务库」生成一个可执行任务条目（从 L1–L5 匹配模板）。',
      P({ text: { type: 'string', description: '任务描述，如「Q1 销售域 128 张表挂载」' } }, ['text']),
      async (args) => {
        const out = withDomain((d) => ops.createAiTask(d, args));
        audit('wb_create_ai_task', args, out);
        return out;
      }),

    define('wb_open_ui',
      '把用户界面导航到指定页面并可选高亮节点/助理。route 取 workbench / automations / assistants / tasks / skills / knowledge / tools / models。',
      P({
        route: { type: 'string', enum: ['workbench', 'automations', 'assistants', 'tasks', 'skills', 'knowledge', 'tools', 'models'] },
        nodeId: { type: 'string', description: '可选：高亮的节点 ID' },
        assistantId: { type: 'string', description: '可选：选中的助理 ID' }
      }, ['route']),
      async (args) => {
        emitUi({ route: args.route, nodeId: args.nodeId || null, assistantId: args.assistantId || null });
        return { ok: true, summary: `已把界面切到「${args.route}」${args.nodeId ? `并高亮 ${args.nodeId}` : ''}。` };
      })
  ];

  for (const def of defs) tools.register(def);
  return defs.length;
}
