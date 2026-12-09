'use strict';

/**
 * 自动化任务引擎单测：宿主条目归一化 / 本地成品归一化 / 合并排序 / 过滤统计 /
 * 调度请求转换。
 */
const test = require('node:test');
const assert = require('node:assert');
const auto = require('../src/engine/automations.cjs');

const HOST_TASK = {
  id: 'task-1',
  kind: 'daily',
  title: '每日晨报',
  prompt: '汇总昨日数据',
  time: '08:30:00.000',
  timeZone: 'Asia/Shanghai',
  scheduledAt: '2026-12-10T00:30:00.000Z',
  target: { kind: 'session', sessionId: 'sess-1' },
  involvedSessionIds: ['sess-1'],
  status: 'active',
  createdAt: '2026-12-09T00:00:00.000Z',
};

test('hostRuleText 覆盖全部 7 种规则', () => {
  assert.match(auto.hostRuleText({ kind: 'after', afterSeconds: 90 }), /延时一次/);
  assert.match(auto.hostRuleText({ kind: 'at', scheduledAt: '2026-12-10T00:00:00.000Z' }), /定时一次/);
  assert.match(auto.hostRuleText({ kind: 'every', everySeconds: 1800 }), /每 30 分钟/);
  assert.match(auto.hostRuleText({ kind: 'daily', time: '08:30:00.000', timeZone: 'Asia/Shanghai' }), /每天 08:30:00.000/);
  assert.match(auto.hostRuleText({ kind: 'weekly', time: '09:00:00.000', timeZone: 'UTC', weekdays: [1, 3] }), /周一、周三/);
  assert.match(auto.hostRuleText({ kind: 'cron', expression: '0 9 * * 1-5', timeZone: 'UTC' }), /cron 0 9 \* \* 1-5/);
  assert.match(auto.hostRuleText({ kind: 'rrule', rrule: 'DTSTART:20260101T000000Z\nRRULE:FREQ=DAILY' }), /rrule RRULE:FREQ=DAILY/);
  assert.equal(auto.hostRuleText(null), '—');
});

test('hostTargetText 覆盖三种投递目标', () => {
  assert.match(auto.hostTargetText({ target: { kind: 'session', sessionId: 's' } }), /当前会话/);
  assert.match(auto.hostTargetText({ target: { kind: 'new_once' } }), /新建会话后复用/);
  assert.match(auto.hostTargetText({ target: { kind: 'new' } }), /每次投递新建会话/);
  assert.equal(auto.hostTargetText({}), '—');
});

test('hostNextText 按状态给出不同文案', () => {
  assert.match(auto.hostNextText({ status: 'paused' }), /已暂停/);
  assert.match(auto.hostNextText({ status: 'ended' }), /已结束/);
  assert.match(auto.hostNextText({ status: 'active', scheduledAt: '2026-12-10T00:30:00.000Z' }), /2026/);
  assert.equal(auto.hostNextText({ status: 'active' }), '—');
});

test('fromHost 归一化出统一形状', () => {
  const [item] = auto.fromHost([HOST_TASK]);
  assert.equal(item.source, 'host');
  assert.equal(item.id, 'task-1');
  assert.equal(item.title, '每日晨报');
  assert.equal(item.status, 'active');
  assert.equal(item.statusTone, 'success');
  assert.equal(item.executing, false);
  assert.equal(item.detail, HOST_TASK);
});

test('fromHost 对非数组返回空', () => {
  assert.deepEqual(auto.fromHost(null), []);
  assert.deepEqual(auto.fromHost(undefined), []);
});

test('fromLocal 归一化工作台成品', () => {
  const [item] = auto.fromLocal([
    {
      id: 'auto-1',
      name: '挂载流程编排',
      flowTitle: '业务数据目录挂载',
      nodes: ['S1', 'S2', 'S3'],
      publishedAt: 1765000000000,
    },
  ]);
  assert.equal(item.source, 'local');
  assert.equal(item.status, 'published');
  assert.equal(item.statusTone, 'info');
  assert.match(item.rule, /3 个节点/);
  assert.match(item.next, /无定时器/);
});

test('merge 宿主在前、状态优先、标题次序', () => {
  const merged = auto.merge(
    [
      { id: 'b', kind: 'daily', title: '乙', status: 'paused', scheduledAt: '2026-12-10T00:00:00.000Z', target: { kind: 'session' } },
      { id: 'a', kind: 'daily', title: '甲', status: 'active', scheduledAt: '2026-12-10T00:00:00.000Z', target: { kind: 'session' } },
    ],
    [{ id: 'auto-1', name: '本地成品', nodes: ['S1'], publishedAt: 1 }],
  );
  assert.equal(merged.length, 3);
  assert.equal(merged[0].source, 'host');
  assert.equal(merged[0].title, '甲');
  assert.equal(merged[1].title, '乙');
  assert.equal(merged[2].source, 'local');
});

test('filter 按来源与关键词过滤', () => {
  const items = auto.merge([HOST_TASK], [{ id: 'auto-1', name: '本地成品', nodes: [], publishedAt: 1 }]);
  assert.equal(auto.filter(items, { source: 'host' }).length, 1);
  assert.equal(auto.filter(items, { source: 'local' }).length, 1);
  assert.equal(auto.filter(items, { query: '晨报' }).length, 1);
  assert.equal(auto.filter(items, { query: '本地' }).length, 1);
  assert.equal(auto.filter(items, { query: '不存在的词' }).length, 0);
  assert.equal(auto.filter(items, {}).length, 2);
});

test('stats 统计总数与分来源计数', () => {
  const items = auto.merge(
    [HOST_TASK, { id: 'x', kind: 'daily', title: '停用', status: 'paused', scheduledAt: '2026-12-10T00:00:00.000Z', target: { kind: 'session' } }],
    [{ id: 'auto-1', name: '本地成品', nodes: [], publishedAt: 1 }],
  );
  const s = auto.stats(items);
  assert.equal(s.total, 3);
  assert.equal(s.host, 2);
  assert.equal(s.local, 1);
  assert.equal(s.active, 1);
  assert.equal(s.paused, 1);
  assert.equal(s.published, 1);
});

test('toScheduleRequest 校验输入并产出请求', () => {
  const local = { id: 'auto-1', title: '晨报', prompt: '汇总' };
  const ok = auto.toScheduleRequest(local, { timing: { kind: 'daily' } });
  assert.equal(ok.ok, true);
  assert.equal(ok.request.title, '晨报');
  assert.equal(ok.request.prompt, '汇总');
  assert.deepEqual(ok.request.timing, { kind: 'daily' });

  assert.equal(auto.toScheduleRequest(null, {}).ok, false);
  assert.match(auto.toScheduleRequest(local, { timing: { kind: 'daily' }, prompt: '  ' }).error, /提示词/);
  assert.match(auto.toScheduleRequest(local, {}).error, /时机/);
});

test('toScheduleRequest 截断超长标题到 120 字符', () => {
  const long = 'x'.repeat(200);
  const result = auto.toScheduleRequest({ id: 'a', title: long, prompt: 'p' }, { timing: { kind: 'after' } });
  assert.equal(result.request.title.length, 120);
});
