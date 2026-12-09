'use strict';

/**
 * 自动化任务引擎（统一视图）。
 *
 * 把两类「自动化任务」聚到一个列表里：
 *
 *   host   宿主 DSH 的定时任务（`ctx.remote.schedule`），存在 Host 侧，
 *          有真正的定时器、投递记录与执行历史；本插件只读 + 可发起一次立即运行。
 *   local  本插件工作台发布的自动化任务（localStorage），是「编排成品」：
 *          节点 × 资源 × 助理 的绑定快照 + 体检结果，可导出契约。
 *
 * 两者语义不同，所以本模块只做**归一化与并列展示**，不做数据搬运：
 *   - host 任务不可被本插件删除或改期（那属于宿主的编辑页），但可以「立即运行」；
 *   - local 任务可删除、可导出契约，但它没有定时器，不参与投递。
 *
 * 归一化后的条目统一形状：
 *   {
 *     id, source: 'host' | 'local',
 *     title, status: 'active' | 'paused' | 'ended' | 'published',
 *     rule, scheduleText, targetText,
 *     nextText, lastText,
 *     detail: {...}   // source 特有的原始字段
 *   }
 */

/* --------------------------------------------------------------- 归一化 --- */

const HOST_STATUS_TONE = { active: 'success', paused: 'warn', ended: 'neutral' };
const LOCAL_STATUS_TONE = { published: 'info' };

/** 宿主 schedule 任务的 recurrence 规则 → 中文一句话。 */
function hostRuleText(task) {
  if (!task || !task.kind) return '—';
  switch (task.kind) {
    case 'after':
      return `延时一次 · ${task.afterSeconds} 秒后`;
    case 'at':
      return `定时一次 · ${task.scheduledAt ? new Date(task.scheduledAt).toLocaleString('zh-CN') : '—'}`;
    case 'every':
      return `每 ${Math.round((task.everySeconds || 0) / 60)} 分钟`;
    case 'daily':
      return `每天 ${task.time || '00:00:00'}（${task.timeZone || '本地'}）`;
    case 'weekly': {
      const names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];
      const days = (task.weekdays || []).map((d) => names[Math.min(7, Math.max(1, d)) - 1]).join('、');
      return `每周${days || '周一'} ${task.time || '00:00:00'}（${task.timeZone || '本地'}）`;
    }
    case 'cron':
      return `cron ${task.expression || ''}（${task.timeZone || '本地'}）`;
    case 'rrule':
      return `rrule ${String(task.rrule || '').split('\n').pop() || ''}`;
    default:
      return task.kind;
  }
}

/** 宿主任务的投递目标 → 中文。 */
function hostTargetText(task) {
  const target = task && task.target;
  if (!target) return '—';
  if (target.kind === 'session') return '投递到当前会话';
  if (target.kind === 'new_once') return '首次投递新建会话后复用';
  if (target.kind === 'new') return '每次投递新建会话';
  return target.kind;
}

/** 宿主任务的下次触发时间 → 中文。 */
function hostNextText(task) {
  if (!task) return '—';
  if (task.status !== 'active') return task.status === 'paused' ? '已暂停' : '已结束';
  if (!task.scheduledAt) return '—';
  try {
    return new Date(task.scheduledAt).toLocaleString('zh-CN');
  } catch {
    return String(task.scheduledAt);
  }
}

/** 宿主任务最近一次投递 → 中文。 */
function hostLastText(task) {
  const last = task && task.lastDelivery;
  if (!last) return '尚无投递记录';
  try {
    return new Date(last.deliveredAt).toLocaleString('zh-CN');
  } catch {
    return '已投递';
  }
}

/**
 * 把宿主 schedule catalog 的原始条目归一化成本模块的统一形状。
 * hostTasks: 宿主 `schedule/catalog` 返回的数组（可能为空 / 不可用）。
 */
function fromHost(hostTasks) {
  if (!Array.isArray(hostTasks)) return [];
  return hostTasks.map((task) => ({
    id: task.id,
    source: 'host',
    title: task.title || '(未命名)',
    status: task.status || 'active',
    statusTone: HOST_STATUS_TONE[task.status] || 'neutral',
    rule: hostRuleText(task),
    target: hostTargetText(task),
    next: hostNextText(task),
    last: hostLastText(task),
    executing: Boolean(task.executionActive),
    prompt: task.prompt || '',
    detail: task,
  }));
}

/**
 * 把工作台已发布的自动化任务归一化成本模块的统一形状。
 * localTasks: workbench.listPublished() 的结果。
 */
function fromLocal(localTasks) {
  if (!Array.isArray(localTasks)) return [];
  return localTasks.map((task) => ({
    id: task.id,
    source: 'local',
    title: task.name || '(未命名)',
    status: 'published',
    statusTone: LOCAL_STATUS_TONE.published,
    rule: `编排成品 · ${(task.nodes || []).length} 个节点`,
    target: task.flowTitle || task.flowId || '—',
    next: '按需触发（无定时器）',
    last: task.publishedAt ? new Date(task.publishedAt).toLocaleString('zh-CN') : '—',
    executing: false,
    prompt: (task.nodes || []).join(' → '),
    detail: task,
  }));
}

/**
 * 合并两个来源并排序。
 * 排序规则：先按来源（host 在前），再按状态（active 在前），再按标题。
 */
function merge(hostTasks, localTasks) {
  const all = fromHost(hostTasks).concat(fromLocal(localTasks));
  const statusRank = { active: 0, published: 1, paused: 2, ended: 3 };
  return all.sort((a, b) => {
    if (a.source !== b.source) return a.source === 'host' ? -1 : 1;
    const ra = statusRank[a.status] === undefined ? 9 : statusRank[a.status];
    const rb = statusRank[b.status] === undefined ? 9 : statusRank[b.status];
    if (ra !== rb) return ra - rb;
    return String(a.title).localeCompare(String(b.title), 'zh-CN');
  });
}

/** 按来源与关键词过滤。 */
function filter(items, { source = 'all', query = '' } = {}) {
  const q = query.trim().toLowerCase();
  return items.filter((item) => {
    if (source !== 'all' && item.source !== source) return false;
    if (!q) return true;
    return `${item.title} ${item.rule} ${item.target} ${item.prompt}`.toLowerCase().includes(q);
  });
}

/** 统计：总数与分来源计数。 */
function stats(items) {
  const out = { total: items.length, host: 0, local: 0, active: 0, paused: 0, ended: 0, published: 0 };
  for (const item of items) {
    if (item.source === 'host') out.host += 1;
    else out.local += 1;
    if (out[item.status] !== undefined) out[item.status] += 1;
  }
  return out;
}

/**
 * 把本插件发布的自动化任务转成宿主 schedule 的创建请求（一次性立即运行的形态不可用，
 * 因此这里只提供「按需运行」的提示转换 —— 真正的定时创建留给宿主的编辑页）。
 *
 * 返回 { ok, request } 或 { ok:false, error }：request 可直接喂给 schedule/create。
 */
function toScheduleRequest(localTask, { timing, prompt } = {}) {
  if (!localTask) return { ok: false, error: '自动化任务不存在' };
  const text = String(prompt || localTask.prompt || '').trim();
  if (!text) return { ok: false, error: '提示词不能为空' };
  if (!timing || !timing.kind) return { ok: false, error: '缺少触发时机' };
  return {
    ok: true,
    request: {
      title: String(localTask.title || '自动化任务').slice(0, 120),
      prompt: text,
      timing,
    },
  };
}

module.exports = {
  HOST_STATUS_TONE,
  LOCAL_STATUS_TONE,
  hostRuleText,
  hostTargetText,
  hostNextText,
  hostLastText,
  fromHost,
  fromLocal,
  merge,
  filter,
  stats,
  toScheduleRequest,
};
