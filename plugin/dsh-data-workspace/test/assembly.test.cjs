'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

const overlay = require('../src/engine/overlay.cjs');
const assembly = require('../src/engine/assembly.cjs');
const exporter = require('../src/engine/export.cjs');
const registry = require('../src/engine/registry.cjs');

function fresh() {
  overlay.__setBackend(null);
  overlay.clearOverlay();
}

test('组装蓝图：空蓝图字段齐全，可加入/移除成员', () => {
  fresh();
  const a = assembly.empty('测试蓝图');
  assert.equal(a.name, '测试蓝图');
  assert.deepEqual(a.skills, []);
  const added = assembly.add(a, 'skills', 'sk-01-intake-scope');
  assert.equal(added.ok, true);
  assert.equal(a.skills.length, 1);
  const again = assembly.add(a, 'skills', 'sk-01-intake-scope');
  assert.equal(again.ok, false);
  assert.equal(assembly.removeMember(a, 'skills', 'sk-01-intake-scope').ok, true);
  assert.equal(a.skills.length, 0);
});

test('组装蓝图：节点成员可解析，counts 与 members 一致', () => {
  fresh();
  const a = assembly.empty('节点蓝图');
  assert.equal(assembly.add(a, 'nodes', 'S13').ok, true);
  assert.equal(assembly.counts(a).nodes, 1);
  const member = assembly.members(a)[0];
  assert.equal(member.key, 'node:S13');
  assert.equal(member.label, registry.node('S13').label);
});

test('校验：空画布报错，未绑模型给警告', () => {
  fresh();
  const a = assembly.empty('临时');
  a.name = '';
  const verdict = assembly.validate(a);
  assert.equal(verdict.ok, false);
  assert.ok(verdict.errors.some((item) => item.code === 'name'));
  const b = assembly.empty('有成员');
  assembly.add(b, 'skills', 'sk-01-intake-scope');
  b.models = {};
  const v2 = assembly.validate(b);
  assert.ok(v2.warnings.some((item) => item.code.startsWith('model-')));
});

test('预设：挂载全流程覆盖 19 个节点与纪律开关', () => {
  fresh();
  const p = assembly.preset('mount');
  assert.equal(p.nodes.length, 19);
  assert.equal(p.discipline.gates4, true);
  assert.deepEqual(p.discipline.dualSign, ['S17']);
  assert.deepEqual(p.discipline.autoNever, ['S17']);
  assert.equal(p.discipline.execToolBan, true);
});

test('蓝图存取：创建 / 读取 / 更新 / 列表 / 删除', () => {
  fresh();
  const created = overlay.assemblyCreate(assembly.empty('蓝图甲'));
  assert.equal(created.ok, true);
  const id = created.assembly.id;
  assert.equal(overlay.assemblyGet(id).name, '蓝图甲');
  overlay.assemblyUpdate(id, { name: '蓝图乙' });
  assert.equal(overlay.assemblyGet(id).name, '蓝图乙');
  assert.equal(overlay.assemblyList().length, 1);
  assert.equal(overlay.assemblyRemove(id).ok, true);
  assert.equal(overlay.assemblyList().length, 0);
});

test('导出：三种格式都产出文件，契约带 schema', () => {
  fresh();
  const p = assembly.preset('qc');
  const contract = exporter.build('contract', p);
  assert.equal(contract.ok, true);
  assert.ok(contract.files.length >= 1);
  const parsed = JSON.parse(contract.files.find((f) => f.path.endsWith('.json')).text);
  assert.equal(parsed.schema, 'dgp.assembly/v1');
  assert.ok(parsed.members.length > 0);
  const dsh = exporter.build('dsh', p);
  assert.equal(dsh.ok, true);
  assert.ok(dsh.files.some((f) => f.path === 'index.js'));
  const claude = exporter.build('claude', p);
  assert.equal(claude.ok, true);
  assert.ok(claude.files.some((f) => f.path.startsWith('skills/')));
});

test('导出：未知格式与空蓝图报错', () => {
  fresh();
  assert.equal(exporter.build('nope', assembly.preset('qc')).ok, false);
  assert.equal(exporter.build('contract', null).ok, false);
});

test('契约回导：导出的 JSON 能原样装回蓝图', () => {
  fresh();
  const p = assembly.preset('qc');
  const contract = exporter.build('contract', p);
  const text = contract.files.find((f) => f.path.endsWith('.json')).text;
  const back = assembly.importContract(text);
  assert.equal(back.ok, true);
  assert.equal(back.assembly.skills.length, p.skills.length);
  assert.equal(back.assembly.nodes.length, p.nodes.length);
});

test('用户改动层：编辑字段、保存正文、删除与回收站恢复', () => {
  fresh();
  const key = 'skill:sk-01-intake-scope';
  assert.equal(overlay.edit(key, { label: '改名后的技能' }).ok, true);
  assert.equal(overlay.effectiveGet(key).label, '改名后的技能');
  assert.equal(overlay.saveDoc(key, '# 新正文').ok, true);
  assert.equal(overlay.effectiveGet(key).doc, '# 新正文');
  assert.equal(overlay.removeResource(key).ok, true);
  assert.equal(overlay.effectiveGet(key), null);
  assert.equal(overlay.removedList().length, 1);
  assert.equal(overlay.restoreResource(key).ok, true);
  assert.ok(overlay.effectiveGet(key));
});

test('用户改动层：新增资源进入有效资源集合', () => {
  fresh();
  const created = overlay.addResource({
    kind: 'tool',
    id: 'tl-99',
    label: '自建工具',
    description: '测试',
  });
  assert.equal(created.ok, true);
  const hit = overlay.effectiveResources('tool').find((item) => item.id === 'tl-99');
  assert.ok(hit);
  assert.equal(hit.added, true);
});
