// merge_all.mjs — 5-BPMN重构 的29张 bpmn 合并为一张多池协作图（对象级id前缀重映射，DI丢弃交布局引擎重排）
// 用法: node merge_all.mjs <bpmn目录> <输出.bpmn>
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { BpmnModdle } from 'bpmn-moddle';

const srcDir = process.argv[2], outFile = process.argv[3];
const moddle = new BpmnModdle();
const shortType = (el) => el.$type.split(':').pop();

const defs = moddle.create('bpmn:Definitions', { id: 'Defs_all', targetNamespace: 'http://bpmn.io/schema/bpmn' });
const collab = moddle.create('bpmn:Collaboration', { id: 'Collab_all', participants: [] });
defs.set('rootElements', [collab]);

const files = readdirSync(srcDir).filter((f) => f.endsWith('.bpmn')).sort();
for (const f of files) {
  const code = f.replace(/\.bpmn$/, '').split('_')[0];
  const { rootElement: src } = await moddle.fromXML(readFileSync(join(srcDir, f), 'utf8'));
  const proc = (src.rootElements || []).find((r) => shortType(r) === 'Process');
  if (!proc) continue;
  // 语义净化：丢DI与工具生成的阶段组；保留孤岛注释(TA_/AS_)
  src.diagrams = [];
  proc.artifacts = (proc.artifacts || []).filter((a) => !/^(Phase_G|PhaseCat)/.test(a.id || ''));
  // 对象级id重映射（moddle的ref是对象引用，改id不破链）
  const walk = (el, fn) => {
    if (!el || typeof el !== 'object') return;
    if (Array.isArray(el)) { el.forEach((x) => walk(x, fn)); return; }
    if (el.$type) fn(el);
    for (const k of Object.keys(el)) {
      if (k === '$type' || k === '$parent' || k === 'id') continue;
      walk(el[k], fn);
    }
  };
  walk([proc, ...((src.rootElements || []).filter((r) => shortType(r) === 'Category'))], (el) => {
    if (typeof el.id === 'string' && el.id) el.id = `${code}__${el.id}`;
  });
  // 丢弃源categories（阶段组由布局引擎按PHASE文档再生，避免29×4类别堆积）
  // 连接池
  const pool = moddle.create('bpmn:Participant', { id: `Pool_${code}`, name: `${code} ${proc.name || ''}`, processRef: proc });
  collab.get('participants').push(pool);
  defs.get('rootElements').push(proc);
}

const { xml } = await moddle.toXML(defs, { format: true });
writeFileSync(outFile, xml, 'utf8');
console.log(`✅ 合并 ${collab.get('participants').length} 池 → ${outFile}（${Math.round(xml.length / 1024)}KB）`);
