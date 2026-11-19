// build_l3l5.mjs v2 — 三层下钻总装（单进程嵌套式，bpmn-js 原生 drilldown）
// 结构: Pool_L3(域泳道×5) ⊃ 29×subProcess(L4, 内嵌流程元素+laneSet) ⊃ 115×subProcess(L5, 步骤链) + G2s/G6s附页
// 用法: node build_l3l5.mjs <L4bpmn目录> <l5_map.json> <附图目录> <输出.bpmn> [仅此码]
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { createRequire } from 'node:module';
const _req = createRequire('/workspace/.claude/skills/bpmn/scripts/bpmn-tool.mjs');
const BpmnModdle = _req('bpmn-moddle');

const [srcDir, l5Path, annexDir, outFile, only] = process.argv.slice(2);
const l5map = JSON.parse(readFileSync(l5Path, 'utf-8'));
const moddle = new BpmnModdle();
const shortType = (el) => el.$type.split(':').pop();
const DOMAIN = { P: '数据基础工程', G: '数据治理工程', D: '数据仓库工程', S: '数据服务工程', X: '知识支撑' };
const PREFIX = { P: '基础', G: '治理', D: '仓库', S: '服务', X: '知识' };
const ANNEX = { G2: { file: 'G2s.bpmn', name: 'G2s 指标状态机（附图）' }, G6: { file: 'G6s.bpmn', name: 'G6s 物理表五态状态机（附图）' } };

const defs = moddle.create('bpmn:Definitions', { id: 'Defs_l3l5', targetNamespace: 'http://bpmn.io/schema/bpmn' });
const collab = moddle.create('bpmn:Collaboration', { id: 'Collab_l3', participants: [] });
defs.set('rootElements', [collab]);
const proc = moddle.create('bpmn:Process', { id: 'Proc_L3', isExecutable: false, name: '百丽数据中台流程全景' });
collab.get('participants').push(moddle.create('bpmn:Participant', { id: 'Pool_L3', name: '百丽数据中台 · L3 流程全景（四域依赖链：基础→治理→仓库→服务）', processRef: proc }));
defs.get('rootElements').push(proc);
const laneSet = moddle.create('bpmn:LaneSet', { id: 'LS_L3' });
proc.set('laneSets', [laneSet]);
const laneOf = new Map();
for (const k of Object.keys(DOMAIN)) {
  const lane = moddle.create('bpmn:Lane', { id: `Lane_${PREFIX[k]}`, name: DOMAIN[k], flowNodeRef: [] });
  laneSet.get('lanes').push(lane);
  laneOf.set(k, lane);
}

const walk = (el, fn) => {
  if (!el || typeof el !== 'object') return;
  if (Array.isArray(el)) { el.forEach((x) => walk(x, fn)); return; }
  if (el.$type) fn(el);
  for (const k of Object.keys(el)) { if (!['$type', '$parent'].includes(k)) walk(el[k], fn); }
};

let nL4 = 0, nL5 = 0, nAnnex = 0;
for (const f of readdirSync(srcDir).filter((x) => x.endsWith('.bpmn')).sort()) {
  const code = f.replace(/\.bpmn$/, '').split('_')[0];
  if (only && code !== only) continue;
  if (!/^[DGPSX]\d+$/.test(code)) continue;
  const { rootElement: src } = await moddle.fromXML(readFileSync(join(srcDir, f), 'utf8'));
  const srcProc = (src.rootElements || []).find((r) => shortType(r) === 'Process');
  if (!srcProc) continue;
  src.diagrams = [];
  srcProc.artifacts = (srcProc.artifacts || []).filter((a) => !/(__Phase|Phase_G)/.test(a.id || ''));
  walk(srcProc, (el) => { if (typeof el.id === 'string' && el.id) el.id = `${code}__${el.id}`; });

  // L4 容器 subProcess（内嵌原流程元素+泳道）
  const sub = moddle.create('bpmn:SubProcess', { id: `SUB_${code}`, name: `${code} ${srcProc.name || ''}` });
  sub.set('flowElements', srcProc.get('flowElements'));
  if (srcProc.get('laneSets')?.length) sub.set('laneSets', srcProc.get('laneSets'));
  if (srcProc.get('artifacts')?.length) sub.set('artifacts', srcProc.get('artifacts'));
  laneOf.get(code[0]).get('flowNodeRef').push(sub);

  // L5 升级
  const l5 = l5map[code] || {};
  const els = sub.get('flowElements');
  for (let i = 0; i < els.length; i++) {
    const a = els[i];
    const bare = a.id.replace(`${code}__`, '');
    if (!l5[bare] || !['Task', 'ServiceTask', 'UserTask', 'ManualTask', 'ScriptTask'].includes(shortType(a))) continue;
    const info = l5[bare];
    const sub2 = moddle.create('bpmn:SubProcess', { id: a.id, name: a.name, incoming: a.get('incoming') || [], outgoing: a.get('outgoing') || [] });
    const kids = [];
    const st = moddle.create('bpmn:StartEvent', { id: `${a.id}_s`, name: '开始' });
    kids.push(st);
    let prev = st;
    info.steps.forEach((txt, j) => {
      const t = moddle.create('bpmn:Task', { id: `${a.id}_t${j + 1}`, name: txt.slice(0, 40) });
      kids.push(t, moddle.create('bpmn:SequenceFlow', { id: `${a.id}_f${j}`, sourceRef: prev, targetRef: t }));
      prev = t;
    });
    const en = moddle.create('bpmn:EndEvent', { id: `${a.id}_e`, name: '完成' });
    kids.push(en, moddle.create('bpmn:SequenceFlow', { id: `${a.id}_fe`, sourceRef: prev, targetRef: en }));
    sub2.set('flowElements', kids);
    sub2.set('lanes', a.get('lanes'));
    els[i] = sub2;
    for (const fl of els) {
      if (shortType(fl) !== 'SequenceFlow') continue;
      if (fl.sourceRef === a) fl.sourceRef = sub2;
      if (fl.targetRef === a) fl.targetRef = sub2;
    }
    nL5++;
  }

  // 附页
  if (ANNEX[code] && annexDir) {
    const { rootElement: a0 } = await moddle.fromXML(readFileSync(join(annexDir, ANNEX[code].file), 'utf8'));
    const p0 = (a0.rootElements || []).find((r) => shortType(r) === 'Process');
    if (p0) {
      a0.diagrams = [];
      p0.artifacts = (p0.artifacts || []).filter((x) => !/(__Phase|Phase_G)/.test(x.id || ''));
      walk(p0, (el) => { if (typeof el.id === 'string' && el.id) el.id = `${code}s__${el.id}`; });
      const asub = moddle.create('bpmn:SubProcess', { id: `SUB_${code}s`, name: ANNEX[code].name });
      asub.set('flowElements', p0.get('flowElements'));
      if (p0.get('laneSets')?.length) asub.set('laneSets', p0.get('laneSets'));
      sub.get('flowElements').push(asub);
      nAnnex++;
    }
  }

  proc.get('flowElements').push(sub);
  nL4++;
}

const { xml } = await moddle.toXML(defs, { format: true });
writeFileSync(outFile, xml, 'utf-8');
console.log(`✅ L3(1池${laneSet.get('lanes').length}域泳道) + L4×${nL4} + L5×${nL5} + 附页×${nAnnex} → ${outFile}（${Math.round(xml.length / 1024)}KB）`);
