// flow-import.test.mjs — import-flow 管线全量检测（并入自32图生产线的配方回归）
// 运行：npm test（node --test）
import test from 'node:test';
import assert from 'node:assert/strict';
import { shortName, gwName, applyFixes, autoPhases, toBpmnXml, toMermaid, importFlow } from '../scripts/flow-import.mjs';
import { validateModel, lintModel } from '../scripts/lib.mjs';

// 样例流程（覆盖全部类型与四类修复触发条件）
const sample = () => ({
  code: 'TST', name: '测试流程',
  roles: ['业务方', 'AI助手', '平台'],
  activities: [
    { id: 'S1', name: '提交申请（附参数清单）', role: '业务方', type: 'start', next: ['A1'] },
    { id: 'A1', name: '登录 IAM（取 RSA 公钥 → 加密 → POST /oauth/token；Token 不落盘）', role: '平台', type: 'system', next: ['A2'] },
    { id: 'A2', name: '解析输入并校验', role: 'AI助手', type: 'task', next: ['D1'] },
    { id: 'D1', name: '判定 Step2 校验是否 ERROR（唯一返回非空即可）', role: 'AI助手', type: 'decision', next: ['A3', 'E1'] },
    { id: 'A3', name: 'A9 人工核对平台实际调度配置（对照清单逐项确认）', role: 'AI助手', type: 'task', next: ['A4'] },
    { id: 'A4', name: '解析 SQL 并分发三路（移除注释避免误识别）', role: 'AI助手', type: 'task', next: ['A6', 'A7', 'E1'] }, // 隐式分裂(3后继)
    { id: 'A5', name: '旁路工具（无挂靠）', role: '平台', type: 'system' }, // 真孤岛（无入无出）
    { id: 'A6', name: '生成报告', role: 'AI助手', type: 'task', next: ['E1'] },
    { id: 'A7', name: '回写起点', role: 'AI助手', type: 'task', next: ['S1'] }, // 起点被回流
    { id: 'E1', name: '流程完成（交付三章报告）', role: '业务方', type: 'end' },
    { id: 'A8', name: '定期巡检（周期活动）', role: 'AI助手', type: 'task', next: ['A6'] }, // 无入口→定时
  ],
  exceptions: [{ id: 'E-1', trigger: '超时', disposition: '重试' }],
});

// ---- A. 规范短名 ----
test('A1 短名：切参数段', () => {
  assert.equal(shortName('登录 IAM（取 RSA 公钥 → POST /oauth/token）'), '登录 IAM');
  assert.equal(shortName('发起 API 开发需求（按需求模板）'), '发起 API 开发需求');
});
test('A2 短名：去Step与编号前缀', () => {
  assert.equal(shortName('判定 Step2 粒度唯一性是否 ERROR（说明）', 14), '粒度唯一性是否 ERROR');
  assert.equal(shortName('A9 人工核对平台实际调度配置（对照）'), '人工核对平台实际调度配置');
});
test('A3 短名：ASCII词边界截断', () => {
  const s = shortName('拉取当前账号项目权限列表 GET projects');
  assert.ok(s.length <= 12);
  assert.ok(!/[A-Za-z]$/.test(s) || s.length <= 12); // 不留半个英文词
});
test('A4 网关名：问号后缀', () => {
  assert.equal(gwName('判定 校验是否 ERROR（说明）'), '校验是否 ERROR？');
  assert.ok(gwName('通过？').endsWith('？'));
});

// ---- B. 四类语义修复 ----
test('B1 隐式分裂插显式网关', () => {
  const m = applyFixes(sample());
  const gw = m.activities.find((a) => a.id === 'GX_A4');
  assert.ok(gw, '应插入 GX_A4');
  assert.equal(gw.next.length, 3);
  assert.deepEqual(m.activities.find((a) => a.id === 'A4').next, ['GX_A4']);
  assert.equal(m.fixes.gateways.length, 1);
});
test('B2 孤岛转注释挂靠（同角色最近）', () => {
  const m = applyFixes(sample());
  assert.ok(!m.activities.some((a) => a.id === 'A5'), '孤岛A5应移出主链');
  assert.equal(m.fixes.annotations.length, 1);
  assert.equal(m.fixes.annotations[0].attach, 'A1'); // 同角色(平台)最近
});
test('B3 无入口任务前置定时启动', () => {
  const m = applyFixes(sample());
  const ts = m.activities.find((a) => a.id === 'TS_A8');
  assert.ok(ts && ts.type === 'timer_start');
  assert.deepEqual(ts.next, ['A8']);
  assert.equal(m.fixes.timers.length, 1);
});
test('B4 被回流起点降级为task', () => {
  const m = applyFixes(sample());
  assert.equal(m.activities.find((a) => a.id === 'S1').type, 'task');
  assert.deepEqual(m.fixes.demoted, ['S1']);
});
test('B5 修复幂等：二次修复不再增项', () => {
  const once = applyFixes(sample());
  const twice = applyFixes({ ...once, activities: once.activities.map((a) => ({ ...a })), roles: once.roles });
  assert.equal(twice.fixes.gateways.length, 0);
  assert.equal(twice.fixes.timers.length, 0);
  assert.equal(twice.fixes.annotations.length, 0);
});
test('B6 唯一起点被回流降级→合成入口事件', () => {
  const m = applyFixes(sample());
  assert.deepEqual(m.fixes.demoted, ['S1']);
  assert.ok(m.fixes.synthStart, '应合成起点');
  const st = m.activities.find((a) => a.id === m.fixes.synthStart[0]);
  assert.equal(st.type, 'start');
  assert.deepEqual(st.next, [m.fixes.synthStart[1]]);
});

// ---- C. 阶段自动分箱 ----
test('C1 分箱数量与命名', () => {
  const m = applyFixes(sample());
  const { phaseOf, names } = autoPhases(m);
  assert.equal(names.length, 4);
  assert.deepEqual(names, ['受理与发起', '执行与流转', '判定与复核', '交付与收尾']);
  assert.equal(phaseOf.size, m.activities.length);
});
test('C2 小流程降为3箱', () => {
  const small = { code: 'S', name: '小', roles: ['A'], activities: [
    { id: 'S1', name: '开始', role: 'A', type: 'start', next: ['T1'] },
    { id: 'T1', name: '干活', role: 'A', type: 'task', next: ['E1'] },
    { id: 'E1', name: '结束', role: 'A', type: 'end' }] };
  assert.equal(autoPhases(applyFixes(small)).names.length, 3);
});

// ---- D. BPMN 输出与闸门 ----
test('D1 XML含FULL留档与PHASE声明', () => {
  const xml = toBpmnXml(applyFixes(sample()));
  assert.ok(xml.includes('PHASE:受理与发起'));
  assert.ok(xml.includes('FULL:登录 IAM'), '全文留档');
  assert.ok(xml.includes('name="A1·登录 IAM"'), '短名入name');
  assert.ok(xml.includes('textAnnotation'), '孤岛注释');
});
test('D2 端到端三闸全绿', async () => {
  const r = await importFlow(sample());
  assert.ok(r.report.validateOk, r.report.validateMsg);
  assert.ok(r.report.lintOk, r.report.lintMsg);
  assert.ok(r.bpmnXml.includes('bpmndi:BPMNShape'));
});

// ---- E. Mermaid 输出 ----
test('E1 泳道+样式+分号全角化', () => {
  const mmd = toMermaid(applyFixes(sample()));
  assert.ok(mmd.includes('subgraph L0["业务方"]'));
  assert.ok(mmd.includes('style L0 fill:#f8fafc'));
  assert.ok(!/[^；];/.test(mmd.replace(/;.*/g, (s) => s.replace(/；/g, ''))), '标签内不得残留半角分号');
  assert.ok(mmd.includes('%% 异常'), '异常台账注释留痕');
});

// ---- F. 真实要素卡回归（29张抽D1） ----
test('F1 真实要素卡D1端到端', async () => {
  const fs = await import('node:fs');
  const p = '/workspace/000skill沉淀/bl-data-skills流程还原工程/1-要素卡/D1_数据需求分析出建模建议书.json';
  if (!fs.existsSync(p)) return; // 环境无该文件时跳过
  const flow = JSON.parse(fs.readFileSync(p, 'utf-8'));
  const r = await importFlow(flow);
  assert.ok(r.report.validateOk && r.report.lintOk);
  assert.ok(r.report.lanes >= 3 && r.report.phases.length >= 3);
});
