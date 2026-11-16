// verify_import.mjs — 泳道图6afa9256 → 任务中心流程 DSL 导入验证
// 运行：node --experimental-strip-types verify_import.mjs
// 用工作台真实引擎验证：parseDsl → importFromDsl → validate(八门) → emitDsl 往返恒等
import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { parseDsl, emitDsl } from '../../apps/data-gov-platform/src/libs/dsl.ts';
import { newState, importFromDsl, validate, estimateWindow, buildManifest, progress } from '../../apps/data-gov-platform/src/libs/engine.ts';
import { initRegistry } from '../../apps/data-gov-platform/src/libs/registry.ts';

const YAML_PATH = new URL('./数据目录协作体系·批次挂载全流程（泳道图6afa9256）-v1-draft.dgp.yaml', import.meta.url);
const text = readFileSync(YAML_PATH, 'utf8');

// 1. 解析
const d = parseDsl(text);
console.log('✅ parseDsl OK —', d.stations.length, '站 |', d.custom.length, '自建 | task:', d.meta.task);

// 2. 导入到新状态（注册表无localStorage时回退百丽预装包）
initRegistry();
const st = newState();
const r = importFromDsl(st, text);
assert.equal(r.ok, true, 'importFromDsl 失败: ' + r.error);
console.log('✅ importFromDsl OK — 流程序列:');
st.stations.forEach((s, i) => console.log(`   ${String(i + 1).padStart(2, '0')}. ${s.padEnd(5)} ${st.meta[s]?.name || ''}`));

// 3. 八门验证
const v = validate(st);
console.log(`\n✅ validate: ${v.passed}/8门 ${v.percent}%`);
for (const g of v.gates) console.log(`   ${g.pass ? '🟢' : '🔴'} ${g.id} ${g.name} — ${g.detail}`);
assert.equal(v.percent, 100, '八门未达100%');

// 4. 估窗/进度/派发单
const est = estimateWindow(st);
const pr = progress(st);
console.log(`\n✅ K19估窗 ${est.total_h}h（轮次${est.rounds}/并行${est.parallel}席）| 资源完成度 ${pr.resource}% | 流程完成度 ${pr.flow}%`);

// 5. DSL 往返恒等（铁律）
const rt = parseDsl(emitDsl(d));
assert.deepEqual(rt, d, 'emit↔parse 往返不恒等');
console.log('\n✅ emit↔parse 往返恒等（DSL铁律）');

// 6. 产物：派发单md留档
const mf = buildManifest(st);
writeFileSync(new URL('./派发单_泳道图6afa9256流程.md', import.meta.url), mf.md, 'utf8');
console.log('✅ 派发单已生成: 派发单_泳道图6afa9256流程.md');

console.log('\n🎉 全部验证通过 — 可在任务中心 ⇧YAML 一键导入');
