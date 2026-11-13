// test_v230.mjs — v2.4 eval 用例：转译/校验/疫苗/YAML往返/发布状态机/沿袭
// 运行：node --experimental-strip-types scripts/test_v230.mjs
import assert from 'node:assert/strict';
import { emitDsl, parseDsl, buildSnapshot } from '../src/libs/dsl.ts';
import { newState, validate, simulate, publish, importFromDsl, inheritLedger, stationBind, wfInfo, scenarioMap, buildManifest } from '../src/libs/engine.ts';
import { ruleTranslate, parseValidate, applySteps, vaccines, buildHostPrompt, parseHostJson } from '../src/libs/copilot.ts';
import { reg, mutateReg, restorePack, exportPack, importPack } from '../src/libs/registry.ts';
import { nlToCmds, parseCmdLine, parseHostDrawJson, parseGenDiagram, layoutComplete } from '../src/libs/drawcmd.ts';

let pass = 0, fail = 0;
const t = (name, fn) => { try { fn(); pass++; console.log('✅', name); } catch (e) { fail++; console.log('❌', name, '—', e.message); } };
const ctx = (st, mode = 'build', ws = 'test') => ({ st, ws, mode, selSid: null });
const greenState = () => {
  const st = newState();
  st.task = '第9批'; st.stations = [...scenarioMap()['挂载批']];
  for (const s of st.stations) st.bind[s] = stationBind(s);
  st.params.tables = 300; st.params.shards = 3; st.params.domain = '跨域';
  for (let i = 1; i <= 5; i++) st.redlines[String(i)] = true;
  return st;
};

// ---- A. RuleBrain 转译 ----
t('A1 建任务+参数提取', () => {
  const r = ruleTranslate('建任务 第9批 300表 域 跨域', ctx(newState()));
  assert.equal(r.steps[0].kind, 'setTask');
  assert.equal(r.steps[0].task, '第9批');
  assert.equal(r.steps[0].tables, 300);
  assert.equal(r.steps[0].domain, '跨域');
  assert.equal(r.mode, 'build');
});
t('A2 规划语气→mode=plan（只出计划不出图）', () => {
  const r = ruleTranslate('规划 场景 挂载批', ctx(newState(), 'build'));
  assert.equal(r.steps[0].kind, 'applyScenario');
  assert.equal(r.mode, 'plan');
});
t('A3 加工序 S3 S4', () => {
  const r = ruleTranslate('加工序 S3 S4', ctx(newState()));
  assert.deepEqual(r.steps[0].ids, ['S3', 'S4']);
});
t('A4 加工序 全部', () => {
  const r = ruleTranslate('加工序 全部', ctx(newState()));
  assert.equal(r.steps[0].ids.length, 13);
});
t('A5 名称模糊匹配→唯一命中', () => {
  const r = ruleTranslate('加工序 质检', ctx(newState()));
  assert.deepEqual(r.steps[0].ids, ['S9']);
  assert.equal(r.confidence, 0.75);
});
t('A6 名称多义→降级 ask 决策卡', () => {
  const r = ruleTranslate('加工序 复检', ctx(newState()));
  assert.equal(r.steps[0].kind, 'ask');
  assert.ok(r.steps[0].card.schema.kind === 'choice' && r.steps[0].card.schema.options.length >= 2);
  assert.equal(r.confidence, 0.5);
});
t('A7 给S6绑技能 实体合并', () => {
  const r = ruleTranslate('给S6绑技能 实体合并', ctx(greenState()));
  assert.deepEqual(r.steps[0], { kind: 'bind', sid: 'S6', slot: 'skill', assetId: 'l4-merge' });
});
t('A8 把表画像绑到S2（语序B）', () => {
  const r = ruleTranslate('把 表画像 绑到 S2', ctx(greenState()));
  assert.deepEqual(r.steps[0], { kind: 'bind', sid: 'S2', slot: 'skill', assetId: 'table-profile' });
});
t('A9 给S6换重档', () => {
  const r = ruleTranslate('给S6换重档', ctx(greenState()));
  assert.deepEqual(r.steps[0], { kind: 'setTier', sid: 'S6', tier: '重' });
});
t('A10 沙盘/发布', () => {
  assert.equal(ruleTranslate('跑沙盘', ctx(greenState())).steps[0].kind, 'simulate');
  assert.equal(ruleTranslate('发布', ctx(greenState())).steps[0].kind, 'publish');
});
t('A11 低置信输入→ask', () => {
  const r = ruleTranslate('帮我把事情搞好一点', ctx(newState()));
  assert.equal(r.steps[0].kind, 'ask');
});

// ---- B. parse-validate ----
t('B1 bind 目标站不在画布', () => {
  const errs = parseValidate([{ kind: 'bind', sid: 'S3', slot: 'skill', assetId: 'l4-merge' }], ctx(newState()));
  assert.ok(errs.some(e => e.includes('不在画布')));
});
t('B2 资源不在册', () => {
  const errs = parseValidate([{ kind: 'bind', sid: 'S6', slot: 'skill', assetId: 'no-such' }], ctx(greenState()));
  assert.ok(errs.some(e => e.includes('不在册')));
});
t('B3 addStation 先行则 bind 合法', () => {
  const errs = parseValidate([
    { kind: 'addStation', ids: ['S6'] },
    { kind: 'bind', sid: 'S6', slot: 'skill', assetId: 'l4-merge' },
  ], ctx(newState()));
  assert.equal(errs.length, 0);
});

// ---- C. 平台错误疫苗 ----
t('C1 工具超限疫苗', () => {
  const st = greenState();
  st.bind.S1.tools = ['T01', 'T02', 'T03'];
  const w = vaccines(st, [{ kind: 'bind', sid: 'S1', slot: 'tool', assetId: 'T04' }]);
  assert.ok(w.some(x => x.includes('工具疫苗')));
});
t('C2 双签站省档疫苗 + >200表缺S9疫苗', () => {
  const st = greenState();
  st.params.tables = 300;
  st.stations = ['S1', 'S8']; st.bind = { S1: stationBind('S1'), S8: stationBind('S8') };
  const w = vaccines(st, [{ kind: 'setTier', sid: 'S6', tier: '省' }]);
  assert.ok(w.some(x => x.includes('档位疫苗')));
  assert.ok(w.some(x => x.includes('质检疫苗')));
});

// ---- D. YAML DSL 往返 ----
t('D1 emit→parse→deepEqual（含四件套manifest）', () => {
  const st = greenState();
  const snap = buildSnapshot(st, { version: 1, at: '2026-11-13T00:00:00.000Z', status: 'published' }, { percent: 100, passed: 8 });
  snap.meta.md5 = 'abc123def456';
  const back = parseDsl(emitDsl(snap));
  assert.deepEqual(back, snap);
  assert.ok(back.manifest.seats.length > 0 && back.manifest.models.length > 0 && back.manifest.knowledge.length > 0);
});
t('D2 非法文本→行级报错', () => {
  assert.throws(() => parseDsl('foo: "bar"'), /DSL版本/);
});
t('D3 受限子集外的标量→拒绝', () => {
  assert.throws(() => parseDsl('dsl: "dgp-workflow/1"\nparams:\n  tables: 裸串'), /不支持的标量/);
});

// ---- E. 发布状态机 ----
t('E1 空画布→拒绝发布', () => {
  const r = publish(newState());
  assert.equal(r.ok, false);
  assert.match(r.reason, /无工序/);
});
t('E2 八门未全绿→拦截并给原因', () => {
  const st = greenState(); delete st.redlines['1'];
  const r = publish(st);
  assert.equal(r.ok, false);
  assert.match(r.reason, /八门未全绿/);
});
t('E3 全绿→发布成功且快照不被后续编辑污染', () => {
  const st = greenState();
  const r = publish(st);
  assert.equal(r.ok, true); assert.equal(r.version, 1);
  assert.ok(r.dsl && r.dsl.includes('dgp-workflow/1') && r.dsl.includes('manifest:'));
  assert.ok(st.pub);
  const dslLen = st.pub.dsl.length;
  st.stations.pop(); st.task = '改了草稿'; // 继续编辑只动草稿
  assert.equal(st.pub.dsl.length, dslLen);
  assert.equal(st.pub.version, 1);
});
t('E4 再发布→版本递增', () => {
  const st = greenState();
  publish(st); const r2 = publish(st);
  assert.equal(r2.version, 2);
});

// ---- F. 导入/沿袭 ----
t('F1 发布DSL→导入为新草稿', () => {
  const st = greenState(); publish(st);
  assert.ok(st.pub);
  const target = newState();
  const r = importFromDsl(target, st.pub.dsl);
  assert.equal(r.ok, true);
  assert.deepEqual(target.stations, st.stations);
  assert.equal(target.status, 'draft');
});
t('F2 导入坏DSL→报错不落地', () => {
  const target = newState();
  const r = importFromDsl(target, '垃圾内容');
  assert.equal(r.ok, false); assert.ok(r.error);
  assert.equal(target.stations.length, 0);
});
t('F3 沿袭台账→复刻终态', () => {
  const st = greenState();
  const mf = buildManifest(st);
  const rec = { ts: '2026-11-13', task: st.task, manifestMd5: mf.md5, manifest: mf.json };
  const target = newState();
  inheritLedger(target, rec);
  assert.deepEqual(target.stations, st.stations);
  assert.match(target.task, /沿袭/);
});

// ---- G. applySteps ----
t('G1 批量应用：建站保持插入序+绑定生效（v2.5行为变更：不再按注册表强排序）', () => {
  const st = newState();
  const r = applySteps(st, [
    { kind: 'addStation', ids: ['S3', 'S1'] },
    { kind: 'bind', sid: 'S3', slot: 'seat', assetId: 'qc-auditor' },
  ], 'test');
  assert.deepEqual(st.stations, ['S3', 'S1']); // 插入顺序=流程顺序
  assert.ok(st.bind.S3.seats.includes('qc-auditor'));
  assert.equal(r.applied.length, 2);
});
t('G2 publish 永远 deferred（needsApproval）', () => {
  const st = greenState();
  const r = applySteps(st, [{ kind: 'publish' }], 'test');
  assert.equal(r.deferred[0].reason, 'needsApproval');
  assert.equal(st.status !== 'published', true);
});

// ---- H. v2.5 流程编排模块：自建节点/元数据覆盖/DSL随包 ----
t('H1 自建工序空五件套起步', () => {
  assert.deepEqual(stationBind('CX-9'), { seats: [], skills: [], knowledge: [], rules: [], tools: [], tier: '中' });
});
t('H2 自建节点+元数据覆盖全链不崩（validate/simulate/manifest）', () => {
  const st = greenState();
  st.custom = { 'CX-1': { id: 'CX-1', name: '人工复核', outputs: '复核单', duration_min: 30 } };
  st.meta = { S5: { name: '建模会审V2', outputs: '会审定稿V2' } };
  st.stations.push('CX-1');
  st.bind['CX-1'] = stationBind('CX-1');
  const v = validate(st);
  assert.ok(Array.isArray(v.gates) && v.gates.length === 8);
  const sim = simulate(st);
  assert.ok(sim.events.some(e => e.station === 'CX-1' && e.name === '人工复核'));
  assert.ok(buildManifest(st).md.includes('建模会审V2'));
  assert.equal(wfInfo(st, 'S5').name, '建模会审V2');
  assert.equal(wfInfo(st, 'CX-1').outputs, '复核单');
});
t('H3 DSL 往返含 custom+meta（发布包可复原自建节点与覆盖）', () => {
  const st = greenState();
  st.custom = { 'CX-1': { id: 'CX-1', name: '人工复核', outputs: '复核单', duration_min: 30 } };
  st.meta = { S5: { name: '建模会审V2', outputs: '会审定稿V2' } };
  st.stations.push('CX-1');
  st.bind['CX-1'] = { ...stationBind('CX-1'), seats: ['Mika'], tier: '重' };
  const snap = buildSnapshot(st, { version: 1, at: '2026-11-13T00:00:00.000Z', status: 'published' }, { percent: 100, passed: 8 });
  const back = parseDsl(emitDsl(snap));
  assert.deepEqual(back, snap);
  const target = newState();
  const r = importFromDsl(target, emitDsl(snap));
  assert.equal(r.ok, true);
  assert.equal(target.custom['CX-1'].name, '人工复核');
  assert.equal(wfInfo(target, 'CX-1').name, '人工复核');
  assert.equal(wfInfo(target, 'S5').name, '建模会审V2');
  assert.deepEqual(target.stations, st.stations);
});
t('H4 导入不含自建定义的CX节点→拒绝', () => {
  const bad = 'dsl: "dgp-workflow/1"\nmeta:\n  task: "x"\n  status: "draft"\n  version: 1\n  publishedAt: null\n  md5: null\nparams:\n  tables: 1\n  domain: null\n  shards: 1\n  deadline: null\n  dbs: 1\nredlines: {}\ncustom: []\nstations:\n  - id: "CX-7"\n    name: "野节点"\n    outputs: ""\nbind: {}\ngates:\n  percent: 0\n  passed: 0\nmanifest:\n  seats: []\n  skills: []\n  knowledge: []\n  rules: []\n  tools: []\n  models: []\n';
  const r = importFromDsl(newState(), bad);
  assert.equal(r.ok, false);
  assert.match(r.error, /不在自建工序表/);
});

// ---- I. v2.5.2 宿主AI代驾（外部对话大脑+本地执行API） ----
t('I1 回贴合法JSON→同一校验流水线出diff', () => {
  const r = parseHostJson('{"mode":"build","steps":[{"kind":"addStation","ids":["S3"]},{"kind":"bind","sid":"S3","slot":"seat","assetId":"qc-auditor"}],"summary":"加站并配席"}', ctx(newState()));
  assert.equal(r.brain, 'host');
  assert.equal(r.steps.length, 2);
  assert.equal(r.confidence, 0.85);
});
t('I2 回贴垃圾→报错不落地', () => {
  assert.throws(() => parseHostJson('宿主AI说：我搞不定', ctx(newState())), /不含JSON/);
  assert.throws(() => parseHostJson('{"steps":"no"}', ctx(newState())), /steps不是数组/);
  assert.throws(() => parseHostJson('{"steps":[{"kind":"bind","sid":"S9","slot":"skill","assetId":"nope"}]}', ctx(greenState())), /校验失败/);
});
t('I3 代驾提示词自带输出契约+用户原话', () => {
  const p = buildHostPrompt('来个财务批300表', ctx(newState()));
  assert.ok(p.includes('输出契约') && p.includes('PlanStep') && p.includes('来个财务批300表') && p.includes('S0'));
});


// ---- J. v3.0 注册表数据化（自定义资源包=平台不再限定S0-S12） ----
t('J1 自定义工序入册→AI共创按名命中', () => {
  mutateReg(d => { d.workflows.push({ id: 'S20', name: '法务合规审查', outputs: '合规意见', duration_min: 30, tier: '中', seats: [], skills: [], knowledge: [], rules: [], tools: [] }); });
  assert.ok(reg().wfMap['S20']);
  const r = ruleTranslate('加工序 法务合规审查', ctx(newState()));
  assert.deepEqual(r.steps[0].ids, ['S20']);
});
t('J2 dual标志泛化：自定义双签站触发V5', () => {
  mutateReg(d => { const w = d.workflows.find(x => x.id === 'S20'); if (w) w.dual = true; });
  const st = newState();
  st.stations = ['S20'];
  st.bind['S20'] = { ...stationBind('S20'), seats: ['Mika'] };
  const v = validate(st);
  assert.ok(String(v.gates.find(g => g.id === 'V5')?.detail).includes('S20'));
});
t('J3 qaGate泛化：自定义质检闸与生产席重叠拦截', () => {
  mutateReg(d => { d.workflows.push({ id: 'S21', name: '交叉质检', duration_min: 30, tier: '重', qaGate: true, phase: 'qa', seats: [], skills: [], knowledge: [], rules: [], tools: [] }); });
  const st = newState();
  st.stations = ['S1', 'S21'];
  st.bind['S1'] = stationBind('S1');
  st.bind['S21'] = { ...stationBind('S21'), seats: ['meta-completer'] };
  const v = validate(st);
  assert.ok(String(v.gates.find(g => g.id === 'V5')?.detail).includes('S21'));
});
t('J4 包导出导入往返恒等', () => {
  const json = exportPack();
  const before = JSON.parse(json);
  mutateReg(d => { d.packName = '临时改名'; });
  const r = importPack(json);
  assert.equal(r.ok, true);
  assert.equal(reg().packName, before.packName);
  assert.deepEqual(reg().workflows.map(w => w.id), before.workflows.map(w => w.id));
  assert.equal(importPack('{"workflows": 1}').ok, false);
});
t('J5 恢复默认包回归', () => {
  restorePack();
  assert.equal(reg().wfMap['S0'].name, '域级表剖析');
  assert.equal(reg().workflows.length, 13);
  assert.equal(reg().redlines.length, 5);
});
t('J6 空特征包不误报（摘除S9 qaGate后V5不误伤）', () => {
  mutateReg(d => { const s9 = d.workflows.find(w => w.id === 'S9'); if (s9) s9.qaGate = false; });
  const st = greenState();
  const v = validate(st);
  assert.equal(v.gates.find(g => g.id === 'V5')?.pass, true);
  restorePack();
});


// ---- L. v5.1 画布CLI（AI对话框执行层） ----
t('L1 CLI：加形状带坐标', () => {
  const c = parseCmdLine('加 菱形 审批通过? 在 500,200');
  assert.deepEqual(c, { op: 'add', shape: 'decision', text: '审批通过?', x: 500, y: 200 });
});
t('L2 CLI：连A到B带标签折线', () => {
  const c = parseCmdLine('连 开始 到 审批通过? 标签 提交 折线');
  assert.equal(c && c.op, 'connect');
  if (c && c.op === 'connect') { assert.equal(c.from, '开始'); assert.equal(c.to, '审批通过?'); assert.equal(c.label, '提交'); assert.equal(c.style, 'poly'); }
});
t('L3 NL：一句多段（加+连+改色+删）', () => {
  const r = nlToCmds('加一个菱形 审批 在 500,200；连 开始 到 审批；把方案设计染成红色；删掉 返工检修');
  assert.equal(r.cmds.length, 4);
  assert.deepEqual(r.cmds.map(c => c.op), ['add', 'connect', 'style', 'del']);
  const st = r.cmds[2];
  if (st.op === 'style') { assert.equal(st.id, '方案设计'); assert.equal(st.fill, '#fee2e2'); }
});
t('L4 NL：X变成形状 / 文字替换', () => {
  const r1 = nlToCmds('把审批变成流程框');
  const s1 = r1.cmds[0];
  if (s1.op === 'style') assert.equal(s1.shape, 'process');
  const r2 = nlToCmds('把审批的文字改成终审');
  const s2 = r2.cmds[0];
  if (s2.op === 'text') { assert.equal(s2.id, '审批'); assert.equal(s2.text, '终审'); }
});
t('L5 宿主AI回贴JSON→命令（含坏行忽略）', () => {
  const r = parseHostDrawJson('{"commands":["加 流程 复核","坏命令xxx"],"summary":"ok"}');
  assert.equal(r.cmds.length, 1);
  assert.match(r.summary, /忽略/);
});
t('L6 未识别走unknown不误伤', () => {
  const r = nlToCmds('今天天气不错');
  assert.equal(r.cmds.length, 0);
  assert.equal(r.unknown.length, 1);
});


// ---- M. v5.2 对话成图（完整图接收+自动布局） ----
t('M1 AI整图JSON：shape别称归一+坏边剔除+diagram包裹', () => {
  const g = parseGenDiagram(JSON.stringify({ diagram: { title: '采购审批', nodes: [{ shape: '开始', text: '提交' }, { shape: '菱形', text: '主管审批' }, { text: '归档' }], edges: [{ from: 'N1', to: 'N2', label: '提交' }, { from: 'N2', to: 'N9' }] } }));
  assert.equal(g.nodes[0].shape, 'terminator');
  assert.equal(g.nodes[1].shape, 'decision');
  assert.equal(g.edges.length, 1);
});
t('M2 自动布局：BFS分层主干纵排+并列横排', () => {
  const g = parseGenDiagram(JSON.stringify({ nodes: [{ id: 'A', text: 'a' }, { id: 'B', text: 'b' }, { id: 'C', text: 'c' }, { id: 'D', text: 'd' }], edges: [{ from: 'A', to: 'B' }, { from: 'A', to: 'C' }, { from: 'B', to: 'D' }] }));
  const pos = layoutComplete(g.nodes, g.edges);
  assert.equal(pos.A.y, pos.B.y - 116);          // A→B 下一层
  assert.equal(pos.B.y, pos.C.y);                // B/C 同层
  assert.notEqual(pos.B.x, pos.C.x);             // 同层横排错开
  assert.ok(pos.D.y > pos.B.y);                  // D 更深
});
t('M3 已带坐标保留、空nodes报错', () => {
  const g = parseGenDiagram('{"nodes":[{"id":"A","text":"a","x":10,"y":20}],"edges":[]}');
  const pos = layoutComplete(g.nodes, g.edges);
  assert.deepEqual(pos.A, { x: 10, y: 20 });
  assert.throws(() => parseGenDiagram('{"nodes":[],"edges":[]}'), /nodes为空/);
});

console.log(`\n${fail === 0 ? '🎉' : '⚠️'} ${pass} 通过 / ${fail} 失败`);
process.exit(fail === 0 ? 0 : 1);
