// dsl.ts — 工作流 DSL（dgp-workflow/1）：YAML 受限子集 emit/parse + 资产四件套快照
// 设计律（spec_v2.4 §6）：emit↔parse 往返必须恒等；标量只允许 双引号串/数字/布尔/null/[]/{}
import { reg } from './registry.ts';
import { wfInfo } from './engine.ts';
import type { OrchState, FlowState } from './engine.ts';

export interface DslMeta { task: string | null; status: 'draft' | 'published'; version: number; publishedAt: string | null; md5: string | null }
export interface Manifest { seats: string[]; skills: string[]; knowledge: { id: string; version: string }[]; rules: string[]; tools: string[]; models: string[] }
export interface WorkflowDsl {
  dsl: 'dgp-workflow/1';
  meta: DslMeta;
  params: { tables: number; domain: string | null; shards: number; deadline: string | null; dbs: number };
  redlines: Record<string, boolean>;
  custom: { id: string; name: string; outputs: string; duration_min: number }[];
  flow: FlowState | null;
  stations: { id: string; name: string; outputs: string }[];
  bind: Record<string, { seats: string[]; skills: string[]; knowledge: { id: string; version: string }[]; rules: string[]; tools: string[]; tier: string }>;
  gates: { percent: number; passed: number };
  manifest: Manifest;
}

// ---------------- 快照装配（OrchState → DSL，含资产四件套 manifest） ----------------
export function buildSnapshot(st: OrchState, o: { version: number; at: string; status: 'draft' | 'published' }, gates: { percent: number; passed: number }): WorkflowDsl {
  const manifest: Manifest = { seats: [], skills: [], knowledge: [], rules: [], tools: [], models: [] };
  const uq = <T,>(arr: T[], key: (x: T) => string) => {
    const seen = new Set<string>();
    return arr.filter(x => { const k = key(x); if (seen.has(k)) return false; seen.add(k); return true; });
  };
  const allStations = st.stations.map(s => st.bind[s]).filter(Boolean);
  manifest.seats = uq(allStations.flatMap(b => b.seats || []), x => x);
  manifest.skills = uq(allStations.flatMap(b => b.skills || []), x => x);
  manifest.knowledge = uq(allStations.flatMap(b => (b.knowledge || []).map(k => ({ id: k.id, version: k.version || '' }))), x => `${x.id}@${x.version}`);
  manifest.rules = uq(allStations.flatMap(b => b.rules || []), x => x);
  manifest.tools = uq(allStations.flatMap(b => b.tools || []), x => x);
  manifest.models = uq(manifest.seats.map(s => reg().seatMap[s]?.model).filter((m): m is string => !!m), x => x);
  const bind: WorkflowDsl['bind'] = {};
  for (const sid of st.stations) {
    const b = st.bind[sid];
    bind[sid] = {
      seats: [...(b?.seats || [])], skills: [...(b?.skills || [])],
      knowledge: (b?.knowledge || []).map(k => ({ id: k.id, version: k.version || '' })),
      rules: [...(b?.rules || [])], tools: [...(b?.tools || [])], tier: b?.tier || '',
    };
  }
  return {
    dsl: 'dgp-workflow/1',
    meta: { task: st.task || null, status: o.status, version: o.version, publishedAt: o.status === 'published' ? o.at : null, md5: null },
    params: { tables: st.params.tables, domain: st.params.domain, shards: st.params.shards, deadline: st.params.deadline, dbs: st.params.dbs },
    redlines: { ...st.redlines },
    stations: st.stations.map(id => ({ id, name: wfInfo(st, id).name, outputs: wfInfo(st, id).outputs })),
    custom: Object.values(st.custom || {}).map(c => ({ id: c.id, name: c.name, outputs: c.outputs, duration_min: c.duration_min })),
    flow: st.flow ? { nodes: Object.fromEntries(Object.entries(st.flow.nodes || {}).map(([k, n]) => [k, { x: n.x, y: n.y, shape: n.shape ?? null, text: n.text ?? null }])), edges: (st.flow.edges || []).map(e => ({ from: e.from, to: e.to, label: e.label ?? null })) } : null,
    bind,
    gates: { percent: gates.percent, passed: gates.passed },
    manifest,
  };
}

// ---------------- emit（确定性键序，受限子集） ----------------
export function emitDsl(d: WorkflowDsl): string {
  const q = (s: string) => '"' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '"';
  const sc = (v: string | number | boolean | null | undefined) =>
    v === null || v === undefined || v === '' ? 'null' : typeof v === 'number' || typeof v === 'boolean' ? String(v) : q(v);
  const strs = (key: string, arr: string[] | null | undefined, ind: string): string[] =>
    !arr || !arr.length ? [`${ind}${key}: []`] : [`${ind}${key}:`, ...arr.map(x => `${ind}  - ${q(x)}`)];
  const krefs = (key: string, arr: { id: string; version: string }[] | null | undefined, ind: string): string[] =>
    !arr || !arr.length ? [`${ind}${key}: []`] : [`${ind}${key}:`, ...arr.flatMap(k => ([`${ind}  - id: ${q(k.id)}`, `${ind}    version: ${sc(k.version)}`]))];
  const L: string[] = [];
  L.push(`dsl: ${q(d.dsl)}`);
  L.push('meta:');
  L.push(`  task: ${sc(d.meta.task)}`, `  status: ${sc(d.meta.status)}`, `  version: ${d.meta.version}`, `  publishedAt: ${sc(d.meta.publishedAt)}`, `  md5: ${sc(d.meta.md5)}`);
  L.push('params:');
  L.push(`  tables: ${d.params.tables}`, `  domain: ${sc(d.params.domain)}`, `  shards: ${d.params.shards}`, `  deadline: ${sc(d.params.deadline)}`, `  dbs: ${d.params.dbs}`);
  L.push(d.stations.length ? 'redlines:' : 'redlines: {}');
  for (const k of Object.keys(d.redlines).sort()) L.push(`  ${q(k)}: ${d.redlines[k]}`);
  L.push(d.stations.length ? 'stations:' : 'stations: []');
  for (const s of d.stations) L.push(`  - id: ${q(s.id)}`, `    name: ${q(s.name)}`, `    outputs: ${q(s.outputs)}`);
  L.push(d.custom.length ? 'custom:' : 'custom: []');
  for (const c of d.custom) L.push(`  - id: ${q(c.id)}`, `    name: ${q(c.name)}`, `    outputs: ${q(c.outputs)}`, `    duration_min: ${c.duration_min}`);
  if (d.flow) {
    L.push('flow:');
    const nk = Object.keys(d.flow.nodes || {});
    L.push(nk.length ? '  nodes:' : '  nodes: {}');
    for (const k of nk) { const n = d.flow.nodes![k]!; L.push(`    ${q(k)}:`, `      x: ${n.x}`, `      y: ${n.y}`, `      shape: ${sc(n.shape)}`, `      text: ${sc(n.text)}`); }
    const ed = d.flow.edges || [];
    L.push(ed.length ? '  edges:' : '  edges: []');
    for (const e of ed) L.push(`    - from: ${q(e.from)}`, `      to: ${q(e.to)}`, `      label: ${sc(e.label)}`);
  }
  L.push('bind:');
  for (const sid of Object.keys(d.bind).sort()) {
    const b = d.bind[sid];
    L.push(`  ${q(sid)}:`);
    L.push(...strs('seats', b.seats, '    '), ...strs('skills', b.skills, '    '), ...krefs('knowledge', b.knowledge, '    '), ...strs('rules', b.rules, '    '), ...strs('tools', b.tools, '    '), `    tier: ${sc(b.tier)}`);
  }
  L.push('gates:', `  percent: ${d.gates.percent}`, `  passed: ${d.gates.passed}`);
  L.push('manifest:');
  L.push(...strs('seats', d.manifest.seats, '  '), ...strs('skills', d.manifest.skills, '  '), ...krefs('knowledge', d.manifest.knowledge, '  '), ...strs('rules', d.manifest.rules, '  '), ...strs('tools', d.manifest.tools, '  '), ...strs('models', d.manifest.models, '  '));
  return L.join('\n') + '\n';
}

// ---------------- parse（严格子集，行级递归下降） ----------------
type Node = string | number | boolean | null | Node[] | { [k: string]: Node };

const err = (line: number, msg: string) => new Error(`YAML第${line}行: ${msg}`);

function scalar(t: string, line: number): Node {
  if (t === '[]') return [];
  if (t === '{}') return {};
  if (t === 'null' || t === '') return null;
  if (t === 'true') return true;
  if (t === 'false') return false;
  if (/^-?\d+(\.\d+)?$/.test(t)) return Number(t);
  if (t.length >= 2 && t.startsWith('"') && t.endsWith('"')) return t.slice(1, -1).replace(/\\"/g, '"').replace(/\\\\/g, '\\');
  throw err(line, `不支持的标量 "${t}"（本DSL仅接受双引号串/数字/布尔/null/[]/{})`);
}
function splitKV(t: string, line: number): { key: string; rest: string } {
  const m = t.match(/^("[^"]*"|[A-Za-z0-9_\-]+):\s*(.*)$/);
  if (!m) throw err(line, `无法解析键值行 "${t}"`);
  const key = m[1].startsWith('"') ? m[1].slice(1, -1) : m[1];
  return { key, rest: m[2] };
}
const isKV = (t: string) => /^("[^"]*"|[A-Za-z0-9_\-]+):(\s|$)/.test(t);

export function parseDsl(text: string): WorkflowDsl {
  const lines = text.split(/\r?\n/).map((raw, i) => ({ n: i + 1, raw })).filter(l => l.raw.trim() !== '' && !l.raw.trim().startsWith('#'));
  let p = 0;
  const ind = (s: string) => s.match(/^ */)![0].length;

  function parseBlock(indent: number): Node {
    if (p >= lines.length) return null;
    if (lines[p].raw.trim().startsWith('- ')) {
      const arr: Node[] = [];
      while (p < lines.length) {
        const l = lines[p]; const i = ind(l.raw); const t = l.raw.trim();
        if (i < indent || (i === indent && !t.startsWith('- '))) break;
        if (i > indent) throw err(l.n, '意外的缩进');
        const rest = t.slice(2);
        p++;
        if (rest === '') arr.push(parseBlock(indent + 2));
        else if (isKV(rest)) {
          const m: Record<string, Node> = {};
          const { key, rest: r } = splitKV(rest, l.n);
          m[key] = r === '' ? parseBlock(indent + 4) : scalar(r, l.n);
          parseMapInto(m, indent + 2);
          arr.push(m);
        } else arr.push(scalar(rest, l.n));
      }
      return arr;
    }
    const m: Record<string, Node> = {};
    parseMapInto(m, indent);
    return m;
  }
  function parseMapInto(m: Record<string, Node>, indent: number) {
    while (p < lines.length) {
      const l = lines[p]; const i = ind(l.raw); const t = l.raw.trim();
      if (i < indent || t.startsWith('- ')) break;
      if (i > indent) throw err(l.n, '意外的缩进');
      const { key, rest } = splitKV(t, l.n);
      p++;
      m[key] = rest === '' ? parseBlock(indent + 2) : scalar(rest, l.n);
    }
  }
  const root = parseBlock(0);
  if (!root || typeof root !== 'object' || Array.isArray(root)) throw err(1, '根节点必须是映射');
  // ---- 形状校验并装配 WorkflowDsl ----
  const R = root as Record<string, Node>;
  if (R.dsl !== 'dgp-workflow/1') throw err(1, `不支持的DSL版本: ${String(R.dsl)}`);
  const meta = R.meta as Record<string, Node>; const params = R.params as Record<string, Node>;
  const gates = R.gates as Record<string, Node>; const mani = R.manifest as Record<string, Node>;
  const strArr = (v: Node, where: string): string[] => {
    if (v === null || v === undefined) return [];
    if (!Array.isArray(v) || v.some(x => typeof x !== 'string')) throw err(1, `${where} 必须是字符串数组`);
    return v as string[];
  };
  const krefArr = (v: Node, where: string): { id: string; version: string }[] => {
    if (v === null || v === undefined) return [];
    if (!Array.isArray(v)) throw err(1, `${where} 必须是数组`);
    return (v as Record<string, Node>[]).map(x => ({ id: String(x.id), version: x.version === null || x.version === undefined ? '' : String(x.version) }));
  };
  const stArr = Array.isArray(R.stations) ? R.stations as Record<string, Node>[] : [];
  const cuArr = Array.isArray(R.custom) ? R.custom as Record<string, Node>[] : [];
  const bindIn = (R.bind && typeof R.bind === 'object' && !Array.isArray(R.bind)) ? R.bind as Record<string, Node> : {};
  const bind: WorkflowDsl['bind'] = {};
  for (const sid of Object.keys(bindIn)) {
    const b = bindIn[sid] as Record<string, Node>;
    bind[sid] = { seats: strArr(b.seats, `bind.${sid}.seats`), skills: strArr(b.skills, `bind.${sid}.skills`), knowledge: krefArr(b.knowledge, `bind.${sid}.knowledge`), rules: strArr(b.rules, `bind.${sid}.rules`), tools: strArr(b.tools, `bind.${sid}.tools`), tier: b.tier === null || b.tier === undefined ? '' : String(b.tier) };
  }
  const rl = (R.redlines && typeof R.redlines === 'object' && !Array.isArray(R.redlines)) ? R.redlines as Record<string, Node> : {};
  const redlines: Record<string, boolean> = {};
  for (const k of Object.keys(rl)) redlines[k] = rl[k] === true;
  return {
    dsl: 'dgp-workflow/1',
    meta: {
      task: (meta.task === null || meta.task === undefined) ? null : String(meta.task),
      status: meta.status === 'published' ? 'published' : 'draft',
      version: Number(meta.version || 0), publishedAt: meta.publishedAt ? String(meta.publishedAt) : null,
      md5: meta.md5 ? String(meta.md5) : null,
    },
    params: {
      tables: Number(params.tables || 0), domain: params.domain ? String(params.domain) : null,
      shards: Number(params.shards || 1), deadline: params.deadline ? String(params.deadline) : null, dbs: Number(params.dbs || 1),
    },
    redlines,
    stations: stArr.map(s => ({ id: String(s.id), name: String(s.name || s.id), outputs: s.outputs === null || s.outputs === undefined ? '' : String(s.outputs) })),
    custom: cuArr.map(c => ({ id: String(c.id), name: String(c.name || c.id), outputs: c.outputs === null || c.outputs === undefined ? '' : String(c.outputs), duration_min: Number(c.duration_min || 45) })),
    flow: R.flow && typeof R.flow === 'object' && !Array.isArray(R.flow) ? (() => {
      const fn = R.flow as Record<string, Node>;
      const nodesIn = (fn.nodes && typeof fn.nodes === 'object' && !Array.isArray(fn.nodes)) ? fn.nodes as Record<string, Node> : {};
      const nodes: FlowState['nodes'] = {};
      for (const k of Object.keys(nodesIn)) {
        const n = nodesIn[k] as Record<string, Node>;
        nodes[k] = { x: Number(n.x || 0), y: Number(n.y || 0), shape: n.shape ? String(n.shape) as never : null, text: n.text ? String(n.text) : null };
      }
      const edges = Array.isArray(fn.edges) ? (fn.edges as Record<string, Node>[]).map(e => ({ from: String(e.from), to: String(e.to), label: e.label ? String(e.label) : null })) : [];
      return { nodes, edges };
    })() : null,
    bind,
    gates: { percent: Number(gates.percent || 0), passed: Number(gates.passed || 0) },
    manifest: {
      seats: strArr(mani.seats, 'manifest.seats'), skills: strArr(mani.skills, 'manifest.skills'),
      knowledge: krefArr(mani.knowledge, 'manifest.knowledge'), rules: strArr(mani.rules, 'manifest.rules'),
      tools: strArr(mani.tools, 'manifest.tools'), models: strArr(mani.models, 'manifest.models'),
    },
  };
}

export function dslFileName(d: WorkflowDsl): string {
  const base = (d.meta.task || 'workflow').replace(/[\\/:*?"<>|\s]+/g, '_').slice(0, 40);
  return `${base}-v${d.meta.version}-${d.meta.status}.dgp.yaml`;
}
